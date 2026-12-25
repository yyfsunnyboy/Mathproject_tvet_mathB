"""Derive a small input palette from a trusted, server-side question.

The browser gets only predefined groups of keys, never the answer, digits
from it, the direction of a relation, or a filled-in expression.
"""
from __future__ import annotations

import re
from typing import Any


_VOCATIONAL = re.compile(r"^vh_數學B[1234]_")
_NO_KEYBOARD = {"choice", "single_choice", "multiple_choice", "multi_choice", "drawing", "graph_drawing", "handwriting", "handwriting_drawing"}
_MATH3A_U01_SKILLS = {
    "gh_DefinitionOfRadianMeasure",
    "gh_ArcLengthAndAreaOfASector",
    "gh_TrigonometricRatiosInRadians",
}
_MODE_KEYS = ("presentation_mode", "response_mode", "answer_type", "answer_input_type")


def _response_modes(*sources: dict[str, Any]) -> set[str]:
    return {
        str(source.get(key) or "").strip().lower()
        for source in sources for key in _MODE_KEYS
    } - {""}


_TRIG = re.compile(r"(?<![A-Za-z])(?:a?(?:sin|cos|tan)|cot|sec|csc|theta|pi|deg|rad)(?![A-Za-z])|[πθ°∠]|角度|弧度|三角")
_LOG = re.compile(r"(?<![A-Za-z])(?:log|ln)(?![A-Za-z])|對數")
_REL = re.compile(r"[<>≤≥≠]|\\(?:leq?|geq?|lt|gt|neq?)\b")
_INTERVAL = re.compile(r"[∞∪∩\[\]]|(?<![A-Za-z])(?:oo|inf)(?![A-Za-z])|\\(?:cup|cap|infty)\b")


