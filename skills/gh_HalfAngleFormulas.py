from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_HalfAngleFormulas'
GENERATOR_KEYS = ['src_2101454', 'src_2101457', 'src_2101455', 'src_2101458', 'src_2101456', 'src_2101460', 'src_2101442', 'src_2101461', 'src_2101462', 'src_2101451']
GENERATOR_SPECS = [{'textbook_example_id': 2101454, 'component_id': 'src_2101454', 'generator_key': 'src_2101454', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u03_half_angle_special_angles', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 20, 'source_order': 20, 'sampling_weight': 1.0}, {'textbook_example_id': 2101457, 'component_id': 'src_2101457', 'generator_key': 'src_2101457', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u03_half_angle_special_angles', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 21, 'source_order': 21, 'sampling_weight': 1.0}, {'textbook_example_id': 2101455, 'component_id': 'src_2101455', 'generator_key': 'src_2101455', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u03_half_angle_quadrant_sign', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 22, 'source_order': 22, 'sampling_weight': 1.0}, {'textbook_example_id': 2101458, 'component_id': 'src_2101458', 'generator_key': 'src_2101458', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u03_half_angle_from_double_angle_cosine', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 23, 'source_order': 23, 'sampling_weight': 1.0}, {'textbook_example_id': 2101456, 'component_id': 'src_2101456', 'generator_key': 'src_2101456', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u03_rounded_corner_half_angle', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 24, 'source_order': 24, 'sampling_weight': 1.0}, {'textbook_example_id': 2101460, 'component_id': 'src_2101460', 'generator_key': 'src_2101460', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u03_worksheet_03_task', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 28, 'source_order': 28, 'sampling_weight': 1.0}, {'textbook_example_id': 2101442, 'component_id': 'src_2101442', 'generator_key': 'src_2101442', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u03_worksheet_11_task', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 36, 'source_order': 36, 'sampling_weight': 1.0}, {'textbook_example_id': 2101461, 'component_id': 'src_2101461', 'generator_key': 'src_2101461', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u03_worksheet_12_task', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 37, 'source_order': 37, 'sampling_weight': 1.0}, {'textbook_example_id': 2101462, 'component_id': 'src_2101462', 'generator_key': 'src_2101462', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u03_worksheet_13_task', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 38, 'source_order': 38, 'sampling_weight': 1.0}, {'textbook_example_id': 2101451, 'component_id': 'src_2101451', 'generator_key': 'src_2101451', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u03_worksheet_14_task', 'checker_key': 'math3a_u03_verified_answer_checker', 'equivalence_type': 'math3a_u03_verified', 'display_order': 39, 'source_order': 39, 'sampling_weight': 1.0}]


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
