"""Reviewed Math4A unit 8 systems of three linear equations, variants and answers."""
from __future__ import annotations

from base64 import b64encode
from fractions import Fraction
from hashlib import sha256
import random

from .algebra import (
    F, affine_text, classify, equation_latex, family_texts, latex_number, matrix_latex,
    plain, solution, system_latex,
)

ORDER = [
    "ex1", "pr1", "ex2", "pr2", "ex3", "pr3", "ex4", "pr4", "ex5", "pr5",
    "pr6", "ex6", "pr7", "ex7", "pr8", "ex8", "pr9", "ex9", "pr10", "ex10", "pr11",
    "tf1", "tf2", "tf3", "q1", "q2", "q3", "q4", "q5", "q6", "q7",
]
WORKSHEET = ORDER[21:]
FIGURE_ORIGINALS = {"ex5"}

ELIM = "gh_AdditionSubtractionEliminationMethod"
GAUSS = "gh_GaussianElimination"

OPERATIONS = {
    "ex1": "m4a_u08_elimination_unique_solution",
    "pr1": "m4a_u08_elimination_unique_solution",
    "ex2": "m4a_u08_elimination_no_solution",
    "pr2": "m4a_u08_elimination_no_solution",
    "ex3": "m4a_u08_elimination_infinite_solution_family",
    "pr3": "m4a_u08_elimination_infinite_solution_family",
    "ex4": "m4a_u08_quadratic_curve_through_three_points",
    "pr4": "m4a_u08_circle_through_three_points",
    "ex5": "m4a_u08_ice_cream_price_model",
    "pr5": "m4a_u08_fruit_price_model",
    "pr6": "m4a_u08_equations_and_augmented_matrix_conversion",
    "ex6": "m4a_u08_gaussian_unique_solution",
    "pr7": "m4a_u08_gaussian_unique_solution",
    "ex7": "m4a_u08_gaussian_no_solution",
    "pr8": "m4a_u08_gaussian_no_solution",
    "ex8": "m4a_u08_gaussian_infinite_solution_family",
    "pr9": "m4a_u08_gaussian_infinite_solution_family",
    "ex9": "m4a_u08_parameter_discussion_of_solution_cases",
    "pr10": "m4a_u08_parameter_for_infinitely_many_solutions",
    "ex10": "m4a_u08_vector_linear_combination_expression",
    "pr11": "m4a_u08_vector_linear_combination_coefficients",
    "tf1": "m4a_u08_assessment_triangular_system_unique_solution_statement",
    "tf2": "m4a_u08_assessment_two_equation_system_no_solution_statement",
    "tf3": "m4a_u08_assessment_row_swap_same_solution_statement",
    "q1": "m4a_u08_assessment_elimination_unique_none_and_infinite",
    "q2": "m4a_u08_assessment_cubic_curve_through_three_points",
    "q3": "m4a_u08_assessment_gaussian_unique_and_no_solution",
    "q4": "m4a_u08_assessment_parameter_for_no_solution",
    "q5": "m4a_u08_assessment_row_echelon_entries",
    "q6": "m4a_u08_assessment_two_parameters_for_infinite_solutions",
    "q7": "m4a_u08_assessment_production_line_days",
}

STAGES = {
    "ex1": "basic", "pr1": "basic", "ex2": "basic", "pr2": "basic", "ex3": "basic", "pr3": "basic",
    "ex4": "advanced", "pr4": "advanced", "ex5": "advanced", "pr5": "advanced",
    "pr6": "basic", "ex6": "basic", "pr7": "basic", "ex7": "basic", "pr8": "basic",
    "ex8": "basic", "pr9": "basic",
    "ex9": "advanced", "pr10": "advanced", "ex10": "advanced", "pr11": "advanced",
}
for _key in WORKSHEET:
    STAGES[_key] = "assessment"

SKILLS = {
    **{key: ELIM for key in ("ex1", "pr1", "ex2", "pr2", "ex3", "pr3", "ex4", "pr4", "ex5", "pr5", "tf1", "tf2", "q1", "q2", "q7")},
    **{key: GAUSS for key in ("pr6", "ex6", "pr7", "ex7", "pr8", "ex8", "pr9", "ex9", "pr10", "ex10", "pr11", "tf3", "q3", "q4", "q5", "q6")},
}

TF_CHOICES = [{"label": "○", "value": "○", "text": "○"}, {"label": "×", "value": "×", "text": "×"}]
STATUS_CHOICES = [
    {"label": "有解", "value": "有解", "text": "有解（請填寫 x、y、z）"},
    {"label": "無解", "value": "無解", "text": "無解"},
]

BOUNDARY_NOTES = {
    "types": "唯一解、無解與完整無窮解族分開。參數討論與參數反求分開。方程式轉矩陣與矩陣轉方程式在隨堂練習6 中分成兩個作答方向。二次函數、圓與三次曲線建模分開。",
    "family": "無窮多組解必須寫出 x、y、z 的完整參數式，並標明 t∈ℝ。接受同一條解直線的非零重新參數化，包括平移與更換自由變數。單一解點、錯誤座標或不完整的解族不接受。",
    "none": "無解可從選單選擇「無解」，也可在座標欄填寫「無解」。",
    "multipart": "基礎題1 的三小題與基礎題3 的兩小題全部評分。",
    "table": "隨堂練習6 使用原生作答表。增廣矩陣保留列、行索引與零係數，待答格不預填答案。",
    "figure": "例題5 使用教材價目圖，單球 30 元、雙球 50 元、三球 60 元。圖放在可手寫的題幹層。變題維持相同價格。",
    "q5": "進階題5 的第二列為 y+z=a，最後一列為 z=b。",
    "assessment": "章末依教材順序為觀念澄清1–3，再接基礎題1–4 與進階題5–7，共 10 題。章末不計總分，也不計入技能掌握。重出只更換目前這一題。",
}

