from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_RelationshipBetweenLinesAndPlanes'
GENERATOR_KEYS = ['src_2101923', 'src_2101925', 'src_2101924', 'src_2101926', 'src_2101927', 'src_2101928', 'src_2101929', 'src_2101930', 'src_2101931']
GENERATOR_SPECS = [{'textbook_example_id': 2101923, 'component_id': 'src_2101923', 'generator_key': 'src_2101923', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_line_plane_intersection_cases', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 10, 'source_order': 10, 'sampling_weight': 1.0}, {'textbook_example_id': 2101925, 'component_id': 'src_2101925', 'generator_key': 'src_2101925', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_line_plane_intersection_point', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 11, 'source_order': 11, 'sampling_weight': 1.0}, {'textbook_example_id': 2101924, 'component_id': 'src_2101924', 'generator_key': 'src_2101924', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_projection_of_point_on_plane', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 12, 'source_order': 12, 'sampling_weight': 1.0}, {'textbook_example_id': 2101926, 'component_id': 'src_2101926', 'generator_key': 'src_2101926', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_reflection_of_point_over_plane', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 13, 'source_order': 13, 'sampling_weight': 1.0}, {'textbook_example_id': 2101927, 'component_id': 'src_2101927', 'generator_key': 'src_2101927', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_assessment_line_perpendicular_to_plane_statement', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 31, 'source_order': 31, 'sampling_weight': 1.0}, {'textbook_example_id': 2101928, 'component_id': 'src_2101928', 'generator_key': 'src_2101928', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_assessment_plane_and_three_lines', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 35, 'source_order': 35, 'sampling_weight': 1.0}, {'textbook_example_id': 2101929, 'component_id': 'src_2101929', 'generator_key': 'src_2101929', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_assessment_ray_meets_wall', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 41, 'source_order': 41, 'sampling_weight': 1.0}, {'textbook_example_id': 2101930, 'component_id': 'src_2101930', 'generator_key': 'src_2101930', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_assessment_line_contained_in_plane_coefficients', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 44, 'source_order': 44, 'sampling_weight': 1.0}, {'textbook_example_id': 2101931, 'component_id': 'src_2101931', 'generator_key': 'src_2101931', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_assessment_figure_fan_plane_and_radius', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 45, 'source_order': 45, 'sampling_weight': 1.0}]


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
