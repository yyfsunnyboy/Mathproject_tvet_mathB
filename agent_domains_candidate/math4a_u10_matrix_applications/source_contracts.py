"""Reviewed Math4A unit 10 matrix applications, variants and answer contracts."""
from __future__ import annotations

from base64 import b64encode
from fractions import Fraction
from hashlib import sha256
import random

from .algebra import (
    SQRT2, SQRT3, Surd, det2, inverse2, latex, matrix_latex, mul_matrix, mul_matrix_vector,
    plain, point_latex, reflect, reflection_matrix, rotate, rotation_matrix,
)

ORDER = [
    "ex1", "pr1", "ex2", "pr2", "ex3", "pr3",
    "ex4", "pr4", "ex5", "pr5", "ex6", "pr6", "ex7", "pr7", "ex8",
    "ex9", "pr8",
    "ex10", "ex11", "pr9", "ex12", "pr10",
    "tf1", "tf2", "tf3", "tf4",
    "q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8", "q9", "q10", "q11",
]
WORKSHEET = ORDER[22:]

PLANE = "gh_LinearTransformationsOnAPlane"
IMPORTANT = "gh_ImportantLinearTransformations"
AREA = "gh_AreaRatioOfLinearTransformations"
TRANSITION = "gh_TransitionMatrices"

SKILLS = {
    **{key: PLANE for key in ("ex1", "pr1", "ex2", "pr2", "ex3", "pr3", "q1", "q2")},
    **{key: IMPORTANT for key in (
        "ex4", "pr4", "ex5", "pr5", "ex6", "pr6", "ex7", "pr7", "ex8",
        "tf1", "tf2", "q3", "q4", "q8", "q9", "q10",
    )},
    **{key: AREA for key in ("ex9", "pr8", "tf3", "q5")},
    **{key: TRANSITION for key in ("ex10", "ex11", "pr9", "ex12", "pr10", "tf4", "q6", "q7", "q11")},
}

OPERATIONS = {
    "ex1": "m4a_u10_point_forward_and_inverse",
    "pr1": "m4a_u10_point_forward_and_inverse",
    "ex2": "m4a_u10_matrix_from_two_independent_mappings",
    "pr2": "m4a_u10_matrix_from_two_independent_mappings",
    "ex3": "m4a_u10_vector_forward_image",
    "pr3": "m4a_u10_vector_inverse_preimage",
    "ex4": "m4a_u10_scaling_square_vertices_and_area",
    "pr4": "m4a_u10_scaling_drawing_and_area_ratio",
    "ex5": "m4a_u10_equilateral_third_vertex_two_solutions",
    "pr5": "m4a_u10_regular_octagon_vertices",
    "ex6": "m4a_u10_isosceles_right_triangle_first_quadrant",
    "pr6": "m4a_u10_rectangle_vertices_first_quadrant",
    "ex7": "m4a_u10_reflection_over_line_through_origin",
    "pr7": "m4a_u10_reflection_over_negative_diagonal",
    "ex8": "m4a_u10_horizontal_shear_area",
    "ex9": "m4a_u10_transformed_triangle_area",
    "pr8": "m4a_u10_transformed_parallelogram_area",
    "ex10": "m4a_u10_population_one_and_two_steps",
    "ex11": "m4a_u10_transition_matrix_and_two_periods",
    "pr9": "m4a_u10_employee_transition_matrix_and_two_periods",
    "ex12": "m4a_u10_initial_choice_transition_matrix_and_limit",
    "pr10": "m4a_u10_stationary_driving_proportion",
    "tf1": "m4a_u10_assessment_rotation_matrix_statement",
    "tf2": "m4a_u10_assessment_reflection_matrix_statement",
    "tf3": "m4a_u10_assessment_area_preserved_statement",
    "tf4": "m4a_u10_assessment_transition_matrix_statement",
    "q1": "m4a_u10_assessment_point_forward_and_inverse",
    "q2": "m4a_u10_assessment_matrix_from_two_independent_mappings",
    "q3": "m4a_u10_assessment_four_transformations_of_point",
    "q4": "m4a_u10_assessment_unsigned_angle_of_scaled_rotation",
    "q5": "m4a_u10_assessment_transformed_triangle_area",
    "q6": "m4a_u10_assessment_taxi_transition_matrix_and_probabilities",
    "q7": "m4a_u10_assessment_stationary_bare_land",
    "q8": "m4a_u10_assessment_parameter_for_transformed_line_slope",
    "q9": "m4a_u10_assessment_rotated_circle_equation",
    "q10": "m4a_u10_assessment_equilateral_vertex_first_quadrant",
    "q11": "m4a_u10_assessment_water_pouring_transition",
}

STAGES = {
    "ex1": "basic", "pr1": "basic", "ex3": "basic", "pr3": "basic",
    "ex2": "advanced", "pr2": "advanced",
    "ex4": "basic", "pr4": "basic", "ex5": "basic", "pr5": "basic",
    "ex6": "basic", "pr6": "basic", "ex7": "basic", "pr7": "basic", "ex8": "basic",
    "ex9": "basic", "pr8": "basic",
    "ex10": "basic", "ex11": "basic", "pr9": "basic",
    "ex12": "advanced", "pr10": "advanced",
}
for _key in WORKSHEET:
    STAGES[_key] = "assessment"

# These sources carry a pinned textbook figure. Their numbers stay with that figure.
FIXED_ORIGINALS = {
    "pr4": "隨堂練習4 的原三角形 O、P、Q 與工作格線是手寫作圖的底圖，題目數字須與原圖一致，因此保留教材原題。",
    "pr5": "隨堂練習5 的正八邊形題圖標示 B 與 C 的位置，題目數字須與原圖一致，因此保留教材原題。",
    "pr6": "隨堂練習6 的矩形題圖標示 R 與 Q 的位置，題目數字須與原圖一致，因此保留教材原題。",
    "q10": "進階題10 的正三角形題圖標示第一象限的 Q，題目數字須與原圖一致，因此保留教材原題。",
}
FIGURE_ALT = {
    "pr4": "坐標平面上的三角形 OPQ 與工作格線，O 為原點，P 在 x 軸上，Q 在 y 軸上",
    "pr5": "中心為原點的正八邊形，頂點 A(4, 2)，另標示頂點 B 與 C",
    "pr6": "矩形 OPQR，P 在第四象限，Q 與 R 在第一象限",
    "q10": "中心為原點的正三角形 PQR，P 在第四象限，Q 在第一象限",
}

TF_CHOICES = [{"label": "○", "value": "○", "text": "○"}, {"label": "×", "value": "×", "text": "×"}]

BOUNDARY_NOTES = {
    "direction": "點與向量的正向對應和反向求原像分開保留；由兩個獨立映射反求矩陣也獨立成題。反求時矩陣可逆，兩個輸入向量線性獨立。",
    "transformations": "伸縮、旋轉方向與象限選根、鏡射（含負斜率直線）及推移各自保留。",
    "area": "面積倍率取行列式的絕對值；三角形面積含 1/2，平行四邊形不除以 2。",
    "transition": "轉移矩陣的欄代表本期、列代表下一期；轉置的矩陣不接受。一步、二步與穩定比例分開作答。",
    "pr4": "隨堂練習4 第(1)小題在手寫區的原圖上作圖，不自動評分，也不以 AI 判圖代替；第(2)小題面積比 3:1 自動評分。",
    "ex5": "例題5 的兩個有序對都要寫出；兩個解的先後可以交換，單一有序對內的坐標不可顛倒。",
    "figures": "隨堂練習4、5、6 與進階題10 使用釘選的教材原圖，並保留原題。",
    "assessment": "章末依教材順序為觀念澄清1–4，再接基礎題1–7 與進階題8–11，共 15 題，是非答案依序為 ×、○、○、×。章末不顯示總分，也不計入技能掌握。重出只更換目前這一題。",
}

