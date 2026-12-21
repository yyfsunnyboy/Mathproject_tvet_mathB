"""Reviewed Math4A unit 4 questions, variants, answers and tutor hints."""
from __future__ import annotations

from base64 import b64encode
from fractions import Fraction
from hashlib import sha256
from math import isqrt
import re

ORDER = [
    "ex1", "pr1", "ex2", "pr2", "ex3", "pr3", "ex4", "pr4",
    "ex5", "pr5", "ex6", "pr6", "ex7", "pr7", "ex8", "pr8", "ex9", "pr9",
    "tf1", "tf2", "tf3", "tf4", "tf5",
    "q1", "q2", "q3", "q4", "q5", "q6", "q7",
    "q8", "q9", "q10", "q11", "q12",
]
WORKSHEET = ORDER[18:]

FIGURE_ORIGINALS = {"pr7", "ex9", "pr9", "q11"}
FIXED_ORIGINAL = set(FIGURE_ORIGINALS)
FIGURE_REASON = (
    "空間原圖的頂點、邊與方向依圖判定。保留經核對的教材原題與原圖，可依審核答案評分，"
    "不把原圖套用到不同條件。原圖放在可手寫的題幹層，不放在選項中。"
)
FIXED_ORIGINAL_REASON = {key: FIGURE_REASON for key in FIGURE_ORIGINALS}

OPERATIONS = {
    "ex1": "m4a_u04_parallelepiped_volume_from_three_vectors",
    "pr1": "m4a_u04_parallelepiped_volume_inverse_parameter_two_roots",
    "ex2": "m4a_u04_third_order_determinant_evaluation",
    "pr2": "m4a_u04_third_order_determinant_evaluation_practice",
    "ex3": "m4a_u04_determinant_proportional_columns_and_sum",
    "pr3": "m4a_u04_determinant_common_factor_and_opposite_rows",
    "ex4": "m4a_u04_determinant_cofactor_expansion",
    "pr4": "m4a_u04_determinant_cofactor_sign_and_dependent_rows",
    "ex5": "m4a_u04_determinant_equation_three_roots",
    "pr5": "m4a_u04_determinant_equation_two_roots",
    "ex6": "m4a_u04_signed_triple_product_and_volume",
    "pr6": "m4a_u04_volume_inverse_parameter_two_roots",
    "ex7": "m4a_u04_volume_of_linear_combinations",
    "pr7": "m4a_u04_figure_scaled_edges_volume",
    "ex8": "m4a_u04_coplanar_points_from_origin",
    "pr8": "m4a_u04_coplanar_points_parameter",
    "ex9": "m4a_u04_figure_building_volume_choice_and_fence_area",
    "pr9": "m4a_u04_figure_building_base_area_and_height",
    "tf1": "m4a_u04_assessment_triple_product_volume_statement",
    "tf2": "m4a_u04_assessment_row_factor_statement",
    "tf3": "m4a_u04_assessment_proportional_columns_statement",
    "tf4": "m4a_u04_assessment_cofactor_sign_statement",
    "tf5": "m4a_u04_assessment_determinant_absolute_volume_statement",
    "q1": "m4a_u04_assessment_cross_product_signed_triple_product_and_volume",
    "q2": "m4a_u04_assessment_four_determinants",
    "q3": "m4a_u04_assessment_determinant_property_multiple_choice",
    "q4": "m4a_u04_assessment_determinant_equation_two_roots",
    "q5": "m4a_u04_assessment_vandermonde_volume",
    "q6": "m4a_u04_assessment_volume_preservation_multiple_choice",
    "q7": "m4a_u04_assessment_volume_two_roots_and_coplanar_parameter",
    "q8": "m4a_u04_assessment_volume_from_reverse_cross_product",
    "q9": "m4a_u04_assessment_transformed_determinant_value",
    "q10": "m4a_u04_assessment_triangle_classification_from_determinant",
    "q11": "m4a_u04_assessment_cube_figure_signed_triple_product",
    "q12": "m4a_u04_assessment_determinant_maximum_with_length_constraint",
}

BOUNDARY_NOTES = {
    "signed_and_volume": (
        "有向三重積保留正負號，平行六面體體積取絕對值且不為負。"
        "四點共平面時，三個由同一點出發的向量的行列式為0。"
    ),
    "order": "交換行列式的兩列或兩行會改變正負號；轉置不改變行列式的值。",
    "multiple_solutions": (
        "體積條件取絕對值，參數可能有兩個相異實數解；行列式方程依次數保留全部相異實根。"
        "兩個解可以交換順序填寫，重複填寫同一個解不算完整。"
    ),
    "multiple_choice": "多選題必須選出全部正確選項，漏選、多選或重複選項都不算正確。",
    "figures": FIGURE_REASON,
    "practice9": (
        "隨堂練習9列出例題9的頂點坐標與建物圖，並說明底面由OB與OC決定，可獨立作答；"
        "題面不顯示例題的體積或圍籬答案。"
    ),
}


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
    coefficient = "" if outside.numerator == 1 else str(outside.numerator)
    return rf"\frac{{{coefficient}{root}}}{{{outside.denominator}}}"


def radical_over(numerator, square):
    """Format numerator / sqrt(square), with the radical rationalized."""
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


def _tex_number(value):
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    return frac(value)


def det_tex(matrix, columns=None):
    columns = columns or len(matrix[0])
    spec = "c" * columns
    rows = r" \\ ".join(" & ".join(_entry(item) for item in row) for row in matrix)
    return rf"\(\left | {{ \begin{{array}}{{{spec}}} {rows} \end{{array}} }} \right |\)"


def _entry(item):
    if isinstance(item, str):
        return item
    return _tex_number(item)


def det(matrix):
    m = [[Fraction(item) for item in row] for row in matrix]
    if len(m) == 2:
        return m[0][0] * m[1][1] - m[0][1] * m[1][0]
    return (
        m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1])
        - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0])
        + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])
    )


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


def triple(a, b, c):
    return dot(a, cross(b, c))


def tex_vec(values, name):
    body = ",\\ ".join(_entry(value) for value in values)
    return rf"\(\vec{{{name}}}=\left ( {{ {body} }} \right )\)"


def tex_point(values, name):
    body = ",\\ ".join(_entry(value) for value in values)
    return rf"\({name}\left ( {{ {body} }} \right )\)"


def pick(seed, key, options):
    offset = sum(ord(char) for char in key)
    index = (int(seed) - 1 + offset) % len(options)
    return options[index]


def _part(key, label, answer, checker, **extra):
    return {"key": key, "label": label, "answer": str(answer), "checker": checker, "scored": True, **extra}


def num_part(key, label, value, **extra):
    return _part(key, label, value if isinstance(value, str) else frac(value), "number", **extra)


def vec_part(key, label, values):
    return _part(key, label, point(values), "vector", dimension=3)


def scalar_solutions(values, label, variable):
    values = tuple(Fraction(value) for value in values)
    if len(values) < 2 or len(values) != len(set(values)):
        raise ValueError("Expected distinct scalar solutions")
    return [
        _part(f"solution{index}", f"{label}（第{index}個解）", frac(value), "number",
              dimension=1, unordered_group="solutions", expression=variable)
        for index, value in enumerate(sorted(values), 1)
    ]


TF_CHOICES = [{"label": "○", "value": "○", "text": "○"}, {"label": "×", "value": "×", "text": "×"}]


def tf_part(answer):
    return _part("truth", "○ 或 ×", answer, "true_false", choices=TF_CHOICES)


def choice_part(key, label, answer, options):
    choices = [
        {"label": str(index), "value": str(index), "text": str(text)}
        for index, text in enumerate(options, 1)
    ]
    return _part(key, label, answer, "choice", choices=choices)


def multi_part(answer, options):
    choices = [
        {"label": str(index), "value": str(index), "text": text}
        for index, text in enumerate(options, 1)
    ]
    return _part("selection", "選出所有正確選項（可複選）", ",".join(str(item) for item in answer),
                 "multi_choice", choices=choices)


def _png_url(raw):
    return "data:image/png;base64," + b64encode(raw).decode("ascii")


