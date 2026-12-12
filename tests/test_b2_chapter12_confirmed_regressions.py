"""Verification for learner-facing B2 Chapters 1 and 2 fixes (isolated)."""

from importlib import import_module
from pathlib import Path
import re

import pytest


def skill(name):
    return import_module(f"skills.vh_數學B2_{name}")


def item(name, example, seed=7):
    return skill(name).generate(component_id=f"src_{example}", seed=seed)


def option_text(question):
    return next(c["text"] for c in question["choices"] if c["label"] == question["correct_answer"])


@pytest.mark.parametrize("seed", [0, 7, 15])
def test_11567_keeps_pictured_triangles_distinct_and_grades_both(seed):
    name = "TrigonometricFunctionsOfAcuteAngles"
    question = item(name, 11567, seed)
    expected = {"sin_1":"sqrt(6)/3", "cos_1":"sqrt(3)/3", "tan_1":"sqrt(2)",
                "sin_2":"8/17", "cos_2":"15/17", "tan_2":"8/15"}
    assert "兩個直角三角形" in question["question_text"]
    assert question["visual_spec"]["required"]
    assert skill(name).check(expected, question["correct_answer"], question)
    assert not skill(name).check({**expected, "sin_1":"8/17"}, question["correct_answer"], question)


@pytest.mark.parametrize("seed,hour", [(0,12),(5,1),(19,1)])
def test_11615_exact_clock_digit_not_between_digits(seed, hour):
    assert option_text(item("CoterminalAngles", 11615, seed)) == f"分針正好指在數字 {hour}"


@pytest.mark.parametrize("example", [11611,11612,11621])
def test_identification_has_native_unambiguous_choices(example):
    name = "CoterminalAngles"
    for seed in range(20):
        question = item(name, example, seed)
        choices = question["choices"]
        assert question["presentation_mode"] == "single_choice" and len(choices) == 4
        assert len({v["text"] for v in choices}) == 4
        accepted = [v["label"] for v in choices if skill(name).check(v["label"], question["answer"], question)]
        assert accepted == [question["correct_answer"]]


@pytest.mark.parametrize("example,expected", [(11606,("(1) 弧度","(2) 度")),
                                                (11617,("(1) 弧度","(2) 弧度")),
                                                (11618,("(1) 度","(2) 度","(3) 度"))])
def test_student_finalizer_preserves_correct_conversion_labels(example, expected):
    from core.routes.practice import _finalize_practice_question_api_fields
    name = "AngleMeasurementAndConversion"
    result = _finalize_practice_question_api_fields(item(name, example), skill_id=skill(name).SKILL_ID)
    assert tuple(p["display_label"] for p in result["answer_contract"]["parts"]) == expected


def test_other_stem_labels_and_mathematical_answers():
    clock = item("CoterminalAngles", 11613)
    labels = [x["display_label"] for x in clock["answer_contract"]["parts"]]
    assert labels == ["(1) 最小正同界角", "(1) 最大負同界角", "(2) 最小正同界角", "(2) 最大負同界角"]
    projection = item("SubSection_1_3_6", 11654)
    assert "等高的最右端出發" in projection["question_text"]
    assert projection["correct_answer"] == "25*sqrt(3) + 100"
    quadrant = item("SubSection_1_3_4", 11630)
    for response in ("第三象限", "第3象限", "3"):
        assert skill("SubSection_1_3_4").check(response, quadrant["correct_answer"], quadrant)
    assert not skill("SubSection_1_3_4").check("第四象限", quadrant["correct_answer"], quadrant)
    calculator = item("CalculatingFunctionValuesUsingCalculator", 11673)
    assert "後第 6 位" in calculator["question_text"]
    assert skill("CalculatingFunctionValuesUsingCalculator").check(
        {"part_1":"-0.694658","part_2":"0.094821"}, calculator["correct_answer"], calculator)
    graph = item("SubSection_1_4_4", 11659)
    assert [p["display_label"] for p in graph["answer_contract"]["parts"]] == ["週期","最大值","最小值"]
    assert graph["visual_response_contract"]["auto_grade_drawing"] is False
    river = item("SubSection_2_2_5", 11695)
    assert "AC 沿河岸，AB 垂直河岸" in river["question_text"]
    assert river["correct_answer"] == {"AC":"200", "BC":"200*sqrt(3)", "AB":"200*sqrt(2)"}


