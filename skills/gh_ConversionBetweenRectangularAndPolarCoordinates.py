from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_ConversionBetweenRectangularAndPolarCoordinates'
GENERATOR_KEYS = ['src_2101290', 'src_2101292', 'src_2101293', 'src_2101281', 'src_2101283', 'src_2101291']
GENERATOR_SPECS = [{'textbook_example_id': 2101290, 'component_id': 'src_2101290', 'generator_key': 'src_2101290', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'rectangular_polar_conversion', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'rectangular_polar_conversion', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101290, 'source_order': 2101290, 'sampling_weight': 10.0}, {'textbook_example_id': 2101292, 'component_id': 'src_2101292', 'generator_key': 'src_2101292', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'rect_polar_axis_reverse', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'rect_polar_axis_reverse', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101292, 'source_order': 2101292, 'sampling_weight': 10.0}, {'textbook_example_id': 2101293, 'component_id': 'src_2101293', 'generator_key': 'src_2101293', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'rectangular_polar_conversion', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'rectangular_polar_conversion', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101293, 'source_order': 2101293, 'sampling_weight': 10.0}, {'textbook_example_id': 2101281, 'component_id': 'src_2101281', 'generator_key': 'src_2101281', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'tessellation_scaled_coordinate', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'tessellation_scaled_coordinate', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101281, 'source_order': 2101281, 'sampling_weight': 10.0}, {'textbook_example_id': 2101283, 'component_id': 'src_2101283', 'generator_key': 'src_2101283', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'polar_plot_read_ab', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'polar_plot_read_ab', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101283, 'source_order': 2101283, 'sampling_weight': 10.0}, {'textbook_example_id': 2101291, 'component_id': 'src_2101291', 'generator_key': 'src_2101291', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'polar_plot_read_cd', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'polar_plot_read_cd', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101291, 'source_order': 2101291, 'sampling_weight': 10.0}]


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
