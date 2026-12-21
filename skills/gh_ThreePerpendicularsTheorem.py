from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_ThreePerpendicularsTheorem'
GENERATOR_KEYS = ['src_2101746', 'src_2101748', 'src_2101747', 'src_2101749', 'src_2101750', 'src_2101753', 'src_2101756']
GENERATOR_SPECS = [{'textbook_example_id': 2101746, 'component_id': 'src_2101746', 'generator_key': 'src_2101746', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u01_three_perpendiculars_forward', 'checker_key': 'math4a_u01_verified_answer_checker', 'equivalence_type': 'math4a_u01_verified', 'display_order': 9, 'source_order': 9, 'sampling_weight': 1.0}, {'textbook_example_id': 2101748, 'component_id': 'src_2101748', 'generator_key': 'src_2101748', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u01_three_perpendiculars_reverse_height', 'checker_key': 'math4a_u01_verified_answer_checker', 'equivalence_type': 'math4a_u01_verified', 'display_order': 10, 'source_order': 10, 'sampling_weight': 1.0}, {'textbook_example_id': 2101747, 'component_id': 'src_2101747', 'generator_key': 'src_2101747', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u01_three_perpendiculars_nearest_wall', 'checker_key': 'math4a_u01_verified_answer_checker', 'equivalence_type': 'math4a_u01_verified', 'display_order': 11, 'source_order': 11, 'sampling_weight': 1.0}, {'textbook_example_id': 2101749, 'component_id': 'src_2101749', 'generator_key': 'src_2101749', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u01_three_perpendiculars_nearest_semicircle', 'checker_key': 'math4a_u01_verified_answer_checker', 'equivalence_type': 'math4a_u01_verified', 'display_order': 12, 'source_order': 12, 'sampling_weight': 1.0}, {'textbook_example_id': 2101750, 'component_id': 'src_2101750', 'generator_key': 'src_2101750', 'presentation_mode': 'drawing', 'response_mode': 'drawing', 'interaction_type': 'drawing', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'drawing', 'answer_value_type': 'drawing', 'problem_type_id': 'm4a_u01_three_view_drawing_reference', 'checker_key': 'math4a_u01_verified_answer_checker', 'equivalence_type': 'math4a_u01_verified', 'display_order': 13, 'source_order': 13, 'sampling_weight': 1.0}, {'textbook_example_id': 2101753, 'component_id': 'src_2101753', 'generator_key': 'src_2101753', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u01_assessment_three_perpendiculars_along_line', 'checker_key': 'math4a_u01_verified_answer_checker', 'equivalence_type': 'math4a_u01_verified', 'display_order': 23, 'source_order': 23, 'sampling_weight': 1.0}, {'textbook_example_id': 2101756, 'component_id': 'src_2101756', 'generator_key': 'src_2101756', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u01_assessment_shortest_distance_to_line', 'checker_key': 'math4a_u01_verified_answer_checker', 'equivalence_type': 'math4a_u01_verified', 'display_order': 26, 'source_order': 26, 'sampling_weight': 1.0}]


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
