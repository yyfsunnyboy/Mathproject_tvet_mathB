from __future__ import annotations

import math
import random
from typing import Any

from core.domain.coordinate_geometry.line_equation_domain import build_line_equation_matrix
from core.gencode.domain_matrix_adapter import convert_line_equation_matrix_to_question_payload

PRESENTATION_MODE = "short_answer"
ANSWER_TYPE = "multi_part"
PROBLEM_TYPE_ID = "intercept_form_triangle_area"
TEXTBOOK_EXAMPLE_ID = 4547


def generate(level: int = 1, seed: int | None = None, **kwargs: Any) -> dict[str, Any]:
    rng = random.Random(seed if seed is not None else 4547)
    
    # Sample non-zero intercepts a, b in [-8, 8]
    intercept_pool = [x for x in range(-8, 9) if x != 0]
    a = rng.choice(intercept_pool)
    b = rng.choice(intercept_pool)
    
    A = b
    B = a
    C = -a * b
    
    g = math.gcd(math.gcd(abs(A), abs(B)), abs(C))
    A //= g
    B //= g
    C //= g
    
    if A < 0:
        A = -A
        B = -B
        C = -C
        
    matrix = build_line_equation_matrix(
        seed=seed,
        line_type="intercept_form_equation_and_triangle_area",
        curriculum_profile="vocational_high_b",
        difficulty_profile="easy",
        constraints={'equation_coefficients': {'A': A, 'B': B, 'C': C}},
    )
    component_id = str(kwargs.get("component_id") or "")
    payload = convert_line_equation_matrix_to_question_payload(
        matrix,
        presentation_mode=PRESENTATION_MODE,
        answer_type=ANSWER_TYPE,
        problem_type_id=PROBLEM_TYPE_ID,
        component_id=component_id or None,
        textbook_example_id=TEXTBOOK_EXAMPLE_ID or None,
    )
    equation = f"{'-' if a < 0 else ''}x/{abs(a)} {'-' if b < 0 else '+'} y/{abs(b)} = 1"
    for key in ("answer", "correct_answer", "semantic_answer", "display_answer"):
        payload[key] = {**payload[key], "equation": equation}
    question = payload["question_text"].replace("將此直線化成截距式，並求與兩坐標軸所圍成的三角形面積。",
        "(1) 將直線化成截距式；(2) 求與兩坐標軸所圍成的三角形面積。")
    payload.update(question_text=question, question=question)
    area = payload["correct_answer"]["area"]
    steps = [
        f"令 y=0 得 x 截距 {a}；令 x=0 得 y 截距 {b}。",
        f"寫成截距式：{equation}。",
        f"兩軸交點到原點的距離為 {abs(a)} 和 {abs(b)}，所以面積是 {area}。",
    ]
    payload["explanation"] = "".join(steps)
    for key in ("math_core", "metadata"):
        if isinstance(payload.get(key), dict):
            payload[key].update(target=payload["correct_answer"], derivation=steps)
    payload["metadata"].update(line_equation=equation, semantic_answer=payload["semantic_answer"])
    contract = payload["answer_contract"]
    contract["semantic_answer"] = payload["semantic_answer"]
    for part in contract["parts"]:
        if part["key"] == "equation":
            part.update(expected_answer=equation, display_answer=equation,
                        required_form="integer_axis_intercept_form")
    if component_id:
        payload["component_id"] = component_id
    payload["seed"] = seed
    payload["problem_type_id"] = "intercept_form_triangle_area_written"
    payload.setdefault("metadata", {})["problem_type_id"] = payload["problem_type_id"]
    return payload

