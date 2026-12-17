"""Teacher-authored display of already validated Math1 synthetic-division work."""
from fractions import Fraction
from typing import Any


_COMPONENT_PAIRS = {
    "src_12552": ("12552", "solve_erased_cubic"),
    "src_12555": ("12555", "solve_masked_synthetic_coefficient"),
}


def math1_synthetic_solution(payload: dict[str, Any]) -> dict[str, Any] | None:
    if payload.get("skill_id") != "gh_FactorTheorem":
        return None
    source = _COMPONENT_PAIRS.get(payload.get("component_id"))
    if source is None or source != (str(payload.get("textbook_example_id")), payload.get("problem_type_id")):
        return None
    matrix = payload.get("math_core")
    if not isinstance(matrix, dict):
        return None
    givens, solved = matrix.get("givens"), matrix.get("target")
    if not isinstance(givens, dict) or not isinstance(solved, dict):
        return None
    steps = payload.get("explanation_steps")
    if not isinstance(steps, (list, tuple)) or len(steps) < 2:
        return None
    try:
        root = Fraction(str(givens["root"]))
        if source[0] == "12552":
            from core.domain.promoted.algebra_polynomial_division.polynomial_core import poly, poly_latex, synthetic

            coeffs = solved["poly"]["coeffs"]
            quotient, remainder, rows = synthetic(poly(coeffs), root)
            if remainder != 0:
                return None
            notes = [steps[0], f"從下表讀出商式 ${poly_latex(quotient)}$，餘式為 0；再將商式因式分解。"]
        else:
            rows = solved["rows"]
            notes = steps[:2]
        if (not isinstance(rows, (list, tuple)) or len(rows) != 3 or not isinstance(rows[0], (list, tuple))
                or not 2 <= len(rows[0]) <= 12 or any(not isinstance(row, (list, tuple)) or len(row) != len(rows[0]) for row in rows)):
            return None
        return {
            "kind": "synthetic_division",
            "root": str(root)[:32],
            "rows": [[str(Fraction(str(cell)))[:32] for cell in row] for row in rows],
            "steps": [str(step)[:1000] for step in notes],
        }
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        return None
