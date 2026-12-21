"""Reviewed Math4A unit 6 line questions, variants, answers and tutor hints."""
from __future__ import annotations

from base64 import b64encode
from fractions import Fraction
from hashlib import sha256
import re

ORDER = [
    "ex1", "pr1", "ex2", "pr2", "ex3", "pr3", "pr4", "ex4", "pr5",
    "ex5", "pr6", "ex6", "pr7",
    "ex7", "pr8", "ex8", "pr9", "ex9", "pr10",
    "ex10", "pr11", "ex11", "pr12", "ex12", "pr13",
    "ex13", "pr14",
    "tf1", "tf2", "tf3", "tf4", "tf5",
    "q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8", "q9",
    "q10", "q11", "q12", "q13", "q14",
]
WORKSHEET = ORDER[27:]

FIGURE_ORIGINALS = {"ex13", "pr14", "q8", "q13", "q14"}
FIXED_ORIGINAL = FIGURE_ORIGINALS
FIGURE_REASON = (
    "題面原圖的標號與位置依圖判定。保留經核對的教材原題與原圖，可依審核答案評分，"
    "不把原圖套用到不同條件，也不把固定原題當成隨機變題。原圖放在可手寫的題幹層。"
)
FIXED_ORIGINAL_REASON = {key: FIGURE_REASON for key in FIGURE_ORIGINALS}

OPERATIONS = {
    "ex1": "m4a_u06_parametric_from_point_and_direction_membership",
    "pr1": "m4a_u06_point_on_parametric_line_unknown_coordinates",
    "ex2": "m4a_u06_parametric_through_two_points",
    "pr2": "m4a_u06_recover_parametric_coefficients",
    "ex3": "m4a_u06_proportional_through_two_points",
    "pr3": "m4a_u06_recover_proportional_coefficients",
    "pr4": "m4a_u06_proportional_to_parametric",
    "ex4": "m4a_u06_two_plane_form_and_parametric",
    "pr5": "m4a_u06_two_plane_form_and_parametric_coefficients",
    "ex5": "m4a_u06_line_plane_intersection_cases",
    "pr6": "m4a_u06_line_plane_intersection_point",
    "ex6": "m4a_u06_projection_of_point_on_plane",
    "pr7": "m4a_u06_reflection_of_point_over_plane",
    "ex7": "m4a_u06_parallel_and_coincident_lines",
    "pr8": "m4a_u06_coincident_line_coefficients",
    "ex8": "m4a_u06_intersecting_and_skew_lines",
    "pr9": "m4a_u06_intersection_of_two_lines",
    "ex9": "m4a_u06_plane_determined_by_parallel_lines",
    "pr10": "m4a_u06_plane_determined_by_intersecting_lines",
    "ex10": "m4a_u06_projection_and_distance_from_point_to_line",
    "pr11": "m4a_u06_distance_from_point_to_line",
    "ex11": "m4a_u06_distance_between_parallel_lines",
    "pr12": "m4a_u06_distance_between_parallel_lines_practice",
    "ex12": "m4a_u06_common_perpendicular_and_skew_distance",
    "pr13": "m4a_u06_distance_between_skew_lines",
    "ex13": "m4a_u06_figure_penrose_triangle_lengths_and_point",
    "pr14": "m4a_u06_figure_penrose_camera_position",
    "tf1": "m4a_u06_assessment_linear_equation_in_space_statement",
    "tf2": "m4a_u06_assessment_parametric_direction_statement",
    "tf3": "m4a_u06_assessment_point_on_proportional_line_statement",
    "tf4": "m4a_u06_assessment_line_perpendicular_to_plane_statement",
    "tf5": "m4a_u06_assessment_coincident_lines_statement",
    "q1": "m4a_u06_assessment_parametric_proportional_and_point",
    "q2": "m4a_u06_assessment_two_plane_parametric_coefficients",
    "q3": "m4a_u06_assessment_plane_and_three_lines",
    "q4": "m4a_u06_assessment_coincident_proportional_coefficients",
    "q5": "m4a_u06_assessment_intersecting_lines_parameter_and_point",
    "q6": "m4a_u06_assessment_plane_through_point_and_line",
    "q7": "m4a_u06_assessment_origin_to_two_plane_line_distance",
    "q8": "m4a_u06_assessment_figure_cube_volume_from_parallel_edges",
    "q9": "m4a_u06_assessment_ray_meets_wall",
    "q10": "m4a_u06_assessment_line_on_plane_closest_point_direction",
    "q11": "m4a_u06_assessment_parallel_plane_and_skew_distance",
    "q12": "m4a_u06_assessment_line_contained_in_plane_coefficients",
    "q13": "m4a_u06_assessment_figure_fan_plane_and_radius",
    "q14": "m4a_u06_assessment_figure_faucet_parallel_and_skew_distances",
}

CONCEPTS = {
    "ex6": "projection_on_plane",
    "pr7": "reflection_over_plane",
    "ex10": "point_to_line_distance",
    "pr11": "point_to_line_distance",
    "q7": "point_to_line_distance",
    "ex11": "parallel_line_distance",
    "pr12": "parallel_line_distance",
    "q8": "parallel_line_distance",
    "ex12": "skew_line_distance",
    "pr13": "skew_line_distance",
    "q11": "skew_line_distance",
    "q14": "parallel_and_skew_line_distance",
    "q9": "ray_plane_intersection",
}

BOUNDARY_NOTES = {
    "parametric": "參數式可重新參數化：方向向量可乘上任一非零常數，基點可以是直線上的任一點。坐標依 x、y、z 的順序。",
    "proportional": "比例式中方向分量為 0 時，該坐標固定，必須寫成該坐標等於定值，不能寫成分母為 0 的分式。",
    "two_planes": "同一交線的兩面式可以交換兩個方程式的順序，也可以改寫成等價的方程式。",
    "plane_equation": "平面方程式可乘上任一非零常數。",
    "relations": "直線與平面的包含、平行、恰交於一點、垂直要分開判斷；兩直線的重合、平行、交於一點、歪斜要分開判斷。",
    "distances": "點到直線的距離、兩平行線的距離與兩歪斜線的距離是不同概念，各自評分。",
    "projection": "點在平面上的投影與點對於平面的對稱點分開處理。",
    "ray": "基礎題9的雷射光束是射線，交點對應的參數不能是負數。",
    "figures": FIGURE_REASON,
    "practice14": "隨堂練習14已補上已知條件 P=(-4,-2,19)、Q=(10,12,5)，可獨立作答，並保留圖(c)。",
    "assessment": "章末依教材順序列出 19 個題位，不計總分，也不計入技能掌握。重出只更換目前這一題。",
}

TF_CHOICES = [{"label": "○", "value": "○", "text": "○"}, {"label": "×", "value": "×", "text": "×"}]


def frac(value):
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    sign = "-" if value < 0 else ""
    return rf"{sign}\frac{{{abs(value.numerator)}}}{{{value.denominator}}}"


def _square_free(value):
    outside, inside, factor = 1, int(value), 2
    while factor * factor <= inside:
        while inside % (factor * factor) == 0:
            inside //= factor * factor
            outside *= factor
        factor += 1
    return outside, inside


def radical(square):
    square = Fraction(square)
    if square < 0:
        raise ValueError("negative square")
    outside_num, inside = _square_free(square.numerator * square.denominator)
    outside = Fraction(outside_num, square.denominator)
    if inside == 1:
        return frac(outside)
    root = rf"\sqrt{{{inside}}}"
    if outside == 1:
        return root
    if outside.denominator == 1:
        return f"{outside.numerator}{root}"
    coefficient = "" if outside.numerator == 1 else str(outside.numerator)
    return rf"\frac{{{coefficient}{root}}}{{{outside.denominator}}}"


def point(values):
    return "(" + ", ".join(frac(value) for value in values) + ")"


def plain_number(value):
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    return f"{value.numerator}/{value.denominator}"


def plain_point(values):
    return "(" + ", ".join(plain_number(value) for value in values) + ")"


def tex_point(values, name=""):
    body = ",\\ ".join(frac(value) for value in values)
    return rf"\({name}\left ( {{ {body} }} \right )\)"


def tex_vec(values, name=""):
    body = ",\\ ".join(frac(value) for value in values)
    prefix = rf"\vec{{{name}}}=" if name else ""
    return rf"\({prefix}\left ( {{ {body} }} \right )\)"


def linear_tex(coefficients, constant=None):
    pieces = []
    for coefficient, variable in zip(coefficients, "xyz"):
        coefficient = Fraction(coefficient)
        if coefficient == 0:
            continue
        magnitude = abs(coefficient)
        body = variable if magnitude == 1 else f"{frac(magnitude)}{variable}"
        if not pieces:
            pieces.append(("-" if coefficient < 0 else "") + body)
        else:
            pieces.append((" - " if coefficient < 0 else " + ") + body)
    text = "".join(pieces) or "0"
    if constant is not None:
        text += "=" + frac(constant)
    return text


def _signed_term(coefficient, parameter="t"):
    coefficient = Fraction(coefficient)
    if coefficient == 0:
        return ""
    magnitude = abs(coefficient)
    body = parameter if magnitude == 1 else f"{frac(magnitude)}{parameter}"
    return ("-" if coefficient < 0 else "+") + body


