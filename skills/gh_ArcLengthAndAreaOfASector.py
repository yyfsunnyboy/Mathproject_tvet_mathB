from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_ArcLengthAndAreaOfASector'
GENERATOR_KEYS = ['src_2101347', 'src_2101353', 'src_2101354', 'src_2101361', 'src_2101362', 'src_2101363', 'src_2101364', 'src_2101367', 'src_2101368', 'src_2101369', 'src_2101372', 'src_2101373', 'src_2101374', 'src_2101375', 'src_2101376', 'src_2101377', 'src_2101378', 'src_2101379']
GENERATOR_SPECS = [{'textbook_example_id': 2101347, 'component_id': 'src_2101347', 'generator_key': 'src_2101347', 'presentation_mode': 'short_answer', 'response_mode': 'expression', 'interaction_type': 'expression', 'source_kind': 'example', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u01_direct_sector', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101347, 'source_order': 2101347, 'sampling_weight': 1.0}, {'textbook_example_id': 2101353, 'component_id': 'src_2101353', 'generator_key': 'src_2101353', 'presentation_mode': 'short_answer', 'response_mode': 'expression', 'interaction_type': 'expression', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u01_infer_angle_from_arc', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101353, 'source_order': 2101353, 'sampling_weight': 1.0}, {'textbook_example_id': 2101354, 'component_id': 'src_2101354', 'generator_key': 'src_2101354', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u01_worksheet_01_task', 'checker_key': 'choice_label_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101354, 'source_order': 2101354, 'sampling_weight': 1.0}, {'textbook_example_id': 2101361, 'component_id': 'src_2101361', 'generator_key': 'src_2101361', 'presentation_mode': 'multiple_inputs', 'response_mode': 'expression', 'interaction_type': 'expression', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u01_worksheet_14_task', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101361, 'source_order': 2101361, 'sampling_weight': 1.0}, {'textbook_example_id': 2101362, 'component_id': 'src_2101362', 'generator_key': 'src_2101362', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u01_three_equal_tangent_circles', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101362, 'source_order': 2101362, 'sampling_weight': 1.0}, {'textbook_example_id': 2101363, 'component_id': 'src_2101363', 'generator_key': 'src_2101363', 'presentation_mode': 'multiple_inputs', 'response_mode': 'expression', 'interaction_type': 'expression', 'source_kind': 'example', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u01_earth_arc_and_radius', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101363, 'source_order': 2101363, 'sampling_weight': 1.0}, {'textbook_example_id': 2101364, 'component_id': 'src_2101364', 'generator_key': 'src_2101364', 'presentation_mode': 'multiple_inputs', 'response_mode': 'expression', 'interaction_type': 'expression', 'source_kind': 'example', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u01_pointed_arch_arc', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101364, 'source_order': 2101364, 'sampling_weight': 1.0}, {'textbook_example_id': 2101367, 'component_id': 'src_2101367', 'generator_key': 'src_2101367', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u01_two_unequal_tangent_circles', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101367, 'source_order': 2101367, 'sampling_weight': 1.0}, {'textbook_example_id': 2101368, 'component_id': 'src_2101368', 'generator_key': 'src_2101368', 'presentation_mode': 'short_answer', 'response_mode': 'expression', 'interaction_type': 'expression', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u01_rolling_wheel_first_contact', 'checker_key': 'integer_checker', 'equivalence_type': 'numeric_exact', 'display_order': 2101368, 'source_order': 2101368, 'sampling_weight': 1.0}, {'textbook_example_id': 2101369, 'component_id': 'src_2101369', 'generator_key': 'src_2101369', 'presentation_mode': 'short_answer', 'response_mode': 'expression', 'interaction_type': 'expression', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u01_pointed_arch_shaded_area', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101369, 'source_order': 2101369, 'sampling_weight': 1.0}, {'textbook_example_id': 2101372, 'component_id': 'src_2101372', 'generator_key': 'src_2101372', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u01_worksheet_04_task', 'checker_key': 'choice_label_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101372, 'source_order': 2101372, 'sampling_weight': 1.0}, {'textbook_example_id': 2101373, 'component_id': 'src_2101373', 'generator_key': 'src_2101373', 'presentation_mode': 'short_answer', 'response_mode': 'expression', 'interaction_type': 'expression', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u01_worksheet_08_task', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101373, 'source_order': 2101373, 'sampling_weight': 1.0}, {'textbook_example_id': 2101374, 'component_id': 'src_2101374', 'generator_key': 'src_2101374', 'presentation_mode': 'short_answer', 'response_mode': 'expression', 'interaction_type': 'expression', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u01_worksheet_09_task', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101374, 'source_order': 2101374, 'sampling_weight': 1.0}, {'textbook_example_id': 2101375, 'component_id': 'src_2101375', 'generator_key': 'src_2101375', 'presentation_mode': 'short_answer', 'response_mode': 'expression', 'interaction_type': 'expression', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u01_worksheet_10_task', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101375, 'source_order': 2101375, 'sampling_weight': 1.0}, {'textbook_example_id': 2101376, 'component_id': 'src_2101376', 'generator_key': 'src_2101376', 'presentation_mode': 'short_answer', 'response_mode': 'expression', 'interaction_type': 'expression', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u01_worksheet_12_task', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101376, 'source_order': 2101376, 'sampling_weight': 1.0}, {'textbook_example_id': 2101377, 'component_id': 'src_2101377', 'generator_key': 'src_2101377', 'presentation_mode': 'short_answer', 'response_mode': 'expression', 'interaction_type': 'expression', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u01_worksheet_13_task', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101377, 'source_order': 2101377, 'sampling_weight': 1.0}, {'textbook_example_id': 2101378, 'component_id': 'src_2101378', 'generator_key': 'src_2101378', 'presentation_mode': 'short_answer', 'response_mode': 'expression', 'interaction_type': 'expression', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u01_worksheet_15_task', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101378, 'source_order': 2101378, 'sampling_weight': 1.0}, {'textbook_example_id': 2101379, 'component_id': 'src_2101379', 'generator_key': 'src_2101379', 'presentation_mode': 'short_answer', 'response_mode': 'expression', 'interaction_type': 'expression', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u01_worksheet_16_task', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101379, 'source_order': 2101379, 'sampling_weight': 1.0}]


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
