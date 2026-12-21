"""Isolated Math4A unit 1 candidate runtime. It is not a released profile."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import gettempdir

from flask import current_app, g, has_app_context

ROOT = Path(__file__).resolve().parents[1]
COVERAGE_PATH = ROOT / "configs/general_high_math4a_u01_candidate_coverage.json"
COVERAGE = json.loads(COVERAGE_PATH.read_text(encoding="utf-8"))
SKILLS = frozenset(COVERAGE["skills"])
SNAPSHOT = ROOT / COVERAGE["stage1_snapshot"]["path"]


def enabled():
    if not has_app_context() or not current_app.testing:
        return False
    if current_app.config.get("MATH4A_U01_ISOLATED_CANDIDATE") is not True:
        return False
    from models import db

    expected = current_app.config.get("MATH4A_U01_ISOLATED_DB")
    if not expected:
        return False
    url = db.engine.url
    if url.drivername != "sqlite" or not url.database:
        return False
    path = Path(url.database).resolve()
    return (
        path == Path(expected).resolve()
        and path.name == "u01-candidate-runtime.sqlite"
        and path.is_relative_to(Path(gettempdir()).resolve())
    )


def _verified_runtime():
    if not enabled():
        return None
    if "math4a_u01_runtime" in g:
        return g.math4a_u01_runtime
    g.math4a_u01_runtime = None
    from agent_domains_candidate.math4a_u01_space_concepts.binding import ReviewedBinding
    from core.question_image_assets import parse_notes_dict
    from models import TextbookExample

    try:
        path = current_app.config.get("MATH4A_U01_ISOLATED_SNAPSHOT") or SNAPSHOT
        digest = current_app.config.get("MATH4A_U01_ISOLATED_SNAPSHOT_SHA256") or COVERAGE["stage1_snapshot"]["sha256"]
        binding = ReviewedBinding(path, expected_sha256=digest)
        identity = binding.label_keys_by_id()
        rows = TextbookExample.query.filter_by(
            source_curriculum=COVERAGE["curriculum"],
            source_volume=COVERAGE["volume"],
            source_chapter=COVERAGE["chapter"],
        ).all()
        if len(rows) != 27 or {row.id for row in rows} != set(identity):
            return None
        for row in rows:
            key = identity[row.id]
            pin = COVERAGE["sources"][key]
            source = binding.row(key)
            anchor = parse_notes_dict(row.notes).get("question_anchor")
            if (
                row.skill_id != pin["skill_id"]
                or row.problem_text != source["problem_text"]
                or row.source_description != source["source_description"]
                or row.problem_type != source["problem_type"]
                or not isinstance(anchor, dict)
                or anchor.get("anchor_id") != pin["anchor_id"]
                or anchor.get("source_order") != pin["source_order"]
                or sha256(row.problem_text.encode("utf-8")).hexdigest() != pin["stem_sha256"]
            ):
                return None
        profile = {
            "curriculum": COVERAGE["curriculum"],
            "volume": COVERAGE["volume"],
            "unit": COVERAGE["chapter"],
            "isolated_math4a_u01_candidate": True,
            "status": "isolated_not_released",
            "skills": COVERAGE["skills"],
            "worksheet": COVERAGE["worksheet"],
        }
        g.math4a_u01_runtime = (binding, profile, identity)
    except (OSError, ValueError, TypeError, LookupError, KeyError):
        current_app.logger.exception("Math4A unit 1 candidate provenance check failed")
    return g.math4a_u01_runtime


def catalog():
    loaded = _verified_runtime()
    return loaded[1] if loaded else None


def staged(skill):
    profile = catalog() if skill in SKILLS else None
    routes, operations = {}, {}
    if profile:
        for stage in ("basic", "advanced"):
            for mastery, spec in profile["skills"][skill][stage].items():
                routes[mastery] = (stage, tuple(f"src_{sid}" for sid in spec["examples"]))
                operations[mastery] = spec["operation"]
        for slot in profile["worksheet"]:
            if slot["skill"] == skill:
                routes[slot["mastery_type"]] = ("assessment", (f"src_{slot['example']}",))
                operations[slot["mastery_type"]] = slot["type"]
    return routes, operations


def self_study_question(seed=0):
    """S7 remains available as an ungraded original, outside mastery denominators."""
    loaded = _verified_runtime()
    if not loaded:
        raise ValueError("Math4A unit 1 isolated candidate unavailable")
    return loaded[0].build_local("pr7", seed)


def generate(skill, component, seed, *, operation=None):
    loaded = _verified_runtime() if skill in SKILLS else None
    if not loaded or not isinstance(component, str) or not component.startswith("src_"):
        raise ValueError("Math4A unit 1 isolated candidate unavailable")
    binding, _profile, by_id = loaded
    try:
        sid = int(component.removeprefix("src_"))
    except ValueError as exc:
        raise ValueError("Math4A unit 1 source outside pinned scope") from exc
    key = by_id.get(sid)
    if not key or component != f"src_{sid}":
        raise ValueError("Math4A unit 1 source outside pinned scope")
    pin = COVERAGE["sources"][key]
    if skill != pin["skill_id"] or (operation is not None and operation != pin["operation"]):
        raise ValueError("Math4A unit 1 operation ownership mismatch")
    question = binding.build_local(key, 0 if seed is None else seed)
    if key == "pr7":
        question["practice_stage"] = "self_study"
        question["records_skill_mastery"] = False
    return question


def is_question(question):
    return (
        isinstance(question, dict)
        and question.get("skill_id") in SKILLS
        and str(question.get("problem_type_id", "")).startswith("m4a_u01_")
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
    pin = COVERAGE["sources"][key]
    return (
        question.get("component_id") == f"src_{sid}"
        and question.get("skill_id") == pin["skill_id"]
        and question.get("problem_type_id") == pin["operation"]
        and (question.get("answer_contract") or {}).get("checker_key") == "math4a_u01_source_contract"
    )


def grade(question, submitted):
    if not is_verified_question(question):
        return None
    from agent_domains_candidate.math4a_u01_space_concepts.checkers import grade_details

    if question.get("graded") is False:
        return {
            "correct": None,
            "graded": False,
            "per_part_results": [],
            "result": "本題為徒手作圖，保留自學，不自動評分。",
        }
    verdict, parts = grade_details(question, submitted)
    missing = any(part.get("reason") == "missing_part" for part in parts)
    if verdict:
        message = "答對了！"
    elif missing:
        message = "還有欄位沒有填寫，請補齊後再送出。"
    else:
        message = "還不對，可以再試一次。"
    return {"correct": verdict, "graded": True, "per_part_results": parts, "result": message}
