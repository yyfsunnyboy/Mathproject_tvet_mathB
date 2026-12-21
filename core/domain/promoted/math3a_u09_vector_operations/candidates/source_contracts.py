"""Exact Unit 9 source contracts and deterministic candidate generation.

Seed 0 preserves the official Stage 1 wording and the independent audit.
Figure-dependent items and proofs stay on the original source.
Text-only items may use finite variants whose answers are recomputed exactly.
"""
from __future__ import annotations

from base64 import b64encode
from fractions import Fraction
from hashlib import sha256

from . import domain

SKILL_DOT = "gh_VectorDotProduct"
SKILL_PROJ = "gh_OrthogonalProjection"
SKILL_CAUCHY = "gh_CauchySchwarzInequality"
SKILL_ANGLE = "gh_AngleBetweenTwoLines"

SOURCE_SHA256 = "8044a25b0acdcb8798d9e6b4a7f9969e64ea0cf434841d60759b528143759b49"

ORDER = (
    "pr1", "ex1", "pr2", "ex2", "pr3", "ex3", "pr4", "ex4", "pr5", "ex5",
    "pr6", "pr7", "ex6", "pr8", "ex7", "pr9", "ex8", "pr10", "ex9", "pr11",
    "ex10", "pr12", "ex11", "pr13", "ex12", "pr14", "pr15", "ex13", "pr16",
    "tf1", "tf2", "tf3", "tf4",
    "q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8", "q9",
    "q10", "q11", "q12", "q13", "q14",
)
WORKSHEET = (
    "tf1", "tf2", "tf3", "tf4",
    "q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8", "q9",
    "q10", "q11", "q12", "q13", "q14",
)

SOURCE_IDS = {
    "pr1": 2101662, "ex1": 2101649, "pr2": 2101663, "ex2": 2101650, "pr3": 2101664,
    "ex3": 2101651, "pr4": 2101665, "ex4": 2101652, "pr5": 2101666, "ex5": 2101653,
    "pr6": 2101667, "pr7": 2101668, "ex6": 2101654, "pr8": 2101669, "ex7": 2101655,
    "pr9": 2101670, "ex8": 2101656, "pr10": 2101671, "ex9": 2101657, "pr11": 2101672,
    "ex10": 2101658, "pr12": 2101673, "ex11": 2101659, "pr13": 2101674, "ex12": 2101660,
    "pr14": 2101675, "pr15": 2101676, "ex13": 2101661, "pr16": 2101677,
    "tf1": 2101678, "tf2": 2101679, "tf3": 2101680, "tf4": 2101681,
    "q1": 2101682, "q2": 2101683, "q3": 2101684, "q4": 2101685, "q5": 2101686,
    "q6": 2101687, "q7": 2101688, "q8": 2101689, "q9": 2101690,
    "q10": 2101691, "q11": 2101692, "q12": 2101693, "q13": 2101694, "q14": 2101695,
}

LABELS = {
    **{f"ex{i}": f"例題{i}" for i in range(1, 14)},
    **{f"pr{i}": f"隨堂練習{i}" for i in range(1, 17)},
    **{f"tf{i}": f"9習題 觀念澄清{i}" for i in range(1, 5)},
    **{f"q{i}": f"9習題 基礎題{i}" for i in range(1, 10)},
    **{f"q{i}": f"9習題 進階題{i}" for i in range(10, 15)},
}

SOURCE_TYPES = {
    **{f"ex{i}": "textbook_example" for i in range(1, 14)},
    **{f"pr{i}": "in_class_practice" for i in range(1, 17)},
    **{f"tf{i}": "chapter_exercise" for i in range(1, 5)},
    **{f"q{i}": "basic_exercise" for i in range(1, 10)},
    **{f"q{i}": "advanced_exercise" for i in range(10, 15)},
}

OWNERS = {
    "pr1": SKILL_DOT, "ex1": SKILL_DOT, "pr2": SKILL_DOT, "ex2": SKILL_DOT, "pr3": SKILL_DOT,
    "ex3": SKILL_DOT, "pr4": SKILL_DOT, "ex4": SKILL_DOT, "pr5": SKILL_DOT, "ex5": SKILL_DOT,
    "pr6": SKILL_DOT, "pr7": SKILL_DOT, "ex6": SKILL_DOT, "pr8": SKILL_DOT,
    "tf1": SKILL_DOT, "tf2": SKILL_DOT,
    "q1": SKILL_DOT, "q2": SKILL_DOT, "q3": SKILL_DOT, "q4": SKILL_DOT,
    "q10": SKILL_DOT, "q11": SKILL_DOT, "q12": SKILL_DOT,
    "ex7": SKILL_PROJ, "pr9": SKILL_PROJ, "ex8": SKILL_PROJ, "pr10": SKILL_PROJ,
    "ex9": SKILL_PROJ, "pr11": SKILL_PROJ, "tf4": SKILL_PROJ,
    "q5": SKILL_PROJ, "q6": SKILL_PROJ, "q7": SKILL_PROJ, "q14": SKILL_PROJ,
    "ex10": SKILL_CAUCHY, "pr12": SKILL_CAUCHY, "ex11": SKILL_CAUCHY, "pr13": SKILL_CAUCHY,
    "ex12": SKILL_CAUCHY, "pr14": SKILL_CAUCHY, "tf3": SKILL_CAUCHY,
    "q8": SKILL_CAUCHY, "q13": SKILL_CAUCHY,
    "pr15": SKILL_ANGLE, "ex13": SKILL_ANGLE, "pr16": SKILL_ANGLE, "q9": SKILL_ANGLE,
}

INHERITED_LINKS = {
    "pr1": None, "pr2": "例題2", "pr3": "例題3", "pr4": "例題4", "pr5": "例題5",
    "pr6": "例題6", "pr7": None, "pr8": "例題8", "pr9": "例題9", "pr10": "例題10",
    "pr11": "例題11", "pr12": "例題12", "pr13": "例題13", "pr14": "例題13",
    "pr15": None, "pr16": "例題13",
}
PEDAGOGICAL_LINKS = {
    "pr1": "例題1", "pr2": "例題1", "pr3": "例題2", "pr4": "例題3", "pr5": "例題4",
    "pr6": "例題5", "pr7": "例題5", "pr8": "例題6", "pr9": "例題7", "pr10": "例題8",
    "pr11": "例題9", "pr12": "例題10", "pr13": "例題11", "pr14": "例題12",
    "pr15": "例題13", "pr16": "例題13",
}

OPERATIONS = {
    "pr1": "m3a_u09_square_directed_vector_angles",
    "ex1": "m3a_u09_dot_from_lengths_and_included_angle",
    "pr2": "m3a_u09_diagram_tail_to_head_angle_dot",
    "ex2": "m3a_u09_triangle_side_lengths_directed_dots",
    "pr3": "m3a_u09_parallelogram_directed_dots",
    "ex3": "m3a_u09_component_dot_and_angle",
    "pr4": "m3a_u09_point_displacements_dot_and_angle",
    "ex4": "m3a_u09_dot_expansion_and_combination_length",
    "pr5": "m3a_u09_reverse_combination_length_to_dot_and_angle",
    "ex5": "m3a_u09_two_perpendicular_parameters",
    "pr6": "m3a_u09_perpendicular_parameter_with_k",
    "pr7": "m3a_u09_pentagon_positive_dot_multiselect",
    "ex6": "m3a_u09_diameter_right_angle_proof",
    "pr8": "m3a_u09_pythagorean_theorem_proof",
    "ex7": "m3a_u09_projection_vector_and_unsigned_length",
    "pr9": "m3a_u09_foot_projection_vector_and_length",
    "ex8": "m3a_u09_parallel_and_perpendicular_decomposition",
    "pr10": "m3a_u09_horizontal_vector_parallel_perpendicular_decomposition",
    "ex9": "m3a_u09_parent_force_direction_choice_and_weight",
    "pr11": "m3a_u09_three_monkey_force_sum_and_angle",
    "ex10": "m3a_u09_linear_constraint_weighted_square_minimum",
    "pr12": "m3a_u09_signed_linear_constraint_weighted_square_minimum",
    "ex11": "m3a_u09_circle_linear_maximum_and_minimum_points",
    "pr13": "m3a_u09_circle_difference_maximum_and_minimum_points",
    "ex12": "m3a_u09_ditch_area_relation_and_maximum_width",
    "pr14": "m3a_u09_semicircle_walking_running_maximum_time",
    "pr15": "m3a_u09_normal_vector_multiselect",
    "ex13": "m3a_u09_two_angles_between_lines",
    "pr16": "m3a_u09_radical_coefficient_line_angles",
    "tf1": "m3a_u09_tf_negative_dot_angle",
    "tf2": "m3a_u09_tf_component_perpendicular",
    "tf3": "m3a_u09_tf_cauchy_coefficient_order",
    "tf4": "m3a_u09_tf_projection_parallel_direction",
    "q1": "m3a_u09_regular_hexagon_directed_dots",
    "q2": "m3a_u09_three_points_dot_and_vertex_angle",
    "q3": "m3a_u09_combination_dot_and_length",
    "q4": "m3a_u09_subtracted_multiple_perpendicular_parameter",
    "q5": "m3a_u09_two_projection_conditions_recover_vector",
    "q6": "m3a_u09_named_parallel_and_perpendicular_components",
    "q7": "m3a_u09_pulley_equilibrium_angle",
    "q8": "m3a_u09_shifted_linear_maximum_and_minimum",
    "q9": "m3a_u09_two_cosines_of_line_angles",
    "q10": "m3a_u09_perpendicular_sum_dot_and_angle",
    "q11": "m3a_u09_symbolic_side_vector_and_right_angle_parameter",
    "q12": "m3a_u09_equilateral_section_coefficients_and_dot",
    "q13": "m3a_u09_parallel_line_maximum_distance",
    "q14": "m3a_u09_projection_coefficient_dot_length_and_perpendicular_parameter",
}

MANUAL = frozenset({"ex6", "pr8"})

FIGURES = {
    "pr1": [("2101662-1.png", "340b70f7567d75e381afcae5a949db1c3372853eb431f56076c0a3e4b5ede6a7")],
    "pr2": [("2101663-1.png", "663d0e9a9bb1786268cedc6457870639039593ea1f952a01d552835608c32128")],
    "pr3": [("2101664-1.png", "8e27cdb8935453111b1f2c313ce83d78ad4b9d9f50d4d7e382ead54df11af5dd")],
    "pr7": [("2101668-1.png", "01d78371606be5f5db1daf05d2a124009b4a4e37871730e1805b5a5a0802b004")],
    "ex6": [("2101654-1.png", "1e94019f5ab8a94215033613acc475bce70e1b8402a2235276cbfaee86101759")],
    "pr9": [("2101670-1.png", "5d9800b3734411a301fb1d08a505693cbc7baaf30c32f1e9d16c0333b6dc1b36")],
    "ex9": [("2101657-1.png", "0ae1069ccf424d0a2017a4acdf3fadbbe02d8503da35201de8e74009a5532c07")],
    "pr11": [("2101672-1.png", "9fd385cca6d961c428c310112e2a2967602e33495eb7379b278cea33e831b922")],
    "ex12": [("2101660-1.png", "c098df486400301991915050b3f6059a869c2f78e4adbbbc28985152d9d8f6e6")],
    "pr14": [("2101675-1.png", "bb8ca8a57970482bc0a8c3f66b9450283829650d4867497b780929df1fd29ffa")],
    "q1": [("2101682-1.png", "156a0ba84490afd4f942c409a7d28cfabbcb8b4137e45ea73fdbd6c1c2a663e6")],
    "q7": [("2101688-1.png", "c8b6b81008e8009433a5626e4ab43cd71ccd40df12848f2ac418d39c9337f5a1")],
}
SOURCE_FIGURES = dict(FIGURES)
FIGURE_DEPENDENT = frozenset(FIGURES)
FIXED = MANUAL | FIGURE_DEPENDENT

