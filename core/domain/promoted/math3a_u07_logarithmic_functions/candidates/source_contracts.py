"""Exact Unit 7 source contracts and deterministic candidate generation.

Seed 0 preserves the official Stage 1 wording. Later seeds use finite tables
whose answers are recomputed from the intended solutions. Figure-dependent
items, the absolute-value graph question, and manual drawings stay on the
original source.
"""
from __future__ import annotations

from base64 import b64encode
from fractions import Fraction
from hashlib import sha256
from math import isqrt

from . import domain

SKILL_GRAPH = "gh_LogarithmicFunctionsAndTheirGraphs"
SKILL_EQ = "gh_LogarithmicEquationsAndInequalities"

SOURCE_SHA256 = "a6752138f64bd086b29d7bd28b6f89969415d07c8192d1008a9c486b5d901a1c"

ORDER = (
    "pr1", "ex1", "pr2", "ex2", "pr3", "pr4", "ex3", "pr5", "pr6",
    "ex4", "pr7", "ex5", "pr8", "ex6", "pr9", "ex7", "pr10", "ex8", "pr11",
    "tf1", "tf2", "tf3", "tf4", "tf5",
    "b1", "b2", "b3", "b4", "b5", "b6", "a7", "a8", "a9",
)
WORKSHEET = (
    "tf1", "tf2", "tf3", "tf4", "tf5",
    "b1", "b2", "b3", "b4", "b5", "b6", "a7", "a8", "a9",
)
DRAWINGS = frozenset({"ex1", "ex2", "pr1", "pr3"})
FIGURED = frozenset({"pr3", "ex3", "pr5", "ex8", "b1", "b2", "a9"})
FIXED = DRAWINGS | frozenset({"ex3", "pr5", "b1", "b2", "a8", "a9"})

FIGURE_HASHES = {
    "pr3": "9f653ba642c18d130bb0939e98355018accc08475c9c6e37809cac12aece58c9",
    "ex3": "3de04de4ae101247cd9bc82ace67802d94e1e4b0d96cebd5a4b28d5debd18f5e",
    "pr5": "7efcae847871ec4e6da491d693e80a8c4d1ecfe77b97cd9376336dbd0c5e4b20",
    "ex8": "abdfa2b4e0a9eec099ef04941c527b2c79b8e411a6e419834f3c9020d6369495",
    "b1": "68824a1c215017315b9daa01b28969051854315ff4410f1ed5cf67fae8ce54f1",
    "b2": "09c0dccd8cdaa843662b1e8c2cfa1a0814d76de7c8be890b6c2270addc9bbf44",
    "a9": "89043abd634e8a76265ee4e07d0789bbbb21d11e0bf60cae2e56dc8710e495a0",
}
FIGURE_FILES = {
    "pr3": "2101566-1.png",
    "ex3": "2101563-1.png",
    "pr5": "2101568-1.png",
    "ex8": "2101583-1.png",
    "b1": "2101574-1.png",
    "b2": "2101575-1.png",
    "a9": "2101578-1.png",
}

SOURCE_IDS = {
    "pr1": 2101564, "ex1": 2101561, "pr2": 2101565, "ex2": 2101562, "pr3": 2101566,
    "pr4": 2101567, "ex3": 2101563, "pr5": 2101568, "pr6": 2101569,
    "ex4": 2101579, "pr7": 2101584, "ex5": 2101580, "pr8": 2101585,
    "ex6": 2101581, "pr9": 2101586, "ex7": 2101582, "pr10": 2101587,
    "ex8": 2101583, "pr11": 2101588,
    "tf1": 2101570, "tf2": 2101571, "tf3": 2101572, "tf4": 2101573, "tf5": 2101589,
    "b1": 2101574, "b2": 2101575, "b3": 2101590, "b4": 2101591, "b5": 2101592,
    "b6": 2101576, "a7": 2101593, "a8": 2101577, "a9": 2101578,
}

LABELS = {
    "pr1": "隨堂練習1", "ex1": "例題1", "pr2": "隨堂練習2", "ex2": "例題2", "pr3": "隨堂練習3",
    "pr4": "隨堂練習4", "ex3": "例題3", "pr5": "隨堂練習5", "pr6": "隨堂練習6",
    "ex4": "例題4", "pr7": "隨堂練習7", "ex5": "例題5", "pr8": "隨堂練習8",
    "ex6": "例題6", "pr9": "隨堂練習9", "ex7": "例題7", "pr10": "隨堂練習10",
    "ex8": "例題8", "pr11": "隨堂練習11",
    "tf1": "7習題 觀念澄清1", "tf2": "7習題 觀念澄清2", "tf3": "7習題 觀念澄清3",
    "tf4": "7習題 觀念澄清4", "tf5": "7習題 觀念澄清5",
    "b1": "7習題 基礎題1", "b2": "7習題 基礎題2", "b3": "7習題 基礎題3",
    "b4": "7習題 基礎題4", "b5": "7習題 基礎題5", "b6": "7習題 基礎題6",
    "a7": "7習題 進階題7", "a8": "7習題 進階題8", "a9": "7習題 進階題9",
}

SOURCE_TYPES = {
    "ex1": "textbook_example", "ex2": "textbook_example", "ex3": "textbook_example",
    "ex4": "textbook_example", "ex5": "textbook_example", "ex6": "textbook_example",
    "ex7": "textbook_example", "ex8": "textbook_example",
    **{f"pr{i}": "in_class_practice" for i in range(1, 12)},
    **{f"tf{i}": "chapter_exercise" for i in range(1, 6)},
    **{f"b{i}": "basic_exercise" for i in range(1, 7)},
    "a7": "advanced_exercise", "a8": "advanced_exercise", "a9": "advanced_exercise",
}

GRAPH_KEYS = frozenset({
    "pr1", "ex1", "pr2", "ex2", "pr3", "pr4", "ex3", "pr5", "pr6",
    "tf1", "tf2", "tf3", "tf4", "b1", "b2", "b6", "a8", "a9",
})
OWNERS = {key: SKILL_GRAPH if key in GRAPH_KEYS else SKILL_EQ for key in ORDER}

INHERITED_LINKS = {
    "pr1": None, "pr2": "例題2", "pr3": "例題3", "pr4": None, "pr5": "例題3", "pr6": None,
    "pr7": "例題7", "pr8": "例題8", "pr9": "例題8", "pr10": "例題8", "pr11": "例題8",
}
PEDAGOGICAL_LINKS = {
    "pr1": None, "pr2": "例題1", "pr3": "例題2", "pr4": None, "pr5": "例題3", "pr6": None,
    "pr7": "例題4", "pr8": "例題5", "pr9": "例題6", "pr10": "例題7", "pr11": "例題8",
}

OPERATIONS = {
    "pr1": "m3a_u07_draw_common_log",
    "ex1": "m3a_u07_draw_x_axis_reflection",
    "pr2": "m3a_u07_reflected_point_and_membership",
    "ex2": "m3a_u07_draw_vertical_stretch",
    "pr3": "m3a_u07_draw_negative_vertical_stretch",
    "pr4": "m3a_u07_x_axis_reflection_function",
    "ex3": "m3a_u07_coefficient_graph_multiselect",
    "pr5": "m3a_u07_symmetric_coefficient_graph_multiselect",
    "pr6": "m3a_u07_inverse_across_y_equals_x",
    "ex4": "m3a_u07_common_log_power_and_quotient",
    "pr7": "m3a_u07_common_log_product_extraneous_root",
    "ex5": "m3a_u07_base_log_product_with_constant",
    "pr8": "m3a_u07_base_log_quotient",
    "ex6": "m3a_u07_compare_base3_negative_reciprocal",
    "pr9": "m3a_u07_compare_base2_negative_reciprocal",
    "ex7": "m3a_u07_inequality_linear_and_decreasing_product",
    "pr10": "m3a_u07_inequality_square_union_and_product",
    "ex8": "m3a_u07_domino_height_two_thresholds",
    "pr11": "m3a_u07_domino_weight_unit_conversion",
    "tf1": "m3a_u07_tf1", "tf2": "m3a_u07_tf2", "tf3": "m3a_u07_tf3",
    "tf4": "m3a_u07_tf4", "tf5": "m3a_u07_tf5",
    "b1": "m3a_u07_graph_ordered_matching",
    "b2": "m3a_u07_graph_multiselect_symmetric_negative",
    "b3": "m3a_u07_quotient_and_base_equation",
    "b4": "m3a_u07_compare_half_coefficient_and_radical_base",
    "b5": "m3a_u07_inequality_quadratic_union_and_closed_endpoint",
    "b6": "m3a_u07_stellar_magnitude_ratio",
    "a7": "m3a_u07_exponential_argument_substitution",
    "a8": "m3a_u07_absolute_log_regions",
    "a9": "m3a_u07_brightness_coefficient_and_ratio",
}

