from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_InverseOfSecondOrderMatrix'
GENERATOR_KEYS = ['src_2102074', 'src_2102071', 'src_2102075', 'src_2102072', 'src_2102076', 'src_2102073', 'src_2102077', 'src_2102078', 'src_2102079', 'src_2102080', 'src_2102081', 'src_2102082', 'src_2102069', 'src_2102083', 'src_2102084']
GENERATOR_SPECS = [{'textbook_example_id': 2102074, 'component_id': 'src_2102074', 'generator_key': 'src_2102074', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_verify_inverse_by_products', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 30, 'source_order': 30, 'sampling_weight': 1.0}, {'textbook_example_id': 2102071, 'component_id': 'src_2102071', 'generator_key': 'src_2102071', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_inverse_of_second_order_matrix', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 31, 'source_order': 31, 'sampling_weight': 1.0}, {'textbook_example_id': 2102075, 'component_id': 'src_2102075', 'generator_key': 'src_2102075', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_inverse_of_second_order_matrix', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 32, 'source_order': 32, 'sampling_weight': 1.0}, {'textbook_example_id': 2102072, 'component_id': 'src_2102072', 'generator_key': 'src_2102072', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_invertible_and_singular_matrices', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 33, 'source_order': 33, 'sampling_weight': 1.0}, {'textbook_example_id': 2102076, 'component_id': 'src_2102076', 'generator_key': 'src_2102076', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_invertible_and_singular_matrices', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 34, 'source_order': 34, 'sampling_weight': 1.0}, {'textbook_example_id': 2102073, 'component_id': 'src_2102073', 'generator_key': 'src_2102073', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_left_matrix_equation_with_column_vector', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 35, 'source_order': 35, 'sampling_weight': 1.0}, {'textbook_example_id': 2102077, 'component_id': 'src_2102077', 'generator_key': 'src_2102077', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_left_matrix_equation_with_column_vector', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 36, 'source_order': 36, 'sampling_weight': 1.0}, {'textbook_example_id': 2102078, 'component_id': 'src_2102078', 'generator_key': 'src_2102078', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_assessment_rotation_inverse_statement', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 39, 'source_order': 39, 'sampling_weight': 1.0}, {'textbook_example_id': 2102079, 'component_id': 'src_2102079', 'generator_key': 'src_2102079', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_assessment_parameter_for_singular_matrix', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 47, 'source_order': 47, 'sampling_weight': 1.0}, {'textbook_example_id': 2102080, 'component_id': 'src_2102080', 'generator_key': 'src_2102080', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_assessment_left_matrix_equation', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 48, 'source_order': 48, 'sampling_weight': 1.0}, {'textbook_example_id': 2102081, 'component_id': 'src_2102081', 'generator_key': 'src_2102081', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_assessment_recover_common_left_factor', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 49, 'source_order': 49, 'sampling_weight': 1.0}, {'textbook_example_id': 2102082, 'component_id': 'src_2102082', 'generator_key': 'src_2102082', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_assessment_matrix_equation_with_identity_term', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 50, 'source_order': 50, 'sampling_weight': 1.0}, {'textbook_example_id': 2102069, 'component_id': 'src_2102069', 'generator_key': 'src_2102069', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_assessment_inverse_as_linear_combination', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 51, 'source_order': 51, 'sampling_weight': 1.0}, {'textbook_example_id': 2102083, 'component_id': 'src_2102083', 'generator_key': 'src_2102083', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_assessment_matrix_from_column_actions_and_factorization', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 53, 'source_order': 53, 'sampling_weight': 1.0}, {'textbook_example_id': 2102084, 'component_id': 'src_2102084', 'generator_key': 'src_2102084', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_assessment_right_matrix_equation_password', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 54, 'source_order': 54, 'sampling_weight': 1.0}]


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
