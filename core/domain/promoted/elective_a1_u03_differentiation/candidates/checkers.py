"""Grading for elective mathematics A upper unit 3 answers.

Expressions are compared with SymPy, so equivalent forms such as
\\(6x-2\\) and \\(4+6(x-1)\\) agree.  Line equations are compared as lines,
and lists of points or lines are compared without regard to order.
Decimal answers that the textbook gives to a stated number of places are
compared with that decimal value; a tolerance is only as wide as half of
the last displayed place.  Differentiability and existence answers are
compared as words.
"""
from __future__ import annotations

import json
import re
from decimal import Decimal, InvalidOperation

import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

SOURCE_CHECKER = "elective_a1_u03_source_contract"
X = sp.Symbol("x", real=True)
Y = sp.Symbol("y", real=True)
TRANSFORMS = standard_transformations + (implicit_multiplication_application, convert_xor)
SYMBOLS = {name: sp.Symbol(name, real=True) for name in "abckntxy"}
LOCALS = {
    **SYMBOLS,
    "n": sp.Symbol("n", positive=True, integer=True),
    "sqrt": sp.sqrt,
    "Abs": sp.Abs,
    "pi": sp.pi,
}
ALLOWED = re.compile(r"^[0-9A-Za-z_+\-*/^().,{}\[\]\\\s√π×÷·−|<>≤≥≠=∪∩∈]+$")
CHOICE_CHECKERS = {"choice", "true_false", "single_choice", "multi_choice", "yes_no", "existence", "differentiability"}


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
            if isinstance(decoded, dict) and set(map(str, decoded)) & {part["key"] for part in parts}:
                return decoded
        if len(parts) == 1:
            return {parts[0]["key"]: response}
        return {}
    if isinstance(response, dict):
        return dict(response)
    if isinstance(response, (list, tuple)) and len(response) == len(parts):
        return {part["key"]: value for part, value in zip(parts, response)}
    return {}


def _brace_group(text, start):
    """Return the content and end index of the brace group that starts at start."""
    while start < len(text) and text[start].isspace():
        start += 1
    if start >= len(text) or text[start] != "{":
        return None
    depth = 0
    for index in range(start, len(text)):
        if text[index] == "{":
            depth += 1
        elif text[index] == "}":
            depth -= 1
            if depth == 0:
                return text[start + 1:index], index + 1
    return None


def _expand_fractions(text):
    """Rewrite \\frac{a}{b} as ((a)/(b)), including nested braces such as x^{2}."""
    for _ in range(20):
        match = re.search(r"\\[dt]?frac", text)
        if not match:
            return text
        numerator = _brace_group(text, match.end())
        if numerator is None:
            text = text[:match.start()] + text[match.end():]
            continue
        denominator = _brace_group(text, numerator[1])
        if denominator is None:
            text = text[:match.start()] + text[match.end():]
            continue
        text = (text[:match.start()] + "((" + _expand_fractions(numerator[0]) + ")/("
                + _expand_fractions(denominator[0]) + "))" + text[denominator[1]:])
    return text


def _basic_text(value):
    text = str(value).strip()
    text = _expand_fractions(text)
    text = text.replace("\\left", "").replace("\\right", "")
    text = text.replace("\\(", "").replace("\\)", "").replace("$", "")
    text = text.replace("\\dfrac", "\\frac").replace("\\tfrac", "\\frac")
    text = text.replace("\\cdot", "*").replace("\\times", "*").replace("×", "*").replace("\\,", "")
    text = text.replace("\\div", "/").replace("÷", "/")
    text = text.replace("−", "-").replace("–", "-").replace("－", "-")
    text = text.replace("\\pi", "pi").replace("π", "pi")
    text = text.replace("{,}", ",")
    text = text.replace("\\circ", "")
    text = re.sub(r"\\sqrt\s*\[\s*\]\s*", r"\\sqrt", text)
    for _ in range(8):
        updated = re.sub(r"\\sqrt\s*\{\s*([^{}]+)\s*\}", r"sqrt(\1)", text)
        updated = re.sub(r"\\left\s*\|", "|", updated)
        if updated == text:
            break
        text = updated
    text = re.sub(r"√\s*\(\s*([^()]+)\s*\)", r"sqrt(\1)", text)
    text = re.sub(r"√\s*([0-9]+(?:\.[0-9]+)?|[a-z])", r"sqrt(\1)", text)
    text = re.sub(r"\^\s*\{\s*([^{}]+)\s*\}", r"**(\1)", text)
    text = text.replace("^", "**")
    for _ in range(4):
        updated = re.sub(r"\\\|([^|\\]+)\\\|", r"Abs(\1)", text)
        updated = re.sub(r"(?<![A-Za-z])\|([^|]+)\|", r"Abs(\1)", updated)
        if updated == text:
            break
        text = updated
    text = text.replace("\\vert", "")
    text = re.sub(r"\\[a-zA-Z]+", "", text)
    text = text.replace("{", "(").replace("}", ")")
    return text.strip()


