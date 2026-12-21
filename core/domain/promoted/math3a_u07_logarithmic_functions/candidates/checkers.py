"""Bounded exact checker for the Unit 7 logarithmic-function candidate.

Scalar and logarithm expressions reuse the Unit 6 bounded grammar. This module
does not call eval, exec, sympify, or any general expression evaluator, and it
does not modify Unit 6.
"""
from __future__ import annotations

import re
from fractions import Fraction
from unicodedata import normalize

from . import scalar_parser as u06
from . import scalar_numbers as u06_domain

ParseError = u06.ParseError
MAX_INPUT = 400


def _normalize(text: str) -> str:
    if not isinstance(text, str):
        raise ParseError("text required")
    if len(text) > MAX_INPUT:
        raise ParseError("submission too long")
    s = normalize("NFKC", text)
    replacements = {
        "−": "-", "–": "-", "—": "-", "﹣": "-",
        "（": "(", "）": ")", "，": ",", "；": ";",
        "≤": "<=", "≥": ">=", "≦": "<=", "≧": ">=",
        "∪": " union ", "∞": "inf",
        "＜": "<", "＞": ">",
    }
    for old, new in replacements.items():
        s = s.replace(old, new)
    s = s.replace(r"\left", "").replace(r"\right", "")
    s = s.replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")
    s = s.replace(r"\leq", "<=").replace(r"\le", "<=")
    s = s.replace(r"\geq", ">=").replace(r"\ge", ">=")
    s = s.replace(r"\cup", " union ").replace(r"\bigcup", " union ")
    s = s.replace(r"\lor", " or ").replace(r"\vee", " or ").replace(r"\mid", "|").replace(r"\vert", "|")
    s = s.replace(r"\infty", "inf").replace(r"\in", " in ")
    s = s.replace(r"\cdot", "*").replace(r"\times", "*")
    s = s.replace(r"\log", "log").replace(r"\ln", "ln")
    s = re.sub(r"\\frac\s*", "frac", s)
    s = s.replace("$", "").replace(r"\(", "").replace(r"\)", "")
    s = s.replace("或", " or ")
    return s.strip()


def _reject_ambiguous_log_fraction(text: str) -> None:
    compact = re.sub(r"\s+", "", _normalize(text))
    compact = compact.replace("{", "").replace("}", "")
    # log 1/2 and log_2 1/2 can be read as (log ...)/2. Require parentheses.
    if re.search(r"(?:log|ln)(?:_?(?:\([^)]*\)|\d+(?:\.\d+)?))?\d+(?:\.\d+)?/\d", compact):
        raise ParseError("fraction used as an unparenthesized logarithm argument")


def _rational(text: str) -> Fraction:
    _reject_ambiguous_log_fraction(text)
    value = u06.parse_value(str(text))
    if not (value.numerator.is_constant() and value.denominator.is_constant()):
        raise ParseError("rational number required")
    return value.numerator.constant / value.denominator.constant


def scalar_equal(submitted, expected: str, *, unit=None) -> bool:
    if isinstance(submitted, bool) or submitted is None:
        return False
    if isinstance(submitted, (int, Fraction)):
        submitted = str(submitted)
    if not isinstance(submitted, str):
        return False
    text = submitted.strip()
    normalized = _normalize(text)
    normalized = re.sub(r"^(?:x|a|k|n|B)\s*=\s*", "", normalized)
    if "=" in normalized:
        return False
    if unit:
        suffix = re.search(r"(倍|張|英吋)$", normalized)
        if suffix:
            if suffix.group(1) != unit and not (unit == "index" and suffix.group(1) == "張"):
                return False
            normalized = normalized[:suffix.start()].strip()
            normalized = re.sub(r"^第", "", normalized).strip()
    try:
        _reject_ambiguous_log_fraction(normalized)
        _reject_ambiguous_log_fraction(str(expected))
        return u06._proportional(u06.parse_value(normalized), u06.parse_value(_normalize(str(expected))))
    except (ParseError, ValueError, ArithmeticError, TypeError):
        return False


