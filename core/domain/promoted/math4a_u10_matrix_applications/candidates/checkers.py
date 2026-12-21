"""Grading for Math4A unit 10 coordinates, matrices, ratios, proportions and equations."""
from __future__ import annotations

from fractions import Fraction
import json
import re

from .algebra import ParseError, Surd, parse_equation, parse_matrix_text, parse_number

SOURCE_CHECKER = "math4a_u10_source_contract"


def blank(value):
    if value is None:
        return True
    if isinstance(value, str):
        return not value.strip()
    if isinstance(value, (list, tuple, dict)):
        return len(value) == 0
    return False


def submitted_parts(parts, response):
    if isinstance(response, str):
        text = response.strip()
        if text.startswith("{") and text.endswith("}"):
            try:
                decoded = json.loads(text)
            except ValueError:
                decoded = None
            if isinstance(decoded, dict):
                return decoded
        if len(parts) == 1:
            return {parts[0]["key"]: response}
        return {}
    if isinstance(response, dict):
        result = dict(response)
        for part in parts:
            group = part.get("matrix_group")
            if not group or part["key"] in result or part.get("role") != "matrix_cell":
                continue
            whole = result.get(group)
            if whole is None:
                continue
            try:
                parsed = parse_matrix_text(whole)
            except (ParseError, ValueError, TypeError, ZeroDivisionError):
                continue
            rows = len(parsed)
            cols = len(parsed[0]) if parsed else 0
            if (rows, cols) != (part.get("matrix_rows"), part.get("matrix_cols")):
                result[part["key"]] = "__shape_mismatch__"
            else:
                result[part["key"]] = parsed[part["matrix_row"] - 1][part["matrix_col"] - 1]
        return result
    if isinstance(response, (list, tuple)) and len(response) == len(parts):
        return {part["key"]: value for part, value in zip(parts, response)}
    return {}


def _strip_assignment(value):
    text = str(value).strip()
    return re.sub(r"^\s*[A-Za-z](?:_\{?\d+\}?|')?\s*=\s*", "", text)


def check_number(value, expected):
    if value == "__shape_mismatch__" or isinstance(value, (list, dict, bool)):
        return False
    try:
        text = _strip_assignment(value) if isinstance(value, str) else value
        if isinstance(text, str):
            text = re.sub(r"(?:毫升|mL|ml)\s*$", "", text).strip()
        return parse_number(text) == parse_number(expected)
    except (ParseError, ValueError, TypeError, ZeroDivisionError, OverflowError):
        return False


def check_angle(value, expected):
    if not isinstance(value, (str, int, float)) or isinstance(value, bool):
        return False
    text = str(value).strip()
    text = re.sub(r"^\s*\\?angle\s*POP'?\s*=\s*", "", text)
    text = re.sub(r"^\s*∠\s*POP'?\s*=\s*", "", text)
    try:
        parsed = parse_number(text)
        target = parse_number(expected)
    except (ParseError, ValueError, TypeError, ZeroDivisionError):
        return False
    # The question asks for the unsigned angle between 0 and 180 degrees.
    if not parsed.is_rational() or parsed.c[0] < 0 or parsed.c[0] > 180:
        return False
    return parsed == target


def check_percent(value, expected):
    """Accept 69%, 69, 0.69 and 69/100 as the same proportion."""
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        return False
    text = str(value).strip().replace("％", "%")
    percent = text.endswith("%")
    if percent:
        text = text[:-1].strip()
    text = _strip_assignment(text)
    try:
        parsed = parse_number(text)
        target = parse_number(str(expected).replace("%", ""))
    except (ParseError, ValueError, TypeError, ZeroDivisionError):
        return False
    if not parsed.is_rational() or not target.is_rational():
        return False
    number = parsed.c[0]
    wanted = target.c[0]
    if percent:
        return number == wanted
    if number == wanted:
        return True
    # A decimal or fraction below 1 is the proportion itself.
    return 0 <= number <= 1 and wanted > 1 and number * 100 == wanted


def check_ratio(value, expected):
    if not isinstance(value, str):
        return False
    text = str(value).strip().replace("：", ":").replace("比", ":")
    text = re.sub(r"^\s*[^:=]*面積比\s*=?\s*", "", text)
    pieces = None
    if ":" in text:
        pieces = [piece.strip() for piece in text.split(":")]
    else:
        cleaned = text.replace("\\frac", "")
        match = re.fullmatch(r"\{?([^{}/]+)\}?\s*/\s*\{?([^{}/]+)\}?", cleaned)
        if match:
            pieces = [match.group(1), match.group(2)]
        else:
            try:
                pieces = [text, "1"]
            except Exception:
                return False
    wanted = [piece.strip() for piece in str(expected).split(":")]
    if len(pieces) != 2 or len(wanted) != 2:
        return False
    try:
        a, b = parse_number(pieces[0]), parse_number(pieces[1])
        c, d = parse_number(wanted[0]), parse_number(wanted[1])
    except (ParseError, ValueError, TypeError, ZeroDivisionError):
        return False
    if b.is_zero() or d.is_zero() or a.is_zero() or c.is_zero():
        return False
    if float(a) * float(b) < 0 or float(c) * float(d) < 0:
        return False
    return a * d == b * c


def _choice_text(value):
    text = str(value).strip()
    if text in {"O", "o", "〇", "◯"}:
        return "○"
    if text in {"X", "x", "✕", "✖", "╳"}:
        return "×"
    circled = {"①": "1", "②": "2", "③": "3", "④": "4"}
    return circled.get(text, text)


