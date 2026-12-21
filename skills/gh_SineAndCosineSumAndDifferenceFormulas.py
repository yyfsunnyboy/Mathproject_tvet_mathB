from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_SineAndCosineSumAndDifferenceFormulas'
GENERATOR_KEYS = ['src_2101420', 'src_2101423', 'src_2101421', 'src_2101424', 'src_2101422', 'src_2101425', 'src_2101429', 'src_2101433', 'src_2101437', 'src_2101426', 'src_2101439', 'src_2101427', 'src_2101428']
GENERATOR_SPECS = [{'textbook_example_id': 2101420, 'component_id': 'src_2101420', 'generator_key': 'src_2101420', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u03_sum_angle_sine_cosine', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 1, 'source_order': 1, 'sampling_weight': 1.0}, {'textbook_example_id': 2101423, 'component_id': 'src_2101423', 'generator_key': 'src_2101423', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u03_sum_angle_sine_cosine', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 2, 'source_order': 2, 'sampling_weight': 1.0}, {'textbook_example_id': 2101421, 'component_id': 'src_2101421', 'generator_key': 'src_2101421', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u03_difference_angle_sine_cosine', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 3, 'source_order': 3, 'sampling_weight': 1.0}, {'textbook_example_id': 2101424, 'component_id': 'src_2101424', 'generator_key': 'src_2101424', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u03_difference_angle_sine_cosine', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 4, 'source_order': 4, 'sampling_weight': 1.0}, {'textbook_example_id': 2101422, 'component_id': 'src_2101422', 'generator_key': 'src_2101422', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u03_cofunction_then_sum_difference', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 5, 'source_order': 5, 'sampling_weight': 1.0}, {'textbook_example_id': 2101425, 'component_id': 'src_2101425', 'generator_key': 'src_2101425', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u03_cofunction_then_sum_difference', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 6, 'source_order': 6, 'sampling_weight': 1.0}, {'textbook_example_id': 2101429, 'component_id': 'src_2101429', 'generator_key': 'src_2101429', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u03_quadrant_sum_difference', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 7, 'source_order': 7, 'sampling_weight': 1.0}, {'textbook_example_id': 2101433, 'component_id': 'src_2101433', 'generator_key': 'src_2101433', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u03_quadrant_sum_difference', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 8, 'source_order': 8, 'sampling_weight': 1.0}, {'textbook_example_id': 2101437, 'component_id': 'src_2101437', 'generator_key': 'src_2101437', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u03_worksheet_01_task', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 26, 'source_order': 26, 'sampling_weight': 1.0}, {'textbook_example_id': 2101426, 'component_id': 'src_2101426', 'generator_key': 'src_2101426', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u03_worksheet_02_task', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 27, 'source_order': 27, 'sampling_weight': 1.0}, {'textbook_example_id': 2101439, 'component_id': 'src_2101439', 'generator_key': 'src_2101439', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u03_worksheet_06_task', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 31, 'source_order': 31, 'sampling_weight': 1.0}, {'textbook_example_id': 2101427, 'component_id': 'src_2101427', 'generator_key': 'src_2101427', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u03_worksheet_07_task', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 32, 'source_order': 32, 'sampling_weight': 1.0}, {'textbook_example_id': 2101428, 'component_id': 'src_2101428', 'generator_key': 'src_2101428', 'presentation_mode': 'multi_choice', 'response_mode': 'multi_choice', 'interaction_type': 'multi_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label_set', 'answer_value_type': 'choice_label_set', 'problem_type_id': 'm3a_u03_worksheet_15_task', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 40, 'source_order': 40, 'sampling_weight': 1.0}]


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
