"""Candidate import path for the reviewed Unit 10 implementation."""
from core.domain.promoted.math3a_u10_linear_systems.candidates import source_contracts as _impl

def __getattr__(name):
    return getattr(_impl, name)

def __dir__():
    return sorted(set(globals()) | set(dir(_impl)))
