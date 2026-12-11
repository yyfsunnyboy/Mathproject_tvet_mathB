from __future__ import annotations

import pytest

from core.handwriting_ai_check import (
    HandwritingCheckContext,
    build_handwriting_check_response,
)
from core.prompts.default_templates import DEFAULT_PROMPT_TEMPLATES
from core.routes.analysis import _handwriting_structured_analysis


def _ctx(correct_answer="4", **overrides):
    data = {
        "question_uid": "q1",
        "skill_id": "skill_a",
        "question_text": "Compute.",
        "problem_type_id": "ptype",
        "answer_type": "numeric",
        "correct_answer": correct_answer,
        "answer_contract": {"answer_type": "numeric", "checker": "rational_checker"},
    }
    data.update(overrides)
    return HandwritingCheckContext(**data)


def _check(expected):
    def checker(user_answer, correct_answer, **kwargs):
        return str(user_answer).strip() == str(expected).strip()

    return checker


def _build(ai, *, correct_answer="4", checker=None, image="data:image/png;base64,ink"):
    return build_handwriting_check_response(
        image_base64=image,
        ctx=_ctx(correct_answer),
        ai_result=ai,
        checker=checker or _check(correct_answer),
    )


@pytest.mark.parametrize(
    ("recognized", "correct_answer"),
    [
        ("4", "4"),
        ("8/13", "8/13"),
        ("sqrt(5)", "sqrt(5)"),
    ],
)
def test_final_answer_only_accepts_integer_fraction_and_radical(recognized, correct_answer):
    result = _build(
        {"mode": "final_answer_only", "recognized_answer": recognized, "confidence": 0.98},
        correct_answer=correct_answer,
    )

    assert result["mode"] == "final_answer_only"
    assert result["is_correct"] is True
    assert result["should_record_attempt"] is True


def test_final_answer_only_accepts_choice_a():
    result = build_handwriting_check_response(
        image_base64="data:image/png;base64,ink",
        ctx=_ctx(
            "A",
            answer_type="choice",
            presentation_mode="single_choice",
            answer_contract={"answer_type": "choice", "checker": "choice_label_checker"},
            choices=["A. one", "B. two"],
        ),
        ai_result={"mode": "final_answer_only", "recognized_answer": "A", "confidence": 0.96},
        checker=_check("A"),
    )

    assert result["is_correct"] is True
    assert result["recognized_answer"] == "A"


def test_complete_correct_solution_with_steps_records_attempt():
    result = _build(
        {
            "mode": "solution_with_steps",
            "recognized_answer": "4",
            "recognized_steps": ["2+2=4", "answer=4"],
            "process_correct": True,
            "confidence": 0.94,
        }
    )

    assert result["is_correct"] is True
    assert result["final_answer_correct"] is True
    assert result["process_correct"] is True
    assert result["should_record_attempt"] is True


def test_first_line_formula_error_is_not_correct_even_when_answer_wrong():
    result = _build(
        {
            "mode": "solution_with_steps",
            "recognized_answer": "5/2",
            "recognized_steps": ["d=|c1-c2|/b", "d=5/2"],
            "process_correct": False,
            "first_error_step": 1,
            "error_type": "formula_error",
            "confidence": 0.94,
        }
    )

    assert result["is_correct"] is False
    assert result["process_correct"] is False
    assert result["first_error_step"] == 1
    assert result["should_record_attempt"] is True


def test_middle_arithmetic_error_reports_process_failure():
    result = _build(
        {
            "mode": "solution_with_steps",
            "recognized_answer": "5",
            "recognized_steps": ["2+2=5", "answer=5"],
            "process_correct": False,
            "first_error_step": 1,
            "error_type": "arithmetic_error",
            "confidence": 0.91,
        }
    )

    assert result["error_type"] == "arithmetic_error"
    assert result["is_correct"] is False


def test_correct_process_wrong_final_answer_uses_specific_feedback():
    result = _build(
        {
            "mode": "solution_with_steps",
            "recognized_answer": "5",
            "recognized_steps": ["sqrt(5)", "answer=5"],
            "process_correct": True,
            "confidence": 0.92,
        },
        correct_answer="sqrt(5)",
    )

    assert result["is_correct"] is False
    assert result["final_answer_correct"] is False
    assert result["process_correct"] is True
    assert "方法正確" in result["feedback"]


