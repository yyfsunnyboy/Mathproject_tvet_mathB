"""Local compatibility for the single authoritative reviewed U08 source."""
from core.domain.promoted.math3a_u08_plane_vectors.candidates import source_contracts as _implementation

def __getattr__(name):
    return getattr(_implementation, name)

def __dir__():
    return sorted(set(globals()) | set(dir(_implementation)))
