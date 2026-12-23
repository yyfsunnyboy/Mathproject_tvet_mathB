"""Staged B1 and B2 practice without duplicating skills, templates or mastery rows."""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

B1_PREFIX = "vh_數學B1_"
B2_PREFIX = "vh_數學B2_"
REMAINDER_SKILL_ID = B1_PREFIX + "RemainderTheorem"
LABELS = {
    "basic": "基礎",
    "advanced": "進階",
    "assessment": "評量",
}
# Default when the current textbook database does not contain an unambiguous
# tier label. These are teaching defaults, not invented source attributions.
REMAINDER_DEFAULTS = {
    "basic": (
        "remainder_theorem_state_symbolic",
        "remainder_theorem_direct_eval_written",
        "remainder_theorem_power_composition_written",
        "division_algorithm_reconstruct_eval",
        "remainder_theorem_find_params_written",
    ),
    "advanced": (
        "remainder_theorem_shifted_eval_written",
        "remainder_theorem_high_deg_value_written",
        "remainder_theorem_quadratic_divisor",
        "polynomial_remainder_param_solve_written",
        "polynomial_remainder_of_square_divisibility_choice",
        "remainder_theorem_combined_ops_written",
    ),
    "assessment": (
        "remainder_theorem_parity_eval_choice",
        "remainder_theorem_find_single_param_choice",
        "remainder_theorem_high_deg_value_choice",
        "remainder_theorem_find_params_choice",
        "remainder_theorem_combined_ops_choice",
    ),
}


# Teaching fallbacks for groups with no reliable textbook title. Selection is
# by the extra mathematical step (inverse setting, modelling or construction),
# never merely by the presence or number of answer options.
_ADVANCED_TYPES = frozenset({
    "infer_coordinate_signs_from_quadrant_choice",
    "solve_unknown_coordinate_from_two_point_distance",
    "compute_section_point_distance_from_origin",
    "parallelogram_fourth_vertex", "inverse_centroid_vertex",
    "graph_based_tiered_linear_application_multi_part",
    "graph_based_linear_application_inverse", "robust_budget_feasibility_choice",
    "hooke_force_from_reference_choice", "quadratic_translation_and_vertex_features",
    "text_quadratic_vertex_form_translation_to_new_function_short_answer",
    "numeric_quadratic_vertex_or_parameter_computation_written",
    "numeric_quadratic_vertex_or_parameter_computation_multiple_choice",
    "quadratic_extremum_build_model",
    "integer_quadratic_vertex_or_parameter_computation_written",
    "integer_quadratic_vertex_or_parameter_computation_multiple_choice",
    "integer_reverse_quadratic_inequality_coefficients_written",
    "integer_reverse_quadratic_inequality_coefficients_multiple_choice",
    "integer_applied_quadratic_inequality_problem",
    "integer_solve_quadratic_inequality_parameter_range_written",
    "integer_solve_quadratic_inequality_parameter_range_multiple_choice",
    "quadratic_inequality_bounded_geometry_multiple_choice",
    "solve_parameter_from_known_slope_written", "collinear_three_points_parameter_written",
    "parabola_secant_parallel_line_choice", "triangle_right_angle_verification",
    "perpendicular_segments_parameter",
    "write_perpendicular_bisector_from_two_points_written",
    "write_perpendicular_bisector_from_two_points_multiple_choice",
    "write_triangle_median_line_equation",
    "intercept_form_from_intercept_sum_and_slope", "intercept_form_equation_and_triangle_area",
    "perpendicular_condition_parameter", "line_through_intersection_parallel_to_line",
    "solve_general_form_coefficients_from_point_and_slope",
    "compare_line_slopes", "line_through_point_perpendicular_to_line_multiple_choice",
    "compare_point_to_line_distances", "distance_from_point_to_line_parameter_written",
    "triangle_area_with_point_line_distance", "slope_and_point_line_distance_parameter_choice",
    "solve_parameter_from_parallel_distance",
    "polynomial_param_degree_constraint", "polynomial_shifted_basis_eval",
    "factor_theorem_quadratic_factor_params_written", "factor_theorem_reconstruct_poly",
    "factor_theorem_evaluate_from_factor_and_remainder_choice",
    "polynomial_factoring_prime_application", "polynomial_factoring_formula_mixed",
    "rational_expression_arithmetic_coefficient_identity",
    "rational_equation_solve_application", "rational_equation_solve_two_roots_written",
    "rational_equation_solve_exclude_extraneous_root_written",
})
# These reviewed exam components already belong to these runtime Skills.
# Older textbook imports still carry a different DB owner; the component is
# the assessment evidence, without moving the source or any student records.
VERIFIED_EXAM_COMPONENT_SKILLS = {
    4559: "vh_數學B1_PropertiesOfParallelLines",
    11697: "vh_數學B2_SubSection_2_2_3",
    12160: "vh_數學B3_SubSection_4_2_1",
}

