from __future__ import annotations

from typing import Any

from core.gencode.b1_chapter2_source_fidelity import make_source_question

SKILL_ID = 'vh_數學B1_PointSlopeForm'
PROBLEM_TYPE_ID = 'write_line_equation_from_point_slope'
TEXTBOOK_EXAMPLE_ID = 4556
DEFAULT_COMPONENT_ID = "src_4556"
PRESENTATION_MODE = 'short_answer'
ANSWER_TYPE = 'multi_part'


def generate(level: int = 1, seed: int | None = None, **kwargs: Any) -> dict[str, Any]:
    return make_source_question(SKILL_ID, TEXTBOOK_EXAMPLE_ID, PROBLEM_TYPE_ID, seed)
