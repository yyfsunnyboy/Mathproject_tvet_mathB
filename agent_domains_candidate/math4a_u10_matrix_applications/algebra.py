"""Exact arithmetic in Q(sqrt(2), sqrt(3)) and bounded parsing for Math4A unit 10.

The parser uses a restricted grammar. It never calls eval, exec, or a symbolic
execution facility.
"""
from __future__ import annotations

from fractions import Fraction
import re

MAX_INPUT = 600


class ParseError(ValueError):
    pass


class Surd:
    """a + b*sqrt(2) + c*sqrt(3) + d*sqrt(6), with rational coefficients."""

    __slots__ = ("c",)

    def __init__(self, a=0, b=0, c=0, d=0):
        self.c = (Fraction(a), Fraction(b), Fraction(c), Fraction(d))

    @staticmethod
    def of(value):
        if isinstance(value, Surd):
            return value
        if isinstance(value, bool):
            raise ValueError("boolean is not a number")
        return Surd(Fraction(value))

    def __add__(self, other):
        other = Surd.of(other)
        return Surd(*(x + y for x, y in zip(self.c, other.c)))

    __radd__ = __add__

    def __neg__(self):
        return Surd(*(-x for x in self.c))

    def __sub__(self, other):
        return self + (-Surd.of(other))

    def __rsub__(self, other):
        return Surd.of(other) + (-self)

    def __mul__(self, other):
        other = Surd.of(other)
        a, b, c, d = self.c
        e, f, g, h = other.c
        return Surd(
            a * e + 2 * b * f + 3 * c * g + 6 * d * h,
            a * f + b * e + 3 * c * h + 3 * d * g,
            a * g + c * e + 2 * b * h + 2 * d * f,
            a * h + d * e + b * g + c * f,
        )

    __rmul__ = __mul__

    def inverse(self):
        if self.is_zero():
            raise ZeroDivisionError("division by zero")
        # Solve self * x = 1 over the four basis elements.
        basis = [Surd(1), Surd(0, 1), Surd(0, 0, 1), Surd(0, 0, 0, 1)]
        columns = [(self * item).c for item in basis]
        rows = [[columns[j][i] for j in range(4)] + [Fraction(1 if i == 0 else 0)] for i in range(4)]
        for col in range(4):
            pivot = next((r for r in range(col, 4) if rows[r][col] != 0), None)
            if pivot is None:
                raise ZeroDivisionError("singular")
            rows[col], rows[pivot] = rows[pivot], rows[col]
            scale = rows[col][col]
            rows[col] = [value / scale for value in rows[col]]
            for r in range(4):
                if r != col and rows[r][col] != 0:
                    factor = rows[r][col]
                    rows[r] = [x - factor * y for x, y in zip(rows[r], rows[col])]
        return Surd(*(rows[i][4] for i in range(4)))

    def __truediv__(self, other):
        return self * Surd.of(other).inverse()

    def __eq__(self, other):
        try:
            return self.c == Surd.of(other).c
        except (ValueError, TypeError):
            return False

    def __hash__(self):
        return hash(self.c)

    def is_zero(self):
        return all(value == 0 for value in self.c)

    def is_rational(self):
        return all(value == 0 for value in self.c[1:])

    def __float__(self):
        a, b, c, d = (float(value) for value in self.c)
        return a + b * 2 ** 0.5 + c * 3 ** 0.5 + d * 6 ** 0.5


SQRT2 = Surd(0, 1)
SQRT3 = Surd(0, 0, 1)
SQRT6 = Surd(0, 0, 0, 1)


def frac_text(value):
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


def frac_latex(value):
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    sign = "-" if value < 0 else ""
    return sign + "\\frac{" + str(abs(value.numerator)) + "}{" + str(value.denominator) + "}"


RADICALS = ("", "\\sqrt{2}", "\\sqrt{3}", "\\sqrt{6}")
PLAIN_RADICALS = ("", "sqrt(2)", "sqrt(3)", "sqrt(6)")


