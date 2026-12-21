from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_AreaAndDeterminants'
GENERATOR_KEYS = ['src_2101707', 'src_2101711', 'src_2101708', 'src_2101712', 'src_2101715', 'src_2101716', 'src_2101720']
GENERATOR_SPECS = [{'textbook_example_id': 2101707, 'component_id': 'src_2101707', 'generator_key': 'src_2101707', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u10_parallelogram_area_forward', 'checker_key': 'math3a_u10_verified_answer_checker', 'equivalence_type': 'math3a_u10_verified', 'display_order': 9, 'source_order': 9, 'sampling_weight': 1.0}, {'textbook_example_id': 2101711, 'component_id': 'src_2101711', 'generator_key': 'src_2101711', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u10_parallelogram_area_unknown_coefficient', 'checker_key': 'math3a_u10_verified_answer_checker', 'equivalence_type': 'math3a_u10_verified', 'display_order': 10, 'source_order': 10, 'sampling_weight': 1.0}, {'textbook_example_id': 2101708, 'component_id': 'src_2101708', 'generator_key': 'src_2101708', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u10_triangle_and_linear_combination_region', 'checker_key': 'math3a_u10_verified_answer_checker', 'equivalence_type': 'math3a_u10_verified', 'display_order': 11, 'source_order': 11, 'sampling_weight': 1.0}, {'textbook_example_id': 2101712, 'component_id': 'src_2101712', 'generator_key': 'src_2101712', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u10_triangle_and_linear_combination_region', 'checker_key': 'math3a_u10_verified_answer_checker', 'equivalence_type': 'math3a_u10_verified', 'display_order': 12, 'source_order': 12, 'sampling_weight': 1.0}, {'textbook_example_id': 2101715, 'component_id': 'src_2101715', 'generator_key': 'src_2101715', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u10_tf_area_absolute_value', 'checker_key': 'math3a_u10_verified_answer_checker', 'equivalence_type': 'math3a_u10_verified', 'display_order': 25, 'source_order': 25, 'sampling_weight': 1.0}, {'textbook_example_id': 2101716, 'component_id': 'src_2101716', 'generator_key': 'src_2101716', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u10_assessment_triangle_and_region', 'checker_key': 'math3a_u10_verified_answer_checker', 'equivalence_type': 'math3a_u10_verified', 'display_order': 28, 'source_order': 28, 'sampling_weight': 1.0}, {'textbook_example_id': 2101720, 'component_id': 'src_2101720', 'generator_key': 'src_2101720', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u10_assessment_transformed_parallelogram_area', 'checker_key': 'math3a_u10_verified_answer_checker', 'equivalence_type': 'math3a_u10_verified', 'display_order': 34, 'source_order': 34, 'sampling_weight': 1.0}]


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
