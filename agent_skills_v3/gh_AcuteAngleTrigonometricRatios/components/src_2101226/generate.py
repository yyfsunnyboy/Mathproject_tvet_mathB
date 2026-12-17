from __future__ import annotations

from copy import deepcopy
from typing import Any

from core.gencode.registered_operation_dispatch import dispatch_registered_operation
from core.gencode.skill_fixed_domain_authority import resolve_domain_authority

PRESENTATION_MODE = "multiple_inputs"
ANSWER_TYPE = "multi_part"
PROBLEM_TYPE_ID = "gh_math2_special_angles_product_and_square_sum"
TEXTBOOK_EXAMPLE_ID = 2101226
DEFAULT_COMPONENT_ID = "src_2101226" if TEXTBOOK_EXAMPLE_ID else ""
SKILL_ID = "gh_AcuteAngleTrigonometricRatios"
FIXED_DOMAIN_KEY = "general_high.math2_trigonometry"
DOMAIN_OPERATION = "gh_math2_special_angles_product_and_square_sum"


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

    constraints = _materialize_generation_constraints(dict({'v3_induced_spec': {'classification_status': 'resolved', 'skill_id': 'gh_AcuteAngleTrigonometricRatios', 'source_example_id': 2101226, 'textbook_example_id': 2101226, 'source_hash': '30c2b94458b2b80733b4a9963c626235', 'problem_type_id': 'gh_math2_special_angles_product_and_square_sum', 'required_capabilities': ['gh_math2_special_angles_product_and_square_sum'], 'classification_source': 'python_skill_classifier', 'presentation_mode': 'multiple_inputs', 'answer_contract': {'answer_type': 'multi_part', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer'}, 'answer_type': 'multi_part'}, 'phase1_classification': {'classification_status': 'resolved', 'skill_id': 'gh_AcuteAngleTrigonometricRatios', 'source_example_id': 2101226, 'textbook_example_id': 2101226, 'source_hash': '30c2b94458b2b80733b4a9963c626235', 'problem_type_id': 'gh_math2_special_angles_product_and_square_sum', 'required_capabilities': ['gh_math2_special_angles_product_and_square_sum'], 'classification_source': 'python_skill_classifier', 'presentation_mode': 'multiple_inputs', 'answer_contract': {'answer_type': 'multi_part', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer'}, 'answer_type': 'multi_part'}, 'problem_type_id': 'gh_math2_special_angles_product_and_square_sum', 'required_capabilities': ['gh_math2_special_angles_product_and_square_sum'], 'classification_source': 'python_skill_classifier', 'source_hash': '30c2b94458b2b80733b4a9963c626235', 'presentation_mode': 'multiple_inputs', 'answer_contract': {'answer_type': 'multi_part', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer'}, 'source_example_id': 2101226, 'answer_type': 'multi_part', 'exact_task_operation': '', 'domain_resolution': {'skill_id': 'gh_AcuteAngleTrigonometricRatios', 'fixed_domain_key': 'general_high.math2_trigonometry', 'resolution_source': 'confirmed_binding', 'binding_status': 'confirmed', 'required_capabilities': ['gh_math2_special_angles_product_and_square_sum'], 'matched_capabilities': ['gh_math2_special_angles_product_and_square_sum'], 'selected_operation': 'gh_math2_special_angles_product_and_square_sum', 'registry_revision': 'isolated_native_rehearsal_v1', 'domain_module': 'core.domain.promoted.gh_math2_unit10_candidate.domain', 'entrypoint': 'build', 'allowed_operations': ['gh_math2_acute_ratios_from_triangle_sides', 'gh_math2_acute_ratios_from_sine', 'gh_math2_trig_shared_diagonal', 'gh_math2_special_sines_and_inverse_angle', 'gh_math2_trig_read_three_triangles', 'gh_math2_acute_ratios_from_cosine', 'gh_math2_trig_altitude_cosine_tangent', 'gh_math2_special_angle_table_and_decimal', 'gh_math2_acute_sine_range_statement', 'gh_math2_acute_complement_tangent_statement', 'gh_math2_trig_altitude_projection_select', 'gh_math2_special_angles_product_and_square_sum'], 'curriculum_profile': 'general_high'}, 'skill_id': 'gh_AcuteAngleTrigonometricRatios'}), seed)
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
