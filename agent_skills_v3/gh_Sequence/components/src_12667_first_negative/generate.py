"""Reviewed Math2-only prerequisite; not an additional worksheet position."""
from core.domain.promoted.sequence_progression.math2_prerequisite_practice import build_prerequisite

def generate(level=1, seed=None, **kwargs):
    return build_prerequisite('first_negative', 'gh_Sequence', 12667, seed)
