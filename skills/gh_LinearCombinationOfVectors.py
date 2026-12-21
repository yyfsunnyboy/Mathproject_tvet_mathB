from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_LinearCombinationOfVectors'
GENERATOR_KEYS = ['src_2101612', 'src_2101624', 'src_2101615', 'src_2101627', 'src_2101616', 'src_2101628', 'src_2101629', 'src_2101636', 'src_2101610', 'src_2101639', 'src_2101640', 'src_2101644']
GENERATOR_SPECS = [{'textbook_example_id': 2101612, 'component_id': 'src_2101612', 'generator_key': 'src_2101612', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101612', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 14, 'source_order': 14, 'sampling_weight': 1.0}, {'textbook_example_id': 2101624, 'component_id': 'src_2101624', 'generator_key': 'src_2101624', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101624', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 15, 'source_order': 15, 'sampling_weight': 1.0}, {'textbook_example_id': 2101615, 'component_id': 'src_2101615', 'generator_key': 'src_2101615', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101615', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 20, 'source_order': 20, 'sampling_weight': 1.0}, {'textbook_example_id': 2101627, 'component_id': 'src_2101627', 'generator_key': 'src_2101627', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101627', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 21, 'source_order': 21, 'sampling_weight': 1.0}, {'textbook_example_id': 2101616, 'component_id': 'src_2101616', 'generator_key': 'src_2101616', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101616', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 22, 'source_order': 22, 'sampling_weight': 1.0}, {'textbook_example_id': 2101628, 'component_id': 'src_2101628', 'generator_key': 'src_2101628', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101628', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 23, 'source_order': 23, 'sampling_weight': 1.0}, {'textbook_example_id': 2101629, 'component_id': 'src_2101629', 'generator_key': 'src_2101629', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101629', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 25, 'source_order': 25, 'sampling_weight': 1.0}, {'textbook_example_id': 2101636, 'component_id': 'src_2101636', 'generator_key': 'src_2101636', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u08_src_2101636', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 39, 'source_order': 39, 'sampling_weight': 1.0}, {'textbook_example_id': 2101610, 'component_id': 'src_2101610', 'generator_key': 'src_2101610', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101610', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 43, 'source_order': 43, 'sampling_weight': 1.0}, {'textbook_example_id': 2101639, 'component_id': 'src_2101639', 'generator_key': 'src_2101639', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101639', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 46, 'source_order': 46, 'sampling_weight': 1.0}, {'textbook_example_id': 2101640, 'component_id': 'src_2101640', 'generator_key': 'src_2101640', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101640', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 47, 'source_order': 47, 'sampling_weight': 1.0}, {'textbook_example_id': 2101644, 'component_id': 'src_2101644', 'generator_key': 'src_2101644', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101644', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 51, 'source_order': 51, 'sampling_weight': 1.0}]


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
