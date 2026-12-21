"""Exact vector-operation calculations for the Unit 9 candidate.

Variant parameters come from finite tables. Student submissions are never
evaluated here. Arithmetic uses fractions and integer square factors only.
"""
from __future__ import annotations

from fractions import Fraction
from math import gcd, isqrt


def frac(value) -> Fraction:
    if isinstance(value, bool):
        raise ValueError("boolean is not a number")
    return value if isinstance(value, Fraction) else Fraction(value)


def fraction_text(value) -> str:
    value = frac(value)
    if value.denominator == 1:
        return str(value.numerator)
    sign = "-" if value < 0 else ""
    return f"{sign}{abs(value.numerator)}/{value.denominator}"


def tex_fraction(value) -> str:
    value = frac(value)
    if value.denominator == 1:
        return str(value.numerator)
    sign = "-" if value < 0 else ""
    return rf"{sign}\frac{{{abs(value.numerator)}}}{{{value.denominator}}}"


def point(x, y) -> tuple[Fraction, Fraction]:
    return frac(x), frac(y)


def add(u, v):
    return u[0] + v[0], u[1] + v[1]


def sub(u, v):
    return u[0] - v[0], u[1] - v[1]


def scale(k, u):
    k = frac(k)
    return k * u[0], k * u[1]


def dot(u, v) -> Fraction:
    return u[0] * v[0] + u[1] * v[1]


def norm_squared(u) -> Fraction:
    return dot(u, u)


def displacement(start, end):
    """Vector from start to end, preserving orientation."""
    return sub(end, start)


COS = {
    0: Fraction(1),
    30: None,
    45: None,
    60: Fraction(1, 2),
    90: Fraction(0),
    120: Fraction(-1, 2),
    135: None,
    150: None,
    180: Fraction(-1),
}


def dot_from_angle(length_a, length_b, degrees: int) -> Fraction:
    cosine = COS.get(degrees)
    if cosine is None:
        raise ValueError("angle cosine is not rational in this table")
    return frac(length_a) * frac(length_b) * cosine


def simplified_radical(square: Fraction) -> tuple[Fraction, int]:
    """Write sqrt(square) as coefficient * sqrt(radicand), radicand square-free."""
    square = frac(square)
    if square < 0:
        raise ValueError("length squared cannot be negative")
    if square == 0:
        return Fraction(0), 1
    numerator = square.numerator
    denominator = square.denominator
    outside_num = 1
    outside_den = 1
    factor = 2
    while factor * factor <= numerator:
        while numerator % (factor * factor) == 0:
            numerator //= factor * factor
            outside_num *= factor
        factor += 1
    factor = 2
    while factor * factor <= denominator:
        while denominator % (factor * factor) == 0:
            denominator //= factor * factor
            outside_den *= factor
        factor += 1
    inside = numerator * denominator
    outside = Fraction(outside_num, outside_den * denominator)
    extra = 1
    factor = 2
    while factor * factor <= inside:
        while inside % (factor * factor) == 0:
            inside //= factor * factor
            extra *= factor
        factor += 1
    return outside * extra, inside


def radical_text(square) -> str:
    coefficient, radicand = simplified_radical(frac(square))
    if radicand == 1:
        return fraction_text(coefficient)
    if coefficient == 1:
        return f"sqrt({radicand})"
    if coefficient.denominator == 1:
        return f"{coefficient.numerator}sqrt({radicand})"
    return f"{coefficient.numerator}sqrt({radicand})/{coefficient.denominator}"


def tex_radical(square) -> str:
    coefficient, radicand = simplified_radical(frac(square))
    if radicand == 1:
        return tex_fraction(coefficient)
    root = rf"\sqrt{{{radicand}}}"
    if coefficient == 1:
        return root
    sign = "-" if coefficient < 0 else ""
    magnitude = abs(coefficient)
    if magnitude.denominator == 1:
        return f"{sign}{magnitude.numerator}{root}"
    return rf"{sign}\frac{{{magnitude.numerator}{root}}}{{{magnitude.denominator}}}"


def norm_text(u) -> str:
    return radical_text(norm_squared(u))


def pair_text(u) -> list[str]:
    return [fraction_text(u[0]), fraction_text(u[1])]


def projection_vector(a, b):
    """Orthogonal projection of a onto the direction of nonzero b."""
    denominator = norm_squared(b)
    if denominator == 0:
        raise ValueError("projection direction must be nonzero")
    return scale(dot(a, b) / denominator, b)


def projection_length(a, b) -> str:
    """Unsigned length of the orthogonal projection vector."""
    return radical_text(norm_squared(projection_vector(a, b)))


def scalar_projection(a, b) -> Fraction:
    """Signed scalar component; distinct from the projection vector."""
    length_sq = norm_squared(b)
    if length_sq == 0:
        raise ValueError("projection direction must be nonzero")
    return dot(a, b) / length_sq


def perpendicular(u, v) -> bool:
    return dot(u, v) == 0 and norm_squared(u) > 0 and norm_squared(v) > 0