def _leaves(value: Any):
    if isinstance(value, dict):
        for item in value.values():
            yield from _leaves(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from _leaves(item)
    elif isinstance(value, (str, int, float)):
        yield str(value)


def keyboard_shortcut_groups(question: dict[str, Any]) -> list[str] | None:
    skill = str(question.get("skill_id") or "")
    if skill.startswith("jh_數學1下_") and str(question.get("problem_type_id") or "").startswith("junior_kx_1down_"):
        parts=(question.get("answer_contract") or {}).get("parts") or []
        if parts and all(p.get("input_type") in {"select","multi_select"} for p in parts):return []
        if any(p.get("required_form") in {"junior_equivalent_ordered_ratio","junior_simplest_integer_ratio"} for p in parts):return ["junior_ratio"]
        if any(p.get("required_form")=="junior_proportional_equation" for p in parts):return ["junior_proportion"]
        if any(str(p.get("required_form") or "").startswith("junior_inequality_") for p in parts):return ["junior_inequality"]
        if any(p.get("context_kind")=="date" for p in parts):return ["junior_context_date"]
        if any(p.get("context_kind")=="age" for p in parts):return ["junior_context_age"]
        if any(p.get("checker") in {"linear_solution_pairs_checker", "coordinate_pair_checker"} for p in parts):return ["junior_solution_pairs"]
    if skill.startswith("jh_") and str(question.get("problem_type_id") or "").startswith(("junior_kx_21_src","junior_kx_22_src")):
        form = {part.get("required_form") for part in (question.get("answer_contract") or {}).get("parts", [])}
        if "canonical_prime_factorization" in form:
            return ["junior_multiply","junior_power"]
        if "positive_factor_pairs" in form:
            return ["junior_multiply"]
    if skill.startswith("jh_") and str(question.get("problem_type_id") or "").startswith("junior_kx_14_src"):
        modes = _response_modes(question)
        if modes & _NO_KEYBOARD:
            return []
        contract = question.get("answer_contract") or {}
        required = {part.get("required_form") for part in contract.get("parts") or []}
        if "scientific_notation" in required:
            return ["junior_scientific","junior_power"]
        if "integer_power_notation" in required:
            return ["junior_power"]
    if skill == "gh_RationalExponentsAndLaws":
        raw_contract = question.get("answer_contract")
        contract = raw_contract if isinstance(raw_contract, dict) else {}
        parts = contract.get("parts") or []
        if contract.get("required_form") == "radical_notation" or any(
            isinstance(part, dict) and part.get("required_form") == "radical_notation" for part in parts
        ):
            return ["nth_root"]
    math3a_u01 = skill in _MATH3A_U01_SKILLS and bool(
        re.fullmatch(r"m3a_u01_[a-z0-9_]+", str(question.get("problem_type_id") or ""))
    )
    from core.math3a_u02_candidate_runtime import catalog as u02_catalog, is_question as is_u02

    if is_u02(question) and u02_catalog():
        contract = question.get("answer_contract") or {}
        if _response_modes(question, contract) & _NO_KEYBOARD or question.get("graded") is False:
            return []
        # Chosen by answer format (not values or endpoint direction).
        checkers = {contract.get("checker"), contract.get("source_checker"),
                    *(p.get("checker") for p in contract.get("parts") or ())}
        if "ordered_inequality_checker" in checkers:
            # Keep both directions and all four operands on the first page.
            return ["relation", "coefficients"]
        groups = ["angle"]
        if "pi_interval_checker" in checkers:
            groups.extend(("relation", "interval"))
        if "pi_set_checker" in checkers:
            groups.append("set_braces")
        return groups
    from core.math3a_u03_candidate_runtime import catalog as u03_catalog, is_question as is_u03

    if is_u03(question) and u03_catalog():
        contract = question.get("answer_contract") or {}
        if _response_modes(question, contract) & _NO_KEYBOARD:
            return []
        checkers = {contract.get("checker"), contract.get("source_checker"),
                    *(p.get("checker") for p in contract.get("parts") or ())}
        if (question.get("component_id") == "src_2101453"
                and question.get("problem_type_id") == "m3a_u03_worksheet_18_task"):
            # The symbolic tangent subpart needs tan and theta on the first row.
            return ["trig", "angle", "nth_root"]
        if "angle_set_checker" in checkers:
            return ["angle", "set_braces", "nth_root"]
        return ["angle", "nth_root"]
    from core.math3a_u04_candidate_runtime import is_verified_question as is_u04

    if is_u04(question):
        contract = question.get("answer_contract") or {}
        if _response_modes(question, contract) & _NO_KEYBOARD:
            return []
        checkers = {part.get("checker") for part in contract.get("parts") or ()}
        if checkers & {"sine_form", "trig_linear"}:
            return ["superposition"]
        return ["radian_entry"] if checkers & {"exact_radian", "exact_radian_set"} else []
    from core.math3a_u05_candidate_runtime import is_verified_question as is_u05

    if is_u05(question):
        contract = question.get("answer_contract") or {}
        if question.get("graded") is False or _response_modes(question, contract) & _NO_KEYBOARD:
            return []
        checkers = {part.get("checker") for part in contract.get("parts") or ()}
        # Shape-based palettes contain both inequality directions and endpoints.
        # This never needs an expected value or the actual sign of a solution.
        if "solution_set" in checkers:
            return ["exponential_inequality", "interval", "nth_root"]
        if "ordering" in checkers:
            return ["relation", "coefficients"]
        if "exponential_function" in checkers:
            return ["exponential_x", "nth_root"]
        if "root_set" in checkers:
            return ["set_braces", "nth_root"]
        if "scalar" in checkers and str(question.get("component_id") or "") in {"src_2101509", "src_2101514", "src_2101522"}:
            return ["nth_root"]
        return []
    from core.math3a_u06_candidate_runtime import is_verified_question as is_u06

    if is_u06(question):
        contract = question.get("answer_contract") or {}
        parts = contract.get("parts") or ()
        written = {p.get("checker") for p in parts if not p.get("choices")}
        if question.get("graded") is False or not written - {"single_choice", "multi_choice", "true_false"}:
            return []
        return ["logarithm_line"] if "line" in written else ["logarithm_unit"]
    from core.math3a_u07_candidate_runtime import is_verified_question as is_u07

    if is_u07(question):
        contract = question.get("answer_contract") or {}
        written = {part.get("checker") for part in contract.get("parts") or () if not part.get("choices")}
        if question.get("graded") is False:
            return []
        if written & {"solution_set", "interval", "interval_set"}:
            return ["logarithm_interval", "interval", "set_braces"]
        if written & {"ordered_inequality", "ordering"}:
            return ["relation", "coefficients", "logarithm_unit"]
        if written & {"root_set", "finite_set"}:
            return ["logarithm_unit", "set_braces", "nth_root"]
        if written - {"single_choice", "multi_choice", "true_false", "ordered_matching"}:
            return ["logarithm_unit"]
        return []
    if str(question.get("problem_type_id") or "").startswith("m3a_u08_"):
        from core.math3a_u08_candidate_runtime import is_verified_question

        if not is_verified_question(question) or question.get("graded") is False:
            return []
        written = [
            part for part in (question.get("answer_contract") or {}).get("parts") or ()
            if not part.get("choices")
            and part.get("checker") not in {"single_choice", "multi_choice", "true_false", "yes_no"}
        ]
        if not written:
            return []
        component = str(question.get("component_id") or "")
        checkers = " ".join(str(part.get("checker") or "") for part in written)
        if "interval" in checkers or "inequality" in checkers:
            return ["vector_interval", "vector_pair"]
        if "set" in checkers:
            return ["vector_points", "vector_pair"]
        if "linear" in checkers or "expression" in checkers or "ratio" in checkers:
            return ["vector_basis", "vector_pair"]
        return ["vector_pair", "vector_basis"] if component else ["vector_pair"]
    if str(question.get("problem_type_id") or "").startswith("m3a_u09_"):
        from core.math3a_u09_candidate_runtime import is_verified_question

        if not is_verified_question(question) or question.get("graded") is False:
            return []
        parts = [p for p in (question.get("answer_contract") or {}).get("parts") or ()
                 if not p.get("choices") and p.get("checker") not in
                 {"single_choice", "multi_choice", "true_false", "yes_no", "proof", "manual_proof"}]
        if not parts:
            return []
        kinds = " ".join(str(p.get("checker") or "") for p in parts)
        source = question.get("textbook_example_id")
        if source == 2101677:
            return ["vector_inverse_degrees", "vector_pair"]
        if "angle" in kinds or "degree" in kinds:
            return ["vector_degrees", "vector_pair"]
        if source == 2101690 or "sign" in kinds or "plus_minus" in kinds:
            return ["vector_signed_radical", "vector_pair"]
        if any(token in kinds for token in ("expression", "equation", "line")):
            return ["vector_equation", "vector_pair"]
        return ["vector_pair", "vector_signed_radical"]
    if str(question.get("problem_type_id") or "").startswith("m4a_u05_"):
        from core.math4a_u05_candidate_runtime import is_verified_question

        if not is_verified_question(question):
            return []
        parts = [p for p in (question.get("answer_contract") or {}).get("parts") or ()
                 if not p.get("choices") and p.get("checker") not in
                 {"single_choice", "multi_choice", "true_false", "yes_no", "choice", "classification"}]
        if not parts:
            return []
        kinds = {str(part.get("checker") or "") for part in parts}
        groups = ["plane_equation"]
        if any(part.get("angle") for part in parts):
            groups.append("vector_degrees")
        if "normal_vector" in kinds or any(part.get("checker") == "number" for part in parts):
            groups.append("vector_pair")
        groups.append("vector_signed_radical")
        if any("sin" in str(part.get("label") or "") for part in parts):
            groups.append("trig")
        return groups
    if str(question.get("problem_type_id") or "").startswith("m4a_u08_"):
        from core.math4a_u08_candidate_runtime import is_verified_question

        if not is_verified_question(question):
            return []
        parts = [p for p in (question.get("answer_contract") or {}).get("parts") or ()
                 if not p.get("choices") and p.get("checker") not in
                 {"single_choice", "multi_choice", "true_false", "yes_no", "choice", "classification"}]
        if not parts:
            return []
        # First keypad page: x, y, z, t, fraction slash, minus, equals and plus.
        groups = ["m4a_u08_system"]
        if any(part.get("checker") == "equation" for part in parts):
            groups.append("vector_pair")
        return groups
    if str(question.get("problem_type_id") or "").startswith("elective_a1_u01_"):
        from core.elective_a1_u01_candidate_runtime import is_verified_question
        from core.elective_promoted_display import restore_promoted_elective_display_contract

        chapter_item = str(question.get("problem_type_id") or "").startswith("elective_a1_u01_assessment_")
        if not chapter_item and not (is_verified_question(question) or restore_promoted_elective_display_contract(question, 'elective_a1_u01')):
            return []
        parts = [p for p in (question.get("answer_contract") or {}).get("parts") or ()
                 if not p.get("choices") and p.get("checker") not in
                 {"single_choice", "multi_choice", "true_false", "yes_no", "choice", "classification", "status"}]
        if not parts:
            return []
        return ["elective_a1_u01_limit"]

    if str(question.get("problem_type_id") or "").startswith("elective_a1_u02_"):
        from core.elective_a1_u02_candidate_runtime import is_verified_question
        from core.elective_promoted_display import restore_promoted_elective_display_contract

        chapter_item = str(question.get("problem_type_id") or "").startswith("elective_a1_u02_assessment_")
        if not chapter_item and not (is_verified_question(question) or restore_promoted_elective_display_contract(question, 'elective_a1_u02')):
            return []
        parts = [p for p in (question.get("answer_contract") or {}).get("parts") or ()
                 if not p.get("choices") and p.get("checker") not in
                 {"single_choice", "multi_choice", "true_false", "yes_no", "choice", "classification", "status"}]
        if not parts:
            return []
        return ["elective_a1_u02_function"]
    if str(question.get("problem_type_id") or "").startswith("elective_a1_u03_"):
        from core.elective_a1_u03_candidate_runtime import is_verified_question
        from core.elective_promoted_display import restore_promoted_elective_display_contract

        chapter_item = str(question.get("problem_type_id") or "").startswith("elective_a1_u03_assessment_")
        if not chapter_item and not (is_verified_question(question) or restore_promoted_elective_display_contract(question, 'elective_a1_u03')):
            return []
        parts = [p for p in (question.get("answer_contract") or {}).get("parts") or ()
                 if not p.get("choices") and p.get("checker") not in
                 {"single_choice", "multi_choice", "true_false", "yes_no", "choice", "classification", "status"}]
        if not parts:
            return []
        return ["elective_a1_u03_derivative"]
    if str(question.get("problem_type_id") or "").startswith("elective_a1_u04_"):
        from core.elective_a1_u04_candidate_runtime import is_verified_question
        from core.elective_promoted_display import restore_promoted_elective_display_contract

        chapter_item = str(question.get("problem_type_id") or "").startswith("elective_a1_u04_assessment_")
        if not chapter_item and not (is_verified_question(question) or restore_promoted_elective_display_contract(question, 'elective_a1_u04')):
            return []
        parts = [p for p in (question.get("answer_contract") or {}).get("parts") or ()
                 if p.get("scored", True) and not p.get("choices") and p.get("checker") not in
                 {"single_choice", "multi_choice", "true_false", "yes_no", "choice", "classification", "status"}]
        if not parts:
            return []
        return ["elective_a1_u04_function_properties"]
    if str(question.get("problem_type_id") or "").startswith("elective_a1_u05_"):
        from core.elective_a1_u05_candidate_runtime import is_verified_question
        from core.elective_promoted_display import restore_promoted_elective_display_contract

        chapter_item = str(question.get("problem_type_id") or "").startswith("elective_a1_u05_assessment_")
        if not chapter_item and not (is_verified_question(question) or restore_promoted_elective_display_contract(question, 'elective_a1_u05')):
            return []
        parts = [p for p in (question.get("answer_contract") or {}).get("parts") or ()
                 if p.get("scored", True) and not p.get("choices") and p.get("checker") not in
                 {"single_choice", "multi_choice", "true_false", "yes_no", "choice", "classification", "status"}]
        if not parts:
            return []
        return ["elective_a1_u05_integration"]
    if str(question.get("problem_type_id") or "").startswith("elective_a1_u06_"):
        from core.elective_a1_u06_candidate_runtime import is_verified_question
        from core.elective_promoted_display import restore_promoted_elective_display_contract

        chapter_item = str(question.get("problem_type_id") or "").startswith("elective_a1_u06_assessment_")
        if not chapter_item and not (is_verified_question(question) or restore_promoted_elective_display_contract(question, 'elective_a1_u06')):
            return []
        parts = [p for p in (question.get("answer_contract") or {}).get("parts") or ()
                 if p.get("scored", True) and not p.get("choices") and p.get("checker") not in
                 {"single_choice", "multi_choice", "true_false", "yes_no", "choice", "classification", "status"}]
        if not parts:
            return []
        return ["elective_a1_u06_integral_applications"]
    if str(question.get("problem_type_id") or "").startswith("elective_a2_u01_"):
        from core.elective_a2_u01_candidate_runtime import is_verified_question
        from core.elective_promoted_display import restore_promoted_elective_display_contract

        chapter_item = str(question.get("problem_type_id") or "").startswith("elective_a2_u01_assessment_")
        if not chapter_item and not (is_verified_question(question) or restore_promoted_elective_display_contract(question, 'elective_a2_u01')):
            return []
        parts = [p for p in (question.get("answer_contract") or {}).get("parts") or ()
                 if p.get("scored", True) and not p.get("choices") and p.get("checker") not in
                 {"single_choice", "multi_choice", "true_false", "yes_no", "choice", "classification", "status"}]
        if not parts:
            return []
        return ["elective_a2_u01_discrete_random_variables"]
    if str(question.get("problem_type_id") or "").startswith("elective_a2_u02_"):
        from core.elective_a2_u02_candidate_runtime import is_verified_question
        from core.elective_promoted_display import restore_promoted_elective_display_contract

        chapter_item = str(question.get("problem_type_id") or "").startswith("elective_a2_u02_assessment_")
        if not chapter_item and not (is_verified_question(question) or restore_promoted_elective_display_contract(question, 'elective_a2_u02')):
            return []
        parts = [p for p in (question.get("answer_contract") or {}).get("parts") or ()
                 if p.get("scored", True) and not p.get("choices") and p.get("checker") not in
                 {"single_choice", "multi_choice", "true_false", "yes_no", "choice", "classification", "status"}]
        if not parts:
            return []
        return ["elective_a2_u02_binomial_geometric"]
    if str(question.get("problem_type_id") or "").startswith("elective_a2_u03_"):
        from core.elective_a2_u03_candidate_runtime import is_verified_question
        from core.elective_promoted_display import restore_promoted_elective_display_contract

        chapter_item = str(question.get("problem_type_id") or "").startswith("elective_a2_u03_assessment_")
        if not chapter_item and not (is_verified_question(question) or restore_promoted_elective_display_contract(question, 'elective_a2_u03')):
            return []
        parts = [p for p in (question.get("answer_contract") or {}).get("parts") or ()
                 if p.get("scored", True) and not p.get("choices") and p.get("checker") not in
                 {"single_choice", "multi_choice", "true_false", "yes_no", "choice", "classification", "status"}]
        if not parts:
            return []
        return ["elective_a2_u03_complex_polynomial_roots"]
    if str(question.get("problem_type_id") or "").startswith("elective_a2_u04_"):
        from core.elective_a2_u04_candidate_runtime import is_verified_question
        from core.elective_promoted_display import restore_promoted_elective_display_contract

        chapter_item = str(question.get("problem_type_id") or "").startswith("elective_a2_u04_assessment_")
        if not chapter_item and not (is_verified_question(question) or restore_promoted_elective_display_contract(question, 'elective_a2_u04')):
            return []
        parts = [p for p in (question.get("answer_contract") or {}).get("parts") or ()
                 if p.get("scored", True) and not p.get("choices") and p.get("checker") not in
                 {"single_choice", "multi_choice", "true_false", "yes_no", "choice", "classification", "status"}]
        if not parts:
            return []
        return ["elective_a2_u04_complex_geometry"]
    if str(question.get("problem_type_id") or "").startswith("elective_a2_u05_"):
        from core.elective_a2_u05_candidate_runtime import is_verified_question
        from core.elective_promoted_display import restore_promoted_elective_display_contract

        chapter_item = str(question.get("problem_type_id") or "").startswith("elective_a2_u05_assessment_")
        if not chapter_item and not (is_verified_question(question) or restore_promoted_elective_display_contract(question, 'elective_a2_u05')):
            return []
        parts = [p for p in (question.get("answer_contract") or {}).get("parts") or ()
                 if p.get("scored", True) and not p.get("choices") and p.get("checker") not in
                 {"single_choice", "multi_choice", "true_false", "yes_no", "choice", "classification", "status"}]
        if not parts:
            return []
        return ["elective_a2_u05_parabola"]
    if str(question.get("problem_type_id") or "").startswith("elective_a2_u06_"):
        from core.elective_a2_u06_candidate_runtime import is_verified_question
        from core.elective_promoted_display import restore_promoted_elective_display_contract

        chapter_item = str(question.get("problem_type_id") or "").startswith("elective_a2_u06_assessment_")
        if not chapter_item and not (is_verified_question(question) or restore_promoted_elective_display_contract(question, 'elective_a2_u06')):
            return []
        parts = [p for p in (question.get("answer_contract") or {}).get("parts") or ()
                 if p.get("scored", True) and not p.get("choices") and p.get("checker") not in
                 {"single_choice", "multi_choice", "true_false", "yes_no", "choice", "classification", "status"}]
        if not parts:
            return []
        return ["elective_a2_u06_ellipse"]
    if str(question.get("problem_type_id") or "").startswith("elective_a2_u07_"):
        from core.elective_a2_u07_candidate_runtime import is_verified_question
        from core.elective_promoted_display import restore_promoted_elective_display_contract

        chapter_item = str(question.get("problem_type_id") or "").startswith("elective_a2_u07_assessment_")
        if not chapter_item and not (is_verified_question(question) or restore_promoted_elective_display_contract(question, 'elective_a2_u07')):
            return []
        parts = [p for p in (question.get("answer_contract") or {}).get("parts") or ()
                 if p.get("scored", True) and not p.get("choices") and p.get("checker") not in
                 {"single_choice", "multi_choice", "true_false", "yes_no", "choice", "classification", "status"}]
        if not parts:
            return []
        return ["elective_a2_u07_hyperbola"]
    if str(question.get("problem_type_id") or "").startswith("m4a_u10_"):
        from core.math4a_u10_candidate_runtime import is_verified_question

        chapter_item = str(question.get("problem_type_id") or "").startswith("m4a_u10_assessment_")
        if not chapter_item and not is_verified_question(question):
            return []
        parts = [p for p in (question.get("answer_contract") or {}).get("parts") or ()
                 if not p.get("choices") and p.get("checker") not in
                 {"single_choice", "multi_choice", "true_false", "yes_no", "choice", "classification"}]
        if not parts:
            return []
        # First keypad page: radical, fraction slash, minus, parentheses, angle, x and y.
        groups = ["m4a_u10_transform"]
        if any(p.get("role") != "matrix_cell" and not p.get("role") == "coordinate" for p in parts) and any(
            "矩陣" in str(p.get("label") or "") for p in parts
        ):
            groups.insert(0, "m4a_matrix_template")
        return groups
    if str(question.get("problem_type_id") or "").startswith("m4a_u09_"):
        from core.math4a_u09_candidate_runtime import is_verified_question

        chapter_item = str(question.get("problem_type_id") or "").startswith("m4a_u09_assessment_")
        if not chapter_item and not is_verified_question(question):
            return []
        parts = [p for p in (question.get("answer_contract") or {}).get("parts") or ()
                 if not p.get("choices") and p.get("checker") not in
                 {"single_choice", "multi_choice", "true_false", "yes_no", "choice", "classification"}]
        if not parts:
            return []
        # First keypad page: digits, minus, fraction slash, identity I, power and parentheses.
        groups = ["m4a_u09_matrix"]
        # Matrix answers entered as separate cells do not need a matrix template key.
        if not any(p.get("role") == "matrix_cell" for p in parts) and any(
            re.search(r"A\s*(?:\^|\u2074|\u00b2|\u00b3|\u207b)|矩陣", str(p.get("label") or ""))
            for p in parts
        ):
            groups.insert(0, "m4a_matrix_template")
        return groups
    if str(question.get("problem_type_id") or "").startswith("m4a_u07_"):
        from core.math4a_u07_candidate_runtime import is_verified_question

        if not is_verified_question(question):
            return []
        parts = [p for p in (question.get("answer_contract") or {}).get("parts") or ()
                 if not p.get("choices") and p.get("checker") not in
                 {"single_choice", "multi_choice", "true_false", "yes_no", "choice", "classification"}]
        if not parts:
            return []
        # Digits, decimal point, fraction and exponent stay on the first keypad page.
        groups = ["vector_pair"]
        if any(part.get("checker") == "expression" for part in parts):
            groups.append("parameters")
        if any(part.get("percent_value") for part in parts):
            groups.append("percent")
        return groups
    if str(question.get("problem_type_id") or "").startswith("m4a_u06_"):
        from core.math4a_u06_candidate_runtime import is_verified_question

        if not is_verified_question(question):
            return []
        parts = [p for p in (question.get("answer_contract") or {}).get("parts") or ()
                 if not p.get("choices") and p.get("checker") not in
                 {"single_choice", "multi_choice", "true_false", "yes_no", "choice", "classification"}]
        if not parts:
            return []
        kinds = {str(part.get("checker") or "") for part in parts}
        groups = ["plane_equation"]
        if kinds & {"parametric_line", "proportional_line", "two_plane_line"}:
            groups.append("linear_system")
        if "vector" in kinds or "point_pair" in kinds or any(part.get("checker") == "number" for part in parts):
            groups.append("vector_pair")
        groups.append("vector_signed_radical")
        return groups
    if str(question.get("problem_type_id") or "").startswith("m4a_u04_"):
        from core.math4a_u04_candidate_runtime import is_verified_question

        if not is_verified_question(question):
            return []
        parts = [p for p in (question.get("answer_contract") or {}).get("parts") or ()
                 if not p.get("choices") and p.get("checker") not in
                 {"single_choice", "multi_choice", "true_false", "yes_no", "choice", "classification"}]
        if not parts:
            return []
        # The first page contains the minus sign, comma, radical and fraction keys.
        return ["vector_pair", "vector_signed_radical"]
    if str(question.get("problem_type_id") or "").startswith("m4a_u03_"):
        from core.math4a_u03_candidate_runtime import is_verified_question

        if not is_verified_question(question) or question.get("graded") is False:
            return []
        parts = [p for p in (question.get("answer_contract") or {}).get("parts") or ()
                 if not p.get("choices") and p.get("checker") not in
                 {"single_choice", "multi_choice", "true_false", "yes_no", "choice"}]
        if not parts:
            return []
        kinds = {str(part.get("checker") or "") for part in parts}
        labels = " ".join(str(part.get("label") or "") for part in parts)
        groups = ["vector_pair"]
        if "度" in labels:
            groups.insert(0, "vector_degrees")
        if "relation" in kinds:
            groups.append("vector_equation")
        return groups
    if str(question.get("problem_type_id") or "").startswith("m4a_u02_"):
        from core.math4a_u02_candidate_runtime import is_verified_question

        if not is_verified_question(question) or question.get("graded") is False:
            return []
        parts = [p for p in (question.get("answer_contract") or {}).get("parts") or ()
                 if not p.get("choices") and p.get("checker") not in
                 {"single_choice", "multi_choice", "true_false", "yes_no"}]
        if not parts:
            return []
        # Parentheses, comma, minus sign and fraction slash are on the first screen.
        return ["vector_pair"]
    if str(question.get("problem_type_id") or "").startswith("m4a_u01_"):
        from core.math4a_u01_candidate_runtime import is_verified_question

        if not is_verified_question(question) or question.get("graded") is False:
            return []
        parts = [p for p in (question.get("answer_contract") or {}).get("parts") or ()
                 if not p.get("choices") and p.get("checker") not in
                 {"single_choice", "multi_choice", "true_false", "yes_no"}]
        if not parts:
            return []
        kinds = {str(part.get("checker") or "") for part in parts}
        if "segment_set" in kinds:
            return ["set_braces", "vector_pair"]
        if "degree" in kinds:
            return ["angle", "vector_degrees"]
        return ["vector_signed_radical"]
    if str(question.get("problem_type_id") or "").startswith("m3a_u10_"):
        from core.math3a_u10_candidate_runtime import is_verified_question

        if not is_verified_question(question) or question.get("graded") is False:
            return []
        parts = [p for p in (question.get("answer_contract") or {}).get("parts") or ()
                 if not p.get("choices") and p.get("checker") not in
                 {"single_choice", "multi_choice", "true_false", "yes_no"}]
        if not parts:
            return []
        kinds = " ".join(str(p.get("checker") or "") for p in parts)
        # Keep parameter t, the empty set, and parentheses on the first shortcut row.
        if any(kind in kinds for kind in ("system", "family", "param", "line")):
            return ["linear_u10_first", "linear_system", "vector_pair"]
        if "set" in kinds or "unordered" in kinds or "excluded" in kinds:
            return ["linear_u10_first", "linear_exclusion", "vector_pair"]
        if any(kind in kinds for kind in ("rational", "expression", "equation", "symbolic")):
            return ["linear_u10_first", "linear_param", "vector_pair"]
        return ["linear_u10_first", "vector_pair", "linear_param"]
    if not math3a_u01 and not _VOCATIONAL.match(skill):
        return None
    contract = question.get("answer_contract")
    contract = contract if isinstance(contract, dict) else {}
    modes = _response_modes(question, contract)
    if math3a_u01:
        # In a multipart response, choice-only subparts must not suppress
        # the palette for the written subparts (e.g. three tangent circles).
        parts = contract.get("parts")
        if isinstance(parts, list) and parts:
            return ["angle"] if any(
                isinstance(part, dict) and not _response_modes(part) & _NO_KEYBOARD
                for part in parts
            ) else []
        return [] if modes & _NO_KEYBOARD else ["angle"]
    if modes & {"choice", "single_choice", "multiple_choice", "multi_choice"} or (
        modes & _NO_KEYBOARD and not contract.get("parts")
    ):
        return []
    answer_text = "\n".join(s[:1000] for s in _leaves(
        {k: question[k] for k in ("answer", "correct_answer", "accepted_answers") if k in question}
    ))[:8000]
    parts = contract.get("parts")
    if isinstance(parts, list):
        answer_text += "\n" + "\n".join(
            str(p.get("expected_answer", ""))[:1000] for p in parts[:40] if isinstance(p, dict)
        )
    prompt = str(question.get("question_text") or question.get("problem_text") or "")[:5000]
    prompt_and_answer = f"{prompt}\n{answer_text}"
    groups: list[str] = []
    is_planning = bool(re.fullmatch(r"vh_數學B3_(?:PlainHeading_3_2_[234]|SubSection_3_3_[134])", skill))
    is_trig = bool(re.match(r"^vh_數學B2_(?:Trigonometric|FundamentalTrigonometric|AngleMeasurement|CoterminalAngles|ArcLengthAndAreaOfSector)", skill))
    is_log = bool(re.match(r"^vh_數學B3_SubSection_4_[345]_", skill))
    is_circle = bool(re.match(r"^vh_數學B2_SubSection_4_[12]_", skill))
    is_polynomial = bool(re.match(r"^vh_數學B1_(?:Polynomial\w*|FactorTheorem|RemainderTheorem|RationalExpressionArithmeticOperations)$", skill))
    is_b4 = skill.startswith("vh_數學B4_")
    # Expansions need a complete, stable set of powers; coefficient questions
    # on the very same card still answer with a number, not a polynomial.
    required_forms = {str(contract.get("required_form") or "").strip().lower()}
    if isinstance(parts, list):
        required_forms.update(
            str(part.get("required_form") or "").strip().lower()
            for part in parts[:40] if isinstance(part, dict)
        )
    is_binomial_expansion = is_b4 and skill.endswith("_BinomialTheorem") and (
        question.get("problem_type_id") == "binomial_full_expansion_written"
        or bool(required_forms & {"expanded", "expanded_polynomial"})
    )
    # Never key the UI on a particular solution sign, direction or endpoint.
    has_relation = is_planning or bool(_REL.search(answer_text)) or "inequality" in str(question.get("answer_type", "")) or "不等式" in prompt
    if has_relation:
        groups.append("relation")
    if _INTERVAL.search(answer_text) or (has_relation and re.search(r"\b(?:or|and)\b|或|且", answer_text)) or "值域" in prompt or "定義域" in prompt:
        groups.append("interval")
    if is_trig or _TRIG.search(prompt_and_answer):
        groups.append("angle")
    if is_trig or re.search(r"(?<![A-Za-z])(?:sin|cos|tan|cot|sec|csc)(?![A-Za-z])", prompt_and_answer):
        groups.append("trig")
    if is_log or _LOG.search(prompt_and_answer):
        groups.append("log")
    if is_circle:
        groups.append("circle")
    elif is_binomial_expansion:
        groups.append("binomial")
    elif is_polynomial:
        groups.append("polynomial")
    if is_circle or is_polynomial or answer_text:
        words = re.findall(r"\\[A-Za-z]+|[A-Za-z]+", answer_text)
        letters = set("".join(w for w in words if re.fullmatch(r"[abcdxyfnkmrsptuv]{1,3}", w)))
        if not (is_circle or is_polynomial or is_binomial_expansion) and (letters & set("xy") or is_planning):
            groups.append("coordinates")
        if letters & set("abcd"):
            groups.append("coefficients")
        if letters & set("nkm"):
            groups.append("parameters")
        if letters & set("rstuvp"):
            groups.append("other_variables")
        if "f" in letters:
            groups.append("function")
    if re.search(r"(?:\b(?:acos|asin|atan|arccos|arcsin|arctan)\b)", answer_text):
        groups.append("inverse_trig")
    if is_b4 and (
        "set" in modes or "空集合" in prompt or
        isinstance(parts, list) and any(
            isinstance(part, dict) and str(part.get("answer_type") or "") == "set"
            for part in parts
        )
    ):
        groups.append("set_braces")
    if "solution_set" in modes or re.search(r"無解|∅|\\emptyset", prompt_and_answer) or has_relation:
        groups.append("sets")
    if is_b4 and ("%" in answer_text or "％" in answer_text):
        groups.append("percent")
    if re.search(r"\b(?:dB|rad|cm|mm|kg)\b", answer_text) or (not is_b4 and "%" in answer_text):
        groups.append("units")
    if "\\overrightarrow" in answer_text:
        groups.append("vector")
    if re.search(r"\bL\s*_?[0-9]", answer_text):
        groups.append("line_label")
    if re.search(r"(?<![A-Za-z])[Ii](?![A-Za-z])", answer_text):
        groups.append("imaginary")
    if "≠" in answer_text or r"\ne" in answer_text or "!=" in answer_text:
        groups.append("not_equal")
    if "|" in answer_text or "\\lvert" in answer_text:
        groups.append("absolute")
    return groups
