"""Compatibility across all three B1 chapters' numbered OCR policies."""

import pytest

from core.handwriting_ai_check import (
    HandwritingCheckContext,
    normalize_multi_part_handwriting_answer,
)


@pytest.mark.parametrize("suffix", ("MidpointCoordinates", "PointSlopeForm", "RationalEquation"))
@pytest.mark.parametrize("transcript", ("（１） (2,3) （２） 4", "① (2,3) ② 4", "(1)(2,3)(2)4"))
def test_b1_chapter_numbering_preserves_parenthesized_coordinates(suffix, transcript):
    ctx = HandwritingCheckContext(
        skill_id=f"vh_數學B1_{suffix}",
        answer_type="multi_part",
        correct_answer={"part_1": "(2,3)", "part_2": "4"},
    )
    assert normalize_multi_part_handwriting_answer(transcript, ctx) == {"part_1": "(2,3)", "part_2": "4"}


@pytest.mark.parametrize("suffix", ("MidpointCoordinates", "RationalEquation"))
def test_b1_duplicate_number_does_not_supply_a_complete_answer(suffix):
    ctx = HandwritingCheckContext(
        skill_id=f"vh_數學B1_{suffix}",
        answer_type="multi_part",
        correct_answer={"part_1": "2", "part_2": "4"},
    )
    verdict = normalize_multi_part_handwriting_answer("(1) 0 (1) 2 (2) 4", ctx)
    assert not all(verdict.values())
