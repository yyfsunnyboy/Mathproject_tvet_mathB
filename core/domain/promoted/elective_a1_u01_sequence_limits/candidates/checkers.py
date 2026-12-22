"""Grading for elective mathematics A upper unit 1 answers."""
from __future__ import annotations

import json
import re

import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

SOURCE_CHECKER = "elective_a1_u01_source_contract"
N = sp.Symbol("n", positive=True)
K = sp.Symbol("k", positive=True)
TRANSFORMS = standard_transformations + (implicit_multiplication_application, convert_xor)
LOCALS = {
    "n": N,
    "k": K,
    "sqrt": sp.sqrt,
    "sin": sp.sin,
    "cos": sp.cos,
    "pi": sp.pi,
    "e": sp.E,
}
ALLOWED = re.compile(r"^[0-9A-Za-z_+\-*/^().,{}\[\]\\\s√π×÷·−]+$")


class ParseError(ValueError):
    pass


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
    return {}


def normalize_text(value):
    text = str(value).strip()
    text = text.replace("\\left", "").replace("\\right", "")
    text = text.replace("\\(", "").replace("\\)", "").replace("$", "")
    text = text.replace("\\dfrac", "\\frac").replace("\\tfrac", "\\frac")
    text = text.replace("\\cdot", "*").replace("\\times", "*").replace("×", "*")
    text = text.replace("\\div", "/").replace("÷", "/")
    text = text.replace("−", "-").replace("–", "-")
    text = text.replace("\\pi", "pi").replace("π", "pi")
    text = text.replace("{,}", "")
    text = re.sub(r"\\sqrt\s*\[\s*\]\s*", r"\\sqrt", text)
    for _ in range(6):
        updated = re.sub(r"\\sqrt\s*\{\s*([^{}]+)\s*\}", r"sqrt(\1)", text)
        updated = re.sub(r"\\frac\s*\{\s*([^{}]+)\s*\}\s*\{\s*([^{}]+)\s*\}", r"((\1)/(\2))", updated)
        if updated == text:
            break
        text = updated
    text = re.sub(r"√\s*\(\s*([^()]+)\s*\)", r"sqrt(\1)", text)
    text = re.sub(r"√\s*([0-9]+)", r"sqrt(\1)", text)
    text = text.replace("^", "**")
    text = re.sub(r"\^\s*\{\s*([^{}]+)\s*\}", r"**(\1)", text)
    text = re.sub(r"_\s*\{\s*([^{}]+)\s*\}", r"_\1", text)
    text = re.sub(r"\\[a-zA-Z]+", "", text)
    text = text.replace("{", "(").replace("}", ")")
    text = re.sub(r"^\s*(?:[A-Za-z](?:_?\(?n(?:-1)?\)?)?|lim(?:_\{?n(?:\\to|→)[^}]*)?)\s*=\s*", "", text)
    return text.strip()


def parse_expression(value):
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        raise ParseError("unsupported answer")
    text = normalize_text(value)
    if not text or len(text) > 400 or not ALLOWED.match(text):
        raise ParseError("invalid characters")
    if re.search(r"__|import|lambda|exec|eval", text):
        raise ParseError("invalid name")
    names = set(re.findall(r"[A-Za-z_]+", text))
    if not names <= set(LOCALS):
        raise ParseError("unknown symbol")
    try:
        expr = parse_expr(text, local_dict=LOCALS, transformations=TRANSFORMS, evaluate=True)
    except Exception as exc:
        raise ParseError("cannot parse") from exc
    if not isinstance(expr, sp.Expr) or expr.has(sp.zoo, sp.nan, sp.oo, -sp.oo):
        raise ParseError("undefined")
    return expr


def equivalent(value, expected):
    try:
        given = parse_expression(value)
        target = parse_expression(expected)
    except (ParseError, ValueError, TypeError, ZeroDivisionError):
        return False
    try:
        return sp.simplify(given - target) == 0
    except Exception:
        return False


def check_fraction_form(value, expected):
    text = normalize_text(value)
    if "/" not in text and "frac" not in str(value):
        # Integers are fractions with denominator 1 and remain acceptable only when expected is integral.
        if not re.fullmatch(r"-?\d+", text):
            return False
    return equivalent(value, expected)


def check_status(value, expected):
    if not isinstance(value, str):
        return False
    text = value.strip().replace(" ", "")
    aliases = {
        "收斂": "收斂", "收敛": "收斂", "收斂數列": "收斂", "收斂級數": "收斂",
        "發散": "發散", "发散": "發散", "發散數列": "發散", "發散級數": "發散",
    }
    return aliases.get(text) == expected


def check_limit_or_none(value, expected):
    if expected == "不存在":
        if blank(value):
            return True
        if isinstance(value, str) and value.strip().replace(" ", "") in {
            "不存在", "無", "沒有", "發散", "不存在極限", "極限不存在", "和不存在",
        }:
            return True
        return False
    if blank(value):
        return False
    return equivalent(value, expected)


