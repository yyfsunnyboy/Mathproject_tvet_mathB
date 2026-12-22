from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_ParabolaEquationWithVertexAtOrigin'
GENERATOR_KEYS = ['src_2102600', 'src_2102602', 'src_2102601', 'src_2102603', 'src_2102604', 'src_2102605', 'src_2102606']
GENERATOR_SPECS = [{'textbook_example_id': 2102600, 'component_id': 'src_2102600', 'generator_key': 'src_2102600', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_origin_from_vertex_focus', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 5, 'source_order': 5, 'sampling_weight': 1.0}, {'textbook_example_id': 2102602, 'component_id': 'src_2102602', 'generator_key': 'src_2102602', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_origin_from_vertex_directrix', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 6, 'source_order': 6, 'sampling_weight': 1.0}, {'textbook_example_id': 2102601, 'component_id': 'src_2102601', 'generator_key': 'src_2102601', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_origin_read_elements', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 7, 'source_order': 7, 'sampling_weight': 1.0}, {'textbook_example_id': 2102603, 'component_id': 'src_2102603', 'generator_key': 'src_2102603', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_origin_read_elements', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 8, 'source_order': 8, 'sampling_weight': 1.0}, {'textbook_example_id': 2102604, 'component_id': 'src_2102604', 'generator_key': 'src_2102604', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_basic2', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 21, 'source_order': 21, 'sampling_weight': 1.0}, {'textbook_example_id': 2102605, 'component_id': 'src_2102605', 'generator_key': 'src_2102605', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_basic3', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 22, 'source_order': 22, 'sampling_weight': 1.0}, {'textbook_example_id': 2102606, 'component_id': 'src_2102606', 'generator_key': 'src_2102606', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_adv10', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 29, 'source_order': 29, 'sampling_weight': 1.0}]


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
