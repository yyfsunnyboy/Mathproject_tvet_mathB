from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_ImportantLinearTransformations'
GENERATOR_KEYS = ['src_2102094', 'src_2102099', 'src_2102095', 'src_2102100', 'src_2102096', 'src_2102101', 'src_2102097', 'src_2102102', 'src_2102098', 'src_2102103', 'src_2102104', 'src_2102105', 'src_2102106', 'src_2102093', 'src_2102107', 'src_2102108']
GENERATOR_SPECS = [{'textbook_example_id': 2102094, 'component_id': 'src_2102094', 'generator_key': 'src_2102094', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_scaling_square_vertices_and_area', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 7, 'source_order': 7, 'sampling_weight': 1.0}, {'textbook_example_id': 2102099, 'component_id': 'src_2102099', 'generator_key': 'src_2102099', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_scaling_drawing_and_area_ratio', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 8, 'source_order': 8, 'sampling_weight': 1.0}, {'textbook_example_id': 2102095, 'component_id': 'src_2102095', 'generator_key': 'src_2102095', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_equilateral_third_vertex_two_solutions', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 9, 'source_order': 9, 'sampling_weight': 1.0}, {'textbook_example_id': 2102100, 'component_id': 'src_2102100', 'generator_key': 'src_2102100', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_regular_octagon_vertices', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 10, 'source_order': 10, 'sampling_weight': 1.0}, {'textbook_example_id': 2102096, 'component_id': 'src_2102096', 'generator_key': 'src_2102096', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_isosceles_right_triangle_first_quadrant', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 11, 'source_order': 11, 'sampling_weight': 1.0}, {'textbook_example_id': 2102101, 'component_id': 'src_2102101', 'generator_key': 'src_2102101', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_rectangle_vertices_first_quadrant', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 12, 'source_order': 12, 'sampling_weight': 1.0}, {'textbook_example_id': 2102097, 'component_id': 'src_2102097', 'generator_key': 'src_2102097', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_reflection_over_line_through_origin', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 13, 'source_order': 13, 'sampling_weight': 1.0}, {'textbook_example_id': 2102102, 'component_id': 'src_2102102', 'generator_key': 'src_2102102', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_reflection_over_negative_diagonal', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 14, 'source_order': 14, 'sampling_weight': 1.0}, {'textbook_example_id': 2102098, 'component_id': 'src_2102098', 'generator_key': 'src_2102098', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_horizontal_shear_area', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 15, 'source_order': 15, 'sampling_weight': 1.0}, {'textbook_example_id': 2102103, 'component_id': 'src_2102103', 'generator_key': 'src_2102103', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_assessment_rotation_matrix_statement', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 23, 'source_order': 23, 'sampling_weight': 1.0}, {'textbook_example_id': 2102104, 'component_id': 'src_2102104', 'generator_key': 'src_2102104', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_assessment_reflection_matrix_statement', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 24, 'source_order': 24, 'sampling_weight': 1.0}, {'textbook_example_id': 2102105, 'component_id': 'src_2102105', 'generator_key': 'src_2102105', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_assessment_four_transformations_of_point', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 29, 'source_order': 29, 'sampling_weight': 1.0}, {'textbook_example_id': 2102106, 'component_id': 'src_2102106', 'generator_key': 'src_2102106', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_assessment_unsigned_angle_of_scaled_rotation', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 30, 'source_order': 30, 'sampling_weight': 1.0}, {'textbook_example_id': 2102093, 'component_id': 'src_2102093', 'generator_key': 'src_2102093', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_assessment_parameter_for_transformed_line_slope', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 34, 'source_order': 34, 'sampling_weight': 1.0}, {'textbook_example_id': 2102107, 'component_id': 'src_2102107', 'generator_key': 'src_2102107', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_assessment_rotated_circle_equation', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 35, 'source_order': 35, 'sampling_weight': 1.0}, {'textbook_example_id': 2102108, 'component_id': 'src_2102108', 'generator_key': 'src_2102108', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_assessment_equilateral_vertex_first_quadrant', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 36, 'source_order': 36, 'sampling_weight': 1.0}]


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