def parametric_tex(base, direction):
    rows = []
    for name, value, slope in zip("xyz", base, direction):
        value = Fraction(value)
        term = _signed_term(slope)
        if value == 0 and term:
            body = term[1:] if term.startswith("+") else term
        else:
            body = frac(value) + term
        rows.append(f"{name}={body}")
    return r"\(\left \{ \begin{array}{l} " + r" \\ ".join(rows) + r" \end{array} \right.\)"


def parametric_answer(base, direction):
    return f"(x, y, z) = {plain_point(base)} + t{plain_point(direction)}"


def proportional_tex(base, direction, name="L"):
    pieces = []
    for variable, origin, slope in zip("xyz", base, direction):
        origin = Fraction(origin)
        if Fraction(slope) == 0:
            continue
        numerator = variable if origin == 0 else f"{variable}{'-' if origin > 0 else '+'}{frac(abs(origin))}"
        pieces.append(rf"\frac {{ {numerator} }} {{ {frac(slope)} }}")
    fixed = [
        f"{variable}={frac(origin)}"
        for variable, origin, slope in zip("xyz", base, direction) if Fraction(slope) == 0
    ]
    prefix = rf"{name}\,\ :\ \," if name else ""
    body = "=".join(pieces)
    if fixed:
        body += ",\\ " + ",\\ ".join(fixed)
    return rf"\({prefix}{body}\)"


def proportional_answer(base, direction):
    pieces, fixed = [], []
    for variable, origin, slope in zip("xyz", base, direction):
        origin = Fraction(origin)
        if Fraction(slope) == 0:
            fixed.append(f"{variable}={plain_number(origin)}")
            continue
        numerator = variable if origin == 0 else f"{variable}{'-' if origin > 0 else '+'}{plain_number(abs(origin))}"
        pieces.append(f"({numerator})/({plain_number(slope)})")
    fixed = [f"{item.split('=')[0]}={plain_number(Fraction(item.split('=')[1].replace(chr(92) + 'frac', '')))}" if False else item for item in fixed]
    return ", ".join(["=".join(pieces), *fixed])


def plane_tex(coefficients, constant, name=None):
    prefix = rf"{name} \,\ :\ \," if name else ""
    return rf"\({prefix}{linear_tex(coefficients, constant)}\)"


def two_plane_tex(planes):
    return r"\(\left \{ \begin{array}{l} " + r" \\ ".join(linear_tex(p[:3], p[3]) for p in planes) + r" \end{array} \right.\)"


def two_plane_answer(planes):
    return ", ".join(linear_tex(p[:3], p[3]) for p in planes)


def cross(a, b):
    return (
        Fraction(a[1]) * Fraction(b[2]) - Fraction(a[2]) * Fraction(b[1]),
        Fraction(a[2]) * Fraction(b[0]) - Fraction(a[0]) * Fraction(b[2]),
        Fraction(a[0]) * Fraction(b[1]) - Fraction(a[1]) * Fraction(b[0]),
    )


def dot(a, b):
    return sum((Fraction(x) * Fraction(y) for x, y in zip(a, b)), Fraction(0))


def sub(a, b):
    return tuple(Fraction(x) - Fraction(y) for x, y in zip(a, b))


def add(a, b):
    return tuple(Fraction(x) + Fraction(y) for x, y in zip(a, b))


def scale(k, a):
    return tuple(Fraction(k) * Fraction(x) for x in a)


def norm2(a):
    return dot(a, a)


def parallel(a, b):
    return cross(a, b) == (0, 0, 0)


def on_line(p, base, direction):
    return parallel(sub(p, base), direction)


def pick(seed, key, options):
    offset = sum(ord(char) for char in key)
    return options[(int(seed) - 1 + offset) % len(options)]


def _part(key, label, answer, checker, **extra):
    return {"key": key, "label": label, "answer": str(answer), "checker": checker, "scored": True, **extra}


def num_part(key, label, value, **extra):
    expression = extra.get("expression")
    checker = "relation" if expression else "number"
    return _part(key, label, value if isinstance(value, str) else frac(value), checker, **extra)


def vector_part(key, label, values, dimension=None, **extra):
    dimension = dimension or len(values)
    return _part(key, label, point(values), "vector", dimension=dimension, **extra)


def parametric_part(key, label, base, direction):
    return _part(key, label, parametric_answer(base, direction), "parametric_line",
                 line={"point": [str(Fraction(v)) for v in base], "direction": [str(Fraction(v)) for v in direction]})


def proportional_part(key, label, base, direction):
    return _part(key, label, proportional_answer(base, direction), "proportional_line",
                 line={"point": [str(Fraction(v)) for v in base], "direction": [str(Fraction(v)) for v in direction]})


def two_plane_part(key, label, planes):
    return _part(key, label, two_plane_answer(planes), "two_plane_line",
                 planes=[[str(Fraction(v)) for v in plane] for plane in planes])


def plane_part(key, label, normal, constant):
    normal = tuple(Fraction(value) for value in normal)
    return _part(key, label, linear_tex(normal, Fraction(constant)), "plane_equation",
                 plane=[str(value) for value in (*normal, Fraction(constant))])


def class_part(key, label, answer, family):
    allowed = {
        "line_plane": ("包含", "平行", "交於一點"),
        "line_line": ("重合", "平行", "交於一點", "歪斜"),
    }[family]
    assert answer in allowed
    return _part(key, label, answer, "relation_class", family=family,
                 choices=[{"label": name, "value": name, "text": name} for name in allowed])


def membership_part(key, label, yes):
    return _part(key, label, "是" if yes else "否", "membership",
                 choices=[{"label": name, "value": name, "text": name} for name in ("是", "否")])


def tf_part(answer):
    return _part("truth", "○ 或 ×", answer, "true_false", choices=TF_CHOICES)


def endpoint_part(key, label, first, second):
    return _part(key, label, f"{point(first)}, {point(second)}", "point_pair",
                 endpoints=[point(first), point(second)])


def projection_on_plane(a, normal, constant):
    t = (Fraction(constant) - dot(normal, a)) / norm2(normal)
    return add(a, scale(t, normal)), t


def projection_on_line(p, base, direction):
    t = dot(sub(p, base), direction) / norm2(direction)
    return add(base, scale(t, direction))


def distance_point_line(p, base, direction):
    return norm2(cross(sub(p, base), direction)) / norm2(direction)


def skew_distance_square(p1, d1, p2, d2):
    normal = cross(d1, d2)
    return dot(sub(p2, p1), normal) ** 2 / norm2(normal)


def line_plane_relation(base, direction, normal, constant):
    if dot(normal, direction) != 0:
        if parallel(normal, direction):
            return "垂直"
        return "交於一點"
    return "包含" if dot(normal, base) == Fraction(constant) else "平行"


def line_line_relation(p1, d1, p2, d2):
    if parallel(d1, d2):
        return "重合" if on_line(p2, p1, d1) else "平行"
    if dot(cross(d1, d2), sub(p2, p1)) == 0:
        return "交於一點"
    return "歪斜"


def intersect_lines(p1, d1, p2, d2):
    # Solve p1 + t d1 = p2 + s d2 using two coordinates.
    for i, j in ((0, 1), (0, 2), (1, 2)):
        det = d1[i] * (-d2[j]) - d1[j] * (-d2[i])
        if det == 0:
            continue
        rhs_i = p2[i] - p1[i]
        rhs_j = p2[j] - p1[j]
        t = (rhs_i * (-d2[j]) - rhs_j * (-d2[i])) / det
        result = add(p1, scale(t, d1))
        if on_line(result, p2, d2):
            return result
    raise ValueError("lines do not meet")


def intersect_line_plane(base, direction, normal, constant):
    denominator = dot(normal, direction)
    if denominator == 0:
        raise ValueError("line parallel to plane")
    t = (Fraction(constant) - dot(normal, base)) / denominator
    return add(base, scale(t, direction)), t


def common_perpendicular(p1, d1, p2, d2):
    w = sub(p1, p2)
    a, b, c = norm2(d1), dot(d1, d2), norm2(d2)
    d, e = dot(d1, w), dot(d2, w)
    denominator = a * c - b * b
    t = (b * e - c * d) / denominator
    s = (a * e - b * d) / denominator
    return add(p1, scale(t, d1)), add(p2, scale(s, d2))


def _png_url(raw):
    return "data:image/png;base64," + b64encode(raw).decode("ascii")


def shift_case(seed, key):
    """Choose a small integer shift so variants stay exact and differ across seeds."""
    return pick(seed, key, [-3, -2, -1, 1, 2, 3, 4])


