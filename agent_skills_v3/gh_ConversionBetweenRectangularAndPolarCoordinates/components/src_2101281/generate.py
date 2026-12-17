from __future__ import annotations

from copy import deepcopy
from typing import Any

from core.gencode.registered_operation_dispatch import dispatch_registered_operation
from core.gencode.skill_fixed_domain_authority import resolve_domain_authority

PRESENTATION_MODE = "multiple_inputs"
ANSWER_TYPE = "multi_part"
PROBLEM_TYPE_ID = "tessellation_scaled_coordinate"
TEXTBOOK_EXAMPLE_ID = 2101281
DEFAULT_COMPONENT_ID = "src_2101281" if TEXTBOOK_EXAMPLE_ID else ""
SKILL_ID = "gh_ConversionBetweenRectangularAndPolarCoordinates"
FIXED_DOMAIN_KEY = "general_high.trigonometry_generalized_angles"
DOMAIN_OPERATION = "tessellation_scaled_coordinate"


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

    constraints = _materialize_generation_constraints(dict({'v3_induced_spec': {'classification_status': 'resolved', 'source_hash': '0e23c34749c129f571fd47fbbe286488', 'classification_source': 'isolated_human_reviewed_u11_candidate', 'fixed_domain_key': 'general_high.trigonometry_generalized_angles', 'required_capabilities': ['tessellation_scaled_coordinate'], 'domain_operation': 'tessellation_scaled_coordinate', 'selected_operation': 'tessellation_scaled_coordinate', 'problem_type_id': 'tessellation_scaled_coordinate', 'presentation_mode': 'multiple_inputs', 'answer_type': 'multi_part', 'generation_constraints': {'variants': [{'u11_source_givens': [1, 0, 1]}]}}, 'phase1_classification': {'classification_status': 'resolved', 'source_hash': '0e23c34749c129f571fd47fbbe286488', 'classification_source': 'isolated_human_reviewed_u11_candidate', 'fixed_domain_key': 'general_high.trigonometry_generalized_angles', 'required_capabilities': ['tessellation_scaled_coordinate'], 'domain_operation': 'tessellation_scaled_coordinate', 'selected_operation': 'tessellation_scaled_coordinate', 'problem_type_id': 'tessellation_scaled_coordinate', 'presentation_mode': 'multiple_inputs', 'answer_type': 'multi_part', 'generation_constraints': {'variants': [{'u11_source_givens': [1, 0, 1]}]}}, 'problem_type_id': 'tessellation_scaled_coordinate', 'required_capabilities': ['tessellation_scaled_coordinate'], 'classification_source': 'isolated_human_reviewed_u11_candidate', 'source_hash': '0e23c34749c129f571fd47fbbe286488', 'presentation_mode': 'multiple_inputs', 'answer_contract': {}, 'generation_constraints': {'variants': [{'u11_source_givens': [1, 0, 1]}]}, 'exact_task_operation': '', 'source_choices': [{'key': 'A', 'label': 'A', 'text': '是利用正方形與正三角形所鋪滿的平面鑲嵌圖形，其中每個頂點都接有三個正三角形和兩個正方形'}, {'key': 'B', 'label': 'B', 'text': '今將其中一個頂點置於坐標平面的原點上，如圖'}, {'key': 'B', 'label': 'B', 'text': '所示。已知A點的坐標為 \\(\\left ( { 0,1 } \\right )\\)，試求下列坐標。\n(1)\tA點的極坐標 \\(\\left[ r_{ 1 } ,\\theta _{ 1 } \\right]\\)，其中 \\(0{}^\\circ \\le \\theta _{ 1 } < 360{}^\\circ\\)。\n(2)\tB點的極坐標 \\(\\left[ r_{ 2 } ,\\theta _{ 2 } \\right]\\)，其中 \\(0{}^\\circ \\le \\theta _{ 2 } < 360{}^\\circ\\)。\n(3)\tB點的直角坐標'}], 'domain_resolution': {'skill_id': 'gh_ConversionBetweenRectangularAndPolarCoordinates', 'fixed_domain_key': 'general_high.trigonometry_generalized_angles', 'resolution_source': 'confirmed_binding', 'binding_status': 'confirmed', 'required_capabilities': ['tessellation_scaled_coordinate'], 'matched_capabilities': ['tessellation_scaled_coordinate'], 'selected_operation': 'tessellation_scaled_coordinate', 'registry_revision': 'isolated-u11', 'domain_module': 'core.domain.promoted.gh_math2_unit11_trigonometry.domain', 'entrypoint': 'build', 'allowed_operations': ['rectangular_polar_conversion', 'rect_polar_axis_reverse', 'polar_plot_read_ab', 'polar_plot_read_cd', 'tessellation_scaled_coordinate'], 'curriculum_profile': 'general_high'}, 'skill_id': 'gh_ConversionBetweenRectangularAndPolarCoordinates'}), seed)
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