STAGES = {
    "pr1": "basic", "ex1": "basic", "pr2": "basic",
    "ex2": "advanced", "pr3": "advanced",
    "ex3": "basic", "pr4": "basic",
    "ex4": "advanced", "pr5": "advanced",
    "ex5": "basic", "pr6": "basic", "pr7": "advanced",
    "ex6": "reference", "pr8": "reference",
    "ex7": "basic", "pr9": "basic",
    "ex8": "advanced", "pr10": "advanced",
    "ex9": "advanced", "pr11": "advanced",
    "ex10": "basic", "pr12": "basic",
    "ex11": "basic", "pr13": "basic",
    "ex12": "advanced", "pr14": "advanced",
    "pr15": "basic", "ex13": "basic", "pr16": "advanced",
}
STAGES.update({key: "assessment" for key in WORKSHEET})

ORIGINAL = {
    "pr1": "如圖，已知四邊形ABCD為正方形，求向量 \\(\\overrightarrow{AB}\\) 與下列各向量的夾角：\n(1)\\(\\overrightarrow{AC}\\)。 (2)\\(\\overrightarrow{BD}\\)。 (3)\\(\\overrightarrow{CD}\\)。",
    "ex1": "已知向量 \\(\\vec{a}\\) 與 \\(\\vec{b}\\) 的夾角為120°，且 \\(\\left | { \\vec{a} } \\right |=2,\\ \\left | { \\vec{b} } \\right |=3\\)，求 \\(\\vec{a}\\ \\centerdot \\ \\vec{b}\\) 的值。",
    "pr2": "如圖，已知 \\(\\left | { \\vec{a} } \\right |=4,\\ \\left | { \\vec{b} } \\right |=5\\)，求 \\(\\vec{a}\\ \\centerdot \\ \\vec{b}\\) 的值。",
    "ex2": "已知△ABC的三邊長為 \\({\\overline{ AB }} =5,\\ {\\overline{ BC }} =6,\\ {\\overline{ CA }} =7\\)，求下列各值：\n(1)\\(\\overrightarrow{AB}\\ \\centerdot \\ \\overrightarrow{AC}\\)。 (2)\\(\\overrightarrow{AB}\\ \\centerdot \\ \\overrightarrow{BC}\\)。",
    "pr3": "如圖，在平行四邊形ABCD中，\\({\\overline{ AB }} =2,\\ {\\overline{ AD }} =1\\)、\\(\\angle A=60{}^\\circ\\)，求下列各值：\n(1)\\(\\overrightarrow{AB}\\ \\centerdot \\ \\overrightarrow{AD}\\)。 (2)\\(\\overrightarrow{AB}\\ \\centerdot \\ \\overrightarrow{BC}\\)。 (3)\\(\\overrightarrow{AB}\\ \\centerdot \\ \\overrightarrow{CD}\\)。",
    "ex3": "已知 \\(\\vec{a}=\\left ( { 7,\\ 1 } \\right ),\\ \\vec{b}=\\left ( { 3,\\ 4 } \\right )\\)。\n(1)求 \\(\\vec{a}\\ \\centerdot \\ \\vec{b}\\) 的值。\n(2)求 \\(\\vec{a}\\) 與 \\(\\vec{b}\\) 的夾角。",
    "pr4": "在△ABC中，已知三頂點坐標為 \\(A\\left ( { 2,\\ 3 } \\right ),\\ B\\left ( { -2,\\ 1 } \\right ),\\ C\\left ( { 5,\\ 2 } \\right )\\)。\n(1)求 \\(\\overrightarrow{AB}\\ \\centerdot \\ \\overrightarrow{AC}\\) 的值。 (2)求 \\(\\angle BAC\\) 的度數。",
    "ex4": "已知 \\(\\left | { \\vec{a} } \\right |=2,\\ \\left | { \\vec{b} } \\right |=3\\)，且 \\(\\vec{a}\\) 與 \\(\\vec{b}\\) 的夾角為60°，求下列各值：\n(1)\\(\\left ( { \\vec{a}+\\vec{b} } \\right )\\ \\centerdot \\ \\left ( { \\vec{a}-\\vec{b} } \\right )\\)。 (2)\\(\\left | { 3\\vec{a}-2\\vec{b} } \\right |\\)。",
    "pr5": "已知向量 \\(\\vec{a},\\ \\vec{b}\\) 滿足 \\(\\left | { \\vec{a} } \\right |=4,\\ \\left | { \\vec{b} } \\right |=5,\\ \\left | { 2\\vec{a}-\\vec{b} } \\right |=7\\)。\n(1)求 \\(\\vec{a}\\ \\centerdot \\ \\vec{b}\\) 的值。 (2)求 \\(\\vec{a}\\) 與 \\(\\vec{b}\\) 的夾角。",
    "ex5": "設向量 \\(\\vec{a}=\\left ( { 1,\\ -3 } \\right ),\\ \\vec{b}=\\left ( { 2,\\ -1 } \\right ),\\ \\vec{c}=\\left ( { 3,\\ s } \\right )\\)。\n(1)已知 \\(\\vec{a}\\bot \\vec{c}\\)，求實數s的值。\n(2)已知 \\(\\left ( { \\vec{a}+t\\vec{b} } \\right )\\bot \\vec{b}\\)，求實數t的值。",
    "pr6": "已知 \\(\\vec{a}=\\left ( { k,\\ 2 } \\right )\\) 與 \\(\\vec{b}=\\left ( { -4,\\ 3k-1 } \\right )\\) 垂直，求實數k的值。",
    "pr7": "在右圖的正五邊形ABCDE中，選出與 \\(\\overrightarrow{AB}\\) 的內積為正數的向量。\n(1)\\(\\overrightarrow{AB}\\) (2)\\(\\overrightarrow{AC}\\) (3)\\(\\overrightarrow{AD}\\) (4)\\(\\overrightarrow{AE}\\)。",
    "ex6": "右圖是以 \\({\\overline{ AB }}\\) 為直徑的半圓，P為圓周上一點，\n證明：\\(\\angle APB=90{}^\\circ\\)。",
    "pr8": "在△ABC中，已知 \\(\\angle C=90{}^\\circ\\)，證明：\\({\\overline{ AB }} ^ { 2 } = {\\overline{ AC }} ^ { 2 } + {\\overline{ BC }} ^ { 2 }\\)。\t【畢氏定理】。",
    "ex7": "已知 \\(\\vec{a}=\\left ( { 7,\\ 4 } \\right ),\\ \\vec{b}=\\left ( { 1,\\ 2 } \\right )\\)，求 \\(\\vec{a}\\) 在 \\(\\vec{b}\\) 上的正射影及正射影的長。",
    "pr9": "如圖，\\(\\overrightarrow{OA}=\\left ( { 3,\\ 4 } \\right ),\\ \\overrightarrow{OB}=\\left ( { 7,\\ 1 } \\right )\\)，由A點往 \\(\\overrightarrow{OB}\\) 作垂線，\n垂足為C點，求 \\(\\overrightarrow{OC}\\) 及 \\(\\left | { \\overrightarrow{OC} } \\right |\\)。",
    "ex8": "將向量 \\(\\vec{a}=\\left ( { 4,\\ 7 } \\right )\\) 分解成兩個向量的和，其中一個向量與 \\(\\vec{b}=\\left ( { 2,\\ 1 } \\right )\\) 平行，另一個向量與 \\(\\vec{b}\\) 垂直。",
    "pr10": "將向量 \\(\\vec{a}=\\left ( { 8,\\ 0 } \\right )\\) 分解成兩個向量的和，其中一個向量與 \\(\\vec{b}=\\left ( { 1,\\ 1 } \\right )\\) 平行，另一個向量與 \\(\\vec{b}\\) 垂直。",
    "ex9": "父母親各拉一手將小孩提起，如右圖所示。已知呈現平衡狀態，並令 \\(\\vec{a},\\ \\vec{b}\\) 分別為爸爸與媽媽的拉力，\\(\\vec{c}\\) 為小孩的重量，回答下列問題。\n(1)\t下列何者與 \\(\\vec{c}\\) 相等？（單選）\n①\\(2\\vec{a}\\)　②\\(\\vec{a}+\\vec{b}\\)　③\\(\\vec{a}-\\vec{b}\\)\n④\\(-\\vec{a}+\\vec{b}\\)　⑤\\(-\\vec{a}-\\vec{b}\\)\n(2)\t已知爸爸的拉力為 \\(10\\) 公斤重，媽媽的拉力為 \\(6\\) 公斤重，且兩拉力的夾角為60°，求小孩的體重。",
    "pr11": "在平滑的木板上有 \\(A,\\ B,\\ C\\) 三個洞，取三條繩子紮結於一點O，穿過洞各吊掛一隻猴子，如右圖所示。已知呈現平衡狀態，並令 \\(\\vec{a},\\ \\vec{b},\\ \\vec{c}\\) 分別為 \\(A,\\ B,\\ C\\) 洞下方猴子的重量，回答下列問題。\n(1)\t求 \\(\\vec{a}+\\vec{b}+\\vec{c}\\)。\n(2)\t已知掛在 \\(A,\\ B,\\ C\\) 洞下方的猴子分別重 \\(3\\) 公斤、8公斤與 \\(7\\) 公斤，求 \\(\\angle AOB\\) 的度數。",
    "ex10": "已知實數 \\(x,\\ y\\) 滿足 \\(3x+y=24\\)，求 \\(9x ^ { 2 } +y ^ { 2 }\\) 的最小值，及此時 \\(x,\\ y\\) 的值。",
    "pr12": "已知實數 \\(x,\\ y\\) 滿足 \\(8x-9y=25\\)，求 \\(4x ^ { 2 } +9y ^ { 2 }\\) 的最小值，及此時 \\(x,\\ y\\) 的值。",
    "ex11": "已知實數 \\(x,\\ y\\) 滿足 \\(x ^ { 2 } +y ^ { 2 }=25\\)，求 \\(3x+4y\\) 的最大值與最小值，及此時 \\(x,\\ y\\) 的值。",
    "pr13": "已知實數 \\(x,\\ y\\) 滿足 \\(x ^ { 2 } +y ^ { 2 }=2\\)，求 \\(x-y\\) 的最大值與最小值，及此時 \\(x,\\ y\\) 的值。",
    "ex12": "右圖是某溝渠的縱截面，其中央是一個邊長為x（公尺）的正方形，左右兩側是兩個腰長為y（公尺）的等腰直角三角形。考量堅固性及用料等因素，縱截面的面積須為125（平方公尺）。\n(1)求 \\(x ^ { 2 } +y ^ { 2 }\\) 的值。\n(2)求總寬度 \\(x+2y\\) 的最大值，及此時 \\(x,\\ y\\) 的值。",
    "pr14": "某人在半圓形廣場運動。他先由A點沿直線走到場邊的某個點C，再沿直線跑到B點，如右圖所示。已知 \\({\\overline{ AB }} =2\\)（公里）為廣場的直徑，\\({\\overline{ AC }} =x\\)（公里），\\({\\overline{ BC }} =y\\)（公里）。\n(1)\t求 \\(x ^ { 2 } +y ^ { 2 }\\) 的值。\n(2)\t若此人走 \\(1\\) 公里需 \\(12\\) 分鐘，跑 \\(1\\) 公里需 \\(9\\) 分鐘，則依上述的路徑，此人的運動時間最長可為多少分鐘？並求此時 \\(x,\\ y\\) 的值。",
    "pr15": "設直線 \\(L\\,\\ :\\ \\,2x-3y+4=0\\)。下列哪些向量可為L的法向量？\n(1)\\(\\overrightarrow{n_{ 1 }}=\\left ( { 2,\\ -3 } \\right )\\) (2)\\(\\overrightarrow{n_{ 2 }}=\\left ( { -2,\\ 3 } \\right )\\) (3)\\(\\overrightarrow{n_{ 3 }}=\\left ( { 6,\\ -9 } \\right )\\) (4)\\(\\overrightarrow{n_{ 4 }}=\\left ( { -3,\\ 2 } \\right )\\)。",
    "ex13": "求兩直線 \\(L_{ 1 } \\,\\ :\\ \\,3x+y-3=0\\) 與 \\(L_{ 2 } \\,\\ :\\ \\,2x-y+1=0\\) 的夾角。",
    "pr16": "求兩直線 \\(L_{ 1 } \\,\\ :\\ \\,\\sqrt[] { 3 }x-y+1=0\\) 與 \\(L_{ 2 } \\,\\ :\\ \\,x-\\sqrt[] { 3 }y+2=0\\) 的夾角。",
    "tf1": "下列敘述對的打「○」，錯的打「╳」。\n若 \\(\\vec{a}\\ \\centerdot \\ \\vec{b}\\) 的值小於0，則 \\(\\vec{a}\\) 與 \\(\\vec{b}\\) 的夾角為銳角。",
    "tf2": "下列敘述對的打「○」，錯的打「╳」。\n向量 \\(\\vec{a}=\\left ( { 2,\\ 3 } \\right )\\) 與 \\(\\vec{b}=\\left ( { -3,\\ 2 } \\right )\\) 垂直。",
    "tf3": "下列敘述對的打「○」，錯的打「╳」。\n對任意實數 \\(x,\\ y\\)，不等式 \\(\\left ( { x ^ { 2 } +y ^ { 2 } } \\right )\\left ( { 3 ^ { 2 } +4 ^ { 2 } } \\right )\\ge \\left ( { 4x+3y } \\right ) ^ { 2 }\\) 恆成立。",
    "tf4": "下列敘述對的打「○」，錯的打「╳」。\n可以找到一個向量，使其在向量 \\(\\left ( { 3,\\ 4 } \\right )\\) 上的正射影為 \\(\\left ( { 4,\\ 3 } \\right )\\)。",
    "q1": "如右圖，已知ABCDEF是邊長為 \\(2\\) 的正六邊形，求下列各值：\n(1)\\(\\overrightarrow{AB}\\ \\centerdot \\ \\overrightarrow{AD}\\)。 (2)\\(\\overrightarrow{AB}\\ \\centerdot \\ \\overrightarrow{AE}\\)。 (3)\\(\\overrightarrow{AB}\\ \\centerdot \\ \\overrightarrow{AF}\\)。",
    "q2": "已知 \\(A\\left ( { -2,\\ 2 } \\right ),\\ B\\left ( { -1,\\ 4 } \\right ),\\ C\\left ( { 7,\\ 5 } \\right )\\) 為坐標平面上三點，求\n(1)\\(\\overrightarrow{AB}\\ \\centerdot \\ \\overrightarrow{AC}\\) 的值。 (2)\\(\\angle BAC\\) 的度數。",
    "q3": "已知 \\(\\left | { \\vec{a} } \\right |=1,\\ \\left | { \\vec{b} } \\right |=2\\)，且 \\(\\vec{a}\\) 與 \\(\\vec{b}\\) 的夾角為60°，求下列各值：\n(1)\\(\\left ( { \\vec{a}+2\\vec{b} } \\right )\\ \\centerdot \\ \\left ( { 3\\vec{a}-\\vec{b} } \\right )\\)。 (2)\\(\\left | { \\vec{a}+2\\vec{b} } \\right |\\)。",
    "q4": "已知向量 \\(\\vec{a}=\\left ( { 3,\\ 1 } \\right ),\\ \\vec{b}=\\left ( { 1,\\ 2 } \\right )\\)，且 \\(\\left ( { \\vec{a}-t\\vec{b} } \\right )\\bot \\vec{b}\\)，求實數t的值。",
    "q5": "設向量 \\(\\vec{a}=\\left ( { 2,\\ 3 } \\right )\\)，\\(\\vec{b}=\\left ( { 9,\\ -6 } \\right )\\)。已知向量 \\(\\vec{c}\\) 在 \\(\\vec{a}\\) 上的正射影為 \\(2\\vec{a}\\)，且在 \\(\\vec{b}\\) 上的正射影為 \\(\\frac { 1 } { 3 }\\vec{b}\\)。\n(1)\t求 \\(\\vec{a}\\) 與 \\(\\vec{b}\\) 的夾角。\n(2)\t求向量 \\(\\vec{c}\\)。",
    "q6": "已知 \\(\\vec{a}=\\left ( { 4,\\ 5 } \\right ),\\ \\vec{b}=\\left ( { 1,\\ 2 } \\right )\\)，且 \\(\\vec{a}=\\vec{u}+\\vec{v}\\)，其中 \\(\\vec{u}\\parallel \\vec{b},\\ \\vec{v}\\bot \\vec{b}\\)，求向量 \\(\\vec{u}\\) 與 \\(\\vec{v}\\)。",
    "q7": "如右圖，一根細繩穿過兩個定滑輪 \\(A,\\ B\\)，且兩端分別繫有 \\(3\\) 公斤與 \\(4\\) 公斤的重物。現在兩個滑輪之間的繩上掛一個 \\(5\\) 公斤的重物，並呈現平衡狀態，求此時 \\(\\angle AOB\\) 的度數。",
    "q8": "已知 \\(x,\\ y\\) 為實數，且 \\(x ^ { 2 } +y ^ { 2 }=9\\)，求 \\(3x-4y+5\\) 的最大值與最小值。",
    "q9": "設 \\(\\theta\\) 為兩直線 \\(L_{ 1 } \\,\\ :\\ \\,x-y+2=0\\) 與 \\(L_{ 2 } \\,\\ :\\ \\,2x+y+3=0\\) 的一個夾角，求 \\(cos\\theta\\) 的值（兩解）。",
    "q10": "已知 \\(\\left | { \\vec{a} } \\right |=1,\\ \\left | { \\vec{b} } \\right |=2,\\ \\vec{c}=\\vec{a}+\\vec{b}\\)，且 \\(\\vec{c}\\bot \\vec{a}\\)。\n(1)求 \\(\\vec{a}\\ \\centerdot \\ \\vec{b}\\) 的值。 (2)求 \\(\\vec{a}\\) 與 \\(\\vec{b}\\) 的夾角。",
    "q11": "在△ABC中，已知 \\(\\overrightarrow{AB}=\\left ( { k,\\ 1 } \\right ),\\ \\overrightarrow{AC}=\\left ( { 2,\\ 3 } \\right )\\) 及 \\(\\angle C=90{}^\\circ\\)。\n(1)以實數k表示 \\(\\overrightarrow{BC}\\)。 (2)求實數k的值。",
    "q12": "設△ABC是邊長為 \\(3\\) 的正三角形，D是 \\({\\overline{ BC }}\\) 上的點，且 \\({\\overline{ BD }} =1\\)。\n(1)\t已知 \\(\\overrightarrow{AD}=x\\overrightarrow{AB}\\ +y\\overrightarrow{AC}\\)，求 \\(x,\\ y\\) 的值。\n(2)\t求 \\(\\overrightarrow{AB}\\ \\centerdot \\ \\overrightarrow{AD}\\) 的值。",
    "q13": "設兩平行直線 \\(L_{ 1 } \\,\\ :\\ \\,ax+by-10=0\\) 與 \\(L_{ 2 } \\,\\ :\\ \\,ax+by+16=0\\)，且直線 \\(L_{ 1 }\\) 通過點 \\(\\left ( { 3,\\ 4 } \\right )\\)。當 \\(a,\\ b\\) 的值分別為多少時，直線 \\(L_{ 1 }\\) 與 \\(L_{ 2 }\\) 的距離有最大值，並求此最大值。",
    "q14": "在坐標平面上，兩向量 \\(\\vec{a}\\) 與 \\(\\vec{b}\\) 滿足 \\(\\left | { \\vec{a} } \\right |=8\\)，\\(\\left | { \\vec{b} } \\right |=3\\)，且 \\(\\vec{a}\\) 在 \\(\\vec{b}\\) 上的正射影為 \\(\\frac { 4 } { 3 }\\vec{b}\\)。試回答下列問題。\n(1)\t求內積 \\(\\vec{a}\\ \\centerdot \\ \\vec{b}\\) 的值。\n(2)\t求 \\(\\left | { \\vec{a}-\\vec{b} } \\right |\\) 的值。\n(3)\t已知實數r滿足 \\(\\vec{a}\\) 與 \\(\\vec{b}-r\\vec{a}\\) 互相垂直，求r的值。",
}

