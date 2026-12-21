"""Math4A unit 3 isolated candidate, or source-bound runtime after authorized release."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import gettempdir

from flask import current_app, g, has_app_context

ROOT = Path(__file__).resolve().parents[1]
COVERAGE_PATH = ROOT / "configs/general_high_math4a_u03_candidate_coverage.json"
COVERAGE = json.loads(COVERAGE_PATH.read_text(encoding="utf-8"))
RELEASE_PROFILE = ROOT / "configs/general_high_math4a_u03_release_profile.json"
SKILLS = frozenset(COVERAGE["skills"])
SNAPSHOT = ROOT / COVERAGE["stage1_snapshot"]["path"]
DOMAIN = "general_high.math4a_space_vector_operations"
SELF_STUDY_ID = 2101832
PROMOTED_CHECKER = "math4a_u03_verified_answer_checker"
SOURCE_CHECKER = "math4a_u03_source_contract"
GLOBAL_DEFAULT_SKILLS = frozenset({"gh_InnerProductOfSpaceVectors", "gh_CrossProductOfSpaceVectors"})
SHARED_SKILLS = frozenset({"gh_OrthogonalProjection", "gh_CauchySchwarzInequality"})
SHARED_DEFAULT_DOMAIN = "general_high.math3a_vector_operations"


def enabled():
    if not has_app_context() or not current_app.testing:
        return False
    if current_app.config.get("MATH4A_U03_ISOLATED_CANDIDATE") is not True:
        return False
    from models import db

    expected = current_app.config.get("MATH4A_U03_ISOLATED_DB")
    if not expected:
        return False
    url = db.engine.url
    if url.drivername != "sqlite" or not url.database:
        return False
    path = Path(url.database).resolve()
    return (
        path == Path(expected).resolve()
        and path.name == "u03-candidate-runtime.sqlite"
        and path.is_relative_to(Path(gettempdir()).resolve())
    )


def _released_package_matches(entry, operations):
    """Check that the promoted store entry and installed package bind all unit 3 operations."""
    import importlib

    from core.registry.domain_operation_registry import get_domain_spec, get_operation_spec

    spec = get_domain_spec(DOMAIN)
    if spec is None or set(spec.allowed_operations) != operations or set(entry.get("operations") or {}) != operations:
        return False
    package_import = str(entry.get("package_import") or "")
    if entry.get("package_name") != "math4a_u03_space_vector_operations" or not package_import:
        return False
    if spec.domain_module != f"{package_import}.domain" or entry.get("domain_module") != spec.domain_module:
        return False
    for operation in operations:
        registered = get_operation_spec(DOMAIN, operation)
        stored = entry["operations"][operation]
        if registered is None or registered.handler != "build_source":
            return False
        if registered.payload_adapter != f"{package_import}.domain.adapt_source":
            return False
        if list(stored.get("checker_keys") or []) != [PROMOTED_CHECKER]:
            return False
    if set((entry.get("skill_bindings") or {})) != GLOBAL_DEFAULT_SKILLS:
        return False
    try:
        directory = Path(importlib.import_module(package_import).__file__).resolve().parent
    except (ImportError, AttributeError, TypeError):
        return False
    recorded = entry.get("package_files") or {}
    actual = {
        path.relative_to(directory).as_posix(): sha256(path.read_bytes()).hexdigest()
        for path in directory.rglob("*")
        if path.is_file() and "__pycache__" not in path.parts
    }
    if not recorded or actual != recorded:
        return False
    installed_pins = directory / "verified_source_pins.json"
    return installed_pins.is_file() and installed_pins.read_bytes() == (
        ROOT / "core/domain/promoted/math4a_u03_space_vector_operations/verified_source_pins.json"
    ).read_bytes()


def _released_runtime():
    from core.registry.domain_operation_registry import get_domain_spec
    from core.registry.promoted_capability_store import load_store
    from core.registry.taxonomy_registry import get_confirmed_skill_binding

    if SKILLS != GLOBAL_DEFAULT_SKILLS | SHARED_SKILLS or get_domain_spec(DOMAIN) is None:
        return None
    if any((get_confirmed_skill_binding(skill) or {}).get("fixed_domain_key") != DOMAIN
           for skill in GLOBAL_DEFAULT_SKILLS):
        return None
    if any((get_confirmed_skill_binding(skill) or {}).get("fixed_domain_key") != SHARED_DEFAULT_DOMAIN
           for skill in SHARED_SKILLS):
        return None
    from core.domain.promoted.math4a_u03_space_vector_operations.domain import PINS, _load_figures, _resolve_source
    from models import SkillCurriculum, TextbookExample

    profile = json.loads(RELEASE_PROFILE.read_text(encoding="utf8"))
    if (profile.get("status") != "released" or set(profile["skills"]) != SKILLS or len(profile["worksheet"]) != 19
            or (profile["curriculum"], profile["volume"], profile["unit"]) != (
                PINS["curriculum"], PINS["volume"], PINS["chapter"])):
        return None

    entry = (load_store().get("domains") or {}).get(DOMAIN)
    operations = {pin["operation"] for pin in PINS["sources"].values()}
    if not isinstance(entry, dict) or len(operations) != 45 or not _released_package_matches(entry, operations):
        return None
    cards = SkillCurriculum.query.filter_by(
        curriculum=PINS["curriculum"], volume=PINS["volume"], chapter=PINS["chapter"], section=PINS["section"],
    ).all()
    if len(cards) != 4 or {card.skill_id for card in cards} != SKILLS:
        return None

    pins = PINS["sources"]
    if len(pins) != 45 or sum(len(pin["figure_sha256"]) for pin in pins.values()) != 13:
        return None
    planned = []
    for skill, stages in profile["skills"].items():
        for stage in ("basic", "advanced"):
            planned.extend((sid, skill, spec["operation"]) for spec in stages[stage].values() for sid in spec["examples"])
    for index, slot in enumerate(profile["worksheet"], start=27):
        if (slot["records_skill_mastery"] is not False or slot["source_order"] != index
                or pins[str(slot["example"])]["source_order"] != index):
            return None
        planned.append((slot["example"], slot["skill"], slot["type"]))
    study = profile.get("self_study") or []
    if [item.get("example") for item in study] != [SELF_STUDY_ID] or study[0].get("records_skill_mastery") is not False:
        return None
    planned.append((SELF_STUDY_ID, study[0]["skill"], study[0]["type"]))
    if (len(planned) != 45 or {str(sid) for sid, _, _ in planned} != set(pins)
            or any(pins[str(sid)]["skill"] != skill or pins[str(sid)]["operation"] != op for sid, skill, op in planned)
            or any(str(sid) == str(SELF_STUDY_ID) for sid, _, _ in planned[:-1])):
        return None
    rows = TextbookExample.query.filter_by(
        source_curriculum=PINS["curriculum"], source_volume=PINS["volume"], source_chapter=PINS["chapter"]
    ).all()
    if len(rows) != 45 or {str(row.id) for row in rows} != set(pins):
        return None
    for row in rows:
        _source, pin, _anchor, assets = _resolve_source(row.id)
        _load_figures(pin, assets)
    profile["isolated_math4a_u03_candidate"] = True
    profile["reviewed_math4a_u03_release"] = True
    return None, profile, {int(sid): pin["builder_key"] for sid, pin in pins.items()}


def _verified_runtime():
    if not has_app_context():
        return None
    isolated = enabled()
    release = (not current_app.testing and not current_app.config.get("MATH4A_U03_ISOLATED_CANDIDATE")) or (
        isolated and current_app.config.get("MATH4A_U03_RELEASE_SMOKE") is True)
    if not isolated and not release:
        return None
    if "math4a_u03_runtime" in g:
        return g.math4a_u03_runtime
    g.math4a_u03_runtime = None
    if release:
        try:
            g.math4a_u03_runtime = _released_runtime()
        except (OSError, ValueError, TypeError, LookupError, KeyError):
            current_app.logger.exception("Math4A unit 3 release provenance check failed")
        return g.math4a_u03_runtime
    from agent_domains_candidate.math4a_u03_space_vector_operations.binding import ReviewedBinding
    from core.question_image_assets import parse_notes_dict
    from models import TextbookExample

    try:
        path = current_app.config.get("MATH4A_U03_ISOLATED_SNAPSHOT") or SNAPSHOT
        digest = current_app.config.get("MATH4A_U03_ISOLATED_SNAPSHOT_SHA256") or COVERAGE["stage1_snapshot"]["sha256"]
        binding = ReviewedBinding(path, expected_sha256=digest)
        identity = binding.label_keys_by_id()
        rows = TextbookExample.query.filter_by(
            source_curriculum=COVERAGE["curriculum"],
            source_volume=COVERAGE["volume"],
            source_chapter=COVERAGE["chapter"],
        ).all()
        if len(rows) != 45 or {row.id for row in rows} != set(identity):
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
            "isolated_math4a_u03_candidate": True,
            "status": "isolated_not_released",
            "skills": COVERAGE["skills"],
            "worksheet": COVERAGE["worksheet"],
        }
        g.math4a_u03_runtime = (binding, profile, identity)
    except (OSError, ValueError, TypeError, LookupError, KeyError):
        current_app.logger.exception("Math4A unit 3 candidate provenance check failed")
    return g.math4a_u03_runtime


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


def _source_plan(profile, key, sid):
    if profile.get("reviewed_math4a_u03_release"):
        from core.domain.promoted.math4a_u03_space_vector_operations.domain import PINS

        pin = PINS["sources"].get(str(sid))
        if not pin:
            return None
        return {"skill_id": pin["skill"], "operation": pin["operation"]}
    return COVERAGE["sources"].get(key)


def _released_question(sid, skill, operation, seed):
    from core.gencode.registered_operation_dispatch import dispatch_registered_operation

    _, result = dispatch_registered_operation(
        DOMAIN, operation, seed=seed, constraints={"source_id": sid, "skill_id": skill}
    )
    result["publication_status"] = "released"
    result["runtime_enabled"] = True
    return result


def self_study_question(seed=0):
    """Practice 10 remains available as an ungraded proof reference, outside mastery denominators."""
    loaded = _verified_runtime()
    if not loaded:
        raise ValueError("Math4A unit 3 source-bound runtime unavailable")
    binding, profile, _by_id = loaded
    if profile.get("reviewed_math4a_u03_release"):
        from core.domain.promoted.math4a_u03_space_vector_operations.domain import PINS

        pin = PINS["sources"][str(SELF_STUDY_ID)]
        question = _released_question(SELF_STUDY_ID, pin["skill"], pin["operation"], seed)
    else:
        question = binding.build_local("pr10", seed)
    question["practice_stage"] = "self_study"
    question["records_skill_mastery"] = False
    return question


def generate(skill, component, seed, *, operation=None):
    loaded = _verified_runtime() if skill in SKILLS else None
    if not loaded or not isinstance(component, str) or not component.startswith("src_"):
        raise ValueError("Math4A unit 3 source-bound runtime unavailable")
    binding, profile, by_id = loaded
    from core.general_high_practice_policy import math4a_u03_request_scope

    if math4a_u03_request_scope() is False:
        raise ValueError("Math4A unit 3 request belongs to another curriculum unit")
    try:
        sid = int(component.removeprefix("src_"))
    except ValueError as exc:
        raise ValueError("Math4A unit 3 source outside pinned scope") from exc
    key = by_id.get(sid)
    if not key or component != f"src_{sid}":
        raise ValueError("Math4A unit 3 source outside pinned scope")
    pin = _source_plan(profile, key, sid)
    if not pin or skill != pin["skill_id"] or (operation is not None and operation != pin["operation"]):
        raise ValueError("Math4A unit 3 operation ownership mismatch")
    if profile.get("reviewed_math4a_u03_release"):
        question = _released_question(sid, skill, pin["operation"], 0 if seed is None else seed)
    else:
        question = binding.build_local(key, 0 if seed is None else seed)
    if key == "pr10":
        question["practice_stage"] = "self_study"
        question["records_skill_mastery"] = False
    return question


def is_question(question):
    return (
        isinstance(question, dict)
        and question.get("skill_id") in SKILLS
        and str(question.get("problem_type_id", "")).startswith("m4a_u03_")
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
    pin = _source_plan(loaded[1], key, sid)
    checker = (question.get("answer_contract") or {}).get("checker_key")
    expected_checker = PROMOTED_CHECKER if loaded[1].get("reviewed_math4a_u03_release") else SOURCE_CHECKER
    return bool(
        pin
        and question.get("component_id") == f"src_{sid}"
        and question.get("skill_id") == pin["skill_id"]
        and question.get("problem_type_id") == pin["operation"]
        and checker == expected_checker
    )


def grade(question, submitted):
    if not is_verified_question(question):
        return None
    loaded = _verified_runtime()
    if loaded[1].get("reviewed_math4a_u03_release"):
        from core.domain.promoted.math4a_u03_space_vector_operations.domain import grade_verified_details

        try:
            verdict, parts = grade_verified_details(question, submitted)
        except (OSError, TypeError, LookupError, ValueError):
            return None
    else:
        from agent_domains_candidate.math4a_u03_space_vector_operations.checkers import grade_details

        if question.get("graded") is False:
            verdict, parts = None, []
        else:
            verdict, parts = grade_details(question, submitted)
    if question.get("graded") is False or question.get("textbook_example_id") == SELF_STUDY_ID:
        return {
            "correct": None,
            "graded": False,
            "per_part_results": [],
            "result": "本題為證明題，保留原題與解答參考，請在手寫區作答，不自動評分。",
        }
    missing = any(part.get("reason") == "missing_part" for part in parts)
    if verdict:
        message = "答對了！"
    elif missing:
        message = "還有欄位沒有填寫，請補齊後再送出。"
    else:
        message = "還不對，可以再試一次。"
    return {"correct": verdict, "graded": True, "per_part_results": parts, "result": message}