def _split_top(text: str, separators: list[str]) -> list[str]:
    parts = []
    depth = 0
    start = 0
    index = 0
    while index < len(text):
        char = text[index]
        if char in "([{":
            depth += 1
        elif char in ")]}":
            depth -= 1
            if depth < 0:
                raise ParseError("unbalanced group")
        if depth == 0:
            matched = next((sep for sep in separators if text.startswith(sep, index)), None)
            if matched:
                parts.append(text[start:index])
                index += len(matched)
                start = index
                continue
        index += 1
    if depth != 0:
        raise ParseError("unbalanced group")
    parts.append(text[start:])
    return parts


def parse_root_set(submitted) -> list[Fraction]:
    if isinstance(submitted, (list, tuple, set)):
        items = [str(item) for item in submitted]
        if isinstance(submitted, set) and len(items) != len(submitted):
            raise ParseError("duplicate roots")
    else:
        s = _normalize(str(submitted))
        s = s.strip()
        s = s.replace(r"\{", "{").replace(r"\}", "}")
        if s.startswith("{") and s.endswith("}"):
            s = s[1:-1]
        s = s.replace("或", ",")
        s = re.sub(r"\bor\b", ",", s)
        items = _split_top(s, [",", ";"])
    values = []
    for item in items:
        item = item.strip()
        item = re.sub(r"^(?:x)\s*=\s*", "", item)
        if not item:
            raise ParseError("empty root")
        values.append(_rational(item))
    return values


def root_set_equal(submitted, expected, *, rejected=()) -> bool:
    got = parse_root_set(submitted)
    want = [_rational(str(item)) for item in expected]
    if len(got) != len(want) or not got:
        return False
    if len(set(got)) != len(got):
        return False
    forbidden = {_rational(str(item)) for item in rejected}
    if any(value in forbidden for value in got):
        return False
    return all(any(value == target for value in got) for target in want)


def _endpoint(text: str, side: str):
    s = re.sub(r"\s+", "", text)
    s = s.replace("+inf", "inf")
    if s == "inf":
        if side != "right":
            raise ParseError("positive infinity on the left")
        return None
    if s == "-inf":
        if side != "left":
            raise ParseError("negative infinity on the right")
        return None
    return _rational(s)


def _interval_from_brackets(text: str):
    s = text.strip()
    if len(s) < 5 or s[0] not in "([" or s[-1] not in ")]":
        return None
    parts = _split_top(s[1:-1], [","])
    if len(parts) != 2:
        return None
    left = _endpoint(parts[0], "left")
    right = _endpoint(parts[1], "right")
    if (left is None and s[0] == "[") or (right is None and s[-1] == "]"):
        raise ParseError("infinite endpoint must be open")
    if left is not None and right is not None and left > right:
        raise ParseError("reversed interval")
    return (left, s[0] == "[" and left is not None, right, s[-1] == "]" and right is not None)


_REL = re.compile(r"(<=|>=|<|>)")


def _relations_to_interval(text: str, variable: str):
    s = re.sub(r"\s+", "", text)
    if not _REL.search(s):
        return None
    tokens = [token for token in _REL.split(s) if token != ""]
    if len(tokens) < 3 or len(tokens) % 2 == 0:
        raise ParseError("malformed relation")
    operands = tokens[0::2]
    relations = tokens[1::2]
    low = high = None
    low_closed = high_closed = False
    found = False

    def operand(token):
        nonlocal found
        if token == variable:
            found = True
            return "var"
        return _rational(token)

    parsed = [operand(token) for token in operands]
    if not found:
        raise ParseError("relation variable missing")
    for index, relation in enumerate(relations):
        left, right = parsed[index], parsed[index + 1]
        if left == "var" and isinstance(right, Fraction):
            if relation in ("<", "<="):
                if high is not None:
                    raise ParseError("repeated upper bound")
                high, high_closed = right, relation == "<="
            else:
                if low is not None:
                    raise ParseError("repeated lower bound")
                low, low_closed = right, relation == ">="
        elif right == "var" and isinstance(left, Fraction):
            if relation in ("<", "<="):
                if low is not None:
                    raise ParseError("repeated lower bound")
                low, low_closed = left, relation == "<="
            else:
                if high is not None:
                    raise ParseError("repeated upper bound")
                high, high_closed = left, relation == ">="
        else:
            raise ParseError("relation does not constrain the variable")
    return (low, low_closed and low is not None, high, high_closed and high is not None)


