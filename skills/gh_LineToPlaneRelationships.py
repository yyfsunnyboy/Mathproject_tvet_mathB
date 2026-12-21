from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_LineToPlaneRelationships'
GENERATOR_KEYS = ['src_2101737', 'src_2101739', 'src_2101738', 'src_2101740', 'src_2101741', 'src_2101742', 'src_2101751', 'src_2101745', 'src_2101754', 'src_2101755', 'src_2101757']
GENERATOR_SPECS = [{'textbook_example_id': 2101737, 'component_id': 'src_2101737', 'generator_key': 'src_2101737', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u01_line_perpendicular_plane_distance', 'checker_key': 'math4a_u01_verified_answer_checker', 'equivalence_type': 'math4a_u01_verified', 'display_order': 3, 'source_order': 3, 'sampling_weight': 1.0}, {'textbook_example_id': 2101739, 'component_id': 'src_2101739', 'generator_key': 'src_2101739', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u01_line_perpendicular_plane_distance', 'checker_key': 'math4a_u01_verified_answer_checker', 'equivalence_type': 'math4a_u01_verified', 'display_order': 4, 'source_order': 4, 'sampling_weight': 1.0}, {'textbook_example_id': 2101738, 'component_id': 'src_2101738', 'generator_key': 'src_2101738', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u01_regular_tetrahedron_height', 'checker_key': 'math4a_u01_verified_answer_checker', 'equivalence_type': 'math4a_u01_verified', 'display_order': 5, 'source_order': 5, 'sampling_weight': 1.0}, {'textbook_example_id': 2101740, 'component_id': 'src_2101740', 'generator_key': 'src_2101740', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u01_square_pyramid_height', 'checker_key': 'math4a_u01_verified_answer_checker', 'equivalence_type': 'math4a_u01_verified', 'display_order': 6, 'source_order': 6, 'sampling_weight': 1.0}, {'textbook_example_id': 2101741, 'component_id': 'src_2101741', 'generator_key': 'src_2101741', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u01_tf_perpendicular_to_same_plane', 'checker_key': 'math4a_u01_verified_answer_checker', 'equivalence_type': 'math4a_u01_verified', 'display_order': 16, 'source_order': 16, 'sampling_weight': 1.0}, {'textbook_example_id': 2101742, 'component_id': 'src_2101742', 'generator_key': 'src_2101742', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u01_tf_unique_parallel_line', 'checker_key': 'math4a_u01_verified_answer_checker', 'equivalence_type': 'math4a_u01_verified', 'display_order': 17, 'source_order': 17, 'sampling_weight': 1.0}, {'textbook_example_id': 2101751, 'component_id': 'src_2101751', 'generator_key': 'src_2101751', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u01_assessment_cuboid_face_diagonal', 'checker_key': 'math4a_u01_verified_answer_checker', 'equivalence_type': 'math4a_u01_verified', 'display_order': 20, 'source_order': 20, 'sampling_weight': 1.0}, {'textbook_example_id': 2101745, 'component_id': 'src_2101745', 'generator_key': 'src_2101745', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u01_assessment_tetrahedron_height_equal_lateral', 'checker_key': 'math4a_u01_verified_answer_checker', 'equivalence_type': 'math4a_u01_verified', 'display_order': 21, 'source_order': 21, 'sampling_weight': 1.0}, {'textbook_example_id': 2101754, 'component_id': 'src_2101754', 'generator_key': 'src_2101754', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u01_assessment_square_face_area', 'checker_key': 'math4a_u01_verified_answer_checker', 'equivalence_type': 'math4a_u01_verified', 'display_order': 24, 'source_order': 24, 'sampling_weight': 1.0}, {'textbook_example_id': 2101755, 'component_id': 'src_2101755', 'generator_key': 'src_2101755', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u01_assessment_cube_midpoint_distance', 'checker_key': 'math4a_u01_verified_answer_checker', 'equivalence_type': 'math4a_u01_verified', 'display_order': 25, 'source_order': 25, 'sampling_weight': 1.0}, {'textbook_example_id': 2101757, 'component_id': 'src_2101757', 'generator_key': 'src_2101757', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u01_assessment_spatial_pythagorean_triangle_area', 'checker_key': 'math4a_u01_verified_answer_checker', 'equivalence_type': 'math4a_u01_verified', 'display_order': 27, 'source_order': 27, 'sampling_weight': 1.0}]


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
