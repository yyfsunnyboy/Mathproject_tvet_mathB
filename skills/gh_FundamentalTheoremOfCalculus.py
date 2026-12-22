from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_FundamentalTheoremOfCalculus'
GENERATOR_KEYS = ['src_2102348', 'src_2102352', 'src_2102349', 'src_2102353', 'src_2102350', 'src_2102354', 'src_2102351', 'src_2102355', 'src_2102356', 'src_2102357', 'src_2102358', 'src_2102380', 'src_2102359', 'src_2102362', 'src_2102389']
GENERATOR_SPECS = [{'textbook_example_id': 2102348, 'component_id': 'src_2102348', 'generator_key': 'src_2102348', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u05_evaluate_polynomial_integrals', 'checker_key': 'elective_a1_u05_verified_answer_checker', 'equivalence_type': 'elective_a1_u05_verified', 'display_order': 9, 'source_order': 9, 'sampling_weight': 1.0}, {'textbook_example_id': 2102352, 'component_id': 'src_2102352', 'generator_key': 'src_2102352', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u05_evaluate_polynomial_integrals', 'checker_key': 'elective_a1_u05_verified_answer_checker', 'equivalence_type': 'elective_a1_u05_verified', 'display_order': 10, 'source_order': 10, 'sampling_weight': 1.0}, {'textbook_example_id': 2102349, 'component_id': 'src_2102349', 'generator_key': 'src_2102349', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u05_integral_parameter_system', 'checker_key': 'elective_a1_u05_verified_answer_checker', 'equivalence_type': 'elective_a1_u05_verified', 'display_order': 11, 'source_order': 11, 'sampling_weight': 1.0}, {'textbook_example_id': 2102353, 'component_id': 'src_2102353', 'generator_key': 'src_2102353', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u05_integral_parameter_system', 'checker_key': 'elective_a1_u05_verified_answer_checker', 'equivalence_type': 'elective_a1_u05_verified', 'display_order': 12, 'source_order': 12, 'sampling_weight': 1.0}, {'textbook_example_id': 2102350, 'component_id': 'src_2102350', 'generator_key': 'src_2102350', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u05_integral_interval_add', 'checker_key': 'elective_a1_u05_verified_answer_checker', 'equivalence_type': 'elective_a1_u05_verified', 'display_order': 13, 'source_order': 13, 'sampling_weight': 1.0}, {'textbook_example_id': 2102354, 'component_id': 'src_2102354', 'generator_key': 'src_2102354', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u05_integral_interval_subtract', 'checker_key': 'elective_a1_u05_verified_answer_checker', 'equivalence_type': 'elective_a1_u05_verified', 'display_order': 14, 'source_order': 14, 'sampling_weight': 1.0}, {'textbook_example_id': 2102351, 'component_id': 'src_2102351', 'generator_key': 'src_2102351', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u05_integral_variable_upper_quadratic', 'checker_key': 'elective_a1_u05_verified_answer_checker', 'equivalence_type': 'elective_a1_u05_verified', 'display_order': 15, 'source_order': 15, 'sampling_weight': 1.0}, {'textbook_example_id': 2102355, 'component_id': 'src_2102355', 'generator_key': 'src_2102355', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u05_integral_variable_upper_linear', 'checker_key': 'elective_a1_u05_verified_answer_checker', 'equivalence_type': 'elective_a1_u05_verified', 'display_order': 16, 'source_order': 16, 'sampling_weight': 1.0}, {'textbook_example_id': 2102356, 'component_id': 'src_2102356', 'generator_key': 'src_2102356', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u05_basic2', 'checker_key': 'elective_a1_u05_verified_answer_checker', 'equivalence_type': 'elective_a1_u05_verified', 'display_order': 38, 'source_order': 38, 'sampling_weight': 1.0}, {'textbook_example_id': 2102357, 'component_id': 'src_2102357', 'generator_key': 'src_2102357', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u05_basic3', 'checker_key': 'elective_a1_u05_verified_answer_checker', 'equivalence_type': 'elective_a1_u05_verified', 'display_order': 39, 'source_order': 39, 'sampling_weight': 1.0}, {'textbook_example_id': 2102358, 'component_id': 'src_2102358', 'generator_key': 'src_2102358', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u05_basic4', 'checker_key': 'elective_a1_u05_verified_answer_checker', 'equivalence_type': 'elective_a1_u05_verified', 'display_order': 40, 'source_order': 40, 'sampling_weight': 1.0}, {'textbook_example_id': 2102380, 'component_id': 'src_2102380', 'generator_key': 'src_2102380', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u05_basic5', 'checker_key': 'elective_a1_u05_verified_answer_checker', 'equivalence_type': 'elective_a1_u05_verified', 'display_order': 41, 'source_order': 41, 'sampling_weight': 1.0}, {'textbook_example_id': 2102359, 'component_id': 'src_2102359', 'generator_key': 'src_2102359', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u05_basic12', 'checker_key': 'elective_a1_u05_verified_answer_checker', 'equivalence_type': 'elective_a1_u05_verified', 'display_order': 48, 'source_order': 48, 'sampling_weight': 1.0}, {'textbook_example_id': 2102362, 'component_id': 'src_2102362', 'generator_key': 'src_2102362', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u05_adv16', 'checker_key': 'elective_a1_u05_verified_answer_checker', 'equivalence_type': 'elective_a1_u05_verified', 'display_order': 52, 'source_order': 52, 'sampling_weight': 1.0}, {'textbook_example_id': 2102389, 'component_id': 'src_2102389', 'generator_key': 'src_2102389', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u05_adv17', 'checker_key': 'elective_a1_u05_verified_answer_checker', 'equivalence_type': 'elective_a1_u05_verified', 'display_order': 53, 'source_order': 53, 'sampling_weight': 1.0}]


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
