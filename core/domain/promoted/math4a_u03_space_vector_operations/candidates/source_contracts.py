"""Reviewed Math4A unit 3 questions, variants, answers and tutor hints."""
from __future__ import annotations

from base64 import b64encode
from fractions import Fraction
from hashlib import sha256
from math import acos, degrees, isqrt

ORDER = [
    "ex1", "pr1", "ex2", "pr2", "ex3", "pr3", "ex4", "pr4",
    "ex5", "pr5", "ex6", "pr6",
    "ex7", "pr7", "ex8", "pr8", "ex9", "pr9",
    "ex10", "pr10", "ex11", "pr11", "ex12", "pr12", "ex13", "pr13",
    "tf1", "tf2", "tf3", "tf4", "tf5",
    "q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8", "q9",
    "q10", "q11", "q12", "q13", "q14",
]
WORKSHEET = ORDER[26:]

FIGURE_ORIGINALS = {
    "ex2", "pr2", "ex3", "pr3", "pr5", "ex6", "ex9", "pr9", "pr13",
    "q2", "q10", "q13", "q14",
}
SELF_STUDY = {"pr10"}
FIXED_ORIGINAL = FIGURE_ORIGINALS | SELF_STUDY
FIGURE_REASON = (
    "空間原圖的頂點、邊與角度條件依圖判定。保留經核對的教材原題與原圖，可依審核答案評分，不宣稱可重出，"
    "也不把原圖套用到不同條件。"
)
PROOF_REASON = (
    "隨堂練習10要求證明兩個外積等式，保留教材原題、解答參考與手寫作答，不自動評分，不列入掌握分母，也不宣稱可重出。"
)
FIXED_ORIGINAL_REASON = {
    **{key: FIGURE_REASON for key in FIGURE_ORIGINALS},
    "pr10": PROOF_REASON,
}

OPERATIONS = {
    "ex1": "m4a_u03_dot_product_and_angle",
    "pr1": "m4a_u03_point_vectors_dot_product_and_angle",
    "ex2": "m4a_u03_cuboid_diagonal_angle",
    "pr2": "m4a_u03_cube_face_diagonal_angle",
    "ex3": "m4a_u03_cube_midpoint_perpendicular_angle",
    "pr3": "m4a_u03_cube_base_center_angle",
    "ex4": "m4a_u03_perpendicular_unknown_parameters",
    "pr4": "m4a_u03_perpendicular_point_on_axis_two_solutions",
    "ex5": "m4a_u03_projection_vector_and_length",
    "pr5": "m4a_u03_projection_vector_length_and_foot",
    "ex6": "m4a_u03_parallel_perpendicular_decomposition",
    "pr6": "m4a_u03_parallel_perpendicular_component_vectors",
    "ex7": "m4a_u03_cauchy_linear_constraint_minimum",
    "pr7": "m4a_u03_cauchy_unweighted_linear_constraint_minimum",
    "ex8": "m4a_u03_cauchy_quadratic_constraint_maximum_minimum",
    "pr8": "m4a_u03_cauchy_weighted_quadratic_constraint_extrema",
    "ex9": "m4a_u03_cauchy_triangle_paint_cost",
    "pr9": "m4a_u03_cauchy_rope_square_area",
    "ex10": "m4a_u03_cross_product_and_reverse_order",
    "pr10": "m4a_u03_cross_product_basis_proof",
    "ex11": "m4a_u03_cross_product_parallelogram_area",
    "pr11": "m4a_u03_cross_product_parallelogram_area_practice",
    "ex12": "m4a_u03_cross_product_triangle_area",
    "pr12": "m4a_u03_cross_product_triangle_area_practice",
    "ex13": "m4a_u03_common_normal_vector_with_length",
    "pr13": "m4a_u03_cuboid_square_face_vertex_with_sign",
    "tf1": "m4a_u03_assessment_perpendicular_statement",
    "tf2": "m4a_u03_assessment_projection_scaling_statement",
    "tf3": "m4a_u03_assessment_cross_product_magnitude_statement",
    "tf4": "m4a_u03_assessment_cauchy_strict_inequality_statement",
    "tf5": "m4a_u03_assessment_cross_product_perpendicular_statement",
    "q1": "m4a_u03_assessment_combination_dot_product_and_angle",
    "q2": "m4a_u03_assessment_cube_midpoint_cosine",
    "q3": "m4a_u03_assessment_unit_point_from_plane_distance",
    "q4": "m4a_u03_assessment_point_vector_projection_and_length",
    "q5": "m4a_u03_assessment_cauchy_weighted_minimum",
    "q6": "m4a_u03_assessment_cauchy_shifted_maximum",
    "q7": "m4a_u03_assessment_cross_products_and_area",
    "q8": "m4a_u03_assessment_triangle_area_parameter_two_roots",
    "q9": "m4a_u03_assessment_common_normal_two_directions",
    "q10": "m4a_u03_assessment_cube_section_vectors_and_cosine",
    "q11": "m4a_u03_assessment_cross_product_length_from_dot_product",
    "q12": "m4a_u03_assessment_parameter_region_area",
    "q13": "m4a_u03_assessment_cube_vertex_from_cross_product",
    "q14": "m4a_u03_assessment_triangle_distance_sum_and_minimum",
}

BOUNDARY_NOTES = {
    "zero_vector": (
        "內積的夾角、正射影的方向與外積的法向量都以非零向量為前提。"
        "變題排除零向量；正射影所在的方向向量與分解所依據的向量不為零向量。"
    ),
    "parallel": (
        "外積的面積、公共法向量與參數區域面積要求兩個向量不平行。"
        "兩向量平行時外積為零向量，法向量方向不唯一，變題排除平行與零面積。"
    ),
    "multiple_solutions": (
        "隨堂練習4與基礎題8各有兩個相異實數解；例題13與基礎題9的公共法向量有方向相反的兩解。"
        "隨堂練習13與進階題13由 z>0 選出其中一解。變題保留原題要求的全部解或指定的符號條件。"
    ),
    "cauchy_equality": (
        "柯西不等式的極值附帶等號成立時的變數值。固定線性條件求平方和最小值，"
        "與固定平方和條件求線性式的最大值及最小值，分開出題。"
    ),
    "figures": FIGURE_REASON,
    "proof": PROOF_REASON,
}


def frac(value):
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    sign = "-" if value < 0 else ""
    return rf"{sign}\frac{{{abs(value.numerator)}}}{{{value.denominator}}}"


def _square_free(value):
    outside = 1
    inside = value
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
        raise ValueError("negative length")
    numerator, denominator = square.numerator, square.denominator
    outside_num, inside = _square_free(numerator * denominator)
    outside = Fraction(outside_num, denominator)
    if inside == 1:
        return frac(outside)
    root = rf"\sqrt{{{inside}}}"
    if outside == 1:
        return root
    if outside.denominator == 1:
        return f"{outside.numerator}{root}"
    sign = "-" if outside < 0 else ""
    coefficient = "" if abs(outside.numerator) == 1 else str(abs(outside.numerator))
    return rf"{sign}\frac{{{coefficient}{root}}}{{{outside.denominator}}}"


def radical_over(numerator, square):
    """Format numerator / sqrt(square)."""
    numerator = Fraction(numerator)
    square = Fraction(square)
    outside, inside = _square_free(square.numerator * square.denominator)
    value = numerator * square.denominator / outside
    if inside == 1:
        return frac(value)
    root = rf"\sqrt{{{inside}}}"
    if value == 1:
        return root
    if value == -1:
        return "-" + root
    if value.denominator == 1:
        return f"{value.numerator}{root}"
    sign = "-" if value < 0 else ""
    coefficient = "" if abs(value.numerator) == 1 else str(abs(value.numerator))
    return rf"{sign}\frac{{{coefficient}{root}}}{{{value.denominator}}}"


def point(values):
    return "(" + ", ".join(radical(Fraction(value)) if isinstance(value, tuple) else frac(value) for value in values) + ")"


def radical_point(values):
    parts = []
    for value in values:
        if isinstance(value, tuple):
            coefficient, radicand = value
            if coefficient == 0:
                parts.append("0")
            else:
                root = radical(radicand)
                if coefficient == 1:
                    parts.append(root)
                elif coefficient == -1:
                    parts.append("-" + root)
                else:
                    parts.append(f"{coefficient}{root}")
        else:
            parts.append(frac(value))
    return "(" + ", ".join(parts) + ")"


def tex_vec(values, name):
    body = ",\\ ".join(frac(value) for value in values)
    return rf"\(\vec{{{name}}}=\left ( {{ {body} }} \right )\)"


def tex_point(values, name=""):
    body = ",\\ ".join(frac(value) for value in values)
    return rf"\({name}\left ( {{ {body} }} \right )\)"


def add(a, b):
    return tuple(Fraction(x) + Fraction(y) for x, y in zip(a, b))


def sub(a, b):
    return tuple(Fraction(x) - Fraction(y) for x, y in zip(a, b))


def scale(k, a):
    return tuple(Fraction(k) * Fraction(x) for x in a)


def dot(a, b):
    return sum((Fraction(x) * Fraction(y) for x, y in zip(a, b)), Fraction(0))


def norm2(a):
    return dot(a, a)


def cross(a, b):
    return (
        Fraction(a[1]) * Fraction(b[2]) - Fraction(a[2]) * Fraction(b[1]),
        Fraction(a[2]) * Fraction(b[0]) - Fraction(a[0]) * Fraction(b[2]),
        Fraction(a[0]) * Fraction(b[1]) - Fraction(a[1]) * Fraction(b[0]),
    )


