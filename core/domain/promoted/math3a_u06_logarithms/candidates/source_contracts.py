"""Exact Unit 6 source contracts and deterministic candidate generation.

Seed 0 preserves the official Stage 1 wording. Later seeds change parameters
within the same reasoning pattern and recompute the stem, answer, and
reference solution together.
"""
from __future__ import annotations

from fractions import Fraction
import re

from . import domain

SKILL_DEFINITION = "gh_DefinitionOfLogarithm"
SKILL_LAWS = "gh_LogarithmicLaws"
SKILL_CHANGE = "gh_ChangeOfBaseFormula"
SKILL_COMMON = "gh_CommonLogarithmsAndApplications"

SOURCE_SHA256 = "e818a94c54362773b08f00d3cf7557b174bc49a9bf54e78d4f0222d7a6df2b83"

ORDER = (
    "ex1", "pr1", "ex2", "pr2", "ex3", "pr3",
    "ex4", "pr4", "ex5", "pr5", "ex6", "pr6",
    "ex7", "pr7", "ex8", "pr8",
    "ex9", "pr9", "ex10", "pr10", "ex11", "pr11",
    "tf1", "tf2", "tf3", "tf4", "tf5",
    "b1", "b2", "b3", "b4", "b5", "b6", "b7", "b8",
    "a9", "a10", "a11",
)
WORKSHEET = (
    "tf1", "tf2", "tf3", "tf4", "tf5",
    "b1", "b2", "b3", "b4", "b5", "b6", "b7", "b8",
    "a9", "a10", "a11",
)

SOURCE_IDS = {
    "ex1": 2101523, "pr1": 2101526, "ex2": 2101524, "pr2": 2101527, "ex3": 2101525, "pr3": 2101528,
    "ex4": 2101533, "pr4": 2101536, "ex5": 2101534, "pr5": 2101537, "ex6": 2101535, "pr6": 2101538,
    "ex7": 2101545, "pr7": 2101547, "ex8": 2101546, "pr8": 2101548,
    "ex9": 2101552, "pr9": 2101555, "ex10": 2101553, "pr10": 2101556, "ex11": 2101554, "pr11": 2101557,
    "tf1": 2101529, "tf2": 2101539, "tf3": 2101540, "tf4": 2101549, "tf5": 2101558,
    "b1": 2101530, "b2": 2101531, "b3": 2101541, "b4": 2101542, "b5": 2101550, "b6": 2101543,
    "b7": 2101559, "b8": 2101560, "a9": 2101544, "a10": 2101551, "a11": 2101532,
}

LABELS = {
    "ex1": "例題1", "pr1": "隨堂練習1", "ex2": "例題2", "pr2": "隨堂練習2", "ex3": "例題3", "pr3": "隨堂練習3",
    "ex4": "例題4", "pr4": "隨堂練習4", "ex5": "例題5", "pr5": "隨堂練習5", "ex6": "例題6", "pr6": "隨堂練習6",
    "ex7": "例題7", "pr7": "隨堂練習7", "ex8": "例題8", "pr8": "隨堂練習8",
    "ex9": "例題9", "pr9": "隨堂練習9", "ex10": "例題10", "pr10": "隨堂練習10", "ex11": "例題11", "pr11": "隨堂練習11",
    "tf1": "6習題 觀念澄清1", "tf2": "6習題 觀念澄清2", "tf3": "6習題 觀念澄清3",
    "tf4": "6習題 觀念澄清4", "tf5": "6習題 觀念澄清5",
    "b1": "6習題 基礎題1", "b2": "6習題 基礎題2", "b3": "6習題 基礎題3", "b4": "6習題 基礎題4",
    "b5": "6習題 基礎題5", "b6": "6習題 基礎題6", "b7": "6習題 基礎題7", "b8": "6習題 基礎題8",
    "a9": "6習題 進階題9", "a10": "6習題 進階題10", "a11": "6習題 進階題11",
}

SOURCE_TYPES = {
    **{f"ex{i}": "textbook_example" for i in range(1, 12)},
    **{f"pr{i}": "in_class_practice" for i in range(1, 12)},
    **{f"tf{i}": "chapter_exercise" for i in range(1, 6)},
    **{f"b{i}": "basic_exercise" for i in range(1, 9)},
    **{f"a{i}": "advanced_exercise" for i in range(9, 12)},
}

OWNERS = {
    "ex1": SKILL_DEFINITION, "pr1": SKILL_DEFINITION, "ex2": SKILL_DEFINITION, "pr2": SKILL_DEFINITION,
    "ex3": SKILL_DEFINITION, "pr3": SKILL_DEFINITION,
    "ex4": SKILL_LAWS, "pr4": SKILL_LAWS, "ex5": SKILL_LAWS, "pr5": SKILL_LAWS, "ex6": SKILL_LAWS, "pr6": SKILL_LAWS,
    "ex7": SKILL_CHANGE, "pr7": SKILL_CHANGE, "ex8": SKILL_CHANGE, "pr8": SKILL_CHANGE,
    "ex9": SKILL_COMMON, "pr9": SKILL_COMMON, "ex10": SKILL_COMMON, "pr10": SKILL_COMMON,
    "ex11": SKILL_COMMON, "pr11": SKILL_COMMON,
    "tf1": SKILL_DEFINITION, "tf2": SKILL_LAWS, "tf3": SKILL_LAWS, "tf4": SKILL_CHANGE, "tf5": SKILL_COMMON,
    "b1": SKILL_DEFINITION, "b2": SKILL_DEFINITION, "b3": SKILL_LAWS, "b4": SKILL_LAWS,
    "b5": SKILL_CHANGE, "b6": SKILL_LAWS, "b7": SKILL_COMMON, "b8": SKILL_COMMON,
    "a9": SKILL_LAWS, "a10": SKILL_CHANGE, "a11": SKILL_DEFINITION,
}

INHERITED_LINKS = {f"pr{i}": f"例題{i}" for i in range(1, 12)}

STAGES = {
    "ex1": "basic", "pr1": "basic", "ex2": "basic", "pr2": "basic", "ex3": "basic", "pr3": "basic",
    "ex4": "advanced", "pr4": "advanced", "ex5": "advanced", "pr5": "advanced",
    "ex6": "basic", "pr6": "basic",
    "ex7": "advanced", "pr7": "basic", "ex8": "advanced", "pr8": "advanced",
    "ex9": "advanced", "pr9": "advanced", "ex10": "advanced", "pr10": "advanced",
    "ex11": "basic", "pr11": "advanced",
}
STAGES.update({key: "assessment" for key in WORKSHEET})

OPERATIONS = {
    "ex1": "m3a_u06_definition_values_with_zero",
    "pr1": "m3a_u06_definition_values_with_zero",
    "ex2": "m3a_u06_inverse_power_with_reciprocal",
    "pr2": "m3a_u06_inverse_power_direct_and_double",
    "ex3": "m3a_u06_common_log_product_and_quotient",
    "pr3": "m3a_u06_common_log_product_and_quotient",
    "ex4": "m3a_u06_coefficient_combination_integer",
    "pr4": "m3a_u06_coefficient_combination_fractional_arguments",
    "ex5": "m3a_u06_arithmetic_sequence_reverse_index",
    "pr5": "m3a_u06_geometric_sequence_log_combination",
    "ex6": "m3a_u06_reciprocal_log_product_and_radical",
    "pr6": "m3a_u06_three_base_chain_and_negative_fraction",
    "ex7": "m3a_u06_arbitrary_base_product_quotient",
    "pr7": "m3a_u06_same_base_quotient_exact_log",
    "ex8": "m3a_u06_quadratic_exponential_substitution",
    "pr8": "m3a_u06_quadratic_exponential_substitution",
    "ex9": "m3a_u06_tsunami_relative_height",
    "pr9": "m3a_u06_tsunami_absolute_height",
    "ex10": "m3a_u06_log_linearization_and_relation_choice",
    "pr10": "m3a_u06_sound_model_affine_relation",
    "ex11": "m3a_u06_digit_count_three_parts",
    "pr11": "m3a_u06_digit_count_and_leading_digit_four_parts",
    "tf1": "m3a_u06_tf1", "tf2": "m3a_u06_tf2", "tf3": "m3a_u06_tf3", "tf4": "m3a_u06_tf4", "tf5": "m3a_u06_tf5",
    "b1": "m3a_u06_b1", "b2": "m3a_u06_b2", "b3": "m3a_u06_b3", "b4": "m3a_u06_b4",
    "b5": "m3a_u06_b5", "b6": "m3a_u06_b6", "b7": "m3a_u06_b7", "b8": "m3a_u06_b8",
    "a9": "m3a_u06_a9", "a10": "m3a_u06_a10", "a11": "m3a_u06_a11",
}

