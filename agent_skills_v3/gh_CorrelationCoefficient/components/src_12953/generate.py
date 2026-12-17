from __future__ import annotations

from copy import deepcopy
from typing import Any

from core.gencode.registered_operation_dispatch import dispatch_registered_operation
from core.gencode.skill_fixed_domain_authority import resolve_domain_authority

PRESENTATION_MODE = "short_answer"
ANSWER_TYPE = "rational"
PROBLEM_TYPE_ID = "correlation_from_table"
TEXTBOOK_EXAMPLE_ID = 12953
DEFAULT_COMPONENT_ID = "src_12953" if TEXTBOOK_EXAMPLE_ID else ""
SKILL_ID = "gh_CorrelationCoefficient"
FIXED_DOMAIN_KEY = "statistics.bivariate_descriptive"
DOMAIN_OPERATION = "correlation_from_table"


def _materialize_generation_constraints(raw_constraints: dict[str, Any], seed: int | None) -> dict[str, Any]:
    constraints = deepcopy(raw_constraints)
    generation_constraints = constraints.pop("generation_constraints", None)
    if generation_constraints is None:
        return constraints
    if not isinstance(generation_constraints, dict):
        raise ValueError("generation_constraints must be a dict")
    variants = generation_constraints.get("variants")
    if not isinstance(variants, list) or not variants:
        raise ValueError("generation_constraints.variants must be a non-empty list")
    index = 0 if seed is None else int(seed) % len(variants)
    selected = variants[index]
    if not isinstance(selected, dict):
        raise ValueError("generation_constraints variant must be a dict")
    selected_constraints = selected.get("constraints", selected)
    if not isinstance(selected_constraints, dict):
        raise ValueError("generation_constraints variant constraints must be a dict")
    forbidden = {"answer", "correct_answer", "canonical_answer", "answer_contract", "checker", "checker_key"}
    if forbidden & set(selected_constraints):
        raise ValueError("generation_constraints must not define answer or checker authority")
    constraints.update(deepcopy(selected_constraints))
    return constraints