KEYBOARD = ["fraction", "nth_root", "parentheses", "coordinate", "set", "choice", "degree", "plus_minus"]


def ft(value):
    return domain.fraction_text(value)


def tex(value):
    return domain.tex_fraction(value)


def tex_pair(u):
    return rf"\left ( {{ {tex(u[0])},\ {tex(u[1])} }} \right )"


def text_pair(u):
    return [ft(u[0]), ft(u[1])]


def _part(key, label, answer, checker, example, **extra):
    part = {
        "key": key,
        "label": label,
        "checker": checker,
        "answer_format_example": example,
        "input_type": extra.pop("input_type", "math"),
        "scored": extra.pop("scored", True),
    }
    part.update(extra)
    return part, answer


def num(key, label, answer, **extra):
    value = answer if isinstance(answer, str) else ft(answer)
    return _part(key, label, value, "scalar", "例如：填入整數、分數或根式", **extra)


def angle(key, label, answer):
    value = answer if isinstance(answer, str) else f"{answer}°"
    return _part(key, label, value, "angle", "例如：填入角度，可寫度數符號", input_type="angle")


def vec(key, label, answer, **extra):
    value = answer if isinstance(answer, list) else text_pair(answer)
    return _part(key, label, value, "vector", "例如：(第一個分量, 第二個分量)，依序填寫", input_type="coordinate_pair", **extra)


def coord(key, label, answer):
    value = answer if isinstance(answer, list) else text_pair(answer)
    return _part(key, label, value, "coordinate", "例如：(橫坐標, 縱坐標)", input_type="coordinate_pair")


def symbolic_vec(key, label, answer):
    return _part(key, label, answer, "symbolic_vector", "例如：(含參數的式子, 數值)，保留向量方向", input_type="coordinate_pair")


def number_set(key, label, answer):
    return _part(key, label, list(answer), "unordered_numbers", "例如：列出題目要求的全部值，可用逗號分隔", input_type="set")


def angle_set(key, label, answer):
    return _part(key, label, list(answer), "unordered_angles", "例如：列出題目要求的全部夾角，可用逗號分隔", input_type="set")


def multi(key, label, answer):
    return _part(key, label, list(answer), "multi_choice", "例如：選出所有符合的選項編號", input_type="multi_choice")


def single(key, label, answer):
    return _part(key, label, str(answer), "single_choice", "例如：選出一個選項編號", input_type="single_choice")


def zero(key, label):
    return _part(key, label, "0", "zero_vector", "例如：填入向量", input_type="math")


def tf(answer):
    return _part("choice", "判斷", answer, "true_false", "選擇 ○ 或 ╳",
                 input_type="true_false", choices=[{"label": "○", "text": "○"}, {"label": "×", "text": "╳"}])


def manual(key, label):
    return _part(key, label, "", "manual_proof", "請在作答區寫出證明過程", input_type="handwriting", scored=False, graded=False)


def _pick(table, seed):
    return table[(seed - 1) % len(table)]


def _P(x, y):
    return domain.point(x, y)


def _pair_display(value):
    if isinstance(value, (list, tuple)):
        return "(" + ", ".join(str(item) for item in value) + ")"
    return str(value)


