from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_MatrixAdditionSubtractionScalarMultiplication'
GENERATOR_KEYS = ['src_2102038', 'src_2102043', 'src_2102039', 'src_2102044', 'src_2102040', 'src_2102045', 'src_2102041', 'src_2102046', 'src_2102042', 'src_2102047', 'src_2102048', 'src_2102049', 'src_2102050']
GENERATOR_SPECS = [{'textbook_example_id': 2102038, 'component_id': 'src_2102038', 'generator_key': 'src_2102038', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_matrix_addition', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 6, 'source_order': 6, 'sampling_weight': 1.0}, {'textbook_example_id': 2102043, 'component_id': 'src_2102043', 'generator_key': 'src_2102043', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_matrix_addition', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 7, 'source_order': 7, 'sampling_weight': 1.0}, {'textbook_example_id': 2102039, 'component_id': 'src_2102039', 'generator_key': 'src_2102039', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_matrix_subtraction_both_orders', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 8, 'source_order': 8, 'sampling_weight': 1.0}, {'textbook_example_id': 2102044, 'component_id': 'src_2102044', 'generator_key': 'src_2102044', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_matrix_subtraction_both_orders', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 9, 'source_order': 9, 'sampling_weight': 1.0}, {'textbook_example_id': 2102040, 'component_id': 'src_2102040', 'generator_key': 'src_2102040', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_unknown_matrix_from_sum', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 10, 'source_order': 10, 'sampling_weight': 1.0}, {'textbook_example_id': 2102045, 'component_id': 'src_2102045', 'generator_key': 'src_2102045', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_unknown_matrix_from_difference', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 11, 'source_order': 11, 'sampling_weight': 1.0}, {'textbook_example_id': 2102041, 'component_id': 'src_2102041', 'generator_key': 'src_2102041', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_scalar_multiple_and_linear_combination', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 12, 'source_order': 12, 'sampling_weight': 1.0}, {'textbook_example_id': 2102046, 'component_id': 'src_2102046', 'generator_key': 'src_2102046', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_scalar_multiple_and_linear_combination', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 13, 'source_order': 13, 'sampling_weight': 1.0}, {'textbook_example_id': 2102042, 'component_id': 'src_2102042', 'generator_key': 'src_2102042', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_unknown_matrix_from_scaled_equation', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 14, 'source_order': 14, 'sampling_weight': 1.0}, {'textbook_example_id': 2102047, 'component_id': 'src_2102047', 'generator_key': 'src_2102047', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_unknown_matrix_on_both_sides', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 15, 'source_order': 15, 'sampling_weight': 1.0}, {'textbook_example_id': 2102048, 'component_id': 'src_2102048', 'generator_key': 'src_2102048', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_assessment_scalar_multiplication_statement', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 37, 'source_order': 37, 'sampling_weight': 1.0}, {'textbook_example_id': 2102049, 'component_id': 'src_2102049', 'generator_key': 'src_2102049', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_assessment_addition_and_linear_combination', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 42, 'source_order': 42, 'sampling_weight': 1.0}, {'textbook_example_id': 2102050, 'component_id': 'src_2102050', 'generator_key': 'src_2102050', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_assessment_unknown_matrix_equation', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 43, 'source_order': 43, 'sampling_weight': 1.0}]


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
