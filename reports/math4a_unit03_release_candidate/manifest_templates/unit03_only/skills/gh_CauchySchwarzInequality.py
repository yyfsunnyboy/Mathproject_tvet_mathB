from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_CauchySchwarzInequality'
GENERATOR_KEYS = ['src_2101818', 'src_2101821', 'src_2101819', 'src_2101822', 'src_2101820', 'src_2101823', 'src_2101824', 'src_2101825', 'src_2101826', 'src_2101827']
GENERATOR_SPECS = [{'textbook_example_id': 2101818, 'component_id': 'src_2101818', 'generator_key': 'src_2101818', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_cauchy_linear_constraint_minimum', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 13, 'source_order': 13, 'sampling_weight': 1.0}, {'textbook_example_id': 2101821, 'component_id': 'src_2101821', 'generator_key': 'src_2101821', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_cauchy_unweighted_linear_constraint_minimum', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 14, 'source_order': 14, 'sampling_weight': 1.0}, {'textbook_example_id': 2101819, 'component_id': 'src_2101819', 'generator_key': 'src_2101819', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_cauchy_quadratic_constraint_maximum_minimum', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 15, 'source_order': 15, 'sampling_weight': 1.0}, {'textbook_example_id': 2101822, 'component_id': 'src_2101822', 'generator_key': 'src_2101822', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_cauchy_weighted_quadratic_constraint_extrema', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 16, 'source_order': 16, 'sampling_weight': 1.0}, {'textbook_example_id': 2101820, 'component_id': 'src_2101820', 'generator_key': 'src_2101820', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_cauchy_triangle_paint_cost', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 17, 'source_order': 17, 'sampling_weight': 1.0}, {'textbook_example_id': 2101823, 'component_id': 'src_2101823', 'generator_key': 'src_2101823', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_cauchy_rope_square_area', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 18, 'source_order': 18, 'sampling_weight': 1.0}, {'textbook_example_id': 2101824, 'component_id': 'src_2101824', 'generator_key': 'src_2101824', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_assessment_cauchy_strict_inequality_statement', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 30, 'source_order': 30, 'sampling_weight': 1.0}, {'textbook_example_id': 2101825, 'component_id': 'src_2101825', 'generator_key': 'src_2101825', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_assessment_cauchy_weighted_minimum', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 36, 'source_order': 36, 'sampling_weight': 1.0}, {'textbook_example_id': 2101826, 'component_id': 'src_2101826', 'generator_key': 'src_2101826', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_assessment_cauchy_shifted_maximum', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 37, 'source_order': 37, 'sampling_weight': 1.0}, {'textbook_example_id': 2101827, 'component_id': 'src_2101827', 'generator_key': 'src_2101827', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_assessment_triangle_distance_sum_and_minimum', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 45, 'source_order': 45, 'sampling_weight': 1.0}]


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
