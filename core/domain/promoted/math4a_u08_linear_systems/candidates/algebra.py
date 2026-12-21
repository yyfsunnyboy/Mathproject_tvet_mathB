"""Exact linear algebra and bounded answer parsing for Math4A unit 8.

Expression parsing reuses the restricted grammar in safe_math, copied from
the Math3A unit 10 linear-system parser. It does not call eval or sympify.
"""
from __future__ import annotations

from fractions import Fraction
import re

from .safe_math import ParseError, parse_number, parse_rational, poly_degree

PARAMETERS = ("t", "s", "u", "r", "k", "m", "p", "q", "v", "w")
NO_SOLUTION = {"無解", "沒有解", "無實數解", "沒有實數解", "解不存在"}


def F(value):
    return value if isinstance(value, Fraction) else Fraction(value)


def plain(value):
    value = F(value)
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


def latex_number(value):
    value = F(value)
    if value.denominator == 1:
        return str(value.numerator)
    sign = "-" if value < 0 else ""
    return rf"{sign}\frac{{{abs(value.numerator)}}}{{{value.denominator}}}"


def rref(rows):
    matrix = [[F(value) for value in row] for row in rows]
    if not matrix:
        return matrix, []
    width = len(matrix[0])
    pivots = []
    pivot_row = 0
    for col in range(width):
        found = next((r for r in range(pivot_row, len(matrix)) if matrix[r][col] != 0), None)
        if found is None:
            continue
        matrix[pivot_row], matrix[found] = matrix[found], matrix[pivot_row]
        scale = matrix[pivot_row][col]
        matrix[pivot_row] = [value / scale for value in matrix[pivot_row]]
        for r in range(len(matrix)):
            if r != pivot_row and matrix[r][col] != 0:
                factor = matrix[r][col]
                matrix[r] = [a - factor * b for a, b in zip(matrix[r], matrix[pivot_row])]
        pivots.append(col)
        pivot_row += 1
        if pivot_row == len(matrix):
            break
    return matrix, pivots


def rank(rows):
    return len(rref(rows)[1])


def classify(augmented):
    """Return unique, none, or infinite for a system with three unknowns."""
    augmented = [[F(v) for v in row] for row in augmented]
    coefficient_rank = rank([row[:3] for row in augmented])
    augmented_rank = rank(augmented)
    if coefficient_rank != augmented_rank:
        return "none"
    if coefficient_rank == 3:
        return "unique"
    return "infinite"


def solution(augmented):
    """Return classification and either a unique point or a line (point, direction)."""
    augmented = [[F(v) for v in row] for row in augmented]
    kind = classify(augmented)
    if kind == "none":
        return kind, None
    reduced, pivots = rref(augmented)
    if kind == "unique":
        point = [Fraction(0)] * 3
        for row, col in enumerate(pivots):
            if col < 3:
                point[col] = reduced[row][3]
        return kind, tuple(point)
    free = [col for col in range(3) if col not in pivots]
    if len(free) != 1:
        return "infinite_plane", None
    free_col = free[0]
    point = [Fraction(0)] * 3
    direction = [Fraction(0)] * 3
    direction[free_col] = Fraction(1)
    for row, col in enumerate(pivots):
        if col < 3:
            point[col] = reduced[row][3]
            direction[col] = -reduced[row][free_col]
    return kind, (tuple(point), tuple(direction))


def det3(matrix):
    a, b, c = matrix
    return (
        a[0] * (b[1] * c[2] - b[2] * c[1])
        - a[1] * (b[0] * c[2] - b[2] * c[0])
        + a[2] * (b[0] * c[1] - b[1] * c[0])
    )


def term(coefficient, symbol, first):
    coefficient = F(coefficient)
    if coefficient == 0:
        return ""
    sign = "-" if coefficient < 0 else ("" if first else "+")
    magnitude = abs(coefficient)
    body = symbol if magnitude == 1 else latex_number(magnitude) + symbol
    return sign + body


def equation_latex(row):
    pieces = []
    first = True
    for coefficient, symbol in zip(row[:3], "xyz"):
        piece = term(coefficient, symbol, first)
        if piece:
            pieces.append(piece)
            first = False
    left = "".join(pieces) or "0"
    return f"{left}={latex_number(row[3])}"


def system_latex(rows):
    body = r" \\ ".join(equation_latex(row) for row in rows)
    return r"\(\left\{\begin{array}{l}" + body + r"\end{array}\right.\)"


def matrix_latex(rows):
    body = r" \\ ".join(" & ".join(latex_number(value) for value in row) for row in rows)
    return r"\(\left[\begin{array}{cccc}" + body + r"\end{array}\right]\)"


def affine_text(constant, coefficient, parameter="t"):
    constant, coefficient = F(constant), F(coefficient)
    if coefficient == 0:
        return plain(constant)
    if coefficient == 1:
        variable = parameter
    elif coefficient == -1:
        variable = "-" + parameter
    else:
        variable = plain(coefficient) + parameter
    if constant == 0:
        return variable
    if coefficient > 0:
        return plain(constant) + "+" + variable
    return plain(constant) + variable


def family_texts(point, direction, parameter="t"):
    return [affine_text(point[i], direction[i], parameter) for i in range(3)]


def _normalize(text):
    text = str(text).strip()
    replacements = {
        r"\begin{cases}": "", r"\end{cases}": "", r"\begin{array}{l}": "",
        r"\end{array}": "", r"\left": "", r"\right": "", r"\{": "", r"\}": "",
        r"\(": "", r"\)": "", "$": "", r"\\": ",", "；": ";", "，": ",",
        "＝": "=", "−": "-", "－": "-",
    }
    for source, target in replacements.items():
        text = text.replace(source, target)
    return text.strip()


