"""Gencode V3 candidate generator for Junior High Math 2-Down Section 4-1 (Parallel Lines).

Self-contained module using Python standard library only.
Covers all 28 operations (order 3..30) from 4-1.contract.json.
"""

from __future__ import annotations

from fractions import Fraction
import hashlib
import math
import random
from typing import Any


_RAW_DOMAIN_KEY = "junior_kangxuan_2down_41_parallel_lines"

OPERATIONS_META: list[dict[str, Any]] = [
    {
        "order": 3,
        "operation": "junior_kx_2down_41_src03",
        "skill_id": "jh_數學2下_MeaningOfParallelLines",
        "source_anchor_id": "junior_high_math_jh_2_down_4-1_in_class_practice_003_003",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [("part_1", "yes_no"), ("part_2", "A_B_C")],
    },
    {
        "order": 4,
        "operation": "junior_kx_2down_41_src04",
        "skill_id": "jh_數學2下_MeaningOfParallelLines",
        "source_anchor_id": "junior_high_math_jh_2_down_4-1_in_class_practice_004_004",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [("part_1", "A_B_C"), ("part_2", "A_B_C")],
    },
    {
        "order": 5,
        "operation": "junior_kx_2down_41_src05",
        "skill_id": "jh_數學2下_TransversalAndAngles",
        "source_anchor_id": "junior_high_math_jh_2_down_4-1_in_class_practice_005_005",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [("part_1", "number"), ("part_2", "number"), ("part_3", "number")],
    },
    {
        "order": 6,
        "operation": "junior_kx_2down_41_src06",
        "skill_id": "jh_數學2下_TransversalAndAngles",
        "source_anchor_id": "junior_high_math_jh_2_down_4-1_in_class_practice_006_006",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [("part_1", "A_B_C"), ("part_2", "A_B_C"), ("part_3", "A_B_C")],
    },
    {
        "order": 7,
        "operation": "junior_kx_2down_41_src07",
        "skill_id": "jh_數學2下_TransversalAndAngles",
        "source_anchor_id": "junior_high_math_jh_2_down_4-1_example_001_007",
        "stage": "basic",
        "assessment_position": None,
        "fields": [
            ("part_1", "number"),
            ("part_2", "number"),
            ("part_3", "number"),
            ("part_4", "number"),
            ("part_5", "number"),
            ("part_6", "number"),
            ("part_7", "number"),
        ],
    },
    {
        "order": 8,
        "operation": "junior_kx_2down_41_src08",
        "skill_id": "jh_數學2下_TransversalAndAngles",
        "source_anchor_id": "junior_high_math_jh_2_down_4-1_in_class_practice_007_008",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [("part_1", "number"), ("part_2", "number")],
    },
    {
        "order": 9,
        "operation": "junior_kx_2down_41_src09",
        "skill_id": "jh_數學2下_TransversalAndAngles",
        "source_anchor_id": "junior_high_math_jh_2_down_4-1_example_002_009",
        "stage": "basic",
        "assessment_position": None,
        "fields": [
            ("part_1", "number"),
            ("part_2", "number"),
            ("part_3", "number"),
            ("part_4", "number"),
        ],
    },
    {
        "order": 10,
        "operation": "junior_kx_2down_41_src10",
        "skill_id": "jh_數學2下_TransversalAndAngles",
        "source_anchor_id": "junior_high_math_jh_2_down_4-1_in_class_practice_008_010",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [("part_1", "number"), ("part_2", "number"), ("part_3", "number")],
    },
    {
        "order": 11,
        "operation": "junior_kx_2down_41_src11",
        "skill_id": "jh_數學2下_TransversalAndAngles",
        "source_anchor_id": "junior_high_math_jh_2_down_4-1_example_003_011",
        "stage": "basic",
        "assessment_position": None,
        "fields": [("part_1", "number"), ("part_2", "number")],
    },
    {
        "order": 12,
        "operation": "junior_kx_2down_41_src12",
        "skill_id": "jh_數學2下_TransversalAndAngles",
        "source_anchor_id": "junior_high_math_jh_2_down_4-1_in_class_practice_009_012",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [("part_1", "number"), ("part_2", "number")],
    },
    {
        "order": 13,
        "operation": "junior_kx_2down_41_src13",
        "skill_id": "jh_數學2下_TransversalAndAngles",
        "source_anchor_id": "junior_high_math_jh_2_down_4-1_example_004_013",
        "stage": "basic",
        "assessment_position": None,
        "fields": [("part_1", "number")],
    },
    {
        "order": 14,
        "operation": "junior_kx_2down_41_src14",
        "skill_id": "jh_數學2下_TransversalAndAngles",
        "source_anchor_id": "junior_high_math_jh_2_down_4-1_in_class_practice_010_014",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [("part_1", "number")],
    },
    {
        "order": 15,
        "operation": "junior_kx_2down_41_src15",
        "skill_id": "jh_數學2下_IdentifyingAndConstructingParallelLines",
        "source_anchor_id": "junior_high_math_jh_2_down_4-1_in_class_practice_011_015",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [("part_1", "yes_no"), ("part_2", "yes_no"), ("part_3", "yes_no")],
    },
    {
        "order": 16,
        "operation": "junior_kx_2down_41_src16",
        "skill_id": "jh_數學2下_IdentifyingAndConstructingParallelLines",
        "source_anchor_id": "junior_high_math_jh_2_down_4-1_example_005_016",
        "stage": "basic",
        "assessment_position": None,
        "fields": [("part_1", "yes_no"), ("part_2", "A_B_C")],
    },
    {
        "order": 17,
        "operation": "junior_kx_2down_41_src17",
        "skill_id": "jh_數學2下_IdentifyingAndConstructingParallelLines",
        "source_anchor_id": "junior_high_math_jh_2_down_4-1_in_class_practice_012_017",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [("part_1", "yes_no"), ("part_2", "A_B_C")],
    },
    {
        "order": 18,
        "operation": "junior_kx_2down_41_src18",
        "skill_id": "jh_數學2下_IdentifyingAndConstructingParallelLines",
        "source_anchor_id": "junior_high_math_jh_2_down_4-1_in_class_practice_013_018",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [("part_1", "A_B_C")],
    },
    {
        "order": 19,
        "operation": "junior_kx_2down_41_src19",
        "skill_id": "jh_數學2下_IdentifyingAndConstructingParallelLines",
        "source_anchor_id": "junior_high_math_jh_2_down_4-1_in_class_practice_014_019",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [("part_1", "A_B_C")],
    },
    {
        "order": 20,
        "operation": "junior_kx_2down_41_src20",
        "skill_id": "jh_數學2下_IdentifyingAndConstructingParallelLines",
        "source_anchor_id": "junior_high_math_jh_2_down_4-1_in_class_practice_015_020",
        "stage": "advanced",
        "assessment_position": None,
        "fields": [("part_1", "A_B_C"), ("part_2", "A_B_C")],
    },
    {
        "order": 21,
        "operation": "junior_kx_2down_41_src21",
        "skill_id": "jh_數學2下_MeaningOfParallelLines",
        "source_anchor_id": "junior_high_math_jh_2_down_4-1_in_class_practice_016_021",
        "stage": "basic",
        "assessment_position": None,
        "fields": [("part_1", "yes_no")],
    },
    {
        "order": 22,
        "operation": "junior_kx_2down_41_src22",
        "skill_id": "jh_數學2下_MeaningOfParallelLines",
        "source_anchor_id": "junior_high_math_jh_2_down_4-1_in_class_practice_017_022",
        "stage": "basic",
        "assessment_position": None,
        "fields": [("part_1", "yes_no")],
    },
    {
        "order": 23,
        "operation": "junior_kx_2down_41_src23",
        "skill_id": "jh_數學2下_TransversalAndAngles",
        "source_anchor_id": "junior_high_math_jh_2_down_4-1_in_class_practice_018_023",
        "stage": "basic",
        "assessment_position": None,
        "fields": [("part_1", "yes_no")],
    },
    {
        "order": 24,
        "operation": "junior_kx_2down_41_src24",
        "skill_id": "jh_數學2下_IdentifyingAndConstructingParallelLines",
        "source_anchor_id": "junior_high_math_jh_2_down_4-1_in_class_practice_019_024",
        "stage": "basic",
        "assessment_position": None,
        "fields": [("part_1", "yes_no")],
    },
    {
        "order": 25,
        "operation": "junior_kx_2down_41_src25",
        "skill_id": "jh_數學2下_TransversalAndAngles",
        "source_anchor_id": "junior_high_math_jh_2_down_4-1_exercise_001_025",
        "stage": "assessment",
        "assessment_position": 1,
        "fields": [("part_1", "number")],
    },
    {
        "order": 26,
        "operation": "junior_kx_2down_41_src26",
        "skill_id": "jh_數學2下_TransversalAndAngles",
        "source_anchor_id": "junior_high_math_jh_2_down_4-1_exercise_002_026",
        "stage": "assessment",
        "assessment_position": 2,
        "fields": [("part_1", "number")],
    },
    {
        "order": 27,
        "operation": "junior_kx_2down_41_src27",
        "skill_id": "jh_數學2下_IdentifyingAndConstructingParallelLines",
        "source_anchor_id": "junior_high_math_jh_2_down_4-1_exercise_003_027",
        "stage": "assessment",
        "assessment_position": 3,
        "fields": [
            ("part_1", "yes_no"),
            ("part_2", "A_B_C"),
            ("part_3", "yes_no"),
            ("part_4", "A_B_C"),
            ("part_5", "number"),
        ],
    },
    {
        "order": 28,
        "operation": "junior_kx_2down_41_src28",
        "skill_id": "jh_數學2下_IdentifyingAndConstructingParallelLines",
        "source_anchor_id": "junior_high_math_jh_2_down_4-1_exercise_004_028",
        "stage": "assessment",
        "assessment_position": 4,
        "fields": [("part_1", "number")],
    },
    {
        "order": 29,
        "operation": "junior_kx_2down_41_src29",
        "skill_id": "jh_數學2下_IdentifyingAndConstructingParallelLines",
        "source_anchor_id": "junior_high_math_jh_2_down_4-1_exercise_005_029",
        "stage": "assessment",
        "assessment_position": 5,
        "fields": [("part_1", "A_B_C"), ("part_2", "A_B_C")],
    },
    {
        "order": 30,
        "operation": "junior_kx_2down_41_src30",
        "skill_id": "jh_數學2下_IdentifyingAndConstructingParallelLines",
        "source_anchor_id": "junior_high_math_jh_2_down_4-1_exercise_006_030",
        "stage": "assessment",
        "assessment_position": 6,
        "fields": [
            ("part_1", "yes_no"),
            ("part_2", "A_B_C"),
            ("part_3", "yes_no"),
            ("part_4", "A_B_C"),
        ],
    },
]

ORDER_TO_META: dict[int, dict[str, Any]] = {m["order"]: m for m in OPERATIONS_META}
OP_TO_META: dict[str, dict[str, Any]] = {m["operation"]: m for m in OPERATIONS_META}


# ---------------------------------------------------------------------------
# Core Helpers
# ---------------------------------------------------------------------------

def _make_rng(order: int, seed: int) -> random.Random:
    digest = hashlib.sha256(f"{_RAW_DOMAIN_KEY}:{order}:{seed}".encode("utf-8")).digest()
    return random.Random(int.from_bytes(digest[:8], "big"))


def _fmt_frac(val: Fraction | int) -> str:
    f = Fraction(val)
    if f.denominator == 1:
        return str(f.numerator)
    return f"{f.numerator}/{f.denominator}"


def _fmt_linear(a: int, b: int, var: str = "x") -> str:
    a_part = var if a == 1 else f"{a}{var}"
    if b == 0:
        return a_part
    if b > 0:
        return f"{a_part} + {b}"
    return f"{a_part} - {-b}"


def _balanced_bool(order: int, seed: int, sub_idx: int = 0) -> bool:
    return ((seed + order * 5 + sub_idx * 11) % 2) == 0


def _balanced_abc(
    rng: random.Random,
    order: int,
    seed: int,
    sub_idx: int,
    correct_text: str,
    distractors: list[str],
) -> tuple[str, list[tuple[str, str]]]:
    """Place correct_text at a balanced A/B/C slot across seeds."""
    d_list = list(distractors)
    rng.shuffle(d_list)
    target_idx = (seed + order * 7 + sub_idx * 13) % 3
    items: list[str] = ["", "", ""]
    items[target_idx] = correct_text
    di = 0
    for i in range(3):
        if i != target_idx:
            items[i] = d_list[di]
            di += 1
    letters = ["A", "B", "C"]
    pairs = [(letters[i], items[i]) for i in range(3)]
    return letters[target_idx], pairs


def _format_abc_lines(pairs: list[tuple[str, str]]) -> str:
    return "\n".join(f"({ltr}) {txt}" for ltr, txt in pairs)


def _make_part(key: str, label: str, mode: str) -> dict[str, Any]:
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
    raise ValueError(f"Unsupported field mode: {mode}")


# ---------------------------------------------------------------------------
# Safe SVG Drawing Primitives
# ---------------------------------------------------------------------------

def _r(v: float) -> str:
    return f"{v:.1f}"


def _esc(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


def _svg_wrap(w: int, h: int, elements: list[str]) -> str:
    bg = f'<rect x="0" y="0" width="{w}" height="{h}" fill="#ffffff" rx="8"/>'
    body = "".join([bg] + elements)
    return f'<svg viewBox="0 0 {w} {h}">{body}</svg>'


def _svg_line(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    stroke: str = "#1e293b",
    width: float = 2.0,
    dash: str | None = None,
) -> str:
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<line x1="{_r(x1)}" y1="{_r(y1)}" x2="{_r(x2)}" y2="{_r(y2)}" '
        f'stroke="{stroke}" stroke-width="{width}" stroke-linecap="round"{extra}/>'
    )


def _svg_text(
    x: float,
    y: float,
    txt: str,
    size: int = 13,
    fill: str = "#0f172a",
    anchor: str = "middle",
    weight: str = "600",
) -> str:
    return (
        f'<text x="{_r(x)}" y="{_r(y)}" font-size="{size}" fill="{fill}" '
        f'text-anchor="{anchor}" dominant-baseline="central" font-weight="{weight}" '
        f'font-family="sans-serif">{_esc(txt)}</text>'
    )


def _svg_dot(cx: float, cy: float, r: float = 3.2, fill: str = "#0f172a") -> str:
    return f'<circle cx="{_r(cx)}" cy="{_r(cy)}" r="{_r(r)}" fill="{fill}"/>'


def _svg_arc(
    cx: float,
    cy: float,
    radius: float,
    deg1: float,
    deg2: float,
    stroke: str = "#2563eb",
    width: float = 1.8,
    fill: str = "none",
) -> str:
    """Draw a CCW math-angle arc (in SVG coords where y goes down, math angle a -> (cos a, -sin a))."""
    span = (deg2 - deg1) % 360.0
    if span <= 0.01:
        return ""
    a1 = math.radians(deg1)
    a2 = math.radians(deg2)
    x1 = cx + radius * math.cos(a1)
    y1 = cy - radius * math.sin(a1)
    x2 = cx + radius * math.cos(a2)
    y2 = cy - radius * math.sin(a2)
    large = 1 if span > 180.0 else 0
    # In SVG coords, increasing math angle is counter-clockwise -> sweep-flag = 0
    d = f"M {_r(x1)} {_r(y1)} A {_r(radius)} {_r(radius)} 0 {large} 0 {_r(x2)} {_r(y2)}"
    return f'<path d="{d}" stroke="{stroke}" stroke-width="{width}" fill="{fill}"/>'


def _svg_right_angle(
    vx: float,
    vy: float,
    deg1: float,
    deg2: float,
    size: float = 11.0,
    stroke: str = "#dc2626",
) -> str:
    a1 = math.radians(deg1)
    a2 = math.radians(deg2)
    p1x, p1y = vx + size * math.cos(a1), vy - size * math.sin(a1)
    p2x, p2y = vx + size * math.cos(a2), vy - size * math.sin(a2)
    p3x, p3y = p1x + size * math.cos(a2), p1y - size * math.sin(a2)
    pts = f"{_r(p1x)},{_r(p1y)} {_r(p3x)},{_r(p3y)} {_r(p2x)},{_r(p2y)}"
    return f'<polyline points="{pts}" fill="none" stroke="{stroke}" stroke-width="1.6"/>'


def _svg_parallel_mark(
    x: float,
    y: float,
    deg: float = 0.0,
    count: int = 1,
    stroke: str = "#2563eb",
) -> str:
    """Draw chevron parallel arrow mark(s) centered at (x, y) pointing along math angle deg."""
    rad = math.radians(deg)
    ux, uy = math.cos(rad), -math.sin(rad)
    nx, ny = -uy, ux
    parts: list[str] = []
    offsets = [0.0] if count == 1 else [-4.0, 4.0]
    for off in offsets:
        cx, cy = x + off * ux, y + off * uy
        tip_x, tip_y = cx + 4.5 * ux, cy + 4.5 * uy
        w1x, w1y = cx - 3.5 * ux + 4.5 * nx, cy - 3.5 * uy + 4.5 * ny
        w2x, w2y = cx - 3.5 * ux - 4.5 * nx, cy - 3.5 * uy - 4.5 * ny
        pts = f"{_r(w1x)},{_r(w1y)} {_r(tip_x)},{_r(tip_y)} {_r(w2x)},{_r(w2y)}"
        parts.append(
            f'<polyline points="{pts}" fill="none" stroke="{stroke}" stroke-width="1.7" stroke-linecap="round"/>'
        )
    return "".join(parts)


def _line_endpoints_in_box(
    px: float,
    py: float,
    deg: float,
    x_min: float,
    x_max: float,
    y_min: float,
    y_max: float,
) -> tuple[float, float, float, float]:
    """Clip infinite line through (px, py) at math angle deg to a bounding box."""
    rad = math.radians(deg)
    dx, dy = math.cos(rad), -math.sin(rad)
    ts: list[float] = []
    if abs(dx) > 1e-9:
        for xb in (x_min, x_max):
            t = (xb - px) / dx
            y = py + t * dy
            if y_min - 1e-6 <= y <= y_max + 1e-6:
                ts.append(t)
    if abs(dy) > 1e-9:
        for yb in (y_min, y_max):
            t = (yb - py) / dy
            x = px + t * dx
            if x_min - 1e-6 <= x <= x_max + 1e-6:
                ts.append(t)
    t_lo, t_hi = min(ts), max(ts)
    return px + t_lo * dx, py + t_lo * dy, px + t_hi * dx, py + t_hi * dy


