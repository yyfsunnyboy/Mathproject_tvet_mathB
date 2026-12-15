import pytest

from core.checkers.expression_equivalence_checker import check_expression_equivalence_answer


@pytest.mark.parametrize("answer", [
    "10^{log(0.17)}", r"10^{\log\left(0.17\right)}",
    r"10^{\log \frac{17}{100}}", "10^(log(.170))", "10^{log(34/200)}",
])
def test_common_log_power_accepts_keyboard_and_exact_fraction(answer):
    assert check_expression_equivalence_answer(answer, r"10^{\log 17/100}")


@pytest.mark.parametrize("answer", [
    "0.17", "10^{log(0.71)}", "10^{ln(0.17)}", "2^{log(0.17)}",
    "10^{log(0.17)}+0", "10^{log(-0.17)}", "10^{log(0.17,10)}",
])
def test_common_log_power_preserves_textbook_form_and_value(answer):
    assert not check_expression_equivalence_answer(answer, r"10^{\log 17/100}")


def test_common_log_keyboard_passes_real_student_route(tmp_path, monkeypatch):
    import re
    from decimal import Decimal
    from fractions import Fraction

    from _practice_served_question import stored_question
    from app import create_app
    from config import Config
    from models import SkillCurriculum, SkillInfo, User, db

    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", f"sqlite:///{(tmp_path / 'log.db').as_posix()}")
    monkeypatch.setenv("SEED_DB_ONLY", "1")
    monkeypatch.setenv("SECRET_KEY", "isolated-unit4-keyboard-test-key-0123456789")
    app = create_app(production=True)
    app.config.update(TESTING=True, SESSION_COOKIE_SECURE=False)
    skill = "gh_CommonLogarithms"
    with app.app_context():
        user = User(username="log_keyboard_student", password_hash="unused", role="student",
                    curriculum_code="general")
        db.session.add(user)
        db.session.add(SkillInfo(skill_id=skill, skill_en_name=skill, skill_ch_name=skill, category="test",
                                 description="test", gemini_prompt="test", is_active=True))
        db.session.add(SkillCurriculum(skill_id=skill, curriculum="general", grade=1, volume="數學1",
                                       chapter="單元4 科學記號與常用對數", section="4.科學記號與常用對數",
                                       display_order=1))
        db.session.commit()
        user_id = user.id

    client = app.test_client()
    with client.session_transaction() as state:
        state.update(_user_id=str(user_id), _fresh=True, current_curriculum="general")
    response = client.get("/get_next_question", query_string={
        "skill": skill, "component_id": "src_12390", "level": 1, "gen_seed": 27,
    })
    q = response.get_json()
    assert response.status_code == 200 and q["component_id"] == "src_12390", q
    assert "correct_answer" not in q
    canonical = stored_question(q)["correct_answer"]
    assert isinstance(canonical, dict)
    answers = dict(canonical)
    key, form = next((key, value) for key, value in canonical.items() if r"\log" in str(value))
    match = re.fullmatch(r"10\^\{\\log\s+([^{}]+)\}", form)
    assert match
    value = Fraction(match.group(1))
    display = str(Decimal(value.numerator) / Decimal(value.denominator))
    answers[key] = f"10^{{log({display})}}"
    grade = client.post("/check_answer", json={
        "skill_id": skill, "question_uid": q["question_uid"], "answers": answers,
    })
    assert grade.status_code == 200 and grade.get_json()["correct"] is True, grade.get_json()
