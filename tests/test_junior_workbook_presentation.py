"""Presentation normalization keeps source identity and grading intact."""
from core.junior_workbook_presentation import normalize_workbook_presentation

SKILL="jh_\u6578\u5b782\u4e0a_Test"


def test_rectangle_dimensions_worded_without_assuming_long_side():
    q={"skill_id":SKILL,"problem_type_id":"junior_kx_wb_2up_21_b01",
       "question_text":"\u9577\u65b9\u5f62\u7684\u9577\u70ba 5\u3001\u5bec\u70ba 7\u3002",
       "correct_answer":{"area":"35","side":"sqrt(35)"},"answer_contract":{"parts":[{"key":"area"},{"key":"side"}]}}
    p=normalize_workbook_presentation(q)
    assert "\u5169\u908a\u9577\u70ba 5\u30017" in p["question_text"]
    assert p["correct_answer"]==q["correct_answer"] and p["answer_contract"]==q["answer_contract"]
    assert p["problem_type_id"]==q["problem_type_id"]
    assert normalize_workbook_presentation(dict(q,skill_id="jh_\u6578\u5b781\u4e0b_Test"))["question_text"]==q["question_text"]


def test_readonly_given_table_is_validated_and_does_not_alter_answer():
    rows=[["2.0","4.00"],["2.1","4.41"],["2.2","4.84"],["2.3","5.29"]]
    q={"skill_id":SKILL,"problem_type_id":"junior_kx_wb_2up_21_b04",
       "question_text":"Given x2", "image_base64":"old-diagram",
       "visual_spec":{"kind":"image"},"metadata":{"givens":{"table_header":["x","x^2"],"table_rows":rows}},
       "answer_contract":{"parts":[{"key":"part_1"}]},"correct_answer":{"part_1":"2.2"}}
    p=normalize_workbook_presentation(q)
    assert p["table_data"]["rows"]==rows and p["table_data"]["interaction_mode"]=="readonly"
    assert p["table_data"]["blank_cells"]==[] and "image_base64" not in p
    assert p["correct_answer"]==q["correct_answer"] and p["answer_contract"]==q["answer_contract"]
    invalid=dict(q,metadata={"givens":{"table_header":["x","x^2"],"table_rows":rows[:-1]+[["2.3","5.30"]]}})
    assert normalize_workbook_presentation(invalid)==invalid


def test_only_explicit_reviewed_choice_galleries_flagged():
    q={"skill_id":SKILL,"problem_type_id":"junior_kx_wb_2up_23_b01","image_base64":"data:image/svg+xml;base64,AA==",
       "visual_spec":{"kind":"image"},"correct_answer":"B"}
    assert normalize_workbook_presentation(q)["visual_spec"]["choice_panels"] is True
    assert normalize_workbook_presentation(dict(q,problem_type_id="junior_kx_wb_2up_23_b02"))["visual_spec"]==q["visual_spec"]

def test_chapter3_polynomial_superscripts_are_display_only():
    q={"skill_id":SKILL,"problem_type_id":"junior_kx_wb_2up_31_b07a",
        "question_text":r"x^2 + (x+?)^3 + \(x^4\)","choices":[{"label":"A","text":"x^2"}],
        "correct_answer":{"part_1":"x^2"},"answer_contract":{"parts":[{"key":"part_1"}]}}
    p=normalize_workbook_presentation(q)
    assert p["question_text"]==r"x"+"\u00b2"+r" + (x+?)"+"\u00b3"+r" + \(x^4\)"
    assert p["choices"][0]["text"]=="x\u00b2"
    assert p["correct_answer"]==q["correct_answer"] and p["answer_contract"]==q["answer_contract"]
    assert normalize_workbook_presentation(dict(q,problem_type_id="junior_kx_wb_2up_21_b01"))["question_text"]==q["question_text"]


def test_cross_factorization_accepts_normal_notation_without_expanding():
    from core.checkers.expression_equivalence_checker import check_expression_equivalence_answer as check
    a={"required_form":"fully_factorized"}
    assert check("(x-4)(x+5)","(x-4)*(x+5)",answer_contract=a)
    assert check("(x+5)(x-4)","(x-4)*(x+5)",answer_contract=a)
    assert not check("x^2+x-20","(x-4)*(x+5)",answer_contract=a)
