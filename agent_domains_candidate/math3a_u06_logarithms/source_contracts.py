"""Compatibility import for local candidate tests; reviewed implementation has one home."""
from core.domain.promoted.math3a_u06_logarithms.candidates import source_contracts as _implementation

def __getattr__(name):
    return getattr(_implementation, name)

def __dir__():
    return sorted(set(globals()) | set(dir(_implementation)))