def _original(key, source):
    text = source["problem_text"]
    if key == "ex1":
        parts = [
            parametric_part("parametric", "(1) 參數式", (2, -1, 3), (1, 2, -2)),
            membership_part("p", "(2) P 是否在直線 L 上", True),
            membership_part("q", "(2) Q 是否在直線 L 上", False),
        ]
        solution = "(1) 參數式為 x=2+t，y=-1+2t，z=3-2t。(2) P 對應 t=1，在 L 上；Q 沒有共同的 t，不在 L 上。"
    elif key == "pr1":
        parts = [
            parametric_part("parametric", "(1) 參數式", (-3, 1, -1), (1, -2, 2)),
            num_part("h", "(2) h", -5, expression="h"),
            num_part("k", "(2) k", 5, expression="k"),
        ]
        solution = "(1) 參數式為 x=-3+t，y=1-2t，z=-1+2t。(2) 由 x=0 得 t=3，所以 h=-5，k=5。"
    elif key == "ex2":
        parts = [parametric_part("parametric", "參數式", (2, -1, 3), (-2, -4, 4))]
        solution = "AB=(-2,-4,4) 是方向向量，參數式可寫成 x=2-2t，y=-1-4t，z=3+4t。方向向量的非零倍與直線上的其他基點也表示同一直線。"
    elif key == "pr2":
        parts = [num_part("b", "b", 2, expression="b"), num_part("c", "c", -3, expression="c"),
                 num_part("z0", "z₀", -3, expression="z_0")]
        solution = "AB=(-2,-2,3)。x 的係數 2 是 AB 的 -1 倍，所以 b=2，c=-3。直線通過 A，z₀=-3。"
    elif key == "ex3":
        parts = [proportional_part("proportional", "比例式", (5, 4, -3), (-2, -3, 4))]
        solution = "AB=(-2,-3,4)，比例式為 (x-5)/(-2)=(y-4)/(-3)=(z+3)/4。"
    elif key == "pr3":
        parts = [num_part("a", "a", -2, expression="a"), num_part("b", "b", 4, expression="b"),
                 num_part("x0", "x₀", 3, expression="x_0"), num_part("y0", "y₀", -1, expression="y_0")]
        solution = "AB=(2,-4,-2)。z 的分母 2 是 AB 第三分量的 -1 倍，所以 a=-2，b=4。由 B 得 x₀=3，y₀=-1。"
    elif key == "pr4":
        parts = [parametric_part("parametric", "參數式", (1, -2, 3), (2, 3, -1))]
        solution = "直線通過 (1,-2,3)，方向向量為 (2,3,-1)，參數式為 x=1+2t，y=-2+3t，z=3-t。"
    elif key == "ex4":
        parts = [
            two_plane_part("two_planes", "(1) 兩面式", [(3, 2, 1, 4), (1, 2, 3, -4)]),
            parametric_part("parametric", "(2) 參數式", (4, -4, 0), (1, -2, 1)),
        ]
        solution = "(1) 兩面式由兩個平面方程式組成：3x+2y+z=4，x+2y+3z=-4。(2) 令 z=t，得 x=4+t，y=-4-2t，z=t。"
    elif key == "pr5":
        parts = [
            two_plane_part("two_planes", "(1) 兩面式", [(1, 3, 1, 7), (2, 1, -3, 4)]),
            num_part("a", "(2) a", 2, expression="a"), num_part("b", "(2) b", -1, expression="b"),
            num_part("x0", "(2) x₀", 1, expression="x_0"), num_part("y0", "(2) y₀", 2, expression="y_0"),
        ]
        solution = "(1) 兩面式為 x+3y+z=7，2x+y-3z=4。(2) 令 z=t，解得 x=1+2t，y=2-t，所以 a=2，b=-1，x₀=1，y₀=2。"
    elif key == "ex5":
        parts = [
            class_part("first", "(1) L 與 E₁", "交於一點", "line_plane"),
            class_part("second", "(2) L 與 E₂", "包含", "line_plane"),
            class_part("third", "(3) L 與 E₃", "平行", "line_plane"),
        ]
        solution = "(1) 代入得 t=2，L 與 E₁ 恰交於一點。(2) 代入得 0=0，L 落在 E₂ 上。(3) 代入得 0=2，L 與 E₃ 平行。"
    elif key == "pr6":
        parts = [vector_part("intersection", "交點坐標", (0, 2, -2))]
        solution = "直線上的點為 (-2+2t, 1+t, -2t)。代入平面得 t=1，交點為 (0,2,-2)。"
    elif key == "ex6":
        parts = [vector_part("projection", "投影點坐標", (-4, -3, 1))]
        solution = "由 A 沿法向量 (1,2,3) 作直線，代入平面得 t=-1，投影點為 (-4,-3,1)。"
    elif key == "pr7":
        parts = [vector_part("reflection", "對稱點坐標", (5, 0, 7))]
        solution = "A 到平面的投影是對稱線段的中點。投影參數 t=1，投影點為 (3,1,5)，對稱點為 (5,0,7)。"
    elif key == "ex7":
        parts = [
            class_part("first", "(1) L 與 L₁", "平行", "line_line"),
            class_part("second", "(2) L 與 L₂", "重合", "line_line"),
        ]
        solution = "(1) 方向向量平行，且 L 上的點 (1,2,3) 不在 L₁ 上，所以平行。(2) 方向向量平行，且 (1,2,3) 在 L₂ 上，所以重合。"
    elif key == "pr8":
        parts = [num_part("a", "a", -2, expression="a"), num_part("b", "b", 2, expression="b"),
                 num_part("y0", "y₀", 1, expression="y_0"), num_part("z0", "z₀", 4, expression="z_0")]
        solution = "兩直線重合，方向向量成比例，a=-2，b=2。L₂ 上的點 (-1,y₀,z₀) 在 L₁ 上，得 y₀=1，z₀=4。"
    elif key == "ex8":
        parts = [
            class_part("first", "(1) L 與 L₁", "交於一點", "line_line"),
            class_part("second", "(2) L 與 L₂", "歪斜", "line_line"),
        ]
        solution = "(1) 參數 equations 有共同解，L 與 L₁ 交於一點 (2,1,-3)。(2) 方向不平行且前兩個方程的解不滿足第三個，L 與 L₂ 歪斜。"
    elif key == "pr9":
        parts = [vector_part("intersection", "交點坐標", (3, -2, 3))]
        solution = "令兩直線的參數式相等，解得交點 (3,-2,3)。"
    elif key == "ex9":
        parts = [plane_part("plane", "平面 E 的方程式", (5, 0, 1), 4)]
        solution = "兩平行線的方向為 (1,1,-5)，連接兩線上點的向量為 (-1,0,3)，外積為 (5,0,1)。平面通過 (1,1,-1)，方程式為 5x+z=4。"
    elif key == "pr10":
        parts = [plane_part("plane", "平面 E 的方程式", (5, -2, 1), 7)]
        solution = "兩方向向量 (1,2,-1) 與 (1,3,1) 的外積為 (5,-2,1)，平面通過 (2,1,-1)，方程式為 5x-2y+z=7。"
    elif key == "ex10":
        parts = [vector_part("projection", "(1) 投影點", (-1, 0, 2)), num_part("distance", "(2) 距離", 6)]
        solution = "(1) 投影點 Q 滿足 PQ 垂直於方向向量，得 Q=(-1,0,2)。(2) PQ=6。"
    elif key == "pr11":
        parts = [num_part("distance", "距離", 7)]
        solution = "點到直線的距離為 7。"
    elif key == "ex11":
        parts = [num_part("distance", "距離", 7)]
        solution = "兩直線平行，距離等於 L₁ 上一點到 L₂ 的距離，為 7。"
    elif key == "pr12":
        parts = [num_part("distance", "距離", 3)]
        solution = "兩平行線的距離為 3。"
    elif key == "ex12":
        parts = [
            endpoint_part("endpoints", "(1) 公垂線段的兩端點", (1, 0, -1), (3, 1, 1)),
            num_part("distance", "(2) 距離", 3),
        ]
        solution = "(1) 公垂線段兩端點為 (1,0,-1) 與 (3,1,1)。(2) 兩端點距離為 3。"
    elif key == "pr13":
        parts = [num_part("distance", "距離", r"2\sqrt{3}")]
        solution = "兩歪斜線的距離為 2√3。"
    elif key == "ex13":
        parts = [
            num_part("length", "(1) 長度（公尺）", 14),
            vector_part("st", "(2) (s, t)", (3, 2), dimension=2),
            vector_part("q", "(3) Q 的坐標", (10, 12, 5)),
        ]
        solution = "(1) AP=14，每根木頭長 14 公尺。(2) 三個方向互相垂直，(s,t)=(3,2)。(3) Q=(10,12,5)。"
    elif key == "pr14":
        parts = [vector_part("camera", "相機所在位置的坐標", (13, 15, 2))]
        solution = "相機、P、Q 共線，且相機離地面 2 公尺，即 z=2。由 P=(-4,-2,19) 與 Q=(10,12,5) 得相機位置 (13,15,2)。"
    elif key == "tf1":
        parts = [tf_part("×")]
        solution = "在空間中，x+y=2 表示平行於 z 軸的平面，不是直線，敘述錯誤。"
    elif key == "tf2":
        parts = [tf_part("○")]
        solution = "參數式中 t 的係數 (2,-1,3) 是方向向量，敘述正確。"
    elif key == "tf3":
        parts = [tf_part("×")]
        solution = "代入 (1,2,3) 得 -1、-1、1，三個比值不全相等，點不在直線上，敘述錯誤。"
    elif key == "tf4":
        parts = [tf_part("○")]
        solution = "直線方向 (1,2,3) 與平面法向量 (1,2,3) 平行，直線與平面垂直，敘述正確。"
    elif key == "tf5":
        parts = [tf_part("○")]
        solution = "L₂ 的方向 (4,-2,6) 是 (2,-1,3) 的 2 倍，且 (1,2,-1) 在 L₁ 上，兩直線重合，敘述正確。"
    elif key == "q1":
        parts = [
            parametric_part("parametric", "(1) 參數式", (2, -1, 1), (1, 2, 1)),
            proportional_part("proportional", "(2) 比例式", (2, -1, 1), (1, 2, 1)),
            num_part("h", "(3) h", -5, expression="h"), num_part("k", "(3) k", -1, expression="k"),
        ]
        solution = "(1) AB=(2,4,2)，參數式可寫成 (x,y,z)=(2,-1,1)+t(1,2,1)。(2) 比例式為 (x-2)/1=(y+1)/2=(z-1)/1。(3) 由 x=0 得 t=-2，h=-5，k=-1。"
    elif key == "q2":
        parts = [num_part("a", "a", 1, expression="a"), num_part("b", "b", -2, expression="b"),
                 num_part("x0", "x₀", 0, expression="x_0"), num_part("y0", "y₀", 2, expression="y_0")]
        solution = "令 z=-2+t，解兩面式得 x=t，y=2-2t，所以 a=1，b=-2，x₀=0，y₀=2。"
    elif key == "q3":
        parts = [
            class_part("first", "(1) E 與 L₁", "包含", "line_plane"),
            class_part("second", "(2) E 與 L₂", "平行", "line_plane"),
            class_part("third", "(3) E 與 L₃ 的相交情形", "交於一點", "line_plane"),
            vector_part("intersection", "(3) 交點坐標", (3, 1, 0)),
        ]
        solution = "(1) L₁ 落在 E 上。(2) L₂ 與 E 平行。(3) L₃ 與 E 交於 (3,1,0)。"
    elif key == "q4":
        parts = [num_part("b", "b", -4, expression="b"), num_part("c", "c", 6, expression="c"),
                 num_part("x0", "x₀", 1, expression="x_0"), num_part("y0", "y₀", 2, expression="y_0")]
        solution = "方向向量成 -2 倍，b=-4，c=6。點 (x₀,y₀,-3) 在 L₁ 上，x₀=1，y₀=2。"
    elif key == "q5":
        parts = [num_part("z0", "z₀", 3, expression="z_0"), vector_part("intersection", "交點坐標", (1, 2, 3))]
        solution = "兩直線交於一點時 z₀=3，交點為 (1,2,3)。"
    elif key == "q6":
        parts = [plane_part("plane", "平面 E 的方程式", (3, 2, 1), 4)]
        solution = "平面包含直線，法向量垂直於直線方向，且平面通過 A。方程式為 3x+2y+z=4。"
    elif key == "q7":
        parts = [num_part("distance", "距離", 3)]
        solution = "直線為 x+y=4，z=1。原點到此直線的距離為 3。"
    elif key == "q8":
        parts = [num_part("volume", "體積", r"54\sqrt{2}")]
        solution = "AB 與 HG 是正立方體中等距的相對邊，距離為 6，是面對角線。邊長為 3√2，體積為 54√2。"
    elif key == "q9":
        parts = [vector_part("hole", "彈孔位置的坐標", (17, 0, 2))]
        solution = "光束從 (1,4,10) 朝向 (5,3,8)，方向為 (4,-1,-2)。參數 t=4 為正，交點 (17,0,2) 在射線上，且在平面 x+y+z=19 上。"
    elif key == "q10":
        parts = [num_part("a", "a", 4, expression="a"), num_part("b", "b", -3, expression="b")]
        solution = "L 在平面上，方向垂直於法向量；P 是 L 上離原點最近的點，OP 垂直於 L。得 a=4，b=-3。"
    elif key == "q11":
        parts = [plane_part("plane", "(1) 平面方程式", (1, 1, -1), 3), num_part("distance", "(2) 距離", r"\sqrt{3}")]
        solution = "(1) 平面包含 CD 且平行 AB，方程式為 x+y-z=3。(2) 歪斜線距離為 √3。"
    elif key == "q12":
        parts = [num_part("a", "a", -11, expression="a"), num_part("b", "b", 2, expression="b")]
        solution = "直線落在平面上，直線上的點滿足平面，方向垂直於法向量，得 a=-11，b=2。"
    elif key == "q13":
        parts = [
            plane_part("plane", "(1) 圓所在的平面方程式", (1, -1, 2), 5),
            num_part("radius", "(2) 半徑", r"\sqrt{2}"),
        ]
        solution = "(1) 葉片與轉軸垂直，圓所在平面的法向量是轉軸方向 (1,-1,2)，平面通過 P(1,2,3)，方程式為 x-y+2z=5。(2) 圓心是 P 在轉軸上的投影 (0,1,3)，半徑為 √2。"
    elif key == "q14":
        parts = [
            vector_part("q", "(1) Q 的坐標", (7, 8, 9)),
            num_part("parallel_distance", "(2) 兩平行直線 AB 與 PQ 的距離", 6),
            num_part("skew_distance", "(3) 兩歪斜直線 A'B 與 PQ 的距離", 6),
        ]
        solution = "(1) BQ 垂直於 AB 與 A'B，Q=(7,8,9)。(2) AB 與 PQ 平行，距離為 6。(3) A'B 與 PQ 歪斜，距離為 6。"
    else:
        raise ValueError(f"unknown source {key}")
    return text, parts, solution
