from core.checkers.solution_set_checker import check_solution_set_answer
from core.ai_conversation_context import normalize_suggested_questions


def test_mixed_numbers_are_exact_set_members():
    contract={"solution_members":"exact_rational"}
    expected="-5/2,-10/3,-66"
    assert check_solution_set_answer("-2.5,-3 1/3,-66", expected, answer_contract=contract)
    assert check_solution_set_answer(r"-2.5,-3\frac{1}{3},-66", expected, answer_contract=contract)
    assert not check_solution_set_answer("-2.5,-31/3,-66", expected, answer_contract=contract)
    assert not check_solution_set_answer("-2.5,-3 2/3,-66", expected, answer_contract=contract)


def test_no_internal_field_names_in_suggested_questions():
    prompts=normalize_suggested_questions(
        ["我寫的 'part_1': '' 對嗎？"], question_text="計算",
        student_work="{'part_1': '', 'part_2': ''}", ai_reply="先計算括號。")
    assert len(prompts)==3
    assert all("part_" not in item for item in prompts)


def test_replaced_legacy_card_is_hidden_only_when_reviewed_replacement_is_complete(monkeypatch):
    from core import junior_kangxuan_11_runtime as runtime
    from core.junior_kangxuan_33_candidate import SCOPE, SKILLS
    legacy="jh_數學1上_ApplicationProblems_v2"
    rows=[{"skill_id":s,"section":SCOPE[3]} for s in (*SKILLS,legacy)]
    monkeypatch.setattr(runtime,"catalog",lambda _: {})
    assert runtime.filter_replaced_dashboard_cards(rows,*SCOPE[:3]) == rows
    monkeypatch.setattr(runtime,"catalog",lambda _: {s:{"skill_id":s,"graded":True} for s in SKILLS})
    assert runtime.filter_replaced_dashboard_cards(rows,*SCOPE[:3]) == rows[:-1]
    assert runtime.filter_replaced_dashboard_cards(rows,"vocational",*SCOPE[1:3]) == rows


def test_geometry_corner_label_is_adjusted_only_in_student_payload():
    from core.junior_kangxuan_33_candidate import generate, skill_for
    from core.practice_student_payload import student_question_payload
    q=generate(9,7)
    q["skill_id"]=skill_for(9)
    original=next(p for p in q["visual_spec"]["points"] if p.get("label")=="F")
    out=student_question_payload(q)
    point=next(p for p in out["visual_spec"]["points"] if p.get("label")=="F")
    assert point["label_offset_px"]==[-7,4]
    assert (point["x"],point["y"])==(original["x"],original["y"])
    assert "label_offset_px" not in original
