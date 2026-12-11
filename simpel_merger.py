#!/usr/bin/env python3
"""Merge each patient folder into a validated, dynamically named PDF."""

from __future__ import annotations

import logging
import os
import re
import shutil
import sys
import tempfile
import time
import filecmp
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

try:
    import pymupdf as fitz  # PyMuPDF: text extraction and rendering scanned pages
    from PIL import Image, ImageOps
    from pypdf import PdfReader, PdfWriter
except ImportError as exc:  # Keep the failure actionable.
    print(f"Dependensi tidak tersedia: {exc}. Pasang pypdf, PyMuPDF, dan Pillow.", file=sys.stderr)
    raise

try:
    import pytesseract
except ImportError:
    pytesseract = None

if getattr(sys, "frozen", False):
    APP_DIR = Path(sys.executable).resolve().parent
else:
    APP_DIR = Path(__file__).resolve().parent

# Python runs process folders beside the script. A frozen app prefers the
# current data directory when it contains patient folders, then its own folder.
ROOT_DIR = APP_DIR
LOG_PATH = APP_DIR / "simpel_merger.log"
OUTPUT_DIR_NAMES = {"output", "outputs", "temp", "tmp", "temporary", "__pycache__", "venv"}
SYSTEM_DIR_NAMES = {".git", ".codex", ".agents", ".aws", ".idea", ".vscode", "docs"}
KEYWORDS = {
    "sep": ("SURAT ELEGIBILITAS PESERTA", "SURAT ELEGIBILTAS PESERTA"),
    "request": ("SURAT PERMINTAAN RAWAT INAP",),
    "triage": ("TRIAGE", "TRIASE", "DISKRIMINATOR FISIOLOGIS PASIEN ANAK", "THE AUSTRALASIAN"),
    "summary": ("RINGKASAN PASIEN PULANG",),
    "billing": ("DETAIL TAGIHAN INPATIENT",),
    "total": ("TOTAL TRANSAKSI",),
}

@dataclass
class PatientReport:
    name: str
    lines: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    skipped: bool = False

    def ok(self, message: str) -> None:
        self.lines.append(f"[OK] {message}")

    def error(self, message: str) -> None:
        self.errors.append(message)
        self.lines.append(f"[ERROR] {message}")

    def warning(self, message: str) -> None:
        self.warnings.append(message)
        self.lines.append(f"[WARN] {message}")

    def skip(self, message: str) -> None:
        self.skipped = True
        self.lines.append(f"[SKIP] {message}")

    def print(self) -> None:
        print("=" * 40)
        print("SIMPEL MERGER")
        print("=" * 40)
        print(f"Patient Folder: {self.name}\n")
        print("\n".join(self.lines))
        status = "FAILED" if self.errors else "SKIPPED" if self.skipped else "SUCCESS"
        print(f"\nSTATUS: {status}")
        print("=" * 40)


def normalized(text: str) -> str:
    return re.sub(r"\s+", " ", text).upper()


def page_text(pdf_path: Path, page_index: int, report: PatientReport, ocr: bool = True) -> str:
    """Extract text, using OCR for pages without a useful text layer."""
    with fitz.open(pdf_path) as doc:
        page = doc.load_page(page_index)
        text = page.get_text("text") or ""
        if len(text.strip()) >= 12 or not ocr:
            return text
        if pytesseract is None:
            logging.warning("OCR unavailable for %s page %s", pdf_path, page_index + 1)
            report.warning(f"OCR tidak tersedia untuk {pdf_path.name} halaman {page_index + 1}; halaman tetap dipertahankan")
            return text
        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
        from PIL import Image  # keep the image import explicit for OCR conversion
        import io
        image = Image.open(io.BytesIO(pix.tobytes("png")))
        try:
            try:
                result = pytesseract.image_to_string(image, lang="ind+eng")
            except Exception:
                result = pytesseract.image_to_string(image, lang="eng")
            if len(result.strip()) < 3:
                report.warning(f"OCR tidak menghasilkan teks untuk {pdf_path.name} halaman {page_index + 1}; halaman tetap dipertahankan")
            return result
        except Exception as exc:
            logging.exception("OCR failed for %s page %s", pdf_path, page_index + 1)
            report.warning(f"OCR gagal untuk {pdf_path.name} halaman {page_index + 1}; halaman tetap dipertahankan: {exc}")
            return text


