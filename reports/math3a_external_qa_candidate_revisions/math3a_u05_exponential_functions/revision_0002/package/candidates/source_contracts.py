"""Exact Unit 5 source contracts and deterministic candidate generation.

Seed 0 preserves the official Stage 1 wording. Later seeds change shared
parameters and recompute the stem, answer, and reference solution together.
Figure-dependent items and manual drawings stay on the original source.
"""
from __future__ import annotations

from base64 import b64encode
from fractions import Fraction
from hashlib import sha256
import re

from . import domain

SKILL_GRAPH = "gh_ExponentialFunctionsAndTheirGraphs"
SKILL_APP = "gh_ApplicationsOfExponentialFunctions"

SOURCE_SHA256 = "fdc9862152bff57e3e9c0033aa41041717bbee315adc389e14ea8184dd1f0dae"

ORDER = (
    "ex1", "pr1", "ex2", "pr2", "pr3", "ex3", "pr4",
    "ex4", "pr5", "ex5", "pr6", "ex6", "pr7", "ex7", "pr8", "ex8", "pr9",
    "tf1", "tf2", "tf3", "tf4", "tf5",
    "b1", "b2", "b3", "b4", "b5", "b6", "b7",
    "a8", "a9", "a10",
)
WORKSHEET = (
    "tf1", "tf2", "tf3", "tf4", "tf5",
    "b1", "b2", "b3", "b4", "b5", "b6", "b7",
    "a8", "a9", "a10",
)
DRAWINGS = frozenset({"ex1", "pr1", "ex2", "pr2"})
FIGURED = frozenset({"ex3", "pr4", "b1", "b2"})
FIXED = DRAWINGS | FIGURED

FIGURE_HASHES = {
    "ex3": "3c8bebee42cf2aafda28bcd48a0270352b4c68552471024c8c797f12e8311c50",
    "pr4": "a7e51094647183318e58372fc4b614aa66d1118ef881f1ef36090b934e0f0f05",
    "b1": "e5a55e41dee114b30bf7f70124bbc7a15ecd3000081a09e843c6e7bfdca745f2",
    "b2": "d2ea9fa25ce9a1b7f3f061c2d35eb18e65c3c1e5b6ad9e94527ad346eb9c5dcd",
}

SOURCE_IDS = {
    "ex1": 2101491, "pr1": 2101494, "ex2": 2101492, "pr2": 2101495, "pr3": 2101496,
    "ex3": 2101493, "pr4": 2101497, "ex4": 2101505, "pr5": 2101510, "ex5": 2101506,
    "pr6": 2101511, "ex6": 2101507, "pr7": 2101512, "ex7": 2101508, "pr8": 2101513,
    "ex8": 2101509, "pr9": 2101514, "tf1": 2101498, "tf2": 2101499, "tf3": 2101500,
    "tf4": 2101501, "tf5": 2101502, "b1": 2101503, "b2": 2101504, "b3": 2101515,
    "b4": 2101516, "b5": 2101517, "b6": 2101518, "b7": 2101519, "a8": 2101520,
    "a9": 2101521, "a10": 2101522,
}

LABELS = {
    "ex1": "例題1", "pr1": "隨堂練習1", "ex2": "例題2", "pr2": "隨堂練習2", "pr3": "隨堂練習3",
    "ex3": "例題3", "pr4": "隨堂練習4", "ex4": "例題4", "pr5": "隨堂練習5", "ex5": "例題5",
    "pr6": "隨堂練習6", "ex6": "例題6", "pr7": "隨堂練習7", "ex7": "例題7", "pr8": "隨堂練習8",
    "ex8": "例題8", "pr9": "隨堂練習9",
    "tf1": "5習題 觀念澄清1", "tf2": "5習題 觀念澄清2", "tf3": "5習題 觀念澄清3",
    "tf4": "5習題 觀念澄清4", "tf5": "5習題 觀念澄清5",
    "b1": "5習題 基礎題1", "b2": "5習題 基礎題2", "b3": "5習題 基礎題3", "b4": "5習題 基礎題4",
    "b5": "5習題 基礎題5", "b6": "5習題 基礎題6", "b7": "5習題 基礎題7",
    "a8": "5習題 進階題8", "a9": "5習題 進階題9", "a10": "5習題 進階題10",
}

GRAPH_KEYS = frozenset({"ex1", "pr1", "ex2", "pr2", "pr3", "ex3", "pr4", "tf1", "tf2", "tf3", "tf4", "tf5", "b1", "b2"})
OWNERS = {key: SKILL_GRAPH if key in GRAPH_KEYS else SKILL_APP for key in ORDER}

# Inherited source links are retained exactly, including links that disagree
# with the mathematical sequence. Pedagogical predecessors are separate.
INHERITED_LINKS = {
    "pr1": "例題1", "pr2": "例題2", "pr3": None, "pr4": "例題3", "pr5": "例題5",
    "pr6": "例題6", "pr7": "例題7", "pr8": "例題8", "pr9": "例題8",
}
PEDAGOGICAL_LINKS = {
    "pr1": "例題1", "pr2": "例題2", "pr3": None, "pr4": "例題3", "pr5": "例題4",
    "pr6": "例題5", "pr7": "例題6", "pr8": "例題7", "pr9": "例題8",
}

OPERATIONS = {
    "ex1": "m3a_u05_draw_increasing_graph",
    "pr1": "m3a_u05_draw_increasing_graph",
    "ex2": "m3a_u05_draw_decreasing_graph",
    "pr2": "m3a_u05_draw_decreasing_graph",
    "pr3": "m3a_u05_axis_reflection",
    "ex3": "m3a_u05_graph_interpretation",
    "pr4": "m3a_u05_graph_interpretation",
    "b1": "m3a_u05_graph_matching",
    "b2": "m3a_u05_graph_interpretation",
    "ex4": "m3a_u05_equation_common_base_and_substitution",
    "pr5": "m3a_u05_equation_quadratic_exponent_and_substitution",
    "b3": "m3a_u05_equation_common_base_and_substitution",
    "ex5": "m3a_u05_compare_decreasing_base",
    "pr6": "m3a_u05_compare_increasing_base",
    "b4": "m3a_u05_compare_increasing_base",
    "ex6": "m3a_u05_inequality_quadratic_exponent_and_substitution",
    "pr7": "m3a_u05_inequality_increasing_base_and_closed_substitution",
    "b5": "m3a_u05_inequality_decreasing_base_and_open_substitution",
    "a8": "m3a_u05_inequality_quadratic_exponent",
    "ex7": "m3a_u05_half_life_threshold_choice",
    "pr8": "m3a_u05_half_life_strict_threshold",
    "b6": "m3a_u05_half_life_inverse_time",
    "a9": "m3a_u05_half_life_ratio",
    "ex8": "m3a_u05_simple_compound_comparison",
    "pr9": "m3a_u05_simple_compound_difference",
    "b7": "m3a_u05_compound_rounded",
    "a10": "m3a_u05_growth_factor",
    "tf1": "m3a_u05_tf1", "tf2": "m3a_u05_tf2", "tf3": "m3a_u05_tf3",
    "tf4": "m3a_u05_tf4", "tf5": "m3a_u05_tf5",
}

STAGES = {
    "ex1": "reference", "pr1": "reference", "ex2": "reference", "pr2": "reference",
    "pr3": "basic", "ex3": "basic", "pr4": "basic",
    "ex4": "basic", "pr5": "advanced",
    "ex5": "basic", "pr6": "basic",
    "ex6": "advanced", "pr7": "advanced",
    "ex7": "advanced", "pr8": "advanced",
    "ex8": "basic", "pr9": "advanced",
}
STAGES.update({key: "assessment" for key in WORKSHEET})