Q3_OPTIONS = [
    ("transpose", det_tex([[r"a_{ 1 }", r"b_{ 1 }", r"c_{ 1 }"], [r"a_{ 2 }", r"b_{ 2 }", r"c_{ 2 }"],
                           [r"a_{ 3 }", r"b_{ 3 }", r"c_{ 3 }"]])),
    ("cycle", det_tex([[r"b_{ 1 }", r"b_{ 2 }", r"b_{ 3 }"], [r"c_{ 1 }", r"c_{ 2 }", r"c_{ 3 }"],
                       [r"a_{ 1 }", r"a_{ 2 }", r"a_{ 3 }"]])),
    ("scaled", det_tex([[r"a_{ 1 }", r"2a_{ 2 }", r"a_{ 3 }"], [r"b_{ 1 }", r"2b_{ 2 }", r"b_{ 3 }"],
                        [r"2c_{ 1 }", r"4c_{ 2 }", r"2c_{ 3 }"]])),
    ("row_add", det_tex([[r"a_{ 1 }", r"a_{ 2 }", r"a_{ 3 }"],
                         [r"b_{ 1 } -c_{ 1 }", r"b_{ 2 } -c_{ 2 }", r"b_{ 3 } -c_{ 3 }"],
                         [r"c_{ 1 }", r"c_{ 2 }", r"c_{ 3 }"]])),
    ("column_add", det_tex([[r"a_{ 1 } +a_{ 3 }", r"a_{ 2 } -2a_{ 3 }", r"a_{ 3 }"],
                            [r"b_{ 1 } +b_{ 3 }", r"b_{ 2 } -2b_{ 3 }", r"b_{ 3 }"],
                            [r"c_{ 1 } +c_{ 3 }", r"c_{ 2 } -2c_{ 3 }", r"c_{ 3 }"]])),
]
Q3_DISTRACTORS = [
    ("swap", det_tex([[r"b_{ 1 }", r"b_{ 2 }", r"b_{ 3 }"], [r"a_{ 1 }", r"a_{ 2 }", r"a_{ 3 }"],
                      [r"c_{ 1 }", r"c_{ 2 }", r"c_{ 3 }"]])),
    ("sign", "-" + det_tex([[r"a_{ 1 }", r"a_{ 2 }", r"a_{ 3 }"], [r"b_{ 1 }", r"b_{ 2 }", r"b_{ 3 }"],
                           [r"c_{ 1 }", r"c_{ 2 }", r"c_{ 3 }"]])),
    ("double_row", det_tex([[r"2a_{ 1 }", r"2a_{ 2 }", r"2a_{ 3 }"], [r"b_{ 1 }", r"b_{ 2 }", r"b_{ 3 }"],
                            [r"c_{ 1 }", r"c_{ 2 }", r"c_{ 3 }"]])),
]
Q3_EQUAL = {"transpose", "cycle", "row_add", "column_add"}

Q6_OPTIONS = [
    ("neg_all", r"\(-\vec{a},\ -\vec{b},\ -\vec{c}\)", -1),
    ("double_all", r"\(2\vec{a},\ 2\vec{b},\ 2\vec{c}\)", 8),
    ("product_one", r"\(2\vec{a},\ 3\vec{b},\ \frac { 1 } { 6 }\vec{c}\)", 1),
    ("shear", r"\(\vec{a},\ \vec{a}\ +\vec{b},\ \vec{a}\ +\vec{b}\ +\vec{c}\)", 1),
]
Q6_DISTRACTORS = [
    ("neg_one", r"\(-\vec{a},\ \vec{b},\ \vec{c}\)", -1),
    ("double_one", r"\(2\vec{a},\ \vec{b},\ \vec{c}\)", 2),
    ("half", r"\(\vec{a},\ \vec{b},\ \frac { 1 } { 2 }\vec{c}\)", Fraction(1, 2)),
    ("swap", r"\(\vec{b},\ \vec{a},\ \vec{c}\)", -1),
]


