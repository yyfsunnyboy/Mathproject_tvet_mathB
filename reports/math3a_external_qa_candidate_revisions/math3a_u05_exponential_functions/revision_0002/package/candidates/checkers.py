"""Bounded exact checker for the Unit 5 candidate.

Submissions are parsed by a small recursive-descent grammar. This module does
not call eval, exec, sympify, or any general expression evaluator.
"""
from __future__ import annotations

import re
from fractions import Fraction
from unicodedata import normalize

MAX_INPUT = 400
MAX_DEPTH = 18
MAX_STEPS = 110
MAX_COMPONENT_BITS = 128
MAX_RADICAND = 1_000_000
MAX_EXPONENT = 24


class ParseError(ValueError):
    pass


class Number:
    """Exact value coefficient * radicand ** (1/index)."""

    __slots__ = ("coefficient", "radicand", "index")

    def __init__(self, coefficient=Fraction(0), radicand=Fraction(1), index=1):
        coefficient = Fraction(coefficient)
        radicand = Fraction(radicand)
        if max(abs(coefficient.numerator).bit_length(), coefficient.denominator.bit_length()) > MAX_COMPONENT_BITS:
            raise ParseError("number outside permitted exact input bounds")
        if index > 1 and (abs(radicand.numerator)>MAX_RADICAND or radicand.denominator>MAX_RADICAND):
            raise ParseError("radicand outside permitted exact input bounds")
        if index < 1 or index > 8:
            raise ParseError("unsupported root index")
        if radicand < 0 and index % 2 == 0:
            raise ParseError("even root of a negative number")
        if radicand == 0:
            coefficient = Fraction(0)
            radicand = Fraction(1)
            index = 1
        if index == 1 or radicand == 1:
            if radicand != 1 and index == 1:
                coefficient *= radicand
            radicand = Fraction(1)
            index = 1
        elif index == 2 and radicand.denominator == 1 and radicand.numerator > 0:
            outside = 1
            inside = radicand.numerator
            factor = 2
            while factor * factor <= inside:
                while inside % (factor * factor) == 0:
                    inside //= factor * factor
                    outside *= factor
                factor += 1
            coefficient *= outside
            radicand = Fraction(inside)
            if inside == 1:
                index = 1
        self.coefficient = coefficient
        self.radicand = radicand
        self.index = index

    @property
    def rational(self):
        return self.index == 1

    def key(self):
        return (self.coefficient, self.radicand, self.index)

    def __eq__(self, other):
        if isinstance(other, (int, Fraction)):
            other = Number(other)
        return isinstance(other, Number) and self.key() == other.key()

    def __neg__(self):
        return Number(-self.coefficient, self.radicand, self.index)

    def __mul__(self, other):
        if isinstance(other, (int, Fraction)):
            other = Number(other)
        if self.index == 1:
            return Number(self.coefficient * other.coefficient, other.radicand, other.index)
        if other.index == 1:
            return Number(self.coefficient * other.coefficient, self.radicand, self.index)
        if self.index == other.index == 2:
            return Number(self.coefficient * other.coefficient, self.radicand * other.radicand, 2)
        if self.radicand == other.radicand and self.index == other.index:
            # root^2 only when index is 2; otherwise unsupported combination
            pass
        raise ParseError("unsupported radical product")

    def __truediv__(self, other):
        if isinstance(other, (int, Fraction)):
            other = Number(other)
        if other.coefficient == 0:
            raise ParseError("division by zero")
        if other.index == 1:
            return Number(self.coefficient / other.coefficient, self.radicand, self.index)
        if self.index == 1 and other.index == 2:
            # 1/sqrt(r) = sqrt(r)/r
            return Number(self.coefficient / (other.coefficient * other.radicand), other.radicand, 2)
        if self.index == other.index == 2 and other.radicand != 0:
            return Number(self.coefficient / other.coefficient, self.radicand / other.radicand, 2)
        raise ParseError("unsupported radical quotient")

    def __add__(self, other):
        if isinstance(other, (int, Fraction)):
            other = Number(other)
        if self.index == other.index and self.radicand == other.radicand:
            return Number(self.coefficient + other.coefficient, self.radicand, self.index)
        if self.coefficient == 0:
            return other
        if other.coefficient == 0:
            return self
        raise ParseError("unsupported radical sum")

    def __sub__(self, other):
        return self + (-other if not isinstance(other, (int, Fraction)) else -Number(other))

    def power(self, exponent: Fraction):
        exponent = Fraction(exponent)
        if abs(exponent.numerator)>MAX_EXPONENT or exponent.denominator>8:
            raise ParseError("exponent outside permitted exact input bounds")
        if exponent.denominator != 1:
            if exponent.denominator == 2 and exponent.numerator == 1 and self.index == 1 and self.coefficient >= 0:
                return Number(1, self.coefficient, 2)
            if self.index == 1 and self.coefficient >= 0 and exponent > 0:
                # coefficient ** (p/q), only if exact rational or square root
                if exponent.denominator == 2:
                    powered = self.coefficient ** exponent.numerator
                    return Number(1, powered, 2)
            raise ParseError("unsupported fractional power")
        n = exponent.numerator
        if n < 0:
            inverse = self.power(Fraction(-n))
            return Number(1) / inverse
        if self.index == 1:
            return Number(self.coefficient ** n)
        if self.index == 2:
            result = Number(1)
            for _ in range(n):
                result = result * self
            return result
        if n % self.index == 0:
            return Number(self.coefficient ** n * self.radicand ** (n // self.index))
        raise ParseError("unsupported radical power")

    def as_float_sign(self):
        return self.coefficient


def _normalize(text: str) -> str:
    if not isinstance(text, str):
        raise ParseError("text required")
    if len(text) > MAX_INPUT:
        raise ParseError("submission too long")
    s = normalize("NFKC", text)
    replacements = {
        "−": "-", "–": "-", "—": "-", "﹣": "-",
        "×": "*", "·": "*", "÷": "/",
        "≤": "<=", "≦": "<=", "≥": ">=", "≧": ">=",
        "＜": "<", "＞": ">",
        "，": ",", "；": ";", "、": ",",
        "（": "(", "）": ")", "［": "[", "］": "]",
        "｛": "{", "｝": "}",
        "∞": "inf",
        "√": "sqrt",
        "∪": " union ",
        "或": " or ",
        "且": " and ",
    }
    for old, new in replacements.items():
        s = s.replace(old, new)
    s = s.replace(r"\left", "").replace(r"\right", "")
    s = s.replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")
    s = s.replace(r"\cdot", "*").replace(r"\times", "*").replace(r"\div", "/")
    s = s.replace(r"\leqslant", "<=").replace(r"\geqslant", ">=")
    s = s.replace(r"\leq", "<=").replace(r"\geq", ">=")
    s = s.replace(r"\le", "<=").replace(r"\ge", ">=")
    s = s.replace(r"\lt", "<").replace(r"\gt", ">")
    s = s.replace(r"\infty", "inf")
    s = s.replace(r"\cup", " union ")
    s = s.replace(r"\text{或}", " or ").replace(r"\text{且}", " and ")
    s = s.replace(r"\,", " ").replace(r"\;", " ").replace(r"\!", "").replace(r"\ ", " ")
    s = s.replace(r"\quad", " ").replace(r"\qquad", " ")
    s = s.replace("$", "").replace(r"\(", "").replace(r"\)", "").replace(r"\[", "").replace(r"\]", "")
    s = s.replace(r"\{", "{").replace(r"\}", "}")
    s = re.sub(r"\\sqrt\s*\[\s*(\d+)\s*\]", r"root\1", s)
    s = re.sub(r"\\sqrt\s*\[\s*\]", lambda _: r"\sqrt", s)
    s = s.replace(r"\sqrt", "sqrt")
    s = re.sub(r"\\frac\s*", "frac", s)
    s = re.sub(r"\\[a-zA-Z]+", lambda m: _reject_command(m.group(0)), s)
    s = s.replace("\\", "")
    # unicode superscripts
    supers = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺", "0123456789-+")
    s = re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺]+", lambda m: "^(" + m.group(0).translate(supers) + ")", s)
    s = s.replace("√", "sqrt")
    return s.strip()


def _reject_command(command):
    raise ParseError(f"unsupported command {command}")


class Parser:
    def __init__(self, text: str):
        self.s = _normalize(text)
        self.i = 0
        self.depth = 0
        self.steps = MAX_STEPS

    def peek(self):
        while self.i < len(self.s) and self.s[self.i].isspace():
            self.i += 1
        return self.s[self.i] if self.i < len(self.s) else ""

    def eat(self, token):
        if self.s.startswith(token, self.i if not self.peek() else self.i):
            self.peek()
            if self.s.startswith(token, self.i):
                self.i += len(token)
                return True
        return False

    def expr(self):
        self.depth += 1
        if self.depth > MAX_DEPTH:
            raise ParseError("expression too deep")
        value = self.term()
        while True:
            if self.eat("+"):
                value = value + self.term()
            elif self.eat("-"):
                value = value - self.term()
            else:
                break
        self.depth -= 1
        return value

    def term(self):
        value = self.unary()
        while True:
            ch = self.peek()
            if ch == "*":
                self.i += 1
                value = value * self.unary()
            elif ch == "/":
                self.i += 1
                value = value / self.unary()
            elif self._implicit_start(ch):
                value = value * self.unary()
            else:
                break
        return value

    def _implicit_start(self, ch):
        if not ch:
            return False
        if ch in "([" or ch == "s" and self.s.startswith("sqrt", self.i) or self.s.startswith("root", self.i):
            return True
        if self.s.startswith("frac", self.i):
            return True
        return False

    def unary(self):
        self.steps -= 1
        if self.steps < 0:
            raise ParseError("expression operation budget exceeded")
        if self.eat("+"):
            return self.unary()
        if self.eat("-"):
            return -self.unary()
        return self.power()

    def power(self):
        base = self.atom()
        if self.eat("^"):
            self.peek()
            if self.peek() == "{":
                exponent = self.group("{", "}")
            elif self.peek() == "(":
                exponent = self.group("(", ")")
            else:
                exponent = self.unary()
            if not exponent.rational:
                raise ParseError("exponent must be rational")
            return base.power(exponent.coefficient)
        return base

    def group(self, left, right):
        if not self.eat(left):
            raise ParseError("group expected")
        value = self.expr()
        if not self.eat(right):
            raise ParseError("unclosed group")
        return value

    def braced_or_atom(self):
        self.peek()
        if self.peek() == "{":
            return self.group("{", "}")
        return self.unary()

    def atom(self):
        self.peek()
        if self.s.startswith("frac", self.i):
            self.i += 4
            numerator = self.braced_or_atom()
            denominator = self.braced_or_atom()
            return numerator / denominator
        if self.s.startswith("sqrt", self.i):
            self.i += 4
            inside = self.braced_or_atom()
            if not inside.rational or inside.coefficient < 0:
                raise ParseError("unsupported square root")
            return Number(1, inside.coefficient, 2)
        match = re.match(r"root(\d+)", self.s[self.i:])
        if match:
            index = int(match.group(1))
            self.i += len(match.group(0))
            inside = self.braced_or_atom()
            if not inside.rational:
                raise ParseError("unsupported root")
            return Number(1, inside.coefficient, index)
        ch = self.peek()
        if ch == "(":
            return self.group("(", ")")
        if ch == "{":
            return self.group("{", "}")
        match = re.match(r"(?:\d+(?:\.\d*)?|\.\d+)", self.s[self.i:])
        if match:
            self.i += len(match.group(0))
            if len(match.group(0)) > 20:
                raise ParseError("numeric literal is too long")
            return Number(Fraction(match.group(0)))
        raise ParseError(f"unexpected input near {self.s[self.i:self.i + 12]!r}")

    def parse_number(self):
        value = self.expr()
        if self.peek():
            raise ParseError("trailing input")
        return value


def parse_number(text: str) -> Number:
    return Parser(str(text)).parse_number()


def _strip_assignment(text: str, variables=("x", "t", "a")) -> str:
    s = str(text).strip()
    plain = _normalize(s)
    match = re.match(rf"^(?:{'|'.join(variables)})\s*=\s*(.+)$", plain)
    if match and not re.search(r"[<>]", match.group(1)):
        return match.group(1)
    return s


def _split_top(text: str, separators) -> list[str]:
    parts = []
    depth = 0
    current = []
    i = 0
    while i < len(text):
        ch = text[i]
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        matched = None
        if depth == 0:
            for sep in separators:
                if text.startswith(sep, i):
                    matched = sep
                    break
        if matched:
            parts.append("".join(current))
            current = []
            i += len(matched)
            continue
        current.append(ch)
        i += 1
    parts.append("".join(current))
    return parts


def parse_root_set(text) -> list[Number]:
    if isinstance(text, (list, tuple)):
        items = [str(item) for item in text]
    else:
        s = _normalize(str(text))
        s = re.sub(r"^(?:x|t)\s*(?:=|∈|in)\s*", "", s)
        if s.startswith("{") and s.endswith("}"):
            s = s[1:-1]
        s = re.sub(r"\b(?:x|t)\s*=\s*", "", s)
        if re.search(r"\bor\b", s):
            items = _split_top(s, [" or "])
        elif ";" in s:
            items = _split_top(s, [";"])
        else:
            items = _split_top(s, [","])
    values = []
    for item in items:
        item = item.strip()
        item = re.sub(r"^(?:x|t)\s*=\s*", "", item)
        if not item:
            raise ParseError("empty root")
        values.append(parse_number(item))
    return values


def root_set_equal(submitted, expected: list[str]) -> bool:
    got = parse_root_set(submitted)
    want = [parse_number(item) for item in expected]
    if len(got) != len(want):
        return False
    for i, value in enumerate(got):
        if any(value == previous for previous in got[:i]):
            return False
    return all(any(value == target for value in got) for target in want)


NEG_INF = None
POS_INF = None


def _endpoint(text: str, infinity_side: str):
    s = text.strip()
    if s in {"inf", "+inf"}:
        if infinity_side != "right":
            raise ParseError("positive infinity on the left")
        return None
    if s == "-inf":
        if infinity_side != "left":
            raise ParseError("negative infinity on the right")
        return None
    value = parse_number(s)
    if not value.rational:
        # compare radicals by numeric approximation only if exact ordering unavailable
        pass
    return value


def _num_cmp(a: Number, b: Number) -> int:
    if a.rational and b.rational:
        return (a.coefficient > b.coefficient) - (a.coefficient < b.coefficient)
    fa = _approx(a)
    fb = _approx(b)
    if abs(fa - fb) < 1e-12 and a == b:
        return 0
    return (fa > fb) - (fa < fb)


def _approx(value: Number) -> float:
    return float(value.coefficient) * float(value.radicand) ** (1 / value.index)


def _interval_from_brackets(text: str):
    s = text.strip()
    if len(s) < 5 or s[0] not in "([" or s[-1] not in ")]":
        return None
    inner = s[1:-1]
    parts = _split_top(inner, [","])
    if len(parts) != 2:
        return None
    left = _endpoint(parts[0], "left")
    right = _endpoint(parts[1], "right")
    left_closed = s[0] == "[" and left is not None
    right_closed = s[-1] == "]" and right is not None
    if left is not None and right is not None and _num_cmp(left, right) > 0:
        raise ParseError("reversed interval")
    return (left, left_closed, right, right_closed)


_REL = re.compile(r"(<=|>=|<|>)")


def _relations_to_interval(text: str, variable: str):
    s = text.strip()
    s = re.sub(r"\s+", "", s)
    if not _REL.search(s):
        return None
    tokens = [token for token in _REL.split(s) if token != ""]
    # tokens alternate operand, relation, operand...
    if len(tokens) < 3 or len(tokens) % 2 == 0:
        raise ParseError("malformed relation")
    operands = tokens[0::2]
    relations = tokens[1::2]
    low = None
    high = None
    low_closed = False
    high_closed = False
    found_variable = False

    def operand_value(token):
        nonlocal found_variable
        if token == variable:
            found_variable = True
            return "var"
        return parse_number(token)

    parsed = [operand_value(token) for token in operands]
    if not found_variable:
        raise ParseError("relation variable missing")
    for index, relation in enumerate(relations):
        left, right = parsed[index], parsed[index + 1]
        if left == "var" and right == "var":
            raise ParseError("variable on both sides")
        if left == "var":
            bound = right
            if relation in ("<", "<="):
                high, high_closed = bound, relation == "<="
            else:
                low, low_closed = bound, relation == ">="
        elif right == "var":
            bound = left
            # left < var means var > left
            if relation in ("<", "<="):
                low, low_closed = bound, relation == "<="
            else:
                high, high_closed = bound, relation == ">="
        else:
            raise ParseError("relation does not constrain the variable")
    if low is not None and high is not None and _num_cmp(low, high) > 0:
        raise ParseError("empty relation")
    return (low, low_closed if low is not None else False, high, high_closed if high is not None else False)


def parse_solution_set(text, variable="x"):
    if isinstance(text, (list, tuple)):
        text = " or ".join(str(item) for item in text)
    s = _normalize(str(text))
    s = s.replace("∈", " in ")
    s = re.sub(rf"\b{variable}\s+in\s+", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    if not s:
        raise ParseError("empty solution")
    pieces = []
    for union_piece in _split_top(s, [" union ", " or "]):
        union_piece = union_piece.strip().strip(",")
        if not union_piece:
            raise ParseError("empty union part")
        interval = _interval_from_brackets(union_piece)
        if interval is None:
            interval = _relations_to_interval(union_piece, variable)
        if interval is None:
            raise ParseError("solution set is not an inequality or interval")
        pieces.append(interval)
    return _canonical_intervals(pieces)


def _canonical_intervals(intervals):
    normalized = []
    for low, lc, high, hc in intervals:
        if low is not None and high is not None:
            cmp = _num_cmp(low, high)
            if cmp > 0 or (cmp == 0 and not (lc and hc)):
                continue
        normalized.append((low, bool(lc) and low is not None, high, bool(hc) and high is not None))
    normalized.sort(key=lambda item: float("-inf") if item[0] is None else _approx(item[0]))
    merged = []
    for item in normalized:
        if not merged:
            merged.append(item)
            continue
        prev = merged[-1]
        if prev[2] is None:
            continue
        touches = item[0] is not None and (
            _num_cmp(item[0], prev[2]) < 0 or (_num_cmp(item[0], prev[2]) == 0 and (prev[3] or item[1]))
        )
        if touches:
            if item[2] is None or _num_cmp(item[2], prev[2]) > 0:
                end, end_closed = item[2], item[3]
            elif _num_cmp(item[2], prev[2]) == 0:
                end, end_closed = prev[2], prev[3] or item[3]
            else:
                end, end_closed = prev[2], prev[3]
            merged[-1] = (prev[0], prev[1], end, end_closed)
        else:
            merged.append(item)
    return tuple(
        (
            None if low is None else low.key(),
            lc,
            None if high is None else high.key(),
            hc,
        )
        for low, lc, high, hc in merged
    )


def solution_set_equal(submitted, expected: str, variable="x") -> bool:
    return parse_solution_set(submitted, variable) == parse_solution_set(expected, variable)


def parse_ordering(text) -> tuple[str, ...]:
    if isinstance(text, (list, tuple)):
        text = ">".join(str(item) for item in text)
    s = _normalize(str(text))
    s = re.sub(r"\s+", "", s)
    if not s:
        raise ParseError("empty ordering")
    tokens = re.split(r"(<=|>=|<|>)", s)
    names = tokens[0::2]
    relations = tokens[1::2]
    if len(names) < 2 or any(not re.fullmatch(r"[a-z]", name) for name in names):
        raise ParseError("ordering must compare single-letter quantities")
    if len(set(names)) != len(names):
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
    if isinstance(value,(list,tuple,set)):
        raw=[normalize("NFKC",str(item)).strip() for item in value]
    else:
        text=normalize("NFKC",str(value)).strip()
        if not text:
            return []
        token=r"(?:\([1-5A-Ea-e]\)|[1-5A-Ea-e])"
        sep=r"[\s,;、，和與及]+"
        full=rf"{token}(?:(?:{sep}{token})|(?<=\))\([1-5A-Ea-e]\))*"
        if not re.fullmatch(full,text):
            return []
        raw=re.findall(token,text)
    tokens=[]
    for item in raw:
        if not re.fullmatch(r"(?:\([1-5A-Ea-e]\)|[1-5A-Ea-e])",item):
            return []
        token=item.strip("()").upper()
        tokens.append(str("ABCDE".index(token)+1) if token in "ABCDE" else token)
    return tokens

def single_choice_equal(submitted, expected: str) -> bool:
    tokens = _choice_tokens(submitted)
    return len(tokens) == 1 and tokens[0] == str(expected)


def multi_choice_equal(submitted, expected) -> bool:
    tokens = _choice_tokens(submitted)
    want = [str(item) for item in expected]
    if len(tokens) != len(set(tokens)):
        return False
    return sorted(tokens) == sorted(want)


def matching_equal(submitted, expected: list[str]) -> bool:
    if isinstance(submitted, dict):
        keys = list(submitted)
        # Mapping is accepted only when keys identify the four source functions in order
        # or use positional keys.
        positional = [submitted[key] for key in keys]
        if all(re.fullmatch(r"[1-4]", str(key)) for key in keys):
            submitted = [submitted[key] for key in sorted(keys, key=lambda key: int(key))]
        elif len(keys) == len(expected) and all(isinstance(v, str) for v in positional):
            order = []
            for key in keys:
                compact = re.sub(r"\s+", "", str(key))
                order.append(compact)
            functions = [
                "y=2^x",
                "y=(1/2)^x",
                "y=3^x",
                "y=(1/3)^x",
            ]
            normalized_keys = [key.replace("{", "").replace("}", "").replace("\\", "") for key in order]
            if all(any(fn.replace("(", "").replace(")", "") in key.replace("(", "").replace(")", "") for fn in functions) for key in normalized_keys):
                mapping = {}
                for key, value in submitted.items():
                    compact = re.sub(r"[\s{}\()]", "", str(key))
                    mapping[compact] = value
                sequence = []
                for fn in functions:
                    target = re.sub(r"[\s()]", "", fn)
                    match = [value for key, value in mapping.items() if key.endswith(target) or key == target]
                    if len(match) != 1:
                        return False
                    sequence.append(match[0])
                submitted = sequence
            else:
                return False
        else:
            return False
    if isinstance(submitted, (list, tuple)):
        tokens = [str(item) for item in submitted]
    else:
        text = normalize("NFKC", str(submitted)).strip()
        text = re.sub(r"(?:y\s*=\s*)?(?:\(\s*)?(?:1\s*/\s*[23]|[23])(?:\s*\))?\s*\^\s*(?:\{\s*x\s*\}|x)\s*(?:→|->|=>|:|：|=|-)\s*", "", text)
        tokens = [part for part in re.split(r"[\s,;、，>→]+", text) if part]
    cleaned = []
    for token in tokens:
        token = token.strip()
        token = re.sub(r"\(\s*x\s*\)", "", token)
        token = token.strip().lower()
        cleaned.append(token)
    return cleaned == [item.lower() for item in expected]


def true_false_equal(submitted, expected: str) -> bool:
    text = normalize("NFKC", str(submitted)).strip()
    truth = {"○", "O", "o", "〇", "◯", "對", "正確", "是", "TRUE", "T", "A"}
    false = {"×", "X", "x", "╳", "✕", "✖", "錯", "錯誤", "否", "FALSE", "F", "B"}
    upper = text.upper()
    if expected in {"○", "true", "A"}:
        return text in truth or upper in truth
    return text in false or upper in false


def parse_exponential_function(text: str, variable_name="x"):
    """Parse c * base ** (linear exponent) into (base, slope) with coefficient 1."""
    s = _normalize(str(text))
    s = re.sub(r"\s+", "", s)
    s = re.sub(r"^f\(x\)=", "", s)
    s = re.sub(r"^y=", "", s)
    s = s.replace("{", "(").replace("}", ")")
    # Remove outer parentheses around a base only when followed by power.
    match = re.fullmatch(r"(.+)\^(.+)", s)
    if not match:
        raise ParseError("exponential expression required")
    base_text, exponent_text = match.group(1), match.group(2)
    if base_text.startswith("(") and base_text.endswith(")"):
        base_text = base_text[1:-1]
    if exponent_text.startswith("(") and exponent_text.endswith(")"):
        exponent_text = exponent_text[1:-1]
    base = parse_number(base_text)
    if not base.rational or base.coefficient <= 0 or base.coefficient == 1:
        raise ParseError("invalid base")
    exponent_text = exponent_text.replace("*", "")
    exponent_text = re.sub(r"frac\(?(\d+)\)?\(?(\d+)\)?", r"(\1/\2)", exponent_text)
    exponent_text = re.sub(r"\((\d+(?:/\d+)?)\)", r"\1", exponent_text)
    linear = re.fullmatch(
        rf"([+-]?)(?:(\d+(?:/\d+)?)|(?:(\d+(?:/\d+)?))?({re.escape(variable_name)}))(?:/(\d+))?",
        exponent_text,
    )
    if not linear:
        # Nested powers such as (2^3)^x keep the same exponential function.
        nested = re.fullmatch(r"(.+)\^(.+)", base_text)
        if nested and exponent_text in {variable_name, "-" + variable_name, "+" + variable_name}:
            inner_base = parse_number(nested.group(1).strip("()"))
            inner_power = parse_number(nested.group(2).strip("()"))
            if not inner_base.rational or not inner_power.rational or inner_base.coefficient <= 0:
                raise ParseError("invalid base")
            if inner_power.coefficient.denominator != 1 and inner_base.coefficient.denominator != 1:
                pass
            try:
                value = Fraction(inner_base.coefficient) ** inner_power.coefficient
            except (ZeroDivisionError, ValueError, OverflowError, TypeError):
                raise ParseError("invalid base")
            if not isinstance(value, Fraction):
                raise ParseError("invalid base")
            if exponent_text.startswith("-"):
                value = 1 / value
            if value <= 0 or value == 1:
                raise ParseError("invalid base")
            return value
        raise ParseError("exponent must be linear in the variable")
    sign = -1 if linear.group(1) == "-" else 1
    if linear.group(2) is not None:
        raise ParseError("exponent must depend on the variable")
    coefficient = Fraction(1)
    if linear.group(3):
        coefficient = Fraction(linear.group(3))
    if linear.group(5):
        coefficient /= int(linear.group(5))
    coefficient *= sign
    if coefficient == 0:
        raise ParseError("constant exponent")
    base_value = Fraction(base.coefficient)
    # base ** (k x) = (base ** k) ** x. Require a positive base other than 1
    # so the expression is defined for every real x and is exponential.
    if base_value <= 0 or base_value == 1:
        raise ParseError("invalid base")
    if coefficient.denominator == 1:
        effective = base_value ** coefficient.numerator
    else:
        root = _integer_root(base_value, coefficient.denominator)
        if root is None:
            from sympy import Rational, Pow, simplify
            effective = simplify(Pow(Rational(base_value.numerator, base_value.denominator), coefficient))
        else:
            effective = root ** coefficient.numerator
    if effective == 1:
        raise ParseError("constant function")
    return effective


def _integer_root(value: Fraction, index: int):
    if index == 1:
        return value
    num = _nth_root_int(value.numerator, index)
    den = _nth_root_int(value.denominator, index)
    if num is None or den is None:
        return None
    return Fraction(num, den)


def _nth_root_int(value: int, index: int):
    if value < 0:
        return None
    guess = round(value ** (1 / index))
    for candidate in range(max(0, guess - 2), guess + 3):
        if candidate ** index == value:
            return candidate
    return None


def exponential_function_equal(submitted, expected_base: str) -> bool:
    from sympy import simplify, sympify
    actual = parse_exponential_function(submitted)
    try:
        expected = Fraction(expected_base)
    except (ValueError, TypeError, ZeroDivisionError):
        expected = sympify(str(expected_base))
    try:
        return bool(simplify(sympify(actual) - sympify(expected)) == 0)
    except (TypeError, ValueError):
        return actual == expected


def scalar_equal(submitted, expected: str, *, unit=None) -> bool:
    text=normalize("NFKC",_strip_assignment(str(submitted).strip())).strip()
    suffix=re.search(r"(萬元|萬|元|年|天|小時|克|倍)$",text)
    scale=1
    if suffix:
        label=suffix.group(1)
        if unit=="money" and label in {"元","萬","萬元"}:
            scale=10000 if label.startswith("萬") else 1
        elif label!=unit:
            return False
        text=text[:suffix.start()].strip()
    if re.fullmatch(r"[+-]?\d{1,3}(?:,\d{3})+",text):
        text=text.replace(",","")
    target=str(expected)
    if re.fullmatch(r"[+-]?\d{1,3}(?:,\d{3})+",target):
        target=target.replace(",","")
    return parse_number(text)*Number(scale)==parse_number(target)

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
        return root_set_equal(submitted, list(expected))
    if kind == "solution_set":
        if part.get("strict_boundary") is not None:
            try:
                if scalar_equal(submitted,part["strict_boundary"],unit=part.get("unit")):
                    return True
            except ParseError:
                pass
        return solution_set_equal(submitted, expected, part.get("variable", "x"))
    if kind == "ordering":
        return ordering_equal(submitted, expected)
    if kind == "single_choice":
        if single_choice_equal(submitted, expected):
            return True
        equivalent = part.get("equivalent_values") or []
        return any(scalar_equal(submitted, value, unit=part.get("unit")) for value in equivalent)
    if kind == "multi_choice":
        return multi_choice_equal(submitted, expected)
    if kind == "ordered_matching":
        return matching_equal(submitted, list(expected))
    if kind == "true_false":
        return true_false_equal(submitted, expected)
    if kind == "exponential_function":
        return exponential_function_equal(submitted, expected)
    raise ParseError(f"unknown checker {kind}")


def grade_details(payload, submitted):
    parts = payload["answer_contract"]["parts"]
    if payload.get("grading_mode") == "manual_reference":
        return False, [{"key": part["key"], "label": part["label"], "correct": False, "reason": "manual_reference"} for part in parts]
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
        if value is None or (isinstance(value, str) and not value.strip()) or value in ([], (), {}):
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
