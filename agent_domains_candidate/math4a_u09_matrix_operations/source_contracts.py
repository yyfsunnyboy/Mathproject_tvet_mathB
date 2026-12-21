"""Reviewed Math4A unit 9 matrix operations, variants and answer contracts."""
from __future__ import annotations

from fractions import Fraction
import random

from .algebra import (
    add, det2, equal, identity, inverse2, matrix_latex, mul, nested_text, plain, power, scale, shape, sub,
)

ORDER = [
    "pr1", "ex1", "pr2", "ex2", "pr3",
    "ex3", "pr4", "ex4", "pr5", "ex5", "pr6", "ex6", "pr7", "ex7", "pr8",
    "ex8", "pr9", "ex9", "pr10", "ex10", "pr11", "ex11", "pr12", "ex12", "pr13",
    "ex13", "pr14", "ex14", "pr15",
    "pr16", "ex15", "pr17", "ex16", "pr18", "ex17", "pr19",
    "tf1", "tf2", "tf3",
    "q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8", "q9", "q10", "q11", "q12", "q13", "q14", "q15",
]
WORKSHEET = ORDER[36:]

MEANING = "gh_MatrixMeaningAndEquality"
ADD = "gh_MatrixAdditionSubtractionScalarMultiplication"
MULT = "gh_MatrixMultiplication"
INV = "gh_InverseOfSecondOrderMatrix"

SKILLS = {
    **{key: MEANING for key in ("pr1", "ex1", "pr2", "ex2", "pr3", "q1", "q2")},
    **{key: ADD for key in ("ex3", "pr4", "ex4", "pr5", "ex5", "pr6", "ex6", "pr7", "ex7", "pr8", "tf1", "q3", "q4")},
    **{key: MULT for key in (
        "ex8", "pr9", "ex9", "pr10", "ex10", "pr11", "ex11", "pr12", "ex12", "pr13",
        "ex13", "pr14", "ex14", "pr15", "tf2", "q5", "q6", "q7", "q13",
    )},
    **{key: INV for key in (
        "pr16", "ex15", "pr17", "ex16", "pr18", "ex17", "pr19", "tf3",
        "q8", "q9", "q10", "q11", "q12", "q14", "q15",
    )},
}

OPERATIONS = {
    "pr1": "m4a_u09_matrix_order_and_entry_selection",
    "ex1": "m4a_u09_matrix_from_entry_formula",
    "pr2": "m4a_u09_matrix_from_entry_formula",
    "ex2": "m4a_u09_matrix_equality_corresponding_entries",
    "pr3": "m4a_u09_matrix_equality_simultaneous_unknowns",
    "ex3": "m4a_u09_matrix_addition",
    "pr4": "m4a_u09_matrix_addition",
    "ex4": "m4a_u09_matrix_subtraction_both_orders",
    "pr5": "m4a_u09_matrix_subtraction_both_orders",
    "ex5": "m4a_u09_unknown_matrix_from_sum",
    "pr6": "m4a_u09_unknown_matrix_from_difference",
    "ex6": "m4a_u09_scalar_multiple_and_linear_combination",
    "pr7": "m4a_u09_scalar_multiple_and_linear_combination",
    "ex7": "m4a_u09_unknown_matrix_from_scaled_equation",
    "pr8": "m4a_u09_unknown_matrix_on_both_sides",
    "ex8": "m4a_u09_product_defined_in_one_order",
    "pr9": "m4a_u09_product_defined_in_one_order",
    "ex9": "m4a_u09_products_in_both_orders_different_shapes",
    "pr10": "m4a_u09_products_in_both_orders_same_shape_unequal",
    "ex10": "m4a_u09_associative_and_left_distributive_laws",
    "pr11": "m4a_u09_right_distributive_law",
    "ex11": "m4a_u09_scalar_factors_and_product",
    "pr12": "m4a_u09_product_of_two_matrices",
    "ex12": "m4a_u09_equal_products_with_different_factors",
    "pr13": "m4a_u09_nonzero_matrices_with_zero_product",
    "ex13": "m4a_u09_matrix_power_as_multiple_of_identity",
    "pr14": "m4a_u09_matrix_power_by_period",
    "ex14": "m4a_u09_matrix_multiplication_property_selection",
    "pr15": "m4a_u09_parameter_for_commutative_square_expansion",
    "pr16": "m4a_u09_verify_inverse_by_products",
    "ex15": "m4a_u09_inverse_of_second_order_matrix",
    "pr17": "m4a_u09_inverse_of_second_order_matrix",
    "ex16": "m4a_u09_invertible_and_singular_matrices",
    "pr18": "m4a_u09_invertible_and_singular_matrices",
    "ex17": "m4a_u09_left_matrix_equation_with_column_vector",
    "pr19": "m4a_u09_left_matrix_equation_with_column_vector",
    "tf1": "m4a_u09_assessment_scalar_multiplication_statement",
    "tf2": "m4a_u09_assessment_diagonal_left_multiplication_statement",
    "tf3": "m4a_u09_assessment_rotation_inverse_statement",
    "q1": "m4a_u09_assessment_matrix_from_entry_formula",
    "q2": "m4a_u09_assessment_matrix_equality_unknowns",
    "q3": "m4a_u09_assessment_addition_and_linear_combination",
    "q4": "m4a_u09_assessment_unknown_matrix_equation",
    "q5": "m4a_u09_assessment_three_products_with_excel_reference",
    "q6": "m4a_u09_assessment_common_right_factor",
    "q7": "m4a_u09_assessment_sum_of_matrix_powers",
    "q8": "m4a_u09_assessment_parameter_for_singular_matrix",
    "q9": "m4a_u09_assessment_left_matrix_equation",
    "q10": "m4a_u09_assessment_recover_common_left_factor",
    "q11": "m4a_u09_assessment_matrix_equation_with_identity_term",
    "q12": "m4a_u09_assessment_inverse_as_linear_combination",
    "q13": "m4a_u09_assessment_power_coefficients",
    "q14": "m4a_u09_assessment_matrix_from_column_actions_and_factorization",
    "q15": "m4a_u09_assessment_right_matrix_equation_password",
}

STAGES = {
    "pr1": "basic", "ex1": "basic", "pr2": "basic", "ex2": "basic", "pr3": "advanced",
    "ex3": "basic", "pr4": "basic", "ex4": "basic", "pr5": "basic",
    "ex6": "basic", "pr7": "basic",
    "ex5": "advanced", "pr6": "advanced", "ex7": "advanced", "pr8": "advanced",
    "ex8": "basic", "pr9": "basic", "ex9": "basic", "pr10": "basic",
    "ex10": "basic", "pr11": "basic", "ex11": "basic", "pr12": "basic",
    "ex12": "advanced", "pr13": "advanced", "ex13": "advanced", "pr14": "advanced",
    "ex14": "advanced", "pr15": "advanced",
    "pr16": "basic", "ex15": "basic", "pr17": "basic", "ex16": "basic", "pr18": "basic",
    "ex17": "advanced", "pr19": "advanced",
}
for _key in WORKSHEET:
    STAGES[_key] = "assessment"

TF_CHOICES = [{"label": "○", "value": "○", "text": "○"}, {"label": "×", "value": "×", "text": "×"}]
EQUAL_CHOICES = [
    {"label": "相等", "value": "相等", "text": "相等"},
    {"label": "不相等", "value": "不相等", "text": "不相等"},
]
PRODUCT_CHOICES = [
    {"label": "有意義", "value": "有意義", "text": "有意義（請填寫乘積）"},
    {"label": "沒有意義", "value": "沒有意義", "text": "沒有意義"},
]
INVERSE_CHOICES = [
    {"label": "有反方陣", "value": "有反方陣", "text": "有反方陣（請填寫反方陣）"},
    {"label": "沒有反方陣", "value": "沒有反方陣", "text": "沒有反方陣"},
]

BOUNDARY_NOTES = {
    "shape": "矩陣答案以原生格填寫，判分同時檢查列數、行數與每個元素的位置。3×2 與 2×3 互換、元素位置錯置都不接受。",
    "linked": "隨堂練習4 內嵌例題3 的 A、B；隨堂練習11 內嵌例題10 的 A、B、C。隨堂練習1 與隨堂練習16 各自獨立。",
    "undefined": "乘積沒有意義或矩陣沒有反方陣時，以選擇控制作答；選取後隱藏並不要求填寫不存在的矩陣格。",
    "verification": "例題12 與隨堂練習13 要求實算等式兩邊或乘積，不以是非題代替。隨堂練習12 只求 AB。",
    "q5": "基礎題5 第(1)小題的 AB、CA、C² 各自評分；第(2)小題的 Excel 操作只保留參考說明，不重複評分，也不另加題。",
    "q8": "a=-4 與 a=3 兩個根都要寫出；次序可以交換，重複的根不接受。",
    "q14": "兩小題同題。第(2)小題未知矩陣的位置是 [[a,c],[b,d]]，題面不先給第(1)小題的答案。",
    "q15": "矩陣方程為 XA=B，以右乘 A 的反方陣求有序的 X。",
    "figures": "本單元沒有必要題圖。課文資料表與 Excel 解說不作為題面。",
    "assessment": "章末依教材順序為觀念澄清1–3，再接基礎題1–9 與進階題10–15，共 18 題。章末不計總分，也不計入技能掌握。重出只更換目前這一題。",
}

