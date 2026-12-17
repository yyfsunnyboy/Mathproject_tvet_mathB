"""Fixed textbook practice: textbook rows that have no dynamic Generator but must still be usable on the student practice page.

A row is listed in ``configs/fixed_textbook_practice.json`` with a ``mode``:

* ``graded``   - a reviewed reference answer exists (independently derived, evidence recorded in the entry) and the payload carries a normal
                 answer contract, so the shared checker grades it exactly like a generated question;
* ``ungraded`` - no reliable automatic grading: the question, handwriting canvas and a verified step-by-step reference solution are offered and
                 no verdict, streak, mastery or mistake record is produced (``check_mode = ungraded_self_study``).

An entry is bound to the Stage 1 stem by SHA-256: if the textbook row is changed, the entry stops applying (it never grades a different question).
Nothing here writes to the database; the Stage 1 rows are only read.
"""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path
from typing import Any

CONFIG_PATH = Path(__file__).resolve().parents[1] / "configs" / "fixed_textbook_practice.json"
_cache: dict[str, Any] = {"mtime": None, "entries": {}}


def stem_sha256(problem_text: str) -> str:
    return hashlib.sha256(str(problem_text or "").encode("utf-8")).hexdigest()


def load_entries() -> dict[int, dict[str, Any]]:
    try:
        mtime = CONFIG_PATH.stat().st_mtime_ns
    except OSError:
        return {}
    if _cache["mtime"] != mtime:
        try:
            data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
            entries = {int(k): v for k, v in (data.get("entries") or {}).items() if isinstance(v, dict) and v.get("mode") in ("graded", "ungraded")}
        except (OSError, ValueError):
            entries = {}
        _cache.update(mtime=mtime, entries=entries)
    return _cache["entries"]


@lru_cache(maxsize=1)
def _math2_reference_entries():
    path = CONFIG_PATH.with_name("general_high_math2_fixed_reference_preview.json")
    data = json.loads(path.read_text(encoding="utf8"))
    if data.get("schema") != 1 or any(
        entry.get("mode") != "ungraded" for entry in data["entries"].values()
    ):
        raise ValueError("Unsafe Math 2 fixed-reference preview")
    return {int(k): v for k, v in data["entries"].items()}


def math2_preview_reference_for_row(row: Any) -> dict[str, Any] | None:
    from core.general_high_practice_policy import math2_review_enabled

    if (not math2_review_enabled()
            or getattr(row, "source_curriculum", "") != "general"
            or getattr(row, "source_volume", "") != "數學2"
            or getattr(row, "source_chapter", "") != "單元1 數列與遞迴關係"):
        return None
    entry = _math2_reference_entries().get(int(getattr(row, "id", 0) or 0))
    if (entry and getattr(row, "skill_id", "") == entry.get("skill_id")
            and stem_sha256(getattr(row, "problem_text", "")) == entry.get("problem_text_sha256")):
        return entry
    return None


def math2_reviewed_reference_media(entry: dict[str, Any]) -> list[dict[str, str]]:
    """Fallback for the specific hash-bound original; never expose a teacher-source page."""
    figure = entry.get("reviewed_source_figure")
    expected_path = "static/question_assets/general/math2_u1_12673_verified_finger_count.png"
    if not isinstance(figure, dict) or figure.get("path") != expected_path:
        return []
    path = CONFIG_PATH.parent.parent / expected_path
    try:
        if hashlib.sha256(path.read_bytes()).hexdigest() != figure.get("sha256"):
            return []
    except OSError:
        return []
    return [{"url": "/" + expected_path, "path": expected_path, "display_path": expected_path}]


@lru_cache(maxsize=1)
def _math2_late_in_class_entries():
    path = CONFIG_PATH.with_name("general_high_math2_late_isolated_preview.json")
    if not path.is_file():
        return {}
    data = json.loads(path.read_text(encoding="utf8"))
    return {
        (unit["unit"], item["example"]): item
        for unit in data["units"]
        if unit["curriculum"] == "general" and unit["volume"] == "數學2" and unit["chapter_only"]
        for item in unit.get("in_class", [])
    }


def _math2_late_in_class_reference(row: Any) -> dict[str, Any] | None:
    from core.general_high_practice_policy import math2_late_catalog_enabled

    if (not math2_late_catalog_enabled()
            or getattr(row, "source_curriculum", "") != "general"
            or getattr(row, "source_volume", "") != "數學2"):
        return None
    key = (getattr(row, "source_chapter", ""), getattr(row, "id", 0))
    item = _math2_late_in_class_entries().get(key)
    solution = str(getattr(row, "detailed_solution", "") or "")
    if (not item or item["skill"] != getattr(row, "skill_id", "")
            or item["source_label"] != getattr(row, "source_description", "")
            or item["source_sha256"] != stem_sha256(getattr(row, "problem_text", ""))
            or item["solution_sha256"] != stem_sha256(solution)):
        return None
    media = []
    if item.get("figure_sha256") and item["example"] == 2101209:
        # No client-supplied path and no general exposure of the teacher source files.
        from base64 import b64encode
        image = CONFIG_PATH.parent.parent / "reports/gh_math2_unit12_backfill/assets/unit12_quiz09_figure.png"
        if image.is_file():
            content = image.read_bytes()
            if hashlib.sha256(content).hexdigest() == item["figure_sha256"]:
                media = [{"url": "data:image/png;base64," + b64encode(content).decode("ascii")}]
    return {
        "mode": "ungraded", "skill_id": item["skill"], "label": item["source_label"],
        "reference_solution": [solution] if solution else ["本題尚無已核對的參考解法，請參閱課本。"],
        "math2_late_reference": True,
        "math2_requires_source_image": item.get("requires_source_image", False),
        "math2_source_media": media,
    }