def parallel(a, b):
    return all(value == 0 for value in cross(a, b))


def length(a):
    return radical(norm2(a))


def pick(seed, key, options):
    offset = sum(ord(char) for char in key)
    return options[(int(seed) - 1 + offset) % len(options)]


def cosine(a, b):
    if norm2(a) == 0 or norm2(b) == 0:
        raise ValueError("angle requires nonzero vectors")
    return float(dot(a, b)) / (float(norm2(a)) * float(norm2(b))) ** 0.5


EXACT_ANGLES = (
    (1.0, 0), (3 ** 0.5 / 2, 30), (2 ** 0.5 / 2, 45), (0.5, 60), (0.0, 90),
    (-0.5, 120), (-(2 ** 0.5) / 2, 135), (-(3 ** 0.5) / 2, 150), (-1.0, 180),
)


def exact_angle(a, b):
    value = cosine(a, b)
    for target, angle in EXACT_ANGLES:
        if abs(value - target) < 1e-9:
            return angle
    raise ValueError("variant angle is not an exact standard angle")


def _part(key, label, answer, checker, **extra):
    return {"key": key, "label": label, "answer": answer, "checker": checker, "scored": True, **extra}


def vec_part(key, label, values, dimension=3):
    answer = values if isinstance(values, str) else point(values)
    return _part(key, label, answer, "vector", dimension=dimension)


def num_part(key, label, value, **extra):
    return _part(key, label, str(value), "number", **extra)


def vector_solutions(values, label):
    values = tuple(tuple(Fraction(value) for value in item) for item in values)
    if len(values) != 2 or len(set(values)) != 2:
        raise ValueError("Expected exactly two distinct vector solutions")
    return [
        _part(f"solution{index}", f"{label}（第{index}個解）", point(value), "vector",
              dimension=3, unordered_group="solutions")
        for index, value in enumerate(values, 1)
    ]


def scalar_solutions(values, label):
    values = tuple(Fraction(value) for value in values)
    if len(values) != 2 or len(set(values)) != 2:
        raise ValueError("Expected exactly two distinct scalar solutions")
    return [
        _part(f"solution{index}", f"{label}（第{index}個解）", frac(value), "number",
              dimension=1, unordered_group="solutions")
        for index, value in enumerate(values, 1)
    ]


def _png_url(raw):
    return "data:image/png;base64," + b64encode(raw).decode("ascii")


def require_nonzero(*vectors):
    if any(norm2(vector) == 0 for vector in vectors):
        raise ValueError("Math4A unit 3 variant uses a zero vector")


def require_nonparallel(a, b):
    require_nonzero(a, b)
    if parallel(a, b):
        raise ValueError("Math4A unit 3 variant uses parallel vectors")


