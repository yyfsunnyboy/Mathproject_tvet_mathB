"""Eight distinct core abilities gate remainder mastery; advanced practice is opt-in."""
from importlib import import_module

from core.practice_type_mastery import (
    get_skill_type_progress, list_required_problem_types, optional_practice_types,
)
from core.practice_type_rotation import get_practice_type_pool

SKILL = "vh_數學B1_RemainderTheorem"
CHAPTER = "3 多項式的運算"
SECTION = "3-2 餘式定理與因式定理"
CORE = {
    "remainder_theorem_state_symbolic",
    "remainder_theorem_direct_eval_written",
    "remainder_theorem_find_single_param_choice",
    "remainder_theorem_find_params_written",
    "remainder_theorem_quadratic_divisor",
    "remainder_theorem_combined_ops_choice",
    "division_algorithm_reconstruct_eval",
    "remainder_theorem_shifted_eval_written",
}


def test_remainder_core_and_optional_are_disjoint_with_all_templates_preserved():
    pool = get_practice_type_pool(SKILL)
    assert len(pool) == 16
    assert sum(map(len, pool.values())) == 28
    assert set(list_required_problem_types(SKILL)) == CORE
    extra = set(optional_practice_types(SKILL))
    assert len(extra) == 8
    assert not CORE & extra
    assert CORE | extra == set(pool)


def test_b1_other_card_targets_over_eight():
    from pathlib import Path

    skills = Path(__file__).resolve().parents[1] / "skills"
    actual = {}
    for path in skills.glob("vh_數學B1_*.py"):
        count = len(list_required_problem_types(path.stem))
        if count > 8:
            actual[path.stem.removeprefix("vh_數學B1_")] = count
    assert actual == {
        "QuadraticInequalitySolution": 11, "GeneralFormOfLinearEquation": 11,
        "PolynomialFactoring": 10, "LinearFunction": 9,
        "PolynomialArithmeticOperations": 9, "RationalEquation": 9,
    }


def test_remainder_student_card_rotation_completion_and_optional(tmp_path, monkeypatch):
    from app import create_app
    from config import Config
    from models import SkillCurriculum, SkillInfo, StudentProblemTypeMastery, TextbookExample, User, db

    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", f"sqlite:///{tmp_path / 'remainder-core.db'}")
    app = create_app()
    app.config.update(TESTING=True)
    skill = import_module("skills." + SKILL)
    optional = "remainder_theorem_high_deg_value_choice"

    with app.app_context():
        student = User(username="remainder_core", password_hash="x", role="student", curriculum_code="vocational")
        db.session.add(student)
        db.session.add(SkillInfo(skill_id=SKILL, skill_en_name=SKILL, skill_ch_name="餘式定理",
                                 category=SECTION, description="fixture", gemini_prompt="fixture", is_active=True))
        db.session.flush()
        uid = student.id
        db.session.add(SkillCurriculum(skill_id=SKILL, curriculum="vocational", grade=10, volume="數學B1",
                                       chapter=CHAPTER, section=SECTION, display_order=1))
        # A fixed-practice textbook row for an optional source must not silently
        # take precedence over the normal eight-type route.
        db.session.add(TextbookExample(id=4707, skill_id=SKILL, source_curriculum="vocational",
                                      source_volume="數學B1", source_chapter=CHAPTER, source_section=SECTION,
                                      source_description="單元綜合練習 1", problem_text="fixture", correct_answer="A"))
        db.session.commit()
        assert get_skill_type_progress(uid, SKILL)["total_types"] == 8

    client = app.test_client()
    with client.session_transaction() as sess:
        sess.update(_user_id=str(uid), _fresh=True)
    page = f"/practice/{SKILL}"
    dash_args = dict(view="curriculum", curriculum="vocational", volume="數學B1", chapter=CHAPTER)
    assert "已掌握題型 0/8" in client.get("/dashboard", query_string=dash_args).get_data(as_text=True)
    response = client.get(page).get_data(as_text=True)
    assert "已掌握題型 0/8" in response and "進階選練（8 種，不影響過關）" in response
    assert "可練習模板 28 個" in response and f"optional_type={optional}" in response
    response = client.get(page, query_string={"optional_type": optional}).get_data(as_text=True)
    assert "回到 8 種必練" in response and "選練・綜合除法求高次多項式的值（選擇）" in response

    def next_question(**extras):
        res = client.get("/get_next_question", query_string={
            "skill": SKILL, "level": 1, "gen_seed": 7, "mode": "type_rotation", **extras,
        })
        assert res.status_code == 200, res.get_json()
        return res.get_json()

    def grade(q):
        ans = skill.generate(component_id=q["component_id"], seed=7)["correct_answer"]
        res = client.post("/check_answer", json={
            "skill_id": SKILL, "question_uid": q["question_uid"],
            "problem_type_id": q["problem_type_id"], "answer": ans,
        })
        verdict = res.get_json()
        assert res.status_code == 200 and verdict["correct"] is True, verdict
        return verdict

    for pt in optional_practice_types(SKILL):
        q = next_question(optional_type=pt)
        assert q["problem_type_id"] == pt
        verdict = grade(q)
        assert verdict["mastered_types"] == 0 and verdict["total_types"] == 8
        assert not verdict["skill_complete"]
    completed = set()
    for i in range(8):
        q = next_question()
        assert q["problem_type_id"] in CORE - completed
        completed.add(q["problem_type_id"])
        verdict = grade(q)
        assert verdict["mastered_types"] == i + 1
        assert verdict["total_types"] == 8
        assert verdict["skill_complete"] is (i == 7)
    assert completed == CORE
    assert "已掌握題型 8/8" in client.get("/dashboard", query_string=dash_args).get_data(as_text=True)
    assert next_question(optional_type=optional)["problem_type_id"] == optional
    with app.app_context():
        row = StudentProblemTypeMastery.query.filter_by(user_id=uid, skill_id=SKILL, problem_type_id=optional).one()
        assert row.status == "MASTERED"  # Evidence stays, but does not count toward 8/8.


def test_optional_route_rejects_required_type(tmp_path, monkeypatch):
    from app import create_app
    from config import Config
    from models import User, db

    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", f"sqlite:///{tmp_path / 'optional-type.db'}")
    app = create_app()
    app.config.update(TESTING=True)
    with app.app_context():
        user = User(username="remainder_opt", password_hash="x", role="student", curriculum_code="vocational")
        db.session.add(user)
        db.session.commit()
        uid = user.id
    client = app.test_client()
    with client.session_transaction() as sess:
        sess.update(_user_id=str(uid), _fresh=True)
    response = client.get("/get_next_question", query_string={
        "skill": SKILL, "optional_type": "remainder_theorem_direct_eval_written",
    })
    assert response.status_code == 400