def _original(key, source):
    text = source["problem_text"]
    reference = []
    solution = source.get("detailed_solution") or ""
    if key == "ex1":
        value = triple((2, 2, 1), (2, -1, 1), (1, 3, 1))
        parts = [num_part("volume", "體積", abs(value))]
        solution = f"三重積為{frac(value)}，體積取其絕對值，為{frac(abs(value))}。"
    elif key == "pr1":
        parts = scalar_solutions([-4, 0], "k", "k")
        solution = "三重積為3(k+4)-12。體積為6，所以k+4-4=±2，k=-4或0。"
    elif key == "ex2":
        parts = [num_part("d1", "(1)", det([[1, 8, 7], [2, 9, 6], [3, 4, 5]])),
                 num_part("d2", "(2)", det([[1, 2, 3], [0, 4, 5], [0, 0, 6]]))]
        solution = "(1) 行列式的值為-48。(2) 上三角行列式為對角線乘積1×4×6=24。"
    elif key == "pr2":
        parts = [num_part("d1", "(1)", det([[1, 2, 2], [1, 3, 1], [2, 0, 5]])),
                 num_part("d2", "(2)", det([[1, 2, 0], [3, 4, 5], [6, 0, 7]]))]
        solution = "(1) 行列式的值為-3。(2) 行列式的值為46。"
    elif key == "ex3":
        first = det([[22, 3, 4], [33, 4, 5], [55, 6, 7]])
        second = det([[-29, 4, 9], [37, 97, 83], [-53, 3, 7]]) + det([[29, 4, 9], [-38, 97, 83], [53, 3, 7]])
        parts = [num_part("d1", "(1)", first), num_part("d2", "(2)", second)]
        solution = "(1) 第一行等於第二行加第三行，行列式為0。(2) 兩個行列式相加後為1。"
    elif key == "pr3":
        first = det([[45, 35, 5], [5, 28, 0], [16, 0, 4]])
        second = det([[123, 456, 789], [101, 102, 103], [5, -7, 9]]) + det([[123, 456, 789], [101, 102, 103], [-5, 7, -9]])
        parts = [num_part("d1", "(1)", first), num_part("d2", "(2)", second)]
        solution = "(1) 行列式的值為2100。(2) 兩個行列式的第三列互為相反數，和為0。"
    elif key == "ex4":
        parts = [num_part("d1", "(1)", det([[3, 123, 361], [0, 2, 5], [0, -3, 4]])),
                 num_part("d2", "(2)", det([[3, 43, 31], [-1, -11, 23], [-5, -53, 116]]))]
        solution = "(1) 沿第一行展開得3×(8+15)=69。(2) 行列式的值為-190。"
    elif key == "pr4":
        left = det([[1, 2, 3], [0, 0, 4], [7, 6, 5]])
        minor = det([[1, 2], [7, 6]])
        parts = [num_part("k", "(1) k", Fraction(left, minor)),
                 num_part("d2", "(2)", det([[1, 1, 2], [47, 48, 92], [333, 334, 668]]))]
        solution = "(1) 4的餘因子帶負號，k=-4。(2) 第三行是第一行的兩倍，行列式為0；計算值為4。".replace(
            "行列式為0；計算值為4", "行列式為4")
        solution = "(1) 依第二列展開，餘因子的符號為負，k=-4。(2) 行列式的值為4。"
    elif key == "ex5":
        parts = scalar_solutions([-5, 2, 3], "x", "x")
        solution = "行列式為(x-2)(x-3)(x+5)乘上非零常數，x=-5、2或3。"
    elif key == "pr5":
        parts = scalar_solutions([-3, 5], "x", "x")
        solution = "行列式為0時，x=-3或5。"
    elif key == "ex6":
        value = triple((-1, 2, 3), (2, -1, -2), (3, -2, 1))
        parts = [num_part("volume", "體積", abs(value))]
        solution = f"有向三重積為{frac(value)}，體積為絕對值{frac(abs(value))}。"
    elif key == "pr6":
        parts = scalar_solutions([0, 2], "k", "k")
        solution = "體積為5，得到k=0或2。"
    elif key == "ex7":
        parts = [num_part("volume", "體積", 8)]
        solution = "線性組合的係數行列式絕對值為2，新體積為2×4=8。"
    elif key == "pr7":
        parts = [num_part("volume", "體積", 6)]
        solution = "三邊分別乘上1/2、2/3、3/4，體積為24×1/2×2/3×3/4=6。"
    elif key == "ex8":
        parts = [num_part("a", "a", -2, expression="a")]
        solution = "四點共平面時OA、OB、OC的行列式為0，a=-2。"
    elif key == "pr8":
        parts = [num_part("a", "a", -1, expression="a")]
        solution = "AB、AC、AD的行列式為0，a=-1。"
    elif key == "ex9":
        volume = abs(triple((-1, 2, 2), (2, 2, 8), (5, 0, 0)))
        parts = [
            choice_part("choice", "(1) 體積（單選）", "3", ["20", "40", "60", "80"]),
            num_part("fence", "(2) 四片圍籬的面積和（四捨五入到整數位）", 64, required_form="integer"),
        ]
        solution = f"體積為{frac(volume)}，選③。四片圍籬面積和為36+20√2，四捨五入到整數位為64。"
    elif key == "pr9":
        area_square = dot(cross((2, 2, 8), (5, 0, 0)), cross((2, 2, 8), (5, 0, 0)))
        parts = [
            num_part("base", "(1) 底面積", radical(area_square)),
            num_part("height", "(2) 高", rf"\frac{{6}}{{\sqrt{{17}}}}"),
        ]
        solution = "底面由OB與OC決定，底面積為10√17。體積60除以底面積，高為6/√17。"
    elif key == "tf1":
        parts = [tf_part("○")]
        solution = "不共平面的三個向量所決定的平行六面體體積等於三重積的絕對值，敘述正確。"
    elif key == "tf2":
        left = det([[2, 4, 6], [6, 2, 4], [4, 6, 2]])
        right = 2 * det([[1, 2, 3], [3, 1, 2], [2, 3, 1]])
        parts = [tf_part("○" if left == right else "×")]
        solution = f"左邊為{frac(left)}，右邊為{frac(right)}。三列各提出因數2，倍數應為8，敘述錯誤。"
    elif key == "tf3":
        value = det([[2, 22, 222], [3, 33, 333], [5, 55, 777]])
        parts = [tf_part("○" if value == 0 else "×")]
        solution = f"行列式的值為{frac(value)}，敘述正確。"
    elif key == "tf4":
        left = det([[0, 6, 7], [5, 4, 3], [0, 8, 9]])
        right = 5 * det([[6, 7], [8, 9]])
        parts = [tf_part("○" if left == right else "×")]
        solution = f"沿第一行展開時5的餘因子帶負號。左邊為{frac(left)}，右邊為{frac(right)}，敘述錯誤。"
    elif key == "tf5":
        parts = [tf_part("○")]
        solution = "平行六面體體積等於所列行列式的絕對值，敘述正確。"
    elif key == "q1":
        a, b = (1, -1, 0), (0, 1, 0)
        c, d = (2, 3, 4), (-1, 1, 1)
        ac, ad, ab = sub(c, a), sub(d, a), sub(b, a)
        product = cross(ac, ad)
        signed = dot(ab, product)
        parts = [
            vec_part("cross", r"(1) \(\overrightarrow{AC}\times\overrightarrow{AD}\)", product),
            num_part("signed", r"(2) \(\overrightarrow{AB}\cdot(\overrightarrow{AC}\times\overrightarrow{AD})\)", signed),
            num_part("volume", "(3) 平行六面體體積", abs(signed)),
        ]
        solution = f"AC×AD={point(product)}，有向三重積為{frac(signed)}，體積為{frac(abs(signed))}。"
    elif key == "q2":
        matrices = [
            [[4, 2, 1], [5, 3, 2], [6, 1, 3]],
            [[10, 30, 40], [37, 53, 91], [22, 66, 88]],
            [[3, 9, 27], [0, 5, 25], [-1, 2, 4]],
            [[1, 2, 4], [3, 9, 27], [1, 7, 49]],
        ]
        parts = [num_part(f"d{index}", f"({index})", det(matrix)) for index, matrix in enumerate(matrices, 1)]
        solution = "四個行列式的值依序為" + "、".join(frac(det(matrix)) for matrix in matrices) + "。"
    elif key == "q3":
        parts = [multi_part([1, 2, 4, 5], [text for _name, text in Q3_OPTIONS])]
        solution = "轉置、兩次列交換、把一列的倍數加到另一列、把一行的倍數加到另一行，都不改變行列式。選項(3)是原值的4倍。正確選項為(1)、(2)、(4)、(5)。"
    elif key == "q4":
        parts = scalar_solutions([-1, 1], "x", "x")
        solution = "行列式為(x-1)(x+1)，x=-1或1。"
    elif key == "q5":
        value = triple((1, 2, 4), (1, 3, 9), (1, 4, 16))
        parts = [num_part("volume", "體積", abs(value))]
        solution = f"三重積為{frac(value)}，體積為{frac(abs(value))}。"
    elif key == "q6":
        parts = [multi_part([1, 3, 4], [text for _name, text, _factor in Q6_OPTIONS])]
        solution = "三個向量同時變號，行列式變號但絕對值不變；(3)的倍數乘積為1；(4)的列運算不改變行列式。(2)的體積為8V。正確選項為(1)、(3)、(4)。"
    elif key == "q7":
        parts = scalar_solutions([-5, 1], "(1) a", "a") + [
            num_part("coplanar", "(2) 共平面時的 a", -2, expression="a"),
        ]
        solution = "(1) 體積為3，a=-5或1。(2) 四點共平面時行列式為0，a=-2。"
    elif key == "q8":
        signed = dot((1, -2, -3), (3, 2, 1))
        parts = [num_part("volume", "體積", abs(signed))]
        solution = f"循環置換不改變有向三重積，a·(b×c)=b·(c×a)={frac(signed)}，體積為{frac(abs(signed))}。"
    elif key == "q9":
        parts = [num_part("value", "行列式的值", 45)]
        solution = "變換後的行列式等於1×3×5倍的原行列式，3×15=45。"
    elif key == "q10":
        parts = [_part("kind", "三角形的種類", "isosceles", "classification")]
        solution = "行列式為0等價於(a-b)(b-c)(c-a)=0，所以△ABC至少有兩邊相等，包含正三角形。"
    elif key == "q11":
        parts = [num_part("signed", r"\((\overrightarrow{AB}\times\overrightarrow{AD})\cdot\overrightarrow{CE}\)", 8)]
        solution = "依圖中的方向，(AB×AD)·CE=+8。這是有向值，符號由圖中的方向決定。"
    elif key == "q12":
        normal = cross((1, 2, 3), (3, 2, 1))
        length_square = dot(normal, normal)
        maximum = isqrt(int(length_square * 6))
        parts = [num_part("maximum", "最大值", maximum)]
        solution = f"a×b={point(normal)}，長度為√{length_square}。|c|=√6，最大值為√{length_square}×√6={maximum}。"
    else:
        raise ValueError(f"unknown source {key}")
    return text, parts, solution, reference


def _volume_text(a, b, c):
    return f"求向量 {tex_vec(a, 'a')}, {tex_vec(b, 'b')}, {tex_vec(c, 'c')} 所決定的平行六面體之體積。"


def _linear_roots(base, coefficient_vector, index, volume):
    """Solve |constant + slope*k| = volume for the unknown coordinate."""
    roots = []
    probe0 = list(coefficient_vector)
    probe1 = list(coefficient_vector)
    probe0[index] = 0
    probe1[index] = 1
    constant = triple(*[probe0 if vector is coefficient_vector else vector for vector in base])
    shifted = triple(*[probe1 if vector is coefficient_vector else vector for vector in base])
    slope = shifted - constant
    if slope == 0:
        raise ValueError("parameter does not change the determinant")
    for target in (volume, -volume):
        roots.append(Fraction(target - constant, slope))
    if len(set(roots)) != 2:
        raise ValueError("parameter roots are not distinct")
    return roots


