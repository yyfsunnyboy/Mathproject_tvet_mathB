from __future__ import annotations

from typing import Any

from core.gencode.b1_chapter1_source_fidelity import generate_source_variant

SKILL_ID = 'vh_數學B1_QuadraticInequalitySolution'
PROBLEM_TYPE_ID = 'quadratic_inequality_repeated_root'
TEXTBOOK_EXAMPLE_ID = 4496
DEFAULT_COMPONENT_ID = "src_4496"
PRESENTATION_MODE = 'short_answer'
ANSWER_TYPE = 'interval'


def generate(level: int = 1, seed: int | None = None, **kwargs: Any) -> dict[str, Any]:
    return generate_source_variant(SKILL_ID, TEXTBOOK_EXAMPLE_ID, 'quadratic_inequality_repeated_root_written', seed)
