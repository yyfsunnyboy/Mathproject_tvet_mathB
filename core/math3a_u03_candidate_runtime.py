"""Verified Math3A Unit 03 staged delivery, with an isolated review mode."""
import json
from hashlib import sha256
from pathlib import Path
from tempfile import gettempdir

from flask import current_app, g, has_app_context

SKILLS = frozenset({
    "gh_SineAndCosineSumAndDifferenceFormulas",
    "gh_TangentSumAndDifferenceFormulas",
    "gh_DoubleAngleFormulas",
    "gh_HalfAngleFormulas",
})
SNAPSHOT = Path(__file__).resolve().parents[1] / "instance/u03_verified_source/verified-stage1.json"
SNAPSHOT_SHA256 = "d00d547c9391afacb27beb916332f4e59016137af0c083beaeaa6f087698a912"
DOMAIN = "general_high.math3a_angle_formulas"
CHECKER = "math3a_u03_verified_answer_checker"
RELEASE_PROFILE = SNAPSHOT.parents[2] / "configs/general_high_math3a_u03_release_profile.json"


def enabled():
    if not has_app_context() or not current_app.testing or not current_app.config.get("MATH3A_U03_ISOLATED_CANDIDATE"):
        return False
    from models import db

    url = db.engine.url
    if url.drivername != "sqlite" or not url.database:
        return False
    path = Path(url.database).resolve()
    expected = current_app.config.get("MATH3A_U03_ISOLATED_DB")
    return bool(expected and path == Path(expected).resolve()
                and path.name == "u03-candidate-runtime.sqlite"
                and path.is_relative_to(Path(gettempdir()).resolve()))


def _release_requested():
    return has_app_context() and (
        (not current_app.testing and not current_app.config.get("MATH3A_U03_ISOLATED_CANDIDATE"))
        or (current_app.config.get("MATH3A_U03_RELEASE_SMOKE") is True and enabled())
    )


def _released_catalog():
    from core.registry.domain_operation_registry import get_domain_spec
    from core.registry.taxonomy_registry import get_confirmed_skill_binding
    from models import TextbookExample
    if get_domain_spec(DOMAIN) is None or any(
            (get_confirmed_skill_binding(skill) or {}).get("fixed_domain_key") != DOMAIN for skill in SKILLS):
        return None
    from core.domain.promoted.math3a_u03_angle_formulas.domain import PINS, planned_type

    profile = json.loads(RELEASE_PROFILE.read_text(encoding="utf-8"))
    if (profile.get("status") != "released" or set(profile["skills"]) != SKILLS or len(profile["worksheet"]) != 18
            or (profile["curriculum"], profile["volume"], profile["unit"])
            != (PINS["curriculum"], PINS["volume"], PINS["chapter"])):
        return None
    planned = []
    for skill, stage_profile in profile["skills"].items():
        for stage in ("basic", "advanced"):
            for slot in stage_profile[stage].values():
                planned.extend((sid, skill, slot["operation"]) for sid in slot["examples"])
    for slot in profile["worksheet"]:
        if slot["records_skill_mastery"] is not False:
            return None
        planned.append((slot["example"], slot["skill"], slot["type"]))
    if (len(planned) != 43 or {str(sid) for sid, _, _ in planned} != set(PINS["sources"])
            or any(PINS["sources"][str(sid)]["skill"] != skill or planned_type(sid) != operation
                   for sid, skill, operation in planned)):
        return None

    rows = TextbookExample.query.filter_by(source_curriculum=PINS["curriculum"],
        source_volume=PINS["volume"], source_chapter=PINS["chapter"]).all()
    if len(rows) != 43 or {str(row.id) for row in rows} != set(PINS["sources"]):
        return None
    for row in rows:
        pin = PINS["sources"][str(row.id)]
        if (row.skill_id != pin["skill"] or row.source_description != pin["source_description"]
                or sha256(row.problem_text.encode("utf-8")).hexdigest() != pin["stem_sha256"]):
            return None
    profile["reviewed_math3a_u03_release"] = True
    return profile


def _isolated_catalog():
    if sha256(SNAPSHOT.read_bytes()).hexdigest() != SNAPSHOT_SHA256:
        return None
    from agent_domains_candidate import gh_math3a_u03_review_dispatch as dispatch
    from models import TextbookExample

    profile = dispatch.build_profile()
    snapshot = dispatch.formulas.ROWS
    if set(profile["skills"]) != SKILLS or len(profile["worksheet"]) != 18 or len(snapshot) != 43:
        return None
    rows = TextbookExample.query.filter_by(
        source_curriculum=profile["curriculum"], source_volume=profile["volume"], source_chapter=profile["unit"],
    ).all()
    if {row.id for row in rows} != set(snapshot):
        return None
    for row in rows:
        if any(getattr(row, key) != snapshot[row.id][key]
               for key in ("skill_id", "source_description", "problem_text")):
            return None
    return profile


def catalog():
    release = _release_requested()
    if not release and not enabled():
        return None
    if not hasattr(g, "math3a_u03_candidate"):
        g.math3a_u03_candidate = None
        try:
            profile = _released_catalog() if release else _isolated_catalog()
            if profile:
                # Reviewed release and isolated candidate share the same safe staged UI.
                profile["isolated_math3a_u03_candidate"] = True
                g.math3a_u03_candidate = profile
        except (OSError, ImportError, TypeError, LookupError, ValueError):
            current_app.logger.exception("Math3A U03 provenance check failed")
    return g.math3a_u03_candidate


