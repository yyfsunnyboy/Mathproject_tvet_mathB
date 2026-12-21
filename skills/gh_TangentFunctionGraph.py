from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_TangentFunctionGraph'
GENERATOR_KEYS = ['src_2101402', 'src_2101418', 'src_2101419']
GENERATOR_SPECS = [{'textbook_example_id': 2101402, 'component_id': 'src_2101402', 'generator_key': 'src_2101402', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_tan_cos_intersection_count', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101402, 'source_order': 2101402, 'sampling_weight': 1.0}, {'textbook_example_id': 2101418, 'component_id': 'src_2101418', 'generator_key': 'src_2101418', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u02_worksheet_05_task', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'choice_label', 'display_order': 2101418, 'source_order': 2101418, 'sampling_weight': 1.0}, {'textbook_example_id': 2101419, 'component_id': 'src_2101419', 'generator_key': 'src_2101419', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u02_worksheet_16_task', 'checker_key': 'math3a_u02_verified_answer_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101419, 'source_order': 2101419, 'sampling_weight': 1.0}]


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
