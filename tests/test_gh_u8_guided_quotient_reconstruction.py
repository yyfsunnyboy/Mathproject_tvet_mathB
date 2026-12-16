import re
from fractions import Fraction

import sympy
from flask import Flask

from core.general_high_practice_policy import general_high_stage_routes
from skills import gh_RemainderTheorem as skill

SID = "gh_RemainderTheorem"
MASTERY = "lesson_12539_guided_quotient_reconstruction"
COMPONENT = "src_12539_reconstruction"


def independently_solve(text):
    groups = re.findall(r"\\\((.*?)\\\)",text)
    q, remainder, f1, f2 = groups[1:5]
    xvar = sympy.Symbol("x")

    def evaluate(expr, n):
        return Fraction(sympy.sympify(expr.replace(")(", ")*(").replace("x(", "x*(").replace(")x", ")*x"), locals={"x":xvar}, evaluate=True).subs(xvar,n))

    c,fc = map(int,re.fullmatch(r"f\((-?\d+)\)=(-?\d+)",f1).groups())
    d,fd = map(int,re.fullmatch(r"f\((-?\d+)\)=(-?\d+)",f2).groups())
    remainder = re.sub(r"(\d)x",r"\1*x",remainder)
    qc,qd = ((value-evaluate(remainder,n))/evaluate(q,n) for n,value in ((c,fc),(d,fd)))
    a = (qd-qc)/(d-c)
    return {f"part_{i}":str(v) for i,v in enumerate((qc,qd,a,qc-a*c),1)}


def test_distinct_staged_route_and_seeded_answers():
    with Flask(__name__).test_request_context():
        routes = general_high_stage_routes(SID)
        assert routes[MASTERY] == ("advanced",(COMPONENT,))
        assert routes["worksheet_src_12548_slot"] == ("assessment",("src_12548",))
        assert routes["lesson_12539_solve_remainder_from_conditions"] == ("advanced",("src_12539","src_12542"))
    for seed in range(32):
        q = skill.generate(seed=seed,component_id=COMPONENT)
        assert independently_solve(q["question_text"]) == q["correct_answer"]


def test_auth_student_must_solve_guided_fields_before_mastery(tmp_path,monkeypatch):
    from _practice_served_question import stored_question
    from app import create_app
    from config import Config
    from models import SkillCurriculum, SkillInfo, User, db

    monkeypatch.setattr(Config,"SQLALCHEMY_DATABASE_URI",f"sqlite:///{(tmp_path/'u8.db').as_posix()}")
    monkeypatch.setenv("SEED_DB_ONLY","1")
    monkeypatch.setenv("SECRET_KEY","isolated-u8-student-route-key-0123456789")
    app=create_app(production=True)
    app.config.update(TESTING=True,SESSION_COOKIE_SECURE=False)
    with app.app_context():
        user=User(username="reconstruction_test",password_hash="unused",role="student",curriculum_code="general")
        db.session.add(user)
        db.session.add(SkillInfo(skill_id=SID,skill_en_name=SID,skill_ch_name=SID,category="test",description="test",gemini_prompt="test",is_active=True))
        db.session.add(SkillCurriculum(skill_id=SID,curriculum="general",grade=1,volume="數學1",chapter="單元8 多項式除法原理",section="8.多項式除法原理",display_order=1))
        db.session.commit()
        user_id=user.id
    client=app.test_client()
    with client.session_transaction() as state:
        state.update(_user_id=str(user_id),_fresh=True,current_curriculum="general")
    for _ in range(4):
        result=client.get("/get_next_question",query_string={"skill":SID,"mode":"type_rotation","level":1})
        q=result.get_json()
        assert result.status_code==200, q
        canonical=stored_question(q)["correct_answer"]

        def submit(answers):
            return client.post("/check_answer",json={"skill_id":SID,"question_uid":q["question_uid"],"answers":answers}).get_json()

        if q["mastery_problem_type_id"] == MASTERY:
            assert q["practice_stage"]=="advanced" and "correct_answer" not in q
            assert independently_solve(q["question_text"])==canonical
            assert not submit({**canonical,"part_1":str(int(canonical["part_1"])+1)})["correct"]
            assert submit(canonical)["correct"]
            break
        assert submit(canonical)["correct"]
    else:
        raise AssertionError("guided teaching question not served after exhausting earlier learning routes")
