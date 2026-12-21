"""Exact logarithm-function calculations for the Unit 7 candidate.

Variant parameters are chosen from finite tables and checked from the
intended solution. Student submissions are never evaluated here.
"""
from __future__ import annotations

from fractions import Fraction
from math import isqrt


def frac(value) -> Fraction:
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


def reflect_point_across_x_axis(x, y) -> tuple[Fraction, Fraction]:
    return frac(x), -frac(y)


def point_on_common_log(x, y) -> bool:
    x, y = frac(x), frac(y)
    if x <= 0:
        return False
    # 10^y = x, checked exactly for integer y and decimal powers of ten.
    if y.denominator != 1:
        return False
    exponent = y.numerator
    if exponent >= 0:
        return x == 10 ** exponent
    return x * 10 ** (-exponent) == 1


def point_on_scaled_common_log(x, y, coefficient) -> bool:
    """Whether (x, y) lies on y = coefficient * log_10 x, for integer exponent points."""
    x, y, coefficient = frac(x), frac(y), frac(coefficient)
    if x <= 0:
        return False
    if coefficient == 0:
        return y == 0
    return point_on_common_log(x, y / coefficient)


def logarithm_passes_through(base, x, y) -> bool:
    """Exact check that log_base(x) equals integer y for positive integer base."""
    base, x, y = frac(base), frac(x), frac(y)
    if base <= 0 or base == 1 or x <= 0 or y.denominator != 1:
        return False
    exponent = y.numerator
    if exponent >= 0:
        return x == base ** exponent
    return x * base ** (-exponent) == 1


def common_log_sign(argument) -> int:
    argument = frac(argument)
    if argument <= 0:
        raise ValueError("logarithm argument must be positive")
    return (argument > 1) - (argument < 1)


def reflected_log_coefficient(coefficient) -> Fraction:
    """Reflection of y = c log x across the x-axis."""
    return -frac(coefficient)


def inverse_base_of_log(base) -> Fraction:
    base = frac(base)
    if base <= 0 or base == 1:
        raise ValueError("invalid logarithm base")
    return base


def power_log_root(square_root_argument) -> Fraction:
    """log x = 2 log sqrt(n) gives x = n."""
    root = frac(square_root_argument)
    if root <= 0:
        raise ValueError("radical argument must be positive")
    return root


def quotient_equation_root(shift, ratio) -> Fraction:
    """log(x + shift) - log x = log ratio, with x > 0."""
    shift, ratio = frac(shift), frac(ratio)
    if shift <= 0 or ratio <= 1:
        raise ValueError("quotient equation needs positive shift and ratio greater than 1")
    root = shift / (ratio - 1)
    if root <= 0 or root + shift <= 0:
        raise ValueError("root outside the logarithm domain")
    return root


def quadratic_roots(a, b, c) -> tuple[Fraction, ...]:
    a, b, c = frac(a), frac(b), frac(c)
    if a == 0:
        raise ValueError("quadratic coefficient required")
    discriminant = b * b - 4 * a * c
    if discriminant < 0:
        return ()
    numerator = isqrt(discriminant.numerator)
    denominator = isqrt(discriminant.denominator)
    if numerator * numerator != discriminant.numerator or denominator * denominator != discriminant.denominator:
        raise ValueError("variant roots must be rational")
    root = Fraction(numerator, denominator)
    values = {(-b - root) / (2 * a), (-b + root) / (2 * a)}
    return tuple(sorted(values))


def valid_roots(candidates, domain_ok) -> tuple[Fraction, ...]:
    return tuple(value for value in candidates if domain_ok(value))


def product_equation(coefficient, shift, right_argument):
    """coefficient*x*(x-shift) = right_argument."""
    coefficient, shift, right_argument = frac(coefficient), frac(shift), frac(right_argument)
    roots = quadratic_roots(coefficient, -coefficient * shift, -right_argument)
    valid = valid_roots(roots, lambda x: coefficient * x > 0 and x - shift > 0)
    rejected = tuple(value for value in roots if value not in valid)
    return valid, rejected


def difference_equation(upper_shift, lower_shift, ratio) -> tuple[Fraction, ...]:
    """(x + upper_shift)/(x - lower_shift) = ratio."""
    upper_shift, lower_shift, ratio = frac(upper_shift), frac(lower_shift), frac(ratio)
    if ratio == 1:
        raise ValueError("ratio must differ from 1")
    root = (upper_shift + ratio * lower_shift) / (ratio - 1)
    if root + upper_shift <= 0 or root - lower_shift <= 0:
        return ()
    return (root,)