HINTS = {
    "point": [
        "把點的坐標寫成行向量，左乘題目給的矩陣。",
        "正向對應直接計算矩陣與行向量的乘積。",
        "反向求原像時，先確認矩陣可逆，再用反方陣乘上已知的對應點。",
    ],
    "recover": [
        "把兩個已知的輸入點寫成矩陣的兩個行，對應點也寫成矩陣的兩個行。",
        "兩組對應關係可以合併成一個矩陣等式。",
        "確認輸入點組成的矩陣可逆，再右乘它的反方陣求出未知矩陣。",
    ],
    "vector": [
        "向量的分量寫成行向量，線性變換的作用方式與點相同。",
        "正向對應時計算矩陣與向量的乘積；反向時使用反方陣。",
        "把結果依序寫成向量的兩個分量，注意正負號。",
    ],
    "scale": [
        "沿著 x 軸與 y 軸伸縮的矩陣是對角矩陣，對角線依序放兩個伸縮倍數。",
        "把每個頂點的坐標寫成行向量，分別乘上伸縮矩陣。",
        "由變換後各頂點的位置判斷圖形的長與寬，再求面積。",
    ],
    "drawing": [
        "先用伸縮矩陣分別求出 O、P、Q 的對應點。",
        "在手寫區的格線上標出對應點，再連成三角形。",
        "比較新舊三角形的底與高，或利用伸縮倍數的乘積求面積比。",
    ],
    "rotation": [
        "以原點為中心旋轉時，使用旋轉矩陣，並看清楚是順時針或逆時針。",
        "把已知點的坐標寫成行向量，乘上旋轉矩陣。",
        "若題目限制象限，依題圖或條件選出符合的那一個點。",
    ],
    "two_solutions": [
        "正三角形的第三個頂點，可由已知邊繞一端旋轉 60° 得到。",
        "旋轉可以是逆時針，也可以是順時針，所以要分別計算兩個方向。",
        "兩個解都要寫出，每個有序對內的 x、y 坐標保持原本順序。",
    ],
    "octagon": [
        "正八邊形相鄰頂點對中心的夾角是 45°。",
        "依圖中 B、C 相對 A 的方向，決定逆時針或順時針旋轉的角度。",
        "用旋轉矩陣計算 B 與 C 的坐標，並化簡根號。",
    ],
    "rectangle": [
        "矩形相鄰的兩邊互相垂直，可由一邊旋轉 90° 得到另一邊的方向。",
        "依題圖判斷旋轉方向，使所求的點落在第一象限。",
        "再依題目給的邊長比伸縮，並利用向量加法求另一個頂點。",
    ],
    "reflection": [
        "先找出鏡射直線通過原點時的斜角。",
        "鏡射矩陣使用斜角的兩倍角。",
        "把點的坐標寫成行向量乘上鏡射矩陣，化簡根號與負號。",
    ],
    "shear": [
        "水平推移把 x 坐標增加 y 坐標的固定倍數，y 坐標不變。",
        "寫出水平推移矩陣，求出各頂點的對應點。",
        "推移後的圖形是平行四邊形，用底乘高求面積。",
    ],
    "area": [
        "先用向量的行列式求原圖形的面積；三角形要乘以 1/2，平行四邊形不用。",
        "計算變換矩陣的行列式，面積倍率是它的絕對值。",
        "把原面積乘上面積倍率，得到變換後的面積。",
    ],
    "transition": [
        "轉移矩陣的欄代表本期的狀態，列代表下一期的狀態，每一欄的和為 1。",
        "把目前的比例寫成行向量，左乘轉移矩陣得到下一期的比例。",
        "再乘一次轉移矩陣，得到再下一期的比例。",
    ],
    "stationary": [
        "長期穩定時，狀態向量乘上轉移矩陣後保持不變。",
        "設兩個狀態的比例和為 1，列出穩定條件的方程式。",
        "解方程式求出題目所問的那個狀態的比例。",
    ],
    "statement": [
        "觀察矩陣的元素與行列式，判斷它屬於哪一種變換。",
        "旋轉矩陣的行列式為 1，鏡射矩陣的行列式為 -1；轉移矩陣的元素不可為負，且每欄和為 1。",
        "把判斷結果與敘述比較，決定打 ○ 或 ×。",
    ],
    "angle": [
        "把矩陣寫成伸縮倍數乘上旋轉矩陣。",
        "等比例伸長不改變方向，方向的改變來自旋轉。",
        "題目問的是兩條射線的夾角，取 0° 到 180° 之間的值。",
    ],
    "line": [
        "在原直線上取方向向量，求出它經矩陣變換後的方向。",
        "由變換後的方向寫出新直線的斜率，其中含有參數。",
        "令斜率等於題目給的值，解出參數。",
    ],
    "circle": [
        "圓旋轉後半徑不變，只要找出新的圓心。",
        "把原圓心依題目的方向與角度旋轉。",
        "以新圓心與原半徑寫出圓的方程式。",
    ],
    "pouring": [
        "依題目的先後順序，分別寫出每一次倒水對兩瓶水量的作用。",
        "把兩次作用的矩陣依作用順序相乘，得到一輪的轉移矩陣。",
        "逐輪計算水量；穩定時水量乘上轉移矩陣後不變，且總水量固定。",
    ],
    "four_maps": [
        "四個小題分別使用伸縮、旋轉、鏡射與水平推移，依各小題的條件寫出對應矩陣。",
        "旋轉要看清楚逆時針方向；鏡射矩陣使用鏡射直線斜角的兩倍角。",
        "水平推移只改變 x 坐標，y 坐標保持不變；把點寫成行向量後分別計算。",
    ],
    "mixed": [
        "先依題目敘述判斷第一次的狀態。",
        "依欄為本期、列為下一期寫出轉移矩陣。",
        "長期穩定時，狀態乘上轉移矩陣後不變，由此求極限值。",
    ],
}


def rng_for(key, seed):
    return random.Random(f"math4a-u10:{key}:{int(seed)}")


def nz(rng, low=-6, high=6):
    while True:
        value = rng.randint(low, high)
        if value:
            return value


def invertible(rng, low=-5, high=5):
    while True:
        value = [[rng.randint(low, high) for _ in range(2)] for _ in range(2)]
        if not det2(value).is_zero():
            return value


def independent_pair(rng, low=-5, high=5):
    while True:
        first = (rng.randint(low, high), rng.randint(low, high))
        second = (rng.randint(low, high), rng.randint(low, high))
        if first != (0, 0) and second != (0, 0) and first[0] * second[1] - first[1] * second[0] != 0:
            return first, second


def part(key, label, answer, checker, **extra):
    return {"key": key, "label": label, "answer": str(answer), "checker": checker, "scored": True, **extra}


def number_part(key, label, value, **extra):
    return part(key, label, plain(value), "number", input_type="text", **extra)


def point_parts(prefix, label, point, group_label=None, **extra):
    return [
        number_part(f"{prefix}_x", f"{label} 的 x 坐標", point[0], group_label=group_label or label,
                    role="coordinate", coordinate="x", **extra),
        number_part(f"{prefix}_y", f"{label} 的 y 坐標", point[1], group_label=group_label or label,
                    role="coordinate", coordinate="y", **extra),
    ]


def matrix_parts(prefix, label, values, *, group_label=None):
    result = []
    for i in range(2):
        for j in range(2):
            result.append(part(
                f"{prefix}_r{i + 1}_c{j + 1}",
                f"{label} 第{i + 1}列第{j + 1}行",
                plain(values[i][j]),
                "matrix_cell",
                input_type="text",
                role="matrix_cell",
                matrix_group=prefix,
                matrix_label=label,
                matrix_rows=2,
                matrix_cols=2,
                matrix_row=i + 1,
                matrix_col=j + 1,
                group_label=group_label or label,
            ))
    return result


