"""Gencode V3 candidate module for Junior High Math 2-Down Section 3-5.

Scope: 國二下 第3章 三角形的基本性質 3-5 三角形的邊角關係
Domain key: junior_kangxuan_2down_35_triangle_side_angle
Pure Python standard library, zero I/O, deterministic by (order, seed).
"""

from __future__ import annotations

from fractions import Fraction
import math
import random
from typing import Any

_RAW_DOMAIN_KEY = "junior_kangxuan_2down_35_triangle_side_angle"

OPERATION_SPECS: list[dict[str, Any]] = [
    {
        "order": 1,
        "operation": "junior_kx_2down_35_src01",
        "skill_id": "jh_數學2下_TriangleSideLengthRelationship",
        "source_anchor_id": "junior_high_math_jh_2_down_3-5_example_001_001",
        "source_kind": "textbook_example",
        "stage": "basic",
        "assessment_position": None,
        "fields": [("part_1", "yes_no"), ("part_2", "yes_no"), ("part_3", "yes_no")],
    },
    {
        "order": 2,
        "operation": "junior_kx_2down_35_src02",
        "skill_id": "jh_數學2下_TriangleSideLengthRelationship",
        "source_anchor_id": "junior_high_math_jh_2_down_3-5_in_class_practice_001_002",
        "source_kind": "in_class_practice",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [("part_1", "yes_no"), ("part_2", "yes_no")],
    },
    {
        "order": 3,
        "operation": "junior_kx_2down_35_src03",
        "skill_id": "jh_數學2下_TriangleSideLengthRelationship",
        "source_anchor_id": "junior_high_math_jh_2_down_3-5_example_002_003",
        "source_kind": "textbook_example",
        "stage": "basic",
        "assessment_position": None,
        "fields": [("part_1", "number"), ("part_2", "number"), ("part_3", "number")],
    },
    {
        "order": 4,
        "operation": "junior_kx_2down_35_src04",
        "skill_id": "jh_數學2下_TriangleSideLengthRelationship",
        "source_anchor_id": "junior_high_math_jh_2_down_3-5_in_class_practice_002_004",
        "source_kind": "in_class_practice",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [
            ("part_1", "number"),
            ("part_2", "number"),
            ("part_3", "number"),
            ("part_4", "number"),
            ("part_5", "number"),
        ],
    },
    {
        "order": 5,
        "operation": "junior_kx_2down_35_src05",
        "skill_id": "jh_數學2下_TriangleSideLengthRelationship",
        "source_anchor_id": "junior_high_math_jh_2_down_3-5_example_003_005",
        "source_kind": "textbook_example",
        "stage": "basic",
        "assessment_position": None,
        "fields": [("part_1", "number")],
    },
    {
        "order": 6,
        "operation": "junior_kx_2down_35_src06",
        "skill_id": "jh_數學2下_TriangleSideLengthRelationship",
        "source_anchor_id": "junior_high_math_jh_2_down_3-5_in_class_practice_003_006",
        "source_kind": "in_class_practice",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [("part_1", "number"), ("part_2", "number")],
    },
    {
        "order": 7,
        "operation": "junior_kx_2down_35_src07",
        "skill_id": "jh_數學2下_TriangleSideAngleRelationship",
        "source_anchor_id": "junior_high_math_jh_2_down_3-5_example_004_007",
        "source_kind": "textbook_example",
        "stage": "basic",
        "assessment_position": None,
        "fields": [("part_1", "A_B_C"), ("part_2", "A_B_C")],
    },
    {
        "order": 8,
        "operation": "junior_kx_2down_35_src08",
        "skill_id": "jh_數學2下_TriangleSideAngleRelationship",
        "source_anchor_id": "junior_high_math_jh_2_down_3-5_in_class_practice_004_008",
        "source_kind": "in_class_practice",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [("part_1", "A_B_C"), ("part_2", "A_B_C")],
    },
    {
        "order": 9,
        "operation": "junior_kx_2down_35_src09",
        "skill_id": "jh_數學2下_TriangleSideAngleRelationship",
        "source_anchor_id": "junior_high_math_jh_2_down_3-5_example_005_009",
        "source_kind": "textbook_example",
        "stage": "basic",
        "assessment_position": None,
        "fields": [("part_1", "A_B_C")],
    },
    {
        "order": 10,
        "operation": "junior_kx_2down_35_src10",
        "skill_id": "jh_數學2下_TriangleSideAngleRelationship",
        "source_anchor_id": "junior_high_math_jh_2_down_3-5_in_class_practice_005_010",
        "source_kind": "in_class_practice",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [("part_1", "A_B_C")],
    },
    {
        "order": 11,
        "operation": "junior_kx_2down_35_src11",
        "skill_id": "jh_數學2下_TriangleSideAngleRelationship",
        "source_anchor_id": "junior_high_math_jh_2_down_3-5_example_006_011",
        "source_kind": "textbook_example",
        "stage": "basic",
        "assessment_position": None,
        "fields": [("part_1", "A_B_C")],
    },
    {
        "order": 12,
        "operation": "junior_kx_2down_35_src12",
        "skill_id": "jh_數學2下_TriangleSideAngleRelationship",
        "source_anchor_id": "junior_high_math_jh_2_down_3-5_in_class_practice_006_012",
        "source_kind": "in_class_practice",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [("part_1", "A_B_C")],
    },
    {
        "order": 13,
        "operation": "junior_kx_2down_35_src13",
        "skill_id": "jh_數學2下_TriangleSideAngleRelationship",
        "source_anchor_id": "junior_high_math_jh_2_down_3-5_example_007_013",
        "source_kind": "textbook_example",
        "stage": "basic",
        "assessment_position": None,
        "fields": [("part_1", "A_B_C")],
    },
    {
        "order": 14,
        "operation": "junior_kx_2down_35_src14",
        "skill_id": "jh_數學2下_TriangleSideAngleRelationship",
        "source_anchor_id": "junior_high_math_jh_2_down_3-5_in_class_practice_007_014",
        "source_kind": "in_class_practice",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [("part_1", "A_B_C")],
    },
    {
        "order": 15,
        "operation": "junior_kx_2down_35_src15",
        "skill_id": "jh_數學2下_RightTriangleIdentificationProperty",
        "source_anchor_id": "junior_high_math_jh_2_down_3-5_in_class_practice_008_015",
        "source_kind": "in_class_practice",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [("part_1", "A_B_C_D"), ("part_2", "A_B_C_D")],
    },
    {
        "order": 16,
        "operation": "junior_kx_2down_35_src16",
        "skill_id": "jh_數學2下_TriangleSideLengthRelationship",
        "source_anchor_id": "junior_high_math_jh_2_down_3-5_in_class_practice_009_016",
        "source_kind": "concept_check",
        "stage": "basic",
        "assessment_position": None,
        "fields": [("part_1", "yes_no")],
    },
    {
        "order": 17,
        "operation": "junior_kx_2down_35_src17",
        "skill_id": "jh_數學2下_TriangleSideLengthRelationship",
        "source_anchor_id": "junior_high_math_jh_2_down_3-5_in_class_practice_010_017",
        "source_kind": "concept_check",
        "stage": "basic",
        "assessment_position": None,
        "fields": [("part_1", "yes_no")],
    },
    {
        "order": 18,
        "operation": "junior_kx_2down_35_src18",
        "skill_id": "jh_數學2下_TriangleSideAngleRelationship",
        "source_anchor_id": "junior_high_math_jh_2_down_3-5_in_class_practice_011_018",
        "source_kind": "concept_check",
        "stage": "basic",
        "assessment_position": None,
        "fields": [("part_1", "yes_no")],
    },
    {
        "order": 19,
        "operation": "junior_kx_2down_35_src19",
        "skill_id": "jh_數學2下_TriangleSideAngleRelationship",
        "source_anchor_id": "junior_high_math_jh_2_down_3-5_in_class_practice_012_019",
        "source_kind": "concept_check",
        "stage": "basic",
        "assessment_position": None,
        "fields": [("part_1", "yes_no")],
    },
    {
        "order": 20,
        "operation": "junior_kx_2down_35_src20",
        "skill_id": "jh_數學2下_RightTriangleIdentificationProperty",
        "source_anchor_id": "junior_high_math_jh_2_down_3-5_in_class_practice_013_020",
        "source_kind": "concept_check",
        "stage": "basic",
        "assessment_position": None,
        "fields": [("part_1", "yes_no")],
    },
    {
        "order": 21,
        "operation": "junior_kx_2down_35_src21",
        "skill_id": "jh_數學2下_TriangleSideLengthRelationship",
        "source_anchor_id": "junior_high_math_jh_2_down_3-5_exercise_001_021",
        "source_kind": "section_assessment",
        "stage": "assessment",
        "assessment_position": 1,
        "fields": [
            ("part_1", "A_B_C"),
            ("part_2", "A_B_C"),
            ("part_3", "A_B_C"),
            ("part_4", "A_B_C"),
        ],
    },
    {
        "order": 22,
        "operation": "junior_kx_2down_35_src22",
        "skill_id": "jh_數學2下_TriangleSideLengthRelationship",
        "source_anchor_id": "junior_high_math_jh_2_down_3-5_exercise_002_022",
        "source_kind": "section_assessment",
        "stage": "assessment",
        "assessment_position": 2,
        "fields": [("part_1", "number")],
    },
    {
        "order": 23,
        "operation": "junior_kx_2down_35_src23",
        "skill_id": "jh_數學2下_TriangleSideAngleRelationship",
        "source_anchor_id": "junior_high_math_jh_2_down_3-5_exercise_003_023",
        "source_kind": "section_assessment",
        "stage": "assessment",
        "assessment_position": 3,
        "fields": [("part_1", "A_B_C"), ("part_2", "A_B_C"), ("part_3", "A_B_C")],
    },
    {
        "order": 24,
        "operation": "junior_kx_2down_35_src24",
        "skill_id": "jh_數學2下_TriangleSideAngleRelationship",
        "source_anchor_id": "junior_high_math_jh_2_down_3-5_exercise_004_024",
        "source_kind": "section_assessment",
        "stage": "assessment",
        "assessment_position": 4,
        "fields": [("part_1", "number"), ("part_2", "number")],
    },
    {
        "order": 25,
        "operation": "junior_kx_2down_35_src25",
        "skill_id": "jh_數學2下_TriangleSideAngleRelationship",
        "source_anchor_id": "junior_high_math_jh_2_down_3-5_exercise_005_025",
        "source_kind": "section_assessment",
        "stage": "assessment",
        "assessment_position": 5,
        "fields": [("part_1", "A_B_C"), ("part_2", "A_B_C"), ("part_3", "A_B_C")],
    },
    {
        "order": 26,
        "operation": "junior_kx_2down_35_src26",
        "skill_id": "jh_數學2下_TriangleSideAngleRelationship",
        "source_anchor_id": "junior_high_math_jh_2_down_3-5_exercise_006_026",
        "source_kind": "section_assessment",
        "stage": "assessment",
        "assessment_position": 6,
        "fields": [("part_1", "A_B_C")],
    },
    {
        "order": 27,
        "operation": "junior_kx_2down_35_src27",
        "skill_id": "jh_數學2下_TriangleSideAngleRelationship",
        "source_anchor_id": "junior_high_math_jh_2_down_3-5_exercise_007_027",
        "source_kind": "challenge",
        "stage": "assessment",
        "assessment_position": 7,
        "fields": [
            ("part_1", "yes_no"),
            ("part_2", "A_B_C"),
            ("part_3", "yes_no"),
            ("part_4", "A_B_C"),
        ],
    },
]

SPEC_BY_ORDER: dict[int, dict[str, Any]] = {s["order"]: s for s in OPERATION_SPECS}
SPEC_BY_OP: dict[str, dict[str, Any]] = {s["operation"]: s for s in OPERATION_SPECS}


# ---------------------------------------------------------------------------
# Formatting & Checker Helpers
# ---------------------------------------------------------------------------

def _rng_for(order: int, seed: int) -> random.Random:
    return random.Random((int(order) * 1000003) ^ (int(seed) * 9176 + 137))


def _fmt_frac(val: Fraction) -> str:
    if val.denominator == 1:
        return str(val.numerator)
    return f"{val.numerator}/{val.denominator}"


