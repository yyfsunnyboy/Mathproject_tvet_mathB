from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_OptimizationProblems'
GENERATOR_KEYS = ['src_2102325', 'src_2102328', 'src_2102326', 'src_2102329', 'src_2102327', 'src_2102330', 'src_2102332', 'src_2102333', 'src_2102334', 'src_2102335', 'src_2102336']
GENERATOR_SPECS = [{'textbook_example_id': 2102325, 'component_id': 'src_2102325', 'generator_key': 'src_2102325', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u04_maximum_box_volume', 'checker_key': 'elective_a1_u04_verified_answer_checker', 'equivalence_type': 'elective_a1_u04_verified', 'display_order': 28, 'source_order': 28, 'sampling_weight': 1.0}, {'textbook_example_id': 2102328, 'component_id': 'src_2102328', 'generator_key': 'src_2102328', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u04_maximum_box_volume', 'checker_key': 'elective_a1_u04_verified_answer_checker', 'equivalence_type': 'elective_a1_u04_verified', 'display_order': 29, 'source_order': 29, 'sampling_weight': 1.0}, {'textbook_example_id': 2102326, 'component_id': 'src_2102326', 'generator_key': 'src_2102326', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u04_maximum_area_under_parabola', 'checker_key': 'elective_a1_u04_verified_answer_checker', 'equivalence_type': 'elective_a1_u04_verified', 'display_order': 30, 'source_order': 30, 'sampling_weight': 1.0}, {'textbook_example_id': 2102329, 'component_id': 'src_2102329', 'generator_key': 'src_2102329', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u04_maximum_area_under_parabola', 'checker_key': 'elective_a1_u04_verified_answer_checker', 'equivalence_type': 'elective_a1_u04_verified', 'display_order': 31, 'source_order': 31, 'sampling_weight': 1.0}, {'textbook_example_id': 2102327, 'component_id': 'src_2102327', 'generator_key': 'src_2102327', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u04_flight_path_cubic', 'checker_key': 'elective_a1_u04_verified_answer_checker', 'equivalence_type': 'elective_a1_u04_verified', 'display_order': 32, 'source_order': 32, 'sampling_weight': 1.0}, {'textbook_example_id': 2102330, 'component_id': 'src_2102330', 'generator_key': 'src_2102330', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u04_flight_path_cubic', 'checker_key': 'elective_a1_u04_verified_answer_checker', 'equivalence_type': 'elective_a1_u04_verified', 'display_order': 33, 'source_order': 33, 'sampling_weight': 1.0}, {'textbook_example_id': 2102332, 'component_id': 'src_2102332', 'generator_key': 'src_2102332', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u04_basic9', 'checker_key': 'elective_a1_u04_verified_answer_checker', 'equivalence_type': 'elective_a1_u04_verified', 'display_order': 47, 'source_order': 47, 'sampling_weight': 1.0}, {'textbook_example_id': 2102333, 'component_id': 'src_2102333', 'generator_key': 'src_2102333', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u04_basic10', 'checker_key': 'elective_a1_u04_verified_answer_checker', 'equivalence_type': 'elective_a1_u04_verified', 'display_order': 48, 'source_order': 48, 'sampling_weight': 1.0}, {'textbook_example_id': 2102334, 'component_id': 'src_2102334', 'generator_key': 'src_2102334', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u04_adv14', 'checker_key': 'elective_a1_u04_verified_answer_checker', 'equivalence_type': 'elective_a1_u04_verified', 'display_order': 52, 'source_order': 52, 'sampling_weight': 1.0}, {'textbook_example_id': 2102335, 'component_id': 'src_2102335', 'generator_key': 'src_2102335', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u04_adv15', 'checker_key': 'elective_a1_u04_verified_answer_checker', 'equivalence_type': 'elective_a1_u04_verified', 'display_order': 53, 'source_order': 53, 'sampling_weight': 1.0}, {'textbook_example_id': 2102336, 'component_id': 'src_2102336', 'generator_key': 'src_2102336', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u04_adv16', 'checker_key': 'elective_a1_u04_verified_answer_checker', 'equivalence_type': 'elective_a1_u04_verified', 'display_order': 54, 'source_order': 54, 'sampling_weight': 1.0}]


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