def percent_part(key, label, value, **extra):
    shown = Fraction(Surd.of(value).c[0]) * 100
    text = plain(shown)
    if shown.denominator != 1:
        decimal = f"{float(shown):.10f}".rstrip("0").rstrip(".")
        if Fraction(decimal) == shown:
            text = decimal
    return part(key, label, text, "percent", input_type="text", **extra)


def tf_part(answer):
    return part("statement", "○ 或 ×", answer, "true_false", choices=TF_CHOICES, input_type="select")


def named(name, values):
    return matrix_latex(values, name)


def pt(name, point):
    return r"\(" + point_latex(name, point) + r"\)"


def vec(name, point):
    return r"\(" + name + r"=\left ( { " + latex(point[0]) + r",\ " + latex(point[1]) + r" } \right )\)"


def coord(point):
    return "(" + plain(point[0]) + ", " + plain(point[1]) + ")"


def nested(values):
    return "[" + ",".join("[" + ",".join(plain(value) for value in row) + "]" for row in values) + "]"


def pct(value):
    shown = Fraction(Surd.of(value).c[0]) * 100
    return plain(shown) + "%"


def dec(value):
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    text = f"{float(value):.6f}".rstrip("0").rstrip(".")
    if Fraction(text) == value:
        return text
    return latex(value)


def transition_ok(values):
    for j in range(2):
        top, bottom = Fraction(Surd.of(values[0][j]).c[0]), Fraction(Surd.of(values[1][j]).c[0])
        if top + bottom != 1 or top < 0 or bottom < 0:
            return False
    return True


def apply_state(values, state):
    return mul_matrix_vector(values, state)


def stationary_first(values):
    """Stationary proportion of the first state for a 2x2 transition matrix."""
    inflow = Fraction(values[0][1].c[0])
    outflow = Fraction(values[1][0].c[0])
    return inflow / (inflow + outflow)


def line_latex(slope):
    slope = Surd.of(slope)
    if slope == 1:
        coefficient = ""
    elif slope == -1:
        coefficient = "-"
    else:
        coefficient = latex(slope)
    return r"\(y=" + coefficient + r"x\)"


