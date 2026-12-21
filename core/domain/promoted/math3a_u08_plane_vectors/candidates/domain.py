"""Exact plane-vector calculations for the Unit 8 candidate.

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


def displacement(start, end):
    """Vector from start to end, preserving orientation."""
    return sub(end, start)


def norm_squared(u) -> Fraction:
    return u[0] * u[0] + u[1] * u[1]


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
    # sqrt(n/d) = sqrt(n*d)/d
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
    coefficient_text = "" if coefficient == 1 else fraction_text(coefficient)
    if coefficient == 1:
        return f"sqrt({radicand})"
    return f"{coefficient_text}sqrt({radicand})"


def norm_text(u) -> str:
    return radical_text(norm_squared(u))


def pair_text(u) -> list[str]:
    return [fraction_text(u[0]), fraction_text(u[1])]


def parallel(u, v) -> bool:
    if (u[0] == 0 and u[1] == 0) or (v[0] == 0 and v[1] == 0):
        return False
    return u[0] * v[1] - u[1] * v[0] == 0


def same_direction(u, v) -> bool:
    return parallel(u, v) and u[0] * v[0] + u[1] * v[1] > 0


def determinant(u, v) -> Fraction:
    return u[0] * v[1] - u[1] * v[0]


def independent(u, v) -> bool:
    return determinant(u, v) != 0 and norm_squared(u) > 0 and norm_squared(v) > 0


def linear_combination_coefficients(a, b, c):
    """Solve c = x a + y b for an independent basis."""
    if not independent(a, b):
        raise ValueError("basis vectors must be nonzero and nonparallel")
    det = determinant(a, b)
    x = (c[0] * b[1] - c[1] * b[0]) / det
    y = (a[0] * c[1] - a[1] * c[0]) / det
    if add(scale(x, a), scale(y, b)) != tuple(c):
        raise ValueError("linear combination did not reconstruct the target")
    return x, y


def parallelogram_fourth_vertex(a_point, b_point, c_point):
    """D for parallelogram ABCD in cyclic order: D = A + C - B."""
    return add(a_point, sub(c_point, b_point))


def translate_point(start, vector):
    return add(start, vector)


def internal_division(a_point, b_point, m, n):
    """P on segment AB with AP:PB = m:n."""
    m, n = frac(m), frac(n)
    if m <= 0 or n <= 0:
        raise ValueError("internal ratio parts must be positive")
    return (
        (n * a_point[0] + m * b_point[0]) / (m + n),
        (n * a_point[1] + m * b_point[1]) / (m + n),
    )


def external_division(a_point, b_point, m, n):
    """External point with distance ratio AP:PB = m:n and m != n."""
    m, n = frac(m), frac(n)
    if m <= 0 or n <= 0 or m == n:
        raise ValueError("external division needs unequal positive ratio parts")
    return (
        (n * a_point[0] - m * b_point[0]) / (n - m),
        (n * a_point[1] - m * b_point[1]) / (n - m),
    )


def centroid(a_point, b_point, c_point):
    return (
        (a_point[0] + b_point[0] + c_point[0]) / 3,
        (a_point[1] + b_point[1] + c_point[1]) / 3,
    )


def missing_centroid_vertex(a_point, b_point, g_point):
    return (
        3 * g_point[0] - a_point[0] - b_point[0],
        3 * g_point[1] - a_point[1] - b_point[1],
    )


def parallel_parameter(a, b, c):
    """t such that a + t b is parallel to c, allowing opposite direction."""
    denominator = determinant(b, c)
    if denominator == 0:
        raise ValueError("parameter is not uniquely determined")
    t = -determinant(a, c) / denominator
    result = add(a, scale(t, b))
    if not parallel(result, c):
        raise ValueError("constructed vector is not parallel")
    return t, result


def parallel_unknown_component(a, known_component):
    """b = (known_component, t) parallel to a."""
    if a[0] == 0:
        raise ValueError("first component of the reference vector is zero")
    return frac(a[1]) * frac(known_component) / frac(a[0])


def midpoint_chain(da, db):
    """D midpoint of BC: AB = DB - DA, DC = -DB, AC = DC - DA."""
    ab = sub(db, da)
    dc = scale(-1, db)
    ac = sub(dc, da)
    return ab, dc, ac


def perimeter_of_triangle(ab, ac) -> str:
    bc = sub(ac, ab)
    terms = [norm_squared(ab), norm_squared(bc), norm_squared(ac)]
    pieces = [simplified_radical(value) for value in terms]
    rational = sum((coefficient for coefficient, radicand in pieces if radicand == 1), Fraction(0))
    radicals: dict[int, Fraction] = {}
    for coefficient, radicand in pieces:
        if radicand != 1:
            radicals[radicand] = radicals.get(radicand, Fraction(0)) + coefficient
    return rational, radicals


def perimeter_text(ab, ac) -> str:
    rational, radicals = perimeter_of_triangle(ab, ac)
    chunks = []
    if rational != 0 or not radicals:
        chunks.append(fraction_text(rational))
    for radicand in sorted(radicals):
        coefficient = radicals[radicand]
        if coefficient == 0:
            continue
        sign = "" if not chunks or coefficient < 0 else "+"
        magnitude = coefficient if coefficient > 0 else -coefficient
        if magnitude == 1:
            body = f"sqrt({radicand})"
        else:
            body = f"{fraction_text(magnitude)}sqrt({radicand})"
        prefix = "-" if coefficient < 0 else sign
        chunks.append(prefix + body)
    return "".join(chunks)


def rhombus_opposite_vertex(a_point, b_point, c_point):
    """Fourth vertex when equal adjacent sides meet at A and BC is unequal."""
    ab2 = norm_squared(displacement(a_point, b_point))
    ac2 = norm_squared(displacement(a_point, c_point))
    bc2 = norm_squared(displacement(b_point, c_point))
    if ab2 == 0 or ac2 == 0 or bc2 == 0:
        raise ValueError("degenerate triangle")
    if determinant(displacement(a_point, b_point), displacement(a_point, c_point)) == 0:
        raise ValueError("points are collinear")
    if ab2 != ac2:
        raise ValueError("equal adjacent sides must meet at A")
    if bc2 == ab2:
        raise ValueError("equilateral input can admit more than one rhombus completion")
    return add(b_point, sub(c_point, a_point))


def area_ratio_segment(area_num, area_den, ad_over_ab):
    """AE/AC from area ratio and AD/AB, for triangles sharing angle A."""
    ratio = frac(area_num) / frac(area_den)
    ad_over_ab = frac(ad_over_ab)
    if ad_over_ab <= 0:
        raise ValueError("side ratio must be positive")
    return ratio / ad_over_ab


def combination_on_line(coeff_b, coeff_c):
    """Extension factor taking AP = coeff_b AB + coeff_c AC to the line BC."""
    total = frac(coeff_b) + frac(coeff_c)
    if total == 0:
        raise ValueError("ray does not meet line BC")
    return 1 / total


def integer_gcd(values) -> int:
    result = 0
    for value in values:
        result = gcd(result, abs(int(value)))
    return result


def is_square(value: int) -> bool:
    if value < 0:
        return False
    root = isqrt(value)
    return root * root == value
