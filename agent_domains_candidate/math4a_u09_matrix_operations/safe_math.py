"""Exact rational arithmetic and bounded expression parsing for Unit 10.

The parser recognizes a restricted grammar of rational numbers, linear
expressions in one parameter, and rational expressions in k. It never calls
eval, exec, sympify, or any general execution facility.
"""
from __future__ import annotations

from fractions import Fraction
import re

MAX_INPUT = 400
MAX_TOKENS = 180
MAX_DEPTH = 12
MAX_DEGREE = 6
MAX_COEFFICIENT_BITS = 512
PARAMETERS = frozenset({"t", "s"})


class ParseError(ValueError):
    pass


def frac(value) -> Fraction:
    if isinstance(value, Fraction):
        return value
    if isinstance(value, bool):
        raise ParseError("boolean is not a number")
    if isinstance(value, int):
        return Fraction(value)
    if isinstance(value, float):
        return Fraction(str(value))
    return Fraction(str(value))


def det2(a, b, c, d) -> Fraction:
    return frac(a) * frac(d) - frac(b) * frac(c)


def solve_unique(a1, b1, c1, a2, b2, c2):
    """Solve a1*x + b1*y = c1 and a2*x + b2*y = c2 when the solution is unique."""
    delta = det2(a1, b1, a2, b2)
    if delta == 0:
        raise ValueError("system does not have a unique solution")
    dx = det2(c1, b1, c2, b2)
    dy = det2(a1, c1, a2, c2)
    return dx / delta, dy / delta


def classify_system(a1, b1, c1, a2, b2, c2) -> str:
    delta = det2(a1, b1, a2, b2)
    if delta != 0:
        return "unique"
    if det2(a1, c1, a2, c2) == 0 and det2(b1, c1, b2, c2) == 0:
        if all(frac(v) == 0 for v in (a1, b1, a2, b2)):
            return "degenerate"
        return "infinite"
    return "none"


def format_fraction(value) -> str:
    value = frac(value)
    if value.denominator == 1:
        return str(value.numerator)
    sign = "-" if value < 0 else ""
    return f"{sign}\\frac{{{abs(value.numerator)}}}{{{value.denominator}}}"


def format_plain(value) -> str:
    value = frac(value)
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


def _term(coeff, symbol: str, first: bool) -> str:
    coeff = frac(coeff)
    if coeff == 0:
        return ""
    sign = "-" if coeff < 0 else ("" if first else "+")
    magnitude = abs(coeff)
    if symbol:
        if magnitude == 1:
            body = symbol
        else:
            body = format_fraction(magnitude) + symbol
    else:
        body = format_fraction(magnitude)
    return sign + body


def format_affine(constant, coefficient, parameter="t") -> str:
    """Render constant + coefficient * parameter without 1t, +- or zero terms."""
    constant = frac(constant)
    coefficient = frac(coefficient)
    pieces = []
    if constant != 0 or coefficient == 0:
        pieces.append(_term(constant, "", True))
    if coefficient != 0:
        pieces.append(_term(coefficient, parameter, not pieces))
    text = "".join(pieces)
    return text or "0"


def format_linear_k(constant, coefficient) -> str:
    return format_affine(constant, coefficient, "k")


def latex_system(rows) -> str:
    lines = []
    for a, b, c, form in rows:
        lines.append(format_equation(a, b, c, form))
    return r"\(\left\{\begin{array}{l} " + r" \\ ".join(lines) + r" \end{array}\right.\)"


def format_equation(a, b, c, form="standard") -> str:
    """a x + b y = c, or the homogeneous-looking form a x + b y + d = 0."""
    a, b, c = frac(a), frac(b), frac(c)
    left = []
    if a != 0:
        left.append(_term(a, "x", True))
    if b != 0:
        left.append(_term(b, "y", not left))
    if not left:
        left.append("0")
    lhs = "".join(left)
    if form == "zero":
        # a x + b y + (-c) = 0
        constant = -c
        if constant != 0:
            lhs += _term(constant, "", False)
        return lhs + "=0"
    return lhs + "=" + format_fraction(c)


