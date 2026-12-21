from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_LogarithmicFunctionsAndTheirGraphs'
GENERATOR_KEYS = ['src_2101565', 'src_2101567', 'src_2101563', 'src_2101568', 'src_2101569', 'src_2101570', 'src_2101571', 'src_2101572', 'src_2101573', 'src_2101574', 'src_2101575', 'src_2101576', 'src_2101577', 'src_2101578']
GENERATOR_SPECS = [{'textbook_example_id': 2101565, 'component_id': 'src_2101565', 'generator_key': 'src_2101565', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u07_src_2101565', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 3, 'source_order': 3, 'sampling_weight': 1.0}, {'textbook_example_id': 2101567, 'component_id': 'src_2101567', 'generator_key': 'src_2101567', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u07_src_2101567', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 6, 'source_order': 6, 'sampling_weight': 1.0}, {'textbook_example_id': 2101563, 'component_id': 'src_2101563', 'generator_key': 'src_2101563', 'presentation_mode': 'multi_choice', 'response_mode': 'multi_choice', 'interaction_type': 'multi_choice', 'source_kind': 'example', 'line_type': None, 'answer_type': 'choice_label_set', 'answer_value_type': 'choice_label_set', 'problem_type_id': 'm3a_u07_src_2101563', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 7, 'source_order': 7, 'sampling_weight': 1.0}, {'textbook_example_id': 2101568, 'component_id': 'src_2101568', 'generator_key': 'src_2101568', 'presentation_mode': 'multi_choice', 'response_mode': 'multi_choice', 'interaction_type': 'multi_choice', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'choice_label_set', 'answer_value_type': 'choice_label_set', 'problem_type_id': 'm3a_u07_src_2101568', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 8, 'source_order': 8, 'sampling_weight': 1.0}, {'textbook_example_id': 2101569, 'component_id': 'src_2101569', 'generator_key': 'src_2101569', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u07_src_2101569', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 9, 'source_order': 9, 'sampling_weight': 1.0}, {'textbook_example_id': 2101570, 'component_id': 'src_2101570', 'generator_key': 'src_2101570', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u07_src_2101570', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 20, 'source_order': 20, 'sampling_weight': 1.0}, {'textbook_example_id': 2101571, 'component_id': 'src_2101571', 'generator_key': 'src_2101571', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u07_src_2101571', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 21, 'source_order': 21, 'sampling_weight': 1.0}, {'textbook_example_id': 2101572, 'component_id': 'src_2101572', 'generator_key': 'src_2101572', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u07_src_2101572', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 22, 'source_order': 22, 'sampling_weight': 1.0}, {'textbook_example_id': 2101573, 'component_id': 'src_2101573', 'generator_key': 'src_2101573', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u07_src_2101573', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 23, 'source_order': 23, 'sampling_weight': 1.0}, {'textbook_example_id': 2101574, 'component_id': 'src_2101574', 'generator_key': 'src_2101574', 'presentation_mode': 'ordered_matching', 'response_mode': 'ordered_matching', 'interaction_type': 'ordered_matching', 'source_kind': 'test', 'line_type': None, 'answer_type': 'ordered_matching', 'answer_value_type': 'ordered_matching', 'problem_type_id': 'm3a_u07_src_2101574', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 25, 'source_order': 25, 'sampling_weight': 1.0}, {'textbook_example_id': 2101575, 'component_id': 'src_2101575', 'generator_key': 'src_2101575', 'presentation_mode': 'multi_choice', 'response_mode': 'multi_choice', 'interaction_type': 'multi_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label_set', 'answer_value_type': 'choice_label_set', 'problem_type_id': 'm3a_u07_src_2101575', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 26, 'source_order': 26, 'sampling_weight': 1.0}, {'textbook_example_id': 2101576, 'component_id': 'src_2101576', 'generator_key': 'src_2101576', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u07_src_2101576', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 30, 'source_order': 30, 'sampling_weight': 1.0}, {'textbook_example_id': 2101577, 'component_id': 'src_2101577', 'generator_key': 'src_2101577', 'presentation_mode': 'multi_choice', 'response_mode': 'multi_choice', 'interaction_type': 'multi_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label_set', 'answer_value_type': 'choice_label_set', 'problem_type_id': 'm3a_u07_src_2101577', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 32, 'source_order': 32, 'sampling_weight': 1.0}, {'textbook_example_id': 2101578, 'component_id': 'src_2101578', 'generator_key': 'src_2101578', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u07_src_2101578', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 33, 'source_order': 33, 'sampling_weight': 1.0}]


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