HINTS = {
    "elimination": [
        "先把三個方程式編號，觀察哪一個未知數的係數適合用加減消去。",
        "用兩個方程式消去同一個未知數，得到只含兩個未知數的方程式；再消去另一個未知數。",
        "若最後得到 0 等於非零數，表示無解；若得到 0=0，令一個未知數為參數 t，寫出 x、y、z，並註明 t∈ℝ。",
    ],
    "gaussian": [
        "把聯立方程式的係數與常數項依序寫成增廣矩陣。",
        "利用列運算，把主對角線下方的元素化成 0，得到列階梯形。",
        "由最後一列判斷：出現 0 等於非零數時無解；整列為 0 時有無窮多組解，需以參數寫出全部的 x、y、z。",
    ],
    "model": [
        "依題目要求設定未知數，並確認每個未知數代表的量。",
        "把題目給的每一個條件各寫成一個方程式。",
        "用加減消去法解出聯立方程式，再依題目所問寫出結果。",
    ],
    "conversion": [
        "增廣矩陣的每一列對應一個方程式，前三行依序是 x、y、z 的係數，第四行是常數項。",
        "方程式中沒有出現的未知數，在矩陣的對應位置仍要填入係數。",
        "由矩陣寫回方程式時，依各行的係數乘上對應未知數，第四行放在等號右邊。",
    ],
    "parameter": [
        "把含參數的聯立方程式寫成增廣矩陣，進行列運算。",
        "觀察化簡後最後一列，判斷參數使該列成為矛盾式或 0=0 的條件。",
        "依題目要求寫出參數值或各種情形；若有無窮多組解，需寫出完整的參數式。",
    ],
    "vector": [
        "設目標向量等於三個已知向量分別乘上係數後相加。",
        "依三個分量分別列出方程式，得到三元一次聯立方程式。",
        "解出三個係數，再依題目要求寫出係數或線性組合。",
    ],
    "statement": [
        "先看敘述所描述的聯立方程式或增廣矩陣。",
        "利用消去或列運算判斷解的情形，或比較兩個矩陣是否只差列的順序。",
        "把判斷結果與敘述比較，決定敘述是正確或錯誤。",
    ],
    "echelon": [
        "比較原增廣矩陣與列運算後的矩陣，確認第一列沒有改變。",
        "用列運算消去第二列與第三列中第一行的元素。",
        "繼續消去第三列第二行的元素，並把主元化成 1，再讀出指定位置的數。",
    ],
}


def rng_for(key, seed):
    return random.Random(f"math4a-u08:{key}:{int(seed)}")


def nonzero(rng, low=-5, high=5):
    value = 0
    while value == 0:
        value = rng.randint(low, high)
    return value


def part(key, label, answer, checker, **extra):
    return {"key": key, "label": label, "answer": str(answer), "checker": checker, "scored": True, **extra}


def number_part(key, label, value, **extra):
    return part(key, label, plain(value), "number", **extra)


def solution_parts(prefix, label, rows):
    kind, data = solution(rows)
    system = [[plain(v) for v in row] for row in rows]
    group = prefix or "solution"
    status_answer = "無解" if kind == "none" else "有解"
    parts = [part(
        f"{prefix}status", f"{label}解的情形", status_answer, "choice",
        choices=STATUS_CHOICES, input_type="select", solution_group=group,
        solution_kind=kind, system=system, role="status", optional_when_solved=True,
    )]
    if kind == "unique":
        answers = [plain(v) for v in data]
    elif kind == "infinite":
        answers = family_texts(*data)
    else:
        answers = ["", "", ""]
    for name, answer in zip("xyz", answers):
        shown = answer
        if kind == "infinite":
            shown = answer
        parts.append(part(
            f"{prefix}{name}", f"{label}{name} =", shown if kind != "none" else "無解", "coordinate",
            solution_group=group, solution_kind=kind, system=system, role="coordinate",
            coordinate=name, parametric=kind == "infinite",
            answer_format_example=(f"{name} = 常數 + 係數×t，t∈ℝ" if kind == "infinite" else f"{name} 的值"),
        ))
    return parts


def solution_text(rows):
    kind, data = solution(rows)
    if kind == "none":
        return "無解"
    if kind == "unique":
        return "，".join(f"{name}={plain(value)}" for name, value in zip("xyz", data))
    texts = family_texts(*data)
    return "，".join(f"{name}={value}" for name, value in zip("xyz", texts)) + "，t∈ℝ（無窮多組解）"


def solve_prompt(rows, method):
    return f"利用{method}解三元一次聯立方程式 {system_latex(rows)}。"


def independent_rows(rng, solution_point, zeros=None):
    zeros = zeros or {}
    while True:
        rows = []
        for index in range(3):
            coefficients = [rng.randint(-5, 5) for _ in range(3)]
            for column in zeros.get(index, ()):
                coefficients[column] = 0
            if all(value == 0 for value in coefficients):
                coefficients[index] = 1
            rhs = sum(F(c) * F(v) for c, v in zip(coefficients, solution_point))
            rows.append(coefficients + [rhs])
        if classify(rows) == "unique":
            return rows


def dependent_rows(rng, kind, zeros=None):
    """Build a system whose third row depends on the first two."""
    zeros = zeros or {}
    while True:
        point = [rng.randint(-4, 4) for _ in range(3)]
        direction = [nonzero(rng, -3, 3), nonzero(rng, -3, 3), 1]
        first = [rng.randint(-4, 4) for _ in range(3)]
        second = [rng.randint(-4, 4) for _ in range(3)]
        for index, coefficients in enumerate((first, second)):
            for column in zeros.get(index, ()):
                coefficients[column] = 0
        if kind == "infinite":
            if sum(a * b for a, b in zip(first, direction)) != 0 or sum(a * b for a, b in zip(second, direction)) != 0:
                continue
        rows2 = [first, second]
        from .algebra import rank
        if rank(rows2) != 2:
            continue
        p, q = nonzero(rng, -2, 2), nonzero(rng, -2, 2)
        third = [p * a + q * b for a, b in zip(first, second)]
        for column in zeros.get(2, ()):
            if third[column] != 0:
                break
        else:
            rhs1 = sum(F(a) * b for a, b in zip(first, point))
            rhs2 = sum(F(a) * b for a, b in zip(second, point))
            rhs3 = p * rhs1 + q * rhs2
            if kind == "none":
                rhs3 += nonzero(rng, 1, 4)
            rows = [first + [rhs1], second + [rhs2], third + [rhs3]]
            if classify(rows) != kind:
                continue
            if kind == "infinite" and solution(rows)[0] != "infinite":
                continue
            if all(all(F(v).denominator == 1 for v in row) for row in rows):
                return [[int(v) for v in row] for row in rows]


