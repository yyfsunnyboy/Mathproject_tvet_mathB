"""Gencode V3 Candidate Generator for Junior High Math 2-Down Section 4-3.

Domain: junior_kangxuan_2down_43_special_quadrilaterals
Covers all 34 operations (order 1..34) from 4-3.contract.json.
Pure Python standard library only. No I/O, no network, no subprocess, no eval/exec.
"""

from __future__ import annotations

import copy
import math
import random
from fractions import Fraction
from typing import Any


_RAW_DOMAIN_KEY = "junior_kangxuan_2down_43_special_quadrilaterals"


def _fmt_frac(val: Fraction | int) -> str:
    f = val if isinstance(val, Fraction) else Fraction(val)
    if f.denominator == 1:
        return str(f.numerator)
    return f"{f.numerator}/{f.denominator}"


def _fmt_frac_latex(val: Fraction | int) -> str:
    f = val if isinstance(val, Fraction) else Fraction(val)
    if f.denominator == 1:
        return str(f.numerator)
    return rf"\frac{{{f.numerator}}}{{{f.denominator}}}"


def _simplify_sqrt(n: int) -> tuple[int, int]:
    """Return (coeff, rad) such that n == coeff^2 * rad with rad square-free."""
    if n < 0:
        raise ValueError("Cannot take square root of negative integer.")
    if n == 0:
        return (0, 1)
    coeff = 1
    rad = n
    d = 2
    while d * d <= rad:
        while rad % (d * d) == 0:
            coeff *= d
            rad //= d * d
        d += 1
    return (coeff, rad)


def _fmt_radical(coeff: int, rad: int) -> str:
    if coeff == 0:
        return "0"
    if rad == 1:
        return str(coeff)
    if coeff == 1:
        return rf"\sqrt{{{rad}}}"
    if coeff == -1:
        return rf"-\sqrt{{{rad}}}"
    return rf"{coeff}\sqrt{{{rad}}}"


def _fmt_sum_with_radical(rational_part: int, coeff: int, rad: int) -> str:
    if rad == 1:
        return str(rational_part + coeff)
    rad_str = _fmt_radical(abs(coeff), rad)
    if rational_part == 0:
        return rad_str if coeff > 0 else f"-{rad_str}"
    sign = "+" if coeff > 0 else "-"
    return f"{rational_part}{sign}{rad_str}"


def _part_spec(key: str, label: str, mode: str) -> dict[str, Any]:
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
    if mode == "yes_no":
        return {
            "key": key,
            "label": label,
            "checker": "text_short_checker",
            "checker_key": "text_short_checker",
            "equivalence_type": "normalized_string",
            "input_type": "select",
            "choices": ["是", "否"],
        }
    if mode == "A_B_C":
        return {
            "key": key,
            "label": label,
            "checker": "text_short_checker",
            "checker_key": "text_short_checker",
            "equivalence_type": "normalized_string",
            "input_type": "select",
            "choices": ["A", "B", "C"],
        }
    raise ValueError(f"Unsupported field mode: {mode}")


def _place_abc(
    correct_text: str,
    distractor1: str,
    distractor2: str,
    seed: int,
    slot_offset: int,
    rng: random.Random,
) -> tuple[str, list[tuple[str, str]]]:
    """Place correct choice deterministically & evenly across A/B/C."""
    target_idx = (seed + slot_offset) % 3
    distractors = [distractor1, distractor2]
    if rng.random() < 0.5:
        distractors[0], distractors[1] = distractors[1], distractors[0]
    slots = ["", "", ""]
    slots[target_idx] = correct_text
    di = 0
    for i in range(3):
        if i != target_idx:
            slots[i] = distractors[di]
            di += 1
    letters = ["A", "B", "C"]
    options = [(letters[i], slots[i]) for i in range(3)]
    return letters[target_idx], options


def _format_abc_block(options: list[tuple[str, str]]) -> str:
    return "\n".join(f"({letter}) {text}" for letter, text in options)


# ---------------------------------------------------------------------------
# Safe Original SVG Helpers (allowed tags only, no external URLs / events)
# ---------------------------------------------------------------------------

def _svg_wrap(w: int, h: int, body: list[str]) -> str:
    inner = "".join(body)
    return (
        f'<svg viewBox="0 0 {w} {h}">'
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="8" '
        f'fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>'
        f"{inner}</svg>"
    )


def _svg_line(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    stroke: str = "#1e293b",
    width: float = 2.0,
    dash: str = "",
) -> str:
    d_attr = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
        f'stroke="{stroke}" stroke-width="{width}"{d_attr}/>'
    )


def _svg_poly(
    pts: list[tuple[float, float]],
    fill: str = "none",
    stroke: str = "#1e293b",
    width: float = 2.2,
) -> str:
    pstr = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    return (
        f'<polygon points="{pstr}" fill="{fill}" '
        f'stroke="{stroke}" stroke-width="{width}" stroke-linejoin="round"/>'
    )


def _svg_circle(
    cx: float,
    cy: float,
    r: float,
    fill: str = "none",
    stroke: str = "#1e293b",
    width: float = 1.6,
    dash: str = "",
) -> str:
    d_attr = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="{width}"{d_attr}/>'
    )


def _svg_text(
    x: float,
    y: float,
    content: str,
    size: int = 14,
    fill: str = "#0f172a",
    anchor: str = "middle",
    weight: str = "normal",
) -> str:
    safe = (
        str(content)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )
    w_attr = f' font-weight="{weight}"' if weight != "normal" else ""
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" '
        f'text-anchor="{anchor}" font-family="sans-serif"{w_attr}>{safe}</text>'
    )


def _svg_right_angle(
    vx: float,
    vy: float,
    ux: float,
    uy: float,
    wx: float,
    wy: float,
    size: float = 11.0,
    stroke: str = "#dc2626",
) -> str:
    """Draw right-angle marker at vertex V along unit-like directions u and w."""
    lu = math.hypot(ux, uy) or 1.0
    lw = math.hypot(wx, wy) or 1.0
    dux, duy = (ux / lu) * size, (uy / lu) * size
    dwx, dwy = (wx / lw) * size, (wy / lw) * size
    p1 = (vx + dux, vy + duy)
    p2 = (vx + dux + dwx, vy + duy + dwy)
    p3 = (vx + dwx, vy + dwy)
    pstr = f"{p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f} {p3[0]:.1f},{p3[1]:.1f}"
    return f'<polyline points="{pstr}" fill="none" stroke="{stroke}" stroke-width="1.6"/>'


def _svg_tick(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    count: int = 1,
    stroke: str = "#2563eb",
) -> str:
    mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy) or 1.0
    ux, uy = dx / length, dy / length
    nx, ny = -uy, ux
    out = []
    offsets = [0.0] if count == 1 else [-3.5, 3.5]
    for off in offsets:
        cx, cy = mx + ux * off, my + uy * off
        out.append(_svg_line(cx - nx * 5, cy - ny * 5, cx + nx * 5, cy + ny * 5, stroke, 1.8))
    return "".join(out)


def _svg_parallel_arrow(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    stroke: str = "#0284c7",
) -> str:
    mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy) or 1.0
    ux, uy = dx / length, dy / length
    nx, ny = -uy, ux
    p1 = (mx - ux * 5 + nx * 4, my - uy * 5 + ny * 4)
    p2 = (mx + ux * 3, my + uy * 3)
    p3 = (mx - ux * 5 - nx * 4, my - uy * 5 - ny * 4)
    pstr = f"{p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f} {p3[0]:.1f},{p3[1]:.1f}"
    return f'<polyline points="{pstr}" fill="none" stroke="{stroke}" stroke-width="1.8"/>'


# ---------------------------------------------------------------------------
# Operation Metadata Registry (All 34 Operations from 4-3.contract.json)
# ---------------------------------------------------------------------------

_RAW_OPERATIONS: list[dict[str, Any]] = [
    {
        "order": 1,
        "operation": "junior_kx_2down_43_src01",
        "skill_id": "jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_example_001_001",
        "source_kind": "textbook_example",
        "stage": "basic",
        "assessment_position": None,
    },
    {
        "order": 2,
        "operation": "junior_kx_2down_43_src02",
        "skill_id": "jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_in_class_practice_001_002",
        "source_kind": "in_class_practice",
        "stage": "advanced",
        "assessment_position": None,
    },
    {
        "order": 3,
        "operation": "junior_kx_2down_43_src03",
        "skill_id": "jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_example_002_003",
        "source_kind": "textbook_example",
        "stage": "basic",
        "assessment_position": None,
    },
    {
        "order": 4,
        "operation": "junior_kx_2down_43_src04",
        "skill_id": "jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_in_class_practice_002_004",
        "source_kind": "in_class_practice",
        "stage": "advanced",
        "assessment_position": None,
    },
    {
        "order": 5,
        "operation": "junior_kx_2down_43_src05",
        "skill_id": "jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_in_class_practice_003_005",
        "source_kind": "thinking",
        "stage": "advanced",
        "assessment_position": None,
    },
    {
        "order": 6,
        "operation": "junior_kx_2down_43_src06",
        "skill_id": "jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_in_class_practice_004_006",
        "source_kind": "in_class_practice",
        "stage": "advanced",
        "assessment_position": None,
    },
    {
        "order": 7,
        "operation": "junior_kx_2down_43_src07",
        "skill_id": "jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_example_003_007",
        "source_kind": "textbook_example",
        "stage": "basic",
        "assessment_position": None,
    },
    {
        "order": 8,
        "operation": "junior_kx_2down_43_src08",
        "skill_id": "jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_in_class_practice_005_008",
        "source_kind": "in_class_practice",
        "stage": "advanced",
        "assessment_position": None,
    },
    {
        "order": 9,
        "operation": "junior_kx_2down_43_src09",
        "skill_id": "jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_in_class_practice_006_009",
        "source_kind": "thinking",
        "stage": "advanced",
        "assessment_position": None,
    },
    {
        "order": 10,
        "operation": "junior_kx_2down_43_src10",
        "skill_id": "jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_in_class_practice_007_010",
        "source_kind": "in_class_practice",
        "stage": "advanced",
        "assessment_position": None,
    },
    {
        "order": 11,
        "operation": "junior_kx_2down_43_src11",
        "skill_id": "jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_in_class_practice_008_011",
        "source_kind": "in_class_practice",
        "stage": "advanced",
        "assessment_position": None,
    },
    {
        "order": 12,
        "operation": "junior_kx_2down_43_src12",
        "skill_id": "jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_in_class_practice_009_012",
        "source_kind": "thinking",
        "stage": "advanced",
        "assessment_position": None,
    },
    {
        "order": 13,
        "operation": "junior_kx_2down_43_src13",
        "skill_id": "jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_example_004_013",
        "source_kind": "textbook_example",
        "stage": "basic",
        "assessment_position": None,
    },
    {
        "order": 14,
        "operation": "junior_kx_2down_43_src14",
        "skill_id": "jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_in_class_practice_010_014",
        "source_kind": "in_class_practice",
        "stage": "advanced",
        "assessment_position": None,
    },
    {
        "order": 15,
        "operation": "junior_kx_2down_43_src15",
        "skill_id": "jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_example_005_015",
        "source_kind": "textbook_example",
        "stage": "basic",
        "assessment_position": None,
    },
    {
        "order": 16,
        "operation": "junior_kx_2down_43_src16",
        "skill_id": "jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_in_class_practice_011_016",
        "source_kind": "in_class_practice",
        "stage": "advanced",
        "assessment_position": None,
    },
    {
        "order": 17,
        "operation": "junior_kx_2down_43_src17",
        "skill_id": "jh_數學2下_PropertiesOfTrapezoids",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_in_class_practice_012_017",
        "source_kind": "in_class_practice",
        "stage": "advanced",
        "assessment_position": None,
    },
    {
        "order": 18,
        "operation": "junior_kx_2down_43_src18",
        "skill_id": "jh_數學2下_PropertiesOfTrapezoids",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_example_006_018",
        "source_kind": "textbook_example",
        "stage": "basic",
        "assessment_position": None,
    },
    {
        "order": 19,
        "operation": "junior_kx_2down_43_src19",
        "skill_id": "jh_數學2下_PropertiesOfTrapezoids",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_in_class_practice_013_019",
        "source_kind": "in_class_practice",
        "stage": "advanced",
        "assessment_position": None,
    },
    {
        "order": 20,
        "operation": "junior_kx_2down_43_src20",
        "skill_id": "jh_數學2下_PropertiesOfTrapezoids",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_in_class_practice_014_020",
        "source_kind": "in_class_practice",
        "stage": "advanced",
        "assessment_position": None,
    },
    {
        "order": 21,
        "operation": "junior_kx_2down_43_src21",
        "skill_id": "jh_數學2下_PropertiesOfTrapezoids",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_example_007_021",
        "source_kind": "textbook_example",
        "stage": "basic",
        "assessment_position": None,
    },
    {
        "order": 22,
        "operation": "junior_kx_2down_43_src22",
        "skill_id": "jh_數學2下_PropertiesOfTrapezoids",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_in_class_practice_015_022",
        "source_kind": "in_class_practice",
        "stage": "advanced",
        "assessment_position": None,
    },
    {
        "order": 23,
        "operation": "junior_kx_2down_43_src23",
        "skill_id": "jh_數學2下_PropertiesOfTrapezoids",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_example_008_023",
        "source_kind": "textbook_example",
        "stage": "basic",
        "assessment_position": None,
    },
    {
        "order": 24,
        "operation": "junior_kx_2down_43_src24",
        "skill_id": "jh_數學2下_PropertiesOfTrapezoids",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_in_class_practice_016_024",
        "source_kind": "in_class_practice",
        "stage": "advanced",
        "assessment_position": None,
    },
    {
        "order": 25,
        "operation": "junior_kx_2down_43_src25",
        "skill_id": "jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_in_class_practice_017_025",
        "source_kind": "concept_check",
        "stage": "basic",
        "assessment_position": None,
    },
    {
        "order": 26,
        "operation": "junior_kx_2down_43_src26",
        "skill_id": "jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_in_class_practice_018_026",
        "source_kind": "concept_check",
        "stage": "basic",
        "assessment_position": None,
    },
    {
        "order": 27,
        "operation": "junior_kx_2down_43_src27",
        "skill_id": "jh_數學2下_PropertiesOfTrapezoids",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_in_class_practice_019_027",
        "source_kind": "concept_check",
        "stage": "basic",
        "assessment_position": None,
    },
    {
        "order": 28,
        "operation": "junior_kx_2down_43_src28",
        "skill_id": "jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_in_class_practice_020_028",
        "source_kind": "concept_check",
        "stage": "basic",
        "assessment_position": None,
    },
    {
        "order": 29,
        "operation": "junior_kx_2down_43_src29",
        "skill_id": "jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_exercise_001_029",
        "source_kind": "section_assessment",
        "stage": "assessment",
        "assessment_position": 1,
    },
    {
        "order": 30,
        "operation": "junior_kx_2down_43_src30",
        "skill_id": "jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_exercise_002_030",
        "source_kind": "section_assessment",
        "stage": "assessment",
        "assessment_position": 2,
    },
    {
        "order": 31,
        "operation": "junior_kx_2down_43_src31",
        "skill_id": "jh_數學2下_PropertiesOfTrapezoids",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_exercise_003_031",
        "source_kind": "section_assessment",
        "stage": "assessment",
        "assessment_position": 3,
    },
    {
        "order": 32,
        "operation": "junior_kx_2down_43_src32",
        "skill_id": "jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_exercise_004_032",
        "source_kind": "section_assessment",
        "stage": "assessment",
        "assessment_position": 4,
    },
    {
        "order": 33,
        "operation": "junior_kx_2down_43_src33",
        "skill_id": "jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_exercise_005_033",
        "source_kind": "section_assessment",
        "stage": "assessment",
        "assessment_position": 5,
    },
    {
        "order": 34,
        "operation": "junior_kx_2down_43_src34",
        "skill_id": "jh_數學2下_PropertiesOfTrapezoids",
        "source_anchor_id": "junior_high_math_jh_2_down_4-3_exercise_006_034",
        "source_kind": "challenge",
        "stage": "assessment",
        "assessment_position": 6,
    },
]

_OP_BY_ORDER: dict[int, dict[str, Any]] = {op["order"]: op for op in _RAW_OPERATIONS}
_OP_BY_NAME: dict[str, dict[str, Any]] = {op["operation"]: op for op in _RAW_OPERATIONS}


# ---------------------------------------------------------------------------
# Individual Generators (order 1 .. 34)
# ---------------------------------------------------------------------------

