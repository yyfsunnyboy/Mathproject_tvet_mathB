"""Exact operations for general-high sum/difference, double, triple and half angles.

Inputs are exact rationals, radical expressions, or degree measures of special
angles. Outputs stay exact. These functions do not sample variants or grade.
Unit 4 superposition is outside this domain.
"""
from __future__ import annotations

from fractions import Fraction

from sympy import Rational, cos, latex, pi, rad, simplify, sin, sqrt, tan


def tex(value):
    value = simplify(value)
    return latex(value).replace(r"\frac", r"\frac")


def exact_sin_deg(degrees):
    return simplify(sin(rad(Rational(degrees))))


def exact_cos_deg(degrees):
    return simplify(cos(rad(Rational(degrees))))


def exact_tan_deg(degrees):
    degrees = Rational(degrees) % 180
    if degrees == 90:
        raise ValueError("tangent is undefined at 90 degrees")
    return simplify(tan(rad(degrees)))


def sin_sum(sin_a, cos_a, sin_b, cos_b):
    return simplify(sin_a * cos_b + cos_a * sin_b)


def sin_diff(sin_a, cos_a, sin_b, cos_b):
    return simplify(sin_a * cos_b - cos_a * sin_b)


def cos_sum(sin_a, cos_a, sin_b, cos_b):
    return simplify(cos_a * cos_b - sin_a * sin_b)


def cos_diff(sin_a, cos_a, sin_b, cos_b):
    return simplify(cos_a * cos_b + sin_a * sin_b)


def tan_sum(tan_a, tan_b):
    denominator = simplify(1 - tan_a * tan_b)
    if denominator == 0:
        raise ValueError("tangent sum denominator is zero")
    return simplify((tan_a + tan_b) / denominator)


def tan_diff(tan_a, tan_b):
    denominator = simplify(1 + tan_a * tan_b)
    if denominator == 0:
        raise ValueError("tangent difference denominator is zero")
    return simplify((tan_a - tan_b) / denominator)


def missing_ratio(known, function, quadrant):
    """Recover the other sine or cosine from a quadrant.

    quadrant is 1..4. The sign follows that quadrant.
    """
    known = Rational(known)
    other = sqrt(simplify(1 - known ** 2))
    signs = {
        1: {"sin": 1, "cos": 1},
        2: {"sin": 1, "cos": -1},
        3: {"sin": -1, "cos": -1},
        4: {"sin": -1, "cos": 1},
    }
    if quadrant not in signs:
        raise ValueError("quadrant must be 1, 2, 3 or 4")
    if function == "sin":
        return simplify(signs[quadrant]["cos"] * other)
    if function == "cos":
        return simplify(signs[quadrant]["sin"] * other)
    raise ValueError("function must be sin or cos")


def double_angle(sin_theta, cos_theta):
    sin_theta, cos_theta = simplify(sin_theta), simplify(cos_theta)
    sine = simplify(2 * sin_theta * cos_theta)
    cosine = simplify(cos_theta ** 2 - sin_theta ** 2)
    if cosine == 0:
        tangent = None
    else:
        tangent = simplify(sine / cosine)
    return {"sin": sine, "cos": cosine, "tan": tangent}


def sin_double_from_sum(total):
    """sin 2θ from sin θ + cos θ = total, by squaring."""
    return simplify(Rational(total) ** 2 - 1)


def sin_double_from_difference(total):
    """sin 2θ from sin θ - cos θ = total, by squaring."""
    return simplify(1 - Rational(total) ** 2)


def triple_sine(sin_theta):
    value = simplify(sin_theta)
    return simplify(3 * value - 4 * value ** 3)


def half_angle(cos_theta, half_quadrant):
    """Half-angle sine and cosine; radical sign follows the quadrant of θ/2."""
    cos_theta = simplify(cos_theta)
    sine = sqrt(simplify((1 - cos_theta) / 2))
    cosine = sqrt(simplify((1 + cos_theta) / 2))
    signs = {1: (1, 1), 2: (1, -1), 3: (-1, -1), 4: (-1, 1)}
    if half_quadrant not in signs:
        raise ValueError("half-angle quadrant must be 1, 2, 3 or 4")
    ss, cs = signs[half_quadrant]
    sine, cosine = simplify(ss * sine), simplify(cs * cosine)
    tangent = None if cosine == 0 else simplify(sine / cosine)
    return {"sin": sine, "cos": cosine, "tan": tangent}


def line_included_angles(slope_a, slope_b):
    """Acute angle between two lines and its supplement, in degrees.

    Perpendicular lines have tangent denominator zero and included angle 90.
    """
    slope_a, slope_b = simplify(slope_a), simplify(slope_b)
    denominator = simplify(1 + slope_a * slope_b)
    if denominator == 0:
        return (90, 90)
    tangent = simplify(abs((slope_a - slope_b) / denominator))
    from sympy import atan, deg
    acute = simplify(deg(atan(tangent)))
    return (acute, simplify(180 - acute))


def reverse_tangent_beta(tan_alpha, tan_difference):
    """Solve tan(α - β) for tan β, rejecting a zero denominator."""
    tan_alpha, tan_difference = simplify(tan_alpha), simplify(tan_difference)
    denominator = simplify(1 + tan_difference * tan_alpha)
    if denominator == 0:
        raise ValueError("reverse tangent denominator is zero")
    return simplify((tan_alpha - tan_difference) / denominator)


def fraction_tex(value):
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    sign = "-" if value < 0 else ""
    value = abs(value)
    return sign + rf"\frac{{{value.numerator}}}{{{value.denominator}}}"


def rad(degrees):
    from sympy import rad as sympy_rad
    return sympy_rad(Rational(degrees))


SPECIAL_DEGREES = (0, 30, 45, 60, 90, 120, 135, 150, 180)
PI = pi
SQRT = sqrt
