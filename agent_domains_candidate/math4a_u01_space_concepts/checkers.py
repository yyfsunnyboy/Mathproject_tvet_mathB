"""Grading for the Math4A unit 1 candidate."""
from __future__ import annotations

from fractions import Fraction
from math import isqrt
import re

MAX_INPUT_LENGTH = 64
MAX_DIGIT_RUN = 6
MAX_NESTING = 3
MAX_OPERATIONS = 8
MAX_TERMS = 4


def _clean(value):
    text = str(value).strip()
    text = text.replace(r"\(", "").replace(r"\)", "").replace("$", "")
    text = text.replace(r"\left", "").replace(r"\right", "")
    text = text.replace("　", "").replace(" ", "")
    text = text.replace("−", "-").replace("，", ",")
    return text


def _square_free(value):
    """Return (outside, inside) with value = outside**2 * inside."""
    if value < 0:
        raise ValueError("negative radicand")
    if value == 0:
        return 0, 1
    outside = 1
    inside = value
    factor = 2
    while factor * factor <= inside:
        while inside % (factor * factor) == 0:
            inside //= factor * factor
            outside *= factor
        factor += 1
    return outside, inside


class _Radical:
    """Exact value sum of coefficient * sqrt(square-free integer)."""

    def __init__(self, terms=None):
        self.terms = {}
        for radicand, coefficient in (terms or {}).items():
            self._add(radicand, coefficient)

    def _add(self, radicand, coefficient):
        if coefficient == 0:
            return
        total = self.terms.get(radicand, Fraction(0)) + coefficient
        if total == 0:
            self.terms.pop(radicand, None)
        else:
            self.terms[radicand] = total
        if len(self.terms) > MAX_TERMS:
            raise ValueError("too many radical terms")

    @classmethod
    def rational(cls, value):
        return cls({1: Fraction(value)})

    @classmethod
    def root(cls, radicand):
        if radicand.denominator != 1:
            # sqrt(p/q) = sqrt(p*q) / q
            numerator = radicand.numerator * radicand.denominator
            outside, inside = _square_free(numerator)
            return cls({inside: Fraction(outside, radicand.denominator)})
        outside, inside = _square_free(radicand.numerator)
        if radicand == 0:
            return cls()
        return cls({inside: Fraction(outside)})

    def __add__(self, other):
        result = _Radical(self.terms)
        for radicand, coefficient in other.terms.items():
            result._add(radicand, coefficient)
        return result

    def __neg__(self):
        return _Radical({radicand: -coefficient for radicand, coefficient in self.terms.items()})

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        result = _Radical()
        for left, left_coefficient in self.terms.items():
            for right, right_coefficient in other.terms.items():
                product = left * right
                outside, inside = _square_free(product)
                result._add(inside, left_coefficient * right_coefficient * outside)
        return result

    def inverse(self):
        if not self.terms:
            raise ValueError("division by zero")
        if len(self.terms) == 1:
            radicand, coefficient = next(iter(self.terms.items()))
            return _Radical({radicand: Fraction(1) / (coefficient * radicand)})
        if len(self.terms) == 2 and 1 in self.terms:
            # Rationalize a + b*sqrt(n).
            rational = self.terms[1]
            radicand = next(key for key in self.terms if key != 1)
            coefficient = self.terms[radicand]
            denominator = rational * rational - coefficient * coefficient * radicand
            if denominator == 0:
                raise ValueError("division by zero")
            conjugate = _Radical({1: rational, radicand: -coefficient})
            return conjugate * _Radical({1: Fraction(1) / denominator})
        raise ValueError("unsupported denominator")

    def __truediv__(self, other):
        return self * other.inverse()

    def __eq__(self, other):
        return isinstance(other, _Radical) and self.terms == other.terms