def _original(key, source):
    text = source["problem_text"]
    reference = []
    solution = source.get("detailed_solution") or ""
    if key == "ex1":
        parts = [num_part("dot", "(1) a·b", -3), num_part("angle", "(2) 夾角（度）", 120)]
    elif key == "pr1":
        parts = [num_part("dot", "(1) AB·AC", 0), num_part("angle", "(2) ∠BAC（度）", 90)]
        solution = "AB=(2,3,1)，AC=(5,-3,-1)。AB·AC=10-9-1=0，所以∠BAC=90°。"
    elif key == "ex2":
        parts = [num_part("cos", "cos∠GPC", frac(Fraction(2, 3))), num_part("angle", "∠GPC（度，四捨五入到整數位）", 48)]
    elif key == "pr2":
        parts = [
            num_part("cos", "cos∠ABC", r"\frac{2}{\sqrt{6}}"),
            num_part("angle", "∠ABC（度，四捨五入到整數位）", 35),
        ]
        solution = (
            "圖中BC是右側的面對角線，BA是連接A與B的空間對角線。"
            "BA·BC=2，|BA|=√3，|BC|=√2，所以cos∠ABC=2/(√3·√2)=2/√6，∠ABC≈35°。"
        )
    elif key == "ex3":
        parts = [num_part("angle", "∠QPM（度）", 90)]
    elif key == "pr3":
        parts = [num_part("angle", "∠ABM（度）", 30)]
        solution = "依圖中A、B與底面中心M的位置，BA與BM的夾角為30°。"
    elif key == "ex4":
        parts = [num_part("s", "(1) s", 2), num_part("t", "(2) t", -1)]
    elif key == "pr4":
        parts = vector_solutions([(2, 0, 0), (5, 0, 0)], "C 點的坐標")
        solution = (
            "設C=(c,0,0)。CA=(1-c,1,1)，CB=(6-c,3,1)。由CA·CB=0得c²-7c+10=0，"
            "c=2或5。兩解為C=(2,0,0)、(5,0,0)。"
        )
    elif key == "ex5":
        parts = [vec_part("projection", "正射影", (2, 4, 4)), num_part("length", "正射影的長", 6)]
    elif key == "pr5":
        parts = [
            vec_part("AD", "(1) 向量 AD", (Fraction(2, 3), Fraction(4, 3), Fraction(-4, 3))),
            num_part("length", "(1) |AD|", 2),
            vec_part("D", "(2) D 點的坐標", (Fraction(5, 3), Fraction(7, 3), Fraction(-1, 3))),
        ]
        solution = (
            "AB=(6,1,1)，AC=(2,4,-4)。AD是AB在AC上的正射影，係數為(AB·AC)/|AC|²=24/36=2/3，"
            "AD=(2/3,4/3,-4/3)，|AD|=2。D=A+AD=(5/3,7/3,-1/3)。"
        )
    elif key == "ex6":
        parts = [
            vec_part("parallel", "與 b 平行的向量", (-2, 4, 2)),
            vec_part("perpendicular", "與 b 垂直的向量", (1, 0, 1)),
        ]
    elif key == "pr6":
        parts = [vec_part("u", "向量 u", (4, 2, 4)), vec_part("v", "向量 v", (-1, 2, 0))]
        solution = "a·b=18，|b|²=9，u=2b=(4,2,4)。v=a-u=(-1,2,0)，且v·b=0。"
    elif key == "ex7":
        parts = [
            num_part("minimum", "最小值", 9),
            num_part("x", "此時 x", 1), num_part("y", "此時 y", 1), num_part("z", "此時 z", 2),
        ]
    elif key == "pr7":
        parts = [
            num_part("minimum", "最小值", 3),
            num_part("x", "此時 x", 1), num_part("y", "此時 y", -1), num_part("z", "此時 z", 1),
        ]
        solution = "(x²+y²+z²)(1+1+1)≥(x-y+z)²=9，最小值3。等號在x=1、y=-1、z=1時成立。"
    elif key == "ex8":
        parts = [
            num_part("maximum", "最大值", 3),
            num_part("max_x", "最大值時 x", 1),
            num_part("max_y", "最大值時 y", frac(Fraction(-1, 2))),
            num_part("max_z", "最大值時 z", frac(Fraction(1, 3))),
            num_part("minimum", "最小值", -3),
            num_part("min_x", "最小值時 x", -1),
            num_part("min_y", "最小值時 y", frac(Fraction(1, 2))),
            num_part("min_z", "最小值時 z", frac(Fraction(-1, 3))),
        ]
    elif key == "pr8":
        parts = [
            num_part("maximum", "最大值", 9),
            num_part("max_x", "最大值時 x", 1), num_part("max_y", "最大值時 y", 2), num_part("max_z", "最大值時 z", -2),
            num_part("minimum", "最小值", -9),
            num_part("min_x", "最小值時 x", -1), num_part("min_y", "最小值時 y", -2), num_part("min_z", "最小值時 z", 2),
        ]
        solution = (
            "(x²+(2y)²+(2z)²)(1+2²+(-2)²)≥(x+4y-4z)²，即9×9≥(x+4y-4z)²，所以-9≤x+4y-4z≤9。"
            "最大值9在(1,2,-2)，最小值-9在(-1,-2,2)。"
        )
    elif key == "ex9":
        parts = [
            _part("choice", "(1) 選項", "④", "choice", choices=["①", "②", "③", "④"]),
            num_part("cost", "(2) 最低費用（元）", 1200),
        ]
    elif key == "pr9":
        parts = [
            num_part("first", "第一段繩長", 4), num_part("second", "第二段繩長", 4), num_part("third", "第三段繩長", 4),
            num_part("minimum", "面積總和的最小值", 3),
        ]
        solution = "三段繩長和為12。三個正方形邊長分別為各段的1/4，面積總和=(x²+y²+z²)/16≥12²/(3×16)=3。三段各長4時取最小值3。"
    elif key == "ex10":
        parts = [vec_part("ab", "a × b", (0, 0, 3)), vec_part("ba", "b × a", (0, 0, -3))]
    elif key == "pr10":
        parts = []
        reference = [
            "證明參考：(1) i×j=(0·0-0·1, 0·0-1·0, 1·1-0·0)=(0,0,1)=k。",
            "(2) j×i=(1·0-0·0, 0·1-0·0, 0·0-1·1)=(0,0,-1)=-k。",
        ]
        solution = "\n".join(reference)
    elif key == "ex11":
        parts = [num_part("area", "平行四邊形面積", r"3\sqrt{3}")]
    elif key == "pr11":
        parts = [num_part("area", "平行四邊形面積", 9)]
        solution = "a×b=(4+2, -4-2, 1-4)=(6,-6,-3)，面積=√(36+36+9)=9。"
    elif key == "ex12":
        parts = [num_part("area", "△ABC 的面積", 5)]
    elif key == "pr12":
        parts = [num_part("area", "△ABC 的面積", r"2\sqrt{6}")]
        solution = "AB=(1,2,3)，AC=(3,2,1)，AB×AC=(-4,8,-4)，長度√96=4√6。三角形面積為2√6。"
    elif key == "ex13":
        parts = vector_solutions([(2, 4, 4), (-2, -4, -4)], "向量 n")
    elif key == "pr13":
        parts = [
            num_part("x", "x", r"-\sqrt{2}"),
            num_part("y", "y", r"-\sqrt{2}"),
            num_part("z", "z", r"\sqrt{2}"),
        ]
        solution = (
            "AB=(1,1,2)，AD=(1,-1,0)，AB×AD=(2,2,-2)。ABFE為正方形，AE垂直AB與AD，且|AE|=|AB|=√6。"
            "AE=±(√2,√2,-√2)。由z>0，E=(-√2,-√2,√2)。"
        )
    elif key == "tf1":
        parts = [_part("truth", "○ 或 ×", "○", "true_false", choices=["○", "×"])]
        solution = "a·b=-1-2+3=0，兩向量垂直，敘述正確。"
    elif key == "tf2":
        parts = [_part("truth", "○ 或 ×", "×", "true_false", choices=["○", "×"])]
        solution = "a在2b上的正射影與a在b上的正射影相同，不會變成兩倍，敘述錯誤。"
    elif key == "tf3":
        parts = [_part("truth", "○ 或 ×", "×", "true_false", choices=["○", "×"])]
        solution = "|a×b|=|a||b|sin60°=2×3×√3/2=3√3，不等於3，敘述錯誤。"
    elif key == "tf4":
        parts = [_part("truth", "○ 或 ×", "○", "true_false", choices=["○", "×"])]
        solution = "左側為(9+25+49)(3+5+7)=83×15=1245。右側為(3√7+5√5+7√3)²。兩組數不成比例，不等式嚴格成立，敘述正確。"
    elif key == "tf5":
        parts = [_part("truth", "○ 或 ×", "○", "true_false", choices=["○", "×"])]
        solution = "a×b同時垂直於a與b，因此也垂直於a+b，敘述正確。"
    elif key == "q1":
        parts = [
            vec_part("v", "(1) 2a-b", (2, -1, 1)),
            num_part("dot", "(2) 內積", 3),
            num_part("angle", "(3) 夾角（度）", 60),
        ]
        solution = "2a-b=(2,-4,-2)-(0,-3,-3)=(2,-1,1)。a·(2a-b)=2+2-1=3。|a|=√6，|2a-b|=√6，cosθ=1/2，夾角60°。"
    elif key == "q2":
        parts = [num_part("cos", "cos∠ABM", r"\frac{3}{\sqrt{15}}")]
        solution = "依圖中M為所在邊的中點，cos∠ABM=3/√15。"
    elif key == "q3":
        parts = [vec_part("P", "P 點的坐標", (Fraction(2, 7), Fraction(3, 7), Fraction(6, 7)))]
        solution = "P到xy平面的距離是z=6/7。OP·v=0得-3x+z=0，x=2/7。|OP|=1且P在第一卦限，y=3/7。P=(2/7,3/7,6/7)。"
    elif key == "q4":
        parts = [vec_part("projection", "正射影", (4, 2, -2)), num_part("length", "正射影的長", r"2\sqrt{6}")]
        solution = "AB=(4,3,-1)，AC=(2,1,-1)。AB·AC=12，|AC|²=6，正射影為2AC=(4,2,-2)，長度2√6。"
    elif key == "q5":
        parts = [
            num_part("minimum", "最小值", 27),
            num_part("x", "此時 x", 1), num_part("y", "此時 y", -3), num_part("z", "此時 z", 3),
        ]
        solution = "(9x²+y²+z²)(1+1+1)≥(3x-y+z)²=81，最小值27，此時(x,y,z)=(1,-3,3)。"
    elif key == "q6":
        parts = [
            num_part("maximum", "最大值", 56),
            num_part("x", "此時 x", 4), num_part("y", "此時 y", -4), num_part("z", "此時 z", 6),
        ]
        solution = (
            "2x-3y+6z=2(x-2)-3(y+1)+6z+7。((x-2)²+(y+1)²+z²)(4+9+36)≥(2(x-2)-3(y+1)+6z)²，"
            "所以2(x-2)-3(y+1)+6z≤49，最大值為56，此時(x,y,z)=(4,-4,6)。"
        )
    elif key == "q7":
        parts = [
            vec_part("ab", "(1) a × b", (1, 2, -2)),
            vec_part("ba", "(1) b × a", (-1, -2, 2)),
            num_part("area", "(2) 平行四邊形面積", 3),
        ]
        solution = "a×b=(1,2,-2)，b×a=(-1,-2,2)。平行四邊形面積=√(1+4+4)=3。"
    elif key == "q8":
        parts = scalar_solutions([-2, 0], "k")
        solution = "AB=(6,0,6)，AC=(2,2,k+3)。由三角形面積為9得(k+1)²=1，k=-2或0。"
    elif key == "q9":
        parts = vector_solutions([(-2, 3, 6), (2, -3, -6)], "向量 n")
        solution = "a×b=(-2,3,6)，長度7。n=(-2,3,6)或(2,-3,-6)。"
    elif key == "q10":
        parts = [
            vec_part("AB", "(1) 向量 AB", (0, 6, 1)),
            vec_part("AD", "(1) 向量 AD", (-6, 0, 1)),
            num_part("cos", "(2) cos∠DAB", frac(Fraction(1, 37))),
        ]
        solution = "依圖，A=(6,0,2)，B=(0,6,3)，D=(0,0,3)。AB=(0,6,1)，AD=(-6,0,1)。AB·AD=1，|AB|=|AD|=√37，cos∠DAB=1/37。"
    elif key == "q11":
        parts = [num_part("length", "|a × b|", 12)]
        solution = "|a×b|²=|a|²|b|²-(a·b)²=25×9-81=144，|a×b|=12。"
    elif key == "q12":
        parts = [num_part("area", "區域面積", r"15\sqrt{17}")]
        solution = "OA×OB=(-15,10,-10)，長度5√17。x的範圍寬度1，y的範圍寬度3，區域面積=3×5√17=15√17。"
    elif key == "q13":
        parts = [vec_part("C", "C 點的坐標", (-2, -1, 2))]
        solution = "OA=(1,2,2)，OB=(2,-2,1)，OA×OB=(6,3,-6)，長度9。正立方體邊長3，OC=±(2,1,-2)。由z>0，C=(-2,-1,2)。"
    elif key == "q14":
        parts = [
            _part("relation", "(1) 3x+4y+5z 的值", "12", "relation", expression="3x+4y+5z"),
            num_part("minimum", "(2) 最小值", frac(Fraction(72, 25))),
        ]
        solution = (
            "三角形面積為6，三個小三角形面積和為(3x+4y+5z)/2=6，所以3x+4y+5z=12。"
            "(x²+y²+z²)(9+16+25)≥(3x+4y+5z)²=144，最小值72/25。"
        )
    else:
        raise ValueError(f"unknown source {key}")
    return text, parts, solution, reference

ANGLE_PAIRS = [
    ((1, 1, 0), (1, 0, 0)),
    ((1, 0, 0), (0, 1, 1)),
    ((1, 1, 0), (0, 1, 0)),
    ((0, 1, 1), (0, 0, 1)),
    ((1, 1, 0), (-1, 0, 0)),
    ((1, 1, 0), (-1, -1, 0)),
    ((1, 2, 2), (-1, -2, -2)),
    ((1, 1, 1), (1, 1, -2)),
    ((1, 0, 1), (1, 1, 0)),
    ((3, 0, 4), (0, 5, 0)),
    ((1, -1, 0), (0, 1, 1)),
    ((2, 1, -2), (-2, -1, 2)),
    ((0, 1, 1), (0, -1, 0)),
    ((1, 1, 1), (1, -1, 0)),
]


def linear_term(coefficient, variable):
    coefficient = Fraction(coefficient)
    if coefficient == 1:
        return variable
    if coefficient == -1:
        return "-" + variable
    return frac(coefficient) + variable


def linear_expression(coefficients, variables=("x", "y", "z")):
    pieces = []
    for coefficient, variable in zip(coefficients, variables):
        coefficient = Fraction(coefficient)
        if coefficient == 0:
            continue
        term = linear_term(abs(coefficient), variable)
        if not pieces:
            pieces.append(("-" if coefficient < 0 else "") + term)
        else:
            pieces.append((" - " if coefficient < 0 else " + ") + term)
    return "".join(pieces) or "0"


def square_term(weight, variable):
    weight = Fraction(weight)
    if weight == 1:
        return variable + "^2"
    return frac(weight) + variable + "^2"


def square_expression(weights):
    return "+".join(square_term(weight, variable) for weight, variable in zip(weights, ("x", "y", "z")))


def projection(a, b):
    require_nonzero(b)
    return scale(dot(a, b) / norm2(b), b)


