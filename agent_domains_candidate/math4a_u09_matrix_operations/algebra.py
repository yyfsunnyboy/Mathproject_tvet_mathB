"""Exact matrix arithmetic and matrix-answer parsing for Math4A unit 9."""
from __future__ import annotations

from fractions import Fraction
import re

from .safe_math import ParseError, parse_number


def F(value):
    if isinstance(value, Fraction):
        return value
    if isinstance(value, bool):
        raise ValueError("boolean is not a matrix entry")
    return Fraction(value)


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


def shape(matrix):
    if not matrix or not matrix[0]:
        raise ValueError("empty matrix")
    width = len(matrix[0])
    if any(len(row) != width for row in matrix):
        raise ValueError("ragged matrix")
    return len(matrix), width


def matrix(values):
    shape(values)
    return [[F(value) for value in row] for row in values]


def matrix_latex(values, name=None):
    rows = r" \\ ".join(" & ".join(latex_number(value) for value in row) for row in values)
    body = r"\left[ \begin{array}{" + "c" * len(values[0]) + "}" + rows + r"\end{array} \right]"
    if name:
        body = name + "=" + body
    return r"\(" + body + r"\)"


def add(left, right):
    if shape(left) != shape(right):
        raise ValueError("addition requires equal shapes")
    return [[F(a) + F(b) for a, b in zip(row_a, row_b)] for row_a, row_b in zip(left, right)]


def sub(left, right):
    return add(left, scale(-1, right))


def scale(factor, values):
    return [[F(factor) * F(value) for value in row] for row in values]


def mul(left, right):
    if shape(left)[1] != shape(right)[0]:
        return None
    right_columns = list(zip(*right))
    return [[sum((F(a) * F(b) for a, b in zip(row, column)), F(0)) for column in right_columns] for row in left]


def power(values, exponent):
    if shape(values)[0] != shape(values)[1] or exponent < 1:
        raise ValueError("power requires a square matrix and positive exponent")
    result = [[F(value) for value in row] for row in values]
    for _ in range(exponent - 1):
        result = mul(result, values)
    return result


def identity(size):
    return [[F(1 if i == j else 0) for j in range(size)] for i in range(size)]


def det2(values):
    if shape(values) != (2, 2):
        raise ValueError("second-order determinant requires 2x2")
    return F(values[0][0]) * F(values[1][1]) - F(values[0][1]) * F(values[1][0])


def inverse2(values):
    determinant = det2(values)
    if determinant == 0:
        return None
    return [
        [F(values[1][1]) / determinant, -F(values[0][1]) / determinant],
        [-F(values[1][0]) / determinant, F(values[0][0]) / determinant],
    ]


def equal(left, right):
    return shape(left) == shape(right) and all(
        F(a) == F(b) for row_a, row_b in zip(left, right) for a, b in zip(row_a, row_b)
    )


def transpose(values):
    return [list(column) for column in zip(*values)]


def nested_text(values):
    return "[" + ",".join("[" + ",".join(plain(value) for value in row) + "]" for row in values) + "]"


def parse_entry(value):
    if isinstance(value, bool):
        raise ParseError("boolean")
    if isinstance(value, (int, Fraction)):
        return F(value)
    if not isinstance(value, str) or len(value) > 160:
        raise ParseError("entry expected")
    text = value.strip().replace("−", "-").replace("－", "-")
    text = text.replace(r"\(", "").replace(r"\)", "").replace("$", "").strip()
    if not text:
        raise ParseError("empty entry")
    return parse_number(text)


def _split_top(text, separators):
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
    """Parse a matrix written with brackets, LaTeX, or rows separated by semicolons.

    Returns rows of Fractions. Shape is preserved, so a transposed answer differs.
    """
    if isinstance(value, (list, tuple)):
        if value and all(isinstance(row, (list, tuple)) for row in value):
            return [[parse_entry(item) for item in row] for row in value]
        raise ParseError("matrix rows expected")
    if not isinstance(value, str) or len(value) > 1200:
        raise ParseError("matrix text expected")
    text = value.strip().replace("−", "-").replace("－", "-")
    text = re.sub(r"^\s*[A-Za-z](?:\s*\^\s*\{?\s*-?\s*\d+\s*\}?)?\s*=\s*", "", text)
    text = text.replace(r"\(", "").replace(r"\)", "").replace("$", "").strip()
    text = text.replace(r"\left", "").replace(r"\right", "")
    latex = re.search(r"\\begin\{([bBpPvV]?matrix|array)\}(?:\{[^}]*\})?(.*?)\\end\{\1\}", text, re.DOTALL)
    if latex:
        body = latex.group(2).strip()
        rows = [row for row in re.split(r"\\\\", body) if row.strip()]
        parsed = [[parse_entry(cell.strip()) for cell in row.split("&")] for row in rows]
        if len({len(row) for row in parsed}) != 1:
            raise ParseError("ragged matrix")
        return parsed
    text = text.strip()
    if text.startswith("[") and text.endswith("]"):
        inner = text[1:-1].strip()
        if inner.startswith("["):
            rows = _split_top(inner, ",")
            parsed = []
            for row in rows:
                row = row.strip()
                if not (row.startswith("[") and row.endswith("]")):
                    raise ParseError("matrix row brackets")
                parsed.append([parse_entry(cell) for cell in _split_top(row[1:-1], ",")])
            if len({len(row) for row in parsed}) != 1 or not parsed[0]:
                raise ParseError("ragged matrix")
            return parsed
        # A single bracketed list is a row vector only.
        return [[parse_entry(cell) for cell in _split_top(inner, ",")]]
    if ";" in text:
        rows = [[parse_entry(cell) for cell in _split_top(row, ", ")] for row in text.split(";") if row.strip()]
        if len({len(row) for row in rows}) != 1:
            raise ParseError("ragged matrix")
        return rows
    raise ParseError("matrix notation expected")


def parse_identity_multiple(value):
    """Return k when text represents k I, including k I_2."""
    if not isinstance(value, str):
        return None
    text = value.strip().replace("−", "-").replace("－", "-")
    text = text.replace(r"\(", "").replace(r"\)", "").replace("$", "")
    text = text.replace(r"\cdot", "").replace(r"\times", "").replace("·", "").replace("*", "")
    text = re.sub(r"^\s*A\s*\^\s*\{?\s*\d+\s*\}?\s*=\s*", "", text)
    text = re.sub(r"\s+", "", text)
    text = text.replace("I_{2}", "I").replace("I_2", "I")
    match = re.fullmatch(r"([+-]?(?:\d+(?:/\d+)?|\\frac\{[+-]?\d+\}\{\d+\})?)I", text)
    if not match:
        return None
    coefficient = match.group(1)
    if coefficient in ("", "+"):
        return F(1)
    if coefficient == "-":
        return F(-1)
    try:
        return parse_entry(coefficient)
    except (ParseError, ValueError, ZeroDivisionError):
        return None
