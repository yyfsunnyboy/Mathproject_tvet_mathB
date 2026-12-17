from __future__ import annotations

from copy import deepcopy
from typing import Any

from core.gencode.registered_operation_dispatch import dispatch_registered_operation
from core.gencode.skill_fixed_domain_authority import resolve_domain_authority

PRESENTATION_MODE = "single_choice"
ANSWER_TYPE = "single_choice"
PROBLEM_TYPE_ID = "robot_same_command"
TEXTBOOK_EXAMPLE_ID = 2101251
DEFAULT_COMPONENT_ID = "src_2101251" if TEXTBOOK_EXAMPLE_ID else ""
SKILL_ID = "gh_GeneralizedAngle"
FIXED_DOMAIN_KEY = "general_high.trigonometry_generalized_angles"
DOMAIN_OPERATION = "robot_same_command"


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

    constraints = _materialize_generation_constraints(dict({'v3_induced_spec': {'classification_status': 'resolved', 'source_hash': 'be46a4b005911dca7ca28f61a3b6c853', 'classification_source': 'isolated_human_reviewed_u11_candidate', 'fixed_domain_key': 'general_high.trigonometry_generalized_angles', 'required_capabilities': ['robot_same_command'], 'domain_operation': 'robot_same_command', 'selected_operation': 'robot_same_command', 'problem_type_id': 'robot_same_command', 'presentation_mode': 'single_choice', 'answer_type': 'single_choice', 'generation_constraints': {'variants': [{'u11_source_givens': [-70, 5, 70, 290, 110, -250]}]}, 'source_dependency': {'kind': 'continues_example', 'example_title': '例題2', 'example_id': 2101247, 'needs': ['example_text', 'example_figure'], 'source_setup_text': '科技公司設計一機器人，輸入指令 \\(\\left \\langle { \\theta ,r } \\right \\rangle\\)（其中 \\(r\\ge 0\\)）後，機器人會先旋轉角度 \\(\\left | { \\theta } \\right |\\)（若θ為正則逆時針方向旋轉；若θ為負則順時針方向旋轉），再朝其面對的方向往前直線移動r單位。例如輸入 \\(\\left \\langle { -70{}^\\circ ,5 } \\right \\rangle\\) 後，機器人會先順時針方向旋轉 \\(70{}^\\circ\\) 後，再往前直線移動 \\(5\\) 單位，如圖(a)所示。\n今將機器人放在坐標平面的原點且面對 \\(x\\) 軸的正向，如圖(b)，試回答下列問題。', 'source_setup_has_figure': True, 'self_contained_required': True, 'fingerprint': '3494d397e74fbd74878026d6bb5914136cbdc6da79645741fd02c10b321fcdd9', 'provenance': {'dependent_row_id': 2101251, 'example_id': 2101247, 'example_title': '例題2', 'example_anchor_id': 'general_2_section_example_002_005', 'example_problem_text_sha256': '434a5786cf49f18333b7efaec56be334564589c7563bbb331353a7f0a7bd85d5'}}}, 'phase1_classification': {'classification_status': 'resolved', 'source_hash': 'be46a4b005911dca7ca28f61a3b6c853', 'classification_source': 'isolated_human_reviewed_u11_candidate', 'fixed_domain_key': 'general_high.trigonometry_generalized_angles', 'required_capabilities': ['robot_same_command'], 'domain_operation': 'robot_same_command', 'selected_operation': 'robot_same_command', 'problem_type_id': 'robot_same_command', 'presentation_mode': 'single_choice', 'answer_type': 'single_choice', 'generation_constraints': {'variants': [{'u11_source_givens': [-70, 5, 70, 290, 110, -250]}]}, 'source_dependency': {'kind': 'continues_example', 'example_title': '例題2', 'example_id': 2101247, 'needs': ['example_text', 'example_figure'], 'source_setup_text': '科技公司設計一機器人，輸入指令 \\(\\left \\langle { \\theta ,r } \\right \\rangle\\)（其中 \\(r\\ge 0\\)）後，機器人會先旋轉角度 \\(\\left | { \\theta } \\right |\\)（若θ為正則逆時針方向旋轉；若θ為負則順時針方向旋轉），再朝其面對的方向往前直線移動r單位。例如輸入 \\(\\left \\langle { -70{}^\\circ ,5 } \\right \\rangle\\) 後，機器人會先順時針方向旋轉 \\(70{}^\\circ\\) 後，再往前直線移動 \\(5\\) 單位，如圖(a)所示。\n今將機器人放在坐標平面的原點且面對 \\(x\\) 軸的正向，如圖(b)，試回答下列問題。', 'source_setup_has_figure': True, 'self_contained_required': True, 'fingerprint': '3494d397e74fbd74878026d6bb5914136cbdc6da79645741fd02c10b321fcdd9', 'provenance': {'dependent_row_id': 2101251, 'example_id': 2101247, 'example_title': '例題2', 'example_anchor_id': 'general_2_section_example_002_005', 'example_problem_text_sha256': '434a5786cf49f18333b7efaec56be334564589c7563bbb331353a7f0a7bd85d5'}}}, 'problem_type_id': 'robot_same_command', 'required_capabilities': ['robot_same_command'], 'classification_source': 'isolated_human_reviewed_u11_candidate', 'source_hash': 'be46a4b005911dca7ca28f61a3b6c853', 'presentation_mode': 'single_choice', 'answer_contract': {}, 'generation_constraints': {'variants': [{'u11_source_givens': [-70, 5, 70, 290, 110, -250]}]}, 'exact_task_operation': '', 'domain_resolution': {'skill_id': 'gh_GeneralizedAngle', 'fixed_domain_key': 'general_high.trigonometry_generalized_angles', 'resolution_source': 'confirmed_binding', 'binding_status': 'confirmed', 'required_capabilities': ['robot_same_command'], 'matched_capabilities': ['robot_same_command'], 'selected_operation': 'robot_same_command', 'registry_revision': 'isolated-u11', 'domain_module': 'core.domain.promoted.gh_math2_unit11_trigonometry', 'entrypoint': 'build', 'allowed_operations': ['quadrant_of_angles', 'coterminal_true_false', 'two_points_trig_ratios', 'cosine_from_sine_and_quadrant', 'quadrant_statement', 'quadrant_from_signs_statement', 'coterminal_selection', 'positive_trig_selection', 'half_angle_quadrant_set', 'robot_same_command'], 'curriculum_profile': 'general_high'}, 'skill_id': 'gh_GeneralizedAngle'}), seed)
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
