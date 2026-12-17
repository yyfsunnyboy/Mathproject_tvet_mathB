from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_MathematicalExpectation'
GENERATOR_KEYS = ['src_12891', 'src_12892', 'src_12893', 'src_12894', 'src_12895', 'src_12896', 'src_12897', 'src_12898', 'src_12899', 'src_12900', 'src_12901', 'src_12902', 'src_12903', 'src_12904', 'src_12905', 'src_12906', 'src_12907', 'src_12908', 'src_12909', 'src_12910', 'src_12911']
GENERATOR_SPECS = [{'textbook_example_id': 12891, 'component_id': 'src_12891', 'generator_key': 'src_12891', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'die_payout_expectation', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'die_payout_expectation', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12891, 'source_order': 12891, 'sampling_weight': 10.0}, {'textbook_example_id': 12892, 'component_id': 'src_12892', 'generator_key': 'src_12892', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'urn_draw_expectation', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'urn_draw_expectation', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12892, 'source_order': 12892, 'sampling_weight': 10.0}, {'textbook_example_id': 12893, 'component_id': 'src_12893', 'generator_key': 'src_12893', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'urn_draw_expectation', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'urn_draw_expectation', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12893, 'source_order': 12893, 'sampling_weight': 10.0}, {'textbook_example_id': 12894, 'component_id': 'src_12894', 'generator_key': 'src_12894', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'coin_payout_expectation', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'coin_payout_expectation', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12894, 'source_order': 12894, 'sampling_weight': 10.0}, {'textbook_example_id': 12895, 'component_id': 'src_12895', 'generator_key': 'src_12895', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'insurance_expectation', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'insurance_expectation', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12895, 'source_order': 12895, 'sampling_weight': 10.0}, {'textbook_example_id': 12896, 'component_id': 'src_12896', 'generator_key': 'src_12896', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'coin_payout_expectation', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'coin_payout_expectation', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12896, 'source_order': 12896, 'sampling_weight': 10.0}, {'textbook_example_id': 12897, 'component_id': 'src_12897', 'generator_key': 'src_12897', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'urn_draw_expectation', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'urn_draw_expectation', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12897, 'source_order': 12897, 'sampling_weight': 10.0}, {'textbook_example_id': 12898, 'component_id': 'src_12898', 'generator_key': 'src_12898', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'urn_draw_expectation', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'urn_draw_expectation', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12898, 'source_order': 12898, 'sampling_weight': 10.0}, {'textbook_example_id': 12899, 'component_id': 'src_12899', 'generator_key': 'src_12899', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'two_dice_match_game', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'two_dice_match_game', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12899, 'source_order': 12899, 'sampling_weight': 10.0}, {'textbook_example_id': 12900, 'component_id': 'src_12900', 'generator_key': 'src_12900', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'quiz', 'line_type': 'decision_by_expectation', 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'decision_by_expectation', 'checker_key': 'choice_label_checker', 'equivalence_type': None, 'display_order': 12900, 'source_order': 12900, 'sampling_weight': 10.0}, {'textbook_example_id': 12901, 'component_id': 'src_12901', 'generator_key': 'src_12901', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'example', 'line_type': 'expectation_claim', 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'expectation_claim', 'checker_key': 'choice_label_checker', 'equivalence_type': None, 'display_order': 12901, 'source_order': 12901, 'sampling_weight': 10.0}, {'textbook_example_id': 12902, 'component_id': 'src_12902', 'generator_key': 'src_12902', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'example', 'line_type': 'expectation_claim', 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'expectation_claim', 'checker_key': 'choice_label_checker', 'equivalence_type': None, 'display_order': 12902, 'source_order': 12902, 'sampling_weight': 10.0}, {'textbook_example_id': 12903, 'component_id': 'src_12903', 'generator_key': 'src_12903', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'die_payout_expectation', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'die_payout_expectation', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12903, 'source_order': 12903, 'sampling_weight': 10.0}, {'textbook_example_id': 12904, 'component_id': 'src_12904', 'generator_key': 'src_12904', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'urn_draw_expectation', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'urn_draw_expectation', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12904, 'source_order': 12904, 'sampling_weight': 10.0}, {'textbook_example_id': 12905, 'component_id': 'src_12905', 'generator_key': 'src_12905', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'urn_draw_expectation', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'urn_draw_expectation', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12905, 'source_order': 12905, 'sampling_weight': 10.0}, {'textbook_example_id': 12906, 'component_id': 'src_12906', 'generator_key': 'src_12906', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'urn_draw_expectation', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'urn_draw_expectation', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12906, 'source_order': 12906, 'sampling_weight': 10.0}, {'textbook_example_id': 12907, 'component_id': 'src_12907', 'generator_key': 'src_12907', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'single_die_game', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'single_die_game', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12907, 'source_order': 12907, 'sampling_weight': 10.0}, {'textbook_example_id': 12908, 'component_id': 'src_12908', 'generator_key': 'src_12908', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'insurance_expectation', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'insurance_expectation', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12908, 'source_order': 12908, 'sampling_weight': 10.0}, {'textbook_example_id': 12909, 'component_id': 'src_12909', 'generator_key': 'src_12909', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'multiple_choice_guess_expectation', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'multiple_choice_guess_expectation', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12909, 'source_order': 12909, 'sampling_weight': 10.0}, {'textbook_example_id': 12910, 'component_id': 'src_12910', 'generator_key': 'src_12910', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'lottery_expectation', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'lottery_expectation', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12910, 'source_order': 12910, 'sampling_weight': 10.0}, {'textbook_example_id': 12911, 'component_id': 'src_12911', 'generator_key': 'src_12911', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'prize_ball_expectation', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'prize_ball_expectation', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12911, 'source_order': 12911, 'sampling_weight': 10.0}]


from core.domain.promoted.mathematical_expectation.gh_reverse_premium_scaffold import COMPONENT, generate_reverse_premium

_BOOK_GENERATOR_SPECS = tuple(GENERATOR_SPECS)
_BOOK_GENERATOR_KEYS = tuple(GENERATOR_KEYS)
GENERATOR_KEYS.append(COMPONENT)
GENERATOR_SPECS.append({
    **next(row for row in GENERATOR_SPECS if row["component_id"] == "src_12895"),
    "component_id": COMPONENT, "generator_key": COMPONENT,
    "presentation_mode": "multiple_inputs", "response_mode": "multiple_inputs",
    "interaction_type": "multiple_inputs", "answer_type": "multi_part",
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
    if kwargs.get("component_id") == COMPONENT:
        from core.general_high_practice_policy import general_high_stage_routes

        routes = general_high_stage_routes(SKILL_ID)
        if not any(COMPONENT in components for _, components in routes.values()):
            raise RuntimeError("reverse_premium_practice_disabled")
        return generate_reverse_premium(seed)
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