ORIGINAL = {
    "ex1": "求下列各對數的值：\n(1)\\(log_{ 2 } 8\\)。 (2)\\(log_{ 3 } \\frac { 1 } { 9 }\\)。 (3)\\(log_{ 4 } 1\\)。 (4)\\(log_{ 5 } 5\\sqrt[] { 5 }\\)。",
    "pr1": "求下列各對數的值：\n(1)\\(log_{ 2 } 16\\)。\n(2)\\(log_{ 5 } \\frac { 1 } { 5 }\\)。\n(3)\\(log_{ 6 } 6\\)。\n(4)\\(log_{ 7 } 49\\sqrt[] { 7 }\\)。",
    "ex2": "已知 \\(x=log_{ 2 } 3\\)，求 \\(4 ^ { x }\\) 及 \\(2 ^ { -x }\\) 的值。",
    "pr2": "已知 \\(x=log_{ 3 } 5\\)，求 \\(3 ^ { x }\\) 及 \\(3 ^ { 2x }\\) 的值。",
    "ex3": "求下列各式的值：\n(1)\\(log4+log25\\)。\n(2)\\(log\\frac { 1 } { 6 }-log\\frac { 125 } { 42 }-log56\\)。",
    "pr3": "求下列各式的值：\n(1)\\(log2+log0.2+log5+log0.5\\)。\n(2)\\(log2-log20\\)。",
    "ex4": "求 \\(3log2+log5-2log20\\) 的值。",
    "pr4": "求 \\(2log\\frac { 5 } { 3 }+log\\frac { 27 } { 35 }-log\\frac { 3 } { 14 }\\) 的值。",
    "ex5": "已知 \\(\\left \\langle { a_{ n } } \\right \\rangle\\) 為首項為3、公差為 \\(2\\) 的等差數列，且 \\(loga_{ 1 }\\)、\\(loga_{ 13 }\\)、\\(loga_{ k }\\) 三數也依序形成等差數列，求k的值。",
    "pr5": "已知數列 \\(a_{ 1 } ,\\ a_{ 2 } ,\\ a_{ 3 }\\) 是公比為 \\(\\sqrt[] { 10 }\\) 的等比數列，其中 \\(a_{ 1 }>0\\)，求\n\\(loga_{ 1 } +2loga_{ 2 } -3loga_{ 3 }\\)\n的值。",
    "ex6": "求下列各式的值：\n(1)\\(log_{ 4 } 5\\times log_{ 5 } 4\\)。 (2)\\(log_{ 8 } \\sqrt[] { 2 }\\)。",
    "pr6": "求下列各式的值：\n(1)\\(log_{ 3 } 5\\times log_{ 5 } 7\\times log_{ 7 } 9\\)。 (2)\\(log_{ 25 } \\frac { 1 } { 5 }\\)。",
    "ex7": "求 \\(2log_{ 6 } 2+log_{ 6 } 45-log_{ 6 } 5\\) 的值。",
    "pr7": "求 \\(log_{ 2 } 24-log_{ 2 } 8\\) 的值。",
    "ex8": "解方程式 \\(4 ^ { x } -2 ^ { x+1 }=3\\)。",
    "pr8": "解方程式 \\(100 ^ { x } +3\\times 10 ^ { x } =10\\)。",
    "ex9": "海嘯是一種有強大破壞力的海浪，其強度規模的等級I與該海嘯的平均海浪高度H（公尺）有著以下的關係式：\n\\(I=\\frac { 1 } { 2 }+log_{ 2 } H\\)。\n問：海嘯等級 \\(4\\) 的平均海浪高度為等級 \\(3\\) 的幾倍？",
    "pr9": "承例題，已知當海嘯等級 \\(2\\) 時，人會被海浪沖走，求此時的平均海浪高度（公尺）。（四捨五入到小數點以下第一位）",
    "ex10": "某生認為兩物理量 \\(s,\\ t\\)（都是正數）會滿足某等式關係，為了驗證，他做了實驗，並分別將實驗值 \\(s,\\ t\\) 取對數得 \\(x=logs,\\ y=logt\\)，如下表所示。\n\\(\\begin{array}{|c|c|c||c|c|c|}\\hline s & 1 & \\cdots & x=\\log s & 0 & \\cdots \\\\ \\hline t & 10 & \\cdots & y=\\log t & 1 & \\cdots \\\\ \\hline \\end{array}\\)\n該生將所得的x與y的對應值 \\(\\left ( { x,\\ y } \\right )\\) 在坐標平面上標出，發現它們都落在通過點 \\(\\left ( { 0,\\ 1 } \\right )\\) 且斜率為 \\(\\frac { 1 } { 2 }\\) 的直線 \\(\\Gamma\\) 上。\n(1)\t求直線 \\(\\Gamma\\) 的方程式。\n(2)\t物理量 \\(s,\\ t\\) 所滿足的等式最可能為下列哪一選項？\n①\\(s=logt\\)　②\\(s ^ { 2 }=logt\\)　③\\(t=10 ^ { s }\\)　④\\(t=10s\\)　⑤\\(t=10\\sqrt[] { s }\\)",
    "pr10": "聲音的強度是用每平方公尺多少瓦特（W/\\(m ^ { 2 }\\)）來衡量，測得聲音的強度w瓦特與其音量d分貝之間的關係式為 \\(d=10\\log\\frac { w } { 10^{-12} }\\)。令 \\(w=10 ^ { x }\\)、\\(d=y\\)，求出y對x的關係式（表示成 \\(y=ax+b\\)）。",
    "ex11": "回答以下各小題：\n(1)\\(2 ^ { 50 }\\) 是幾位數？\n(2)\\(3 ^ { 200 } \\times 7 ^ { 1000 }\\) 是幾位數？\n(3)將 \\(0.5 ^ { 500 }\\) 表示成小數時，從小數點後第幾位開始出現不為 \\(0\\) 的數字？",
    "pr11": "回答以下各小題：\n(1)\t\\(4 ^ { 40 } \\times 3 ^ { 100 }\\) 是幾位數？最高位數字為何？\n(2)\t將 \\(0.4 ^ { 100 }\\) 表示成小數時，從小數點後第幾位開始出現不為 \\(0\\) 的數字？\n此不為 \\(0\\) 的數字為何？",
    "tf1": "下列敘述對的打「○」，錯的打「╳」。\n\\(2 ^ { log_{ 2 } 3 }=3\\)。",
    "tf2": "下列敘述對的打「○」，錯的打「╳」。\n\\(log\\left ( { 5+9 } \\right )=log5\\times log9\\)。",
    "tf3": "下列敘述對的打「○」，錯的打「╳」。\n\\(log\\sqrt[] { 5 }=\\frac { 1 } { 2 }log5\\)。",
    "tf4": "下列敘述對的打「○」，錯的打「╳」。\n\\(log_{ 2 } 3=\\frac { 1 } { log_{ 3 } 2 }\\)。",
    "tf5": "下列敘述對的打「○」，錯的打「╳」。\n若 \\(loga=5.67\\)，則a的整數部分為 \\(5\\) 位數。",
    "b1": "利用對數的定義，求出下列各對數的值：\n(1)\\(log_{ 2 } \\sqrt[3] { 4 }\\)。 (2)\\(log_{ \\frac { 1 } { 3 } } 27\\)。",
    "b2": "已知 \\(x=log_{ 5 } 7\\)，求 \\(25 ^ { x }\\) 及 \\(5 ^ { -x }\\) 的值。",
    "b3": "求下列各式的值：\n(1)\\(log15+log\\frac { 2 } { 3 }\\)。\n(2)\\(log30-log\\sqrt[] { 15 }-log\\sqrt[] { 6 }\\)。",
    "b4": "求 \\(log\\frac { 4 } { 7 }+\\frac { 1 } { 2 }log49-\\frac { 4 } { 3 }log\\sqrt[] { 8 }\\) 的值。",
    "b5": "求下列各式的值：\n(1)\\(log_{ 16 } 64\\)。\n(2)\\(log_{ 2 } 3\\times log_{ 3 } 7\\times log_{ 7 } 8\\)。",
    "b6": "求 \\(log_{ 2 } \\frac { 4\\sqrt[] { 3 } } { 3 }+\\frac { 1 } { 2 }log_{ 2 } 6\\) 的值。",
    "b7": "二次世界大戰製造轟炸機時發現：製造第n架轟炸機所需的工時為T（年），且T與n之間的關係為\n\\(T=\\left ( { \\frac { 4 } { 5 } } \\right ) ^ { log_{ 2 } n }\\)。\n(1)\t求製造第 \\(4\\) 架轟炸機所需的時間（年）。\n(2)\t問：製造第 \\(6\\) 架轟炸機所需的時間是第 \\(3\\) 架的幾倍？",
    "b8": "將 \\(0.05 ^ { 4321 }\\) 表示成小數時，從小數點後第幾位開始出現不為 \\(0\\) 的數字？",
    "a9": "已知 \\(f\\left ( { x } \\right )=log_{ \\sqrt[] { 3 } } x\\)，且 \\(f\\left ( { a } \\right )-f\\left ( { b } \\right )=6\\)，求 \\(\\frac { a } { b }\\) 的值。",
    "a10": "做某項試驗共有三種可能的結果，其發生的機率分別為 \\(\\frac { 1 } { log_{ k } 4 }\\)、\\(\\frac { 1 } { log_{ k } 8 }\\)、\n\\(\\frac { 1 } { log_{ k } 64 }\\)，求實數k的值。",
    "a11": "解方程式 \\(9 ^ { x } +4\\times 3 ^ { x } -45=0\\)。",
}