def latex_det(a, b, c, d) -> str:
    cells = [format_fraction(v) for v in (a, b, c, d)]
    return (
        r"\(\left|\begin{array}{cc} "
        + cells[0] + " & " + cells[1] + r" \\ "
        + cells[2] + " & " + cells[3]
        + r" \end{array}\right|\)"
    )


def latex_symbol_det(a, b, c, d) -> str:
    return (
        r"\(\left|\begin{array}{cc} "
        + f"{a} & {b}" + r" \\ "
        + f"{c} & {d}"
        + r" \end{array}\right|\)"
    )


# ---------------------------------------------------------------------------
# Polynomials
# ---------------------------------------------------------------------------

def poly_trim(poly):
    poly = list(poly)
    while len(poly) > 1 and poly[-1] == 0:
        poly.pop()
    if any(max(frac(value).numerator.bit_length(),frac(value).denominator.bit_length())>MAX_COEFFICIENT_BITS for value in poly):
        raise ParseError("coefficient outside textbook-scale bounds")
    return tuple(poly) if poly else (Fraction(0),)


def poly_add(left, right):
    size = max(len(left), len(right))
    out = []
    for i in range(size):
        a = left[i] if i < len(left) else Fraction(0)
        b = right[i] if i < len(right) else Fraction(0)
        out.append(a + b)
    if len(out) > MAX_DEGREE + 1:
        raise ParseError("degree too high")
    return poly_trim(out)


def poly_neg(poly):
    return tuple(-item for item in poly)


def poly_sub(left, right):
    return poly_add(left, poly_neg(right))


def poly_mul(left, right):
    if len(left) + len(right) - 2 > MAX_DEGREE:
        raise ParseError("degree too high")
    out = [Fraction(0)] * (len(left) + len(right) - 1)
    for i, a in enumerate(left):
        for j, b in enumerate(right):
            out[i + j] += a * b
    return poly_trim(out)


def poly_scale(poly, factor):
    return poly_trim(tuple(item * factor for item in poly))


def poly_is_zero(poly) -> bool:
    return all(item == 0 for item in poly)


def poly_degree(poly) -> int:
    poly = poly_trim(poly)
    if poly_is_zero(poly):
        return -1
    return len(poly) - 1


def poly_equal(left, right) -> bool:
    return poly_trim(left) == poly_trim(right)


class Rational:
    """A rational function numerator / denominator, with polynomial coefficients."""

    __slots__ = ("num", "den", "restrictions")

    def __init__(self, num, den=(Fraction(1),), restrictions=()):
        self.num = poly_trim(num)
        self.den = poly_trim(den)
        self.restrictions = frozenset(poly for poly in restrictions if poly_degree(poly)>0)
        if poly_is_zero(self.den):
            raise ParseError("division by zero")

    @staticmethod
    def constant(value):
        return Rational((frac(value),))

    def __add__(self, other):
        return Rational(
            poly_add(poly_mul(self.num, other.den), poly_mul(other.num, self.den)),
            poly_mul(self.den, other.den),
            self.restrictions | other.restrictions,
        )

    def __neg__(self):
        return Rational(poly_neg(self.num), self.den, self.restrictions)

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        return Rational(poly_mul(self.num, other.num), poly_mul(self.den, other.den))

    def __truediv__(self, other):
        if poly_is_zero(other.num):
            raise ParseError("division by zero")
        return Rational(poly_mul(self.num, other.den), poly_mul(self.den, other.num),
                        self.restrictions | other.restrictions | {other.num})

    def power(self, exponent: int):
        if exponent < 0 or exponent > MAX_DEGREE:
            raise ParseError("unsupported exponent")
        result = Rational((Fraction(1),), restrictions=self.restrictions)
        for _ in range(exponent):
            result = result * self
        return result


