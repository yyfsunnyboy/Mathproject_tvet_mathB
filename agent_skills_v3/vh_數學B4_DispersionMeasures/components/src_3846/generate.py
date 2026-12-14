from __future__ import annotations

from typing import Any
from random import Random
from statistics import median

from core.domain.statistics.descriptive_statistics_domain import build_descriptive_statistics_matrix
from core.gencode.domain_matrix_adapter import convert_domain_matrix_to_question_payload

PRESENTATION_MODE = "short_answer"
ANSWER_TYPE = "expression"
PROBLEM_TYPE_ID = "compare_dispersion"
TEXTBOOK_EXAMPLE_ID = 3846
DEFAULT_COMPONENT_ID = "src_3846" if TEXTBOOK_EXAMPLE_ID else ""


def generate(level: int = 1, seed: int | None = None, **kwargs: Any) -> dict[str, Any]:
    rng = Random(seed)
    constraints = {'quartile_method': 'median_halves_exclusive', 'datasets': [{'label': '女生', 'raw_values': [48, 51, 52, 53, 54, 60, 63]}, {'label': '男生', 'raw_values': [65, 66, 68, 70, 72, 78, 78, 81, 83, 87]}], 'v3_induced_spec': {'classification_status': 'resolved', 'skill_id': 'vh_數學B4_DispersionMeasures', 'source_example_id': 3846, 'textbook_example_id': 3846, 'source_hash': '0eed201660365f5bc10e6dbbd63b1d4a', 'problem_type_id': 'dispersion_comparison', 'required_capabilities': ['dispersion_comparison', 'range', 'quartile', 'interquartile_range'], 'classification_source': 'descriptive_statistics_domain_analyzer', 'presentation_mode': 'short_answer', 'answer_contract': {'answer_type': 'expression', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent'}, 'answer_type': 'expression', 'selected_operation': 'compare_dispersion', 'domain_operation': 'compare_dispersion', 'answer_shape': 'multi_part', 'fixed_domain_key': 'statistics.descriptive_statistics'}, 'phase1_classification': {'classification_status': 'resolved', 'skill_id': 'vh_數學B4_DispersionMeasures', 'source_example_id': 3846, 'textbook_example_id': 3846, 'source_hash': '0eed201660365f5bc10e6dbbd63b1d4a', 'problem_type_id': 'dispersion_comparison', 'required_capabilities': ['dispersion_comparison', 'range', 'quartile', 'interquartile_range'], 'classification_source': 'descriptive_statistics_domain_analyzer', 'presentation_mode': 'short_answer', 'answer_contract': {'answer_type': 'expression', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent'}, 'answer_type': 'expression', 'selected_operation': 'compare_dispersion', 'domain_operation': 'compare_dispersion', 'answer_shape': 'multi_part', 'fixed_domain_key': 'statistics.descriptive_statistics'}, 'problem_type_id': 'dispersion_comparison', 'required_capabilities': ['dispersion_comparison', 'range', 'quartile', 'interquartile_range'], 'classification_source': 'descriptive_statistics_domain_analyzer', 'source_hash': '0eed201660365f5bc10e6dbbd63b1d4a', 'presentation_mode': 'short_answer', 'answer_contract': {'answer_type': 'expression', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent'}, 'source_example_id': 3846, 'answer_type': 'expression', 'exact_task_operation': '', 'source_answer_label': '(1) R=15, IQR=9；(2) R=22, IQR=13', 'domain_resolution': {'skill_id': 'vh_數學B4_DispersionMeasures', 'fixed_domain_key': 'statistics.descriptive_statistics', 'resolution_source': 'derived_capability_match', 'binding_status': 'derived', 'required_capabilities': ['dispersion_comparison', 'range', 'quartile', 'interquartile_range'], 'matched_capabilities': ['dispersion_comparison', 'interquartile_range', 'quartile', 'range'], 'selected_operation': 'dispersion_comparison', 'registry_revision': '2026-06-23-v1.8', 'domain_module': 'core.domain.statistics.descriptive_statistics_domain', 'entrypoint': 'build_descriptive_statistics_matrix', 'allowed_operations': ['compute_arithmetic_mean_from_raw_values', 'compute_arithmetic_mean_from_frequency_table', 'compute_weighted_mean', 'compute_median_from_raw_values', 'compute_mode_from_raw_values', 'compute_mode_from_frequency_table', 'compute_range', 'compute_population_variance', 'compute_population_standard_deviation', 'complete_descriptive_statistics_table', 'compute_quartiles_and_iqr', 'compare_dispersion', 'conceptual_dispersion_judgment'], 'curriculum_profile': 'vocational_high_b'}, 'question_text': '某桌球隊體重：(1)女生：48, 51, 52, 53, 54, 60, 63；(2)男生：65, 66, 68, 70, 72, 78, 78, 81, 83, 87。求 R 與 IQR。', 'source_answer_text': '(1) R=15, IQR=9；(2) R=22, IQR=13'}
    # Practice data and its prompt must change together.
    prompt = constraints["question_text"]
    for group in constraints["datasets"]:
        old_values = [int(x) for x in group["raw_values"]]
        new_values = old_values
        for _ in range(40):
            trial = [value + rng.randint(-3, 3) for value in old_values]
            ordered = sorted(trial)
            half = len(ordered) // 2
            iqr = median(ordered[-half:]) - median(ordered[:half])
            # The source has integer IQR fields; never require hidden rounding.
            if iqr == int(iqr):
                new_values = trial
                break
        old_text = ", ".join(map(str, old_values))
        if old_text not in prompt:
            raise ValueError("quartile source data not found in prompt")
        prompt = prompt.replace(old_text, ", ".join(map(str, new_values)), 1)
        group["raw_values"] = new_values
    constraints["question_text"] = prompt
    constraints.pop("source_answer_text", None)
    matrix = build_descriptive_statistics_matrix(
        seed=seed,
        domain_operation="compare_dispersion",
        curriculum_profile="vocational_high_b",
        difficulty_profile="easy",
        constraints=constraints,
    )
    component_id = str(kwargs.get("component_id") or DEFAULT_COMPONENT_ID or "")
    payload = convert_domain_matrix_to_question_payload(
        matrix,
        presentation_mode=PRESENTATION_MODE,
        answer_type=ANSWER_TYPE,
        problem_type_id=PROBLEM_TYPE_ID,
        component_id=component_id or None,
        textbook_example_id=TEXTBOOK_EXAMPLE_ID or None,
        answer_schema_key="numeric_scalar",
        domain_operation="compare_dispersion",
        seed=seed,
    )
    if component_id:
        payload["component_id"] = component_id
    payload["seed"] = seed
    return payload
