from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_AngleBetweenTwoPlanes'
GENERATOR_KEYS = ['src_2101893', 'src_2101895', 'src_2101894', 'src_2101896', 'src_2101897', 'src_2101898', 'src_2101900']
GENERATOR_SPECS = [{'textbook_example_id': 2101893, 'component_id': 'src_2101893', 'generator_key': 'src_2101893', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_angle_between_two_planes', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 10, 'source_order': 10, 'sampling_weight': 1.0}, {'textbook_example_id': 2101895, 'component_id': 'src_2101895', 'generator_key': 'src_2101895', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_angle_between_two_planes_practice', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 11, 'source_order': 11, 'sampling_weight': 1.0}, {'textbook_example_id': 2101894, 'component_id': 'src_2101894', 'generator_key': 'src_2101894', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_figure_solar_panel_plane_and_angle', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 12, 'source_order': 12, 'sampling_weight': 1.0}, {'textbook_example_id': 2101896, 'component_id': 'src_2101896', 'generator_key': 'src_2101896', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_solar_panel_sine_and_rounded_angles', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 13, 'source_order': 13, 'sampling_weight': 1.0}, {'textbook_example_id': 2101897, 'component_id': 'src_2101897', 'generator_key': 'src_2101897', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_assessment_perpendicular_planes_statement', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 19, 'source_order': 19, 'sampling_weight': 1.0}, {'textbook_example_id': 2101898, 'component_id': 'src_2101898', 'generator_key': 'src_2101898', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_assessment_sine_of_angle_between_planes', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 25, 'source_order': 25, 'sampling_weight': 1.0}, {'textbook_example_id': 2101900, 'component_id': 'src_2101900', 'generator_key': 'src_2101900', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u05_assessment_figure_laptop_plane_and_angle', 'checker_key': 'math4a_u05_verified_answer_checker', 'equivalence_type': 'math4a_u05_verified', 'display_order': 29, 'source_order': 29, 'sampling_weight': 1.0}]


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