ORIGINAL = {
    "ex1": "描繪指數函數 \\(y=2 ^ { x }\\) 的圖形。",
    "pr1": "描繪指數函數 \\(y=3 ^ { x }\\) 的圖形。",
    "ex2": "描繪指數函數 \\(y=\\left ( { \\frac { 1 } { 2 } } \\right ) ^ { x }\\) 的圖形。",
    "pr2": "描繪指數函數 \\(y=\\left ( { \\frac { 1 } { 3 } } \\right ) ^ { x }\\) 的圖形。",
    "pr3": "已知函數 \\(f\\left ( { x } \\right )\\) 的圖形與 \\(g\\left ( { x } \\right )=\\left ( { \\frac { 1 } { 5 } } \\right ) ^ { x }\\) 的圖形對稱於y軸，求 \\(f\\left ( { x } \\right )\\)。",
    "ex3": "指數函數 \\(y=a ^ { x } ,\\ y=b ^ { x } ,\\ y=c ^ { x }\\) 的圖形如右所示。選出所有正確的選項。\n(1)\\(a>1\\)\n(2)\\(b>1\\)\n(3)\\(c>1\\)\n(4)\\(b>a\\)。",
    "pr4": "指數函數 \\(y=a ^ { x } ,\\ y=b ^ { x } ,\\ y=c ^ { x }\\) 的圖形如右所示，其中 \\(y=a ^ { x }\\) 與 \\(y=c ^ { x }\\) 的圖形對稱於y軸。選出所有正確的選項。\n(1)\\(a>1\\)\n(2)\\({\\overline{ OP }} =1\\)\n(3)\\(ac=1\\)\n(4)\\(c>b\\)。",
    "ex4": "解下列各方程式：\n(1)\\(3 ^ { x } =3\\sqrt[] { 3 }\\)。 (2)\\(\\left ( { \\sqrt[] { 3 } } \\right ) ^ { 3x+1 } =27\\sqrt[] { 3 }\\)。 (3)\\(9 ^ { x } +3 ^ { x+1 } -18=0\\)。",
    "pr5": "解下列各方程式：\n(1)\\(2 ^ { \\frac { x } { 30 } } =1024\\)。 (2)\\(2 ^ { 3x ^ { 2 } } =4\\times 2 ^ { 5x }\\)。 (3)\\(4 ^ { x+1 } -9\\times 2 ^ { x } +2=0\\)。",
    "ex5": "利用指數函數嚴格遞增（減）的特性，比較 \\(a=\\sqrt[] { 0.3 },\\ b=\\left ( { 0.09 } \\right ) ^ { 0.5 } ,\\\\)\n\\(c=\\left ( { \\frac { 10 } { 3 } } \\right ) ^ { -\\frac { 3 } { 2 } }\\) 三數的大小關係。",
    "pr6": "利用指數函數嚴格遞增（減）的特性，比較 \\(a=\\sqrt[] { 2 },\\ b=\\sqrt[3] { 4 },\\ c=\\sqrt[4] { 8 }\\) 三數的大小關係。",
    "ex6": "解下列各不等式：\n(1)\\(\\left ( { 0.7 } \\right ) ^ { x ^ { 2 } } >\\left ( { 0.49 } \\right ) ^ { x }\\)。 (2)\\(4 ^ { x } -2 ^ { x+1 } -8>0\\)。",
    "pr7": "解下列各不等式：\n(1)\\(3 ^ { 2x+1 } >\\frac { 1 } { 3 }\\)。\n(2)\\(2 ^ { 1-2x } -9\\times 2 ^ { -x } +4\\le 0\\)。",
    "ex7": "2014年考古學家於法國北部發現了一尊象牙雕像，利用碳 \\(14\\) 鑑定後，發現該雕像的碳 \\(14\\) 數量少於原來的 \\(\\frac { 1 } { 16 }\\)。已知碳 \\(14\\) 的半衰期約為 \\(5700\\) 年，問：該雕像至少為幾年前的古物？選出最接近的選項。\n(1) 1500年 (2) 3000年 (3) 12000年 (4) 23000年。",
    "pr8": "依據臺灣食品管理法規，一般食品中碘 \\(131\\) 的安全容許量需低於 \\(100\\) 貝克／公斤。已知某食材中，測出碘 \\(131\\) 的含量為 \\(3200\\) 貝克／公斤，且碘 \\(131\\) 的半衰期為 \\(8\\) 天，問：至少要超過幾天其含量才會在安全容許量以內？",
    "ex8": "某銀行推出青年創業優惠貸款方案如下：貸款 \\(100\\) 萬元、年利率為3%、每年計息一次，十年後期滿一次還清本利和。\n(1)\t以單利計息，期滿還款時須還多少錢？\n(2)\t以複利計息，期滿還款時須還多少錢？\n（四捨五入到整數位）",
    "pr9": "某銀行推出六年儲蓄專案如下：一次存 \\(100\\) 萬元、年利率為2.5%、每年計息一次，六年後期滿一次領回本利和。問：六年期滿領回本利和時，複利計息比單利計息多領多少錢？（四捨五入到整數位）",
    "tf1": "下列敘述對的打「○」，錯的打「╳」。\n指數函數 \\(y=7 ^ { x }\\) 的圖形過點 \\(\\left ( { 0,\\ 1 } \\right )\\)。",
    "tf2": "下列敘述對的打「○」，錯的打「╳」。\n若點 \\(\\left ( { -100,\\ k } \\right )\\) 在 \\(y=2 ^ { x }\\) 的圖形上，則 \\(k<0\\)。",
    "tf3": "下列敘述對的打「○」，錯的打「╳」。\n指數函數 \\(y=\\left ( { 0.99 } \\right ) ^ { x }\\) 的圖形與 \\(y=100\\) 不相交。",
    "tf4": "下列敘述對的打「○」，錯的打「╳」。\n指數函數 \\(y=5 ^ { x }\\) 與 \\(y=\\left ( { \\frac { 1 } { 5 } } \\right ) ^ { x }\\) 的圖形都是凹口向上。",
    "tf5": "下列敘述對的打「○」，錯的打「╳」。\n\\(7 ^ { 0.8 }>7 ^ { 0.9 }\\)。",
    "b1": "連連看：將下列各函數連到所對應的函數圖形：\n\\(y=2 ^ { x }\\)\t•\t•　\\(f\\left ( { x } \\right )\\)\n\\(y=\\left ( { \\frac { 1 } { 2 } } \\right ) ^ { x }\\)\t•\t•　\\(g\\left ( { x } \\right )\\)\n\\(y=3 ^ { x }\\)\t•\t•　\\(h\\left ( { x } \\right )\\)\n\\(y=\\left ( { \\frac { 1 } { 3 } } \\right ) ^ { x }\\)\t•\t•　\\(k\\left ( { x } \\right )\\)",
    "b2": "指數函數 \\(y=a ^ { x } ,\\ y=b ^ { x } ,\\ y=3 ^ { x }\\) 的圖形如右圖所示，其中 \\(y=b ^ { x }\\) 與 \\(y=3 ^ { x }\\) 的圖形對稱於y軸。選出所有正確的選項。\n(1)\\(a>1\\)\n(2) P點坐標為 \\(\\left ( { 0,\\ 1 } \\right )\\)\n(3)\\(b=\\frac { 1 } { 3 }\\)\n(4)\\(3>a\\)。",
    "b3": "解下列各方程式：\n(1)\t\\(25 ^ { x-1 } =\\left ( { \\frac { \\sqrt[] { 5 } } { 5 } } \\right ) ^ { 3 }\\)。\n(2)\t\\(4 ^ { x } -7\\times 2 ^ { x } -8=0\\)。",
    "b4": "比較 \\(a=\\sqrt[4] { 125 },\\ b=\\sqrt[3] { 25 },\\ c=\\sqrt[] { 5 }\\) 三數的大小關係。",
    "b5": "解下列各不等式：\n(1)\t\\(\\left ( { \\frac { 4 } { 5 } } \\right ) ^ { x+2 } >1\\)。\n(2)\t\\(4 ^ { x } -3\\times 2 ^ { x } +2 < 0\\)。",
    "b6": "放射性元素碘 \\(131\\) 可用來治療甲狀腺腫瘤，其半衰期為 \\(8\\) 天。已知容器中有碘 \\(131\\) 共200克，經過x天後剩下12.5克，求x的值。",
    "b7": "某保險公司推出教育基金儲蓄專案如下：在嬰兒出生時存 \\(10\\) 萬元、年利率為3.5%、以複利計息且每年計息一次，18年後期滿一次領回本利和。問：期滿時可領回多少錢？（四捨五入到整數位）",
    "a8": "解不等式 \\(\\left ( { 0.3 } \\right ) ^ { x ^ { 2 } -x } >\\left ( { 0.09 } \\right ) ^ { 2x+3 }\\)。",
    "a9": "鉛製容器中有兩種質量相同的放射性物質甲與乙，且甲的半衰期為 \\(30\\) 小時。已知經過 \\(120\\) 小時後甲的質量為乙的兩倍，求乙的半衰期。",
    "a10": "半導體產業的摩爾定律認為「積體電路板可容納的電晶體數目每兩年增加為原來的兩倍」。已知經過t年後，電晶體數目為原來的 \\(a ^ { t }\\) 倍，求a的值。",
}

