"""Bounded number helpers for U07's exact scalar grammar."""
from __future__ import annotations

from fractions import Fraction

MAX_FACTOR_COMPONENT = 10_000_000


def frac(value) -> Fraction:
    return value if isinstance(value, Fraction) else Fraction(value)


def factorize(n: int) -> dict[int, int]:
    if type(n) is not int or n < 1:
        raise ValueError("positive integer required")
    if n > MAX_FACTOR_COMPONENT:
        raise ValueError("logarithmic argument/base exceeds the supported exact range")
    factors: dict[int, int] = {}
    divisor = 2
    while divisor * divisor <= n:
        while n % divisor == 0:
            factors[divisor] = factors.get(divisor, 0) + 1
            n //= divisor
        divisor += 1 if divisor == 2 else 2
    if n > 1:
        factors[n] = factors.get(n, 0) + 1
    return factors


def rational_log_vector(value) -> dict[int | str, Fraction]:
    """Express log(value) as a rational combination of logarithms of primes."""
    value = frac(value)
    if value <= 0:
        raise ValueError("logarithm argument must be positive")
    vector: dict[int | str, Fraction] = {}
    for prime, exponent in factorize(value.numerator).items():
        vector[prime] = vector.get(prime, Fraction(0)) + exponent
    for prime, exponent in factorize(value.denominator).items():
        vector[prime] = vector.get(prime, Fraction(0)) - exponent
    return {prime: coefficient for prime, coefficient in vector.items() if coefficient}


def valid_base(base) -> bool:
    base = frac(base)
    return base > 0 and base != 1


def exact_log(argument, base) -> Fraction | None:
    """Return log_base(argument) when it is rational, otherwise None."""
    argument = frac(argument)
    base = frac(base)
    if argument <= 0 or not valid_base(base):
        raise ValueError("invalid logarithm")
    top = rational_log_vector(argument)
    bottom = rational_log_vector(base)
    if not top:
        return Fraction(0)
    if not bottom:
        return None
    ratios = []
    for prime in set(top) | set(bottom):
        if bottom.get(prime, 0) == 0:
            if top.get(prime, 0) != 0:
                return None
            continue
        ratios.append(top.get(prime, Fraction(0)) / bottom[prime])
    if ratios and all(ratio == ratios[0] for ratio in ratios):
        return ratios[0]
    return None