def test_authoritative_correct_answer_is_not_blocked_by_ai_process_feedback():
    result = _build(
        {
            "mode": "solution_with_steps",
            "recognized_answer": "4",
            "recognized_steps": ["2*3=4", "answer=4"],
            "process_correct": False,
            "first_error_step": 1,
            "confidence": 0.9,
        }
    )

    assert result["is_correct"] is True
    assert result["final_answer_correct"] is True
    assert result["process_correct"] is False
    assert result["feedback"] == "答對了。"
    assert result["should_record_attempt"] is True


def test_ai_claim_cannot_override_authoritative_checker():
    result = _build(
        {
            "mode": "final_answer_only",
            "recognized_answer": "5",
            "final_answer_correct": True,
            "confidence": 0.99,
        },
        correct_answer="4",
    )

    assert result["is_correct"] is False
    assert result["final_answer_correct"] is False
    assert result["should_record_attempt"] is True


def test_ai_claim_without_authoritative_answer_cannot_complete():
    result = build_handwriting_check_response(
        image_base64="data:image/png;base64,ink",
        ctx=_ctx(correct_answer=None),
        ai_result={
            "mode": "final_answer_only",
            "recognized_answer": "4",
            "final_answer_correct": True,
            "confidence": 0.99,
        },
        checker=_check("4"),
    )

    assert result["is_correct"] is False
    assert result["final_answer_correct"] is None
    assert result["should_record_attempt"] is False


def test_process_only_does_not_record_attempt():
    result = _build(
        {
            "mode": "process_only",
            "recognized_steps": ["2+2"],
            "process_correct": True,
            "confidence": 0.88,
        }
    )

    assert result["mode"] == "process_only"
    assert result["completion_state"] == "in_progress"
    assert result["should_record_attempt"] is False
    assert "尚未寫出最後答案" in result["feedback"]


def test_blank_canvas_is_unrecognized_and_not_recorded():
    result = _build({"mode": "final_answer_only", "recognized_answer": "4", "confidence": 0.99}, image="blank")

    assert result["mode"] == "unrecognized"
    assert result["completion_state"] == "blank"
    assert result["should_record_attempt"] is False
    assert result["error_type"] == "blank"
    assert result["is_blank"] is True
    assert "請先在白板作答" in result["feedback"]


def test_low_confidence_is_not_recorded():
    result = _build({"mode": "final_answer_only", "recognized_answer": "4", "confidence": 0.4})

    assert result["completion_state"] == "in_progress"
    assert result["should_record_attempt"] is False


def test_ai_timeout_shape_is_not_recorded():
    result = _build(None)

    assert result["mode"] == "unrecognized"
    assert result["completion_state"] == "in_progress"
    assert result["is_blank"] is False
    assert result["should_record_attempt"] is False


def test_unrecognized_does_not_increase_fail_streak_contract():
    result = _build({"mode": "unrecognized", "confidence": 0.95})

    assert result["should_record_attempt"] is False
    assert result["is_correct"] is False
    assert result["completion_state"] == "in_progress"
    assert result["is_blank"] is False


def test_response_does_not_leak_semantic_answer_or_contract():
    result = build_handwriting_check_response(
        image_base64="data:image/png;base64,ink",
        ctx=_ctx("4", semantic_answer="hidden", rubric="hidden rubric"),
        ai_result={"mode": "final_answer_only", "recognized_answer": "4", "confidence": 0.95},
        checker=_check("4"),
    )

    assert "semantic_answer" not in result
    assert "answer_contract" not in result
    assert "rubric" not in result


def test_deterministic_checker_decides_final_equivalence():
    calls = []

    def checker(user_answer, correct_answer, **kwargs):
        calls.append((user_answer, correct_answer, kwargs))
        return True

    result = _build(
        {"mode": "final_answer_only", "recognized_answer": "2/4", "confidence": 0.96},
        correct_answer="1/2",
        checker=checker,
    )

    assert result["is_correct"] is True
    assert calls and calls[0][0] == "2/4"


