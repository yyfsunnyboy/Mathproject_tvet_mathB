"""Bounded exact checker for the Unit 6 logarithm candidate.

Submissions are parsed by a small recursive-descent grammar. This module does
not call eval, exec, sympify, or any general expression evaluator.
"""
from __future__ import annotations

import re
from fractions import Fraction
from unicodedata import normalize

from . import domain

MAX_INPUT = 400
MAX_DEPTH = 16
MAX_STEPS = 160
MAX_BITS = 160
MAX_POWER = 40
# At most about 500 odd trial divisors per numerator/denominator.
MAX_LOG_FACTOR = 1_000_000
_COMMON_LOG_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31)

NATURAL = "e"


class ParseError(ValueError):
    pass


def _bounded(value: Fraction) -> Fraction:
    if max(abs(value.numerator).bit_length(), value.denominator.bit_length()) > MAX_BITS:
        raise ParseError("number outside permitted exact input bounds")
    return value


class Form:
    """A rational constant plus rational coefficients of logarithms of primes."""

    __slots__ = ("constant", "logs")

    def __init__(self, constant=0, logs=None):
        self.constant = _bounded(Fraction(constant))
        self.logs = {key: _bounded(Fraction(value)) for key, value in (logs or {}).items() if value}

    def is_constant(self) -> bool:
        return not self.logs

    def is_zero(self) -> bool:
        return self.constant == 0 and not self.logs

    def __neg__(self):
        return Form(-self.constant, {key: -value for key, value in self.logs.items()})

    def __add__(self, other):
        logs = dict(self.logs)
        for key, value in other.logs.items():
            logs[key] = logs.get(key, Fraction(0)) + value
        return Form(self.constant + other.constant, logs)

    def __sub__(self, other):
        return self + (-other)

    def scale(self, factor: Fraction):
        factor = Fraction(factor)
        return Form(self.constant * factor, {key: value * factor for key, value in self.logs.items()})

    def key(self):
        return (self.constant, tuple(sorted((str(key), value) for key, value in self.logs.items())))


class Value:
    """Quotient numerator / denominator of linear logarithm forms."""

    __slots__ = ("numerator", "denominator")

    def __init__(self, numerator: Form, denominator: Form | None = None):
        denominator = denominator if denominator is not None else Form(1)
        if denominator.is_zero():
            raise ParseError("division by zero")
        self.numerator = numerator
        self.denominator = denominator

    @classmethod
    def rational(cls, value):
        return cls(Form(value))

    def canonical(self):
        # Normalize sign and scale using the first nonzero coefficient.
        coefficients = [self.denominator.constant, *self.denominator.logs.values(),
                        self.numerator.constant, *self.numerator.logs.values()]
        pivot = next((item for item in coefficients if item), Fraction(1))
        if self.denominator.constant < 0 or (self.denominator.constant == 0 and pivot < 0):
            pivot = -abs(pivot)
        else:
            pivot = abs(pivot)
        top = self.numerator.scale(1 / pivot)
        bottom = self.denominator.scale(1 / pivot)
        return (top.key(), bottom.key())


def _form_factor(left: Form, right: Form):
    """Scale from right to left only when all exact coefficients agree."""
    if right.is_zero() or left.is_zero():
        return None
    if right.constant:
        scale = left.constant / right.constant
    else:
        key, coefficient = next(iter(right.logs.items()))
        scale = left.logs.get(key, Fraction(0)) / coefficient
    return scale if scale and left.key() == right.scale(scale).key() else None


def _proportional(left: Value, right: Value) -> bool:
    # left.n / left.d == right.n / right.d iff left.n * right.d == right.n * left.d.
    # Products of linear forms need not be linear, so compare by testing
    # proportionality of the pairs only when both denominators are constants,
    # or both quotients share a common direction.
    if left.denominator.is_constant() and right.denominator.is_constant():
        a = left.numerator.scale(1 / left.denominator.constant)
        b = right.numerator.scale(1 / right.denominator.constant)
        return a.key() == b.key()
    return _cross_equal(left, right)


