"""B1 registry, actual question, queue and student UI agree about the denominator."""
from fractions import Fraction
from importlib import import_module
from pathlib import Path

import pytest

from core.gencode.services.generator_problem_type_inventory import (
    inventory_skill_generator_problem_types,
    normalize_problem_type_id,
)
from core.practice_type_rotation import get_practice_type_pool

SKILLS = sorted(p.stem for p in (Path(__file__).resolve().parents[1] / "skills").glob("vh_數學B1_*.py"))
DIVISION = "vh_數學B1_DivisionPointCoordinates"


@pytest.mark.parametrize("skill_id", SKILLS)
def test_b1_denominator_matches_runtime_pool_and_emitted_type(skill_id):
    inventory = inventory_skill_generator_problem_types(skill_id)
    if skill_id.endswith("_NumberLine"):
        assert inventory["usable_problem_type_count"] == 0
        assert inventory["usable_generator_count"] == 0
        return
    skill = import_module(f"skills.{skill_id}")
    pool = get_practice_type_pool(skill_id, module=skill)
    expected = {normalize_problem_type_id(pt) for pt in inventory["usable_problem_type_ids"]}
    assert set(pool) == expected
    assert sum(map(len, pool.values())) == inventory["usable_generator_count"]
    assert inventory["usable_problem_type_count"] == len(expected)

    for pt, templates in pool.items():
        for row in templates:
            for seed in (0, 7):
                q = skill.generate(component_id=row["component_id"], seed=seed)
                assert q["component_id"] == row["component_id"]
                assert normalize_problem_type_id(q["problem_type_id"]) == pt
            # A type counted in the denominator must also be selectable by type.
        q = skill.generate(problem_type_id=pt, seed=3)
        assert normalize_problem_type_id(q["problem_type_id"]) == pt


def test_4513_distance_varies_and_preserves_coordinate_reasoning():
    skill = import_module(f"skills.{DIVISION}")
    found = set()
    for seed in range(40):
        q = skill.generate(component_id="src_4513", seed=seed)
        _, point = next((k, v) for k, v in q["metadata"]["generation_coords"].items() if k == "P")
        correct = next(c["text"] for c in q["choices"] if c["label"] == q["correct_answer"])
        x, y = point
        assert int(correct)**2 == x*x+y*y
        found.add(correct)
    assert len(found) >= 4


def test_4501_asks_for_quadrant_from_expanded_form_and_grades_it():
    skill = import_module("skills.vh_數學B1_CompletingTheSquare")
    found = set()
    for seed in range(30):
        q = skill.generate(component_id="src_4501", seed=seed)
        a,b,c = q["metadata"]["coefficients"]
        x = Fraction(-b,2*a)
        y = a*x*x+b*x+c
        assert x and y
        expected = ("A" if x>0 else "B") if y>0 else ("D" if x>0 else "C")
        assert q["correct_answer"] == expected
        verdict = skill.check(expected, expected, q)
        assert verdict is True or verdict["correct"] is True
        found.add(expected)
    assert found == set("ABCD")


