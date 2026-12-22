from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_IntermediateValueTheoremForRoots'
GENERATOR_KEYS = ['src_2102532', 'src_2102535', 'src_2102533', 'src_2102536', 'src_2102534', 'src_2102537', 'src_2102538', 'src_2102539', 'src_2102540']
GENERATOR_SPECS = [{'textbook_example_id': 2102532, 'component_id': 'src_2102532', 'generator_key': 'src_2102532', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_ivt_integer_brackets', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 27, 'source_order': 27, 'sampling_weight': 1.0}, {'textbook_example_id': 2102535, 'component_id': 'src_2102535', 'generator_key': 'src_2102535', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_ivt_integer_brackets', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 28, 'source_order': 28, 'sampling_weight': 1.0}, {'textbook_example_id': 2102533, 'component_id': 'src_2102533', 'generator_key': 'src_2102533', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_ivt_three_integer_roots', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 29, 'source_order': 29, 'sampling_weight': 1.0}, {'textbook_example_id': 2102536, 'component_id': 'src_2102536', 'generator_key': 'src_2102536', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_ivt_known_root_integer_roots', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 30, 'source_order': 30, 'sampling_weight': 1.0}, {'textbook_example_id': 2102534, 'component_id': 'src_2102534', 'generator_key': 'src_2102534', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_cubic_three_distinct_real_roots', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 31, 'source_order': 31, 'sampling_weight': 1.0}, {'textbook_example_id': 2102537, 'component_id': 'src_2102537', 'generator_key': 'src_2102537', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_cubic_distinct_root_count', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 32, 'source_order': 32, 'sampling_weight': 1.0}, {'textbook_example_id': 2102538, 'component_id': 'src_2102538', 'generator_key': 'src_2102538', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_tf5', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 39, 'source_order': 39, 'sampling_weight': 1.0}, {'textbook_example_id': 2102539, 'component_id': 'src_2102539', 'generator_key': 'src_2102539', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_basic9', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 48, 'source_order': 48, 'sampling_weight': 1.0}, {'textbook_example_id': 2102540, 'component_id': 'src_2102540', 'generator_key': 'src_2102540', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u03_basic10', 'checker_key': 'elective_a2_u03_verified_answer_checker', 'equivalence_type': 'elective_a2_u03_verified', 'display_order': 49, 'source_order': 49, 'sampling_weight': 1.0}]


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