ORIGINAL_SOLUTIONS = {
    "ex1": "(1)\t因為\\(8=2 ^ { 3 }\\)，所以\\(log_{ 2 } 8=3\\)。\n(2)\t因為\\(\\frac { 1 } { 9 }=3 ^ { -2 }\\)，所以\\(log_{ 3 } \\frac { 1 } { 9 }=-2\\)。\n(3)\t因為\\(1=4 ^ { 0 }\\)，所以\\(log_{ 4 } 1=0\\)。\n(4)\t因為\\(5\\sqrt[] { 5 }=5\\times 5 ^ { \\frac { 1 } { 2 } } =5 ^ { \\frac { 3 } { 2 } }\\)，所以\\(log_{ 5 } 5\\sqrt[] { 5 }=\\frac { 3 } { 2 }\\)。",
    "ex2": "因為\\(x=log_{ 2 } 3\\)，所以\\(2 ^ { x } =3\\)。\n故\n\\(4 ^ { x } =\\left ( { 2 ^ { x } } \\right ) ^ { 2 } =3 ^ { 2 } =9\\),\n\\(2 ^ { -x } =\\left ( { 2 ^ { x } } \\right ) ^ { -1 } =3 ^ { -1 } =\\frac { 1 } { 3 }\\)。",
    "ex3": "(1)\\(log4+log25=log\\left ( { 4\\times 25 } \\right )=log100=2\\)。\n(2)\t\\(log\\frac { 1 } { 6 }-log\\frac { 125 } { 42 }-log56=log\\left ( { \\frac { 1 } { 6 }\\div \\frac { 125 } { 42 }\\div 56 } \\right )=log\\left ( { \\frac { 1 } { 6 }\\times \\frac { 42 } { 125 }\\times \\frac { 1 } { 56 } } \\right )\\)\n\\(=log\\frac { 1 } { 1000 }=-3\\)。",
    "ex4": "\\(3log2+log5-2log20=log2 ^ { 3 } +log5-log20 ^ { 2 }\\)\n\\(=log\\frac { 8\\times 5 } { 400 }=log\\frac { 1 } { 10 }=-1\\)。",
    "ex5": "由題意可得\\(a_{ 1 } =3\\)、\\(a_{ 13 } =3+12\\times 2=27\\)，且\\(loga_{ k } -log27=log27-log3\\)。\n化簡得\\(loga_{ k } =2log27-log3=log\\frac { 27 ^ { 2 } } { 3 }=log243\\)，即\\(a_{ k } =243\\)。\n再利用等差數列的一般式，得\\(a_{ k } =3+\\left ( { k-1 } \\right )\\times 2=243\\)，\n解得\\(k=121\\)。",
    "ex6": "(1)\t\\(log_{ 4 } 5\\times log_{ 5 } 4=\\frac { log5 } { log4 }\\times \\frac { log4 } { log5 }=1\\)。\n(2)\t\\(log_{ 8 } \\sqrt[] { 2 }=\\frac { log\\sqrt[] { 2 } } { log8 }=\\frac { log2 ^ { \\frac { 1 } { 2 } } } { log2 ^ { 3 } }=\\frac { \\frac { 1 } { 2 }\\times log2 } { 3\\times log2 }=\\frac { 1 } { 6 }\\)。",
    "ex7": "\\(2log_{ 6 } 2+log_{ 6 } 45-log_{ 6 } 5=2\\times \\frac { log2 } { log6 }+\\frac { log45 } { log6 }-\\frac { log5 } { log6 }\\)\n\\(=\\frac { log2 ^ { 2 } +log45-log5 } { log6 }=\\frac { log\\frac { 4\\times 45 } { 5 } } { log6 }=\\frac { log36 } { log6 }=\\frac { 2log6 } { log6 }=2\\)。",
    "ex8": "令\\(t=2 ^ { x }\\)，方程式可化為\n\\(t ^ { 2 } -2t-3=0\\)，\n即\\(\\left ( { t-3 } \\right )\\left ( { t+1 } \\right )=0\\)，解得\n\\(t=3\\)或\\(-1\\)，\n但因為\\(t=2 ^ { x } >0\\)，所以\\(t=-1\\)不合。由\\(t=3\\)可得\n\\(2 ^ { x } =3\\)，\n解得\\(x=log_{ 2 } 3\\)。",
    "ex9": "令海嘯等級3與4的平均浪高分別為\\(\\alpha\\)與\\(\\beta\\)。\n由題意可得：\n\\(3=\\frac { 1 } { 2 }+log_{ 2 } \\alpha\\),\t①\n\\(4=\\frac { 1 } { 2 }+log_{ 2 } \\beta\\),\t②\n由①可得\\(log_{ 2 } \\alpha =\\frac { 5 } { 2 }\\)，即\n\\(\\alpha =2 ^ { \\frac { 5 } { 2 } }\\)。\n由②可得\\(log_{ 2 } \\beta =\\frac { 7 } { 2 }\\)，即\n\\(\\beta =2 ^ { \\frac { 7 } { 2 } }\\)。\n因此，\n\\(\\frac { \\beta } { \\alpha }=2 ^ { \\frac { 7 } { 2 }-\\frac { 5 } { 2 } } =2\\)。\n故海嘯等級4的平均浪高為等級3的2倍。",
    "ex10": "(1)\t因為\\(\\left ( { x,\\ y } \\right )\\)通過\\(\\left ( { 0,\\ 1 } \\right )\\)且斜率為\\(\\frac { 1 } { 2 }\\)，所以利用點斜式可得直線方程式為\n\\(y-1=\\frac { 1 } { 2 }\\left ( { x-0 } \\right )\\)，\n整理得\\(x-2y+2=0\\)。\n(2)\t將\\(x=logs\\)與\\(y=logt\\)代入\\(x-2y+2=0\\)，得\n\\(logs-2logt+2=0\\)，\n利用對數律可得\n\\(log\\frac { s } { t ^ { 2 } }=-2\\)，\n再由對數的定義可得\n\\(\\frac { s } { t ^ { 2 } }=10 ^ { -2 }\\)，\n整理可得\\(t ^ { 2 } =100s\\)，即\\(t=10\\sqrt[] { s }\\)（因為\\(s,\\ t\\)都是正數），\n故選⑤。",
    "ex11": "(1)\t因為\n\\(2 ^ { 50 } =\\left ( { 10 ^ { log2 } } \\right ) ^ { 50 } =10 ^ { 50log2 } \\approx 10 ^ { 15.05 }\\)\n\\(=10 ^ { 0.05 } \\times 10 ^ { 15 } \\approx 1.1\\times 10 ^ { 15 }\\)，\n所以\\(2 ^ { 50 }\\)是最高位數字為1的16位數。\n可看出此結果與之前直接利用計算機求得的位數是相同的。\n(2)\t因為\n\\(3 ^ { 200 } \\times 7 ^ { 1000 } =\\left ( { 10 ^ { log3 } } \\right ) ^ { 200 } \\times \\left ( { 10 ^ { log7 } } \\right ) ^ { 1000 } =10 ^ { 200log3+1000log7 } \\approx 10 ^ { 940.52 }\\)\n\\(=10 ^ { 0.52 } \\times 10 ^ { 940 } \\approx 3.3\\times 10 ^ { 940 }\\)，\n所以\\(3 ^ { 200 } \\times 7 ^ { 1000 }\\)是最高位數字為3的941位數。\n(3)\t因為\n\\(0.5 ^ { 500 } =2 ^ { -500 } =\\left ( { 10 ^ { log2 } } \\right ) ^ { -500 } =10 ^ { -500log2 } \\approx 10 ^ { -150.51 }\\)\n\\(=10 ^ { 0.49 } \\times 10 ^ { -151 } \\approx 3.1\\times 10 ^ { -151 }\\)，\n所以將\\(0.5 ^ { 500 }\\)表示成小數時，從小數點後第151位開始出現不為0的數字。",
}

TABLE_E10 = r"\begin{array}{|c|c|c||c|c|c|}\hline s & 1 & \cdots & x=\log s & 0 & \cdots \\ \hline t & 10 & \cdots & y=\log t & 1 & \cdots \\ \hline \end{array}"
S9_RELATION = r"例題9給定的關係式：\(I=\frac { 1 } { 2 }+log_{ 2 } H\)。"
KEYBOARD = ["logarithm", "fraction", "nth_root", "parentheses", "negative", "choice"]


def _idx(seed: int, count: int) -> int:
    return (seed - 1) % count


def _part(key, label, answer, checker, **extra):
    part = {"key": key, "label": label, "checker": checker}
    part.update(extra)
    return part, answer


def _num(key, label, answer, example="例如：填入數值或分數", **extra):
    return _part(key, label, str(answer), "scalar", answer_format_example=example, input_type="math", **extra)


def _tf(answer):
    return _part("choice", "判斷", answer, "true_false",
                 choices=[{"label": "○", "text": "○"}, {"label": "×", "text": "╳"}], input_type="true_false")


def _ft(value) -> str:
    return domain.fraction_text(value)


def _tex(value) -> str:
    return domain.tex_fraction(value)


def _common_log_operand(value) -> str:
    """Keep the entire rational value inside the logarithm on the student page."""
    value = domain.frac(value)
    if value.denominator == 1:
        return f"log{value.numerator}"
    return rf"\log\left({_tex(value)}\right)"


def _log_answer(argument, base) -> str:
    return domain.log_text(argument, base)


def _common_log_value(argument) -> str:
    value = domain.exact_log(argument, 10)
    if value is None:
        raise ValueError("variant common logarithm is not rational")
    return _ft(value)