def _join(coefficients, radicals, latex):
    pieces = []
    for coefficient, radical in zip(coefficients, radicals):
        if coefficient == 0:
            continue
        magnitude = abs(coefficient)
        if radical:
            if magnitude == 1:
                body = radical
            elif latex and magnitude.denominator == 1:
                body = str(magnitude.numerator) + radical
            elif latex:
                body = frac_latex(magnitude) + radical
            elif magnitude.denominator == 1:
                body = str(magnitude.numerator) + radical
            else:
                numerator = "" if magnitude.numerator == 1 else str(magnitude.numerator)
                body = f"{numerator}{radical}/{magnitude.denominator}"
        else:
            body = frac_latex(magnitude) if latex else frac_text(magnitude)
        if not pieces:
            pieces.append(("-" if coefficient < 0 else "") + body)
        else:
            pieces.append((" - " if coefficient < 0 else " + ") + body)
    return "".join(pieces) or "0"


def plain(value):
    value = Surd.of(value)
    return _join(value.c, PLAIN_RADICALS, False)


def latex(value):
    value = Surd.of(value)
    return _join(value.c, RADICALS, True)


def matrix_latex(values, name=None):
    rows = r" \\ ".join(" & ".join(latex(value) for value in row) for row in values)
    body = r"\left[ \begin{array}{" + "c" * len(values[0]) + "}" + rows + r"\end{array} \right]"
    if name:
        body = name + "=" + body
    return r"\(" + body + r"\)"


def point_latex(name, point):
    return name + r"\left ( { " + latex(point[0]) + r",\ " + latex(point[1]) + r" } \right )"


def det2(values):
    return Surd.of(values[0][0]) * Surd.of(values[1][1]) - Surd.of(values[0][1]) * Surd.of(values[1][0])


def mul_matrix_vector(values, vector):
    return (
        Surd.of(values[0][0]) * Surd.of(vector[0]) + Surd.of(values[0][1]) * Surd.of(vector[1]),
        Surd.of(values[1][0]) * Surd.of(vector[0]) + Surd.of(values[1][1]) * Surd.of(vector[1]),
    )


def mul_matrix(left, right):
    return [
        [
            sum((Surd.of(left[i][k]) * Surd.of(right[k][j]) for k in range(2)), Surd(0))
            for j in range(2)
        ]
        for i in range(2)
    ]


def inverse2(values):
    determinant = det2(values)
    if determinant.is_zero():
        return None
    return [
        [Surd.of(values[1][1]) / determinant, -Surd.of(values[0][1]) / determinant],
        [-Surd.of(values[1][0]) / determinant, Surd.of(values[0][0]) / determinant],
    ]


# Rotation tables. Angle is counterclockwise in degrees.
ROTATION = {
    0: (Surd(1), Surd(0)),
    30: (SQRT3 / 2, Surd(Fraction(1, 2))),
    45: (SQRT2 / 2, SQRT2 / 2),
    60: (Surd(Fraction(1, 2)), SQRT3 / 2),
    90: (Surd(0), Surd(1)),
    120: (Surd(Fraction(-1, 2)), SQRT3 / 2),
    135: (-SQRT2 / 2, SQRT2 / 2),
    150: (-SQRT3 / 2, Surd(Fraction(1, 2))),
    180: (Surd(-1), Surd(0)),
}


def trig(angle):
    angle %= 360
    if angle in ROTATION:
        return ROTATION[angle]
    if angle > 180:
        cosine, sine = trig(360 - angle)
        return cosine, -sine
    raise ValueError("unsupported angle")


def rotation_matrix(angle):
    cosine, sine = trig(angle)
    return [[cosine, -sine], [sine, cosine]]


def rotate(point, angle):
    return mul_matrix_vector(rotation_matrix(angle), point)


def reflection_matrix(line_angle):
    """Reflection across the line through the origin with the given inclination."""
    cosine, sine = trig(2 * line_angle)
    return [[cosine, sine], [sine, -cosine]]


