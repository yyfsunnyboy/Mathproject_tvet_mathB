"""Actual staged practice API and exact solution coverage for Math B1 3-2."""
from importlib import import_module
from fractions import Fraction

import pytest

from core.b1_worked_solution import SKILLS, b1_worked_solution
from _practice_served_question import stored_question


MODULES = {sid: import_module(f"skills.{sid}") for sid in SKILLS}
CASES = [(sid, spec["component_id"]) for sid, module in MODULES.items()
         for spec in module.GENERATOR_SPECS]


def test_worked_steps_cover_all_generator_families_and_synthetic_rows():
    assert len(CASES) == 43
    for sid, source in CASES:
        for seed in range(20):
            q = MODULES[sid].generate(component_id=source, seed=seed)
            solution = b1_worked_solution(q)
            assert solution and len(solution["steps"]) >= 2, (source, seed, q.get("question_text"))
            assert all(step.count("$") % 2 == 0 for step in solution["steps"])
            if table := solution.get("table"):
                coeffs, products, sums = [list(map(Fraction, row)) for row in table["rows"]]
                root = Fraction(table["root"])
                assert products == [0] + [root * v for v in sums[:-1]]
                assert sums == [a + b for a, b in zip(coeffs, products)]
                expected = q["correct_answer"]
                if isinstance(expected, dict):
                    answer = expected["part_1"]
                else:
                    answer = next(opt.get("value", opt["text"]) for opt in q["choices"] if opt["label"] == expected)
                assert sums[-1] == Fraction(answer)


@pytest.fixture
def student(tmp_path, monkeypatch):
    from app import create_app
    from config import Config
    from models import User, SkillInfo, SkillCurriculum, db
    from werkzeug.security import generate_password_hash
    path = tmp_path / "b1-worked.db"
    uri = "sqlite:///" + path.as_posix()
    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", uri)
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI", uri)
    monkeypatch.setenv("SEED_DB_ONLY", "1")
    monkeypatch.setenv("SECRET_KEY", "v3-b1-worked-solution-isolated-test-key")
    app = create_app(production=True)
    app.config.update(TESTING=True, SESSION_COOKIE_SECURE=False)
    with app.app_context():
        db.session.add(User(username="b1_solution_qa", password_hash=generate_password_hash("scratch-only"),
                            role="student", curriculum_code="vocational"))
        for sid in SKILLS:
            db.session.add(SkillInfo(skill_id=sid, skill_en_name=sid, skill_ch_name=sid, category="3-2",
                                     description="test", gemini_prompt="test", is_active=True))
            db.session.add(SkillCurriculum(skill_id=sid,curriculum="vocational",grade=10,volume="數學B1",
                                           chapter="3 多項式的運算",section="3-2 餘式定理與因式定理",display_order=1))
        db.session.commit()
    client = app.test_client()
    assert client.post("/login", data={"username":"b1_solution_qa","password":"scratch-only"}).status_code == 302
    return client


def test_served_question_and_attempt_only_feedback(student):
    for sid in SKILLS:
        for seen_sid, source in CASES:
            if seen_sid != sid:
                continue
            response = student.get("/get_next_question", query_string={"skill":sid,"component_id":source,"level":1,"gen_seed":19})
            q = response.get_json()
            assert response.status_code == 200 and q.get("component_id") == source, (source, response.status_code, q)
            assert "worked_solution" not in q and "correct_answer" not in q
            trusted = stored_question(q)
            assert trusted.get("worked_solution"), (source, q.get("question_text"))
            expected = trusted["correct_answer"]
            body = {"skill_id":sid,"question_uid":q["question_uid"],"question_text_hash":q["question_text_hash"],
                    "problem_type_id":q["problem_type_id"]}
            if isinstance(expected,dict):
                wrong = {k: ("否" if v == "是" else "是" if v == "否" else "f(9999)" if str(v).startswith("f(") else "9999")
                         for k,v in expected.items()}
            else:
                wrong = next(c["label"] for c in q["choices"] if c["label"] != expected)
            wrong_reply = student.post("/check_answer",json={**body,"answer":wrong}).get_json()
            assert wrong_reply.get("correct") is False and wrong_reply["worked_solution"]["diagnostic"], (source,wrong_reply)
            correct_reply = student.post("/check_answer",json={**body,"answer":expected}).get_json()
            assert correct_reply.get("correct") is True, (source,correct_reply)
            assert correct_reply["worked_solution"]["steps"] == wrong_reply["worked_solution"]["steps"], source
