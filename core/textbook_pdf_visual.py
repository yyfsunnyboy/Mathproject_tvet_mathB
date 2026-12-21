# -*- coding: utf-8 -*-
"""Generic PDF visual enrichment for V3 textbook import.

Authority: paired PDF from the current V3 job + TextbookExample rows after DB_WRITE.
PDF is visual-only (no OCR / pix2tex / formula rebuild / Gemini).

Policy: prefer fewer images over wrong images.
"""

from __future__ import annotations

import hashlib
import json
import logging
import re
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from core.question_image_assets import (
    build_question_asset_dir,
    build_question_asset_filename,
    build_production_question_asset_dir,
    production_question_asset_relpath,
    question_needs_image,
)
from core.textbook_pdf_visual_acceptance import (
    VISUAL_STATUS_ACCEPTED,
    VISUAL_STATUS_NEEDS_REVIEW,
    VISUAL_STATUS_REJECTED,
    annotate_shared_asset_ownership,
    evaluate_visual_acceptance,
    search_band_bottom,
)
from core.textbook_question_anchor import normalize_question_label

logger = logging.getLogger(__name__)

ASSET_SLOT = "pdf_visual_01"
DEFAULT_DPI = 200
HIGH_CONFIDENCE = 0.90
LOW_CONFIDENCE = 0.75

_STRONG_FIGURE_KEYS = ("如圖", "下圖", "上圖", "右圖", "左圖", "圖中", "附圖", "如下圖", "如上圖")


def _now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def normalize_pdf_text(text: str) -> str:
    t = unicodedata.normalize("NFKC", str(text or ""))
    t = t.replace("°", "c").replace("˚", "c").replace("º", "c")
    t = t.replace("−", "-").replace("–", "-").replace("—", "-")
    t = t.replace("π", "r")
    # Drop punctuation so DOCX stems match PDF text layer without labels/colons.
    t = re.sub(r"[:：,，.。;；!！?？、\[\]()（）【】「」『』\"']+", "", t)
    t = re.sub(r"\s+", "", t)
    return t


def normalize_query_text(text: str) -> str:
    """Normalize TE problem_text for PDF text-layer matching.

    Strips LaTeX wrappers/commands so Chinese stems (e.g. 三等分點) survive;
    PDF text layers do not contain command names like ``overline``.
    """
    t = unicodedata.normalize("NFKC", str(text or ""))
    t = re.sub(r"\\\((.*?)\\\)", r"\1", t, flags=re.DOTALL)
    t = re.sub(r"\\\[(.*?)\\\]", r"\1", t, flags=re.DOTALL)
    # Drop common TeX commands; keep braced args' inner text via later brace strip.
    t = re.sub(
        r"\\(overline|overrightarrow|overleftarrow|vec|frac|left|right|mathrm|mathbf|text|textrm|textbf|textit)\b",
        "",
        t,
    )
    t = re.sub(r"[{}^_\\]", "", t)
    return normalize_pdf_text(t)


def pdf_text_layer_usable(
    pages: list[dict[str, Any]], *, min_chars: int = 50, min_ratio: float = 0.6
) -> bool:
    if not pages:
        return False
    usable = sum(1 for p in pages if int(p.get("char_count") or 0) >= min_chars)
    return (usable / max(1, len(pages))) >= min_ratio


def _blended_drawing_seqnos(page) -> set[int]:
    """Seqnos of paths inside a blended / translucent group (page textures, not figure ink)."""
    try:
        ext = page.get_drawings(extended=True) or []
    except Exception:
        return set()
    out: set[int] = set()
    group_stack: list[tuple[int, bool]] = []
    for d in ext:
        level = int(d.get("level") or 0)
        while group_stack and level <= group_stack[-1][0]:
            group_stack.pop()
        kind = d.get("type")
        if kind == "group":
            opacity = d.get("opacity")
            blended = str(d.get("blendmode") or "Normal") != "Normal" or (
                opacity is not None and float(opacity) < 1.0
            )
            group_stack.append((level, blended))
            continue
        if kind == "clip" or d.get("seqno") is None:
            continue
        if any(b for _lvl, b in group_stack):
            out.add(int(d["seqno"]))
    return out


def build_page_index(doc) -> list[dict[str, Any]]:
    pages: list[dict[str, Any]] = []
    for i, page in enumerate(doc):
        text = page.get_text("text") or ""
        words = page.get_text("words") or []
        images: list[dict[str, Any]] = []
        for info in page.get_images(full=True) or []:
            xref = info[0]
            try:
                rects = page.get_image_rects(xref) or []
            except Exception:
                rects = []
            for rect in rects:
                images.append(
                    {
                        "xref": xref,
                        "bbox": [float(rect.x0), float(rect.y0), float(rect.x1), float(rect.y1)],
                        "area": float(abs((rect.x1 - rect.x0) * (rect.y1 - rect.y0))),
                    }
                )
        drawings: list[dict[str, Any]] = []
        small_drawings: list[dict[str, Any]] = []
        try:
            raw_draws = page.get_drawings() or []
        except Exception:
            raw_draws = []
        blended_seqnos = _blended_drawing_seqnos(page)
        for d in raw_draws:
            r = d.get("rect")
            if r is None:
                continue
            x0, y0, x1, y1 = float(r.x0), float(r.y0), float(r.x1), float(r.y1)
            area = abs((x1 - x0) * (y1 - y0))
            entry = {"bbox": [x0, y0, x1, y1], "area": area, "blended": d.get("seqno") in blended_seqnos}
            if area < 80:
                small_drawings.append(entry)
                continue
            drawings.append(entry)
        pages.append(
            {
                "page": i + 1,
                "width": float(page.rect.width),
                "height": float(page.rect.height),
                "text": text,
                "norm_text": normalize_pdf_text(text),
                "words": words,
                "images": images,
                "drawings": drawings,
                "small_drawings": small_drawings,
                "char_count": len(text),
            }
        )
    return pages


def intersect_area(a: list[float], b: list[float]) -> float:
    x0 = max(a[0], b[0])
    y0 = max(a[1], b[1])
    x1 = min(a[2], b[2])
    y1 = min(a[3], b[3])
    if x1 <= x0 or y1 <= y0:
        return 0.0
    return float((x1 - x0) * (y1 - y0))


def union_bbox(boxes: list[list[float]]) -> list[float] | None:
    if not boxes:
        return None
    return [
        min(b[0] for b in boxes),
        min(b[1] for b in boxes),
        max(b[2] for b in boxes),
        max(b[3] for b in boxes),
    ]


def find_phrase_y(page: dict[str, Any], phrase: str) -> float | None:
    if not phrase:
        return None
    words = page.get("words") or []
    candidates = [phrase]
    for n in (12, 8, 6, 4):
        if len(phrase) > n:
            candidates.append(phrase[:n])
    for target in candidates:
        if not words:
            if target in page.get("norm_text", ""):
                return 0.0
            continue
        for w in words:
            nw = normalize_pdf_text(str(w[4]))
            if target in nw:
                return float(w[1])
        for i in range(len(words)):
            acc = ""
            y0 = float(words[i][1])
            for j in range(i, min(i + 16, len(words))):
                if abs(float(words[j][1]) - y0) > 18:
                    break
                acc += normalize_pdf_text(str(words[j][4]))
                if target in acc:
                    return y0
    return None


def find_phrase_ys(page: dict[str, Any], phrase: str) -> list[float]:
    """Find every line occurrence, preserving repeated question cues on one page."""
    target = normalize_pdf_text(phrase)
    if not target:
        return []
    lines: list[tuple[float, str]] = []
    for word in page.get("words") or []:
        y = float(word[1])
        token = normalize_pdf_text(str(word[4]))
        if not token:
            continue
        if lines and abs(lines[-1][0] - y) <= 3.0:
            lines[-1] = (lines[-1][0], lines[-1][1] + token)
        else:
            lines.append((y, token))
    return [y for y, text in lines if target in text]