def _content(key: str, seed: int):
    variant = seed != 0
    pick = lambda options: options[_idx(seed, len(options))]
    if key in {"ex1", "pr1"}:
        return _definition_values(key, variant, pick)
    if key in {"ex2", "pr2", "b2"}:
        return _inverse_power(key, variant, pick)
    if key in {"ex3", "pr3", "b3"}:
        return _common_logs(key, variant, pick)
    if key in {"ex4", "pr4", "b4", "b6"}:
        return _combinations(key, variant, pick)
    if key in {"ex5", "pr5"}:
        return _sequences(key, variant, pick)
    if key in {"ex6", "pr6", "b5", "ex7", "pr7"}:
        return _change_base(key, variant, pick)
    if key in {"ex8", "pr8", "a11"}:
        return _substitution(key, variant, pick)
    if key in {"ex9", "pr9"}:
        return _tsunami(key, variant, pick)
    if key in {"ex10", "pr10"}:
        return _models(key, variant, pick)
    if key in {"ex11", "pr11", "b8"}:
        return _digits(key, variant, pick)
    if key.startswith("tf"):
        return _true_false(key, variant, pick)
    if key == "b1":
        return _b1(variant, pick)
    if key == "b7":
        return _b7(variant, pick)
    if key == "a9":
        return _a9(variant, pick)
    if key == "a10":
        return _a10(variant, pick)
    raise KeyError(key)


def _definition_values(key, variant, pick):
    if not variant:
        stem = ORIGINAL[key]
        answers = ("3", "-2", "0", "3/2") if key == "ex1" else ("4", "-1", "1", "5/2")
        solution = [ORIGINAL_SOLUTIONS["ex1"]] if key == "ex1" else [
            r"(1) \(16=2^4\)，所以值為 4。",
            r"(2) \(\frac15=5^{-1}\)，所以值為 -1。",
            r"(3) \(6=6^1\)，所以值為 1。",
            r"(4) \(49\sqrt7=7^{5/2}\)，所以值為 \(\frac52\)。",
        ]
    elif key == "ex1":
        base, power, other, neg, zero_base, root_base = pick([
            (3, 4, 2, 3, 6, 7),
            (2, 5, 5, 2, 9, 3),
            (4, 3, 7, 1, 5, 2),
        ])
        arguments = (base ** power, Fraction(1, other ** neg), 1)
        answers = (
            _ft(domain.exact_log(arguments[0], base)),
            _ft(domain.exact_log(arguments[1], other)),
            _ft(domain.exact_log(1, zero_base)),
            "3/2",
        )
        stem = (
            "求下列各對數的值：\n"
            rf"(1)\(log_{{ {base} }} {base ** power}\)。 "
            rf"(2)\(log_{{ {other} }} \frac {{ 1 }} {{ {other ** neg} }}\)。 "
            rf"(3)\(log_{{ {zero_base} }} 1\)。 "
            rf"(4)\(log_{{ {root_base} }} {root_base}\sqrt[] {{ {root_base} }}\)。"
        )
        solution = ["把各真數寫成底數的次方，再讀出指數；真數為 1 時指數為 0。"]
    else:
        base, power, other, same, root_base = pick([
            (3, 3, 4, 5, 2),
            (2, 3, 7, 8, 5),
            (5, 3, 2, 9, 3),
        ])
        answers = (
            _ft(domain.exact_log(base ** power, base)),
            _ft(domain.exact_log(Fraction(1, other), other)),
            _ft(domain.exact_log(same, same)),
            "5/2",
        )
        stem = (
            "求下列各對數的值：\n"
            rf"(1)\(log_{{ {base} }} {base ** power}\)。" + "\n"
            rf"(2)\(log_{{ {other} }} \frac {{ 1 }} {{ {other} }}\)。" + "\n"
            rf"(3)\(log_{{ {same} }} {same}\)。" + "\n"
            rf"(4)\(log_{{ {root_base} }} {root_base ** 2}\sqrt[] {{ {root_base} }}\)。"
        )
        solution = ["把真數寫成底數的次方。真數等於底數時，對數值為 1；倒數對應負指數。"]
    parts = [_num(f"p{i}", f"({i})", answers[i - 1]) for i in range(1, 5)]
    hints = ["下一步：把每一個真數改寫成與底數相同的底的次方，再看指數是多少。"]
    return stem, parts, hints, solution, {"required_cases": ["positive_power", "negative_power", "zero" if key == "ex1" else "equal_base", "fractional_power"]}


def _inverse_power(key, variant, pick):
    if key == "pr2":
        if not variant:
            stem = ORIGINAL[key]
            answers = ("5", "25")
            solution = [r"由 \(x=log_3 5\) 得 \(3^x=5\)，所以 \(3^{2x}=(3^x)^2=25\)。"]
        else:
            base, value = pick([(2, 7), (5, 3), (4, 6)])
            answers = (str(value), str(value ** 2))
            stem = rf"已知 \(x=log_{{ {base} }} {value}\)，求 \({base} ^ {{ x }}\) 及 \({base} ^ {{ 2x }}\) 的值。"
            solution = [rf"\({base}^x={value}\)，\({base}^{{2x}}=({base}^x)^2={value ** 2}\)。"]
        hints = ["下一步：先由對數的定義寫出底數的 x 次方，再把另一個指數式改寫成它的平方。"]
        methods = ["direct_inverse", "double_exponent"]
    else:
        if not variant:
            stem = ORIGINAL[key]
            answers = ("9", "1/3") if key == "ex2" else ("49", "1/7")
            solution = [ORIGINAL_SOLUTIONS["ex2"]] if key == "ex2" else [
                r"由 \(x=log_5 7\) 得 \(5^x=7\)。",
                r"\(25^x=(5^x)^2=49\)，\(5^{-x}=\frac{1}{5^x}=\frac17\)。",
            ]
        else:
            base, value, square = pick([(3, 4, 9), (2, 5, 4), (4, 3, 16)])
            answers = (str(value ** 2), _ft(Fraction(1, value)))
            stem = rf"已知 \(x=log_{{ {base} }} {value}\)，求 \({square} ^ {{ x }}\) 及 \({base} ^ {{ -x }}\) 的值。"
            solution = [rf"\({base}^x={value}\)。平方底的次方為 {value ** 2}，負指數取倒數，得 \(\frac1{{{value}}}\)。"]
        hints = ["下一步：由對數定義寫出底數的 x 次方，再處理平方與負指數；負指數要取倒數。"]
        methods = ["squared_base", "negative_exponent_reciprocal"]
    parts = [_num("p1", "第一個值", answers[0]), _num("p2", "第二個值", answers[1])]
    return stem, parts, hints, solution, {"subtask_methods": methods}


def _common_logs(key, variant, pick):
    if not variant:
        stem = ORIGINAL[key]
        answers = {"ex3": ("2", "-3"), "pr3": ("0", "-1"), "b3": ("1", "1/2")}[key]
        if key == "ex3":
            solution = [ORIGINAL_SOLUTIONS[key]]
        elif key == "pr3":
            solution = [r"(1) \(\log(2\times0.2\times5\times0.5)=\log1=0\)。", r"(2) \(\log\frac{2}{20}=\log\frac1{10}=-1\)。"]
        else:
            solution = [r"(1) \(\log\left(15\times\frac23\right)=\log10=1\)。",
                        r"(2) \(\log\frac{30}{\sqrt{15}\sqrt6}=\log\sqrt{10}=\frac12\)。"]
    else:
        first, second = pick([
            (Fraction(1000), Fraction(1, 100)),
            (Fraction(10), Fraction(1, 10)),
            (Fraction(100), Fraction(1, 1000)),
        ])
        answers = (_common_log_value(first), _common_log_value(second))
        if key == "pr3":
            stem = (
                "求下列各式的值：\n"
                rf"(1)\({_common_log_operand(first / 2)}+log2\)。" + "\n"
                rf"(2)\(log1-{_common_log_operand(1 / second)}\)。"
            )
        elif key == "b3":
            stem = (
                "求下列各式的值：\n"
                rf"(1)\({_common_log_operand(first / 5)}+log5\)。" + "\n"
                rf"(2)\({_common_log_operand(second * 4)}-log\sqrt[] {{ 16 }}\)。"
            )
            # second product: log(4 second) - log 4 = log second
            answers = (_common_log_value(first), _common_log_value(second))
        else:
            stem = (
                "求下列各式的值：\n"
                rf"(1)\({_common_log_operand(first / 4)}+log4\)。" + "\n"
                rf"(2)\({_common_log_operand(second / 2)}-log\frac {{ 1 }} {{ 2 }}\)。"
            )
        solution = ["利用積的對數等於對數相加、商的對數等於對數相減，合併後再依定義求值。"]
    parts = [_num("p1", "(1)", answers[0]), _num("p2", "(2)", answers[1])]
    hints = ["下一步：用對數的加法對應真數相乘、減法對應真數相除，把每一小題合併成一個對數。"]
    return stem, parts, hints, solution, {"subtask_methods": ["product", "quotient"]}