STAGES = {
    "pr1": "reference", "ex1": "reference", "ex2": "reference", "pr3": "reference",
    "pr2": "basic", "pr4": "basic",
    "ex3": "advanced", "pr5": "advanced", "pr6": "advanced",
    "ex4": "basic", "pr7": "advanced", "ex5": "advanced", "pr8": "advanced",
    "ex6": "basic", "pr9": "basic",
    "ex7": "advanced", "pr10": "advanced",
    "ex8": "advanced", "pr11": "advanced",
}
STAGES.update({key: "assessment" for key in WORKSHEET})

ORIGINAL = {
    "pr1": "描繪 \\(y=logx\\) 的圖形。",
    "ex1": "利用 \\(y=logx\\) 的圖形，畫出 \\(y=-logx\\) 的圖形。",
    "pr2": "已知 \\(A\\left ( { 10,\\ 1 } \\right )\\) 在 \\(y=logx\\) 的圖形上，且設B點為A點對x軸的對稱點。\n(1)求B點的坐標。\n(2)問：B點是否在 \\(y=-logx\\) 的圖形上？",
    "ex2": "利用 \\(y=logx\\) 的圖形，畫出 \\(y=2logx\\) 的圖形。",
    "pr3": "利用 \\(y=-logx\\) 的圖形，畫出 \\(y=-3logx\\) 的圖形。",
    "pr4": "已知函數 \\(f\\left ( { x } \\right )\\) 的圖形與 \\(g\\left ( { x } \\right )=-3logx\\) 的圖形對稱於x軸，求 \\(f\\left ( { x } \\right )\\)。",
    "ex3": "函數 \\(y=alogx,\\ y=blogx,\\ y=clogx\\) 的圖形如右所示。\n選出所有正確的選項。\n(1)\\(a>0\\) (2)\\(b>0\\)\n(3)\\(c>0\\) (4)\\(a>b\\)。",
    "pr5": "函數 \\(y=alogx,\\ y=blogx,\\ y=clogx\\) 的圖形如右所示，其中 \\(y=alogx\\) 與 \\(y=clogx\\) 的圖形對稱於x軸。選出所有正確的選項。\n(1)\\(0<a<1\\)\n(2)\\({\\overline{ OP }} =1\\)\n(3)\\(a+c=0\\)\n(4)\\(c>b\\)。",
    "pr6": "已知函數 \\(f\\left ( { x } \\right )\\) 的圖形與 \\(g\\left ( { x } \\right )=log_{ 2 } x\\) 的圖形對稱於直線 \\(y=x\\)，求 \\(f\\left ( { x } \\right )\\)。",
    "ex4": "解下列各方程式：\n(1)\\(logx=2log\\sqrt[] { 6 }\\)。 (2)\\(log\\left ( { x+2 } \\right )-logx=log3\\)。",
    "pr7": "解方程式 \\(log3x+log\\left ( { x-3 } \\right )=log12\\)。",
    "ex5": "解方程式 \\(log_{ 3 } x+log_{ 3 } \\left ( { x-1 } \\right )=1+log_{ 3 } 2\\)。",
    "pr8": "解方程式 \\(log_{ 2 } \\left ( { x+3 } \\right )-log_{ 2 } \\left ( { x-1 } \\right )=1\\)。",
    "ex6": "利用常用對數函數嚴格遞增的特性，比較 \\(a=log_{ 3 } 4,\\ b=log_{ 9 } 25,\\ c=-log_{ \\frac { 1 } { 3 } } 6\\) 三數的大小關係。",
    "pr9": "利用常用對數函數嚴格遞增的特性，比較 \\(a=log_{ 2 } 8,\\ b=log_{ 4 } 36,\\ c=-log_{ \\frac { 1 } { 2 } } 7\\) 三數的大小關係。",
    "ex7": "解下列各不等式：\n(1)\\(log\\left ( { x-1 } \\right ) < 1\\)。 (2)\\(log_{ \\frac { 1 } { 3 } } x+log_{ \\frac { 1 } { 3 } } \\left ( { x-2 } \\right )>-1\\)。",
    "pr10": "解下列各不等式：\n(1)\\(logx ^ { 2 }>0\\)。 (2)\\(log_{ 3 } \\left ( { x-3 } \\right )+log_{ 3 } \\left ( { x-5 } \\right ) < 1\\)。",
    "ex8": "懷海德教授曾在《美國物理期刊》發表：「一張骨牌能推倒另一張比它大的骨牌。」探索頻道（Discovery）依此做了實驗，他們設計的骨牌如下：第 \\(1\\) 張骨牌的高度為 \\(2\\) 英吋，之後每一張骨牌的高度皆為前一張骨牌高度的1.5倍。試回答下列問題：\n(1)\t從第幾張骨牌開始，骨牌的高度會超過 \\(10\\) 英吋？\n(2)\t在此數學模型下，從第幾張骨牌開始，骨牌的高度會超過臺北 \\(101\\) 的高度（約2 萬英吋）？",
    "pr11": "中央大學的物理實驗室也做過骨牌效應的實驗，他們設計的骨牌如下：第 \\(1\\) 張骨牌的重量為0.3公克，之後每一張骨牌的重量皆為前一張骨牌重量的 \\(2\\) 倍。試問在理想的情況下，從第幾張骨牌開始，骨牌的重量會超過 \\(100\\) 公斤？",
    "tf1": "下列敘述對的打「○」，錯的打「╳」。\n對數函數 \\(y=log_{ 7 } x\\) 的圖形過點 \\(\\left ( { 1,\\ 0 } \\right )\\)。",
    "tf2": "下列敘述對的打「○」，錯的打「╳」。\n若點 \\(\\left ( { 0.01,\\ k } \\right )\\) 在 \\(y=log_{ 2 } x\\) 的圖形上，則 \\(k<0\\)。",
    "tf3": "下列敘述對的打「○」，錯的打「╳」。\n對數函數 \\(y=logx\\) 的圖形是凹口向上。",
    "tf4": "下列敘述對的打「○」，錯的打「╳」。\n對數函數 \\(y=logx\\) 的圖形與指數函數 \\(y=10 ^ { x }\\) 的圖形對稱於直線 \\(y=x\\)。",
    "tf5": "下列敘述對的打「○」，錯的打「╳」。\n\\(log0.9>log0.8\\)。",
    "b1": "連連看：將下列各函數連到所對應的函數圖形：\n\\(y=2logx\\)\t•\t•　\\(f\\left ( { x } \\right )\\)\n\\(y=-2logx\\)\t•\t•　\\(g\\left ( { x } \\right )\\)\n\\(y=3logx\\)\t•\t•　\\(h\\left ( { x } \\right )\\)\n\\(y=-3logx\\)\t•\t•　\\(k\\left ( { x } \\right )\\)",
    "b2": "對數函數 \\(y=3logx,\\ y=alogx,\\ y=blogx\\) 的圖形如右，其中 \\(y=3logx\\) 與 \\(y=blogx\\) 的圖形對稱於x軸。選出所有正確的選項。\n(1)\\(a>0\\)\n(2) P點坐標為 \\(\\left ( { 1,\\ 0 } \\right )\\)\n(3)\\(b=\\frac { 1 } { 3 }\\)\n(4)\\(3>a\\)。",
    "b3": "解下列各方程式：\n(1)\\(log\\left ( { x+6 } \\right )-log\\left ( { x-2 } \\right )=log5\\)。\n(2)\\(log_{ 3 } x+log_{ 3 } 2=2\\)。",
    "b4": "利用常用對數函數嚴格遞增的特性，比較 \\(a=log_{ 3 } 2,\\ b=\\frac { 1 } { 2 }log_{ 3 } 5,\\ c=log_{ \\sqrt[] { 3 } } 2\\) 三數的大小關係。",
    "b5": "解下列各不等式：\n(1)\\(log_{ 3 } \\left ( { x ^ { 2 } +2x } \\right )>1\\)。\n(2)\\(log_{ \\frac { 1 } { 2 } } \\left ( { x-1 } \\right )+log_{ \\frac { 1 } { 2 } } \\left ( { x-3 } \\right )\\ge -3\\)。",
    "b6": "星星的「視星等」y與其「亮度」x之間的關係為函數 \\(y=-\\frac { 5 } { 2 }log\\left ( { \\frac { x } { a } } \\right )\\)，其中a是織女星的亮度。已知觀測到某星的視星等為 \\(-2.5\\)，問：該星的亮度為織女星亮度的多少倍？",
    "a7": "解方程式 \\(\\log(10^{x}+100)=\\frac{x}{2}+1+\\log 2\\)。",
    "a8": "在坐標平面上，滿足 \\(2y=log\\left ( { x ^ { 2 } } \\right )\\) 的點 \\(\\left ( { x,\\ y } \\right )\\) 所成圖形，會通過下列哪些區域？\n(1) x軸\n(2) y軸\n(3)第一象限\n(4)第三象限\n(5)原點。",
    "a9": "右圖為眼睛的「亮度感覺」y與「照度」x（勒克斯）之間的關係圖；其關係為對數函數 \\(y=alog_{ 2 } x\\)，其中a是常數，且點 \\(\\left ( { 10,\\ 1 } \\right )\\) 在該函數圖形上。\n(1)\t求a的值。\n(2)\t若想讓眼睛的亮度感覺由 \\(1\\) 提升為2，則照度須變為原照度的多少倍？",
}