def _variant(key, seed):
    reference = []
    if key == "q5":
        p, q, r = pick(seed, key, [
            (1, 3, 5), (2, 4, 5), (-1, 1, 3), (0, 2, 3),
            (1, 4, 6), (-2, 0, 1), (2, 3, 6), (1, 2, 5),
        ])
        a, b, c = (1, p, p * p), (1, q, q * q), (1, r, r * r)
        value = triple(a, b, c)
        if value != (q - p) * (r - p) * (r - q):
            raise ValueError("Vandermonde value changed")
        text = _volume_text(a, b, c)
        parts = [num_part("volume", "體積", abs(value))]
        solution = f"這是范德蒙行列式，值為({q}-{p})({r}-{p})({r}-{q})={frac(value)}，體積為{frac(abs(value))}。"
    elif key in {"ex1", "ex6"}:
        a, b, c = pick(seed, key, [
            ((1, 2, 0), (0, 1, 3), (2, -1, 1)),
            ((2, 0, 1), (1, 3, -1), (-1, 2, 2)),
            ((3, 1, 1), (0, 2, -2), (1, 1, 4)),
            ((1, -2, 2), (3, 1, 0), (0, 2, 3)),
            ((2, 2, -1), (-1, 1, 3), (1, 0, 2)),
            ((1, 3, 2), (2, -1, 1), (0, 1, -3)),
            ((4, 1, 0), (1, 2, 2), (-2, 0, 1)),
        ])
        value = triple(a, b, c)
        if value == 0:
            raise ValueError("coplanar volume variant")
        text = _volume_text(a, b, c)
        parts = [num_part("volume", "體積", abs(value))]
        solution = f"有向三重積為{frac(value)}，體積為絕對值{frac(abs(value))}。"
    elif key in {"pr1", "pr6"}:
        a, b, fixed, index, volume = pick(seed, key, [
            ((1, 2, -1), (2, 2, 1), (-1, "k", 1), 1, 3),
            ((2, 1, 1), (1, -1, 2), ("k", 1, -1), 0, 4),
            ((1, 0, 2), (0, 2, 1), (1, 1, "k"), 2, 5),
            ((3, 1, 0), (1, 2, 1), (0, "k", 2), 1, 2),
            ((1, 1, 3), (2, 0, 1), ("k", -1, 1), 0, 6),
            ((2, -1, 1), (1, 1, 0), (1, 2, "k"), 2, 3),
        ])
        roots = _linear_roots((a, b, fixed), fixed, index, volume)
        text = (
            f"已知向量 {tex_vec(a, 'a')}, {tex_vec(b, 'b')}, {tex_vec(fixed, 'c')} "
            f"所決定的平行六面體之體積為{volume}，求實數k的值。"
        )
        parts = scalar_solutions(roots, "k", "k")
        solution = "體積取絕對值，得到兩個相異的k：" + "、".join(frac(value) for value in sorted(roots)) + "。"
    elif key in {"ex2", "pr2"}:
        first, second = pick(seed, key, [
            ([[2, 1, 3], [1, 0, 4], [3, 2, 1]], [[2, 1, 5], [0, 3, 4], [0, 0, -2]]),
            ([[1, 4, 2], [3, 1, 0], [2, 5, 1]], [[-1, 2, 0], [0, 4, 3], [0, 0, 5]]),
            ([[0, 2, 1], [3, 1, 4], [1, 2, 2]], [[3, -2, 1], [0, 2, 6], [0, 0, 4]]),
            ([[4, 1, 2], [0, 3, 1], [2, 2, 5]], [[1, 7, 2], [0, -3, 1], [0, 0, 2]]),
            ([[2, 3, 1], [1, 1, 5], [0, 4, 2]], [[4, 0, 3], [0, 1, 8], [0, 0, -3]]),
            ([[1, 0, 3], [2, 4, 1], [3, 1, 2]], [[-2, 1, 1], [0, 5, 2], [0, 0, 3]]),
        ])
        text = "求下列三階行列式的值。\n(1)" + det_tex(first) + "。 (2)" + det_tex(second) + "。"
        parts = [num_part("d1", "(1)", det(first)), num_part("d2", "(2)", det(second))]
        solution = f"(1) {frac(det(first))}。(2) 上三角行列式為對角線乘積，值為{frac(det(second))}。"
    elif key in {"ex3", "pr3"}:
        mode = key
        p, q, r, s, t, u = pick(seed, key, [
            (2, 3, 5, 4, 6, 7), (3, 1, 4, 2, 5, 8), (1, 4, 2, 6, 3, 9),
            (4, 2, 1, 3, 7, 5), (2, 5, 3, 1, 4, 6), (5, 3, 2, 7, 1, 4),
        ])
        if mode == "ex3":
            first = [[p + s, p, s], [q + t, q, t], [r + u, r, u]]
            left = [[-p * 3 + 1, s, 9], [q * 5, 17, 13], [-r * 4 - 1, t, 7]]
            right = [[p * 3 - 1, s, 9], [-q * 5 + 1, 17, 13], [r * 4 + 1, t, 7]]
            first_reason = "第一行等於第二行加第三行"
        else:
            factor = pick(seed, key + "factor", [2, 3, 4, 5])
            first = [[factor * p, factor * s, p], [q, factor * t, 0], [r, 0, u]]
            left = [[p * 11, q * 12, r * 13], [s + 7, t + 8, u + 9], [p, -q, r]]
            right = [[p * 11, q * 12, r * 13], [s + 7, t + 8, u + 9], [-p, q, -r]]
            first_reason = "提出各行的公因數後計算"
        second = det(left) + det(right)
        text = (
            "求下列三階行列式的值。\n(1)" + det_tex(first)
            + "。 (2)" + det_tex(left) + "+" + det_tex(right) + "。"
        )
        parts = [num_part("d1", "(1)", det(first)), num_part("d2", "(2)", second)]
        solution = f"(1) {first_reason}，值為{frac(det(first))}。(2) 兩個行列式的和為{frac(second)}。"
    elif key == "ex4":
        first, second = pick(seed, key, [
            ([[2, 45, 17], [0, 3, 1], [0, -2, 4]], [[2, 21, 15], [-1, -8, 12], [-3, -20, 31]]),
            ([[-3, 18, 29], [0, 1, 5], [0, 4, 2]], [[1, 13, 22], [2, 27, 41], [-1, -9, 17]]),
            ([[4, 33, 12], [0, -1, 3], [0, 2, 5]], [[3, 25, 11], [1, 9, 14], [2, 19, -6]]),
            ([[5, 21, 40], [0, 2, -3], [0, 1, 6]], [[-2, 17, 9], [3, -14, 20], [1, 8, 33]]),
            ([[1, 52, 16], [0, 4, 7], [0, -3, 2]], [[4, 31, -7], [-2, -12, 18], [3, 26, 5]]),
            ([[-2, 14, 37], [0, 5, 1], [0, 3, -4]], [[1, 19, 28], [3, 58, 80], [-2, -35, 13]]),
        ])
        text = "求下列三階行列式的值。\n(1)" + det_tex(first) + "。 (2)" + det_tex(second) + "。"
        parts = [num_part("d1", "(1)", det(first)), num_part("d2", "(2)", det(second))]
        solution = f"(1) 沿第一行用餘因子展開，值為{frac(det(first))}。(2) 值為{frac(det(second))}。"
    elif key == "pr4":
        matrix, minor, second = pick(seed, key, [
            ([[2, 1, 4], [0, 0, 3], [5, 4, 1]], [[2, 1], [5, 4]], [[1, 2, 3], [21, 41, 62], [4, 8, 13]]),
            ([[1, 3, 2], [0, 0, -2], [4, 5, 6]], [[1, 3], [4, 5]], [[2, 1, 1], [13, 15, 14], [31, 32, 30]]),
            ([[3, 1, 5], [0, 0, 5], [2, 4, 1]], [[3, 1], [2, 4]], [[1, 1, 3], [12, 14, 35], [23, 25, 70]]),
            ([[2, 5, 1], [0, 0, -4], [3, 2, 7]], [[2, 5], [3, 2]], [[3, 2, 1], [17, 19, 16], [41, 43, 39]]),
            ([[4, 1, 3], [0, 0, 2], [1, 6, 2]], [[4, 1], [1, 6]], [[1, 3, 2], [22, 65, 45], [15, 46, 29]]),
            ([[1, 2, 6], [0, 0, 6], [5, 3, 4]], [[1, 2], [5, 3]], [[2, 2, 5], [11, 13, 27], [34, 36, 86]]),
        ])
        if det(minor) == 0:
            raise ValueError("minor is zero")
        text = (
            "(1)已知 " + det_tex(matrix) + " = k × " + det_tex(minor) + "，求實數k的值。\n"
            "(2)求三階行列式 " + det_tex(second) + " 的值。"
        )
        parts = [num_part("k", "(1) k", Fraction(det(matrix), det(minor))), num_part("d2", "(2)", det(second))]
        solution = f"(1) 依含有該元素的列展開並注意餘因子符號，k={frac(Fraction(det(matrix), det(minor)))}。(2) 值為{frac(det(second))}。"
    elif key == "ex5":
        p, q = pick(seed, key, [(1, 4), (2, 4), (-1, 3), (1, 5), (-2, 2), (3, 4), (-3, 1)])
        if p == q:
            raise ValueError("duplicate rows")
        roots = [p, q, -(p + q)]
        if len(set(roots)) != 3:
            raise ValueError("roots not distinct")
        def cube(value):
            return f"({value}) ^ {{ 3 }}" if value < 0 else f"{value} ^ {{ 3 }}"

        matrix = [[1, "x", "x ^ { 3 }"], [1, p, cube(p)], [1, q, cube(q)]]
        text = "已知實數x滿足 " + det_tex(matrix) + "=0，求x的值。"
        parts = scalar_solutions(roots, "x", "x")
        solution = "三個相異實根為" + "、".join(str(value) for value in sorted(roots)) + "。"
    elif key == "pr5":
        p, q = pick(seed, key, [(2, -4), (1, 6), (-2, 4), (3, -1), (4, -5), (-6, 2), (7, 1)])
        matrix = [[1, 1, 1], ["x", p, q], ["x ^ { 2 }", p * p, q * q]]
        text = "已知實數x滿足 " + det_tex(matrix) + "=0，求x的值。"
        parts = scalar_solutions([p, q], "x", "x")
        solution = f"x={p}或{q}。"
    elif key == "q4":
        m = pick(seed, key, [2, 3, 4, 5, -2, -3, 6])
        # Determinant is m(x^2-m^2), so the roots are x=m and x=-m.
        matrix = [[1, 1, 1], [m, m, "x"], [m, "-x", "x"]]
        text = "已知實數x滿足 " + det_tex(matrix) + "=0，求x的值。"
        if det([[1, 1, 1], [m, m, m], [m, -m, m]]) != 0 or det([[1, 1, 1], [m, m, -m], [m, m, -m]]) != 0:
            raise ValueError("equation roots changed")
        if det([[1, 1, 1], [m, m, 0], [m, 0, 0]]) == 0:
            raise ValueError("equation has extra roots")
        parts = scalar_solutions([-m, m], "x", "x")
        solution = f"行列式為0時，x={-m}或{m}。"
    elif key == "ex7":
        volume, p, q = pick(seed, key, [(3, 2, -1), (5, 3, 2), (2, -2, 3), (6, 1, -3), (4, 4, 1), (7, -1, -2)])
        factor = abs(p)
        text = (
            r"已知向量 \(\vec{a}=\left ( { a_{ 1 } ,\ a_{ 2 } ,\ a_{ 3 } } \right ),\ "
            r"\vec{b}=\left ( { b_{ 1 } ,\ b_{ 2 } ,\ b_{ 3 } } \right ),\ "
            r"\vec{c}=\left ( { c_{ 1 } ,\ c_{ 2 } ,\ c_{ 3 } } \right )\) "
            f"所決定的平行六面體之體積為{volume}，求向量 "
            rf"\({p}\vec{{a}}\ +{q if q >= 0 else ''}{''}\vec{{b}},\ \vec{{b}}\ {'+' if q < 0 else '-'}{abs(q)}\vec{{c}},\ \vec{{c}}\) "
            "所決定的平行六面體之體積。"
        )
        text = (
            r"已知向量 \(\vec{a}=\left ( { a_{ 1 } ,\ a_{ 2 } ,\ a_{ 3 } } \right ),\ "
            r"\vec{b}=\left ( { b_{ 1 } ,\ b_{ 2 } ,\ b_{ 3 } } \right ),\ "
            r"\vec{c}=\left ( { c_{ 1 } ,\ c_{ 2 } ,\ c_{ 3 } } \right )\) "
            f"所決定的平行六面體之體積為{volume}，求向量 "
            + rf"\({'' if p == 1 else '-' if p == -1 else p}\vec{{a}}\ {'+' if q >= 0 else '-'}{'' if abs(q) == 1 else abs(q)}\vec{{b}},\ \vec{{b}}\ {'-' if q >= 0 else '+'}{'' if abs(q) == 1 else abs(q)}\vec{{c}},\ \vec{{c}}\) "
            + "所決定的平行六面體之體積。"
        )
        parts = [num_part("volume", "體積", factor * volume)]
        solution = f"係數行列式的絕對值為{factor}，新體積為{factor}×{volume}={factor * volume}。"
    elif key in {"ex8", "pr8"}:
        shift = pick(seed, key, [0, 1, -1, 2, -2, 3])
        if key == "ex8":
            origin = (shift, 0, 0)
            a_point = (1 + shift, 1, 1)
            b_point = (2 + shift, 3, 1)
            c_xy = (1 + shift, 4)
            oa, ob = sub(a_point, origin), sub(b_point, origin)
            # det(OA, OB, OC) = 0, linear in a.
            names = ("O", "A", "B", "C")
        else:
            origin = (1 + shift, 1, 1)
            a_point = (2 + shift, 1, 0)
            b_point = (1 + shift, 2, 1)
            c_xy = None
            oa, ob = sub(a_point, origin), sub(b_point, origin)
            names = ("A", "B", "C", "D")
        normal = cross(oa, ob)
        if key == "ex8":
            fixed = (c_xy[0] - origin[0], c_xy[1] - origin[1])
            # normal_x*fixed_x + normal_y*fixed_y + normal_z*(a-origin_z)=0
            answer = Fraction(origin[2]) - Fraction(normal[0] * fixed[0] + normal[1] * fixed[1], normal[2])
            c_text = tex_point((c_xy[0], c_xy[1], "a"), "C")
            points = [tex_point(origin, "O"), tex_point(a_point, "A"), tex_point(b_point, "B"), c_text]
        else:
            # D=(a, a, 3): normal_x*(a-ox)+normal_y*(a-oy)+normal_z*(3-oz)=0
            coefficient = normal[0] + normal[1]
            answer = Fraction(normal[0] * origin[0] + normal[1] * origin[1] - normal[2] * (3 - origin[2]), coefficient)
            points = [tex_point(origin, "A"), tex_point(a_point, "B"), tex_point(b_point, "C"),
                      tex_point(("a", "a", 3), "D")]
        if normal[2] == 0 and key == "ex8":
            raise ValueError("parameter absent")
        text = "在空間中，已知四點 " + ", ".join(points) + " 落在同一平面上，求實數a的值。"
        parts = [num_part("a", "a", answer, expression="a")]
        solution = f"由三個向量共平面時行列式為0，a={frac(answer)}。"
    elif key == "tf1":
        order = pick(seed, key, ["abc", "bac", "acb", "cba", "abs"])
        expressions = {
            "abc": (r"\left | { \left ( { \vec{a}\ \times \vec{b} } \right )\ ．\ \vec{c} } \right |", "○"),
            "bac": (r"\left | { \left ( { \vec{b}\ \times \vec{a} } \right )\ ．\ \vec{c} } \right |", "○"),
            "acb": (r"\left | { \left ( { \vec{a}\ \times \vec{c} } \right )\ ．\ \vec{b} } \right |", "○"),
            "cba": (r"\left | { \left ( { \vec{c}\ \times \vec{b} } \right )\ ．\ \vec{a} } \right |", "○"),
            "abs": (r"\left ( { \vec{a}\ \times \vec{b} } \right )\ ．\ \vec{c}", "×"),
        }
        expression, answer = expressions[order]
        text = (
            "下列敘述對的打「○」，錯的打「×」。\n"
            r"由不共平面的三個向量 \(\vec{a},\ \vec{b},\ \vec{c}\) 所決定的平行六面體之體積為\(" + expression + r"\)。"
        )
        parts = [tf_part(answer)]
        solution = "體積是有向三重積的絕對值。交換順序可能改變有向值的符號，但絕對值不變；沒有絕對值的有向值不一定等於體積。"
    elif key == "tf2":
        factor, claimed = pick(seed, key, [(3, 3), (2, 8), (3, 27), (4, 4), (2, 4), (5, 125)])
        base = [[1, 2, 3], [3, 1, 2], [2, 3, 1]]
        scaled = [[factor * value for value in row] for row in base]
        left, right = det(scaled), claimed * det(base)
        text = (
            "下列敘述對的打「○」，錯的打「×」。\n"
            + det_tex(scaled) + f" = {claimed} × " + det_tex(base) + "。"
        )
        parts = [tf_part("○" if left == right else "×")]
        solution = f"三列各有因數{factor}，提出後倍數為{factor ** 3}。左邊為{frac(left)}，右邊為{frac(right)}。"
    elif key == "tf3":
        matrix, = pick(seed, key, [
            ([[1, 2, 5], [3, 4, 11], [2, 1, 7]],),
            ([[2, 3, 7], [1, 5, 8], [4, 1, 13]],),
            ([[1, 3, 4], [2, 1, 5], [3, 2, 6]],),
            ([[3, 1, 2], [1, 4, 3], [2, 2, 5]],),
            ([[2, 1, 4], [5, 3, 9], [1, 2, 6]],),
            ([[4, 2, 3], [1, 1, 5], [3, 3, 2]],),
        ])
        value = det(matrix)
        text = "下列敘述對的打「○」，錯的打「×」。\n" + det_tex(matrix) + "=0。"
        parts = [tf_part("○" if value == 0 else "×")]
        solution = f"行列式的值為{frac(value)}。"
    elif key == "tf4":
        entry, sign = pick(seed, key, [(3, 1), (4, -1), (2, 1), (6, -1), (5, 1), (7, -1)])
        matrix = [[0, 2, 5], [entry, 4, 3], [0, 1, 6]]
        minor = [[2, 5], [1, 6]]
        left = det(matrix)
        right = sign * entry * det(minor)
        text = (
            "下列敘述對的打「○」，錯的打「×」。\n"
            + det_tex(matrix) + f" = {'-' if sign < 0 else ''}{entry} × " + det_tex(minor) + "。"
        )
        parts = [tf_part("○" if left == right else "×")]
        solution = f"左邊為{frac(left)}，右邊為{frac(right)}。展開時要計入餘因子的符號。"
    elif key == "tf5":
        absolute = pick(seed, key, [True, False, True, False, True, False])
        body = det_tex([[2, 5, r"c_{ 1 }"], [3, 6, r"c_{ 2 }"], [4, 7, r"c_{ 3 }"]])
        ending = " 的絕對值" if absolute else ""
        text = (
            "下列敘述對的打「○」，錯的打「×」。\n"
            r"由 \(\vec{a}=\left ( { 2,\ 3,\ 4 } \right ),\ \vec{b}=\left ( { 5,\ 6,\ 7 } \right ),\ "
            r"\vec{c}=\left ( { c_{ 1 } ,\ c_{ 2 } ,\ c_{ 3 } } \right )\) 所決定的平行六面體之體積為 "
            + body + ending + "。"
        )
        parts = [tf_part("○" if absolute else "×")]
        solution = "體積等於行列式的絕對值。行列式本身可能為負，不能直接作為體積。"
    elif key == "q1":
        points = pick(seed, key, [
            ((0, 1, 1), (1, 0, 2), (2, 2, 0), (1, 3, 4)),
            ((1, 0, -1), (2, 1, 1), (0, 3, 2), (-1, 1, 0)),
            ((2, -1, 1), (0, 1, 1), (3, 1, 4), (1, 0, 3)),
            ((-1, 1, 2), (1, 2, 0), (0, -1, 3), (2, 1, 1)),
            ((0, 0, 1), (2, 1, 0), (1, 3, 2), (-1, 2, 4)),
            ((1, 2, 1), (3, 0, 2), (2, 4, -1), (0, 1, 3)),
        ])
        a, b, c, d = points
        ab, ac, ad = sub(b, a), sub(c, a), sub(d, a)
        product = cross(ac, ad)
        signed = dot(ab, product)
        if signed == 0:
            raise ValueError("degenerate")
        text = (
            "已知空間中四點 " + ", ".join(tex_point(value, name) for value, name in zip(points, "ABCD")) + "。\n"
            r"(1)	求 \(\overrightarrow{AC}\ \times \overrightarrow{AD}\)。" + "\n"
            r"(2)	求 \(\overrightarrow{AB}\ ．\ \left ( { \overrightarrow{AC}\ \times \overrightarrow{AD} } \right )\) 的值。" + "\n"
            r"(3)	求由向量 \(\overrightarrow{AB},\ \overrightarrow{AC},\ \overrightarrow{AD}\) 所決定的平行六面體之體積。"
        )
        parts = [
            vec_part("cross", r"(1) \(\overrightarrow{AC}\times\overrightarrow{AD}\)", product),
            num_part("signed", r"(2) \(\overrightarrow{AB}\cdot(\overrightarrow{AC}\times\overrightarrow{AD})\)", signed),
            num_part("volume", "(3) 平行六面體體積", abs(signed)),
        ]
        solution = f"AC×AD={point(product)}，有向三重積為{frac(signed)}，體積為{frac(abs(signed))}。"
    elif key == "q2":
        matrices = pick(seed, key, [
            [[[1, 3, 2], [4, 0, 1], [2, 5, 3]], [[20, 10, 30], [12, 17, 25], [40, 20, 60]],
             [[2, 4, 8], [0, 3, 9], [1, -1, 5]], [[1, 3, 9], [1, 5, 25], [1, 2, 4]]],
            [[[3, 1, 4], [1, 5, 2], [0, 2, 6]], [[5, 15, 10], [21, 34, 18], [10, 30, 20]],
             [[1, 5, 25], [2, 4, 8], [0, 3, 6]], [[1, 1, 1], [1, 4, 16], [1, 6, 36]]],
            [[[2, 0, 3], [1, 4, 1], [5, 2, 2]], [[30, 20, 10], [14, 23, 31], [60, 40, 20]],
             [[4, 8, 16], [1, 3, 9], [-2, 1, 5]], [[1, 2, 4], [1, 5, 25], [1, 3, 9]]],
            [[[0, 3, 1], [2, 1, 4], [3, 2, 5]], [[10, 40, 20], [33, 19, 27], [20, 80, 40]],
             [[3, 6, 12], [0, 2, 8], [1, 4, 7]], [[1, 4, 16], [1, 1, 1], [1, 7, 49]]],
            [[[4, 1, 0], [2, 3, 5], [1, 1, 6]], [[15, 25, 35], [18, 29, 41], [30, 50, 70]],
             [[2, 6, 18], [1, 1, 1], [0, 5, 10]], [[1, 3, 9], [1, 6, 36], [1, 2, 4]]],
            [[[1, 2, 5], [3, 3, 1], [4, 0, 2]], [[25, 15, 45], [16, 37, 22], [50, 30, 90]],
             [[5, 10, 20], [2, 2, 4], [1, -3, 6]], [[1, 5, 25], [1, 2, 4], [1, 4, 16]]],
        ])
        text = "求下列三階行列式的值。\n" + " ".join(f"({index})" + det_tex(matrix) for index, matrix in enumerate(matrices, 1)) + "。"
        parts = [num_part(f"d{index}", f"({index})", det(matrix)) for index, matrix in enumerate(matrices, 1)]
        solution = "四個行列式的值依序為" + "、".join(frac(det(matrix)) for matrix in matrices) + "。"
    elif key == "q3":
        order = pick(seed, key, [
            ["transpose", "cycle", "scaled", "row_add", "column_add"],
            ["swap", "transpose", "column_add", "double_row", "cycle"],
            ["row_add", "sign", "transpose", "scaled", "column_add"],
            ["cycle", "swap", "row_add", "column_add", "double_row"],
            ["column_add", "scaled", "cycle", "sign", "transpose"],
            ["transpose", "double_row", "swap", "cycle", "row_add"],
            ["sign", "column_add", "cycle", "row_add", "scaled"],
        ])
        catalog = dict(Q3_OPTIONS + Q3_DISTRACTORS)
        options = [catalog[name] for name in order]
        answer = [index for index, name in enumerate(order, 1) if name in Q3_EQUAL]
        text = (
            r"下列哪些選項中的值與 \(\left | { \begin{array}{ccc} a_{ 1 } & a_{ 2 } & a_{ 3 } \\ "
            r"b_{ 1 } & b_{ 2 } & b_{ 3 } \\ c_{ 1 } & c_{ 2 } & c_{ 3 } \end{array} } \right |\) 的值相等？" + "\n"
            + " ".join(f"({index})" + option for index, option in enumerate(options, 1)) + "。"
        )
        parts = [multi_part(answer, options)]
        solution = "與原行列式相等的選項為" + "、".join(f"({index})" for index in answer) + "。"
    elif key == "q6":
        order = pick(seed, key, [
            ["neg_all", "double_all", "product_one", "shear"],
            ["double_one", "neg_all", "shear", "half"],
            ["product_one", "swap", "neg_one", "neg_all"],
            ["shear", "half", "product_one", "double_all"],
            ["neg_all", "product_one", "double_one", "shear"],
            ["swap", "shear", "neg_all", "product_one"],
            ["half", "neg_all", "double_all", "product_one"],
        ])
        catalog = {name: (text, factor) for name, text, factor in Q6_OPTIONS + Q6_DISTRACTORS}
        options = [catalog[name][0] for name in order]
        answer = [index for index, name in enumerate(order, 1) if abs(catalog[name][1]) == 1]
        text = (
            r"設向量 \(\vec{a},\ \vec{b},\ \vec{c}\) 所決定的平行六面體之體積為V。"
            "下列哪些選項中的三個向量所決定的平行六面體之體積也是V？\n"
            + " ".join(f"({index})" + option for index, option in enumerate(options, 1)) + "。"
        )
        parts = [multi_part(answer, options)]
        solution = "體積保持為V的選項為" + "、".join(f"({index})" for index in answer) + "。"
    elif key == "q7":
        volume, shift = pick(seed, key, [(2, 1), (4, 0), (1, -1), (5, 2), (3, -2), (6, 1), (2, -3)])
        a_point = (1 + shift, -1, 0)
        b_point = (2 + shift, 1, 3)
        c_point = (3 + shift, 2, 1)
        # D=(2+shift, 0, a)
        ab, ac = sub(b_point, a_point), sub(c_point, a_point)
        def signed_at(value):
            return triple(ab, ac, sub((2 + shift, 0, value), a_point))
        base = signed_at(0)
        slope = signed_at(1) - base
        roots = [Fraction(target - base, slope) for target in (volume, -volume)]
        coplanar = Fraction(-base, slope)
        text = (
            "設 " + ", ".join([
                tex_point(a_point, "A"), tex_point(b_point, "B"), tex_point(c_point, "C"),
                tex_point((2 + shift, 0, "a"), "D"),
            ]) + " 為空間中四點，a為實數。\n"
            rf"(1)	已知向量 \(\overrightarrow{{AB}},\ \overrightarrow{{AC}},\ \overrightarrow{{AD}}\) 所決定的平行六面體之體積為{volume}，求a的值。"
            + "\n(2)	已知 \\(A,\\ B,\\ C,\\ D\\) 四點落在同一平面上，求a的值。"
        )
        parts = scalar_solutions(roots, "(1) a", "a") + [num_part("coplanar", "(2) 共平面時的 a", coplanar, expression="a")]
        solution = (
            "(1) a為" + "或".join(frac(value) for value in sorted(roots))
            + f"。(2) 共平面時a={frac(coplanar)}。"
        )
    elif key == "q8":
        b, product, reverse = pick(seed, key, [
            ((2, 1, -1), (1, 3, 2), True),
            ((1, 1, 2), (-2, 1, 3), True),
            ((0, 3, 1), (2, -1, 4), False),
            ((-1, 2, 2), (3, 1, 2), True),
            ((3, -1, 1), (1, 2, 1), False),
            ((1, -3, 2), (4, 0, 1), True),
        ])
        if reverse:
            # Cyclic permutation: a·(b×c) = b·(c×a).
            signed = dot(b, product)
            given = r"\vec{c}\ \times \vec{a}"
            relation = "a·(b×c)=b·(c×a)"
        else:
            # Reversing the cross product changes the sign: b·(a×c) = -b·(c×a).
            signed = -dot(b, product)
            given = r"\vec{a}\ \times \vec{c}"
            relation = "a·(b×c)=-b·(a×c)"
        if signed == 0:
            raise ValueError("zero volume")
        text = (
            f"已知向量 {tex_vec(b, 'b')}，且外積 \\({given}={point(product)}\\)，"
            r"求向量 \(\vec{a},\ \vec{b},\ \vec{c}\) 所決定的平行六面體之體積。"
        )
        parts = [num_part("volume", "體積", abs(signed))]
        solution = f"{relation}={frac(signed)}，體積為{frac(abs(signed))}。"
    elif key == "q9":
        given, p, q, s, r, t = pick(seed, key, [
            (2, 1, 2, 3, 4, 5), (-3, 2, 1, 4, -2, 3), (4, 3, -1, 2, 1, 2),
            (-2, 1, 3, -2, 5, 4), (5, -2, 1, 3, 2, 1), (1, 4, 2, 1, -4, -3),
        ])
        multiplier = p * s * t
        def leading(value):
            # Keep the sign of the first term. A coefficient of 1 or -1 is written as nothing or "-".
            if value == 1:
                return ""
            if value == -1:
                return "-"
            return str(value)

        def magnitude(value):
            # The sign of a later term is written by the preceding + or -.
            return "" if abs(value) == 1 else str(abs(value))

        columns = [
            [rf"{leading(p)}a_{i} {'+' if q >= 0 else '-'} {magnitude(q)}b_{i}" for i in (1, 2, 3)],
            [rf"{leading(s)}b_{i} {'+' if r >= 0 else '-'} {magnitude(r)}c_{i}" for i in (1, 2, 3)],
            [rf"{leading(t)}c_{i}" for i in (1, 2, 3)],
        ]
        target = [[columns[col][row] for col in range(3)] for row in range(3)]
        original = [[rf"a_{i}", rf"b_{i}", rf"c_{i}"] for i in (1, 2, 3)]
        text = "已知 " + det_tex(original) + f"={given}，求 " + det_tex(target) + " 的值。"
        parts = [num_part("value", "行列式的值", multiplier * given)]
        solution = f"行運算後，行列式為原值的{multiplier}倍，結果為{multiplier * given}。"
    elif key == "q10":
        names = pick(seed, key, [("a", "b", "c"), ("x", "y", "z"), ("p", "q", "r"), ("m", "n", "l"), ("u", "v", "w"), ("r", "s", "t")])
        a, b, c = names
        matrix = [
            [1, f"{b}+{c}", f"{b}{c}"],
            [1, f"{c}+{a}", f"{c}{a}"],
            [1, f"{a}+{b}", f"{a}{b}"],
        ]
        text = (
            f"若△ABC的三邊長為 \\({a},\\ {b},\\ {c}\\)，且滿足 " + det_tex(matrix)
            + "=0，則△ABC為何種三角形？"
        )
        parts = [_part("kind", "三角形的種類", "isosceles", "classification")]
        solution = f"行列式為0等價於({a}-{b})({b}-{c})({c}-{a})=0，△ABC至少有兩邊相等，包含正三角形。"
    elif key == "q12":
        a, b, length_square = pick(seed, key, [
            ((1, 0, 2), (2, 1, 0), 5),
            ((2, 1, 2), (1, 2, -2), 3),
            ((1, 2, 2), (2, -1, 2), 6),
            ((0, 3, 4), (4, 0, 3), 2),
            ((2, 2, 1), (1, -2, 2), 9),
            ((3, 0, 4), (0, 4, 3), 1),
            ((1, 1, 0), (0, 1, 1), 8),
        ])
        normal = cross(a, b)
        norm_square = dot(normal, normal)
        product = norm_square * length_square
        root = isqrt(int(product))
        maximum = str(root) if root * root == product else radical(product)
        matrix = [list(a), list(b), ["x", "y", "z"]]
        text = (
            f"已知向量 {tex_vec(a, 'a')}, {tex_vec(b, 'b')}, "
            r"\(\vec{c}=\left ( { x,\ y,\ z } \right )\) 滿足 "
            + rf"\(\left | {{ \vec{{c}} }} \right |={radical(length_square)}\)，求行列式 "
            + det_tex(matrix) + " 的最大值。"
        )
        parts = [num_part("maximum", "最大值", maximum)]
        solution = f"行列式等於(a×b)·c，最大值為|a×b|·|c|={maximum}。"
    else:
        raise ValueError(f"no variant for {key}")
    return text, parts, solution, reference


