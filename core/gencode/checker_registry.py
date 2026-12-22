from __future__ import annotations

from typing import Any

# Runtime-available checkers (generic registry; not skill-specific).
CHECKER_CAPABILITIES: dict[str, dict[str, Any]] = {
    "choice_label_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "choice_label", "choice"],
        "equivalence_types": ["choice_label", "choice_label_exact"],
        "module": "core.checkers.choice_label_checker",
    },
    "multi_part_answer_checker": {
        "runtime_available": True,
        "answer_types": ["multi_part"],
        "equivalence_types": ["multi_part_answer"],
        "module": "core.checkers.multi_part_answer_checker",
    },
    "integer_checker": {
        "runtime_available": True,
        "answer_types": ["integer", "numeric", "decimal", "number"],
        "equivalence_types": ["numeric_equivalence", "numeric_equal", "numeric_exact", "numeric_tolerance"],
        "module": "pipeline",
    },
    "numeric_checker": {
        "runtime_available": True,
        "answer_types": ["numeric", "decimal", "integer", "number"],
        "equivalence_types": ["numeric_equivalence", "numeric_equal", "numeric_exact", "numeric_tolerance", "numeric_tolerance_equivalence"],
        "module": "pipeline",
    },
    "rational_checker": {
        "runtime_available": True,
        "answer_types": ["fraction", "rational"],
        "equivalence_types": ["fraction_equal", "rational_equivalent"],
        "module": "pipeline",
    },
    "decimal_tolerance_checker": {
        "runtime_available": True,
        "answer_types": ["numeric", "decimal", "integer", "number", "rational"],
        "equivalence_types": ["decimal_tolerance"],
        "module": "pipeline",
    },
    "percentage_checker": {
        "runtime_available": True,
        "answer_types": ["numeric", "decimal", "integer", "number", "rational"],
        "equivalence_types": ["percentage_equivalent"],
        "module": "pipeline",
    },
    "expression_equivalence_checker": {
        "runtime_available": True,
        "answer_types": [
            "numeric_or_radical",
            "radical_number",
            "math_expression",
            "expression",
            "short_answer",
        ],
        "equivalence_types": [
            "radical_equivalence",
            "math_expression_equivalence",
            "algebraic_equivalent",
            "expression_equivalence",
            "factorized_form",
            "required_factorized_form",
        ],
        "module": "pipeline",
    },
    "expression_checker": {
        "runtime_available": True,
        "answer_types": [
            "numeric_or_radical",
            "radical_number",
            "math_expression",
            "expression",
            "short_answer",
        ],
        "equivalence_types": [
            "radical_equivalence",
            "math_expression_equivalence",
            "algebraic_equivalent",
            "expression_equivalence",
            "factorized_form",
            "required_factorized_form",
        ],
        "module": "pipeline",
    },
    "equation_checker": {
        "runtime_available": True,
        "answer_types": ["expression", "equation"],
        "equivalence_types": ["equation_equivalent", "linear_equation_equivalent"],
        "module": "core.checkers.expression_equivalence_checker",
    },
    "linear_equation_equivalent_checker": {
        "runtime_available": True,
        "answer_types": ["equation", "expression", "linear_equation"],
        "equivalence_types": ["linear_equation_equivalent"],
        "module": "core.checkers.linear_equation_equivalent_checker",
    },
    "solution_set_checker": {
        "runtime_available": True,
        "answer_types": ["set", "solution_set", "integer_set", "number_set", "short_answer"],
        "equivalence_types": ["unordered_solution_set", "set_equal"],
        "module": "core.checkers.solution_set_checker",
    },
    "set_checker": {
        "runtime_available": True,
        "answer_types": ["set", "solution_set", "integer_set", "number_set"],
        "equivalence_types": ["unordered_solution_set", "set_equal"],
        "module": "core.checkers.solution_set_checker",
    },
    "interval_checker": {
        "runtime_available": True,
        "answer_types": [
            "interval",
            "union_of_intervals",
            "interval_set",
            "inequality",
            "inequality_solution",
            "real_solution_set",
        ],
        "equivalence_types": ["interval_equivalence", "interval_set", "inequality_solution_equivalence"],
        "module": "core.checkers.interval_checker",
    },
    "inequality_solution_checker": {
        "runtime_available": True,
        "answer_types": [
            "interval",
            "union_of_intervals",
            "interval_set",
            "inequality",
            "inequality_solution",
            "real_solution_set",
        ],
        "equivalence_types": ["interval_equivalence", "interval_set", "inequality_solution_equivalence"],
        "module": "core.checkers.inequality_solution_checker",
    },
    "math3a_u02_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["short_answer", "single_choice", "multi_choice", "multi_part"],
        "equivalence_types": ["math3a_u02_verified"],
        "module": "core.domain.promoted.math3a_u02_trig_graphs.domain",
    },
    "math3a_u03_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["short_answer", "single_choice", "multi_choice", "multi_part"],
        "equivalence_types": ["math3a_u03_verified"],
        "module": "core.domain.promoted.math3a_u03_angle_formulas.domain",
    },
    "math3a_u04_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "multi_part"],
        "equivalence_types": ["math3a_u04_verified"],
        "module": "core.domain.promoted.math3a_u04_superposition.domain",
    },
    "math3a_u05_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "multi_part", "ordered_matching"],
        "equivalence_types": ["math3a_u05_verified"],
        "module": "core.domain.promoted.math3a_u05_exponential_functions.domain",
    },
    "math3a_u06_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_part", "short_answer"],
        "equivalence_types": ["math3a_u06_verified"],
        "module": "core.domain.promoted.math3a_u06_logarithms.domain",
    },
    "math3a_u07_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "ordered_matching", "multi_part", "short_answer"],
        "equivalence_types": ["math3a_u07_verified"],
        "module": "core.domain.promoted.math3a_u07_logarithmic_functions.domain",
    },
    "math4a_u01_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "multi_part", "short_answer", "drawing"],
        "equivalence_types": ["math4a_u01_verified"],
        "module": "core.domain.promoted.math4a_u01_space_concepts.domain",
    },
    "math4a_u02_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "multi_part", "short_answer", "drawing"],
        "equivalence_types": ["math4a_u02_verified"],
        "module": "core.domain.promoted.math4a_u02_space_vector_coordinates.domain",
    },
    "math4a_u03_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "multi_part", "short_answer", "drawing"],
        "equivalence_types": ["math4a_u03_verified"],
        "module": "core.domain.promoted.math4a_u03_space_vector_operations.domain",
    },
    "math4a_u04_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "multi_part", "short_answer"],
        "equivalence_types": ["math4a_u04_verified"],
        "module": "core.domain.promoted.math4a_u04_third_order_determinant.domain",
    },
    "math4a_u05_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "multi_part", "short_answer", "table_fill"],
        "equivalence_types": ["math4a_u05_verified"],
        "module": "core.domain.promoted.math4a_u05_planes_in_space.domain",
    },
    "math4a_u06_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "multi_part", "short_answer", "table_fill"],
        "equivalence_types": ["math4a_u06_verified"],
        "module": "core.domain.promoted.math4a_u06_lines_in_space.domain",
    },
    "math4a_u07_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "multi_part", "short_answer", "table_fill"],
        "equivalence_types": ["math4a_u07_verified"],
        "module": "core.domain.promoted.math4a_u07_conditional_probability.domain",
    },
    "math4a_u08_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "multi_part", "short_answer", "table_fill"],
        "equivalence_types": ["math4a_u08_verified"],
        "module": "core.domain.promoted.math4a_u08_linear_systems.domain",
    },
    "elective_a1_u01_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "multi_part", "short_answer"],
        "equivalence_types": ["elective_a1_u01_verified"],
        "module": "core.domain.promoted.elective_a1_u01_sequence_limits.domain",
    },
    "elective_a1_u02_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "multi_part", "short_answer"],
        "equivalence_types": ["elective_a1_u02_verified"],
        "module": "core.domain.promoted.elective_a1_u02_function_limits.domain",
    },
    "elective_a1_u03_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "multi_part", "short_answer"],
        "equivalence_types": ["elective_a1_u03_verified"],
        "module": "core.domain.promoted.elective_a1_u03_differentiation.domain",
    },
    "elective_a1_u04_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "multi_part", "short_answer"],
        "equivalence_types": ["elective_a1_u04_verified"],
        "module": "core.domain.promoted.elective_a1_u04_function_properties.domain",
    },
    "elective_a1_u05_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "multi_part", "short_answer"],
        "equivalence_types": ["elective_a1_u05_verified"],
        "module": "core.domain.promoted.elective_a1_u05_integration.domain",
    },
    "elective_a1_u06_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "multi_part", "short_answer"],
        "equivalence_types": ["elective_a1_u06_verified"],
        "module": "core.domain.promoted.elective_a1_u06_integral_applications.domain",
    },
    "elective_a2_u01_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "multi_part", "short_answer"],
        "equivalence_types": ["elective_a2_u01_verified"],
        "module": "core.domain.promoted.elective_a2_u01_discrete_random_variables.domain",
    },
    "elective_a2_u02_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "multi_part", "short_answer"],
        "equivalence_types": ["elective_a2_u02_verified"],
        "module": "core.domain.promoted.elective_a2_u02_binomial_geometric.domain",
    },
    "elective_a2_u03_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "multi_part", "short_answer"],
        "equivalence_types": ["elective_a2_u03_verified"],
        "module": "core.domain.promoted.elective_a2_u03_complex_polynomial_roots.domain",
    },
    "elective_a2_u04_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "multi_part", "short_answer"],
        "equivalence_types": ["elective_a2_u04_verified"],
        "module": "core.domain.promoted.elective_a2_u04_complex_geometry.domain",
    },
    "elective_a2_u05_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "multi_part", "short_answer"],
        "equivalence_types": ["elective_a2_u05_verified"],
        "module": "core.domain.promoted.elective_a2_u05_parabola.domain",
    },
    "elective_a2_u06_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "multi_part", "short_answer"],
        "equivalence_types": ["elective_a2_u06_verified"],
        "module": "core.domain.promoted.elective_a2_u06_ellipse.domain",
    },
    "elective_a2_u07_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "multi_part", "short_answer"],
        "equivalence_types": ["elective_a2_u07_verified"],
        "module": "core.domain.promoted.elective_a2_u07_hyperbola.domain",
    },
    "math4a_u10_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_part", "short_answer"],
        "equivalence_types": ["math4a_u10_verified"],
        "module": "core.domain.promoted.math4a_u10_matrix_applications.domain",
    },
    "math4a_u09_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "multi_part", "short_answer", "table_fill"],
        "equivalence_types": ["math4a_u09_verified"],
        "module": "core.domain.promoted.math4a_u09_matrix_operations.domain",
    },
    "math3a_u10_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "ordered_matching", "multi_part", "short_answer"],
        "equivalence_types": ["math3a_u10_verified"],
        "module": "core.domain.promoted.math3a_u10_linear_systems.domain",
    },
    "math3a_u09_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "ordered_matching", "multi_part", "short_answer"],
        "equivalence_types": ["math3a_u09_verified"],
        "module": "core.domain.promoted.math3a_u09_vector_operations.domain",
    },
    "math3a_u08_verified_answer_checker": {
        "runtime_available": True,
        "answer_types": ["single_choice", "multi_choice", "ordered_matching", "multi_part", "short_answer"],
        "equivalence_types": ["math3a_u08_verified"],
        "module": "core.domain.promoted.math3a_u08_plane_vectors.domain",
    },
    "ordered_inequality_checker": {
        "runtime_available": True,
        "answer_types": ["expression", "short_answer"],
        "equivalence_types": ["ordered_inequality"],
        "module": "core.checkers.ordered_inequality_checker",
    },
    "quadrant_checker": {
        "runtime_available": True,
        "answer_types": ["classification", "quadrant_label", "text_label", "category"],
        "equivalence_types": ["normalized_label", "normalized_text_equivalence"],
        "module": "core.checkers.quadrant_checker",
    },
    "coordinate_pair_checker": {
        "runtime_available": True,
        "answer_types": ["ordered_pair", "coordinate_pair", "ordered_tuple", "unordered_tuple"],
        "equivalence_types": ["coordinate_pair_equivalence", "ordered_pair", "ordered_tuple_exact", "unordered_tuple_equivalent"],
        "module": "core.checkers.coordinate_pair_checker",
    },
    "tuple_checker": {
        "runtime_available": True,
        "answer_types": ["ordered_pair", "coordinate_pair", "ordered_tuple", "unordered_tuple"],
        "equivalence_types": ["coordinate_pair_equivalence", "ordered_pair", "ordered_tuple_exact", "unordered_tuple_equivalent"],
        "module": "core.checkers.coordinate_pair_checker",
    },
    "fraction_checker": {
        "runtime_available": True,
        "answer_types": ["fraction"],
        "equivalence_types": ["fraction_equal", "rational_equivalent"],
        "module": "pipeline",
    },
    "text_checker": {
        "runtime_available": True,
        "answer_types": ["short_answer", "text", "table", "text_short"],
        "equivalence_types": ["exact_text", "normalized_text_equivalence", "string_equivalence", "exact_string", "case_insensitive_string"],
        "module": "pipeline",
        "discouraged_for": ["numeric", "numeric_or_radical", "set", "interval"],
    },
    "text_short_checker": {
        "runtime_available": True,
        "answer_types": ["short_answer", "text", "table", "text_short", "expression", "numeric", "numeric_or_radical", "set", "solution_set", "interval", "rational", "integer", "single_choice", "choice"],
        "equivalence_types": ["exact_text", "normalized_text_equivalence", "string_equivalence", "exact_string", "case_insensitive_string", "choice_label"],
        "module": "pipeline",
        "discouraged_for": ["numeric", "numeric_or_radical", "set", "interval"],
    },
    "matrix_checker": {
        "runtime_available": True,
        "answer_types": ["matrix"],
        "equivalence_types": ["matrix_exact"],
        "module": "pipeline",
    },
    "manual_review_checker": {
        "runtime_available": True,
        "answer_types": ["manual_review"],
        "equivalence_types": ["manual_review_or_ai_judged"],
        "module": "pipeline",
    },
    "free_response_drawing_checker": {
        "runtime_available": True,
        "answer_types": ["drawing", "chart_drawing", "graph_drawing", "canvas_drawing"],
        "equivalence_types": ["drawing_equivalence"],
        "module": "core.checkers.free_response_drawing_checker",
    },
    "ai_judged_checker": {
        "runtime_available": True,
        "answer_types": ["manual_review"],
        "equivalence_types": ["manual_review_or_ai_judged"],
        "module": "pipeline",
    },
    "radical_equivalence_checker": {
        "runtime_available": False,
        "answer_types": ["numeric_or_radical", "radical_number"],
        "equivalence_types": ["radical_equivalence"],
        "module": None,
    },
    "line_label_checker": {
        "runtime_available": True,
        "answer_types": ["text_short", "short_answer", "choice", "text"],
        "equivalence_types": ["normalized_line_label"],
        "module": "core.checkers.line_label_checker",
    },
    "unordered_set_checker": {
        "runtime_available": True,
        "answer_types": ["solution_set", "unordered_set", "set", "integer_set", "number_set"],
        "equivalence_types": ["unordered_solution_set", "set_equal"],
        "module": "core.checkers.solution_set_checker",
    },
    "repeating_decimal_checker": {
        "runtime_available": True,
        "answer_types": ["decimal_expansion", "repeating_decimal"],
        "equivalence_types": ["decimal_expansion_exact"],
        "module": "core.checkers.repeating_decimal_checker",
    },
    "simplest_fraction_checker": {
        "runtime_available": True,
        "answer_types": ["fraction", "simplest_fraction"],
        "equivalence_types": ["simplest_fraction_exact"],
        "module": "core.checkers.simplest_fraction_checker",
    },
    "rational_between_bounds_checker": {
        "runtime_available": True,
        "answer_types": ["short_answer", "rational", "rational_between_bounds"],
        "equivalence_types": ["strict_between_bounds"],
        "module": "core.checkers.rational_between_bounds_checker",
    },
    "linear_relation_set_checker": {
        "runtime_available": True,
        "answer_types": ["short_answer", "linear_relation_set", "equation_set", "inequality_system"],
        "equivalence_types": ["linear_relation_set"],
        "module": "core.checkers.linear_relation_set_checker",
    },
    "multi_blank_checker": {
        "runtime_available": True,
        "answer_types": ["multi_part", "multi_blank"],
        "equivalence_types": ["multi_part_answer"],
        "module": "core.checkers.multi_part_answer_checker",
    },
    "table_fill_checker": {
        "runtime_available": True,
        "answer_types": ["multi_part", "table_fill"],
        "equivalence_types": ["multi_part_answer"],
        "module": "core.checkers.multi_part_answer_checker",
    },
}


