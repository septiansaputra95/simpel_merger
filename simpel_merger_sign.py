#!/usr/bin/env python3
"""Add matched doctor signature images to safely copied 0174 PDFs."""
from __future__ import annotations

import difflib
import io
import logging
import os
import re
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

import pymupdf as fitz
from PIL import Image

ROOT_DIR = (Path(sys.executable).resolve().parent if getattr(sys, "frozen", False)
            else Path(__file__).resolve().parent)
SIGN_DIR = ROOT_DIR / "sign"
LOG_PATH = ROOT_DIR / "simpel_merger_sign.log"
MARKER_RE = re.compile(r"tanda\s*tangan\s*&\s*nama\s*jelas\s*dokter", re.I)
DOCTOR_RE = re.compile(r"^\s*[\(\[]?\s*dr\.?\s+[\w'’-]+(?:[\s,.'’()-]+[\w'’()-]+){0,9}", re.I)
OUTPUT_SUFFIX = "_signed"
OPTIMIZED_SUFFIX = "_signed_optimized"
CURRENT_OUTPUT_SUFFIX = "_signed_06"


@dataclass
class DoctorArea:
    name: str
    page_index: int
    name_rect: fitz.Rect
    marker_rect: fitz.Rect
    pdf_path: Path | None = None
    normalized: str = ""
    search_rect: fitz.Rect | None = None
    source_lines: tuple[str, ...] = ()


@dataclass
class SignaturePlacement:
    upper_text: str
    upper_rect: fitz.Rect
    candidate_rect: fitz.Rect
    available_width: float
    available_height: float
    reason: str = ""


def normalized_name(value: str) -> str:
    value = re.sub(r"(?i)\bdr\.?\s*", " ", value)
    value = re.sub(r"\([^)]*\)|\b(?:sp\.?|m\.?kes|m\.?biomed|mars|m\.?kes)\b", " ", value, flags=re.I)
    value = re.sub(r"[^a-z0-9]+", " ", value.casefold())
    return " ".join(value.split())


def blocks_with_rect(page: fitz.Page) -> list[tuple[str, fitz.Rect]]:
    result = []
    for block in page.get_text("blocks"):
        x0, y0, x1, y1, text = block[:5]
        if text.strip():
            result.append((text.strip(), fitz.Rect(x0, y0, x1, y1)))
    return sorted(result, key=lambda item: (item[1].y0, item[1].x0))


def page_lines(page: fitz.Page) -> list[tuple[str, fitz.Rect]]:
    """Return text lines and their actual PyMuPDF page-coordinate rectangles."""
    lines = []
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            text = "".join(span["text"] for span in line["spans"]).strip()
            if text:
                lines.append((text, fitz.Rect(line["bbox"])))
    return sorted(lines, key=lambda item: (round(item[1].y0, 1), item[1].x0))


def rect_union(rects: list[fitz.Rect]) -> fitz.Rect:
    result = fitz.Rect(rects[0])
    for rect in rects[1:]:
        result |= rect
    return result


def related_lines(first: fitz.Rect, next_rect: fitz.Rect, page_width: float) -> bool:
    vertical_gap = next_rect.y0 - first.y1
    x_overlap = min(first.x1, next_rect.x1) - max(first.x0, next_rect.x0)
    aligned = x_overlap > 0 or abs(first.x0 - next_rect.x0) <= page_width * .12
    return -2 <= vertical_gap <= max(18, first.height * 1.8) and aligned


