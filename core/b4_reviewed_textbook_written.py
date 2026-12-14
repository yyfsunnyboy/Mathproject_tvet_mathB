"""Exact, reviewed answer-field contracts for B4 original written problems."""
from __future__ import annotations

import hashlib
import json
from typing import Any


_FIELD_TYPES = {
    "rational": ("rational_checker", "rational_equivalent"),
    "expression": ("expression_equivalence_checker", "algebraic_equivalent"),
    "expanded": ("expression_equivalence_checker", "algebraic_equivalent"),
    "set": ("solution_set_checker", "unordered_solution_set"),
    "text": ("text_short_checker", "normalized_text"),
    "finite_listing": ("b4_finite_listing_checker", "b4_finite_listing"),
}


def resolve_b4_written_entry(row: Any) -> dict | None:
    """No note: keep existing behavior. Invalid reviewed note: self-study only."""
    if getattr(row, "source_curriculum", None) != "vocational" or getattr(row, "source_volume", None) != "數學B4":
        return None
    raw = getattr(row, "notes", None)
    try:
        notes = json.loads(raw) if isinstance(raw, str) and raw.strip() else raw
    except (TypeError, ValueError):
        return None
    if not isinstance(notes, dict) or "b4_reviewed_written" not in notes:
        return None
    review, anchor = notes["b4_reviewed_written"], notes.get("question_anchor")
    hold = {"mode": "ungraded"}
    if not isinstance(review, dict) or not isinstance(anchor, dict):
        return hold
    anchor_id = anchor.get("anchor_id")
    skill = getattr(row, "skill_id", None)
    source = getattr(row, "problem_text", "") or ""
    if not (
        anchor_id and review.get("anchor_id") == anchor_id
        and str(skill or "").startswith("vh_數學B4_") and review.get("skill_id") == skill
        and review.get("source_sha256") == hashlib.sha256(source.encode("utf-8")).hexdigest()
    ):
        return hold
    adaptation = None
    if review.get("mode") == "reference":
        steps = review.get("reference_solution")
        if not isinstance(steps, list) or not 1 <= len(steps) <= 8 or any(
            not isinstance(step, str) or not 1 <= len(step.strip()) <= 360 for step in steps
        ):
            return hold
        hold = {"mode": "ungraded", "skill_id": skill, "reference_solution": [step.strip() for step in steps]}
        from core.b4_reference_grade_specs import find_reference_grade_spec

        adaptation = find_reference_grade_spec(anchor_id, review)
        if not adaptation:
            return hold
        review = adaptation
    fields = review.get("fields")
    if not isinstance(fields, list) or not 1 <= len(fields) <= 16:
        return hold
    parts: list[dict] = []
    for i, item in enumerate(fields, 1):
        if not isinstance(item, dict):
            return hold
        label, value, kind = (item.get(k) for k in ("label", "answer", "kind"))
        if not isinstance(kind, str) or kind not in _FIELD_TYPES:
            return hold
        if not isinstance(label, str) or not isinstance(value, str) or not (1 <= len(label.strip()) <= 35 and 1 <= len(value.strip()) <= 120):
            return hold
        checker, equivalence = _FIELD_TYPES[kind]
        parts.append({
            "key": f"part_{i}", "label": label.strip(), "expected_answer": value.strip(),
            "checker_key": checker, "checker": checker, "equivalence_type": equivalence,
            "answer_type": {"expanded": "expression", "finite_listing": "text"}.get(kind, kind),
            **({"input_type": "text"} if kind in {"finite_listing", "text"} else {}),
            **({"required_form": "expanded_polynomial"} if kind == "expanded" else {}),
            **({"solution_members": "exact_rational"} if kind == "set" else {}),
        })
    entry = {"mode": "graded", "skill_id": skill, "b4_reviewed_original_written": True}
    if adaptation:
        from core.b4_reference_grade_specs import reflection_reference

        entry.update({
            "reviewed_practice_adaptation": True,
            "practice_prompt_override": str(adaptation.get("prompt") or ""),
            "practice_prompt_append": str(adaptation.get("append") or ""),
            "practice_reflection_reference": reflection_reference(anchor_id) if adaptation.get("partial") is True else "",
        })
    table = review.get("table")
    if table is None and len(parts) == 1 and parts[0]["answer_type"] != "text":
        part = parts[0]
        contract = {k: part[k] for k in ("checker_key", "checker", "equivalence_type", "answer_type", "required_form", "solution_members") if k in part}
        entry.update(answer=part["expected_answer"], answer_contract=contract)
        return entry
    entry["answer"] = {part["key"]: part["expected_answer"] for part in parts}
    entry["answer_contract"] = {
        "answer_type": "multi_part", "checker": "multi_part_answer_checker",
        "checker_key": "multi_part_answer_checker", "equivalence_type": "multi_part_answer", "parts": parts,
    }
    entry["presentation_mode"] = "multi_part"
    if table is not None:
        if not isinstance(table, dict):
            return hold
        headers, rows, coords = (table.get(k) for k in ("headers", "rows", "blank_cells"))
        if not isinstance(headers, list) or not isinstance(rows, list) or not isinstance(coords, list):
            return hold
        if not 2 <= len(headers) <= 8 or not 1 <= len(rows) <= 10 or len(coords) != len(parts):
            return hold
        if any(not isinstance(row, list) or len(row) != len(headers) for row in rows):
            return hold
        if any(not isinstance(x, str) or len(x) > 36 for x in headers + [cell for row in rows for cell in row]):
            return hold
        if any(not isinstance(cell, list) or len(cell) != 2 or any(type(x) is not int for x in cell) for cell in coords):
            return hold
        if coords != sorted(coords) or len(set(map(tuple, coords))) != len(coords):
            return hold
        if any(not (0 <= r < len(rows) and 0 <= col < len(headers) and rows[r][col] == "") for r, col in coords):
            return hold
        entry["presentation_mode"] = "table_fill"
        entry["table_data"] = {"headers": headers, "rows": rows, "blank_cells": [
            {"row": r, "col": col, "field_key": part["key"], "label": part["label"],
             "expected_answer": part["expected_answer"], "input_type": "number"}
            for (r, col), part in zip(coords, parts, strict=True)
        ]}
    return entry