def _mul_forms(a: Form, b: Form) -> dict:
    terms: dict[tuple, Fraction] = {}

    def add(key, value):
        terms[key] = terms.get(key, Fraction(0)) + value

    add((), a.constant * b.constant)
    for key, value in a.logs.items():
        add((("c", str(key)),), b.constant * value)
    for key, value in b.logs.items():
        add((("c", str(key)),), a.constant * value)
    for ka, va in a.logs.items():
        for kb, vb in b.logs.items():
            pair = tuple(sorted((str(ka), str(kb))))
            add((("p", pair),), va * vb)
    return {key: value for key, value in terms.items() if value}


def _cross_equal(left: Value, right: Value) -> bool:
    return _mul_forms(left.numerator, right.denominator) == _mul_forms(right.numerator, left.denominator)


def _normalize(text: str) -> str:
    if not isinstance(text, str):
        raise ParseError("text required")
    if len(text) > MAX_INPUT:
        raise ParseError("submission too long")
    s = normalize("NFKC", text)
    replacements = {
        "−": "-", "–": "-", "—": "-", "﹣": "-",
        "×": "*", "·": "*", "÷": "/",
        "（": "(", "）": ")",
        "，": ",",
        "√": "sqrt",
        "₀": "_0", "₁": "_1", "₂": "_2", "₃": "_3", "₄": "_4",
        "₅": "_5", "₆": "_6", "₇": "_7", "₈": "_8", "₉": "_9",
    }
    for old, new in replacements.items():
        s = s.replace(old, new)
    s = s.replace(r"\left", "").replace(r"\right", "")
    s = s.replace(r"\dfrac", r"\frac").replace(r"\tfrac", r"\frac")
    s = s.replace(r"\cdot", "*").replace(r"\times", "*").replace(r"\div", "/")
    s = s.replace(r"\,", " ").replace(r"\;", " ").replace(r"\!", "").replace(r"\ ", " ")
    s = s.replace(r"\quad", " ").replace(r"\qquad", " ")
    s = s.replace("$", "").replace(r"\(", "").replace(r"\)", "").replace(r"\[", "").replace(r"\]", "")
    s = re.sub(r"\\sqrt\s*\[\s*(\d+)\s*\]", r"root\1", s)
    s = re.sub(r"\\sqrt\s*\[\s*\]", lambda _: r"\sqrt", s)
    s = s.replace(r"\sqrt", "sqrt")
    s = s.replace(r"\log", "log").replace(r"\ln", "ln").replace(r"\lg", "log")
    s = re.sub(r"\\frac\s*", "frac", s)
    s = re.sub(r"\\[a-zA-Z]+", lambda match: _reject(match.group(0)), s)
    s = s.replace("\\", "")
    return s.strip()


def _reject(command):
    raise ParseError(f"unsupported command {command}")


def _student_log_vector(value: Fraction) -> dict[int | str, Fraction]:
    """Bound the work done by trial division on a submitted logarithm operand."""
    numerator, denominator = value.numerator, value.denominator
    if max(numerator, denominator) <= MAX_LOG_FACTOR:
        return domain.rational_log_vector(value)

    # Preserve ordinary powers of small bases even if the expanded integer
    # exceeds the residual limit. Both operands already obey MAX_BITS.
    vector = {}
    for sign, part in ((1, numerator), (-1, denominator)):
        for prime in _COMMON_LOG_PRIMES:
            while part % prime == 0:
                vector[prime] = vector.get(prime, Fraction(0)) + sign
                part //= prime
        if part > MAX_LOG_FACTOR:
            raise ParseError("logarithm operand outside permitted factorization bounds")
        if sign == 1:
            numerator = part
        else:
            denominator = part

    vector.update(domain.rational_log_vector(Fraction(numerator, denominator)))
    return vector


