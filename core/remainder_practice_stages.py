"""Staged student practice for one existing B1 skill; no new curriculum cards."""
from __future__ import annotations

import re
from typing import Any

SKILL_ID = "vh_數學B1_RemainderTheorem"
LABELS = {
    "basic": "基礎",
    "advanced": "進階",
    "assessment": "評量",
}
# Default when the current textbook database does not contain an unambiguous
# tier label. These are teaching defaults, not invented source attributions.
DEFAULTS = {
    "basic": (
        "remainder_theorem_state_symbolic",
        "remainder_theorem_direct_eval_written",
        "remainder_theorem_power_composition_written",
        "division_algorithm_reconstruct_eval",
        "remainder_theorem_find_params_written",
    ),
    "advanced": (
        "remainder_theorem_shifted_eval_written",
        "remainder_theorem_high_deg_value_written",
        "remainder_theorem_quadratic_divisor",
        "polynomial_remainder_param_solve_written",
        "polynomial_remainder_of_square_divisibility_choice",
        "remainder_theorem_combined_ops_written",
    ),
    "assessment": (
        "remainder_theorem_parity_eval_choice",
        "remainder_theorem_find_single_param_choice",
        "remainder_theorem_high_deg_value_choice",
        "remainder_theorem_find_params_choice",
        "remainder_theorem_combined_ops_choice",
    ),
}


def source_stage(title: str, source_type: str = "") -> str | None:
    """Read explicit textbook labels; generic 'test', '習題' or options are not evidence."""
    title = str(title or "").partition("|")[0].strip()
    source_type = str(source_type or "").strip().lower()
    if "自我評量" in title or "綜合練習" in title:
        return "assessment"
    if "基礎題" in title or "基礎練習" in title:
        return "basic"
    if "進階題" in title or "進階練習" in title:
        return "advanced"
    if not any(word in title for word in ("模擬", "仿", "補給站", "類題")) and re.search(
        r"(?:(?<!\d)\d{2,3}\s*(?:學年度|年度|年)?\s*統測|^統測歷屆|^歷屆統測|^統測題(?:\s|$))", title
    ):
        return "exam"
    return {
        "basic_exercise": "basic", "advanced_exercise": "advanced",
        "self_assessment": "assessment",
    }.get(source_type)


def practice_stages(type_states: list[dict[str, Any]]) -> list[dict[str, Any]]:
    from flask import has_app_context
    from sqlalchemy.exc import OperationalError
    from core.practice_type_rotation import get_practice_type_pool
    from core.practice_type_mastery import STATUS_MASTERED
    from models import TextbookExample, db

    states = {row["problem_type_id"]: row for row in type_states}
    if not states:
        return []
    pool = get_practice_type_pool(SKILL_ID)
    evidence_types: dict[str, set[str]] = {}
    if has_app_context():
        by_id = {
            int(row["textbook_example_id"]): pt
            for pt, templates in pool.items()
            for row in templates if row.get("textbook_example_id")
        }
        if by_id:
            try:
                records = db.session.query(
                    TextbookExample.id, TextbookExample.source_description, TextbookExample.problem_type,
                ).filter(TextbookExample.skill_id == SKILL_ID, TextbookExample.id.in_(by_id)).all()
                for eid, title, source_type in records:
                    if label := source_stage(title, source_type):
                        evidence_types.setdefault(by_id[int(eid)], set()).add(label)
            except OperationalError:
                pass

    grouped: dict[str, list[str]] = {key: [] for key in LABELS}
    assigned: set[str] = set()
    for default, types in DEFAULTS.items():
        for pt in types:
            if pt not in states:
                continue
            evidence = evidence_types.get(pt, set())
            # Respect one unambiguous original stage, but don't split or
            # double-count a single mastery ID when old labels conflict.
            picked = next(iter(evidence)) if len(evidence) == 1 else default
            grouped["assessment" if picked == "exam" else picked].append(pt)
            assigned.add(pt)
    # If a new runtime type has no teaching assignment, keep it reachable
    # without representing it as an official exam.
    for pt in sorted(states.keys() - assigned):
        evidence = evidence_types.get(pt, set())
        picked = next(iter(evidence)) if len(evidence) == 1 else "advanced"
        grouped["assessment" if picked == "exam" else picked].append(pt)

    result = []
    unlocked = True
    for key, label in LABELS.items():
        types = grouped[key]
        if not types:
            continue
        mastered = [pt for pt in types if states[pt]["status"] == STATUS_MASTERED]
        result.append({
            "id": key, "label": label, "mastered": len(mastered), "total": len(types),
            "complete": len(mastered) == len(types), "unlocked": unlocked,
            "types": types, "pending": [pt for pt in types if pt not in mastered],
        })
        if len(mastered) != len(types):
            unlocked = False
    return result


def pick_stage(stages: list[dict[str, Any]], review_id: str = "") -> dict[str, Any] | None:
    if review_id:
        return next((stage for stage in stages if stage["id"] == review_id and stage["unlocked"]), None)
    return next((stage for stage in stages if not stage["complete"]), stages[-1] if stages else None)
