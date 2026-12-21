"""Local-candidate compatibility for the authoritative reviewed U07 checker."""
from core.domain.promoted.math3a_u07_logarithmic_functions.candidates import checkers as _implementation

def __getattr__(name):
    return getattr(_implementation, name)

def __dir__():
    return sorted(set(globals()) | set(dir(_implementation)))
