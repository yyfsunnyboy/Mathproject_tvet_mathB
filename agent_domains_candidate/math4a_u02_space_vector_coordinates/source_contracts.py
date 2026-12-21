"""Reviewed Math4A unit 2 questions, variants, answers and tutor hints."""
from __future__ import annotations

from base64 import b64encode
from fractions import Fraction
from hashlib import sha256
from math import gcd, isqrt

from . import figures

ORDER = [
    "ex1", "pr1", "ex2", "pr2", "ex3", "pr3", "ex4", "pr4", "pr5", "ex5", "pr6",
    "ex6", "pr7", "ex7", "pr8", "ex8", "pr9", "ex9", "pr10", "ex10", "pr11",
    "tf1", "tf2", "tf3", "tf4", "tf5",
    "q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8", "q9",
    "q10", "q11", "q12", "q13", "q14",
]
WORKSHEET = ORDER[21:]
# Example 9 asks the student to draw parameter regions. The reviewed drawing is
# a reference and cannot be replaced by a generated written answer.
FIXED_ORIGINAL = {"ex9"}
FIXED_ORIGINAL_REASON = {
    "ex9": "徒手作圖題：三個參數範圍的區域須由學生作圖，保留經核對的教材原題作為作圖參考，不自動評分，也不宣稱可重出。",
}
SELF_STUDY = {"ex9"}

OPERATIONS = {
    "ex1": "m4a_u02_cuboid_vertex_coordinates",
    "pr1": "m4a_u02_cuboid_vertex_coordinates",
    "ex2": "m4a_u02_cube_distance_and_vertex",
    "pr2": "m4a_u02_triangle_sides_and_classification",
    "ex3": "m4a_u02_equidistant_point_on_axis",
    "pr3": "m4a_u02_equilateral_triangle_coordinates",
    "ex4": "m4a_u02_triangle_median_length",
    "pr4": "m4a_u02_parallelogram_diagonal_midpoint",
    "pr5": "m4a_u02_position_vectors_from_cuboid",
    "ex5": "m4a_u02_parallelogram_vector_fourth_vertex",
    "pr6": "m4a_u02_vector_length_and_endpoint",
    "ex6": "m4a_u02_three_vector_linear_operation_and_length",
    "pr7": "m4a_u02_two_vector_linear_operation_and_length",
    "ex7": "m4a_u02_three_point_collinearity",
    "pr8": "m4a_u02_collinear_unknown_components",
    "ex8": "m4a_u02_plane_combination_with_unknown_coordinate",
    "pr9": "m4a_u02_plane_combination_coefficients",
    "ex9": "m4a_u02_linear_combination_region_drawing",
    "pr10": "m4a_u02_linear_combination_area_ratio",
    "ex10": "m4a_u02_extension_by_distance_multiple",
    "pr11": "m4a_u02_midpoint_and_triangle_centroid",
    "tf1": "m4a_u02_assessment_projection_on_z_axis",
    "tf2": "m4a_u02_assessment_projection_on_yz_plane",
    "tf3": "m4a_u02_assessment_vector_coordinate_statement",
    "tf4": "m4a_u02_assessment_parallel_vector_statement",
    "tf5": "m4a_u02_assessment_parameter_figure_statement",
    "q1": "m4a_u02_assessment_cuboid_vertices_from_edges",
    "q2": "m4a_u02_assessment_distance_to_axis_projection",
    "q3": "m4a_u02_assessment_axis_point_distance_multiple",
    "q4": "m4a_u02_assessment_vector_from_given_length",
    "q5": "m4a_u02_assessment_vector_combination_length",
    "q6": "m4a_u02_assessment_collinear_point_on_coordinate_plane",
    "q7": "m4a_u02_assessment_parameter_region_area",
    "q8": "m4a_u02_assessment_internal_external_division",
    "q9": "m4a_u02_assessment_triangle_centroid",
    "q10": "m4a_u02_assessment_opposite_vector_with_length",
    "q11": "m4a_u02_assessment_cuboid_diagonal_division",
    "q12": "m4a_u02_assessment_angle_bisector_combination",
    "q13": "m4a_u02_assessment_cuboid_face_center_combination",
    "q14": "m4a_u02_assessment_ray_intersection_with_xy_plane",
}

STAGES = {
    **{key: "basic" for key in ("ex1", "pr1", "ex2", "ex3", "ex4", "ex5", "pr6", "pr7", "pr9", "ex10", "pr11")},
    **{key: "advanced" for key in ("pr2", "pr3", "pr4", "pr5", "ex6", "ex7", "pr8", "ex8", "pr10")},
    "ex9": "self_study",
    **{key: "assessment" for key in WORKSHEET},
}

BOUNDARY_NOTES = {
    "zero_vector": (
        "零向量的長度為0，沒有方向。進階題10要求與給定向量方向相反，因此變題只使用非零向量；"
        "隨堂練習10與例題9的條件明定兩個不平行的非零向量，線性組合的區域才有正面積。"
        "零向量與任何向量的分量成比例，判斷平行時不把零向量當成有方向的平行向量。"
    ),
    "collinear": (
        "例題7、隨堂練習8、基礎題6以兩向量是否為倍數判斷三點共線。"
        "例題7的變題同時包含共線與不共線；隨堂練習8若已知兩點重合，直線不唯一，變題排除重合。"
        "基礎題6若直線與xz平面平行且不相交，交點不存在，變題要求直線在y方向的分量不為0。"
    ),
    "nonexistent": (
        "基礎題3與基礎題4在距離平方小於已知分量平方和時沒有實數解；變題只產生兩個相異實數解，"
        "並以邊界檢查確認距離條件可達成。進階題14若光束與xy平面平行，交點不存在；"
        "變題要求光束方向的z分量不為0，且交點位於由A朝B的射線上。"
        "例題8與隨堂練習9要求兩個基底向量不平行，否則係數不唯一或不存在。"
    ),
}


def frac(value):
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    sign = "-" if value < 0 else ""
    return rf"{sign}\frac{{{abs(value.numerator)}}}{{{value.denominator}}}"


def radical(square):
    square = Fraction(square)
    if square < 0:
        raise ValueError("negative length")
    numerator, denominator = square.numerator, square.denominator
    inside = numerator * denominator
    outside_num = 1
    factor = 2
    while factor * factor <= inside:
        while inside % (factor * factor) == 0:
            inside //= factor * factor
            outside_num *= factor
        factor += 1
    outside = Fraction(outside_num, denominator)
    if inside == 1:
        return frac(outside)
    root = rf"\sqrt{{{inside}}}"
    if outside == 1:
        return root
    if outside.denominator == 1:
        return f"{outside.numerator}{root}"
    sign = "-" if outside < 0 else ""
    return rf"{sign}\frac{{{abs(outside.numerator)}{root}}}{{{outside.denominator}}}"


def point(values):
    return "(" + ", ".join(frac(value) for value in values) + ")"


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
    return sum(Fraction(x) * Fraction(y) for x, y in zip(a, b))


def norm2(a):
    return dot(a, a)


def cross(a, b):
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def parallel(a, b):
    return all(value == 0 for value in cross(a, b))


def length(a):
    return radical(norm2(a))


def pick(seed, key, options):
    offset = sum(ord(char) for char in key)
    return options[(int(seed) + offset) % len(options)]


def _part(key, label, answer, checker, **extra):
    return {"key": key, "label": label, "answer": answer, "checker": checker, "scored": True, **extra}


def vec_part(key, label, values, dimension=3):
    return _part(key, label, point(values), "vector", dimension=dimension)


def num_part(key, label, value):
    return _part(key, label, str(value), "number")


def solutions(values, label, dimension=3):
    values = tuple(tuple(value) for value in values)
    if len(values) != 2 or len(set(values)) != 2:
        raise ValueError("Expected exactly two distinct coordinate solutions")
    return [
        _part(f"solution{index}", f"{label}（第{index}個解）", point(value), "vector",
              dimension=dimension, unordered_group="solutions")
        for index, value in enumerate(values, 1)
    ]


def _png_url(raw):
    return "data:image/png;base64," + b64encode(raw).decode("ascii")


E1_LABELS = {"O": "O", "X": "A", "Y": "B", "Z": "C", "XY": "Q", "YZ": "S", "XZ": "R", "XYZ": "P"}
S1_LABELS = {"O": "O", "X": "A", "Y": "B", "Z": "C", "XY": "D", "YZ": "F", "XZ": "E", "XYZ": "G"}
S5_LABELS = {"O": "O", "X": "A", "Y": "B", "Z": "C", "XY": "Q", "YZ": "S", "XZ": "R", "XYZ": "P"}
Q1_LABELS = {"X": "O", "O": "A", "Y": "B", "XY": "C", "XZ": "D", "Z": "E", "YZ": "F", "XYZ": "G"}
Q11_LABELS = {"O": "O", "Z": "A", "XY": "B", "XYZ": "P"}
Q13_LABELS = {"O": "A", "X": "B", "Y": "D", "XY": "C", "Z": "E", "XZ": "F", "YZ": "H", "XYZ": "G"}


