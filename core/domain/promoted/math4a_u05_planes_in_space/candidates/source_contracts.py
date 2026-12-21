"""Reviewed Math4A unit 5 plane questions, variants, answers and tutor hints."""
from __future__ import annotations

from base64 import b64encode
from fractions import Fraction
from hashlib import sha256
from math import acos, degrees, isqrt, sqrt
import re

ORDER = [
    "ex1", "pr1", "ex2", "pr2", "ex3", "pr3", "ex4", "pr4", "pr5",
    "ex5", "pr6", "ex6", "pr7",
    "ex7", "pr8", "ex8", "pr9",
    "tf1", "tf2", "tf3", "tf4",
    "q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8", "q9", "q10",
]
WORKSHEET = ORDER[17:]

FIGURE_ORIGINALS = {"ex6", "q2", "q8", "q10"}
TABLE_ORIGINALS = {"pr5"}
FIXED_ORIGINAL = FIGURE_ORIGINALS | TABLE_ORIGINALS
FIGURE_REASON = (
    "題面原圖的標號與位置依圖判定。保留經核對的教材原題與原圖，可依審核答案評分，"
    "不把原圖套用到不同條件，也不把固定原題當成隨機變題。原圖放在可手寫的題幹層。"
)
TABLE_REASON = "隨堂練習5的原生表格是題目本體。保留表頭與已完成的 xy 欄，yz 與 xz 的四個空格供學生填寫。"
FIXED_ORIGINAL_REASON = {key: FIGURE_REASON for key in FIGURE_ORIGINALS}
FIXED_ORIGINAL_REASON.update({key: TABLE_REASON for key in TABLE_ORIGINALS})

OPERATIONS = {
    "ex1": "m4a_u05_plane_from_point_and_normal",
    "pr1": "m4a_u05_plane_from_perpendicular_foot",
    "ex2": "m4a_u05_parallel_plane_through_point",
    "pr2": "m4a_u05_parallel_plane_through_point_practice",
    "ex3": "m4a_u05_plane_through_three_points",
    "pr3": "m4a_u05_plane_through_three_points_practice",
    "ex4": "m4a_u05_plane_from_axis_intercepts",
    "pr4": "m4a_u05_point_on_intercept_plane_parameter",
    "pr5": "m4a_u05_coordinate_plane_table",
    "ex5": "m4a_u05_angle_between_two_planes",
    "pr6": "m4a_u05_angle_between_two_planes_practice",
    "ex6": "m4a_u05_figure_solar_panel_plane_and_angle",
    "pr7": "m4a_u05_solar_panel_sine_and_rounded_angles",
    "ex7": "m4a_u05_point_to_plane_distance",
    "pr8": "m4a_u05_point_to_plane_inverse_constant_two_solutions",
    "ex8": "m4a_u05_distance_between_parallel_planes",
    "pr9": "m4a_u05_parallel_planes_inverse_constant_two_solutions",
    "tf1": "m4a_u05_assessment_normal_vector_statement",
    "tf2": "m4a_u05_assessment_perpendicular_planes_statement",
    "tf3": "m4a_u05_assessment_point_to_plane_formula_statement",
    "tf4": "m4a_u05_assessment_parallel_planes_distance_statement",
    "q1": "m4a_u05_assessment_perpendicular_bisector_plane",
    "q2": "m4a_u05_assessment_figure_parallel_faces_parameters",
    "q3": "m4a_u05_assessment_plane_through_three_points",
    "q4": "m4a_u05_assessment_sine_of_angle_between_planes",
    "q5": "m4a_u05_assessment_intercept_plane_and_origin_distance",
    "q6": "m4a_u05_assessment_parallel_plane_distance_and_midplane",
    "q7": "m4a_u05_assessment_maximum_distance_from_circle",
    "q8": "m4a_u05_assessment_figure_laptop_plane_and_angle",
    "q9": "m4a_u05_assessment_plane_perpendicular_to_two_planes",
    "q10": "m4a_u05_assessment_figure_cuboid_distances",
}

CONCEPTS = {
    "ex7": "point_to_plane_distance",
    "pr8": "point_to_plane_distance",
    "tf3": "point_to_plane_distance",
    "q5": "point_to_plane_distance",
    "q7": "point_to_plane_distance",
    "q10": "point_to_plane_distance",
    "ex8": "distance_between_parallel_planes",
    "pr9": "distance_between_parallel_planes",
    "tf4": "distance_between_parallel_planes",
    "q6": "distance_between_parallel_planes",
}

BOUNDARY_NOTES = {
    "plane_equation": "平面方程式可乘上任一非零常數，各項順序可以改變，也可以寫成點法式或截距式。",
    "angles": (
        "教材所稱兩平面的夾角包含一對相補的角，兩個角不分順序。"
        "兩平面垂直時只寫單一的 90°。"
    ),
    "two_solutions": "反求平面常數時有兩個相異解，兩個解不分順序；只寫一個解或重複填寫同一個解都不完整。",
    "distance_concepts": (
        "點到平面的距離與兩平行平面的距離是不同的教材概念。"
        "兩者都留在既有的 gh_PointToPlaneDistance，並以 concept 區分。"
    ),
    "figures": FIGURE_REASON,
    "practice7": (
        "隨堂練習7重述地面是 xy 平面、太陽光與太陽能板垂直，以及 E 是板面。"
        "題目使用自己的點 C 與 D，不包含例題6的答案，可獨立作答。"
    ),
    "table": TABLE_REASON,
}

TF_CHOICES = [{"label": "○", "value": "○", "text": "○"}, {"label": "×", "value": "×", "text": "×"}]


def frac(value):
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    sign = "-" if value < 0 else ""
    return rf"{sign}\frac{{{abs(value.numerator)}}}{{{value.denominator}}}"


def _square_free(value):
    outside = 1
    inside = int(value)
    factor = 2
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


def radical_over(numerator, square):
    numerator = Fraction(numerator)
    square = int(square)
    outside, inside = _square_free(square)
    value = numerator / (outside * inside) if inside != 1 else numerator / outside
    if inside == 1:
        return frac(value)
    root = rf"\sqrt{{{inside}}}"
    coefficient = "" if abs(value.numerator) == 1 else str(abs(value.numerator))
    sign = "-" if value < 0 else ""
    if value.denominator == 1:
        return f"{sign}{coefficient}{root}"
    return rf"{sign}\frac{{{coefficient}{root}}}{{{value.denominator}}}"


def point(values):
    return "(" + ", ".join(frac(value) for value in values) + ")"


def tex_point(values, name):
    body = ",\\ ".join(frac(value) for value in values)
    return rf"\({name}\left ( {{ {body} }} \right )\)"


def tex_vec(values, name=None):
    body = ",\\ ".join(frac(value) for value in values)
    prefix = rf"\vec{{{name}}}=" if name else ""
    return rf"\({prefix}\left ( {{ {body} }} \right )\)"


def linear_tex(coefficients, constant=None):
    """Write a x + b y + c z, optionally followed by = constant."""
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


def plane_tex(coefficients, constant, name=None):
    prefix = rf"{name} \,\ :\ \," if name else ""
    return rf"\({prefix}{linear_tex(coefficients, constant)}\)"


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


def plane_constant(normal, through):
    return dot(normal, through)


