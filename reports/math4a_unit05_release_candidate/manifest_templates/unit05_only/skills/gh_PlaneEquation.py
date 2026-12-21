from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_PlaneEquation'
GENERATOR_KEYS = ['src_2101878', 'src_2101882', 'src_2101879', 'src_2101883', 'src_2101880', 'src_2101884', 'src_2101881', 'src_2101885', 'src_2101886', 'src_2101887', 'src_2101888', 'src_2101889', 'src_2101890', 'src_2101891']
GENERATOR_SPECS = [{'textbook_example_id': 2101878, 'component_id': 'src_2101878', 'generator_key': 'src_2101878', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_plane_from_point_and_normal', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 1, 'source_order': 1, 'sampling_weight': 1.0}, {'textbook_example_id': 2101882, 'component_id': 'src_2101882', 'generator_key': 'src_2101882', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_plane_from_perpendicular_foot', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 2, 'source_order': 2, 'sampling_weight': 1.0}, {'textbook_example_id': 2101879, 'component_id': 'src_2101879', 'generator_key': 'src_2101879', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_parallel_plane_through_point', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 3, 'source_order': 3, 'sampling_weight': 1.0}, {'textbook_example_id': 2101883, 'component_id': 'src_2101883', 'generator_key': 'src_2101883', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_parallel_plane_through_point_practice', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 4, 'source_order': 4, 'sampling_weight': 1.0}, {'textbook_example_id': 2101880, 'component_id': 'src_2101880', 'generator_key': 'src_2101880', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_plane_through_three_points', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 5, 'source_order': 5, 'sampling_weight': 1.0}, {'textbook_example_id': 2101884, 'component_id': 'src_2101884', 'generator_key': 'src_2101884', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_plane_through_three_points_practice', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 6, 'source_order': 6, 'sampling_weight': 1.0}, {'textbook_example_id': 2101881, 'component_id': 'src_2101881', 'generator_key': 'src_2101881', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_plane_from_axis_intercepts', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 7, 'source_order': 7, 'sampling_weight': 1.0}, {'textbook_example_id': 2101885, 'component_id': 'src_2101885', 'generator_key': 'src_2101885', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_point_on_intercept_plane_parameter', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 8, 'source_order': 8, 'sampling_weight': 1.0}, {'textbook_example_id': 2101886, 'component_id': 'src_2101886', 'generator_key': 'src_2101886', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_coordinate_plane_table', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 9, 'source_order': 9, 'sampling_weight': 1.0}, {'textbook_example_id': 2101887, 'component_id': 'src_2101887', 'generator_key': 'src_2101887', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_assessment_normal_vector_statement', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 18, 'source_order': 18, 'sampling_weight': 1.0}, {'textbook_example_id': 2101888, 'component_id': 'src_2101888', 'generator_key': 'src_2101888', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_assessment_perpendicular_bisector_plane', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 22, 'source_order': 22, 'sampling_weight': 1.0}, {'textbook_example_id': 2101889, 'component_id': 'src_2101889', 'generator_key': 'src_2101889', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_assessment_figure_parallel_faces_parameters', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 23, 'source_order': 23, 'sampling_weight': 1.0}, {'textbook_example_id': 2101890, 'component_id': 'src_2101890', 'generator_key': 'src_2101890', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_assessment_plane_through_three_points', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 24, 'source_order': 24, 'sampling_weight': 1.0}, {'textbook_example_id': 2101891, 'component_id': 'src_2101891', 'generator_key': 'src_2101891', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_assessment_plane_perpendicular_to_two_planes', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 30, 'source_order': 30, 'sampling_weight': 1.0}]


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
