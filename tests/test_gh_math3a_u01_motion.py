import math

from sympy import pi

from agent_domains_candidate.gh_math3a_u01_motion import motion_variant


def test_motion_original_source_givens_and_answers():
    wheel = motion_variant(2101368)
    assert wheel.diagram["final_rotation_degrees"] == -225
    assert wheel.answers["distance_cm"] == 314
    ferris = motion_variant(2101361)
    assert ferris.answers == {"rotation_rad": 2*pi/3, "distance_m": 40*pi/3, "height_m": 32}


def test_motion_math_independently_on_100_seeds_per_source():
    for seed in range(100):
        wheel = motion_variant(2101368, seed=seed)
        w = wheel.givens
        steps = [k for k in range(1, 361) if (wheel.diagram["initial_B_degrees"] - k) % 360 == 270]
        assert steps and wheel.diagram["final_rotation_degrees"] == -steps[0]
        assert wheel.answers["distance_cm"] == math.floor(math.radians(steps[0]) * w["radius_cm"] + 0.5)
        ferris = motion_variant(2101361, seed=seed)
        f = ferris.givens
        angle = math.tau * (f["elapsed_min"] / f["period_min"])
        r = f["diameter_m"] / 2
        y = f["center_height_m"] + r * math.sin(angle - math.pi / 2)
        assert math.isclose(float(ferris.answers["rotation_rad"]), angle)
        assert math.isclose(float(ferris.answers["distance_m"]), r * angle)
        assert math.isclose(float(ferris.answers["height_m"]), y)
        assert f["center_height_m"] > r and 0 < f["elapsed_min"] < f["period_min"]
