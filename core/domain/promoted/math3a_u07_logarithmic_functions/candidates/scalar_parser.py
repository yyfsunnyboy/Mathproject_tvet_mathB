"""Bounded scalar grammar adapted from approved U06 at f74a7409.
Contained in the reviewed U07 bundle so unrelated U06 revisions cannot change grading.
"""
from __future__ import annotations

import re
from fractions import Fraction
from unicodedata import normalize

from . import scalar_numbers as domain

MAX_INPUT = 400
MAX_DEPTH = 16
MAX_STEPS = 160
MAX_BITS = 160
MAX_POWER = 40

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
    return Value(Form(0, domain.rational_log_vector(arg)), Form(0, domain.rational_log_vector(base_value)))


def _natural_form(argument: Value) -> Value:
    if not argument.denominator.is_constant() or not argument.numerator.is_constant():
        raise ParseError("logarithm argument must be a positive rational")
    arg = argument.numerator.constant / argument.denominator.constant
    if arg <= 0:
        raise ParseError("logarithm argument must be positive")
    # ln(argument) / ln(e); denominator uses the formal symbol e.
    return Value(Form(0, domain.rational_log_vector(arg)), Form(0, {NATURAL: Fraction(1)}))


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
