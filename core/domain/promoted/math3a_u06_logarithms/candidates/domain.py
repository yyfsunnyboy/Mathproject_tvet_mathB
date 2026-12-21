"""Exact logarithm calculations for the Unit 6 candidate.

Generation uses integers, fractions, and prime factorizations. Student
submissions are never evaluated by this module.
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


def factorize(n: int) -> dict[int, int]:
    if type(n) is not int or n < 1:
        raise ValueError("positive integer required")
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


def log_text(argument, base, *, common=False) -> str:
    argument = frac(argument)
    base = frac(base)
    exact = exact_log(argument, base)
    if exact is not None:
        return fraction_text(exact)
    arg = fraction_text(argument)
    if common or base == 10:
        return f"log {arg}"
    return f"log_{fraction_text(base)} {arg}"


def integer_power(base: int, exponent: int) -> int:
    if type(base) is not int or type(exponent) is not int or base <= 0 or exponent < 0:
        raise ValueError("nonnegative integer exponent and positive integer base required")
    return base ** exponent


def digit_count(value: int) -> int:
    if type(value) is not int or value <= 0:
        raise ValueError("positive integer required")
    return len(str(value))


def leading_digit(value: int) -> int:
    if type(value) is not int or value <= 0:
        raise ValueError("positive integer required")
    return int(str(value)[0])


def power_digit_count(base: int, exponent: int) -> int:
    return digit_count(integer_power(base, exponent))


def product_power_digits(factors: list[tuple[int, int]]) -> tuple[int, int]:
    value = 1
    for base, exponent in factors:
        value *= integer_power(base, exponent)
    return digit_count(value), leading_digit(value)


def decimal_power_position(numerator_base: int, exponent: int, decimal_places: int) -> tuple[int, int]:
    """First nonzero decimal place and that digit for numerator_base**exponent / 10**decimal_places."""
    numerator = integer_power(numerator_base, exponent)
    digits = digit_count(numerator)
    if digits > decimal_places:
        raise ValueError("value is not smaller than 1")
    position = decimal_places - digits + 1
    return position, leading_digit(numerator)


def round_one_decimal(value: Fraction) -> Fraction:
    """Round a nonnegative rational to one decimal place, halves away from zero."""
    value = frac(value)
    if value < 0:
        return -round_one_decimal(-value)
    scaled = value * 10
    quotient, remainder = divmod(scaled.numerator, scaled.denominator)
    if 2 * remainder >= scaled.denominator:
        quotient += 1
    return Fraction(quotient, 10)


def round_sqrt_one_decimal(radicand: Fraction) -> Fraction:
    """Round sqrt(radicand) to one decimal, using integer comparisons only."""
    radicand = frac(radicand)
    if radicand < 0:
        raise ValueError("radicand must be nonnegative")
    # Find the largest integer m with (m/10)^2 <= radicand, then compare midpoint.
    low = 0
    high = isqrt(radicand.numerator * 100 // radicand.denominator) + 2
    while low < high:
        mid = (low + high + 1) // 2
        if Fraction(mid * mid, 100) <= radicand:
            low = mid
        else:
            high = mid - 1
    midpoint = Fraction(2 * low + 1, 20)
    if radicand >= midpoint * midpoint:
        low += 1
    return Fraction(low, 10)


def decimal_text(value: Fraction, places: int = 1) -> str:
    value = frac(value)
    scaled = value * (10 ** places)
    if scaled.denominator != 1:
        raise ValueError("value does not terminate at the requested decimal place")
    sign = "-" if scaled < 0 else ""
    digits = str(abs(scaled.numerator)).rjust(places + 1, "0")
    return f"{sign}{digits[:-places]}.{digits[-places:]}"


def tsunami_height_radicand(level: Fraction, constant: Fraction = Fraction(1, 2), base: int = 2) -> tuple[Fraction, int]:
    """For I = constant + log_base H, return H as base ** exponent.

    Returns (radicand, root index) only when the exponent is an integer multiple of 1/2
    or an integer; otherwise returns the rational exponent separately by raising.
    """
    exponent = frac(level) - frac(constant)
    return exponent, base


def tsunami_height_rounded(level, constant=Fraction(1, 2), base: int = 2) -> Fraction:
    exponent = frac(level) - frac(constant)
    if base != 2:
        raise ValueError("this exact rounding helper supports base 2")
    twice = exponent * 2
    if twice.denominator != 1:
        raise ValueError("exponent must be a multiple of one half")
    twice = twice.numerator
    if twice % 2 == 0:
        return round_one_decimal(Fraction(2) ** (twice // 2))
    # 2^(m/2) = sqrt(2^m)
    return round_sqrt_one_decimal(Fraction(2) ** twice)


def tsunami_ratio(high_level, low_level, base: int = 2) -> Fraction:
    difference = frac(high_level) - frac(low_level)
    if difference.denominator != 1 or difference < 0:
        raise ValueError("level difference must be a nonnegative integer")
    return Fraction(base) ** difference.numerator


def arithmetic_index(first: int, difference: int, middle_index: int) -> int:
    """Index k where log a_1, log a_middle, log a_k form an arithmetic sequence."""
    a1 = first
    am = first + (middle_index - 1) * difference
    if a1 <= 0 or am <= 0 or difference == 0:
        raise ValueError("positive sequence terms required")
    target = Fraction(am * am, a1)
    # The target must be the sequence term first + (k - 1) * difference.
    offset = (target - first) / difference
    if offset.denominator != 1 or offset < 0:
        raise ValueError("target term is not at an integer index of the arithmetic sequence")
    index = offset.numerator + 1
    if Fraction(first) + (index - 1) * difference != target:
        raise ValueError("target term does not match the arithmetic sequence")
    return index


def root_log_exponent(base: int, radicand_power: int, root_index: int) -> Fraction:
    """Exact value of log_base(root_index-th root of base**radicand_power)."""
    if base <= 1 or root_index < 2 or radicand_power < 1:
        raise ValueError("invalid radical logarithm")
    return Fraction(radicand_power, root_index)


def require_rational_log(argument, base) -> Fraction:
    value = exact_log(argument, base)
    if value is None:
        raise ValueError("logarithm is not a rational number")
    return value


def geometric_log_combination(ratio_log10: Fraction, coefficients: tuple[int, int, int]) -> Fraction:
    """Value of c1 log a1 + c2 log a2 + c3 log a3 for a geometric sequence.

    ratio_log10 is log10 of the common ratio. The initial term cancels when
    the coefficients sum to zero.
    """
    c1, c2, c3 = coefficients
    if c1 + c2 + c3 != 0:
        raise ValueError("initial term does not cancel")
    return ratio_log10 * (c2 + 2 * c3)


def quadratic_positive_root(a, b, c) -> Fraction:
    a, b, c = frac(a), frac(b), frac(c)
    disc = b * b - 4 * a * c
    if disc < 0 or disc.denominator != 1 or isqrt(disc.numerator) ** 2 != disc.numerator:
        raise ValueError("expected rational roots")
    root = Fraction(isqrt(disc.numerator))
    roots = [(-b - root) / (2 * a), (-b + root) / (2 * a)]
    positive = sorted({item for item in roots if item > 0})
    if len(positive) != 1:
        raise ValueError("expected exactly one positive substitution root")
    return positive[0]


def power_ratio_from_log_difference(base, difference) -> Fraction:
    """a/b when log_base(a) - log_base(b) = difference."""
    base = frac(base)
    difference = frac(difference)
    if not valid_base(base):
        raise ValueError("invalid base")
    if difference.denominator != 1:
        raise ValueError("integer difference expected")
    if base.denominator != 1:
        # base = sqrt(integer) is represented by passing the squared base separately.
        raise ValueError("use radical base helper")
    return base ** difference.numerator


def radical_base_ratio(radicand: int, difference: int) -> Fraction:
    """Ratio when the logarithm base is sqrt(radicand) and the difference is integer."""
    if difference % 2:
        power = Fraction(radicand) ** (difference // 2) * Fraction(radicand)
        # sqrt(r)^difference = r^(difference/2)
        raise ValueError("odd difference leaves a radical")
    return Fraction(radicand) ** (difference // 2)


def probability_base(arguments: tuple[int, int, int]) -> Fraction:
    """Solve sum 1/log_k(a_i) = 1, i.e. sum log_{a_i}(k) = 1."""
    if len(arguments) != 3 or len(set(arguments)) != 3:
        raise ValueError("three distinct probability arguments are required")
    vectors = [rational_log_vector(argument) for argument in arguments]
    # All arguments are powers of one prime in the source family.
    primes = set().union(*[set(vector) for vector in vectors])
    if len(primes) != 1 or any(len(vector) != 1 for vector in vectors):
        raise ValueError("arguments must share one prime base")
    prime = next(iter(primes))
    coefficient = sum((1 / vector[prime] for vector in vectors), Fraction(0))
    # sum log_{a_i} k = log_prime(k) * coefficient = 1
    exponent = 1 / coefficient
    if exponent.denominator != 1 or exponent <= 0:
        raise ValueError("base is not an integer power")
    result = Fraction(prime) ** exponent.numerator
    if result <= 1:
        raise ValueError("logarithm base k must be greater than 1")
    probabilities = [exponent / vector[prime] for vector in vectors]
    if any(not (0 < probability < 1) for probability in probabilities):
        raise ValueError("each probability must lie strictly between 0 and 1")
    if sum(probabilities, Fraction(0)) != 1:
        raise ValueError("probabilities must sum to 1")
    return result


def learning_curve(base: Fraction, n: int) -> Fraction:
    exponent = exact_log(n, 2)
    if exponent is None or exponent.denominator != 1:
        raise ValueError("n must be an integer power of 2")
    return frac(base) ** exponent.numerator


def learning_curve_ratio(base: Fraction, first: int, second: int) -> Fraction:
    exponent = exact_log(Fraction(first, second), 2)
    if exponent is None:
        raise ValueError("ratio of counts must be a power of 2")
    if exponent.denominator != 1:
        # (base)^(p/q)
        if exponent.denominator == 2:
            raise ValueError("fractional ratio unsupported")
        raise ValueError("unsupported exponent")
    return frac(base) ** exponent.numerator
