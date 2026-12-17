from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_ConversionFormulasForTrigonometricRatios'
GENERATOR_KEYS = ['src_2101282', 'src_2101284', 'src_2101285', 'src_2101286', 'src_2101287', 'src_2101288', 'src_2101289']
GENERATOR_SPECS = [{'textbook_example_id': 2101282, 'component_id': 'src_2101282', 'generator_key': 'src_2101282', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'compare_sine_with_ties', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'compare_sine_with_ties', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101282, 'source_order': 2101282, 'sampling_weight': 10.0}, {'textbook_example_id': 2101284, 'component_id': 'src_2101284', 'generator_key': 'src_2101284', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'exact_trig_conversion', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'exact_trig_conversion', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101284, 'source_order': 2101284, 'sampling_weight': 10.0}, {'textbook_example_id': 2101285, 'component_id': 'src_2101285', 'generator_key': 'src_2101285', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'compare_cosine_with_ties', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'compare_cosine_with_ties', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101285, 'source_order': 2101285, 'sampling_weight': 10.0}, {'textbook_example_id': 2101286, 'component_id': 'src_2101286', 'generator_key': 'src_2101286', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'example', 'line_type': 'trig_periodicity_true_false', 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'trig_periodicity_true_false', 'checker_key': 'choice_label_checker', 'equivalence_type': None, 'display_order': 2101286, 'source_order': 2101286, 'sampling_weight': 10.0}, {'textbook_example_id': 2101287, 'component_id': 'src_2101287', 'generator_key': 'src_2101287', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'example', 'line_type': 'trig_parity_true_false', 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'trig_parity_true_false', 'checker_key': 'choice_label_checker', 'equivalence_type': None, 'display_order': 2101287, 'source_order': 2101287, 'sampling_weight': 10.0}, {'textbook_example_id': 2101288, 'component_id': 'src_2101288', 'generator_key': 'src_2101288', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'compound_shifted_symbolic_trig', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'compound_shifted_symbolic_trig', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101288, 'source_order': 2101288, 'sampling_weight': 10.0}, {'textbook_example_id': 2101289, 'component_id': 'src_2101289', 'generator_key': 'src_2101289', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'cosine_parameter_reference_angle', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'cosine_parameter_reference_angle', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101289, 'source_order': 2101289, 'sampling_weight': 10.0}]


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
