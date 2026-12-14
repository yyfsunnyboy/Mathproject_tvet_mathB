from __future__ import annotations

import json

from flask import Flask

import core.ai_analyzer as analyzer
from core.handwriting_ai_check import HandwritingCheckContext, build_handwriting_check_response


class _Response:
    def __init__(self, payload):
        self.text = json.dumps(payload)


class _VisionClient:
    def __init__(self, payloads):
        self.payloads = iter(payloads)
        self.calls = []

    def generate_content(self, prompt, image_path=None):
        self.calls.append((prompt, image_path))
        return _Response(next(self.payloads))


def _run_analyze(monkeypatch, payloads, *, expected="3"):
    client = _VisionClient(payloads)
    monkeypatch.setattr(analyzer, "get_ai_client", lambda role: client)
    monkeypatch.setattr(analyzer, "get_ai_prompt_with_source", lambda: ("Read {context} {prereq_text}", "test"))
    monkeypatch.setattr(
        "core.database_runtime.release_db_session_before_external_call",
        lambda *_args, **_kwargs: None,
    )
    app = Flask(__name__)
    with app.app_context():
        result = analyzer.analyze(
            "data:image/png;base64,Mw==",
            "A(-17), B(-20)",
            None,
            prerequisite_skills=[],
            correct_answer=expected,
        )
    return result, client


def test_analyze_unlinks_temp_png_on_success_and_on_error(monkeypatch):
    import os

    from flask import Flask

    kept = []

    class _TrackingClient:
        def __init__(self, fail):
            self.fail = fail

        def generate_content(self, prompt, image_path=None):
            assert image_path and os.path.exists(image_path)
            with open(image_path, "rb") as handle:
                assert handle.read(1)
            kept.append(image_path)
            if self.fail:
                raise RuntimeError("vision failed")
            return _Response({"expression": "x<=-6"})

    monkeypatch.setattr("time.sleep", lambda *_args, **_kwargs: None)
    monkeypatch.setattr(analyzer, "get_ai_prompt_with_source", lambda: ("Read {context} {prereq_text}", "test"))
    monkeypatch.setattr(
        "core.database_runtime.release_db_session_before_external_call",
        lambda *_args, **_kwargs: None,
    )
    app = Flask(__name__)
    for fail in (False, True):
        kept.clear()
        monkeypatch.setattr(analyzer, "get_ai_client", lambda role, fail=fail: _TrackingClient(fail))
        with app.app_context():
            result = analyzer.analyze(
                "data:image/png;base64,iVBORw0KGgo=",
                "|x+2|>=4",
                None,
                prerequisite_skills=[],
                correct_answer="x<=-6 or x>=2",
            )
        assert kept
        assert all(not os.path.exists(path) for path in kept)
        if fail:
            assert result["is_process_correct"] is False
        else:
            assert result.get("expression") == "x<=-6" or result.get("recognized_expression") == "x<=-6"


def test_single_digit_misread_as_37_becomes_uncertain_and_skips_checker(monkeypatch):
    result, client = _run_analyze(
        monkeypatch,
        [
            {"mode": "final_answer_only", "recognized_expression": "37", "confidence": 0.99},
            {"recognized_answer": "3"},
        ],
    )
    checker_calls = []
    response = build_handwriting_check_response(
        image_base64="ink",
        ctx=HandwritingCheckContext(correct_answer="3"),
        ai_result=result,
        checker=lambda *_args, **_kwargs: checker_calls.append(True) or False,
    )

    assert len(client.calls) == 2
    assert result["recognition_uncertain"] is True
    assert response["recognized_answer"] == "37"
    assert response["completion_state"] == "recognition_uncertain"
    assert response["should_record_attempt"] is False
    assert response["final_answer_correct"] is None
    assert checker_calls == []


def test_verification_is_image_only_and_never_receives_expected_answer(monkeypatch):
    _result, client = _run_analyze(
        monkeypatch,
        [
            {"mode": "final_answer_only", "recognized_answer": "3", "confidence": 0.99},
            {"recognized_answer": "3"},
        ],
        expected="DO_NOT_USE_EXPECTED_999",
    )
    verification_prompt, image_path = client.calls[1]
    assert image_path
    assert "DO_NOT_USE_EXPECTED_999" not in verification_prompt
    assert "A(-17)" not in verification_prompt


def test_consistent_single_digit_reaches_shared_checker(monkeypatch):
    result, _client = _run_analyze(
        monkeypatch,
        [
            {"mode": "final_answer_only", "recognized_answer": "3", "confidence": 0.99},
            {"recognized_answer": "3"},
        ],
    )
    checker_calls = []
    response = build_handwriting_check_response(
        image_base64="ink",
        ctx=HandwritingCheckContext(correct_answer="3"),
        ai_result=result,
        checker=lambda recognized, expected, **_kwargs: checker_calls.append((recognized, expected)) or True,
    )
    assert checker_calls == [("3", "3")]
    assert response["is_correct"] is True
    assert response["should_record_attempt"] is True


def test_bare_scalar_and_same_equation_rhs_reach_checker_without_changing_steps(monkeypatch):
    result, _client = _run_analyze(monkeypatch, [
        {"mode": "solution_with_steps", "recognized_answer": "16", "recognized_steps": ["7+9=16"], "confidence": 0.99},
        {"recognized_answer": "7 + 9 = 16"},
    ], expected="16")
    assert not result.get("recognition_uncertain")
    assert result["recognized_answer"] == "16"
    assert result["recognized_steps"] == ["7+9=16"]
    response = build_handwriting_check_response(
        image_base64="ink", ctx=HandwritingCheckContext(correct_answer="16"), ai_result=result,
        checker=lambda recognized, expected, **kwargs: recognized == expected,
    )
    assert response["final_answer_correct"] is True


