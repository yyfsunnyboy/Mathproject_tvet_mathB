from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_ComplexPlane'
GENERATOR_KEYS = ['src_2102543', 'src_2102546', 'src_2102544', 'src_2102547', 'src_2102545', 'src_2102548', 'src_2102549', 'src_2102550', 'src_2102551', 'src_2102552', 'src_2102553']
GENERATOR_SPECS = [{'textbook_example_id': 2102543, 'component_id': 'src_2102543', 'generator_key': 'src_2102543', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u04_complex_plane_draw_self_study', 'checker_key': 'elective_a2_u04_verified_answer_checker', 'equivalence_type': 'elective_a2_u04_verified', 'display_order': 1, 'source_order': 1, 'sampling_weight': 1.0}, {'textbook_example_id': 2102546, 'component_id': 'src_2102546', 'generator_key': 'src_2102546', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u04_complex_plane_read_graph', 'checker_key': 'elective_a2_u04_verified_answer_checker', 'equivalence_type': 'elective_a2_u04_verified', 'display_order': 2, 'source_order': 2, 'sampling_weight': 1.0}, {'textbook_example_id': 2102544, 'component_id': 'src_2102544', 'generator_key': 'src_2102544', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u04_complex_modulus_distance', 'checker_key': 'elective_a2_u04_verified_answer_checker', 'equivalence_type': 'elective_a2_u04_verified', 'display_order': 3, 'source_order': 3, 'sampling_weight': 1.0}, {'textbook_example_id': 2102547, 'component_id': 'src_2102547', 'generator_key': 'src_2102547', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u04_conjugate_modulus', 'checker_key': 'elective_a2_u04_verified_answer_checker', 'equivalence_type': 'elective_a2_u04_verified', 'display_order': 4, 'source_order': 4, 'sampling_weight': 1.0}, {'textbook_example_id': 2102545, 'component_id': 'src_2102545', 'generator_key': 'src_2102545', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u04_complex_locus_bisector', 'checker_key': 'elective_a2_u04_verified_answer_checker', 'equivalence_type': 'elective_a2_u04_verified', 'display_order': 5, 'source_order': 5, 'sampling_weight': 1.0}, {'textbook_example_id': 2102548, 'component_id': 'src_2102548', 'generator_key': 'src_2102548', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u04_complex_locus_circle', 'checker_key': 'elective_a2_u04_verified_answer_checker', 'equivalence_type': 'elective_a2_u04_verified', 'display_order': 6, 'source_order': 6, 'sampling_weight': 1.0}, {'textbook_example_id': 2102549, 'component_id': 'src_2102549', 'generator_key': 'src_2102549', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u04_tf1', 'checker_key': 'elective_a2_u04_verified_answer_checker', 'equivalence_type': 'elective_a2_u04_verified', 'display_order': 30, 'source_order': 30, 'sampling_weight': 1.0}, {'textbook_example_id': 2102550, 'component_id': 'src_2102550', 'generator_key': 'src_2102550', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u04_tf2', 'checker_key': 'elective_a2_u04_verified_answer_checker', 'equivalence_type': 'elective_a2_u04_verified', 'display_order': 31, 'source_order': 31, 'sampling_weight': 1.0}, {'textbook_example_id': 2102551, 'component_id': 'src_2102551', 'generator_key': 'src_2102551', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u04_basic1', 'checker_key': 'elective_a2_u04_verified_answer_checker', 'equivalence_type': 'elective_a2_u04_verified', 'display_order': 35, 'source_order': 35, 'sampling_weight': 1.0}, {'textbook_example_id': 2102552, 'component_id': 'src_2102552', 'generator_key': 'src_2102552', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u04_basic2', 'checker_key': 'elective_a2_u04_verified_answer_checker', 'equivalence_type': 'elective_a2_u04_verified', 'display_order': 36, 'source_order': 36, 'sampling_weight': 1.0}, {'textbook_example_id': 2102553, 'component_id': 'src_2102553', 'generator_key': 'src_2102553', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u04_adv11', 'checker_key': 'elective_a2_u04_verified_answer_checker', 'equivalence_type': 'elective_a2_u04_verified', 'display_order': 45, 'source_order': 45, 'sampling_weight': 1.0}]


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
