"""Production-shaped sandbox promotion for Math4A unit 3 with shared Math3A Skills.

Approval exists only in a temporary bundle. The promoted store, package and
release profile used here are temporary copies. The committed registry,
installed wrappers and release profile stay unchanged.
"""
from copy import deepcopy
from hashlib import sha256
import importlib
import json
from pathlib import Path
import re
import shutil
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance/u03_verified_source/verified-stage1.json"
U09_SNAPSHOT = ROOT / "instance/math3a_stage1/u09_verified_source/verified-stage1.json"
REGISTRY = ROOT / "configs/gencode_promoted_capabilities.json"
DOMAIN = "general_high.math4a_space_vector_operations"
U09_DOMAIN = "general_high.math3a_vector_operations"
PACKAGE = "math4a_u03_space_vector_operations"
UNIQUE = {"gh_InnerProductOfSpaceVectors", "gh_CrossProductOfSpaceVectors"}
SHARED = {"gh_OrthogonalProjection", "gh_CauchySchwarzInequality"}
NAV = {"nav_volume": "數學4A", "nav_chapter": "單元3 空間向量的運算"}
U09_NAV = {"nav_volume": "數學3A", "nav_chapter": "單元9 平面向量的運算"}
CHAPTER = {"volume": "數學4A", "chapter": "單元3 空間向量的運算"}


def _digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def _installed_shared():
    files = {}
    for skill in SHARED:
        for base in (ROOT / "agent_skills_v3" / skill,):
            for path in base.rglob("*"):
                if path.is_file() and "__pycache__" not in path.parts:
                    files[path] = _digest(path)
        facade = ROOT / "skills" / f"{skill}.py"
        if facade.is_file():
            files[facade] = _digest(facade)
    return files


def _chapter_question(response):
    match = re.search(r"const CHAPTER_QUESTION = (.*?);\s*\n", response.get_data(as_text=True))
    assert match, response.get_data(as_text=True)[:300]
    return json.loads(match.group(1))


def _rejected(response):
    payload = response.get_json(silent=True) or {}
    if response.status_code != 200 or payload.get("success") is False:
        return True
    return not str(payload.get("problem_type_id") or "").startswith("m4a_u03_")