def _gen_01(seed: int, rng: random.Random) -> dict[str, Any]:
    triples = [
        (3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25),
        (6, 8, 10), (9, 12, 15), (12, 16, 20), (10, 24, 26),
        (15, 20, 25), (9, 40, 41), (12, 35, 37), (16, 30, 34),
    ]
    a, b, c = triples[seed % len(triples)]
    if rng.random() < 0.5:
        a, b = b, a
    half_diag = Fraction(c, 2)

    q = (
        f"如圖，長方形 $ABCD$ 的兩條對角線 $\\overline{{AC}}$、$\\overline{{BD}}$ 相交於 $O$ 點。"
        f"已知 $\\overline{{AB}} = {a}$、$\\overline{{BC}} = {b}$，請分別求出：\n"
        f"(1) 對角線 $\\overline{{AC}}$ 的長度。\n"
        f"(2) 線段 $\\overline{{OB}}$ 的長度。"
    )
    ans = {"part_1": _fmt_frac(c), "part_2": _fmt_frac(half_diag)}
    parts = [
        _part_spec("part_1", "(1) 對角線 AC 長度", "number"),
        _part_spec("part_2", "(2) 線段 OB 長度", "number"),
    ]
    sol = [
        f"因為 $ABCD$ 是長方形，所以 $\\angle ABC = 90^\\circ$。",
        f"在直角三角形 $\\triangle ABC$ 中，由畢氏定理得 $\\overline{{AC}} = \\sqrt{{{a}^2 + {b}^2}} = \\sqrt{{{a*a + b*b}}} = {c}$。",
        f"長方形的兩條對角線等長且互相平分，故 $\\overline{{BD}} = \\overline{{AC}} = {c}$，且 $\\overline{{OB}} = \\frac{{1}}{{2}}\\overline{{BD}} = {_fmt_frac_latex(half_diag)}$。",
    ]

    # Original rectangle diagram
    scale=min(228.0/b,138.0/a)
    rw,rh=b*scale,a*scale
    x0, y0 = (360.0 - rw) / 2.0, (220.0 - rh) / 2.0
    A, B, C, D = (x0, y0), (x0, y0 + rh), (x0 + rw, y0 + rh), (x0 + rw, y0)
    O = (x0 + rw / 2.0, y0 + rh / 2.0)
    svg = _svg_wrap(360, 220, [
        _svg_poly([A, B, C, D], fill="#f8fafc"),
        _svg_line(A[0], A[1], C[0], C[1], "#64748b", 1.6, "5,4"),
        _svg_line(B[0], B[1], D[0], D[1], "#64748b", 1.6, "5,4"),
        _svg_right_angle(B[0], B[1], 0, -1, 1, 0),
        _svg_circle(O[0], O[1], 3.0, fill="#0f172a"),
        _svg_text(A[0] - 12, A[1] - 6, "A", weight="bold"),
        _svg_text(B[0] - 12, B[1] + 15, "B", weight="bold"),
        _svg_text(C[0] + 12, C[1] + 15, "C", weight="bold"),
        _svg_text(D[0] + 12, D[1] - 6, "D", weight="bold"),
        _svg_text(O[0], O[1] - 10, "O", weight="bold"),
        _svg_text(x0 - 20, y0 + rh / 2 + 5, str(a), fill="#0369a1", weight="bold"),
        _svg_text(x0 + rw / 2, y0 + rh + 20, str(b), fill="#0369a1", weight="bold"),
    ])
    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": svg}


def _gen_02(seed: int, rng: random.Random) -> dict[str, Any]:
    triples = [
        (3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25),
        (6, 8, 10), (9, 12, 15), (12, 16, 20), (10, 24, 26),
        (15, 20, 25), (12, 35, 37), (14, 48, 50), (16, 30, 34),
    ]
    a, b, c = triples[seed % len(triples)]
    if rng.random() < 0.5:
        a, b = b, a
    perim = Fraction(b + c)
    area = Fraction(a * b, 4)

    q = (
        f"如圖，長方形 $ABCD$ 的兩條對角線 $\\overline{{AC}}$、$\\overline{{BD}}$ 相交於 $O$ 點。"
        f"已知 $\\overline{{AB}} = {a}$、$\\overline{{BC}} = {b}$，請分別求出：\n"
        f"(1) $\\triangle BOC$ 的周長。\n"
        f"(2) $\\triangle BOC$ 的面積。"
    )
    ans = {"part_1": _fmt_frac(perim), "part_2": _fmt_frac(area)}
    parts = [
        _part_spec("part_1", "(1) △BOC 周長", "number"),
        _part_spec("part_2", "(2) △BOC 面積", "number"),
    ]
    sol = [
        f"在直角三角形 $\\triangle ABC$ 中，$\\overline{{AC}} = \\sqrt{{{a}^2 + {b}^2}} = {c}$。",
        f"因為長方形對角線等長且互相平分，所以 $\\overline{{OB}} = \\overline{{OC}} = \\frac{{{c}}}{{2}}$。",
        f"$\\triangle BOC$ 的周長 $= \\overline{{OB}} + \\overline{{OC}} + \\overline{{BC}} = \\frac{{{c}}}{{2}} + \\frac{{{c}}}{{2}} + {b} = {c + b}$。",
        f"長方形對角線將長方形分成四個面積相等的三角形，故 $\\triangle BOC$ 的面積 $= \\frac{{1}}{{4}} \\times {a} \\times {b} = {_fmt_frac_latex(area)}$。",
    ]

    scale=min(228.0/b,138.0/a)
    rw,rh=b*scale,a*scale
    x0, y0 = (360.0 - rw) / 2.0, (220.0 - rh) / 2.0
    A, B, C, D = (x0, y0), (x0, y0 + rh), (x0 + rw, y0 + rh), (x0 + rw, y0)
    O = (x0 + rw / 2.0, y0 + rh / 2.0)
    svg = _svg_wrap(360, 220, [
        _svg_poly([A, B, C, D], fill="#f8fafc"),
        _svg_poly([O, B, C], fill="#dbeafe", stroke="#2563eb", width=1.8),
        _svg_line(A[0], A[1], C[0], C[1], "#475569", 1.6),
        _svg_line(B[0], B[1], D[0], D[1], "#475569", 1.6),
        _svg_right_angle(B[0], B[1], 0, -1, 1, 0),
        _svg_circle(O[0], O[1], 3.0, fill="#0f172a"),
        _svg_text(A[0] - 12, A[1] - 6, "A", weight="bold"),
        _svg_text(B[0] - 12, B[1] + 15, "B", weight="bold"),
        _svg_text(C[0] + 12, C[1] + 15, "C", weight="bold"),
        _svg_text(D[0] + 12, D[1] - 6, "D", weight="bold"),
        _svg_text(O[0], O[1] - 10, "O", weight="bold"),
        _svg_text(x0 - 20, y0 + rh / 2 + 5, str(a), fill="#0369a1", weight="bold"),
        _svg_text(x0 + rw / 2, y0 + rh + 20, str(b), fill="#0369a1", weight="bold"),
    ])
    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": svg}


def _gen_03(seed: int, rng: random.Random) -> dict[str, Any]:
    r = [4, 5, 6, 7, 8, 9, 10, 12, 14, 15][seed % 10]
    angle_deg = [50, 60, 70, 80, 100, 110, 120][seed % 7]
    correct_opt, options = _place_abc(
        "兩條對角線等長且互相平分的四邊形必為長方形",
        "只要兩條對角線互相垂直，四邊形就必定是長方形",
        "只要兩條對角線長度相等，不需互相平分也必定是長方形",
        seed,
        0,
        rng,
    )
    q = (
        f"如圖，四邊形 $ABCD$ 的兩條對角線 $\\overline{{AC}}$、$\\overline{{BD}}$ 相交於 $O$ 點，"
        f"已知 $\\overline{{OA}} = \\overline{{OB}} = \\overline{{OC}} = \\overline{{OD}} = {r}$。\n"
        f"(1) 四邊形 $ABCD$ 是否必定為長方形？\n"
        f"(2) 請選出最正確的判定理由：\n"
        f"{_format_abc_block(options)}"
    )
    ans = {"part_1": "是", "part_2": correct_opt}
    parts = [
        _part_spec("part_1", "(1) 是否必為長方形", "yes_no"),
        _part_spec("part_2", "(2) 正確判定理由", "A_B_C"),
    ]
    sol = [
        f"由 $\\overline{{OA}} = \\overline{{OB}} = \\overline{{OC}} = \\overline{{OD}} = {r}$，可知兩條對角線等長（皆為 ${2*r}$）且互相平分。",
        "因為對角線互相平分，故 $ABCD$ 先為平行四邊形；又在等腰三角形 $\\triangle OAB, \\triangle OBC$ 中可推得四個內角皆為 $90^\\circ$。",
        f"因此四邊形 $ABCD$ 必為長方形，理由選 ({correct_opt})。",
    ]

    cx, cy, rad = 180.0, 112.0, 82.0
    th = math.radians(angle_deg / 2.0)
    dx, dy = rad * math.cos(th), rad * math.sin(th)
    A = (cx - dx, cy - dy)
    B = (cx - dx, cy + dy)
    C = (cx + dx, cy + dy)
    D = (cx + dx, cy - dy)
    O = (cx, cy)
    svg = _svg_wrap(360, 224, [
        _svg_poly([A, B, C, D], fill="#f8fafc"),
        _svg_line(A[0], A[1], C[0], C[1], "#2563eb", 1.8),
        _svg_line(B[0], B[1], D[0], D[1], "#2563eb", 1.8),
        _svg_tick(O[0], O[1], A[0], A[1], 1),
        _svg_tick(O[0], O[1], B[0], B[1], 1),
        _svg_tick(O[0], O[1], C[0], C[1], 1),
        _svg_tick(O[0], O[1], D[0], D[1], 1),
        _svg_circle(O[0], O[1], 3.0, fill="#0f172a"),
        _svg_text(A[0] - 12, A[1] - 6, "A", weight="bold"),
        _svg_text(B[0] - 12, B[1] + 15, "B", weight="bold"),
        _svg_text(C[0] + 12, C[1] + 15, "C", weight="bold"),
        _svg_text(D[0] + 12, D[1] - 6, "D", weight="bold"),
        _svg_text(O[0], O[1] - 12, "O", weight="bold"),
        _svg_text(92, 24, f"OA={r}", size=13, fill="#0369a1"),
        _svg_text(268, 24, f"OD={r}", size=13, fill="#0369a1"),
    ])
    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": svg}


def _gen_04(seed: int, rng: random.Random) -> dict[str, Any]:
    r = [3, 4, 5, 6, 7, 8, 9, 10][seed % 8]
    angle_deg = [44, 52, 60, 68, 76][seed % 5]
    correct_opt, options = _place_abc(
        "兩對角線皆為此圓的直徑，故對角線等長且互相平分，必為長方形",
        "兩直線交於圓心時，四條邊的長度必定全部相等",
        "任意在圓周上取四個點依序連線，都必定會形成長方形",
        seed,
        1,
        rng,
    )
    q = (
        f"如圖，兩條不平行的直線 $L_1$、$L_2$ 相交於點 $O$。以 $O$ 為圓心、半徑 ${r}$ 畫圓，"
        f"分別交 $L_1$ 於 $A, C$ 兩點，交 $L_2$ 於 $B, D$ 兩點，依序連接成四邊形 $ABCD$。\n"
        f"(1) 四邊形 $ABCD$ 是否必定為長方形？\n"
        f"(2) 請選出最正確的判定理由：\n"
        f"{_format_abc_block(options)}"
    )
    ans = {"part_1": "是", "part_2": correct_opt}
    parts = [
        _part_spec("part_1", "(1) 是否必為長方形", "yes_no"),
        _part_spec("part_2", "(2) 正確判定理由", "A_B_C"),
    ]
    sol = [
        f"因為 $A, B, C, D$ 皆在以 $O$ 為圓心、半徑為 ${r}$ 的圓上，所以 $\\overline{{OA}} = \\overline{{OB}} = \\overline{{OC}} = \\overline{{OD}} = {r}$。",
        f"因此對角線 $\\overline{{AC}}$ 與 $\\overline{{BD}}$ 皆為直徑，長度皆為 ${2*r}$ 且互相平分於圓心 $O$。",
        f"根據「對角線等長且互相平分的四邊形為長方形」，四邊形 $ABCD$ 必為長方形，選 ({correct_opt})。",
    ]

    cx, cy, rad = 180.0, 118.0, 76.0
    th1 = math.radians(20)
    th2 = math.radians(20 + angle_deg)
    A = (cx + rad * math.cos(th1), cy - rad * math.sin(th1))
    C = (cx - rad * math.cos(th1), cy + rad * math.sin(th1))
    B = (cx + rad * math.cos(th2), cy - rad * math.sin(th2))
    D = (cx - rad * math.cos(th2), cy + rad * math.sin(th2))
    ext = 104.0
    L1a = (cx + ext * math.cos(th1), cy - ext * math.sin(th1))
    L1b = (cx - ext * math.cos(th1), cy + ext * math.sin(th1))
    L2a = (cx + ext * math.cos(th2), cy - ext * math.sin(th2))
    L2b = (cx - ext * math.cos(th2), cy + ext * math.sin(th2))
    svg = _svg_wrap(360, 236, [
        _svg_circle(cx, cy, rad, fill="#f8fafc", stroke="#94a3b8", width=1.6, dash="4,3"),
        _svg_line(L1a[0], L1a[1], L1b[0], L1b[1], "#64748b", 1.5),
        _svg_line(L2a[0], L2a[1], L2b[0], L2b[1], "#64748b", 1.5),
        _svg_poly([A, B, C, D], fill="none", stroke="#1d4ed8", width=2.2),
        _svg_circle(cx, cy, 3.0, fill="#0f172a"),
        _svg_text(A[0] + 16, A[1] + 12, "A", weight="bold"),
        _svg_text(B[0] - 15, B[1] - 6, "B", weight="bold"),
        _svg_text(C[0] - 15, C[1] - 4, "C", weight="bold"),
        _svg_text(D[0] - 8, D[1] + 16, "D", weight="bold"),
        _svg_text(cx + 12, cy + 14, "O", weight="bold"),
        _svg_text(L1a[0] + 10, L1a[1], "L1", size=12, fill="#475569"),
        _svg_text(L2a[0] + 12, L2a[1] + 4, "L2", size=12, fill="#475569"),
        _svg_text((cx + A[0]) / 2, (cy + A[1]) / 2 - 8, f"r={r}", size=12, fill="#0369a1"),
    ])
    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": svg}


def _gen_05(seed: int, rng: random.Random) -> dict[str, Any]:
    cases = [
        (4, 12, 6, 10),
        (6, 10, 6, 10),
        (4, 20, 5, 13),
        (6, 18, 5, 13),
        (6, 18, 9, 15),
        (8, 22, 8, 17),
        (10, 20, 8, 17),
        (8, 16, 5, 13),
    ]
    a, b, h, d = cases[seed % len(cases)]
    correct_opt, options = _place_abc(
        "不一定，例如等腰梯形的兩條對角線等長，但未互相平分，因此不是長方形",
        "必定是，因為只有長方形的兩條對角線長度會相等",
        "不一定，因為長方形的兩條對角線原本就不一定等長",
        seed,
        2,
        rng,
    )
    q = (
        f"若一個四邊形的兩條對角線等長（皆為 ${d}$），請參考附圖中上底 ${a}$、下底 ${b}$、高 ${h}$ 的等腰梯形 $ABCD$，回答下列問題：\n"
        f"(1) 僅憑「兩條對角線等長」，是否就能判定四邊形必定為長方形？\n"
        f"(2) 請選出最正確的理由：\n"
        f"{_format_abc_block(options)}"
    )
    ans = {"part_1": "否", "part_2": correct_opt}
    parts = [
        _part_spec("part_1", "(1) 是否必為長方形", "yes_no"),
        _part_spec("part_2", "(2) 正確理由", "A_B_C"),
    ]
    sol = [
        f"在圖中的等腰梯形 $ABCD$ 中，對角線的水平投影為 $\\frac{{{a}+{b}}}{{2}} = {(a+b)//2}$，高為 ${h}$，故兩條對角線長皆為 $\\sqrt{{{(a+b)//2}^2 + {h}^2}} = {d}$。",
        "雖然兩條對角線等長，但它們並未互相平分，且四個內角不是直角，所以等腰梯形不是長方形。",
        f"因此僅有對角線等長不足以判定為長方形，答案為「否」，理由選 ({correct_opt})。",
    ]

    # Draw clear isosceles trapezoid counterexample
    bot_w = 210.0
    top_w = bot_w * (a / b)
    top_w = min(max(top_w, 65.0), 140.0)
    hh = 115.0
    x_bot_l = (360.0 - bot_w) / 2.0
    x_top_l = (360.0 - top_w) / 2.0
    y_top, y_bot = 48.0, 48.0 + hh
    A = (x_top_l, y_top)
    D = (x_top_l + top_w, y_top)
    B = (x_bot_l, y_bot)
    C = (x_bot_l + bot_w, y_bot)
    svg = _svg_wrap(360, 210, [
        _svg_poly([A, B, C, D], fill="#f8fafc"),
        _svg_line(A[0], A[1], C[0], C[1], "#2563eb", 1.8),
        _svg_line(B[0], B[1], D[0], D[1], "#2563eb", 1.8),
        _svg_tick(A[0], A[1], B[0], B[1], 1),
        _svg_tick(D[0], D[1], C[0], C[1], 1),
        _svg_text(A[0] - 10, A[1] - 8, "A", weight="bold"),
        _svg_text(D[0] + 10, D[1] - 8, "D", weight="bold"),
        _svg_text(B[0] - 12, B[1] + 15, "B", weight="bold"),
        _svg_text(C[0] + 12, C[1] + 15, "C", weight="bold"),
        _svg_text(180, y_top - 10, f"上底 {a}", size=13, fill="#0369a1"),
        _svg_text(180, y_bot + 22, f"下底 {b}（AC = BD = {d}）", size=13, fill="#0369a1"),
    ])
    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": svg}


