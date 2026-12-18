"""Release-time provenance and exact select-all grading for Math3A U01 only."""
from hashlib import sha256
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parents[1]
DOMAIN = "general_high.math3a_radian_measure"
MULTI_SKILL = "gh_DefinitionOfRadianMeasure"
MULTI_COMPONENTS = frozenset({"src_2101346", "src_2101352"})
MULTI_TYPE = "m3a_u01_coterminal_multiselect"


def _read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def _table_repaired_hash():
    catalog = _read(ROOT / "configs/stage1_verified_visual_regions.json")
    approved_pdf = "ff8509ca6af0324eac4c7982e79c2a33f1c22b83aca6c11f71be65b887aa6281"
    source = next(entry for entry in catalog["sources"] if entry["pdf_sha256"] == approved_pdf)
    return sha256(source["verified_stems"]["隨堂練習4"]["problem_text_repair"].encode()).hexdigest()


def live_math3a_u01_sources_match():
    """Fail closed if any of the 37 exact sources was replaced or silently relabeled."""
    from models import TextbookExample
    catalog = _read(ROOT / "configs/general_high_math3a_u01_pilot_coverage.json")
    rows = TextbookExample.query.filter_by(
        source_curriculum=catalog["curriculum"], source_volume=catalog["volume"],
        source_chapter=catalog["chapter"],
    ).all()
    expected = catalog["sources"]
    if set(expected) != {str(row.id) for row in rows} or len(rows) != 37:
        return False
    for row in rows:
        src = expected[str(row.id)]
        stem = _table_repaired_hash() if row.id == 2101351 else src["stem_sha256"]
        if (
            row.skill_id != src["skill"] or row.source_description != src["source_label"]
            or sha256(row.problem_text.encode()).hexdigest() != stem
        ):
            return False
    return True


def is_reviewed_math3a_u01_multiselect(skill_id, question):
    return skill_id == MULTI_SKILL and question.get("component_id") in MULTI_COMPONENTS


def grade_reviewed_math3a_u01_multiselect(submitted, question, routes):
    """None means the requested component/stage/type combination is not enabled."""
    from core.checkers.exact_multi_choice import exact_choice_set_matches
    role = question.get("mastery_problem_type_id")
    component = question.get("component_id")
    selected = routes.get(role)
    if (
        role != MULTI_TYPE or not selected or selected[0] != "advanced" or component not in selected[1]
        or question.get("problem_type_id") != MULTI_TYPE or question.get("answer_type") != "multi_choice"
        or question.get("presentation_mode") != "multi_choice"
    ):
        return None
    return exact_choice_set_matches(submitted, question.get("correct_answer"), question.get("choices"))
