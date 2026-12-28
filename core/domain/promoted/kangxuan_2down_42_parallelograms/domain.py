"""Gencode V3 candidate generator for Junior High Math 2-Down Section 4-2 (Parallelograms).

Self-contained module using Python standard library only.
No I/O, no network, no subprocess, no eval/exec.
Covers all 27 operations from 4-2.contract.json.
"""

from __future__ import annotations

from fractions import Fraction
import math
import random
from typing import Any, Dict, List, Optional, Sequence, Tuple


_RAW_DOMAIN_KEY = "junior_kangxuan_2down_42_parallelograms"

_RAW_OPERATIONS: List[Dict[str, Any]] = [
    {
        "order": 1,
        "operation": "junior_kx_2down_42_src01",
        "skill_id": "jh_數學2下_MeaningAndPropertiesOfParallelogram",
        "source_anchor_id": "junior_high_math_jh_2_down_4-2_example_001_001",
        "stage": "basic",
        "assessment_position": None,
        "fields": [{"key": "part_1", "mode": "number"}],
    },
    {
        "order": 2,
        "operation": "junior_kx_2down_42_src02",
        "skill_id": "jh_數學2下_MeaningAndPropertiesOfParallelogram",
        "source_anchor_id": "junior_high_math_jh_2_down_4-2_in_class_practice_001_002",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [
            {"key": "part_1", "mode": "number"},
            {"key": "part_2", "mode": "number"},
            {"key": "part_3", "mode": "number"},
        ],
    },
    {
        "order": 3,
        "operation": "junior_kx_2down_42_src03",
        "skill_id": "jh_數學2下_MeaningAndPropertiesOfParallelogram",
        "source_anchor_id": "junior_high_math_jh_2_down_4-2_example_002_003",
        "stage": "basic",
        "assessment_position": None,
        "fields": [
            {"key": "part_1", "mode": "number"},
            {"key": "part_2", "mode": "number"},
            {"key": "part_3", "mode": "number"},
            {"key": "part_4", "mode": "number"},
        ],
    },
    {
        "order": 4,
        "operation": "junior_kx_2down_42_src04",
        "skill_id": "jh_數學2下_MeaningAndPropertiesOfParallelogram",
        "source_anchor_id": "junior_high_math_jh_2_down_4-2_in_class_practice_002_004",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [{"key": "part_1", "mode": "number"}],
    },
    {
        "order": 5,
        "operation": "junior_kx_2down_42_src05",
        "skill_id": "jh_數學2下_MeaningAndPropertiesOfParallelogram",
        "source_anchor_id": "junior_high_math_jh_2_down_4-2_example_003_005",
        "stage": "basic",
        "assessment_position": None,
        "fields": [
            {"key": "part_1", "mode": "number"},
            {"key": "part_2", "mode": "number"},
        ],
    },
    {
        "order": 6,
        "operation": "junior_kx_2down_42_src06",
        "skill_id": "jh_數學2下_MeaningAndPropertiesOfParallelogram",
        "source_anchor_id": "junior_high_math_jh_2_down_4-2_in_class_practice_003_006",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [
            {"key": "part_1", "mode": "number"},
            {"key": "part_2", "mode": "number"},
        ],
    },
    {
        "order": 7,
        "operation": "junior_kx_2down_42_src07",
        "skill_id": "jh_數學2下_IdentificationAndConstructionOfParallelogram",
        "source_anchor_id": "junior_high_math_jh_2_down_4-2_example_004_007",
        "stage": "basic",
        "assessment_position": None,
        "fields": [
            {"key": "part_1", "mode": "yes_no"},
            {"key": "part_2", "mode": "A_B_C"},
        ],
    },
    {
        "order": 8,
        "operation": "junior_kx_2down_42_src08",
        "skill_id": "jh_數學2下_IdentificationAndConstructionOfParallelogram",
        "source_anchor_id": "junior_high_math_jh_2_down_4-2_in_class_practice_004_008",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [
            {"key": "part_1", "mode": "yes_no"},
            {"key": "part_2", "mode": "yes_no"},
            {"key": "part_3", "mode": "yes_no"},
            {"key": "part_4", "mode": "yes_no"},
        ],
    },
    {
        "order": 9,
        "operation": "junior_kx_2down_42_src09",
        "skill_id": "jh_數學2下_IdentificationAndConstructionOfParallelogram",
        "source_anchor_id": "junior_high_math_jh_2_down_4-2_example_005_009",
        "stage": "basic",
        "assessment_position": None,
        "fields": [
            {"key": "part_1", "mode": "yes_no"},
            {"key": "part_2", "mode": "A_B_C"},
        ],
    },
    {
        "order": 10,
        "operation": "junior_kx_2down_42_src10",
        "skill_id": "jh_數學2下_IdentificationAndConstructionOfParallelogram",
        "source_anchor_id": "junior_high_math_jh_2_down_4-2_in_class_practice_005_010",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [
            {"key": "part_1", "mode": "yes_no"},
            {"key": "part_2", "mode": "yes_no"},
            {"key": "part_3", "mode": "yes_no"},
            {"key": "part_4", "mode": "yes_no"},
        ],
    },
    {
        "order": 11,
        "operation": "junior_kx_2down_42_src11",
        "skill_id": "jh_數學2下_IdentificationAndConstructionOfParallelogram",
        "source_anchor_id": "junior_high_math_jh_2_down_4-2_example_006_011",
        "stage": "basic",
        "assessment_position": None,
        "fields": [
            {"key": "part_1", "mode": "yes_no"},
            {"key": "part_2", "mode": "A_B_C"},
        ],
    },
    {
        "order": 12,
        "operation": "junior_kx_2down_42_src12",
        "skill_id": "jh_數學2下_IdentificationAndConstructionOfParallelogram",
        "source_anchor_id": "junior_high_math_jh_2_down_4-2_in_class_practice_006_012",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [
            {"key": "part_1", "mode": "number"},
            {"key": "part_2", "mode": "number"},
        ],
    },
    {
        "order": 13,
        "operation": "junior_kx_2down_42_src13",
        "skill_id": "jh_數學2下_IdentificationAndConstructionOfParallelogram",
        "source_anchor_id": "junior_high_math_jh_2_down_4-2_example_007_013",
        "stage": "basic",
        "assessment_position": None,
        "fields": [
            {"key": "part_1", "mode": "yes_no"},
            {"key": "part_2", "mode": "A_B_C"},
        ],
    },
    {
        "order": 14,
        "operation": "junior_kx_2down_42_src14",
        "skill_id": "jh_數學2下_IdentificationAndConstructionOfParallelogram",
        "source_anchor_id": "junior_high_math_jh_2_down_4-2_in_class_practice_007_014",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [
            {"key": "part_1", "mode": "yes_no"},
            {"key": "part_2", "mode": "A_B_C"},
        ],
    },
    {
        "order": 15,
        "operation": "junior_kx_2down_42_src15",
        "skill_id": "jh_數學2下_IdentificationAndConstructionOfParallelogram",
        "source_anchor_id": "junior_high_math_jh_2_down_4-2_example_008_015",
        "stage": "basic",
        "assessment_position": None,
        "fields": [{"key": "part_1", "mode": "A_B_C"}],
    },
    {
        "order": 16,
        "operation": "junior_kx_2down_42_src16",
        "skill_id": "jh_數學2下_IdentificationAndConstructionOfParallelogram",
        "source_anchor_id": "junior_high_math_jh_2_down_4-2_in_class_practice_008_016",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [{"key": "part_1", "mode": "A_B_C"}],
    },
    {
        "order": 17,
        "operation": "junior_kx_2down_42_src17",
        "skill_id": "jh_數學2下_MeaningAndPropertiesOfParallelogram",
        "source_anchor_id": "junior_high_math_jh_2_down_4-2_in_class_practice_009_017",
        "stage": "basic",
        "assessment_position": None,
        "fields": [{"key": "part_1", "mode": "yes_no"}],
    },
    {
        "order": 18,
        "operation": "junior_kx_2down_42_src18",
        "skill_id": "jh_數學2下_MeaningAndPropertiesOfParallelogram",
        "source_anchor_id": "junior_high_math_jh_2_down_4-2_in_class_practice_010_018",
        "stage": "basic",
        "assessment_position": None,
        "fields": [{"key": "part_1", "mode": "yes_no"}],
    },
    {
        "order": 19,
        "operation": "junior_kx_2down_42_src19",
        "skill_id": "jh_數學2下_MeaningAndPropertiesOfParallelogram",
        "source_anchor_id": "junior_high_math_jh_2_down_4-2_in_class_practice_011_019",
        "stage": "basic",
        "assessment_position": None,
        "fields": [{"key": "part_1", "mode": "yes_no"}],
    },
    {
        "order": 20,
        "operation": "junior_kx_2down_42_src20",
        "skill_id": "jh_數學2下_IdentificationAndConstructionOfParallelogram",
        "source_anchor_id": "junior_high_math_jh_2_down_4-2_in_class_practice_012_020",
        "stage": "basic",
        "assessment_position": None,
        "fields": [{"key": "part_1", "mode": "yes_no"}],
    },
    {
        "order": 21,
        "operation": "junior_kx_2down_42_src21",
        "skill_id": "jh_數學2下_MeaningAndPropertiesOfParallelogram",
        "source_anchor_id": "junior_high_math_jh_2_down_4-2_exercise_001_021",
        "stage": "assessment",
        "assessment_position": 1,
        "fields": [{"key": "part_1", "mode": "number"}],
    },
    {
        "order": 22,
        "operation": "junior_kx_2down_42_src22",
        "skill_id": "jh_數學2下_MeaningAndPropertiesOfParallelogram",
        "source_anchor_id": "junior_high_math_jh_2_down_4-2_exercise_002_022",
        "stage": "assessment",
        "assessment_position": 2,
        "fields": [
            {"key": "part_1", "mode": "number"},
            {"key": "part_2", "mode": "number"},
            {"key": "part_3", "mode": "number"},
            {"key": "part_4", "mode": "number"},
        ],
    },
    {
        "order": 23,
        "operation": "junior_kx_2down_42_src23",
        "skill_id": "jh_數學2下_MeaningAndPropertiesOfParallelogram",
        "source_anchor_id": "junior_high_math_jh_2_down_4-2_exercise_003_023",
        "stage": "assessment",
        "assessment_position": 3,
        "fields": [{"key": "part_1", "mode": "number"}],
    },
    {
        "order": 24,
        "operation": "junior_kx_2down_42_src24",
        "skill_id": "jh_數學2下_MeaningAndPropertiesOfParallelogram",
        "source_anchor_id": "junior_high_math_jh_2_down_4-2_exercise_004_024",
        "stage": "assessment",
        "assessment_position": 4,
        "fields": [{"key": "part_1", "mode": "number"}],
    },
    {
        "order": 25,
        "operation": "junior_kx_2down_42_src25",
        "skill_id": "jh_數學2下_IdentificationAndConstructionOfParallelogram",
        "source_anchor_id": "junior_high_math_jh_2_down_4-2_exercise_005_025",
        "stage": "assessment",
        "assessment_position": 5,
        "fields": [
            {"key": "part_1", "mode": "A_B_C"},
            {"key": "part_2", "mode": "number"},
        ],
    },
    {
        "order": 26,
        "operation": "junior_kx_2down_42_src26",
        "skill_id": "jh_數學2下_IdentificationAndConstructionOfParallelogram",
        "source_anchor_id": "junior_high_math_jh_2_down_4-2_exercise_006_026",
        "stage": "assessment",
        "assessment_position": 6,
        "fields": [
            {"key": "part_1", "mode": "yes_no"},
            {"key": "part_2", "mode": "A_B_C"},
        ],
    },
    {
        "order": 27,
        "operation": "junior_kx_2down_42_src27",
        "skill_id": "jh_數學2下_IdentificationAndConstructionOfParallelogram",
        "source_anchor_id": "junior_high_math_jh_2_down_4-2_exercise_007_027",
        "stage": "assessment",
        "assessment_position": 7,
        "fields": [
            {"key": "part_1", "mode": "yes_no"},
            {"key": "part_2", "mode": "A_B_C"},
            {"key": "part_3", "mode": "yes_no"},
            {"key": "part_4", "mode": "A_B_C"},
        ],
    },
]

_OP_BY_ORDER: Dict[int, Dict[str, Any]] = {op["order"]: op for op in _RAW_OPERATIONS}
_OP_BY_NAME: Dict[str, Dict[str, Any]] = {op["operation"]: op for op in _RAW_OPERATIONS}


# ---------------------------------------------------------------------------
# Formatting & Contract Helpers
# ---------------------------------------------------------------------------

def _rng(order: int, seed: int) -> random.Random:
    return random.Random((int(seed) * 1000003) ^ (int(order) * 9176 + 0x5A17))


def _fmt_frac(val: Fraction) -> str:
    fr = Fraction(val)
    if fr.denominator == 1:
        return str(fr.numerator)
    return f"{fr.numerator}/{fr.denominator}"


def _fmt_frac_tex(val: Fraction) -> str:
    fr = Fraction(val)
    if fr.denominator == 1:
        return str(fr.numerator)
    if fr.numerator < 0:
        return f"-\\frac{{{-fr.numerator}}}{{{fr.denominator}}}"
    return f"\\frac{{{fr.numerator}}}{{{fr.denominator}}}"


def _fmt_affine(a: int, b: Fraction, var: str = "x") -> str:
    if a == 1:
        lead = var
    elif a == -1:
        lead = f"-{var}"
    else:
        lead = f"{a}{var}"
    b = Fraction(b)
    if b == 0:
        return lead
    if b > 0:
        return f"{lead} + {_fmt_frac(b)}"
    return f"{lead} - {_fmt_frac(-b)}"


def _fmt_affine_svg(a: int, b: Fraction, var: str = "x") -> str:
    lead = var if a == 1 else f"{a}{var}"
    b = Fraction(b)
    if b == 0:
        return lead
    if b > 0:
        return f"{lead}+{_fmt_frac(b)}"
    return f"{lead}-{_fmt_frac(-b)}"


def _esc_xml(text: str) -> str:
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&#39;")
    )


def _shuffle_abc(
    rng: random.Random,
    correct_text: str,
    distractors: Sequence[str],
    seed_balance: Optional[int] = None,
) -> Tuple[str, List[Tuple[str, str]]]:
    """Deterministically shuffle A/B/C options with balanced answer letter distribution."""
    letters = ["A", "B", "C"]
    if seed_balance is not None:
        correct_idx = seed_balance % 3
    else:
        correct_idx = rng.randrange(3)
    d_list = list(distractors)
    rng.shuffle(d_list)
    items: List[Tuple[str, str]] = []
    d_ptr = 0
    for idx, letter in enumerate(letters):
        if idx == correct_idx:
            items.append((letter, correct_text))
        else:
            items.append((letter, d_list[d_ptr]))
            d_ptr += 1
    return letters[correct_idx], items


def _format_abc_block(options: Sequence[Tuple[str, str]]) -> str:
    return "\n".join(f"({letter}) {text}" for letter, text in options)


def _make_part(key: str, label: str, mode: str) -> Dict[str, Any]:
    if mode == "number":
        return {
            "key": key,
            "label": label,
            "checker": "rational_checker",
            "checker_key": key,
            "equivalence_type": "numeric_equivalence",
        }
    if mode == "expression":
        return {
            "key": key,
            "label": label,
            "checker": "expression_checker",
            "checker_key": key,
            "equivalence_type": "algebraic_equivalence",
        }
    if mode == "yes_no":
        return {
            "key": key,
            "label": label,
            "checker": "text_short_checker",
            "checker_key": key,
            "equivalence_type": "normalized_string",
            "input_type": "select",
            "choices": ["是", "否"],
        }
    if mode == "A_B_C":
        return {
            "key": key,
            "label": label,
            "checker": "text_short_checker",
            "checker_key": key,
            "equivalence_type": "normalized_string",
            "input_type": "select",
            "choices": ["A", "B", "C"],
        }
    if mode == "A_B":
        return {
            "key": key,
            "label": label,
            "checker": "text_short_checker",
            "checker_key": key,
            "equivalence_type": "normalized_string",
            "input_type": "select",
            "choices": ["A", "B"],
        }
    raise ValueError(f"Unsupported field mode: {mode}")