def _fmt_decimal_frac(val: Fraction) -> str:
    """Format a terminating decimal Fraction (denominator divides 10 or 100)."""
    if val.denominator == 1:
        return str(val.numerator)
    if 10 % val.denominator == 0:
        scaled = val.numerator * (10 // val.denominator)
        sign = "-" if scaled < 0 else ""
        scaled = abs(scaled)
        return f"{sign}{scaled // 10}.{scaled % 10}"
    if 100 % val.denominator == 0:
        scaled = val.numerator * (100 // val.denominator)
        sign = "-" if scaled < 0 else ""
        scaled = abs(scaled)
        return f"{sign}{scaled // 100}.{scaled % 100:02d}".rstrip("0").rstrip(".")
    return _fmt_frac(val)


def _fmt_latex_frac(val: Fraction) -> str:
    if val.denominator == 1:
        return str(val.numerator)
    return f"\\frac{{{val.numerator}}}{{{val.denominator}}}"


def _escape_xml(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&apos;")
    )


def _make_part(key: str, label: str, mode: str) -> dict[str, Any]:
    if mode == "number":
        return {
            "key": key,
            "label": label,
            "checker": "rational_checker",
            "checker_key": "rational_checker",
            "equivalence_type": "numeric_equivalence",
        }
    if mode == "expression":
        return {
            "key": key,
            "label": label,
            "checker": "expression_checker",
            "checker_key": "expression_checker",
            "equivalence_type": "algebraic_equivalence",
        }
    choices_map = {
        "yes_no": ["是", "否"],
        "A_B": ["A", "B"],
        "A_B_C": ["A", "B", "C"],
        "A_B_C_D": ["A", "B", "C", "D"],
    }
    if mode not in choices_map:
        raise ValueError(f"Unsupported field mode: {mode}")
    return {
        "key": key,
        "label": label,
        "checker": "text_short_checker",
        "checker_key": "text_short_checker",
        "equivalence_type": "normalized_string",
        "input_type": "select",
        "choices": list(choices_map[mode]),
    }


def _build_payload(
    spec: dict[str, Any],
    question_text: str,
    answer: dict[str, str],
    labels: list[str],
    reference_solution: list[str],
    svg: str | None = None,
) -> dict[str, Any]:
    parts = [
        _make_part(key, label, mode)
        for (key, mode), label in zip(spec["fields"], labels)
    ]
    payload: dict[str, Any] = {
        "question_text": question_text,
        "question": question_text,
        "answer": dict(answer),
        "correct_answer": dict(answer),
        "answer_type": "multi_part",
        "presentation_mode": "multiple_inputs",
        "component_id": spec["source_anchor_id"],
        "problem_type_id": spec["operation"],
        "skill_id": spec["skill_id"],
        "source_kind": spec["stage"],
        "stage": spec["stage"],
        "assessment_position": spec["assessment_position"],
        "variation_available": True,
        "handwriting_allowed": True,
        "answer_contract": {
            "answer_type": "multi_part",
            "checker": "multi_part_answer_checker",
            "parts": parts,
        },
        "reference_solution": list(reference_solution),
    }
    if svg is not None:
        payload["svg"] = svg
    return payload


def _shuffled_relation_options(rng: random.Random) -> tuple[dict[str, str], str]:
    """Return (symbol -> letter) mapping and formatted option legend."""
    rels = [">", "=", "<"]
    rng.shuffle(rels)
    letters = ["A", "B", "C"]
    sym_to_letter = {sym: let for let, sym in zip(letters, rels)}
    legend = "、".join(f"({let}) {sym}" for let, sym in zip(letters, rels))
    return sym_to_letter, legend


def _shuffled_text_options(
    rng: random.Random, options: list[tuple[str, bool]]
) -> tuple[str, str]:
    """Shuffle (text, is_correct) options into A/B/C(/D). Return (correct_letter, formatted_str)."""
    items = list(options)
    rng.shuffle(items)
    letters = ["A", "B", "C", "D"][: len(items)]
    correct_letter = ""
    lines = []
    for let, (txt, is_ok) in zip(letters, items):
        lines.append(f"({let}) {txt}")
        if is_ok:
            correct_letter = let
    return correct_letter, "\n".join(lines)


def _is_square_free(n: int) -> bool:
    if n <= 1:
        return False
    d = 2
    while d * d <= n:
        if n % (d * d) == 0:
            return False
        d += 1
    return True


def _is_perfect_square(n: int) -> bool:
    if n < 0:
        return False
    r = math.isqrt(n)
    return r * r == n


# ---------------------------------------------------------------------------
# SVG Geometry Helpers (Safe tags only, mobile-friendly viewBox)
# ---------------------------------------------------------------------------

def _fit_points(
    pts: dict[str, tuple[float, float]],
    width: int,
    height: int,
    pad_x: float = 42.0,
    pad_y: float = 38.0,
) -> dict[str, tuple[float, float]]:
    """Map mathematical (x, y up) coordinates to SVG (x, y down) with uniform scale."""
    xs = [p[0] for p in pts.values()]
    ys = [p[1] for p in pts.values()]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    span_x = max(max_x - min_x, 1e-6)
    span_y = max(max_y - min_y, 1e-6)
    avail_w = width - 2 * pad_x
    avail_h = height - 2 * pad_y
    scale = min(avail_w / span_x, avail_h / span_y)
    cx = (min_x + max_x) / 2.0
    cy = (min_y + max_y) / 2.0
    out: dict[str, tuple[float, float]] = {}
    for k, (x, y) in pts.items():
        sx = width / 2.0 + (x - cx) * scale
        sy = height / 2.0 - (y - cy) * scale
        out[k] = (round(sx, 1), round(sy, 1))
    return out


def _unit(dx: float, dy: float) -> tuple[float, float]:
    norm = math.hypot(dx, dy)
    if norm < 1e-9:
        return (0.0, -1.0)
    return (dx / norm, dy / norm)


def _label_pos(
    p: tuple[float, float],
    ref: tuple[float, float],
    dist: float = 16.0,
) -> tuple[float, float]:
    """Place vertex label away from reference point (centroid)."""
    ux, uy = _unit(p[0] - ref[0], p[1] - ref[1])
    return (round(p[0] + ux * dist, 1), round(p[1] + uy * dist + 5.0, 1))


def _mid_offset(
    p1: tuple[float, float],
    p2: tuple[float, float],
    away_from: tuple[float, float],
    dist: float = 15.0,
) -> tuple[float, float]:
    mx = (p1[0] + p2[0]) / 2.0
    my = (p1[1] + p2[1]) / 2.0
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    nx, ny = _unit(-dy, dx)
    # Ensure normal points away from away_from
    if nx * (mx - away_from[0]) + ny * (my - away_from[1]) < 0:
        nx, ny = -nx, -ny
    return (round(mx + nx * dist, 1), round(my + ny * dist + 4.0, 1))


def _right_angle_mark(
    vertex: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    size: float = 11.0,
) -> str:
    u1x, u1y = _unit(p1[0] - vertex[0], p1[1] - vertex[1])
    u2x, u2y = _unit(p2[0] - vertex[0], p2[1] - vertex[1])
    a = (vertex[0] + u1x * size, vertex[1] + u1y * size)
    b = (a[0] + u2x * size, a[1] + u2y * size)
    c = (vertex[0] + u2x * size, vertex[1] + u2y * size)
    pts = f"{a[0]:.1f},{a[1]:.1f} {b[0]:.1f},{b[1]:.1f} {c[0]:.1f},{c[1]:.1f}"
    return f'<polyline points="{pts}" fill="none" stroke="#334155" stroke-width="1.5" />'


def _tick_mark(
    p1: tuple[float, float], p2: tuple[float, float], half_len: float = 6.0
) -> str:
    mx = (p1[0] + p2[0]) / 2.0
    my = (p1[1] + p2[1]) / 2.0
    ux, uy = _unit(-(p2[1] - p1[1]), p2[0] - p1[0])
    x1, y1 = mx - ux * half_len, my - uy * half_len
    x2, y2 = mx + ux * half_len, my + uy * half_len
    return (
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
        f'stroke="#dc2626" stroke-width="1.8" />'
    )


def _svg_text(
    x: float,
    y: float,
    text: str,
    size: int = 14,
    fill: str = "#0f172a",
    weight: str = "600",
    anchor: str = "middle",
) -> str:
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}">{_escape_xml(text)}</text>'
    )


def _wrap_svg(width: int, height: int, elements: list[str]) -> str:
    body = "".join(elements)
    return (
        f'<svg viewBox="0 0 {width} {height}">'
        f'<rect x="0" y="0" width="{width}" height="{height}" fill="#ffffff" />'
        f"{body}</svg>"
    )


# ---------------------------------------------------------------------------
# Generators for Operations 1..27
# ---------------------------------------------------------------------------

def _gen_op01(spec: dict[str, Any], seed: int) -> dict[str, Any]:
    rng = _rng_for(1, seed)
    # Valid triple
    a1 = rng.randint(3, 11)
    b1 = rng.randint(a1, a1 + 7)
    c1 = rng.randint(b1, a1 + b1 - 1)
    if a1 + b1 <= c1:
        c1 = a1 + b1 - 1
    t_valid = [Fraction(a1), Fraction(b1), Fraction(c1)]
    rng.shuffle(t_valid)

    # Equality boundary triple
    a2 = rng.randint(2, 10)
    b2 = rng.randint(a2, a2 + 7)
    c2 = a2 + b2
    t_eq = [Fraction(a2), Fraction(b2), Fraction(c2)]
    rng.shuffle(t_eq)

    # Invalid strictly less triple
    a3 = rng.randint(2, 9)
    b3 = rng.randint(a3, a3 + 6)
    c3 = a3 + b3 + rng.randint(1, 5)
    t_inv = [Fraction(a3), Fraction(b3), Fraction(c3)]
    rng.shuffle(t_inv)

    items = [
        (t_valid, "是", "valid"),
        (t_eq, "否", "eq"),
        (t_inv, "否", "inv"),
    ]
    rng.shuffle(items)

    lines = ["判斷下列各組線段長度（單位：公分）是否能圍成一個三角形（請選「是」或「否」）："]
    answer: dict[str, str] = {}
    sol: list[str] = ["根據三角形三邊長關係，任意兩邊長之和必須大於第三邊（只需檢查較短兩邊之和是否大於最長邊）。"]
    for idx, (triple, ans, kind) in enumerate(items, start=1):
        s_sorted = sorted(triple)
        disp = "、".join(_fmt_frac(x) for x in triple)
        lines.append(f"({idx}) {disp}")
        answer[f"part_{idx}"] = ans
        lhs = s_sorted[0] + s_sorted[1]
        if kind == "valid":
            rel = ">"
            res = "可以圍成三角形，故選「是」。"
        elif kind == "eq":
            rel = "="
            res = "兩邊和等於第三邊，無法圍成三角形，故選「否」。"
        else:
            rel = "<"
            res = "兩邊和小於第三邊，無法圍成三角形，故選「否」。"
        sol.append(
            f"({idx}) 較短兩邊和為 {_fmt_frac(s_sorted[0])} + {_fmt_frac(s_sorted[1])} = "
            f"{_fmt_frac(lhs)} {rel} {_fmt_frac(s_sorted[2])}，{res}"
        )

    return _build_payload(
        spec,
        "\n".join(lines),
        answer,
        ["第 (1) 組能否圍成三角形", "第 (2) 組能否圍成三角形", "第 (3) 組能否圍成三角形"],
        sol,
    )


def _gen_op02(spec: dict[str, Any], seed: int) -> dict[str, Any]:
    rng = _rng_for(2, seed)
    case = seed % 3  # 0: short feasible, 1: equality boundary, 2: short strictly invalid
    if case == 0:
        s = rng.randint(4, 12)
        L = rng.randint(s + 1, 2 * s - 1)
    elif case == 1:
        s = rng.randint(3, 11)
        L = 2 * s
    else:
        s = rng.randint(3, 10)
        L = rng.randint(2 * s + 1, 2 * s + 6)

    claims = [
        (s, "是" if 2 * s > L else "否", "short"),
        (L, "是", "long"),
    ]
    rng.shuffle(claims)

    q = (
        f"已知有兩條長度分別為 {s} 公分與 {L} 公分的線段，請判斷下列兩種說法是否正確（請選「是」或「否」）：\n"
        f"(1) 若再取一條長 {claims[0][0]} 公分的線段，可以圍成一個等腰三角形。\n"
        f"(2) 若再取一條長 {claims[1][0]} 公分的線段，可以圍成一個等腰三角形。"
    )
    answer = {"part_1": claims[0][1], "part_2": claims[1][1]}
    sol = ["檢查所形成的兩組三邊長是否滿足「較短兩邊長之和 > 最長邊」："]
    for idx, (extra, ans, kind) in enumerate(claims, start=1):
        sides = sorted([s, L, extra])
        total = sides[0] + sides[1]
        if total > sides[2]:
            sol.append(
                f"({idx}) 三邊長為 {sides[0]}、{sides[1]}、{sides[2]}，"
                f"{sides[0]} + {sides[1]} = {total} > {sides[2]}，且有兩邊相等，可圍成等腰三角形，故選「是」。"
            )
        elif total == sides[2]:
            sol.append(
                f"({idx}) 三邊長為 {sides[0]}、{sides[1]}、{sides[2]}，"
                f"{sides[0]} + {sides[1]} = {total} = {sides[2]}，不滿足嚴格大於，無法圍成三角形，故選「否」。"
            )
        else:
            sol.append(
                f"({idx}) 三邊長為 {sides[0]}、{sides[1]}、{sides[2]}，"
                f"{sides[0]} + {sides[1]} = {total} < {sides[2]}，無法圍成三角形，故選「否」。"
            )

    return _build_payload(
        spec,
        q,
        answer,
        ["第 (1) 說法是否正確", "第 (2) 說法是否正確"],
        sol,
    )


def _gen_op03(spec: dict[str, Any], seed: int) -> dict[str, Any]:
    rng = _rng_for(3, seed)
    a = 2
    b = 3 + ((seed * 3 + rng.randint(0, 2)) % 22)
    pair = [a, b]
    rng.shuffle(pair)
    unit = "公分" if seed % 2 == 1 else "公尺"
    lo = b - a
    hi = b + a
    vals = [lo + 1, lo + 2, lo + 3]

    q = (
        f"已知一個三角形的兩邊長分別為 {pair[0]} {unit}與 {pair[1]} {unit}，"
        f"且第三邊長為整數（單位：{unit}）。\n"
        f"請由小到大依序寫出第三邊所有可能的整數長度。"
    )
    answer = {
        "part_1": str(vals[0]),
        "part_2": str(vals[1]),
        "part_3": str(vals[2]),
    }
    sol = [
        f"設第三邊長為 x {unit}，由三角形兩邊差小於第三邊、兩邊和大於第三邊，得 {b} - {a} < x < {b} + {a}。",
        f"即 {lo} < x < {hi}。",
        f"因為 x 為整數，所以 x 所有可能的值由小到大為 {vals[0]}、{vals[1]}、{vals[2]}。",
    ]
    return _build_payload(
        spec,
        q,
        answer,
        ["第 1 個（最小）可能整數長度", "第 2 個可能整數長度", "第 3 個（最大）可能整數長度"],
        sol,
    )


