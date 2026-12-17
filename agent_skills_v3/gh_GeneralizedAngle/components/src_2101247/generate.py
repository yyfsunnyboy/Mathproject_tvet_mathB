from __future__ import annotations

from copy import deepcopy
from typing import Any

from core.gencode.registered_operation_dispatch import dispatch_registered_operation
from core.gencode.skill_fixed_domain_authority import resolve_domain_authority

PRESENTATION_MODE = "multiple_inputs"
ANSWER_TYPE = "multi_part"
PROBLEM_TYPE_ID = "robot_heading_and_two_movements"
TEXTBOOK_EXAMPLE_ID = 2101247
DEFAULT_COMPONENT_ID = "src_2101247" if TEXTBOOK_EXAMPLE_ID else ""
SKILL_ID = "gh_GeneralizedAngle"
FIXED_DOMAIN_KEY = "general_high.trigonometry_generalized_angles"
DOMAIN_OPERATION = "robot_heading_and_two_movements"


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

    constraints = _materialize_generation_constraints(dict({'v3_induced_spec': {'classification_status': 'resolved', 'source_hash': 'c49808b2a7d012b55a8602cb574a41c7', 'classification_source': 'isolated_human_reviewed_u11_candidate', 'fixed_domain_key': 'general_high.trigonometry_generalized_angles', 'required_capabilities': ['robot_heading_and_two_movements'], 'domain_operation': 'robot_heading_and_two_movements', 'selected_operation': 'robot_heading_and_two_movements', 'problem_type_id': 'robot_heading_and_two_movements', 'presentation_mode': 'multiple_inputs', 'answer_type': 'multi_part', 'generation_constraints': {'variants': [{'u11_source_givens': [-6, 6, 60, 8, -120, 3]}]}}, 'phase1_classification': {'classification_status': 'resolved', 'source_hash': 'c49808b2a7d012b55a8602cb574a41c7', 'classification_source': 'isolated_human_reviewed_u11_candidate', 'fixed_domain_key': 'general_high.trigonometry_generalized_angles', 'required_capabilities': ['robot_heading_and_two_movements'], 'domain_operation': 'robot_heading_and_two_movements', 'selected_operation': 'robot_heading_and_two_movements', 'problem_type_id': 'robot_heading_and_two_movements', 'presentation_mode': 'multiple_inputs', 'answer_type': 'multi_part', 'generation_constraints': {'variants': [{'u11_source_givens': [-6, 6, 60, 8, -120, 3]}]}}, 'problem_type_id': 'robot_heading_and_two_movements', 'required_capabilities': ['robot_heading_and_two_movements'], 'classification_source': 'isolated_human_reviewed_u11_candidate', 'source_hash': 'c49808b2a7d012b55a8602cb574a41c7', 'presentation_mode': 'multiple_inputs', 'answer_contract': {}, 'generation_constraints': {'variants': [{'u11_source_givens': [-6, 6, 60, 8, -120, 3]}]}, 'exact_task_operation': '', 'source_choices': [{'key': 'A', 'label': 'A', 'text': '所示。\n今將機器人放在坐標平面的原點且面對 \\(x\\) 軸的正向，如圖'}, {'key': 'B', 'label': 'B', 'text': '，試回答下列問題。\n(1)\t想讓機器人抵達 \\(P\\left ( { -6,6 } \\right )\\) 的位置，應該輸入哪個指令？（單選）\n①\\(\\left \\langle { 45{}^\\circ ,\\ 6\\sqrt[] { 2 } } \\right \\rangle\\)\u3000②\\(\\left \\langle { -45{}^\\circ ,\\ 6\\sqrt[] { 2 } } \\right \\rangle\\)\u3000③\\(\\left \\langle { 45{}^\\circ ,\\ -6\\sqrt[] { 2 } } \\right \\rangle\\)\n④\\(\\left \\langle { 135{}^\\circ ,\\ 6\\sqrt[] { 2 } } \\right \\rangle\\)\u3000⑤\\(\\left \\langle { -135{}^\\circ ,\\ 6\\sqrt[] { 2 } } \\right \\rangle\\)。\n(2)\t試求輸入 \\(\\left \\langle { 60{}^\\circ ,8 } \\right \\rangle\\) 後，機器人所在位置A的坐標。\n(3)\t承上題，機器人移動完成後再輸入 \\(\\left \\langle { -120{}^\\circ ,3 } \\right \\rangle\\)，試求完成這兩個指令後，機器人所在位置B的坐標'}], 'domain_resolution': {'skill_id': 'gh_GeneralizedAngle', 'fixed_domain_key': 'general_high.trigonometry_generalized_angles', 'resolution_source': 'confirmed_binding', 'binding_status': 'confirmed', 'required_capabilities': ['robot_heading_and_two_movements'], 'matched_capabilities': ['robot_heading_and_two_movements'], 'selected_operation': 'robot_heading_and_two_movements', 'registry_revision': 'isolated-u11', 'domain_module': 'core.domain.promoted.gh_math2_unit11_trigonometry', 'entrypoint': 'build', 'allowed_operations': ['quadrant_of_angles', 'coterminal_true_false', 'two_points_trig_ratios', 'cosine_from_sine_and_quadrant', 'quadrant_statement', 'quadrant_from_signs_statement', 'coterminal_selection', 'positive_trig_selection', 'half_angle_quadrant_set', 'robot_same_command', 'robot_heading_and_two_movements'], 'curriculum_profile': 'general_high'}, 'skill_id': 'gh_GeneralizedAngle'}), seed)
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
