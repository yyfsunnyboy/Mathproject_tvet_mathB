from __future__ import annotations

from typing import Any

from core.gencode.b1_chapter2_source_fidelity import make_source_question

SKILL_ID = 'vh_數學B1_SlopeOfALine'
PROBLEM_TYPE_ID = 'solve_parameter_from_known_slope_multiple_choice'
TEXTBOOK_EXAMPLE_ID = 4590
DEFAULT_COMPONENT_ID = "src_4590"
PRESENTATION_MODE = 'single_choice'
ANSWER_TYPE = 'single_choice'


def generate(level: int = 1, seed: int | None = None, **kwargs: Any) -> dict[str, Any]:
    return make_source_question(SKILL_ID, TEXTBOOK_EXAMPLE_ID, PROBLEM_TYPE_ID, seed)
