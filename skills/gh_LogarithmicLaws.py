from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_LogarithmicLaws'
GENERATOR_KEYS = ['src_2101533', 'src_2101536', 'src_2101534', 'src_2101537', 'src_2101535', 'src_2101538', 'src_2101539', 'src_2101540', 'src_2101541', 'src_2101542', 'src_2101543', 'src_2101544']
GENERATOR_SPECS = [{'textbook_example_id': 2101533, 'component_id': 'src_2101533', 'generator_key': 'src_2101533', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u06_src_2101533', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 7, 'source_order': 7, 'sampling_weight': 1.0}, {'textbook_example_id': 2101536, 'component_id': 'src_2101536', 'generator_key': 'src_2101536', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u06_src_2101536', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 8, 'source_order': 8, 'sampling_weight': 1.0}, {'textbook_example_id': 2101534, 'component_id': 'src_2101534', 'generator_key': 'src_2101534', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u06_src_2101534', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 9, 'source_order': 9, 'sampling_weight': 1.0}, {'textbook_example_id': 2101537, 'component_id': 'src_2101537', 'generator_key': 'src_2101537', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u06_src_2101537', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 10, 'source_order': 10, 'sampling_weight': 1.0}, {'textbook_example_id': 2101535, 'component_id': 'src_2101535', 'generator_key': 'src_2101535', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u06_src_2101535', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 11, 'source_order': 11, 'sampling_weight': 1.0}, {'textbook_example_id': 2101538, 'component_id': 'src_2101538', 'generator_key': 'src_2101538', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u06_src_2101538', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 12, 'source_order': 12, 'sampling_weight': 1.0}, {'textbook_example_id': 2101539, 'component_id': 'src_2101539', 'generator_key': 'src_2101539', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u06_src_2101539', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 24, 'source_order': 24, 'sampling_weight': 1.0}, {'textbook_example_id': 2101540, 'component_id': 'src_2101540', 'generator_key': 'src_2101540', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u06_src_2101540', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 25, 'source_order': 25, 'sampling_weight': 1.0}, {'textbook_example_id': 2101541, 'component_id': 'src_2101541', 'generator_key': 'src_2101541', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u06_src_2101541', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 30, 'source_order': 30, 'sampling_weight': 1.0}, {'textbook_example_id': 2101542, 'component_id': 'src_2101542', 'generator_key': 'src_2101542', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u06_src_2101542', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 31, 'source_order': 31, 'sampling_weight': 1.0}, {'textbook_example_id': 2101543, 'component_id': 'src_2101543', 'generator_key': 'src_2101543', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u06_src_2101543', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 33, 'source_order': 33, 'sampling_weight': 1.0}, {'textbook_example_id': 2101544, 'component_id': 'src_2101544', 'generator_key': 'src_2101544', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u06_src_2101544', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 36, 'source_order': 36, 'sampling_weight': 1.0}]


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