def infinite_rows(rng, direction=None):
    while True:
        direction = direction or [nonzero(rng, -3, 3), nonzero(rng, -3, 3), nonzero(rng, -3, 3)]
        point = [rng.randint(-4, 4) for _ in range(3)]
        candidates = []
        for _ in range(2):
            while True:
                row = [rng.randint(-4, 4) for _ in range(3)]
                if sum(a * b for a, b in zip(row, direction)) == 0 and any(row):
                    candidates.append(row)
                    break
        from .algebra import rank
        if rank(candidates) != 2:
            continue
        p, q = nonzero(rng, -2, 2), nonzero(rng, -2, 2)
        third = [p * a + q * b for a, b in zip(candidates[0], candidates[1])]
        rows = []
        for coefficients in (*candidates, third):
            rows.append(coefficients + [sum(F(a) * b for a, b in zip(coefficients, point))])
        if classify(rows) == "infinite" and solution(rows)[0] == "infinite":
            return [[int(v) for v in row] for row in rows]


def original_systems():
    return {
        "ex1": [[5, 3, 2, 19], [3, 3, 1, 13], [2, 2, 1, 10]],
        "pr1": [[1, 1, 1, 3], [2, 3, 4, 10], [3, 2, -1, -1]],
        "ex2": [[1, -1, 2, 3], [3, -2, 5, 6], [2, -5, 7, 10]],
        "pr2": [[1, 1, 1, 3], [2, 7, 3, 4], [3, -2, 2, 1]],
        "ex3": [[1, -1, 2, 3], [3, -2, 5, 6], [2, -5, 7, 15]],
        "pr3": [[1, 2, -1, 5], [1, -4, 1, -7], [3, 3, -2, 9]],
        "ex6": [[1, 1, 1, 1], [3, -1, 0, 0], [0, 2, -3, 0]],
        "pr7": [[3, 8, 5, 3], [1, 2, 1, 1], [1, 1, 2, 3]],
        "ex7": [[1, 1, 1, 2], [1, 2, 1, 3], [2, 5, 2, 5]],
        "pr8": [[1, -2, 1, 3], [3, -1, 2, 1], [7, -4, 5, 4]],
        "ex8": [[1, 1, -2, 1], [2, 3, -6, 5], [3, 4, -8, 6]],
        "pr9": [[1, -1, 1, 1], [2, -1, -1, 2], [4, -3, 1, 4]],
        "q1a": [[1, 2, 2, 11], [2, -3, 4, 8], [4, 3, -1, 7]],
        "q1b": [[1, 1, 2, 2], [2, -2, -1, 1], [4, 0, 3, 4]],
        "q1c": [[1, 2, 2, 2], [2, 1, 2, -2], [3, 3, 4, 0]],
        "q3a": [[1, -2, 3, 5], [2, -3, 5, 9], [3, -1, 3, 8]],
        "q3b": [[1, 2, 1, 8], [1, -3, -3, 1], [3, 1, -1, 2]],
    }


ORIGINALS = original_systems()

ZERO_PATTERNS = {
    "ex6": {1: (2,), 2: (0,)},
    "q1b": {2: (1,)},
}


def variant_system(key, seed, kind):
    rng = rng_for(key, seed)
    zeros = ZERO_PATTERNS.get(key)
    if kind == "unique":
        point = [rng.randint(-5, 6) for _ in range(3)]
        if key == "ex6":
            point = [Fraction(rng.randint(1, 5), rng.choice([2, 3, 6])), Fraction(rng.randint(1, 5), 2), Fraction(rng.randint(1, 5), 3)]
        return independent_rows(rng, point, zeros)
    if kind == "none":
        return dependent_rows(rng, "none", zeros)
    return infinite_rows(rng)


def display_system_solution(rows, method, label=""):
    return solution_parts("", label, rows), f"利用{method}，得到{solution_text(rows)}。"


def curve_question(points, powers, names, intro):
    rows = []
    for x, y in points:
        rows.append([F(x) ** power for power in powers] + [F(y)])
    kind, values = solution(rows)
    if kind != "unique":
        raise ValueError("curve interpolation must have a unique solution")
    parts = [number_part(name, f"{name} =", value) for name, value in zip(names, values)]
    point_text = "，".join(rf"\(\left({x},\ {y}\right)\)" for x, y in points)
    text = intro.replace("{points}", point_text)
    answer = "，".join(f"{name}={plain(value)}" for name, value in zip(names, values))
    return text, parts, f"將三點代入，列出三元一次聯立方程式並求解，得 {answer}。", rows


def vector_latex(name, values):
    return rf"\(\vec{{{name}}}=\left({', '.join(plain(v) for v in values)}\right)\)"


