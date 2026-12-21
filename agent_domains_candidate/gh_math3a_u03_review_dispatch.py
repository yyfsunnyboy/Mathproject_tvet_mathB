"""Unified Math3A U03 review input; no activation or publish."""
import json
from pathlib import Path

from agent_domains_candidate.math3a_u03_angle_formulas import source_contracts as formulas

ROOT = Path(__file__).resolve().parents[1]
PINS = json.loads((ROOT / "configs/general_high_math3a_u03_pilot_coverage.json").read_text(encoding="utf-8"))
DOMAIN = "general_high.math3a_angle_formulas"

LEARNING = {
    n: f"m3a_u03_{group}"
    for stages in PINS["learning"].values()
    for mapping in stages.values()
    for group, sources in mapping.items()
    for n in sources
}
ASSESSMENT = {
    w["source_id"]: f"m3a_u03_worksheet_{w['position']:02}_task" for w in PINS["worksheet"]
}
SOURCE_TYPES = LEARNING | ASSESSMENT
assert not set(LEARNING).intersection(ASSESSMENT)
assert set(SOURCE_TYPES) == {int(k) for k in PINS["sources"]}


def planned_type(source_id):
    return SOURCE_TYPES[source_id]


def _origin(source):
    sid = source.get("id")
    pin = PINS["sources"].get(str(sid))
    row = formulas.ROWS[sid] if type(sid) is int and sid in formulas.ROWS else None
    if (
        not pin or row is None
        or pin["source_label"] != source.get("source_label")
        or pin["skill"] != source.get("skill_id")
        or pin["linked_example"] != source.get("linked_example")
        or pin["source_order"] != source.get("source_order")
        or source.get("problem_text") != row["problem_text"]
        or source.get("source_description") != row["source_description"]
    ):
        raise ValueError("Math3A U03 source scope, owner, link or exact stem changed")
    return sid, pin


def build(source, seed):
    sid, pin = _origin(source)
    q = formulas.build(formulas.ROWS[sid], seed)
    q.update(skill_id=pin["skill"], textbook_example_id=sid, component_id=f"src_{sid}",
             problem_type_id=planned_type(sid), correct_answer=q["answer"], graded=True,
             runtime_enabled=False, publication_status="candidate_not_published")
    if not q.get("question_text") or not q["answer_contract"] or not q["explanation_steps"]:
        raise ValueError(f"Candidate payload incomplete:{sid}")
    return q


def build_profile():
    skills = {
        skill: {"domain": DOMAIN, "reviewed_math3a_u03": False, **{
            stage: {
                f"m3a_u03_{group}": {"operation": f"m3a_u03_{group}", "examples": list(sources)}
                for group, sources in groups.items()
            } for stage, groups in stages.items()
        }} for skill, stages in PINS["learning"].items()
    }
    workbook = [{
        "example": w["source_id"], "skill": PINS["sources"][str(w["source_id"])]["skill"],
        "type": planned_type(w["source_id"]), "mastery_type": w["mastery_id"],
        "records_skill_mastery": False,
    } for w in PINS["worksheet"]]
    return {"curriculum": "general", "volume": PINS["volume"], "unit": PINS["chapter"],
            "status": "planned_not_released", "skills": skills, "worksheet": workbook,
            "chapter_header": "第 X 題／共 18 題", "shows_total_score": False}
