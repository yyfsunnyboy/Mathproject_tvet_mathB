"""Regression tests for grouped circle fields using deterministic OCR fixtures."""
from importlib import import_module

import pytest

from core.handwriting_ai_check import HandwritingCheckContext, build_handwriting_check_response


@pytest.fixture
def circle_context():
    # The independent results follow from x²+y²=25, (x-3)²+(y+4)²=9,
    # and 9(x-4)²+9y²=4, respectively.
    sid = "vh_數學B2_SubSection_4_1_1"
    q = import_module("skills." + sid).generate(component_id="src_11826", seed=0)
    return HandwritingCheckContext(
        skill_id=sid, question_text=q["question_text"],
        answer_type=q["answer_type"], correct_answer=q["correct_answer"],
        answer_contract=q["answer_contract"], checker=q["checker"],
        equivalence=q["equivalence_type"],
    )


def check_transcript(ctx, transcription):
    return build_handwriting_check_response(
        image_base64="data:image/png;base64,fake-test-image",
        ctx=ctx,
        ai_result={"mode": "final_answer_only", "confidence": 0.99,
                   "recognized_answer": transcription},
    )


@pytest.mark.parametrize("transcription", [
    "（２）半徑：3；圓心：(3,-4)（１）圓心：(0,0) 半徑：5（３）(4,0)，2/3",
    "（1）(0,0),5\n（2）(3,-4),3\n（3）(4,0),2/(3)",
    {
        "（１）": {"圓心": "(0,0)", "半徑": "5"},
        "（２）": {"半徑": "3", "圓心": "(3,-4)"},
        "（３）": {"半徑": "2/3", "圓心": "(4,0)"},
    },
    {
        "（１）圓心": "(0,0)", "（１）半徑": "5",
        "（２）圓心": "(3,-4)", "（２）半徑": "3",
        "（３）圓心": "(4,0)", "（３）半徑": "2/3",
    },
])
def test_number_and_field_name_are_preserved(circle_context, transcription):
    result = check_transcript(circle_context, transcription)
    assert result["normalized_answer"]["(2)圓心"] == "(3,-4)"
    assert result["normalized_answer"]["(2)半徑"] == "3"
    assert result["is_correct"] is True


@pytest.mark.parametrize("transcription", [
    "（2）半徑：3；圓心：(3,-4)（3）(4,0)，2/3",
    {"（２）": {"半徑": "3", "圓心": "(3,-4)"}, "（３）": "(4,0)，2/3"},
])
def test_missing_first_group_does_not_shift_later_answers(circle_context, transcription):
    result = check_transcript(circle_context, transcription)
    answers = result["normalized_answer"]
    assert answers["(1)圓心"] == answers["(1)半徑"] == ""
    assert answers["(2)圓心"] == "(3,-4)"
    assert answers["(3)半徑"] == "2/3"
    assert result["is_correct"] is False


def test_fullwidth_simple_numbering_also_maps_second_only():
    ctx = HandwritingCheckContext(
        answer_type="multi_part", correct_answer={"first": "2", "second": "3"},
    )
    from core.handwriting_ai_check import normalize_multi_part_handwriting_answer
    assert normalize_multi_part_handwriting_answer("（２）3", ctx) == {"first": "", "second": "3"}