def find_doctors(page: fitz.Page, page_index: int, pdf_path: Path | None = None) -> list[DoctorArea]:
    lines = page_lines(page)
    page_width, page_height = page.rect.width, page.rect.height
    # Build short geometrically related line groups so markers broken by line
    # wraps are found without matching unrelated text elsewhere on the page.
    marker_hits: list[tuple[str, fitz.Rect, int]] = []
    for start, (text, rect) in enumerate(lines):
        # A wrapped marker begins with its distinctive label; do not let the
        # tail of a wrapped doctor name join with the marker as a false hit.
        if not re.match(r"(?i)^\s*[^\w]*tanda\b", text):
            continue
        if re.search(r"(?i)\b(?:dr\.?|drg\.?)\s+", text):
            continue
        combined = text
        group_rects = [rect]
        for end in range(start, min(len(lines), start + 4)):
            if end > start:
                next_text, next_rect = lines[end]
                if re.search(r"(?i)\b(?:dr\.?|drg\.?)\s+", next_text):
                    break
                vertical_gap = next_rect.y0 - group_rects[-1].y1
                horizontal_overlap = min(group_rects[-1].x1, next_rect.x1) - max(group_rects[-1].x0, next_rect.x0)
                aligned = horizontal_overlap > 0 or abs(group_rects[-1].x0 - next_rect.x0) <= page_width * .08
                if not aligned or vertical_gap < -2 or vertical_gap > max(6, group_rects[-1].height * .75):
                    break
                combined += " " + next_text
                group_rects.append(next_rect)
            if MARKER_RE.search(re.sub(r"\s+", " ", combined)):
                marker_hits.append((combined, rect_union(group_rects), start))
                break
    # De-duplicate overlapping groups for one marker, while preserving separate
    # occurrences that have distinct vertical coordinates.
    markers: list[tuple[str, fitz.Rect, int]] = []
    for marker in marker_hits:
        if not any(abs(marker[1].y0 - prior[1].y0) < 3 and abs(marker[1].x0 - prior[1].x0) < 3 for prior in markers):
            markers.append(marker)
    found: list[DoctorArea] = []
    for marker_text, marker_rect, marker_start in markers:
        logging.info("Penanda halaman %d teks=%r bbox=%s", page_index + 1, marker_text, marker_rect)
        candidates = []
        # Search a proportional, bounded region first, then expand twice only
        # when necessary. All candidate text remains above this marker.
        for height_fraction in (.22, .34, .46):
            search_rect = fitz.Rect(0, max(0, marker_rect.y0 - page_height * height_fraction),
                                    page_width, marker_rect.y0)
            nearby = [(index, text, rect) for index, (text, rect) in enumerate(lines)
                      if rect.y1 <= marker_rect.y0 + 1 and rect.y0 >= search_rect.y0]
            logging.info("Area pencarian halaman %d bbox=%s baris=%s", page_index + 1, search_rect,
                         [(text, rect) for _, text, rect in nearby])
            for pos, (line_index, text, rect) in enumerate(nearby):
                if not re.match(r"(?i)^\s*[\(\[]?\s*dr\.?\s+", text):
                    continue
                joined = [text]
                joined_rects = [rect]
                prior_index = line_index
                for next_index, next_text, next_rect in nearby[pos + 1:pos + 4]:
                    if next_index <= prior_index or not related_lines(joined_rects[-1], next_rect, page_width):
                        break
                    # Stop before another doctor or unrelated prose starts.
                    if re.match(r"(?i)^\s*[\(\[]?\s*(?:dr\.?|drg\.?)\s+", next_text):
                        break
                    if re.search(r"(?i)\b(?:tanda|nama\s+jelas|dokter)\b", next_text):
                        break
                    if len(normalized_name(" ".join(joined + [next_text])).split()) > 12:
                        break
                    joined.append(next_text)
                    joined_rects.append(next_rect)
                    prior_index = next_index
                raw = re.sub(r"\s+", " ", " ".join(joined)).strip(" ,.-()[]")
                dm = DOCTOR_RE.match(raw)
                if not dm:
                    continue
                name = dm.group(0).strip(" ,.-()[]")
                core = normalized_name(name)
                if len(core.split()) >= 2:
                    name_rect = rect_union(joined_rects[:max(1, len(dm.group(0).split()))])
                    distance = marker_rect.y0 - name_rect.y1
                    x_distance = abs((name_rect.x0 + name_rect.x1) / 2 - (marker_rect.x0 + marker_rect.x1) / 2)
                    candidates.append((distance, x_distance, name, name_rect, search_rect, tuple(joined)))
            if candidates:
                break
        if not candidates:
            logging.warning("Halaman %d penanda=%s: nama tidak ditemukan; area terbatas di atas penanda diperiksa", page_index + 1, marker_rect)
            continue
        candidates.sort(key=lambda item: (item[0], item[1]))
        best = candidates[0]
        if len(candidates) > 1 and abs(candidates[1][0] - best[0]) <= 3 and abs(candidates[1][1] - best[1]) <= page_width * .04:
            logging.warning("Halaman %d penanda=%s: kandidat ambigu %s", page_index + 1, marker_rect,
                            [(c[2], c[0], c[1]) for c in candidates[:2]])
            continue
        distance, x_distance, name, name_rect, search_rect, source_lines = best
        logging.info("Kandidat dipilih halaman %d nama=%r jarak_vertikal=%.2f jarak_horizontal=%.2f baris=%s alasan=terdekat dan sejajar",
                     page_index + 1, name, distance, x_distance, source_lines)
        found.append(DoctorArea(name, page_index, name_rect, marker_rect, pdf_path,
                                normalized_name(name), search_rect, source_lines))
    return found


