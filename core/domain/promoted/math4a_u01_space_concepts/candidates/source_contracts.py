"""Source-bound questions for Math4A unit 1.

Seed 0 always returns the reviewed textbook question and its reviewed figure.
Other seeds vary measurements only where a matching figure can be drawn.
Questions whose figure or choices cannot be changed safely keep the original.
"""
from __future__ import annotations

from base64 import b64encode
from math import acos, degrees, isqrt, sqrt
import random

import sympy as sp

from . import figures
from .figures import RED

ORDER = [
    "ex1", "pr1", "ex2", "pr2", "ex3", "pr3", "ex4", "pr4", "ex5", "pr5", "ex6", "pr6", "pr7",
    "tf1", "tf2", "tf3", "tf4", "tf5", "q1", "q2", "q3", "q4", "q5", "q6", "q7", "q8", "q9",
]
WORKSHEET = ORDER[13:]

# These keep the reviewed wording and reviewed PNG for every seed.
FIXED_ORIGINAL = frozenset({
    "ex1", "pr1", "ex4", "pr4", "pr7",
    "tf1", "tf2", "tf3", "tf4", "tf5",
    "q1", "q4", "q9", "ex6",
})

HINTS = {
    "ex1": ["先看兩直線是否相交。", "再看兩直線是否平行。", "既不相交也不平行，而且不在同一平面上，就是歪斜。"],
    "pr1": ["先找與直線AD有共同端點的直線。", "底面正方形的對邊互相平行。", "檢查剩下的側稜與AD是否共面。"],
    "ex2": ["直線垂直平面時，它垂直平面上通過垂足的每一條直線。", "先在底面用畢氏定理求平面上的線段。", "再用垂直關係形成的直角三角形求空間線段。"],
    "pr2": ["直線AB垂直於它所在側面以外、通過B的兩條相交直線嗎？", "直線BD在與AB垂直的平面上。", "先求BD，再求空間對角線DA。"],
    "ex3": ["AH垂直底面，所以它垂直底面上通過H的線段。", "正三角形的外心與重心重合。", "重心把中線分成2比1，再用畢氏定理求高。"],
    "pr3": ["H是正方形底面的中心。", "底面對角線的一半是EH在底面上的投影距離。", "在直角三角形EHA中用畢氏定理。"],
    "ex4": ["二面角要用垂直於交線的兩條射線來量。", "PQ與PR都垂直於交線PA。", "在三角形QPR中使用餘弦定理，再四捨五入到整數度。"],
    "pr4": ["二面角的稜是AB。", "找從稜上同一點出發、分別在兩面上且垂直於AB的線段。", "正三角形的中線垂直於底邊。"],
    "ex5": ["AB垂直平面，BC垂直L。", "三垂線定理說明AC也垂直L。", "在直角三角形ACD中使用畢氏定理。"],
    "pr5": ["先由三垂線定理確認AC垂直L。", "由AD與DC求AC。", "AB垂直平面，因此AB垂直BC，再求AB。"],
    "ex6": ["從O向直線AB作垂線，垂足為H。", "三垂線定理使PH垂直AB。", "最近距離就是PH，可用兩個直角三角形求出。"],
    "pr6": ["直徑所對的圓周角是直角。", "先求AC。", "救生員到泳客路徑的最近距離，可用AP與A到BC的距離。"],
    "pr7": ["先依箭頭判斷前方。", "分別從前方、右方與上方觀察方塊。", "在三個空白方格中畫出看到的輪廓與可見邊。"],
    "tf1": ["想想平行於同一直線的兩條直線。", "它們的方向相同。", "判斷敘述是否對所有情形成立。"],
    "tf2": ["回顧歪斜線的定義。", "歪斜線不在同一個平面上。", "不在同一平面的兩直線不會相交或平行。"],
    "tf3": ["垂直同一平面的直線方向都與平面的法線相同。", "方向相同的直線互相平行。", "判斷敘述是否成立。"],
    "tf4": ["過平面外一點，可以作一個與該平面平行的平面。", "這個平行平面上通過該點的直線都與原平面平行。", "判斷這樣的直線是否只有一條。"],
    "tf5": ["兩條平行直線不相交。", "它們有相同方向，並且可以放在同一個平面。", "判斷這個平面是否唯一。"],
    "q1": ["與AC相交的邊不是歪斜。", "與AC平行的邊不是歪斜。", "列出其餘既不相交也不平行的邊，注意邊的名稱可以反向書寫。"],
    "q2": ["AB垂直於底面。", "所以AB垂直BC。", "在直角三角形ABC中使用畢氏定理。"],
    "q3": ["側稜相等，所以H是底面正三角形的外心。", "正三角形外心到頂點的距離可由邊長求出。", "在直角三角形AHB中求高。"],
    "q4": ["二面角的稜是BC。", "M是BC中點，找出垂直於BC的線段。", "利用直角三角形AMO的邊長求角度。"],
    "q5": ["AB垂直平面，所以AB垂直BC。", "先求AC。", "AC垂直L，再由AD求CD。"],
    "q6": ["EFGH是正方形。", "AF與FG互相垂直。", "由AG與AF求FG的平方，也就是正方形面積。"],
    "q7": ["M是底面對角線BC的中點。", "先求C到M的距離。", "A在C的正上方，再用畢氏定理求AM。"],
    "q8": ["先求O到直線L的距離。", "CO垂直平面OAB，所以CO垂直於O到L的垂線。", "再用畢氏定理求C到L的最短距離。"],
    "q9": ["三片矩形互相垂直，交點在各矩形中心。", "用空間中的直角關係求三角形三邊。", "由三邊求三角形面積，不需要使用向量。"],
}


