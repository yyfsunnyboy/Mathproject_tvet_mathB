from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_DistancesRelatedToLines'
GENERATOR_KEYS = ['src_2101941', 'src_2101945', 'src_2101942', 'src_2101946', 'src_2101943', 'src_2101947', 'src_2101950', 'src_2101951', 'src_2101953', 'src_2101954']
GENERATOR_SPECS = [{'textbook_example_id': 2101941, 'component_id': 'src_2101941', 'generator_key': 'src_2101941', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_projection_and_distance_from_point_to_line', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 20, 'source_order': 20, 'sampling_weight': 1.0}, {'textbook_example_id': 2101945, 'component_id': 'src_2101945', 'generator_key': 'src_2101945', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_distance_from_point_to_line', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 21, 'source_order': 21, 'sampling_weight': 1.0}, {'textbook_example_id': 2101942, 'component_id': 'src_2101942', 'generator_key': 'src_2101942', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_distance_between_parallel_lines', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 22, 'source_order': 22, 'sampling_weight': 1.0}, {'textbook_example_id': 2101946, 'component_id': 'src_2101946', 'generator_key': 'src_2101946', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_distance_between_parallel_lines_practice', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 23, 'source_order': 23, 'sampling_weight': 1.0}, {'textbook_example_id': 2101943, 'component_id': 'src_2101943', 'generator_key': 'src_2101943', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_common_perpendicular_and_skew_distance', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 24, 'source_order': 24, 'sampling_weight': 1.0}, {'textbook_example_id': 2101947, 'component_id': 'src_2101947', 'generator_key': 'src_2101947', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_distance_between_skew_lines', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 25, 'source_order': 25, 'sampling_weight': 1.0}, {'textbook_example_id': 2101950, 'component_id': 'src_2101950', 'generator_key': 'src_2101950', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_assessment_origin_to_two_plane_line_distance', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 39, 'source_order': 39, 'sampling_weight': 1.0}, {'textbook_example_id': 2101951, 'component_id': 'src_2101951', 'generator_key': 'src_2101951', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_assessment_figure_cube_volume_from_parallel_edges', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 40, 'source_order': 40, 'sampling_weight': 1.0}, {'textbook_example_id': 2101953, 'component_id': 'src_2101953', 'generator_key': 'src_2101953', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_assessment_parallel_plane_and_skew_distance', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 43, 'source_order': 43, 'sampling_weight': 1.0}, {'textbook_example_id': 2101954, 'component_id': 'src_2101954', 'generator_key': 'src_2101954', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_assessment_figure_faucet_parallel_and_skew_distances', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 46, 'source_order': 46, 'sampling_weight': 1.0}]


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
