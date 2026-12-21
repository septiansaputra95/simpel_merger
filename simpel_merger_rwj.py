#!/usr/bin/env python3
"""SIMPEL MERGER RWJ: dynamic outpatient PDF assembly."""

from __future__ import annotations

import logging
import os
import sys
import tempfile
import time
import argparse
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from pypdf import PdfReader, PdfWriter

from simpel_merger import (
    convert_images,
    normalized,
    rename_images,
    scan_pdf,
)


if getattr(sys, "frozen", False):
    APP_DIR = Path(sys.executable).resolve().parent
else:
    APP_DIR = Path(__file__).resolve().parent

ROOT_DIR = APP_DIR
LOG_PATH = APP_DIR / "simpel_merger_rwj.log"
EXCLUDED_DIRS = {"venv", "docs", "__pycache__", "build", "dist"}
SEP_MARKERS = ("SURAT ELIGIBILTAS PESERTA", "SURAT ELEGIBILITAS PESERTA")
SUMMARY_MARKERS = ("RINGKASAN RAWAT JALAN",)
BILLING_MARKERS = ("DETAIL TAGIHAN OUTPATIENT",)
PRINTED_MARKERS = ("DICETAK OLEH",)


@dataclass
class FolderReport:
    patient: str
    lines: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def ok(self, message: str) -> None:
        self.lines.append(f"[OK] {message}")

    def error(self, message: str) -> None:
        self.errors.append(message)
        self.lines.append(f"[ERROR] {message}")

    def warning(self, message: str) -> None:
        self.warnings.append(message)
        self.lines.append(f"[WARN] {message}")

    def print(self, index: int, total: int) -> None:
        print(f"\n[{index}/{total}] Memproses: {self.patient}")
        for line in self.lines:
            print(line)
        status = "FAILED" if self.errors else "SUCCESS"
        print(f"[{status}] {self.patient}.pdf")


def _has_patient_source(directory: Path) -> bool:
    try:
        return any(
            child.is_dir()
            and any(p.is_file() and p.suffix.lower() == ".pdf" and p.name.startswith("1")
                    for p in child.iterdir())
            for child in directory.iterdir()
        )
    except OSError:
        return False


def resolve_root_dir() -> Path:
    """Use the script directory normally, or locate patient data for frozen runs."""
    if not getattr(sys, "frozen", False):
        return APP_DIR
    current_dir = Path.cwd().resolve()
    for candidate in (current_dir, APP_DIR, APP_DIR.parent):
        if _has_patient_source(candidate):
            return candidate
    return current_dir


def patient_folders(root_dir: Path) -> list[Path]:
    folders: list[Path] = []
    for path in root_dir.iterdir():
        if not path.is_dir():
            continue
        if path.name.casefold() in EXCLUDED_DIRS or path.name.startswith("."):
            logging.info("Skip directory %s: excluded application directory", path.name)
            continue
        has_primary = any(
            file.is_file() and file.suffix.lower() == ".pdf" and file.name.startswith("1")
            for file in path.iterdir()
        )
        if not has_primary:
            logging.info("Skip directory %s: no PDF whose name starts with 1", path.name)
            continue
        folders.append(path)
    return sorted(folders, key=lambda item: item.name.casefold())


def _pdf_sources(patient_dir: Path, final_path: Path) -> tuple[list[Path], list[Path]]:
    pdfs = sorted(
        (path for path in patient_dir.iterdir()
         if path.is_file() and path.suffix.lower() == ".pdf"
         and not path.name.startswith(".simpel-")),
        key=lambda item: item.name.casefold(),
    )
    # The final is stored in ROOT_DIR, but also exclude prior copies accidentally
    # placed in the patient folder so a rerun never treats output as a source.
    patient_output_names = {patient_dir.name.casefold(), patient_dir.name.split(" ", 1)[0].casefold()}
    pdfs = [p for p in pdfs if p.resolve() != final_path.resolve()
            and p.stem.casefold() not in patient_output_names]
    support = [p for p in pdfs if p.name.startswith("4.")]
    main_sources = [p for p in pdfs if p not in support]
    return main_sources, support