def scan_pdf(pdf_path: Path, report: PatientReport, ocr: bool = True) -> tuple[PdfReader, list[str]]:
    reader = PdfReader(str(pdf_path), strict=False)
    if reader.is_encrypted:
        raise ValueError(f"PDF terenkripsi: {pdf_path.name}")
    texts = [page_text(pdf_path, i, report, ocr=ocr) for i in range(len(reader.pages))]
    return reader, texts


def find_page(texts: list[str], words: tuple[str, ...], start: int = 0) -> Optional[int]:
    for i in range(start, len(texts)):
        text = normalized(texts[i])
        if any(normalized(word) in text for word in words):
            return i
    return None


def output_has_required_order(path: Path, expected_pages: int, require_triage: bool = True) -> bool:
    """Check an existing output before deciding whether it may be reused."""
    try:
        with fitz.open(path) as document:
            if document.page_count != expected_pages:
                return False
            texts = [normalized(page.get_text("text") or "") for page in document]
        markers = [("SURAT ELEGIBILITAS PESERTA", "SURAT ELEGIBILTAS PESERTA"),
                   ("SURAT PERMINTAAN RAWAT INAP",)]
        if require_triage:
            markers.append(("EPISODE INFORMATION", "KESIMPULAN TRIASE", "DISKRIMINATOR FISIOLOGIS PASIEN ANAK"))
        markers.extend([("RINGKASAN PASIEN PULANG",), ("DETAIL TAGIHAN INPATIENT",), ("DICETAK OLEH",)])
        positions = []
        for choices in markers:
            position = next((i for i, text in enumerate(texts) if any(choice in text for choice in choices)), None)
            if position is None:
                return False
            positions.append(position)
        return positions == sorted(positions) and positions[-1] == len(texts) - 1
    except Exception:
        return False


def rename_images(patient_dir: Path, report: PatientReport) -> list[Path]:
    images: list[Path] = []
    for source in sorted(patient_dir.iterdir()):
        if not source.is_file() or source.suffix.lower() not in {".jpg", ".jpeg", ".png"}:
            continue
        if source.name.casefold().startswith("4."):
            images.append(source)
            continue
        target = source.with_name(f"4. {source.name}")
        if target.exists():
            message = f"Konflik rename gambar: {source.name} → {target.name} sudah ada"
            report.error(message)
            logging.error("Patient %s: %s", patient_dir.name, message)
            continue
        try:
            source.rename(target)
            images.append(target)
            report.ok(f"Gambar di-rename: {source.name} → {target.name}")
            logging.info("Patient %s renamed image %s to %s", patient_dir.name, source.name, target.name)
        except Exception as exc:
            report.error(f"Gagal rename gambar {source.name}: {exc}")
            logging.exception("Patient %s failed renaming image %s", patient_dir.name, source.name)
    return images


def conversion_matches_image(source: Path, target: Path) -> bool:
    """Confirm that an existing PDF visually represents its paired image."""
    try:
        with Image.open(source) as source_image:
            expected = ImageOps.exif_transpose(source_image).convert("RGB")
        with fitz.open(target) as document:
            if len(document) != 1:
                return False
            pix = document[0].get_pixmap(matrix=fitz.Matrix(150 / 72, 150 / 72), alpha=False)
            import io
            actual = Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGB")
        if abs(actual.width - expected.width) > 3 or abs(actual.height - expected.height) > 3:
            return False
        if actual.size != expected.size:
            actual = actual.resize(expected.size, Image.Resampling.LANCZOS)
        from PIL import ImageChops, ImageStat
        difference = ImageStat.Stat(ImageChops.difference(actual, expected))
        return sum(difference.mean) / 3 <= 6
    except Exception:
        return False