def _assemble_payload(
    meta: Dict[str, Any],
    question_text: str,
    answer: Dict[str, str],
    parts: List[Dict[str, Any]],
    reference_solution: List[str],
    svg: str,
) -> Dict[str, Any]:
    payload: Dict[str, Any] = {
        "question_text": question_text,
        "question": question_text,
        "answer": dict(answer),
        "correct_answer": dict(answer),
        "answer_type": "multi_part",
        "presentation_mode": "multiple_inputs",
        "component_id": meta["source_anchor_id"],
        "problem_type_id": meta["operation"],
        "skill_id": meta["skill_id"],
        "source_kind": meta["stage"],
        "variation_available": True,
        "handwriting_allowed": True,
        "answer_contract": {
            "answer_type": "multi_part",
            "checker": "multi_part_answer_checker",
            "parts": parts,
        },
        "reference_solution": list(reference_solution),
        "svg": svg,
    }
    if meta["assessment_position"] is not None:
        payload["assessment_position"] = meta["assessment_position"]
    return payload


# ---------------------------------------------------------------------------
# Safe Original SVG Primitives
# ---------------------------------------------------------------------------

def _svg_wrap(w: int, h: int, body: List[str]) -> str:
    inner = "".join(body)
    return (
        f'<svg viewBox="0 0 {w} {h}">'
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="#ffffff" rx="8"/>'
        f"{inner}</svg>"
    )


def _svg_line(
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    stroke: str = "#1e293b",
    width: float = 2.0,
    dash: Optional[str] = None,
) -> str:
    d_attr = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{p2[0]:.1f}" y2="{p2[1]:.1f}"'
        f' stroke="{stroke}" stroke-width="{width}" stroke-linecap="round"{d_attr}/>'
    )


def _svg_polygon(
    pts: Sequence[Tuple[float, float]],
    fill: str = "#eff6ff",
    stroke: str = "#1e293b",
    width: float = 2.2,
    opacity: float = 1.0,
) -> str:
    pt_str = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    op = f' fill-opacity="{opacity}"' if opacity < 1.0 else ""
    return (
        f'<polygon points="{pt_str}" fill="{fill}"{op}'
        f' stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round"/>'
    )


def _svg_text(
    x: float,
    y: float,
    txt: str,
    size: int = 14,
    fill: str = "#0f172a",
    anchor: str = "middle",
    weight: str = "600",
) -> str:
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}"'
        f' text-anchor="{anchor}" font-weight="{weight}"'
        f' font-family="sans-serif">{_esc_xml(txt)}</text>'
    )


def _svg_dot(p: Tuple[float, float], r: float = 3.5, fill: str = "#0f172a") -> str:
    return f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r:.1f}" fill="{fill}"/>'


def _svg_tick(
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    count: int = 1,
    stroke: str = "#dc2626",
) -> str:
    mx, my = (p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    length = math.hypot(dx, dy)
    if length < 1e-6:
        return ""
    ux, uy = dx / length, dy / length
    nx, ny = -uy, ux
    out = []
    offsets = [0.0] if count == 1 else [-3.5, 3.5]
    for off in offsets:
        cx, cy = mx + ux * off, my + uy * off
        out.append(
            _svg_line((cx - nx * 5.5, cy - ny * 5.5), (cx + nx * 5.5, cy + ny * 5.5), stroke, 1.8)
        )
    return "".join(out)


def _svg_parallel_arrow(
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    stroke: str = "#2563eb",
    offset_ratio: float = 0.35,
) -> str:
    mx = p1[0] + (p2[0] - p1[0]) * offset_ratio
    my = p1[1] + (p2[1] - p1[1]) * offset_ratio
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    length = math.hypot(dx, dy)
    if length < 1e-6:
        return ""
    ux, uy = dx / length, dy / length
    nx, ny = -uy, ux
    tip = (mx + ux * 5.0, my + uy * 5.0)
    left = (mx - ux * 4.0 + nx * 5.0, my - uy * 4.0 + ny * 5.0)
    right = (mx - ux * 4.0 - nx * 5.0, my - uy * 4.0 - ny * 5.0)
    pts = f"{left[0]:.1f},{left[1]:.1f} {tip[0]:.1f},{tip[1]:.1f} {right[0]:.1f},{right[1]:.1f}"
    return f'<polyline points="{pts}" fill="none" stroke="{stroke}" stroke-width="2" stroke-linecap="round"/>'


def _svg_angle_arc(
    vertex: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    radius: float = 22.0,
    stroke: str = "#2563eb",
    double: bool = False,
) -> str:
    a1 = math.atan2(p1[1] - vertex[1], p1[0] - vertex[0])
    a2 = math.atan2(p2[1] - vertex[1], p2[0] - vertex[0])
    diff = (a2 - a1) % (2.0 * math.pi)
    if diff > math.pi:
        a1, a2 = a2, a1
        diff = (a2 - a1) % (2.0 * math.pi)
    arcs = []
    radii = [radius, radius + 4.5] if double else [radius]
    for r in radii:
        sx = vertex[0] + r * math.cos(a1)
        sy = vertex[1] + r * math.sin(a1)
        ex = vertex[0] + r * math.cos(a2)
        ey = vertex[1] + r * math.sin(a2)
        arcs.append(
            f'<path d="M {sx:.1f} {sy:.1f} A {r:.1f} {r:.1f} 0 0 1 {ex:.1f} {ey:.1f}"'
            f' fill="none" stroke="{stroke}" stroke-width="1.8"/>'
        )
    return "".join(arcs)


def _svg_right_angle(
    vertex: Tuple[float, float],
    p1: Tuple[float, float],
    p2: Tuple[float, float],
    size: float = 11.0,
    stroke: str = "#dc2626",
) -> str:
    d1x, d1y = p1[0] - vertex[0], p1[1] - vertex[1]
    d2x, d2y = p2[0] - vertex[0], p2[1] - vertex[1]
    l1, l2 = math.hypot(d1x, d1y), math.hypot(d2x, d2y)
    if l1 < 1e-6 or l2 < 1e-6:
        return ""
    u1x, u1y = d1x / l1 * size, d1y / l1 * size
    u2x, u2y = d2x / l2 * size, d2y / l2 * size
    c1 = (vertex[0] + u1x, vertex[1] + u1y)
    c2 = (vertex[0] + u1x + u2x, vertex[1] + u1y + u2y)
    c3 = (vertex[0] + u2x, vertex[1] + u2y)
    pts = f"{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {c3[0]:.1f},{c3[1]:.1f}"
    return f'<polyline points="{pts}" fill="none" stroke="{stroke}" stroke-width="1.7"/>'


def _parallelogram_coords(
    angle_b_deg: float = 65.0,
    base_len: float = 175.0,
    side_len: float = 115.0,
    w: int = 360,
    h: int = 230,
) -> Tuple[Tuple[float, float], Tuple[float, float], Tuple[float, float], Tuple[float, float]]:
    """Return screen coordinates (A, B, C, D) in CCW-like visual order:
    A=top-left, B=bottom-left, C=bottom-right, D=top-right.
    Interior angle at B is angle_b_deg.
    """
    rad = math.radians(angle_b_deg)
    dx = side_len * math.cos(rad)
    dy = side_len * math.sin(rad)
    # Unshifted: B=(0,0), C=(base_len,0), A=(dx,-dy), D=(base_len+dx,-dy)
    xs = [0.0, base_len, dx, base_len + dx]
    ys = [0.0, 0.0, -dy, -dy]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)
    ox = (w - (max_x - min_x)) / 2.0 - min_x
    oy = (h - (max_y - min_y)) / 2.0 - min_y
    A = (dx + ox, -dy + oy)
    B = (ox, oy)
    C = (base_len + ox, oy)
    D = (base_len + dx + ox, -dy + oy)
    return A, B, C, D


def _label_vertices(
    pts: Sequence[Tuple[float, float]],
    names: Sequence[str],
    dist: float = 18.0,
) -> List[str]:
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    out = []
    for p, name in zip(pts, names):
        vx, vy = p[0] - cx, p[1] - cy
        ln = math.hypot(vx, vy) or 1.0
        lx = p[0] + vx / ln * dist
        ly = p[1] + vy / ln * dist + 5.0
        out.append(_svg_text(lx, ly, name, size=15, fill="#0f172a", weight="700"))
    return out


# ---------------------------------------------------------------------------
# Individual Operation Generators (1..27)
# ---------------------------------------------------------------------------

def _gen_01(meta: Dict[str, Any], seed: int) -> Dict[str, Any]:
    rng = _rng(1, seed)
    # Parallelogram ABCD: opposite angles B and D are affine expressions in x; find C = 180 - B.
    x_val = rng.randint(8, 22)
    a2 = rng.randint(1, 3)
    diff_a = rng.randint(1, 3)
    a1 = a2 + diff_a
    angle_b = rng.choice([v for v in range(48, 133, 2) if abs(v - 90) >= 10])
    b1 = angle_b - a1 * x_val
    b2 = angle_b - a2 * x_val
    angle_c = 180 - angle_b

    expr_b = _fmt_affine(a1, Fraction(b1))
    expr_d = _fmt_affine(a2, Fraction(b2))

    A, B, C, D = _parallelogram_coords(angle_b_deg=float(angle_b), base_len=170.0, side_len=110.0)
    body = [
        _svg_polygon([A, B, C, D]),
        _svg_angle_arc(B, C, A, 22, "#2563eb"),
        _svg_angle_arc(D, A, C, 22, "#2563eb"),
        _svg_angle_arc(C, D, B, 22, "#dc2626"),
        *_label_vertices([A, B, C, D], ["A", "B", "C", "D"], 18.0),
        _svg_text(B[0] + 38, B[1] - 12, f"({_fmt_affine_svg(a1, Fraction(b1))})°", 12, "#1d4ed8", "start"),
        _svg_text(D[0] - 38, D[1] + 20, f"({_fmt_affine_svg(a2, Fraction(b2))})°", 12, "#1d4ed8", "end"),
        _svg_text(C[0] - 28, C[1] - 12, "?", 14, "#dc2626", "middle"),
    ]
    svg = _svg_wrap(360, 230, body)

    q = (
        f"如圖，平行四邊形 $ABCD$ 中，已知 $\\angle B = ({expr_b})^\\circ$、"
        f"$\\angle D = ({expr_d})^\\circ$，求 $\\angle C$ 的度數。"
    )
    ans = {"part_1": str(angle_c)}
    parts = [_make_part("part_1", "∠C 的度數（度）", "number")]
    sol = [
        f"平行四邊形的對角相等，所以 $\\angle B = \\angle D$。",
        f"列式得 ${expr_b} = {expr_d}$，解得 ${diff_a}x = {b2 - b1}$，故 $x = {x_val}$。",
        f"代回得 $\\angle B = {a1} \\times {x_val} {'+' if b1 >= 0 else '-'} {abs(b1)} = {angle_b}^\\circ$。",
        f"平行四邊形的鄰角互補，所以 $\\angle C = 180^\\circ - {angle_b}^\\circ = {angle_c}^\\circ$。",
    ]
    return _assemble_payload(meta, q, ans, parts, sol, svg)


def _gen_02(meta: Dict[str, Any], seed: int) -> Dict[str, Any]:
    rng = _rng(2, seed)
    contexts = [
        "一個平行四邊形幾何拼貼片 $ABCD$",
        "一個平行四邊形活動展示框 $ABCD$",
        "一塊平行四邊形幾何飾板 $ABCD$",
    ]
    ctx = contexts[seed % len(contexts)]
    # Alternate acute and obtuse across seeds
    if seed % 2 == 0:
        angle_a = rng.randint(42, 82)
    else:
        angle_a = rng.randint(98, 142)
    angle_b = 180 - angle_a
    angle_c = angle_a
    angle_d = 180 - angle_a

    A, B, C, D = _parallelogram_coords(angle_b_deg=float(angle_b), base_len=175.0, side_len=112.0)
    body = [
        _svg_polygon([A, B, C, D], fill="#f0fdf4", stroke="#166534"),
        _svg_angle_arc(A, B, D, 24, "#15803d"),
        *_label_vertices([A, B, C, D], ["A", "B", "C", "D"], 18.0),
        _svg_text(A[0] + 28, A[1] + 24, f"{angle_a}°", 13, "#15803d", "start"),
    ]
    svg = _svg_wrap(360, 230, body)

    q = (
        f"如圖，{ctx} 中，測得 $\\angle A = {angle_a}^\\circ$，"
        f"求其餘三個內角 $\\angle B$、$\\angle C$、$\\angle D$ 的度數。"
    )
    ans = {
        "part_1": str(angle_b),
        "part_2": str(angle_c),
        "part_3": str(angle_d),
    }
    parts = [
        _make_part("part_1", "∠B 的度數（度）", "number"),
        _make_part("part_2", "∠C 的度數（度）", "number"),
        _make_part("part_3", "∠D 的度數（度）", "number"),
    ]
    sol = [
        f"平行四邊形對角相等，故 $\\angle C = \\angle A = {angle_a}^\\circ$。",
        f"平行四邊形鄰角互補，故 $\\angle B = 180^\\circ - \\angle A = 180^\\circ - {angle_a}^\\circ = {angle_b}^\\circ$。",
        f"同理，$\\angle D = \\angle B = {angle_d}^\\circ$。",
    ]
    return _assemble_payload(meta, q, ans, parts, sol, svg)


def _gen_03(meta: Dict[str, Any], seed: int) -> Dict[str, Any]:
    rng = _rng(3, seed)
    ratios = [
        Fraction(2, 1),
        Fraction(3, 1),
        Fraction(4, 1),
        Fraction(3, 2),
        Fraction(5, 2),
        Fraction(4, 3),
    ]
    k = ratios[rng.randrange(len(ratios))]
    base_mult = rng.randint(2, 7)
    short_side = Fraction(base_mult * k.denominator, 1)
    long_side = short_side * k
    bc_longer = (seed % 2 == 1)
    if bc_longer:
        ab, bc = short_side, long_side
        rel_text = f"$\\overline{{BC}}$ 是 $\\overline{{AB}}$ 的 ${_fmt_frac_tex(k)}$ 倍"
    else:
        ab, bc = long_side, short_side
        rel_text = f"$\\overline{{AB}}$ 是 $\\overline{{BC}}$ 的 ${_fmt_frac_tex(k)}$ 倍"
    cd, da = ab, bc
    perimeter = 2 * (ab + bc)

    vis_ratio = max(0.55, min(1.9, float(bc / ab)))
    base_px = 165.0 if vis_ratio >= 1.0 else 165.0 * vis_ratio
    side_px = base_px / vis_ratio
    if side_px > 125.0:
        scale = 125.0 / side_px
        base_px *= scale
        side_px *= scale
    A, B, C, D = _parallelogram_coords(angle_b_deg=66.0, base_len=base_px, side_len=side_px)
    body = [
        _svg_polygon([A, B, C, D]),
        _svg_tick(A, B, 1, "#2563eb"),
        _svg_tick(C, D, 1, "#2563eb"),
        _svg_tick(B, C, 2, "#dc2626"),
        _svg_tick(D, A, 2, "#dc2626"),
        *_label_vertices([A, B, C, D], ["A", "B", "C", "D"], 18.0),
    ]
    svg = _svg_wrap(360, 230, body)

    q = (
        f"平行四邊形 $ABCD$ 的周長為 ${_fmt_frac(perimeter)}$ 公分，且 {rel_text}，"
        f"依序求 $\\overline{{AB}}$、$\\overline{{BC}}$、$\\overline{{CD}}$、$\\overline{{DA}}$ 的長度（公分）。"
    )
    ans = {
        "part_1": _fmt_frac(ab),
        "part_2": _fmt_frac(bc),
        "part_3": _fmt_frac(cd),
        "part_4": _fmt_frac(da),
    }
    parts = [
        _make_part("part_1", "AB 的長度（公分）", "number"),
        _make_part("part_2", "BC 的長度（公分）", "number"),
        _make_part("part_3", "CD 的長度（公分）", "number"),
        _make_part("part_4", "DA 的長度（公分）", "number"),
    ]
    short_name = "\\overline{AB}" if bc_longer else "\\overline{BC}"
    long_name = "\\overline{BC}" if bc_longer else "\\overline{AB}"
    sol = [
        f"平行四邊形兩組對邊分別相等，故 $\\overline{{AB}} + \\overline{{BC}} = {_fmt_frac(perimeter)} \\div 2 = {_fmt_frac(ab + bc)}$。",
        f"設 ${short_name} = x$ 公分，則 ${long_name} = {_fmt_frac_tex(k)}x$ 公分。",
        f"列式 $x + {_fmt_frac_tex(k)}x = {_fmt_frac(ab + bc)}$，解得 $x = {_fmt_frac(short_side)}$。",
        f"因此 $\\overline{{AB}} = \\overline{{CD}} = {_fmt_frac(ab)}$ 公分，$\\overline{{BC}} = \\overline{{DA}} = {_fmt_frac(bc)}$ 公分。",
    ]
    return _assemble_payload(meta, q, ans, parts, sol, svg)


