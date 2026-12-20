"""Unified Math3A U02 review input; no activation or publish."""
import json
from pathlib import Path

from agent_domains_candidate.math3a_u02_trig_graphs import source_contracts as graphs

ROOT = Path(__file__).resolve().parents[1]
PINS = json.loads((ROOT / "configs/general_high_math3a_u02_pilot_coverage.json").read_text(encoding="utf-8"))
DOMAIN = "general_high.math3a_trig_graphs"

LEARNING = {
    n: f"m3a_u02_{group}"
    for stages in PINS["learning"].values()
    for mapping in stages.values()
    for group, sources in mapping.items()
    for n in sources
}
ASSESSMENT = {
    w["source_id"]: f"m3a_u02_worksheet_{w['position']:02}_task" for w in PINS["worksheet"]
}
SOURCE_TYPES = LEARNING | ASSESSMENT
assert not set(LEARNING).intersection(ASSESSMENT)
assert set(SOURCE_TYPES) == {int(k) for k in PINS["sources"]}


def planned_type(source_id):
    return SOURCE_TYPES[source_id]


def _origin(source):
    sid = source.get("id")
    pin = PINS["sources"].get(str(sid))
    if (
        not pin or type(sid) is not int
        or pin["source_label"] != source.get("source_description")
        or pin["skill"] != source.get("skill_id")
        or pin["linked_example"] != source.get("linked_example")
        or source.get("problem_text") != graphs.ROWS[sid]["problem_text"]
    ):
        raise ValueError("Math3A U02 source scope, owner, link or exact stem changed")
    return sid, pin


def build(source, seed):
    sid, pin = _origin(source)
    q = graphs.build(graphs.ROWS[sid], seed)
    q.update(skill_id=pin["skill"], textbook_example_id=sid, component_id=f"src_{sid}",
             problem_type_id=planned_type(sid), correct_answer=q["answer"], graded=True)
    if not q.get("question_text") or not q["answer_contract"] or not q["explanation_steps"]:
        raise ValueError(f"Candidate payload incomplete:{sid}")
    return q


def build_profile():
    skills = {
        skill: {"domain": DOMAIN, "reviewed_math3a_u02": True, **{
            stage: {
                f"m3a_u02_{group}": {"operation": f"m3a_u02_{group}", "examples": list(sources)}
                for group, sources in groups.items()
            } for stage, groups in stages.items()
        }} for skill, stages in PINS["learning"].items()
    }
    workbook = [{
        "example": w["source_id"], "skill": PINS["sources"][str(w["source_id"])]["skill"],
        "type": planned_type(w["source_id"]), "mastery_type": w["mastery_id"],
    } for w in PINS["worksheet"]]
    return {"curriculum": "general", "volume": PINS["volume"], "unit": PINS["chapter"],
            "status": "planned_not_released", "skills": skills, "worksheet": workbook}