ORIGINAL_SOLUTIONS = {
    "ex1": "首先列出一些滿足\\(y=2 ^ { x }\\)的點\\(\\left ( { x,\\ y } \\right )\\)。\n\\(\\begin{array}{|c|c|c|c|c|c|c|c|c|c|}\\hline x & -4 & -3 & -2 & -1 & 0 & 1 & 2 & 3 & 4 \\\\ \\hline y=2 ^ { x } & \\frac { 1 } { 16 } & \\frac { 1 } { 8 } & \\frac { 1 } { 4 } & \\frac { 1 } { 2 } & 1 & 2 & 4 & 8 & 16 \\\\ \\hline \\end{array}\\)\n接著，將表列所對應的點逐一畫在坐標平面上（如右圖中的黑點）。此外，可再描出更多的點，如\\(x=\\pm \\frac { 1 } { 2 },\\ \\pm \\frac { 3 } { 2 },\\ \\pm \\frac { 5 } { 2 },\\ \\pm \\frac { 7 } { 2 }\\)所對應的點（此時可利用計算機來求值，例如當\\(x=\\frac { 1 } { 2 }\\)時，\\(y=2 ^ { \\frac { 1 } { 2 } } \\approx 1.41\\)等），在繪製很多個點之後，可看出x愈大，y愈大。最後，如果描點數夠多，並用平滑曲線把這些點連接起來，就可得到函數\\(y=2 ^ { x }\\)的圖形（如右圖中的紅色曲線）。\n觀察\\(y=2 ^ { x }\\)的圖形發現：其圖形通過點\\(\\left ( { 0,\\ 1 } \\right )\\)，恆在x軸上方，且愈往右邊上升愈快，愈往左邊愈貼近x軸。",
    "ex2": "首先列出一些滿足\\(y=\\left ( { \\frac { 1 } { 2 } } \\right ) ^ { x }\\)的點\\(\\left ( { x,\\ y } \\right )\\)。\nx\n−4\n−3\n−2\n−1\n0\n1\n2\n3\n4\n\\(y=\\left ( { \\frac { 1 } { 2 } } \\right ) ^ { x }\\)\n16\n8\n4\n2\n1\n\\(\\frac { 1 } { 2 }\\)\n\\(\\frac { 1 } { 4 }\\)\n\\(\\frac { 1 } { 8 }\\)\n\\(\\frac { 1 } { 16 }\\)\n接著，將表列所對應的點逐一畫在坐標平面上（如右圖中的黑點）。此外，可再描出更多的點，如\\(x=\\pm \\frac { 1 } { 2 },\\ \\pm \\frac { 3 } { 2 },\\ \\pm \\frac { 5 } { 2 },\\ \\pm \\frac { 7 } { 2 }\\)所對應的點（此時可利用計算機來求值，例如當\\(x=\\frac { 1 } { 2 }\\)時，\\(y=\\left ( { \\frac { 1 } { 2 } } \\right ) ^ { \\frac { 1 } { 2 } } \\approx 0.71\\)等）。最後，如果描點數夠多，並用平滑曲線把這些點連接起來，就可得到函數\\(y=\\left ( { \\frac { 1 } { 2 } } \\right ) ^ { x }\\)的圖形（如右圖中的綠色曲線）。\n觀察\\(y=\\left ( { \\frac { 1 } { 2 } } \\right ) ^ { x }\\)的圖形發現：其圖形通過點\\(\\left ( { 0,\\ 1 } \\right )\\)，恆在x軸上方，且愈往右邊愈貼近x軸，愈往左邊上升愈快。",
    "ex3": "由圖形可知：\n(1)\t因為\\(y=a ^ { x }\\)為嚴格遞增函數，所以\\(a>1\\)。\n(2)\t因為\\(y=b ^ { x }\\)為嚴格遞增函數，所以\\(b>1\\)。\n(3)\t因為\\(y=c ^ { x }\\)為嚴格遞減函數，所以\\(0 < c < 1\\)。\n(4)\t作直線\\(x=1\\)分別與\\(y=a ^ { x }\\)和\\(y=b ^ { x }\\)交於\\(A\\left ( { 1,\\ a } \\right ),\\)\n\\(B\\left ( { 1,\\ b } \\right )\\)兩點，如右圖所示；因為B點在A點的上方，所以\\(b>a\\)。\n故選(1)(2)(4)。",
    "ex4": "(1)\t將方程式化為\n\\(3 ^ { x } =3\\sqrt[] { 3 }=3 ^ { \\frac { 3 } { 2 } }\\)，\n又因為指數函數\\(y=3 ^ { x }\\)的圖形與水平線\\(y=3 ^ { \\frac { 3 } { 2 } }\\)僅有一交點，所以\\(x=\\frac { 3 } { 2 }\\)。\n(2)\t因為\n\\(\\left ( { \\sqrt[] { 3 } } \\right ) ^ { 3x+1 } =\\left ( { 3 ^ { \\frac { 1 } { 2 } } } \\right ) ^ { 3x+1 } =3 ^ { \\frac { 3x+1 } { 2 } }\\)且\\(27\\sqrt[] { 3 }=3 ^ { 3 } \\times 3 ^ { \\frac { 1 } { 2 } } =3 ^ { \\frac { 7 } { 2 } }\\)，\n所以方程式可化為\n\\(3 ^ { \\frac { 3x+1 } { 2 } } =3 ^ { \\frac { 7 } { 2 } }\\)，\n可得\\(\\frac { 3x+1 } { 2 }=\\frac { 7 } { 2 }\\)，解得\\(x=2\\)。\n(3)\t設\\(t=3 ^ { x }\\)。因為\n\\(9 ^ { x } =\\left ( { 3 ^ { 2 } } \\right ) ^ { x } =\\left ( { 3 ^ { x } } \\right ) ^ { 2 } =t ^ { 2 }\\)且\\(3 ^ { x+1 } =3 ^ { x } \\times 3=3t\\)，\n所以方程式可化為\n\\(t ^ { 2 } +3t-18=0\\)，\n即\\(\\left ( { t-3 } \\right )\\left ( { t+6 } \\right )=0\\)，解得\\(t=3\\)或\\(t=-6\\)。但因為\\(t=3 ^ { x } >0\\)，所以\\(t=-6\\)不合。\n故\\(t=3\\)，即\\(3 ^ { x } =3=3 ^ { 1 }\\)，解得\\(x=1\\)。",
    "ex5": "將以上三數都化成以0.3為底數的指數：\n\\(a=\\sqrt[] { 0.3 }=\\left ( { 0.3 } \\right ) ^ { \\frac { 1 } { 2 } }\\),\n\\(b=\\left ( { 0.09 } \\right ) ^ { 0.5 } =\\left ( { \\left ( { 0.3 } \\right ) ^ { 2 } } \\right ) ^ { 0.5 } =\\left ( { 0.3 } \\right ) ^ { 1 }\\),\n\\(c=\\left ( { \\frac { 10 } { 3 } } \\right ) ^ { -\\frac { 3 } { 2 } } =\\left ( { \\left ( { 0.3 } \\right ) ^ { -1 } } \\right ) ^ { -\\frac { 3 } { 2 } } =\\left ( { 0.3 } \\right ) ^ { \\frac { 3 } { 2 } }\\)。\n因為\\(y=0.3 ^ { x }\\)是嚴格遞減函數且\\(\\frac { 1 } { 2 } < 1 < \\frac { 3 } { 2 }\\)，所以\\(a>b>c\\)。",
    "ex6": "(1)\t因為\\(0.49=\\left ( { 0.7 } \\right ) ^ { 2 }\\)，所以不等式可化為\n\\(\\left ( { 0.7 } \\right ) ^ { x ^ { 2 } } >\\left ( { 0.7 } \\right ) ^ { 2x }\\)，\n又因為\\(0 < 0.7 < 1\\)，可知以0.7為底的指數函數為嚴格遞減函數，所以\n\\(x ^ { 2 } < 2x\\)，\n即\\(x\\left ( { x-2 } \\right ) < 0\\)，解得\\(0 < x < 2\\)。\n(2)\t設\\(t=2 ^ { x }\\)。因為\n\\(4 ^ { x } =\\left ( { 2 ^ { 2 } } \\right ) ^ { x } =\\left ( { 2 ^ { x } } \\right ) ^ { 2 } =t ^ { 2 }\\)且\\(2 ^ { x+1 } =2 ^ { x } \\times 2=2t\\)，\n所以不等式可化為\n\\(t ^ { 2 } -2t-8>0\\)，\n即\\(\\left ( { t-4 } \\right )\\left ( { t+2 } \\right )>0\\)，解得\\(t>4\\)或\\(t < -2\\)。但因為\\(t=2 ^ { x } >0\\)，所以\n\\(t < -2\\)不合。\n故\\(t>4\\)，即\\(2 ^ { x } >4=2 ^ { 2 }\\)，解得\\(x>2\\)。",
    "ex7": "設此雕像為x年前的古物。因為碳14的半衰期約為5700年，表示該元素經過5700年後數量剩下原來的\\(\\frac { 1 } { 2 }\\)，所以，經過x年後，碳14的數量變為原來的\\(\\left ( { \\frac { 1 } { 2 } } \\right ) ^ { \\frac { x } { 5700 } }\\)。依據題意可得\n\\(\\left ( { \\frac { 1 } { 2 } } \\right ) ^ { \\frac { x } { 5700 } } < \\frac { 1 } { 16 }\\)，\n再將不等式化為\n\\(\\left ( { \\frac { 1 } { 2 } } \\right ) ^ { \\frac { x } { 5700 } } < \\left ( { \\frac { 1 } { 2 } } \\right ) ^ { 4 }\\)，\n又因為\\(0 < \\frac { 1 } { 2 } < 1\\)，可知以\\(\\frac { 1 } { 2 }\\)為底的指數函數為嚴格遞減函數，所以\n\\(\\frac { x } { 5700 }>4\\)，\n解得\n\\(x>22800\\)。\n故選(4)。",
    "ex8": "(1)\t十年後單利的本利和為\n\\(100\\left ( { 1+3%\\times 10 } \\right )=100\\left ( { 1+0.3 } \\right )=130\\)（萬元）。\n(2)\t十年後複利的本利和為\n\\(100\\left ( { 1+3% } \\right ) ^ { 10 } =100\\left ( { 1.03 } \\right ) ^ { 10 }\\)（萬元）\\(\\approx\\)1343916（元）。",
}

DRAWING_BASES = {
    "ex1": Fraction(2),
    "pr1": Fraction(3),
    "ex2": Fraction(1, 2),
    "pr2": Fraction(1, 3),
}

KEYBOARD = ["exponential_x", "fraction", "nth_root", "relation", "exponential_interval", "set_braces"]


def _idx(seed: int, count: int) -> int:
    return (seed - 1) % count