def rational_equal(left: Rational, right: Rational) -> bool:
    if poly_is_zero(left.num) and poly_is_zero(right.num):
        return True
    return poly_equal(poly_mul(left.num, right.den), poly_mul(right.num, left.den))



def denominator_covers_textbook_domain(value: Rational, exclusions) -> bool:
    """Prove each needed denominator has no real root outside the declared set."""
    for denominator in value.restrictions | {value.den}:
        residual = denominator
        for root in exclusions:
            # Exact synthetic division by k-root; coefficient order is ascending.
            while poly_degree(residual)>0:
                quotient = [Fraction(0)] * (len(residual)-1)
                quotient[-1] = residual[-1]
                for index in range(len(quotient)-2,-1,-1):
                    quotient[index] = residual[index+1]+root*quotient[index+1]
                if residual[0]+root*quotient[0]:
                    break
                residual=tuple(quotient)
        degree=poly_degree(residual)
        if degree==0:
            continue
        if degree==2 and residual[1]**2-4*residual[0]*residual[2]<0:
            continue
        return False
    return True


# ---------------------------------------------------------------------------
# Tokenizer and parser
# ---------------------------------------------------------------------------

_COMMANDS = {
    "frac": "FRAC",
    "dfrac": "FRAC",
    "tfrac": "FRAC",
    "cdot": "*",
    "times": "*",
    "left": "",
    "right": "",
    "mathbb": "mathbb",
    "mathrm": "",
    "text": "TEXT",
}


def _replace_unicode(text: str) -> str:
    table = {
        "−": "-",
        "－": "-",
        "–": "-",
        "＋": "+",
        "×": "*",
        "·": "*",
        "÷": "/",
        "（": "(",
        "）": ")",
        "｛": "{",
        "｝": "}",
        "，": ",",
        "、": ",",
        "＝": "=",
        "≠": "!=",
        "∈": " in ",
        "∉": " notin ",
        "　": " ",
    }
    for source, target in table.items():
        text = text.replace(source, target)
    return text


def tokenize(text: str):
    if not isinstance(text, str):
        raise ParseError("input must be text")
    if len(text) > MAX_INPUT:
        raise ParseError("input too long")
    text = _replace_unicode(text)
    tokens = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch.isspace() or ch in "$":
            i += 1
            continue
        if ch == "\\":
            j = i + 1
            if j < n and text[j].isalpha():
                while j < n and text[j].isalpha():
                    j += 1
                name = text[i + 1:j]
                if name in {"left", "right", "mathrm"}:
                    i = j
                    continue
                if name in {"frac", "dfrac", "tfrac"}:
                    tokens.append(("FRAC", name))
                elif name in {"cdot", "times"}:
                    tokens.append(("OP", "*"))
                elif name == "div":
                    tokens.append(("OP", "/"))
                elif name in {"neq", "ne"}:
                    tokens.append(("REL", "!="))
                elif name == "notin":
                    tokens.append(("REL", "notin"))
                elif name == "in":
                    tokens.append(("REL", "in"))
                elif name == "setminus":
                    tokens.append(("REL", "setminus"))
                elif name == "mathbb":
                    tokens.append(("CMD", "mathbb"))
                elif name in {"text", "textrm"}:
                    tokens.append(("CMD", "TEXT"))
                elif name in {"cup", "cup"}:
                    tokens.append(("OP", "cup"))
                elif name in {"quad", "qquad", ","}:
                    pass
                else:
                    raise ParseError(f"unsupported command {name}")
                i = j
                continue
            if j < n and text[j] in "()[]{}|,; ":
                if text[j] in "()":
                    tokens.append(("PAREN", text[j]))
                elif text[j] in "[]":
                    tokens.append(("BRACKET", text[j]))
                elif text[j] in "{}":
                    tokens.append(("BRACE", text[j]))
                elif text[j] == ",":
                    tokens.append(("COMMA", ","))
                i = j + 1
                continue
            raise ParseError("unsupported escape")
        if ch.isdigit() or (ch == "." and i + 1 < n and text[i + 1].isdigit()):
            j = i
            dots = 0
            while j < n and (text[j].isdigit() or text[j] == "."):
                if text[j] == ".":
                    dots += 1
                j += 1
            if dots > 1:
                raise ParseError("bad number")
            tokens.append(("NUM", Fraction(text[i:j])))
            i = j
            continue
        if ch.isalpha() or ch == "_":
            j = i + 1
            while j < n and (text[j].isalpha() or text[j] == "_"):
                j += 1
            word = text[i:j]
            tokens.append(("NAME", word))
            i = j
            continue
        if text.startswith("!=", i):
            tokens.append(("REL", "!="))
            i += 2
            continue
        if ch in "+-*/^":
            tokens.append(("OP", ch))
            i += 1
            continue
        if ch in "()":
            tokens.append(("PAREN", ch))
            i += 1
            continue
        if ch in "[]":
            tokens.append(("BRACKET", ch))
            i += 1
            continue
        if ch in "{}":
            tokens.append(("BRACE", ch))
            i += 1
            continue
        if ch == ",":
            tokens.append(("COMMA", ","))
            i += 1
            continue
        if ch == "=":
            tokens.append(("REL", "="))
            i += 1
            continue
        if ch == ";":
            tokens.append(("SEMI", ";"))
            i += 1
            continue
        if ch in "○〇◯":
            tokens.append(("NAME", "○"))
            i += 1
            continue
        if ch in "×✕✖╳":
            tokens.append(("NAME", "×"))
            i += 1
            continue
        raise ParseError(f"unsupported character {ch!r}")
    if len(tokens) > MAX_TOKENS:
        raise ParseError("too many tokens")
    return _split_identifiers(tokens)


