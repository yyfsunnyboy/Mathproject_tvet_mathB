from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_EllipseEquationCenteredAtOrigin'
GENERATOR_KEYS = ['src_2102631', 'src_2102633', 'src_2102632', 'src_2102634', 'src_2102635', 'src_2102636', 'src_2102637', 'src_2102638']
GENERATOR_SPECS = [{'textbook_example_id': 2102631, 'component_id': 'src_2102631', 'generator_key': 'src_2102631', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_origin_foci_axis_equation', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 7, 'source_order': 7, 'sampling_weight': 1.0}, {'textbook_example_id': 2102633, 'component_id': 'src_2102633', 'generator_key': 'src_2102633', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_origin_vertices_foci_equation', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 8, 'source_order': 8, 'sampling_weight': 1.0}, {'textbook_example_id': 2102632, 'component_id': 'src_2102632', 'generator_key': 'src_2102632', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_origin_horizontal_elements', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 9, 'source_order': 9, 'sampling_weight': 1.0}, {'textbook_example_id': 2102634, 'component_id': 'src_2102634', 'generator_key': 'src_2102634', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_origin_vertical_elements', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 10, 'source_order': 10, 'sampling_weight': 1.0}, {'textbook_example_id': 2102635, 'component_id': 'src_2102635', 'generator_key': 'src_2102635', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_tf1', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 23, 'source_order': 23, 'sampling_weight': 1.0}, {'textbook_example_id': 2102636, 'component_id': 'src_2102636', 'generator_key': 'src_2102636', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_basic3', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 28, 'source_order': 28, 'sampling_weight': 1.0}, {'textbook_example_id': 2102637, 'component_id': 'src_2102637', 'generator_key': 'src_2102637', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_basic4', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 29, 'source_order': 29, 'sampling_weight': 1.0}, {'textbook_example_id': 2102638, 'component_id': 'src_2102638', 'generator_key': 'src_2102638', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_adv11', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 36, 'source_order': 36, 'sampling_weight': 1.0}]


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