def _log_form(argument: Value, base: Value) -> Value:
    if not argument.denominator.is_constant() or not argument.numerator.is_constant():
        raise ParseError("logarithm argument must be a positive rational")
    if not base.denominator.is_constant() or not base.numerator.is_constant():
        raise ParseError("logarithm base must be a positive rational")
    arg = argument.numerator.constant / argument.denominator.constant
    base_value = base.numerator.constant / base.denominator.constant
    if arg <= 0:
        raise ParseError("logarithm argument must be positive")
    if base_value <= 0 or base_value == 1:
        raise ParseError("logarithm base must be positive and different from 1")
    return Value(Form(0, _student_log_vector(arg)), Form(0, _student_log_vector(base_value)))


def _natural_form(argument: Value) -> Value:
    if not argument.denominator.is_constant() or not argument.numerator.is_constant():
        raise ParseError("logarithm argument must be a positive rational")
    arg = argument.numerator.constant / argument.denominator.constant
    if arg <= 0:
        raise ParseError("logarithm argument must be positive")
    # ln(argument) / ln(e); denominator uses the formal symbol e.
    return Value(Form(0, _student_log_vector(arg)), Form(0, {NATURAL: Fraction(1)}))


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

    def startswith(self, token: str) -> bool:
        self.peek()
        return self.s.startswith(token, self.i)

    def eat(self, token: str) -> bool:
        if self.startswith(token):
            self.i += len(token)
            return True
        return False

    def budget(self):
        self.steps -= 1
        if self.steps < 0:
            raise ParseError("expression operation budget exceeded")

    def expr(self) -> Value:
        self.depth += 1
        if self.depth > MAX_DEPTH:
            raise ParseError("expression too deep")
        value = self.term()
        while True:
            if self.eat("+"):
                value = self._add(value, self.term())
            elif self.eat("-"):
                value = self._add(value, self._neg(self.term()))
            else:
                break
        self.depth -= 1
        return value

    def _neg(self, value: Value) -> Value:
        return Value(-value.numerator, value.denominator)

    def _add(self, left: Value, right: Value) -> Value:
        if left.denominator.is_constant() and right.denominator.is_constant():
            numerator = left.numerator.scale(right.denominator.constant) + right.numerator.scale(left.denominator.constant)
            return Value(numerator, Form(left.denominator.constant * right.denominator.constant))
        if right.denominator.is_constant() and right.numerator.is_constant():
            constant = right.numerator.constant / right.denominator.constant
            return Value(left.numerator + left.denominator.scale(constant), left.denominator)
        if left.denominator.is_constant() and left.numerator.is_constant():
            constant = left.numerator.constant / left.denominator.constant
            return Value(right.numerator + right.denominator.scale(constant), right.denominator)
        if left.denominator.key() == right.denominator.key():
            return Value(left.numerator + right.numerator, left.denominator)
        raise ParseError("unsupported sum of logarithmic quotients")

    def term(self) -> Value:
        value = self.unary()
        while True:
            if self.eat("*"):
                value = self._mul(value, self.unary())
            elif self.eat("/"):
                value = self._div(value, self.unary())
            elif self._implicit():
                value = self._mul(value, self.unary())
            else:
                break
        return value

    def _implicit(self) -> bool:
        ch = self.peek()
        if not ch:
            return False
        if ch == "(":
            return True
        return any(self.s.startswith(token, self.i) for token in ("frac", "sqrt", "root", "log", "ln"))

    def _mul(self, left: Value, right: Value) -> Value:
        if left.numerator.is_constant() and left.denominator.is_constant():
            factor = left.numerator.constant / left.denominator.constant
            return Value(right.numerator.scale(factor), right.denominator)
        if right.numerator.is_constant() and right.denominator.is_constant():
            factor = right.numerator.constant / right.denominator.constant
            return Value(left.numerator.scale(factor), left.denominator)
        # Cancel shared factors for exact reciprocal and telescoping log chains.
        left_factor = _form_factor(left.numerator, right.denominator)
        if left_factor is not None:
            return Value(right.numerator.scale(left_factor), left.denominator)
        right_factor = _form_factor(right.numerator, left.denominator)
        if right_factor is not None:
            return Value(left.numerator.scale(right_factor), right.denominator)
        raise ParseError("unsupported product of logarithms")

    def _div(self, left: Value, right: Value) -> Value:
        if right.numerator.is_zero():
            raise ParseError("division by zero")
        if right.numerator.is_constant() and right.denominator.is_constant():
            factor = right.denominator.constant / right.numerator.constant
            return Value(left.numerator.scale(factor), left.denominator)
        if left.numerator.is_constant() and left.denominator.is_constant():
            factor = left.numerator.constant / left.denominator.constant
            return Value(right.denominator.scale(factor), right.numerator)
        # quotient of two logarithmic forms
        if left.denominator.is_constant() and right.denominator.is_constant():
            numerator = left.numerator.scale(right.denominator.constant)
            denominator = right.numerator.scale(left.denominator.constant)
            return Value(numerator, denominator)
        if left.denominator.key() == right.denominator.key():
            return Value(left.numerator, right.numerator)
        raise ParseError("unsupported quotient")

    def unary(self) -> Value:
        self.budget()
        if self.eat("+"):
            return self.unary()
        if self.eat("-"):
            return self._neg(self.unary())
        return self.power()

    def power(self) -> Value:
        base = self.atom()
        if self.eat("^"):
            if self.startswith("{"):
                exponent = self.group("{", "}")
            elif self.startswith("("):
                exponent = self.group("(", ")")
            else:
                exponent = self.unary()
            if not (exponent.numerator.is_constant() and exponent.denominator.is_constant()):
                raise ParseError("exponent must be rational")
            power = exponent.numerator.constant / exponent.denominator.constant
            if not (base.numerator.is_constant() and base.denominator.is_constant()):
                raise ParseError("unsupported power of a logarithm")
            value = base.numerator.constant / base.denominator.constant
            if abs(power.numerator) > MAX_POWER or power.denominator > 8:
                raise ParseError("exponent outside permitted bounds")
            if power.denominator == 1:
                if value == 0 and power < 0:
                    raise ParseError("division by zero")
                return Value.rational(_bounded(value ** power.numerator))
            if power.denominator == 2 and value >= 0 and power.numerator == 1:
                # Keep square roots only when the result is rational.
                root = self._exact_sqrt(value)
                if root is not None:
                    return Value.rational(root)
            raise ParseError("unsupported fractional power")
        return base

    @staticmethod
    def _exact_sqrt(value: Fraction):
        from math import isqrt
        numerator = isqrt(value.numerator)
        denominator = isqrt(value.denominator)
        if numerator * numerator == value.numerator and denominator * denominator == value.denominator:
            return Fraction(numerator, denominator)
        return None

    def group(self, left: str, right: str) -> Value:
        if not self.eat(left):
            raise ParseError("group expected")
        value = self.expr()
        if not self.eat(right):
            raise ParseError("unclosed group")
        return value

    def braced_or_unary(self) -> Value:
        if self.startswith("{"):
            return self.group("{", "}")
        return self.unary()

    def argument(self) -> Value:
        if self.startswith("{") or self.startswith("("):
            return self.group(self.peek(), "}" if self.peek() == "{" else ")")
        # Unbraced argument is a number, fraction, or radical, without consuming a following product.
        if self.startswith("frac") or self.startswith("sqrt") or self.startswith("root"):
            return self.atom()
        return self.unary_number()

    def unary_number(self) -> Value:
        if self.eat("-"):
            return self._neg(self.unary_number())
        return self.power_number_only()

    def power_number_only(self) -> Value:
        return self.atom_number_or_group()

    def atom_number_or_group(self) -> Value:
        if self.startswith("("):
            return self.group("(", ")")
        if self.startswith("{"):
            return self.group("{", "}")
        match = re.match(r"(?:\d+(?:\.\d*)?|\.\d+)", self.s[self.i:])
        if not match:
            raise ParseError("logarithm argument expected")
        if len(match.group(0)) > 20:
            raise ParseError("numeric literal is too long")
        self.i += len(match.group(0))
        value = Value.rational(Fraction(match.group(0)))
        if self.eat("^"):
            if self.startswith("{"):
                exponent = self.group("{", "}")
            else:
                exponent = self.unary_number()
            if not (exponent.numerator.is_constant() and exponent.denominator.is_constant()):
                raise ParseError("exponent must be rational")
            power = exponent.numerator.constant / exponent.denominator.constant
            if power.denominator != 1 or abs(power.numerator) > MAX_POWER:
                raise ParseError("unsupported exponent")
            base = value.numerator.constant
            return Value.rational(_bounded(base ** power.numerator))
        return value

    def logarithm(self, natural: bool) -> Value:
        base = None
        if not natural and self.eat("_"):
            if self.startswith("{"):
                base = self.group("{", "}")
            else:
                base = self.atom_number_or_group()
        argument = self.argument()
        if natural:
            return _natural_form(argument)
        if base is None:
            base = Value.rational(10)
        return _log_form(argument, base)

    def atom(self) -> Value:
        self.peek()
        if self.startswith("log"):
            self.i += 3
            return self.logarithm(False)
        if self.startswith("ln"):
            self.i += 2
            return self.logarithm(True)
        if self.startswith("frac"):
            self.i += 4
            numerator = self.braced_or_unary()
            denominator = self.braced_or_unary()
            return self._div(numerator, denominator)
        if self.startswith("sqrt"):
            self.i += 4
            inside = self.braced_or_unary()
            if not (inside.numerator.is_constant() and inside.denominator.is_constant()):
                raise ParseError("unsupported square root")
            value = inside.numerator.constant / inside.denominator.constant
            root = self._exact_sqrt(value)
            if root is None:
                raise ParseError("irrational square root is unsupported in this answer")
            return Value.rational(root)
        match = re.match(r"root(\d+)", self.s[self.i:])
        if match:
            index = int(match.group(1))
            self.i += len(match.group(0))
            inside = self.braced_or_unary()
            if index != 2 or not (inside.numerator.is_constant() and inside.denominator.is_constant()):
                raise ParseError("unsupported root")
            root = self._exact_sqrt(inside.numerator.constant / inside.denominator.constant)
            if root is None:
                raise ParseError("irrational root is unsupported in this answer")
            return Value.rational(root)
        if self.peek() == "(":
            return self.group("(", ")")
        if self.peek() == "{":
            return self.group("{", "}")
        match = re.match(r"(?:\d+(?:\.\d*)?|\.\d+)", self.s[self.i:])
        if match:
            if len(match.group(0)) > 20:
                raise ParseError("numeric literal is too long")
            self.i += len(match.group(0))
            return Value.rational(Fraction(match.group(0)))
        raise ParseError("unexpected input")

    def parse(self) -> Value:
        if not self.s:
            raise ParseError("empty input")
        value = self.expr()
        if self.peek():
            raise ParseError("trailing input")
        return value