HINTS = {
    "order": [
        "先數矩陣橫向的列數與直向的行數，階數寫成列數×行數。",
        "第 (i, j) 元位於第 i 列、第 j 行。",
        "逐一檢查每個敘述，選出所有正確的選項。",
    ],
    "formula": [
        "依題目給的階數決定矩陣有幾列、幾行。",
        "把每一組列指標與行指標代入元素公式。",
        "依照列與行的位置，把算出的元素填入矩陣。",
    ],
    "equality": [
        "兩個矩陣相等時，階數相同，而且對應位置的元素相等。",
        "把相同位置的元素列成等式。",
        "若同一組等式含有多個未知數，用加減消去或代入求出各未知數。",
    ],
    "addition": [
        "確認兩個矩陣的階數相同，才能相加或相減。",
        "把對應位置的元素相加或相減。",
        "係數積要把係數乘上矩陣的每一個元素，並注意負號。",
    ],
    "unknown": [
        "把含未知矩陣的項移到等號同一邊，其餘項移到另一邊。",
        "整理未知矩陣前面的係數。",
        "將等式兩邊同除以該係數，再逐一計算對應位置的元素。",
    ],
    "product": [
        "左矩陣的行數等於右矩陣的列數時，乘積才有意義。",
        "乘積的第 (i, j) 元，是左矩陣第 i 列與右矩陣第 j 行對應元素乘積的和。",
        "矩陣乘法的順序不能任意交換；乘積沒有意義時，在選單選擇「沒有意義」。",
    ],
    "laws": [
        "依括號與運算順序，分別計算等式兩邊的矩陣。",
        "乘法依列與行對應相乘後相加，加法依對應位置相加。",
        "比較兩邊算出的矩陣，判斷是否相等。",
    ],
    "power": [
        "先計算較低次方的乘積，觀察它與單位方陣或原矩陣的關係。",
        "利用這個關係把較高次方化簡。",
        "求矩陣的和時，看清楚首項與末項包含哪些次方。",
    ],
    "inverse": [
        "二階方陣的行列式為左上與右下元素的乘積，減去右上與左下元素的乘積。",
        "行列式不為 0 時才有反方陣；交換主對角線元素，把另兩個元素變號，再除以行列式。",
        "沒有反方陣時，在選單選擇「沒有反方陣」。",
    ],
    "equation": [
        "先確認未知矩陣在已知矩陣的左邊或右邊。",
        "未知矩陣在右邊時，在等式兩邊左乘反方陣；未知矩陣在左邊時，在等式兩邊右乘反方陣。",
        "若未知矩陣的項不只一處，先合併係數矩陣，再乘上它的反方陣。",
    ],
    "statement": [
        "依敘述中的矩陣運算，實際計算等號左邊。",
        "比較計算結果與等號右邊的矩陣或敘述。",
        "兩者一致時敘述正確，不一致時敘述錯誤。",
    ],
    "selection": [
        "分別計算各選項等式兩邊的矩陣。",
        "矩陣乘法不一定可交換，展開平方時要保留乘積的順序。",
        "選出所有與計算結果相符的選項。",
    ],
    "scalar_factor": [
        "比較等號兩邊對應位置的元素，找出提出的係數。",
        "把提出係數後的矩陣相乘，再乘上兩個係數。",
        "依列與行的位置填寫乘積的每個元素。",
    ],
    "verify_inverse": [
        "分別計算 AB 與 BA。",
        "逐一比較兩個乘積與單位方陣的對應元素。",
        "兩個乘積都等於單位方陣時，B 才是 A 的反方陣。",
    ],
    "singular_parameter": [
        "計算含有參數的二階方陣的行列式。",
        "沒有反方陣時，行列式等於 0。",
        "解所得的方程式，找出所有符合的參數值。",
    ],
    "inverse_combination": [
        "先依題目要求計算第(1)小題的矩陣。",
        "觀察這個結果與單位方陣的倍數有什麼關係。",
        "利用反方陣與原矩陣相乘等於單位方陣，整理出係數。",
    ],
}


def rng_for(key, seed):
    return random.Random(f"math4a-u09:{key}:{int(seed)}")


def nz(rng, low=-6, high=6):
    while True:
        value = rng.randint(low, high)
        if value:
            return value


def rand_matrix(rng, rows, cols, low=-6, high=6):
    return [[rng.randint(low, high) for _ in range(cols)] for _ in range(rows)]


def invertible(rng, low=-5, high=5, negative=False):
    while True:
        value = rand_matrix(rng, 2, 2, low, high)
        determinant = det2(value)
        if determinant and (determinant < 0 if negative else True):
            return value


def singular(rng):
    while True:
        first = [nz(rng, -5, 5), rng.randint(-5, 5)]
        factor = nz(rng, -3, 3)
        value = [first, [factor * first[0], factor * first[1]]]
        if any(any(row) for row in value) and det2(value) == 0:
            return value


def part(key, label, answer, checker, **extra):
    return {"key": key, "label": label, "answer": str(answer), "checker": checker, "scored": True, **extra}


def number_part(key, label, value, **extra):
    return part(key, label, plain(value), "number", input_type="text", **extra)


def matrix_parts(prefix, label, values, *, group_label=None, availability_group=None):
    rows, cols = shape(values)
    result = []
    for i in range(rows):
        for j in range(cols):
            result.append(part(
                f"{prefix}_r{i + 1}_c{j + 1}",
                f"{label} 第{i + 1}列第{j + 1}行",
                plain(values[i][j]),
                "matrix_cell",
                input_type="text",
                role="matrix_cell",
                matrix_group=prefix,
                matrix_label=label,
                matrix_rows=rows,
                matrix_cols=cols,
                matrix_row=i + 1,
                matrix_col=j + 1,
                group_label=group_label or label,
                **({"availability_group": availability_group} if availability_group else {}),
            ))
    return result


def conditional_matrix(prefix, label, values, *, kind, dimensions=(2, 2), group_label=None):
    unavailable = values is None
    if kind == "product":
        choices = PRODUCT_CHOICES
        answer = "沒有意義" if unavailable else "有意義"
        status_label = f"{label} 是否有意義"
    else:
        choices = INVERSE_CHOICES
        answer = "沒有反方陣" if unavailable else "有反方陣"
        status_label = f"{label} 是否有反方陣"
    status = part(
        f"{prefix}_status", status_label, answer, "choice",
        choices=choices, input_type="select", role="status",
        availability="unavailable" if unavailable else "available",
        availability_group=prefix,
        matrix_group=prefix, group_label=group_label or label,
    )
    # Use only the outer dimensions of the presented operands for the grid.
    # Even an unavailable result must have the same answer-neutral structure.
    rows, cols = dimensions
    if values is not None and shape(values) != dimensions:
        raise ValueError("conditional matrix dimensions do not match")
    cells = []
    for i in range(rows):
        for j in range(cols):
            cells.append(part(
                f"{prefix}_r{i + 1}_c{j + 1}",
                f"{label} 第{i + 1}列第{j + 1}行",
                "" if unavailable else plain(values[i][j]),
                "matrix_cell",
                input_type="text",
                role="matrix_cell",
                matrix_group=prefix,
                matrix_label=label,
                matrix_rows=rows,
                matrix_cols=cols,
                matrix_row=i + 1,
                matrix_col=j + 1,
                group_label=group_label or label,
                availability_group=prefix,
                hidden_when_unavailable=True,
            ))
    return [status, *cells]


def named(name, values):
    return matrix_latex(values, name)


def matrix_text(values):
    return nested_text(values)


def display_matrix(label, values):
    if values is None:
        return f"{label}：不存在"
    return f"{label} = {nested_text(values)}"

