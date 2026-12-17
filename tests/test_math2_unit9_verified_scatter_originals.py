from core.gencode.answer_grading import grade_answer_for_current_question
from core.math2_verified_scatter_originals import ORIGINALS, load_verified_scatter_media
from core.practice_student_payload import student_question_payload


def _payload(rid):
    data = ORIGINALS[rid]["practice"]
    return {**data, "correct_answer": data["answer"], "answer_type": data["answer_contract"]["answer_type"]}


def test_exact_rank_is_order_sensitive_and_has_no_public_key():
    q = _payload(12954)
    skill = "gh_CorrelationCoefficient"
    correct = dict(part_1="D", part_2="B", part_3="A", part_4="C")
    assert grade_answer_for_current_question(correct, q, skill)["correct"]
    for wrong in (dict(correct, part_2="A", part_3="B"), dict(correct, part_2="D")):
        assert grade_answer_for_current_question(wrong, q, skill)["correct"] is False
    public = student_question_payload(q)
    assert "answer" not in public and "correct_answer" not in public
    assert all("expected_answer" not in p for p in public["answer_contract"]["parts"])


def test_original_prediction_checks_both_parts_and_requested_rounding():
    q = _payload(12963)
    skill = "gh_LeastSquaresMethodAndRegressionLine"
    assert grade_answer_for_current_question(dict(part_1="A", part_2="168.0"), q, skill)["correct"]
    for wrong in (dict(part_1="B", part_2="168"), dict(part_1="A", part_2="168.24"), dict(part_1="A")):
        assert grade_answer_for_current_question(wrong, q, skill)["correct"] is False


def test_unverified_or_absent_figure_never_supplies_media(tmp_path):
    for spec in ORIGINALS.values():
        assert load_verified_scatter_media(tmp_path, spec) == []
