"""Ordering-only variant of textbook item 1029, part (2)."""
from agent_skills_v3.gh_PointDivisionFormulaOnNumberLine.weighted_order import generate_order


def generate(level=1, seed=None, **kwargs):
    return generate_order(1029, ((1, 3), (1, 1), (3, 1)), seed)
