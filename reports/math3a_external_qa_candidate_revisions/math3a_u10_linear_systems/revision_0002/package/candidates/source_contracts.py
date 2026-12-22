"""Source identities, original wording, and isolated Unit 10 generators."""
from __future__ import annotations

import re
from fractions import Fraction

from . import domain as dm

SOURCE_SHA256 = "2f0db9eeacabf357d285995cddf1672d97954c93a4e60afb0e66fa8bc71b9143"
FIGURE_FILE = "2101710-1.png"
FIGURE_SHA256 = "97841e622df1a65ebd23456382da533c5d42dd7902d5710f3b28c0e2624160f8"

ORDER = (
    "ex1", "pr1", "ex2", "pr2", "ex3", "pr3", "ex4", "pr4",
    "ex5", "pr5", "ex6", "pr6", "ex7", "pr7", "ex8", "pr8",
    "ex9", "pr9", "ex10", "pr10",
    "tf1", "tf2", "tf3", "tf4", "tf5",
    "q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8", "q9", "q10",
)

LABELS = {
    "ex1": "例題1", "pr1": "隨堂練習1", "ex2": "例題2", "pr2": "隨堂練習2",
    "ex3": "例題3", "pr3": "隨堂練習3", "ex4": "例題4", "pr4": "隨堂練習4",
    "ex5": "例題5", "pr5": "隨堂練習5", "ex6": "例題6", "pr6": "隨堂練習6",
    "ex7": "例題7", "pr7": "隨堂練習7", "ex8": "例題8", "pr8": "隨堂練習8",
    "ex9": "例題9", "pr9": "隨堂練習9", "ex10": "例題10", "pr10": "隨堂練習10",
    "tf1": "10習題 觀念澄清1", "tf2": "10習題 觀念澄清2", "tf3": "10習題 觀念澄清3",
    "tf4": "10習題 觀念澄清4", "tf5": "10習題 觀念澄清5",
    "q1": "10習題 基礎題1", "q2": "10習題 基礎題2", "q3": "10習題 基礎題3",
    "q4": "10習題 基礎題4", "q5": "10習題 基礎題5", "q6": "10習題 基礎題6",
    "q7": "10習題 基礎題7", "q8": "10習題 進階題8", "q9": "10習題 進階題9",
    "q10": "10習題 進階題10",
}

SOURCE_IDS = {
    "ex1": 2101696, "pr1": 2101698, "ex2": 2101697, "pr2": 2101699,
    "ex3": 2101705, "pr3": 2101709, "ex4": 2101706, "pr4": 2101710,
    "ex5": 2101707, "pr5": 2101711, "ex6": 2101708, "pr6": 2101712,
    "ex7": 2101721, "pr7": 2101725, "ex8": 2101722, "pr8": 2101726,
    "ex9": 2101723, "pr9": 2101727, "ex10": 2101724, "pr10": 2101728,
    "tf1": 2101700, "tf2": 2101701, "tf3": 2101713, "tf4": 2101714, "tf5": 2101715,
    "q1": 2101702, "q2": 2101729, "q3": 2101716, "q4": 2101730, "q5": 2101703,
    "q6": 2101717, "q7": 2101718, "q8": 2101719, "q9": 2101720, "q10": 2101704,
}

SOURCE_TYPES = {
    **{f"ex{i}": "textbook_example" for i in range(1, 11)},
    **{f"pr{i}": "in_class_practice" for i in range(1, 11)},
    **{f"tf{i}": "chapter_exercise" for i in range(1, 6)},
    **{f"q{i}": "basic_exercise" for i in range(1, 8)},
    **{f"q{i}": "advanced_exercise" for i in range(8, 11)},
}

LINKED = {
    "pr1": "例題1", "pr2": "例題2", "pr3": "例題3", "pr4": "例題4", "pr5": "例題5",
    "pr6": "例題6", "pr7": "例題7", "pr8": "例題8", "pr9": "例題9", "pr10": "例題10",
}

ELIM = "gh_EliminationMethod"
CRAMER = "gh_CramersRule"
AREA = "gh_AreaAndDeterminants"
GEOM = "gh_GeometricMeaningOfLinearEquations"
PROP = "gh_PropertiesOfSecondOrderDeterminants"

OWNERS = {
    "ex1": ELIM, "pr1": ELIM, "ex2": ELIM, "pr2": ELIM, "q1": ELIM, "q10": ELIM,
    "ex3": CRAMER, "pr3": CRAMER, "ex4": CRAMER, "pr4": CRAMER, "tf1": CRAMER, "q2": CRAMER, "q8": CRAMER,
    "ex5": AREA, "pr5": AREA, "ex6": AREA, "pr6": AREA, "tf5": AREA, "q3": AREA, "q9": AREA,
    "ex7": GEOM, "pr7": GEOM, "ex8": GEOM, "pr8": GEOM, "tf2": GEOM, "q4": GEOM, "q5": GEOM,
    "ex9": PROP, "pr9": PROP, "ex10": PROP, "pr10": PROP,
    "tf3": PROP, "tf4": PROP, "q6": PROP, "q7": PROP,
}

ORIGINAL = {
    "ex1": "解二元一次聯立方程式 \\(\\left \\{ \\begin{array}{l} 3x+2y=8 \\\\ 2x-y=3 \\end{array} \\right.\\)。",
    "pr1": "解二元一次聯立方程式 \\(\\left \\{ \\begin{array}{l} 3x-4y=25 \\\\ 2x+3y=-6 \\end{array} \\right.\\)。",
    "ex2": "解下列各二元一次聯立方程式：\n(1)\\(\\left \\{ \\begin{array}{l} 2x+y=3 \\\\ 4x+2y=5 \\end{array} \\right.\\)。 (2)\\(\\left \\{ \\begin{array}{l} 2x+y=3 \\\\ 4x+2y=6 \\end{array} \\right.\\)。",
    "pr2": "解下列各二元一次聯立方程式：\n(1)\\(\\left \\{ \\begin{array}{l} 5x-2y=12 \\\\ 10x-4y=17 \\end{array} \\right.\\)。 (2)\\(\\left \\{ \\begin{array}{l} 5x-2y=12 \\\\ 10x-4y=24 \\end{array} \\right.\\)。",
    "ex3": "使用克拉瑪公式解二元一次聯立方程式 \\(\\left \\{ \\begin{array}{l} 11x+9y=13 \\\\ 13x+10y=16 \\end{array} \\right.\\)。",
    "pr3": "使用克拉瑪公式解二元一次聯立方程式 \\(\\left \\{ \\begin{array}{l} 2x-5y=1 \\\\ 3x+2y=11 \\end{array} \\right.\\)。",
    "ex4": "有一群學生到工地參觀，男生戴白色安全帽，女生戴紅色安全帽。休息時發現：每位男生看到的白色安全帽與紅色安全帽一樣多，而每位女生看到的白色安全帽是紅色安全帽的 \\(2\\) 倍。試問：這群學生共有多少人？",
    "pr4": "用 \\(8\\) 個大小一樣的長方形可以拼成一個圖(a)的大長方形；也可以拼成一個中間是空的大正方形，其中空的地方是邊長為 \\(1\\) 公分的正方形，如圖(b)所示。試問：這 \\(8\\) 個大小一樣的長方形，每個長方形的長（長邊）與寬（短邊）分別是多少公分？",
    "ex5": "求向量 \\(\\vec{a}=\\left ( { 5,\\ { \\rm{ 2 } } } \\right )\\) 與 \\(\\vec{b}=\\left ( { 3,\\ -2 } \\right )\\) 所決定的平行四邊形面積。",
    "pr5": "已知向量 \\(\\vec{a}=\\left ( { 5,\\ -2 } \\right )\\) 與 \\(\\vec{b}=\\left ( { k,\\ -4 } \\right )\\) 所決定的平行四邊形面積為24，求實數k的值。",
    "ex6": "設 \\(A\\left ( { 1,\\ 0 } \\right ),\\ B\\left ( { 3,\\ 2 } \\right ),\\ C\\left ( { 0,\\ 4 } \\right )\\) 為坐標平面上三點。\n(1)\t求△ABC的面積。\n(2)\t已知 \\(\\overrightarrow{AP}=x\\overrightarrow{AB}\\ +y\\overrightarrow{AC}\\)，其中 \\(0\\le x\\le 2,\\ -1\\le y\\le 1\\)，求所有P點所形成區域的面積。",
    "pr6": "設 \\(A\\left ( { -1,\\ 1 } \\right ),\\ B\\left ( { 3,\\ 2 } \\right ),\\ C\\left ( { -2,\\ 4 } \\right )\\) 為坐標平面上三點。\n(1)\t求△ABC的面積。\n(2)\t已知 \\(\\overrightarrow{AP}=x\\overrightarrow{AB}\\ +y\\overrightarrow{AC}\\)，其中 \\(-1\\le x\\le 2,\\ 0\\le y\\le 2\\)，求所有P點所形成區域的面積。",
    "ex7": "已知兩直線 \\(L_{ 1 } \\,\\ :\\ \\,kx+4y=k+2\\) 與 \\(L_{ 2 } \\,\\ :\\ \\,x+ky=k\\) 平行，求k的值。",
    "pr7": "設聯立方程式 \\(\\left \\{ \\begin{array}{l} kx+2y=-4 \\\\ 3x+\\left ( { k-1 } \\right )y=6 \\end{array} \\right.\\)。\n(1)已知此聯立方程式無解，求k的值。\n(2)已知此聯立方程式有無窮多組解，求k的值。",
    "ex8": "已知聯立方程式 \\(\\left \\{ \\begin{array}{l} \\left ( { k+2 } \\right )x-4y=4 \\\\ x+\\left ( { k-3 } \\right )y=1 \\end{array} \\right.\\) 恰有一組解，求k的範圍及聯立方程式的解（以k表示）。",
    "pr8": "已知聯立方程式 \\(\\left \\{ \\begin{array}{l} 2x+ky=2 \\\\ \\left ( { k-3 } \\right )x+5y=2 \\end{array} \\right.\\) 恰有一組解，求k的範圍及聯立方程式的解（以k表示）。",
    "ex9": "求行列式 \\(\\left | { \\begin{array}{cc} 3696 & 1863 \\\\ 1234 & 622 \\end{array} } \\right |\\) 的值。",
    "pr9": "求行列式 \\(\\left | { \\begin{array}{cc} 4231 & 4232 \\\\ 4323 & 4324 \\end{array} } \\right |\\) 的值。",
    "ex10": "已知 \\(\\left | { \\begin{array}{cc} a & b \\\\ c & d \\end{array} } \\right |=3\\)，求 \\(\\left | { \\begin{array}{cc} 3a+2b & 5a-4b \\\\ 3c+2d & 5c-4d \\end{array} } \\right |\\) 的值。",
    "pr10": "已知 \\(\\left | { \\begin{array}{cc} a & b \\\\ c & d \\end{array} } \\right |=3\\)，求 \\(\\left | { \\begin{array}{cc} a-2b & 3a+4b \\\\ c-2d & 3c+4d \\end{array} } \\right |\\) 的值。",
    "tf1": "下列敘述對的打「○」，錯的打「╳」。\n聯立方程式 \\(\\left \\{ \\begin{array}{l} x+2y+3=0 \\\\ 4x+5y+6=0 \\end{array} \\right.\\) 的x之解為 \\(\\frac { \\left | { \\begin{array}{cc} 3 & 2 \\\\ 6 & 5 \\end{array} } \\right | } { \\left | { \\begin{array}{cc} 1 & 2 \\\\ 4 & 5 \\end{array} } \\right | }\\)。",
    "tf2": "下列敘述對的打「○」，錯的打「╳」。\n聯立方程式 \\(\\left \\{ \\begin{array}{l} 3x-2y=1 \\\\ 6x-4y=2 \\end{array} \\right.\\) 有無窮多組解。",
    "tf3": "下列敘述對的打「○」，錯的打「╳」。\n\\(\\left | { \\begin{array}{cc} 4 & 26 \\\\ 6 & 32 \\end{array} } \\right |=2\\times \\left | { \\begin{array}{cc} 2 & 13 \\\\ 3 & 16 \\end{array} } \\right |\\)。",
    "tf4": "下列敘述對的打「○」，錯的打「╳」。\n\\(\\left | { \\begin{array}{cc} a+5b & b \\\\ c+5d & d \\end{array} } \\right |=\\left | { \\begin{array}{cc} a & b \\\\ c & d \\end{array} } \\right |\\)。",
    "tf5": "下列敘述對的打「○」，錯的打「╳」。\n由向量 \\(\\vec{a}=\\left ( { 1,\\ 1 } \\right )\\) 與 \\(\\vec{b}=\\left ( { 5,\\ 3 } \\right )\\) 所決定的平行四邊形面積為 \\(\\left | { \\begin{array}{cc} 1 & 1 \\\\ 5 & 3 \\end{array} } \\right |\\)。",
    "q1": "解下列各聯立方程式：\n(1)\\(\\left \\{ \\begin{array}{l} x+2y=4 \\\\ 3x-2y=-12 \\end{array} \\right.\\)。 (2)\\(\\left \\{ \\begin{array}{l} x+2y=4 \\\\ 2x+4y=6 \\end{array} \\right.\\)。 (3)\\(\\left \\{ \\begin{array}{l} x+2y=4 \\\\ 2x+4y=8 \\end{array} \\right.\\)。",
    "q2": "使用克拉瑪公式，解下列各二元一次聯立方程式：\n(1)\\(\\left \\{ \\begin{array}{l} x-4y=11 \\\\ 4x+3y=6 \\end{array} \\right.\\)。 (2)\\(\\left \\{ \\begin{array}{l} 23x+35y+32=0 \\\\ 32x+53y+23=0 \\end{array} \\right.\\)。",
    "q3": "設 \\(A\\left ( { 1,\\ 0 } \\right ),\\ B\\left ( { 3,\\ 2 } \\right ),\\ C\\left ( { 0,\\ 4 } \\right )\\) 為坐標平面上三點。\n(1)\t求△ABC的面積。\n(2)\t已知集合 \\(S=\\{P|\\overrightarrow{AP}=x\\overrightarrow{AB}\\ +y\\overrightarrow{AC},\\ 0\\le x\\le 1,\\ -1\\le y\\le 2\\}\\)，求集合S所表示區域的面積。",
    "q4": "已知聯立方程式 \\(\\left \\{ \\begin{array}{l} kx+y=-1 \\\\ 3kx-ky=2k+3 \\end{array} \\right.\\) 恰有一組解，求k的範圍及聯立方程式的解（以k表示）。",
    "q5": "設兩直線 \\(2x+ky=k+2\\) 與 \\(\\left ( { 2k-1 } \\right )x+3y=3k\\)。\n(1)\t已知此兩直線平行，求k的值。\n(2)\t已知此兩直線重合，求k的值。",
    "q6": "求下列各行列式的值：\n(1)\\(\\left | { \\begin{array}{cc} 21 & 35 \\\\ 34 & 51 \\end{array} } \\right |\\)。 (2)\\(\\left | { \\begin{array}{cc} 108 & 109 \\\\ 110 & 111 \\end{array} } \\right |\\)。",
    "q7": "已知 \\(\\left | { \\begin{array}{cc} a & b \\\\ c & d \\end{array} } \\right |=2\\)，求 \\(\\left | { \\begin{array}{cc} 2a+5b & 4b \\\\ 2c+5d & 4d \\end{array} } \\right |\\) 的值。",
    "q8": "已知 \\(\\left | { \\begin{array}{cc} a_{ 1 } & b_{ 1 } \\\\ a_{ 2 } & b_{ 2 } \\end{array} } \\right |=2,\\ \\left | { \\begin{array}{cc} b_{ 1 } & c_{ 1 } \\\\ b_{ 2 } & c_{ 2 } \\end{array} } \\right |=3,\\ \\left | { \\begin{array}{cc} c_{ 1 } & a_{ 1 } \\\\ c_{ 2 } & a_{ 2 } \\end{array} } \\right |=4\\)，求聯立方程式\n\\(\\left \\{ \\begin{array}{l} a_{ 1 } x+2b_{ 1 } y+3c_{ 1 } =0 \\\\ a_{ 2 } x+2b_{ 2 } y+3c_{ 2 } =0 \\end{array} \\right.\\) 的解。",
    "q9": "已知由向量 \\(\\vec{u}=\\left ( { a,\\ b } \\right )\\) 與 \\(\\vec{v}=\\left ( { c,\\ d } \\right )\\) 所決定的平行四邊形面積為3，求由向量 \\(3\\vec{u}+\\vec{v}\\) 與 \\(\\vec{u}-\\vec{v}\\) 所決定的平行四邊形面積。",
    "q10": "驢與騾身上各背著重物，牠們互相埋怨，驢對騾說：「只要把你所背的重量給我一百公斤，我所背的重量就是你的兩倍。」騾回答說：「不錯，可是如果你背的重量給我一百公斤，我背的重量就是你的三倍。」請問：驢與騾各背了多少公斤的重物？",
}

