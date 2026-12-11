from __future__ import annotations

from typing import Any

from core.gencode.b1_chapter1_source_fidelity import generate_source_variant

SKILL_ID = 'vh_數學B1_QuadraticFunctionExtremum'
PROBLEM_TYPE_ID = 'integer_compute_quadratic_vertex'
TEXTBOOK_EXAMPLE_ID = 4459
DEFAULT_COMPONENT_ID = "src_4459"
PRESENTATION_MODE = 'short_answer'
ANSWER_TYPE = 'multi_part'


def generate(level: int = 1, seed: int | None = None, **kwargs: Any) -> dict[str, Any]:
    return generate_source_variant(SKILL_ID, TEXTBOOK_EXAMPLE_ID, 'integer_compute_quadratic_vertex_written', seed)