def _gen_04(meta: Dict[str, Any], seed: int) -> Dict[str, Any]:
    rng = _rng(4, seed)
    # Opposite sides AB = a1*x + b1 and CD = a2*x + b2, adjacent BC = a3*x + b3; find perimeter.
    if seed % 4 == 0:
        x_val = Fraction(rng.randint(3, 9) * 2 + 1, 2)  # half-integer
        a2 = rng.choice([2, 4])
        diff_a = 2
        a1 = a2 + diff_a
        a3 = rng.choice([2, 3, 4])
    else:
        x_val = Fraction(rng.randint(4, 14), 1)
        a2 = rng.randint(1, 3)
        diff_a = rng.randint(1, 3)
        a1 = a2 + diff_a
        a3 = rng.randint(1, 4)

    # Choose integer b1 so side1 = a1*x + b1 > 0
    b1_int = rng.randint(-6, 10)
    side_ab = a1 * x_val + b1_int
    while side_ab <= 3:
        b1_int += 4
        side_ab = a1 * x_val + b1_int
    b2 = side_ab - a2 * x_val  # exact integer since (a1-a2)*x_val is integer!
    b3_int = rng.randint(-5, 12)
    side_bc = a3 * x_val + b3_int
    while side_bc <= 3 or side_bc == side_ab:
        b3_int += 3
        side_bc = a3 * x_val + b3_int

    perimeter = 2 * (side_ab + side_bc)
    e_ab = _fmt_affine(a1, Fraction(b1_int))
    e_cd = _fmt_affine(a2, b2)
    e_bc = _fmt_affine(a3, Fraction(b3_int))

    scale=min(230.0/(float(side_bc)+float(side_ab)*math.cos(math.radians(68))), 130.0/(float(side_ab)*math.sin(math.radians(68))))
    A, B, C, D = _parallelogram_coords(angle_b_deg=68.0, base_len=float(side_bc)*scale, side_len=float(side_ab)*scale)
    body = [
        _svg_polygon([A, B, C, D]),
        *_label_vertices([A, B, C, D], ["A", "B", "C", "D"], 18.0),
        _svg_text((A[0] + B[0]) / 2 - 14, (A[1] + B[1]) / 2, _fmt_affine_svg(a1, Fraction(b1_int)), 12, "#1d4ed8", "end"),
        _svg_text((C[0] + D[0]) / 2 + 14, (C[1] + D[1]) / 2, _fmt_affine_svg(a2, b2), 12, "#1d4ed8", "start"),
        _svg_text((B[0] + C[0]) / 2, B[1] + 20, _fmt_affine_svg(a3, Fraction(b3_int)), 12, "#dc2626", "middle"),
    ]
    svg = _svg_wrap(360, 235, body)

    q = (
        f"如圖，平行四邊形 $ABCD$ 中，$\\overline{{AB}} = {e_ab}$、"
        f"$\\overline{{CD}} = {e_cd}$、$\\overline{{BC}} = {e_bc}$，求平行四邊形 $ABCD$ 的周長。"
    )
    ans = {"part_1": _fmt_frac(perimeter)}
    parts = [_make_part("part_1", "平行四邊形 ABCD 的周長", "number")]
    sol = [
        f"平行四邊形對邊相等，故 $\\overline{{AB}} = \\overline{{CD}}$，得 ${e_ab} = {e_cd}$。",
        f"解得 ${diff_a}x = {_fmt_frac(b2 - b1_int)}$，所以 $x = {_fmt_frac(x_val)}$。",
        f"代回得 $\\overline{{AB}} = \\overline{{CD}} = {_fmt_frac(side_ab)}$，$\\overline{{BC}} = \\overline{{DA}} = {_fmt_frac(side_bc)}$。",
        f"周長為 $2 \\times ({_fmt_frac(side_ab)} + {_fmt_frac(side_bc)}) = {_fmt_frac(perimeter)}$。",
    ]
    return _assemble_payload(meta, q, ans, parts, sol, svg)


def _gen_05(meta: Dict[str, Any], seed: int) -> Dict[str, Any]:
    rng = _rng(5, seed)
    p = rng.randint(3, 12)
    q_len = rng.randint(3, 12)
    while q_len == p:
        q_len = rng.randint(3, 12)
    diag_sum = 2 * (p + q_len)
    area = 2 * p * q_len

    # Rhombus centered at (180, 120)
    cx, cy = 180.0, 120.0
    scale=min(118.0/p,84.0/q_len)
    rx,ry=p*scale,q_len*scale
    A = (cx - rx, cy)
    B = (cx, cy + ry)
    C = (cx + rx, cy)
    D = (cx, cy - ry)
    O = (cx, cy)
    body = [
        _svg_polygon([A, B, C, D], fill="#eff6ff"),
        _svg_line(A, C, "#475569", 1.7, "5,3"),
        _svg_line(B, D, "#475569", 1.7, "5,3"),
        _svg_right_angle(O, C, D, 11.0, "#dc2626"),
        _svg_dot(O, 3.0),
        *_label_vertices([A, B, C, D], ["A", "B", "C", "D"], 16.0),
        _svg_text(cx - 12, cy - 8, "O", 13, "#0f172a"),
        _svg_text((A[0] + O[0]) / 2, cy - 9, f'OA={p}', 12, "#1d4ed8"),
        _svg_text(cx + 24, (B[1] + O[1]) / 2 + 4, f'OB={q_len}', 12, "#1d4ed8"),
    ]
    svg = _svg_wrap(360, 240, body)

    q = (
        f"如圖，平行四邊形 $ABCD$ 的兩對角線 $\\overline{{AC}}$ 與 $\\overline{{BD}}$ "
        f"互相垂直並交於 $O$ 點，已知 $\\overline{{OA}} = {p}$ 公分、$\\overline{{OB}} = {q_len}$ 公分，"
        f"求對角線長度和 $\\overline{{AC}} + \\overline{{BD}}$（公分）與平行四邊形 $ABCD$ 的面積（平方公分）。"
    )
    ans = {"part_1": str(diag_sum), "part_2": str(area)}
    parts = [
        _make_part("part_1", "AC + BD 的長度（公分）", "number"),
        _make_part("part_2", "平行四邊形 ABCD 的面積（平方公分）", "number"),
    ]
    sol = [
        f"平行四邊形的對角線互相平分，故 $\\overline{{AC}} = 2\\overline{{OA}} = {2*p}$ 公分，$\\overline{{BD}} = 2\\overline{{OB}} = {2*q_len}$ 公分。",
        f"對角線長度和為 $\\overline{{AC}} + \\overline{{BD}} = {2*p} + {2*q_len} = {diag_sum}$ 公分。",
        f"因兩對角線互相垂直，面積為 $\\frac{{1}}{{2}} \\times \\overline{{AC}} \\times \\overline{{BD}} = \\frac{{1}}{{2}} \\times {2*p} \\times {2*q_len} = {area}$ 平方公分。",
    ]
    return _assemble_payload(meta, q, ans, parts, sol, svg)


def _gen_06(meta: Dict[str, Any], seed: int) -> Dict[str, Any]:
    rng = _rng(6, seed)
    triples = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25)]
    u, v, w = triples[rng.randrange(len(triples))]
    k = rng.choice([1, 2]) if w > 13 else rng.choice([1, 2, 3])
    if seed % 2 == 1:
        u, v = v, u
    half_given = u * k
    half_other = v * k
    side = w * k
    given_diag = 2 * half_given
    other_diag = 2 * half_other
    area = 2 * half_given * half_other

    cx, cy = 180.0, 120.0
    scale = min(115.0 / max(half_given, 1), 82.0 / max(half_other, 1))
    rx = max(48.0, min(120.0, half_given * scale))
    ry = max(42.0, min(84.0, half_other * scale))
    A = (cx - rx, cy)
    B = (cx, cy + ry)
    C = (cx + rx, cy)
    D = (cx, cy - ry)
    O = (cx, cy)
    body = [
        _svg_polygon([A, B, C, D], fill="#fefce8", stroke="#854d0e"),
        _svg_line(A, C, "#475569", 1.7, "5,3"),
        _svg_line(B, D, "#475569", 1.7, "5,3"),
        _svg_right_angle(O, C, D, 11.0, "#dc2626"),
        _svg_dot(O, 3.0),
        *_label_vertices([A, B, C, D], ["A", "B", "C", "D"], 16.0),
        _svg_text(cx - 12, cy - 8, "O", 13, "#0f172a"),
        _svg_text((A[0] + B[0]) / 2 - 14, (A[1] + B[1]) / 2 + 12, str(side), 13, "#9a3412"),
    ]
    svg = _svg_wrap(360, 240, body)

    q = (
        f"如圖，平行四邊形 $ABCD$ 的兩對角線 $\\overline{{AC}}$ 與 $\\overline{{BD}}$ "
        f"互相垂直並交於 $O$ 點，已知邊長 $\\overline{{AB}} = {side}$ 公分、"
        f"對角線 $\\overline{{AC}} = {given_diag}$ 公分，"
        f"求另一條對角線 $\\overline{{BD}}$ 的長度（公分）與平行四邊形 $ABCD$ 的面積（平方公分）。"
    )
    ans = {"part_1": str(other_diag), "part_2": str(area)}
    parts = [
        _make_part("part_1", "BD 的長度（公分）", "number"),
        _make_part("part_2", "平行四邊形 ABCD 的面積（平方公分）", "number"),
    ]
    sol = [
        f"因對角線互相平分，得 $\\overline{{OA}} = \\frac{{1}}{{2}}\\overline{{AC}} = {half_given}$ 公分。",
        f"在直角 $\\triangle AOB$ 中，由畢氏定理得 $\\overline{{OB}} = \\sqrt{{{side}^2 - {half_given}^2}} = {half_other}$ 公分。",
        f"因此 $\\overline{{BD}} = 2\\overline{{OB}} = {other_diag}$ 公分。",
        f"面積為 $\\frac{{1}}{{2}} \\times \\overline{{AC}} \\times \\overline{{BD}} = \\frac{{1}}{{2}} \\times {given_diag} \\times {other_diag} = {area}$ 平方公分。",
    ]
    return _assemble_payload(meta, q, ans, parts, sol, svg)


def _gen_07(meta: Dict[str, Any], seed: int) -> Dict[str, Any]:
    rng = _rng(7, seed)
    alpha = rng.choice([v for v in range(52, 129, 2) if abs(v - 90) >= 8])
    beta = 180 - alpha
    correct_reason = (
        "四邊形內角和為 360°，因兩組對角分別相等，故任意一組鄰角和皆為 180°（同側內角互補），可推得兩組對邊分別平行"
    )
    distractors = [
        "只要四邊形有一組對角相等，就能直接判定兩組對邊分別平行",
        "因為四邊形內角和為 180°，所以只要對角相等就一定是平行四邊形",
    ]
    ans_letter, opts = _shuffle_abc(rng, correct_reason, distractors, seed_balance=seed)

    A, B, C, D = _parallelogram_coords(angle_b_deg=float(beta), base_len=170.0, side_len=110.0)
    body = [
        _svg_polygon([A, B, C, D]),
        _svg_angle_arc(A, B, D, 20, "#2563eb"),
        _svg_angle_arc(C, D, B, 20, "#2563eb"),
        _svg_angle_arc(B, C, A, 20, "#dc2626", double=True),
        _svg_angle_arc(D, A, C, 20, "#dc2626", double=True),
        *_label_vertices([A, B, C, D], ["A", "B", "C", "D"], 18.0),
        _svg_text(A[0] + 26, A[1] + 22, f"{alpha}°", 12, "#1d4ed8", "start"),
        _svg_text(C[0] - 26, C[1] - 12, f"{alpha}°", 12, "#1d4ed8", "end"),
        _svg_text(B[0] + 28, B[1] - 12, f"{beta}°", 12, "#dc2626", "start"),
        _svg_text(D[0] - 28, D[1] + 22, f"{beta}°", 12, "#dc2626", "end"),
    ]
    svg = _svg_wrap(360, 230, body)

    q = (
        f"如圖，四邊形 $ABCD$ 中，已知 $\\angle A = \\angle C = {alpha}^\\circ$、"
        f"$\\angle B = \\angle D = {beta}^\\circ$。\n"
        f"(1) 四邊形 $ABCD$ 是否一定為平行四邊形？\n"
        f"(2) 選出最正確的判別理由：\n{_format_abc_block(opts)}"
    )
    ans = {"part_1": "是", "part_2": ans_letter}
    parts = [
        _make_part("part_1", "(1) 是否為平行四邊形", "yes_no"),
        _make_part("part_2", "(2) 正確的判別理由", "A_B_C"),
    ]
    sol = [
        f"四邊形內角和為 $360^\\circ$，由 $\\angle A = \\angle C$、$\\angle B = \\angle D$ 可得 $2(\\angle A + \\angle B) = 360^\\circ$。",
        f"因此 $\\angle A + \\angle B = 180^\\circ$ 且 $\\angle B + \\angle C = 180^\\circ$。",
        f"由同側內角互補得 $\\overline{{AD}} \\parallel \\overline{{BC}}$ 且 $\\overline{{AB}} \\parallel \\overline{{CD}}$，故為平行四邊形（選 {ans_letter}）。",
    ]
    return _assemble_payload(meta, q, ans, parts, sol, svg)


def _gen_08(meta: Dict[str, Any], seed: int) -> Dict[str, Any]:
    rng = _rng(8, seed)

    def make_true_nonrect() -> Tuple[int, int, int, int]:
        a = rng.choice([v for v in range(45, 136, 5) if v != 90])
        b = 180 - a
        return (a, b, a, b)

    def make_true_rect() -> Tuple[int, int, int, int]:
        return (90, 90, 90, 90)

    def make_false_trap() -> Tuple[int, int, int, int]:
        a = rng.choice([v for v in range(50, 131, 5) if v != 90])
        b = 180 - a
        return (a, a, b, b)

    def make_false_general() -> Tuple[int, int, int, int]:
        a = rng.randint(55, 105)
        b = rng.randint(60, 115)
        c = rng.randint(55, 110)
        d = 360 - a - b - c
        while d < 40 or d > 150 or (a == c and b == d):
            a = rng.randint(55, 105)
            b = rng.randint(60, 115)
            c = rng.randint(55, 110)
            d = 360 - a - b - c
        return (a, b, c, d)

    # Ensure balanced True/False and include rectangle on even seeds
    if seed % 2 == 0:
        quads = [make_true_rect(), make_true_nonrect(), make_false_trap(), make_false_general()]
    else:
        quads = [make_true_nonrect(), make_false_trap(), make_false_general(), make_true_nonrect()]
        if seed % 3 == 0:
            quads[3] = make_false_trap()
    rng.shuffle(quads)

    labels = ["(1)", "(2)", "(3)", "(4)"]
    lines = []
    ans: Dict[str, str] = {}
    parts: List[Dict[str, Any]] = []
    sol: List[str] = ["判別原則：四邊形依序四內角為 $\\angle A, \\angle B, \\angle C, \\angle D$，若滿足兩組對角分別相等（$\\angle A = \\angle C$ 且 $\\angle B = \\angle D$），則為平行四邊形。"]
    for idx, (a, b, c, d) in enumerate(quads, start=1):
        is_para = (a == c and b == d and a + b + c + d == 360)
        verdict = "是" if is_para else "否"
        key = f"part_{idx}"
        ans[key] = verdict
        parts.append(_make_part(key, f"第 {idx} 組是否為平行四邊形", "yes_no"))
        lines.append(f"{labels[idx-1]} ${a}^\\circ, {b}^\\circ, {c}^\\circ, {d}^\\circ$")
        if is_para:
            sol.append(f"{labels[idx-1]} $\\angle A=\\angle C={a}^\\circ$ 且 $\\angle B=\\angle D={b}^\\circ$，兩組對角相等，故為「是」。")
        else:
            sol.append(f"{labels[idx-1]} 對角分別為 $({a}^\\circ, {c}^\\circ)$ 與 $({b}^\\circ, {d}^\\circ)$，不滿足兩組對角分別相等，故為「否」。")

    A, B, C, D = (95.0, 55.0), (65.0, 175.0), (275.0, 175.0), (295.0, 65.0)
    body = [
        _svg_polygon([A, B, C, D], fill="#f8fafc", stroke="#334155"),
        *_label_vertices([A, B, C, D], ["A", "B", "C", "D"], 18.0),
        _svg_text(180, 120, "依序為 ∠A, ∠B, ∠C, ∠D", 13, "#475569"),
    ]
    svg = _svg_wrap(360, 220, body)

    q = (
        "下列各組依序為四邊形 $ABCD$ 的四個內角 $\\angle A, \\angle B, \\angle C, \\angle D$ 的度數，"
        "請判斷各組是否能構成平行四邊形：\n" + "\n".join(lines)
    )
    return _assemble_payload(meta, q, ans, parts, sol, svg)