WORKSHEET = (
    "tf1", "tf2", "tf3", "tf4", "tf5",
    "q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8", "q9", "q10",
)
FIXED = frozenset({"pr4"})
SOURCE_FIGURES = {"pr4": [(FIGURE_FILE, FIGURE_SHA256)]}
FIGURES = frozenset(SOURCE_FIGURES)

OPERATIONS = {
    "ex1": "m3a_u10_elimination_unique_solution",
    "pr1": "m3a_u10_elimination_scale_both_equations",
    "ex2": "m3a_u10_inconsistent_and_dependent_parametric_family",
    "pr2": "m3a_u10_inconsistent_and_dependent_parametric_family",
    "ex3": "m3a_u10_cramer_negative_coefficient_determinant",
    "pr3": "m3a_u10_cramer_unique_solution",
    "ex4": "m3a_u10_helmet_count_application",
    "pr4": "m3a_u10_rectangle_arrangement_figure",
    "ex5": "m3a_u10_parallelogram_area_forward",
    "pr5": "m3a_u10_parallelogram_area_unknown_coefficient",
    "ex6": "m3a_u10_triangle_and_linear_combination_region",
    "pr6": "m3a_u10_triangle_and_linear_combination_region",
    "ex7": "m3a_u10_parallel_excluding_coincident",
    "pr7": "m3a_u10_parameter_no_solution_and_infinite",
    "ex8": "m3a_u10_unique_solution_parameter_range_symbolic",
    "pr8": "m3a_u10_unique_solution_parameter_range_symbolic",
    "ex9": "m3a_u10_signed_determinant_by_properties",
    "pr9": "m3a_u10_signed_determinant_adjacent_columns",
    "ex10": "m3a_u10_column_transformation_determinant",
    "pr10": "m3a_u10_column_transformation_determinant",
    "tf1": "m3a_u10_tf_cramer_constant_sign",
    "tf2": "m3a_u10_tf_infinite_solution_classification",
    "tf3": "m3a_u10_tf_determinant_factor",
    "tf4": "m3a_u10_tf_column_addition",
    "tf5": "m3a_u10_tf_area_absolute_value",
    "q1": "m3a_u10_assessment_three_solution_types",
    "q2": "m3a_u10_assessment_cramer_two_systems",
    "q3": "m3a_u10_assessment_triangle_and_region",
    "q4": "m3a_u10_assessment_symbolic_solution_exclusions",
    "q5": "m3a_u10_assessment_parallel_and_coincident",
    "q6": "m3a_u10_assessment_two_signed_determinants",
    "q7": "m3a_u10_assessment_transformed_determinant",
    "q8": "m3a_u10_assessment_determinant_coefficient_system",
    "q9": "m3a_u10_assessment_transformed_parallelogram_area",
    "q10": "m3a_u10_assessment_donkey_mule_weights",
}

F = Fraction


def validate_seed(seed):
    if type(seed) is not int or seed < 0:
        raise ValueError("seed must be a nonnegative integer")
    return seed


def _pick(seed, variants):
    return variants[seed % len(variants)]


def part(key, label, checker, example, **extra):
    item = {
        "key": key,
        "label": label,
        "checker": checker,
        "answer_format_example": example,
        "scored": True,
    }
    item.update(extra)
    return item


def tidy_original(key):
    text = ORIGINAL[key]
    text = text.replace("\\)。 (2)", "\\)。\n(2)")
    text = text.replace("\\)。 (3)", "\\)。\n(3)")
    text = text.replace("\t", "")
    return text


def system_text(equations, form="standard"):
    return dm.latex_system([(a, b, c, form) for a, b, c in equations])


def point(x, y):
    return f"({dm.format_fraction(x)}, {dm.format_fraction(y)})"


def family_display(x_text, y_text):
    return rf"\(x={x_text}\)，\(y={y_text}\)，其中參數為任意實數"


def exclusions_display(values):
    ordered = sorted(F(v) for v in values)
    return "且".join(rf"\(k\ne {dm.format_fraction(v)}\)" for v in ordered)


def display_question_text(text):
    """Keep numbered subquestions on separate lines."""
    return re.sub(r"(?<=。)[ \t]+(?=\([2-9]\d*\))", "\n", text)


def base_question(key, seed, text, answer, parts, solution, display, hint, **extra):
    text = display_question_text(text)
    payload = {
        "candidate_source_key": key,
        "source_label": LABELS[key],
        "skill_id": OWNERS[key],
        "operation": OPERATIONS[key],
        "seed": seed,
        "source_original_text": ORIGINAL[key],
        "question_text": text,
        "answer": answer,
        "answer_contract": {
            "kind": "multi_part" if len(parts) > 1 else "single_part",
            "parts": parts,
            "all_parts_required": True,
        },
        "reference_solution": solution + ["參考答案：" + display],
        "display_answer": display,
        "feedback_answer": display,
        "correct_answer_display": display,
        "tutor_hints": [hint],
        "grading_mode": "automatic",
        "auto_graded": True,
        "generator_mode": "candidate_generator",
        "fixed_original": False,
        "variation_status": "generated_variant" if seed else "textbook_original_seed",
    }
    payload.update(extra)
    if key in WORKSHEET:
        position = WORKSHEET.index(key) + 1
        payload.update(
            chapter_position=position,
            chapter_total=len(WORKSHEET),
            chapter_heading=f"第 {position} 題／共 {len(WORKSHEET)} 題",
            records_skill_mastery=False,
            shows_total_score=False,
            chapter_assessment=True,
        )
    return payload


def equations_from_solution(a1, b1, a2, b2, x, y):
    return [(a1, b1, a1 * x + b1 * y), (a2, b2, a2 * x + b2 * y)]


