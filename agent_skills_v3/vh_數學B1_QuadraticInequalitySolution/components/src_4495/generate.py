from __future__ import annotations

from typing import Any

from core.gencode.b1_chapter1_source_fidelity import generate_source_variant

SKILL_ID = 'vh_數學B1_QuadraticInequalitySolution'
PROBLEM_TYPE_ID = 'integer_applied_quadratic_inequality_problem'
TEXTBOOK_EXAMPLE_ID = 4495
DEFAULT_COMPONENT_ID = "src_4495"
PRESENTATION_MODE = 'short_answer'
ANSWER_TYPE = 'integer'


def generate(level: int = 1, seed: int | None = None, **kwargs: Any) -> dict[str, Any]:
    return generate_source_variant(SKILL_ID, TEXTBOOK_EXAMPLE_ID, PROBLEM_TYPE_ID, seed)