ORIGINAL_SOLUTIONS = {
    "ex1": "因為對每一個\\(x,\\ y=-logx\\)的值總是\\(y=logx\\)的相反數，所以\\(y=-logx\\)\n的圖形與\\(y=logx\\)對稱於x軸，如下圖所示。",
    "ex2": "因為對每一個\\(x,\\ y=2logx\\)的值總是\\(y=logx\\)的2倍，所以\\(y=2logx\\)的圖形如下圖所示。\n觀察\\(y=2logx\\)的圖形發現，它的圖形同樣具有類似\\(y=logx\\)的特徵：其圖形通過點\\(\\left ( { 1,\\ 0 } \\right )\\)，恆在y軸右方，且往右邊逐漸上升，往左邊逐漸貼近y軸。一般而言，當\\(t>0\\)時，函數\\(y=tlogx\\)的圖形都有上述特徵。",
    "ex3": "由圖形可知：\n(1)(2)\t因為\\(y=alogx,\\ y=blogx\\)皆為嚴格遞增函數，所以\\(a>0,\\ b>0\\)。\n(3)\t因為\\(y=clogx\\)為嚴格遞減函數，所以\\(c < 0\\)。\n(4)\t作直線\\(x=10\\)分別與\\(y=alogx\\)與\\(y=blogx\\)交於\\(A\\left ( { 10,\\ a } \\right ),\\ B\\left ( { 10,\\ b } \\right )\\)兩點，如右圖所示；因為A點在B點的上方，所以\\(a>b\\)。\n故選(1)(2)(4)。",
    "ex4": "(1)\t首先，真數必須為正，即\n\\(x>0\\)。\n其次，將方程式化為\n\\(logx=2log\\sqrt[] { 6 }=log\\left ( { \\sqrt[] { 6 } } \\right ) ^ { 2 } =log6\\)，\n利用上述性質，得\n\\(x=6\\)。\n最後，綜合以上得\\(x=6\\)。\n(2)\t首先，真數必須為正，即\n\\(x+2>0\\)且\\(x>0\\)，\n故\n\\(x>0\\)。\n其次，利用對數的性質，方程式可化為\n\\(log\\left ( { \\frac { x+2 } { x } } \\right )=log3\\)，\n可得\n\\(\\frac { x+2 } { x }=3\\)，\n即\\(x+2=3x\\)，解得\n\\(x=1\\)。\n最後，綜合以上得\\(x=1\\)。",
    "ex5": "首先，真數必須為正，即\n\\(x>0\\)且\\(x-1>0\\)，\n故\n\\(x>1\\)。\n其次，利用換底公式可得\n\\(\\frac { logx } { log3 }+\\frac { log\\left ( { x-1 } \\right ) } { log3 }=1+\\frac { log2 } { log3 }\\)，\n同乘\\(log3\\)可得\n\\(logx+log\\left ( { x-1 } \\right )=log3+log2\\)，\n再利用對數的性質化簡得\n\\(logx\\left ( { x-1 } \\right )=log6\\)，\n可得\n\\(x\\left ( { x-1 } \\right )=6\\)，\n即\\(x ^ { 2 } -x-6=0\\)，解得\n\\(x=3\\)或\\(x=-2\\)。\n最後，綜合以上得\\(x=3\\)。",
    "ex6": "將以上三數都化成常用對數如下：\n\\(a=log_{ 3 } 4=\\frac { log4 } { log3 }\\),\n\\(b=log_{ 9 } 25=\\frac { log25 } { log9 }=\\frac { 2log5 } { 2log3 }=\\frac { log5 } { log3 }\\),\n\\(c=-log_{ \\frac { 1 } { 3 } } 6=-\\frac { log6 } { log\\frac { 1 } { 3 } }=-\\frac { log6 } { -log3 }=\\frac { log6 } { log3 }\\)。\n因為\\(y=logx\\)是嚴格遞增函數且\\(4 < 5 < 6\\)，所以\n\\(log4 < log5 < log6\\)，\n因此可得\\(a < b < c\\)。",
    "ex7": "(1)\t首先，因為真數必須為正，即\\(x-1>0\\)，所以\n\\(x>1\\)。\n其次，因為\\(1=log10\\)，所以不等式可化為\n\\(log\\left ( { x-1 } \\right ) < log10\\)。\n又因為常用對數函數是嚴格遞增函數，所以\n\\(x-1 < 10\\)，\n解得\n\\(x < 11\\)。\n最後，綜合以上得\\(1 < x < 11\\)。\n(2)\t首先，因為真數必須為正，即\n\\(x>0\\)且\\(x-2>0\\)，\n所以\n\\(x>2\\)。\n其次，利用換底公式可得\\(\\frac { logx } { log\\frac { 1 } { 3 } }+\\frac { log\\left ( { x-2 } \\right ) } { log\\frac { 1 } { 3 } }>-1\\)，即\n\\(\\frac { logx } { -log3 }+\\frac { log\\left ( { x-2 } \\right ) } { -log3 }>-1\\)，\n同乘\\(-log3\\)可得\n\\(logx+log\\left ( { x-2 } \\right ) < log3\\)，\n再利用對數的性質化簡得\n\\(logx\\left ( { x-2 } \\right ) < log3\\)，\n又因為常用對數函數是嚴格遞增函數，所以\n\\(x\\left ( { x-2 } \\right ) < 3\\)，\n即\\(x ^ { 2 } -2x-3 < 0\\)，解得\\(-1 < x < 3\\)。\n最後，綜合以上得\\(2 < x < 3\\)。",
    "ex8": "(1)\t依題意將骨牌的高度依序列出如下表。\n張數\n1\n2\n3\n4\n5\n骨牌高度\n（英吋）\n2\n\\(2\\times \\frac { 3 } { 2 }=3\\)\n\\(3\\times \\frac { 3 } { 2 }=\\frac { 9 } { 2 }\\)\n\\(\\frac { 9 } { 2 }\\times \\frac { 3 } { 2 }=\\frac { 27 } { 4 }\\)\n\\(\\frac { 27 } { 4 }\\times \\frac { 3 } { 2 }=\\frac { 81 } { 8 }\\)\n由上表發現第5張骨牌的高度\\(\\frac { 81 } { 8 }\\)英吋\\(>\\)10英吋。\n故從第5張骨牌開始，骨牌的高度會超過10英吋。\n(2)\t設第n張骨牌的高度會超過臺北101。因為此系列骨牌的高度構成首項為2，公比為\\(\\frac { 3 } { 2 }\\)的等比數列，所以第n張骨牌的高度為\\(2\\times \\left ( { \\frac { 3 } { 2 } } \\right ) ^ { n-1 }\\)。\n依題意可得\\(2\\times \\left ( { \\frac { 3 } { 2 } } \\right ) ^ { n-1 } >20000\\)，整理得\n\\(\\left ( { \\frac { 3 } { 2 } } \\right ) ^ { n-1 } >10000\\)，\n利用常用對數函數為嚴格遞增函數的性質可得\n\\(log\\left ( { \\frac { 3 } { 2 } } \\right ) ^ { n-1 } >log10000\\)，\n利用對數律，可得\n\\(\\left ( { n-1 } \\right )log\\frac { 3 } { 2 }>4\\)，\n移項整理得\n\\(n-1>\\frac { 4 } { log\\frac { 3 } { 2 } }\\approx 22.7\\)，\n即\\(n>23.7\\)。\n故從第24張骨牌開始，骨牌的高度會超過臺北101的高度。",
}

DRAWING_CURVES = {
    "pr1": {"function": "y=log x", "coefficient": "1", "direction": "由左向右上升"},
    "ex1": {"function": "y=-log x", "coefficient": "-1", "direction": "由左向右下降"},
    "ex2": {"function": "y=2log x", "coefficient": "2", "direction": "由左向右上升"},
    "pr3": {"function": "y=-3log x", "coefficient": "-3", "direction": "由左向右下降"},
}

KEYBOARD = ["logarithm", "fraction", "nth_root", "parentheses", "relation", "interval", "choice"]

