from __future__ import annotations

from typing import Any

from core.domain.statistics.descriptive_statistics_domain import build_descriptive_statistics_matrix
from core.gencode.domain_matrix_adapter import convert_domain_matrix_to_question_payload

PRESENTATION_MODE = "short_answer"
ANSWER_TYPE = "expression"
PROBLEM_TYPE_ID = "compute_sample_standard_deviation"
TEXTBOOK_EXAMPLE_ID = 3851
DEFAULT_COMPONENT_ID = "src_3851" if TEXTBOOK_EXAMPLE_ID else ""


def generate(level: int = 1, seed: int | None = None, **kwargs: Any) -> dict[str, Any]:
    matrix = build_descriptive_statistics_matrix(
        seed=seed,
        domain_operation="compute_sample_standard_deviation",
        curriculum_profile="vocational_high_b",
        difficulty_profile="easy",
        constraints={'show_rounding_instruction': True, 'v3_induced_spec': {'classification_status': 'resolved', 'skill_id': 'vh_數學B4_VarianceAndStandardDeviation', 'source_example_id': 3851, 'textbook_example_id': 3851, 'source_hash': '4d75c64c777eb036d87dbe18e3d9d70c', 'problem_type_id': 'sample_standard_deviation_computation', 'required_capabilities': ['sample_standard_deviation'], 'classification_source': 'descriptive_statistics_domain_analyzer', 'presentation_mode': 'short_answer', 'answer_contract': {'answer_type': 'expression', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent'}, 'answer_type': 'expression', 'selected_operation': 'compute_sample_standard_deviation', 'domain_operation': 'compute_sample_standard_deviation', 'answer_shape': 'single_numeric', 'fixed_domain_key': 'statistics.descriptive_statistics'}, 'phase1_classification': {'classification_status': 'resolved', 'skill_id': 'vh_數學B4_VarianceAndStandardDeviation', 'source_example_id': 3851, 'textbook_example_id': 3851, 'source_hash': '4d75c64c777eb036d87dbe18e3d9d70c', 'problem_type_id': 'sample_standard_deviation_computation', 'required_capabilities': ['sample_standard_deviation'], 'classification_source': 'descriptive_statistics_domain_analyzer', 'presentation_mode': 'short_answer', 'answer_contract': {'answer_type': 'expression', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent'}, 'answer_type': 'expression', 'selected_operation': 'compute_sample_standard_deviation', 'domain_operation': 'compute_sample_standard_deviation', 'answer_shape': 'single_numeric', 'fixed_domain_key': 'statistics.descriptive_statistics'}, 'problem_type_id': 'sample_standard_deviation_computation', 'required_capabilities': ['sample_standard_deviation'], 'classification_source': 'descriptive_statistics_domain_analyzer', 'source_hash': '4d75c64c777eb036d87dbe18e3d9d70c', 'presentation_mode': 'short_answer', 'answer_contract': {'answer_type': 'expression', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent'}, 'source_example_id': 3851, 'answer_type': 'expression', 'exact_task_operation': '', 'source_answer_label': '15.2, \\(\\sqrt{15.2}\\)', 'domain_resolution': {'skill_id': 'vh_數學B4_VarianceAndStandardDeviation', 'fixed_domain_key': 'statistics.descriptive_statistics', 'resolution_source': 'derived_capability_match', 'binding_status': 'derived', 'required_capabilities': ['sample_standard_deviation'], 'matched_capabilities': ['sample_standard_deviation'], 'selected_operation': 'sample_standard_deviation_computation', 'registry_revision': '2026-06-23-v1.8', 'domain_module': 'core.domain.statistics.descriptive_statistics_domain', 'entrypoint': 'build_descriptive_statistics_matrix', 'allowed_operations': ['compute_arithmetic_mean_from_raw_values', 'compute_arithmetic_mean_from_frequency_table', 'compute_weighted_mean', 'compute_median_from_raw_values', 'compute_mode_from_raw_values', 'compute_mode_from_frequency_table', 'compute_range', 'compute_population_variance', 'compute_population_standard_deviation', 'compute_sample_variance', 'compute_sample_standard_deviation', 'complete_descriptive_statistics_table', 'compute_quartiles_and_iqr', 'compare_dispersion', 'conceptual_dispersion_judgment'], 'curriculum_profile': 'vocational_high_b'}, 'question_text': '一組樣本資料如下：44、38、37、44、35、36。試求其樣本變異數與樣本標準差。', 'source_answer_text': '15.2, \\(\\sqrt{15.2}\\)', 'raw_values': [44.0, 38.0, 37.0, 44.0, 35.0, 36.0]},
    )
    component_id = str(kwargs.get("component_id") or DEFAULT_COMPONENT_ID or "")
    payload = convert_domain_matrix_to_question_payload(
        matrix,
        presentation_mode=PRESENTATION_MODE,
        answer_type=ANSWER_TYPE,
        problem_type_id=PROBLEM_TYPE_ID,
        component_id=component_id or None,
        textbook_example_id=TEXTBOOK_EXAMPLE_ID or None,
        answer_schema_key="",
        domain_operation="compute_sample_standard_deviation",
        seed=seed,
    )
    if component_id:
        payload["component_id"] = component_id
    payload["seed"] = seed
    return payload
