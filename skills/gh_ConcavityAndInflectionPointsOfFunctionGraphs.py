from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_ConcavityAndInflectionPointsOfFunctionGraphs'
GENERATOR_KEYS = ['src_2102290', 'src_2102293', 'src_2102291', 'src_2102294', 'src_2102292', 'src_2102295', 'src_2102287', 'src_2102298']
GENERATOR_SPECS = [{'textbook_example_id': 2102290, 'component_id': 'src_2102290', 'generator_key': 'src_2102290', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u04_concavity_intervals', 'checker_key': 'elective_a1_u04_verified_answer_checker', 'equivalence_type': 'elective_a1_u04_verified', 'display_order': 5, 'source_order': 5, 'sampling_weight': 1.0}, {'textbook_example_id': 2102293, 'component_id': 'src_2102293', 'generator_key': 'src_2102293', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u04_concavity_intervals', 'checker_key': 'elective_a1_u04_verified_answer_checker', 'equivalence_type': 'elective_a1_u04_verified', 'display_order': 6, 'source_order': 6, 'sampling_weight': 1.0}, {'textbook_example_id': 2102291, 'component_id': 'src_2102291', 'generator_key': 'src_2102291', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u04_concavity_and_inflection', 'checker_key': 'elective_a1_u04_verified_answer_checker', 'equivalence_type': 'elective_a1_u04_verified', 'display_order': 7, 'source_order': 7, 'sampling_weight': 1.0}, {'textbook_example_id': 2102294, 'component_id': 'src_2102294', 'generator_key': 'src_2102294', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u04_concavity_and_inflection', 'checker_key': 'elective_a1_u04_verified_answer_checker', 'equivalence_type': 'elective_a1_u04_verified', 'display_order': 8, 'source_order': 8, 'sampling_weight': 1.0}, {'textbook_example_id': 2102292, 'component_id': 'src_2102292', 'generator_key': 'src_2102292', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u04_inflection_coefficients', 'checker_key': 'elective_a1_u04_verified_answer_checker', 'equivalence_type': 'elective_a1_u04_verified', 'display_order': 9, 'source_order': 9, 'sampling_weight': 1.0}, {'textbook_example_id': 2102295, 'component_id': 'src_2102295', 'generator_key': 'src_2102295', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u04_inflection_coefficients', 'checker_key': 'elective_a1_u04_verified_answer_checker', 'equivalence_type': 'elective_a1_u04_verified', 'display_order': 10, 'source_order': 10, 'sampling_weight': 1.0}, {'textbook_example_id': 2102287, 'component_id': 'src_2102287', 'generator_key': 'src_2102287', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u04_tf1', 'checker_key': 'elective_a1_u04_verified_answer_checker', 'equivalence_type': 'elective_a1_u04_verified', 'display_order': 34, 'source_order': 34, 'sampling_weight': 1.0}, {'textbook_example_id': 2102298, 'component_id': 'src_2102298', 'generator_key': 'src_2102298', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u04_basic3', 'checker_key': 'elective_a1_u04_verified_answer_checker', 'equivalence_type': 'elective_a1_u04_verified', 'display_order': 41, 'source_order': 41, 'sampling_weight': 1.0}]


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