# Finite variant tables. Seed s >= 1 selects entry (s - 1) % len(table).
TABLES = {
    # (A_x, A_y, coefficient of the candidate function y = coefficient * log x)
    "pr2": [(10, 1, -1), (100, 2, -1), (1000, 3, 1), (Fraction(1, 10), -1, 2), (100, 2, Fraction(-1, 2))],
    "pr4": [-3, -2, -4, -5, 2],
    "pr6": [2, 3, 5, 4, 10],
    "ex4": [(6, 2, 3), (4, 3, 4), (9, 4, 5), (25, 6, 3)],
    "pr7": [(3, 3, 12), (1, 5, 6), (2, 1, 12), (1, 2, 15)],
    "ex5": [(3, 1, 1, 2), (2, 1, 1, 3), (2, 2, 2, 2), (5, 1, 1, 4)],
    "pr8": [(2, 3, 1, 1), (3, 5, 1, 1), (2, 5, 3, 2), (4, 7, 1, 1)],
    "ex6": [(3, 4, 5, 6), (3, 6, 4, 5), (5, 4, 8, 6), (2, 7, 9, 3), (3, 5, 8, 6)],
    "pr9": [(2, 8, 6, 7), (2, 5, 9, 6), (3, 7, 12, 10), (2, 4, 3, 10), (3, 9, 5, 8)],
    "ex7": [(1, 1, 3, 2, -1), (2, 1, 4, 3, -1), (1, 2, 6, 5, -1), (3, 1, 5, 4, -1)],
    # First part: log(x^2) > threshold, where 10^threshold is a perfect square.
    "pr10": [(0, 3, 3, 5, 1), (2, 3, 2, 4, 1), (4, 5, 3, 7, 1), (6, 3, 4, 6, 1)],
    "pr11": [(Fraction(3, 10), 2, 100), (Fraction(1, 2), 2, 50), (Fraction(2, 5), 2, 80), (Fraction(1, 4), 3, 60)],
    "b3": [(6, 2, 5, 3, 2, 2), (8, 1, 3, 2, 3, 2), (5, 3, 2, 5, 2, 2), (9, 3, 4, 3, 4, 1)],
    "b4": [(3, 2, 5, 2), (3, 5, 4, 2), (2, 4, 3, 3), (5, 3, 20, 2), (3, 6, 7, 2)],
    "b5": [(3, 2, 1, 2, 1, 3, -3), (2, 2, 3, 2, 2, 4, -3), (2, 1, 1, 3, 1, 3, -1), (9, 8, 1, 2, 2, 4, -3)],
    "b6": [(Fraction(-5, 2), Fraction(-5, 2)), (Fraction(-5, 2), Fraction(-5)), (Fraction(-5, 2), Fraction(5, 2)), (Fraction(-2,), Fraction(-4))],
    "a7": [(100, 1, 2), (1, 0, 2), (10000, 2, 2), (1000000, 3, 2)],
    "ex8": [(2, Fraction(3, 2), 10, 20000), (1, 2, 20, 10000), (3, 2, 30, 30000), (2, 2, 50, 20000)],
    # tf1: (base, point x, point y); truth is recomputed from log_base(point x) = point y.
    "tf1": [(7, 1, 0), (5, 1, 0), (3, 1, 1), (11, 2, 0), (4, 4, 1)],
    # tf2: (base, x, claimed relation); k = log_base(x).
    "tf2": [(2, "0.01", "<"), (3, "0.1", ">"), (10, "0.001", "<"), (5, "2", "<"), (4, "0.5", ">")],
    # tf3: (base, claimed concavity).
    "tf3": [(10, "向上"), (2, "向上"), (2, "向下"), (Fraction(1, 2), "向上"), (Fraction(1, 3), "向下")],
    # tf4: (logarithm base, exponential base).
    "tf4": [(10, 10), (2, 2), (3, 5), (5, 2), (4, 4)],
    # tf5: (left argument, right argument, relation).
    "tf5": [("0.9", "0.8", ">"), ("0.7", "0.6", "<"), ("0.5", "0.4", ">"), ("0.3", "0.2", "<"), ("0.8", "0.6", ">")],
}


def _idx(seed: int, count: int) -> int:
    return (seed - 1) % count


def _pick(key, seed):
    table = TABLES[key]
    return table[_idx(seed, len(table))]


def _part(key, label, answer, checker, **extra):
    part = {"key": key, "label": label, "checker": checker}
    part.update(extra)
    return part, answer


def _num(key, label, answer, example="例如：填入數值或分數", **extra):
    return _part(key, label, str(answer), "scalar", answer_format_example=example, input_type="math", **extra)


def _roots(key, label, answers, rejected=(), example="例如：x=數值"):
    return _part(key, label, [str(item) for item in answers], "root_set",
                 answer_format_example=example, input_type="math", rejected_roots=[str(item) for item in rejected])


def _tf(answer):
    return _part("choice", "判斷", answer, "true_false",
                 choices=[{"label": "○", "text": "○"}, {"label": "×", "text": "╳"}], input_type="true_false")


def _set(key, label, answer):
    return _part(key, label, answer, "solution_set", input_type="math",
                 answer_format_example="例如：用不等式或區間表示解集合")


def _choices(texts):
    return [{"label": str(i), "text": text} for i, text in enumerate(texts, 1)]


def _ft(value) -> str:
    return domain.fraction_text(value)


def _tex(value) -> str:
    return domain.tex_fraction(value)


def _signed(value) -> str:
    value = Fraction(value)
    return f"+{value}" if value >= 0 else f"-{abs(value)}"


def _linear(shift) -> str:
    shift = Fraction(shift)
    if shift == 0:
        return "x"
    return f"x{_signed(shift)}"


