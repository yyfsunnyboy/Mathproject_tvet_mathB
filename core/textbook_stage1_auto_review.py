"""Bounded, source-backed Stage 1 review for the existing textbook importer.

This module mutates only row objects in the caller's pending transaction. It does
not commit, delete rows, publish assets, or execute model-generated code.
"""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any, Callable

from core.textbook_stage1_gate import evaluate_stage1_gate, math_fidelity_issues, private_use_symbols

SYMBOLS = {"F0C7": "∩", "F0C8": "∪", "F0A2": "′", "F03E": ">", "F03C": "<", "F03D": "="}
MARKER = re.compile(r"\[MATH_PARSE_FAILED:symbol:Symbol:([0-9A-F]{4})\]")
MAX_HEAL_PASSES = 1
MAX_AI_ITEMS = 12


def verified_visual_regions(pdf_path: str | Path, *, curriculum: str, volume: str, chapter: str,
                            docx_sha256: str | None = None) -> dict | None:
    """Reuse a reviewed page/region only for the exact PDF hash and unit scope."""
    path = Path(pdf_path)
    catalog = Path(__file__).resolve().parents[1] / "configs/stage1_verified_visual_regions.json"
    if not path.is_file() or not catalog.is_file():
        return None
    fingerprint = _sha(path)
    if (curriculum, volume, chapter) == ("general", "數學3A", "單元7 對數函數"):
        scoped = catalog.with_name("stage1_math3a_u07_source_review.json")
        if scoped.is_file():
            entry = json.loads(scoped.read_text(encoding="utf-8"))
            if (fingerprint, docx_sha256, curriculum, volume, chapter) == (
                entry.get("pdf_sha256"), entry.get("docx_sha256"), entry.get("curriculum"),
                entry.get("volume"), entry.get("chapter"),
            ):
                return entry
        return None
    for entry in json.loads(catalog.read_text(encoding="utf-8")).get("sources", []):
        if (entry.get("pdf_sha256"), entry.get("curriculum"), entry.get("volume"), entry.get("chapter")) == (
            fingerprint, curriculum, volume, chapter
        ):
            if entry.get("require_docx_sha256") and docx_sha256 != entry.get("docx_sha256"):
                return None
            return entry
    return None


def apply_verified_answer_workspaces(notes: dict, specs: list[dict], *, pdf_sha256: str,
                                     verified_by: str, verified_on: str) -> list[str]:
    """Reclassify teacher-verified blank drawing grids from required stem figures to answer workspace.

    Only a DOCX stem picture whose SHA-256 is named by a verified spec changes; every other stem picture
    stays required, so a real figure in the same question still needs an accepted crop. Returns issues;
    any issue leaves ``notes`` unchanged.
    """
    evidence = notes.get("source_evidence") if isinstance(notes.get("source_evidence"), dict) else None
    pictures = [p for p in ((evidence or {}).get("pictures") or []) if isinstance(p, dict)]
    if not verified_by or not verified_on or not pdf_sha256:
        return ["answer_workspace_reviewer_missing"]
    matched: list[tuple[dict, dict]] = []
    for spec in specs or []:
        digest = str((spec or {}).get("docx_picture_sha256") or "")
        bbox = (spec or {}).get("bbox")
        if not digest or not isinstance(bbox, list) or len(bbox) != 4 or int(spec.get("page") or 0) < 1:
            return ["answer_workspace_spec_invalid"]
        hits = [p for p in pictures if p.get("location") == "stem" and p.get("sha256") == digest]
        if not hits:
            return ["answer_workspace_picture_not_found"]
        matched.extend((p, spec) for p in hits)
    if not matched:
        return ["answer_workspace_spec_invalid"]
    workspaces = []
    for picture, spec in matched:
        picture["expected"] = False
        picture["role"] = "answer_workspace"
        workspaces.append({
            "docx_picture_sha256": picture.get("sha256"), "docx_picture_name": picture.get("name"),
            "page": int(spec["page"]), "bbox": [float(v) for v in spec["bbox"]], "why": str(spec.get("why") or ""),
            "source_pdf_sha256": pdf_sha256, "verified_by": verified_by, "verified_on": verified_on,
            "runtime": "handwriting_scratchpad",
        })
    notes["answer_workspace"] = workspaces
    return []


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def _notes(row: Any) -> dict:
    try:
        value = json.loads(getattr(row, "notes", "") or "{}")
        return value if isinstance(value, dict) else {}
    except (TypeError, ValueError):
        return {}