def generate(level: int = 1, seed: int | None = None, **kwargs: Any) -> dict[str, Any]:
    resolution = resolve_domain_authority(SKILL_ID, selected_operation=DOMAIN_OPERATION)
    if (
        resolution.binding_status != "confirmed"
        or resolution.fixed_domain_key != FIXED_DOMAIN_KEY
        or resolution.selected_operation != DOMAIN_OPERATION
    ):
        raise RuntimeError(
            "domain_binding_mismatch:"
            f"{resolution.binding_status}:{resolution.fixed_domain_key}:{resolution.selected_operation}"
        )

    constraints = _materialize_generation_constraints(dict({'v3_induced_spec': {'fixed_domain_key': 'statistics.bivariate_descriptive', 'required_capabilities': ['correlation_from_table'], 'domain_operation': 'correlation_from_table', 'problem_type_id': 'correlation_from_table', 'presentation_mode': 'short_answer', 'answer_type': 'rational', 'generation_constraints': {'variants': [{'x': [1, 2, 3, 4, 5], 'y': [10, 9, 8, 7, 6], 'scene': 'plain'}, {'x': [3, 10, 11, 12, 14], 'y': [13, 7, 14, 5, 6], 'scene': 'plain'}, {'x': [1, 2, 5, 6, 14], 'y': [11, 2, 11, 12, 16], 'scene': 'plain'}, {'x': [1, 2, 3, 4, 5, 6], 'y': [14, 13, 12, 11, 10, 9], 'scene': 'plain'}, {'x': [2, 3, 4, 9, 11], 'y': [9, 4, 11, 1, 6], 'scene': 'plain'}, {'x': [1, 3, 5, 10, 12], 'y': [13, 9, 2, 11, 4], 'scene': 'plain'}, {'x': [2, 9, 10, 12, 14, 15], 'y': [11, 9, 9, 1, 12, 2], 'scene': 'plain'}, {'x': [3, 6, 7, 12, 15], 'y': [1, 11, 14, 9, 8], 'scene': 'plain'}, {'x': [1, 3, 7, 10, 13], 'y': [4, 10, 16, 6, 1], 'scene': 'plain'}, {'x': [3, 5, 8, 11, 13, 14], 'y': [14, 7, 1, 13, 4, 9], 'scene': 'plain'}, {'x': [3, 4, 7, 9, 11], 'y': [5, 12, 10, 8, 4], 'scene': 'plain'}, {'x': [4, 7, 9, 11, 12], 'y': [8, 4, 9, 5, 12], 'scene': 'plain'}, {'x': [4, 7, 11, 12, 13, 15], 'y': [13, 9, 1, 9, 11, 9], 'scene': 'plain'}, {'x': [4, 5, 6, 7, 8], 'y': [5, 6, 7, 8, 9], 'scene': 'plain'}, {'x': [3, 5, 6, 12, 15], 'y': [8, 13, 13, 6, 1], 'scene': 'plain'}, {'x': [3, 5, 9, 10, 14], 'y': [5, 15, 13, 12, 16], 'scene': 'plain'}, {'x': [3, 5, 7, 10, 11], 'y': [4, 11, 15, 13, 12], 'scene': 'plain'}, {'x': [2, 5, 8, 9, 14, 15], 'y': [9, 1, 5, 10, 16, 8], 'scene': 'plain'}, {'x': [1, 4, 7, 10, 13], 'y': [11, 10, 9, 8, 7], 'scene': 'plain'}, {'x': [1, 2, 5, 7, 11], 'y': [5, 9, 4, 7, 13], 'scene': 'plain'}]}}, 'phase1_classification': {'fixed_domain_key': 'statistics.bivariate_descriptive', 'required_capabilities': ['correlation_from_table'], 'domain_operation': 'correlation_from_table', 'problem_type_id': 'correlation_from_table', 'presentation_mode': 'short_answer', 'answer_type': 'rational', 'generation_constraints': {'variants': [{'x': [1, 2, 3, 4, 5], 'y': [10, 9, 8, 7, 6], 'scene': 'plain'}, {'x': [3, 10, 11, 12, 14], 'y': [13, 7, 14, 5, 6], 'scene': 'plain'}, {'x': [1, 2, 5, 6, 14], 'y': [11, 2, 11, 12, 16], 'scene': 'plain'}, {'x': [1, 2, 3, 4, 5, 6], 'y': [14, 13, 12, 11, 10, 9], 'scene': 'plain'}, {'x': [2, 3, 4, 9, 11], 'y': [9, 4, 11, 1, 6], 'scene': 'plain'}, {'x': [1, 3, 5, 10, 12], 'y': [13, 9, 2, 11, 4], 'scene': 'plain'}, {'x': [2, 9, 10, 12, 14, 15], 'y': [11, 9, 9, 1, 12, 2], 'scene': 'plain'}, {'x': [3, 6, 7, 12, 15], 'y': [1, 11, 14, 9, 8], 'scene': 'plain'}, {'x': [1, 3, 7, 10, 13], 'y': [4, 10, 16, 6, 1], 'scene': 'plain'}, {'x': [3, 5, 8, 11, 13, 14], 'y': [14, 7, 1, 13, 4, 9], 'scene': 'plain'}, {'x': [3, 4, 7, 9, 11], 'y': [5, 12, 10, 8, 4], 'scene': 'plain'}, {'x': [4, 7, 9, 11, 12], 'y': [8, 4, 9, 5, 12], 'scene': 'plain'}, {'x': [4, 7, 11, 12, 13, 15], 'y': [13, 9, 1, 9, 11, 9], 'scene': 'plain'}, {'x': [4, 5, 6, 7, 8], 'y': [5, 6, 7, 8, 9], 'scene': 'plain'}, {'x': [3, 5, 6, 12, 15], 'y': [8, 13, 13, 6, 1], 'scene': 'plain'}, {'x': [3, 5, 9, 10, 14], 'y': [5, 15, 13, 12, 16], 'scene': 'plain'}, {'x': [3, 5, 7, 10, 11], 'y': [4, 11, 15, 13, 12], 'scene': 'plain'}, {'x': [2, 5, 8, 9, 14, 15], 'y': [9, 1, 5, 10, 16, 8], 'scene': 'plain'}, {'x': [1, 4, 7, 10, 13], 'y': [11, 10, 9, 8, 7], 'scene': 'plain'}, {'x': [1, 2, 5, 7, 11], 'y': [5, 9, 4, 7, 13], 'scene': 'plain'}]}}, 'problem_type_id': 'correlation_from_table', 'required_capabilities': ['correlation_from_table'], 'classification_source': '', 'source_hash': '', 'presentation_mode': 'short_answer', 'answer_contract': {}, 'generation_constraints': {'variants': [{'x': [1, 2, 3, 4, 5], 'y': [10, 9, 8, 7, 6], 'scene': 'plain'}, {'x': [3, 10, 11, 12, 14], 'y': [13, 7, 14, 5, 6], 'scene': 'plain'}, {'x': [1, 2, 5, 6, 14], 'y': [11, 2, 11, 12, 16], 'scene': 'plain'}, {'x': [1, 2, 3, 4, 5, 6], 'y': [14, 13, 12, 11, 10, 9], 'scene': 'plain'}, {'x': [2, 3, 4, 9, 11], 'y': [9, 4, 11, 1, 6], 'scene': 'plain'}, {'x': [1, 3, 5, 10, 12], 'y': [13, 9, 2, 11, 4], 'scene': 'plain'}, {'x': [2, 9, 10, 12, 14, 15], 'y': [11, 9, 9, 1, 12, 2], 'scene': 'plain'}, {'x': [3, 6, 7, 12, 15], 'y': [1, 11, 14, 9, 8], 'scene': 'plain'}, {'x': [1, 3, 7, 10, 13], 'y': [4, 10, 16, 6, 1], 'scene': 'plain'}, {'x': [3, 5, 8, 11, 13, 14], 'y': [14, 7, 1, 13, 4, 9], 'scene': 'plain'}, {'x': [3, 4, 7, 9, 11], 'y': [5, 12, 10, 8, 4], 'scene': 'plain'}, {'x': [4, 7, 9, 11, 12], 'y': [8, 4, 9, 5, 12], 'scene': 'plain'}, {'x': [4, 7, 11, 12, 13, 15], 'y': [13, 9, 1, 9, 11, 9], 'scene': 'plain'}, {'x': [4, 5, 6, 7, 8], 'y': [5, 6, 7, 8, 9], 'scene': 'plain'}, {'x': [3, 5, 6, 12, 15], 'y': [8, 13, 13, 6, 1], 'scene': 'plain'}, {'x': [3, 5, 9, 10, 14], 'y': [5, 15, 13, 12, 16], 'scene': 'plain'}, {'x': [3, 5, 7, 10, 11], 'y': [4, 11, 15, 13, 12], 'scene': 'plain'}, {'x': [2, 5, 8, 9, 14, 15], 'y': [9, 1, 5, 10, 16, 8], 'scene': 'plain'}, {'x': [1, 4, 7, 10, 13], 'y': [11, 10, 9, 8, 7], 'scene': 'plain'}, {'x': [1, 2, 5, 7, 11], 'y': [5, 9, 4, 7, 13], 'scene': 'plain'}]}, 'exact_task_operation': '', 'domain_resolution': {'skill_id': 'gh_CorrelationCoefficient', 'fixed_domain_key': 'statistics.bivariate_descriptive', 'resolution_source': 'confirmed_binding', 'binding_status': 'confirmed', 'required_capabilities': ['correlation_from_table'], 'matched_capabilities': ['correlation_from_table'], 'selected_operation': 'correlation_from_table', 'registry_revision': 'promoted-f99c60060e70', 'domain_module': 'core.domain.promoted.bivariate_statistics.bivariate_statistics_domain', 'entrypoint': 'build_bivariate_statistics_matrix', 'allowed_operations': ['correlation_change_add_point', 'correlation_from_table', 'correlation_remove_point', 'correlation_rescale', 'true_false_bivariate'], 'curriculum_profile': 'general_high'}, 'skill_id': 'gh_CorrelationCoefficient'}), seed)
    constraints["skill_id"] = SKILL_ID
    from core.general_high_math2_u9_plot_scaffolds import (
        materialize_perfect_correlation, plot_scaffold_enabled, with_ungraded_scatter_plot,
    )
    preserve_u9_source = plot_scaffold_enabled(TEXTBOOK_EXAMPLE_ID)
    if preserve_u9_source:
        materialize_perfect_correlation(TEXTBOOK_EXAMPLE_ID, seed, constraints)
    _matrix, payload = dispatch_registered_operation(
        resolution.fixed_domain_key,
        DOMAIN_OPERATION,
        seed=seed,
        constraints=constraints,
    )
    component_id = str(kwargs.get("component_id") or DEFAULT_COMPONENT_ID or "")
    if component_id:
        payload["component_id"] = component_id
    payload["skill_id"] = SKILL_ID
    payload["textbook_example_id"] = TEXTBOOK_EXAMPLE_ID
    payload["domain_resolution"] = {
        "fixed_domain_key": resolution.fixed_domain_key,
        "resolution_source": resolution.resolution_source,
        "binding_status": resolution.binding_status,
        "selected_operation": resolution.selected_operation,
        "registry_revision": resolution.registry_revision,
    }
    payload["seed"] = seed
    return with_ungraded_scatter_plot(payload, _matrix) if preserve_u9_source else payload