def _original(key, source):
    text = source["problem_text"]
    figure = None
    reference = []
    solution = source.get("detailed_solution") or ""
    if key == "ex1":
        parts = [vec_part(name, f"{name} 的坐標", value) for name, value in (
            ("A", (2, 0, 0)), ("B", (0, 3, 0)), ("C", (0, 0, 4)),
            ("Q", (2, 3, 0)), ("S", (0, 3, 4)), ("R", (2, 0, 4)))]
    elif key == "pr1":
        parts = [vec_part(name, f"{name} 的坐標", value) for name, value in (
            ("A", (3, 0, 0)), ("B", (0, -4, 0)), ("C", (0, 0, 2)),
            ("E", (3, 0, 2)), ("G", (3, -4, 2)))]
        solution = "由D(3,-4,0)與F(0,-4,2)及圖中各頂點的位置，A(3,0,0)，B(0,-4,0)，C(0,0,2)，E(3,0,2)，G(3,-4,2)。"
    elif key == "ex2":
        parts = [num_part("distance", "(1) AB 的長", 3), _part("vertex", "(2) 頂點名稱", "G", "vertex")]
    elif key == "pr2":
        parts = [num_part("AB", "AB 的長", 7), num_part("AC", "AC 的長", 7),
                 num_part("BC", "BC 的長", r"7\sqrt{2}")]
        reference = ["說明：AB=AC=7，BC=7√2，且 AB²+AC²=BC²，所以△ABC是以A為直角頂點的等腰直角三角形。口頭解釋不自動評分。"]
        solution = "AB=√(9+4+36)=7，AC=√(4+36+9)=7，BC=√(25+64+9)=7√2。AB=AC，且 AB²+AC²=98=BC²，故為等腰直角三角形。"
    elif key == "ex3":
        parts = [vec_part("P", "P 點的坐標", (0, 0, 1))]
    elif key == "pr3":
        parts = [num_part("x", "x", 2), num_part("z", "z", 0)]
        solution = "R在xy平面上，所以z=0。PQ²=6。由PR=QR得x=2，此時PR²=QR²=6，故x=2，z=0。"
    elif key == "ex4":
        parts = [num_part("median", "BC 邊上的中線長", 7)]
    elif key == "pr4":
        parts = [vec_part("midpoint", "(1) AC 的中點坐標", (2, 3, 5)), vec_part("D", "(2) D 點坐標", (2, 2, 7))]
        solution = "AC中點為((1+3)/2,(1+5)/2,(4+6)/2)=(2,3,5)。平行四邊形對角線互相平分，D=A+C-B=(2,2,7)。"
    elif key == "pr5":
        parts = [vec_part("OP", "(1) 向量 OP", (3, 8, 5)), vec_part("OQ", "(1) 向量 OQ", (3, 8, 0)),
                 num_part("lenOP", "(2) |OP|", r"7\sqrt{2}"), num_part("lenOQ", "(2) |OQ|", r"\sqrt{73}")]
        solution = "OP=(3,8,5)。圖中Q是P在xy平面上的投影，OQ=(3,8,0)。|OP|=√98=7√2，|OQ|=√73。"
    elif key == "ex5":
        parts = [vec_part("BC", "(1) 向量 BC", (1, 1, 2)), vec_part("D", "(2) D 點的坐標", (2, 3, 5))]
    elif key == "pr6":
        parts = [vec_part("AB", "(1) 向量 AB", (-2, 2, -1)), num_part("length", "(1) |AB|", 3),
                 vec_part("C", "(2) C 點的坐標", (3, 3, 1))]
        solution = "AB=(-1-1,4-2,2-3)=(-2,2,-1)，|AB|=√9=3。C=A+AC=(3,3,1)。"
    elif key == "ex6":
        parts = [vec_part("v1", "(1) 3a+b", (3, 6, 2)), num_part("l1", "(1) 長度", 7),
                 vec_part("v2", "(2) a-3b+2c", (1, 2, 2)), num_part("l2", "(2) 長度", 3)]
    elif key == "pr7":
        parts = [vec_part("v", "3a-b", (3, 4, 0)), num_part("length", "|3a-b|", 5)]
        solution = "3a-b=(6,3,-6)-(3,-1,-6)=(3,4,0)，長度√(9+16)=5。"
    elif key == "ex7":
        parts = [vec_part("AB", "(1) 向量 AB", (-3, 1, 2)), vec_part("AC", "(1) 向量 AC", (-9, 3, 6)),
                 _part("collinear", "(2) 三點是否共線", "是", "yes_no", choices=["是", "否"])]
    elif key == "pr8":
        parts = [num_part("y", "y", 0), num_part("z", "z", 13)]
        solution = "AB=(2,1,-4)，AC=(-4,y-2,z-5)。AC=-2AB，所以y-2=-2，z-5=8，得y=0，z=13。"
    elif key == "ex8":
        parts = [num_part("x", "x", r"\frac{1}{2}"), num_part("y", "y", r"\frac{2}{3}"), num_part("k", "k", -2)]
    elif key == "pr9":
        parts = [num_part("x", "x", 2), num_part("y", "y", -1)]
        solution = "(4,-1,-7)=x(1,0,-3)+y(-2,1,1)。由第二分量y=-1，第一分量x+2=4，得x=2。第三分量-6-1=-7。"
    elif key == "ex9":
        parts = []
        reference = ["(1) P為平行四邊形OAQB的頂點Q。", "(2) P點形成線段AQ。", "(3) P點形成平行四邊形OAQB所圍成的區域，含邊界。"]
    elif key == "pr10":
        parts = [num_part("ratio", "面積倍數", r"\frac{3}{4}")]
        solution = "x的範圍寬度為1/2，y的範圍寬度為3/2，面積倍數為(1/2)(3/2)=3/4。"
    elif key == "ex10":
        parts = [vec_part("north", "北極星的坐標", (-3, 26, 7))]
    elif key == "pr11":
        parts = [vec_part("bench", "(1) 石椅的坐標", (6, 3, 3)), vec_part("monument", "(2) 石碑的坐標", (4, 2, 2))]
        solution = "BC中點為(6,3,3)。重心為三頂點坐標的平均，得(4,2,2)。"
    elif key == "tf1":
        parts = [_part("truth", "○ 或 ×", "○", "true_false", choices=["○", "×"])]
        solution = "點在z軸上的投影保留z坐標，另外兩個坐標為0，敘述正確。"
    elif key == "tf2":
        parts = [_part("truth", "○ 或 ×", "○", "true_false", choices=["○", "×"])]
        solution = "投影到yz平面時x坐標變為0，兩點的y、z坐標相同，所以投影點相同。"
    elif key == "tf3":
        parts = [_part("truth", "○ 或 ×", "×", "true_false", choices=["○", "×"])]
        solution = "AB=(3-5,4-4,5-3)=(-2,0,2)，與題目所列不同。"
    elif key == "tf4":
        parts = [_part("truth", "○ 或 ×", "×", "true_false", choices=["○", "×"])]
        solution = "兩向量的分量比不相等，外積不為零向量，所以不平行。"
    elif key == "tf5":
        parts = [_part("truth", "○ 或 ×", "×", "true_false", choices=["○", "×"])]
        solution = "t由0到1時，P從A沿OB方向移動到A+OB，形成一條線段。"
    elif key == "q1":
        parts = [vec_part(name, f"{name} 的坐標", value) for name, value in (
            ("A", (-2, 0, 0)), ("B", (-2, 6, 0)), ("G", (0, 6, 4)), ("F", (-2, 6, 4)))]
        solution = (
            "圖中O在前左下角，x軸箭頭由O往左下指出正方向。A在O的後方，位於正x方向的相反側，"
            "所以A的x坐標為負。OC沿y軸正向長6，CB沿x軸方向長2，BF沿z軸正向長4。"
            "A(-2,0,0)，B(-2,6,0)，G(0,6,4)，F(-2,6,4)。"
        )
    elif key == "q2":
        parts = [num_part("length", "PQ 的長", 5)]
        solution = "Q=(5,0,0)，PQ=√(16+9)=5。"
    elif key == "q3":
        parts = solutions([(0, 8, 0), (0, -8, 0)], "P 點的坐標")
        solution = "AB²=18，AP²=72。P=(0,y,0)時4+y²+4=72，y=±8。兩解為(0,8,0)、(0,-8,0)。"
    elif key == "q4":
        parts = solutions([(1, 2, 2), (1, 2, -2)], "向量 AB")
        solution = "1+4+(z-1)²=9，z-1=±2，所以AB=(1,2,2)或(1,2,-2)。"
    elif key == "q5":
        parts = [vec_part("v", "2a-b", (-4, 4, 2)), num_part("length", "|2a-b|", 6)]
        solution = "2a-b=(2,4,-2)-(6,0,-4)=(-4,4,2)，長度√36=6。"
    elif key == "q6":
        parts = [vec_part("C", "C 點的坐標", (12, 0, -12))]
        solution = "AB=(-9,3,12)。C在xz平面上，y坐標為0，2+3t=0，t=-2/3。C=(12,0,-12)。"
    elif key == "q7":
        parts = [num_part("area", "區域面積", 18)]
        solution = "參數範圍的寬度為3與2，面積為3×3×2=18。"
    elif key == "q8":
        parts = solutions([(4, 3, 2), (7, 9, -1)], "P 點坐標")
        solution = "內分點為(4,3,2)。外分點滿足P=A+(3/2)(B-A)=(7,9,-1)。"
    elif key == "q9":
        parts = [vec_part("G", "重心坐標", (1, 3, 2))]
        solution = "重心坐標為三頂點坐標的平均：(1,3,2)。"
    elif key == "q10":
        parts = [vec_part("v", "所求向量", (Fraction(-15, 13), Fraction(20, 13), Fraction(-60, 13)))]
        solution = "|a|=13。方向相反且長度為5的向量為-(5/13)a=(-15/13,20/13,-60/13)。"
    elif key == "q11":
        parts = [vec_part("C", "C 點的坐標", (Fraction(6, 5), Fraction(9, 5), Fraction(8, 5)))]
        solution = "由圖，A=(0,0,4)，B=(2,3,0)。C=A+(3/5)(B-A)=(6/5,9/5,8/5)。"
    elif key == "q12":
        parts = [num_part("x", "x", r"\frac{3}{8}"), num_part("y", "y", r"\frac{5}{8}")]
        solution = "AB=5，AC=3。角平分線定理給BD:DC=5:3，所以AD=(3AB+5AC)/8，x=3/8，y=5/8。"
    elif key == "q13":
        parts = [num_part("x", "x", r"\frac{1}{2}"), num_part("y", "y", 1), num_part("z", "z", r"\frac{1}{2}")]
        solution = "K是矩形CDHG的中心，AK=(1/2)AB+AD+(1/2)AE。"
    elif key == "q14":
        parts = [vec_part("hole", "落水孔的坐標", (8, 6, 0))]
        solution = "光束方向為(4,3,-1)。z=2-t=0時t=2，交點為(8,6,0)，位於由A朝B的方向。"
    else:
        raise ValueError(f"unknown source {key}")
    return text, parts, solution, figure, reference