def _tex_frac(value: Fraction) -> str:
    value = Fraction(value)
    if value.denominator == 1:
        return str(value.numerator)
    sign = "-" if value < 0 else ""
    return rf"{sign}\frac{{{abs(value.numerator)}}}{{{value.denominator}}}"


def _linear_coefficient(value: Fraction) -> str:
    value = Fraction(value)
    if value == 1:
        return ""
    if value == -1:
        return "-"
    return _tex_frac(value)


def _middle_power_term(coefficient: Fraction, power: str) -> str:
    """Render ``- c × power``; omit a zero term and a unit coefficient."""
    coefficient = Fraction(coefficient)
    if coefficient == 0:
        return ""
    magnitude = abs(coefficient)
    factor = "" if magnitude == 1 else rf"{_tex_frac(magnitude)}\times "
    return rf" {'-' if coefficient > 0 else '+'} {factor}{power}"


def _radical(base, exponent):
    exponent = Fraction(exponent)
    radicand = int(base) ** exponent.numerator
    if exponent.denominator == 2:
        return rf"\sqrt{{{radicand}}}"
    return rf"\sqrt[{exponent.denominator}]{{{radicand}}}"


def _base_power(base, exponent):
    return rf"\left({_tex_frac(base)}\right)^{{{_tex_frac(exponent)}}}"



def _plain(value: Fraction) -> str:
    return domain.reduced_fraction_text(Fraction(value))


def _part(key, label, answer, checker, **extra):
    part = {"key": key, "label": label, "checker": checker}
    part.update(extra)
    return part, answer


def _choices(texts):
    return [{"label": str(i), "text": text} for i, text in enumerate(texts, 1)]


def _tf_part(answer):
    return _part("choice", "判斷", answer, "true_false", choices=[{"label": "○", "text": "○"}, {"label": "×", "text": "╳"}])


def _fmt_money(value: int) -> str:
    return f"{value:,}"


def _drawing_points(base: Fraction):
    points = []
    for x in range(-4, 5):
        y = base ** x
        points.append([x, _plain(y)])
    return points


def _content(key: str, seed: int):
    variant = seed != 0
    pick = (lambda options: options[_idx(seed, len(options))]) if variant else None

    if key in DRAWINGS:
        base = DRAWING_BASES[key]
        direction = "由左向右上升" if base > 1 else "由左向右下降"
        hints = ["先列出幾個整數 x 對應的函數值，再把這些點標在坐標平面上。"]
        solution = [ORIGINAL_SOLUTIONS[key]] if key in ORIGINAL_SOLUTIONS else [
            "先列出若干對應點，標在坐標平面上，再用平滑曲線連接。圖形通過 (0, 1)，並恆在 x 軸上方。"
        ]
        part = _part("drawing", "作圖", "", "manual_drawing", input_type="drawing", graded=False)
        return ORIGINAL[key], [part], hints, solution, {
            "drawing_base": _plain(base),
            "curve_direction": direction,
        }

    if key == "pr3":
        denominator = pick([4, 6, 7, 8]) if variant else 5
        base = Fraction(1, denominator)
        reflected = domain.reflection_base(base)
        stem = ORIGINAL[key] if not variant else (
            rf"已知函數 \(f\left ( {{ x }} \right )\) 的圖形與 \(g\left ( {{ x }} \right )=\left ( {{ \frac {{ 1 }} {{ {denominator} }} }} \right ) ^ {{ x }}\) 的圖形對稱於y軸，求 \(f\left ( {{ x }} \right )\)。"
        )
        hints = ["關於 y 軸對稱時，把原函數中的 x 換成 −x。"]
        solution = [rf"\(f(x)=g(-x)=\left(\frac{{1}}{{{denominator}}}\right)^{{-x}}={_plain(reflected)}^x\)。"]
        return stem, [_part("f", r"f(x)", _plain(reflected), "exponential_function", answer_format_example="例如：f(x)=a^x")], hints, solution, {}

    if key in {"ex3", "pr4", "b2"}:
        answers = {"ex3": ["1", "2", "4"], "pr4": ["1", "2", "3", "4"], "b2": ["1", "2", "3"]}
        option_text = {
            "ex3": [r"\(a>1\)", r"\(b>1\)", r"\(c>1\)", r"\(b>a\)"],
            "pr4": [r"\(a>1\)", r"\(\overline{OP}=1\)", r"\(ac=1\)", r"\(c>b\)"],
            "b2": [r"\(a>1\)", r"P點坐標為 \(\left(0,1\right)\)", r"\(b=\frac{1}{3}\)", r"\(3>a\)"],
        }[key]
        hints = ["先由曲線向右上升或下降判斷底數與 1 的大小，再比較同一橫坐標上的高度。"]
        if key == "ex3":
            solution = [ORIGINAL_SOLUTIONS[key]]
        elif key == "pr4":
            solution = [
                r"\(y=a^x\) 嚴格遞增，所以 \(a>1\)。",
                r"指數函數都通過與 y 軸的交點 \((0,1)\)，所以 \(\overline{OP}=1\)。",
                r"\(y=a^x\) 與 \(y=c^x\) 對稱於 y 軸，所以 \(c=\frac1a\)，即 \(ac=1\)。",
                "比較兩條遞減曲線在 y 軸右側的位置，可得 c>b。",
                "故選 (1)(2)(3)(4)。",
            ]
        else:
            solution = [
                r"\(y=a^x\) 嚴格遞增，所以 \(a>1\)。",
                r"指數函數的圖形通過 \((0,1)\)，所以 P 點坐標為 \((0,1)\)。",
                r"\(y=b^x\) 與 \(y=3^x\) 對稱於 y 軸，所以 \(b=\frac13\)。",
                r"在 y 軸右側，\(y=a^x\) 位於 \(y=3^x\) 上方，所以 \(a>3\)，因此 \(3>a\) 不成立。",
                "故選 (1)(2)(3)。",
            ]
        part = _part("choice", "選出所有正確的選項", answers[key], "multi_choice",
                     choices=_choices(option_text), input_type="multi_choice")
        return ORIGINAL[key], [part], hints, solution, {}

    if key == "b1":
        functions = [
            r"\(y=2^x\)",
            r"\(y=\left(\frac12\right)^x\)",
            r"\(y=3^x\)",
            r"\(y=\left(\frac13\right)^x\)",
        ]
        parts = [
            _part("matching", "依左側函數由上而下的順序，填入對應圖形", ["k", "f", "h", "g"],
                  "ordered_matching", input_type="ordered_matching",
                  functions=functions, graph_labels=["f(x)", "g(x)", "h(x)", "k(x)"],
                  answer_format_example="依左側函數由上而下，依序填寫圖形名稱")
        ]
        hints = ["先分辨每條曲線向右上升或下降，再比較同方向曲線上升或下降的快慢。"]
        solution = [
            r"\(y=2^x\) 對應 \(k(x)\)，\(y=\left(\frac12\right)^x\) 對應 \(f(x)\)，"
            r"\(y=3^x\) 對應 \(h(x)\)，\(y=\left(\frac13\right)^x\) 對應 \(g(x)\)。",
            "依左側函數順序為 k、f、h、g。",
        ]
        return ORIGINAL[key], parts, hints, solution, {}

    if key == "ex4":
        if not variant:
            stem = ORIGINAL[key]
            answers = ("3/2", "2", "1")
            solution = [ORIGINAL_SOLUTIONS[key]]
        else:
            base, first, second, root, negative = pick([
                (2, Fraction(5, 2), 3, 2, -4),
                (5, Fraction(3, 2), 1, 2, -3),
                (2, Fraction(7, 2), 4, 3, -5),
            ])
            # (1) base^x = base^first
            # (2) sqrt(base)^(linear) chosen so exponent equals second
            # (3) (base^2)^x + coefficient*base^x + constant = 0 with roots base^root and negative
            positive_t = base ** root
            coefficient = -(positive_t + negative)
            constant = positive_t * negative
            stem = (
                "解下列各方程式：\n"
                rf"(1)\({base} ^ {{ x }} ={base} ^ {{ {_tex_frac(first)} }}\)。 "
                rf"(2)\(\left ( {{ \sqrt[] {{ {base} }} }} \right ) ^ {{ 2x }} ={base} ^ {{ {second} }}\)。 "
                rf"(3)\({base ** 2} ^ {{ x }}{_middle_power_term(-Fraction(coefficient), f'{base} ^ {{ x }}')} "
                rf"{'+' if constant >= 0 else '-'}{abs(constant)}=0\)。"
            )
            answers = (_plain(first), str(second), str(root))
            solution = [
                rf"(1) 同底比較指數，得 \(x={_tex_frac(first)}\)。",
                rf"(2) 化成以 {base} 為底後比較指數，得 \(x={second}\)。",
                rf"(3) 令 \(t={base}^x>0\)，捨去不合的負根，得 \(x={root}\)。",
            ]
        parts = [
            _part("p1", "(1)", answers[0], "scalar", answer_format_example="例如：x=分數"),
            _part("p2", "(2)", answers[1], "scalar", answer_format_example="例如：x=整數"),
            _part("p3", "(3)", answers[2], "scalar", answer_format_example="例如：x=整數"),
        ]
        hints = ["先把等號兩邊化成相同底數，再比較指數；含有平方的指數式可先做代換，並檢查代換量必須為正。"]
        return stem, parts, hints, solution, {"subtask_methods": ["common_base", "common_base", "positive_substitution"]}

    if key == "pr5":
        if not variant:
            stem = ORIGINAL[key]
            answers = ("300", ["-1/3", "2"], ["-2", "1"])
            solution = [
                r"(1) \(1024=2^{10}\)，所以 \(\frac{x}{30}=10\)，\(x=300\)。",
                r"(2) \(3x^2=5x+2\)，即 \((3x+1)(x-2)=0\)，\(x=-\frac13\) 或 \(x=2\)。",
                r"(3) 令 \(t=2^x\)，\(4t^2-9t+2=0\)，\(t=\frac14\) 或 \(t=2\)，所以 \(x=-2\) 或 \(x=1\)。",
            ]
        else:
            divisor, power, r1, r2, s1, s2 = pick([
                (20, 8, Fraction(-1, 2), Fraction(3), -1, 2),
                (12, 6, Fraction(-2, 3), Fraction(1), -3, 1),
                (15, 7, Fraction(1, 3), Fraction(-2), -1, 3),
            ])
            first = divisor * power
            # 2^(3x^2) = 2^(linear): construct 3(x-r1)(x-r2)=0
            # Use exponent equation A x^2 = B x + C with roots r1,r2.
            A = 3
            B = A * (r1 + r2)
            C = -A * r1 * r2
            # substitution roots are 2^s
            t1, t2 = Fraction(2) ** s1, Fraction(2) ** s2
            # equation  t^2 - (t1+t2)t + t1*t2 = 0, multiplied to clear denominators
            sum_t = t1 + t2
            prod_t = t1 * t2
            stem = (
                "解下列各方程式：\n"
                rf"(1)\(2 ^ {{ \frac {{ x }} {{ {divisor} }} }} ={2 ** power}\)。 "
                rf"(2)\(2 ^ {{ {A}x ^ {{ 2 }} }} =2 ^ {{ {_linear_coefficient(B)}x {'+' if C >= 0 else '-'} {_tex_frac(abs(C))} }}\)。 "
                rf"(3)\(4 ^ {{ x }}{_middle_power_term(sum_t, '2 ^ { x }')} + {_tex_frac(prod_t)}=0\)。"
            )
            answers = (str(first), [_plain(r1), _plain(r2)], [str(s1), str(s2)])
            solution = [
                rf"(1) \(x={first}\)。",
                rf"(2) 比較指數後解二次方程式，\(x={_tex_frac(r1)}\) 或 \(x={_tex_frac(r2)}\)。",
                rf"(3) 代換後得兩個正根，對應 \(x={s1}\) 或 \(x={s2}\)。",
            ]
        parts = [
            _part("p1", "(1)", answers[0], "scalar", answer_format_example="例如：x=整數"),
            _part("p2", "(2) 所有解", answers[1], "root_set", answer_format_example="例如：{解1, 解2}"),
            _part("p3", "(3) 所有解", answers[2], "root_set", answer_format_example="例如：{解1, 解2}"),
        ]
        hints = ["先統一底數並比較指數。指數含有 x 的平方時，整理成二次方程式；代換後只保留正的代換值。"]
        return stem, parts, hints, solution, {
            "subtask_methods": ["common_base", "quadratic_exponent", "positive_substitution"]
        }

    if key == "b3":
        if not variant:
            stem = ORIGINAL[key]
            answers = ("1/4", "3")
            solution = [
                r"(1) \(25^{x-1}=5^{2x-2}\)，\(\left(\frac{\sqrt5}{5}\right)^3=5^{-3/2}\)，所以 \(2x-2=-\frac32\)，\(x=\frac14\)。",
                r"(2) 令 \(t=2^x\)，\(t^2-7t-8=0\)，\((t-8)(t+1)=0\)。捨去 \(t=-1\)，\(t=8\)，所以 \(x=3\)。",
            ]
        else:
            answer1, root, negative = pick([
                (Fraction(1, 2), 2, -3),
                (Fraction(-1, 2), 4, -2),
                (Fraction(3, 4), 1, -5),
            ])
            # 25^(x-1)=5^e, 2(x-1)=e. Choose e = 2(answer1-1)
            exponent = 2 * (answer1 - 1)
            positive_t = 2 ** root
            coefficient = -(positive_t + negative)
            constant = positive_t * negative
            stem = (
                "解下列各方程式：\n"
                rf"(1)\t\(25 ^ {{ x-1 }} =5 ^ {{ {_tex_frac(exponent)} }}\)。\n"
                rf"(2)\t\(4 ^ {{ x }}{_middle_power_term(-Fraction(coefficient), '2 ^ { x }')} "
                rf"{'+' if constant >= 0 else '-'}{abs(constant)}=0\)。"
            )
            answers = (_plain(answer1), str(root))
            solution = [
                rf"(1) 統一底數後比較指數，\(x={_tex_frac(answer1)}\)。",
                rf"(2) 代換並捨去負根，\(x={root}\)。",
            ]
        parts = [
            _part("p1", "(1)", answers[0], "scalar", answer_format_example="例如：x=分數"),
            _part("p2", "(2)", answers[1], "scalar", answer_format_example="例如：x=整數"),
        ]
        hints = ["先把兩邊寫成同一底數的次方。第二小題令底數的 x 次方為新變數，並排除不大於 0 的代換值。"]
        return stem, parts, hints, solution, {"subtask_methods": ["common_base", "positive_substitution"]}

    if key in {"ex5", "pr6", "b4"}:
        return _comparison(key, variant, pick)

    if key in {"ex6", "pr7", "b5", "a8"}:
        return _inequality(key, variant, pick)

    if key in {"ex7", "pr8", "b6", "a9"}:
        return _half_life(key, variant, pick)

    if key in {"ex8", "pr9", "b7", "a10"}:
        return _growth(key, variant, pick)

    if key.startswith("tf"):
        return _true_false(key, variant, pick)

    raise KeyError(key)