def png_candidates() -> list[tuple[Path, str]]:
    result = []
    if SIGN_DIR.is_dir():
        for path in SIGN_DIR.iterdir():
            if path.is_file() and path.suffix.casefold() == ".png":
                try:
                    with Image.open(path) as image:
                        image.verify()
                    result.append((path.resolve(), normalized_name(path.stem)))
                except Exception as exc:
                    logging.warning("PNG tidak valid %s: %s", path, exc)
    return sorted(result, key=lambda item: item[0].name.casefold())


def match_png(name: str, candidates: list[tuple[Path, str]]) -> Path | None:
    target = normalized_name(name)
    target_tokens = set(target.split())
    scored = []
    for path, candidate in candidates:
        tokens = set(candidate.split())
        overlap = len(target_tokens & tokens) / max(1, min(len(target_tokens), len(tokens)))
        seq = difflib.SequenceMatcher(None, target, candidate).ratio()
        score = max(overlap, seq)
        # Require at least two core tokens and strong token agreement. Ignore specialty suffixes.
        if len(target_tokens & tokens) >= 2 and overlap >= .8:
            scored.append((score, path))
    scored.sort(key=lambda row: (-row[0], row[1].name.casefold()))
    logging.info("PNG candidates for %r: %s", name, [(p.name, round(s, 3)) for s, p in scored])
    if not scored or (len(scored) > 1 and abs(scored[0][0] - scored[1][0]) < .015):
        return None
    return scored[0][1]


def find_upper_text(page: fitz.Page, area: DoctorArea) -> tuple[str, fitz.Rect] | None:
    """Choose the nearest horizontally related text line above the doctor name."""
    page_width, page_height = page.rect.width, page.rect.height
    max_distance = page_height * .18
    choices = []
    for text, rect in page_lines(page):
        if rect.y1 > area.name_rect.y0 or rect.y0 < area.name_rect.y0 - max_distance:
            continue
        gap = area.name_rect.y0 - rect.y1
        overlap = min(rect.x1, area.name_rect.x1) - max(rect.x0, area.name_rect.x0)
        narrower = min(rect.width, area.name_rect.width)
        horizontal_overlap = overlap / max(1.0, narrower)
        center_delta = abs((rect.x0 + rect.x1) / 2 - (area.name_rect.x0 + area.name_rect.x1) / 2)
        aligned = horizontal_overlap >= .15 or center_delta <= page_width * .08
        if aligned:
            choices.append((gap, center_delta, text, rect))
    if not choices:
        return None
    choices.sort(key=lambda choice: (choice[0], choice[1]))
    gap, center_delta, text, rect = choices[0]
    logging.info("Batas atas dipilih PDF=%s halaman=%d nama=%r teks=%r bbox=%s gap=%.2f center_delta=%.2f",
                 area.pdf_path.name if area.pdf_path else "?", area.page_index + 1,
                 area.name, text, rect, gap, center_delta)
    return text, rect


