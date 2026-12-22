from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_GeometricApplicationsOfEllipse'
GENERATOR_KEYS = ['src_2102647', 'src_2102651', 'src_2102648', 'src_2102652', 'src_2102649', 'src_2102653', 'src_2102650', 'src_2102654', 'src_2102655', 'src_2102656', 'src_2102657', 'src_2102639']
GENERATOR_SPECS = [{'textbook_example_id': 2102647, 'component_id': 'src_2102647', 'generator_key': 'src_2102647', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_param_circle_ellipse_shifted', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 15, 'source_order': 15, 'sampling_weight': 1.0}, {'textbook_example_id': 2102651, 'component_id': 'src_2102651', 'generator_key': 'src_2102651', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_param_translated', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 16, 'source_order': 16, 'sampling_weight': 1.0}, {'textbook_example_id': 2102648, 'component_id': 'src_2102648', 'generator_key': 'src_2102648', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_distance_extrema_to_line', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 17, 'source_order': 17, 'sampling_weight': 1.0}, {'textbook_example_id': 2102652, 'component_id': 'src_2102652', 'generator_key': 'src_2102652', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_triangle_area_extrema', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 18, 'source_order': 18, 'sampling_weight': 1.0}, {'textbook_example_id': 2102649, 'component_id': 'src_2102649', 'generator_key': 'src_2102649', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_scale_preimage_and_equation', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 19, 'source_order': 19, 'sampling_weight': 1.0}, {'textbook_example_id': 2102653, 'component_id': 'src_2102653', 'generator_key': 'src_2102653', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_scale_equation', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 20, 'source_order': 20, 'sampling_weight': 1.0}, {'textbook_example_id': 2102650, 'component_id': 'src_2102650', 'generator_key': 'src_2102650', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_rotation_infer_angle', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 21, 'source_order': 21, 'sampling_weight': 1.0}, {'textbook_example_id': 2102654, 'component_id': 'src_2102654', 'generator_key': 'src_2102654', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_rotation_given_angle', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 22, 'source_order': 22, 'sampling_weight': 1.0}, {'textbook_example_id': 2102655, 'component_id': 'src_2102655', 'generator_key': 'src_2102655', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_tf3', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 25, 'source_order': 25, 'sampling_weight': 1.0}, {'textbook_example_id': 2102656, 'component_id': 'src_2102656', 'generator_key': 'src_2102656', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_basic8', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 33, 'source_order': 33, 'sampling_weight': 1.0}, {'textbook_example_id': 2102657, 'component_id': 'src_2102657', 'generator_key': 'src_2102657', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_basic9', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 34, 'source_order': 34, 'sampling_weight': 1.0}, {'textbook_example_id': 2102639, 'component_id': 'src_2102639', 'generator_key': 'src_2102639', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u06_adv12', 'checker_key': 'elective_a2_u06_verified_answer_checker', 'equivalence_type': 'elective_a2_u06_verified', 'display_order': 37, 'source_order': 37, 'sampling_weight': 1.0}]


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