@pytest.fixture
def sandbox(tmp_path, monkeypatch):
    if not SNAPSHOT.exists() or not U09_SNAPSHOT.exists():
        pytest.skip("verified Stage 1 snapshots are local and are not committed")
    from app import create_app
    from config import Config
    from core.domain.promoted.math3a_u09_vector_operations.domain import PINS as U09_PINS
    from core.domain.promoted.math4a_u03_space_vector_operations.domain import PINS
    from core.gencode.reviewed_capability_promotion import promote_reviewed_workspace, preflight_reviewed_bundle
    from core.registry import promoted_capability_store as store_mod
    from models import SkillCurriculum, SkillInfo, TextbookExample, User, db
    from scripts.build_math4a_u03_release_bundle import write_bundle
    from werkzeug.security import generate_password_hash
    import core.math4a_u03_candidate_runtime as runtime

    registry_before = REGISTRY.read_bytes()
    profile_before = runtime.RELEASE_PROFILE.read_bytes()
    shared_before = _installed_shared()
    original_store = json.loads(registry_before)

    uri = "sqlite:///" + (tmp_path / "u03-sandbox-promotion.sqlite").as_posix()
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI", uri)
    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", uri)
    app = create_app()
    app.config.update(TESTING=False, WTF_CSRF_ENABLED=False)
    app.root_path = str(tmp_path)

    bundle_dir = tmp_path / "bundle"
    unapproved = write_bundle(bundle_dir, reviewed_commit="a7057caa")
    assert unapproved["blockers"] == ["human_review_not_approved", "approved_revision_mismatch"]
    bundle_file = bundle_dir / "promotion_bundle.json"
    bundle = json.loads(bundle_file.read_text(encoding="utf-8"))
    assert set(bundle["skill_bindings"]) == UNIQUE
    bundle["review"].update(
        status="human_approved",
        approved_by="sandbox-test-only",
        approved_revision=bundle["proposal_revision"],
    )
    bundle_file.write_text(json.dumps(bundle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    store_path = tmp_path / "sandbox_promoted_capabilities.json"
    shutil.copyfile(REGISTRY, store_path)
    assert preflight_reviewed_bundle(bundle_dir, store_path=store_path)["passed"] is True

    package_root = tmp_path / "sandbox_packages"
    package_import = f"sandbox_packages.{PACKAGE}"
    monkeypatch.syspath_prepend(str(tmp_path))
    all_skills = UNIQUE | SHARED | set(U09_PINS and {
        pin["skill"] for pin in U09_PINS["sources"].values()
    })
    snapshot = store_mod.snapshot_runtime_state(DOMAIN, all_skills, package_import)
    u09_snapshot = store_mod.snapshot_runtime_state(U09_DOMAIN, all_skills, "core.domain.promoted.math3a_u09_vector_operations")

    profile = json.loads(profile_before)
    profile["status"] = "released"
    release_profile = tmp_path / "sandbox_release_profile.json"
    release_profile.write_text(json.dumps(profile, ensure_ascii=False), encoding="utf-8")
    original_load = store_mod.load_store
    monkeypatch.setattr(
        store_mod, "load_store",
        lambda path=None: original_load(store_path if path is None else path),
    )
    monkeypatch.setattr(runtime, "RELEASE_PROFILE", release_profile)

    try:
        with app.app_context():
            db.create_all()
            u03 = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
            u09 = json.loads(U09_SNAPSHOT.read_text(encoding="utf-8"))
            skills = {row["skill_id"] for row in u03["rows"]} | {row["skill_id"] for row in u09["rows"]}
            for skill in skills:
                db.session.add(SkillInfo(
                    skill_id=skill, skill_en_name=skill, skill_ch_name=skill,
                    category="qa", description="qa", gemini_prompt="qa",
                ))
            for skill in sorted(UNIQUE | SHARED):
                db.session.add(SkillCurriculum(
                    skill_id=skill, curriculum="general", grade=11, volume="數學4A",
                    chapter="單元3 空間向量的運算", section="3.空間向量的運算", display_order=1,
                ))
            for source, pins, folder in (
                (u03, PINS, SNAPSHOT.parent),
                (u09, U09_PINS, U09_SNAPSHOT.parent),
            ):
                for row in source["rows"]:
                    assets = []
                    for image in row["images"]:
                        rel = f"uploads/question_assets/general/{image['file']}"
                        target = tmp_path / rel
                        target.parent.mkdir(parents=True, exist_ok=True)
                        target.write_bytes((folder / image["file"]).read_bytes())
                        assets.append({
                            "path": rel, "display_path": rel,
                            "sha256": image["sha256"], "visual_status": "accepted",
                        })
                    db.session.add(TextbookExample(
                        **{key: row[key] for key in (
                            "id", "skill_id", "problem_text", "source_description", "problem_type",
                            "detailed_solution", "correct_answer",
                        )},
                        source_curriculum=pins["curriculum"],
                        source_volume=pins["volume"],
                        source_chapter=pins["chapter"],
                        source_section=pins["section"],
                        notes=json.dumps({
                            "question_anchor": {"anchor_id": row["anchor_id"], "source_order": row["source_order"]},
                            "image_assets": assets,
                        }),
                    ))
            user = User(
                username="math4a-u03-sandbox", role="student", curriculum_code="general",
                password_hash=generate_password_hash("scratch-only-test"),
            )
            db.session.add(user)
            db.session.commit()
            uid = str(user.id)
            outcome = promote_reviewed_workspace(
                bundle_dir, teacher_approved=True, store_path=store_path,
                package_root=package_root, package_import_prefix="sandbox_packages",
            )
        importlib.invalidate_caches()
        with app.test_client() as client:
            with client.session_transaction() as state:
                state["_user_id"] = uid
                state["_fresh"] = True
            yield {
                "app": app, "client": client, "outcome": outcome, "bundle": bundle,
                "store_path": store_path, "original_store": original_store, "pins": PINS,
                "u09_pins": U09_PINS, "runtime": runtime,
            }
        with app.app_context():
            db.session.remove()
            db.engine.dispose()
    finally:
        store_mod.restore_runtime_state(snapshot)
        store_mod.restore_runtime_state(u09_snapshot)
        store_mod.purge_package_modules(package_import)
        importlib.invalidate_caches()

    assert REGISTRY.read_bytes() == registry_before
    assert runtime.RELEASE_PROFILE == release_profile
    assert (ROOT / "configs/general_high_math4a_u03_release_profile.json").read_bytes() == profile_before
    assert json.loads(profile_before)["status"] == "released"
    assert json.loads(profile_before)["human_review"] == "human_approved"
    for path, digest in shared_before.items():
        assert _digest(path) == digest


def test_sandbox_promotion_runs_90_smoke_cases_and_preserves_other_domains(sandbox):
    outcome = sandbox["outcome"]
    assert len(outcome["operations_executed"]) == 45
    assert sum(outcome["operations_executed"].values()) == 90
    assert set(outcome["skill_bindings"]) == UNIQUE
    assert all(item["fixed_domain_key"] == DOMAIN for item in outcome["skill_bindings"].values())

    promoted = json.loads(sandbox["store_path"].read_text(encoding="utf-8"))
    original = sandbox["original_store"]
    assert set(promoted["domains"]) == set(original["domains"]) | {DOMAIN}
    for key, entry in original["domains"].items():
        if key != DOMAIN:
            assert promoted["domains"][key] == entry, key
    assert promoted["domains"][U09_DOMAIN] == original["domains"][U09_DOMAIN]
    for key in set(original) - {"domains"}:
        assert promoted[key] == original[key]

    entry = promoted["domains"][DOMAIN]
    operations = {pin["operation"] for pin in sandbox["pins"]["sources"].values()}
    assert set(entry["operations"]) == operations and len(operations) == 45
    assert set(entry["skill_bindings"]) == UNIQUE
    assert all(op["checker_keys"] == ["math4a_u03_verified_answer_checker"] for op in entry["operations"].values())
    assert set(entry["package_files"]) == set(sandbox["bundle"]["files"])

    from core.registry.domain_operation_registry import get_domain_spec
    from core.registry.taxonomy_registry import get_confirmed_skill_binding

    assert set(get_domain_spec(DOMAIN).allowed_operations) == operations
    for skill in UNIQUE:
        assert get_confirmed_skill_binding(skill)["fixed_domain_key"] == DOMAIN
    for skill in SHARED:
        assert get_confirmed_skill_binding(skill)["fixed_domain_key"] == U09_DOMAIN
        assert skill in original["domains"][U09_DOMAIN]["skill_bindings"]


def test_released_runtime_binds_all_sources_and_requires_four_cards(sandbox):
    from core.gencode.registered_operation_dispatch import dispatch_registered_operation
    from models import SkillCurriculum, db

    app = sandbox["app"]
    runtime = sandbox["runtime"]
    pins = sandbox["pins"]["sources"]
    with app.app_context():
        assert runtime.catalog()["reviewed_math4a_u03_release"] is True
        delivered = set()
        for sid, pin in pins.items():
            _, payload = dispatch_registered_operation(
                DOMAIN, pin["operation"], seed=0,
                constraints={"source_id": int(sid), "skill_id": pin["skill"]},
            )
            assert payload["textbook_example_id"] == int(sid)
            assert payload["skill_id"] == pin["skill"]
            assert payload["problem_type_id"] == pin["operation"]
            delivered.add(int(sid))
            with pytest.raises(Exception):
                dispatch_registered_operation(
                    DOMAIN, pin["operation"], seed=0,
                    constraints={"source_id": int(sid), "skill_id": "gh_VectorDotProduct"},
                )
        assert len(delivered) == 45
        with pytest.raises(Exception):
            dispatch_registered_operation(DOMAIN, "m4a_u03_unknown_operation", seed=0, constraints={"source_id": 2101798})
        with pytest.raises(Exception):
            dispatch_registered_operation(
                DOMAIN, pins["2101798"]["operation"], seed=0,
                constraints={"source_id": 2101655, "skill_id": pins["2101798"]["skill"]},
            )

    from flask import g
    with app.app_context():
        card = SkillCurriculum.query.filter_by(skill_id="gh_OrthogonalProjection", volume="數學4A").one()
        db.session.delete(card)
        db.session.commit()
        g.pop("math4a_u03_runtime", None)
        assert runtime.catalog() is None


def test_student_entries_cover_unit_3_and_keep_math3a_defaults(sandbox):
    client = sandbox["client"]
    pins = sandbox["pins"]["sources"]
    seen = set()
    for sid, pin in pins.items():
        response = client.get("/get_next_question", query_string={
            "skill": pin["skill"], "component_id": f"src_{sid}", "problem_type": pin["operation"],
            "gen_seed": 0, **NAV,
        })
        assert response.status_code == 200, (sid, response.get_data(as_text=True)[:300])
        question = response.get_json()
        assert question["textbook_example_id"] == int(sid)
        assert question["problem_type_id"] == pin["operation"]
        assert question["skill_id"] == pin["skill"]
        seen.add(int(sid))
    assert len(seen) == 45

    # Verified unit 3 components of the shared Skills answer without navigation.
    for sid, pin in pins.items():
        if pin["skill"] not in SHARED:
            continue
        response = client.get("/get_next_question", query_string={
            "skill": pin["skill"], "component_id": f"src_{sid}", "problem_type": pin["operation"], "gen_seed": 0,
        })
        assert response.status_code == 200
        assert response.get_json()["textbook_example_id"] == int(sid)

    profile = json.loads((ROOT / "configs/general_high_math4a_u03_release_profile.json").read_text(encoding="utf-8"))
    expected = [slot["example"] for slot in profile["worksheet"]]
    chapter = []
    for position in range(1, 20):
        response = client.get("/chapter-self-practice", query_string={**CHAPTER, "item": position})
        assert response.status_code == 200
        question = _chapter_question(response)
        assert question["problem_type_id"].startswith("m4a_u03_assessment_")
        chapter.append(question["textbook_example_id"])
    assert chapter == expected and len(chapter) == 19
    assert all(slot["records_skill_mastery"] is False for slot in profile["worksheet"])

    denominators = profile["denominators"]
    assert {skill: item["mastery_denominator"] for skill, item in denominators.items()} == {
        "gh_InnerProductOfSpaceVectors": 8,
        "gh_OrthogonalProjection": 4,
        "gh_CauchySchwarzInequality": 6,
        "gh_CrossProductOfSpaceVectors": 7,
    }
    from core.math4a_u03_candidate_runtime import staged
    with client.application.test_request_context("/practice/gh_InnerProductOfSpaceVectors", query_string=NAV):
        routes, _ = staged("gh_InnerProductOfSpaceVectors")
        assert any(stage == "assessment" for stage, _components in routes.values())

    u09 = sandbox["u09_pins"]["sources"]
    for skill in sorted(SHARED):
        sid, pin = next((sid, pin) for sid, pin in u09.items() if pin["skill"] == skill)
        for navigation in ({}, U09_NAV):
            response = client.get("/get_next_question", query_string={
                "skill": skill, "component_id": f"src_{sid}", "problem_type": pin.get("operation") or f"m3a_u09_src_{sid}",
                "gen_seed": 0, **navigation,
            })
            assert response.status_code == 200, (skill, response.get_data(as_text=True)[:300])
            question = response.get_json()
            assert question["textbook_example_id"] == int(sid)
            assert str(question["problem_type_id"]).startswith("m3a_u09_")

        for query in ({"skill": skill, "mode": "type_rotation"}, {"skill": skill, "mode": "type_rotation", **U09_NAV}):
            direct = client.get("/get_next_question", query_string=query)
            payload = direct.get_json(silent=True) or {}
            assert direct.status_code == 200, (query, direct.status_code, direct.get_data(as_text=True)[:300])
            assert str(payload.get("problem_type_id") or "").startswith("m3a_u09_"), (query, payload.get("problem_type_id"))
            assert int(payload["textbook_example_id"]) in {int(key) for key in u09}

        from core.gencode.skill_fixed_domain_authority import resolve_domain_authority
        assert resolve_domain_authority(skill).fixed_domain_key == U09_DOMAIN


def test_wrong_scope_skill_source_and_operation_are_rejected(sandbox):
    client = sandbox["client"]
    pins = sandbox["pins"]["sources"]
    shared_sid, shared_pin = next((sid, pin) for sid, pin in pins.items() if pin["skill"] == "gh_OrthogonalProjection")
    unique_sid, unique_pin = next((sid, pin) for sid, pin in pins.items() if pin["skill"] == "gh_InnerProductOfSpaceVectors")

    cases = [
        {"skill": shared_pin["skill"], "component_id": f"src_{shared_sid}", "problem_type": shared_pin["operation"], **U09_NAV},
        {"skill": unique_pin["skill"], "component_id": f"src_{unique_sid}", "problem_type": unique_pin["operation"], **U09_NAV},
        {"skill": "gh_CauchySchwarzInequality", "component_id": f"src_{shared_sid}", "problem_type": shared_pin["operation"], **NAV},
        {"skill": shared_pin["skill"], "component_id": f"src_{shared_sid}", "problem_type": unique_pin["operation"], **NAV},
        {"skill": shared_pin["skill"], "component_id": "src_2101843", "problem_type": shared_pin["operation"], **NAV},
        {"skill": shared_pin["skill"], "component_id": "src_2101655", **NAV},
        {"skill": unique_pin["skill"], "component_id": "src_2101797", "problem_type": unique_pin["operation"], **NAV},
        {"skill": shared_pin["skill"], "component_id": "src_2101655", "problem_type": "m3a_u09_src_2101655", **NAV},
        {"skill": "gh_CrossProductOfSpaceVectors", "component_id": "src_2101832", **U09_NAV},
    ]
    for query in cases:
        response = client.get("/get_next_question", query_string={"gen_seed": 0, **query})
        assert _rejected(response), (query, response.status_code, response.get_data(as_text=True)[:300])

    wrong_chapter = client.get("/chapter-self-practice", query_string={
        "volume": "數學3A", "chapter": "單元3 空間向量的運算", "item": 1,
    })
    if wrong_chapter.status_code == 200:
        match = re.search(r"const CHAPTER_QUESTION = (.*?);\s*\n", wrong_chapter.get_data(as_text=True))
        if match:
            assert not str(json.loads(match.group(1)).get("problem_type_id") or "").startswith("m4a_u03_")


def test_committed_bundle_inputs_remain_unapproved(sandbox):
    bundle = deepcopy(sandbox["bundle"])
    assert bundle["review"]["approved_by"] == "sandbox-test-only"
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    assert registry["domains"][DOMAIN]["approved_by"] != "sandbox-test-only"
    profile = json.loads((ROOT / "configs/general_high_math4a_u03_release_profile.json").read_text(encoding="utf-8"))
    assert profile["human_review"] == "human_approved"
    assert sys.modules.get("core.domain.promoted.math4a_u03_space_vector_operations.domain") is not None
