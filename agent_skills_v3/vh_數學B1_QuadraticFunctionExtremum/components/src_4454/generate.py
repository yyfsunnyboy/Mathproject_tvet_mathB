from __future__ import annotations

from typing import Any

from core.gencode.b1_chapter1_source_fidelity import generate_source_variant

SKILL_ID = 'vh_數學B1_QuadraticFunctionExtremum'
PROBLEM_TYPE_ID = 'quadratic_graph_features_from_standard_form'
TEXTBOOK_EXAMPLE_ID = 4454
DEFAULT_COMPONENT_ID = "src_4454"
PRESENTATION_MODE = 'short_answer'
ANSWER_TYPE = 'multi_part'


def generate(level: int = 1, seed: int | None = None, **kwargs: Any) -> dict[str, Any]:
    return generate_source_variant(SKILL_ID, TEXTBOOK_EXAMPLE_ID, PROBLEM_TYPE_ID, seed)