def _minimum_weighted(coefficients, weights, total):
    denominator = sum((Fraction(c) ** 2 / Fraction(w) for c, w in zip(coefficients, weights)), Fraction(0))
    if denominator == 0:
        raise ValueError("degenerate Cauchy constraint")
    t = Fraction(total) / denominator
    values = tuple(t * Fraction(c) / Fraction(w) for c, w in zip(coefficients, weights))
    minimum = Fraction(total) ** 2 / denominator
    return minimum, values


def _variant(key, seed):
    reference = []
    if key == "ex1":
        a, b = pick(seed, key, ANGLE_PAIRS)
        require_nonzero(a, b)
        angle = exact_angle(a, b)
        text = (
            f"已知 {tex_vec(a, 'a')} 與 {tex_vec(b, 'b')}。\n"
            r"(1)求 \(\vec{a}\ ．\ \vec{b}\) 的值。 (2)求 \(\vec{a}\) 與 \(\vec{b}\) 的夾角。"
        )
        parts = [num_part("dot", "(1) a·b", frac(dot(a, b))), num_part("angle", "(2) 夾角（度）", angle)]
        solution = f"a·b={frac(dot(a, b))}。|a|={length(a)}，|b|={length(b)}，夾角為{angle}°。"
    elif key == "pr1":
        origin, u, v = pick(seed, key, [
            ((1, 0, 1), (1, 1, 0), (1, 0, 0)),
            ((0, 1, 2), (1, 0, 0), (0, 1, 1)),
            ((-1, 2, 0), (1, 1, 0), (0, 1, 0)),
            ((2, -1, 1), (1, 1, 0), (-1, 0, 0)),
            ((0, 0, 0), (1, 2, 2), (-1, -2, -2)),
            ((1, 1, -1), (1, 1, 1), (1, 1, -2)),
            ((-2, 0, 3), (1, 0, 1), (1, 1, 0)),
            ((3, 1, 0), (1, -1, 0), (0, 1, 1)),
        ])
        b, c = add(origin, u), add(origin, v)
        require_nonzero(u, v)
        angle = exact_angle(u, v)
        text = (
            f"已知 {tex_point(origin, 'A')}，{tex_point(b, 'B')}，{tex_point(c, 'C')} 為空間中三點。\n"
            r"(1)求 \(\overrightarrow{AB}\ ．\ \overrightarrow{AC}\) 的值。 (2)求 \(\angle BAC\) 的度數。"
        )
        parts = [num_part("dot", "(1) AB·AC", frac(dot(u, v))), num_part("angle", "(2) ∠BAC（度）", angle)]
        solution = f"AB={point(u)}，AC={point(v)}，AB·AC={frac(dot(u, v))}，∠BAC={angle}°。"
    elif key == "ex4":
        a, b, c12, s, t = pick(seed, key, [
            ((1, 2, 1), (1, 1, 2), (2, 1),  -4, -1),
            ((2, -1, 2), (1, 2, 2), (1, 3), 1, -1),
            ((3, 1, -1), (2, 2, 1), (1, 1), 4, -2),
            ((1, -2, 3), (2, 1, 2), (2, -1), 0, -1),
            ((2, 2, -1), (1, -1, 2), (3, 1), 8, 1),
            ((1, 3, 2), (2, 2, -1), (1, 2), -7, -2),
        ])
        require_nonzero(a, b)
        if a[2] == 0:
            raise ValueError("s is not uniquely determined")
        c = (c12[0], c12[1], Fraction(-(a[0] * c12[0] + a[1] * c12[1]), a[2]))
        actual_t = -dot(a, b) / norm2(b)
        if dot(a, c) != 0 or dot(add(a, scale(actual_t, b)), b) != 0:
            raise ValueError("perpendicular parameter variant failed")
        text = (
            f"設向量 {tex_vec(a, 'a')}，{tex_vec(b, 'b')}，"
            rf"\(\vec{{c}}=\left ( {{ {c12[0]},\ {c12[1]},\ s }} \right )\)。" + "\n"
            r"(1)已知 \(\vec{a}\bot \vec{c}\)，求實數s的值。" + "\n"
            r"(2)已知 \(\left ( { \vec{a}+t\vec{b} } \right )\bot \vec{b}\)，求實數t的值。"
        )
        parts = [num_part("s", "(1) s", frac(c[2])), num_part("t", "(2) t", frac(actual_t))]
        solution = f"a·c=0，得s={frac(c[2])}。(a+tb)·b=0，得t=-(a·b)/|b|²={frac(actual_t)}。"
    elif key == "pr4":
        first, second, a_rest, b_rest, axis = pick(seed, key, [
            (1, 4, (1, 1), (2, 0), "x"),
            (-1, 3, (2, 1), (-1, 1), "x"),
            (0, 6, (1, 2), (1, 1), "y"),
            (2, 5, (0, 1), (3, 1), "y"),
            (-3, 1, (1, 1), (1, -1), "z"),
            (1, 6, (2, 0), (1, 2), "z"),
        ])
        index = {"x": 0, "y": 1, "z": 2}[axis]
        other = [i for i in range(3) if i != index]
        a = [0, 0, 0]
        b = [0, 0, 0]
        # (t-first)(t-second) = t^2 - (A_axis + B_axis)t + A·B
        # (t-first)(t-second) = t^2 - (A_axis + B_axis)t + A·B.
        a[index] = first
        b[index] = second
        a[other[0]], a[other[1]] = a_rest
        b[other[0]], b[other[1]] = -a_rest[1], a_rest[0]
        target = first * second
        current = dot(a, b)
        # Adjust the last coordinate of B if needed is avoided by direct verification below.
        roots = []
        for t in range(-30, 31):
            point_c = [0, 0, 0]
            point_c[index] = t
            if dot(sub(a, point_c), sub(b, point_c)) == 0:
                roots.append(t)
        if sorted(roots) != sorted([first, second]) or len(set(roots)) != 2:
            raise ValueError(f"axis perpendicular variant does not have the intended roots: {roots}, {current}, {target}")
        solutions_points = []
        for root in sorted(roots):
            value = [0, 0, 0]
            value[index] = root
            if tuple(value) in (tuple(a), tuple(b)):
                raise ValueError("right-angle vertex coincides with an endpoint")
            solutions_points.append(tuple(value))
        text = (
            f"已知 {tex_point(a, 'A')}，{tex_point(b, 'B')} 為空間中兩點，且{axis}軸上一點C滿足 "
            r"\(\angle ACB=90{}^\circ\)，求C點的坐標。"
        )
        parts = vector_solutions(solutions_points, "C 點的坐標")
        solution = "設C在" + axis + "軸上，由CA·CB=0解得兩個相異解：" + "、".join(point(value) for value in solutions_points) + "。"
    elif key == "ex5":
        a, b = pick(seed, key, [
            ((2, 1, 2), (1, 2, 2)),
            ((3, 0, 4), (0, 3, 4)),
            ((1, 4, 8), (2, 2, 1)),
            ((-2, 3, 6), (1, 0, 2)),
            ((4, -2, 4), (2, 1, -2)),
            ((0, 6, 8), (3, 4, 0)),
            ((5, 1, -1), (1, 1, 1)),
        ])
        require_nonzero(b)
        value = projection(a, b)
        text = (
            f"已知 {tex_vec(a, 'a')}，{tex_vec(b, 'b')}，"
            r"求 \(\vec{a}\) 在 \(\vec{b}\) 上的正射影及正射影的長。"
        )
        parts = [vec_part("projection", "正射影", value), num_part("length", "正射影的長", length(value))]
        solution = f"正射影係數為(a·b)/|b|²={frac(dot(a, b) / norm2(b))}，正射影為{point(value)}，長度為{length(value)}。"
    elif key == "pr6":
        a, b = pick(seed, key, [
            ((1, 2, 2), (2, 2, 1)),
            ((4, 1, 3), (1, 2, 2)),
            ((2, -3, 6), (2, 1, 2)),
            ((-1, 4, 2), (1, -2, 2)),
            ((3, 3, 0), (1, 0, 2)),
            ((5, 2, 1), (2, 2, -1)),
        ])
        require_nonzero(b)
        u = projection(a, b)
        v = sub(a, u)
        if dot(v, b) != 0 or not parallel(u, b):
            raise ValueError("decomposition failed")
        text = (
            f"已知 {tex_vec(a, 'a')}，{tex_vec(b, 'b')}，且 "
            r"\(\vec{a}=\vec{u}\ +\vec{v}\)，其中 \(\vec{u}\parallel \vec{b},\ \vec{v}\bot \vec{b}\)，"
            r"求向量 \(\vec{u}\) 與 \(\vec{v}\)。"
        )
        parts = [vec_part("u", "向量 u", u), vec_part("v", "向量 v", v)]
        solution = f"u是a在b上的正射影，u={point(u)}。v=a-u={point(v)}，且v·b=0。"
    elif key in {"ex7", "pr7", "q5"}:
        coefficients, weights, values = pick(seed, key, [
            ((1, 2, 2), (1, 4, 4), (1, 1, 1)),
            ((2, 1, 2), (4, 1, 4), (1, 2, 1)),
            ((1, -1, 2), (1, 1, 4), (2, -2, 1)),
            ((3, -1, 1), (9, 1, 1), (1, -3, 3)),
            ((1, 1, 1), (1, 1, 1), (2, 2, 2)),
            ((2, -2, 1), (4, 4, 1), (1, -1, 2)),
            ((1, 4, 2), (1, 4, 1), (1, 1, 2)),
        ])
        if key == "pr7":
            coefficients, weights, values = pick(seed, key, [
                ((1, -1, 1), (1, 1, 1), (1, -1, 1)),
                ((1, 1, -1), (1, 1, 1), (2, 2, -2)),
                ((2, -1, 2), (1, 1, 1), (2, -1, 2)),
                ((1, 2, 2), (1, 1, 1), (1, 2, 2)),
                ((-1, 2, 1), (1, 1, 1), (-3, 6, 3)),
            ])
        total = dot(coefficients, values)
        minimum, point_values = _minimum_weighted(coefficients, weights, total)
        if dot(coefficients, point_values) != total:
            raise ValueError("Cauchy equality point mismatch")
        values = point_values
        text = (
            rf"已知實數 \(x,\ y,\ z\) 滿足 \({linear_expression(coefficients)}={frac(total)}\)，"
            rf"求 \({square_expression(weights)}\) 的最小值，"
            + ("並求此時" if key == "q5" else "及此時")
            + r" \(x,\ y,\ z\) 的值。"
        )
        parts = [
            num_part("minimum", "最小值", frac(minimum)),
            num_part("x", "此時 x", frac(values[0])),
            num_part("y", "此時 y", frac(values[1])),
            num_part("z", "此時 z", frac(values[2])),
        ]
        solution = (
            f"由柯西不等式，最小值為{frac(minimum)}。"
            f"等號成立時(x,y,z)={point(values)}。"
        )
    elif key in {"ex8", "pr8"}:
        roots, linear, values, radius = pick(seed, key, [
            ((1, 2, 3), (1, -2, 3), (1, Fraction(-1, 2), Fraction(1, 3)), 3),
            ((1, 2, 2), (1, 4, -4), (1, 1, -1), 3),
            ((1, 1, 2), (1, 1, 2), (1, 1, Fraction(1, 2)), 3),
            ((2, 1, 2), (2, -1, 2), (1, -2, 1), 6),
            ((1, 3, 1), (1, 3, -1), (1, Fraction(1, 3), -1), 3),
            ((1, 2, 1), (2, 2, 1), (2, Fraction(1, 2), 1), 6),
        ])
        weights = tuple(value * value for value in roots)
        # Keep the equality point and set the constraint to the value it attains there.
        values = tuple(Fraction(value) for value in values)
        radius = dot(weights, [value ** 2 for value in values])
        if dot(weights, [value ** 2 for value in values]) != radius:
            raise ValueError("quadratic constraint mismatch")
        linear_value = dot(linear, values)
        bound = abs(linear_value)
        maximum_point = tuple(values) if linear_value > 0 else tuple(-Fraction(value) for value in values)
        minimum_point = tuple(-Fraction(value) for value in maximum_point)
        if any(Fraction(linear[i]) != 0 and Fraction(linear[i]) / (weights[i] * Fraction(values[i])) == 0 for i in range(3)):
            raise ValueError("invalid equality")
        text = (
            rf"已知實數 \(x,\ y,\ z\) 滿足 \({square_expression(weights)}={radius}\)，"
            rf"求 \({linear_expression(linear)}\) 的最大值與最小值，及此時 \(x,\ y,\ z\) 的值。"
        )
        parts = [
            num_part("maximum", "最大值", frac(bound)),
            num_part("max_x", "最大值時 x", frac(maximum_point[0])),
            num_part("max_y", "最大值時 y", frac(maximum_point[1])),
            num_part("max_z", "最大值時 z", frac(maximum_point[2])),
            num_part("minimum", "最小值", frac(-bound)),
            num_part("min_x", "最小值時 x", frac(minimum_point[0])),
            num_part("min_y", "最小值時 y", frac(minimum_point[1])),
            num_part("min_z", "最小值時 z", frac(minimum_point[2])),
        ]
        solution = (
            f"由柯西不等式，{linear_expression(linear)}介於{frac(-bound)}與{frac(bound)}之間。"
            f"最大值{frac(bound)}在{point(maximum_point)}；最小值{frac(-bound)}在{point(minimum_point)}。"
        )
    elif key == "q6":
        center, linear, radius, shift_value = pick(seed, key, [
            ((1, -2, 0), (2, -3, 6), 49, 1),
            ((0, 1, -1), (3, 4, 0), 25, 2),
            ((-1, 0, 2), (2, 6, 3), 49, 3),
            ((2, 2, 1), (1, 2, 2), 9, 4),
            ((1, 1, 0), (6, 3, 2), 49, 5),
        ])
        norm = sum(Fraction(value) ** 2 for value in linear)
        length_of_linear = isqrt(int(norm))
        if length_of_linear * length_of_linear != norm or radius % length_of_linear:
            radius = length_of_linear * length_of_linear
        radius_length = isqrt(int(radius))
        if radius_length * radius_length != radius:
            raise ValueError("shifted constraint radius is not integral")
        scale_factor = Fraction(radius_length, length_of_linear)
        point_values = tuple(Fraction(center[i]) + scale_factor * Fraction(linear[i]) for i in range(3))
        constant = dot(linear, center)
        maximum = constant + radius_length * length_of_linear
        shifted = "+".join(
            rf"\left ( {{ {variable}{'-' if Fraction(value) >= 0 else '+'}{frac(abs(Fraction(value)))} }} \right ) ^ {{ 2 }}"
            if value != 0 else variable + "^2"
            for variable, value in zip(("x", "y", "z"), center)
        )
        text = (
            rf"已知實數 \(x,\ y,\ z\) 滿足 \({shifted}={radius}\)，"
            rf"求 \({linear_expression(linear)}\) 的最大值，並求此時 \(x,\ y,\ z\) 的值。"
        )
        parts = [
            num_part("maximum", "最大值", frac(maximum)),
            num_part("x", "此時 x", frac(point_values[0])),
            num_part("y", "此時 y", frac(point_values[1])),
            num_part("z", "此時 z", frac(point_values[2])),
        ]
        solution = f"最大值為{frac(maximum)}，此時(x,y,z)={point(point_values)}。"
    elif key == "ex10":
        a, b = pick(seed, key, [
            ((1, 0, 2), (0, 1, 1)),
            ((2, -1, 1), (1, 1, 0)),
            ((0, 2, 1), (3, 0, 1)),
            ((1, 2, 3), (2, 0, 1)),
            ((-1, 1, 2), (2, 1, -1)),
            ((3, 1, 0), (1, -2, 2)),
        ])
        require_nonparallel(a, b)
        ab = cross(a, b)
        text = (
            f"已知向量 {tex_vec(a, 'a')}，{tex_vec(b, 'b')}，"
            r"求 \(\vec{a}\ \times \vec{b}\) 與 \(\vec{b}\ \times \vec{a}\)。"
        )
        parts = [vec_part("ab", "a × b", ab), vec_part("ba", "b × a", scale(-1, ab))]
        solution = f"a×b={point(ab)}，交換順序後b×a={point(scale(-1, ab))}。"
    elif key in {"ex11", "pr11", "ex12", "pr12"}:
        triangle = key in {"ex12", "pr12"}
        if triangle:
            a0, u, v = pick(seed, key, [
                ((0, 0, 0), (1, 2, 2), (2, 1, 2)),
                ((1, 0, 1), (2, 2, 1), (1, -2, 2)),
                ((-1, 1, 0), (3, 0, 4), (0, 4, 3)),
                ((2, 1, -1), (1, 1, 0), (0, 1, 1)),
                ((0, 2, 1), (4, 0, 3), (3, 4, 0)),
                ((1, -1, 2), (2, 3, 6), (6, 2, 3)),
            ])
            b, c = add(a0, u), add(a0, v)
            require_nonparallel(u, v)
            area = norm2(cross(u, v)) / 4
            text = (
                f"已知空間中三點 {tex_point(a0, 'A')}，{tex_point(b, 'B')}，{tex_point(c, 'C')}，求△ABC的面積。"
            )
            parts = [num_part("area", "△ABC 的面積", radical(area))]
            solution = f"AB={point(u)}，AC={point(v)}，AB×AC={point(cross(u, v))}。三角形面積為{radical(area)}。"
        else:
            a, b = pick(seed, key, [
                ((1, 0, 1), (0, 1, 1)),
                ((2, 1, 0), (1, 2, 2)),
                ((1, 2, 2), (2, 2, 1)),
                ((3, 0, 4), (0, 4, 3)),
                ((1, -1, 2), (2, 1, 0)),
                ((2, 2, -1), (1, 0, 2)),
            ])
            require_nonparallel(a, b)
            area = norm2(cross(a, b))
            text = (
                f"已知向量 {tex_vec(a, 'a')}，{tex_vec(b, 'b')}，"
                r"求 \(\vec{a}\) 與 \(\vec{b}\) 所決定的平行四邊形面積。"
            )
            parts = [num_part("area", "平行四邊形面積", radical(area))]
            solution = f"a×b={point(cross(a, b))}，平行四邊形面積為{radical(area)}。"
    elif key in {"ex13", "q9"}:
        a, b, multiple = pick(seed, key, [
            ((1, 0, 0), (0, 1, 0), 3),
            ((2, 0, 0), (0, 0, 3), 2),
            ((1, 2, 2), (2, 1, 2), 1),
            ((0, 3, 4), (5, 0, 0), 1),
            ((1, 1, 0), (1, 0, 1), 2),
            ((3, 0, 1), (0, 2, -1), 1),
            ((2, -1, 0), (4, -1, -1), 2),
        ])
        require_nonparallel(a, b)
        product = cross(a, b)
        magnitude_square = norm2(product)
        size = radical(magnitude_square * multiple * multiple)
        normal = scale(multiple, product)
        text = (
            f"已知向量 " + r"\(\vec{n}\)" + f" 與 {tex_vec(a, 'a')}，{tex_vec(b, 'b')} 都垂直，且 "
            rf"\(\left | {{ \vec{{n}} }} \right |={size}\)，求 \(\vec{{n}}\)"
            + ("（兩解）。" if key == "q9" else "。")
        )
        parts = vector_solutions([normal, scale(-1, normal)], "向量 n")
        solution = f"a×b={point(product)}，長度{radical(magnitude_square)}。兩解為{point(normal)}與{point(scale(-1, normal))}。"
    elif key == "tf1":
        a, b = pick(seed, key, [
            ((1, 2, 3), (2, -1, 0)),
            ((2, 1, -1), (1, 1, 3)),
            ((1, 0, 2), (2, 3, 1)),
            ((3, -1, 2), (1, 1, -1)),
            ((0, 2, 1), (3, 1, -2)),
            ((1, 1, 1), (1, 1, -1)),
            ((2, -2, 1), (1, 2, 2)),
        ])
        require_nonzero(a, b)
        truth = "○" if dot(a, b) == 0 else "×"
        text = (
            "下列敘述對的打「○」，錯的打「×」。\n"
            f"向量 {tex_vec(a, 'a')} 與 {tex_vec(b, 'b')} 垂直。"
        )
        parts = [_part("truth", "○ 或 ×", truth, "true_false", choices=["○", "×"])]
        solution = f"a·b={frac(dot(a, b))}，" + ("兩向量垂直。" if truth == "○" else "兩向量不垂直。")
    elif key == "tf2":
        a, b, factor, claimed, projection_value = pick(seed, key, [
            ((3, 1, 2), (1, 1, 1), 2, 2, (1, 1, 1)),
            ((2, 0, 1), (1, 0, 1), 3, 1, (1, 0, 1)),
            ((1, 2, 0), (0, 1, 0), 2, 2, (0, 2, 0)),
            ((1, 1, 2), (1, 1, 0), 3, 3, (1, 1, 0)),
            ((4, 2, 2), (2, 1, 1), -1, -1, (4, 2, 2)),
            ((0, 3, 3), (0, 1, 1), 2, 1, (0, 3, 3)),
            ((2, 2, 0), (1, 1, 0), -2, 1, (2, 2, 0)),
        ])
        require_nonzero(b)
        actual = projection(a, b)
        scaled = projection(a, scale(factor, b))
        claimed_vector = scale(claimed, actual)
        truth = "○" if tuple(scaled) == tuple(claimed_vector) else "×"
        direction = linear_term(factor, r"\vec{b}")
        text = (
            "下列敘述對的打「○」，錯的打「×」。\n"
            r"若 \(\vec{a}\) 在 \(\vec{b}\) 上的正射影為 \(" + point(actual)
            + r"\)，則 \(\vec{a}\) 在 \(" + direction
            + r"\) 上的正射影為 \(" + point(claimed_vector) + r"\)。"
        )
        parts = [_part("truth", "○ 或 ×", truth, "true_false", choices=["○", "×"])]
        solution = f"a在{factor}b上的正射影實際為{point(scaled)}，敘述所稱的向量為{point(claimed_vector)}。"
    elif key == "tf3":
        la, lb, angle, claimed = pick(seed, key, [
            (2, 3, 30, "3"),
            (2, 4, 30, "4"),
            (4, 3, 90, "12"),
            (2, 2, 90, "2"),
            (6, 2, 150, "6"),
            (3, 4, 0, "0"),
            (5, 2, 180, "10"),
            (2, 3, 60, "3"),
        ])
        sine = {0: Fraction(0), 30: None, 60: None, 90: Fraction(1), 150: None, 180: Fraction(0)}[angle]
        if sine is None:
            actual_square = Fraction(la * la * lb * lb, 4) * (1 if angle in {30, 150} else 3)
        else:
            actual_square = Fraction(la * lb) ** 2 * sine ** 2
        actual = radical(actual_square)
        from .checkers import check_number
        truth = "○" if check_number(claimed, actual) else "×"
        text = (
            "下列敘述對的打「○」，錯的打「×」。\n"
            rf"若 \(\left | {{ \vec{{a}} }} \right |={la},\ \left | {{ \vec{{b}} }} \right |={lb}\)，"
            rf"且 \(\vec{{a}},\ \vec{{b}}\) 的夾角為{angle}°，則 \(\left | {{ \vec{{a}}\ \times \vec{{b}} }} \right |={claimed}\)。"
        )
        parts = [_part("truth", "○ 或 ×", truth, "true_false", choices=["○", "×"])]
        solution = f"|a×b|=|a||b|sin{angle}°={'0' if actual_square == 0 else actual}。"
    elif key == "tf4":
        left, right, relation = pick(seed, key, [
            ((1, 2, 2), (2, 4, 4), ">"),
            ((1, 2, 3), (3, 2, 1), ">"),
            ((2, 2, 1), (1, 1, 2), ">"),
            ((1, 1, 1), (2, 2, 2), ">"),
            ((3, 1, 2), (1, 3, 2), ">="),
            ((2, 4, 4), (1, 2, 2), ">="),
            ((1, 0, 2), (2, 1, 1), ">"),
        ])
        lhs = sum(value * value for value in left) * sum(value * value for value in right)
        rhs = dot(left, right) ** 2
        if relation == ">":
            truth = "○" if lhs > rhs else "×"
        else:
            truth = "○" if lhs >= rhs else "×"
        left_text = "+".join(f"{value}^{{2}}" for value in left)
        right_text = "+".join(f"{value}^{{2}}" for value in right)
        product_text = "+".join(str(x * y) for x, y in zip(left, right))
        text = (
            "下列敘述對的打「○」，錯的打「×」。\n"
            r"\(\left ( { " + left_text + r" } \right )\left ( { " + right_text + r" } \right )"
            + relation.replace(">=", r"\ge")
            + r"\left ( { " + product_text + r" } \right ) ^ { 2 }\)。"
        )
        parts = [_part("truth", "○ 或 ×", truth, "true_false", choices=["○", "×"])]
        solution = f"左側為{lhs}，右側為{rhs}。" + ("敘述成立。" if truth == "○" else "敘述不成立。")
    elif key == "tf5":
        a, b, combination, target = pick(seed, key, [
            ((1, 2, 3), (2, 0, 1), (1, 1), "a+b"),
            ((2, -1, 1), (1, 1, 2), (2, -1), "2a-b"),
            ((0, 1, 2), (3, 1, 0), (1, -2), "a-2b"),
            ((1, 0, 1), (2, 2, 2), (1, 1), "a+b"),
            ((3, 1, -1), (1, 2, 1), (-1, 2), "-a+2b"),
            ((2, 1, 3), (-1, 2, 1), (1, 1), "a+b"),
        ])
        require_nonparallel(a, b)
        product = cross(a, b)
        vector = add(scale(combination[0], a), scale(combination[1], b))
        require_nonzero(product, vector)
        truth = "○" if dot(product, vector) == 0 else "×"
        text = (
            "下列敘述對的打「○」，錯的打「×」。\n"
            f"若 {tex_vec(a, 'a')}，{tex_vec(b, 'b')}，則 "
            r"\(\left ( { \vec{a}\ \times \vec{b} } \right )\bot \left ( { "
            + linear_expression(combination, (r"\vec{a}", r"\vec{b}"))
            + r" } \right )\)。"
        )
        parts = [_part("truth", "○ 或 ×", truth, "true_false", choices=["○", "×"])]
        solution = f"(a×b)·({target})={frac(dot(product, vector))}。"
    elif key == "q1":
        a, b = pick(seed, key, [
            ((1, 1, 0), (0, 1, -1)),
            ((1, 0, 1), (1, -1, 0)),
            ((1, -2, -1), (0, -3, -3)),
            ((1, 1, 0), (1, 2, 0)),
            ((1, 0, 0), (2, 1, 1)),
            ((1, 1, 0), (2, 0, 0)),
            ((0, 1, 0), (1, 1, 0)),
        ])
        value = sub(scale(2, a), b)
        require_nonzero(a, value)
        angle = exact_angle(a, value)
        text = (
            f"已知 {tex_vec(a, 'a')}，{tex_vec(b, 'b')}。\n"
            r"(1)	求向量 \(2\vec{a}\ -\vec{b}\)。" + "\n"
            r"(2)	求向量 \(\vec{a}\) 與 \(2\vec{a}\ -\vec{b}\) 的內積。" + "\n"
            r"(3)	求向量 \(\vec{a}\) 與 \(2\vec{a}\ -\vec{b}\) 的夾角。"
        )
        parts = [
            vec_part("v", "(1) 2a-b", value),
            num_part("dot", "(2) 內積", frac(dot(a, value))),
            num_part("angle", "(3) 夾角（度）", angle),
        ]
        solution = f"2a-b={point(value)}，內積為{frac(dot(a, value))}，夾角為{angle}°。"
    elif key == "q3":
        p, v = pick(seed, key, [
            ((Fraction(2, 7), Fraction(3, 7), Fraction(6, 7)), (-3, 0, 1)),
            ((Fraction(3, 7), Fraction(6, 7), Fraction(2, 7)), (2, -1, 0)),
            ((Fraction(6, 7), Fraction(2, 7), Fraction(3, 7)), (1, 0, -2)),
            ((Fraction(1, 3), Fraction(2, 3), Fraction(2, 3)), (2, -1, 0)),
            ((Fraction(2, 3), Fraction(2, 3), Fraction(1, 3)), (1, -1, 0)),
            ((Fraction(2, 3), Fraction(1, 3), Fraction(2, 3)), (-1, 0, 1)),
        ])
        if norm2(p) != 1 or dot(p, v) != 0 or any(value <= 0 for value in p):
            raise ValueError("unit point variant failed")
        text = (
            r"坐標空間中 \(O\) 為原點，點 \(P\) 在第一卦限且 \({\overline{ OP }} =1\)。"
            rf"已知 \(P\) 點到 \(xy\) 平面的距離為 \({frac(p[2])}\)，且 \(\overrightarrow{{OP}}\) 與 "
            rf"{tex_vec(v, 'v')} 垂直，求 \(P\) 點的坐標。"
        )
        parts = [vec_part("P", "P 點的坐標", p)]
        solution = f"由距離、垂直與單位長條件，並取第一卦限，P={point(p)}。"
    elif key == "q4":
        origin, ab, ac = pick(seed, key, [
            ((0, 1, 0), (2, 4, 4), (1, 2, 2)),
            ((1, 1, 1), (3, 6, 0), (1, 2, 0)),
            ((-1, 0, 2), (4, 0, 3), (0, 0, 1)),
            ((2, -1, 0), (1, 2, 2), (2, 1, 2)),
            ((0, 0, 1), (6, 3, 6), (2, 1, 2)),
            ((1, 2, -1), (2, -2, 1), (1, 0, 0)),
        ])
        b, c = add(origin, ab), add(origin, ac)
        require_nonzero(ac)
        value = projection(ab, ac)
        text = (
            f"已知 {tex_point(origin, 'A')}，{tex_point(b, 'B')}，{tex_point(c, 'C')} 為空間中三點，"
            r"求 \(\overrightarrow{AB}\) 在 \(\overrightarrow{AC}\) 上的正射影及正射影的長。"
        )
        parts = [vec_part("projection", "正射影", value), num_part("length", "正射影的長", length(value))]
        solution = f"AB={point(ab)}，AC={point(ac)}。正射影為{point(value)}，長度為{length(value)}。"
    elif key == "q7":
        a, b = pick(seed, key, [
            ((1, 0, 1), (1, 1, 0)),
            ((0, 2, 1), (1, 0, 2)),
            ((2, 1, 2), (1, 2, 0)),
            ((1, -1, 0), (0, 1, 1)),
            ((3, 0, 0), (0, 1, 0)),
            ((1, 2, -1), (2, 0, 1)),
        ])
        require_nonparallel(a, b)
        product = cross(a, b)
        text = (
            f"已知向量 {tex_vec(a, 'a')}，{tex_vec(b, 'b')}。\n"
            r"(1)	求 \(\vec{a}\ \times \vec{b}\) 與 \(\vec{b}\ \times \vec{a}\)。" + "\n"
            r"(2)	求由 \(\vec{a}\) 與 \(\vec{b}\) 所決定的平行四邊形面積。"
        )
        parts = [
            vec_part("ab", "(1) a × b", product),
            vec_part("ba", "(1) b × a", scale(-1, product)),
            num_part("area", "(2) 平行四邊形面積", length(product)),
        ]
        solution = f"a×b={point(product)}，b×a={point(scale(-1, product))}，面積為{length(product)}。"
    elif key == "q8":
        shift, factor = pick(seed, key, [
            ((0, 0, 0), 1),
            ((1, 2, -1), 1),
            ((-2, 1, 3), 1),
            ((0, -1, 2), 2),
            ((3, 0, -2), 1),
            ((1, 1, 1), 2),
            ((-1, -2, 0), 3),
        ])
        base_a, base_b, base_c = (-1, -2, -3), (5, -2, 3), (1, 0, 0)
        a = add(scale(factor, base_a), shift)
        b = add(scale(factor, base_b), shift)
        cxy = add(scale(factor, base_c), shift)[:2]
        area = 9 * factor * factor
        k_shift = shift[2]
        roots = (-2 * factor + k_shift, k_shift)
        found = []
        for k in range(-20, 21):
            c = (cxy[0], cxy[1], k)
            ab, ac = sub(b, a), sub(c, a)
            if norm2(cross(ab, ac)) == 4 * area * area:
                found.append(k)
        if len(found) != 2:
            raise ValueError(f"triangle parameter must have two distinct roots: {found}")
        roots = found
        text = (
            f"已知 {tex_point(a, 'A')}，{tex_point(b, 'B')}，"
            rf"\(C\left ( {{ {cxy[0]},\ {cxy[1]},\ k }} \right )\) 為空間中三點，且△ABC的面積為{area}，求k的值。"
        )
        parts = scalar_solutions(sorted(roots), "k")
        solution = "面積條件得到兩個相異的k：" + "、".join(str(value) for value in sorted(roots)) + "。"
    elif key == "q11":
        la, lb, product = pick(seed, key, [
            (5, 5, 7), (5, 4, 12), (10, 5, 14), (13, 5, 25),
            (10, 10, 28), (5, 13, 33), (17, 5, 13), (10, 13, 50),
        ])
        square = la * la * lb * lb - product * product
        if square <= 0 or abs(product) >= la * lb:
            raise ValueError("degenerate cross product length")
        text = (
            rf"已知 \(\left | {{ \vec{{a}} }} \right |={la},\ \left | {{ \vec{{b}} }} \right |={lb}\)，"
            rf"且 \(\vec{{a}}\ ．\ \vec{{b}}={product}\)，求 \(\left | {{ \vec{{a}}\ \times \vec{{b}} }} \right |\) 的值。"
        )
        parts = [num_part("length", "|a × b|", radical(square))]
        solution = f"|a×b|²={la}²×{lb}²-{product}²={square}，|a×b|={radical(square)}。"
    elif key == "q12":
        a, b, x0, x1, y0, y1 = pick(seed, key, [
            ((1, 0, 0), (0, 1, 0), 0, 2, -1, 2),
            ((1, 2, 2), (2, 1, 2), -1, 1, 0, 3),
            ((2, 0, 1), (0, 2, 1), 0, 1, 1, 3),
            ((3, 4, 0), (0, 0, 2), -2, 0, 0, 1),
            ((1, 1, 0), (0, 1, 1), 0, 3, -1, 1),
            ((4, 5, -1), (2, 0, -3), 0, 2, -1, 1),
        ])
        require_nonparallel(a, b)
        area = norm2(cross(a, b)) * (x1 - x0) ** 2 * (y1 - y0) ** 2
        text = (
            f"設 {tex_vec(a, 'OA').replace(chr(92) + 'vec{OA}', chr(92) + 'overrightarrow{OA}')}，"
            f"{tex_vec(b, 'OB').replace(chr(92) + 'vec{OB}', chr(92) + 'overrightarrow{OB}')} 為空間中二向量。"
            r"已知 \(\overrightarrow{OP}=x\overrightarrow{OA}\ +y\overrightarrow{OB}\)，"
            rf"其中 \({x0}\le x\le {x1},\ {y0}\le y\le {y1}\)，求所有P點所形成區域的面積。"
        )
        parts = [num_part("area", "區域面積", radical(area))]
        solution = (
            f"|OA×OB|={length(cross(a, b))}，參數範圍寬度為{x1 - x0}與{y1 - y0}，"
            f"區域面積為{radical(area)}。"
        )
    else:
        raise ValueError(f"no variant for {key}")
    return text, parts, solution, reference


