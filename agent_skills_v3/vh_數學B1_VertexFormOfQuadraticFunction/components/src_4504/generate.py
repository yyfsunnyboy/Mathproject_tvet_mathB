from __future__ import annotations

from typing import Any

from core.gencode.problem_type_spec import load_problem_type_spec
from core.gencode.slot_generators import generate_from_problem_type_spec

SKILL_ID = 'vh_數學B1_VertexFormOfQuadraticFunction'
PROBLEM_TYPE_ID = 'numeric_quadratic_vertex_or_parameter_computation_single_choice'
TEXTBOOK_EXAMPLE_ID = 4504
DEFAULT_COMPONENT_ID = 'src_4504'
PRESENTATION_MODE = 'single_choice'
ANSWER_TYPE = 'single_choice'


def generate(level: int = 1, seed: int | None = None, **kwargs: Any) -> dict[str, Any]:
    spec = load_problem_type_spec(SKILL_ID, PROBLEM_TYPE_ID, prefer="auto")
    if not isinstance(spec, dict):
        raise RuntimeError(f"missing_problem_type_spec:{PROBLEM_TYPE_ID}")
    payload = generate_from_problem_type_spec(SKILL_ID, spec, seed=seed)
    component_id = str(kwargs.get("component_id") or DEFAULT_COMPONENT_ID or "")
    if component_id:
        payload["component_id"] = component_id
    payload["textbook_example_id"] = TEXTBOOK_EXAMPLE_ID
    payload["seed"] = seed
    payload.setdefault("problem_type_id", PROBLEM_TYPE_ID)
    payload.setdefault("presentation_mode", PRESENTATION_MODE)
    payload.setdefault("answer_type", ANSWER_TYPE)
    payload["problem_type_id"] = "numeric_quadratic_vertex_or_parameter_computation_short_answer"
    payload["problem_type_id"] = 'numeric_quadratic_vertex_or_parameter_computation_multiple_choice'
    return payload
