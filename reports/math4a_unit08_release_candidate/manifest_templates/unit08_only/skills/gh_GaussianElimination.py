from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_GaussianElimination'
GENERATOR_KEYS = ['src_2102020', 'src_2102015', 'src_2102021', 'src_2102016', 'src_2102022', 'src_2102017', 'src_2102023', 'src_2102018', 'src_2102024', 'src_2102019', 'src_2102025', 'src_2102026', 'src_2102027', 'src_2102028', 'src_2102029', 'src_2102030']
GENERATOR_SPECS = [{'textbook_example_id': 2102020, 'component_id': 'src_2102020', 'generator_key': 'src_2102020', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_equations_and_augmented_matrix_conversion', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 11, 'source_order': 11, 'sampling_weight': 1.0}, {'textbook_example_id': 2102015, 'component_id': 'src_2102015', 'generator_key': 'src_2102015', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_gaussian_unique_solution', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 12, 'source_order': 12, 'sampling_weight': 1.0}, {'textbook_example_id': 2102021, 'component_id': 'src_2102021', 'generator_key': 'src_2102021', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_gaussian_unique_solution', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 13, 'source_order': 13, 'sampling_weight': 1.0}, {'textbook_example_id': 2102016, 'component_id': 'src_2102016', 'generator_key': 'src_2102016', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_gaussian_no_solution', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 14, 'source_order': 14, 'sampling_weight': 1.0}, {'textbook_example_id': 2102022, 'component_id': 'src_2102022', 'generator_key': 'src_2102022', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_gaussian_no_solution', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 15, 'source_order': 15, 'sampling_weight': 1.0}, {'textbook_example_id': 2102017, 'component_id': 'src_2102017', 'generator_key': 'src_2102017', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_gaussian_infinite_solution_family', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 16, 'source_order': 16, 'sampling_weight': 1.0}, {'textbook_example_id': 2102023, 'component_id': 'src_2102023', 'generator_key': 'src_2102023', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_gaussian_infinite_solution_family', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 17, 'source_order': 17, 'sampling_weight': 1.0}, {'textbook_example_id': 2102018, 'component_id': 'src_2102018', 'generator_key': 'src_2102018', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_parameter_discussion_of_solution_cases', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 18, 'source_order': 18, 'sampling_weight': 1.0}, {'textbook_example_id': 2102024, 'component_id': 'src_2102024', 'generator_key': 'src_2102024', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_parameter_for_infinitely_many_solutions', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 19, 'source_order': 19, 'sampling_weight': 1.0}, {'textbook_example_id': 2102019, 'component_id': 'src_2102019', 'generator_key': 'src_2102019', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_vector_linear_combination_expression', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 20, 'source_order': 20, 'sampling_weight': 1.0}, {'textbook_example_id': 2102025, 'component_id': 'src_2102025', 'generator_key': 'src_2102025', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_vector_linear_combination_coefficients', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 21, 'source_order': 21, 'sampling_weight': 1.0}, {'textbook_example_id': 2102026, 'component_id': 'src_2102026', 'generator_key': 'src_2102026', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_assessment_row_swap_same_solution_statement', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 24, 'source_order': 24, 'sampling_weight': 1.0}, {'textbook_example_id': 2102027, 'component_id': 'src_2102027', 'generator_key': 'src_2102027', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_assessment_gaussian_unique_and_no_solution', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 27, 'source_order': 27, 'sampling_weight': 1.0}, {'textbook_example_id': 2102028, 'component_id': 'src_2102028', 'generator_key': 'src_2102028', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_assessment_parameter_for_no_solution', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 28, 'source_order': 28, 'sampling_weight': 1.0}, {'textbook_example_id': 2102029, 'component_id': 'src_2102029', 'generator_key': 'src_2102029', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_assessment_row_echelon_entries', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 29, 'source_order': 29, 'sampling_weight': 1.0}, {'textbook_example_id': 2102030, 'component_id': 'src_2102030', 'generator_key': 'src_2102030', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_assessment_two_parameters_for_infinite_solutions', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 30, 'source_order': 30, 'sampling_weight': 1.0}]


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