def unique_pair_question(key, seed, equations, intro, method, hint):
    (a1, b1, c1), (a2, b2, c2) = equations
    x, y = dm.solve_unique(a1, b1, c1, a2, b2, c2)
    delta = dm.det2(a1, b1, a2, b2)
    dx = dm.det2(c1, b1, c2, b2)
    dy = dm.det2(a1, c1, a2, c2)
    text = intro + system_text(equations) + "。"
    display = rf"\((x,y)={point(x, y)}\)"
    if method == "cramer":
        solution = [
            rf"\(\Delta={dm.format_fraction(delta)}\)，\(\Delta_x={dm.format_fraction(dx)}\)，\(\Delta_y={dm.format_fraction(dy)}\)。",
            rf"\(x=\frac{{\Delta_x}}{{\Delta}}={dm.format_fraction(x)}\)，\(y=\frac{{\Delta_y}}{{\Delta}}={dm.format_fraction(y)}\)。",
        ]
    else:
        solution = [
            "以加減消去法消去一個未知數。",
            rf"解得 \(x={dm.format_fraction(x)}\)，\(y={dm.format_fraction(y)}\)。",
            "代回原式可確認兩式都成立。",
        ]
    parts = [
        part("x", "x 的值", "number", "例如：整數或分數"),
        part("y", "y 的值", "number", "例如：整數或分數"),
    ]
    return base_question(
        key, seed, text,
        {"x": dm.format_plain(x), "y": dm.format_plain(y)},
        parts, solution, display, hint,
        parameters={"equations": [[dm.format_plain(v) for v in row] for row in equations]},
    )


def classification_family(key, seed, first, second, intro):
    """first is inconsistent, second is dependent."""
    if dm.classify_system(*first[0], *first[1]) != "none":
        raise ValueError("first system must have no solution")
    if dm.classify_system(*second[0], *second[1]) != "infinite":
        raise ValueError("second system must have infinitely many solutions")
    a, b, c = [F(v) for v in second[0]]
    # Canonical family: y = t, x = (c - b t) / a when a != 0; otherwise x = t.
    if a != 0:
        x_text = dm.format_affine(c / a, -b / a, "t")
        y_text = "t"
        x_plain = _plain_affine(c / a, -b / a, "t")
        y_plain = "t"
    else:
        x_text = "t"
        y_text = dm.format_affine(c / b, 0, "t")
        x_plain = "t"
        y_plain = dm.format_plain(c / b)
    text = (
        intro + "\n"
        + "(1) " + system_text(first) + "。\n"
        + "(2) " + system_text(second) + "。"
    )
    display = "(1) 無解\n(2) " + family_display(x_text, y_text)
    solution = [
        "(1) 兩式的係數成比例，常數項不成同一比例，所以兩直線平行且不重合，無解。",
        "(2) 第二式是第一式的倍數，兩直線重合，有無窮多組解。",
        "(2) 完整解可寫成 " + family_display(x_text, y_text) + "。",
        "參數取遍所有實數時，所得的點都同時滿足兩式。",
    ]
    parts = [
        part("p1", "(1) 的解", "no_solution", "無解"),
        part("p2_x", "(2) x 以參數表示，例如 x(t)", "family_x", "以參數表示 x", family="p2"),
        part("p2_y", "(2) y 以參數表示，例如 y(t)", "family_y", "以參數表示 y", family="p2"),
    ]
    answer = {"p1": "無解", "p2_x": x_plain, "p2_y": y_plain}
    return base_question(
        key, seed, text, answer, parts, solution, display,
        "下一步：比較兩式的係數比例與常數項比例，判斷無解或重合。",
        parameters={
            "families": {
                "p2": {
                    "equations": [[dm.format_plain(v) for v in row] for row in second],
                    "classification": "infinite",
                }
            },
            "no_solution_parts": ["p1"],
        },
        input_layout={
            "p2": {
                "kind": "parametric_pair",
                "fields": [
                    {"key": "p2_x", "label": "(2) x(t)"},
                    {"key": "p2_y", "label": "(2) y(t)"},
                ],
            }
        },
    )


def _plain_affine(constant, coefficient, parameter):
    constant, coefficient = F(constant), F(coefficient)
    pieces = []
    if constant != 0 or coefficient == 0:
        pieces.append(dm.format_plain(constant))
    if coefficient != 0:
        sign = "-" if coefficient < 0 else ("+" if pieces else "")
        magnitude = abs(coefficient)
        body = parameter if magnitude == 1 else dm.format_plain(magnitude) + parameter
        pieces.append(sign + body)
    return "".join(pieces)


def build_ex1(seed):
    variants = [
        [(3, 2, 8), (2, -1, 3)],
        equations_from_solution(2, 1, 1, -3, 1, 4),
        equations_from_solution(4, -1, 3, 2, -2, 5),
        equations_from_solution(1, 3, 2, -1, 5, -1),
    ]
    return unique_pair_question(
        "ex1", seed, _pick(seed, variants), "解二元一次聯立方程式 ", "elimination",
        "下一步：把其中一式乘上適當倍數，使一個未知數的係數互為相反數，再相加消去。",
    )


def build_pr1(seed):
    variants = [
        [(3, -4, 25), (2, 3, -6)],
        equations_from_solution(2, 5, 3, -1, 4, -2),
        equations_from_solution(5, 2, 1, 3, -3, 1),
        equations_from_solution(3, 1, 4, -2, 1, -6),
    ]
    return unique_pair_question(
        "pr1", seed, _pick(seed, variants), "解二元一次聯立方程式 ", "elimination",
        "下一步：把其中一式乘上適當倍數，使一個未知數的係數互為相反數，再相加消去。",
    )


def build_ex2(seed):
    variants = [
        ([(2, 1, 3), (4, 2, 5)], [(2, 1, 3), (4, 2, 6)]),
        ([(3, -1, 2), (6, -2, 7)], [(3, -1, 2), (6, -2, 4)]),
        ([(1, 4, 5), (2, 8, 3)], [(1, 4, 5), (-2, -8, -10)]),
        ([(4, 2, 1), (-2, -1, 3)], [(4, 2, 1), (-2, -1, F(-1, 2))]),
    ]
    first, second = _pick(seed, variants)
    return classification_family("ex2", seed, first, second, "解下列各二元一次聯立方程式：")


def build_pr2(seed):
    variants = [
        ([(5, -2, 12), (10, -4, 17)], [(5, -2, 12), (10, -4, 24)]),
        ([(2, 3, 7), (4, 6, 5)], [(2, 3, 7), (4, 6, 14)]),
        ([(3, 2, -1), (-6, -4, 4)], [(3, 2, -1), (-6, -4, 2)]),
        ([(1, -3, 6), (3, -9, 5)], [(1, -3, 6), (3, -9, 18)]),
    ]
    first, second = _pick(seed, variants)
    return classification_family("pr2", seed, first, second, "解下列各二元一次聯立方程式：")


def build_ex3(seed):
    variants = [
        [(11, 9, 13), (13, 10, 16)],
        equations_from_solution(5, 3, 2, 4, 1, -2),
        equations_from_solution(7, -2, 3, 5, 4, 1),
        equations_from_solution(6, 5, 4, -3, -2, 3),
    ]
    return unique_pair_question(
        "ex3", seed, _pick(seed, variants), "使用克拉瑪公式解二元一次聯立方程式 ", "cramer",
        "下一步：分別計算係數行列式與把常數行替換後的行列式，再用比值求未知數。",
    )


def build_pr3(seed):
    variants = [
        [(2, -5, 1), (3, 2, 11)],
        equations_from_solution(4, 1, 3, -2, 2, 5),
        equations_from_solution(3, -4, 5, 1, -1, 2),
        equations_from_solution(2, 7, 1, 4, 6, -3),
    ]
    return unique_pair_question(
        "pr3", seed, _pick(seed, variants), "使用克拉瑪公式解二元一次聯立方程式 ", "cramer",
        "下一步：分別計算係數行列式與把常數行替換後的行列式，再用比值求未知數。",
    )


def build_ex4(seed):
    # Each boy sees x-1 white hats and y red hats.
    # Each girl sees x white hats and y-1 red hats, and x = m (y-1).
    variants = [(1, 2), (1, 3), (2, 3), (3, 4)]
    boy_ratio, girl_ratio = _pick(seed, variants)
    # x - 1 = boy_ratio * y
    # x = girl_ratio * (y - 1)
    equations = [(1, -boy_ratio, 1), (1, -girl_ratio, -girl_ratio)]
    x, y = dm.solve_unique(*equations[0], *equations[1])
    if x <= 1 or y <= 1 or x.denominator != 1 or y.denominator != 1:
        raise ValueError("helmet counts must be positive integers")
    total = x + y
    if boy_ratio == 1:
        boy_sentence = "每位男生看到的白色安全帽與紅色安全帽一樣多"
    else:
        boy_sentence = rf"每位男生看到的白色安全帽是紅色安全帽的 \({boy_ratio}\) 倍"
    text = (
        "有一群學生到工地參觀，男生戴白色安全帽，女生戴紅色安全帽。休息時發現："
        + boy_sentence
        + rf"，而每位女生看到的白色安全帽是紅色安全帽的 \({girl_ratio}\) 倍。試問：這群學生共有多少人？"
    )
    display = rf"\({dm.format_fraction(total)}\) 人"
    solution = [
        rf"設男生有 \(x\) 人，女生有 \(y\) 人。每人看不到自己所戴的安全帽。",
        "列出 "
        + system_text([(1, -boy_ratio, 1), (1, -girl_ratio, -girl_ratio)])
        + "。",
        rf"解得男生 \(x={dm.format_fraction(x)}\) 人，女生 \(y={dm.format_fraction(y)}\) 人。",
        rf"學生共有 \({dm.format_fraction(x)}+{dm.format_fraction(y)}={dm.format_fraction(total)}\) 人。",
    ]
    return base_question(
        "ex4", seed, text, {"total": dm.format_plain(total)},
        [part("total", "學生總人數", "number", "例如：正整數，可附單位「人」")],
        solution, display,
        "下一步：設男生與女生人數，注意每個人看不到自己頭上的安全帽。",
        parameters={"boys": dm.format_plain(x), "girls": dm.format_plain(y)},
    )


def build_pr4(seed, figure_loader=None):
    if figure_loader is not None:
        figure_loader(FIGURE_FILE, FIGURE_SHA256)
    length, width = F(5), F(3)
    # Figure (a): five widths equal three lengths. Figure (b): 2*width - length = 1.
    assert 5 * width == 3 * length
    assert 2 * width - length == 1
    display = r"長 \(5\) 公分，寬 \(3\) 公分"
    solution = [
        r"設每個小長方形的長為 \(l\) 公分、寬為 \(w\) 公分，且 \(l>w>0\)。",
        r"由圖(a)，五個寬排成的邊等於三個長排成的邊，所以 \(5w=3l\)。",
        r"由圖(b)，中間空隙是邊長 \(1\) 公分的正方形，所以 \(2w-l=1\)。",
        r"解得 \(l=5\)，\(w=3\)。",
    ]
    payload = base_question(
        "pr4", seed, ORIGINAL["pr4"],
        {"length": "5", "width": "3"},
        [
            part("length", "長（長邊），單位：公分", "number", "例如：正整數，可附單位「公分」"),
            part("width", "寬（短邊），單位：公分", "number", "例如：正整數，可附單位「公分」"),
        ],
        solution, display,
        "下一步：分別依圖(a)與圖(b)的邊長關係，列出長與寬的兩個方程式。",
        parameters={"figure_a": "5w=3l", "figure_b": "2w-l=1"},
        figures=[{
            "file": FIGURE_FILE,
            "sha256": FIGURE_SHA256,
            "arrangements": ["(a)", "(b)"],
            "required": True,
        }],
        figure_file=FIGURE_FILE,
        figure_sha256=FIGURE_SHA256,
        figure_placement="with_question",
        figure_usage="required_for_reading_both_arrangements",
        figure_arrangements=["(a)", "(b)"],
    )
    payload.update(
        generator_mode="original_fallback",
        fixed_original=True,
        variation_status="fixed_original_no_reroll",
        fixed_reason="題目依賴教材原圖中的兩種排列，保留原題與原圖。",
        question_text=ORIGINAL["pr4"],
    )
    return payload


