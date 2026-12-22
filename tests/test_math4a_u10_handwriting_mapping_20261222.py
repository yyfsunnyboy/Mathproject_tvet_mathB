"""4A U10 scaling-square handwriting maps labelled coordinates and area to nine fields."""
from pathlib import Path

import pytest

from core.handwriting_ai_check import (
    HandwritingCheckContext,
    build_handwriting_check_response,
    normalize_multi_part_handwriting_answer,
)

ROOT = Path(__file__).resolve().parents[1]
KEYS = ["Pp_x", "Pp_y", "Qp_x", "Qp_y", "Rp_x", "Rp_y", "Sp_x", "Sp_y", "area"]
EXPECTED = {
    "Pp_x": "16", "Pp_y": "16",
    "Qp_x": "-16", "Qp_y": "16",
    "Rp_x": "-16", "Rp_y": "-16",
    "Sp_x": "16", "Sp_y": "-16",
    "area": "1024",
}
WRONG_AREA = {**EXPECTED, "area": "1025"}
POINTS = "P' = (16, 16), Q' = (-16, 16), R' = (-16, -16), S' = (16, -16)"

# Transcriptions returned by the production vision model on 2026-12-22.
ORIGINAL_WRONG = "(1) P' = (16, 16), Q' = (-16, 16), R' = (-16, -16), S' = (16, -16); (2) area = 1025"
ORIGINAL_CORRECT = "P' = (16, 16), Q' = (-16, 16), R' = (-16, -16), S' = (16, -16), area = 1024"
ORIGINAL_RECHECK = r"P' = (16, 16), Q' = (-16, 16), R' = (-16, -16), S' = (16, -16); \text{area} = 1024"


def _context() -> HandwritingCheckContext:
    parts = []
    for name in "PQRS":
        for axis in "xy":
            parts.append({
                "key": f"{name}p_{axis}",
                "label": f"(1) {name}′ 的 {axis} 坐標",
                "role": "coordinate",
                "coordinate": axis,
            })
    parts.append({"key": "area", "label": "(2) 四邊形 P′Q′R′S′ 的面積"})
    return HandwritingCheckContext(
        skill_id="gh_ImportantLinearTransformations",
        component_id="src_2102094",
        problem_type_id="m4a_u10_scaling_square_vertices_and_area",
        answer_type="multi_part",
        correct_answer=dict(EXPECTED),
        answer_contract={"answer_type": "multi_part", "parts": parts},
    )


def _checker(answer, expected, **_kwargs):
    if not isinstance(answer, dict):
        return False
    return all(str(answer.get(key, "")).strip() == str(expected[key]) for key in KEYS)


def _response(ai_result, checker=_checker):
    return build_handwriting_check_response(
        image_base64="ink-present",
        ctx=_context(),
        ai_result={"confidence": 0.95, **ai_result},
        checker=checker,
    )


@pytest.mark.parametrize(("transcription", "expected"), [
    (ORIGINAL_WRONG, WRONG_AREA),
    (ORIGINAL_CORRECT, EXPECTED),
    (ORIGINAL_RECHECK, EXPECTED),
])
def test_original_model_transcriptions_map_all_nine_fields(transcription, expected):
    assert normalize_multi_part_handwriting_answer(transcription, _context()) == expected


def test_original_wrong_area_is_graded_by_checker_and_keeps_written_value():
    response = _response({
        "recognized_answer": ORIGINAL_WRONG,
        "recognized_steps": ["P' = (16, 16)", "Q' = (-16, 16)", "R' = (-16, -16)", "S' = (16, -16)", "area = 1025"],
        "mode": "solution_with_steps",
    })
    assert response["normalized_answer"] == WRONG_AREA
    assert response["normalized_answer"]["area"] == "1025"
    assert response["completion_state"] == "completed"
    assert response["is_correct"] is False
    assert response["final_answer_correct"] is False


@pytest.mark.parametrize("transcription", [ORIGINAL_CORRECT, ORIGINAL_RECHECK])
def test_original_correct_transcription_is_confirmed_by_checker(transcription):
    seen = []

    def checker(answer, expected, **kwargs):
        seen.append(answer)
        return _checker(answer, expected, **kwargs)

    response = _response({"recognized_answer": transcription, "mode": "final_answer_only"}, checker)
    assert response["normalized_answer"] == EXPECTED
    assert seen and seen[-1] == EXPECTED
    assert response["completion_state"] == "completed"
    assert response["is_correct"] is True
    assert response["final_answer_correct"] is True


