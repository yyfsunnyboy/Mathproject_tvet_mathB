"""Chapter 1 normal generation and numeric grader reachability."""
from __future__ import annotations

import importlib

import pytest

from core.vocational_math_b4.services import question_router as router


CASES = [
    (skill, row["problem_type_id"])
    for skill in sorted(router._REGISTRY)
    for row in router.chap1_problem_type_specs(skill)
    if row["problem_type_id"] not in router.ALLOW_MULTIPLE_CHOICE_PROBLEM_TYPES
]


def test_regular_catalog_has_numeric_tasks_but_not_the_two_handwriting_skills():
    skills = {skill for skill, _ in CASES}
    assert len(skills) == 13 and len(CASES) == 34
    assert not router.chap1_problem_type_specs("vh_數學B4_TreeDiagramCounting")
    assert not router.chap1_problem_type_specs("vh_數學B4_PascalTriangle")


@pytest.mark.parametrize("skill, problem_type", CASES)
def test_regular_router_and_facade_grade_issued_numeric_tasks(skill, problem_type):
    module = importlib.import_module(f"skills.{skill}")
    for seed in (7, 19, 41):
        question = router.generate_for_skill(skill_id=skill, seed=seed, problem_type_id=problem_type)
        answer = question.get("answer")
        assert question["skill_id"] == skill
        assert question["problem_type_id"] == problem_type
        assert question["question_text"].strip() and type(answer) is int
        assert question["choices"] == []
        assert module.check(str(answer), answer)["correct"] is True
        assert module.check(str(answer + 1), answer)["correct"] is False


@pytest.mark.parametrize(("suffix", "problem_type", "source_id", "choices", "answer"), [
    ("AdditionPrinciple", "add_principle_single_pick_assessment_choice", 3668, [40, 20, 13, 5], 13),
    ("PermutationOfNonDistinctObjects", "non_distinct_digit_arrangement_assessment_choice",
     3679, [140, 210, 350, 420], 210),
])
def test_source_assessment_has_actual_choices_and_grades_both_ways(suffix, problem_type, source_id, choices, answer):
    skill = f"vh_數學B4_{suffix}"
    assert problem_type in {row["problem_type_id"] for row in router.chap1_problem_type_specs(skill)}
    module = importlib.import_module(f"skills.{skill}")
    question = module.generate(seed=7, problem_type_id=problem_type)
    assert question["skill_id"] == skill
    assert question["problem_type_id"] == problem_type
    assert question["source_style_refs"] == [f"src_{source_id}", "self_assessment"]
    assert question["choices"] == choices and len(set(choices)) == 4
    assert question["correct_answer"] == answer
    assert all(module.check(str(choice), answer)["correct"] == (choice == answer) for choice in choices)
    assert module.generate(seed=7)["choices"] == []



def test_pending_type_stays_reachable_in_legacy_draw_but_not_staged_catalog():
    multiset = "vh_數學B4_PermutationOfNonDistinctObjects"
    repeated = "repeated_permutation_digits"
    issued = [router.generate_for_skill(skill_id=multiset, seed=seed) for seed in (2, 3)]
    assert [question["problem_type_id"] for question in issued] == [
        repeated, "non_distinct_objects_arrangement",
    ]
    assert all(question["router_trace"]["selection_reason"] == "seed_mod_router_balance" for question in issued)
    assert repeated not in {row["problem_type_id"] for row in router.chap1_problem_type_specs(multiset)}
    assert repeated in {
        row["problem_type_id"] for row in router.chap1_problem_type_specs("vh_數學B4_RepeatedPermutation")
    }
