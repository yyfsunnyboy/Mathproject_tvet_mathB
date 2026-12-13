"""B3 arithmetic-nth handwriting hint must identify the demonstrated operation."""
from __future__ import annotations

import pytest

from core.arithmetic_sequence_handwriting import diagnose_nth_term_off_by_one


def _issued(a1=10, d=5, n=7):
    return {
        "question_text": f"設一等差數列的首項為\\({a1}\\)，公差為\\({d}\\)，試求第{n}項。",
        "problem_type_id": "arithmetic_nth_from_a1_d",
        "answer_type": "expression",
        "correct_answer": str(a1 + (n - 1) * d),
    }


@pytest.mark.parametrize(("work", "issued"), [
    (r"10 + 7 \times 5 = 45", _issued()),
    ("-2+11×(-4)\n=-46", _issued(-2, -4, 11)),
    ("a_{11}=-2−4×11;−46", _issued(-2, -4, 11)),
    ("１０＋５×７＝４５\n45", _issued()),
    ("10+7*5", _issued()),
])
def test_diagnoses_the_explicit_extra_difference_without_giving_the_answer(work, issued):
    result = diagnose_nth_term_off_by_one(work, issued["correct_answer"], issued)
    assert result["analysis_source"] == "arithmetic_nth_term_rule"
    assert result["error_mechanism"] == "substitution_error"
    assert result["process_correct"] is False
    assert "$n-1$" in result["main_issue"]
    assert issued["correct_answer"] not in result["main_issue"]


@pytest.mark.parametrize("work", [
    "45",                          # the wrong final number alone proves no first step
    "10+7*5=46",                   # contradictory arithmetic also present: abstain
    "10+6*5=45",                   # right formula with arithmetic mistake
    "10+7*5=45\n10+6*5=40",       # subsequent correction
    "11+7*5=45",                   # incorrect first term
    "9+6*6=45",                    # same wrong number, entirely different work
])
def test_abstains_on_unproven_or_corrected_work(work):
    assert diagnose_nth_term_off_by_one(work, "40", _issued()) is None


def test_requires_the_matching_server_issued_task_and_consistent_expected_value():
    assert diagnose_nth_term_off_by_one("10+7*5=45", "40", None) is None
    assert diagnose_nth_term_off_by_one("10+7*5=45", "41", _issued()) is None
    other = dict(_issued(), problem_type_id="arithmetic_nth_from_a1_d__choice")
    assert diagnose_nth_term_off_by_one("10+7*5=45", "40", other) is None


@pytest.mark.parametrize(("issued", "steps", "answer"), [
    (_issued(), [r"10 + 7 \times 5 = 45"], "45"),
    (_issued(-8, 3, 9), [r"-8+9\times3=19"], "19"),
    (_issued(-2, -4, 11), ["-2+11×(-4)", "=-46"], "-46"),
])
def test_analyze_handwriting_honors_checker_and_skips_model_for_exact_hint(
    monkeypatch, issued, steps, answer
):
    from flask import Flask
    from core.routes import analysis, practice_bp

    def reject_model(*args, **kwargs):
        pytest.fail("confirmed arithmetic hint must not use either model")

    app = Flask(__name__)
    app.config.update(TESTING=True, LOGIN_DISABLED=True, SECRET_KEY="test-arithmetic-tutor")
    app.register_blueprint(practice_bp)
    monkeypatch.setattr(analysis, "_resolve_trusted_tutor_question", lambda uid: (issued, None))
    monkeypatch.setattr(analysis, "get_current", lambda: {})
    monkeypatch.setattr(analysis, "current_teaching_round", lambda *a: 1)
    monkeypatch.setattr(analysis, "add_ai_context_turn", lambda *a, **k: None)
    monkeypatch.setattr(analysis, "call_ai", reject_model)
    monkeypatch.setattr(analysis, "call_google_model", reject_model)

    with app.test_client() as client:
        with client.session_transaction() as state:
            state["chat_tutor_authoritative_result"] = {
                "question_uid": "test-uid",
                "status": "incorrect",
                "handwriting_submission_id": "test-work",
            }
        response = client.post("/analyze_handwriting", json={
            "question_uid": "test-uid",
            "handwriting_submission_id": "test-work",
            "image_data_url": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAACklEQVR4nGNgAAAAAgABSK+kcQAAAABJRU5ErkJggg==",
            "normalized_answer": answer,
            "recognized_steps": steps,
        })
    assert response.status_code == 200, response.get_json()
    result = response.get_json()
    assert result["handwriting_analysis"]["analysis_source"] == "arithmetic_nth_term_rule"
    assert result["handwriting_analysis"]["checker_authoritative"] is True
    assert result["correct"] is False and result["is_process_correct"] is False
    assert "$n-1$" in result["reply"]
    assert "expected_answer" not in result["handwriting_analysis"]
    assert issued["correct_answer"] not in result["reply"]