def vector_text(name, x, y):
    return rf"\(\vec{{{name}}}=\left({dm.format_fraction(x)}, {dm.format_fraction(y)}\right)\)"


def build_ex5(seed):
    variants = [((5, 2), (3, -2)), ((4, 1), (2, 5)), ((-3, 2), (1, 4)), ((6, -1), (2, 3))]
    (ax, ay), (bx, by) = _pick(seed, variants)
    signed = dm.det2(ax, ay, bx, by)
    area = abs(signed)
    text = f"求向量 {vector_text('a', ax, ay)} 與 {vector_text('b', bx, by)} 所決定的平行四邊形面積。"
    display = rf"\({dm.format_fraction(area)}\)"
    solution = [
        "平行四邊形面積等於兩向量所排成的二階行列式之絕對值。",
        rf"\({dm.latex_det(ax, ay, bx, by)[2:-2]}={dm.format_fraction(signed)}\)。",
        rf"面積為 \(\left|{dm.format_fraction(signed)}\right|={dm.format_fraction(area)}\)。",
    ]
    return base_question(
        "ex5", seed, text, {"area": dm.format_plain(area)},
        [part("area", "平行四邊形面積", "area", "例如：非負的數")],
        solution, display,
        "下一步：計算兩向量分量所成的二階行列式，再取絕對值。",
        parameters={"signed_determinant": dm.format_plain(signed), "quantity": "area"},
    )


def build_pr5(seed):
    variants = [
        (5, -2, -4, 24),
        (3, 1, 2, 10),
        (2, -3, 1, 11),
        (4, 2, -1, 6),
    ]
    ax, ay, by, area = _pick(seed, variants)
    # determinant = ax*by - ay*k
    # |ax*by - ay*k| = area
    roots = []
    for target in (F(area), -F(area)):
        roots.append((F(ax) * by - target) / F(ay))
    roots = sorted(set(roots))
    if len(roots) != 2:
        raise ValueError("two distinct coefficients required")
    text = (
        f"已知向量 {vector_text('a', ax, ay)} 與 "
        + rf"\(\vec{{b}}=\left(k, {dm.format_fraction(by)}\right)\) "
        + rf"所決定的平行四邊形面積為{area}，求實數k的值。"
    )
    shown = "、".join(rf"\({dm.format_fraction(v)}\)" for v in roots)
    display = rf"\(k={dm.format_fraction(roots[0])}\) 或 \(k={dm.format_fraction(roots[1])}\)"
    signed_expression = dm.format_linear_k(F(ax) * by, -F(ay))
    solution = [
        rf"有向行列式為 \({signed_expression}\)。",
        rf"面積條件是 \(\left|{signed_expression}\right|={area}\)。",
        rf"行列式等於 \({area}\) 或 \(-{area}\)，得到 {shown}。",
        "兩個值都符合面積條件，須全部列出。",
    ]
    return base_question(
        "pr5", seed, text, {"k": [dm.format_plain(v) for v in roots]},
        [part("k", "所有符合的 k 值", "unordered_numbers", "列出所有符合的值，以逗號或「或」分隔")],
        solution, display,
        "下一步：面積是行列式的絕對值，因此行列式可能為正，也可能為負。",
        parameters={"roots": [dm.format_plain(v) for v in roots], "quantity": "unknown_coefficient"},
    )


def region_question(key, seed, points, xr, yr, set_style=False):
    (ax, ay), (bx, by), (cx, cy) = points
    ab = (F(bx) - ax, F(by) - ay)
    ac = (F(cx) - ax, F(cy) - ay)
    signed = dm.det2(*ab, *ac)
    parallelogram = abs(signed)
    if parallelogram == 0:
        raise ValueError("points are collinear")
    triangle = parallelogram / 2
    width_x = F(xr[1]) - F(xr[0])
    width_y = F(yr[1]) - F(yr[0])
    region = parallelogram * width_x * width_y
    def pt(name, p):
        return rf"\({name}\left({dm.format_fraction(p[0])}, {dm.format_fraction(p[1])}\right)\)"
    text = (
        f"設 {pt('A', points[0])}，{pt('B', points[1])}，{pt('C', points[2])} 為坐標平面上三點。\n"
        "(1) 求△ABC的面積。\n"
    )
    bounds = (
        rf"\({dm.format_fraction(xr[0])}\le x\le {dm.format_fraction(xr[1])}\)，"
        rf"\({dm.format_fraction(yr[0])}\le y\le {dm.format_fraction(yr[1])}\)"
    )
    if set_style:
        text += (
            "(2) 已知集合 "
            + r"\(S=\{P\mid\overrightarrow{AP}=x\overrightarrow{AB}+y\overrightarrow{AC},\ "
            + rf"{dm.format_fraction(xr[0])}\le x\le {dm.format_fraction(xr[1])},\ "
            + rf"{dm.format_fraction(yr[0])}\le y\le {dm.format_fraction(yr[1])}"
            + r"\}\)，求集合S所表示區域的面積。"
        )
    else:
        text += (
            "(2) 已知 "
            + r"\(\overrightarrow{AP}=x\overrightarrow{AB}+y\overrightarrow{AC}\)，其中 "
            + bounds
            + "，求所有P點所形成區域的面積。"
        )
    display = rf"(1) \({dm.format_fraction(triangle)}\)" + "\n" + rf"(2) \({dm.format_fraction(region)}\)"
    solution = [
        rf"(1) \(\overrightarrow{{AB}}=\left({dm.format_fraction(ab[0])}, {dm.format_fraction(ab[1])}\right)\)，"
        rf"\(\overrightarrow{{AC}}=\left({dm.format_fraction(ac[0])}, {dm.format_fraction(ac[1])}\right)\)。",
        rf"行列式為 \({dm.format_fraction(signed)}\)，平行四邊形面積為 \({dm.format_fraction(parallelogram)}\)。",
        rf"△ABC 的面積為 \(\frac{{1}}{{2}}\times {dm.format_fraction(parallelogram)}={dm.format_fraction(triangle)}\)。",
        rf"(2) 係數範圍的寬分別為 \({dm.format_fraction(width_x)}\) 與 \({dm.format_fraction(width_y)}\)。",
        rf"區域面積為 \({dm.format_fraction(width_x)}\times {dm.format_fraction(width_y)}\times {dm.format_fraction(parallelogram)}={dm.format_fraction(region)}\)。",
    ]
    return base_question(
        key, seed, text,
        {"triangle": dm.format_plain(triangle), "region": dm.format_plain(region)},
        [
            part("triangle", "(1) △ABC 的面積", "area", "例如：非負的數"),
            part("region", "(2) 區域的面積", "area", "例如：非負的數"),
        ],
        solution, display,
        "下一步：先用兩向量的行列式絕對值求平行四邊形面積，三角形取其一半。",
        parameters={
            "signed_determinant": dm.format_plain(signed),
            "coefficient_widths": [dm.format_plain(width_x), dm.format_plain(width_y)],
        },
    )


def build_ex6(seed):
    variants = [
        (((1, 0), (3, 2), (0, 4)), (0, 2), (-1, 1)),
        (((0, 0), (4, 1), (1, 3)), (0, 1), (0, 3)),
        (((2, 1), (5, 2), (0, 4)), (-1, 1), (0, 2)),
        (((-1, 0), (2, 2), (1, 5)), (0, 3), (-2, 0)),
    ]
    points, xr, yr = _pick(seed, variants)
    return region_question("ex6", seed, points, xr, yr)


def build_pr6(seed):
    variants = [
        (((-1, 1), (3, 2), (-2, 4)), (-1, 2), (0, 2)),
        (((0, 1), (3, 3), (-1, 4)), (0, 2), (-1, 1)),
        (((1, -1), (4, 0), (2, 3)), (-2, 1), (0, 1)),
        (((-2, 0), (1, 1), (0, 4)), (0, 1), (1, 3)),
    ]
    points, xr, yr = _pick(seed, variants)
    return region_question("pr6", seed, points, xr, yr)


def build_q3(seed):
    variants = [
        (((1, 0), (3, 2), (0, 4)), (0, 1), (-1, 2)),
        (((0, 0), (2, 4), (3, 1)), (0, 2), (0, 1)),
        (((-1, 2), (2, 3), (1, 6)), (-1, 1), (0, 2)),
        (((2, 0), (4, 3), (-1, 2)), (0, 3), (-1, 0)),
    ]
    points, xr, yr = _pick(seed, variants)
    return region_question("q3", seed, points, xr, yr, set_style=True)


def line_relation(line1, line2):
    a1, b1, c1 = map(F, line1)
    a2, b2, c2 = map(F, line2)
    if dm.det2(a1, b1, a2, b2) != 0:
        return "intersect"
    if dm.det2(a1, c1, a2, c2) == 0 and dm.det2(b1, c1, b2, c2) == 0:
        return "coincident"
    return "parallel"


# Nonzero variants use L1: x + k y = A and
# L2: (k - r - s) x - r s y = -s A.
# Here r is the coincident root and s is the distinct parallel root.
PARAMETER_LINE_VARIANTS = (
    (F(2), F(-1), F(3)),
    (F(-2), F(3), F(2)),
    (F(1), F(4), F(-2)),
)


def parameter_line_rows(k, r, s, A):
    k, r, s, A = F(k), F(r), F(s), F(A)
    return (F(1), k, A), (k - r - s, -r * s, -s * A)


def parameter_lines_latex(r, s, A):
    r, s, A = F(r), F(s), F(A)
    if r == 0 or s == 0 or A == 0 or r == s:
        raise ValueError("parameter-line roots must be distinct and nonzero, and A must be nonzero")
    first = "x+ky=" + dm.format_fraction(A)
    x_coefficient = dm.format_linear_k(-(r + s), F(1))
    second = "(" + x_coefficient + ")x"
    second += dm._term(-r * s, "y", False)
    second += "=" + dm.format_fraction(-s * A)
    return first, second


def parameter_variant(seed):
    r, s, A = PARAMETER_LINE_VARIANTS[(seed - 1) % len(PARAMETER_LINE_VARIANTS)]
    if line_relation(*parameter_line_rows(r, r, s, A)) != "coincident":
        raise ValueError("coincident root does not give coincident lines")
    if line_relation(*parameter_line_rows(s, r, s, A)) != "parallel":
        raise ValueError("distinct root does not give distinct parallel lines")
    return r, s, A


