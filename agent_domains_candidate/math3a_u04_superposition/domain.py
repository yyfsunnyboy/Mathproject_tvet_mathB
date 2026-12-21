"""Exact deterministic trigonometry; all angle arguments are radians."""
from sympy import cos, pi, sin, simplify, sqrt

X_MAX = pi/2
X_MIN = 3*pi/2
TAU = 2*pi


def coefficients(amplitude, phase):
    """a*sin(x)+b*cos(x) for amplitude*sin(x+phase)."""
    if amplitude <= 0:
        raise ValueError("positive amplitude required")
    return simplify(amplitude*cos(phase)), simplify(amplitude*sin(phase))


def extrema(amplitude, phase, offset, left, right, *, right_closed=True):
    """Endpoints and stationary points, never count a missing endpoint as attained."""
    if not (0 <= left < right <= TAU):
        raise ValueError("unsupported textbook interval")
    candidates = {left, right}
    for stationary in (X_MAX, X_MIN):
        for k in range(-2, 3):
            x = simplify(stationary-phase+k*TAU)
            if left <= x <= right:
                candidates.add(x)
    values = [(x, simplify(offset+amplitude*sin(x+phase))) for x in candidates]
    maximum = max(v for _, v in values)
    minimum = min(v for _, v in values)
    extrema_at = lambda val: sorted(x for x,v in values if v == val and (x != right or right_closed))
    high_at, low_at = extrema_at(maximum), extrema_at(minimum)
    if not high_at or not low_at:
        raise ValueError("extremum unattained")
    return maximum, high_at, minimum, low_at


def equation_roots(phase, ref, left, right, *, left_closed=True):
    """Solve sin(x+phase)=sin(ref), with independently bounded endpoint tests."""
    if not (0 <= left < right <= TAU):
        raise ValueError("unsupported textbook interval")
    roots = set()
    for family in (ref, pi-ref):
        for k in range(-2, 3):
            x = simplify(family+k*TAU-phase)
            if left <= x < right and (x != left or left_closed):
                roots.add(x)
    return sorted(roots)