@pytest.mark.parametrize("transcription", [
    "面積 = 1024, S′ = (16, -16), R′ = (-16, -16), Q′ = (-16, 16), P′ = (16, 16)",
    r"P^{\prime}=(16,16), Q^{\prime}=(-16,16), R^{\prime}=(-16,-16), S^{\prime}=(16,-16), 面積：1024",
    r"(1) P^{\prime} = \left(16, 16\right), Q^\prime = (-16, 16), R\prime = (-16, -16), S’ = (16, -16); (2) 四邊形 P′Q′R′S′ 的面積 = 1024",
    "P'_x = 16, P'_y = 16, Q'_x=-16, Q'_y=16, R'_x=-16, R'_y=-16, S'_x=16, S'_y=-16, area=1024",
    "P' = (16, 16)\nQ' = (−16, 16)\nR' = (−16, −16)\nS' = (16, −16)\n面積 = 1024",
    {"P'": "(16, 16)", "Q'": "(-16, 16)", "R'": "(-16, -16)", "S'": "(16, -16)", "area": "1024"},
    dict(EXPECTED),
])
def test_prime_area_order_and_sign_variants_map_by_label(transcription):
    assert normalize_multi_part_handwriting_answer(transcription, _context()) == EXPECTED


def test_identical_repeated_label_is_accepted():
    text = POINTS + ", P' = (16, 16), area = 1024"
    assert normalize_multi_part_handwriting_answer(text, _context()) == EXPECTED


@pytest.mark.parametrize("transcription", [
    "P = (16, 16), Q = (-16, 16), R = (-16, -16), S = (16, -16), area = 1024",
    POINTS + ", P' = (15, 16), area = 1024",
    POINTS + ", area = 1024, area = 1025",
    POINTS + ", T' = (1, 1), area = 1024",
    "P' = (16, 16, Q' = (-16, 16), R' = (-16, -16), S' = (16, -16), area = 1024",
])
def test_missing_prime_conflict_or_unexpected_label_is_not_graded(transcription):
    response = _response({"recognized_answer": transcription})
    assert response["normalized_answer"] == {key: "" for key in KEYS}
    assert response["completion_state"] == "recognition_uncertain"
    assert response["is_correct"] is False
    assert response["final_answer_correct"] is None
    assert response["should_record_attempt"] is False
    assert "尚未判分" in response["feedback"]


def test_unlabelled_coordinates_are_not_assigned_by_position():
    response = _response({"recognized_answer": "(16, 16), (-16, 16), (-16, -16), (16, -16), 1024"})
    assert response["normalized_answer"] == {key: "" for key in KEYS}
    assert response["is_correct"] is False
    assert response["should_record_attempt"] is False


@pytest.mark.parametrize(("transcription", "missing"), [
    (POINTS, "area"),
    ("P' = (16, 16), Q' = (-16, 16), R' = (-16, -16), area = 1024", "Sp_x"),
])
def test_incomplete_answer_keeps_recognized_fields_without_grading(transcription, missing):
    response = _response({"recognized_answer": transcription})
    mapped = response["normalized_answer"]
    assert mapped[missing] == ""
    assert mapped["Pp_x"] == "16"
    assert response["completion_state"] == "in_progress"
    assert response["final_answer_correct"] is None
    assert response["should_record_attempt"] is False


def test_unexpected_area_value_stays_in_area_field_and_checker_rejects_it():
    response = _response({"recognized_answer": POINTS + ", area = abc"})
    assert response["normalized_answer"]["area"] == "abc"
    assert response["normalized_answer"]["Pp_x"] == "16"
    assert response["is_correct"] is False


def test_conflicting_steps_do_not_replace_the_recognized_answer():
    response = _response({
        "recognized_answer": POINTS + ", area = 1024",
        "recognized_steps": [POINTS, "area = 1025"],
    })
    assert response["completion_state"] == "recognition_uncertain"
    assert response["should_record_attempt"] is False
    assert all(value == "" for value in response["normalized_answer"].values())


def test_steps_supply_answer_when_recognized_answer_is_empty():
    response = _response({"recognized_answer": "", "recognized_steps": [POINTS, "area = 1024"]})
    assert response["normalized_answer"] == EXPECTED
    assert response["is_correct"] is True


def test_model_verdict_does_not_override_checker():
    response = _response({
        "recognized_answer": ORIGINAL_WRONG,
        "final_answer_correct": True,
        "is_correct": True,
    })
    assert response["normalized_answer"] == WRONG_AREA
    assert response["is_correct"] is False
    assert response["final_answer_correct"] is False


def test_uncertain_model_recognition_is_not_graded():
    response = _response({"recognized_answer": ORIGINAL_CORRECT, "recognition_uncertain": True})
    assert response["completion_state"] == "recognition_uncertain"
    assert response["should_record_attempt"] is False