def parse_value(text: str) -> Value:
    return Parser(str(text)).parse()


def _strip_assignment(text: str) -> str:
    s = str(text).strip()
    plain = _normalize(s)
    match = re.match(r"^(?:x|k|t|y)\s*=\s*(.+)$", plain)
    if match and "=" not in match.group(1):
        return match.group(1)
    return s


def scalar_equal(submitted, expected: str, *, unit=None) -> bool:
    if not isinstance(submitted, str):
        if isinstance(submitted, (int, Fraction)) and not isinstance(submitted, bool):
            submitted = str(submitted)
        else:
            return False
    text = _strip_assignment(submitted)
    normalized = normalize("NFKC", text).strip()
    if unit:
        suffix = re.search(r"(公尺|位數|位|倍)$", normalized)
        if suffix:
            if unit == "meter" and suffix.group(1) == "公尺":
                normalized = normalized[:suffix.start()].strip()
            elif unit == "digits" and suffix.group(1) in {"位數", "位"}:
                normalized = normalized[:suffix.start()].strip()
            elif unit == "times" and suffix.group(1) == "倍":
                normalized = normalized[:suffix.start()].strip()
            else:
                return False
        text = normalized
    return _proportional(parse_value(text), parse_value(str(expected)))


def _linear_coefficients(text: str):
    """Return coefficients (x, y, constant) of a linear expression."""
    s = _normalize(text)
    s = re.sub(r"\s+", "", s)
    if not s:
        raise ParseError("empty expression")
    # Convert implicit multiplication and fractions before scanning terms.
    coefficients = {"x": Fraction(0), "y": Fraction(0), "c": Fraction(0)}
    index = 0
    sign = 1
    length = len(s)
    if s[0] in "+-":
        sign = -1 if s[0] == "-" else 1
        index = 1
    terms = 0
    while index < length:
        term_sign = sign
        if s[index] in "+-":
            term_sign = -1 if s[index] == "-" else 1
            index += 1
        start = index
        coefficient, index, variable = _read_linear_term(s, index)
        if index == start:
            raise ParseError("malformed linear term")
        coefficients[variable] += term_sign * coefficient
        terms += 1
        sign = 1
        if index < length and s[index] not in "+-":
            raise ParseError("unexpected linear input")
    if terms == 0:
        raise ParseError("empty expression")
    return coefficients


