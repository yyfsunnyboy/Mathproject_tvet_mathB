"""Bounded exact checker for the Unit 9 vector-operations candidate.

The parser accepts a small arithmetic grammar: integers, decimals, fractions,
square roots of integers, signed values, linear expressions in k, and MathLive
commands. It does not call eval, exec, sympify, or a general expression evaluator.
"""
from __future__ import annotations

import re
from fractions import Fraction
from math import gcd, isqrt
from unicodedata import normalize


class ParseError(ValueError):
    pass


MAX_INPUT = 500
MAX_RADICAND = 10_000_000
MAX_BITS = 192
MAX_DEPTH = 18
MAX_RADICAL_TERMS = 16


def _normalize(text: str) -> str:
    if not isinstance(text, str):
        raise ParseError("text required")
    if len(text) > MAX_INPUT:
        raise ParseError("submission too long")
    s = normalize("NFKC", text)
    replacements = {
        "−": "-", "–": "-", "—": "-", "﹣": "-",
        "（": "(", "）": ")", "［": "[", "］": "]", "｛": "{", "｝": "}",
        "，": ",", "；": ";", "：": ":", "、": ",",
        "≤": "<=", "≥": ">=", "≦": "<=", "≧": ">=",
        "＜": "<", "＞": ">", "√": "sqrt",
        "·": "*", "±": "+-",
        "°": "", "∘": "",
    }
    for old, new in replacements.items():
        s = s.replace(old, new)
    s = s.replace(r"\left", "").replace(r"\right", "")
    s = s.replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")
    s = s.replace(r"\leq", "<=").replace(r"\le", "<=").replace(r"\geq", ">=").replace(r"\ge", ">=")
    s = s.replace(r"\cdot", "*").replace(r"\times", "*")
    s = s.replace(r"\sqrt", "sqrt")
    s = s.replace(r"\overrightarrow", "vec").replace(r"\vec", "vec")
    s = s.replace(r"\{", "{").replace(r"\}", "}")
    s = s.replace(r"^\circ", "").replace(r"^{\circ}", "").replace(r"\circ", "")
    s = s.replace(r"\pm", "+-")
    s = s.replace("$", "").replace(r"\(", "").replace(r"\)", "")
    s = s.replace(r"\,", "").replace(r"\;", "").replace(r"\!", "").replace(r"\ ", " ")
    s = re.sub(r"\\frac\s*", "frac", s)
    s = s.replace("或", ",")
    return s.strip()


def _split_top(text: str, separators) -> list[str]:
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