def _intersect_lines(
    p1x: float, p1y: float, deg1: float, p2x: float, p2y: float, deg2: float
) -> tuple[float, float]:
    r1, r2 = math.radians(deg1), math.radians(deg2)
    dx1, dy1 = math.cos(r1), -math.sin(r1)
    dx2, dy2 = math.cos(r2), -math.sin(r2)
    det = dx1 * (-dy2) - dy1 * (-dx2)
    t = ((p2x - p1x) * (-dy2) - (p2y - p1y) * (-dx2)) / det
    return p1x + t * dx1, p1y + t * dy1


def _sector_label_pos(
    cx: float, cy: float, deg1: float, deg2: float, dist: float = 24.0
) -> tuple[float, float]:
    span = (deg2 - deg1) % 360.0
    mid = math.radians(deg1 + span / 2.0)
    return cx + dist * math.cos(mid), cy - dist * math.sin(mid)


def _draw_two_lines_transversal_8angles(
    line1_deg: float,
    line2_deg: float,
    trans_deg: float,
    labels: dict[str, str],
    parallel_marks: bool = True,
    line_names: tuple[str, str, str] = ("L₁", "L₂", "M"),
    arc_sectors: dict[str, str] | None = None,
) -> str:
    """Draw two lines cut by a transversal with up to 8 sector labels.

    Sector keys:
      Upper intersection (U): 'U_TR', 'U_TL', 'U_BL', 'U_BR'
      Lower intersection (D): 'D_TR', 'D_TL', 'D_BL', 'D_BR'
    where TR is between ray_right (line_deg) and ray_up (trans_deg in (0,180)).
    """
    w, h = 360, 230
    y_u, y_d = 76.0, 158.0
    # Ensure trans_deg is in (20, 160)
    td = trans_deg % 180.0
    cot = math.cos(math.radians(td)) / math.sin(math.radians(td))
    cx_mid = 180.0
    dy_half = (y_d - y_u) / 2.0
    ux = cx_mid + dy_half * cot
    dx = cx_mid - dy_half * cot

    els: list[str] = []
    # Draw lines L1, L2, M
    l1x1, l1y1, l1x2, l1y2 = _line_endpoints_in_box(ux, y_u, line1_deg, 26, 334, 18, 212)
    l2x1, l2y1, l2x2, l2y2 = _line_endpoints_in_box(dx, y_d, line2_deg, 26, 334, 18, 212)
    mx1, my1, mx2, my2 = _line_endpoints_in_box(cx_mid, (y_u + y_d) / 2.0, td, 36, 324, 16, 214)

    els.append(_svg_line(l1x1, l1y1, l1x2, l1y2, "#1e293b", 2.2))
    els.append(_svg_line(l2x1, l2y1, l2x2, l2y2, "#1e293b", 2.2))
    els.append(_svg_line(mx1, my1, mx2, my2, "#0f766e", 2.2))

    if parallel_marks:
        els.append(_svg_parallel_mark(56.0, y_u, line1_deg, 1, "#2563eb"))
        els.append(_svg_parallel_mark(56.0, y_d, line2_deg, 1, "#2563eb"))

    # Line labels
    els.append(_svg_text(344, l1y2 if l1x2 > l1x1 else l1y1, line_names[0], 13, "#1e293b", "middle"))
    els.append(_svg_text(344, l2y2 if l2x2 > l2x1 else l2y1, line_names[1], 13, "#1e293b", "middle"))
    top_mx, top_my = (mx1, my1) if my1 < my2 else (mx2, my2)
    els.append(_svg_text(top_mx + (14 if td < 90 else -14), max(14, top_my + 4), line_names[2], 13, "#0f766e"))

    # Helper for 4 sectors around (cx, cy) with line angle ld and transversal angle td
    def sector_angles(ld: float) -> dict[str, tuple[float, float]]:
        ld_n = ld % 360.0
        ld_opp = (ld + 180.0) % 360.0
        td_opp = (td + 180.0) % 360.0
        return {
            "TR": (ld_n, td),
            "TL": (td, ld_opp),
            "BL": (ld_opp, td_opp),
            "BR": (td_opp, ld_n),
        }

    arc_map = arc_sectors or {}
    for prefix, cx, cy, ld in (("U", ux, y_u, line1_deg), ("D", dx, y_d, line2_deg)):
        s_map = sector_angles(ld)
        for pos, (a1, a2) in s_map.items():
            key = f"{prefix}_{pos}"
            span = (a2 - a1) % 360.0
            if key in arc_map:
                rad_arc = 18.0 if span >= 55 else 22.0
                els.append(_svg_arc(cx, cy, rad_arc, a1, a2, arc_map[key], 2.0))
            if key in labels:
                dist = 27.0 if span >= 65 else 33.0
                lx, ly = _sector_label_pos(cx, cy, a1, a2, dist)
                color = arc_map.get(key, "#0f172a")
                els.append(_svg_text(lx, ly, labels[key], 12, color))

    return _svg_wrap(w, h, els)


# ---------------------------------------------------------------------------
# Individual Operation Generators (Orders 3..30)
# ---------------------------------------------------------------------------

def _gen_op03(order: int, seed: int, rng: random.Random) -> dict[str, Any]:
    """Order 3: Rectangle opposite/adjacent sides parallel & shared perpendicular reason."""
    quad_sets = [("A", "B", "C", "D"), ("P", "Q", "R", "S"), ("E", "F", "G", "H"), ("M", "N", "P", "Q")]
    v0, v1, v2, v3 = quad_sets[(seed + rng.randint(0, 3)) % len(quad_sets)]
    w_cm = rng.randint(7, 14)
    h_cm = rng.randint(4, w_cm - 2)
    is_opposite = _balanced_bool(order, seed, 0)
    pair_flip = rng.randint(0, 1)

    if is_opposite:
        if pair_flip == 0:
            side1, side2, shared = f"{v0}{v1}", f"{v3}{v2}", f"{v0}{v3}"
            hl_segs = [(0, 1), (3, 2)]
        else:
            side1, side2, shared = f"{v0}{v3}", f"{v1}{v2}", f"{v0}{v1}"
            hl_segs = [(0, 3), (1, 2)]
        ans1 = "是"
        correct_reason = f"兩邊同時垂直於同一條邊（例如皆垂直於 {shared}），因此互相平行"
        distractors = [
            f"長方形的四條邊長度全部相等，所以 {side1} 與 {side2} 平行",
            f"{side1} 與 {side2} 的夾角為 90°，因此互相平行",
        ]
    else:
        if pair_flip == 0:
            side1, side2, corner = f"{v0}{v1}", f"{v1}{v2}", v1
            hl_segs = [(0, 1), (1, 2)]
        else:
            side1, side2, corner = f"{v0}{v3}", f"{v3}{v2}", v3
            hl_segs = [(0, 3), (3, 2)]
        ans1 = "否"
        correct_reason = f"兩邊為相鄰邊，在頂點 {corner} 相交且夾角為 90°（互相垂直），並非平行"
        distractors = [
            f"因為 {side1} 與 {side2} 同時垂直於對角線，所以不平行",
            f"因為長方形的四個內角不相等，所以 {side1} 與 {side2} 不平行",
        ]

    ans2, opt_pairs = _balanced_abc(rng, order, seed, 1, correct_reason, distractors)

    # SVG: rectangle v0(top-left), v1(top-right), v2(bottom-right), v3(bottom-left)
    w, h = 360, 200
    rx, ry = 85.0, 44.0
    rw = 190.0
    rh = max(86.0, min(116.0, rw * (h_cm / w_cm)))
    ry = (h - rh) / 2.0
    pts = [(rx, ry), (rx + rw, ry), (rx + rw, ry + rh), (rx, ry + rh)]
    els: list[str] = []
    # Edges
    for i in range(4):
        j = (i + 1) % 4
        is_hl = (i, j) in hl_segs or (j, i) in hl_segs
        els.append(
            _svg_line(
                pts[i][0],
                pts[i][1],
                pts[j][0],
                pts[j][1],
                "#2563eb" if is_hl else "#334155",
                3.2 if is_hl else 2.0,
            )
        )
    # 4 right-angle marks
    els.append(_svg_right_angle(pts[0][0], pts[0][1], 0, 270))
    els.append(_svg_right_angle(pts[1][0], pts[1][1], 180, 270))
    els.append(_svg_right_angle(pts[2][0], pts[2][1], 90, 180))
    els.append(_svg_right_angle(pts[3][0], pts[3][1], 0, 90))
    # Vertex labels
    lbl_offsets = [(-16, -12), (16, -12), (16, 14), (-16, 14)]
    for (px, py), (ox, oy), name in zip(pts, lbl_offsets, (v0, v1, v2, v3)):
        els.append(_svg_dot(px, py, 3.0))
        els.append(_svg_text(px + ox, py + oy, name, 14, "#0f172a"))

    svg = _svg_wrap(w, h, els)
    q = (
        f"如圖，四邊形 {v0}{v1}{v2}{v3} 是一個長 {w_cm} 公分、寬 {h_cm} 公分的長方形（四個內角皆為 90°）。\n"
        f"(1) 請判斷邊 {side1} 與邊 {side2} 是否互相平行？\n"
        f"(2) 請選出最正確的理由：\n{_format_abc_lines(opt_pairs)}"
    )
    parts = [
        _make_part("part_1", f"邊 {side1} 與邊 {side2} 是否平行", "yes_no"),
        _make_part("part_2", "選擇正確理由", "A_B_C"),
    ]
    sol = [
        f"長方形 {v0}{v1}{v2}{v3} 的四個內角皆為 90°。",
        (
            f"邊 {side1} 與邊 {side2} 是長方形的對邊，皆垂直於鄰邊 {shared}；在同一平面上，同時垂直於同一直線的兩條相異直線互相平行，故選「是」與 ({ans2})。"
            if is_opposite
            else f"邊 {side1} 與邊 {side2} 是長方形的鄰邊，交於頂點 {corner} 且互相垂直（夾角 90°），不可能平行，故選「否」與 ({ans2})。"
        ),
    ]
    return {
        "question": q,
        "answer": {"part_1": ans1, "part_2": ans2},
        "parts": parts,
        "reference_solution": sol,
        "svg": svg,
    }


def _gen_op04(order: int, seed: int, rng: random.Random) -> dict[str, Any]:
    """Order 4: Parallel lines, 3 vertices on L1, shared base on L2 -> equal triangle areas."""
    base_pairs = [("B", "C"), ("D", "E"), ("M", "N")]
    top_triples = [("A", "P", "Q"), ("P", "Q", "R"), ("X", "Y", "Z")]
    b1, b2 = base_pairs[seed % len(base_pairs)]
    t1, t2, t3 = top_triples[(seed + 1) % len(top_triples)]
    base_len = rng.randint(6, 12)
    dist_h = rng.randint(4, 10)

    c1 = f"△{t1}{b1}{b2}、△{t2}{b1}{b2}、△{t3}{b1}{b2} 的面積完全相等"
    d1 = [
        f"△{t1}{b1}{b2} 的面積最大，因為頂點 {t1} 離底邊最遠",
        f"△{t2}{b1}{b2} 的面積最大，因為它最接近等腰三角形",
    ]
    ans1, p1_opts = _balanced_abc(rng, order, seed, 0, c1, d1)

    c2 = f"三個三角形共用同一底邊 {b1}{b2}，且平行線間處處距離相等，因此同底等高"
    d2 = [
        "三個三角形的三邊長完全相同，因此彼此全等",
        "三個三角形的周長完全相等，因此面積相等",
    ]
    ans2, p2_opts = _balanced_abc(rng, order, seed, 1, c2, d2)

    # SVG
    w, h = 360, 210
    y1, y2 = 54.0, 158.0
    bx1, bx2 = 126.0, 234.0
    tx1 = float(rng.randint(58, 96))
    tx2 = float(rng.randint(155, 205))
    tx3 = float(rng.randint(262, 304))

    els: list[str] = [
        _svg_line(24, y1, 336, y1, "#1e293b", 2.0),
        _svg_line(24, y2, 336, y2, "#1e293b", 2.0),
        _svg_parallel_mark(42, y1, 0, 1, "#2563eb"),
        _svg_parallel_mark(42, y2, 0, 1, "#2563eb"),
        _svg_text(346, y1, "L₁", 13, "#1e293b"),
        _svg_text(346, y2, "L₂", 13, "#1e293b"),
    ]
    colors = ["#2563eb", "#059669", "#d97706"]
    for tx, nm, col in ((tx1, t1, colors[0]), (tx2, t2, colors[1]), (tx3, t3, colors[2])):
        els.append(_svg_line(tx, y1, bx1, y2, col, 1.9))
        els.append(_svg_line(tx, y1, bx2, y2, col, 1.9))
        els.append(_svg_dot(tx, y1, 3.3, col))
        els.append(_svg_text(tx, y1 - 15, nm, 14, col))

    els.append(_svg_line(bx1, y2, bx2, y2, "#0f172a", 3.2))
    els.append(_svg_dot(bx1, y2, 3.5))
    els.append(_svg_dot(bx2, y2, 3.5))
    els.append(_svg_text(bx1, y2 + 18, b1, 14, "#0f172a"))
    els.append(_svg_text(bx2, y2 + 18, b2, 14, "#0f172a"))

    svg = _svg_wrap(w, h, els)
    area_val = Fraction(base_len * dist_h, 2)
    q = (
        f"如圖，直線 L₁ ∥ L₂，兩平行線間的距離為 {dist_h} 公分。\n"
        f"點 {t1}、{t2}、{t3} 在直線 L₁ 上，底邊 {b1}{b2} 在直線 L₂ 上且長度為 {base_len} 公分。\n"
        f"(1) 比較 △{t1}{b1}{b2}、△{t2}{b1}{b2}、△{t3}{b1}{b2} 的面積大小關係：\n{_format_abc_lines(p1_opts)}\n"
        f"(2) 請選出最正確的理由：\n{_format_abc_lines(p2_opts)}"
    )
    parts = [
        _make_part("part_1", "面積大小關係", "A_B_C"),
        _make_part("part_2", "選擇正確理由", "A_B_C"),
    ]
    sol = [
        f"因為 L₁ ∥ L₂，平行線間的垂直距離處處相等，所以三個三角形的高都是 {dist_h} 公分。",
        f"又三個三角形共用同一個底邊 {b1}{b2}（長 {base_len} 公分），面積皆為 1/2 × {base_len} × {dist_h} = {_fmt_frac(area_val)} 平方公分。",
        f"因此三個三角形面積完全相等，理由為「同底等高」，故選 ({ans1}) 與 ({ans2})。",
    ]
    return {
        "question": q,
        "answer": {"part_1": ans1, "part_2": ans2},
        "parts": parts,
        "reference_solution": sol,
        "svg": svg,
    }


def _gen_op05(order: int, seed: int, rng: random.Random) -> dict[str, Any]:
    """Order 5: Two possibly nonparallel lines + transversal, 8 numbered angles -> corresponding, alt-int, same-side-int."""
    # Non-parallel lines for generality
    l1_deg = float(rng.choice([-7, -5, 4, 6, 8]))
    l2_deg = float(rng.choice([-8, -4, 5, 7]))
    if abs(l1_deg - l2_deg) < 4:
        l2_deg = -l1_deg
    trans_deg = float(rng.choice([58, 64, 70, 110, 116, 122]))

    # Numbering permutation: rotate starting quadrant for upper (1..4) and lower (5..8)
    quads = ["TR", "TL", "BL", "BR"]
    rot = seed % 4
    order_q = quads[rot:] + quads[:rot]
    u_num = {q: i + 1 for i, q in enumerate(order_q)}
    d_num = {q: i + 5 for i, q in enumerate(order_q)}
    num_to_loc: dict[int, tuple[str, str]] = {}
    labels: dict[str, str] = {}
    for q in quads:
        labels[f"U_{q}"] = str(u_num[q])
        labels[f"D_{q}"] = str(d_num[q])
        num_to_loc[u_num[q]] = ("U", q)
        num_to_loc[d_num[q]] = ("D", q)

    # Interior sectors: (U, BL), (U, BR), (D, TL), (D, TR)
    # 1. Corresponding angle: pick any angle from 1..8
    q1_ang = rng.randint(1, 8)
    lv1, pos1 = num_to_loc[q1_ang]
    ans1 = d_num[pos1] if lv1 == "U" else u_num[pos1]

    # 2. Alternate interior angle: pick from interior angles
    alt_int_map = {
        u_num["BL"]: d_num["TR"],
        u_num["BR"]: d_num["TL"],
        d_num["TR"]: u_num["BL"],
        d_num["TL"]: u_num["BR"],
    }
    q2_ang = rng.choice(list(alt_int_map.keys()))
    ans2 = alt_int_map[q2_ang]

    # 3. Same-side interior angle: pick from interior angles (prefer different from q2_ang)
    same_int_map = {
        u_num["BL"]: d_num["TL"],
        u_num["BR"]: d_num["TR"],
        d_num["TL"]: u_num["BL"],
        d_num["TR"]: u_num["BR"],
    }
    cands3 = [k for k in same_int_map if k != q2_ang]
    q3_ang = rng.choice(cands3)
    ans3 = same_int_map[q3_ang]

    svg = _draw_two_lines_transversal_8angles(l1_deg, l2_deg, trans_deg, labels, parallel_marks=False)
    q = (
        f"如圖，直線 L₁、L₂ 被截線 M 所截，形成 ∠1 到 ∠8 共八個角（數字標示於各角內部）。請依圖填入對應的角編號（僅填數字）：\n"
        f"(1) ∠{q1_ang} 的同位角是 ∠？\n"
        f"(2) ∠{q2_ang} 的內錯角是 ∠？\n"
        f"(3) ∠{q3_ang} 的同側內角是 ∠？"
    )
    parts = [
        _make_part("part_1", f"∠{q1_ang} 的同位角編號", "number"),
        _make_part("part_2", f"∠{q2_ang} 的內錯角編號", "number"),
        _make_part("part_3", f"∠{q3_ang} 的同側內角編號", "number"),
    ]
    sol = [
        f"同位角位於截線 M 同側且與 L₁、L₂ 相對位置相同，故 ∠{q1_ang} 的同位角為 ∠{ans1}。",
        f"內錯角位於 L₁、L₂ 兩線之間且在截線 M 的異側，故 ∠{q2_ang} 的內錯角為 ∠{ans2}。",
        f"同側內角位於 L₁、L₂ 兩線之間且在截線 M 的同側，故 ∠{q3_ang} 的同側內角為 ∠{ans3}。",
    ]
    return {
        "question": q,
        "answer": {"part_1": str(ans1), "part_2": str(ans2), "part_3": str(ans3)},
        "parts": parts,
        "reference_solution": sol,
        "svg": svg,
    }


