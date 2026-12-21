from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_PointToPlaneDistance'
GENERATOR_KEYS = ['src_2101901', 'src_2101903', 'src_2101902', 'src_2101904', 'src_2101905', 'src_2101906', 'src_2101899', 'src_2101907', 'src_2101908', 'src_2101892']
GENERATOR_SPECS = [{'textbook_example_id': 2101901, 'component_id': 'src_2101901', 'generator_key': 'src_2101901', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_point_to_plane_distance', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 14, 'source_order': 14, 'sampling_weight': 1.0}, {'textbook_example_id': 2101903, 'component_id': 'src_2101903', 'generator_key': 'src_2101903', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_point_to_plane_inverse_constant_two_solutions', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 15, 'source_order': 15, 'sampling_weight': 1.0}, {'textbook_example_id': 2101902, 'component_id': 'src_2101902', 'generator_key': 'src_2101902', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_distance_between_parallel_planes', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 16, 'source_order': 16, 'sampling_weight': 1.0}, {'textbook_example_id': 2101904, 'component_id': 'src_2101904', 'generator_key': 'src_2101904', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_parallel_planes_inverse_constant_two_solutions', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 17, 'source_order': 17, 'sampling_weight': 1.0}, {'textbook_example_id': 2101905, 'component_id': 'src_2101905', 'generator_key': 'src_2101905', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_assessment_point_to_plane_formula_statement', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 20, 'source_order': 20, 'sampling_weight': 1.0}, {'textbook_example_id': 2101906, 'component_id': 'src_2101906', 'generator_key': 'src_2101906', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_assessment_parallel_planes_distance_statement', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 21, 'source_order': 21, 'sampling_weight': 1.0}, {'textbook_example_id': 2101899, 'component_id': 'src_2101899', 'generator_key': 'src_2101899', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_assessment_intercept_plane_and_origin_distance', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 26, 'source_order': 26, 'sampling_weight': 1.0}, {'textbook_example_id': 2101907, 'component_id': 'src_2101907', 'generator_key': 'src_2101907', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_assessment_parallel_plane_distance_and_midplane', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 27, 'source_order': 27, 'sampling_weight': 1.0}, {'textbook_example_id': 2101908, 'component_id': 'src_2101908', 'generator_key': 'src_2101908', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_assessment_maximum_distance_from_circle', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 28, 'source_order': 28, 'sampling_weight': 1.0}, {'textbook_example_id': 2101892, 'component_id': 'src_2101892', 'generator_key': 'src_2101892', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_assessment_figure_cuboid_distances', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 31, 'source_order': 31, 'sampling_weight': 1.0}]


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
