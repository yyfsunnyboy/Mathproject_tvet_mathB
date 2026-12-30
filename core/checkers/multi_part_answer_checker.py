from __future__ import annotations

import re

from fractions import Fraction
from typing import Any

from core.checkers.expression_equivalence_checker import contract_requires_factorized_form


SUPPORTED_PART_CHECKERS = frozenset(
    {
        "numeric_checker",
        "integer_checker",
        "rational_checker",
        "fraction_checker",
        "expression_checker",
        "expression_equivalence_checker",
        "equation_checker",
        "linear_equation_equivalent_checker",
        "choice_label_checker",
        "decimal_tolerance_checker",
        "repeating_decimal_checker",
        "simplest_fraction_checker",
        "linear_relation_set_checker",
        "coordinate_pair_checker",
        "free_response_drawing_checker",
        "rational_between_bounds_checker",
        "solution_set_checker",
        "b4_finite_listing_checker",
        "text_short_checker",
        "text_checker",
        "ordered_inequality_checker",
        "inequality_solution_checker",
        "interval_checker",
        "quadrant_checker",
        "classification_checker",
        "linear_solution_pairs_checker",
        "contextual_value_checker",
    }
)

_UNDEFINED_SLOPE_TOKENS = frozenset({"無", "不存在", "斜率不存在", "m不存在", "undefined", "Undefined", "UNDEFINED"})
_CLASS_SLOPE_TOKENS = frozenset({"m>0", "m<0", "m=0", "m不存在", "m1>m2", "m1<m2"})


def _normalize_slope_token(value: Any) -> str:
    text = str(value or "").strip().replace(" ", "")
    if text in _UNDEFINED_SLOPE_TOKENS:
        return "不存在"
    return text


def _part_key(part: dict[str, Any], index: int) -> str:
    return str(part.get("key") or part.get("id") or f"part_{index + 1}").strip()


def _value_for_part(answer: Any, key: str, index: int) -> Any:
    if isinstance(answer, dict):
        if key in answer:
            return answer.get(key)
        return None
    if isinstance(answer, (list, tuple)):
        return answer[index] if index < len(answer) else None
    return None


def _is_integer_axis_intercept_form(answer: object) -> bool:
    """Check x/a+y/b=1 (including signed intercepts and reordered terms)."""
    from core.checkers.math_input_normalization import latex_to_plain

    # The B1 question requesting this form generates nonzero integer intercepts.
    clean = re.sub(r"[\s()]", "", latex_to_plain(answer)).lower()
    lhs, sep, rhs = clean.partition("=")
    if sep and lhs == "1":
        lhs, rhs = rhs, lhs
    if not sep or rhs != "1":
        return False
    term = r"([xy])(?:/[+-]?[1-9][0-9]*)?"
    matched = re.fullmatch(rf"[+-]?{term}[+-]{term}", lhs)
    return bool(matched and set(matched.groups()) == {"x", "y"})


def _normalize_scalar(value: Any) -> str:
    if value is None:
        return ""
    return str(value).strip()


def _exact_part_number(value: Any) -> Fraction | None:
    from core.checkers.math_input_normalization import latex_to_plain, parse_exact_number

    # A handwritten degree answer commonly includes the semantic unit mark
    # even when the generated numeric contract stores only the coefficient.
    text = latex_to_plain(value).replace("°", "")
    try:
        return Fraction(text.strip())
    except (ValueError, ZeroDivisionError):
        return parse_exact_number(text)


def _check_numeric_equivalent(student: Any, expected: Any) -> bool:
    student_frac = _exact_part_number(student)
    expected_frac = _exact_part_number(expected)
    if student_frac is None or expected_frac is None:
        return False
    return student_frac == expected_frac


def _is_drawing_part(part: dict[str, Any]) -> bool:
    return (
        str(part.get("checker") or part.get("checker_key") or "").strip() == "free_response_drawing_checker"
        or str(part.get("answer_type") or "").strip() == "drawing"
        or str(part.get("equivalence_type") or "").strip() == "drawing_equivalence"
    )


