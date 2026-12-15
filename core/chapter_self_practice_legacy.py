"""Read a local, teacher-verified chapter pack. Raw textbook content stays off Git."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
from types import SimpleNamespace

from flask import current_app, g, has_app_context

from core.chapter_self_practice import _chapter

_COUNTS = {"數學B1": (20, 20, 20), "數學B2": (20, 15, 20, 20), "數學B3": (20, 20, 20, 25)}
_SHA = re.compile(r"[0-9a-f]{64}")


def bank_directory() -> Path:
    return Path(current_app.instance_path) / "chapter_self_practice_bank"


def read_chapter(volume: str, chapter: str, *, directory: Path | None = None) -> list[SimpleNamespace]:
    """Return empty until every original and every verified answer is present."""
    counts = _COUNTS.get(volume)
    num = _chapter(chapter)
    if not counts or not num or not 1 <= num <= len(counts):
        return []
    directory = directory or bank_directory()
    key = f"{volume[-2:]}-{num}"
    try:
        pack = json.loads((directory / f"{key}.json").read_text(encoding="utf-8"))
        items = pack["questions"]
        if pack["schema"] != 1 or pack["book"] != key or len(items) != counts[num - 1] or pack["reviewed"] is not True:
            return []
        rows = []
        for i, q in enumerate(items, 1):
            file = directory / f"{key}-{i:02d}.png"
            if (q["number"] != i or q["correct_label"] not in {"A", "B", "C", "D"}
                    or not isinstance(q["original_text"], str) or not q["original_text"].strip()
                    or not _SHA.fullmatch(q["image_sha256"]) or not isinstance(q["teacher_page"], int)
                    or file.stat().st_size > 4_000_000):
                return []
            if hashlib.sha256(file.read_bytes()).hexdigest() != q["image_sha256"]:
                return []
            prior = q.get("context_number")
            if prior is not None and (not isinstance(prior, int) or not 1 <= prior < i):
                return []
            mastery = q.get("assessment")
            if mastery is not None and (
                not isinstance(mastery, dict)
                or not re.fullmatch(r"vh_數學B[12]_[A-Za-z0-9_]+", mastery.get("skill_id", ""))
                or not mastery["skill_id"].startswith(f"vh_{volume}_")
                or not re.fullmatch(r"[a-z][a-z0-9_]{3,100}_choice", mastery.get("type_id", ""))
            ):
                return []
            rows.append(SimpleNamespace(
                id=-i, skill_id="", source_curriculum="vocational", source_volume=volume,
                source_chapter=chapter, source_section="", source_description=f"CH{num}自我評量 題{i}",
                problem_type="self_assessment", problem_text=q["original_text"],
                notes=None, correct_answer=q["correct_label"], reviewed_image=file.name, context_number=prior, assessment=mastery, chapter_number=num,
                reference_solution=q.get("reference_solution") if isinstance(q.get("reference_solution"), str) else None,
            ))
        return rows
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return []


def assessment_candidates(skill_id: str) -> dict[str, list[SimpleNamespace]]:
    """Only separately reviewed, runnable entries can increase card denominators."""
    if not has_app_context():
        return {}
    match = re.fullmatch(r"vh_(數學B[12])_[A-Za-z0-9_]+", skill_id)
    if not match:
        return {}
    volume = match[1]
    cache = g.setdefault("legacy_chapter_assessment_packs", {})
    directory = bank_directory()
    key = (volume, directory)
    if key not in cache:
        # New card entries currently come exclusively from the three recovered gaps.
        chapters = {"數學B1": (2, 3), "數學B2": (1,)}[volume]
        cache[key] = [row for ch in chapters for row in read_chapter(volume, str(ch), directory=directory)]
    result: dict[str, list[SimpleNamespace]] = {}
    for row in cache[key]:
        meta = row.assessment
        if meta and meta["skill_id"] == skill_id:
            result.setdefault(meta["type_id"], []).append(row)
    return result


def assessment_specs(skill_id: str) -> list[dict]:
    return [{"component_id": f"chapter_original_{row.source_volume[-2:]}_{row.chapter_number}_{-row.id}",
             "source_kind": "test", "problem_type_id": type_id}
            for type_id, rows in assessment_candidates(skill_id).items() for row in rows]


def read_chapter_exams(volume: str, chapter: str, *, directory: Path | None = None) -> list[SimpleNamespace] | None:
    """Load exact historical exam originals with their own confirmed source labels."""
    num = _chapter(chapter)
    if volume not in _COUNTS or not num or not 1 <= num <= len(_COUNTS[volume]):
        return None
    directory = directory or bank_directory()
    key = f"{volume[-2:]}-{num}"
    try:
        pack = json.loads((directory / f"{key}.json").read_text(encoding="utf-8"))
        exams = pack["exams"]
        if pack["schema"] != 1 or pack["book"] != key or pack["reviewed"] is not True or not isinstance(exams, list):
            return None
        rows = []
        for i, q in enumerate(exams, 1):
            file = directory / f"{key}-E{i:02d}.png"
            if (q["number"] != i or q["correct_label"] not in {"A", "B", "C", "D"}
                    or not re.fullmatch(r"\d{2,3} 統測 [A-D]", q["source_label"])
                    or not q["original_text"].strip() or not _SHA.fullmatch(q["image_sha256"])
                    or file.stat().st_size > 4_000_000):
                return None
            if hashlib.sha256(file.read_bytes()).hexdigest() != q["image_sha256"]:
                return None
            rows.append(SimpleNamespace(
                id=-1000-i, skill_id="", source_curriculum="vocational", source_volume=volume,
                source_chapter=chapter, source_section=q["section"], source_description=q["source_label"],
                problem_type="exam_practice", problem_text=q["original_text"],
                notes=None, correct_answer=q["correct_label"], reviewed_image=file.name,
                historical_source_id=q.get("source_id"), context_number=None, reference_solution=None, assessment=None, chapter_number=num,
            ))
        return rows
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None