def _comparison(key, variant, pick):
    if key == "ex5":
        if not variant:
            stem = ORIGINAL[key]
            order = "a>b>c"
            solution = [ORIGINAL_SOLUTIONS[key]]
            parameters = {"base": "0.3", "exponents": {"a": "1/2", "b": "1", "c": "3/2"}}
        else:
            base, ea, eb, ec = pick([
                (Fraction(2, 5), Fraction(1, 3), Fraction(2, 3), Fraction(4, 3)),
                (Fraction(1, 4), Fraction(3, 2), Fraction(1, 2), Fraction(1)),
                (Fraction(3, 5), Fraction(2), Fraction(1, 2), Fraction(3, 2)),
            ])
            exponents = {"a": ea, "b": eb, "c": ec}
            order = domain.ordering_text(domain.compare_powers(base, exponents))
            stem = (
                "利用指數函數嚴格遞增（減）的特性，比較 "
                rf"\(a={_base_power(base,ea)},\ b={_base_power(base**2,eb/2)},\ "
                rf"c={_base_power(1/base,-ec)}\) 三數的大小關係。"
            )
            solution = [rf"化成同一底數後，依底數介於 0 與 1 時指數函數嚴格遞減來比較，得 \({order}\)。"]
            parameters = {"base": _plain(base), "exponents": {name: _plain(value) for name, value in exponents.items()}}
        hints = ["先把三個數改寫成同一個底數的次方，再依該底數的指數函數是遞增或遞減比較指數。"]
    elif key == "pr6":
        if not variant:
            stem = ORIGINAL[key]
            order = "a<b<c"
            solution = [r"\(a=2^{1/2}\)，\(b=2^{2/3}\)，\(c=2^{3/4}\)。底數 2>1，指數函數嚴格遞增，且 \(\frac12<\frac23<\frac34\)，所以 \(a<b<c\)。"]
            parameters = {"base": "2", "exponents": {"a": "1/2", "b": "2/3", "c": "3/4"}}
        else:
            base, ea, eb, ec = pick([
                (3, Fraction(1, 2), Fraction(1, 3), Fraction(3, 4)),
                (5, Fraction(2, 3), Fraction(3, 2), Fraction(1, 4)),
                (2, Fraction(5, 4), Fraction(1, 3), Fraction(3, 2)),
            ])
            exponents = {"a": ea, "b": eb, "c": ec}
            order = domain.ordering_text(domain.compare_powers(Fraction(base), exponents))
            stem = (
                "利用指數函數嚴格遞增（減）的特性，比較 "
                rf"\(a={_radical(base,ea)},\ b={_radical(base,eb)},\ c={_radical(base,ec)}\) 三數的大小關係。"
            )
            solution = [rf"底數大於 1，指數較大者函數值較大，所以 \({order}\)。"]
            parameters = {"base": str(base), "exponents": {name: _plain(value) for name, value in exponents.items()}}
        hints = ["把根式寫成同一個底數的分數次方，再比較指數；底數大於 1 時，指數大小順序與函數值大小順序相同。"]
    else:
        if not variant:
            stem = ORIGINAL[key]
            order = "a>b>c"
            solution = [r"\(a=5^{3/4}\)，\(b=5^{2/3}\)，\(c=5^{1/2}\)。因為 \(\frac34>\frac23>\frac12\)，且底數 5>1，所以 \(a>b>c\)。"]
            parameters = {"base": "5", "exponents": {"a": "3/4", "b": "2/3", "c": "1/2"}}
        else:
            base, ea, eb, ec = pick([
                (3, Fraction(1, 2), Fraction(5, 6), Fraction(2, 3)),
                (7, Fraction(4, 3), Fraction(1, 2), Fraction(3, 4)),
                (2, Fraction(1, 3), Fraction(3, 4), Fraction(1, 2)),
            ])
            exponents = {"a": ea, "b": eb, "c": ec}
            order = domain.ordering_text(domain.compare_powers(Fraction(base), exponents))
            stem = (
                rf"比較 \(a={_radical(base,ea)},\ b={_radical(base,eb)},\ "
                rf"c={_radical(base,ec)}\) 三數的大小關係。"
            )
            solution = [rf"統一底數並比較指數，得 \({order}\)。"]
            parameters = {"base": str(base), "exponents": {name: _plain(value) for name, value in exponents.items()}}
        hints = ["先將各根式化成同一底數的指數，再比較指數大小。"]
    part = _part("order", "大小關係", order, "ordering", answer_format_example="例如：用 < 或 > 寫出三個數的大小關係")
    return stem, [part], hints, solution, {"parameters": parameters}


