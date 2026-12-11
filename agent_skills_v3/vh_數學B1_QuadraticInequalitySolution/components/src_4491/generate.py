from __future__ import annotations

from typing import Any

from core.gencode.b1_chapter1_source_fidelity import generate_source_variant

SKILL_ID = 'vh_數學B1_QuadraticInequalitySolution'
PROBLEM_TYPE_ID = 'integer_reverse_quadratic_inequality_coefficients'
TEXTBOOK_EXAMPLE_ID = 4491
DEFAULT_COMPONENT_ID = "src_4491"
PRESENTATION_MODE = 'single_choice'
ANSWER_TYPE = 'single_choice'


def generate(level: int = 1, seed: int | None = None, **kwargs: Any) -> dict[str, Any]:
    return generate_source_variant(SKILL_ID, TEXTBOOK_EXAMPLE_ID, 'integer_reverse_quadratic_inequality_coefficients_multiple_choice', seed)
