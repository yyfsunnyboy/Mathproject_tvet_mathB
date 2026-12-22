from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_ComplexNumbers'
GENERATOR_KEYS = ['src_2102494', 'src_2102489', 'src_2102495', 'src_2102490', 'src_2102496', 'src_2102491', 'src_2102497', 'src_2102492', 'src_2102498', 'src_2102493', 'src_2102499', 'src_2102500', 'src_2102501', 'src_2102502', 'src_2102503', 'src_2102504', 'src_2102505']
GENERATOR_SPECS = [{'textbook_example_id': 2102494, 'component_id': 'src_2102494', 'generator_key': 'src_2102494', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_imaginary_square_root', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 1, 'source_order': 1, 'sampling_weight': 1.0}, {'textbook_example_id': 2102489, 'component_id': 'src_2102489', 'generator_key': 'src_2102489', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_complex_real_imaginary', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 2, 'source_order': 2, 'sampling_weight': 1.0}, {'textbook_example_id': 2102495, 'component_id': 'src_2102495', 'generator_key': 'src_2102495', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_complex_real_imaginary', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 3, 'source_order': 3, 'sampling_weight': 1.0}, {'textbook_example_id': 2102490, 'component_id': 'src_2102490', 'generator_key': 'src_2102490', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_complex_equality', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 4, 'source_order': 4, 'sampling_weight': 1.0}, {'textbook_example_id': 2102496, 'component_id': 'src_2102496', 'generator_key': 'src_2102496', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_complex_equality', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 5, 'source_order': 5, 'sampling_weight': 1.0}, {'textbook_example_id': 2102491, 'component_id': 'src_2102491', 'generator_key': 'src_2102491', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_complex_arithmetic', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 6, 'source_order': 6, 'sampling_weight': 1.0}, {'textbook_example_id': 2102497, 'component_id': 'src_2102497', 'generator_key': 'src_2102497', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_complex_arithmetic', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 7, 'source_order': 7, 'sampling_weight': 1.0}, {'textbook_example_id': 2102492, 'component_id': 'src_2102492', 'generator_key': 'src_2102492', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_imaginary_power_sequence', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 8, 'source_order': 8, 'sampling_weight': 1.0}, {'textbook_example_id': 2102498, 'component_id': 'src_2102498', 'generator_key': 'src_2102498', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_imaginary_power_sum', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 9, 'source_order': 9, 'sampling_weight': 1.0}, {'textbook_example_id': 2102493, 'component_id': 'src_2102493', 'generator_key': 'src_2102493', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_complex_division', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 10, 'source_order': 10, 'sampling_weight': 1.0}, {'textbook_example_id': 2102499, 'component_id': 'src_2102499', 'generator_key': 'src_2102499', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_complex_division', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 11, 'source_order': 11, 'sampling_weight': 1.0}, {'textbook_example_id': 2102500, 'component_id': 'src_2102500', 'generator_key': 'src_2102500', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_tf1', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 35, 'source_order': 35, 'sampling_weight': 1.0}, {'textbook_example_id': 2102501, 'component_id': 'src_2102501', 'generator_key': 'src_2102501', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_tf2', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 36, 'source_order': 36, 'sampling_weight': 1.0}, {'textbook_example_id': 2102502, 'component_id': 'src_2102502', 'generator_key': 'src_2102502', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_basic1', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 40, 'source_order': 40, 'sampling_weight': 1.0}, {'textbook_example_id': 2102503, 'component_id': 'src_2102503', 'generator_key': 'src_2102503', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_basic2', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 41, 'source_order': 41, 'sampling_weight': 1.0}, {'textbook_example_id': 2102504, 'component_id': 'src_2102504', 'generator_key': 'src_2102504', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_adv12', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 51, 'source_order': 51, 'sampling_weight': 1.0}, {'textbook_example_id': 2102505, 'component_id': 'src_2102505', 'generator_key': 'src_2102505', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_adv13', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 52, 'source_order': 52, 'sampling_weight': 1.0}]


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
