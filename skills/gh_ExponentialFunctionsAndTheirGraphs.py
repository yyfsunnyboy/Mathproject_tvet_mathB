from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_ExponentialFunctionsAndTheirGraphs'
GENERATOR_KEYS = ['src_2101496', 'src_2101493', 'src_2101497', 'src_2101498', 'src_2101499', 'src_2101500', 'src_2101501', 'src_2101502', 'src_2101503', 'src_2101504']
GENERATOR_SPECS = [{'textbook_example_id': 2101496, 'component_id': 'src_2101496', 'generator_key': 'src_2101496', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u05_reflect_exponential_in_y_axis', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 5, 'source_order': 5, 'sampling_weight': 1.0}, {'textbook_example_id': 2101493, 'component_id': 'src_2101493', 'generator_key': 'src_2101493', 'presentation_mode': 'multi_choice', 'response_mode': 'multi_choice', 'interaction_type': 'multi_choice', 'source_kind': 'example', 'line_type': None, 'answer_type': 'choice_label_set', 'answer_value_type': 'choice_label_set', 'problem_type_id': 'm3a_u05_identify_exponential_curves', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 6, 'source_order': 6, 'sampling_weight': 1.0}, {'textbook_example_id': 2101497, 'component_id': 'src_2101497', 'generator_key': 'src_2101497', 'presentation_mode': 'multi_choice', 'response_mode': 'multi_choice', 'interaction_type': 'multi_choice', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'choice_label_set', 'answer_value_type': 'choice_label_set', 'problem_type_id': 'm3a_u05_reflect_and_compare_exponential_curves', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 7, 'source_order': 7, 'sampling_weight': 1.0}, {'textbook_example_id': 2101498, 'component_id': 'src_2101498', 'generator_key': 'src_2101498', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u05_worksheet_01_task', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 18, 'source_order': 18, 'sampling_weight': 1.0}, {'textbook_example_id': 2101499, 'component_id': 'src_2101499', 'generator_key': 'src_2101499', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u05_worksheet_02_task', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 19, 'source_order': 19, 'sampling_weight': 1.0}, {'textbook_example_id': 2101500, 'component_id': 'src_2101500', 'generator_key': 'src_2101500', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u05_worksheet_03_task', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 20, 'source_order': 20, 'sampling_weight': 1.0}, {'textbook_example_id': 2101501, 'component_id': 'src_2101501', 'generator_key': 'src_2101501', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u05_worksheet_04_task', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 21, 'source_order': 21, 'sampling_weight': 1.0}, {'textbook_example_id': 2101502, 'component_id': 'src_2101502', 'generator_key': 'src_2101502', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u05_worksheet_05_task', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 22, 'source_order': 22, 'sampling_weight': 1.0}, {'textbook_example_id': 2101503, 'component_id': 'src_2101503', 'generator_key': 'src_2101503', 'presentation_mode': 'ordered_matching', 'response_mode': 'ordered_matching', 'interaction_type': 'ordered_matching', 'source_kind': 'test', 'line_type': None, 'answer_type': 'ordered_matching', 'answer_value_type': 'ordered_matching', 'problem_type_id': 'm3a_u05_worksheet_06_task', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 23, 'source_order': 23, 'sampling_weight': 1.0}, {'textbook_example_id': 2101504, 'component_id': 'src_2101504', 'generator_key': 'src_2101504', 'presentation_mode': 'multi_choice', 'response_mode': 'multi_choice', 'interaction_type': 'multi_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label_set', 'answer_value_type': 'choice_label_set', 'problem_type_id': 'm3a_u05_worksheet_07_task', 'checker_key': 'math3a_u05_verified_answer_checker', 'equivalence_type': 'math3a_u05_verified', 'display_order': 24, 'source_order': 24, 'sampling_weight': 1.0}]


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
