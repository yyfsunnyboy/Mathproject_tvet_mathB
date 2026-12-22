from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_RootsOfNthDegreeEquations'
GENERATOR_KEYS = ['src_2102516', 'src_2102520', 'src_2102521', 'src_2102517', 'src_2102522', 'src_2102518', 'src_2102523', 'src_2102519', 'src_2102524', 'src_2102525', 'src_2102526', 'src_2102527', 'src_2102528', 'src_2102529', 'src_2102530', 'src_2102531']
GENERATOR_SPECS = [{'textbook_example_id': 2102516, 'component_id': 'src_2102516', 'generator_key': 'src_2102516', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_cubic_given_real_root', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 18, 'source_order': 18, 'sampling_weight': 1.0}, {'textbook_example_id': 2102520, 'component_id': 'src_2102520', 'generator_key': 'src_2102520', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_cubic_given_real_root', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 19, 'source_order': 19, 'sampling_weight': 1.0}, {'textbook_example_id': 2102521, 'component_id': 'src_2102521', 'generator_key': 'src_2102521', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_factored_multiple_roots', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 20, 'source_order': 20, 'sampling_weight': 1.0}, {'textbook_example_id': 2102517, 'component_id': 'src_2102517', 'generator_key': 'src_2102517', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_quartic_given_complex_root_parameters', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 21, 'source_order': 21, 'sampling_weight': 1.0}, {'textbook_example_id': 2102522, 'component_id': 'src_2102522', 'generator_key': 'src_2102522', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_quartic_given_complex_root', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 22, 'source_order': 22, 'sampling_weight': 1.0}, {'textbook_example_id': 2102518, 'component_id': 'src_2102518', 'generator_key': 'src_2102518', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_cubic_conjugate_parameters', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 23, 'source_order': 23, 'sampling_weight': 1.0}, {'textbook_example_id': 2102523, 'component_id': 'src_2102523', 'generator_key': 'src_2102523', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_cubic_conjugate_roots', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 24, 'source_order': 24, 'sampling_weight': 1.0}, {'textbook_example_id': 2102519, 'component_id': 'src_2102519', 'generator_key': 'src_2102519', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_polynomial_root_properties_cubic', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 25, 'source_order': 25, 'sampling_weight': 1.0}, {'textbook_example_id': 2102524, 'component_id': 'src_2102524', 'generator_key': 'src_2102524', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_polynomial_root_properties_quintic', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 26, 'source_order': 26, 'sampling_weight': 1.0}, {'textbook_example_id': 2102525, 'component_id': 'src_2102525', 'generator_key': 'src_2102525', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_tf4', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 38, 'source_order': 38, 'sampling_weight': 1.0}, {'textbook_example_id': 2102526, 'component_id': 'src_2102526', 'generator_key': 'src_2102526', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_basic6', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 45, 'source_order': 45, 'sampling_weight': 1.0}, {'textbook_example_id': 2102527, 'component_id': 'src_2102527', 'generator_key': 'src_2102527', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_basic7', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 46, 'source_order': 46, 'sampling_weight': 1.0}, {'textbook_example_id': 2102528, 'component_id': 'src_2102528', 'generator_key': 'src_2102528', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_basic8', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 47, 'source_order': 47, 'sampling_weight': 1.0}, {'textbook_example_id': 2102529, 'component_id': 'src_2102529', 'generator_key': 'src_2102529', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_basic11', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 50, 'source_order': 50, 'sampling_weight': 1.0}, {'textbook_example_id': 2102530, 'component_id': 'src_2102530', 'generator_key': 'src_2102530', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_adv14', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 53, 'source_order': 53, 'sampling_weight': 1.0}, {'textbook_example_id': 2102531, 'component_id': 'src_2102531', 'generator_key': 'src_2102531', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_adv15', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 54, 'source_order': 54, 'sampling_weight': 1.0}]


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
