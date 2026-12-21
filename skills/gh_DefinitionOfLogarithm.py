from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_DefinitionOfLogarithm'
GENERATOR_KEYS = ['src_2101523', 'src_2101526', 'src_2101524', 'src_2101527', 'src_2101525', 'src_2101528', 'src_2101529', 'src_2101530', 'src_2101531', 'src_2101532']
GENERATOR_SPECS = [{'textbook_example_id': 2101523, 'component_id': 'src_2101523', 'generator_key': 'src_2101523', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u06_src_2101523', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 1, 'source_order': 1, 'sampling_weight': 1.0}, {'textbook_example_id': 2101526, 'component_id': 'src_2101526', 'generator_key': 'src_2101526', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u06_src_2101526', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 2, 'source_order': 2, 'sampling_weight': 1.0}, {'textbook_example_id': 2101524, 'component_id': 'src_2101524', 'generator_key': 'src_2101524', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u06_src_2101524', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 3, 'source_order': 3, 'sampling_weight': 1.0}, {'textbook_example_id': 2101527, 'component_id': 'src_2101527', 'generator_key': 'src_2101527', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u06_src_2101527', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 4, 'source_order': 4, 'sampling_weight': 1.0}, {'textbook_example_id': 2101525, 'component_id': 'src_2101525', 'generator_key': 'src_2101525', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u06_src_2101525', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 5, 'source_order': 5, 'sampling_weight': 1.0}, {'textbook_example_id': 2101528, 'component_id': 'src_2101528', 'generator_key': 'src_2101528', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u06_src_2101528', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 6, 'source_order': 6, 'sampling_weight': 1.0}, {'textbook_example_id': 2101529, 'component_id': 'src_2101529', 'generator_key': 'src_2101529', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u06_src_2101529', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 23, 'source_order': 23, 'sampling_weight': 1.0}, {'textbook_example_id': 2101530, 'component_id': 'src_2101530', 'generator_key': 'src_2101530', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u06_src_2101530', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 28, 'source_order': 28, 'sampling_weight': 1.0}, {'textbook_example_id': 2101531, 'component_id': 'src_2101531', 'generator_key': 'src_2101531', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u06_src_2101531', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 29, 'source_order': 29, 'sampling_weight': 1.0}, {'textbook_example_id': 2101532, 'component_id': 'src_2101532', 'generator_key': 'src_2101532', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u06_src_2101532', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 38, 'source_order': 38, 'sampling_weight': 1.0}]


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
