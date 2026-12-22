from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_RootsOfQuadraticEquations'
GENERATOR_KEYS = ['src_2102506', 'src_2102509', 'src_2102507', 'src_2102510', 'src_2102508', 'src_2102511', 'src_2102512', 'src_2102513', 'src_2102514', 'src_2102515']
GENERATOR_SPECS = [{'textbook_example_id': 2102506, 'component_id': 'src_2102506', 'generator_key': 'src_2102506', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_quadratic_complex_roots', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 12, 'source_order': 12, 'sampling_weight': 1.0}, {'textbook_example_id': 2102509, 'component_id': 'src_2102509', 'generator_key': 'src_2102509', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_quadratic_complex_roots', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 13, 'source_order': 13, 'sampling_weight': 1.0}, {'textbook_example_id': 2102507, 'component_id': 'src_2102507', 'generator_key': 'src_2102507', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_quadratic_real_discriminant', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 14, 'source_order': 14, 'sampling_weight': 1.0}, {'textbook_example_id': 2102510, 'component_id': 'src_2102510', 'generator_key': 'src_2102510', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_quadratic_nonreal_discriminant', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 15, 'source_order': 15, 'sampling_weight': 1.0}, {'textbook_example_id': 2102508, 'component_id': 'src_2102508', 'generator_key': 'src_2102508', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_vieta_reciprocal', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 16, 'source_order': 16, 'sampling_weight': 1.0}, {'textbook_example_id': 2102511, 'component_id': 'src_2102511', 'generator_key': 'src_2102511', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_vieta_ratio', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 17, 'source_order': 17, 'sampling_weight': 1.0}, {'textbook_example_id': 2102512, 'component_id': 'src_2102512', 'generator_key': 'src_2102512', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_tf3', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 37, 'source_order': 37, 'sampling_weight': 1.0}, {'textbook_example_id': 2102513, 'component_id': 'src_2102513', 'generator_key': 'src_2102513', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_basic3', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 42, 'source_order': 42, 'sampling_weight': 1.0}, {'textbook_example_id': 2102514, 'component_id': 'src_2102514', 'generator_key': 'src_2102514', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_basic4', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 43, 'source_order': 43, 'sampling_weight': 1.0}, {'textbook_example_id': 2102515, 'component_id': 'src_2102515', 'generator_key': 'src_2102515', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_basic5', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 44, 'source_order': 44, 'sampling_weight': 1.0}]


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