def _gen_09(meta: Dict[str, Any], seed: int) -> Dict[str, Any]:
    rng = _rng(9, seed)
    a = rng.randint(5, 13)
    b = rng.randint(6, 16)
    while b == a:
        b = rng.randint(6, 16)

    correct_reason = (
        "連接對角線 AC 後，由 SSS 全等性質得 △ABC ≅ △CDA，故內錯角相等，推得兩組對邊分別平行"
    )
    distractors = [
        "連接對角線 AC 後，由 AAA 性質證得 △ABC ≅ △CDA，即可推得對邊平行",
        "只要四邊形有兩組鄰邊分別相等，就能由 SSS 性質證得為平行四邊形",
    ]
    ans_letter, opts = _shuffle_abc(rng, correct_reason, distractors, seed_balance=seed)

    A, B, C, D = _parallelogram_coords(angle_b_deg=65.0, base_len=175.0, side_len=112.0)
    body = [
        _svg_polygon([A, B, C, D]),
        _svg_line(A, C, "#475569", 1.7, "5,4"),
        _svg_tick(A, B, 1, "#2563eb"),
        _svg_tick(C, D, 1, "#2563eb"),
        _svg_tick(B, C, 2, "#dc2626"),
        _svg_tick(D, A, 2, "#dc2626"),
        *_label_vertices([A, B, C, D], ["A", "B", "C", "D"], 18.0),
        _svg_text((A[0] + B[0]) / 2 - 14, (A[1] + B[1]) / 2, str(a), 13, "#1d4ed8", "end"),
        _svg_text((C[0] + D[0]) / 2 + 14, (C[1] + D[1]) / 2, str(a), 13, "#1d4ed8", "start"),
        _svg_text((B[0] + C[0]) / 2, B[1] + 20, str(b), 13, "#dc2626"),
        _svg_text((A[0] + D[0]) / 2, A[1] - 10, str(b), 13, "#dc2626"),
    ]
    svg = _svg_wrap(360, 235, body)

    q = (
        f"如圖，四邊形 $ABCD$ 中，已知 $\\overline{{AB}} = \\overline{{CD}} = {a}$ 公分、"
        f"$\\overline{{BC}} = \\overline{{DA}} = {b}$ 公分。\n"
        f"(1) 四邊形 $ABCD$ 是否一定為平行四邊形？\n"
        f"(2) 選出正確的證明與判別理由：\n{_format_abc_block(opts)}"
    )
    ans = {"part_1": "是", "part_2": ans_letter}
    parts = [
        _make_part("part_1", "(1) 是否為平行四邊形", "yes_no"),
        _make_part("part_2", "(2) 正確的證明理由", "A_B_C"),
    ]
    sol = [
        f"連接對角線 $\\overline{{AC}}$，在 $\\triangle ABC$ 與 $\\triangle CDA$ 中，$\\overline{{AB}}=\\overline{{CD}}$、$\\overline{{BC}}=\\overline{{DA}}$、$\\overline{{AC}}=\\overline{{CA}}$。",
        "由 SSS 全等性質得 $\\triangle ABC \\cong \\triangle CDA$。",
        f"對應角相等得 $\\angle BAC = \\angle DCA$ 且 $\\angle BCA = \\angle DAC$，由內錯角相等推得兩組對邊分別平行，故為平行四邊形（選 {ans_letter}）。",
    ]
    return _assemble_payload(meta, q, ans, parts, sol, svg)


def _gen_10(meta: Dict[str, Any], seed: int) -> Dict[str, Any]:
    rng = _rng(10, seed)

    def make_para() -> Tuple[int, int, int, int]:
        a = rng.randint(4, 12)
        b = rng.randint(4, 14)
        while b == a:
            b = rng.randint(4, 14)
        return (a, b, a, b)

    def make_rhombus() -> Tuple[int, int, int, int]:
        a = rng.randint(5, 13)
        return (a, a, a, a)

    def make_kite() -> Tuple[int, int, int, int]:
        a = rng.randint(4, 11)
        b = rng.randint(5, 13)
        while b == a or b >= 3 * a or a >= 3 * b:
            b = rng.randint(5, 13)
        return (a, a, b, b)

    def make_general() -> Tuple[int, int, int, int]:
        a = rng.randint(5, 10)
        b = rng.randint(6, 11)
        c = rng.randint(5, 12)
        d = rng.randint(6, 12)
        while (a == c and b == d) or max(a, b, c, d) >= (a + b + c + d - max(a, b, c, d)):
            c = rng.randint(5, 12)
            d = rng.randint(6, 12)
        return (a, b, c, d)

    if seed % 2 == 0:
        quads = [make_para(), make_rhombus(), make_kite(), make_general()]
    else:
        quads = [make_para(), make_kite(), make_general(), make_kite() if seed % 3 == 0 else make_para()]
    rng.shuffle(quads)

    labels = ["(1)", "(2)", "(3)", "(4)"]
    lines = []
    ans: Dict[str, str] = {}
    parts: List[Dict[str, Any]] = []
    sol = ["判別原則：依序四邊長為 $\\overline{AB}, \\overline{BC}, \\overline{CD}, \\overline{DA}$，若滿足兩組對邊分別相等（$\\overline{AB}=\\overline{CD}$ 且 $\\overline{BC}=\\overline{DA}$），則為平行四邊形。"]
    for idx, (s1, s2, s3, s4) in enumerate(quads, start=1):
        is_para = (s1 == s3 and s2 == s4)
        verdict = "是" if is_para else "否"
        key = f"part_{idx}"
        ans[key] = verdict
        parts.append(_make_part(key, f"第 {idx} 組是否為平行四邊形", "yes_no"))
        lines.append(f"{labels[idx-1]} ${s1}, {s2}, {s3}, {s4}$ 公分")
        if is_para:
            sol.append(f"{labels[idx-1]} $\\overline{{AB}}=\\overline{{CD}}={s1}$ 且 $\\overline{{BC}}=\\overline{{DA}}={s2}$，兩組對邊相等，故為「是」。")
        else:
            sol.append(f"{labels[idx-1]} 對邊分別為 $({s1}, {s3})$ 與 $({s2}, {s4})$，未滿足兩組對邊分別相等，故為「否」。")

    A, B, C, D = (95.0, 55.0), (65.0, 175.0), (275.0, 175.0), (295.0, 65.0)
    body = [
        _svg_polygon([A, B, C, D], fill="#f8fafc", stroke="#334155"),
        *_label_vertices([A, B, C, D], ["A", "B", "C", "D"], 18.0),
        _svg_text(180, 120, "依序為 AB, BC, CD, DA", 13, "#475569"),
    ]
    svg = _svg_wrap(360, 220, body)

    q = (
        "下列各組依序為四邊形 $ABCD$ 的四個邊長 $\\overline{AB}, \\overline{BC}, \\overline{CD}, \\overline{DA}$，"
        "請判斷各組是否能構成平行四邊形：\n" + "\n".join(lines)
    )
    return _assemble_payload(meta, q, ans, parts, sol, svg)


def _gen_11(meta: Dict[str, Any], seed: int) -> Dict[str, Any]:
    rng = _rng(11, seed)
    side_len = rng.randint(6, 18)
    ang = rng.randint(58, 78)
    correct_reason = (
        "連接對角線 AC，由平行線內錯角相等與共用邊，依 SAS 全等性質得 △ABC ≅ △CDA，再由內錯角相等推得 AB ∥ CD"
    )
    distractors = [
        "只要四邊形有一組對邊平行、另一組對邊等長，就一定能由 SAS 證得為平行四邊形",
        "連接對角線 AC 後，直接由 SSA 全等性質即可證明 △ABC ≅ △CDA",
    ]
    ans_letter, opts = _shuffle_abc(rng, correct_reason, distractors, seed_balance=seed)

    A, B, C, D = _parallelogram_coords(angle_b_deg=float(ang), base_len=180.0, side_len=110.0)
    body = [
        _svg_polygon([A, B, C, D]),
        _svg_line(A, C, "#475569", 1.7, "5,4"),
        _svg_parallel_arrow(A, D, "#2563eb", 0.32),
        _svg_parallel_arrow(B, C, "#2563eb", 0.32),
        _svg_tick(A, D, 1, "#dc2626"),
        _svg_tick(B, C, 1, "#dc2626"),
        *_label_vertices([A, B, C, D], ["A", "B", "C", "D"], 18.0),
        _svg_text((A[0] + D[0]) / 2, A[1] - 12, f"{side_len} cm", 12, "#0f172a"),
        _svg_text((B[0] + C[0]) / 2, B[1] + 20, f"{side_len} cm", 12, "#0f172a"),
    ]
    svg = _svg_wrap(360, 235, body)

    q = (
        f"如圖，四邊形 $ABCD$ 中，已知 $\\overline{{AD}} \\parallel \\overline{{BC}}$ "
        f"且 $\\overline{{AD}} = \\overline{{BC}} = {side_len}$ 公分。\n"
        f"(1) 四邊形 $ABCD$ 是否一定為平行四邊形？\n"
        f"(2) 選出正確的判別與證明理由：\n{_format_abc_block(opts)}"
    )
    ans = {"part_1": "是", "part_2": ans_letter}
    parts = [
        _make_part("part_1", "(1) 是否為平行四邊形", "yes_no"),
        _make_part("part_2", "(2) 正確的證明理由", "A_B_C"),
    ]
    sol = [
        "連接對角線 $\\overline{AC}$，因 $\\overline{AD} \\parallel \\overline{BC}$，故內錯角 $\\angle DAC = \\angle BCA$。",
        "又 $\\overline{AD} = \\overline{BC}$ 且 $\\overline{AC} = \\overline{CA}$，由 SAS 全等性質得 $\\triangle ABC \\cong \\triangle CDA$。",
        f"因此 $\\angle BAC = \\angle DCA$，由內錯角相等得 $\\overline{{AB}} \\parallel \\overline{{CD}}$，故為平行四邊形（選 {ans_letter}）。",
    ]
    return _assemble_payload(meta, q, ans, parts, sol, svg)


def _gen_12(meta: Dict[str, Any], seed: int) -> Dict[str, Any]:
    rng = _rng(12, seed)
    # Two parallel horizontal lines y = y1 and y = y2 on a grid x in [0, 10], y in [0, 6]
    y1 = rng.choice([1, 2])
    y2 = y1 + rng.choice([2, 3])
    dist = rng.choice([2, 3, 4])
    x_a = rng.randint(1, 10 - dist - 1)
    x_b = x_a + dist
    x_c = rng.randint(dist, 10 - dist)
    x_d_left = x_c - dist
    x_d_right = x_c + dist

    # Draw coordinate grid x in [0..10], y in [0..6]
    w, h = 380, 250
    ox, oy = 42.0, 212.0
    step_x, step_y = 30.0, 30.0

    def pt(gx: int, gy: int) -> Tuple[float, float]:
        return (ox + gx * step_x, oy - gy * step_y)

    body: List[str] = []
    for gx in range(0, 11):
        p_bot, p_top = pt(gx, 0), pt(gx, 6)
        body.append(_svg_line(p_bot, p_top, "#e2e8f0", 1.0))
        body.append(_svg_text(p_bot[0], oy + 16, str(gx), 11, "#64748b"))
    for gy in range(0, 7):
        p_l, p_r = pt(0, gy), pt(10, gy)
        body.append(_svg_line(p_l, p_r, "#e2e8f0", 1.0))
        body.append(_svg_text(ox - 14, p_l[1] + 4, str(gy), 11, "#64748b"))

    # Axes
    body.append(_svg_line(pt(0, 0), pt(10, 0), "#334155", 1.6))
    body.append(_svg_line(pt(0, 0), pt(0, 6), "#334155", 1.6))
    # Parallel horizontal lines L1 and L2
    body.append(_svg_line(pt(0, y1), pt(10, y1), "#2563eb", 2.0))
    body.append(_svg_line(pt(0, y2), pt(10, y2), "#2563eb", 2.0))
    body.append(_svg_text(pt(10, y1)[0] + 16, pt(10, y1)[1] + 4, "L1", 12, "#2563eb"))
    body.append(_svg_text(pt(10, y2)[0] + 16, pt(10, y2)[1] + 4, "L2", 12, "#2563eb"))

    # Segment AB and points A, B, C (do NOT plot D!)
    pA, pB, pC = pt(x_a, y1), pt(x_b, y1), pt(x_c, y2)
    body.append(_svg_line(pA, pB, "#dc2626", 3.0))
    body.append(_svg_dot(pA, 4.5, "#dc2626"))
    body.append(_svg_dot(pB, 4.5, "#dc2626"))
    body.append(_svg_dot(pC, 4.5, "#15803d"))
    body.append(_svg_text(pA[0], pA[1] + 18, f"A({x_a},{y1})", 11, "#b91c1c"))
    body.append(_svg_text(pB[0], pB[1] + 18, f"B({x_b},{y1})", 11, "#b91c1c"))
    body.append(_svg_text(pC[0], pC[1] - 10, f"C({x_c},{y2})", 11, "#15803d"))

    svg = _svg_wrap(w, h, body)

    q = (
        f"如圖，坐標平面上兩條平行水平線 $L_1: y = {y1}$ 與 $L_2: y = {y2}$ 上，"
        f"點 $A({x_a}, {y1})$、$B({x_b}, {y1})$ 在 $L_1$ 上，點 $C({x_c}, {y2})$ 在 $L_2$ 上。\n"
        f"若要在 $L_2$ 上找一點 $D(x, {y2})$，使 $\\overline{{CD}} = \\overline{{AB}}$ 並與 $A, B, C$ 圍成平行四邊形，"
        f"共有兩個可能位置，請由左而右依序寫出這兩個 $D$ 點的 $x$ 坐標（較小者填第一格，較大者填第二格）。"
    )
    ans = {"part_1": str(x_d_left), "part_2": str(x_d_right)}
    parts = [
        _make_part("part_1", "左側 D 點的 x 坐標（較小）", "number"),
        _make_part("part_2", "右側 D 點的 x 坐標（較大）", "number"),
    ]
    sol = [
        f"線段 $\\overline{{AB}}$ 在水平線 $L_1$ 上，長度為 $|{x_b} - {x_a}| = {dist}$。",
        f"因 $L_2 \\parallel L_1$，在 $L_2$ 上取點 $D$ 使 $\\overline{{CD}} = {dist}$，即滿足一組對邊平行且等長，可構成平行四邊形。",
        f"從 $C({x_c}, {y2})$ 向左移 {dist} 單位得 $({x_d_left}, {y2})$，向右移 {dist} 單位得 $({x_d_right}, {y2})$。",
        f"由左而右兩個 $x$ 坐標分別為 {x_d_left} 與 {x_d_right}。",
    ]
    return _assemble_payload(meta, q, ans, parts, sol, svg)


def _gen_13(meta: Dict[str, Any], seed: int) -> Dict[str, Any]:
    rng = _rng(13, seed)
    p = rng.randint(3, 11)
    q_len = rng.randint(4, 13)
    while q_len == p:
        q_len = rng.randint(4, 13)

    correct_reason = (
        "兩條對角線互相平分，配合對頂角相等與 SAS 全等性質可得兩組對邊相等且平行，故為平行四邊形"
    )
    distractors = [
        "只要兩條對角線互相垂直，不論是否平分，都一定是平行四邊形",
        "只要兩條對角線長度相等，不論是否互相平分，就一定是平行四邊形",
    ]
    ans_letter, opts = _shuffle_abc(rng, correct_reason, distractors, seed_balance=seed)

    A, B, C, D = _parallelogram_coords(angle_b_deg=64.0, base_len=176.0, side_len=112.0)
    O = ((A[0] + C[0]) / 2.0, (A[1] + C[1]) / 2.0)
    body = [
        _svg_polygon([A, B, C, D]),
        _svg_line(A, C, "#475569", 1.7),
        _svg_line(B, D, "#475569", 1.7),
        _svg_tick(A, O, 1, "#2563eb"),
        _svg_tick(O, C, 1, "#2563eb"),
        _svg_tick(B, O, 2, "#dc2626"),
        _svg_tick(O, D, 2, "#dc2626"),
        _svg_dot(O, 3.2),
        *_label_vertices([A, B, C, D], ["A", "B", "C", "D"], 18.0),
        _svg_text(O[0], O[1] - 12, "O", 13, "#0f172a"),
    ]
    svg = _svg_wrap(360, 230, body)

    q = (
        f"如圖，四邊形 $ABCD$ 的兩條對角線 $\\overline{{AC}}$ 與 $\\overline{{BD}}$ 交於 $O$ 點，"
        f"且 $\\overline{{OA}} = \\overline{{OC}} = {p}$ 公分、$\\overline{{OB}} = \\overline{{OD}} = {q_len}$ 公分。\n"
        f"(1) 四邊形 $ABCD$ 是否一定為平行四邊形？\n"
        f"(2) 選出正確的判別理由：\n{_format_abc_block(opts)}"
    )
    ans = {"part_1": "是", "part_2": ans_letter}
    parts = [
        _make_part("part_1", "(1) 是否為平行四邊形", "yes_no"),
        _make_part("part_2", "(2) 正確的判別理由", "A_B_C"),
    ]
    sol = [
        f"由題意知 $\\overline{{OA}} = \\overline{{OC}} = {p}$ 且 $\\overline{{OB}} = \\overline{{OD}} = {q_len}$，即兩條對角線互相平分。",
        "由對頂角相等與 SAS 全等性質可得 $\\triangle AOB \\cong \\triangle COD$、$\\triangle AOD \\cong \\triangle COB$，進而推得兩組對邊平行且等長。",
        f"因此四邊形 $ABCD$ 必為平行四邊形（選 {ans_letter}）。",
    ]
    return _assemble_payload(meta, q, ans, parts, sol, svg)