def build_content(key, seed, source):
    rng = rng_for(key, seed)
    vary = seed != 0 and key not in FIXED_ORIGINALS
    original = seed == 0 or key in FIXED_ORIGINALS
    extra = {}

    def stem(text):
        return source["problem_text"] if original else text

    if key in {"ex1", "pr1", "q1"}:
        A, P, Q = {
            "ex1": ([[3, 2], [2, 1]], (1, -2), (3, -2)),
            "pr1": ([[2, 1], [5, 3]], (2, -1), (5, -7)),
            "q1": ([[5, -2], [-2, 1]], (2, 1), (2, 3)),
        }[key]
        if vary:
            A = invertible(rng)
            P = (rng.randint(-6, 6), rng.randint(-6, 6))
            Q = (rng.randint(-6, 6), rng.randint(-6, 6))
        if inverse2(A) is None:
            raise ValueError("inverse mapping requires an invertible matrix")
        image = mul_matrix_vector(A, P)
        preimage_of = mul_matrix_vector(A, Q)
        text = (
            "設二階方陣 " + named("A", A) + "。\n"
            "(1)已知A將 " + pt("P", P) + " 對應到 \\(P'\\) 點，求 \\(P'\\) 點的坐標。\n"
            "(2)已知A將Q點對應到 " + pt("Q'", preimage_of) + "，求Q點的坐標。"
        )
        parts = point_parts("Pp", "(1) P′", image) + point_parts("Q", "(2) Q", Q)
        note = f"(1) P′ = {coord(image)}。(2) Q = {coord(Q)}。"
        return stem(text), parts, note, extra, "point"

    if key in {"ex2", "pr2", "q2"}:
        A, P, Q = {
            "ex2": ([[2, -3], [3, 1]], (3, -1), (-1, 2)),
            "pr2": ([[-1, 2], [1, 3]], (2, 1), (0, -1)),
            "q2": ([[1, 2], [3, 4]], (1, -1), (-2, 1)),
        }[key]
        if vary:
            A = [[rng.randint(-5, 5) for _ in range(2)] for _ in range(2)]
            P, Q = independent_pair(rng)
        if P[0] * Q[1] - P[1] * Q[0] == 0:
            raise ValueError("two mappings must be independent")
        Pi, Qi = mul_matrix_vector(A, P), mul_matrix_vector(A, Q)
        inputs = [[P[0], Q[0]], [P[1], Q[1]]]
        outputs = [[Pi[0], Qi[0]], [Pi[1], Qi[1]]]
        if not all(
            mul_matrix(outputs, inverse2(inputs))[i][j] == A[i][j] for i in range(2) for j in range(2)
        ):
            raise ValueError("recovered matrix mismatch")
        text = (
            "已知二階方陣A分別將 " + pt("P", P) + " 與 " + pt("Q", Q) + " 對應到 "
            + pt("P'", Pi) + " 與 " + pt("Q'", Qi) + "，求A。"
        )
        parts = matrix_parts("A", "A", A)
        return stem(text), parts, f"A = {nested(A)}。", extra, "recover"

    if key == "ex3":
        A, u = [[-2, 4], [3, -3]], (2, 3)
        if vary:
            A = [[rng.randint(-5, 5) for _ in range(2)] for _ in range(2)]
            u = (nz(rng), nz(rng))
        image = mul_matrix_vector(A, u)
        text = (
            "設二階方陣 " + named("A", A) + "。已知A將向量 " + vec(r"\vec{u}", u)
            + " 對應到向量 \\(\\overrightarrow{u'}\\)，求向量 \\(\\overrightarrow{u'}\\)。"
        )
        return stem(text), point_parts("up", "u′", image), f"u′ = {coord(image)}。", extra, "vector"

    if key == "pr3":
        A, u = [[4, -3], [-1, 2]], (-3, 2)
        if vary:
            A = invertible(rng)
            u = (nz(rng), nz(rng))
        if inverse2(A) is None:
            raise ValueError("inverse vector requires an invertible matrix")
        image = mul_matrix_vector(A, u)
        text = (
            "設二階方陣 " + named("A", A) + "。已知A將向量 \\(\\vec{u}\\) 對應到向量 "
            + vec(r"\overrightarrow{u'}", image) + "，求向量 \\(\\vec{u}\\)。"
        )
        return stem(text), point_parts("u", "u", u), f"u = {coord(u)}。", extra, "vector"

    if key == "ex4":
        side, sx, sy = 6, Fraction(2), Fraction(1, 3)
        if vary:
            side = rng.randint(2, 9)
            sx = Fraction(rng.choice([1, 2, 3, 4]))
            sy = Fraction(1, rng.choice([2, 3, 4])) if rng.random() < 0.5 else Fraction(rng.choice([2, 3]))
            if sx * side != int(sx * side) or sy * side != int(sy * side):
                side = side * sy.denominator
        vertices = {"P": (side, side), "Q": (-side, side), "R": (-side, -side), "S": (side, -side)}
        images = {name: (Surd.of(sx) * x, Surd.of(sy) * y) for name, (x, y) in vertices.items()}
        area = 4 * side * side * sx * sy
        text = (
            "已知正方形PQRS的四個頂點坐標為 " + pt("P", vertices["P"]) + ", " + pt("Q", vertices["Q"]) + ", "
            + pt("R", vertices["R"]) + ", " + pt("S", vertices["S"]) + "。將此四個頂點分別以原點O為中心，沿著x軸方向伸縮 \\("
            + latex(sx) + "\\) 倍，沿著y軸方向伸縮 \\(" + latex(sy) + "\\) 倍，得 \\(P',\\ Q',\\ R',\\ S'\\) 四點。\n"
            "(1)利用伸縮矩陣求 \\(P',\\ Q',\\ R',\\ S'\\) 四點的坐標。\n"
            "(2)求四邊形 \\(P'Q'R'S'\\) 的面積。"
        )
        parts = []
        for name in ("P", "Q", "R", "S"):
            parts += point_parts(name + "p", f"(1) {name}′", images[name], group_label="(1) 四個對應點")
        parts.append(number_part("area", "(2) 四邊形 P′Q′R′S′ 的面積", area))
        note = "(1) " + "，".join(f"{name}′ = {coord(images[name])}" for name in images) + f"。(2) 面積為 {plain(area)}。"
        return stem(text), parts, note, extra, "scale"

    if key == "pr4":
        text = source["problem_text"] + "\n第(1)小題請在下方手寫區的原圖上作圖；作圖不自動評分。第(2)小題請填寫面積比。"
        # Part (1) is drawn on the handwriting background and is not an answer field.
        parts = [
            part("ratio", "(2) △O′P′Q′ 與 △OPQ 的面積比（新:舊）", "3:1", "ratio", input_type="text"),
        ]
        note = "(1) O′ = (0, 0)，P′ = (6, 0)，Q′ = (0, 3)，作圖由學習者自行檢視。(2) 面積比為 2×3/2 = 3，即 3:1。"
        extra["drawing_part"] = {"part": "(1)", "auto_graded": False, "ai_check": False}
        return text, parts, note, extra, "drawing"

    if key == "ex5":
        P = (4, 2)
        if vary:
            P = (nz(rng, -6, 6), nz(rng, -6, 6))
        first, second = rotate(P, 60), rotate(P, -60)
        if first == second:
            raise ValueError("two solutions must differ")
        text = "已知正三角形OPQ中二頂點坐標為 " + pt("O", (0, 0)) + ", " + pt("P", P) + "，求頂點Q的坐標。"
        parts = (
            point_parts("Q1", "第一個解 Q", first, group_label="Q 的兩個解",
                        solution_set="Q", pair_index=1)
            + point_parts("Q2", "第二個解 Q", second, group_label="Q 的兩個解",
                          solution_set="Q", pair_index=2)
        )
        note = f"Q = {coord(first)} 或 {coord(second)}。"
        return stem(text), parts, note, extra, "two_solutions"

    if key == "pr5":
        A = (4, 2)
        B, C = rotate(A, 45), rotate(A, -90)
        if B != (SQRT2, 3 * SQRT2) or C != (Surd(2), Surd(-4)):
            raise ValueError("S5 reviewed coordinates changed")
        parts = point_parts("B", "B", B) + point_parts("C", "C", C)
        return source["problem_text"], parts, f"B = {coord(B)}，C = {coord(C)}。", extra, "octagon"

    if key == "ex6":
        P = (5, 2)
        if vary:
            while True:
                P = (rng.randint(1, 8), rng.randint(1, 8))
                if P[0] != P[1]:
                    break
        # Rotate the vector from P to O by 90 degrees; keep the point in the first quadrant.
        candidates = [(P[0] + P[1], P[1] - P[0]), (P[0] - P[1], P[1] + P[0])]
        first_quadrant = [item for item in candidates if item[0] > 0 and item[1] > 0]
        if len(first_quadrant) != 1:
            raise ValueError("E6 must have one first-quadrant solution")
        Q = first_quadrant[0]
        text = (
            "在坐標平面上，" + pt("O", (0, 0)) + ", " + pt("P", P) + "，且Q點在第一象限。已知△OPQ為等腰直角三角形且 "
            "\\(\\angle P=90{}^\\circ\\)，求Q的坐標。"
        )
        return stem(text), point_parts("Q", "Q", Q), f"Q = {coord(Q)}。", extra, "rotation"

    if key == "pr6":
        P = (2, -3)
        R = (9, 6)
        Q = (11, 3)
        direction = rotate(P, 90)
        if tuple(3 * value for value in direction) != tuple(Surd(v) for v in R):
            raise ValueError("S6 reviewed R changed")
        if (Surd(P[0]) + R[0], Surd(P[1]) + R[1]) != tuple(Surd(v) for v in Q):
            raise ValueError("S6 reviewed Q changed")
        parts = point_parts("R", "(1) R", R) + point_parts("Q", "(2) Q", Q)
        return source["problem_text"], parts, "R = (9, 6)，Q = (11, 3)。", extra, "rectangle"

    if key == "ex7":
        slope, angle, P = SQRT3, 60, (4, 2)
        if vary:
            slope, angle = rng.choice([(SQRT3, 60), (Surd(Fraction(1, 1)) / SQRT3, 30), (Surd(1), 45)])
            P = (nz(rng), nz(rng))
        image = reflect(P, angle)
        text = (
            "已知直線 \\(L\\,\\ :\\ \\," + line_latex(slope)[2:-2] + "\\)，求點 " + pt("P", P)
            + " 對直線L鏡射的對應點 \\(P'\\) 之坐標。"
        )
        return stem(text), point_parts("Pp", "P′", image), f"P′ = {coord(image)}。", extra, "reflection"

    if key == "pr7":
        P = (4, 2)
        if vary:
            P = (nz(rng), nz(rng))
            if P[0] == -P[1]:
                P = (P[0], P[1] + 1)
        image = reflect(P, 135)
        if image != (Surd(-P[1]), Surd(-P[0])):
            raise ValueError("reflection over y=-x")
        text = "已知直線 \\(L\\,\\ :\\ \\,y=-x\\)，求點 " + pt("P", P) + " 對直線L鏡射的對應點 \\(P'\\) 之坐標。"
        return stem(text), point_parts("Pp", "P′", image), f"P′ = {coord(image)}。", extra, "reflection"

    if key == "ex8":
        width, height, k = 2, 1, 3
        if vary:
            width, height, k = rng.randint(1, 6), rng.randint(1, 5), nz(rng, -4, 4)
        area = width * height
        text = (
            "已知矩形OPQR的四頂點坐標為 " + pt("O", (0, 0)) + ", " + pt("P", (width, 0)) + ", "
            + pt("Q", (width, height)) + ", " + pt("R", (0, height)) + "。分別將此四個頂點水平推移y坐標的 \\("
            + latex(k) + "\\) 倍，得 \\(O',\\ P',\\ Q',\\ R'\\) 四點，求四邊形 \\(O'P'Q'R'\\) 的面積。"
        )
        return stem(text), [number_part("area", "四邊形 O′P′Q′R′ 的面積", area)], f"面積為 {area}。", extra, "shear"

    if key in {"ex9", "q5"}:
        A, P, Q, R = {
            "ex9": ([[1, 2], [3, 4]], (1, 2), (4, 6), (3, 7)),
            "q5": ([[5, 2], [4, 1]], (3, 1), (0, 3), (-2, -1)),
        }[key]
        if vary:
            while True:
                A = [[rng.randint(-5, 5) for _ in range(2)] for _ in range(2)]
                P = (rng.randint(-5, 5), rng.randint(-5, 5))
                Q = (rng.randint(-5, 5), rng.randint(-5, 5))
                R = (rng.randint(-5, 5), rng.randint(-5, 5))
                cross = (Q[0] - P[0]) * (R[1] - P[1]) - (Q[1] - P[1]) * (R[0] - P[0])
                if cross and not det2(A).is_zero() and cross % 2 == 0:
                    break
        cross = (Q[0] - P[0]) * (R[1] - P[1]) - (Q[1] - P[1]) * (R[0] - P[0])
        if cross == 0 or det2(A).is_zero():
            raise ValueError("degenerate triangle or transformation")
        area = Fraction(abs(cross), 2) * abs(det2(A).c[0])
        if key == "ex9":
            text = (
                "已知二階方陣 " + named("A", A) + " 將△PQR變換成△\\(P'Q'R'\\)，且△PQR三頂點坐標為 "
                + pt("P", P) + ", " + pt("Q", Q) + ", " + pt("R", R) + "，求△\\(P'Q'R'\\) 的面積。"
            )
        else:
            text = (
                "設方陣 " + named("A", A) + "，且△PQR的三頂點坐標為 " + pt("P", P) + ", " + pt("Q", Q) + ", "
                + pt("R", R) + "。已知△PQR經A線性變換後成△\\(P'Q'R'\\)，求△\\(P'Q'R'\\) 的面積。"
            )
        note = f"原三角形面積為 {plain(Fraction(abs(cross), 2))}，行列式為 {plain(det2(A))}，變換後面積為 {plain(area)}。"
        return stem(text), [number_part("area", "△P′Q′R′ 的面積", area)], note, extra, "area"

    if key == "pr8":
        A, P, Q = [[1, 4], [2, 5]], (5, 2), (3, -2)
        if vary:
            while True:
                A = [[rng.randint(-5, 5) for _ in range(2)] for _ in range(2)]
                P, Q = independent_pair(rng)
                if not det2(A).is_zero():
                    break
        base = abs(P[0] * Q[1] - P[1] * Q[0])
        area = base * abs(det2(A).c[0])
        text = (
            "已知坐標平面上兩點 " + pt("P", P) + ", " + pt("Q", Q) + "，且二階方陣 " + named("A", A)
            + "，求由 \\(\\overrightarrow{OP}\\) 與 \\(\\overrightarrow{OQ}\\) 決定的平行四邊形經A線性變換後的四邊形之面積。"
        )
        note = f"原平行四邊形面積為 {base}，行列式為 {plain(det2(A))}，變換後面積為 {plain(area)}。"
        return stem(text), [number_part("area", "變換後四邊形的面積", area)], note, extra, "area"

    if key == "ex10":
        A = [[Fraction(9, 10), Fraction(2, 10)], [Fraction(1, 10), Fraction(8, 10)]]
        state = (Fraction(7, 10), Fraction(3, 10))
        if vary:
            stay_city = Fraction(rng.choice([6, 7, 8, 9]), 10)
            move_to_city = Fraction(rng.choice([1, 2, 3, 4]), 10)
            if stay_city == move_to_city:
                move_to_city = Fraction(1, 10)
            A = [[stay_city, move_to_city], [1 - stay_city, 1 - move_to_city]]
            city = Fraction(rng.choice([2, 3, 4, 5, 6, 7, 8]), 10)
            state = (city, 1 - city)
        one = apply_state(A, state)
        two = apply_state(A, one)
        shown = [[dec(value) for value in row] for row in A]
        matrix_text = (
            r"\(A=\left[\begin{array}{cc}" + shown[0][0] + "&" + shown[0][1] + r"\\"
            + shown[1][0] + "&" + shown[1][1] + r"\end{array}\right]\)"
        )
        text = (
            "每年市區、郊區的人口比例依轉移矩陣 " + matrix_text + " 變化。以市區、郊區為順序，欄代表本期、列代表下一期。"
            "已知目前市區與郊區人口的比例分別為" + pct(state[0]) + "與" + pct(state[1]) + "。\n"
            "(1) 求一年後市區與郊區人口的比例。\n(2) 求兩年後市區與郊區人口的比例。"
        )
        parts = [
            percent_part("y1_city", "(1) 一年後市區", one[0].c[0]),
            percent_part("y1_suburb", "(1) 一年後郊區", one[1].c[0]),
            percent_part("y2_city", "(2) 兩年後市區", two[0].c[0]),
            percent_part("y2_suburb", "(2) 兩年後郊區", two[1].c[0]),
        ]
        note = (
            f"(1) 一年後市區 {pct(one[0].c[0])}、郊區 {pct(one[1].c[0])}。"
            f"(2) 兩年後市區 {pct(two[0].c[0])}、郊區 {pct(two[1].c[0])}。"
        )
        return stem(text), parts, note, extra, "transition"

    if key in {"ex11", "pr9", "q6"}:
        if key == "ex11":
            stay, enter, initial = Fraction(8, 10), Fraction(4, 10), Fraction(75, 100)
            text_template = (
                "某銀行統計其信用卡客戶每月的還款情形發現：\n"
                "準時還款的人隔月有{stay}仍準時還款，另{leave}會延遲還款；\n"
                "延遲還款的人隔月有{enter}會準時還款，另{remain}仍延遲還款。\n"
                "(1)\t寫出描述上述現象的轉移矩陣A。\n"
                "(2)\t已知本月的客戶中有{initial}準時還款，分別求一個月後與兩個月後此批客戶準時還款人數的比例。"
            )
            labels = ("(2) 一個月後準時還款", "(2) 兩個月後準時還款")
        elif key == "pr9":
            stay, enter, initial = Fraction(85, 100), Fraction(35, 100), Fraction(50, 100)
            text_template = (
                "某公司針對新進三年內的員工輪調規則如下：\n"
                "總公司的員工隔年有{leave}調到分公司；\n"
                "分公司的員工隔年有{enter}調到總公司。\n"
                "(1)\t寫出描述上述現象的轉移矩陣A。\n"
                "(2)\t已知今年新進且簽約三年的員工中有{initial}在總公司，求一年後與兩年後此批員工在總公司人數的比例。"
            )
            labels = ("(2) 一年後在總公司", "(2) 兩年後在總公司")
        else:
            stay, enter, initial = Fraction(1, 10), Fraction(4, 10), Fraction(0)
            text_template = (
                "某計程車行統計住宅區與商業區乘客的動向發現：\n"
                "住宅區上車的人有{stay}仍於住宅區下車，另{leave}會前往商業區；\n"
                "商業區上車的人有{enter}會前往住宅區，另{remain}仍於商業區下車；\n"
                "空車會留在同區直到載到乘客為止。\n"
                "(1)\t寫出描述上述現象的轉移矩陣A。\n"
                "(2)\t已知某空計程車現在位於商業區，分別求載完一組乘客與兩組乘客後，該計程車仍在商業區的機率。"
            )
            labels = ("(2) 載完一組乘客後仍在商業區", "(2) 載完兩組乘客後仍在商業區")
        if vary:
            stay = Fraction(rng.choice([1, 2, 3, 4, 6, 7, 8, 9]), 10)
            enter = Fraction(rng.choice([1, 2, 3, 4, 6, 7]), 10)
            if stay == enter:
                enter = Fraction(4, 10) if stay != Fraction(4, 10) else Fraction(3, 10)
            if key != "q6":
                initial = Fraction(rng.choice([2, 3, 4, 5, 6, 7, 8]), 10)
        if key == "q6":
            # Order: residential area, commercial area. The taxi starts in the commercial area.
            A = [[stay, enter], [1 - stay, 1 - enter]]
            state = (Fraction(0), Fraction(1))
            target = 1
        else:
            A = [[stay, enter], [1 - stay, 1 - enter]]
            state = (initial, 1 - initial)
            target = 0
        if not transition_ok([[Surd.of(v) for v in row] for row in A]):
            raise ValueError("transition matrix columns must sum to 1")
        one = apply_state(A, state)
        two = apply_state(A, one)
        text = text_template.format(
            stay=pct(stay), leave=pct(1 - stay), enter=pct(enter), remain=pct(1 - enter), initial=pct(initial),
        )
        parts = matrix_parts("A", "(1) A", A, group_label="(1) 轉移矩陣 A")
        parts.append(percent_part("step1", labels[0], one[target].c[0], group_label="(2)"))
        parts.append(percent_part("step2", labels[1], two[target].c[0], group_label="(2)"))
        note = f"(1) A = {nested(A)}。(2) {pct(one[target].c[0])}、{pct(two[target].c[0])}。"
        return stem(text), parts, note, extra, "transition"

    if key == "ex12":
        stay = Fraction(1, 3)
        if vary:
            stay = Fraction(rng.choice([1, 2, 3, 4]), 5)
        switch = 1 - stay
        A = [[stay, switch], [switch, stay]]
        choices = [
            {"label": "①", "value": "1", "text": r"\(\left ( { 0,1 } \right )\)"},
            {"label": "②", "value": "2", "text": r"\(\left ( { 1,0 } \right )\)"},
            {"label": "③", "value": "3", "text": r"\(\left ( { " + latex(stay) + r",\ " + latex(switch) + r" } \right )\)"},
            {"label": "④", "value": "4", "text": r"\(\left ( { " + latex(switch) + r",\ " + latex(stay) + r" } \right )\)"},
        ]
        first = rng.choice(["甲", "乙"]) if vary else "甲"
        answer_choice = "2" if first == "甲" else "1"
        if vary:
            rng.shuffle(choices)
        text = (
            "一款打地鼠手機遊戲，初始關卡只有甲、乙兩個洞，地鼠每次只從一個洞冒出，且下次再從此洞冒出的機率是 \\("
            + latex(stay) + "\\)，從另一個洞冒出的機率為 \\(" + latex(switch) + "\\)。已知地鼠第一次從" + first
            + "洞冒出，且令 \\(a_{ n } ,\\ b_{ n }\\) 分別代表地鼠第 \\(n\\) 次從甲、乙兩洞冒出的機率。試回答下列問題。\n"
            "(1)下列哪一個選項表示 \\(\\left ( { a_{ 1 } ,b_{ 1 } } \\right )\\)？（單選）\n"
            + " ".join(item["label"] + item["text"] for item in choices) + "。\n"
            "(2)若轉移矩陣 \\(A\\) 滿足 \\(\\left[ \\begin{array}{c} a_{ n+1 } \\\\ b_{ n+1 } \\end{array} \\right]=A"
            "\\left[ \\begin{array}{c} a_{ n } \\\\ b_{ n } \\end{array} \\right]\\)，則 \\(A=\\)________。\n"
            "(3)已知當遊戲長時間持續玩下去時，地鼠每次從甲洞出現的機率會趨近於定值k，求k的值。"
        )
        k = stationary_first([[Surd.of(v) for v in row] for row in A])
        label = next(item["label"] for item in choices if item["value"] == answer_choice)
        parts = [part("initial", "(1) 選項", answer_choice, "single_choice", choices=choices, input_type="select",
                      group_label="(1) 初始狀態")]
        parts += matrix_parts("A", "(2) A", A, group_label="(2) 轉移矩陣 A")
        parts.append(number_part("k", "(3) k =", k, group_label="(3) 長期機率"))
        note = f"(1) 選 {label}。(2) A = {nested(A)}。(3) k = {plain(k)}。"
        return stem(text), parts, note, extra, "mixed"

    if key in {"pr10", "q7"}:
        if key == "pr10":
            leave, enter = Fraction(3, 10), Fraction(2, 10)
            template = (
                "根據某地區統計資料顯示：\n開車的人隔年有{leave}改為不開車；\n不開車的人隔年有{enter}改為開車。\n"
                "已知該地區開車與不開車人口的比例每年均保持不變，求開車人口的比例。"
            )
            label = "開車人口的比例"
        else:
            leave, enter = Fraction(9, 10), Fraction(3, 10)
            template = (
                "一研究員觀察某區的地景變化發現：\n沒有植物生長的裸地隔年有{leave}有植物生長；\n"
                "有植物生長的地區隔年有{enter}變成裸地；\n已知此區裸地所占的比例每年均保持不變，求裸地的比例。"
            )
            label = "裸地的比例"
        if vary:
            leave = Fraction(rng.choice([1, 2, 3, 4, 5, 6, 7, 8, 9]), 10)
            enter = Fraction(rng.choice([1, 2, 3, 4, 5, 6]), 10)
        A = [[1 - leave, enter], [leave, 1 - enter]]
        value = stationary_first([[Surd.of(v) for v in row] for row in A])
        text = template.format(leave=pct(leave), enter=pct(enter))
        return stem(text), [percent_part("stable", label, value)], f"{label}為 {pct(value)}。", extra, "stationary"

    if key == "tf1":
        matrix = [[SQRT2 / 2, SQRT2 / 2], [SQRT2 / 2, -SQRT2 / 2]]
        answer = "×"
        if vary:
            angle = rng.choice([30, 45, 60, 90, 120])
            if rng.random() < 0.5:
                matrix = rotation_matrix(angle)
                answer = "○"
            else:
                matrix = reflection_matrix(angle)
                answer = "×"
        is_rotation = det2(matrix) == 1 and (
            matrix[0][0] == matrix[1][1] and matrix[0][1] == -matrix[1][0]
        )
        if (answer == "○") != bool(is_rotation):
            raise ValueError("rotation statement truth mismatch")
        text = "下列敘述對的打「○」，錯的打「×」。\n" + matrix_latex(matrix) + " 是旋轉矩陣。"
        return stem(text), [tf_part(answer)], f"行列式為 {plain(det2(matrix))}，敘述為 {answer}。", extra, "statement"

    if key == "tf2":
        matrix = [[Surd(Fraction(-1, 2)), SQRT3 / 2], [SQRT3 / 2, Surd(Fraction(1, 2))]]
        answer = "○"
        if vary:
            angle = rng.choice([0, 30, 45, 60, 90, 135])
            if rng.random() < 0.5:
                matrix = reflection_matrix(angle)
            else:
                matrix = rotation_matrix(angle if angle else 30)
        answer = "○" if det2(matrix) == -1 and matrix[0][1] == matrix[1][0] else "×"
        text = "下列敘述對的打「○」，錯的打「×」。\n" + matrix_latex(matrix) + " 是鏡射矩陣。"
        return stem(text), [tf_part(answer)], f"行列式為 {plain(det2(matrix))}，敘述為 {answer}。", extra, "statement"

    if key == "tf3":
        matrix = [[1, 2], [2, 3]]
        if vary:
            while True:
                matrix = [[rng.randint(-4, 4) for _ in range(2)] for _ in range(2)]
                if not det2(matrix).is_zero():
                    break
        answer = "○" if abs(det2(matrix).c[0]) == 1 else "×"
        text = (
            "下列敘述對的打「○」，錯的打「×」。\n任何三角形經過二階方陣 "
            + matrix_latex(matrix) + " 變換後的面積都與原面積相同。"
        )
        return stem(text), [tf_part(answer)], f"行列式為 {plain(det2(matrix))}，面積倍率為 {plain(abs(det2(matrix).c[0]))}，敘述為 {answer}。", extra, "statement"

    if key == "tf4":
        matrix = [[Fraction(-3, 10), Fraction(8, 10)], [Fraction(13, 10), Fraction(2, 10)]]
        if vary:
            kind = rng.choice(["valid", "negative", "sum"])
            a = Fraction(rng.choice([2, 3, 4, 6, 7]), 10)
            b = Fraction(rng.choice([1, 2, 3, 5]), 10)
            matrix = [[a, b], [1 - a, 1 - b]]
            if kind == "negative":
                matrix = [[-a, b], [1 + a, 1 - b]]
            elif kind == "sum":
                matrix = [[a, b], [1 - a, b]]
                if 2 * b == 1:
                    matrix[1][1] = b + Fraction(1, 10)
        valid = transition_ok([[Surd.of(v) for v in row] for row in matrix])
        answer = "○" if valid else "×"
        shown = [[dec(v) for v in row] for row in matrix]
        body = (
            r"\(\left[ \begin{array}{cc} " + shown[0][0] + " & " + shown[0][1] + r" \\ "
            + shown[1][0] + " & " + shown[1][1] + r" \end{array} \right]\)"
        )
        text = "下列敘述對的打「○」，錯的打「×」。\n" + body + " 是轉移矩陣。"
        return stem(text), [tf_part(answer)], f"敘述為 {answer}。", extra, "statement"

    if key == "q3":
        P = (6, 4)
        sx, sy, turn, mirror, shear = 2, 3, 30, -30, Fraction(1, 2)
        if vary:
            P = (nz(rng, 1, 8), nz(rng, 1, 8))
            sx, sy = rng.choice([2, 3]), rng.choice([2, 3, 4])
            turn = rng.choice([30, 45, 60, 90])
            mirror = rng.choice([-30, -45, -60, 30, 45])
            shear = Fraction(rng.choice([1, 2, 3, -1]), rng.choice([1, 2]))
        scaled = (Surd(sx * P[0]), Surd(sy * P[1]))
        turned = rotate(P, turn)
        mirrored = reflect(P, mirror)
        sheared = (Surd(P[0]) + Surd.of(shear) * P[1], Surd(P[1]))
        mirror_text = str(mirror) + "{}^\\circ"
        text = (
            "求將點 " + pt("P", P) + " 分別作下列各變換後的點坐標。\n"
            "(1)\t以原點為中心，沿著x軸方向伸縮 \\(" + str(sx) + "\\) 倍，沿著y軸方向伸縮 \\(" + str(sy) + "\\) 倍。\n"
            "(2)\t以原點為中心逆時針旋轉" + str(turn) + "°。\n"
            "(3)\t對過原點且斜角為 \\(" + mirror_text + "\\) 的直線鏡射。\n"
            "(4)\t水平推移y坐標的 \\(" + latex(shear) + "\\) 倍。"
        )
        parts = (
            point_parts("s", "(1) 伸縮後", scaled, group_label="(1) 伸縮")
            + point_parts("r", "(2) 旋轉後", turned, group_label="(2) 旋轉")
            + point_parts("m", "(3) 鏡射後", mirrored, group_label="(3) 鏡射")
            + point_parts("h", "(4) 推移後", sheared, group_label="(4) 水平推移")
        )
        note = (
            f"(1) {coord(scaled)}；(2) {coord(turned)}；(3) {coord(mirrored)}；(4) {coord(sheared)}。"
        )
        return stem(text), parts, note, extra, "four_maps"

    if key == "q4":
        angle, scale_factor = -45, 2
        if vary:
            angle = rng.choice([-30, -45, -60, 30, 45, 60, 120, 150])
            scale_factor = rng.choice([1, 2, 3])
        matrix = [[scale_factor * value for value in row] for row in rotation_matrix(angle)]
        unsigned = abs(angle)
        text = (
            "設二階方陣 " + matrix_latex(matrix) + " 所代表的線性變換是將坐標平面上的點 \\(P\\left ( { x,y } \\right )\\) "
            "映射到點 \\(P'\\left ( { x',y' } \\right )\\)。已知 \\(P\\left ( { x,y } \\right )\\) 不是原點 "
            "\\(O\\left ( { 0,0 } \\right )\\)，求角度 \\(\\angle POP'\\)（介於 \\(0{}^\\circ\\) 到 \\(180{}^\\circ\\)）。"
        )
        return stem(text), [part("angle", "∠POP′ =", unsigned, "angle", input_type="text")], f"∠POP′ = {unsigned}°。", extra, "angle"

    if key == "q8":
        p, q, r, bottom, slope = 3, -2, 1, -8, 2
        if vary:
            p = nz(rng, 1, 5)
            q = nz(rng, -4, 4)
            bottom = nz(rng, -9, 9)
            slope = rng.randint(-5, 5)
            r = rng.randint(-4, 4)
        # Transformed slope of the image line is (a + bottom * p / q) / 1 for x' = x.
        # y = (p x - r) / (-q); y' = a x + bottom y.
        a = Fraction(slope) + Fraction(bottom * p, q)
        text = (
            "在坐標平面上，已知二階方陣 \\(A=\\left[ \\begin{array}{cc} 1 & 0 \\\\ a & " + str(bottom)
            + " \\end{array} \\right]\\) 將直線 \\(L\\,\\ :\\ \\," + _line(p, q, r) + "\\) 變換到一條斜率為 \\("
            + str(slope) + "\\) 的直線，求實數a的值。"
        )
        return stem(text), [number_part("a", "a =", a)], f"a = {plain(a)}。", extra, "line"

    if key == "q9":
        center, radius, angle = (2, 0), 2, 120
        if vary:
            center = (nz(rng, -4, 4), rng.randint(-3, 3))
            radius = rng.randint(1, 4)
            angle = rng.choice([30, 60, 90, 120, 150, -60, -90, -120])
        image = rotate(center, angle)
        h, k = image
        equation = "(x" + _signed(-h) + ")^2+(y" + _signed(-k) + ")^2=" + str(radius * radius)
        display = (
            r"\left ( { x" + _signed_latex(-h) + r" } \right ) ^ { 2 } +\left ( { y" + _signed_latex(-k)
            + r" } \right ) ^ { 2 } =" + str(radius * radius)
        )
        direction = "逆時針" if angle > 0 else "順時針"
        original_circle = (
            r"\left ( { x" + _signed_latex(-Surd(center[0])) + r" } \right ) ^ { 2 } +\left ( { y"
            + _signed_latex(-Surd(center[1])) + r" } \right ) ^ { 2 } =" + str(radius * radius)
        )
        if center[1] == 0:
            original_circle = (
                r"\left ( { x" + _signed_latex(-Surd(center[0])) + r" } \right ) ^ { 2 } +y ^ { 2 } ="
                + str(radius * radius)
            )
        text = (
            "已知將圓 \\(C\\,\\ :\\ \\," + original_circle + "\\) 以原點為中心" + direction + "旋轉 \\("
            + str(abs(angle)) + "{}^\\circ\\) 後成另一圓 \\(C'\\)，求 \\(C'\\) 的方程式。"
        )
        parts = [part("equation", "C′ 的方程式", equation, "equation", input_type="text")]
        return stem(text), parts, "C′：" + display.replace(" ", "") + "。", extra, "circle"

    if key == "q10":
        P = (2, -2)
        Q = rotate(P, 120)
        if Q != (SQRT3 - 1, SQRT3 + 1) or not (float(Q[0]) > 0 and float(Q[1]) > 0):
            raise ValueError("Q10 reviewed point changed")
        return source["problem_text"], point_parts("Q", "Q", Q), f"Q = {coord(Q)}。", extra, "rotation"

    if key == "q11":
        a0, b0, fa, fb = 120, 180, Fraction(1, 2), Fraction(1, 2)
        if vary:
            a0 = rng.choice([100, 120, 150, 160, 200, 240])
            b0 = rng.choice([120, 180, 200, 240, 300])
            fa = Fraction(1, rng.choice([2, 3, 4]))
            fb = Fraction(1, rng.choice([2, 3, 4]))
        # First pour fraction fa of bottle A into B, then fraction fb of bottle B back into A.
        first = [[1 - fa, 0], [fa, 1]]
        second = [[1, fb], [0, 1 - fb]]
        A = mul_matrix([[Surd.of(v) for v in row] for row in second], [[Surd.of(v) for v in row] for row in first])
        state = (Surd(a0), Surd(b0))
        one = apply_state(A, state)
        two = apply_state(A, one)
        total = a0 + b0
        stable = Fraction(total) * Fraction(A[0][1].c[0]) / (Fraction(A[0][1].c[0]) + Fraction(A[1][0].c[0]))
        text = (
            "有甲、乙兩支瓶子，分別裝有 \\(" + str(a0) + "\\) 毫升與 \\(" + str(b0) + "\\) 毫升的水。每一輪操作如下：\n"
            "先將甲瓶的水倒出" + _fraction_word(fa) + "到乙瓶；\n"
            "再將乙瓶的水倒出" + _fraction_word(fb) + "回甲瓶。\n"
            "設n輪操作後，甲、乙兩瓶分別有 \\(a_{ n }\\) 與 \\(b_{ n }\\) 毫升的水，且二階轉移矩陣A滿足\n"
            "\\(\\left[ \\begin{array}{c} a_{ n } \\\\ b_{ n } \\end{array} \\right]=A\\left[ \\begin{array}{c} a_{ n-1 } "
            "\\\\ b_{ n-1 } \\end{array} \\right]\\)。\n"
            "(1)\t求轉移矩陣A。\n(2)\t求 \\(a_{ 2 }\\) 的值。\n"
            "(3)\t已知重複持續操作下去甲、乙兩瓶的水量會趨近穩定狀態，求在穩定狀態時甲瓶的水量。"
        )
        parts = matrix_parts("A", "(1) A", A, group_label="(1) 轉移矩陣 A")
        parts.append(number_part("a2", "(2) a₂ =", two[0], group_label="(2)"))
        parts.append(number_part("stable", "(3) 穩定時甲瓶的水量", stable, group_label="(3)"))
        note = f"(1) A = {nested(A)}。(2) a₂ = {plain(two[0])}。(3) 穩定時甲瓶有 {plain(stable)} 毫升。"
        return stem(text), parts, note, extra, "pouring"

    raise ValueError(f"unknown Math4A unit 10 source: {key}")