@pytest.mark.parametrize(
    ("question", "recognized", "correct_answer", "contract"),
    [
        (
            "|x| = 11",
            "x = ±11",
            "-11, 11",
            {
                "answer_type": "solution_set",
                "checker": "solution_set_checker",
                "answer_equivalence": "unordered_set",
            },
        ),
        (
            "|x| ≤ 14",
            "-14 ≤ x ≤ 14",
            "-14 <= x <= 14",
            {
                "answer_type": "inequality",
                "checker": "inequality_checker",
                "answer_equivalence": "inequality_solution_set",
            },
        ),
    ],
)
def test_first_class_handwriting_answers_use_shared_math_equivalence(
    question, recognized, correct_answer, contract
):
    result = build_handwriting_check_response(
        image_base64="data:image/png;base64,ink",
        ctx=_ctx(
            correct_answer,
            question_text=question,
            answer_type=contract["answer_type"],
            answer_contract=contract,
            checker=contract["checker"],
            equivalence=contract["answer_equivalence"],
        ),
        ai_result={
            "mode": "final_answer_only",
            "recognized_answer": recognized,
            "confidence": 0.99,
        },
    )

    assert result["normalized_answer"] == recognized
    assert result["completion_state"] == "completed"
    assert result["is_correct"] is True
    assert result["should_record_attempt"] is True


def test_multi_part_normalized_answer_preserves_structure_for_shared_checker():
    recognized = {"slope": "2", "equation": "y=2*x+1"}
    expected = {"slope": "2", "equation": "y=2*x+1"}
    contract = {
        "answer_type": "multi_part",
        "checker": "multi_part_answer_checker",
        "answer_equivalence": "multi_part_answer",
        "parts": [
            {"key": "slope", "checker": "numeric_checker", "equivalence_type": "numeric_exact"},
            {"key": "equation", "checker": "equation_checker", "equivalence_type": "equation_equivalent"},
        ],
    }
    result = build_handwriting_check_response(
        image_base64="data:image/png;base64,ink",
        ctx=_ctx(
            expected,
            answer_type="multi_part",
            answer_contract=contract,
            checker=contract["checker"],
            equivalence=contract["answer_equivalence"],
        ),
        ai_result={
            "mode": "final_answer_only",
            "recognized_answer": recognized,
            "confidence": 0.99,
        },
    )

    assert result["normalized_answer"] == recognized
    assert result["is_correct"] is True


def test_numbered_multi_part_handwriting_maps_fresh_parts_for_shared_checker():
    expected = {"part_1": "-pi", "part_2": "300"}
    contract = {
        "answer_type": "multi_part",
        "checker": "multi_part_answer_checker",
        "answer_equivalence": "multi_part_answer",
        "parts": [
            {
                "key": "part_1",
                "checker": "expression_checker",
                "equivalence_type": "algebraic_equivalent",
                "expected_answer": "-pi",
                "required_form": "pi_expression",
            },
            {
                "key": "part_2",
                "checker": "integer_checker",
                "equivalence_type": "numeric_exact",
                "expected_answer": "300",
            },
        ],
    }
    result = build_handwriting_check_response(
        image_base64="data:image/png;base64,second-image",
        ctx=_ctx(
            expected,
            answer_type="multi_part",
            answer_contract=contract,
            checker=contract["checker"],
            equivalence=contract["answer_equivalence"],
        ),
        ai_result={
            "mode": "final_answer_only",
            "recognized_answer": "1. -π  2. 300°",
            "confidence": 0.99,
        },
    )

    assert result["recognized_answer"] == "1. -π  2. 300°"
    assert result["normalized_answer"] == {"part_1": "-π", "part_2": "300°"}
    assert result["completion_state"] == "completed"
    assert result["is_correct"] is True


