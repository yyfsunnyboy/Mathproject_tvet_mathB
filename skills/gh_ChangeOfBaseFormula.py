from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_ChangeOfBaseFormula'
GENERATOR_KEYS = ['src_2101545', 'src_2101547', 'src_2101546', 'src_2101548', 'src_2101549', 'src_2101550', 'src_2101551']
GENERATOR_SPECS = [{'textbook_example_id': 2101545, 'component_id': 'src_2101545', 'generator_key': 'src_2101545', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u06_src_2101545', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 13, 'source_order': 13, 'sampling_weight': 1.0}, {'textbook_example_id': 2101547, 'component_id': 'src_2101547', 'generator_key': 'src_2101547', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u06_src_2101547', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 14, 'source_order': 14, 'sampling_weight': 1.0}, {'textbook_example_id': 2101546, 'component_id': 'src_2101546', 'generator_key': 'src_2101546', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u06_src_2101546', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 15, 'source_order': 15, 'sampling_weight': 1.0}, {'textbook_example_id': 2101548, 'component_id': 'src_2101548', 'generator_key': 'src_2101548', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u06_src_2101548', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 16, 'source_order': 16, 'sampling_weight': 1.0}, {'textbook_example_id': 2101549, 'component_id': 'src_2101549', 'generator_key': 'src_2101549', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u06_src_2101549', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 26, 'source_order': 26, 'sampling_weight': 1.0}, {'textbook_example_id': 2101550, 'component_id': 'src_2101550', 'generator_key': 'src_2101550', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u06_src_2101550', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 32, 'source_order': 32, 'sampling_weight': 1.0}, {'textbook_example_id': 2101551, 'component_id': 'src_2101551', 'generator_key': 'src_2101551', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u06_src_2101551', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 37, 'source_order': 37, 'sampling_weight': 1.0}]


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