def _combinations(key, variant, pick):
    if not variant:
        stem = ORIGINAL[key]
        answer = {"ex4": "-1", "pr4": "1", "b4": "0", "b6": "5/2"}[key]
        solution = {
            "ex4": [ORIGINAL_SOLUTIONS["ex4"]],
            "pr4": [r"\(2\log\frac53+\log\frac{27}{35}-\log\frac3{14}=\log\left(\frac{25}{9}\times\frac{27}{35}\times\frac{14}{3}\right)=\log10=1\)。"],
            "b4": [r"\(\log\frac47+\frac12\log49-\frac43\log\sqrt8=\log\left(\frac47\times7\div4\right)=\log1=0\)。"],
            "b6": [r"\(\log_2\frac{4\sqrt3}{3}+\frac12\log_2 6=\log_2(4\sqrt2)=\log_2 2^{5/2}=\frac52\)。"],
        }[key]
    elif key == "ex4":
        coefficient, first, second, divisor, divisor_power = pick([
            (3, 2, 5, 2, 2),
            (2, 5, 4, 10, 2),
            (2, 2, 25, 10, 2),
        ])
        argument = Fraction(first ** coefficient * second, divisor ** divisor_power)
        answer = _common_log_value(argument)
        stem = rf"求 \({coefficient}log{first}+log{second}-{divisor_power}log{divisor}\) 的值。"
        solution = [rf"係數移到指數後合併，真數為 \(\frac{{{first ** coefficient}\times {second}}}{{{divisor}^{{{divisor_power}}}}}\)，值為 {answer}。"]
    elif key == "pr4":
        result = pick([Fraction(100), Fraction(1, 10), Fraction(1000)])
        answer = _common_log_value(result)
        stem = rf"求 \(2log\frac {{ {_ft(result)} }} {{ 2 }}+log4-{_common_log_operand(result)}\) 的值。"
        # 2 log(result/2) + log 4 - log result = log(result^2 / 4 * 4 / result) = log result
        solution = [rf"把係數移到真數的指數，再合併成一個對數，得到 \({_common_log_operand(result)}\)。"]
    elif key == "b4":
        result = pick([Fraction(10), Fraction(100), Fraction(1, 10)])
        answer = _common_log_value(result)
        stem = rf"求 \(log\frac {{ {_ft(result)} }} {{ 3 }}+\frac {{ 1 }} {{ 2 }}log9-\frac {{ 2 }} {{ 3 }}log\sqrt[] {{ 1 }}\) 的值。"
        solution = [rf"合併後得到 \({_common_log_operand(result)}\)。"]
    else:
        exponent = pick([Fraction(3, 2), Fraction(7, 2), Fraction(-1, 2)])
        answer = _ft(exponent)
        # log2 of 2^exponent. Represent half powers with radicals when needed.
        if exponent == Fraction(3, 2):
            argument = r"2\sqrt[] { 2 }"
        elif exponent == Fraction(7, 2):
            argument = r"8\sqrt[] { 2 }"
        else:
            argument = r"\frac { 1 } { \sqrt[] { 2 } }"
        stem = rf"求 \(log_{{ 2 }} \frac {{ {argument} }} {{ \sqrt[] {{ 2 }} }}+\frac {{ 1 }} {{ 2 }}log_{{ 2 }} 2\) 的值。"
        solution = [rf"把根式寫成 2 的分數次方，得到指數 {_tex(exponent)}。"]
    parts = [_num("value", "值", answer)]
    hints = ["下一步：先把對數前面的係數移成真數的指數，再用乘積與商的對數律合併。"]
    return stem, parts, hints, solution, {}


def _sequences(key, variant, pick):
    if key == "ex5":
        if not variant:
            stem = ORIGINAL[key]
            answer = "121"
            solution = [ORIGINAL_SOLUTIONS[key]]
            first, difference, middle = 3, 2, 13
        else:
            # Each middle term is first + (middle - 1) * difference, and the
            # target a_middle^2 / a_1 is checked to be a later term of the same sequence.
            first, difference, middle = pick([(3, 2, 7), (1, 2, 5), (4, 2, 7)])
            stem = (
                rf"已知 \(\left \langle {{ a_{{ n }} }} \right \rangle\) 為首項為{first}、公差為 \({difference}\) 的等差數列，"
                rf"且 \(loga_{{ 1 }}\)、\(loga_{{ {middle} }}\)、\(loga_{{ k }}\) 三數也依序形成等差數列，求k的值。"
            )
            solution = ["由對數成等差得到第三項真數，再代回等差數列的一般項求項次。"]
        answer = str(domain.arithmetic_index(first, difference, middle))
        hints = ["下一步：先求出中間那個數列項，再利用三個對數成等差數列的條件，列出第三個真數滿足的等式。"]
        return stem, [_num("k", "k 的值", answer, "例如：填入正整數")], hints, solution, {}

    if not variant:
        stem = ORIGINAL[key]
        ratio_log = Fraction(1, 2)
        coefficients = (1, 2, -3)
        solution = [r"\(a_2=a_1\sqrt{10}\)，\(a_3=10a_1\)。代入後首項的對數消去，結果為 -2。"]
    else:
        ratio_log, coefficients = pick([
            (Fraction(1, 2), (2, -1, -1)),
            (Fraction(1), (1, 1, -2)),
            (Fraction(2), (3, -2, -1)),
        ])
        ratio = {Fraction(1, 2): r"\sqrt[] { 10 }", Fraction(1): "10", Fraction(2): "100"}[ratio_log]
        c1, c2, c3 = coefficients
        def term(coefficient, index):
            sign = "+" if coefficient > 0 else "-"
            magnitude = abs(coefficient)
            prefix = "" if magnitude == 1 else str(magnitude)
            return f"{sign}{prefix}loga_{{ {index} }}"
        expression = f"{'' if c1 == 1 else c1}loga_{{ 1 }} {term(c2, 2)} {term(c3, 3)}"
        stem = (
            rf"已知數列 \(a_{{ 1 }} ,\ a_{{ 2 }} ,\ a_{{ 3 }}\) 是公比為 \({ratio}\) 的等比數列，其中 \(a_{{ 1 }}>0\)，求" + "\n"
            rf"\({expression}\)" + "\n的值。"
        )
        solution = ["把後兩項用首項與公比表示，係數和為 0 時首項消去，再計算公比的對數。"]
    answer = _ft(domain.geometric_log_combination(ratio_log, coefficients))
    hints = ["下一步：用首項和公比表示後面的項，把各項取對數後代入，觀察首項的對數能否消去。"]
    return stem, [_num("value", "值", answer)], hints, solution, {}


def _change_base(key, variant, pick):
    if key == "ex6":
        if not variant:
            answers = ("1", "1/6")
            stem = ORIGINAL[key]
            solution = [ORIGINAL_SOLUTIONS[key]]
        else:
            base_power, root_power = pick([(2, 4), (4, 2), (3, 3)])
            second = domain.exact_log(Fraction(1), 2)
            # log_{b^base_power}(sqrt(b)) = (1/2)/base_power
            second_value = Fraction(1, 2 * base_power)
            prime = pick([2, 3])
            answers = ("1", _ft(second_value))
            stem = (
                "求下列各式的值：\n"
                rf"(1)\(log_{{ {prime ** 2} }} {prime + 3}\times log_{{ {prime + 3} }} {prime ** 2}\)。 "
                rf"(2)\(log_{{ {prime ** base_power} }} \sqrt[] {{ {prime} }}\)。"
            )
            solution = ["第一小題的兩個對數互為倒數；第二小題把底數與真數寫成同一底數的次方。"]
        parts = [_num("p1", "(1)", answers[0]), _num("p2", "(2)", answers[1])]
        hints = ["下一步：把不同底的對數換成同底的對數相除，觀察分子與分母能否約分。"]
        return stem, parts, hints, solution, {"subtask_methods": ["reciprocal_product", "radical_change_of_base"]}
    if key == "pr6":
        if not variant:
            answers = ("2", "-1/2")
            stem = ORIGINAL[key]
            solution = [r"(1) 連鎖相乘後為 \(\log_3 9=2\)。", r"(2) \(\frac15=25^{-1/2}\)，所以值為 \(-\frac12\)。"]
        else:
            end, base, argument_power = pick([(8, 9, -1), (16, 4, -2), (32, 27, -1)])
            first = domain.require_rational_log(end, 2)
            # chain log2 a * loga b * logb end = log2 end, start base 2
            if base == 9:
                second_arg = Fraction(1, 3) ** argument_power if argument_power > 0 else 3
                second_base = 9
                negative = domain.require_rational_log(Fraction(1, 3), 9)
                second_text = r"\frac { 1 } { 3 }"
            elif base == 4:
                negative = domain.require_rational_log(Fraction(1, 4), 4)
                second_base = 4
                second_text = r"\frac { 1 } { 4 }"
            else:
                negative = domain.require_rational_log(Fraction(1, 3), 27)
                second_base = 27
                second_text = r"\frac { 1 } { 3 }"
            answers = (_ft(first), _ft(negative))
            stem = (
                "求下列各式的值：\n"
                rf"(1)\(log_{{ 2 }} 5\times log_{{ 5 }} 7\times log_{{ 7 }} {end}\)。 "
                rf"(2)\(log_{{ {second_base} }} {second_text}\)。"
            )
            solution = ["三個對數連鎖相乘後，中間的底與真數消去；第二小題把真數寫成底數的分數次方。"]
        parts = [_num("p1", "(1)", answers[0]), _num("p2", "(2)", answers[1])]
        hints = ["下一步：用換底公式把連鎖的對數寫成分數，找出可以消去的部分；另一小題注意真數是否小於 1。"]
        return stem, parts, hints, solution, {"subtask_methods": ["three_base_chain", "negative_fractional_log"]}
    if key == "b5":
        if not variant:
            answers = ("3/2", "3")
            stem = ORIGINAL[key]
            solution = [r"(1) \(\log_{16}64=\frac{\log 2^6}{\log 2^4}=\frac32\)。", r"(2) 連鎖相乘得 \(\log_2 8=3\)。"]
        else:
            base_exp, arg_exp, end = pick([(3, 5, 9), (2, 5, 27), (4, 3, 81)])
            first = Fraction(arg_exp, base_exp)
            second = domain.require_rational_log(end, 3)
            answers = (_ft(first), _ft(second))
            stem = (
                "求下列各式的值：\n"
                rf"(1)\(log_{{ {2 ** base_exp} }} {2 ** arg_exp}\)。" + "\n"
                rf"(2)\(log_{{ 3 }} 5\times log_{{ 5 }} 7\times log_{{ 7 }} {end}\)。"
            )
            solution = ["把底數和真數寫成相同底數的次方；連鎖乘積消去中間項。"]
        parts = [_num("p1", "(1)", answers[0]), _num("p2", "(2)", answers[1])]
        hints = ["下一步：第一小題統一底數後比較指數；第二小題用換底公式處理三個對數的乘積。"]
        return stem, parts, hints, solution, {"subtask_methods": ["same_power_change_of_base", "three_log_chain"]}
    if key == "ex7":
        if not variant:
            answer = "2"
            stem = ORIGINAL[key]
            solution = [ORIGINAL_SOLUTIONS[key]]
        else:
            base, power, factor, multiple, divisor = pick([
                (5, 2, 5, 10, 2),
                (3, 2, 3, 6, 2),
                (7, 2, 7, 14, 2),
            ])
            argument = Fraction(factor ** power * multiple, divisor)
            value = domain.exact_log(argument, base)
            if value is None:
                raise ValueError("variant logarithm is not rational")
            answer = _ft(value)
            stem = rf"求 \({power}log_{{ {base} }} {factor}+log_{{ {base} }} {multiple}-log_{{ {base} }} {divisor}\) 的值。"
            solution = [rf"同底對數合併後，真數為 \(\frac{{{factor}^{{{power}}}\times {multiple}}}{{{divisor}}}\)，值為 {answer}。"]
        hints = ["下一步：各項底數相同，先把係數移到真數的指數，再合併乘積與商。"]
        return stem, [_num("value", "值", answer)], hints, solution, {}
    # pr7
    if not variant:
        answer = "log_2 3"
        stem = ORIGINAL[key]
        solution = [r"\(\log_2 24-\log_2 8=\log_2\frac{24}{8}=\log_2 3\)。"]
    else:
        base, numerator, denominator = pick([(3, 30, 6), (5, 50, 2), (2, 40, 5)])
        answer = domain.log_text(Fraction(numerator, denominator), base)
        stem = rf"求 \(log_{{ {base} }} {numerator}-log_{{ {base} }} {denominator}\) 的值。"
        solution = [rf"兩項相減等於真數相除的對數，得到 \({answer}\)。"]
    hints = ["下一步：兩個對數底數相同，把相減改寫成真數相除，並保留不能化成有理數的對數。"]
    return stem, [_num("value", "值", answer, "例如：填入對數式或數值")], hints, solution, {"exact_log_allowed": True}