_FUNCTION_PREFIX = re.compile(
    r"^\s*(?:"
    r"\(?\s*[fgh]\s*(?:\\?circ|∘)\s*[fgh]\s*\)?\s*'*\s*(?:\(\s*[xt]\s*\))?"
    r"|[fghsy]\s*(?:'+|′+|″|‴|(?:\^|\*\*)\s*\(*\s*\d+\s*\)*)?\s*(?:\(\s*(?:[xta]|-?\d+(?:\.\d+)?)\s*\))?"
    r"|[abck](?:_\s*\(?\s*\d\s*\)?)?"
    r"|L|直線\s*L"
    r")\s*=\s*"
)


def normalize_expression(value, *, strip_prefix=True):
    text = _basic_text(value)
    if strip_prefix:
        text = _FUNCTION_PREFIX.sub("", text)
    text = re.sub(r"\s*(公尺／秒\^?\(?2\)?|公尺/秒\^?\(?2\)?|公尺／秒|公尺|秒|萬元|元)\s*$", "", text)
    return text.strip()


def parse_expression(value, *, strip_prefix=True):
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        raise ParseError("unsupported answer")
    text = normalize_expression(value, strip_prefix=strip_prefix)
    if not text or len(text) > 400 or not ALLOWED.match(text):
        raise ParseError("invalid characters")
    if re.search(r"__|import|lambda|exec|eval", text):
        raise ParseError("invalid name")
    text = re.sub(r"(?<![A-Za-z_])nx(?![A-Za-z_])", "n*x", text)
    text = re.sub(r"(?<![A-Za-z_])xn(?![A-Za-z_])", "x*n", text)
    names = set(re.findall(r"[A-Za-z_]+", text))
    if not names <= set(LOCALS) | {"n"}:
        raise ParseError("unknown symbol")
    if "=" in text:
        raise ParseError("equation is not an expression")
    try:
        expr = parse_expr(text, local_dict=LOCALS, transformations=TRANSFORMS, evaluate=True)
    except Exception as exc:
        raise ParseError("cannot parse") from exc
    if not isinstance(expr, sp.Expr) or expr.has(sp.zoo, sp.nan, sp.oo):
        raise ParseError("undefined")
    return expr


def equivalent(value, expected):
    try:
        given = parse_expression(value)
        target = parse_expression(expected)
    except (ParseError, ValueError, TypeError, ZeroDivisionError):
        return False
    try:
        if given.free_symbols != target.free_symbols and not (given.free_symbols <= target.free_symbols or target.free_symbols <= given.free_symbols):
            return False
        if given == target:
            return True
        if sp.simplify(given - target) == 0:
            return True
        return sp.simplify(sp.expand(given - target)) == 0
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Decimal answers with a stated precision
# ---------------------------------------------------------------------------

_DECIMAL = re.compile(r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)$")


def _decimal_text(value):
    text = str(value).strip()
    text = text.replace("\\(", "").replace("\\)", "").replace("$", "").strip()
    text = text.replace("−", "-").replace("－", "-")
    text = re.sub(r"\s*(公尺／秒|公尺|秒|萬元|元)\s*$", "", text)
    text = re.sub(r"^(?:約|≈|大約)\s*", "", text)
    text = re.sub(r"^[A-Za-z]\s*(?:\(\s*[0-9.]+\s*\))?\s*(?:=|≈)\s*", "", text)
    return text.strip()