def _source_verified(docx: Path, pdf: Path) -> tuple[str, str]:
    if not docx.is_file() or not pdf.is_file():
        raise ValueError("authoritative_source_missing")
    return _sha(docx), _sha(pdf)


def _from_current_source(row: Any, docx_hash: str, pdf_hash: str) -> bool:
    provenance = _notes(row).get("source_provenance") or {}
    return ((provenance.get("primary") or {}).get("sha256") == docx_hash
            and (provenance.get("optional_enrich_pdf") or {}).get("sha256") == pdf_hash)


def apply_verified_text_review(row: Any, notes: dict, review: dict | None, *,
                               docx_hash: str, pdf_hash: str, page_count: int,
                               allowed_skills: dict[str, str] | None = None) -> int | None:
    """Apply a source-specific human decision to an identical, verified stem."""
    if not review or review.get("docx_sha256") != docx_hash:
        return None
    spec = (review.get("verified_stems") or {}).get(_row_label(row))
    if not isinstance(spec, dict):
        return None
    stem = str(getattr(row, "problem_text", "") or "")
    stem_hash = hashlib.sha256(stem.encode("utf-8")).hexdigest()
    page = spec.get("page")
    if not isinstance(page, int) or not 1 <= page <= page_count or stem_hash != spec.get("stem_sha256"):
        return None
    if not spec.get("why") or not review.get("verified_by") or not review.get("verified_on"):
        return None
    if "reviewed_linked_example" in spec:
        linked_example = spec["reviewed_linked_example"]
        if review.get("pdf_sha256") != pdf_hash or not (
            linked_example is None or isinstance(linked_example, str)
            and re.fullmatch(r"例題[1-9][0-9]*", linked_example)
        ):
            return None
    target_skill = spec.get("skill_id")
    if target_skill and (target_skill not in (allowed_skills or {}) or not spec.get("classification_reason")):
        return None
    solution_repair = spec.get("detailed_solution_repair")
    if solution_repair:
        if not isinstance(solution_repair, dict):
            return None
        current_solution = str(getattr(row, "detailed_solution", "") or "")
        replacement = str(solution_repair.get("text") or "").strip()
        if (not replacement
                or hashlib.sha256(current_solution.encode("utf-8")).hexdigest() != solution_repair.get("previous_sha256")
                or math_fidelity_issues(replacement) or private_use_symbols(replacement)):
            return None
        if solution_repair.get("require_pdf_sha256") is True and review.get("pdf_sha256") != pdf_hash:
            return None
    stem_repair = spec.get("problem_text_repair")
    if stem_repair is not None:
        # Unlike inferred normalization, a stem repair changes givens. Both
        # the exact old stem and the reviewed PDF/Word pair must match.
        if not isinstance(stem_repair, str) or review.get("pdf_sha256") != pdf_hash:
            return None
        stem_repair = stem_repair.strip()
        if not stem_repair or math_fidelity_issues(stem_repair) or private_use_symbols(stem_repair):
            return None
    reviewed_table = spec.get("source_table_transcription")
    if reviewed_table is not None:
        # Retain the Word evidence, but verify the PDF-corrected table cells
        # rather than requiring the student stem to display known-bad cells.
        from core.docx_data_tables import array_fingerprints, expected_stem_tables
        evidence = notes.get("source_evidence")
        if not isinstance(reviewed_table, dict) or not isinstance(evidence, dict) or not stem_repair:
            return None
        tables = expected_stem_tables(evidence)
        previous_fp = reviewed_table.get("before")
        corrected_fp = reviewed_table.get("after")
        if (
            not isinstance(previous_fp, str) or not isinstance(corrected_fp, str)
            or previous_fp == corrected_fp
            or len(tables) != 1 or tables[0].get("fingerprint") != previous_fp
            or array_fingerprints(stem) != [previous_fp]
            or array_fingerprints(stem_repair) != [corrected_fp]
        ):
            return None
    ignored = set(spec.get("misattributed_pictures") or [])
    if ignored:
        evidence = notes.get("source_evidence") or {}
        pictures = [
            p for p in (evidence.get("pictures") or [])
            if isinstance(p, dict) and p.get("location") == "stem" and p.get("expected", True)
        ]
        # Never mark a real attached figure, a new stem picture, or an unreviewed referent as optional.
        assets = notes.get("image_assets") or []
        # A verified false positive may already have been accepted by the PDF
        # detector. Remove it only if every attached crop is individually named
        # in the exact Word/PDF plus stem review, never on a label alone.
        ignored_pdf = set(spec.get("misattributed_pdf_assets") or [])
        if (bool(assets) != bool(ignored_pdf)
                or (assets and (review.get("pdf_sha256") != pdf_hash
                    or any(not isinstance(asset, dict) for asset in assets)
                    or {asset.get("sha256") for asset in assets} != ignored_pdf))
                or {p.get("sha256") for p in pictures} != ignored
                or re.search(r"如圖|附圖|上圖|下圖|右圖|左圖|圖中", stem)):
            return None
        if ignored_pdf:
            notes.pop("image_assets", None)
            notes["has_image"] = False
            notes.pop("visual_status", None)
            enrichment = notes.get("pdf_visual_enrichment")
            if isinstance(enrichment, dict):
                enrichment.update(result="reviewed_not_required", classification="not_required",
                                  visual_bbox=None, visual_reason=spec["why"])
            _record(notes, kind="reviewed_misattributed_pdf_crops", before=",".join(sorted(ignored_pdf)),
                    after="", source_hash=pdf_hash, confidence=1.0)
        for picture in pictures:
            picture["expected"] = False
            picture["role"] = "misattributed_neighbor_figure"
        notes["pdf_visual_status"] = "NO_VISUAL_REQUIRED"
        notes.pop("visual_required_missing", None)
        notes.pop("needs_image_review", None)
        notes["manual_visual_review"] = {"source_pdf_sha256": pdf_hash, "result": spec["why"]}
    if target_skill:
        previous_skill = str(getattr(row, "skill_id", "") or "")
        setattr(row, "skill_id", target_skill)
        notes["skill_binding"] = {
            "source": "reviewed_exact_source_stem", "previous_skill_id": previous_skill,
            "confidence": 1.0, "evidence": spec["classification_reason"], "source_pdf_sha256": pdf_hash,
        }
        _record(notes, kind="reviewed_exact_skill", before=previous_skill,
                after=target_skill, source_hash=docx_hash, confidence=1.0)
    if stem_repair:
        setattr(row, "problem_text", stem_repair)
        notes.setdefault("raw_problem_backup", stem)
        if reviewed_table is not None:
            tables[0]["original_fingerprint"] = previous_fp
            tables[0]["fingerprint"] = corrected_fp
            _record(notes, kind="reviewed_exact_table_transcription", before=previous_fp,
                    after=corrected_fp, source_hash=pdf_hash, confidence=1.0)
        _record(notes, kind="reviewed_exact_problem_text_repair", before=stem,
                after=stem_repair, source_hash=docx_hash, confidence=1.0)
    if solution_repair:
        setattr(row, "detailed_solution", replacement)
        _record(notes, kind="reviewed_exact_solution_repair", before=current_solution,
                after=replacement, source_hash=docx_hash, confidence=1.0)
    if "reviewed_linked_example" in spec:
        from core.textbook_processor import _apply_confirmed_linked_example
        report = {"linked": []}
        _apply_confirmed_linked_example(
            row, notes, _row_label(row), spec["reviewed_linked_example"], review, report
        )
    if stem_repair and spec.get("stem_repair_resolves_dependency") is True:
        dependency = notes.get("source_dependency")
        current_stem = str(getattr(row, "problem_text", "") or "")
        if isinstance(dependency, dict) and dependency.get("kind") == "continues_example" and not re.search(
            r"承\s*例題", current_stem
        ):
            notes.pop("source_dependency", None)
            notes["source_dependency_resolution"] = {
                "previous": dependency,
                "resolved_by_reviewed_stem_repair": True,
                "requires_example_data": False,
                "linked_example": spec.get("reviewed_linked_example"),
                "source_pdf_sha256": pdf_hash,
                "source_docx_sha256": docx_hash,
            }
    response_contract = spec.get("response_contract")
    if isinstance(response_contract, dict) and review.get("pdf_sha256") == pdf_hash:
        notes["source_response_contract"] = {
            **response_contract,
            "source_docx_sha256": docx_hash,
            "source_pdf_sha256": pdf_hash,
            "reviewed_stem_sha256": stem_hash,
        }
    notes["manual_stem_review"] = {
        "source_pdf_sha256": pdf_hash, "source_docx_sha256": docx_hash,
        "page": page, "reviewed_stem_sha256": stem_hash,
        "verified_by": review["verified_by"], "verified_on": review["verified_on"],
        "result": spec["why"],
    }
    notes.pop("review_required_by_confidence", None)
    if notes.get("pdf_visual_status") == "NO_VISUAL_REQUIRED" or (
        notes.get("pdf_visual_status") == "VISUAL_ATTACHED" and not notes.get("needs_image_review")
    ):
        notes.pop("needs_review", None)
    return page


