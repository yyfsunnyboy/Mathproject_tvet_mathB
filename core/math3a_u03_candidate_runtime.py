"""Isolated student-flow adapter for the unapproved Math3A Unit 03 candidate."""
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


def catalog():
    if not enabled():
        return None
    if not hasattr(g, "math3a_u03_candidate"):
        g.math3a_u03_candidate = None
        try:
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
            profile["isolated_math3a_u03_candidate"] = True
            g.math3a_u03_candidate = profile
        except (OSError, ImportError, TypeError, LookupError, ValueError):
            current_app.logger.exception("Math3A U03 isolated candidate provenance check failed")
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
    if skill not in SKILLS or not catalog() or not isinstance(component, str) or not component.startswith("src_"):
        raise ValueError("Math3A U03 candidate unavailable")
    from agent_domains_candidate import gh_math3a_u03_review_dispatch as dispatch

    sid = int(component.removeprefix("src_"))
    row = dispatch.formulas.ROWS[sid]
    if (component != f"src_{sid}" or row["skill_id"] != skill
            or (operation is not None and dispatch.planned_type(sid) != operation)):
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
    if not is_question(question) or not catalog():
        return False
    from agent_domains_candidate import gh_math3a_u03_review_dispatch as dispatch

    sid = question.get("textbook_example_id")
    row = dispatch.formulas.ROWS.get(sid) if type(sid) is int else None
    return bool(row and row["skill_id"] == question["skill_id"]
                and question.get("component_id") == f"src_{sid}"
                and question["problem_type_id"] == dispatch.planned_type(sid))


def grade(question, submitted):
    if not is_verified_question(question):
        return None
    from agent_domains_candidate.math3a_u03_angle_formulas.checkers import grade as check
    if not isinstance(submitted, (str, int, float, list, dict, tuple)) or len(str(submitted)) > 2048:
        return {"correct": False, "status": "incorrect"}
    payload = dict(question, answer=question.get("correct_answer", question.get("answer")))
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
