from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_GeneralizedAngle'
GENERATOR_KEYS = ['src_2101247', 'src_2101249', 'src_2101250', 'src_2101251', 'src_2101252', 'src_2101253', 'src_2101254', 'src_2101256', 'src_2101258', 'src_2101246']
GENERATOR_SPECS = [{'textbook_example_id': 2101247, 'component_id': 'src_2101247', 'generator_key': 'src_2101247', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'robot_heading_and_two_movements', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'robot_heading_and_two_movements', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101247, 'source_order': 2101247, 'sampling_weight': 10.0}, {'textbook_example_id': 2101249, 'component_id': 'src_2101249', 'generator_key': 'src_2101249', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'coterminal_selection', 'answer_type': 'solution_set', 'answer_value_type': 'solution_set', 'problem_type_id': 'coterminal_selection', 'checker_key': 'solution_set_checker', 'equivalence_type': None, 'display_order': 2101249, 'source_order': 2101249, 'sampling_weight': 10.0}, {'textbook_example_id': 2101250, 'component_id': 'src_2101250', 'generator_key': 'src_2101250', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'quadrant_of_angles', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'quadrant_of_angles', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101250, 'source_order': 2101250, 'sampling_weight': 10.0}, {'textbook_example_id': 2101251, 'component_id': 'src_2101251', 'generator_key': 'src_2101251', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'quiz', 'line_type': 'robot_same_command', 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'robot_same_command', 'checker_key': 'choice_label_checker', 'equivalence_type': None, 'display_order': 2101251, 'source_order': 2101251, 'sampling_weight': 10.0}, {'textbook_example_id': 2101252, 'component_id': 'src_2101252', 'generator_key': 'src_2101252', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'example', 'line_type': 'coterminal_true_false', 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'coterminal_true_false', 'checker_key': 'choice_label_checker', 'equivalence_type': None, 'display_order': 2101252, 'source_order': 2101252, 'sampling_weight': 10.0}, {'textbook_example_id': 2101253, 'component_id': 'src_2101253', 'generator_key': 'src_2101253', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'example', 'line_type': 'quadrant_statement', 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'quadrant_statement', 'checker_key': 'choice_label_checker', 'equivalence_type': None, 'display_order': 2101253, 'source_order': 2101253, 'sampling_weight': 10.0}, {'textbook_example_id': 2101254, 'component_id': 'src_2101254', 'generator_key': 'src_2101254', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'example', 'line_type': 'quadrant_from_signs_statement', 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'quadrant_from_signs_statement', 'checker_key': 'choice_label_checker', 'equivalence_type': None, 'display_order': 2101254, 'source_order': 2101254, 'sampling_weight': 10.0}, {'textbook_example_id': 2101256, 'component_id': 'src_2101256', 'generator_key': 'src_2101256', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'positive_trig_selection', 'answer_type': 'solution_set', 'answer_value_type': 'solution_set', 'problem_type_id': 'positive_trig_selection', 'checker_key': 'solution_set_checker', 'equivalence_type': None, 'display_order': 2101256, 'source_order': 2101256, 'sampling_weight': 10.0}, {'textbook_example_id': 2101258, 'component_id': 'src_2101258', 'generator_key': 'src_2101258', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'half_angle_quadrant_set', 'answer_type': 'solution_set', 'answer_value_type': 'solution_set', 'problem_type_id': 'half_angle_quadrant_set', 'checker_key': 'solution_set_checker', 'equivalence_type': None, 'display_order': 2101258, 'source_order': 2101258, 'sampling_weight': 10.0}, {'textbook_example_id': 2101246, 'component_id': 'src_2101246', 'generator_key': 'src_2101246', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'signed_arc_diagram_read', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'signed_arc_diagram_read', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 2101246, 'source_order': 2101246, 'sampling_weight': 10.0}]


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
