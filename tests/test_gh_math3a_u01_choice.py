from core.math3a_u01_source_gate import (
    MULTI_SKILL, MULTI_TYPE, grade_reviewed_math3a_u01_multiselect, is_reviewed_math3a_u01_multiselect,
)


def test_choice_uses_order_independent_exact_set_and_requires_active_advanced_route():
    picks=[{"label": label, "text": label} for label in "ABCD"]
    for cid in ("src_2101346","src_2101352"):
        current={"component_id":cid,"presentation_mode":"multi_choice","answer_type":"multi_choice",
                 "problem_type_id":MULTI_TYPE,"mastery_problem_type_id":MULTI_TYPE,
                 "correct_answer":["A","C"],"choices":picks}
        routes={MULTI_TYPE:("advanced",[cid])}
        assert is_reviewed_math3a_u01_multiselect(MULTI_SKILL,current)
        assert not is_reviewed_math3a_u01_multiselect("gh_GeneralizedAngle",current)
        for right in (["C","A"],"A,C","C，A"):
            assert grade_reviewed_math3a_u01_multiselect(right,current,routes)
        for wrong in (["A"],["A","A","C"],["A","C","B"],"",{"A":1},"AC"):
            assert grade_reviewed_math3a_u01_multiselect(wrong,current,routes) is False
        assert grade_reviewed_math3a_u01_multiselect(["A","C"],current,{}) is None
        assert grade_reviewed_math3a_u01_multiselect(["A","C"],{**current,"problem_type_id":"other"},routes) is None
