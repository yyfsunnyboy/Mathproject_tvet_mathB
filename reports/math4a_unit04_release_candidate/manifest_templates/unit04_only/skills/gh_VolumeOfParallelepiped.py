from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_VolumeOfParallelepiped'
GENERATOR_KEYS = ['src_2101843', 'src_2101844', 'src_2101845', 'src_2101846', 'src_2101847', 'src_2101848', 'src_2101849', 'src_2101850', 'src_2101851', 'src_2101852', 'src_2101853']
GENERATOR_SPECS = [{'textbook_example_id': 2101843, 'component_id': 'src_2101843', 'generator_key': 'src_2101843', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u04_parallelepiped_volume_from_three_vectors', 'checker_key': 'math4a_u04_verified_answer_checker', 'equivalence_type': 'math4a_u04_verified', 'display_order': 1, 'source_order': 1, 'sampling_weight': 1.0}, {'textbook_example_id': 2101844, 'component_id': 'src_2101844', 'generator_key': 'src_2101844', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u04_parallelepiped_volume_inverse_parameter_two_roots', 'checker_key': 'math4a_u04_verified_answer_checker', 'equivalence_type': 'math4a_u04_verified', 'display_order': 2, 'source_order': 2, 'sampling_weight': 1.0}, {'textbook_example_id': 2101845, 'component_id': 'src_2101845', 'generator_key': 'src_2101845', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u04_assessment_triple_product_volume_statement', 'checker_key': 'math4a_u04_verified_answer_checker', 'equivalence_type': 'math4a_u04_verified', 'display_order': 19, 'source_order': 19, 'sampling_weight': 1.0}, {'textbook_example_id': 2101846, 'component_id': 'src_2101846', 'generator_key': 'src_2101846', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u04_assessment_determinant_absolute_volume_statement', 'checker_key': 'math4a_u04_verified_answer_checker', 'equivalence_type': 'math4a_u04_verified', 'display_order': 23, 'source_order': 23, 'sampling_weight': 1.0}, {'textbook_example_id': 2101847, 'component_id': 'src_2101847', 'generator_key': 'src_2101847', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u04_assessment_cross_product_signed_triple_product_and_volume', 'checker_key': 'math4a_u04_verified_answer_checker', 'equivalence_type': 'math4a_u04_verified', 'display_order': 24, 'source_order': 24, 'sampling_weight': 1.0}, {'textbook_example_id': 2101848, 'component_id': 'src_2101848', 'generator_key': 'src_2101848', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u04_assessment_vandermonde_volume', 'checker_key': 'math4a_u04_verified_answer_checker', 'equivalence_type': 'math4a_u04_verified', 'display_order': 28, 'source_order': 28, 'sampling_weight': 1.0}, {'textbook_example_id': 2101849, 'component_id': 'src_2101849', 'generator_key': 'src_2101849', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u04_assessment_volume_preservation_multiple_choice', 'checker_key': 'math4a_u04_verified_answer_checker', 'equivalence_type': 'math4a_u04_verified', 'display_order': 29, 'source_order': 29, 'sampling_weight': 1.0}, {'textbook_example_id': 2101850, 'component_id': 'src_2101850', 'generator_key': 'src_2101850', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u04_assessment_volume_two_roots_and_coplanar_parameter', 'checker_key': 'math4a_u04_verified_answer_checker', 'equivalence_type': 'math4a_u04_verified', 'display_order': 30, 'source_order': 30, 'sampling_weight': 1.0}, {'textbook_example_id': 2101851, 'component_id': 'src_2101851', 'generator_key': 'src_2101851', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u04_assessment_volume_from_reverse_cross_product', 'checker_key': 'math4a_u04_verified_answer_checker', 'equivalence_type': 'math4a_u04_verified', 'display_order': 31, 'source_order': 31, 'sampling_weight': 1.0}, {'textbook_example_id': 2101852, 'component_id': 'src_2101852', 'generator_key': 'src_2101852', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u04_assessment_cube_figure_signed_triple_product', 'checker_key': 'math4a_u04_verified_answer_checker', 'equivalence_type': 'math4a_u04_verified', 'display_order': 34, 'source_order': 34, 'sampling_weight': 1.0}, {'textbook_example_id': 2101853, 'component_id': 'src_2101853', 'generator_key': 'src_2101853', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u04_assessment_determinant_maximum_with_length_constraint', 'checker_key': 'math4a_u04_verified_answer_checker', 'equivalence_type': 'math4a_u04_verified', 'display_order': 35, 'source_order': 35, 'sampling_weight': 1.0}]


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