HINTS = {
    "ex1": ["把三個向量的分量排成三階行列式。", "依列或行展開行列式，得到有向的值。", "平行六面體的體積取這個值的絕對值。"],
    "pr1": ["把含k的向量排入行列式。", "體積是行列式的絕對值，分別考慮等於正值與負值。", "列出所有符合條件的k。"],
    "ex2": ["觀察行列式中是否有較多的0。", "依含0較多的列或行展開。", "第二個行列式可利用三角形排列的對角線。"],
    "pr2": ["選擇元素較簡單的列或行展開。", "注意每一項餘因子的正負號。", "分別計算兩個行列式。"],
    "ex3": ["比較第一小題各行之間的關係。", "一行若是其他行的線性組合，行列式為0。", "第二小題可把兩個行列式依相同的行合併。"],
    "pr3": ["提出各行中的公因數。", "比較第二小題兩個行列式的第三列。", "兩列互為相反數時，行列式互為相反數。"],
    "ex4": ["找出含有0的行。", "沿該行用餘因子展開。", "第二小題可先做行運算再展開。"],
    "pr4": ["確認要展開的元素所在的列與行。", "餘因子等於對應的二階行列式乘上位置符號。", "第二小題觀察各列之間是否有倍數關係。"],
    "ex5": ["把行列式依含x的列展開。", "整理成關於x的多項式。", "找出多項式的全部相異實根。"],
    "pr5": ["比較各列中未知數與已知數的位置。", "行列式為0表示有一列與另一列相同的可能。", "列出所有相異的x。"],
    "ex6": ["以三個向量為列寫出行列式。", "計算行列式的有向值。", "體積取有向值的絕對值。"],
    "pr6": ["將含k的行列式展開成一次式。", "絕對值等於給定體積時有兩種符號。", "求出全部相異的k。"],
    "ex7": ["把新的三個向量寫成原向量的線性組合。", "計算係數所形成的行列式。", "新體積等於係數行列式絕對值乘上原體積。"],
    "pr7": ["由圖確認OD、OE、OF分別沿哪一條邊。", "把各邊的縮放倍數相乘。", "用原體積乘上倍數的乘積。"],
    "ex8": ["由O寫出OA、OB、OC。", "四點共平面時，這三個向量的行列式為0。", "解所得的方程式。"],
    "pr8": ["由A寫出AB、AC、AD。", "四點共平面時，行列式為0。", "解出參數。"],
    "ex9": ["由圖與坐標確認建築物的三條稜。", "體積是三個向量所成行列式的絕對值。", "圍籬面積由側面的外積長度求得，再依題目要求取整數。"],
    "pr9": ["底面由OB與OC決定。", "底面積等於OB與OC外積的長度。", "高可由體積除以底面積求得。"],
    "tf1": ["回想體積與有向三重積的關係。", "有向值可能為負。", "判斷敘述中的式子是否一定非負並等於體積。"],
    "tf2": ["檢查每一列可以提出多少倍數。", "三列都提出相同倍數時，倍數要相乘。", "比較等式兩邊。"],
    "tf3": ["觀察各行之間是否成比例或有線性關係。", "計算行列式。", "判斷它是否為0。"],
    "tf4": ["找出可以展開的元素。", "確認該位置餘因子的符號。", "比較等式兩邊的值。"],
    "tf5": ["把三個向量排成行列式。", "行列式的值帶有方向的符號。", "體積應取絕對值。"],
    "q1": ["用終點減起點求各向量。", "依外積定義計算AC×AD。", "有向三重積保留符號，體積取其絕對值。"],
    "q2": ["逐一觀察每個行列式的行或列。", "利用比例、公因數或展開計算。", "四個欄位都要填寫，並保留各自的正負號。"],
    "q3": ["轉置不改變行列式。", "交換兩列會改變符號，做兩次交換則恢復。", "把一行的倍數加到另一行不改變行列式；逐項判斷並選出所有符合的選項。"],
    "q4": ["展開含x的行列式。", "整理所得的方程式。", "列出全部相異的實數解。"],
    "q5": ["把三個向量排成行列式。", "利用各列的平方關係化簡。", "體積取行列式的絕對值。"],
    "q6": ["行列式變號時，絕對值不變。", "各向量乘上倍數時，體積乘上倍數絕對值的乘積。", "加上其他向量的倍數不改變行列式；選出所有體積仍為V的選項。"],
    "q7": ["第一小題用體積等於行列式的絕對值。", "絕對值條件會得到兩個解。", "第二小題共平面時行列式為0。"],
    "q8": ["注意題目給的外積順序。", "交換外積的兩個向量會改變符號。", "體積取有向三重積的絕對值。"],
    "q9": ["把新行列式的各行寫成原來各行的線性組合。", "利用行運算判斷倍數。", "用題目給定的原行列式值計算。"],
    "q10": ["把行列式展開並因式分解。", "行列式為0表示某些因式為0。", "判斷三邊長之間有哪些相等關係，並考慮三邊都相等的情形。"],
    "q11": ["依圖確認AB、AD與CE的方向。", "判斷AB×AD的方向。", "所求是有向的內積，保留由方向決定的符號。"],
    "q12": ["行列式可寫成前兩個向量的外積與第三個向量的內積。", "內積不超過兩個長度的乘積。", "利用第三個向量的長度限制求最大值。"],
}


