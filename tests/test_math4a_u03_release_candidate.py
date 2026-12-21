"""Production-shaped Math4A unit 3 release-candidate checks on isolated SQLite."""
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path

from flask import Flask
import pytest

from core.domain.promoted.math4a_u03_space_vector_operations import domain
from core.gencode.checker_registry import CHECKER_CAPABILITIES
from scripts.build_math4a_u03_release_bundle import (
    compile_sources, write_bundle, write_manifest_templates, write_wrappers,
)
ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance/u03_verified_source/verified-stage1.json"
REGISTRY = ROOT / "configs/gencode_promoted_capabilities.json"
DOMAIN = "general_high.math4a_space_vector_operations"
TEMPLATES = ROOT / "reports/math4a_unit03_release_candidate/manifest_templates"


def _registry_digest():
    return sha256(REGISTRY.read_bytes()).hexdigest()


@pytest.fixture
def imported(tmp_path):
    if not SNAPSHOT.exists():
        pytest.skip("verified Stage 1 snapshot is local and is not committed")
    from models import SkillInfo, TextbookExample, db

    rows = json.loads(SNAPSHOT.read_bytes())["rows"]
    app = Flask("math4a-u03-release-candidate", root_path=str(tmp_path))
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + (tmp_path / "production-shaped.sqlite").as_posix()
    app.config["TESTING"] = False
    db.init_app(app)
    with app.app_context():
        db.create_all()
        for skill in {row["skill_id"] for row in rows}:
            db.session.add(SkillInfo(
                skill_id=skill, skill_en_name=skill, skill_ch_name=skill,
                category="qa", description="qa", gemini_prompt="qa",
            ))
        for row in rows:
            assets = []
            for image in row["images"]:
                rel = f"uploads/question_assets/general/{image['file']}"
                target = tmp_path / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes((SNAPSHOT.parent / image["file"]).read_bytes())
                assets.append({"path": rel, "display_path": rel, "sha256": image["sha256"], "visual_status": "accepted"})
            db.session.add(TextbookExample(
                **{key: row[key] for key in (
                    "id", "skill_id", "problem_text", "source_description", "problem_type",
                    "detailed_solution", "correct_answer",
                )},
                source_curriculum=domain.PINS["curriculum"],
                source_volume=domain.PINS["volume"],
                source_chapter=domain.PINS["chapter"],
                source_section=domain.PINS["section"],
                notes=json.dumps({
                    "question_anchor": {"anchor_id": row["anchor_id"], "source_order": row["source_order"]},
                    "image_assets": assets,
                }),
            ))
        db.session.commit()
        yield app, rows
        db.session.remove()
        db.engine.dispose()


def _build(sid, seed=0, operation=None):
    operation = operation or domain.planned_type(sid)
    matrix = domain.build_source(
        seed=seed, domain_operation=operation,
        constraints={"source_id": sid, "skill_id": domain.PINS["sources"].get(str(sid), {}).get("skill", "")},
    )
    return domain.adapt_source(matrix, domain_operation=operation)


def test_promoted_package_binds_all_45_imported_sources(imported):
    app, rows = imported
    with app.app_context():
        assert len(rows) == 45
        figures = 0
        for row in rows:
            sid = row["id"]
            pin = domain.PINS["sources"][str(sid)]
            question = _build(sid)
            assert question["source_kind"] == "gencode_promoted"
            assert question["publication_status"] == "review_candidate_not_released"
            assert question["textbook_example_id"] == sid
            assert question["skill_id"] == row["skill_id"]
            assert question["component_id"] == f"src_{sid}"
            assert question["answer_contract"]["checker_key"] == domain.CHECKER
            assert row["problem_text"] in question["question_text"]
            assert question["source_section"] == "3.空間向量的運算"
            assert [item["sha256"] for item in question["figure_media"]] == pin["figure_sha256"]
            for item, digest in zip(question["figure_media"], pin["figure_sha256"], strict=True):
                assert sha256(b64decode(item["url"].split(",", 1)[1])).hexdigest() == digest
                assert item["asset_url"].startswith(("/uploads/question_assets/", "/static/question_assets/"))
            figures += len(question["figure_media"])
            if sid == 2101832:
                assert question["graded"] is False
                assert domain.grade_verified(question, "anything") is None
            else:
                assert domain.grade_verified(question, question["correct_answer"]) is True, sid
                assert domain.grade_verified(question, "not an answer") is False, sid
            for seed in range(40):
                variant = _build(sid, seed)
                if sid == 2101832:
                    assert variant["graded"] is False
                    continue
                assert domain.grade_verified(variant, variant["correct_answer"]) is True, (sid, seed)
        assert figures == 13


