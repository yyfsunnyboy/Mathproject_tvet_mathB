from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_VolumeOfSolids'
GENERATOR_KEYS = ['src_2102412', 'src_2102417', 'src_2102418', 'src_2102413', 'src_2102419', 'src_2102414', 'src_2102420', 'src_2102415', 'src_2102421', 'src_2102416', 'src_2102422', 'src_2102401', 'src_2102402', 'src_2102423', 'src_2102424', 'src_2102425']
GENERATOR_SPECS = [{'textbook_example_id': 2102412, 'component_id': 'src_2102412', 'generator_key': 'src_2102412', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u06_right_triangle_cross_section', 'checker_key': 'elective_a1_u06_verified_answer_checker', 'equivalence_type': 'elective_a1_u06_verified', 'display_order': 9, 'source_order': 9, 'sampling_weight': 1.0}, {'textbook_example_id': 2102417, 'component_id': 'src_2102417', 'generator_key': 'src_2102417', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u06_equilateral_cross_section', 'checker_key': 'elective_a1_u06_verified_answer_checker', 'equivalence_type': 'elective_a1_u06_verified', 'display_order': 10, 'source_order': 10, 'sampling_weight': 1.0}, {'textbook_example_id': 2102418, 'component_id': 'src_2102418', 'generator_key': 'src_2102418', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u06_octahedron_volume', 'checker_key': 'elective_a1_u06_verified_answer_checker', 'equivalence_type': 'elective_a1_u06_verified', 'display_order': 11, 'source_order': 11, 'sampling_weight': 1.0}, {'textbook_example_id': 2102413, 'component_id': 'src_2102413', 'generator_key': 'src_2102413', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u06_disk_volume', 'checker_key': 'elective_a1_u06_verified_answer_checker', 'equivalence_type': 'elective_a1_u06_verified', 'display_order': 12, 'source_order': 12, 'sampling_weight': 1.0}, {'textbook_example_id': 2102419, 'component_id': 'src_2102419', 'generator_key': 'src_2102419', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u06_disk_volume', 'checker_key': 'elective_a1_u06_verified_answer_checker', 'equivalence_type': 'elective_a1_u06_verified', 'display_order': 13, 'source_order': 13, 'sampling_weight': 1.0}, {'textbook_example_id': 2102414, 'component_id': 'src_2102414', 'generator_key': 'src_2102414', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u06_sphere_cone_proof', 'checker_key': 'elective_a1_u06_verified_answer_checker', 'equivalence_type': 'elective_a1_u06_verified', 'display_order': 14, 'source_order': 14, 'sampling_weight': 1.0}, {'textbook_example_id': 2102420, 'component_id': 'src_2102420', 'generator_key': 'src_2102420', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u06_sphere_cone_proof', 'checker_key': 'elective_a1_u06_verified_answer_checker', 'equivalence_type': 'elective_a1_u06_verified', 'display_order': 15, 'source_order': 15, 'sampling_weight': 1.0}, {'textbook_example_id': 2102415, 'component_id': 'src_2102415', 'generator_key': 'src_2102415', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u06_washer_volume', 'checker_key': 'elective_a1_u06_verified_answer_checker', 'equivalence_type': 'elective_a1_u06_verified', 'display_order': 16, 'source_order': 16, 'sampling_weight': 1.0}, {'textbook_example_id': 2102421, 'component_id': 'src_2102421', 'generator_key': 'src_2102421', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u06_washer_volume', 'checker_key': 'elective_a1_u06_verified_answer_checker', 'equivalence_type': 'elective_a1_u06_verified', 'display_order': 17, 'source_order': 17, 'sampling_weight': 1.0}, {'textbook_example_id': 2102416, 'component_id': 'src_2102416', 'generator_key': 'src_2102416', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u06_torus_volume', 'checker_key': 'elective_a1_u06_verified_answer_checker', 'equivalence_type': 'elective_a1_u06_verified', 'display_order': 18, 'source_order': 18, 'sampling_weight': 1.0}, {'textbook_example_id': 2102422, 'component_id': 'src_2102422', 'generator_key': 'src_2102422', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u06_semicircle_disk_volume', 'checker_key': 'elective_a1_u06_verified_answer_checker', 'equivalence_type': 'elective_a1_u06_verified', 'display_order': 19, 'source_order': 19, 'sampling_weight': 1.0}, {'textbook_example_id': 2102401, 'component_id': 'src_2102401', 'generator_key': 'src_2102401', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u06_tf4', 'checker_key': 'elective_a1_u06_verified_answer_checker', 'equivalence_type': 'elective_a1_u06_verified', 'display_order': 23, 'source_order': 23, 'sampling_weight': 1.0}, {'textbook_example_id': 2102402, 'component_id': 'src_2102402', 'generator_key': 'src_2102402', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u06_tf5', 'checker_key': 'elective_a1_u06_verified_answer_checker', 'equivalence_type': 'elective_a1_u06_verified', 'display_order': 24, 'source_order': 24, 'sampling_weight': 1.0}, {'textbook_example_id': 2102423, 'component_id': 'src_2102423', 'generator_key': 'src_2102423', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u06_basic5', 'checker_key': 'elective_a1_u06_verified_answer_checker', 'equivalence_type': 'elective_a1_u06_verified', 'display_order': 29, 'source_order': 29, 'sampling_weight': 1.0}, {'textbook_example_id': 2102424, 'component_id': 'src_2102424', 'generator_key': 'src_2102424', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u06_basic6', 'checker_key': 'elective_a1_u06_verified_answer_checker', 'equivalence_type': 'elective_a1_u06_verified', 'display_order': 30, 'source_order': 30, 'sampling_weight': 1.0}, {'textbook_example_id': 2102425, 'component_id': 'src_2102425', 'generator_key': 'src_2102425', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a1_u06_adv11', 'checker_key': 'elective_a1_u06_verified_answer_checker', 'equivalence_type': 'elective_a1_u06_verified', 'display_order': 35, 'source_order': 35, 'sampling_weight': 1.0}]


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