def build_content(key, seed, source):
    original = seed == 0
    rng = rng_for(key, seed)
    method = "高斯消去法" if SKILLS[key] == GAUSS else "加減消去法"
    extra = {}

    if key in {"ex1", "pr1", "ex6", "pr7"}:
        rows = ORIGINALS[key] if original else variant_system(key, seed, "unique")
        parts, solution_note = display_system_solution(rows, method)
        return solve_prompt(rows, method), parts, solution_note, extra, {"elimination": "elimination", "gaussian": "gaussian"}[("gaussian" if method.startswith("高斯") else "elimination")]
    if key in {"ex2", "pr2", "ex7", "pr8"}:
        rows = ORIGINALS[key] if original else variant_system(key, seed, "none")
        parts, solution_note = display_system_solution(rows, method)
        return solve_prompt(rows, method), parts, solution_note, extra, "gaussian" if method.startswith("高斯") else "elimination"
    if key in {"ex3", "pr3", "ex8", "pr9"}:
        rows = ORIGINALS[key] if original else variant_system(key, seed, "infinite")
        parts, solution_note = display_system_solution(rows, method)
        text = solve_prompt(rows, method) + "若有無窮多組解，請寫出 x、y、z 的完整參數式，並註明參數為實數。"
        return text, parts, solution_note, extra, "gaussian" if method.startswith("高斯") else "elimination"

    if key in {"q1", "q3"}:
        labels = ["q1a", "q1b", "q1c"] if key == "q1" else ["q3a", "q3b"]
        kinds = ["unique", "none", "infinite"] if key == "q1" else ["unique", "none"]
        parts, texts, notes = [], [], []
        systems = []
        for index, (label, kind) in enumerate(zip(labels, kinds), 1):
            rows = ORIGINALS[label] if original else variant_system(f"{key}{index}", seed, kind)
            systems.append(rows)
            texts.append(f"({index}){system_latex(rows)}")
            parts.extend(solution_parts(f"p{index}_", f"({index}) ", rows))
            notes.append(f"({index}) {solution_text(rows)}")
        text = f"利用{method}解下列各聯立方程式。\n" + "\n".join(texts)
        if "infinite" in kinds:
            text += "\n若有無窮多組解，請寫出 x、y、z 的完整參數式，並註明參數為實數。"
        extra["systems"] = systems
        return text, parts, "；".join(notes) + "。", extra, "gaussian" if key == "q3" else "elimination"

    if key == "ex4":
        points = [(1, 5), (2, 3), (3, 7)] if original else None
        if points is None:
            xs = sorted(rng.sample(range(-3, 5), 3))
            coefficients = [nonzero(rng, -3, 3), rng.randint(-4, 4), rng.randint(-5, 5)]
            points = [(x, coefficients[0] * x * x + coefficients[1] * x + coefficients[2]) for x in xs]
        text, parts, note, rows = curve_question(
            points, (2, 1, 0), "abc",
            r"已知二次函數 \(y=ax^{2}+bx+c\) 的圖形通過 {points} 三點，求 \(a,\ b,\ c\) 的值。",
        )
        return text, parts, note, extra, "model"
    if key == "q2":
        points = [(-1, 4), (2, 16), (3, 36)]
        if not original:
            while True:
                xs = sorted(rng.sample(range(-3, 5), 3))
                coefficients = [nonzero(rng, -3, 3), rng.randint(-4, 4), rng.randint(-5, 6)]
                points = [(x, coefficients[0] * x ** 3 + coefficients[1] * x + coefficients[2]) for x in xs]
                if classify([[x ** 3, x, 1, y] for x, y in points]) == "unique":
                    break
        text, parts, note, rows = curve_question(
            points, (3, 1, 0), "abc",
            r"已知方程式 \(y=ax^{3}+bx+c\) 的圖形通過 {points} 三點，求 \(a,\ b,\ c\) 的值。",
        )
        return text, parts, note, extra, "model"
    if key == "pr4":
        points = [(1, 1), (1, -1), (-2, 1)]
        if not original:
            while True:
                points = [(rng.randint(-4, 4), rng.randint(-4, 4)) for _ in range(3)]
                rows = [[x, y, 1, -(x * x + y * y)] for x, y in points]
                if len(set(points)) == 3 and classify(rows) == "unique":
                    break
        point_text = "，".join(rf"\(\left({x},\ {y}\right)\)" for x, y in points)
        text = rf"已知圓 \(x^{{2}}+y^{{2}}+dx+ey+f=0\) 通過 {point_text} 三點，求 \(d,\ e,\ f\) 的值。"
        # The circle equation has x and y terms with coefficients d and e, and constant f.
        rows = [[x, y, 1, -(x * x + y * y)] for x, y in points]
        kind, values = solution(rows)
        parts = [number_part(name, f"{name} =", value) for name, value in zip("def", values)]
        note = "將三點代入圓方程式，得 " + "，".join(f"{name}={plain(value)}" for name, value in zip("def", values)) + "。"
        return text, parts, note, extra, "model"

    if key == "ex5":
        x, y, z = 19, 12, 19
        if not original:
            while True:
                x, y, z = rng.randint(5, 35), rng.randint(5, 35), rng.randint(5, 35)
                if (x, y, z) != (19, 12, 19):
                    break
        people = x + y + z
        balls = x + 2 * y + 3 * z
        income = 30 * x + 50 * y + 60 * z
        text = (
            rf"百貨公司促銷冰淇淋，限量 \({balls}\) 球，賣完為止。每人限購一支（單球、雙球或三球），價格如右圖所示。"
            rf"已知 \({balls}\) 球全部售完，購買的民眾有 \({people}\) 人，總收入為 \({income}\) 元。"
            "試問購買單球、雙球與三球冰淇淋的民眾各有多少人？"
        )
        if original:
            text = source["problem_text"]
        parts = [
            number_part("single", "單球人數", x),
            number_part("double", "雙球人數", y),
            number_part("triple", "三球人數", z),
        ]
        note = f"設單球、雙球、三球的人數為 x、y、z。由 x+y+z={people}、x+2y+3z={balls}、30x+50y+60z={income}，得 x={x}，y={y}，z={z}。"
        extra["prices"] = [30, 50, 60]
        return text, parts, note, extra, "model"

    if key == "pr5":
        money, apple, guava = 116, 20, 12
        if not original:
            guava = rng.randint(5, 20)
            apple = guava + rng.randint(2, 15)
            money = 4 * apple + 3 * guava
        shortage = 5 * apple + 2 * guava - money
        remainder = money - (2 * apple + 4 * guava)
        text = (
            rf"小偉到水果攤買水果。已知他帶的錢恰可以買 \(4\) 個蘋果及 \(3\) 個芭樂；若他想買 \(5\) 個蘋果及 \(2\) 個芭樂，則還不夠 \({shortage}\) 元；"
            rf"若想買 \(2\) 個蘋果及 \(4\) 個芭樂，則還剩下 \({remainder}\) 元。試問他帶了多少錢？又蘋果、芭樂 \(1\) 顆各多少元？"
        )
        if original:
            text = source["problem_text"]
        if shortage <= 0 or remainder <= 0:
            raise ValueError("fruit variant must keep the shortage and remainder positive")
        parts = [number_part("money", "帶的錢（元）", money), number_part("apple", "蘋果單價（元）", apple), number_part("guava", "芭樂單價（元）", guava)]
        return text, parts, f"帶了 {money} 元，蘋果每個 {apple} 元，芭樂每個 {guava} 元。", extra, "model"

    if key == "pr6":
        first = [[3, -2, 1, 2], [5, 2, -1, 6], [1, 0, 1, 4]]
        second = [[1, -2, 5, 7], [2, 1, 0, 4], [0, 3, -1, -6]]
        if not original:
            first = [[nonzero(rng), nonzero(rng), nonzero(rng), rng.randint(-8, 8)],
                     [nonzero(rng), nonzero(rng), nonzero(rng), rng.randint(-8, 8)],
                     [nonzero(rng), 0, nonzero(rng), rng.randint(-8, 8)]]
            second = [[nonzero(rng), nonzero(rng), nonzero(rng), rng.randint(-8, 8)],
                      [nonzero(rng), nonzero(rng), 0, rng.randint(-8, 8)],
                      [0, nonzero(rng), nonzero(rng), rng.randint(-8, 8)]]
        text = "寫出下列空格中的聯立方程式與增廣矩陣。"
        parts = []
        rows_display = []
        blanks = []
        for r in range(3):
            row_cells = [f"(1) 第{r + 1}列", rf"\({equation_latex(first[r])}\)"]
            for c in range(4):
                field = f"m1_r{r + 1}c{c + 1}"
                row_cells.append("")
                blanks.append({
                    "row": r, "col": c + 2, "field_key": field,
                    "label": f"(1) 第{r + 1}列第{c + 1}行", "input_type": "text",
                })
                parts.append(part(field, f"(1) 增廣矩陣第{r + 1}列第{c + 1}行", plain(first[r][c]), "matrix_cell",
                                  matrix_row=r + 1, matrix_column=c + 1))
            rows_display.append(row_cells)
        for r in range(3):
            field = f"eq2_r{r + 1}"
            row_cells = [f"(2) 第{r + 1}列", ""] + [plain(value) for value in second[r]]
            blanks.append({
                "row": r + 3, "col": 1, "field_key": field,
                "label": f"(2) 第{r + 1}列的方程式", "input_type": "text", "wide": True,
            })
            parts.append(part(field, f"(2) 第{r + 1}列的方程式", equation_latex(second[r]).replace(r"\frac", r"\frac"),
                              "equation", equation=[plain(v) for v in second[r]], matrix_row=r + 1))
            rows_display.append(row_cells)
        headers = ["題號", "聯立方程式", "第1行（x 的係數）", "第2行（y 的係數）", "第3行（z 的係數）", "第4行（常數項）"]
        extra["table_data"] = {
            "type": "table_fill",
            "headers": headers,
            "rows": rows_display,
            "visible_table": rows_display,
            "blank_cells": blanks,
            "answer_order": [item["key"] for item in parts],
            "row_index_meaning": "列",
            "column_index_meaning": "行",
        }
        matrix_answer = "；".join("[" + ", ".join(plain(v) for v in row) + "]" for row in first)
        equations_answer = "；".join(equation_latex(row) for row in second)
        note = f"(1) 增廣矩陣為 {matrix_answer}。(2) 聯立方程式為 {equations_answer}。"
        extra["conversion"] = {"equations_to_matrix": first, "matrix_to_equations": second}
        return text, parts, note, extra, "conversion"

    if key == "ex9":
        # Last row becomes dependent when the constant equals the critical value.
        base = [[1, 2, 1, 3], [2, 5, -2, 5], [1, 4, -7, 1]]
        critical = 1
        if not original:
            shift = rng.randint(-4, 5)
            if shift == 1:
                shift = 2
            base = [row[:] for row in base]
            base[2][3] = shift
            critical = shift
        # The dependent combination fixes the critical constant from the first two rows.
        if not original:
            base[0][3] = rng.randint(-4, 6)
            base[1][3] = rng.randint(-4, 6)
        # Third coefficient row equals -3 times the first row plus twice the second row.
        base[2][3] = -3 * base[0][3] + 2 * base[1][3]
        critical = base[2][3]
            # Keep consistency at critical by adjusting? Changing only last constant changes critical value directly.
        rows_at = [row[:] for row in base]
        kind, data = solution(rows_at)
        if kind != "infinite":
            raise ValueError("parameter example must be infinite at the critical value")
        family = family_texts(*data)
        shown = [row[:] for row in base]
        equations = system_latex(shown).replace(f"={latex_number(critical)}" + r"\end{array}", "=a" + r"\end{array}")
        # Replace only the last constant.
        body = r" \\ ".join(equation_latex(row) for row in shown[:2])
        last = equation_latex(shown[2])
        last = last.rsplit("=", 1)[0] + "=a"
        equations = r"\(\left\{\begin{array}{l}" + body + r" \\ " + last + r"\end{array}\right.\)"
        text = f"試就實數a的值，討論聯立方程式 {equations} 解的情形。（恰有一組解、無解或無限多組解）"
        if original:
            text = source["problem_text"]
        system = [[plain(v) for v in row] for row in rows_at]
        parts = [
            part("critical", "有無窮多組解時，a =", plain(critical), "parameter_condition",
                 condition_value=plain(critical), parameter_name="a"),
            part("other", "其他 a 的解的情形", f"a≠{plain(critical)} 時無解", "case_text",
                 condition_value=plain(critical), parameter_name="a"),
        ]
        for name, value in zip("xyz", family):
            parts.append(part(
                f"inf_{name}", f"有無窮多組解時，{name} =", value, "coordinate",
                solution_group="ex9_family", solution_kind="infinite", system=system,
                role="coordinate", coordinate=name, parametric=True,
                answer_format_example=f"{name} = 常數 + 係數×t，t∈ℝ",
            ))
        note = (
            f"當 a≠{plain(critical)} 時，聯立方程式無解；當 a={plain(critical)} 時，有無窮多組解："
            + "，".join(f"{name}={value}" for name, value in zip("xyz", family)) + "，t∈ℝ。"
        )
        extra["critical"] = plain(critical)
        return text, parts, note, extra, "parameter"

    if key == "pr10":
        rows = [[1, 1, 1, 7], [1, 2, 3, 4], [1, 3, 5, 1]]
        critical = 1
        if not original:
            rows = [row[:] for row in rows]
            rows[0][3] = rng.randint(-3, 9)
            rows[1][3] = rng.randint(-3, 9)
            # Third coefficient row is twice the second row minus the first row.
            rows[2][3] = 2 * rows[1][3] - rows[0][3]
            critical = rows[2][3]
        if classify(rows) != "infinite":
            raise ValueError("practice parameter must give infinitely many solutions")
        body = r" \\ ".join(equation_latex(row) for row in rows[:2])
        last = equation_latex(rows[2]).rsplit("=", 1)[0] + "=a"
        equations = r"\(\left\{\begin{array}{l}" + body + r" \\ " + last + r"\end{array}\right.\)"
        text = f"已知聯立方程式 {equations} 有無窮多組解，求實數a的值。"
        if original:
            text = source["problem_text"]
        parts = [number_part("a", "a =", critical)]
        return text, parts, f"第三列與前兩列相容時 a={plain(critical)}。", extra, "parameter"

    if key == "q4":
        rows = [[2, -1, 4, 5], [3, 2, 1, 4], [5, 1, 5, 3]]
        k = 5
        if not original:
            while True:
                rows = [[rng.randint(-4, 4) for _ in range(4)] for _ in range(2)]
                p, q = nonzero(rng, -2, 2), nonzero(rng, -2, 2)
                third = [p * rows[0][j] + q * rows[1][j] for j in range(3)]
                k = third[2]
                rhs = p * rows[0][3] + q * rows[1][3] + nonzero(rng, 1, 5)
                candidate = rows + [third + [rhs]]
                from .algebra import rank
                if rank([row[:3] for row in rows]) == 2 and classify(candidate) == "none" and (k != 5 or rhs != 3):
                    rows = candidate
                    break
        k = rows[2][2]
        if classify(rows) != "none":
            raise ValueError("parameter question must have no solution at the requested k")
        body = r" \\ ".join(equation_latex(row) for row in rows[:2])
        last_left = equation_latex(rows[2]).rsplit("=", 1)[0]
        last_left = last_left.replace(f"{'+' if k > 0 else ''}{'' if abs(k) == 1 else abs(k)}{'+' if False else ''}", "")
        coefficient = "" if k == 1 else ("-" if k == -1 else latex_number(k))
        sign = "+" if k > 0 else ""
        prefix = equation_latex([rows[2][0], rows[2][1], 0, rows[2][3]]).split("=")[0]
        if prefix == "0":
            prefix = ""
        parameter_term = "kz" if not prefix or k < 0 and False else "+kz"
        if not prefix:
            parameter_term = "kz"
        equations = r"\(\left\{\begin{array}{l}" + body + r" \\ " + prefix + parameter_term + "=" + latex_number(rows[2][3]) + r"\end{array}\right.\)"
        text = f"已知聯立方程式 {equations} 無解，求k的值。"
        if original:
            text = source["problem_text"]
        return text, [number_part("k", "k =", k)], f"係數矩陣的秩小於增廣矩陣的秩時無解，得 k={k}。", extra, "parameter"

    if key == "q6":
        a, b = -1, 9
        rows = [[1, -1, -2, 3], [1, 1, 1, 1], [5, 1, -1, 9]]
        if not original:
            p, q = nonzero(rng, -3, 3), nonzero(rng, -3, 3)
            while p * rows[0][0] + q * rows[1][0] != 5 or p * rows[0][1] + q * rows[1][1] != 1:
                p, q = nonzero(rng, -3, 3), nonzero(rng, -3, 3)
                if (p, q) == (2, 3):
                    continue
            # Solve for multipliers that reproduce 5x + y.
            # first two rows: x - y and x + y, so p + q = 5 and -p + q = 1.
            p, q = 2, 3
            rows = [row[:] for row in rows]
            rows[0][3] = rng.randint(-5, 6)
            rows[1][3] = rng.randint(-5, 6)
            rows[2] = [5, 1, p * rows[0][2] + q * rows[1][2], p * rows[0][3] + q * rows[1][3]]
            a, b = rows[2][2], rows[2][3]
        if classify(rows) != "infinite":
            raise ValueError("two-parameter question must have infinitely many solutions")
        body = r" \\ ".join(equation_latex(row) for row in rows[:2])
        equations = r"\(\left\{\begin{array}{l}" + body + r" \\ 5x+y+az=b\end{array}\right.\)"
        text = f"已知聯立方程式 {equations} 有無窮多組解，求實數 \\(a,\\ b\\) 的值。"
        if original:
            text = source["problem_text"]
        parts = [number_part("a", "a =", a), number_part("b", "b =", b)]
        return text, parts, f"第三式為前兩式的線性組合時，a={a}，b={b}。", extra, "parameter"

    if key == "q5":
        original_matrix = [[1, -3, -2, -4], [2, 1, 3, 6], [3, -2, 5, 6]]
        if not original:
            while True:
                original_matrix = [[rng.randint(-4, 4) for _ in range(4)] for _ in range(3)]
                original_matrix[0][0] = 1
                if classify(original_matrix) == "unique":
                    second = [original_matrix[1][j] - original_matrix[1][0] * original_matrix[0][j] for j in range(4)]
                    if second[1] != 0 and second[2] == second[1]:
                        break
        # Row reduce to the displayed echelon form with leading entries 1.
        r1 = [F(v) for v in original_matrix[0]]
        r2 = [F(original_matrix[1][j]) - F(original_matrix[1][0]) * r1[j] for j in range(4)]
        r3 = [F(original_matrix[2][j]) - F(original_matrix[2][0]) * r1[j] for j in range(4)]
        if r1[0] != 1 or r2[1] == 0:
            raise ValueError("echelon pivot unavailable")
        r2 = [v / r2[1] for v in r2]
        r3 = [r3[j] - r3[1] * r2[j] for j in range(4)]
        if r3[2] == 0:
            raise ValueError("echelon pivot unavailable")
        r3 = [v / r3[2] for v in r3]
        a, b = r2[3], r3[3]
        target = [r1, r2, r3]
        if [v for v in r2[:3]] != [0, 1, r2[2]] or r3[:3] != [0, 0, 1]:
            raise ValueError("unexpected echelon form")
        shown_target = matrix_latex([[plain(v) for v in r1], [0, 1, plain(r2[2]), 0], [0, 0, 1, 0]])
        shown_target = shown_target.replace(
            " & ".join([latex_number(0), latex_number(1), latex_number(r2[2]), latex_number(0)]),
            " & ".join([latex_number(0), latex_number(1), latex_number(r2[2]), "a"]),
        )
        shown_target = shown_target.replace(
            " & ".join([latex_number(0), latex_number(0), latex_number(1), latex_number(0)]) + r"\end{array}",
            " & ".join([latex_number(0), latex_number(0), latex_number(1), "b"]) + r"\end{array}",
        )
        text = f"已知增廣矩陣 {matrix_latex(original_matrix)} 經過列運算後，得 {shown_target}，求 \\(a,\\ b\\) 的值。"
        if original:
            text = source["problem_text"]
        parts = [number_part("a", "a =", a), number_part("b", "b =", b)]
        extra["echelon"] = [[plain(v) for v in row] for row in target]
        return text, parts, f"第二列對應 y+{plain(r2[2])}z=a，最後一列對應 z=b，得 a={plain(a)}，b={plain(b)}。", extra, "echelon"

    if key in {"ex10", "pr11"}:
        if key == "ex10":
            vectors = {"a": [2, 4, -2], "b": [-1, 1, 2], "c": [3, -3, 6], "d": [1, 2, 3]}
            coefficients = [Fraction(1, 2), Fraction(1), Fraction(1, 3)]
        else:
            vectors = {"a": [1, 1, 2], "b": [-1, 2, 1], "c": [1, 1, -3], "d": [0, 4, 1]}
            coefficients = [Fraction(11, 15), Fraction(4, 3), Fraction(3, 5)]
        if not original:
            while True:
                columns = [[rng.randint(-4, 4) for _ in range(3)] for _ in range(3)]
                matrix = [[columns[j][i] for j in range(3)] for i in range(3)]
                from .algebra import det3
                if det3([[F(v) for v in row] for row in matrix]) == 0:
                    continue
                coefficients = [Fraction(rng.randint(-4, 5), rng.choice([1, 2, 3])) for _ in range(3)]
                target = [sum(coefficients[j] * columns[j][i] for j in range(3)) for i in range(3)]
                vectors = {"a": columns[0], "b": columns[1], "c": columns[2], "d": target}
                break
        rows = [[vectors[name][i] for name in "abc"] + [vectors["d"][i]] for i in range(3)]
        kind, solved = solution(rows)
        if kind != "unique" or tuple(solved) != tuple(coefficients):
            # Use independently solved coefficients if construction differs.
            if kind != "unique":
                raise ValueError("linear combination must be unique")
            coefficients = list(solved)
        if key == "ex10":
            text = (
                f"將向量 {vector_latex('d', vectors['d'])} 表成 {vector_latex('a', vectors['a'])}，"
                f"{vector_latex('b', vectors['b'])} 與 {vector_latex('c', vectors['c'])} 的線性組合。"
            )
            labels = [r"\(\vec{a}\) 的係數", r"\(\vec{b}\) 的係數", r"\(\vec{c}\) 的係數"]
        else:
            text = (
                f"已知向量 {vector_latex('a', vectors['a'])}，{vector_latex('b', vectors['b'])}，"
                f"{vector_latex('c', vectors['c'])} 與 {vector_latex('d', vectors['d'])}，"
                r"求滿足 \(\vec{d}=x\vec{a}+y\vec{b}+z\vec{c}\) 的 \(x,\ y,\ z\) 值。"
            )
            labels = ["x =", "y =", "z ="]
        if original:
            text = source["problem_text"]
        parts = [number_part(name, label, value) for name, label, value in zip("xyz", labels, coefficients)]
        combination = "+".join(
            ("" if value == 1 else ("-" if value == -1 else latex_number(value))) + rf"\vec{{{name}}}"
            for name, value in zip("abc", coefficients)
        )
        note = "解係數的聯立方程式，得 " + "，".join(f"{name}={plain(value)}" for name, value in zip("xyz", coefficients))
        note += rf"。線性組合為 \(\vec{{d}}={combination}\)。"
        extra["combination"] = [plain(v) for v in coefficients]
        return text, parts, note, extra, "vector"

    if key in {"tf1", "tf2", "tf3"}:
        if key == "tf1":
            rows = [[1, 2, 3, 1], [0, 4, 5, 3], [0, 0, 1, 3]]
            if not original:
                rows = [[1, rng.randint(-3, 3), rng.randint(-3, 3), rng.randint(-4, 4)],
                        [0, nonzero(rng), rng.randint(-3, 3), rng.randint(-4, 4)],
                        [0, 0, nonzero(rng), rng.randint(-4, 4)]]
            truth = classify(rows) == "unique"
            claim = "恰有一組解"
            statement = f"聯立方程式 {system_latex(rows)} {claim}。"
            answer = "○" if truth else "×"
        elif key == "tf2":
            rows = [[1, 1, 1, 1], [0, 1, 1, 2]]
            if not original:
                rows = [[1, rng.randint(-3, 3), rng.randint(-3, 3), rng.randint(-4, 4)],
                        [0, nonzero(rng), rng.randint(-3, 3), rng.randint(-4, 4)]]
            truth = classify(rows) == "none"
            statement = f"聯立方程式 {system_latex(rows)} 無解。"
            answer = "○" if truth else "×"
        else:
            first = [[1, -2, 1, 0], [3, 2, -1, 4], [1, 1, 2, 9]]
            second = [first[0], first[2], first[1]]
            if not original:
                first = [[rng.randint(-4, 4) for _ in range(4)] for _ in range(3)]
                second = [first[0], first[2], first[1]]
                if seed % 2 == 0:
                    second = [row[:] for row in first]
                    second[2] = [value + (1 if index == 3 else 0) for index, value in enumerate(second[2])]
            same = sorted(tuple(row) for row in first) == sorted(tuple(row) for row in second)
            # Equal row sets give the same equations; a changed constant can still share solutions only if equivalent.
            if same:
                answer = "○"
            else:
                answer = "○" if solution(first) == solution(second) and classify(first) == classify(second) else "×"
            statement = f"增廣矩陣 {matrix_latex(first)} 與 {matrix_latex(second)} 所對應的聯立方程式的解相同。"
        text = "下列敘述對的打「○」，錯的打「×」。\n" + statement
        if original:
            text = source["problem_text"]
        parts = [part("truth", "○ 或 ×", answer, "true_false", choices=TF_CHOICES)]
        return text, parts, f"敘述為{'正確' if answer == '○' else '錯誤'}，答案是 {answer}。", extra, "statement"

    if key == "q7":
        total, all_days, bc_days, a_days, c_days = 12000, 6, 15, 5, 30
        rates = (1200, 600, 200)
        days = 20
        if not original:
            while True:
                rates = (rng.choice([400, 600, 800, 1000, 1200, 1500]), rng.choice([200, 300, 400, 500, 600]), rng.choice([100, 150, 200, 250, 300]))
                a_rate, b_rate, c_rate = rates
                days = rng.choice([10, 12, 15, 16, 20, 24, 30])
                total = b_rate * days
                if total % (a_rate + b_rate + c_rate) or total % (b_rate + c_rate):
                    continue
                all_days = total // (a_rate + b_rate + c_rate)
                bc_days = total // (b_rate + c_rate)
                a_days = rng.choice([2, 3, 4, 5, 6])
                remaining = total - a_rate * a_days
                if remaining <= 0 or remaining % c_rate:
                    continue
                c_days = remaining // c_rate
                if min(all_days, bc_days, c_days, days) <= 0:
                    continue
                if (rates, days) == ((1200, 600, 200), 20):
                    continue
                break
        text = (
            rf"某手機公司有甲、乙、丙三條生產線，且計畫生產 \({total}\) 支手機。若甲、乙、丙三條生產線同時啟用，則需 \({all_days}\) 天完成生產；"
            rf"若只啟用乙、丙二條生產線，則需 \({bc_days}\) 天完成生產；若啟用甲生產線 \({a_days}\) 天後停止，則剩下的量需再啟用丙生產線 \({c_days}\) 天，才能完成生產。"
            rf"試問若只啟用乙生產線，則需多少天才能生產 \({total}\) 支手機。"
        )
        if original:
            text = source["problem_text"]
        check_total = rates[1] * days
        if check_total != total or min(*rates, days, all_days, bc_days, c_days) <= 0:
            raise ValueError("production quantities must be positive integers")
        parts = [number_part("days", "天數", days)]
        extra["rates"] = list(rates)
        extra["days"] = [all_days, bc_days, a_days, c_days, days]
        note = f"甲、乙、丙每天產量為 {rates[0]}、{rates[1]}、{rates[2]} 支，只啟用乙生產線需要 {days} 天。"
        return text, parts, note, extra, "model"

    raise ValueError(f"unknown Math4A unit 8 source: {key}")


