from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_LimitOfInfiniteSequences'
GENERATOR_KEYS = ['src_2102122', 'src_2102124', 'src_2102125', 'src_2102123', 'src_2102126', 'src_2102127', 'src_2102128', 'src_2102129']
GENERATOR_SPECS = [{'textbook_example_id': 2102122, 'component_id': 'src_2102122', 'generator_key': 'src_2102122', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_ex1', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 1, 'source_order': 1, 'sampling_weight': 1.0}, {'textbook_example_id': 2102124, 'component_id': 'src_2102124', 'generator_key': 'src_2102124', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_pr1', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 2, 'source_order': 2, 'sampling_weight': 1.0}, {'textbook_example_id': 2102125, 'component_id': 'src_2102125', 'generator_key': 'src_2102125', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_pr2', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 3, 'source_order': 3, 'sampling_weight': 1.0}, {'textbook_example_id': 2102123, 'component_id': 'src_2102123', 'generator_key': 'src_2102123', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_ex2', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 4, 'source_order': 4, 'sampling_weight': 1.0}, {'textbook_example_id': 2102126, 'component_id': 'src_2102126', 'generator_key': 'src_2102126', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_pr3', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 5, 'source_order': 5, 'sampling_weight': 1.0}, {'textbook_example_id': 2102127, 'component_id': 'src_2102127', 'generator_key': 'src_2102127', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_tf1', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 31, 'source_order': 31, 'sampling_weight': 1.0}, {'textbook_example_id': 2102128, 'component_id': 'src_2102128', 'generator_key': 'src_2102128', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_tf2', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 32, 'source_order': 32, 'sampling_weight': 1.0}, {'textbook_example_id': 2102129, 'component_id': 'src_2102129', 'generator_key': 'src_2102129', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_basic1', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 34, 'source_order': 34, 'sampling_weight': 1.0}]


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