def _substitution(key, variant, pick):
    if not variant:
        stem = ORIGINAL[key]
        answer = {"ex8": "log_2 3", "pr8": "log 2", "a11": "log_3 5"}[key]
        rejected = {"ex8": "-1", "pr8": "-5", "a11": "-9"}[key]
        base = {"ex8": 2, "pr8": 10, "a11": 3}[key]
        positive = {"ex8": 3, "pr8": 2, "a11": 5}[key]
        solution = {
            "ex8": [ORIGINAL_SOLUTIONS["ex8"]],
            "pr8": [r"令 \(t=10^x\)，\(t^2+3t-10=0\)，\((t+5)(t-2)=0\)。捨去 \(t=-5\)，得 \(t=2\)，\(x=\log 2\)。"],
            "a11": [r"令 \(t=3^x>0\)，\(t^2+4t-45=0\)，\((t+9)(t-5)=0\)。捨去 \(t=-9\)，得 \(t=5\)，\(x=\log_3 5\)。"],
        }[key]
    else:
        base, positive, negative = pick([(2, 5, -2), (3, 2, -4), (5, 3, -1)])
        if key == "pr8":
            base = 10
        # t^2 - (positive + negative)t + positive*negative = 0
        linear = -(positive + negative)
        constant = positive * negative
        square = base ** 2
        linear_text = f"{'+' if linear >= 0 else '-'}{abs(linear)}\\times {base} ^ {{ x }}"
        constant_text = f"{'+' if constant >= 0 else '-'}{abs(constant)}"
        stem = rf"解方程式 \({square} ^ {{ x }} {linear_text} {constant_text}=0\)。"
        answer = domain.log_text(positive, base)
        rejected = str(negative)
        solution = [rf"令 \(t={base}^x>0\)。二次方程式的根為 {positive} 與 {negative}，捨去不大於 0 的根，得到 \(x={answer}\)。"]
    part = _num("x", "x 的值", answer, "例如：x=對數式")
    hints = ["下一步：把底數的平方次方看成代換量的平方，令底數的 x 次方為新的未知數，列出二次方程式。"]
    return stem, [part], hints, solution, {"rejected_substitution": rejected, "positive_substitution": str(positive), "substitution_base": str(base)}


def _tsunami(key, variant, pick):
    relation = r"\(I=\frac { 1 } { 2 }+log_{ 2 } H\)"
    if key == "ex9":
        if not variant:
            stem = ORIGINAL[key]
            high, low = 4, 3
            solution = [ORIGINAL_SOLUTIONS[key]]
        else:
            high, low = pick([(5, 3), (6, 5), (4, 2)])
            stem = (
                "海嘯是一種有強大破壞力的海浪，其強度規模的等級I與該海嘯的平均海浪高度H（公尺）有著以下的關係式：\n"
                + relation + "。\n"
                + rf"問：海嘯等級 \({high}\) 的平均海浪高度為等級 \({low}\) 的幾倍？"
            )
            solution = ["分別由關係式求出兩個等級的高度，再相除；等級每增加 1，高度變為原來的 2 倍。"]
        answer = _ft(domain.tsunami_ratio(high, low))
        hints = ["下一步：把兩個等級分別代入關係式，寫出各自的對數，再比較兩個高度的指數差。"]
        return stem, [_num("ratio", "倍數", answer, "例如：填入倍數", unit="times")], hints, solution, {}
    if not variant:
        stem = ORIGINAL[key] + "\n" + S9_RELATION
        level = 2
        solution = [r"由 \(I=\frac12+\log_2 H\)，\(2=\frac12+\log_2 H\)，所以 \(\log_2 H=\frac32\)，\(H=2^{3/2}=2\sqrt2\approx2.8\)。"]
    else:
        level = pick([1, 3, 4])
        stem = (
            rf"承例題，已知當海嘯等級 \({level}\) 時，人會被海浪沖走，求此時的平均海浪高度（公尺）。（四捨五入到小數點以下第一位）"
            + "\n" + S9_RELATION
        )
        solution = [rf"把等級 {level} 代入 \(I=\frac12+\log_2 H\)，求出 H 後四捨五入到小數點以下第一位。"]
    rounded = domain.tsunami_height_rounded(level)
    answer = domain.decimal_text(rounded, 1)
    hints = ["下一步：把題目給定的等級代入例題的關係式，移項後求出對數，再換成高度。"]
    return stem, [_num("height", "平均海浪高度（公尺）", answer, "例如：填入到小數點以下第一位的數值", unit="meter")], hints, solution, {"carried_relation": "I=1/2+log_2 H"}


def _choice_options(texts):
    return [{"label": str(index), "text": text} for index, text in enumerate(texts, 1)]


