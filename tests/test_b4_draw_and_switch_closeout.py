from fractions import Fraction
from itertools import permutations

import pytest

from core.b4_practice_policy import b4_staged_types
from core.services.drawing_answer_analysis_service import build_drawing_analysis_prompt, evaluate_histogram
from core.vocational_math_b4.generators.chap2_probability_basic import ordered_switch_event_probability

PROB = "vh_數學B4_ProbabilityDefinition"


def test_ordered_switches_are_counted_without_replacement():
    for seed in (3723, *range(20)):
        p = ordered_switch_event_probability(skill_id=PROB, subskill_id="test", seed=seed)
        a, b = (p["parameters"][key] for key in ("lights", "fans"))
        ordered = list(permutations(range(a + b), 2))
        assert Fraction(p["answer"]) == Fraction(sum(i < a <= j for i, j in ordered), len(ordered))
        assert not p["choices"]
        if seed == 3723:
            assert p["answer"] == "1/3" and (a, b) == (2, 1)
    assert b4_staged_types(PROB)["ordered_switch_event_probability"] == "advanced"


@pytest.mark.parametrize("seed", [0, 3829, 123])
def test_redraw_checks_all_bars_and_rejects_original_or_missing_bars(seed):
    from agent_skills_v3.vh_數學B4_HistogramsAndFrequencyPolygons.components.src_3829.generate import generate
    p = generate(seed=seed)
    spec = p["expected_drawing_spec"]
    before = p["validation_facts"]["original_frequencies"]
    after = spec["expected_values"]
    assert sum(before) == sum(after) == 25 and p["image_base64"]
    assert [y - x for x, y in zip(before, after)] == [0, 0, 1, -1, 0]
    assert p["answer_type"] == "drawing" and not p["choices"] and not p["auto_checkable"]
    assert "right-hand answer grid" in build_drawing_analysis_prompt(question_text=p["question_text"], expected_drawing_spec=spec)
    for heights, want in [(after, True), (before, False), (after[:-1], False), ([], False)]:
        features = {"confidence": .99, "score": .98,
                    "required_elements": {"histogram_bars": bool(heights)},
                    "frequency_polygon": {"detected": False, "estimated_values": []},
                    "histogram": {"detected": bool(heights), "bar_count": len(heights), "estimated_values": heights}}
        assert evaluate_histogram(features, spec)["is_correct"] is want
