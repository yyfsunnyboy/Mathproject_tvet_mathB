"""Production-shaped Math4A unit 2 release-candidate checks on isolated SQLite."""
from base64 import b64decode
from hashlib import sha256
import json
from pathlib import Path

from flask import Flask
import pytest

from core.domain.promoted.math4a_u02_space_vector_coordinates import domain
from core.gencode.registered_operation_dispatch import RegisteredOperationError, dispatch_registered_operation
from scripts.build_math4a_u02_release_bundle import compile_sources, write_bundle, write_wrappers

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance/u02_verified_source/verified-stage1.json"
REGISTRY = ROOT / "configs/gencode_promoted_capabilities.json"
DOMAIN = "general_high.math4a_space_vector_coordinates"

ORACLE = {
    2101758: {"A": "(2, 0, 0)", "B": "(0, 3, 0)", "C": "(0, 0, 4)", "Q": "(2, 3, 0)", "S": "(0, 3, 4)", "R": "(2, 0, 4)"},
    2101762: {"A": "(3, 0, 0)", "B": "(0, -4, 0)", "C": "(0, 0, 2)", "E": "(3, 0, 2)", "G": "(3, -4, 2)"},
    2101759: {"distance": "3", "vertex": "G"},
    2101763: {"AB": "7", "AC": "7", "BC": r"7\sqrt{2}"},
    2101760: {"P": "(0, 0, 1)"},
    2101764: {"x": "2", "z": "0"},
    2101761: {"median": "7"},
    2101765: {"midpoint": "(2, 3, 5)", "D": "(2, 2, 7)"},
    2101774: {"OP": "(3, 8, 5)", "OQ": "(3, 8, 0)", "lenOP": r"7\sqrt{2}", "lenOQ": r"\sqrt{73}"},
    2101773: {"BC": "(1, 1, 2)", "D": "(2, 3, 5)"},
    2101775: {"AB": "(-2, 2, -1)", "length": "3", "C": "(3, 3, 1)"},
    2101776: {"v1": "(3, 6, 2)", "l1": "7", "v2": "(1, 2, 2)", "l2": "3"},
    2101778: {"v": "(3, 4, 0)", "length": "5"},
    2101777: {"AB": "(-3, 1, 2)", "AC": "(-9, 3, 6)", "collinear": "是"},
    2101779: {"y": "0", "z": "13"},
    2101783: {"x": r"\frac{1}{2}", "y": r"\frac{2}{3}", "k": "-2"},
    2101786: {"x": "2", "y": "-1"},
    2101787: {"ratio": r"\frac{3}{4}"},
    2101785: {"north": "(-3, 26, 7)"},
    2101788: {"bench": "(6, 3, 3)", "monument": "(4, 2, 2)"},
    2101766: {"truth": "○"},
    2101767: {"truth": "○"},
    2101768: {"truth": "×"},
    2101780: {"truth": "×"},
    2101789: {"truth": "×"},
    2101769: {"A": "(-2, 0, 0)", "B": "(-2, 6, 0)", "G": "(0, 6, 4)", "F": "(-2, 6, 4)"},
    2101770: {"length": "5"},
    2101771: {"solution1": "(0, 8, 0)", "solution2": "(0, -8, 0)"},
    2101772: {"solution1": "(1, 2, 2)", "solution2": "(1, 2, -2)"},
    2101781: {"v": "(-4, 4, 2)", "length": "6"},
    2101790: {"C": "(12, 0, -12)"},
    2101791: {"area": "18"},
    2101792: {"solution1": "(4, 3, 2)", "solution2": "(7, 9, -1)"},
    2101793: {"G": "(1, 3, 2)"},
    2101782: {"v": r"(-\frac{15}{13}, \frac{20}{13}, -\frac{60}{13})"},
    2101794: {"C": r"(\frac{6}{5}, \frac{9}{5}, \frac{8}{5})"},
    2101795: {"x": r"\frac{3}{8}", "y": r"\frac{5}{8}"},
    2101796: {"x": r"\frac{1}{2}", "y": "1", "z": r"\frac{1}{2}"},
    2101797: {"hole": "(8, 6, 0)"},
}


def _registry_digest():
    return sha256(REGISTRY.read_bytes()).hexdigest()