def _gen_06(seed: int, rng: random.Random) -> dict[str, Any]:
    angles = [30, 60, 45]
    alpha = angles[seed % 3]
    other_angle = 90 - alpha
    side = [4, 6, 8, 10, 12, 14, 16, 18][seed % 8]

    if alpha in (30, 60):
        # Half diagonals are side/2 and (side/2)*sqrt(3); full diagonals are side and side*sqrt(3)
        diag_sum = _fmt_sum_with_radical(side, side, 3)
        sol_diag = (
            f"在 $30^\\circ$-$60^\\circ$-$90^\\circ$ 直角三角形 $\\triangle AOB$ 中，兩股長分別為 ${side//2}$ 與 ${side//2}\\sqrt{{3}}$，"
            f"因此兩條對角線長分別為 ${side}$ 與 ${side}\\sqrt{{3}}$，兩者之和為 ${diag_sum}$。"
        )
    else:
        # alpha == 45: both diagonals are side*sqrt(2), sum = 2*side*sqrt(2)
        diag_sum = _fmt_radical(2 * side, 2)
        sol_diag = (
            f"在 $45^\\circ$-$45^\\circ$-$90^\\circ$ 等腰直角三角形 $\\triangle AOB$ 中，兩股長皆為 ${side//2}\\sqrt{{2}}$，"
            f"因此兩條對角線長皆為 ${side}\\sqrt{{2}}$，兩者之和為 ${diag_sum}$。"
        )

    q = (
        f"如圖，菱形 $ABCD$ 的對角線 $\\overline{{AC}}$、$\\overline{{BD}}$ 相交於 $O$ 點。"
        f"已知邊長 $\\overline{{AB}} = {side}$，且 $\\angle BAO = {alpha}^\\circ$，請分別求出：\n"
        f"(1) 直角三角形 $\\triangle AOB$ 中另一個銳角 $\\angle ABO$ 的度數（只填數字）。\n"
        f"(2) 兩條對角線長度之和 $\\overline{{AC}} + \\overline{{BD}}$（請以最簡根式表示）。"
    )
    ans = {"part_1": str(other_angle), "part_2": diag_sum}
    parts = [
        _part_spec("part_1", "(1) ∠ABO 度數", "number"),
        _part_spec("part_2", "(2) 兩條對角線長度之和", "expression"),
    ]
    sol = [
        "因為菱形的對角線互相垂直平分，所以 $\\angle AOB = 90^\\circ$。",
        f"在直角三角形 $\\triangle AOB$ 中，$\\angle ABO = 90^\\circ - {alpha}^\\circ = {other_angle}^\\circ$。",
        sol_diag,
    ]

    cx, cy = 180.0, 114.0
    rad = 95.0
    th = math.radians(alpha)
    rx = rad * math.cos(th)
    ry = rad * math.sin(th)
    A = (cx - rx, cy)
    C = (cx + rx, cy)
    B = (cx, cy + ry)
    D = (cx, cy - ry)
    svg = _svg_wrap(360, 228, [
        _svg_poly([A, B, C, D], fill="#f8fafc"),
        _svg_line(A[0], A[1], C[0], C[1], "#475569", 1.6, "4,3"),
        _svg_line(B[0], B[1], D[0], D[1], "#475569", 1.6, "4,3"),
        _svg_right_angle(cx, cy, -1, 0, 0, 1, 10.0),
        _svg_circle(cx, cy, 3.0, fill="#0f172a"),
        _svg_text(A[0] - 14, A[1] + 5, "A", weight="bold"),
        _svg_text(B[0], B[1] + 17, "B", weight="bold"),
        _svg_text(C[0] + 14, C[1] + 5, "C", weight="bold"),
        _svg_text(D[0], D[1] - 10, "D", weight="bold"),
        _svg_text(cx + 12, cy - 8, "O", weight="bold"),
        _svg_text((A[0] + B[0]) / 2 - 16, (A[1] + B[1]) / 2 + 10, str(side), fill="#0369a1", weight="bold"),
        _svg_text(A[0] + 34, A[1] + 16, f"{alpha}°", size=12, fill="#b45309", weight="bold"),
    ])
    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": svg}


def _gen_07(seed: int, rng: random.Random) -> dict[str, Any]:
    pairs = [(3, 4), (4, 5), (3, 5), (5, 6), (4, 7), (5, 8), (6, 8), (5, 12), (6, 9), (7, 10)]
    p, q_len = pairs[seed % len(pairs)]
    correct_opt, options = _place_abc(
        "兩條對角線互相垂直且互相平分，可由 SAS 全等證得四條邊等長，必為菱形",
        "只要兩條對角線互相平分，四條邊就必定全部相等",
        "只要兩條對角線互相垂直，即使沒有互相平分也必定是菱形",
        seed,
        0,
        rng,
    )
    q = (
        f"如圖，四邊形 $ABCD$ 的兩條對角線 $\\overline{{AC}}$、$\\overline{{BD}}$ 相交於 $O$ 點，"
        f"已知 $\\overline{{AC}} \\perp \\overline{{BD}}$，且 $\\overline{{OA}} = \\overline{{OC}} = {p}$、"
        f"$\\overline{{OB}} = \\overline{{OD}} = {q_len}$。\n"
        f"(1) 四邊形 $ABCD$ 是否必定為菱形？\n"
        f"(2) 請選出最正確的判定理由：\n"
        f"{_format_abc_block(options)}"
    )
    ans = {"part_1": "是", "part_2": correct_opt}
    parts = [
        _part_spec("part_1", "(1) 是否必為菱形", "yes_no"),
        _part_spec("part_2", "(2) 正確判定理由", "A_B_C"),
    ]
    sol = [
        f"因為 $\\overline{{AC}} \\perp \\overline{{BD}}$ 且 $\\overline{{OA}} = \\overline{{OC}} = {p}$、$\\overline{{OB}} = \\overline{{OD}} = {q_len}$，",
        "四個直角三角形 $\\triangle AOB, \\triangle COB, \\triangle COD, \\triangle AOD$ 依 SAS 全等性質皆全等。",
        f"因此四條邊長皆相等，四邊形 $ABCD$ 必為菱形，理由選 ({correct_opt})。",
    ]

    cx, cy = 180.0, 114.0
    scale=min(112.0/p,78.0/q_len)
    rx,ry=p*scale,q_len*scale
    A, C = (cx - rx, cy), (cx + rx, cy)
    B, D = (cx, cy + ry), (cx, cy - ry)
    svg = _svg_wrap(360, 228, [
        _svg_poly([A, B, C, D], fill="#f8fafc"),
        _svg_line(A[0], A[1], C[0], C[1], "#2563eb", 1.8),
        _svg_line(B[0], B[1], D[0], D[1], "#2563eb", 1.8),
        _svg_right_angle(cx, cy, 1, 0, 0, -1, 10.0),
        _svg_tick(cx, cy, A[0], A[1], 1),
        _svg_tick(cx, cy, C[0], C[1], 1),
        _svg_tick(cx, cy, B[0], B[1], 2),
        _svg_tick(cx, cy, D[0], D[1], 2),
        _svg_text(A[0] - 14, A[1] + 5, "A", weight="bold"),
        _svg_text(B[0], B[1] + 17, "B", weight="bold"),
        _svg_text(C[0] + 14, C[1] + 5, "C", weight="bold"),
        _svg_text(D[0], D[1] - 10, "D", weight="bold"),
        _svg_text(cx - 12, cy + 16, "O", weight="bold"),
        _svg_text(cx - rx / 2, cy - 10, str(p), size=13, fill="#0369a1"),
        _svg_text(cx + 16, cy + ry / 2, str(q_len), size=13, fill="#0369a1"),
    ])
    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": svg}


def _gen_08(seed: int, rng: random.Random) -> dict[str, Any]:
    pairs = [(3, 5), (4, 6), (5, 7), (4, 8), (6, 9), (5, 9), (7, 10), (3, 7)]
    p, q_len = pairs[seed % len(pairs)]
    correct_opt, options = _place_abc(
        "對角線交於 Q 且互相垂直平分，四條邊長皆相等，因此必為菱形",
        "因為兩直線互相垂直，所以四個內角必定都是 90°",
        "因為 QA 與 QB 不相等，四邊形對邊不會相等，故不是菱形",
        seed,
        1,
        rng,
    )
    q = (
        f"如圖，兩條互相垂直的直線 $L_1 \\perp L_2$ 相交於 $Q$ 點。在 $L_1$ 兩側分別取 $A, C$ 使 $\\overline{{QA}} = \\overline{{QC}} = {p}$，"
        f"在 $L_2$ 兩側分別取 $B, D$ 使 $\\overline{{QB}} = \\overline{{QD}} = {q_len}$，依序連接成四邊形 $ABCD$。\n"
        f"(1) 四邊形 $ABCD$ 是否必定為菱形？\n"
        f"(2) 請選出最正確的判定理由：\n"
        f"{_format_abc_block(options)}"
    )
    ans = {"part_1": "是", "part_2": correct_opt}
    parts = [
        _part_spec("part_1", "(1) 是否必為菱形", "yes_no"),
        _part_spec("part_2", "(2) 正確判定理由", "A_B_C"),
    ]
    sol = [
        f"由題意可知對角線 $\\overline{{AC}}$ 與 $\\overline{{BD}}$ 互相垂直於 $Q$，且 $\\overline{{QA}} = \\overline{{QC}} = {p}$、$\\overline{{QB}} = \\overline{{QD}} = {q_len}$。",
        f"由畢氏定理，四條邊長皆為 $\\sqrt{{{p}^2 + {q_len}^2}}$，因此四邊等長，必為菱形。",
        f"正確理由選 ({correct_opt})。",
    ]

    cx, cy = 180.0, 114.0
    scale=min(112.0/p,78.0/q_len)
    rx,ry=p*scale,q_len*scale
    A, C = (cx - rx, cy), (cx + rx, cy)
    B, D = (cx, cy + ry), (cx, cy - ry)
    svg = _svg_wrap(360, 228, [
        _svg_line(40, cy, 320, cy, "#94a3b8", 1.4),
        _svg_line(cx, 20, cx, 208, "#94a3b8", 1.4),
        _svg_poly([A, B, C, D], fill="#f8fafc", stroke="#1d4ed8", width=2.2),
        _svg_line(A[0], A[1], C[0], C[1], "#475569", 1.5),
        _svg_line(B[0], B[1], D[0], D[1], "#475569", 1.5),
        _svg_right_angle(cx, cy, 1, 0, 0, -1, 10.0),
        _svg_circle(cx, cy, 3.0, fill="#0f172a"),
        _svg_text(A[0] - 12, A[1] - 8, "A", weight="bold"),
        _svg_text(B[0] + 12, B[1] + 12, "B", weight="bold"),
        _svg_text(C[0] + 12, C[1] - 8, "C", weight="bold"),
        _svg_text(D[0] + 12, D[1] - 6, "D", weight="bold"),
        _svg_text(cx - 12, cy + 16, "Q", weight="bold"),
        _svg_text(328, cy + 4, "L1", size=12, fill="#475569"),
        _svg_text(cx - 16, 18, "L2", size=12, fill="#475569"),
        _svg_text(65, 86, f"QA={p}", size=13, fill="#0369a1"),
        _svg_text(291, 164, f"QB={q_len}", size=13, fill="#0369a1"),
    ])
    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": svg}


def _gen_09(seed: int, rng: random.Random) -> dict[str, Any]:
    cases = [(2, 6, 3), (3, 7, 4), (2, 8, 4), (3, 9, 5), (4, 10, 5), (3, 8, 4), (2, 7, 3)]
    p1, p2, q_len = cases[seed % len(cases)]
    correct_opt, options = _place_abc(
        "不一定，例如圖中的箏形對角線互相垂直，但其中一條對角線未平分另一條，四邊不全等",
        "必定是，因為只有菱形的兩條對角線會互相垂直",
        "不一定，因為菱形的對角線原本就不一定互相垂直",
        seed,
        2,
        rng,
    )
    q = (
        f"如圖，四邊形 $ABCD$ 的兩條對角線 $\\overline{{AC}} \\perp \\overline{{BD}}$ 交於 $O$ 點，"
        f"已知 $\\overline{{OA}} = {p1}$、$\\overline{{OC}} = {p2}$、$\\overline{{OB}} = \\overline{{OD}} = {q_len}$。\n"
        f"(1) 僅憑「兩條對角線互相垂直」，是否就能判定四邊形必定為菱形？\n"
        f"(2) 請選出最正確的理由：\n"
        f"{_format_abc_block(options)}"
    )
    ans = {"part_1": "否", "part_2": correct_opt}
    parts = [
        _part_spec("part_1", "(1) 是否必為菱形", "yes_no"),
        _part_spec("part_2", "(2) 正確理由", "A_B_C"),
    ]
    sol = [
        f"圖中 $\\overline{{OA}} = {p1} \\neq {p2} = \\overline{{OC}}$，對角線 $\\overline{{BD}}$ 沒有平分 $\\overline{{AC}}$。",
        f"計算邊長可得 $\\overline{{AB}} = \\sqrt{{{p1}^2+{q_len}^2}}$，而 $\\overline{{CB}} = \\sqrt{{{p2}^2+{q_len}^2}}$，兩者不相等，故此箏形不是菱形。",
        f"因此僅對角線互相垂直不足以判定為菱形，答案為「否」，理由選 ({correct_opt})。",
    ]

    cx, cy = 180.0, 78.0
    A = (cx, cy - 42.0)
    C = (cx, cy + 112.0)
    B = (cx - 72.0, cy)
    D = (cx + 72.0, cy)
    svg = _svg_wrap(360, 224, [
        _svg_poly([A, B, C, D], fill="#f8fafc"),
        _svg_line(A[0], A[1], C[0], C[1], "#2563eb", 1.8),
        _svg_line(B[0], B[1], D[0], D[1], "#2563eb", 1.8),
        _svg_right_angle(cx, cy, 1, 0, 0, -1, 10.0),
        _svg_text(A[0], A[1] - 10, "A", weight="bold"),
        _svg_text(B[0] - 14, B[1] + 5, "B", weight="bold"),
        _svg_text(C[0], C[1] + 17, "C", weight="bold"),
        _svg_text(D[0] + 14, D[1] + 5, "D", weight="bold"),
        _svg_text(cx - 12, cy + 16, "O", weight="bold"),
        _svg_text(cx + 14, cy - 20, str(p1), size=13, fill="#0369a1"),
        _svg_text(cx + 14, cy + 58, str(p2), size=13, fill="#0369a1"),
        _svg_text(cx - 38, cy - 8, str(q_len), size=13, fill="#0369a1"),
    ])
    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": svg}