def _line(p, q, r):
    def term(coefficient, symbol, first):
        if coefficient == 0:
            return ""
        sign = "-" if coefficient < 0 else ("" if first else "+")
        magnitude = abs(coefficient)
        body = symbol if symbol and magnitude == 1 else (str(magnitude) + symbol)
        return sign + body

    left = term(p, "x", True) + term(q, "y", p == 0)
    return left + "=" + str(r)


def _signed(value):
    value = Surd.of(value)
    if value.is_zero():
        return ""
    text = plain(value)
    compound = "+" in text[1:] or "-" in text[1:]
    if compound:
        return "+(" + text + ")"
    return text if float(value) < 0 else "+" + text


def _signed_latex(value):
    value = Surd.of(value)
    if value.is_zero():
        return ""
    text = latex(value)
    compound = "+" in text[1:] or "-" in text[1:]
    if compound:
        return "+\\left(" + text + "\\right)"
    return text if float(value) < 0 else "+" + text


def _fraction_word(value):
    value = Fraction(value)
    if value == Fraction(1, 2):
        return "一半"
    return "\\(\\frac { " + str(value.numerator) + " } { " + str(value.denominator) + " }\\)"


def _display(parts):
    values = []
    seen_groups = set()
    for item in parts:
        if not item.get("scored", True):
            continue
        if item.get("role") == "matrix_cell":
            group = item["matrix_group"]
            if group in seen_groups:
                continue
            seen_groups.add(group)
            cells = [cell for cell in parts if cell.get("matrix_group") == group and cell.get("role") == "matrix_cell"]
            grid = [[cells[i * 2 + j]["answer"] for j in range(2)] for i in range(2)]
            values.append(f"{item.get('matrix_label', group)} = [" + "; ".join(", ".join(row) for row in grid) + "]")
            continue
        label = str(item["label"]).rstrip()
        answer = item["answer"]
        if item.get("checker") == "percent":
            answer = f"{answer}%"
        if item.get("checker") == "single_choice":
            answer = next((choice["label"] for choice in item.get("choices", []) if choice["value"] == answer), answer)
        if label.endswith("="):
            values.append(f"{label} {answer}")
        else:
            values.append(f"{label}：{answer}")
    return "；".join(values)