def check_decimal(value, expected, places):
    """Accept the decimal written to the stated number of places.

    The accepted distance is half of the last displayed place, so values that
    round to a different displayed decimal are rejected.  Negative values and
    blanks never match a non-negative expected value.
    """
    if not isinstance(value, (str, int, float)) or isinstance(value, bool):
        return False
    text = _decimal_text(value)
    if not _DECIMAL.match(text):
        return False
    try:
        given = Decimal(text)
        target = Decimal(str(expected))
    except InvalidOperation:
        return False
    if given < 0 <= target:
        return False
    tolerance = Decimal(1).scaleb(-int(places)) / 2
    return abs(given - target) < tolerance


# ---------------------------------------------------------------------------
# Lines, points and unordered lists
# ---------------------------------------------------------------------------

def _split_top(text, separators):
    pieces, depth, current = [], 0, ""
    index = 0
    while index < len(text):
        char = text[index]
        if char in "([{":
            depth += 1
        elif char in ")]}":
            depth -= 1
        matched = None
        if depth == 0:
            for separator in separators:
                if text.startswith(separator, index):
                    matched = separator
                    break
        if matched:
            pieces.append(current)
            current = ""
            index += len(matched)
            continue
        current += char
        index += 1
    pieces.append(current)
    return [piece.strip() for piece in pieces if piece.strip()]


def _line_coefficients(text):
    text = _basic_text(text)
    text = re.sub(r"^\s*(?:直線\s*)?L\s*[:：]\s*", "", text)
    text = re.sub(r"^\s*(?:切線(?:方程式)?|方程式)\s*[:：為是]\s*", "", text)
    text = text.rstrip("。.;；,，")
    if text.count("=") != 1:
        raise ParseError("line needs one equality")
    left, right = text.split("=")
    if not left.strip() or not right.strip():
        raise ParseError("empty side")
    for side in (left, right):
        if not ALLOWED.match(side) or re.search(r"__|import|lambda|exec|eval", side):
            raise ParseError("invalid characters")
        names = set(re.findall(r"[A-Za-z_]+", side))
        if not names <= set(LOCALS):
            raise ParseError("unknown symbol")
    try:
        expr = parse_expr("(" + left + ")-(" + right + ")", local_dict=LOCALS, transformations=TRANSFORMS)
        poly = sp.Poly(sp.expand(expr), X, Y)
    except Exception as exc:
        raise ParseError("cannot parse line") from exc
    if poly.total_degree() > 1:
        raise ParseError("not a line")
    a = poly.coeff_monomial(X)
    b = poly.coeff_monomial(Y)
    c = poly.coeff_monomial(1)
    if a == 0 and b == 0:
        raise ParseError("degenerate line")
    if (a.free_symbols | b.free_symbols | c.free_symbols):
        raise ParseError("line has parameters")
    return sp.nsimplify(a), sp.nsimplify(b), sp.nsimplify(c)


def same_line(value, expected):
    try:
        given = _line_coefficients(value)
        target = _line_coefficients(expected)
    except (ParseError, ValueError, TypeError):
        return False
    matrix = sp.Matrix([list(given), list(target)])
    return matrix.rank() == 1


def _list_items(value, kind):
    if isinstance(value, (list, tuple)):
        return [str(item) for item in value]
    text = str(value).strip()
    text = text.replace("\\left", "").replace("\\right", "")
    text = text.replace("\\(", "").replace("\\)", "").replace("$", "")
    text = text.replace("（", "(").replace("）", ")").replace("，", ",")
    text = text.rstrip("。.")
    if kind == "points":
        found = re.findall(r"\(\s*[^(),]+\s*,\s*[^(),]+\s*\)", text)
        remainder = re.sub(r"\(\s*[^(),]+\s*,\s*[^(),]+\s*\)", "", text)
        remainder = re.sub(r"^(?:切點|交點|點)?\s*[A-Z]?\s*[:：為是]?", "", remainder.strip())
        remainder = re.sub(r"(或|和|與|及|、|,|;|；|\band\b|\bor\b|點|[A-Z]\s*[:：]?)", "", remainder).strip()
        if remainder or not found:
            return None
        return found
    pieces = _split_top(text, ["或", "和", "與", "及", "、", ";", "；", "\n", " and ", " or "])
    result = []
    for piece in pieces:
        if piece.count("=") > 1:
            result.extend(_split_top(piece, [","]))
        else:
            result.append(piece)
    return result


