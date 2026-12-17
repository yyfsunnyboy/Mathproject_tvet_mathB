from __future__ import annotations

from copy import deepcopy
from typing import Any

from core.gencode.registered_operation_dispatch import dispatch_registered_operation
from core.gencode.skill_fixed_domain_authority import resolve_domain_authority

PRESENTATION_MODE = "single_choice"
ANSWER_TYPE = "single_choice"
PROBLEM_TYPE_ID = "gh_math2_acute_complementary_sine_square_statement"
TEXTBOOK_EXAMPLE_ID = 2101237
DEFAULT_COMPONENT_ID = "src_2101237" if TEXTBOOK_EXAMPLE_ID else ""
SKILL_ID = "gh_BasicTrigonometricIdentities"
FIXED_DOMAIN_KEY = "general_high.math2_trigonometry"
DOMAIN_OPERATION = "gh_math2_acute_complementary_sine_square_statement"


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

    constraints = _materialize_generation_constraints(dict({'v3_induced_spec': {'classification_status': 'resolved', 'skill_id': 'gh_BasicTrigonometricIdentities', 'source_example_id': 2101237, 'textbook_example_id': 2101237, 'source_hash': 'ba75137481c28180642d92614f170cc1', 'problem_type_id': 'gh_math2_acute_complementary_sine_square_statement', 'required_capabilities': ['gh_math2_acute_complementary_sine_square_statement'], 'classification_source': 'python_skill_classifier', 'presentation_mode': 'single_choice', 'answer_contract': {'answer_type': 'single_choice', 'checker_key': 'choice_label_checker', 'equivalence_type': 'choice_label'}, 'answer_type': 'single_choice'}, 'phase1_classification': {'classification_status': 'resolved', 'skill_id': 'gh_BasicTrigonometricIdentities', 'source_example_id': 2101237, 'textbook_example_id': 2101237, 'source_hash': 'ba75137481c28180642d92614f170cc1', 'problem_type_id': 'gh_math2_acute_complementary_sine_square_statement', 'required_capabilities': ['gh_math2_acute_complementary_sine_square_statement'], 'classification_source': 'python_skill_classifier', 'presentation_mode': 'single_choice', 'answer_contract': {'answer_type': 'single_choice', 'checker_key': 'choice_label_checker', 'equivalence_type': 'choice_label'}, 'answer_type': 'single_choice'}, 'problem_type_id': 'gh_math2_acute_complementary_sine_square_statement', 'required_capabilities': ['gh_math2_acute_complementary_sine_square_statement'], 'classification_source': 'python_skill_classifier', 'source_hash': 'ba75137481c28180642d92614f170cc1', 'presentation_mode': 'single_choice', 'answer_contract': {'answer_type': 'single_choice', 'checker_key': 'choice_label_checker', 'equivalence_type': 'choice_label'}, 'source_example_id': 2101237, 'answer_type': 'single_choice', 'exact_task_operation': '', 'domain_resolution': {'skill_id': 'gh_BasicTrigonometricIdentities', 'fixed_domain_key': 'general_high.math2_trigonometry', 'resolution_source': 'confirmed_binding', 'binding_status': 'confirmed', 'required_capabilities': ['gh_math2_acute_complementary_sine_square_statement'], 'matched_capabilities': ['gh_math2_acute_complementary_sine_square_statement'], 'selected_operation': 'gh_math2_acute_complementary_sine_square_statement', 'registry_revision': 'isolated_native_rehearsal_v1', 'domain_module': 'core.domain.promoted.gh_math2_unit10_candidate.domain', 'entrypoint': 'build', 'allowed_operations': ['gh_math2_acute_cofunction_and_reciprocal_identities', 'gh_math2_acute_sum_to_product_and_cube_sum', 'gh_math2_parallel_sun_rays_shadow_height', 'gh_math2_sign_top_bottom_elevations', 'gh_math2_trig_complement_identity_select', 'gh_math2_paired_complement_and_reciprocal_squares', 'gh_math2_acute_difference_to_product_sum_and_cube_difference', 'gh_math2_slope_rise_floor_choice', 'gh_math2_two_observation_positions_height', 'gh_math2_acute_sin_cos_square_statement', 'gh_math2_acute_complementary_sine_square_statement', 'gh_math2_acute_ratios_from_cosine', 'gh_math2_binomial_cancellation_and_cofunction_product', 'gh_math2_acute_sum_to_reciprocal_ratios', 'gh_math2_reverse_bridge_horizontal_extension', 'gh_math2_trig_altitude_two_sines', 'gh_math2_trig_angle_bisector_construction', 'gh_math2_symbolic_acute_sine_to_cosine_tangent', 'gh_math2_from_two_depressions_tree_height'], 'curriculum_profile': 'general_high'}, 'skill_id': 'gh_BasicTrigonometricIdentities'}), seed)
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