def convert_images(patient_dir: Path, images: list[Path], report: PatientReport) -> list[Path]:
    converted_pdfs: list[Path] = []
    for source in images:
        target = source.with_suffix(".pdf")
        if target.exists():
            if conversion_matches_image(source, target):
                report.ok(f"PDF konversi tervalidasi dan dipakai: {target.name}")
                converted_pdfs.append(target)
                logging.info("Patient %s validated existing image PDF %s", patient_dir.name, target.name)
            else:
                report.error(f"Konflik PDF konversi: {target.name} tidak cocok dengan {source.name}; tidak ditimpa")
                logging.error("Patient %s found nonmatching image PDF %s", patient_dir.name, target.name)
            continue
        try:
            with Image.open(source) as image:
                image = ImageOps.exif_transpose(image).convert("RGB")
                fd, temp_name = tempfile.mkstemp(prefix=".simpel-image-", suffix=".pdf", dir=patient_dir)
                os.close(fd)
                temp_path = Path(temp_name)
                try:
                    image.save(temp_path, "PDF", resolution=150)
                    PdfReader(str(temp_path), strict=False)
                    os.chmod(temp_path, 0o644)
                    os.replace(temp_path, target)
                finally:
                    temp_path.unlink(missing_ok=True)
            report.ok(f"Konversi gambar selesai: {source.name} → {target.name}")
            logging.info("Patient %s converted image %s to %s", patient_dir.name, source.name, target.name)
            converted_pdfs.append(target)
        except Exception as exc:
            report.error(f"Konversi gambar gagal ({source.name}): {exc}")
            logging.exception("Patient %s failed converting image %s", patient_dir.name, source.name)
    return converted_pdfs


def collect_supporting(patient_dir: Path, output_path: Path, report: PatientReport,
                       excluded_paths: Optional[set[Path]] = None):
    """Load all eligible 4*.pdf support documents in deterministic order."""
    docs: list[tuple[Path, PdfReader, list[str]]] = []
    excluded_paths = excluded_paths or set()
    paths = sorted(
        (path for path in patient_dir.iterdir()
         if path.is_file() and path.suffix.lower() == ".pdf"
         and path.name.startswith("4") and path != output_path and path not in excluded_paths
         and not path.name.startswith(".simpel-")),
        key=lambda item: item.name.casefold(),
    )
    report.ok(f"PDF dokumen penunjang berawalan 4 ditemukan: {[path.name for path in paths]}")
    logging.info("Patient %s 4-prefixed support PDFs: %s", patient_dir.name, [path.name for path in paths])
    for path in paths:
        try:
            reader, texts = scan_pdf(path, report, ocr=False)
            docs.append((path, reader, texts))
        except Exception as exc:
            report.error(f"PDF rusak/tidak dapat dibaca ({path.name}): {exc}")
            logging.exception("Patient %s failed reading support PDF %s", patient_dir.name, path.name)
    return docs