def primitive(values):
    values = tuple(Fraction(value) for value in values)
    denominator = 1
    for value in values:
        denominator = denominator * value.denominator // _gcd(denominator, value.denominator)
    integers = [int(value * denominator) for value in values]
    divisor = 0
    for value in integers:
        divisor = _gcd(divisor, abs(value))
    if divisor:
        integers = [value // divisor for value in integers]
    first = next((value for value in integers[:3] if value), 0)
    if first < 0:
        integers = [-value for value in integers]
    return tuple(integers)


def _gcd(a, b):
    while b:
        a, b = b, a % b
    return abs(a)


def pick(seed, key, options):
    offset = sum(ord(char) for char in key)
    return options[(int(seed) - 1 + offset) % len(options)]


def _part(key, label, answer, checker, **extra):
    return {"key": key, "label": label, "answer": str(answer), "checker": checker, "scored": True, **extra}


def num_part(key, label, value, **extra):
    checker = "relation" if extra.get("expression") and not extra.get("unordered_group") and not extra.get("angle") else "number"
    return _part(key, label, value if isinstance(value, str) else frac(value), checker, **extra)


def plane_part(key, label, normal, constant, **extra):
    normal = tuple(Fraction(value) for value in normal)
    constant = Fraction(constant)
    coefficients = primitive((*normal, constant))
    answer = linear_tex(coefficients[:3], coefficients[3])
    return _part(
        key, label, answer, "plane_equation",
        plane=[str(value) for value in (*normal, constant)],
        **extra,
    )


def normal_part(key, label, normal):
    return _part(key, label, point(normal), "normal_vector", normal=[str(Fraction(value)) for value in normal])


def tf_part(answer):
    return _part("truth", "○ 或 ×", answer, "true_false", choices=TF_CHOICES)


def angle_parts(angle, label="夾角"):
    angle = Fraction(angle)
    if angle == 90:
        return [num_part("angle", f"{label}（度）", "90", expression="θ", angle=True)]
    supplement = 180 - angle
    values = sorted((angle, supplement))
    return [
        num_part(f"angle{index}", f"{label}（第{index}個，度）", frac(value),
                 expression="θ", unordered_group="angles", angle=True, dimension=1)
        for index, value in enumerate(values, 1)
    ]


def two_solutions(values, label, variable):
    values = tuple(Fraction(value) for value in values)
    if len(values) != 2 or len(set(values)) != 2:
        raise ValueError("expected two distinct solutions")
    return [
        num_part(f"solution{index}", f"{label}（第{index}個解）", frac(value),
                 expression=variable, unordered_group="solutions", dimension=1)
        for index, value in enumerate(sorted(values), 1)
    ]


def angle_from_normals(n1, n2):
    cosine = float(dot(n1, n2)) / sqrt(float(dot(n1, n1)) * float(dot(n2, n2)))
    cosine = max(-1.0, min(1.0, cosine))
    return degrees(acos(cosine))


def rounded_pair(n1, n2):
    angle = angle_from_normals(n1, n2)
    if abs(angle - 90) < 1e-9:
        return [90]
    nearest = int(angle + 0.5)
    if abs(angle - (int(angle) + 0.5)) < 1e-9:
        raise ValueError("rounding tie")
    return sorted((nearest, 180 - nearest))


def sine_of_angle(n1, n2):
    cosine_square = dot(n1, n2) ** 2 / (dot(n1, n1) * dot(n2, n2))
    return 1 - cosine_square


def sine_tex(n1, n2):
    value = sine_of_angle(n1, n2)
    return radical(value)


def _png_url(raw):
    return "data:image/png;base64," + b64encode(raw).decode("ascii")


S5_TABLE = (
    r"\(\begin{array}{|c|c|c|c|}\hline \text{平面} & \text{xy平面} & \text{yz平面} & \text{xz平面} \\ \hline "
    r"\text{法向量} & \left ( { 0,\ 0,\ 1 } \right ) & & \\ \hline "
    r"\text{平面方程式} & z=0 & & \\ \hline \end{array}\)"
)


def _original(key, source):
    text = source["problem_text"]
    if key == "ex1":
        parts = [plane_part("plane", "平面方程式", (3, -2, 1), 2)]
        solution = "利用點法式，3(x-1)-2(y-2)+(z-3)=0，整理得3x-2y+z=2。"
    elif key == "pr1":
        parts = [plane_part("plane", "平面方程式", (1, 3, 2), -3)]
        solution = "AB=(-1,-3,-2)垂直於平面，平面通過垂足B(1,0,-2)，方程式為x+3y+2z=-3。"
    elif key == "ex2":
        parts = [plane_part("plane", "平面方程式", (1, 2, -3), -7)]
        solution = "平行平面的法向量相同。代入點(2,-3,1)，得x+2y-3z=-7。"
    elif key == "pr2":
        parts = [plane_part("plane", "平面方程式", (3, 0, 1), 7)]
        solution = "平行平面可寫成3x+z=d。代入(2,1,1)，得3x+z=7。"
    elif key == "ex3":
        parts = [plane_part("plane", "平面方程式", (3, -1, -1), 2)]
        solution = "AB×AC=(3,-1,-1)。代入A(1,-1,2)，得3x-y-z=2。"
    elif key == "pr3":
        parts = [plane_part("plane", "平面方程式", (2, -1, 2), 0)]
        solution = "OA×OB=(2,-1,2)，平面通過原點，方程式為2x-y+2z=0。"
    elif key == "ex4":
        parts = [plane_part("plane", "平面方程式", (15, 10, 6), 30)]
        solution = "截距式為x/2+y/3+z/5=1，同乘30得15x+10y+6z=30。"
    elif key == "pr4":
        parts = [num_part("k", "k", 7, expression="k")]
        solution = "截距式為x/3-y/4+z/6=1。代入(1,2,k)，得k=7。"
    elif key == "pr5":
        text = "完成下表。\n" + S5_TABLE
        parts = [
            normal_part("yz_normal", "yz 平面的法向量", (1, 0, 0)),
            normal_part("xz_normal", "xz 平面的法向量", (0, 1, 0)),
            plane_part("yz_equation", "yz 平面的方程式", (1, 0, 0), 0),
            plane_part("xz_equation", "xz 平面的方程式", (0, 1, 0), 0),
        ]
        solution = "yz 平面垂直於 x 軸，法向量為(1,0,0)的任一非零倍，方程式為x=0。xz 平面垂直於 y 軸，法向量為(0,1,0)的任一非零倍，方程式為y=0。"
    elif key == "ex5":
        parts = angle_parts(60)
        solution = "兩法向量的內積除以長度乘積為-1/2，法向量夾角為120°。兩平面的夾角為120°與60°。"
    elif key == "pr6":
        parts = angle_parts(90)
        solution = "兩法向量(1,1,-2)與(1,3,2)的內積為0，兩平面垂直，夾角為90°。"
    elif key == "ex6":
        parts = [
            plane_part("plane", "(1) 平面E的方程式", (3, 4, 5), 17),
            *angle_parts(45, "(2) 夾角"),
        ]
        solution = "(1) BA=(3,4,5)是E的法向量，B(1,1,2)在E上，3x+4y+5z=17。(2) 與xy平面的法向量夾角餘弦為1/√2，夾角為45°與135°。"
    elif key == "pr7":
        parts = [
            num_part("sine", r"(1) \(\sin\theta\)", sine_tex((1, 1, 1), (0, 0, 1))),
            *angle_parts(55, r"(2) \(\theta\)"),
        ]
        solution = "DC=(1,1,1)是E的法向量。cosθ=1/√3，sinθ=√6/3。θ約為54.74°，四捨五入為55°，補角為125°。"
    elif key == "ex7":
        parts = [num_part("distance", "距離", 2)]
        solution = "距離為|2+6-18-4|/7=2。"
    elif key == "pr8":
        parts = two_solutions([-1, 11], "d", "d")
        solution = "|3-2+4-d|/3=2，所以|5-d|=6，d=-1或d=11。"
    elif key == "ex8":
        parts = [num_part("distance", "距離", Fraction(13, 6))]
        solution = "把E1改寫為4x-4y-2z=-2，距離為|-2-11|/6=13/6。"
    elif key == "pr9":
        parts = two_solutions([-9, 11], "d", "d")
        solution = "|1-d|/5=2，所以d=-9或d=11。"
    elif key == "tf1":
        parts = [tf_part("○")]
        solution = "x/1+y/2+z/3=1等價於6x+3y+2z=6，(6,3,2)是法向量，敘述正確。"
    elif key == "tf2":
        parts = [tf_part("○")]
        solution = "x=0與y=0的法向量(1,0,0)與(0,1,0)互相垂直，夾角為90°，敘述正確。"
    elif key == "tf3":
        parts = [tf_part("○")]
        solution = "所列式子就是點(1,2,3)到平面2x-y+3z=5的距離公式，敘述正確。"
    elif key == "tf4":
        parts = [tf_part("×")]
        solution = "兩平行平面的距離為|1-5|/√3=4/√3，不等於4，敘述錯誤。"
    elif key == "q1":
        parts = [plane_part("plane", "平面方程式", (1, 2, -2), 3)]
        solution = "AB的中點為(3,1,1)，AB=(2,4,-4)是法向量，方程式為x+2y-2z=3。"
    elif key == "q2":
        parts = [
            num_part("c", "(1) c", 1, expression="c"),
            num_part("d", "(2) d", -4, expression="d"),
        ]
        solution = "(1) 上下兩面平行，(2,-1,c)與(4,-2,2)平行，c=1。(2) 圖中A在E1上，2(-2)-1+1=-4，d=-4。"
    elif key == "q3":
        parts = [plane_part("plane", "平面方程式", (2, 1, 2), 7)]
        solution = "AB×AC=(2,1,2)，代入A(1,-1,3)，得2x+y+2z=7。"
    elif key == "q4":
        parts = [num_part("sine", r"\(\sin\theta\)", sine_tex((1, 4, -1), (1, 2, 0)))]
        solution = "cosθ=9/(√18·√5)=3/√10，所以sinθ=1/√10。"
    elif key == "q5":
        parts = [
            plane_part("plane", "(1) 平面ABC的方程式", (1, -2, 2), 2),
            num_part("distance", r"(2) \(\overline{OH}\)", Fraction(2, 3)),
        ]
        solution = "(1) 平面ABC為x/2-y+z=1，即x-2y+2z=2。(2) OH是O到此平面的距離，為2/3。"
    elif key == "q6":
        parts = [
            num_part("distance", "(1) 距離", Fraction(11, 6)),
            plane_part("plane", "(2) 平面E的方程式", (2, -3, 6), 3),
        ]
        solution = "(1) 第一個平面改寫為4x+2y+4z=-6，距離為|-6-5|/6=11/6。(2) 中間平面的常數為(-4+10)/2=3，方程式為2x-3y+6z=3。"
    elif key == "q7":
        parts = [num_part("maximum", "最大值", r"2\sqrt{2}")]
        solution = "在x²+y²=1上，3x-4y的最小值為-5，|3x-4y-15|最大為20，距離最大值為20/√50=2√2，在P=(-3/5,4/5,0)達到。"
    elif key == "q8":
        parts = [
            plane_part("plane", "(1) 平面E的方程式", (3, -4, -5), 2),
            *angle_parts(45, "(2) 夾角"),
        ]
        solution = "(1) AB×AP=(9,-12,-15)，平面通過A(2,1,0)，方程式為3x-4y-5z=2。(2) 與xy平面的夾角為45°與135°。"
    elif key == "q9":
        parts = [plane_part("plane", "平面方程式", (1, -1, 1), 0)]
        solution = "法向量平行於(2,1,-1)×(1,2,1)=(3,-3,3)，平面通過(2,1,-1)，方程式為x-y+z=0。"
    elif key == "q10":
        parts = [
            num_part("hd", r"(1) \(\overline{HD}\)", 6),
            num_part("ad", r"(2) \(\overline{AD}\)", r"3\sqrt{2}"),
        ]
        solution = "(1) HD是H到平面x-2y-2z=5的距離，為18/3=6。(2) AH=√54，△ADH在D為直角，AD=√(54-36)=3√2。"
    else:
        raise ValueError(f"unknown source {key}")
    return text, parts, solution


def _plane_from_points(a, b, c):
    normal = cross(sub(b, a), sub(c, a))
    if normal == (0, 0, 0):
        raise ValueError("collinear points")
    return normal, plane_constant(normal, a)


def _variant(key, seed):
    if key == "ex1":
        a, normal = pick(seed, key, [
            ((2, -1, 4), (1, 3, -2)), ((-1, 2, 0), (2, -1, 3)), ((3, 1, -2), (-1, 4, 2)),
            ((0, -3, 1), (4, 1, -1)), ((1, 1, 5), (2, 2, -3)), ((-2, 0, 3), (1, -5, 1)),
        ])
        text = f"求通過點 {tex_point(a, 'A')}，且以 {tex_vec(normal, 'n')} 為法向量的平面方程式。"
        constant = plane_constant(normal, a)
        parts = [plane_part("plane", "平面方程式", normal, constant)]
        solution = f"點法式以法向量{point(normal)}與點{point(a)}寫出，整理得{linear_tex(normal, constant)}。"
    elif key == "pr1":
        a, b = pick(seed, key, [
            ((3, 1, 2), (1, 2, -1)), ((0, 4, 1), (2, 1, 3)), ((-1, 2, 5), (1, -1, 2)),
            ((4, -2, 0), (1, 1, 3)), ((2, 3, -4), (-1, 0, 1)), ((5, 0, 2), (2, 2, -2)),
        ])
        normal = sub(b, a)
        constant = plane_constant(normal, b)
        text = (
            f"在空間中，自點 {tex_point(a, 'A')} 作平面E的垂線。已知垂足為點 {tex_point(b, 'B')}，求平面E的方程式。"
        )
        parts = [plane_part("plane", "平面方程式", normal, constant)]
        solution = f"AB={point(normal)}是平面的法向量，平面通過垂足B{point(b)}，方程式為{linear_tex(normal, constant)}。"
    elif key in {"ex2", "pr2"}:
        if key == "ex2":
            a, normal, given = pick(seed, key, [
                ((1, 2, -1), (2, -1, 3), 5), ((-2, 1, 3), (1, 4, -2), 1), ((3, 0, 2), (3, 1, 1), -4),
                ((0, -1, 4), (1, -3, 2), 6), ((2, 2, 1), (-2, 1, 4), 0), ((-1, -2, 1), (4, 2, -1), 3),
            ])
            text = (
                f"已知平面E通過點 {tex_point(a, 'A')}，且與平面 {plane_tex(normal, given, 'E_{ 1 }')} 平行，求E的方程式。"
            )
        else:
            a, normal, given = pick(seed, key, [
                ((1, -1, 2), (2, 0, -3), 4), ((3, 2, 0), (1, 1, 2), -1), ((-2, 1, 1), (0, 2, 5), 3),
                ((0, 3, -1), (4, -1, 0), 2), ((1, 4, 3), (2, -2, 1), 7), ((-3, 0, 2), (1, 3, -1), -5),
            ])
            text = f"求通過點 {tex_point(a, 'A')} 且與平面 {plane_tex(normal, given, 'E')} 平行的平面方程式。"
        constant = plane_constant(normal, a)
        parts = [plane_part("plane", "平面方程式", normal, constant)]
        solution = f"平行平面有相同的法向量{point(normal)}。代入點{point(a)}，方程式為{linear_tex(normal, constant)}。"
    elif key in {"ex3", "pr3", "q3"}:
        points = pick(seed, key, [
            ((1, 0, 1), (2, 2, 3), (0, 1, 4)),
            ((2, 1, 0), (0, 3, 1), (1, -1, 2)),
            ((0, 0, 2), (3, 0, 1), (1, 2, 0)),
            ((-1, 1, 2), (1, 2, 0), (2, 0, 3)),
            ((1, 1, 1), (4, 0, 2), (0, 3, 3)),
            ((2, -1, 1), (0, 1, 3), (3, 2, 2)),
        ])
        a, b, c = points
        normal, constant = _plane_from_points(a, b, c)
        names = ("O", "A", "B") if key == "pr3" and a == (0, 0, 0) else ("A", "B", "C")
        if key == "pr3":
            a = (0, 0, 0)
            normal, constant = _plane_from_points(a, b, c)
            names = ("O", "A", "B")
        listed = ",\\ ".join(tex_point(p, n) for p, n in zip((a, b, c), names))
        text = f"已知平面E通過 {listed} 三點，求E的方程式。"
        parts = [plane_part("plane", "平面方程式", normal, constant)]
        solution = f"兩個方向向量的外積為{point(normal)}，平面通過{point(a)}，方程式為{linear_tex(primitive((*normal, constant))[:3], primitive((*normal, constant))[3])}。"
    elif key == "ex4":
        intercepts = pick(seed, key, [(3, 2, 4), (-2, 5, 3), (4, -3, 6), (1, 2, -5), (6, 3, 2), (-4, -2, 3)])
        a, b, c = intercepts
        normal = (b * c, a * c, a * b)
        constant = a * b * c
        text = (
            f"已知平面E通過 {tex_point((a, 0, 0), 'A')}, {tex_point((0, b, 0), 'B')}, "
            f"{tex_point((0, 0, c), 'C')} 三點，求E的方程式。"
        )
        parts = [plane_part("plane", "平面方程式", normal, constant)]
        def intercept_term(variable, value):
            denominator = f"({value})" if value < 0 else str(value)
            return rf"\frac{{{variable}}}{{{denominator}}}"
        intercept = "+".join(intercept_term(variable, value) for variable, value in zip("xyz", intercepts)) + "=1"
        solution = f"截距式為{intercept}，整理得{linear_tex(primitive((*normal, constant))[:3], primitive((*normal, constant))[3])}。"
    elif key == "pr4":
        intercepts, xy = pick(seed, key, [
            ((2, 4, 3), (1, 1)), ((4, -2, 6), (2, 1)), ((3, 6, -3), (1, 2)),
            ((-3, 3, 6), (1, 1)), ((5, 2, 10), (1, 1)), ((2, -6, 4), (1, -3)),
        ])
        a, b, c = intercepts
        x0, y0 = xy
        k = Fraction(c) * (1 - Fraction(x0, a) - Fraction(y0, b))
        text = (
            f"已知平面E通過 {tex_point((a, 0, 0), 'A')}, {tex_point((0, b, 0), 'B')}, "
            f"{tex_point((0, 0, c), 'C')} 三點，而且 "
            + rf"\(D\left ( {{ {x0},\ {y0},\ k }} \right )\) 也是E上的一點，求k的值。"
        )
        parts = [num_part("k", "k", k, expression="k")]
        solution = f"截距式為x/{a}+y/{b}+z/{c}=1。代入({x0},{y0},k)，得k={frac(k)}。"
    elif key in {"ex5", "pr6"}:
        if key == "ex5":
            n1, n2, d1, d2 = pick(seed, key, [
                ((1, 0, 1), (1, 1, 0), 2, 1),
                ((1, 1, 0), (0, 1, 1), 3, -2),
                ((1, 2, 2), (2, -2, 1), 1, 4),
                ((2, 2, 1), (1, -2, 2), -1, 3),
                ((1, 0, 0), (1, 1, 0), 5, 2),
                ((0, 3, 4), (0, 4, -3), 1, 0),
            ])
        else:
            n1, n2, d1, d2 = pick(seed, key, [
                ((1, 2, 2), (2, 1, -2), 1, 3),
                ((1, -1, 0), (1, 1, 0), 4, 2),
                ((2, 0, 1), (1, 1, -2), 0, 5),
                ((1, 0, 0), (1, 0, 1), 2, -3),
                ((3, 4, 0), (4, -3, 0), 1, 1),
                ((1, 0, 1), (1, 1, 0), -2, 4),
            ])
        text = f"求兩平面 {plane_tex(n1, d1, 'E_{ 1 }')} 與 {plane_tex(n2, d2, 'E_{ 2 }')} 的夾角。"
        angle = angle_from_normals(n1, n2)
        exact = {0: 0, 30: 30, 45: 45, 60: 60, 90: 90, 120: 120, 135: 135, 150: 150}
        rounded = min(exact, key=lambda value: abs(value - angle))
        if abs(rounded - angle) > 1e-6:
            raise ValueError("variant angle is not a standard angle")
        parts = angle_parts(rounded)
        if rounded == 90:
            solution = "兩法向量的內積為0，兩平面垂直，夾角為90°。"
        else:
            pair = sorted((rounded, 180 - rounded))
            solution = f"兩法向量夾角為{pair[1] if angle > 90 else pair[0]}°。兩平面的夾角為{pair[0]}°與{pair[1]}°。"
    elif key == "pr7":
        c, d = pick(seed, key, [
            ((3, 1, 4), (1, 0, 2)),
            ((2, 3, 1), (1, 1, 0)),
            ((4, -1, 3), (2, 1, 1)),
            ((1, 4, 5), (0, 2, 2)),
            ((-1, 2, 4), (1, 1, 1)),
            ((3, 3, 2), (1, 0, 1)),
        ])
        normal = sub(c, d)
        text = (
            "為了提高太陽能板的接收效率，板面盡量保持和太陽光垂直。現在設定坐標空間，將地面視為xy平面，並設太陽能板所在的平面為E。\n"
            f"經過一段時間，發現經過點 {tex_point(c, 'C')} 的太陽光射到太陽能板上的點 {tex_point(d, 'D')}，"
            r"且此時平面E與地面的夾角為 \(\theta\)，求 \(sin\theta\) 的值及 \(\theta\) 的度數。（度數四捨五入到整數位）"
        )
        pair = rounded_pair(normal, (0, 0, 1))
        sine = sine_tex(normal, (0, 0, 1))
        if pair == [90]:
            angles = angle_parts(90, r"(2) \(\theta\)")
            solution = f"DC={point(normal)}是E的法向量。sinθ={sine}，兩平面垂直，θ為90°。"
        else:
            angles = angle_parts(pair[0], r"(2) \(\theta\)")
            solution = f"DC={point(normal)}是E的法向量。sinθ={sine}。四捨五入到整數位，θ為{pair[0]}°與{pair[1]}°。"
        parts = [num_part("sine", r"(1) \(\sin\theta\)", sine), *angles]
    elif key == "ex7":
        p, normal, constant = pick(seed, key, [
            ((2, 1, -1), (1, 2, 2), 3), ((0, 1, 2), (2, -1, 2), 1), ((1, -2, 3), (2, 2, 1), -4),
            ((3, 0, 1), (1, -2, -2), 2), ((-1, 1, 0), (6, 3, 2), 5), ((2, 2, 2), (1, 4, 8), 0),
        ])
        distance = abs(dot(normal, p) - constant) / Fraction(1)
        norm_square = dot(normal, normal)
        text = f"求點 {tex_point(p, '')} 到平面 {plane_tex(normal, constant)} 的距離。"
        root = isqrt(int(norm_square))
        if root * root == norm_square:
            answer = frac(distance / root)
        else:
            answer = radical_over(distance, int(norm_square))
        parts = [num_part("distance", "距離", answer)]
        solution = f"距離為|{linear_tex(normal)}代入點後減去{frac(constant)}|除以法向量長度，結果為{answer}。"
    elif key == "pr8":
        p, normal, distance = pick(seed, key, [
            ((1, 2, 1), (2, -1, 2), 3), ((0, 1, -1), (1, 2, 2), 2), ((2, 0, 1), (2, 2, -1), 1),
            ((1, -1, 2), (1, -2, 2), 4), ((-1, 2, 0), (2, 1, -2), 2), ((3, 1, 1), (1, 4, 8), 3),
        ])
        base = dot(normal, p)
        root = isqrt(int(dot(normal, normal)))
        if root * root != dot(normal, normal):
            raise ValueError("normal length must be integral")
        values = (base - distance * root, base + distance * root)
        text = (
            f"已知點 {tex_point(p, '')} 到平面 \\({linear_tex(normal)}=d\\) 的距離為{distance}，求d的值。（有兩解）"
        )
        parts = two_solutions(values, "d", "d")
        solution = f"|{frac(base)}-d|/{root}={distance}，所以d={frac(values[0])}或d={frac(values[1])}。"
    elif key == "ex8":
        normal, d1, scale, d2 = pick(seed, key, [
            ((1, 2, 2), 1, 2, 8), ((2, -1, 2), -3, 3, 6), ((1, -2, 2), 4, 2, -2),
            ((2, 2, 1), 1, -2, 5), ((1, 4, 8), -2, 1, 7), ((3, 0, 4), 2, 2, 14),
        ])
        second = tuple(scale * value for value in normal)
        aligned = Fraction(d1) * scale
        norm_square = dot(second, second)
        difference = abs(aligned - d2)
        root = isqrt(int(norm_square))
        answer = frac(difference / root) if root * root == norm_square else radical_over(difference, int(norm_square))
        text = f"求兩平行平面 {plane_tex(normal, d1, 'E_{ 1 }')} 和 {plane_tex(second, d2, 'E_{ 2 }')} 的距離。"
        parts = [num_part("distance", "距離", answer)]
        solution = f"把第一個平面的係數調整成與第二個平面相同，常數成為{frac(aligned)}。距離為|{frac(aligned)}-{frac(d2)}|除以法向量長度，結果為{answer}。"
    elif key == "pr9":
        normal, d1, distance = pick(seed, key, [
            ((1, 2, 2), 3, 1), ((2, -2, 1), -1, 2), ((2, 1, 2), 4, 3),
            ((1, 0, 0), 2, 5), ((0, 3, 4), 1, 2), ((2, 6, 3), -4, 1),
        ])
        root = isqrt(int(dot(normal, normal)))
        if root * root != dot(normal, normal):
            raise ValueError("normal length must be integral")
        values = (d1 - distance * root, d1 + distance * root)
        text = (
            f"已知兩平行平面 {plane_tex(normal, d1, 'E_{ 1 }')} 和 "
            f"\\(E_{{ 2 }} \\,\\ :\\ \\,{linear_tex(normal)}=d\\) 的距離為{distance}，求d的值。\n（有兩解）"
        )
        parts = two_solutions(values, "d", "d")
        solution = f"|{d1}-d|/{root}={distance}，所以d={frac(values[0])}或d={frac(values[1])}。"
    elif key == "tf1":
        intercepts, vector, truth = pick(seed, key, [
            ((1, 2, 4), (4, 2, 1), True), ((2, 3, 1), (3, 2, 6), True),
            ((1, 3, 2), (6, 2, 3), True), ((1, 2, 3), (1, 2, 3), False),
            ((2, 1, 4), (2, 1, 4), False), ((3, 2, 6), (1, 1, 1), False),
        ])
        a, b, c = intercepts
        text = (
            "下列敘述對的打「○」，錯的打「×」。\n"
            f"向量 {tex_vec(vector)} 是平面 "
            + rf"\(\frac {{ x }} {{ {a} }}+\frac {{ y }} {{ {b} }}+\frac {{ z }} {{ {c} }}=1\) 的一個法向量。"
        )
        expected_normal = (b * c, a * c, a * b)
        actual = cross(cross(expected_normal, vector), (1, 0, 0))
        parallel = cross(expected_normal, vector) == (0, 0, 0)
        del actual
        if parallel != truth:
            raise ValueError("true/false variant mismatch")
        parts = [tf_part("○" if truth else "×")]
        solution = f"截距式的法向量平行於{point(expected_normal)}。敘述{'正確' if truth else '錯誤'}。"
    elif key == "tf2":
        first, second, claimed, truth = pick(seed, key, [
            ("x=0", "z=0", 90, True), ("y=0", "z=0", 90, True),
            ("x=0", "y=0", 45, False), ("x=1", "z=2", 60, False),
            ("x=0", "y=3", 90, True), ("y=0", "z=-1", 30, False),
        ])
        text = (
            "下列敘述對的打「○」，錯的打「×」。\n"
            f"平面 \\({first}\\) 與平面 \\({second}\\) 的夾角為{claimed}°。"
        )
        parts = [tf_part("○" if truth else "×")]
        solution = f"兩個坐標平面互相垂直，夾角為90°。敘述{'正確' if truth else '錯誤'}。"
    elif key == "tf3":
        p, normal, constant, wrong = pick(seed, key, [
            ((2, 1, 0), (1, 2, 2), 3, False),
            ((1, 0, 2), (2, -1, 2), 4, False),
            ((0, 3, 1), (1, 2, -2), 1, True),
            ((-1, 2, 2), (2, 2, 1), 5, True),
            ((3, 1, 1), (1, -2, 2), 0, False),
            ((1, 1, -1), (2, 1, 2), 6, True),
        ])
        numerator = linear_tex(normal)
        substituted = "-".join([])
        terms = []
        for coefficient, value in zip(normal, p):
            terms.append(f"{frac(coefficient)}\\times {frac(value)}" if value >= 0 else f"{frac(coefficient)}\\times \\left ( {{ {frac(value)} }} \\right )")
        signed_constant = constant if wrong else -constant
        if signed_constant < 0:
            terms.append(rf"-\left ( {{ {frac(-signed_constant)} }} \right )")
        else:
            terms.append(rf"+\left ( {{ {frac(signed_constant)} }} \right )")
        joined = "+".join(terms).replace("+-", "-").replace("++", "+")
        joined = re.sub(r"(?<=\\times )-", r"\\times \\left ( { -", joined)
        # Restore the closing parenthesis for a negative coefficient immediately before a multiplication.
        joined = re.sub(r"(\\times \\left \( \{ -[0-9/]+)(?=\\times)", r"\1 } \\right )", joined)
        denominator = "+".join(
            f"{frac(value)} ^ {{ 2 }}" if value >= 0 else rf"\left ( {{ {frac(value)} }} \right ) ^ {{ 2 }}"
            for value in normal
        )
        del numerator, substituted
        text = (
            "下列敘述對的打「○」，錯的打「×」。\n"
            f"點 {tex_point(p, '')} 到平面 {plane_tex(normal, constant)} 的距離為 "
            + rf"\(\frac {{ \left | {{ {joined} }} \right | }} {{ \sqrt[] {{ {denominator} }} }}\)。"
        )
        parts = [tf_part("×" if wrong else "○")]
        solution = "距離公式的分子要減去平面方程式右端的常數。" + ("所列式子把常數的符號寫反，敘述錯誤。" if wrong else "所列式子符合距離公式，敘述正確。")
    elif key == "tf4":
        normal, d1, d2, claimed = pick(seed, key, [
            ((1, 2, 2), 1, 7, "2"),
            ((2, -1, 2), 0, 9, "3"),
            ((1, 1, 1), 1, 4, "3"),
            ((2, 2, 1), 2, 5, "3"),
            ((1, 2, 2), 0, 3, "3"),
            ((1, 1, 1), 2, 8, "6"),
        ])
        difference = abs(d1 - d2)
        norm_square = int(dot(normal, normal))
        root = isqrt(norm_square)
        actual = frac(Fraction(difference, root)) if root * root == norm_square else radical_over(difference, norm_square)
        truth = actual == claimed
        text = (
            "下列敘述對的打「○」，錯的打「×」。\n"
            f"兩平行平面 {plane_tex(normal, d1)} 與 {plane_tex(normal, d2)} 的距離為{claimed}。"
        )
        parts = [tf_part("○" if truth else "×")]
        solution = f"距離為|{d1}-{d2}|除以法向量長度，等於{actual}。敘述{'正確' if truth else '錯誤'}。"
    elif key == "q1":
        a, b = pick(seed, key, [
            ((1, 0, 2), (3, 4, 0)), ((0, 1, -1), (2, 3, 3)), ((-1, 2, 1), (3, 0, 5)),
            ((2, -2, 0), (4, 2, 2)), ((1, 1, 1), (3, -1, 5)), ((0, -1, 3), (2, 3, 1)),
        ])
        midpoint = tuple((Fraction(x) + Fraction(y)) / 2 for x, y in zip(a, b))
        normal = sub(b, a)
        constant = plane_constant(normal, midpoint)
        text = (
            f"已知 {tex_point(a, 'A')} 與 {tex_point(b, 'B')} 為空間中兩點，平面E通過 "
            r"\({\overline{ AB }}\) 的中點且與 \({\overline{ AB }}\) 垂直，求平面E的方程式。"
        )
        coefficients = primitive((*normal, constant))
        parts = [plane_part("plane", "平面方程式", normal, constant)]
        solution = f"中點為{point(midpoint)}，AB={point(normal)}是法向量，方程式為{linear_tex(coefficients[:3], coefficients[3])}。"
    elif key == "q4":
        n1, n2 = pick(seed, key, [
            ((1, 2, 2), (2, 1, 0)),
            ((1, 1, 0), (1, 0, 1)),
            ((2, 2, 1), (1, 0, 2)),
            ((1, 2, -2), (2, 2, 1)),
            ((3, 0, 4), (0, 1, 0)),
            ((1, -1, 1), (1, 1, 0)),
        ])
        text = (
            f"已知兩平面 {plane_tex(n1, 3, 'E_{ 1 }')} 與 {plane_tex(n2, 5, 'E_{ 2 }')} 的夾角為 "
            r"\(\theta\)，求 \(sin\theta\) 的值。"
        )
        sine = sine_tex(n1, n2)
        parts = [num_part("sine", r"\(\sin\theta\)", sine)]
        solution = f"由兩法向量的內積求餘弦，再用sin²θ=1-cos²θ，得sinθ={sine}。"
    elif key == "q5":
        intercepts = pick(seed, key, [(1, 2, 3), (3, -1, 2), (2, 2, -1), (4, 1, 2), (-2, 3, 1), (1, -3, 3)])
        a, b, c = intercepts
        normal = (Fraction(1, a), Fraction(1, b), Fraction(1, c))
        text = (
            f"已知四面體O−ABC的四個頂點坐標為 {tex_point((0, 0, 0), 'O')}, {tex_point((a, 0, 0), 'A')}, "
            f"{tex_point((0, b, 0), 'B')} 與 {tex_point((0, 0, c), 'C')}，且過O點作平面ABC的垂線交平面於H點。\n"
            "(1)\t求平面ABC的方程式。\n(2)\t求 \\({\\overline{ OH }}\\) 的長度。"
        )
        norm_square = dot(normal, normal)
        coefficients = primitive((*normal, 1))
        distance = radical_over(1, 1)  # placeholder replaced below
        # distance = 1 / |normal|
        inverse_square = 1 / norm_square
        distance = radical(inverse_square)
        parts = [
            plane_part("plane", "(1) 平面ABC的方程式", normal, 1),
            num_part("distance", r"(2) \(\overline{OH}\)", distance),
        ]
        solution = (
            f"(1) 截距式為x/({a})+y/({b})+z/({c})=1，整理得{linear_tex(coefficients[:3], coefficients[3])}。"
            f"(2) OH是O到平面ABC的距離，為{distance}。"
        )
    elif key == "q6":
        normal, d1, scale, d2, mid_normal, m1, m2 = pick(seed, key, [
            ((1, 2, 2), -1, 2, 4, (1, 2, -2), -3, 5),
            ((2, -1, 2), 3, 2, 1, (2, 2, 1), -4, 6),
            ((1, -2, 2), 2, 3, 0, (2, -1, -2), 1, 7),
            ((2, 2, 1), -2, 2, 8, (1, 4, 8), 0, 4),
            ((1, 4, 8), 1, 1, 10, (2, 1, 2), -5, 3),
            ((2, 1, -2), 5, 2, -2, (1, -2, 2), 2, 8),
        ])
        second = tuple(scale * value for value in normal)
        aligned = Fraction(d1) * scale
        norm_square = int(dot(second, second))
        difference = abs(aligned - d2)
        root = isqrt(norm_square)
        distance = frac(difference / root) if root * root == norm_square else radical_over(difference, norm_square)
        middle = Fraction(m1 + m2, 2)
        text = (
            f"(1)\t求兩平行平面 {plane_tex(normal, d1, 'E_{ 1 }')} 與 {plane_tex(second, d2, 'E_{ 2 }')} 的距離。\n"
            f"(2)\t已知平面E和兩平面 {plane_tex(mid_normal, m1, 'E_{ 1 }')}, {plane_tex(mid_normal, m2, 'E_{ 2 }')} "
            "都平行，且和兩平面的距離相等，求E的方程式。"
        )
        parts = [
            num_part("distance", "(1) 距離", distance),
            plane_part("plane", "(2) 平面E的方程式", mid_normal, middle),
        ]
        solution = (
            f"(1) 將第一個平面的係數調整一致，距離為{distance}。"
            f"(2) 中間平面的常數為({m1}+{m2})/2={frac(middle)}，方程式為{linear_tex(mid_normal, middle)}。"
        )
    elif key == "q7":
        normal, constant, radius = pick(seed, key, [
            ((3, 4, 0), 10, 1), ((4, 3, 12), 26, 2), ((1, 0, 1), 4, 1),
            ((0, 5, 12), 39, 1), ((6, 8, 0), 30, 2), ((5, 12, 0), 26, 1),
            ((8, 6, 0), 40, 1),
        ])
        planar = sqrt(normal[0] ** 2 + normal[1] ** 2)
        numerator = abs(constant) + radius * planar
        norm_square = sum(value * value for value in normal)
        root = isqrt(norm_square)
        maximum = frac(Fraction(int(numerator), root)) if root * root == norm_square else radical_over(int(numerator), norm_square)
        if int(numerator) != numerator:
            raise ValueError("numerator must be integral")
        text = (
            f"空間中，設 \\(C\\) 是 \\(xy\\) 平面上，以原點 \\(O\\) 為圓心、半徑為 \\({radius}\\) 的圓。"
            f"已知 \\(P\\) 為圓 \\(C\\) 上一點，求 \\(P\\) 點到平面 \\(E:{linear_tex(normal, constant)}\\) 距離的最大值。"
        )
        parts = [num_part("maximum", "最大值", maximum)]
        solution = f"圓上{normal[0]}x+{normal[1]}y的絕對值最大為{radius * planar:g}。距離的最大值為{maximum}。"
    elif key == "q9":
        p, n1, n2 = pick(seed, key, [
            ((1, 0, 2), (1, 1, 0), (0, 1, 1)),
            ((0, 2, 1), (1, 0, 1), (1, 1, 0)),
            ((2, -1, 0), (1, 2, 1), (2, 0, 1)),
            ((1, 1, 1), (2, -1, 1), (1, 1, -1)),
            ((-1, 0, 3), (0, 1, 2), (1, 0, 1)),
            ((3, 1, -1), (1, 1, 2), (2, -1, 0)),
        ])
        normal = cross(n1, n2)
        if normal == (0, 0, 0):
            raise ValueError("parallel normals")
        constant = plane_constant(normal, p)
        coefficients = primitive((*normal, constant))
        text = (
            f"已知平面E通過點 {tex_point(p, '')} 且分別與平面 {plane_tex(n1, 3, 'E_{ 1 }')} 及\n"
            f"{plane_tex(n2, 0, 'E_{ 2 }')} 垂直，求E的方程式。"
        )
        parts = [plane_part("plane", "平面方程式", normal, constant)]
        solution = f"法向量平行於兩已知平面法向量的外積{point(normal)}，平面通過{point(p)}，方程式為{linear_tex(coefficients[:3], coefficients[3])}。"
    else:
        raise ValueError(f"no variant for {key}")
    return text, parts, solution


HINTS = {
    "ex1": ["法向量的三個分量就是方程式中 x、y、z 的係數。", "用點法式把已知點代入。", "整理成等號一邊為常數的方程式；等倍的方程式表示同一平面。"],
    "pr1": ["由A到垂足B的向量垂直於平面。", "這個向量可作為平面的法向量。", "平面通過垂足B，用點法式求方程式。"],
    "ex2": ["平行的兩個平面有互相平行的法向量。", "沿用已知平面的係數，把常數設為未知。", "代入平面通過的點，求出常數。"],
    "pr2": ["平行平面的法向量方向相同。", "寫出含未知常數的方程式。", "代入已知點決定常數。"],
    "ex3": ["由三點寫出平面上的兩個向量。", "兩個向量的外積是平面的法向量。", "用其中一點與法向量寫出點法式。"],
    "pr3": ["由原點寫出到另外兩點的向量。", "計算這兩個向量的外積。", "平面通過原點，常數為0。"],
    "ex4": ["三點分別是平面與三個坐標軸的交點。", "可用截距式寫出平面。", "消去分母，整理成一般式；等倍方程式也表示同一平面。"],
    "pr4": ["由三個軸交點寫出截距式。", "點D在平面上，把它的坐標代入。", "解出k。"],
    "pr5": [
        "yz 平面的法向量：yz 平面垂直於 x 軸，法向量與 x 軸方向平行，可取任一非零倍。",
        "xz 平面的法向量：xz 平面垂直於 y 軸，法向量與 y 軸方向平行，可取任一非零倍。",
        "yz 平面與 xz 平面的方程式：兩個平面都通過原點，分別寫出只含對應坐標的方程式。可參考已完成的 xy 欄。",
    ],
    "ex5": ["取兩個平面的法向量。", "用法向量的內積求它們的夾角餘弦。", "兩平面的夾角包含這個角和它的補角，兩個角都要寫出。"],
    "pr6": ["讀出兩個平面的法向量。", "計算兩個法向量的內積。", "若內積為0，兩平面垂直，夾角只寫90°；否則寫出一對相補的角。"],
    "ex6": [
        "(1) 太陽光與板面垂直，由B指向A的向量可作為平面E的法向量，且B在E上。",
        "(2) 取平面E與xy平面的法向量，計算夾角餘弦。",
        "(2) 平面E與地面的夾角包含法向量夾角及其補角。",
    ],
    "pr7": [
        "(1) 地面是xy平面，太陽光與板面垂直，由D指向C的向量是E的法向量。",
        "(1) 由法向量與(0,0,1)的夾角求sinθ。",
        "(2) 將角度四捨五入到整數位，並寫出它的補角。",
    ],
    "ex7": ["確認點的坐標與平面方程式的係數。", "把點代入平面方程式左端並減去右端常數，取絕對值。", "除以法向量的長度。"],
    "pr8": ["寫出點到平面的距離公式，其中含有未知的d。", "距離等於給定值時，絕對值內的式子可以是正或負。", "兩個相異的d都要寫出。"],
    "ex8": ["檢查兩個平面的係數是否成相同倍數。", "把其中一個方程式乘上倍數，使係數一致。", "用常數差的絕對值除以法向量長度。"],
    "pr9": ["兩平面的係數相同，距離由常數差決定。", "距離等於給定值時有正負兩種情形。", "兩個相異的d都要寫出。"],
    "tf1": ["把截距式化成一般式。", "一般式中 x、y、z 的係數組成法向量。", "判斷題目的向量是否與這個法向量平行。"],
    "tf2": ["找出兩個平面的法向量。", "計算兩個法向量的內積。", "判斷兩平面是否垂直，再核對敘述中的角度。"],
    "tf3": ["回想點到平面的距離公式。", "分子是代入點後減去右端常數的絕對值。", "核對分母是否為法向量的長度。"],
    "tf4": ["確認兩平面是否平行。", "距離是常數差的絕對值除以法向量長度。", "比較計算結果與敘述中的數值。"],
    "q1": ["求AB的中點。", "平面與AB垂直，所以AB可作為法向量。", "用中點與法向量寫出方程式。"],
    "q2": [
        "(1) 平行六面體的上下兩面平行，兩個法向量成比例。",
        "(2) 由圖確認點A位於哪一個平面上。",
        "(2) 把A的坐標代入該平面的方程式求d。",
    ],
    "q3": ["由三點寫出兩個方向向量。", "計算外積得到法向量。", "代入其中一點求常數。"],
    "q4": ["取兩個平面的法向量並計算內積。", "求出夾角的餘弦。", "利用sin²θ+cos²θ=1求sinθ；相補的兩個角有相同的正弦值。"],
    "q5": [
        "(1) A、B、C是平面與坐標軸的交點，可用截距式。",
        "(2) OH是O到平面ABC的距離。",
        "(2) 用點到平面的距離公式計算。",
    ],
    "q6": [
        "(1) 先把第一小題兩個平面的法向係數調整成一致，再計算常數差。",
        "(2) 第二小題的中間平面與兩平面平行，法向量相同。",
        "(2) 中間平面的常數是兩個常數的平均。",
    ],
    "q7": ["寫出圓上點到平面的距離。", "在圓上，含x與y的線性式有最大值與最小值。", "取使分子絕對值最大的情形，再除以法向量長度。"],
    "q8": [
        "(1) 螢幕平面通過A、B、P，由AB與AP的外積求法向量。",
        "(1) 代入其中一點寫出平面方程式。",
        "(2) 鍵盤所在平面是xy平面，求兩平面的一對相補夾角。",
    ],
    "q9": ["平面E與兩個平面都垂直，它的法向量垂直於兩個已知法向量。", "用兩個已知法向量的外積求E的法向量。", "代入E通過的點。"],
    "q10": [
        "(1) 由圖確認HD垂直於底面ABCD，HD是H到底面所在平面的距離。",
        "(2) 先求AH的長度。",
        "(2) 底面是正方形，△ADH在D為直角，用畢氏定理求AD。",
    ],
}


def _plain_reference(text):
    text = str(text)
    text = re.sub(r"\\sqrt\{([^{}]+)\}", r"√\1", text)
    text = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"\1/\2", text)
    text = re.sub(r"\\overline\{([^{}]+)\}", r"\1", text)
    text = re.sub(r"\\sin", "sin", text)
    text = text.replace(r"\theta", "θ")
    text = text.replace(r"\(", "").replace(r"\)", "")
    text = text.replace(r"\sin", "sin").replace(r"\theta", "θ")
    return text