def staged(skill):
    profile = catalog() if skill in SKILLS else None
    if not profile:
        return {}, {}
    routes, operations = {}, {}
    for stage in ("basic", "advanced"):
        for mastery, definition in profile["skills"][skill][stage].items():
            ids = definition["examples"]
            if ids:
                routes[mastery] = stage, tuple(f"src_{sid}" for sid in ids)
                operations[mastery] = definition["operation"]
    for slot in profile["worksheet"]:
        if slot["skill"] == skill:
            routes[slot["mastery_type"]] = "assessment", (f"src_{slot['example']}",)
            operations[slot["mastery_type"]] = slot["type"]
    return routes, operations


def generate(skill, component, seed, *, operation=None):
    profile = catalog() if skill in SKILLS else None
    if not profile or not isinstance(component, str) or not component.startswith("src_"):
        raise ValueError("Math3A U03 unavailable")
    sid = int(component.removeprefix("src_"))
    if component != f"src_{sid}":
        raise ValueError("Math3A U03 malformed component")
    if profile.get("reviewed_math3a_u03_release"):
        from core.domain.promoted.math3a_u03_angle_formulas.domain import PINS, planned_type
        from core.gencode.registered_operation_dispatch import dispatch_registered_operation

        planned = planned_type(sid)
        if PINS["sources"][str(sid)]["skill"] != skill or (operation is not None and planned != operation):
            raise ValueError("Math3A U03 released operation provenance mismatch")
        _, result = dispatch_registered_operation(
            DOMAIN, planned, seed=seed, constraints={"source_id": sid, "skill_id": skill})
        result.update(source_kind="gencode_promoted", runtime_enabled=True, publication_status="released")
    else:
        from agent_domains_candidate import gh_math3a_u03_review_dispatch as dispatch

        row = dispatch.formulas.ROWS[sid]
        if row["skill_id"] != skill or (operation is not None and dispatch.planned_type(sid) != operation):
            raise ValueError("Math3A U03 candidate ownership mismatch")
        result = dispatch.build(row, seed)
    if sid == 2101456:
        # This instance has a native select AND a written answer. Select
        # options cannot be MathJax-rendered; use the same symbolic labels
        # in plain text and keep the options inside the relevant subpart.
        part = result["answer_contract"]["parts"][0]
        displays = ("\u03b8/3", "\u03b8/2", "\u03b8", "2\u03b8", "3\u03b8")
        part["choices"] = [dict(choice, text=f"({choice['label']}) {text}")
                           for choice, text in zip(part["choices"], displays, strict=True)]
        part["input_type"] = "select"
        result.pop("choices", None)
    result["reuse_textbook_image"] = False
    return result


def is_question(question):
    return (question.get("skill_id") in SKILLS
            and str(question.get("problem_type_id", "")).startswith("m3a_u03_"))


def is_verified_question(question):
    profile = catalog() if is_question(question) else None
    if not profile:
        return False
    sid = question.get("textbook_example_id")
    if type(sid) is not int:
        return False
    if profile.get("reviewed_math3a_u03_release"):
        from core.domain.promoted.math3a_u03_angle_formulas.domain import PINS, planned_type

        row = PINS["sources"].get(str(sid))
        if (question.get("answer_contract") or {}).get("checker_key") != CHECKER:
            return False
    else:
        from agent_domains_candidate import gh_math3a_u03_review_dispatch as dispatch

        source = dispatch.formulas.ROWS.get(sid)
        row = {"skill": source["skill_id"]} if source else None
        planned_type = dispatch.planned_type
    return bool(row and row["skill"] == question["skill_id"]
                and question.get("component_id") == f"src_{sid}"
                and question["problem_type_id"] == planned_type(sid))


def grade(question, submitted):
    if not is_verified_question(question):
        return None
    from agent_domains_candidate.math3a_u03_angle_formulas.checkers import grade as check
    if not isinstance(submitted, (str, int, float, list, dict, tuple)) or len(str(submitted)) > 2048:
        return {"correct": False, "status": "incorrect"}
    payload = dict(question, answer=question.get("correct_answer", question.get("answer")))
    if catalog().get("reviewed_math3a_u03_release"):
        from core.domain.promoted.math3a_u03_angle_formulas import domain
        check = domain.checkers.grade
        try:
            okay = bool(domain.grade_verified(payload, submitted))
        except (OSError, KeyError, ValueError, TypeError):
            current_app.logger.exception("Math3A U03 released rubric provenance check failed")
            return None
    else:
        okay = bool(check(payload, submitted))
    details = []
    if isinstance(submitted, dict) and isinstance(payload["answer"], dict):
        for part in (question.get("answer_contract") or {}).get("parts") or ():
            key = part["key"]
            checker = part["checker"]
            if key not in payload["answer"]:
                continue
            one_part = {"answer": payload["answer"][key], "choices": part.get("choices", []),
                        "answer_contract": {"checker": checker,
                                            "answer_type": "single_choice" if checker == "choice_label_checker" else "short_answer"}}
            missing = key not in submitted or submitted[key] in (None, "")
            correct = not missing and bool(check(one_part, submitted[key]))
            details.append({"key": key, "label": part.get("label", key), "correct": correct,
                            "reason": "correct" if correct else "missing_part" if missing else "incorrect"})
    return {"correct": okay, "status": "correct" if okay else "incorrect", "per_part_results": details}
