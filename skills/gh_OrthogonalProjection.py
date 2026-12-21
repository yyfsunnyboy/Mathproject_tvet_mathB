from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_OrthogonalProjection'
GENERATOR_KEYS = ['src_2101655', 'src_2101670', 'src_2101656', 'src_2101671', 'src_2101657', 'src_2101672', 'src_2101681', 'src_2101686', 'src_2101687', 'src_2101688', 'src_2101695']
GENERATOR_SPECS = [{'textbook_example_id': 2101655, 'component_id': 'src_2101655', 'generator_key': 'src_2101655', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u09_src_2101655', 'checker_key': 'math3a_u09_verified_answer_checker', 'equivalence_type': 'math3a_u09_verified', 'display_order': 15, 'source_order': 15, 'sampling_weight': 1.0}, {'textbook_example_id': 2101670, 'component_id': 'src_2101670', 'generator_key': 'src_2101670', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u09_src_2101670', 'checker_key': 'math3a_u09_verified_answer_checker', 'equivalence_type': 'math3a_u09_verified', 'display_order': 16, 'source_order': 16, 'sampling_weight': 1.0}, {'textbook_example_id': 2101656, 'component_id': 'src_2101656', 'generator_key': 'src_2101656', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u09_src_2101656', 'checker_key': 'math3a_u09_verified_answer_checker', 'equivalence_type': 'math3a_u09_verified', 'display_order': 17, 'source_order': 17, 'sampling_weight': 1.0}, {'textbook_example_id': 2101671, 'component_id': 'src_2101671', 'generator_key': 'src_2101671', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u09_src_2101671', 'checker_key': 'math3a_u09_verified_answer_checker', 'equivalence_type': 'math3a_u09_verified', 'display_order': 18, 'source_order': 18, 'sampling_weight': 1.0}, {'textbook_example_id': 2101657, 'component_id': 'src_2101657', 'generator_key': 'src_2101657', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u09_src_2101657', 'checker_key': 'math3a_u09_verified_answer_checker', 'equivalence_type': 'math3a_u09_verified', 'display_order': 19, 'source_order': 19, 'sampling_weight': 1.0}, {'textbook_example_id': 2101672, 'component_id': 'src_2101672', 'generator_key': 'src_2101672', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u09_src_2101672', 'checker_key': 'math3a_u09_verified_answer_checker', 'equivalence_type': 'math3a_u09_verified', 'display_order': 20, 'source_order': 20, 'sampling_weight': 1.0}, {'textbook_example_id': 2101681, 'component_id': 'src_2101681', 'generator_key': 'src_2101681', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u09_src_2101681', 'checker_key': 'math3a_u09_verified_answer_checker', 'equivalence_type': 'math3a_u09_verified', 'display_order': 33, 'source_order': 33, 'sampling_weight': 1.0}, {'textbook_example_id': 2101686, 'component_id': 'src_2101686', 'generator_key': 'src_2101686', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u09_src_2101686', 'checker_key': 'math3a_u09_verified_answer_checker', 'equivalence_type': 'math3a_u09_verified', 'display_order': 38, 'source_order': 38, 'sampling_weight': 1.0}, {'textbook_example_id': 2101687, 'component_id': 'src_2101687', 'generator_key': 'src_2101687', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u09_src_2101687', 'checker_key': 'math3a_u09_verified_answer_checker', 'equivalence_type': 'math3a_u09_verified', 'display_order': 39, 'source_order': 39, 'sampling_weight': 1.0}, {'textbook_example_id': 2101688, 'component_id': 'src_2101688', 'generator_key': 'src_2101688', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u09_src_2101688', 'checker_key': 'math3a_u09_verified_answer_checker', 'equivalence_type': 'math3a_u09_verified', 'display_order': 40, 'source_order': 40, 'sampling_weight': 1.0}, {'textbook_example_id': 2101695, 'component_id': 'src_2101695', 'generator_key': 'src_2101695', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u09_src_2101695', 'checker_key': 'math3a_u09_verified_answer_checker', 'equivalence_type': 'math3a_u09_verified', 'display_order': 47, 'source_order': 47, 'sampling_weight': 1.0}]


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