def test_equation_operator_disagreement_and_different_final_numbers_are_not_treated_as_agreement(monkeypatch):
    for first, second in (("7+9=16", "7×9=16"), ("16", "7+9=15"), ("16", "7+9=16=17")):
        result, _ = _run_analyze(monkeypatch, [
            {"mode": "solution_with_steps", "recognized_answer": first, "confidence": 0.99},
            {"recognized_answer": second},
        ], expected="16")
        assert result.get("recognition_uncertain") is True


def test_b4_integer_arithmetic_step_is_reported_separately_from_final_answer():
    ctx = HandwritingCheckContext(skill_id="vh_數學B4_AdditionPrinciple", correct_answer="16")
    out = build_handwriting_check_response(
        image_base64="ink", ctx=ctx,
        ai_result={"mode": "solution_with_steps", "recognized_answer": "16", "confidence": 0.97,
                   "recognized_steps": ["7×9=16"], "process_correct": True},
        checker=lambda recognized, expected, **kwargs: recognized == expected,
    )
    assert out["final_answer_correct"] is True and out["process_correct"] is False
    assert out["first_error_step"] == 1
    assert "第 1 行" in out["feedback"]


def test_b4_inexact_or_symbolic_steps_are_not_labeled_arithmetic_errors():
    from core.handwriting_ai_check import _b4_first_false_exact_equation

    assert _b4_first_false_exact_equation(["7 + 9 = 16", "5/3 = 1.67", "x + 2 = 5", "1/0=3"]) is None
    assert _b4_first_false_exact_equation(["8+4=12", "12÷3=5"]) == 2



def test_b4_wrong_exact_fraction_step_is_detected_even_if_ai_says_process_correct():
    ctx = HandwritingCheckContext(skill_id="vh_數學B4_ProbabilityDefinition", correct_answer="1/4")
    out = build_handwriting_check_response(
        image_base64="ink", ctx=ctx,
        ai_result={"mode": "solution_with_steps", "recognized_answer": "1/3", "confidence": 0.97,
                   "recognized_steps": ["2 / 8 = 1 / 3", "1 / 3"], "process_correct": True},
        checker=lambda recognized, expected, **kwargs: recognized == expected,
    )
    assert out["final_answer_correct"] is False and out["process_correct"] is False
    assert out["first_error_step"] == 1


def test_multiline_independent_read_can_repeat_same_final_line_but_cannot_hide_operator_error(monkeypatch):
    result, _ = _run_analyze(monkeypatch, [
        {"mode": "solution_with_steps", "recognized_answer": "7", "confidence": .99,
         "recognized_steps": ["(5 + 7 + 9) / 3 = 7", "7"]},
        {"recognized_answer": "(5+7+9)/3=7\n7"},
    ], expected="7")
    assert not result.get("recognition_uncertain")
    conflict, _ = _run_analyze(monkeypatch, [
        {"mode": "solution_with_steps", "recognized_answer": "16", "confidence": .99,
         "recognized_steps": ["7+9=16", "16"]},
        {"recognized_answer": "7×9=16\n16"},
    ], expected="16")
    assert conflict.get("recognition_uncertain") is True


def test_b4_qa_latex_fraction_with_correct_final_waits_for_process_revision():
    ctx = HandwritingCheckContext(skill_id="vh_數學B4_ProbabilityDefinition", correct_answer="9/10")
    out = build_handwriting_check_response(
        image_base64="ink", ctx=ctx, ai_result={
            "mode": "solution_with_steps", "recognized_answer": "9/10", "confidence": .97,
            "recognized_steps": [r"$\frac{1}{5}\times\frac{4}{5}+\frac{1}{10}=\frac{9}{10}$"],
            "process_correct": True,
        }, checker=lambda recognized, expected, **kwargs: recognized == expected,
    )
    assert out["final_answer_correct"] is True
    assert out["process_correct"] is False and out["first_error_step"] == 1
    assert out["completion_state"] == "needs_process_revision"
    assert not out["should_record_attempt"] and not out["is_correct"]


def test_b4_qa_frontends_hold_uncertain_or_process_revision_before_submitting():
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    for fname in ("index.html", "adaptive_practice_v2.html"):
        view = (root / "templates" / fname).read_text(encoding="utf8")
        start = view.index("/api/practice/ai-check-handwriting")
        block = view[view.index("recognition_uncertain", start):][:280]
        assert "needs_process_revision" in block
        assert "return" in block or "throw" in block


def test_b4_remote_retest_exact_equation_in_latex_not_steps_then_resubmit():
    ctx = HandwritingCheckContext(skill_id="vh_數學B4_ConditionalProbability", correct_answer="7/10")
    ai = {"mode": "final_answer_only", "recognized_answer": "7/10", "recognized_steps": [],
          "recognized_latex": r"\[\begin{aligned}\frac{3}{10}\times\frac{1}{2}+\frac{1}{10}&=\frac{7}{10}\end{aligned}\]",
          "confidence": .95, "process_correct": True}
    def grade(payload):
        return build_handwriting_check_response(image_base64="ink", ctx=ctx, ai_result=payload,
            checker=lambda recognized, expected, **_: recognized == expected)
    out = grade(ai)
    assert out["completion_state"] == "needs_process_revision"
    assert out["first_error_step"] == 1 and out["process_correct"] is False
    assert not out["should_record_attempt"]
    assert grade({**ai, "recognized_latex": r"1-\frac{3}{10}=\frac{7}{10}"})["is_correct"] is True