def radical(value):
    value = sp.nsimplify(value)
    root = sp.sqrt(value)
    return sp.latex(sp.simplify(root))


def _part(key, label, checker, answer, example, **extra):
    return {
        "key": key,
        "label": label,
        "checker": checker,
        "answer": answer,
        "answer_format_example": example,
        "scored": True,
        "input_type": "single_choice" if checker in {"true_false", "single_choice", "yes_no", "multi_choice"} else "math",
        **extra,
    }


def _rng(seed):
    return random.Random(f"math4a-u01:{seed}")


def _pick(seed, key, choices):
    return _rng(f"{seed}:{key}").choice(choices)


def _png_url(raw):
    return "data:image/png;base64," + b64encode(raw).decode("ascii")


def _cuboid_variant(kind):
    if kind == "ex2":
        labels = {"A": "A", "B": "B", "C": "C", "D": "D", "E": "E", "F": "F", "G": "G", "H": "H"}
        # Source labels: A and B on the right vertical edge, C lower right, E lower left.
        labels = {"F": "A", "G": "B", "C": "C", "D": "E", "A": "", "B": "", "E": "", "H": ""}
        return figures.cuboid(labels, segments=[("D", "C", RED), ("G", "C", RED)])
    labels = {"F": "A", "G": "B", "C": "C", "D": "D", "H": "E", "A": "", "B": "", "E": ""}
    return figures.cuboid(labels, segments=[("F", "D", RED), ("G", "D", RED)])


def _original_answers():
    return {
        "ex1": {"choice": ["3", "4"]},
        "pr1": {"choice": ["3", "4"]},
        "ex2": {"p1": "是", "p2": "是", "p3": "13"},
        "pr2": {"p1": "是", "p2": "是", "p3": "7"},
        "ex3": {"p3": r"2\sqrt{6}"},
        "pr3": {"length": r"\sqrt{2}"},
        "ex4": {"p2": "121"},
        "pr4": {"choice": "3"},
        "ex5": {"length": "5"},
        "pr5": {"length": r"\sqrt{2}"},
        "ex6": {"p1": "3", "p2": "13"},
        "pr6": {"p1": "24", "p2": "25"},
        "tf1": {"tf": "○"}, "tf2": {"tf": "○"}, "tf3": {"tf": "○"},
        "tf4": {"tf": "×"}, "tf5": {"tf": "○"},
        "q1": {"edges": ["BF", "DH", "EF", "FG", "GH", "HE"]},
        "q2": {"length": r"\sqrt{7}"},
        "q3": {"length": r"\sqrt{13}"},
        "q4": {"p1": "2", "p2": "30"},
        "q5": {"length": r"\sqrt{2}"},
        "q6": {"area": "13"},
        "q7": {"length": r"\sqrt{6}"},
        "q8": {"length": r"\sqrt{34}"},
        "q9": {"area": r"\sqrt{5}"},
        "pr7": {},
    }


