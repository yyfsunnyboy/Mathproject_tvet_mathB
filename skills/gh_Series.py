from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_Series'
GENERATOR_KEYS = ['src_12707', 'src_12708', 'src_12709', 'src_12710', 'src_12711', 'src_12712', 'src_12713', 'src_12714', 'src_12715', 'src_12716', 'src_12717', 'src_12718', 'src_12720', 'src_12721', 'src_12722', 'src_12723', 'src_12724', 'src_12725', 'src_12726', 'src_12728', 'src_12729', 'src_12730', 'src_12739', 'src_12743']
GENERATOR_SPECS = [{'textbook_example_id': 12707, 'component_id': 'src_12707', 'generator_key': 'src_12707', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'arithmetic_series_items', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'arithmetic_series_items', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12707, 'source_order': 12707, 'sampling_weight': 10.0}, {'textbook_example_id': 12708, 'component_id': 'src_12708', 'generator_key': 'src_12708', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'arithmetic_series_relation', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'arithmetic_series_relation', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12708, 'source_order': 12708, 'sampling_weight': 10.0}, {'textbook_example_id': 12709, 'component_id': 'src_12709', 'generator_key': 'src_12709', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'fish_rows', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'fish_rows', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12709, 'source_order': 12709, 'sampling_weight': 10.0}, {'textbook_example_id': 12710, 'component_id': 'src_12710', 'generator_key': 'src_12710', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'geometric_series_items', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'geometric_series_items', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12710, 'source_order': 12710, 'sampling_weight': 10.0}, {'textbook_example_id': 12711, 'component_id': 'src_12711', 'generator_key': 'src_12711', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'geometric_series_relation', 'answer_type': 'solution_set', 'answer_value_type': 'solution_set', 'problem_type_id': 'geometric_series_relation', 'checker_key': 'solution_set_checker', 'equivalence_type': None, 'display_order': 12711, 'source_order': 12711, 'sampling_weight': 10.0}, {'textbook_example_id': 12712, 'component_id': 'src_12712', 'generator_key': 'src_12712', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'geometric_series_relation', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'geometric_series_relation', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12712, 'source_order': 12712, 'sampling_weight': 10.0}, {'textbook_example_id': 12713, 'component_id': 'src_12713', 'generator_key': 'src_12713', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'partial_sum_terms', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'partial_sum_terms', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12713, 'source_order': 12713, 'sampling_weight': 10.0}, {'textbook_example_id': 12714, 'component_id': 'src_12714', 'generator_key': 'src_12714', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'arithmetic_series_items', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'arithmetic_series_items', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12714, 'source_order': 12714, 'sampling_weight': 10.0}, {'textbook_example_id': 12715, 'component_id': 'src_12715', 'generator_key': 'src_12715', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'arithmetic_series_relation', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'arithmetic_series_relation', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12715, 'source_order': 12715, 'sampling_weight': 10.0}, {'textbook_example_id': 12716, 'component_id': 'src_12716', 'generator_key': 'src_12716', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'arithmetic_series_relation', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'arithmetic_series_relation', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12716, 'source_order': 12716, 'sampling_weight': 10.0}, {'textbook_example_id': 12717, 'component_id': 'src_12717', 'generator_key': 'src_12717', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'geometric_series_items', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'geometric_series_items', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12717, 'source_order': 12717, 'sampling_weight': 10.0}, {'textbook_example_id': 12718, 'component_id': 'src_12718', 'generator_key': 'src_12718', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'geometric_series_relation', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'geometric_series_relation', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12718, 'source_order': 12718, 'sampling_weight': 10.0}, {'textbook_example_id': 12720, 'component_id': 'src_12720', 'generator_key': 'src_12720', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'partial_sum_terms', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'partial_sum_terms', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12720, 'source_order': 12720, 'sampling_weight': 10.0}, {'textbook_example_id': 12721, 'component_id': 'src_12721', 'generator_key': 'src_12721', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'example', 'line_type': 'series_statements', 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'series_statements', 'checker_key': 'choice_label_checker', 'equivalence_type': None, 'display_order': 12721, 'source_order': 12721, 'sampling_weight': 10.0}, {'textbook_example_id': 12722, 'component_id': 'src_12722', 'generator_key': 'src_12722', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'arithmetic_series_items', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'arithmetic_series_items', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12722, 'source_order': 12722, 'sampling_weight': 10.0}, {'textbook_example_id': 12723, 'component_id': 'src_12723', 'generator_key': 'src_12723', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'arithmetic_series_relation', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'arithmetic_series_relation', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12723, 'source_order': 12723, 'sampling_weight': 10.0}, {'textbook_example_id': 12724, 'component_id': 'src_12724', 'generator_key': 'src_12724', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'arithmetic_series_relation', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'arithmetic_series_relation', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12724, 'source_order': 12724, 'sampling_weight': 10.0}, {'textbook_example_id': 12725, 'component_id': 'src_12725', 'generator_key': 'src_12725', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'geometric_series_items', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'geometric_series_items', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12725, 'source_order': 12725, 'sampling_weight': 10.0}, {'textbook_example_id': 12726, 'component_id': 'src_12726', 'generator_key': 'src_12726', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'geometric_series_relation', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'geometric_series_relation', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12726, 'source_order': 12726, 'sampling_weight': 10.0}, {'textbook_example_id': 12728, 'component_id': 'src_12728', 'generator_key': 'src_12728', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'partial_sum_terms', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'partial_sum_terms', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12728, 'source_order': 12728, 'sampling_weight': 10.0}, {'textbook_example_id': 12729, 'component_id': 'src_12729', 'generator_key': 'src_12729', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'arithmetic_series_relation', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'arithmetic_series_relation', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12729, 'source_order': 12729, 'sampling_weight': 10.0}, {'textbook_example_id': 12730, 'component_id': 'src_12730', 'generator_key': 'src_12730', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'geometric_series_relation', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'geometric_series_relation', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12730, 'source_order': 12730, 'sampling_weight': 10.0}, {'textbook_example_id': 12739, 'component_id': 'src_12739', 'generator_key': 'src_12739', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'example', 'line_type': 'series_statements', 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'series_statements', 'checker_key': 'choice_label_checker', 'equivalence_type': None, 'display_order': 12739, 'source_order': 12739, 'sampling_weight': 10.0}, {'textbook_example_id': 12743, 'component_id': 'src_12743', 'generator_key': 'src_12743', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'geometric_series_relation', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'geometric_series_relation', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12743, 'source_order': 12743, 'sampling_weight': 10.0}]


