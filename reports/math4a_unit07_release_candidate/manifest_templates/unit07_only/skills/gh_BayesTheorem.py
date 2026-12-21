from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_BayesTheorem'
GENERATOR_KEYS = ['src_2101991', 'src_2101993', 'src_2101992', 'src_2101994', 'src_2101995', 'src_2101996', 'src_2101997', 'src_2101998']
GENERATOR_SPECS = [{'textbook_example_id': 2101991, 'component_id': 'src_2101991', 'generator_key': 'src_2101991', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u07_total_probability_and_bayes_machines', 'checker_key': 'math4a_u07_verified_answer_checker', 'equivalence_type': 'math4a_u07_verified', 'display_order': 23, 'source_order': 23, 'sampling_weight': 1.0}, {'textbook_example_id': 2101993, 'component_id': 'src_2101993', 'generator_key': 'src_2101993', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u07_bayes_group_multiple_choice', 'checker_key': 'math4a_u07_verified_answer_checker', 'equivalence_type': 'math4a_u07_verified', 'display_order': 24, 'source_order': 24, 'sampling_weight': 1.0}, {'textbook_example_id': 2101992, 'component_id': 'src_2101992', 'generator_key': 'src_2101992', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u07_screening_positive_probability_and_bayes', 'checker_key': 'math4a_u07_verified_answer_checker', 'equivalence_type': 'math4a_u07_verified', 'display_order': 25, 'source_order': 25, 'sampling_weight': 1.0}, {'textbook_example_id': 2101994, 'component_id': 'src_2101994', 'generator_key': 'src_2101994', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u07_screening_negative_bayes', 'checker_key': 'math4a_u07_verified_answer_checker', 'equivalence_type': 'math4a_u07_verified', 'display_order': 26, 'source_order': 26, 'sampling_weight': 1.0}, {'textbook_example_id': 2101995, 'component_id': 'src_2101995', 'generator_key': 'src_2101995', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u07_assessment_partition_probability_statement', 'checker_key': 'math4a_u07_verified_answer_checker', 'equivalence_type': 'math4a_u07_verified', 'display_order': 31, 'source_order': 31, 'sampling_weight': 1.0}, {'textbook_example_id': 2101996, 'component_id': 'src_2101996', 'generator_key': 'src_2101996', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u07_assessment_bayes_supplier_probability', 'checker_key': 'math4a_u07_verified_answer_checker', 'equivalence_type': 'math4a_u07_verified', 'display_order': 40, 'source_order': 40, 'sampling_weight': 1.0}, {'textbook_example_id': 2101997, 'component_id': 'src_2101997', 'generator_key': 'src_2101997', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u07_assessment_bayes_disease_type', 'checker_key': 'math4a_u07_verified_answer_checker', 'equivalence_type': 'math4a_u07_verified', 'display_order': 44, 'source_order': 44, 'sampling_weight': 1.0}, {'textbook_example_id': 2101998, 'component_id': 'src_2101998', 'generator_key': 'src_2101998', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u07_assessment_inverse_bayes_percentage', 'checker_key': 'math4a_u07_verified_answer_checker', 'equivalence_type': 'math4a_u07_verified', 'display_order': 45, 'source_order': 45, 'sampling_weight': 1.0}]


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