def _source_symbol_codes(docx: Path) -> set[str]:
    with zipfile.ZipFile(docx) as package:
        xml = package.read("word/document.xml").decode("utf-8")
    return set(re.findall(r'<w:sym\b[^>]*w:char="([0-9A-Fa-f]{4})"', xml, flags=re.I))


def _chinese(text: str) -> str:
    return "".join(re.findall(r"[\u4e00-\u9fff]", text or ""))


def _ordered_chinese_match(stem: str, text: str) -> bool:
    pos = 0
    for char in stem:
        pos = text.find(char, pos)
        if pos < 0:
            return False
        pos += 1
    return True


def _math_tokens(text: str) -> Counter[str]:
    formulae = re.findall(r"\\\((.*?)\\\)|\\\[(.*?)\\\]", text, flags=re.S)
    math = " ".join(inline or display for inline, display in formulae)
    math = re.sub(r"\\[A-Za-z]+", " ", math)
    return Counter(re.findall(r"\d+|[A-Za-z]|[+\-=]", math))


def _pdf_tokens(text: str) -> Counter[str]:
    return Counter(re.findall(r"\d+|[A-Za-z]|[+\-=]", text))


def _local_math_match(stem: str, required: Counter[str], blocks: list[tuple]) -> bool:
    # PDF formula glyphs often occupy adjacent text blocks, not the Chinese stem block.
    lead = stem[:2]
    for block in blocks:
        if lead not in _chinese(block[4]):
            continue
        y = block[1]
        nearby = " ".join(b[4] for b in blocks if y - 20 <= b[1] <= y + 50)
        if not required - _pdf_tokens(nearby):
            return True
    return False