def _gen_op06(order: int, seed: int, rng: random.Random) -> dict[str, Any]:
    """Order 6: Given one corresponding angle equality on L1||L2, justify 3 other corresponding equalities."""
    trans_deg = float(rng.choice([56, 62, 68, 112, 118, 124]))
    quads = ["TR", "TL", "BL", "BR"]
    rot = seed % 4
    order_q = quads[rot:] + quads[:rot]
    u_num = {q: i + 1 for i, q in enumerate(order_q)}
    d_num = {q: i + 5 for i, q in enumerate(order_q)}
    labels = {}
    for q in quads:
        labels[f"U_{q}"] = str(u_num[q])
        labels[f"D_{q}"] = str(d_num[q])

    # Given corresponding pair: idx 0 in order_q
    q0, q1, q2, q3 = order_q[0], order_q[1], order_q[2], order_q[3]
    # q0 and q2 are vertical; q1 is adjacent (supplementary) to q0; q3 is vertical to q1
    g_u, g_d = u_num[q0], d_num[q0]
    v_u, v_d = u_num[q2], d_num[q2]
    s_u, s_d = u_num[q1], d_num[q1]
    sv_u, sv_d = u_num[q3], d_num[q3]

    ans1, p1_opts = _balanced_abc(
        rng,
        order,
        seed,
        0,
        f"對頂角相等（∠{v_u} = ∠{g_u} 且 ∠{v_d} = ∠{g_d}）",
        [
            "兩角互為餘角（和為 90°）",
            "三角形內角和為 180°",
        ],
    )
    ans2, p2_opts = _balanced_abc(
        rng,
        order,
        seed,
        1,
        f"平角為 180°（鄰角互補，∠{s_u} = 180° - ∠{g_u} 且 ∠{s_d} = 180° - ∠{g_d}）",
        [
            f"∠{s_u} 與 ∠{g_u} 是對頂角",
            "平行線間的距離處處相等",
        ],
    )
    ans3, p3_opts = _balanced_abc(
        rng,
        order,
        seed,
        2,
        f"由 (2) 已得 ∠{s_u} = ∠{s_d}，再由對頂角相等推得 ∠{sv_u} = ∠{sv_d}",
        [
            f"∠{sv_u} 與 ∠{s_u} 互為餘角（和為 90°）",
            "兩直線互相垂直",
        ],
    )

    svg = _draw_two_lines_transversal_8angles(0.0, 0.0, trans_deg, labels, parallel_marks=True)
    q = (
        f"如圖，直線 L₁ ∥ L₂，截線 M 交 L₁、L₂ 形成 ∠1 到 ∠8，已知其中一組同位角 ∠{g_u} = ∠{g_d}。\n"
        f"請依序選出推得其餘三組同位角相等的正確理由：\n"
        f"(1) 推得 ∠{v_u} = ∠{v_d} 的理由：\n{_format_abc_lines(p1_opts)}\n"
        f"(2) 推得 ∠{s_u} = ∠{s_d} 的理由：\n{_format_abc_lines(p2_opts)}\n"
        f"(3) 推得 ∠{sv_u} = ∠{sv_d} 的理由：\n{_format_abc_lines(p3_opts)}"
    )
    parts = [
        _make_part("part_1", f"推得 ∠{v_u} = ∠{v_d} 的理由", "A_B_C"),
        _make_part("part_2", f"推得 ∠{s_u} = ∠{s_d} 的理由", "A_B_C"),
        _make_part("part_3", f"推得 ∠{sv_u} = ∠{sv_d} 的理由", "A_B_C"),
    ]
    sol = [
        f"(1) ∠{v_u} 與 ∠{g_u}、∠{v_d} 與 ∠{g_d} 分別為對頂角，由對頂角相等及已知 ∠{g_u} = ∠{g_d}，可得 ∠{v_u} = ∠{v_d}，選 ({ans1})。",
        f"(2) ∠{s_u} 與 ∠{g_u} 互補、∠{s_d} 與 ∠{g_d} 互補，由平角為 180° 得 ∠{s_u} = 180° - ∠{g_u} = 180° - ∠{g_d} = ∠{s_d}，選 ({ans2})。",
        f"(3) ∠{sv_u} 與 ∠{s_u}、∠{sv_d} 與 ∠{s_d} 為對頂角，由 (2) 與對頂角相等得 ∠{sv_u} = ∠{sv_d}，選 ({ans3})。",
    ]
    return {
        "question": q,
        "answer": {"part_1": ans1, "part_2": ans2, "part_3": ans3},
        "parts": parts,
        "reference_solution": sol,
        "svg": svg,
    }


def _gen_op07(order: int, seed: int, rng: random.Random) -> dict[str, Any]:
    """Order 7: L1||L2 cut by transversal, 8 labeled angles, 1 known -> find other 7."""
    lean_right = (seed % 2 == 0)
    acute = rng.randint(34, 76)
    trans_deg = float(acute if lean_right else 180 - acute)
    # Standard fixed labeling: upper TR=1, TL=2, BL=3, BR=4; lower TR=5, TL=6, BL=7, BR=8
    pos_map = {
        1: ("U", "TR"), 2: ("U", "TL"), 3: ("U", "BL"), 4: ("U", "BR"),
        5: ("D", "TR"), 6: ("D", "TL"), 7: ("D", "BL"), 8: ("D", "BR"),
    }
    # If lean_right (trans_deg = acute < 90): TR and BL are acute; TL and BR are obtuse
    # If not lean_right (trans_deg = 180 - acute > 90): TR and BL are obtuse; TL and BR are acute
    ang_vals: dict[int, int] = {}
    for k, (_, pos) in pos_map.items():
        if pos in ("TR", "BL"):
            ang_vals[k] = acute if lean_right else (180 - acute)
        else:
            ang_vals[k] = (180 - acute) if lean_right else acute

    given_k = (seed % 8) + 1
    given_val = ang_vals[given_k]
    ask_ks = [k for k in range(1, 9) if k != given_k]

    labels = {f"{lv}_{pos}": str(k) for k, (lv, pos) in pos_map.items()}
    glv, gpos = pos_map[given_k]
    svg = _draw_two_lines_transversal_8angles(
        0.0, 0.0, trans_deg, labels, parallel_marks=True, arc_sectors={f"{glv}_{gpos}": "#dc2626"}
    )

    ask_str = "、".join(f"∠{k}" for k in ask_ks)
    q = (
        f"如圖，直線 L₁ ∥ L₂，被截線 M 所截形成 ∠1 到 ∠8。\n"
        f"已知 ∠{given_k} = {given_val}°，請依序求出其餘七個角（{ask_str}）的度數（僅填數字）。"
    )
    ans = {f"part_{i + 1}": str(ang_vals[k]) for i, k in enumerate(ask_ks)}
    parts = [_make_part(f"part_{i + 1}", f"∠{k} 的度數（度）", "number") for i, k in enumerate(ask_ks)]
    supp = 180 - given_val
    same_grp = [f"∠{k}" for k in ask_ks if ang_vals[k] == given_val]
    supp_grp = [f"∠{k}" for k in ask_ks if ang_vals[k] == supp]
    sol = [
        f"因為 L₁ ∥ L₂，同位角相等、內錯角相等、對頂角相等，所以 {' = '.join(same_grp)} = ∠{given_k} = {given_val}°。",
        f"其餘角皆與 ∠{given_k} 互補（鄰角互補或同側內角互補），度數為 180° - {given_val}° = {supp}°，即 {' = '.join(supp_grp)} = {supp}°。",
    ]
    return {
        "question": q,
        "answer": ans,
        "parts": parts,
        "reference_solution": sol,
        "svg": svg,
    }


def _gen_op08(order: int, seed: int, rng: random.Random) -> dict[str, Any]:
    """Order 8: Parallel lines with transversal sloping opposite direction; find 1 corresponding & 1 supplementary."""
    acute = rng.randint(36, 74)
    # Sloping opposite direction (top-left to bottom-right => math angle 180 - acute)
    trans_deg = float(180 - acute)
    # Vary which angle is given (either acute TL/BR or obtuse TR/BL)
    use_obtuse = (seed % 2 == 0)
    if use_obtuse:
        g_pos = rng.choice(["TR", "BL"])
        g_val = 180 - acute
    else:
        g_pos = rng.choice(["TL", "BR"])
        g_val = acute

    # Corresponding angle at opposite line, same pos
    g_lv = "U" if (seed % 3 != 0) else "D"
    o_lv = "D" if g_lv == "U" else "U"
    adj_map = {"TR": "TL", "TL": "TR", "BL": "BR", "BR": "BL"}
    supp_pos = adj_map[g_pos]

    ans1 = g_val
    ans2 = 180 - g_val

    labels = {
        f"{g_lv}_{g_pos}": "∠1",
        f"{o_lv}_{g_pos}": "∠2",
        f"{o_lv}_{supp_pos}": "∠3",
    }
    arcs = {
        f"{g_lv}_{g_pos}": "#dc2626",
        f"{o_lv}_{g_pos}": "#2563eb",
        f"{o_lv}_{supp_pos}": "#059669",
    }
    svg = _draw_two_lines_transversal_8angles(0.0, 0.0, trans_deg, labels, parallel_marks=True, arc_sectors=arcs)
    q = (
        f"如圖，直線 L₁ ∥ L₂，截線 M 由左上向右下斜交 L₁、L₂。\n"
        f"已知 ∠1 = {g_val}°，請分別求出 ∠2 與 ∠3 的度數（僅填數字）。"
    )
    parts = [
        _make_part("part_1", "∠2 的度數（度）", "number"),
        _make_part("part_2", "∠3 的度數（度）", "number"),
    ]
    sol = [
        f"因為 L₁ ∥ L₂，∠2 與 ∠1 為同位角，所以 ∠2 = ∠1 = {ans1}°。",
        f"∠3 與 ∠2 互為鄰角（平角為 180°），所以 ∠3 = 180° - {ans1}° = {ans2}°。",
    ]
    return {
        "question": q,
        "answer": {"part_1": str(ans1), "part_2": str(ans2)},
        "parts": parts,
        "reference_solution": sol,
        "svg": svg,
    }


def _gen_op09(order: int, seed: int, rng: random.Random) -> dict[str, Any]:
    """Order 9: L1||L2 cut by two transversals, one perpendicular; given 1 angle + perp -> find 4 angles."""
    acute = rng.randint(38, 72)
    lean_right = (seed % 2 == 0)
    m2_deg = float(acute if lean_right else 180 - acute)
    given_is_obtuse = (seed % 3 == 0)
    g_val = (180 - acute) if given_is_obtuse else acute
    s_val = 180 - g_val

    w, h = 360, 225
    y1, y2 = 72.0, 158.0
    x_m1 = 105.0
    cx_m2 = 242.0
    cot = math.cos(math.radians(m2_deg)) / math.sin(math.radians(m2_deg))
    dy_half = (y2 - y1) / 2.0
    ux2, dx2 = cx_m2 + dy_half * cot, cx_m2 - dy_half * cot

    m2x1, m2y1, m2x2, m2y2 = _line_endpoints_in_box(cx_m2, (y1 + y2) / 2.0, m2_deg, 150, 336, 18, 210)
    els: list[str] = [
        _svg_line(24, y1, 336, y1, "#1e293b", 2.2),
        _svg_line(24, y2, 336, y2, "#1e293b", 2.2),
        _svg_parallel_mark(48, y1, 0, 1, "#2563eb"),
        _svg_parallel_mark(48, y2, 0, 1, "#2563eb"),
        _svg_line(x_m1, 20, x_m1, 208, "#0f766e", 2.2),
        _svg_line(m2x1, m2y1, m2x2, m2y2, "#7c3aed", 2.2),
        _svg_right_angle(x_m1, y1, 0, 270, 11.0, "#dc2626"),
        _svg_text(346, y1, "L₁", 13, "#1e293b"),
        _svg_text(346, y2, "L₂", 13, "#1e293b"),
        _svg_text(x_m1, 12, "M₁", 13, "#0f766e"),
        _svg_text((m2x1 if m2y1 < m2y2 else m2x2) + 12, 14, "M₂", 13, "#7c3aed"),
    ]

    # ∠1 at M1 ∩ L2 (bottom-right sector -> 90°)
    els.append(_svg_arc(x_m1, y2, 16, 0, 90, "#2563eb", 1.8))
    els.append(_svg_text(x_m1 + 22, y2 - 20, "∠1", 12, "#2563eb"))

    # Sectors on M2
    def sec(ld: float, td: float) -> dict[str, tuple[float, float]]:
        return {
            "TR": (ld, td),
            "TL": (td, 180.0),
            "BL": (180.0, td + 180.0),
            "BR": (td + 180.0, 360.0),
        }

    s_map = sec(0.0, m2_deg)
    # Decide given sector on upper intersection of M2
    if lean_right:
        g_pos = "TL" if given_is_obtuse else "TR"
    else:
        g_pos = "TR" if given_is_obtuse else "TL"
    # Corresponding on lower = g_pos (-> g_val)
    # Same-side interior or adjacent on lower = opposite horizontal
    opp_h = {"TR": "TL", "TL": "TR", "BL": "BR", "BR": "BL"}
    opp_v = {"TR": "BL", "TL": "BR", "BL": "TR", "BR": "TL"}
    p2_pos = g_pos        # on D -> g_val (corresponding)
    p3_pos = opp_h[g_pos] # on D -> s_val (supplementary)
    p4_pos = opp_v[g_pos] # on U -> g_val (vertical to given)

    for cx, cy, pos, lbl, col in (
        (ux2, y1, g_pos, f"{g_val}°", "#dc2626"),
        (dx2, y2, p2_pos, "∠2", "#2563eb"),
        (dx2, y2, p3_pos, "∠3", "#059669"),
        (ux2, y1, p4_pos, "∠4", "#d97706"),
    ):
        a1, a2 = s_map[pos]
        span = (a2 - a1) % 360.0
        els.append(_svg_arc(cx, cy, 17 if span >= 55 else 21, a1, a2, col, 1.8))
        lx, ly = _sector_label_pos(cx, cy, a1, a2, 29 if span >= 65 else 35)
        els.append(_svg_text(lx, ly, lbl, 12, col))

    svg = _svg_wrap(w, h, els)
    q = (
        f"如圖，直線 L₁ ∥ L₂，被截線 M₁、M₂ 所截，且 M₁ ⊥ L₁。\n"
        f"已知截線 M₂ 與 L₁ 的一個夾角為 {g_val}°（如圖標示），請依序求出 ∠1、∠2、∠3、∠4 的度數（僅填數字）。"
    )
    ans = {"part_1": "90", "part_2": str(g_val), "part_3": str(s_val), "part_4": str(g_val)}
    parts = [
        _make_part("part_1", "∠1 的度數（度）", "number"),
        _make_part("part_2", "∠2 的度數（度）", "number"),
        _make_part("part_3", "∠3 的度數（度）", "number"),
        _make_part("part_4", "∠4 的度數（度）", "number"),
    ]
    sol = [
        "因為 L₁ ∥ L₂ 且 M₁ ⊥ L₁，所以 M₁ ⊥ L₂，故 ∠1 = 90°。",
        f"∠2 與已知 {g_val}° 的角為同位角，故 ∠2 = {g_val}°。",
        f"∠3 與 ∠2 互為鄰角（平角 180°），故 ∠3 = 180° - {g_val}° = {s_val}°。",
        f"∠4 與已知 {g_val}° 的角為對頂角，故 ∠4 = {g_val}°。",
    ]
    return {
        "question": q,
        "answer": ans,
        "parts": parts,
        "reference_solution": sol,
        "svg": svg,
    }


def _gen_op10(order: int, seed: int, rng: random.Random) -> dict[str, Any]:
    """Order 10: L1||L2 with two independently sloped transversals; given 1 angle each -> find 3 angles."""
    a1 = rng.randint(46, 76)
    a2 = rng.randint(46, 76)
    while abs(a1 - a2) < 6:
        a2 = rng.randint(46, 76)

    # M1 leans right (angle a1), M2 leans left (angle 180 - a2) so they never cross in middle
    d1 = float(a1)
    d2 = float(180 - a2)
    v1 = a1 if (seed % 2 == 0) else (180 - a1)
    v2 = a2 if (seed % 3 == 0) else (180 - a2)

    w, h = 360, 225
    y1, y2 = 72.0, 158.0
    dy_half = (y2 - y1) / 2.0
    cx1, cx2 = 112.0, 248.0
    cot1 = math.cos(math.radians(d1)) / math.sin(math.radians(d1))
    cot2 = math.cos(math.radians(d2)) / math.sin(math.radians(d2))
    u1x, d1x = cx1 + dy_half * cot1, cx1 - dy_half * cot1
    u2x, d2x = cx2 + dy_half * cot2, cx2 - dy_half * cot2

    m1x1, m1y1, m1x2, m1y2 = _line_endpoints_in_box(cx1, (y1 + y2) / 2.0, d1, 30, 195, 18, 210)
    m2x1, m2y1, m2x2, m2y2 = _line_endpoints_in_box(cx2, (y1 + y2) / 2.0, d2, 165, 332, 18, 210)

    els: list[str] = [
        _svg_line(20, y1, 340, y1, "#1e293b", 2.2),
        _svg_line(20, y2, 340, y2, "#1e293b", 2.2),
        _svg_parallel_mark(36, y1, 0, 1, "#2563eb"),
        _svg_parallel_mark(36, y2, 0, 1, "#2563eb"),
        _svg_line(m1x1, m1y1, m1x2, m1y2, "#0f766e", 2.2),
        _svg_line(m2x1, m2y1, m2x2, m2y2, "#7c3aed", 2.2),
        _svg_text(349, y1, "L₁", 13, "#1e293b"),
        _svg_text(349, y2, "L₂", 13, "#1e293b"),
        _svg_text((m1x1 if m1y1 < m1y2 else m1x2) + 12, 14, "M₁", 12, "#0f766e"),
        _svg_text((m2x1 if m2y1 < m2y2 else m2x2) - 12, 14, "M₂", 12, "#7c3aed"),
    ]

    def sec(td: float) -> dict[str, tuple[float, float]]:
        return {"TR": (0.0, td), "TL": (td, 180.0), "BL": (180.0, td + 180.0), "BR": (td + 180.0, 360.0)}

    s1, s2 = sec(d1), sec(d2)
    # On M1 (leans right: TR/BL = a1, TL/BR = 180-a1)
    g1_pos = "TR" if v1 == a1 else "TL"
    # ∠1 on M1 lower: same-side/supplementary to g1 -> 180 - v1
    p1_pos = "TL" if g1_pos == "TR" else "TR"
    ans1 = 180 - v1

    # On M2 (leans left: TL/BR = a2, TR/BL = 180-a2)
    g2_pos = "TL" if v2 == a2 else "TR"
    # ∠2 on M2 lower: corresponding -> v2
    p2_pos = g2_pos
    ans2 = v2
    # ∠3 on M2 lower: adjacent supplementary -> 180 - v2
    p3_pos = "TR" if g2_pos == "TL" else "TL"
    ans3 = 180 - v2

    items = [
        (u1x, y1, s1[g1_pos], f"{v1}°", "#dc2626"),
        (d1x, y2, s1[p1_pos], "∠1", "#2563eb"),
        (u2x, y1, s2[g2_pos], f"{v2}°", "#dc2626"),
        (d2x, y2, s2[p2_pos], "∠2", "#059669"),
        (d2x, y2, s2[p3_pos], "∠3", "#d97706"),
    ]
    for cx, cy, (sa, sb), lbl, col in items:
        span = (sb - sa) % 360.0
        els.append(_svg_arc(cx, cy, 16 if span >= 55 else 20, sa, sb, col, 1.8))
        lx, ly = _sector_label_pos(cx, cy, sa, sb, 28 if span >= 65 else 34)
        els.append(_svg_text(lx, ly, lbl, 12, col))

    svg = _svg_wrap(w, h, els)
    q = (
        f"如圖，直線 L₁ ∥ L₂，被兩條不同斜率的截線 M₁、M₂ 所截。\n"
        f"已知 M₁ 與 L₁ 的夾角為 {v1}°，M₂ 與 L₁ 的夾角為 {v2}°（如圖標示），請依序求出 ∠1、∠2、∠3 的度數（僅填數字）。"
    )
    parts = [
        _make_part("part_1", "∠1 的度數（度）", "number"),
        _make_part("part_2", "∠2 的度數（度）", "number"),
        _make_part("part_3", "∠3 的度數（度）", "number"),
    ]
    sol = [
        f"在截線 M₁ 上，由 L₁ ∥ L₂ 可知與 {v1}° 的同位角為 {v1}°，而 ∠1 與其互補，故 ∠1 = 180° - {v1}° = {ans1}°。",
        f"在截線 M₂ 上，由 L₁ ∥ L₂ 可知 ∠2 與 {v2}° 為同位角，故 ∠2 = {ans2}°。",
        f"∠3 與 ∠2 互為鄰角（平角 180°），故 ∠3 = 180° - {ans2}° = {ans3}°。",
    ]
    return {
        "question": q,
        "answer": {"part_1": str(ans1), "part_2": str(ans2), "part_3": str(ans3)},
        "parts": parts,
        "reference_solution": sol,
        "svg": svg,
    }


