from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_ApplicationOfTrigonometricRatios'
GENERATOR_KEYS = ['src_2101321', 'src_2101322', 'src_2101323', 'src_2101324', 'src_2101325', 'src_2101331', 'src_2101334', 'src_2101335', 'src_2101336', 'src_2101337', 'src_2101338', 'src_2101339', 'src_2101340', 'src_2101341', 'src_2101342']
GENERATOR_SPECS = [{'textbook_example_id': 2101321, 'component_id': 'src_2101321', 'generator_key': 'src_2101321', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'heron_area', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'heron_area', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101321, 'source_order': 2101321, 'sampling_weight': 1.0}, {'textbook_example_id': 2101322, 'component_id': 'src_2101322', 'generator_key': 'src_2101322', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'slopes_and_exact_angle_pair', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'slopes_and_exact_angle_pair', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101322, 'source_order': 2101322, 'sampling_weight': 1.0}, {'textbook_example_id': 2101323, 'component_id': 'src_2101323', 'generator_key': 'src_2101323', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'heron_area', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'heron_area', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101323, 'source_order': 2101323, 'sampling_weight': 1.0}, {'textbook_example_id': 2101324, 'component_id': 'src_2101324', 'generator_key': 'src_2101324', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'point_angle_line_equation', 'answer_type': 'linear_equation', 'answer_value_type': 'linear_equation', 'problem_type_id': 'point_angle_line_equation', 'checker_key': 'linear_equation_equivalent_checker', 'equivalence_type': 'equation_equivalent', 'display_order': 2101324, 'source_order': 2101324, 'sampling_weight': 1.0}, {'textbook_example_id': 2101325, 'component_id': 'src_2101325', 'generator_key': 'src_2101325', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'slopes_and_rounded_angle_pair', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'slopes_and_rounded_angle_pair', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101325, 'source_order': 2101325, 'sampling_weight': 1.0}, {'textbook_example_id': 2101331, 'component_id': 'src_2101331', 'generator_key': 'src_2101331', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'exercise', 'line_type': 'reinhardt_equal_chain', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'reinhardt_equal_chain', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101331, 'source_order': 2101331, 'sampling_weight': 1.0}, {'textbook_example_id': 2101334, 'component_id': 'src_2101334', 'generator_key': 'src_2101334', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'exercise', 'line_type': 'two_bearings_building', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'two_bearings_building', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101334, 'source_order': 2101334, 'sampling_weight': 1.0}, {'textbook_example_id': 2101335, 'component_id': 'src_2101335', 'generator_key': 'src_2101335', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'exercise', 'line_type': 'river_collinear_sas', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'river_collinear_sas', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101335, 'source_order': 2101335, 'sampling_weight': 1.0}, {'textbook_example_id': 2101336, 'component_id': 'src_2101336', 'generator_key': 'src_2101336', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'exercise', 'line_type': 'line_angle_pair', 'answer_type': 'solution_set', 'answer_value_type': 'solution_set', 'problem_type_id': 'line_angle_pair', 'checker_key': 'solution_set_checker', 'equivalence_type': 'unordered_solution_set', 'display_order': 2101336, 'source_order': 2101336, 'sampling_weight': 1.0}, {'textbook_example_id': 2101337, 'component_id': 'src_2101337', 'generator_key': 'src_2101337', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'exercise', 'line_type': 'orthogonal_sight_mountain_height', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'orthogonal_sight_mountain_height', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101337, 'source_order': 2101337, 'sampling_weight': 1.0}, {'textbook_example_id': 2101338, 'component_id': 'src_2101338', 'generator_key': 'src_2101338', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'exercise', 'line_type': 'sss_bisector_ratios_and_length', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'sss_bisector_ratios_and_length', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101338, 'source_order': 2101338, 'sampling_weight': 1.0}, {'textbook_example_id': 2101339, 'component_id': 'src_2101339', 'generator_key': 'src_2101339', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'exercise', 'line_type': 'square_and_right_triangle', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'square_and_right_triangle', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101339, 'source_order': 2101339, 'sampling_weight': 1.0}, {'textbook_example_id': 2101340, 'component_id': 'src_2101340', 'generator_key': 'src_2101340', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'exercise', 'line_type': 'cyclic_quad_diagonal', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'cyclic_quad_diagonal', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101340, 'source_order': 2101340, 'sampling_weight': 1.0}, {'textbook_example_id': 2101341, 'component_id': 'src_2101341', 'generator_key': 'src_2101341', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'exercise', 'line_type': 'sss_cosine_and_equal_distance', 'answer_type': 'multi_part', 'answer_value_type': 'multi_part', 'problem_type_id': 'sss_cosine_and_equal_distance', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer', 'display_order': 2101341, 'source_order': 2101341, 'sampling_weight': 1.0}, {'textbook_example_id': 2101342, 'component_id': 'src_2101342', 'generator_key': 'src_2101342', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'exercise', 'line_type': 'clock_diagram_orientation', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'clock_diagram_orientation', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent', 'display_order': 2101342, 'source_order': 2101342, 'sampling_weight': 1.0}]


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