def _display(parts):
    grouped = {}
    values = []
    for part in parts:
        if part.get("unordered_group"):
            group = part["unordered_group"]
            if group not in grouped:
                label = re.sub(r"（第\d+個(?:解)?(?:，度)?）$", "", str(part.get("label") or ""))
                grouped[group] = {"label": label, "items": [], "position": len(values), "angle": part.get("angle")}
                values.append(None)
            grouped[group]["items"].append(str(part["answer"]))
        else:
            suffix = "°" if part.get("angle") else ""
            label = _plain_reference(part["label"])
            if label == "○ 或 ×":
                values.append(_plain_reference(part["answer"]))
            else:
                values.append(f"{label}：{_plain_reference(part['answer'])}{suffix}")
    for group in grouped.values():
        suffix = "°" if group["angle"] else ""
        text = " 或 ".join(f"{_plain_reference(item)}{suffix}" if group["angle"] else _plain_reference(item) for item in group["items"])
        if group["angle"]:
            text = " 與 ".join(f"{_plain_reference(item)}°" for item in group["items"])
        label = _plain_reference(group["label"])
        values[group["position"]] = f"{label}：{text}" if label else text
    return "；".join(values)


def table_data():
    rows = [
        ["法向量", r"\(\left(0,\ 0,\ 1\right)\)", "", ""],
        ["平面方程式", r"\(z=0\)", "", ""],
    ]
    blanks = [
        {"row": 0, "col": 2, "field_key": "yz_normal", "label": "yz 平面的法向量", "input_type": "text"},
        {"row": 0, "col": 3, "field_key": "xz_normal", "label": "xz 平面的法向量", "input_type": "text"},
        {"row": 1, "col": 2, "field_key": "yz_equation", "label": "yz 平面的方程式", "input_type": "text"},
        {"row": 1, "col": 3, "field_key": "xz_equation", "label": "xz 平面的方程式", "input_type": "text"},
    ]
    return {
        "type": "table_fill",
        "headers": ["平面", "xy平面", "yz平面", "xz平面"],
        "rows": rows,
        "visible_table": rows,
        "blank_cells": blanks,
        "answer_order": ["yz_normal", "xz_normal", "yz_equation", "xz_equation"],
    }