def _drawing_images(value: Any) -> tuple[str, str]:
    """Composite and strokes-only data URLs from a drawing part value (JSON string, dict or bare data URL)."""
    import json

    data: Any = value
    if isinstance(value, str) and value.strip().startswith("{"):
        try:
            data = json.loads(value)
        except ValueError:
            data = {}
    if isinstance(data, dict):
        return str(data.get("composite") or data.get("image_data_url") or ""), str(data.get("strokes") or "")
    return (str(data).strip() if isinstance(data, str) else ""), ""


def _check_drawing_part(student_answer: Any, part: dict[str, Any], context: dict[str, Any]) -> bool:
    """Grade one independent canvas of a multi_part answer with the shared drawing grader.

    A grader failure or low-confidence verdict is a system condition, never a silent wrong answer.
    """
    from core.checkers.free_response_drawing_checker import check_drawing_answer

    if (str(context.get("skill_id") or "").startswith("jh_數學1下_")
            and str(context.get("problem_type_id") or "").startswith(("junior_kx_1down_41_src","junior_kx_1down_42_src"))
            and (part.get("expected_drawing_spec") or {}).get("drawing_type")=="junior_number_line"):
        from core.checkers.junior_numberline_stroke_checker import grade_exact_numberline,grade_numberline_ink
        import json
        spec=part["expected_drawing_spec"]
        try:obj=json.loads(student_answer) if isinstance(student_answer,str) else student_answer
        except (ValueError,TypeError):return False
        if not isinstance(obj,dict):return False
        if "segments" in obj:return grade_exact_numberline(obj,spec)
        return grade_numberline_ink(obj.get("strokes"),spec)
    # Workbook drawing uses explicit, exact semantic endpoints, never OCR.
    if (str(context.get("skill_id") or "").startswith("jh_\u6578\u5b781\u4e0b_")
            and str(context.get("problem_type_id") or "").startswith(("junior_kx_wb_1down_41_", "junior_kx_wb_1down_42_"))
            and (part.get("expected_drawing_spec") or {}).get("drawing_type") == "junior_number_line"
            and (part.get("canvas") or {}).get("precise_only") is True):
        from core.checkers.junior_numberline_stroke_checker import grade_exact_numberline
        import json
        try:
            obj = json.loads(student_answer) if isinstance(student_answer, str) else student_answer
        except (ValueError, TypeError):
            return False
        return bool(isinstance(obj, dict) and "segments" in obj and grade_exact_numberline(obj, part["expected_drawing_spec"]))
    composite, strokes = _drawing_images(student_answer)
    # Exact scope: only the verified Kangxuan 1-down 2-2 line-graph part canvas.
    # Other curricular drawing graders retain their existing independent path.
    if (str(context.get("skill_id") or "").startswith("jh_數學1下_")
            and str(context.get("problem_type_id") or "").startswith("junior_kx_1down_22_src")
            and (part.get("expected_drawing_spec") or {}).get("drawing_type") == "line_graph"):
        from core.checkers.junior_coordinate_line_stroke_checker import grade_line_strokes
        return grade_line_strokes(strokes, part["expected_drawing_spec"])
    result = check_drawing_answer(
        image_data_url=composite or None,
        question_text=str(part.get("prompt") or part.get("label") or ""),
        answer_contract=part,
        metadata={},
        expected_drawing_spec=part.get("expected_drawing_spec") if isinstance(part.get("expected_drawing_spec"), dict) else {},
        context={**context, "image_field": "composite", "student_strokes_image_data_url": strokes or None},
    )
    if result.get("system_error") or result.get("is_correct") is None:
        raise RuntimeError(f"drawing_part_unavailable:{part.get('key')}:{result.get('status')}")
    return bool(result.get("is_correct"))