def check_choice(value, expected, choices):
    if not isinstance(value, (str, int)) or isinstance(value, bool):
        return False
    text = _choice_text(value)
    labels = {str(item.get("label")): str(item.get("value")) for item in choices if isinstance(item, dict)}
    allowed = {str(item.get("value")) for item in choices if isinstance(item, dict)}
    if text in labels and text not in allowed:
        text = labels[text]
    text = _choice_text(text)
    return text == _choice_text(expected)


def check_equation(value, part):
    if not isinstance(value, str):
        return False
    try:
        given = parse_equation(value)
        target = parse_equation(part["answer"])
    except (ParseError, ValueError, TypeError, ZeroDivisionError):
        return False
    if not given.terms or not target.terms:
        return False
    # The equation must describe a circle: quadratic terms x^2 and y^2 with equal coefficients, no xy.
    if (2, 0) not in given.terms or (0, 2) not in given.terms:
        return False
    if given.terms[(2, 0)] != given.terms[(0, 2)] or (1, 1) in given.terms:
        return False
    keys = set(given.terms) | set(target.terms)
    pivot = next(key for key in sorted(target.terms) if not target.terms[key].is_zero())
    if pivot not in given.terms:
        return False
    factor = given.terms[pivot] / target.terms[pivot]
    if factor.is_zero():
        return False
    return all(given.terms.get(key, Surd(0)) == factor * target.terms.get(key, Surd(0)) for key in keys)


def _pair_values(parts, submitted):
    values = []
    for part in parts:
        value = submitted.get(part["key"])
        if blank(value):
            return None
        try:
            values.append(parse_number(_strip_assignment(value)))
        except (ParseError, ValueError, TypeError, ZeroDivisionError):
            values.append(None)
    return values


def grade_details(question, response):
    if question.get("graded") is False:
        return None, []
    contract = question.get("answer_contract") or {}
    parts = [part for part in contract.get("parts", []) if part.get("scored", True)]
    if not isinstance(response, (str, dict, list, tuple, int, float)) or len(str(response)) > 8192:
        return False, []
    submitted = submitted_parts(parts, response)
    assignment = {}

    # Two ordered pairs may exchange places, but the coordinates inside one pair stay ordered.
    groups = {}
    for part in parts:
        if part.get("solution_set"):
            groups.setdefault(part["solution_set"], []).append(part)
    for members in groups.values():
        pairs = {}
        for part in members:
            pairs.setdefault(part["pair_index"], {})[part["coordinate"]] = part
        ordered = [pairs[index] for index in sorted(pairs)]
        if any(blank(submitted.get(part["key"])) for part in members) and all(
                blank(submitted.get(part["key"])) for part in members):
            for part in members:
                assignment[part["key"]] = "missing_part"
            continue
        given = []
        for pair in ordered:
            coords = []
            for axis in ("x", "y"):
                value = submitted.get(pair[axis]["key"])
                try:
                    coords.append(None if blank(value) else parse_number(_strip_assignment(value)))
                except (ParseError, ValueError, TypeError, ZeroDivisionError):
                    coords.append(None)
            given.append(tuple(coords))
        expected = []
        for pair in ordered:
            expected.append(tuple(parse_number(pair[axis]["answer"]) for axis in ("x", "y")))
        complete = all(value is not None for pair in given for value in pair)
        matched = complete and sorted(given, key=lambda item: (float(item[0]), float(item[1]))) == sorted(
            expected, key=lambda item: (float(item[0]), float(item[1]))
        ) and len({tuple(item) for item in given}) == len(given)
        if matched:
            for part in members:
                assignment[part["key"]] = "correct"
        else:
            # Report positional correctness when the order of solutions is kept.
            for index, pair in enumerate(ordered):
                for axis in ("x", "y"):
                    part = pair[axis]
                    value = submitted.get(part["key"])
                    if blank(value):
                        assignment[part["key"]] = "missing_part"
                    else:
                        assignment[part["key"]] = "incorrect"

    details = []
    for part in parts:
        if part["key"] in assignment:
            reason = assignment[part["key"]]
        else:
            value = submitted.get(part["key"])
            if blank(value):
                reason = "missing_part"
            else:
                checker = part.get("checker")
                if checker in {"number", "matrix_cell"}:
                    okay = check_number(value, part["answer"])
                elif checker == "angle":
                    okay = check_angle(value, part["answer"])
                elif checker == "percent":
                    okay = check_percent(value, part["answer"])
                elif checker == "ratio":
                    okay = check_ratio(value, part["answer"])
                elif checker == "equation":
                    okay = check_equation(value, part)
                elif checker in {"choice", "true_false", "single_choice"}:
                    okay = check_choice(value, part["answer"], part.get("choices") or [])
                else:
                    okay = False
                reason = "correct" if okay else "incorrect"
        details.append({
            "key": part["key"],
            "label": part.get("label", part["key"]),
            "correct": reason == "correct",
            "reason": reason,
        })
    known = {part["key"] for part in parts}
    matrix_names = {part.get("matrix_group") for part in parts if part.get("matrix_group")}
    unscored = {part["key"] for part in contract.get("parts", []) if not part.get("scored", True)}
    extra = set(submitted) - known - matrix_names - unscored
    correct = bool(details) and not extra and all(item["correct"] for item in details)
    return correct, details
