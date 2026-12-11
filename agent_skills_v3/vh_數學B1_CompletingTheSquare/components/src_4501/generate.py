from __future__ import annotations

import random
from typing import Any

SKILL_ID = "vh_數學B1_CompletingTheSquare"
PROBLEM_TYPE_ID = "integer_quadratic_graph_vertex_axis_choice"
TEXTBOOK_EXAMPLE_ID = 4501
DEFAULT_COMPONENT_ID = "src_4501"
PRESENTATION_MODE = "single_choice"
ANSWER_TYPE = "single_choice"


def generate(level: int = 1, seed: int | None = None, **kwargs: Any) -> dict[str, Any]:
    # The source presents expanded form and asks for the vertex quadrant.
    # Giving vertex form directly bypasses the completing-the-square task.
    rng = random.Random(seed)
    a = rng.choice((2, 3, 4, 5))
    h, k = (rng.choice((-4, -3, -2, -1, 1, 2, 3, 4)) for _ in range(2))
    b, c = -2*a*h, a*h*h+k
    quadrant = ("第一象限" if h > 0 else "第二象限") if k > 0 else (
        "第四象限" if h > 0 else "第三象限"
    )
    options = ["第一象限", "第二象限", "第三象限", "第四象限"]
    choices = [dict(label=label, text=text) for label,text in zip("ABCD", options)]
    label = "ABCD"[options.index(quadrant)]
    form = f"{a}x^2{b:+d}x" + (f"{c:+d}" if c else "")
    question = f"試判斷拋物線 $y={form}$ 的頂點落在哪一象限？"
    return {
        "skill_id": SKILL_ID, "problem_type_id": PROBLEM_TYPE_ID,
        "component_id": kwargs.get("component_id") or DEFAULT_COMPONENT_ID,
        "textbook_example_id": TEXTBOOK_EXAMPLE_ID, "seed": seed,
        "question": question, "question_text": question,
        "answer": label, "correct_answer": label, "choices": choices,
        "presentation_mode": PRESENTATION_MODE, "answer_type": ANSWER_TYPE,
        "checker_key": "choice_label_checker",
        "answer_contract": {
            "answer_type": ANSWER_TYPE, "presentation_mode": PRESENTATION_MODE,
            "checker": "choice_label_checker", "checker_key": "choice_label_checker",
            "answer_equivalence": "choice_label", "equivalence_type": "choice_label",
            "semantic_answer": label,
        },
        "metadata": {
            "givens": [f"y={form}"], "target": "拋物線頂點所在象限",
            "derivation": ["先把二次式配方", "從頂點式讀出頂點坐標", "依兩坐標的正負判斷象限"],
            "coefficients": [a,b,c],
        },
        "explanation": f"配方後可得頂點 ({h}, {k})，位於{quadrant}。",
    }