def _inequality(key, variant, pick):
    if key == "ex6":
        if not variant:
            stem = ORIGINAL[key]
            first, second = "0<x<2", "x>2"
            solution = [ORIGINAL_SOLUTIONS[key]]
        else:
            base, upper, boundary = pick([
                (Fraction(1, 2), 3, 1),
                (Fraction(3, 5), 4, 3),
                (Fraction(4, 5), 1, 4),
            ])
            first = f"0<x<{upper}"
            second = f"x>{boundary}"
            # (base)^(x^2) > (base)^(upper*x)
            # substitution:  base^(2x) - (base^boundary + negative? ) ...
            # Use t^2 - (positive + negative)*... choose t > base^boundary and discard t < negative.
            # Build with base 2 substitution regardless of first base, preserving method.
            cut = 2 ** boundary
            rejected = -2
            linear = -(cut + rejected)
            constant = cut * rejected
            stem = (
                "解下列各不等式：\n"
                rf"(1)\(\left ( {{ {_plain(base)} }} \right ) ^ {{ x ^ {{ 2 }} }} >\left ( {{ {_plain(base)} }} \right ) ^ {{ {_linear_coefficient(Fraction(upper))}x }}\)。 "
                rf"(2)\(4 ^ {{ x }}{_middle_power_term(-Fraction(linear), '2 ^ { x }')} {'+' if constant >= 0 else '-'}{abs(constant)}>0\)。"
            )
            solution = [
                rf"(1) 底數介於 0 與 1，不等號反向，得 \({first}\)。",
                rf"(2) 代換後捨去負的範圍，得 \({second}\)。",
            ]
        parts = [
            _part("p1", "(1)", first, "solution_set", variable="x", answer_format_example="例如：用不等式或區間表示"),
            _part("p2", "(2)", second, "solution_set", variable="x", answer_format_example="例如：用不等式表示"),
        ]
        hints = ["統一底數後，先確認底數是否介於 0 與 1，以決定比較指數時不等號是否反向。代換後要利用代換量為正，刪去不合的部分。"]
        methods = ["quadratic_exponent_decreasing_base", "positive_substitution"]
        return stem, parts, hints, solution, {"subtask_methods": methods}

    if key == "pr7":
        if not variant:
            stem = ORIGINAL[key]
            first, second = "x>-1", "[-2,1]"
            solution = [
                r"(1) \(\frac13=3^{-1}\)，底數 3>1，所以 \(2x+1>-1\)，\(x>-1\)。",
                r"(2) 令 \(t=2^{-x}>0\)，\(2t^2-9t+4\le0\)，即 \((2t-1)(t-4)\le0\)，\(\frac12\le t\le4\)。因此 \(-2\le x\le1\)。",
            ]
        else:
            boundary, low, high = pick([
                (2, -1, 2),
                (-2, -3, 0),
                (1, 0, 3),
            ])
            first = f"x>{boundary}"
            second = f"[{low},{high}]"
            # 3^(x - boundary) > 1 => x > boundary
            # t=2^{-x}; low <= x <= high <=> 2^{-high} <= t <= 2^{-low}
            t_low = Fraction(2) ** (-high)
            t_high = Fraction(2) ** (-low)
            sum_t = t_low + t_high
            prod_t = t_low * t_high
            stem = (
                "解下列各不等式：\n"
                rf"(1)\(3 ^ {{ x-{boundary} }} >1\)。" + "\n"
                rf"(2)\(2 ^ {{ -2x }}{_middle_power_term(sum_t, '2 ^ { -x }')} + {_tex_frac(prod_t)}\le 0\)。"
            )
            solution = [
                rf"(1) 底數大於 1，得 \({first}\)。",
                rf"(2) 代換並保留端點，得 \({second}\)。",
            ]
        parts = [
            _part("p1", "(1)", first, "solution_set", variable="x", answer_format_example="例如：用不等式表示"),
            _part("p2", "(2)", second, "solution_set", variable="x", answer_format_example="例如：用區間或不等式表示"),
        ]
        hints = ["底數大於 1 時，比較指數可以保持不等號方向。含有小於或等於時，要保留可以取到的端點。"]
        return stem, parts, hints, solution, {
            "subtask_methods": ["increasing_base", "positive_substitution_closed_endpoints"]
        }

    if key == "b5":
        if not variant:
            stem = ORIGINAL[key]
            first, second = "x<-2", "(0,1)"
            solution = [
                r"(1) \(1=\left(\frac45\right)^0\)，底數介於 0 與 1，所以 \(x+2<0\)，\(x<-2\)。",
                r"(2) 令 \(t=2^x\)，\((t-1)(t-2)<0\)，\(1<t<2\)，所以 \(0<x<1\)。",
            ]
        else:
            shift, low, high = pick([
                (3, -1, 1),
                (1, 1, 2),
                (4, -2, 0),
            ])
            first = f"x<-{shift}"
            second = f"({low},{high})"
            t_low = Fraction(2) ** low
            t_high = Fraction(2) ** high
            sum_t = t_low + t_high
            prod_t = t_low * t_high
            stem = (
                "解下列各不等式：\n"
                rf"(1)\t\(\left ( {{ \frac {{ 4 }} {{ 5 }} }} \right ) ^ {{ x+{shift} }} >1\)。\n"
                rf"(2)\t\(4 ^ {{ x }}{_middle_power_term(sum_t, '2 ^ { x }')} + {_tex_frac(prod_t)} < 0\)。"
            )
            solution = [
                rf"(1) 底數小於 1，不等號反向，得 \({first}\)。",
                rf"(2) 代換後得開區間 \({second}\)。",
            ]
        parts = [
            _part("p1", "(1)", first, "solution_set", variable="x", answer_format_example="例如：用不等式表示"),
            _part("p2", "(2)", second, "solution_set", variable="x", answer_format_example="例如：用區間或不等式表示"),
        ]
        hints = ["底數介於 0 與 1 時，比較指數要改變不等號方向。第二小題先代換，再把代換量的範圍換回 x。"]
        return stem, parts, hints, solution, {
            "subtask_methods": ["decreasing_base", "positive_substitution_open_interval"]
        }

    # a8
    if not variant:
        stem = ORIGINAL[key]
        answer = "(-1,6)"
        solution = [
            r"\(0.09=0.3^2\)，所以 \(\left(0.3\right)^{x^2-x}>\left(0.3\right)^{4x+6}\)。",
            r"底數介於 0 與 1，得 \(x^2-x<4x+6\)，即 \(x^2-5x-6<0\)，\((x-6)(x+1)<0\)。",
            r"所以 \(-1<x<6\)。",
        ]
    else:
        low, high, base = pick([
            (-2, 3, Fraction(1, 2)),
            (-3, 4, Fraction(2, 5)),
            (1, 5, Fraction(3, 5)),
        ])
        answer = f"({low},{high})"
        # decreasing base: exponent inequality reverses.
        # x^2 - (low+high)x + low*high < 0
        sum_r = low + high
        prod_r = low * high
        stem = (
            rf"解不等式 \(\left ( {{ {_plain(base)} }} \right ) ^ {{ x ^ {{ 2 }} }} >"
            rf"\left ( {{ {_plain(base)} }} \right ) ^ {{ {_linear_coefficient(Fraction(sum_r))}x {'+' if -prod_r >= 0 else '-'} {_tex_frac(Fraction(abs(prod_r)))} }}\)。"
        )
        solution = [rf"底數介於 0 與 1，比較指數時不等號反向，解二次不等式得 \({answer}\)。"]
    part = _part("solution", "解", answer, "solution_set", variable="x", answer_format_example="例如：用區間或不等式表示")
    hints = ["先把兩邊化成相同底數。底數介於 0 與 1 時，比較指數要反向，再解所得的二次不等式。"]
    return stem, [part], hints, solution, {"subtask_methods": ["quadratic_exponent_decreasing_base"]}