_ASSESSMENT_KINDS = frozenset({"test", "self_assessment", "assessment", "comprehensive", "exam_practice"})

# B2 fallbacks by actual additional mathematical operation, only when
# active textbook rows and archived source descriptions are ambiguous or absent.
_B2_ADVANCED_TYPES = frozenset({
    "compute_chord_and_arc_length", "solve_acute_trig_constraints",
    "solve_acute_trig_combinations_from_ratio",
    "solve_acute_trig_product_difference_from_sum",
    "solve_signed_trig_constraints", "classify_trig_derived_point_quadrant",
    "solve_arbitrary_angle_vertical_projection", "solve_trig_value_quadratic_constraint",
    "classify_trig_expression_sign_change", "analyze_affine_transformed_trig_graph",
    "analyze_tangent_absolute_graph_period", "count_sine_cosine_intersections",
    "solve_side_and_circumradius_by_sines", "compute_circumradius_from_three_sides",
    "solve_detour_extra_distance_by_cosines", "solve_two_elevation_horizontal_shift",
    "solve_two_elevation_unknown_height", "solve_broken_tree_original_height",
    "solve_building_height_with_flagpole_elevations", "solve_tower_two_elevation_path_and_river_width",
    "solve_height_from_two_elevation_tan_ratios", "solve_height_from_isosceles_bearing_walk_elevation",
    "solve_section_coefficient_pair", "express_section_point_vector",
    "solve_parallelogram_fourth_vertex", "compute_triangle_perimeter_from_two_vectors",
    "compute_triangle_chain_and_perimeter", "solve_point_from_vector_combination",
    "solve_unknown_vector_linear_equation", "solve_parallel_then_magnitude",
    "solve_navigation_heading_correction", "compute_regular_polygon_edge_dot",
    "compute_dot_identity_multipart", "compute_midpoint_dot_product",
    "solve_perpendicular_composite_parameter", "expand_perpendicular_dot_product",
    "solve_angle_from_magnitude_identity", "circle_origin_through_lines_intersection",
    "circle_center_on_axis_area", "circle_through_three_points", "circle_center_tangent_to_line",
    "solve_circle_parameter_range", "solve_point_circle_parameter_range",
    "solve_line_circle_parameter_range", "solve_line_circle_relation_ranges_multipart",
    "solve_line_circle_tangent_parameter", "solve_axis_tangent_parameter",
    "count_line_vs_two_circles_intersections", "compute_storm_path_length_in_circle",
    "compute_triangle_center_chord_area", "tangents_parallel_to_line",
    "tangents_perpendicular_to_line", "compute_tangents_from_point_quad_area",
})


@lru_cache(maxsize=1)
def _b2_archived_stages() -> dict[int, frozenset[str]]:
    source = Path(__file__).with_name("b2_practice_stage_sources.json")
    records = json.loads(source.read_text(encoding="utf-8"))["stages"]
    return {int(eid): frozenset(stages) for eid, stages in records.items()}


def _is_b2_advanced(pt: str) -> bool:
    base = re.sub(r"_(?:multiple_choice|single_choice|mcq|choice|written)$", "", pt)
    return base in _B2_ADVANCED_TYPES



def is_staged_skill(skill_id: str) -> bool:
    from core.practice_type_mastery import is_b1_type_mastery_skill

    return is_b1_type_mastery_skill(skill_id)


def stage_progress_label(stages: list[dict[str, Any]]) -> str:
    return "｜".join(f"{row['label']} {row['mastered']}/{row['total']}" for row in stages)


def source_stage(title: str, source_type: str = "") -> str | None:
    """Read explicit textbook labels; generic 'test', '習題' or options are not evidence."""
    title = str(title or "").partition("|")[0].strip()
    source_type = str(source_type or "").strip().lower()
    if "自我評量" in title or "綜合練習" in title:
        return "assessment"
    if "基礎題" in title or "基礎練習" in title:
        return "basic"
    if "進階題" in title or "進階練習" in title:
        return "advanced"
    if not any(word in title for word in ("模擬", "仿", "補給站", "類題")) and re.search(
        r"(?:(?<!\d)\d{2,3}\s*(?:學年度|年度|年)?\s*統測|^統測歷屆|^歷屆統測|^統測題(?:\s|$))", title
    ):
        return "exam"
    return {
        "basic_exercise": "basic", "advanced_exercise": "advanced",
        "self_assessment": "assessment",
    }.get(source_type)


