from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_ScalarMultiplicationOfVectors'
GENERATOR_KEYS = ['src_2101622', 'src_2101611', 'src_2101623', 'src_2101625', 'src_2101614', 'src_2101626', 'src_2101635', 'src_2101609', 'src_2101637', 'src_2101645']
GENERATOR_SPECS = [{'textbook_example_id': 2101622, 'component_id': 'src_2101622', 'generator_key': 'src_2101622', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101622', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 11, 'source_order': 11, 'sampling_weight': 1.0}, {'textbook_example_id': 2101611, 'component_id': 'src_2101611', 'generator_key': 'src_2101611', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101611', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 12, 'source_order': 12, 'sampling_weight': 1.0}, {'textbook_example_id': 2101623, 'component_id': 'src_2101623', 'generator_key': 'src_2101623', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101623', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 13, 'source_order': 13, 'sampling_weight': 1.0}, {'textbook_example_id': 2101625, 'component_id': 'src_2101625', 'generator_key': 'src_2101625', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101625', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 17, 'source_order': 17, 'sampling_weight': 1.0}, {'textbook_example_id': 2101614, 'component_id': 'src_2101614', 'generator_key': 'src_2101614', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101614', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 18, 'source_order': 18, 'sampling_weight': 1.0}, {'textbook_example_id': 2101626, 'component_id': 'src_2101626', 'generator_key': 'src_2101626', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101626', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 19, 'source_order': 19, 'sampling_weight': 1.0}, {'textbook_example_id': 2101635, 'component_id': 'src_2101635', 'generator_key': 'src_2101635', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u08_src_2101635', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 37, 'source_order': 37, 'sampling_weight': 1.0}, {'textbook_example_id': 2101609, 'component_id': 'src_2101609', 'generator_key': 'src_2101609', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101609', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 42, 'source_order': 42, 'sampling_weight': 1.0}, {'textbook_example_id': 2101637, 'component_id': 'src_2101637', 'generator_key': 'src_2101637', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101637', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 44, 'source_order': 44, 'sampling_weight': 1.0}, {'textbook_example_id': 2101645, 'component_id': 'src_2101645', 'generator_key': 'src_2101645', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101645', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 52, 'source_order': 52, 'sampling_weight': 1.0}]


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