def _half_life(key, variant, pick):
    if key == "ex7":
        if not variant:
            stem = ORIGINAL[key]
            options = [1500, 3000, 12000, 23000]
            threshold = 22800
            choice = "4"
            solution = [ORIGINAL_SOLUTIONS[key]]
        else:
            half_life, periods, options = pick([
                (4000, 3, [4000, 8000, 12000, 16000]),
                (5000, 5, [10000, 15000, 20000, 25000]),
                (6000, 2, [3000, 6000, 9000, 12000]),
            ])
            threshold = int(domain.strict_decay_threshold(1, 1, half_life, remaining_fraction=Fraction(1, 2 ** periods)))
            distances = [abs(option - threshold) for option in options]
            if distances.count(min(distances)) != 1:
                raise ValueError("closest option is not unique")
            choice = str(distances.index(min(distances)) + 1)
            stem = (
                rf"某古物利用碳 \(14\) 鑑定後，發現該古物的碳 \(14\) 數量少於原來的 \(\frac {{ 1 }} {{ {2 ** periods} }}\)。"
                rf"已知碳 \(14\) 的半衰期約為 \({half_life}\) 年，問：該古物至少為幾年前的古物？選出最接近的選項。"
                + "\n" + " ".join(rf"({i}) {option}年" for i, option in enumerate(options, 1)) + "。"
            )
            solution = [rf"由衰變不等式得經過年數大於 {threshold}，最接近的選項是 ({choice})。"]
        part = _part("choice", "選出最接近的選項", choice, "single_choice",
                     choices=_choices([f"{option}年" for option in options]),
                     input_type="single_choice",
                     equivalent_values=[str(options[int(choice) - 1])], unit="年")
        hints = ["先依半衰期寫出經過一段時間後剩餘的比例，再由嚴格不等式求出時間範圍，最後比較各選項與該範圍邊界的距離。"]
        return stem, [part], hints, solution, {"threshold": f"x>{threshold}", "parameters": {"options": options}}

    if key == "pr8":
        if not variant:
            stem = ORIGINAL[key]
            threshold = 40
            solution = [
                r"設經過 t 天。\(3200\left(\frac12\right)^{t/8}<100\)，即 \(\left(\frac12\right)^{t/8}<\frac1{32}=\left(\frac12\right)^5\)。",
                r"底數介於 0 與 1，所以 \(\frac t8>5\)，\(t>40\)。",
            ]
        else:
            initial, limit, half_life = pick([
                (1600, 100, 6),
                (6400, 100, 5),
                (800, 100, 10),
            ])
            threshold = int(domain.strict_decay_threshold(initial, limit, half_life))
            stem = (
                rf"依據食品管理法規，某物質的安全容許量需低於 \({limit}\) 貝克／公斤。已知某食材中，測出該物質的含量為 "
                rf"\({initial}\) 貝克／公斤，且其半衰期為 \({half_life}\) 天，問：至少要超過幾天其含量才會在安全容許量以內？"
            )
            solution = [rf"含量低於安全容許量的條件是嚴格不等式，得 \(t>{threshold}\)。"]
        answer = f"t>{threshold}"
        part = _part("time", "必須超過的天數", answer, "solution_set", variable="t",
                     strict_boundary=str(threshold), unit="天", answer_format_example="填入必須超過的天數；也可寫嚴格不等式。")
        hints = ["把剩餘含量寫成初始含量乘上以二分之一為底的指數，列出題目要求的嚴格不等式，再比較指數。"]
        return stem, [part], hints, solution, {"threshold": answer}

    if key == "b6":
        if not variant:
            stem = ORIGINAL[key]
            answer = "32"
            solution = [r"\(\frac{12.5}{200}=\frac1{16}=\left(\frac12\right)^4\)，所以經過 4 個半衰期，\(x=8\times4=32\)。"]
        else:
            half_life, periods, initial = pick([
                (6, 3, 160),
                (10, 5, 320),
                (4, 2, 80),
            ])
            remaining = Fraction(initial, 2 ** periods)
            answer = str(int(domain.inverse_half_life_time(initial, remaining, half_life)))
            stem = (
                rf"某放射性元素的半衰期為 \({half_life}\) 天。已知容器中有該元素共{initial}克，經過x天後剩下"
                rf"{_plain(remaining)}克，求x的值。"
            )
            solution = [rf"剩餘量是原來的 \(\frac1{{{2 ** periods}}}\)，經過 {periods} 個半衰期，所以 \(x={answer}\)。"]
        part = _part("x", "x 的值", answer, "scalar", unit="天", answer_format_example="例如：填入天數")
        hints = ["先求剩下的量占原來的比例，再看這個比例相當於經過幾個半衰期。"]
        return stem, [part], hints, solution, {}

    if not variant:
        stem = ORIGINAL[key]
        answer = "24"
        solution = [
            r"經過 120 小時，甲經過 4 個半衰期，剩下原來的 \(\frac1{16}\)。",
            r"甲的質量為乙的兩倍，所以乙剩下原來的 \(\frac1{32}=\left(\frac12\right)^5\)。",
            r"乙經過 5 個半衰期共 120 小時，所以乙的半衰期為 24 小時。",
        ]
    else:
        known, elapsed, ratio = pick([
            (20, 60, 2),
            (12, 60, 4),
            (40, 120, 4),
        ])
        answer = _plain(domain.other_half_life(known, elapsed, ratio))
        stem = (
            rf"鉛製容器中有兩種質量相同的放射性物質甲與乙，且甲的半衰期為 \({known}\) 小時。"
            rf"已知經過 \({elapsed}\) 小時後甲的質量為乙的{ratio}倍，求乙的半衰期。"
        )
        solution = [rf"比較兩者剩餘比例所對應的半衰期個數，乙的半衰期為 {answer} 小時。"]
    part = _part("half_life", "乙的半衰期", answer, "scalar", unit="小時", answer_format_example="例如：填入小時數")
    hints = ["先由甲的半衰期求出經過時間後甲剩下的比例，再利用兩物質的質量比求乙剩下的比例。"]
    return stem, [part], hints, solution, {}


def _growth(key, variant, pick):
    if key == "ex8":
        if not variant:
            stem = ORIGINAL[key]
            principal, rate, years = 1_000_000, Fraction(3, 100), 10
            solution = [ORIGINAL_SOLUTIONS[key]]
        else:
            principal, rate, years = pick([
                (1_000_000, Fraction(4, 100), 8),
                (500_000, Fraction(2, 100), 12),
                (2_000_000, Fraction(5, 100), 6),
            ])
            stem = (
                rf"某銀行推出貸款方案如下：貸款 \({principal // 10000}\) 萬元、年利率為{_plain(rate * 100)}%、每年計息一次，"
                rf"{years}年後期滿一次還清本利和。" + "\n"
                "(1)\t以單利計息，期滿還款時須還多少錢？\n"
                "(2)\t以複利計息，期滿還款時須還多少錢？\n"
                "（四捨五入到整數位）"
            )
            solution = ["單利依本金與各期利息相加；複利依每期本利和再計息，最後四捨五入到整數位。"]
        simple = domain.simple_rounded(principal, rate, years)
        compound = domain.compound_rounded(principal, rate, years)
        parts = [
            _part("simple", "(1) 單利", str(simple), "scalar", unit="money", answer_format_example="例如：填入金額"),
            _part("compound", "(2) 複利", str(compound), "scalar", unit="money", answer_format_example="例如：填入金額"),
        ]
        if variant:
            solution.append(rf"單利本利和為 {simple} 元，複利本利和四捨五入為 {compound} 元。")
        hints = ["單利的利息只按原本金計算；複利則把前期利息併入下一期的本金，並依題目要求四捨五入。"]
        return stem, parts, hints, solution, {"subtask_methods": ["simple_interest", "compound_interest_rounded"]}

    if key == "pr9":
        if not variant:
            stem = ORIGINAL[key]
            principal, rate, years = 1_000_000, Fraction(25, 1000), 6
            solution = [r"單利本利和為 \(1000000(1+0.025\times6)=1150000\)。",
                        r"複利本利和為 \(1000000(1.025)^6\approx1159693\)。",
                        "差額為 9693 元。"]
        else:
            principal, rate, years = pick([
                (1_000_000, Fraction(3, 100), 5),
                (2_000_000, Fraction(2, 100), 4),
                (500_000, Fraction(4, 100), 7),
            ])
            stem = (
                rf"某銀行推出{years}年儲蓄專案如下：一次存 \({principal // 10000}\) 萬元、年利率為{_plain(rate * 100)}%、"
                rf"每年計息一次，{years}年後期滿一次領回本利和。問：{years}年期滿領回本利和時，"
                "複利計息比單利計息多領多少錢？（四捨五入到整數位）"
            )
            solution = []
        difference = domain.interest_difference(principal, rate, years)
        if variant:
            solution.append(rf"複利與單利本利和的差四捨五入後為 {difference} 元。")
        part = _part("difference", "多領的金額", str(difference), "scalar", unit="money",
                     answer_format_example="例如：填入金額")
        hints = ["分別寫出複利與單利的本利和，再相減，並依題目要求處理四捨五入。"]
        return stem, [part], hints, solution, {}

    if key == "b7":
        if not variant:
            stem = ORIGINAL[key]
            principal, rate, years = 100_000, Fraction(35, 1000), 18
            solution = []
        else:
            principal, rate, years = pick([
                (200_000, Fraction(3, 100), 10),
                (100_000, Fraction(4, 100), 12),
                (300_000, Fraction(25, 1000), 8),
            ])
            stem = (
                rf"某儲蓄專案如下：存入 \({principal // 10000}\) 萬元、年利率為{_plain(rate * 100)}%、以複利計息且每年計息一次，"
                rf"{years}年後期滿一次領回本利和。問：期滿時可領回多少錢？（四捨五入到整數位）"
            )
            solution = []
        amount = domain.compound_rounded(principal, rate, years)
        solution.append(rf"本利和為 \({principal}\left(1+{_plain(rate)}\right)^{{{years}}}\)，四捨五入到整數位為 {amount} 元。")
        part = _part("amount", "可領回的金額", str(amount), "scalar", unit="money", answer_format_example="例如：填入金額")
        hints = ["以本金乘上每年成長倍數的期數次方，再四捨五入到整數位。"]
        return stem, [part], hints, solution, {}

    if not variant:
        stem = ORIGINAL[key]
        answer = "sqrt(2)"
        solution = [r"每兩年變為原來的兩倍，所以 \(a^2=2\)。又 \(a>0\)，因此 \(a=\sqrt2\)。"]
    else:
        multiplier, period, answer = pick([
            (3, 2, "sqrt(3)"),
            (2, 3, "root3{2}"),
            (5, 2, "sqrt(5)"),
        ])
        stem = (
            rf"某數量每{period}年增加為原來的{multiplier}倍。已知經過t年後，該數量為原來的 \(a ^ {{ t }}\) 倍，求a的值。"
        )
        solution = [rf"由 \(a^{{{period}}}={multiplier}\) 且 \(a>0\)，得 \(a={answer}\)。"]
    part = _part("a", "a 的值", answer, "scalar", answer_format_example="例如：用根式表示")
    hints = ["把題目所述期間的倍數寫成 a 的該期間次方，再取符合正數條件的根。"]
    return stem, [part], hints, solution, {}