def _plain_reference(text):
    """Reference solutions are shown as plain text, so write fractions and roots without LaTeX commands."""
    text = str(text)
    text = re.sub(r"\\sqrt\{([^{}]+)\}", r"√\1", text)
    text = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"\1/\2", text)
    text = re.sub(r"\\overrightarrow\{([^{}]+)\}", r"\1", text)
    text = text.replace(r"\times", "×").replace(r"\cdot", "·")
    text = text.replace(r"\(", "").replace(r"\)", "")
    return text


def _display(parts):
    grouped = {}
    values = []
    for part in parts:
        if part.get("unordered_group"):
            group = part["unordered_group"]
            if group not in grouped:
                label = re.sub(r"（第\d+個解）$", "", str(part.get("label") or ""))
                grouped[group] = {"label": label, "items": [], "position": len(values)}
                values.append(None)
            grouped[group]["items"].append(str(part["answer"]))
        elif part["checker"] == "classification":
            values.append(f"{part['label']}：至少有兩邊相等的三角形（含正三角形）")
        elif part["checker"] == "multi_choice":
            values.append(f"{part['label']}：" + "、".join(f"({item})" for item in part["answer"].split(",")))
        else:
            values.append(f"{part['label']}：{part['answer']}")
    for group in grouped.values():
        text = " 或 ".join(group["items"])
        values[group["position"]] = f"{group['label']}：{text}" if group["label"] else text
    return "；".join(values)