def process_patient(patient_dir: Path, root_dir: Path) -> FolderReport:
    report = FolderReport(patient_dir.name)
    final_path = root_dir / f"{patient_dir.name}.pdf"
    main_sources, _initial_support = _pdf_sources(patient_dir, final_path)
    primary_sources = [path for path in main_sources if path.name.startswith("1")]
    if not primary_sources:
        report.error("PDF sumber berawalan 1 tidak ditemukan")
        logging.error("Patient %s has no primary PDF beginning with 1", patient_dir.name)
        return report
    report.ok(f"PDF sumber utama ditemukan: {[path.name for path in primary_sources]}")

    images = rename_images(patient_dir, report)
    convert_images(patient_dir, images, report)
    if report.errors:
        logging.error("Patient %s stopped after image conversion/rename errors: %s",
                      patient_dir.name, "; ".join(report.errors))
        return report

    try:
        # Read control PDFs separately so every page can be inserted as one block
        # immediately before the detected summary page.
        control_paths = sorted(
            (path for path in main_sources if path.name.startswith("2")),
            key=lambda item: (item.name.casefold(), item.name),
        )
        if control_paths:
            logging.info("Patient %s: control sources detected: %s",
                         patient_dir.name, [path.name for path in control_paths])
            report.ok(f"PDF Surat Kontrol terdeteksi: {[path.name for path in control_paths]}")
        else:
            logging.info("Patient %s: no PDF source beginning with 2", patient_dir.name)
            report.warning("PDF Surat Kontrol berawalan 2 tidak ditemukan; proses dilanjutkan")

        # Scan non-control sources normally. A malformed control PDF is isolated
        # and reported without preventing other patient documents from merging.
        source_docs: list[tuple[Path, PdfReader, list[str]]] = []
        for path in (p for p in main_sources if not p.name.startswith("2")):
            reader, texts = scan_pdf(path, report)
            source_docs.append((path, reader, texts))

        control_docs: list[tuple[Path, PdfReader, list[str]]] = []
        for path in control_paths:
            try:
                reader, texts = scan_pdf(path, report)
                if not reader.pages:
                    raise ValueError("PDF tidak memiliki halaman")
                control_docs.append((path, reader, texts))
                logging.info("Patient %s: control PDF valid: %s (%d pages)",
                             patient_dir.name, path.name, len(reader.pages))
                report.ok(f"PDF Surat Kontrol valid: {path.name} ({len(reader.pages)} halaman)")
            except Exception as exc:
                logging.exception("Patient %s: invalid control PDF %s", patient_dir.name, path.name)
                report.warning(f"PDF Surat Kontrol tidak dapat dibaca ({path.name}): {exc}; dilewati")

        # Refresh the support set after image conversion, then use filename order.
        _, support_paths = _pdf_sources(patient_dir, final_path)
        support_docs: list[tuple[Path, PdfReader, list[str]]] = []
        for path in support_paths:
            reader, texts = scan_pdf(path, report)
            support_docs.append((path, reader, texts))

        main_records: list[tuple[PdfReader, int, str, Path]] = []
        control_records: list[tuple[PdfReader, int, str, Path]] = []
        support_records: list[tuple[PdfReader, int, str, Path]] = []
        for path, reader, texts in source_docs:
            main_records.extend((reader, i, text, path) for i, text in enumerate(texts))
        for path, reader, texts in control_docs:
            control_records.extend((reader, i, text, path) for i, text in enumerate(texts))
        for path, reader, texts in support_docs:
            support_records.extend((reader, i, text, path) for i, text in enumerate(texts))
        all_records = main_records + control_records + support_records

        def record_match(markers: tuple[str, ...], records: list[tuple[PdfReader, int, str, Path]]):
            for record in records:
                text = normalized(record[2])
                if any(normalized(marker) in text for marker in markers):
                    return record
            return None

        sep = record_match(SEP_MARKERS, all_records)
        # The insertion target must be a non-control page. Otherwise a marker
        # printed inside a control attachment could move that page out of its block.
        summary = record_match(SUMMARY_MARKERS, main_records + support_records)
        if sep is None:
            report.error("Halaman Surat Eligibilitas Peserta tidak ditemukan")
        else:
            report.ok("SEP ditemukan")
        if summary is None:
            report.error("Halaman Ringkasan Rawat Jalan tidak ditemukan")
        else:
            report.ok(f"Ringkasan Rawat Jalan ditemukan pada {summary[3].name}, halaman {summary[1] + 1}")
            logging.info("Patient %s: summary marker at %s page %d",
                         patient_dir.name, summary[3].name, summary[1] + 1)

        billing_start = record_match(BILLING_MARKERS, all_records)
        billing_records: list[tuple[PdfReader, int, str, Path]] = []
        billing_page_keys: set[tuple[int, int]] = set()
        if billing_start is not None:
            same_file_records = [r for r in all_records if r[0] is billing_start[0] and r[3] == billing_start[3]]
            start_position = next(i for i, r in enumerate(same_file_records)
                                  if r[1] == billing_start[1])
            printed_position = next((i for i in range(start_position, len(same_file_records))
                                     if any(normalized(marker) in normalized(same_file_records[i][2])
                                            for marker in PRINTED_MARKERS)), None)
            end_position = printed_position if printed_position is not None else len(same_file_records) - 1
            billing_records = same_file_records[start_position:end_position + 1]
            billing_page_keys = {(id(r[0]), r[1]) for r in billing_records}
            report.ok(f"Billing ditemukan pada halaman sumber {billing_start[1] + 1}")
            if printed_position is None:
                report.warning("Dicetak Oleh tidak ditemukan; halaman billing sampai akhir file disimpan")
            logging.info("Patient %s billing starts at source page %s and includes %s pages",
                         patient_dir.name, billing_start[1] + 1, len(billing_records))
        else:
            report.warning("DETAIL TAGIHAN OUTPATIENT tidak ditemukan; proses dilanjutkan tanpa billing")

        if report.errors:
            logging.error("Patient %s not published: %s", patient_dir.name, "; ".join(report.errors))
            return report

        selected: list[tuple[PdfReader, int, str, Path]] = [sep]
        selected_keys = {(id(sep[0]), sep[1])}
        for record in control_records:
            key = (id(record[0]), record[1])
            if key not in selected_keys and key not in billing_page_keys:
                selected.append(record)
                selected_keys.add(key)
        if control_records:
            report.ok(f"{len(control_records)} halaman Surat Kontrol disisipkan sebelum Ringkasan Rawat Jalan")
            logging.info("Patient %s: inserted %d control pages before summary page %d",
                         patient_dir.name, len(control_records), summary[1] + 1)
        if summary is not None and (id(summary[0]), summary[1]) not in selected_keys:
            selected.append(summary)
            selected_keys.add((id(summary[0]), summary[1]))

        # Preserve all remaining non-billing pages from the non-4 source PDFs.
        for record in main_records:
            key = (id(record[0]), record[1])
            if key not in selected_keys and key not in billing_page_keys:
                selected.append(record)
                selected_keys.add(key)

        # Append all 4.* supporting PDFs in ascending filename/page order.
        support_count = 0
        for record in support_records:
            key = (id(record[0]), record[1])
            if key not in selected_keys and key not in billing_page_keys:
                selected.append(record)
                selected_keys.add(key)
                support_count += 1
        report.ok(f"{support_count} halaman dokumen penunjang berawalan 4 digabungkan")

        # Keep any billing pages encountered in a 4.* document for the final block.
        if billing_records:
            for record in billing_records:
                key = (id(record[0]), record[1])
                if key not in selected_keys:
                    selected.append(record)
                    selected_keys.add(key)

        # Billing pages from the selected billing source always end the PDF.
        if billing_records:
            selected = [record for record in selected
                        if (id(record[0]), record[1]) not in billing_page_keys]
            selected.extend(billing_records)

        expected_keys = {(id(r[0]), r[1]) for r in all_records}
        if len(selected_keys) < len(expected_keys):
            # Ensure every ordinary page remains present; billing pages are appended last.
            for record in all_records:
                key = (id(record[0]), record[1])
                if key not in selected_keys and key not in billing_page_keys:
                    selected.append(record)
                    selected_keys.add(key)
        page_keys = [(id(record[0]), record[1]) for record in selected]
        if len(page_keys) != len(set(page_keys)):
            raise ValueError("Halaman duplikat terdeteksi dalam hasil RWJ")
        if len(selected) != len(expected_keys):
            raise ValueError(f"Jumlah halaman tidak cocok: {len(selected)} dari {len(expected_keys)}")

        writer = PdfWriter()
        for reader, page_index, _text, _path in selected:
            writer.add_page(reader.pages[page_index])

        fd, temp_name = tempfile.mkstemp(prefix=".simpel-rwj-", suffix=".pdf", dir=root_dir)
        os.close(fd)
        temp_path = Path(temp_name)
        try:
            with temp_path.open("wb") as output:
                writer.write(output)
            check = PdfReader(str(temp_path), strict=True)
            if len(check.pages) != len(selected) or not check.pages:
                raise ValueError("Validasi jumlah halaman PDF hasil gagal")
            with __import__("pymupdf").open(temp_path) as check_doc:
                if check_doc.page_count != len(selected):
                    raise ValueError("Validasi PyMuPDF PDF hasil gagal")
            os.chmod(temp_path, 0o644)
            os.replace(temp_path, final_path)
        finally:
            temp_path.unlink(missing_ok=True)
        report.ok(f"PDF tervalidasi dan disimpan: {final_path.name}")
        logging.info("Patient %s completed: %s (%d pages)", patient_dir.name, final_path, len(selected))
    except Exception as exc:
        report.error(f"Pemrosesan gagal: {exc}")
        logging.exception("RWJ patient %s failed", patient_dir.name)
    return report


