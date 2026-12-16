"""Reviewed Math2-only prerequisite; not an additional worksheet position."""
from core.domain.promoted.sequence_progression.math2_prerequisite_practice import build_prerequisite

def generate(level=1, seed=None, **kwargs):
    return build_prerequisite('growth_threshold', 'gh_RecursiveRelation', 12687, seed)
