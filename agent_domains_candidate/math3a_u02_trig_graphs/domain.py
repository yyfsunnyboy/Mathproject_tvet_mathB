"""Shared exact operations for sine, cosine and tangent graphs.

Inputs are rational multiples of π or ordinary reals.  Outputs stay exact.
These functions do not sample textbook variants and do not grade students.
"""
from __future__ import annotations

from fractions import Fraction
from math import cos, pi, sin, tan

from sympy import Rational, latex, pi as spi, simplify, sin as ssin, cos as scos, tan as stan, sqrt


def pi_frac(numer, denom=1):
    return spi * Rational(numer, denom)


def tex_pi(value):
    value = simplify(value)
    return latex(value)


def pi_label(value):
    """Label exact π multiples on raster plots, never via floats or TeX stripping."""
    ratio = simplify(value / spi)
    if not ratio.is_Rational:
        raise ValueError("expected an exact rational multiple of pi")
    if not ratio:
        return "0"
    n, d = ratio.as_numer_denom()
    sign = "−" if n < 0 else ""
    coeff = "" if abs(n) == 1 else str(abs(n))
    return f"{sign}{coeff}π" + (f"/{d}" if d != 1 else "")


def period_of(b):
    b = Rational(b)
    if b == 0:
        raise ValueError("frequency must be nonzero")
    return simplify(2 * spi / abs(b))


def amp_max_min(a, c=0, fn="sin"):
    a, c = Rational(a), Rational(c)
    amp = abs(a)
    return {"period_independent_max": c + amp, "max": c + amp, "min": c - amp, "amplitude": amp}


def sine_shift_equivalents(phase):
    """Return left/right shifts of y=sin x that produce y=sin(x+phase)."""
    phase = simplify(phase)
    left = simplify(phase)
    right = simplify(2 * spi - phase)
    return left, right


def compare_values(fn, xs):
    scored = []
    for name, x in xs:
        val = sin(float(x)) if fn == "sin" else cos(float(x))
        scored.append((val, name))
    scored.sort(reverse=True)
    names = [name for _, name in scored]
    return ">".join(names)


def cosine_leq_half_on(start, end):
    """Solve cos x ≤ 1/2 on a closed interval with π-rational endpoints."""
    start, end = simplify(start), simplify(end)
    pieces = []
    k = -2
    while True:
        left = spi / 3 + 2 * spi * k
        right = 5 * spi / 3 + 2 * spi * k
        if bool(left > end):
            break
        lo = left if bool(left >= start) else start
        hi = right if bool(right <= end) else end
        if bool(lo <= hi):
            pieces.append((simplify(lo), simplify(hi)))
        k += 1
        if k > 12:
            break
    return pieces


def interval_union_tex(pieces):
    parts = []
    for lo, hi in pieces:
        parts.append(rf"[{tex_pi(lo)},{tex_pi(hi)}]")
    return r" \cup ".join(parts) if parts else r"\emptyset"


def count_sine_line(slope_den, xmax=None):
    """Count x≥0 solutions of sin x = x/slope_den."""
    den = float(slope_den)
    limit = den if xmax is None else min(den, float(xmax))
    hits = [0.0] if abs(sin(0.0)) < 1e-12 else []
    step = 0.0005
    x = step
    prev = sin(0.0) - 0.0
    while x <= limit + 1e-12:
        cur = sin(x) - x / den
        if prev == 0 or cur == 0 or prev * cur < 0:
            root = x if cur == 0 else x - step
            if not hits or abs(root - hits[-1]) > 1e-3:
                hits.append(root)
        prev = cur
        x += step
    return len(hits)


def count_tan_equals_cos(xmin=0.0, xmax=2 * pi):
    hits = []
    for branch_lo, branch_hi in ((0.0, pi / 2), (pi / 2, pi), (pi, 3 * pi / 2), (3 * pi / 2, 2 * pi)):
        lo = max(branch_lo + 1e-4, xmin + 1e-9)
        hi = min(branch_hi - 1e-4, xmax - 1e-9)
        if lo >= hi:
            continue
        prev_x = lo
        prev = tan(prev_x) - cos(prev_x)
        x = lo + 0.0005
        while x <= hi:
            cur = tan(x) - cos(x)
            if prev * cur < 0:
                hits.append(x)
            prev = cur
            x += 0.0005
    return len(hits)