def _draw_two_parallel_pairs_grid(
    m_deg: float,
    labels_by_node: list[tuple[str, str, str, str]],
    parallel_marks: bool = True,
) -> str:
    """Draw L1||L2 (horizontal) and M1||M2 (angle m_deg).

    nodes: 'UL'(L1∩M1), 'UR'(L1∩M2), 'DL'(L2∩M1), 'DR'(L2∩M2)
    labels_by_node: list of (node_key, sector_pos, label_text, color)
    """
    w, h = 360, 230
    y1, y2 = 76.0, 158.0
    dy_half = (y2 - y1) / 2.0
    cot = math.cos(math.radians(m_deg)) / math.sin(math.radians(m_deg))
    cx1, cx2 = 128.0, 236.0
    nodes = {
        "UL": (cx1 + dy_half * cot, y1),
        "DL": (cx1 - dy_half * cot, y2),
        "UR": (cx2 + dy_half * cot, y1),
        "DR": (cx2 - dy_half * cot, y2),
    }

    m1x1, m1y1, m1x2, m1y2 = _line_endpoints_in_box(cx1, (y1 + y2) / 2.0, m_deg, 28, 332, 18, 212)
    m2x1, m2y1, m2x2, m2y2 = _line_endpoints_in_box(cx2, (y1 + y2) / 2.0, m_deg, 28, 332, 18, 212)

    els: list[str] = [
        _svg_line(22, y1, 338, y1, "#1e293b", 2.2),
        _svg_line(22, y2, 338, y2, "#1e293b", 2.2),
        _svg_line(m1x1, m1y1, m1x2, m1y2, "#0f766e", 2.2),
        _svg_line(m2x1, m2y1, m2x2, m2y2, "#0f766e", 2.2),
        _svg_text(348, y1, "L₁", 13, "#1e293b"),
        _svg_text(348, y2, "L₂", 13, "#1e293b"),
        _svg_text((m1x1 if m1y1 < m1y2 else m1x2) - 10, 14, "M₁", 12, "#0f766e"),
        _svg_text((m2x1 if m2y1 < m2y2 else m2x2) + 10, 14, "M₂", 12, "#0f766e"),
    ]
    if parallel_marks:
        els.append(_svg_parallel_mark(46, y1, 0, 1, "#2563eb"))
        els.append(_svg_parallel_mark(46, y2, 0, 1, "#2563eb"))
        els.append(_svg_parallel_mark(cx1, (y1 + y2) / 2.0, m_deg, 2, "#0f766e"))
        els.append(_svg_parallel_mark(cx2, (y1 + y2) / 2.0, m_deg, 2, "#0f766e"))

    sec = {"TR": (0.0, m_deg), "TL": (m_deg, 180.0), "BL": (180.0, m_deg + 180.0), "BR": (m_deg + 180.0, 360.0)}
    for nkey, pos, lbl, col in labels_by_node:
        cx, cy = nodes[nkey]
        a1, a2 = sec[pos]
        span = (a2 - a1) % 360.0
        els.append(_svg_arc(cx, cy, 16 if span >= 55 else 20, a1, a2, col, 1.8))
        lx, ly = _sector_label_pos(cx, cy, a1, a2, 28 if span >= 65 else 34)
        els.append(_svg_text(lx, ly, lbl, 12, col))

    return _svg_wrap(w, h, els)


def _gen_op11(order: int, seed: int, rng: random.Random) -> dict[str, Any]:
    """Order 11: Two pairs of parallel lines in grid, 1 known -> find 2 corresponding angles."""
    acute = rng.randint(44, 76)
    lean_right = (seed % 2 == 0)
    m_deg = float(acute if lean_right else 180 - acute)
    use_acute = (seed % 3 != 0)
    if lean_right:
        pos = "TR" if use_acute else "TL"
    else:
        pos = "TL" if use_acute else "TR"
    g_val = acute if use_acute else (180 - acute)

    svg = _draw_two_parallel_pairs_grid(
        m_deg,
        [
            ("UL", pos, f"{g_val}°", "#dc2626"),
            ("UR", pos, "∠1", "#2563eb"),
            ("DR", pos, "∠2", "#059669"),
        ],
        parallel_marks=True,
    )
    q = (
        f"如圖，兩組平行線 L₁ ∥ L₂ 且 M₁ ∥ M₂ 互相相交，已知其中一角為 {g_val}°（如圖標示）。\n"
        f"請分別求出 ∠1 與 ∠2 的度數（僅填數字）。"
    )
    parts = [
        _make_part("part_1", "∠1 的度數（度）", "number"),
        _make_part("part_2", "∠2 的度數（度）", "number"),
    ]
    sol = [
        f"因為 M₁ ∥ M₂，以 L₁ 為截線，∠1 與 {g_val}° 為同位角，故 ∠1 = {g_val}°。",
        f"又因為 L₁ ∥ L₂，以 M₂ 為截線，∠2 與 ∠1 為同位角，故 ∠2 = ∠1 = {g_val}°。",
    ]
    return {
        "question": q,
        "answer": {"part_1": str(g_val), "part_2": str(g_val)},
        "parts": parts,
        "reference_solution": sol,
        "svg": svg,
    }


def _gen_op12(order: int, seed: int, rng: random.Random) -> dict[str, Any]:
    """Order 12: Two pairs of parallel lines, 1 known -> find 1 corresponding & 1 supplementary."""
    acute = rng.randint(40, 74)
    lean_right = (seed % 2 == 1)
    m_deg = float(acute if lean_right else 180 - acute)
    use_acute = (seed % 2 == 0)
    if lean_right:
        pos = "TR" if use_acute else "TL"
    else:
        pos = "TL" if use_acute else "TR"
    g_val = acute if use_acute else (180 - acute)
    s_val = 180 - g_val
    supp_pos = "TL" if pos == "TR" else "TR"

    svg = _draw_two_parallel_pairs_grid(
        m_deg,
        [
            ("UL", pos, f"{g_val}°", "#dc2626"),
            ("DL", pos, "∠1", "#2563eb"),
            ("DR", supp_pos, "∠2", "#059669"),
        ],
        parallel_marks=True,
    )
    q = (
        f"如圖，直線 L₁ ∥ L₂ 且 M₁ ∥ M₂，已知其中一個夾角為 {g_val}°（如圖標示）。\n"
        f"請分別求出 ∠1 與 ∠2 的度數（僅填數字）。"
    )
    parts = [
        _make_part("part_1", "∠1 的度數（度）", "number"),
        _make_part("part_2", "∠2 的度數（度）", "number"),
    ]
    sol = [
        f"因為 L₁ ∥ L₂，以 M₁ 為截線，∠1 與 {g_val}° 為同位角，故 ∠1 = {g_val}°。",
        f"又因為 M₁ ∥ M₂，以 L₂ 為截線，∠2 與 ∠1 的同位角互補，故 ∠2 = 180° - {g_val}° = {s_val}°。",
    ]
    return {
        "question": q,
        "answer": {"part_1": str(g_val), "part_2": str(s_val)},
        "parts": parts,
        "reference_solution": sol,
        "svg": svg,
    }


def _gen_op13(order: int, seed: int, rng: random.Random) -> dict[str, Any]:
    """Order 13: Two parallel horizontal lines, broken segment ABC bending right -> central angle = a + b."""
    a = rng.randint(24, 66)
    b = rng.randint(24, 66)
    ans = a + b

    w, h = 360, 220
    y1, y2 = 48.0, 174.0
    yb = 110.0
    xb = 248.0
    xa = xb - (yb - y1) / math.tan(math.radians(a))
    xc = xb - (y2 - yb) / math.tan(math.radians(b))
    # Clamp if needed by shifting xb right
    min_x = min(xa, xc)
    if min_x < 68.0:
        shift = 68.0 - min_x
        xa += shift
        xb += shift
        xc += shift

    els: list[str] = [
        _svg_line(24, y1, 336, y1, "#1e293b", 2.2),
        _svg_line(24, y2, 336, y2, "#1e293b", 2.2),
        _svg_parallel_mark(44, y1, 0, 1, "#2563eb"),
        _svg_parallel_mark(44, y2, 0, 1, "#2563eb"),
        _svg_line(xa, y1, xb, yb, "#0f766e", 2.4),
        _svg_line(xb, yb, xc, y2, "#0f766e", 2.4),
        _svg_dot(xa, y1, 3.2),
        _svg_dot(xb, yb, 3.4, "#dc2626"),
        _svg_dot(xc, y2, 3.2),
        _svg_text(xa, y1 - 14, "A", 14),
        _svg_text(xb + 16, yb, "B", 14, "#dc2626"),
        _svg_text(xc, y2 + 16, "C", 14),
        _svg_text(346, y1, "L₁", 13),
        _svg_text(346, y2, "L₂", 13),
    ]
    # Angle a at A: between ray A->B (360-a) and ray A->right (0/360)
    els.append(_svg_arc(xa, y1, 22, 360 - a, 360, "#2563eb", 1.8))
    lx, ly = _sector_label_pos(xa, y1, 360 - a, 360, 38)
    els.append(_svg_text(lx, ly, f"{a}°", 12, "#2563eb"))
    # Angle b at C: between ray C->right (0) and ray C->B (b)
    els.append(_svg_arc(xc, y2, 22, 0, b, "#059669", 1.8))
    lx, ly = _sector_label_pos(xc, y2, 0, b, 38)
    els.append(_svg_text(lx, ly, f"{b}°", 12, "#059669"))
    # Central angle ∠ABC at B: between B->A (180-a) and B->C (180+b)
    els.append(_svg_arc(xb, yb, 20, 180 - a, 180 + b, "#dc2626", 2.0))
    lx, ly = _sector_label_pos(xb, yb, 180 - a, 180 + b, 36)
    els.append(_svg_text(lx, ly, "∠ABC", 12, "#dc2626"))

    svg = _svg_wrap(w, h, els)
    q = (
        f"如圖，直線 L₁ ∥ L₂，折線 A-B-C 向右折彎（點 A 在 L₁ 上，點 C 在 L₂ 上）。\n"
        f"已知線段 AB 與 L₁ 的銳夾角為 {a}°，線段 BC 與 L₂ 的銳夾角為 {b}°，求 ∠ABC 的度數（僅填數字）。"
    )
    parts = [_make_part("part_1", "∠ABC 的度數（度）", "number")]
    sol = [
        "過點 B 作一條輔助線 M 平行於 L₁（同時也平行於 L₂），將 ∠ABC 分成上下兩部分。",
        f"由內錯角相等，上半部角等於 {a}°，下半部角等於 {b}°。",
        f"因此 ∠ABC = {a}° + {b}° = {ans}°。",
    ]
    return {
        "question": q,
        "answer": {"part_1": str(ans)},
        "parts": parts,
        "reference_solution": sol,
        "svg": svg,
    }


def _gen_op14(order: int, seed: int, rng: random.Random) -> dict[str, Any]:
    """Order 14: Two parallel horizontal lines, broken segment ABC bending left; given obtuse ext & acute b."""
    a_int = rng.randint(26, 62)
    ext = 180 - a_int  # obtuse in 118..154
    b = rng.randint(26, 62)
    ans = a_int + b  # = 180 - ext + b

    w, h = 360, 220
    y1, y2 = 48.0, 174.0
    yb = 110.0
    xb = 112.0
    xa = xb + (yb - y1) / math.tan(math.radians(a_int))
    xc = xb + (y2 - yb) / math.tan(math.radians(b))
    max_x = max(xa, xc)
    if max_x > 292.0:
        shift = max_x - 292.0
        xa -= shift
        xb -= shift
        xc -= shift

    els: list[str] = [
        _svg_line(24, y1, 336, y1, "#1e293b", 2.2),
        _svg_line(24, y2, 336, y2, "#1e293b", 2.2),
        _svg_parallel_mark(312, y1, 0, 1, "#2563eb"),
        _svg_parallel_mark(312, y2, 0, 1, "#2563eb"),
        _svg_line(xa, y1, xb, yb, "#0f766e", 2.4),
        _svg_line(xb, yb, xc, y2, "#0f766e", 2.4),
        _svg_dot(xa, y1, 3.2),
        _svg_dot(xb, yb, 3.4, "#dc2626"),
        _svg_dot(xc, y2, 3.2),
        _svg_text(xa, y1 - 14, "A", 14),
        _svg_text(xb - 16, yb, "B", 14, "#dc2626"),
        _svg_text(xc, y2 + 16, "C", 14),
        _svg_text(14, y1, "L₁", 13),
        _svg_text(14, y2, "L₂", 13),
    ]
    # Obtuse angle ext at A: between ray A->B (180 + a_int) and ray A->right (360)
    els.append(_svg_arc(xa, y1, 20, 180 + a_int, 360, "#2563eb", 1.8))
    lx, ly = _sector_label_pos(xa, y1, 180 + a_int, 360, 34)
    els.append(_svg_text(lx, ly, f"{ext}°", 12, "#2563eb"))
    # Acute angle b at C: between ray C->B (180 - b) and ray C->left (180)
    els.append(_svg_arc(xc, y2, 22, 180 - b, 180, "#059669", 1.8))
    lx, ly = _sector_label_pos(xc, y2, 180 - b, 180, 38)
    els.append(_svg_text(lx, ly, f"{b}°", 12, "#059669"))
    # Central angle ∠ABC at B (opening right, convex): between B->C (360-b) and B->A (a_int)
    els.append(_svg_arc(xb, yb, 20, 360 - b, a_int, "#dc2626", 2.0))
    lx, ly = _sector_label_pos(xb, yb, 360 - b, a_int, 38)
    els.append(_svg_text(lx, ly, "∠ABC", 12, "#dc2626"))

    svg = _svg_wrap(w, h, els)
    q = (
        f"如圖，直線 L₁ ∥ L₂，折線 A-B-C 向左折彎（點 A 在 L₁ 上，點 C 在 L₂ 上）。\n"
        f"已知點 A 右側與 L₁ 的鈍角為 {ext}°，點 C 左側與 L₂ 的銳角為 {b}°，求 ∠ABC 的度數（小於 180° 的夾角，僅填數字）。"
    )
    parts = [_make_part("part_1", "∠ABC 的度數（度）", "number")]
    sol = [
        f"在點 A 處，折線 AB 與 L₁ 左側的銳角為 180° - {ext}° = {a_int}°。",
        "過點 B 作輔助線平行於 L₁ 與 L₂，將 ∠ABC 分成上下兩部分。",
        f"由內錯角相等，上半部角為 {a_int}°，下半部角為 {b}°，故 ∠ABC = {a_int}° + {b}° = {ans}°。",
    ]
    return {
        "question": q,
        "answer": {"part_1": str(ans)},
        "parts": parts,
        "reference_solution": sol,
        "svg": svg,
    }