def _gen_10(seed: int, rng: random.Random) -> dict[str, Any]:
    # Half sides (u, v); full rectangle dimensions (2u, 2v)
    # Include both Pythagorean triples (integer perimeter) and non-triples (exact radical perimeter)
    uv_list = [
        (3, 4), (2, 3), (5, 12), (3, 5), (4, 5),
        (2, 5), (6, 8), (3, 6), (4, 7), (5, 6),
        (8, 15), (4, 6), (2, 7), (5, 8), (3, 7),
    ]
    u, v = uv_list[seed % len(uv_list)]
    w, h = 2 * u, 2 * v
    if rng.random() < 0.5:
        w, h = h, w
        u, v = v, u
    coeff, rad = _simplify_sqrt(u * u + v * v)
    perim_expr = _fmt_radical(4 * coeff, rad)
    area = Fraction(w * h, 2)

    q = (
        f"如圖，長方形 $ABCD$ 中，已知 $\\overline{{AB}} = {h}$、$\\overline{{BC}} = {w}$，"
        f"依序連接四邊中點 $E, F, G, H$ 形成菱形 $EFGH$。請分別求出：\n"
        f"(1) 菱形 $EFGH$ 的周長（若含根號請以最簡根式表示）。\n"
        f"(2) 菱形 $EFGH$ 的面積。"
    )
    ans = {"part_1": perim_expr, "part_2": _fmt_frac(area)}
    parts = [
        _part_spec("part_1", "(1) 菱形 EFGH 周長", "expression"),
        _part_spec("part_2", "(2) 菱形 EFGH 面積", "number"),
    ]
    side_expr = _fmt_radical(coeff, rad)
    sol = [
        f"因為 $E, F, G, H$ 分別為長方形四邊的中點，所以在角落直角三角形中，兩股長分別為 $\\frac{{{h}}}{{2}} = {v}$ 與 $\\frac{{{w}}}{{2}} = {u}$。",
        f"由畢氏定理，菱形邊長 $= \\sqrt{{{u}^2 + {v}^2}} = \\sqrt{{{u*u+v*v}}} = {side_expr}$，故周長 $= 4 \\times {side_expr} = {perim_expr}$。",
        f"菱形 $EFGH$ 的兩條對角線長分別等於長方形的長與寬（${w}$ 與 ${h}$），故面積 $= \\frac{{1}}{{2}} \\times {w} \\times {h} = {_fmt_frac(area)}$。",
    ]

    rw, rh = 200.0, 126.0
    x0, y0 = (360.0 - rw) / 2.0, (224.0 - rh) / 2.0
    A, B, C, D = (x0, y0), (x0, y0 + rh), (x0 + rw, y0 + rh), (x0 + rw, y0)
    E = (x0, y0 + rh / 2.0)
    F = (x0 + rw / 2.0, y0 + rh)
    G = (x0 + rw, y0 + rh / 2.0)
    H = (x0 + rw / 2.0, y0)
    svg = _svg_wrap(360, 224, [
        _svg_poly([A, B, C, D], fill="#f8fafc"),
        _svg_poly([E, F, G, H], fill="#e0f2fe", stroke="#0284c7", width=2.0),
        _svg_text(A[0] - 12, A[1] - 6, "A", weight="bold"),
        _svg_text(B[0] - 12, B[1] + 15, "B", weight="bold"),
        _svg_text(C[0] + 12, C[1] + 15, "C", weight="bold"),
        _svg_text(D[0] + 12, D[1] - 6, "D", weight="bold"),
        _svg_text(E[0] - 14, E[1] + 5, "E", size=13, fill="#0284c7", weight="bold"),
        _svg_text(F[0], F[1] + 16, "F", size=13, fill="#0284c7", weight="bold"),
        _svg_text(G[0] + 14, G[1] + 5, "G", size=13, fill="#0284c7", weight="bold"),
        _svg_text(H[0], H[1] - 8, "H", size=13, fill="#0284c7", weight="bold"),
        _svg_text(x0 - 34, y0 + rh / 2 + 5, str(h), fill="#0369a1", weight="bold"),
        _svg_text(x0 + rw / 2, y0 + rh + 32, f"BC = {w}", size=13, fill="#0369a1", weight="bold"),
    ])
    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": svg}


def _gen_11(seed: int, rng: random.Random) -> dict[str, Any]:
    k = (seed % 12) + 1
    up_str = _fmt_radical(k, 2)
    low_str = _fmt_radical(k, 5)
    ac_len = 3 * k
    bd_len = 2 * k

    q = (
        f"如圖，箏形 $ABCD$ 中，$\\overline{{AB}} = \\overline{{AD}} = {up_str}$、"
        f"$\\overline{{CB}} = \\overline{{CD}} = {low_str}$，且 $\\angle BAD = 90^\\circ$，"
        f"對角線 $\\overline{{AC}}$ 與 $\\overline{{BD}}$ 相交於 $O$ 點。請分別求出：\n"
        f"(1) $\\angle ABD$ 的度數（只填數字）。\n"
        f"(2) 對角線 $\\overline{{AC}}$ 的長度。\n"
        f"(3) 對角線 $\\overline{{BD}}$ 的長度。"
    )
    ans = {"part_1": "45", "part_2": str(ac_len), "part_3": str(bd_len)}
    parts = [
        _part_spec("part_1", "(1) ∠ABD 度數", "number"),
        _part_spec("part_2", "(2) 對角線 AC 長度", "number"),
        _part_spec("part_3", "(3) 對角線 BD 長度", "number"),
    ]
    sol = [
        f"在 $\\triangle ABD$ 中，因為 $\\overline{{AB}} = \\overline{{AD}} = {up_str}$ 且 $\\angle BAD = 90^\\circ$，所以 $\\triangle ABD$ 是等腰直角三角形，故 $\\angle ABD = 45^\\circ$。",
        f"由畢氏定理得 $\\overline{{BD}} = \\sqrt{{({up_str})^2 + ({up_str})^2}} = \\sqrt{{{4*k*k}}} = {bd_len}$。",
        f"箏形對稱對角線 $\\overline{{AC}}$ 垂直平分 $\\overline{{BD}}$，故 $\\overline{{BO}} = {k}$；又等腰直角三角形斜邊上的高 $\\overline{{AO}} = {k}$。",
        f"在直角三角形 $\\triangle BOC$ 中，$\\overline{{CO}} = \\sqrt{{({low_str})^2 - {k}^2}} = \\sqrt{{{4*k*k}}} = {2*k}$，因此 $\\overline{{AC}} = {k} + {2*k} = {ac_len}$。",
    ]

    cx, cy = 180.0, 82.0
    u = 52.0
    A = (cx, cy - u)
    B = (cx - u, cy)
    D = (cx + u, cy)
    C = (cx, cy + 2 * u)
    svg = _svg_wrap(360, 224, [
        _svg_poly([A, B, C, D], fill="#f8fafc"),
        _svg_line(A[0], A[1], C[0], C[1], "#475569", 1.5, "4,3"),
        _svg_line(B[0], B[1], D[0], D[1], "#475569", 1.5, "4,3"),
        _svg_right_angle(A[0], A[1], B[0] - A[0], B[1] - A[1], D[0] - A[0], D[1] - A[1], 11.0),
        _svg_text(A[0], A[1] - 10, "A", weight="bold"),
        _svg_text(B[0] - 15, B[1] + 5, "B", weight="bold"),
        _svg_text(C[0], C[1] + 17, "C", weight="bold"),
        _svg_text(D[0] + 15, D[1] + 5, "D", weight="bold"),
        _svg_text(cx + 12, cy - 6, "O", weight="bold"),
        _svg_text(cx - u / 2 - 26, cy - u / 2 - 2, f"{k if k > 1 else ''}√2", size=13, fill="#0369a1"),
        _svg_text(cx - u / 2 - 28, cy + u + 6, f"{k if k > 1 else ''}√5", size=13, fill="#0369a1"),
    ])
    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": svg}


def _gen_12(seed: int, rng: random.Random) -> dict[str, Any]:
    pairs = [(4, 7), (5, 9), (6, 10), (3, 8), (5, 11), (6, 12), (4, 9), (7, 12)]
    a, b = pairs[seed % len(pairs)]
    correct_opt, options = _place_abc(
        "不是，箏形是兩組鄰邊分別相等，平行四邊形需要兩組對邊分別相等，定義不同",
        "是，只要有兩組邊長分別相等的四邊形就必定是平行四邊形",
        "不是，因為平行四邊形的對角線必定互相垂直，但箏形不會",
        seed,
        0,
        rng,
    )
    q = (
        f"如圖，箏形 $ABCD$ 中，兩組鄰邊分別相等：$\\overline{{AB}} = \\overline{{AD}} = {a}$、"
        f"$\\overline{{CB}} = \\overline{{CD}} = {b}$。\n"
        f"(1) 一般的箏形（非菱形）是否必定為平行四邊形？\n"
        f"(2) 請選出最正確的理由：\n"
        f"{_format_abc_block(options)}"
    )
    ans = {"part_1": "否", "part_2": correct_opt}
    parts = [
        _part_spec("part_1", "(1) 一般箏形是否必為平行四邊形", "yes_no"),
        _part_spec("part_2", "(2) 正確理由", "A_B_C"),
    ]
    sol = [
        f"平行四邊形必須滿足「兩組對邊分別相等」（即 $\\overline{{AB}} = \\overline{{CD}}$ 且 $\\overline{{AD}} = \\overline{{BC}}$）。",
        f"圖中箏形的對邊長分別為 ${a}$ 與 ${b}$，並不相等，因此一般的箏形不是平行四邊形（只有四邊都相等的菱形才同時是箏形與平行四邊形）。",
        f"答案為「否」，理由選 ({correct_opt})。",
    ]

    cx, cy = 180.0, 82.0
    A, B, C, D = (cx, cy - 48), (cx - 66, cy), (cx, cy + 104), (cx + 66, cy)
    svg = _svg_wrap(360, 218, [
        _svg_poly([A, B, C, D], fill="#f8fafc"),
        _svg_tick(A[0], A[1], B[0], B[1], 1),
        _svg_tick(A[0], A[1], D[0], D[1], 1),
        _svg_tick(C[0], C[1], B[0], B[1], 2),
        _svg_tick(C[0], C[1], D[0], D[1], 2),
        _svg_text(A[0], A[1] - 10, "A", weight="bold"),
        _svg_text(B[0] - 14, B[1] + 5, "B", weight="bold"),
        _svg_text(C[0], C[1] + 17, "C", weight="bold"),
        _svg_text(D[0] + 14, D[1] + 5, "D", weight="bold"),
        _svg_text(cx - 46, cy - 28, str(a), size=13, fill="#0369a1", weight="bold"),
        _svg_text(cx - 48, cy + 60, str(b), size=13, fill="#0369a1", weight="bold"),
    ])
    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": svg}


def _gen_13(seed: int, rng: random.Random) -> dict[str, Any]:
    cases = [(4, 3, 7), (5, 4, 9), (6, 3, 8), (5, 2, 7), (4, 5, 9), (6, 4, 10), (7, 3, 8)]
    r, p, q_len = cases[seed % len(cases)]
    correct_opt, options = _place_abc(
        "BD 是 AC 的垂直平分線，故 BA = BC 且 DA = DC，依定義必為箏形",
        "只要兩條對角線互相垂直，就一定有兩組對邊分別相等",
        "因為兩條對角線長度相等，所以四邊形必為箏形",
        seed,
        1,
        rng,
    )
    q = (
        f"如圖，四邊形 $ABCD$ 中，對角線 $\\overline{{BD}}$ 垂直平分對角線 $\\overline{{AC}}$ 於 $O$ 點，"
        f"已知 $\\overline{{OA}} = \\overline{{OC}} = {r}$、$\\overline{{OB}} = {p}$、$\\overline{{OD}} = {q_len}$。\n"
        f"(1) 四邊形 $ABCD$ 是否必定為箏形？\n"
        f"(2) 請選出最正確的判定理由：\n"
        f"{_format_abc_block(options)}"
    )
    ans = {"part_1": "是", "part_2": correct_opt}
    parts = [
        _part_spec("part_1", "(1) 是否必為箏形", "yes_no"),
        _part_spec("part_2", "(2) 正確判定理由", "A_B_C"),
    ]
    sol = [
        "因為 $\\overline{BD}$ 垂直平分 $\\overline{AC}$，根據中垂線性質，中垂線上任一點到線段兩端點等距。",
        "因此 $\\overline{BA} = \\overline{BC}$ 且 $\\overline{DA} = \\overline{DC}$，四邊形 $ABCD$ 有兩組鄰邊分別相等，必為箏形。",
        f"理由選 ({correct_opt})。",
    ]

    cx, cy = 152.0, 112.0
    B = (cx - 56, cy)
    D = (cx + 126, cy)
    A = (cx, cy - 68)
    C = (cx, cy + 68)
    svg = _svg_wrap(360, 224, [
        _svg_poly([A, B, C, D], fill="#f8fafc"),
        _svg_line(A[0], A[1], C[0], C[1], "#2563eb", 1.8),
        _svg_line(B[0], B[1], D[0], D[1], "#2563eb", 1.8),
        _svg_right_angle(cx, cy, 1, 0, 0, -1, 10.0),
        _svg_tick(cx, cy, A[0], A[1], 1),
        _svg_tick(cx, cy, C[0], C[1], 1),
        _svg_text(A[0], A[1] - 10, "A", weight="bold"),
        _svg_text(B[0] - 14, B[1] + 5, "B", weight="bold"),
        _svg_text(C[0], C[1] + 17, "C", weight="bold"),
        _svg_text(D[0] + 14, D[1] + 5, "D", weight="bold"),
        _svg_text(cx - 12, cy + 16, "O", weight="bold"),
        _svg_text(cx + 14, cy - 34, str(r), size=13, fill="#0369a1"),
        _svg_text(cx - 28, cy - 8, str(p), size=13, fill="#0369a1"),
        _svg_text(cx + 62, cy - 8, str(q_len), size=13, fill="#0369a1"),
    ])
    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": svg}


def _gen_14(seed: int, rng: random.Random) -> dict[str, Any]:
    cases = [(3, 2, 6), (4, 3, 8), (5, 2, 7), (4, 2, 9), (6, 3, 8), (5, 4, 9), (3, 4, 8)]
    r, p, q_len = cases[seed % len(cases)]
    correct_opt, options = _place_abc(
        "直線 L2 垂直平分 AC，故 BA = BC 且 DA = DC，依定義四邊形 ABCD 必為箏形",
        "因為 OB 與 OD 不相等，所以四邊形 ABCD 不可能是箏形",
        "因為 L1 與 L2 互相垂直，所以四邊形 ABCD 必定是長方形",
        seed,
        2,
        rng,
    )
    q = (
        f"如圖，兩條互相垂直的直線 $L_1 \\perp L_2$ 相交於 $O$ 點。在 $L_1$ 兩側取 $A, C$ 使 $\\overline{{OA}} = \\overline{{OC}} = {r}$；"
        f"在 $L_2$ 兩側取 $B, D$ 使 $\\overline{{OB}} = {p}$、$\\overline{{OD}} = {q_len}$，依序連接成四邊形 $ABCD$。\n"
        f"(1) 四邊形 $ABCD$ 是否必定為箏形？\n"
        f"(2) 請選出最正確的判定理由：\n"
        f"{_format_abc_block(options)}"
    )
    ans = {"part_1": "是", "part_2": correct_opt}
    parts = [
        _part_spec("part_1", "(1) 是否必為箏形", "yes_no"),
        _part_spec("part_2", "(2) 正確判定理由", "A_B_C"),
    ]
    sol = [
        f"因為 $L_1 \\perp L_2$ 且 $\\overline{{OA}} = \\overline{{OC}} = {r}$，所以直線 $L_2$ 是線段 $\\overline{{AC}}$ 的垂直平分線。",
        "中垂線上任意一點到 $A, C$ 等距，故 $\\overline{BA} = \\overline{BC}$ 且 $\\overline{DA} = \\overline{DC}$，四邊形 $ABCD$ 必為箏形。",
        f"理由選 ({correct_opt})。",
    ]

    scale=min(98.0/r,152.0/(p+q_len))
    cx,cy=180.0,36.0+p*scale
    A,C=(cx-r*scale,cy),(cx+r*scale,cy)
    B,D=(cx,cy-p*scale),(cx,cy+q_len*scale)
    svg = _svg_wrap(360, 224, [
        _svg_line(40, cy, 320, cy, "#94a3b8", 1.4),
        _svg_line(cx, 18, cx, 206, "#94a3b8", 1.4),
        _svg_poly([A, B, C, D], fill="#f8fafc", stroke="#1d4ed8", width=2.2),
        _svg_line(A[0], A[1], C[0], C[1], "#475569", 1.5),
        _svg_line(B[0], B[1], D[0], D[1], "#475569", 1.5),
        _svg_right_angle(cx, cy, 1, 0, 0, -1, 10.0),
        _svg_tick(cx, cy, A[0], A[1], 1),
        _svg_tick(cx, cy, C[0], C[1], 1),
        _svg_text(A[0] - 12, A[1] - 8, "A", weight="bold"),
        _svg_text(B[0] + 12, B[1] - 4, "B", weight="bold"),
        _svg_text(C[0] + 12, C[1] - 8, "C", weight="bold"),
        _svg_text(D[0] + 12, D[1] + 12, "D", weight="bold"),
        _svg_text(cx - 12, cy + 16, "O", weight="bold"),
        _svg_text(328, cy + 4, "L1", size=12, fill="#475569"),
        _svg_text(cx - 20, 20, "L2", size=12, fill="#475569"),
        _svg_text(65, cy-25, f"OA={r}", size=13, fill="#0369a1"),
        _svg_text(291, 46, f"OB={p}", size=13, fill="#0369a1"),
        _svg_text(291, 160, f"OD={q_len}", size=13, fill="#0369a1"),
    ])
    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": svg}


