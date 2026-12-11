from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'vh_數學B1_DivisionPointCoordinates'
GENERATOR_KEYS = ['src_4420', 'src_4421', 'src_4426', 'src_4427', 'src_4438', 'src_4512', 'src_4513']
GENERATOR_SPECS = [{'textbook_example_id': 4420, 'component_id': 'src_4420', 'generator_key': 'src_4420', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': None, 'answer_type': 'coordinate_pair', 'answer_value_type': 'coordinate_pair', 'problem_type_id': 'compute_internal_division_point_coordinates', 'checker_key': 'coordinate_pair_checker', 'equivalence_type': 'coordinate_pair_equivalence', 'display_order': 4420, 'source_order': 4420, 'sampling_weight': 1.0}, {'textbook_example_id': 4421, 'component_id': 'src_4421', 'generator_key': 'src_4421', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': None, 'answer_type': 'coordinate_pair', 'answer_value_type': 'coordinate_pair', 'problem_type_id': 'compute_internal_division_point_coordinates', 'checker_key': 'coordinate_pair_checker', 'equivalence_type': 'coordinate_pair_equivalence', 'display_order': 4421, 'source_order': 4421, 'sampling_weight': 1.0}, {'textbook_example_id': 4426, 'component_id': 'src_4426', 'generator_key': 'src_4426', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'collinear_trisection_coordinate', 'answer_type': 'coordinate_pair', 'answer_value_type': 'coordinate_pair', 'problem_type_id': 'compute_internal_division_point_coordinates', 'checker_key': 'coordinate_pair_checker', 'equivalence_type': None, 'display_order': 4426, 'source_order': 4426, 'sampling_weight': 10.0}, {'textbook_example_id': 4427, 'component_id': 'src_4427', 'generator_key': 'src_4427', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': None, 'answer_type': 'coordinate_pair', 'answer_value_type': 'coordinate_pair', 'problem_type_id': 'compute_internal_division_point_coordinates', 'checker_key': 'coordinate_pair_checker', 'equivalence_type': 'coordinate_pair_equivalence', 'display_order': 4427, 'source_order': 4427, 'sampling_weight': 1.0}, {'textbook_example_id': 4438, 'component_id': 'src_4438', 'generator_key': 'src_4438', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': None, 'answer_type': 'coordinate_pair', 'answer_value_type': 'coordinate_pair', 'problem_type_id': 'compute_internal_division_point_coordinates', 'checker_key': 'coordinate_pair_checker', 'equivalence_type': 'coordinate_pair_equivalence', 'display_order': 4438, 'source_order': 4438, 'sampling_weight': 1.0}, {'textbook_example_id': 4512, 'component_id': 'src_4512', 'generator_key': 'src_4512', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'example', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'compute_internal_division_point_coordinates', 'checker_key': 'choice_label_checker', 'equivalence_type': 'choice_label', 'display_order': 4512, 'source_order': 4512, 'sampling_weight': 1.0}, {'textbook_example_id': 4513, 'component_id': 'src_4513', 'generator_key': 'src_4513', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'example', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'compute_section_point_distance_from_origin', 'checker_key': 'choice_label_checker', 'equivalence_type': 'choice_label', 'display_order': 4513, 'source_order': 4513, 'sampling_weight': 1.0}]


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
