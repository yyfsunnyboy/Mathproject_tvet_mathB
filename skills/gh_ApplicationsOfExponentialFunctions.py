from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_ApplicationsOfExponentialFunctions'
GENERATOR_KEYS = ['src_2101505', 'src_2101510', 'src_2101506', 'src_2101511', 'src_2101507', 'src_2101512', 'src_2101508', 'src_2101513', 'src_2101509', 'src_2101514', 'src_2101515', 'src_2101516', 'src_2101517', 'src_2101518', 'src_2101519', 'src_2101520', 'src_2101521', 'src_2101522']
GENERATOR_SPECS = [{'textbook_example_id': 2101505, 'component_id': 'src_2101505', 'generator_key': 'src_2101505', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_solve_common_base_and_positive_substitution', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 8, 'source_order': 8, 'sampling_weight': 1.0}, {'textbook_example_id': 2101510, 'component_id': 'src_2101510', 'generator_key': 'src_2101510', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_solve_quadratic_exponent_and_two_positive_roots', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 9, 'source_order': 9, 'sampling_weight': 1.0}, {'textbook_example_id': 2101506, 'component_id': 'src_2101506', 'generator_key': 'src_2101506', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_compare_values_decreasing_base', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 10, 'source_order': 10, 'sampling_weight': 1.0}, {'textbook_example_id': 2101511, 'component_id': 'src_2101511', 'generator_key': 'src_2101511', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_compare_radicals_with_common_base', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 11, 'source_order': 11, 'sampling_weight': 1.0}, {'textbook_example_id': 2101507, 'component_id': 'src_2101507', 'generator_key': 'src_2101507', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_solve_strict_exponential_inequality', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 12, 'source_order': 12, 'sampling_weight': 1.0}, {'textbook_example_id': 2101512, 'component_id': 'src_2101512', 'generator_key': 'src_2101512', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_solve_mixed_endpoint_exponential_inequalities', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 13, 'source_order': 13, 'sampling_weight': 1.0}, {'textbook_example_id': 2101508, 'component_id': 'src_2101508', 'generator_key': 'src_2101508', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'example', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u05_estimate_strict_decay_age', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 14, 'source_order': 14, 'sampling_weight': 1.0}, {'textbook_example_id': 2101513, 'component_id': 'src_2101513', 'generator_key': 'src_2101513', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_derive_strict_decay_threshold', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 15, 'source_order': 15, 'sampling_weight': 1.0}, {'textbook_example_id': 2101509, 'component_id': 'src_2101509', 'generator_key': 'src_2101509', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_simple_and_compound_interest', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 16, 'source_order': 16, 'sampling_weight': 1.0}, {'textbook_example_id': 2101514, 'component_id': 'src_2101514', 'generator_key': 'src_2101514', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_compare_rounded_interest_difference', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 17, 'source_order': 17, 'sampling_weight': 1.0}, {'textbook_example_id': 2101515, 'component_id': 'src_2101515', 'generator_key': 'src_2101515', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_worksheet_08_task', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 25, 'source_order': 25, 'sampling_weight': 1.0}, {'textbook_example_id': 2101516, 'component_id': 'src_2101516', 'generator_key': 'src_2101516', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_worksheet_09_task', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 26, 'source_order': 26, 'sampling_weight': 1.0}, {'textbook_example_id': 2101517, 'component_id': 'src_2101517', 'generator_key': 'src_2101517', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_worksheet_10_task', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 27, 'source_order': 27, 'sampling_weight': 1.0}, {'textbook_example_id': 2101518, 'component_id': 'src_2101518', 'generator_key': 'src_2101518', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_worksheet_11_task', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 28, 'source_order': 28, 'sampling_weight': 1.0}, {'textbook_example_id': 2101519, 'component_id': 'src_2101519', 'generator_key': 'src_2101519', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_worksheet_12_task', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 29, 'source_order': 29, 'sampling_weight': 1.0}, {'textbook_example_id': 2101520, 'component_id': 'src_2101520', 'generator_key': 'src_2101520', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_worksheet_13_task', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 30, 'source_order': 30, 'sampling_weight': 1.0}, {'textbook_example_id': 2101521, 'component_id': 'src_2101521', 'generator_key': 'src_2101521', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_worksheet_14_task', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 31, 'source_order': 31, 'sampling_weight': 1.0}, {'textbook_example_id': 2101522, 'component_id': 'src_2101522', 'generator_key': 'src_2101522', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_worksheet_15_task', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 32, 'source_order': 32, 'sampling_weight': 1.0}]


def _resolve_v3_package_root() -> str:
    """Resolve V3 house root from this facade location: skills/ -> <root>/agent_skills_v3."""
    return str((Path(__file__).resolve().parent.parent / "agent_skills_v3").resolve())


def generate(
    level: int = 1,
    seed: int | None = None,
    difficulty: int | str | None = None,
    **kwargs: Any,
) -> dict[str, Any]:
    return dispatch_generate(
        SKILL_ID,
        GENERATOR_KEYS,
        GENERATOR_SPECS,
        v3_package_root=_resolve_v3_package_root(),
        level=level,
        seed=seed,
        difficulty=difficulty,
        **kwargs,
    )


def check(
    user_answer: Any,
    correct_answer: Any,
    question_payload: dict[str, Any] | None = None,
) -> Any:
    return dispatch_check(
        user_answer,
        correct_answer,
        question_payload=question_payload,
        v3_package_root=_resolve_v3_package_root(),
        skill_id=SKILL_ID,
    )


def get_hint(step: int, question_payload: dict[str, Any] | None = None) -> str:
    return dispatch_get_hint(
        step,
        question_payload=question_payload,
        v3_package_root=_resolve_v3_package_root(),
        skill_id=SKILL_ID,
    )
