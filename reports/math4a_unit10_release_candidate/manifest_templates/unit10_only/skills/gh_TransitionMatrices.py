from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_TransitionMatrices'
GENERATOR_KEYS = ['src_2102113', 'src_2102114', 'src_2102116', 'src_2102115', 'src_2102117', 'src_2102118', 'src_2102119', 'src_2102120', 'src_2102121']
GENERATOR_SPECS = [{'textbook_example_id': 2102113, 'component_id': 'src_2102113', 'generator_key': 'src_2102113', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_population_one_and_two_steps', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 18, 'source_order': 18, 'sampling_weight': 1.0}, {'textbook_example_id': 2102114, 'component_id': 'src_2102114', 'generator_key': 'src_2102114', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_transition_matrix_and_two_periods', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 19, 'source_order': 19, 'sampling_weight': 1.0}, {'textbook_example_id': 2102116, 'component_id': 'src_2102116', 'generator_key': 'src_2102116', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_employee_transition_matrix_and_two_periods', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 20, 'source_order': 20, 'sampling_weight': 1.0}, {'textbook_example_id': 2102115, 'component_id': 'src_2102115', 'generator_key': 'src_2102115', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_initial_choice_transition_matrix_and_limit', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 21, 'source_order': 21, 'sampling_weight': 1.0}, {'textbook_example_id': 2102117, 'component_id': 'src_2102117', 'generator_key': 'src_2102117', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_stationary_driving_proportion', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 22, 'source_order': 22, 'sampling_weight': 1.0}, {'textbook_example_id': 2102118, 'component_id': 'src_2102118', 'generator_key': 'src_2102118', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_assessment_transition_matrix_statement', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 26, 'source_order': 26, 'sampling_weight': 1.0}, {'textbook_example_id': 2102119, 'component_id': 'src_2102119', 'generator_key': 'src_2102119', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_assessment_taxi_transition_matrix_and_probabilities', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 32, 'source_order': 32, 'sampling_weight': 1.0}, {'textbook_example_id': 2102120, 'component_id': 'src_2102120', 'generator_key': 'src_2102120', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_assessment_stationary_bare_land', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 33, 'source_order': 33, 'sampling_weight': 1.0}, {'textbook_example_id': 2102121, 'component_id': 'src_2102121', 'generator_key': 'src_2102121', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_assessment_water_pouring_transition', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 37, 'source_order': 37, 'sampling_weight': 1.0}]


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
