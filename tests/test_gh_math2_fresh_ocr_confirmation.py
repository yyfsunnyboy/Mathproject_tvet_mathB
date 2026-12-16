from dataclasses import replace

import pytest

from core.handwriting_ai_check import HandwritingCheckContext, build_handwriting_check_response
from core.routes import adaptive_api
from skills.gh_Sequence import generate


def test_fresh_math2_ocr_prompt_has_no_old_ink(monkeypatch):
    import core.ai_analyzer as analyzer

    seen = {}
    monkeypatch.setattr(analyzer, "analyze", lambda **kwargs: seen.update(kwargs) or {})
    monkeypatch.setattr(adaptive_api, "format_ai_context_for_prompt", lambda _: "ERASED 29")
    ctx = HandwritingCheckContext(
        component_id="src_12681", skill_id="gh_Sequence", question_text="Current question"
    )
    adaptive_api._call_ai_handwriting_checker({"image_base64":"new-image"}, ctx)
    assert seen["context"] == "Current question"
    assert seen["image_data_url"] == "new-image"
    ctx = replace(ctx, component_id="src_12345")
    adaptive_api._call_ai_handwriting_checker({"image_base64":"another-image"}, ctx)
    assert "ERASED 29" in seen["context"]


@pytest.mark.parametrize("label", ["a1", "a₁", "a_{1}"])
def test_grouped_named_recognition_and_uncertainty_never_records(label):
    q = generate(seed=23, component_id="src_12681")
    ctx = HandwritingCheckContext(component_id=q["component_id"], skill_id=q["skill_id"],
        problem_type_id=q["problem_type_id"], answer_type=q["answer_type"],
        answer_contract=q["answer_contract"], correct_answer=q["correct_answer"])
    result = build_handwriting_check_response(image_base64="data:image/png;base64,ink", ctx=ctx,
        ai_result={"recognized_answer":f"(1) d=-3, {label}=50\n(2) n=18", "confidence":.98,
                   "mode":"solution_with_steps","recognition_uncertain":True})
    assert result["confirmation_answer"] == {"part_1":"50","part_2":"-3","part_3":"18"}
    assert result["process_correct"] is None
    assert result["final_answer_correct"] is None and not result["should_record_attempt"]


def test_unit8_uncertain_scalar_preserves_editable_transcription():
    ctx = HandwritingCheckContext(component_id="src_12940", skill_id="gh_VarianceAndStandardDeviation",
        answer_type="rational", correct_answer="42")
    result = build_handwriting_check_response(image_base64="data:image/png;base64,ink", ctx=ctx,
        ai_result={"recognized_answer":"41", "mode":"final_answer_only","confidence":.98,
                   "recognition_uncertain":True, "verification_transcription":"42"})
    assert result["confirmation_answer"] == "41"
    assert result["recognition_alternative"] == "42"
    assert result["final_answer_correct"] is None and not result["should_record_attempt"]

def test_explicit_named_ocr_line_from_real_provider_maps_without_sub_question_numbers():
    q = generate(seed=23, component_id="src_12681")
    ctx = HandwritingCheckContext(component_id=q["component_id"], skill_id=q["skill_id"],
        problem_type_id=q["problem_type_id"], answer_type=q["answer_type"],
        answer_contract=q["answer_contract"], correct_answer=q["correct_answer"])
    def read(text):
        return build_handwriting_check_response(image_base64="data:image/png;base64,ink", ctx=ctx,
            ai_result={"recognized_answer":text, "confidence":.98, "mode":"final_answer_only"})
    good = read("n=10, a₁=44, d=−5")
    assert good["normalized_answer"] == {"part_1":"44","part_2":"-5","part_3":"10"}
    assert good["is_correct"] is True and good["should_record_attempt"] is True
    assert read("a1=44, d=-5")["should_record_attempt"] is False
    assert read("a1=100, a1=44, d=-5, n=10")["should_record_attempt"] is False
