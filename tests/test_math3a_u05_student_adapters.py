"""Review-only Unit 05 student adapters. No external provider or production database."""
from base64 import b64encode
from io import BytesIO

from flask import Flask, session
from PIL import Image, ImageDraw

from core import math3a_u05_candidate_runtime as runtime
from core.handwriting_ai_check import HandwritingCheckContext, build_handwriting_check_response
from core.practice_keyboard_shortcuts import keyboard_shortcut_groups
from core.practice_question_store import persist_current_question
from core.practice_student_payload import student_question_payload


def _payload(*checkers, sid=2101517):
    return {
        "skill_id": "gh_ApplicationsOfExponentialFunctions", "component_id": f"src_{sid}",
        "textbook_example_id": sid, "problem_type_id": "m3a_u05_keyboard_review",
        "source_kind": "gencode_promoted", "graded": True,
        "question_text": "Solve the two independent inequalities.",
        "presentation_mode": "multiple_inputs",
        "correct_answer": {"p1": "x<4", "p2": "x>9"},
        "answer_contract": {
            "checker_key": "math3a_u05_verified_answer_checker",
            "parts": [{"key": f"p{i}", "label": f"({i})", "checker": t}
                      for i, t in enumerate(checkers, 1)],
        },
    }


def test_u05_palette_is_bound_to_contract_not_answer_or_endpoints(monkeypatch):
    monkeypatch.setattr(runtime, "is_verified_question", lambda q: q.get("textbook_example_id") == 2101517)
    q = _payload("solution_set", "solution_set")
    assert keyboard_shortcut_groups(q) == ["exponential_inequality", "interval", "nth_root"]
    assert keyboard_shortcut_groups(dict(q, correct_answer={"p1": "[8,inf)", "p2": "(-inf,0)"})) == keyboard_shortcut_groups(q)
    assert keyboard_shortcut_groups(_payload("ordering")) == ["relation", "coefficients"]
    assert keyboard_shortcut_groups(_payload("exponential_function")) == ["exponential_x", "nth_root"]
    assert keyboard_shortcut_groups(_payload("multi_choice")) == []
    assert keyboard_shortcut_groups(_payload("solution_set", sid=42)) is None
    assert not {"answer", "correct_answer", "reference_image", "tutor_hints"} & student_question_payload(q).keys()


def test_u05_stored_contract_protects_cookie_and_tutor(monkeypatch):
    from core.routes.analysis import _math3a_u05_tutor_answers, _tutor_reply_compliance

    app = Flask("u05-adapter-store")
    app.secret_key = "scratch-only"
    q = _payload("solution_set", "single_choice")
    monkeypatch.setattr(runtime, "is_verified_question", lambda stored: (
        stored.get("answer_contract", {}).get("checker_key") == "math3a_u05_verified_answer_checker"))
    with app.test_request_context("/"):
        _, stored = persist_current_question(q["skill_id"], q)
        assert "current_answer" not in session
        assert "source_kind" not in stored
        hidden = _math3a_u05_tutor_answers(stored)
        assert hidden == ("x<4",)
        assert _math3a_u05_tutor_answers(dict(stored, answer_contract={})) == ()
        assert _tutor_reply_compliance("\u53ea\u7d66\u6211\u63d0\u793a", "\u7b54\u6848\u662f x<4", "", "", False,
                                       scoped_answers=hidden) == "over_reveal"


def test_u05_ocr_checks_partial_revised_and_false_work_with_exact_contract():
    from agent_domains_candidate.math3a_u05_exponential_functions.checkers import grade_details

    q = _payload("solution_set", "solution_set")
    expected = dict(q["correct_answer"])
    grade_q = dict(q, answer=expected)
    ctx = HandwritingCheckContext(
        skill_id=q["skill_id"], question_text=q["question_text"], presentation_mode="multiple_inputs",
        answer_contract=q["answer_contract"], correct_answer=expected,
        verified_math3a_u05_grader=lambda answer: grade_details(grade_q, answer)[0],
    )
    img = Image.new("RGB", (160, 100), "white")
    ImageDraw.Draw(img).line((12, 15, 139, 70), fill="black", width=5)
    out = BytesIO()
    img.save(out, "PNG")
    png = b64encode(out.getvalue()).decode("ascii")

    def run(answer, step):
        return build_handwriting_check_response(image_base64=png, ctx=ctx, ai_result={
            "recognized_answer": answer, "recognized_steps": [step], "mode": "solution_with_steps",
            "confidence": 0.99, "completion_state": "completed", "process_correct": True,
        })

    assert run({"p1": "(-inf,4)"}, "2+2=4")["completion_state"] == "in_progress"
    equivalent = {"p1": "(-inf,4)", "p2": "(9,inf)"}
    wrong_work = run(equivalent, "2+2=5")
    assert wrong_work["completion_state"] == "needs_process_revision" and not wrong_work["should_record_attempt"]
    assert run(equivalent, "2+2=4")["is_correct"] is True



def test_u05_public_stem_deduplicates_only_verified_diagram_choices(monkeypatch):
    q = dict(_payload("multi_choice", sid=2101504),
             skill_id="gh_ExponentialFunctionsAndTheirGraphs", question_text="Given graph.\n(1) Inline option",
             choices=[{"label": "1", "text": "Clickable option", "correct": True}])
    monkeypatch.setattr(runtime, "is_verified_question", lambda data: data.get("textbook_example_id") == 2101504)
    public = student_question_payload(q)
    assert public["question_text"] == "Given graph."
    assert public["choices"] == [{"label": "1", "text": "Clickable option"}]
    assert student_question_payload(dict(q, textbook_example_id=42))["question_text"] == q["question_text"]
    # The trusted stem, source identity and key are unchanged for grading/audit.
    assert q["question_text"].endswith("Inline option") and q["choices"][0]["correct"] is True


def test_u05_original_drawing_keeps_reference_out_of_cookie_and_public_payload():
    q = dict(_payload("manual_drawing", sid=2101491), skill_id="gh_ExponentialFunctionsAndTheirGraphs",
             problem_type_id="", source_kind="textbook_example", check_mode="ungraded_self_study", graded=False,
             reference_image="data:image/png;base64,DO_NOT_EMIT", correct_answer="DO_NOT_EMIT")
    app = Flask("u05-ungraded-adapter-store")
    app.secret_key = "scratch-only"
    with app.test_request_context("/"):
        persist_current_question(q["skill_id"], q)
        assert "current_answer" not in session
        assert "DO_NOT_EMIT" not in repr(student_question_payload(q))
