from importlib import import_module

from flask import Flask

from core.general_high_practice_policy import general_high_stage_routes


def test_u5_half_plane_points_and_boundary_are_separately_graded():
    from core.gencode.answer_grading import grade_answer_for_current_question

    skill = "gh_LinearInequalityInTwoVariables"
    mod = import_module(f"skills.{skill}")
    with Flask(__name__).test_request_context():
        routes = general_high_stage_routes(skill)
        keys = [v[1] for k,v in routes.items() if k.endswith("membership")]
        assert len(keys) == 2
        for component in [x for group in keys for x in group]:
            for seed in (0, 1, 2, 7):
                q = mod.generate(seed=seed, component_id=component)
                assert q["component_id"] == component
                assert "drawing" not in q["answer_type"]
                assert {"0","1"} <= set(q["correct_answer"].values())
                correct = q["correct_answer"]
                assert grade_answer_for_current_question(correct, q, skill)["correct"]
                wrong = {**correct, "part_1": str(1-int(correct["part_1"]))}
                assert not grade_answer_for_current_question(wrong, q, skill)["correct"]
        assert mod.generate(seed=0, component_id="src_12425")["answer_type"] == "drawing"


def test_u6_circle_standard_form_and_classification_have_distinct_credit():
    from core.gencode.answer_grading import grade_answer_for_current_question

    skill = "gh_GeneralFormOfACircle"
    mod = import_module(f"skills.{skill}")
    with Flask(__name__).test_request_context():
        routes = general_high_stage_routes(skill)
        assert routes["lesson_12454_circle_standard_form_required"][1] == ("src_12454",)
        assert routes["lesson_12459_circle_classification_only"][1] == ("src_12459",)
        assert "lesson_12454_analyze_general_circle" not in routes
        standard = mod.generate(seed=0, component_id="src_12454")
        classification = mod.generate(seed=0, component_id="src_12459")
        assert len(classification["answer_contract"]["parts"]) == 3
        expected = standard["correct_answer"]
        assert [expected[f"part_{i}"] for i in (1,2,3,5,6,7)] == ["-1","2","0","-1","2","-5"]
        assert grade_answer_for_current_question(expected, standard, skill)["correct"]
        wrong = {**expected, "part_3": "1"}
        assert not grade_answer_for_current_question(wrong, standard, skill)["correct"]


def test_foundational_practice_uses_student_routes(tmp_path, monkeypatch):
    from _practice_served_question import stored_question
    from app import create_app
    from config import Config
    from models import SkillCurriculum, SkillInfo, User, db

    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", f"sqlite:///{(tmp_path / 'shape.db').as_posix()}")
    monkeypatch.setenv("SEED_DB_ONLY", "1")
    monkeypatch.setenv("SECRET_KEY", "isolated-u5-u6-student-test-key-0123456789")
    app = create_app(production=True)
    app.config.update(TESTING=True, SESSION_COOKIE_SECURE=False)
    skills = (
        ("gh_LinearInequalityInTwoVariables", "單元5 直線方程式", "5.直線方程式"),
        ("gh_GeneralFormOfACircle", "單元6 圓方程式", "6.圓方程式"),
    )
    with app.app_context():
        user = User(username="foundations_test", password_hash="unused", role="student", curriculum_code="general")
        db.session.add(user)
        for sid, chapter, section in skills:
            db.session.add(SkillInfo(skill_id=sid, skill_en_name=sid, skill_ch_name=sid,
                                     category="test", description="test", gemini_prompt="test", is_active=True))
            db.session.add(SkillCurriculum(skill_id=sid, curriculum="general", grade=1, volume="數學1",
                                           chapter=chapter, section=section, display_order=1))
        db.session.commit()
        user_id=user.id
    client=app.test_client()
    with client.session_transaction() as state:
        state.update(_user_id=str(user_id), _fresh=True, current_curriculum="general")
    for sid, count in ((skills[0][0], 2), (skills[1][0], 3)):
        seen=set()
        for _ in range(count):
            response=client.get("/get_next_question",query_string={"skill":sid,"mode":"type_rotation","level":1})
            q=response.get_json()
            assert response.status_code==200, q
            assert q["practice_stage"]=="basic"
            assert "correct_answer" not in q
            seen.add(q["mastery_problem_type_id"])
            canonical=stored_question(q)["correct_answer"]
            outcome=client.post("/check_answer",json={
                "skill_id":sid, "question_uid":q["question_uid"], "answers":canonical,
            })
            assert outcome.status_code==200 and outcome.get_json()["correct"], outcome.get_json()
        assert len(seen)==count
