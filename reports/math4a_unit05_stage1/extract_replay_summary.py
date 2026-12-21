"""Extract an anonymous Stage 1 summary from isolated replay JSON files.

The summary keeps question labels, PDF pages, Gate results, figure counts,
Skill assignments, answer-field presence, table structure, and hashes. It omits
response tokens, question and solution text, asset paths, and local machine paths.

Usage:
    python reports/math4a_unit05_stage1/extract_replay_summary.py BASELINE.json CANDIDATE.json OUTPUT.json
"""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))


def _private_use(text):
    return sorted({f"U+{ord(c):04X}" for c in str(text or "") if 0xE000 <= ord(c) <= 0xF8FF or 0xF0000 <= ord(c) <= 0x10FFFD})


def _linked(description):
    match = re.search(r"linked_example=([^|\]\s]+)", str(description or ""))
    return match.group(1) if match else None


def _text_hash(value):
    return hashlib.sha256(str(value or "").encode("utf-8")).hexdigest()


def _gate(gate):
    return {
        "status": gate.get("status"),
        "stage1_ready": gate.get("stage1_ready"),
        "rows": gate.get("rows"),
        "blocked": [
            {"label": item.get("label"), "reasons": item.get("reasons") or []}
            for item in gate.get("blocked") or []
        ],
        "needs_review": [
            {"label": item.get("label"), "reasons": item.get("reasons") or []}
            for item in gate.get("needs_review") or []
        ],
        "reasons": gate.get("reasons") or {},
    }


def _contract(contract):
    if not isinstance(contract, dict):
        return None
    summary = {
        key: contract[key]
        for key in ("mode", "auto_grade", "answer_input_type")
        if key in contract
    }
    for key in ("selection", "reviewed_answer", "concept", "signed_value", "answer_cardinality", "order_matters"):
        if key in contract:
            summary[key] = contract[key]
    if isinstance(contract.get("parts"), list):
        summary["parts"] = [
            {
                key: part[key]
                for key in (
                    "part", "mode", "auto_grade", "reviewed_answer", "concept",
                    "answer_cardinality", "order_matters",
                )
                if key in part
            }
            for part in contract["parts"]
        ]
    summary["recorded_in_notes_only"] = True
    summary["student_grading_verified"] = False
    return summary


def _tables(stem, evidence):
    from core.docx_data_tables import array_fingerprints

    tables = []
    for body in re.findall(r"\\begin\{array\}\{[^}]*\}(.*?)\\end\{array\}", stem, flags=re.S):
        rows = [r for r in re.split(r"\\\\", body.replace(r"\hline", "")) if r.strip()]
        tables.append([[cell.strip() for cell in re.split(r"(?<!\\)&", row)] for row in rows])
    return {
        "evidence": [
            {key: table.get(key) for key in ("fingerprint", "original_fingerprint", "n_rows", "n_cols", "location", "expected", "representable")}
            for table in evidence.get("tables") or []
            if isinstance(table, dict)
        ],
        "stem_fingerprints": array_fingerprints(stem),
        "cells": tables,
    }