def calculate_signature_area(page: fitz.Page, area: DoctorArea) -> tuple[SignaturePlacement | None, str]:
    if area.page_index < 0 or area.page_index >= page.parent.page_count:
        return None, "indeks halaman tidak cocok dengan PDF"
    if page.rotation:
        return None, f"halaman berotasi {page.rotation} derajat; koordinat teks perlu pemeriksaan manual"
    upper = find_upper_text(page, area)
    if upper is None:
        return None, "tidak ditemukan teks batas atas yang dekat dan sejajar"
    upper_text, upper_rect = upper
    # PyMuPDF uses a top-left origin with Y increasing downward. The combined
    # signature zone spans the related date/name/marker group, so the signature
    # can cross a controlled portion of the name while remaining above marker.
    available_height = area.marker_rect.y0 - upper_rect.y1
    x0 = max(page.rect.x0, min(upper_rect.x0, area.name_rect.x0, area.marker_rect.x0))
    x1 = min(page.rect.x1, max(upper_rect.x1, area.name_rect.x1, area.marker_rect.x1))
    available_width = x1 - x0
    if available_height <= 0 or available_width <= 0:
        return None, (f"batas atas dan nama bertumpang tindih/tidak sejajar; upper={upper_rect}, "
                      f"nama={area.name_rect}, lebar={available_width:.2f}, tinggi={available_height:.2f}")
    margin_x = min(available_width * .03, 3.0)
    margin_y = min(available_height * .05, 2.0)
    candidate = fitz.Rect(x0 + margin_x, upper_rect.y1 + margin_y,
                          x1 - margin_x, area.marker_rect.y0 - margin_y)
    if candidate.width <= 0 or candidate.height <= 0:
        return None, (f"area hilang setelah margin; upper={upper_rect}, nama={area.name_rect}, "
                      f"kandidat={candidate}")
    return SignaturePlacement(upper_text, upper_rect, candidate, available_width, available_height), ""


def name_readability(page: fitz.Page, name_rect: fitz.Rect, target: fitz.Rect,
                     prepared: Image.Image, render_scale: float = 2.0) -> dict[str, object]:
    """Estimate how much visible signature ink covers the rendered doctor-name glyphs."""
    clip = fitz.Rect(name_rect) | fitz.Rect(target)
    pix = page.get_pixmap(matrix=fitz.Matrix(render_scale, render_scale), clip=clip, alpha=False)
    base = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    overlay_alpha = Image.new("L", base.size, 0)
    resized = prepared.resize((max(1, round(target.width * render_scale)),
                               max(1, round(target.height * render_scale))), Image.Resampling.LANCZOS)
    alpha = resized.getchannel("A")
    left = round(target.x0 * render_scale) - pix.x
    top = round(target.y0 * render_scale) - pix.y
    overlay_alpha.paste(alpha, (left, top))
    base_luma = base.convert("L")
    words = []
    for word in page.get_text("words"):
        text = word[4]
        word_rect = fitz.Rect(word[:4])
        if not word_rect.intersects(name_rect):
            continue
        x0 = max(0, round(word_rect.x0 * render_scale) - pix.x)
        y0 = max(0, round(word_rect.y0 * render_scale) - pix.y)
        x1 = min(pix.width, round(word_rect.x1 * render_scale) - pix.x)
        y1 = min(pix.height, round(word_rect.y1 * render_scale) - pix.y)
        if x1 <= x0 or y1 <= y0:
            continue
        luma_crop = base_luma.crop((x0, y0, x1, y1))
        alpha_crop = overlay_alpha.crop((x0, y0, x1, y1))
        glyph = [value < 185 for value in luma_crop.tobytes()]
        dark_pixels = sum(glyph)
        if dark_pixels:
            coverage = sum(alpha_value for alpha_value, is_glyph in zip(alpha_crop.tobytes(), glyph) if is_glyph) / (255 * dark_pixels)
            words.append((text, round(coverage, 4)))
        luma_crop.close()
        alpha_crop.close()
    resized.close()
    alpha.close()
    base_luma.close()
    overlay_alpha.close()
    base.close()
    pix = None
    if not words:
        return {"readable": False, "average_ink_coverage": 1.0, "max_word_coverage": 1.0,
                "word_coverage": [], "reason": "teks dokter tidak dapat dievaluasi dari render"}
    average = sum(value for _, value in words) / len(words)
    maximum = max(value for _, value in words)
    # Keep most glyph pixels visible overall and in each word. This is a
    # conservative render-based gate; it permits partial bbox overlap.
    readable = average <= .22 and maximum <= .45
    return {"readable": readable, "average_ink_coverage": round(average, 4),
            "max_word_coverage": round(maximum, 4), "word_coverage": words,
            "reason": "signature alpha coverage of rendered glyph pixels"}