def _split_identifiers(tokens):
    """Split adjacent letters such as 2t only when they were separate; keep words.

    A name like 'kt' is ambiguous, so multi-letter names other than known words
    are split into single letters only if every letter is an allowed variable.
    """
    out = []
    known = {
        "in", "notin", "and", "or", "mathbb", "R",
        "○", "×",
    }
    for kind, value in tokens:
        if kind == "NAME" and value not in known and len(value) > 1 and value.isascii() and value.isalpha():
            if all(letter in "xytks" for letter in value):
                for letter in value:
                    out.append(("NAME", letter))
                continue
        out.append((kind, value))
    return out


class Parser:
    def __init__(self, tokens, variables):
        self.tokens = tokens
        self.pos = 0
        self.variables = frozenset(variables)
        self.used = set()

    def peek(self):
        if self.pos >= len(self.tokens):
            return None
        return self.tokens[self.pos]

    def take(self):
        token = self.peek()
        if token is None:
            raise ParseError("unexpected end")
        self.pos += 1
        return token

    def accept(self, kind, value=None):
        token = self.peek()
        if token is None or token[0] != kind:
            return False
        if value is not None and token[1] != value:
            return False
        self.pos += 1
        return True

    def parse(self, depth=0):
        if depth > MAX_DEPTH:
            raise ParseError("nesting too deep")
        value = self.parse_term(depth)
        while True:
            token = self.peek()
            if token == ("OP", "+"):
                self.take()
                value = value + self.parse_term(depth)
            elif token == ("OP", "-"):
                self.take()
                value = value - self.parse_term(depth)
            else:
                return value

    def parse_term(self, depth):
        value = self.parse_unary(depth)
        while True:
            token = self.peek()
            if token == ("OP", "*"):
                self.take()
                value = value * self.parse_unary(depth)
            elif token == ("OP", "/"):
                self.take()
                value = value / self.parse_unary(depth)
            elif token is not None and self._starts_factor(token):
                value = value * self.parse_unary(depth)
            else:
                return value

    def _starts_factor(self, token):
        kind, value = token
        if kind in {"NUM", "FRAC"}:
            return True
        if kind == "PAREN" and value == "(":
            return True
        if kind == "BRACE" and value == "{":
            return True
        if kind == "NAME" and value in self.variables:
            return True
        return False

    def parse_unary(self, depth):
        token = self.peek()
        if token == ("OP", "+"):
            self.take()
            return self.parse_unary(depth)
        if token == ("OP", "-"):
            self.take()
            return -self.parse_unary(depth)
        return self.parse_power(depth)

    def parse_power(self, depth):
        value = self.parse_atom(depth)
        if self.accept("OP", "^"):
            token = self.peek()
            if token is not None and token[0] == "BRACE" and token[1] == "{":
                self.take()
                exponent = self._read_integer()
                if not self.accept("BRACE", "}"):
                    raise ParseError("bad exponent")
            else:
                exponent = self._read_integer()
            value = value.power(exponent)
        return value

    def _read_integer(self):
        sign = 1
        if self.accept("OP", "-"):
            sign = -1
        token = self.take()
        if token[0] != "NUM" or token[1].denominator != 1:
            raise ParseError("exponent must be an integer")
        return sign * int(token[1])

    def _group(self, depth, closing_kind, closing):
        value = self.parse(depth + 1)
        if not self.accept(closing_kind, closing):
            raise ParseError("missing closing delimiter")
        return value

    def parse_atom(self, depth):
        token = self.take()
        kind, value = token
        if kind == "NUM":
            return Rational.constant(value)
        if kind == "FRAC":
            if not self.accept("BRACE", "{"):
                raise ParseError("fraction needs braces")
            numerator = self.parse(depth + 1)
            if not self.accept("BRACE", "}"):
                raise ParseError("fraction numerator")
            if not self.accept("BRACE", "{"):
                raise ParseError("fraction denominator")
            denominator = self.parse(depth + 1)
            if not self.accept("BRACE", "}"):
                raise ParseError("fraction denominator")
            return numerator / denominator
        if kind == "PAREN" and value == "(":
            return self._group(depth, "PAREN", ")")
        if kind == "BRACE" and value == "{":
            return self._group(depth, "BRACE", "}")
        if kind == "NAME":
            if value not in self.variables:
                raise ParseError(f"unexpected variable {value}")
            self.used.add(value)
            if value == "k":
                return Rational((Fraction(0), Fraction(1)))
            return Rational((Fraction(0), Fraction(1)))
        raise ParseError("unexpected token")