HINTS = {
    "ex1": ["把兩個向量的對應分量相乘後相加。", "分別計算兩個向量的長度。", "用內積除以兩個長度的乘積，判斷夾角。"],
    "pr1": ["用終點坐標減起點坐標，分別求AB與AC。", "把對應分量相乘後相加，得到內積。", "由內積與兩個向量的長度求夾角。"],
    "ex2": ["由圖確認P是兩條對角線的交點。", "寫出由P指向G與由P指向C的向量。", "用這兩個向量的內積與長度求餘弦值，再求角度。"],
    "pr2": ["由圖確認BC是哪一條線段。", "寫出由B指向A與由B指向C的向量。", "計算內積並除以兩個長度的乘積。"],
    "ex3": ["依圖找出P、Q、M的位置。", "寫出PQ與PM。", "計算這兩個向量的內積，判斷夾角。"],
    "pr3": ["依圖找出A、B與底面中心M。", "寫出由B指向A與由B指向M的向量。", "用內積公式求這兩個向量的夾角。"],
    "ex4": ["兩向量垂直時，它們的內積為0。", "第一小題把含s的內積設為0。", "第二小題把a加t倍的b與b的內積設為0。"],
    "pr4": ["C在指定的坐標軸上，另外兩個坐標為0。", "直角條件表示CA與CB的內積為0。", "解所得的二次方程式，保留所有相異的解。"],
    "ex5": ["正射影的係數是兩向量內積除以方向向量長度的平方。", "把係數乘上方向向量。", "由正射影向量的分量平方和求長度。"],
    "pr5": ["AD是AB在AC上的正射影。", "用正射影公式求AD，再求它的長度。", "D的坐標等於A的坐標加上向量AD。"],
    "ex6": ["與b平行的分量是a在b上的正射影。", "用正射影公式求平行分量。", "用a減去平行分量，得到垂直分量。"],
    "pr6": ["u與b平行，可由a在b上的正射影求得。", "計算正射影的係數並乘上b。", "v等於a減u，並檢查v與b的內積。"],
    "ex7": ["把平方和中的係數配成平方項。", "對平方項與線性條件的係數使用柯西不等式。", "由等號成立的比例條件求此時的變數值。"],
    "pr7": ["線性條件的係數平方和決定下界。", "用柯西不等式比較平方和與線性條件的平方。", "等號成立時，各變數與線性條件的係數成比例。"],
    "ex8": ["把已知的平方和與線性式的係數配成柯西不等式的兩組數。", "線性式的平方有上界，因此同時得到最大值與最小值。", "分別由等號成立的兩個比例求對應的變數值。"],
    "pr8": ["將平方和的係數寫成平方。", "用柯西不等式求線性式平方的上界。", "最大值與最小值對應方向相反的兩組變數。"],
    "ex9": ["由圖觀察三個小三角形的腰長與大三角形腰長的關係。", "把底漆費用寫成加權平方和。", "用柯西不等式求最小值，並檢查等號成立的條件。"],
    "pr9": ["三段繩長的和等於題目給的總長。", "每個正方形的面積由該段繩長決定。", "用柯西不等式求面積總和的最小值與等分方式。"],
    "ex10": ["依外積定義計算三個分量。", "交換兩個向量的順序。", "比較兩個結果的方向。"],
    "pr10": ["依外積的分量定義展開。", "分別代入i、j的分量。", "把計算過程寫在手寫區，並與k比較。"],
    "ex11": ["先計算兩個向量的外積。", "平行四邊形面積等於外積的長度。", "由外積分量的平方和開根號。"],
    "pr11": ["計算a與b的外積。", "外積的長度就是平行四邊形面積。", "化簡所得的根式。"],
    "ex12": ["由三點求出AB與AC。", "計算AB與AC的外積長度。", "三角形面積是這個平行四邊形面積的一半。"],
    "pr12": ["用終點減起點求AB與AC。", "求兩個向量的外積。", "取外積長度的一半作為三角形面積。"],
    "ex13": ["a與b的外積同時垂直於這兩個向量。", "計算外積及其長度。", "依指定長度調整倍數，並考慮方向相反的向量。"],
    "pr13": ["由圖確認ABFE是正方形，AE垂直AB與AD。", "計算AB與AD的外積，決定AE的方向。", "依正方形的邊長調整長度，再用z的符號選出答案。"],
    "tf1": ["計算兩個向量的內積。", "內積為0時，兩個非零向量垂直。", "比較計算結果與敘述。"],
    "tf2": ["正射影公式中的方向向量若乘上非零倍數，係數會如何改變？", "分別看倍數的大小與正負。", "比較實際的正射影與敘述所寫的向量。"],
    "tf3": ["外積的長度等於兩個長度的乘積再乘上夾角的正弦值。", "代入題目的長度與夾角。", "比較計算結果與敘述中的數值。"],
    "tf4": ["分別計算不等式兩側。", "柯西不等式的等號在兩組數成比例時成立。", "判斷兩組數是否成比例，再比較敘述中的不等號。"],
    "tf5": ["外積同時垂直於原來的兩個向量。", "計算外積與題目中線性組合的內積。", "內積為0時兩個向量垂直。"],
    "q1": ["先計算2a減b的各分量。", "求a與所得向量的內積。", "用內積與兩個長度求夾角。"],
    "q2": ["由圖確認M所在的邊與中點位置。", "寫出由B指向A與由B指向M的向量。", "用內積除以兩個長度的乘積。"],
    "q3": ["P到xy平面的距離決定z坐標。", "利用OP與給定向量垂直。", "利用OP長度為1，並選擇第一卦限的解。"],
    "q4": ["由三點求AB與AC。", "用正射影公式求AB在AC上的正射影。", "計算正射影向量的長度。"],
    "q5": ["把平方和的係數配成平方項。", "用柯西不等式求下界。", "由等號成立條件求變數值。"],
    "q6": ["把線性式改寫成以已知平方和的中心為基準。", "用柯西不等式求上界。", "由等號成立條件求此時的點。"],
    "q7": ["依外積定義求a×b。", "交換順序得到b×a。", "平行四邊形面積等於外積的長度。"],
    "q8": ["由三點求AB與AC。", "三角形面積是AB與AC外積長度的一半。", "解面積條件所得的方程式，列出所有的k。"],
    "q9": ["計算a與b的外積。", "外積與所求的n平行。", "依長度調整倍數，並列出方向相反的兩解。"],
    "q10": ["由圖與邊長、比例找出A、B、D的坐標。", "用終點減起點求AB與AD。", "用兩個向量的內積與長度求餘弦值。"],
    "q11": ["外積長度的平方等於兩個長度平方的乘積減去內積的平方。", "代入已知的長度與內積。", "開根號得到外積的長度。"],
    "q12": ["求OA與OB決定的平行四邊形面積。", "分別求x與y的範圍寬度。", "區域面積是平行四邊形面積乘上兩個寬度。"],
    "q13": ["OC同時垂直於OA與OB。", "用OA與OB的外積決定方向。", "依正立方體邊長調整長度，並依z>0選擇方向。"],
    "q14": ["把三角形面積分成以三邊為底的三個小三角形。", "由面積和求第一小題的線性組合。", "用柯西不等式求平方和的最小值。"],
}