def _gen_15(seed: int, rng: random.Random) -> dict[str, Any]:
    d = [3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18][seed % 16]
    perim_expr = _fmt_radical(2 * d, 2)
    area = Fraction(d * d, 2)

    q = (
        f"如圖，正方形 $ABCD$ 的對角線 $\\overline{{AC}} = {d}$。請分別求出：\n"
        f"(1) 正方形 $ABCD$ 的周長（請以最簡根式表示）。\n"
        f"(2) 正方形 $ABCD$ 的面積。"
    )
    ans = {"part_1": perim_expr, "part_2": _fmt_frac(area)}
    parts = [
        _part_spec("part_1", "(1) 正方形周長", "expression"),
        _part_spec("part_2", "(2) 正方形面積", "number"),
    ]
    sol = [
        f"設正方形邊長為 $s$，由畢氏定理 $s^2 + s^2 = {d}^2$，得 $s = \\frac{{{d}}}{{\\sqrt{{2}}}} = \\frac{{{d}\\sqrt{{2}}}}{{2}}$。",
        f"正方形周長 $= 4s = 4 \\times \\frac{{{d}\\sqrt{{2}}}}{{2}} = {perim_expr}$。",
        f"正方形的對角線互相垂直且等長，故面積 $= \\frac{{1}}{{2}} \\times {d} \\times {d} = {_fmt_frac_latex(area)}$。",
    ]

    side_px = 136.0
    x0, y0 = (360.0 - side_px) / 2.0, (220.0 - side_px) / 2.0
    A, B, C, D = (x0, y0), (x0, y0 + side_px), (x0 + side_px, y0 + side_px), (x0 + side_px, y0)
    svg = _svg_wrap(360, 220, [
        _svg_poly([A, B, C, D], fill="#f8fafc"),
        _svg_line(A[0], A[1], C[0], C[1], "#2563eb", 1.8, "5,3"),
        _svg_right_angle(B[0], B[1], 0, -1, 1, 0),
        _svg_tick(A[0], A[1], B[0], B[1], 1),
        _svg_tick(B[0], B[1], C[0], C[1], 1),
        _svg_tick(C[0], C[1], D[0], D[1], 1),
        _svg_tick(D[0], D[1], A[0], A[1], 1),
        _svg_text(A[0] - 12, A[1] - 6, "A", weight="bold"),
        _svg_text(B[0] - 12, B[1] + 15, "B", weight="bold"),
        _svg_text(C[0] + 12, C[1] + 15, "C", weight="bold"),
        _svg_text(D[0] + 12, D[1] - 6, "D", weight="bold"),
        _svg_text(180 + 16, 110 - 10, str(d), fill="#0369a1", weight="bold"),
    ])
    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": svg}


def _gen_16(seed: int, rng: random.Random) -> dict[str, Any]:
    mx = rng.randint(-3, 3)
    my = rng.randint(-3, 3)
    r = [2, 3, 4, 5][seed % 4]
    horizontal = (seed % 2 == 0)

    if horizontal:
        ax, ay = mx - r, my
        cx, cy = mx + r, my
        other_pts = sorted([(mx, my - r), (mx, my + r)])
    else:
        ax, ay = mx, my - r
        cx, cy = mx, my + r
        other_pts = sorted([(mx - r, my), (mx + r, my)])

    p1, p2 = other_pts[0], other_pts[1]
    q = (
        f"在直角坐標平面上，正方形 $ABCD$ 的一組對頂點為 $A({ax}, {ay})$ 與 $C({cx}, {cy})$。"
        f"請利用正方形對角線的性質，求出另外兩個頂點的坐標，並依「先比 $x$ 坐標由小到大；若 $x$ 坐標相同，再比 $y$ 坐標由小到大」的順序填答：\n"
        f"(1) 第 1 個頂點的 $x$ 坐標。\n"
        f"(2) 第 1 個頂點的 $y$ 坐標。\n"
        f"(3) 第 2 個頂點的 $x$ 坐標。\n"
        f"(4) 第 2 個頂點的 $y$ 坐標。"
    )
    ans = {
        "part_1": str(p1[0]),
        "part_2": str(p1[1]),
        "part_3": str(p2[0]),
        "part_4": str(p2[1]),
    }
    parts = [
        _part_spec("part_1", "(1) 第 1 頂點 x 坐標", "number"),
        _part_spec("part_2", "(2) 第 1 頂點 y 坐標", "number"),
        _part_spec("part_3", "(3) 第 2 頂點 x 坐標", "number"),
        _part_spec("part_4", "(4) 第 2 頂點 y 坐標", "number"),
    ]
    dir_text = "水平線段" if horizontal else "鉛直線段"
    perp_text = "鉛直方向上下" if horizontal else "水平方向左右"
    sol = [
        f"正方形的對角線互相平分，故中心點 $M$ 為 $\\overline{{AC}}$ 的中點：$M\\left(\\frac{{{ax}+({cx})}}{{2}}, \\frac{{{ay}+({cy})}}{{2}}\\right) = ({mx}, {my})$。",
        f"對角線 $\\overline{{AC}}$ 為{dir_text}，半對角線長為 ${r}$。",
        f"因為正方形的兩條對角線等長且互相垂直，從中心點 $M({mx}, {my})$ 沿{perp_text}各移動 ${r}$ 單位，可得另兩頂點為 $({p1[0]}, {p1[1]})$ 與 $({p2[0]}, {p2[1]})$。",
        f"依序比較 $x$、$y$ 坐標由小到大排列，第 1 個頂點為 $({p1[0]}, {p1[1]})$，第 2 個頂點為 $({p2[0]}, {p2[1]})$。",
    ]

    # Coordinate plane SVG showing only A, C and midpoint M (without revealing answer points)
    ox, oy = 180.0, 118.0
    scale = 11.0
    svg_elems = [
        _svg_line(30, oy, 330, oy, "#94a3b8", 1.3),
        _svg_line(ox, 20, ox, 216, "#94a3b8", 1.3),
        _svg_text(336, oy + 4, "x", size=12, fill="#475569"),
        _svg_text(ox + 10, 24, "y", size=12, fill="#475569"),
        _svg_text(ox - 10, oy + 14, "O", size=11, fill="#64748b"),
    ]
    pax, pay = ox + ax * scale, oy - ay * scale
    pcx, pcy = ox + cx * scale, oy - cy * scale
    svg_elems.extend([
        _svg_line(pax, pay, pcx, pcy, "#2563eb", 2.0, "4,3"),
        _svg_circle(pax, pay, 4.0, fill="#dc2626"),
        _svg_circle(pcx, pcy, 4.0, fill="#dc2626"),
        _svg_text(pax-12 if horizontal else pax+12,pay-10,f"A({ax},{ay})",size=12,fill="#dc2626",anchor="end" if horizontal else "start",weight="bold"),
        _svg_text(pcx+12,pcy+16,f"C({cx},{cy})",size=12,fill="#dc2626",anchor="start",weight="bold"),
    ])
    svg = _svg_wrap(360, 236, svg_elems)
    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": svg}


def _gen_17(seed: int, rng: random.Random) -> dict[str, Any]:
    pairs = [
        (4, 12), (6, 14), (5, 13), (4, 14), (6, 16),
        (5, 11), (8, 16), (7, 15), (4, 10), (6, 18),
        (8, 20), (5, 15), (7, 17), (9, 17), (6, 12),
    ]
    a, b = pairs[seed % len(pairs)]
    ef = Fraction(3 * a + b, 4)
    gh = Fraction(a + b, 2)
    ij = Fraction(a + 3 * b, 4)

    q = (
        f"如圖，梯形 $ABCD$ 中，$\\overline{{AD}} \\parallel \\overline{{BC}}$，"
        f"兩腰 $\\overline{{AB}}$、$\\overline{{CD}}$ 均被分成 $4$ 等分，等分點由上而下依序為 $E, G, I$ 與 $F, H, J$。"
        f"已知上底 $\\overline{{AD}} = {a}$、下底 $\\overline{{BC}} = {b}$，請由上而下依序求出三條平行截線的長度：\n"
        f"(1) $\\overline{{EF}}$ 的長度。\n"
        f"(2) $\\overline{{GH}}$ 的長度。\n"
        f"(3) $\\overline{{IJ}}$ 的長度。"
    )
    ans = {"part_1": _fmt_frac(ef), "part_2": _fmt_frac(gh), "part_3": _fmt_frac(ij)}
    parts = [
        _part_spec("part_1", "(1) 線段 EF 長度", "number"),
        _part_spec("part_2", "(2) 線段 GH 長度", "number"),
        _part_spec("part_3", "(3) 線段 IJ 長度", "number"),
    ]
    sol = [
        f"先求梯形 $ABCD$ 的兩腰中點連線 $\\overline{{GH}} = \\frac{{{a} + {b}}}{{2}} = {_fmt_frac_latex(gh)}$。",
        f"$\\overline{{EF}}$ 是梯形 $AGHD$ 的兩腰中點連線，故 $\\overline{{EF}} = \\frac{{{a} + {_fmt_frac_latex(gh)}}}{{2}} = {_fmt_frac_latex(ef)}$。",
        f"$\\overline{{IJ}}$ 是梯形 $GBCH$ 的兩腰中點連線，故 $\\overline{{IJ}} = \\frac{{{_fmt_frac_latex(gh)} + {b}}}{{2}} = {_fmt_frac_latex(ij)}$。",
    ]

    A, D = (120.0, 36.0), (240.0, 36.0)
    B, C = (64.0, 188.0), (296.0, 188.0)
    elems = [_svg_poly([A, B, C, D], fill="#f8fafc")]
    labels_l = ["E", "G", "I"]
    labels_r = ["F", "H", "J"]
    for idx, t in enumerate([0.25, 0.5, 0.75]):
        lx = A[0] + (B[0] - A[0]) * t
        ly = A[1] + (B[1] - A[1]) * t
        rx = D[0] + (C[0] - D[0]) * t
        ry = D[1] + (C[1] - D[1]) * t
        elems.append(_svg_line(lx, ly, rx, ry, "#0284c7", 1.7, "5,3"))
        elems.append(_svg_text(lx - 14, ly + 4, labels_l[idx], size=13, fill="#0284c7", weight="bold"))
        elems.append(_svg_text(rx + 14, ry + 4, labels_r[idx], size=13, fill="#0284c7", weight="bold"))
    elems.extend([
        _svg_text(A[0] - 12, A[1] - 6, "A", weight="bold"),
        _svg_text(D[0] + 12, D[1] - 6, "D", weight="bold"),
        _svg_text(B[0] - 12, B[1] + 14, "B", weight="bold"),
        _svg_text(C[0] + 12, C[1] + 14, "C", weight="bold"),
        _svg_text(180, A[1] - 10, str(a), fill="#0369a1", weight="bold"),
        _svg_text(180, B[1] + 20, str(b), fill="#0369a1", weight="bold"),
    ])
    svg = _svg_wrap(360, 224, elems)
    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": svg}


def _gen_18(seed: int, rng: random.Random) -> dict[str, Any]:
    cases = [
        (5, 8, 6), (6, 10, 7), (4, 9, 8), (7, 11, 6),
        (8, 12, 5), (5, 10, 9), (6, 9, 8), (9, 13, 6),
        (4, 7, 10), (7, 12, 8), (5, 9, 7), (8, 13, 6),
    ]
    a, m, h = cases[seed % len(cases)]
    b = 2 * m - a
    area = Fraction(m * h)

    q = (
        f"如圖，梯形 $ABCD$ 中，$\\overline{{AD}} \\parallel \\overline{{BC}}$，"
        f"已知上底 $\\overline{{AD}} = {a}$、兩腰中點連線 $\\overline{{EF}} = {m}$、高為 ${h}$。請分別求出：\n"
        f"(1) 下底 $\\overline{{BC}}$ 的長度。\n"
        f"(2) 梯形 $ABCD$ 的面積。"
    )
    ans = {"part_1": str(b), "part_2": _fmt_frac(area)}
    parts = [
        _part_spec("part_1", "(1) 下底 BC 長度", "number"),
        _part_spec("part_2", "(2) 梯形面積", "number"),
    ]
    sol = [
        f"因為兩腰中點連線長等於上底與下底之和的一半，所以 $\\frac{{{a} + \\overline{{BC}}}}{{2}} = {m}$，解得 $\\overline{{BC}} = 2 \\times {m} - {a} = {b}$。",
        f"梯形面積 $= \\text{{中線長}} \\times \\text{{高}} = {m} \\times {h} = {m * h}$。",
    ]

    A, D = (120.0, 44.0), (232.0, 44.0)
    B, C = (68.0, 176.0), (296.0, 176.0)
    E = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
    F = ((D[0] + C[0]) / 2, (D[1] + C[1]) / 2)
    H = (A[0], B[1])
    svg = _svg_wrap(360, 214, [
        _svg_poly([A, B, C, D], fill="#f8fafc"),
        _svg_line(E[0], E[1], F[0], F[1], "#0284c7", 2.0),
        _svg_line(A[0], A[1], H[0], H[1], "#dc2626", 1.6, "4,3"),
        _svg_right_angle(H[0], H[1], 0, -1, 1, 0, 10.0),
        _svg_text(A[0] - 10, A[1] - 8, "A", weight="bold"),
        _svg_text(D[0] + 10, D[1] - 8, "D", weight="bold"),
        _svg_text(B[0] - 12, B[1] + 14, "B", weight="bold"),
        _svg_text(C[0] + 12, C[1] + 14, "C", weight="bold"),
        _svg_text(E[0] - 14, E[1] + 4, "E", size=13, fill="#0284c7", weight="bold"),
        _svg_text(F[0] + 14, F[1] + 4, "F", size=13, fill="#0284c7", weight="bold"),
        _svg_text(176, A[1] - 10, str(a), fill="#0369a1", weight="bold"),
        _svg_text(182, E[1] - 8, f"EF = {m}", size=13, fill="#0284c7", weight="bold"),
        _svg_text(H[0] + 16, (A[1] + H[1]) / 2 + 18, f"高 {h}", size=12, fill="#dc2626"),
    ])
    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": svg}


def _gen_19(seed: int, rng: random.Random) -> dict[str, Any]:
    m_vals = [Fraction(7), Fraction(15, 2), Fraction(9), Fraction(19, 2), Fraction(11), Fraction(25, 2), Fraction(13), Fraction(17, 2)]
    h_vals = [6, 5, 8, 7, 10, 9, 4, 11]
    m = m_vals[seed % len(m_vals)]
    h = h_vals[(seed * 3 + 1) % len(h_vals)]
    area = m * h

    q = (
        f"如圖，已知梯形 $ABCD$ 的兩腰中點連線長為 ${_fmt_frac_latex(m)}$，高為 ${h}$，"
        f"求此梯形的面積。"
    )
    ans = {"part_1": _fmt_frac(area)}
    parts = [_part_spec("part_1", "梯形面積", "number")]
    sol = [
        "梯形面積 $= \\frac{\\text{上底}+\\text{下底}}{2} \\times \\text{高} = \\text{兩腰中點連線長} \\times \\text{高}$。",
        f"因此面積 $= {_fmt_frac_latex(m)} \\times {h} = {_fmt_frac_latex(area)}$。",
    ]

    A, D = (122.0, 44.0), (236.0, 44.0)
    B, C = (70.0, 174.0), (294.0, 174.0)
    E = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
    F = ((D[0] + C[0]) / 2, (D[1] + C[1]) / 2)
    H = (A[0], B[1])
    svg = _svg_wrap(360, 210, [
        _svg_poly([A, B, C, D], fill="#f8fafc"),
        _svg_line(E[0], E[1], F[0], F[1], "#0284c7", 2.0),
        _svg_line(A[0], A[1], H[0], H[1], "#dc2626", 1.6, "4,3"),
        _svg_right_angle(H[0], H[1], 0, -1, 1, 0, 10.0),
        _svg_text(A[0] - 10, A[1] - 8, "A", weight="bold"),
        _svg_text(D[0] + 10, D[1] - 8, "D", weight="bold"),
        _svg_text(B[0] - 12, B[1] + 14, "B", weight="bold"),
        _svg_text(C[0] + 12, C[1] + 14, "C", weight="bold"),
        _svg_text(182, E[1] - 8, f"中線 {_fmt_frac(m)}", size=13, fill="#0284c7", weight="bold"),
        _svg_text(H[0] + 16, (A[1] + H[1]) / 2 + 18, f"高 {h}", size=12, fill="#dc2626"),
    ])
    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": svg}


