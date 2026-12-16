from core.handwriting_ai_check import HandwritingCheckContext, build_handwriting_check_response
from skills.gh_Sequence import generate


def _build(answer, steps=(), *, component="src_12681", **extra):
    q = generate(seed=23, component_id="src_12681")
    ctx = HandwritingCheckContext(
        component_id=component, skill_id=q["skill_id"], problem_type_id=q["problem_type_id"],
        question_text=q["question_text"], answer_type=q["answer_type"],
        correct_answer=q["correct_answer"], answer_contract=q["answer_contract"],
    )
    return build_handwriting_check_response(
        image_base64="data:image/png;base64,ink", ctx=ctx,
        ai_result=dict(recognized_answer=answer, recognized_steps=list(steps), confidence=.98,
                       process_correct=True, mode="solution_with_steps", **extra),
    )


def test_two_numbered_groups_fill_exactly_three_fields_and_missing_can_be_repaired():
    incomplete = _build("(1) 44, -5")
    assert incomplete["normalized_answer"] == {"part_1":"44","part_2":"-5","part_3":""}
    assert incomplete["completion_state"] == "in_progress"
    assert not incomplete["should_record_attempt"]
    complete = _build("(1) 44, -5\n(2) 10", ["44 - 9 * 5 = -1"])
    assert complete["normalized_answer"] == {"part_1":"44","part_2":"-5","part_3":"10"}
    assert complete["is_correct"] and complete["should_record_attempt"]
    extra = _build("(1) 44, -5, 9\n(2) 10")
    assert not extra["should_record_attempt"]


def test_wrong_explicit_exact_equality_blocks_recording_correct_final_answer():
    recognized = {"part_1":"44","part_2":"-5","part_3":"10"}
    blocked = _build(recognized, ["2 + 3 = 9"])
    assert blocked["completion_state"] == "needs_process_revision"
    assert blocked["final_answer_correct"] is True
    assert blocked["first_error_step"] == 1
    assert not blocked["process_correct"] and not blocked["should_record_attempt"]
    fixed = _build(recognized, ["2 + 3 = 5"])
    assert fixed["is_correct"] and fixed["should_record_attempt"]
    other = _build(recognized, ["2 + 3 = 9"], component="src_12345")
    assert other["is_correct"], "do not apply the Math2-only guard to another component"
