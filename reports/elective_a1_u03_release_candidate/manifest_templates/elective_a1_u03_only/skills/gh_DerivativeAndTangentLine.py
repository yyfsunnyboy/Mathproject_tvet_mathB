from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_DerivativeAndTangentLine'
GENERATOR_KEYS = ['src_2102222', 'src_2102225', 'src_2102223', 'src_2102226', 'src_2102224', 'src_2102227', 'src_2102228', 'src_2102249', 'src_2102275', 'src_2102280', 'src_2102230']
GENERATOR_SPECS = [{'textbook_example_id': 2102222, 'component_id': 'src_2102222', 'generator_key': 'src_2102222', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u03_ex1', 'checker_key': 'elective_a1_u03_verified_answer_checker', 'equivalence_type': 'elective_a1_u03_verified', 'display_order': 1, 'source_order': 1, 'sampling_weight': 1.0}, {'textbook_example_id': 2102225, 'component_id': 'src_2102225', 'generator_key': 'src_2102225', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u03_pr1', 'checker_key': 'elective_a1_u03_verified_answer_checker', 'equivalence_type': 'elective_a1_u03_verified', 'display_order': 2, 'source_order': 2, 'sampling_weight': 1.0}, {'textbook_example_id': 2102223, 'component_id': 'src_2102223', 'generator_key': 'src_2102223', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u03_ex2', 'checker_key': 'elective_a1_u03_verified_answer_checker', 'equivalence_type': 'elective_a1_u03_verified', 'display_order': 3, 'source_order': 3, 'sampling_weight': 1.0}, {'textbook_example_id': 2102226, 'component_id': 'src_2102226', 'generator_key': 'src_2102226', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u03_pr2', 'checker_key': 'elective_a1_u03_verified_answer_checker', 'equivalence_type': 'elective_a1_u03_verified', 'display_order': 4, 'source_order': 4, 'sampling_weight': 1.0}, {'textbook_example_id': 2102224, 'component_id': 'src_2102224', 'generator_key': 'src_2102224', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u03_ex3', 'checker_key': 'elective_a1_u03_verified_answer_checker', 'equivalence_type': 'elective_a1_u03_verified', 'display_order': 5, 'source_order': 5, 'sampling_weight': 1.0}, {'textbook_example_id': 2102227, 'component_id': 'src_2102227', 'generator_key': 'src_2102227', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u03_pr3', 'checker_key': 'elective_a1_u03_verified_answer_checker', 'equivalence_type': 'elective_a1_u03_verified', 'display_order': 6, 'source_order': 6, 'sampling_weight': 1.0}, {'textbook_example_id': 2102228, 'component_id': 'src_2102228', 'generator_key': 'src_2102228', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u03_tf1', 'checker_key': 'elective_a1_u03_verified_answer_checker', 'equivalence_type': 'elective_a1_u03_verified', 'display_order': 41, 'source_order': 41, 'sampling_weight': 1.0}, {'textbook_example_id': 2102249, 'component_id': 'src_2102249', 'generator_key': 'src_2102249', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u03_tf2', 'checker_key': 'elective_a1_u03_verified_answer_checker', 'equivalence_type': 'elective_a1_u03_verified', 'display_order': 42, 'source_order': 42, 'sampling_weight': 1.0}, {'textbook_example_id': 2102275, 'component_id': 'src_2102275', 'generator_key': 'src_2102275', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u03_tf4', 'checker_key': 'elective_a1_u03_verified_answer_checker', 'equivalence_type': 'elective_a1_u03_verified', 'display_order': 44, 'source_order': 44, 'sampling_weight': 1.0}, {'textbook_example_id': 2102280, 'component_id': 'src_2102280', 'generator_key': 'src_2102280', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u03_adv14', 'checker_key': 'elective_a1_u03_verified_answer_checker', 'equivalence_type': 'elective_a1_u03_verified', 'display_order': 58, 'source_order': 58, 'sampling_weight': 1.0}, {'textbook_example_id': 2102230, 'component_id': 'src_2102230', 'generator_key': 'src_2102230', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u03_adv17', 'checker_key': 'elective_a1_u03_verified_answer_checker', 'equivalence_type': 'elective_a1_u03_verified', 'display_order': 61, 'source_order': 61, 'sampling_weight': 1.0}]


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