def direction_pool(seed, key):
    return pick(seed, key, [
        (1, 2, -2), (2, -1, 3), (1, 3, 2), (-2, 1, 2), (3, -2, 1), (1, -1, 4),
        (2, 2, -1), (1, 0, 2), (0, 2, -1),
    ])


def base_pool(seed, key):
    return pick(seed, key + "base", [
        (1, -2, 3), (2, 1, -1), (-1, 3, 2), (0, -1, 4), (3, 2, 1), (-2, 0, 1), (1, 4, -3),
    ])


def variant_shift(base, direction, amount):
    return add(base, scale(amount, direction))


def _variant(key, seed):
    k = shift_case(seed, key)
    a = base_pool(seed, key)
    v = direction_pool(seed, key)
    if key == "ex1":
        p = add(a, scale(2, v))
        q = add(a, (1, 0, 1) if not parallel((1, 0, 1), v) else (0, 1, 0))
        if on_line(q, a, v):
            q = add(q, (0, 0, 1))
        text = (f"設直線L通過點 {tex_point(a, 'A')} 且方向向量為 {tex_vec(v, 'v')}。\n"
                "(1)求直線L的參數式。\n"
                f"(2)分別判斷 {tex_point(p, 'P')}, {tex_point(q, 'Q')} 兩點是否在直線L上。")
        parts = [parametric_part("parametric", "(1) 參數式", a, v),
                 membership_part("p", "(2) P 是否在直線 L 上", on_line(p, a, v)),
                 membership_part("q", "(2) Q 是否在直線 L 上", on_line(q, a, v))]
        solution = f"(1) 參數式通過 {point(a)}，方向為 {point(v)}。(2) P 在直線上；Q 不在直線上。"
    elif key == "pr1":
        # Choose point with x coordinate 0 on the line when direction x is nonzero.
        if v[0] == 0:
            v = (1, v[1], v[2])
        target_t = Fraction(-a[0], v[0])
        b = add(a, scale(target_t, v))
        text = (f"設直線L通過點 {tex_point(a, 'A')} 且方向向量為 {tex_vec(v, 'v')}。\n"
                "(1)求L的參數式。\n"
                r"(2)已知點 \(B\left ( { 0,\ h,\ k } \right )\) 在直線L上，求 h, k 的值。")
        parts = [parametric_part("parametric", "(1) 參數式", a, v),
                 num_part("h", "(2) h", b[1], expression="h"), num_part("k", "(2) k", b[2], expression="k")]
        solution = f"參數式通過 {point(a)}，方向 {point(v)}。令 x=0，得 h={frac(b[1])}，k={frac(b[2])}。"
    elif key == "ex2":
        b = add(a, scale(k if k else 2, v))
        text = f"已知空間中兩點 {tex_point(a, 'A')} 與 {tex_point(b, 'B')}，求直線AB的參數式。"
        parts = [parametric_part("parametric", "參數式", a, sub(b, a))]
        solution = f"AB={point(sub(b, a))} 是方向向量，直線通過 {point(a)}。"
    elif key == "pr2":
        bdir = sub(add(a, scale(2, v)), a)
        # displayed x coefficient is 2 * scale
        factor = Fraction(2, bdir[0]) if bdir[0] else None
        if factor is None:
            v = (1, v[1], v[2])
            bdir = v
            factor = Fraction(2)
        shown = scale(factor, bdir)
        b = add(a, bdir)
        text = (f"已知空間中通過兩點 {tex_point(a, 'A')} 與 {tex_point(b, 'B')} 的直線之參數式為\n"
                + r"\(\left \{ \begin{array}{l} x=" + frac(a[0]) + r"+2t \\ y=" + frac(a[1]) + r"+bt \\ z=z_{ 0 } +ct \end{array} \right.\)"
                + "，t為實數，\n求 b, c, z₀ 的值。")
        parts = [num_part("b", "b", shown[1], expression="b"), num_part("c", "c", shown[2], expression="c"),
                 num_part("z0", "z₀", a[2], expression="z_0")]
        solution = f"方向向量按 x 係數為 2 調整，b={frac(shown[1])}，c={frac(shown[2])}，z₀={frac(a[2])}。"
    elif key == "ex3":
        b = add(a, v)
        if 0 in v:
            v = tuple(1 if item == 0 else item for item in v)
            b = add(a, v)
        text = f"已知空間中兩點 {tex_point(a, 'A')} 與 {tex_point(b, 'B')}，求直線AB的比例式。"
        parts = [proportional_part("proportional", "比例式", a, v)]
        solution = f"方向向量為 {point(v)}，直線通過 {point(a)}，比例式為 {proportional_answer(a, v)}。"
    elif key == "pr3":
        if 0 in v or v[2] == 0:
            v = (v[0] or 1, v[1] or 2, v[2] or 2)
        b = add(a, v)
        factor = Fraction(2, v[2])
        shown = scale(factor, v)
        text = (f"已知通過 {tex_point(a, 'A')} 與 {tex_point(b, 'B')} 兩點的直線之比例式為\n"
                + r"\(\frac { x-x_{ 0 } } { a }=\frac { y-y_{ 0 } } { b }=\frac { z" + ("-" if b[2] > 0 else "+") + frac(abs(b[2])) + r" } { 2 }\)，"
                + "\n求 a, b, x₀, y₀ 的值。")
        parts = [num_part("a", "a", shown[0], expression="a"), num_part("b", "b", shown[1], expression="b"),
                 num_part("x0", "x₀", b[0], expression="x_0"), num_part("y0", "y₀", b[1], expression="y_0")]
        solution = f"z 的分母為 2，對應方向倍數，a={frac(shown[0])}，b={frac(shown[1])}。以 B 為基點，x₀={frac(b[0])}，y₀={frac(b[1])}。"
    elif key == "pr4":
        text = f"已知直線L的比例式為 {proportional_tex(a, v)}，求L的參數式。"
        parts = [parametric_part("parametric", "參數式", a, v)]
        solution = f"比例式給出點 {point(a)} 與方向 {point(v)}，可寫成參數式。"
    elif key in {"ex4", "pr5"}:
        if v[2] == 0:
            v = (v[0], v[1], 1)
        n1 = pick(seed, key + "n1", [(3, 2, 1), (1, 3, 1), (2, -1, 3), (1, 2, -1)])
        n2 = cross(v, n1)
        if parallel(n1, n2) or n2 == (0, 0, 0):
            n1 = (1, 0, 0) if not parallel(v, (1, 0, 0)) else (0, 1, 0)
            n2 = cross(v, n1)
        # Ensure n1 and n2 are perpendicular to v.
        n1 = cross(v, n2)
        planes = [(*n1, dot(n1, a)), (*n2, dot(n2, a))]
        at_zero = variant_shift(a, v, Fraction(-a[2], v[2]))
        text = (f"已知兩平面 {plane_tex(n1, dot(n1, a), 'E_{ 1 }')} 與 {plane_tex(n2, dot(n2, a), 'E_{ 2 }')} 交於直線L。\n")
        if key == "ex4":
            text += "(1)求直線L的兩面式。\n(2)求直線L的參數式。"
            parts = [two_plane_part("two_planes", "(1) 兩面式", planes),
                     parametric_part("parametric", "(2) 參數式", at_zero, v)]
            solution = f"(1) 兩面式為 {two_plane_answer(planes)}。(2) 參數式可寫成 {parametric_answer(at_zero, v)}。"
        else:
            unit = scale(Fraction(1, v[2]), v)
            text += ("(1)求直線L的兩面式。\n"
                     r"(2)已知直線L的參數式為 \(\left \{ \begin{array}{l} x=x_{ 0 } +at \\ y=y_{ 0 } +bt \\ z=t \end{array} \right.\)，求 a, b, x₀, y₀ 的值。")
            parts = [two_plane_part("two_planes", "(1) 兩面式", planes),
                     num_part("a", "(2) a", unit[0], expression="a"), num_part("b", "(2) b", unit[1], expression="b"),
                     num_part("x0", "(2) x₀", at_zero[0], expression="x_0"),
                     num_part("y0", "(2) y₀", at_zero[1], expression="y_0")]
            solution = f"(1) 兩面式為 {two_plane_answer(planes)}。(2) a={frac(unit[0])}，b={frac(unit[1])}，x₀={frac(at_zero[0])}，y₀={frac(at_zero[1])}。"
    elif key == "ex5":
        n_cross = pick(seed, key + "plane", [(1, 1, 1), (2, 1, -1), (1, -2, 1)])
        if dot(n_cross, v) == 0 or parallel(n_cross, v):
            axis = (0, 1, 0) if parallel(v, (1, 0, 0)) else (1, 0, 0)
            n_cross = add(v, cross(v, axis))
        n_parallel = cross(v, n_cross)
        if n_parallel == (0, 0, 0):
            n_parallel = cross(v, (1, 0, 0) if v[0] == 0 else (0, 1, 0))
        c1 = dot(n_cross, a) + 3
        c2 = dot(n_parallel, a)
        c3 = c2 + 2
        text = (f"判斷直線 {proportional_tex(a, v)} 分別與下列各平面的相交情形。\n"
                f"(1){plane_tex(n_cross, c1, 'E_{ 1 }')}。\n"
                f"(2){plane_tex(n_parallel, c2, 'E_{ 2 }')}。\n"
                f"(3){plane_tex(n_parallel, c3, 'E_{ 3 }')}。")
        relations = [line_plane_relation(a, v, n, c) for n, c in ((n_cross, c1), (n_parallel, c2), (n_parallel, c3))]
        parts = [class_part("first", "(1) L 與 E₁", relations[0], "line_plane"),
                 class_part("second", "(2) L 與 E₂", relations[1], "line_plane"),
                 class_part("third", "(3) L 與 E₃", relations[2], "line_plane")]
        solution = f"(1) {relations[0]}。(2) {relations[1]}。(3) {relations[2]}。"
    elif key == "pr6":
        normal = pick(seed, key + "plane", [(1, 2, -1), (2, 1, 1), (1, -1, 2)])
        if dot(normal, v) == 0:
            normal = v
        intersection = add(a, scale(1, v))
        constant = dot(normal, intersection)
        text = f"求直線 {proportional_tex(a, v)} 與平面 {plane_tex(normal, constant, 'E')} 的交點坐標。"
        found, _ = intersect_line_plane(a, v, normal, constant)
        parts = [vector_part("intersection", "交點坐標", found)]
        solution = f"把直線的參數式代入平面，交點為 {point(found)}。"
    elif key in {"ex6", "pr7"}:
        normal = pick(seed, key + "normal", [(1, 2, 3), (2, -1, 2), (1, 1, -2), (3, 0, 4)])
        foot, t = projection_on_plane(a, normal, dot(normal, a) + norm2(normal))
        constant = dot(normal, a) + norm2(normal)
        if key == "ex6":
            text = f"已知點 {tex_point(a, 'A')} 為平面 {plane_tex(normal, constant, 'E')} 外一點，求A點在平面E上的投影點坐標。"
            parts = [vector_part("projection", "投影點坐標", foot)]
            solution = f"沿法向量從 A 作垂線，與平面交於投影點 {point(foot)}。"
        else:
            mirror = add(a, scale(2 * t, normal))
            text = f"已知點 {tex_point(a, 'A')} 為平面 {plane_tex(normal, constant, 'E')} 外一點，求A點對於平面E的對稱點坐標。"
            parts = [vector_part("reflection", "對稱點坐標", mirror)]
            solution = f"投影點是 A 與對稱點的中點，對稱點為 {point(mirror)}。"
    elif key == "ex7":
        offset = cross(v, (1, 0, 0) if not parallel(v, (1, 0, 0)) else (0, 1, 0))
        p1 = add(a, offset)
        d1 = scale(2, v)
        p2 = add(a, scale(1, v))
        d2 = scale(-1, v)
        text = (f"給定三直線\n{proportional_tex(a, v)}, {proportional_tex(p1, d1, 'L_{ 1 }')}, {proportional_tex(p2, d2, 'L_{ 2 }')}。\n"
                "(1)判斷L與 L₁ 的相交情形。 (2)判斷L與 L₂ 的相交情形。")
        r1, r2 = line_line_relation(a, v, p1, d1), line_line_relation(a, v, p2, d2)
        parts = [class_part("first", "(1) L 與 L₁", r1, "line_line"), class_part("second", "(2) L 與 L₂", r2, "line_line")]
        solution = f"(1) {r1}。(2) {r2}。"
    elif key in {"pr8", "q4"}:
        # Both variants explicitly display a three-denominator symmetric form.
        # Also the known direction and known base coordinate must identify the scale and the base point.
        if not all(v):
            v = tuple(value or 1 for value in v)
        factor = -2
        shown = scale(factor, v)
        if key == "pr8":
            # L2 point has x = a.x - v.x
            p2 = sub(a, v)
            text = (f"已知直線 {proportional_tex(a, v, 'L_{ 1 }')} 與 "
                    + r"\(L_{ 2 } \,\ :\ \,\frac { x" + ("+" if p2[0] < 0 else "-") + frac(abs(p2[0])) + r" } { a }=\frac { y-y_{ 0 } } { b }=\frac { z-z_{ 0 } } { " + frac(shown[2]) + r" }\) 重合，"
                    + "\n求 a, b, y₀, z₀ 的值。")
            if shown[2] == 0:
                raise ValueError("zero displayed denominator")
            parts = [num_part("a", "a", shown[0], expression="a"), num_part("b", "b", shown[1], expression="b"),
                     num_part("y0", "y₀", p2[1], expression="y_0"), num_part("z0", "z₀", p2[2], expression="z_0")]
            solution = f"重合直線的方向成 {factor} 倍，a={frac(shown[0])}，b={frac(shown[1])}；y₀={frac(p2[1])}，z₀={frac(p2[2])}。"
        else:
            p2 = (a[0], a[1], a[2])
            text = (f"已知直線 {proportional_tex(a, v, 'L_{ 1 }')} 與 "
                    + r"\(L_{ 2 } \,\ :\ \,\frac { x-x_{ 0 } } { " + frac(shown[0]) + r" }=\frac { y-y_{ 0 } } { b }=\frac { z" + ("+" if a[2] < 0 else "-") + frac(abs(a[2])) + r" } { c }\) 重合，"
                    + "\n求 b, c, x₀, y₀ 的值。")
            parts = [num_part("b", "b", shown[1], expression="b"), num_part("c", "c", shown[2], expression="c"),
                     num_part("x0", "x₀", p2[0], expression="x_0"), num_part("y0", "y₀", p2[1], expression="y_0")]
            solution = f"b={frac(shown[1])}，c={frac(shown[2])}，x₀={frac(p2[0])}，y₀={frac(p2[1])}。"
    elif key == "ex8":
        d1 = pick(seed, key + "d", [(4, -1, 2), (1, 3, -1), (2, 1, 4)])
        if parallel(d1, v):
            d1 = (1, 0, 1)
        meeting = add(a, scale(1, v))
        p1 = sub(meeting, d1)
        # skew line: same direction as d1, shifted off the plane
        normal = cross(v, d1)
        p2 = add(p1, normal)
        text = (f"給定三直線\n{proportional_tex(a, v)}, {proportional_tex(p1, d1, 'L_{ 1 }')}, {proportional_tex(p2, d1, 'L_{ 2 }')}。\n"
                "(1)判斷L與 L₁ 的相交情形。\n(2)判斷L與 L₂ 的相交情形。")
        r1, r2 = line_line_relation(a, v, p1, d1), line_line_relation(a, v, p2, d1)
        parts = [class_part("first", "(1) L 與 L₁", r1, "line_line"), class_part("second", "(2) L 與 L₂", r2, "line_line")]
        solution = f"(1) {r1}。(2) {r2}。"
    elif key == "pr9":
        d2 = pick(seed, key + "d", [(1, 2, 1), (2, -1, 1), (1, 1, -2)])
        if parallel(d2, v):
            d2 = add(d2, (1, 0, 0))
        meeting = add(a, scale(2, v))
        p2 = sub(meeting, scale(1, d2))
        text = f"求兩直線 {proportional_tex(a, v, 'L_{ 1 }')} 與 {proportional_tex(p2, d2, 'L_{ 2 }')} 的交點坐標。"
        found = intersect_lines(a, v, p2, d2)
        parts = [vector_part("intersection", "交點坐標", found)]
        solution = f"兩直線的交點為 {point(found)}。"
    elif key in {"ex9", "pr10", "q6"}:
        if key == "ex9":
            offset = cross(v, (1, 0, 0) if not parallel(v, (1, 0, 0)) else (0, 1, 0))
            p2 = add(a, offset)
            normal = cross(v, offset)
            text = f"已知直線 {proportional_tex(a, v, 'L_{ 1 }')} 與 {proportional_tex(p2, v, 'L_{ 2 }')} 平行，求 L₁ 與 L₂ 所決定的平面E之方程式。"
            solution_kind = "兩平行線"
        elif key == "pr10":
            d2 = pick(seed, key + "d", [(1, 3, 1), (2, 1, -1), (1, -1, 3)])
            if parallel(d2, v):
                d2 = add(d2, (0, 1, 0))
            normal = cross(v, d2)
            text = f"已知直線 {proportional_tex(a, v, 'L_{ 1 }')} 與 {proportional_tex(a, d2, 'L_{ 2 }')} 交於一點，求 L₁ 與 L₂ 所決定的平面E之方程式。"
            solution_kind = "兩相交直線"
        else:
            outside = add(a, cross(v, (1, 0, 0) if not parallel(v, (1, 0, 0)) else (0, 1, 0)))
            normal = cross(v, sub(outside, a))
            text = f"已知點 {tex_point(outside, 'A')} 與直線 {proportional_tex(a, v)} 皆在平面E上，求平面E的方程式。"
            solution_kind = "點與直線"
        constant = dot(normal, a)
        parts = [plane_part("plane", "平面 E 的方程式", normal, constant)]
        solution = f"{solution_kind}決定平面，法向量為 {point(normal)}，方程式為 {linear_tex(normal, constant)}。"
    elif key in {"ex10", "pr11"}:
        p = add(a, cross(v, (1, 0, 0) if not parallel(v, (1, 0, 0)) else (0, 1, 0)))
        p = add(p, scale(Fraction(1, 2), v)) if key == "ex10" else p
        foot = projection_on_line(p, a, v)
        distance = radical(distance_point_line(p, a, v))
        if key == "ex10":
            text = (f"已知點 {tex_point(p, 'P')} 為直線 {proportional_tex(a, v)} 外一點。\n"
                    "(1)求P點在L上的投影點。\n(2)求P點到直線L的距離。")
            parts = [vector_part("projection", "(1) 投影點", foot), num_part("distance", "(2) 距離", distance)]
            solution = f"(1) 投影點為 {point(foot)}。(2) 點到直線的距離為 {distance}。"
        else:
            text = f"求點 {tex_point(p, 'P')} 到直線 {proportional_tex(a, v)} 的距離。"
            parts = [num_part("distance", "距離", distance)]
            solution = f"點到直線的距離為 {distance}。"
    elif key in {"ex11", "pr12"}:
        offset = cross(v, (1, 0, 0) if not parallel(v, (1, 0, 0)) else (0, 1, 0))
        p2 = add(a, offset)
        distance = radical(distance_point_line(p2, a, v))
        text = f"求兩平行線 {proportional_tex(a, v, 'L_{ 1 }')} 與 {proportional_tex(p2, scale(-1, v), 'L_{ 2 }')} 的距離。"
        parts = [num_part("distance", "距離", distance)]
        solution = f"兩平行線的距離為 {distance}。"
    elif key in {"ex12", "pr13", "q11"}:
        d2 = pick(seed, key + "d", [(1, -4, 1), (2, -1, -1), (1, 2, 3)])
        if parallel(d2, v):
            d2 = add(d2, (1, 1, 0))
        normal = cross(v, d2)
        p2 = add(a, normal)
        if key == "q11":
            # plane contains second line and parallel to first
            text = (f"已知 {tex_point(a, 'A')}, {tex_point(add(a, v), 'B')}, {tex_point(p2, 'C')}, {tex_point(add(p2, d2), 'D')} 為空間中的四個點，且直線AB與直線CD互為歪斜線。\n"
                    "(1)求包含直線CD且與直線AB平行的平面方程式。\n(2)求兩直線AB與CD的距離。")
            parts = [plane_part("plane", "(1) 平面方程式", normal, dot(normal, p2)),
                     num_part("distance", "(2) 距離", radical(skew_distance_square(a, v, p2, d2)))]
            solution = f"(1) 平面方程式為 {linear_tex(normal, dot(normal, p2))}。(2) 距離為 {radical(skew_distance_square(a, v, p2, d2))}。"
        else:
            distance = radical(skew_distance_square(a, v, p2, d2))
            if key == "ex12":
                first, second = common_perpendicular(a, v, p2, d2)
                text = (f"已知直線 {proportional_tex(a, v, 'L_{ 1 }')} 與 {proportional_tex(p2, d2, 'L_{ 2 }')} 互為歪斜線。\n"
                        "(1)求 L₁ 與 L₂ 的公垂線段之兩端點坐標。\n(2)求 L₁ 與 L₂ 的距離。")
                parts = [endpoint_part("endpoints", "(1) 公垂線段的兩端點", first, second),
                         num_part("distance", "(2) 距離", distance)]
                solution = f"(1) 兩端點為 {point(first)} 與 {point(second)}。(2) 距離為 {distance}。"
            else:
                text = f"求兩歪斜線 {proportional_tex(a, v, 'L_{ 1 }')} 與 {proportional_tex(p2, d2, 'L_{ 2 }')} 的距離。"
                parts = [num_part("distance", "距離", distance)]
                solution = f"兩歪斜線的距離為 {distance}。"
    elif key.startswith("tf"):
        text, parts, solution = _tf_variant(key, seed, a, v)
    elif key == "q1":
        b = add(a, v)
        if v[0] == 0:
            v = (1, v[1], v[2])
            b = add(a, v)
        t = Fraction(-a[0], v[0])
        c = add(a, scale(t, v))
        text = (f"設直線L通過 {tex_point(a, 'A')}, {tex_point(b, 'B')} 兩點。\n"
                "(1)求L的參數式。\n(2)求L的比例式。\n"
                f"(3)已知點 \\(C\\left ( {{ 0,\\ h,\\ k }} \\right )\\) 在L上，求 h, k 的值。")
        parts = [parametric_part("parametric", "(1) 參數式", a, v),
                 proportional_part("proportional", "(2) 比例式", a, v),
                 num_part("h", "(3) h", c[1], expression="h"), num_part("k", "(3) k", c[2], expression="k")]
        solution = f"(1) 參數式為 {parametric_answer(a, v)}。(2) 比例式為 {proportional_answer(a, v)}。(3) h={frac(c[1])}，k={frac(c[2])}。"
    elif key == "q2":
        if v[2] == 0:
            v = (v[0], v[1], 1)
        n2 = cross(v, (1, 2, 3))
        n1 = cross(v, n2)
        planes = [(*n1, dot(n1, a)), (*n2, dot(n2, a))]
        # parameter z = z_at + t, direction scaled so z coefficient is 1
        unit = scale(Fraction(1, v[2]), v)
        text = (f"已知直線 L: {two_plane_tex(planes)} 的參數式為 "
                + r"\(\left \{ \begin{array}{l} x=x_{ 0 } +at \\ y=y_{ 0 } +bt \\ z=" + frac(a[2]) + r"+t \end{array} \right.\)，t為實數，"
                + "\n求 a, b, x₀, y₀ 的值。")
        parts = [num_part("a", "a", unit[0], expression="a"), num_part("b", "b", unit[1], expression="b"),
                 num_part("x0", "x₀", a[0], expression="x_0"), num_part("y0", "y₀", a[1], expression="y_0")]
        solution = f"a={frac(unit[0])}，b={frac(unit[1])}，x₀={frac(a[0])}，y₀={frac(a[1])}。"
    elif key == "q3":
        normal = pick(seed, key + "n", [(2, -1, -3), (1, 2, 1), (3, 1, -2)])
        constant = dot(normal, a)
        inside_direction = cross(normal, (1, 0, 0) if not parallel(normal, (1, 0, 0)) else (0, 1, 0))
        parallel_point = add(a, normal)
        # The question asks for the intersection relation, whose original answer is
        # 交於一點. Keep the third line oblique so that answer stays distinct from 垂直.
        crossing_direction = add(normal, inside_direction)
        crossing = add(a, inside_direction)
        text = (f"判斷平面 {plane_tex(normal, constant, 'E')} 分別與下列各直線的相交情形。\n"
                f"(1) L₁: {parametric_tex(a, inside_direction)}，t為實數。\n"
                f"(2) {proportional_tex(parallel_point, inside_direction, 'L_{ 2 }')}。\n"
                f"(3) L₃: {parametric_tex(crossing, crossing_direction)}，t為實數。")
        hit, _ = intersect_line_plane(crossing, crossing_direction, normal, constant)
        relations = [
            line_plane_relation(a, inside_direction, normal, constant),
            line_plane_relation(parallel_point, inside_direction, normal, constant),
            line_plane_relation(crossing, crossing_direction, normal, constant),
        ]
        parts = [class_part("first", "(1) E 與 L₁", relations[0], "line_plane"),
                 class_part("second", "(2) E 與 L₂", relations[1], "line_plane"),
                 class_part("third", "(3) E 與 L₃ 的相交情形", relations[2], "line_plane"),
                 vector_part("intersection", "(3) 交點坐標", hit)]
        solution = f"(1) {relations[0]}。(2) {relations[1]}。(3) {relations[2]}，交點為 {point(hit)}。"
    elif key == "q5":
        d2 = pick(seed, key + "d", [(1, 1, -2), (1, -2, 1), (2, 1, 1)])
        if parallel(v, d2):
            d2 = add(d2, (1, 0, 0))
        meeting = add(a, scale(1, v))
        # second line passes through (1, 2, z0) in original; use a point on it with known x,y
        p2 = sub(meeting, scale(1, d2))
        if d2[2] == 0:
            d2 = (d2[0], d2[1], 1)
            p2 = sub(meeting, scale(1, d2))
        second = proportional_tex((p2[0], p2[1], 0), d2, "L_{ 2 }").replace(r"\frac { z }", r"\frac { z-z_{ 0 } }")
        text = f"已知直線 {proportional_tex(a, v, 'L_{ 1 }')} 與 {second} 交於一點，求 z₀ 的值與交點的坐標。"
        parts = [num_part("z0", "z₀", p2[2], expression="z_0"), vector_part("intersection", "交點坐標", meeting)]
        solution = f"z₀={frac(p2[2])}，交點為 {point(meeting)}。"
    elif key == "q7":
        c = 2 + abs(k)
        zc = 1 + (k % 3)
        distance = radical(Fraction(c * c, 2) + zc * zc)
        text = (f"求原點 {tex_point((0, 0, 0), 'O')} 到直線 "
                + r"\(L\,\ :\ \,\left \{ \begin{array}{l} x+y=" + str(c) + r" \\ z=" + str(zc) + r" \end{array} \right.\) 的距離。")
        parts = [num_part("distance", "距離", distance)]
        solution = f"原點到直線的距離為 {distance}。"
    elif key == "q9":
        start = (1, 4, 10)
        direction = pick(seed, key, [(4, -1, -2), (2, -1, 1), (3, 1, -2), (1, 2, -1)])
        target_t = pick(seed, key + "t", [2, 3, 4, 5])
        through = add(start, direction)
        hole = add(start, scale(target_t, direction))
        normal = (1, 1, 1)
        if dot(normal, direction) == 0:
            normal = (1, 1, 0) if dot((1, 1, 0), direction) else (1, 0, 1)
        constant = dot(normal, hole)
        if target_t < 0:
            raise ValueError("ray parameter must be nonnegative")
        text = (f"為了找尋槍手的射擊位置，鑑識人員設定一空間坐標，並從點 {tex_point(start)} 朝向點 {tex_point(through)} 發射一雷射光束，使得光束恰好射在牆壁的彈孔上。"
                f"已知牆壁所在的平面方程式為 {plane_tex(normal, constant)}，求彈孔位置的坐標。")
        found, parameter = intersect_line_plane(start, direction, normal, constant)
        if parameter < 0 or found != tuple(Fraction(x) for x in hole):
            raise ValueError("ray intersection changed")
        parts = [vector_part("hole", "彈孔位置的坐標", found)]
        solution = f"射線參數 t={frac(parameter)} 不為負，彈孔為 {point(found)}。"
    elif key == "q10":
        # line in plane through closest point p; direction perpendicular to p and plane normal
        p = pick(seed, key, [(1, 2, 2), (2, 1, 1), (1, -1, 3), (2, 2, -1)])
        normal = pick(seed, key + "n", [(1, 1, -1), (1, -1, 1), (2, 1, 1), (1, 2, -1)])
        direction = cross(p, normal)
        if direction[2] == 0 or direction == (0, 0, 0):
            p = (1, 2, 2)
            normal = (1, 1, -1)
            direction = cross(p, normal)
        unit = scale(Fraction(1, direction[2]), direction)
        constant = dot(normal, p)
        text = (f"已知直線L為平面 {plane_tex(normal, constant, 'E')} 上的一直線，點 {tex_point(p, 'P')} 為L上距離原點最近的點，"
                "且 \\(\\left ( { a,\\ b,\\ 1 } \\right )\\) 為L的一個方向向量，求 a, b 的值。")
        parts = [num_part("a", "a", unit[0], expression="a"), num_part("b", "b", unit[1], expression="b")]
        solution = f"a={frac(unit[0])}，b={frac(unit[1])}。"
    elif key == "q12":
        direction = v
        if parallel(direction, (0, 1, 0)):
            direction = (1, -3, 4)
        # plane ax - y + b z = c contains line
        # a*dx - dy + b*dz = 0 and a*x0 - y0 + b*z0 = constant.
        # Choose b and a satisfying direction condition; choose constant from point.
        bcoef = Fraction(pick(seed, key + "b", [2, 1, -1, 3]))
        direction = tuple(Fraction(item) for item in direction)
        if direction[0] == 0:
            direction = (Fraction(1), direction[1], direction[2])
        # The two public equations for a,b must be linearly independent.
        if direction[0] * a[2] == direction[2] * a[0]:
            a = (a[0], a[1], a[2] + 1)
        acoef = (direction[1] - bcoef * direction[2]) / direction[0]
        constant = acoef * a[0] - a[1] + bcoef * a[2]
        text = (f"已知直線 {proportional_tex(a, direction)} 落在平面 "
                + r"\(E\,\ :\ \,ax-y+" + ("bz" if bcoef == 1 else "") + ("" if bcoef == 1 else f"{frac(bcoef)}z".replace(frac(bcoef), "bz") if False else "bz")
                + "=" + frac(constant) + r"\)".replace("ax-y+bz", "ax-y+bz")
                + " 上，求 a, b 的值。")
        text = (f"已知直線 {proportional_tex(a, direction)} 落在平面 "
                rf"\(E\,\ :\ \,ax-y+bz={frac(constant)}\) 上，求 a, b 的值。")
        parts = [num_part("a", "a", acoef, expression="a"), num_part("b", "b", bcoef, expression="b")]
        solution = f"a={frac(acoef)}，b={frac(bcoef)}。"
    else:
        raise ValueError(f"no variant for {key}")
    return text, parts, solution


