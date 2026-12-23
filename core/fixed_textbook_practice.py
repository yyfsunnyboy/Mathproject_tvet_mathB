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


def _verified_math2_scatter_original(row, entry):
    """Grade an exact U9 original only with its authenticated source figure."""
    from copy import deepcopy
    from core.math2_verified_scatter_originals import ORIGINALS, load_verified_scatter_media

    if (
        getattr(row, "source_curriculum", "") != "general"
        or getattr(row, "source_volume", "") != "數學2"
        or getattr(row, "source_chapter", "") != "單元9 二維數據分析"
    ):
        return entry
    source_id = getattr(row, "id", 0)
    spec = ORIGINALS.get(source_id)
    if spec is None:
        return entry
    media = load_verified_scatter_media(CONFIG_PATH.parent.parent / "uploads", spec)
    if not media:
        return {
            **entry,
            "verified_figure_only": True,
            "figure_media": [],
            "missing_verified_figure_message": "教材原圖未能載入，本題暫不判分。",
        }
    return {
        **entry,
        **deepcopy(spec["practice"]),
        "mode": "graded",
        "verified_figure_only": True,
        "figure_media": media,
        "oracle": {"method": "verified_original_scatter", "verified": True},
    }


def math2_verified_scatter_original_for_chapter(row):
    """Only the reviewed rank/choice/fit workbook position is enabled in chapter mode."""
    if getattr(row, "id", 0) != 12960:
        return None
    entry = entry_for_row(row)
    return entry if entry and entry.get("verified_figure_only") else None


def entry_for_row(row: Any) -> dict[str, Any] | None:
    """The entry for a TextbookExample row, only if the row still carries the reviewed stem and the same skill."""
    from core.b4_reviewed_textbook_written import resolve_b4_written_entry
    from core.junior_kangxuan_originals import entry_for_junior_reviewed_row
    if getattr(row,"source_curriculum",None)=="junior_high":
        junior=entry_for_junior_reviewed_row(row)
        if junior:return junior

    if getattr(row, "id", None) in (2101654, 2101669):
        from core.math3a_u09_manual_originals import entry_for_original

        return entry_for_original(row)
    if getattr(row, "id", None) in (2101605, 2101613, 2101617, 2101633):
        from core.math3a_u08_manual_originals import entry_for_original

        return entry_for_original(row)
    if getattr(row, "id", None) in (2101561, 2101562, 2101564, 2101566):
        from core.math3a_u07_manual_plotting import entry_for_plot

        return entry_for_plot(row)
    if getattr(row, "id", None) in (2101491, 2101492, 2101494, 2101495):
        from core.math3a_u05_manual_plotting import entry_for_plot

        return entry_for_plot(row)
    if getattr(row, "id", None) == 12277:
        from core.math1_number_line_reference import math1_number_line_reference

        return math1_number_line_reference(row)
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
    return (_verified_math2_scatter_original(row, entry)
            if getattr(row, "id", 0) in {12948, 12954, 12960, 12963} else entry)


def entries_for_skill(skill_id: str, rows: list[Any]) -> list[dict[str, Any]]:
    """Selector items for the practice page (id, label, graded) in textbook order."""
    out = []
    for row in sorted(rows, key=lambda r: r.id):
        entry = entry_for_row(row)
        if entry and str(entry.get("skill_id")) == str(skill_id):
            out.append({"id": row.id, "label": entry.get("label") or f"教材題 {row.id}", "graded": entry["mode"] == "graded"})
    return out



def math2_classroom_links(skill_id: str, rows: list[Any]) -> list[dict[str, Any]]:
    """Reviewed classroom originals reachable from their normal general-high Skill page."""
    out = []
    for row in sorted(rows, key=lambda row: row.id):
        if (getattr(row, "skill_id", None) != skill_id
                or not str(getattr(row, "source_description", "")).startswith(("隨堂練習", "例題"))):
            continue
        if getattr(row, "id", None) in (2101491, 2101492, 2101494, 2101495):
            from core.math3a_u05_manual_plotting import entry_for_plot

            entry = entry_for_plot(row)
        elif getattr(row, "id", None) in (2101654, 2101669):
            from core.math3a_u09_manual_originals import entry_for_original

            entry = entry_for_original(row)
        elif getattr(row, "id", None) in (2101605, 2101613, 2101617, 2101633):
            from core.math3a_u08_manual_originals import entry_for_original

            entry = entry_for_original(row)
        elif getattr(row, "id", None) in (2101561, 2101562, 2101564, 2101566):
            from core.math3a_u07_manual_plotting import entry_for_plot

            entry = entry_for_plot(row)
        elif getattr(row, "id", None) == 12277:
            from core.math1_number_line_reference import math1_number_line_reference

            entry = math1_number_line_reference(row)
        else:
            entry = _math2_late_in_class_reference(row) or math2_preview_reference_for_row(row)
        if entry:
            out.append({"id": row.id, "label": entry["label"]})
    return out


def skill_has_selfcheck_rows(rows: list[Any]) -> bool:
    """True when some row of the skill is reviewed self-check practice (no verdict): such a skill mixes graded and ungraded rows."""
    return any((entry_for_row(row) or {}).get("mode") == "ungraded" for row in rows)