def _gen_20(seed: int, rng: random.Random) -> dict[str, Any]:
    sums = [196, 200, 204, 210, 216, 220, 224, 230, 236, 240, 246, 250, 260, 270]
    s = sums[seed % len(sums)]
    ang_a = s // 2
    ang_b = 180 - ang_a

    q = (
        f"如圖，等腰梯形 $ABCD$ 中，$\\overline{{AD}} \\parallel \\overline{{BC}}$ 且 $\\overline{{AB}} = \\overline{{CD}}$。"
        f"已知 $\\angle A + \\angle D = {s}^\\circ$，求底角 $\\angle B$ 的度數（只填數字）。"
    )
    ans = {"part_1": str(ang_b)}
    parts = [_part_spec("part_1", "∠B 度數", "number")]
    sol = [
        f"等腰梯形的同一底上的兩個內角相等，故 $\\angle A = \\angle D = \\frac{{{s}^\\circ}}{{2}} = {ang_a}^\\circ$。",
        f"因為 $\\overline{{AD}} \\parallel \\overline{{BC}}$，同側內角互補，所以 $\\angle B = 180^\\circ - {ang_a}^\\circ = {ang_b}^\\circ$。",
    ]

    dx=105.0/math.tan(math.radians(ang_b))
    B,C=(50.0,170.0),(310.0,170.0)
    A,D=(B[0]+dx,65.0),(C[0]-dx,65.0)
    svg = _svg_wrap(360, 206, [
        _svg_poly([A, B, C, D], fill="#f8fafc"),
        _svg_tick(A[0], A[1], B[0], B[1], 1),
        _svg_tick(D[0], D[1], C[0], C[1], 1),
        _svg_parallel_arrow(A[0], A[1], D[0], D[1]),
        _svg_parallel_arrow(B[0], B[1], C[0], C[1]),
        _svg_text(A[0] - 10, A[1] - 8, "A", weight="bold"),
        _svg_text(D[0] + 10, D[1] - 8, "D", weight="bold"),
        _svg_text(B[0] - 12, B[1] + 15, "B", weight="bold"),
        _svg_text(C[0] + 12, C[1] + 15, "C", weight="bold"),
        _svg_text(180, 194, f"∠A + ∠D = {s}°", size=13, fill="#0369a1"),
    ])
    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": svg}


def _gen_21(seed: int, rng: random.Random) -> dict[str, Any]:
    # (a, b, h, diag) where ((a+b)/2)^2 + h^2 == diag^2
    cases = [
        (4, 12, 6, 10),
        (6, 10, 6, 10),
        (4, 20, 5, 13),
        (8, 16, 5, 13),
        (6, 18, 9, 15),
        (8, 22, 8, 17),
        (10, 20, 8, 17),
        (10, 22, 12, 20),
        (6, 12, 12, 15),
        (4, 6, 12, 13),
        (14, 34, 7, 25),
        (12, 28, 15, 25),
    ]
    a, b, h, diag = cases[seed % len(cases)]
    run = (a + b) // 2

    q = (
        f"如圖，等腰梯形 $ABCD$ 中，$\\overline{{AD}} \\parallel \\overline{{BC}}$ 且 $\\overline{{AB}} = \\overline{{CD}}$。"
        f"已知上底 $\\overline{{AD}} = {a}$、下底 $\\overline{{BC}} = {b}$、高 $\\overline{{AE}} = {h}$，"
        f"求對角線 $\\overline{{AC}}$ 的長度。"
    )
    ans = {"part_1": str(diag)}
    parts = [_part_spec("part_1", "對角線 AC 長度", "number")]
    sol = [
        f"作高 $\\overline{{AE}} \\perp \\overline{{BC}}$，等腰梯形對稱性可得 $\\overline{{BE}} = \\frac{{{b}-{a}}}{{2}} = {(b-a)//2}$。",
        f"因此 $\\overline{{EC}} = {b} - {(b-a)//2} = {run}$（亦可直接記為 $\\frac{{\\text{{上底}}+\\text{{下底}}}}{{2}} = {run}$）。",
        f"在直角三角形 $\\triangle AEC$ 中，由畢氏定理得 $\\overline{{AC}} = \\sqrt{{{run}^2 + {h}^2}} = \\sqrt{{{run*run + h*h}}} = {diag}$。",
    ]

    A, D = (116.0, 44.0), (244.0, 44.0)
    B, C = (64.0, 172.0), (296.0, 172.0)
    E = (A[0], B[1])
    svg = _svg_wrap(360, 212, [
        _svg_poly([A, B, C, D], fill="#f8fafc"),
        _svg_line(A[0], A[1], E[0], E[1], "#dc2626", 1.6, "4,3"),
        _svg_line(A[0], A[1], C[0], C[1], "#2563eb", 1.8, "5,3"),
        _svg_right_angle(E[0], E[1], 0, -1, 1, 0, 10.0),
        _svg_tick(A[0], A[1], B[0], B[1], 1),
        _svg_tick(D[0], D[1], C[0], C[1], 1),
        _svg_text(A[0] - 10, A[1] - 8, "A", weight="bold"),
        _svg_text(D[0] + 10, D[1] - 8, "D", weight="bold"),
        _svg_text(B[0] - 12, B[1] + 14, "B", weight="bold"),
        _svg_text(C[0] + 12, C[1] + 14, "C", weight="bold"),
        _svg_text(E[0], E[1] + 15, "E", size=13, fill="#dc2626", weight="bold"),
        _svg_text(180, A[1] - 10, str(a), fill="#0369a1", weight="bold"),
        _svg_text(180, B[1] + 28, f"BC = {b}", size=13, fill="#0369a1", weight="bold"),
        _svg_text(E[0] + 9, (A[1] + E[1]) / 2 + 4, f"AE={h}", size=12, fill="#dc2626", anchor="start", weight="bold"),
    ])
    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": svg}


def _gen_22(seed: int, rng: random.Random) -> dict[str, Any]:
    # (a, b) same parity, a < b, r=(a+b)/2, h=(b-a)/2, r^2+h^2 non-square
    pairs = [
        (2, 6), (4, 8), (2, 8), (4, 10), (6, 10),
        (6, 12), (4, 12), (8, 14), (6, 14), (8, 12),
        (10, 14), (4, 14), (2, 10), (8, 16), (6, 16),
    ]
    a, b = pairs[seed % len(pairs)]
    r = (a + b) // 2
    h = (b - a) // 2
    coeff, rad = _simplify_sqrt(r * r + h * h)
    diag_expr = _fmt_radical(coeff, rad)

    q = (
        f"如圖，等腰梯形 $ABCD$ 中，$\\overline{{AD}} \\parallel \\overline{{BC}}$ 且 $\\overline{{AB}} = \\overline{{CD}}$。"
        f"已知上底 $\\overline{{AD}} = {a}$、下底 $\\overline{{BC}} = {b}$，且底角 $\\angle B = 45^\\circ$，"
        f"求對角線 $\\overline{{AC}}$ 的長度（請以最簡根式表示）。"
    )
    ans = {"part_1": diag_expr}
    parts = [_part_spec("part_1", "對角線 AC 長度", "expression")]
    sol = [
        f"作高 $\\overline{{AE}} \\perp \\overline{{BC}}$，則 $\\overline{{BE}} = \\frac{{{b} - {a}}}{{2}} = {h}$。",
        f"因為 $\\angle B = 45^\\circ$，所以 $\\triangle ABE$ 為等腰直角三角形，高 $\\overline{{AE}} = \\overline{{BE}} = {h}$。",
        f"又 $\\overline{{EC}} = {b} - {h} = {r}$，在直角三角形 $\\triangle AEC$ 中，$\\overline{{AC}} = \\sqrt{{{r}^2 + {h}^2}} = \\sqrt{{{r*r + h*h}}} = {diag_expr}$。",
    ]

    scale=min(244.0/b,104.0/h)
    A,D=(180-a*scale/2,164-h*scale),(180+a*scale/2,164-h*scale)
    B,C=(180-b*scale/2,164.0),(180+b*scale/2,164.0)
    svg = _svg_wrap(360, 206, [
        _svg_poly([A, B, C, D], fill="#f8fafc"),
        _svg_line(A[0], A[1], C[0], C[1], "#2563eb", 1.8, "5,3"),
        _svg_tick(A[0], A[1], B[0], B[1], 1),
        _svg_tick(D[0], D[1], C[0], C[1], 1),
        _svg_text(A[0] - 10, A[1] - 8, "A", weight="bold"),
        _svg_text(D[0] + 10, D[1] - 8, "D", weight="bold"),
        _svg_text(B[0] - 12, B[1] + 15, "B", weight="bold"),
        _svg_text(C[0] + 12, C[1] + 15, "C", weight="bold"),
        _svg_text(180, A[1] - 10, str(a), fill="#0369a1", weight="bold"),
        _svg_text(180, B[1] + 22, str(b), fill="#0369a1", weight="bold"),
        _svg_text(B[0] + 30, B[1] - 8, "45°", size=12, fill="#b45309", weight="bold"),
    ])
    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": svg}


def _gen_23(seed: int, rng: random.Random) -> dict[str, Any]:
    beta = [55, 60, 65, 68, 70, 72, 75, 80][seed % 8]
    correct_opt, options = _place_abc(
        "梯形恰有一組對邊平行，當兩底角相等時，作高（或作平行線）可證得兩腰等長，必為等腰梯形",
        "兩底角相等代表四邊形必有兩組對邊平行，因此是平行四邊形",
        "所有梯形的底角本來就一定相等，無須額外條件皆為等腰梯形",
        seed,
        0,
        rng,
    )
    q = (
        f"如圖，四邊形 $ABCD$ 為梯形（僅 $\\overline{{AD}} \\parallel \\overline{{BC}}$ 且 $\\overline{{AD}} < \\overline{{BC}}$），"
        f"已知兩底角 $\\angle B = \\angle C = {beta}^\\circ$。\n"
        f"(1) 梯形 $ABCD$ 是否必定為等腰梯形？\n"
        f"(2) 請選出最正確的判定理由：\n"
        f"{_format_abc_block(options)}"
    )
    ans = {"part_1": "是", "part_2": correct_opt}
    parts = [
        _part_spec("part_1", "(1) 是否必為等腰梯形", "yes_no"),
        _part_spec("part_2", "(2) 正確判定理由", "A_B_C"),
    ]
    sol = [
        "過 $A, D$ 分別作 $\\overline{AE} \\perp \\overline{BC}$、$\\overline{DF} \\perp \\overline{BC}$，因為 $\\overline{AD} \\parallel \\overline{BC}$，兩高相等（$\\overline{AE} = \\overline{DF}$）。",
        f"又 $\\angle B = \\angle C = {beta}^\\circ$ 且 $\\angle AEB = \\angle DFC = 90^\\circ$，故 $\\triangle ABE \\cong \\triangle DCF$（AAS），得 $\\overline{{AB}} = \\overline{{DC}}$。",
        f"因此梯形 $ABCD$ 必為等腰梯形，理由選 ({correct_opt})。",
    ]

    A, D = (120.0, 48.0), (240.0, 48.0)
    B, C = (70.0, 168.0), (290.0, 168.0)
    svg = _svg_wrap(360, 206, [
        _svg_poly([A, B, C, D], fill="#f8fafc"),
        _svg_parallel_arrow(A[0], A[1], D[0], D[1]),
        _svg_parallel_arrow(B[0], B[1], C[0], C[1]),
        _svg_text(A[0] - 10, A[1] - 8, "A", weight="bold"),
        _svg_text(D[0] + 10, D[1] - 8, "D", weight="bold"),
        _svg_text(B[0] - 12, B[1] + 15, "B", weight="bold"),
        _svg_text(C[0] + 12, C[1] + 15, "C", weight="bold"),
        _svg_text(B[0] + 28, B[1] - 8, f"{beta}°", size=12, fill="#b45309", weight="bold"),
        _svg_text(C[0] - 28, C[1] - 8, f"{beta}°", size=12, fill="#b45309", weight="bold"),
    ])
    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": svg}


def _gen_24(seed: int, rng: random.Random) -> dict[str, Any]:
    # 4 angle sequences (A, B, C, D) summing to 360, avoiding (90,90,90,90).
    # Isosceles trapezoid with AD // BC and unequal bases <=> A == D, B == C, A + B == 180, A != 90.
    a1 = rng.choice([105, 110, 115, 120, 125, 130])
    a2 = rng.choice([55, 60, 65, 70, 75, 80])
    a3 = rng.choice([100, 108, 112, 118, 122])
    a4 = rng.choice([102, 114, 116, 124])
    b4 = rng.choice([58, 62, 68, 74])
    while b4 == 180 - a4:
        b4 += 4

    items = [
        ((a1, 180 - a1, 180 - a1, a1), "是", f"$\\angle A = \\angle D = {a1}^\\circ$、$\\angle B = \\angle C = {180-a1}^\\circ$ 且同側內角互補，符合 $\\overline{{AD}} \\parallel \\overline{{BC}}$ 的等腰梯形。"),
        ((a2, 180 - a2, 180 - a2, a2), "是", f"$\\angle A = \\angle D = {a2}^\\circ$、$\\angle B = \\angle C = {180-a2}^\\circ$ 且同側內角互補，符合 $\\overline{{AD}} \\parallel \\overline{{BC}}$ 的等腰梯形。"),
        ((a3, 180 - a3, a3, 180 - a3), "否", f"對角相等（$\\angle A = \\angle C = {a3}^\\circ$、$\\angle B = \\angle D = {180-a3}^\\circ$），這是平行四邊形，非等腰梯形。"),
        ((a4, 180 - a4, b4, 180 - b4), "否", f"$\\angle B = {180-a4}^\\circ \\neq {b4}^\\circ = \\angle C$，底角不相等，為一般非等腰梯形。"),
    ]
    rng.shuffle(items)

    lines = [
        "下列四組分別為四邊形 $ABCD$ 依序的四個內角 $(\\angle A, \\angle B, \\angle C, \\angle D)$，"
        "請分別判斷各組是否能構成以 $\\overline{AD} \\parallel \\overline{BC}$（且上、下底不等長）為兩底的等腰梯形："
    ]
    ans: dict[str, str] = {}
    parts: list[dict[str, Any]] = []
    sol: list[str] = ["以 $\\overline{AD} \\parallel \\overline{BC}$ 為兩底的等腰梯形，需滿足 $\\angle A = \\angle D$、$\\angle B = \\angle C$、$\\angle A + \\angle B = 180^\\circ$ 且非全 $90^\\circ$。"]
    for idx, (angles, yn, reason) in enumerate(items, start=1):
        key = f"part_{idx}"
        ang_str = f"({angles[0]}^\\circ, {angles[1]}^\\circ, {angles[2]}^\\circ, {angles[3]}^\\circ)"
        lines.append(f"({idx}) ${ang_str}$")
        ans[key] = yn
        parts.append(_part_spec(key, f"({idx}) 第 {idx} 組是否為等腰梯形", "yes_no"))
        sol.append(f"({idx}) {yn}：{reason}")

    q = "\n".join(lines)
    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": ""}


def _gen_25(seed: int, rng: random.Random) -> dict[str, Any]:
    is_true = (seed % 2 == 0)
    if is_true:
        stmt = "箏形的兩條對角線必定互相垂直，且其中一條對角線必定平分另一條對角線。"
        ans_val = "是"
        sol = [
            "箏形的對稱對角線會垂直平分另一條對角線。",
            "因此本敘述正確，答案為「是」。",
        ]
    else:
        stmt = "箏形的兩條對角線必定互相垂直，且必定互相平分。"
        ans_val = "否"
        sol = [
            "箏形的對稱對角線雖然垂直平分另一條對角線，但另一條對角線不一定平分對稱對角線（只有菱形才會互相平分）。",
            "因此本敘述錯誤，答案為「否」。",
        ]
    q = f"觀念是非題：請判斷下列敘述是否正確。\n「{stmt}」"
    return {
        "question": q,
        "answer": {"part_1": ans_val},
        "parts": [_part_spec("part_1", "敘述是否正確", "yes_no")],
        "solution": sol,
        "svg": "",
    }