def test_missing_fields_are_not_filled_from_expected_answer():
    response = _response({"recognized_answer": "P' = (16, 16), area = 1024"})
    mapped = response["normalized_answer"]
    assert mapped["Qp_x"] == ""
    assert mapped["Rp_y"] == ""
    assert mapped["Sp_x"] == ""
    assert response["is_correct"] is False


def test_fill_back_can_replace_previous_handwriting_fill_for_scaling_square():
    source = (ROOT / "templates/index.html").read_text(encoding="utf-8")
    start = source.index("// Fill only after the existing checker and the process check have run.")
    snippet = source[start:start + 1800]
    assert "m4a_u10_scaling_square_vertices_and_area" in snippet
    assert "field.dataset.handwritingFill" in snippet
    assert "field.value === previousFill" in snippet
    assert "if (field.value && !replacesPreviousFill) return;" in snippet


LIVE_LATEX = r"(1)\ P'=(6, 2),\ Q'=(-6, 2),\ R'=(-6, -2),\ S'=(6, -2);\ (2)\ \text{area}=49"
LIVE_FIELDS = {
    "Pp_x": "6", "Pp_y": "2",
    "Qp_x": "-6", "Qp_y": "2",
    "Rp_x": "-6", "Rp_y": "-2",
    "Sp_x": "6", "Sp_y": "-2",
    "area": "49",
}


def test_live_latex_spacing_does_not_clear_the_recognized_answer():
    response = _response({
        "recognized_answer": "(1) P'=(6, 2), Q'=(-6, 2), R'=(-6, -2), S'=(6, -2); (2) area=49",
        "recognized_latex": LIVE_LATEX,
        "recognized_steps": ["(1)", "P' = (6, 2)", "Q' = (-6, 2)", "R' = (-6, -2)", "S' = (6, -2)", "(2)", "area = 49"],
        "mode": "solution_with_steps",
    })
    assert normalize_multi_part_handwriting_answer(LIVE_LATEX, _context()) == LIVE_FIELDS
    assert response["normalized_answer"] == LIVE_FIELDS
    assert response["completion_state"] == "completed"
    assert response["is_correct"] is False


@pytest.mark.parametrize("transcription", [
    "(1) P' = (6, 2), Q' = (-6, 2), R' = (-6, -2), S' = (6, -2); (2) 48",
    r"(1)\ P'=(6, 2),\ Q'=(-6, 2),\ R'=(-6, -2),\ S'=(6, -2);\ (2)\ 48",
    "(2) 48\n(1) S' = (6, -2), R' = (-6, -2), Q' = (-6, 2), P' = (6, 2)",
])
def test_subquestion_two_identifies_the_area_value(transcription):
    assert normalize_multi_part_handwriting_answer(transcription, _context()) == {**LIVE_FIELDS, "area": "48"}


def test_subquestion_two_conflicting_with_area_label_is_not_graded():
    response = _response({
        "recognized_answer": "(1) P' = (6, 2), Q' = (-6, 2), R' = (-6, -2), S' = (6, -2); (2) 48, area = 49",
    })
    assert response["completion_state"] == "recognition_uncertain"
    assert all(value == "" for value in response["normalized_answer"].values())


def test_unreadable_area_label_is_not_inferred():
    response = _response({
        "recognized_answer": "P' = (6, 2), Q' = (-6, 2), R' = (-6, -2), S' = (6, -2), □□ = 48",
    })
    assert response["completion_state"] == "recognition_uncertain"
    assert all(value == "" for value in response["normalized_answer"].values())
    assert response["should_record_attempt"] is False


def test_unfinished_and_uncertain_checks_clear_only_previous_handwriting_fills():
    source = (ROOT / "templates/index.html").read_text(encoding="utf-8")
    start = source.index("A new check replaces values that an earlier handwriting check")
    snippet = source[start - 400:start + 2200]
    assert "m4a_u10_scaling_square_vertices_and_area" in snippet
    assert "state === 'in_progress'" in snippet
    assert "syncScalingSquareUnfinishedFields(cq, recognition);" in source
    assert "field.value === previousFill" in snippet
    assert "delete field.dataset.handwritingFill" in snippet


FOLLOWUP_FIELDS = {
    "Pp_x": "16", "Pp_y": "2",
    "Qp_x": "-16", "Qp_y": "2",
    "Rp_x": "-16", "Rp_y": "-2",
    "Sp_x": "16", "Sp_y": "-2",
    "area": "128",
}


