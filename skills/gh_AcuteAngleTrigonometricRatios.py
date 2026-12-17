from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_AcuteAngleTrigonometricRatios'
GENERATOR_KEYS = ['src_2101215', 'src_2101216', 'src_2101217', 'src_2101218', 'src_2101219', 'src_2101220', 'src_2101221', 'src_2101222', 'src_2101223', 'src_2101224', 'src_2101225', 'src_2101226']
GENERATOR_SPECS = [{'textbook_example_id': 2101215, 'component_id': 'src_2101215', 'generator_key': 'src_2101215', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'gh_math2_acute_ratios_from_triangle_sides', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'gh_math2_acute_ratios_from_triangle_sides', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101215, 'source_order': 2101215, 'sampling_weight': 10.0}, {'textbook_example_id': 2101216, 'component_id': 'src_2101216', 'generator_key': 'src_2101216', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'gh_math2_acute_ratios_from_sine', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'gh_math2_acute_ratios_from_sine', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101216, 'source_order': 2101216, 'sampling_weight': 10.0}, {'textbook_example_id': 2101217, 'component_id': 'src_2101217', 'generator_key': 'src_2101217', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'gh_math2_trig_shared_diagonal', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'gh_math2_trig_shared_diagonal', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101217, 'source_order': 2101217, 'sampling_weight': 10.0}, {'textbook_example_id': 2101218, 'component_id': 'src_2101218', 'generator_key': 'src_2101218', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'gh_math2_special_sines_and_inverse_angle', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'gh_math2_special_sines_and_inverse_angle', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101218, 'source_order': 2101218, 'sampling_weight': 10.0}, {'textbook_example_id': 2101219, 'component_id': 'src_2101219', 'generator_key': 'src_2101219', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'gh_math2_trig_read_three_triangles', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'gh_math2_trig_read_three_triangles', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101219, 'source_order': 2101219, 'sampling_weight': 10.0}, {'textbook_example_id': 2101220, 'component_id': 'src_2101220', 'generator_key': 'src_2101220', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'gh_math2_acute_ratios_from_cosine', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'gh_math2_acute_ratios_from_cosine', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101220, 'source_order': 2101220, 'sampling_weight': 10.0}, {'textbook_example_id': 2101221, 'component_id': 'src_2101221', 'generator_key': 'src_2101221', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'gh_math2_trig_altitude_cosine_tangent', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'gh_math2_trig_altitude_cosine_tangent', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101221, 'source_order': 2101221, 'sampling_weight': 10.0}, {'textbook_example_id': 2101222, 'component_id': 'src_2101222', 'generator_key': 'src_2101222', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'gh_math2_special_angle_table_and_decimal', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'gh_math2_special_angle_table_and_decimal', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101222, 'source_order': 2101222, 'sampling_weight': 10.0}, {'textbook_example_id': 2101223, 'component_id': 'src_2101223', 'generator_key': 'src_2101223', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'example', 'line_type': 'gh_math2_acute_sine_range_statement', 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'gh_math2_acute_sine_range_statement', 'checker_key': 'choice_label_checker', 'equivalence_type': None, 'display_order': 2101223, 'source_order': 2101223, 'sampling_weight': 10.0}, {'textbook_example_id': 2101224, 'component_id': 'src_2101224', 'generator_key': 'src_2101224', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'example', 'line_type': 'gh_math2_acute_complement_tangent_statement', 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'gh_math2_acute_complement_tangent_statement', 'checker_key': 'choice_label_checker', 'equivalence_type': None, 'display_order': 2101224, 'source_order': 2101224, 'sampling_weight': 10.0}, {'textbook_example_id': 2101225, 'component_id': 'src_2101225', 'generator_key': 'src_2101225', 'presentation_mode': 'multi_choice', 'response_mode': 'multi_choice', 'interaction_type': 'multi_choice', 'source_kind': 'example', 'line_type': 'gh_math2_trig_altitude_projection_select', 'answer_type': 'multi_choice', 'answer_value_type': 'multi_choice', 'problem_type_id': 'gh_math2_trig_altitude_projection_select', 'checker_key': 'choice_label_checker', 'equivalence_type': None, 'display_order': 2101225, 'source_order': 2101225, 'sampling_weight': 10.0}, {'textbook_example_id': 2101226, 'component_id': 'src_2101226', 'generator_key': 'src_2101226', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'gh_math2_special_angles_product_and_square_sum', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'gh_math2_special_angles_product_and_square_sum', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101226, 'source_order': 2101226, 'sampling_weight': 10.0}]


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