def build(key, seed, *, reviewed_source, figure_loader):
    if key not in ORDER:
        raise ValueError("unknown Math4A unit 4 source")
    if reviewed_source.get("local_key", key) != key or reviewed_source.get("source_section") != "4.三階行列式":
        raise ValueError("Math4A unit 4 source identity changed")
    seed = 0 if seed is None else int(seed)
    if seed < 0:
        raise ValueError("seed must be nonnegative")
    original = seed == 0 or key in FIXED_ORIGINAL
    if original:
        text, parts, solution, reference = _original(key, reviewed_source)
    else:
        text, parts, solution, reference = _variant(key, seed)

    media = []
    for index, image in enumerate(reviewed_source.get("images") or [], 1):
        raw = figure_loader(image["file"], image["sha256"])
        if sha256(raw).hexdigest() != image["sha256"]:
            raise ValueError("Math4A unit 4 figure hash changed")
        media.append({"url": _png_url(raw), "alt": f"教材原圖 {index}", "origin": "reviewed_source",
                      "sha256": image["sha256"]})
    if media and key not in FIGURE_ORIGINALS:
        raise ValueError("Math4A unit 4 figure attached to an unexpected source")
    if key in FIGURE_ORIGINALS and len(media) != 1:
        raise ValueError("Math4A unit 4 reviewed figure missing")
    answer = {part["key"]: part["answer"] for part in parts}
    contract = {
        "answer_type": "multi_part",
        "parts": parts,
        "checker": "math4a_u04_source_contract",
        "checker_key": "math4a_u04_source_contract",
        "submission": "per_question",
    }
    if len(parts) == 1 and parts[0]["checker"] in {"true_false", "choice"}:
        contract["answer_type"] = "single_choice"
        contract["choices"] = parts[0]["choices"]
    if len(parts) == 1 and parts[0]["checker"] == "multi_choice":
        contract["answer_type"] = "multi_choice"
        contract["choices"] = parts[0]["choices"]
    if len(parts) == 1 and parts[0]["checker"] == "classification":
        contract["answer_type"] = "short_answer"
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
        "reference_parts": reference,
        "display_answer": _plain_reference(_display(parts)),

        "tutor_hints": list(HINTS[key]),
        "handwriting_hints": list(HINTS[key]),
        "handwriting_allowed": True,
        "graded": True,
        "auto_graded": True,
        "records_skill_mastery": not assessment,
        "assessment_total_score": False if assessment else None,
        "figure_media": media,
        "source_section": reviewed_source["source_section"],
        "boundary_notes": dict(BOUNDARY_NOTES),
    }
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
