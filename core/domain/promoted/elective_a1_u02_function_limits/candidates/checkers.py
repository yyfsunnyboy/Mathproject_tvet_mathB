"""Grading for elective mathematics A upper unit 2 answers.

Domains, ranges and intervals are compared as sets, so equivalent notations
such as \\(\\mathbb{R}\\), \\((-\\infty,\\infty)\\) and「所有實數」agree.
Expressions are compared with SymPy.  Drawing and proof items are not graded.
"""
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

SOURCE_CHECKER = "elective_a1_u02_source_contract"
X = sp.Symbol("x", real=True)
TRANSFORMS = standard_transformations + (implicit_multiplication_application, convert_xor)
LOCALS = {
    "x": X,
    "sqrt": sp.sqrt,
    "sin": sp.sin,
    "cos": sp.cos,
    "Abs": sp.Abs,
    "pi": sp.pi,
    "floor": sp.floor,
    "oo": sp.oo,
}
ALLOWED = re.compile(r"^[0-9A-Za-z_+\-*/^().,{}\[\]\\\s√π×÷·−|<>≤≥≠=∪∩∈]+$")
CHOICE_CHECKERS = {"choice", "true_false", "single_choice", "multi_choice", "yes_no", "existence", "equality"}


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


def _basic_text(value):
    text = str(value).strip()
    text = text.replace("\\left", "").replace("\\right", "")
    text = text.replace("\\(", "").replace("\\)", "").replace("$", "")
    text = text.replace("\\dfrac", "\\frac").replace("\\tfrac", "\\frac")
    text = text.replace("\\cdot", "*").replace("\\times", "*").replace("×", "*").replace("\\,", "")
    text = text.replace("\\div", "/").replace("÷", "/")
    text = text.replace("−", "-").replace("–", "-").replace("－", "-")
    text = text.replace("\\pi", "pi").replace("π", "pi")
    text = text.replace("{,}", ",")
    text = re.sub(r"\\sqrt\s*\[\s*\]\s*", r"\\sqrt", text)
    for _ in range(8):
        updated = re.sub(r"\\sqrt\s*\{\s*([^{}]+)\s*\}", r"sqrt(\1)", text)
        updated = re.sub(r"\\frac\s*\{\s*([^{}]+)\s*\}\s*\{\s*([^{}]+)\s*\}", r"((\1)/(\2))", updated)
        updated = re.sub(r"\\(sin|cos)\s*", r"\1", updated)
        updated = re.sub(r"\\left\s*\|", "|", updated)
        if updated == text:
            break
        text = updated
    text = re.sub(r"√\s*\(\s*([^()]+)\s*\)", r"sqrt(\1)", text)
    text = re.sub(r"√\s*([0-9]+(?:\.[0-9]+)?|[a-z])", r"sqrt(\1)", text)
    text = re.sub(r"\^\s*\{\s*([^{}]+)\s*\}", r"**(\1)", text)
    text = text.replace("^", "**")
    # Absolute value bars become Abs(...).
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


def normalize_expression(value):
    text = _basic_text(value)
    text = re.sub(
        r"^\s*(?:[fghy](?:\s*\^?\s*\(?\s*-?1\s*\)?)?\s*(?:\(\s*x\s*\))?|\(?\s*[fg]\s*\\?circ\s*[fg]\s*\)?\s*\(\s*x\s*\)|反函數)\s*=\s*",
        "",
        text,
    )
    text = re.sub(r"\s*(分鐘|公尺|元|格|拳|次)\s*$", "", text)
    return text.strip()


def parse_expression(value):
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        raise ParseError("unsupported answer")
    text = normalize_expression(value)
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
    if not isinstance(expr, sp.Expr) or expr.has(sp.zoo, sp.nan):
        raise ParseError("undefined")
    return expr


def equivalent(value, expected):
    try:
        given = parse_expression(value)
        target = parse_expression(expected)
    except (ParseError, ValueError, TypeError, ZeroDivisionError):
        return False
    try:
        if given == target:
            return True
        difference = sp.simplify(given - target)
        if difference == 0:
            return True
        return sp.simplify(sp.expand(given - target)) == 0
    except Exception:
        return False


def equivalent_on_domain(value, expected, domain):
    """Compare expressions at points inside the stated domain, including radical products."""
    try:
        given = parse_expression(value)
        target = parse_expression(expected)
        region = parse_set(domain)
    except (ParseError, ValueError, TypeError, ZeroDivisionError):
        return False
    x = sp.Symbol("x", real=True)
    if {symbol.name for symbol in given.free_symbols | target.free_symbols} - {"x"}:
        return False
    x = next(iter(given.free_symbols | target.free_symbols), x)
    samples = [sp.Rational(k, 37) for k in range(-740, 741)]
    checked = 0
    for point in samples:
        try:
            if region.contains(point) != True:  # noqa: E712 - SymPy returns BooleanTrue
                continue
            left = complex(sp.N(given.subs(x, point), 30))
            right = complex(sp.N(target.subs(x, point), 30))
        except (TypeError, ValueError, ZeroDivisionError):
            return False
        if abs(left.imag) > 1e-12 or abs(right.imag) > 1e-12:
            return False
        if abs(left - right) > 1e-9 * max(1.0, abs(right)):
            return False
        checked += 1
    return checked >= 5