def _ordered_figure_cue_assignments(
    items: list[dict[str, Any]], pages: list[dict[str, Any]]
) -> dict[int, tuple[float, int, float, list[str], str]]:
    """Pair repeated, strong figure cues only when source/PDF cardinality agrees.

    This is a source-order association, not nearest-image matching.  Refusing a
    partial cardinality match prevents an unrelated diagram from being silently
    consumed when either source extraction or the PDF text layer is incomplete.
    """
    assignments: dict[int, tuple[float, int, float, list[str], str]] = {}
    for cue in ("下圖中實線為", "依圖", "試用筆連接"):
        source_indexes = [
            idx for idx, item in enumerate(items)
            if cue in normalize_pdf_text(str(item.get("problem_text") or ""))
            and idx not in assignments
        ]
        occurrences = [
            (int(page["page"]), float(y))
            for page in pages
            for y in find_phrase_ys(page, cue)
        ]
        if not source_indexes or len(source_indexes) != len(occurrences):
            continue
        for idx, (page_no, y) in zip(source_indexes, occurrences):
            assignments[idx] = (0.98, page_no, y, [cue], "ordered_figure_cue")
    return assignments


def extract_match_phrases(problem_text: str, label: str = "") -> list[str]:
    """Build unique-ish phrases from problem text (and optional label). No section hardcodes."""
    raw = normalize_query_text(problem_text)
    phrases: list[str] = []
    seen: set[str] = set()

    def add(p: str) -> None:
        p = normalize_pdf_text(p)
        if len(p) < 4:
            return
        if p in seen:
            return
        seen.add(p)
        phrases.append(p)

    chunks = re.split(r"[。；;！？\n]", str(problem_text or ""))
    for chunk in chunks:
        n = normalize_query_text(chunk)
        if len(n) >= 8:
            add(n[:24])
        if len(n) >= 12:
            add(n[:16])
        if len(n) >= 6:
            add(n[:12])

    if raw:
        add(raw[:28])
        add(raw[:18])
        add(raw[:12])

    # Prefer stable Chinese content tokens (survive LaTeX-stripped stems).
    for token in re.findall(r"[\u4e00-\u9fff]{4,12}", str(problem_text or "")):
        add(token)

    label_n = normalize_pdf_text(normalize_question_label(label))
    if label_n and len(label_n) >= 3:
        add(label_n)
        add(f"【{label_n}】")

    phrases.sort(key=len, reverse=True)
    return phrases[:16]


def _phrase_page_frequency(pages: list[dict[str, Any]], phrase: str) -> int:
    if not phrase:
        return 0
    return sum(1 for p in pages if phrase in (p.get("norm_text") or ""))


def _score_match_phrase(phrase: str, frequency: int) -> tuple[float, str]:
    score = 0.82
    if len(phrase) >= 8:
        score = 0.90
    if len(phrase) >= 12:
        score = 0.94
    if len(phrase) >= 16:
        score = 0.97
    if frequency == 1:
        return min(0.99, score + 0.02), "unique_phrase+order"
    return min(score, 0.88), "shared_phrase+order"


def _later_phrase_ys(page: dict[str, Any], phrase: str, last_y: float) -> list[float]:
    return [y for y in find_phrase_ys(page, phrase) if y > last_y + 2]


def _select_page_phrase(
    page: dict[str, Any],
    hits: list[str],
    *,
    last_page: int,
    last_y: float,
    last_longest: str,
) -> tuple[str, float, list[str]] | None:
    """Longest stem fragment that is not only the previous question's anchor line.

    Different questions often share a long opening. Dropping the whole page when that
    shared prefix was just used leaves only a repeated phrase on a later page.
    A distinctive continuation below the previous anchor stays on this page.
    Identical stems still move to the next occurrence.
    """
    ranked = sorted(hits, key=len, reverse=True)
    same_page = bool(last_page and page["page"] == last_page)
    for offset, phrase in enumerate(ranked):
        y = find_phrase_y(page, phrase)
        if y is None:
            y = 40.0
        if same_page and phrase == last_longest and abs(float(y) - last_y) <= 2:
            later = _later_phrase_ys(page, phrase, last_y)
            if not later:
                continue
            y = later[0]
        elif same_page and offset > 0:
            # A shorter fragment of the previous question is not a new stem.
            later = _later_phrase_ys(page, phrase, last_y)
            if not later:
                continue
            y = later[0]
        ordered = [phrase] + [other for other in ranked if other != phrase]
        return phrase, float(y), ordered[:5]
    return None


