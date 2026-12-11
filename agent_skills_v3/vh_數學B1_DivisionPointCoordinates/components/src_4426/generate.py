from __future__ import annotations

from typing import Any

from core.gencode.division_point_slot_engine import generate_division_point_payload
from core.gencode.domain_matrix_adapter import convert_domain_matrix_to_question_payload

PRESENTATION_MODE = "short_answer"
ANSWER_TYPE = "coordinate_pair"
PROBLEM_TYPE_ID = "collinear_trisection_coordinate"
TEXTBOOK_EXAMPLE_ID = 4426
DEFAULT_COMPONENT_ID = "src_4426" if TEXTBOOK_EXAMPLE_ID else ""


def generate(level: int = 1, seed: int | None = None, **kwargs: Any) -> dict[str, Any]:
    from core.gencode.pipeline_orchestrator import _v3_invoke_domain_entrypoint
    from core.gencode.domain_matrix_adapter import normalize_domain_payload_to_v3_matrix

    norm_context = {
        "skill_id": "vh_數學B1_DivisionPointCoordinates",
        "problem_type_id": PROBLEM_TYPE_ID,
        "seed": seed,
        "curriculum_profile": "vocational_high_b",
        "difficulty_profile": "easy",
        "answer_schema_key": "coordinate_pair",
        "presentation_mode": PRESENTATION_MODE,
        "answer_type": ANSWER_TYPE,
        "fixed_domain_key": "coordinate_geometry.division_point_coordinates",
    }

    constraints = dict({'v3_induced_spec': {'classification_status': 'resolved', 'skill_id': 'vh_數學B1_DivisionPointCoordinates', 'source_example_id': 4426, 'textbook_example_id': 4426, 'source_hash': 'd37f2df3b918b1ddc965420e484aa4db', 'problem_type_id': 'collinear_trisection_coordinate', 'required_capabilities': ['collinear_trisection_coordinate'], 'classification_source': 'phase1_rule_pack', 'presentation_mode': 'short_answer', 'answer_contract': {'answer_type': 'coordinate_pair', 'checker_key': 'coordinate_pair_checker', 'equivalence_type': 'coordinate_pair_equivalence'}, 'answer_type': 'coordinate_pair', 'source_topology': {'problem_type_id': 'collinear_trisection_coordinate', 'exact_task_operation': 'collinear_trisection_coordinate', 'required_givens': ['two_segment_endpoints', 'ordered_collinear_points', 'trisection_relation'], 'requested_quantity': ['trisection_point_coordinate'], 'topology_tags': ['coordinate_geometry', 'collinear', 'equal_partition', 'internal_division'], 'answer_schema': 'coordinate_pair', 'presentation_mode': 'short_answer'}, 'required_givens': ['two_segment_endpoints', 'ordered_collinear_points', 'trisection_relation'], 'requested_quantity': ['trisection_point_coordinate'], 'topology_tags': ['coordinate_geometry', 'collinear', 'equal_partition', 'internal_division'], 'answer_schema': 'coordinate_pair'}, 'phase1_classification': {'classification_status': 'resolved', 'skill_id': 'vh_數學B1_DivisionPointCoordinates', 'source_example_id': 4426, 'textbook_example_id': 4426, 'source_hash': 'd37f2df3b918b1ddc965420e484aa4db', 'problem_type_id': 'collinear_trisection_coordinate', 'required_capabilities': ['collinear_trisection_coordinate'], 'classification_source': 'phase1_rule_pack', 'presentation_mode': 'short_answer', 'answer_contract': {'answer_type': 'coordinate_pair', 'checker_key': 'coordinate_pair_checker', 'equivalence_type': 'coordinate_pair_equivalence'}, 'answer_type': 'coordinate_pair', 'source_topology': {'problem_type_id': 'collinear_trisection_coordinate', 'exact_task_operation': 'collinear_trisection_coordinate', 'required_givens': ['two_segment_endpoints', 'ordered_collinear_points', 'trisection_relation'], 'requested_quantity': ['trisection_point_coordinate'], 'topology_tags': ['coordinate_geometry', 'collinear', 'equal_partition', 'internal_division'], 'answer_schema': 'coordinate_pair', 'presentation_mode': 'short_answer'}, 'required_givens': ['two_segment_endpoints', 'ordered_collinear_points', 'trisection_relation'], 'requested_quantity': ['trisection_point_coordinate'], 'topology_tags': ['coordinate_geometry', 'collinear', 'equal_partition', 'internal_division'], 'answer_schema': 'coordinate_pair'}, 'problem_type_id': 'collinear_trisection_coordinate', 'required_capabilities': ['collinear_trisection_coordinate'], 'classification_source': 'phase1_rule_pack', 'source_hash': 'd37f2df3b918b1ddc965420e484aa4db', 'presentation_mode': 'short_answer', 'answer_contract': {'answer_type': 'coordinate_pair', 'checker_key': 'coordinate_pair_checker', 'equivalence_type': 'coordinate_pair_equivalence'}, 'source_example_id': 4426, 'answer_type': 'coordinate_pair', 'exact_task_operation': '', 'domain_resolution': {'skill_id': 'vh_數學B1_DivisionPointCoordinates', 'fixed_domain_key': 'coordinate_geometry.division_point_coordinates', 'resolution_source': 'derived_capability_match', 'binding_status': 'derived', 'required_capabilities': ['collinear_trisection_coordinate'], 'matched_capabilities': ['collinear_trisection_coordinate'], 'selected_operation': 'collinear_trisection_coordinate', 'registry_revision': '2026-06-23-v1.8', 'domain_module': 'core.gencode.division_point_slot_engine', 'entrypoint': 'generate_division_point_payload', 'allowed_operations': ['compute_internal_division_point_coordinates', 'compute_centroid_coordinates', 'compute_section_point_distance_from_origin', 'compute_midpoint_coordinates', 'midpoint_coordinate', 'midpoint_distance_from_origin', 'parallelogram_fourth_vertex', 'centroid_coordinate', 'inverse_centroid_vertex', 'triangle_median_length', 'multi_part_midpoint_application', 'graph_based_tiered_linear_application_multi_part', 'collinear_trisection_coordinate'], 'curriculum_profile': 'vocational_high_b'}, 'skill_id': 'vh_數學B1_DivisionPointCoordinates'})
    constraints["skill_id"] = "vh_數學B1_DivisionPointCoordinates"

    matrix = _v3_invoke_domain_entrypoint(
        generate_division_point_payload,
        entrypoint_name="generate_division_point_payload",
        domain_operation="collinear_trisection_coordinate",
        seed=seed,
        curriculum_profile="vocational_high_b",
        difficulty_profile="easy",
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
        answer_schema_key="coordinate_pair",
        domain_operation="collinear_trisection_coordinate",
        seed=seed,
    )
    if component_id:
        payload["component_id"] = component_id
    payload["seed"] = seed
    payload["problem_type_id"] = "compute_internal_division_point_coordinates"
    payload.setdefault("metadata", {})["template_variant"] = "trisection_2_to_1"
    return payload