def parse_solution_set(text, variable="x"):
    if isinstance(text, (list, tuple)):
        text = " union ".join(str(item) for item in text)
    s = _normalize(str(text))
    s = re.sub(rf"\b{variable}\s+in\s+", "", s)
    if s.startswith(r"\{") and s.endswith(r"\}"):
        s = "{" + s[2:-2] + "}"
    if s.startswith("{") and s.endswith("}"):
        content=s[1:-1].strip()
        if "|" in content:
            name,condition = content.split("|",1)
            if name.strip() != variable or "|" in condition:
                raise ParseError("set-builder variable must match")
            s=condition

    s = re.sub(r"\s+", " ", s).strip()
    if not s:
        raise ParseError("empty solution")
    pieces = []
    for piece in _split_top(s, [" union ", " or "]):
        piece = piece.strip().strip(",")
        if not piece:
            raise ParseError("empty union part")
        if piece.startswith("{") and piece.endswith("}") and "|" not in piece:
            piece = piece[1:-1].strip()
        interval = _interval_from_brackets(piece)
        if interval is None:
            interval = _relations_to_interval(piece, variable)
        if interval is None:
            raise ParseError("solution set is not an inequality or interval")
        pieces.append(interval)
    normalized = []
    for low, lc, high, hc in pieces:
        if low is not None and high is not None and (low > high or (low == high and not (lc and hc))):
            continue
        normalized.append((low, lc and low is not None, high, hc and high is not None))
    normalized.sort(key=lambda item: float("-inf") if item[0] is None else item[0])
    merged = []
    for item in normalized:
        if not merged:
            merged.append(item)
            continue
        prev = merged[-1]
        if prev[2] is None:
            continue
        touches = item[0] is not None and (item[0] < prev[2] or (item[0] == prev[2] and (prev[3] or item[1])))
        if touches:
            if item[2] is None or item[2] > prev[2]:
                end, closed = item[2], item[3]
            elif item[2] == prev[2]:
                end, closed = prev[2], prev[3] or item[3]
            else:
                end, closed = prev[2], prev[3]
            merged[-1] = (prev[0], prev[1], end, closed)
        else:
            merged.append(item)
    return tuple(merged)


def solution_set_equal(submitted, expected: str, variable="x") -> bool:
    return parse_solution_set(submitted, variable) == parse_solution_set(expected, variable)


def parse_ordering(text) -> tuple[str, ...]:
    if isinstance(text, (list, tuple)):
        text = ">".join(str(item) for item in text)
    s = re.sub(r"\s+", "", _normalize(str(text)))
    if not s:
        raise ParseError("empty ordering")
    tokens = re.split(r"(<=|>=|<|>)", s)
    names = tokens[0::2]
    relations = tokens[1::2]
    if len(names) != 3 or any(not re.fullmatch(r"[abc]", name) for name in names):
        raise ParseError("ordering must compare a, b, and c")
    if len(set(names)) != 3:
        raise ParseError("duplicate quantity in ordering")
    if any(rel in ("<=", ">=") for rel in relations):
        raise ParseError("strict ordering required")
    if all(rel == ">" for rel in relations):
        return tuple(names)
    if all(rel == "<" for rel in relations):
        return tuple(reversed(names))
    raise ParseError("mixed ordering directions")


def ordering_equal(submitted, expected: str) -> bool:
    return parse_ordering(submitted) == parse_ordering(expected)


def _choice_tokens(value) -> list[str]:
    if isinstance(value, (list, tuple, set)):
        raw = [normalize("NFKC", str(item)).strip() for item in value]
    else:
        text = normalize("NFKC", str(value)).strip()
        if not text:
            return []
        token = r"(?:\([1-5A-Ea-e]\)|[1-5A-Ea-e①②③④⑤])"
        sep = r"[\s,;、，和與及]+"
        full = rf"{token}(?:(?:{sep}{token})|(?<=\))\([1-5A-Ea-e]\))*"
        if not re.fullmatch(full, text):
            return []
        raw = re.findall(token, text)
    circled = {"①": "1", "②": "2", "③": "3", "④": "4", "⑤": "5"}
    tokens = []
    for item in raw:
        item = circled.get(item, item)
        if not re.fullmatch(r"(?:\([1-5A-Ea-e]\)|[1-5A-Ea-e])", item):
            return []
        token = item.strip("()").upper()
        tokens.append(str("ABCDE".index(token) + 1) if token in "ABCDE" else token)
    return tokens