def match_questions_to_pdf(
    items: list[dict[str, Any]],
    pages: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Match TE/items to PDF via normalized problem-text phrases + source_order continuity."""
    results: list[dict[str, Any]] = []
    last_page = 0
    last_y = -1.0
    last_longest = ""
    figure_assignments = _ordered_figure_cue_assignments(items, pages)

    for idx, item in enumerate(items):
        label = normalize_question_label(
            str(item.get("source_description") or item.get("title") or "")
        )
        phrases = extract_match_phrases(str(item.get("problem_text") or ""), label)
        usable = []
        for ph in phrases:
            freq = _phrase_page_frequency(pages, ph)
            if freq == 0:
                continue
            if freq > max(2, len(pages) // 3) and len(ph) < 10:
                continue
            usable.append((ph, freq))

        best = figure_assignments.get(idx)
        if best is not None:
            score, page_no, y, hits, method = best
            last_page, last_y = page_no, y
            last_longest = hits[0] if hits else ""
            results.append(
                {
                    **item,
                    "source_description": label or item.get("source_description"),
                    "pdf_match": {"page": page_no, "question_start_y": y, "hits": hits},
                    "match_method": method,
                    "match_score": round(float(score), 3),
                    "needs_review": False,
                    "reason": "matched_via_ordered_strong_figure_evidence",
                    "source_order": item.get("source_order") or (idx + 1),
                }
            )
            continue

        best = None
        for page in pages:
            hits = [ph for ph, _freq in usable if ph in page["norm_text"]]
            selected = _select_page_phrase(
                page, hits, last_page=last_page, last_y=last_y, last_longest=last_longest,
            )
            if selected is None:
                continue
            longest, y, hit_list = selected
            freq = _phrase_page_frequency(pages, longest)
            score, method = _score_match_phrase(longest, freq)
            # Source order is auxiliary. A shared phrase must not outrank a unique stem
            # merely because the unique page is behind the previous assignment.
            if last_page and page["page"] < last_page - 1 and method != "unique_phrase+order":
                score -= 0.35
            elif last_page and page["page"] == last_page and y + 6 < last_y and y < last_y - 20:
                score -= 0.12
            if score <= 0:
                continue
            cand = (score, page["page"], float(y), hit_list, method)
            if best is None or cand[0] > best[0]:
                best = cand
            elif best is not None and cand[0] == best[0] and last_page:
                # Equal evidence: nearest page wins, and going forward beats going back.
                order_key = lambda c: (abs(c[1] - last_page), c[1] < last_page)
                if order_key(cand) < order_key(best):
                    best = cand

        if best is None:
            # Textbooks routinely reuse short labels (例、隨堂練習、習題).  A
            # label is weak in isolation, but the next occurrence in strict
            # source order is deterministic structural evidence.
            label_phrase = normalize_pdf_text(label)
            ordered_hits = []
            if label_phrase:
                for page in pages:
                    y = find_phrase_y(page, label_phrase)
                    if y is None:
                        continue
                    if last_page and page["page"] < last_page:
                        continue
                    if last_page and page["page"] == last_page and float(y) <= last_y + 2:
                        continue
                    ordered_hits.append((page["page"], float(y)))
            if ordered_hits:
                page_no, y = ordered_hits[0]
                best = (0.92, page_no, y, [label_phrase], "ordered_label")

        if best is None:
            results.append(
                {
                    **item,
                    "source_description": label or item.get("source_description"),
                    "pdf_match": None,
                    "match_method": "unmatched",
                    "match_score": 0.0,
                    "needs_review": True,
                    "reason": "no_unique_phrase_hit",
                }
            )
            continue

        score, page_no, y, hits, method = best
        last_page, last_y = page_no, y
        last_longest = hits[0] if hits else ""
        results.append(
            {
                **item,
                "source_description": label or item.get("source_description"),
                "pdf_match": {
                    "page": page_no,
                    "question_start_y": y,
                    "hits": hits,
                },
                "match_method": method,
                "match_score": round(float(score), 3),
                "needs_review": bool(score < LOW_CONFIDENCE),
                "reason": "matched_via_text_layer",
                "source_order": item.get("source_order") or (idx + 1),
            }
        )
    return results


def audit_pdf_visuals(
    *,
    pdf_path: str | Path,
    phase3_parsed: dict[str, Any],
    block_meta: dict[str, Any],
    curriculum_info: dict[str, Any],
    docx_path: str | Path | None = None,
) -> dict[str, Any]:
    """Read-only visual matching/classification for the Phase 3 dry-run gate."""
    import fitz

    items = []
    for order, (title, block) in enumerate(block_meta.items(), 1):
        items.append({
            "id": order,
            "source_description": title,
            "problem_text": block.get("problem_text") or block.get("question_text") or "",
            "source_order": order,
            "source_type": block.get("source_type") or "",
            "anchor_id": str(block.get("anchor_id") or f"dry-run-{order}"),
        })
    pdf = Path(pdf_path)
    with fitz.open(str(pdf)) as doc:
        pages = build_page_index(doc)
    matched = classify_and_detect_visuals(
        assign_question_regions(match_questions_to_pdf(items, pages), pages), pages
    )
    from core.textbook_b2_11 import correct_pdf_regions
    from core.textbook_b2_12 import correct_pdf_visual_regions
    matched = correct_pdf_regions(matched, pages, pdf, curriculum_info)
    matched = correct_pdf_visual_regions(matched, pages, pdf, curriculum_info)
    # Dry-run fidelity is deliberately stricter than production enrichment:
    # only a question-region visual with an explicit figure dependency is
    # QUESTION_REQUIRED. Helpful/explanatory imagery is never mount-required.
    for row in matched:
        classification = str(row.get("visual_classification") or "none")
        explicit_dependency = _text_has_strong_figure_cue(str(row.get("problem_text") or ""), row.get("notes"))
        if explicit_dependency:
            row["source_visual_class"] = "QUESTION_REQUIRED"
            # This flag expresses policy need, not successful matching. The
            # blocking check below separately requires a usable crop/bbox.
            row["should_mount"] = True
        elif row.get("should_mount") or classification == "helpful":
            row["source_visual_class"] = "EXPLANATION_ONLY"
            row["should_mount"] = False
        else:
            row["source_visual_class"] = "DECORATIVE"
    required = [r for r in matched if r.get("source_visual_class") == "QUESTION_REQUIRED"]
    provenance = []
    if docx_path:
        from core.textbook_importer_v3_docx import extract_question_image_provenance
        provenance = extract_question_image_provenance(docx_path)
    if len(provenance) == len(required):
        for row, source_image in zip(required, provenance):
            row["source_image_provenance"] = source_image
    unmatched = [r for r in matched if not r.get("pdf_match")]
    blocking = [r for r in required if not r.get("visual_bbox") and not r.get("visual_crops")]
    return {
        "questions_scanned": len(items),
        "questions_matched": len(items) - len(unmatched),
        "high_confidence": sum(float(r.get("match_score") or 0) >= HIGH_CONFIDENCE for r in matched),
        "visual_candidates": len(required),
        "source_images": sum(1 for r in matched if r.get("visual_bbox")),
        "question_required": len(required),
        "explanation_only": sum(1 for r in matched if r.get("source_visual_class") == "EXPLANATION_ONLY"),
        "solution_only": 0,
        "decorative": sum(1 for r in matched if r.get("source_visual_class") == "DECORATIVE" and r.get("visual_bbox")),
        "mount_required": len(required),
        "matched": len(required) - len(blocking),
        "unmatched": len(blocking),
        "errors": len(blocking),
        "visual_issues": len(blocking),
        "rows": matched,
        "source_image_provenance_count": len(provenance),
        "text_layer_usable": pdf_text_layer_usable(pages),
    }


def assign_question_regions(
    matches: list[dict[str, Any]],
    pages: list[dict[str, Any]],
    *,
    x_margin: float = 36.0,
    bottom_margin: float = 36.0,
) -> list[dict[str, Any]]:
    for i, row in enumerate(matches):
        pm = row.get("pdf_match")
        if not pm:
            row["regions"] = []
            row["question_bbox"] = None
            row["cross_page_suspected"] = False
            continue
        page_no = int(pm["page"])
        y0 = float(pm.get("question_start_y") or 0)
        page = pages[page_no - 1]
        y1 = page["height"] - bottom_margin
        cross_page_suspected = False
        next_row = matches[i + 1] if i + 1 < len(matches) else None
        if next_row and next_row.get("pdf_match"):
            np = next_row["pdf_match"]
            if int(np["page"]) == page_no:
                y1 = max(y0 + 36, float(np.get("question_start_y") or y1) - 4)
            elif int(np["page"]) > page_no:
                y1 = page["height"] - bottom_margin
                if int(np["page"]) - page_no >= 2:
                    cross_page_suspected = True
        bbox = [
            x_margin,
            max(0.0, y0 - 8),
            page["width"] - x_margin,
            y1,
        ]
        bbox = [
            max(0.0, min(bbox[0], page["width"])),
            max(0.0, min(bbox[1], page["height"])),
            max(0.0, min(bbox[2], page["width"])),
            max(0.0, min(bbox[3], page["height"])),
        ]
        regions = [{"page": page_no, "bbox": bbox}]
        row["regions"] = regions
        row["question_bbox"] = bbox
        row["cross_page_suspected"] = cross_page_suspected
        pm["question_bbox"] = bbox
        pm["regions"] = regions
    return matches


def _notes_expect_stem_picture(notes: dict[str, Any] | None) -> bool:
    """DOCX evidence that the student-facing stem contains a required picture."""
    if not isinstance(notes, dict):
        return False
    from core.docx_data_tables import expected_stem_pictures

    return bool(expected_stem_pictures(notes.get("source_evidence")))


def _text_has_strong_figure_cue(problem_text: str, notes: dict[str, Any] | None = None) -> bool:
    """A figure is required from an explicit stem cue *or* DOCX stem-picture evidence.

    The bare character 圖 (作圖 / 分布圖 as a word) is not enough; those cases are
    decided by source evidence, not this keyword list.
    """
    t = str(problem_text or "")
    if any(k in t for k in _STRONG_FIGURE_KEYS):
        return True
    return _notes_expect_stem_picture(notes)


def _next_question_boundary_y(matches: list[dict[str, Any]], index: int) -> float | None:
    """Next authoritative question start Y on the same page, if known."""
    row = matches[index]
    pm = row.get("pdf_match") or {}
    page_no = int(pm.get("page") or 0)
    if not page_no:
        return None
    for j in range(index + 1, len(matches)):
        npm = matches[j].get("pdf_match") or {}
        if not npm:
            continue
        if int(npm.get("page") or 0) != page_no:
            if int(npm.get("page") or 0) > page_no:
                return None
            continue
        y = npm.get("question_start_y")
        if y is not None:
            return float(y)
    return None


_GROUP_GAP_PT = 3.0
_GROUP_LABEL_GAP_PT = 6.0
_GROUP_LABEL_MAX_CHARS = 6
_GROUP_GLYPH_MAX_PT = 20.0
_GROUP_PROSE_MIN_CHARS = 9
_GROUP_MAX_PAGE_FRACTION = 0.35
_GROUP_MAX_REGION_WIDTH_FRACTION = 0.70


def _bbox_gap(a: list[float], b: list[float]) -> float:
    dx = max(0.0, max(a[0], b[0]) - min(a[2], b[2]))
    dy = max(0.0, max(a[1], b[1]) - min(a[3], b[3]))
    return max(dx, dy)


def _bbox_inside(outer: list[float], inner: list[float], tol: float = 0.5) -> bool:
    return (
        inner[0] >= outer[0] - tol
        and inner[1] >= outer[1] - tol
        and inner[2] <= outer[2] + tol
        and inner[3] <= outer[3] + tol
    )


def _box_area(b: list[float]) -> float:
    return max(0.0, (b[2] - b[0]) * (b[3] - b[1]))


def assemble_visual_group_bbox(
    seed: list[float] | None,
    page: dict[str, Any],
    *,
    limit_bbox: list[float] | None,
) -> list[float] | None:
    """Grow a seed drawing into the whole figure it belongs to.

    One printed figure is often many vector paths (faces, fills, outlines) plus
    short labels.  Inside ``limit_bbox`` the seed absorbs drawings / embedded
    images that touch or nearly touch it, then glyph-sized paths and short text
    labels right next to the grown group.  Page textures (blended groups), paths
    under prose lines and enclosing panels are never absorbed; an implausibly
    large result falls back to the seed.
    """
    if not seed or not limit_bbox:
        return seed
    page_area = float(page["width"] * page["height"])
    words = [w for w in (page.get("words") or []) if len(w) >= 5]
    prose = [
        [float(v) for v in w[:4]]
        for w in words
        if len(str(w[4]).strip()) >= _GROUP_PROSE_MIN_CHARS
    ]

    def _usable(obj: dict[str, Any]) -> list[float] | None:
        bb = [float(v) for v in obj["bbox"]]
        if obj.get("blended") or not _bbox_inside(limit_bbox, bb):
            return None
        if any(intersect_area(bb, p) > 0.3 * max(_box_area(p), 1.0) for p in prose):
            return None
        return bb

    parts: list[list[float]] = []
    for obj in list(page.get("drawings") or []) + list(page.get("images") or []):
        if float(obj.get("area") or 0.0) > _GROUP_MAX_PAGE_FRACTION * page_area:
            continue
        bb = _usable(obj)
        if bb is not None:
            parts.append(bb)

    group = [float(v) for v in seed]
    changed = True
    while changed:
        changed = False
        for bb in list(parts):
            if _bbox_gap(group, bb) > _GROUP_GAP_PT:
                continue
            parts.remove(bb)
            if _bbox_inside(bb, group) and _box_area(bb) > 2.0 * max(_box_area(group), 1.0):
                continue
            group = union_bbox([group, bb])
            changed = True

    # Outlined glyphs (vertex names, units) are tiny paths hugging the figure.
    glyph_boxes = []
    for obj in page.get("small_drawings") or []:
        bb = _usable(obj)
        if bb is None or (bb[2] - bb[0]) > _GROUP_GLYPH_MAX_PT or (bb[3] - bb[1]) > _GROUP_GLYPH_MAX_PT:
            continue
        if _bbox_gap(group, bb) <= _GROUP_LABEL_GAP_PT:
            glyph_boxes.append(bb)
    if glyph_boxes:
        group = union_bbox([group] + glyph_boxes)

    lines: dict[tuple[Any, Any], list[str]] = {}
    for w in words:
        if len(w) >= 7:
            lines.setdefault((w[5], w[6]), []).append(str(w[4]).strip())
    for w in words:
        text = str(w[4]).strip()
        if not text or len(text) > _GROUP_LABEL_MAX_CHARS:
            continue
        if len(w) >= 7 and any(len(t) > _GROUP_LABEL_MAX_CHARS for t in lines.get((w[5], w[6]), [])):
            continue
        wb = [float(v) for v in w[:4]]
        if not _bbox_inside(limit_bbox, wb):
            continue
        if _bbox_gap(group, wb) <= _GROUP_LABEL_GAP_PT:
            group = union_bbox([group, wb])

    region_w = max(1.0, float(limit_bbox[2] - limit_bbox[0]))
    if _box_area(group) > _GROUP_MAX_PAGE_FRACTION * page_area:
        return list(seed)
    if (group[2] - group[0]) > _GROUP_MAX_REGION_WIDTH_FRACTION * region_w and (group[2] - group[0]) > (seed[2] - seed[0]) + 1.0:
        return list(seed)
    return group


def _pick_compact_diagram_bbox(
    draws: list[dict[str, Any]],
    page: dict[str, Any],
    *,
    prefer_y: float | None = None,
    limit_bbox: list[float] | None = None,
) -> list[float] | None:
    """Prefer one compact right-side diagram near the stem over distant/large unions."""
    if not draws:
        return None
    page_area = float(page["width"] * page["height"])

    def _diagram_score(d: dict[str, Any]) -> float:
        bb = d["bbox"]
        area = float(d.get("area") or 0.0)
        if area > 0.28 * page_area:
            return -1.0
        cx = (bb[0] + bb[2]) / 2.0
        cy = (bb[1] + bb[3]) / 2.0
        right_bonus = 2.0 if cx >= 0.45 * page["width"] else 1.0
        proximity = 1.0
        if prefer_y is not None:
            proximity = 1.0 / (1.0 + abs(cy - float(prefer_y)) / 90.0)
        return right_bonus * proximity / (area / page_area + 0.04)

    ranked = sorted(draws, key=_diagram_score, reverse=True)
    best = ranked[0] if ranked and _diagram_score(ranked[0]) > 0 else None
    if best is None:
        return None
    return assemble_visual_group_bbox(list(best["bbox"]), page, limit_bbox=limit_bbox)


def classify_and_detect_visuals(
    matches: list[dict[str, Any]],
    pages: list[dict[str, Any]],
    *,
    assemble_visual_groups: bool = False,
) -> list[dict[str, Any]]:
    """Detect visuals and classify: required|helpful|decorative|skipped_low_confidence|none.

    ``assemble_visual_groups`` grows each picked diagram into its whole figure
    (see ``assemble_visual_group_bbox``); off by default.
    """
    for idx, row in enumerate(matches):
        score = float(row.get("match_score") or 0.0)
        regions = row.get("regions") or []
        problem_text = str(row.get("problem_text") or "")
        text_flag = question_needs_image(problem_text)
        strong_cue = _text_has_strong_figure_cue(problem_text, row.get("notes"))
        next_q_y = _next_question_boundary_y(matches, idx)
        row["next_question_y"] = next_q_y

        row["visual_classification"] = "none"
        row["should_mount"] = False
        row["visual_type"] = None
        row["visual_bbox"] = None
        row["visual_reason"] = "no_visual"
        row["visual_status"] = None
        row["visual_review_reasons"] = []

        if not regions or score < (LOW_CONFIDENCE if strong_cue else HIGH_CONFIDENCE):
            row["visual_classification"] = "skipped_low_confidence"
            row["should_mount"] = False
            row["visual_reason"] = "low_match_confidence" if regions else "unmatched"
            row["needs_review"] = True
            row["visual_status"] = VISUAL_STATUS_NEEDS_REVIEW
            continue

        img_hits: list[dict[str, Any]] = []
        draw_hits: list[dict[str, Any]] = []
        for reg in regions:
            page = pages[reg["page"] - 1]
            qb = reg["bbox"]
            qarea = max(1.0, abs((qb[2] - qb[0]) * (qb[3] - qb[1])))
            for im in page["images"]:
                inter = intersect_area(qb, im["bbox"])
                if inter <= 0:
                    continue
                if im["area"] < 1200:
                    continue
                if inter / max(im["area"], 1) < 0.25 and inter / qarea < 0.02:
                    continue
                img_hits.append({"page": reg["page"], **im, "intersect": inter})
            for d in page["drawings"]:
                inter = intersect_area(qb, d["bbox"])
                if inter <= 0:
                    continue
                if d["area"] < 2500:
                    continue
                if d["area"] > 0.55 * page["width"] * page["height"]:
                    continue
                draw_hits.append({"page": reg["page"], **d, "intersect": inter})

        significant_draws = [
            d
            for d in draw_hits
            if d["area"] >= 15000
            and (d["bbox"][2] - d["bbox"][0]) >= 100
            and (d["bbox"][3] - d["bbox"][1]) >= 70
        ]
        soft_draws = [
            d
            for d in draw_hits
            if d["area"] >= (2500 if strong_cue else 6000)
            and (d["bbox"][2] - d["bbox"][0]) >= (40 if strong_cue else 60)
            and (d["bbox"][3] - d["bbox"][1]) >= (40 if strong_cue else 50)
        ]
        significant_imgs: list[dict[str, Any]] = []
        for im in img_hits:
            if im["area"] < 5000:
                continue
            cy = (im["bbox"][1] + im["bbox"][3]) / 2.0
            page_h = pages[im["page"] - 1]["height"]
            if cy < 55 or cy > page_h - 40:
                continue
            for reg in regions:
                if reg["page"] != im["page"]:
                    continue
                qb = reg["bbox"]
                if qb[1] - 10 <= cy <= qb[3] + 10:
                    significant_imgs.append(im)
                    break
        # Strong figure cue (如圖): search only within question band up to next Q.
        if strong_cue and not soft_draws and not significant_draws and regions:
            for reg in regions:
                page = pages[reg["page"] - 1]
                qb = reg["bbox"]
                band_bottom = search_band_bottom(
                    qb,
                    page_height=float(page["height"]),
                    next_question_y=next_q_y,
                )
                band = [
                    max(0.0, qb[0] - 30.0),
                    max(0.0, qb[1] - 20.0),
                    min(float(page["width"]), qb[2] + 30.0),
                    band_bottom,
                ]
                for d in page["drawings"]:
                    if d["area"] < 6000 or d["area"] > 0.50 * page["width"] * page["height"]:
                        continue
                    if (d["bbox"][2] - d["bbox"][0]) < 60 or (d["bbox"][3] - d["bbox"][1]) < 50:
                        continue
                    if intersect_area(band, d["bbox"]) <= 0:
                        continue
                    soft_draws.append({"page": reg["page"], **d, "intersect": intersect_area(band, d["bbox"])})
                for im in page["images"]:
                    if im["area"] < 5000:
                        continue
                    if intersect_area(band, im["bbox"]) <= 0:
                        continue
                    cy = (im["bbox"][1] + im["bbox"][3]) / 2.0
                    if cy < 55 or cy > page["height"] - 40:
                        continue
                    significant_imgs.append(
                        {"page": reg["page"], **im, "intersect": intersect_area(band, im["bbox"])}
                    )

        preferred_draws = significant_draws or (soft_draws if (strong_cue or text_flag or significant_imgs) else [])
        group_limit = None
        if assemble_visual_groups and regions:
            gpage = pages[regions[0]["page"] - 1]
            gqb = regions[0]["bbox"]
            group_limit = [
                gqb[0],
                gqb[1],
                gqb[2],
                search_band_bottom(gqb, page_height=float(gpage["height"]), next_question_y=next_q_y),
            ]
        stem_y = None
        pm = row.get("pdf_match") or {}
        if pm.get("question_start_y") is not None:
            stem_y = float(pm["question_start_y"])
        elif regions:
            stem_y = float(regions[0]["bbox"][1])
        # Strong cue fallback: right-panel fragments inside question boundary only.
        if strong_cue and not preferred_draws and not soft_draws and not significant_imgs and regions:
            page = pages[regions[0]["page"] - 1]
            rb = regions[0]["bbox"]
            right_x = float(page["width"]) * 0.42
            band_bottom = search_band_bottom(
                rb,
                page_height=float(page["height"]),
                next_question_y=next_q_y,
            )
            cluster = []
            for d in page["drawings"]:
                if d["area"] < 1800 or d["area"] > 0.45 * page["width"] * page["height"]:
                    continue
                bb = d["bbox"]
                if bb[0] < right_x:
                    continue
                if intersect_area(rb, bb) <= 0 and intersect_area(
                    [rb[0], rb[1], rb[2], band_bottom],
                    bb,
                ) <= 0:
                    continue
                if (bb[2] - bb[0]) < 25 or (bb[3] - bb[1]) < 25:
                    continue
                cluster.append(bb)
            if len(cluster) >= 2 or (
                len(cluster) == 1
                and abs((cluster[0][2] - cluster[0][0]) * (cluster[0][3] - cluster[0][1])) >= 3500
            ):
                ub = union_bbox(cluster)
                soft_draws = [
                    {
                        "page": regions[0]["page"],
                        "bbox": list(ub),
                        "area": abs((ub[2] - ub[0]) * (ub[3] - ub[1])),
                        "intersect": 1.0,
                    }
                ]
                preferred_draws = soft_draws
        visual_bbox = None
        visual_type = None
        classification = "none"
        reason = "text_and_formula_only"
        should_mount = False

        photo_and_diagram = bool(significant_imgs) and bool(significant_draws or soft_draws)

        if strong_cue and (preferred_draws or soft_draws or significant_imgs):
            page = pages[regions[0]["page"] - 1]
            max_w = 0.85 * page["width"]
            max_h = 0.70 * page["height"]
            graph_draws = [
                d for d in (preferred_draws or soft_draws)
                if 100 <= d["bbox"][2] - d["bbox"][0] <= max_w
                and 70 <= d["bbox"][3] - d["bbox"][1] <= max_h
                and d["area"] < 0.50 * page["width"] * page["height"]
            ]
            if not graph_draws:
                graph_draws = [
                    d
                    for d in (preferred_draws or soft_draws)
                    if d["area"] < 0.55 * page["width"] * page["height"]
                    and (d["bbox"][2] - d["bbox"][0]) >= 40
                    and (d["bbox"][3] - d["bbox"][1]) >= 40
                ]
            if not graph_draws and strong_cue and (preferred_draws or soft_draws):
                graph_draws = list(preferred_draws or soft_draws)
            if graph_draws:
                visual_bbox = _pick_compact_diagram_bbox(graph_draws, page, prefer_y=stem_y, limit_bbox=group_limit)
                visual_type = "diagram" if visual_bbox else None
                if visual_bbox is None and strong_cue:
                    right_x = float(page["width"]) * 0.42
                    rb = regions[0]["bbox"]
                    band_bottom = search_band_bottom(
                        rb,
                        page_height=float(page["height"]),
                        next_question_y=next_q_y,
                    )
                    cluster = []
                    for d in page["drawings"]:
                        bb = d["bbox"]
                        if d["area"] < 1800 or d["area"] > 0.25 * page["width"] * page["height"]:
                            continue
                        if bb[0] < right_x:
                            continue
                        band = [rb[0], rb[1], rb[2], band_bottom]
                        if intersect_area(band, bb) <= 0:
                            continue
                        cluster.append(bb)
                    if cluster:
                        visual_bbox = list(union_bbox(cluster))
                        visual_type = "diagram"
            elif significant_imgs:
                visual_bbox = union_bbox([i["bbox"] for i in significant_imgs])
                visual_type = "embedded_image"
            else:
                visual_bbox = None
            classification = "required"
            reason = "figure_keyword_and_compact_visual_in_region" if visual_bbox else "figure_without_compact_visual"
            should_mount = bool(visual_bbox)
        elif text_flag and (preferred_draws or soft_draws or significant_imgs):
            page = pages[regions[0]["page"] - 1]
            if preferred_draws or soft_draws:
                visual_bbox = _pick_compact_diagram_bbox(
                    preferred_draws or soft_draws, page, prefer_y=stem_y, limit_bbox=group_limit
                )
                if visual_bbox is None:
                    # Conservative fallback: largest single draw, never union top-N.
                    top = max((preferred_draws or soft_draws), key=lambda d: float(d.get("area") or 0.0))
                    visual_bbox = list(top["bbox"])
                visual_type = "diagram"
            else:
                visual_bbox = union_bbox([i["bbox"] for i in significant_imgs])
                visual_type = "embedded_image"
            classification = "helpful"
            reason = "figure_hint_and_visual_in_region"
            should_mount = True
        elif photo_and_diagram:
            page = pages[regions[0]["page"] - 1]
            draws = significant_draws or soft_draws
            pick = _pick_compact_diagram_bbox(draws, page, prefer_y=stem_y, limit_bbox=group_limit)
            boxes = ([pick] if pick else [max(draws, key=lambda d: d["area"])["bbox"]]) + [
                i["bbox"] for i in significant_imgs
            ]
            visual_bbox = union_bbox(boxes)
            visual_type = "diagram"
            classification = "helpful"
            reason = "photo_and_diagram_ai_reference"
            should_mount = True
        elif significant_imgs:
            visual_bbox = union_bbox([i["bbox"] for i in significant_imgs])
            visual_type = "embedded_image"
            classification = "helpful"
            reason = "embedded_image_ai_reference"
            should_mount = True
        elif preferred_draws or soft_draws:
            page = pages[regions[0]["page"] - 1]
            draws = preferred_draws or soft_draws
            compact = [
                d
                for d in draws
                if d["area"] < 0.35 * page["width"] * page["height"]
            ]
            if compact and (strong_cue or text_flag):
                visual_bbox = _pick_compact_diagram_bbox(compact, page, prefer_y=stem_y, limit_bbox=group_limit)
                if visual_bbox is None:
                    visual_bbox = list(max(compact, key=lambda d: d["area"])["bbox"])
                visual_type = "diagram"
                classification = "helpful"
                reason = "compact_vector_with_figure_cue"
                should_mount = True
            else:
                classification = "none"
                reason = "formula_or_decoration_vectors_only"
                should_mount = False
        elif strong_cue or text_flag:
            classification = "skipped_low_confidence"
            reason = "text_says_figure_but_no_clear_image_or_drawing_cluster"
            should_mount = False
            row["needs_review"] = True
        else:
            classification = "none"
            reason = "text_and_formula_only"
            should_mount = False

        if visual_bbox and regions:
            rb = regions[0]["bbox"]
            page = pages[regions[0]["page"] - 1]
            band_bottom = search_band_bottom(
                rb,
                page_height=float(page["height"]),
                next_question_y=next_q_y,
            )
            inter = intersect_area(visual_bbox, rb)
            varea = max(
                1.0,
                abs((visual_bbox[2] - visual_bbox[0]) * (visual_bbox[3] - visual_bbox[1])),
            )
            if inter < 0.15 * varea:
                if strong_cue:
                    band = [
                        max(0.0, rb[0] - 40.0),
                        max(0.0, rb[1] - 20.0),
                        min(float(page["width"]), rb[2] + 40.0),
                        band_bottom,
                    ]
                    if intersect_area(visual_bbox, band) >= 0.15 * varea:
                        pass
                    else:
                        clipped = [
                            max(visual_bbox[0], band[0]),
                            max(visual_bbox[1], band[1]),
                            min(visual_bbox[2], band[2]),
                            min(visual_bbox[3], band[3]),
                        ]
                        if clipped[2] > clipped[0] + 5 and clipped[3] > clipped[1] + 5:
                            visual_bbox = clipped
                        else:
                            should_mount = False
                            classification = "skipped_low_confidence"
                            reason = "visual_bbox_outside_question_region"
                            visual_bbox = None
                else:
                    clipped = [
                        max(visual_bbox[0], rb[0]),
                        max(visual_bbox[1], rb[1]),
                        min(visual_bbox[2], rb[2]),
                        min(visual_bbox[3], rb[3]),
                    ]
                    if clipped[2] > clipped[0] + 5 and clipped[3] > clipped[1] + 5:
                        visual_bbox = clipped
                    else:
                        should_mount = False
                        classification = "skipped_low_confidence"
                        reason = "visual_bbox_outside_question_region"
                        visual_bbox = None

        # Deterministic acceptance gate (boundary / contamination / multi-figure).
        page_words = None
        page_h = None
        if regions:
            page = pages[regions[0]["page"] - 1]
            page_words = page.get("words") or []
            page_h = float(page.get("height") or 0)
            page_index_entry = page
        else:
            page_index_entry = None
        acceptance = evaluate_visual_acceptance(
            problem_text=problem_text,
            visual_bbox=visual_bbox,
            question_bbox=regions[0]["bbox"] if regions else None,
            next_question_y=next_q_y,
            page_words=page_words,
            match_score=score,
            strong_cue=strong_cue,
            page_height=page_h,
            question_start_y=stem_y,
            page=page_index_entry,
        )
        if acceptance.get("clipped_bbox") and visual_bbox:
            visual_bbox = acceptance["clipped_bbox"]
        status = acceptance.get("visual_status")
        reasons = list(acceptance.get("visual_review_reasons") or [])
        if status == VISUAL_STATUS_REJECTED:
            should_mount = False
            classification = "skipped_low_confidence"
            reason = (reason + "|" + "|".join(reasons)).strip("|")
            row["needs_review"] = True
        elif status == VISUAL_STATUS_NEEDS_REVIEW:
            # Prefer review over silently accepting a suspicious crop.
            should_mount = False
            classification = "skipped_low_confidence"
            reason = (reason + "|" + "|".join(reasons)).strip("|")
            row["needs_review"] = True

        row["visual_classification"] = classification
        row["should_mount"] = bool(should_mount and visual_bbox and status == VISUAL_STATUS_ACCEPTED)
        row["visual_type"] = visual_type
        row["visual_bbox"] = visual_bbox if row["should_mount"] or status == VISUAL_STATUS_NEEDS_REVIEW else visual_bbox
        row["visual_reason"] = reason
        row["visual_page"] = regions[0]["page"] if regions else None
        row["visual_status"] = status
        row["visual_review_reasons"] = reasons
        if acceptance.get("multi_figure_labels"):
            row["multi_figure_labels"] = acceptance["multi_figure_labels"]

    annotate_shared_asset_ownership(matches)
    return matches


def fingerprint_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def crop_pdf_bbox(
    pdf_path: str | Path,
    page_1based: int,
    bbox: list[float],
    dest: str | Path,
    *,
    dpi: int = DEFAULT_DPI,
    pad_pt: float = 4.0,
    erase_boxes: list[list[float]] | None = None,
) -> dict[str, Any]:
    import fitz
    from PIL import Image, ImageDraw

    dest_path = Path(dest)
    dest_path.parent.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(str(pdf_path))
    try:
        page = doc.load_page(int(page_1based) - 1)
        zoom = float(dpi) / 72.0
        mat = fitz.Matrix(zoom, zoom)
        pix = page.get_pixmap(matrix=mat, alpha=False)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        x0, y0, x1, y1 = [int(round(v * zoom)) for v in bbox]
        pad = int(round(pad_pt * zoom / 2.5))
        x0 = max(0, x0 - pad)
        y0 = max(0, y0 - pad)
        x1 = min(img.width, x1 + pad)
        y1 = min(img.height, y1 + pad)
        crop = img.crop((x0, y0, x1, y1))
        if erase_boxes:
            draw = ImageDraw.Draw(crop)
            for box in erase_boxes:
                ex0, ey0, ex1, ey1 = [int(round(float(v) * zoom)) for v in box]
                left = max(0, ex0 - x0)
                top = max(0, ey0 - y0)
                right = min(crop.width - 1, ex1 - x0)
                bottom = min(crop.height - 1, ey1 - y0)
                if right > left and bottom > top:
                    # Use the crop background so a reviewed stem fragment is removed
                    # without changing the figure that remains inside the same rectangle.
                    sample_x = min(crop.width - 1, right + 2)
                    background = crop.getpixel((sample_x, min(crop.height - 1, max(0, top))))
                    draw.rectangle((left, top, right, bottom), fill=background)
        crop.save(dest_path, format="PNG", optimize=True)
        return {
            "width": crop.width,
            "height": crop.height,
            "file_size": dest_path.stat().st_size,
            "sha256": fingerprint_file(dest_path),
            "dpi": dpi,
        }
    finally:
        doc.close()


def parse_notes_dict(notes: Any) -> dict[str, Any]:
    if notes is None:
        return {}
    if isinstance(notes, dict):
        return dict(notes)
    if not isinstance(notes, str) or not notes.strip():
        return {}
    try:
        parsed = json.loads(notes)
    except Exception:
        return {}
    return parsed if isinstance(parsed, dict) else {}


def merge_notes_preserve_image_assets(existing_notes: Any, incoming_notes: Any) -> str:
    """Merge notes JSON; preserve existing image_assets unless incoming provides them."""
    base = parse_notes_dict(existing_notes)
    incoming = parse_notes_dict(incoming_notes)
    merged = dict(base)
    merged.update(incoming)
    inc_assets = incoming.get("image_assets")
    if not isinstance(inc_assets, list) or not inc_assets:
        if isinstance(base.get("image_assets"), list) and base.get("image_assets"):
            merged["image_assets"] = base["image_assets"]
            if "has_image" in base:
                merged["has_image"] = base["has_image"]
    return json.dumps(merged, ensure_ascii=False)


def upsert_notes_image_asset(
    notes: dict[str, Any], asset: dict[str, Any], *, slot: str = ASSET_SLOT
) -> dict[str, Any]:
    assets = notes.get("image_assets")
    if not isinstance(assets, list):
        assets = []
    new_assets: list[dict[str, Any]] = []
    replaced = False
    for a in assets:
        if not isinstance(a, dict):
            continue
        same_slot = a.get("asset_slot") == slot and a.get("source") == "pdf"
        same_path = a.get("path") == asset.get("path")
        if same_slot or same_path:
            new_assets.append(asset)
            replaced = True
        else:
            new_assets.append(a)
    if not replaced:
        new_assets.append(asset)
    notes["image_assets"] = new_assets
    status = str(asset.get("visual_status") or VISUAL_STATUS_ACCEPTED).strip().lower()
    accepted = status == VISUAL_STATUS_ACCEPTED and not asset.get("needs_crop_review")
    notes["has_image"] = bool(accepted)
    notes["needs_image_review"] = not accepted
    if asset.get("visual_review_reasons"):
        notes["visual_review_reasons"] = list(asset.get("visual_review_reasons") or [])
    notes["visual_status"] = status
    return notes


def build_pdf_visual_asset_record(
    *,
    rel_path: str,
    page_1based: int,
    bbox: list[float],
    classification: str,
    visual_type: str | None,
    match_method: str | None,
    match_score: float | None,
    reason: str,
    image_meta: dict[str, Any],
    anchor_id: str,
    asset_slot: str = ASSET_SLOT,
    visual_status: str = VISUAL_STATUS_ACCEPTED,
    visual_review_reasons: list[str] | None = None,
) -> dict[str, Any]:
    status = str(visual_status or VISUAL_STATUS_ACCEPTED).strip().lower()
    reasons = list(visual_review_reasons or [])
    return {
        "asset_type": "pdf_visual_crop",
        "asset_slot": asset_slot,
        "source": "pdf",
        "path": rel_path,
        "display_path": rel_path,
        "page_index": int(page_1based) - 1,
        "source_page": int(page_1based),
        "bbox": list(bbox),
        "needs_crop_review": status != VISUAL_STATUS_ACCEPTED,
        "needs_image_conversion": False,
        "reason": reason,
        "image_description": classification,
        "visual_type": visual_type,
        "visual_classification": classification,
        "visual_status": status,
        "visual_review_reasons": reasons,
        "match_method": match_method,
        "match_score": match_score,
        "question_anchor": anchor_id,
        "width": image_meta.get("width"),
        "height": image_meta.get("height"),
        "file_size": image_meta.get("file_size"),
        "sha256": image_meta.get("sha256"),
        "dpi": image_meta.get("dpi"),
    }


def _example_to_item(row: Any) -> dict[str, Any]:
    notes = parse_notes_dict(getattr(row, "notes", None))
    anchor = notes.get("question_anchor") if isinstance(notes.get("question_anchor"), dict) else {}
    return {
        "id": getattr(row, "id", None),
        "skill_id": getattr(row, "skill_id", None),
        "source_description": getattr(row, "source_description", "") or "",
        "problem_text": getattr(row, "problem_text", "") or "",
        "problem_type": getattr(row, "problem_type", "") or "",
        "source_curriculum": getattr(row, "source_curriculum", "") or "",
        "source_volume": getattr(row, "source_volume", "") or "",
        "source_chapter": getattr(row, "source_chapter", "") or "",
        "source_section": getattr(row, "source_section", "") or "",
        "notes": notes,
        "anchor_id": str(anchor.get("anchor_id") or ""),
        "source_order": anchor.get("source_order"),
        "source_type": anchor.get("source_type") or getattr(row, "problem_type", "") or "",
    }


VISUAL_REGION_SIDECAR_SUFFIX = ".visual_regions.json"


def load_visual_region_overrides(
    pdf_path: str | Path, explicit: dict[str, Any] | None = None
) -> tuple[dict[str, list[dict[str, Any]]], list[str]]:
    """Human-verified figure regions for questions the detector cannot place reliably.

    Sidecar ``<pdf>.visual_regions.json`` next to the paired PDF (or an explicit dict)::

        {"pdf_sha256": "...", "verified_by": "name", "verified_on": "YYYY-MM-DD",
         "regions": {"例題6": [{"page": 8, "bbox": [x0, y0, x1, y1], "why": "hexagon tiles"}], ...}}

    A figure with several parts (main figure + option figures) lists one entry per part, in slot order.
    The sidecar is rejected as a whole unless it names its reviewer and date and its PDF hash matches the
    paired PDF, so a region verified against one printing is never applied to another.
    """
    pdf = Path(pdf_path)
    warnings: list[str] = []
    data = explicit
    if data is None:
        sidecar = pdf.with_name(pdf.name + VISUAL_REGION_SIDECAR_SUFFIX)
        if not sidecar.is_file():
            return {}, warnings
        try:
            data = json.loads(sidecar.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}, ["visual_regions_unreadable"]
    if not isinstance(data, dict) or not data.get("regions"):
        return {}, warnings
    if not str(data.get("verified_by") or "").strip() or not str(data.get("verified_on") or "").strip():
        return {}, ["visual_regions_rejected:reviewer_missing"]
    if str(data.get("pdf_sha256") or "").lower() != fingerprint_file(pdf).lower():
        return {}, ["visual_regions_rejected:pdf_hash_mismatch"]
    out: dict[str, list[dict[str, Any]]] = {}
    for label, specs in (data.get("regions") or {}).items():
        valid = []
        for spec in specs or []:
            bbox = spec.get("bbox") if isinstance(spec, dict) else None
            if isinstance(bbox, list) and len(bbox) == 4 and int(spec.get("page") or 0) > 0 and bbox[2] > bbox[0] and bbox[3] > bbox[1]:
                item = {"page": int(spec["page"]), "bbox": [float(v) for v in bbox], "why": str(spec.get("why") or "")}
                erase = spec.get("erase_boxes")
                if erase is not None:
                    if not isinstance(erase, list) or not all(
                        isinstance(box, list) and len(box) == 4
                        and all(isinstance(v, (int, float)) for v in box)
                        and box[2] > box[0] and box[3] > box[1]
                        for box in erase
                    ):
                        valid = []
                        break
                    item["erase_boxes"] = [[float(v) for v in box] for box in erase]
                valid.append(item)
        if valid and len(valid) == len(specs):
            out[normalize_question_label(str(label))] = valid
        else:
            warnings.append(f"visual_regions_invalid:{label}")
    return out, warnings


def apply_visual_region_overrides(matched: list[dict[str, Any]], overrides: dict[str, list[dict[str, Any]]]) -> list[str]:
    """Mount the verified regions for matching questions; returns the labels applied."""
    applied: list[str] = []
    if not overrides:
        return applied
    for row in matched:
        label = normalize_question_label(re.sub(r"\s*\[[^\]]*\]\s*$", "", str(row.get("source_description") or "")))
        specs = overrides.get(label)
        if not specs:
            continue
        row["visual_crops"] = [
            {
                "page": sp["page"], "bbox": sp["bbox"], "classification": "required", "visual_type": "diagram", "why": sp["why"],
                **({"erase_boxes": sp["erase_boxes"]} if sp.get("erase_boxes") else {}),
            }
            for sp in specs
        ]
        row.update(
            {
                "visual_classification": "required",
                "should_mount": True,
                "visual_status": VISUAL_STATUS_ACCEPTED,
                "visual_review_reasons": [],
                "visual_bbox": list(specs[0]["bbox"]),
                "visual_page": specs[0]["page"],
                "visual_type": "diagram",
                "visual_reason": "manual_verified_region: " + "; ".join(sp["why"] for sp in specs if sp["why"]),
                "match_method": "manual_page_region",
                "match_score": 1.0,
                "needs_review": False,
                "manual_region_override": True,
            }
        )
        if not row.get("pdf_match"):
            row["pdf_match"] = {"page": specs[0]["page"], "question_start_y": specs[0]["bbox"][1]}
        applied.append(label)
    return applied


def enrich_textbook_examples_with_pdf_visuals(
    *,
    pdf_path: str | Path,
    examples: list[Any],
    curriculum_info: dict[str, Any],
    project_root: str | Path | None = None,
    debug_dir: str | Path | None = None,
    write_notes: bool = True,
    publish_assets: bool | None = None,
    dpi: int = DEFAULT_DPI,
    assemble_visual_groups: bool = False,
    region_overrides: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Match/detect/crop/link PDF visuals for TextbookExample rows. Non-fatal per question.

    ``region_overrides`` (or a ``<pdf>.visual_regions.json`` sidecar) carries human-verified figure regions;
    see :func:`load_visual_region_overrides`.  Detector output is otherwise never forced to "correct".
    """
    import fitz

    root = Path(project_root) if project_root else Path.cwd()
    publishing = bool(write_notes if publish_assets is None else publish_assets)
    if publishing and not write_notes:
        raise ValueError("publish_assets requires write_notes=True")
    pdf = Path(pdf_path)
    summary: dict[str, Any] = {
        "ok": True,
        "pdf_path": str(pdf),
        "questions_scanned": 0,
        "questions_matched": 0,
        "high_confidence": 0,
        "visual_candidates": 0,
        "mounted": 0,
        "linked_count": 0,
        "reused_count": 0,
        "skipped_decorative": 0,
        "skipped_low_confidence": 0,
        "skipped_none": 0,
        "errors": 0,
        "text_layer_usable": False,
        "rows": [],
        "warnings": [],
    }

    if not pdf.is_file():
        summary["ok"] = False
        summary["warnings"].append("pdf_missing")
        return summary
    if not examples:
        summary["warnings"].append("no_examples")
        return summary

    items = [_example_to_item(r) for r in examples]
    items.sort(key=lambda x: (int(x.get("source_order") or 10**9), int(x.get("id") or 0)))
    summary["questions_scanned"] = len(items)

    try:
        doc = fitz.open(str(pdf))
    except Exception as exc:
        summary["ok"] = False
        summary["warnings"].append(f"pdf_open_failed:{type(exc).__name__}")
        logger.warning("PDF open failed: %s", exc)
        return summary

    try:
        pages = build_page_index(doc)
    finally:
        doc.close()

    summary["text_layer_usable"] = pdf_text_layer_usable(pages)
    if not summary["text_layer_usable"]:
        summary["warnings"].append("pdf_text_layer_unusable")
        return summary

    matched = match_questions_to_pdf(items, pages)
    matched = assign_question_regions(matched, pages)
    matched = classify_and_detect_visuals(matched, pages, assemble_visual_groups=assemble_visual_groups)
    from core.textbook_b2_11 import correct_pdf_regions
    matched = correct_pdf_regions(matched, pages, pdf, curriculum_info)
    from core.textbook_b2_12 import correct_pdf_visual_regions
    matched = correct_pdf_visual_regions(matched, pages, pdf, curriculum_info)
    overrides, override_warnings = load_visual_region_overrides(pdf, region_overrides)
    summary["warnings"].extend(override_warnings)
    summary["manual_region_overrides_applied"] = apply_visual_region_overrides(matched, overrides)

    curriculum = str(curriculum_info.get("curriculum") or "vocational")
    publisher = str(curriculum_info.get("publisher") or "longteng")
    volume = str(curriculum_info.get("volume") or "")
    chapter_title = str(curriculum_info.get("chapter") or "")
    section_title = str(curriculum_info.get("section") or "")
    by_id = {getattr(r, "id", None): r for r in examples}

    for row in matched:
        pub = {
            "id": row.get("id"),
            "source_description": row.get("source_description"),
            "anchor_id": row.get("anchor_id"),
            "match_score": row.get("match_score"),
            "match_method": row.get("match_method"),
            "page": (row.get("pdf_match") or {}).get("page") if row.get("pdf_match") else None,
            "classification": row.get("visual_classification"),
            "should_mount": row.get("should_mount"),
            "visual_reason": row.get("visual_reason"),
            "visual_status": row.get("visual_status"),
            "visual_review_reasons": list(row.get("visual_review_reasons") or []),
            "visual_bbox": row.get("visual_bbox"),
            "asset_path": None,
            "status": "scanned",
        }
        score = float(row.get("match_score") or 0.0)
        if row.get("pdf_match"):
            summary["questions_matched"] += 1
        if score >= HIGH_CONFIDENCE:
            summary["high_confidence"] += 1

        classification = str(row.get("visual_classification") or "none").strip().lower()
        is_question_required = classification in {"required", "question_required"}
        strong_cue = _text_has_strong_figure_cue(str(row.get("problem_text") or ""), row.get("notes"))
        min_score = LOW_CONFIDENCE if strong_cue else HIGH_CONFIDENCE
        source_fidelity_pass = bool(
            is_question_required
            and row.get("should_mount")
            and row.get("pdf_match")
            and score >= min_score
            and not row.get("needs_review")
        )
        if source_fidelity_pass:
            summary["visual_candidates"] += 1
        elif is_question_required:
            summary["skipped_low_confidence"] += 1
            pub["status"] = "skipped_source_fidelity"
            summary["rows"].append(pub)
            continue
        elif classification in {"helpful", "explanation_only"}:
            # Helpful/explanatory figures are useful for source audit, but they
            # are not part of the question contract and must never be mounted.
            summary["skipped_none"] += 1
            pub["status"] = "skipped_explanation_only"
            summary["rows"].append(pub)
            continue
        elif classification == "solution_only":
            summary["skipped_none"] += 1
            pub["status"] = "skipped_solution_only"
            summary["rows"].append(pub)
            continue
        elif classification == "decorative":
            summary["skipped_decorative"] += 1
            pub["status"] = "skipped_decorative"
            summary["rows"].append(pub)
            continue
        elif classification == "skipped_low_confidence":
            summary["skipped_low_confidence"] += 1
            pub["status"] = "skipped_low_confidence"
            summary["rows"].append(pub)
            continue
        elif not row.get("should_mount"):
            summary["skipped_none"] += 1
            pub["status"] = "skipped_none"
            summary["rows"].append(pub)
            continue

        te = by_id.get(row.get("id"))
        if te is None:
            summary["errors"] += 1
            pub["status"] = "error"
            pub["error"] = "row_missing"
            summary["rows"].append(pub)
            continue

        notes = parse_notes_dict(getattr(te, "notes", None))
        anchor = notes.get("question_anchor") if isinstance(notes.get("question_anchor"), dict) else {}
        anchor_id = str(anchor.get("anchor_id") or row.get("anchor_id") or "")
        if not anchor_id:
            summary["skipped_low_confidence"] += 1
            pub["status"] = "skipped_missing_anchor"
            summary["rows"].append(pub)
            continue

        label = normalize_question_label(str(row.get("source_description") or ""))
        source_type = str(row.get("source_type") or row.get("problem_type") or "textbook_exercise")
        rel_dir = (
            build_production_question_asset_dir(
                curriculum, publisher, volume, chapter_title, section_title
            )
            if publishing
            else build_question_asset_dir(
                curriculum, publisher, volume, chapter_title, section_title
            )
        )
        crop_specs = row.get("visual_crops") or [
            {
                "page": row.get("visual_page") or (row.get("pdf_match") or {}).get("page"),
                "bbox": row.get("visual_bbox"),
                "classification": classification,
                "visual_type": row.get("visual_type"),
            }
        ]
        mounted_assets = []
        try:
            for fig_index, spec in enumerate(crop_specs, start=1):
                page_no = int(spec.get("page") or 0)
                bbox = spec.get("bbox")
                if not page_no or not bbox:
                    raise ValueError("missing_bbox")
                existing_assets = notes.get("image_assets")
                existing = next(
                    (
                        item
                        for item in existing_assets or []
                        if isinstance(item, dict)
                        and item.get("asset_slot") == f"pdf_visual_{fig_index:02d}"
                    ),
                    None,
                )
                rel_path = (
                    production_question_asset_relpath(existing.get("path"))
                    if publishing and existing
                    else None
                )
                if not rel_path:
                    filename = build_question_asset_filename(
                        source_type=source_type,
                        question_title=label,
                        question_id_or_dedupe=anchor_id,
                        fig_index=fig_index,
                        ext="png",
                    )
                    rel_path = f"{rel_dir}/{filename}".replace("\\", "/")
                abs_path = root / rel_path
                reused = abs_path.is_file()
                meta_img = crop_pdf_bbox(
                    pdf, page_no, list(bbox), abs_path, dpi=dpi,
                    erase_boxes=spec.get("erase_boxes"),
                )
                if reused:
                    summary["reused_count"] += 1
                asset = build_pdf_visual_asset_record(
                    rel_path=rel_path,
                    page_1based=page_no,
                    bbox=list(bbox),
                    classification=str(spec.get("classification") or classification),
                    visual_type=spec.get("visual_type") or row.get("visual_type"),
                    match_method=row.get("match_method"),
                    match_score=row.get("match_score"),
                    reason=str(row.get("visual_reason") or ""),
                    image_meta=meta_img,
                    anchor_id=anchor_id,
                    asset_slot=f"pdf_visual_{fig_index:02d}",
                    visual_status=str(
                        row.get("visual_status") or VISUAL_STATUS_ACCEPTED
                    ),
                    visual_review_reasons=list(row.get("visual_review_reasons") or []),
                )
                mounted_assets.append(asset)
                summary["mounted"] += 1
                summary["linked_count"] += 1
            if write_notes:
                for asset in mounted_assets:
                    notes = upsert_notes_image_asset(
                        notes, asset, slot=str(asset.get("asset_slot") or ASSET_SLOT)
                    )
                te.notes = json.dumps(notes, ensure_ascii=False)
            pub["status"] = "mounted"
            pub["asset_path"] = mounted_assets[0]["path"]
            pub["asset_paths"] = [a["path"] for a in mounted_assets]
            pub["sha256"] = mounted_assets[0].get("sha256")
        except Exception as exc:
            summary["errors"] += 1
            pub["status"] = "error"
            pub["error"] = f"{type(exc).__name__}: {exc}"
            logger.warning("PDF visual mount failed id=%s: %s", row.get("id"), exc)
        summary["rows"].append(pub)

    if debug_dir:
        try:
            ddir = Path(debug_dir)
            ddir.mkdir(parents=True, exist_ok=True)
            out = ddir / f"pdf_visual_{_now_iso().replace(':', '')}.json"
            out.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
            summary["debug_path"] = str(out)
        except Exception as exc:
            summary["warnings"].append(f"debug_write_failed:{exc}")

    return summary