def _variant(key, seed):
    figure = None
    reference = []
    if key == "ex1":
        x, y, z = pick(seed, key, [(3, 2, 5), (4, 1, 3), (1, 5, 2), (5, 4, 6), (2, 6, 3)])
        text = (
            "右圖是空間中的一個長方體，頂點O為原點，且 \\(A,\\ B,\\ C\\) 分別在x軸、y軸、z軸上。"
            f"已知頂點P的坐標為 {tex_point((x, y, z))}，求頂點 \\(A,\\ B,\\ C,\\ Q,\\ S,\\ R\\) 的坐標。"
        )
        values = (("A", (x, 0, 0)), ("B", (0, y, 0)), ("C", (0, 0, z)),
                  ("Q", (x, y, 0)), ("S", (0, y, z)), ("R", (x, 0, z)))
        parts = [vec_part(name, f"{name} 的坐標", value) for name, value in values]
        solution = "各頂點保留P在對應坐標軸方向的分量，其餘分量為0：" + "，".join(f"{name}{point(value)}" for name, value in values) + "。"
        figure = figures.cuboid(E1_LABELS)
    elif key == "pr1":
        x, y, z = pick(seed, key, [(2, -3, 4), (4, -2, 1), (1, -5, 3), (5, -1, 2), (3, -6, 5)])
        text = (
            "右圖是空間中的一個長方體，頂點O為原點，且 \\(A,\\ B,\\ C\\) 分別在x軸、y軸、z軸上。"
            f"已知頂點 {tex_point((x, y, 0), 'D')}，{tex_point((0, y, z), 'F')}，求頂點 \\(A,\\ B,\\ C,\\ E,\\ G\\) 的坐標。"
        )
        values = (("A", (x, 0, 0)), ("B", (0, y, 0)), ("C", (0, 0, z)), ("E", (x, 0, z)), ("G", (x, y, z)))
        parts = [vec_part(name, f"{name} 的坐標", value) for name, value in values]
        solution = "依圖中位置讀取各軸分量：" + "，".join(f"{name}{point(value)}" for name, value in values) + "。"
        figure = figures.negative_y_cuboid(
            point((x, y, 0)).replace("-", "−"),
            point((0, y, z)).replace("-", "−"),
        )
    elif key == "ex2":
        # Translate the reviewed cube so AB remains an edge and G remains the vertex
        # opposite A along the space diagonal, matching the figure labels.
        shift = pick(seed, key, [(1, 1, 0), (-1, 2, 1), (2, -1, -1), (0, 3, 2), (-2, 0, 3)])
        a = add((1, -1, 0), shift)
        b = add((2, 1, 2), shift)
        vertex = add((6, 0, 1), shift)
        name = "G"
        distance = length(sub(b, a))
        text = (
            f"設 {tex_point(a, 'A')}，{tex_point(b, 'B')} 是空間中一正立方體的兩個頂點，如右圖所示。\n"
            "(1)\t求 \\({\\overline{ AB }}\\) 的長。\n"
            f"(2)\t若 {tex_point(vertex)} 是正立方體的一個頂點，則 {tex_point(vertex)} 是圖中的哪一個頂點？"
        )
        parts = [num_part("distance", "(1) AB 的長", distance), _part("vertex", "(2) 頂點名稱", name, "vertex")]
        solution = f"AB={distance}。所給點與A的距離平方為{frac(norm2(sub(vertex, a)))}，對應圖中的頂點{name}。"
        figure = figures.cube(
            {"X": "A", "XY": "B", "Y": "C", "O": "D", "XZ": "E", "XYZ": "F", "YZ": "G", "Z": "H"},
            {"X": point(a).replace("-", "−"), "XY": point(b).replace("-", "−")},
        )
    elif key == "pr2":
        a, u, v = pick(seed, key, [
            ((1, 0, 2), (2, 2, 1), (-2, 1, 2)),
            ((0, 1, -1), (1, 2, 2), (2, 1, -2)),
            ((2, -1, 0), (4, 4, 2), (-4, 2, 4)),
            ((-1, 2, 1), (2, -2, 1), (1, 2, 2)),
        ])
        b, c = add(a, u), add(a, v)
        ab, ac, bc = length(u), length(v), length(sub(c, b))
        text = (
            f"已知 {tex_point(a, 'A')}，{tex_point(b, 'B')}，{tex_point(c, 'C')} 為空間中三點，"
            "求△ABC的三邊長，並說明此三角形為等腰直角三角形。"
        )
        parts = [num_part("AB", "AB 的長", ab), num_part("AC", "AC 的長", ac), num_part("BC", "BC 的長", bc)]
        reference = [f"說明：AB=AC={ab}，且兩邊的方向向量內積為0，所以是以A為直角頂點的等腰直角三角形。口頭解釋不自動評分。"]
        solution = f"AB={ab}，AC={ac}，BC={bc}。AB=AC，且AB與AC的內積為0。"
    elif key == "ex3":
        a, b, axis = pick(seed, key, [
            ((2, 1, 0), (1, 3, 4), "z"),
            ((1, -2, 3), (3, 2, -1), "x"),
            ((-1, 1, 2), (3, 3, -2), "y"),
            ((0, 2, 1), (4, 0, 5), "z"),
        ])
        index = {"x": 0, "y": 1, "z": 2}[axis]
        denominator = 2 * (b[index] - a[index])
        value = Fraction(norm2(b) - norm2(a), denominator)
        p = [0, 0, 0]
        p[index] = value
        text = (
            f"空間中，已知 {tex_point(a, 'A')}，{tex_point(b, 'B')}，且{axis}軸上一點P滿足 "
            "\\({\\overline{ AP }} = {\\overline{ BP }}\\)，求P點的坐標。"
        )
        parts = [vec_part("P", "P 點的坐標", p)]
        solution = f"設P在{axis}軸上，令AP²=BP²，解得P={point(p)}。"
    elif key == "pr3":
        # Translate the reviewed equilateral triangle. Translation preserves all three side lengths,
        # and keeping the vertical shift at zero leaves R on the xy-plane.
        shift = pick(seed, key, [(1, 0, 0), (-1, 1, 0), (2, -1, 0), (-2, 0, 0), (0, 2, 0)])
        p = add((3, 0, 1), shift)
        q = add((1, 1, 2), shift)
        r = add((2, 2, 0), shift)
        assert norm2(sub(q, p)) == norm2(sub(r, p)) == norm2(sub(r, q))
        text = (
            f"空間中，已知正三角形PQR的兩個頂點為 {tex_point(p, 'P')}，{tex_point(q, 'Q')}，"
            f"且另一頂點 \\(R\\left ( {{ x,\\ {r[1]},\\ z }} \\right )\\) 在xy平面上，求實數 \\(x,\\ z\\) 的值。"
        )
        parts = [num_part("x", "x", r[0]), num_part("z", "z", 0)]
        solution = f"R在xy平面上，z=0。由三邊相等得x={r[0]}，並代回確認三邊平方相等。"
    elif key == "ex4":
        a, m, d = pick(seed, key, [
            ((1, 1, 1), (4, 5, 1), (1, 0, 2)),
            ((0, 2, -1), (3, 2, 3), (2, 1, 0)),
            ((2, 0, 3), (2, 6, 3), (0, 2, 1)),
            ((-2, 1, 0), (1, 5, 0), (1, -1, 2)),
        ])
        b, c = add(m, d), sub(m, d)
        median = length(sub(m, a))
        text = (
            f"已知△ABC的三頂點坐標為 {tex_point(a, 'A')}，{tex_point(b, 'B')}，{tex_point(c, 'C')}，"
            "求 \\({\\overline{ BC }}\\) 邊上的中線長。"
        )
        parts = [num_part("median", "BC 邊上的中線長", median)]
        solution = f"BC中點為{point(m)}，中線長為A到此中點的距離{median}。"
    elif key == "pr4":
        a, b, c = pick(seed, key, [
            ((0, 1, 2), (2, 3, 1), (4, 5, 4)),
            ((1, -1, 0), (3, 1, 2), (5, 0, 6)),
            ((-2, 0, 1), (0, 2, 3), (2, 4, 1)),
            ((2, 2, 2), (1, 5, 0), (4, 6, 4)),
        ])
        midpoint = scale(Fraction(1, 2), add(a, c))
        d = sub(add(a, c), b)
        text = (
            f"已知平行四邊形ABCD的三頂點坐標為 {tex_point(a, 'A')}，{tex_point(b, 'B')}，{tex_point(c, 'C')}。\n"
            "(1)求 \\({\\overline{ AC }}\\) 的中點坐標。\n(2)求D點坐標。"
        )
        parts = [vec_part("midpoint", "(1) AC 的中點坐標", midpoint), vec_part("D", "(2) D 點坐標", d)]
        solution = f"AC中點為{point(midpoint)}。D=A+C-B={point(d)}。"
    elif key == "pr5":
        x, y, z = pick(seed, key, [(4, 3, 12), (1, 2, 2), (2, 6, 9), (6, 8, 0 + 0), (3, 4, 12)])
        if z == 0:
            z = 5
        text = (
            "右圖是空間中的一個長方體。\n"
            f"已知P點的坐標為 {tex_point((x, y, z))}。\n"
            "(1)求向量 \\(\\overrightarrow{OP}\\) 與 \\(\\overrightarrow{OQ}\\) 的坐標表示法。\n"
            "(2)求 \\(\\left | { \\overrightarrow{OP} } \\right |\\) 與 \\(\\left | { \\overrightarrow{OQ} } \\right |\\) 的值。"
        )
        parts = [vec_part("OP", "(1) 向量 OP", (x, y, z)), vec_part("OQ", "(1) 向量 OQ", (x, y, 0)),
                 num_part("lenOP", "(2) |OP|", length((x, y, z))), num_part("lenOQ", "(2) |OQ|", length((x, y, 0)))]
        solution = f"OP={point((x, y, z))}，Q為P在xy平面的投影，OQ={point((x, y, 0))}。長度分別為{length((x, y, z))}與{length((x, y, 0))}。"
        figure = figures.cuboid(S5_LABELS)
    elif key == "ex5":
        a, b, c = pick(seed, key, [
            ((0, 1, 2), (2, 2, 4), (3, 5, 1)),
            ((1, 0, -1), (4, 1, 2), (2, 3, 5)),
            ((-1, 2, 0), (1, 4, 3), (4, 1, 2)),
            ((2, 3, 1), (0, 1, 4), (3, 2, 6)),
        ])
        bc = sub(c, b)
        d = add(a, bc)
        text = (
            f"空間中，已知 {tex_point(a, 'A')}，{tex_point(b, 'B')}，{tex_point(c, 'C')} 為平行四邊形ABCD的三個頂點。\n"
            "(1)求向量 \\(\\overrightarrow{BC}\\)。\n(2)求D點的坐標。"
        )
        parts = [vec_part("BC", "(1) 向量 BC", bc), vec_part("D", "(2) D 點的坐標", d)]
        solution = f"BC={point(bc)}。AD=BC，所以D=A+BC={point(d)}。"
    elif key == "pr6":
        a, b, ac = pick(seed, key, [
            ((0, 1, 2), (2, 3, 1), (1, -2, 2)),
            ((2, -1, 3), (4, 1, 1), (-1, 3, 0)),
            ((-1, 0, 1), (2, 4, 1), (3, 1, -2)),
            ((1, 1, 1), (1, 4, 5), (2, 2, -1)),
        ])
        ab = sub(b, a)
        c = add(a, ac)
        text = (
            f"設 {tex_point(a, 'A')}，{tex_point(b, 'B')} 為空間中兩點。\n"
            "(1)求 \\(\\overrightarrow{AB}\\) 與 \\(\\left | { \\overrightarrow{AB} } \\right |\\)。\n"
            "(2)已知 \\(\\overrightarrow{AC}=\\left ( { " + ",\\ ".join(frac(value) for value in ac)
            + " } \\right )\\)，求C點的坐標。"
        )
        parts = [vec_part("AB", "(1) 向量 AB", ab), num_part("length", "(1) |AB|", length(ab)),
                 vec_part("C", "(2) C 點的坐標", c)]
        solution = f"AB={point(ab)}，長度{length(ab)}。C=A+AC={point(c)}。"
    elif key in {"ex6", "pr7"}:
        a, b, c = pick(seed, key, [
            ((1, 2, 2), (2, -1, 2), (0, 3, 4)),
            ((3, 0, 4), (-1, 2, 2), (2, 2, 1)),
            ((2, -2, 1), (1, 4, -2), (-3, 0, 4)),
            ((0, 3, 4), (4, 0, 3), (1, -2, 2)),
        ])
        if key == "ex6":
            first = add(scale(3, a), b)
            second = add(sub(a, scale(3, b)), scale(2, c))
            text = (
                f"已知向量 \\(\\vec{{a}}={point(a)}\\)，\\(\\vec{{b}}={point(b)}\\)，\\(\\vec{{c}}={point(c)}\\)。\n"
                "(1)求向量 \\(3\\vec{a}\\ +\\vec{b}\\) 及其長度。\n"
                "(2)求向量 \\(\\vec{a}\\ -3\\vec{b}\\ +2\\vec{c}\\) 及其長度。"
            )
            parts = [vec_part("v1", "(1) 3a+b", first), num_part("l1", "(1) 長度", length(first)),
                     vec_part("v2", "(2) a-3b+2c", second), num_part("l2", "(2) 長度", length(second))]
            solution = f"3a+b={point(first)}，長度{length(first)}。a-3b+2c={point(second)}，長度{length(second)}。"
        else:
            value = sub(scale(3, a), b)
            text = (
                f"已知向量 \\(\\vec{{a}}={point(a)}\\)，\\(\\vec{{b}}={point(b)}\\)，"
                "求 \\(3\\vec{a}\\ -\\vec{b}\\) 及 \\(\\left | { 3\\vec{a}\\ -\\vec{b} } \\right |\\)。"
            )
            parts = [vec_part("v", "3a-b", value), num_part("length", "|3a-b|", length(value))]
            solution = f"3a-b={point(value)}，長度{length(value)}。"
    elif key == "ex7":
        a, direction, multiple, offset = pick(seed, key, [
            ((1, 2, 3), (2, -1, 1), 2, (0, 0, 0)),
            ((0, 1, -2), (1, 2, -1), -1, (0, 0, 0)),
            ((2, 0, 1), (1, 1, 2), 3, (1, 0, 0)),
            ((-1, 3, 0), (2, 0, -1), 2, (0, 1, 1)),
        ])
        b = add(a, direction)
        c = add(add(a, scale(multiple, direction)), offset)
        ab, ac = sub(b, a), sub(c, a)
        collinear = parallel(ab, ac) and norm2(ab) != 0
        text = (
            f"已知 {tex_point(a, 'A')}，{tex_point(b, 'B')} 與 {tex_point(c, 'C')} 為空間中三點。\n"
            "(1)求向量 \\(\\overrightarrow{AB}\\) 及 \\(\\overrightarrow{AC}\\)。\n"
            "(2)判斷 \\(A,\\ B,\\ C\\) 三點是否共線？"
        )
        answer = "是" if collinear else "否"
        parts = [vec_part("AB", "(1) 向量 AB", ab), vec_part("AC", "(1) 向量 AC", ac),
                 _part("collinear", "(2) 三點是否共線", answer, "yes_no", choices=["是", "否"])]
        solution = f"AB={point(ab)}，AC={point(ac)}。兩向量{'成倍數，三點共線' if collinear else '不成倍數，三點不共線'}。"
    elif key == "pr8":
        a, b, multiple = pick(seed, key, [
            ((1, 0, 2), (3, 1, 0), 2),
            ((0, 2, 1), (2, 3, 4), -1),
            ((2, -1, 3), (3, 1, 1), 3),
            ((-2, 1, 0), (0, 2, 2), -2),
        ])
        c = add(a, scale(multiple, sub(b, a)))
        text = (
            f"已知空間中 {tex_point(a, 'A')}，{tex_point(b, 'B')}，"
            f"\\(C\\left ( {{ {frac(c[0])},\\ y,\\ z }} \\right )\\) 三點共線，求 \\(y,\\ z\\) 的值。"
        )
        parts = [num_part("y", "y", frac(c[1])), num_part("z", "z", frac(c[2]))]
        solution = f"AB={point(sub(b, a))}不為零向量。由AC與AB成倍數，得y={frac(c[1])}，z={frac(c[2])}。"
    elif key in {"ex8", "pr9"}:
        oa, ob, x, y = pick(seed, key, [
            ((1, 2, 0), (2, -1, 3), Fraction(1, 2), Fraction(2, 3)),
            ((2, 0, 1), (-1, 3, 2), 2, -1),
            ((-1, 1, 2), (3, 1, 0), Fraction(-1, 2), Fraction(4, 3)),
            ((1, -2, 1), (2, 2, -1), 3, Fraction(1, 2)),
        ])
        assert not parallel(oa, ob)
        p = add(scale(x, oa), scale(y, ob))
        if key == "ex8":
            text = (
                f"已知空間中的一點 \\(P\\left ( {{ {frac(p[0])},\\ {frac(p[1])},\\ k }} \\right )\\) 落在 "
                f"\\(O\\left ( {{ 0,\\ 0,\\ 0 }} \\right )\\)，{tex_point(oa, 'A')}，{tex_point(ob, 'B')} "
                "三點決定的平面上，且 \\(\\overrightarrow{OP}=x\\overrightarrow{OA}\\ +y\\overrightarrow{OB}\\)，求 \\(x,\\ y,\\ k\\) 的值。"
            )
            parts = [num_part("x", "x", frac(x)), num_part("y", "y", frac(y)), num_part("k", "k", frac(p[2]))]
            solution = f"比較前兩個分量，解得x={frac(x)}，y={frac(y)}。第三分量給k={frac(p[2])}。"
        else:
            text = (
                f"已知空間中的一點 {tex_point(p, 'P')} 落在 \\(O\\left ( {{ 0,\\ 0,\\ 0 }} \\right )\\)，"
                f"{tex_point(oa, 'A')}，{tex_point(ob, 'B')} 三點決定的平面上，且 "
                "\\(\\overrightarrow{OP}=x\\overrightarrow{OA}\\ +y\\overrightarrow{OB}\\)，求 \\(x,\\ y\\) 的值。"
            )
            parts = [num_part("x", "x", frac(x)), num_part("y", "y", frac(y))]
            solution = f"由OP=xOA+yOB比較分量，得x={frac(x)}，y={frac(y)}。"
    elif key == "pr10":
        x0, x1, y0, y1 = pick(seed, key, [
            (Fraction(0), Fraction(1, 2), Fraction(-1, 2), Fraction(1)),
            (Fraction(-1), Fraction(1), Fraction(0), Fraction(1, 3)),
            (Fraction(1, 3), Fraction(1), Fraction(-1), Fraction(0)),
            (Fraction(-1, 2), Fraction(1, 2), Fraction(1, 4), Fraction(1)),
        ])
        ratio = (x1 - x0) * (y1 - y0)
        text = (
            "設 \\(\\overrightarrow{OA}\\) 與 \\(\\overrightarrow{OB}\\) 為空間中兩個不平行的非零向量，且令\n"
            "\\(\\overrightarrow{OP}=x\\overrightarrow{OA}\\ +y\\overrightarrow{OB}\\)。\n"
            f"若指定範圍為 \\({frac(x0)}\\le x\\le {frac(x1)},\\ {frac(y0)}\\le y\\le {frac(y1)}\\)，"
            "則所有P點所形成區域的面積是 \\(\\overrightarrow{OA}\\) 與 \\(\\overrightarrow{OB}\\) 決定的平行四邊形面積之多少倍？"
        )
        parts = [num_part("ratio", "面積倍數", frac(ratio))]
        solution = f"兩個參數範圍的寬度相乘，面積倍數為{frac(ratio)}。"
        figure = figures.parallelogram()
    elif key == "ex10":
        start, middle, multiple = pick(seed, key, [
            ((4, 2, 1), (2, 5, 3), 3),
            ((1, -1, 2), (3, 2, 0), 4),
            ((6, 3, -1), (4, 1, 2), 2),
            ((0, 4, 5), (2, 1, 3), 6),
        ])
        end = add(middle, scale(multiple, sub(middle, start)))
        text = (
            "小明在天文網站上看到以下的資訊「可利用北斗七星斗杓的天璇與天樞這兩顆星來尋找北極星："
            f"由天璇起始向天樞的方向延伸便可找到北極星，其中天樞與北極星的距離為天樞與天璇距離的 \\({multiple}\\) 倍。」"
            f"如圖所示。小明將所見的星空想像成一個坐標空間，並賦予天璇的坐標為 {tex_point(start)}、"
            f"天樞的坐標為 {tex_point(middle)}，請依上述資訊求北極星的坐標。"
        )
        parts = [vec_part("north", "北極星的坐標", end)]
        solution = f"北極星=天樞+{multiple}×(天樞-天璇)={point(end)}。"
        figure = figures.star_chart()
    elif key == "pr11":
        a, b, c = pick(seed, key, [
            ((1, 0, 2), (3, 4, 0), (5, 2, 4)),
            ((0, 3, 1), (6, 1, 3), (3, 5, 5)),
            ((2, 2, 0), (4, 0, 6), (0, 4, 3)),
            ((-1, 1, 2), (3, 3, 0), (1, 5, 4)),
        ])
        midpoint = scale(Fraction(1, 2), add(b, c))
        centroid = scale(Fraction(1, 3), add(add(a, b), c))
        text = (
            "公園立體模型的斜坡是平坦的面，斜坡上標有 \\(A,\\ B,\\ C\\) 三點，預計在這三點各種一棵櫻花樹；"
            "在 \\({\\overline{ BC }}\\) 的中點放一張石椅；在△ABC的重心立一石碑。"
            "現在景觀設計師將此立體模型設定一個坐標空間，其中 \\(A,\\ B,\\ C\\) 三點的坐標如下：\n"
            f"{tex_point(a, 'A')}，{tex_point(b, 'B')}，{tex_point(c, 'C')}。\n"
            "(1)求石椅的坐標。 (2)求石碑的坐標。"
        )
        parts = [vec_part("bench", "(1) 石椅的坐標", midpoint), vec_part("monument", "(2) 石碑的坐標", centroid)]
        solution = f"BC中點為{point(midpoint)}，重心為{point(centroid)}。"
        figure = figures.park_triangle()
    elif key == "tf1":
        p, claimed, truth = pick(seed, key, [
            ((2, -1, 4), (0, 0, 4), "○"),
            ((-3, 2, 1), (0, 0, 1), "○"),
            ((1, 4, -2), (1, 0, -2), "×"),
            ((3, -2, 5), (0, 0, -5), "×"),
        ])
        text = f"下列敘述對的打「○」，錯的打「×」。\n點 {tex_point(p, 'P')} 在z軸的投影點為 {tex_point(claimed)}。"
        parts = [_part("truth", "○ 或 ×", truth, "true_false", choices=["○", "×"])]
        solution = f"P在z軸的投影點為{point((0, 0, p[2]))}，所以敘述{'正確' if truth == '○' else '錯誤'}。"
    elif key == "tf2":
        p, q, truth = pick(seed, key, [
            ((2, 1, -3), (-4, 1, -3), "○"),
            ((-1, 3, 2), (5, 3, 2), "○"),
            ((2, 1, 4), (-2, 3, 4), "×"),
            ((1, -2, 0), (3, -2, 1), "×"),
        ])
        text = (
            "下列敘述對的打「○」，錯的打「×」。\n"
            f"點 {tex_point(p, 'P')} 與點 {tex_point(q, 'Q')} 在yz平面的投影點相同。"
        )
        parts = [_part("truth", "○ 或 ×", truth, "true_false", choices=["○", "×"])]
        solution = f"兩點在yz平面的投影分別為{point((0, p[1], p[2]))}與{point((0, q[1], q[2]))}。"
    elif key == "tf3":
        a, b, claimed, truth = pick(seed, key, [
            ((1, 2, 3), (4, 0, 5), (3, -2, 2), "○"),
            ((-1, 0, 2), (2, 3, 1), (3, 3, -1), "○"),
            ((5, 4, 3), (3, 4, 5), (2, 0, 2), "×"),
            ((0, 1, -2), (3, -1, 2), (-3, 2, -4), "×"),
        ])
        text = (
            "下列敘述對的打「○」，錯的打「×」。\n"
            f"若點 {tex_point(a, 'A')}，{tex_point(b, 'B')}，則 \\(\\overrightarrow{{AB}}={point(claimed)}\\)。"
        )
        parts = [_part("truth", "○ 或 ×", truth, "true_false", choices=["○", "×"])]
        solution = f"AB=B-A={point(sub(b, a))}。"
    elif key == "tf4":
        a, b, truth = pick(seed, key, [
            ((1, -2, 3), (-2, 4, -6), "○"),
            ((2, 0, -1), (6, 0, -3), "○"),
            ((1, 2, 1), (2, 1, 2), "×"),
            ((0, 1, 2), (1, 0, 2), "×"),
            ((1, 1, 1), (1, 1, 2), "×"),
        ])
        text = (
            "下列敘述對的打「○」，錯的打「×」。\n"
            f"向量 \\(\\vec{{a}}={point(a)}\\) 與 \\(\\vec{{b}}={point(b)}\\) 平行。"
        )
        parts = [_part("truth", "○ 或 ×", truth, "true_false", choices=["○", "×"])]
        if norm2(b) == 0:
            solution = "b是零向量，沒有方向，不能判定它與非零向量a平行。"
        else:
            solution = "比較分量是否成同一倍數，" + ("兩向量平行。" if truth == "○" else "兩向量不平行。")
    elif key == "tf5":
        expression, shape, truth = pick(seed, key, [
            (r"\overrightarrow{OP}=\overrightarrow{OA}+t\overrightarrow{OB}", "線段", "○"),
            (r"\overrightarrow{OP}=t\overrightarrow{OA}+\overrightarrow{OB}", "線段", "○"),
            (r"\overrightarrow{OP}=\overrightarrow{OA}+t\overrightarrow{OB}", "平行四邊形", "×"),
            (r"\overrightarrow{OP}=t\overrightarrow{OA}+(1-t)\overrightarrow{OB}", "平行四邊形", "×"),
        ])
        text = (
            "下列敘述對的打「○」，錯的打「×」。\n"
            f"若 \\(\\overrightarrow{{OA}}\\) 與 \\(\\overrightarrow{{OB}}\\) 不平行，且 \\({expression}\\)，"
            f"其中 \\(0\\le t\\le 1\\)，則所有P點所成的圖形為一{shape}。"
        )
        parts = [_part("truth", "○ 或 ×", truth, "true_false", choices=["○", "×"])]
        solution = "只有一個參數在固定區間內變動，P點沿一條直線移動，形成線段。"
    elif key == "q1":
        length_y, length_x, length_z = pick(seed, key, [(4, 3, 5), (5, 1, 2), (3, 4, 6), (7, 2, 3)])
        text = (
            "右圖是空間中的一個長方體，其三邊長分別為 "
            f"\\({{\\overline{{ OC }} }} ={length_y},\\ {{\\overline{{ CB }} }} ={length_x},\\ {{\\overline{{ BF }} }} ={length_z}\\)，"
            "求 \\(A,\\ B,\\ G,\\ F\\) 的坐標。"
        )
        values = (("A", (-length_x, 0, 0)), ("B", (-length_x, length_y, 0)),
                  ("G", (0, length_y, length_z)), ("F", (-length_x, length_y, length_z)))
        parts = [vec_part(name, f"{name} 的坐標", value) for name, value in values]
        solution = (
            "x軸箭頭由O往左下指出正方向，A與B位於O的負x一側。依三邊長："
            + "，".join(f"{name}{point(value)}" for name, value in values) + "。"
        )
        figure = figures.cuboid(
            Q1_LABELS,
            measurements=[
                ((132, 204), str(length_y)), ((218, 166), str(length_x)), ((252, 96), str(length_z)),
            ],
            axis_origin="X",
        )
    elif key == "q2":
        p, axis = pick(seed, key, [
            ((2, 3, 4), "x"), ((-1, 6, 8), "y"), ((3, 12, 5), "z"), ((4, -5, 12), "x"),
        ])
        index = {"x": 0, "y": 1, "z": 2}[axis]
        q = [0, 0, 0]
        q[index] = p[index]
        distance = length(sub(p, q))
        text = f"已知 {tex_point(p, 'P')} 在{axis}軸上的投影點為Q，求 \\({{\\overline{{ PQ }}}}\\) 的長。"
        parts = [num_part("length", "PQ 的長", distance)]
        solution = f"Q={point(q)}，PQ={distance}。"
    elif key == "q3":
        # Preserve the textbook relation AP = 2 AB. B stays off the requested axis,
        # and the two axis solutions are symmetric about A's coordinate on that axis.
        a, b, axis, gap = pick(seed, key, [
            ((2, 1, -2), (3, 2, 1), "y", 6),
            ((1, 2, 2), (2, 1, 6), "x", 8),
            ((-2, 2, 0), (-1, 3, 3), "z", 6),
            ((0, -1, 4), (2, 2, 4), "y", 6),
            ((1, -2, 2), (2, -1, 5), "x", 6),
        ])
        index = {"x": 0, "y": 1, "z": 2}[axis]
        multiple = 2
        first, second = [0, 0, 0], [0, 0, 0]
        first[index] = a[index] + gap
        second[index] = a[index] - gap
        if first == second or norm2(sub(first, a)) != norm2(sub(second, a)):
            raise ValueError("Math4A unit 2 q3 variant does not have two equidistant solutions")
        if norm2(sub(first, a)) != multiple * multiple * norm2(sub(b, a)):
            raise ValueError("Math4A unit 2 q3 distance construction failed")
        if all(b[i] == 0 for i in range(3) if i != index):
            raise ValueError("Math4A unit 2 q3 variant places B on the requested axis")
        if tuple(b) in (tuple(first), tuple(second)):
            raise ValueError("Math4A unit 2 q3 variant makes B coincide with a solution")
        text = (
            f"空間中，已知 {tex_point(a, 'A')}，{tex_point(b, 'B')}，且{axis}軸上一點P滿足 "
            f"\\({{\\overline{{ AP }} }} ={multiple} {{\\overline{{ AB }}}}\\)，求P點的坐標（兩解）。"
        )
        parts = solutions([first, second], "P 點的坐標")
        solution = f"距離條件成立時有兩個相異解：{point(first)}、{point(second)}。"
    elif key == "q4":
        a, dx, dy, dz, size = pick(seed, key, [
            ((0, 1, 2), 2, 2, 1, 3),
            ((1, -1, 0), 1, 2, 2, 3),
            ((2, 0, 1), 3, 4, 12, 13),
            ((-1, 2, 3), 2, 6, 3, 7),
        ])
        b = (a[0] + dx, a[1] + dy, "z")
        text = (
            f"已知 {tex_point(a, 'A')}，\\(B\\left ( {{ {b[0]},\\ {b[1]},\\ z }} \\right )\\) 為空間中兩點，且 "
            f"\\(\\left | {{ \\overrightarrow{{AB}} }} \\right |={size}\\)，求向量 \\(\\overrightarrow{{AB}}\\)（兩解）。"
        )
        parts = solutions([(dx, dy, dz), (dx, dy, -dz)], "向量 AB")
        solution = f"第三分量的平方為{dz * dz}，兩解為{point((dx, dy, dz))}與{point((dx, dy, -dz))}。"
    elif key == "q5":
        a, b = pick(seed, key, [
            ((2, 1, 2), (1, -1, 6)),
            ((3, -1, 0), (0, 2, 3)),
            ((1, 4, -2), (4, 2, -1)),
            ((-2, 3, 1), (-1, 0, 5)),
        ])
        value = sub(scale(2, a), b)
        text = (
            f"已知 \\(\\vec{{a}}={point(a)}\\)，\\(\\vec{{b}}={point(b)}\\) 為空間中二向量，"
            "求 \\(2\\vec{a}\\ -\\vec{b}\\) 及 \\(\\left | { 2\\vec{a}\\ -\\vec{b} } \\right |\\)。"
        )
        parts = [vec_part("v", "2a-b", value), num_part("length", "|2a-b|", length(value))]
        solution = f"2a-b={point(value)}，長度{length(value)}。"
    elif key == "q6":
        a, direction, plane = pick(seed, key, [
            ((3, 1, 2), (1, 1, -2), "xz"),
            ((1, 4, -1), (2, -2, 3), "xz"),
            ((2, 1, 3), (1, 2, 1), "xy"),
            ((1, 2, 2), (3, 1, -1), "yz"),
        ])
        b = add(a, direction)
        index = {"yz": 0, "xz": 1, "xy": 2}[plane]
        assert direction[index] != 0
        t = Fraction(-a[index], direction[index])
        c = add(a, scale(t, direction))
        if c in (a, b):
            raise ValueError("Expected three distinct collinear points")
        text = (
            f"已知 {tex_point(a, 'A')}，{tex_point(b, 'B')} 與C點三點共線，且C點在{plane}平面上，求C點的坐標。"
        )
        parts = [vec_part("C", "C 點的坐標", c)]
        solution = f"直線參數式中令{plane}平面所要求的坐標為0，得C={point(c)}。直線在該方向的分量不為0，交點存在且唯一。"
    elif key == "q7":
        area, x0, x1, y0, y1 = pick(seed, key, [
            (2, 0, 3, -1, 1), (4, -2, 0, 1, 3), (5, 1, 2, 0, 4), (1, -1, 2, -2, 1),
        ])
        result = Fraction(area) * (x1 - x0) * (y1 - y0)
        text = (
            f"若 \\(\\overrightarrow{{OA}}\\) 與 \\(\\overrightarrow{{OB}}\\) 決定的平行四邊形面積為{area}，且 "
            "\\(\\overrightarrow{OP}=x\\overrightarrow{OA}\\ +y\\overrightarrow{OB}\\)，\n"
            f"其中 \\({x0}\\le x\\le {x1},\\ {y0}\\le y\\le {y1}\\)，則所有P點所形成區域的面積為何？"
        )
        parts = [num_part("area", "區域面積", frac(result))]
        solution = f"面積為{area}×{x1 - x0}×{y1 - y0}={frac(result)}。"
    elif key == "q8":
        a, b, m, n = pick(seed, key, [
            ((0, 1, 2), (4, 5, -2), 1, 3),
            ((1, 0, -1), (5, 4, 3), 1, 3),
            ((2, -2, 0), (6, 2, 4), 3, 1),
            ((-1, 3, 1), (3, -1, 5), 2, 1),
        ])
        direction = sub(b, a)
        internal = add(a, scale(Fraction(m, m + n), direction))
        external = add(a, scale(Fraction(m, m - n), direction))
        text = (
            f"已知 {tex_point(a, 'A')}，{tex_point(b, 'B')} 為空間中兩點，P為直線AB上一點，且 "
            f"\\({{\\overline{{ AP }} }} \\,\\ :\\ \\, {{\\overline{{ PB }} }} ={m}\\,\\ :\\ \\,{n}\\)，求P點坐標（兩解）。"
        )
        parts = solutions([internal, external], "P 點坐標")
        solution = f"內分點為{point(internal)}，外分點為{point(external)}。"
    elif key == "q9":
        a, b, c = pick(seed, key, [
            ((0, 1, 2), (3, 4, 5), (6, 1, 2)),
            ((1, -1, 0), (2, 5, 3), (-3, 2, 6)),
            ((4, 0, 1), (1, 3, 4), (1, 0, 1)),
            ((-2, 2, 3), (4, 1, 0), (1, 3, 6)),
        ])
        centroid = scale(Fraction(1, 3), add(add(a, b), c))
        text = f"已知 {tex_point(a, 'A')}，{tex_point(b, 'B')}，{tex_point(c, 'C')} 為空間中三點，求△ABC的重心坐標。"
        parts = [vec_part("G", "重心坐標", centroid)]
        solution = f"三頂點坐標取平均，重心為{point(centroid)}。"
    elif key == "q10":
        a, size = pick(seed, key, [
            ((2, 3, 6), 14), ((1, 2, 2), 6), ((4, 4, 7), 3), ((6, 2, 3), 21),
        ])
        magnitude = isqrt(int(norm2(a)))
        assert magnitude * magnitude == norm2(a) and magnitude > 0
        value = scale(Fraction(-size, magnitude), a)
        text = f"已知向量 \\(\\vec{{a}}={point(a)}\\)，求與 \\(\\vec{{a}}\\) 方向相反且長度為 \\({size}\\) 的向量。"
        parts = [vec_part("v", "所求向量", value)]
        solution = f"|a|={magnitude}。所求向量為-({size}/{magnitude})a={point(value)}。"
    elif key == "q11":
        p, m, n = pick(seed, key, [
            ((3, 2, 5), 1, 1), ((4, 1, 3), 2, 3), ((1, 4, 2), 3, 1), ((5, 3, 6), 1, 4),
        ])
        a = (0, 0, p[2])
        b = (p[0], p[1], 0)
        c = add(a, scale(Fraction(m, m + n), sub(b, a)))
        text = (
            f"右圖是空間中的一個長方體，原點O及 {tex_point(p, 'P')} 為長方體的二個頂點。"
            f"已知C點在對角線 \\({{\\overline{{ AB }}}}\\) 上，且 \\({{\\overline{{ AC }} }} \\,\\ :\\ \\, {{\\overline{{ CB }} }} ={m}\\,\\ :\\ \\,{n}\\)，求C點的坐標。"
        )
        parts = [vec_part("C", "C 點的坐標", c)]
        solution = f"A={point(a)}，B={point(b)}。C=A+{m}/{m + n}(B-A)={point(c)}。"
        figure = figures.cuboid(Q11_LABELS, diagonal=("Z", "XY", "C", m / (m + n)))
    elif key == "q12":
        a, ab, ac = pick(seed, key, [
            ((0, 0, 0), (3, 4, 0), (0, 0, 3)),
            ((1, 1, 1), (0, 5, 12), (4, 0, 3)),
            ((2, 0, 1), (6, 0, 8), (0, 3, 4)),
            ((0, 2, 0), (8, 0, 6), (0, 4, 3)),
        ])
        b, c = add(a, ab), add(a, ac)
        lab, lac = isqrt(int(norm2(ab))), isqrt(int(norm2(ac)))
        assert lab * lab == norm2(ab) and lac * lac == norm2(ac)
        x = Fraction(lac, lab + lac)
        y = Fraction(lab, lab + lac)
        text = (
            f"已知空間中三點 {tex_point(a, 'A')}，{tex_point(b, 'B')}，{tex_point(c, 'C')}，"
            "\\(\\angle BAC\\) 的平分線交 \\({\\overline{ BC }}\\) 於D點，且 "
            "\\(\\overrightarrow{AD}=x\\overrightarrow{AB}\\ +y\\overrightarrow{AC}\\)，求 \\(x,\\ y\\) 的值。"
        )
        parts = [num_part("x", "x", frac(x)), num_part("y", "y", frac(y))]
        solution = f"|AB|={lab}，|AC|={lac}。由角平分線定理，x={frac(x)}，y={frac(y)}。"
    elif key == "q13":
        target, coefficients = pick(seed, key, [
            ("矩形BCGF的中心", (1, Fraction(1, 2), Fraction(1, 2))),
            ("矩形ABFE的中心", (Fraction(1, 2), 0, Fraction(1, 2))),
            ("矩形EFGH的中心", (Fraction(1, 2), Fraction(1, 2), 1)),
            ("頂點G", (1, 1, 1)),
        ])
        text = (
            f"右圖為一個長方體，K為{target}。\n"
            "已知 \\(\\overrightarrow{AK}=x\\overrightarrow{AB}\\ +y\\overrightarrow{AD}\\ +z\\overrightarrow{AE}\\)，求 \\(x,\\ y,\\ z\\) 的值。"
        )
        parts = [num_part("x", "x", frac(coefficients[0])), num_part("y", "y", frac(coefficients[1])),
                 num_part("z", "z", frac(coefficients[2]))]
        solution = f"依長方體的三個方向分解AK，得x={frac(coefficients[0])}，y={frac(coefficients[1])}，z={frac(coefficients[2])}。"
        figure = figures.cuboid(Q13_LABELS)
    elif key == "q14":
        a, b = pick(seed, key, [
            ((1, 2, 3), (3, 3, 1)),
            ((0, -1, 4), (2, 1, 2)),
            ((-2, 1, 2), (0, 4, 1)),
            ((3, 0, 6), (4, 2, 3)),
        ])
        direction = sub(b, a)
        assert direction[2] != 0
        t = Fraction(-a[2], direction[2])
        assert t > 0
        hit = add(a, scale(t, direction))
        text = (
            f"為了美化舞台畫面，燈光師設定一個坐標空間，並從點 {tex_point(a, 'A')} 朝向點 {tex_point(b, 'B')} "
            "發射一雷射光束，使得光束恰好射在地面的落水孔上。已知地面所在的平面為xy平面，求該落水孔的坐標。"
        )
        parts = [vec_part("hole", "落水孔的坐標", hit)]
        solution = f"方向向量的z分量不為0。令z坐標為0，參數t={frac(t)}>0，交點為{point(hit)}，在由A朝B的射線上。"
    else:
        raise ValueError(f"no variant for {key}")
    return text, parts, solution, figure, reference