def _read_number_token(s: str, index: int):
    if s.startswith("frac", index):
        index += 4
        short = re.match(r"([0-9])([1-9])(?![0-9])", s[index:])
        if short:
            return Fraction(int(short.group(1)), int(short.group(2))), index + 2
        numerator, index = _read_braced_rational(s, index)
        denominator, index = _read_braced_rational(s, index)
        if denominator == 0:
            raise ParseError("division by zero")
        return numerator / denominator, index
    if s.startswith("(", index):
        depth = 0
        end = index
        while end < len(s):
            if s[end] == "(":
                depth += 1
            elif s[end] == ")":
                depth -= 1
                if depth == 0:
                    break
            end += 1
        if end >= len(s) or depth != 0:
            raise ParseError("unclosed parenthesis")
        inner = s[index + 1:end]
        value = parse_value(inner)
        if not (value.numerator.is_constant() and value.denominator.is_constant()):
            raise ParseError("coefficient must be rational")
        return value.numerator.constant / value.denominator.constant, end + 1
    match = re.match(r"(?:\d+(?:\.\d*)?|\.\d+)", s[index:])
    if match:
        if len(match.group(0)) > 20:
            raise ParseError("numeric literal is too long")
        return Fraction(match.group(0)), index + len(match.group(0))
    return None, index