def _parts_for(key, answer):
    yes_no = [{"label": "是", "text": "是"}, {"label": "否", "text": "否"}]
    if key in {"ex1", "pr1"}:
        return [_part("choice", "選項", "multi_choice", answer["choice"], "例如：(1)(2)",
                      choices=[{"label": str(i), "text": f"({i})"} for i in range(1, 5)])]
    if key in {"ex2", "pr2"}:
        return [
            _part("p1", "(1)", "yes_no", answer["p1"], "是或否", choices=yes_no),
            _part("p2", "(2)", "yes_no", answer["p2"], "是或否", choices=yes_no),
            _part("p3", "(3)", "number", answer["p3"], "請輸入數值"),
        ]
    if key == "ex3":
        return [_part("p3", "(3)", "radical", answer["p3"], r"請輸入含根號的式子，例如 \sqrt{3}")]
    if key == "ex4":
        return [_part("p2", "(2)", "degree", answer["p2"], "請輸入整數度數")]
    if key == "pr4":
        return [_part("choice", "選項", "single_choice", answer["choice"], "請選擇一個選項",
                      choices=[{"label": str(i), "text": f"({i})"} for i in range(1, 6)])]
    if key == "ex6":
        return [
            _part("p1", "(1)", "single_choice", answer["p1"], "請選擇一個選項",
                  choices=[{"label": str(i), "text": mark} for i, mark in enumerate("①②③④", 1)]),
            _part("p2", "(2)", "number", answer["p2"], "請輸入數值"),
        ]
    if key == "pr6":
        return [
            _part("p1", "(1)", "number", answer["p1"], "請輸入數值"),
            _part("p2", "(2)", "number", answer["p2"], "請輸入數值"),
        ]
    if key.startswith("tf"):
        return [_part("tf", "判斷", "true_false", answer["tf"], "○或×",
                      choices=[{"label": "○", "text": "○"}, {"label": "×", "text": "×"}])]
    if key == "q1":
        return [_part("edges", "邊", "segment_set", answer["edges"], "例如：{AB,CD}")]
    if key == "q4":
        return [
            _part("p1", "(1)", "single_choice", answer["p1"], "請選擇一個選項",
                  choices=[{"label": str(i), "text": mark} for i, mark in enumerate("①②③④"[:3], 1)]),
            _part("p2", "(2)", "degree", answer["p2"], "請輸入度數"),
        ]
    if key in {"q6", "q9"}:
        checker = "number" if key == "q6" else "radical"
        return [_part("area", "面積", checker, answer["area"], "請輸入面積")]
    if key == "pr7":
        return []
    checker = "number" if str(answer["length"]).isdigit() else "radical"
    return [_part("length", "長度", checker, answer["length"], "請輸入長度")]