def prepare_working_pdf(source_pdf: Path, working_pdf: Path, final_pdf: Path,
                        report: PatientReport) -> Optional[Path]:
    """Create a validated, dynamically named copy of 345.pdf for the merge."""
    if working_pdf.exists():
        if filecmp.cmp(source_pdf, working_pdf, shallow=False):
            report.ok(f"PDF kerja tervalidasi dan dipakai: {working_pdf.name}")
            logging.info("Patient %s reusing byte-identical working copy %s", source_pdf.parent.name, working_pdf.name)
            return working_pdf
        if working_pdf == final_pdf:
            # In folders without spaces, the required working name is also the final output.
            # Keep an existing final intact and read the untouched source for this run.
            report.ok(f"PDF kerja sama dengan output final yang sudah ada; sumber 345.pdf dipakai: {source_pdf.name}")
            logging.info("Patient %s working path is existing final output; reading source %s",
                         source_pdf.parent.name, source_pdf.name)
            return source_pdf
        report.error(f"Konflik PDF kerja: {working_pdf.name} sudah ada dan berbeda dari 345.pdf; tidak ditimpa")
        logging.error("Patient %s working PDF conflict at %s", source_pdf.parent.name, working_pdf)
        return None

    fd, temp_name = tempfile.mkstemp(prefix=".simpel-work-", suffix=".pdf", dir=source_pdf.parent)
    os.close(fd)
    temp_path = Path(temp_name)
    try:
        shutil.copy2(source_pdf, temp_path)
        source_reader = PdfReader(str(source_pdf), strict=False)
        copied_reader = PdfReader(str(temp_path), strict=True)
        if source_reader.is_encrypted or copied_reader.is_encrypted:
            raise ValueError("PDF sumber atau salinan terenkripsi")
        if len(source_reader.pages) != len(copied_reader.pages) or not filecmp.cmp(source_pdf, temp_path, shallow=False):
            raise ValueError("Validasi salinan 345.pdf gagal")
        os.chmod(temp_path, 0o644)
        os.replace(temp_path, working_pdf)
        report.ok(f"345.pdf disalin sebagai PDF kerja: {working_pdf.name}")
        logging.info("Patient %s copied %s to working PDF %s", source_pdf.parent.name, source_pdf.name, working_pdf.name)
        return working_pdf
    except Exception as exc:
        report.error(f"Gagal menyiapkan PDF kerja dari {source_pdf.name}: {exc}")
        logging.exception("Patient %s failed preparing working PDF", source_pdf.parent.name)
        return None
    finally:
        temp_path.unlink(missing_ok=True)


