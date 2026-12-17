from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_TriangleAreaFormula'
GENERATOR_KEYS = ['src_2101294', 'src_2101295', 'src_2101296', 'src_2101297', 'src_2101326', 'src_2101333']
GENERATOR_SPECS = [{'textbook_example_id': 2101294, 'component_id': 'src_2101294', 'generator_key': 'src_2101294', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'sas_area_exact_and_rounded', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'sas_area_exact_and_rounded', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101294, 'source_order': 2101294, 'sampling_weight': 1.0}, {'textbook_example_id': 2101295, 'component_id': 'src_2101295', 'generator_key': 'src_2101295', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'area_split_interior_segment', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'area_split_interior_segment', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101295, 'source_order': 2101295, 'sampling_weight': 1.0}, {'textbook_example_id': 2101296, 'component_id': 'src_2101296', 'generator_key': 'src_2101296', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'sas_area_exact_and_integer', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'sas_area_exact_and_integer', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101296, 'source_order': 2101296, 'sampling_weight': 1.0}, {'textbook_example_id': 2101297, 'component_id': 'src_2101297', 'generator_key': 'src_2101297', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'internal_bisector_sas_length', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'internal_bisector_sas_length', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101297, 'source_order': 2101297, 'sampling_weight': 1.0}, {'textbook_example_id': 2101326, 'component_id': 'src_2101326', 'generator_key': 'src_2101326', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'exercise', 'line_type': 'tf_area_included_sides', 'answer_type': 'single_choice', 'answer_value_type': 'single_choice', 'problem_type_id': 'tf_area_included_sides', 'checker_key': 'choice_label_checker', 'equivalence_type': 'choice_label', 'display_order': 2101326, 'source_order': 2101326, 'sampling_weight': 1.0}, {'textbook_example_id': 2101333, 'component_id': 'src_2101333', 'generator_key': 'src_2101333', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'exercise', 'line_type': 'heron_area', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'heron_area', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101333, 'source_order': 2101333, 'sampling_weight': 1.0}]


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
