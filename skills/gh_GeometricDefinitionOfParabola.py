from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_GeometricDefinitionOfParabola'
GENERATOR_KEYS = ['src_2102591', 'src_2102593', 'src_2102592', 'src_2102594', 'src_2102595', 'src_2102596', 'src_2102597', 'src_2102598', 'src_2102599']
GENERATOR_SPECS = [{'textbook_example_id': 2102591, 'component_id': 'src_2102591', 'generator_key': 'src_2102591', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_distance_rank', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 1, 'source_order': 1, 'sampling_weight': 1.0}, {'textbook_example_id': 2102593, 'component_id': 'src_2102593', 'generator_key': 'src_2102593', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_grid_directrix_distance', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 2, 'source_order': 2, 'sampling_weight': 1.0}, {'textbook_example_id': 2102592, 'component_id': 'src_2102592', 'generator_key': 'src_2102592', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_focal_chord_project', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 3, 'source_order': 3, 'sampling_weight': 1.0}, {'textbook_example_id': 2102594, 'component_id': 'src_2102594', 'generator_key': 'src_2102594', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_focal_chord_inverse', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 4, 'source_order': 4, 'sampling_weight': 1.0}, {'textbook_example_id': 2102595, 'component_id': 'src_2102595', 'generator_key': 'src_2102595', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_tf1', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 17, 'source_order': 17, 'sampling_weight': 1.0}, {'textbook_example_id': 2102596, 'component_id': 'src_2102596', 'generator_key': 'src_2102596', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_tf2', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 18, 'source_order': 18, 'sampling_weight': 1.0}, {'textbook_example_id': 2102597, 'component_id': 'src_2102597', 'generator_key': 'src_2102597', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_basic1', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 20, 'source_order': 20, 'sampling_weight': 1.0}, {'textbook_example_id': 2102598, 'component_id': 'src_2102598', 'generator_key': 'src_2102598', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_adv8', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 27, 'source_order': 27, 'sampling_weight': 1.0}, {'textbook_example_id': 2102599, 'component_id': 'src_2102599', 'generator_key': 'src_2102599', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'elective_a2_u05_adv9', 'checker_key': 'elective_a2_u05_verified_answer_checker', 'equivalence_type': 'elective_a2_u05_verified', 'display_order': 28, 'source_order': 28, 'sampling_weight': 1.0}]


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