def _tf_variant(key, seed, a, v):
    truth = pick(seed, key + "truth", [True, False])
    if key == "tf1":
        if truth:
            statement = "在空間中，方程式組 x+y=2，z=1 的圖形為一直線。"
            solution = "兩個不平行平面的交集是直線，敘述正確。"
        else:
            statement = f"在空間中，方程式 {linear_tex((1, 1, 0), 2 + k_abs(seed))} 的圖形為一直線。"
            solution = "在空間中，一個一次方程式的圖形是平面，敘述錯誤。"
    elif key == "tf2":
        shown = v if truth else add(v, (1, 0, 0))
        if not truth and parallel(shown, v):
            shown = add(v, (0, 1, 0))
        statement = (f"若直線 L: {parametric_tex(a, v)}，t為實數，則L的一個方向向量為 {tex_vec(shown)}。")
        solution = "參數式中參數的係數組成方向向量。" + ("敘述正確。" if truth else "所列向量不與方向向量平行，敘述錯誤。")
    elif key == "tf3":
        tested = add(a, scale(2, v)) if truth else add(a, (1, 0, 0) if not parallel((1, 0, 0), v) else (0, 1, 1))
        if not truth and on_line(tested, a, v):
            tested = add(tested, (0, 0, 1))
        statement = f"點 {tex_point(tested)} 在直線 {proportional_tex(a, v)} 上。"
        solution = "把點代入比例式判斷。" + ("敘述正確。" if on_line(tested, a, v) else "敘述錯誤。")
    elif key == "tf4":
        normal = v if truth else cross(v, (1, 0, 0) if not parallel(v, (1, 0, 0)) else (0, 1, 0))
        statement = f"直線 {proportional_tex(a, v)} 與平面 {plane_tex(normal, 0)} 垂直。"
        solution = "直線方向與平面法向量平行時，直線與平面垂直。" + ("敘述正確。" if parallel(normal, v) else "敘述錯誤。")
    else:
        d2 = scale(2, v) if truth else add(scale(2, v), (1, 0, 0))
        if not truth and parallel(d2, v):
            d2 = add(d2, (0, 1, 0))
        statement = f"若直線 L₁: {parametric_tex(a, v)}，t為實數，則 L₁ 與直線 {proportional_tex(a, d2, 'L_{ 2 }')} 重合。"
        solution = "方向平行且有共同點時兩直線重合。" + ("敘述正確。" if parallel(d2, v) else "方向不平行，敘述錯誤。")
    text = "下列敘述對的打「○」，錯的打「×」。\n" + statement
    return text, [tf_part("○" if truth else "×")], solution


