from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_InnerProductOfSpaceVectors'
GENERATOR_KEYS = ['src_2101798', 'src_2101802', 'src_2101799', 'src_2101803', 'src_2101800', 'src_2101804', 'src_2101801', 'src_2101805', 'src_2101806', 'src_2101807', 'src_2101808', 'src_2101809', 'src_2101810']
GENERATOR_SPECS = [{'textbook_example_id': 2101798, 'component_id': 'src_2101798', 'generator_key': 'src_2101798', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_dot_product_and_angle', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 1, 'source_order': 1, 'sampling_weight': 1.0}, {'textbook_example_id': 2101802, 'component_id': 'src_2101802', 'generator_key': 'src_2101802', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_point_vectors_dot_product_and_angle', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 2, 'source_order': 2, 'sampling_weight': 1.0}, {'textbook_example_id': 2101799, 'component_id': 'src_2101799', 'generator_key': 'src_2101799', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_cuboid_diagonal_angle', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 3, 'source_order': 3, 'sampling_weight': 1.0}, {'textbook_example_id': 2101803, 'component_id': 'src_2101803', 'generator_key': 'src_2101803', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_cube_face_diagonal_angle', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 4, 'source_order': 4, 'sampling_weight': 1.0}, {'textbook_example_id': 2101800, 'component_id': 'src_2101800', 'generator_key': 'src_2101800', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_cube_midpoint_perpendicular_angle', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 5, 'source_order': 5, 'sampling_weight': 1.0}, {'textbook_example_id': 2101804, 'component_id': 'src_2101804', 'generator_key': 'src_2101804', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_cube_base_center_angle', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 6, 'source_order': 6, 'sampling_weight': 1.0}, {'textbook_example_id': 2101801, 'component_id': 'src_2101801', 'generator_key': 'src_2101801', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_perpendicular_unknown_parameters', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 7, 'source_order': 7, 'sampling_weight': 1.0}, {'textbook_example_id': 2101805, 'component_id': 'src_2101805', 'generator_key': 'src_2101805', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_perpendicular_point_on_axis_two_solutions', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 8, 'source_order': 8, 'sampling_weight': 1.0}, {'textbook_example_id': 2101806, 'component_id': 'src_2101806', 'generator_key': 'src_2101806', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_assessment_perpendicular_statement', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 27, 'source_order': 27, 'sampling_weight': 1.0}, {'textbook_example_id': 2101807, 'component_id': 'src_2101807', 'generator_key': 'src_2101807', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_assessment_combination_dot_product_and_angle', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 32, 'source_order': 32, 'sampling_weight': 1.0}, {'textbook_example_id': 2101808, 'component_id': 'src_2101808', 'generator_key': 'src_2101808', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_assessment_cube_midpoint_cosine', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 33, 'source_order': 33, 'sampling_weight': 1.0}, {'textbook_example_id': 2101809, 'component_id': 'src_2101809', 'generator_key': 'src_2101809', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_assessment_unit_point_from_plane_distance', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 34, 'source_order': 34, 'sampling_weight': 1.0}, {'textbook_example_id': 2101810, 'component_id': 'src_2101810', 'generator_key': 'src_2101810', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_assessment_cube_section_vectors_and_cosine', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 41, 'source_order': 41, 'sampling_weight': 1.0}]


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
