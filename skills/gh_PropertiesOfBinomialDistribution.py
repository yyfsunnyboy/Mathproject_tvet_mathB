from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_PropertiesOfBinomialDistribution'
GENERATOR_KEYS = ['src_2102469', 'src_2102471', 'src_2102470', 'src_2102472', 'src_2102483', 'src_2102473', 'src_2102474', 'src_2102475']
GENERATOR_SPECS = [{'textbook_example_id': 2102469, 'component_id': 'src_2102469', 'generator_key': 'src_2102469', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u02_single_trial_binomial_moments', 'checker_key': 'elective_a2_u02_verified_answer_checker', 'equivalence_type': 'elective_a2_u02_verified', 'display_order': 7, 'source_order': 7, 'sampling_weight': 1.0}, {'textbook_example_id': 2102471, 'component_id': 'src_2102471', 'generator_key': 'src_2102471', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u02_single_trial_binomial_moments', 'checker_key': 'elective_a2_u02_verified_answer_checker', 'equivalence_type': 'elective_a2_u02_verified', 'display_order': 8, 'source_order': 8, 'sampling_weight': 1.0}, {'textbook_example_id': 2102470, 'component_id': 'src_2102470', 'generator_key': 'src_2102470', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u02_two_coin_joint_moments', 'checker_key': 'elective_a2_u02_verified_answer_checker', 'equivalence_type': 'elective_a2_u02_verified', 'display_order': 9, 'source_order': 9, 'sampling_weight': 1.0}, {'textbook_example_id': 2102472, 'component_id': 'src_2102472', 'generator_key': 'src_2102472', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u02_two_dice_equal_moments', 'checker_key': 'elective_a2_u02_verified_answer_checker', 'equivalence_type': 'elective_a2_u02_verified', 'display_order': 10, 'source_order': 10, 'sampling_weight': 1.0}, {'textbook_example_id': 2102483, 'component_id': 'src_2102483', 'generator_key': 'src_2102483', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u02_inverse_trial_count', 'checker_key': 'elective_a2_u02_verified_answer_checker', 'equivalence_type': 'elective_a2_u02_verified', 'display_order': 16, 'source_order': 16, 'sampling_weight': 1.0}, {'textbook_example_id': 2102473, 'component_id': 'src_2102473', 'generator_key': 'src_2102473', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u02_basic4', 'checker_key': 'elective_a2_u02_verified_answer_checker', 'equivalence_type': 'elective_a2_u02_verified', 'display_order': 25, 'source_order': 25, 'sampling_weight': 1.0}, {'textbook_example_id': 2102474, 'component_id': 'src_2102474', 'generator_key': 'src_2102474', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u02_basic5', 'checker_key': 'elective_a2_u02_verified_answer_checker', 'equivalence_type': 'elective_a2_u02_verified', 'display_order': 26, 'source_order': 26, 'sampling_weight': 1.0}, {'textbook_example_id': 2102475, 'component_id': 'src_2102475', 'generator_key': 'src_2102475', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u02_adv10', 'checker_key': 'elective_a2_u02_verified_answer_checker', 'equivalence_type': 'elective_a2_u02_verified', 'display_order': 31, 'source_order': 31, 'sampling_weight': 1.0}]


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
