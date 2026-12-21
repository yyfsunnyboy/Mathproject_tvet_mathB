from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_LinearCombinationAndDivisionFormulaOfSpaceVectors'
GENERATOR_KEYS = ['src_2101783', 'src_2101786', 'src_2101784', 'src_2101787', 'src_2101785', 'src_2101788', 'src_2101789', 'src_2101791', 'src_2101792', 'src_2101793', 'src_2101794', 'src_2101795', 'src_2101796', 'src_2101797']
GENERATOR_SPECS = [{'textbook_example_id': 2101783, 'component_id': 'src_2101783', 'generator_key': 'src_2101783', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_plane_combination_with_unknown_coordinate', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 16, 'source_order': 16, 'sampling_weight': 1.0}, {'textbook_example_id': 2101786, 'component_id': 'src_2101786', 'generator_key': 'src_2101786', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_plane_combination_coefficients', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 17, 'source_order': 17, 'sampling_weight': 1.0}, {'textbook_example_id': 2101784, 'component_id': 'src_2101784', 'generator_key': 'src_2101784', 'presentation_mode': 'drawing', 'response_mode': 'drawing', 'interaction_type': 'drawing', 'source_kind': 'example', 'line_type': None, 'answer_type': 'drawing', 'answer_value_type': 'drawing', 'problem_type_id': 'm4a_u02_linear_combination_region_drawing', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 18, 'source_order': 18, 'sampling_weight': 1.0}, {'textbook_example_id': 2101787, 'component_id': 'src_2101787', 'generator_key': 'src_2101787', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_linear_combination_area_ratio', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 19, 'source_order': 19, 'sampling_weight': 1.0}, {'textbook_example_id': 2101785, 'component_id': 'src_2101785', 'generator_key': 'src_2101785', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_extension_by_distance_multiple', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 20, 'source_order': 20, 'sampling_weight': 1.0}, {'textbook_example_id': 2101788, 'component_id': 'src_2101788', 'generator_key': 'src_2101788', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_midpoint_and_triangle_centroid', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 21, 'source_order': 21, 'sampling_weight': 1.0}, {'textbook_example_id': 2101789, 'component_id': 'src_2101789', 'generator_key': 'src_2101789', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_assessment_parameter_figure_statement', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 26, 'source_order': 26, 'sampling_weight': 1.0}, {'textbook_example_id': 2101791, 'component_id': 'src_2101791', 'generator_key': 'src_2101791', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_assessment_parameter_region_area', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 33, 'source_order': 33, 'sampling_weight': 1.0}, {'textbook_example_id': 2101792, 'component_id': 'src_2101792', 'generator_key': 'src_2101792', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_assessment_internal_external_division', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 34, 'source_order': 34, 'sampling_weight': 1.0}, {'textbook_example_id': 2101793, 'component_id': 'src_2101793', 'generator_key': 'src_2101793', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_assessment_triangle_centroid', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 35, 'source_order': 35, 'sampling_weight': 1.0}, {'textbook_example_id': 2101794, 'component_id': 'src_2101794', 'generator_key': 'src_2101794', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_assessment_cuboid_diagonal_division', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 37, 'source_order': 37, 'sampling_weight': 1.0}, {'textbook_example_id': 2101795, 'component_id': 'src_2101795', 'generator_key': 'src_2101795', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_assessment_angle_bisector_combination', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 38, 'source_order': 38, 'sampling_weight': 1.0}, {'textbook_example_id': 2101796, 'component_id': 'src_2101796', 'generator_key': 'src_2101796', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_assessment_cuboid_face_center_combination', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 39, 'source_order': 39, 'sampling_weight': 1.0}, {'textbook_example_id': 2101797, 'component_id': 'src_2101797', 'generator_key': 'src_2101797', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u02_assessment_ray_intersection_with_xy_plane', 'checker_key': 'math4a_u02_verified_answer_checker', 'equivalence_type': 'math4a_u02_verified', 'display_order': 40, 'source_order': 40, 'sampling_weight': 1.0}]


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