@pytest.fixture
def imported(tmp_path):
    if not SNAPSHOT.exists():
        pytest.skip("verified Stage 1 snapshot is local and is not committed")
    from models import SkillInfo, TextbookExample, db

    rows = json.loads(SNAPSHOT.read_bytes())["rows"]
    app = Flask("math4a-u02-release-candidate", root_path=str(tmp_path))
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


def _build(sid, seed=0, operation=None):
    operation = operation or domain.planned_type(sid)
    matrix = domain.build_source(
        seed=seed, domain_operation=operation,
        constraints={"source_id": sid, "skill_id": domain.PINS["sources"].get(str(sid), {}).get("skill", "")},
    )
    return domain.adapt_source(matrix, domain_operation=operation)


def test_promoted_package_binds_all_40_imported_sources(imported):
    app, rows = imported
    with app.app_context():
        assert len(rows) == 40
        bound = 0
        for row in rows:
            sid = row["id"]
            question = _build(sid)
            assert question["source_kind"] == "gencode_promoted"
            assert question["textbook_example_id"] == sid
            assert question["skill_id"] == row["skill_id"]
            assert question["component_id"] == f"src_{sid}"
            assert question["answer_contract"]["checker_key"] == domain.CHECKER
            assert row["problem_text"] in question["question_text"]
            assert question["source_section"] == "2.空間向量的坐標表示法"
            pin = domain.PINS["sources"][str(sid)]
            if not any(item.get("origin") == "generated_variant" for item in question["figure_media"]):
                assert [item["sha256"] for item in question["figure_media"]] == pin["figure_sha256"]
            for item, digest in zip(question["figure_media"], pin["figure_sha256"], strict=True):
                assert sha256(b64decode(item["url"].split(",", 1)[1])).hexdigest() == digest
                assert item["asset_url"].startswith(("/uploads/question_assets/", "/static/question_assets/"))
            if sid == 2101784:
                assert question["graded"] is False
                assert domain.grade_verified(question, "anything") is None
            else:
                assert domain.grade_verified(question, ORACLE[sid]) is True, sid
                assert domain.grade_verified(question, "not an answer") is False, sid
            bound += 1
        assert bound == 40
        for sid in domain.PINS["sources"]:
            for seed in (1, 7):
                variant = _build(int(sid), seed)
                if int(sid) == 2101784:
                    assert variant["graded"] is False
                    continue
                assert domain.grade_verified(variant, variant["correct_answer"]) is True, (sid, seed)


def test_package_rejects_unregistered_sources_and_changed_identity(imported):
    app, _rows = imported
    from models import TextbookExample, db

    with app.app_context():
        for sid in (2101757, 2101798, 1):
            with pytest.raises(ValueError, match="unknown source"):
                domain.planned_type(sid)
            with pytest.raises(ValueError):
                domain.build_source(
                    seed=0,
                    domain_operation="m4a_u02_cuboid_vertex_coordinates",
                    constraints={"source_id": sid},
                )
        with pytest.raises(ValueError):
            _build(2101776, operation="m4a_u02_two_vector_linear_operation_and_length")
        row = db.session.get(TextbookExample, 2101769)
        row.source_section = "空間向量"
        db.session.commit()
        with pytest.raises(ValueError):
            _build(2101769)
        row.source_section = domain.PINS["section"]
        original = row.problem_text
        row.problem_text = original + "changed"
        db.session.commit()
        with pytest.raises(ValueError):
            _build(2101769)
        row.problem_text = original
        db.session.commit()

    victim = Path(app.root_path) / "uploads/question_assets/general/2101769-1.png"
    victim.write_bytes(victim.read_bytes() + b"changed")
    with app.app_context(), pytest.raises(ValueError):
        _build(2101769)


def test_registered_domain_rejects_unreviewed_source_and_registry_stays_unchanged():
    before = _registry_digest()
    registry = json.loads(REGISTRY.read_text(encoding="utf-8"))
    assert DOMAIN in registry["domains"]
    assert "general_high.math4a_space_concepts" in registry["domains"]
    with pytest.raises((RegisteredOperationError, ValueError, LookupError, KeyError)):
        dispatch_registered_operation(
            DOMAIN, "m4a_u02_three_vector_linear_operation_and_length",
            seed=0, constraints={"source_id": 2101757},
        )
    assert _registry_digest() == before


