from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_AdditionSubtractionAndScalarMultiplicationOfSpaceVectors'
GENERATOR_KEYS = ['src_2101776', 'src_2101778', 'src_2101777', 'src_2101779', 'src_2101780', 'src_2101781', 'src_2101790', 'src_2101782']
GENERATOR_SPECS = [{'textbook_example_id': 2101776, 'component_id': 'src_2101776', 'generator_key': 'src_2101776', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_three_vector_linear_operation_and_length', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 12, 'source_order': 12, 'sampling_weight': 1.0}, {'textbook_example_id': 2101778, 'component_id': 'src_2101778', 'generator_key': 'src_2101778', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_two_vector_linear_operation_and_length', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 13, 'source_order': 13, 'sampling_weight': 1.0}, {'textbook_example_id': 2101777, 'component_id': 'src_2101777', 'generator_key': 'src_2101777', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_three_point_collinearity', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 14, 'source_order': 14, 'sampling_weight': 1.0}, {'textbook_example_id': 2101779, 'component_id': 'src_2101779', 'generator_key': 'src_2101779', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_collinear_unknown_components', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 15, 'source_order': 15, 'sampling_weight': 1.0}, {'textbook_example_id': 2101780, 'component_id': 'src_2101780', 'generator_key': 'src_2101780', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_assessment_parallel_vector_statement', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 25, 'source_order': 25, 'sampling_weight': 1.0}, {'textbook_example_id': 2101781, 'component_id': 'src_2101781', 'generator_key': 'src_2101781', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_assessment_vector_combination_length', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 31, 'source_order': 31, 'sampling_weight': 1.0}, {'textbook_example_id': 2101790, 'component_id': 'src_2101790', 'generator_key': 'src_2101790', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_assessment_collinear_point_on_coordinate_plane', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 32, 'source_order': 32, 'sampling_weight': 1.0}, {'textbook_example_id': 2101782, 'component_id': 'src_2101782', 'generator_key': 'src_2101782', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_assessment_opposite_vector_with_length', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 36, 'source_order': 36, 'sampling_weight': 1.0}]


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