def build(key, seed, *, reviewed_source, figure_loader):
    if key not in ORDER:
        raise ValueError("unknown Math4A unit 10 source")
    if reviewed_source.get("local_key", key) != key or reviewed_source.get("source_section") != "10.矩陣的應用":
        raise ValueError("Math4A unit 10 source identity changed")
    seed = 0 if seed is None else int(seed)
    if seed < 0:
        raise ValueError("seed must be nonnegative")
    text, parts, solution_note, extra, hint_key = build_content(key, seed, reviewed_source)
    media = []
    for image in reviewed_source.get("images") or []:
        raw = figure_loader(image["file"], image["sha256"])
        if sha256(raw).hexdigest() != image["sha256"]:
            raise ValueError("Math4A unit 10 figure hash changed")
        media.append({
            "url": "data:image/png;base64," + b64encode(raw).decode("ascii"),
            "alt": FIGURE_ALT.get(key, "教材原圖"),
            "origin": "reviewed_source",
            "sha256": image["sha256"],
        })
    if media and key not in FIXED_ORIGINALS:
        raise ValueError("Math4A unit 10 figure attached to an unexpected source")
    if key in FIXED_ORIGINALS and len(media) != 1:
        raise ValueError("Math4A unit 10 reviewed figure missing")
    answer = {item["key"]: item["answer"] for item in parts if item.get("scored", True)}
    contract = {
        "answer_type": "multi_part",
        "parts": parts,
        "checker": "math4a_u10_source_contract",
        "checker_key": "math4a_u10_source_contract",
        "submission": "per_question",
    }
    if len(parts) == 1 and parts[0]["checker"] == "true_false":
        contract["answer_type"] = "single_choice"
        contract["choices"] = parts[0]["choices"]
    assessment = key in WORKSHEET
    hints = list(HINTS[hint_key])
    fixed = key in FIXED_ORIGINALS
    question = {
        "candidate_source_key": key,
        "source_label": reviewed_source["source_label"],
        "skill_id": reviewed_source["skill_id"],
        "question_text": text,
        "answer": answer,
        "answer_contract": contract,
        "answer_type": contract["answer_type"],
        "presentation_mode": contract["answer_type"],
        "parameters": {"original": seed == 0 or fixed, "seed": seed},
        "fixed_original": fixed,
        "original_retention_reason": FIXED_ORIGINALS.get(key),
        "variation_available": not fixed,
        "generator_mode": "original_fallback" if fixed else "generated",
        "reference_solution": solution_note,
        "reference_parts": [],
        "display_answer": _display(parts),
        "tutor_hints": hints,
        "handwriting_hints": hints,
        "part_hints": hints,
        "handwriting_allowed": True,
        "graded": True,
        "auto_graded": True,
        "records_skill_mastery": not assessment,
        "assessment_total_score": False if assessment else None,
        "figure_media": media,
        "source_section": reviewed_source["source_section"],
        "boundary_notes": dict(BOUNDARY_NOTES),
        "concept": OPERATIONS[key],
        "chapter_assessment": assessment,
        "question_layout": "general_high_multipart",
        "generation_details": extra,
        "matrix_input": "native_grid",
    }
    if contract.get("choices"):
        question["choices"] = contract["choices"]
    if key == "ex5":
        question["answer_instruction"] = "兩個解都要寫出。兩個解的先後可以交換，每個有序對內的 x、y 坐標不可交換。"
    if key == "pr4":
        question["answer_instruction"] = "第(1)小題在下方手寫區的原圖上作圖，不自動評分；第(2)小題填寫面積比，例如以「新:舊」表示。"
        question["drawing_auto_graded"] = False
    if key == "q4":
        question["answer_instruction"] = "填寫 0° 到 180° 之間的角度。"
    if key == "q9":
        question["answer_instruction"] = "寫出完整的圓方程式，須含等號。"
    if any(item.get("checker") == "percent" for item in parts):
        question.setdefault("answer_instruction", "比例可寫成百分數、小數或分數。")
    if media:
        question["image_base64"] = media[0]["url"]
        question["visual_spec"] = {
            "kind": "image",
            "usage": "practice_scratchpad_background",
            "placement": "stem_with_handwriting",
            "handwriting_allowed": True,
            "count": len(media),
            "option_figure": False,
            "background_separate_from_ink": True,
        }
    else:
        question["visual_spec"] = {"kind": "handwriting", "handwriting_allowed": True, "placement": "handwriting"}
    return question