def _format_answer(part, value):
    checker = part["checker"]
    if checker in {"vector", "coordinate", "symbolic_vector"}:
        return _pair_display(value)
    if checker in {"multi_choice", "single_choice"}:
        values = value if isinstance(value, list) else [value]
        circled = {"1": "①", "2": "②", "3": "③", "4": "④", "5": "⑤"}
        return "、".join(circled.get(str(item), str(item)) for item in values)
    if checker in {"unordered_numbers", "unordered_angles"}:
        return "、".join(str(item) for item in value)
    if checker == "zero_vector":
        return r"\(\overrightarrow{0}\)"
    if checker == "manual_proof":
        return "證明見參考解法"
    return str(value)


def complete_display(parts, answer, extra_text=None):
    if extra_text:
        return extra_text
    pieces = []
    for part in parts:
        pieces.append(f"{part['label']}：{_format_answer(part, answer[part['key']])}")
    return "；".join(pieces)


def _content(key, seed):
    original = seed == 0
    extra = {}

    if key == "pr1":
        spec = [angle("ac", "(1) AB 與 AC 的夾角", 45),
                angle("bd", "(2) AB 與 BD 的夾角", 135),
                angle("cd", "(3) AB 與 CD 的夾角", 180)]
        return ORIGINAL[key], spec, ["下一步：先依圖上的箭頭方向，把各向量移到共同起點，再讀取兩方向的夾角。"], [
            r"正方形中 \(\overrightarrow{AB}\) 與 \(\overrightarrow{AC}\) 的夾角為 \(45^\circ\)。",
            r"\(\overrightarrow{BD}\) 由 B 指向 D，與 \(\overrightarrow{AB}\) 的夾角為 \(135^\circ\)。",
            r"\(\overrightarrow{CD}\) 與 \(\overrightarrow{AB}\) 方向相反，夾角為 \(180^\circ\)。",
        ], {"angle_uses_directed_vectors": True}

    if key == "ex1":
        table = [(2, 3, 120), (3, 4, 60), (2, 5, 90), (4, 3, 180), (5, 2, 0)]
        la, lb, deg = table[0] if original else _pick(table, seed)
        value = domain.dot_from_angle(la, lb, deg)
        stem = ORIGINAL[key] if original else (
            rf"已知向量 \(\vec{{a}}\) 與 \(\vec{{b}}\) 的夾角為{deg}°，且 "
            rf"\(\left | {{ \vec{{a}} }} \right |={la},\ \left | {{ \vec{{b}} }} \right |={lb}\)，求 \(\vec{{a}}\ \centerdot \ \vec{{b}}\) 的值。"
        )
        return stem, [num("dot", "內積", value)], ["下一步：用兩個向量的長度與夾角的餘弦相乘，先確認夾角餘弦的正負。"], [
            rf"\(\vec a\cdot\vec b={la}\times {lb}\times\cos {deg}^\circ={ft(value)}\)。"
        ], {"method": "dot_via_angle"}

    if key == "pr2":
        spec = [num("dot", "內積", 10)]
        return ORIGINAL[key], spec, ["下一步：圖中標示的角是兩箭頭尾接頭所形成的角，先判斷它對應哪兩個方向，再換成 a 與 b 的夾角。"], [
            r"圖中 \(120^\circ\) 是 \(-\vec a\) 與 \(\vec b\) 的夾角，因此 \(\vec a\) 與 \(\vec b\) 的夾角為 \(60^\circ\)。",
            r"\(\vec a\cdot\vec b=4\times5\times\cos60^\circ=10\)。",
        ], {"diagram_angle_degrees": 120, "diagram_angle_between": "-a 與 b", "actual_angle_between_a_b": 60}

    if key == "ex2":
        table = [(5, 6, 7), (4, 5, 6), (6, 5, 4), (7, 8, 9)]
        ab, bc, ca = table[0] if original else _pick(table, seed)
        first, second = domain.triangle_dot(ab, bc, ca)
        stem = ORIGINAL[key] if original else (
            rf"已知△ABC的三邊長為 \({{\overline{{ AB }}}} ={ab},\ {{\overline{{ BC }}}} ={bc},\ {{\overline{{ CA }}}} ={ca}\)，求下列各值："
            "\n(1)\\(\\overrightarrow{AB}\\ \\centerdot \\ \\overrightarrow{AC}\\)。 (2)\\(\\overrightarrow{AB}\\ \\centerdot \\ \\overrightarrow{BC}\\)。"
        )
        spec = [num("abac", "(1) AB·AC", first), num("abbc", "(2) AB·BC", second)]
        return stem, spec, ["下一步：用餘弦定理由三邊求角，並注意第二小題兩個向量的方向在 B 點形成的是內角的補角。"], [
            rf"\(\overrightarrow{{AB}}\cdot\overrightarrow{{AC}}=\frac{{{ab}^2+{ca}^2-{bc}^2}}{{2}}={ft(first)}\)。",
            rf"\(\overrightarrow{{AB}}\) 與 \(\overrightarrow{{BC}}\) 的夾角是 \(\angle ABC\) 的補角，所以 \(\overrightarrow{{AB}}\cdot\overrightarrow{{BC}}=-\frac{{{ab}^2+{bc}^2-{ca}^2}}{{2}}={ft(second)}\)。",
        ], {"second_angle": "supplement of angle ABC"}

    if key == "pr3":
        spec = [num("ad", "(1) AB·AD", 1), num("bc", "(2) AB·BC", 1), num("cd", "(3) AB·CD", -4)]
        return ORIGINAL[key], spec, ["下一步：依平行四邊形的方向判斷各向量與 AB 的夾角，特別留意 CD 的方向。"], [
            r"\(\overrightarrow{AB}\cdot\overrightarrow{AD}=2\times1\times\cos60^\circ=1\)。",
            r"\(\overrightarrow{BC}=\overrightarrow{AD}\)，所以 \(\overrightarrow{AB}\cdot\overrightarrow{BC}=1\)。",
            r"\(\overrightarrow{CD}=-\overrightarrow{AB}\)，所以 \(\overrightarrow{AB}\cdot\overrightarrow{CD}=-4\)。",
        ], {}

    if key == "ex3":
        table = [((7, 1), (3, 4)), ((1, 1), (1, 0)), ((1, 2), (-2, 1)), ((2, 1), (1, -2)), ((3, 1), (2, -1))]
        a, b = table[0] if original else _pick(table, seed)
        a, b = _P(*a), _P(*b)
        value = domain.dot(a, b)
        deg = domain.coordinate_angle(a, b)
        stem = ORIGINAL[key] if original else (
            rf"已知 \(\vec{{a}}={tex_pair(a)},\ \vec{{b}}={tex_pair(b)}\)。"
            "\n(1)求 \\(\\vec{a}\\ \\centerdot \\ \\vec{b}\\) 的值。\n(2)求 \\(\\vec{a}\\) 與 \\(\\vec{b}\\) 的夾角。"
        )
        spec = [num("dot", "(1) 內積", value), angle("angle", "(2) 夾角", deg)]
        return stem, spec, ["下一步：先把對應的坐標分量相乘後相加，再用兩向量的長度求出夾角的餘弦。"], [
            rf"\(\vec a\cdot\vec b={ft(value)}\)。",
            rf"由內積與長度可得夾角為 \({deg}^\circ\)。",
        ], {"method": "dot_via_components"}

    if key in {"pr4", "q2"}:
        if key == "pr4":
            table = [((2, 3), (-2, 1), (5, 2)), ((0, 0), (1, 1), (1, 0)), ((0, 0), (1, 0), (1, 1)), ((1, 1), (1, 3), (3, 1))]
        else:
            table = [((-2, 2), (-1, 4), (7, 5)), ((0, 0), (1, 1), (1, 0)), ((0, 0), (-1, 1), (1, 1)), ((1, 1), (1, 3), (3, 1))]
        pa, pb, pc = table[0] if original else _pick(table, seed)
        pa, pb, pc = _P(*pa), _P(*pb), _P(*pc)
        ab = domain.displacement(pa, pb)
        ac = domain.displacement(pa, pc)
        value = domain.dot(ab, ac)
        deg = domain.coordinate_angle(ab, ac)
        stem = ORIGINAL[key] if original else (
            rf"在△ABC中，已知三頂點坐標為 \(A{tex_pair(pa)},\ B{tex_pair(pb)},\ C{tex_pair(pc)}\)。"
            "\n(1)求 \\(\\overrightarrow{AB}\\ \\centerdot \\ \\overrightarrow{AC}\\) 的值。 (2)求 \\(\\angle BAC\\) 的度數。"
        )
        spec = [num("dot", "(1) AB·AC", value), angle("angle", "(2) ∠BAC", deg)]
        return stem, spec, ["下一步：分別由 A 指向 B、由 A 指向 C 求兩個位移向量，再計算分量內積與夾角。"], [
            rf"\(\overrightarrow{{AB}}={tex_pair(ab)},\ \overrightarrow{{AC}}={tex_pair(ac)}\)。",
            rf"\(\overrightarrow{{AB}}\cdot\overrightarrow{{AC}}={ft(value)}\)，\(\angle BAC={deg}^\circ\)。",
        ], {"vectors_start_at": "A"}

    if key in {"ex4", "q3"}:
        if key == "ex4":
            table = [(2, 3, 60, 1, 1, 1, -1, 3, -2), (1, 2, 120, 1, 1, 1, -1, 2, 1),
                     (2, 2, 90, 1, 2, 1, -1, 1, 1), (3, 1, 0, 2, 1, 1, -1, 1, -1)]
        else:
            table = [(1, 2, 60, 1, 2, 3, -1, 1, 2), (2, 1, 120, 1, 1, 2, -1, 1, 1),
                     (1, 1, 90, 2, 1, 1, 1, 2, -1), (2, 3, 180, 1, 1, 1, 2, 1, 1)]
        la, lb, deg, p, q, r, s, lp, lq = table[0] if original else _pick(table, seed)
        value, length = domain.combination_dot_and_length(la, lb, deg, p, q, r, s, lp, lq)
        if original:
            stem = ORIGINAL[key]
        elif key == "ex4":
            stem = (
                rf"已知 \(\left | {{ \vec{{a}} }} \right |={la},\ \left | {{ \vec{{b}} }} \right |={lb}\)，且 \(\vec{{a}}\) 與 \(\vec{{b}}\) 的夾角為{deg}°，求下列各值："
                rf"\n(1)\(\left ( {{ {p}\vec{{a}}+{q}\vec{{b}} }} \right )\ \centerdot \ \left ( {{ {r}\vec{{a}}{s}\vec{{b}} }} \right )\)。 "
                rf"(2)\(\left | {{ {lp}\vec{{a}}{lq}\vec{{b}} }} \right |\)。"
            )
        else:
            stem = (
                rf"已知 \(\left | {{ \vec{{a}} }} \right |={la},\ \left | {{ \vec{{b}} }} \right |={lb}\)，且 \(\vec{{a}}\) 與 \(\vec{{b}}\) 的夾角為{deg}°，求下列各值："
                rf"\n(1)\(\left ( {{ {p}\vec{{a}}+{q}\vec{{b}} }} \right )\ \centerdot \ \left ( {{ {r}\vec{{a}}{s:+d}\vec{{b}} }} \right )\)。 "
                rf"(2)\(\left | {{ {lp}\vec{{a}}+{lq}\vec{{b}} }} \right |\)。"
            )
        if not original and key == "ex4":
            stem = (
                rf"已知 \(\left | {{ \vec{{a}} }} \right |={la},\ \left | {{ \vec{{b}} }} \right |={lb}\)，且 \(\vec{{a}}\) 與 \(\vec{{b}}\) 的夾角為{deg}°，求下列各值："
                rf"\n(1)\(\left ( {{ {p}\vec{{a}}+{q}\vec{{b}} }} \right )\ \centerdot \ \left ( {{ {r}\vec{{a}}{s:+d}\vec{{b}} }} \right )\)。 "
                rf"(2)\(\left | {{ {lp}\vec{{a}}{lq:+d}\vec{{b}} }} \right |\)。"
            )
        spec = [num("dot", "(1) 內積", value), num("length", "(2) 長度", length)]
        return stem, spec, ["下一步：把內積展開成各向量自身的內積與兩向量的內積；求長度時先算平方，最後再開平方。"], [
            rf"展開後，第一小題的內積為 \({ft(value)}\)。",
            rf"第二小題先求長度的平方，再開平方，長度為 \({length}\)。",
        ], {}

    if key == "pr5":
        table = [(4, 5, 2, -1, 7), (2, 2, 1, -1, 2), (3, 4, 1, 1, 5), (1, 1, 1, -1, 1)]
        la, lb, p, q, length = table[0] if original else _pick(table, seed)
        square = length * length
        ab = Fraction(square - p * p * la * la - q * q * lb * lb, 2 * p * q)
        cosine = ab / (la * lb)
        deg = domain.angle_from_cosine(cosine)
        stem = ORIGINAL[key] if original else (
            rf"已知向量 \(\vec{{a}},\ \vec{{b}}\) 滿足 \(\left | {{ \vec{{a}} }} \right |={la},\ \left | {{ \vec{{b}} }} \right |={lb},\ "
            rf"\left | {{ {p}\vec{{a}}{q:+d}\vec{{b}} }} \right |={length}\)。"
            "\n(1)求 \\(\\vec{a}\\ \\centerdot \\ \\vec{b}\\) 的值。 (2)求 \\(\\vec{a}\\) 與 \\(\\vec{b}\\) 的夾角。"
        )
        spec = [num("dot", "(1) 內積", ab), angle("angle", "(2) 夾角", deg)]
        return stem, spec, ["下一步：把已知的線性組合長度平方展開，整理出只含兩向量內積的等式。"], [
            rf"由長度平方展開得 \(\vec a\cdot\vec b={ft(ab)}\)。",
            rf"再由 \(\cos\theta={ft(cosine)}\) 得夾角為 \({deg}^\circ\)。",
        ], {"method": "reverse_from_combination_length"}

    if key == "ex5":
        table = [((1, -3), (2, -1), 3), ((2, 1), (1, -1), 4), ((1, 2), (2, 1), -2), ((3, -1), (1, 2), 3)]
        a, b, cx = table[0] if original else _pick(table, seed)
        a, b = _P(*a), _P(*b)
        s = -a[0] * cx / a[1]
        t = -domain.dot(a, b) / domain.norm_squared(b)
        stem = ORIGINAL[key] if original else (
            rf"設向量 \(\vec{{a}}={tex_pair(a)},\ \vec{{b}}={tex_pair(b)},\ \vec{{c}}=\left ( {{ {cx},\ s }} \right )\)。"
            "\n(1)已知 \\(\\vec{a}\\bot \\vec{c}\\)，求實數s的值。\n(2)已知 \\(\\left ( { \\vec{a}+t\\vec{b} } \\right )\\bot \\vec{b}\\)，求實數t的值。"
        )
        spec = [num("s", "(1) s", s), num("t", "(2) t", t)]
        return stem, spec, ["下一步：把每一個垂直條件寫成內積等於零，兩個小題分別列式。"], [
            rf"由 \(\vec a\cdot\vec c=0\) 得 \(s={ft(s)}\)。",
            rf"由 \((\vec a+t\vec b)\cdot\vec b=0\) 得 \(t={ft(t)}\)。",
        ], {}

    if key == "pr6":
        table = [(2, -4, 3, -1), (3, -2, 2, -4), (3, 1, 2, -4), (2, 3, 1, 5)]
        ay, bx, ck, constant = table[0] if original else _pick(table, seed)
        # a=(k, ay), b=(bx, ck*k + constant)
        # bx*k + ay*ck*k + ay*constant = 0
        coefficient = bx + ay * ck
        if coefficient == 0:
            raise ValueError("perpendicular parameter must have a unique solution")
        k = -Fraction(ay * constant, coefficient)
        stem = ORIGINAL[key] if original else (
            rf"已知 \(\vec{{a}}=\left ( {{ k,\ {ay} }} \right )\) 與 \(\vec{{b}}=\left ( {{ {bx},\ {ck}k{constant:+d} }} \right )\) 垂直，求實數k的值。"
        )
        return stem, [num("k", "k", k)], ["下一步：把兩個向量垂直寫成對應分量乘積之和等於零，再解出參數。"], [
            rf"由內積為零整理得 \(k={ft(k)}\)。"
        ], {}

    if key == "pr7":
        return ORIGINAL[key], [multi("choice", "內積為正的向量", ["1", "2", "3"])], [
            "下一步：由正五邊形的頂點位置，判斷各向量與 AB 的夾角是銳角、直角或鈍角。"
        ], [
            r"\(\overrightarrow{AB}\)、\(\overrightarrow{AC}\)、\(\overrightarrow{AD}\) 與 \(\overrightarrow{AB}\) 的內積為正。",
            r"\(\overrightarrow{AE}\) 與 \(\overrightarrow{AB}\) 的夾角為鈍角，內積為負。故選①、②、③。",
        ], {}

    if key == "ex6":
        proof = [
            r"令圓心為 O，半徑為 r。",
            r"\(\overrightarrow{PA}\cdot\overrightarrow{PB}=(\overrightarrow{PO}+\overrightarrow{OA})\cdot(\overrightarrow{PO}+\overrightarrow{OB})\)。",
            r"因為 \(\overrightarrow{OB}=-\overrightarrow{OA}\)，上式等於 \((\overrightarrow{PO}+\overrightarrow{OA})\cdot(\overrightarrow{PO}-\overrightarrow{OA})=|\overrightarrow{PO}|^2-|\overrightarrow{OA}|^2=r^2-r^2=0\)。",
            r"所以 \(\overrightarrow{PA}\perp\overrightarrow{PB}\)，故 \(\angle APB=90^\circ\)。",
        ]
        return ORIGINAL[key], [manual("proof", "證明")], [
            "下一步：取直徑 AB 的中點為圓心，把 PA 與 PB 分別寫成經過圓心的向量和。"
        ], proof, {"reference_proof": proof}

    if key == "pr8":
        proof = [
            r"因為 \(\angle C=90^\circ\)，所以 \(\overrightarrow{CA}\cdot\overrightarrow{CB}=0\)。",
            r"\(\overrightarrow{AB}=\overrightarrow{CB}-\overrightarrow{CA}\)。",
            r"\(|\overrightarrow{AB}|^2=(\overrightarrow{CB}-\overrightarrow{CA})\cdot(\overrightarrow{CB}-\overrightarrow{CA})=|\overrightarrow{CB}|^2+|\overrightarrow{CA}|^2-2\overrightarrow{CA}\cdot\overrightarrow{CB}\)。",
            r"因此 \(\overline{AB}^2=\overline{AC}^2+\overline{BC}^2\)。",
        ]
        return ORIGINAL[key], [manual("proof", "證明")], [
            "下一步：把直角兩邊寫成由 C 出發的向量，並用它們的內積為零展開 AB 的長度平方。"
        ], proof, {"reference_proof": proof}

    if key in {"ex7", "pr9"}:
        if key == "ex7":
            table = [((7, 4), (1, 2)), ((3, 1), (1, 1)), ((2, 5), (2, 1)), ((1, 3), (-1, 2))]
            label_vector = "正射影"
            label_length = "正射影的長"
            keys = ("projection", "length")
        else:
            table = [((3, 4), (7, 1))]
            label_vector = "OC"
            label_length = "|OC|"
            keys = ("oc", "length")
        a, b = table[0] if original else _pick(table, seed)
        a, b = _P(*a), _P(*b)
        projection = domain.projection_vector(a, b)
        length = domain.projection_length(a, b)
        if original or key == "pr9":
            stem = ORIGINAL[key]
        else:
            stem = rf"已知 \(\vec{{a}}={tex_pair(a)},\ \vec{{b}}={tex_pair(b)}\)，求 \(\vec{{a}}\) 在 \(\vec{{b}}\) 上的正射影及正射影的長。"
        spec = [vec(keys[0], label_vector, projection), num(keys[1], label_length, length)]
        return stem, spec, ["下一步：用內積除以方向向量長度的平方，得到投影係數，再乘上方向向量；長度另取這個投影向量的長度。"], [
            rf"正射影向量為 \({tex_pair(projection)}\)。",
            rf"正射影的長為 \({domain.tex_radical(domain.norm_squared(projection))}\)。",
        ], {"projection_is_vector": True, "length_is_unsigned": True}

    if key in {"ex8", "pr10", "q6"}:
        tables = {
            "ex8": [((4, 7), (2, 1)), ((3, 5), (1, 1)), ((5, 1), (2, -1)), ((1, 4), (1, 2))],
            "pr10": [((8, 0), (1, 1)), ((6, 2), (1, 0)), ((2, 6), (1, 1)), ((4, -2), (2, 1))],
            "q6": [((4, 5), (1, 2)), ((3, 1), (1, 1)), ((5, 0), (2, 1)), ((1, 5), (1, -1))],
        }
        a, b = tables[key][0] if original else _pick(tables[key], seed)
        a, b = _P(*a), _P(*b)
        parallel_part = domain.projection_vector(a, b)
        perpendicular_part = domain.sub(a, parallel_part)
        if original:
            stem = ORIGINAL[key]
        else:
            stem = (
                rf"將向量 \(\vec{{a}}={tex_pair(a)}\) 分解成兩個向量的和，其中一個向量與 \(\vec{{b}}={tex_pair(b)}\) 平行，另一個向量與 \(\vec{{b}}\) 垂直。"
            )
            if key == "q6":
                stem = (
                    rf"已知 \(\vec{{a}}={tex_pair(a)},\ \vec{{b}}={tex_pair(b)}\)，且 \(\vec{{a}}=\vec{{u}}+\vec{{v}}\)，"
                    rf"其中 \(\vec{{u}}\parallel\vec{{b}},\ \vec{{v}}\bot\vec{{b}}\)，求向量 \(\vec{{u}}\) 與 \(\vec{{v}}\)。"
                )
        if key == "q6":
            spec = [vec("u", "平行分量 u", parallel_part), vec("v", "垂直分量 v", perpendicular_part)]
        else:
            spec = [vec("parallel", "與 b 平行的向量", parallel_part), vec("perpendicular", "與 b 垂直的向量", perpendicular_part)]
        return stem, spec, ["下一步：先求原向量在 b 方向上的正射影作為平行分量，再用原向量減去平行分量得到垂直分量。"], [
            rf"平行分量為 \({tex_pair(parallel_part)}\)。",
            rf"垂直分量為原向量減去平行分量，得到 \({tex_pair(perpendicular_part)}\)。",
        ], {"component_roles_fixed": True}

    if key == "ex9":
        spec = [single("choice", "(1) 與 c 相等的選項", "5"), num("weight", "(2) 小孩的體重（公斤）", 14)]
        return ORIGINAL[key], spec, ["下一步：平衡時三個力的向量和為零，先寫出 c 與兩個拉力的關係，再由拉力大小與夾角求重量。"], [
            r"平衡時 \(\vec a+\vec b+\vec c=\overrightarrow 0\)，所以 \(\vec c=-\vec a-\vec b\)，選⑤。",
            r"\(|\vec c|^2=10^2+6^2-2\times10\times6\times\cos120^\circ=196\)，所以小孩的體重為 14 公斤。",
        ], {"both_parts_graded": True, "weight_unit": "公斤"}

    if key == "pr11":
        spec = [zero("sum", "(1) a+b+c"), angle("angle", "(2) ∠AOB", 120)]
        return ORIGINAL[key], spec, ["下一步：平衡時三條繩上的力向量和為零；再用 a、b 的合向量與 c 反向且等長，由餘弦定理求夾角。"], [
            r"平衡時 \(\vec a+\vec b+\vec c=\overrightarrow 0\)。",
            r"\(|\vec a+\vec b|^2=|\vec c|^2\)，即 \(3^2+8^2+2\times3\times8\cos\angle AOB=7^2\)，得 \(\angle AOB=120^\circ\)。",
        ], {"force_equilibrium": True}

    if key in {"ex10", "pr12"}:
        if key == "ex10":
            table = [(3, 1, 24, 9, 1), (2, 1, 12, 4, 1), (1, 2, 10, 1, 4), (4, 3, 50, 16, 9)]
        else:
            table = [(8, -9, 25, 4, 9), (3, -4, 10, 9, 16), (2, 3, 13, 4, 9), (6, -8, 20, 9, 16)]
        cx, cy, target, wx, wy = table[0] if original else _pick(table, seed)
        # (wx x^2 + wy y^2)(cx^2/wx + cy^2/wy) >= (cx x + cy y)^2
        denominator = Fraction(cx * cx, wx) + Fraction(cy * cy, wy)
        minimum = Fraction(target * target) / denominator
        # equality: wx*x / (cx/sqrt(wx)) proportional...
        # sqrt(wx) x / (cx/sqrt(wx)) = sqrt(wy) y / (cy/sqrt(wy))
        # wx x / cx = wy y / cy
        # y = (wy? ) solve with constraint
        ratio = Fraction(wx, cx)
        # wx*x/cx = wy*y/cy => y = (wx*cy)/(cx*wy) * x
        slope = Fraction(wx * cy, cx * wy)
        x = Fraction(target) / (cx + cy * slope)
        y = slope * x
        stem = ORIGINAL[key] if original else (
            rf"已知實數 \(x,\ y\) 滿足 \({cx}x{cy:+d}y={target}\)，求 \({wx}x ^ {{ 2 }} +{wy}y ^ {{ 2 }}\) 的最小值，及此時 \(x,\ y\) 的值。"
        )
        spec = [num("minimum", "最小值", minimum), num("x", "此時 x", x), num("y", "此時 y", y)]
        return stem, spec, ["下一步：把目標式的兩項分別看成平方，配上能使線性限制出現的另一組係數，再用柯西不等式。"], [
            rf"由柯西不等式，目標式的最小值為 \({ft(minimum)}\)。",
            rf"等號成立時 \(x={ft(x)},\ y={ft(y)}\)。",
        ], {}

    if key in {"ex11", "pr13", "q8"}:
        tables = {
            "ex11": [(25, 3, 4, 0, True), (25, 4, 3, 0, True), (9, 5, 12, 0, True), (16, 0, 1, 0, True)],
            "pr13": [(2, 1, -1, 0, True), (8, 1, 1, 0, True), (2, 1, 1, 0, True), (18, 1, -1, 0, True)],
            "q8": [(9, 3, -4, 5, False), (4, 3, 4, -2, False), (25, 0, 1, 3, False), (16, 5, -12, 2, False)],
        }
        radius_sq, cx, cy, constant, with_points = tables[key][0] if original else _pick(tables[key], seed)
        maximum, minimum, max_point, min_point = domain.linear_extrema_on_circle(radius_sq, cx, cy, constant)
        if original:
            stem = ORIGINAL[key]
        elif key == "q8":
            stem = rf"已知 \(x,\ y\) 為實數，且 \(x ^ {{ 2 }} +y ^ {{ 2 }}={radius_sq}\)，求 \({cx}x{cy:+d}y{constant:+d}\) 的最大值與最小值。"
        else:
            stem = rf"已知實數 \(x,\ y\) 滿足 \(x ^ {{ 2 }} +y ^ {{ 2 }}={radius_sq}\)，求 \({cx}x{cy:+d}y\) 的最大值與最小值，及此時 \(x,\ y\) 的值。"
        spec = [num("maximum", "最大值", maximum), num("minimum", "最小值", minimum)]
        if with_points:
            spec += [coord("max_point", "最大值時的 (x, y)", max_point), coord("min_point", "最小值時的 (x, y)", min_point)]
        solution = [
            rf"最大值為 \({ft(maximum)}\)，最小值為 \({ft(minimum)}\)。",
        ]
        if with_points:
            solution.append(rf"最大值發生在 \({tex_pair(max_point)}\)，最小值發生在 \({tex_pair(min_point)}\)。")
        return stem, spec, ["下一步：用柯西不等式求線性式的上下界，常數項要同時加到上下界，並依題目是否要求等號成立點作答。"], solution, {
            "asks_equality_points": with_points,
        }

    if key == "ex12":
        spec = [num("sum", "(1) x²+y²", 125), num("maximum", "(2) 總寬度最大值", 25),
                num("x", "(2) 此時 x", 5), num("y", "(2) 此時 y", 10)]
        return ORIGINAL[key], spec, ["下一步：由圖中正方形與兩個等腰直角三角形寫出面積關係，再用柯西不等式求總寬度的最大值。"], [
            r"面積為 \(x^2+y^2=125\)。",
            r"\((x^2+y^2)(1^2+2^2)\ge(x+2y)^2\)，且長度為正，所以總寬度最大值為 25。",
            r"此時 \(x=5,\ y=10\)。",
        ], {"lengths_positive": True}

    if key == "pr14":
        spec = [num("sum", "(1) x²+y²", 4), num("maximum", "(2) 最長運動時間（分鐘）", 30),
                num("x", "(2) 此時 x", Fraction(8, 5)), num("y", "(2) 此時 y", Fraction(6, 5))]
        return ORIGINAL[key], spec, ["下一步：半圓直徑所對的圓周角是直角，先得到平方和；步行與跑步每公里所需時間不同，分別作為係數。"], [
            r"\(\angle ACB=90^\circ\)，所以 \(x^2+y^2=2^2=4\)。",
            r"時間為 \(12x+9y\)，由柯西不等式，最長為 30 分鐘。",
            r"此時 \(x=\frac{8}{5},\ y=\frac{6}{5}\)。",
        ], {}

    if key == "pr15":
        table = [
            ((2, -3), [(2, -3), (-2, 3), (6, -9), (-3, 2)]),
            ((1, 2), [(1, 2), (-1, -2), (2, 4), (2, -1)]),
            ((3, 1), [(-3, -1), (1, 3), (6, 2), (3, -1)]),
            ((1, -1), [(2, -2), (1, 1), (-3, 3), (-1, -1)]),
        ]
        normal, candidates = table[0] if original else _pick(table, seed)
        chosen = [str(index) for index, candidate in enumerate(candidates, 1) if domain.parallel(_P(*normal), _P(*candidate))]
        if original:
            stem = ORIGINAL[key]
        else:
            options = " ".join(
                rf"({index})\(\overrightarrow{{n_{{{index}}}}}=\left ( {{ {candidate[0]},\ {candidate[1]} }} \right )\)"
                for index, candidate in enumerate(candidates, 1)
            )
            stem = rf"設直線 \(L\, :\, {normal[0]}x{normal[1]:+d}y+4=0\)。下列哪些向量可為L的法向量？\n" + options
        return stem, [multi("choice", "可為法向量的選項", chosen)], [
            "下一步：由直線方程式的 x、y 係數讀出一個法向量，再檢查各選項是否為它的非零倍數，反向也可以。"
        ], [rf"與係數向量平行的非零向量都可為法向量，選項為 {'、'.join(chosen)}。"], {}

    if key in {"ex13", "pr16"}:
        if original:
            stem = ORIGINAL[key]
        else:
            if key == "ex13":
                table = [((3, 1), (2, -1)), ((1, 1), (1, 0)), ((1, 0), (0, 1)), ((2, 1), (-1, 2))]
                n1, n2 = _pick(table, seed)
                stem = rf"求兩直線 \(L_{{1}}\, :\, {n1[0]}x{n1[1]:+d}y-3=0\) 與 \(L_{{2}}\, :\, {n2[0]}x{n2[1]:+d}y+1=0\) 的夾角。"
            else:
                pr16_table = [
                    (r"\sqrt{3}x+y-1=0", r"x+\sqrt{3}y+2=0", ("60°", "120°"),
                     r"\((\sqrt{3},1)\) 與 \((1,\sqrt{3})\)", r"\(\frac{1}{2}\)"),
                    (r"x-y+1=0", r"x+2=0", ("45°", "135°"),
                     r"\((1,-1)\) 與 \((1,0)\)", r"\(\frac{1}{\sqrt{2}}\)"),
                ]
                first, second, variant_angles, normals, cosine = _pick(pr16_table, seed)
                stem = (
                    rf"求兩直線 \(L_{{1}} \,\:\ \,\:{first}\) 與 \(L_{{2}} \,\:\ \,\:{second}\) 的夾角。"
                )
        if key == "ex13":
            if original:
                angles = ["45°", "135°"]
            else:
                n1, n2 = _P(*n1), _P(*n2)
                cosine_angle = domain.coordinate_angle(n1, n2)
                acute_or_obtuse = cosine_angle
                other = 180 - cosine_angle
                angles = [f"{acute_or_obtuse}°", f"{other}°"]
                if acute_or_obtuse == other:
                    angles = [f"{acute_or_obtuse}°"]
            solution = [rf"兩直線的夾角為 {'、'.join(angles)}。"]
        elif not original:
            angles = list(variant_angles)
            solution = [
                rf"兩直線的法向量為 {normals}。",
                rf"法向量夾角的餘弦絕對值為 {cosine}。",
                rf"兩直線的夾角為 {' 與 '.join(angles)}。",
            ]
        else:
            angles = ["30°", "150°"]
            solution = [
                r"兩直線的法向量為 \((\sqrt{3},-1)\) 與 \((1,-\sqrt{3})\)。",
                r"法向量內積為 \(2\sqrt{3}\)，兩法向量長度皆為 2，所以餘弦為 \(\frac{\sqrt{3}}{2}\)。",
                r"兩直線的夾角為 \(30^\circ\) 與 \(150^\circ\)。",
            ]
        return stem, [angle_set("angles", "兩直線的夾角", angles)], [
            "下一步：取兩直線的法向量，求法向量的夾角；兩直線相交形成的另一個夾角是它的補角，兩個都要保留。"
        ], solution, {"precision": "exact_degrees", "rounded_approximation_required": False}

    if key == "tf1":
        table = [
            ("若 \\(\\vec{a}\\ \\centerdot \\ \\vec{b}\\) 的值小於0，則 \\(\\vec{a}\\) 與 \\(\\vec{b}\\) 的夾角為銳角。", False),
            ("若兩個非零且不平行的向量的內積小於0，則它們的夾角為鈍角。", True),
            ("若兩個非零且不平行的向量的內積大於0，則它們的夾角為銳角。", True),
            ("若兩個非零向量的內積等於0，則它們的夾角為直角。", True),
            ("若兩個非零向量的內積大於0，則它們的夾角為鈍角。", False),
        ]
        statement, truth = table[0] if original else _pick(table, seed)
        stem = ORIGINAL[key] if original else "下列敘述對的打「○」，錯的打「╳」。\n" + statement
        if "不平行" in statement:
            explanation = (
                "兩個向量都非零且不平行，所以夾角嚴格介於 0° 與 180° 之間。"
                + ("內積小於 0 時餘弦為負，夾角為鈍角。" if "小於0" in statement else "內積大於 0 時餘弦為正，夾角為銳角。")
                + f"此敘述為{'正確' if truth else '錯誤'}。"
            )
            hint = "下一步：先確認兩個向量非零且不平行，排除夾角為 0° 或 180° 的情形，再由內積的正負判斷餘弦的正負。"
        else:
            explanation = f"此敘述為{'正確' if truth else '錯誤'}。"
            hint = "下一步：由內積等於兩長度乘上夾角餘弦，判斷內積的正負對應夾角是銳角、直角或鈍角；夾角只對非零向量定義。"
        return stem, [tf("○" if truth else "×")], [hint], [explanation], {"truth": truth}

    if key == "tf2":
        table = [((2, 3), (-3, 2), True), ((1, 2), (2, 1), False), ((3, -1), (1, 3), True),
                 ((1, 1), (1, -1), True), ((2, 1), (1, 2), False)]
        a, b, truth = table[0] if original else _pick(table, seed)
        computed = domain.dot(_P(*a), _P(*b)) == 0
        if computed != truth:
            raise ValueError("true/false perpendicular table inconsistent")
        stem = ORIGINAL[key] if original else (
            "下列敘述對的打「○」，錯的打「╳」。\n"
            rf"向量 \(\vec{{a}}=\left ( {{ {a[0]},\ {a[1]} }} \right )\) 與 \(\vec{{b}}=\left ( {{ {b[0]},\ {b[1]} }} \right )\) 垂直。"
        )
        return stem, [tf("○" if truth else "×")], ["下一步：計算兩個向量對應分量乘積的和，看這個內積是否為零。"], [
            f"內積為 {domain.dot(_P(*a), _P(*b))}，此敘述為{'正確' if truth else '錯誤'}。"
        ], {"truth": truth}

    if key == "tf3":
        table = [
            (3, 4, 4, 3, ">=", True),
            (3, 4, 3, 4, ">=", True),
            (1, 2, 2, 1, "<=", False),
            (5, 12, 12, 5, ">=", True),
            (2, 1, 1, 3, ">=", False),
        ]
        p, q, r, s, relation, truth = table[0] if original else _pick(table, seed)
        # Cauchy: (x^2+y^2)(p^2+q^2) >= (p x + q y)^2. Stated right side (r x + s y)^2.
        # True iff p^2+q^2 >= r^2+s^2 when relation is >=, because coefficient vectors differ.
        # For arbitrary x,y, if (r,s) is not a permutation with same norm, false.
        if original:
            stem = ORIGINAL[key]
        else:
            symbol = r"\ge" if relation == ">=" else r"\le"
            stem = (
                "下列敘述對的打「○」，錯的打「╳」。\n"
                rf"對任意實數 \(x,\ y\)，不等式 \(\left ( {{ x ^ {{ 2 }} +y ^ {{ 2 }} }} \right )\left ( {{ {p} ^ {{ 2 }} +{q} ^ {{ 2 }} }} \right ){symbol} \left ( {{ {r}x+{s}y }} \right ) ^ {{ 2 }}\) 恆成立。"
            )
        if relation == ">=":
            # holds for all iff r^2+s^2 <= p^2+q^2? Not always if directions...
            # max of (rx+sy)^2 / (x^2+y^2) = r^2+s^2.
            valid = r * r + s * s <= p * p + q * q
        else:
            # (x^2+y^2)(p^2+q^2) <= (rx+sy)^2 cannot hold for all, e.g. choose orthogonal to (r,s)
            valid = False
        if valid != truth:
            raise ValueError("Cauchy true/false table inconsistent")
        return stem, [tf("○" if truth else "×")], ["下一步：把不等式右邊的係數看成一個向量，比較它的長度平方與左邊括號中的平方和，並檢查不等號方向。"], [
            f"此敘述為{'正確' if truth else '錯誤'}。"
        ], {"truth": truth}

    if key == "tf4":
        table = [((3, 4), (4, 3), False), ((3, 4), (6, 8), True), ((1, 2), (-2, -4), True),
                 ((2, 1), (1, 2), False), ((1, 0), (0, 1), False)]
        direction, claimed, truth = table[0] if original else _pick(table, seed)
        computed = domain.parallel(_P(*direction), _P(*claimed))
        if computed != truth:
            raise ValueError("projection true/false table inconsistent")
        stem = ORIGINAL[key] if original else (
            "下列敘述對的打「○」，錯的打「╳」。\n"
            rf"可以找到一個向量，使其在向量 \(\left ( {{ {direction[0]},\ {direction[1]} }} \right )\) 上的正射影為 \(\left ( {{ {claimed[0]},\ {claimed[1]} }} \right )\)。"
        )
        return stem, [tf("○" if truth else "×")], ["下一步：正射影一定與被投影的方向向量平行，檢查題目給的候選正射影是否滿足這個方向條件。"], [
            f"正射影必須平行於方向向量，此敘述為{'正確' if truth else '錯誤'}。"
        ], {"truth": truth}

    if key == "q1":
        spec = [num("ad", "(1) AB·AD", 4), num("ae", "(2) AB·AE", 0), num("af", "(3) AB·AF", -2)]
        return ORIGINAL[key], spec, ["下一步：依正六邊形圖上的頂點順序，判斷 AD、AE、AF 與 AB 的夾角及各向量長度。"], [
            r"\(\overrightarrow{AB}\cdot\overrightarrow{AD}=4\)。",
            r"\(\overrightarrow{AB}\cdot\overrightarrow{AE}=0\)。",
            r"\(\overrightarrow{AB}\cdot\overrightarrow{AF}=-2\)。",
        ], {"figure_shape": "regular hexagon ABCDEF"}

    if key == "q4":
        table = [((3, 1), (1, 2)), ((2, 1), (1, 1)), ((4, -1), (2, 1)), ((1, 3), (-1, 2))]
        a, b = table[0] if original else _pick(table, seed)
        a, b = _P(*a), _P(*b)
        t = domain.dot(a, b) / domain.norm_squared(b)
        stem = ORIGINAL[key] if original else (
            rf"已知向量 \(\vec{{a}}={tex_pair(a)},\ \vec{{b}}={tex_pair(b)}\)，且 \(\left ( {{ \vec{{a}}-t\vec{{b}} }} \right )\bot \vec{{b}}\)，求實數t的值。"
        )
        return stem, [num("t", "t", t)], ["下一步：題目中的組合是 a 減去 t 倍的 b，把這個向量與 b 的內積設為零。"], [
            rf"由 \((\vec a-t\vec b)\cdot\vec b=0\) 得 \(t={ft(t)}\)。"
        ], {"combination": "a-tb"}

    if key == "q5":
        table = [((2, 3), (9, -6), 2, Fraction(1, 3)), ((1, 2), (4, -2), 1, Fraction(1, 2)),
                 ((3, 1), (-1, 3), -1, 2), ((2, -1), (1, 2), Fraction(1, 2), -1)]
        a, b, pa, pb = table[0] if original else _pick(table, seed)
        a, b = _P(*a), _P(*b)
        if not domain.perpendicular(a, b):
            raise ValueError("Q5 variant requires perpendicular directions")
        deg = domain.coordinate_angle(a, b)
        c = domain.add(domain.scale(pa, a), domain.scale(pb, b))
        stem = ORIGINAL[key] if original else (
            rf"設向量 \(\vec{{a}}={tex_pair(a)}\)，\(\vec{{b}}={tex_pair(b)}\)。已知向量 \(\vec{{c}}\) 在 \(\vec{{a}}\) 上的正射影為 \({tex(pa)}\vec{{a}}\)，"
            rf"且在 \(\vec{{b}}\) 上的正射影為 \({tex(pb)}\vec{{b}}\)。"
            "\n(1)\t求 \\(\\vec{a}\\) 與 \\(\\vec{b}\\) 的夾角。\n(2)\t求向量 \\(\\vec{c}\\)。"
        )
        spec = [angle("angle", "(1) a 與 b 的夾角", deg), vec("c", "(2) 向量 c", c)]
        return stem, spec, ["下一步：兩個正射影條件給出 c 與 a、c 與 b 的內積；先判斷 a 與 b 的夾角，再把 c 用這兩個方向組合出來。"], [
            rf"\(\vec a\) 與 \(\vec b\) 的夾角為 \({deg}^\circ\)。",
            rf"\(\vec c={tex(pa)}\vec a+{tex(pb)}\vec b={tex_pair(c)}\)。",
        ], {"projection_conditions_are_vectors": True}

    if key == "q7":
        spec = [angle("angle", "∠AOB", 90)]
        return ORIGINAL[key], spec, ["下一步：平衡時，沿兩段繩子的張力大小分別等於兩端重物，中間重物向下；比較三個力的大小關係。"], [
            r"兩側張力為 3 與 4，中間重量為 5。",
            r"因為 \(3^2+4^2=5^2\)，所以 \(\angle AOB=90^\circ\)。",
        ], {"figure_shape": "pulley"}

    if key == "q9":
        table = [((1, -1), (2, 1)), ((1, 1), (1, 2)), ((1, 0), (1, 1)), ((2, -1), (1, 3))]
        n1, n2 = table[0] if original else _pick(table, seed)
        n1, n2 = _P(*n1), _P(*n2)
        values = domain.line_angle_cosines(n1, n2)
        stem = ORIGINAL[key] if original else (
            rf"設 \(\theta\) 為兩直線 \(L_{{1}}\, :\, {ft(n1[0])}x{ft(n1[1]) if n1[1] < 0 else '+' + ft(n1[1])}y+2=0\) 與 "
            rf"\(L_{{2}}\, :\, {ft(n2[0])}x{ft(n2[1]) if n2[1] < 0 else '+' + ft(n2[1])}y+3=0\) 的一個夾角，求 \(cos\theta\) 的值（兩解）。"
        )
        return stem, [number_set("cosines", "cos θ 的兩解", values)], [
            "下一步：用法向量的內積除以兩法向量的長度；兩直線的兩個夾角互補，其餘弦互為相反數，兩個值都要寫出。"
        ], [rf"\(\cos\theta\) 的兩個值為 {'、'.join(values)}。"], {}

    if key == "q10":
        table = [(1, 2), (2, 4), (1, 1), (3, 6)]
        # c=a+b perpendicular a => |a|^2 + a·b = 0
        # angle: cos = -|a|/|b|
        la, lb = table[0] if original else _pick(table, seed)
        value = -la * la
        cosine = Fraction(value, la * lb)
        deg = domain.angle_from_cosine(cosine)
        stem = ORIGINAL[key] if original else (
            rf"已知 \(\left | {{ \vec{{a}} }} \right |={la},\ \left | {{ \vec{{b}} }} \right |={lb},\ \vec{{c}}=\vec{{a}}+\vec{{b}}\)，且 \(\vec{{c}}\bot \vec{{a}}\)。"
            "\n(1)求 \\(\\vec{a}\\ \\centerdot \\ \\vec{b}\\) 的值。 (2)求 \\(\\vec{a}\\) 與 \\(\\vec{b}\\) 的夾角。"
        )
        spec = [num("dot", "(1) a·b", value), angle("angle", "(2) a 與 b 的夾角", deg)]
        return stem, spec, ["下一步：把 c 與 a 垂直寫成 a 與 a+b 的內積為零，先求內積，再由內積求夾角。"], [
            rf"\(\vec a\cdot\vec b={ft(value)}\)。",
            rf"夾角為 \({deg}^\circ\)。",
        ], {}

    if key == "q11":
        table = [(1, 2, 3), (2, 1, 4), (-1, 3, 2), (3, 2, 1)]
        aby, acx, acy = table[0] if original else _pick(table, seed)
        # AB=(k, aby), AC=(acx, acy), BC=AC-AB=(acx-k, acy-aby)
        # BC·AC=0 => (acx-k)acx + (acy-aby)acy = 0
        k = Fraction(acx * acx + (acy - aby) * acy, acx)
        second = acy - aby
        stem = ORIGINAL[key] if original else (
            rf"在△ABC中，已知 \(\overrightarrow{{AB}}=\left ( {{ k,\ {aby} }} \right ),\ \overrightarrow{{AC}}=\left ( {{ {acx},\ {acy} }} \right )\) 及 \(\angle C=90^\circ\)。"
            "\n(1)以實數k表示 \\(\\overrightarrow{BC}\\)。 (2)求實數k的值。"
        )
        spec = [symbolic_vec("bc", "(1) BC", [f"{acx}-k", ft(second)]), num("k", "(2) k", k)]
        return stem, spec, ["下一步：由 B 到 C 的向量等於 AC 減去 AB，第一小題保留參數 k；再利用 C 點的直角，讓 BC 與 AC 的內積為零。"], [
            rf"\(\overrightarrow{{BC}}=\overrightarrow{{AC}}-\overrightarrow{{AB}}=\left({acx}-k,\ {second}\right)\)。",
            rf"由 \(\overrightarrow{{BC}}\cdot\overrightarrow{{AC}}=0\) 得 \(k={ft(k)}\)。",
        ], {"vector_direction": "BC"}

    if key == "q12":
        table = [(3, 1), (6, 2), (3, 2), (6, 1), (9, 3)]
        side, bd = table[0] if original else _pick(table, seed)
        ratio = Fraction(bd, side)
        x = 1 - ratio
        y = ratio
        # AB·AD = x |AB|^2 + y AB·AC = x side^2 + y side^2 / 2
        value = x * side * side + y * side * side * Fraction(1, 2)
        stem = ORIGINAL[key] if original else (
            rf"設△ABC是邊長為 \({side}\) 的正三角形，D是 \({{\overline{{ BC }}}}\) 上的點，且 \({{\overline{{ BD }}}} ={bd}\)。"
            "\n(1)\t已知 \\(\\overrightarrow{AD}=x\\overrightarrow{AB}\\ +y\\overrightarrow{AC}\\)，求 \\(x,\\ y\\) 的值。"
            "\n(2)\t求 \\(\\overrightarrow{AB}\\ \\centerdot \\ \\overrightarrow{AD}\\) 的值。"
        )
        spec = [num("x", "(1) x", x), num("y", "(1) y", y), num("dot", "(2) AB·AD", value)]
        return stem, spec, ["下一步：依 BD 與 BC 的比例，把 AD 寫成由 A 到 B 再到 D 的向量，並整理成 AB 與 AC 的組合。"], [
            rf"\(\overrightarrow{{AD}}={ft(x)}\overrightarrow{{AB}}+{ft(y)}\overrightarrow{{AC}}\)。",
            rf"\(\overrightarrow{{AB}}\cdot\overrightarrow{{AD}}={ft(value)}\)。",
        ], {}

    if key == "q13":
        table = [(10, 16, 3, 4), (5, 7, 3, 4), (4, 6, 3, 4), (6, 4, 4, 3)]
        c1, c2, px, py = table[0] if original else _pick(table, seed)
        # L1: ax+by-c1=0 through (px, py): px a + py b = c1
        # distance = |c1+c2| / sqrt(a^2+b^2)
        norm_point = px * px + py * py
        min_norm_sq = Fraction(c1 * c1, norm_point)
        maximum = Fraction(abs(c1 + c2)) / domain_sqrt_fraction(min_norm_sq)
        a = Fraction(c1 * px, norm_point)
        b = Fraction(c1 * py, norm_point)
        stem = ORIGINAL[key] if original else (
            rf"設兩平行直線 \(L_{{1}}\, :\, ax+by-{c1}=0\) 與 \(L_{{2}}\, :\, ax+by+{c2}=0\)，且直線 \(L_{{1}}\) 通過點 \(\left ( {{ {px},\ {py} }} \right )\)。"
            r"當 \(a,\ b\) 的值分別為多少時，直線 \(L_{1}\) 與 \(L_{2}\) 的距離有最大值，並求此最大值。"
        )
        spec = [num("a", "a", a), num("b", "b", b), num("maximum", "距離的最大值", maximum)]
        return stem, spec, ["下一步：由通過的點寫出 a、b 的線性條件，距離的分母是這組係數的長度；要讓距離最大，就讓這個長度最小。"], [
            rf"\(a={ft(a)},\ b={ft(b)}\) 時，距離有最大值 \({maximum}\)。"
        ], {}

    if key == "q14":
        table = [(8, 3, Fraction(4, 3)), (4, 2, Fraction(1, 2)), (5, 5, Fraction(3, 5)), (6, 4, Fraction(-1, 2))]
        la, lb, coefficient = table[0] if original else _pick(table, seed)
        value = coefficient * lb * lb
        square = la * la + lb * lb - 2 * value
        length = domain.radical_text(square)
        r = value / (la * la)
        stem = ORIGINAL[key] if original else (
            rf"在坐標平面上，兩向量 \(\vec{{a}}\) 與 \(\vec{{b}}\) 滿足 \(\left | {{ \vec{{a}} }} \right |={la}\)，\(\left | {{ \vec{{b}} }} \right |={lb}\)，"
            rf"且 \(\vec{{a}}\) 在 \(\vec{{b}}\) 上的正射影為 \({tex(coefficient)}\vec{{b}}\)。試回答下列問題。"
            "\n(1)\t求內積 \\(\\vec{a}\\ \\centerdot \\ \\vec{b}\\) 的值。\n(2)\t求 \\(\\left | { \\vec{a}-\\vec{b} } \\right |\\) 的值。"
            "\n(3)\t已知實數r滿足 \\(\\vec{a}\\) 與 \\(\\vec{b}-r\\vec{a}\\) 互相垂直，求r的值。"
        )
        spec = [num("dot", "(1) a·b", value), num("length", "(2) |a-b|", length), num("r", "(3) r", r)]
        return stem, spec, ["下一步：正射影是係數乘上 b，把這個係數乘以 b 的長度平方得到內積，再分別處理長度與垂直條件。"], [
            rf"\(\vec a\cdot\vec b={ft(value)}\)。",
            rf"\(|\vec a-\vec b|={length}\)。",
            rf"\(r={ft(r)}\)。",
        ], {"signed_projection_coefficient": ft(coefficient)}

    raise ValueError(f"unknown U09 source {key}")


