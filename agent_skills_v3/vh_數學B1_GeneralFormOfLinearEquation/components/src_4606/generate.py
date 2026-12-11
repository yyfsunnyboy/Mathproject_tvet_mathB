from __future__ import annotations

from typing import Any

from core.gencode.b1_chapter2_source_fidelity import make_source_question

SKILL_ID = 'vh_數學B1_GeneralFormOfLinearEquation'
PROBLEM_TYPE_ID = 'solve_general_form_coefficients_from_point_and_slope'
TEXTBOOK_EXAMPLE_ID = 4606
DEFAULT_COMPONENT_ID = "src_4606"
PRESENTATION_MODE = 'single_choice'
ANSWER_TYPE = 'single_choice'


def generate(level: int = 1, seed: int | None = None, **kwargs: Any) -> dict[str, Any]:
    return make_source_question(SKILL_ID, TEXTBOOK_EXAMPLE_ID, PROBLEM_TYPE_ID, seed)