# ---------------------------------------------------------------------------
# Sets: domains, ranges and intervals
# ---------------------------------------------------------------------------

def _number(text):
    text = text.strip()
    if text in {"oo", "infty", "inf", "+oo", "+infty"}:
        return sp.oo
    if text in {"-oo", "-infty", "-inf"}:
        return -sp.oo
    try:
        value = parse_expression(text)
    except ParseError as exc:
        raise ParseError("set endpoint") from exc
    if value.free_symbols:
        raise ParseError("set endpoint has a variable")
    return sp.nsimplify(value)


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


def _condition_set(text):
    text = text.strip()
    text = re.sub(r"^x\s*(?:∈|\\in|in)\s*(?:R|\\mathbb\{R\}|mathbb\(R\)|實數)\s*(?:且|,|，|\|)?\s*", "", text)
    if not text:
        return sp.S.Reals
    if text in {"所有實數", "全體實數", "實數", "R"}:
        return sp.S.Reals
    clauses = _split_top(text.replace("，", ",").replace("且", ","), [",", "and"])
    result = sp.S.Reals
    for clause in clauses:
        clause = clause.strip()
        chain = re.fullmatch(r"(.+?)\s*(<=|<|>=|>|≤|≥)\s*x\s*(<=|<|>=|>|≤|≥)\s*(.+)", clause)
        if chain:
            left, lop, rop, right = chain.groups()
            result &= sp.Interval(_number(left), _number(right), left_open=lop in {"<", ">"}, right_open=rop in {"<", ">"})
            continue
        inequality = re.fullmatch(r"x\s*(<=|>=|<|>|≤|≥|!=|≠|\\ne|=)\s*(.+)", clause)
        if inequality:
            op, value = inequality.groups()
            if "," in value or "或" in value:
                pieces = [_number(piece) for piece in re.split(r",|或", value) if piece.strip()]
                finite = sp.FiniteSet(*pieces)
                result &= (sp.S.Reals - finite) if op in {"!=", "≠", "\\ne"} else finite
                continue
            number = _number(value)
            if op in {"<=", "≤"}:
                result &= sp.Interval(-sp.oo, number)
            elif op == "<":
                result &= sp.Interval.open(-sp.oo, number)
            elif op in {">=", "≥"}:
                result &= sp.Interval(number, sp.oo)
            elif op == ">":
                result &= sp.Interval.open(number, sp.oo)
            elif op in {"!=", "≠", "\\ne"}:
                result &= sp.S.Reals - sp.FiniteSet(number)
            else:
                result &= sp.FiniteSet(number)
            continue
        reverse = re.fullmatch(r"(.+?)\s*(<=|>=|<|>|≤|≥)\s*x", clause)
        if reverse:
            value, op = reverse.groups()
            number = _number(value)
            if op in {"<=", "≤"}:
                result &= sp.Interval(number, sp.oo)
            elif op == "<":
                result &= sp.Interval.open(number, sp.oo)
            elif op in {">=", "≥"}:
                result &= sp.Interval(-sp.oo, number)
            else:
                result &= sp.Interval.open(-sp.oo, number)
            continue
        raise ParseError(f"unknown condition {clause}")
    return result


