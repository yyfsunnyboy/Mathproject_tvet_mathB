"""Production-shaped Math4A unit 1 release-candidate checks on isolated SQLite."""
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path

from flask import Flask
import pytest

from core.domain.promoted.math4a_u01_space_concepts import domain
from scripts.build_math4a_u01_release_bundle import compile_sources, write_bundle, write_wrappers

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance/u01_verified_source/verified-stage1.json"
REGISTRY = ROOT / "configs/gencode_promoted_capabilities.json"

ORACLE = {
    2101731: ["3", "4"],
    2101732: ["3", "4"],
    2101737: {"p1": "是", "p2": "是", "p3": "13"},
    2101739: {"p1": "是", "p2": "是", "p3": "7"},
    2101738: {"p3": r"2\sqrt{6}"},
    2101740: {"length": r"\sqrt{2}"},
    2101743: {"p2": "121"},
    2101744: {"choice": "3"},
    2101746: {"length": "5"},
    2101748: {"length": r"\sqrt{2}"},
    2101747: {"p1": "3", "p2": "13"},
    2101749: {"p1": "24", "p2": "25"},
    2101733: {"tf": "○"},
    2101734: {"tf": "○"},
    2101741: {"tf": "○"},
    2101742: {"tf": "×"},
    2101735: {"tf": "○"},
    2101736: {"edges": "{HE,GH,GF,FE,HD,FB}"},
    2101751: {"length": r"\sqrt{7}"},
    2101745: {"length": r"\sqrt{13}"},
    2101752: {"p1": "2", "p2": "30°"},
    2101753: {"length": r"\sqrt{2}"},
    2101754: {"area": "13"},
    2101755: {"length": r"\sqrt{6}"},
    2101756: {"length": r"\sqrt{34}"},
    2101757: {"area": r"\sqrt{5}"},
}


def _registry_digest():
    return sha256(REGISTRY.read_bytes()).hexdigest()


@pytest.fixture
def imported(tmp_path):
    if not SNAPSHOT.exists():
        pytest.skip("verified Stage 1 snapshot is local and is not committed")
    from models import SkillInfo, TextbookExample, db

    rows = json.loads(SNAPSHOT.read_bytes())["rows"]
    app = Flask("math4a-u01-release-candidate", root_path=str(tmp_path))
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
                assets.append({
                    "path": rel, "display_path": rel, "sha256": image["sha256"],
                    "visual_status": "accepted",
                })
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


def _build(sid, seed=0):
    operation = domain.planned_type(sid)
    matrix = domain.build_source(
        seed=seed, domain_operation=operation,
        constraints={"source_id": sid, "skill_id": domain.PINS["sources"][str(sid)]["skill"]},
    )
    return domain.adapt_source(matrix, domain_operation=operation)


def test_pins_contain_hashes_without_question_text_or_machine_paths():
    text = (ROOT / "core/domain/promoted/math4a_u01_space_concepts/verified_source_pins.json").read_text(encoding="utf-8")
    pins = json.loads(text)
    assert len(pins["sources"]) == 27
    assert pins["figure_count"] == 23
    assert pins["stage1_snapshot_sha256"] == "6d9076dc45e5a4fdc48cdef031d637c020c65b29d31ed18fbad5b37800929289"
    assert "problem_text" not in text and "detailed_solution" not in text
    assert "C:/" not in text and "C:\\" not in text and "instance/" not in text
    assert all(pin["database_answer_empty"] for pin in pins["sources"].values())
    profile = json.loads((ROOT / "configs/general_high_math4a_u01_release_profile.json").read_text(encoding="utf-8"))
    assert profile["status"] == "released"
    assert profile["human_review"] == "human_approved"
    assert len(profile["worksheet"]) == 14
    assert profile["self_study"][0]["example"] == 2101750
    assert profile["self_study"][0]["graded"] is False


