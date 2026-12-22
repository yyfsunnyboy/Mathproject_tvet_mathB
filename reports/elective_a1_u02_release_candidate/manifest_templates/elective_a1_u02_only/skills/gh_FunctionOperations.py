from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_FunctionOperations'
GENERATOR_KEYS = ['src_2102178', 'src_2102181', 'src_2102179', 'src_2102182', 'src_2102180', 'src_2102183', 'src_2102174', 'src_2102175', 'src_2102184', 'src_2102185', 'src_2102186']
GENERATOR_SPECS = [{'textbook_example_id': 2102178, 'component_id': 'src_2102178', 'generator_key': 'src_2102178', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u02_ex4', 'checker_key': 'elective_a1_u02_verified_answer_checker', 'equivalence_type': 'elective_a1_u02_verified', 'display_order': 8, 'source_order': 8, 'sampling_weight': 1.0}, {'textbook_example_id': 2102181, 'component_id': 'src_2102181', 'generator_key': 'src_2102181', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u02_pr5', 'checker_key': 'elective_a1_u02_verified_answer_checker', 'equivalence_type': 'elective_a1_u02_verified', 'display_order': 9, 'source_order': 9, 'sampling_weight': 1.0}, {'textbook_example_id': 2102179, 'component_id': 'src_2102179', 'generator_key': 'src_2102179', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u02_ex5', 'checker_key': 'elective_a1_u02_verified_answer_checker', 'equivalence_type': 'elective_a1_u02_verified', 'display_order': 10, 'source_order': 10, 'sampling_weight': 1.0}, {'textbook_example_id': 2102182, 'component_id': 'src_2102182', 'generator_key': 'src_2102182', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u02_pr6', 'checker_key': 'elective_a1_u02_verified_answer_checker', 'equivalence_type': 'elective_a1_u02_verified', 'display_order': 11, 'source_order': 11, 'sampling_weight': 1.0}, {'textbook_example_id': 2102180, 'component_id': 'src_2102180', 'generator_key': 'src_2102180', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u02_ex6', 'checker_key': 'elective_a1_u02_verified_answer_checker', 'equivalence_type': 'elective_a1_u02_verified', 'display_order': 12, 'source_order': 12, 'sampling_weight': 1.0}, {'textbook_example_id': 2102183, 'component_id': 'src_2102183', 'generator_key': 'src_2102183', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u02_pr7', 'checker_key': 'elective_a1_u02_verified_answer_checker', 'equivalence_type': 'elective_a1_u02_verified', 'display_order': 13, 'source_order': 13, 'sampling_weight': 1.0}, {'textbook_example_id': 2102174, 'component_id': 'src_2102174', 'generator_key': 'src_2102174', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u02_tf1', 'checker_key': 'elective_a1_u02_verified_answer_checker', 'equivalence_type': 'elective_a1_u02_verified', 'display_order': 36, 'source_order': 36, 'sampling_weight': 1.0}, {'textbook_example_id': 2102175, 'component_id': 'src_2102175', 'generator_key': 'src_2102175', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u02_tf2', 'checker_key': 'elective_a1_u02_verified_answer_checker', 'equivalence_type': 'elective_a1_u02_verified', 'display_order': 37, 'source_order': 37, 'sampling_weight': 1.0}, {'textbook_example_id': 2102184, 'component_id': 'src_2102184', 'generator_key': 'src_2102184', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u02_basic3', 'checker_key': 'elective_a1_u02_verified_answer_checker', 'equivalence_type': 'elective_a1_u02_verified', 'display_order': 42, 'source_order': 42, 'sampling_weight': 1.0}, {'textbook_example_id': 2102185, 'component_id': 'src_2102185', 'generator_key': 'src_2102185', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u02_basic4', 'checker_key': 'elective_a1_u02_verified_answer_checker', 'equivalence_type': 'elective_a1_u02_verified', 'display_order': 43, 'source_order': 43, 'sampling_weight': 1.0}, {'textbook_example_id': 2102186, 'component_id': 'src_2102186', 'generator_key': 'src_2102186', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u02_basic5', 'checker_key': 'elective_a1_u02_verified_answer_checker', 'equivalence_type': 'elective_a1_u02_verified', 'display_order': 44, 'source_order': 44, 'sampling_weight': 1.0}]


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