def multi_choice_equal(submitted, expected) -> bool:
    tokens = _choice_tokens(submitted)
    want = [str(item) for item in expected]
    if not tokens or len(tokens) != len(set(tokens)):
        return False
    return sorted(tokens) == sorted(want)


def matching_equal(submitted, expected: list[str]) -> bool:
    functions = ["y=2logx", "y=-2logx", "y=3logx", "y=-3logx"]
    if isinstance(submitted, dict):
        if all(re.fullmatch(r"[1-4]", str(key)) for key in submitted):
            if set(map(str, submitted)) != {"1", "2", "3", "4"}:
                return False
            submitted = [submitted[key] for key in sorted(submitted, key=lambda key: int(key))]
        else:
            mapping = {}
            for key, value in submitted.items():
                compact = re.sub(r"[\s{}\\()]", "", _normalize(str(key))).replace("log", "log")
                mapping[compact] = value
            sequence = []
            for function in functions:
                matches = [value for key, value in mapping.items() if key == function]
                if len(matches) != 1:
                    return False
                sequence.append(matches[0])
            if len(submitted) != 4:
                return False
            submitted = sequence
    if isinstance(submitted, (list, tuple)):
        tokens = [str(item) for item in submitted]
    else:
        text = _normalize(str(submitted))
        text = re.sub(
            r"y\s*=\s*[+-]?\s*[23]\s*log\s*x\s*(?:→|->|=>|:|：|=)",
            "",
            text,
        )
        tokens = [part for part in re.split(r"[\s,;、，>→]+", text) if part]
    cleaned = []
    for token in tokens:
        token = re.sub(r"\(\s*x\s*\)", "", token.strip()).strip().lower()
        cleaned.append(token)
    if len(cleaned) != len(set(cleaned)):
        return False
    return cleaned == [item.lower() for item in expected]


def true_false_equal(submitted, expected: str) -> bool:
    text = normalize("NFKC", str(submitted)).strip()
    truth = {"○", "O", "o", "〇", "◯", "對", "正確"}
    false = {"×", "X", "x", "╳", "✕", "✖", "錯", "錯誤"}
    if expected == "○":
        return text in truth
    return text in false


def yes_no_equal(submitted, expected: str) -> bool:
    text = normalize("NFKC", str(submitted)).strip()
    yes = {"是", "是的", "yes", "Yes", "YES", "有"}
    no = {"否", "不是", "no", "No", "NO", "沒有", "否。"}
    if expected == "是":
        return text in yes
    return text in no


def coordinate_equal(submitted, expected) -> bool:
    if isinstance(submitted, (list, tuple)):
        if len(submitted) != 2:
            return False
        parts = [str(item) for item in submitted]
    else:
        s = _normalize(str(submitted))
        s = re.sub(r"^[A-Za-z]\s*=\s*", "", s).strip()
        if s.startswith("(") and s.endswith(")"):
            s = s[1:-1]
        elif "(" in s or ")" in s:
            return False
        parts = _split_top(s, [","])
        if len(parts) != 2:
            return False
    want = list(expected)
    if len(want) != 2:
        return False
    try:
        return _rational(parts[0]) == _rational(str(want[0])) and _rational(parts[1]) == _rational(str(want[1]))
    except (ParseError, ValueError):
        return False


def _strip_function_prefix(text: str) -> str:
    s = _normalize(text)
    s = re.sub(r"\s+", "", s)
    s = re.sub(r"^(?:f\(x\)|y)=", "", s)
    return s


_NUMBER = r"(?:[0-9]+(?:\.[0-9]+)?(?:/[0-9]+)?|frac\{[0-9]+\}\{[0-9]+\})"
_LOG_FUNCTION = re.compile(
    rf"(?P<coefficient>[+-]?(?:{_NUMBER})?)(?:\*)?log"
    rf"(?:_(?:\{{(?P<braced>{_NUMBER}|\({_NUMBER}\))\}}|(?P<base>{_NUMBER}|\({_NUMBER}\))))?"
    r"(?:x|\(x\))"
)


