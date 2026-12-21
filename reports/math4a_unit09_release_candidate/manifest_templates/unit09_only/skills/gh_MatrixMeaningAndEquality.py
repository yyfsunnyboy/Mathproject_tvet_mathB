from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_MatrixMeaningAndEquality'
GENERATOR_KEYS = ['src_2102033', 'src_2102031', 'src_2102034', 'src_2102032', 'src_2102035', 'src_2102036', 'src_2102037']
GENERATOR_SPECS = [{'textbook_example_id': 2102033, 'component_id': 'src_2102033', 'generator_key': 'src_2102033', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_matrix_order_and_entry_selection', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 1, 'source_order': 1, 'sampling_weight': 1.0}, {'textbook_example_id': 2102031, 'component_id': 'src_2102031', 'generator_key': 'src_2102031', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_matrix_from_entry_formula', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 2, 'source_order': 2, 'sampling_weight': 1.0}, {'textbook_example_id': 2102034, 'component_id': 'src_2102034', 'generator_key': 'src_2102034', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_matrix_from_entry_formula', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 3, 'source_order': 3, 'sampling_weight': 1.0}, {'textbook_example_id': 2102032, 'component_id': 'src_2102032', 'generator_key': 'src_2102032', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_matrix_equality_corresponding_entries', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 4, 'source_order': 4, 'sampling_weight': 1.0}, {'textbook_example_id': 2102035, 'component_id': 'src_2102035', 'generator_key': 'src_2102035', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_matrix_equality_simultaneous_unknowns', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 5, 'source_order': 5, 'sampling_weight': 1.0}, {'textbook_example_id': 2102036, 'component_id': 'src_2102036', 'generator_key': 'src_2102036', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_assessment_matrix_from_entry_formula', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 40, 'source_order': 40, 'sampling_weight': 1.0}, {'textbook_example_id': 2102037, 'component_id': 'src_2102037', 'generator_key': 'src_2102037', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u09_assessment_matrix_equality_unknowns', 'checker_key': 'math4a_u09_verified_answer_checker', 'equivalence_type': 'math4a_u09_verified', 'display_order': 41, 'source_order': 41, 'sampling_weight': 1.0}]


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
