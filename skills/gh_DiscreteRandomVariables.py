from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_DiscreteRandomVariables'
GENERATOR_KEYS = ['src_2102426', 'src_2102429', 'src_2102427', 'src_2102430', 'src_2102428', 'src_2102431', 'src_2102432', 'src_2102433', 'src_2102434', 'src_2102435', 'src_2102436']
GENERATOR_SPECS = [{'textbook_example_id': 2102426, 'component_id': 'src_2102426', 'generator_key': 'src_2102426', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u01_support_without_replacement', 'checker_key': 'elective_a2_u01_verified_answer_checker', 'equivalence_type': 'elective_a2_u01_verified', 'display_order': 1, 'source_order': 1, 'sampling_weight': 1.0}, {'textbook_example_id': 2102429, 'component_id': 'src_2102429', 'generator_key': 'src_2102429', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u01_support_card_rank', 'checker_key': 'elective_a2_u01_verified_answer_checker', 'equivalence_type': 'elective_a2_u01_verified', 'display_order': 2, 'source_order': 2, 'sampling_weight': 1.0}, {'textbook_example_id': 2102427, 'component_id': 'src_2102427', 'generator_key': 'src_2102427', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u01_coin_count_probability', 'checker_key': 'elective_a2_u01_verified_answer_checker', 'equivalence_type': 'elective_a2_u01_verified', 'display_order': 3, 'source_order': 3, 'sampling_weight': 1.0}, {'textbook_example_id': 2102430, 'component_id': 'src_2102430', 'generator_key': 'src_2102430', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u01_coin_count_probability', 'checker_key': 'elective_a2_u01_verified_answer_checker', 'equivalence_type': 'elective_a2_u01_verified', 'display_order': 4, 'source_order': 4, 'sampling_weight': 1.0}, {'textbook_example_id': 2102428, 'component_id': 'src_2102428', 'generator_key': 'src_2102428', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u01_stop_without_replacement', 'checker_key': 'elective_a2_u01_verified_answer_checker', 'equivalence_type': 'elective_a2_u01_verified', 'display_order': 5, 'source_order': 5, 'sampling_weight': 1.0}, {'textbook_example_id': 2102431, 'component_id': 'src_2102431', 'generator_key': 'src_2102431', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u01_absolute_difference_distribution', 'checker_key': 'elective_a2_u01_verified_answer_checker', 'equivalence_type': 'elective_a2_u01_verified', 'display_order': 6, 'source_order': 6, 'sampling_weight': 1.0}, {'textbook_example_id': 2102432, 'component_id': 'src_2102432', 'generator_key': 'src_2102432', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u01_tf1', 'checker_key': 'elective_a2_u01_verified_answer_checker', 'equivalence_type': 'elective_a2_u01_verified', 'display_order': 17, 'source_order': 17, 'sampling_weight': 1.0}, {'textbook_example_id': 2102433, 'component_id': 'src_2102433', 'generator_key': 'src_2102433', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u01_tf2', 'checker_key': 'elective_a2_u01_verified_answer_checker', 'equivalence_type': 'elective_a2_u01_verified', 'display_order': 18, 'source_order': 18, 'sampling_weight': 1.0}, {'textbook_example_id': 2102434, 'component_id': 'src_2102434', 'generator_key': 'src_2102434', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u01_basic1', 'checker_key': 'elective_a2_u01_verified_answer_checker', 'equivalence_type': 'elective_a2_u01_verified', 'display_order': 20, 'source_order': 20, 'sampling_weight': 1.0}, {'textbook_example_id': 2102435, 'component_id': 'src_2102435', 'generator_key': 'src_2102435', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u01_basic2', 'checker_key': 'elective_a2_u01_verified_answer_checker', 'equivalence_type': 'elective_a2_u01_verified', 'display_order': 21, 'source_order': 21, 'sampling_weight': 1.0}, {'textbook_example_id': 2102436, 'component_id': 'src_2102436', 'generator_key': 'src_2102436', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u01_basic3', 'checker_key': 'elective_a2_u01_verified_answer_checker', 'equivalence_type': 'elective_a2_u01_verified', 'display_order': 22, 'source_order': 22, 'sampling_weight': 1.0}]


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