def choose_signature_target(page: fitz.Page, area: DoctorArea, placement: SignaturePlacement,
                            prepared: Image.Image) -> tuple[fitz.Rect | None, dict[str, object]]:
    """Try maximum-size targets with progressively smaller name overlap."""
    box = placement.candidate_rect
    best_failure: dict[str, object] = {}
    # The allowed overlap is relative to the measured name height; every
    # candidate is rendered and scored before it can be inserted.
    for overlap_fraction in (.50, .40, .30, .20, .10, 0.0):
        bottom = min(box.y1, area.name_rect.y0 + area.name_rect.height * overlap_fraction)
        safe_top = box.y0
        available_height = bottom - safe_top
        if available_height <= 0:
            continue
        scale = min(box.width / prepared.width, available_height / prepared.height)
        width, height = prepared.width * scale, prepared.height * scale
        target = fitz.Rect((box.x0 + box.x1 - width) / 2, bottom - height,
                           (box.x0 + box.x1 + width) / 2, bottom)
        report = name_readability(page, area.name_rect, target, prepared)
        report.update({"allowed_overlap_fraction": overlap_fraction, "scale": scale,
                       "target_size": (width, height), "target": str(target)})
        best_failure = report
        if report["readable"]:
            return target, report
    return None, best_failure


def prepare_signature_image(image_path: Path, alpha_threshold: int = 12) -> tuple[Image.Image, dict[str, object]]:
    """Crop visual ink from a PNG in memory, preserving transparency and safe padding."""
    with Image.open(image_path) as source:
        source.load()
        original_size = source.size
        has_alpha = "A" in source.getbands() or "transparency" in source.info
        rgba = source.convert("RGBA")
    if has_alpha:
        alpha = rgba.getchannel("A")
        # Alpha <= 12/255 is treated as near-transparent edge noise for bbox
        # discovery only. Original alpha values inside the crop stay untouched.
        mask = alpha.point(lambda value: 255 if value > alpha_threshold else 0)
        visible_bbox = mask.getbbox()
        alpha.close()
        mask.close()
        method = f"alpha > {alpha_threshold}/255"
    else:
        # Opaque images are cropped only when all four corners agree on a
        # background color. Otherwise their bounds are not safe to infer.
        rgb = rgba.convert("RGB")
        w, h = rgb.size
        corners = [rgb.getpixel((x, y)) for x, y in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1))]
        background = tuple(round(sum(color[channel] for color in corners) / 4) for channel in range(3))
        agreement = max(max(abs(color[channel] - background[channel]) for channel in range(3)) for color in corners)
        if agreement > 20:
            rgba.close()
            raise ValueError(f"PNG tanpa alpha dan latar sudut tidak seragam (deviasi {agreement})")
        pix = rgb.load()
        mask = Image.new("L", rgb.size, 0)
        mask_pix = mask.load()
        new_alpha = Image.new("L", rgb.size, 255)
        alpha_pix = new_alpha.load()
        for y in range(h):
            for x in range(w):
                distance = sum((pix[x, y][channel] - background[channel]) ** 2 for channel in range(3)) ** .5
                # Preserve antialiased signature edges while making the agreed
                # background transparent. Require clear contrast to identify ink.
                visible_alpha = max(0, min(255, round((distance - 18) * 255 / 36)))
                alpha_pix[x, y] = visible_alpha
                mask_pix[x, y] = 255 if distance > 28 else 0
        rgba.putalpha(new_alpha)
        visible_bbox = mask.getbbox()
        method = f"corner background {background}; contrast > 28"
        mask.close()
        new_alpha.close()
        rgb.close()
    if visible_bbox is None:
        rgba.close()
        raise ValueError("PNG kosong: tidak ada piksel tanda tangan yang terlihat")
    ink = rgba.crop(visible_bbox)
    ink_width, ink_height = ink.size
    padding = max(1, min(8, round(min(ink_width, ink_height) * .025)))
    prepared = Image.new("RGBA", (ink_width + 2 * padding, ink_height + 2 * padding), (0, 0, 0, 0))
    prepared.alpha_composite(ink, (padding, padding))
    metadata: dict[str, object] = {
        "original_size": original_size,
        "has_alpha": has_alpha,
        "alpha_threshold": alpha_threshold if has_alpha else None,
        "visible_bbox": visible_bbox,
        "ink_size": (ink_width, ink_height),
        "prepared_size": prepared.size,
        "padding": padding,
        "method": method,
    }
    rgba.close()
    ink.close()
    return prepared, metadata


