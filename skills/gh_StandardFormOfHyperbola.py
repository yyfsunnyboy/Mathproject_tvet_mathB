from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_StandardFormOfHyperbola'
GENERATOR_KEYS = ['src_2102679', 'src_2102682', 'src_2102680', 'src_2102683', 'src_2102681', 'src_2102684', 'src_2102685', 'src_2102686', 'src_2102687', 'src_2102688']
GENERATOR_SPECS = [{'textbook_example_id': 2102679, 'component_id': 'src_2102679', 'generator_key': 'src_2102679', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u07_shifted_foci_transverse_equation', 'checker_key': 'elective_a2_u07_verified_answer_checker', 'equivalence_type': 'elective_a2_u07_verified', 'display_order': 13, 'source_order': 13, 'sampling_weight': 1.0}, {'textbook_example_id': 2102682, 'component_id': 'src_2102682', 'generator_key': 'src_2102682', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u07_shifted_vertices_focus_equation', 'checker_key': 'elective_a2_u07_verified_answer_checker', 'equivalence_type': 'elective_a2_u07_verified', 'display_order': 14, 'source_order': 14, 'sampling_weight': 1.0}, {'textbook_example_id': 2102680, 'component_id': 'src_2102680', 'generator_key': 'src_2102680', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u07_complete_square_vertical', 'checker_key': 'elective_a2_u07_verified_answer_checker', 'equivalence_type': 'elective_a2_u07_verified', 'display_order': 15, 'source_order': 15, 'sampling_weight': 1.0}, {'textbook_example_id': 2102683, 'component_id': 'src_2102683', 'generator_key': 'src_2102683', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u07_complete_square_horizontal', 'checker_key': 'elective_a2_u07_verified_answer_checker', 'equivalence_type': 'elective_a2_u07_verified', 'display_order': 16, 'source_order': 16, 'sampling_weight': 1.0}, {'textbook_example_id': 2102681, 'component_id': 'src_2102681', 'generator_key': 'src_2102681', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u07_cooling_tower', 'checker_key': 'elective_a2_u07_verified_answer_checker', 'equivalence_type': 'elective_a2_u07_verified', 'display_order': 17, 'source_order': 17, 'sampling_weight': 1.0}, {'textbook_example_id': 2102684, 'component_id': 'src_2102684', 'generator_key': 'src_2102684', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u07_intersection_first_quadrant', 'checker_key': 'elective_a2_u07_verified_answer_checker', 'equivalence_type': 'elective_a2_u07_verified', 'display_order': 18, 'source_order': 18, 'sampling_weight': 1.0}, {'textbook_example_id': 2102685, 'component_id': 'src_2102685', 'generator_key': 'src_2102685', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u07_tf2', 'checker_key': 'elective_a2_u07_verified_answer_checker', 'equivalence_type': 'elective_a2_u07_verified', 'display_order': 20, 'source_order': 20, 'sampling_weight': 1.0}, {'textbook_example_id': 2102686, 'component_id': 'src_2102686', 'generator_key': 'src_2102686', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u07_tf3', 'checker_key': 'elective_a2_u07_verified_answer_checker', 'equivalence_type': 'elective_a2_u07_verified', 'display_order': 21, 'source_order': 21, 'sampling_weight': 1.0}, {'textbook_example_id': 2102687, 'component_id': 'src_2102687', 'generator_key': 'src_2102687', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u07_basic6', 'checker_key': 'elective_a2_u07_verified_answer_checker', 'equivalence_type': 'elective_a2_u07_verified', 'display_order': 27, 'source_order': 27, 'sampling_weight': 1.0}, {'textbook_example_id': 2102688, 'component_id': 'src_2102688', 'generator_key': 'src_2102688', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u07_basic7', 'checker_key': 'elective_a2_u07_verified_answer_checker', 'equivalence_type': 'elective_a2_u07_verified', 'display_order': 28, 'source_order': 28, 'sampling_weight': 1.0}]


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
