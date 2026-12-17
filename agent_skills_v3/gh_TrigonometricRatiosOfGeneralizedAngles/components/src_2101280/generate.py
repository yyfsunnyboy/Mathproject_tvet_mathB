from __future__ import annotations

from copy import deepcopy
from typing import Any

from core.gencode.registered_operation_dispatch import dispatch_registered_operation
from core.gencode.skill_fixed_domain_authority import resolve_domain_authority

PRESENTATION_MODE = "short_answer"
ANSWER_TYPE = "solution_set"
PROBLEM_TYPE_ID = "obtuse_projection_diagram"
TEXTBOOK_EXAMPLE_ID = 2101280
DEFAULT_COMPONENT_ID = "src_2101280" if TEXTBOOK_EXAMPLE_ID else ""
SKILL_ID = "gh_TrigonometricRatiosOfGeneralizedAngles"
FIXED_DOMAIN_KEY = "general_high.trigonometry_generalized_angles"
DOMAIN_OPERATION = "obtuse_projection_diagram"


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

    constraints = _materialize_generation_constraints(dict({'v3_induced_spec': {'classification_status': 'resolved', 'source_hash': '8bc3d737b17c8871503eb9177f38f1aa', 'classification_source': 'isolated_human_reviewed_u11_candidate', 'fixed_domain_key': 'general_high.trigonometry_generalized_angles', 'required_capabilities': ['obtuse_projection_diagram'], 'domain_operation': 'obtuse_projection_diagram', 'selected_operation': 'obtuse_projection_diagram', 'problem_type_id': 'obtuse_projection_diagram', 'presentation_mode': 'short_answer', 'answer_type': 'solution_set', 'generation_constraints': {'variants': [{'u11_source_givens': [3, 5, 4, 0, 1, 2, 3]}]}}, 'phase1_classification': {'classification_status': 'resolved', 'source_hash': '8bc3d737b17c8871503eb9177f38f1aa', 'classification_source': 'isolated_human_reviewed_u11_candidate', 'fixed_domain_key': 'general_high.trigonometry_generalized_angles', 'required_capabilities': ['obtuse_projection_diagram'], 'domain_operation': 'obtuse_projection_diagram', 'selected_operation': 'obtuse_projection_diagram', 'problem_type_id': 'obtuse_projection_diagram', 'presentation_mode': 'short_answer', 'answer_type': 'solution_set', 'generation_constraints': {'variants': [{'u11_source_givens': [3, 5, 4, 0, 1, 2, 3]}]}}, 'problem_type_id': 'obtuse_projection_diagram', 'required_capabilities': ['obtuse_projection_diagram'], 'classification_source': 'isolated_human_reviewed_u11_candidate', 'source_hash': '8bc3d737b17c8871503eb9177f38f1aa', 'presentation_mode': 'short_answer', 'answer_contract': {}, 'generation_constraints': {'variants': [{'u11_source_givens': [3, 5, 4, 0, 1, 2, 3]}]}, 'exact_task_operation': '', 'domain_resolution': {'skill_id': 'gh_TrigonometricRatiosOfGeneralizedAngles', 'fixed_domain_key': 'general_high.trigonometry_generalized_angles', 'resolution_source': 'confirmed_binding', 'binding_status': 'confirmed', 'required_capabilities': ['obtuse_projection_diagram'], 'matched_capabilities': ['obtuse_projection_diagram'], 'selected_operation': 'obtuse_projection_diagram', 'registry_revision': 'isolated-u11', 'domain_module': 'core.domain.promoted.gh_math2_unit11_trigonometry.domain', 'entrypoint': 'build', 'allowed_operations': ['trig_ratios_from_point', 'calculator_trig_rounding', 'exact_positive_reference_angle', 'exact_negative_reference_angle', 'trig_axis_values', 'quadrant_from_sign_pair', 'remaining_trig_ratios', 'exact_revolution_reduction', 'exact_trig_conversion', 'two_points_trig_ratios', 'cosine_from_sine_and_quadrant', 'shifted_ratios_from_known_sine', 'compare_sine_with_ties', 'calculator_sine_cosine_pair', 'remaining_trig_given_sine', 'positive_trig_selection', 'trig_equality_given_linear_combination', 'exact_mixed_angle_four', 'axis_trig_table', 'compound_exact_trig_subexpressions', 'obtuse_projection_diagram'], 'curriculum_profile': 'general_high'}, 'skill_id': 'gh_TrigonometricRatiosOfGeneralizedAngles'}), seed)
    constraints["skill_id"] = SKILL_ID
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
    return payload
