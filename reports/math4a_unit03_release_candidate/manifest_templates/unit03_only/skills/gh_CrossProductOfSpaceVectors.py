from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_CrossProductOfSpaceVectors'
GENERATOR_KEYS = ['src_2101828', 'src_2101832', 'src_2101829', 'src_2101833', 'src_2101830', 'src_2101834', 'src_2101831', 'src_2101835', 'src_2101836', 'src_2101837', 'src_2101838', 'src_2101839', 'src_2101840', 'src_2101811', 'src_2101841', 'src_2101842']
GENERATOR_SPECS = [{'textbook_example_id': 2101828, 'component_id': 'src_2101828', 'generator_key': 'src_2101828', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_cross_product_and_reverse_order', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 19, 'source_order': 19, 'sampling_weight': 1.0}, {'textbook_example_id': 2101832, 'component_id': 'src_2101832', 'generator_key': 'src_2101832', 'presentation_mode': 'drawing', 'response_mode': 'drawing', 'interaction_type': 'drawing', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'drawing', 'answer_value_type': 'drawing', 'problem_type_id': 'm4a_u03_cross_product_basis_proof', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 20, 'source_order': 20, 'sampling_weight': 1.0}, {'textbook_example_id': 2101829, 'component_id': 'src_2101829', 'generator_key': 'src_2101829', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_cross_product_parallelogram_area', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 21, 'source_order': 21, 'sampling_weight': 1.0}, {'textbook_example_id': 2101833, 'component_id': 'src_2101833', 'generator_key': 'src_2101833', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_cross_product_parallelogram_area_practice', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 22, 'source_order': 22, 'sampling_weight': 1.0}, {'textbook_example_id': 2101830, 'component_id': 'src_2101830', 'generator_key': 'src_2101830', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_cross_product_triangle_area', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 23, 'source_order': 23, 'sampling_weight': 1.0}, {'textbook_example_id': 2101834, 'component_id': 'src_2101834', 'generator_key': 'src_2101834', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_cross_product_triangle_area_practice', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 24, 'source_order': 24, 'sampling_weight': 1.0}, {'textbook_example_id': 2101831, 'component_id': 'src_2101831', 'generator_key': 'src_2101831', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_common_normal_vector_with_length', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 25, 'source_order': 25, 'sampling_weight': 1.0}, {'textbook_example_id': 2101835, 'component_id': 'src_2101835', 'generator_key': 'src_2101835', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_cuboid_square_face_vertex_with_sign', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 26, 'source_order': 26, 'sampling_weight': 1.0}, {'textbook_example_id': 2101836, 'component_id': 'src_2101836', 'generator_key': 'src_2101836', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_assessment_cross_product_magnitude_statement', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 29, 'source_order': 29, 'sampling_weight': 1.0}, {'textbook_example_id': 2101837, 'component_id': 'src_2101837', 'generator_key': 'src_2101837', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_assessment_cross_product_perpendicular_statement', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 31, 'source_order': 31, 'sampling_weight': 1.0}, {'textbook_example_id': 2101838, 'component_id': 'src_2101838', 'generator_key': 'src_2101838', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_assessment_cross_products_and_area', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 38, 'source_order': 38, 'sampling_weight': 1.0}, {'textbook_example_id': 2101839, 'component_id': 'src_2101839', 'generator_key': 'src_2101839', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_assessment_triangle_area_parameter_two_roots', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 39, 'source_order': 39, 'sampling_weight': 1.0}, {'textbook_example_id': 2101840, 'component_id': 'src_2101840', 'generator_key': 'src_2101840', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_assessment_common_normal_two_directions', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 40, 'source_order': 40, 'sampling_weight': 1.0}, {'textbook_example_id': 2101811, 'component_id': 'src_2101811', 'generator_key': 'src_2101811', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_assessment_cross_product_length_from_dot_product', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 42, 'source_order': 42, 'sampling_weight': 1.0}, {'textbook_example_id': 2101841, 'component_id': 'src_2101841', 'generator_key': 'src_2101841', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_assessment_parameter_region_area', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 43, 'source_order': 43, 'sampling_weight': 1.0}, {'textbook_example_id': 2101842, 'component_id': 'src_2101842', 'generator_key': 'src_2101842', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_assessment_cube_vertex_from_cross_product', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 44, 'source_order': 44, 'sampling_weight': 1.0}]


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