from core.general_high_math2_u2_bridge import curriculum_projection

_U2_BRIDGE = "src_12718_reverse_ratio_length"
_BOOK_GENERATOR_KEYS = tuple(GENERATOR_KEYS)
_BOOK_GENERATOR_SPECS = tuple(GENERATOR_SPECS)
GENERATOR_KEYS.append(_U2_BRIDGE)
GENERATOR_SPECS.append({
    **next(row for row in _BOOK_GENERATOR_SPECS if row["component_id"] == "src_12718"),
    "component_id": _U2_BRIDGE, "generator_key": _U2_BRIDGE, "presentation_mode": "multiple_inputs",
    "response_mode": "multiple_inputs", "interaction_type": "multiple_inputs",
    "answer_type": "multi_part", "answer_value_type": "multi_part", "checker_key": "multi_part_answer_checker",
})


def _resolve_v3_package_root() -> str:
    """Resolve V3 house root from this facade location: skills/ -> <root>/agent_skills_v3."""
    return str((Path(__file__).resolve().parent.parent / "agent_skills_v3").resolve())


def generate(
    level: int = 1,
    seed: int | None = None,
    difficulty: int | str | None = None,
    **kwargs: Any,
) -> dict[str, Any]:
    if kwargs.get("component_id") == _U2_BRIDGE:
        from core.general_high_practice_policy import general_high_stage_routes
        if not any(_U2_BRIDGE in ids for _stage, ids in general_high_stage_routes(SKILL_ID).values()):
            raise RuntimeError("u2_guided_bridge_disabled")
        return curriculum_projection(SKILL_ID, _U2_BRIDGE, seed)
    return dispatch_generate(
        SKILL_ID,
        list(_BOOK_GENERATOR_KEYS),
        list(_BOOK_GENERATOR_SPECS),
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