def _read_braced_rational(s: str, index: int):
    if index >= len(s) or s[index] != "{":
        # allow frac12 only if unambiguous? Require braces.
        raise ParseError("fraction requires braces")
    depth = 0
    end = index
    while end < len(s):
        if s[end] == "{":
            depth += 1
        elif s[end] == "}":
            depth -= 1
            if depth == 0:
                break
        end += 1
    if depth != 0:
        raise ParseError("unclosed brace")
    value = parse_value(s[index + 1:end])
    if not (value.numerator.is_constant() and value.denominator.is_constant()):
        raise ParseError("fraction component must be rational")
    return value.numerator.constant / value.denominator.constant, end + 1


def _read_linear_term(s: str, index: int):
    coefficient = Fraction(1)
    saw_number = False
    negative = False
    if index < len(s) and s[index] == "-":
        negative = True
        index += 1
    # MathLive emits a true fraction when the student types x above the bar.
    variable_fraction = re.match(r"frac\{([+-]?(?:[0-9]{1,20}\*?)?)([xy])\}", s[index:])
    if variable_fraction:
        raw_coefficient, variable = variable_fraction.groups()
        raw_coefficient = raw_coefficient.removesuffix("*")
        if raw_coefficient in {"", "+", "-"}:
            raw_coefficient += "1"
        denominator, next_index = _read_braced_rational(s, index + variable_fraction.end())
        if denominator == 0:
            raise ParseError("division by zero")
        coefficient = Fraction(raw_coefficient) / denominator
        return _bounded(-coefficient if negative else coefficient), next_index, variable
    number, next_index = _read_number_token(s, index)
    if number is not None:
        coefficient = number
        saw_number = True
        index = next_index
        if index < len(s) and s[index] == "/":
            denominator, after = _read_number_token(s, index + 1)
            if denominator is None or denominator == 0:
                raise ParseError("invalid quotient")
            coefficient /= denominator
            index = after
    if negative:
        coefficient = -coefficient
    if index < len(s) and s[index] == "*":
        index += 1
    variable = "c"
    if index < len(s) and s[index] in "xy":
        variable = s[index]
        index += 1
        if index < len(s) and s[index] == "/":
            denominator, after = _read_number_token(s, index + 1)
            if denominator is None or denominator == 0:
                raise ParseError("invalid quotient")
            coefficient /= denominator
            index = after
        if index < len(s) and s[index] == "^":
            raise ParseError("nonlinear term")
    elif not saw_number:
        raise ParseError("linear term expected")
    if index < len(s) and s[index] in "xy":
        raise ParseError("nonlinear product")
    return coefficient, index, variable