def count_tan_equals_linear(intercept, xmin=0.0, xmax=2 * pi):
    hits = []
    for branch_lo, branch_hi in ((0.0, pi / 2), (pi / 2, pi), (pi, 3 * pi / 2), (3 * pi / 2, 2 * pi)):
        lo = max(branch_lo + 1e-4, xmin)
        hi = min(branch_hi - 1e-4, xmax - 1e-9)
        if lo >= hi:
            continue
        prev = tan(lo) - (intercept - lo)
        x = lo + 0.0005
        while x <= hi:
            cur = tan(x) - (intercept - x)
            if prev * cur < 0:
                hits.append(x)
            prev = cur
            x += 0.0005
    return len(hits)


def solve_quadratic_cosine(a, b, c, lo=0, hi=None):
    """Solve a*sin^2 x + b*cos x + c = 0 on [lo, hi)."""
    hi = 2 * spi if hi is None else hi
    # a(1-cos^2)+b cos + c = 0 → -a u^2 + b u + (a+c) = 0
    A, B, C = -Rational(a), Rational(b), Rational(a) + Rational(c)
    disc = simplify(B * B - 4 * A * C)
    roots_u = []
    if disc < 0:
        return []
    for sign in (1, -1) if disc != 0 else (1,):
        u = simplify((-B + sign * sqrt(disc)) / (2 * A))
        if bool(u.is_real) and bool(abs(u) <= 1):
            roots_u.append(u)
    xs = []
    for u in roots_u:
        # principal arccos via known school values
        table = {
            Rational(1): 0,
            Rational(1, 2): spi / 3,
            Rational(0): spi / 2,
            Rational(-1, 2): 2 * spi / 3,
            Rational(-1): spi,
            sqrt(2) / 2: spi / 4,
            -sqrt(2) / 2: 3 * spi / 4,
            sqrt(3) / 2: spi / 6,
            -sqrt(3) / 2: 5 * spi / 6,
        }
        alpha = None
        for key, ang in table.items():
            if simplify(u - key) == 0:
                alpha = ang
                break
        if alpha is None:
            raise ValueError("non-school cosine root")
        for cand in (alpha, simplify(2 * spi - alpha) if alpha != 0 else 0):
            k = 0
            while True:
                x = simplify(cand + 2 * spi * k)
                if bool(x >= hi):
                    break
                if bool(x >= lo) and all(simplify(x - y) != 0 for y in xs):
                    xs.append(x)
                k += 1
                if k > 6:
                    break
    xs.sort()
    return xs


def moon_parameters(period_days, amplitude, midline):
    b = simplify(2 * spi / Rational(period_days))
    return {"a": Rational(amplitude), "b": b, "c": Rational(midline)}


def turbine_parameters(blade, hub, seconds):
    return {"a": Rational(blade), "b": simplify(2 * spi / Rational(seconds)), "c": Rational(hub)}


def oscilloscope_ab(amplitude, grids, seconds_per_grid):
    period = Rational(grids) * Rational(seconds_per_grid)
    b = simplify(2 * spi / period)
    rps = simplify(1 / period)
    return {"a": Rational(amplitude), "b": b, "period": period, "rps": rps}


def peak_trough_ab(px, py, qx, qy):
    a = simplify((Rational(py) - Rational(qy)) / 2)
    half = Rational(qx) - Rational(px)
    period = 2 * half
    b = simplify(2 * spi / period)
    return a, b, period


def sine_line_intersections_ab(a, b, level, px):
    """Intersect y=a sin(bx) with y=level; phase chosen so max is at px."""
    # sin(bx)=level/a. Use school value ±1/2 when applicable.
    ratio = simplify(Rational(level) / a)
    if simplify(ratio + Rational(1, 2)) != 0:
        raise ValueError("this unit keeps the textbook -1/2 level")
    # sin θ = -1/2 → θ= 7π/6 + 2kπ or 11π/6 + 2kπ
    # max at px means b*px = π/2, so θ=b x
    xs = []
    for base in (7 * spi / 6, 11 * spi / 6):
        for k in range(-2, 4):
            theta = base + 2 * spi * k
            x = simplify(theta / b)
            xs.append(x)
    xs = sorted(set(xs), key=lambda v: float(v))
    return xs
