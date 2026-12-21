from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_LineEquations'
GENERATOR_KEYS = ['src_2101909', 'src_2101913', 'src_2101910', 'src_2101914', 'src_2101911', 'src_2101915', 'src_2101916', 'src_2101912', 'src_2101917', 'src_2101944', 'src_2101948', 'src_2101918', 'src_2101919', 'src_2101920', 'src_2101921', 'src_2101922']
GENERATOR_SPECS = [{'textbook_example_id': 2101909, 'component_id': 'src_2101909', 'generator_key': 'src_2101909', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_parametric_from_point_and_direction_membership', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 1, 'source_order': 1, 'sampling_weight': 1.0}, {'textbook_example_id': 2101913, 'component_id': 'src_2101913', 'generator_key': 'src_2101913', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_point_on_parametric_line_unknown_coordinates', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 2, 'source_order': 2, 'sampling_weight': 1.0}, {'textbook_example_id': 2101910, 'component_id': 'src_2101910', 'generator_key': 'src_2101910', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_parametric_through_two_points', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 3, 'source_order': 3, 'sampling_weight': 1.0}, {'textbook_example_id': 2101914, 'component_id': 'src_2101914', 'generator_key': 'src_2101914', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_recover_parametric_coefficients', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 4, 'source_order': 4, 'sampling_weight': 1.0}, {'textbook_example_id': 2101911, 'component_id': 'src_2101911', 'generator_key': 'src_2101911', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_proportional_through_two_points', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 5, 'source_order': 5, 'sampling_weight': 1.0}, {'textbook_example_id': 2101915, 'component_id': 'src_2101915', 'generator_key': 'src_2101915', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_recover_proportional_coefficients', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 6, 'source_order': 6, 'sampling_weight': 1.0}, {'textbook_example_id': 2101916, 'component_id': 'src_2101916', 'generator_key': 'src_2101916', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_proportional_to_parametric', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 7, 'source_order': 7, 'sampling_weight': 1.0}, {'textbook_example_id': 2101912, 'component_id': 'src_2101912', 'generator_key': 'src_2101912', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_two_plane_form_and_parametric', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 8, 'source_order': 8, 'sampling_weight': 1.0}, {'textbook_example_id': 2101917, 'component_id': 'src_2101917', 'generator_key': 'src_2101917', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_two_plane_form_and_parametric_coefficients', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 9, 'source_order': 9, 'sampling_weight': 1.0}, {'textbook_example_id': 2101944, 'component_id': 'src_2101944', 'generator_key': 'src_2101944', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_figure_penrose_triangle_lengths_and_point', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 26, 'source_order': 26, 'sampling_weight': 1.0}, {'textbook_example_id': 2101948, 'component_id': 'src_2101948', 'generator_key': 'src_2101948', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_figure_penrose_camera_position', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 27, 'source_order': 27, 'sampling_weight': 1.0}, {'textbook_example_id': 2101918, 'component_id': 'src_2101918', 'generator_key': 'src_2101918', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_assessment_linear_equation_in_space_statement', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 28, 'source_order': 28, 'sampling_weight': 1.0}, {'textbook_example_id': 2101919, 'component_id': 'src_2101919', 'generator_key': 'src_2101919', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_assessment_parametric_direction_statement', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 29, 'source_order': 29, 'sampling_weight': 1.0}, {'textbook_example_id': 2101920, 'component_id': 'src_2101920', 'generator_key': 'src_2101920', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_assessment_point_on_proportional_line_statement', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 30, 'source_order': 30, 'sampling_weight': 1.0}, {'textbook_example_id': 2101921, 'component_id': 'src_2101921', 'generator_key': 'src_2101921', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_assessment_parametric_proportional_and_point', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 33, 'source_order': 33, 'sampling_weight': 1.0}, {'textbook_example_id': 2101922, 'component_id': 'src_2101922', 'generator_key': 'src_2101922', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u06_assessment_two_plane_parametric_coefficients', 'checker_key': 'math4a_u06_verified_answer_checker', 'equivalence_type': 'math4a_u06_verified', 'display_order': 34, 'source_order': 34, 'sampling_weight': 1.0}]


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