HINTS = {
    "ex1": ["找出P在三個坐標軸方向上的分量。", "坐標軸上的點只有該軸的分量不為0。", "坐標平面上的點，把垂直該平面的分量設為0。"],
    "pr1": ["由圖確認D、F分別位於哪些面上。", "沿與坐標軸平行的邊移動時，只有一個坐標改變。", "依各頂點所在的軸或平面，決定哪些分量為0。"],
    "ex2": ["用兩點距離公式計算AB。", "比較正立方體的邊、面對角線與空間對角線的長度。", "計算所給點到A的距離，再和圖中各頂點到A的距離比較。"],
    "pr2": ["分別計算三組兩點的距離。", "比較三邊是否有兩邊相等。", "用平方和關係檢查是否有直角；說明寫在手寫區。"],
    "ex3": ["依P所在的坐標軸，把另外兩個坐標設為0。", "把兩段距離相等改寫成距離平方相等。", "展開並消去平方項，解出軸上的未知坐標。"],
    "pr3": ["R在xy平面上，先判斷z坐標。", "正三角形的三邊長相等。", "列出距離平方相等的條件，解出未知數並代回檢查。"],
    "ex4": ["先求BC的中點。", "中線連接A與BC的中點。", "用兩點距離公式計算這條中線的長度。"],
    "pr4": ["中點坐標是兩端點對應坐標的平均。", "平行四邊形的兩條對角線互相平分。", "利用AC與BD有相同中點，求D。"],
    "pr5": ["位置向量的分量就是終點的坐標。", "由圖判斷Q是P在哪個坐標平面上的投影。", "向量長度是各分量平方和的平方根。"],
    "ex5": ["向量BC的分量是終點坐標減去起點坐標。", "平行四邊形中，AD與BC平行且相等。", "把BC加到A的坐標上，得到D。"],
    "pr6": ["用終點減起點求AB。", "向量長度由三個分量的平方和開根號。", "C的坐標等於A的坐標加上向量AC。"],
    "ex6": ["係數積分別乘上向量的每一個分量。", "依題目的加減號合併對應分量。", "合併後的向量長度是分量平方和的平方根。"],
    "pr7": ["先把係數乘到a的各分量。", "減去b時，逐一減去對應分量。", "由所得向量的分量平方和求長度。"],
    "ex7": ["分別用終點減起點求AB與AC。", "檢查AC是否為AB的倍數。", "兩個有共同起點的向量若平行，三個端點共線。"],
    "pr8": ["先求AB，並確認A與B不重合。", "三點共線時，AC是AB的倍數。", "由已知的第一個分量決定倍數，再求另外兩個分量。"],
    "ex8": ["把線性組合寫成各分量的等式。", "先用不含k的兩個分量解出x與y。", "把x、y代入第三個分量求k。"],
    "pr9": ["把線性組合按三個分量列式。", "選擇能直接得到其中一個係數的分量。", "將求得的係數代入另一式，並用剩餘分量檢查。"],
    "ex9": ["先畫出OA與OB決定的平行四邊形。", "固定一個係數時，觀察另一個係數改變所形成的點。", "兩個係數都在區間內時，考慮它們圍成的區域，並在手寫區作圖。"],
    "pr10": ["確認題目中OA與OB不平行且都不是零向量。", "分別求x與y的範圍寬度。", "區域面積相對於平行四邊形面積的倍數，是兩個寬度的乘積。"],
    "ex10": ["由天璇指向天樞，確定延伸方向。", "用天樞減天璇得到這段方向向量。", "從天樞沿此方向再前進題目指定的倍數。"],
    "pr11": ["石椅位於BC的中點。", "中點坐標取B與C對應坐標的平均。", "重心坐標取三個頂點對應坐標的平均。"],
    "tf1": ["投影到z軸時，保留哪一個坐標？", "投影點在z軸上，另外兩個坐標應是多少？", "比較題目給的投影點與上述結果。"],
    "tf2": ["投影到yz平面時，x坐標變成0。", "分別寫出兩點投影後保留的y與z坐標。", "比較兩個投影點是否相同。"],
    "tf3": ["向量AB由終點B減起點A。", "逐一計算三個分量的差。", "比較計算結果與敘述中的向量。"],
    "tf4": ["兩個非零向量平行時，對應分量成同一比例。", "檢查比例是否一致，或計算外積。", "若其中一個是零向量，它沒有方向，需另外判斷。"],
    "tf5": ["觀察表示式中有幾個參數會變動。", "令參數取區間的兩個端點，找出對應的點。", "參數連續變動時，判斷這些點形成線段或平面區域。"],
    "q1": ["由圖確認原點O與三條邊的方向。", "沿平行於坐標軸的邊，讀出對應邊長。", "依各頂點所在位置組合三個坐標。"],
    "q2": ["投影到指定坐標軸時，保留該軸的坐標。", "投影點的另外兩個坐標為0。", "計算P與投影點的距離。"],
    "q3": ["P在指定軸上，設另外兩個坐標為0。", "先計算AB的長度，再寫出AP所需的距離。", "解距離平方的方程式，保留所有符合條件的解。"],
    "q4": ["寫出AB的三個分量。", "利用向量長度的平方等於分量平方和。", "解出未知分量的平方，考慮正負兩種可能。"],
    "q5": ["先計算2a的各分量。", "再逐項減去b的分量。", "用所得分量的平方和求長度。"],
    "q6": ["C與A、B共線，可寫成A加上AB的倍數。", "C在指定坐標平面上，對應的一個坐標為0。", "由這個條件求倍數，再求C的其餘坐標。"],
    "q7": ["求x的範圍寬度與y的範圍寬度。", "參數區域的面積倍數是兩個寬度的乘積。", "再乘上OA與OB決定的平行四邊形面積。"],
    "q8": ["距離比可以對應線段上的內分點。", "若同一距離比也允許P在線段外，考慮外分點。", "分別用分點公式計算，並列出所有符合的點。"],
    "q9": ["重心是三條中線的交點。", "重心的每個坐標是三頂點對應坐標的平均。", "分別計算三個坐標的平均。"],
    "q10": ["先求非零向量a的長度。", "方向相反表示乘上負的係數。", "調整係數，使所得向量具有題目要求的長度。"],
    "q11": ["由圖讀出對角線兩端A與B的坐標。", "把AC:CB換算成C在AB上所占的比例。", "用分點公式組合A與B的坐標。"],
    "q12": ["計算AB與AC的長度。", "角平分線把對邊分成與兩鄰邊長度成比例的兩段。", "用D的分點位置把AD表示成AB與AC的組合。"],
    "q13": ["以AB、AD、AE作為長方體的三個方向。", "找出K在這三個方向上各走了多少比例。", "把三個方向的比例寫成x、y、z。"],
    "q14": ["由A指向B寫出光束方向。", "地面在xy平面上，交點的z坐標為0。", "求參數並確認交點在由A朝向B的方向上。"],
}


