from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_ConditionalProbability'
GENERATOR_KEYS = ['src_2101955', 'src_2101960', 'src_2101956', 'src_2101961', 'src_2101957', 'src_2101962', 'src_2101958', 'src_2101963', 'src_2101959', 'src_2101964', 'src_2101965', 'src_2101966', 'src_2101967', 'src_2101968', 'src_2101969', 'src_2101970']
GENERATOR_SPECS = [{'textbook_example_id': 2101955, 'component_id': 'src_2101955', 'generator_key': 'src_2101955', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u07_conditional_probability_from_dice_events', 'checker_key': 'math4a_u07_verified_answer_checker', 'equivalence_type': 'math4a_u07_verified', 'display_order': 1, 'source_order': 1, 'sampling_weight': 1.0}, {'textbook_example_id': 2101960, 'component_id': 'src_2101960', 'generator_key': 'src_2101960', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u07_conditional_probability_from_card_suit', 'checker_key': 'math4a_u07_verified_answer_checker', 'equivalence_type': 'math4a_u07_verified', 'display_order': 2, 'source_order': 2, 'sampling_weight': 1.0}, {'textbook_example_id': 2101956, 'component_id': 'src_2101956', 'generator_key': 'src_2101956', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u07_two_conditional_probabilities_from_counts', 'checker_key': 'math4a_u07_verified_answer_checker', 'equivalence_type': 'math4a_u07_verified', 'display_order': 3, 'source_order': 3, 'sampling_weight': 1.0}, {'textbook_example_id': 2101961, 'component_id': 'src_2101961', 'generator_key': 'src_2101961', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u07_two_conditional_probabilities_from_order_counts', 'checker_key': 'math4a_u07_verified_answer_checker', 'equivalence_type': 'math4a_u07_verified', 'display_order': 4, 'source_order': 4, 'sampling_weight': 1.0}, {'textbook_example_id': 2101957, 'component_id': 'src_2101957', 'generator_key': 'src_2101957', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u07_conditional_probability_with_complement_percentages', 'checker_key': 'math4a_u07_verified_answer_checker', 'equivalence_type': 'math4a_u07_verified', 'display_order': 5, 'source_order': 5, 'sampling_weight': 1.0}, {'textbook_example_id': 2101962, 'component_id': 'src_2101962', 'generator_key': 'src_2101962', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u07_conditional_probability_with_complement_fractions', 'checker_key': 'math4a_u07_verified_answer_checker', 'equivalence_type': 'math4a_u07_verified', 'display_order': 6, 'source_order': 6, 'sampling_weight': 1.0}, {'textbook_example_id': 2101958, 'component_id': 'src_2101958', 'generator_key': 'src_2101958', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u07_sequential_draws_without_replacement', 'checker_key': 'math4a_u07_verified_answer_checker', 'equivalence_type': 'math4a_u07_verified', 'display_order': 7, 'source_order': 7, 'sampling_weight': 1.0}, {'textbook_example_id': 2101963, 'component_id': 'src_2101963', 'generator_key': 'src_2101963', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u07_figure_sequential_prize_draws', 'checker_key': 'math4a_u07_verified_answer_checker', 'equivalence_type': 'math4a_u07_verified', 'display_order': 8, 'source_order': 8, 'sampling_weight': 1.0}, {'textbook_example_id': 2101959, 'component_id': 'src_2101959', 'generator_key': 'src_2101959', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u07_contingency_table_count_and_conditional_probability', 'checker_key': 'math4a_u07_verified_answer_checker', 'equivalence_type': 'math4a_u07_verified', 'display_order': 9, 'source_order': 9, 'sampling_weight': 1.0}, {'textbook_example_id': 2101964, 'component_id': 'src_2101964', 'generator_key': 'src_2101964', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u07_contingency_table_negative_conditional_probability', 'checker_key': 'math4a_u07_verified_answer_checker', 'equivalence_type': 'math4a_u07_verified', 'display_order': 10, 'source_order': 10, 'sampling_weight': 1.0}, {'textbook_example_id': 2101965, 'component_id': 'src_2101965', 'generator_key': 'src_2101965', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u07_assessment_conditional_probability_symmetry_statement', 'checker_key': 'math4a_u07_verified_answer_checker', 'equivalence_type': 'math4a_u07_verified', 'display_order': 28, 'source_order': 28, 'sampling_weight': 1.0}, {'textbook_example_id': 2101966, 'component_id': 'src_2101966', 'generator_key': 'src_2101966', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u07_assessment_intersection_product_statement', 'checker_key': 'math4a_u07_verified_answer_checker', 'equivalence_type': 'math4a_u07_verified', 'display_order': 29, 'source_order': 29, 'sampling_weight': 1.0}, {'textbook_example_id': 2101967, 'component_id': 'src_2101967', 'generator_key': 'src_2101967', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u07_assessment_conditional_probability_two_dice', 'checker_key': 'math4a_u07_verified_answer_checker', 'equivalence_type': 'math4a_u07_verified', 'display_order': 32, 'source_order': 32, 'sampling_weight': 1.0}, {'textbook_example_id': 2101968, 'component_id': 'src_2101968', 'generator_key': 'src_2101968', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u07_assessment_two_conditional_probabilities_from_fractions', 'checker_key': 'math4a_u07_verified_answer_checker', 'equivalence_type': 'math4a_u07_verified', 'display_order': 33, 'source_order': 33, 'sampling_weight': 1.0}, {'textbook_example_id': 2101969, 'component_id': 'src_2101969', 'generator_key': 'src_2101969', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u07_assessment_conditional_probabilities_with_complements', 'checker_key': 'math4a_u07_verified_answer_checker', 'equivalence_type': 'math4a_u07_verified', 'display_order': 34, 'source_order': 34, 'sampling_weight': 1.0}, {'textbook_example_id': 2101970, 'component_id': 'src_2101970', 'generator_key': 'src_2101970', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm4a_u07_assessment_bag_transfer_probability', 'checker_key': 'math4a_u07_verified_answer_checker', 'equivalence_type': 'math4a_u07_verified', 'display_order': 35, 'source_order': 35, 'sampling_weight': 1.0}]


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