def test_intercept_form_json_ocr_maps_to_equation_and_area_keys():
    """Vision may return a JSON string with '(1)'/'(2)' keys instead of numbered text."""
    from core.gencode.runtime_skill_wrapper import check_answer

    expected = {"equation": "x - 7y - 7 = 0", "area": "7/2"}
    contract = {
        "answer_type": "multi_part",
        "checker": "multi_part_answer_checker",
        "answer_equivalence": "multi_part_answer",
        "parts": [
            {
                "key": "equation",
                "checker": "linear_equation_equivalent_checker",
                "equivalence_type": "linear_equation_equivalent",
                "expected_answer": "x - 7y - 7 = 0",
            },
            {
                "key": "area",
                "checker": "rational_checker",
                "equivalence_type": "rational_equivalent",
                "expected_answer": "7/2",
            },
        ],
    }
    payload = {
        "skill_id": "vh_數學B1_InterceptForm",
        "problem_type_id": "intercept_form_equation_and_triangle_area",
        "answer_type": "multi_part",
        "checker": "multi_part_answer_checker",
        "equivalence": "multi_part_answer",
        "answer_contract": contract,
    }
    # Single backslash before frac, as emitted by vision OCR (not valid strict JSON).
    raw_json = '{"(1)": "\\frac{x}{7} - \\frac{y}{1} = 1", "(2)": "\\frac{7}{2}"}'
    result = build_handwriting_check_response(
        image_base64="data:image/png;base64,intercept-ink",
        ctx=_ctx(
            expected,
            skill_id="vh_數學B1_InterceptForm",
            answer_type="multi_part",
            answer_contract=contract,
            checker=contract["checker"],
            equivalence=contract["answer_equivalence"],
        ),
        ai_result={
            "mode": "final_answer_only",
            "recognized_answer": raw_json,
            "confidence": 0.99,
        },
        checker=lambda user_answer, correct_answer, **kwargs: check_answer(
            user_answer,
            correct_answer,
            payload=payload,
            answer_contract=contract,
            skill_id="vh_數學B1_InterceptForm",
        ),
    )

    assert result["normalized_answer"]["equation"] == r"\frac{x}{7} - \frac{y}{1} = 1"
    assert result["normalized_answer"]["area"] == r"\frac{7}{2}"
    assert result["is_correct"] is True

    assert check_answer(
        {"equation": "x/7 - y = 1", "area": "3.5"},
        expected,
        payload=payload,
        answer_contract=contract,
        skill_id="vh_數學B1_InterceptForm",
    )
    assert check_answer(
        {"equation": "x/7 + y/(-1) = 1", "area": "7/2"},
        expected,
        payload=payload,
        answer_contract=contract,
        skill_id="vh_數學B1_InterceptForm",
    )
    assert not check_answer(
        {"equation": "x/7 + y = 1", "area": "7/2"},
        expected,
        payload=payload,
        answer_contract=contract,
        skill_id="vh_數學B1_InterceptForm",
    )
    assert not check_answer(
        {"equation": "x/7 - y/1 = 1", "area": "9"},
        expected,
        payload=payload,
        answer_contract=contract,
        skill_id="vh_數學B1_InterceptForm",
    )


def test_single_field_multi_part_scalar_handwriting_maps_to_area_key():
    expected = {"area": "9/2"}
    contract = {
        "answer_type": "multi_part",
        "checker": "multi_part_answer_checker",
        "answer_equivalence": "multi_part_answer",
        "parts": [
            {
                "key": "area",
                "label": "面積",
                "display_label": "面積",
                "checker": "rational_checker",
                "equivalence_type": "numeric_exact",
                "expected_answer": "9/2",
            }
        ],
    }

    def checker(user_answer, correct_answer, **kwargs):
        if isinstance(user_answer, dict) and isinstance(correct_answer, dict):
            return str(user_answer.get("area", "")).strip() in {"9/2", "4.5"}
        return False

    result = build_handwriting_check_response(
        image_base64="data:image/png;base64,area-ink",
        ctx=_ctx(
            expected,
            answer_type="multi_part",
            answer_contract=contract,
            checker=contract["checker"],
            equivalence=contract["answer_equivalence"],
        ),
        ai_result={
            "mode": "final_answer_only",
            "recognized_answer": "9/2",
            "confidence": 0.99,
        },
        checker=checker,
    )

    assert result["normalized_answer"] == {"area": "9/2"}
    assert result["completion_state"] == "completed"
    assert result["is_correct"] is True

    wrong = build_handwriting_check_response(
        image_base64="data:image/png;base64,area-ink-wrong",
        ctx=_ctx(
            expected,
            answer_type="multi_part",
            answer_contract=contract,
            checker=contract["checker"],
            equivalence=contract["answer_equivalence"],
        ),
        ai_result={
            "mode": "final_answer_only",
            "recognized_answer": "7",
            "confidence": 0.99,
        },
        checker=checker,
    )
    assert wrong["normalized_answer"] == {"area": "7"}
    assert wrong["is_correct"] is False