def process_patient(patient_dir: Path) -> PatientReport:
    report = PatientReport(patient_dir.name)
    report.ok("Folder detected")
    logging.info("Processing patient folder %s", patient_dir.name)
    source_345 = patient_dir / "345.pdf"
    source_2_files = sorted(
        (path for path in patient_dir.iterdir()
         if path.is_file() and path.suffix.lower() == ".pdf" and path.stem.casefold() == "2"),
        key=lambda path: path.name.casefold(),
    )
    if not source_345.is_file():
        report.skip("bukan folder pasien: 345.pdf tidak ditemukan")
        logging.info("Skipped %s: 345.pdf not found", patient_dir.name)
        return report
    report.ok("345.pdf found")
    if source_2_files:
        report.ok(f"PDF bernama dasar 2 ditemukan: {[path.name for path in source_2_files]}")
        logging.info("Patient %s found base-name-2 PDFs: %s", patient_dir.name,
                     [path.name for path in source_2_files])
    else:
        report.warning("PDF bernama dasar 2 tidak ditemukan; merger dilanjutkan tanpa halaman dari file 2")
        logging.warning("Patient %s has no PDF with base name 2; continuing without it", patient_dir.name)

    output_base = patient_dir.name.split(" ", 1)[0]
    working_pdf = patient_dir / f"{output_base}.pdf"
    final_inside = patient_dir / f"{output_base}.pdf"
    final_root = ROOT_DIR / f"{output_base}.pdf"
    main_pdf = prepare_working_pdf(source_345, working_pdf, final_inside, report)
    if main_pdf is None:
        return report

    images = rename_images(patient_dir, report)
    convert_images(patient_dir, images, report)
    if any("Konversi gambar gagal" in e for e in report.errors):
        return report
    if any("Konflik" in e or "Gagal rename" in e for e in report.errors):
        return report

    try:
        main_reader, main_texts = scan_pdf(main_pdf, report)
        docs_2: list[tuple[Path, PdfReader, list[str]]] = []
        for source_2 in source_2_files:
            reader_2, texts_2 = scan_pdf(source_2, report)
            docs_2.append((source_2, reader_2, texts_2))
            logging.info("Patient %s PDF %s contains %d pages", patient_dir.name,
                         source_2.name, len(reader_2.pages))
        support = collect_supporting(patient_dir, final_inside, report, {working_pdf})

        # Keep each source page as one record and move selected ranges without duplication.
        records = [(main_reader, i, text) for i, text in enumerate(main_texts)]
        auxiliary: list[tuple[PdfReader, int, str, str]] = []
        for source_2, reader_2, texts_2 in docs_2:
            auxiliary.extend((reader_2, i, text, source_2.name) for i, text in enumerate(texts_2))
        support_page_keys: set[tuple[int, int]] = set()
        for path, reader, texts in support:
            support_bill_start = find_page(texts, KEYWORDS["billing"])
            support_bill_end = (find_page(texts, ("DICETAK OLEH",), support_bill_start)
                                if support_bill_start is not None else None)
            excluded_billing = set()
            if support_bill_start is not None:
                stop = support_bill_end if support_bill_end is not None else len(texts) - 1
                excluded_billing = set(range(support_bill_start, stop + 1))
                report.warning(f"Halaman billing dikecualikan dari dokumen penunjang {path.name}")
                logging.warning("Patient %s excluded billing pages %s-%s from support PDF %s",
                                patient_dir.name, support_bill_start + 1, stop + 1, path.name)
            for i, text in enumerate(texts):
                if i not in excluded_billing:
                    auxiliary.append((reader, i, text, path.name))
                    support_page_keys.add((id(reader), i))

        sep = find_page(main_texts, KEYWORDS["sep"])
        req = find_page(main_texts, KEYWORDS["request"])
        summary = find_page(main_texts, KEYWORDS["summary"])
        bill_start = find_page(main_texts, KEYWORDS["billing"])
        bill_end = find_page(main_texts, ("DICETAK OLEH",), bill_start) if bill_start is not None else None
        used_main: set[int] = set()
        used_aux: set[tuple[int, int]] = set()
        ordered: list[tuple[PdfReader, int, str]] = []
        source_2_reader_ids = {id(reader) for _, reader, _ in docs_2}

        def aux_match(words: tuple[str, ...]) -> Optional[tuple[PdfReader, int, str, str]]:
            return next((entry for entry in auxiliary if id(entry[0]) not in source_2_reader_ids
                         and any(normalized(k) in normalized(entry[2]) for k in words)), None)

        if sep is not None:
            ordered.append(records[sep]); used_main.add(sep)
            report.ok("SEP identified")
        else:
            entry = aux_match(KEYWORDS["sep"])
            if entry:
                ordered.append((entry[0], entry[1], entry[2])); used_aux.add((id(entry[0]), entry[1]))
                report.ok("SEP identified")
            else:
                report.error("SEP tidak ditemukan")

        if req is not None:
            ordered.append(records[req]); used_main.add(req)
            if req + 1 < len(records):
                ordered.append(records[req + 1]); used_main.add(req + 1)
            else:
                report.error("Halaman lanjutan surat rawat inap tidak tersedia")
            report.ok("Inpatient request identified")
        else:
            entry = aux_match(KEYWORDS["request"])
            if entry:
                ordered.append((entry[0], entry[1], entry[2])); used_aux.add((id(entry[0]), entry[1]))
                if entry[1] + 1 < len(entry[0].pages):
                    ordered.append((entry[0], entry[1] + 1, "")); used_aux.add((id(entry[0]), entry[1] + 1))
                report.ok("Inpatient request identified")
            else:
                report.error("Surat Permintaan Rawat Inap tidak ditemukan")

        # Triage often spans several pages. Treat 2.pdf as the complete triage packet
        # when its first page identifies an episode and its later pages contain triage fields.
        triage_record = next((e for e in auxiliary if id(e[0]) in source_2_reader_ids
                              and any(normalized(k) in normalized(e[2]) for k in KEYWORDS["triage"])), None)
        triage_reader = triage_record[0] if triage_record else None
        triage_main = [i for i, t in enumerate(main_texts) if any(normalized(k) in normalized(t) for k in KEYWORDS["triage"])]
        if triage_main:
            for i in triage_main:
                if i not in used_main:
                    ordered.append(records[i]); used_main.add(i)
            report.ok("Triage identified")
        elif triage_reader:
            # Its pages are placed as one complete packet immediately before the summary.
            report.ok("Triage identified")
        else:
            if source_2_files:
                report.error("Halaman triage tidak ditemukan pada file bernama dasar 2")
            else:
                report.warning("File bernama dasar 2 tidak tersedia; deteksi triage dari file tersebut dilewati")

        if summary is None:
            report.error("Ringkasan Pasien Pulang tidak ditemukan")
        else:
            report.ok(f"Ringkasan Pasien Pulang ditemukan pada halaman {summary + 1}")
            logging.info("Patient %s summary page found at %s", patient_dir.name, summary + 1)

        # Preserve main PDF order, inserting every base-name-2 page immediately before the summary.
        inserted_2_count = 0
        for i, record in enumerate(records):
            if i == summary and source_2_files:
                for _, reader_2, texts_2 in docs_2:
                    for page_index, text in enumerate(texts_2):
                        key = (id(reader_2), page_index)
                        if key not in used_aux:
                            ordered.append((reader_2, page_index, text))
                            used_aux.add(key)
                            inserted_2_count += 1
                logging.info("Patient %s inserted %d pages from base-name-2 PDFs before summary page %d",
                             patient_dir.name, inserted_2_count, i + 1)
                report.ok(f"{inserted_2_count} halaman file 2 disisipkan sebelum ringkasan halaman {i + 1}")
            if i not in used_main and not (bill_start is not None and bill_end is not None and bill_start <= i <= bill_end):
                ordered.append(record)

        # Append all other PDF pages so supporting documents are never lost.
        for reader, page, text, _origin in auxiliary:
            key = (id(reader), page)
            if key not in used_aux:
                ordered.append((reader, page, text)); used_aux.add(key)

        if bill_start is not None and bill_end is not None:
            ordered.extend(records[bill_start:bill_end + 1])
            report.ok("Billing and Dicetak Oleh identified")
        else:
            if bill_start is None:
                report.error("Billing tidak ditemukan")
            if bill_end is None:
                report.error("Dicetak Oleh tidak ditemukan; rentang billing tidak lengkap")

        if not ordered:
            report.error("Tidak ada halaman yang dapat diproses")
            return report
        page_keys = [(id(reader), page) for reader, page, _ in ordered]
        if len(page_keys) != len(set(page_keys)):
            report.error("Halaman duplikat terdeteksi pada susunan final")
        expected_pages = len(main_reader.pages) + len({(id(reader), page) for reader, page, _, _ in auxiliary})
        if len(ordered) != expected_pages:
            report.error(f"Jumlah halaman tidak sesuai: tersusun {len(ordered)}, diharapkan {expected_pages}")
        billing_position = next((i for i, (reader, page, _) in enumerate(ordered)
                                 if reader is main_reader and page == bill_start), None)
        support_positions = [i for i, key in enumerate(page_keys) if key in support_page_keys]
        if support_page_keys and (billing_position is None or len(support_positions) != len(support_page_keys)
                                  or max(support_positions) >= billing_position):
            report.error("Dokumen penunjang PDF berawalan 4 tidak berada sebelum billing")
        elif support_page_keys:
            report.ok(f"{len(support_page_keys)} halaman PDF berawalan 4 disisipkan sebelum billing")
            logging.info("Patient %s inserted %d support pages before billing page %s",
                         patient_dir.name, len(support_page_keys), (bill_start or 0) + 1)
        if report.errors:
            logging.error("Patient %s not published because validation failed: %s", patient_dir.name, "; ".join(report.errors))
            return report

        existing = [path for path in (final_inside, final_root) if path.exists()]
        require_triage = bool(source_2_files or triage_main)
        if existing and all(output_has_required_order(path, expected_pages, require_triage) for path in existing):
            if not final_inside.exists() and final_root.exists():
                shutil.copy2(final_root, final_inside)
            if not final_root.exists() and final_inside.exists():
                shutil.copy2(final_inside, final_root)
            report.ok("Existing final PDF passed order validation")
            report.ok("Final PDF available in patient folder and root")
            return report
        if existing:
            report.ok("Existing output failed order validation and will be rebuilt")

        writer = PdfWriter()
        for reader, page_index, _ in ordered:
            writer.add_page(reader.pages[page_index])
        fd, temp_name = tempfile.mkstemp(prefix=".simpel-", suffix=".pdf", dir=patient_dir)
        os.close(fd)
        temp_path = Path(temp_name)
        try:
            with temp_path.open("wb") as out:
                writer.write(out)
            # Validate page count and readability before publishing either copy.
            check = PdfReader(str(temp_path), strict=True)
            if len(check.pages) != len(ordered) or len(check.pages) == 0:
                raise ValueError("Validasi jumlah halaman gagal")
            with fitz.open(temp_path) as check_doc:
                if check_doc.page_count != len(ordered):
                    raise ValueError("Validasi PyMuPDF gagal")
            os.chmod(temp_path, 0o644)
            os.replace(temp_path, final_inside)
        finally:
            temp_path.unlink(missing_ok=True)
        shutil.copy2(final_inside, final_root)
        report.ok("PDF merged and validated successfully")
        report.ok("Final PDF copied to root")
        if report.errors:
            logging.error("Patient %s completed with errors: %s", patient_dir.name, "; ".join(report.errors))
        else:
            logging.info("Patient %s completed successfully", patient_dir.name)
    except Exception as exc:
        logging.exception("Patient processing failed: %s", patient_dir.name)
        report.error(f"Pemrosesan gagal: {exc}")
    return report


