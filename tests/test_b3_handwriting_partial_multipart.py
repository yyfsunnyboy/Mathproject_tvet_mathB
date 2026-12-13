"""Regression: clearly numbered OCR lines survive omitted B3 subquestions."""
from dataclasses import replace

import pytest

from core.handwriting_ai_check import (
    HandwritingCheckContext,
    build_handwriting_check_response,
    normalize_multi_part_handwriting_answer,
)


CTX = HandwritingCheckContext(
    question_uid="b3-src-11896",
    skill_id="vh_\u6578\u5b78B3_SubSection_1_1_1",
    question_text="Find the first three terms of each sequence.",
    problem_type_id="sequence_terms_from_formula",
    answer_type="multi_part",
    correct_answer={"(1)": "3, 5, 7", "(2)": "2, 5, 10", "(3)": "5, 7, 11"},
)
PARTIAL = {"(1)": "3, 5, 7", "(2)": "2, 5, 10", "(3)": ""}


@pytest.mark.parametrize("recognized", [
    {"(1)": "3, 5, 7\n(2) 2, 5, 10", "(2)": "", "(3)": ""},
    {"(1)": "(1) 3, 5, 7\n(2) 2, 5, 10"},
    {"\uff08\uff11\uff09": "3, 5, 7\n\uff08\uff12\uff09 2, 5, 10"},
    r'{"(1)":"3, 5, 7\n(2) 2, 5, 10","(2)":"","(3)":""}',
    "(1) 3, 5, 7\n(2) 2, 5, 10",
    r"(1) 3, 5, 7\n(2) 2, 5, 10",
])
def test_partial_ocr_keeps_correct_parts_and_only_third_missing(recognized):
    def must_not_grade(*_args, **_kwargs):
        pytest.fail("incomplete OCR must not be graded")

    response = build_handwriting_check_response(
        image_base64="data:image/png;base64,ink",
        ctx=CTX,
        ai_result={"mode": "final_answer_only", "recognized_answer": recognized, "confidence": 0.99},
        checker=must_not_grade,
    )
    assert response["normalized_answer"] == PARTIAL
    assert response["completion_state"] == "in_progress"
    assert not response["should_record_attempt"]


def test_compatible_numbered_alternate_transcript_upgrades_partial_mapping():
    response = build_handwriting_check_response(
        image_base64="data:image/png;base64,ink",
        ctx=CTX,
        ai_result={"mode": "final_answer_only", "recognized_answer": {"(1)": "3, 5, 7"},
                   "recognized_latex": "(1) 3, 5, 7\n(2) 2, 5, 10", "confidence": 0.99},
    )
    assert response["normalized_answer"] == PARTIAL
    assert not response["should_record_attempt"]


def test_conflicting_structured_part_is_not_overwritten_by_bulk_ocr():
    raw = {"(1)": "3, 5, 7\n(2) 2, 5, 10", "(2)": "8, 9, 10"}
    assert normalize_multi_part_handwriting_answer(raw, CTX)["(2)"] == "8, 9, 10"


def test_coordinates_and_inline_integer_parens_are_not_subquestion_labels():
    coords = replace(CTX, correct_answer={"(1)": "(1, 2)", "(2)": "(2, 5)", "(3)": "(3, 7)"})
    raw = {"(1)": "(1, 2)\n(2, 5)", "(2)": "2(2) + 1"}
    assert normalize_multi_part_handwriting_answer(raw, coords) == {
        "(1)": "(1, 2)\n(2, 5)", "(2)": "2(2) + 1", "(3)": "",
    }


def test_completed_mapping_still_uses_deterministic_checker():
    completed = "(1) 3, 5, 7\n(2) 2, 5, 10\n(3) 5, 7, 11"
    response = build_handwriting_check_response(
        image_base64="data:image/png;base64,ink",
        ctx=CTX,
        ai_result={"mode": "final_answer_only", "recognized_answer": completed, "confidence": 0.99},
        checker=lambda answer, expected, **_: answer == expected,
    )
    assert response["normalized_answer"] == CTX.correct_answer
    assert response["is_correct"]
    assert response["should_record_attempt"]
