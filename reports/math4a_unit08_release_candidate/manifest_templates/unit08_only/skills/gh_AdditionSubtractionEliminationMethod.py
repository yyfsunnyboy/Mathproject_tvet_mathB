from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_AdditionSubtractionEliminationMethod'
GENERATOR_KEYS = ['src_2102000', 'src_2102005', 'src_2102001', 'src_2102006', 'src_2102002', 'src_2102007', 'src_2102003', 'src_2102008', 'src_2102004', 'src_2102009', 'src_2102010', 'src_2102011', 'src_2102012', 'src_2102013', 'src_2102014']
GENERATOR_SPECS = [{'textbook_example_id': 2102000, 'component_id': 'src_2102000', 'generator_key': 'src_2102000', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_elimination_unique_solution', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 1, 'source_order': 1, 'sampling_weight': 1.0}, {'textbook_example_id': 2102005, 'component_id': 'src_2102005', 'generator_key': 'src_2102005', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_elimination_unique_solution', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 2, 'source_order': 2, 'sampling_weight': 1.0}, {'textbook_example_id': 2102001, 'component_id': 'src_2102001', 'generator_key': 'src_2102001', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_elimination_no_solution', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 3, 'source_order': 3, 'sampling_weight': 1.0}, {'textbook_example_id': 2102006, 'component_id': 'src_2102006', 'generator_key': 'src_2102006', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_elimination_no_solution', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 4, 'source_order': 4, 'sampling_weight': 1.0}, {'textbook_example_id': 2102002, 'component_id': 'src_2102002', 'generator_key': 'src_2102002', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_elimination_infinite_solution_family', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 5, 'source_order': 5, 'sampling_weight': 1.0}, {'textbook_example_id': 2102007, 'component_id': 'src_2102007', 'generator_key': 'src_2102007', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_elimination_infinite_solution_family', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 6, 'source_order': 6, 'sampling_weight': 1.0}, {'textbook_example_id': 2102003, 'component_id': 'src_2102003', 'generator_key': 'src_2102003', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_quadratic_curve_through_three_points', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 7, 'source_order': 7, 'sampling_weight': 1.0}, {'textbook_example_id': 2102008, 'component_id': 'src_2102008', 'generator_key': 'src_2102008', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_circle_through_three_points', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 8, 'source_order': 8, 'sampling_weight': 1.0}, {'textbook_example_id': 2102004, 'component_id': 'src_2102004', 'generator_key': 'src_2102004', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_ice_cream_price_model', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 9, 'source_order': 9, 'sampling_weight': 1.0}, {'textbook_example_id': 2102009, 'component_id': 'src_2102009', 'generator_key': 'src_2102009', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_fruit_price_model', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 10, 'source_order': 10, 'sampling_weight': 1.0}, {'textbook_example_id': 2102010, 'component_id': 'src_2102010', 'generator_key': 'src_2102010', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_assessment_triangular_system_unique_solution_statement', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 22, 'source_order': 22, 'sampling_weight': 1.0}, {'textbook_example_id': 2102011, 'component_id': 'src_2102011', 'generator_key': 'src_2102011', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_assessment_two_equation_system_no_solution_statement', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 23, 'source_order': 23, 'sampling_weight': 1.0}, {'textbook_example_id': 2102012, 'component_id': 'src_2102012', 'generator_key': 'src_2102012', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_assessment_elimination_unique_none_and_infinite', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 25, 'source_order': 25, 'sampling_weight': 1.0}, {'textbook_example_id': 2102013, 'component_id': 'src_2102013', 'generator_key': 'src_2102013', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_assessment_cubic_curve_through_three_points', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 26, 'source_order': 26, 'sampling_weight': 1.0}, {'textbook_example_id': 2102014, 'component_id': 'src_2102014', 'generator_key': 'src_2102014', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u08_assessment_production_line_days', 'checker_key': 'math4a_u08_verified_answer_checker', 'equivalence_type': 'math4a_u08_verified', 'display_order': 31, 'source_order': 31, 'sampling_weight': 1.0}]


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