def _content(key: str, seed: int):
    variant = seed != 0
    hint = ""
    if key in DRAWINGS:
        curve = DRAWING_CURVES[key]
        part = _part("drawing", "作圖", "", "manual_drawing", input_type="drawing", graded=False)
        hints = {
            "pr1": "下一步：先在空白坐標格上寫出 x=1 與 x=10 對應的點，再考慮曲線往左右延伸的方向。",
            "ex1": "下一步：先寫出 y=log x 上的點對 x 軸對稱後的縱坐標，再判斷反射後曲線的升降。",
            "ex2": "下一步：先寫出同一個 x 時，目標函數的縱坐標是 y=log x 的幾倍。",
            "pr3": "下一步：先看圖中已知的 y=-log x，再寫出同一個 x 時目標曲線縱坐標的倍率。",
        }[key]
        if key in ORIGINAL_SOLUTIONS:
            solution = [ORIGINAL_SOLUTIONS[key]]
        elif key == "pr1":
            solution = [r"\(y=logx\) 的圖形通過 \((1,0)\) 與 \((10,1)\)，定義域為 \(x>0\)，由左向右上升，往左逐漸貼近 y 軸。"]
        else:
            solution = [r"\(y=-3logx\) 與圖中的 \(y=-logx\) 通過 \((1,0)\)。在 \(x>1\) 時，\(y=-3logx\) 的縱坐標是 \(y=-logx\) 的 3 倍，曲線在 x 軸下方且下降較快。"]
        return ORIGINAL[key], [part], [hints], solution, {
            "drawing_curve": curve,
            "grading_notice": "教材原題：作圖不自動評分，可在手寫區完成。",
        }

    if key == "pr2":
        x, y, coefficient = (10, 1, -1) if not variant else _pick(key, seed)
        coefficient = Fraction(coefficient)
        bx, by = domain.reflect_point_across_x_axis(x, y)
        if not domain.point_on_common_log(x, y):
            raise ValueError("practice 2 point is not on the logarithm graph")
        on_candidate = domain.point_on_scaled_common_log(bx, by, coefficient)
        membership = "是" if on_candidate else "否"
        candidate = rf"y={'' if coefficient == 1 else '-' if coefficient == -1 else _tex(coefficient)}logx"
        stem = ORIGINAL[key] if not variant else (
            rf"已知 \(A\left ( {{ {_tex(x)},\ {y} }} \right )\) 在 \(y=logx\) 的圖形上，且設B點為A點對x軸的對稱點。"
            f"\n(1)求B點的坐標。\n(2)問：B點是否在 \\({candidate}\\) 的圖形上？"
        )
        parts = [
            _part("point", "B點的坐標", [_ft(bx), _ft(by)], "coordinate", input_type="math",
                  answer_format_example="例如：(橫坐標, 縱坐標)"),
            _part("membership", "B點是否在圖形上", membership, "yes_no", input_type="text",
                  choices=[{"label": "是", "text": "是"}, {"label": "否", "text": "否"}]),
        ]
        hints = [
            "下一步：先寫出 A 點對 x 軸對稱時，橫坐標與縱坐標各如何改變。",
            f"下一步：把 B 點的橫坐標代入候選函數 \\({candidate}\\)，再與 B 點的縱坐標比較。",
        ]
        candidate_value = coefficient * Fraction(y)
        solution = [
            rf"(1) A 對 x 軸的對稱點保持橫坐標，縱坐標變號，所以 B 為 \(\left({_tex(bx)},\ {_ft(by)}\right)\)。",
            rf"(2) 候選函數為 \({candidate}\)。代入 B 的橫坐標得縱坐標 \({_ft(candidate_value)}\)，"
            rf"B 的縱坐標為 \({_ft(by)}\)，所以 B 點{'在' if membership == '是' else '不在'}該圖形上。",
        ]
        return stem, parts, hints, solution, {
            "candidate_function": candidate,
            "candidate_coefficient": _ft(coefficient),
            "membership": membership,
        }

    if key == "pr4":
        coefficient = -3 if not variant else _pick(key, seed)
        answer_coef = domain.reflected_log_coefficient(coefficient)
        stem = ORIGINAL[key] if not variant else (
            rf"已知函數 \(f\left ( {{ x }} \right )\) 的圖形與 \(g\left ( {{ x }} \right )={coefficient}logx\) 的圖形對稱於x軸，求 \(f\left ( {{ x }} \right )\)。"
        )
        answer = rf"{_ft(answer_coef)}log x"
        part = _part("f", "f(x)", answer, "log_function", input_type="math", answer_format_example="例如：f(x)=係數·log x")
        hints = ["下一步：先寫出關於 x 軸對稱時，函數值要取相反數的關係。"]
        solution = [rf"關於 x 軸對稱時，\(f(x)=-g(x)={_ft(answer_coef)}logx\)。"]
        return stem, [part], hints, solution, {}

    if key == "pr6":
        base = 2 if not variant else _pick(key, seed)
        inverse = domain.inverse_base_of_log(base)
        stem = ORIGINAL[key] if not variant else (
            rf"已知函數 \(f\left ( {{ x }} \right )\) 的圖形與 \(g\left ( {{ x }} \right )=log_{{ {base} }} x\) 的圖形對稱於直線 \(y=x\)，求 \(f\left ( {{ x }} \right )\)。"
        )
        expression = rf"f(x)={_ft(inverse)}^x"
        part = _part("f", "f(x)", expression, "exponential_function", input_type="math",
                     answer_format_example="例如：f(x)=底數^x", canonical_base=_ft(inverse))
        hints = ["下一步：先寫出關於直線 y=x 對稱所對應的反函數關係，再交換 x 與 y。"]
        solution = [rf"對稱於 \(y=x\) 的圖形是反函數。由 \(y=log_{{{base}}}x\) 得 \(x={base}^y\)，交換後 \(f(x)={base}^x\)。"]
        return stem, [part], hints, solution, {"canonical_base": _ft(inverse)}

    if key in {"ex3", "pr5", "b2", "a8"}:
        answers = {"ex3": ["1", "2", "4"], "pr5": ["2", "3"], "b2": ["1", "2", "4"], "a8": ["1", "3", "4"]}
        options = {
            "ex3": [r"\(a>0\)", r"\(b>0\)", r"\(c>0\)", r"\(a>b\)"],
            "pr5": [r"\(0<a<1\)", r"\({\overline{OP}}=1\)", r"\(a+c=0\)", r"\(c>b\)"],
            "b2": [r"\(a>0\)", r"P點坐標為 \(\left(1,0\right)\)", r"\(b=\frac{1}{3}\)", r"\(3>a\)"],
            "a8": ["x軸", "y軸", "第一象限", "第三象限", "原點"],
        }[key]
        hints = {
            "ex3": "下一步：先依每條曲線由左向右上升或下降，寫出對應係數的正負。",
            "pr5": "下一步：先寫出 a 與 c 兩條曲線對稱於 x 軸時，兩個係數的關係。",
            "b2": "下一步：先寫出 y=3log x 與 y=blog x 對稱於 x 軸時，b 與 3 的關係。",
            "a8": "下一步：先把 log(x²) 改寫成含絕對值的對數，並寫出 x 不能取的值。",
        }[key]
        solutions = {
            "ex3": [ORIGINAL_SOLUTIONS["ex3"]],
            "pr5": [
                r"圖形沒有足夠刻度判定 \(0<a<1\)，所以 (1) 不選。",
                r"對數曲線與 x 軸交於 \((1,0)\)，所以 \(\overline{OP}=1\)。",
                r"\(y=alogx\) 與 \(y=clogx\) 對稱於 x 軸，所以 \(c=-a\)，即 \(a+c=0\)。",
                r"在右側，b 曲線高於 c 曲線，且兩曲線都在 x 軸下方，因此 \(c>b\) 不成立。",
                "故選 (2)(3)。",
            ],
            "b2": [
                r"\(y=alogx\) 由左向右上升，所以 \(a>0\)。",
                r"對數函數通過 \((1,0)\)，所以 P 點坐標為 \((1,0)\)。",
                r"\(y=blogx\) 與 \(y=3logx\) 對稱於 x 軸，所以 \(b=-3\)，不是 \(\frac13\)。",
                r"在 x>1 時，\(y=3logx\) 位於 \(y=alogx\) 上方，所以 \(3>a\)。",
                "故選 (1)(2)(4)。",
            ],
            "a8": [
                r"\(2y=log(x^2)\) 即 \(y=log|x|\)，且 \(x\ne 0\)。",
                r"圖形在 \(x=\pm1\) 與 x 軸相交，並通過第一象限與第三象限。",
                r"因為 \(x\ne0\)，圖形不通過 y 軸，也不通過原點。",
                "故選 (1)(3)(4)。",
            ],
        }[key]
        part = _part("choice", "選出所有正確的選項", answers[key], "multi_choice",
                     choices=_choices(options), input_type="multi_choice")
        return ORIGINAL[key], [part], [hints], solutions, {
            "fixed_original": True, "absolute_value_branches": key == "a8",
        }

    if key == "b1":
        functions = [r"\(y=2logx\)", r"\(y=-2logx\)", r"\(y=3logx\)", r"\(y=-3logx\)"]
        part = _part("matching", "依左側函數由上而下的順序，填入對應圖形", ["g", "h", "f", "k"],
                     "ordered_matching", input_type="ordered_matching", functions=functions,
                     graph_labels=["f(x)", "g(x)", "h(x)", "k(x)"],
                     answer_format_example="依左側函數由上而下，依序填寫圖形名稱")
        hints = ["下一步：先依曲線上升或下降，把四個函數分成正係數與負係數兩組。"]
        solution = [
            r"\(y=2logx\) 對應上升較緩的 \(g(x)\)，\(y=-2logx\) 對應下降較緩的 \(h(x)\)。",
            r"\(y=3logx\) 對應上升較陡的 \(f(x)\)，\(y=-3logx\) 對應下降較陡的 \(k(x)\)。",
            "依左側函數順序為 g、h、f、k。",
        ]
        return ORIGINAL[key], [part], hints, solution, {"fixed_original": True}

    if key == "ex4":
        radical, shift, ratio = (6, 2, 3) if not variant else _pick(key, seed)
        first = domain.power_log_root(radical)
        second = domain.quotient_equation_root(shift, ratio)
        stem = ORIGINAL[key] if not variant else (
            "解下列各方程式：\n"
            rf"(1)\(logx=2log\sqrt[] {{ {radical} }}\)。 "
            rf"(2)\(log\left ( {{ x+{shift} }} \right )-logx=log{ratio}\)。"
        )
        parts = [_roots("p1", "(1)", [first]), _roots("p2", "(2)", [second])]
        hints = ["下一步：先寫出兩小題各自的真數必須為正的條件，再把對數合併。"]
        solution = [ORIGINAL_SOLUTIONS[key]] if not variant else [
            rf"(1) \(2log\sqrt{{{radical}}}=log{radical}\)，所以 \(x={_ft(first)}\)，且符合 \(x>0\)。",
            rf"(2) \(\frac{{x+{shift}}}{{x}}={ratio}\)，解得 \(x={_ft(second)}\)，且符合 \(x>0\)。",
        ]
        return stem, parts, hints, solution, {}

    if key == "pr7":
        coefficient, shift, argument = (3, 3, 12) if not variant else _pick(key, seed)
        valid, rejected = domain.product_equation(coefficient, shift, argument)
        if len(valid) != 1 or not rejected:
            raise ValueError("practice 7 must keep one valid root and reject an extraneous root")
        stem = ORIGINAL[key] if not variant else (
            rf"解方程式 \(log{coefficient}x+log\left ( {{ x-{shift} }} \right )=log{argument}\)。"
        )
        part = _roots("x", "x", valid, rejected)
        hints = ["下一步：先寫出兩個真數都必須大於 0 的條件，再把左邊的對數相加。"]
        solution = [
            rf"定義域為 \(x>{shift}\)。合併得 \({coefficient}x(x-{shift})={argument}\)。",
            "二次方程的候選根為 " + "、".join(_ft(v) for v in (*valid, *rejected)) + "。",
            rf"排除定義域外的根後，\(x={_ft(valid[0])}\)。",
        ]
        return stem, [part], hints, solution, {"rejected_roots": [_ft(v) for v in rejected]}

    if key == "ex5":
        base, shift, power, constant = (3, 1, 1, 2) if not variant else _pick(key, seed)
        product = base ** power * constant
        valid, rejected = domain.product_equation(1, shift, product)
        if len(valid) != 1 or not rejected:
            raise ValueError("example 5 must reject the extraneous root")
        stem = ORIGINAL[key] if not variant else (
            rf"解方程式 \(log_{{ {base} }} x+log_{{ {base} }} \left ( {{ x-{shift} }} \right )={power}+log_{{ {base} }} {constant}\)。"
        )
        part = _roots("x", "x", valid, rejected)
        hints = ["下一步：先寫出真數的定義域，再把右邊的常數改寫成同底對數。"]
        solution = [ORIGINAL_SOLUTIONS[key]] if not variant else [
            rf"定義域為 \(x>{shift}\)。右邊 \(={power}+log_{{{base}}}{constant}=log_{{{base}}}{product}\)。",
            rf"所以 \(x(x-{shift})={product}\)，候選根為 " + "、".join(_ft(v) for v in (*valid, *rejected)) + "。",
            rf"排除不合定義域的根，得 \(x={_ft(valid[0])}\)。",
        ]
        return stem, [part], hints, solution, {"rejected_roots": [_ft(v) for v in rejected]}

    if key == "pr8":
        base, upper, lower, power = (2, 3, 1, 1) if not variant else _pick(key, seed)
        ratio = base ** power
        roots = domain.difference_equation(upper, lower, ratio)
        if len(roots) != 1:
            raise ValueError("practice 8 root is outside its domain")
        stem = ORIGINAL[key] if not variant else (
            rf"解方程式 \(log_{{ {base} }} \left ( {{ x+{upper} }} \right )-log_{{ {base} }} \left ( {{ x-{lower} }} \right )={power}\)。"
        )
        hints = ["下一步：先寫出兩個真數為正的條件，再把對數相減改寫成真數相除。"]
        solution = [
            rf"定義域要求 \(x>{lower}\)。\(\frac{{x+{upper}}}{{x-{lower}}}={base}^{{{power}}}={ratio}\)。",
            rf"解得 \(x={_ft(roots[0])}\)，並符合定義域。",
        ]
        return stem, [_roots("x", "x", roots)], hints, solution, {}

    if key in {"ex6", "pr9"}:
        if key == "ex6":
            base, arg_a, arg_b, arg_c = (3, 4, 5, 6) if not variant else _pick(key, seed)
        else:
            base, arg_a, arg_b, arg_c = (2, 8, 6, 7) if not variant else _pick(key, seed)
        arguments = domain.comparison_arguments_ex6(base, arg_a, arg_b, arg_c)
        order = domain.order_by_arguments(arguments)
        if not variant and order != {"ex6": "a<b<c", "pr9": "b<c<a"}[key]:
            raise ValueError(f"{key} original ordering changed")
        if min(arg_a, arg_b, arg_c) <= 0:
            raise ValueError("comparison arguments must be positive")
        if Fraction(1, base) >= 1:
            raise ValueError("the third term must keep a base smaller than 1")
        stem = ORIGINAL[key] if not variant else (
            rf"利用常用對數函數嚴格遞增的特性，比較 \(a=log_{{ {base} }} {arg_a},\ b=log_{{ {base ** 2} }} {arg_b ** 2},\ "
            rf"c=-log_{{ \frac {{ 1 }} {{ {base} }} }} {arg_c}\) 三數的大小關係。"
        )
        part = _part("order", "大小關係", order, "ordering", input_type="math",
                     answer_format_example="例如：用 < 或 > 連接 a、b、c")
        hints = ["下一步：先用換底公式把三個數寫成同一個大於 1 的底，並處理第三項前面的負號與小於 1 的底數。"]
        solution = [ORIGINAL_SOLUTIONS[key]] if key == "ex6" and not variant else [
            rf"\(a=\frac{{log {arg_a}}}{{log {base}}}\)，\(b=\frac{{log {arg_b}}}{{log {base}}}\)。",
            rf"第三項的底數 \(\frac1{{{base}}}<1\)，前面有負號，所以 \(c=\frac{{log {arg_c}}}{{log {base}}}\)。",
            f"比較共同底數下的真數 {arg_a}、{arg_b}、{arg_c}，得 {order}。",
        ]
        return stem, [part], hints, solution, {
            "comparison_order": order,
            "negative_term": "c",
            "base_less_than_one": f"1/{base}",
            "equivalent_arguments": {name: _ft(value) for name, value in arguments.items()},
        }

    if key == "b4":
        base, arg_a, arg_b, arg_c = (3, 2, 5, 2) if not variant else _pick(key, seed)
        # Compare a=log_base arg_a, b=(1/2)log_base arg_b, c=log_sqrt(base) arg_c = 2 log_base arg_c
        # by comparing arg_a^2, arg_b, arg_c^4 as arguments of log_(base^2), using squares to avoid roots.
        squares = {"a": Fraction(arg_a) ** 2, "b": Fraction(arg_b), "c": Fraction(arg_c) ** 4}
        order = domain.order_by_arguments(squares)
        if not variant and order != "a<b<c":
            raise ValueError("basic exercise 4 original order changed")
        stem = ORIGINAL[key] if not variant else (
            rf"利用常用對數函數嚴格遞增的特性，比較 \(a=log_{{ {base} }} {arg_a},\ b=\frac {{ 1 }} {{ 2 }}log_{{ {base} }} {arg_b},\ "
            rf"c=log_{{ \sqrt[] {{ {base} }} }} {arg_c}\) 三數的大小關係。"
        )
        part = _part("order", "大小關係", order, "ordering", input_type="math",
                     answer_format_example="例如：用 < 或 > 連接 a、b、c")
        hints = ["下一步：先把 b 的係數移到真數，並把 c 的根號底數換成以原底數表示。"]
        solution = [
            rf"\(b=log_{{{base}}}\sqrt{{{arg_b}}}\)，\(c=2log_{{{base}}}{arg_c}=log_{{{base}}}{arg_c ** 2}\)。",
            f"化成同一底數後比較真數，得 {order}。",
        ]
        return stem, [part], hints, solution, {"radical_base": f"sqrt({base})", "comparison_order": order}

    if key == "ex7":
        shift, power, base, gap, right = (1, 1, 3, 2, -1) if not variant else _pick(key, seed)
        upper = shift + 10 ** power
        # (2) log_(1/base) x + log_(1/base)(x-gap) > right
        # reverse: x(x-gap) < base^(-right)
        bound = Fraction(base) ** (-right)
        roots = domain.quadratic_roots(1, -gap, -bound)
        if len(roots) != 2 or roots[1] <= gap:
            raise ValueError("example 7 second inequality has no valid interval")
        first = f"{shift}<x<{upper}"
        second = f"{gap}<x<{_ft(roots[1])}"
        stem = ORIGINAL[key] if not variant else (
            "解下列各不等式：\n"
            rf"(1)\(log\left ( {{ {_linear(shift * -1)} }} \right ) < {power}\)。 "
            rf"(2)\(log_{{ \frac {{ 1 }} {{ {base} }} }} x+log_{{ \frac {{ 1 }} {{ {base} }} }} \left ( {{ x-{gap} }} \right )>{right}\)。"
        )
        parts = [_set("p1", "(1)", first), _set("p2", "(2)", second)]
        hints = ["下一步：先寫出各小題真數為正的條件；第二小題的底數小於 1，移去對數時要檢查不等號方向。"]
        solution = [ORIGINAL_SOLUTIONS[key]] if not variant else [
            rf"(1) 定義域 \(x>{shift}\)，且 \(x-{shift}<{10 ** power}\)，所以 \({first}\)。",
            rf"(2) 定義域 \(x>{gap}\)。底數小於 1，不等號反向，得 \(x(x-{gap})<{_ft(bound)}\)，與定義域相交得 \({second}\)。",
        ]
        return stem, parts, hints, solution, {}

    if key == "pr10":
        power, base, first_shift, second_shift, right = (0, 3, 3, 5, 1) if not variant else _pick(key, seed)
        radius_squared = 10 ** power
        radius = isqrt(radius_squared)
        if radius * radius != radius_squared or radius < 1:
            raise ValueError("square-log boundary must be a positive perfect square")
        if base <= 1:
            raise ValueError("practice 10 second part uses a base greater than 1")
        bound = Fraction(base) ** right
        roots = domain.quadratic_roots(1, -(first_shift + second_shift), first_shift * second_shift - bound)
        domain_start = max(first_shift, second_shift)
        if len(roots) != 2 or not roots[0] < domain_start < roots[1]:
            raise ValueError("practice 10 product interval does not meet its domain")
        first = f"x<-{radius} or x>{radius}"
        second = f"{domain_start}<x<{_ft(roots[1])}"
        if roots[1] <= domain_start:
            raise ValueError("practice 10 second interval is empty")
        stem = ORIGINAL[key] if not variant else (
            "解下列各不等式：\n"
            rf"(1)\(logx ^ {{ 2 }}>{power}\)。 "
            rf"(2)\(log_{{ {base} }} \left ( {{ x-{first_shift} }} \right )+log_{{ {base} }} \left ( {{ x-{second_shift} }} \right ) < {right}\)。"
        )
        parts = [_set("p1", "(1)", first), _set("p2", "(2)", second)]
        hints = ["下一步：第一小題先寫出 x²>0 的條件並保留正負兩支；第二小題先寫出兩個真數的共同定義域。"]
        solution = [
            rf"(1) \(x\ne0\) 且 \(x^2>{radius_squared}\)，所以 \({first}\)，也可寫成 \((-\infty,-{radius})\cup({radius},\infty)\)。",
            rf"(2) 定義域為 \(x>{domain_start}\)。乘積小於 { _ft(bound) } 的範圍與定義域相交，得 \({second}\)。",
        ]
        return stem, parts, hints, solution, {}

    if key == "b5":
        base, linear, right, small_base, shift1, shift2, bound_exp = (
            (3, 2, 1, 2, 1, 3, -3) if not variant else _pick(key, seed)
        )
        threshold = Fraction(base) ** right
        roots = domain.quadratic_roots(1, linear, -threshold)
        if len(roots) != 2:
            raise ValueError("basic exercise 5 first part needs two boundaries")
        # Domain x^2 + linear*x > 0 excludes the interval between its roots.
        domain_roots = sorted([Fraction(0), Fraction(-linear)])
        left_candidates = [roots[0]]
        if roots[0] >= domain_roots[0]:
            raise ValueError("left branch must lie outside the quadratic domain gap")
        first = f"x<{_ft(roots[0])} or x>{_ft(roots[1])}"
        product_limit = Fraction(small_base) ** (-bound_exp)
        roots2 = domain.quadratic_roots(1, -(shift1 + shift2), shift1 * shift2 - product_limit)
        start = max(shift1, shift2)
        if len(roots2) != 2 or not roots2[0] <= start < roots2[1]:
            raise ValueError("basic exercise 5 closed interval is invalid")
        second = f"{start}<x<={_ft(roots2[1])}"
        stem = ORIGINAL[key] if not variant else (
            "解下列各不等式：\n"
            rf"(1)\(log_{{ {base} }} \left ( {{ x ^ {{ 2 }} {_signed(linear)}x }} \right )>{right}\)。"
            "\n"
            rf"(2)\(log_{{ \frac {{ 1 }} {{ {small_base} }} }} \left ( {{ x-{shift1} }} \right )+log_{{ \frac {{ 1 }} {{ {small_base} }} }} \left ( {{ x-{shift2} }} \right )\ge {bound_exp}\)。"
        )
        parts = [_set("p1", "(1)", first), _set("p2", "(2)", second)]
        hints = ["下一步：第一小題先寫出二次真數為正的範圍；第二小題注意底數小於 1 與不等號含有等號。"]
        solution = [
            rf"(1) 真數大於 \({_ft(threshold)}\)，並與真數為正的條件相交，得 \({first}\)。",
            rf"(2) 定義域為 \(x>{start}\)。底數小於 1，不等號反向且保留等號，得 \({second}\)。",
        ]
        return stem, parts, hints, solution, {"left_boundary_checked": _ft(left_candidates[0])}

    if key == "b3":
        upper, lower, ratio, base, constant, power = (6, 2, 5, 3, 2, 2) if not variant else _pick(key, seed)
        roots = domain.difference_equation(upper, lower, ratio)
        if len(roots) != 1:
            raise ValueError("basic exercise 3 quotient root invalid")
        second = Fraction(base ** power, constant)
        if second <= 0:
            raise ValueError("basic exercise 3 second root invalid")
        stem = ORIGINAL[key] if not variant else (
            "解下列各方程式：\n"
            rf"(1)\(log\left ( {{ x+{upper} }} \right )-log\left ( {{ x-{lower} }} \right )=log{ratio}\)。"
            "\n"
            rf"(2)\(log_{{ {base} }} x+log_{{ {base} }} {constant}={power}\)。"
        )
        parts = [_roots("p1", "(1)", roots), _roots("p2", "(2)", [second])]
        hints = ["下一步：先寫出第一小題 x 必須大於的下限，再把兩小題各自合併成一個對數。"]
        solution = [
            rf"(1) 定義域為 \(x>{lower}\)。\(\frac{{x+{upper}}}{{x-{lower}}}={ratio}\)，得 \(x={_ft(roots[0])}\)。",
            rf"(2) \(log_{{{base}}}({constant}x)={power}\)，所以 \({constant}x={base ** power}\)，\(x={_ft(second)}\)。",
        ]
        return stem, parts, hints, solution, {}

    if key == "ex8":
        initial, ratio, low, high = (2, Fraction(3, 2), 10, 20000) if not variant else _pick(key, seed)
        first = domain.first_index_strictly_above(initial, ratio, low)
        second = domain.first_index_strictly_above(initial, ratio, high)
        stem = ORIGINAL[key] if not variant else (
            "懷海德教授曾在《美國物理期刊》發表：「一張骨牌能推倒另一張比它大的骨牌。」探索頻道（Discovery）依此做了實驗，"
            rf"他們設計的骨牌如下：第 \(1\) 張骨牌的高度為 \({_tex(initial)}\) 英吋，之後每一張骨牌的高度皆為前一張骨牌高度的{_tex(ratio)}倍。試回答下列問題："
            "\n"
            rf"(1)	從第幾張骨牌開始，骨牌的高度會超過 \({low}\) 英吋？"
            "\n"
            rf"(2)	在此數學模型下，從第幾張骨牌開始，骨牌的高度會超過臺北 \(101\) 的高度（約{high}英吋）？"
        )
        parts = [
            _num("p1", "(1)", first, "例如：填入第幾張", unit="index"),
            _num("p2", "(2)", second, "例如：填入第幾張", unit="index"),
        ]
        hints = ["下一步：先寫出第 n 張骨牌高度的等比式，並確認題目要求的是嚴格超過。"]
        solution = [ORIGINAL_SOLUTIONS[key]] if not variant else [
            rf"第 n 張骨牌的高度為 \({_tex(initial)}\times\left({_tex(ratio)}\right)^{{n-1}}\)。",
            rf"(1) 第一個嚴格超過 {low} 英吋的是第 {first} 張，前一張尚未超過。",
            rf"(2) 第一個嚴格超過 {high} 英吋的是第 {second} 張，前一張尚未超過。",
        ]
        return stem, parts, hints, solution, {"figure_is_illustration": True}

    if key == "pr11":
        initial, ratio, kilograms = (Fraction(3, 10), 2, 100) if not variant else _pick(key, seed)
        grams = Fraction(kilograms) * 1000
        answer = domain.first_index_strictly_above(initial, ratio, grams)
        stem = ORIGINAL[key] if not variant else (
            rf"中央大學的物理實驗室也做過骨牌效應的實驗，他們設計的骨牌如下：第 \(1\) 張骨牌的重量為{_tex(initial)}公克，"
            rf"之後每一張骨牌的重量皆為前一張骨牌重量的 \({ratio}\) 倍。試問在理想的情況下，從第幾張骨牌開始，骨牌的重量會超過 \({kilograms}\) 公斤？"
        )
        hints = ["下一步：先把公斤換成公克，再寫出第 n 張骨牌重量的等比式。"]
        solution = [
            rf"{kilograms} 公斤 = {_ft(grams)} 公克。第 n 張重量為 \({_tex(initial)}\times {ratio}^{{n-1}}\)。",
            rf"第一個嚴格超過此重量的是第 {answer} 張，並檢查前一張尚未超過。",
        ]
        return stem, [_num("n", "第幾張", answer, "例如：填入第幾張", unit="index")], hints, solution, {}

    if key == "b6":
        coefficient, magnitude = (Fraction(-5, 2), Fraction(-5, 2)) if not variant else _pick(key, seed)
        ratio = domain.magnitude_ratio(coefficient, magnitude)
        stem = ORIGINAL[key] if not variant else (
            rf"星星的「視星等」y與其「亮度」x之間的關係為函數 \(y={_tex(coefficient)}log\left ( {{ \frac {{ x }} {{ a }} }} \right )\)，"
            rf"其中a是織女星的亮度。已知觀測到某星的視星等為 \({_tex(magnitude)}\)，問：該星的亮度為織女星亮度的多少倍？"
        )
        hints = ["下一步：先把已知視星等代入關係式，寫出對數等於多少的等式。"]
        solution = [
            rf"\({_tex(magnitude)}={_tex(coefficient)}log\left(\frac{{x}}{{a}}\right)\)，所以 \(log\left(\frac{{x}}{{a}}\right)={_ft(magnitude / coefficient)}\)。",
            rf"因此 \(\frac{{x}}{{a}}={_ft(ratio)}\)，該星亮度為織女星亮度的 {_ft(ratio)} 倍。",
        ]
        return stem, [_num("ratio", "倍數", _ft(ratio), "例如：填入倍數", unit="倍")], hints, solution, {}

    if key == "a7":
        constant, added, multiplier = (100, 1, 2) if not variant else _pick(key, seed)
        answer = domain.exponential_substitution_solution(constant, multiplier, added)
        stem = ORIGINAL[key] if not variant else (
            rf"解方程式 \(\log(10^{{x}}+{_tex(constant)})=\frac{{x}}{{2}}{_signed(added)}+\log {multiplier}\)。"
        )
        hints = [r"下一步：先令 \(t=10^{x/2}\)，把 \(10^x\) 寫成 \(t^2\)，並把右邊改寫成一個對數。"]
        solution = [
            rf"令 \(t=10^{{x/2}}>0\)，則 \(10^x=t^2\)。",
            rf"方程式化為 \(t^2+{_tex(constant)}={_ft(Fraction(10) ** added * multiplier)}t\)，整理後是完全平方，只有一個正的重根。",
            rf"由 \(t=10^{{x/2}}\) 得 \(x={_ft(answer)}\)。右邊是 \(\frac{{x}}{{2}}\)，不是 \(x^2\)。",
        ]
        return stem, [_roots("x", "x", [answer])], hints, solution, {"substitution": "t=10^(x/2)", "rhs_term": "x/2"}

    if key == "a9":
        coefficient = domain.sensitivity_coefficient_text(10, 1, 2)
        ratio = domain.sensitivity_ratio(1, 2)
        parts = [
            _num("a", "(1) a 的值", coefficient, "例如：用對數表示 a"),
            _num("ratio", "(2) 倍數", _ft(ratio), "例如：填入倍數", unit="倍"),
        ]
        hints = ["下一步：先把圖上的點 (10, 1) 代入 y=a log₂ x，寫出 a 滿足的等式。"]
        solution = [
            r"(1) \(1=a\log_2 10\)，所以 \(a=\frac{1}{\log_2 10}=\log_{10}2\)。",
            r"(2) 亮度感覺由 1 提升為 2 時，\(\log_2 x\) 變為原來的 2 倍，照度由 10 變為 \(10^2=100\)，所以變為原照度的 10 倍。",
        ]
        return ORIGINAL[key], parts, hints, solution, {"fixed_original": True}

    if key.startswith("tf"):
        return _true_false(key, seed)

    raise ValueError(f"unsupported U07 source {key}")