def _models(key, variant, pick):
    if key == "ex10":
        options = [r"\(s=logt\)", r"\(s ^ { 2 }=logt\)", r"\(t=10 ^ { s }\)", r"\(t=10s\)", r"\(t=10\sqrt[] { s }\)"]
        if not variant:
            stem = ORIGINAL[key]
            slope, intercept = Fraction(1, 2), Fraction(1)
            line = "y=x/2+1"
            choice = "5"
            solution = [ORIGINAL_SOLUTIONS[key]]
            table = TABLE_E10
        else:
            slope, intercept, choice, relation = pick([
                (Fraction(2), Fraction(1), "3", r"\(t=10s ^ { 2 }\)"),
                (Fraction(1), Fraction(1), "4", r"\(t=10s\)"),
                (Fraction(1, 3), Fraction(1), "2", r"\(t=10\sqrt[3] { s }\)"),
            ])
            options = [r"\(s=logt\)", relation if choice == "2" else r"\(s ^ { 2 }=logt\)",
                       relation if choice == "3" else r"\(t=10 ^ { s }\)",
                       relation if choice == "4" else r"\(t=10s\)", r"\(t=10\sqrt[] { s }\)"]
            line = f"y={_ft(slope)}x+{_ft(intercept)}"
            table = TABLE_E10
            stem = (
                r"某生認為兩物理量 \(s,\ t\)（都是正數）會滿足某等式關係，為了驗證，他做了實驗，並分別將實驗值 \(s,\ t\) 取對數得 \(x=logs,\ y=logt\)，如下表所示。"
                + "\n" + rf"\({table}\)" + "\n"
                + rf"該生將所得的x與y的對應值 \(\left ( {{ x,\ y }} \right )\) 在坐標平面上標出，發現它們都落在通過點 \(\left ( {{ 0,\ {_ft(intercept)} }} \right )\) 且斜率為 \({_tex(slope)}\) 的直線 \(\Gamma\) 上。"
                + "\n(1)\t求直線 \\(\\Gamma\\) 的方程式。\n(2)\t物理量 \\(s,\\ t\\) 所滿足的等式最可能為下列哪一選項？\n"
                + "　".join(f"{symbol}{text}" for symbol, text in zip("①②③④⑤", options))
            )
            solution = [rf"由通過的點與斜率寫出直線 {line}，再把 x=log s、y=log t 代回，對照選項。"]
        parts = [
            _part("line", "(1) 直線方程式", line, "line", answer_format_example="例如：寫出含 x、y 的直線方程式", input_type="math"),
            _part("choice", "(2) 選項", choice, "single_choice", choices=_choice_options(options), input_type="single_choice",
                  answer_format_example="例如：填入選項編號"),
        ]
        hints = ["下一步：利用直線通過的點和斜率，先寫出直線上 y 與 x 的關係。"]
        return stem, parts, hints, solution, {"given_table": table, "table_is_input": False, "response": "line_and_single_choice"}

    if not variant:
        stem = ORIGINAL[key]
        coefficient, exponent = 10, 12
        solution = [r"\(y=10\log\frac{10^x}{10^{-12}}=10(x+12)=10x+120\)。"]
    else:
        coefficient, exponent = pick([(10, 10), (20, 6), (10, 9)])
        stem = (
            r"聲音的強度是用每平方公尺多少瓦特（W/\(m ^ { 2 }\)）來衡量，測得聲音的強度w瓦特與其音量d分貝之間的關係式為 "
            + rf"\(d={coefficient}\log\frac {{ w }} {{ 10^{{-{exponent}}} }}\)。"
            + r"令 \(w=10 ^ { x }\)、\(d=y\)，求出y對x的關係式（表示成 \(y=ax+b\)）。"
        )
        solution = [rf"分母的負指數使對數增加 {exponent}，所以 \(y={coefficient}x+{coefficient * exponent}\)。"]
    intercept = coefficient * exponent
    line = f"y={coefficient}x+{intercept}"
    part = _part("line", "y 對 x 的關係式", line, "line", answer_format_example="例如：寫成 y=ax+b", input_type="math")
    hints = ["下一步：把 w 換成 10 的 x 次方，並把分母的負次方依對數的商法則拆開。"]
    return stem, [part], hints, solution, {"denominator_exponent": -exponent}


def _digits(key, variant, pick):
    if key == "ex11":
        if not variant:
            stem = ORIGINAL[key]
            first = domain.power_digit_count(2, 50)
            second, _ = domain.product_power_digits([(3, 200), (7, 1000)])
            third, _ = domain.decimal_power_position(5, 500, 500)
            solution = [ORIGINAL_SOLUTIONS[key]]
        else:
            base, exponent, b1, e1, b2, e2, decimal_base, decimal_exp = pick([
                (3, 40, 2, 100, 5, 80, 2, 300),
                (5, 60, 3, 120, 2, 200, 5, 200),
                (7, 30, 6, 50, 3, 90, 4, 150),
            ])
            first = domain.power_digit_count(base, exponent)
            second, _ = domain.product_power_digits([(b1, e1), (b2, e2)])
            # 0.d^n = d^n / 10^n for one-digit d
            third, _ = domain.decimal_power_position(decimal_base, decimal_exp, decimal_exp)
            stem = (
                "回答以下各小題：\n"
                rf"(1)\({base} ^ {{ {exponent} }}\) 是幾位數？" + "\n"
                rf"(2)\({b1} ^ {{ {e1} }} \times {b2} ^ {{ {e2} }}\) 是幾位數？" + "\n"
                rf"(3)將 \(0.{decimal_base} ^ {{ {decimal_exp} }}\) 表示成小數時，從小數點後第幾位開始出現不為 \(0\) 的數字？"
            )
            solution = ["以整數乘冪的實際位數計算位數；小數的首個非零位置由分母的 10 次方與分子位數決定。"]
        parts = [
            _num("p1", "(1) 位數", first, "例如：填入位數", unit="digits"),
            _num("p2", "(2) 位數", second, "例如：填入位數", unit="digits"),
            _num("p3", "(3) 位置", third, "例如：填入位置"),
        ]
        hints = ["下一步：把乘冪寫成 10 的次方，觀察指數的整數部分與位數的關係；小數則看小數點後連續的 0。"]
        return stem, parts, hints, solution, {"subtask_methods": ["integer_power_digits", "product_power_digits", "decimal_first_nonzero_position"]}
    if key == "pr11":
        if not variant:
            stem = ORIGINAL[key]
            digits, leading = domain.product_power_digits([(4, 40), (3, 100)])
            position, digit = domain.decimal_power_position(4, 100, 100)
            solution = [rf"(1) 位數為 {digits}，最高位數字為 {leading}。", rf"(2) 位置為 {position}，該數字為 {digit}。"]
        else:
            b1, e1, b2, e2, decimal_base, decimal_exp = pick([
                (2, 60, 3, 40, 2, 80),
                (5, 30, 7, 20, 5, 60),
                (3, 50, 2, 70, 8, 40),
            ])
            digits, leading = domain.product_power_digits([(b1, e1), (b2, e2)])
            position, digit = domain.decimal_power_position(decimal_base, decimal_exp, decimal_exp)
            stem = (
                "回答以下各小題：\n"
                rf"(1)\t\({b1} ^ {{ {e1} }} \times {b2} ^ {{ {e2} }}\) 是幾位數？最高位數字為何？" + "\n"
                rf"(2)\t將 \(0.{decimal_base} ^ {{ {decimal_exp} }}\) 表示成小數時，從小數點後第幾位開始出現不為 \(0\) 的數字？" + "\n"
                "此不為 \\(0\\) 的數字為何？"
            )
            solution = [rf"(1) 位數為 {digits}，最高位數字為 {leading}。", rf"(2) 位置為 {position}，該數字為 {digit}。"]
        parts = [
            _num("digits", "(1) 位數", digits, "例如：填入位數", unit="digits"),
            _num("leading", "(1) 最高位數字", leading, "例如：填入一個數字"),
            _num("position", "(2) 位置", position, "例如：填入位置"),
            _num("digit", "(2) 不為 0 的數字", digit, "例如：填入一個數字"),
        ]
        hints = ["下一步：先判斷乘冪的位數，再看最高位；小數部分先找第一個不是 0 的位置，再看那一位的數字。"]
        return stem, parts, hints, solution, {"subtask_methods": ["product_digits", "leading_digit", "decimal_position", "first_nonzero_digit"]}
    if not variant:
        stem = ORIGINAL[key]
        base, exponent, places = 5, 4321, 2 * 4321
        solution = [r"\(0.05^{4321}=5^{4321}/10^{8642}\)。\(5^{4321}\) 有 3021 位，所以首個非零數字在小數點後第 \(8642-3021+1=5622\) 位。"]
    else:
        base, exponent = pick([(2, 1200), (5, 2100), (4, 900)])
        places = 2 * exponent
        stem = rf"將 \(0.0{base} ^ {{ {exponent} }}\) 表示成小數時，從小數點後第幾位開始出現不為 \(0\) 的數字？"
        solution = ["把小數寫成整數乘冪除以 10 的次方，用分子的整數位數計算第一個非零數字的位置。"]
    position, _ = domain.decimal_power_position(base, exponent, places)
    hints = ["下一步：把底數寫成整數除以 10 的次方，先看分子的整數有幾位，再換算到小數點後的位置。"]
    return stem, [_num("position", "位置", position, "例如：填入位置")], hints, solution, {"exact_integer_length": True}


def _true_false(key, variant, pick):
    number = int(key[-1])
    if not variant:
        answer = {1: "○", 2: "×", 3: "○", 4: "○", 5: "×"}[number]
        stem = ORIGINAL[key]
    else:
        variants = {
            1: [
                (r"\(3 ^ { log_{ 3 } 7 }=7\)。", "○"),
                (r"\(5 ^ { log_{ 5 } 2 }=5\)。", "×"),
                (r"\(log_{ 4 } 4 ^ { 6 }=6\)。", "○"),
            ],
            2: [
                (r"\(log\left ( { 2+3 } \right )=log2+log3\)。", "×"),
                (r"\(log\left ( { 2\times 3 } \right )=log2+log3\)。", "○"),
                (r"\(log\left ( { 4+6 } \right )=log4\times log6\)。", "×"),
            ],
            3: [
                (r"\(log\sqrt[] { 7 }=\frac { 1 } { 2 }log7\)。", "○"),
                (r"\(log\sqrt[3] { 5 }=\frac { 1 } { 3 }log5\)。", "○"),
                (r"\(log\sqrt[] { 6 }=2log6\)。", "×"),
            ],
            4: [
                (r"\(log_{ 5 } 2=\frac { 1 } { log_{ 2 } 5 }\)。", "○"),
                (r"\(log_{ 3 } 7=log_{ 7 } 3\)。", "×"),
                (r"\(log_{ 4 } 9=\frac { 1 } { log_{ 9 } 4 }\)。", "○"),
            ],
            5: [
                (r"若 \(loga=3.21\)，則a的整數部分為 \(4\) 位數。", "○"),
                (r"若 \(loga=4.08\)，則a的整數部分為 \(4\) 位數。", "×"),
                (r"若 \(loga=2.50\)，則a的整數部分為 \(3\) 位數。", "○"),
            ],
        }
        claim, answer = pick(variants[number])
        stem = "下列敘述對的打「○」，錯的打「╳」。\n" + claim
    hints = {
        1: "下一步：回想對數與指數互為反運算時，底數的對數次方會得到什麼。",
        2: "下一步：分辨真數裡面是相加還是相乘，再對照對數律適用的運算。",
        3: "下一步：把根號寫成分數指數，再看指數能否移到對數前面。",
        4: "下一步：用換底公式觀察底數與真數互換後，兩個對數有什麼關係。",
        5: "下一步：由常用對數的整數部分判斷整數部分的位數，注意要再加上 1。",
    }[number]
    solution = [f"此敘述為{'正確' if answer == '○' else '錯誤'}。"]
    return stem, [_tf(answer)], [hints], solution, {}