def _variant(key, seed, original_text):
    """Return (text, answer, parameters, png or None)."""
    if key in {"ex2", "pr2"}:
        pb, bc, ce = _pick(seed, key, [(5, 12, 84), (8, 6, 24), (9, 12, 20), (12, 16, 21), (7, 24, 60), (20, 21, 12)])
        if key == "ex2":
            ep = radical(pb * pb + bc * bc + ce * ce)
            text = (
                f"右圖是一個長方體，P點為 \\({{\\overline{{ AB }}}}\\) 上一點，\n"
                f"且 \\({{\\overline{{ PB }} }} ={pb},\\ {{\\overline{{ BC }} }} ={bc},\\ {{\\overline{{ CE }} }} ={ce}\\)。\n"
                "(1)試問直線CE與平面ABC是否垂直？\n(2)試問直線CE與直線CP是否垂直？\n"
                "(3)求 \\({\\overline{ EP }}\\) 的長。"
            )
            return text, {"p1": "是", "p2": "是", "p3": str(ep)}, {"pb": pb, "bc": bc, "ce": ce}, _cuboid_variant("ex2")
        ab, bc, cd = pb, bc, ce
        da = radical(bc * bc + cd * cd + ab * ab)
        text = (
            f"右圖是一個長方體，且 \\({{\\overline{{ AB }} }} ={ab},\\ {{\\overline{{ BC }} }} ={bc},\\ {{\\overline{{ CD }} }} ={cd}\\)。\n"
            "(1)試問直線AB與平面BCE是否垂直？\n(2)試問直線AB與直線BD是否垂直？\n"
            "(3)求 \\({\\overline{ DA }}\\) 的長。"
        )
        return text, {"p1": "是", "p2": "是", "p3": str(da)}, {"ab": ab, "bc": bc, "cd": cd}, _cuboid_variant("pr2")
    if key == "ex3":
        side = _pick(seed, key, [3, 9, 12, 15, 18])
        height = sp.simplify(side * sp.sqrt(6) / 3)
        text = (
            f"右圖是邊長為 \\({side}\\) 的正四面體，H為頂點A在底面BCD的投影點。\n"
            "(1)說明H為△BCD的外心。\n(2)說明H為△BCD的重心。\n"
            "(3)求正四面體的高 \\({\\overline{ AH }}\\)。\n"
            "第 (1)、(2) 小題請在手寫區寫出說明，不自動評分；本題只評分第 (3) 小題。"
        )
        return text, {"p3": sp.latex(height)}, {"side": side}, figures.tetrahedron()
    if key == "pr3":
        side = _pick(seed, key, [4, 6, 8, 10])
        height = sp.simplify(side / sp.sqrt(2))
        text = (
            "右圖是底面為正方形，四個側面均為正三角形的四角錐，H為頂點E在底面ABCD的投影點。"
            f"已知各邊長皆為{side}，求四角錐的高 \\({{\\overline{{ EH }}}}\\)。"
        )
        return text, {"length": sp.latex(height)}, {"side": side}, figures.square_pyramid()
    if key in {"ex5", "pr5", "q5"}:
        figure = figures.three_perpendiculars()
        if key == "ex5":
            ac, dc = _pick(seed, key, [(6, 8), (5, 12), (8, 15), (9, 12), (12, 16), (7, 24)])
            text = (
                "如右圖，直線AB垂直平面E於B點，L是平面E上一條直線，D是L上一點，直線BC垂直L於C點。"
                f"已知 \\({{\\overline{{ AC }} }} ={ac},\\ {{\\overline{{ DC }} }} ={dc}\\)，求 \\({{\\overline{{ AD }}}}\\) 的長度。"
            )
            return text, {"length": radical(ac * ac + dc * dc)}, {"ac": ac, "dc": dc}, figure
        if key == "pr5":
            ad, bc, dc = _pick(seed, key, [(3, 1, 2), (5, 2, 2), (6, 2, 4), (4, 1, 1), (7, 3, 3)])
            value = ad * ad - dc * dc - bc * bc
            text = (
                "如右圖，直線AB垂直平面E於B點，L是平面E上一條直線，D是L上一點，直線BC垂直L於C點。"
                f"已知 \\({{\\overline{{ AD }} }} ={ad},\\ {{\\overline{{ BC }} }} = {bc},\\ {{\\overline{{ DC }} }} ={dc}\\)，"
                "求 \\({\\overline{ AB }}\\) 的長度。"
            )
            return text, {"length": radical(value)}, {"ad": ad, "bc": bc, "dc": dc}, figure
        ad, ab, bc = _pick(seed, key, [(3, 1, 2), (4, 2, 2), (5, 1, 2), (5, 3, 2), (6, 2, 4)])
        value = ad * ad - ab * ab - bc * bc
        text = (
            "如右圖，直線AB垂直平面E於B點，L是平面E上一條直線，D是L上一點，直線BC垂直L於C點。"
            f"已知 \\({{\\overline{{ AD }} }} ={ad},\\ {{\\overline{{ AB }} }} = {ab},\\ {{\\overline{{ BC }} }} ={bc}\\)，"
            "求 \\({\\overline{ CD }}\\) 的長度。"
        )
        return text, {"length": radical(value)}, {"ad": ad, "ab": ab, "bc": bc}, figure
    if key == "ex6":
        op, oa, ob, distance = _pick(seed, key, [
            (8, 12, 16, 4), (9, 20, 15, 12), (12, 9, 12, 4), (7, 24, 32, 5), (15, 16, 12, 3),
        ])
        # Foot distance is checked below from the area relation.
        ab = sqrt(oa * oa + ob * ob)
        oh = oa * ob / ab
        nearest = sqrt(oh * oh + op * op)
        text = (
            "如右圖，兩牆面與地板均互相垂直，在牆角有一隻蜘蛛停在P點，注視著從A點沿著直線爬到B點的蟑螂。"
            f"已知 \\({{\\overline{{ OP }} }} ={op},\\ {{\\overline{{ OA }} }} ={oa},\\ {{\\overline{{ OB }} }} ={ob}\\)，"
            "關於整個注視的過程，回答下列問題。\n"
            "(1)當蟑螂爬到哪一個位置時，蜘蛛與蟑螂的距離最近？（單選）\n"
            "① A點　②\\({\\overline{ AB }}\\) 的中點\n"
            "③ O在直線AB上的投影點　④ B點。\n"
            "(2)求蜘蛛與蟑螂的最近距離。"
        )
        answer = str(int(round(nearest))) if abs(nearest - round(nearest)) < 1e-9 else radical(sp.nsimplify(nearest ** 2))
        return text, {"p1": "3", "p2": answer}, {"op": op, "oa": oa, "ob": ob}, figures.wall_corner(op, oa, ob)
    if key == "pr6":
        diameter, height, chord = _pick(seed, key, [(25, 9, 15), (26, 5, 10), (20, 5, 16), (17, 3, 8), (29, 12, 20)])
        ac_squared = diameter * diameter - chord * chord
        ac = radical(ac_squared)
        nearest = radical(ac_squared + height * height)
        text = (
            "右圖是半圓形的游泳池，高腳椅直立在A點，救生員坐在高腳椅上，注視著從B點沿著直線游到C點的泳客。"
            f"已知游泳池的直徑 \\({{\\overline{{ AB }} }} ={diameter}\\)，救生員離地 \\({{\\overline{{ AP }} }} ={height}\\)，"
            f"泳客游泳的距離 \\({{\\overline{{ BC }} }} ={chord}\\)。\n"
            "(1)\t求 \\({\\overline{ AC }}\\) 的長度。\n"
            "(2)\t請問在整個注視的過程中，救生員與泳客的最近距離為何？"
        )
        return text, {"p1": str(ac), "p2": nearest}, {"diameter": diameter, "height": height, "chord": chord}, figures.semicircle(diameter, height, chord)
    if key == "q2":
        ab, ac = _pick(seed, key, [(2, 3), (4, 5), (3, 5), (5, 6), (4, 6), (2, 5)])
        text = f"右圖是一個長方體。已知 \\({{\\overline{{ AB }} }} ={ab},\\ {{\\overline{{ AC }} }} ={ac}\\)，求 \\({{\\overline{{ BC }}}}\\) 的長度。"
        return text, {"length": radical(ac * ac - ab * ab)}, {"ab": ab, "ac": ac}, None
    if key == "q3":
        base, lateral = _pick(seed, key, [(3, 4), (6, 7), (9, 6), (6, 4), (12, 8)])
        value = sp.nsimplify(lateral ** 2 - sp.Rational(base ** 2, 3))
        text = (
            "右圖是一個四面體，H為頂點A在底面BCD的投影點。已知底面BCD是邊長為 "
            f"\\({base}\\) 的正三角形，且 \\({{\\overline{{ AB }} }} = {{\\overline{{ AC }} }} = {{\\overline{{ AD }} }} ={lateral}\\)。"
            "求 \\({\\overline{ AH }}\\) 的長度。"
        )
        return text, {"length": radical(value)}, {"base": base, "lateral": lateral}, figures.tetrahedron()
    if key == "q4":
        oa, side, angle = _pick(seed, key, [(1, 2 * 3,  "x"), (3, 6, "x"), (2, 4, "x")])
        om = sp.sqrt(3) * side / 2
        degrees_value = sp.deg(sp.atan(sp.Rational(oa, 1) / om))
        degrees_value = sp.simplify(degrees_value)
        text = (
            f"右圖是一個四面體，M為 \\({{\\overline{{ BC }}}}\\) 中點，\\({{\\overline{{ AO }}}}\\) 垂直平面OBC，"
            f"且 \\({{\\overline{{ OA }} }} ={oa},\\ {{\\overline{{ OB }} }} = {{\\overline{{ OC }} }} = {{\\overline{{ BC }} }} ={side}\\)。"
            "設側面ABC與底面OBC所形成的二面角為 \\(\\theta\\)。\n"
            "(1)\t下列何者與 \\(\\theta\\) 相等？\n①\\(\\angle ABO\\) ②\\(\\angle AMO\\) ③\\(\\angle ACO\\)。\n"
            "(2)\t求 \\(\\theta\\) 的度數。"
        )
        return text, {"p1": "2", "p2": sp.latex(degrees_value)}, {"oa": oa, "side": side}, figures.dihedral()
    if key == "q6":
        af, ag = _pick(seed, key, [(5, 7), (8, 10), (4, 5), (9, 11), (7, 9)])
        text = (
            "右圖是一個長方體，EFGH是一個正方形。\n"
            f"已知 \\({{\\overline{{ AF }} }} ={af},\\ {{\\overline{{ AG }} }} ={ag}\\)，求正方形EFGH的面積。"
        )
        return text, {"area": str(ag * ag - af * af)}, {"af": af, "ag": ag}, None
    if key == "q7":
        side = _pick(seed, key, [4, 6, 8])
        value = sp.nsimplify(side ** 2 + (side * sp.sqrt(2) / 2) ** 2)
        text = (
            "右圖是一個正立方體，且M為 \\({\\overline{ BC }}\\) 的中點。\n"
            f"已知正立方體的邊長為{side}，求 \\({{\\overline{{ AM }}}}\\) 的長度。"
        )
        return text, {"length": radical(value)}, {"side": side}, None
    if key == "q8":
        oa, ab, oc = _pick(seed, key, [(5, 6, 5), (10, 12, 8), (13, 10, 5), (5, 8, 12), (10, 16, 3)])
        om2 = oa * oa - (ab / 2) ** 2
        value = sp.nsimplify(oc * oc + om2)
        text = (
            "如右圖，\\(A,\\ B\\) 為直線L上兩點，O為L外一點，直線CO垂直平面OAB於O點。"
            f"已知 \\({{\\overline{{ OA }} }} = {{\\overline{{ OB }} }} = {oa},\\ {{\\overline{{ OC }} }} ={oc},\\)"
            f"\\({{\\overline{{ AB }} }} ={ab}\\)，求C點到直線L的最短距離。"
        )
        return text, {"length": radical(value)}, {"oa": oa, "ab": ab, "oc": oc}, figures.point_to_line()
    raise ValueError(f"no variant for {key}")


