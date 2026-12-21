from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_RelationshipBetweenLines'
GENERATOR_KEYS = ['src_2101932', 'src_2101935', 'src_2101933', 'src_2101936', 'src_2101934', 'src_2101937', 'src_2101938', 'src_2101939', 'src_2101940', 'src_2101949', 'src_2101952']
GENERATOR_SPECS = [{'textbook_example_id': 2101932, 'component_id': 'src_2101932', 'generator_key': 'src_2101932', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_parallel_and_coincident_lines', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 14, 'source_order': 14, 'sampling_weight': 1.0}, {'textbook_example_id': 2101935, 'component_id': 'src_2101935', 'generator_key': 'src_2101935', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_coincident_line_coefficients', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 15, 'source_order': 15, 'sampling_weight': 1.0}, {'textbook_example_id': 2101933, 'component_id': 'src_2101933', 'generator_key': 'src_2101933', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_intersecting_and_skew_lines', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 16, 'source_order': 16, 'sampling_weight': 1.0}, {'textbook_example_id': 2101936, 'component_id': 'src_2101936', 'generator_key': 'src_2101936', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_intersection_of_two_lines', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 17, 'source_order': 17, 'sampling_weight': 1.0}, {'textbook_example_id': 2101934, 'component_id': 'src_2101934', 'generator_key': 'src_2101934', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_plane_determined_by_parallel_lines', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 18, 'source_order': 18, 'sampling_weight': 1.0}, {'textbook_example_id': 2101937, 'component_id': 'src_2101937', 'generator_key': 'src_2101937', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_plane_determined_by_intersecting_lines', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 19, 'source_order': 19, 'sampling_weight': 1.0}, {'textbook_example_id': 2101938, 'component_id': 'src_2101938', 'generator_key': 'src_2101938', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_assessment_coincident_lines_statement', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 32, 'source_order': 32, 'sampling_weight': 1.0}, {'textbook_example_id': 2101939, 'component_id': 'src_2101939', 'generator_key': 'src_2101939', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_assessment_coincident_proportional_coefficients', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 36, 'source_order': 36, 'sampling_weight': 1.0}, {'textbook_example_id': 2101940, 'component_id': 'src_2101940', 'generator_key': 'src_2101940', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_assessment_intersecting_lines_parameter_and_point', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 37, 'source_order': 37, 'sampling_weight': 1.0}, {'textbook_example_id': 2101949, 'component_id': 'src_2101949', 'generator_key': 'src_2101949', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_assessment_plane_through_point_and_line', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 38, 'source_order': 38, 'sampling_weight': 1.0}, {'textbook_example_id': 2101952, 'component_id': 'src_2101952', 'generator_key': 'src_2101952', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_assessment_line_on_plane_closest_point_direction', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 42, 'source_order': 42, 'sampling_weight': 1.0}]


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