def test_package_rejects_unregistered_sources_and_changed_identity(imported):
    app, _rows = imported
    from models import TextbookExample, db

    with app.app_context():
        for sid in (2101797, 2101843, 2101655):
            with pytest.raises(ValueError, match="unknown source"):
                domain.planned_type(sid)
        with pytest.raises(ValueError):
            _build(2101798, operation="m4a_u03_cross_product_and_reverse_order")
        row = db.session.get(TextbookExample, 2101803)
        row.source_section = "空間向量"
        db.session.commit()
        with pytest.raises(ValueError):
            _build(2101803)
        row.source_section = domain.PINS["section"]
        original = row.problem_text
        row.problem_text = original + "changed"
        db.session.commit()
        with pytest.raises(ValueError):
            _build(2101803)
        row.problem_text = original
        row.source_volume = "數學3A"
        db.session.commit()
        with pytest.raises(ValueError):
            _build(2101803)
        row.source_volume = domain.PINS["volume"]
        db.session.commit()

    victim = Path(app.root_path) / "uploads/question_assets/general/2101803-1.png"
    victim.write_bytes(victim.read_bytes() + b"changed")
    with app.app_context(), pytest.raises(ValueError):
        _build(2101803)


def test_checker_is_registered_and_release_keeps_shared_defaults():
    before = _registry_digest()
    capability = CHECKER_CAPABILITIES["math4a_u03_verified_answer_checker"]
    assert capability["module"] == "core.domain.promoted.math4a_u03_space_vector_operations.domain"
    assert capability["equivalence_types"] == ["math4a_u03_verified"]
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    target = registry["domains"][DOMAIN]
    shared = registry["domains"]["general_high.math3a_vector_operations"]["skill_bindings"]
    assert {"gh_OrthogonalProjection", "gh_CauchySchwarzInequality"} <= set(shared)
    assert set(target["skill_bindings"]) == {"gh_InnerProductOfSpaceVectors", "gh_CrossProductOfSpaceVectors"}
    assert len(target["operations"]) == 45
    assert _registry_digest() == before


def test_unapproved_bundle_preflight_stays_blocked_and_compiles_recipe(tmp_path):
    before = _registry_digest()
    result = write_bundle(tmp_path / "bundle", reviewed_commit="05e98369")
    assert result["passed"] is False
    assert result["blockers"] == ["human_review_not_approved", "approved_revision_mismatch"]
    bundle = json.loads((tmp_path / "bundle" / "promotion_bundle.json").read_text(encoding="utf-8"))
    assert bundle["review"] == {
        "status": "not_approved", "approved_by": "", "approved_revision": "", "reviewed_candidate_commit": "05e98369",
    }
    assert bundle["domain_key"] == DOMAIN
    assert set(bundle["skill_bindings"]) == {"gh_InnerProductOfSpaceVectors", "gh_CrossProductOfSpaceVectors"}
    assert len(bundle["operations"]) == 45
    assert set(bundle["smoke_cases"]) == set(bundle["operations"])
    assert all(operation["checker_keys"] == ["math4a_u03_verified_answer_checker"] for operation in bundle["operations"].values())
    assert all(operation["payload_adapter"] == "domain.adapt_source" for operation in bundle["operations"].values())
    assert sum(len(cases) for cases in bundle["smoke_cases"].values()) == 90
    assert write_wrappers(tmp_path / "facades") == 45
    by_skill, operations, smokes, bindings = compile_sources()
    assert {skill: len(items) for skill, items in by_skill.items()} == {
        "gh_InnerProductOfSpaceVectors": 13,
        "gh_OrthogonalProjection": 6,
        "gh_CauchySchwarzInequality": 10,
        "gh_CrossProductOfSpaceVectors": 16,
    }
    assert len(operations) == 45
    assert sum(map(len, smokes.values())) == 90
    assert set(bindings) == {"gh_InnerProductOfSpaceVectors", "gh_CrossProductOfSpaceVectors"}
    operation_skills = {
        case["constraints"]["skill_id"]
        for cases in smokes.values() for case in cases
    }
    assert operation_skills == set(by_skill)
    assert _registry_digest() == before


