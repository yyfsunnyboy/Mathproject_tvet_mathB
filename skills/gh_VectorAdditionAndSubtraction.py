from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_VectorAdditionAndSubtraction'
GENERATOR_KEYS = ['src_2101603', 'src_2101606', 'src_2101604', 'src_2101607', 'src_2101600']
GENERATOR_SPECS = [{'textbook_example_id': 2101603, 'component_id': 'src_2101603', 'generator_key': 'src_2101603', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101603', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 7, 'source_order': 7, 'sampling_weight': 1.0}, {'textbook_example_id': 2101606, 'component_id': 'src_2101606', 'generator_key': 'src_2101606', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101606', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 8, 'source_order': 8, 'sampling_weight': 1.0}, {'textbook_example_id': 2101604, 'component_id': 'src_2101604', 'generator_key': 'src_2101604', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101604', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 9, 'source_order': 9, 'sampling_weight': 1.0}, {'textbook_example_id': 2101607, 'component_id': 'src_2101607', 'generator_key': 'src_2101607', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101607', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 10, 'source_order': 10, 'sampling_weight': 1.0}, {'textbook_example_id': 2101600, 'component_id': 'src_2101600', 'generator_key': 'src_2101600', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u08_src_2101600', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 36, 'source_order': 36, 'sampling_weight': 1.0}]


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
