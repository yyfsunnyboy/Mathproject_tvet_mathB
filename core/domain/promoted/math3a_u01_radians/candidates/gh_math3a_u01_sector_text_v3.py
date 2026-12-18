"""Unpublished figure-free Math3A U01 domain-to-V3 candidate harness."""

from random import Random

from sympy import Rational, latex, pi

from .gh_math3a_u01_sector_guides import reference_steps
from core.gencode.domain_matrix_adapter import convert_domain_matrix_to_question_payload

SKILL = "gh_ArcLengthAndAreaOfASector"
OPERATIONS = {
    2101347: "sector_from_radius_degrees",
    2101353: "sector_from_radius_arc",
    2101373: "sector_angle_from_area_arc",
    2101354: "sector_angle_statement",
    2101372: "sector_arc_statement",
}


def build_sector_matrix(source_id, *, seed):
    """Source-specific exact variants; no runtime or registry binding."""
    operation = OPERATIONS[source_id]
    rng = Random(seed)
    r = rng.randint(1, 12)
    degrees = rng.choice((30, 36, 45, 60, 72, 90, 120, 135, 150))
    theta = pi * Rational(degrees, 180)
    arc = r * theta
    area = r * arc / 2
    choices = []
    if source_id == 2101347:
        stem = rf"已知扇形的半徑為 \({r}\)，圓心角為 \({degrees}^\circ\)，求 (1) 弧長及 (2) 面積。"
        values = {"arc": str(arc), "area": str(area)}
    elif source_id == 2101353:
        stem = rf"已知扇形的半徑為 \({r}\)，弧長為 \({latex(arc)}\)，求 (1) 圓心角（弳）及 (2) 面積。"
        values = {"angle": str(theta), "area": str(area)}
    elif source_id == 2101373:
        arc = Rational(rng.randint(2, 12), 2)
        area = r * arc / 2
        stem = rf"已知扇形的面積為 \({latex(area)}\)，弧長為 \({latex(arc)}\)，求其圓心角（弳）。"
        values = {"angle": str(arc / r)}
    else:
        truthful = rng.choice((False, True))
        choices = [{"label":"A","text":"○"}, {"label":"B","text":"╳"}]
        if source_id == 2101354:
            arc = Rational(rng.randint(2, 20), 2)
            theta = arc / r
            claim = theta if truthful else theta + Rational(1, r)
            stem = rf"判斷對錯：半徑為 \({r}\)，弧長為 \({latex(arc)}\) 的扇形，圓心角是 \({latex(claim)}\) 弳。"
        else:
            claim = arc if truthful else Rational(r * degrees)
            stem = rf"判斷對錯：半徑為 \({r}\)，圓心角為 \({degrees}^\circ\) 的扇形，弧長是 \({latex(claim)}\)。"
        values = "A" if truthful else "B"
    answer = {"value": values, "canonical_form": values}
    matrix = {
        "givens": {"question_text": stem},
        "answer": answer, "distractors": [], "visual_spec": {},
        "explanation_steps": [
            "先確認圓心角以弳表示。設半徑為 r、弧長為 s、面積為 A，則 s=rθ，A=rs/2。",
            "依已知量代入；若面積和弧長已知，先求 r=2A/s。",
        ] + reference_steps(source_id),
        "validation_facts": {"domain_operation": operation},
    }
    if choices:
        matrix.update(choices=choices, correct_label=values)
        answer["correct_label"] = values
    return matrix


def generate_candidate(source_id, *, seed):
    matrix = build_sector_matrix(source_id, seed=seed)
    operation = OPERATIONS[source_id]
    mode = "single_choice" if matrix.get("choices") else "short_answer"
    q = convert_domain_matrix_to_question_payload(
        matrix, presentation_mode=mode,
        answer_type="single_choice" if mode == "single_choice" else "multi_part",
        problem_type_id=operation, domain_operation=operation,
        answer_schema_key="choice_label" if mode == "single_choice" else "multi_part_scalar",
        component_id=f"src_{source_id}", textbook_example_id=source_id,
    )
    labels = {"arc": "弧長", "angle": "圓心角（弳）", "area": "面積"}
    for part in q["answer_contract"].get("parts", ()):
        part["label"] = part["display_label"] = labels[part["key"]]
    q["explanation_steps"] = list(matrix["explanation_steps"])
    q["reference_solution"] = list(q["explanation_steps"])
    return q