def domain_sqrt_fraction(value):
    text = domain.radical_text(value)
    if "sqrt" in text:
        raise ValueError("expected rational square root")
    return Fraction(text)


def build(key, seed, *, reviewed_source=None, figure_loader=None):
    if key not in ORDER or type(seed) is not int or isinstance(seed, bool) or seed < 0:
        raise ValueError("invalid U09 local source label or seed")
    effective_seed = 0 if key in FIXED else seed
    stem, spec, hints, solution, extra = _content(key, effective_seed)
    if reviewed_source is not None:
        if reviewed_source.get("local_key") != key or reviewed_source.get("skill_id") != OWNERS[key]:
            raise ValueError("reviewed U09 source does not match the candidate label")
        if effective_seed == 0:
            stem = reviewed_source["problem_text"]
    parts = [part for part, _ in spec]
    answer = {part["key"]: value for part, value in spec}
    manual_only = key in MANUAL
    display = complete_display(parts, answer)
    if manual_only:
        display = "證明：\n" + "\n".join(solution)
    reference = list(solution)
    if not reference or reference[-1] != "參考答案：" + display:
        reference.append("參考答案：" + display)
    payload = {
        "candidate_source_key": key,
        "source_label": LABELS[key],
        "source_order": ORDER.index(key) + 1,
        "source_type": SOURCE_TYPES[key],
        "skill_id": OWNERS[key],
        "operation": OPERATIONS[key],
        "stage": STAGES[key],
        "seed": seed,
        "question_text": stem,
        "answer": answer,
        "display_answer": display,
        "correct_answer_display": display,
        "feedback_answer": display,
        "answer_contract": {
            "answer_type": "manual_proof" if manual_only else ("multi_part" if len(parts) > 1 else parts[0]["checker"]),
            "parts": parts,
            "structured_parts": True,
            "display_answer": display,
        },
        "show_handwriting": True,
        "runtime_enabled": False,
        "publication_status": "candidate_unpublished",
        "keyboard_groups": list(KEYBOARD),
        "tutor_hints": list(hints),
        "reference_solution": reference,
        "inherited_linked_example": INHERITED_LINKS.get(key),
        "pedagogical_linked_example": PEDAGOGICAL_LINKS.get(key),
        "generator_mode": "original_fallback" if key in FIXED else ("original" if seed == 0 else "variant"),
        "fixed_original": key in FIXED,
        "source_problem_text": ORIGINAL[key],
        "source_id": SOURCE_IDS[key],
        "textbook_original": effective_seed == 0,
        "grading_mode": "manual_reference" if manual_only else "auto",
        "auto_graded": not manual_only,
    }
    payload.update(extra)
    if key in FIXED:
        if key in MANUAL:
            reason = "證明保留教材原題，僅供人工檢視或參考，不自動評分，不計入掌握"
        else:
            reason = "題目依賴教材原圖，無法安全改寫圖形，固定教材原題"
        payload["fixed_reason"] = reason
        payload["variation_status"] = "fixed_original_no_reroll"
    if manual_only:
        payload.update(
            counts_toward_mastery=False,
            mastery_numerator=False,
            mastery_denominator=False,
            requires_handwriting=True,
            response_mode="handwritten_proof",
            visible=True,
            reference_only=True,
            reference_action={"available": True, "requires_learner_request": True},
        )
        payload["answer_contract"]["graded"] = False
    else:
        payload["counts_toward_mastery"] = key not in WORKSHEET
    if key in FIGURES:
        if reviewed_source is None or not callable(figure_loader):
            raise ValueError("reviewed U09 figure and loader are required")
        images = []
        for filename, digest in FIGURES[key]:
            raw = figure_loader(filename, digest)
            if not isinstance(raw, bytes) or not raw.startswith(b"\x89PNG\r\n\x1a\n") or sha256(raw).hexdigest() != digest:
                raise ValueError("reviewed U09 figure bytes changed")
            images.append({
                "file": filename,
                "sha256": digest,
                "image_base64": "data:image/png;base64," + b64encode(raw).decode("ascii"),
                "placement": "stem",
                "role": "question_figure",
            })
        payload["figures"] = images
        payload["image_base64"] = images[0]["image_base64"]
        payload["figure_sha256"] = images[0]["sha256"]
        payload["figure_file"] = images[0]["file"]
        payload["figure_placement"] = "stem"
        payload["figure_usage"] = "question_figure"
    if key in WORKSHEET:
        payload.update(
            chapter_position=WORKSHEET.index(key) + 1,
            chapter_total=len(WORKSHEET),
            records_skill_mastery=False,
            shows_total_score=False,
            counts_toward_mastery=False,
            chapter_heading=f"第 {WORKSHEET.index(key) + 1} 題／共 {len(WORKSHEET)} 題",
        )
    for part in parts:
        example = part.get("answer_format_example", "")
        expected = answer.get(part["key"])
        values = expected if isinstance(expected, list) else [expected]
        for value in values:
            if isinstance(value, list):
                continue
            if example and isinstance(value, str) and len(value) >= 2 and value not in {"○", "×"} and value in example:
                raise ValueError("answer format example discloses the answer")
    if hints:
        for part in parts:
            value = answer.get(part["key"])
            if part.get("scored", True) and isinstance(value, str) and len(value) >= 3 and value in hints[0]:
                if any(ch.isdigit() for ch in value):
                    raise ValueError("first tutor hint discloses the answer")
    return payload


def reference_view(payload):
    return {
        "reference_solution": list(payload.get("reference_solution", [])),
        "display_answer": payload["display_answer"],
        "feedback_answer": payload["feedback_answer"],
    }


def wrong_answer_feedback(payload):
    return {
        "correct": False,
        "display_answer": payload["display_answer"],
        "feedback_answer": payload["feedback_answer"],
        "message": "參考答案：" + payload["feedback_answer"],
    }