def line_equal(submitted, expected: str) -> bool:
    if not isinstance(submitted, str):
        return False
    got = _equation_vector(submitted)
    want = _equation_vector(expected)
    if all(value == 0 for value in got) or all(value == 0 for value in want):
        return False
    # proportional vectors
    pivot = next(i for i, value in enumerate(want) if value != 0)
    if got[pivot] == 0:
        return False
    scale = got[pivot] / want[pivot]
    return all(got[i] == scale * want[i] for i in range(3))


def _equation_vector(text: str):
    s = normalize("NFKC", str(text)).strip()
    s = s.replace("−", "-")
    if s.count("=") != 1:
        raise ParseError("equation requires one equals sign")
    left, right = s.split("=")
    left_label = re.sub(r"\s+", "", _normalize(left))
    if left_label in {"Γ", "\\Gamma", "Gamma"}:
        left = "0"
    a = _linear_coefficients(left)
    b = _linear_coefficients(right)
    return (
        a["x"] - b["x"],
        a["y"] - b["y"],
        a["c"] - b["c"],
    )


CHOICE_MAP = {
    "①": "1", "②": "2", "③": "3", "④": "4", "⑤": "5",
    "(1)": "1", "(2)": "2", "(3)": "3", "(4)": "4", "(5)": "5",
}


def choice_equal(submitted, expected: str, part: dict) -> bool:
    if isinstance(submitted, (list, tuple)):
        if len(submitted) != 1:
            return False
        submitted = submitted[0]
    if not isinstance(submitted, (str, int)) or isinstance(submitted, bool):
        return False
    text = normalize("NFKC", str(submitted)).strip()
    if text in CHOICE_MAP and CHOICE_MAP[text] == str(expected):
        return True
    if re.fullmatch(r"(?:[1-5]|\([1-5]\))", text):
        return text.strip("()") == str(expected)
    compact = re.sub(r"[\s{}\\]", "", text)
    compact = compact.replace("left", "").replace("right", "")
    for option in part.get("choices", []):
        option_text = re.sub(r"[\s{}\\]", "", normalize("NFKC", option["text"]))
        option_text = option_text.replace("left", "").replace("right", "").replace("(", "").replace(")", "")
        candidate = compact.replace("(", "").replace(")", "")
        if candidate == option_text and str(option["label"]) == str(expected):
            return True
    return False


def true_false_equal(submitted, expected: str) -> bool:
    if not isinstance(submitted, str):
        return False
    text = normalize("NFKC", submitted).strip()
    truth = {"○", "O", "o", "〇", "◯", "對", "正確", "是"}
    false = {"×", "X", "x", "╳", "✕", "✖", "錯", "錯誤", "否"}
    if expected == "○":
        return text in truth
    return text in false


def check_part(kind: str, submitted, expected, part: dict | None = None) -> bool:
    part = part or {}
    if submitted is None:
        return False
    if isinstance(submitted, str) and not submitted.strip():
        return False
    if kind == "scalar":
        return scalar_equal(submitted, expected, unit=part.get("unit"))
    if kind == "line":
        return line_equal(submitted, expected)
    if kind == "single_choice":
        return choice_equal(submitted, expected, part)
    if kind == "true_false":
        return true_false_equal(submitted, expected)
    raise ParseError(f"unknown checker {kind}")


def grade_details(payload, submitted):
    parts = payload["answer_contract"]["parts"]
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
