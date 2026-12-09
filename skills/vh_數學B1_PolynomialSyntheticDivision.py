from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'vh_數學B1_PolynomialSyntheticDivision'
GENERATOR_KEYS = ['src_4616', 'src_4626', 'src_4637']
GENERATOR_SPECS = [{'textbook_example_id': 4616, 'component_id': 'src_4616', 'generator_key': 'src_4616', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'polynomial_synthetic_division', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'polynomial_synthetic_division', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 4616, 'source_order': 4616, 'sampling_weight': 10.0, 'generator_readiness': 'verified'}, {'textbook_example_id': 4626, 'component_id': 'src_4626', 'generator_key': 'src_4626', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'polynomial_synthetic_division', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'polynomial_synthetic_division', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 4626, 'source_order': 4626, 'sampling_weight': 10.0, 'generator_readiness': 'verified'}, {'textbook_example_id': 4637, 'component_id': 'src_4637', 'generator_key': 'src_4637', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'polynomial_synthetic_division', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'polynomial_synthetic_division', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 4637, 'source_order': 4637, 'sampling_weight': 20.0, 'generator_readiness': 'verified'}]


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
