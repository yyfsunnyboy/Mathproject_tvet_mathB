from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_SineRule'
GENERATOR_KEYS = ['src_2101298', 'src_2101299', 'src_2101300', 'src_2101301', 'src_2101302', 'src_2101303', 'src_2101304', 'src_2101305', 'src_2101327', 'src_2101328']
GENERATOR_SPECS = [{'textbook_example_id': 2101298, 'component_id': 'src_2101298', 'generator_key': 'src_2101298', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'sine_aas_and_ssa_two_angles', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'sine_aas_and_ssa_two_angles', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101298, 'source_order': 2101298, 'sampling_weight': 1.0}, {'textbook_example_id': 2101299, 'component_id': 'src_2101299', 'generator_key': 'src_2101299', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'angle_ratio_three_sides', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'angle_ratio_three_sides', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101299, 'source_order': 2101299, 'sampling_weight': 1.0}, {'textbook_example_id': 2101300, 'component_id': 'src_2101300', 'generator_key': 'src_2101300', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'boat_bearing_distance_and_path', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'boat_bearing_distance_and_path', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101300, 'source_order': 2101300, 'sampling_weight': 1.0}, {'textbook_example_id': 2101301, 'component_id': 'src_2101301', 'generator_key': 'src_2101301', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'sine_aas_side_and_radius', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'sine_aas_side_and_radius', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101301, 'source_order': 2101301, 'sampling_weight': 1.0}, {'textbook_example_id': 2101302, 'component_id': 'src_2101302', 'generator_key': 'src_2101302', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'sine_ratio_actual_perimeter', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'sine_ratio_actual_perimeter', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101302, 'source_order': 2101302, 'sampling_weight': 1.0}, {'textbook_example_id': 2101303, 'component_id': 'src_2101303', 'generator_key': 'src_2101303', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'car_two_bearings_to_wheel', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'car_two_bearings_to_wheel', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101303, 'source_order': 2101303, 'sampling_weight': 1.0}, {'textbook_example_id': 2101304, 'component_id': 'src_2101304', 'generator_key': 'src_2101304', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'exercise', 'line_type': 'sine_aas_bc_and_radius', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'sine_aas_bc_and_radius', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101304, 'source_order': 2101304, 'sampling_weight': 1.0}, {'textbook_example_id': 2101305, 'component_id': 'src_2101305', 'generator_key': 'src_2101305', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'exercise', 'line_type': 'angle_ratio_to_side_ratio', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'angle_ratio_to_side_ratio', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101305, 'source_order': 2101305, 'sampling_weight': 1.0}, {'textbook_example_id': 2101327, 'component_id': 'src_2101327', 'generator_key': 'src_2101327', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'exercise', 'line_type': 'tf_angle_ratio_side_ratio', 'answer_type': 'single_choice', 'answer_value_type': 'single_choice', 'problem_type_id': 'tf_angle_ratio_side_ratio', 'checker_key': 'choice_label_checker', 'equivalence_type': 'choice_label', 'display_order': 2101327, 'source_order': 2101327, 'sampling_weight': 1.0}, {'textbook_example_id': 2101328, 'component_id': 'src_2101328', 'generator_key': 'src_2101328', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'exercise', 'line_type': 'tf_circumradius_side', 'answer_type': 'single_choice', 'answer_value_type': 'single_choice', 'problem_type_id': 'tf_circumradius_side', 'checker_key': 'choice_label_checker', 'equivalence_type': 'choice_label', 'display_order': 2101328, 'source_order': 2101328, 'sampling_weight': 1.0}]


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