def _gen_14(meta: Dict[str, Any], seed: int) -> Dict[str, Any]:
    rng = _rng(14, seed)
    half1 = rng.randint(4, 11)
    half2 = rng.randint(5, 13)
    while half2 == half1:
        half2 = rng.randint(5, 13)
    l1, l2 = 2 * half1, 2 * half2
    phi = rng.choice([45, 50, 55, 60, 65, 70, 75, 110, 120, 125])

    correct_reason = (
        "兩根木條以共同中點相交，使四邊形 ABCD 的兩條對角線互相平分，故端點依序連線必為平行四邊形"
    )
    distractors = [
        "因為兩根木條的長度不相等，所以端點連線無法構成平行四邊形",
        "必須將兩根木條的夾角調整為 90°，端點連線才會是平行四邊形",
    ]
    ans_letter, opts = _shuffle_abc(rng, correct_reason, distractors, seed_balance=seed)

    cx, cy = 180.0, 120.0
    scale=min(106.0/half1,90.0/half2)
    r1,r2=half1*scale,half2*scale
    rad = math.radians(phi)
    A = (cx - r1, cy)
    C = (cx + r1, cy)
    B = (cx - r2 * math.cos(rad), cy + r2 * math.sin(rad))
    D = (cx + r2 * math.cos(rad), cy - r2 * math.sin(rad))
    O = (cx, cy)
    body = [
        _svg_polygon([A, B, C, D], fill="#f0fdf4", stroke="#15803d", width=1.8),
        _svg_line(A, C, "#92400e", 3.5),
        _svg_line(B, D, "#b45309", 3.5),
        _svg_tick(A, O, 1, "#1d4ed8"),
        _svg_tick(O, C, 1, "#1d4ed8"),
        _svg_tick(B, O, 2, "#dc2626"),
        _svg_tick(O, D, 2, "#dc2626"),
        _svg_dot(O, 4.0, "#0f172a"),
        *_label_vertices([A, B, C, D], ["A", "B", "C", "D"], 16.0),
        _svg_text(cx + 10, cy + 18, "O", 13, "#0f172a"),
    ]
    svg = _svg_wrap(360, 240, body)

    q = (
        f"如圖，將長度分別為 {l1} 公分與 {l2} 公分的兩根細木條 $\\overline{{AC}}$ 與 $\\overline{{BD}}$，"
        f"在它們的共同中點 $O$ 處以圖釘固定，且兩木條夾角為 ${phi}^\\circ$，再將四個端點依序連接成四邊形 $ABCD$。\n"
        f"(1) 四邊形 $ABCD$ 是否一定為平行四邊形？\n"
        f"(2) 選出正確的理由：\n{_format_abc_block(opts)}"
    )
    ans = {"part_1": "是", "part_2": ans_letter}
    parts = [
        _make_part("part_1", "(1) 是否為平行四邊形", "yes_no"),
        _make_part("part_2", "(2) 正確的理由", "A_B_C"),
    ]
    sol = [
        f"因圖釘固定在兩根木條的共同中點 $O$，故 $\\overline{{OA}} = \\overline{{OC}} = {half1}$ 公分、$\\overline{{OB}} = \\overline{{OD}} = {half2}$ 公分。",
        f"無論夾角為 ${phi}^\\circ$ 或木條長度是否相同，四邊形 $ABCD$ 的兩條對角線皆互相平分，故必為平行四邊形（選 {ans_letter}）。",
    ]
    return _assemble_payload(meta, q, ans, parts, sol, svg)


def _gen_15(meta: Dict[str, Any], seed: int) -> Dict[str, Any]:
    rng = _rng(15, seed)
    ab = rng.randint(4, 9)
    bc = rng.randint(5, 11)
    while bc == ab:
        bc = rng.randint(5, 11)
    ang = rng.randint(56, 78)

    correct_reason = (
        "兩組對邊分別相等的四邊形是平行四邊形（所作點 D 滿足 AD = BC 且 CD = AB）"
    )
    distractors = [
        "兩條對角線互相平分的四邊形是平行四邊形",
        "一組對邊平行且等長的四邊形是平行四邊形",
    ]
    ans_letter, opts = _shuffle_abc(rng, correct_reason, distractors, seed_balance=seed)

    A, B, C, D = _parallelogram_coords(angle_b_deg=float(ang), base_len=165.0, side_len=105.0)
    r_bc = math.hypot(C[0] - B[0], C[1] - B[1])
    r_ab = math.hypot(A[0] - B[0], A[1] - B[1])
    # Arc centered at A with radius r_bc passing through D
    ang_ad = math.atan2(D[1] - A[1], D[0] - A[0])
    a1s = (A[0] + r_bc * math.cos(ang_ad - 0.28), A[1] + r_bc * math.sin(ang_ad - 0.28))
    a1e = (A[0] + r_bc * math.cos(ang_ad + 0.28), A[1] + r_bc * math.sin(ang_ad + 0.28))
    # Arc centered at C with radius r_ab passing through D
    ang_cd = math.atan2(D[1] - C[1], D[0] - C[0])
    a2s = (C[0] + r_ab * math.cos(ang_cd - 0.34), C[1] + r_ab * math.sin(ang_cd - 0.34))
    a2e = (C[0] + r_ab * math.cos(ang_cd + 0.34), C[1] + r_ab * math.sin(ang_cd + 0.34))

    body = [
        _svg_line(A, B, "#1e293b", 2.4),
        _svg_line(B, C, "#1e293b", 2.4),
        _svg_line(A, D, "#2563eb", 1.8, "5,4"),
        _svg_line(C, D, "#2563eb", 1.8, "5,4"),
        f'<path d="M {a1s[0]:.1f} {a1s[1]:.1f} A {r_bc:.1f} {r_bc:.1f} 0 0 1 {a1e[0]:.1f} {a1e[1]:.1f}" fill="none" stroke="#dc2626" stroke-width="1.6" stroke-dasharray="4,3"/>',
        f'<path d="M {a2s[0]:.1f} {a2s[1]:.1f} A {r_ab:.1f} {r_ab:.1f} 0 0 1 {a2e[0]:.1f} {a2e[1]:.1f}" fill="none" stroke="#16a34a" stroke-width="1.6" stroke-dasharray="4,3"/>',
        _svg_dot(A, 3.8),
        _svg_dot(B, 3.8),
        _svg_dot(C, 3.8),
        _svg_dot(D, 4.0, "#dc2626"),
        *_label_vertices([A, B, C, D], ["A", "B", "C", "D"], 18.0),
    ]
    svg = _svg_wrap(360, 235, body)

    q = (
        f"如圖，平面上有不共線的三點 $A, B, C$，其中 $\\overline{{AB}} = {ab}$ 公分、$\\overline{{BC}} = {bc}$ 公分。\n"
        f"小軒利用尺規作圖：以 $A$ 為圓心、$\\overline{{BC}}$ 長為半徑畫弧，再以 $C$ 為圓心、$\\overline{{AB}}$ 長為半徑畫弧，"
        f"兩弧交於點 $D$（與 $B$ 在直線 $AC$ 的異側），並連接 $\\overline{{AD}}$ 與 $\\overline{{CD}}$。\n"
        f"請問此作圖是依據哪一項平行四邊形判別性質來保證 $ABCD$ 為平行四邊形？\n{_format_abc_block(opts)}"
    )
    ans = {"part_1": ans_letter}
    parts = [_make_part("part_1", "依據的平行四邊形判別性質", "A_B_C")]
    sol = [
        f"以 $A$ 為圓心、$\\overline{{BC}}$ 長為半徑畫弧，保證 $\\overline{{AD}} = \\overline{{BC}} = {bc}$ 公分。",
        f"以 $C$ 為圓心、$\\overline{{AB}}$ 長為半徑畫弧，保證 $\\overline{{CD}} = \\overline{{AB}} = {ab}$ 公分。",
        f"因此四邊形 $ABCD$ 滿足「兩組對邊分別相等」，必為平行四邊形（選 {ans_letter}）。",
    ]
    return _assemble_payload(meta, q, ans, parts, sol, svg)


def _gen_16(meta: Dict[str, Any], seed: int) -> Dict[str, Any]:
    rng = _rng(16, seed)
    ab = rng.randint(5, 10)
    bc = rng.randint(6, 12)
    ang = rng.randint(55, 76)

    correct_reason = (
        "一組對邊平行且等長的四邊形是平行四邊形（由同位角相等得 CD ∥ BA，且截取 CD = AB）"
    )
    distractors = [
        "兩組對角分別相等的四邊形是平行四邊形",
        "兩條對角線互相平分的四邊形是平行四邊形",
    ]
    ans_letter, opts = _shuffle_abc(rng, correct_reason, distractors, seed_balance=seed)

    A, B, C, D = _parallelogram_coords(angle_b_deg=float(ang), base_len=150.0, side_len=105.0)
    E = (C[0] + 55.0, C[1])
    D_ext = (C[0] + (D[0] - C[0]) * 1.2, C[1] + (D[1] - C[1]) * 1.2)
    body = [
        _svg_line(A, B, "#1e293b", 2.4),
        _svg_line(B, E, "#1e293b", 2.0),
        _svg_line(C, D_ext, "#2563eb", 2.0),
        _svg_line(A, D, "#2563eb", 1.8, "5,4"),
        _svg_angle_arc(B, C, A, 22, "#dc2626"),
        _svg_angle_arc(C, E, D, 22, "#dc2626"),
        _svg_tick(A, B, 1, "#16a34a"),
        _svg_tick(C, D, 1, "#16a34a"),
        _svg_dot(A, 3.5),
        _svg_dot(B, 3.5),
        _svg_dot(C, 3.5),
        _svg_dot(D, 4.0, "#2563eb"),
        *_label_vertices([A, B, C, D], ["A", "B", "C", "D"], 18.0),
        _svg_text(E[0] + 10, E[1] + 5, "E", 14, "#0f172a"),
    ]
    svg = _svg_wrap(380, 235, body)

    q = (
        f"如圖，已知不共線的三點 $A, B, C$，其中 $\\overline{{AB}} = {ab}$ 公分、$\\overline{{BC}} = {bc}$ 公分。\n"
        f"小妍延長 $\\overline{{BC}}$ 至 $E$，以尺規作圖作同位角 $\\angle DCE = \\angle ABC$ 得到射線 $\\overrightarrow{{CD}}$，"
        f"再以 $C$ 為圓心、$\\overline{{AB}}$ 長為半徑在射線 $\\overrightarrow{{CD}}$ 上截取點 $D$，並連接 $\\overline{{AD}}$。\n"
        f"請問此作圖是依據哪一項平行四邊形判別性質來保證 $ABCD$ 為平行四邊形？\n{_format_abc_block(opts)}"
    )
    ans = {"part_1": ans_letter}
    parts = [_make_part("part_1", "依據的平行四邊形判別性質", "A_B_C")]
    sol = [
        "作同位角 $\\angle DCE = \\angle ABC$，由同位角相等可得 $\\overline{CD} \\parallel \\overline{BA}$。",
        f"再截取 $\\overline{{CD}} = \\overline{{AB}} = {ab}$ 公分，使四邊形 $ABCD$ 有一組對邊平行且等長。",
        f"因此依據「一組對邊平行且等長」判定 $ABCD$ 為平行四邊形（選 {ans_letter}）。",
    ]
    return _assemble_payload(meta, q, ans, parts, sol, svg)


def _gen_17(meta: Dict[str, Any], seed: int) -> Dict[str, Any]:
    rng = _rng(17, seed)
    true_claims = [
        (
            "平行四邊形 $ABCD$ 中，兩組對邊必定分別平行，即 $\\overline{AB} \\parallel \\overline{CD}$ 且 $\\overline{AD} \\parallel \\overline{BC}$。",
            "依平行四邊形的定義，兩組對邊分別平行的四邊形即為平行四邊形，故敘述正確。",
        ),
        (
            "根據平行四邊形的定義，只要一個四邊形的兩組對邊分別平行，它就是平行四邊形。",
            "這正是平行四邊形的定義，故敘述正確。",
        ),
        (
            "在平行四邊形 $ABCD$ 中，因為兩組對邊分別平行，所以任意一組鄰角的度數和必為 $180^\\circ$。",
            "兩組對邊平行使鄰角互為同側內角，故鄰角和必為 $180^\\circ$，敘述正確。",
        ),
    ]
    false_claims = [
        (
            "只要四邊形有一組對邊平行，就一定是平行四邊形。",
            "反例：梯形只有一組對邊平行，另一組對邊不平行，不是平行四邊形，故敘述錯誤。",
        ),
        (
            "平行四邊形只需要一組對邊平行，另一組對邊可以不平行。",
            "平行四邊形定義要求「兩組」對邊都分別平行，僅一組平行可能是梯形，故敘述錯誤。",
        ),
        (
            "因為梯形具有一組平行對邊，所以所有梯形都屬於平行四邊形。",
            "梯形只有一組對邊平行，不符合平行四邊形「兩組對邊分別平行」的定義，故敘述錯誤。",
        ),
    ]
    is_true = (seed % 2 == 1)
    claim_text, reason_text = (true_claims if is_true else false_claims)[rng.randrange(3)]
    verdict = "是" if is_true else "否"

    ang = rng.randint(58, 76)
    A, B, C, D = _parallelogram_coords(angle_b_deg=float(ang), base_len=165.0, side_len=105.0)
    body = [
        _svg_polygon([A, B, C, D], fill="#f8fafc", stroke="#334155"),
        *_label_vertices([A, B, C, D], ["A", "B", "C", "D"], 18.0),
    ]
    svg = _svg_wrap(360, 215, body)

    q = f"觀念是非題：請判斷下列敘述是否正確。\n「{claim_text}」"
    ans = {"part_1": verdict}
    parts = [_make_part("part_1", "敘述是否正確", "yes_no")]
    sol = [reason_text, f"因此答案為「{verdict}」。"]
    return _assemble_payload(meta, q, ans, parts, sol, svg)


