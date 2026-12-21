"""Grading for Math4A unit 8 systems, solution families, matrices and equations."""
from __future__ import annotations

from fractions import Fraction
import json
import re

from .algebra import (
    F, NO_SOLUTION, family_texts, is_no_solution, number, parallel, parse_affine,
    parse_equation, plain, proportional, solution,
)
from .safe_math import ParseError

SOURCE_CHECKER = "math4a_u08_source_contract"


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
        return dict(response)
    if isinstance(response, (list, tuple)) and len(response) == len(parts):
        return {part["key"]: value for part, value in zip(parts, response)}
    if len(parts) == 1 and isinstance(response, (int, float, Fraction)):
        return {parts[0]["key"]: response}
    return {}


def check_number(value, expected):
    try:
        return number(value) == number(expected)
    except (ParseError, ValueError, TypeError, ZeroDivisionError, OverflowError):
        return False


def check_choice(value, expected, choices):
    if not isinstance(value, (str, int)) or isinstance(value, bool):
        return False
    text = str(value).strip()
    allowed = {str(item.get("value")) for item in choices}
    labels = {str(item.get("label")): str(item.get("value")) for item in choices}
    if text in labels and text not in allowed:
        text = labels[text]
    if text in {"O", "o", "〇", "◯"}:
        text = "○"
    if text in {"X", "x", "✕", "✖", "╳"}:
        text = "×"
    return text == str(expected)


def check_equation(value, expected):
    try:
        actual = parse_equation(value)
        target = [F(v) for v in expected]
        return proportional(actual, target)
    except (ParseError, ValueError, TypeError, ZeroDivisionError, OverflowError):
        return False


def check_matrix_cell(value, expected):
    return check_number(value, expected)


def _system_kind(system):
    return solution(system)


def check_family(values, system):
    """Accept a complete one-parameter family describing the same solution line."""
    kind, data = _system_kind(system)
    if kind != "infinite" or data is None:
        return False
    point, direction = data
    parsed = []
    parameters = set()
    try:
        for coordinate, value in zip("xyz", values):
            if not isinstance(value, str):
                if isinstance(value, (int, Fraction)) and not isinstance(value, bool):
                    value = plain(value)
                else:
                    return False
            constant, slope, parameter = parse_affine(value, coordinate)
            parsed.append((constant, slope))
            if slope != 0:
                if parameter is None:
                    return False
                parameters.add(parameter)
    except (ParseError, ValueError, TypeError, ZeroDivisionError, OverflowError):
        return False
    if len(parameters) > 1:
        return False
    candidate_point = tuple(item[0] for item in parsed)
    candidate_direction = tuple(item[1] for item in parsed)
    if candidate_direction == (0, 0, 0):
        return False
    if not parallel(candidate_direction, direction):
        return False
    # The starting point must lie on the solution line.
    difference = tuple(a - b for a, b in zip(candidate_point, point))
    if not parallel(difference, direction):
        return False
    for row in system:
        row = [F(v) for v in row]
        if sum(row[i] * candidate_point[i] for i in range(3)) != row[3]:
            return False
        if sum(row[i] * candidate_direction[i] for i in range(3)) != 0:
            return False
    return True


def check_unique(values, system):
    kind, data = _system_kind(system)
    if kind != "unique":
        return False
    try:
        actual = tuple(number(value) for value in values)
    except (ParseError, ValueError, TypeError, ZeroDivisionError, OverflowError):
        return False
    return actual == tuple(data)


def _status_value(value):
    text = str(value).strip()
    if is_no_solution(text):
        return "none"
    if text in {"有解", "有解（請填寫 x、y、z）", "有解(請填寫 x、y、z)", "solved"}:
        return "solved"
    return text


