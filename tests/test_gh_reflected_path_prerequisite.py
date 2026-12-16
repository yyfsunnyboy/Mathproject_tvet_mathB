
def test_reflection_setup_prepares_for_but_does_not_copy_assessment():
    from fractions import Fraction
    from core.gencode.answer_grading import grade_answer_for_current_question
    from skills.gh_ParallelAndPerpendicularLines import generate

    skill = "gh_ParallelAndPerpendicularLines"
    for seed in range(20):
        q = generate(component_id="src_12418_reflection_path", seed=seed)
        assert "AP=A'P" in q["question_text"]
        assert "最短距離為何" not in q["question_text"]
        source = q["math_core"]["givens"]["items"][1]
        a, b = source["a"], source["b"]
        x = a[0] + Fraction(a[1], a[1]+b[1])*(b[0]-a[0])
        parts = q["answer_contract"]["parts"]
        keys = [part["key"] for part in parts]
        assert len(keys) == 2 and q["textbook_example_id"] == 12418
        good = dict(zip(keys, [f"({a[0]},{-a[1]})", f"({x},0)"]))
        assert grade_answer_for_current_question(good, q, skill)["correct"]
        assert not grade_answer_for_current_question({**good, keys[1]: "(999,0)"}, q, skill)["correct"]