def test_promoted_package_reads_imported_rows_and_asset_route(imported):
    app, rows = imported
    with app.app_context():
        from models import TextbookExample

        assert all(not (row.correct_answer or "").strip() for row in TextbookExample.query.all())
        for row in rows:
            sid = row["id"]
            question = _build(sid)
            assert question["source_kind"] == "gencode_promoted"
            assert question["textbook_example_id"] == sid
            assert question["skill_id"] == row["skill_id"]
            assert question["answer_contract"]["checker_key"] == domain.CHECKER
            assert row["problem_text"] in question["question_text"]
            pin = domain.PINS["sources"][str(sid)]
            assert [item["sha256"] for item in question["figure_media"]] == pin["figure_sha256"]
            for item, digest in zip(question["figure_media"], pin["figure_sha256"], strict=True):
                raw = b64decode(item["url"].split(",", 1)[1])
                assert sha256(raw).hexdigest() == digest
                assert item["asset_url"].startswith(("/uploads/question_assets/", "/static/question_assets/"))
            if sid == 2101750:
                assert question["graded"] is False
                assert len(question["figure_media"]) == 2
                assert domain.grade_verified(question, "anything") is None
                continue
            assert domain.grade_verified(question, ORACLE[sid]) is True, sid
            assert domain.grade_verified(question, "not an answer") is False
        for sid in (2101737, 2101751):
            variant = _build(sid, 1)
            assert domain.grade_verified(variant, variant["correct_answer"]) is True

    from flask import send_from_directory

    @app.route("/uploads/question_assets/<path:filename>")
    def question_asset_file(filename):
        return send_from_directory(str(Path(app.root_path) / "uploads" / "question_assets"), filename)

    response = app.test_client().get("/uploads/question_assets/general/2101750-2.png")
    assert response.status_code == 200
    expected = domain.PINS["sources"]["2101750"]["figure_sha256"][1]
    assert sha256(response.get_data()).hexdigest() == expected
    source = (ROOT / "app.py").read_text(encoding="utf-8")
    assert "@app.route('/uploads/question_assets/<path:filename>')" in source
    with app.app_context():
        question = _build(2101750)
        assert [item["asset_url"] for item in question["figure_media"]] == [
            "/uploads/question_assets/general/2101750-1.png",
            "/uploads/question_assets/general/2101750-2.png",
        ]

def test_verifier_rejects_changed_identity_scope_and_figure(imported):
    app, rows = imported
    from models import TextbookExample, db

    with app.app_context():
        row = db.session.get(TextbookExample, 2101736)
        original_skill = row.skill_id
        row.skill_id = "gh_ComprehensiveExercises"
        db.session.commit()
        with pytest.raises(ValueError):
            _build(2101736)
        row.skill_id = original_skill
        original_volume = row.source_volume
        row.source_volume = "數學3A"
        db.session.commit()
        with pytest.raises(ValueError):
            _build(2101736)
        row.source_volume = original_volume
        original_solution = row.detailed_solution
        row.detailed_solution = (original_solution or "") + "changed"
        db.session.commit()
        with pytest.raises(ValueError):
            _build(2101736)
        row.detailed_solution = original_solution
        notes = json.loads(row.notes)
        notes["question_anchor"]["anchor_id"] = "changed"
        row.notes = json.dumps(notes)
        db.session.commit()
        with pytest.raises(ValueError):
            _build(2101736)

    pictured = next(row for row in rows if row["id"] == 2101750)
    victim = app.root_path and Path(app.root_path) / f"uploads/question_assets/general/{pictured['images'][1]['file']}"
    victim.write_bytes(victim.read_bytes() + b"changed")
    with app.app_context(), pytest.raises(ValueError):
        _build(2101750)


def test_unapproved_bundle_preflight_stays_blocked_and_registry_is_unchanged(tmp_path):
    before = _registry_digest()
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    assert "general_high.math4a_space_concepts" in registry["domains"]
    assert "general_high.math3a_linear_systems" in registry["domains"]
    result = write_bundle(tmp_path / "bundle", reviewed_commit="0ec8684c1730a0eb6ccb9edb774708e2127078bc")
    assert result["passed"] is False
    assert set(result["blockers"]) == {"human_review_not_approved", "approved_revision_mismatch"}
    assert result["bundle"]["review"]["status"] == "not_approved"
    assert write_wrappers(tmp_path / "facades") == 27
    by_skill, operations, smokes, bindings = compile_sources()
    assert sum(len(items) for items in by_skill.values()) == 27
    assert set(by_skill) == set(bindings)
    assert sum(map(len, smokes.values())) == 2 * 27
    assert operations
    assert _registry_digest() == before


def test_release_runtime_stays_closed_before_authorized_activation(imported, tmp_path, monkeypatch):
    app, _rows = imported
    with app.app_context():
        from core import math4a_u01_candidate_runtime as runtime

        profile = json.loads(runtime.RELEASE_PROFILE.read_text(encoding="utf-8"))
        profile["status"] = "review_candidate_not_released"
        candidate = tmp_path / "unreleased.json"
        candidate.write_text(json.dumps(profile), encoding="utf-8")
        monkeypatch.setattr(runtime, "RELEASE_PROFILE", candidate)
        assert runtime.catalog() is None


def test_frontend_accepts_promoted_checker_with_exact_source_identity():
    html = (ROOT / "templates/index.html").read_text(encoding="utf-8")
    start = html.index("function isVerifiedMath4AU01Payload")
    body = html[start:start + 1200]
    assert "gencode_promoted" in body
    assert "math4a_u01_verified_answer_checker" in body
    assert "math4a_u01_source_contract" in body
    assert "payload.component_id === 'src_' + source" in body
    assert "math4a-u01-self-study-link" in html