class _BoundedParser:
    """Fixed grammar for nonnegative and signed radical arithmetic.

    expression := term (("+" | "-") term)*
    term       := factor (("*" | "/" | implicit) factor)*
    factor     := ("+" | "-") factor | primary
    primary    := number | radical | fraction | "(" expression ")"
    Powers are rejected. Only a trailing degree marker is accepted.
    """

    def __init__(self, text):
        self.text = text
        self.index = 0
        self.operations = 0
        self.depth = 0
        self.radical_depth = 0

    def parse(self):
        value = self._expression()
        if self.index != len(self.text):
            raise ValueError("trailing input")
        return value

    def _peek(self):
        return self.text[self.index] if self.index < len(self.text) else ""

    def _count(self):
        self.operations += 1
        if self.operations > MAX_OPERATIONS:
            raise ValueError("too many operations")

    def _expression(self):
        value = self._term()
        while self._peek() in {"+", "-"} and self._peek():
            operator = self._peek()
            self.index += 1
            self._count()
            right = self._term()
            value = value + right if operator == "+" else value - right
        return value

    def _starts_primary(self):
        char = self._peek()
        return char.isdigit() or char == "." or char == "(" or self.text.startswith(("sqrt", "\\frac", "\\dfrac", "\\tfrac"), self.index)

    def _term(self):
        value = self._factor()
        while True:
            char = self._peek()
            if char in {"*", "/"}:
                self.index += 1
                self._count()
                right = self._factor()
                value = value * right if char == "*" else value / right
            elif self._starts_primary():
                self._count()
                value = value * self._factor()
            else:
                return value

    def _factor(self):
        if self._peek() in {"+", "-"} and self._peek():
            sign = self._peek()
            self.index += 1
            self._count()
            value = self._factor()
            return value if sign == "+" else -value
        return self._primary()

    def _number(self):
        match = re.match(r"(?:\d+(?:\.\d*)?|\.\d+)", self.text[self.index:])
        if not match:
            raise ValueError("expected number")
        token = match.group(0)
        digits = token.replace(".", "")
        if len(digits) > MAX_DIGIT_RUN:
            raise ValueError("too many digits")
        self.index += len(token)
        return _Radical.rational(Fraction(token))

    def _group(self, opening, closing):
        if not self.text.startswith(opening, self.index):
            raise ValueError("expected group")
        self.index += len(opening)
        self.depth += 1
        if self.depth > MAX_NESTING:
            raise ValueError("nesting too deep")
        value = self._expression()
        if not self.text.startswith(closing, self.index):
            raise ValueError("unclosed group")
        self.index += len(closing)
        self.depth -= 1
        return value

    def _primary(self):
        if self._peek() == "^":
            raise ValueError("powers are not accepted")
        if self.text.startswith("sqrt", self.index):
            if self.radical_depth:
                raise ValueError("nested radical")
            self.index += 4
            self._count()
            self.radical_depth += 1
            try:
                if self._peek() == "{":
                    radicand = self._group("{", "}")
                elif self._peek() == "(":
                    radicand = self._group("(", ")")
                else:
                    radicand = self._number()
            finally:
                self.radical_depth -= 1
            if set(radicand.terms) - {1}:
                raise ValueError("nested radical")
            value = radicand.terms.get(1, Fraction(0))
            if value < 0:
                raise ValueError("negative radicand")
            return _Radical.root(value)
        for command in ("\\frac", "\\dfrac", "\\tfrac"):
            if self.text.startswith(command, self.index):
                self.index += len(command)
                self._count()
                numerator = self._group("{", "}")
                denominator = self._group("{", "}")
                return numerator / denominator
        if self._peek() == "(":
            return self._group("(", ")")
        if self._peek().isdigit() or self._peek() == ".":
            return self._number()
        raise ValueError("unsupported token")


def _normalize_number(value):
    if isinstance(value, bool) or not isinstance(value, (str, int, float, Fraction)):
        raise ValueError("unsupported answer type")
    if isinstance(value, (int, float, Fraction)):
        text = str(value)
    else:
        text = value
    if len(text) > MAX_INPUT_LENGTH:
        raise ValueError("input too long")
    text = _clean(text)
    text = text.replace("√", r"\sqrt")
    text = text.replace(r"\sqrt[]", r"\sqrt")
    text = re.sub(r"\\sqrt\s*\[\s*\]", r"\\sqrt", text)
    if r"\sqrt[" in text:
        raise ValueError("only square roots are accepted")
    text = text.replace(r"\sqrt", "sqrt")
    text = text.replace(r"\cdot", "*").replace(r"\times", "*").replace("×", "*").replace("÷", "/")
    for suffix in (r"^{\circ}", r"^\circ", "°", "度"):
        if text.endswith(suffix):
            text = text[: -len(suffix)]
            break
    if "^" in text:
        raise ValueError("powers are not accepted")
    if not text or not re.fullmatch(r"[0-9A-Za-z{}()+\-*/.\\]+", text):
        raise ValueError("unsupported characters")
    if any(len(run) > MAX_DIGIT_RUN for run in re.findall(r"\d+", text)):
        raise ValueError("too many digits")
    return text


def parse_number(value):
    return _BoundedParser(_normalize_number(value)).parse()


def check_number(response, expected):
    try:
        return parse_number(response) == parse_number(expected)
    except (ValueError, TypeError, ZeroDivisionError, OverflowError):
        return False


def check_true_false(response, expected):
    text = _clean(response).upper()
    if text in {"○", "〇", "◯", "O", "對", "正確", "TRUE", "T", "✓"}:
        return expected == "○"
    if text in {"×", "╳", "✕", "✖", "X", "錯", "錯誤", "FALSE", "F", "✗"}:
        return expected == "×"
    return False


def check_yes_no(response, expected):
    text = _clean(response)
    if text in {"是", "垂直", "YES", "Yes", "yes"}:
        return expected == "是"
    if text in {"否", "不垂直", "不是", "NO", "No", "no"}:
        return expected == "否"
    return False


