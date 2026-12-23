"""Isolated elective mathematics A upper unit 2 candidate.

The candidate is available only in testing mode, with its explicit flag and an
isolated database in the temporary directory. It does not approve or publish
the candidate.

Database rows are matched to reviewed sources by anchor_id. The isolated IDs
are recorded in the coverage file, and each generated question uses the ID of
the matched database row.
"""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import gettempdir

from flask import current_app, g, has_app_context

ROOT = Path(__file__).resolve().parents[1]
COVERAGE_PATH = ROOT / "configs/general_high_elective_a1_u02_candidate_coverage.json"
COVERAGE = json.loads(COVERAGE_PATH.read_text(encoding="utf-8"))
SKILLS = frozenset(COVERAGE["skills"])
SNAPSHOT = ROOT / COVERAGE["stage1_snapshot"]["path"]
SOURCE_CHECKER = "elective_a1_u02_source_contract"
DATABASE_NAME = "elective-a1-u02-candidate-runtime.sqlite"
DOMAIN = "general_high.elective_a1_function_limits"
PACKAGE_DIR = ROOT / "core/domain/promoted/elective_a1_u02_function_limits"

def enabled():
    if not has_app_context() or not current_app.testing:
        return False
    if current_app.config.get("ELECTIVE_A1_U02_ISOLATED_CANDIDATE") is not True:
        return False
    from models import db

    expected = current_app.config.get("ELECTIVE_A1_U02_ISOLATED_DB")
    if not expected:
        return False
    url = db.engine.url
    if url.drivername != "sqlite" or not url.database:
        return False
    path = Path(url.database).resolve()
    return (
        path == Path(expected).resolve()
        and path.name == DATABASE_NAME
        and path.is_relative_to(Path(gettempdir()).resolve())
    )


def released():
    """Production availability requires the human-approved promotion record.

    The promoted registry entry must name the approval and its package files
    must match the installed package byte for byte.
    """
    if not has_app_context() or current_app.testing:
        return False
    if current_app.config.get("ELECTIVE_A1_U02_ISOLATED_CANDIDATE") is True:
        return False
    try:
        from core.registry.promoted_capability_store import load_store

        entry = (load_store().get("domains") or {}).get(DOMAIN)
        if not isinstance(entry, dict) or entry.get("approved_by") != "admin":
            return False
        if entry.get("package_name") != PACKAGE_DIR.name:
            return False
        files = entry.get("package_files") or {}
        if not files:
            return False
        for name, digest in files.items():
            path = PACKAGE_DIR / name
            if not path.is_file() or sha256(path.read_bytes()).hexdigest() != digest:
                return False
        return True
    except (OSError, ValueError, TypeError):
        return False


def active():
    return enabled() or released()


def _verified_runtime():
    if not has_app_context() or not active():
        return None
    if "elective_a1_u02_runtime" in g:
        return g.elective_a1_u02_runtime
    g.elective_a1_u02_runtime = None
    from agent_domains_candidate.elective_a1_u02_function_limits.binding import ReviewedBinding
    from core.question_image_assets import parse_notes_dict
    from models import TextbookExample

    try:
        path = current_app.config.get("ELECTIVE_A1_U02_ISOLATED_SNAPSHOT") or SNAPSHOT
        digest = current_app.config.get("ELECTIVE_A1_U02_ISOLATED_SNAPSHOT_SHA256") or COVERAGE["stage1_snapshot"]["sha256"]
        binding = ReviewedBinding(path, expected_sha256=digest)
        by_anchor = binding.keys_by_anchor()
        rows = TextbookExample.query.filter_by(
            source_curriculum=COVERAGE["curriculum"],
            source_volume=COVERAGE["volume"],
            source_chapter=COVERAGE["chapter"],
        ).all()
        if len(rows) != 55:
            return None
        identity = {}
        seen = set()
        for row in rows:
            anchor = parse_notes_dict(row.notes).get("question_anchor")
            if not isinstance(anchor, dict):
                return None
            key = by_anchor.get(anchor.get("anchor_id"))
            if not key or key in seen:
                return None
            seen.add(key)
            pin = COVERAGE["sources"][key]
            source = binding.row(key)
            if (
                row.skill_id != pin["skill_id"]
                or row.problem_text != source["problem_text"]
                or row.source_description != source["source_description"]
                or row.problem_type != source["problem_type"]
                or anchor.get("source_order") != pin["source_order"]
                or anchor.get("publisher") != "longteng"
                or sha256(row.problem_text.encode("utf-8")).hexdigest() != pin["stem_sha256"]
            ):
                return None
            identity[row.id] = key
        profile = {
            "curriculum": COVERAGE["curriculum"],
            "volume": COVERAGE["volume"],
            "unit": COVERAGE["chapter"],
            "isolated_elective_a1_u02_candidate": True,
            "status": "released" if released() else "isolated_not_released",
            "skills": _skills_for_ids(identity),
            "worksheet": _worksheet_for_ids(identity),
        }
        g.elective_a1_u02_runtime = (binding, profile, identity)
    except (OSError, ValueError, TypeError, LookupError, KeyError):
        current_app.logger.exception("Elective A upper unit 2 candidate provenance check failed")
    return g.elective_a1_u02_runtime


def _skills_for_ids(identity):
    isolated_to_current = {COVERAGE["sources"][key]["id"]: sid for sid, key in identity.items()}
    skills = json.loads(json.dumps(COVERAGE["skills"]))
    for skill in skills.values():
        for stage in skill.values():
            for spec in stage.values():
                spec["examples"] = [isolated_to_current[sid] for sid in spec["examples"]]
    # Self-study-only groups must not be presented as required practice.
    skills["gh_ContinuousFunctions"]["advanced"].pop("elective_a1_u02_intermediate_value_proof", None)
    return skills


