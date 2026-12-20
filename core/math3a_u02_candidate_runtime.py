"""Math3A U02 candidate bridge. Available only in an explicit Flask test app.

This is not a Promotion, a generated Skill registration, or a public preview.
The verified local Stage 1 snapshot is deliberately not a deployment artifact.
"""
from hashlib import sha256
from pathlib import Path
from tempfile import gettempdir

from flask import current_app, g, has_app_context

SKILLS = frozenset({"gh_SineAndCosineFunctionGraphs", "gh_TangentFunctionGraph"})
SNAPSHOT = Path(__file__).resolve().parents[1] / "instance/u02_verified_source/verified-stage1.json"
SNAPSHOT_SHA256 = "a778471464f5d145a24cec07243524c3fad748928ad8812b0e2c86aef576114c"


def enabled():
    if not has_app_context() or not current_app.testing or not current_app.config.get("MATH3A_U02_ISOLATED_CANDIDATE"):
        return False
    # Production's SQLite runtime requires WAL, which excludes in-memory DBs.
    # Require a distinctly named, explicitly matched database under system TEMP.
    from models import db

    engine_url = db.engine.url
    if engine_url.drivername != "sqlite" or not engine_url.database:
        return False
    db_path = Path(engine_url.database).resolve()
    expected = current_app.config.get("MATH3A_U02_ISOLATED_DB")
    return bool(expected and db_path == Path(expected).resolve()
                and db_path.name == "u02-candidate-runtime.sqlite"
                and db_path.is_relative_to(Path(gettempdir()).resolve()))


def catalog():
    if not enabled():
        return None
    if not hasattr(g, "math3a_u02_candidate"):
        g.math3a_u02_candidate = _verified_profile()
    return g.math3a_u02_candidate


def _verified_profile():
    from models import TextbookExample
    try:
        if sha256(SNAPSHOT.read_bytes()).hexdigest() != SNAPSHOT_SHA256:
            return None
        from agent_domains_candidate import gh_math3a_u02_review_dispatch as dispatch
        profile = dispatch.build_profile()
        snapshot = dispatch.graphs.ROWS
        if set(profile["skills"]) != SKILLS or len(profile["worksheet"]) != 17 or len(snapshot) != 40:
            return None
        rows = TextbookExample.query.filter_by(
            source_curriculum=profile["curriculum"],
            source_volume=profile["volume"], source_chapter=profile["unit"],
        ).all()
        if {row.id for row in rows} != set(snapshot):
            return None
        for row in rows:
            original = snapshot[row.id]
            if any(getattr(row, key) != original[key] for key in ("skill_id", "source_description", "problem_text")):
                return None
        profile["isolated_math3a_u02_candidate"] = True
        return profile
    except (OSError, ImportError, TypeError, LookupError, ValueError):
        current_app.logger.exception("Math3A U02 isolated candidate provenance check failed")
        return None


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
    if profile is None or not isinstance(component, str) or not component.startswith("src_"):
        raise ValueError("Math3A U02 candidate unavailable")
    from agent_domains_candidate import gh_math3a_u02_review_dispatch as dispatch
    source_id = int(component.removeprefix("src_"))
    row = dispatch.graphs.ROWS[source_id]
    if component != f"src_{source_id}" or row["skill_id"] != skill:
        raise ValueError("Math3A U02 candidate ownership mismatch")
    if operation is not None and dispatch.planned_type(source_id) != operation:
        raise ValueError("Math3A U02 candidate task mismatch")
    q = dispatch.build(row, seed)
    if source_id in dispatch.graphs.DRAWING_ORIGINAL:
        # Source contains an ungraded drawing plus objectively gradable fields.
        # Keep the reviewed original; there is no generated drawing variant.
        q["question_text"] += "\n教材原題：作圖不自動評分，只評分週期、最大值、最小值。"
        q["fixed_textbook_practice"] = "graded"
    if q.get("graded") is False:
        q.update(graded=False, check_mode="ungraded_self_study", correct_answer="")
    q["source_kind"] = "gencode_candidate"
    q["reuse_textbook_image"] = False
    return q


def is_question(question):
    return (question.get("skill_id") in SKILLS
            and str(question.get("problem_type_id", "")).startswith("m3a_u02_"))


def grade(question, submitted):
    from agent_domains_candidate import gh_math3a_u02_review_dispatch as dispatch
    from agent_domains_candidate.math3a_u02_trig_graphs.checkers import grade as check

    source_id = question.get("textbook_example_id")
    if (not catalog() or source_id not in dispatch.graphs.ROWS
            or dispatch.graphs.ROWS[source_id]["skill_id"] != question.get("skill_id")
            or question.get("component_id") != f"src_{source_id}"
            or question.get("problem_type_id") != dispatch.planned_type(source_id)):
        return None
    if question.get("check_mode") == "ungraded_self_study":
        return {"graded": False, "correct": None, "status": "ungraded"}
    if not isinstance(submitted, (str, list, dict, tuple)) or len(str(submitted)) > 2048:
        return {"correct": False, "status": "incorrect"}
    okay = bool(check(dict(question, answer=question["correct_answer"]), submitted))
    return {"correct": okay, "status": "correct" if okay else "incorrect"}