def _display(parts):
    if not parts:
        return "徒手作圖，不自動評分"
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
        raise ValueError("unknown Math4A unit 2 source")
    if reviewed_source.get("local_key", key) != key or reviewed_source.get("source_section") != "2.空間向量的坐標表示法":
        raise ValueError("Math4A unit 2 source identity changed")
    seed = 0 if seed is None else int(seed)
    if seed < 0:
        raise ValueError("seed must be nonnegative")
    original = seed == 0 or key in FIXED_ORIGINAL
    if original:
        text, parts, solution, figure, reference = _original(key, reviewed_source)
    else:
        text, parts, solution, figure, reference = _variant(key, seed)
    if key == "pr10" and "承" in text and "例題" in text:
        raise ValueError("Math4A unit 2 practice 10 must remain self-contained")
    if key == "pr2":
        text += "\n三邊長請填入答案欄；等腰直角三角形的說明請寫在手寫區，說明不自動評分。"
    if key == "ex9":
        text += "\n本題為徒手作圖參考，請在手寫區作圖；作圖不自動評分。"

    media = []
    if figure is not None and not original:
        media.append({
            "url": _png_url(figure), "alt": "依變題條件繪製的圖", "origin": "generated_variant",
            "sha256": sha256(figure).hexdigest(),
        })
    else:
        for index, image in enumerate(reviewed_source.get("images") or [], 1):
            raw = figure_loader(image["file"], image["sha256"])
            if sha256(raw).hexdigest() != image["sha256"]:
                raise ValueError("Math4A unit 2 figure hash changed")
            media.append({"url": _png_url(raw), "alt": f"教材原圖 {index}", "origin": "reviewed_source",
                          "sha256": image["sha256"]})
    answer = {part["key"]: part["answer"] for part in parts}
    graded = key not in SELF_STUDY
    contract = {
        "answer_type": "multi_part",
        "parts": parts,
        "checker": "math4a_u02_source_contract",
        "checker_key": "math4a_u02_source_contract",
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
        question.update(check_mode="ungraded_self_study", answer_input_type="handwriting", practice_stage="self_study")
    if contract.get("choices"):
        question["choices"] = contract["choices"]
    if key == "pr2":
        question["ungraded_explanation"] = True
    if media:
        question["image_base64"] = media[0]["url"]
        question["visual_spec"] = {
            "kind": "image",
            "usage": "practice_scratchpad_background",
            "placement": "stem_with_handwriting",
            "handwriting_allowed": True,
            "count": len(media),
        }
    else:
        question["visual_spec"] = {"kind": "handwriting", "handwriting_allowed": True, "placement": "handwriting"}
    return question