def test_live_dictionary_and_latex_line_break_keep_wrong_area():
    response = _response({
        "recognized_answer": {
            "(1)": "P' = (16, 2), Q' = (-16, 2), R' = (-16, -2), S' = (16, -2)",
            "(2)": "129",
        },
        "recognized_latex": r"(1)\ P' = (16, 2),\ Q' = (-16, 2),\ R' = (-16, -2),\ S' = (16, -2)\\ (2)\ \text{area} = 129",
        "recognized_steps": ["(1)", "P' = (16, 2)", "Q' = (-16, 2)", "R' = (-16, -2)", "S' = (16, -2)", "(2)", "area = 129"],
        "mode": "solution_with_steps",
    })
    assert response["normalized_answer"] == {**FOLLOWUP_FIELDS, "area": "129"}
    assert response["completion_state"] == "completed"
    assert response["is_correct"] is False


def test_live_aligned_latex_keeps_corrected_chinese_area():
    fields = FOLLOWUP_FIELDS
    response = _response({
        "recognized_answer": "(1) P' = (16, 2), Q' = (-16, 2), R' = (-16, -2), S' = (16, -2); (2) 面積 = 128",
        "recognized_latex": (
            r"\begin{aligned} P' &= (16, 2) \\ Q' &= (-16, 2) \\ R' &= (-16, -2) "
            r"\\ S' &= (16, -2) \\ \text{面積} &= 128 \end{aligned}"
        ),
        "recognized_steps": ["P' = (16, 2)", "Q' = (-16, 2)", "R' = (-16, -2)", "S' = (16, -2)", "面積 = 128"],
        "mode": "solution_with_steps",
    }, checker=lambda answer, expected, **kwargs: answer == fields)
    assert response["normalized_answer"] == fields
    assert response["completion_state"] == "completed"
    assert response["is_correct"] is True
    assert response["final_answer_correct"] is True


def test_live_nested_subquestion_dictionary_keeps_corrected_area():
    fields = {
        "Pp_x": "9", "Pp_y": "27",
        "Qp_x": "-9", "Qp_y": "27",
        "Rp_x": "-9", "Rp_y": "-27",
        "Sp_x": "9", "Sp_y": "-27",
        "area": "972",
    }
    response = _response({
        "recognized_answer": {
            "(1)": {"P'": "(9, 27)", "Q'": "(-9, 27)", "R'": "(-9, -27)", "S'": "(9, -27)"},
            "(2)": "972",
        },
        "recognized_latex": r"(1)\ P'=(9, 27),\ Q'=(-9, 27),\ R'=(-9, -27),\ S'=(9, -27);\ (2)\ \text{面積} = 972",
        "recognized_steps": ["P' = (9, 27)", "Q' = (-9, 27)", "R' = (-9, -27)", "S' = (9, -27)", "面積 = 972"],
        "mode": "solution_with_steps",
    }, checker=lambda answer, expected, **kwargs: answer == fields)
    assert response["normalized_answer"] == fields
    assert response["completion_state"] == "completed"
    assert response["is_correct"] is True
    assert response["final_answer_correct"] is True


def test_nested_dictionary_conflict_is_not_graded():
    response = _response({
        "recognized_answer": {
            "(1)": {"P'": "(9, 27)", "Q'": "(-9, 27)", "R'": "(-9, -27)", "S'": "(9, -27)"},
            "(2)": "972",
        },
        "recognized_steps": ["P' = (9, 27)", "Q' = (-9, 27)", "R' = (-9, -27)", "S' = (9, -27)", "面積 = 973"],
    })
    assert response["completion_state"] == "recognition_uncertain"
    assert all(value == "" for value in response["normalized_answer"].values())


def test_u09_matrix_mapping_is_unchanged():
    parts = [
        {
            "key": f"B_r{r}_c{c}",
            "role": "matrix_cell",
            "matrix_group": "B",
            "matrix_rows": 3,
            "matrix_cols": 2,
            "matrix_row": r,
            "matrix_col": c,
        }
        for r in range(1, 4)
        for c in range(1, 3)
    ]
    ctx = HandwritingCheckContext(
        skill_id="gh_MatrixMeaningAndEquality",
        problem_type_id="m4a_u09_matrix_from_entry_formula",
        answer_type="multi_part",
        answer_contract={"answer_type": "multi_part", "parts": parts},
    )
    mapped = normalize_multi_part_handwriting_answer(
        r"B = \begin{bmatrix} 5 & 11 \\ 8 & 15 \\ 11 & 17 \end{bmatrix}", ctx
    )
    assert mapped == {
        "B_r1_c1": "5", "B_r1_c2": "11",
        "B_r2_c1": "8", "B_r2_c2": "15",
        "B_r3_c1": "11", "B_r3_c2": "17",
    }