def _nearby_pdf_pages(row: Any, rows: list[Any], page_count: int) -> list[int]:
    notes = _notes(row)
    page = (notes.get("pdf_visual_enrichment") or {}).get("page")
    if isinstance(page, int) and 1 <= page <= page_count:
        return [page] + [p for distance in (1, 2) for p in (page - distance, page + distance)
                         if 1 <= p <= page_count]
    order = (notes.get("question_anchor") or {}).get("source_order")
    if not isinstance(order, int):
        return []
    neighbors = []
    for other in rows:
        if other is row:
            continue
        other_notes = _notes(other)
        other_order = (other_notes.get("question_anchor") or {}).get("source_order")
        other_page = (other_notes.get("pdf_visual_enrichment") or {}).get("page")
        if isinstance(other_order, int) and isinstance(other_page, int) and 1 <= other_page <= page_count:
            neighbors.append((other_order, other_page))
    previous = max((x for x in neighbors if x[0] < order), default=None)
    following = min((x for x in neighbors if x[0] > order), default=None)
    if previous and following:
        low, high = min(previous[1], following[1]), max(previous[1], following[1])
    elif previous or following:
        low = high = (previous or following)[1]
    else:
        return []
    return list(range(max(1, low - 1), min(page_count, high + 1) + 1)) if high - low <= 3 else []


def _unique_full_stem_pages(stem_text: str, stem_chinese: str, pdf_pages: list[str], raw_pages: list[str]) -> list[int]:
    """Pages whose long stem fragment occurs once in the PDF.

    A repeated phrase is not enough: the fragment must be at least 12 normalized
    characters, appear on exactly one page, and the full Chinese stem must be in order there.
    """
    from core.textbook_pdf_visual import extract_match_phrases, normalize_pdf_text

    phrases = [phrase for phrase in extract_match_phrases(stem_text) if len(phrase) >= 12]
    if len(stem_chinese) < 6 or not phrases:
        return []
    norms = [normalize_pdf_text(text) for text in raw_pages]
    required = _math_tokens(stem_text)
    found: list[int] = []
    for index, (chinese_page, raw, norm) in enumerate(zip(pdf_pages, raw_pages, norms), start=1):
        if not _ordered_chinese_match(stem_chinese, chinese_page):
            continue
        if required - _pdf_tokens(raw):
            continue
        hits = [phrase for phrase in phrases if phrase in norm]
        if not hits:
            continue
        longest = max(hits, key=len)
        if sum(longest in other for other in norms) != 1:
            continue
        found.append(index)
    return found