def _point(text):
    text = _basic_text(text).strip()
    text = re.sub(r"^(?:切點|交點|點)?\s*[A-Z]?\s*[:：為是]?\s*", "", text)
    match = re.fullmatch(r"\(\s*([^,]+)\s*,\s*([^,]+)\s*\)", text)
    if not match:
        raise ParseError("not a point")
    return parse_expression(match.group(1), strip_prefix=False), parse_expression(match.group(2), strip_prefix=False)


def same_points(value, expected):
    given_items = _list_items(value, "points")
    target_items = _list_items(expected, "points")
    if not given_items or not target_items or len(given_items) != len(target_items):
        return False
    try:
        given = [_point(item) for item in given_items]
        target = [_point(item) for item in target_items]
    except (ParseError, ValueError, TypeError):
        return False
    remaining = list(target)
    for point in given:
        match = next((item for item in remaining if sp.simplify(item[0] - point[0]) == 0 and sp.simplify(item[1] - point[1]) == 0), None)
        if match is None:
            return False
        remaining.remove(match)
    return not remaining


def same_lines(value, expected):
    given_items = _list_items(value, "lines")
    target_items = _list_items(expected, "lines")
    if not given_items or not target_items or len(given_items) != len(target_items):
        return False
    remaining = list(target_items)
    for item in given_items:
        match = next((candidate for candidate in remaining if same_line(item, candidate)), None)
        if match is None:
            return False
        remaining.remove(match)
    return not remaining


# ---------------------------------------------------------------------------
# Word answers
# ---------------------------------------------------------------------------

def _choice_text(value):
    text = str(value).strip()
    if text in {"O", "o", "〇", "◯", "對", "正確"}:
        return "○"
    if text in {"X", "x", "✕", "✖", "╳", "錯", "錯誤"}:
        return "×"
    circled = {"①": "1", "②": "2", "③": "3", "④": "4", "⑤": "5"}
    return circled.get(text, text).strip("()（）")


def check_choice(value, expected, choices):
    if not isinstance(value, (str, int)) or isinstance(value, bool):
        return False
    text = _choice_text(value)
    allowed = {str(item.get("value")) for item in choices if isinstance(item, dict)}
    if allowed and text not in allowed:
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


EXISTENCE = {
    "存在": "存在", "有": "存在", "是": "存在", "導數存在": "存在",
    "不存在": "不存在", "沒有": "不存在", "否": "不存在", "無": "不存在", "導數不存在": "不存在",
}
DIFFERENTIABILITY = {
    "可微分": "可微分", "可微": "可微分", "是": "可微分", "是可微分": "可微分",
    "不可微分": "不可微分", "不可微": "不可微分", "否": "不可微分", "不是": "不可微分",
}


def check_words(value, expected, table):
    if not isinstance(value, str):
        return False
    text = re.sub(r"[\s。．.]", "", value)
    return table.get(text) == expected


def grade_details(question, response):
    if question.get("graded") is False:
        return None, []
    contract = question.get("answer_contract") or {}
    parts = [part for part in contract.get("parts", []) if part.get("scored", True)]
    if not isinstance(response, (str, dict, list, tuple, int, float)) or len(str(response)) > 8192:
        return False, []
    submitted = submitted_parts(parts, response)
    details = []
    for part in parts:
        value = submitted.get(part["key"])
        checker = part.get("checker")
        if blank(value):
            reason = "missing_part"
        else:
            if checker in {"number", "expression", "quantity"}:
                okay = equivalent(value, part["answer"])
            elif checker == "decimal":
                okay = check_decimal(value, part["answer"], part.get("places", 6))
            elif checker == "line":
                okay = same_line(value, part["answer"])
            elif checker == "lines":
                okay = same_lines(value, part["answer"])
            elif checker == "points":
                okay = same_points(value, part["answer"])
            elif checker == "existence":
                okay = check_words(value, part["answer"], EXISTENCE)
            elif checker == "differentiability":
                okay = check_words(value, part["answer"], DIFFERENTIABILITY)
            elif checker in {"choice", "true_false", "single_choice"}:
                okay = check_choice(value, part["answer"], part.get("choices") or [])
            elif checker == "multi_choice":
                okay = check_multi_choice(value, part["answer"], part.get("choices") or [])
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
    extra = set(submitted) - known - {part["key"] for part in contract.get("parts", []) if not part.get("scored", True)}
    correct = bool(details) and not extra and all(item["correct"] for item in details)
    return correct, details