def parallel(u, v) -> bool:
    if norm_squared(u) == 0 or norm_squared(v) == 0:
        return False
    return u[0] * v[1] - u[1] * v[0] == 0


def angle_from_cosine(cosine: Fraction):
    table = {
        Fraction(1): 0,
        Fraction(1, 2): 60,
        Fraction(0): 90,
        Fraction(-1, 2): 120,
        Fraction(-1): 180,
    }
    if cosine not in table:
        raise ValueError("cosine is outside the exact degree table")
    return table[cosine]


def coordinate_angle(u, v) -> int:
    """Angle in degrees for coordinate pairs whose cosine is in the table."""
    product = norm_squared(u) * norm_squared(v)
    if product <= 0:
        raise ValueError("angle requires nonzero vectors")
    coefficient, radicand = simplified_radical(product)
    cosine_num = dot(u, v)
    if radicand == 1:
        return angle_from_cosine(cosine_num / coefficient)
    # cos = dot / (coefficient * sqrt(radicand))
    if radicand == 2 and coefficient != 0:
        ratio = cosine_num / coefficient
        if ratio == 1:
            return 45
        if ratio == -1:
            return 135
    raise ValueError("coordinate angle is outside the exact degree table")


def triangle_dot(side_ab, side_bc, side_ca):
    """AB·AC and AB·BC from the three side lengths, preserving direction."""
    ab, bc, ca = map(frac, (side_ab, side_bc, side_ca))
    if min(ab, bc, ca) <= 0 or ab + bc <= ca or ab + ca <= bc or bc + ca <= ab:
        raise ValueError("side lengths do not form a triangle")
    first = (ab * ab + ca * ca - bc * bc) / 2
    # AB and BC meet at B with angle 180° - angle ABC.
    second = -(ab * ab + bc * bc - ca * ca) / 2
    return first, second


def combination_dot_and_length(length_a, length_b, degrees, p, q, r, s, length_p, length_q):
    """(p a + q b)·(r a + s b) and |length_p a + length_q b|."""
    ab = dot_from_angle(length_a, length_b, degrees)
    aa = frac(length_a) ** 2
    bb = frac(length_b) ** 2
    value = p * r * aa + (p * s + q * r) * ab + q * s * bb
    square = length_p ** 2 * aa + 2 * length_p * length_q * ab + length_q ** 2 * bb
    return frac(value), radical_text(square)


def perpendicular_parameter(a, b_builder_dot):
    return b_builder_dot


def cauchy_minimum_square(linear_coefficients, target, weights):
    """Minimum of sum(weights_i * z_i^2) under sum(linear_i * z_i) = target.

    Returns the minimum and the attaining point of the original variables.
    """
    # Handled by callers for the specific textbook forms.
    raise NotImplementedError


def linear_extrema_on_circle(radius_squared, coeff_x, coeff_y, constant=0):
    """Maximum and minimum of coeff_x*x + coeff_y*y + constant on x^2+y^2=r^2."""
    radius_squared = frac(radius_squared)
    coeff_x, coeff_y, constant = frac(coeff_x), frac(coeff_y), frac(constant)
    bound_squared = radius_squared * (coeff_x * coeff_x + coeff_y * coeff_y)
    bound = radical_text(bound_squared)
    coefficient, radicand = simplified_radical(bound_squared)
    if radicand != 1:
        raise ValueError("extremum is not rational")
    maximum = coefficient + constant
    minimum = -coefficient + constant
    # Equality point for the maximum: (x, y) parallel to (coeff_x, coeff_y).
    scale_factor = coefficient / (coeff_x * coeff_x + coeff_y * coeff_y)
    max_point = (scale_factor * coeff_x, scale_factor * coeff_y)
    min_point = (-max_point[0], -max_point[1])
    return maximum, minimum, max_point, min_point


def line_angle_cosines(n1, n2):
    """Cosines of the two angles between lines with the given normals."""
    product = norm_squared(n1) * norm_squared(n2)
    coefficient, radicand = simplified_radical(product)
    value = abs(dot(n1, n2))
    if radicand == 1:
        positive = fraction_text(value / coefficient)
    else:
        numerator = value
        denominator_coefficient = coefficient
        # value / (coefficient * sqrt(radicand)) = value * sqrt(radicand) / (coefficient * radicand)
        unrationalized = Fraction(numerator, denominator_coefficient)
        if unrationalized == 1:
            positive = f"1/sqrt({radicand})"
        else:
            reduced = Fraction(numerator, denominator_coefficient * radicand)
            if reduced == 1:
                positive = f"sqrt({radicand})"
            elif reduced.denominator == 1:
                positive = f"{reduced.numerator}sqrt({radicand})"
            else:
                positive = f"{reduced.numerator}sqrt({radicand})/{reduced.denominator}"
    if positive == "0":
        return ["0"]
    return [positive, "-" + positive]


def reduce_fraction(numerator, denominator):
    g = gcd(int(numerator), int(denominator))
    return int(numerator) // g, int(denominator) // g
