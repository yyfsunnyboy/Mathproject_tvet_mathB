from __future__ import annotations

import base64
import io
import random
from typing import Any

from matplotlib.figure import Figure

SKILL_ID = "vh_數學B4_HistogramsAndFrequencyPolygons"
TEXTBOOK_EXAMPLE_ID = 3829
PROBLEM_TYPE_ID = "histogram_distribution_update"
EDGES = (100, 105, 110, 115, 120, 125)
BINS = [f"{a}～{b}" for a, b in zip(EDGES, EDGES[1:])]


def generate(level: int = 1, seed: int | None = None, **kwargs: Any) -> dict:
    """Source-shaped exercise; unverified textbook bars are not asserted as exact."""
    rng = random.Random(seed if seed is not None else TEXTBOOK_EXAMPLE_ID)
    a = rng.randint(2, 5)
    b = rng.randint(4, 6)
    original = [a, b, 7, 4, 14 - a - b]
    revised = [a, b, 8, 3, 14 - a - b]
    fig = Figure(figsize=(10, 4.5), dpi=120, layout="constrained")
    before, after = fig.subplots(1, 2)
    for ax in (before, after):
        ax.set(xlim=(100, 125), ylim=(0, max(original + revised) + 1),
               xticks=EDGES, yticks=list(range(max(original + revised) + 2)),
               xlabel="身高（公分）", ylabel="人數")
        ax.grid(axis="y", alpha=.3)
        ax.set_axisbelow(True)
    before.set_title("轉出、轉入前")
    before.bar(EDGES[:-1], original, width=5, align="edge", color="#93c5fd", edgecolor="#285584")
    after.set_title("轉出、轉入後（請在此作圖）")
    buf = io.BytesIO()
    fig.savefig(buf, format="png")
    image = base64.b64encode(buf.getvalue()).decode("ascii")
    uid = str(kwargs.get("component_id") or "src_3829")
    spec = {
        "drawing_type": "histogram", "answer_region": "right_only",
        "x_categories": BINS, "expected_values": revised,
        "required_elements": ["histogram_bars"],
        "bar_rules": {"count": len(revised), "touching": True, "baseline": 0},
        "tolerance": {"value": 0.55},
    }
    ui = {
        "response_mode": "drawing", "text_input_enabled": False, "normal_submit_enabled": False,
        "ai_check_required": True, "canvas_required": True, "allow_text_answer": False,
    }
    answer = "更新後各組人數（由左至右）：" + "、".join(map(str, revised))
    contract = {
        "answer_type": "drawing", "answer_shape": "drawing", "presentation_mode": "short_answer",
        "checker": "free_response_drawing_checker", "checker_key": "free_response_drawing_checker",
        "answer_equivalence": "drawing_equivalence", "semantic_answer": answer,
        "expected_drawing_spec": spec, "ui_contract": ui,
    }
    return {
        "skill_id": SKILL_ID, "component_id": uid, "generator_key": uid,
        "textbook_example_id": TEXTBOOK_EXAMPLE_ID, "problem_type_id": PROBLEM_TYPE_ID,
        "domain_operation": PROBLEM_TYPE_ID, "source_kind": "example", "seed": seed,
        "presentation_mode": "short_answer", "answer_type": "drawing", "answer_shape": "drawing",
        "interaction_type": "handwriting_drawing", "auto_checkable": False,
        "grading_mode": "manual_or_ai_visual_review", "ui_contract": ui,
        "question_text": "左圖是幼兒園班上 25 位小朋友的身高分布。若轉出一位 117 公分的小朋友、轉入一位 112 公分的小朋友，請在右邊空白座標格畫出更新後的完整直方圖。",
        "answer": answer, "correct_answer": answer, "display_answer": answer,
        "explanation": "115～120 公分組減 1 人（4 → 3），110～115 公分組加 1 人（7 → 8），其餘三組不變。",
        "choices": [], "options": [], "image_base64": image,
        "answer_contract": contract, "expected_drawing_spec": spec,
        "validation_facts": {"original_frequencies": original, "revised_frequencies": revised},
    }