def _check_part(
    *,
    student_answer: Any,
    expected_answer: Any,
    checker: str,
    equivalence_type: str,
    part: dict[str, Any],
) -> bool:
    if part.get("required_form")=="junior_square_root_pair":
        from core.checkers.junior_square_root_pair_checker import check_square_root_pair
        return check_square_root_pair(student_answer,expected_answer)
    if part.get("required_form") in {"junior_polynomial_ascending", "junior_polynomial_descending"}:
        from core.checkers.junior_polynomial_order_checker import check_ordered_polynomial
        return check_ordered_polynomial(student_answer,expected_answer,part["required_form"]=="junior_polynomial_ascending")
    if part.get("required_form") in {"junior_equivalent_ordered_ratio", "junior_simplest_integer_ratio"}:
        from core.checkers.junior_ratio_proportion_checker import check_ratio
        return check_ratio(student_answer, expected_answer, part["required_form"]=="junior_simplest_integer_ratio")
    if str(part.get("required_form") or "").startswith("junior_inequality_"):
        from core.checkers.junior_inequality_checker import check_junior_inequality
        return check_junior_inequality(student_answer,expected_answer,part["required_form"].removeprefix("junior_inequality_"),part.get("variable","x"))
    if part.get("required_form") == "junior_statistics_percentage_equivalent":
        from core.checkers.math_input_normalization import parse_exact_number,latex_to_plain
        raw=latex_to_plain(student_answer).strip().replace("％","%")
        explicit=raw.endswith("%")
        if explicit:raw=raw[:-1].strip()
        if "%" in raw:return False
        left=parse_exact_number(raw,allow_repeating=False)
        right=parse_exact_number(expected_answer,allow_repeating=False)
        return left is not None and right is not None and (left==right or (not explicit and left*100==right))
    if part.get("required_form") == "junior_statistics_percentage":
        from core.checkers.math_input_normalization import parse_exact_number
        raw=str("" if student_answer is None else student_answer).strip().replace("％","%")
        if raw.endswith("%"):raw=raw[:-1].strip()
        if "%" in raw:return False
        left=parse_exact_number(raw,allow_repeating=False)
        right=parse_exact_number(expected_answer,allow_repeating=False)
        return left is not None and right is not None and left==right
    if part.get("required_form") == "junior_proportional_equation":
        from core.checkers.junior_ratio_proportion_checker import check_proportional_equation
        return check_proportional_equation(student_answer, expected_answer)
    if part.get("required_form") == "junior_word_equation":
        # A solved value (x=...) is not the requested formulation, even
        # when it has the same solution. Accept equivalent expressions on
        # the two stated sides, including a swap of the sides.
        from core.checkers.expression_equivalence_checker import check_expression_equivalence_answer
        from core.checkers.math_input_normalization import latex_to_plain
        actual = latex_to_plain(student_answer).split("=")
        target = latex_to_plain(expected_answer).split("=")
        if len(actual) != 2 or len(target) != 2 or not all(x.strip() for x in actual+target):
            return False
        return any(all(check_expression_equivalence_answer(a, b) for a, b in zip(actual, ordered))
                   for ordered in (target, target[::-1]))
    if part.get("required_form") == "integer_power_notation":
        from core.checkers.integer_power_notation_checker import same_integer_power_notation
        return same_integer_power_notation(student_answer, expected_answer)
    if part.get("required_form") in {"canonical_prime_factorization", "positive_factor_pairs",
                                     "ascending_integer_list", "fixed_four_digits"}:
        from core.checkers.junior_factors_form_checker import check_junior_factors_form
        return check_junior_factors_form(student_answer, expected_answer, part["required_form"])
    if part.get("required_form") == "junior_quadratic_root_set":
        from core.checkers.junior_quadratic_root_set_checker import check_quadratic_root_set
        return check_quadratic_root_set(student_answer,expected_answer)
    if part.get("required_form") in {"junior_workbook_segment_path", "junior_workbook_ray_path", "junior_workbook_polygon_path", "junior_workbook_grid_polygon", "junior_workbook_grid_cell_set"}:
        import json
        form=part["required_form"]
        def nodes(v):
            if not isinstance(v,str) or len(v)>700:return None
            try: seq=json.loads(v)
            except (ValueError,TypeError):return None
            if not isinstance(seq,list) or not 1<=len(seq)<=36:return None
            if form in {"junior_workbook_grid_polygon","junior_workbook_grid_cell_set"}:
                if not all(isinstance(p,list) and len(p)==2 and all(type(x) is int and -20<=x<=20 for x in p) for p in seq):return None
                seq=[tuple(p) for p in seq]
            elif not all(isinstance(p,str) and 1<=len(p)<=6 for p in seq):return None
            return tuple(seq) if len(set(seq))==len(seq) else None
        a,b=nodes(student_answer),nodes(expected_answer)
        if a is None or b is None or len(a)!=len(b):return False
        if form=="junior_workbook_grid_cell_set":return set(a)==set(b)
        if form=="junior_workbook_ray_path":return a==b
        if form=="junior_workbook_segment_path":return a==b or a==b[::-1]
        return any(a==b[i:]+b[:i] or a==b[::-1][i:]+b[::-1][:i] for i in range(len(b)))
    if part.get("required_form") == "junior_workbook_ordered_frequencies":
        # The chart sends exact frequency heights ordered by group, not pixels.
        # Missing, noninteger, permuted, or extra heights cannot pass.
        from fractions import Fraction
        def heights(value):
            if not isinstance(value, str) or len(value) > 160:
                return None
            chunks=value.split(",")
            if not 1 <= len(chunks) <= 10:
                return None
            try:
                parsed=[Fraction(v.strip()) for v in chunks]
            except (ValueError, ZeroDivisionError):
                return None
            return parsed if all(v.denominator==1 and 0<=v<=100 for v in parsed) else None
        a,b=heights(student_answer),heights(expected_answer)
        return a is not None and b is not None and a==b
    if part.get("required_form") == "junior_option_label_set":
        from core.checkers.exact_multi_choice import exact_choice_set_matches
        return (isinstance(expected_answer, str)
                and exact_choice_set_matches(student_answer, expected_answer.split(","), part.get("choices")))
    if part.get("required_form") == "kx31_shorthand":
        raw = str(student_answer or "")
        if any(marker in raw for marker in ("×","÷","*","·",r"\times",r"\cdot",r"\div")):
            return False
        if re.search(r"[a-zA-Z]\s*\d", raw):
            return False
        part = dict(part, required_form="expanded")
    checker_key = checker.strip()
    equiv = equivalence_type.strip()
    if _is_drawing_part(part):
        return _check_drawing_part(student_answer, part, dict(part.get("_drawing_context") or {}))
    student_token = _normalize_slope_token(student_answer)
    expected_token = _normalize_slope_token(expected_answer)
    if (
        student_token in _CLASS_SLOPE_TOKENS
        or expected_token in _CLASS_SLOPE_TOKENS
        or student_token == "不存在"
        or expected_token == "不存在"
    ):
        return student_token == expected_token and bool(student_token)
    if checker_key == "decimal_tolerance_checker" or equiv == "decimal_tolerance":
        from core.gencode.answer_payload import grade_numeric_contract_answer

        res = grade_numeric_contract_answer(student_answer, expected_answer, part, checker=checker_key)
        if res.get("system_error"):
            raise RuntimeError(str(res.get("result") or "grading system error"))
        return bool(res.get("correct"))
    if checker_key == "repeating_decimal_checker" or equiv == "decimal_expansion_exact":
        from core.checkers.repeating_decimal_checker import check_decimal_expansion_answer

        res = check_decimal_expansion_answer(student_answer, expected_answer, answer_contract=part)
        if res.get("system_error"):
            raise RuntimeError(str(res.get("reason") or "grading system error"))
        return bool(res.get("correct"))
    if checker_key == "simplest_fraction_checker" or equiv == "simplest_fraction_exact":
        from core.checkers.simplest_fraction_checker import check_simplest_fraction_answer

        res = check_simplest_fraction_answer(student_answer, expected_answer, answer_contract=part)
        if res.get("system_error"):
            raise RuntimeError(str(res.get("reason") or "grading system error"))
        return bool(res.get("correct"))
    if checker_key == "coordinate_pair_checker" or equiv == "coordinate_pair_equivalence":
        from core.checkers.coordinate_pair_checker import check_coordinate_pair_answer

        return bool(check_coordinate_pair_answer(student_answer, expected_answer))
    if checker_key == "linear_relation_set_checker" or equiv == "linear_relation_set":
        from core.checkers.linear_relation_set_checker import check_linear_relation_set_answer

        res = check_linear_relation_set_answer(student_answer, expected_answer, answer_contract=part)
        if res.get("system_error"):
            raise RuntimeError(str(res.get("reason") or "grading system error"))
        return bool(res.get("correct"))
    if checker_key == "rational_between_bounds_checker" or equiv == "strict_between_bounds":
        from core.checkers.rational_between_bounds_checker import check_rational_between_bounds_answer

        res = check_rational_between_bounds_answer(student_answer, answer_contract=part)
        if res.get("system_error"):
            raise RuntimeError(str(res.get("reason") or "grading system error"))
        return bool(res.get("correct"))
    if checker_key == "contextual_value_checker":
        from core.checkers.contextual_value_checker import check_contextual_value_answer
        return check_contextual_value_answer(student_answer,expected_answer,kind=part.get("context_kind"))
    if checker_key == "linear_solution_pairs_checker" or equiv == "distinct_linear_solution_pairs":
        from core.checkers.linear_solution_pairs_checker import check_linear_solution_pairs_answer

        res = check_linear_solution_pairs_answer(student_answer, answer_contract=part)
        if res.get("system_error"):
            raise RuntimeError(str(res.get("reason") or "grading system error"))
        return bool(res.get("correct"))
    if checker_key == "b4_finite_listing_checker" or equiv == "b4_finite_listing":
        from core.checkers.b4_finite_listing_checker import check_finite_listing

        return check_finite_listing(student_answer, expected_answer)
    if checker_key in {"numeric_checker", "integer_checker"} or equiv in {"numeric_exact", "numeric_equivalence", "numeric_equal"}:
        return _check_numeric_equivalent(student_answer, expected_answer)
    if checker_key in {"rational_checker", "fraction_checker"} or equiv in {"rational_equivalent", "fraction_equal"}:
        return _check_numeric_equivalent(student_answer, expected_answer)
    if checker_key in {"expression_checker", "expression_equivalence_checker"} or equiv in {
        "algebraic_equivalent",
        "expression_equivalence",
        "factorized_form",
        "required_factorized_form",
    }:
        from core.checkers.expression_equivalence_checker import check_expression_equivalence_answer
        from core.gencode.inequality_solution_routing import (
            _has_strong_set_evidence,
            looks_like_relational_solution_text,
        )

        if looks_like_relational_solution_text(expected_answer) and _has_strong_set_evidence(expected_answer):
            from core.checkers.inequality_solution_checker import check_inequality_solution_answer

            verdict = check_inequality_solution_answer(student_answer, expected_answer)
            if verdict is not None:
                return bool(verdict)
        return check_expression_equivalence_answer(
            student_answer,
            expected_answer,
            answer_contract=part,
        )
    if checker_key in {"equation_checker", "linear_equation_equivalent_checker"} or equiv in {
        "equation_equivalent",
        "linear_equation_equivalent",
    }:
        from core.checkers.expression_equivalence_checker import check_equation_equivalence_answer

        if part.get("required_form") == "integer_axis_intercept_form" and not _is_integer_axis_intercept_form(student_answer):
            return False
        return check_equation_equivalence_answer(student_answer, expected_answer)
    if checker_key == "choice_label_checker" or equiv == "choice_label":
        from core.checkers.choice_label_checker import check_choice_label

        choices = part.get("choices") if isinstance(part.get("choices"), list) else []
        return bool(check_choice_label(student_answer, expected_answer, choices))
    if checker_key == "solution_set_checker" or equiv == "unordered_solution_set":
        from core.checkers.solution_set_checker import check_solution_set_answer

        return check_solution_set_answer(student_answer, expected_answer, answer_contract=part)
    if checker_key in {"quadrant_checker", "classification_checker"}:
        from core.checkers.quadrant_checker import check_quadrant_answer

        quadrant_verdict = check_quadrant_answer(student_answer, expected_answer)
        if quadrant_verdict is not None:
            return quadrant_verdict
        return _normalize_scalar(student_answer).replace(" ", "") == _normalize_scalar(expected_answer).replace(" ", "")
    if checker_key in {"text_short_checker", "text_checker"}:
        from core.checkers.translation_description_checker import check_translation_description_answer

        translation_verdict = check_translation_description_answer(student_answer, expected_answer)
        if translation_verdict is not None:
            return translation_verdict
        return _normalize_scalar(student_answer).replace(" ", "") == _normalize_scalar(expected_answer).replace(" ", "")
    if checker_key == "ordered_inequality_checker" or equiv == "ordered_inequality":
        from core.checkers.ordered_inequality_checker import check_ordered_inequality_answer
        return check_ordered_inequality_answer(student_answer, expected_answer)
    if checker_key in {"inequality_solution_checker", "interval_checker"} or equiv in {
        "interval_equivalence",
        "inequality_solution",
    }:
        from core.checkers.inequality_solution_checker import check_inequality_solution_answer
        verdict = check_inequality_solution_answer(student_answer, expected_answer)
        return bool(verdict)
    from core.checkers.expression_equivalence_checker import check_expression_equivalence_answer

    if check_expression_equivalence_answer(student_answer, expected_answer, answer_contract=part):
        return True
    return False