def k_abs(seed):
    return abs(int(seed)) % 4


HINTS = {key: [
    "先讀出題目給的點、方向向量、直線或平面方程式，確認要求的是哪一種形式或關係。",
    "依題目的條件列出參數、比例、交點或距離的關係式。",
    "整理結果，並核對所求的每一個小題；等價的直線或平面表示法表示同一個對象。",
] for key in ORDER}
HINTS["ex6"] = ["由已知點沿平面的法向量作直線。", "求這條直線與平面的交點。", "交點就是投影點，坐標依 x、y、z 排列。"]
HINTS["pr7"] = ["由已知點沿平面的法向量作直線，先找投影點。", "投影點是已知點與對稱點的中點。", "把投影距離再延伸一次，得到對稱點。"]
HINTS["q9"] = ["由起點朝向第二個點寫出射線的參數式。", "代入牆壁的平面方程式求參數。", "確認參數不為負，再寫出交點坐標。"]
HINTS["ex10"] = ["把直線上的點用參數表示，連接已知點。", "投影時連線垂直於直線方向。", "投影點到已知點的距離就是點到直線的距離。"]
HINTS["ex11"] = ["確認兩直線的方向向量平行。", "取其中一直線上的一點。", "計算該點到另一直線的距離。"]
HINTS["pr12"] = HINTS["ex11"]
HINTS["ex12"] = ["公垂線段同時垂直於兩條歪斜線。", "用兩個垂直條件求兩端點。", "兩端點的距離就是歪斜線的距離。"]
HINTS["pr13"] = ["取同時垂直於兩條歪斜線的方向。", "把兩線上點的連線投影到這個方向。", "投影長度的絕對值是歪斜線距離。"]


