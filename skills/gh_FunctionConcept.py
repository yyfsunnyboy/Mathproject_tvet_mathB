from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_FunctionConcept'
GENERATOR_KEYS = ['src_2102167', 'src_2102170', 'src_2102168', 'src_2102171', 'src_2102169', 'src_2102172', 'src_2102173', 'src_2102175', 'src_2102176']
GENERATOR_SPECS = [{'textbook_example_id': 2102167, 'component_id': 'src_2102167', 'generator_key': 'src_2102167', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u02_ex1', 'checker_key': 'elective_a1_u02_verified_answer_checker', 'equivalence_type': 'elective_a1_u02_verified', 'display_order': 1, 'source_order': 1, 'sampling_weight': 1.0}, {'textbook_example_id': 2102170, 'component_id': 'src_2102170', 'generator_key': 'src_2102170', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u02_pr1', 'checker_key': 'elective_a1_u02_verified_answer_checker', 'equivalence_type': 'elective_a1_u02_verified', 'display_order': 2, 'source_order': 2, 'sampling_weight': 1.0}, {'textbook_example_id': 2102168, 'component_id': 'src_2102168', 'generator_key': 'src_2102168', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u02_ex2', 'checker_key': 'elective_a1_u02_verified_answer_checker', 'equivalence_type': 'elective_a1_u02_verified', 'display_order': 3, 'source_order': 3, 'sampling_weight': 1.0}, {'textbook_example_id': 2102171, 'component_id': 'src_2102171', 'generator_key': 'src_2102171', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u02_pr2', 'checker_key': 'elective_a1_u02_verified_answer_checker', 'equivalence_type': 'elective_a1_u02_verified', 'display_order': 4, 'source_order': 4, 'sampling_weight': 1.0}, {'textbook_example_id': 2102169, 'component_id': 'src_2102169', 'generator_key': 'src_2102169', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u02_ex3', 'checker_key': 'elective_a1_u02_verified_answer_checker', 'equivalence_type': 'elective_a1_u02_verified', 'display_order': 5, 'source_order': 5, 'sampling_weight': 1.0}, {'textbook_example_id': 2102172, 'component_id': 'src_2102172', 'generator_key': 'src_2102172', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u02_pr3', 'checker_key': 'elective_a1_u02_verified_answer_checker', 'equivalence_type': 'elective_a1_u02_verified', 'display_order': 6, 'source_order': 6, 'sampling_weight': 1.0}, {'textbook_example_id': 2102173, 'component_id': 'src_2102173', 'generator_key': 'src_2102173', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u02_pr4', 'checker_key': 'elective_a1_u02_verified_answer_checker', 'equivalence_type': 'elective_a1_u02_verified', 'display_order': 7, 'source_order': 7, 'sampling_weight': 1.0}, {'textbook_example_id': 2102175, 'component_id': 'src_2102175', 'generator_key': 'src_2102175', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u02_basic1', 'checker_key': 'elective_a1_u02_verified_answer_checker', 'equivalence_type': 'elective_a1_u02_verified', 'display_order': 40, 'source_order': 40, 'sampling_weight': 1.0}, {'textbook_example_id': 2102176, 'component_id': 'src_2102176', 'generator_key': 'src_2102176', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u02_basic2', 'checker_key': 'elective_a1_u02_verified_answer_checker', 'equivalence_type': 'elective_a1_u02_verified', 'display_order': 41, 'source_order': 41, 'sampling_weight': 1.0}]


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
