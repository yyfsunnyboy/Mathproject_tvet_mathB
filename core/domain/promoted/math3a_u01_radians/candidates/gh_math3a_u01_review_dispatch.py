"""Unified Math3A U01 review input for the standard V3 compiler; no activation."""

from hashlib import sha256

from . import (
    gh_math3a_u01_arc_applications_v3 as arch,
    gh_math3a_u01_motion_v3 as motion,
    gh_math3a_u01_sector_figure_v3 as figure,
    gh_math3a_u01_sector_text_v3 as sector,
    gh_math3a_u01_tangent_circles_v3 as tangent,
    gh_math3a_u01_triangle_v3 as triangle,
)
from .math3a_u01_angles import source_contracts as angles

PINS = angles.PIN
DOMAIN = "general_high.math3a_radian_measure"

LEARNING = {
    n: f"m3a_u01_{group}"
    for stages in PINS["learning"].values()
    for mapping in stages.values()
    for group, sources in mapping.items()
    for n in sources
}
ASSESSMENT = {
    w["source_id"]: f"m3a_u01_worksheet_{w['position']:02}_task" for w in PINS["worksheet"]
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
        or any(PINS[key] != source.get("source_" + key) for key in ("curriculum", "volume", "chapter"))
        or sha256(str(source.get("problem_text", "")).encode()).hexdigest() != pin["stem_sha256"]
    ):
        raise ValueError("Math3A U01 source scope, owner or exact stem changed")
    return sid, pin


def _module(sid):
    if sid in angles.SOURCES:
        return angles
    if sid in sector.OPERATIONS:
        return sector
    for module in (arch,motion,figure,tangent,triangle):
        if sid in module.OPS:
            return module
    raise ValueError("No reviewed source candidate")


def build(source, seed):
    sid,pin = _origin(source)
    mod = _module(sid)
    if mod is angles:
        q = angles.build(source,seed)
    elif mod in (triangle,tangent):
        q = mod.generate_candidate(source,seed=seed)
    else:
        q = mod.generate_candidate(sid,seed=seed)
    ac = q["answer_contract"]
    q.setdefault("answer_type",ac["answer_type"])
    q["explanation_steps"] = q.get("explanation_steps") or q.get("reference_solution") or q.get("solution_steps") or []
    q.setdefault("reference_solution",q["explanation_steps"])
    q.update(skill_id=pin["skill"], textbook_example_id=sid, component_id=f"src_{sid}",
             problem_type_id=planned_type(sid), correct_answer=q["answer"], graded=True)
    if not q.get("question_text") or not q["answer_contract"] or not q["explanation_steps"]:
        raise ValueError(f"Candidate payload incomplete:{sid}")
    return q


def build_profile():
    """Make the normal general-high profile for preflight, without writing the active catalog."""
    skills = {
        skill: {"domain": DOMAIN, "reviewed_math3a_u01": True, **{
            stage: {
                f"m3a_u01_{group}": {"operation": f"m3a_u01_{group}", "examples": list(sources)}
                for group, sources in groups.items()
            } for stage, groups in stages.items()
        }} for skill, stages in PINS["learning"].items()
    }
    workbook = [{
        "example": w["source_id"], "skill": PINS["sources"][str(w["source_id"])]["skill"],
        "type": planned_type(w["source_id"]), "mastery_type": w["mastery_id"],
    } for w in PINS["worksheet"]]
    return {"curriculum": "general", "volume": PINS["volume"], "unit": PINS["chapter"],
            "status": "released", "skills": skills, "worksheet": workbook}