def build_content(key, seed, source):
    original = seed == 0
    rng = rng_for(key, seed)
    extra = {}
    vary = not original

    # ---------- Meaning and equality ----------
    if key == "pr1":
        A = [[1, 2], [3, 4], [5, 6]]
        claims = [
            ("A有 \\(2\\) 列3行", False),
            ("A是 \\(3\\times 2\\) 階的矩陣", True),
            ("A是一個方陣", False),
            ("第 \\(\\left ( { 2,\\ 1 } \\right )\\) 元是2", False),
            ("第 \\(\\left ( { 3,\\ 2 } \\right )\\) 元是6", True),
        ]
        if vary:
            rows, cols = rng.choice([(3, 2), (2, 3), (3, 3), (2, 2)])
            while True:
                A = rand_matrix(rng, rows, cols, -9, 9)
                if len({v for row in A for v in row}) == rows * cols:
                    break
            i, j = rng.randint(1, rows), rng.randint(1, cols)
            p, q = rng.randint(1, rows), rng.randint(1, cols)
            swap = rng.random() < 0.5
            stated_rows, stated_cols = (cols, rows) if swap and rows != cols else (rows, cols)
            if rows == cols and rng.random() < 0.5:
                stated_rows += 1
            claimed_entry = A[i - 1][j - 1] + (rng.choice([-2, -1, 1, 2]) if rng.random() < 0.5 else 0)
            claimed_other = A[p - 1][q - 1] + (rng.choice([-2, -1, 1, 2]) if rng.random() < 0.5 else 0)
            square_claim = rng.random() < 0.5
            claims = [
                (f"A有 \\({stated_rows}\\) 列{stated_cols}行", (stated_rows, stated_cols) == (rows, cols)),
                (f"A是 \\({rows}\\times {cols}\\) 階的矩陣" if rng.random() < 0.6 else f"A是 \\({cols}\\times {rows}\\) 階的矩陣",
                 True if rng.random() < 0.6 or rows == cols else False),
                ("A是一個方陣" if square_claim else "A不是一個方陣", (rows == cols) == square_claim),
                (f"第 \\(\\left ( {{ {i},\\ {j} }} \\right )\\) 元是{claimed_entry}", claimed_entry == A[i - 1][j - 1]),
                (f"第 \\(\\left ( {{ {p},\\ {q} }} \\right )\\) 元是{claimed_other}", claimed_other == A[p - 1][q - 1]),
            ]
            # The second statement's truth follows the displayed order.
            second = claims[1][0]
            shown = (rows, cols) if f"{rows}\\times {cols}" in second else (cols, rows)
            claims[1] = (second, shown == (rows, cols))
        text = f"關於矩陣 \\(A={matrix_latex(A)[2:-2]}\\)，選出所有正確的選項。\n" + "\n".join(
            f"({index}) {claim}" for index, (claim, _truth) in enumerate(claims, 1)
        )
        if original:
            text = source["problem_text"]
        if not any(truth for _claim, truth in claims):
            claims[1] = (f"A是 \\({shape(A)[0]}\\times {shape(A)[1]}\\) 階的矩陣", True)
            text = f"關於矩陣 \\(A={matrix_latex(A)[2:-2]}\\)，選出所有正確的選項。\n" + "\n".join(
                f"({index}) {claim}" for index, (claim, _truth) in enumerate(claims, 1)
            )
        correct = [str(index) for index, (_claim, truth) in enumerate(claims, 1) if truth]
        choices = [{"label": str(index), "value": str(index), "text": claim} for index, (claim, _truth) in enumerate(claims, 1)]
        parts = [part("selection", "正確的選項", ",".join(correct), "multi_choice", choices=choices)]
        extra["claims"] = [truth for _claim, truth in claims]
        return text, parts, "正確的選項是 " + "、".join(f"({item})" for item in correct) + "。", extra, "order"

    if key in {"ex1", "pr2", "q1"}:
        if key == "ex1":
            rows, cols, symbol = 2, 3, "a"
            formula_tex = "2i-j"
            formula = lambda i, j: 2 * i - j
            name = "A"
        elif key == "pr2":
            rows, cols, symbol = 3, 2, "b"
            formula_tex = "i+j"
            formula = lambda i, j: i + j
            name = "B"
        else:
            rows, cols, symbol = 2, 2, "a"
            formula_tex = "i ^ { 2 } +j"
            formula = lambda i, j: i * i + j
            name = "A"
        if vary:
            kind = rng.choice(["linear", "square_i", "square_j", "product"])
            p, q, c = nz(rng, -3, 3), nz(rng, -3, 3), rng.randint(-3, 3)
            if kind == "linear":
                formula = lambda i, j, p=p, q=q, c=c: p * i + q * j + c
                formula_tex = f"{'' if p == 1 else ('-' if p == -1 else p)}i{'+' if q > 0 else '-'}{'' if abs(q) == 1 else abs(q)}j" + (f"{c:+d}" if c else "")
            elif kind == "square_i":
                formula = lambda i, j, p=p, q=q: p * i * i + q * j
                formula_tex = f"{'' if p == 1 else ('-' if p == -1 else p)}i^{{2}}{'+' if q > 0 else '-'}{'' if abs(q) == 1 else abs(q)}j"
            elif kind == "square_j":
                formula = lambda i, j, p=p, q=q: p * i + q * j * j
                formula_tex = f"{'' if p == 1 else ('-' if p == -1 else p)}i{'+' if q > 0 else '-'}{'' if abs(q) == 1 else abs(q)}j^{{2}}"
            else:
                formula = lambda i, j, p=p, c=c: p * i * j + c
                formula_tex = f"{'' if p == 1 else ('-' if p == -1 else p)}ij" + (f"{c:+d}" if c else "")
        values = [[formula(i, j) for j in range(1, cols + 1)] for i in range(1, rows + 1)]
        text = (
            rf"已知矩陣 \({name}=\left[ {symbol}_{{ ij }} \right]_{{ {rows}\times {cols} }}\)，"
            rf"且第 \(\left ( {{ i,\ j }} \right )\) 元 \({symbol}_{{ ij }}={formula_tex}\)，求{name}。"
        )
        if original:
            text = source["problem_text"]
        parts = matrix_parts(name, name, values)
        extra["matrix"] = values
        return text, parts, f"{name} = {nested_text(values)}。", extra, "formula"

    if key in {"ex2", "pr3", "q2"}:
        if key == "ex2":
            left = [["3", "b", "0"], ["a", "-4", "2"]]
            right = [["3", "-2", "0"], ["5", "c", "d"]]
            answers = {"a": 5, "b": -2, "c": -4, "d": 2}
        elif key == "pr3":
            left = [["2a+b", "c+d"], ["a-b", "c-d"]]
            right = [["4", "5"], ["-1", "1"]]
            answers = {"a": 1, "b": 2, "c": 3, "d": 2}
        else:
            left = [["a+b", "c"], ["d", "a-b"]]
            right = [["5", "2"], ["4", "1"]]
            answers = {"a": 3, "b": 2, "c": 2, "d": 4}
        if vary:
            answers = {name: rng.randint(-8, 8) for name in "abcd"}
            a, b, c, d = (answers[name] for name in "abcd")
            if key == "ex2":
                fixed = rng.randint(-6, 6)
                left = [[str(fixed), "b", str(rng.randint(-5, 5))], ["a", str(c), str(d)]]
                right = [[str(fixed), str(b), left[0][2]], [str(a), "c", "d"]]
            elif key == "pr3":
                p = nz(rng, 2, 3)
                left = [[f"{p}a+b" if p != 1 else "a+b", "c+d"], ["a-b", "c-d"]]
                right = [[str(p * a + b), str(c + d)], [str(a - b), str(c - d)]]
            else:
                left = [["a+b", "c"], ["d", "a-b"]]
                right = [[str(a + b), str(c)], [str(d), str(a - b)]]

        def show(rows):
            body = r" \\ ".join(" & ".join(row) for row in rows)
            return r"\(\left[ \begin{array}{" + "c" * len(rows[0]) + "}" + body + r"\end{array} \right]\)"

        text = f"已知 {show(left)}={show(right)}，求 \\(a,\\ b,\\ c,\\ d\\) 的值。"
        if original:
            text = source["problem_text"]
        parts = [number_part(name, f"{name} =", answers[name]) for name in "abcd"]
        extra["unknowns"] = answers
        note = "，".join(f"{name}={answers[name]}" for name in "abcd") + "。"
        return text, parts, note, extra, "equality"

    # ---------- Addition, subtraction and scalar multiples ----------
    if key in {"ex3", "pr4"}:
        A = [[3, -2, 1], [2, 5, 0]]
        B = [[4, 5, 2], [3, -1, 1]]
        if vary:
            A, B = rand_matrix(rng, 2, 3), rand_matrix(rng, 2, 3)
        result = add(A, B)
        expression = "A+B" if key == "ex3" else "B+A"
        text = f"已知矩陣 {named('A', A)}, {named('B', B)}，求 \\({expression}\\)。"
        if original:
            text = source["problem_text"]
        parts = matrix_parts(expression.replace("+", ""), expression, result)
        extra.update(A=A, B=B)
        return text, parts, f"{expression} = {nested_text(result)}。", extra, "addition"

    if key in {"ex4", "pr5"}:
        if key == "ex4":
            A, B = [[1, 2], [3, 4]], [[3, 4], [2, 1]]
        else:
            A, B = [[1, 2, 3], [4, 1, 2]], [[2, -3, 5], [3, 2, -1]]
        if vary:
            cols = 2 if key == "ex4" else 3
            A, B = rand_matrix(rng, 2, cols), rand_matrix(rng, 2, cols)
            if equal(A, B):
                B[0][0] += 1
        first, second = sub(A, B), sub(B, A)
        text = f"已知矩陣 {named('A', A)}, {named('B', B)}，求下列各矩陣。\n(1)\\(A-B\\)。 (2)\\(B-A\\)。"
        if original:
            text = source["problem_text"]
        parts = matrix_parts("AB_diff", "A-B", first, group_label="(1) A-B")
        parts += matrix_parts("BA_diff", "B-A", second, group_label="(2) B-A")
        return text, parts, f"(1) A-B = {nested_text(first)}。(2) B-A = {nested_text(second)}。", extra, "addition"

    if key in {"ex5", "pr6"}:
        if key == "ex5":
            A, B = [[1, 3], [4, 6]], [[2, 5], [3, 1]]
            X = sub(B, A)
            text = f"已知矩陣 {named('A', A)}, {named('B', B)} 滿足 \\(X+A=B\\)，求X。"
        else:
            A, B = [[1, 2], [3, 1], [4, 3]], [[2, 4], [3, 1], [1, 2]]
            X = add(A, B)
            text = f"已知 \\(X-{matrix_latex(A)}={matrix_latex(B)}\\)，求X。"
        if vary:
            rows, cols = (2, 2) if key == "ex5" else (3, 2)
            A, B = rand_matrix(rng, rows, cols), rand_matrix(rng, rows, cols)
            X = sub(B, A) if key == "ex5" else add(A, B)
            if key == "ex5":
                text = f"已知矩陣 {named('A', A)}, {named('B', B)} 滿足 \\(X+A=B\\)，求X。"
            else:
                text = f"已知 \\(X-{matrix_latex(A)}={matrix_latex(B)}\\)，求X。"
        if original:
            text = source["problem_text"]
        parts = matrix_parts("X", "X", X)
        return text, parts, f"X = {nested_text(X)}。", extra, "unknown"

    if key in {"ex6", "pr7", "q3"}:
        if key == "ex6":
            A, B = [[2, 0], [3, 1]], [[1, 3], [-2, -1]]
            specs = [("-2A", scale(-2, A)), ("3A-2B", sub(scale(3, A), scale(2, B)))]
        elif key == "pr7":
            A, B = [[2, 3, -1], [1, 0, 3]], [[0, 2, 5], [3, 1, -3]]
            specs = [("3A+2B", add(scale(3, A), scale(2, B))), ("2A-3B", sub(scale(2, A), scale(3, B)))]
        else:
            A, B = [[3, 2, 1], [4, 5, 0]], [[0, 1, 2], [-2, -1, 3]]
            specs = [("A+B", add(A, B)), ("2A-3B", sub(scale(2, A), scale(3, B)))]
        cols = shape(A)[1]
        if vary:
            A, B = rand_matrix(rng, 2, cols), rand_matrix(rng, 2, cols)
            if key == "ex6":
                p, q, s = nz(rng, -4, -1), nz(rng, 2, 4), nz(rng, 1, 3)
                specs = [(f"{p}A", scale(p, A)), (f"{q}A-{s}B", sub(scale(q, A), scale(s, B)))]
            elif key == "pr7":
                p, q, s, t = nz(rng, 2, 4), nz(rng, 1, 3), nz(rng, 1, 3), nz(rng, 2, 4)
                specs = [(f"{p}A+{q}B", add(scale(p, A), scale(q, B))), (f"{s}A-{t}B", sub(scale(s, A), scale(t, B)))]
            else:
                q, s = nz(rng, 2, 4), nz(rng, 1, 4)
                specs = [("A+B", add(A, B)), (f"{q}A-{s}B", sub(scale(q, A), scale(s, B)))]
        text = f"已知矩陣 {named('A', A)}, {named('B', B)}，求下列各矩陣。\n" + " ".join(
            f"({index})\\({label}\\)。" for index, (label, _value) in enumerate(specs, 1)
        )
        if original:
            text = source["problem_text"]
        parts = []
        for index, (label, value) in enumerate(specs, 1):
            parts += matrix_parts(f"p{index}", label, value, group_label=f"({index}) {label}")
        note = "；".join(f"({index}) {label} = {nested_text(value)}" for index, (label, value) in enumerate(specs, 1)) + "。"
        return text, parts, note, extra, "addition"

    if key in {"ex7", "pr8", "q4"}:
        if key == "ex7":
            A, B = [[0, 3], [3, 6]], [[2, 4], [6, 2]]
            X = scale(Fraction(1, 6), sub(scale(2, A), scale(3, B)))
            equation = r"3\left ( { 2X+B } \right )=2A"
            rows, cols = 2, 2
        elif key == "pr8":
            A, B = [[2, 1], [4, -1], [2, 3]], [[-1, 4], [1, -1], [2, 3]]
            X = scale(Fraction(1, 3), sub(scale(2, A), scale(5, B)))
            equation = r"2\left ( { A-X } \right )=X+5B"
            rows, cols = 3, 2
        else:
            A, B = [[1, -4], [-2, 0], [3, 2]], [[3, 0], [2, -4], [-1, 2]]
            X = scale(Fraction(1, 2), add(B, scale(3, A)))
            equation = "5X-A=B+2A+3X"
            rows, cols = 3, 2
        if vary and key == "pr8":
            X = rand_matrix(rng, rows, cols, -4, 4)
            # Construct each valid integer entry instead of rejecting whole matrices.
            legal_a = {x: [a for a in range(-5, 6) if (2 * a - 3 * x) % 5 == 0]
                       for x in range(-4, 5)}
            A = [[rng.choice(legal_a[x]) for x in row] for row in X]
            B = scale(Fraction(1, 5), sub(scale(2, A), scale(3, X)))
            X = [[Fraction(v) for v in row] for row in X]
        elif vary:
            while True:
                X = rand_matrix(rng, rows, cols, -4, 4)
                A = rand_matrix(rng, rows, cols, -5, 5)
                if key == "ex7":
                    # 6X + 3B = 2A -> B = (2A - 6X)/3
                    numerator = sub(scale(2, A), scale(6, X))
                    if all(Fraction(v) % 3 == 0 for row in numerator for v in row):
                        B = scale(Fraction(1, 3), numerator)
                        break
                else:
                    # 2X = B + 3A -> B = 2X - 3A
                    B = sub(scale(2, X), scale(3, A))
                    break
            X = [[Fraction(v) for v in row] for row in X]
        B = [[Fraction(v) for v in row] for row in B]
        if key == "ex7":
            check = scale(Fraction(1, 6), sub(scale(2, A), scale(3, B)))
        elif key == "pr8":
            check = scale(Fraction(1, 3), sub(scale(2, A), scale(5, B)))
        else:
            check = scale(Fraction(1, 2), add(B, scale(3, A)))
        if not equal(check, X):
            raise ValueError(f"{key} unknown matrix inconsistent")
        if key == "ex7" or key == "pr8":
            text = f"已知矩陣 {named('A', A)}, {named('B', B)} 滿足 \\({equation}\\)，求X。"
        else:
            text = f"已知矩陣 {named('A', A)}, {named('B', B)} 滿足 \\({equation}\\)，求X。"
        if original:
            text = source["problem_text"]
        parts = matrix_parts("X", "X", X)
        return text, parts, f"X = {nested_text(X)}。", extra, "unknown"

    return build_multiplication(key, seed, source, rng, original, vary, extra)