def test_handwriting_prompts_do_not_turn_format_or_missing_steps_into_failure():
    recognition = DEFAULT_PROMPT_TEMPLATES["handwriting_recognition_prompt"]["content"]
    feedback = DEFAULT_PROMPT_TEMPLATES["handwriting_feedback_prompt"]["content"]

    assert "±" in recognition
    assert "未使用集合" in recognition
    assert "沒有完整步驟而判定不完整" in recognition
    assert "本身都不是錯誤理由" in feedback
    assert "修正後的那一行" in feedback
    assert "下一步" in feedback


def test_absolute_value_branches_are_a_correct_process_without_final_or():
    result = _handwriting_structured_analysis(
        "x + 2 ≥ 4; x ≥ 2; x + 2 ≤ -4; x ≤ -6",
        "x ≤ -6 或 x ≥ 2",
        "|x + 2| ≥ 4",
        "absolute_value",
    )

    assert result["status"] == "partially_correct"
    assert result["process_correct"] is True
    assert "或" in result["main_issue"]


@pytest.mark.parametrize("work", [
    "x + 2 ≥ 4; x ≥ 2",
    "x + 2 ≥ 5; x ≥ 2; x + 2 ≤ -4; x ≤ -6",
    "x + 2 > 4; x > 2; x + 2 ≤ -4; x ≤ -6",
    "x ≥ 2; x ≤ -6; x ≥ 5",
])
def test_unjoined_absolute_value_branches_do_not_credit_wrong_or_incomplete_work(work):
    result = _handwriting_structured_analysis(work, "x ≤ -6 或 x ≥ 2", "|x + 2| ≥ 4", "absolute_value")
    assert result["process_correct"] is False
    assert result["issue_tag"] != "missing_final_union"


def test_joined_absolute_value_branches_are_a_complete_final_answer():
    result = _handwriting_structured_analysis("x ≥ 2; x ≤ -6 或 x ≥ 2", "x ≤ -6 或 x ≥ 2",
                                            "|x + 2| ≥ 4", "absolute_value")
    assert result["is_correct"] is True


def test_blank_does_not_call_checker_or_record_attempt():
    calls = []
    result = _build(None, image="blank", checker=lambda *_args, **_kwargs: calls.append(True))

    assert result["completion_state"] == "blank"
    assert result["should_record_attempt"] is False
    assert calls == []


def test_trailing_equals_is_in_progress_without_incorrect_attempt():
    calls = []
    result = _build(
        {"mode": "final_answer_only", "recognized_answer": "x=", "confidence": 0.99},
        checker=lambda *_args, **_kwargs: calls.append(True),
    )

    assert result["completion_state"] == "in_progress"
    assert result["should_record_attempt"] is False
    assert result["final_answer_correct"] is None
    assert calls == []


def test_incomplete_reasoning_is_in_progress_without_checker():
    calls = []
    result = _build(
        {
            "mode": "process_only",
            "recognized_steps": ["|x|=11", "所以 x="],
            "confidence": 0.98,
        },
        checker=lambda *_args, **_kwargs: calls.append(True),
    )

    assert result["completion_state"] == "in_progress"
    assert result["should_record_attempt"] is False
    assert calls == []


def test_completed_wrong_answer_records_incorrect_and_returns_hint():
    result = _build(
        {
            "mode": "final_answer_only",
            "recognized_answer": "x=±10",
            "feedback": "先比較 10 代回原式後，絕對值會是多少？",
            "confidence": 0.99,
        },
        correct_answer="-11, 11",
        checker=lambda *_args, **_kwargs: False,
    )

    assert result["completion_state"] == "completed"
    assert result["is_correct"] is False
    assert result["should_record_attempt"] is True
    assert result["feedback"].endswith("？")
