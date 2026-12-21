from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_TangentSumAndDifferenceFormulas'
GENERATOR_KEYS = ['src_2101430', 'src_2101434', 'src_2101431', 'src_2101435', 'src_2101459', 'src_2101440', 'src_2101441', 'src_2101443']
GENERATOR_SPECS = [{'textbook_example_id': 2101430, 'component_id': 'src_2101430', 'generator_key': 'src_2101430', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u03_tangent_sum_difference_value', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 9, 'source_order': 9, 'sampling_weight': 1.0}, {'textbook_example_id': 2101434, 'component_id': 'src_2101434', 'generator_key': 'src_2101434', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u03_tangent_sum_recover_angle', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 10, 'source_order': 10, 'sampling_weight': 1.0}, {'textbook_example_id': 2101431, 'component_id': 'src_2101431', 'generator_key': 'src_2101431', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u03_slope_angle_between_lines', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 11, 'source_order': 11, 'sampling_weight': 1.0}, {'textbook_example_id': 2101435, 'component_id': 'src_2101435', 'generator_key': 'src_2101435', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u03_slope_angle_between_lines', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 12, 'source_order': 12, 'sampling_weight': 1.0}, {'textbook_example_id': 2101459, 'component_id': 'src_2101459', 'generator_key': 'src_2101459', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u03_cable_stayed_bridge_tangent_difference', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 25, 'source_order': 25, 'sampling_weight': 1.0}, {'textbook_example_id': 2101440, 'component_id': 'src_2101440', 'generator_key': 'src_2101440', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u03_worksheet_08_task', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 33, 'source_order': 33, 'sampling_weight': 1.0}, {'textbook_example_id': 2101441, 'component_id': 'src_2101441', 'generator_key': 'src_2101441', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u03_worksheet_09_task', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 34, 'source_order': 34, 'sampling_weight': 1.0}, {'textbook_example_id': 2101443, 'component_id': 'src_2101443', 'generator_key': 'src_2101443', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u03_worksheet_16_task', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 41, 'source_order': 41, 'sampling_weight': 1.0}]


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
