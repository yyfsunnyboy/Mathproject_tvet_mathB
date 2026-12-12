from __future__ import annotations

from typing import Any

from core.domain.trigonometry_solid_measurement_domain import build_trigonometry_solid_measurement_matrix
from core.gencode.domain_matrix_adapter import convert_domain_matrix_to_question_payload

PRESENTATION_MODE = "short_answer"
ANSWER_TYPE = "expression"
PROBLEM_TYPE_ID = "solve_tower_two_elevation_path_and_river_width"
TEXTBOOK_EXAMPLE_ID = 11695
DEFAULT_COMPONENT_ID = "src_11695" if TEXTBOOK_EXAMPLE_ID else ""


def generate(level: int = 1, seed: int | None = None, **kwargs: Any) -> dict[str, Any]:
    from core.gencode.pipeline_orchestrator import _v3_invoke_domain_entrypoint
    from core.gencode.domain_matrix_adapter import normalize_domain_payload_to_v3_matrix

    norm_context = {
        "skill_id": "vh_數學B2_SubSection_2_2_5",
        "problem_type_id": PROBLEM_TYPE_ID,
        "seed": seed,
        "curriculum_profile": "vocational_high_b",
        "difficulty_profile": "easy",
        "answer_schema_key": "multi_part_scalar",
        "presentation_mode": PRESENTATION_MODE,
        "answer_type": ANSWER_TYPE,
        "fixed_domain_key": "trigonometry.solid_measurement",
    }

    constraints = dict({'v3_induced_spec': {'classification_status': 'resolved', 'skill_id': 'vh_數學B2_SubSection_2_2_5', 'source_example_id': 11695, 'textbook_example_id': 11695, 'source_hash': 'db74ffd6f75d229701af9afe78fab444', 'problem_type_id': 'solve_tower_two_elevation_path_and_river_width', 'required_capabilities': ['solve_tower_two_elevation_path_and_river_width'], 'classification_source': 'phase1_rule_pack', 'presentation_mode': 'short_answer', 'answer_contract': {'answer_type': 'expression', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent'}, 'answer_type': 'expression'}, 'phase1_classification': {'classification_status': 'resolved', 'skill_id': 'vh_數學B2_SubSection_2_2_5', 'source_example_id': 11695, 'textbook_example_id': 11695, 'source_hash': 'db74ffd6f75d229701af9afe78fab444', 'problem_type_id': 'solve_tower_two_elevation_path_and_river_width', 'required_capabilities': ['solve_tower_two_elevation_path_and_river_width'], 'classification_source': 'phase1_rule_pack', 'presentation_mode': 'short_answer', 'answer_contract': {'answer_type': 'expression', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent'}, 'answer_type': 'expression'}, 'problem_type_id': 'solve_tower_two_elevation_path_and_river_width', 'required_capabilities': ['solve_tower_two_elevation_path_and_river_width'], 'classification_source': 'phase1_rule_pack', 'source_hash': 'db74ffd6f75d229701af9afe78fab444', 'presentation_mode': 'short_answer', 'answer_contract': {'answer_type': 'expression', 'checker_key': 'expression_checker', 'equivalence_type': 'algebraic_equivalent'}, 'source_example_id': 11695, 'answer_type': 'expression', 'exact_task_operation': '', 'domain_resolution': {'skill_id': 'vh_數學B2_SubSection_2_2_5', 'fixed_domain_key': 'trigonometry.solid_measurement', 'resolution_source': 'confirmed_binding', 'binding_status': 'confirmed', 'required_capabilities': ['solve_tower_two_elevation_path_and_river_width'], 'matched_capabilities': ['solve_tower_two_elevation_path_and_river_width'], 'selected_operation': 'solve_tower_two_elevation_path_and_river_width', 'registry_revision': '2026-09-10-v1.10', 'domain_module': 'core.domain.trigonometry_solid_measurement_domain', 'entrypoint': 'build_trigonometry_solid_measurement_matrix', 'allowed_operations': ['solve_tower_two_elevation_path_and_river_width', 'solve_height_from_two_elevation_tan_ratios', 'solve_height_from_isosceles_bearing_walk_elevation'], 'curriculum_profile': 'vocational_high_b'}, 'skill_id': 'vh_數學B2_SubSection_2_2_5'})
    constraints["skill_id"] = "vh_數學B2_SubSection_2_2_5"

    matrix = _v3_invoke_domain_entrypoint(
        build_trigonometry_solid_measurement_matrix,
        entrypoint_name="build_trigonometry_solid_measurement_matrix",
        domain_operation="solve_tower_two_elevation_path_and_river_width",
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
        answer_schema_key="multi_part_scalar",
        domain_operation="solve_tower_two_elevation_path_and_river_width",
        seed=seed,
    )
    if component_id:
        payload["component_id"] = component_id
    payload["seed"] = seed
    # A topology-only diagram for this generated question; it is not a source scan.
    payload["visual_spec"] = {
        "kind": "image",
        "required": True,
        "asset_path": "/static/question_assets/vocational/b2/src_11695_tower_river.svg",
        "alt": "A、C 同岸，B 在對岸；AB 垂直 AC，塔頂在 C 正上方。",
        "usage": "practice_scratchpad_background",
    }
    for part in (payload.get("answer_contract") or {}).get("parts", ()):
        key = part.get("key")
        if key in {"AC", "BC", "AB"}:
            label = rf"$\overline{{{key}}}$（公尺）"
            part.update(label=label, display_label=label, math_label=label)
    return payload