def order_by_arguments(arguments: dict[str, Fraction], *, increasing=True) -> str:
    if len(set(arguments.values())) != len(arguments):
        raise ValueError("comparison arguments must be distinct")
    names = sorted(arguments, key=lambda name: arguments[name], reverse=not increasing)
    return ("<" if increasing else ">").join(names)


def comparison_arguments_ex6(base, arg_a, arg_b, arg_c) -> dict[str, Fraction]:
    """a=log_base arg_a, b=log_(base^2) arg_b^2, c=-log_(1/base) arg_c."""
    base = frac(base)
    if base <= 1:
        raise ValueError("common base must exceed 1")
    return {"a": frac(arg_a), "b": frac(arg_b), "c": frac(arg_c)}


def first_index_strictly_above(initial, ratio, threshold, limit=200) -> int:
    initial, ratio, threshold = frac(initial), frac(ratio), frac(threshold)
    if initial <= 0 or ratio <= 1 or threshold <= 0:
        raise ValueError("growth parameters must be positive and ratio greater than 1")
    value = initial
    for index in range(1, limit + 1):
        if value > threshold:
            if index > 1:
                previous = initial * ratio ** (index - 2)
                if previous > threshold:
                    raise ValueError("previous term already exceeded the threshold")
            return index
        value *= ratio
    raise ValueError("threshold not reached within the bounded search")


def magnitude_ratio(coefficient, magnitude) -> Fraction:
    """y = coefficient * log(x/a). Return x/a when the logarithm is base 10."""
    coefficient, magnitude = frac(coefficient), frac(magnitude)
    if coefficient == 0:
        raise ValueError("coefficient must be nonzero")
    exponent = magnitude / coefficient
    if exponent.denominator != 1 or abs(exponent.numerator) > 12:
        raise ValueError("brightness ratio must be an integer power of ten")
    if exponent >= 0:
        return Fraction(10 ** exponent.numerator)
    return Fraction(1, 10 ** (-exponent.numerator))


def exponential_substitution_solution(constant, multiplier_log_argument, added) -> Fraction:
    """log(10^x + constant) = x/2 + added + log(multiplier).

    With t = 10^(x/2), require a repeated root so the solution is unique.
    """
    constant = frac(constant)
    multiplier = frac(multiplier_log_argument)
    added = frac(added)
    if added.denominator != 1 or not 0 <= added <= 6:
        raise ValueError("added power of ten must be a small nonnegative integer")
        raise ValueError("added power of ten must be a small nonnegative integer")
    linear = (10 ** added.numerator) * multiplier
    # t^2 - linear*t + constant = 0 must be (t - r)^2.
    discriminant = linear * linear - 4 * constant
    if discriminant != 0 or linear <= 0:
        raise ValueError("substitution equation must have one repeated positive root")
    t = linear / 2
    if t * t != constant:
        raise ValueError("repeated root does not match the constant")
    exponent = None
    for candidate in range(-6, 7):
        if t == Fraction(10) ** candidate:
            exponent = candidate
            break
    if exponent is None:
        raise ValueError("repeated root is not an integer power of ten")
    return Fraction(2 * exponent)


def sensitivity_coefficient_text(point_x, point_y, base) -> str:
    """a = point_y / log_base(point_x), kept as an exact change-of-base ratio."""
    point_x, point_y, base = frac(point_x), frac(point_y), frac(base)
    if point_y == 1:
        numerator = "1"
    else:
        numerator = fraction_text(point_y)
    return f"{numerator}/log_{fraction_text(base)} {fraction_text(point_x)}"


def sensitivity_ratio(start, target) -> Fraction:
    """Illuminance ratio when y = a log_2 x changes from start to target.

    The curve passes through (10, 1), so a log_2 10 = 1 and the ratio is
    10^(target - start) when both sensations are measured from that relation.
    """
    difference = frac(target) - frac(start)
    if difference.denominator != 1 or abs(difference.numerator) > 6:
        raise ValueError("sensation change must be a small integer")
    if difference >= 0:
        return Fraction(10 ** difference.numerator)
    return Fraction(1, 10 ** (-difference.numerator))


def log_curve_samples(coefficient, base=10) -> list[list[str]]:
    coefficient = frac(coefficient)
    points = []
    for exponent in range(-1, 3):
        if exponent >= 0:
            x = Fraction(base ** exponent)
        else:
            x = Fraction(1, base ** (-exponent))
        points.append([fraction_text(x), fraction_text(coefficient * exponent)])
    return points