# These reviewed, digest-bound operations explicitly request simplest integer
# ratios in separate numeric blanks. Group only the corresponding fields;
# lengths, variable values and unrelated subquestions are never ratio groups.
_JUNIOR_RATIO_GROUPS = {
    "11_src01": ((1, 2, 3), (4, 5), (6, 7)),
    **{f"11_src{n:02d}": ((1, 2, 3),) for n in (3, 4, 5, 6, 8, 23)},
    "11_src25": ((1, 2),),
    "11_src07": ((1, 2), (3, 4), (5, 6, 7)),
    **{f"11_src{n:02d}": ((1, 2, 3), (4, 5, 6)) for n in (12, 13, 22)},
    "12_src01": ((1, 2), (3, 4)),
    "12_src02": ((1, 2, 3),),
    "12_src20": ((1, 2),),
    "14_src08": ((3, 4),),
    "14_src23": ((1, 2),),
    "14_src26": ((3, 4),),
}


def _annotate_junior_ratio_feedback(rows: list[dict[str, Any]], payload: dict[str, Any]) -> None:
    """Annotate equivalent but noncanonical ratio answers without changing scores."""
    if not str(payload.get("skill_id") or "").startswith("jh_\u6578\u5b783\u4e0a_"):
        return
    operation = str(payload.get("problem_type_id") or "")
    prefix = "junior_kx_3up_"
    if not operation.startswith(prefix):
        return
    groups = _JUNIOR_RATIO_GROUPS.get(operation[len(prefix):], ())
    by_key = {row["key"]: row for row in rows}
    for group_number, indices in enumerate(groups, 1):
        members = [by_key.get(f"part_{i}") for i in indices]
        if any(row is None or row["reason"] not in {"correct", "incorrect"} for row in members):
            continue
        if all(row["correct"] for row in members):
            continue
        actual = [_exact_part_number(row["student_answer"]) for row in members]
        expected = [_exact_part_number(row["expected_answer"]) for row in members]
        if any(v is None for v in actual + expected):
            continue
        pivot = next((i for i, v in enumerate(expected) if v), None)
        if pivot is None:
            continue
        factor = actual[pivot] / expected[pivot]
        # Positive proportionality only; an all-zero or negative multiple is
        # not an acceptable positive ratio and must not receive this hint.
        if factor <= 0 or factor == 1 or any(a != factor * b for a, b in zip(actual, expected)):
            continue
        for row in members:
            row["reason"] = "ratio_equivalent_not_simplest"
            row["ratio_group"] = group_number


