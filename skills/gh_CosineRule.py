from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_CosineRule'
GENERATOR_KEYS = ['src_2101306', 'src_2101307', 'src_2101308', 'src_2101309', 'src_2101310', 'src_2101311', 'src_2101312', 'src_2101313', 'src_2101314', 'src_2101315', 'src_2101316', 'src_2101317', 'src_2101318', 'src_2101319', 'src_2101320', 'src_2101329', 'src_2101330', 'src_2101332']
GENERATOR_SPECS = [{'textbook_example_id': 2101306, 'component_id': 'src_2101306', 'generator_key': 'src_2101306', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'sas_missing_side', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'sas_missing_side', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101306, 'source_order': 2101306, 'sampling_weight': 1.0}, {'textbook_example_id': 2101307, 'component_id': 'src_2101307', 'generator_key': 'src_2101307', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'sss_prescribed_and_largest_angle', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'sss_prescribed_and_largest_angle', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101307, 'source_order': 2101307, 'sampling_weight': 1.0}, {'textbook_example_id': 2101308, 'component_id': 'src_2101308', 'generator_key': 'src_2101308', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'shared_angle_nested_triangles', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'shared_angle_nested_triangles', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101308, 'source_order': 2101308, 'sampling_weight': 1.0}, {'textbook_example_id': 2101309, 'component_id': 'src_2101309', 'generator_key': 'src_2101309', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'aperture_hexagon_forward', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'aperture_hexagon_forward', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101309, 'source_order': 2101309, 'sampling_weight': 1.0}, {'textbook_example_id': 2101310, 'component_id': 'src_2101310', 'generator_key': 'src_2101310', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'survey_lake_sas_integer', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'survey_lake_sas_integer', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101310, 'source_order': 2101310, 'sampling_weight': 1.0}, {'textbook_example_id': 2101311, 'component_id': 'src_2101311', 'generator_key': 'src_2101311', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'tower_tangents_and_second_point', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'tower_tangents_and_second_point', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101311, 'source_order': 2101311, 'sampling_weight': 1.0}, {'textbook_example_id': 2101312, 'component_id': 'src_2101312', 'generator_key': 'src_2101312', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'sas_missing_side', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'sas_missing_side', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101312, 'source_order': 2101312, 'sampling_weight': 1.0}, {'textbook_example_id': 2101313, 'component_id': 'src_2101313', 'generator_key': 'src_2101313', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'sss_prescribed_and_smallest_angle', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'sss_prescribed_and_smallest_angle', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101313, 'source_order': 2101313, 'sampling_weight': 1.0}, {'textbook_example_id': 2101314, 'component_id': 'src_2101314', 'generator_key': 'src_2101314', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'sss_median_only', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'sss_median_only', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101314, 'source_order': 2101314, 'sampling_weight': 1.0}, {'textbook_example_id': 2101315, 'component_id': 'src_2101315', 'generator_key': 'src_2101315', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'aperture_triangle_inverse', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'aperture_triangle_inverse', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101315, 'source_order': 2101315, 'sampling_weight': 1.0}, {'textbook_example_id': 2101316, 'component_id': 'src_2101316', 'generator_key': 'src_2101316', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'survey_hill_sas_integer', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'survey_hill_sas_integer', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101316, 'source_order': 2101316, 'sampling_weight': 1.0}, {'textbook_example_id': 2101317, 'component_id': 'src_2101317', 'generator_key': 'src_2101317', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'helicopter_orthogonal_ground_range', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'helicopter_orthogonal_ground_range', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101317, 'source_order': 2101317, 'sampling_weight': 1.0}, {'textbook_example_id': 2101318, 'component_id': 'src_2101318', 'generator_key': 'src_2101318', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'exercise', 'line_type': 'sas_area_and_bisector', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'sas_area_and_bisector', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101318, 'source_order': 2101318, 'sampling_weight': 1.0}, {'textbook_example_id': 2101319, 'component_id': 'src_2101319', 'generator_key': 'src_2101319', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'exercise', 'line_type': 'sas_missing_side_given_cosine', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'sas_missing_side_given_cosine', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101319, 'source_order': 2101319, 'sampling_weight': 1.0}, {'textbook_example_id': 2101320, 'component_id': 'src_2101320', 'generator_key': 'src_2101320', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'exercise', 'line_type': 'sss_angle_and_median', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'sss_angle_and_median', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101320, 'source_order': 2101320, 'sampling_weight': 1.0}, {'textbook_example_id': 2101329, 'component_id': 'src_2101329', 'generator_key': 'src_2101329', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'exercise', 'line_type': 'tf_obtuse_opposite_square', 'answer_type': 'single_choice', 'answer_value_type': 'single_choice', 'problem_type_id': 'tf_obtuse_opposite_square', 'checker_key': 'choice_label_checker', 'equivalence_type': 'choice_label', 'display_order': 2101329, 'source_order': 2101329, 'sampling_weight': 1.0}, {'textbook_example_id': 2101330, 'component_id': 'src_2101330', 'generator_key': 'src_2101330', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'exercise', 'line_type': 'tf_acute_from_three_sides', 'answer_type': 'single_choice', 'answer_value_type': 'single_choice', 'problem_type_id': 'tf_acute_from_three_sides', 'checker_key': 'choice_label_checker', 'equivalence_type': 'choice_label', 'display_order': 2101330, 'source_order': 2101330, 'sampling_weight': 1.0}, {'textbook_example_id': 2101332, 'component_id': 'src_2101332', 'generator_key': 'src_2101332', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'exercise', 'line_type': 'finger_two_cosine_directions', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'finger_two_cosine_directions', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101332, 'source_order': 2101332, 'sampling_weight': 1.0}]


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