def _choice_tokens(response):
    if isinstance(response, (list, tuple, set)):
        raw = [str(item) for item in response]
    else:
        raw = re.findall(r"[1-9]|[①②③④⑤]", str(response))
        remainder = re.sub(r"[1-9①②③④⑤()（）,，、;；和及與\s]", "", str(response))
        if remainder:
            return None
    circled = {"①": "1", "②": "2", "③": "3", "④": "4", "⑤": "5"}
    return [circled.get(item.strip(), item.strip().strip("()（）")) for item in raw]


def check_choice(response, expected, multiple):
    tokens = _choice_tokens(response)
    if not tokens:
        return False
    targets = [str(item) for item in expected] if isinstance(expected, list) else [str(expected)]
    if len(tokens) != len(set(tokens)):
        return False
    if not multiple and len(tokens) != 1:
        return False
    return set(tokens) == set(targets) and len(tokens) == len(targets)


_SEGMENT_TOKEN = re.compile(
    r"(?:直線|線段|邊)?(?:\\overline\{([A-Za-z]{2})\}|\\overline\s*([A-Za-z]{2})|([A-Za-z]{2}))"
)
_SEGMENT_SEPARATOR = re.compile(r"(?:[,，、;；]|和|及|與|\s)+")


def _segment_token(piece):
    text = str(piece).strip()
    if not text or len(text) > 32:
        return None
    match = _SEGMENT_TOKEN.fullmatch(text)
    if not match:
        return None
    token = next(group for group in match.groups() if group)
    if token[0].upper() == token[1].upper():
        return None
    return "".join(sorted(token.upper()))


def _segments(response):
    if isinstance(response, (list, tuple)):
        if len(response) > 12:
            return None
        pieces = list(response)
        if any(not isinstance(item, str) for item in pieces):
            return None
    else:
        if not isinstance(response, str) or len(response) > 240:
            return None
        text = response.strip()
        text = text.replace(r"\(", "").replace(r"\)", "")
        if text.startswith(r"\{") or text.endswith(r"\}"):
            if not (text.startswith(r"\{") and text.endswith(r"\}")):
                return None
            text = text[2:-2].strip()
        elif text.startswith("{") or text.endswith("}"):
            if not (text.startswith("{") and text.endswith("}")):
                return None
            text = text[1:-1].strip()
        if not text:
            return None
        pieces = []
        position = 0
        while position < len(text):
            separator = _SEGMENT_SEPARATOR.match(text, position)
            if separator:
                if not pieces:
                    return None
                marks = re.findall(r"[,，、;；]|和|及|與", separator.group(0))
                if len(marks) > 1:
                    return None
                position = separator.end()
                if position == len(text):
                    return None
                continue
            token = _SEGMENT_TOKEN.match(text, position)
            if not token:
                return None
            end = token.end()
            # A following character must be a separator, otherwise the token is incomplete.
            if end < len(text) and not _SEGMENT_SEPARATOR.match(text, end):
                return None
            pieces.append(token.group(0))
            position = end
    result = []
    for piece in pieces:
        token = _segment_token(piece)
        if token is None:
            return None
        result.append(token)
    return result


def check_segment_set(response, expected):
    values = _segments(response)
    if not values or len(values) != len(set(values)):
        return False
    targets = {"".join(sorted(item.upper())) for item in expected}
    return len(values) == len(targets) and set(values) == targets


def _blank(value):
    return value is None or value == [] or value == {} or (isinstance(value, str) and not value.strip())


def grade_details(question, response):
    if question.get("graded") is False or question.get("auto_graded") is False:
        return None, []
    parts = [part for part in (question.get("answer_contract") or {}).get("parts", []) if part.get("scored", True)]
    if isinstance(response, dict):
        submitted = dict(response)
    elif len(parts) == 1 and isinstance(response, (str, list, tuple)):
        submitted = {parts[0]["key"]: response}
    else:
        submitted = {}
    expected_keys = {part["key"] for part in parts}
    details = []
    for part in parts:
        key = part["key"]
        value = submitted.get(key)
        checker = part["checker"]
        reason = "incorrect"
        if _blank(value):
            reason = "missing_part"
        elif checker in {"number", "radical", "degree"} and check_number(value, part["answer"]):
            reason = "correct"
        elif checker == "true_false" and check_true_false(value, part["answer"]):
            reason = "correct"
        elif checker == "yes_no" and check_yes_no(value, part["answer"]):
            reason = "correct"
        elif checker in {"single_choice", "multi_choice"} and check_choice(value, part["answer"], checker == "multi_choice"):
            reason = "correct"
        elif checker == "segment_set" and check_segment_set(value, part["answer"]):
            reason = "correct"
        details.append({"key": key, "label": part["label"], "correct": reason == "correct", "reason": reason})
    extra = set(submitted) - expected_keys
    correct = bool(details) and not extra and all(item["correct"] for item in details)
    return correct, details
