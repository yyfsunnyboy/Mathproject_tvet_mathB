from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_StandardFormOfParabola'
GENERATOR_KEYS = ['src_2102607', 'src_2102611', 'src_2102608', 'src_2102612', 'src_2102609', 'src_2102613', 'src_2102610', 'src_2102614', 'src_2102615', 'src_2102616', 'src_2102617', 'src_2102618', 'src_2102619', 'src_2102620']
GENERATOR_SPECS = [{'textbook_example_id': 2102607, 'component_id': 'src_2102607', 'generator_key': 'src_2102607', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_shifted_from_vertex_directrix', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 9, 'source_order': 9, 'sampling_weight': 1.0}, {'textbook_example_id': 2102611, 'component_id': 'src_2102611', 'generator_key': 'src_2102611', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_shifted_from_vertex_focus', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 10, 'source_order': 10, 'sampling_weight': 1.0}, {'textbook_example_id': 2102608, 'component_id': 'src_2102608', 'generator_key': 'src_2102608', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_shifted_read_elements', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 11, 'source_order': 11, 'sampling_weight': 1.0}, {'textbook_example_id': 2102612, 'component_id': 'src_2102612', 'generator_key': 'src_2102612', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_shifted_read_elements', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 12, 'source_order': 12, 'sampling_weight': 1.0}, {'textbook_example_id': 2102609, 'component_id': 'src_2102609', 'generator_key': 'src_2102609', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_three_points_vertical', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 13, 'source_order': 13, 'sampling_weight': 1.0}, {'textbook_example_id': 2102613, 'component_id': 'src_2102613', 'generator_key': 'src_2102613', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_three_points_horizontal', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 14, 'source_order': 14, 'sampling_weight': 1.0}, {'textbook_example_id': 2102610, 'component_id': 'src_2102610', 'generator_key': 'src_2102610', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_telescope_focus_depth', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 15, 'source_order': 15, 'sampling_weight': 1.0}, {'textbook_example_id': 2102614, 'component_id': 'src_2102614', 'generator_key': 'src_2102614', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_headlamp_inverse_focus', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 16, 'source_order': 16, 'sampling_weight': 1.0}, {'textbook_example_id': 2102615, 'component_id': 'src_2102615', 'generator_key': 'src_2102615', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_tf3', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 19, 'source_order': 19, 'sampling_weight': 1.0}, {'textbook_example_id': 2102616, 'component_id': 'src_2102616', 'generator_key': 'src_2102616', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_basic4', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 23, 'source_order': 23, 'sampling_weight': 1.0}, {'textbook_example_id': 2102617, 'component_id': 'src_2102617', 'generator_key': 'src_2102617', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_basic5', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 24, 'source_order': 24, 'sampling_weight': 1.0}, {'textbook_example_id': 2102618, 'component_id': 'src_2102618', 'generator_key': 'src_2102618', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_basic6', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 25, 'source_order': 25, 'sampling_weight': 1.0}, {'textbook_example_id': 2102619, 'component_id': 'src_2102619', 'generator_key': 'src_2102619', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_basic7', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 26, 'source_order': 26, 'sampling_weight': 1.0}, {'textbook_example_id': 2102620, 'component_id': 'src_2102620', 'generator_key': 'src_2102620', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_adv11', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 30, 'source_order': 30, 'sampling_weight': 1.0}]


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