def _gen_op15(order: int, seed: int, rng: random.Random) -> dict[str, Any]:
    """Order 15: Two lines + transversal with 8 angles; 3 independent conditions -> sufficient for L1||L2?"""
    # Standard numbering: upper 1=TR, 2=TL, 3=BL, 4=BR; lower 5=TR, 6=TL, 7=BL, 8=BR
    # Same-side interior: (4, 5) and (3, 6)
    # Alternate interior: (3, 5) and (4, 6)
    # Corresponding: (1, 5), (2, 6), (3, 7), (4, 8)
    # Alternate exterior: (1, 7), (2, 8); Same-side exterior: (1, 8), (2, 7)
    trans_deg = float(rng.choice([62, 68, 112, 118]))
    labels = {
        "U_TR": "1", "U_TL": "2", "U_BL": "3", "U_BR": "4",
        "D_TR": "5", "D_TL": "6", "D_BL": "7", "D_BR": "8",
    }

    ok1 = _balanced_bool(order, seed, 0)
    ok2 = _balanced_bool(order, seed, 1)
    ok3 = _balanced_bool(order, seed, 2)

    # Cond 1: same-side interior
    if ok1:
        a = rng.randint(65, 115)
        cond1 = f"∠4 = {a}° 且 ∠5 = {180 - a}°" if (seed % 4 < 2) else "∠3 + ∠6 = 180°"
        sol1 = "同側內角互補（和為 180°），足以判定 L₁ ∥ L₂，故選「是」。"
    else:
        a = rng.randint(60, 82)
        cond1 = f"∠4 = {a}° 且 ∠5 = {180 - a + rng.choice([-12, 14])}°" if (seed % 4 < 2) else f"∠3 = ∠6 = {a}°"
        sol1 = "同側內角之和不等於 180°，不足以判定 L₁ ∥ L₂，故選「否」。"

    # Cond 2: alternate interior
    if ok2:
        a = rng.randint(52, 128)
        cond2 = f"∠3 = {a}° 且 ∠5 = {a}°" if (seed % 4 < 2) else "∠4 = ∠6"
        sol2 = "內錯角相等，足以判定 L₁ ∥ L₂，故選「是」。"
    else:
        a = rng.randint(55, 80)
        cond2 = f"∠3 = {a}° 且 ∠5 = {a + 10}°" if (seed % 4 < 2) else "∠1 = ∠3（僅知對頂角相等）"
        sol2 = "內錯角不相等（或僅為恆成立的對頂角關係），不足以判定 L₁ ∥ L₂，故選「否」。"

    # Cond 3: corresponding / exterior-vertical combo
    if ok3:
        cond3 = rng.choice(["∠1 = ∠5", "∠2 = ∠8", "∠1 + ∠8 = 180°"])
        sol3 = f"條件「{cond3}」可由對頂角或補角推得同位角相等（或同側內角互補），足以判定 L₁ ∥ L₂，故選「是」。"
    else:
        cond3 = rng.choice(["∠1 + ∠2 = 180°", "∠5 = ∠7", "∠2 + ∠3 = 180°"])
        sol3 = f"條件「{cond3}」對任意兩直線皆恆成立，無法判定 L₁ ∥ L₂，故選「否」。"

    svg = _draw_two_lines_transversal_8angles(0.0, 0.0, trans_deg, labels, parallel_marks=False)
    q = (
        f"如圖，直線 L₁、L₂ 被截線 M 所截形成 ∠1 到 ∠8。\n"
        f"下列三個條件各自獨立，請分別判斷該條件是否足以判定 L₁ ∥ L₂：\n"
        f"(1) {cond1}\n"
        f"(2) {cond2}\n"
        f"(3) {cond3}"
    )
    parts = [
        _make_part("part_1", "條件 (1) 是否足以判定 L₁ ∥ L₂", "yes_no"),
        _make_part("part_2", "條件 (2) 是否足以判定 L₁ ∥ L₂", "yes_no"),
        _make_part("part_3", "條件 (3) 是否足以判定 L₁ ∥ L₂", "yes_no"),
    ]
    return {
        "question": q,
        "answer": {
            "part_1": "是" if ok1 else "否",
            "part_2": "是" if ok2 else "否",
            "part_3": "是" if ok3 else "否",
        },
        "parts": parts,
        "reference_solution": [f"(1) {sol1}", f"(2) {sol2}", f"(3) {sol3}"],
        "svg": svg,
    }


def _gen_op16(order: int, seed: int, rng: random.Random) -> dict[str, Any]:
    """Order 16: L1||L2 cut by M, bisectors of alternate interior angles -> parallel & reason."""
    half = rng.randint(28, 62)
    full = 2 * half
    trans_deg = float(full if full < 85 else 180 - full)
    # Wait: make interior angle BL at U and TR at D equal to `full`!
    # At U (y1), ray L1-left is 180°, ray M-down is 180 + trans_deg. Span = trans_deg!
    # So if trans_deg = full (keep full in 56..124, never 90? 90 is fine, let's keep full in 56..124):
    trans_deg = float(full)

    w, h = 360, 225
    y1, y2 = 66.0, 162.0
    dy_half = (y2 - y1) / 2.0
    cot = math.cos(math.radians(trans_deg)) / math.sin(math.radians(trans_deg))
    cx = 180.0
    ax, ay = cx + dy_half * cot, y1
    bx, by = cx - dy_half * cot, y2

    mx1, my1, mx2, my2 = _line_endpoints_in_box(cx, (y1 + y2) / 2.0, trans_deg, 32, 328, 18, 210)
    # Bisector at A (U_BL: between 180 and 180+trans_deg) -> angle = 180 + half
    bis_a_deg = 180.0 + half
    # Bisector at B (D_TR: between 0 and trans_deg) -> angle = half
    bis_b_deg = float(half)
    r_len = 86.0
    px = ax + r_len * math.cos(math.radians(bis_a_deg))
    py = ay - r_len * math.sin(math.radians(bis_a_deg))
    qx = bx + r_len * math.cos(math.radians(bis_b_deg))
    qy = by - r_len * math.sin(math.radians(bis_b_deg))

    els: list[str] = [
        _svg_line(24, y1, 336, y1, "#1e293b", 2.2),
        _svg_line(24, y2, 336, y2, "#1e293b", 2.2),
        _svg_parallel_mark(46, y1, 0, 1, "#2563eb"),
        _svg_parallel_mark(46, y2, 0, 1, "#2563eb"),
        _svg_line(mx1, my1, mx2, my2, "#0f766e", 2.0),
        _svg_line(ax, ay, px, py, "#dc2626", 2.3),
        _svg_line(bx, by, qx, qy, "#dc2626", 2.3),
        _svg_arc(ax, ay, 18, 180, bis_a_deg, "#dc2626", 1.5),
        _svg_arc(ax, ay, 22, bis_a_deg, 180 + trans_deg, "#dc2626", 1.5),
        _svg_arc(bx, by, 18, 0, bis_b_deg, "#dc2626", 1.5),
        _svg_arc(bx, by, 22, bis_b_deg, trans_deg, "#dc2626", 1.5),
        _svg_dot(ax, ay, 3.2),
        _svg_dot(bx, by, 3.2),
        _svg_text(ax + 12, ay - 14, "A", 13),
        _svg_text(bx - 12, by + 16, "B", 13),
        _svg_text(px - 10, py + 8, "P", 13, "#dc2626"),
        _svg_text(qx + 10, qy - 8, "Q", 13, "#dc2626"),
        _svg_text(346, y1, "L₁", 13),
        _svg_text(346, y2, "L₂", 13),
    ]
    svg = _svg_wrap(w, h, els)

    ans2, opt_pairs = _balanced_abc(
        rng,
        order,
        seed,
        0,
        f"原兩內錯角相等（皆為 {full}°），平分後所得的新內錯角也相等（皆為 {half}°），故 AP ∥ BQ",
        [
            "兩條角平分線與截線所夾的同側內角互補，且兩線交於截線上",
            "因為兩條角平分線皆垂直於原平行線 L₁ 與 L₂",
        ],
    )
    q = (
        f"如圖，直線 L₁ ∥ L₂，截線 M 交 L₁ 於 A、交 L₂ 於 B，其中一組內錯角皆為 {full}°。\n"
        f"射線 AP 與射線 BQ 分別平分這兩個內錯角。\n"
        f"(1) 請判斷射線 AP 與射線 BQ 是否互相平行？\n"
        f"(2) 請選出最正確的理由：\n{_format_abc_lines(opt_pairs)}"
    )
    parts = [
        _make_part("part_1", "AP 與 BQ 是否平行", "yes_no"),
        _make_part("part_2", "選擇正確理由", "A_B_C"),
    ]
    sol = [
        f"因為 L₁ ∥ L₂，原兩內錯角相等（皆為 {full}°）。",
        f"經 AP、BQ 平分後，∠PAB = ∠QBA = {full}° ÷ 2 = {half}°。",
        f"以 AB 為截線，∠PAB 與 ∠QBA 為一組相等的內錯角，因此 AP ∥ BQ，故選「是」與 ({ans2})。",
    ]
    return {
        "question": q,
        "answer": {"part_1": "是", "part_2": ans2},
        "parts": parts,
        "reference_solution": sol,
        "svg": svg,
    }


def _gen_op17(order: int, seed: int, rng: random.Random) -> dict[str, Any]:
    """Order 17: L1||L2 cut by M, bisectors of corresponding angles -> parallel & reason."""
    half = rng.randint(28, 62)
    full = 2 * half
    trans_deg = float(full)

    w, h = 360, 225
    y1, y2 = 72.0, 158.0
    dy_half = (y2 - y1) / 2.0
    cot = math.cos(math.radians(trans_deg)) / math.sin(math.radians(trans_deg))
    cx = 165.0
    ax, ay = cx + dy_half * cot, y1
    bx, by = cx - dy_half * cot, y2

    mx1, my1, mx2, my2 = _line_endpoints_in_box(cx, (y1 + y2) / 2.0, trans_deg, 32, 328, 18, 210)
    # Corresponding angles: U_TR (0..trans_deg) and D_TR (0..trans_deg) -> both bisected along angle = half
    r_len = 80.0
    px = ax + r_len * math.cos(math.radians(half))
    py = ay - r_len * math.sin(math.radians(half))
    qx = bx + r_len * math.cos(math.radians(half))
    qy = by - r_len * math.sin(math.radians(half))

    els: list[str] = [
        _svg_line(24, y1, 336, y1, "#1e293b", 2.2),
        _svg_line(24, y2, 336, y2, "#1e293b", 2.2),
        _svg_parallel_mark(46, y1, 0, 1, "#2563eb"),
        _svg_parallel_mark(46, y2, 0, 1, "#2563eb"),
        _svg_line(mx1, my1, mx2, my2, "#0f766e", 2.0),
        _svg_line(ax, ay, px, py, "#dc2626", 2.3),
        _svg_line(bx, by, qx, qy, "#dc2626", 2.3),
        _svg_arc(ax, ay, 18, 0, half, "#dc2626", 1.5),
        _svg_arc(ax, ay, 22, half, trans_deg, "#dc2626", 1.5),
        _svg_arc(bx, by, 18, 0, half, "#dc2626", 1.5),
        _svg_arc(bx, by, 22, half, trans_deg, "#dc2626", 1.5),
        _svg_dot(ax, ay, 3.2),
        _svg_dot(bx, by, 3.2),
        _svg_text(ax - 12, ay - 12, "A", 13),
        _svg_text(bx - 12, by + 16, "B", 13),
        _svg_text(px + 10, py - 6, "P", 13, "#dc2626"),
        _svg_text(qx + 10, qy - 6, "Q", 13, "#dc2626"),
        _svg_text(346, y1, "L₁", 13),
        _svg_text(346, y2, "L₂", 13),
    ]
    svg = _svg_wrap(w, h, els)

    ans2, opt_pairs = _balanced_abc(
        rng,
        order,
        seed,
        0,
        f"原兩同位角相等（皆為 {full}°），平分後所得的新同位角仍相等（皆為 {half}°），故 AP ∥ BQ",
        [
            "兩條角平分線與截線的夾角互補（和為 180°）",
            "原兩同位角互餘，平分後兩角相等",
        ],
    )
    q = (
        f"如圖，直線 L₁ ∥ L₂，截線 M 交 L₁ 於 A、交 L₂ 於 B，其中一組同位角皆為 {full}°。\n"
        f"射線 AP 與射線 BQ 分別平分這兩個同位角。\n"
        f"(1) 請判斷射線 AP 與射線 BQ 是否互相平行？\n"
        f"(2) 請選出最正確的理由：\n{_format_abc_lines(opt_pairs)}"
    )
    parts = [
        _make_part("part_1", "AP 與 BQ 是否平行", "yes_no"),
        _make_part("part_2", "選擇正確理由", "A_B_C"),
    ]
    sol = [
        f"因為 L₁ ∥ L₂，原兩同位角相等（皆為 {full}°）。",
        f"經 AP、BQ 平分後，新同位角皆為 {full}° ÷ 2 = {half}°。",
        f"由「同位角相等，兩直線平行」可知 AP ∥ BQ，故選「是」與 ({ans2})。",
    ]
    return {
        "question": q,
        "answer": {"part_1": "是", "part_2": ans2},
        "parts": parts,
        "reference_solution": sol,
        "svg": svg,
    }


def _gen_op18(order: int, seed: int, rng: random.Random) -> dict[str, Any]:
    """Order 18: Construct parallel line through P using ruler and right triangle."""
    line_nm = rng.choice(["L", "L₁", "M"])
    new_nm = rng.choice(["L'", "L₂", "N"])
    pt_nm = rng.choice(["P", "Q", "A"])
    # Slide up or down
    p_above = (seed % 2 == 0)

    w, h = 360, 215
    x_ruler = 96.0
    y_orig = 152.0 if p_above else 64.0
    y_new = 68.0 if p_above else 150.0
    px = float(rng.randint(205, 255))

    els: list[str] = [
        # Fixed ruler bar
        f'<rect x="{_r(x_ruler - 18)}" y="20" width="18" height="175" fill="#e2e8f0" stroke="#64748b" stroke-width="1.5"/>',
        _svg_text(x_ruler - 9, 108, "直尺", 11, "#475569"),
        # Original line
        _svg_line(x_ruler, y_orig, 326, y_orig, "#1e293b", 2.4),
        _svg_text(338, y_orig, line_nm, 13, "#1e293b"),
        # New line through P
        _svg_line(x_ruler, y_new, 326, y_new, "#2563eb", 2.4, "6,4"),
        _svg_text(338, y_new, new_nm, 13, "#2563eb"),
        # Original triangle (light dashed)
        f'<polygon points="{_r(x_ruler)},{_r(y_orig)} {_r(x_ruler + 88)},{_r(y_orig)} {_r(x_ruler)},{_r(y_orig + (40 if p_above else -40))}" fill="none" stroke="#94a3b8" stroke-width="1.6" stroke-dasharray="4,3"/>',
        # Shifted triangle (solid)
        f'<polygon points="{_r(x_ruler)},{_r(y_new)} {_r(x_ruler + 88)},{_r(y_new)} {_r(x_ruler)},{_r(y_new + (40 if p_above else -40))}" fill="#dbeafe" fill-opacity="0.55" stroke="#2563eb" stroke-width="1.8"/>',
        # Right angle marks along ruler edge
        _svg_right_angle(x_ruler, y_orig, 0, 270 if p_above else 90, 10.0, "#dc2626"),
        _svg_right_angle(x_ruler, y_new, 0, 270 if p_above else 90, 10.0, "#dc2626"),
        # Point P
        _svg_dot(px, y_new, 3.8, "#dc2626"),
        _svg_text(px, y_new - 15, pt_nm, 14, "#dc2626"),
    ]
    svg = _svg_wrap(w, h, els)

    ans1, opt_pairs = _balanced_abc(
        rng,
        order,
        seed,
        0,
        f"直線 {new_nm} 與原直線 {line_nm} 同時垂直於固定的直尺邊緣（同位角皆為 90°），故 {new_nm} ∥ {line_nm}",
        [
            f"三角板平移前後的斜邊長度相同，故 {new_nm} ∥ {line_nm}",
            f"直尺邊緣與原直線 {line_nm} 互相平行，故畫出的線也平行",
        ],
    )
    q = (
        f"如圖，利用直尺與直角三角板過直線 {line_nm} 外一點 {pt_nm} 作平行線 {new_nm}："
        f"先將三角板的一股對齊直線 {line_nm}、另一直角股緊貼固定直尺邊，再沿直尺平移三角板至通過點 {pt_nm} 並畫出直線 {new_nm}。\n"
        f"請問為何這樣畫出的直線 {new_nm} 必定與直線 {line_nm} 平行？\n{_format_abc_lines(opt_pairs)}"
    )
    parts = [_make_part("part_1", "選擇正確理由", "A_B_C")]
    sol = [
        f"平移三角板時，直尺邊緣保持固定不動，直線 {line_nm} 與新直線 {new_nm} 都緊貼三角板的直角邊，因此兩線皆垂直於直尺邊（同位角皆為 90°）。",
        f"由「同時垂直於同一直線的兩相異直線互相平行」（或同位角相等），可知 {new_nm} ∥ {line_nm}，故選 ({ans1})。",
    ]
    return {
        "question": q,
        "answer": {"part_1": ans1},
        "parts": parts,
        "reference_solution": sol,
        "svg": svg,
    }


def _gen_op19(order: int, seed: int, rng: random.Random) -> dict[str, Any]:
    """Order 19: Compass construction of parallel line through P by copying corresponding angle."""
    theta = rng.randint(44, 70)
    pt_nm = rng.choice(["P", "Q", "C"])
    base_nm = rng.choice(["L", "L₁"])

    w, h = 360, 220
    y_l = 166.0
    y_p = 78.0
    ax = 112.0
    cot = math.cos(math.radians(theta)) / math.sin(math.radians(theta))
    px = ax + (y_l - y_p) * cot

    mx1, my1, mx2, my2 = _line_endpoints_in_box(ax, y_l, float(theta), 40, 320, 22, 204)
    rad = 34.0
    # Chord arc from intersection on transversal at P to Q on horizontal through P
    # Point on transversal above P at distance rad
    ux = px + rad * math.cos(math.radians(theta))
    uy = y_p - rad * math.sin(math.radians(theta))
    qx = px + rad
    qy = y_p
    chord = math.hypot(qx - ux, qy - uy)

    els: list[str] = [
        _svg_line(28, y_l, 334, y_l, "#1e293b", 2.2),
        _svg_line(mx1, my1, mx2, my2, "#0f766e", 2.0),
        _svg_line(28, y_p, 334, y_p, "#2563eb", 2.2, "6,4"),
        # Compass arc at A
        _svg_arc(ax, y_l, rad, -6, theta + 10, "#dc2626", 1.7),
        # Compass arc at P
        _svg_arc(px, y_p, rad, -10, theta + 10, "#dc2626", 1.7),
        # Small chord-transfer arc centered at (ux, uy) passing through (qx, qy)
        _svg_arc(ux, uy, chord, 250, 310, "#7c3aed", 1.5),
        _svg_dot(ax, y_l, 3.2),
        _svg_dot(px, y_p, 3.6, "#2563eb"),
        _svg_dot(qx, qy, 3.0, "#7c3aed"),
        _svg_text(ax - 12, y_l + 16, "A", 13),
        _svg_text(px - 14, y_p - 12, pt_nm, 14, "#2563eb"),
        _svg_text(qx + 10, qy + 14, "D", 12, "#7c3aed"),
        _svg_text(344, y_l, base_nm, 13),
        _svg_text(344, y_p, "L'", 13, "#2563eb"),
    ]
    svg = _svg_wrap(w, h, els)

    ans1, opt_pairs = _balanced_abc(
        rng,
        order,
        seed,
        0,
        f"利用尺規複製與點 A 處相等的同位角，由「同位角相等，兩直線平行」得 L' ∥ {base_nm}",
        [
            f"利用尺規作出線段 A{pt_nm} 的中垂線，使兩直線皆垂直於截線",
            f"利用圓弧半徑相等，使兩直線與截線的同側內角皆為 60°",
        ],
    )
    q = (
        f"如圖，過直線 {base_nm} 外一點 {pt_nm} 作平行線的尺規作圖步驟如下：\n"
        f"① 過點 {pt_nm} 作一截線交 {base_nm} 於點 A；\n"
        f"② 以相同半徑分別以 A、{pt_nm} 為圓心畫弧，再複製弦長於點 D，連接 {pt_nm}D 得直線 L'。\n"
        f"請問此作圖能保證 L' ∥ {base_nm} 的主要依據為何？\n{_format_abc_lines(opt_pairs)}"
    )
    parts = [_make_part("part_1", "選擇正確作圖依據", "A_B_C")]
    sol = [
        f"步驟 ② 以相同半徑畫弧並複製對應弦長，實際上是在點 {pt_nm} 處作一個與點 A 處夾角相等的角。",
        f"這兩個相等的角位於截線同側，互為同位角；由「同位角相等，兩直線平行」可得 L' ∥ {base_nm}，故選 ({ans1})。",
    ]
    return {
        "question": q,
        "answer": {"part_1": ans1},
        "parts": parts,
        "reference_solution": sol,
        "svg": svg,
    }