def _gen_26(seed: int, rng: random.Random) -> dict[str, Any]:
    d1 = [6, 8, 10, 12, 14, 16, 18, 20][seed % 8]
    d2 = [4, 6, 8, 10, 12, 14, 16][(seed * 3 + 2) % 7]
    if d1 == d2:
        d2 += 2
    true_area = (d1 * d2) // 2
    is_true = (seed % 2 == 0)
    claimed = true_area if is_true else (d1 * d2)
    ans_val = "是" if is_true else "否"

    q = (
        f"觀念是非題：請判斷下列敘述是否正確。\n"
        f"「若一個菱形的兩條對角線長分別為 ${d1}$ 與 ${d2}$，則此菱形的面積為 ${claimed}$。」"
    )
    sol = [
        f"菱形的面積公式為兩條對角線長乘積的一半：$\\frac{{1}}{{2}} \\times {d1} \\times {d2} = {true_area}$。",
        f"題目宣稱面積為 ${claimed}$，故答案為「{ans_val}」。",
    ]
    return {
        "question": q,
        "answer": {"part_1": ans_val},
        "parts": [_part_spec("part_1", "敘述是否正確", "yes_no")],
        "solution": sol,
        "svg": "",
    }


def _gen_27(seed: int, rng: random.Random) -> dict[str, Any]:
    m = [5, 6, 7, 8, 9, 10, 11, 12, 13, 14][seed % 10]
    h = [4, 5, 6, 7, 8, 9][(seed * 2 + 1) % 6]
    area = m * h
    is_true = (seed % 2 == 0)
    claimed = m if is_true else (2 * m)
    ans_val = "是" if is_true else "否"

    q = (
        f"觀念是非題：請判斷下列敘述是否正確。\n"
        f"「若一個梯形的面積為 ${area}$，高為 ${h}$，則此梯形的兩腰中點連線長為 ${claimed}$。」"
    )
    sol = [
        f"由梯形面積 $= \\text{{兩腰中點連線長}} \\times \\text{{高}}$，可得中線長 $= \\frac{{{area}}}{{{h}}} = {m}$。",
        f"題目宣稱中線長為 ${claimed}$，故答案為「{ans_val}」。",
    ]
    return {
        "question": q,
        "answer": {"part_1": ans_val},
        "parts": [_part_spec("part_1", "敘述是否正確", "yes_no")],
        "solution": sol,
        "svg": "",
    }


def _gen_28(seed: int, rng: random.Random) -> dict[str, Any]:
    is_true = (seed % 2 == 0)
    if is_true:
        stmt = "四條邊都等長，且有一個內角為 $90^\\circ$ 的四邊形必定是正方形。"
        ans_val = "是"
        sol = [
            "四條邊都等長的四邊形必為菱形；若再加上一個內角為 $90^\\circ$，則四個內角皆為 $90^\\circ$，必為正方形。",
            "因此本敘述正確，答案為「是」。",
        ]
    else:
        stmt = "四條邊都等長的四邊形必定是正方形。"
        ans_val = "否"
        sol = [
            "四條邊都等長的四邊形必為菱形，但內角不一定都是 $90^\\circ$，所以不一定是正方形。",
            "因此本敘述錯誤，答案為「否」。",
        ]
    q = f"觀念是非題：請判斷下列敘述是否正確。\n「{stmt}」"
    return {
        "question": q,
        "answer": {"part_1": ans_val},
        "parts": [_part_spec("part_1", "敘述是否正確", "yes_no")],
        "solution": sol,
        "svg": "",
    }


def _gen_29(seed: int, rng: random.Random) -> dict[str, Any]:
    # Rectangle side pairs with non-square a^2+b^2
    pairs = [
        (2, 3), (3, 5), (2, 5), (4, 5), (3, 6),
        (4, 6), (2, 6), (5, 7), (3, 7), (4, 7),
        (4, 8), (5, 6), (2, 7), (3, 8), (5, 8),
    ]
    a, b = pairs[seed % len(pairs)]
    if rng.random() < 0.5:
        a, b = b, a
    coeff, rad = _simplify_sqrt(a * a + b * b)
    diag_one = _fmt_radical(coeff, rad)
    diag_sum = _fmt_radical(2 * coeff, rad)

    q = (
        f"如圖，長方形 $ABCD$ 中，已知 $\\overline{{AB}} = {a}$、$\\overline{{BC}} = {b}$，"
        f"求兩條對角線長度之和 $\\overline{{AC}} + \\overline{{BD}}$（請以最簡根式表示）。"
    )
    ans = {"part_1": diag_sum}
    parts = [_part_spec("part_1", "兩條對角線長度之和", "expression")]
    sol = [
        f"在直角三角形 $\\triangle ABC$ 中，由畢氏定理得 $\\overline{{AC}} = \\sqrt{{{a}^2 + {b}^2}} = \\sqrt{{{a*a+b*b}}} = {diag_one}$。",
        f"因為長方形的兩條對角線等長，所以 $\\overline{{AC}} + \\overline{{BD}} = 2 \\times {diag_one} = {diag_sum}$。",
    ]

    rw, rh = 200.0, 124.0
    x0, y0 = (360.0 - rw) / 2.0, (214.0 - rh) / 2.0
    A, B, C, D = (x0, y0), (x0, y0 + rh), (x0 + rw, y0 + rh), (x0 + rw, y0)
    svg = _svg_wrap(360, 214, [
        _svg_poly([A, B, C, D], fill="#f8fafc"),
        _svg_line(A[0], A[1], C[0], C[1], "#2563eb", 1.7, "5,3"),
        _svg_line(B[0], B[1], D[0], D[1], "#2563eb", 1.7, "5,3"),
        _svg_right_angle(B[0], B[1], 0, -1, 1, 0),
        _svg_text(A[0] - 12, A[1] - 6, "A", weight="bold"),
        _svg_text(B[0] - 12, B[1] + 15, "B", weight="bold"),
        _svg_text(C[0] + 12, C[1] + 15, "C", weight="bold"),
        _svg_text(D[0] + 12, D[1] - 6, "D", weight="bold"),
        _svg_text(x0 - 20, y0 + rh / 2 + 5, str(a), fill="#0369a1", weight="bold"),
        _svg_text(x0 + rw / 2, y0 + rh + 20, str(b), fill="#0369a1", weight="bold"),
    ])
    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": svg}


def _gen_30(seed: int, rng: random.Random) -> dict[str, Any]:
    triples = [
        (3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25),
        (6, 8, 10), (9, 12, 15), (12, 16, 20), (10, 24, 26),
        (15, 20, 25), (12, 35, 37), (16, 30, 34), (9, 40, 41),
    ]
    u, v, s = triples[seed % len(triples)]
    if rng.random() < 0.5:
        u, v = v, u
    d1, d2 = 2 * u, 2 * v

    q = (
        f"如圖，菱形 $ABCD$ 的邊長為 ${s}$，已知其中一條對角線 $\\overline{{AC}} = {d1}$，"
        f"求另一條對角線 $\\overline{{BD}}$ 的長度。"
    )
    ans = {"part_1": str(d2)}
    parts = [_part_spec("part_1", "對角線 BD 長度", "number")]
    sol = [
        f"因為菱形的對角線互相垂直平分，設交點為 $O$，則 $\\overline{{OA}} = \\frac{{{d1}}}{{2}} = {u}$。",
        f"在直角三角形 $\\triangle AOB$ 中，由畢氏定理得 $\\overline{{OB}} = \\sqrt{{{s}^2 - {u}^2}} = \\sqrt{{{s*s - u*u}}} = {v}$。",
        f"因此另一條對角線 $\\overline{{BD}} = 2 \\times {v} = {d2}$。",
    ]

    cx, cy = 180.0, 110.0
    scale=min(114.0/u,76.0/v)
    rx,ry=u*scale,v*scale
    A, C = (cx - rx, cy), (cx + rx, cy)
    B, D = (cx, cy + ry), (cx, cy - ry)
    svg = _svg_wrap(360, 220, [
        _svg_poly([A, B, C, D], fill="#f8fafc"),
        _svg_line(A[0], A[1], C[0], C[1], "#2563eb", 1.8),
        _svg_line(B[0], B[1], D[0], D[1], "#64748b", 1.6, "4,3"),
        _svg_right_angle(cx, cy, 1, 0, 0, -1, 10.0),
        _svg_tick(A[0], A[1], B[0], B[1], 1),
        _svg_tick(B[0], B[1], C[0], C[1], 1),
        _svg_tick(C[0], C[1], D[0], D[1], 1),
        _svg_tick(D[0], D[1], A[0], A[1], 1),
        _svg_text(A[0] - 14, A[1] + 5, "A", weight="bold"),
        _svg_text(B[0], B[1] + 17, "B", weight="bold"),
        _svg_text(C[0] + 14, C[1] + 5, "C", weight="bold"),
        _svg_text(D[0], D[1] - 10, "D", weight="bold"),
        _svg_text((A[0]+D[0])/2-11,(A[1]+D[1])/2-8,str(s),size=13,fill="#0369a1",weight="bold"),
        _svg_text(cx + 38, cy + 16, f"AC={d1}", size=12, fill="#2563eb", weight="bold"),
    ])
    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": svg}


def _gen_31(seed: int, rng: random.Random) -> dict[str, Any]:
    k = [4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 18, 20][seed % 15]
    area = k * k
    base_sum = 2 * k

    q = (
        f"如圖，梯形 $ABCD$ 的兩腰中點連線長與高相等。若此梯形的面積為 ${area}$，"
        f"求此梯形上底與下底的長度之和。"
    )
    ans = {"part_1": str(base_sum)}
    parts = [_part_spec("part_1", "上底與下底之和", "number")]
    sol = [
        f"設梯形的兩腰中點連線長為 $m$，由題意高亦為 $m$。",
        f"梯形面積 $= m \\times m = m^2 = {area}$，因長度為正，得 $m = {k}$。",
        f"又兩腰中點連線長為上底與下底之和的一半，故上底與下底之和 $= 2m = 2 \\times {k} = {base_sum}$。",
    ]

    A,D=(138.0,44.0),(222.0,44.0)
    B,C=(90.0,176.0),(270.0,176.0)
    E = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
    F = ((D[0] + C[0]) / 2, (D[1] + C[1]) / 2)
    H = (A[0], B[1])
    svg = _svg_wrap(360, 208, [
        _svg_poly([A, B, C, D], fill="#f8fafc"),
        _svg_line(E[0], E[1], F[0], F[1], "#0284c7", 2.0),
        _svg_line(A[0], A[1], H[0], H[1], "#dc2626", 1.6, "4,3"),
        _svg_right_angle(H[0], H[1], 0, -1, 1, 0, 10.0),
        _svg_text(A[0] - 10, A[1] - 8, "A", weight="bold"),
        _svg_text(D[0] + 10, D[1] - 8, "D", weight="bold"),
        _svg_text(B[0] - 12, B[1] + 14, "B", weight="bold"),
        _svg_text(C[0] + 12, C[1] + 14, "C", weight="bold"),
        _svg_text(182, 196, f"中線長 = 高，面積 = {area}", size=13, fill="#0369a1"),
    ])
    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": svg}


def _gen_32(seed: int, rng: random.Random) -> dict[str, Any]:
    truth = {
        "平行四邊形": {"bisect": "是", "perp": "否", "equal": "否"},
        "長方形": {"bisect": "是", "perp": "否", "equal": "是"},
        "菱形": {"bisect": "是", "perp": "是", "equal": "否"},
        "箏形": {"bisect": "否", "perp": "是", "equal": "否"},
        "正方形": {"bisect": "是", "perp": "是", "equal": "是"},
        "等腰梯形": {"bisect": "否", "perp": "否", "equal": "是"},
    }
    prop_labels = {
        "bisect": "對角線必定互相平分",
        "perp": "對角線必定互相垂直",
        "equal": "對角線必定等長",
    }
    prop_short = {
        "bisect": "互相平分",
        "perp": "互相垂直",
        "equal": "等長",
    }
    quads = list(truth.keys())
    props = ["bisect", "perp", "equal"]
    rng.shuffle(quads)
    rng.shuffle(props)

    col_header = "、".join(f"({i+1}) {prop_labels[p]}" for i, p in enumerate(props))
    row_lines = [f"第 {r+1} 列：{qname}" for r, qname in enumerate(quads)]

    q = (
        "請完成下表，判斷這 $6$ 種四邊形的對角線是否「必定」具備下列 $3$ 種性質（請依序選填「是」或「否」，注意是「必定」而非「可能」）：\n"
        f"性質欄位：{col_header}\n"
        "圖形列順序：\n" + "\n".join(row_lines)
    )

    ans: dict[str, str] = {}
    parts: list[dict[str, Any]] = []
    sol: list[str] = ["各種四邊形對角線「必定」具備的性質如下："]
    idx = 1
    for qname in quads:
        row_summary = []
        for pkey in props:
            key = f"part_{idx}"
            val = truth[qname][pkey]
            ans[key] = val
            parts.append(_part_spec(key, f"{qname}：{prop_short[pkey]}", "yes_no"))
            row_summary.append(f"{prop_short[pkey]}={val}")
            idx += 1
        sol.append(f"{qname}：" + "、".join(row_summary) + "。")

    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": ""}


def _gen_33(seed: int, rng: random.Random) -> dict[str, Any]:
    cond_defs = [
        ("bisect", "兩條對角線互相平分"),
        ("perp", "兩條對角線互相垂直"),
        ("equal", "兩條對角線等長"),
    ]
    rng.shuffle(cond_defs)
    tag_names = ["甲", "乙", "丙"]
    tag_of: dict[str, str] = {}
    cond_lines = []
    for tag, (ckey, desc) in zip(tag_names, cond_defs):
        tag_of[ckey] = tag
        cond_lines.append(f"{tag}：{desc}")

    tb, tp, te = tag_of["bisect"], tag_of["perp"], tag_of["equal"]

    def _join_tags(tags: list[str]) -> str:
        order = {"甲": 0, "乙": 1, "丙": 2}
        s = sorted(tags, key=lambda x: order[x])
        if len(s) == 1:
            return f"僅需條件 {s[0]}"
        if len(s) == 2:
            return f"條件 {s[0]} 且 {s[1]}"
        return f"條件 {s[0]}、{s[1]} 且 {s[2]}"

    # 4 sub-questions: rhombus, rectangle, square, parallelogram
    specs = [
        (
            "菱形",
            _join_tags([tb, tp]),
            _join_tags([tp]),
            _join_tags([tb, tp, te]),
            f"菱形需要對角線互相平分且互相垂直（{_join_tags([tb, tp])}）；僅垂直可能是箏形，三者皆備則是正方形。",
        ),
        (
            "長方形",
            _join_tags([tb, te]),
            _join_tags([te]),
            _join_tags([tp, te]),
            f"長方形需要對角線互相平分且等長（{_join_tags([tb, te])}）；僅等長可能是等腰梯形，垂直且等長未平分則未必為長方形。",
        ),
        (
            "正方形",
            _join_tags([tb, tp, te]),
            _join_tags([tp, te]),
            _join_tags([tb, tp]),
            f"正方形同時是長方形與菱形，必須三個條件全部成立（{_join_tags([tb, tp, te])}）；缺少互相平分時無法保證為正方形。",
        ),
        (
            "平行四邊形",
            _join_tags([tb]),
            _join_tags([te]),
            _join_tags([tp]),
            f"平行四邊形最少只需要對角線互相平分（{_join_tags([tb])}）。",
        ),
    ]

    q_lines = [
        "關於四邊形對角線的三個條件如下：",
        *cond_lines,
        "若要保證一個四邊形必定為下列各圖形，請分別選出「最少且充分」的條件組合：",
    ]
    ans: dict[str, str] = {}
    parts: list[dict[str, Any]] = []
    sol: list[str] = ["依各種特殊四邊形的對角線判定性質："]

    for i, (shape, corr, d1, d2, explanation) in enumerate(specs, start=1):
        letter, opts = _place_abc(corr, d1, d2, seed, i - 1, rng)
        q_lines.append(f"({i}) 判定為「{shape}」：\n{_format_abc_block(opts)}")
        ans[f"part_{i}"] = letter
        parts.append(_part_spec(f"part_{i}", f"({i}) {shape}的最少充分條件", "A_B_C"))
        sol.append(f"({i}) {shape}：選 ({letter})。{explanation}")

    return {"question": "\n".join(q_lines), "answer": ans, "parts": parts, "solution": sol, "svg": ""}