def build_ex7(seed):
    if seed == 0:
        p, q = 4, 2
        parallel, coincident = F(-2), F(2)
        text = ORIGINAL["ex7"]
        determinant = rf"\left|\begin{{array}}{{cc}} k & {p} \\ 1 & k \end{{array}}\right|=0，即 k^2-{p}=0"
    else:
        coincident, parallel, A = parameter_variant(seed)
        first, second = parameter_lines_latex(coincident, parallel, A)
        text = rf"已知兩直線 \(L_1: {first}\) 與 \(L_2: {second}\) 平行，求k的值。"
        determinant = (
            rf"\left|\begin{{array}}{{cc}} 1 & k \\ {dm.format_linear_k(-(coincident + parallel), F(1))} & "
            rf"{dm.format_fraction(-coincident * parallel)} \end{{array}}\right|=0"
        )
    answer = F(parallel)
    display = rf"\(k={dm.format_fraction(answer)}\)"
    solution = [
        "兩直線的方向係數成比例時，係數行列式為零：" + rf"\({determinant}\)。",
        rf"候選值為 \(k={dm.format_fraction(parallel)}\) 或 \(k={dm.format_fraction(coincident)}\)。",
        rf"當 \(k={dm.format_fraction(coincident)}\) 時，兩直線重合。",
        rf"題目所稱的平行是不重合的平行，所以 \(k={dm.format_fraction(answer)}\)。",
    ]
    return base_question(
        "ex7", seed, text, {"k": dm.format_plain(answer)},
        [part("k", "使兩直線平行的 k", "number", "例如：整數或分數")],
        solution, display,
        "下一步：先令係數行列式為零找出候選值，再排除使兩直線重合的值。",
        parameters={"excluded_coincident": dm.format_plain(coincident)},
    )


def build_pr7(seed):
    if seed == 0:
        none, infinite = F(3), F(-2)
        rows = lambda k: ((k, 2, -4), (3, k - 1, 6))
        text = tidy_original("pr7")
    else:
        infinite, none, A = parameter_variant(seed)
        rows = lambda k: parameter_line_rows(k, infinite, none, A)
        first, second = parameter_lines_latex(infinite, none, A)
        text = (
            "設聯立方程式 "
            + r"\(\left\{\begin{array}{l} " + first + r" \\ " + second + r" \end{array}\right.\)"
            + "。\n"
            "(1) 已知此聯立方程式無解，求k的值。\n"
            "(2) 已知此聯立方程式有無窮多組解，求k的值。"
        )
    if dm.classify_system(*rows(none)[0], *rows(none)[1]) != "none":
        raise ValueError("expected no solution")
    if dm.classify_system(*rows(infinite)[0], *rows(infinite)[1]) != "infinite":
        raise ValueError("expected infinite solutions")
    display = rf"(1) \(k={dm.format_fraction(none)}\)" + "\n" + rf"(2) \(k={dm.format_fraction(infinite)}\)"
    solution = [
        "係數行列式為零時，兩直線平行或重合。",
        rf"(1) 當 \(k={dm.format_fraction(none)}\) 時，係數成比例而常數項不成同一比例，聯立方程式無解。",
        rf"(2) 當 \(k={dm.format_fraction(infinite)}\) 時，兩式成同一比例，聯立方程式有無窮多組解。",
    ]
    return base_question(
        "pr7", seed, text,
        {"none": dm.format_plain(none), "infinite": dm.format_plain(infinite)},
        [
            part("none", "(1) 無解時的 k", "number", "例如：整數或分數"),
            part("infinite", "(2) 無窮多組解時的 k", "number", "例如：整數或分數"),
        ],
        solution, display,
        "下一步：令係數行列式為零，再比較常數項是否與係數成同一比例。",
    )


def symbolic_question(key, seed, text, excluded, x_expr, y_expr, x_plain, y_plain, solution):
    display = (
        exclusions_display(excluded) + "\n"
        + rf"\(x={x_expr}\)" + "\n"
        + rf"\(y={y_expr}\)"
    )
    parts = [
        part("range", "k 的範圍", "exclusion_set", "寫出所有須排除的 k 值"),
        part("x", "x 以 k 表示", "rational_k", "以 k 表示 x"),
        part("y", "y 以 k 表示", "rational_k", "以 k 表示 y"),
    ]
    return base_question(
        key, seed, text,
        {
            "range": [dm.format_plain(v) for v in sorted(F(v) for v in excluded)],
            "x": x_plain,
            "y": y_plain,
        },
        parts, solution, display,
        "下一步：令係數行列式不為零，求出須排除的 k；化簡解的表示式後，仍保留原來的排除條件。",
        parameters={
            "excluded": [dm.format_plain(v) for v in sorted(F(v) for v in excluded)],
            "symbolic_x": x_plain,
            "symbolic_y": y_plain,
        },
    )


def build_ex8(seed):
    variants = [0, 1, 2, 3]
    choice = _pick(seed, variants)
    if choice == 0:
        text = tidy_original("ex8")
        excluded = [-1, 2]
        x_expr, y_expr = r"\frac{4}{k+1}", r"\frac{1}{k+1}"
        x_plain, y_plain = "4/(k+1)", "1/(k+1)"
        delta = r"(k-2)(k+1)"
    elif choice == 1:
        # (k+1)x - 2y = 2 ; x + (k-2)y = 1
        # delta = (k+1)(k-2) + 2 = k^2 - k = k(k-1)
        # dx = 2(k-2) + 2 = 2k - 2 = 2(k-1)
        # dy = (k+1) - 2 = k - 1
        text = (
            r"已知聯立方程式 \(\left\{\begin{array}{l} (k+1)x-2y=2 \\ x+(k-2)y=1 \end{array}\right.\) "
            "恰有一組解，求k的範圍及聯立方程式的解（以k表示）。"
        )
        excluded = [0, 1]
        x_expr, y_expr = r"\frac{2}{k}", r"\frac{1}{k}"
        x_plain, y_plain = "2/k", "1/k"
        delta = r"k(k-1)"
    elif choice == 2:
        # (k-1)x + 3y = 3 ; x + (k+1)y = 1
        # delta=(k-1)(k+1)-3=k^2-4=(k-2)(k+2)
        # dx=3(k+1)-3=3k ; dy=(k-1)-3=k-4
        text = (
            r"已知聯立方程式 \(\left\{\begin{array}{l} (k-1)x+3y=3 \\ x+(k+1)y=1 \end{array}\right.\) "
            "恰有一組解，求k的範圍及聯立方程式的解（以k表示）。"
        )
        excluded = [-2, 2]
        x_expr = r"\frac{3k}{(k-2)(k+2)}"
        y_expr = r"\frac{k-4}{(k-2)(k+2)}"
        x_plain = "3k/((k-2)(k+2))"
        y_plain = "(k-4)/((k-2)(k+2))"
        delta = r"(k-2)(k+2)"
    else:
        # (k+3)x - y = 1 ; 2x + (k-2)y = 2
        # delta=(k+3)(k-2)+2=k^2+k-4
        text = (
            r"已知聯立方程式 \(\left\{\begin{array}{l} kx+2y=1 \\ 2x+(k+3)y=k+3 \end{array}\right.\) "
            "恰有一組解，求k的範圍及聯立方程式的解（以k表示）。"
        )
        # delta = k(k+3)-4 = k^2+3k-4=(k+4)(k-1)
        # dx = (k+3) - 2(k+3) = -(k+3)
        # dy = k(k+3) - 2 = k^2+3k-2
        excluded = [-4, 1]
        x_expr = r"\frac{-(k+3)}{(k+4)(k-1)}"
        y_expr = r"\frac{k^2+3k-2}{(k+4)(k-1)}"
        x_plain = "-(k+3)/((k+4)(k-1))"
        y_plain = "(k^2+3k-2)/((k+4)(k-1))"
        delta = r"(k+4)(k-1)"
    solution = [
        rf"係數行列式為 \(\Delta={delta}\)。",
        "恰有一組解時，係數行列式不為零，因此 " + exclusions_display(excluded) + "。",
        rf"此時 \(x={x_expr}\)，\(y={y_expr}\)。",
        "表示式即使可以約去公因式，原來使行列式為零的 k 仍須排除。",
    ]
    return symbolic_question("ex8", seed, text, excluded, x_expr, y_expr, x_plain, y_plain, solution)


def build_pr8(seed):
    choice = seed % 4
    if choice == 0:
        text = tidy_original("pr8")
        excluded = [-2, 5]
        x_expr = y_expr = r"\frac{2}{k+2}"
        x_plain = y_plain = "2/(k+2)"
        delta = r"(5-k)(k+2)"
    elif choice == 1:
        # x + k y = 1 ; (k+1) x + 2 y = k+1
        # delta = 2 - k(k+1) = -(k^2+k-2)=-(k+2)(k-1)
        # dx = 2 - k(k+1) = delta, so x=1
        # dy = (k+1) - (k+1) = 0
        text = (
            r"已知聯立方程式 \(\left\{\begin{array}{l} x+ky=1 \\ (k+1)x+2y=k+1 \end{array}\right.\) "
            "恰有一組解，求k的範圍及聯立方程式的解（以k表示）。"
        )
        excluded = [-2, 1]
        x_expr, y_expr = "1", "0"
        x_plain, y_plain = "1", "0"
        delta = r"-(k+2)(k-1)"
    elif choice == 2:
        # 3x + k y = 3 ; (k-1)x + 4y = 4
        # delta = 12 - k(k-1) = -(k^2 - k - 12)=-(k-4)(k+3)
        # dx = 12 - 4k = 4(3-k)
        # dy = 12 - 3(k-1) = 15 - 3k = 3(5-k)
        text = (
            r"已知聯立方程式 \(\left\{\begin{array}{l} 3x+ky=3 \\ (k-1)x+4y=4 \end{array}\right.\) "
            "恰有一組解，求k的範圍及聯立方程式的解（以k表示）。"
        )
        excluded = [-3, 4]
        x_expr = r"\frac{4(3-k)}{(4-k)(k+3)}"
        y_expr = r"\frac{3(5-k)}{(4-k)(k+3)}"
        x_plain = "4(3-k)/((4-k)(k+3))"
        y_plain = "3(5-k)/((4-k)(k+3))"
        delta = r"(4-k)(k+3)"
    else:
        # (k+2)x + y = 2 ; 3x + (k-2)y = 3
        # delta=(k+2)(k-2)-3=k^2-7
        text = (
            r"已知聯立方程式 \(\left\{\begin{array}{l} (k-2)x+2y=k-2 \\ x+ky=1 \end{array}\right.\) "
            "恰有一組解，求k的範圍及聯立方程式的解（以k表示）。"
        )
        # delta=(k-2)k - 2 = k^2 - 2k - 2
        # roots 1 ± sqrt(3), irrational. Avoid; use another.
        # (k+1)x + 2y = 1 ; 2x + (k+1)y = 1
        text = (
            r"已知聯立方程式 \(\left\{\begin{array}{l} (k+1)x+2y=1 \\ 2x+(k+1)y=1 \end{array}\right.\) "
            "恰有一組解，求k的範圍及聯立方程式的解（以k表示）。"
        )
        # delta=(k+1)^2-4=(k+1-2)(k+1+2)=(k-1)(k+3)
        # dx=(k+1)-2=k-1
        # dy=(k+1)-2=k-1
        excluded = [-3, 1]
        x_expr = y_expr = r"\frac{1}{k+3}"
        x_plain = y_plain = "1/(k+3)"
        delta = r"(k-1)(k+3)"
    solution = [
        rf"係數行列式為 \(\Delta={delta}\)。",
        "恰有一組解時 " + exclusions_display(excluded) + "。",
        rf"解為 \(x={x_expr}\)，\(y={y_expr}\)。",
        "化簡時約去的因式所對應的 k 值仍在排除範圍內。",
    ]
    return symbolic_question("pr8", seed, text, excluded, x_expr, y_expr, x_plain, y_plain, solution)