class _Parser:
    def __init__(self, text: str, depth=0, variable=None):
        if depth > MAX_DEPTH:
            raise ParseError("expression nesting too deep")
        self.depth = depth
        self.variable = variable
        self.s = re.sub(r"\s+", "", text)
        self.i = 0

    def peek(self):
        return self.s[self.i] if self.i < len(self.s) else ""

    def parse(self):
        value = self.expr()
        if self.i != len(self.s):
            raise ParseError("unexpected trailing input")
        return value

    def expr(self):
        value = self.term()
        while self.peek() in ("+", "-") and self.peek():
            op = self.peek()
            self.i += 1
            right = self.term()
            value = _add(value, right if op == "+" else _neg(right))
        return value

    def term(self):
        value = self.unary()
        while True:
            if self.peek() == "*":
                self.i += 1
                value = _mul(value, self.unary())
            elif self.peek() == "/":
                self.i += 1
                value = _div(value, self.unary())
            elif self._starts_factor():
                value = _mul(value, self.unary())
            else:
                return value

    def _starts_factor(self):
        char = self.peek()
        if char == "(" or char.isdigit() or char == ".":
            return True
        if self.variable and self.s.startswith(self.variable, self.i):
            return True
        return self.s.startswith("sqrt", self.i) or self.s.startswith("frac", self.i)

    def unary(self):
        negative = False
        while self.peek() in ("+", "-"):
            if self.peek() == "-":
                negative = not negative
            self.i += 1
        value = self.atom()
        return _neg(value) if negative else value

    def group(self, opener, closer):
        if self.peek() != opener:
            raise ParseError("expected group")
        self.i += 1
        start = self.i
        depth = 1
        while self.i < len(self.s):
            char = self.s[self.i]
            if char == opener:
                depth += 1
            elif char == closer:
                depth -= 1
                if depth == 0:
                    content = self.s[start:self.i]
                    self.i += 1
                    return content
            self.i += 1
        raise ParseError("unclosed group")

    def atom(self):
        if self.s.startswith("frac", self.i):
            self.i += 4
            numerator = self.group("{", "}")
            denominator = self.group("{", "}")
            return _div(
                _Parser(numerator, self.depth + 1, self.variable).parse(),
                _Parser(denominator, self.depth + 1, self.variable).parse(),
            )
        if self.s.startswith("sqrt", self.i):
            self.i += 4
            if self.peek() == "{":
                content = self.group("{", "}")
            elif self.peek() == "(":
                content = self.group("(", ")")
            else:
                match = re.match(r"\d+", self.s[self.i:])
                if not match:
                    raise ParseError("radical argument required")
                content = match.group(0)
                self.i += len(content)
            inner = _Parser(content, self.depth + 1, self.variable).parse()
            return _sqrt(inner)
        if self.peek() == "(":
            content = self.group("(", ")")
            return _Parser(content, self.depth + 1, self.variable).parse()
        if self.peek() == "{":
            content = self.group("{", "}")
            return _Parser(content, self.depth + 1, self.variable).parse()
        if self.variable and self.s.startswith(self.variable, self.i):
            self.i += len(self.variable)
            if self.peek() == "^":
                raise ParseError("powers of the variable are not accepted")
            return _var_value()
        match = re.match(r"(?:\d+(?:\.\d*)?|\.\d+)", self.s[self.i:])
        if not match:
            raise ParseError("number required")
        token = match.group(0)
        self.i += len(token)
        return _bounded((Fraction(token), {}, Fraction(0)))


# A value is (rational coefficient, {radicand: rational coefficient}, coefficient of k).
def _var_value():
    return Fraction(0), {}, Fraction(1)


def _bounded(value):
    if len(value) == 2:
        value = (value[0], value[1], Fraction(0))
    constant, radicals, variable = value
    if (
        len(radicals) > MAX_RADICAL_TERMS
        or any(
            max(abs(c.numerator).bit_length(), c.denominator.bit_length()) > MAX_BITS
            for c in (constant, variable, *radicals.values())
        )
    ):
        raise ParseError("expression outside supported exact arithmetic bounds")
    return constant, radicals, variable


def _add(left, right):
    left = _bounded(left)
    right = _bounded(right)
    rational = left[0] + right[0]
    radicals = dict(left[1])
    for key, value in right[1].items():
        radicals[key] = radicals.get(key, Fraction(0)) + value
        if radicals[key] == 0:
            del radicals[key]
    return _bounded((rational, radicals, left[2] + right[2]))


def _neg(value):
    value = _bounded(value)
    return -value[0], {key: -coefficient for key, coefficient in value[1].items()}, -value[2]