def _gen_op20(order: int, seed: int, rng: random.Random) -> dict[str, Any]:
    """Order 20: Given triangle ABC, construct through A a line parallel to BC; method + 3-panel diagram."""
    # Vary triangle shape
    ax_rel = rng.randint(28, 66)
    ay_rel = rng.randint(28, 42)
    bx_rel, by_rel = 18.0, 108.0
    cx_rel, cy_rel = 96.0, float(rng.randint(96, 114))

    ans1, p1_opts = _balanced_abc(
        rng,
        order,
        seed,
        0,
        "以 AB（或 AC）為截線，過點 A 用尺規複製與 ∠B（或 ∠C）相等的內錯角（或同位角），即得平行於 BC 的直線",
        [
            "以 A 為圓心、BC 長為半徑畫圓，任取圓上一點與 A 連線即平行 BC",
            "作 ∠A 的角平分線，該平分線即平行於底邊 BC",
        ],
    )

    # 3 candidate panels: one exact slope of BC, two visibly wrong slopes
    bc_deg = math.degrees(math.atan2(-(cy_rel - by_rel), cx_rel - bx_rel))
    panel_specs = [
        ("correct", bc_deg),
        ("wrong1", bc_deg + 24.0),
        ("wrong2", bc_deg - 24.0),
    ]
    correct_idx = (seed + order * 7 + 13) % 3
    wrongs = [panel_specs[1], panel_specs[2]]
    rng.shuffle(wrongs)
    ordered = [None, None, None]
    ordered[correct_idx] = panel_specs[0]
    wi = 0
    for i in range(3):
        if ordered[i] is None:
            ordered[i] = wrongs[wi]
            wi += 1
    letters = ["A", "B", "C"]
    ans2 = letters[correct_idx]

    w, h = 380, 152
    panel_w = 116.0
    gap = 10.0
    start_x = 6.0
    els: list[str] = []
    for idx, spec in enumerate(ordered):
        ox = start_x + idx * (panel_w + gap)
        oy = 8.0
        els.append(
            f'<rect x="{_r(ox)}" y="{_r(oy)}" width="{_r(panel_w)}" height="136" '
            f'fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.2" rx="6"/>'
        )
        els.append(_svg_text(ox + 14, oy + 14, f"({letters[idx]})", 12, "#0f172a"))
        ax, ay = ox + ax_rel, oy + ay_rel
        bx, by = ox + bx_rel, oy + by_rel
        cx, cy = ox + cx_rel, oy + cy_rel
        # Triangle ABC
        els.append(
            f'<polygon points="{_r(ax)},{_r(ay)} {_r(bx)},{_r(by)} {_r(cx)},{_r(cy)}" '
            f'fill="#e2e8f0" fill-opacity="0.45" stroke="#1e293b" stroke-width="1.8"/>'
        )
        # Candidate line through A
        line_deg = spec[1]
        lx1, ly1, lx2, ly2 = _line_endpoints_in_box(ax, ay, line_deg, ox + 6, ox + panel_w - 6, oy + 18, oy + 128)
        els.append(_svg_line(lx1, ly1, lx2, ly2, "#2563eb", 2.0))
        els.append(_svg_dot(ax, ay, 2.8, "#dc2626"))
        els.append(_svg_text(ax, ay - 10, "A", 11, "#dc2626"))
        els.append(_svg_text(bx - 7, by + 10, "B", 11))
        els.append(_svg_text(cx + 7, cy + 10, "C", 11))

    svg = _svg_wrap(w, h, els)
    q = (
        f"已知 △ABC，欲過頂點 A 作一條直線平行於邊 BC（可在手寫計算區練習尺規作圖）。\n"
        f"(1) 請選出正確的尺規作圖方法：\n{_format_abc_lines(p1_opts)}\n"
        f"(2) 下圖 (A)、(B)、(C) 三個作圖結果中，哪一個正確畫出過 A 且平行於 BC 的直線？"
    )
    parts = [
        _make_part("part_1", "正確的尺規作圖方法", "A_B_C"),
        _make_part("part_2", "正確的作圖結果（A/B/C）", "A_B_C"),
    ]
    sol = [
        f"(1) 過點 A 以 AB（或 AC）為截線複製與 ∠B（或 ∠C）相等的內錯角或同位角，即可保證新直線平行於 BC，故選 ({ans1})。",
        f"(2) 檢視三圖中過點 A 的藍色直線斜率，僅有圖 ({ans2}) 與邊 BC 保持相同方向（不相交且平行），故選 ({ans2})。",
    ]
    return {
        "question": q,
        "answer": {"part_1": ans1, "part_2": ans2},
        "parts": parts,
        "reference_solution": sol,
        "svg": svg,
    }


def _gen_op21(order: int, seed: int, rng: random.Random) -> dict[str, Any]:
    """Order 21: Concept check — two distinct lines perp to same line are parallel vs perp."""
    triples = [("L₁", "L₂", "M"), ("L", "M", "N"), ("a", "b", "c")]
    l1, l2, m = triples[seed % len(triples)]
    is_true = _balanced_bool(order, seed, 0)
    if is_true:
        claim = f"「在同一平面上，若兩條相異直線 {l1}、{l2} 同時垂直於直線 {m}，則 {l1} 與 {l2} 互相平行。」"
        ans = "是"
        sol = [
            f"在同一平面上，{l1} ⊥ {m} 且 {l2} ⊥ {m}，代表截線 {m} 與 {l1}、{l2} 所成的同位角皆為 90°（相等）。",
            f"因此 {l1} ∥ {l2}，敘述正確，故選「是」。",
        ]
    else:
        wrong_rel = rng.choice(["互相垂直", "一定相交於一點"])
        claim = f"「在同一平面上，若兩條相異直線 {l1}、{l2} 同時垂直於直線 {m}，則 {l1} 與 {l2} {wrong_rel}。」"
        ans = "否"
        sol = [
            f"在同一平面上，同時垂直於同一直線 {m} 的兩條相異直線 {l1}、{l2} 會互相平行，不會{wrong_rel}。",
            "因此敘述錯誤，故選「否」。",
        ]
    q = f"請判斷下列敘述是否正確：\n{claim}"
    parts = [_make_part("part_1", "敘述是否正確", "yes_no")]
    return {"question": q, "answer": {"part_1": ans}, "parts": parts, "reference_solution": sol}


def _gen_op22(order: int, seed: int, rng: random.Random) -> dict[str, Any]:
    """Order 22: Concept check — number of parallel lines at positive fixed distance in a plane is 2."""
    line_nm = rng.choice(["L", "M", "L₁"])
    dist = rng.choice([Fraction(3), Fraction(4), Fraction(5), Fraction(6), Fraction(7), Fraction(9), Fraction(5, 2)])
    dist_str = _fmt_frac(dist)
    is_true = _balanced_bool(order, seed, 0)
    if is_true:
        cnt = 2
        ans = "是"
        sol = [
            f"在平面上，直線 {line_nm} 的兩側各有恰好 1 條與 {line_nm} 距離為 {dist_str} 公分的平行線。",
            "因此共有 2 條，敘述正確，故選「是」。",
        ]
    else:
        cnt = rng.choice([1, 3, 4])
        ans = "否"
        sol = [
            f"在平面上，直線 {line_nm} 的兩側各有 1 條距離為 {dist_str} 公分的平行線，共有 2 條，而非 {cnt} 條。",
            "因此敘述錯誤，故選「否」。",
        ]
    q = f"請判斷下列敘述是否正確：\n「在同一平面上，與直線 {line_nm} 距離為 {dist_str} 公分的平行線恰好有 {cnt} 條。」"
    parts = [_make_part("part_1", "敘述是否正確", "yes_no")]
    return {"question": q, "answer": {"part_1": ans}, "parts": parts, "reference_solution": sol}


def _gen_op23(order: int, seed: int, rng: random.Random) -> dict[str, Any]:
    """Order 23: Concept check — L1||L2 + transversal, given 1 interior angle, judge claim about another."""
    acute = rng.randint(38, 76)
    lean_right = (seed % 2 == 0)
    trans_deg = float(acute if lean_right else 180 - acute)
    # Interior angles: U_BL, U_BR, D_TL, D_TR
    # If lean_right: U_BL=acute, U_BR=180-acute, D_TL=180-acute, D_TR=acute
    # If not lean_right: U_BL=180-acute, U_BR=acute, D_TL=acute, D_TR=180-acute
    vals = {
        "U_BL": acute if lean_right else 180 - acute,
        "U_BR": 180 - acute if lean_right else acute,
        "D_TL": 180 - acute if lean_right else acute,
        "D_TR": acute if lean_right else 180 - acute,
        "D_BL": acute if lean_right else 180 - acute,
        "D_BR": 180 - acute if lean_right else acute,
    }
    rel_type = seed % 3  # 0: alternate interior, 1: same-side interior, 2: corresponding
    g_key = "U_BL" if (seed % 2 == 0) else "U_BR"
    if rel_type == 0:
        t_key = "D_TR" if g_key == "U_BL" else "D_TL"
        rel_name = "內錯角"
    elif rel_type == 1:
        t_key = "D_TL" if g_key == "U_BL" else "D_TR"
        rel_name = "同側內角"
    else:
        t_key = "D_BL" if g_key == "U_BL" else "D_BR"
        rel_name = "同位角"

    g_val = vals[g_key]
    true_t_val = vals[t_key]
    is_true = _balanced_bool(order, seed, 0)
    claimed_val = true_t_val if is_true else (180 - true_t_val)
    ans = "是" if is_true else "否"

    svg = _draw_two_lines_transversal_8angles(
        0.0,
        0.0,
        trans_deg,
        {g_key: "∠1", t_key: "∠2"},
        parallel_marks=True,
        arc_sectors={g_key: "#dc2626", t_key: "#2563eb"},
    )
    q = (
        f"如圖，直線 L₁ ∥ L₂，被截線 M 所截，已知 ∠1 = {g_val}°。\n"
        f"請判斷下列敘述是否正確：「∠2 = {claimed_val}°」。"
    )
    parts = [_make_part("part_1", "敘述是否正確", "yes_no")]
    sol = [
        f"因為 L₁ ∥ L₂，∠1 與 ∠2 互為{rel_name}，因此 ∠2 應為 {true_t_val}°。",
        (
            f"題目敘述 ∠2 = {claimed_val}° 與正確結果相符，故選「是」。"
            if is_true
            else f"題目敘述 ∠2 = {claimed_val}° 與正確值 {true_t_val}° 不符，故選「否」。"
        ),
    ]
    return {"question": q, "answer": {"part_1": ans}, "parts": parts, "reference_solution": sol, "svg": svg}


def _gen_op24(order: int, seed: int, rng: random.Random) -> dict[str, Any]:
    """Order 24: Two lines + transversal with 2 same-side interior angles -> parallel?"""
    is_par = _balanced_bool(order, seed, 0)
    a = rng.randint(58, 122)
    if is_par:
        b = 180 - a
        delta = 0
        ans = "是"
    else:
        delta = rng.choice([-16, -12, -10, 10, 12, 16])
        b = 180 - a + delta
        ans = "否"

    # Draw accurately: L1 horizontal (0°), transversal has interior U_BR = a => trans_deg = 180 - a
    # Wait: at U, U_BR is between trans_down (180 + td) and L1_right (360) -> span = 180 - td.
    # So 180 - td = a => td = 180 - a!
    td = float(180 - a)
    # At D, D_TR is between L2_right (l2_deg) and trans_up (td) -> span = td - l2_deg.
    # We want td - l2_deg = b => l2_deg = td - b = (180 - a) - (180 - a + delta) = -delta!
    l2_deg = float(-delta)

    svg = _draw_two_lines_transversal_8angles(
        0.0,
        l2_deg,
        td,
        {"U_BR": f"{a}°", "D_TR": f"{b}°"},
        parallel_marks=False,
        arc_sectors={"U_BR": "#2563eb", "D_TR": "#dc2626"},
    )
    q = (
        f"如圖，直線 L₁、L₂ 被截線 M 所截，其中一組同側內角分別為 {a}° 與 {b}°。\n"
        f"請判斷直線 L₁ 與 L₂ 是否互相平行？"
    )
    parts = [_make_part("part_1", "L₁ 與 L₂ 是否平行", "yes_no")]
    sol = [
        f"計算此組同側內角的和：{a}° + {b}° = {a + b}°。",
        (
            "因為同側內角互補（和為 180°），所以 L₁ ∥ L₂，故選「是」。"
            if is_par
            else f"因為 {a + b}° ≠ 180°（同側內角不互補），所以 L₁ 與 L₂ 不平行，故選「否」。"
        ),
    ]
    return {"question": q, "answer": {"part_1": ans}, "parts": parts, "reference_solution": sol, "svg": svg}


def _gen_op25(order: int, seed: int, rng: random.Random) -> dict[str, Any]:
    """Order 25: Assessment 1 — L1||L2 same-side interior angles affine in x -> solve x."""
    # Choose exact x (mostly integer, ~35% exact terminating fraction with denominator 2 or 4 or 5)
    want_frac = (seed % 3 == 0)
    for _ in range(100):
        a1 = rng.randint(2, 5)
        a2 = rng.randint(1, 4)
        denom = a1 + a2
        if want_frac:
            if denom not in (4, 5, 6, 8):
                continue
            b_sum = rng.randint(-30, 50)
            num = 180 - b_sum
            x_val = Fraction(num, denom)
            if x_val.denominator not in (2, 4, 5) or x_val <= 3 or x_val >= 45:
                continue
        else:
            x_int = rng.randint(8, 32)
            x_val = Fraction(x_int)
            b_sum = 180 - denom * x_int
        # Split b_sum into b1, b2 so both angles are in [35, 145]
        b1 = rng.randint(-25, 45)
        b2 = b_sum - b1
        ang1 = a1 * x_val + b1
        ang2 = a2 * x_val + b2
        if 35 <= ang1 <= 145 and 35 <= ang2 <= 145 and (b1 != 0 or b2 != 0):
            break

    td = float(180 - float(ang1))
    svg = _draw_two_lines_transversal_8angles(
        0.0,
        0.0,
        td,
        {"U_BR": "∠1", "D_TR": "∠2"},
        parallel_marks=True,
        arc_sectors={"U_BR": "#2563eb", "D_TR": "#dc2626"},
    )
    e1 = _fmt_linear(a1, b1)
    e2 = _fmt_linear(a2, b2)
    q = (
        f"如圖，直線 L₁ ∥ L₂，被截線 M 所截，其中同側內角 ∠1 = ({e1})°、∠2 = ({e2})°。\n"
        f"求 x 的值（可填整數或最簡分數）。"
    )
    parts = [_make_part("part_1", "x 的值", "number")]
    sol = [
        "因為 L₁ ∥ L₂，同側內角互補，所以 ∠1 + ∠2 = 180°。",
        f"列式：({e1}) + ({e2}) = 180，化簡得 {a1 + a2}x + ({b1 + b2}) = 180。",
        f"移項得 {a1 + a2}x = {180 - b1 - b2}，故 x = {_fmt_frac(x_val)}。",
    ]
    return {
        "question": q,
        "answer": {"part_1": _fmt_frac(x_val)},
        "parts": parts,
        "reference_solution": sol,
        "svg": svg,
    }


def _gen_op26(order: int, seed: int, rng: random.Random) -> dict[str, Any]:
    """Order 26: Assessment 2 — Two parallels, broken APB opening right; given center & upper -> find lower."""
    u = rng.randint(24, 60)
    w_ang = rng.randint(24, 60)
    center = u + w_ang

    w, h = 360, 220
    y1, y2 = 48.0, 174.0
    yp = 110.0
    xp = 112.0
    xa = xp + (yp - y1) / math.tan(math.radians(u))
    xb = xp + (y2 - yp) / math.tan(math.radians(w_ang))
    max_x = max(xa, xb)
    if max_x > 292.0:
        shift = max_x - 292.0
        xa -= shift
        xp -= shift
        xb -= shift

    els: list[str] = [
        _svg_line(24, y1, 336, y1, "#1e293b", 2.2),
        _svg_line(24, y2, 336, y2, "#1e293b", 2.2),
        _svg_parallel_mark(312, y1, 0, 1, "#2563eb"),
        _svg_parallel_mark(312, y2, 0, 1, "#2563eb"),
        _svg_line(xa, y1, xp, yp, "#0f766e", 2.4),
        _svg_line(xp, yp, xb, y2, "#0f766e", 2.4),
        _svg_dot(xa, y1, 3.2),
        _svg_dot(xp, yp, 3.4, "#dc2626"),
        _svg_dot(xb, y2, 3.2),
        _svg_text(xa, y1 - 14, "A", 14),
        _svg_text(xp - 16, yp, "P", 14, "#dc2626"),
        _svg_text(xb, y2 + 16, "B", 14),
        _svg_text(14, y1, "L₁", 13),
        _svg_text(14, y2, "L₂", 13),
    ]
    # Upper acute angle u at A (between ray A->left 180 and A->P 180+u)
    els.append(_svg_arc(xa, y1, 22, 180, 180 + u, "#2563eb", 1.8))
    lx, ly = _sector_label_pos(xa, y1, 180, 180 + u, 38)
    els.append(_svg_text(lx, ly, f"{u}°", 12, "#2563eb"))
    # Center angle ∠APB (between P->B 360-w_ang and P->A u)
    els.append(_svg_arc(xp, yp, 22, 360 - w_ang, u, "#dc2626", 2.0))
    lx, ly = _sector_label_pos(xp, yp, 360 - w_ang, u, 40)
    els.append(_svg_text(lx, ly, f"{center}°", 12, "#dc2626"))
    # Lower acute angle ∠2 at B (between B->P 180-w_ang and B->left 180)
    els.append(_svg_arc(xb, y2, 22, 180 - w_ang, 180, "#059669", 2.0))
    lx, ly = _sector_label_pos(xb, y2, 180 - w_ang, 180, 36)
    els.append(_svg_text(lx, ly, "∠1", 12, "#059669"))

    svg = _svg_wrap(w, h, els)
    q = (
        f"如圖，直線 L₁ ∥ L₂，折線 A-P-B 開口向右（點 A 在 L₁ 上，點 B 在 L₂ 上）。\n"
        f"已知 ∠APB = {center}°，且線段 AP 與 L₁ 左側的銳夾角為 {u}°，求線段 BP 與 L₂ 左側的銳夾角 ∠1 的度數（僅填數字）。"
    )
    parts = [_make_part("part_1", "∠1 的度數（度）", "number")]
    sol = [
        "過點 P 作輔助線平行於 L₁ 與 L₂，將 ∠APB 分為上下兩個角。",
        f"由內錯角相等，上半部角等於 {u}°，下半部角等於 ∠1。",
        f"因此 {u}° + ∠1 = {center}°，得 ∠1 = {center}° - {u}° = {w_ang}°。",
    ]
    return {
        "question": q,
        "answer": {"part_1": str(w_ang)},
        "parts": parts,
        "reference_solution": sol,
        "svg": svg,
    }


