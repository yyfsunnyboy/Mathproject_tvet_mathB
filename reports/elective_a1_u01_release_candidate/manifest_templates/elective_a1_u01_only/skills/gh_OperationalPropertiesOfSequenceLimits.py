from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_OperationalPropertiesOfSequenceLimits'
GENERATOR_KEYS = ['src_2102130', 'src_2102134', 'src_2102131', 'src_2102135', 'src_2102132', 'src_2102136', 'src_2102133', 'src_2102137', 'src_2102138', 'src_2102139', 'src_2102140', 'src_2102141']
GENERATOR_SPECS = [{'textbook_example_id': 2102130, 'component_id': 'src_2102130', 'generator_key': 'src_2102130', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_ex3', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 6, 'source_order': 6, 'sampling_weight': 1.0}, {'textbook_example_id': 2102134, 'component_id': 'src_2102134', 'generator_key': 'src_2102134', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_pr4', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 7, 'source_order': 7, 'sampling_weight': 1.0}, {'textbook_example_id': 2102131, 'component_id': 'src_2102131', 'generator_key': 'src_2102131', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_ex4', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 8, 'source_order': 8, 'sampling_weight': 1.0}, {'textbook_example_id': 2102135, 'component_id': 'src_2102135', 'generator_key': 'src_2102135', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_pr5', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 9, 'source_order': 9, 'sampling_weight': 1.0}, {'textbook_example_id': 2102132, 'component_id': 'src_2102132', 'generator_key': 'src_2102132', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_ex5', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 10, 'source_order': 10, 'sampling_weight': 1.0}, {'textbook_example_id': 2102136, 'component_id': 'src_2102136', 'generator_key': 'src_2102136', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_pr6', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 11, 'source_order': 11, 'sampling_weight': 1.0}, {'textbook_example_id': 2102133, 'component_id': 'src_2102133', 'generator_key': 'src_2102133', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_ex6', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 12, 'source_order': 12, 'sampling_weight': 1.0}, {'textbook_example_id': 2102137, 'component_id': 'src_2102137', 'generator_key': 'src_2102137', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_pr7', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 13, 'source_order': 13, 'sampling_weight': 1.0}, {'textbook_example_id': 2102138, 'component_id': 'src_2102138', 'generator_key': 'src_2102138', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_basic2', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 35, 'source_order': 35, 'sampling_weight': 1.0}, {'textbook_example_id': 2102139, 'component_id': 'src_2102139', 'generator_key': 'src_2102139', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_basic3', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 36, 'source_order': 36, 'sampling_weight': 1.0}, {'textbook_example_id': 2102140, 'component_id': 'src_2102140', 'generator_key': 'src_2102140', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_basic4', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 37, 'source_order': 37, 'sampling_weight': 1.0}, {'textbook_example_id': 2102141, 'component_id': 'src_2102141', 'generator_key': 'src_2102141', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_adv9', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 42, 'source_order': 42, 'sampling_weight': 1.0}]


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