def test_manifest_templates_preserve_math3a_components_without_installing(tmp_path):
    installed = {
        path: sha256(path.read_bytes()).hexdigest()
        for skill in ("gh_OrthogonalProjection", "gh_CauchySchwarzInequality")
        for path in (ROOT / "agent_skills_v3" / skill).rglob("*") if path.is_file()
    }
    summary = write_manifest_templates(tmp_path / "templates")
    assert summary["math4a_u03_component_count"] == 45
    assert summary["human_review"] == "not_approved"
    for skill in ("gh_OrthogonalProjection", "gh_CauchySchwarzInequality"):
        existing = json.loads((ROOT / "agent_skills_v3" / skill / "component_manifest.json").read_text(encoding="utf-8"))
        merged = json.loads((tmp_path / "templates" / "merged" / skill / "component_manifest.json").read_text(encoding="utf-8"))
        assert merged["components"][:len(existing["components"])] == existing["components"]
        assert merged["publish_status"] == "candidate_manifest_template_not_installed"
        assert merged["component_count"] == len(existing["components"]) + summary["skills"][skill]["math4a_u03_component_count"]
    for path, digest in installed.items():
        assert sha256(path.read_bytes()).hexdigest() == digest
    committed = json.loads((TEMPLATES / "template_summary.json").read_text(encoding="utf-8"))
    assert committed["skills"] == summary["skills"]
    for skill in summary["skills"]:
        assert (TEMPLATES / "merged" / skill / "component_manifest.json").read_bytes().replace(b"\r\n", b"\n") == (
            tmp_path / "templates" / "merged" / skill / "component_manifest.json"
        ).read_bytes().replace(b"\r\n", b"\n")
    with pytest.raises(ValueError):
        write_manifest_templates(ROOT / "agent_skills_v3")


def test_release_runtime_stays_closed_with_unreleased_profile(tmp_path, monkeypatch):
    app = Flask("math4a-u03-closed")
    app.config["TESTING"] = False
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite://"
    from models import db
    db.init_app(app)
    with app.app_context():
        from core import math4a_u03_candidate_runtime as runtime

        profile = json.loads(runtime.RELEASE_PROFILE.read_text(encoding="utf-8"))
        profile.update(status="review_candidate_not_released", human_review="not_approved")
        candidate = tmp_path / "unreleased-profile.json"
        candidate.write_text(json.dumps(profile), encoding="utf-8")
        monkeypatch.setattr(runtime, "RELEASE_PROFILE", candidate)
        assert runtime.catalog() is None


def test_frontend_accepts_unit_3_identity_and_writable_figures():
    html = (ROOT / "templates/index.html").read_text(encoding="utf-8")
    start = html.index("function isVerifiedMath4AU03Payload")
    body = html[start:start + 1400]
    assert "gencode_promoted" in body
    assert "math4a_u03_verified_answer_checker" in body
    assert "math4a_u03_source_contract" in body
    assert "source >= 2101798 && source <= 2101842" in body
    assert "isMath4AU03WritableGivenFigure" in html
    assert 'id="math4a-u03-self-study-link"' in html
    layers = (ROOT / "static/js/scratchpad_layers.js").read_text(encoding="utf-8")
    assert "/^m4a_u0[12]_/" in layers
    assert "/^m4a_u03_/" in layers