def _strip_assignment(text: str, names) -> str:
    text = text.strip()
    for name in names:
        pattern = rf"^\s*{re.escape(name)}\s*(?:\(\s*[ts]\s*\))?\s*="
        match = re.match(pattern, text)
        if match:
            return text[match.end():].strip()
    return text


def _strip_domain_suffix(text: str):
    """Remove a trailing statement that the parameter ranges over the reals."""
    cleaned = text.strip().replace(r"\ ", " ").replace(r"\,", " ")
    patterns = [
        r"[,;，]?\s*[ts]\s*(?:\\in|∈|in)\s*(?:\\mathbb\s*\{\s*R\s*\}|ℝ|R|實數)\s*$",
        r"[,;，]?\s*(?:其中\s*)?[ts]\s*(?:為|是)\s*(?:任意)?實數\s*$",
        r"[,;，]?\s*[ts]\s*(?:\\in|∈|in)\s*\\mathbb\s*R\s*$",
    ]
    for pattern in patterns:
        cleaned = re.sub(pattern, "", cleaned)
    restricted = re.search(r"[ts]\s*(?:=|≥|>=|≤|<=|>|<|\\ge|\\le)", cleaned)
    return cleaned.strip(), restricted is not None


def parse_rational(text: str, variables, *, assignment_names=()):
    if not isinstance(text, str) or not text.strip():
        raise ParseError("empty expression")
    body = _strip_assignment(text, assignment_names)
    body, restricted = _strip_domain_suffix(body)
    if restricted:
        raise ParseError("parameter is restricted")
    if not body:
        raise ParseError("empty expression")
    # Reject prose.
    if re.search(r"[\u4e00-\u9fff]", body):
        raise ParseError("prose is not an expression")
    tokens = tokenize(body)
    parser = Parser(tokens, variables)
    value = parser.parse()
    if parser.pos != len(tokens):
        raise ParseError("trailing input")
    return value, frozenset(parser.used)


