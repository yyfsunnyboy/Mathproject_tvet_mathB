from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_LogarithmicEquationsAndInequalities'
GENERATOR_KEYS = ['src_2101579', 'src_2101584', 'src_2101580', 'src_2101585', 'src_2101581', 'src_2101586', 'src_2101582', 'src_2101587', 'src_2101583', 'src_2101588', 'src_2101589', 'src_2101590', 'src_2101591', 'src_2101592', 'src_2101593']
GENERATOR_SPECS = [{'textbook_example_id': 2101579, 'component_id': 'src_2101579', 'generator_key': 'src_2101579', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u07_src_2101579', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 10, 'source_order': 10, 'sampling_weight': 1.0}, {'textbook_example_id': 2101584, 'component_id': 'src_2101584', 'generator_key': 'src_2101584', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u07_src_2101584', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 11, 'source_order': 11, 'sampling_weight': 1.0}, {'textbook_example_id': 2101580, 'component_id': 'src_2101580', 'generator_key': 'src_2101580', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u07_src_2101580', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 12, 'source_order': 12, 'sampling_weight': 1.0}, {'textbook_example_id': 2101585, 'component_id': 'src_2101585', 'generator_key': 'src_2101585', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u07_src_2101585', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 13, 'source_order': 13, 'sampling_weight': 1.0}, {'textbook_example_id': 2101581, 'component_id': 'src_2101581', 'generator_key': 'src_2101581', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u07_src_2101581', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 14, 'source_order': 14, 'sampling_weight': 1.0}, {'textbook_example_id': 2101586, 'component_id': 'src_2101586', 'generator_key': 'src_2101586', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u07_src_2101586', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 15, 'source_order': 15, 'sampling_weight': 1.0}, {'textbook_example_id': 2101582, 'component_id': 'src_2101582', 'generator_key': 'src_2101582', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u07_src_2101582', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 16, 'source_order': 16, 'sampling_weight': 1.0}, {'textbook_example_id': 2101587, 'component_id': 'src_2101587', 'generator_key': 'src_2101587', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u07_src_2101587', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 17, 'source_order': 17, 'sampling_weight': 1.0}, {'textbook_example_id': 2101583, 'component_id': 'src_2101583', 'generator_key': 'src_2101583', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u07_src_2101583', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 18, 'source_order': 18, 'sampling_weight': 1.0}, {'textbook_example_id': 2101588, 'component_id': 'src_2101588', 'generator_key': 'src_2101588', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u07_src_2101588', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 19, 'source_order': 19, 'sampling_weight': 1.0}, {'textbook_example_id': 2101589, 'component_id': 'src_2101589', 'generator_key': 'src_2101589', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u07_src_2101589', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 24, 'source_order': 24, 'sampling_weight': 1.0}, {'textbook_example_id': 2101590, 'component_id': 'src_2101590', 'generator_key': 'src_2101590', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u07_src_2101590', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 27, 'source_order': 27, 'sampling_weight': 1.0}, {'textbook_example_id': 2101591, 'component_id': 'src_2101591', 'generator_key': 'src_2101591', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u07_src_2101591', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 28, 'source_order': 28, 'sampling_weight': 1.0}, {'textbook_example_id': 2101592, 'component_id': 'src_2101592', 'generator_key': 'src_2101592', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u07_src_2101592', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 29, 'source_order': 29, 'sampling_weight': 1.0}, {'textbook_example_id': 2101593, 'component_id': 'src_2101593', 'generator_key': 'src_2101593', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u07_src_2101593', 'checker_key': 'math3a_u07_verified_answer_checker', 'equivalence_type': 'math3a_u07_verified', 'display_order': 31, 'source_order': 31, 'sampling_weight': 1.0}]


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