def reflect(point, line_angle):
    return mul_matrix_vector(reflection_matrix(line_angle), point)


# ---------------------------------------------------------------------------
# Expression parsing
# ---------------------------------------------------------------------------

TOKEN = re.compile(
    r"\s*(?:(?P<num>\d+(?:\.\d+)?|\.\d+)"
    r"|(?P<sqrt>\\sqrt\s*\{|sqrt\s*\(|√\s*\(|√)"
    r"|(?P<frac>\\[dt]?frac\s*\{)"
    r"|(?P<name>[A-Za-z]+)"
    r"|(?P<op>[-+*/^(),{}=:])"
    r"|(?P<bad>.))"
)


def normalize_text(text):
    text = str(text)
    text = text.replace("−", "-").replace("－", "-").replace("–", "-")
    text = text.replace("×", "*").replace("·", "*").replace(r"\cdot", "*").replace(r"\times", "*")
    text = text.replace(r"\left", "").replace(r"\right", "")
    text = text.replace(r"\(", "").replace(r"\)", "").replace("$", "")
    text = text.replace("，", ",").replace("（", "(").replace("）", ")")
    text = text.replace("^{\\circ}", "").replace("^\\circ", "").replace("°", "").replace("度", "")
    text = text.replace(r"\sqrt[]", r"\sqrt")
    text = re.sub(r"\\sqrt\s*\{\s*\{\s*\\rm\{\s*(\d+)\s*\}\s*\}\s*\}", r"\\sqrt{\1}", text)
    text = text.replace("{", "{").replace("}", "}")
    return text.strip()