def build_q4(seed):
    choice = seed % 4
    if choice == 0:
        text = tidy_original("q4")
        excluded = [-3, 0]
        x_expr, y_expr = r"\frac{1}{k}", "-2"
        x_plain, y_plain = "1/k", "-2"
        delta = r"-k(k+3)"
    elif choice == 1:
        # k x + 2 y = 2 ; x - k y = 1
        # delta = -k^2 - 2 = -(k^2+2) never zero. Skip.
        # kx - y = 1 ; 2kx + (k+1)y = k
        text = (
            r"已知聯立方程式 \(\left\{\begin{array}{l} kx-y=1 \\ 2kx+(k+1)y=k \end{array}\right.\) "
            "恰有一組解，求k的範圍及聯立方程式的解（以k表示）。"
        )
        # delta = k(k+1) + 2k = k^2 + 3k = k(k+3)
        # dx = k+1 + k = 2k+1
        # dy = k^2 - 2k
        excluded = [-3, 0]
        x_expr = r"\frac{2k+1}{k(k+3)}"
        y_expr = r"\frac{k-2}{k+3}"
        x_plain = "(2k+1)/(k(k+3))"
        y_plain = "(k-2)/(k+3)"
        delta = r"k(k+3)"
    elif choice == 2:
        text = (
            r"已知聯立方程式 \(\left\{\begin{array}{l} (k+2)x+y=1 \\ kx+(k-1)y=k \end{array}\right.\) "
            "恰有一組解，求k的範圍及聯立方程式的解（以k表示）。"
        )
        # delta=(k+2)(k-1)-k=k^2+k-2-k=k^2-2=(k-sqrt2)... irrational
        # use: (k-1)x + y = 2 ; kx + 2y = 4? coincident
        text = (
            r"已知聯立方程式 \(\left\{\begin{array}{l} kx+2y=-2 \\ (k+1)x+3y=-1 \end{array}\right.\) "
            "恰有一組解，求k的範圍及聯立方程式的解（以k表示）。"
        )
        # delta = 3k - 2(k+1) = k - 2
        # dx = -6 - 2(-1) = -4
        # dy = k(-1) - (-2)(k+1) = -k + 2k + 2 = k+2
        excluded = [2]
        x_expr = r"\frac{-4}{k-2}"
        y_expr = r"\frac{k+2}{k-2}"
        x_plain = "-4/(k-2)"
        y_plain = "(k+2)/(k-2)"
        delta = r"k-2"
    else:
        text = (
            r"已知聯立方程式 \(\left\{\begin{array}{l} (k-4)x+y=3 \\ 2x+ky=k \end{array}\right.\) "
            "恰有一組解，求k的範圍及聯立方程式的解（以k表示）。"
        )
        # delta = k(k-4) - 2 = k^2 - 4k - 2 irrational roots
        text = (
            r"已知聯立方程式 \(\left\{\begin{array}{l} (k+1)x-y=2 \\ 3x+(k-3)y=3 \end{array}\right.\) "
            "恰有一組解，求k的範圍及聯立方程式的解（以k表示）。"
        )
        # delta = (k+1)(k-3)+3 = k^2 - 2k
        excluded = [0, 2]
        # dx = 2(k-3)+3 = 2k-3
        # dy = 3(k+1)-6 = 3k-3
        x_expr = r"\frac{2k-3}{k(k-2)}"
        y_expr = r"\frac{3(k-1)}{k(k-2)}"
        x_plain = "(2k-3)/(k(k-2))"
        y_plain = "3(k-1)/(k(k-2))"
        delta = r"k(k-2)"
    solution = [
        rf"係數行列式為 \(\Delta={delta}\)。",
        "恰有一組解的條件是 " + exclusions_display(excluded) + "。",
        rf"解為 \(x={x_expr}\)，\(y={y_expr}\)。",
        "即使表示式中的公因式可以約去，該因式為零的 k 仍不屬於恰有一組解的範圍。",
    ]
    return symbolic_question("q4", seed, text, excluded, x_expr, y_expr, x_plain, y_plain, solution)


def determinant_question(key, seed, entries, intro="求行列式 "):
    a, b, c, d = entries
    value = dm.det2(a, b, c, d)
    text = intro + dm.latex_det(a, b, c, d) + " 的值。"
    display = rf"\({dm.format_fraction(value)}\)"
    solution = [
        "利用行列式的列運算或行運算化簡，運算過程保留正負號。",
        rf"\(\left|\begin{{array}}{{cc}} {a} & {b} \\ {c} & {d} \end{{array}}\right|={dm.format_fraction(value)}\)。",
        "所求是有號的行列式值。",
    ]
    return base_question(
        key, seed, text, {"value": dm.format_plain(value)},
        [part("value", "行列式的值", "signed_number", "例如：整數，保留正負號")],
        solution, display,
        "下一步：利用提出公因數或列、行相加減化簡，並保留行列式的正負號。",
        parameters={"signed_determinant": dm.format_plain(value), "quantity": "signed_determinant"},
    )


def build_ex9(seed):
    variants = [
        (3696, 1863, 1234, 622),
        (2451, 1227, 1634, 818),
        (1875, 936, 625, 312),
        (3124, 1563, 1562, 781),
    ]
    return determinant_question("ex9", seed, _pick(seed, variants))


def build_pr9(seed):
    variants = [
        (4231, 4232, 4323, 4324),
        (2156, 2157, 2318, 2319),
        (507, 509, 611, 613),
        (1024, 1025, 1100, 1101),
    ]
    return determinant_question("pr9", seed, _pick(seed, variants))


def linear_combo(p, first, q, second):
    def term(coeff, symbol, first_term):
        coeff = F(coeff)
        if coeff == 0:
            return ""
        return dm._term(coeff, symbol, first_term)
    left = term(p, first, True)
    right = term(q, second, left == "")
    return (left + right) or "0"


def transformation_question(key, seed, given, columns, letters=("a", "b", "c", "d")):
    (p, q), (r, s) = columns
    transform = dm.det2(p, q, r, s)
    value = transform * F(given)
    top_left = linear_combo(p, "a", q, "b")
    top_right = linear_combo(r, "a", s, "b")
    bottom_left = linear_combo(p, "c", q, "d")
    bottom_right = linear_combo(r, "c", s, "d")
    text = (
        "已知 " + dm.latex_symbol_det("a", "b", "c", "d") + rf"\(={given}\)，求 "
        + dm.latex_symbol_det(top_left, top_right, bottom_left, bottom_right)
        + " 的值。"
    )
    display = rf"\({dm.format_fraction(value)}\)"
    solution = [
        "新行列式的兩行分別是原行列式兩行的線性組合。",
        rf"行變換的行列式為 \(\left|\begin{{array}}{{cc}} {dm.format_fraction(p)} & {dm.format_fraction(r)} \\ {dm.format_fraction(q)} & {dm.format_fraction(s)} \end{{array}}\right|={dm.format_fraction(transform)}\)。",
        rf"所求行列式為 \({dm.format_fraction(transform)}\times {given}={dm.format_fraction(value)}\)。",
        "結果保留正負號。",
    ]
    return base_question(
        key, seed, text, {"value": dm.format_plain(value)},
        [part("value", "行列式的值", "signed_number", "例如：整數，保留正負號")],
        solution, display,
        "下一步：把新行列式的兩行看成原行列式兩行的線性組合，再乘上原行列式的值。",
        parameters={
            "transformation_determinant": dm.format_plain(transform),
            "quantity": "column_transformation",
        },
    )


def build_ex10(seed):
    variants = [
        (3, ((3, 2), (5, -4))),
        (2, ((1, 3), (4, 1))),
        (-4, ((2, -1), (1, 3))),
        (5, ((-1, 2), (3, 1))),
    ]
    given, columns = _pick(seed, variants)
    return transformation_question("ex10", seed, given, columns)


def build_pr10(seed):
    variants = [
        (3, ((1, -2), (3, 4))),
        (4, ((2, 1), (-1, 3))),
        (-2, ((3, 1), (2, 5))),
        (6, ((1, 4), (2, -3))),
    ]
    given, columns = _pick(seed, variants)
    return transformation_question("pr10", seed, given, columns)


def build_q7(seed):
    variants = [
        (2, ((2, 5), (0, 4))),
        (3, ((1, 2), (4, 1))),
        (-3, ((2, -3), (1, 2))),
        (5, ((-2, 1), (3, 2))),
    ]
    given, columns = _pick(seed, variants)
    return transformation_question("q7", seed, given, columns)


def tf_payload(key, seed, statement, truth, explanation):
    choice = "○" if truth else "×"
    text = "下列敘述對的打「○」，錯的打「╳」。\n" + statement
    display = choice
    return base_question(
        key, seed, text, {"choice": choice},
        [part("choice", "判斷敘述", "true_false", "填 ○ 或 ╳")],
        [explanation, "依上式獨立判斷此敘述的正誤。"],
        display,
        "下一步：依題目寫出的式子自行計算，再判斷敘述是否成立。",
        parameters={"statement_truth": truth},
        true_false=True,
        answer_options=["○", "×"],
    )


def build_tf1(seed):
    # Equations x + 2y + p = 0, 4x + 5y + q = 0.
    # Claimed x = det([[u, 2],[v, 5]]) / det([[1, 2],[4, 5]]).
    variants = [
        (3, 6, 3, 6),
        (3, 6, -3, -6),
        (2, 1, 2, 1),
        (-1, 4, 1, -4),
        (5, 3, -5, -3),
    ]
    p, q, u, v = _pick(seed, variants)
    equations = [(1, 2, -p), (4, 5, -q)]
    x, y = dm.solve_unique(*equations[0], *equations[1])
    claimed_num = dm.det2(u, 2, v, 5)
    claimed_den = dm.det2(1, 2, 4, 5)
    claimed = claimed_num / claimed_den
    truth = claimed == x
    statement = (
        "聯立方程式 "
        + dm.latex_system([(1, 2, -p, "zero"), (4, 5, -q, "zero")])
        + " 的x之解為 "
        + rf"\(\frac{{{dm.latex_det(u, 2, v, 5)[2:-2]}}}{{{dm.latex_det(1, 2, 4, 5)[2:-2]}}}\)。"
    )
    if seed == 0:
        statement = ORIGINAL["tf1"].split("\n", 1)[1]
    explanation = (
        rf"移項後右側常數為 \({dm.format_fraction(-p)}\) 與 \({dm.format_fraction(-q)}\)。"
        rf"正確的 \(x={dm.format_fraction(x)}\)，題目所寫比值為 \({dm.format_fraction(claimed)}\)。"
    )
    return tf_payload("tf1", seed, statement, truth, explanation)


def build_tf2(seed):
    variants = [
        ([(3, -2, 1), (6, -4, 2)], "有無窮多組解"),
        ([(1, 2, 3), (2, 4, 5)], "有無窮多組解"),
        ([(2, 1, 4), (1, -1, 1)], "有無窮多組解"),
        ([(4, -2, 6), (2, -1, 3)], "有無窮多組解"),
        ([(1, 1, 2), (2, 2, 4)], "無解"),
        ([(3, 1, 2), (6, 2, 5)], "無解"),
    ]
    equations, claim = _pick(seed, variants)
    actual = dm.classify_system(*equations[0], *equations[1])
    claimed = {"有無窮多組解": "infinite", "無解": "none"}[claim]
    truth = actual == claimed
    if seed == 0:
        statement = ORIGINAL["tf2"].split("\n", 1)[1]
    else:
        statement = "聯立方程式 " + system_text(equations) + f" {claim}。"
    names = {"unique": "恰有一組解", "none": "無解", "infinite": "有無窮多組解"}
    explanation = f"依係數與常數項的比例，此聯立方程式{names[actual]}；敘述說它{claim}。"
    return tf_payload("tf2", seed, statement, truth, explanation)