def _true_false(key, seed):
    variant = seed != 0
    number = int(key[2:])
    if not variant:
        stem = ORIGINAL[key]
        answer = {1: "○", 2: "○", 3: "×", 4: "○", 5: "○"}[number]
    elif number == 1:
        base, x, y = _pick(key, seed)
        answer = "○" if domain.logarithm_passes_through(base, x, y) else "×"
        stem = "下列敘述對的打「○」，錯的打「╳」。\n" + rf"對數函數 \(y=log_{{ {base} }} x\) 的圖形過點 \(\left ( {{ {x},\ {y} }} \right )\)。"
    elif number == 2:
        base, x, relation = _pick(key, seed)
        sign = domain.common_log_sign(Fraction(x))
        if Fraction(base) <= 1:
            sign = -sign
        holds = sign < 0 if relation == "<" else sign > 0
        answer = "○" if holds else "×"
        stem = "下列敘述對的打「○」，錯的打「╳」。\n" + rf"若點 \(\left ( {{ {x},\ k }} \right )\) 在 \(y=log_{{ {base} }} x\) 的圖形上，則 \(k{relation}0\)。"
    elif number == 3:
        base, claimed = _pick(key, seed)
        base = Fraction(base)
        actual = "向下" if base > 1 else "向上"
        answer = "○" if actual == claimed else "×"
        base_text = _tex(base)
        expression = "logx" if base == 10 else rf"log_{{ {base_text} }} x"
        stem = "下列敘述對的打「○」，錯的打「╳」。\n" + rf"對數函數 \(y={expression}\) 的圖形是凹口{claimed}。"
    elif number == 4:
        log_base, exp_base = _pick(key, seed)
        answer = "○" if log_base == exp_base else "×"
        stem = "下列敘述對的打「○」，錯的打「╳」。\n" + rf"對數函數 \(y=log_{{ {log_base} }} x\) 的圖形與指數函數 \(y={exp_base} ^ {{ x }}\) 的圖形對稱於直線 \(y=x\)。"
    else:
        left, right, relation = _pick(key, seed)
        difference = domain.common_log_sign(Fraction(left) / Fraction(right))
        holds = difference > 0 if relation == ">" else difference < 0
        answer = "○" if holds else "×"
        stem = "下列敘述對的打「○」，錯的打「╳」。\n" + rf"\(log{left}{relation}log{right}\)。"
    hints = {
        1: "下一步：先寫出對數函數在真數為 1 時的函數值。",
        2: "下一步：先判斷題目中的橫坐標與 1 的大小，再看底數大於 1 時對數值的符號。",
        3: "下一步：先寫出底數大於 1 的對數函數圖形彎曲的方向。",
        4: "下一步：先寫出同底的對數函數與指數函數互為哪一種函數。",
        5: "下一步：先確認常用對數函數由左向右是遞增或遞減，再比較兩個真數。",
    }[number]
    solution = [f"此敘述為{'正確' if answer == '○' else '錯誤'}。"]
    return stem, [_tf(answer)], [hints], solution, {}


