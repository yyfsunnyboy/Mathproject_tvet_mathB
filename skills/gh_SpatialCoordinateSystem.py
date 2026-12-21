from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_SpatialCoordinateSystem'
GENERATOR_KEYS = ['src_2101758', 'src_2101762', 'src_2101759', 'src_2101763', 'src_2101760', 'src_2101764', 'src_2101761', 'src_2101765', 'src_2101766', 'src_2101767', 'src_2101769', 'src_2101770', 'src_2101771']
GENERATOR_SPECS = [{'textbook_example_id': 2101758, 'component_id': 'src_2101758', 'generator_key': 'src_2101758', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_cuboid_vertex_coordinates', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 1, 'source_order': 1, 'sampling_weight': 1.0}, {'textbook_example_id': 2101762, 'component_id': 'src_2101762', 'generator_key': 'src_2101762', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_cuboid_vertex_coordinates', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 2, 'source_order': 2, 'sampling_weight': 1.0}, {'textbook_example_id': 2101759, 'component_id': 'src_2101759', 'generator_key': 'src_2101759', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_cube_distance_and_vertex', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 3, 'source_order': 3, 'sampling_weight': 1.0}, {'textbook_example_id': 2101763, 'component_id': 'src_2101763', 'generator_key': 'src_2101763', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_triangle_sides_and_classification', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 4, 'source_order': 4, 'sampling_weight': 1.0}, {'textbook_example_id': 2101760, 'component_id': 'src_2101760', 'generator_key': 'src_2101760', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_equidistant_point_on_axis', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 5, 'source_order': 5, 'sampling_weight': 1.0}, {'textbook_example_id': 2101764, 'component_id': 'src_2101764', 'generator_key': 'src_2101764', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_equilateral_triangle_coordinates', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 6, 'source_order': 6, 'sampling_weight': 1.0}, {'textbook_example_id': 2101761, 'component_id': 'src_2101761', 'generator_key': 'src_2101761', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_triangle_median_length', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 7, 'source_order': 7, 'sampling_weight': 1.0}, {'textbook_example_id': 2101765, 'component_id': 'src_2101765', 'generator_key': 'src_2101765', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_parallelogram_diagonal_midpoint', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 8, 'source_order': 8, 'sampling_weight': 1.0}, {'textbook_example_id': 2101766, 'component_id': 'src_2101766', 'generator_key': 'src_2101766', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_assessment_projection_on_z_axis', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 22, 'source_order': 22, 'sampling_weight': 1.0}, {'textbook_example_id': 2101767, 'component_id': 'src_2101767', 'generator_key': 'src_2101767', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_assessment_projection_on_yz_plane', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 23, 'source_order': 23, 'sampling_weight': 1.0}, {'textbook_example_id': 2101769, 'component_id': 'src_2101769', 'generator_key': 'src_2101769', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_assessment_cuboid_vertices_from_edges', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 27, 'source_order': 27, 'sampling_weight': 1.0}, {'textbook_example_id': 2101770, 'component_id': 'src_2101770', 'generator_key': 'src_2101770', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_assessment_distance_to_axis_projection', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 28, 'source_order': 28, 'sampling_weight': 1.0}, {'textbook_example_id': 2101771, 'component_id': 'src_2101771', 'generator_key': 'src_2101771', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_assessment_axis_point_distance_multiple', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 29, 'source_order': 29, 'sampling_weight': 1.0}]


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