def _plain_reference(text):
    text = str(text)
    text = re.sub(r"\\sqrt\{([^{}]+)\}", r"√\1", text)
    text = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"\1/\2", text)
    return text.replace(r"\(", "").replace(r"\)", "")


def _display(parts):
    values = []
    for part in parts:
        label = _plain_reference(part["label"])
        answer = _plain_reference(part["answer"])
        values.append(answer if label == "○ 或 ×" else f"{label}：{answer}")
    return "；".join(values)


def build(key, seed, *, reviewed_source, figure_loader):
    if key not in ORDER:
        raise ValueError("unknown Math4A unit 6 source")
    if reviewed_source.get("local_key", key) != key or reviewed_source.get("source_section") != "6.空間中的直線":
        raise ValueError("Math4A unit 6 source identity changed")
    seed = 0 if seed is None else int(seed)
    if seed < 0:
        raise ValueError("seed must be nonnegative")
    original = seed == 0 or key in FIXED_ORIGINAL
    if original:
        text, parts, solution = _original(key, reviewed_source)
    else:
        text, parts, solution = _variant(key, seed)

    media = []
    for index, image in enumerate(reviewed_source.get("images") or [], 1):
        raw = figure_loader(image["file"], image["sha256"])
        if sha256(raw).hexdigest() != image["sha256"]:
            raise ValueError("Math4A unit 6 figure hash changed")
        media.append({"url": _png_url(raw), "alt": f"教材原圖 {index}", "origin": "reviewed_source",
                      "sha256": image["sha256"]})
    if media and key not in FIGURE_ORIGINALS:
        raise ValueError("Math4A unit 6 figure attached to an unexpected source")
    if key in FIGURE_ORIGINALS and len(media) != 1:
        raise ValueError("Math4A unit 6 reviewed figure missing")
    answer = {part["key"]: part["answer"] for part in parts}
    contract = {
        "answer_type": "multi_part",
        "parts": parts,
        "checker": "math4a_u06_source_contract",
        "checker_key": "math4a_u06_source_contract",
        "submission": "per_question",
    }
    if len(parts) == 1 and parts[0]["checker"] == "true_false":
        contract["answer_type"] = "single_choice"
        contract["choices"] = parts[0]["choices"]
    assessment = key in WORKSHEET
    concept = CONCEPTS.get(key)
    if concept is None:
        concept = {
            "gh_LineEquations": "line_equation",
            "gh_RelationshipBetweenLinesAndPlanes": "line_plane_relation",
            "gh_RelationshipBetweenLines": "line_line_relation",
            "gh_DistancesRelatedToLines": "line_distance",
        }[reviewed_source["skill_id"]]
    question = {
        "candidate_source_key": key,
        "source_label": reviewed_source["source_label"],
        "skill_id": reviewed_source["skill_id"],
        "question_text": text,
        "answer": answer,
        "answer_contract": contract,
        "answer_type": contract["answer_type"],
        "presentation_mode": contract["answer_type"],
        "parameters": {"original": original, "seed": seed},
        "fixed_original": key in FIXED_ORIGINAL,
        "original_retention_reason": FIXED_ORIGINAL_REASON.get(key),
        "variation_available": key not in FIXED_ORIGINAL,
        "generator_mode": "original_fallback" if key in FIXED_ORIGINAL else "generated",
        "reference_solution": _plain_reference(solution),
        "reference_parts": [],
        "display_answer": _display(parts),
        "tutor_hints": list(HINTS[key]),
        "handwriting_hints": list(HINTS[key]),
        "part_hints": list(HINTS[key]),
        "handwriting_allowed": True,
        "graded": True,
        "auto_graded": True,
        "records_skill_mastery": not assessment,
        "assessment_total_score": False if assessment else None,
        "figure_media": media,
        "source_section": reviewed_source["source_section"],
        "boundary_notes": dict(BOUNDARY_NOTES),
        "concept": concept,
        "chapter_assessment": assessment,
    }
    for part in parts:
        part["display_label"] = _plain_reference(part["label"])
        part["label"] = part["display_label"]
    if contract.get("choices"):
        question["choices"] = contract["choices"]
    if media:
        question["image_base64"] = media[0]["url"]
        question["visual_spec"] = {
            "kind": "image",
            "usage": "practice_scratchpad_background",
            "placement": "stem_with_handwriting",
            "handwriting_allowed": True,
            "count": len(media),
            "option_figure": False,
        }
    else:
        question["visual_spec"] = {"kind": "handwriting", "handwriting_allowed": True, "placement": "handwriting"}
    return question
