from __future__ import annotations

from copy import deepcopy
from typing import Any

from core.gencode.registered_operation_dispatch import dispatch_registered_operation
from core.gencode.skill_fixed_domain_authority import resolve_domain_authority

PRESENTATION_MODE = "multiple_inputs"
ANSWER_TYPE = "multi_part"
PROBLEM_TYPE_ID = "sss_prescribed_and_smallest_angle"
TEXTBOOK_EXAMPLE_ID = 2101313
DEFAULT_COMPONENT_ID = "src_2101313" if TEXTBOOK_EXAMPLE_ID else ""
SKILL_ID = "gh_CosineRule"
FIXED_DOMAIN_KEY = "geometry.general_high_triangle_calculation"
DOMAIN_OPERATION = "sss_prescribed_and_smallest_angle"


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

    constraints = _materialize_generation_constraints(dict({'v3_induced_spec': {'classification_status': 'resolved', 'skill_id': 'gh_CosineRule', 'source_example_id': 2101313, 'textbook_example_id': 2101313, 'source_hash': '64e5f598aa8ec7fa4f36ef63f1a313e2', 'problem_type_id': 'sss_prescribed_and_smallest_angle', 'required_capabilities': ['sss_prescribed_and_smallest_angle'], 'classification_source': 'python_skill_classifier', 'presentation_mode': 'multiple_inputs', 'answer_contract': {'answer_type': 'multi_part', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer'}, 'answer_type': 'multi_part'}, 'phase1_classification': {'classification_status': 'resolved', 'skill_id': 'gh_CosineRule', 'source_example_id': 2101313, 'textbook_example_id': 2101313, 'source_hash': '64e5f598aa8ec7fa4f36ef63f1a313e2', 'problem_type_id': 'sss_prescribed_and_smallest_angle', 'required_capabilities': ['sss_prescribed_and_smallest_angle'], 'classification_source': 'python_skill_classifier', 'presentation_mode': 'multiple_inputs', 'answer_contract': {'answer_type': 'multi_part', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer'}, 'answer_type': 'multi_part'}, 'problem_type_id': 'sss_prescribed_and_smallest_angle', 'required_capabilities': ['sss_prescribed_and_smallest_angle'], 'classification_source': 'python_skill_classifier', 'source_hash': '64e5f598aa8ec7fa4f36ef63f1a313e2', 'presentation_mode': 'multiple_inputs', 'answer_contract': {'answer_type': 'multi_part', 'checker_key': 'multi_part_answer_checker', 'equivalence_type': 'multi_part_answer'}, 'source_example_id': 2101313, 'answer_type': 'multi_part', 'exact_task_operation': '', 'domain_resolution': {'skill_id': 'gh_CosineRule', 'fixed_domain_key': 'geometry.general_high_triangle_calculation', 'resolution_source': 'confirmed_binding', 'binding_status': 'confirmed', 'required_capabilities': ['sss_prescribed_and_smallest_angle'], 'matched_capabilities': ['sss_prescribed_and_smallest_angle'], 'selected_operation': 'sss_prescribed_and_smallest_angle', 'registry_revision': 'gh-math2-u12-native-review-v1', 'domain_module': 'core.domain.promoted.general_high_math2_triangle', 'entrypoint': 'build', 'allowed_operations': ['sss_prescribed_and_largest_angle', 'sss_prescribed_and_smallest_angle', 'sas_missing_side', 'sas_missing_side', 'sas_missing_side_given_cosine', 'sss_angle_and_median', 'sss_median_only', 'tf_obtuse_opposite_square', 'tf_acute_from_three_sides', 'survey_lake_sas_integer', 'survey_hill_sas_integer', 'helicopter_orthogonal_ground_range', 'sas_area_and_bisector', 'shared_angle_nested_triangles', 'finger_two_cosine_directions'], 'curriculum_profile': 'general_high'}, 'skill_id': 'gh_CosineRule'}), seed)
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