def _run(report):
    result = (report.get("status") or {}).get("result") or {}
    capture = report.get("capture") or {}
    rows = []
    for row in capture.get("rows") or []:
        notes = row.get("notes") or {}
        assets = []
        for asset in notes.get("image_assets") or []:
            assets.append({
                "source_page": asset.get("source_page"),
                "bbox": asset.get("bbox"),
                "sha256": asset.get("sha256"),
                "width": asset.get("width"),
                "height": asset.get("height"),
            })
        stem_review = notes.get("manual_stem_review") or {}
        enrichment = notes.get("pdf_visual_enrichment") or {}
        page = stem_review.get("page")
        page_source = "manual_stem_review" if page is not None else None
        if page is None and enrichment.get("page") is not None:
            page = enrichment.get("page")
            page_source = "pdf_visual_enrichment"
        if page is None and assets:
            page = assets[0].get("source_page")
            page_source = "image_asset"
        dependency = notes.get("source_dependency")
        resolution = notes.get("source_dependency_resolution") or {}
        stem = str(row.get("problem_text") or "")
        solution = str(row.get("detailed_solution") or "")
        binding = notes.get("skill_binding") or {}
        evidence = notes.get("source_evidence") or {}
        rows.append({
            "label": row.get("label"),
            "staged_id": row.get("id"),
            "secondary_skill_ids": binding.get("secondary_skill_ids") or [],
            "stem_pictures": [
                {
                    "sha256": picture.get("sha256"),
                    "location": picture.get("location"),
                    "expected": picture.get("expected"),
                    "name": picture.get("name"),
                }
                for picture in evidence.get("pictures") or []
                if isinstance(picture, dict)
            ],
            "stem_array_count": stem.count(r"\begin{array}"),
            "solution_array_count": solution.count(r"\begin{array}"),
            "arrays_balanced": (
                stem.count(r"\begin{array}") == stem.count(r"\end{array}")
                and solution.count(r"\begin{array}") == solution.count(r"\end{array}")
            ),
            "stem_contains_sqrt": r"\sqrt" in stem,
            "stem_mentions_figure": "如圖" in stem or "右圖" in stem,
            "source_chapter": row.get("source_chapter") or "單元5 空間中的平面",
            "source_section": row.get("source_section") or "5.空間中的平面",
            "native_tables": _tables(stem, evidence),
            "source_description_needs_review": "needs_review=true" in str(row.get("source_description") or ""),
            "table_transcription_review": [
                item.get("kind") for item in notes.get("stage1_review_changes") or []
                if isinstance(item, dict) and "table" in str(item.get("kind"))
            ],
            "source_section_basis": "captured row" if row.get("source_section") else "reviewed source configuration and existing formal unit section",
            "linked_example": _linked(row.get("source_description")),
            "continues_example_text": "承例題" in str(row.get("problem_text") or ""),
            "source_dependency_requires_example_data": (
                dependency.get("requires_example_data") if isinstance(dependency, dict) else None
            ),
            "dependency_resolved_by_reviewed_stem_repair": bool(resolution.get("resolved_by_reviewed_stem_repair")),
            "solution_private_use_symbols": _private_use(row.get("detailed_solution")),
            "stem_private_use_symbols": _private_use(row.get("problem_text")),
            "solution_circled_labels": [mark for mark in "①②③" if mark in str(row.get("detailed_solution") or "")],
            "skill_id": row.get("skill_id"),
            "pdf_page": page,
            "pdf_page_source": page_source,
            "reviewed_stem_sha256": stem_review.get("reviewed_stem_sha256"),
            "problem_text_sha256": _text_hash(row.get("problem_text")),
            "detailed_solution_sha256": _text_hash(row.get("detailed_solution")),
            "pdf_visual_status": notes.get("pdf_visual_status"),
            "assets": assets,
            "correct_answer_status": "populated" if str(row.get("correct_answer") or "").strip() else "empty",
            "detailed_solution_status": "populated" if str(row.get("detailed_solution") or "").strip() else "empty",
            "contains_eq_overlay": r"\o\ac" in (str(row.get("problem_text") or "") + str(row.get("detailed_solution") or "")),
            "eq_overlay_count": (str(row.get("problem_text") or "") + str(row.get("detailed_solution") or "")).count(r"\o\ac"),
            "shared_true_false_instruction": "下列敘述對的打「○」，錯的打「×」。" in str(row.get("problem_text") or ""),
            "response_contract": _contract(notes.get("source_response_contract")),
        })
    return {
        "http_statuses": [item.get("status") for item in report.get("responses") or []],
        "http_errors": [
            (item.get("json") or {}).get("error")
            for item in report.get("responses") or []
            if (item.get("json") or {}).get("error")
        ],
        "task_state": (report.get("status") or {}).get("state"),
        "dry_run": result.get("dry_run"),
        "staged_rolled_back": result.get("staged_rolled_back"),
        "parsed_questions": result.get("parsed_questions"),
        "mathtype_found": result.get("mathtype_found"),
        "mathtype_converted": result.get("mathtype_converted"),
        "formula_failures": result.get("formula_failures"),
        "eq_fields": result.get("eq_fields"),
        "pdf_visual_status_counts": result.get("pdf_visual_status_counts"),
        "pdf_visual_status_counts_stage": "visual enrichment, before reviewed figure removal",
        "final_pdf_visual_status_counts": dict(sorted(
            __import__("collections").Counter(
                str((row.get("notes") or {}).get("pdf_visual_status")) for row in capture.get("rows") or []
            ).items()
        )),
        "result_gate": result.get("stage1_gate"),
        "review_gate": _gate((capture.get("review") or {}).get("gate") or {}),
        "review_issues": [
            {"id": item.get("id"), "reason": item.get("reason")}
            for item in (capture.get("review") or {}).get("issues") or []
            if isinstance(item, dict)
        ],
        "skill_map": {
            key: (capture.get("skill_map") or {}).get(key)
            for key in ("applied", "map_id", "changed", "unmapped", "missing", "linked", "error")
        },
        "bound_skill_ids": result.get("bound_skill_ids"),
        "formal_skills_reused": result.get("formal_skills_reused"),
        "formal_skills_created": result.get("formal_skills_created"),
        "isolated_database_origin": report.get("isolated_database_origin"),
        "formal_db_accessed": report.get("formal_db_accessed"),
        "blocked_staged_ids": [
            {"id": item.get("id"), "label": item.get("label"), "reasons": item.get("reasons") or []}
            for item in ((capture.get("review") or {}).get("gate") or {}).get("blocked") or []
        ],
        "isolated_db_scope_unchanged": report.get("isolated_db_scope_unchanged"),
        "isolated_scope_count_before": report.get("isolated_scope_count_before"),
        "isolated_scope_count_after": report.get("isolated_scope_count_after"),
        "sources": report.get("sources"),
        "figure_question_count": sum(1 for row in rows if row["assets"]),
        "asset_count": sum(len(row["assets"]) for row in rows),
        "rows": rows,
    }


def main():
    baseline_path, candidate_path, output_path = map(Path, sys.argv[1:4])
    summary = {
        "fixture": "math4a_unit05_stage1_replay_summary",
        "isolation": "Each replay used a new empty SQLite database. The formal database and its backups were not opened.",
        "extraction": "programmatic projection of isolated POST /textbook_importer_v3 dry-run replays",
        "entrypoint": "POST /textbook_importer_v3",
        "scope": {
            "curriculum": "general",
            "volume": "數學4A",
            "publisher": "longteng",
            "chapter": "單元5 空間中的平面",
            "section": "5.空間中的平面",
        },
        "formal_import_performed": False,
        "gencode_v3_started": False,
        "student_grading_verified": False,
        "baseline": _run(json.loads(baseline_path.read_text(encoding="utf-8"))),
        "candidate": _run(json.loads(candidate_path.read_text(encoding="utf-8"))),
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