def _gen_op27(order: int, seed: int, rng: random.Random) -> dict[str, Any]:
    """Order 27: Assessment 3 — 2 pairs of crossing lines, 3 angles given -> judge L1||L2, M1||M2, find 4th angle."""
    a = rng.randint(68, 112)
    b = 180 - a  # Always L1 || L2!
    m_par = _balanced_bool(order, seed, 0)
    if m_par:
        c = 180 - a
        m_ans = "是"
    else:
        delta = rng.choice([-16, -12, 12, 16])
        c = 180 - a + delta
        m_ans = "否"
    d = 180 - c  # Uniquely determined because L1 || L2!

    # Reasons
    ans2, p2_opts = _balanced_abc(
        rng,
        order,
        seed,
        1,
        f"同側內角互補（∠1 + ∠2 = {a}° + {b}° = 180°）",
        [
            "兩角為相等的對頂角",
            "兩角互餘（和為 90°）",
        ],
    )
    if m_par:
        c4 = f"同側內角互補（∠1 + ∠3 = {a}° + {c}° = 180°）"
        d4 = [
            f"同側內角不互補（∠1 + ∠3 ≠ 180°）",
            "因為 M₁ 與 M₂ 同時垂直於 L₁",
        ]
    else:
        c4 = f"同側內角不互補（∠1 + ∠3 = {a}° + {c}° = {a + c}° ≠ 180°）"
        d4 = [
            "同側內角互補（∠1 + ∠3 = 180°）",
            "因為 L₁ 與 L₂ 互相平行，故 M₁ 與 M₂ 也必平行",
        ]
    ans4, p4_opts = _balanced_abc(rng, order, seed, 2, c4, d4)

    # Exact SVG: L1 horizontal at y1=72, L2 horizontal at y2=162
    # Interior of quad: ∠1 at UL (between L1_right=0 and M1_down=360-a => M1_deg = 180-a)
    # Wait: check angle between ray_right (0°) and ray_down (180+m1_deg):
    # U_BR is between 180+m1_deg and 360 -> span = 180 - m1_deg = a => m1_deg = 180 - a.
    # D_TR is between 0 and m1_deg -> span = m1_deg = 180 - a = b! Exact!
    # At UR (L1 ∩ M2): U_BL is between 180 and 180+m2_deg -> span = m2_deg = c!
    # At DR (L2 ∩ M2): D_TL is between m2_deg and 180 -> span = 180 - m2_deg = 180 - c = d! Exact!
    w, h = 360, 232
    y1, y2 = 72.0, 162.0
    dy_half = (y2 - y1) / 2.0
    m1_deg = float(180 - a)
    m2_deg = float(c)
    cx1, cx2 = 118.0, 242.0
    cot1 = math.cos(math.radians(m1_deg)) / math.sin(math.radians(m1_deg))
    cot2 = math.cos(math.radians(m2_deg)) / math.sin(math.radians(m2_deg))
    ulx, dlx = cx1 + dy_half * cot1, cx1 - dy_half * cot1
    urx, drx = cx2 + dy_half * cot2, cx2 - dy_half * cot2

    m1x1, m1y1, m1x2, m1y2 = _line_endpoints_in_box(cx1, (y1 + y2) / 2.0, m1_deg, 24, 336, 18, 214)
    m2x1, m2y1, m2x2, m2y2 = _line_endpoints_in_box(cx2, (y1 + y2) / 2.0, m2_deg, 24, 336, 18, 214)

    els: list[str] = [
        _svg_line(22, y1, 338, y1, "#1e293b", 2.2),
        _svg_line(22, y2, 338, y2, "#1e293b", 2.2),
        _svg_line(m1x1, m1y1, m1x2, m1y2, "#0f766e", 2.2),
        _svg_line(m2x1, m2y1, m2x2, m2y2, "#7c3aed", 2.2),
        _svg_text(348, y1, "L₁", 13),
        _svg_text(348, y2, "L₂", 13),
        _svg_text((m1x1 if m1y1 < m1y2 else m1x2) - 10, 14, "M₁", 12, "#0f766e"),
        _svg_text((m2x1 if m2y1 < m2y2 else m2x2) + 10, 14, "M₂", 12, "#7c3aed"),
    ]
    # Draw interior arcs and labels ∠1..∠4
    quad_arcs = [
        (ulx, y1, 180.0 + m1_deg, 360.0, "∠1", "#dc2626"),
        (dlx, y2, 0.0, m1_deg, "∠2", "#dc2626"),
        (urx, y1, 180.0, 180.0 + m2_deg, "∠3", "#2563eb"),
        (drx, y2, m2_deg, 180.0, "∠4", "#059669"),
    ]
    for cx, cy, sa, sb, lbl, col in quad_arcs:
        els.append(_svg_arc(cx, cy, 18, sa, sb, col, 1.8))
        lx, ly = _sector_label_pos(cx, cy, sa, sb, 31)
        els.append(_svg_text(lx, ly, lbl, 12, col))

    svg = _svg_wrap(w, h, els)
    q = (
        f"如圖，直線 L₁、L₂ 與直線 M₁、M₂ 相交形成四個內角，已知 ∠1 = {a}°、∠2 = {b}°、∠3 = {c}°。\n"
        f"(1) 請判斷直線 L₁ 與 L₂ 是否平行？\n"
        f"(2) 請選出 (1) 的正確理由：\n{_format_abc_lines(p2_opts)}\n"
        f"(3) 請判斷直線 M₁ 與 M₂ 是否平行？\n"
        f"(4) 請選出 (3) 的正確理由：\n{_format_abc_lines(p4_opts)}\n"
        f"(5) 承上，請計算 ∠4 的度數（僅填數字）。"
    )
    parts = [
        _make_part("part_1", "L₁ 與 L₂ 是否平行", "yes_no"),
        _make_part("part_2", "L₁、L₂ 判定理由", "A_B_C"),
        _make_part("part_3", "M₁ 與 M₂ 是否平行", "yes_no"),
        _make_part("part_4", "M₁、M₂ 判定理由", "A_B_C"),
        _make_part("part_5", "∠4 的度數（度）", "number"),
    ]
    sol = [
        f"(1)(2) ∠1 + ∠2 = {a}° + {b}° = 180°，同側內角互補，故 L₁ ∥ L₂，選「是」與 ({ans2})。",
        (
            f"(3)(4) ∠1 + ∠3 = {a}° + {c}° = 180°，同側內角互補，故 M₁ ∥ M₂，選「是」與 ({ans4})。"
            if m_par
            else f"(3)(4) ∠1 + ∠3 = {a}° + {c}° = {a + c}° ≠ 180°，同側內角不互補，故 M₁ 與 M₂ 不平行，選「否」與 ({ans4})。"
        ),
        f"(5) 由 L₁ ∥ L₂ 可知 ∠3 與 ∠4 為同側內角，因此 ∠4 = 180° - ∠3 = 180° - {c}° = {d}°。",
    ]
    return {
        "question": q,
        "answer": {
            "part_1": "是",
            "part_2": ans2,
            "part_3": m_ans,
            "part_4": ans4,
            "part_5": str(d),
        },
        "parts": parts,
        "reference_solution": sol,
        "svg": svg,
    }


def _gen_op28(order: int, seed: int, rng: random.Random) -> dict[str, Any]:
    """Order 28: Assessment 4 — L1||L2 + transversal, same-side interior angle bisectors intersect at 90°."""
    half_a = rng.randint(26, 64)
    ang_a = 2 * half_a
    ang_b = 180 - ang_a
    half_b = 90 - half_a

    # Vary which side the bisectors open (right side of M) and slope of M
    td = float(180 - ang_a)  # U_BR = ang_a, D_TR = ang_b
    w, h = 360, 225
    y1, y2 = 60.0, 168.0
    dy_half = (y2 - y1) / 2.0
    cx = 138.0
    cot = math.cos(math.radians(td)) / math.sin(math.radians(td))
    ax, ay = cx + dy_half * cot, y1
    bx, by = cx - dy_half * cot, y2

    # Bisector of U_BR (between 180+td and 360) -> angle = 360 - half_a
    # Bisector of D_TR (between 0 and td) -> angle = half_b
    bis_a_deg = 360.0 - half_a
    bis_b_deg = float(half_b)
    px, py = _intersect_lines(ax, ay, bis_a_deg, bx, by, bis_b_deg)

    mx1, my1, mx2, my2 = _line_endpoints_in_box(cx, (y1 + y2) / 2.0, td, 32, 320, 18, 210)
    els: list[str] = [
        _svg_line(24, y1, 336, y1, "#1e293b", 2.2),
        _svg_line(24, y2, 336, y2, "#1e293b", 2.2),
        _svg_parallel_mark(46, y1, 0, 1, "#2563eb"),
        _svg_parallel_mark(46, y2, 0, 1, "#2563eb"),
        _svg_line(mx1, my1, mx2, my2, "#0f766e", 2.0),
        _svg_line(ax, ay, px, py, "#dc2626", 2.2),
        _svg_line(bx, by, px, py, "#dc2626", 2.2),
        # Equal angle arcs at A and B
        _svg_arc(ax, ay, 18, 180 + td, bis_a_deg, "#2563eb", 1.5),
        _svg_arc(ax, ay, 22, bis_a_deg, 360.0, "#2563eb", 1.5),
        _svg_arc(bx, by, 18, 0.0, bis_b_deg, "#059669", 1.5),
        _svg_arc(bx, by, 22, bis_b_deg, td, "#059669", 1.5),
        # Smooth arc at P (do NOT draw right-angle square to avoid leaking 90°)
        _svg_arc(px, py, 16, 180.0 - half_a, 180.0 + half_b, "#dc2626", 1.9),
        _svg_dot(ax, ay, 3.2),
        _svg_dot(bx, by, 3.2),
        _svg_dot(px, py, 3.5, "#dc2626"),
        _svg_text(ax - 12, ay - 14, "A", 13),
        _svg_text(bx - 12, by + 16, "B", 13),
        _svg_text(px + 14, py, "P", 14, "#dc2626"),
        _svg_text(346, y1, "L₁", 13),
        _svg_text(346, y2, "L₂", 13),
    ]
    svg = _svg_wrap(w, h, els)
    q = (
        f"如圖，直線 L₁ ∥ L₂，截線 M 交 L₁ 於 A、交 L₂ 於 B，其中同側內角 ∠A = {ang_a}°、∠B = {ang_b}°。\n"
        f"若 AP 與 BP 分別為此組同側內角的角平分線且交於點 P，求 ∠APB 的度數（僅填數字）。"
    )
    parts = [_make_part("part_1", "∠APB 的度數（度）", "number")]
    sol = [
        f"因為 L₁ ∥ L₂，同側內角互補，故 ∠A + ∠B = {ang_a}° + {ang_b}° = 180°。",
        f"AP 與 BP 為角平分線，所以 ∠PAB = {ang_a}° ÷ 2 = {half_a}°，∠PBA = {ang_b}° ÷ 2 = {half_b}°。",
        f"在 △APB 中，∠APB = 180° - ({half_a}° + {half_b}°) = 180° - 90° = 90°。",
    ]
    return {
        "question": q,
        "answer": {"part_1": "90"},
        "parts": parts,
        "reference_solution": sol,
        "svg": svg,
    }


def _gen_op29(order: int, seed: int, rng: random.Random) -> dict[str, Any]:
    """Order 29: Assessment 5 — Triangle ABC, P on AB, construct Q on AC with PQ||BC."""
    t_ratio = rng.choice([0.38, 0.45, 0.52, 0.58])
    ax_rel = rng.randint(44, 72)
    ay_rel = 26.0
    bx_rel, by_rel = 16.0, 114.0
    cx_rel, cy_rel = 100.0, float(rng.randint(102, 118))

    ans1, p1_opts = _balanced_abc(
        rng,
        order,
        seed,
        0,
        "以點 P 為頂點、PA 為一邊，用尺規複製與 ∠B 相等的同位角 ∠APQ，使另一邊交 AC 於點 Q",
        [
            "以點 A 為圓心、AP 長為半徑畫弧，交 AC 於點 Q",
            "過點 P 作 AB 的垂線，交 AC 於點 Q",
        ],
    )

    t_low = min(0.86, t_ratio + 0.28)
    t_high = max(0.14, t_ratio - 0.26)
    panel_specs = [("correct", t_ratio), ("wrong1", t_low), ("wrong2", t_high)]
    correct_idx = (seed + order * 7 + 13) % 3
    wrongs = [panel_specs[1], panel_specs[2]]
    rng.shuffle(wrongs)
    ordered = [None, None, None]
    ordered[correct_idx] = panel_specs[0]
    wi = 0
    for i in range(3):
        if ordered[i] is None:
            ordered[i] = wrongs[wi]
            wi += 1
    letters = ["A", "B", "C"]
    ans2 = letters[correct_idx]

    w, h = 380, 155
    panel_w = 116.0
    gap = 10.0
    start_x = 6.0
    els: list[str] = []
    for idx, spec in enumerate(ordered):
        ox = start_x + idx * (panel_w + gap)
        oy = 8.0
        els.append(
            f'<rect x="{_r(ox)}" y="{_r(oy)}" width="{_r(panel_w)}" height="139" '
            f'fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.2" rx="6"/>'
        )
        els.append(_svg_text(ox + 14, oy + 14, f"({letters[idx]})", 12, "#0f172a"))
        ax, ay = ox + ax_rel, oy + ay_rel
        bx, by = ox + bx_rel, oy + by_rel
        cx, cy = ox + cx_rel, oy + cy_rel
        px = ax + t_ratio * (bx - ax)
        py = ay + t_ratio * (by - ay)
        tq = spec[1]
        qx = ax + tq * (cx - ax)
        qy = ay + tq * (cy - ay)
        els.append(
            f'<polygon points="{_r(ax)},{_r(ay)} {_r(bx)},{_r(by)} {_r(cx)},{_r(cy)}" '
            f'fill="#e2e8f0" fill-opacity="0.45" stroke="#1e293b" stroke-width="1.8"/>'
        )
        els.append(_svg_line(px, py, qx, qy, "#2563eb", 2.2))
        els.append(_svg_dot(px, py, 2.8, "#dc2626"))
        els.append(_svg_dot(qx, qy, 2.8, "#2563eb"))
        els.append(_svg_text(ax, ay - 9, "A", 11))
        els.append(_svg_text(bx - 7, by + 10, "B", 11))
        els.append(_svg_text(cx + 7, cy + 10, "C", 11))
        els.append(_svg_text(px - 10, py - 2, "P", 11, "#dc2626"))
        els.append(_svg_text(qx + 10, qy - 2, "Q", 11, "#2563eb"))

    svg = _svg_wrap(w, h, els)
    q = (
        f"已知 △ABC 中，點 P 在邊 AB 上，欲在邊 AC 上作一點 Q 使得 PQ ∥ BC（可在手寫計算區練習尺規作圖）。\n"
        f"(1) 請選出正確的尺規作圖方法：\n{_format_abc_lines(p1_opts)}\n"
        f"(2) 下圖 (A)、(B)、(C) 中，哪一個正確呈現 PQ ∥ BC？"
    )
    parts = [
        _make_part("part_1", "正確的尺規作圖方法", "A_B_C"),
        _make_part("part_2", "正確的作圖結果（A/B/C）", "A_B_C"),
    ]
    sol = [
        f"(1) 過點 P 複製與 ∠B 相等的同位角 ∠APQ，由「同位角相等，兩直線平行」可得 PQ ∥ BC，故選 ({ans1})。",
        f"(2) 僅有圖 ({ans2}) 的線段 PQ 與邊 BC 方向一致（平行），故選 ({ans2})。",
    ]
    return {
        "question": q,
        "answer": {"part_1": ans1, "part_2": ans2},
        "parts": parts,
        "reference_solution": sol,
        "svg": svg,
    }