def insert_signature(page: fitz.Page, area: DoctorArea, image_path: Path) -> bool:
    placement, reason = calculate_signature_area(page, area)
    prefix = f"PDF={area.pdf_path.name if area.pdf_path else '?'} halaman={area.page_index + 1} dokter={area.name!r}"
    if placement is None:
        logging.warning("Area tanda tangan tidak aman %s: %s; name_bbox=%s marker_bbox=%s",
                        prefix, reason, area.name_rect, area.marker_rect)
        return False
    box = placement.candidate_rect
    try:
        image, metadata = prepare_signature_image(image_path)
    except Exception as exc:
        logging.warning("PNG gagal diproses PDF=%s halaman=%d dokter=%r PNG=%s alasan=%s",
                        area.pdf_path.name if area.pdf_path else "?", area.page_index + 1,
                        area.name, image_path.name, exc)
        return False
    image_width, image_height = image.size
    ratio = image_width / max(1, image_height)
    target, readability = choose_signature_target(page, area, placement, image)
    if target is None:
        logging.warning("Ukuran/posisi aman tidak ditemukan PDF=%s halaman=%d dokter=%r PNG=%s area=%s "
                        "evaluasi_keterbacaan=%s; tidak disisipkan",
                        area.pdf_path.name if area.pdf_path else "?", area.page_index + 1,
                        area.name, image_path.name, box, readability)
        image.close()
        return False
    scale = target.width / image_width
    width, height = target.width, target.height
    x0, y0 = target.x0, target.y0
    pad = int(metadata["padding"])
    ink_width, ink_height = metadata["ink_size"]
    visual_rect = fitz.Rect(x0 + pad * scale, y0 + pad * scale,
                            x0 + (pad + ink_width) * scale, y0 + (pad + ink_height) * scale)
    page_bounds = fitz.Rect(page.rect)
    text_lines = page_lines(page)
    other_overlaps = [(text, rect) for text, rect in text_lines
                      if rect.intersects(target) and not rect.intersects(placement.upper_rect)
                      and not rect.intersects(area.name_rect) and not rect.intersects(area.marker_rect)]
    checks = {
        "inside_candidate": box.contains(target),
        "visible_ink_inside_candidate": box.contains(visual_rect),
        "inside_page": page_bounds.contains(target),
        "no_upper_overlap": not target.intersects(placement.upper_rect),
        "no_marker_overlap": not target.intersects(area.marker_rect),
        "no_other_text_overlap": not other_overlaps,
        "aspect_ratio_preserved": abs((width / max(height, 1e-9)) - ratio) < 1e-6,
        "name_readable_after_render_estimate": bool(readability["readable"]),
    }
    logging.info("PNG visual %s PNG=%s asli=%s alpha=%s metode=%s bbox_tinta=%s tinta_crop=%s "
                 "padding=%d prepared=%dx%d area=%.2fx%.2f scale=%.6f visual_final=%.2fx%.2f "
                 "canvas_pdf=%.2fx%.2f target=%s visual_bbox=%s upper=%r upper_bbox=%s name_bbox=%s "
                 "marker_bbox=%s name_bbox_overlap=%s keterbacaan=%s checks=%s other_overlaps=%s "
                 "sistem=PyMuPDF top-left, Y bertambah ke bawah",
                 prefix, image_path.name, metadata["original_size"], metadata["has_alpha"], metadata["method"],
                 metadata["visible_bbox"], metadata["ink_size"], pad, image_width, image_height,
                 box.width, box.height, scale, visual_rect.width, visual_rect.height, width, height,
                 target, visual_rect, placement.upper_text, placement.upper_rect, area.name_rect,
                 area.marker_rect, target & area.name_rect, readability, checks, other_overlaps)
    if min(visual_rect.width, visual_rect.height) < 12:
        logging.warning("Tinta tanda tangan terlalu kecil %s PNG=%s tinta=%.2fx%.2f pt area=%s",
                        prefix, image_path.name, visual_rect.width, visual_rect.height, box)
        image.close()
        return False
    if not all(checks.values()):
        logging.warning("Overlap/area tidak aman %s PNG=%s checks=%s", prefix, image_path.name, checks)
        image.close()
        return False
    buffer = io.BytesIO()
    image.save(buffer, format="PNG", optimize=True)
    page.insert_image(target, stream=buffer.getvalue(), keep_proportion=True, overlay=True)
    image.close()
    buffer.close()
    logging.info("Tanda tangan disisipkan %s PNG=%s target=%s tinta=%s upper=%s name=%s marker=%s",
                 prefix, image_path.name, target, visual_rect, placement.upper_rect, area.name_rect, area.marker_rect)
    return True


