from __future__ import annotations

from typing import Any

from core.domain.coordinate_geometry.parallel_lines_distance_domain import build_parallel_lines_distance_matrix
from core.gencode.domain_matrix_adapter import convert_line_equation_matrix_to_question_payload

PRESENTATION_MODE = "short_answer"
ANSWER_TYPE = "rational"
PROBLEM_TYPE_ID = "area_using_parallel_distance"
TEXTBOOK_EXAMPLE_ID = 4583


def generate(level: int = 1, seed: int | None = None, **kwargs: Any) -> dict[str, Any]:
    matrix = build_parallel_lines_distance_matrix(
        seed=seed,
        domain_operation="area_using_parallel_distance",
        curriculum_profile="vocational_high_b",
        difficulty_profile="easy",
        constraints={},
    )
    component_id = str(kwargs.get("component_id") or "")
    payload = convert_line_equation_matrix_to_question_payload(
        matrix,
        presentation_mode=PRESENTATION_MODE,
        answer_type=ANSWER_TYPE,
        problem_type_id=PROBLEM_TYPE_ID,
        component_id=component_id or None,
        textbook_example_id=TEXTBOOK_EXAMPLE_ID or None,
        answer_schema_key="numeric_scalar",
        domain_operation="area_using_parallel_distance",
    )
    if component_id:
        payload["component_id"] = component_id
    payload["seed"] = seed
    payload["problem_type_id"] = 'triangle_area_with_point_line_distance'
    steps = ["以 BC 為底；高是 A 到直線 L 的垂直距離。",
             "用點到直線的距離公式求高，再乘底長並除以 2。"]
    payload["explanation"] = "".join(steps)
    for key in ("math_core", "metadata"):
        if isinstance(payload.get(key), dict):
            payload[key]["derivation"] = steps
    return payload
