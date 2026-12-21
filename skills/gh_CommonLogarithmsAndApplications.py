from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_CommonLogarithmsAndApplications'
GENERATOR_KEYS = ['src_2101552', 'src_2101555', 'src_2101553', 'src_2101556', 'src_2101554', 'src_2101557', 'src_2101558', 'src_2101559', 'src_2101560']
GENERATOR_SPECS = [{'textbook_example_id': 2101552, 'component_id': 'src_2101552', 'generator_key': 'src_2101552', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u06_src_2101552', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 17, 'source_order': 17, 'sampling_weight': 1.0}, {'textbook_example_id': 2101555, 'component_id': 'src_2101555', 'generator_key': 'src_2101555', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u06_src_2101555', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 18, 'source_order': 18, 'sampling_weight': 1.0}, {'textbook_example_id': 2101553, 'component_id': 'src_2101553', 'generator_key': 'src_2101553', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u06_src_2101553', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 19, 'source_order': 19, 'sampling_weight': 1.0}, {'textbook_example_id': 2101556, 'component_id': 'src_2101556', 'generator_key': 'src_2101556', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u06_src_2101556', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 20, 'source_order': 20, 'sampling_weight': 1.0}, {'textbook_example_id': 2101554, 'component_id': 'src_2101554', 'generator_key': 'src_2101554', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u06_src_2101554', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 21, 'source_order': 21, 'sampling_weight': 1.0}, {'textbook_example_id': 2101557, 'component_id': 'src_2101557', 'generator_key': 'src_2101557', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u06_src_2101557', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 22, 'source_order': 22, 'sampling_weight': 1.0}, {'textbook_example_id': 2101558, 'component_id': 'src_2101558', 'generator_key': 'src_2101558', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u06_src_2101558', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 27, 'source_order': 27, 'sampling_weight': 1.0}, {'textbook_example_id': 2101559, 'component_id': 'src_2101559', 'generator_key': 'src_2101559', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u06_src_2101559', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 34, 'source_order': 34, 'sampling_weight': 1.0}, {'textbook_example_id': 2101560, 'component_id': 'src_2101560', 'generator_key': 'src_2101560', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'test', 'line_type': None, 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'm3a_u06_src_2101560', 'checker_key': 'math3a_u06_verified_answer_checker', 'equivalence_type': 'math3a_u06_verified', 'display_order': 35, 'source_order': 35, 'sampling_weight': 1.0}]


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
