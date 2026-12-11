from __future__ import annotations

from typing import Any

from core.gencode.b1_chapter2_source_fidelity import make_source_question

SKILL_ID = 'vh_數學B1_SlopeOfALine'
PROBLEM_TYPE_ID = 'solve_parameter_from_known_slope_written'
TEXTBOOK_EXAMPLE_ID = 4522
DEFAULT_COMPONENT_ID = "src_4522"
PRESENTATION_MODE = 'short_answer'
ANSWER_TYPE = 'integer'


def generate(level: int = 1, seed: int | None = None, **kwargs: Any) -> dict[str, Any]:
    return make_source_question(SKILL_ID, TEXTBOOK_EXAMPLE_ID, PROBLEM_TYPE_ID, seed)