def _log_function(text: str):
    """Parse exactly one log term, keeping grouping and comparing prime forms."""
    raw = _strip_function_prefix(text)
    if raw.startswith(("*", "+*", "-*")):
        raise ParseError("missing multiplication coefficient")
    match = _LOG_FUNCTION.fullmatch(raw)
    if not match:
        raise ParseError("logarithmic function required")
    coefficient_text = match.group("coefficient")
    if coefficient_text in ("", "+", "-"):
        coefficient_text += "1"
    coefficient = _rational(coefficient_text)
    base_text = match.group("braced") or match.group("base") or "10"
    if base_text.startswith("("):
        base_text = base_text[1:-1]
    base = _rational(base_text)
    if base <= 0 or base == 1 or coefficient == 0:
        raise ParseError("invalid logarithmic function")
    vector = u06_domain.rational_log_vector(base)
    # c*log_b x = ln x / (ln b/c). Normalize this denominator exactly.
    return tuple(sorted((key, value / coefficient) for key, value in vector.items()))


def log_function_equal(submitted, expected: str) -> bool:
    if not isinstance(submitted, str):
        return False
    return _log_function(submitted) == _log_function(expected)


def _exp_function(text: str) -> Fraction:
    s = _strip_function_prefix(text).replace("{", "(").replace("}", ")")
    match = re.fullmatch(r"(.+)\^(.+)", s)
    if not match:
        raise ParseError("exponential function required")
    base_text, exponent = match.groups()
    if base_text.startswith("(") and base_text.endswith(")"):
        base_text = base_text[1:-1]
    if exponent.startswith("(") and exponent.endswith(")"):
        exponent = exponent[1:-1]
    base = _rational(base_text)
    if base <= 0 or base == 1:
        raise ParseError("invalid exponential base")
    if exponent == "x":
        return base
    if exponent == "-x":
        return 1 / base
    raise ParseError("exponent must be x or -x")


def exponential_function_equal(submitted, expected_base: str) -> bool:
    if not isinstance(submitted, str):
        return False
    expected = str(expected_base)
    return _exp_function(submitted) == (_exp_function(expected) if "^" in expected else _rational(expected))


def check_part(kind: str, submitted, expected, part: dict | None = None) -> bool:
    part = part or {}
    if submitted is None:
        return False
    if isinstance(submitted, str) and not submitted.strip():
        return False
    if kind == "manual_drawing":
        return False
    if kind == "scalar":
        return scalar_equal(submitted, expected, unit=part.get("unit"))
    if kind == "root_set":
        return root_set_equal(submitted, list(expected), rejected=part.get("rejected_roots", ()))
    if kind == "solution_set":
        return solution_set_equal(submitted, expected, part.get("variable", "x"))
    if kind == "ordering":
        return ordering_equal(submitted, expected)
    if kind == "multi_choice":
        return multi_choice_equal(submitted, expected)
    if kind == "ordered_matching":
        return matching_equal(submitted, list(expected))
    if kind == "true_false":
        return true_false_equal(submitted, expected)
    if kind == "yes_no":
        return yes_no_equal(submitted, expected)
    if kind == "coordinate":
        return coordinate_equal(submitted, expected)
    if kind == "log_function":
        return log_function_equal(submitted, expected)
    if kind == "exponential_function":
        return exponential_function_equal(submitted, expected)
    raise ParseError(f"unknown checker {kind}")


def grade_details(payload, submitted):
    parts = payload["answer_contract"]["parts"]
    if payload.get("grading_mode") == "manual_reference":
        return False, [
            {"key": part["key"], "label": part["label"], "correct": False, "reason": "manual_reference"}
            for part in parts
        ]
    if len(parts) == 1 and not isinstance(submitted, dict):
        submitted = {parts[0]["key"]: submitted}
    if not isinstance(submitted, dict) or len(str(submitted)) > 2000:
        return False, []
    expected_keys = {part["key"] for part in parts}
    verdicts = []
    for part in parts:
        key = part["key"]
        value = submitted.get(key)
        reason = "incorrect"
        if key not in submitted or value is None or (isinstance(value, str) and not value.strip()) or value in ([], (), {}):
            reason = "missing_part"
        else:
            try:
                if check_part(part["checker"], value, payload["answer"][key], part):
                    reason = "correct"
            except (ParseError, ArithmeticError, ValueError, TypeError, KeyError, ZeroDivisionError, OverflowError):
                reason = "incorrect"
        verdicts.append({"key": key, "label": part["label"], "correct": reason == "correct", "reason": reason})
    complete = set(submitted) == expected_keys
    return complete and all(item["correct"] for item in verdicts), verdicts


def grade(payload, submitted) -> bool:
    return grade_details(payload, submitted)[0]
