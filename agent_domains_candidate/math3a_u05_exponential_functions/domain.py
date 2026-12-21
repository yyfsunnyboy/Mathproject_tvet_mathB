"""Exact exponential-function calculations for the Unit 5 candidate.

Uses fractions and integer arithmetic only. Student submissions are never
passed to this module for evaluation.
"""
from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction
from math import gcd, isqrt


def frac(value) -> Fraction:
    return value if isinstance(value, Fraction) else Fraction(value)


def round_half_up(value: Fraction) -> int:
    """Round a nonnegative rational to the nearest integer, halves away from zero."""
    value = frac(value)
    if value < 0:
        return -round_half_up(-value)
    return _round(value)


def _round(value: Fraction) -> int:
    quotient, remainder = divmod(value.numerator, value.denominator)
    return quotient + (1 if 2 * remainder >= value.denominator else 0)


def decimal_round_half_up(value: Fraction) -> int:
    scaled = Decimal(value.numerator) / Decimal(value.denominator)
    return int(scaled.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def simple_interest(principal: Fraction, rate: Fraction, years: int) -> Fraction:
    return frac(principal) * (1 + frac(rate) * years)


def compound_interest(principal: Fraction, rate: Fraction, years: int) -> Fraction:
    return frac(principal) * (1 + frac(rate)) ** years


def compound_rounded(principal, rate, years: int) -> int:
    return decimal_round_half_up(compound_interest(principal, rate, years))


def simple_rounded(principal, rate, years: int) -> int:
    return decimal_round_half_up(simple_interest(principal, rate, years))


def interest_difference(principal, rate, years: int) -> int:
    return round_half_up(compound_interest(principal, rate, years) - simple_interest(principal, rate, years))


def half_life_remaining(initial: Fraction, half_life: Fraction, elapsed: Fraction) -> Fraction:
    ratio = frac(elapsed) / frac(half_life)
    if ratio.denominator != 1 or ratio < 0:
        raise ValueError("elapsed time must be a nonnegative whole number of half-lives")
    return frac(initial) / (2 ** ratio.numerator)


def half_lives_for_fraction(remaining_fraction: Fraction) -> int:
    """Number n such that remaining_fraction == (1/2)^n."""
    remaining_fraction = frac(remaining_fraction)
    if remaining_fraction <= 0 or remaining_fraction > 1 or remaining_fraction.numerator != 1:
        raise ValueError("remaining fraction must be a unit fraction")
    n = remaining_fraction.denominator.bit_length() - 1
    if 2 ** n != remaining_fraction.denominator:
        raise ValueError("remaining fraction must be a power of 1/2")
    return n


def strict_decay_threshold(initial, limit, half_life, *, remaining_fraction=None) -> Fraction:
    """Time T where amount < limit exactly when elapsed time > T, for dyadic ratios."""
    if remaining_fraction is None:
        remaining_fraction = frac(limit) / frac(initial)
    return frac(half_life) * half_lives_for_fraction(remaining_fraction)


def inverse_half_life_time(initial, remaining, half_life) -> Fraction:
    return frac(half_life) * half_lives_for_fraction(frac(remaining) / frac(initial))


def other_half_life(known_half_life, elapsed, mass_ratio_known_over_other) -> Fraction:
    """Same initial masses; after elapsed, known mass = ratio * other mass.

    Returns the other substance's half-life.
    """
    known_periods = frac(elapsed) / frac(known_half_life)
    if known_periods.denominator != 1:
        raise ValueError("elapsed time must be a whole number of known half-lives")
    known_remaining = Fraction(1, 2 ** known_periods.numerator)
    other_remaining = known_remaining / frac(mass_ratio_known_over_other)
    periods = half_lives_for_fraction(other_remaining)
    return frac(elapsed) / periods


def growth_factor(multiplier, period: int) -> tuple[Fraction, int]:
    """Return (radicand, index) for the positive root a with a**period == multiplier.

    The root is returned as an exact radical description rather than a float.
    """
    multiplier = frac(multiplier)
    if period <= 0 or multiplier <= 0:
        raise ValueError("positive multiplier and period required")
    return multiplier, period


def simplify_radical(radicand: Fraction, index: int) -> tuple[Fraction, Fraction, int]:
    """Write radicand**(1/index) as coefficient * root**index of inside.

    Only square roots of integer radicands are simplified here; higher roots
    stay unsimplified unless they are perfect powers.
    """
    radicand = frac(radicand)
    if index == 1:
        return radicand, Fraction(1), 1
    if radicand.denominator != 1:
        return Fraction(1), radicand, index
    n = radicand.numerator
    if index == 2:
        outside = 1
        inside = n
        factor = 2
        while factor * factor <= inside:
            while inside % (factor * factor) == 0:
                inside //= factor * factor
                outside *= factor
            factor += 1
        return Fraction(outside), Fraction(inside), 2
    root = round(n ** (1 / index))
    for candidate in range(max(0, root - 2), root + 3):
        if candidate ** index == n:
            return Fraction(candidate), Fraction(1), 1
    return Fraction(1), Fraction(n), index


def quadratic_roots(a: Fraction, b: Fraction, c: Fraction) -> list[Fraction]:
    """Exact rational roots of a*t^2 + b*t + c when the discriminant is a square."""
    a, b, c = frac(a), frac(b), frac(c)
    disc = b * b - 4 * a * c
    if disc < 0:
        return []
    if disc.denominator != 1 or isqrt(disc.numerator) ** 2 != disc.numerator:
        raise ValueError("candidate generator expects rational quadratic roots")
    root = Fraction(isqrt(disc.numerator))
    return sorted({(-b - root) / (2 * a), (-b + root) / (2 * a)})


def positive_substitute_exponents(base: int, roots: list[Fraction]) -> list[Fraction]:
    """Convert positive substitution roots t = base**x into exponents x."""
    result = []
    for root in roots:
        if root <= 0:
            continue
        exponent = log_exact(root, base)
        if exponent is None:
            raise ValueError("substitution root is not an integer power of the base")
        result.append(exponent)
    return sorted(result)


def log_exact(value: Fraction, base: int) -> Fraction | None:
    """Exact logarithm when value is base raised to a rational with small denominator."""
    value = frac(value)
    if value <= 0 or base <= 1:
        return None
    for denominator in range(1, 13):
        for numerator in range(-60, 61):
            exponent = Fraction(numerator, denominator)
            if power_rational(Fraction(base), exponent) == value:
                return exponent
    return None


def power_rational(base: Fraction, exponent: Fraction) -> Fraction | None:
    base = frac(base)
    exponent = frac(exponent)
    if exponent.denominator == 1:
        return base ** exponent.numerator
    if base.denominator != 1 or base.numerator < 0:
        return None
    root = round(base.numerator ** (1 / exponent.denominator))
    for candidate in range(max(0, root - 2), root + 3):
        if candidate ** exponent.denominator == base.numerator:
            return Fraction(candidate) ** exponent.numerator
    return None


def compare_powers(base: Fraction, exponents: dict[str, Fraction]) -> list[str]:
    """Order labels from largest value to smallest value of base**exponent."""
    base = frac(base)
    if base <= 0 or base == 1:
        raise ValueError("exponential base must be positive and different from 1")
    ordered = sorted(exponents, key=lambda name: exponents[name], reverse=base > 1)
    return ordered


def ordering_text(order: list[str]) -> str:
    return ">".join(order)


def reflection_base(base: Fraction) -> Fraction:
    """Base of the graph symmetric to y=base**x about the y-axis."""
    base = frac(base)
    if base <= 0 or base == 1:
        raise ValueError("invalid exponential base")
    return 1 / base


def interval_from_quadratic(roots: list[Fraction], *, opens_upward: bool, strict: bool, want_positive_region: bool):
    """Solution of a quadratic inequality with two distinct rational roots.

    Returns intervals as (low, low_closed, high, high_closed), infinities as None.
    """
    if len(roots) != 2 or roots[0] == roots[1]:
        raise ValueError("two distinct roots required")
    low, high = sorted(roots)
    between = opens_upward != want_positive_region
    closed = not strict
    if between:
        return [(low, closed, high, closed)]
    return [(None, False, low, closed), (high, closed, None, False)]


def reduced_fraction_text(value: Fraction) -> str:
    value = frac(value)
    if value.denominator == 1:
        return str(value.numerator)
    sign = "-" if value < 0 else ""
    return f"{sign}{abs(value.numerator)}/{value.denominator}"


def gcd_pair(a: int, b: int) -> int:
    return gcd(a, b)