def practice_stages(skill_id: str, type_states: list[dict[str, Any]]) -> list[dict[str, Any]]:
    from flask import has_app_context
    from sqlalchemy.exc import OperationalError
    from core.practice_type_rotation import get_practice_type_pool
    from core.practice_type_mastery import STATUS_MASTERED, normalize_type_id
    from models import TextbookExample, db

    states = {row["problem_type_id"]: row for row in type_states}
    if not states or not is_staged_skill(skill_id):
        return []
    from core.general_high_practice_policy import general_high_stage_routes

    reviewed_general = general_high_stage_routes(skill_id) if skill_id.startswith("gh_") else {}
    explicit_stages: dict[str, str] = {pt: stage for pt, (stage, _) in reviewed_general.items()}
    if skill_id.startswith("jh_"):
        from core.junior_kangxuan_11_runtime import routes
        explicit_stages = routes(skill_id)
    if skill_id.startswith("vh_數學B4_"):
        from core.b4_practice_policy import b4_staged_types
        explicit_stages = b4_staged_types(skill_id)
    pool: dict[str, list[dict[str, Any]]] = {}
    runtime_pool = {} if explicit_stages else get_practice_type_pool(skill_id)
    for key, templates in runtime_pool.items():
        pool.setdefault(normalize_type_id(key), []).extend(templates)
    evidence_types: dict[str, set[str]] = {}
    by_id = {
        int(row["textbook_example_id"]): pt
        for pt, templates in pool.items()
        for row in templates if row.get("textbook_example_id")
    }
    b2 = skill_id.startswith(B2_PREFIX)
    b3 = skill_id.startswith("vh_數學B3_")
    explicit_ids: set[int] = set()
    b3_source_labels: dict[int, tuple[str, str]] = {}
    if has_app_context():
        if by_id:
            try:
                query = db.session.query(
                    TextbookExample.id, TextbookExample.source_description, TextbookExample.problem_type,
                ).filter(TextbookExample.skill_id == skill_id, TextbookExample.id.in_(by_id))
                if b3:
                    query = query.filter(TextbookExample.source_volume == "數學B3")
                for eid, title, source_type in query.all():
                    if b3:
                        b3_source_labels[int(eid)] = (title, source_type)
                    if label := source_stage(title, source_type):
                        explicit_ids.add(int(eid))
                        evidence_types.setdefault(by_id[int(eid)], set()).add(label)
            except OperationalError:
                pass

    if not b3:
        for eid, pt in by_id.items():
            if VERIFIED_EXAM_COMPONENT_SKILLS.get(eid) == skill_id:
                explicit_ids.add(eid)
                evidence_types.setdefault(pt, set()).add("assessment")

    if b2:
        archived = _b2_archived_stages()
        for eid in by_id.keys() - explicit_ids:
            if eid in archived:
                evidence_types.setdefault(by_id[eid], set()).update(archived[eid])

    # The pilot order is preserved; the rest follows the published generator
    # order (which normally follows textbook order). Mastery IDs remain unique.
    preferred = (
        {pt: stage for stage, types in REMAINDER_DEFAULTS.items() for pt in types}
        if skill_id == REMAINDER_SKILL_ID else {}
    )
    order = dict.fromkeys([*preferred, *pool, *states])
    grouped: dict[str, list[str]] = {key: [] for key in LABELS}
    for pt in order:
        if pt not in states:
            continue
        candidates = pool.get(pt, [])
        if explicit_stages:
            if pt in explicit_stages:
                grouped[explicit_stages[pt]].append(pt)
            continue
        if b3:
            from core.b3_practice_policy import stage_for_b3_type

            stage = stage_for_b3_type(skill_id, candidates, b3_source_labels)
            grouped[stage].append(pt)
            continue
        could_assess = bool(candidates) and all(
            str(row.get("source_kind") or "").lower() in _ASSESSMENT_KINDS for row in candidates
        )
        default = preferred.get(pt, "assessment" if could_assess else (
            "advanced" if pt in _ADVANCED_TYPES or (b2 and _is_b2_advanced(pt)) else "basic"
        ))
        evidence = {"assessment" if stage == "exam" else stage for stage in evidence_types.get(pt, set())}
        # Conflicting labels don't split a single type across two counters.
        stage = next(iter(evidence)) if len(evidence) == 1 else default
        grouped[stage].append(pt)

    result = []
    unlocked = True
    for key, label in LABELS.items():
        types = grouped[key]
        mastered = [
            pt for pt in types
            if states[pt].get("navigation_status", states[pt]["status"]) == STATUS_MASTERED
        ]
        actual_mastered = [pt for pt in types if states[pt]["status"] == STATUS_MASTERED]
        result.append({
            "id": key, "label": label, "mastered": len(actual_mastered), "total": len(types),
            "complete": bool(types) and len(mastered) == len(types), "unlocked": bool(types) and unlocked,
            "types": types, "pending": [pt for pt in types if pt not in mastered],
        })
        if types and len(mastered) != len(types):
            unlocked = False
    return result


def pick_stage(stages: list[dict[str, Any]], review_id: str = "") -> dict[str, Any] | None:
    actual = [stage for stage in stages if stage["total"]]
    if review_id:
        return next((stage for stage in actual if stage["id"] == review_id and stage["unlocked"]), None)
    return next((stage for stage in actual if not stage["complete"]), actual[-1] if actual else None)