def _worksheet_for_ids(identity):
    isolated_to_current = {COVERAGE["sources"][key]["id"]: sid for sid, key in identity.items()}
    worksheet = json.loads(json.dumps(COVERAGE["worksheet"]))
    for slot in worksheet:
        slot["example"] = isolated_to_current[slot["example"]]
    return worksheet


def catalog():
    loaded = _verified_runtime()
    return loaded[1] if loaded else None


def self_study_sources(skill):
    loaded = _verified_runtime()
    if not loaded:
        return []
    return [(sid, key) for sid, key in loaded[2].items()
            if COVERAGE["sources"][key]["skill_id"] == skill
            and COVERAGE["sources"][key]["ungraded_self_study"]]


def staged(skill):
    profile = catalog() if skill in SKILLS else None
    routes, operations = {}, {}
    if profile:
        for stage in ("basic", "advanced"):
            for mastery, spec in profile["skills"][skill][stage].items():
                routes[mastery] = (stage, tuple(f"src_{sid}" for sid in spec["examples"]))
                operations[mastery] = spec["operation"]
        for slot in profile["worksheet"]:
            if slot["skill"] == skill and not slot.get("ungraded_self_study"):
                routes[slot["mastery_type"]] = ("assessment", (f"src_{slot['example']}",))
                operations[slot["mastery_type"]] = slot["type"]
    return routes, operations


def generate(skill, component, seed, *, operation=None):
    loaded = _verified_runtime() if skill in SKILLS else None
    if not loaded or not isinstance(component, str) or not component.startswith("src_"):
        raise ValueError("Elective A upper unit 2 source-bound runtime unavailable")
    binding, _profile, by_id = loaded
    from core.general_high_practice_policy import elective_a1_u02_request_scope

    if elective_a1_u02_request_scope() is False:
        raise ValueError("Elective A upper unit 2 request belongs to another curriculum unit")
    try:
        sid = int(component.removeprefix("src_"))
    except ValueError as exc:
        raise ValueError("Elective A upper unit 2 source outside pinned scope") from exc
    key = by_id.get(sid)
    if not key or component != f"src_{sid}":
        raise ValueError("Elective A upper unit 2 source outside pinned scope")
    pin = COVERAGE["sources"].get(key)
    if not pin or skill != pin["skill_id"]:
        raise ValueError("Elective A upper unit 2 operation ownership mismatch")
    allowed = {pin["operation"]}
    if pin["stage"] == "assessment":
        allowed.add(f"elective_a1_u02_assessment_{key}")
    if operation is not None and operation not in allowed:
        raise ValueError("Elective A upper unit 2 operation ownership mismatch")
    chosen = operation if operation in allowed else None
    if pin["stage"] == "assessment" and chosen is None:
        chosen = f"elective_a1_u02_assessment_{key}"
    return binding.build_local(key, 0 if seed is None else seed, operation=chosen, runtime_id=sid)


def is_question(question):
    return (
        isinstance(question, dict)
        and question.get("skill_id") in SKILLS
        and str(question.get("problem_type_id", "")).startswith("elective_a1_u02_")
    )


def is_verified_question(question):
    if not is_question(question):
        return False
    loaded = _verified_runtime()
    sid = question.get("textbook_example_id")
    if not loaded or type(sid) is not int:
        return False
    key = loaded[2].get(sid)
    if not key:
        return False
    pin = COVERAGE["sources"].get(key)
    if question.get("source_kind") == "gencode_promoted":
        from core.elective_promoted_grading import verified_domain
        return verified_domain(question, package_name=PACKAGE_DIR.name,
                               source_checker=SOURCE_CHECKER, source_key=key,
                               released=released()) is not None
    checker = (question.get("answer_contract") or {}).get("checker_key")
    allowed = {pin["operation"], f"elective_a1_u02_assessment_{key}"} if pin["stage"] == "assessment" else {pin["operation"]}
    return bool(
        pin
        and question.get("component_id") == f"src_{sid}"
        and question.get("skill_id") == pin["skill_id"]
        and question.get("problem_type_id") in allowed
        and question.get("source_anchor_id") == pin["anchor_id"]
        and checker == SOURCE_CHECKER
        and question.get("source_kind") == "gencode_isolated_candidate"
    )


def grade(question, submitted):
    if not is_verified_question(question):
        return None
    from agent_domains_candidate.elective_a1_u02_function_limits.checkers import grade_details

    if question.get("graded") is False or question.get("check_mode") == "ungraded_self_study":
        return {
            "correct": None,
            "graded": False,
            "per_part_results": [],
            "result": "本題不自動評分，請查看參考解法自行比對，再按「下一題」繼續。",
        }
    if question.get("source_kind") == "gencode_promoted":
        from core.elective_promoted_grading import verified_domain
        loaded = _verified_runtime()
        domain = verified_domain(question, package_name=PACKAGE_DIR.name,
                                 source_checker=SOURCE_CHECKER,
                                 source_key=loaded[2].get(question["textbook_example_id"]),
                                 released=released())
        if domain is None:
            return None
        try:
            verdict, parts = domain.grade_verified_details(question, submitted)
        except (KeyError, OSError, ValueError, TypeError):
            return None
    else:
        verdict, parts = grade_details(question, submitted)
    missing = any(part.get("reason") == "missing_part" for part in parts)
    if verdict:
        message = "答對了！"
    elif missing:
        message = "還有欄位沒有填寫，請補齊後再送出。"
    else:
        message = "還不對，可以再試一次。"
    return {"correct": verdict, "graded": True, "per_part_results": parts, "result": message}