def _display(parts):
    values = []
    for item in parts:
        if item.get("role") == "status" and item.get("solution_kind") != "none":
            continue
        if item.get("role") == "coordinate" and item.get("solution_kind") == "none":
            continue
        answer = item["answer"]
        if item.get("parametric"):
            answer = f"{answer}，t∈ℝ"
        label = item["label"]
        values.append(answer if label in {"○ 或 ×"} else f"{label}：{answer}")
    return "；".join(values)


def build(key, seed, *, reviewed_source, figure_loader):
    if key not in ORDER:
        raise ValueError("unknown Math4A unit 8 source")
    if reviewed_source.get("local_key", key) != key or reviewed_source.get("source_section") != "8.三元一次聯立方程式":
        raise ValueError("Math4A unit 8 source identity changed")
    seed = 0 if seed is None else int(seed)
    if seed < 0:
        raise ValueError("seed must be nonnegative")
    text, parts, solution_note, extra, hint_key = build_content(key, seed, reviewed_source)
    media = []
    for index, image in enumerate(reviewed_source.get("images") or [], 1):
        raw = figure_loader(image["file"], image["sha256"])
        if sha256(raw).hexdigest() != image["sha256"]:
            raise ValueError("Math4A unit 8 figure hash changed")
        media.append({
            "url": "data:image/png;base64," + b64encode(raw).decode("ascii"),
            "alt": "冰淇淋價目圖：單球 30 元、雙球 50 元、三球 60 元",
            "origin": "reviewed_source",
            "sha256": image["sha256"],
        })
    if media and key not in FIGURE_ORIGINALS:
        raise ValueError("Math4A unit 8 figure attached to an unexpected source")
    if key in FIGURE_ORIGINALS and len(media) != 1:
        raise ValueError("Math4A unit 8 reviewed figure missing")
    answer = {item["key"]: item["answer"] for item in parts}
    contract = {
        "answer_type": "multi_part",
        "parts": parts,
        "checker": "math4a_u08_source_contract",
        "checker_key": "math4a_u08_source_contract",
        "submission": "per_question",
    }
    if len(parts) == 1 and parts[0]["checker"] == "true_false":
        contract["answer_type"] = "single_choice"
        contract["choices"] = parts[0]["choices"]
    if key == "pr6":
        contract["answer_type"] = "table_fill"
        contract["ui_contract"] = {"response_mode": "table_fill", "inline_table_inputs": True}
    assessment = key in WORKSHEET
    hints = list(HINTS[hint_key])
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
        "figure_media": media,
        "source_section": reviewed_source["source_section"],
        "boundary_notes": dict(BOUNDARY_NOTES),
        "concept": OPERATIONS[key],
        "chapter_assessment": assessment,
        "question_layout": "general_high_multipart",
        "generation_details": extra,
    }
    if any(item.get("parametric") for item in parts):
        question["answer_instruction"] = "無窮多組解請寫出 x、y、z 的完整參數式，參數 t∈ℝ。無解可在選單選擇「無解」。"
    for item in parts:
        if item.get("choices") and item["checker"] in {"choice", "true_false"}:
            item["input_type"] = "select"
    if contract.get("choices"):
        question["choices"] = contract["choices"]
    if "table_data" in extra:
        question["table_data"] = extra["table_data"]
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
