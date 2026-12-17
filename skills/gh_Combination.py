from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_Combination'
GENERATOR_KEYS = ['src_12812', 'src_12813', 'src_12814', 'src_12815', 'src_12816', 'src_12817', 'src_12818', 'src_12819', 'src_12820', 'src_12821', 'src_12822', 'src_12823', 'src_12824', 'src_12825', 'src_12826', 'src_12827', 'src_12828', 'src_12829', 'src_12830', 'src_12831', 'src_12832', 'src_12833']
GENERATOR_SPECS = [{'textbook_example_id': 12812, 'component_id': 'src_12812', 'generator_key': 'src_12812', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'combination_evaluate', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'combination_evaluate', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12812, 'source_order': 12812, 'sampling_weight': 10.0}, {'textbook_example_id': 12813, 'component_id': 'src_12813', 'generator_key': 'src_12813', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'select_with_members', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'select_with_members', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12813, 'source_order': 12813, 'sampling_weight': 10.0}, {'textbook_example_id': 12814, 'component_id': 'src_12814', 'generator_key': 'src_12814', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'mixed_group_ordered', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'mixed_group_ordered', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12814, 'source_order': 12814, 'sampling_weight': 10.0}, {'textbook_example_id': 12815, 'component_id': 'src_12815', 'generator_key': 'src_12815', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'group_partition', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'group_partition', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12815, 'source_order': 12815, 'sampling_weight': 10.0}, {'textbook_example_id': 12816, 'component_id': 'src_12816', 'generator_key': 'src_12816', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'group_partition', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'group_partition', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12816, 'source_order': 12816, 'sampling_weight': 10.0}, {'textbook_example_id': 12817, 'component_id': 'src_12817', 'generator_key': 'src_12817', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'combination_evaluate', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'combination_evaluate', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12817, 'source_order': 12817, 'sampling_weight': 10.0}, {'textbook_example_id': 12818, 'component_id': 'src_12818', 'generator_key': 'src_12818', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'select_with_members', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'select_with_members', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12818, 'source_order': 12818, 'sampling_weight': 10.0}, {'textbook_example_id': 12819, 'component_id': 'src_12819', 'generator_key': 'src_12819', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'mixed_group_ordered', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'mixed_group_ordered', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12819, 'source_order': 12819, 'sampling_weight': 10.0}, {'textbook_example_id': 12820, 'component_id': 'src_12820', 'generator_key': 'src_12820', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'group_partition', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'group_partition', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12820, 'source_order': 12820, 'sampling_weight': 10.0}, {'textbook_example_id': 12821, 'component_id': 'src_12821', 'generator_key': 'src_12821', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'group_partition', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'group_partition', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12821, 'source_order': 12821, 'sampling_weight': 10.0}, {'textbook_example_id': 12822, 'component_id': 'src_12822', 'generator_key': 'src_12822', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'combination_identity_select', 'answer_type': 'solution_set', 'answer_value_type': 'solution_set', 'problem_type_id': 'combination_identity_select', 'checker_key': 'solution_set_checker', 'equivalence_type': None, 'display_order': 12822, 'source_order': 12822, 'sampling_weight': 10.0}, {'textbook_example_id': 12823, 'component_id': 'src_12823', 'generator_key': 'src_12823', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'example', 'line_type': 'combination_claim', 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'combination_claim', 'checker_key': 'choice_label_checker', 'equivalence_type': None, 'display_order': 12823, 'source_order': 12823, 'sampling_weight': 10.0}, {'textbook_example_id': 12824, 'component_id': 'src_12824', 'generator_key': 'src_12824', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'example', 'line_type': 'combination_claim', 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'combination_claim', 'checker_key': 'choice_label_checker', 'equivalence_type': None, 'display_order': 12824, 'source_order': 12824, 'sampling_weight': 10.0}, {'textbook_example_id': 12825, 'component_id': 'src_12825', 'generator_key': 'src_12825', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'example', 'line_type': 'combination_claim', 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'combination_claim', 'checker_key': 'choice_label_checker', 'equivalence_type': None, 'display_order': 12825, 'source_order': 12825, 'sampling_weight': 10.0}, {'textbook_example_id': 12826, 'component_id': 'src_12826', 'generator_key': 'src_12826', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'pair_count', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'pair_count', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12826, 'source_order': 12826, 'sampling_weight': 10.0}, {'textbook_example_id': 12827, 'component_id': 'src_12827', 'generator_key': 'src_12827', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'sequential_selection', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'sequential_selection', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12827, 'source_order': 12827, 'sampling_weight': 10.0}, {'textbook_example_id': 12828, 'component_id': 'src_12828', 'generator_key': 'src_12828', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'gender_committee', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'gender_committee', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12828, 'source_order': 12828, 'sampling_weight': 10.0}, {'textbook_example_id': 12829, 'component_id': 'src_12829', 'generator_key': 'src_12829', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'paired_group_assignment', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'paired_group_assignment', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12829, 'source_order': 12829, 'sampling_weight': 10.0}, {'textbook_example_id': 12830, 'component_id': 'src_12830', 'generator_key': 'src_12830', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'surjective_distribution', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'surjective_distribution', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12830, 'source_order': 12830, 'sampling_weight': 10.0}, {'textbook_example_id': 12831, 'component_id': 'src_12831', 'generator_key': 'src_12831', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'pair_count', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'pair_count', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12831, 'source_order': 12831, 'sampling_weight': 10.0}, {'textbook_example_id': 12832, 'component_id': 'src_12832', 'generator_key': 'src_12832', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'parity_sum_selection', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'parity_sum_selection', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12832, 'source_order': 12832, 'sampling_weight': 10.0}, {'textbook_example_id': 12833, 'component_id': 'src_12833', 'generator_key': 'src_12833', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'multiset_select_arrange', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'multiset_select_arrange', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12833, 'source_order': 12833, 'sampling_weight': 10.0}]


_U5_BRIDGE = "src_12813_multiset_foundation"
_BOOK_GENERATOR_KEYS = tuple(GENERATOR_KEYS)
_BOOK_GENERATOR_SPECS = tuple(GENERATOR_SPECS)
GENERATOR_KEYS.append(_U5_BRIDGE)
GENERATOR_SPECS.append({
    **next(spec for spec in _BOOK_GENERATOR_SPECS if spec["component_id"] == "src_12813"),
    "component_id": _U5_BRIDGE, "generator_key": _U5_BRIDGE,
    "presentation_mode": "multiple_inputs", "answer_type": "multi_part",
    "answer_value_type": "multi_part", "checker_key": "multi_part_answer_checker",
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
    if kwargs.get("component_id") == _U5_BRIDGE:
        from core.general_high_math2_u5_staged import generate_scaffold

        return generate_scaffold(SKILL_ID, _U5_BRIDGE, seed)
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