def _pdf_fidelity(row: Any, notes: dict, pdf_pages: list[str], raw_pages: list[str],
                  page_blocks: list[list[tuple]], rows: list[Any]) -> tuple[int, str] | None:
    stem_text = str(getattr(row, "problem_text", "") or "")
    stem = _chinese(stem_text)
    if not stem:
        return None
    page = (notes.get("pdf_visual_enrichment") or {}).get("page")
    if (len(stem) >= 6 and isinstance(page, int) and 1 <= page <= len(pdf_pages)
            and _ordered_chinese_match(stem, pdf_pages[page - 1])):
        return page, "ordered_chinese_on_mapped_page"
    required = _math_tokens(stem_text)
    if not required or not any(token.isdigit() for token in required) or len(required) < 2:
        return None
    matches = []
    local_matches = []
    for candidate in _nearby_pdf_pages(row, rows, len(pdf_pages)):
        if not _ordered_chinese_match(stem, pdf_pages[candidate - 1]):
            continue
        if required - _pdf_tokens(raw_pages[candidate - 1]):
            continue
        matches.append(candidate)
        if _local_math_match(stem, required, page_blocks[candidate - 1]):
            local_matches.append(candidate)
    if len(local_matches) == 1:
        return local_matches[0], "localized_chinese_and_math_tokens"
    if len(stem) < 6:
        return None
    if len(matches) == 1:
        return matches[0], "nearby_chinese_and_math_tokens"
    # The mapped page and its neighbors lack the stem. A single full-PDF stem
    # fragment can still verify the page; a repeated phrase cannot.
    unique_pages = _unique_full_stem_pages(stem_text, stem, pdf_pages, raw_pages)
    if len(unique_pages) == 1:
        return unique_pages[0], "unique_stem_across_pdf"
    return None


def _asset_file(asset: dict, roots: list[Path]) -> Path | None:
    relative = Path(str(asset.get("path") or ""))
    if not relative.parts or relative.is_absolute() or ".." in relative.parts:
        return None
    return next((root / relative for root in roots if (root / relative).is_file()), None)


def _verified_figure_assets(row: Any, notes: dict, pdf_pages: list[str], roots: list[Path],
                            sha_owners: dict[str, int]) -> list[dict]:
    """Assets that may clear a stale 'figure missing' state; each proof is independent of unit/question number.

    The crop must be a required PDF figure of *this* question: file exists with the recorded SHA-256, comes
    from the authoritative PDF page that carries the question stem, is bound to this row's anchor, is
    classified required (never solution-only/decorative/helpful), and is not shared with another row.
    """
    anchor_id = (notes.get("question_anchor") or {}).get("anchor_id")
    stem = _chinese(str(getattr(row, "problem_text", "") or ""))
    verified = []
    for asset in notes.get("image_assets") or []:
        if not isinstance(asset, dict):
            continue
        page, digest = asset.get("source_page"), str(asset.get("sha256") or "")
        if (asset.get("source") != "pdf" or asset.get("asset_type") != "pdf_visual_crop"
                or str(asset.get("visual_status") or "").lower() != "accepted" or asset.get("needs_crop_review")
                or str(asset.get("visual_classification") or "").lower() != "required"
                or not anchor_id or asset.get("question_anchor") != anchor_id
                or not isinstance(page, int) or not 1 <= page <= len(pdf_pages)
                or not digest or sha_owners.get(digest, 0) != 1):
            continue
        path = _asset_file(asset, roots)
        if path is None or _sha(path) != digest:
            continue
        text, pos = pdf_pages[page - 1], 0
        for char in stem:
            pos = text.find(char, pos)
            if pos < 0:
                break
            pos += 1
        else:
            if len(stem) >= 6:
                verified.append(asset)
    return verified


def _row_label(row: Any) -> str:
    return str(getattr(row, "source_description", "") or "").split(" [", 1)[0].strip()


def _record(notes: dict, *, kind: str, before: str, after: str, source_hash: str, confidence: float) -> None:
    if before == after:
        return
    history = notes.setdefault("stage1_auto_review", [])
    entry = {"kind": kind, "before": before[:300], "after": after[:300],
             "before_sha256": hashlib.sha256(before.encode()).hexdigest(),
             "after_sha256": hashlib.sha256(after.encode()).hexdigest(),
             "source_sha256": source_hash, "confidence": confidence}
    # Idempotent on re-import of the same source: a notes transition is recorded once per source;
    # text replacements are keyed by their exact original text.
    key = ("kind", "source_sha256") + (("before_sha256",) if kind == "source_symbol" else ())
    if not any(all(old.get(k) == entry[k] for k in key) for old in history):
        history.append(entry)