def _b1(variant, pick):
    if not variant:
        stem = ORIGINAL["b1"]
        answers = ("2/3", "-3")
        solution = [r"(1) \(\sqrt[3]{4}=2^{2/3}\)，所以值為 \(\frac23\)。", r"(2) \(27=\left(\frac13\right)^{-3}\)，所以值為 -3。"]
    else:
        base, index, numerator, fraction_base, power = pick([
            (3, 2, 1, 2, 4),
            (2, 4, 3, 5, 2),
            (5, 3, 2, 3, 3),
        ])
        first = domain.root_log_exponent(base, numerator, index)
        second = domain.require_rational_log(fraction_base ** power, Fraction(1, fraction_base))
        answers = (_ft(first), _ft(second))
        stem = (
            "利用對數的定義，求出下列各對數的值：\n"
            rf"(1)\(log_{{ {base} }} \sqrt[{index}] {{ {base ** numerator} }}\)。 "
            rf"(2)\(log_{{ \frac {{ 1 }} {{ {fraction_base} }} }} {fraction_base ** power}\)。"
        )
        solution = ["把根式寫成分數指數；底數小於 1 時，把真數寫成該底數的負次方。"]
    parts = [_num("p1", "(1)", answers[0]), _num("p2", "(2)", answers[1])]
    hints = ["下一步：把根式改寫成分數次方；第二小題把底數與真數寫成同一個數的次方，留意底數小於 1。"]
    return stem, parts, hints, solution, {"subtask_methods": ["radical_exponent", "base_below_one"]}


def _b7(variant, pick):
    if not variant:
        stem = ORIGINAL["b7"]
        base = Fraction(4, 5)
        n, later, earlier = 4, 6, 3
        solution = [r"(1) \(\log_2 4=2\)，\(T=\left(\frac45\right)^2=\frac{16}{25}\)。",
                    r"(2) 指數差為 \(\log_2\frac63=\log_2 2=1\)，倍數為 \(\frac45\)。"]
    else:
        base, n, later, earlier = pick([
            (Fraction(3, 4), 8, 12, 3),
            (Fraction(2, 3), 2, 8, 2),
            (Fraction(1, 2), 4, 10, 5),
        ])
        stem = (
            "製造第n件產品所需的工時為T（年），且T與n之間的關係為\n"
            rf"\(T=\left ( {{ {_tex(base)} }} \right ) ^ {{ log_{{ 2 }} n }}\)。" + "\n"
            rf"(1)\t求製造第 \({n}\) 件產品所需的時間（年）。" + "\n"
            rf"(2)\t問：製造第 \({later}\) 件產品所需的時間是第 \({earlier}\) 件的幾倍？"
        )
        solution = ["把件數的對數代入指數；兩次工時相比時，指數相減等於件數比的對數。"]
    first = domain.learning_curve(base, n)
    second = domain.learning_curve_ratio(base, later, earlier)
    parts = [_num("p1", "(1) 時間（年）", _ft(first)), _num("p2", "(2) 倍數", _ft(second))]
    hints = ["下一步：先算出指定件數以 2 為底的對數，代入指數；比較兩次工時時，把兩個指數相減。"]
    return stem, parts, hints, solution, {"subtask_methods": ["model_value", "model_ratio"]}


def _a9(variant, pick):
    if not variant:
        stem = ORIGINAL["a9"]
        radicand, difference = 3, 6
        solution = [r"\(\log_{\sqrt3}\frac ab=6\)，所以 \(\frac ab=(\sqrt3)^6=3^3=27\)。"]
    else:
        radicand, difference = pick([(2, 4), (5, 2), (3, 4)])
        stem = rf"已知 \(f\left ( {{ x }} \right )=log_{{ \sqrt[] {{ {radicand} }} }} x\)，且 \(f\left ( {{ a }} \right )-f\left ( {{ b }} \right )={difference}\)，求 \(\frac {{ a }} {{ b }}\) 的值。"
        solution = [rf"對數差等於真數比的對數，所以比值是底數 \(\sqrt{{{radicand}}}\) 的 {difference} 次方。"]
    answer = _ft(domain.radical_base_ratio(radicand, difference))
    hints = ["下一步：把兩個對數的差合併成真數相除的對數，再依定義改寫成底數的次方；注意底數含有根號。"]
    return stem, [_num("ratio", "a/b 的值", answer)], hints, solution, {"log_base": f"sqrt({radicand})"}


def _a10(variant, pick):
    if not variant:
        stem = ORIGINAL["a10"]
        arguments = (4, 8, 64)
        solution = [r"機率和為 1，且 \(\frac1{\log_k a}=\log_a k\)。",
                    r"\(\log_4 k+\log_8 k+\log_{64} k=\log_2 k\left(\frac12+\frac13+\frac16\right)=\log_2 k=1\)，所以 \(k=2\)。"]
    else:
        # Distinct powers of one prime. Reciprocal exponents sum to the reciprocal
        # of the exponent of k, and every probability is strictly between 0 and 1.
        arguments = pick([(9, 27, 729), (16, 64, 4096), (25, 125, 15625)])
        terms = "、".join(rf"\(\frac {{ 1 }} {{ log_{{ k }} {argument} }}\)" for argument in arguments)
        stem = rf"做某項試驗共有三種可能的結果，其發生的機率分別為 {terms}，求實數k的值。"
        solution = ["三個機率的和為 1。利用對數倒數等於底數與真數互換的對數，再求 k。"]
    answer = _ft(domain.probability_base(arguments))
    hints = ["下一步：三種結果的機率總和為 1；把每個對數的倒數改寫成底數與真數互換的對數。"]
    return stem, [_num("k", "k 的值", answer, "例如：k=數值")], hints, solution, {"reciprocal_change_of_base": True, "probability_sum": 1}


def build(key, seed, *, reviewed_source=None):
    if key not in ORDER or type(seed) is not int or isinstance(seed, bool) or seed < 0:
        raise ValueError("invalid U06 local source label or seed")
    stem, spec, hints, solution, extra = _content(key, seed)
    if reviewed_source is not None:
        if reviewed_source.get("local_key") != key or reviewed_source.get("skill_id") != OWNERS[key]:
            raise ValueError("reviewed U06 source does not match the candidate label")
        if seed == 0 and key != "pr9":
            stem = reviewed_source["problem_text"]
        if seed == 0 and key == "pr9":
            if not stem.startswith(reviewed_source["problem_text"]):
                raise ValueError("U06 practice 9 lost its source wording")
    parts = [part for part, _ in spec]
    answer = {part["key"]: value for part, value in spec}
    payload = {
        "candidate_source_key": key,
        "source_label": LABELS[key],
        "source_order": ORDER.index(key) + 1,
        "source_type": SOURCE_TYPES[key],
        "skill_id": OWNERS[key],
        "operation": OPERATIONS[key],
        "stage": STAGES[key],
        "seed": seed,
        "question_text": re.sub(r"\\([tn])(?![A-Za-z])", lambda m: " " if m.group(1) == "t" else "\n",
                                stem.replace("\t", " ")),
        "answer": answer,
        "answer_contract": {
            "answer_type": "multi_part" if len(parts) > 1 else parts[0]["checker"],
            "parts": parts,
        },
        "show_handwriting": True,
        "runtime_enabled": False,
        "publication_status": "candidate_unpublished",
        "keyboard_groups": list(KEYBOARD),
        "tutor_hints": list(hints),
        "reference_solution": list(solution),
        "inherited_linked_example": INHERITED_LINKS.get(key),
        "generator_mode": "original" if seed == 0 else "variant",
        "source_problem_text": ORIGINAL[key],
    }
    payload.update(extra)
    if key in WORKSHEET:
        payload.update(
            chapter_position=WORKSHEET.index(key) + 1,
            chapter_total=len(WORKSHEET),
            records_skill_mastery=False,
            shows_total_score=False,
        )
    for part in parts:
        example = part.get("answer_format_example", "")
        expected = answer.get(part["key"])
        if example and isinstance(expected, str) and len(expected) >= 2 and expected in example:
            raise ValueError("answer format example discloses the answer")
    return payload


def reference_view(payload):
    return {"reference_solution": list(payload.get("reference_solution", []))}
