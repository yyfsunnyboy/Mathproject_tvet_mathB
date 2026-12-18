"""Unpublished mathematical candidate for Math3A U01 sector figures.

The source ID names a fixed geometry, not an interchangeable topic.
Scaling never changes the authored angles, arcs or shaded region.
No runtime, grading registration, assets or publication are provided here.
"""
from dataclasses import dataclass
from random import Random

from sympy import Expr, Rational, pi, sqrt


@dataclass(frozen=True)
class SectorCandidate:
    source_id: int
    givens: dict[str, Expr]
    answers: dict[str, Expr]
    prerequisite_source_id: int | None = None


SOURCE_IDS = (2101369, 2101374, 2101375, 2101376, 2101377, 2101378, 2101379)


def sector_variant(source_id: int, *, seed: int | None = None) -> SectorCandidate:
    """Return exact givens/answers in the original units (no answer rounding)."""
    if source_id not in SOURCE_IDS:
        raise ValueError(f"Unsupported sector source {source_id}")
    scale = Random(seed).choice(tuple(Rational(i, 2) for i in range(2, 18)))
    p = None
    dependency = None
    if source_id == 2101374:
        r, angle = scale, pi / 3
        givens = {"radius": r, "central_angle": angle}
        p = r * (1 + angle)
        a = r**2 * (angle / 2 - sqrt(3) / 4)
    elif source_id == 2101375:
        s = scale
        givens = {"equilateral_side": s}
        p = pi * s
        a = s**2 * (pi - sqrt(3)) / 2
    elif source_id == 2101376:
        r, angle = 2 * scale, 2 * pi / 3
        givens = {"radius_cm": r, "minor_central_angle": angle}
        p = r * (2 * pi - angle + sqrt(3))
        a = r**2 * (2 * pi / 3 + sqrt(3) / 4)
    elif source_id == 2101377:
        u, v, arc = 3 * scale, 6 * scale, 2 * scale
        givens = {"inner_radius": u, "outer_radius": v, "inner_arc_length": arc}
        angle = arc / u
        p = angle * (u + v) + 2 * (v - u)
        a = angle * (v**2 - u**2) / 2
    elif source_id == 2101378:
        r, angle = 4 * sqrt(5) * scale, pi / 4
        givens = {"radius": r, "central_angle": angle}
        s = r / sqrt(5)
        a = r**2 * angle / 2 - 3 * s**2 / 2
    elif source_id == 2101379:
        r = scale
        givens = {"radius": r, "equal_divisions": Rational(8)}
        p = r * (2 * sqrt(2 + sqrt(2)) + pi / 2)
        a = r**2 * (pi / 4 + sqrt(2) / 2)
    else:  # Gothic arch, exact figure (b) and given data from example 8.
        r, width = 5 * sqrt(2) * scale, 10 * (sqrt(2) - 1) * scale
        dependency = 2101364
        givens = {"radius": r, "base_width": width}
        a = r**2 * (pi / 4 - Rational(1, 2))
    answers = {"area": a} if p is None else {"perimeter": p, "area": a}
    return SectorCandidate(source_id, givens, answers, dependency)