def patient_folders() -> list[Path]:
    folders = []
    for path in ROOT_DIR.iterdir():
        if not path.is_dir():
            continue
        lower_name = path.name.lower()
        if lower_name in OUTPUT_DIR_NAMES or lower_name in SYSTEM_DIR_NAMES or path.name.startswith("."):
            logging.info("Skipped root folder %s: excluded application/system directory", path.name)
            continue
        if not (path / "345.pdf").is_file():
            logging.info("Skipped root folder %s: 345.pdf not found; not a patient folder", path.name)
            continue
        folders.append(path)
    folders = sorted(folders, key=lambda p: p.name.casefold())
    logging.info("Patient folders discovered: %s", [folder.name for folder in folders])
    return folders


def resolve_root_dir() -> Path:
    """Resolve the patient-data directory without depending on launch location."""
    if not getattr(sys, "frozen", False):
        return APP_DIR

    current_dir = Path.cwd().resolve()

    def contains_patient_folder(directory: Path) -> bool:
        try:
            return any(child.is_dir() and (child / "345.pdf").is_file() for child in directory.iterdir())
        except OSError:
            return False

    if contains_patient_folder(current_dir):
        return current_dir
    if contains_patient_folder(APP_DIR):
        return APP_DIR
    if contains_patient_folder(APP_DIR.parent):
        return APP_DIR.parent
    return current_dir


def main() -> int:
    global ROOT_DIR
    started_at = time.perf_counter()
    try:
        logging.basicConfig(
            filename=LOG_PATH, level=logging.INFO,
            format="%(asctime)s %(levelname)s %(message)s", encoding="utf-8",
        )
        logging.info("SIMPEL MERGER started")
        ROOT_DIR = resolve_root_dir()
        logging.info("Application directory: %s", APP_DIR)
        logging.info("Patient data directory: %s", ROOT_DIR)
        folders = patient_folders()
        logging.info("Patient folders discovered: %d", len(folders))
        print(f"Total folder pasien: {len(folders)}")
        print(f"Daftar folder: {[folder.name for folder in folders]}")
        failures = 0
        for folder in folders:
            report = process_patient(folder)
            report.print()
            failures += bool(report.errors)
        return 1 if failures else 0
    finally:
        elapsed = time.perf_counter() - started_at
        logging.info("SIMPEL MERGER finished | Total execution time: %.2f seconds", elapsed)
        print(f"Total execution time: {elapsed:.2f} seconds")


if __name__ == "__main__":
    raise SystemExit(main())