def _choice_text(value):
    text = str(value).strip()
    if text in {"O", "o", "〇", "◯"}:
        return "○"
    if text in {"X", "x", "✕", "✖", "╳"}:
        return "×"
    circled = {"①": "1", "②": "2", "③": "3", "④": "4"}
    return circled.get(text, text).strip("()（）")


def check_choice(value, expected, choices):
    if not isinstance(value, (str, int)) or isinstance(value, bool):
        return False
    text = _choice_text(value)
    allowed = {str(item.get("value")) for item in choices if isinstance(item, dict)}
    if text not in allowed:
        return False
    return text == _choice_text(expected)


def check_multi_choice(value, expected, choices):
    if isinstance(value, str):
        tokens = [token for token in re.split(r"[,，、;\s]+", value.strip()) if token]
    elif isinstance(value, (list, tuple, set)):
        tokens = [str(token).strip() for token in value]
    else:
        return False
    tokens = [_choice_text(token) for token in tokens]
    if len(tokens) != len(set(tokens)):
        return False
    allowed = {str(item.get("value")) for item in choices}
    if any(token not in allowed for token in tokens):
        return False
    wanted = {_choice_text(token) for token in str(expected).split(",") if token.strip()}
    return set(tokens) == wanted


def split_terms(text):
    text = normalize_text(text)
    text = text.replace("\\cdots", "").replace("...", "").replace("⋯", "")
    terms = []
    depth = 0
    current = ""
    for index, char in enumerate(text):
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
        if char in "+-" and depth == 0 and index > 0 and current.strip() and text[index - 1] not in "*/(":
            terms.append(current)
            current = char
        else:
            current += char
    if current.strip():
        terms.append(current)
    return [term.strip() for term in terms if term.strip()]


def check_expansion(value, expected):
    if not isinstance(value, str):
        return False
    given = split_terms(value)
    wanted = split_terms(expected)
    if len(given) != len(wanted) or len(wanted) < 2:
        return False
    return all(equivalent(a, b) for a, b in zip(given, wanted))


def check_solution_set(values, expected):
    tokens = []
    for value in values:
        if blank(value):
            return None
        pieces = [piece.strip() for piece in re.split(r"[,，;；]|或", str(value)) if piece.strip()]
        tokens.extend(pieces)
    wanted = [piece.strip() for piece in str(expected).split(",") if piece.strip()]
    if len(tokens) != len(wanted):
        return False
    try:
        given = sorted((sp.nsimplify(parse_expression(token)) for token in tokens), key=lambda item: float(item))
        target = sorted((sp.nsimplify(parse_expression(token)) for token in wanted), key=lambda item: float(item))
    except Exception:
        return False
    if len(set(given)) != len(given):
        return False
    return all(sp.simplify(a - b) == 0 for a, b in zip(given, target))


def check_quantity(value, expected):
    if not isinstance(value, (str, int, float)) or isinstance(value, bool):
        return False
    text = str(value).strip()
    text = re.sub(r"\s*(萬顆|万颗|萬)\s*$", "", text)
    return equivalent(text, expected)


def grade_details(question, response):
    if question.get("graded") is False:
        return None, []
    contract = question.get("answer_contract") or {}
    parts = [part for part in contract.get("parts", []) if part.get("scored", True)]
    if not isinstance(response, (str, dict, list, tuple, int, float)) or len(str(response)) > 8192:
        return False, []
    submitted = submitted_parts(parts, response)
    assignment = {}
    groups = {}
    for part in parts:
        if part.get("solution_set"):
            groups.setdefault(part["solution_set"], []).append(part)
    for members in groups.values():
        values = [submitted.get(part["key"]) for part in members]
        if all(blank(value) for value in values):
            for part in members:
                assignment[part["key"]] = "missing_part"
            continue
        matched = check_solution_set(values, ",".join(members[0].get("solution_values") or [member["answer"] for member in members]))
        for part, value in zip(members, values):
            if blank(value):
                assignment[part["key"]] = "missing_part"
            else:
                assignment[part["key"]] = "correct" if matched else "incorrect"

    details = []
    for part in parts:
        if part["key"] in assignment:
            reason = assignment[part["key"]]
        else:
            value = submitted.get(part["key"])
            checker = part.get("checker")
            if blank(value) and checker != "limit_or_none":
                reason = "missing_part"
            else:
                if checker == "number":
                    okay = equivalent(value, part["answer"])
                elif checker == "fraction":
                    okay = check_fraction_form(value, part["answer"])
                elif checker == "expression":
                    okay = equivalent(value, part["answer"])
                elif checker == "status":
                    okay = check_status(value, part["answer"])
                elif checker == "limit_or_none":
                    okay = check_limit_or_none(value, part["answer"])
                elif checker in {"choice", "true_false", "single_choice"}:
                    okay = check_choice(value, part["answer"], part.get("choices") or [])
                elif checker == "multi_choice":
                    okay = check_multi_choice(value, part["answer"], part.get("choices") or [])
                elif checker == "expansion":
                    okay = check_expansion(value, part["answer"])
                elif checker == "quantity":
                    okay = check_quantity(value, part["answer"])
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
    extra = set(submitted) - known
    correct = bool(details) and not extra and all(item["correct"] for item in details)
    return correct, details