def main(root_override: Optional[Path] = None) -> int:
    global ROOT_DIR
    started = time.perf_counter()
    try:
        logging.basicConfig(
            filename=LOG_PATH,
            level=logging.INFO,
            format="%(asctime)s %(levelname)s %(message)s",
            encoding="utf-8",
        )
        print("=" * 40)
        print("       SIMPEL MERGER RWJ")
        print("=" * 40)
        ROOT_DIR = (root_override.expanduser().resolve() if root_override else resolve_root_dir())
        if not ROOT_DIR.is_dir():
            raise NotADirectoryError(f"Root directory tidak ditemukan: {ROOT_DIR}")
        folders = patient_folders(ROOT_DIR)
        logging.info("SIMPEL MERGER RWJ started; root=%s; folders=%d", ROOT_DIR, len(folders))
        print(f"[INFO] Ditemukan {len(folders)} folder pasien.")
        failures = 0
        for index, folder in enumerate(folders, 1):
            report = process_patient(folder, ROOT_DIR)
            report.print(index, len(folders))
            failures += bool(report.errors)
        print("\n========================================")
        print("SELURUH PROSES SELESAI")
        print("========================================")
        return 1 if failures else 0
    finally:
        elapsed = time.perf_counter() - started
        logging.info("SIMPEL MERGER RWJ finished | Total execution time: %.2f seconds", elapsed)
        print(f"Total execution time: {elapsed:.2f} seconds")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Gabungkan dokumen pasien rawat jalan.")
    parser.add_argument("--root", type=Path, help="Folder root data pasien (default: folder aplikasi)")
    arguments = parser.parse_args()
    raise SystemExit(main(arguments.root))
