from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_InfiniteGeometricSeriesAndRepeatingDecimals'
GENERATOR_KEYS = ['src_2102147', 'src_2102142', 'src_2102148', 'src_2102149', 'src_2102143', 'src_2102150', 'src_2102144', 'src_2102151', 'src_2102145', 'src_2102152', 'src_2102146', 'src_2102153', 'src_2102154', 'src_2102155', 'src_2102156', 'src_2102157', 'src_2102158', 'src_2102159', 'src_2102160']
GENERATOR_SPECS = [{'textbook_example_id': 2102147, 'component_id': 'src_2102147', 'generator_key': 'src_2102147', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_pr8', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 14, 'source_order': 14, 'sampling_weight': 1.0}, {'textbook_example_id': 2102142, 'component_id': 'src_2102142', 'generator_key': 'src_2102142', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_ex7', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 15, 'source_order': 15, 'sampling_weight': 1.0}, {'textbook_example_id': 2102148, 'component_id': 'src_2102148', 'generator_key': 'src_2102148', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_pr9', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 16, 'source_order': 16, 'sampling_weight': 1.0}, {'textbook_example_id': 2102149, 'component_id': 'src_2102149', 'generator_key': 'src_2102149', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_pr10', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 17, 'source_order': 17, 'sampling_weight': 1.0}, {'textbook_example_id': 2102143, 'component_id': 'src_2102143', 'generator_key': 'src_2102143', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_ex8', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 18, 'source_order': 18, 'sampling_weight': 1.0}, {'textbook_example_id': 2102150, 'component_id': 'src_2102150', 'generator_key': 'src_2102150', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_pr11', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 19, 'source_order': 19, 'sampling_weight': 1.0}, {'textbook_example_id': 2102144, 'component_id': 'src_2102144', 'generator_key': 'src_2102144', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_ex9', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 20, 'source_order': 20, 'sampling_weight': 1.0}, {'textbook_example_id': 2102151, 'component_id': 'src_2102151', 'generator_key': 'src_2102151', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_pr12', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 21, 'source_order': 21, 'sampling_weight': 1.0}, {'textbook_example_id': 2102145, 'component_id': 'src_2102145', 'generator_key': 'src_2102145', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_ex10', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 22, 'source_order': 22, 'sampling_weight': 1.0}, {'textbook_example_id': 2102152, 'component_id': 'src_2102152', 'generator_key': 'src_2102152', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_pr13', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 23, 'source_order': 23, 'sampling_weight': 1.0}, {'textbook_example_id': 2102146, 'component_id': 'src_2102146', 'generator_key': 'src_2102146', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_ex11', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 24, 'source_order': 24, 'sampling_weight': 1.0}, {'textbook_example_id': 2102153, 'component_id': 'src_2102153', 'generator_key': 'src_2102153', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_pr14', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 25, 'source_order': 25, 'sampling_weight': 1.0}, {'textbook_example_id': 2102154, 'component_id': 'src_2102154', 'generator_key': 'src_2102154', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_tf3', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 33, 'source_order': 33, 'sampling_weight': 1.0}, {'textbook_example_id': 2102155, 'component_id': 'src_2102155', 'generator_key': 'src_2102155', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_basic5', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 38, 'source_order': 38, 'sampling_weight': 1.0}, {'textbook_example_id': 2102156, 'component_id': 'src_2102156', 'generator_key': 'src_2102156', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_basic6', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 39, 'source_order': 39, 'sampling_weight': 1.0}, {'textbook_example_id': 2102157, 'component_id': 'src_2102157', 'generator_key': 'src_2102157', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_basic7', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 40, 'source_order': 40, 'sampling_weight': 1.0}, {'textbook_example_id': 2102158, 'component_id': 'src_2102158', 'generator_key': 'src_2102158', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_basic8', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 41, 'source_order': 41, 'sampling_weight': 1.0}, {'textbook_example_id': 2102159, 'component_id': 'src_2102159', 'generator_key': 'src_2102159', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_adv10', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 43, 'source_order': 43, 'sampling_weight': 1.0}, {'textbook_example_id': 2102160, 'component_id': 'src_2102160', 'generator_key': 'src_2102160', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u01_adv11', 'checker_key': 'elective_a1_u01_verified_answer_checker', 'equivalence_type': 'elective_a1_u01_verified', 'display_order': 44, 'source_order': 44, 'sampling_weight': 1.0}]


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