def scan_target_pdfs() -> list[Path]:
    return sorted((p.resolve() for p in ROOT_DIR.iterdir()
                   if p.is_file() and p.name.startswith("0174") and p.suffix.casefold() == ".pdf"
                   and not re.search(r"_signed(?:_[a-z0-9]+)*$", p.stem, re.I)), key=lambda p: p.name.casefold())


def process_pdf(source: Path, candidates: list[tuple[Path, str]]) -> Path | None:
    output = source.with_name(f"{source.stem}{CURRENT_OUTPUT_SUFFIX}.pdf")
    if output.exists():
        logging.warning("Lewati %s: output sudah ada, pertahankan hasil sebelumnya", source.name)
        return None
    with fitz.open(source) as document:
        original_pages = document.page_count
        changed = False
        detected_doctors: list[DoctorArea] = []
        for page_index, page in enumerate(document):
            areas = find_doctors(page, page_index, source)
            detected_doctors.extend(areas)
            for area in areas:
                logging.info("Dokter %r halaman %d koordinat nama=%s penanda=%s", area.name, page_index + 1,
                             area.name_rect, area.marker_rect)
                candidate = match_png(area.name, candidates)
                if candidate is None:
                    logging.warning("Lewati %r halaman %d: PNG hilang/ambigu", area.name, page_index + 1)
                    continue
                if insert_signature(page, area, candidate):
                    logging.info("Tanda tangan %s disisipkan untuk %r halaman %d", candidate.name, area.name, page_index + 1)
                    changed = True
        if not changed:
            logging.info("Tidak ada tanda tangan aman untuk %s; output tidak dibuat", source.name)
            return None
        fd, tmp_name = tempfile.mkstemp(prefix=f".{output.stem}.", suffix=".tmp.pdf", dir=ROOT_DIR)
        os.close(fd)
        temp = Path(tmp_name)
        try:
            document.save(temp, garbage=4, deflate=True)
            with fitz.open(temp) as check:
                if check.page_count != original_pages:
                    raise ValueError(f"jumlah halaman berubah: {original_pages} menjadi {check.page_count}")
                for page in check:
                    page.get_text("text")
            os.replace(temp, output)
            logging.info("Output tervalidasi: %s (%d halaman)", output, original_pages)
            return output
        finally:
            # Keep a failed temporary PDF for manual inspection; this program
            # never removes files. A successful os.replace moves it to output.
            pass


def main() -> None:
    logging.basicConfig(filename=LOG_PATH, level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s", encoding="utf-8")
    target_pdf_files = scan_target_pdfs()
    logging.info("Root proyek: %s", ROOT_DIR)
    logging.info("PDF target (%d): %s", len(target_pdf_files), [p.name for p in target_pdf_files])
    candidates = png_candidates()
    for index, path in enumerate(target_pdf_files, 1):
        logging.info("Memproses index %d/%d: %s", index, len(target_pdf_files), path.name)
        try:
            process_pdf(path, candidates)
        except Exception:
            logging.exception("PDF gagal diproses, lanjut ke berikutnya: %s", path)


if __name__ == "__main__":
    main()
