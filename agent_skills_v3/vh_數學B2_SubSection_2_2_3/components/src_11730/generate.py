from __future__ import annotations

from typing import Any

from core.domain.trigonometry_right_triangle_measurement_domain import build_trigonometry_right_triangle_measurement_matrix
from core.gencode.domain_matrix_adapter import convert_domain_matrix_to_question_payload

PRESENTATION_MODE = "single_choice"
ANSWER_TYPE = "choice"
PROBLEM_TYPE_ID = "solve_two_elevation_horizontal_shift"
TEXTBOOK_EXAMPLE_ID = 11730
DEFAULT_COMPONENT_ID = "src_11730" if TEXTBOOK_EXAMPLE_ID else ""


def generate(level: int = 1, seed: int | None = None, **kwargs: Any) -> dict[str, Any]:
    from core.gencode.pipeline_orchestrator import _v3_invoke_domain_entrypoint
    from core.gencode.domain_matrix_adapter import normalize_domain_payload_to_v3_matrix

    norm_context = {
        "skill_id": "vh_數學B2_SubSection_2_2_3",
        "problem_type_id": PROBLEM_TYPE_ID,
        "seed": seed,
        "curriculum_profile": "vocational_high_b",
        "difficulty_profile": "hard",
        "answer_schema_key": "choice_label",
        "presentation_mode": PRESENTATION_MODE,
        "answer_type": ANSWER_TYPE,
        "fixed_domain_key": "trigonometry.right_triangle_measurement",
    }

    constraints = dict({'v3_induced_spec': {'classification_status': 'resolved', 'skill_id': 'vh_數學B2_SubSection_2_2_3', 'source_example_id': 11730, 'textbook_example_id': 11730, 'source_hash': '226725827d12dea17e1d8f129fddbf33', 'problem_type_id': 'solve_two_elevation_horizontal_shift', 'required_capabilities': ['solve_two_elevation_horizontal_shift'], 'classification_source': 'phase1_rule_pack', 'presentation_mode': 'single_choice', 'answer_contract': {'answer_type': 'choice', 'checker_key': 'choice_label_checker', 'equivalence_type': 'choice_label'}, 'answer_type': 'choice'}, 'phase1_classification': {'classification_status': 'resolved', 'skill_id': 'vh_數學B2_SubSection_2_2_3', 'source_example_id': 11730, 'textbook_example_id': 11730, 'source_hash': '226725827d12dea17e1d8f129fddbf33', 'problem_type_id': 'solve_two_elevation_horizontal_shift', 'required_capabilities': ['solve_two_elevation_horizontal_shift'], 'classification_source': 'phase1_rule_pack', 'presentation_mode': 'single_choice', 'answer_contract': {'answer_type': 'choice', 'checker_key': 'choice_label_checker', 'equivalence_type': 'choice_label'}, 'answer_type': 'choice'}, 'problem_type_id': 'solve_two_elevation_horizontal_shift', 'required_capabilities': ['solve_two_elevation_horizontal_shift'], 'classification_source': 'phase1_rule_pack', 'source_hash': '226725827d12dea17e1d8f129fddbf33', 'presentation_mode': 'single_choice', 'answer_contract': {'answer_type': 'choice', 'checker_key': 'choice_label_checker', 'equivalence_type': 'choice_label'}, 'source_example_id': 11730, 'answer_type': 'choice', 'exact_task_operation': '', 'source_choices': [{'key': 'A', 'label': 'A', 'text': '\\(300\\sqrt[] { 3 }-300\\)公尺'}, {'key': 'B', 'label': 'B', 'text': '300公尺'}, {'key': 'C', 'label': 'C', 'text': '\\(300\\sqrt[] { 3 }\\)公尺'}, {'key': 'D', 'label': 'D', 'text': '\\(300\\sqrt[] { 3 }+300\\)公尺'}], 'domain_resolution': {'skill_id': 'vh_數學B2_SubSection_2_2_3', 'fixed_domain_key': 'trigonometry.right_triangle_measurement', 'resolution_source': 'confirmed_binding', 'binding_status': 'confirmed', 'required_capabilities': ['solve_two_elevation_horizontal_shift'], 'matched_capabilities': ['solve_two_elevation_horizontal_shift'], 'selected_operation': 'solve_two_elevation_horizontal_shift', 'registry_revision': '2026-09-10-v1.10', 'domain_module': 'core.domain.trigonometry_right_triangle_measurement_domain', 'entrypoint': 'build_trigonometry_right_triangle_measurement_matrix', 'allowed_operations': ['solve_height_from_sight_line_elevation', 'solve_adjacent_from_hypotenuse_ground_angle', 'solve_opposite_from_adjacent_elevation', 'solve_horizontal_from_height_elevation', 'solve_horizontal_from_height_depression', 'solve_two_elevation_horizontal_shift', 'solve_two_elevation_unknown_height', 'solve_building_height_with_flagpole_elevations', 'solve_broken_tree_original_height', 'solve_height_decimal_from_sight_line_elevation'], 'curriculum_profile': 'vocational_high_b'}, 'skill_id': 'vh_數學B2_SubSection_2_2_3'})
    constraints["skill_id"] = "vh_數學B2_SubSection_2_2_3"

    matrix = _v3_invoke_domain_entrypoint(
        build_trigonometry_right_triangle_measurement_matrix,
        entrypoint_name="build_trigonometry_right_triangle_measurement_matrix",
        domain_operation="solve_two_elevation_horizontal_shift",
        seed=seed,
        curriculum_profile="vocational_high_b",
        difficulty_profile="hard",
        constraints=constraints,
    )
    matrix = normalize_domain_payload_to_v3_matrix(matrix, norm_context)

    component_id = str(kwargs.get("component_id") or DEFAULT_COMPONENT_ID or "")
    payload = convert_domain_matrix_to_question_payload(
        matrix,
        presentation_mode=PRESENTATION_MODE,
        answer_type=ANSWER_TYPE,
        problem_type_id=PROBLEM_TYPE_ID,
        component_id=component_id or None,
        textbook_example_id=TEXTBOOK_EXAMPLE_ID or None,
        answer_schema_key="choice_label",
        domain_operation="solve_two_elevation_horizontal_shift",
        seed=seed,
    )
    if component_id:
        payload["component_id"] = component_id
    payload["seed"] = seed
    payload["problem_type_id"] = "solve_two_elevation_horizontal_shift_multiple_choice"
    payload.setdefault("metadata", {})["problem_type_id"] = payload["problem_type_id"]
    return payload