def _gen_op30(order: int, seed: int, rng: random.Random) -> dict[str, Any]:
    """Order 30: Challenge (Assessment 6) — Asymmetric quad translation vs reflection along extended side."""
    ang_a = rng.randint(66, 82)
    ang_d = rng.randint(98, 116)
    swap_order = _balanced_bool(order, seed, 0)

    # Panel 1: Translation along AD; Panel 2: Reflection across vertical axis perpendicular to AD
    w, h = 380, 170
    els: list[str] = []
    # Panel boxes
    for i, title in enumerate(("操作一：沿直線 AD 平移", "操作二：沿垂直 AD 的直線翻摺")):
        ox = 8.0 + i * 186.0
        els.append(
            f'<rect x="{_r(ox)}" y="8" width="178" height="154" fill="#f8fafc" stroke="#cbd5e1" stroke-width="1.2" rx="6"/>'
        )
        els.append(_svg_text(ox + 89, 22, title, 11, "#0f172a"))

    # Base asymmetric quad local coords (origin at A on y=132)
    # A=(0,0), D=(52,0), B=(len1*cos(ang_a), -len1*sin(ang_a)), C=(52+len2*cos(180-ang_d), -len2*sin(180-ang_d))
    l1, l2 = 56.0, 44.0
    dx_b = l1 * math.cos(math.radians(ang_a))
    dy_b = -l1 * math.sin(math.radians(ang_a))
    dx_c = 52.0 - l2 * math.cos(math.radians(180 - ang_d))
    dy_c = -l2 * math.sin(math.radians(180 - ang_d))

    # Panel 1 (Translation)
    y_base = 132.0
    ox1 = 22.0
    els.append(_svg_line(14, y_base, 180, y_base, "#64748b", 1.5, "4,3"))
    q1 = [(ox1, y_base), (ox1 + dx_b, y_base + dy_b), (ox1 + dx_c, y_base + dy_c), (ox1 + 52, y_base)]
    shift = 72.0
    q1t = [(x + shift, y) for x, y in q1]
    els.append(
        f'<polygon points="{" ".join(f"{_r(x)},{_r(y)}" for x, y in q1)}" fill="#dbeafe" fill-opacity="0.55" stroke="#1e293b" stroke-width="1.6"/>'
    )
    els.append(
        f'<polygon points="{" ".join(f"{_r(x)},{_r(y)}" for x, y in q1t)}" fill="#dcfce7" fill-opacity="0.55" stroke="#059669" stroke-width="1.6"/>'
    )
    els.append(_svg_line(q1[0][0], q1[0][1], q1[1][0], q1[1][1], "#2563eb", 2.6))
    els.append(_svg_line(q1t[0][0], q1t[0][1], q1t[1][0], q1t[1][1], "#2563eb", 2.6))
    els.append(_svg_text(q1[0][0] - 4, y_base + 12, "A", 11))
    els.append(_svg_text(q1[1][0] - 6, q1[1][1] - 8, "B", 11, "#2563eb"))
    els.append(_svg_text(q1[3][0] + 2, y_base + 12, "D", 11))
    els.append(_svg_text(q1t[0][0] - 2, y_base + 12, "A'", 11, "#059669"))
    els.append(_svg_text(q1t[1][0] - 4, q1t[1][1] - 8, "B'", 11, "#2563eb"))

    # Panel 2 (Reflection across axis x_mid = 283)
    ox2 = 212.0
    x_mid = 284.0
    els.append(_svg_line(200, y_base, 366, y_base, "#64748b", 1.5, "4,3"))
    els.append(_svg_line(x_mid, 38, x_mid, 148, "#dc2626", 1.4, "4,3"))
    q2 = [(ox2, y_base), (ox2 + dx_b, y_base + dy_b), (ox2 + dx_c, y_base + dy_c), (ox2 + 52, y_base)]
    q2r = [(2 * x_mid - x, y) for x, y in q2]
    els.append(
        f'<polygon points="{" ".join(f"{_r(x)},{_r(y)}" for x, y in q2)}" fill="#dbeafe" fill-opacity="0.55" stroke="#1e293b" stroke-width="1.6"/>'
    )
    els.append(
        f'<polygon points="{" ".join(f"{_r(x)},{_r(y)}" for x, y in q2r)}" fill="#fef3c7" fill-opacity="0.65" stroke="#d97706" stroke-width="1.6"/>'
    )
    els.append(_svg_line(q2[0][0], q2[0][1], q2[1][0], q2[1][1], "#2563eb", 2.6))
    els.append(_svg_line(q2r[0][0], q2r[0][1], q2r[1][0], q2r[1][1], "#dc2626", 2.6))
    els.append(_svg_text(q2[0][0] - 4, y_base + 12, "A", 11))
    els.append(_svg_text(q2[1][0] - 6, q2[1][1] - 8, "B", 11, "#2563eb"))
    els.append(_svg_text(q2r[0][0] + 6, y_base + 12, "A''", 11, "#d97706"))
    els.append(_svg_text(q2r[1][0] + 6, q2r[1][1] - 8, "B''", 11, "#dc2626"))

    svg = _svg_wrap(w, h, els)

    # Build translation question block and reflection question block
    tr_ans_yn = "是"
    tr_ans_r, tr_opts = _balanced_abc(
        rng,
        order,
        seed,
        1,
        f"平移不改變圖形方向，與直線 AD 所夾的同位角相等（皆為 {ang_a}°），故 A'B' ∥ AB",
        [
            "平移後兩線段長度相等，只要等長就必然平行",
            f"平移後同側內角皆為 {ang_a}°，因此互補而平行",
        ],
    )
    rf_ans_yn = "否"
    rf_ans_r, rf_opts = _balanced_abc(
        rng,
        order,
        seed,
        2,
        f"翻摺使方向左右反轉，AB 與 A''B'' 對直線 AD 的同側內角和為 2 × {ang_a}° = {2 * ang_a}° ≠ 180°，故不平行",
        [
            "翻摺會改變線段長度，所以兩對應邊不可能平行",
            "翻摺後的同位角永遠相等，因此其實一定平行",
        ],
    )

    if not swap_order:
        q = (
            f"如圖，四邊形 ABCD 為一般不對稱四邊形，其中 ∠BAD = {ang_a}°、∠ADC = {ang_d}°。\n"
            f"操作一將 ABCD 沿直線 AD 向右平移得 A'B'C'D'；操作二將 ABCD 沿垂直於 AD 的對稱軸翻摺得 A''B''C''D''。\n"
            f"(1) 在操作一（平移）中，對應邊 A'B' 與 AB 是否一定互相平行？\n"
            f"(2) 請選出 (1) 的正確理由：\n{_format_abc_lines(tr_opts)}\n"
            f"(3) 在操作二（翻摺）中，對應邊 A''B'' 與 AB 是否一定互相平行？\n"
            f"(4) 請選出 (3) 的正確理由：\n{_format_abc_lines(rf_opts)}"
        )
        ans = {"part_1": tr_ans_yn, "part_2": tr_ans_r, "part_3": rf_ans_yn, "part_4": rf_ans_r}
        parts = [
            _make_part("part_1", "平移後 A'B' 與 AB 是否平行", "yes_no"),
            _make_part("part_2", "平移判斷理由", "A_B_C"),
            _make_part("part_3", "翻摺後 A''B'' 與 AB 是否平行", "yes_no"),
            _make_part("part_4", "翻摺判斷理由", "A_B_C"),
        ]
        sol = [
            f"(1)(2) 平移保持圖形方向不變，直線 AD 為截線時同位角 ∠B'A'D' = ∠BAD = {ang_a}°，故 A'B' ∥ AB，選「是」與 ({tr_ans_r})。",
            f"(3)(4) 翻摺使方向反轉，AB 與 A''B'' 在截線 AD 上的同側內角和為 {ang_a}° + {ang_a}° = {2 * ang_a}° ≠ 180°，故不平行，選「否」與 ({rf_ans_r})。",
        ]
    else:
        q = (
            f"如圖，四邊形 ABCD 為一般不對稱四邊形，其中 ∠BAD = {ang_a}°、∠ADC = {ang_d}°。\n"
            f"操作一將 ABCD 沿直線 AD 向右平移得 A'B'C'D'；操作二將 ABCD 沿垂直於 AD 的對稱軸翻摺得 A''B''C''D''。\n"
            f"(1) 在操作二（翻摺）中，對應邊 A''B'' 與 AB 是否一定互相平行？\n"
            f"(2) 請選出 (1) 的正確理由：\n{_format_abc_lines(rf_opts)}\n"
            f"(3) 在操作一（平移）中，對應邊 A'B' 與 AB 是否一定互相平行？\n"
            f"(4) 請選出 (3) 的正確理由：\n{_format_abc_lines(tr_opts)}"
        )
        ans = {"part_1": rf_ans_yn, "part_2": rf_ans_r, "part_3": tr_ans_yn, "part_4": tr_ans_r}
        parts = [
            _make_part("part_1", "翻摺後 A''B'' 與 AB 是否平行", "yes_no"),
            _make_part("part_2", "翻摺判斷理由", "A_B_C"),
            _make_part("part_3", "平移後 A'B' 與 AB 是否平行", "yes_no"),
            _make_part("part_4", "平移判斷理由", "A_B_C"),
        ]
        sol = [
            f"(1)(2) 翻摺使方向反轉，AB 與 A''B'' 在截線 AD 上的同側內角和為 {ang_a}° + {ang_a}° = {2 * ang_a}° ≠ 180°，故不平行，選「否」與 ({rf_ans_r})。",
            f"(3)(4) 平移保持圖形方向不變，直線 AD 為截線時同位角 ∠B'A'D' = ∠BAD = {ang_a}°，故 A'B' ∥ AB，選「是」與 ({tr_ans_r})。",
        ]
    return {"question": q, "answer": ans, "parts": parts, "reference_solution": sol, "svg": svg}


_DISPATCH: dict[int, Any] = {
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
    28: _gen_op28,
    29: _gen_op29,
    30: _gen_op30,
}


# ---------------------------------------------------------------------------
# Public Gencode V3 API
# ---------------------------------------------------------------------------

def generate(order: int, seed: int) -> dict[str, Any]:
    """Generate a deterministic Gencode V3 payload for section 4-1."""
    if not isinstance(order, int) or order not in ORDER_TO_META:
        raise ValueError(f"Unsupported order: {order!r} (expected integer in 3..30)")
    if not isinstance(seed, int):
        raise ValueError(f"seed must be int, got {type(seed).__name__}")

    meta = ORDER_TO_META[order]
    rng = _make_rng(order, seed)
    core = _DISPATCH[order](order, seed, rng)

    answer_dict = dict(core["answer"])
    payload: dict[str, Any] = {
        "question_text": core["question"],
        "question": core["question"],
        "answer": answer_dict,
        "correct_answer": dict(answer_dict),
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
            "parts": core["parts"],
        },
        "reference_solution": list(core["reference_solution"]),
    }
    if meta["assessment_position"] is not None:
        payload["assessment_position"] = meta["assessment_position"]
    if "svg" in core and core["svg"]:
        payload["svg"] = core["svg"]
    return payload


def build(*, seed: int, domain_operation: str, constraints: dict[str, Any] | None = None) -> dict[str, Any]:
    """Build deterministic domain envelope for Gencode V3 runtime."""
    if domain_operation not in OP_TO_META:
        raise ValueError(f"Unknown domain_operation: {domain_operation!r}")
    meta = OP_TO_META[domain_operation]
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


def validate(envelope: dict[str, Any]) -> bool:
    """Validate deterministic envelope; reject operation/anchor/answer tampering."""
    if not isinstance(envelope, dict):
        return False
    op = envelope.get("domain_operation")
    givens = envelope.get("givens")
    if op not in OP_TO_META or not isinstance(givens, dict):
        return False
    meta = OP_TO_META[op]
    if givens.get("source_anchor_id") != meta["source_anchor_id"]:
        return False
    seed = givens.get("seed")
    if not isinstance(seed, int):
        return False
    rebuilt = build(seed=seed, domain_operation=op)
    return (
        envelope.get("answer") == rebuilt["answer"]
        and envelope.get("givens", {}).get("source_anchor_id") == rebuilt["givens"]["source_anchor_id"]
    )


def adapt(matrix: dict[str, Any], *, domain_operation: str, **_: Any) -> dict[str, Any]:
    """Adapt built envelope into exact generate(order, seed) payload."""
    if not validate(matrix) or matrix.get("domain_operation") != domain_operation:
        raise ValueError("Invalid or tampered matrix envelope")
    meta = OP_TO_META[domain_operation]
    return generate(meta["order"], matrix["givens"]["seed"])


import json as _host_json
import base64
import random
import re as _host_re
_raw_generate=generate
SCOPE=('junior_high', '數學2下', '4 平行與四邊形', '4-1 平行')
DOMAIN_KEY='junior_high.kangxuan_2down_41_parallel_lines'
FORMAL={r["operation"]:r for r in ({'order': 3, 'operation': 'junior_kx_2down_41_src03', 'skill_id': 'jh_數學2下_MeaningOfParallelLines', 'source_anchor_id': 'junior_high_math_jh_2_down_4-1_in_class_practice_003_003', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 4, 'operation': 'junior_kx_2down_41_src04', 'skill_id': 'jh_數學2下_MeaningOfParallelLines', 'source_anchor_id': 'junior_high_math_jh_2_down_4-1_in_class_practice_004_004', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 5, 'operation': 'junior_kx_2down_41_src05', 'skill_id': 'jh_數學2下_TransversalAndAngles', 'source_anchor_id': 'junior_high_math_jh_2_down_4-1_in_class_practice_005_005', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number')}, {'order': 6, 'operation': 'junior_kx_2down_41_src06', 'skill_id': 'jh_數學2下_TransversalAndAngles', 'source_anchor_id': 'junior_high_math_jh_2_down_4-1_in_class_practice_006_006', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C', 'A_B_C')}, {'order': 7, 'operation': 'junior_kx_2down_41_src07', 'skill_id': 'jh_數學2下_TransversalAndAngles', 'source_anchor_id': 'junior_high_math_jh_2_down_4-1_example_001_007', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'number', 'number', 'number', 'number')}, {'order': 8, 'operation': 'junior_kx_2down_41_src08', 'skill_id': 'jh_數學2下_TransversalAndAngles', 'source_anchor_id': 'junior_high_math_jh_2_down_4-1_in_class_practice_007_008', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 9, 'operation': 'junior_kx_2down_41_src09', 'skill_id': 'jh_數學2下_TransversalAndAngles', 'source_anchor_id': 'junior_high_math_jh_2_down_4-1_example_002_009', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'number')}, {'order': 10, 'operation': 'junior_kx_2down_41_src10', 'skill_id': 'jh_數學2下_TransversalAndAngles', 'source_anchor_id': 'junior_high_math_jh_2_down_4-1_in_class_practice_008_010', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number')}, {'order': 11, 'operation': 'junior_kx_2down_41_src11', 'skill_id': 'jh_數學2下_TransversalAndAngles', 'source_anchor_id': 'junior_high_math_jh_2_down_4-1_example_003_011', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 12, 'operation': 'junior_kx_2down_41_src12', 'skill_id': 'jh_數學2下_TransversalAndAngles', 'source_anchor_id': 'junior_high_math_jh_2_down_4-1_in_class_practice_009_012', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 13, 'operation': 'junior_kx_2down_41_src13', 'skill_id': 'jh_數學2下_TransversalAndAngles', 'source_anchor_id': 'junior_high_math_jh_2_down_4-1_example_004_013', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 14, 'operation': 'junior_kx_2down_41_src14', 'skill_id': 'jh_數學2下_TransversalAndAngles', 'source_anchor_id': 'junior_high_math_jh_2_down_4-1_in_class_practice_010_014', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 15, 'operation': 'junior_kx_2down_41_src15', 'skill_id': 'jh_數學2下_IdentifyingAndConstructingParallelLines', 'source_anchor_id': 'junior_high_math_jh_2_down_4-1_in_class_practice_011_015', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'yes_no', 'yes_no')}, {'order': 16, 'operation': 'junior_kx_2down_41_src16', 'skill_id': 'jh_數學2下_IdentifyingAndConstructingParallelLines', 'source_anchor_id': 'junior_high_math_jh_2_down_4-1_example_005_016', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 17, 'operation': 'junior_kx_2down_41_src17', 'skill_id': 'jh_數學2下_IdentifyingAndConstructingParallelLines', 'source_anchor_id': 'junior_high_math_jh_2_down_4-1_in_class_practice_012_017', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 18, 'operation': 'junior_kx_2down_41_src18', 'skill_id': 'jh_數學2下_IdentifyingAndConstructingParallelLines', 'source_anchor_id': 'junior_high_math_jh_2_down_4-1_in_class_practice_013_018', 'source_kind': 'thinking', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C',)}, {'order': 19, 'operation': 'junior_kx_2down_41_src19', 'skill_id': 'jh_數學2下_IdentifyingAndConstructingParallelLines', 'source_anchor_id': 'junior_high_math_jh_2_down_4-1_in_class_practice_014_019', 'source_kind': 'thinking', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C',)}, {'order': 20, 'operation': 'junior_kx_2down_41_src20', 'skill_id': 'jh_數學2下_IdentifyingAndConstructingParallelLines', 'source_anchor_id': 'junior_high_math_jh_2_down_4-1_in_class_practice_015_020', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 21, 'operation': 'junior_kx_2down_41_src21', 'skill_id': 'jh_數學2下_MeaningOfParallelLines', 'source_anchor_id': 'junior_high_math_jh_2_down_4-1_in_class_practice_016_021', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 22, 'operation': 'junior_kx_2down_41_src22', 'skill_id': 'jh_數學2下_MeaningOfParallelLines', 'source_anchor_id': 'junior_high_math_jh_2_down_4-1_in_class_practice_017_022', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 23, 'operation': 'junior_kx_2down_41_src23', 'skill_id': 'jh_數學2下_TransversalAndAngles', 'source_anchor_id': 'junior_high_math_jh_2_down_4-1_in_class_practice_018_023', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 24, 'operation': 'junior_kx_2down_41_src24', 'skill_id': 'jh_數學2下_IdentifyingAndConstructingParallelLines', 'source_anchor_id': 'junior_high_math_jh_2_down_4-1_in_class_practice_019_024', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 25, 'operation': 'junior_kx_2down_41_src25', 'skill_id': 'jh_數學2下_TransversalAndAngles', 'source_anchor_id': 'junior_high_math_jh_2_down_4-1_exercise_001_025', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 1, 'grading': 'objective', 'modes': ('number',)}, {'order': 26, 'operation': 'junior_kx_2down_41_src26', 'skill_id': 'jh_數學2下_TransversalAndAngles', 'source_anchor_id': 'junior_high_math_jh_2_down_4-1_exercise_002_026', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 2, 'grading': 'objective', 'modes': ('number',)}, {'order': 27, 'operation': 'junior_kx_2down_41_src27', 'skill_id': 'jh_數學2下_IdentifyingAndConstructingParallelLines', 'source_anchor_id': 'junior_high_math_jh_2_down_4-1_exercise_003_027', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 3, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'yes_no', 'A_B_C', 'number')}, {'order': 28, 'operation': 'junior_kx_2down_41_src28', 'skill_id': 'jh_數學2下_IdentifyingAndConstructingParallelLines', 'source_anchor_id': 'junior_high_math_jh_2_down_4-1_exercise_004_028', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 4, 'grading': 'objective', 'modes': ('number',)}, {'order': 29, 'operation': 'junior_kx_2down_41_src29', 'skill_id': 'jh_數學2下_IdentifyingAndConstructingParallelLines', 'source_anchor_id': 'junior_high_math_jh_2_down_4-1_exercise_005_029', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 5, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 30, 'operation': 'junior_kx_2down_41_src30', 'skill_id': 'jh_數學2下_IdentifyingAndConstructingParallelLines', 'source_anchor_id': 'junior_high_math_jh_2_down_4-1_exercise_006_030', 'source_kind': 'challenge', 'stage': 'assessment', 'assessment_position': 6, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'yes_no', 'A_B_C')})}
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
        if order in (20,29):
            # The three option diagrams are answer choices, not a writing canvas.
            # Keep each at a legible width on narrow phones, preserving geometry.
            from xml.etree import ElementTree as ET
            from copy import deepcopy
            ns="{http://www.w3.org/2000/svg}"
            root=ET.fromstring(svg)
            height=float(root.attrib["viewBox"].split()[3])
            children=list(root)
            starts=[i for i,e in enumerate(children) if e.tag==ns+"rect" and float(e.get("width","0"))==116]
            if len(starts)!=3:raise ValueError("unexpected_parallel_choice_panels")
            figures=[]
            for index,start in enumerate(starts):
                stop=starts[index+1] if index<2 else len(children)
                panel=ET.Element(ns+"svg",{"viewBox":f"0 0 126 {height:g}"})
                group=ET.SubElement(panel,ns+"g",{"transform":f"translate({-126*index} 0)"})
                for child in children[start:stop]:group.append(deepcopy(child))
                figures.append({"svg":ET.tostring(panel,encoding="unicode")})
            payload["image_base64"]=data_url(figures)
            payload["visual_spec"]={"kind":"image","placement":"stem","choice_panels":True,"handwriting_allowed":True,"alt":"A、B、C 作圖比較"}
        else:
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