def select_checker_from_answer_contract(answer_contract: dict[str, Any]) -> tuple[str, str]:
    """Return (checker_key, equivalence_type legacy) from explicit contract fields."""
    ac = answer_contract if isinstance(answer_contract, dict) else {}
    checker = str(ac.get("checker") or ac.get("checker_key") or "").strip()
    equivalence = str(ac.get("answer_equivalence") or ac.get("equivalence_type") or "").strip()
    if checker:
        return checker, equivalence
    answer_type = str(ac.get("answer_type", "")).strip()
    for key, cap in CHECKER_CAPABILITIES.items():
        if not cap.get("runtime_available"):
            continue
        if answer_type in cap.get("answer_types", []):
            eqs = cap.get("equivalence_types", [])
            return key, equivalence or (eqs[0] if eqs else "")
    return "text_checker", equivalence or "exact_text"


def validate_answer_contract_capability(answer_contract: dict[str, Any]) -> dict[str, Any]:
    ac = answer_contract if isinstance(answer_contract, dict) else {}
    checker = str(ac.get("checker") or ac.get("checker_key") or "").strip()
    answer_type = str(ac.get("answer_type", "")).strip()
    equivalence = str(ac.get("answer_equivalence") or ac.get("equivalence_type") or "").strip()
    blockers: list[str] = []
    warnings: list[str] = []

    if not checker:
        blockers.append("checker_contract_missing")
        return {
            "checker_capability_status": "blocked",
            "checker_contract_blockers": blockers,
            "checker_contract_warnings": warnings,
            "selected_checker": "",
        }

    cap = CHECKER_CAPABILITIES.get(checker)
    if not cap:
        blockers.append("checker_contract_missing")
    elif not cap.get("runtime_available"):
        blockers.append("checker_contract_missing")
    else:
        allowed_types = set(cap.get("answer_types", []))
        allowed_eq = set(cap.get("equivalence_types", []))
        if answer_type and answer_type not in allowed_types:
            blockers.append("answer_contract_not_supported")
        if equivalence and allowed_eq and equivalence not in allowed_eq:
            warnings.append("equivalence_type_mismatch")
        discouraged = set(cap.get("discouraged_for", []))
        if answer_type in discouraged:
            warnings.append(f"checker_{checker}_discouraged_for_{answer_type}")

    if checker == "text_checker" and equivalence in {"exact_text", "exact_string"}:
        if answer_type in {
            "numeric",
            "numeric_or_radical",
            "set",
            "solution_set",
            "interval",
            "expression",
        }:
            blockers.append("answer_contract_not_supported")

    status = "blocked" if blockers else ("warn" if warnings else "ok")
    return {
        "checker_capability_status": status,
        "checker_contract_blockers": sorted(set(blockers)),
        "checker_contract_warnings": sorted(set(warnings)),
        "selected_checker": checker,
    }