def build_multiplication(key, seed, source, rng, original, vary, extra):
    if key in {"ex8", "pr9", "ex9", "pr10"}:
        if key == "ex8":
            A = [[1, 0, -2], [3, -1, 3], [2, 1, 0]]
            B = [[3, 1], [2, 4], [-1, 3]]
        elif key == "pr9":
            A, B = [[3, 1], [-2, 2]], [[1, 2, 3], [4, 5, 6]]
        elif key == "ex9":
            A = [[1, 4], [2, 3], [3, 2]]
            B = [[1, 2, 3], [2, 0, -1]]
        else:
            A, B = [[1, 3], [2, 4]], [[4, 1], [3, 2]]
        if vary:
            dims = {"ex8": ((3, 3), (3, 2)), "pr9": ((2, 2), (2, 3)), "ex9": ((3, 2), (2, 3)), "pr10": ((2, 2), (2, 2))}[key]
            while True:
                A, B = rand_matrix(rng, *dims[0]), rand_matrix(rng, *dims[1])
                if key != "pr10" or not equal(mul(A, B), mul(B, A)):
                    break
        AB, BA = mul(A, B), mul(B, A)
        if key in {"ex8", "pr9"} and BA is not None:
            raise ValueError("BA must be undefined")
        if key == "ex9" and shape(AB) == shape(BA):
            raise ValueError("products must have different shapes")
        if key == "pr10" and (shape(AB) != shape(BA) or equal(AB, BA)):
            raise ValueError("products must have the same shape and differ")
        text = (
            f"給定矩陣 {named('A', A)}, {named('B', B)}。判斷下列各矩陣的乘積是否有意義；若有意義，求其乘積。\n"
            "(1) AB。 (2) BA。"
        )
        if original:
            text = source["problem_text"]
        parts = conditional_matrix("AB", "AB", AB, kind="product", dimensions=(len(A), len(B[0])), group_label="(1) AB")
        parts += conditional_matrix("BA", "BA", BA, kind="product", dimensions=(len(B), len(A[0])), group_label="(2) BA")
        extra.update(A=A, B=B, AB=AB, BA=BA)
        note = display_matrix("(1) AB", AB) + "；" + ("(2) BA：沒有意義" if BA is None else display_matrix("(2) BA", BA)) + "。"
        return text, parts, note, extra, "product"

    if key in {"ex10", "pr11"}:
        A = [[5, -2], [-1, 1]]
        B = [[-2, 2], [1, -1]]
        C = [[3, 4], [2, 1]]
        if vary:
            A, B, C = rand_matrix(rng, 2, 2), rand_matrix(rng, 2, 2), rand_matrix(rng, 2, 2)
        given = f"給定矩陣 {named('A', A)}, {named('B', B)}, {named('C', C)}。"
        parts = []
        notes = []
        if key == "ex10":
            pairs = [
                ("(1)", r"\left(AB\right)C", mul(mul(A, B), C), r"A\left(BC\right)", mul(A, mul(B, C))),
                ("(2)", r"A\left(B+C\right)", mul(A, add(B, C)), "AB+AC", add(mul(A, B), mul(A, C))),
            ]
            text = given + "\n(1)判斷 \\(\\left ( { AB } \\right )C\\) 與 \\(A\\left ( { BC } \\right )\\) 是否相等。\n(2)判斷 \\(A\\left ( { B+C } \\right )\\) 與 \\(AB+AC\\) 是否相等。"
        else:
            pairs = [("", "(A+B)C", mul(add(A, B), C), "AC+BC", add(mul(A, C), mul(B, C)))]
            text = given + "判斷 \\((A+B)C\\) 與 \\(AC+BC\\) 是否相等。"
        text += "\n請分別算出兩邊的矩陣，並判斷是否相等。"
        if original:
            text = source["problem_text"] + "\n請分別算出兩邊的矩陣，並判斷是否相等。"
        for index, (tag, left_name, left, right_name, right) in enumerate(pairs, 1):
            prefix = f"p{index}" if len(pairs) > 1 else "p"
            label_prefix = f"{tag} " if tag else ""
            parts += matrix_parts(f"{prefix}_left", left_name.replace("\\left", "").replace("\\right", ""), left,
                                  group_label=f"{label_prefix}{left_name.replace(chr(92) + 'left', '').replace(chr(92) + 'right', '')}")
            right_label = right_name.replace("\\left", "").replace("\\right", "")
            parts += matrix_parts(f"{prefix}_right", right_label, right, group_label=f"{label_prefix}{right_label}")
            parts.append(part(
                f"{prefix}_equal", f"{label_prefix}兩邊是否相等", "相等" if equal(left, right) else "不相等",
                "choice", choices=EQUAL_CHOICES, input_type="select", group_label=f"{label_prefix}判斷",
            ))
            notes.append(f"{label_prefix}{left_name} = {nested_text(left)}，{right_name} = {nested_text(right)}，兩邊{'相等' if equal(left, right) else '不相等'}")
        extra.update(A=A, B=B, C=C)
        return text, parts, "；".join(notes).replace("\\left", "").replace("\\right", "") + "。", extra, "laws"

    if key == "ex11":
        base_a, base_b = [[5, 7], [2, 3]], [[3, -7], [-2, 5]]
        r, s = 13, 6
        if vary:
            while True:
                base_a, base_b = rand_matrix(rng, 2, 2, -6, 6), rand_matrix(rng, 2, 2, -6, 6)
                r, s = nz(rng, 2, 12), nz(rng, 2, 9)
                if any(any(row) for row in base_a) and any(any(row) for row in base_b) and mul(base_a, base_b) is not None:
                    break
        A, B = scale(r, base_a), scale(s, base_b)
        AB = mul(A, B)
        text = (
            f"設矩陣 {named('A', A)}=r{matrix_latex(base_a)}, {named('B', B)}=s{matrix_latex(base_b)}。\n"
            "(1)求實數 \\(r,\\ s\\) 的值。 (2)求AB。"
        )
        if original:
            text = source["problem_text"]
        parts = [number_part("r", "(1) r =", r, group_label="(1) r、s"), number_part("s", "(1) s =", s, group_label="(1) r、s")]
        parts += matrix_parts("AB", "AB", AB, group_label="(2) AB")
        return text, parts, f"(1) r={r}，s={s}。(2) AB = {nested_text(AB)}。", extra, "product"

    if key == "pr12":
        A, B = [[14, 7], [35, 21]], [[33, -11], [-55, 22]]
        if vary:
            A = scale(nz(rng, 2, 9), rand_matrix(rng, 2, 2, -5, 5))
            B = scale(nz(rng, 2, 9), rand_matrix(rng, 2, 2, -5, 5))
        AB = mul(A, B)
        text = f"已知矩陣 {named('A', A)}, {named('B', B)}，求AB。"
        if original:
            text = source["problem_text"]
        return text, matrix_parts("AB", "AB", AB), f"AB = {nested_text(AB)}。", extra, "product"

    if key == "ex12":
        A = [[1, 1], [1, 1]]
        B, C = [[2, 1], [-1, -2]], [[3, -1], [-2, 0]]
        if vary:
            while True:
                A = [[rng.randint(-3, 3), 0], [0, 0]]
                k = nz(rng, -3, 3)
                A = [[k, k * nz(rng, 1, 2)], [k * nz(rng, -2, 2), 0]]
                A[1][1] = A[1][0] * (A[0][1] // A[0][0]) if A[0][0] and A[0][1] % A[0][0] == 0 else None
                if A[1][1] is None or not any(A[0]) or det2(A) != 0:
                    continue
                B = rand_matrix(rng, 2, 2)
                # Difference D with A D = 0: columns in the nullspace.
                null = [A[0][1], -A[0][0]]
                D = [[null[0] * nz(rng, -2, 2), null[0] * nz(rng, -2, 2)], [null[1] * 1, null[1] * 1]]
                u, v = nz(rng, -2, 2), nz(rng, -2, 2)
                D = [[null[0] * u, null[0] * v], [null[1] * u, null[1] * v]]
                C = sub(B, D)
                if not equal(B, C) and equal(mul(A, B), mul(A, C)):
                    break
        AB, AC = mul(A, B), mul(A, C)
        text = f"已知矩陣 {named('A', A)}, {named('B', B)}, {named('C', C)}，驗證 \\(AB=AC\\)。\n請分別算出 AB 與 AC。"
        if original:
            text = source["problem_text"] + "\n請分別算出 AB 與 AC。"
        parts = matrix_parts("AB", "AB", AB, group_label="AB") + matrix_parts("AC", "AC", AC, group_label="AC")
        return text, parts, f"AB = {nested_text(AB)}，AC = {nested_text(AC)}，所以 AB=AC。B 與 C {'相同' if equal(B, C) else '不相同'}。", extra, "laws"

    if key == "pr13":
        A, B = [[1, -2], [2, -4]], [[2, 4], [1, 2]]
        if vary:
            while True:
                p, q = nz(rng, -3, 3), nz(rng, -3, 3)
                m = nz(rng, -3, 3)
                A = [[p, q], [m * p, m * q]]
                u, v = nz(rng, -3, 3), nz(rng, -3, 3)
                B = [[-q * u, -q * v], [p * u, p * v]]
                if any(any(row) for row in A) and any(any(row) for row in B) and equal(mul(A, B), [[0, 0], [0, 0]]):
                    break
        AB = mul(A, B)
        text = f"已知矩陣 {named('A', A)}, {named('B', B)}，驗證 \\(AB=O\\)。\n請算出 AB。"
        if original:
            text = source["problem_text"] + "\n請算出 AB。"
        return text, matrix_parts("AB", "AB", AB), f"AB = {nested_text(AB)} = O。", extra, "laws"

    if key == "ex13":
        A = [[1, -1], [1, 1]]
        if vary:
            p = nz(rng, -2, 2)
            A = [[p, -p], [p, p]]
        fourth = power(A, 4)
        coefficient = fourth[0][0]
        if not equal(fourth, scale(coefficient, identity(2))):
            raise ValueError("A^4 must be a multiple of I")
        eighth, tenth = power(A, 8), power(A, 10)
        text = (
            f"設矩陣 {named('I', identity(2))}, {named('A', A)}。\n"
            "(1)將 \\(A ^ { 4 }\\) 以單位方陣I表示。 (2)求 \\(A ^ { 8 }\\) 與 \\(A ^ { 10 }\\)。"
        )
        if original:
            text = source["problem_text"]
        parts = [part("p1", "(1) A⁴ =", f"{plain(coefficient)}I", "identity_multiple",
                      identity_coefficient=plain(coefficient), input_type="text", group_label="(1) A⁴")]
        parts += matrix_parts("A8", "A⁸", eighth, group_label="(2) A⁸")
        parts += matrix_parts("A10", "A¹⁰", tenth, group_label="(2) A¹⁰")
        note = f"(1) A⁴ = {plain(coefficient)}I。(2) A⁸ = {nested_text(eighth)}，A¹⁰ = {nested_text(tenth)}。"
        return text, parts, note, extra, "power"

    if key == "pr14":
        A = [[-1, -1], [1, 0]]
        exponent = 100
        if vary:
            exponent = rng.choice([50, 80, 98, 101, 200, 301])
            if rng.random() < 0.5:
                A = [[0, 1], [-1, -1]]
        cube, high = power(A, 3), power(A, exponent)
        text = f"已知矩陣 {named('A', A)}，求 \\(A ^ {{ 3 }}\\) 與 \\(A ^ {{ {exponent} }}\\)。"
        if original:
            text = source["problem_text"]
        parts = matrix_parts("A3", "A³", cube, group_label="A³")
        parts += matrix_parts("Ahigh", f"A^{exponent}", high, group_label=f"A^{exponent}")
        return text, parts, f"A³ = {nested_text(cube)}，A^{exponent} = {nested_text(high)}。", extra, "power"

    if key == "ex14":
        A = [[1, 0], [0, -1]]
        B = [[1, 1], [-1, 0]]
        if vary:
            while True:
                if seed % 3 == 0:
                    A = [[rng.choice([-1, 1]), 0], [0, rng.choice([-1, 1])]]
                else:
                    A = rand_matrix(rng, 2, 2, -2, 2)
                B = rand_matrix(rng, 2, 2, -2, 2)
                if det2(A) != 0 and det2(B) != 0:
                    break
        I = identity(2)
        statements = [
            ("AB=BA", equal(mul(A, B), mul(B, A))),
            (r"\left ( { A+B } \right ) ^ { 2 } =A ^ { 2 } +2AB+B ^ { 2 }",
             equal(power(add(A, B), 2), add(add(power(A, 2), scale(2, mul(A, B))), power(B, 2)))),
            ("A ^ { 2 }=I", equal(power(A, 2), I)),
            ("B ^ { 3 }=I" if original or seed % 3 else "B ^ { 3 }=-I",
             equal(power(B, 3), I if original or seed % 3 else scale(-1, I))),
            ((r"\left ( { ABA } \right ) ^ { 3 } =-I" if original or seed % 2 == 0 else r"\left ( { ABA } \right ) ^ { 3 } =I"),
             equal(power(mul(mul(A, B), A), 3), scale(-1, I) if original or seed % 2 == 0 else I)),
        ]
        if not original and seed % 4 == 1:
            statements[2] = ("A ^ { 2 }=-I", equal(power(A, 2), scale(-1, I)))
        if not original and seed % 5 == 2:
            statements[0] = ("AB=-BA", equal(mul(A, B), scale(-1, mul(B, A))))
        if not original and seed % 3 == 1:
            statements[4] = (r"\left ( { BA } \right ) ^ { 2 } = B ^ { 2 } A ^ { 2 }",
                             equal(power(mul(B, A), 2), mul(power(B, 2), power(A, 2))))
        if not original and seed % 4 == 2:
            statements[1] = (r"\left ( { A+B } \right ) ^ { 2 } =A ^ { 2 } +AB+BA+B ^ { 2 }",
                             equal(power(add(A, B), 2), add(add(add(power(A, 2), mul(A, B)), mul(B, A)), power(B, 2))))
        if not any(truth for _statement, truth in statements):
            statements[2] = ("A ^ { 2 }=I", True) if equal(power(A, 2), I) else ("A ^ { 2 } \\ne I", True)
        if not original:
            rng.shuffle(statements)
        text = (
            f"設矩陣 {named('A', A)}, {named('B', B)}, {named('I', I)}，選出所有正確的選項。\n"
            + " ".join(f"({index})\\({statement}\\)" for index, (statement, _truth) in enumerate(statements, 1))
        )
        if original:
            text = source["problem_text"]
        correct = [str(index) for index, (_statement, truth) in enumerate(statements, 1) if truth]
        choices = [{"label": str(index), "value": str(index), "text": rf"\({statement}\)"} for index, (statement, _truth) in enumerate(statements, 1)]
        parts = [part("selection", "正確的選項", ",".join(correct), "multi_choice", choices=choices)]
        return text, parts, "正確的選項是 " + ("、".join(f"({item})" for item in correct) or "沒有") + "。", extra, "selection"

    if key == "pr15":
        A = [[1, -2], [3, -1]]
        B = [[2, 2], ["k", 4]]
        k = -3
        if vary:
            while True:
                A = rand_matrix(rng, 2, 2, -4, 4)
                if A[0][1] == A[1][0]:
                    continue
                top = [rng.randint(-4, 4), rng.randint(-4, 4)]
                bottom_right = rng.randint(-4, 4)
                # AB = BA iff off-diagonal relation determines k.
                # (AB)_{12} = a11 b12 + a12 b22 ; (BA)_{12} = b11 a12 + b12 a22
                # Solve using row relation if possible; compute k by requiring commutation.
                numerator = top[0] * A[1][0] + top[1] * A[0][0] - top[1] * A[1][1] - 0
                # Use direct search over integer k.
                found = []
                for candidate in range(-20, 21):
                    trial = [top, [candidate, bottom_right]]
                    if equal(mul(A, trial), mul(trial, A)):
                        found.append(candidate)
                if len(found) == 1:
                    k = found[0]
                    B = [top, ["k", bottom_right]]
                    break
        trial = [B[0], [k, B[1][1]]]
        if not equal(mul(A, trial), mul(trial, A)):
            raise ValueError("k must make A and B commute")
        body = r" \\ ".join(" & ".join(str(value) for value in row) for row in B)
        b_latex = r"\(B=\left[ \begin{array}{cc}" + body + r"\end{array} \right]\)"
        text = (
            f"已知矩陣 {named('A', A)}, {b_latex} 滿足 "
            r"\(\left ( { A+B } \right ) ^ { 2 } =A ^ { 2 } +2AB+B ^ { 2 }\)，求實數k的值。"
        )
        if original:
            text = source["problem_text"]
        return text, [number_part("k", "k =", k)], f"條件成立時 AB=BA，得 k={k}。", extra, "selection"

    return build_inverse_and_assessment(key, seed, source, rng, original, vary, extra)


def build_inverse_and_assessment(key, seed, source, rng, original, vary, extra):
    I = identity(2)
    if key == "pr16":
        A, B = [[1, -2], [-2, 5]], [[5, 2], [2, 1]]
        if vary:
            A = invertible(rng)
            B = inverse2(A)
            if rng.random() < 0.35:
                B = [[Fraction(v) for v in row] for row in B]
                B[rng.randrange(2)][rng.randrange(2)] += 1
        AB, BA = mul(A, B), mul(B, A)
        is_inverse = equal(AB, I) and equal(BA, I)
        if original:
            text = source["problem_text"] + "\n請分別算出 AB 與 BA。"
        else:
            text = f"判斷矩陣 {named('B', B)} 是否為 {named('A', A)} 的反方陣。\n請分別算出 AB 與 BA，並判斷 B 是否為 A 的反方陣。"
        parts = matrix_parts("AB", "AB", AB, group_label="AB") + matrix_parts("BA", "BA", BA, group_label="BA")
        parts.append(part(
            "inverse_judgment", "B 是否為 A 的反方陣", "是" if is_inverse else "否", "choice",
            choices=[{"label": "是", "value": "是", "text": "是"}, {"label": "否", "value": "否", "text": "否"}],
            input_type="select", group_label="判斷",
        ))
        verdict = "B 是 A 的反方陣" if is_inverse else "B 不是 A 的反方陣"
        return text, parts, f"AB = {nested_text(AB)}，BA = {nested_text(BA)}，{verdict}。", extra, "inverse"

    if key in {"ex15", "pr17"}:
        A = [[1, 1], [2, 3]] if key == "ex15" else [[1, 3], [2, 4]]
        if vary:
            A = invertible(rng)
        inverse = inverse2(A)
        text = f"求二階方陣 {named('A', A)} 的反方陣 \\(A ^ {{ -1 }}\\)。"
        if original:
            text = source["problem_text"]
        return text, matrix_parts("Ainv", "A⁻¹", inverse), f"A⁻¹ = {nested_text(inverse)}。", extra, "inverse"

    if key in {"ex16", "pr18"}:
        if key == "ex16":
            A, B = [[3, 2], [-2, 1]], [[6, 3], [4, 2]]
        else:
            A, B = [[3, 2], [4, 1]], [[2, 6], [1, 3]]
        if vary:
            A = invertible(rng, negative=key == "pr18")
            B = singular(rng)
            if rng.random() < 0.5:
                A, B = B, A
        text = (
            "判斷下列各二階方陣是否有反方陣；若有，求其反方陣。\n"
            f"(1)\\(A={matrix_latex(A)[2:-2]}\\)。 (2)\\(B={matrix_latex(B)[2:-2]}\\)。"
        )
        if original:
            text = source["problem_text"]
        parts = conditional_matrix("Ainv", "A 的反方陣", inverse2(A), kind="inverse", group_label="(1) A")
        parts += conditional_matrix("Binv", "B 的反方陣", inverse2(B), kind="inverse", group_label="(2) B")
        notes = []
        for name, value in (("A", A), ("B", B)):
            inv = inverse2(value)
            notes.append(f"{name}⁻¹ = {nested_text(inv)}" if inv else f"{name} 沒有反方陣")
        return text, parts, "；".join(notes) + "。", extra, "inverse"

    if key in {"ex17", "pr19"}:
        if key == "ex17":
            A, B = [[1, 2], [2, 3]], [[4], [3]]
        else:
            A, B = [[3, 1], [4, 2]], [[2], [6]]
        if vary:
            A = invertible(rng)
            B = [[rng.randint(-6, 6)], [rng.randint(-6, 6)]]
        inverse = inverse2(A)
        X = mul(inverse, B)
        text = (
            f"設矩陣 {named('A', A)}, {named('B', B)} 及 "
            r"\(X=\left[ \begin{array}{c} x \\ y \end{array} \right]\) 滿足 \(AX=B\)。" + "\n"
            "(1)求A的反方陣 \\(A ^ { -1 }\\)。 (2)求X。"
        )
        if original:
            text = source["problem_text"]
        parts = matrix_parts("Ainv", "A⁻¹", inverse, group_label="(1) A⁻¹")
        parts += matrix_parts("X", "X", X, group_label="(2) X")
        return text, parts, f"(1) A⁻¹ = {nested_text(inverse)}。(2) X = {nested_text(X)}。", extra, "equation"

    if key in {"tf1", "tf2", "tf3"}:
        if key == "tf1":
            k = 2
            M = [[1, 1], [3, 4]]
            claimed = [[2, 2], [3, 4]]
            if vary:
                k = nz(rng, -4, 4)
                if k == 1:
                    k = 3
                M = rand_matrix(rng, 2, 2, -5, 5)
                claimed = scale(k, M)
                if rng.random() < 0.6:
                    i, j = rng.randrange(2), rng.randrange(2)
                    claimed = [row[:] for row in claimed]
                    claimed[i][j] = M[i][j] if M[i][j] != claimed[i][j] else claimed[i][j] + 1
            truth = equal(scale(k, M), claimed)
            statement = f"矩陣 \\({k}{matrix_latex(M)[2:-2]}={matrix_latex(claimed)[2:-2]}\\)。"
        elif key == "tf2":
            D = [[2, 0], [0, 3]]
            claimed = [["2a", "2b"], ["3c", "3d"]]
            if vary:
                p, q = nz(rng, -4, 4), nz(rng, -4, 4)
                D = [[p, 0], [0, q]]
                mode = rng.choice(["rows", "columns", "swap"])
                if mode == "rows":
                    claimed = [[f"{p}a", f"{p}b"], [f"{q}c", f"{q}d"]]
                elif mode == "columns":
                    claimed = [[f"{p}a", f"{q}b"], [f"{p}c", f"{q}d"]]
                else:
                    claimed = [[f"{q}a", f"{q}b"], [f"{p}c", f"{p}d"]]
            def coefficient(value, variable):
                if value == 1:
                    return variable
                if value == -1:
                    return "-" + variable
                return f"{value}{variable}"
            claimed = [[coefficient(int(cell[:-1]) if cell[:-1] not in ("", "-") else (-1 if cell.startswith("-") else 1), cell[-1]) for cell in row] for row in claimed]
            # Left multiplication by diag(p, q) scales row 1 by p and row 2 by q.
            truth = claimed == [[coefficient(D[0][0], "a"), coefficient(D[0][0], "b")], [coefficient(D[1][1], "c"), coefficient(D[1][1], "d")]]
            def symbolic(rows):
                body = r" \\ ".join(" & ".join(row) for row in rows)
                return r"\left[ \begin{array}{cc}" + body + r"\end{array} \right]"
            statement = (
                f"矩陣 \\({matrix_latex(D)[2:-2]}{symbolic([['a', 'b'], ['c', 'd']])}={symbolic(claimed)}\\)。"
            )
        else:
            left = [[r"\cos\theta", r"\sin\theta"], [r"-\sin\theta", r"\cos\theta"]]
            if vary and rng.random() < 0.5:
                left = [[r"\cos\theta", r"-\sin\theta"], [r"\sin\theta", r"\cos\theta"]]
            original_inverse = [[r"\cos\theta", r"\sin\theta"], [r"-\sin\theta", r"\cos\theta"]]
            truth = left == original_inverse
            def symbolic(rows):
                body = r" \\ ".join(" & ".join(row) for row in rows)
                return r"\left[ \begin{array}{cc}" + body + r"\end{array} \right]"
            rotation_matrix = symbolic([[r'\cos\theta', r'-\sin\theta'], [r'\sin\theta', r'\cos\theta']])
            statement = (
                f"二階方陣 \\({rotation_matrix}\\) "
                f"的反方陣為 \\({symbolic(left)}\\)。"
            )
        text = "下列敘述對的打「○」，錯的打「×」。\n" + statement
        if original:
            text = source["problem_text"]
        answer = "○" if truth else "×"
        parts = [part("truth", "○ 或 ×", answer, "true_false", choices=TF_CHOICES)]
        return text, parts, f"敘述為{'正確' if truth else '錯誤'}，答案是 {answer}。", extra, "statement"

    if key == "q5":
        A = [[2, 1, 0], [1, 3, 4]]
        B = [[3, 0], [3, 1], [1, 2]]
        C = [[1, -1], [2, 0]]
        if vary:
            A = rand_matrix(rng, 2, 3)
            B = rand_matrix(rng, 3, 2)
            C = rand_matrix(rng, 2, 2)
        AB, CA, C2 = mul(A, B), mul(C, A), power(C, 2)
        text = (
            f"設矩陣 {named('A', A)}, {named('B', B)}, {named('C', C)}。\n"
            "(1) 求 \\(AB,\\ CA\\) 與 \\(C ^ { 2 }\\)。\n"
            "(2) 練習使用Excel求 \\(AB,\\ CA\\) 與 \\(C ^ { 2 }\\)。"
        )
        if original:
            text = source["problem_text"]
        text += "\n（第(2)小題是 Excel 操作練習，供參考，不另外計分。）"
        parts = matrix_parts("AB", "AB", AB, group_label="(1) AB")
        parts += matrix_parts("CA", "CA", CA, group_label="(1) CA")
        parts += matrix_parts("C2", "C²", C2, group_label="(1) C²")
        note = (
            f"(1) AB = {nested_text(AB)}，CA = {nested_text(CA)}，C² = {nested_text(C2)}。"
            "(2) 參考說明：可在 Excel 中輸入 A、B、C，使用矩陣乘法函數 MMULT 計算 AB、CA 與 C²，"
            "用來核對第(1)小題的三個矩陣。此操作不另外計分。"
        )
        extra["excel_reference_only"] = True
        return text, parts, note, extra, "product"

    if key == "q6":
        A = [[108, -107], [106, 105]]
        B = [[-108, 107], [-106, -102]]
        C = [[7, 4], [3, 2]]
        if vary:
            A = rand_matrix(rng, 2, 2, -120, 120)
            total = rand_matrix(rng, 2, 2, -4, 4)
            B = sub(total, A)
            C = rand_matrix(rng, 2, 2)
        result = add(mul(A, C), mul(B, C))
        if not equal(result, mul(add(A, B), C)):
            raise ValueError("right distributive law")
        text = f"已知矩陣 {named('A', A)}, {named('B', B)}, {named('C', C)}，求 \\(AC+BC\\)。"
        if original:
            text = source["problem_text"]
        return text, matrix_parts("R", "AC+BC", result), f"AC+BC = (A+B)C = {nested_text(result)}。", extra, "laws"

    if key == "q7":
        A = [[1, 1], [0, 1]]
        last = 10
        if vary:
            A = [[1, nz(rng, -3, 3)], [0, 1]]
            last = rng.choice([6, 8, 10, 12])
        second, third = power(A, 2), power(A, 3)
        total = power(A, 1)
        for exponent in range(2, last + 1):
            total = add(total, power(A, exponent))
        terms = "+".join(["A", "A ^ { 2 }"] + ([r"\cdots"] if last > 3 else []) + [f"A ^ {{ {last} }}"])
        text = (
            f"已知矩陣 {named('A', A)}，求下列各矩陣。\n"
            "(1) \\(A ^ { 2 } ,\\ A ^ { 3 }\\)。\n"
            f"(2) \\({terms}\\)。"
        )
        if original:
            text = source["problem_text"]
        parts = matrix_parts("A2", "A²", second, group_label="(1) A²")
        parts += matrix_parts("A3", "A³", third, group_label="(1) A³")
        parts += matrix_parts("S", f"A+A²+…+A^{last}", total, group_label=f"(2) A+A²+…+A^{last}")
        note = f"(1) A² = {nested_text(second)}，A³ = {nested_text(third)}。(2) A+A²+…+A^{last} = {nested_text(total)}。"
        return text, parts, note, extra, "power"

    if key == "q8":
        # [[a+p, q], [r, a+s]], determinant (a+p)(a+s) - q r.
        p, s, q, r = -2, 3, 3, 2
        roots = [-4, 3]
        if vary:
            while True:
                roots = sorted(rng.sample(range(-7, 8), 2))
                p = rng.randint(-4, 4)
                # (a+p)(a+s) - qr = (a-r1)(a-r2)
                s = -roots[0] - roots[1] - p
                product = roots[0] * roots[1]
                constant = p * s - product
                if constant == 0:
                    continue
                factors = [(u, constant // u) for u in range(-9, 10) if u and constant % u == 0 and abs(constant // u) <= 9]
                if not factors:
                    continue
                q, r = rng.choice(factors)
                break
        def entry(shift):
            if shift == 0:
                return "a"
            return f"a{'+' if shift > 0 else '-'}{abs(shift)}"
        shown = [[entry(p), str(q)], [str(r), entry(s)]]
        body = r" \\ ".join(" & ".join(row) for row in shown)
        text = f"已知矩陣 \\(\\left[ \\begin{{array}}{{cc}} {body}\\end{{array}} \\right]\\) 沒有反方陣，求a的值。"
        if original:
            text = source["problem_text"]
        for candidate in roots:
            matrix_value = [[candidate + p, q], [r, candidate + s]]
            if det2(matrix_value) != 0:
                raise ValueError("root must make the matrix singular")
        parts = [
            number_part("root1", "a 的一個值", roots[0], root_set=True, root_values=[str(v) for v in roots], group_label="a 的值（兩個都要寫，順序不限）"),
            number_part("root2", "a 的另一個值", roots[1], root_set=True, root_values=[str(v) for v in roots], group_label="a 的值（兩個都要寫，順序不限）"),
        ]
        return text, parts, f"a={roots[0]} 或 a={roots[1]}。", extra, "inverse"

    if key == "q9":
        A, B = [[3, 5], [1, 2]], [[2, -1], [-1, 1]]
        if vary:
            A = invertible(rng)
            B = rand_matrix(rng, 2, 2)
        X = mul(inverse2(A), B)
        text = f"已知二階方陣 {named('A', A)}, {named('B', B)} 滿足 \\(AX=B\\)，求X。"
        if original:
            text = source["problem_text"]
        return text, matrix_parts("X", "X", X), f"X = A⁻¹B = {nested_text(X)}。", extra, "equation"

    if key == "q10":
        AB, AC, BC = [[0, 2], [-5, 3]], [[1, 3], [0, 4]], [[1, 1], [3, 5]]
        if vary:
            while True:
                A = invertible(rng)
                B = rand_matrix(rng, 2, 2)
                C = rand_matrix(rng, 2, 2)
                BC = add(B, C)
                if det2(BC):
                    AB, AC = mul(A, B), mul(A, C)
                    break
        A = mul(add(AB, AC), inverse2(BC))
        if not equal(mul(A, BC), add(AB, AC)):
            raise ValueError("Q10 inconsistent")
        text = (
            "已知 \\(A,\\ B,\\ C\\) 皆為二階方陣，且 "
            f"{named('AB', AB)}, {named('AC', AC)}, {named('B+C', BC)}，\n求A。"
        )
        if original:
            text = source["problem_text"]
        return text, matrix_parts("A", "A", A), f"A = (AB+AC)(B+C)⁻¹ = {nested_text(A)}。", extra, "equation"

    if key == "q11":
        A, B = [[3, -1], [-1, 2]], [[4, -2], [-3, 5]]
        if vary:
            while True:
                A = rand_matrix(rng, 2, 2)
                if det2(sub(scale(2, A), scale(3, I))):
                    break
            B = rand_matrix(rng, 2, 2)
        coefficient = sub(scale(2, A), scale(3, I))
        X = mul(inverse2(coefficient), B)
        text = f"已知二階方陣 {named('A', A)}, {named('B', B)} 滿足 \\(2AX=B+3X\\)，求X。"
        if original:
            text = source["problem_text"]
        return text, matrix_parts("X", "X", X), f"由 (2A−3I)X=B，得 X = {nested_text(X)}。", extra, "equation"

    if key == "q12":
        A = [[1, 2], [2, 3]]
        if vary:
            while True:
                A = invertible(rng)
                trace = A[0][0] + A[1][1]
                determinant = det2(A)
                # A^2 - trace*A + det*I = 0, so A^-1 = (trace*I - A)/det? Use A(A - trace I) = -det I.
                if determinant and (A[0][1] or A[1][0] or A[0][0] != A[1][1]):
                    break
        trace = Fraction(A[0][0] + A[1][1])
        determinant = det2(A)
        first = sub(power(A, 2), scale(trace, A))
        # A^2 - trace A = -det I, inverse = (trace I - A) / det = -(A - trace I)/det
        a_coef = -1 / determinant
        b_coef = trace / determinant
        if not equal(first, scale(-determinant, I)):
            raise ValueError("Cayley-Hamilton")
        if not equal(add(scale(a_coef, A), scale(b_coef, I)), inverse2(A)):
            raise ValueError("inverse combination")
        if trace > 0:
            linear = "-" + ("" if trace == 1 else plain(trace)) + "A"
            linear_label = "−" + ("" if trace == 1 else plain(trace)) + "A"
        elif trace < 0:
            linear = "+" + ("" if trace == -1 else plain(-trace)) + "A"
            linear_label = "+" + ("" if trace == -1 else plain(-trace)) + "A"
        else:
            linear = linear_label = ""
        text = (
            f"設矩陣 {named('A', A)}, {named('I', I)}。\n"
            f"(1) 求 \\(A ^ {{ 2 }}{linear}\\)。\n"
            "(2) 已知 \\(A ^ { -1 }=aA+bI\\)，求實數 \\(a,\\ b\\) 的值。"
        )
        if original:
            text = source["problem_text"]
        parts = matrix_parts("p1", "A²" + linear_label, first, group_label=f"(1) A²{linear_label}")
        parts += [
            number_part("a", "(2) a =", a_coef, group_label="(2) a、b"),
            number_part("b", "(2) b =", b_coef, group_label="(2) a、b"),
        ]
        note = f"(1) A²{linear_label} = {nested_text(first)}。(2) a={plain(a_coef)}，b={plain(b_coef)}。"
        return text, parts, note, extra, "inverse"

    if key == "q13":
        A = [[1, 1], [1, 1]]
        if vary:
            t = nz(rng, -3, 3)
            A = [[t, t], [t, t]] if rng.random() < 0.5 else [[t, -t], [-t, t]]
        square = power(A, 2)
        r = Fraction(square[0][0], A[0][0])
        if not equal(square, scale(r, A)):
            raise ValueError("A^2 must be a multiple of A")
        cube = power(add(I, A), 3)
        # (I+A)^3 = I + 3A + 3A^2 + A^3 = I + (3 + 3r + r^2) A
        a_coef = 1
        b_coef = 3 + 3 * r + r * r
        if not equal(cube, add(scale(a_coef, I), scale(b_coef, A))):
            raise ValueError("expansion")
        text = (
            f"設矩陣 {named('A', A)}, {named('I', I)}。\n"
            "(1) 已知 \\(A ^ { 2 }=rA\\)，求實數r的值。\n"
            "(2) 已知 \\(\\left ( { I+A } \\right ) ^ { 3 } =aI+bA\\)，求實數 \\(a,\\ b\\) 的值。"
        )
        if original:
            text = source["problem_text"]
        parts = [
            number_part("r", "(1) r =", r, group_label="(1) r"),
            number_part("a", "(2) a =", a_coef, group_label="(2) a、b"),
            number_part("b", "(2) b =", b_coef, group_label="(2) a、b"),
        ]
        return text, parts, f"(1) r={plain(r)}。(2) a={plain(a_coef)}，b={plain(b_coef)}。", extra, "power"

    if key == "q14":
        u1, v1 = [[7], [3]], [[2], [1]]
        u2, v2 = [[9], [4]], [[1], [5]]
        factor = [[2, 1], [1, 5]]
        if vary:
            while True:
                columns = invertible(rng)
                A = invertible(rng)
                factor = invertible(rng)
                u1, u2 = [[columns[0][0]], [columns[1][0]]], [[columns[0][1]], [columns[1][1]]]
                v1, v2 = mul(A, u1), mul(A, u2)
                break
        inputs = [[u1[0][0], u2[0][0]], [u1[1][0], u2[1][0]]]
        outputs = [[v1[0][0], v2[0][0]], [v1[1][0], v2[1][0]]]
        A = mul(outputs, inverse2(inputs))
        unknown = mul(inverse2(factor), A)
        # Unknown matrix is [[a, c], [b, d]].
        a, c = unknown[0]
        b, d = unknown[1]
        text = (
            "(1) 已知二階方陣A滿足\n"
            f"\\(A{matrix_latex(u1)[2:-2]}={matrix_latex(v1)[2:-2]}\\) 且 \\(A{matrix_latex(u2)[2:-2]}={matrix_latex(v2)[2:-2]}\\)，求 \\(A\\)。\n"
            "(2) 承第一小題，已知 \\(A=" + matrix_latex(factor)[2:-2]
            + r"\left[\begin{array}{cc}a&c\\b&d\end{array}\right]\)，求 \(a,b,c,d\) 的值。"
        )
        if original:
            text = source["problem_text"]
        if not equal(mul(factor, unknown), A):
            raise ValueError("Q14 factorization")
        parts = matrix_parts("A", "A", A, group_label="(1) A")
        for name, value in (("a", a), ("b", b), ("c", c), ("d", d)):
            parts.append(number_part(name, f"(2) {name} =", value, group_label="(2) a、b、c、d"))
        note = (
            f"(1) A = {nested_text(A)}。(2) 未知矩陣 [[a,c],[b,d]] = {nested_text(unknown)}，"
            f"所以 a={plain(a)}，b={plain(b)}，c={plain(c)}，d={plain(d)}。"
        )
        return text, parts, note, extra, "equation"

    if key == "q15":
        A, B = [[-1, -3], [1, 2]], [[2, 3], [3, 5]]
        if vary:
            A = invertible(rng)
            X = rand_matrix(rng, 2, 2, 0, 9)
            B = mul(X, A)
        X = mul(B, inverse2(A))
        if not equal(mul(X, A), B):
            raise ValueError("Q15 must satisfy XA=B")
        text = (
            "甲須傳送一組 \\(4\\) 個數字的密碼abcd給乙。為了保密，甲事先跟乙約定：只會傳送兩個二階方陣A與B給乙，但這兩個方陣會滿足關係式\n"
            r"\(\left[ \begin{array}{cc} a & b \\ c & d \end{array} \right]A=B\)。" + "\n"
            f"今乙收到甲傳來 {named('A', A)} 與 {named('B', B)}，試求密碼abcd。"
        )
        if original:
            text = source["problem_text"]
        values = {"a": X[0][0], "b": X[0][1], "c": X[1][0], "d": X[1][1]}
        parts = [number_part(name, f"{name} =", value, group_label="密碼 abcd") for name, value in values.items()]
        note = (
            f"由 XA=B 兩邊右乘 A⁻¹，得 X = BA⁻¹ = {nested_text(X)}，"
            f"密碼 abcd 為 {plain(values['a'])}、{plain(values['b'])}、{plain(values['c'])}、{plain(values['d'])}。"
        )
        return text, parts, note, extra, "equation"

    raise ValueError(f"unknown Math4A unit 9 source: {key}")


def _display(parts):
    values = []
    seen_groups = set()
    for item in parts:
        if item.get("role") == "matrix_cell":
            if item["answer"] == "":
                continue  # Availability placeholders are never shown as an answer.
            group = item["matrix_group"]
            if group in seen_groups:
                continue
            seen_groups.add(group)
            cells = [cell for cell in parts if cell.get("matrix_group") == group and cell.get("role") == "matrix_cell"]
            rows = item["matrix_rows"]
            cols = item["matrix_cols"]
            grid = [[cells[i * cols + j]["answer"] for j in range(cols)] for i in range(rows)]
            values.append(f"{item.get('matrix_label', group)} = [" + "; ".join(", ".join(row) for row in grid) + "]")
            continue
        if item.get("role") == "status":
            if item.get("availability") == "unavailable":
                values.append(f"{item['label']}：{item['answer']}")
            continue
        label = str(item["label"]).rstrip()
        if label.endswith("="):
            values.append(f"{label} {item['answer']}")
        else:
            values.append(f"{label}：{item['answer']}")
    return "；".join(values)


HINT_FOR = {}


def hint_key(key):
    operation = OPERATIONS[key]
    if "selection" in operation:
        return "selection" if key == "ex14" else "order"
    if "entry_formula" in operation:
        return "formula"
    if "equality" in operation and "products" not in operation:
        return "equality"
    if key in {"tf1", "tf2", "tf3"}:
        return "statement"
    if key == "ex11":
        return "scalar_factor"
    if key == "pr16":
        return "verify_inverse"
    if key == "q8":
        return "singular_parameter"
    if key == "q12":
        return "inverse_combination"
    if key in {"q10", "q14"}:
        return "equation"
    if key == "pr15":
        return "selection"
    if key == "q6":
        return "product"
    if SKILLS[key] == ADD:
        return "unknown" if any(word in operation for word in ("unknown",)) else "addition"
    if any(word in operation for word in ("power",)):
        return "power"
    if any(word in operation for word in ("law", "factor", "zero_product", "equal_products")):
        return "laws"
    if SKILLS[key] == MULT:
        return "product"
    if any(word in operation for word in ("equation", "recover", "password", "column_actions")):
        return "equation"
    return "inverse"


def build(key, seed, *, reviewed_source):
    if key not in ORDER:
        raise ValueError("unknown Math4A unit 9 source")
    if reviewed_source.get("local_key", key) != key or reviewed_source.get("source_section") != "9.矩陣的運算":
        raise ValueError("Math4A unit 9 source identity changed")
    seed = 0 if seed is None else int(seed)
    if seed < 0:
        raise ValueError("seed must be nonnegative")
    if reviewed_source.get("images"):
        raise ValueError("Math4A unit 9 has no required question figure")
    text, parts, solution_note, extra, _hint = build_content(key, seed, reviewed_source)
    answer = {item["key"]: item["answer"] for item in parts}
    contract = {
        "answer_type": "multi_part",
        "parts": parts,
        "checker": "math4a_u09_source_contract",
        "checker_key": "math4a_u09_source_contract",
        "submission": "per_question",
    }
    if len(parts) == 1 and parts[0]["checker"] == "true_false":
        contract["answer_type"] = "single_choice"
        contract["choices"] = parts[0]["choices"]
    if len(parts) == 1 and parts[0]["checker"] == "multi_choice":
        contract["answer_type"] = "multi_choice"
        contract["choices"] = parts[0]["choices"]
    assessment = key in WORKSHEET
    hints = list(HINTS[hint_key(key)])
    question = {
        "candidate_source_key": key,
        "source_label": reviewed_source["source_label"],
        "skill_id": reviewed_source["skill_id"],
        "question_text": text,
        "answer": answer,
        "answer_contract": contract,
        "answer_type": contract["answer_type"],
        "presentation_mode": contract["answer_type"],
        "parameters": {"original": seed == 0, "seed": seed},
        "fixed_original": False,
        "original_retention_reason": None,
        "variation_available": True,
        "generator_mode": "generated",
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
        "figure_media": [],
        "source_section": reviewed_source["source_section"],
        "boundary_notes": dict(BOUNDARY_NOTES),
        "concept": OPERATIONS[key],
        "chapter_assessment": assessment,
        "question_layout": "general_high_multipart",
        "generation_details": extra,
        "matrix_input": "native_grid",
        "visual_spec": {"kind": "handwriting", "handwriting_allowed": True, "placement": "handwriting"},
    }
    if contract.get("choices"):
        question["choices"] = contract["choices"]
    if key == "q8":
        question["answer_instruction"] = "兩個 a 的值都要填寫，順序可以交換。"
    if key == "q5":
        question["reference_note"] = "第(2)小題為 Excel 操作練習，供參考，不另外計分。"
    return question