class Parser:
    def __init__(self, text, variables=()):
        if not isinstance(text, str) or len(text) > MAX_INPUT:
            raise ParseError("input too long")
        self.text = normalize_text(text)
        self.variables = set(variables)
        self.tokens = []
        position = 0
        while position < len(self.text):
            match = TOKEN.match(self.text, position)
            if not match or match.end() == position:
                raise ParseError("token")
            position = match.end()
            kind = match.lastgroup
            if kind == "bad":
                if match.group().strip() == "":
                    continue
                raise ParseError("unexpected character")
            self.tokens.append((kind, match.group().strip()))
        if len(self.tokens) > 250:
            raise ParseError("too many tokens")
        self.index = 0

    def peek(self):
        return self.tokens[self.index] if self.index < len(self.tokens) else (None, None)

    def take(self):
        token = self.peek()
        self.index += 1
        return token

    def expect(self, value):
        kind, text = self.take()
        if text != value:
            raise ParseError("expected " + value)

    def parse(self):
        value = self.expression()
        if self.index != len(self.tokens):
            raise ParseError("trailing input")
        return value

    def expression(self):
        value = self.term()
        while self.peek()[1] in ("+", "-"):
            op = self.take()[1]
            right = self.term()
            value = self.add(value, right if op == "+" else self.negate(right))
        return value

    def term(self):
        value = self.unary()
        while True:
            kind, text = self.peek()
            if text in ("*", "/"):
                self.take()
                right = self.unary()
                value = self.mul(value, right) if text == "*" else self.div(value, right)
            elif kind in ("num", "sqrt", "frac", "name") or text in ("(", "{"):
                value = self.mul(value, self.unary())
            else:
                return value

    def unary(self):
        kind, text = self.peek()
        if text == "-":
            self.take()
            return self.negate(self.unary())
        if text == "+":
            self.take()
            return self.unary()
        return self.power()

    def power(self):
        value = self.atom()
        if self.peek()[1] == "^":
            self.take()
            if self.peek()[1] == "{":
                self.take()
                exponent = self.expression()
                self.expect("}")
            else:
                exponent = self.unary()
            value = self.pow(value, exponent)
        return value

    def atom(self):
        kind, text = self.take()
        if kind == "num":
            return self.constant(Surd(Fraction(text)))
        if kind == "sqrt":
            if text.endswith("{"):
                inner = self.expression()
                self.expect("}")
            elif text.endswith("("):
                inner = self.expression()
                self.expect(")")
            else:
                kind2, text2 = self.peek()
                if kind2 == "num":
                    self.take()
                    inner = self.constant(Surd(Fraction(text2)))
                else:
                    inner = self.atom()
            return self.sqrt(inner)
        if kind == "frac":
            numerator = self.expression()
            self.expect("}")
            self.expect("{")
            denominator = self.expression()
            self.expect("}")
            return self.div(numerator, denominator)
        if kind == "name":
            if text == "sqrt":
                self.expect("(")
                inner = self.expression()
                self.expect(")")
                return self.sqrt(inner)
            if text in self.variables:
                return self.variable(text)
            raise ParseError("unknown name")
        if text in ("(", "{"):
            value = self.expression()
            self.expect(")" if text == "(" else "}")
            return value
        raise ParseError("atom")

    # Scalar operations are overridden by the polynomial parser.
    def constant(self, value):
        return value

    def variable(self, name):
        raise ParseError("variable")

    def add(self, left, right):
        return left + right

    def negate(self, value):
        return -value

    def mul(self, left, right):
        return left * right

    def div(self, left, right):
        return left / right

    def pow(self, value, exponent):
        if not isinstance(exponent, Surd) or not exponent.is_rational():
            raise ParseError("exponent")
        power = exponent.c[0]
        if power.denominator != 1 or abs(power) > 6:
            raise ParseError("exponent")
        power = int(power)
        if power < 0:
            return Surd(1) / self.pow(value, Surd(-power))
        result = Surd(1)
        for _ in range(power):
            result = result * value
        return result

    def sqrt(self, value):
        if not isinstance(value, Surd) or not value.is_rational():
            raise ParseError("nested radical")
        radicand = value.c[0]
        if radicand < 0:
            raise ParseError("negative radical")
        # sqrt(p/q) = sqrt(p*q)/q
        numerator = radicand.numerator * radicand.denominator
        outside = Fraction(1, radicand.denominator)
        factors = {2: 0, 3: 0}
        remaining = numerator
        for prime in (2, 3):
            while remaining % prime == 0:
                factors[prime] += 1
                remaining //= prime
        if remaining != 1:
            # Perfect square outside supported radicals?
            root = int(remaining ** 0.5)
            while root * root < remaining:
                root += 1
            while root * root > remaining:
                root -= 1
            if root * root != remaining:
                raise ParseError("unsupported radical")
            outside *= root
        outside *= 2 ** (factors[2] // 2) * 3 ** (factors[3] // 2)
        key = (factors[2] % 2, factors[3] % 2)
        basis = {(0, 0): Surd(1), (1, 0): SQRT2, (0, 1): SQRT3, (1, 1): SQRT6}[key]
        return basis * Surd(outside)


def parse_number(text):
    if isinstance(text, bool):
        raise ParseError("boolean")
    if isinstance(text, (int, Fraction, Surd)):
        return Surd.of(text)
    return Parser(text).parse()


class Polynomial:
    """Polynomial in x and y with Surd coefficients."""

    def __init__(self, terms=None):
        self.terms = {key: value for key, value in (terms or {}).items() if not value.is_zero()}

    @staticmethod
    def constant(value):
        return Polynomial({(0, 0): Surd.of(value)})

    def __add__(self, other):
        result = dict(self.terms)
        for key, value in other.terms.items():
            result[key] = result.get(key, Surd(0)) + value
        return Polynomial(result)

    def __neg__(self):
        return Polynomial({key: -value for key, value in self.terms.items()})

    def __sub__(self, other):
        return self + (-other)

    def __mul__(self, other):
        result = {}
        for (i, j), left in self.terms.items():
            for (k, l), right in other.terms.items():
                key = (i + k, j + l)
                if max(key) > 4:
                    raise ParseError("degree too high")
                result[key] = result.get(key, Surd(0)) + left * right
        return Polynomial(result)

    def inverse(self):
        if set(self.terms) - {(0, 0)}:
            raise ParseError("division by a nonconstant")
        return Polynomial.constant(self.terms.get((0, 0), Surd(0)).inverse())


class PolyParser(Parser):
    def constant(self, value):
        return Polynomial.constant(value)

    def variable(self, name):
        return Polynomial({(1, 0) if name == "x" else (0, 1): Surd(1)})

    def add(self, left, right):
        return left + right

    def negate(self, value):
        return -value

    def mul(self, left, right):
        return left * right

    def div(self, left, right):
        return left * right.inverse()

    def pow(self, value, exponent):
        if not isinstance(exponent, Polynomial) or set(exponent.terms) - {(0, 0)}:
            raise ParseError("exponent")
        power = exponent.terms.get((0, 0), Surd(0))
        if not power.is_rational() or power.c[0].denominator != 1 or not 0 <= power.c[0] <= 4:
            raise ParseError("exponent")
        result = Polynomial.constant(1)
        for _ in range(int(power.c[0])):
            result = result * value
        return result

    def sqrt(self, value):
        if set(value.terms) - {(0, 0)}:
            raise ParseError("radical of variable")
        return Polynomial.constant(Parser.sqrt(self, value.terms.get((0, 0), Surd(0))))


def parse_equation(text):
    if not isinstance(text, str) or len(text) > MAX_INPUT:
        raise ParseError("equation expected")
    cleaned = normalize_text(text)
    cleaned = re.sub(r"^\s*C\s*'?\s*:\s*", "", cleaned)
    if cleaned.count("=") != 1:
        raise ParseError("one equality sign required")
    left, right = cleaned.split("=")
    lhs = PolyParser(left, variables=("x", "y")).parse()
    rhs = PolyParser(right, variables=("x", "y")).parse()
    return lhs - rhs


def split_top(text, separators):
    parts, current, depth = [], [], 0
    for char in text:
        if char in "[{(":
            depth += 1
        elif char in "]})":
            depth -= 1
        if char in separators and depth == 0:
            parts.append("".join(current))
            current = []
        else:
            current.append(char)
    parts.append("".join(current))
    return [part.strip() for part in parts]


def parse_matrix_text(value):
    if isinstance(value, (list, tuple)):
        if value and all(isinstance(row, (list, tuple)) for row in value):
            return [[parse_number(item) for item in row] for row in value]
        raise ParseError("matrix rows expected")
    if not isinstance(value, str) or len(value) > 1200:
        raise ParseError("matrix text expected")
    text = normalize_text(value)
    text = re.sub(r"^\s*[A-Za-z]\s*=\s*", "", text)
    latex_match = re.search(r"\\begin\{([bBpPvV]?matrix|array)\}(?:\{[^}]*\})?(.*?)\\end\{\1\}", text, re.DOTALL)
    if latex_match:
        rows = [row for row in re.split(r"\\\\", latex_match.group(2).strip()) if row.strip()]
        parsed = [[parse_number(cell.strip()) for cell in row.split("&")] for row in rows]
        if len({len(row) for row in parsed}) != 1:
            raise ParseError("ragged matrix")
        return parsed
    if text.startswith("[") and text.endswith("]"):
        inner = text[1:-1].strip()
        if inner.startswith("["):
            parsed = []
            for row in split_top(inner, ","):
                row = row.strip()
                if not (row.startswith("[") and row.endswith("]")):
                    raise ParseError("matrix row brackets")
                parsed.append([parse_number(cell) for cell in split_top(row[1:-1], ",")])
            if len({len(row) for row in parsed}) != 1 or not parsed[0]:
                raise ParseError("ragged matrix")
            return parsed
    if ";" in text:
        rows = [[parse_number(cell) for cell in split_top(row, ",")] for row in text.split(";") if row.strip()]
        if len({len(row) for row in rows}) != 1:
            raise ParseError("ragged matrix")
        return rows
    raise ParseError("matrix notation expected")