def build(key, seed, *, reviewed_source, figure_loader):
    if key not in ORDER:
        raise ValueError("unknown Math4A unit 1 source")
    seed = 0 if seed is None else int(seed)
    # Every third seed returns the reviewed original, so the textbook question
    # remains reachable when the student page chooses a nonzero seed.
    original = seed == 0 or key in FIXED_ORIGINAL or seed % 3 == 0
    answer = _original_answers()[key]
    text = reviewed_source["problem_text"]
    parameters = {"original": True}
    generated = None
    if not original:
        text, answer, parameters, generated = _variant(key, seed, text)
        parameters = {**parameters, "original": False}
    if key == "ex3" and original:
        text += "\n第 (1)、(2) 小題請在手寫區寫出說明，不自動評分；本題只評分第 (3) 小題。"
    if key == "ex4":
        text += "\n第 (1) 小題請在手寫區寫出說明，不自動評分；本題只評分第 (2) 小題。"
    if key == "pr7":
        text += "\n本題為徒手作圖，請在手寫區的空白方格作答；作圖不自動評分。"

    parts = _parts_for(key, answer)
    media = []
    # Variants change only measurements that the reviewed figure does not print,
    # and they keep that reviewed figure so labels and topology stay identical.
    for index, image in enumerate(reviewed_source["images"], 1):
        raw = figure_loader(image["file"], image["sha256"])
        media.append({"url": _png_url(raw), "alt": f"教材原圖 {index}", "origin": "reviewed_source",
                      "sha256": image["sha256"]})
    if not original and reviewed_source["images"] and not media:
        raise ValueError("variant figure missing")

    display = "；".join(
        "{" + ",".join(part["answer"]) + "}" if isinstance(part["answer"], list) else str(part["answer"])
        for part in parts
    )
    if key == "pr7":
        display = "徒手作圖，不自動評分"
    contract = {
        "answer_type": "multi_part" if len(parts) != 1 or key not in FIXED_ORIGINAL else "short_answer",
        "parts": parts,
        "checker": "math4a_u01_source_contract",
        "checker_key": "math4a_u01_source_contract",
    }
    if len(parts) == 1 and parts[0]["checker"] in {"true_false", "single_choice", "multi_choice"}:
        contract["answer_type"] = "multi_choice" if parts[0]["checker"] == "multi_choice" else "single_choice"
        contract["choices"] = parts[0]["choices"]
    if key == "pr7":
        contract["answer_type"] = "drawing"
    question = {
        "candidate_source_key": key,
        "source_label": reviewed_source["source_label"],
        "skill_id": reviewed_source["skill_id"],
        "question_text": text,
        "answer": answer,
        "display_answer": display,
        "answer_contract": contract,
        "answer_type": contract["answer_type"],
        "presentation_mode": contract["answer_type"],
        "parameters": parameters,
        "fixed_original": original,
        "tutor_hints": list(HINTS[key]),
        "handwriting_hints": list(HINTS[key]),
        "graded": key != "pr7",
        "auto_graded": key != "pr7",
        "records_skill_mastery": reviewed_source["source_order"] < 14 and key != "pr7",
        "figure_media": media,
        "reference_parts": (
            ["(1) 說明H為△BCD的外心。", "(2) 說明H為△BCD的重心。"] if key == "ex3"
            else ["(1) 說明∠QPR=θ。"] if key == "ex4" else []
        ),
    }
    if key == "pr7":
        question.update(check_mode="ungraded_self_study", answer_input_type="handwriting")
    if contract.get("choices"):
        question["choices"] = contract["choices"]
    if media:
        question["image_base64"] = media[0]["url"]
        question["visual_spec"] = {
            "kind": "image" if len(media) == 1 else "multi_image",
            "usage": "practice_scratchpad_background",
            "placement": "stem_with_handwriting",
            "handwriting_allowed": True,
            "count": len(media),
        }
    return question
