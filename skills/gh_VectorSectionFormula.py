from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_VectorSectionFormula'
GENERATOR_KEYS = ['src_2101618', 'src_2101630', 'src_2101619', 'src_2101631', 'src_2101620', 'src_2101632', 'src_2101621', 'src_2101634', 'src_2101608', 'src_2101638', 'src_2101641', 'src_2101642', 'src_2101643', 'src_2101646', 'src_2101647']
GENERATOR_SPECS = [{'textbook_example_id': 2101618, 'component_id': 'src_2101618', 'generator_key': 'src_2101618', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101618', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 26, 'source_order': 26, 'sampling_weight': 1.0}, {'textbook_example_id': 2101630, 'component_id': 'src_2101630', 'generator_key': 'src_2101630', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101630', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 27, 'source_order': 27, 'sampling_weight': 1.0}, {'textbook_example_id': 2101619, 'component_id': 'src_2101619', 'generator_key': 'src_2101619', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101619', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 28, 'source_order': 28, 'sampling_weight': 1.0}, {'textbook_example_id': 2101631, 'component_id': 'src_2101631', 'generator_key': 'src_2101631', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101631', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 29, 'source_order': 29, 'sampling_weight': 1.0}, {'textbook_example_id': 2101620, 'component_id': 'src_2101620', 'generator_key': 'src_2101620', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101620', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 30, 'source_order': 30, 'sampling_weight': 1.0}, {'textbook_example_id': 2101632, 'component_id': 'src_2101632', 'generator_key': 'src_2101632', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101632', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 31, 'source_order': 31, 'sampling_weight': 1.0}, {'textbook_example_id': 2101621, 'component_id': 'src_2101621', 'generator_key': 'src_2101621', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'example', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101621', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 32, 'source_order': 32, 'sampling_weight': 1.0}, {'textbook_example_id': 2101634, 'component_id': 'src_2101634', 'generator_key': 'src_2101634', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'quiz', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101634', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 34, 'source_order': 34, 'sampling_weight': 1.0}, {'textbook_example_id': 2101608, 'component_id': 'src_2101608', 'generator_key': 'src_2101608', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'test', 'line_type': None, 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'm3a_u08_src_2101608', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 38, 'source_order': 38, 'sampling_weight': 1.0}, {'textbook_example_id': 2101638, 'component_id': 'src_2101638', 'generator_key': 'src_2101638', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101638', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 45, 'source_order': 45, 'sampling_weight': 1.0}, {'textbook_example_id': 2101641, 'component_id': 'src_2101641', 'generator_key': 'src_2101641', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101641', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 48, 'source_order': 48, 'sampling_weight': 1.0}, {'textbook_example_id': 2101642, 'component_id': 'src_2101642', 'generator_key': 'src_2101642', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101642', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 49, 'source_order': 49, 'sampling_weight': 1.0}, {'textbook_example_id': 2101643, 'component_id': 'src_2101643', 'generator_key': 'src_2101643', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101643', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 50, 'source_order': 50, 'sampling_weight': 1.0}, {'textbook_example_id': 2101646, 'component_id': 'src_2101646', 'generator_key': 'src_2101646', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101646', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 53, 'source_order': 53, 'sampling_weight': 1.0}, {'textbook_example_id': 2101647, 'component_id': 'src_2101647', 'generator_key': 'src_2101647', 'presentation_mode': 'multi_part', 'response_mode': 'multi_part', 'interaction_type': 'multi_part', 'source_kind': 'test', 'line_type': None, 'answer_type': 'structured_parts', 'answer_value_type': 'structured_parts', 'problem_type_id': 'm3a_u08_src_2101647', 'checker_key': 'math3a_u08_verified_answer_checker', 'equivalence_type': 'math3a_u08_verified', 'display_order': 54, 'source_order': 54, 'sampling_weight': 1.0}]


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