def build_tf3(seed):
    variants = [
        ((4, 26, 6, 32), 2, (2, 13, 3, 16)),
        ((4, 26, 6, 32), 2, (2, 26, 3, 32)),
        ((6, 9, 8, 15), 3, (2, 3, 8, 15)),
        ((6, 9, 8, 15), 3, (2, 3, 8 // 1, 5)),
        ((10, 4, 15, 7), 5, (2, 4, 3, 7)),
        ((0, 0, 3, 5), 2, (0, 0, 3, 5)),
    ]
    left, factor, right = _pick(seed, variants)
    lv = dm.det2(*left)
    rv = F(factor) * dm.det2(*right)
    truth = lv == rv
    if seed == 0:
        statement = ORIGINAL["tf3"].split("\n", 1)[1]
    else:
        statement = (
            dm.latex_det(*left) + rf"\(={factor}\times\)" + dm.latex_det(*right)[2:-2] .join(["", ""])
        )
        statement = dm.latex_det(*left)[:-2] + rf"={factor}\times " + dm.latex_det(*right)[2:]
        # Ensure one math span.
        statement = r"\(" + dm.latex_det(*left)[2:-2] + rf"={factor}\times " + dm.latex_det(*right)[2:-2] + r"\)。"
    explanation = (
        rf"左邊行列式等於 \({dm.format_fraction(lv)}\)，右邊等於 \({dm.format_fraction(rv)}\)。"
    )
    return tf_payload("tf3", seed, statement, truth, explanation)


def build_tf4(seed):
    variants = [
        ("add", 5, 1),
        ("add", -3, 1),
        ("add", 2, 1),
        ("swap", 0, 1),
        ("scale", 4, 2),
        ("add", 0, 1),
    ]
    kind, multiple, factor = _pick(seed, variants)
    if seed == 0:
        statement = ORIGINAL["tf4"].split("\n", 1)[1]
        truth = True
        explanation = r"將第二行的 \(5\) 倍加到第一行，行列式不變，所以兩邊相等。"
    elif kind == "add":
        left = dm.latex_symbol_det(linear_combo(1, "a", multiple, "b"), "b", linear_combo(1, "c", multiple, "d"), "d")
        right = dm.latex_symbol_det("a", "b", "c", "d")
        statement = left[:-2] + "=" + right[2:] + "。"
        truth = True
        explanation = "把某一行的倍數加到另一行，行列式的值不變。"
    elif kind == "swap":
        left = dm.latex_symbol_det("b", "a", "d", "c")
        right = dm.latex_symbol_det("a", "b", "c", "d")
        statement = left[:-2] + "=" + right[2:] + "。"
        # Equal only when determinant is zero, not for all a,b,c,d.
        truth = False
        explanation = "兩行對調後行列式變號。敘述若對任意數都成立，就必須變號前後相等，這並不成立。"
    else:
        left = dm.latex_symbol_det(f"{factor}a", "b", f"{factor}c", "d")
        right = dm.latex_symbol_det("a", "b", "c", "d")
        statement = left[:-2] + "=" + right[2:] + "。"
        truth = factor == 1
        explanation = rf"第一行乘以 \({factor}\)，行列式也乘以 \({factor}\)。"
    return tf_payload("tf4", seed, statement, truth, explanation)


def build_tf5(seed):
    variants = [
        ((1, 1), (5, 3), False),
        ((2, 1), (1, 3), True),
        ((1, 4), (3, 2), False),
        ((3, 1), (2, 4), True),
        ((1, 2), (2, 4), False),
    ]
    a, b, absolute = _pick(seed, variants)
    signed = dm.det2(a[0], a[1], b[0], b[1])
    area = abs(signed)
    claimed = area if absolute else signed
    truth = claimed == area
    determinant = dm.latex_det(a[0], a[1], b[0], b[1])
    if absolute:
        claimed_text = r"\(\left|" + determinant[2:-2] + r"\right|\)"
    else:
        claimed_text = determinant
    statement = (
        f"由向量 {vector_text('a', *a)} 與 {vector_text('b', *b)} 所決定的平行四邊形面積為 "
        + claimed_text + "。"
    )
    if seed == 0:
        statement = ORIGINAL["tf5"].split("\n", 1)[1]
    explanation = (
        rf"行列式為 \({dm.format_fraction(signed)}\)，平行四邊形面積為其絕對值 \({dm.format_fraction(area)}\)。"
    )
    return tf_payload("tf5", seed, statement, truth, explanation)


def build_q1(seed):
    variants = [
        (
            [(1, 2, 4), (3, -2, -12)],
            [(1, 2, 4), (2, 4, 6)],
            [(1, 2, 4), (2, 4, 8)],
        ),
        (
            equations_from_solution(2, 1, 1, -1, 3, 1),
            [(2, -1, 3), (4, -2, 1)],
            [(2, -1, 3), (4, -2, 6)],
        ),
        (
            equations_from_solution(1, 3, 2, 1, -1, 4),
            [(3, 1, 5), (-6, -2, 2)],
            [(3, 1, 5), (-6, -2, -10)],
        ),
        (
            equations_from_solution(4, -1, 1, 2, 1, -5),
            [(1, -4, 2), (3, -12, 5)],
            [(1, -4, 2), (3, -12, 6)],
        ),
    ]
    unique, none, infinite = _pick(seed, variants)
    if dm.classify_system(*unique[0], *unique[1]) != "unique":
        raise ValueError("q1 first part")
    if dm.classify_system(*none[0], *none[1]) != "none":
        raise ValueError("q1 second part")
    if dm.classify_system(*infinite[0], *infinite[1]) != "infinite":
        raise ValueError("q1 third part")
    x, y = dm.solve_unique(*unique[0], *unique[1])
    a, b, c = map(F, infinite[0])
    if b != 0:
        y_const, y_coeff = c / b, -a / b
        x_text, y_text = "t", dm.format_affine(y_const, y_coeff, "t")
        x_plain, y_plain = "t", _plain_affine(y_const, y_coeff, "t")
    else:
        x_text, y_text = dm.format_affine(c / a, 0, "t"), "t"
        x_plain, y_plain = dm.format_plain(c / a), "t"
    if seed == 0:
        text = tidy_original("q1")
        x_text, y_text = "4-2t", "t"
        x_plain, y_plain = "4-2t", "t"
    else:
        text = (
            "解下列各聯立方程式：\n"
            + "(1) " + system_text(unique) + "。\n"
            + "(2) " + system_text(none) + "。\n"
            + "(3) " + system_text(infinite) + "。"
        )
    display = (
        rf"(1) \((x,y)={point(x, y)}\)" + "\n"
        + "(2) 無解\n"
        + "(3) " + family_display(x_text, y_text)
    )
    solution = [
        rf"(1) 兩式係數不成比例，恰有一組解 \((x,y)={point(x, y)}\)。",
        "(2) 係數成比例，常數項不成同一比例，無解。",
        "(3) 兩式成同一比例，有無窮多組解，完整解為 " + family_display(x_text, y_text) + "。",
    ]
    parts = [
        part("p1_x", "(1) x 的值", "number", "例如：整數或分數"),
        part("p1_y", "(1) y 的值", "number", "例如：整數或分數"),
        part("p2", "(2) 的解", "no_solution", "無解"),
        part("p3_x", "(3) x 以參數表示，例如 x(t)", "family_x", "以參數表示 x", family="p3"),
        part("p3_y", "(3) y 以參數表示，例如 y(t)", "family_y", "以參數表示 y", family="p3"),
    ]
    answer = {
        "p1_x": dm.format_plain(x),
        "p1_y": dm.format_plain(y),
        "p2": "無解",
        "p3_x": x_plain,
        "p3_y": y_plain,
    }
    return base_question(
        "q1", seed, text, answer, parts, solution, display,
        "下一步：逐一比較各組方程式的係數比例與常數項比例，分辨唯一解、無解與無窮多組解。",
        parameters={
            "families": {
                "p3": {
                    "equations": [[dm.format_plain(v) for v in row] for row in infinite],
                    "classification": "infinite",
                }
            },
            "no_solution_parts": ["p2"],
        },
        input_layout={
            "p3": {
                "kind": "parametric_pair",
                "fields": [
                    {"key": "p3_x", "label": "(3) x(t)"},
                    {"key": "p3_y", "label": "(3) y(t)"},
                ],
            }
        },
    )


def build_q2(seed):
    variants = [
        ([(1, -4, 11), (4, 3, 6)], [(23, 35, -32), (32, 53, -23)], True),
        (equations_from_solution(2, 3, 1, -2, 1, 4), equations_from_solution(5, 1, 2, 3, -1, 2), True),
        (equations_from_solution(3, -1, 4, 2, 2, -3), equations_from_solution(7, 2, 1, 5, 3, 1), False),
        (equations_from_solution(1, 5, 3, 4, 6, -2), equations_from_solution(4, -3, 2, 1, 1, 7), True),
    ]
    first, second, zero_form = _pick(seed, variants)
    x1, y1 = dm.solve_unique(*first[0], *first[1])
    x2, y2 = dm.solve_unique(*second[0], *second[1])
    second_text = dm.latex_system([(a, b, c, "zero") for a, b, c in second]) if zero_form else system_text(second)
    if seed == 0:
        text = tidy_original("q2")
    else:
        text = (
            "使用克拉瑪公式，解下列各二元一次聯立方程式：\n"
            + "(1) " + system_text(first) + "。\n"
            + "(2) " + second_text + "。"
        )
    display = rf"(1) \((x,y)={point(x1, y1)}\)" + "\n" + rf"(2) \((x,y)={point(x2, y2)}\)"
    solution = []
    for index, equations, (x, y) in ((1, first, (x1, y1)), (2, second, (x2, y2))):
        (a1, b1, c1), (a2, b2, c2) = equations
        delta = dm.det2(a1, b1, a2, b2)
        dx = dm.det2(c1, b1, c2, b2)
        dy = dm.det2(a1, c1, a2, c2)
        solution.append(
            rf"({index}) 若常數項寫在等號左邊，先移到右邊。"
            rf"\(\Delta={dm.format_fraction(delta)}\)，\(\Delta_x={dm.format_fraction(dx)}\)，\(\Delta_y={dm.format_fraction(dy)}\)，"
            rf"所以 \((x,y)={point(x, y)}\)。"
        )
    parts = [
        part("p1_x", "(1) x 的值", "number", "例如：整數或分數"),
        part("p1_y", "(1) y 的值", "number", "例如：整數或分數"),
        part("p2_x", "(2) x 的值", "number", "例如：整數或分數"),
        part("p2_y", "(2) y 的值", "number", "例如：整數或分數"),
    ]
    answer = {
        "p1_x": dm.format_plain(x1), "p1_y": dm.format_plain(y1),
        "p2_x": dm.format_plain(x2), "p2_y": dm.format_plain(y2),
    }
    return base_question(
        "q2", seed, text, answer, parts, solution, display,
        "下一步：先把方程式整理成未知數在左、常數在右，再用克拉瑪公式。",
    )


def build_q5(seed):
    if seed == 0:
        parallel, coincident = F(-3, 2), F(2)
        lines = lambda k: ((F(2), k, k + 2), (2 * k - 1, F(3), 3 * k))
        text = tidy_original("q5")
    else:
        coincident, parallel, A = parameter_variant(seed)
        lines = lambda k: parameter_line_rows(k, coincident, parallel, A)
        first, second = parameter_lines_latex(coincident, parallel, A)
        first = r"\(" + first + r"\)"
        second = r"\(" + second + r"\)"
    if line_relation(*lines(parallel)) != "parallel":
        raise ValueError("parallel value is not distinct parallel")
    if line_relation(*lines(coincident)) != "coincident":
        raise ValueError("coincident value is not coincident")
    if seed != 0:
        text = (
            f"設兩直線 {first} 與 {second}。\n"
            "(1) 已知此兩直線平行，求k的值。\n"
            "(2) 已知此兩直線重合，求k的值。"
        )
    display = (
        rf"(1) \(k={dm.format_fraction(parallel)}\)" + "\n"
        + rf"(2) \(k={dm.format_fraction(coincident)}\)"
    )
    solution = [
        "兩直線平行或重合時，係數行列式為零。",
        rf"(1) 不重合且平行時，\(k={dm.format_fraction(parallel)}\)。",
        rf"(2) 兩直線重合時，\(k={dm.format_fraction(coincident)}\)。",
        "兩小題的條件不同，答案不可互換。",
    ]
    return base_question(
        "q5", seed, text,
        {"parallel": dm.format_plain(parallel), "coincident": dm.format_plain(coincident)},
        [
            part("parallel", "(1) 兩直線平行時的 k", "number", "例如：整數或分數"),
            part("coincident", "(2) 兩直線重合時的 k", "number", "例如：整數或分數"),
        ],
        solution, display,
        "下一步：由係數行列式找出候選值，再比較常數項比例，區分不重合的平行與重合。",
    )


def build_q6(seed):
    variants = [
        ((21, 35, 34, 51), (108, 109, 110, 111)),
        ((15, 25, 22, 37), (45, 46, 47, 48)),
        ((12, 18, 20, 27), (73, 74, 75, 76)),
        ((32, 20, 18, 15), (201, 203, 204, 206)),
    ]
    first, second = _pick(seed, variants)
    v1, v2 = dm.det2(*first), dm.det2(*second)
    if seed == 0:
        text = tidy_original("q6")
    else:
        text = (
            "求下列各行列式的值：\n"
            + "(1) " + dm.latex_det(*first) + "。\n"
            + "(2) " + dm.latex_det(*second) + "。"
        )
    display = rf"(1) \({dm.format_fraction(v1)}\)" + "\n" + rf"(2) \({dm.format_fraction(v2)}\)"
    solution = [
        rf"(1) 行列式的值為 \({dm.format_fraction(v1)}\)。",
        rf"(2) 行列式的值為 \({dm.format_fraction(v2)}\)。",
        "兩小題都求有號的行列式。",
    ]
    return base_question(
        "q6", seed, text,
        {"p1": dm.format_plain(v1), "p2": dm.format_plain(v2)},
        [
            part("p1", "(1) 行列式的值", "signed_number", "例如：整數，保留正負號"),
            part("p2", "(2) 行列式的值", "signed_number", "例如：整數，保留正負號"),
        ],
        solution, display,
        "下一步：利用行列式性質化簡，結果保留正負號。",
        parameters={"quantity": "signed_determinant"},
    )


def build_q8(seed):
    variants = [
        (2, 3, 4, 2, 3),
        (3, -2, 5, 1, 2),
        (-1, 4, 2, 3, 1),
        (5, 1, -3, 2, 4),
    ]
    dab, dbc, dca, by_coeff, c_coeff = _pick(seed, variants)
    # a_i x + by_coeff b_i y + c_coeff c_i = 0
    delta = F(by_coeff) * F(dab)
    if delta == 0:
        raise ValueError("singular")
    # det(c, b) = -det(b, c), and det(a, c) = -det(c, a).
    # Moving the constant terms to the right gives the positive products below.
    dx = F(c_coeff) * F(by_coeff) * F(dbc)
    dy = F(c_coeff) * F(dca)
    x, y = dx / delta, dy / delta
    if seed == 0:
        text = tidy_original("q8")
    else:
        text = (
            "已知 "
            + dm.latex_symbol_det("a_1", "b_1", "a_2", "b_2")[:-2] + rf"={dab}\)，"
            + dm.latex_symbol_det("b_1", "c_1", "b_2", "c_2")[:-2] + rf"={dbc}\)，"
            + dm.latex_symbol_det("c_1", "a_1", "c_2", "a_2")[:-2] + rf"={dca}\)，"
            + "求聯立方程式\n"
            + r"\(\left\{\begin{array}{l} "
            + "a_1x" + dm._term(by_coeff, "b_1y", False) + dm._term(c_coeff, "c_1", False) + "=0"
            + r" \\ "
            + "a_2x" + dm._term(by_coeff, "b_2y", False) + dm._term(c_coeff, "c_2", False) + "=0"
            + r" \end{array}\right.\) 的解。"
        )
    display = rf"\((x,y)={point(x, y)}\)"
    solution = [
        "把常數項移到等號右邊，再用已知的三個行列式表示克拉瑪公式中的行列式。",
        rf"\(\Delta={dm.format_fraction(delta)}\)，\(\Delta_x={dm.format_fraction(dx)}\)，\(\Delta_y={dm.format_fraction(dy)}\)。",
        rf"所以 \((x,y)={point(x, y)}\)。",
        "行列式的行順序決定正負號。",
    ]
    return base_question(
        "q8", seed, text,
        {"x": dm.format_plain(x), "y": dm.format_plain(y)},
        [
            part("x", "x 的值", "number", "例如：整數或分數"),
            part("y", "y 的值", "number", "例如：整數或分數"),
        ],
        solution, display,
        "下一步：將常數項移項，並依行列式的行順序使用已知的行列式值。",
    )


def combination_vector(p, q, first, second):
    return linear_combo(p, first, q, second)


def build_q9(seed):
    variants = [
        (3, (3, 1), (1, -1)),
        (5, (2, 1), (1, 3)),
        (4, (1, -2), (3, 1)),
        (2, (4, 1), (-1, 2)),
    ]
    area, first, second = _pick(seed, variants)
    transform = dm.det2(first[0], first[1], second[0], second[1])
    result = abs(transform) * F(area)
    left = combination_vector(first[0], first[1], r"\vec{u}", r"\vec{v}")
    right = combination_vector(second[0], second[1], r"\vec{u}", r"\vec{v}")
    if seed == 0:
        text = ORIGINAL["q9"]
    else:
        text = (
            r"已知由向量 \(\vec{u}=\left(a, b\right)\) 與 \(\vec{v}=\left(c, d\right)\) "
            + rf"所決定的平行四邊形面積為{area}，求由向量 \({left}\) 與 \({right}\) 所決定的平行四邊形面積。"
        )
    display = rf"\({dm.format_fraction(result)}\)"
    solution = [
        rf"線性組合的變換行列式為 \({dm.format_fraction(transform)}\)。",
        rf"新面積為 \(\left|{dm.format_fraction(transform)}\right|\times {area}={dm.format_fraction(result)}\)。",
        "面積不為負數。",
    ]
    return base_question(
        "q9", seed, text, {"area": dm.format_plain(result)},
        [part("area", "平行四邊形面積", "area", "例如：非負的數")],
        solution, display,
        "下一步：求線性組合的變換行列式，取絕對值後乘上原來的面積。",
        parameters={"transformation_determinant": dm.format_plain(transform), "quantity": "area"},
    )


def build_q10(seed):
    variants = [
        (100, 2, 3),
        (20, 2, 3),
        (30, 3, 2),
        (50, 3, 2),
    ]
    transfer, donkey_factor, mule_factor = _pick(seed, variants)
    # D + transfer = donkey_factor * (M - transfer)
    # M + transfer = mule_factor * (D - transfer)
    # D - donkey_factor M = -transfer - donkey_factor*transfer
    # -mule_factor D + M = -transfer - mule_factor*transfer
    equations = [
        (1, -donkey_factor, -transfer - donkey_factor * transfer),
        (-mule_factor, 1, -transfer - mule_factor * transfer),
    ]
    donkey, mule = dm.solve_unique(*equations[0], *equations[1])
    if donkey <= transfer or mule <= transfer:
        raise ValueError("weights must exceed transferred amount")
    if seed == 0:
        text = ORIGINAL["q10"]
    else:
        text = (
            "驢與騾身上各背著重物，牠們互相埋怨，"
            rf"驢對騾說：「只要把你所背的重量給我{transfer}公斤，我所背的重量就是你的{donkey_factor}倍。」"
            rf"騾回答說：「不錯，可是如果你背的重量給我{transfer}公斤，我背的重量就是你的{mule_factor}倍。」"
            "請問：驢與騾各背了多少公斤的重物？"
        )
    display = rf"驢 \( {dm.format_fraction(donkey)} \) 公斤，騾 \( {dm.format_fraction(mule)} \) 公斤".replace(r"\( ", r"\(").replace(r" \)", r"\)")
    solution = [
        rf"設驢背 \(D\) 公斤，騾背 \(M\) 公斤。",
        rf"由驢的話，\(D+{transfer}={donkey_factor}(M-{transfer})\)。",
        rf"由騾的話，\(M+{transfer}={mule_factor}(D-{transfer})\)。",
        rf"解得驢背 \({dm.format_fraction(donkey)}\) 公斤，騾背 \({dm.format_fraction(mule)}\) 公斤。",
    ]
    return base_question(
        "q10", seed, text,
        {"donkey": dm.format_plain(donkey), "mule": dm.format_plain(mule)},
        [
            part("donkey", "驢所背的重量，單位：公斤", "number", "例如：正整數，可附單位「公斤」"),
            part("mule", "騾所背的重量，單位：公斤", "number", "例如：正整數，可附單位「公斤」"),
        ],
        solution, display,
        "下一步：分別設驢與騾所背的重量，依兩句話列出轉移重量後的關係。",
    )


BUILDERS = {
    "ex1": build_ex1, "pr1": build_pr1, "ex2": build_ex2, "pr2": build_pr2,
    "ex3": build_ex3, "pr3": build_pr3, "ex4": build_ex4, "pr4": build_pr4,
    "ex5": build_ex5, "pr5": build_pr5, "ex6": build_ex6, "pr6": build_pr6,
    "ex7": build_ex7, "pr7": build_pr7, "ex8": build_ex8, "pr8": build_pr8,
    "ex9": build_ex9, "pr9": build_pr9, "ex10": build_ex10, "pr10": build_pr10,
    "tf1": build_tf1, "tf2": build_tf2, "tf3": build_tf3, "tf4": build_tf4, "tf5": build_tf5,
    "q1": build_q1, "q2": build_q2, "q3": build_q3, "q4": build_q4, "q5": build_q5,
    "q6": build_q6, "q7": build_q7, "q8": build_q8, "q9": build_q9, "q10": build_q10,
}


def build(key, seed, reviewed_source=None, figure_loader=None):
    seed = validate_seed(seed)
    if key not in BUILDERS:
        raise ValueError("unknown U10 source")
    if key == "pr4":
        question = build_pr4(seed, figure_loader=figure_loader)
    else:
        question = BUILDERS[key](seed)
    if reviewed_source is not None:
        if reviewed_source.get("problem_text") != ORIGINAL[key]:
            raise ValueError("reviewed source wording changed")
    return question


def wrong_answer_feedback(question):
    display = question["display_answer"]
    return {
        "feedback_answer": display,
        "message": "參考答案：" + display,
        "reference_solution": list(question["reference_solution"]),
    }
