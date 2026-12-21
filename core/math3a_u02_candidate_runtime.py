"""Staged U02 routing, with a live-pinned reviewed release and an isolated fixture path."""
import json
import re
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


def _release_requested():
    return has_app_context() and (not current_app.testing or current_app.config.get("MATH3A_U02_RELEASE_SMOKE") is True)


def _released_profile():
    from core.registry.domain_operation_registry import get_domain_spec
    from core.registry.taxonomy_registry import get_confirmed_skill_binding
    from models import TextbookExample
    domain = "general_high.math3a_trig_graphs"
    if get_domain_spec(domain) is None or any(
            (get_confirmed_skill_binding(skill) or {}).get("fixed_domain_key") != domain for skill in SKILLS):
        return None
    from core.domain.promoted.math3a_u02_trig_graphs.domain import PINS
    profile_path = SNAPSHOT.parents[2] / "configs/general_high_math3a_u02_release_profile.json"
    profile = json.loads(profile_path.read_text(encoding="utf8"))
    if (profile["status"] != "released" or set(profile["skills"]) != SKILLS
            or len(profile["worksheet"]) != 17 or (profile["curriculum"], profile["volume"], profile["unit"])
            != (PINS["curriculum"], PINS["volume"], PINS["chapter"])):
        return None
    rows = TextbookExample.query.filter_by(source_curriculum=PINS["curriculum"],
        source_volume=PINS["volume"], source_chapter=PINS["chapter"]).all()
    if len(rows) != 40 or {str(row.id) for row in rows} != set(PINS["sources"]):
        return None
    for row in rows:
        pin = PINS["sources"][str(row.id)]
        if (row.skill_id != pin["skill"] or row.source_description != pin["source_label"]
                or sha256(row.problem_text.encode("utf-8")).hexdigest() != pin["stem_sha256"]):
            return None
    profile["reviewed_math3a_u02_release"] = True
    # The same staged frontend contract/layout applies to the reviewed release.
    profile["isolated_math3a_u02_candidate"] = True
    return profile


def catalog():
    if not _release_requested() and not enabled():
        return None
    if not hasattr(g, "math3a_u02_candidate"):
        try:
            g.math3a_u02_candidate = _released_profile() if _release_requested() else _verified_profile()
        except (OSError, ImportError, TypeError, LookupError, ValueError):
            current_app.logger.exception("Math3A U02 provenance check failed")
            g.math3a_u02_candidate = None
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
    source_id = int(component.removeprefix("src_"))
    if profile.get("reviewed_math3a_u02_release"):
        from core.domain.promoted.math3a_u02_trig_graphs.domain import PINS, planned_type
        from core.gencode.registered_operation_dispatch import dispatch_registered_operation
        planned = planned_type(source_id)
        if (component != f"src_{source_id}" or PINS["sources"][str(source_id)]["skill"] != skill
                or (operation is not None and planned != operation)):
            raise ValueError("Math3A U02 released operation provenance mismatch")
        _, q = dispatch_registered_operation(
            "general_high.math3a_trig_graphs", planned, seed=seed,
            constraints={"source_id": source_id, "skill_id": skill})
        q.update(source_kind="gencode_promoted", reuse_textbook_image=False)
        return q
    from agent_domains_candidate import gh_math3a_u02_review_dispatch as dispatch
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


def is_verified_released_question(question):
    """Check the authoritative stored operation, not client or OCR metadata."""
    if not is_question(question):
        return False
    profile = catalog()
    if not (profile and profile.get("reviewed_math3a_u02_release")):
        return False
    from core.domain.promoted.math3a_u02_trig_graphs.domain import PINS, planned_type

    sid = question.get("textbook_example_id")
    pin = PINS["sources"].get(str(sid))
    ac = question.get("answer_contract") or {}
    return bool(type(sid) is int and pin and pin["skill"] == question.get("skill_id")
                and question.get("component_id") == f"src_{sid}"
                and question.get("problem_type_id") == planned_type(sid)
                and ac.get("checker_key") == "math3a_u02_verified_answer_checker")


def grade(question, submitted):
    profile = catalog()
    if profile and question.get("textbook_example_id") in {2101388, 2101400, 2101411}:
        # The shared ranking checker strips empty terms. U02 requires a
        # complete chain, so malformed separators must not earn mastery.
        from core.checkers.math_input_normalization import latex_to_plain
        shape = re.fullmatch(r"[a-d]([<>])[a-d]\1[a-d]\1[a-d]",
                             re.sub(r"\s+", "", latex_to_plain(submitted))) if (
                                 isinstance(submitted, str) and len(submitted) <= 256) else None
        if shape is None:
            return {"correct": False, "status": "incorrect"}
    if profile and profile.get("reviewed_math3a_u02_release"):
        from core.domain.promoted.math3a_u02_trig_graphs.domain import grade_verified
        try:
            okay = grade_verified(question, submitted)
        except (OSError, KeyError, ValueError, TypeError):
            current_app.logger.exception("Math3A U02 released grading provenance check failed")
            return None
        return {"correct": okay, "status": "correct" if okay else "incorrect"}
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
