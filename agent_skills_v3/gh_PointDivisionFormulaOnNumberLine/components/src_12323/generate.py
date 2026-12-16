"""Ordering-only variant of textbook item 12323, part (2)."""
from agent_skills_v3.gh_PointDivisionFormulaOnNumberLine.weighted_order import generate_order


def generate(level=1, seed=None, **kwargs):
    return generate_order(12323, ((1, 1), (1, 5), (2, 1)), seed)