def _gen_op04(spec: dict[str, Any], seed: int) -> dict[str, Any]:
    rng = _rng_for(4, seed)
    place_sets = [
        ("學校", "公園", "圖書館"),
        ("小明家", "車站", "超商"),
        ("郵局", "書局", "體育館"),
        ("醫院", "市場", "美術館"),
    ]
    p1, p2, p3 = place_sets[seed % len(place_sets)]

    # Find exact terminating decimals d_short, d_long with exactly 5 integers in (d_long - d_short, d_long + d_short)
    d_short = Fraction(25, 10)
    d_long = Fraction(53, 10)
    for _ in range(200):
        s_t = rng.randint(21, 29)
        if s_t % 10 == 0:
            continue
        l_t = rng.randint(max(s_t + 15, 42), 119)
        if l_t % 10 == 0:
            continue
        ds = Fraction(s_t, 10)
        dl = Fraction(l_t, 10)
        lo = dl - ds
        hi = dl + ds
        min_int = (lo.numerator // lo.denominator) + 1
        max_int = (hi.numerator - 1) // hi.denominator
        if max_int - min_int + 1 == 5:
            d_short, d_long = ds, dl
            break

    lo = d_long - d_short
    hi = d_long + d_short
    min_int = (lo.numerator // lo.denominator) + 1
    max_int = (hi.numerator - 1) // hi.denominator
    vals = list(range(min_int, max_int + 1))

    # Build clean SVG distance table
    rows = [
        (f"{p1} － {p2}", f"{_fmt_decimal_frac(d_short)} 公里"),
        (f"{p2} － {p3}", f"{_fmt_decimal_frac(d_long)} 公里"),
        (f"{p1} － {p3}", "? 公里（整數）"),
    ]
    if seed % 2 == 0:
        rows[0], rows[1] = rows[1], rows[0]

    W, H = 360, 168
    elems = [
        '<rect x="16" y="14" width="328" height="140" rx="6" fill="#f8fafc" stroke="#334155" stroke-width="1.6" />',
        '<rect x="16" y="14" width="328" height="34" fill="#e2e8f0" stroke="#334155" stroke-width="1.6" />',
        '<line x1="186" y1="14" x2="186" y2="154" stroke="#334155" stroke-width="1.4" />',
        '<line x1="16" y1="84" x2="344" y2="84" stroke="#94a3b8" stroke-width="1.2" />',
        '<line x1="16" y1="119" x2="344" y2="119" stroke="#94a3b8" stroke-width="1.2" />',
        _svg_text(101, 36, "兩地路徑", 14, "#0f172a", "700"),
        _svg_text(265, 36, "直線距離", 14, "#0f172a", "700"),
    ]
    for i, (r_label, r_dist) in enumerate(rows):
        y = 71 + i * 35
        elems.append(_svg_text(101, y, r_label, 14, "#1e293b", "500"))
        elems.append(
            _svg_text(
                265,
                y,
                r_dist,
                14,
                "#b91c1c" if "?" in r_dist else "#1e293b",
                "700" if "?" in r_dist else "500",
            )
        )
    svg = _wrap_svg(W, H, elems)

    q = (
        f"已知 {p1}、{p2}、{p3} 三地不在同一直線上，三地之間的直線距離如下表所示：\n"
        f"其中 {rows[0][0]} 為 {rows[0][1]}，{rows[1][0]} 為 {rows[1][1]}，"
        f"且 {p1} 與 {p3} 之間的直線距離為整數公里。\n"
        f"請由小到大依序寫出 {p1} 與 {p3} 之間所有可能的整數距離（單位：公里）。"
    )
    answer = {f"part_{i+1}": str(v) for i, v in enumerate(vals)}
    sol = [
        f"三地不在同一直線上，三段直線距離構成三角形，設 {p1} 與 {p3} 的距離為 x 公里。",
        f"由三角形三邊長關係得 {_fmt_decimal_frac(d_long)} - {_fmt_decimal_frac(d_short)} < x < "
        f"{_fmt_decimal_frac(d_long)} + {_fmt_decimal_frac(d_short)}。",
        f"即 {_fmt_decimal_frac(lo)} < x < {_fmt_decimal_frac(hi)}。",
        f"因為 x 為整數，所以由小到大共有 5 個可能值：" + "、".join(str(v) for v in vals) + "。",
    ]
    return _build_payload(
        spec,
        q,
        answer,
        [f"第 {i+1} 個可能整數距離" for i in range(5)],
        sol,
        svg=svg,
    )


def _quad_diagonal_svg(a: int, b: int, c: int, d: int, x_draw: float) -> str:
    """Accurate SVG of quadrilateral ABCD with diagonal BD of length x_draw."""
    # Place B=(0,0), D=(x_draw, 0)
    # A above BD with AB=a, AD=b
    xa = (a * a + x_draw * x_draw - b * b) / (2.0 * x_draw)
    ya = math.sqrt(max(a * a - xa * xa, 0.25))
    # C below BD with CB=c, CD=d
    xc = (c * c + x_draw * x_draw - d * d) / (2.0 * x_draw)
    yc = -math.sqrt(max(c * c - xc * xc, 0.25))

    W, H = 360, 250
    pts = _fit_points(
        {"A": (xa, ya), "B": (0.0, 0.0), "C": (xc, yc), "D": (x_draw, 0.0)},
        W,
        H,
        pad_x=48.0,
        pad_y=36.0,
    )
    cx = sum(p[0] for p in pts.values()) / 4.0
    cy = sum(p[1] for p in pts.values()) / 4.0
    center = (cx, cy)

    poly = " ".join(f"{pts[k][0]},{pts[k][1]}" for k in ("A", "B", "C", "D"))
    elems = [
        f'<polygon points="{poly}" fill="#f8fafc" stroke="#1e293b" stroke-width="2" />',
        f'<line x1="{pts["B"][0]}" y1="{pts["B"][1]}" x2="{pts["D"][0]}" y2="{pts["D"][1]}" '
        f'stroke="#2563eb" stroke-width="1.8" stroke-dasharray="6,4" />',
    ]
    for name in ("A", "B", "C", "D"):
        lx, ly = _label_pos(pts[name], center, 18.0)
        elems.append(_svg_text(lx, ly, name, 15, "#0f172a", "700"))

    for (u, v, val) in [("A", "B", a), ("A", "D", b), ("B", "C", c), ("C", "D", d)]:
        mx, my = _mid_offset(pts[u], pts[v], center, 15.0)
        elems.append(_svg_text(mx, my, str(val), 14, "#0369a1", "600"))

    return _wrap_svg(W, H, elems)


def _sample_quad_sides(rng: random.Random, min_count: int = 2) -> tuple[int, int, int, int, int, int]:
    for _ in range(300):
        a = rng.randint(5, 16)
        b = rng.randint(4, 15)
        c = rng.randint(5, 16)
        d = rng.randint(4, 15)
        if abs(a - b) == abs(c - d) or (a + b) == (c + d):
            continue
        lo = max(abs(a - b), abs(c - d))
        hi = min(a + b, c + d)
        if hi - lo - 1 >= min_count and lo >= 1:
            return a, b, c, d, lo, hi
    return 8, 5, 10, 6, 4, 13


def _gen_op05(spec: dict[str, Any], seed: int) -> dict[str, Any]:
    rng = _rng_for(5, seed)
    a, b, c, d, lo, hi = _sample_quad_sides(rng, min_count=2)
    max_x = hi - 1
    svg = _quad_diagonal_svg(a, b, c, d, (lo + hi) / 2.0)

    q = (
        f"如圖，在四邊形 ABCD 中，已知 AB = {a}、AD = {b}、BC = {c}、CD = {d}，"
        f"且對角線 BD 的長度為整數。\n"
        f"求對角線 BD 長度的最大可能整數值。"
    )
    answer = {"part_1": str(max_x)}
    sol = [
        f"在 △ABD 中，|{a} - {b}| < BD < {a} + {b}，即 {abs(a - b)} < BD < {a + b}。",
        f"在 △CBD 中，|{c} - {d}| < BD < {c} + {d}，即 {abs(c - d)} < BD < {c + d}。",
        f"同時滿足兩式，取交集得 {lo} < BD < {hi}。",
        f"因為 BD 為整數，所以 BD 的最大可能整數值為 {max_x}。",
    ]
    return _build_payload(spec, q, answer, ["對角線 BD 的最大整數值"], sol, svg=svg)


def _gen_op06(spec: dict[str, Any], seed: int) -> dict[str, Any]:
    rng = _rng_for(6, seed)
    a, b, c, d, lo, hi = _sample_quad_sides(rng, min_count=3)
    max_x = hi - 1
    min_x = lo + 1
    svg = _quad_diagonal_svg(a, b, c, d, (lo + hi) / 2.0)

    q = (
        f"如圖，在四邊形 ABCD 中，已知 AB = {a}、AD = {b}、BC = {c}、CD = {d}，"
        f"且對角線 BD 的長度為整數。\n"
        f"請分別求出對角線 BD 長度的：\n"
        f"(1) 最大可能整數值\n"
        f"(2) 最小可能整數值"
    )
    answer = {"part_1": str(max_x), "part_2": str(min_x)}
    sol = [
        f"在 △ABD 中，{abs(a - b)} < BD < {a + b}。",
        f"在 △CBD 中，{abs(c - d)} < BD < {c + d}。",
        f"取共同範圍得 {lo} < BD < {hi}。",
        f"因為 BD 為整數，所以最大值為 {max_x}，最小值為 {min_x}。",
    ]
    return _build_payload(
        spec,
        q,
        answer,
        ["對角線 BD 的最大整數值", "對角線 BD 的最小整數值"],
        sol,
        svg=svg,
    )


def _gen_op07(spec: dict[str, Any], seed: int) -> dict[str, Any]:
    rng = _rng_for(7, seed)
    # Choose acute-base triangle ABC with AB = c, AC = b, c != b, altitude AD with D strictly on BC
    ab = rng.randint(7, 16)
    ac = rng.randint(7, 16)
    while ac == ab:
        ac = rng.randint(7, 16)
    # Choose base bc such that D is strictly inside BC: bc^2 > |ab^2 - ac^2| and bc < ab + ac
    lo_bc = math.isqrt(abs(ab * ab - ac * ac)) + 2
    hi_bc = ab + ac - 2
    bc = rng.randint(lo_bc, max(lo_bc, hi_bc))

    # Exact coordinates: B=(0,0), C=(bc,0)
    xd = (ab * ab + bc * bc - ac * ac) / (2.0 * bc)
    yd = math.sqrt(max(ab * ab - xd * xd, 1.0))

    W, H = 360, 240
    pts = _fit_points(
        {"A": (xd, yd), "B": (0.0, 0.0), "C": (float(bc), 0.0), "D": (xd, 0.0)},
        W,
        H,
        pad_x=44.0,
        pad_y=36.0,
    )
    center = (
        (pts["A"][0] + pts["B"][0] + pts["C"][0]) / 3.0,
        (pts["A"][1] + pts["B"][1] + pts["C"][1]) / 3.0,
    )
    elems = [
        f'<polygon points="{pts["A"][0]},{pts["A"][1]} {pts["B"][0]},{pts["B"][1]} {pts["C"][0]},{pts["C"][1]}" '
        f'fill="#f8fafc" stroke="#1e293b" stroke-width="2" />',
        f'<line x1="{pts["A"][0]}" y1="{pts["A"][1]}" x2="{pts["D"][0]}" y2="{pts["D"][1]}" '
        f'stroke="#2563eb" stroke-width="1.8" stroke-dasharray="5,4" />',
        _right_angle_mark(pts["D"], pts["A"], pts["C"], 11.0),
    ]
    for name in ("A", "B", "C"):
        lx, ly = _label_pos(pts[name], center, 17.0)
        elems.append(_svg_text(lx, ly, name, 15, "#0f172a", "700"))
    elems.append(_svg_text(pts["D"][0], pts["D"][1] + 20.0, "D", 15, "#0f172a", "700"))

    mab = _mid_offset(pts["A"], pts["B"], center, 16.0)
    mac = _mid_offset(pts["A"], pts["C"], center, 16.0)
    elems.append(_svg_text(mab[0], mab[1], str(ab), 14, "#0369a1", "600"))
    elems.append(_svg_text(mac[0], mac[1], str(ac), 14, "#0369a1", "600"))
    svg = _wrap_svg(W, H, elems)

    sym_to_letter, legend = _shuffled_relation_options(rng)
    # In △ABC: AB opposite ∠C, AC opposite ∠B
    rel_bc = "<" if ab > ac else ">"
    # ∠BAD = 90 - ∠B, ∠CAD = 90 - ∠C
    rel_top = ">" if rel_bc == "<" else "<"

    q = (
        f"如圖，在 △ABC 中，已知 AB = {ab}、AC = {ac}，AD ⊥ BC 且垂足 D 落在線段 BC 上。\n"
        f"請依照選項代碼 {legend}，比較下列兩組角的大小關係：\n"
        f"(1) ∠B □ ∠C\n"
        f"(2) ∠BAD □ ∠CAD"
    )
    answer = {"part_1": sym_to_letter[rel_bc], "part_2": sym_to_letter[rel_top]}
    sol = [
        f"在 △ABC 中，因為 AB = {ab}、AC = {ac}，大邊對大角，所以 ∠B {rel_bc} ∠C（選 {answer['part_1']}）。",
        f"因為 AD ⊥ BC，在直角 △ABD 與直角 △ACD 中，∠BAD = 90° - ∠B，∠CAD = 90° - ∠C。",
        f"由 ∠B {rel_bc} ∠C 可得 90° - ∠B {rel_top} 90° - ∠C，故 ∠BAD {rel_top} ∠CAD（選 {answer['part_2']}）。",
    ]
    return _build_payload(
        spec, q, answer, ["(1) ∠B 與 ∠C 的大小關係", "(2) ∠BAD 與 ∠CAD 的大小關係"], sol, svg=svg
    )


def _gen_op08(spec: dict[str, Any], seed: int) -> dict[str, Any]:
    rng = _rng_for(8, seed)
    leg = rng.randint(6, 15)
    if seed % 2 == 0:
        base = rng.randint(max(3, leg - 6), leg - 1)
    else:
        base = rng.randint(leg + 1, min(2 * leg - 2, leg + 7))

    # Coordinates for isosceles △ABC with AB = AC = leg, BC = base
    h_val = math.sqrt(leg * leg - (base / 2.0) ** 2)
    W, H = 340, 235
    pts = _fit_points(
        {"A": (base / 2.0, h_val), "B": (0.0, 0.0), "C": (float(base), 0.0)},
        W,
        H,
        pad_x=46.0,
        pad_y=36.0,
    )
    center = (
        (pts["A"][0] + pts["B"][0] + pts["C"][0]) / 3.0,
        (pts["A"][1] + pts["B"][1] + pts["C"][1]) / 3.0,
    )
    elems = [
        f'<polygon points="{pts["A"][0]},{pts["A"][1]} {pts["B"][0]},{pts["B"][1]} {pts["C"][0]},{pts["C"][1]}" '
        f'fill="#f8fafc" stroke="#1e293b" stroke-width="2" />',
        _tick_mark(pts["A"], pts["B"]),
        _tick_mark(pts["A"], pts["C"]),
    ]
    for name in ("A", "B", "C"):
        lx, ly = _label_pos(pts[name], center, 17.0)
        elems.append(_svg_text(lx, ly, name, 15, "#0f172a", "700"))
    for (u, v, val) in [("A", "B", leg), ("A", "C", leg), ("B", "C", base)]:
        mx, my = _mid_offset(pts[u], pts[v], center, 16.0)
        elems.append(_svg_text(mx, my, str(val), 14, "#0369a1", "600"))
    svg = _wrap_svg(W, H, elems)

    sym_to_letter, legend = _shuffled_relation_options(rng)
    # ∠B vs ∠C is always '='
    # ∠A vs ∠B: BC opposite ∠A, AC opposite ∠B => base > leg <=> ∠A > ∠B
    rel_ab = ">" if base > leg else "<"
    pairs = [
        ("∠B", "∠C", "="),
        ("∠A", "∠B", rel_ab),
    ]
    if rng.randint(0, 1) == 1:
        pairs[1] = ("∠B", "∠A", "<" if rel_ab == ">" else ">")
    rng.shuffle(pairs)

    q = (
        f"如圖，在 △ABC 中，已知 AB = AC = {leg}，BC = {base}。\n"
        f"請依照選項代碼 {legend}，比較下列兩組內角的大小關係：\n"
        f"(1) {pairs[0][0]} □ {pairs[0][1]}\n"
        f"(2) {pairs[1][0]} □ {pairs[1][1]}"
    )
    answer = {
        "part_1": sym_to_letter[pairs[0][2]],
        "part_2": sym_to_letter[pairs[1][2]],
    }
    sol = [
        f"在 △ABC 中，AB = AC = {leg}，等邊對等角，所以 ∠B = ∠C。",
        f"又 BC = {base}，AC = {leg}，由大邊對大角可知 ∠A {rel_ab} ∠B。",
        f"因此 (1) {pairs[0][0]} {pairs[0][2]} {pairs[0][1]}（選 {answer['part_1']}），"
        f"(2) {pairs[1][0]} {pairs[1][2]} {pairs[1][1]}（選 {answer['part_2']}）。",
    ]
    return _build_payload(
        spec,
        q,
        answer,
        [f"(1) {pairs[0][0]} 與 {pairs[0][1]} 的大小關係", f"(2) {pairs[1][0]} 與 {pairs[1][1]} 的大小關係"],
        sol,
        svg=svg,
    )


def _gen_op09(spec: dict[str, Any], seed: int) -> dict[str, Any]:
    rng = _rng_for(9, seed)
    s = rng.randint(7, 14)
    ratio = Fraction(rng.randint(3, 7), 10)
    t = float(s * ratio)

    # Math coords (y up): A=(0, s), B=(0, 0), C=(s, 0), D=(s, s)
    # E on BC: E=(t, 0). Vector AE = (t, -s).
    # Rotate AE by -90 deg (clockwise): AG = (-s, -t) => G = (-s, s - t), F = E + (-s, -t) = (t - s, -t)
    raw = {
        "A": (0.0, float(s)),
        "B": (0.0, 0.0),
        "C": (float(s), 0.0),
        "D": (float(s), float(s)),
        "E": (t, 0.0),
        "F": (t - float(s), -t),
        "G": (-float(s), float(s) - t),
    }
    W, H = 360, 270
    pts = _fit_points(raw, W, H, pad_x=44.0, pad_y=36.0)

    sq1 = " ".join(f"{pts[k][0]},{pts[k][1]}" for k in ("A", "B", "C", "D"))
    sq2 = " ".join(f"{pts[k][0]},{pts[k][1]}" for k in ("A", "E", "F", "G"))
    elems = [
        f'<polygon points="{sq1}" fill="#f8fafc" stroke="#1e293b" stroke-width="2" />',
        f'<polygon points="{sq2}" fill="none" stroke="#0284c7" stroke-width="1.9" />',
        f'<line x1="{pts["B"][0]}" y1="{pts["B"][1]}" x2="{pts["G"][0]}" y2="{pts["G"][1]}" '
        f'stroke="#dc2626" stroke-width="1.9" stroke-dasharray="5,4" />',
        _right_angle_mark(pts["B"], pts["A"], pts["C"], 10.0),
    ]
    c1 = (
        (pts["A"][0] + pts["C"][0]) / 2.0,
        (pts["A"][1] + pts["C"][1]) / 2.0,
    )
    c2 = (
        (pts["A"][0] + pts["F"][0]) / 2.0,
        (pts["A"][1] + pts["F"][1]) / 2.0,
    )
    label_offsets = {
        "A": (pts["A"][0], pts["A"][1] - 14.0),
        "B": (pts["B"][0] + 13.0, pts["B"][1] + 16.0),
        "C": (pts["C"][0] + 14.0, pts["C"][1] + 14.0),
        "D": (pts["D"][0] + 14.0, pts["D"][1] - 8.0),
        "E": (pts["E"][0] + 4.0, pts["E"][1] + 18.0),
        "F": _label_pos(pts["F"], c2, 16.0),
        "G": _label_pos(pts["G"], c2, 16.0),
    }
    for name, (lx, ly) in label_offsets.items():
        elems.append(_svg_text(lx, ly, name, 14, "#0f172a", "700"))
    svg = _wrap_svg(W, H, elems)

    sym_to_letter, legend = _shuffled_relation_options(rng)
    flip = rng.randint(0, 1) == 1
    if not flip:
        lhs, rhs, rel = "∠ABG", "∠AGB", ">"
    else:
        lhs, rhs, rel = "∠AGB", "∠ABG", "<"

    q = (
        f"如圖，四邊形 ABCD 與四邊形 AEFG 皆為正方形，且點 E 落在線段 BC 上（不與 B、C 重合），連接 BG。\n"
        f"請依照選項代碼 {legend}，比較 {lhs} 與 {rhs} 的大小關係：\n"
        f"{lhs} □ {rhs}"
    )
    answer = {"part_1": sym_to_letter[rel]}
    sol = [
        "因為 ABCD 是正方形，所以 ∠ABE = 90°，△ABE 為直角三角形。",
        "在直角 △ABE 中，斜邊 AE 大於股 AB，即 AE > AB。",
        "又 AEFG 是正方形，所以 AG = AE，因此 AG > AB。",
        f"在 △ABG 中，由大邊對大角得 ∠ABG > ∠AGB，故 {lhs} {rel} {rhs}（選 {answer['part_1']}）。",
    ]
    return _build_payload(
        spec, q, answer, [f"{lhs} 與 {rhs} 的大小關係"], sol, svg=svg
    )


def _gen_op10(spec: dict[str, Any], seed: int) -> dict[str, Any]:
    rng = _rng_for(10, seed)
    s = rng.randint(8, 16)
    ratio = Fraction(rng.randint(25, 75), 100)
    t = float(s * ratio)

    # Square ABCD with E strictly on AD; vary orientation (horizontal flip)
    if seed % 2 == 0:
        raw = {
            "A": (0.0, float(s)),
            "D": (float(s), float(s)),
            "C": (float(s), 0.0),
            "B": (0.0, 0.0),
            "E": (t, float(s)),
        }
    else:
        raw = {
            "D": (0.0, float(s)),
            "A": (float(s), float(s)),
            "B": (float(s), 0.0),
            "C": (0.0, 0.0),
            "E": (float(s) - t, float(s)),
        }

    W, H = 340, 250
    pts = _fit_points(raw, W, H, pad_x=46.0, pad_y=36.0)
    center = (
        (pts["A"][0] + pts["C"][0]) / 2.0,
        (pts["A"][1] + pts["C"][1]) / 2.0,
    )
    sq = " ".join(f"{pts[k][0]},{pts[k][1]}" for k in ("A", "B", "C", "D"))
    elems = [
        f'<polygon points="{sq}" fill="#f8fafc" stroke="#1e293b" stroke-width="2" />',
        f'<line x1="{pts["B"][0]}" y1="{pts["B"][1]}" x2="{pts["E"][0]}" y2="{pts["E"][1]}" '
        f'stroke="#0284c7" stroke-width="1.9" />',
        f'<line x1="{pts["C"][0]}" y1="{pts["C"][1]}" x2="{pts["E"][0]}" y2="{pts["E"][1]}" '
        f'stroke="#dc2626" stroke-width="1.9" />',
        _right_angle_mark(pts["D"], pts["A"], pts["C"], 11.0),
    ]
    for name in ("A", "B", "C", "D"):
        lx, ly = _label_pos(pts[name], center, 17.0)
        elems.append(_svg_text(lx, ly, name, 15, "#0f172a", "700"))
    elems.append(_svg_text(pts["E"][0], pts["E"][1] - 12.0, "E", 15, "#b91c1c", "700"))
    svg = _wrap_svg(W, H, elems)

    sym_to_letter, legend = _shuffled_relation_options(rng)
    flip = rng.randint(0, 1) == 1
    if not flip:
        lhs, rhs, rel = "∠EBC", "∠BEC", ">"
    else:
        lhs, rhs, rel = "∠BEC", "∠EBC", "<"

    q = (
        f"如圖，四邊形 ABCD 為正方形，點 E 落在線段 AD 上（不與 A、D 重合），連接 BE、CE。\n"
        f"請依照選項代碼 {legend}，比較 {lhs} 與 {rhs} 的大小關係：\n"
        f"{lhs} □ {rhs}"
    )
    answer = {"part_1": sym_to_letter[rel]}
    sol = [
        "因為 ABCD 是正方形，所以 CD = BC 且 ∠D = 90°。",
        "在直角 △CDE 中，斜邊 CE 大於股 CD，因此 CE > CD = BC。",
        f"在 △EBC 中，CE 所對的角為 ∠EBC，BC 所對的角為 ∠BEC，由大邊對大角得 ∠EBC > ∠BEC。",
        f"故 {lhs} {rel} {rhs}（選 {answer['part_1']}）。",
    ]
    return _build_payload(
        spec, q, answer, [f"{lhs} 與 {rhs} 的大小關係"], sol, svg=svg
    )


def _gen_op11(spec: dict[str, Any], seed: int) -> dict[str, Any]:
    rng = _rng_for(11, seed)
    case = seed % 3  # 0: <60, 1: ==60, 2: >60
    if case == 0:
        theta = rng.choice([36, 40, 44, 48, 50, 52, 54, 56])
    elif case == 1:
        theta = 60
    else:
        theta = rng.choice([64, 68, 70, 74, 80, 86, 94, 104, 112])

    base_ang = Fraction(180 - theta, 2)
    # Exact SVG of isosceles triangle with vertex angle theta
    rad = math.radians(theta / 2.0)
    leg_len = 10.0
    half_base = leg_len * math.sin(rad)
    h_val = leg_len * math.cos(rad)
    W, H = 340, 235
    pts = _fit_points(
        {"A": (0.0, h_val), "B": (-half_base, 0.0), "C": (half_base, 0.0)},
        W,
        H,
        pad_x=46.0,
        pad_y=36.0,
    )
    center = (
        (pts["A"][0] + pts["B"][0] + pts["C"][0]) / 3.0,
        (pts["A"][1] + pts["B"][1] + pts["C"][1]) / 3.0,
    )
    elems = [
        f'<polygon points="{pts["A"][0]},{pts["A"][1]} {pts["B"][0]},{pts["B"][1]} {pts["C"][0]},{pts["C"][1]}" '
        f'fill="#f8fafc" stroke="#1e293b" stroke-width="2" />',
        _tick_mark(pts["A"], pts["B"]),
        _tick_mark(pts["A"], pts["C"]),
    ]
    for name in ("A", "B", "C"):
        lx, ly = _label_pos(pts[name], center, 17.0)
        elems.append(_svg_text(lx, ly, name, 15, "#0f172a", "700"))
    elems.append(_svg_text(pts["A"][0], pts["A"][1] + 28.0, f"{theta}°", 14, "#0369a1", "600"))
    svg = _wrap_svg(W, H, elems)

    sym_to_letter, legend = _shuffled_relation_options(rng)
    # AB opp ∠C = base_ang, BC opp ∠A = theta
    if base_ang > theta:
        rel_ab_bc = ">"
    elif base_ang == theta:
        rel_ab_bc = "="
    else:
        rel_ab_bc = "<"

    flip = rng.randint(0, 1) == 1
    if not flip:
        lhs, rhs, rel = "AB", "BC", rel_ab_bc
    else:
        lhs, rhs = "BC", "AB"
        rel = "=" if rel_ab_bc == "=" else ("<" if rel_ab_bc == ">" else ">")

    q = (
        f"如圖，在等腰 △ABC 中，已知 AB = AC，頂角 ∠A = {theta}°。\n"
        f"請依照選項代碼 {legend}，比較 {lhs} 與 {rhs} 的大小關係：\n"
        f"{lhs} □ {rhs}"
    )
    answer = {"part_1": sym_to_letter[rel]}
    sol = [
        f"因為 AB = AC，所以 ∠B = ∠C = (180° - {theta}°) ÷ 2 = {_fmt_frac(base_ang)}°。",
        f"比較 ∠C = {_fmt_frac(base_ang)}° 與 ∠A = {theta}°，可得 ∠C {rel_ab_bc} ∠A。",
        f"在 △ABC 中，由大角對大邊（等角對等邊）得 AB {rel_ab_bc} BC，故 {lhs} {rel} {rhs}（選 {answer['part_1']}）。",
    ]
    return _build_payload(
        spec, q, answer, [f"{lhs} 與 {rhs} 的大小關係"], sol, svg=svg
    )


def _sample_distinct_angles(rng: random.Random) -> tuple[int, int, int]:
    for _ in range(200):
        a = rng.randint(28, 105)
        b = rng.randint(28, 105)
        c = 180 - a - b
        if 25 <= c <= 115 and abs(a - b) >= 7 and abs(b - c) >= 7 and abs(a - c) >= 7:
            return a, b, c
    return 45, 62, 73


def _gen_op12(spec: dict[str, Any], seed: int) -> dict[str, Any]:
    rng = _rng_for(12, seed)
    ang_a, ang_b, ang_c = _sample_distinct_angles(rng)
    angles = {"A": ang_a, "B": ang_b, "C": ang_c}
    given_keys = rng.sample(["A", "B", "C"], 2)
    missing_key = [k for k in ("A", "B", "C") if k not in given_keys][0]

    # Sides opposite to A, B, C are BC, CA, AB
    side_pairs = [("BC", ang_a), ("CA", ang_b), ("AB", ang_c)]
    ordered = [s for s, _ in sorted(side_pairs, key=lambda item: item[1], reverse=True)]
    true_chain = f"{ordered[0]} > {ordered[1]} > {ordered[2]}"

    perms = [
        (ordered[0], ordered[2], ordered[1]),
        (ordered[1], ordered[0], ordered[2]),
        (ordered[1], ordered[2], ordered[0]),
        (ordered[2], ordered[0], ordered[1]),
        (ordered[2], ordered[1], ordered[0]),
    ]
    wrongs = rng.sample(perms, 2)
    opt_items = [(true_chain, True)] + [
        (f"{p[0]} > {p[1]} > {p[2]}", False) for p in wrongs
    ]
    correct_letter, opt_text = _shuffled_text_options(rng, opt_items)

    q = (
        f"在 △ABC 中，已知 ∠{given_keys[0]} = {angles[given_keys[0]]}°、"
        f"∠{given_keys[1]} = {angles[given_keys[1]]}°。\n"
        f"下列哪一個選項正確表示 AB、BC、CA 三邊長的大小關係？\n"
        f"{opt_text}"
    )
    answer = {"part_1": correct_letter}
    sol = [
        f"由三角形內角和 180° 得 ∠{missing_key} = 180° - {angles[given_keys[0]]}° - "
        f"{angles[given_keys[1]]}° = {angles[missing_key]}°。",
        f"三內角分別為 ∠A = {ang_a}°、∠B = {ang_b}°、∠C = {ang_c}°。",
        f"在 △ABC 中，∠A 對 BC、∠B 對 CA、∠C 對 AB，由大角對大邊得 {true_chain}，故選 ({correct_letter})。",
    ]
    return _build_payload(spec, q, answer, ["正確的三邊長大小關係選項"], sol)


def _gen_op13(spec: dict[str, Any], seed: int) -> dict[str, Any]:
    rng = _rng_for(13, seed)
    target = seed % 3  # 0: OA longest, 1: OB longest, 2: OC longest

    def _pick_tri(want_gt: bool) -> tuple[int, int, int]:
        # returns (angle at O, angle opp OB, angle opp other)
        # want_gt True => other > OB => ang_opp_other > ang_opp_OB
        for _ in range(200):
            ang_o = rng.randint(42, 72)
            rem = 180 - ang_o
            opp_ob = rng.randint(40, rem - 40)
            opp_other = rem - opp_ob
            if want_gt and opp_other >= opp_ob + 8:
                return ang_o, opp_ob, opp_other
            if (not want_gt) and opp_ob >= opp_other + 8:
                return ang_o, opp_ob, opp_other
        return (50, 55, 75) if want_gt else (50, 75, 55)

    if target == 0:
        a1, a2, a3 = _pick_tri(True)   # OA > OB
        b1, b2, b3 = _pick_tri(False)  # OB > OC
        longest = "OA"
    elif target == 1:
        a1, a2, a3 = _pick_tri(False)  # OB > OA
        b1, b2, b3 = _pick_tri(False)  # OB > OC
        longest = "OB"
    else:
        a1, a2, a3 = _pick_tri(False)  # OB > OA
        b1, b2, b3 = _pick_tri(True)   # OC > OB
        longest = "OC"

    # Law of Sines with O=(0,0), B=(1,0)
    oa_len = math.sin(math.radians(a3)) / math.sin(math.radians(a2))
    oc_len = math.sin(math.radians(b3)) / math.sin(math.radians(b2))
    pt_a = (oa_len * math.cos(math.radians(a1)), oa_len * math.sin(math.radians(a1)))
    pt_c = (oc_len * math.cos(math.radians(b1)), -oc_len * math.sin(math.radians(b1)))

    W, H = 370, 260
    pts = _fit_points(
        {"O": (0.0, 0.0), "B": (1.0, 0.0), "A": pt_a, "C": pt_c},
        W,
        H,
        pad_x=48.0,
        pad_y=36.0,
    )
    center = (
        (pts["O"][0] + pts["B"][0] + pts["A"][0] + pts["C"][0]) / 4.0,
        (pts["O"][1] + pts["B"][1] + pts["A"][1] + pts["C"][1]) / 4.0,
    )
    elems = [
        f'<polygon points="{pts["O"][0]},{pts["O"][1]} {pts["A"][0]},{pts["A"][1]} {pts["B"][0]},{pts["B"][1]}" '
        f'fill="#f8fafc" stroke="#1e293b" stroke-width="2" />',
        f'<polygon points="{pts["O"][0]},{pts["O"][1]} {pts["B"][0]},{pts["B"][1]} {pts["C"][0]},{pts["C"][1]}" '
        f'fill="#f1f5f9" stroke="#1e293b" stroke-width="2" />',
        f'<line x1="{pts["O"][0]}" y1="{pts["O"][1]}" x2="{pts["B"][0]}" y2="{pts["B"][1]}" '
        f'stroke="#2563eb" stroke-width="2.2" />',
    ]
    for name in ("O", "A", "B", "C"):
        lx, ly = _label_pos(pts[name], center, 18.0)
        elems.append(_svg_text(lx, ly, name, 15, "#0f172a", "700"))

    # Place given angle labels inside each triangle (give a1, a2 in OAB and b1, b2 in OBC)
    def _in_corner(v: tuple[float, float], p1: tuple[float, float], p2: tuple[float, float], dist: float = 28.0) -> tuple[float, float]:
        u1 = _unit(p1[0] - v[0], p1[1] - v[1])
        u2 = _unit(p2[0] - v[0], p2[1] - v[1])
        bx, by = _unit(u1[0] + u2[0], u1[1] + u2[1])
        return (v[0] + bx * dist, v[1] + by * dist + 4.0)

    for pos, deg in [
        (_in_corner(pts["O"], pts["A"], pts["B"], 34.0), a1),
        (_in_corner(pts["A"], pts["O"], pts["B"], 28.0), a2),
        (_in_corner(pts["O"], pts["B"], pts["C"], 34.0), b1),
        (_in_corner(pts["C"], pts["O"], pts["B"], 28.0), b2),
    ]:
        elems.append(_svg_text(pos[0], pos[1], f"{deg}°", 12, "#0369a1", "600"))
    svg = _wrap_svg(W, H, elems)

    opt_items = [(seg, seg == longest) for seg in ("OA", "OB", "OC")]
    correct_letter, opt_text = _shuffled_text_options(rng, opt_items)

    q = (
        f"如圖，△OAB 與 △OBC 共用邊 OB。已知 ∠AOB = {a1}°、∠OAB = {a2}°、"
        f"∠BOC = {b1}°、∠OCB = {b2}°。\n"
        f"請問線段 OA、OB、OC 中，哪一條線段最長？\n"
        f"{opt_text}"
    )
    answer = {"part_1": correct_letter}
    rel1 = ">" if a3 > a2 else "<"
    rel2 = ">" if b3 > b2 else "<"
    sol = [
        f"在 △OAB 中，∠OBA = 180° - {a1}° - {a2}° = {a3}°，比較 ∠OBA = {a3}° 與 ∠OAB = {a2}°，由大角對大邊得 OA {rel1} OB。",
        f"在 △OBC 中，∠OBC = 180° - {b1}° - {b2}° = {b3}°，比較 ∠OBC = {b3}° 與 ∠OCB = {b2}°，由大角對大邊得 OC {rel2} OB。",
        f"綜合兩式可知三條線段中最長的是 {longest}，故選 ({correct_letter})。",
    ]
    return _build_payload(spec, q, answer, ["最長的線段選項"], sol, svg=svg)


def _gen_op14(spec: dict[str, Any], seed: int) -> dict[str, Any]:
    rng = _rng_for(14, seed)
    # Quadrilateral ABCD split along DB
    # Chain 1: DA > DB > DC; Chain 2: DC > DB > DA
    chain_da_first = (seed % 2 == 0)

    def _pick_tri(want_side_gt_db: bool) -> tuple[int, int, int]:
        # returns (angle at D, angle opp DB, angle opp D-side)
        for _ in range(200):
            ang_d = rng.randint(42, 72)
            rem = 180 - ang_d
            opp_db = rng.randint(40, rem - 40)
            opp_side = rem - opp_db
            if want_side_gt_db and opp_side >= opp_db + 8:
                return ang_d, opp_db, opp_side
            if (not want_side_gt_db) and opp_db >= opp_side + 8:
                return ang_d, opp_db, opp_side
        return (52, 54, 74) if want_side_gt_db else (52, 74, 54)

    if chain_da_first:
        d1, ang_a, b1 = _pick_tri(True)   # DA > DB
        d2, ang_c, b2 = _pick_tri(False)  # DB > DC
        ordered = ("DA", "DB", "DC")
    else:
        d1, ang_a, b1 = _pick_tri(False)  # DB > DA
        d2, ang_c, b2 = _pick_tri(True)   # DC > DB
        ordered = ("DC", "DB", "DA")

    # Coordinates: D=(0,0), B=(1,0)
    da_len = math.sin(math.radians(b1)) / math.sin(math.radians(ang_a))
    dc_len = math.sin(math.radians(b2)) / math.sin(math.radians(ang_c))
    pt_a = (da_len * math.cos(math.radians(d1)), da_len * math.sin(math.radians(d1)))
    pt_c = (dc_len * math.cos(math.radians(d2)), -dc_len * math.sin(math.radians(d2)))

    W, H = 370, 260
    pts = _fit_points(
        {"D": (0.0, 0.0), "B": (1.0, 0.0), "A": pt_a, "C": pt_c},
        W,
        H,
        pad_x=48.0,
        pad_y=36.0,
    )
    center = (
        (pts["D"][0] + pts["B"][0] + pts["A"][0] + pts["C"][0]) / 4.0,
        (pts["D"][1] + pts["B"][1] + pts["A"][1] + pts["C"][1]) / 4.0,
    )
    poly = " ".join(f"{pts[k][0]},{pts[k][1]}" for k in ("A", "B", "C", "D"))
    elems = [
        f'<polygon points="{poly}" fill="#f8fafc" stroke="#1e293b" stroke-width="2" />',
        f'<line x1="{pts["D"][0]}" y1="{pts["D"][1]}" x2="{pts["B"][0]}" y2="{pts["B"][1]}" '
        f'stroke="#2563eb" stroke-width="2" stroke-dasharray="5,4" />',
    ]
    for name in ("A", "B", "C", "D"):
        lx, ly = _label_pos(pts[name], center, 18.0)
        elems.append(_svg_text(lx, ly, name, 15, "#0f172a", "700"))

    def _in_corner(v: tuple[float, float], p1: tuple[float, float], p2: tuple[float, float], dist: float = 30.0) -> tuple[float, float]:
        u1 = _unit(p1[0] - v[0], p1[1] - v[1])
        u2 = _unit(p2[0] - v[0], p2[1] - v[1])
        bx, by = _unit(u1[0] + u2[0], u1[1] + u2[1])
        return (v[0] + bx * dist, v[1] + by * dist + 4.0)

    for pos, deg in [
        (_in_corner(pts["D"], pts["A"], pts["B"], 34.0), d1),
        (_in_corner(pts["A"], pts["D"], pts["B"], 28.0), ang_a),
        (_in_corner(pts["D"], pts["B"], pts["C"], 34.0), d2),
        (_in_corner(pts["C"], pts["D"], pts["B"], 28.0), ang_c),
    ]:
        elems.append(_svg_text(pos[0], pos[1], f"{deg}°", 12, "#0369a1", "600"))
    svg = _wrap_svg(W, H, elems)

    true_chain = f"{ordered[0]} > {ordered[1]} > {ordered[2]}"
    all_chains = [
        "DA > DB > DC",
        "DA > DC > DB",
        "DB > DA > DC",
        "DB > DC > DA",
        "DC > DB > DA",
        "DC > DA > DB",
    ]
    wrongs = rng.sample([ch for ch in all_chains if ch != true_chain], 2)
    opt_items = [(true_chain, True)] + [(w, False) for w in wrongs]
    correct_letter, opt_text = _shuffled_text_options(rng, opt_items)

    q = (
        f"如圖，四邊形 ABCD 被對角線 DB 分成 △DAB 與 △DBC。"
        f"已知 ∠ADB = {d1}°、∠DAB = {ang_a}°、∠CDB = {d2}°、∠DCB = {ang_c}°。\n"
        f"下列哪一個選項正確表示 DA、DB、DC 三線段的大小關係？\n"
        f"{opt_text}"
    )
    answer = {"part_1": correct_letter}
    rel1 = ">" if b1 > ang_a else "<"
    rel2 = ">" if b2 > ang_c else "<"
    sol = [
        f"在 △DAB 中，∠DBA = 180° - {d1}° - {ang_a}° = {b1}°，比較 ∠DBA = {b1}° 與 ∠DAB = {ang_a}°，得 DA {rel1} DB。",
        f"在 △DBC 中，∠DBC = 180° - {d2}° - {ang_c}° = {b2}°，比較 ∠DBC = {b2}° 與 ∠DCB = {ang_c}°，得 DC {rel2} DB。",
        f"合併兩式可得 {true_chain}，故選 ({correct_letter})。",
    ]
    return _build_payload(spec, q, answer, ["DA、DB、DC 的正確大小關係選項"], sol, svg=svg)


_PYTHAGOREAN_TRIPLES = [
    (3, 4, 5),
    (5, 12, 13),
    (6, 8, 10),
    (7, 24, 25),
    (8, 15, 17),
    (9, 12, 15),
    (9, 40, 41),
    (10, 24, 26),
    (12, 16, 20),
    (15, 20, 25),
    (20, 21, 29),
]


def _gen_op15(spec: dict[str, Any], seed: int) -> dict[str, Any]:
    rng = _rng_for(15, seed)
    # Triple 1: exact Pythagorean triple
    x, y, z = _PYTHAGOREAN_TRIPLES[(seed * 3 + rng.randint(0, 2)) % len(_PYTHAGOREAN_TRIPLES)]
    # Pick which angle is 90°: A (hyp=BC), B (hyp=CA), C (hyp=AB)
    right_angle_idx = seed % 3
    if right_angle_idx == 0:
        t_right = {"AB": str(x), "BC": str(z), "CA": str(y)}
        right_letter = "A"
        right_name = "∠A = 90°"
        hyp_name, l1_name, l2_name = "BC", "AB", "CA"
    elif right_angle_idx == 1:
        t_right = {"AB": str(x), "BC": str(y), "CA": str(z)}
        right_letter = "B"
        right_name = "∠B = 90°"
        hyp_name, l1_name, l2_name = "CA", "AB", "BC"
    else:
        t_right = {"AB": str(z), "BC": str(x), "CA": str(y)}
        right_letter = "C"
        right_name = "∠C = 90°"
        hyp_name, l1_name, l2_name = "AB", "BC", "CA"

    # Triple 2: non-right triangle with irrational side \sqrt{k}
    u, v, k = 3, 4, 21
    for _ in range(200):
        u_c = rng.randint(2, 8)
        v_c = rng.randint(u_c + 1, 10)
        lo_k = (v_c - u_c) ** 2 + 1
        hi_k = (v_c + u_c) ** 2 - 1
        k_c = rng.randint(lo_k, hi_k)
        if (
            _is_square_free(k_c)
            and k_c != u_c * u_c + v_c * v_c
            and u_c * u_c + k_c != v_c * v_c
            and v_c * v_c + k_c != u_c * u_c
        ):
            u, v, k = u_c, v_c, k_c
            break

    vals_irr = [str(u), str(v), f"$\\sqrt{{{k}}}$"]
    rng.shuffle(vals_irr)
    t_nonright = {"AB": vals_irr[0], "BC": vals_irr[1], "CA": vals_irr[2]}

    cases = [
        (t_right, right_letter, True),
        (t_nonright, "D", False),
    ]
    if seed % 2 == 1:
        cases.reverse()

    q = (
        "請判斷下列兩組 △ABC 的三邊長是否能構成直角三角形，若可以請指出哪一個角為直角：\n"
        "選項：(A) ∠A = 90°、(B) ∠B = 90°、(C) ∠C = 90°、(D) 不是直角三角形\n"
        f"(1) AB = {cases[0][0]['AB']}，BC = {cases[0][0]['BC']}，CA = {cases[0][0]['CA']}\n"
        f"(2) AB = {cases[1][0]['AB']}，BC = {cases[1][0]['BC']}，CA = {cases[1][0]['CA']}"
    )
    answer = {"part_1": cases[0][1], "part_2": cases[1][1]}
    sol = ["根據畢氏定理逆定理，若最長邊的平方等於另兩邊的平方和，則最長邊所對的角為直角："]
    for idx, (tri, ans_let, is_rt) in enumerate(cases, start=1):
        if is_rt:
            sol.append(
                f"({idx}) {l1_name}² + {l2_name}² = {x}² + {y}² = {x*x + y*y} = {z}² = {hyp_name}²，"
                f"所以 {hyp_name} 所對的角為直角，即 {right_name}，故選 ({ans_let})。"
            )
        else:
            sq_vals = sorted([u * u, v * v, k])
            sol.append(
                f"({idx}) 三邊平方分別為 {u*u}、{v*v}、{k}，較小兩平方和為 "
                f"{sq_vals[0]} + {sq_vals[1]} = {sq_vals[0] + sq_vals[1]} ≠ {sq_vals[2]}，"
                f"故不是直角三角形，選 ({ans_let})。"
            )

    return _build_payload(
        spec, q, answer, ["第 (1) 題直角判斷選項", "第 (2) 題直角判斷選項"], sol
    )


def _gen_op16(spec: dict[str, Any], seed: int) -> dict[str, Any]:
    rng = _rng_for(16, seed)
    a = rng.randint(3, 12)
    b = rng.randint(a + 2, a + 14)
    lo = b - a
    hi = b + a
    is_true = (seed % 2 == 0)

    if is_true:
        claim = f"{lo} < x < {hi}"
        ans = "是"
        reason = f"兩邊差為 {b} - {a} = {lo}，兩邊和為 {b} + {a} = {hi}，且須為嚴格不等式，故敘述正確，選「是」。"
    else:
        variant = (seed // 2) % 3
        if variant == 0:
            claim = f"{lo} ≤ x ≤ {hi}"
            reason = f"第三邊必須嚴格大於 {lo} 且嚴格小於 {hi}，不可包含等號，故敘述錯誤，選「否」。"
        elif variant == 1:
            claim = f"0 < x < {hi}"
            reason = f"下界應為兩邊差 {b} - {a} = {lo} 而非 0，故敘述錯誤，選「否」。"
        else:
            claim = f"{lo} < x < {hi + 1}"
            reason = f"上界應為兩邊和 {b} + {a} = {hi} 而非 {hi + 1}，故敘述錯誤，選「否」。"
        ans = "否"

    q = (
        f"概念判斷：若一個三角形的兩邊長分別為 {a} 公分與 {b} 公分，"
        f"則第三邊長 x 公分的範圍為「{claim}」。\n"
        f"請問上述敘述是否正確？（請選「是」或「否」）"
    )
    return _build_payload(
        spec,
        q,
        {"part_1": ans},
        ["敘述是否正確"],
        [f"由三角形三邊長關係，第三邊 x 滿足 {lo} < x < {hi}。", reason],
    )


def _gen_op17(spec: dict[str, Any], seed: int) -> dict[str, Any]:
    rng = _rng_for(17, seed)
    mode = seed % 4  # 0,2 => feasible (True); 1 => equality (False); 3 => strictly invalid (False)
    if mode in (0, 2):
        s = rng.randint(4, 12)
        L = rng.randint(s + 1, 2 * s - 1)
        ans = "是"
        reason = f"取 {s} 時，{s} + {s} = {2*s} > {L} 成立；取 {L} 時，{s} + {L} > {L} 成立，兩者皆可，故選「是」。"
    elif mode == 1:
        s = rng.randint(3, 11)
        L = 2 * s
        ans = "否"
        reason = f"若第三邊為 {s}，則 {s} + {s} = {2*s} = {L}，不滿足兩邊和大於第三邊，無法圍成三角形，故選「否」。"
    else:
        s = rng.randint(3, 10)
        L = rng.randint(2 * s + 1, 2 * s + 6)
        ans = "否"
        reason = f"若第三邊為 {s}，則 {s} + {s} = {2*s} < {L}，無法圍成三角形，故選「否」。"

    q = (
        f"概念判斷：若一個等腰三角形的兩邊長分別為 {s} 公分與 {L} 公分，"
        f"則第三邊長可能是 {s} 公分，也可能是 {L} 公分。\n"
        f"請問上述敘述是否正確？（請選「是」或「否」）"
    )
    return _build_payload(
        spec,
        q,
        {"part_1": ans},
        ["敘述是否正確"],
        ["等腰三角形兩腰相等，需檢驗 (短, 短, 長) 與 (短, 長, 長) 是否都滿足嚴格三角不等式。", reason],
    )


def _gen_op18(spec: dict[str, Any], seed: int) -> dict[str, Any]:
    rng = _rng_for(18, seed)
    deg = rng.choice([38, 42, 46, 50, 54, 65, 70, 74, 78])
    tri_cases = [
        ("∠B", "∠C", "AB = AC", "AB = BC"),
        ("∠A", "∠C", "BC = AB", "BC = AC"),
        ("∠A", "∠B", "BC = AC", "BC = AB"),
    ]
    ang1, ang2, true_eq, false_eq = tri_cases[seed % 3]
    is_true = (seed % 2 == 0)
    claim_eq = true_eq if is_true else false_eq
    ans = "是" if is_true else "否"

    q = (
        f"概念判斷：在 △ABC 中，若 {ang1} = {ang2} = {deg}°，則「{claim_eq}」必定成立。\n"
        f"請問上述敘述是否正確？（請選「是」或「否」）"
    )
    if is_true:
        sol = [
            f"在同一個三角形中，等角對等邊；{ang1} 與 {ang2} 所對的邊分別構成 {true_eq}。",
            "故敘述正確，選「是」。",
        ]
    else:
        third_deg = 180 - 2 * deg
        sol = [
            f"在 △ABC 中，由等角對等邊可得 {true_eq}。",
            f"又第三個內角為 180° - 2 × {deg}° = {third_deg}° ≠ {deg}°，所以 {claim_eq} 不成立，故選「否」。",
        ]
    return _build_payload(spec, q, {"part_1": ans}, ["敘述是否正確"], sol)


def _gen_op19(spec: dict[str, Any], seed: int) -> dict[str, Any]:
    rng = _rng_for(19, seed)
    m = rng.randint(9, 18)
    n = rng.randint(4, m - 2)
    is_same = (seed % 2 == 0)

    if is_same:
        q = (
            f"概念判斷：在同一個 △ABC 中，若 AB = {m} 公分、AC = {n} 公分，"
            f"則 ∠C > ∠B 必定成立。\n"
            f"請問上述敘述是否正確？（請選「是」或「否」）"
        )
        ans = "是"
        sol = [
            f"在同一個 △ABC 中，AB 所對的角為 ∠C，AC 所對的角為 ∠B。",
            f"因為 AB = {m} > {n} = AC，由大邊對大角可知 ∠C > ∠B 必定成立，故選「是」。",
        ]
    else:
        q = (
            f"概念判斷：在兩個不同的三角形 △ABC 與 △DEF 中，若 AB = {m} 公分、DE = {n} 公分（AB > DE），"
            f"則 ∠C > ∠F 必定成立。\n"
            f"請問上述敘述是否正確？（請選「是」或「否」）"
        )
        ans = "否"
        sol = [
            "「大邊對大角」的性質只適用於同一個三角形中，不能直接跨不同的三角形比較。",
            f"例如 △ABC 可取較小的 ∠C 而將邊整體放大，使 AB = {m} > {n} = DE 但 ∠C < ∠F，故選「否」。",
        ]
    return _build_payload(spec, q, {"part_1": ans}, ["敘述是否正確"], sol)


def _gen_op20(spec: dict[str, Any], seed: int) -> dict[str, Any]:
    rng = _rng_for(20, seed)
    is_right = (seed % 2 == 0)
    if is_right:
        a, b, c = _PYTHAGOREAN_TRIPLES[(seed * 2 + rng.randint(0, 3)) % len(_PYTHAGOREAN_TRIPLES)]
        ans = "是"
    else:
        non_rights = [
            (4, 5, 6),
            (5, 6, 8),
            (5, 7, 9),
            (6, 7, 9),
            (6, 8, 11),
            (7, 8, 10),
            (7, 9, 11),
            (8, 10, 13),
            (9, 11, 14),
            (10, 12, 15),
        ]
        a, b, c = non_rights[(seed * 3 + rng.randint(0, 2)) % len(non_rights)]
        ans = "否"

    sides = [a, b, c]
    rng.shuffle(sides)
    q = (
        f"概念判斷：三邊長分別為 {sides[0]} 公分、{sides[1]} 公分、{sides[2]} 公分的三角形是直角三角形。\n"
        f"請問上述敘述是否正確？（請選「是」或「否」）"
    )
    if is_right:
        sol = [
            f"較短兩邊的平方和為 {a}² + {b}² = {a*a + b*b} = {c}²，等於最長邊的平方。",
            "滿足畢氏定理逆定理，故為直角三角形，選「是」。",
        ]
    else:
        sol = [
            f"較短兩邊的平方和為 {a}² + {b}² = {a*a + b*b} ≠ {c*c} = {c}²。",
            "不滿足畢氏定理逆定理，故不是直角三角形，選「否」。",
        ]
    return _build_payload(spec, q, {"part_1": ans}, ["敘述是否正確"], sol)


def _gen_op21(spec: dict[str, Any], seed: int) -> dict[str, Any]:
    rng = _rng_for(21, seed)
    # 1. Generic non-right integer triangle
    non_right_ints = [(4, 6, 7), (5, 7, 9), (6, 8, 11), (7, 9, 12), (5, 8, 10), (6, 9, 11)]
    g1 = list(non_right_ints[(seed + rng.randint(0, 2)) % len(non_right_ints)])
    rng.shuffle(g1)
    item_generic = ("、".join(str(x) for x in g1), "nonright", f"整數組 {sorted(g1)} 滿足三角不等式但非畢氏數")

    # 2. Invalid equality boundary
    eq_a = rng.randint(3, 9)
    eq_b = rng.randint(eq_a + 1, eq_a + 6)
    eq_c = eq_a + eq_b
    g2 = [eq_a, eq_b, eq_c]
    rng.shuffle(g2)
    item_invalid = ("、".join(str(x) for x in g2), "not_tri", f"{eq_a} + {eq_b} = {eq_c}，無法圍成三角形")

    # 3. Fractional non-right triangle
    frac_sets = [
        (Fraction(1, 2), Fraction(2, 3), Fraction(3, 4)),
        (Fraction(2, 3), Fraction(3, 4), Fraction(4, 5)),
        (Fraction(1, 2), Fraction(3, 4), Fraction(5, 6)),
        (Fraction(3, 5), Fraction(4, 5), Fraction(6, 5)),
        (Fraction(2, 5), Fraction(3, 5), Fraction(4, 5)),
    ]
    f_tri = list(frac_sets[(seed + rng.randint(0, 1)) % len(frac_sets)])
    rng.shuffle(f_tri)
    f_disp = "、".join(f"${_fmt_latex_frac(x)}$" for x in f_tri)
    item_frac = (f_disp, "nonright", "分數組滿足嚴格三角不等式，但最長邊平方不等於另兩邊平方和")

    # 4. Right triangle with radical side sqrt(q^2 - p^2)
    rad_pairs = [(2, 3), (3, 4), (4, 5), (2, 5), (3, 5), (5, 6), (4, 7), (5, 7)]
    p, q_val = rad_pairs[(seed * 2 + rng.randint(0, 2)) % len(rad_pairs)]
    k = q_val * q_val - p * p
    # Ensure k is not a perfect square
    while _is_perfect_square(k):
        q_val += 1
        k = q_val * q_val - p * p
    g4 = [str(p), f"$\\sqrt{{{k}}}$", str(q_val)]
    rng.shuffle(g4)
    item_rad = ("、".join(g4), "right", f"{p}² + (√{k})² = {p*p + k} = {q_val}²，構成直角三角形")

    items = [item_generic, item_invalid, item_frac, item_rad]
    rng.shuffle(items)

    # Shuffle option labels A, B, C
    cats = [
        ("not_tri", "無法圍成三角形"),
        ("nonright", "可以圍成非直角三角形"),
        ("right", "可以圍成直角三角形"),
    ]
    rng.shuffle(cats)
    letters = ["A", "B", "C"]
    cat_to_letter = {c_key: let for let, (c_key, _) in zip(letters, cats)}
    legend = "、".join(f"({let}) {c_label}" for let, (_, c_label) in zip(letters, cats))

    lines = [
        "請判斷下列四組線段長度分別屬於哪一種情形：",
        f"選項：{legend}",
    ]
    answer: dict[str, str] = {}
    sol: list[str] = ["依序檢驗嚴格三角不等式與畢氏定理逆定理："]
    for idx, (disp, cat, note) in enumerate(items, start=1):
        lines.append(f"({idx}) {disp}")
        ans_let = cat_to_letter[cat]
        answer[f"part_{idx}"] = ans_let
        sol.append(f"({idx}) {note}，故選 ({ans_let})。")

    return _build_payload(
        spec,
        "\n".join(lines),
        answer,
        [f"第 ({i}) 組分類選項" for i in range(1, 5)],
        sol,
    )


def _gen_op22(spec: dict[str, Any], seed: int) -> dict[str, Any]:
    rng = _rng_for(22, seed)
    s = rng.randint(3, 12)
    L = rng.randint(2 * s, 2 * s + 9)
    pair = [s, L]
    rng.shuffle(pair)

    q = (
        f"已知一個等腰三角形的兩邊長分別為 {pair[0]} 公分與 {pair[1]} 公分，"
        f"求這個等腰三角形第三邊的長度為多少公分？"
    )
    answer = {"part_1": str(L)}
    sol = [
        f"等腰三角形的第三邊可能為 {s} 公分或 {L} 公分。",
        f"若第三邊為 {s} 公分，則 {s} + {s} = {2*s} ≤ {L}，不滿足三角形任意兩邊和大於第三邊，不合。",
        f"若第三邊為 {L} 公分，則 {s} + {L} > {L} 且 {L} + {L} > {s}，符合條件，故第三邊長為 {L} 公分。",
    ]
    return _build_payload(spec, q, answer, ["第三邊長度（公分）"], sol)


def _gen_op23(spec: dict[str, Any], seed: int) -> dict[str, Any]:
    rng = _rng_for(23, seed)
    # 3 distinct sides satisfying strict triangle inequality
    s1 = rng.randint(5, 11)
    s2 = rng.randint(s1 + 2, s1 + 6)
    s3 = rng.randint(s2 + 1, s1 + s2 - 1)
    vals = [s1, s2, s3]
    rng.shuffle(vals)
    ab, bc, ca = vals

    # Opposite angles: BC -> ∠A, CA -> ∠B, AB -> ∠C
    opp = [("A", bc), ("B", ca), ("C", ab)]
    largest = max(opp, key=lambda x: x[1])[0]
    smallest = min(opp, key=lambda x: x[1])[0]

    just_opts = [
        ("在同一個三角形中，大邊對大角，小邊對小角", True),
        ("在同一個三角形中，大邊對小角，小邊對大角", False),
        ("三角形的內角大小與對邊長度沒有關係", False),
    ]
    just_letter, just_text = _shuffled_text_options(rng, just_opts)

    q = (
        f"在 △ABC 中，已知 AB = {ab}、BC = {bc}、CA = {ca}。\n"
        f"前兩小題選項：(A) ∠A、(B) ∠B、(C) ∠C\n"
        f"(1) 哪一個內角最大？\n"
        f"(2) 哪一個內角最小？\n"
        f"(3) 判斷上述大小關係所依據的性質為下列何者？\n"
        f"{just_text}"
    )
    answer = {"part_1": largest, "part_2": smallest, "part_3": just_letter}
    sol = [
        f"在 △ABC 中，BC = {bc} 對 ∠A，CA = {ca} 對 ∠B，AB = {ab} 對 ∠C。",
        f"因為最長邊對應最大角、最短邊對應最小角，所以最大角為 ∠{largest}（選 {largest}），最小角為 ∠{smallest}（選 {smallest}）。",
        f"所依據的性質為「在同一個三角形中，大邊對大角，小邊對小角」，故第 (3) 題選 ({just_letter})。",
    ]
    return _build_payload(
        spec, q, answer, ["(1) 最大角選項", "(2) 最小角選項", "(3) 依據性質選項"], sol
    )


def _gen_op24(spec: dict[str, Any], seed: int) -> dict[str, Any]:
    rng = _rng_for(24, seed)
    # Largest angle C strictly between 60 and 90
    c_deg = 62 + ((seed * 3 + rng.randint(0, 2)) % 27)  # in [62..88]
    # AB > BC > AC => ∠C > ∠A > ∠B
    lo = Fraction(180 - 2 * c_deg)
    hi = Fraction(180 - c_deg, 2)

    q = (
        f"在 △ABC 中，已知 AB > BC > AC，且最大角 ∠C = {c_deg}°。\n"
        f"若最小角 ∠B 的度數範圍可寫成「下界 < ∠B < 上界」（以度為單位，嚴格不等式），"
        f"請分別求出：\n"
        f"(1) ∠B 的下界\n"
        f"(2) ∠B 的上界"
    )
    answer = {"part_1": _fmt_frac(lo), "part_2": _fmt_frac(hi)}
    sol = [
        f"因為 AB > BC > AC，由大邊對大角得 ∠C > ∠A > ∠B。",
        f"又 ∠A + ∠B = 180° - ∠C = 180° - {c_deg}° = {180 - c_deg}°。",
        f"由 ∠B < ∠A 得 2∠B < ∠A + ∠B = {180 - c_deg}°，所以 ∠B < {_fmt_decimal_frac(hi)}°。",
        f"由 ∠A < ∠C = {c_deg}° 得 ∠B = {180 - c_deg}° - ∠A > {180 - c_deg}° - {c_deg}° = {_fmt_frac(lo)}°。",
        f"故 {_fmt_frac(lo)}° < ∠B < {_fmt_decimal_frac(hi)}°，下界為 {_fmt_frac(lo)}，上界為 {_fmt_decimal_frac(hi)}。",
    ]
    return _build_payload(
        spec, q, answer, ["(1) ∠B 的下界（度）", "(2) ∠B 的上界（度）"], sol
    )


def _gen_op25(spec: dict[str, Any], seed: int) -> dict[str, Any]:
    rng = _rng_for(25, seed)
    ang_a, ang_b, ang_c = _sample_distinct_angles(rng)
    angles = {"A": ang_a, "B": ang_b, "C": ang_c}
    given = rng.sample(["A", "B", "C"], 2)
    missing = [k for k in ("A", "B", "C") if k not in given][0]

    # Options: (A) AB (opp C), (B) BC (opp A), (C) CA (opp B)
    sides = [("A", "AB", ang_c), ("B", "BC", ang_a), ("C", "CA", ang_b)]
    longest_item = max(sides, key=lambda x: x[2])
    shortest_item = min(sides, key=lambda x: x[2])

    just_opts = [
        ("在同一個三角形中，大角對大邊，小角對小邊", True),
        ("在同一個三角形中，大角對小邊，小角對大邊", False),
        ("三角形的邊長大小與內角大小無關", False),
    ]
    just_letter, just_text = _shuffled_text_options(rng, just_opts)

    q = (
        f"在 △ABC 中，已知 ∠{given[0]} = {angles[given[0]]}°、∠{given[1]} = {angles[given[1]]}°。\n"
        f"前兩小題選項：(A) AB、(B) BC、(C) CA\n"
        f"(1) 哪一條邊最長？\n"
        f"(2) 哪一條邊最短？\n"
        f"(3) 判斷上述大小關係所依據的性質為下列何者？\n"
        f"{just_text}"
    )
    answer = {
        "part_1": longest_item[0],
        "part_2": shortest_item[0],
        "part_3": just_letter,
    }
    sol = [
        f"由內角和 180° 得 ∠{missing} = 180° - {angles[given[0]]}° - {angles[given[1]]}° = {angles[missing]}°。",
        f"三內角分別為 ∠A = {ang_a}°、∠B = {ang_b}°、∠C = {ang_c}°。",
        f"由大角對大邊可知最長邊為 {longest_item[1]}（選 {longest_item[0]}），最短邊為 {shortest_item[1]}（選 {shortest_item[0]}）。",
        f"依據性質為「在同一個三角形中，大角對大邊，小角對小邊」，故第 (3) 題選 ({just_letter})。",
    ]
    return _build_payload(
        spec, q, answer, ["(1) 最長邊選項", "(2) 最短邊選項", "(3) 依據性質選項"], sol
    )


def _gen_op26(spec: dict[str, Any], seed: int) -> dict[str, Any]:
    rng = _rng_for(26, seed)
    # Choose sides c = AB < b = AC < a = BC < b + c so Q = (a-b, 0) < P = (c, 0) strictly inside BC
    triples = [
        (11, 8, 5),
        (12, 9, 6),
        (13, 10, 6),
        (14, 10, 7),
        (15, 11, 7),
        (14, 11, 6),
        (13, 9, 7),
        (16, 12, 7),
    ]
    a, b, c = triples[(seed + rng.randint(0, 2)) % len(triples)]
    # Exact math coords: B=(0,0), C=(a,0)
    xa = (c * c + a * a - b * b) / (2.0 * a)
    ya = math.sqrt(c * c - xa * xa)
    raw = {
        "A": (xa, ya),
        "B": (0.0, 0.0),
        "C": (float(a), 0.0),
        "P": (float(c), 0.0),
        "Q": (float(a - b), 0.0),
    }
    W, H = 370, 245
    pts = _fit_points(raw, W, H, pad_x=42.0, pad_y=36.0)
    # Compute SVG radii for compass arcs BA=BP and CA=CQ
    r_b = math.hypot(pts["A"][0] - pts["B"][0], pts["A"][1] - pts["B"][1])
    r_c = math.hypot(pts["A"][0] - pts["C"][0], pts["A"][1] - pts["C"][1])

    elems = [
        f'<polygon points="{pts["A"][0]},{pts["A"][1]} {pts["B"][0]},{pts["B"][1]} {pts["C"][0]},{pts["C"][1]}" '
        f'fill="#f8fafc" stroke="#1e293b" stroke-width="2" />',
        # Compass arc from A to P centered at B (clockwise in SVG y-down: sweep=1)
        f'<path d="M {pts["A"][0]:.1f} {pts["A"][1]:.1f} A {r_b:.1f} {r_b:.1f} 0 0 1 {pts["P"][0]:.1f} {pts["P"][1]:.1f}" '
        f'fill="none" stroke="#94a3b8" stroke-width="1.3" stroke-dasharray="4,3" />',
        # Compass arc from A to Q centered at C (counterclockwise in SVG y-down: sweep=0)
        f'<path d="M {pts["A"][0]:.1f} {pts["A"][1]:.1f} A {r_c:.1f} {r_c:.1f} 0 0 0 {pts["Q"][0]:.1f} {pts["Q"][1]:.1f}" '
        f'fill="none" stroke="#94a3b8" stroke-width="1.3" stroke-dasharray="4,3" />',
        f'<line x1="{pts["A"][0]}" y1="{pts["A"][1]}" x2="{pts["P"][0]}" y2="{pts["P"][1]}" '
        f'stroke="#0284c7" stroke-width="1.9" />',
        f'<line x1="{pts["A"][0]}" y1="{pts["A"][1]}" x2="{pts["Q"][0]}" y2="{pts["Q"][1]}" '
        f'stroke="#dc2626" stroke-width="1.9" />',
        _svg_text(pts["A"][0], pts["A"][1] - 13.0, "A", 15, "#0f172a", "700"),
        _svg_text(pts["B"][0] - 14.0, pts["B"][1] + 15.0, "B", 15, "#0f172a", "700"),
        _svg_text(pts["C"][0] + 14.0, pts["C"][1] + 15.0, "C", 15, "#0f172a", "700"),
        _svg_text(pts["Q"][0] - 2.0, pts["Q"][1] + 20.0, "Q", 14, "#b91c1c", "700"),
        _svg_text(pts["P"][0] + 2.0, pts["P"][1] + 20.0, "P", 14, "#0369a1", "700"),
    ]
    svg = _wrap_svg(W, H, elems)

    sym_to_letter, legend = _shuffled_relation_options(rng)
    flip = rng.randint(0, 1) == 1
    if not flip:
        lhs, rhs, rel = "AP", "AQ", ">"
    else:
        lhs, rhs, rel = "AQ", "AP", "<"

    q = (
        f"如圖，在 △ABC 中，已知 ∠B > ∠C，分別以 B 為圓心、BA 長為半徑畫弧交 BC 於 P 點，"
        f"以 C 為圓心、CA 長為半徑畫弧交 BC 於 Q 點（使得 B、Q、P、C 依序在 BC 上），連接 AP、AQ。\n"
        f"請依照選項代碼 {legend}，比較線段 {lhs} 與 {rhs} 的大小關係：\n"
        f"{lhs} □ {rhs}"
    )
    answer = {"part_1": sym_to_letter[rel]}
    sol = [
        "由尺規作圖知 BA = BP，在等腰 △BAP 中，∠APQ = ∠BPA = (180° - ∠B) ÷ 2 = 90° - ∠B / 2。",
        "同理 CA = CQ，在等腰 △CAQ 中，∠AQP = ∠CQA = (180° - ∠C) ÷ 2 = 90° - ∠C / 2。",
        "因為 ∠B > ∠C，所以 90° - ∠B / 2 < 90° - ∠C / 2，即 ∠APQ < ∠AQP。",
        f"在 △APQ 中，由大角對大邊得 AP > AQ，故 {lhs} {rel} {rhs}（選 {answer['part_1']}）。",
    ]
    return _build_payload(
        spec, q, answer, [f"{lhs} 與 {rhs} 的大小關係"], sol, svg=svg
    )


def _gen_op27(spec: dict[str, Any], seed: int) -> dict[str, Any]:
    rng = _rng_for(27, seed)
    # Quadrilateral ABCD with AE ⊥ BC at E (length d1) and CF ⊥ AD at F (length d2), d1 != d2
    d1 = rng.randint(7, 13)
    d2 = rng.randint(4, d1 - 2)
    alpha = math.radians(-rng.randint(12, 19))
    ux, uy = math.cos(alpha), math.sin(alpha)
    nx, ny = math.sin(alpha), -math.cos(alpha)

    # F = (fx, fy) with fy = d2 * cos(alpha) so C = F + d2*n lies on y = 0
    fx = 12.0
    fy = d2 * math.cos(alpha)
    c_pt = (fx + d2 * nx, 0.0)
    t1 = (d1 - fy) / (-uy)
    a_pt = (fx - t1 * ux, d1)
    e_pt = (a_pt[0], 0.0)
    # Choose BE large enough that tan(B) = d1/BE < d2/DF = tan(D) (explicit counterexample!)
    t2 = 0.45 * (fy / (-uy))
    d_pt = (fx + t2 * ux, fy + t2 * uy)
    be = max(d1 * (t2 / d2) * 1.45, 4.5)
    b_pt = (e_pt[0] - be, 0.0)

    W, H = 380, 245
    pts = _fit_points(
        {"A": a_pt, "B": b_pt, "C": c_pt, "D": d_pt, "E": e_pt, "F": (fx, fy)},
        W,
        H,
        pad_x=42.0,
        pad_y=36.0,
    )
    center = (
        (pts["A"][0] + pts["B"][0] + pts["C"][0] + pts["D"][0]) / 4.0,
        (pts["A"][1] + pts["B"][1] + pts["C"][1] + pts["D"][1]) / 4.0,
    )
    poly = " ".join(f"{pts[k][0]},{pts[k][1]}" for k in ("A", "B", "C", "D"))
    elems = [
        f'<polygon points="{poly}" fill="#f8fafc" stroke="#1e293b" stroke-width="2" />',
        f'<line x1="{pts["A"][0]}" y1="{pts["A"][1]}" x2="{pts["E"][0]}" y2="{pts["E"][1]}" '
        f'stroke="#0284c7" stroke-width="1.8" stroke-dasharray="5,4" />',
        f'<line x1="{pts["C"][0]}" y1="{pts["C"][1]}" x2="{pts["F"][0]}" y2="{pts["F"][1]}" '
        f'stroke="#dc2626" stroke-width="1.8" stroke-dasharray="5,4" />',
        _right_angle_mark(pts["E"], pts["A"], pts["C"], 10.0),
        _right_angle_mark(pts["F"], pts["C"], pts["A"], 10.0),
    ]
    for name in ("A", "B", "C", "D"):
        lx, ly = _label_pos(pts[name], center, 17.0)
        elems.append(_svg_text(lx, ly, name, 15, "#0f172a", "700"))
    elems.append(_svg_text(pts["E"][0], pts["E"][1] + 19.0, "E", 14, "#0369a1", "700"))
    elems.append(_svg_text(pts["F"][0] + 6.0, pts["F"][1] - 11.0, "F", 14, "#b91c1c", "700"))
    # Label d1 and d2 along the perpendicular drops
    elems.append(
        _svg_text(
            (pts["A"][0] + pts["E"][0]) / 2.0 + 13.0,
            (pts["A"][1] + pts["E"][1]) / 2.0,
            str(d1),
            13,
            "#0369a1",
            "600",
        )
    )
    elems.append(
        _svg_text(
            (pts["C"][0] + pts["F"][0]) / 2.0 - 14.0,
            (pts["C"][1] + pts["F"][1]) / 2.0,
            str(d2),
            13,
            "#b91c1c",
            "600",
        )
    )
    svg = _wrap_svg(W, H, elems)

    r1_opts = [
        ("「等角對等邊」只適用於同一個三角形內，△ABE 與 △CDF 是不同的三角形，不能推論 AB = CD", True),
        ("因為直角是三角形中最大的角，所以兩個直角所對的邊一定相等", False),
        ("只要兩條垂線都在同一個四邊形內，對應斜邊就必然相等", False),
    ]
    r1_letter, r1_text = _shuffled_text_options(rng, r1_opts)

    r2_opts = [
        ("「大邊對大角」只適用於同一個三角形內，AE 與 CF 在不同三角形中，不能直接推論 ∠B > ∠D", True),
        ("因為 AE 與 CF 都是直角三角形的股，較長的股所對的銳角必然較大", False),
        ("只要 AE > CF 且兩處皆垂直，就一定滿足 ∠B > ∠D", False),
    ]
    r2_letter, r2_text = _shuffled_text_options(rng, r2_opts)

    q = (
        f"如圖，在四邊形 ABCD 中，AE ⊥ BC 於 E，CF ⊥ AD 於 F，已知 AE = {d1}、CF = {d2}。\n"
        f"小華提出以下兩個推論：\n"
        f"推論一：「因為 ∠AEB = ∠CFD = 90°，由等角對等邊可知 AB = CD。」\n"
        f"(1) 請判斷推論一是否正確？（請選「是」或「否」）\n"
        f"(2) 請選出推論一最合理的說明：\n{r1_text}\n\n"
        f"推論二：「因為 AE = {d1} > {d2} = CF，由大邊對大角可知 ∠B > ∠D。」\n"
        f"(3) 請判斷推論二是否正確？（請選「是」或「否」）\n"
        f"(4) 請選出推論二最合理的說明：\n{r2_text}"
    )
    answer = {
        "part_1": "否",
        "part_2": r1_letter,
        "part_3": "否",
        "part_4": r2_letter,
    }
    sol = [
        f"(1)(2) 「等角對等邊」僅適用於同一個三角形內，△ABE 與 △CDF 為兩個獨立的直角三角形，無法由 ∠AEB = ∠CFD = 90° 推得 AB = CD，故選「否」與 ({r1_letter})。",
        f"(3)(4) 「大邊對大角」同樣僅適用於同一個三角形內，AE 與 CF 分別在 △ABE 與 △CDF 中，另兩股 BE、DF 未固定，無法由 AE > CF 推得 ∠B > ∠D，故選「否」與 ({r2_letter})。",
    ]
    return _build_payload(
        spec,
        q,
        answer,
        [
            "(1) 推論一是否正確",
            "(2) 推論一的理由選項",
            "(3) 推論二是否正確",
            "(4) 推論二的理由選項",
        ],
        sol,
        svg=svg,
    )


_GENERATORS = {
    1: _gen_op01,
    2: _gen_op02,
    3: _gen_op03,
    4: _gen_op04,
    5: _gen_op05,
    6: _gen_op06,
    7: _gen_op07,
    8: _gen_op08,
    9: _gen_op09,
    10: _gen_op10,
    11: _gen_op11,
    12: _gen_op12,
    13: _gen_op13,
    14: _gen_op14,
    15: _gen_op15,
    16: _gen_op16,
    17: _gen_op17,
    18: _gen_op18,
    19: _gen_op19,
    20: _gen_op20,
    21: _gen_op21,
    22: _gen_op22,
    23: _gen_op23,
    24: _gen_op24,
    25: _gen_op25,
    26: _gen_op26,
    27: _gen_op27,
}


# ---------------------------------------------------------------------------
# Public Runtime API
# ---------------------------------------------------------------------------

def generate(order: int, seed: int) -> dict[str, Any]:
    """Generate a deterministic Gencode V3 payload for operation `order` (1..27)."""
    if order not in SPEC_BY_ORDER:
        raise ValueError(f"Invalid operation order: {order}. Expected 1..27.")
    spec = SPEC_BY_ORDER[order]
    return _GENERATORS[order](spec, int(seed))


def build(
    *,
    seed: int,
    domain_operation: str,
    constraints: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Build deterministic runtime envelope."""
    if domain_operation not in SPEC_BY_OP:
        raise ValueError(f"Unknown domain_operation: {domain_operation}")
    spec = SPEC_BY_OP[domain_operation]
    payload = generate(spec["order"], int(seed))
    return {
        "domain_operation": domain_operation,
        "answer": dict(payload["answer"]),
        "givens": {
            "seed": int(seed),
            "source_anchor_id": spec["source_anchor_id"],
        },
    }


def validate(envelope: dict[str, Any]) -> bool:
    """Rebuild exact deterministic envelope; fail on operation/anchor/answer tampering."""
    if not isinstance(envelope, dict):
        return False
    op = envelope.get("domain_operation")
    givens = envelope.get("givens")
    if op not in SPEC_BY_OP or not isinstance(givens, dict):
        return False
    if "seed" not in givens or "source_anchor_id" not in givens:
        return False
    try:
        rebuilt = build(seed=int(givens["seed"]), domain_operation=op)
    except Exception:
        return False
    return (
        rebuilt["domain_operation"] == op
        and rebuilt["givens"]["source_anchor_id"] == givens.get("source_anchor_id")
        and rebuilt["answer"] == envelope.get("answer")
    )


def adapt(matrix: dict[str, Any], *, domain_operation: str, **_: Any) -> dict[str, Any]:
    """Adapt validated envelope to exact generate(order, seed) payload."""
    if not validate(matrix):
        raise ValueError("Envelope validation failed.")
    if matrix["domain_operation"] != domain_operation:
        raise ValueError("domain_operation mismatch during adapt.")
    spec = SPEC_BY_OP[domain_operation]
    return generate(spec["order"], int(matrix["givens"]["seed"]))


import json as _host_json
import base64
import random
import re as _host_re
_raw_generate=generate
SCOPE=('junior_high', '數學2下', '3 三角形的基本性質', '3-5 三角形的邊角關係')
DOMAIN_KEY='junior_high.kangxuan_2down_35_triangle_side_angle'
FORMAL={r["operation"]:r for r in ({'order': 1, 'operation': 'junior_kx_2down_35_src01', 'skill_id': 'jh_數學2下_TriangleSideLengthRelationship', 'source_anchor_id': 'junior_high_math_jh_2_down_3-5_example_001_001', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'yes_no', 'yes_no')}, {'order': 2, 'operation': 'junior_kx_2down_35_src02', 'skill_id': 'jh_數學2下_TriangleSideLengthRelationship', 'source_anchor_id': 'junior_high_math_jh_2_down_3-5_in_class_practice_001_002', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'yes_no')}, {'order': 3, 'operation': 'junior_kx_2down_35_src03', 'skill_id': 'jh_數學2下_TriangleSideLengthRelationship', 'source_anchor_id': 'junior_high_math_jh_2_down_3-5_example_002_003', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number')}, {'order': 4, 'operation': 'junior_kx_2down_35_src04', 'skill_id': 'jh_數學2下_TriangleSideLengthRelationship', 'source_anchor_id': 'junior_high_math_jh_2_down_3-5_in_class_practice_002_004', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'number', 'number')}, {'order': 5, 'operation': 'junior_kx_2down_35_src05', 'skill_id': 'jh_數學2下_TriangleSideLengthRelationship', 'source_anchor_id': 'junior_high_math_jh_2_down_3-5_example_003_005', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 6, 'operation': 'junior_kx_2down_35_src06', 'skill_id': 'jh_數學2下_TriangleSideLengthRelationship', 'source_anchor_id': 'junior_high_math_jh_2_down_3-5_in_class_practice_003_006', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 7, 'operation': 'junior_kx_2down_35_src07', 'skill_id': 'jh_數學2下_TriangleSideAngleRelationship', 'source_anchor_id': 'junior_high_math_jh_2_down_3-5_example_004_007', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 8, 'operation': 'junior_kx_2down_35_src08', 'skill_id': 'jh_數學2下_TriangleSideAngleRelationship', 'source_anchor_id': 'junior_high_math_jh_2_down_3-5_in_class_practice_004_008', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 9, 'operation': 'junior_kx_2down_35_src09', 'skill_id': 'jh_數學2下_TriangleSideAngleRelationship', 'source_anchor_id': 'junior_high_math_jh_2_down_3-5_example_005_009', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C',)}, {'order': 10, 'operation': 'junior_kx_2down_35_src10', 'skill_id': 'jh_數學2下_TriangleSideAngleRelationship', 'source_anchor_id': 'junior_high_math_jh_2_down_3-5_in_class_practice_005_010', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C',)}, {'order': 11, 'operation': 'junior_kx_2down_35_src11', 'skill_id': 'jh_數學2下_TriangleSideAngleRelationship', 'source_anchor_id': 'junior_high_math_jh_2_down_3-5_example_006_011', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C',)}, {'order': 12, 'operation': 'junior_kx_2down_35_src12', 'skill_id': 'jh_數學2下_TriangleSideAngleRelationship', 'source_anchor_id': 'junior_high_math_jh_2_down_3-5_in_class_practice_006_012', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C',)}, {'order': 13, 'operation': 'junior_kx_2down_35_src13', 'skill_id': 'jh_數學2下_TriangleSideAngleRelationship', 'source_anchor_id': 'junior_high_math_jh_2_down_3-5_example_007_013', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C',)}, {'order': 14, 'operation': 'junior_kx_2down_35_src14', 'skill_id': 'jh_數學2下_TriangleSideAngleRelationship', 'source_anchor_id': 'junior_high_math_jh_2_down_3-5_in_class_practice_007_014', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C',)}, {'order': 15, 'operation': 'junior_kx_2down_35_src15', 'skill_id': 'jh_數學2下_RightTriangleIdentificationProperty', 'source_anchor_id': 'junior_high_math_jh_2_down_3-5_in_class_practice_008_015', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C_D', 'A_B_C_D')}, {'order': 16, 'operation': 'junior_kx_2down_35_src16', 'skill_id': 'jh_數學2下_TriangleSideLengthRelationship', 'source_anchor_id': 'junior_high_math_jh_2_down_3-5_in_class_practice_009_016', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 17, 'operation': 'junior_kx_2down_35_src17', 'skill_id': 'jh_數學2下_TriangleSideLengthRelationship', 'source_anchor_id': 'junior_high_math_jh_2_down_3-5_in_class_practice_010_017', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 18, 'operation': 'junior_kx_2down_35_src18', 'skill_id': 'jh_數學2下_TriangleSideAngleRelationship', 'source_anchor_id': 'junior_high_math_jh_2_down_3-5_in_class_practice_011_018', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 19, 'operation': 'junior_kx_2down_35_src19', 'skill_id': 'jh_數學2下_TriangleSideAngleRelationship', 'source_anchor_id': 'junior_high_math_jh_2_down_3-5_in_class_practice_012_019', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 20, 'operation': 'junior_kx_2down_35_src20', 'skill_id': 'jh_數學2下_RightTriangleIdentificationProperty', 'source_anchor_id': 'junior_high_math_jh_2_down_3-5_in_class_practice_013_020', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 21, 'operation': 'junior_kx_2down_35_src21', 'skill_id': 'jh_數學2下_TriangleSideLengthRelationship', 'source_anchor_id': 'junior_high_math_jh_2_down_3-5_exercise_001_021', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 1, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C', 'A_B_C', 'A_B_C')}, {'order': 22, 'operation': 'junior_kx_2down_35_src22', 'skill_id': 'jh_數學2下_TriangleSideLengthRelationship', 'source_anchor_id': 'junior_high_math_jh_2_down_3-5_exercise_002_022', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 2, 'grading': 'objective', 'modes': ('number',)}, {'order': 23, 'operation': 'junior_kx_2down_35_src23', 'skill_id': 'jh_數學2下_TriangleSideAngleRelationship', 'source_anchor_id': 'junior_high_math_jh_2_down_3-5_exercise_003_023', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 3, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C', 'A_B_C')}, {'order': 24, 'operation': 'junior_kx_2down_35_src24', 'skill_id': 'jh_數學2下_TriangleSideAngleRelationship', 'source_anchor_id': 'junior_high_math_jh_2_down_3-5_exercise_004_024', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 4, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 25, 'operation': 'junior_kx_2down_35_src25', 'skill_id': 'jh_數學2下_TriangleSideAngleRelationship', 'source_anchor_id': 'junior_high_math_jh_2_down_3-5_exercise_005_025', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 5, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C', 'A_B_C')}, {'order': 26, 'operation': 'junior_kx_2down_35_src26', 'skill_id': 'jh_數學2下_TriangleSideAngleRelationship', 'source_anchor_id': 'junior_high_math_jh_2_down_3-5_exercise_006_026', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 6, 'grading': 'objective', 'modes': ('A_B_C',)}, {'order': 27, 'operation': 'junior_kx_2down_35_src27', 'skill_id': 'jh_數學2下_TriangleSideAngleRelationship', 'source_anchor_id': 'junior_high_math_jh_2_down_3-5_exercise_007_027', 'source_kind': 'challenge', 'stage': 'assessment', 'assessment_position': 7, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'yes_no', 'A_B_C')})}
OPERATIONS={k:v["order"] for k,v in FORMAL.items()}
_HOST_BY_ORDER={v["order"]:v for v in FORMAL.values()}
SKILLS=tuple(dict.fromkeys(v["skill_id"] for v in FORMAL.values()))
def anchor(order):return _HOST_BY_ORDER[order]["source_anchor_id"]
def skill_for(order):return _HOST_BY_ORDER[order]["skill_id"]
def stage(order):return _HOST_BY_ORDER[order]["stage"]
def mastery_for(order):return _HOST_BY_ORDER[order]["operation"]

def _host_tex(s):
    return _host_re.sub(r"\$([^$]+)\$", lambda m:r"\("+m.group(1)+r"\)", s)

def generate(order,seed):
    row=_HOST_BY_ORDER[order]; payload=_raw_generate(order,seed)
    if payload["component_id"]!=anchor(order) or (payload.get("skill_id") and payload["skill_id"]!=skill_for(order)):raise ValueError("source_binding_mismatch")
    parts=payload["answer_contract"]["parts"]
    if len(parts)!=len(row["modes"]):raise ValueError("part_count_mismatch")
    for part,mode in zip(parts,row["modes"]):
        part["mode"]=mode;part["label"]=_host_tex(part["label"])
        if "choices" not in part:part["input_type"]="number" if mode=="number" else "text"
    stem=_host_tex(payload["question_text"]); payload.update(correct_answer=dict(payload["answer"]),skill_id=skill_for(order),question=stem,question_text=stem,domain_key=DOMAIN_KEY,source_kind=row["stage"],stage=row["stage"],assessment_position=row["assessment_position"],source_order=order,grading=row["grading"],reference_visibility="after_grade",input_mapping={p["key"]:p["label"] for p in parts},visual_spec=None)
    payload["reference_solution"]=[_host_tex(t) if isinstance(t,str) else t for t in payload["reference_solution"]]
    payload["answer_contract"].update(grading=row["grading"],presentation_mode="multiple_inputs")
    diagram=payload.pop("diagram_svg",None) or payload.pop("svg",None);visual={"svg":diagram,"alt":"幾何題目附圖"} if diagram else payload.pop("visual",None);payload.pop("image",None);payload.pop("svg",None);payload.pop("givens",None);payload.pop("variant",None);payload.pop("seed",None);payload.pop("order",None);payload.pop("visual",None);payload.pop("geometry_marks",None);payload.pop("marks",None)
    if visual:
        from core.junior_generated_visual import data_url
        svg=visual.get("svg")
        if not svg:
            uri=visual.get("data_url",visual.get("image_url",""))
            if not uri.startswith("data:image/svg+xml;base64,"):raise ValueError("unexpected_generated_visual")
            svg=base64.b64decode(uri.split(",",1)[1],validate=True).decode("utf8")
        if not _host_re.search(r"<svg[^>]*\sxmlns=",svg):svg=svg.replace("<svg ",'<svg xmlns="http://www.w3.org/2000/svg" ',1)
        payload["image_base64"]=data_url([{"svg":svg}]);payload["visual_spec"]={"kind":"image","placement":"stem","handwriting_allowed":True,"alt":visual.get("alt",visual.get("alt_text",""))}
    return payload

def build(*,seed,domain_operation,constraints=None):
    if domain_operation not in OPERATIONS:raise ValueError("unknown operation")
    if seed is None:seed=random.SystemRandom().getrandbits(32)
    payload=generate(OPERATIONS[domain_operation],seed)
    return {"domain_operation":domain_operation,"answer":payload["answer"],"givens":{"seed":seed,"source_anchor_id":payload["component_id"]}}

def validate(envelope):
    try:return build(seed=envelope["givens"]["seed"],domain_operation=envelope["domain_operation"])==envelope
    except (KeyError,TypeError,ValueError,AttributeError):return False

def adapt(matrix,*,domain_operation,**_):
    if not isinstance(matrix,dict) or matrix.get("domain_operation")!=domain_operation or not validate(matrix):raise ValueError("wrong_operation_or_candidate_envelope")
    return generate(OPERATIONS[domain_operation],matrix["givens"]["seed"])

def reviewed_order(row):
    from core.junior_kangxuan_originals import entry_for_junior_reviewed_row
    if (row.source_curriculum,row.source_volume,row.source_chapter,row.source_section)!=SCOPE:return None
    try:
        src=_host_json.loads(row.notes or "{}")["question_anchor"];n=src["source_order"]
        if src["publisher"]=="kangxuan" and src["anchor_id"]==anchor(n) and row.skill_id==skill_for(n) and entry_for_junior_reviewed_row(row):return n
    except (KeyError,ValueError,TypeError):return None
    return None

def resolve_catalog(rows):
    mapped={}
    for row in rows:
        n=reviewed_order(row)
        if n is None or n in mapped:return {}
        mapped[n]=row.id
    if set(mapped)!=set(OPERATIONS.values()):return {}
    return {anchor(n):dict(textbook_example_id=mapped[n],source_anchor_id=anchor(n),skill_id=skill_for(n),operation=mastery_for(n),mastery_type=mastery_for(n),stage=stage(n),worksheet_order=_HOST_BY_ORDER[n]["assessment_position"],graded=True) for n in sorted(mapped)}


from . import workbook_adapter as _workbook_adapter
WORKBOOK_OPERATIONS = dict(_workbook_adapter.BINDINGS)
_legacy_build, _legacy_validate, _legacy_adapt = build, validate, adapt
def build(seed,domain_operation,constraints=None):
    if domain_operation in WORKBOOK_OPERATIONS:return _workbook_adapter.build(seed=seed,domain_operation=domain_operation,constraints=constraints)
    return _legacy_build(seed=seed,domain_operation=domain_operation,constraints=constraints)
def validate(matrix):
    if matrix.get("domain_operation") in WORKBOOK_OPERATIONS:return _workbook_adapter.validate(matrix)
    return _legacy_validate(matrix)
def adapt(matrix,*,domain_operation,**kwargs):
    if domain_operation in WORKBOOK_OPERATIONS:return _workbook_adapter.adapt(matrix,domain_operation=domain_operation,**kwargs)
    return _legacy_adapt(matrix,domain_operation=domain_operation,**kwargs)
