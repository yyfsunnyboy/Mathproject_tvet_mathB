from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_HyperbolaEquationCenteredAtOrigin'
GENERATOR_KEYS = ['src_2102665', 'src_2102669', 'src_2102666', 'src_2102670', 'src_2102667', 'src_2102671', 'src_2102668', 'src_2102672', 'src_2102673', 'src_2102674', 'src_2102675', 'src_2102676', 'src_2102677']
GENERATOR_SPECS = [{'textbook_example_id': 2102665, 'component_id': 'src_2102665', 'generator_key': 'src_2102665', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u07_origin_foci_axis_equation', 'checker_key': 'elective_a2_u07_verified_answer_checker', 'equivalence_type': 'elective_a2_u07_verified', 'display_order': 5, 'source_order': 5, 'sampling_weight': 1.0}, {'textbook_example_id': 2102669, 'component_id': 'src_2102669', 'generator_key': 'src_2102669', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u07_origin_vertices_axis_equation', 'checker_key': 'elective_a2_u07_verified_answer_checker', 'equivalence_type': 'elective_a2_u07_verified', 'display_order': 6, 'source_order': 6, 'sampling_weight': 1.0}, {'textbook_example_id': 2102666, 'component_id': 'src_2102666', 'generator_key': 'src_2102666', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u07_origin_horizontal_elements', 'checker_key': 'elective_a2_u07_verified_answer_checker', 'equivalence_type': 'elective_a2_u07_verified', 'display_order': 7, 'source_order': 7, 'sampling_weight': 1.0}, {'textbook_example_id': 2102670, 'component_id': 'src_2102670', 'generator_key': 'src_2102670', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u07_origin_vertical_elements', 'checker_key': 'elective_a2_u07_verified_answer_checker', 'equivalence_type': 'elective_a2_u07_verified', 'display_order': 8, 'source_order': 8, 'sampling_weight': 1.0}, {'textbook_example_id': 2102667, 'component_id': 'src_2102667', 'generator_key': 'src_2102667', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u07_horizontal_asymptotes', 'checker_key': 'elective_a2_u07_verified_answer_checker', 'equivalence_type': 'elective_a2_u07_verified', 'display_order': 9, 'source_order': 9, 'sampling_weight': 1.0}, {'textbook_example_id': 2102671, 'component_id': 'src_2102671', 'generator_key': 'src_2102671', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u07_vertical_asymptotes', 'checker_key': 'elective_a2_u07_verified_answer_checker', 'equivalence_type': 'elective_a2_u07_verified', 'display_order': 10, 'source_order': 10, 'sampling_weight': 1.0}, {'textbook_example_id': 2102668, 'component_id': 'src_2102668', 'generator_key': 'src_2102668', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u07_asymptote_focus_equation', 'checker_key': 'elective_a2_u07_verified_answer_checker', 'equivalence_type': 'elective_a2_u07_verified', 'display_order': 11, 'source_order': 11, 'sampling_weight': 1.0}, {'textbook_example_id': 2102672, 'component_id': 'src_2102672', 'generator_key': 'src_2102672', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u07_asymptote_point_equation', 'checker_key': 'elective_a2_u07_verified_answer_checker', 'equivalence_type': 'elective_a2_u07_verified', 'display_order': 12, 'source_order': 12, 'sampling_weight': 1.0}, {'textbook_example_id': 2102673, 'component_id': 'src_2102673', 'generator_key': 'src_2102673', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u07_tf1', 'checker_key': 'elective_a2_u07_verified_answer_checker', 'equivalence_type': 'elective_a2_u07_verified', 'display_order': 19, 'source_order': 19, 'sampling_weight': 1.0}, {'textbook_example_id': 2102674, 'component_id': 'src_2102674', 'generator_key': 'src_2102674', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u07_basic3', 'checker_key': 'elective_a2_u07_verified_answer_checker', 'equivalence_type': 'elective_a2_u07_verified', 'display_order': 24, 'source_order': 24, 'sampling_weight': 1.0}, {'textbook_example_id': 2102675, 'component_id': 'src_2102675', 'generator_key': 'src_2102675', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u07_basic4', 'checker_key': 'elective_a2_u07_verified_answer_checker', 'equivalence_type': 'elective_a2_u07_verified', 'display_order': 25, 'source_order': 25, 'sampling_weight': 1.0}, {'textbook_example_id': 2102676, 'component_id': 'src_2102676', 'generator_key': 'src_2102676', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u07_basic5', 'checker_key': 'elective_a2_u07_verified_answer_checker', 'equivalence_type': 'elective_a2_u07_verified', 'display_order': 26, 'source_order': 26, 'sampling_weight': 1.0}, {'textbook_example_id': 2102677, 'component_id': 'src_2102677', 'generator_key': 'src_2102677', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u07_adv8', 'checker_key': 'elective_a2_u07_verified_answer_checker', 'equivalence_type': 'elective_a2_u07_verified', 'display_order': 29, 'source_order': 29, 'sampling_weight': 1.0}]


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