def parse_set(value):
    if not isinstance(value, (str, int, float)) or isinstance(value, bool):
        raise ParseError("unsupported set")
    raw = str(value).strip()
    if not raw or len(raw) > 300:
        raise ParseError("empty set text")
    text = raw.replace("\\left", "").replace("\\right", "")
    text = text.replace("\\(", "").replace("\\)", "").replace("$", "")
    text = text.replace("\\mathbb{R}", "R").replace("\\mathbb R", "R").replace("ℝ", "R")
    text = text.replace("\\mathbb{Z}", "Z").replace("\\mathbb Z", "Z").replace("ℤ", "Z")
    text = text.replace("\\infty", "oo").replace("∞", "oo")
    text = text.replace("\\cup", "∪").replace("\\cap", "∩")
    text = text.replace("\\in", "∈").replace("\\le", "≤").replace("\\ge", "≥").replace("\\neq", "≠").replace("\\ne", "≠")
    text = text.replace("\\setminus", "\\").replace("\\backslash", "\\")
    text = text.replace("\\{", "{").replace("\\}", "}")
    text = text.replace("\\mid", "|")
    text = text.replace("−", "-")
    text = re.sub(r"\s+", " ", text).strip()
    text = re.sub(r"^(定義域|值域|domain|range)\s*[:：=為是]\s*", "", text)
    compact = text.replace(" ", "")
    if compact in {"R", "(-oo,oo)", "(-oo,+oo)", "所有實數", "全體實數", "實數", "實數集", "全部實數", "任意實數"}:
        return sp.S.Reals
    if compact in {"Z", "所有整數", "全體整數", "整數", "整數集", "全部整數"}:
        return sp.S.Integers
    if compact in {"空集合", "∅", "\\emptyset", "{}"}:
        return sp.S.EmptySet
    if "∪" in text:
        result = sp.S.EmptySet
        for piece in _split_top(text, ["∪"]):
            result |= parse_set(piece)
        return result
    difference = re.fullmatch(r"(R|所有實數)\s*(?:\\|－|-|去掉|除去|扣除)\s*(.+)", text)
    if difference:
        removed = parse_set(difference.group(2))
        return sp.S.Reals - removed
    excluded = re.fullmatch(r"(?:除了?|不含)\s*(.+?)\s*(?:以外|之外)?(?:的)?(?:所有|全體)?實數", text)
    if excluded:
        return sp.S.Reals - parse_set(excluded.group(1) if excluded.group(1).startswith("{") else "{" + excluded.group(1) + "}")
    set_builder = re.fullmatch(r"\{\s*(?:x|y)?\s*(?:∈\s*R\s*)?(?:\||:|：)\s*(.+?)\s*\}", text)
    if set_builder:
        return _condition_set(set_builder.group(1))
    braces_condition = re.fullmatch(r"\{\s*(x\s*(?:∈|in).+?)\s*\}", text)
    if braces_condition:
        return _condition_set(braces_condition.group(1))
    interval = re.fullmatch(r"([\[(])\s*([^,]+)\s*,\s*([^,]+)\s*([\])])", text)
    if interval:
        left_bracket, left, right, right_bracket = interval.groups()
        return sp.Interval(_number(left), _number(right), left_open=left_bracket == "(", right_open=right_bracket == ")")
    if text.startswith("{") and text.endswith("}"):
        inner = text[1:-1]
        pieces = _split_top(inner, [",", "、"])
        return sp.FiniteSet(*[_number(piece) for piece in pieces])
    if re.search(r"[<>≤≥≠=]|!=", text) and "x" in text:
        return _condition_set(text)
    # A list of values such as 1, -1.
    pieces = _split_top(text, [",", "、", "或"])
    try:
        return sp.FiniteSet(*[_number(piece) for piece in pieces])
    except ParseError as exc:
        raise ParseError("unrecognized set") from exc


def check_set(value, expected):
    try:
        given = parse_set(value)
        target = parse_set(expected)
    except (ParseError, ValueError, TypeError, ZeroDivisionError):
        return False
    try:
        return given == target or sp.simplify(given.symmetric_difference(target)) == sp.S.EmptySet
    except Exception:
        return False


def _choice_text(value):
    text = str(value).strip()
    if text in {"O", "o", "〇", "◯", "對", "正確"}:
        return "○"
    if text in {"X", "x", "✕", "✖", "╳", "錯", "錯誤"}:
        return "×"
    circled = {"①": "1", "②": "2", "③": "3", "④": "4", "⑤": "5"}
    return circled.get(text, text).strip("()（）")


YES_NO = {
    "有": "有", "是": "有", "有反函數": "有", "yes": "有",
    "沒有": "沒有", "無": "沒有", "否": "沒有", "沒有反函數": "沒有", "不存在": "沒有", "no": "沒有",
}
EXISTENCE = {
    "存在": "存在", "有": "存在", "是": "存在",
    "不存在": "不存在", "沒有": "不存在", "否": "不存在", "無": "不存在", "極限不存在": "不存在",
}
EQUALITY = {
    "相等": "相等", "相同": "相等", "是": "相等", "等於": "相等",
    "不相等": "不相等", "不相同": "不相等", "否": "不相等", "不等": "不相等", "不等於": "不相等",
}


def check_words(value, expected, table):
    if not isinstance(value, str):
        return False
    text = re.sub(r"[\s。．.]", "", value)
    return table.get(text) == expected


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


def check_limit_or_none(value, expected):
    if expected == "不存在":
        if isinstance(value, str) and re.sub(r"\s", "", value) in {"不存在", "極限不存在", "不存在極限", "無", "沒有"}:
            return True
        return False
    if blank(value):
        return False
    return equivalent(value, expected)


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
                if not okay and part["key"].endswith("_expr"):
                    domain_key = part["key"][:-5] + "_domain"
                    domain_part = next((item for item in parts if item["key"] == domain_key), None)
                    if domain_part is not None:
                        okay = equivalent_on_domain(value, part["answer"], domain_part["answer"])
            elif checker in {"set", "domain", "interval"}:
                okay = check_set(value, part["answer"])
            elif checker == "limit_or_none":
                okay = check_limit_or_none(value, part["answer"])
            elif checker == "yes_no":
                okay = check_words(value, part["answer"], YES_NO)
            elif checker == "existence":
                okay = check_words(value, part["answer"], EXISTENCE)
            elif checker == "equality":
                okay = check_words(value, part["answer"], EQUALITY)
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