def _gen_18(meta: Dict[str, Any], seed: int) -> Dict[str, Any]:
    rng = _rng(18, seed)
    true_claims = [
        (
            "一般平行四邊形的兩條對角線必定互相平分，但兩條對角線的長度不一定相等。",
            "平行四邊形對角線必互相平分，但只有當它同時為長方形（含正方形）時才一定等長，故敘述正確。",
        ),
        (
            "長方形是特殊的平行四邊形，其兩條對角線不僅互相平分，而且長度相等。",
            "長方形的四個角都是 $90^\\circ$，兩條對角線等長且互相平分，故敘述正確。",
        ),
        (
            "若平行四邊形 $ABCD$ 的內角不是 $90^\\circ$，則它的兩條對角線 $\\overline{AC}$ 與 $\\overline{BD}$ 長度不相等。",
            "非長方形的平行四邊形有銳角與鈍角，對著鈍角的對角線較長、對著銳角的對角線較短，故敘述正確。",
        ),
    ]
    false_claims = [
        (
            "任意一個平行四邊形的兩條對角線長度必定相等。",
            "反例：內角為 $60^\\circ$ 與 $120^\\circ$ 的平行四邊形，兩條對角線一長一短並不相等；長方形才一定等長，故敘述錯誤。",
        ),
        (
            "所有平行四邊形的兩條對角線都一定互相平分且等長。",
            "平行四邊形的對角線一定互相平分，但不一定等長（長方形才等長），故敘述錯誤。",
        ),
        (
            "平行四邊形 $ABCD$ 中，只要對角線互相平分，就能推得 $\\overline{AC} = \\overline{BD}$。",
            "對角線互相平分是一般平行四邊形的性質，並不能推得兩條對角線等長，故敘述錯誤。",
        ),
    ]
    is_true = (seed % 2 == 0)
    claim_text, reason_text = (true_claims if is_true else false_claims)[rng.randrange(3)]
    verdict = "是" if is_true else "否"

    ang = rng.randint(52, 68)
    A, B, C, D = _parallelogram_coords(angle_b_deg=float(ang), base_len=175.0, side_len=105.0)
    body = [
        _svg_polygon([A, B, C, D], fill="#eff6ff", stroke="#1e293b"),
        _svg_line(A, C, "#2563eb", 1.7, "5,3"),
        _svg_line(B, D, "#dc2626", 1.7, "5,3"),
        *_label_vertices([A, B, C, D], ["A", "B", "C", "D"], 18.0),
    ]
    svg = _svg_wrap(360, 215, body)

    q = f"觀念是非題：請判斷下列關於平行四邊形對角線的敘述是否正確。\n「{claim_text}」"
    ans = {"part_1": verdict}
    parts = [_make_part("part_1", "敘述是否正確", "yes_no")]
    sol = [reason_text, f"因此答案為「{verdict}」。"]
    return _assemble_payload(meta, q, ans, parts, sol, None)


def _gen_19(meta: Dict[str, Any], seed: int) -> Dict[str, Any]:
    rng = _rng(19, seed)
    if seed % 4 == 0:
        # Exact half-integer quarter area
        total_area = Fraction(rng.randint(5, 21) * 2, 1)
        if total_area % 4 == 0:
            total_area += 2
    else:
        total_area = Fraction(rng.randint(4, 24) * 4, 1)

    true_quarter = total_area / 4
    is_true = (seed % 2 == 1)
    if is_true:
        claimed = true_quarter
    else:
        false_candidates = [total_area / 2, true_quarter + 2, true_quarter + 4]
        if true_quarter > 2:
            false_candidates.append(true_quarter - 2)
        claimed = false_candidates[rng.randrange(len(false_candidates))]

    tri_choices = [
        ("AOB", [0, 1]),
        ("BOC", [1, 2]),
        ("COD", [2, 3]),
        ("DOA", [3, 0]),
    ]
    tri_name, idxs = tri_choices[rng.randrange(4)]
    verdict = "是" if is_true else "否"

    A, B, C, D = _parallelogram_coords(angle_b_deg=65.0, base_len=175.0, side_len=110.0)
    O = ((A[0] + C[0]) / 2.0, (A[1] + C[1]) / 2.0)
    verts = [A, B, C, D]
    tri_pts = [verts[idxs[0]], O, verts[idxs[1]]]
    body = [
        _svg_polygon([A, B, C, D], fill="#f8fafc"),
        _svg_polygon(tri_pts, fill="#bfdbfe", stroke="#2563eb", width=1.6, opacity=0.8),
        _svg_line(A, C, "#475569", 1.7),
        _svg_line(B, D, "#475569", 1.7),
        _svg_dot(O, 3.0),
        *_label_vertices([A, B, C, D], ["A", "B", "C", "D"], 18.0),
        _svg_text(O[0], O[1] - 10, "O", 13, "#0f172a"),
    ]
    svg = _svg_wrap(360, 225, body)

    q = (
        f"如圖，平行四邊形 $ABCD$ 的兩條對角線交於 $O$ 點，已知平行四邊形 $ABCD$ 的面積為 "
        f"${_fmt_frac(total_area)}$ 平方公分。\n"
        f"有人說「$\\triangle {tri_name}$ 的面積為 ${_fmt_frac(claimed)}$ 平方公分」，請問這個說法是否正確？"
    )
    ans = {"part_1": verdict}
    parts = [_make_part("part_1", "說法是否正確", "yes_no")]
    sol = [
        "平行四邊形的兩條對角線將平行四邊形分割成四個面積相等的小三角形。",
        f"因此 $\\triangle {tri_name}$ 的面積為 ${_fmt_frac(total_area)} \\div 4 = {_fmt_frac(true_quarter)}$ 平方公分。",
        f"題目宣稱面積為 ${_fmt_frac(claimed)}$ 平方公分，與 ${_fmt_frac(true_quarter)}$ {'相符' if is_true else '不符'}，故答案為「{verdict}」。",
    ]
    return _assemble_payload(meta, q, ans, parts, sol, svg)


def _gen_20(meta: Dict[str, Any], seed: int) -> Dict[str, Any]:
    rng = _rng(20, seed)
    # Distinguish arrangement (can rearrange) vs fixed sequential order.
    mode = seed % 4
    a = rng.randint(4, 10)
    b = rng.randint(5, 13)
    while b == a:
        b = rng.randint(5, 13)
    c = rng.randint(4, 13)
    while c in (a, b):
        c = rng.randint(4, 13)

    if mode == 0:
        # Arrangement mode, True: two pairs given in non-alternating order [a, a, b, b]
        sticks = [a, a, b, b]
        rng.shuffle(sticks)
        is_fixed = False
        is_true = True
        reason = f"四根木棒可重新排列為 ${a}, {b}, {a}, {b}$，使兩組對邊分別相等，因此可以圍成平行四邊形。"
    elif mode == 1:
        # Arrangement mode, False: cannot form two equal pairs
        sticks = [a, a, b, c]
        rng.shuffle(sticks)
        is_fixed = False
        is_true = False
        reason = f"四根木棒長度無法配成兩組相等的對邊（缺少與 ${b}$ 或 ${c}$ 配對的長度），即使重新排列也無法圍成平行四邊形。"
    elif mode == 2:
        # Fixed order mode, True: [a, b, a, b]
        sticks = [a, b, a, b]
        is_fixed = True
        is_true = True
        reason = f"依序為 $\\overline{{AB}}={a}, \\overline{{BC}}={b}, \\overline{{CD}}={a}, \\overline{{DA}}={b}$，滿足兩組對邊分別相等，可以圍成平行四邊形。"
    else:
        # Fixed order mode, False: [a, a, b, b] in fixed order
        sticks = [a, a, b, b]
        is_fixed = True
        is_true = False
        reason = f"依固定順序 $\\overline{{AB}}={a} \\ne \\overline{{CD}}={b}$，對邊不相等（僅鄰邊相等），無法依此順序圍成平行四邊形。"

    verdict = "是" if is_true else "否"

    # Draw 4 proportional horizontal sticks
    max_s = max(sticks)
    body: List[str] = []
    colors = ["#2563eb", "#16a34a", "#d97706", "#7c3aed"]
    for idx, s in enumerate(sticks):
        y = 42.0 + idx * 42.0
        bar_w = 60.0 + 180.0 * (s / max_s)
        body.append(
            f'<rect x="55" y="{y - 8:.1f}" width="{bar_w:.1f}" height="16" rx="4" fill="{colors[idx]}" fill-opacity="0.85"/>'
        )
        body.append(_svg_text(55 + bar_w + 10, y + 5, f"{s} cm", 13, "#0f172a", "start"))
        body.append(_svg_text(32, y + 5, f"#{idx+1}", 12, "#475569"))
    svg = _svg_wrap(360, 205, body)

    s_str = "、".join(str(x) for x in sticks)
    if is_fixed:
        q = (
            f"有四根長度依序為 {s_str} 公分的木棒，若不可調換順序，"
            f"依序作為四邊形 $ABCD$ 的 $\\overline{{AB}}, \\overline{{BC}}, \\overline{{CD}}, \\overline{{DA}}$，"
            f"請問能否圍成一個平行四邊形？"
        )
    else:
        q = (
            f"有四根長度分別為 {s_str} 公分的木棒，若可任意重新排列順序，"
            f"請問這四根木棒能否圍成一個平行四邊形？"
        )
    ans = {"part_1": verdict}
    parts = [_make_part("part_1", "能否圍成平行四邊形", "yes_no")]
    sol = [reason, f"因此答案為「{verdict}」。"]
    return _assemble_payload(meta, q, ans, parts, sol, svg)


def _gen_21(meta: Dict[str, Any], seed: int) -> Dict[str, Any]:
    rng = _rng(21, seed)
    angle_a = rng.choice([v for v in range(36, 145, 2) if abs(v - 90) >= 6])
    mult = rng.choice([1, 2, 3, 4])
    total = (1 + mult) * angle_a
    angle_b = 180 - angle_a

    A, B, C, D = _parallelogram_coords(angle_b_deg=float(angle_b), base_len=172.0, side_len=110.0)
    body = [
        _svg_polygon([A, B, C, D]),
        _svg_angle_arc(A, B, D, 20, "#2563eb"),
        _svg_angle_arc(C, D, B, 20, "#2563eb"),
        _svg_angle_arc(B, C, A, 20, "#dc2626"),
        *_label_vertices([A, B, C, D], ["A", "B", "C", "D"], 18.0),
        _svg_text(B[0] + 28, B[1] - 12, "?", 14, "#dc2626"),
    ]
    svg = _svg_wrap(360, 225, body)

    expr = "\\angle A + \\angle C" if mult == 1 else f"\\angle A + {mult}\\angle C"
    q = f"如圖，平行四邊形 $ABCD$ 中，已知 ${expr} = {total}^\\circ$，求 $\\angle B$ 的度數。"
    ans = {"part_1": str(angle_b)}
    parts = [_make_part("part_1", "∠B 的度數（度）", "number")]
    sol = [
        f"平行四邊形對角相等，所以 $\\angle C = \\angle A$。",
        f"代入 ${expr} = {total}^\\circ$ 得 ${1 + mult}\\angle A = {total}^\\circ$，解得 $\\angle A = {angle_a}^\\circ$。",
        f"由鄰角互補得 $\\angle B = 180^\\circ - \\angle A = 180^\\circ - {angle_a}^\\circ = {angle_b}^\\circ$。",
    ]
    return _assemble_payload(meta, q, ans, parts, sol, svg)


def _gen_22(meta: Dict[str, Any], seed: int) -> Dict[str, Any]:
    rng = _rng(22, seed)
    # Perimeter P and difference d of adjacent sides; include exact half-integers on every 3rd seed.
    if seed % 3 == 0:
        half_sum = rng.randint(10, 24)
        diff = rng.randint(1, 7)
        if (half_sum + diff) % 2 == 0:
            diff += 1
    else:
        half_sum = rng.randint(10, 26)
        diff = rng.randint(2, 8)
        if (half_sum + diff) % 2 == 1:
            diff += 1
    # Ensure both sides > 2
    while half_sum - diff <= 4:
        half_sum += 2

    perimeter = 2 * half_sum
    short_s = Fraction(half_sum - diff, 2)
    long_s = Fraction(half_sum + diff, 2)
    bc_longer = (seed % 2 == 1)
    if bc_longer:
        ab, bc = short_s, long_s
        diff_desc = f"$\\overline{{BC}}$ 比 $\\overline{{AB}}$ 長 {diff} 公分"
    else:
        ab, bc = long_s, short_s
        diff_desc = f"$\\overline{{AB}}$ 比 $\\overline{{BC}}$ 長 {diff} 公分"
    cd, da = ab, bc

    vis_ratio = max(0.6, min(1.8, float(bc / ab)))
    base_px = 165.0 if vis_ratio >= 1.0 else 165.0 * vis_ratio
    side_px = min(120.0, base_px / vis_ratio)
    A, B, C, D = _parallelogram_coords(angle_b_deg=66.0, base_len=base_px, side_len=side_px)
    body = [
        _svg_polygon([A, B, C, D]),
        *_label_vertices([A, B, C, D], ["A", "B", "C", "D"], 18.0),
    ]
    svg = _svg_wrap(360, 225, body)

    q = (
        f"平行四邊形 $ABCD$ 的周長為 {perimeter} 公分，且 {diff_desc}，"
        f"依序求 $\\overline{{AB}}$、$\\overline{{BC}}$、$\\overline{{CD}}$、$\\overline{{DA}}$ 的長度（公分）。"
    )
    ans = {
        "part_1": _fmt_frac(ab),
        "part_2": _fmt_frac(bc),
        "part_3": _fmt_frac(cd),
        "part_4": _fmt_frac(da),
    }
    parts = [
        _make_part("part_1", "AB 的長度（公分）", "number"),
        _make_part("part_2", "BC 的長度（公分）", "number"),
        _make_part("part_3", "CD 的長度（公分）", "number"),
        _make_part("part_4", "DA 的長度（公分）", "number"),
    ]
    sol = [
        f"兩鄰邊之和 $\\overline{{AB}} + \\overline{{BC}} = {perimeter} \\div 2 = {half_sum}$ 公分。",
        f"設較短邊為 $x$ 公分，則較長邊為 $(x + {diff})$ 公分，列式 $2x + {diff} = {half_sum}$，解得 $x = {_fmt_frac(short_s)}$。",
        f"故較短邊為 ${_fmt_frac(short_s)}$ 公分，較長邊為 ${_fmt_frac(long_s)}$ 公分。",
        f"依序得 $\\overline{{AB}} = {_fmt_frac(ab)}$、$\\overline{{BC}} = {_fmt_frac(bc)}$、$\\overline{{CD}} = {_fmt_frac(cd)}$、$\\overline{{DA}} = {_fmt_frac(da)}$ 公分。",
    ]
    return _assemble_payload(meta, q, ans, parts, sol, svg)


def _gen_23(meta: Dict[str, Any], seed: int) -> Dict[str, Any]:
    rng = _rng(23, seed)
    # Two parallelograms ABCE and ACDE sharing AE with B, C, D collinear.
    # Exact angles: angle B = beta, angle CED = gamma, angle D = 180 - beta - gamma.
    beta = rng.randint(44, 74)
    gamma = rng.randint(28, 76)
    delta = 180 - beta - gamma
    while delta < 34 or delta > 82 or delta in (beta, gamma) or beta == gamma:
        beta = rng.randint(44, 74)
        gamma = rng.randint(28, 76)
        delta = 180 - beta - gamma

    # Construct exact coordinates: B=(0,0), C=(L,0), D=(2L,0) in math coords (y up)
    L = 115.0
    rad_b = math.radians(beta)
    rad_d = math.radians(delta)
    r = L * math.sin(rad_d) / math.sin(rad_b + rad_d)
    # Clamp visual height cleanly by scaling L if needed
    h_raw = r * math.sin(rad_b)
    scale = min(1.0, 125.0 / max(h_raw, 1.0))
    L_s = L * scale
    r_s = r * scale

    pts_math = {
        "B": (0.0, 0.0),
        "C": (L_s, 0.0),
        "D": (2.0 * L_s, 0.0),
        "A": (r_s * math.cos(rad_b), r_s * math.sin(rad_b)),
        "E": (L_s + r_s * math.cos(rad_b), r_s * math.sin(rad_b)),
    }
    xs = [p[0] for p in pts_math.values()]
    ys = [p[1] for p in pts_math.values()]
    w, h = 380, 235
    ox = (w - (max(xs) - min(xs))) / 2.0 - min(xs)
    oy = (h + (max(ys) - min(ys))) / 2.0 - min(ys) - 6.0

    def to_svg(p: Tuple[float, float]) -> Tuple[float, float]:
        return (p[0] + ox, oy - p[1])

    A, B, C, D, E = (to_svg(pts_math[k]) for k in ["A", "B", "C", "D", "E"])
    u=(C[0]-E[0],C[1]-E[1]);v=(D[0]-E[0],D[1]-E[1])
    nu,nv=math.hypot(*u),math.hypot(*v)
    bx,by=u[0]/nu+v[0]/nv,u[1]/nu+v[1]/nv
    bn=math.hypot(bx,by)
    gl=(E[0]+40*bx/bn,E[1]+40*by/bn)
    body = [
        _svg_polygon([A, B, C, E], fill="#eff6ff", stroke="#1e293b", width=2.0),
        _svg_polygon([A, C, D, E], fill="#fef9c3", stroke="#1e293b", width=1.8, opacity=0.45),
        _svg_line(A, B, "#1e293b", 2.2),
        _svg_line(B, D, "#1e293b", 2.2),
        _svg_line(E, C, "#2563eb", 2.0),
        _svg_line(E, D, "#1e293b", 2.2),
        _svg_line(A, E, "#1e293b", 2.2),
        _svg_line(A, C, "#475569", 1.6, "5,3"),
        _svg_angle_arc(B, C, A, 22, "#2563eb"),
        _svg_angle_arc(E, C, D, 22, "#15803d"),
        _svg_angle_arc(D, E, C, 22, "#dc2626"),
        _svg_text(A[0] - 12, A[1] - 10, "A", 14, "#0f172a", "middle", "700"),
        _svg_text(B[0] - 12, B[1] + 18, "B", 14, "#0f172a", "middle", "700"),
        _svg_text(C[0], C[1] + 20, "C", 14, "#0f172a", "middle", "700"),
        _svg_text(D[0] + 12, D[1] + 18, "D", 14, "#0f172a", "middle", "700"),
        _svg_text(E[0] + 10, E[1] - 10, "E", 14, "#0f172a", "middle", "700"),
        _svg_text(B[0] + 32, B[1] - 10, f"{beta}°", 12, "#1d4ed8"),
        _svg_text(gl[0], gl[1], f"{gamma}°", 12, "#15803d"),
        _svg_text(D[0] - 32, D[1] - 10, "?", 13, "#dc2626"),
    ]
    svg = _svg_wrap(w, h, body)

    q = (
        f"如圖，$ABCE$ 與 $ACDE$ 皆為平行四邊形，且 $B, C, D$ 三點共線。"
        f"已知 $\\angle B = {beta}^\\circ$、$\\angle CED = {gamma}^\\circ$，求 $\\angle D$ 的度數。"
    )
    ans = {"part_1": str(delta)}
    parts = [_make_part("part_1", "∠D 的度數（度）", "number")]
    sol = [
        f"因為 $ABCE$ 是平行四邊形，所以 $\\overline{{AB}} \\parallel \\overline{{EC}}$。",
        f"又 $B, C, D$ 共線，由同位角相等可得 $\\angle ECD = \\angle B = {beta}^\\circ$。",
        f"在 $\\triangle CED$ 中，由內角和為 $180^\\circ$ 得 $\\angle D = 180^\\circ - {beta}^\\circ - {gamma}^\\circ = {delta}^\\circ$。",
    ]
    return _assemble_payload(meta, q, ans, parts, sol, svg)


