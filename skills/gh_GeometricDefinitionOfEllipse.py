from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_GeometricDefinitionOfEllipse'
GENERATOR_KEYS = ['src_2102621', 'src_2102624', 'src_2102622', 'src_2102625', 'src_2102623', 'src_2102626', 'src_2102627', 'src_2102628', 'src_2102629', 'src_2102630']
GENERATOR_SPECS = [{'textbook_example_id': 2102621, 'component_id': 'src_2102621', 'generator_key': 'src_2102621', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_point_membership_coordinates', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 1, 'source_order': 1, 'sampling_weight': 1.0}, {'textbook_example_id': 2102624, 'component_id': 'src_2102624', 'generator_key': 'src_2102624', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_point_membership_graph', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 2, 'source_order': 2, 'sampling_weight': 1.0}, {'textbook_example_id': 2102622, 'component_id': 'src_2102622', 'generator_key': 'src_2102622', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_read_axes_focus_distance', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 3, 'source_order': 3, 'sampling_weight': 1.0}, {'textbook_example_id': 2102625, 'component_id': 'src_2102625', 'generator_key': 'src_2102625', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_read_axes_focus_distance', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 4, 'source_order': 4, 'sampling_weight': 1.0}, {'textbook_example_id': 2102623, 'component_id': 'src_2102623', 'generator_key': 'src_2102623', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_orbit_focal_distances_expression', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 5, 'source_order': 5, 'sampling_weight': 1.0}, {'textbook_example_id': 2102626, 'component_id': 'src_2102626', 'generator_key': 'src_2102626', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_orbit_focal_distance_inverse', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 6, 'source_order': 6, 'sampling_weight': 1.0}, {'textbook_example_id': 2102627, 'component_id': 'src_2102627', 'generator_key': 'src_2102627', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_basic1', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 26, 'source_order': 26, 'sampling_weight': 1.0}, {'textbook_example_id': 2102628, 'component_id': 'src_2102628', 'generator_key': 'src_2102628', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_basic2', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 27, 'source_order': 27, 'sampling_weight': 1.0}, {'textbook_example_id': 2102629, 'component_id': 'src_2102629', 'generator_key': 'src_2102629', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_basic7', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 32, 'source_order': 32, 'sampling_weight': 1.0}, {'textbook_example_id': 2102630, 'component_id': 'src_2102630', 'generator_key': 'src_2102630', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_adv10', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 35, 'source_order': 35, 'sampling_weight': 1.0}]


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