def test_b1_division_card_shows_seven_templates_but_five_mastery_types(tmp_path, monkeypatch):
    from app import create_app
    from config import Config
    from core.practice_type_mastery import get_skill_type_progress
    from models import SkillCurriculum, SkillInfo, StudentProblemTypeMastery, User, db

    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", f"sqlite:///{tmp_path / 'types.db'}")
    app = create_app()
    app.config.update(TESTING=True)
    chapter = "1 坐標系與函數圖形"
    with app.app_context():
        user = User(username="mastery_audit", password_hash="x", role="student", curriculum_code="vocational")
        db.session.add(user)
        db.session.add(SkillInfo(skill_id=DIVISION, skill_en_name="Division", skill_ch_name="分點坐標",
                                 category="fixture", description="fixture", gemini_prompt="fixture", is_active=True))
        db.session.flush()
        db.session.add(SkillCurriculum(skill_id=DIVISION, curriculum="vocational", grade=10, volume="數學B1",
                                       chapter=chapter, section="1-2 平面坐標系與線型函數", display_order=1))
        for skill, type_id, status in [
            ("SlopeOfALine", "slopes_of_named_segments", "MASTERED"),
            ("SlopeOfALine", "slope_from_two_points", "PRACTICING"),
            ("PolynomialFactoring", "polynomial_factoring_application", "MASTERED"),
        ]:
            db.session.add(StudentProblemTypeMastery(user_id=user.id, skill_id="vh_數學B1_"+skill,
                                                   problem_type_id=type_id, status=status))
        db.session.commit()
        uid = user.id
        # Merges preserve credit; evidence from a formerly mixed cluster does not
        # award a new, narrower type. The original rows are not rewritten.
        assert get_skill_type_progress(uid, "vh_數學B1_SlopeOfALine")["mastered_count"] == 1
        assert get_skill_type_progress(uid, "vh_數學B1_PolynomialFactoring")["mastered_count"] == 0
        assert StudentProblemTypeMastery.query.count() == 3

    client = app.test_client()
    with client.session_transaction() as sess:
        sess["_user_id"], sess["_fresh"] = str(uid), True
    for url, query in [
        (f"/practice/{DIVISION}", {}),
        ("/dashboard", dict(view="curriculum", curriculum="vocational", volume="數學B1", chapter=chapter)),
    ]:
        response = client.get(url, query_string=query)
        body = response.get_data(as_text=True)
        assert response.status_code == 200
        assert "已掌握題型 0/5" in body
        assert "可練習模板 7 個" in body


def test_division_task_and_response_mode_define_five_practice_families():
    expected = {
        "division_point_given_ratio_written": {"src_4420"},
        "division_point_infer_ratio_written": {"src_4421", "src_4427", "src_4438"},
        "collinear_trisection_coordinate": {"src_4426"},
        "division_point_given_ratio_choice": {"src_4512"},
        "compute_section_point_distance_from_origin": {"src_4513"},
    }
    pool = get_practice_type_pool(DIVISION)
    assert {pt: {r["component_id"] for r in rows} for pt, rows in pool.items()} == expected


@pytest.mark.parametrize(("cid", "variant"), [
    ("src_4420", "ratio_colon_form"),
    ("src_4421", "word_context_form"),
    ("src_4427", "linear_relation_form"),
    ("src_4438", "multiple_form"),
    ("src_4512", "ratio_colon_form"),
])
def test_division_printed_ratio_agrees_with_the_generated_point(cid, variant):
    import re
    from core.checkers.coordinate_pair_checker import parse_coordinate_pair_answer

    skill = import_module(f"skills.{DIVISION}")
    for seed in range(32):
        q = skill.generate(component_id=cid, seed=seed)
        meta = q["metadata"]
        assert meta["template_variant"] == variant
        stem = q["question_text"]
        ratio = {
            "ratio_colon_form": r"\\overline\{[A-Z]{2}\}:\\overline\{[A-Z]{2}\}=(\d+):(\d+)",
            "word_context_form": r"距離的 \$(\d+)\$ 倍",
            "linear_relation_form": r"(\d*)\\overline\{[A-Z]{2}\}=(\d*)\\overline\{[A-Z]{2}\}",
            "multiple_form": r"\\overline\{[A-Z]{2}\}=(\d+)\\overline\{[A-Z]{2}\}",
        }[variant]
        groups = re.search(ratio, stem)
        assert groups is not None, stem
        values = tuple(int(value or "1") for value in groups.groups())
        m,n = values if variant == "ratio_colon_form" else (
            tuple(reversed(values)) if variant == "linear_relation_form" else (values[0],1)
        )
        a,b = (meta["generation_coords"][k] for k in ("A","B"))
        expected = tuple((n*Fraction(str(x)) + m*Fraction(str(y))) / (m+n) for x,y in zip(a,b))
        answer = q["correct_answer"]
        if cid == "src_4512":
            answer = next(c["text"] for c in q["choices"] if c["label"] == answer)
        assert parse_coordinate_pair_answer(answer) == expected