def _mul(left, right):
    left = _bounded(left)
    right = _bounded(right)
    if left[2] and right[2]:
        raise ParseError("quadratic variable terms are not accepted")
    if (left[2] and right[1]) or (right[2] and left[1]):
        raise ParseError("variable times radical is not accepted")
    result = (left[0] * right[0], {}, left[2] * right[0] + right[2] * left[0])
    for root, coefficient in left[1].items():
        if right[0]:
            result = _add(result, (Fraction(0), {root: coefficient * right[0]}, Fraction(0)))
    for root, coefficient in right[1].items():
        if left[0]:
            result = _add(result, (Fraction(0), {root: coefficient * left[0]}, Fraction(0)))
    for left_root, left_coef in left[1].items():
        for right_root, right_coef in right[1].items():
            factor = gcd(left_root, right_root)
            radicand = (left_root // factor) * (right_root // factor)
            if radicand > MAX_RADICAND:
                raise ParseError("radical outside supported exact range")
            value = left_coef * right_coef * factor
            delta = (value, {}, Fraction(0)) if radicand == 1 else (Fraction(0), {radicand: value}, Fraction(0))
            result = _add(result, delta)
    return _bounded(result)


def _div(left, right):
    left = _bounded(left)
    right = _bounded(right)
    if right[2]:
        raise ParseError("division by a variable is not accepted")
    if right[0] and not right[1]:
        return _bounded((
            left[0] / right[0],
            {key: coefficient / right[0] for key, coefficient in left[1].items()},
            left[2] / right[0],
        ))
    if not right[0] and len(right[1]) == 1 and not left[2]:
        root, coefficient = next(iter(right[1].items()))
        return _mul(left, (Fraction(0), {root: 1 / (coefficient * root)}, Fraction(0)))
    raise ParseError("divisor must be a nonzero rational or one radical")


def _sqrt(value):
    value = _bounded(value)
    if value[1] or value[2] or value[0] < 0 or value[0].denominator != 1:
        raise ParseError("radical argument must be a nonnegative integer")
    number = value[0].numerator
    if number > MAX_RADICAND:
        raise ParseError("radical outside supported exact range")
    root = isqrt(number)
    if root * root == number:
        return Fraction(root), {}, Fraction(0)
    outside = 1
    inside = number
    factor = 2
    while factor * factor <= inside:
        while inside % (factor * factor) == 0:
            inside //= factor * factor
            outside *= factor
        factor += 1
    if inside == 1:
        return Fraction(outside), {}, Fraction(0)
    return Fraction(0), {inside: Fraction(outside)}, Fraction(0)


def _strip_assignment(s: str, names) -> str:
    for name in names:
        pattern = rf"^{name}\s*=\s*"
        if re.match(pattern, s):
            return re.sub(pattern, "", s, count=1).strip()
    return s


def parse_number(text) -> tuple[Fraction, dict]:
    if isinstance(text, bool) or text is None:
        raise ParseError("number required")
    if isinstance(text, (int, Fraction)):
        return _bounded((Fraction(text), {}, Fraction(0)))[:2]
    s = _normalize(str(text))
    s = re.sub(r"^(?:度數|角度|內積|長|長度|最大值|最小值|體重)\s*[=:為]?\s*", "", s)
    s = re.sub(r"^[A-Za-z]\s*=\s*", "", s).strip()
    s = re.sub(r"(公斤重|公斤|分鐘|公尺|平方公尺|度)$", "", s).strip()
    if not s or "=" in s:
        raise ParseError("single numeric value required")
    value = _Parser(s).parse()
    if value[2]:
        raise ParseError("variable is not a number")
    return value[0], value[1]


def scalar_equal(submitted, expected) -> bool:
    try:
        return parse_number(submitted) == parse_number(str(expected))
    except (ParseError, ValueError, ArithmeticError, TypeError):
        return False


def parse_angle(text):
    if isinstance(text, bool) or text is None:
        raise ParseError("angle required")
    s = _normalize(str(text))
    s = re.sub(r"(度|degrees?)$", "", s).strip()
    s = re.sub(r"^(?:theta|θ|angle|夾角|角)\s*=\s*", "", s).strip()
    match = re.fullmatch(r"(?:\\?arccos|cos\^-1|cos\*\*-1)\s*\(?\s*(.+?)\s*\)?", s)
    if match:
        return ("arccos", parse_number(match.group(1)))
    match = re.fullmatch(r"180\s*-\s*(?:\\?arccos|cos\^-1)\s*\(?\s*(.+?)\s*\)?", s)
    if match:
        return ("supplement", parse_number(match.group(1)))
    return ("degrees", parse_number(s))


_ARCCOS_DEGREES = {
    (Fraction(1), ()): 0,
    (Fraction(0), ((3, Fraction(1, 2)),)): 30,
    (Fraction(0), ((2, Fraction(1, 2)),)): 45,
    (Fraction(1, 2), ()): 60,
    (Fraction(0), ()): 90,
    (Fraction(-1, 2), ()): 120,
    (Fraction(0), ((2, Fraction(-1, 2)),)): 135,
    (Fraction(0), ((3, Fraction(-1, 2)),)): 150,
    (Fraction(-1), ()): 180,
}


def _angle_degrees(parsed):
    kind, value = parsed
    if kind == "degrees":
        if value[1]:
            return None
        return value[0]
    key = (value[0], tuple(sorted(value[1].items())))
    if key not in _ARCCOS_DEGREES:
        return None
    degrees = Fraction(_ARCCOS_DEGREES[key])
    if kind == "supplement":
        degrees = 180 - degrees
    return degrees


def angle_equal(submitted, expected) -> bool:
    try:
        got = _angle_degrees(parse_angle(submitted))
        want = _angle_degrees(parse_angle(str(expected)))
        return got is not None and want is not None and got == want
    except (ParseError, ValueError, ArithmeticError, TypeError):
        return False


def parse_linear_k(text):
    if isinstance(text, bool) or text is None:
        raise ParseError("expression required")
    s = _normalize(str(text))
    s = _strip_assignment(s, [r"(?:vec)?\s*\{?BC\}?", "k"])
    if not s:
        raise ParseError("empty expression")
    return _Parser(s, variable="k").parse()


def linear_k_equal(submitted, expected) -> bool:
    try:
        return parse_linear_k(submitted) == parse_linear_k(str(expected))
    except (ParseError, ValueError, ArithmeticError, TypeError):
        return False


def _strip_outer_pair(text: str) -> str:
    s = text.strip()
    if len(s) >= 2 and s[0] == "(" and s[-1] == ")":
        inner = s[1:-1]
        depth = 0
        for char in inner:
            if char == "(":
                depth += 1
            elif char == ")":
                depth -= 1
                if depth < 0:
                    return s
        if depth == 0 and len(_split_top(inner, [",", ";"])) == 2:
            return inner
    return s


def parse_pair(submitted, variable=None):
    parser = parse_linear_k if variable else parse_number
    if isinstance(submitted, dict):
        if set(submitted) == {"x", "y"}:
            return parser(submitted["x"]), parser(submitted["y"])
        if set(submitted) == {"0", "1"}:
            return parser(submitted["0"]), parser(submitted["1"])
        raise ParseError("ordered pair fields required")
    if isinstance(submitted, (list, tuple)):
        if len(submitted) != 2:
            raise ParseError("ordered pair needs two coordinates")
        return parser(submitted[0]), parser(submitted[1])
    s = _normalize(str(submitted))
    s = re.sub(r"^(?:vec)?\s*\{?[A-Za-z]{1,3}\}?\s*=\s*", "", s)
    s = re.sub(r"^[A-Za-z]\s*=\s*", "", s).strip()
    s = _strip_outer_pair(s)
    parts = _split_top(s, [",", ";"])
    if len(parts) != 2 or any(not part.strip() for part in parts):
        raise ParseError("ordered pair needs exactly two coordinates")
    return parser(parts[0]), parser(parts[1])


def pair_equal(submitted, expected) -> bool:
    try:
        return parse_pair(submitted) == parse_pair(expected)
    except (ParseError, ValueError, ArithmeticError, TypeError):
        return False


def symbolic_pair_equal(submitted, expected) -> bool:
    try:
        if isinstance(submitted, str):
            text = _normalize(submitted)
            if re.match(r"^(?:vec)?\s*\{?CB\}?\s*=", text):
                return False
        return parse_pair(submitted, variable="k") == parse_pair(expected, variable="k")
    except (ParseError, ValueError, ArithmeticError, TypeError):
        return False


def _number_list(submitted) -> list:
    if isinstance(submitted, (list, tuple)):
        values = []
        for item in submitted:
            text = _normalize(str(item)) if not isinstance(item, (int, Fraction)) else str(item)
            if text.startswith("+-"):
                values.extend([parse_number(text[2:]), _neg_number(parse_number(text[2:]))])
            else:
                values.append(parse_number(item))
        return values
    s = _normalize(str(submitted))
    s = re.sub(r"^(?:cos\s*(?:theta|θ)|cosθ)\s*=\s*", "", s)
    s = s.strip()
    if s.startswith("{") and s.endswith("}"):
        s = s[1:-1].strip()
    if not s:
        raise ParseError("empty set")
    pieces = _split_top(s, [",", ";"])
    values = []
    for piece in pieces:
        piece = piece.strip()
        if not piece:
            raise ParseError("empty set element")
        if piece.startswith("+-"):
            body = piece[2:].strip()
            if body.startswith("(") and body.endswith(")"):
                body = body[1:-1]
            positive = parse_number(body)
            values.extend([positive, _neg_number(positive)])
        else:
            values.append(parse_number(piece))
    return values


def _neg_number(value):
    return -value[0], {key: -coefficient for key, coefficient in value[1].items()}


def _sort_numbers(values):
    return sorted(values, key=lambda item: (float(item[0]), tuple(sorted((k, str(v)) for k, v in item[1].items()))))


def unordered_numbers_equal(submitted, expected) -> bool:
    try:
        got = _number_list(submitted)
        want = _number_list(expected)
        if len(got) != len(want) or len(got) != len(set(_freeze(item) for item in got)):
            return False
        if len(want) != len(set(_freeze(item) for item in want)):
            return False
        return _sort_numbers(got) == _sort_numbers(want)
    except (ParseError, ValueError, ArithmeticError, TypeError):
        return False


def _freeze(value):
    return value[0], tuple(sorted(value[1].items()))


def unordered_angles_equal(submitted, expected) -> bool:
    try:
        if isinstance(submitted, (list, tuple)):
            pieces = [str(item) for item in submitted]
        else:
            s = _normalize(str(submitted)).strip()
            if s.startswith("{") and s.endswith("}"):
                s = s[1:-1]
            pieces = _split_top(s, [",", ";"])
        if isinstance(expected, (list, tuple)):
            wanted = [str(item) for item in expected]
        else:
            wanted = _split_top(str(expected), [",", ";"])
        got = [_angle_degrees(parse_angle(piece)) for piece in pieces if piece.strip()]
        want = [_angle_degrees(parse_angle(piece)) for piece in wanted if piece.strip()]
        if any(value is None for value in got + want):
            return False
        if len(got) != len(want) or len(got) != len(set(got)):
            return False
        return sorted(got) == sorted(want)
    except (ParseError, ValueError, ArithmeticError, TypeError):
        return False


def zero_vector_equal(submitted, expected) -> bool:
    try:
        if isinstance(submitted, (list, tuple)):
            return pair_equal(submitted, ["0", "0"])
        text = normalize("NFKC", str(submitted)).strip()
        compact = re.sub(r"\s+", "", text)
        compact = compact.replace(r"\overrightarrow", "").replace(r"\vec", "")
        compact = compact.replace("{", "").replace("}", "").replace("$", "")
        compact = compact.replace(r"\(", "").replace(r"\)", "")
        if compact in {"0", "零向量", "零", "O"}:
            return True
        return pair_equal(submitted, ["0", "0"])
    except (ParseError, ValueError, ArithmeticError, TypeError):
        return False


def _choice_tokens(value) -> list[str]:
    if isinstance(value, (list, tuple, set)):
        raw = [normalize("NFKC", str(item)).strip() for item in value]
    else:
        original = str(value).strip()
        # Printed circled option labels are self-delimiting. Check before NFKC,
        # which would otherwise turn a valid "③①②" into ambiguous "312".
        if re.fullmatch(r"[①②③④⑤]+", original):
            return [normalize("NFKC", item) for item in original]
        text = normalize("NFKC", original).strip()
        if not text:
            return []
        token = r"(?:\([1-5]\)|[1-5]|[①②③④⑤])"
        if not re.fullmatch(rf"{token}(?:(?:[\s,;、，和與及]+{token})|(?<=\))\([1-5]\))*", text):
            return []
        raw = re.findall(token, text)
    circled = {"①": "1", "②": "2", "③": "3", "④": "4", "⑤": "5"}
    tokens = []
    for item in raw:
        item = circled.get(item, item).strip("()")
        if not re.fullmatch(r"[1-5]", item):
            return []
        tokens.append(item)
    return tokens


def multi_choice_equal(submitted, expected) -> bool:
    tokens = _choice_tokens(submitted)
    if not tokens or len(tokens) != len(set(tokens)):
        return False
    return sorted(tokens) == sorted(str(item) for item in expected)


def single_choice_equal(submitted, expected) -> bool:
    tokens = _choice_tokens(submitted)
    return len(tokens) == 1 and tokens[0] == str(expected)


def true_false_equal(submitted, expected: str) -> bool:
    text = normalize("NFKC", str(submitted)).strip()
    if expected == "○":
        return text in {"○", "O", "o", "〇", "◯", "對", "正確", "true", "True"}
    if expected == "×":
        return text in {"×", "X", "x", "╳", "✕", "✖", "錯", "錯誤", "false", "False"}
    return False


def check_part(kind: str, submitted, expected, part: dict | None = None) -> bool:
    part = part or {}
    if kind in {"manual_drawing", "manual_proof"}:
        return False
    if submitted is None or (isinstance(submitted, str) and not submitted.strip()):
        return False
    if kind == "scalar":
        return scalar_equal(submitted, expected)
    if kind == "angle":
        return angle_equal(submitted, expected)
    if kind in {"vector", "coordinate"}:
        return pair_equal(submitted, expected)
    if kind == "symbolic_vector":
        return symbolic_pair_equal(submitted, expected)
    if kind == "unordered_numbers":
        return unordered_numbers_equal(submitted, expected)
    if kind == "unordered_angles":
        return unordered_angles_equal(submitted, expected)
    if kind == "zero_vector":
        return zero_vector_equal(submitted, expected)
    if kind == "multi_choice":
        return multi_choice_equal(submitted, expected)
    if kind == "single_choice":
        return single_choice_equal(submitted, expected)
    if kind == "true_false":
        return true_false_equal(submitted, expected)
    raise ParseError(f"unknown checker {kind}")


def _submitted_map(parts, submitted):
    if isinstance(submitted, dict):
        return dict(submitted)
    if isinstance(submitted, (list, tuple)) and len(submitted) == len(parts):
        return {part["key"]: value for part, value in zip(parts, submitted)}
    if len(parts) == 1:
        return {parts[0]["key"]: submitted}
    return None


def grade_details(payload, submitted):
    parts = payload["answer_contract"]["parts"]
    if payload.get("grading_mode") == "manual_reference":
        return False, [
            {"key": part["key"], "label": part["label"], "correct": False, "reason": "manual_reference", "scored": False}
            for part in parts
        ]
    submitted_map = _submitted_map(parts, submitted)
    if submitted_map is None or len(str(submitted)) > 3000:
        return False, []
    scored_parts = [
        part for part in parts
        if part.get("scored", True) and part["checker"] not in {"manual_drawing", "manual_proof"}
    ]
    unscored_keys = {part["key"] for part in parts if part not in scored_parts}
    expected_keys = {part["key"] for part in scored_parts}
    verdicts = []
    for part in parts:
        key = part["key"]
        if key in unscored_keys:
            verdicts.append({"key": key, "label": part["label"], "correct": False, "reason": "not_scored", "scored": False})
            continue
        value = submitted_map.get(key)
        reason = "incorrect"
        if key not in submitted_map or value is None or (isinstance(value, str) and not value.strip()) or value in ([], (), {}):
            reason = "missing_part"
        else:
            try:
                if check_part(part["checker"], value, payload["answer"][key], part):
                    reason = "correct"
            except (ParseError, ArithmeticError, ValueError, TypeError, KeyError, ZeroDivisionError, OverflowError):
                reason = "incorrect"
        verdicts.append({"key": key, "label": part["label"], "correct": reason == "correct", "reason": reason, "scored": True})
    supplied = set(submitted_map) - unscored_keys
    complete = supplied == expected_keys
    ok = bool(scored_parts) and complete and all(item["correct"] for item in verdicts if item["scored"])
    return ok, verdicts


def grade(payload, submitted) -> bool:
    return grade_details(payload, submitted)[0]


def feedback_answer(payload) -> str:
    """Complete answer text for feedback, stored independently of grading."""
    text = payload.get("display_answer")
    if not isinstance(text, str) or not text.strip():
        raise ValueError("complete display answer is missing")
    return text