@pytest.mark.parametrize("source,new,old", [
    *((n,"SubSection_1_4_4","SubSection_1_4_3") for n in range(11655,11663)),
    (11671,"SubSection_1_4_3","SubSection_1_4_4"),
    (11673,"CalculatingFunctionValuesUsingCalculator","SubSection_1_4_4"),
    (11697,"SubSection_2_2_3","SubSection_2_2_5"),
])
def test_source_routes_only_to_its_updated_owner(source, new, old):
    assert item(new,source)["skill_id"] == skill(new).SKILL_ID
    assert f"src_{source}" not in skill(old).GENERATOR_KEYS
    with pytest.raises(RuntimeError,match="unknown_component_id"):
        item(old,source)


@pytest.mark.parametrize("name,denominator", [
    ("AngleMeasurementAndConversion",2),("CoterminalAngles",3),("FundamentalTrigonometricIdentities",5),
    ("SubSection_1_3_4",4),("SubSection_1_4_3",1),("SubSection_1_4_4",7),
    ("CalculatingFunctionValuesUsingCalculator",1),("SubSection_2_2_3",11),("SubSection_2_2_4",3),("SubSection_2_2_5",2),
])
def test_registry_and_emitted_types_match_one_answer_mode(name,denominator):
    from core.b2_mastery_taxonomy import apply_b2_mastery_specs
    from core.practice_type_mastery import list_required_problem_types
    m = skill(name)
    assert len(list_required_problem_types(m.SKILL_ID)) == denominator
    modes = {}
    for spec in apply_b2_mastery_specs(m.SKILL_ID, m.GENERATOR_SPECS):
        q = m.generate(component_id=spec["component_id"], seed=7)
        assert q["problem_type_id"] == spec["problem_type_id"]
        mode = bool(q.get("choices"))
        assert modes.setdefault(q["problem_type_id"], mode) == mode


def test_student_http_grades_shown_figure_and_native_option(tmp_path, monkeypatch):
    from app import create_app
    from config import Config
    from models import SkillInfo, User, db

    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", f"sqlite:///{tmp_path / 'b2-ch12-test.db'}")
    app = create_app()
    app.config.update(TESTING=True)
    cases = (
        ("TrigonometricFunctionsOfAcuteAngles",11567,
         {"sin_1":"sqrt(6)/3", "cos_1":"sqrt(3)/3", "tan_1":"sqrt(2)",
          "sin_2":"8/17", "cos_2":"15/17", "tan_2":"8/15"}),
        ("CoterminalAngles",11612,None),
    )
    with app.app_context():
        user = User(username="b2_ch12_regression", password_hash="x", role="student", curriculum_code="vocational")
        db.session.add(user)
        for suffix,_,_ in cases:
            sid=skill(suffix).SKILL_ID
            db.session.add(SkillInfo(skill_id=sid, skill_en_name=sid, skill_ch_name=sid, category="第一章",
                                     description="fixture", gemini_prompt="fixture", is_active=True))
        db.session.flush()
        user_id=user.id
        db.session.commit()

    client=app.test_client()
    with client.session_transaction() as session:
        session.update(_user_id=str(user_id), _fresh=True)
    for suffix,n,manual in cases:
        cid=f"src_{n}"
        sid=skill(suffix).SKILL_ID
        response=client.get("/get_next_question",query_string={"skill":sid,"component_id":cid,"level":1,"gen_seed":7})
        payload=response.get_json()
        assert response.status_code==200 and payload["component_id"]==cid
        assert "correct_answer" not in payload
        expected=manual or item(suffix,n)["correct_answer"]
        body={"skill_id":sid,"question_uid":payload["question_uid"],
              "problem_type_id":payload["problem_type_id"],"answer":expected}
        if isinstance(expected,dict):
            body["answers"]=expected
        grade=client.post("/check_answer", json=body)
        assert grade.status_code==200 and grade.get_json()["correct"], grade.get_json()


@pytest.mark.parametrize("eid, precisions", [(11561, [9, 8]), (11571, [8, 8])])
def test_calculator_items_show_their_checker_rounding_precision(eid, precisions):
    q = item("CalculatingFunctionValuesUsingCalculator", eid)
    parts = q["answer_contract"]["parts"]
    assert [p["precision"] for p in parts] == precisions
    for precision in set(precisions):
        assert f"小數點後第 {precision} 位" in q["question_text"]