def check_multi_part_answer(
    student_answer: Any,
    correct_answer: Any,
    *,
    answer_contract: dict[str, Any] | None = None,
    payload: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Check multi-part answers where each part can use its own checker.

    Contract shape:
      {
        "answer_type": "multi_part",
        "checker": "multi_part_answer_checker",
        "equivalence_type": "multi_part_answer",
        "parts": [
          {
            "key": "equation",
            "label": "equation",
            "checker": "linear_equation_equivalent_checker",
            "equivalence_type": "linear_equation_equivalent",
            "expected_answer": "x + y - 6 = 0",
          }
        ],
      }
    """
    ac = answer_contract if isinstance(answer_contract, dict) else {}
    if not ac and isinstance(payload, dict) and isinstance(payload.get("answer_contract"), dict):
        ac = payload["answer_contract"]
    parts = ac.get("parts") if isinstance(ac.get("parts"), list) else []

    per_part_results: list[dict[str, Any]] = []
    failed_parts: list[str] = []
    normalized_student: dict[str, Any] = {}
    normalized_correct: dict[str, Any] = {}

    for index, raw_part in enumerate(parts):
        if not isinstance(raw_part, dict):
            continue
        part_contract = dict(raw_part)
        if contract_requires_factorized_form(ac, payload) and not part_contract.get("required_form"):
            part_contract["required_form"] = ac.get("required_form") or "factorized"
            part_contract.setdefault(
                "problem_type_id",
                ac.get("problem_type_id") or (payload or {}).get("problem_type_id"),
            )
        key = _part_key(part_contract, index)
        label = str(
            part_contract.get("display_label")
            or part_contract.get("label")
            or part_contract.get("prompt")
            or key
        ).strip()
        checker = str(part_contract.get("checker") or part_contract.get("checker_key") or "").strip()
        equivalence = str(part_contract.get("equivalence_type") or part_contract.get("answer_equivalence") or "").strip()
        expected = raw_part.get("expected_answer")
        if expected is None:
            expected = _value_for_part(correct_answer, key, index)
        student = _value_for_part(student_answer, key, index)

        is_drawing = _is_drawing_part(part_contract)
        if is_drawing:
            part_contract["_drawing_context"] = {
                "skill_id": str((payload or {}).get("skill_id") or ""),
                "component_id": str((payload or {}).get("component_id") or ""),
                "problem_type_id": str((payload or {}).get("problem_type_id") or ""),
                "checker_key": "free_response_drawing_checker",
            }
        drawing_present = bool(_drawing_images(student)[0]) if is_drawing else False
        if is_drawing and (part_contract.get("expected_drawing_spec") or {}).get("drawing_type")=="junior_number_line":
            # Exact marker mode emits a mathematical interval, not a picture of
            # fabricated ink. It remains a real student answer, not "missing".
            import json
            try:
                obj=json.loads(student) if isinstance(student,str) else student
                drawing_present=drawing_present or (isinstance(obj,dict) and isinstance(obj.get("segments"),list) and bool(obj["segments"]))
            except (ValueError,TypeError):pass
        missing = student is None or (not is_drawing and _normalize_scalar(student) == "") or (is_drawing and not drawing_present)
        supported = checker in SUPPORTED_PART_CHECKERS or equivalence in {
            "numeric_exact",
            "numeric_equivalence",
            "rational_equivalent",
            "fraction_equal",
            "algebraic_equivalent",
            "expression_equivalence",
            "factorized_form",
            "equation_equivalent",
            "linear_equation_equivalent",
            "choice_label",
            "decimal_tolerance",
            "decimal_expansion_exact",
            "simplest_fraction_exact",
            "linear_relation_set",
            "coordinate_pair_equivalence",
            "strict_between_bounds",
            "unordered_solution_set",
            "ordered_inequality",
            "interval_equivalence",
            "inequality_solution",
        }
        correct = False
        reason = ""
        if missing:
            reason = "missing_part"
        elif not supported:
            reason = "unsupported_part_checker"
        else:
            from core.gencode.b1_division_answer_notation import clean_allowed_notation, grade_scoped_numeric, notation_for

            context = payload or {}
            notation = notation_for(context.get("skill_id"), context.get("component_id"), key)
            numeric = grade_scoped_numeric(student, expected, context, key, checker)
            if numeric is not None:
                correct = numeric
            elif notation == "symbolic" and checker == "text_short_checker":
                from core.gencode.remainder_theorem_symbolic import answers_equivalent_symbolic_f

                correct = answers_equivalent_symbolic_f(student, expected)
            else:
                cleaned = clean_allowed_notation(student, notation) if notation else student
                # Kangxuan 1-up 2-3 workbook's verified mathematical contract
                # explicitly permits reduced mixed fractions. Other simplest
                # fraction contracts (e.g. recurring decimal conversion) stay strict.
                if (checker=="simplest_fraction_checker"
                    and str(context.get("problem_type_id") or "").startswith("junior_kx_wb_1up_23_")
                    and str(context.get("skill_id") or "").startswith("jh_數學1上_")):
                    part_contract["allow_reduced_mixed"]=True
                correct = cleaned is not None and _check_part(
                    student_answer=cleaned,
                    expected_answer=expected,
                    checker=checker,
                    equivalence_type=equivalence,
                    part=part_contract,
                )
            reason = "correct" if correct else "incorrect"

        normalized_student[key] = "[drawing]" if is_drawing else student
        normalized_correct[key] = "[expected_drawing_spec]" if is_drawing else expected
        row = {
            "key": key,
            "label": label,
            "display_label": label,
            "checker": checker,
            "equivalence_type": equivalence,
            "correct": correct,
            "reason": reason,
            "student_answer": "[drawing]" if is_drawing else student,
            "expected_answer": "[expected_drawing_spec]" if is_drawing else expected,
        }
        # Explicit single-field simplest-integer ratios retain their score
        # but distinguish a correct proportional value from a wrong ratio.
        if reason == "incorrect" and part_contract.get("required_form") == "junior_simplest_integer_ratio":
            from core.checkers.junior_ratio_proportion_checker import check_ratio
            if check_ratio(student, expected, simplest=False):
                row["reason"] = "ratio_equivalent_not_simplest"
                row["ratio_group"] = -(index + 1)
        per_part_results.append(row)
        if not correct:
            failed_parts.append(key)

    # Only fields explicitly marked interchangeable by the generator may swap.
    # Compare whole pairings, never let one correct equation fill both fields.
    if (
        ac.get("part_order") == "interchangeable_pair"
        and failed_parts
        and len(parts) == len(per_part_results) == 2
        and all(row["reason"] != "unsupported_part_checker" for row in per_part_results)
    ):
        alternative = []
        for index, row in enumerate(per_part_results):
            expected = per_part_results[1 - index]["expected_answer"]
            alternative.append(
                row["reason"] != "missing_part"
                and _check_part(
                    student_answer=row["student_answer"],
                    expected_answer=expected,
                    checker=row["checker"],
                    equivalence_type=row["equivalence_type"],
                    part={**parts[index], "expected_answer": expected},
                )
            )
        if sum(alternative) > sum(row["correct"] for row in per_part_results):
            expected_pair = [row["expected_answer"] for row in reversed(per_part_results)]
            failed_parts = []
            for row, correct, expected in zip(per_part_results, alternative, expected_pair):
                row["expected_answer"] = normalized_correct[row["key"]] = expected
                row["correct"] = correct
                if row["reason"] != "missing_part":
                    row["reason"] = "correct" if correct else "incorrect"
                if not correct:
                    failed_parts.append(row["key"])

    # A single digest-bound square-difference task has two interchangeable
    # factor blanks among other independent fields.  Apply a bijection only
    # to those two fields, so repeating the same factor can never pass.
    if (str((payload or {}).get("problem_type_id") or "")=="junior_kx_2up_31_src15"
            and str((payload or {}).get("skill_id") or "").startswith("jh_數學2上_")
            and len(parts)==len(per_part_results)==4):
        indices=[i for i,p in enumerate(parts) if p.get("commutative_pair")=="factor_pair_15"]
        if indices==[2,3]:
            pair=[per_part_results[i] for i in indices]
            swapped=[row["reason"]!="missing_part" and _check_part(student_answer=row["student_answer"],expected_answer=other["expected_answer"],checker=row["checker"],equivalence_type=row["equivalence_type"],part=parts[i]) for i,row,other in zip(indices,pair,reversed(pair))]
            if sum(swapped)>sum(row["correct"] for row in pair):
                expected_values=[row["expected_answer"] for row in reversed(pair)]
                for row,ok,expected in zip(pair,swapped,expected_values):
                    row["expected_answer"]=normalized_correct[row["key"]]=expected
                    row["correct"]=ok
                    if row["reason"]!="missing_part":row["reason"]="correct" if ok else "incorrect"
                failed_parts=[row["key"] for row in per_part_results if not row["correct"]]

    _annotate_junior_ratio_feedback(per_part_results, payload or {})

    overall_correct = bool(parts) and not failed_parts and len(per_part_results) == len(parts)
    return {
        "overall_correct": overall_correct,
        "is_correct": overall_correct,
        "checker": "multi_part_answer_checker",
        "per_part_results": per_part_results,
        "failed_parts": failed_parts,
        "normalized_student_answer": normalized_student,
        "normalized_correct_answer": normalized_correct,
    }
