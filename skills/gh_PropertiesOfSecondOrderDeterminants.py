from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_PropertiesOfSecondOrderDeterminants'
GENERATOR_KEYS = ['src_2101723', 'src_2101727', 'src_2101724', 'src_2101728', 'src_2101713', 'src_2101714', 'src_2101717', 'src_2101718']
GENERATOR_SPECS = [{'textbook_example_id': 2101723, 'component_id': 'src_2101723', 'generator_key': 'src_2101723', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u10_signed_determinant_by_properties', 'checker_key': 'math3a_u10_verified_answer_checker', 'equivalence_type': 'math3a_u10_verified', 'display_order': 17, 'source_order': 17, 'sampling_weight': 1.0}, {'textbook_example_id': 2101727, 'component_id': 'src_2101727', 'generator_key': 'src_2101727', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u10_signed_determinant_adjacent_columns', 'checker_key': 'math3a_u10_verified_answer_checker', 'equivalence_type': 'math3a_u10_verified', 'display_order': 18, 'source_order': 18, 'sampling_weight': 1.0}, {'textbook_example_id': 2101724, 'component_id': 'src_2101724', 'generator_key': 'src_2101724', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u10_column_transformation_determinant', 'checker_key': 'math3a_u10_verified_answer_checker', 'equivalence_type': 'math3a_u10_verified', 'display_order': 19, 'source_order': 19, 'sampling_weight': 1.0}, {'textbook_example_id': 2101728, 'component_id': 'src_2101728', 'generator_key': 'src_2101728', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u10_column_transformation_determinant', 'checker_key': 'math3a_u10_verified_answer_checker', 'equivalence_type': 'math3a_u10_verified', 'display_order': 20, 'source_order': 20, 'sampling_weight': 1.0}, {'textbook_example_id': 2101713, 'component_id': 'src_2101713', 'generator_key': 'src_2101713', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u10_tf_determinant_factor', 'checker_key': 'math3a_u10_verified_answer_checker', 'equivalence_type': 'math3a_u10_verified', 'display_order': 23, 'source_order': 23, 'sampling_weight': 1.0}, {'textbook_example_id': 2101714, 'component_id': 'src_2101714', 'generator_key': 'src_2101714', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u10_tf_column_addition', 'checker_key': 'math3a_u10_verified_answer_checker', 'equivalence_type': 'math3a_u10_verified', 'display_order': 24, 'source_order': 24, 'sampling_weight': 1.0}, {'textbook_example_id': 2101717, 'component_id': 'src_2101717', 'generator_key': 'src_2101717', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u10_assessment_two_signed_determinants', 'checker_key': 'math3a_u10_verified_answer_checker', 'equivalence_type': 'math3a_u10_verified', 'display_order': 31, 'source_order': 31, 'sampling_weight': 1.0}, {'textbook_example_id': 2101718, 'component_id': 'src_2101718', 'generator_key': 'src_2101718', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u10_assessment_transformed_determinant', 'checker_key': 'math3a_u10_verified_answer_checker', 'equivalence_type': 'math3a_u10_verified', 'display_order': 32, 'source_order': 32, 'sampling_weight': 1.0}]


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
