from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_HigherOrderDerivatives'
GENERATOR_KEYS = ['src_2102259', 'src_2102261', 'src_2102260', 'src_2102262', 'src_2102252', 'src_2102263']
GENERATOR_SPECS = [{'textbook_example_id': 2102259, 'component_id': 'src_2102259', 'generator_key': 'src_2102259', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u03_ex13', 'checker_key': 'elective_a1_u03_verified_answer_checker', 'equivalence_type': 'elective_a1_u03_verified', 'display_order': 25, 'source_order': 25, 'sampling_weight': 1.0}, {'textbook_example_id': 2102261, 'component_id': 'src_2102261', 'generator_key': 'src_2102261', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u03_pr13', 'checker_key': 'elective_a1_u03_verified_answer_checker', 'equivalence_type': 'elective_a1_u03_verified', 'display_order': 26, 'source_order': 26, 'sampling_weight': 1.0}, {'textbook_example_id': 2102260, 'component_id': 'src_2102260', 'generator_key': 'src_2102260', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u03_ex14', 'checker_key': 'elective_a1_u03_verified_answer_checker', 'equivalence_type': 'elective_a1_u03_verified', 'display_order': 27, 'source_order': 27, 'sampling_weight': 1.0}, {'textbook_example_id': 2102262, 'component_id': 'src_2102262', 'generator_key': 'src_2102262', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u03_pr14', 'checker_key': 'elective_a1_u03_verified_answer_checker', 'equivalence_type': 'elective_a1_u03_verified', 'display_order': 28, 'source_order': 28, 'sampling_weight': 1.0}, {'textbook_example_id': 2102252, 'component_id': 'src_2102252', 'generator_key': 'src_2102252', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u03_basic1', 'checker_key': 'elective_a1_u03_verified_answer_checker', 'equivalence_type': 'elective_a1_u03_verified', 'display_order': 45, 'source_order': 45, 'sampling_weight': 1.0}, {'textbook_example_id': 2102263, 'component_id': 'src_2102263', 'generator_key': 'src_2102263', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u03_basic6', 'checker_key': 'elective_a1_u03_verified_answer_checker', 'equivalence_type': 'elective_a1_u03_verified', 'display_order': 50, 'source_order': 50, 'sampling_weight': 1.0}]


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