def _gen_24(meta: Dict[str, Any], seed: int) -> Dict[str, Any]:
    rng = _rng(24, seed)
    # Three parallelograms meeting at common vertex O:
    # theta1 + theta2 + theta3 = 360.
    # angle1 = 180 - theta1 (adjacent supplement in P1), angle2 = theta2 (opposite in P2),
    # angle3 = theta3 = 180 + angle1 - angle2 (opposite in P3).
    theta1 = rng.randint(98, 142)
    theta2 = rng.randint(98, 142)
    theta3 = 360 - theta1 - theta2
    while theta3 < 86 or theta3 > 148 or theta3 in (180 - theta1, theta2):
        theta1 = rng.randint(98, 142)
        theta2 = rng.randint(98, 142)
        theta3 = 360 - theta1 - theta2

    angle1 = 180 - theta1
    angle2 = theta2
    angle3 = theta3  # == 180 + angle1 - angle2

    # Build exact 3-way tessellation around O
    cx, cy = 190.0, 130.0
    r = 68.0
    base_rot = math.radians(-18 + (seed % 5) * 6)
    aA = base_rot
    aB = base_rot + math.radians(theta1)
    aC = base_rot + math.radians(theta1 + theta2)

    def ray(ang: float) -> Tuple[float, float]:
        return (cx + r * math.cos(ang), cy - r * math.sin(ang))

    O = (cx, cy)
    A = ray(aA)
    B = ray(aB)
    C = ray(aC)
    D = (A[0] + B[0] - cx, A[1] + B[1] - cy)  # P1 = OADB
    E = (B[0] + C[0] - cx, B[1] + C[1] - cy)  # P2 = OBEC
    F = (C[0] + A[0] - cx, C[1] + A[1] - cy)  # P3 = OCFA

    def inward(v: Tuple[float, float], target: Tuple[float, float], d: float = 24.0) -> Tuple[float, float]:
        dx, dy = target[0] - v[0], target[1] - v[1]
        ln = math.hypot(dx, dy) or 1.0
        return (v[0] + dx / ln * d, v[1] + dy / ln * d)

    l1 = inward(A, ((O[0] + D[0]) / 2.0, (O[1] + D[1]) / 2.0), 26.0)
    l2 = inward(E, O, 34.0)
    l3 = inward(F, O, 24.0)

    body = [
        _svg_polygon([O, A, D, B], fill="#dbeafe", stroke="#1e293b", width=2.0),
        _svg_polygon([O, B, E, C], fill="#dcfce7", stroke="#1e293b", width=2.0),
        _svg_polygon([O, C, F, A], fill="#fef3c7", stroke="#1e293b", width=2.0),
        _svg_angle_arc(A, O, D, 18, "#1d4ed8"),
        _svg_angle_arc(E, B, C, 18, "#15803d"),
        _svg_angle_arc(F, C, A, 18, "#dc2626"),
        _svg_dot(O, 3.5),
        _svg_text(l1[0], l1[1] + 4, f"{angle1}°", 12, "#1d4ed8"),
        _svg_text(l2[0], l2[1] + 4, f"{angle2}°", 12, "#15803d"),
        _svg_text(l3[0], l3[1] + 4, "∠3", 13, "#dc2626"),
        _svg_text(cx + 10, cy - 8, "O", 12, "#0f172a"),
    ]
    svg = _svg_wrap(380, 260, body)

    q = (
        f"如圖，三個平行四邊形在共同頂點 $O$ 處緊密拼合（三個於 $O$ 點的內角合為一周角 $360^\\circ$）。"
        f"已知藍色平行四邊形中與 $O$ 點相鄰的內角 $\\angle 1 = {angle1}^\\circ$，"
        f"綠色平行四邊形中與 $O$ 點相對的內角 $\\angle 2 = {angle2}^\\circ$，"
        f"求黃色平行四邊形中與 $O$ 點相對的內角 $\\angle 3$ 的度數。"
    )
    ans = {"part_1": str(angle3)}
    parts = [_make_part("part_1", "∠3 的度數（度）", "number")]
    sol = [
        f"藍色平行四邊形中，$O$ 點處的內角與 $\\angle 1$ 互為鄰角，故為 $180^\\circ - {angle1}^\\circ = {theta1}^\\circ$。",
        f"綠色平行四邊形中，$O$ 點處的內角與 $\\angle 2$ 互為對角，故為 ${angle2}^\\circ$。",
        f"三個平行四邊形在 $O$ 點圍成一周角 $360^\\circ$，故黃色平行四邊形在 $O$ 點的內角為 $360^\\circ - {theta1}^\\circ - {angle2}^\\circ = {theta3}^\\circ$。",
        f"又 $\\angle 3$ 與該角互為對角，所以 $\\angle 3 = {angle3}^\\circ$。",
    ]
    return _assemble_payload(meta, q, ans, parts, sol, svg)


def _gen_25(meta: Dict[str, Any], seed: int) -> Dict[str, Any]:
    rng = _rng(25, seed)
    frac_pool = [
        Fraction(1, 2),
        Fraction(1, 3),
        Fraction(2, 3),
        Fraction(1, 4),
        Fraction(3, 4),
        Fraction(2, 5),
        Fraction(3, 5),
    ]
    ratio = Fraction(1, 2) if (seed % 3 == 1) else frac_pool[rng.randrange(len(frac_pool))]

    correct_reason = (
        "一組對邊平行且等長（AE ∥ FC 且 AE = FC），故四邊形 AFCE 為平行四邊形"
    )
    distractors = [
        "兩組鄰邊分別相等，故四邊形 AFCE 為平行四邊形",
        "兩條對角線互相垂直，故四邊形 AFCE 為平行四邊形",
    ]
    ans_letter, opts = _shuffle_abc(rng, correct_reason, distractors, seed_balance=seed)

    A, B, C, D = _parallelogram_coords(angle_b_deg=66.0, base_len=190.0, side_len=112.0)
    rf = float(ratio)
    E = (A[0] + (D[0] - A[0]) * rf, A[1] + (D[1] - A[1]) * rf)
    F = (C[0] + (B[0] - C[0]) * rf, C[1] + (B[1] - C[1]) * rf)

    body = [
        _svg_polygon([A, B, C, D], fill="#f8fafc"),
        _svg_polygon([A, F, C, E], fill="#dbeafe", stroke="#1d4ed8", width=2.0, opacity=0.85),
        _svg_dot(E, 3.5, "#1d4ed8"),
        _svg_dot(F, 3.5, "#1d4ed8"),
        *_label_vertices([A, B, C, D], ["A", "B", "C", "D"], 18.0),
        _svg_text(E[0], E[1] - 12, "E", 14, "#1d4ed8", "middle", "700"),
        _svg_text(F[0], F[1] + 20, "F", 14, "#1d4ed8", "middle", "700"),
    ]
    svg = _svg_wrap(360, 235, body)

    if ratio == Fraction(1, 2):
        pos_desc = "$E$ 為 $\\overline{AD}$ 的中點、$F$ 為 $\\overline{BC}$ 的中點"
    else:
        pos_desc = (
            f"$E$ 在 $\\overline{{AD}}$ 上且 $\\overline{{AE}} = {_fmt_frac_tex(ratio)}\\overline{{AD}}$，"
            f"$F$ 在 $\\overline{{BC}}$ 上且 $\\overline{{CF}} = {_fmt_frac_tex(ratio)}\\overline{{BC}}$"
        )

    q = (
        f"如圖，平行四邊形 $ABCD$ 中，{pos_desc}。\n"
        f"(1) 選出說明四邊形 $AFCE$ 必為平行四邊形的最正確理由：\n{_format_abc_block(opts)}\n"
        f"(2) 求平行四邊形 $AFCE$ 的面積是平行四邊形 $ABCD$ 面積的幾分之幾？（請填分數或等價小數）"
    )
    ans = {"part_1": ans_letter, "part_2": _fmt_frac(ratio)}
    parts = [
        _make_part("part_1", "(1) AFCE 為平行四邊形的理由", "A_B_C"),
        _make_part("part_2", "(2) AFCE 與 ABCD 的面積比值", "number"),
    ]
    sol = [
        f"因 $ABCD$ 為平行四邊形，故 $\\overline{{AD}} \\parallel \\overline{{BC}}$ 且 $\\overline{{AD}} = \\overline{{BC}}$。",
        f"由題意得 $\\overline{{AE}} \\parallel \\overline{{FC}}$ 且 $\\overline{{AE}} = {_fmt_frac_tex(ratio)}\\overline{{AD}} = {_fmt_frac_tex(ratio)}\\overline{{BC}} = \\overline{{FC}}$，由「一組對邊平行且等長」知 $AFCE$ 為平行四邊形（選 {ans_letter}）。",
        f"兩平行四邊形同高，面積比等於底邊長比 $\\frac{{\\overline{{AE}}}}{{\\overline{{AD}}}} = {_fmt_frac_tex(ratio)}$。",
    ]
    return _assemble_payload(meta, q, ans, parts, sol, svg)


def _gen_26(meta: Dict[str, Any], seed: int) -> Dict[str, Any]:
    rng = _rng(26, seed)
    frac_pool = [Fraction(1, 2), Fraction(1, 3), Fraction(2, 3), Fraction(3, 4)]
    ratio = Fraction(1, 2) if (seed % 2 == 1) else frac_pool[rng.randrange(len(frac_pool))]

    correct_reason = (
        "四邊形 PQRS 的兩條對角線 PR 與 QS 在 O 點互相平分（OP = OR 且 OQ = OS），故為平行四邊形"
    )
    distractors = [
        "四邊形 PQRS 的兩條對角線等長且互相垂直，故為平行四邊形",
        "因為 P, Q, R, S 都在平行四邊形 ABCD 內部，所以連線必定構成平行四邊形",
    ]
    ans_letter, opts = _shuffle_abc(rng, correct_reason, distractors, seed_balance=seed)

    A, B, C, D = _parallelogram_coords(angle_b_deg=65.0, base_len=190.0, side_len=120.0)
    O = ((A[0] + C[0]) / 2.0, (A[1] + C[1]) / 2.0)
    rf = float(ratio)

    def lerp(p: Tuple[float, float], q_pt: Tuple[float, float], t: float) -> Tuple[float, float]:
        return (p[0] + (q_pt[0] - p[0]) * t, p[1] + (q_pt[1] - p[1]) * t)

    P, Q, R, S = lerp(O, A, rf), lerp(O, B, rf), lerp(O, C, rf), lerp(O, D, rf)
    body = [
        _svg_polygon([A, B, C, D], fill="#f8fafc"),
        _svg_line(A, C, "#94a3b8", 1.5, "4,3"),
        _svg_line(B, D, "#94a3b8", 1.5, "4,3"),
        _svg_polygon([P, Q, R, S], fill="#dcfce7", stroke="#15803d", width=2.0, opacity=0.85),
        _svg_dot(O, 3.2),
        *(_svg_dot(pt, 3.2, "#15803d") for pt in (P, Q, R, S)),
        *_label_vertices([A, B, C, D], ["A", "B", "C", "D"], 18.0),
        _svg_text(O[0] + 10, O[1] - 6, "O", 12, "#0f172a"),
        _svg_text(P[0] - 12, P[1] - 4, "P", 12, "#166534", "middle", "700"),
        _svg_text(Q[0] - 12, Q[1] + 10, "Q", 12, "#166534", "middle", "700"),
        _svg_text(R[0] + 12, R[1] + 10, "R", 12, "#166534", "middle", "700"),
        _svg_text(S[0] + 12, S[1] - 4, "S", 12, "#166534", "middle", "700"),
    ]
    svg = _svg_wrap(360, 235, body)

    if ratio == Fraction(1, 2):
        desc = "$P, Q, R, S$ 分別為 $\\overline{OA}, \\overline{OB}, \\overline{OC}, \\overline{OD}$ 的中點"
    else:
        desc = (
            f"在 $\\overline{{OA}}, \\overline{{OB}}, \\overline{{OC}}, \\overline{{OD}}$ 上分別取點 $P, Q, R, S$，"
            f"使 $\\overline{{OP}} = {_fmt_frac_tex(ratio)}\\overline{{OA}}$、$\\overline{{OQ}} = {_fmt_frac_tex(ratio)}\\overline{{OB}}$、"
            f"$\\overline{{OR}} = {_fmt_frac_tex(ratio)}\\overline{{OC}}$、$\\overline{{OS}} = {_fmt_frac_tex(ratio)}\\overline{{OD}}$"
        )

    q = (
        f"如圖，平行四邊形 $ABCD$ 的兩條對角線交於 $O$ 點，{desc}。\n"
        f"(1) 四邊形 $PQRS$ 是否一定為平行四邊形？\n"
        f"(2) 選出最正確的判別理由：\n{_format_abc_block(opts)}"
    )
    ans = {"part_1": "是", "part_2": ans_letter}
    parts = [
        _make_part("part_1", "(1) PQRS 是否為平行四邊形", "yes_no"),
        _make_part("part_2", "(2) 正確的判別理由", "A_B_C"),
    ]
    sol = [
        "因 $ABCD$ 為平行四邊形，對角線互相平分，故 $\\overline{OA} = \\overline{OC}$ 且 $\\overline{OB} = \\overline{OD}$。",
        f"同乘以 ${_fmt_frac_tex(ratio)}$ 得 $\\overline{{OP}} = \\overline{{OR}}$ 且 $\\overline{{OQ}} = \\overline{{OS}}$。",
        f"因此四邊形 $PQRS$ 的兩條對角線 $\\overline{{PR}}$ 與 $\\overline{{QS}}$ 在 $O$ 點互相平分，必為平行四邊形（選 {ans_letter}）。",
    ]
    return _assemble_payload(meta, q, ans, parts, sol, svg)


