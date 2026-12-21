"""Grading for Math4A unit 9 matrix entries, choices and unavailable products."""
from __future__ import annotations

from fractions import Fraction
import json
import re

from .algebra import equal, parse_entry, parse_identity_multiple, parse_matrix_text, plain, shape
from .safe_math import ParseError

SOURCE_CHECKER = "math4a_u09_source_contract"
UNAVAILABLE = {"沒有意義", "無意義", "不可乘", "不能相乘", "沒有反方陣", "無反方陣", "不存在", "奇異"}
AVAILABLE = {"有意義", "可乘", "有反方陣", "存在"}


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
        # A whole matrix may be submitted under its matrix name as LaTeX or nested lists.
        for part in parts:
            group = part.get("matrix_group")
            if not group or part["key"] in result:
                continue
            whole = result.get(group)
            if whole is None or part.get("role") != "matrix_cell":
                continue
            try:
                parsed = parse_matrix_text(whole)
            except (ParseError, ValueError, TypeError, ZeroDivisionError):
                continue
            rows, cols = shape(parsed)
            if (rows, cols) != (part.get("matrix_rows"), part.get("matrix_cols")):
                result[part["key"]] = "__shape_mismatch__"
            else:
                result[part["key"]] = plain(parsed[part["matrix_row"] - 1][part["matrix_col"] - 1])
        return result
    if isinstance(response, (list, tuple)):
        if len(parts) == 1 and parts[0].get("checker") == "multi_choice":
            return {parts[0]["key"]: list(response)}
        if len(response) == len(parts):
            return {part["key"]: value for part, value in zip(parts, response)}
    return {}


def check_number(value, expected):
    if value == "__shape_mismatch__":
        return False
    try:
        return parse_entry(value) == parse_entry(expected)
    except (ParseError, ValueError, TypeError, ZeroDivisionError, OverflowError):
        return False


def _choice_text(value):
    text = str(value).strip()
    if text in {"O", "o", "〇", "◯"}:
        return "○"
    if text in {"X", "x", "✕", "✖", "╳"}:
        return "×"
    return text


def check_choice(value, expected, choices):
    if not isinstance(value, (str, int)) or isinstance(value, bool):
        return False
    text = _choice_text(value)
    labels = {str(item.get("label")): str(item.get("value")) for item in choices if isinstance(item, dict)}
    allowed = {str(item.get("value")) for item in choices if isinstance(item, dict)}
    if text in labels and text not in allowed:
        text = labels[text]
    return text == str(expected)


def check_multi_choice(value, expected, choices):
    if isinstance(value, str):
        tokens = [token for token in re.split(r"[,，、;\s]+", value.strip()) if token]
    elif isinstance(value, (list, tuple, set)):
        tokens = [str(token).strip() for token in value]
    else:
        return False
    tokens = [token.strip("()（）") for token in tokens]
    if len(tokens) != len(set(tokens)):
        return False
    allowed = {str(item.get("value")) for item in choices}
    if any(token not in allowed for token in tokens):
        return False
    wanted = {token.strip() for token in str(expected).split(",") if token.strip()}
    return set(tokens) == wanted


def check_root_set(values, expected):
    tokens = []
    for value in values:
        if blank(value):
            return None
        if isinstance(value, str):
            text = value.strip().replace("−", "-")
            text = re.sub(r"\ba\s*=\s*", "", text)
            text = text.replace("或", ",").replace("、", ",")
            pieces = [piece.strip() for piece in re.split(r"[,，;；]", text) if piece.strip()]
            tokens.extend(pieces)
        else:
            tokens.append(value)
    try:
        parsed = [parse_entry(token) for token in tokens]
    except (ParseError, ValueError, TypeError, ZeroDivisionError):
        return False
    if len(parsed) != len(set(parsed)):
        return False
    return set(parsed) == set(expected)


def check_identity_expression(value, part):
    coefficient = parse_identity_multiple(value)
    if coefficient is not None:
        return coefficient == Fraction(part["identity_coefficient"])
    try:
        parsed = parse_matrix_text(value)
    except (ParseError, ValueError, TypeError, ZeroDivisionError):
        return False
    target = [[Fraction(part["identity_coefficient"]) if i == j else Fraction(0) for j in range(2)] for i in range(2)]
    return equal(parsed, target)


