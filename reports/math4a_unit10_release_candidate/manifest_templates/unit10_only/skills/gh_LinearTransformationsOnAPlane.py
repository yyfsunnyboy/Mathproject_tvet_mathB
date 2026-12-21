from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_LinearTransformationsOnAPlane'
GENERATOR_KEYS = ['src_2102085', 'src_2102088', 'src_2102086', 'src_2102089', 'src_2102087', 'src_2102090', 'src_2102091', 'src_2102092']
GENERATOR_SPECS = [{'textbook_example_id': 2102085, 'component_id': 'src_2102085', 'generator_key': 'src_2102085', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_point_forward_and_inverse', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 1, 'source_order': 1, 'sampling_weight': 1.0}, {'textbook_example_id': 2102088, 'component_id': 'src_2102088', 'generator_key': 'src_2102088', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_point_forward_and_inverse', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 2, 'source_order': 2, 'sampling_weight': 1.0}, {'textbook_example_id': 2102086, 'component_id': 'src_2102086', 'generator_key': 'src_2102086', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_matrix_from_two_independent_mappings', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 3, 'source_order': 3, 'sampling_weight': 1.0}, {'textbook_example_id': 2102089, 'component_id': 'src_2102089', 'generator_key': 'src_2102089', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_matrix_from_two_independent_mappings', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 4, 'source_order': 4, 'sampling_weight': 1.0}, {'textbook_example_id': 2102087, 'component_id': 'src_2102087', 'generator_key': 'src_2102087', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_vector_forward_image', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 5, 'source_order': 5, 'sampling_weight': 1.0}, {'textbook_example_id': 2102090, 'component_id': 'src_2102090', 'generator_key': 'src_2102090', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_vector_inverse_preimage', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 6, 'source_order': 6, 'sampling_weight': 1.0}, {'textbook_example_id': 2102091, 'component_id': 'src_2102091', 'generator_key': 'src_2102091', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_assessment_point_forward_and_inverse', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 27, 'source_order': 27, 'sampling_weight': 1.0}, {'textbook_example_id': 2102092, 'component_id': 'src_2102092', 'generator_key': 'src_2102092', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u10_assessment_matrix_from_two_independent_mappings', 'checker_key': 'math4a_u10_verified_answer_checker', 'equivalence_type': 'math4a_u10_verified', 'display_order': 28, 'source_order': 28, 'sampling_weight': 1.0}]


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
