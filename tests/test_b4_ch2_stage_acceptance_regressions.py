"""Regression coverage for Chapter 2 stems that omitted mathematical givens."""
from fractions import Fraction
from itertools import permutations
import re

import pytest

from core.vocational_math_b4.services.question_router import chap2_problem_type_specs, generate_for_chap2_skill


@pytest.mark.parametrize("seed, context, expected", [(1, "ring_toss_game", 5), (9, "dart_game_a", -1)])
def test_expected_net_profit_can_be_recomputed_from_the_stem(seed, context, expected):
    payload = generate_for_chap2_skill(
        skill_id="vh_數學B4_ApplicationsOfExpectation",
        problem_type_id="expectation_word_problem_profit_fairness",
        level=1,
        seed=seed,
    )
    stem = payload["question_text"]
    # Use only the posted fee, outcomes, and probabilities to rebuild the answer.
    fee_match = re.search(r"須(?:先)?付(?:入場費)? \$([0-9]+)\$ 元", stem)
    assert fee_match
    fee = int(fee_match[1])
    outcomes = re.findall(r"\$([0-9]+)\$ 元（機率為 \$\\dfrac\{([0-9]+)\}\{([0-9]+)\}\$）", stem)
    assert payload["parameters"]["context_id"] == context
    assert len(outcomes) == 3
    assert sum(Fraction(int(n), int(d)) for _, n, d in outcomes) == 1
    result = sum((int(reward) - fee) * Fraction(int(n), int(d)) for reward, n, d in outcomes)
    assert result == expected == Fraction(payload["answer"])


@pytest.mark.parametrize(
    "seed, first, second, noun, answer",
    [
        (0, "藍球", "藍球", "顆", "5/7"),
        (1, "紅球", "藍球", "顆", "1/2"),
        (2, "偶數號碼牌", "奇數號碼牌", "張", "3/5"),
        (3, "白球", "紅球", "顆", "3/5"),
    ],
)
def test_no_replacement_stem_names_the_second_outcome_without_implying_it_matches_first(
    seed, first, second, noun, answer,
):
    payload = generate_for_chap2_skill(
        skill_id="vh_數學B4_ConditionalProbability",
        problem_type_id="without_replacement_conditional_probability",
        level=1,
        seed=seed,
    )
    assert f"第一{noun}為{first}，第二{noun}為{second}" in payload["question_text"]
    assert payload["answer"] == answer



def test_advanced_duty_schedule_probability_matches_all_five_student_schedules():
    skill = "vh_數學B4_ProbabilityDefinition"
    type_id = "duty_schedule_avoidance_probability"
    days = ("星期一", "星期二", "星期三", "星期四", "星期五")
    schedules = tuple(permutations(days))
    seen = set()
    source_case_verified = False
    for seed in range(25):
        result = generate_for_chap2_skill(
            skill_id=skill, seed=seed, problem_type_id=type_id, seen_parameter_tuples=seen,
        )
        tail = result["question_text"].split("甲、乙兩人都不在", 1)[1]
        forbidden = {day for day in days if day in tail}
        matches = sum(first not in forbidden and second not in forbidden for first, second, *_ in schedules)
        assert Fraction(result["answer"]) == Fraction(matches, len(schedules))
        assert result["problem_type_id"] == type_id
        assert result["choices"] == []
        assert "textbook_example_3722" in result["source_style_refs"]
        if forbidden == {"星期二", "星期三"}:
            assert result["answer"] == "3/10"
            source_case_verified = True
    assert source_case_verified
    assert len(seen) == 25


def test_advanced_duty_schedule_requires_explicit_selection_to_preserve_legacy_routing():
    skill = "vh_數學B4_ProbabilityDefinition"
    selected = {generate_for_chap2_skill(skill_id=skill, seed=seed)["problem_type_id"] for seed in range(12)}
    assert selected == {"classical_probability_fraction", "dice_coin_probability_count"}
    assert {spec["problem_type_id"] for spec in chap2_problem_type_specs(skill)} == selected