def _true_false(key, variant, pick):
    number = int(key[-1])
    if not variant:
        claims = {
            1: (ORIGINAL[key], "○"),
            2: (ORIGINAL[key], "×"),
            3: (ORIGINAL[key], "×"),
            4: (ORIGINAL[key], "○"),
            5: (ORIGINAL[key], "×"),
        }
        stem, answer = claims[number]
    else:
        variants = {
            1: [
                (r"指數函數 \(y=4 ^ { x }\) 的圖形過點 \(\left ( { 0,\ 1 } \right )\)。", "○"),
                (r"指數函數 \(y=6 ^ { x }\) 的圖形過點 \(\left ( { 0,\ 0 } \right )\)。", "×"),
                (r"指數函數 \(y=\left ( { \frac { 1 } { 4 } } \right ) ^ { x }\) 的圖形過點 \(\left ( { 1,\ 1 } \right )\)。", "×"),
            ],
            2: [
                (r"若點 \(\left ( { -20,\ k } \right )\) 在 \(y=3 ^ { x }\) 的圖形上，則 \(k>0\)。", "○"),
                (r"若點 \(\left ( { -5,\ k } \right )\) 在 \(y=\left ( { \frac { 1 } { 2 } } \right ) ^ { x }\) 的圖形上，則 \(k<0\)。", "×"),
                (r"指數函數的圖形有一部分在 x 軸下方。", "×"),
            ],
            3: [
                (r"指數函數 \(y=\left ( { 0.5 } \right ) ^ { x }\) 的圖形與 \(y=8\) 相交。", "○"),
                (r"指數函數 \(y=2 ^ { x }\) 的圖形與 \(y=-3\) 不相交。", "○"),
                (r"指數函數 \(y=\left ( { 0.8 } \right ) ^ { x }\) 的圖形與 \(y=50\) 不相交。", "×"),
            ],
            4: [
                (r"指數函數 \(y=3 ^ { x }\) 與 \(y=\left ( { \frac { 1 } { 3 } } \right ) ^ { x }\) 的圖形都是凹口向下。", "×"),
                (r"指數函數 \(y=\left ( { \frac { 1 } { 2 } } \right ) ^ { x }\) 的圖形是凹口向上。", "○"),
                (r"指數函數 \(y=4 ^ { x }\) 的圖形是凹口向下。", "×"),
            ],
            5: [
                (r"\(5 ^ { 0.3 }>5 ^ { 0.6 }\)。", "×"),
                (r"\(\left ( { 0.5 } \right ) ^ { 2 }>\left ( { 0.5 } \right ) ^ { 3 }\)。", "○"),
                (r"\(2 ^ { 1.5 }<2 ^ { 1.2 }\)。", "×"),
            ],
        }
        claim, answer = pick(variants[number])
        stem = "下列敘述對的打「○」，錯的打「╳」。\n" + claim
    hints = {
        1: "先看指數為 0 時，指數函數的值是多少。",
        2: "先回想指數函數的值域，再判斷圖形上點的縱坐標符號。",
        3: "先確認指數函數可以取到哪些正值，再判斷它與題目中的水平線是否相交。",
        4: "觀察指數函數圖形的彎曲方向。",
        5: "先判斷底數使指數函數遞增或遞減，再比較兩個指數。",
    }[number]
    solution = [f"此敘述為{'正確' if answer == '○' else '錯誤'}。"]
    return stem, [_tf_part(answer)], [hints], solution, {}


def build(key, seed, *, reviewed_source=None, figure_loader=None):
    if key not in ORDER or type(seed) is not int or seed < 0:
        raise ValueError("invalid U05 local source label or seed")
    effective_seed = 0 if key in FIXED else seed
    stem, spec, hints, solution, extra = _content(key, effective_seed)
    if reviewed_source is not None:
        if reviewed_source.get("local_key") != key or reviewed_source.get("skill_id") != OWNERS[key]:
            raise ValueError("reviewed U05 source does not match the candidate label")
        if effective_seed == 0:
            stem = reviewed_source["problem_text"]
    parts = [part for part, _ in spec]
    answer = {part["key"]: value for part, value in spec}
    manual = key in DRAWINGS
    payload = {
        "candidate_source_key": key,
        "source_label": LABELS[key],
        "source_order": ORDER.index(key) + 1,
        "skill_id": OWNERS[key],
        "operation": OPERATIONS[key],
        "stage": STAGES[key],
        "seed": seed,
        "question_text": re.sub(r"\\([tn])(?![A-Za-z])", lambda m: " " if m.group(1) == "t" else "\n",
                                stem.replace("\t", " ")),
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
    }
    payload.update({name: value for name, value in extra.items() if name in {"subtask_methods", "parameters", "threshold"}})

    if manual:
        base = DRAWING_BASES[key]
        payload.update(
            grading_mode="manual_reference",
            auto_graded=False,
            counts_toward_mastery=False,
            mastery_numerator=False,
            mastery_denominator=False,
            answer={"drawing": ""},
            drawing_canvas={
                "kind": "blank_axes",
                "optional": True,
                "show_curve": False,
                "x_axis": True,
                "y_axis": True,
            },
            reference_action={
                "available": True,
                "reveals_solution_curve": True,
                "curve": {
                    "function": f"y=({_plain(base)})^x",
                    "base": _plain(base),
                    "sample_points": _drawing_points(base),
                },
            },
        )
        payload["answer_contract"]["graded"] = False

    if key in FIGURED:
        if reviewed_source is None or not callable(figure_loader):
            raise ValueError("reviewed U05 figure and loader are required")
        digest = reviewed_source.get("figure_sha256", "")
        if digest != FIGURE_HASHES[key]:
            raise ValueError("reviewed U05 figure hash does not match the official source")
        raw = figure_loader(key, digest)
        if not isinstance(raw, bytes) or not raw.startswith(b"\x89PNG\r\n\x1a\n") or sha256(raw).hexdigest() != digest:
            raise ValueError("reviewed U05 figure bytes changed")
        payload.update(
            image_base64="data:image/png;base64," + b64encode(raw).decode("ascii"),
            figure_sha256=digest,
            figure_placement="stem",
            generator_mode="original_fallback",
        )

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
        if example and isinstance(expected, str) and expected and expected in example:
            raise ValueError("answer format example discloses the answer")
    return payload


def reference_view(payload):
    """Content shown only after the learner requests the reference."""
    view = {"reference_solution": list(payload.get("reference_solution", []))}
    if payload.get("grading_mode") == "manual_reference":
        view["solution_curve"] = payload["reference_action"]["curve"]
    return view


def apply_student_fields(question, key):
    parts = question["answer_contract"]["parts"]
    first = parts[0]
    if len(parts) == 1 and first["checker"] in {"single_choice", "multi_choice", "true_false"}:
        question["answer_contract"].update(
            answer_type="multi_choice" if first["checker"] == "multi_choice" else "single_choice",
            choices=first.get("choices", []),
        )
        question["choices"] = first.get("choices", [])
    if key == "b1":
        question["answer_contract"]["answer_type"] = "ordered_matching"
        question["answer_contract"]["order_matters"] = True
    if "image_base64" in question:
        question["visual_spec"] = {
            "kind": "image",
            "placement": question["figure_placement"],
            "usage": "question_figure",
        }
    if (key not in DRAWINGS and key != "b1" and (len(parts) != 1
            or first["checker"] not in {"single_choice", "multi_choice", "true_false"})):
        question["answer_contract"]["answer_type"] = "multi_part"
    if key in DRAWINGS:
        question["answer_contract"]["answer_type"] = "manual_drawing"
        question["requires_handwriting"] = True
    return question