def test_unapproved_bundle_preflight_stays_blocked_and_compiles_recipe(tmp_path):
    before = _registry_digest()
    result = write_bundle(tmp_path / "bundle", reviewed_commit="250a3c79a5f85e0528b0d5f4a9cf7be2859c9b34")
    assert result["passed"] is False
    assert set(result["blockers"]) == {"human_review_not_approved", "approved_revision_mismatch"}
    bundle = json.loads((tmp_path / "bundle" / "promotion_bundle.json").read_text(encoding="utf-8"))
    assert bundle["review"]["status"] == "not_approved"
    assert bundle["review"]["approved_by"] == ""
    assert bundle["domain_key"] == DOMAIN
    assert len(bundle["skill_bindings"]) == 4
    assert sum(len(cases) for cases in bundle["smoke_cases"].values()) == 80
    assert write_wrappers(tmp_path / "facades") == 40
    components = list((tmp_path / "facades" / "agent_skills_v3").glob("*/components/src_*"))
    assert len(components) == 40
    by_skill, operations, smokes, bindings = compile_sources()
    assert sum(len(items) for items in by_skill.values()) == 40
    assert set(by_skill) == set(bindings)
    assert sum(map(len, smokes.values())) == 80
    assert len(operations) == 39
    operations_by_skill = {
        skill: set(binding["allowed_operations"]) for skill, binding in bindings.items()
    }
    addition = operations_by_skill["gh_AdditionSubtractionAndScalarMultiplicationOfSpaceVectors"]
    assert {"m4a_u02_three_vector_linear_operation_and_length", "m4a_u02_two_vector_linear_operation_and_length"} <= addition
    combination = operations_by_skill["gh_LinearCombinationAndDivisionFormulaOfSpaceVectors"]
    assert {"m4a_u02_plane_combination_with_unknown_coordinate", "m4a_u02_plane_combination_coefficients"} <= combination
    assert _registry_digest() == before


def test_committed_wrappers_match_compiler_and_cover_40_sources():
    components = []
    for skill in (
        "gh_SpatialCoordinateSystem",
        "gh_CoordinateRepresentationOfSpaceVectors",
        "gh_AdditionSubtractionAndScalarMultiplicationOfSpaceVectors",
        "gh_LinearCombinationAndDivisionFormulaOfSpaceVectors",
    ):
        assert (ROOT / "skills" / f"{skill}.py").is_file()
        components.extend((ROOT / "agent_skills_v3" / skill / "components").glob("src_*"))
    assert len(components) == 40
    assert {path.name for path in components} == {f"src_{sid}" for sid in domain.PINS["sources"]}


def test_release_runtime_stays_closed_with_unreleased_profile(tmp_path, monkeypatch):
    app = Flask("math4a-u02-closed")
    app.config["TESTING"] = False
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite://"
    from models import db
    db.init_app(app)
    with app.app_context():
        from core import math4a_u02_candidate_runtime as runtime

        profile = json.loads(runtime.RELEASE_PROFILE.read_text(encoding="utf-8"))
        assert profile["status"] == "released"
        profile["status"] = "review_candidate_not_released"
        candidate_profile = tmp_path / "unreleased.json"
        candidate_profile.write_text(json.dumps(profile), encoding="utf8")
        monkeypatch.setattr(runtime, "RELEASE_PROFILE", candidate_profile)
        assert runtime.catalog() is None


def test_frontend_accepts_unit_2_identity_and_writable_figures():
    html = (ROOT / "templates/index.html").read_text(encoding="utf-8")
    start = html.index("function isVerifiedMath4AU02Payload")
    body = html[start:start + 1400]
    assert "gencode_promoted" in body
    assert "math4a_u02_verified_answer_checker" in body
    assert "math4a_u02_source_contract" in body
    assert "payload.component_id === 'src_' + source" in body
    assert "source >= 2101758 && source <= 2101797" in body
    assert "isMath4AU02WritableGivenFigure" in html
    assert 'id="math4a-u02-self-study-link"' in html
    layers = (ROOT / "static/js/scratchpad_layers.js").read_text(encoding="utf-8")
    assert "m4a_u0[12]_" in layers
