from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_NthRootsOfComplexNumbers'
GENERATOR_KEYS = ['src_2102583', 'src_2102585', 'src_2102584', 'src_2102586', 'src_2102587', 'src_2102588', 'src_2102589', 'src_2102590']
GENERATOR_SPECS = [{'textbook_example_id': 2102583, 'component_id': 'src_2102583', 'generator_key': 'src_2102583', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u04_unit_root_plot', 'checker_key': 'elective_a2_u04_verified_answer_checker', 'equivalence_type': 'elective_a2_u04_verified', 'display_order': 26, 'source_order': 26, 'sampling_weight': 1.0}, {'textbook_example_id': 2102585, 'component_id': 'src_2102585', 'generator_key': 'src_2102585', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u04_unit_roots_excluding_one', 'checker_key': 'elective_a2_u04_verified_answer_checker', 'equivalence_type': 'elective_a2_u04_verified', 'display_order': 27, 'source_order': 27, 'sampling_weight': 1.0}, {'textbook_example_id': 2102584, 'component_id': 'src_2102584', 'generator_key': 'src_2102584', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u04_general_complex_roots_plot', 'checker_key': 'elective_a2_u04_verified_answer_checker', 'equivalence_type': 'elective_a2_u04_verified', 'display_order': 28, 'source_order': 28, 'sampling_weight': 1.0}, {'textbook_example_id': 2102586, 'component_id': 'src_2102586', 'generator_key': 'src_2102586', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u04_complex_roots_triangle_area', 'checker_key': 'elective_a2_u04_verified_answer_checker', 'equivalence_type': 'elective_a2_u04_verified', 'display_order': 29, 'source_order': 29, 'sampling_weight': 1.0}, {'textbook_example_id': 2102587, 'component_id': 'src_2102587', 'generator_key': 'src_2102587', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u04_tf5', 'checker_key': 'elective_a2_u04_verified_answer_checker', 'equivalence_type': 'elective_a2_u04_verified', 'display_order': 34, 'source_order': 34, 'sampling_weight': 1.0}, {'textbook_example_id': 2102588, 'component_id': 'src_2102588', 'generator_key': 'src_2102588', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u04_basic9', 'checker_key': 'elective_a2_u04_verified_answer_checker', 'equivalence_type': 'elective_a2_u04_verified', 'display_order': 43, 'source_order': 43, 'sampling_weight': 1.0}, {'textbook_example_id': 2102589, 'component_id': 'src_2102589', 'generator_key': 'src_2102589', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u04_basic10', 'checker_key': 'elective_a2_u04_verified_answer_checker', 'equivalence_type': 'elective_a2_u04_verified', 'display_order': 44, 'source_order': 44, 'sampling_weight': 1.0}, {'textbook_example_id': 2102590, 'component_id': 'src_2102590', 'generator_key': 'src_2102590', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u04_adv14', 'checker_key': 'elective_a2_u04_verified_answer_checker', 'equivalence_type': 'elective_a2_u04_verified', 'display_order': 48, 'source_order': 48, 'sampling_weight': 1.0}]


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