def _verified_math2_scatter_reading(row, entry):
    """An original reading task may be graded only with its verified visible figure."""
    from base64 import b64encode
    from io import BytesIO
    from PIL import Image

    if (
        getattr(row, "source_curriculum", "") != "general"
        or getattr(row, "source_volume", "") != "數學2"
        or getattr(row, "source_chapter", "") != "單元9 二維數據分析"
    ):
        return entry
    path = (
        CONFIG_PATH.parent.parent / "uploads/question_assets/general/longteng/數學2"
        / "ch_unknown_單元9_二維數據分析/sec_unknown_9二維數據分析"
        / "in_class_practice_隨堂練習1_source_typein_class_practice_linked_example例題1_dedupebdb3912c8fe3f983_general__fig1.png"
    )
    missing = {
        **entry,
        "verified_figure_only": True,
        "figure_media": [],
        "missing_verified_figure_message": "教材原圖未能載入，本題暫不判分。",
    }
    try:
        content = path.read_bytes()
        if hashlib.sha256(content).hexdigest() != "38246d6974bab718907520d540e9b0e93224b909d9274a74baa545b705793800":
            return missing
        with Image.open(BytesIO(content)) as original:
            crop = original.crop((824, 52, 1212, 403))
            result = BytesIO()
            crop.save(result, format="PNG")
    except (OSError, ValueError):
        return missing
    return {
        **entry,
        "mode": "graded",
        "label": "隨堂練習1 讀散布圖判讀相關方向",
        "answer": "A",
        "presentation_mode": "single_choice",
        "answer_contract": {
            "answer_type": "single_choice",
            "checker_key": "choice_label_checker",
            "presentation_mode": "single_choice",
            "answer_equivalence": "choice_label",
        },
        "choices": [{"label": label, "text": text} for label, text in
                    zip("ABC", ("正相關", "負相關", "零相關"))],
        "reference_solution": ["觀察散布圖，點群整體由左下往右上分布；體重增加時身高也大致增加，因此呈正相關。"],
        "verified_figure_only": True,
        "figure_media": [{"url": "data:image/png;base64," + b64encode(result.getvalue()).decode("ascii")}],
        "oracle": {"method": "verified_original_scatter_trend", "verified": True},
    }


def entry_for_row(row: Any) -> dict[str, Any] | None:
    """The entry for a TextbookExample row, only if the row still carries the reviewed stem and the same skill."""
    from core.b4_reviewed_textbook_written import resolve_b4_written_entry

    b4_entry = resolve_b4_written_entry(row)
    if b4_entry:
        return b4_entry
    if trial_entry := math2_preview_reference_for_row(row):
        return trial_entry
    if late_entry := _math2_late_in_class_reference(row):
        return late_entry
    entry = load_entries().get(int(getattr(row, "id", 0) or 0))
    if not entry:
        return None
    if str(getattr(row, "skill_id", "")) != str(entry.get("skill_id")) or stem_sha256(getattr(row, "problem_text", "")) != entry.get("problem_text_sha256"):
        return None
    return _verified_math2_scatter_reading(row, entry) if getattr(row, "id", 0) == 12948 else entry


def entries_for_skill(skill_id: str, rows: list[Any]) -> list[dict[str, Any]]:
    """Selector items for the practice page (id, label, graded) in textbook order."""
    out = []
    for row in sorted(rows, key=lambda r: r.id):
        entry = entry_for_row(row)
        if entry and str(entry.get("skill_id")) == str(skill_id):
            out.append({"id": row.id, "label": entry.get("label") or f"教材題 {row.id}", "graded": entry["mode"] == "graded"})
    return out



def math2_classroom_links(skill_id: str, rows: list[Any]) -> list[dict[str, Any]]:
    """Reviewed textbook originals available from the normal Math 2 Skill page."""
    out = []
    for row in sorted(rows, key=lambda row: row.id):
        if (getattr(row, "skill_id", None) != skill_id
                or not str(getattr(row, "source_description", "")).startswith(("隨堂練習", "例題"))):
            continue
        entry = _math2_late_in_class_reference(row) or math2_preview_reference_for_row(row)
        if entry:
            out.append({"id": row.id, "label": entry["label"]})
    return out


def skill_has_selfcheck_rows(rows: list[Any]) -> bool:
    """True when some row of the skill is reviewed self-check practice (no verdict): such a skill mixes graded and ungraded rows."""
    return any((entry_for_row(row) or {}).get("mode") == "ungraded" for row in rows)
