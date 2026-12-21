"""Production-shaped Math4A unit 9 release-candidate checks on isolated SQLite."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from flask import Flask
import pytest

from core.domain.promoted.math4a_u09_matrix_operations import domain
from core.gencode.checker_registry import CHECKER_CAPABILITIES
from scripts.build_math4a_u09_release_bundle import (
    compile_sources, write_bundle, write_manifest_templates, write_wrappers,
)

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance/u09_verified_source/verified-stage1.json"
REGISTRY = ROOT / "configs/gencode_promoted_capabilities.json"
DOMAIN = "general_high.math4a_matrix_operations"
TEMPLATES = ROOT / "reports/math4a_unit09_release_candidate/manifest_templates"
SKILLS = {
    "gh_MatrixMeaningAndEquality": 7,
    "gh_MatrixAdditionSubtractionScalarMultiplication": 13,
    "gh_MatrixMultiplication": 19,
    "gh_InverseOfSecondOrderMatrix": 15,
}


def _registry_digest():
    return sha256(REGISTRY.read_bytes()).hexdigest()


@pytest.fixture
def imported(tmp_path):
    if not SNAPSHOT.exists():
        pytest.skip("verified Stage 1 snapshot is local and is not committed")
    from models import SkillInfo, TextbookExample, db

    rows = json.loads(SNAPSHOT.read_bytes())["rows"]
    app = Flask("math4a-u09-release-candidate", root_path=str(tmp_path))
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
                    "image_assets": [],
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


def test_promoted_package_binds_all_54_imported_sources(imported):
    app, rows = imported
    with app.app_context():
        assert len(rows) == 54
        for row in rows:
            sid = row["id"]
            question = _build(sid)
            assert question["source_kind"] == "gencode_promoted"
            assert question["publication_status"] == "review_candidate_not_released"
            assert question["textbook_example_id"] == sid
            assert question["skill_id"] == row["skill_id"]
            assert question["component_id"] == f"src_{sid}"
            assert question["answer_contract"]["checker_key"] == domain.CHECKER
            assert question["source_section"] == "9.矩陣的運算"
            assert question["figure_media"] == []
            assert domain.grade_verified(question, question["correct_answer"]) is True, sid
            assert domain.grade_verified(question, "not an answer") is False, sid
            for seed in range(40):
                variant = _build(sid, seed)
                assert domain.grade_verified(variant, variant["correct_answer"]) is True, (sid, seed)
                assert variant["component_id"] == f"src_{sid}"


def test_package_rejects_unregistered_sources_and_changed_identity(imported):
    app, _rows = imported
    from models import TextbookExample, db

    with app.app_context():
        for sid in (2102030, 2102085, 2101999):
            with pytest.raises(ValueError, match="unknown source"):
                domain.planned_type(sid)
        with pytest.raises(ValueError):
            _build(2102031, operation="m4a_u09_unknown_operation")
        row = db.session.get(TextbookExample, 2102084)
        row.source_section = "三元一次聯立方程式"
        db.session.commit()
        with pytest.raises(ValueError):
            _build(2102084)
        row.source_section = domain.PINS["section"]
        original = row.problem_text
        row.problem_text = original + "changed"
        db.session.commit()
        with pytest.raises(ValueError):
            _build(2102084)
        row.problem_text = original
        row.source_volume = "數學3A"
        db.session.commit()
        with pytest.raises(ValueError):
            _build(2102084)
        row.source_volume = domain.PINS["volume"]
        db.session.commit()


def test_checker_and_exact_reviewed_domain_are_registered():
    before = _registry_digest()
    capability = CHECKER_CAPABILITIES["math4a_u09_verified_answer_checker"]
    assert capability["module"] == "core.domain.promoted.math4a_u09_matrix_operations.domain"
    assert capability["equivalence_types"] == ["math4a_u09_verified"]
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    entry = registry["domains"][DOMAIN]
    assert entry["package_name"] == "math4a_u09_matrix_operations"
    assert set(entry["skill_bindings"]) == set(SKILLS)
    assert len(entry["operations"]) == 46
    assert all(o["checker_keys"] == ["math4a_u09_verified_answer_checker"] for o in entry["operations"].values())
    assert _registry_digest() == before
    assert subprocess.run(
        ["git", "diff", "--quiet", "HEAD", "--", "configs/gencode_promoted_capabilities.json"],
        cwd=ROOT,
    ).returncode == 0


def test_unapproved_bundle_preflight_stays_blocked_and_compiles_recipe(tmp_path):
    before = _registry_digest()
    result = write_bundle(tmp_path / "bundle", reviewed_commit="0a42c54e")
    assert result["passed"] is False
    assert result["blockers"] == ["human_review_not_approved", "approved_revision_mismatch"]
    bundle = json.loads((tmp_path / "bundle" / "promotion_bundle.json").read_text(encoding="utf-8"))
    assert bundle["review"] == {
        "status": "not_approved", "approved_by": "", "approved_revision": "", "reviewed_candidate_commit": "0a42c54e",
    }
    assert bundle["domain_key"] == DOMAIN
    assert set(bundle["skill_bindings"]) == set(SKILLS)
    assert len(bundle["operations"]) == 46
    assert set(bundle["smoke_cases"]) == set(bundle["operations"])
    assert all(operation["checker_keys"] == ["math4a_u09_verified_answer_checker"] for operation in bundle["operations"].values())
    assert all(operation["payload_adapter"] == "domain.adapt_source" for operation in bundle["operations"].values())
    assert sum(len(cases) for cases in bundle["smoke_cases"].values()) == 108
    assert write_wrappers(tmp_path / "facades") == 54
    by_skill, operations, smokes, bindings = compile_sources()
    assert {skill: len(items) for skill, items in by_skill.items()} == SKILLS
    assert len(operations) == 46
    assert sum(map(len, smokes.values())) == 108
    assert set(bindings) == set(SKILLS)
    assert _registry_digest() == before


def test_manifest_templates_do_not_install_skill_wrappers(tmp_path):
    for skill in SKILLS:
        assert not (ROOT / "agent_skills_v3" / skill).exists()
        assert not (ROOT / "skills" / f"{skill}.py").exists()
    summary = write_manifest_templates(tmp_path / "templates")
    assert summary["math4a_u09_component_count"] == 54
    assert summary["human_review"] == "not_approved"
    for skill, count in SKILLS.items():
        merged = json.loads((tmp_path / "templates" / "merged" / skill / "component_manifest.json").read_text(encoding="utf-8"))
        assert merged["preserved_component_count"] == 0
        assert merged["math4a_u09_component_count"] == count
        assert merged["publish_status"] == "candidate_manifest_template_not_installed"
        assert not (ROOT / "agent_skills_v3" / skill).exists()
    committed = json.loads((TEMPLATES / "template_summary.json").read_text(encoding="utf-8"))
    assert committed["skills"] == summary["skills"]
    for skill in summary["skills"]:
        assert (TEMPLATES / "merged" / skill / "component_manifest.json").read_bytes().replace(b"\r\n", b"\n") == (
            tmp_path / "templates" / "merged" / skill / "component_manifest.json"
        ).read_bytes().replace(b"\r\n", b"\n")
    with pytest.raises(ValueError):
        write_manifest_templates(ROOT / "agent_skills_v3")


def test_promoted_package_uses_canonical_lf_and_bundle_matches_git_blobs(tmp_path):
    package = ROOT / "core/domain/promoted/math4a_u09_matrix_operations"
    for path in sorted(package.rglob("*")):
        if not path.is_file() or "__pycache__" in path.parts:
            continue
        relative = path.relative_to(ROOT).as_posix()
        assert b"\r\n" not in path.read_bytes(), relative
        attributes = subprocess.run(
            ["git", "check-attr", "eol", "--", relative], cwd=ROOT, capture_output=True, text=True, check=True,
        ).stdout
        assert attributes.strip().endswith("eol: lf"), attributes
    for name in ("algebra.py", "checkers.py", "safe_math.py", "source_contracts.py"):
        assert (package / "candidates" / name).read_bytes() == (
            ROOT / "agent_domains_candidate/math4a_u09_matrix_operations" / name
        ).read_bytes().replace(b"\r\n", b"\n")
    result = write_bundle(tmp_path / "bundle", reviewed_commit="")
    assert result["blockers"] == ["human_review_not_approved", "approved_revision_mismatch"]
    bundle = json.loads((tmp_path / "bundle" / "promotion_bundle.json").read_text(encoding="utf-8"))
    for relative, digest in bundle["files"].items():
        copied = (tmp_path / "bundle" / "package" / relative).read_bytes()
        assert sha256(copied).hexdigest() == digest
        assert b"\r\n" not in copied
        assert copied == (package / relative).read_bytes()


def test_release_runtime_stays_closed_with_unreleased_profile(tmp_path, monkeypatch):
    app = Flask("math4a-u09-closed")
    app.config["TESTING"] = False
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite://"
    from models import db
    db.init_app(app)
    with app.app_context():
        from core import math4a_u09_candidate_runtime as runtime

        profile = json.loads(runtime.RELEASE_PROFILE.read_text(encoding="utf-8"))
        profile.update(status="review_candidate_not_released", human_review="not_approved")
        candidate = tmp_path / "unreleased-profile.json"
        candidate.write_text(json.dumps(profile), encoding="utf-8")
        monkeypatch.setattr(runtime, "RELEASE_PROFILE", candidate)
        assert runtime.catalog() is None
        assert runtime._released_runtime() is None


def test_frontend_accepts_unit_9_identity_and_native_matrix_grid():
    html = (ROOT / "templates/index.html").read_text(encoding="utf-8")
    start = html.index("function isVerifiedMath4AU09Payload")
    body = html[start:start + 1400]
    assert "gencode_promoted" in body
    assert "math4a_u09_verified_answer_checker" in body
    assert "math4a_u09_source_contract" in body
    assert "source >= 2102031 && source <= 2102084" in body
    for skill in SKILLS:
        assert skill in body
    assert "configureMatrixAvailability" in html
    assert "matrixAnswerComplete" in html
    renderer = (ROOT / "static/js/multipart_field_renderer.js").read_text(encoding="utf-8")
    assert "function layoutMatrixGrids" in renderer
    assert "m4a-u09-matrix-grid" in renderer
    css = (ROOT / "static/css/m4a_u09_matrix.css").read_text(encoding="utf-8")
    assert "overflow-x: auto" in css
    assert ".m4a-u09-matrix[hidden] { display: none; }" in css
