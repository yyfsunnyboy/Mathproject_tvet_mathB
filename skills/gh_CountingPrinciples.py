from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_CountingPrinciples'
GENERATOR_KEYS = ['src_12749', 'src_12750', 'src_12751', 'src_12752', 'src_12753', 'src_12754', 'src_12755', 'src_12756', 'src_12757', 'src_12758', 'src_12759', 'src_12760', 'src_12761', 'src_12762', 'src_12765', 'src_12768', 'src_12769', 'src_12770', 'src_12771', 'src_12772', 'src_12773']
GENERATOR_SPECS = [{'textbook_example_id': 12749, 'component_id': 'src_12749', 'generator_key': 'src_12749', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'race_outcomes', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'race_outcomes', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12749, 'source_order': 12749, 'sampling_weight': 10.0}, {'textbook_example_id': 12750, 'component_id': 'src_12750', 'generator_key': 'src_12750', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'choice_product', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'choice_product', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12750, 'source_order': 12750, 'sampling_weight': 10.0}, {'textbook_example_id': 12751, 'component_id': 'src_12751', 'generator_key': 'src_12751', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'divisor_counting', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'divisor_counting', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12751, 'source_order': 12751, 'sampling_weight': 10.0}, {'textbook_example_id': 12752, 'component_id': 'src_12752', 'generator_key': 'src_12752', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'at_least_one_pairing', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'at_least_one_pairing', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12752, 'source_order': 12752, 'sampling_weight': 10.0}, {'textbook_example_id': 12753, 'component_id': 'src_12753', 'generator_key': 'src_12753', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'two_set_counting', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'two_set_counting', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12753, 'source_order': 12753, 'sampling_weight': 10.0}, {'textbook_example_id': 12754, 'component_id': 'src_12754', 'generator_key': 'src_12754', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'three_set_counting', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'three_set_counting', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12754, 'source_order': 12754, 'sampling_weight': 10.0}, {'textbook_example_id': 12755, 'component_id': 'src_12755', 'generator_key': 'src_12755', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'coin_payment', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'coin_payment', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12755, 'source_order': 12755, 'sampling_weight': 10.0}, {'textbook_example_id': 12756, 'component_id': 'src_12756', 'generator_key': 'src_12756', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'graph_paths', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'graph_paths', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12756, 'source_order': 12756, 'sampling_weight': 10.0}, {'textbook_example_id': 12757, 'component_id': 'src_12757', 'generator_key': 'src_12757', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'dice_sum_multiples', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'dice_sum_multiples', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12757, 'source_order': 12757, 'sampling_weight': 10.0}, {'textbook_example_id': 12758, 'component_id': 'src_12758', 'generator_key': 'src_12758', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'choice_product', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'choice_product', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12758, 'source_order': 12758, 'sampling_weight': 10.0}, {'textbook_example_id': 12759, 'component_id': 'src_12759', 'generator_key': 'src_12759', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'divisor_counting', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'divisor_counting', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12759, 'source_order': 12759, 'sampling_weight': 10.0}, {'textbook_example_id': 12760, 'component_id': 'src_12760', 'generator_key': 'src_12760', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'ordered_at_least_one', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'ordered_at_least_one', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12760, 'source_order': 12760, 'sampling_weight': 10.0}, {'textbook_example_id': 12761, 'component_id': 'src_12761', 'generator_key': 'src_12761', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'two_set_counting', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'two_set_counting', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12761, 'source_order': 12761, 'sampling_weight': 10.0}, {'textbook_example_id': 12762, 'component_id': 'src_12762', 'generator_key': 'src_12762', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'multiples_counting', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'multiples_counting', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12762, 'source_order': 12762, 'sampling_weight': 10.0}, {'textbook_example_id': 12765, 'component_id': 'src_12765', 'generator_key': 'src_12765', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'example', 'line_type': 'region_pairs_claim', 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'region_pairs_claim', 'checker_key': 'choice_label_checker', 'equivalence_type': None, 'display_order': 12765, 'source_order': 12765, 'sampling_weight': 10.0}, {'textbook_example_id': 12768, 'component_id': 'src_12768', 'generator_key': 'src_12768', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'coin_toss_sequences', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'coin_toss_sequences', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12768, 'source_order': 12768, 'sampling_weight': 10.0}, {'textbook_example_id': 12769, 'component_id': 'src_12769', 'generator_key': 'src_12769', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'grade_selection', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'grade_selection', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12769, 'source_order': 12769, 'sampling_weight': 10.0}, {'textbook_example_id': 12770, 'component_id': 'src_12770', 'generator_key': 'src_12770', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'two_set_counting', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'two_set_counting', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12770, 'source_order': 12770, 'sampling_weight': 10.0}, {'textbook_example_id': 12771, 'component_id': 'src_12771', 'generator_key': 'src_12771', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'three_set_counting', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'three_set_counting', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12771, 'source_order': 12771, 'sampling_weight': 10.0}, {'textbook_example_id': 12772, 'component_id': 'src_12772', 'generator_key': 'src_12772', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'two_set_counting', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'two_set_counting', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12772, 'source_order': 12772, 'sampling_weight': 10.0}, {'textbook_example_id': 12773, 'component_id': 'src_12773', 'generator_key': 'src_12773', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'tiling_count', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'tiling_count', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12773, 'source_order': 12773, 'sampling_weight': 10.0}]



_U3_BRIDGE = "src_12753_overlap_bounds"
_BOOK_GENERATOR_KEYS = tuple(GENERATOR_KEYS)
_BOOK_GENERATOR_SPECS = tuple(GENERATOR_SPECS)
GENERATOR_KEYS.append(_U3_BRIDGE)
GENERATOR_SPECS.append({
    **next(spec for spec in _BOOK_GENERATOR_SPECS if spec["component_id"] == "src_12753"),
    "component_id": _U3_BRIDGE, "generator_key": _U3_BRIDGE,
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
    if kwargs.get("component_id") == _U3_BRIDGE:
        from core.general_high_math2_u3_staged import generate_scaffold

        return generate_scaffold(SKILL_ID, _U3_BRIDGE, seed)
    payload = dispatch_generate(
        SKILL_ID,
        list(_BOOK_GENERATOR_KEYS),
        list(_BOOK_GENERATOR_SPECS),
        v3_package_root=_resolve_v3_package_root(),
        level=level,
        seed=seed,
        difficulty=difficulty,
        **kwargs,
    )
    if payload.get("component_id") in ("src_12749", "src_12756"):
        # The drawing is a separate exercise; the existing numerical grader
        # must not be presented as validating it.
        note = '請在手寫區畫樹狀圖，完成後可依參考解自我檢查。系統只檢核作答欄的個數，不自動評判圖形。'
        for key in ("question_text", "question"):
            if isinstance(payload.get(key), str) and payload[key]:
                payload[key] += "\n" + note
    return payload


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
