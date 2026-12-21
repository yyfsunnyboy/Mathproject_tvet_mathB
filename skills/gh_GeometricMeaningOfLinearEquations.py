from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_GeometricMeaningOfLinearEquations'
GENERATOR_KEYS = ['src_2101721', 'src_2101725', 'src_2101722', 'src_2101726', 'src_2101701', 'src_2101730', 'src_2101703']
GENERATOR_SPECS = [{'textbook_example_id': 2101721, 'component_id': 'src_2101721', 'generator_key': 'src_2101721', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u10_parallel_excluding_coincident', 'checker_key': 'math3a_u10_verified_answer_checker', 'equivalence_type': 'math3a_u10_verified', 'display_order': 13, 'source_order': 13, 'sampling_weight': 1.0}, {'textbook_example_id': 2101725, 'component_id': 'src_2101725', 'generator_key': 'src_2101725', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u10_parameter_no_solution_and_infinite', 'checker_key': 'math3a_u10_verified_answer_checker', 'equivalence_type': 'math3a_u10_verified', 'display_order': 14, 'source_order': 14, 'sampling_weight': 1.0}, {'textbook_example_id': 2101722, 'component_id': 'src_2101722', 'generator_key': 'src_2101722', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u10_unique_solution_parameter_range_symbolic', 'checker_key': 'math3a_u10_verified_answer_checker', 'equivalence_type': 'math3a_u10_verified', 'display_order': 15, 'source_order': 15, 'sampling_weight': 1.0}, {'textbook_example_id': 2101726, 'component_id': 'src_2101726', 'generator_key': 'src_2101726', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u10_unique_solution_parameter_range_symbolic', 'checker_key': 'math3a_u10_verified_answer_checker', 'equivalence_type': 'math3a_u10_verified', 'display_order': 16, 'source_order': 16, 'sampling_weight': 1.0}, {'textbook_example_id': 2101701, 'component_id': 'src_2101701', 'generator_key': 'src_2101701', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u10_tf_infinite_solution_classification', 'checker_key': 'math3a_u10_verified_answer_checker', 'equivalence_type': 'math3a_u10_verified', 'display_order': 22, 'source_order': 22, 'sampling_weight': 1.0}, {'textbook_example_id': 2101730, 'component_id': 'src_2101730', 'generator_key': 'src_2101730', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u10_assessment_symbolic_solution_exclusions', 'checker_key': 'math3a_u10_verified_answer_checker', 'equivalence_type': 'math3a_u10_verified', 'display_order': 29, 'source_order': 29, 'sampling_weight': 1.0}, {'textbook_example_id': 2101703, 'component_id': 'src_2101703', 'generator_key': 'src_2101703', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u10_assessment_parallel_and_coincident', 'checker_key': 'math3a_u10_verified_answer_checker', 'equivalence_type': 'math3a_u10_verified', 'display_order': 30, 'source_order': 30, 'sampling_weight': 1.0}]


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
