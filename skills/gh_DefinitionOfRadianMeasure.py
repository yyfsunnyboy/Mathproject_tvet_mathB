from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_DefinitionOfRadianMeasure'
GENERATOR_KEYS = ['src_2101343', 'src_2101344', 'src_2101345', 'src_2101346', 'src_2101348', 'src_2101349', 'src_2101350', 'src_2101351', 'src_2101352', 'src_2101355', 'src_2101356', 'src_2101357', 'src_2101358', 'src_2101359']
GENERATOR_SPECS = [{'textbook_example_id': 2101343, 'component_id': 'src_2101343', 'generator_key': 'src_2101343', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u01_degree_to_radian', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101343, 'source_order': 2101343, 'sampling_weight': 1.0}, {'textbook_example_id': 2101344, 'component_id': 'src_2101344', 'generator_key': 'src_2101344', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u01_radian_to_degree', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101344, 'source_order': 2101344, 'sampling_weight': 1.0}, {'textbook_example_id': 2101345, 'component_id': 'src_2101345', 'generator_key': 'src_2101345', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u01_signed_both_directions', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101345, 'source_order': 2101345, 'sampling_weight': 1.0}, {'textbook_example_id': 2101346, 'component_id': 'src_2101346', 'generator_key': 'src_2101346', 'presentation_mode': 'multi_choice', 'response_mode': 'multi_choice', 'interaction_type': 'multi_choice', 'source_kind': 'example', 'line_type': None, 'answer_type': 'multi_choice', 'answer_value_type': 'multi_choice', 'problem_type_id': 'm3a_u01_coterminal_multiselect', 'checker_key': 'choice_label_checker', 'equivalence_type': 'unordered_solution_set', 'display_order': 2101346, 'source_order': 2101346, 'sampling_weight': 1.0}, {'textbook_example_id': 2101348, 'component_id': 'src_2101348', 'generator_key': 'src_2101348', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u01_closest_degree', 'checker_key': 'choice_label_checker', 'equivalence_type': 'choice_label', 'display_order': 2101348, 'source_order': 2101348, 'sampling_weight': 1.0}, {'textbook_example_id': 2101349, 'component_id': 'src_2101349', 'generator_key': 'src_2101349', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u01_degree_to_radian', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101349, 'source_order': 2101349, 'sampling_weight': 1.0}, {'textbook_example_id': 2101350, 'component_id': 'src_2101350', 'generator_key': 'src_2101350', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u01_radian_to_degree', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101350, 'source_order': 2101350, 'sampling_weight': 1.0}, {'textbook_example_id': 2101351, 'component_id': 'src_2101351', 'generator_key': 'src_2101351', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u01_conversion_table', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101351, 'source_order': 2101351, 'sampling_weight': 1.0}, {'textbook_example_id': 2101352, 'component_id': 'src_2101352', 'generator_key': 'src_2101352', 'presentation_mode': 'multi_choice', 'response_mode': 'multi_choice', 'interaction_type': 'multi_choice', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'multi_choice', 'answer_value_type': 'multi_choice', 'problem_type_id': 'm3a_u01_coterminal_multiselect', 'checker_key': 'choice_label_checker', 'equivalence_type': 'unordered_solution_set', 'display_order': 2101352, 'source_order': 2101352, 'sampling_weight': 1.0}, {'textbook_example_id': 2101355, 'component_id': 'src_2101355', 'generator_key': 'src_2101355', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u01_worksheet_02_task', 'checker_key': 'choice_label_checker', 'equivalence_type': 'choice_label', 'display_order': 2101355, 'source_order': 2101355, 'sampling_weight': 1.0}, {'textbook_example_id': 2101356, 'component_id': 'src_2101356', 'generator_key': 'src_2101356', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u01_worksheet_03_task', 'checker_key': 'choice_label_checker', 'equivalence_type': 'choice_label', 'display_order': 2101356, 'source_order': 2101356, 'sampling_weight': 1.0}, {'textbook_example_id': 2101357, 'component_id': 'src_2101357', 'generator_key': 'src_2101357', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u01_worksheet_05_task', 'checker_key': 'choice_label_checker', 'equivalence_type': 'choice_label', 'display_order': 2101357, 'source_order': 2101357, 'sampling_weight': 1.0}, {'textbook_example_id': 2101358, 'component_id': 'src_2101358', 'generator_key': 'src_2101358', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u01_worksheet_06_task', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101358, 'source_order': 2101358, 'sampling_weight': 1.0}, {'textbook_example_id': 2101359, 'component_id': 'src_2101359', 'generator_key': 'src_2101359', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u01_worksheet_07_task', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101359, 'source_order': 2101359, 'sampling_weight': 1.0}]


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