def _default_ai_review(items: list[dict], allowed_skills: dict[str, str]) -> list[dict]:
    """Existing Gemini client, strict JSON suggestions only; one bounded call."""
    if not items:
        return []
    from core.ai_analyzer import get_model
    from core.textbook_processor_v2 import _call_gemini_with_retry, safe_load_gemini_json
    prompt = (
        "You review textbook metadata only. Return JSON object {\"items\":[{\"id\":integer,"
        "\"skill_id\":string|null,\"confidence\":number,\"evidence\":string}]}. "
        "Choose skill_id only from the supplied chapter skills. Evidence must be an exact "
        "substring of that question's stem. Do not rewrite math or invent figures. "
        "Use null when uncertain.\n"
        + json.dumps({"skills": allowed_skills, "questions": items}, ensure_ascii=False)
    )
    raw = _call_gemini_with_retry(get_model("architect"), prompt, queue=None,
                                  context_message="Stage 1 bounded metadata review", parse_json=True)
    parsed = safe_load_gemini_json(raw) if raw else {}
    return parsed.get("items", []) if isinstance(parsed, dict) and isinstance(parsed.get("items"), list) else []


def review_and_heal_rows(
    rows: list[Any], *, docx_path: str | Path, pdf_path: str | Path,
    expected_count: int, allowed_skills: dict[str, str],
    ai_review: Callable[[list[dict], dict[str, str]], list[dict]] | None = None,
    asset_roots: list[str | Path] | None = None,
) -> dict:
    """One deterministic pass, at most one AI metadata call, then the existing Gate.

    A semantic proposal is accepted only with exact stem evidence, a bound skill,
    and high confidence. Figure crops remain with the existing visual pipeline;
    uncertain or unmatched figures remain manual review items.
    """
    docx, pdf = Path(docx_path), Path(pdf_path)
    docx_hash, pdf_hash = _source_verified(docx, pdf)
    # Rows of another printing/source are never healed or deleted here: deletion needs the explicit,
    # reference-checked replacement authorization. They are reported and keep the Gate from READY.
    stale_rows = [r for r in rows if not _from_current_source(r, docx_hash, pdf_hash)]
    stale_marks = {id(r) for r in stale_rows}
    rows = [r for r in rows if id(r) not in stale_marks]
    if not rows:
        raise ValueError("authoritative_source_provenance_mismatch")
    import fitz
    with fitz.open(pdf) as document:
        raw_pages = [page.get_text() for page in document]
        page_blocks = [page.get_text("blocks") for page in document]
        pages = [_chinese(text) for text in raw_pages]
    pdf_pages = pages
    roots = [Path(r) for r in asset_roots or []] or [Path(__file__).resolve().parents[1]]
    sha_owners: dict[str, int] = {}
    for row in rows:
        for asset in _notes(row).get("image_assets") or []:
            if isinstance(asset, dict) and asset.get("sha256"):
                sha_owners[asset["sha256"]] = sha_owners.get(asset["sha256"], 0) + 1
    source_codes = _source_symbol_codes(docx)
    reviewed_sources = {}
    for row in rows:
        scope = tuple(str(getattr(row, field, "") or "") for field in ("source_curriculum", "source_volume", "source_chapter"))
        if scope not in reviewed_sources:
            reviewed_sources[scope] = verified_visual_regions(
                pdf, curriculum=scope[0], volume=scope[1], chapter=scope[2], docx_sha256=docx_hash
            )
    issues: list[dict] = []
    changes: list[dict] = []
    if stale_rows:
        issues.append({"reason": "stale_rows_require_manual_cleanup",
                       "ids": [getattr(r, "id", None) for r in stale_rows], "count": len(stale_rows)})
    anchors = [_notes(r).get("question_anchor") or {} for r in rows]
    orders = [a.get("source_order") for a in anchors]
    ids = [a.get("anchor_id") for a in anchors]
    if (len(rows) != expected_count or len(set(ids)) != len(rows) or None in ids
            or not all(isinstance(order, int) for order in orders)
            or sorted(orders) != list(range(1, expected_count + 1))):
        issues.append({"reason": "source_count_or_anchor_order_mismatch", "rows": len(rows), "expected": expected_count})
    proposals = []
    for row in rows:
        notes = _notes(row)
        rid = getattr(row, "id", None)
        scope = tuple(str(getattr(row, field, "") or "") for field in ("source_curriculum", "source_volume", "source_chapter"))
        reviewed_page = apply_verified_text_review(
            row, notes, reviewed_sources[scope], docx_hash=docx_hash, pdf_hash=pdf_hash,
            page_count=len(pages), allowed_skills=allowed_skills,
        )
        # A hash-verified repair may have replaced the imported stem or solution.
        stem = str(getattr(row, "problem_text", "") or "")
        solution = str(getattr(row, "detailed_solution", "") or "")
        fidelity = ((reviewed_page, "verified_exact_source_stem") if reviewed_page else
                    _pdf_fidelity(row, notes, pages, raw_pages, page_blocks, rows))
        faithful = fidelity is not None
        if not faithful:
            issues.append({"id": rid, "reason": "stem_not_verified_against_pdf"})
        elif fidelity[1] != "ordered_chinese_on_mapped_page":
            enrichment = notes.get("pdf_visual_enrichment") or {}
            previous_page = enrichment.get("page")
            enrichment["page"] = fidelity[0]
            enrichment["page_source"] = "stage1_pdf_fidelity"
            notes["pdf_visual_enrichment"] = enrichment
            notes["pdf_fidelity_verification"] = {
                "method": fidelity[1], "previous_page": previous_page,
                "verified_page": fidelity[0], "source_pdf_sha256": pdf_hash,
            }
            if previous_page != fidelity[0]:
                changes.append({"id": rid, "field": "pdf_visual_enrichment.page",
                                "before": previous_page, "after": fidelity[0], "kind": "source_page_alignment"})
        for field, value in (("problem_text", stem), ("detailed_solution", solution)):
            markers = MARKER.findall(value)
            if markers and all(code in SYMBOLS and code in source_codes for code in markers):
                fixed = MARKER.sub(lambda m: SYMBOLS[m.group(1)], value)
                setattr(row, field, fixed)
                _record(notes, kind="source_symbol", before=value, after=fixed,
                        source_hash=docx_hash, confidence=1.0)
                changes.append({"id": rid, "field": field, "kind": "source_symbol"})
            elif markers:
                issues.append({"id": rid, "reason": "unverified_symbol_code", "codes": markers})
        # The PDF pipeline may attach a verified crop after the importer recorded
        # a provisional missing-figure warning. Reconcile that stale warning.
        stale_visual = (notes.get("pdf_visual_status") in ("VISUAL_UNCERTAIN", "VISUAL_REQUIRED_MISSING")
                        or bool(notes.get("visual_required_missing")))
        if stale_visual and notes.get("image_assets"):
            if _verified_figure_assets(row, notes, pdf_pages, roots, sha_owners):
                before = json.dumps(notes, ensure_ascii=False, sort_keys=True)
                notes["pdf_visual_status"] = "VISUAL_ATTACHED"
                notes["visual_required_missing"] = False
                notes["needs_review"] = bool(notes.get("needs_review_before_visual", False))
                if notes.get("image_warning") == "missing_docx_image_asset":
                    notes.pop("image_warning", None)
                    notes["image_warning_resolved_by"] = "pdf_visual"
                _record(notes, kind="verified_visual_attached", before=before,
                        after=json.dumps(notes, ensure_ascii=False, sort_keys=True),
                        source_hash=pdf_hash, confidence=1.0)
                changes.append({"id": rid, "field": "notes", "kind": "verified_visual_attached"})
            else:
                issues.append({"id": rid, "reason": "visual_asset_unverified"})
        # A requested student drawing is not a missing *provided* question image.
        if ("利用樹狀圖" in stem or "畫出樹狀圖" in stem) and not re.search(r"如圖|右圖|左圖|下圖|上圖", stem):
            if notes.get("pdf_visual_status") in ("VISUAL_UNCERTAIN", "VISUAL_REQUIRED_MISSING") and not notes.get("image_assets"):
                before = json.dumps(notes, ensure_ascii=False, sort_keys=True)
                notes["pdf_visual_status"] = "NO_VISUAL_REQUIRED"
                notes.pop("visual_required_missing", None)
                notes.pop("needs_review", None)
                notes["manual_visual_review"] = {"source_pdf_sha256": pdf_hash,
                                                 "result": "student_must_draw; no supplied figure in question"}
                _record(notes, kind="student_drawn_visual", before=before,
                        after=json.dumps(notes, ensure_ascii=False, sort_keys=True),
                        source_hash=pdf_hash, confidence=1.0)
                changes.append({"id": rid, "field": "notes", "kind": "student_drawn_visual"})
        if faithful and not MARKER.search(str(getattr(row, "problem_text", "") or "")):
            if notes.get("review_required_by_confidence") and notes.get("pdf_visual_status") == "NO_VISUAL_REQUIRED":
                before = json.dumps(notes, ensure_ascii=False, sort_keys=True)
                notes["manual_stem_review"] = {"source_pdf_sha256": pdf_hash, "result": fidelity[1]}
                notes.pop("review_required_by_confidence", None)
                notes.pop("needs_review", None)
                _record(notes, kind="source_text_match", before=before,
                        after=json.dumps(notes, ensure_ascii=False, sort_keys=True),
                        source_hash=pdf_hash, confidence=1.0)
                changes.append({"id": rid, "field": "notes", "kind": "source_text_match"})
        binding = notes.get("skill_binding") or {}
        if binding.get("source") == "unmapped_in_source_skill_map" and faithful:
            proposals.append({"id": rid, "label": _row_label(row), "stem": stem[:600],
                              "current_skill_id": str(getattr(row, "skill_id", "") or "")})
        row.notes = json.dumps(notes, ensure_ascii=False)
    if proposals:
        if len(proposals) > MAX_AI_ITEMS:
            issues.append({"reason": "ai_review_limit_exceeded", "count": len(proposals)})
        else:
            try:
                advice = (ai_review or _default_ai_review)(proposals, allowed_skills)
            except Exception as exc:
                advice = []
                issues.append({"reason": "ai_review_unavailable", "error": type(exc).__name__})
            by_id = {x.get("id"): x for x in advice if isinstance(x, dict)}
            for proposal in proposals:
                rid = proposal["id"]
                item = by_id.get(rid) or {}
                target = str(item.get("skill_id") or "")
                evidence = str(item.get("evidence") or "").strip()
                try: confidence = float(item.get("confidence") or 0)
                except (ValueError, TypeError): confidence = 0
                if target not in allowed_skills or confidence < .98 or len(_chinese(evidence)) < 4 or evidence not in proposal["stem"]:
                    issues.append({"id": rid, "reason": "skill_binding_requires_human_review"})
                    continue
                row = next(r for r in rows if getattr(r, "id", None) == rid)
                before = str(row.skill_id)
                row.skill_id = target
                notes = _notes(row)
                notes["skill_binding"] = {"source": "stage1_ai_review", "previous_skill_id": before,
                                           "confidence": confidence, "evidence": evidence,
                                           "source_pdf_sha256": pdf_hash}
                notes.pop("needs_review", None)
                row.notes = json.dumps(notes, ensure_ascii=False)
                if before != target:
                    changes.append({"id": rid, "field": "skill_id", "before": before, "after": target,
                                    "kind": "bounded_ai_metadata"})
    gate = evaluate_stage1_gate(rows)
    if issues:
        reasons = dict(gate["reasons"])
        for issue in issues:
            reason = issue["reason"]
            reasons[reason] = reasons.get(reason, 0) + 1
        gate = dict(gate, status="BLOCKED", stage1_ready=False,
                    reasons=reasons, auto_review_issues=issues)
    return {"gate": gate, "issues": issues, "changes": changes,
            "source": {"docx_sha256": docx_hash, "pdf_sha256": pdf_hash},
            "heal_passes": MAX_HEAL_PASSES, "ai_items": len(proposals)}


def publish_staged_assets(rows: list[Any], staging_root: str | Path, project_root: str | Path) -> list[Path]:
    """Copy hash-checked staged crops before the caller commits; return newly made paths for rollback."""
    staging_root, project_root = Path(staging_root), Path(project_root)
    created: list[Path] = []
    try:
        for row in rows:
            for asset in _notes(row).get("image_assets") or []:
                relative = Path(str(asset.get("path") or ""))
                if not relative.parts or relative.is_absolute() or ".." in relative.parts or relative.parts[0] != "uploads":
                    raise ValueError("invalid_question_asset_path")
                src, dst = staging_root / relative, project_root / relative
                expected = str(asset.get("sha256") or "")
                if dst.exists():
                    if _sha(dst) != expected:
                        raise ValueError("question_asset_destination_conflict")
                    continue
                if not src.is_file() or _sha(src) != expected:
                    raise ValueError("staged_question_asset_missing_or_mismatch")
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
                if _sha(dst) != expected:
                    raise ValueError("published_question_asset_mismatch")
                created.append(dst)
        return created
    except Exception:
        for path in created:
            path.unlink(missing_ok=True)
        raise