def is_no_solution(value):
    if not isinstance(value, str):
        return False
    text = re.sub(r"[\s。．.]", "", _normalize(value))
    return text in NO_SOLUTION


def _strip_real_domain(text):
    text = text.replace(r"\in", "∈").replace(r"\mathbb{R}", "ℝ").replace(r"\mathbb R", "ℝ")
    suffix = re.compile(
        r"[,;，]?\s*(?:其中\s*)?([a-z])\s*(?:∈|in)\s*(?:ℝ|R|實數)\s*$"
        r"|[,;，]?\s*(?:其中\s*)?([a-z])\s*(?:為|是)\s*(?:任意)?實數\s*$"
    )
    match = suffix.search(text)
    declared = None
    if match:
        declared = match.group(1) or match.group(2)
        text = text[:match.start()]
    if re.search(r"(?:∈|in)\s*(?:ℤ|ℕ|\\mathbb\{[ZN]\}|整數|正整數)", text):
        raise ParseError("parameter domain is restricted")
    if re.search(r"[a-z]\s*(?:≥|≤|>=|<=|>|<|\\ge|\\le)", text):
        raise ParseError("parameter domain is restricted")
    return text.strip().rstrip(",;"), declared


def parse_affine(text, coordinate):
    """Parse a constant or affine expression in one parameter letter."""
    if not isinstance(text, str) or not text.strip() or len(text) > 240:
        raise ParseError("empty or long expression")
    body = _normalize(text)
    body, declared = _strip_real_domain(body)
    body = re.sub(rf"^\s*{coordinate}\s*=\s*", "", body)
    letters = set(re.findall(r"[a-zA-Z]", re.sub(r"\\[a-zA-Z]+", "", body)))
    letters -= set()
    unknown = letters - set(PARAMETERS)
    if unknown:
        raise ParseError("unexpected variable")
    if len(letters) > 1:
        raise ParseError("more than one parameter")
    parameter = next(iter(letters)) if letters else None
    if declared is not None and parameter is not None and declared != parameter:
        raise ParseError("domain names another parameter")
    renamed = body
    if parameter and parameter not in {"t", "s"}:
        renamed = re.sub(rf"(?<![a-zA-Z]){parameter}(?![a-zA-Z])", "t", body)
        parse_parameter = "t"
    else:
        parse_parameter = parameter
    value, used = parse_rational(renamed, {"t", "s"})
    if poly_degree(value.den) != 0:
        raise ParseError("parameter in denominator")
    denominator = value.den[0]
    coefficients = [item / denominator for item in value.num]
    if poly_degree(coefficients) > 1:
        raise ParseError("expression is not affine")
    constant = coefficients[0] if coefficients else Fraction(0)
    slope = coefficients[1] if len(coefficients) > 1 else Fraction(0)
    if slope != 0 and parameter is None:
        raise ParseError("missing parameter")
    return constant, slope, parameter


def number(value):
    if isinstance(value, bool):
        raise ParseError("boolean")
    if isinstance(value, (int, Fraction)):
        return F(value)
    if not isinstance(value, str) or len(value) > 120:
        raise ParseError("number expected")
    text = _normalize(value)
    text = re.sub(r"^\s*[a-zA-Z]\s*=\s*", "", text)
    text = re.sub(r"(?:天|元|人|支)\s*$", "", text).strip()
    return parse_number(text)


def parse_equation(text):
    if not isinstance(text, str) or len(text) > 240 or text.count("=") != 1:
        raise ParseError("one equation required")
    body = _normalize(text).strip().rstrip(".;。")
    left, right = body.split("=")
    left_value, left_used = parse_rational(left, {"x", "y", "z"})
    right_value, right_used = parse_rational(right, {"x", "y", "z"})
    difference = left_value - right_value
    if poly_degree(difference.den) != 0 or poly_degree(difference.num) > 1:
        raise ParseError("equation is not linear")
    # Evaluate coefficients by substitution through polynomial coefficients.
    # Variables are represented by the parser as the same polynomial variable,
    # so read coefficients by sampling three independent assignments instead.
    coefficients = _linear_coefficients(left, right)
    return coefficients


def _linear_coefficients(left, right):
    """Read coefficients of x, y, z and the constant by exact sampling."""
    samples = []
    for point in ((0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)):
        samples.append(_evaluate_linear(left, point) - _evaluate_linear(right, point))
    base, at_x, at_y, at_z = samples
    coefficients = [at_x - base, at_y - base, at_z - base, -base]
    for point in ((2, 3, 5), (-1, 4, 2)):
        value = _evaluate_linear(left, point) - _evaluate_linear(right, point)
        expected = coefficients[0] * point[0] + coefficients[1] * point[1] + coefficients[2] * point[2] - coefficients[3]
        if value != expected:
            raise ParseError("equation is not linear")
    return coefficients


def _evaluate_linear(expression, point):
    text = expression
    for name, value in zip("xyz", point):
        text = re.sub(rf"(?<![a-zA-Z]){name}(?![a-zA-Z])", f"({plain(value)})", text)
    value, used = parse_rational(text, frozenset())
    if used or poly_degree(value.num) > 0 or poly_degree(value.den) != 0:
        raise ParseError("not numeric after substitution")
    return value.num[0] / value.den[0]


def proportional(left, right):
    left = [F(v) for v in left]
    right = [F(v) for v in right]
    if all(v == 0 for v in left[:3]) or all(v == 0 for v in right[:3]):
        return False
    return all(left[i] * right[j] == left[j] * right[i] for i in range(4) for j in range(i + 1, 4))


def parallel(left, right):
    return all(left[i] * right[j] == left[j] * right[i] for i in range(3) for j in range(i + 1, 3))
