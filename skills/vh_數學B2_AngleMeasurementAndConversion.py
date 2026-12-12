from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'vh_數學B2_AngleMeasurementAndConversion'
GENERATOR_KEYS = ['src_11606', 'src_11607', 'src_11616', 'src_11617', 'src_11618']
GENERATOR_SPECS = [{'textbook_example_id': 11606, 'component_id': 'src_11606', 'generator_key': 'src_11606', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'convert_angle_measure', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'convert_degrees_to_radians_written', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 11606, 'source_order': 11606, 'sampling_weight': 1.0}, {'textbook_example_id': 11607, 'component_id': 'src_11607', 'generator_key': 'src_11607', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'convert_angle_measure', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'convert_degrees_to_radians_written', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 11607, 'source_order': 11607, 'sampling_weight': 1.0}, {'textbook_example_id': 11616, 'component_id': 'src_11616', 'generator_key': 'src_11616', 'presentation_mode': 'inline_table_input', 'response_mode': 'table_fill', 'interaction_type': 'table_fill', 'source_kind': 'example', 'line_type': 'convert_angle_measure', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'convert_degrees_to_radians_written', 'checker_key': 'table_fill_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 11616, 'source_order': 11616, 'sampling_weight': 1.0}, {'textbook_example_id': 11617, 'component_id': 'src_11617', 'generator_key': 'src_11617', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'convert_angle_measure', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'convert_degrees_to_radians_written', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 11617, 'source_order': 11617, 'sampling_weight': 1.0}, {'textbook_example_id': 11618, 'component_id': 'src_11618', 'generator_key': 'src_11618', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'convert_angle_measure', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'convert_radians_to_degrees_written', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 11618, 'source_order': 11618, 'sampling_weight': 1.0}]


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