def _status(value):
    text = str(value).strip()
    if text in UNAVAILABLE:
        return "unavailable"
    if text in AVAILABLE:
        return "available"
    return ""


def _group_result(members, submitted):
    status_part = next(part for part in members if part.get("role") == "status")
    cells = [part for part in members if part.get("role") == "matrix_cell"]
    unavailable = status_part.get("availability") == "unavailable"
    status_value = submitted.get(status_part["key"])
    selected = "" if blank(status_value) else _status(status_value)
    filled = [not blank(submitted.get(cell["key"])) for cell in cells]
    result = {}
    if unavailable:
        okay = selected == "unavailable" and not any(filled)
        # Hidden cells are omitted by the page. A leftover value contradicts "unavailable".
        if blank(status_value):
            result[status_part["key"]] = "missing_part"
        else:
            result[status_part["key"]] = "correct" if okay else "incorrect"
        for cell, has_value in zip(cells, filled):
            result[cell["key"]] = "correct" if okay else ("incorrect" if has_value or not blank(status_value) else "missing_part")
        return result

    if selected == "unavailable":
        result[status_part["key"]] = "incorrect"
        for cell in cells:
            result[cell["key"]] = "incorrect" if not blank(submitted.get(cell["key"])) else "missing_part"
        return result
    if blank(status_value):
        result[status_part["key"]] = "correct" if all(filled) else "missing_part"
    else:
        result[status_part["key"]] = "correct" if selected == "available" else "incorrect"
    for cell in cells:
        value = submitted.get(cell["key"])
        if blank(value):
            result[cell["key"]] = "missing_part"
        else:
            result[cell["key"]] = "correct" if check_number(value, cell["answer"]) else "incorrect"
    return result


def grade_details(question, response):
    if question.get("graded") is False:
        return None, []
    parts = [part for part in (question.get("answer_contract") or {}).get("parts", []) if part.get("scored", True)]
    if not isinstance(response, (str, dict, list, tuple, int, float)) or len(str(response)) > 8192:
        return False, []
    submitted = submitted_parts(parts, response)
    assignment = {}
    groups = {}
    roots = []
    for part in parts:
        if part.get("availability_group"):
            groups.setdefault(part["availability_group"], []).append(part)
        if part.get("root_set"):
            roots.append(part)
    for members in groups.values():
        assignment.update(_group_result(members, submitted))
    if roots:
        expected = [Fraction(value) for value in roots[0]["root_values"]]
        verdict = check_root_set([submitted.get(part["key"]) for part in roots], expected)
        for part in roots:
            if verdict is None:
                assignment[part["key"]] = "missing_part" if blank(submitted.get(part["key"])) else "incorrect"
            else:
                assignment[part["key"]] = "correct" if verdict else (
                    "missing_part" if blank(submitted.get(part["key"])) else "incorrect"
                )
        if verdict is None and any(not blank(submitted.get(part["key"])) for part in roots):
            # One field may contain both roots.
            present = [submitted.get(part["key"]) for part in roots if not blank(submitted.get(part["key"]))]
            if check_root_set(present, expected) is True:
                for part in roots:
                    assignment[part["key"]] = "correct"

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
                if checker == "number" or checker == "matrix_cell":
                    okay = check_number(value, part["answer"])
                elif checker in {"choice", "true_false", "single_choice"}:
                    okay = check_choice(value, part["answer"], part.get("choices") or [])
                elif checker == "multi_choice":
                    okay = check_multi_choice(value, part["answer"], part.get("choices") or [])
                elif checker == "identity_multiple":
                    okay = check_identity_expression(value, part)
                elif checker == "matrix_text":
                    try:
                        okay = equal(parse_matrix_text(value), parse_matrix_text(part["answer"]))
                    except (ParseError, ValueError, TypeError, ZeroDivisionError):
                        okay = False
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
    extra = set(submitted) - known - matrix_names
    correct = bool(details) and not extra and all(item["correct"] for item in details)
    return correct, details
