"""Unpublished mathematical candidate for the Math3A U01 motion sources.

Keep the workbook's three dependent blanks together. A rolling wheel starts
with A at the ground and B clockwise from A. B's first ground contact needs
the complementary clockwise sweep, not the printed small angle.
"""

from dataclasses import dataclass
from random import Random

import sympy as sp


@dataclass(frozen=True)
class MotionCandidate:
    source_id: int
    givens: dict
    answers: dict
    diagram: dict


def motion_variant(source_id: int, *, seed: int | None = None) -> MotionCandidate:
    rng = Random(seed)
    if source_id == 2101368:
        r, b_from_a = (80, 135) if seed is None else (rng.randrange(4, 12) * 10, rng.choice((60, 90, 120, 135, 150)))
        travel_degrees = 360 - b_from_a
        distance = r * sp.pi * travel_degrees / 180
        return MotionCandidate(source_id, {"radius_cm": r, "angle_A_to_B_clockwise": b_from_a,
                                          "direction": "right", "round_to_places": 0},
                               {"distance_cm": int(sp.floor(distance + sp.Rational(1, 2)))},
                               {"initial_A_degrees": 270, "initial_B_degrees": (270 - b_from_a) % 360,
                                "final_rotation_degrees": -travel_degrees, "final_B_degrees": 270,
                                "final_A_degrees": (270 - travel_degrees) % 360, "arc_trace_cm": distance})
    if source_id == 2101361:
        if seed is None:
            r, clearance, duration, elapsed = 20, 2, 18, 6
        else:
            r, clearance = rng.choice((12, 14, 16, 18, 20, 24)), rng.choice((2, 3, 4))
            frac = rng.choice((sp.Rational(1, 6), sp.Rational(1, 4), sp.Rational(1, 3),
                               sp.Rational(5, 12), sp.Rational(1, 2), sp.Rational(2, 3)))
            duration = int(frac.q) * rng.randint(3, 6)
            elapsed = int(frac * duration)
        h = r + clearance
        theta = sp.Rational(elapsed, duration) * 2 * sp.pi
        return MotionCandidate(source_id, {"center_height_m": h, "diameter_m": 2*r, "period_min": duration,
                                          "elapsed_min": elapsed, "direction": "counterclockwise",
                                          "starting_point": "lowest"},
                               {"rotation_rad": theta, "distance_m": r * theta,
                                "height_m": sp.simplify(h - r * sp.cos(theta))},
                               {"initial_degrees": 270, "center_y_m": h, "radius_m": r,
                                "final_position_m": (r * sp.sin(theta), h - r * sp.cos(theta))})
    raise ValueError(f"Unsupported motion source {source_id}")