def _gen_34(seed: int, rng: random.Random) -> dict[str, Any]:
    # Clearly non-isosceles trapezoid: top base a, bottom base b, left shift dx1 != dx2
    # Ensure perpendicular bisector of BC (x = b/2) hits AD strictly inside AD and != midpoint of AD
    cases = [
        # (a, b, dx1) => dx2 = b - a - dx1; check dx1 < b/2 < dx1 + a and dx1 + a/2 != b/2
        (10, 18, 2),   # mid_x(BC)=9, AD=[2,12], mid_x(AD)=7 != 9, dx1=2, dx2=6
        (12, 20, 2),   # mid_x(BC)=10, AD=[2,14], mid_x(AD)=8 != 10, dx1=2, dx2=6
        (10, 16, 1),   # mid_x(BC)=8, AD=[1,11], mid_x(AD)=6 != 8, dx1=1, dx2=5
        (12, 18, 1),   # mid_x(BC)=9, AD=[1,13], mid_x(AD)=7 != 9, dx1=1, dx2=5
        (10, 18, 6),   # mid_x(BC)=9, AD=[6,16], mid_x(AD)=11 != 9, dx1=6, dx2=2
        (12, 20, 6),   # mid_x(BC)=10, AD=[6,18], mid_x(AD)=12 != 10, dx1=6, dx2=2
        (10, 16, 5),   # mid_x(BC)=8, AD=[5,15], mid_x(AD)=10 != 8, dx1=5, dx2=1
        (14, 22, 2),   # mid_x(BC)=11, AD=[2,16], mid_x(AD)=9 != 11, dx1=2, dx2=6
    ]
    a, b, dx1 = cases[seed % len(cases)]

    opt2_letter, opts2 = _place_abc(
        "左右兩小梯形的上底皆為原上底一半、下底皆為原下底一半，且高相同，故面積必相等",
        "因為上下底中點連線必定同時垂直上底與下底，使左右兩塊完全全等",
        "只有等腰梯形的上下底中點連線才會將面積平分",
        seed,
        0,
        rng,
    )
    opt4_letter, opts4 = _place_abc(
        "雖然下底被平分且高相同，但非等腰梯形中垂線交上底的點不一定為上底中點，故左右兩塊面積不一定相等",
        "因為下底中垂線會使左右兩塊梯形的高變得不相等",
        "必定平分，因為只要垂直平分下底，就一定會同時平分上底",
        seed,
        1,
        rng,
    )

    q = (
        f"如圖，非等腰梯形 $ABCD$ 中，$\\overline{{AD}} \\parallel \\overline{{BC}}$（上底 $\\overline{{AD}} = {a}$、下底 $\\overline{{BC}} = {b}$）。\n"
        f"圖(一)中，$M, N$ 分別為上底 $\\overline{{AD}}$ 與下底 $\\overline{{BC}}$ 的中點，連接 $\\overline{{MN}}$；\n"
        f"圖(二)中，過下底 $\\overline{{BC}}$ 中點 $N$ 作垂直於 $\\overline{{BC}}$ 的中垂線，交上底 $\\overline{{AD}}$ 於 $P$ 點。\n"
        f"請回答下列問題：\n"
        f"(1) 圖(一)中的中點連線 $\\overline{{MN}}$ 是否必定將梯形面積平分為相等的兩塊？\n"
        f"(2) 請選出(1)的最正確理由：\n{_format_abc_block(opts2)}\n"
        f"(3) 圖(二)中的下底中垂線 $\\overline{{PN}}$ 是否必定將梯形面積平分為相等的兩塊？\n"
        f"(4) 請選出(3)的最正確理由：\n{_format_abc_block(opts4)}"
    )
    ans = {
        "part_1": "是",
        "part_2": opt2_letter,
        "part_3": "否",
        "part_4": opt4_letter,
    }
    parts = [
        _part_spec("part_1", "(1) 上下底中點連線是否平分面積", "yes_no"),
        _part_spec("part_2", "(2) 圖(一)正確理由", "A_B_C"),
        _part_spec("part_3", "(3) 下底中垂線是否必定平分面積", "yes_no"),
        _part_spec("part_4", "(4) 圖(二)正確理由", "A_B_C"),
    ]
    sol = [
        "圖(一)中，梯形 $ABNM$ 與梯形 $MNCD$ 的上底皆為 $\\frac{1}{2}\\overline{AD}$，下底皆為 $\\frac{1}{2}\\overline{BC}$，且兩者的高皆等於原梯形的高，故面積必定相等，選「是」與 (" + opt2_letter + ")。",
        "圖(二)中，雖然 $\\overline{BN} = \\overline{NC}$ 且高相同，但因梯形非等腰，下底中垂線交上底的點 $P$ 並不在上底中點，導致 $\\overline{AP} \\neq \\overline{PD}$，左右兩塊面積不相等，選「否」與 (" + opt4_letter + ")。",
    ]

    # Dual panel original SVG (width 380, height 196)
    def _panel(x_off: float, mode: str) -> list[str]:
        scale = 148.0 / b
        xB, yB = x_off + 16.0, 152.0
        xC, yC = xB + b * scale, yB
        xA, yA = xB + dx1 * scale, 52.0
        xD, yD = xA + a * scale, 52.0
        xM, yM = (xA + xD) / 2.0, yA
        xN, yN = (xB + xC) / 2.0, yB
        items = [
            _svg_poly([(xA, yA), (xB, yB), (xC, yC), (xD, yD)], fill="#f8fafc"),
            _svg_text(xA - 6, yA - 6, "A", size=12, weight="bold"),
            _svg_text(xD + 6, yD - 6, "D", size=12, weight="bold"),
            _svg_text(xB - 8, yB + 14, "B", size=12, weight="bold"),
            _svg_text(xC + 8, yC + 14, "C", size=12, weight="bold"),
        ]
        if mode == "mid":
            items.extend([
                _svg_line(xM, yM, xN, yN, "#0284c7", 2.2),
                _svg_circle(xM, yM, 2.8, fill="#0284c7"),
                _svg_circle(xN, yN, 2.8, fill="#0284c7"),
                _svg_text(xM, yM - 8, "M", size=12, fill="#0284c7", weight="bold"),
                _svg_text(xN, yN + 14, "N", size=12, fill="#0284c7", weight="bold"),
                _svg_text(x_off + 90, 184, "圖(一)：中點連線 MN", size=12, fill="#334155"),
            ])
        else:
            xP, yP = xN, yA
            items.extend([
                _svg_line(xP, yP, xN, yN, "#dc2626", 2.2),
                _svg_right_angle(xN, yN, 0, -1, 1, 0, 9.0),
                _svg_circle(xP, yP, 2.8, fill="#dc2626"),
                _svg_circle(xN, yN, 2.8, fill="#dc2626"),
                _svg_text(xP, yP - 8, "P", size=12, fill="#dc2626", weight="bold"),
                _svg_text(xN, yN + 14, "N", size=12, fill="#dc2626", weight="bold"),
                _svg_text(x_off + 90, 184, "圖(二)：下底中垂線 PN", size=12, fill="#334155"),
            ])
        return items

    svg = _svg_wrap(380, 198, _panel(4.0, "mid") + _panel(194.0, "perp"))
    return {"question": q, "answer": ans, "parts": parts, "solution": sol, "svg": svg}


_GENERATORS = {
    1: _gen_01, 2: _gen_02, 3: _gen_03, 4: _gen_04, 5: _gen_05,
    6: _gen_06, 7: _gen_07, 8: _gen_08, 9: _gen_09, 10: _gen_10,
    11: _gen_11, 12: _gen_12, 13: _gen_13, 14: _gen_14, 15: _gen_15,
    16: _gen_16, 17: _gen_17, 18: _gen_18, 19: _gen_19, 20: _gen_20,
    21: _gen_21, 22: _gen_22, 23: _gen_23, 24: _gen_24, 25: _gen_25,
    26: _gen_26, 27: _gen_27, 28: _gen_28, 29: _gen_29, 30: _gen_30,
    31: _gen_31, 32: _gen_32, 33: _gen_33, 34: _gen_34,
}


# ---------------------------------------------------------------------------
# Public Runtime API: generate, build, validate, adapt
# ---------------------------------------------------------------------------

def generate(order: int, seed: int) -> dict[str, Any]:
    """Generate a deterministic Gencode V3 item for Section 4-3 (order 1..34)."""
    if order not in _OP_BY_ORDER:
        raise ValueError(f"Unknown order: {order}. Expected 1..34.")
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ValueError("seed must be an integer.")

    meta = _OP_BY_ORDER[order]
    rng = random.Random(f"{_RAW_DOMAIN_KEY}:{meta['operation']}:{seed}")
    body = _GENERATORS[order](seed, rng)

    answer = copy.deepcopy(body["answer"])
    correct_answer = copy.deepcopy(body["answer"])
    question_text = body["question"]

    payload: dict[str, Any] = {
        "question_text": question_text,
        "question": question_text,
        "answer": answer,
        "correct_answer": correct_answer,
        "answer_type": "multi_part",
        "presentation_mode": "multiple_inputs",
        "component_id": meta["source_anchor_id"],
        "problem_type_id": meta["operation"],
        "skill_id": meta["skill_id"],
        "source_kind": meta["stage"],
        "assessment_position": meta["assessment_position"],
        "variation_available": True,
        "handwriting_allowed": True,
        "answer_contract": {
            "answer_type": "multi_part",
            "checker": "multi_part_answer_checker",
            "parts": body["parts"],
        },
        "reference_solution": body["solution"],
        "svg": body.get("svg", ""),
    }
    return payload


def build(
    *,
    seed: int,
    domain_operation: str,
    constraints: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Contract runtime build() returning deterministic envelope."""
    if domain_operation not in _OP_BY_NAME:
        raise ValueError(f"Unknown domain_operation: {domain_operation}")
    meta = _OP_BY_NAME[domain_operation]
    payload = generate(meta["order"], seed)
    return {
        "domain_operation": domain_operation,
        "answer": copy.deepcopy(payload["answer"]),
        "givens": {
            "seed": seed,
            "source_anchor_id": meta["source_anchor_id"],
        },
    }


def validate(envelope: dict[str, Any]) -> bool:
    """Rebuild exact deterministic envelope; operation/anchor tampering fails."""
    if not isinstance(envelope, dict):
        return False
    op_name = envelope.get("domain_operation")
    givens = envelope.get("givens")
    if op_name not in _OP_BY_NAME or not isinstance(givens, dict):
        return False
    seed = givens.get("seed")
    anchor = givens.get("source_anchor_id")
    if not isinstance(seed, int) or isinstance(seed, bool):
        return False
    meta = _OP_BY_NAME[op_name]
    if anchor != meta["source_anchor_id"]:
        return False
    rebuilt = build(seed=seed, domain_operation=op_name)
    return (
        rebuilt["domain_operation"] == envelope.get("domain_operation")
        and rebuilt["givens"] == envelope.get("givens")
        and rebuilt["answer"] == envelope.get("answer")
    )


def adapt(
    matrix: dict[str, Any],
    *,
    domain_operation: str,
    **_: Any,
) -> dict[str, Any]:
    """Contract runtime adapt() -> exact generate(order, seed) payload."""
    if domain_operation not in _OP_BY_NAME:
        raise ValueError(f"Unknown domain_operation: {domain_operation}")
    if not validate(matrix) or matrix.get("domain_operation") != domain_operation:
        raise ValueError("Invalid or tampered matrix envelope.")
    meta = _OP_BY_NAME[domain_operation]
    return generate(meta["order"], matrix["givens"]["seed"])


import json as _host_json
import base64
import random
import re as _host_re
_raw_generate=generate
SCOPE=('junior_high', '數學2下', '4 平行與四邊形', '4-3 特殊四邊形的性質')
DOMAIN_KEY='junior_high.kangxuan_2down_43_special_quadrilaterals'
FORMAL={r["operation"]:r for r in ({'order': 1, 'operation': 'junior_kx_2down_43_src01', 'skill_id': 'jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_example_001_001', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 2, 'operation': 'junior_kx_2down_43_src02', 'skill_id': 'jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_in_class_practice_001_002', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 3, 'operation': 'junior_kx_2down_43_src03', 'skill_id': 'jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_example_002_003', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 4, 'operation': 'junior_kx_2down_43_src04', 'skill_id': 'jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_in_class_practice_002_004', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 5, 'operation': 'junior_kx_2down_43_src05', 'skill_id': 'jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_in_class_practice_003_005', 'source_kind': 'thinking', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 6, 'operation': 'junior_kx_2down_43_src06', 'skill_id': 'jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_in_class_practice_004_006', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'expression')}, {'order': 7, 'operation': 'junior_kx_2down_43_src07', 'skill_id': 'jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_example_003_007', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 8, 'operation': 'junior_kx_2down_43_src08', 'skill_id': 'jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_in_class_practice_005_008', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 9, 'operation': 'junior_kx_2down_43_src09', 'skill_id': 'jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_in_class_practice_006_009', 'source_kind': 'thinking', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 10, 'operation': 'junior_kx_2down_43_src10', 'skill_id': 'jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_in_class_practice_007_010', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('expression', 'number')}, {'order': 11, 'operation': 'junior_kx_2down_43_src11', 'skill_id': 'jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_in_class_practice_008_011', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number')}, {'order': 12, 'operation': 'junior_kx_2down_43_src12', 'skill_id': 'jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_in_class_practice_009_012', 'source_kind': 'thinking', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 13, 'operation': 'junior_kx_2down_43_src13', 'skill_id': 'jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_example_004_013', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 14, 'operation': 'junior_kx_2down_43_src14', 'skill_id': 'jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_in_class_practice_010_014', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 15, 'operation': 'junior_kx_2down_43_src15', 'skill_id': 'jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_example_005_015', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('expression', 'number')}, {'order': 16, 'operation': 'junior_kx_2down_43_src16', 'skill_id': 'jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_in_class_practice_011_016', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'number')}, {'order': 17, 'operation': 'junior_kx_2down_43_src17', 'skill_id': 'jh_數學2下_PropertiesOfTrapezoids', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_in_class_practice_012_017', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number')}, {'order': 18, 'operation': 'junior_kx_2down_43_src18', 'skill_id': 'jh_數學2下_PropertiesOfTrapezoids', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_example_006_018', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 19, 'operation': 'junior_kx_2down_43_src19', 'skill_id': 'jh_數學2下_PropertiesOfTrapezoids', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_in_class_practice_013_019', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 20, 'operation': 'junior_kx_2down_43_src20', 'skill_id': 'jh_數學2下_PropertiesOfTrapezoids', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_in_class_practice_014_020', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 21, 'operation': 'junior_kx_2down_43_src21', 'skill_id': 'jh_數學2下_PropertiesOfTrapezoids', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_example_007_021', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 22, 'operation': 'junior_kx_2down_43_src22', 'skill_id': 'jh_數學2下_PropertiesOfTrapezoids', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_in_class_practice_015_022', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('expression',)}, {'order': 23, 'operation': 'junior_kx_2down_43_src23', 'skill_id': 'jh_數學2下_PropertiesOfTrapezoids', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_example_008_023', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 24, 'operation': 'junior_kx_2down_43_src24', 'skill_id': 'jh_數學2下_PropertiesOfTrapezoids', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_in_class_practice_016_024', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'yes_no', 'yes_no', 'yes_no')}, {'order': 25, 'operation': 'junior_kx_2down_43_src25', 'skill_id': 'jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_in_class_practice_017_025', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 26, 'operation': 'junior_kx_2down_43_src26', 'skill_id': 'jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_in_class_practice_018_026', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 27, 'operation': 'junior_kx_2down_43_src27', 'skill_id': 'jh_數學2下_PropertiesOfTrapezoids', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_in_class_practice_019_027', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 28, 'operation': 'junior_kx_2down_43_src28', 'skill_id': 'jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_in_class_practice_020_028', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 29, 'operation': 'junior_kx_2down_43_src29', 'skill_id': 'jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_exercise_001_029', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 1, 'grading': 'objective', 'modes': ('expression',)}, {'order': 30, 'operation': 'junior_kx_2down_43_src30', 'skill_id': 'jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_exercise_002_030', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 2, 'grading': 'objective', 'modes': ('number',)}, {'order': 31, 'operation': 'junior_kx_2down_43_src31', 'skill_id': 'jh_數學2下_PropertiesOfTrapezoids', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_exercise_003_031', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 3, 'grading': 'objective', 'modes': ('number',)}, {'order': 32, 'operation': 'junior_kx_2down_43_src32', 'skill_id': 'jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_exercise_004_032', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 4, 'grading': 'objective', 'modes': ('yes_no', 'yes_no', 'yes_no', 'yes_no', 'yes_no', 'yes_no', 'yes_no', 'yes_no', 'yes_no', 'yes_no', 'yes_no', 'yes_no', 'yes_no', 'yes_no', 'yes_no', 'yes_no', 'yes_no', 'yes_no')}, {'order': 33, 'operation': 'junior_kx_2down_43_src33', 'skill_id': 'jh_數學2下_PropertiesOfRectanglesRhombusesKitesAndSquares', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_exercise_005_033', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 5, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C', 'A_B_C', 'A_B_C')}, {'order': 34, 'operation': 'junior_kx_2down_43_src34', 'skill_id': 'jh_數學2下_PropertiesOfTrapezoids', 'source_anchor_id': 'junior_high_math_jh_2_down_4-3_exercise_006_034', 'source_kind': 'challenge', 'stage': 'assessment', 'assessment_position': 6, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'yes_no', 'A_B_C')})}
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