def build(key, seed, *, reviewed_source, figure_loader):
    if key not in ORDER:
        raise ValueError("unknown Math4A unit 5 source")
    if reviewed_source.get("local_key", key) != key or reviewed_source.get("source_section") != "5.空間中的平面":
        raise ValueError("Math4A unit 5 source identity changed")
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
            raise ValueError("Math4A unit 5 figure hash changed")
        media.append({"url": _png_url(raw), "alt": f"教材原圖 {index}", "origin": "reviewed_source",
                      "sha256": image["sha256"]})
    if media and key not in FIGURE_ORIGINALS:
        raise ValueError("Math4A unit 5 figure attached to an unexpected source")
    if key in FIGURE_ORIGINALS and len(media) != 1:
        raise ValueError("Math4A unit 5 reviewed figure missing")
    answer = {part["key"]: part["answer"] for part in parts}
    contract = {
        "answer_type": "multi_part",
        "parts": parts,
        "checker": "math4a_u05_source_contract",
        "checker_key": "math4a_u05_source_contract",
        "submission": "per_question",
    }
    if len(parts) == 1 and parts[0]["checker"] == "true_false":
        contract["answer_type"] = "single_choice"
        contract["choices"] = parts[0]["choices"]
    if key == "pr5":
        contract["answer_type"] = "table_fill"
        contract["ui_contract"] = {"response_mode": "table_fill", "inline_table_inputs": True}
    assessment = key in WORKSHEET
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
        "concept": CONCEPTS.get(key, "angle_between_two_planes" if reviewed_source["skill_id"] == "gh_AngleBetweenTwoPlanes" else "plane_equation"),
    }
    for part in parts:
        part["display_label"] = _plain_reference(part["label"])
        part["label"] = part["display_label"]
    if key == "pr5":
        question["table_data"] = table_data()
        # The native table shows the completed xy cells and the four blank inputs.
        question["question_text"] = "完成下表。"
        question["presentation_mode"] = "inline_table_input"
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