def parse_affine_parameter(text: str, coordinate: str):
    """Parse an expression affine in one parameter t or s.

    Returns (constant, coefficient, parameter_name or None).
    """
    value, used = parse_rational(text, PARAMETERS, assignment_names=(coordinate, coordinate + "(t)", coordinate + "(s)"))
    parameters = used & PARAMETERS
    if len(parameters) > 1:
        raise ParseError("mixed parameter letters")
    if poly_degree(value.den) != 0:
        raise ParseError("parameter in denominator")
    denominator = value.den[0]
    numerator = [item / denominator for item in value.num]
    if poly_degree(numerator) > 1:
        raise ParseError("not affine")
    constant = numerator[0] if numerator else Fraction(0)
    coefficient = numerator[1] if len(numerator) > 1 else Fraction(0)
    parameter = next(iter(parameters)) if parameters else None
    if coefficient != 0 and parameter is None:
        raise ParseError("missing parameter")
    return constant, coefficient, parameter


def parse_number(text: str):
    if not isinstance(text, str):
        if isinstance(text, (int, Fraction)) and not isinstance(text, bool):
            return frac(text)
        raise ParseError("not a number")
    cleaned = text.strip()
    cleaned = re.sub(r"(?:公分|公斤|人|平方單位)\s*$", "", cleaned).strip()
    value, used = parse_rational(cleaned, frozenset())
    if used or poly_degree(value.num) > 0 or poly_degree(value.den) != 0:
        raise ParseError("not a constant")
    return value.num[0] / value.den[0]


def parse_rational_k(text: str, coordinate: str):
    value, used = parse_rational(text, {"k"}, assignment_names=(coordinate,))
    if used - {"k"}:
        raise ParseError("unexpected variable")
    return value


def affine_family_matches(x_expr, y_expr, equations) -> bool:
    """Check that x(p), y(p) trace the full solution line of a dependent system."""
    try:
        x0, x1, px = parse_affine_parameter(x_expr, "x")
        y0, y1, py = parse_affine_parameter(y_expr, "y")
    except (ParseError, ZeroDivisionError, ValueError):
        return False
    if px is not None and py is not None and px != py:
        return False
    if x1 == 0 and y1 == 0:
        return False
    if (x1 != 0 and px is None) or (y1 != 0 and py is None):
        return False
    for a, b, c in equations:
        a, b, c = frac(a), frac(b), frac(c)
        if a * x0 + b * y0 != c:
            return False
        if a * x1 + b * y1 != 0:
            return False
    return True


def split_combined_family(text: str):
    """Split 'x=..., y=...' written together, only when both assignments exist."""
    if not isinstance(text, str):
        return None
    cleaned = text.strip()
    cleaned = cleaned.replace(r"\begin{cases}", "").replace(r"\end{cases}", "")
    cleaned = cleaned.replace(r"\\", ",")
    cleaned = _replace_unicode(cleaned)
    match = re.fullmatch(
        r"\s*x\s*=\s*(.+?)\s*[,;]\s*y\s*=\s*(.+?)\s*",
        cleaned,
        flags=re.S,
    )
    if match:
        return match.group(1).strip(), match.group(2).strip()
    match = re.fullmatch(
        r"\s*y\s*=\s*(.+?)\s*[,;]\s*x\s*=\s*(.+?)\s*",
        cleaned,
        flags=re.S,
    )
    if match:
        return match.group(2).strip(), match.group(1).strip()
    return None
