from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_FunctionIncreaseAndDecrease'
GENERATOR_KEYS = ['src_2102283', 'src_2102285', 'src_2102284', 'src_2102286', 'src_2102288', 'src_2102289']
GENERATOR_SPECS = [{'textbook_example_id': 2102283, 'component_id': 'src_2102283', 'generator_key': 'src_2102283', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u04_cubic_monotonic_intervals', 'checker_key': 'elective_a1_u04_verified_answer_checker', 'equivalence_type': 'elective_a1_u04_verified', 'display_order': 1, 'source_order': 1, 'sampling_weight': 1.0}, {'textbook_example_id': 2102285, 'component_id': 'src_2102285', 'generator_key': 'src_2102285', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u04_cubic_monotonic_intervals', 'checker_key': 'elective_a1_u04_verified_answer_checker', 'equivalence_type': 'elective_a1_u04_verified', 'display_order': 2, 'source_order': 2, 'sampling_weight': 1.0}, {'textbook_example_id': 2102284, 'component_id': 'src_2102284', 'generator_key': 'src_2102284', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u04_quartic_repeated_root_monotonic_intervals', 'checker_key': 'elective_a1_u04_verified_answer_checker', 'equivalence_type': 'elective_a1_u04_verified', 'display_order': 3, 'source_order': 3, 'sampling_weight': 1.0}, {'textbook_example_id': 2102286, 'component_id': 'src_2102286', 'generator_key': 'src_2102286', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u04_quartic_repeated_root_monotonic_intervals', 'checker_key': 'elective_a1_u04_verified_answer_checker', 'equivalence_type': 'elective_a1_u04_verified', 'display_order': 4, 'source_order': 4, 'sampling_weight': 1.0}, {'textbook_example_id': 2102288, 'component_id': 'src_2102288', 'generator_key': 'src_2102288', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u04_basic1', 'checker_key': 'elective_a1_u04_verified_answer_checker', 'equivalence_type': 'elective_a1_u04_verified', 'display_order': 39, 'source_order': 39, 'sampling_weight': 1.0}, {'textbook_example_id': 2102289, 'component_id': 'src_2102289', 'generator_key': 'src_2102289', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u04_basic2', 'checker_key': 'elective_a1_u04_verified_answer_checker', 'equivalence_type': 'elective_a1_u04_verified', 'display_order': 40, 'source_order': 40, 'sampling_weight': 1.0}]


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
