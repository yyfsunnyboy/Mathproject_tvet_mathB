"""Reviewed Math 2 original-question solutions, tied to the exact displayed question."""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from core.fixed_textbook_practice import stem_sha256

_CONFIG = Path(__file__).resolve().parents[1] / "configs/general_high_math2_late_verified_solutions.json"


@lru_cache(maxsize=1)
def _entries():
    if not _CONFIG.is_file():
        return {}
    doc = json.loads(_CONFIG.read_text(encoding="utf-8"))
    if doc.get("schema") != 1 or not isinstance(doc.get("entries"), dict):
        raise ValueError("invalid Math 2 reference solution inventory")
    return doc["entries"]


def verified_chapter_steps(row, *, displayed_stem: str | None = None) -> list[str]:
    if (getattr(row, "source_curriculum", None), getattr(row, "source_volume", None)) != ("general", "數學2"):
        return []
    entry = _entries().get(str(row.id), {})
    if entry.get("skill_id") != row.skill_id or entry.get("problem_text_sha256") != stem_sha256(row.problem_text):
        return []
    expected_display_hash = entry.get("rendered_problem_text_sha256") or entry.get("displayed_stem_sha256")
    if expected_display_hash:
        if displayed_stem is None or expected_display_hash != stem_sha256(displayed_stem):
            return []
    elif displayed_stem is not None and displayed_stem != row.problem_text:
        return []
    steps = entry.get("reference_solution")
    if not isinstance(steps, list) or not all(isinstance(step, str) and step.strip() for step in steps):
        return []
    return steps
