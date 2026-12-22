"""Grading for elective mathematics A upper unit 6 answers.

Intervals of increase, decrease and concavity are compared as sets.
Monotonic intervals accept either open or closed endpoints, because a
continuous polynomial is strictly monotone on an interval regardless of
whether its endpoints are included. Lists of extreme values and lists of
points are compared without regard to order. Relations are compared up to
a nonzero constant multiple. Expressions are compared with SymPy.
The freehand graph itself is not graded.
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

SOURCE_CHECKER = "elective_a2_u07_source_contract"
X = sp.Symbol("x", real=True)
TRANSFORMS = standard_transformations + (implicit_multiplication_application, convert_xor)
LOCALS = {
    "x": X,
    "C": sp.Symbol("C", real=True),
    "n": sp.Symbol("n", real=True),
    "t": sp.Symbol("t", real=True),
    "r": sp.Symbol("r", real=True),
    "h": sp.Symbol("h", real=True),
    "y": sp.Symbol("y", real=True),
    "k": sp.Symbol("k", real=True, positive=True),
    "a": sp.Symbol("a", real=True),
    "b": sp.Symbol("b", real=True),
    "c": sp.Symbol("c", real=True),
    "d": sp.Symbol("d", real=True),
    "sqrt": sp.sqrt,
    "i": sp.I,
    "I": sp.I,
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


def _group(text, start):
    """Return the contents of the brace group beginning at start, and the index after it."""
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


def _replace_fractions(text):
    """Convert \\frac{a}{b}, including numerators that contain nested braces."""
    while True:
        match = re.search(r"\\frac\s*", text)
        if not match:
            return text
        cursor = match.end()
        numerator = _group(text, cursor)
        if numerator is None:
            return text
        denominator_start = numerator[1]
        while denominator_start < len(text) and text[denominator_start].isspace():
            denominator_start += 1
        denominator = _group(text, denominator_start)
        if denominator is None:
            return text
        replacement = "((" + numerator[0] + ")/(" + denominator[0] + "))"
        text = text[:match.start()] + replacement + text[denominator[1]:]


def _basic_text(value):
    text = str(value).strip()
    text = re.sub(r"\\sqrt\s*\[\s*(\d+)\s*\]\s*\{([^{}]+)\}", lambda m: "(("+m[2]+")^(1/"+m[1]+"))", text)
    text = _replace_fractions(text)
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
        r"^\s*(?:[fghyA](?:\s*\^?\s*\(?\s*-?1\s*\)?)?\s*(?:\(\s*x\s*\))?|\(?\s*[fg]\s*\\?circ\s*[fg]\s*\)?\s*\(\s*x\s*\)|反函數)\s*=\s*",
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
    # Adjacent variables such as kx are implicit products in student input.
    text = re.sub(
        r"(?<![A-Za-z_])([xykabcd]+)(?![A-Za-z_])",
        lambda match: "*".join(match.group(1)) if len(match.group(1)) > 1 else match.group(1),
        text,
    )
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
    text = re.sub(r"(?<=[\]\)])\s*(?:與|及|和|或|、|，|,)\s*(?=[\[\(])", "∪", text)
    text = re.sub(r"\s+(?:與|及|和|或)\s+", "∪", text) if re.search(r"[\[\(].*[\]\)]", text) else text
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


NONE_WORDS = {"沒有", "無", "不存在", "沒有極大值", "沒有極小值", "無極大值", "無極小值", "沒有反曲點", "無反曲點", "none"}


def _is_none(value):
    return isinstance(value, str) and re.sub(r"[\s。．.]", "", value) in NONE_WORDS


def _interval_shape(value):
    region = parse_set(value)
    return sp.simplify(region.closure), sp.simplify(region.interior)


def check_monotone_interval(value, expected):
    if _is_none(expected):
        return _is_none(value)
    if _is_none(value):
        return False
    try:
        given_closure, given_interior = _interval_shape(value)
        target_closure, target_interior = _interval_shape(expected)
    except (ParseError, ValueError, TypeError, ZeroDivisionError, AttributeError):
        return False
    return given_closure == target_closure and given_interior == target_interior


def _list_pieces(text, point_mode=False):
    text = str(text).strip()
    text = text.replace("\\left", "").replace("\\right", "")
    text = text.replace("\\(", "").replace("\\)", "").replace("$", "")
    text = text.replace("\\{", "{").replace("\\}", "}")
    text = text.replace("\\cup", "∪")
    text = text.replace("−", "-")
    text = re.sub(r"^(?:極大值|極小值|最大值|最小值|反曲點|答案)\s*(?:為|是|有|:|：|=)?\s*", "", text)
    if text.startswith("{") and text.endswith("}"):
        text = text[1:-1]
    if point_mode:
        found = re.findall(r"\(\s*([^()]*)\s*\)", text)
        if found:
            remainder = re.sub(r"\(\s*[^()]*\s*\)", "", text)
            remainder = re.sub(r"[\s,，、;；或與及和點]", "", remainder)
            if remainder:
                raise ParseError("unexpected point text")
            return found
        return _split_top(text, [";", "；", "或", "、"])
    return [piece for piece in re.split(r"[,，、;；]|或|與|及|和|∪", text) if piece.strip()]


def check_number_list(value, expected):
    if _is_none(expected):
        return _is_none(value)
    if isinstance(value, (list, tuple)):
        value = ",".join(str(item) for item in value)
    if not isinstance(value, (str, int, float)) or isinstance(value, bool) or _is_none(value):
        return False
    try:
        given = [_number(piece) for piece in _list_pieces(value)]
        target = [_number(piece) for piece in _list_pieces(expected)]
    except (ParseError, ValueError, TypeError, ZeroDivisionError):
        return False
    if not given:
        return False
    return sp.FiniteSet(*given) == sp.FiniteSet(*target)


def _parse_point(text):
    pieces = _split_top(text, [","])
    if len(pieces) != 2:
        raise ParseError("point needs two coordinates")
    return (_number(pieces[0]), _number(pieces[1]))


def check_point_list(value, expected):
    if _is_none(expected):
        return _is_none(value)
    if isinstance(value, (list, tuple)) and all(isinstance(item, (list, tuple)) for item in value):
        value = "；".join("(" + ",".join(str(coord) for coord in item) + ")" for item in value)
    elif isinstance(value, (list, tuple)):
        value = ",".join(str(item) for item in value)
        if "(" not in value:
            value = "(" + value + ")"
    if not isinstance(value, str) or _is_none(value):
        return False
    try:
        given = {_parse_point(piece) for piece in _list_pieces(value, point_mode=True)}
        target = {_parse_point(piece) for piece in _list_pieces(expected, point_mode=True)}
    except (ParseError, ValueError, TypeError, ZeroDivisionError):
        return False
    return bool(given) and given == target


def _relation_expression(value):
    text = _basic_text(str(value).replace("X","x").replace("Y","y"))
    text = re.sub(r"^(?:關係式|方程式)\s*[:：]?\s*", "", text)
    if text.count("=") > 1:
        raise ParseError("multiple equalities")
    if "=" in text:
        left, right = text.split("=")
        return parse_expression("(" + left + ")-(" + right + ")")
    return parse_expression(text)


def check_relation(value, expected):
    # A parabola/directrix is an equation, not an isolated expression.
    # Require a polynomial equation up to a nonzero real constant multiple.
    # Reject hidden variable denominators and variable fractional powers
    # even if simplification would cancel them.
    if not isinstance(value, str) or value.count("=")!=1:
        return False
    try:
        for side in value.split("="):
            safe=parse_expression(side)
            raw=parse_expr(normalize_expression(side),local_dict=LOCALS,transformations=TRANSFORMS,evaluate=False)
            for pow_term in raw.atoms(sp.Pow):
                if pow_term.base.free_symbols and (pow_term.exp.is_integer is not True or pow_term.exp.is_nonnegative is not True):
                    return False
            if not safe.is_polynomial(*[X,LOCALS["y"]]) or safe.free_symbols-{X,LOCALS["y"]}:return False
        given=sp.expand(_relation_expression(value)); target=sp.expand(_relation_expression(expected))
        ratio=sp.simplify(given/target)
        return bool(given!=0 and target!=0 and ratio.is_number and ratio.is_real is True and ratio!=0 and not ratio.has(sp.oo,sp.zoo,sp.nan))
    except Exception:
        return False


def check_function(value, expected):
    if not isinstance(value, (str, int, float)) or isinstance(value, bool):
        return False
    text = str(value)
    text = re.sub(r"^\s*\\?\(?\s*[fVSfy]\s*\\?\(?\s*(?:\\left\s*)?\(?\s*x\s*\)?\s*(?:\\right\s*)?\)?\s*=", "", text)
    text = re.sub(r"^\s*[fVS]\s*\(\s*x\s*\)\s*=", "", text)
    text = re.sub(r"^\s*=\s*", "", text)
    return equivalent(text, expected)



def _complex_parse(value):
    text=str(value).strip().replace(r'\mathrm{i}','i').replace(r'\text{i}','i').replace('ⅈ','i')
    text=re.sub(r'^\s*(?:x|z)\s*=\s*','',text)
    v=parse_expression(text)
    if v.free_symbols or v.has(sp.oo,sp.zoo,sp.nan) or v.is_finite is not True:
        raise ParseError("finite numeric root required")
    return sp.simplify(sp.expand_complex(v))

def _complex_items(value):
    if isinstance(value,(list,tuple)):
        value=','.join(map(str,value))
    text=str(value).strip().replace(r'\left','').replace(r'\right','').replace(r'\pm','±').replace(r'\mp','∓').replace('+-','±').replace('-+','∓').replace(r'\,','')
    text=text.replace(r'\{','{').replace(r'\}','}').replace(r'\text{或}','或')
    if text.startswith('{') and text.endswith('}'):
        text=text[1:-1]
    pieces=_split_top(text,[',','，','、',';','；','或','與','及'])
    result=[]
    for x in pieces:
        if '±' in x or '∓' in x:
            if x.count('±')+x.count('∓')>2:
                raise ParseError("ambiguous plus-minus")
            result.extend([_complex_parse(x.replace('±','+').replace('∓','-')),_complex_parse(x.replace('±','-').replace('∓','+'))])
        else:
            result.append(_complex_parse(x))
    return result

def check_complex_roots(value,expected):
    try:
        a,b=_complex_items(value),_complex_items(expected)
        # Root-set equivalence, not positional equality; duplicated representations
        # do not add roots and an extra distinct value is never accepted.
        return bool(a) and all(any(sp.simplify(x-y)==0 for y in b) for x in a) and all(any(sp.simplify(x-y)==0 for x in a) for y in b)
    except (ParseError,ValueError,TypeError,ZeroDivisionError):
        return False

def check_parameter_range(value,expected):
    def norm(x):
        s=str(x).replace(r'\leq','≤').replace(r'\geq','≥').replace(r'\le','≤').replace(r'\ge','≥')
        s=re.sub(r'(?<![A-Za-z])k(?![A-Za-z])','x',s)
        if '或' in s and re.search(r'[<>≤≥]',s):s=s.replace('或','∪')
        return s
    return check_set(norm(value),norm(expected))


def _angle(value):
    text=str(value).strip().replace(r'\left','').replace(r'\right','').replace(r'\,','').replace('度','°')
    text=text.replace(r'^{\circ}','°').replace(r'^\circ','°').replace(r'\circ','°')
    deg='°' in text or 'deg' in text.lower()
    rad='π' in text or r'\pi' in text or 'pi' in text or 'rad' in text.lower()
    if deg and rad:raise ParseError("conflicting angle unit")
    text=text.replace('°','').replace('deg','').replace('rad','').replace(r'\text{','').replace('}','}')
    text=re.sub(r'\s*(?:弧度|radian)\s*$','',text)
    v=parse_expression(text)
    if v.free_symbols or v.is_real is not True or v.is_finite is not True:raise ParseError("finite real angle")
    # Bare numeric input is degrees, explicit pi/rad is radians.
    d=sp.simplify(v*180/sp.pi if rad else v)
    if d.is_real is not True or not bool(0<=d<360):raise ParseError("principal angle required")
    return d
def check_polar_angle(value,expected):
    try:return sp.simplify(_angle(value)-_angle(expected))==0
    except (ParseError,ValueError,TypeError,ZeroDivisionError):return False
def check_polar_angle_list(value,expected):
    def vals(x):
        if isinstance(x,(list,tuple)):x=','.join(map(str,x))
        t=str(x).strip().replace(r'\{','{').replace(r'\}','}').replace(r'\left','').replace(r'\right','').replace(r'\,','')
        if t.startswith('{') and t.endswith('}'):t=t[1:-1]
        return [_angle(j) for j in _split_top(t,[',','，','、',';','；','或','與'])]
    try:
        a,b=vals(value),vals(expected)
        return bool(a) and all(any(sp.simplify(x-y)==0 for y in b) for x in a) and all(any(sp.simplify(x-y)==0 for x in a) for y in b)
    except (ParseError,ValueError,TypeError,ZeroDivisionError):return False


def check_point_list(value, expected):
    """Parse outer coordinate tuples without confusing nested sqrt or fraction groups."""
    def points(v):
        if isinstance(v,(list,tuple)):
            if len(v)==2 and not any(isinstance(x,(list,tuple)) for x in v):v='('+','.join(map(str,v))+')'
            else:v=','.join('('+','.join(map(str,x))+')' for x in v)
        text=str(v).strip().replace(r'\left','').replace(r'\right','').replace('（','(').replace('）',')').replace('，',',').replace(r'\,','')
        if text.startswith('{') and text.endswith('}'):text=text[1:-1]
        # outer tuple groups: inner parentheses belong to an individual expression.
        groups=[];start=None;depth=0
        for j,ch in enumerate(text):
            if ch=='(':
                if depth==0:start=j+1
                depth+=1
            elif ch==')':
                depth-=1
                if depth<0:raise ParseError("unbalanced tuple")
                if depth==0:groups.append(text[start:j]);start=None
            elif depth==0 and ch not in ' ,;；、或及與和\t\r\n':raise ParseError("unexpected tuple text")
        if depth or not groups:raise ParseError("tuple not supplied")
        return {_parse_point(g) for g in groups}
    try:return bool(points(value)) and points(value)==points(expected)
    except (ParseError,ValueError,TypeError,ZeroDivisionError):return False

def check_param_expression(value,expected,key):
    if not isinstance(value,str):return False
    # The question states one common canonical parameter; t and theta are
    # equivalent names. Preserve variable-specific equation labels.
    def norm(v):
        v=str(v).strip().replace(r"\theta","t").replace("θ","t")
        v=re.sub(r"\btheta\b","t",v)
        if "=" in v:
            if v.count("=")!=1:raise ParseError("multiple equalities")
            l,r=v.split("=")
            axis=key[-1]
            if l.strip()!=axis:raise ParseError("wrong parameter coordinate")
            v=r
        return v
    try:
        return equivalent(norm(value),norm(str(expected)))
    except Exception:return False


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
                okay = equivalent(str(value).replace(r"\mathrm{i}","i").replace(r"\text{i}","i"), part["answer"])
                if not okay and part["key"].endswith("_expr"):
                    domain_key = part["key"][:-5] + "_domain"
                    domain_part = next((item for item in parts if item["key"] == domain_key), None)
                    if domain_part is not None:
                        okay = equivalent_on_domain(value, part["answer"], domain_part["answer"])
            elif checker in {"set", "domain", "interval", "range"}:
                okay = _is_none(value) if _is_none(part["answer"]) else (not _is_none(value) and check_parameter_range(value, part["answer"]))
            elif checker == "monotone_interval":
                okay = check_monotone_interval(value, part["answer"])
            elif checker == "event_text":
                # Conservative exact semantic equivalence: do not accept keyword-only or negated matches.
                def norm(v):
                    v=str(v).strip().upper()
                    v=re.sub(r"\\text\{([^{}]+)\}",r"\1",v)
                    v=re.sub(r"^[（(]?2[）)]?\s*[：:]?\s*", "", v) if v.startswith("(2)") else v
                    return re.sub(r"[\s，。；、！：:,.!;{}「」『』]", "", v)
                okay=norm(value) in {norm(x) for x in [part["answer"],*part.get("aliases",[])]}
            elif checker == "discrete_rejection_region":
                # Domain consists only of integer count values 0..n.
                raw=str(value).strip().replace("X","x").replace("，",",")
                raw=re.sub(r"^x\s*=\s*", "",raw)
                okay=check_number_list(raw,part["answer"])
                if not okay and re.search(r"[<>≤≥]|\\le|\\ge",raw):
                    try:
                        raw=raw.replace(r"\leq","<=").replace(r"\geq",">=").replace(r"\le","<=").replace(r"\ge",">=")
                        region=parse_set(raw);given={i for i in range(int(part["support_n"])+1) if region.contains(i)==True}
                        target={int(i) for i in part["answer"].split(",")}
                        okay=given==target
                    except (ParseError, ValueError, TypeError, KeyError):okay=False
            elif checker == "polar_angle":
                okay = check_polar_angle(value, part["answer"])
            elif checker == "polar_angle_list":
                okay = check_polar_angle_list(value, part["answer"])
            elif checker == "complex_root_list":
                okay = check_complex_roots(value, part["answer"])
            elif checker == "number_list":
                okay = check_number_list(value, part["answer"])
            elif checker == "point_list":
                okay = check_point_list(value, part["answer"])
            elif checker == "ratio":
                try:
                    def ratio(v):
                        tokens=re.split(r"[:：]",str(v).replace(r"\colon",":").replace(r"\left","").replace(r"\right",""))
                        if len(tokens)!=3: raise ParseError("ratio requires three terms")
                        vals=[_number(x) for x in tokens]
                        if any(x<=0 for x in vals): raise ParseError("ratio must be positive")
                        return [sp.simplify(v/vals[0]) for v in vals]
                    okay=ratio(value)==ratio(part["answer"])
                except (ParseError, ValueError, TypeError, ZeroDivisionError): okay=False
            elif checker == "percentage":
                okay=equivalent(str(value).replace(r"\%","%").strip().removesuffix("%").strip(),part["answer"])
            elif checker == "param_expression":
                okay = check_param_expression(value, part["answer"], part["key"])
            elif checker == "relation":
                okay = check_relation(value, part["answer"])
            elif checker == "antiderivative_family":
                try:
                    g, target = parse_expression(value), parse_expression(part["answer"])
                    constant=LOCALS["C"]
                    delta=sp.simplify(g-target)
                    okay=not delta.has(X) and delta.free_symbols <= {constant} and sp.diff(g,constant)!=0 and sp.diff(g,constant).is_number
                except (ParseError, ValueError, TypeError):
                    okay=False
            elif checker == "function":
                okay = check_function(value, part["answer"])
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
