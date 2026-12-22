from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_BinomialDistribution'
GENERATOR_KEYS = ['src_2102456', 'src_2102459', 'src_2102457', 'src_2102460', 'src_2102458', 'src_2102461', 'src_2102462', 'src_2102463', 'src_2102464', 'src_2102465', 'src_2102466', 'src_2102467', 'src_2102468']
GENERATOR_SPECS = [{'textbook_example_id': 2102456, 'component_id': 'src_2102456', 'generator_key': 'src_2102456', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u02_exact_binomial_events', 'checker_key': 'elective_a2_u02_verified_answer_checker', 'equivalence_type': 'elective_a2_u02_verified', 'display_order': 1, 'source_order': 1, 'sampling_weight': 1.0}, {'textbook_example_id': 2102459, 'component_id': 'src_2102459', 'generator_key': 'src_2102459', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u02_exact_binomial_events', 'checker_key': 'elective_a2_u02_verified_answer_checker', 'equivalence_type': 'elective_a2_u02_verified', 'display_order': 2, 'source_order': 2, 'sampling_weight': 1.0}, {'textbook_example_id': 2102457, 'component_id': 'src_2102457', 'generator_key': 'src_2102457', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u02_binomial_distribution_table', 'checker_key': 'elective_a2_u02_verified_answer_checker', 'equivalence_type': 'elective_a2_u02_verified', 'display_order': 3, 'source_order': 3, 'sampling_weight': 1.0}, {'textbook_example_id': 2102460, 'component_id': 'src_2102460', 'generator_key': 'src_2102460', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u02_binomial_upper_tail', 'checker_key': 'elective_a2_u02_verified_answer_checker', 'equivalence_type': 'elective_a2_u02_verified', 'display_order': 4, 'source_order': 4, 'sampling_weight': 1.0}, {'textbook_example_id': 2102458, 'component_id': 'src_2102458', 'generator_key': 'src_2102458', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u02_galton_board', 'checker_key': 'elective_a2_u02_verified_answer_checker', 'equivalence_type': 'elective_a2_u02_verified', 'display_order': 5, 'source_order': 5, 'sampling_weight': 1.0}, {'textbook_example_id': 2102461, 'component_id': 'src_2102461', 'generator_key': 'src_2102461', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u02_inheritance_binomial', 'checker_key': 'elective_a2_u02_verified_answer_checker', 'equivalence_type': 'elective_a2_u02_verified', 'display_order': 6, 'source_order': 6, 'sampling_weight': 1.0}, {'textbook_example_id': 2102462, 'component_id': 'src_2102462', 'generator_key': 'src_2102462', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u02_tf1', 'checker_key': 'elective_a2_u02_verified_answer_checker', 'equivalence_type': 'elective_a2_u02_verified', 'display_order': 19, 'source_order': 19, 'sampling_weight': 1.0}, {'textbook_example_id': 2102463, 'component_id': 'src_2102463', 'generator_key': 'src_2102463', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u02_tf2', 'checker_key': 'elective_a2_u02_verified_answer_checker', 'equivalence_type': 'elective_a2_u02_verified', 'display_order': 20, 'source_order': 20, 'sampling_weight': 1.0}, {'textbook_example_id': 2102464, 'component_id': 'src_2102464', 'generator_key': 'src_2102464', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u02_basic1', 'checker_key': 'elective_a2_u02_verified_answer_checker', 'equivalence_type': 'elective_a2_u02_verified', 'display_order': 22, 'source_order': 22, 'sampling_weight': 1.0}, {'textbook_example_id': 2102465, 'component_id': 'src_2102465', 'generator_key': 'src_2102465', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u02_basic2', 'checker_key': 'elective_a2_u02_verified_answer_checker', 'equivalence_type': 'elective_a2_u02_verified', 'display_order': 23, 'source_order': 23, 'sampling_weight': 1.0}, {'textbook_example_id': 2102466, 'component_id': 'src_2102466', 'generator_key': 'src_2102466', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u02_basic3', 'checker_key': 'elective_a2_u02_verified_answer_checker', 'equivalence_type': 'elective_a2_u02_verified', 'display_order': 24, 'source_order': 24, 'sampling_weight': 1.0}, {'textbook_example_id': 2102467, 'component_id': 'src_2102467', 'generator_key': 'src_2102467', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u02_adv8', 'checker_key': 'elective_a2_u02_verified_answer_checker', 'equivalence_type': 'elective_a2_u02_verified', 'display_order': 29, 'source_order': 29, 'sampling_weight': 1.0}, {'textbook_example_id': 2102468, 'component_id': 'src_2102468', 'generator_key': 'src_2102468', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u02_adv9', 'checker_key': 'elective_a2_u02_verified_answer_checker', 'equivalence_type': 'elective_a2_u02_verified', 'display_order': 30, 'source_order': 30, 'sampling_weight': 1.0}]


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
