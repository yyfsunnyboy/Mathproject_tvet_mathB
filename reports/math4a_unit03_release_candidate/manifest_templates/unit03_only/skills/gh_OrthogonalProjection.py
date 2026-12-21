from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_OrthogonalProjection'
GENERATOR_KEYS = ['src_2101812', 'src_2101814', 'src_2101813', 'src_2101815', 'src_2101816', 'src_2101817']
GENERATOR_SPECS = [{'textbook_example_id': 2101812, 'component_id': 'src_2101812', 'generator_key': 'src_2101812', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_projection_vector_and_length', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 9, 'source_order': 9, 'sampling_weight': 1.0}, {'textbook_example_id': 2101814, 'component_id': 'src_2101814', 'generator_key': 'src_2101814', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_projection_vector_length_and_foot', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 10, 'source_order': 10, 'sampling_weight': 1.0}, {'textbook_example_id': 2101813, 'component_id': 'src_2101813', 'generator_key': 'src_2101813', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_parallel_perpendicular_decomposition', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 11, 'source_order': 11, 'sampling_weight': 1.0}, {'textbook_example_id': 2101815, 'component_id': 'src_2101815', 'generator_key': 'src_2101815', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_parallel_perpendicular_component_vectors', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 12, 'source_order': 12, 'sampling_weight': 1.0}, {'textbook_example_id': 2101816, 'component_id': 'src_2101816', 'generator_key': 'src_2101816', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_assessment_projection_scaling_statement', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 28, 'source_order': 28, 'sampling_weight': 1.0}, {'textbook_example_id': 2101817, 'component_id': 'src_2101817', 'generator_key': 'src_2101817', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u03_assessment_point_vector_projection_and_length', 'checker_key': 'math4a_u03_verified_answer_checker', 'equivalence_type': 'math4a_u03_verified', 'display_order': 35, 'source_order': 35, 'sampling_weight': 1.0}]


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