def _gen_27(meta: Dict[str, Any], seed: int) -> Dict[str, Any]:
    rng = _rng(27, seed)
    # Exact concave counterexample:
    # A=(0,0), B=(1,0), C=(3/13, 10*sqrt(3)/13), D=(5/26, 5*sqrt(3)/26)
    # Scaled by integer side_len s and rotated slightly by rot_deg for SVG variety.
    side_s = rng.choice([4, 5, 6, 8, 10, 12])
    rot_deg = rng.choice([-10, -5, 0, 5, 10, 15])

    reason1_ok = (
        "不一定，存在在頂點 D 處為凹角的簡單凹四邊形反例（滿足 ∠A = ∠B = 60° 且 AB = CD，但對邊不平行）"
    )
    reason1_bad = [
        "一定成立，因為一組鄰角相等且一組對邊等長即可直接判定為平行四邊形",
        "不一定，因為一般四邊形中不可能出現 ∠A = ∠B = 60° 的情形",
    ]
    ans2_letter, opts1 = _shuffle_abc(rng, reason1_ok, reason1_bad, seed_balance=seed)

    reason2_ok = (
        "一定成立，由四邊形內角和 360° 與 ∠A + ∠B = 180° 得 ∠C + ∠D = 180°，再由 ∠B = ∠D 推得 ∠A = ∠C，兩組對角分別相等"
    )
    reason2_bad = [
        "不一定，因為只給角度關係而沒有給任何邊長條件，無法判定是否為平行四邊形",
        "一定成立，因為 ∠A + ∠B = 180° 直接表示四個內角都是 90°",
    ]
    ans4_letter, opts2 = _shuffle_abc(rng, reason2_ok, reason2_bad, seed_balance=seed + 1)

    # Construct exact concave counterexample coordinates for SVG
    s3 = math.sqrt(3.0)
    raw_pts = [
        (0.0, 0.0),
        (1.0, 0.0),
        (3.0 / 13.0, 10.0 * s3 / 13.0),
        (5.0 / 26.0, 5.0 * s3 / 26.0),
    ]
    rad = math.radians(rot_deg)
    c_r, s_r = math.cos(rad), math.sin(rad)
    rot_pts = [(x * c_r - y * s_r, x * s_r + y * c_r) for (x, y) in raw_pts]
    scale_px = 145.0
    xs = [p[0] * scale_px for p in rot_pts]
    ys = [p[1] * scale_px for p in rot_pts]
    w, h = 360, 250
    ox = (w - (max(xs) - min(xs))) / 2.0 - min(xs)
    oy = (h + (max(ys) - min(ys))) / 2.0 - min(ys) - 4.0
    A, B, C, D = ((x + ox, oy - y) for x, y in zip(xs, ys))

    body = [
        _svg_polygon([A, B, C, D], fill="#fef2f2", stroke="#991b1b", width=2.2),
        _svg_tick(A, B, 1, "#2563eb"),
        _svg_tick(C, D, 1, "#2563eb"),
        _svg_angle_arc(A, B, D, 20, "#15803d"),
        _svg_angle_arc(B, C, A, 20, "#15803d"),
        _svg_dot(D, 3.8, "#dc2626"),
        _svg_text(A[0] - 14, A[1] + 14, "A", 14, "#0f172a", "middle", "700"),
        _svg_text(B[0] + 14, B[1] + 14, "B", 14, "#0f172a", "middle", "700"),
        _svg_text(C[0] - 10, C[1] - 12, "C", 14, "#0f172a", "middle", "700"),
        _svg_text(D[0] - 16, D[1] + 2, "D", 14, "#dc2626", "middle", "700"),
        _svg_text((A[0] + B[0]) / 2.0, (A[1] + B[1]) / 2.0 + 20, f"{side_s} cm", 12, "#1d4ed8"),
        _svg_text((C[0] + D[0]) / 2.0 + 24, (C[1] + D[1]) / 2.0, f"{side_s} cm", 12, "#1d4ed8"),
    ]
    svg = _svg_wrap(w, h, body)

    q = (
        f"挑戰題（一般四邊形，包含凹四邊形）：\n"
        f"【敘述一】一般四邊形 $ABCD$ 中，若已知 $\\angle A = \\angle B$ 且 $\\overline{{AB}} = \\overline{{CD}}$"
        f"（如圖中 $\\angle A = \\angle B = 60^\\circ$ 且 $\\overline{{AB}} = \\overline{{CD}} = {side_s}$ 公分的示意圖）。\n"
        f"(1) 滿足此條件的一般四邊形 $ABCD$ 是否一定為平行四邊形？\n"
        f"(2) 選出敘述一最正確的理由：\n{_format_abc_block(opts1)}\n\n"
        f"【敘述二】一般四邊形 $ABCD$ 中，若已知 $\\angle A + \\angle B = 180^\\circ$ 且 $\\angle B = \\angle D$。\n"
        f"(3) 滿足此條件的四邊形 $ABCD$ 是否一定為平行四邊形？\n"
        f"(4) 選出敘述二最正確的理由：\n{_format_abc_block(opts2)}"
    )
    ans = {
        "part_1": "否",
        "part_2": ans2_letter,
        "part_3": "是",
        "part_4": ans4_letter,
    }
    parts = [
        _make_part("part_1", "(1) 敘述一是否一定為平行四邊形", "yes_no"),
        _make_part("part_2", "(2) 敘述一的正確理由", "A_B_C"),
        _make_part("part_3", "(3) 敘述二是否一定為平行四邊形", "yes_no"),
        _make_part("part_4", "(4) 敘述二的正確理由", "A_B_C"),
    ]
    sol = [
        f"【敘述一】反例：將 $A(0,0)$、$B(1,0)$、$C(\\frac{{3}}{{13}}, \\frac{{10\\sqrt{{3}}}}{{13}})$、$D(\\frac{{5}}{{26}}, \\frac{{5\\sqrt{{3}}}}{{26}})$ 放大 {side_s} 倍，可得 $\\angle A = \\angle B = 60^\\circ$ 且 $\\overline{{AB}} = \\overline{{CD}} = {side_s}$ 公分，但 $D$ 為凹角、非平行四邊形，故 (1) 為「否」、(2) 選 {ans2_letter}。",
        f"【敘述二】四邊形內角和為 $360^\\circ$，由 $\\angle A + \\angle B = 180^\\circ$ 得 $\\angle C + \\angle D = 180^\\circ$；又 $\\angle B = \\angle D$，故 $\\angle A = \\angle C$。兩組對角分別相等，必為平行四邊形，故 (3) 為「是」、(4) 選 {ans4_letter}。",
    ]
    return _assemble_payload(meta, q, ans, parts, sol, svg)


_DISPATCH = {
    1: _gen_01,
    2: _gen_02,
    3: _gen_03,
    4: _gen_04,
    5: _gen_05,
    6: _gen_06,
    7: _gen_07,
    8: _gen_08,
    9: _gen_09,
    10: _gen_10,
    11: _gen_11,
    12: _gen_12,
    13: _gen_13,
    14: _gen_14,
    15: _gen_15,
    16: _gen_16,
    17: _gen_17,
    18: _gen_18,
    19: _gen_19,
    20: _gen_20,
    21: _gen_21,
    22: _gen_22,
    23: _gen_23,
    24: _gen_24,
    25: _gen_25,
    26: _gen_26,
    27: _gen_27,
}


# ---------------------------------------------------------------------------
# Public Runtime API
# ---------------------------------------------------------------------------

def generate(order: int, seed: int) -> Dict[str, Any]:
    """Generate a deterministic Gencode V3 payload for operation `order` (1..27) and `seed`."""
    if not isinstance(order, int) or order not in _OP_BY_ORDER:
        raise ValueError(f"Invalid operation order: {order!r} (expected integer 1..27)")
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ValueError(f"Invalid seed: {seed!r} (expected int)")
    meta = _OP_BY_ORDER[order]
    return _DISPATCH[order](meta, seed)


def build(*, seed: int, domain_operation: str, constraints: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Contract runtime build() returning deterministic envelope."""
    if domain_operation not in _OP_BY_NAME:
        raise ValueError(f"Unknown domain_operation: {domain_operation!r}")
    meta = _OP_BY_NAME[domain_operation]
    payload = generate(meta["order"], seed)
    return {
        "domain_operation": domain_operation,
        "answer": dict(payload["answer"]),
        "givens": {
            "seed": seed,
            "source_anchor_id": meta["source_anchor_id"],
            "order": meta["order"],
        },
        "payload": payload,
    }


def validate(envelope: Dict[str, Any]) -> bool:
    """Rebuild exact deterministic envelope; return False on any operation/anchor/answer tampering."""
    if not isinstance(envelope, dict):
        return False
    op = envelope.get("domain_operation")
    givens = envelope.get("givens")
    if not isinstance(op, str) or op not in _OP_BY_NAME or not isinstance(givens, dict):
        return False
    seed = givens.get("seed")
    anchor = givens.get("source_anchor_id")
    if not isinstance(seed, int) or isinstance(seed, bool):
        return False
    expected = build(seed=seed, domain_operation=op)
    if anchor != expected["givens"]["source_anchor_id"]:
        return False
    if envelope.get("answer") != expected["answer"]:
        return False
    if "payload" in envelope and envelope["payload"] != expected["payload"]:
        return False
    return True


def adapt(matrix: Dict[str, Any], *, domain_operation: Optional[str] = None, **_: Any) -> Dict[str, Any]:
    """Contract runtime adapt() returning exact generate(order, seed) payload."""
    op = domain_operation or (matrix.get("domain_operation") if isinstance(matrix, dict) else None)
    if not isinstance(op, str) or op not in _OP_BY_NAME:
        raise ValueError(f"Unknown domain_operation: {op!r}")
    givens = matrix.get("givens", {}) if isinstance(matrix, dict) else {}
    seed = givens.get("seed")
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ValueError("Missing integer seed in matrix givens")
    meta = _OP_BY_NAME[op]
    return generate(meta["order"], seed)


import json as _host_json
import base64
import random
import re as _host_re
_raw_generate=generate
SCOPE=('junior_high', '數學2下', '4 平行與四邊形', '4-2 平行四邊形')
DOMAIN_KEY='junior_high.kangxuan_2down_42_parallelograms'
FORMAL={r["operation"]:r for r in ({'order': 1, 'operation': 'junior_kx_2down_42_src01', 'skill_id': 'jh_數學2下_MeaningAndPropertiesOfParallelogram', 'source_anchor_id': 'junior_high_math_jh_2_down_4-2_example_001_001', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 2, 'operation': 'junior_kx_2down_42_src02', 'skill_id': 'jh_數學2下_MeaningAndPropertiesOfParallelogram', 'source_anchor_id': 'junior_high_math_jh_2_down_4-2_in_class_practice_001_002', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number')}, {'order': 3, 'operation': 'junior_kx_2down_42_src03', 'skill_id': 'jh_數學2下_MeaningAndPropertiesOfParallelogram', 'source_anchor_id': 'junior_high_math_jh_2_down_4-2_example_002_003', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'number')}, {'order': 4, 'operation': 'junior_kx_2down_42_src04', 'skill_id': 'jh_數學2下_MeaningAndPropertiesOfParallelogram', 'source_anchor_id': 'junior_high_math_jh_2_down_4-2_in_class_practice_002_004', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 5, 'operation': 'junior_kx_2down_42_src05', 'skill_id': 'jh_數學2下_MeaningAndPropertiesOfParallelogram', 'source_anchor_id': 'junior_high_math_jh_2_down_4-2_example_003_005', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 6, 'operation': 'junior_kx_2down_42_src06', 'skill_id': 'jh_數學2下_MeaningAndPropertiesOfParallelogram', 'source_anchor_id': 'junior_high_math_jh_2_down_4-2_in_class_practice_003_006', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 7, 'operation': 'junior_kx_2down_42_src07', 'skill_id': 'jh_數學2下_IdentificationAndConstructionOfParallelogram', 'source_anchor_id': 'junior_high_math_jh_2_down_4-2_example_004_007', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 8, 'operation': 'junior_kx_2down_42_src08', 'skill_id': 'jh_數學2下_IdentificationAndConstructionOfParallelogram', 'source_anchor_id': 'junior_high_math_jh_2_down_4-2_in_class_practice_004_008', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'yes_no', 'yes_no', 'yes_no')}, {'order': 9, 'operation': 'junior_kx_2down_42_src09', 'skill_id': 'jh_數學2下_IdentificationAndConstructionOfParallelogram', 'source_anchor_id': 'junior_high_math_jh_2_down_4-2_example_005_009', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 10, 'operation': 'junior_kx_2down_42_src10', 'skill_id': 'jh_數學2下_IdentificationAndConstructionOfParallelogram', 'source_anchor_id': 'junior_high_math_jh_2_down_4-2_in_class_practice_005_010', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'yes_no', 'yes_no', 'yes_no')}, {'order': 11, 'operation': 'junior_kx_2down_42_src11', 'skill_id': 'jh_數學2下_IdentificationAndConstructionOfParallelogram', 'source_anchor_id': 'junior_high_math_jh_2_down_4-2_example_006_011', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 12, 'operation': 'junior_kx_2down_42_src12', 'skill_id': 'jh_數學2下_IdentificationAndConstructionOfParallelogram', 'source_anchor_id': 'junior_high_math_jh_2_down_4-2_in_class_practice_006_012', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 13, 'operation': 'junior_kx_2down_42_src13', 'skill_id': 'jh_數學2下_IdentificationAndConstructionOfParallelogram', 'source_anchor_id': 'junior_high_math_jh_2_down_4-2_example_007_013', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 14, 'operation': 'junior_kx_2down_42_src14', 'skill_id': 'jh_數學2下_IdentificationAndConstructionOfParallelogram', 'source_anchor_id': 'junior_high_math_jh_2_down_4-2_in_class_practice_007_014', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 15, 'operation': 'junior_kx_2down_42_src15', 'skill_id': 'jh_數學2下_IdentificationAndConstructionOfParallelogram', 'source_anchor_id': 'junior_high_math_jh_2_down_4-2_example_008_015', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C',)}, {'order': 16, 'operation': 'junior_kx_2down_42_src16', 'skill_id': 'jh_數學2下_IdentificationAndConstructionOfParallelogram', 'source_anchor_id': 'junior_high_math_jh_2_down_4-2_in_class_practice_008_016', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C',)}, {'order': 17, 'operation': 'junior_kx_2down_42_src17', 'skill_id': 'jh_數學2下_MeaningAndPropertiesOfParallelogram', 'source_anchor_id': 'junior_high_math_jh_2_down_4-2_in_class_practice_009_017', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 18, 'operation': 'junior_kx_2down_42_src18', 'skill_id': 'jh_數學2下_MeaningAndPropertiesOfParallelogram', 'source_anchor_id': 'junior_high_math_jh_2_down_4-2_in_class_practice_010_018', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 19, 'operation': 'junior_kx_2down_42_src19', 'skill_id': 'jh_數學2下_MeaningAndPropertiesOfParallelogram', 'source_anchor_id': 'junior_high_math_jh_2_down_4-2_in_class_practice_011_019', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 20, 'operation': 'junior_kx_2down_42_src20', 'skill_id': 'jh_數學2下_IdentificationAndConstructionOfParallelogram', 'source_anchor_id': 'junior_high_math_jh_2_down_4-2_in_class_practice_012_020', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 21, 'operation': 'junior_kx_2down_42_src21', 'skill_id': 'jh_數學2下_MeaningAndPropertiesOfParallelogram', 'source_anchor_id': 'junior_high_math_jh_2_down_4-2_exercise_001_021', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 1, 'grading': 'objective', 'modes': ('number',)}, {'order': 22, 'operation': 'junior_kx_2down_42_src22', 'skill_id': 'jh_數學2下_MeaningAndPropertiesOfParallelogram', 'source_anchor_id': 'junior_high_math_jh_2_down_4-2_exercise_002_022', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 2, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'number')}, {'order': 23, 'operation': 'junior_kx_2down_42_src23', 'skill_id': 'jh_數學2下_MeaningAndPropertiesOfParallelogram', 'source_anchor_id': 'junior_high_math_jh_2_down_4-2_exercise_003_023', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 3, 'grading': 'objective', 'modes': ('number',)}, {'order': 24, 'operation': 'junior_kx_2down_42_src24', 'skill_id': 'jh_數學2下_MeaningAndPropertiesOfParallelogram', 'source_anchor_id': 'junior_high_math_jh_2_down_4-2_exercise_004_024', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 4, 'grading': 'objective', 'modes': ('number',)}, {'order': 25, 'operation': 'junior_kx_2down_42_src25', 'skill_id': 'jh_數學2下_IdentificationAndConstructionOfParallelogram', 'source_anchor_id': 'junior_high_math_jh_2_down_4-2_exercise_005_025', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 5, 'grading': 'objective', 'modes': ('A_B_C', 'number')}, {'order': 26, 'operation': 'junior_kx_2down_42_src26', 'skill_id': 'jh_數學2下_IdentificationAndConstructionOfParallelogram', 'source_anchor_id': 'junior_high_math_jh_2_down_4-2_exercise_006_026', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 6, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 27, 'operation': 'junior_kx_2down_42_src27', 'skill_id': 'jh_數學2下_IdentificationAndConstructionOfParallelogram', 'source_anchor_id': 'junior_high_math_jh_2_down_4-2_exercise_007_027', 'source_kind': 'challenge', 'stage': 'assessment', 'assessment_position': 7, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'yes_no', 'A_B_C')})}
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
