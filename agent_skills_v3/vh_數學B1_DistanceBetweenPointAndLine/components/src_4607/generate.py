from __future__ import annotations

from typing import Any

from core.domain.coordinate_geometry.line_equation_domain import build_line_equation_matrix
from core.gencode.domain_matrix_adapter import convert_line_equation_matrix_to_question_payload

PRESENTATION_MODE = "single_choice"
ANSWER_TYPE = "single_choice"
PROBLEM_TYPE_ID = "distance_from_point_to_line_parameter_single_choice_scalar"
TEXTBOOK_EXAMPLE_ID = 4607


def generate(level: int = 1, seed: int | None = None, **kwargs: Any) -> dict[str, Any]:
    matrix = build_line_equation_matrix(
        seed=seed,
        line_type="distance_from_point_to_line_parameter_single_choice_scalar",
        curriculum_profile="vocational_high_b",
        difficulty_profile="hard",
        constraints={'solution_cardinality': 'single', 'choice_value_shape': 'scalar'},
    )
    component_id = str(kwargs.get("component_id") or "")
    payload = convert_line_equation_matrix_to_question_payload(
        matrix,
        presentation_mode=PRESENTATION_MODE,
        answer_type=ANSWER_TYPE,
        problem_type_id=PROBLEM_TYPE_ID,
        component_id=component_id or None,
        textbook_example_id=TEXTBOOK_EXAMPLE_ID or None,
        answer_schema_key="parameter_scalar",
        domain_operation="distance_from_point_to_line_parameter_single_choice_scalar",
    )
    if component_id:
        payload["component_id"] = component_id
    payload["seed"] = seed
    steps = ["把點的坐標代入點到直線的距離公式，解絕對值方程式。",
             "題目指定第二象限，故 y 坐標必須為正，只保留正解。"]
    payload["explanation"] = "".join(steps)
    for key in ("math_core", "metadata"):
        if isinstance(payload.get(key), dict):
            payload[key]["derivation"] = steps
    payload["problem_type_id"] = "distance_from_point_to_line_parameter_multiple_choice"
    payload.setdefault("metadata", {})["problem_type_id"] = payload["problem_type_id"]
    return payload