def _group_result(members, submitted):
    first = members[0]
    group = first["solution_group"]
    kind = first["solution_kind"]
    system = first["system"]
    status_part = next((part for part in members if part.get("role") == "status"), None)
    coordinates = [part for part in members if part.get("role") == "coordinate"]
    status = submitted.get(status_part["key"]) if status_part else None
    values = [submitted.get(part["key"]) for part in coordinates]
    result = {}
    status_blank = blank(status)
    no_solution_selected = not status_blank and _status_value(status) == "none"
    coordinates_say_none = any(is_no_solution(value) for value in values if isinstance(value, str))

    if kind == "none":
        okay = (no_solution_selected or coordinates_say_none) and all(
            blank(value) or is_no_solution(value) for value in values
        )
        if not status_blank and not no_solution_selected and _status_value(status) == "solved" and not coordinates_say_none:
            okay = False
        if status_part:
            if status_blank and not coordinates_say_none:
                result[status_part["key"]] = "missing_part"
            else:
                result[status_part["key"]] = "correct" if okay else "incorrect"
        for part, value in zip(coordinates, values):
            if blank(value) or is_no_solution(value):
                result[part["key"]] = "correct" if okay else ("missing_part" if blank(value) and status_blank else "incorrect")
            else:
                result[part["key"]] = "incorrect"
        if okay:
            for part in members:
                result[part["key"]] = "correct"
        return result

    if no_solution_selected or coordinates_say_none:
        for part in members:
            value = submitted.get(part["key"])
            result[part["key"]] = "missing_part" if blank(value) and part.get("role") == "coordinate" else "incorrect"
        if status_part and not status_blank:
            result[status_part["key"]] = "incorrect"
        return result

    if status_part:
        if status_blank:
            result[status_part["key"]] = "correct" if all(not blank(v) for v in values) else "missing_part"
        else:
            result[status_part["key"]] = "correct" if _status_value(status) == "solved" else "incorrect"

    missing = [blank(value) for value in values]
    if any(missing):
        for part, is_missing in zip(coordinates, missing):
            result[part["key"]] = "missing_part" if is_missing else "incorrect"
        # Keep individually correct coordinates marked correct when others are missing.
        if kind == "unique":
            expected = solution(system)[1]
            for part, value, target, is_missing in zip(coordinates, values, expected, missing):
                if not is_missing:
                    result[part["key"]] = "correct" if check_number(value, plain(target)) else "incorrect"
        return result

    if kind == "unique":
        expected = solution(system)[1]
        for part, value, target in zip(coordinates, values, expected):
            result[part["key"]] = "correct" if check_number(value, plain(target)) else "incorrect"
    elif kind == "infinite":
        okay = check_family(values, system)
        for part in coordinates:
            result[part["key"]] = "correct" if okay else "incorrect"
    else:
        for part in coordinates:
            result[part["key"]] = "incorrect"
    if status_part and result.get(status_part["key"]) == "incorrect":
        pass
    return result


def _match(part, value):
    checker = part.get("checker")
    expected = part.get("answer")
    if checker == "number":
        return check_number(value, expected)
    if checker in {"true_false", "choice"}:
        return check_choice(value, expected, part.get("choices") or [])
    if checker == "equation":
        return check_equation(value, part["equation"])
    if checker == "matrix_cell":
        return check_matrix_cell(value, expected)
    if checker == "parameter_condition":
        return check_condition(value, part["condition_value"], part.get("parameter_name", "a"))
    if checker == "case_text":
        return check_other_case(value, part.get("parameter_name", "a"), part["condition_value"])
    return False


def check_condition(value, expected, name):
    if not isinstance(value, (str, int, Fraction)) or isinstance(value, bool):
        return False
    text = str(value).strip().replace("＝", "=").replace("−", "-")
    text = text.replace(r"\(", "").replace(r"\)", "").replace("$", "")
    text = re.sub(rf"^\s*{re.escape(name)}\s*=\s*", "", text)
    text = re.sub(r"^\s*當\s*", "", text)
    return check_number(text, expected)


def check_other_case(value, name, critical):
    if not isinstance(value, str):
        return False
    text = re.sub(r"\s+", "", value.replace("＝", "=").replace("−", "-"))
    text = text.replace(r"\ne", "≠").replace(r"\neq", "≠").replace("!=", "≠")
    text = text.replace("，", ",").replace("。", "")
    critical = plain(critical)
    patterns = [
        rf"^(?:當)?{name}≠{re.escape(critical)}(?:時)?[,，]?(?:原聯立方程式)?(?:無解|沒有解)$",
        rf"^(?:原聯立方程式)?(?:無解|沒有解)[,，]?(?:當)?{name}≠{re.escape(critical)}(?:時)?$",
        rf"^(?:當)?{name}≠{re.escape(critical)}(?:時)?$",
    ]
    if any(re.fullmatch(pattern, text) for pattern in patterns):
        return True
    return text in {"無解", "沒有解", f"{name}不等於{critical}時無解"}


def grade_details(question, response):
    if question.get("graded") is False:
        return None, []
    parts = [part for part in (question.get("answer_contract") or {}).get("parts", []) if part.get("scored", True)]
    if not isinstance(response, (str, dict, list, tuple, int, float)) or len(str(response)) > 4096:
        return False, []
    submitted = submitted_parts(parts, response)
    groups = {}
    for part in parts:
        if part.get("solution_group"):
            groups.setdefault(part["solution_group"], []).append(part)
    assignment = {}
    for members in groups.values():
        assignment.update(_group_result(members, submitted))
    details = []
    for part in parts:
        if part["key"] in assignment:
            reason = assignment[part["key"]]
        else:
            value = submitted.get(part["key"])
            if blank(value):
                reason = "missing_part"
            else:
                reason = "correct" if _match(part, value) else "incorrect"
        details.append({
            "key": part["key"],
            "label": part.get("label", part["key"]),
            "correct": reason == "correct",
            "reason": reason,
        })
    extra = set(submitted) - {part["key"] for part in parts}
    correct = bool(details) and not extra and all(item["correct"] for item in details)
    return correct, details


def canonical_family(system):
    kind, data = solution(system)
    if kind != "infinite":
        return None
    return family_texts(*data)
