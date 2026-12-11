from __future__ import annotations

from typing import Any

from core.gencode.b1_chapter1_source_fidelity import generate_source_variant

SKILL_ID = 'vh_數學B1_QuadraticInequalitySolution'
PROBLEM_TYPE_ID = 'rational_solve_quadratic_inequality_special_cases'
TEXTBOOK_EXAMPLE_ID = 4497
DEFAULT_COMPONENT_ID = "src_4497"
PRESENTATION_MODE = 'short_answer'
ANSWER_TYPE = 'interval'


def generate(level: int = 1, seed: int | None = None, **kwargs: Any) -> dict[str, Any]:
    return generate_source_variant(SKILL_ID, TEXTBOOK_EXAMPLE_ID, PROBLEM_TYPE_ID, seed)
