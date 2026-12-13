"""Opt-in B3 pilot policy, sharing the B1/B2 ledger and progression."""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

STAGE_ORDER = ("basic", "advanced", "assessment")
SOURCE_KINDS = {
    "example": "basic", "textbook_example": "basic", "quiz": "basic",
    "in_class_practice": "basic", "basic_exercise": "basic",
    "advanced_exercise": "advanced", "self_assessment": "assessment",
    "exam_practice": "assessment",
}


@lru_cache(maxsize=1)
def b3_pilot_sources():
    path = Path(__file__).with_name("b3_practice_stage_sources.json")
    return json.loads(path.read_text(encoding="utf-8"))


def is_b3_pilot_skill(skill_id: str) -> bool:
    from flask import current_app, has_app_context

    return (
        has_app_context()
        and current_app.config.get("B3_STAGED_PRACTICE_PILOT", False) is True
        and skill_id in b3_pilot_sources()["skills"]
    )


def stage_from_label(label: str = "", kind: str = "") -> str | None:
    from core.b1_practice_stages import source_stage

    tagged = source_stage(label, kind)
    if tagged:
        return "assessment" if tagged == "exam" else tagged
    title = str(label or "").strip()
    return "basic" if title.startswith("隨堂") or re.match(r"^例\s*\d", title) else None


def stage_for_b3_type(skill_id, templates, db_labels) -> str:
    evidence = set()
    archived = b3_pilot_sources()["labels"]
    for template in templates:
        source_id = int(template.get("textbook_example_id") or 0)
        label = archived.get(str(source_id), {})
        archived_title = label.get("label", "") if label.get("skill") == skill_id else ""
        stage = (stage_from_label(*db_labels.get(source_id, ("", "")))
                 or stage_from_label(archived_title)
                 or SOURCE_KINDS.get(template.get("source_kind")))
        if stage:
            evidence.add(stage)
    return next((s for s in STAGE_ORDER if s in evidence), "basic")
