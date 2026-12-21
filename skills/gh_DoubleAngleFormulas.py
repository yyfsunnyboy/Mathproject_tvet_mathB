from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_DoubleAngleFormulas'
GENERATOR_KEYS = ['src_2101432', 'src_2101436', 'src_2101444', 'src_2101446', 'src_2101445', 'src_2101447', 'src_2101448', 'src_2101449', 'src_2101438', 'src_2101450', 'src_2101452', 'src_2101453']
GENERATOR_SPECS = [{'textbook_example_id': 2101432, 'component_id': 'src_2101432', 'generator_key': 'src_2101432', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u03_double_angle_with_quadrant', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 13, 'source_order': 13, 'sampling_weight': 1.0}, {'textbook_example_id': 2101436, 'component_id': 'src_2101436', 'generator_key': 'src_2101436', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u03_double_angle_with_quadrant', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 14, 'source_order': 14, 'sampling_weight': 1.0}, {'textbook_example_id': 2101444, 'component_id': 'src_2101444', 'generator_key': 'src_2101444', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u03_square_sum_or_difference_for_double_angle', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 15, 'source_order': 15, 'sampling_weight': 1.0}, {'textbook_example_id': 2101446, 'component_id': 'src_2101446', 'generator_key': 'src_2101446', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u03_square_sum_or_difference_for_double_angle', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 16, 'source_order': 16, 'sampling_weight': 1.0}, {'textbook_example_id': 2101445, 'component_id': 'src_2101445', 'generator_key': 'src_2101445', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u03_bisector_cosine_double_angle', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 17, 'source_order': 17, 'sampling_weight': 1.0}, {'textbook_example_id': 2101447, 'component_id': 'src_2101447', 'generator_key': 'src_2101447', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u03_bisector_tangent_double_angle', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 18, 'source_order': 18, 'sampling_weight': 1.0}, {'textbook_example_id': 2101448, 'component_id': 'src_2101448', 'generator_key': 'src_2101448', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u03_independent_triple_angle_sine', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 19, 'source_order': 19, 'sampling_weight': 1.0}, {'textbook_example_id': 2101449, 'component_id': 'src_2101449', 'generator_key': 'src_2101449', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u03_worksheet_04_task', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 29, 'source_order': 29, 'sampling_weight': 1.0}, {'textbook_example_id': 2101438, 'component_id': 'src_2101438', 'generator_key': 'src_2101438', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u03_worksheet_05_task', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 30, 'source_order': 30, 'sampling_weight': 1.0}, {'textbook_example_id': 2101450, 'component_id': 'src_2101450', 'generator_key': 'src_2101450', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u03_worksheet_10_task', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 35, 'source_order': 35, 'sampling_weight': 1.0}, {'textbook_example_id': 2101452, 'component_id': 'src_2101452', 'generator_key': 'src_2101452', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u03_worksheet_17_task', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 42, 'source_order': 42, 'sampling_weight': 1.0}, {'textbook_example_id': 2101453, 'component_id': 'src_2101453', 'generator_key': 'src_2101453', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u03_worksheet_18_task', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 43, 'source_order': 43, 'sampling_weight': 1.0}]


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
