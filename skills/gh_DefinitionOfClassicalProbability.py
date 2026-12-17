from __future__ import annotations

from pathlib import Path
from typing import Any

from core.gencode.runtime_skill_wrapper import (
    dispatch_check,
    dispatch_generate,
    dispatch_get_hint,
)

SKILL_ID = 'gh_DefinitionOfClassicalProbability'
GENERATOR_KEYS = ['src_12860', 'src_12861', 'src_12862', 'src_12863', 'src_12864', 'src_12865', 'src_12866', 'src_12867', 'src_12868', 'src_12869', 'src_12870', 'src_12871', 'src_12872', 'src_12873', 'src_12874', 'src_12875', 'src_12876', 'src_12877', 'src_12878', 'src_12879', 'src_12880', 'src_12881', 'src_12882', 'src_12883', 'src_12884']
GENERATOR_SPECS = [{'textbook_example_id': 12860, 'component_id': 'src_12860', 'generator_key': 'src_12860', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'uniform_draw_probability', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'uniform_draw_probability', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12860, 'source_order': 12860, 'sampling_weight': 10.0}, {'textbook_example_id': 12861, 'component_id': 'src_12861', 'generator_key': 'src_12861', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'coin_count_probability', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'coin_count_probability', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12861, 'source_order': 12861, 'sampling_weight': 10.0}, {'textbook_example_id': 12862, 'component_id': 'src_12862', 'generator_key': 'src_12862', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'coin_count_probability', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'coin_count_probability', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12862, 'source_order': 12862, 'sampling_weight': 10.0}, {'textbook_example_id': 12863, 'component_id': 'src_12863', 'generator_key': 'src_12863', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'dice_count_probability', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'dice_count_probability', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12863, 'source_order': 12863, 'sampling_weight': 10.0}, {'textbook_example_id': 12864, 'component_id': 'src_12864', 'generator_key': 'src_12864', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'urn_draw_probability', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'urn_draw_probability', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12864, 'source_order': 12864, 'sampling_weight': 10.0}, {'textbook_example_id': 12865, 'component_id': 'src_12865', 'generator_key': 'src_12865', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'dice_count_probability', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'dice_count_probability', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12865, 'source_order': 12865, 'sampling_weight': 10.0}, {'textbook_example_id': 12866, 'component_id': 'src_12866', 'generator_key': 'src_12866', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'uniform_draw_probability', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'uniform_draw_probability', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12866, 'source_order': 12866, 'sampling_weight': 10.0}, {'textbook_example_id': 12867, 'component_id': 'src_12867', 'generator_key': 'src_12867', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'replacement_count_probability', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'replacement_count_probability', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12867, 'source_order': 12867, 'sampling_weight': 10.0}, {'textbook_example_id': 12868, 'component_id': 'src_12868', 'generator_key': 'src_12868', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'coin_count_probability', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'coin_count_probability', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12868, 'source_order': 12868, 'sampling_weight': 10.0}, {'textbook_example_id': 12869, 'component_id': 'src_12869', 'generator_key': 'src_12869', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'dice_count_probability', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'dice_count_probability', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12869, 'source_order': 12869, 'sampling_weight': 10.0}, {'textbook_example_id': 12870, 'component_id': 'src_12870', 'generator_key': 'src_12870', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'quiz', 'line_type': 'urn_draw_probability', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'urn_draw_probability', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12870, 'source_order': 12870, 'sampling_weight': 10.0}, {'textbook_example_id': 12871, 'component_id': 'src_12871', 'generator_key': 'src_12871', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'quiz', 'line_type': 'dice_count_probability', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'dice_count_probability', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12871, 'source_order': 12871, 'sampling_weight': 10.0}, {'textbook_example_id': 12872, 'component_id': 'src_12872', 'generator_key': 'src_12872', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'example', 'line_type': 'classical_claim', 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'classical_claim', 'checker_key': 'choice_label_checker', 'equivalence_type': None, 'display_order': 12872, 'source_order': 12872, 'sampling_weight': 10.0}, {'textbook_example_id': 12873, 'component_id': 'src_12873', 'generator_key': 'src_12873', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'example', 'line_type': 'classical_claim', 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'classical_claim', 'checker_key': 'choice_label_checker', 'equivalence_type': None, 'display_order': 12873, 'source_order': 12873, 'sampling_weight': 10.0}, {'textbook_example_id': 12874, 'component_id': 'src_12874', 'generator_key': 'src_12874', 'presentation_mode': 'single_choice', 'response_mode': 'single_choice', 'interaction_type': 'single_choice', 'source_kind': 'example', 'line_type': 'classical_claim', 'answer_type': 'choice_label', 'answer_value_type': 'choice_label', 'problem_type_id': 'classical_claim', 'checker_key': 'choice_label_checker', 'equivalence_type': None, 'display_order': 12874, 'source_order': 12874, 'sampling_weight': 10.0}, {'textbook_example_id': 12875, 'component_id': 'src_12875', 'generator_key': 'src_12875', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'dice_count_probability', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'dice_count_probability', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12875, 'source_order': 12875, 'sampling_weight': 10.0}, {'textbook_example_id': 12876, 'component_id': 'src_12876', 'generator_key': 'src_12876', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'dice_count_probability', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'dice_count_probability', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12876, 'source_order': 12876, 'sampling_weight': 10.0}, {'textbook_example_id': 12877, 'component_id': 'src_12877', 'generator_key': 'src_12877', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'urn_draw_probability', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'urn_draw_probability', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12877, 'source_order': 12877, 'sampling_weight': 10.0}, {'textbook_example_id': 12878, 'component_id': 'src_12878', 'generator_key': 'src_12878', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'urn_draw_probability', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'urn_draw_probability', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12878, 'source_order': 12878, 'sampling_weight': 10.0}, {'textbook_example_id': 12879, 'component_id': 'src_12879', 'generator_key': 'src_12879', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'uniform_draw_probability', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'uniform_draw_probability', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12879, 'source_order': 12879, 'sampling_weight': 10.0}, {'textbook_example_id': 12880, 'component_id': 'src_12880', 'generator_key': 'src_12880', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'urn_draw_probability', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'urn_draw_probability', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12880, 'source_order': 12880, 'sampling_weight': 10.0}, {'textbook_example_id': 12881, 'component_id': 'src_12881', 'generator_key': 'src_12881', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'dice_count_probability', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'dice_count_probability', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12881, 'source_order': 12881, 'sampling_weight': 10.0}, {'textbook_example_id': 12882, 'component_id': 'src_12882', 'generator_key': 'src_12882', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'urn_draw_probability', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'urn_draw_probability', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12882, 'source_order': 12882, 'sampling_weight': 10.0}, {'textbook_example_id': 12883, 'component_id': 'src_12883', 'generator_key': 'src_12883', 'presentation_mode': 'multiple_inputs', 'response_mode': 'multiple_inputs', 'interaction_type': 'multiple_inputs', 'source_kind': 'example', 'line_type': 'password_guess', 'answer_type': 'expression', 'answer_value_type': 'expression', 'problem_type_id': 'password_guess', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': None, 'display_order': 12883, 'source_order': 12883, 'sampling_weight': 10.0}, {'textbook_example_id': 12884, 'component_id': 'src_12884', 'generator_key': 'src_12884', 'presentation_mode': 'short_answer', 'response_mode': 'short_answer', 'interaction_type': 'short_answer', 'source_kind': 'example', 'line_type': 'solve_urn_count', 'answer_type': 'rational', 'answer_value_type': 'rational', 'problem_type_id': 'solve_urn_count', 'checker_key': 'rational_checker', 'equivalence_type': None, 'display_order': 12884, 'source_order': 12884, 'sampling_weight': 10.0}]


from core.general_high_math2_u6_scaffolds import SPECS
from core.general_high_math2_u6_staged import generate_scaffold

_BOOK_KEYS = tuple(GENERATOR_KEYS)
_BOOK_SPECS = tuple(GENERATOR_SPECS)
for _component, (_skill, _source, _operation) in SPECS.items():
    if _skill == SKILL_ID:
        GENERATOR_KEYS.append(_component)
        GENERATOR_SPECS.append({
            **next(row for row in _BOOK_SPECS if row["textbook_example_id"] == _source),
            "component_id": _component, "generator_key": _component,
            "problem_type_id": _operation, "line_type": _operation,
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
    component = kwargs.get("component_id")
    if component in SPECS and SPECS[component][0] == SKILL_ID:
        return generate_scaffold(SKILL_ID, component, seed)
    return dispatch_generate(
        SKILL_ID,
        list(_BOOK_KEYS),
        list(_BOOK_SPECS),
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
