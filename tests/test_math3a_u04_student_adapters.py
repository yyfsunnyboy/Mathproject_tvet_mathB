"""Review-only Unit 4 student wiring, no external vision/tutor or production DB."""
from base64 import b64encode
from io import BytesIO

from PIL import Image, ImageDraw

from agent_domains_candidate.math3a_u04_superposition import source_contracts
from core import math3a_u04_candidate_runtime as runtime
from core.handwriting_ai_check import HandwritingCheckContext, build_handwriting_check_response
from core.practice_student_payload import student_question_payload


def _issued(source):
    q = source_contracts.build(source, 0)
    q.update(source_kind="gencode_isolated_candidate", component_id="src_1",
             textbook_example_id=1, problem_type_id=f"m3a_u04_test_{source}",
             correct_answer=q["answer"])
    return q


def test_u04_keyboard_groups_only_for_verified_student_question(monkeypatch):
    from core.practice_keyboard_shortcuts import keyboard_shortcut_groups

    q = _issued("ex1")
    monkeypatch.setattr(runtime, "is_verified_question", lambda data: data is q)
    monkeypatch.setattr(runtime, "catalog", lambda: {"isolated_math3a_u04_candidate": True})
    assert keyboard_shortcut_groups(q) == ["superposition"]
    assert keyboard_shortcut_groups(dict(q)) is None
    assert "correct_answer" not in student_question_payload(q)
    assert "tutor_hints" not in student_question_payload(q)

    q = _issued("ex6")
    assert keyboard_shortcut_groups(q) == ["radian_entry"]
    q = _issued("b2")
    assert keyboard_shortcut_groups(q) == []  # all necessary scalar keys are on the base keypad


def test_u04_synthetic_work_reuses_verified_math_and_rejects_false_step(monkeypatch):
    q = _issued("b2")
    monkeypatch.setattr(runtime, "is_verified_question", lambda data: data is q)
    monkeypatch.setattr(runtime, "catalog", lambda: {"isolated_math3a_u04_candidate": True})
    context = HandwritingCheckContext(
        skill_id=q["skill_id"], question_text=q["question_text"],
        problem_type_id=q["problem_type_id"], answer_contract=q["answer_contract"],
        correct_answer=q["correct_answer"], presentation_mode="multiple_inputs",
        verified_math3a_u04_grader=lambda value: runtime.grade(q, value)["correct"],
    )
    answered = dict(q["correct_answer"])
    one_missing = dict(answered)
    del one_missing[next(iter(one_missing))]
    img = Image.new("RGB", (160, 100), "white")
    ImageDraw.Draw(img).line((15, 18, 130, 65), fill="black", width=5)
    encoded = BytesIO()
    img.save(encoded, "PNG")
    png = b64encode(encoded.getvalue()).decode()

    def outcome(answer, equation):
        return build_handwriting_check_response(image_base64=png, ctx=context, ai_result={
            "recognized_answer": answer, "recognized_steps": [equation], "mode": "solution_with_steps",
            "confidence": 0.99, "completion_state": "completed", "process_correct": True,
        })

    assert outcome(answered, "2+2=4")["is_correct"] is True
    wrong_process = outcome(answered, "2+2=5")
    assert wrong_process["completion_state"] == "needs_process_revision"
    assert not wrong_process["should_record_attempt"]
    incomplete = outcome(one_missing, "2+2=4")
    assert incomplete["completion_state"] == "in_progress"
    assert not incomplete["should_record_attempt"]


def test_u04_tutor_filters_partial_answer_and_reports_actual_missing_labels(monkeypatch):
    from core.routes.analysis import (_handwriting_missing_part_feedback, _math3a_u04_tutor_answers,
                                      _tutor_reply_compliance)
    q = _issued("b2")
    monkeypatch.setattr(runtime, "is_verified_question", lambda data: data is q)
    monkeypatch.setattr(runtime, "catalog", lambda: {"isolated_math3a_u04_candidate": True})
    expected = q["correct_answer"]
    known = _math3a_u04_tutor_answers(q)
    assert known and _math3a_u04_tutor_answers(dict(q)) == ()
    assert _tutor_reply_compliance("\u8acb\u7d66\u6211\u63d0\u793a", f"\u7b54\u6848\u662f {known[0]}",
                                   str(expected), "", False, scoped_answers=known) == "over_reveal"
    parts = q["answer_contract"]["parts"]
    first, *remaining = parts
    feedback = _handwriting_missing_part_feedback(
        [(first["key"], "", first["label"], expected[first["key"]])]
        + [(part["key"], "", part["label"], "") for part in remaining], q,
    )
    assert feedback and remaining[0]["label"] in feedback