def build(key, seed, *, reviewed_source=None, figure_loader=None):
    if key not in ORDER or type(seed) is not int or isinstance(seed, bool) or seed < 0:
        raise ValueError("invalid U07 local source label or seed")
    effective_seed = 0 if key in FIXED else seed
    stem, spec, hints, solution, extra = _content(key, effective_seed)
    if reviewed_source is not None:
        if reviewed_source.get("local_key") != key or reviewed_source.get("skill_id") != OWNERS[key]:
            raise ValueError("reviewed U07 source does not match the candidate label")
        if effective_seed == 0:
            stem = reviewed_source["problem_text"]
    parts = [part for part, _ in spec]
    answer = {part["key"]: value for part, value in spec}
    manual = key in DRAWINGS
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
        "answer_contract": {
            "answer_type": "manual_drawing" if manual else ("multi_part" if len(parts) > 1 else parts[0]["checker"]),
            "parts": parts,
        },
        "show_handwriting": True,
        "runtime_enabled": False,
        "publication_status": "candidate_unpublished",
        "keyboard_groups": list(KEYBOARD),
        "tutor_hints": list(hints),
        "reference_solution": list(solution),
        "inherited_linked_example": INHERITED_LINKS.get(key),
        "pedagogical_linked_example": PEDAGOGICAL_LINKS.get(key),
        "generator_mode": "original_fallback" if key in FIXED else ("original" if seed == 0 else "variant"),
        "fixed_original": key in FIXED,
        "source_problem_text": ORIGINAL[key],
        "source_id": SOURCE_IDS[key],
    }
    payload.update(extra)
    if key in FIXED:
        payload["fixed_reason"] = (
            "手工作圖保留教材原題，不自動評分"
            if manual else "依原圖或原選項判斷，無法安全改寫為等價變題，固定教材原題"
        )

    if manual:
        curve = dict(DRAWING_CURVES[key])
        coefficient = Fraction(curve["coefficient"])
        payload.update(
            grading_mode="manual_reference",
            auto_graded=False,
            counts_toward_mastery=False,
            mastery_numerator=False,
            mastery_denominator=False,
            textbook_original=True,
            answer={"drawing": ""},
            requires_handwriting=True,
            drawing_canvas={
                "kind": "given_curve_and_grid" if key == "pr3" else "blank_axes",
                "optional": True,
                "show_curve": False,
                "show_solution_curve": False,
                "given_curve": "y=-log x" if key == "pr3" else None,
                "x_axis": True,
                "y_axis": True,
            },
            reference_action={
                "available": True,
                "reveals_solution_curve": True,
                "requires_learner_request": True,
                "curve": {
                    "function": curve["function"],
                    "coefficient": curve["coefficient"],
                    "direction": curve["direction"],
                    "domain": "x>0",
                    "passes_through": ["(1, 0)"],
                    "sample_points": domain.log_curve_samples(coefficient),
                },
            },
        )
        payload["answer_contract"]["answer_type"] = "manual_drawing"
        payload["answer_contract"]["graded"] = False
        payload["response_mode"] = "handwritten_drawing"

    if key in FIGURED:
        if reviewed_source is None or not callable(figure_loader):
            raise ValueError("reviewed U07 figure and loader are required")
        digest = reviewed_source.get("figure_sha256", "")
        if digest != FIGURE_HASHES[key]:
            raise ValueError("reviewed U07 figure hash does not match the official source")
        raw = figure_loader(key, digest)
        if not isinstance(raw, bytes) or not raw.startswith(b"\x89PNG\r\n\x1a\n") or sha256(raw).hexdigest() != digest:
            raise ValueError("reviewed U07 figure bytes changed")
        payload.update(
            image_base64="data:image/png;base64," + b64encode(raw).decode("ascii"),
            figure_sha256=digest,
            figure_file=FIGURE_FILES[key],
            figure_placement="stem",
            figure_usage="given_curve_workspace" if key == "pr3" else "question_figure",
        )
    if key == "a8":
        payload["figure_supplied"] = False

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
        values = expected if isinstance(expected, list) else [expected]
        for value in values:
            if example and isinstance(value, str) and len(value) >= 2 and value not in {"○", "×"} and value in example:
                raise ValueError("answer format example discloses the answer")
    return payload


def reference_view(payload):
    """Content shown only after the learner requests the reference."""
    view = {"reference_solution": list(payload.get("reference_solution", []))}
    if payload.get("grading_mode") == "manual_reference":
        view["solution_curve"] = payload["reference_action"]["curve"]
    return view