def _display(parts):
    if not parts:
        return "證明題，保留手寫與解答參考，不自動評分"
    grouped = {}
    values = []
    for part in parts:
        if part.get("unordered_group"):
            grouped.setdefault(part["unordered_group"], []).append(str(part["answer"]))
        else:
            values.append(f"{part['label']}：{part['answer']}")
    for items in grouped.values():
        values.append(" 或 ".join(items))
    return "；".join(values)


def build(key, seed, *, reviewed_source, figure_loader):
    if key not in ORDER:
        raise ValueError("unknown Math4A unit 3 source")
    if reviewed_source.get("local_key", key) != key or reviewed_source.get("source_section") != "3.空間向量的運算":
        raise ValueError("Math4A unit 3 source identity changed")
    seed = 0 if seed is None else int(seed)
    if seed < 0:
        raise ValueError("seed must be nonnegative")
    original = seed == 0 or key in FIXED_ORIGINAL
    if original:
        text, parts, solution, reference = _original(key, reviewed_source)
    else:
        text, parts, solution, reference = _variant(key, seed)
    if key == "pr10":
        text += "\n本題為證明題，請在手寫區寫出證明；證明不自動評分，可參考查閱解答參考。"

    media = []
    for index, image in enumerate(reviewed_source.get("images") or [], 1):
        raw = figure_loader(image["file"], image["sha256"])
        if sha256(raw).hexdigest() != image["sha256"]:
            raise ValueError("Math4A unit 3 figure hash changed")
        media.append({"url": _png_url(raw), "alt": f"教材原圖 {index}", "origin": "reviewed_source",
                      "sha256": image["sha256"]})
    if media and key not in FIGURE_ORIGINALS:
        raise ValueError("Math4A unit 3 figure attached to an unexpected source")
    if not original and media:
        raise ValueError("Math4A unit 3 original figure cannot accompany changed conditions")
    answer = {part["key"]: part["answer"] for part in parts}
    graded = key not in SELF_STUDY
    contract = {
        "answer_type": "multi_part",
        "parts": parts,
        "checker": "math4a_u03_source_contract",
        "checker_key": "math4a_u03_source_contract",
        "submission": "per_question",
    }
    if len(parts) == 1 and parts[0]["checker"] in {"true_false", "yes_no"}:
        contract["answer_type"] = "single_choice"
        contract["choices"] = parts[0]["choices"]
    if not graded:
        contract["answer_type"] = "drawing"
    assessment = key in WORKSHEET
    question = {
        "candidate_source_key": key,
        "source_label": reviewed_source["source_label"],
        "skill_id": reviewed_source["skill_id"],
        "question_text": text,
        "answer": answer,
        "display_answer": _display(parts),
        "answer_contract": contract,
        "answer_type": contract["answer_type"],
        "presentation_mode": contract["answer_type"],
        "parameters": {"original": original, "seed": seed},
        "fixed_original": key in FIXED_ORIGINAL,
        "original_retention_reason": FIXED_ORIGINAL_REASON.get(key),
        "variation_available": key not in FIXED_ORIGINAL,
        "generator_mode": "original_fallback" if key in FIXED_ORIGINAL else "generated",
        "reference_solution": solution,
        "reference_parts": reference,
        "tutor_hints": list(HINTS[key]),
        "handwriting_hints": list(HINTS[key]),
        "handwriting_allowed": True,
        "graded": graded,
        "auto_graded": graded,
        "records_skill_mastery": not assessment and graded,
        "assessment_total_score": False if assessment else None,
        "figure_media": media,
        "source_section": reviewed_source["source_section"],
        "boundary_notes": dict(BOUNDARY_NOTES),
    }
    if not graded:
        question.update(
            check_mode="ungraded_self_study", answer_input_type="handwriting", practice_stage="self_study",
            proof_reference=solution,
            ungraded_explanation="本題為證明題，保留原題與解答參考，請在手寫區作答，不自動評分。",
        )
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
