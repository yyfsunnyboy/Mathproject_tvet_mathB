# -*- coding: utf-8 -*-
"""Candidate generators for junior high Math 3-down, 2-2 probability.

Public API
----------
build(*, seed, domain_operation, constraints=None) -> dict
    Deterministic dict with exactly the keys ``domain_operation``, ``answer``
    and ``givens`` (``{"seed", "source_anchor_id"}``).  ``constraints`` is
    reserved: only ``None`` or an empty dict is accepted.
validate(built, constraints=None) -> bool
    True only if ``built`` is identical to a fresh rebuild from its own seed and
    operation.  Any tampering (answer, givens, extra keys, types) gives False.
adapt(built) -> dict
    Payload for the runtime (question, answer contract, figures, solution).
generate(order, seed) -> dict
    ``order`` is 1..27; returns ``adapt(build(...))``.
params(domain_operation, seed) -> dict
    The abstract instance data (what was drawn); used by independent tests.

All probabilities are exact ``fractions.Fraction`` values, serialised as
strings such as ``"1/6"``, ``"0"`` or ``"1"``.  Every ordered outcome is
written explicitly.  All wording, numbers and SVG figures are original.
"""
from __future__ import annotations

import copy
import json
import math
import random
from fractions import Fraction
from xml.sax.saxutils import escape

_raw_domain_key = "junior_kangxuan_3down_22_probability"
_U = "jh_數學3下_UnderstandingProbability"
_T = "jh_數學3下_TreeDiagram"
_A = "junior_high_math_jh_3_down_2-2_"
_N, _YN, _ABC = "number", "yes_no", "A_B_C"

# order, operation, skill, anchor suffix, kind, stage, position, modes
_TABLE = [
    (1, "src01", _U, "in_class_practice_001_001", "in_class_practice", "advanced", None, [_N, _N, _YN]),
    (2, "src02", _U, "example_001_002", "textbook_example", "basic", None, [_N, _N, _N]),
    (3, "src03", _U, "in_class_practice_002_003", "in_class_practice", "advanced", None, [_N, _N, _N]),
    (4, "src04", _U, "example_002_004", "textbook_example", "basic", None, [_N, _N, _N]),
    (5, "src05", _U, "in_class_practice_003_005", "in_class_practice", "advanced", None, [_N, _N]),
    (6, "src06", _U, "example_003_006", "textbook_example", "basic", None, [_N, _N]),
    (7, "src07", _U, "in_class_practice_004_007", "thinking", "advanced", None, [_YN, _ABC]),
    (8, "src08", _U, "in_class_practice_005_008", "in_class_practice", "advanced", None, [_N, _N]),
    (9, "src09", _U, "example_004_009", "textbook_example", "basic", None, [_N, _N, _N]),
    (10, "src10", _U, "in_class_practice_006_010", "in_class_practice", "advanced", None, [_N, _N, _N]),
    (11, "src11", _T, "in_class_practice_007_011", "in_class_practice", "advanced", None, [_N]),
    (12, "src12", _T, "in_class_practice_008_012", "in_class_practice", "advanced", None, [_N]),
    (13, "src13", _T, "example_005_013", "textbook_example", "basic", None, [_YN, _ABC, _N, _N]),
    (14, "src14", _T, "in_class_practice_009_014", "in_class_practice", "advanced", None, [_N, _N]),
    (15, "src15", _T, "example_006_015", "textbook_example", "basic", None, [_N, _N]),
    (16, "src16", _T, "in_class_practice_010_016", "in_class_practice", "advanced", None, [_N, _N]),
    (17, "src17", _T, "example_007_017", "textbook_example", "basic", None, [_N, _ABC, _N]),
    (18, "src18", _T, "in_class_practice_011_018", "in_class_practice", "advanced", None, [_N]),
    (19, "src19", _U, "in_class_practice_012_019", "concept_check", "basic", None, [_YN]),
    (20, "src20", _U, "in_class_practice_013_020", "concept_check", "basic", None, [_YN]),
    (21, "src21", _T, "in_class_practice_014_021", "concept_check", "basic", None, [_YN]),
    (22, "src22", _U, "exercise_001_022", "section_assessment", "assessment", 1, [_N, _N]),
    (23, "src23", _U, "exercise_002_023", "section_assessment", "assessment", 2, [_N, _N]),
    (24, "src24", _U, "exercise_003_024", "section_assessment", "assessment", 3, [_N, _N]),
    (25, "src25", _T, "exercise_004_025", "section_assessment", "assessment", 4, [_ABC, _N]),
    (26, "src26", _T, "exercise_005_026", "section_assessment", "assessment", 5, [_N, _N]),
    (27, "src27", _T, "exercise_006_027", "challenge", "assessment", 6, [_YN, _YN, _ABC, _ABC]),
]
_raw_operations = {}
BY_ORDER = {}
for _o, _s, _sk, _anc, _kind, _stage, _pos, _modes in _TABLE:
    _op = "junior_kx_3down_22_" + _s
    _meta = dict(order=_o, operation=_op, skill_id=_sk, source_anchor_id=_A + _anc,
                 source_kind=_kind, stage=_stage, assessment_position=_pos, modes=_modes)
    _raw_operations[_op] = _meta
    BY_ORDER[_o] = _meta

_COLORS = ["紅", "橙", "黃", "綠", "藍", "紫", "白", "黑", "粉", "灰"]
_RANKS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]
_LETTER = ["A", "J", "Q", "K"]
_SUITS = ["♠", "♥", "♦", "♣"]
_RED = ["♥", "♦"]
_DECK_NOTE = ("標準撲克牌共 52 張（沒有鬼牌）：♠、♥、♦、♣ 四種花色各 13 張，點數為 "
              "A、2、3、4、5、6、7、8、9、10、J、Q、K；♥、♦ 是紅色，♠、♣ 是黑色；"
              "每一張牌被抽到的機會均等。")
_LETTER_NOTE = "點數 A、J、Q、K 視為字母，2～10 視為數字。"
_DIE_NOTE = "公正骰子的點數 1～6 出現的機會均等；1 既不是質數也不是合數。"


# ----------------------------------------------------------------- helpers
def _fs(x):
    return str(Fraction(x))


def _prime(n):
    return n >= 2 and all(n % d for d in range(2, int(n ** 0.5) + 1))


def _deck():
    return [(r, s) for r in _RANKS for s in _SUITS]


def _ranks_text(ranks):
    return "、".join(ranks)


def _item(params, stem, subs, ans, sol, figures=None, sol_figs=None):
    return {"params": params, "stem": stem, "subs": subs,
            "answer": {"part_%d" % (i + 1): v for i, v in enumerate(ans)},
            "solution": sol, "figures": figures or [], "solution_figures": sol_figs or []}


def _opts(rng, correct, wrongs):
    items = [(correct, True)] + [(w, False) for w in wrongs]
    rng.shuffle(items)
    letter = "ABC"[[c for _, c in items].index(True)]
    return [t for t, _ in items], letter


def _ev(op, a):
    return {"=": "點數恰為 %d", ">": "點數大於 %d", "<": "點數小於 %d"}[op] % a


def _holds(op, a, x):
    return x == a if op == "=" else (x > a if op == ">" else x < a)


# ------------------------------------------------------------ tree drawing
class _Node:
    __slots__ = ("label", "path", "kids", "hl")

    def __init__(self, label, path="", kids=None, hl=False):
        self.label, self.path, self.kids, self.hl = label, path, kids or [], hl


def _tw(s):
    return sum(14 if ord(c) > 255 else 8 for c in s)


def _tree_from_pairs(pairs, result_fn, hl_fn=None, root="開始"):
    """root -> first outcome -> second outcome -> result (4 equally spaced levels)."""
    order, groups = [], {}
    for x, y in pairs:
        if x not in groups:
            groups[x] = []
            order.append(x)
        groups[x].append(y)
    firsts = []
    for x in order:
        seconds = []
        for y in groups[x]:
            leaf = _Node(result_fn(x, y), "%s/%s" % (x, y), [], bool(hl_fn and hl_fn(x, y)))
            seconds.append(_Node(str(y), "%s/%s" % (x, y), [leaf]))
        firsts.append(_Node(str(x), str(x), seconds))
    return _Node(root, "", firsts)


def _svg_tree(title, headers, root):
    nodes = []  # (node, level, row_y)
    edges = []
    counter = [0]

    def place(n, lv):
        if not n.kids:
            y = counter[0]
            counter[0] += 1
        else:
            ys = [place(c, lv + 1) for c in n.kids]
            y = sum(ys) / len(ys)
        nodes.append((n, lv, y))
        return y

    place(root, 0)
    ypos = {id(n): y for n, _, y in nodes}
    depth = max(lv for _, lv, _ in nodes)
    # Size each column to its own labels; the long leaf label must not widen all prior columns.
    colw=[max([_tw(n.label)+16 for n,j,_ in nodes if j==lv]+([_tw(headers[lv])+8] if lv<len(headers) else [])+[40]) for lv in range(depth+1)]
    gap, pad, row_h, top = 18, 10, 30, 38
    width = 2*pad + sum(colw) + depth*gap
    height = top + counter[0] * row_h + pad
    cx = lambda lv: pad + sum(colw[:lv]) + lv*gap + colw[lv]/2
    cy = lambda y: top + y * row_h + row_h / 2 - 4
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" '
           'role="img" aria-label="%s" font-family="Noto Sans TC, Microsoft JhengHei, sans-serif" '
           'font-size="14">' % (width, height, width, height, escape(title, {'"': "&quot;"})),
           "<title>%s</title>" % escape(title),
           '<rect x="0" y="0" width="%d" height="%d" fill="#ffffff"/>' % (width, height)]
    for i, h in enumerate(headers):
        out.append('<text class="header" x="%.1f" y="22" text-anchor="middle" fill="#333333" '
                   'font-weight="bold">%s</text>' % (cx(i), escape(h)))
    wmap = {id(n): _tw(n.label) + 16 for n, _, _ in nodes}
    for n, lv, _ in nodes:
        for c in n.kids:
            x1 = cx(lv) + wmap[id(n)] / 2
            x2 = cx(lv + 1) - wmap[id(c)] / 2
            out.append('<line class="edge" x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" '
                       'stroke="#555555" stroke-width="1.5"/>' % (x1, cy(ypos[id(n)]), x2, cy(ypos[id(c)])))
    for n, lv, y in sorted(nodes, key=lambda t: (t[1], t[2])):
        w = wmap[id(n)]
        leaf = lv == depth
        fill = "#ffe8a3" if n.hl else ("#eaf2fb" if leaf else "#f6f6f6")
        out.append('<g class="node%s" data-level="%d" data-path="%s">'
                   '<rect x="%.1f" y="%.1f" width="%d" height="24" rx="5" fill="%s" stroke="#333333"/>'
                   '<text x="%.1f" y="%.1f" text-anchor="middle" fill="#111111">%s</text></g>'
                   % (" leaf" if leaf else "", lv, escape(n.path, {'"': "&quot;"}),
                      cx(lv) - w / 2, cy(y) - 12, w, fill, cx(lv), cy(y) + 5, escape(n.label)))
    out.append("</svg>")
    return "".join(out)


def _fig(label, title, svg):
    return {"id": "figure_" + label, "label": label, "title": title, "svg": svg}


# ----------------------------------------------------------- generators
def _g01(rng):
    n = rng.randint(4, 8)
    colors = rng.sample(_COLORS, n)
    target = rng.choice(colors)
    scen = [
        ("一顆正四面體骰子，各面標示 1、2、3、4，已說明四個面朝下的機會均等。", True),
        ("一個轉盤分成 3 個大小、形狀完全相同的扇形區，已說明指針停在各區的機會均等。", True),
        ("一個長方體（不是正立方體）木塊，六個面標示 1～6，題目沒有說明各面朝下的機會均等。", False),
        ("一個轉盤分成 3 個扇形區，三區的大小不同，題目沒有說明指針停在各區的機會均等。", False),
    ]
    si = rng.randrange(4)
    text, equal = scen[si]
    stem = ["（情境一）袋中有 %d 個大小、重量、形狀都相同的代幣，只有顏色不同，顏色依序為 %s；"
            "每個代幣被抽到的機會均等，從袋中隨機抽出 1 個。" % (n, "、".join(colors)),
            "（情境二）" + text]
    subs = [(_N, "情境一中，共有幾種等可能的結果？", None),
            (_N, "情境一中，抽到%s色代幣的機率是多少？" % target, None),
            (_YN, "情境二中，是否可以直接認定每一種結果的機率都相同？", None)]
    ans = [str(n), _fs(Fraction(1, n)), "是" if equal else "否"]
    sol = ["情境一：%d 種顏色各 1 個代幣，等可能結果共 %d 種。" % (n, n),
           "抽到%s色代幣的結果有 1 種，機率 = 1/%d。" % (target, n),
           "情境二：" + ("題目明確說明機會均等，所以各結果機率相同。" if equal
                        else "題目沒有說明機會均等，不能直接假設各結果機率相同。")]
    return _item({"colors": colors, "target": target, "scenario": si, "equal": equal}, stem, subs, ans, sol)


def _g02(rng):
    while True:
        k = rng.randint(1, 6)
        op = rng.choice([">", "<"])
        a = rng.randint(1, 5) if op == ">" else rng.randint(2, 6)
        if {x for x in range(1, 7) if _holds(op, a, x)} != {k}:
            break
    third = rng.choice([("<", 7), (">", 0), (">", 6), ("<", 1), ("=", 7)])
    evs = [("=", k), (op, a), third]
    stem = ["擲一顆公正骰子一次。" + _DIE_NOTE]
    subs = [(_N, "%s的機率是多少？" % _ev(o, v), None) for o, v in evs]
    ans = [_fs(Fraction(sum(1 for x in range(1, 7) if _holds(o, v, x)), 6)) for o, v in evs]
    sol = ["%s：符合的點數有 %d 個，機率 = %s。" % (_ev(o, v), sum(1 for x in range(1, 7) if _holds(o, v, x)), a_)
           for (o, v), a_ in zip(evs, ans)]
    return _item({"events": [list(e) for e in evs]}, stem, subs, ans, sol)


_G03 = {"prime": ("點數為質數", {2, 3, 5}), "odd": ("點數為奇數", {1, 3, 5}),
        "even": ("點數為偶數", {2, 4, 6}), "composite": ("點數為合數", {4, 6}),
        "mult3": ("點數為 3 的倍數", {3, 6}), "square": ("點數為完全平方數", {1, 4}),
        "nonprime": ("點數不是質數", {1, 4, 6})}


def _g03(rng):
    keys = rng.sample(sorted(_G03), 3)
    stem = ["擲一顆公正骰子一次。" + _DIE_NOTE]
    subs = [(_N, "%s的機率是多少？" % _G03[k][0], None) for k in keys]
    ans = [_fs(Fraction(len(_G03[k][1]), 6)) for k in keys]
    sol = ["%s：符合的點數為 %s，共 %d 個，機率 = %s。"
           % (_G03[k][0], "、".join(map(str, sorted(_G03[k][1]))), len(_G03[k][1]), a) for k, a in zip(keys, ans)]
    return _item({"keys": keys}, stem, subs, ans, sol)


def _g04(rng):
    color = rng.choice(["紅", "黑"])
    suit = rng.choice(_SUITS)
    c = rng.randint(1, 3)
    ranks = sorted(rng.sample(_RANKS, c), key=_RANKS.index)
    n1 = sum(1 for r, s in _deck() if (s in _RED) == (color == "紅"))
    n2 = sum(1 for r, s in _deck() if s == suit)
    n3 = sum(1 for r, s in _deck() if r in ranks)
    stem = ["從標準撲克牌中隨機抽出 1 張。" + _DECK_NOTE]
    subs = [(_N, "抽到%s色牌的機率是多少？" % color, None),
            (_N, "抽到花色為 %s 的牌的機率是多少？" % suit, None),
            (_N, "抽到點數為 %s 的牌的機率是多少？" % _ranks_text(ranks), None)]
    ans = [_fs(Fraction(n1, 52)), _fs(Fraction(n2, 52)), _fs(Fraction(n3, 52))]
    sol = ["%s色牌有 %d 張，機率 = %d/52 = %s。" % (color, n1, n1, ans[0]),
           "花色 %s 有 %d 張，機率 = %d/52 = %s。" % (suit, n2, n2, ans[1]),
           "點數為 %s 的牌每種點數 4 張，共 %d 張，機率 = %d/52 = %s。" % (_ranks_text(ranks), n3, n3, ans[2])]
    return _item({"color": color, "suit": suit, "ranks": ranks}, stem, subs, ans, sol)


def _g05(rng):
    kind = rng.choice(["數字", "字母"])
    color = rng.choice(["紅", "黑"])
    c = rng.randint(1, 2)
    ranks = sorted(rng.sample(_RANKS, c), key=_RANKS.index)
    n1 = sum(1 for r, s in _deck() if (r in _LETTER) == (kind == "字母"))
    n2 = sum(1 for r, s in _deck() if r in ranks and (s in _RED) == (color == "紅"))
    stem = ["從標準撲克牌中隨機抽出 1 張。" + _DECK_NOTE, _LETTER_NOTE]
    subs = [(_N, "抽到點數為%s的牌的機率是多少？" % kind, None),
            (_N, "抽到%s色且點數為 %s 的牌的機率是多少？" % (color, "或".join(ranks)), None)]
    ans = [_fs(Fraction(n1, 52)), _fs(Fraction(n2, 52))]
    sol = ["點數為%s的牌有 %d 張，機率 = %d/52 = %s。" % (kind, n1, n1, ans[0]),
           "同時是%s色且點數為 %s 的牌有 %d 張（每種點數在該顏色有 2 張），機率 = %d/52 = %s。"
           % (color, "或".join(ranks), n2, n2, ans[1])]
    return _item({"kind": kind, "color": color, "ranks": ranks}, stem, subs, ans, sol)


def _g06(rng):
    counts = rng.sample(range(1, 9), 3)
    names = rng.sample(_COLORS, 3)
    ti = rng.randrange(3)
    total = sum(counts)
    stem = ["袋中有 %s 的代幣，除顏色外完全相同，每個被抽到的機會均等，隨機抽出 1 個。"
            % "、".join("%d 個%s色" % (c, n) for c, n in zip(counts, names))]
    subs = [(_N, "抽到%s色的機率是多少？" % names[ti], None),
            (_N, "抽到的不是%s色的機率是多少？" % names[ti], None)]
    p = Fraction(counts[ti], total)
    ans = [_fs(p), _fs(1 - p)]
    sol = ["代幣共 %d 個，%s色 %d 個，機率 = %d/%d = %s。" % (total, names[ti], counts[ti], counts[ti], total, ans[0]),
           "不是%s色的機率 = 1 − %s = %s。" % (names[ti], ans[0], ans[1])]
    return _item({"counts": counts, "names": names, "target_index": ti}, stem, subs, ans, sol)


def _g07(rng):
    a, b = rng.sample(range(2, 10), 2)
    c1, c2 = rng.sample(_COLORS, 2)
    good = "兩種顏色的球個數不同，各自佔全部球數的比例不同，所以機率不同"
    wrongs = ["球的顏色只有兩種，所以每一種顏色的機率一定都是 1/2",
              "只要顏色不同，抽到的機率就和球的個數完全無關"]
    opts, letter = _opts(rng, good, wrongs)
    stem = ["袋中有 %d 個%s球與 %d 個%s球，大小、重量完全相同，每個球被抽到的機會均等，隨機抽出 1 個。"
            % (a, c1, b, c2),
            "小宇說：「袋中只有%s球、%s球兩種，所以抽到%s球與抽到%s球的機率一定相等。」" % (c1, c2, c1, c2)]
    subs = [(_YN, "小宇的說法正確嗎？", None), (_ABC, "下列哪一個理由最能說明第 (1) 題的判斷？", opts)]
    sol = ["%s球機率 = %d/%d，%s球機率 = %d/%d，兩者不相等，所以說法不正確。" % (c1, a, a + b, c2, b, a + b),
           "機率由各類結果的個數占全部個數的比例決定。"]
    return _item({"counts": [a, b], "names": [c1, c2], "options": opts}, stem, subs, ["否", letter], sol)


_G08 = [("書架上", "漫畫", "小說", "本"), ("果籃裡", "蘋果", "橘子", "顆"), ("筆筒裡", "藍筆", "黑筆", "支"),
        ("社團中", "一年級學生", "二年級學生", "位"), ("花圃裡", "玫瑰", "百合", "朵")]


def _g08(rng):
    place, c1, c2, u = rng.choice(_G08)
    a, b = rng.sample(range(2, 13), 2)
    stem = ["%s有 %d%s%s與 %d%s%s，每一%s被選到的機會均等，隨機選出一%s。" % (place, a, u, c1, b, u, c2, u, u)]
    subs = [(_N, "選到%s的機率是多少？" % c1, None), (_N, "選到%s的機率是多少？" % c2, None)]
    ans = [_fs(Fraction(a, a + b)), _fs(Fraction(b, a + b))]
    sol = ["全部共 %d%s。" % (a + b, u), "%s：%d/%d = %s。" % (c1, a, a + b, ans[0]),
           "%s：%d/%d = %s。" % (c2, b, a + b, ans[1])]
    return _item({"ctx": [place, c1, c2, u], "counts": [a, b]}, stem, subs, ans, sol)


def _g09(rng):
    mode = rng.choice(["normal", "normal", "impossible"])
    while True:
        n = rng.randint(10, 30)
        d, e = rng.sample(range(2, 10), 2)
        lcm = d * e // math.gcd(d, e)
        if mode == "normal" or (lcm > n and d <= n and e <= n):
            break
    stem = ["袋中有編號 1 到 %d 的 %d 顆球，每顆球被抽到的機會均等，隨機抽出 1 顆。" % (n, n)]
    subs = [(_N, "抽到編號是 %d 的倍數的機率是多少？" % d, None),
            (_N, "抽到編號是 %d 的倍數的機率是多少？" % e, None),
            (_N, "抽到編號同時是 %d 的倍數也是 %d 的倍數的機率是多少？" % (d, e), None)]
    ans = [_fs(Fraction(n // d, n)), _fs(Fraction(n // e, n)), _fs(Fraction(n // lcm, n))]
    sol = ["%d 的倍數有 %d 個，機率 = %s。" % (d, n // d, ans[0]),
           "%d 的倍數有 %d 個，機率 = %s。" % (e, n // e, ans[1]),
           "同時是 %d 與 %d 的倍數，就是 %d（最小公倍數）的倍數，1～%d 中有 %d 個，機率 = %s。"
           % (d, e, lcm, n, n // lcm, ans[2])]
    return _item({"n": n, "d": d, "e": e}, stem, subs, ans, sol)


def _g10(rng):
    n = rng.randint(8, 20)
    t = rng.randint(2, n - 2)
    m = rng.randint(1, n)
    third = rng.choice([n, 0])
    stem = ["箱中有編號 1 到 %d 的 %d 張卡片，每張被抽到的機會均等，隨機抽出 1 張。" % (n, n)]
    subs = [(_N, "抽到編號至多為 %d 的機率是多少？" % t, None),
            (_N, "抽到編號不是 %d 的機率是多少？" % m, None),
            (_N, "抽到編號至多為 %d 的機率是多少？" % third, None)]
    ans = [_fs(Fraction(t, n)), _fs(Fraction(n - 1, n)), "1" if third == n else "0"]
    sol = ["編號 1～%d 共 %d 張，機率 = %s。" % (t, t, ans[0]),
           "只排除編號 %d 這 1 張，其餘 %d 張，機率 = %s。" % (m, n - 1, ans[1]),
           ("全部 %d 張都符合，機率 = 1。" % n) if third == n else "沒有任何卡片的編號小於 1，機率 = 0。"]
    return _item({"n": n, "t": t, "m": m, "third": third}, stem, subs, ans, sol)


def _g11(rng):
    coin = rng.choice(["一元", "五元", "十元", "紀念"])
    face = rng.choice(["正面", "反面"])
    other = "反面" if face == "正面" else "正面"
    stem = ["公正的%s硬幣擲兩次，每次出現正面或反面的機會均等，兩次互不影響；有序結果以 (第一次, 第二次) 表示。" % coin]
    subs = [(_N, "恰好出現一次%s（不論先後）的機率是多少？注意它和「第一次%s、第二次%s」這一種有序結果不同。"
             % (face, face, other), None)]
    pairs = [(a, b) for a in ("正", "反") for b in ("正", "反")]
    fc = face[0]
    fig = _svg_tree("擲兩次硬幣的樹狀圖，標色的是恰好一次%s" % face, ["起點", "第一次", "第二次", "有序結果"],
                    _tree_from_pairs(pairs, lambda x, y: "(%s,%s)" % (x, y),
                                     lambda x, y: (x == fc) != (y == fc)))
    sol = ["有序結果共 4 種：(正,正)、(正,反)、(反,正)、(反,反)，每種機率 1/4。",
           "恰好一次%s：(%s,%s)、(%s,%s) 共 2 種，機率 = 2/4 = 1/2；單一有序結果只有 1/4。"
           % (face, fc, other[0], other[0], fc)]
    return _item({"coin": coin, "face": face}, stem, subs, ["1/2"], sol, None,
                 [_fig("S", "解答樹狀圖", fig)])


def _g12(rng):
    n1,n2=rng.sample(_COLORS,2)
    a,b=rng.sample([4,6,8,12],2)
    composite=lambda n:n>1 and any(n%d==0 for d in range(2,n))
    c1=[i for i in range(1,a+1) if composite(i)]
    c2=[i for i in range(1,b+1) if composite(i)]
    hits=len(c1)*len(c2)
    answer=str(Fraction(hits,a*b))
    stem=["同時擲兩顆公正骰子：%s骰有 %d 個面、點數 1～%d；%s骰有 %d 個面、點數 1～%d。各面出現機會均等，兩顆骰子互不影響。" %(n1,a,a,n2,b,b), "1 既不是質數也不是合數。"]
    subs=[(_N,"兩顆骰子的點數都是合數的機率是多少？",None)]
    sol=["有序結果共 %d×%d = %d 種。"%(a,b,a*b),"兩顆骰子的合數點數分別為 %s 與 %s，共 %d×%d = %d 種符合條件。" % ("、".join(map(str,c1)),"、".join(map(str,c2)),len(c1),len(c2),hits),"機率 = %d/%d = %s。" %(hits,a*b,answer)]
    return _item({"names":[n1,n2],"sides":[a,b]},stem,subs,[answer],sol)


def _g13(rng):
    syms = rng.choice([("星", "月", "日"), ("火", "水", "木"), ("龍", "虎", "豹"), ("刀", "盾", "弓")])
    rule = rng.choice(["cyclic", "tie_first", "tie_second"])
    p1, p2 = "小安", "小宇"

    def res(a, b, swap=False):
        if a == b:
            return {"cyclic": "平手", "tie_first": p1 + "勝", "tie_second": p2 + "勝"}[rule]
        w1 = (b - a) % 3 == 1
        if swap:
            w1 = not w1
        return (p1 if w1 else p2) + "勝"

    idx = [(a, b) for a in range(3) for b in range(3)]
    s = syms
    fn = lambda sw: (lambda x, y: "(%s,%s) %s" % (x, y, res(s.index(x), s.index(y), sw)))
    pairs = [(s[a], s[b]) for a, b in idx]
    correct = _tree_from_pairs(pairs, fn(False))
    miss = rng.randrange(3)
    cut = [(x, y) for x, y in pairs if not (x == s[miss] and y == s[(miss + 2) % 3])]
    wrong1 = _tree_from_pairs(cut, fn(False))
    wrong2 = _tree_from_pairs(pairs, fn(True))
    hdr = ["起點", p1 + "出", p2 + "出", "勝負"]
    variants = [(correct, True), (wrong1, False), (wrong2, False)]
    rng.shuffle(variants)
    figs, letter = [], None
    for i, (tr, ok) in enumerate(variants):
        L = "ABC"[i]
        figs.append(_fig(L, "圖 %s" % L, _svg_tree("圖 %s：兩人各出一種符號的樹狀圖" % L, hdr, tr)))
        if ok:
            letter = L
    wins1 = sum(1 for a, b in idx if res(a, b) == p1 + "勝")
    wins2 = sum(1 for a, b in idx if res(a, b) == p2 + "勝")
    rule_txt = "%s勝%s、%s勝%s、%s勝%s；" % (s[0], s[1], s[1], s[2], s[2], s[0])
    rule_txt += {"cyclic": "兩人出相同符號為平手。", "tie_first": "兩人出相同符號時，算%s獲勝。" % p1,
                 "tie_second": "兩人出相同符號時，算%s獲勝。" % p2}[rule]
    stem = ["%s與%s各自從「%s、%s、%s」三種符號中隨機選一種（每種被選到的機會均等，兩人互不影響），同時亮出。規則：%s"
            % (p1, p2, s[0], s[1], s[2], rule_txt),
            "下面圖 A、圖 B、圖 C 的三欄依序是%s出的符號、%s出的符號、該局勝負；有序結果以 (%s出, %s出) 表示。"
            % (p1, p2, p1, p2)]
    opts = ["圖 %s 是正確列出全部結果與勝負的樹狀圖" % L for L in "ABC"]
    subs = [(_YN, "%s獲勝的機率與%s獲勝的機率相等嗎？" % (p1, p2), None),
            (_ABC, "哪一張圖是正確的樹狀圖？", opts),
            (_N, "%s獲勝的機率是多少？" % p1, None), (_N, "%s獲勝的機率是多少？" % p2, None)]
    a3, a4 = Fraction(wins1, 9), Fraction(wins2, 9)
    ans = ["是" if a3 == a4 else "否", letter, _fs(a3), _fs(a4)]
    sol = ["兩人各有 3 種選擇，有序結果共 3×3 = 9 種，每種機率 1/9。",
           "%s獲勝 %d 種，機率 %s；%s獲勝 %d 種，機率 %s。" % (p1, wins1, ans[2], p2, wins2, ans[3]),
           ("兩者相等，所以遊戲公平。" if a3 == a4 else "兩者不相等，所以遊戲不公平。")]
    return _item({"syms": list(syms), "rule": rule, "missing_pair": [s[miss], s[(miss + 2) % 3]],
                  "players": [p1, p2], "letters": [("ABC"[i], "correct" if ok else "wrong")
                                                   for i, (_, ok) in enumerate(variants)]},
                 stem, subs, ans, sol, figs)


def _g14(rng):
    while True:
        a = sorted(rng.sample(range(1, 10), rng.randint(3, 5)))
        b = sorted(rng.sample(range(1, 10), rng.randint(3, 5)))
        if set(a) & set(b):
            break
    stem = ["甲袋有標號 %s 的代幣各 1 個，乙袋有標號 %s 的代幣各 1 個；從甲袋、乙袋各隨機抽出 1 個"
            "（每個被抽到的機會均等，兩袋互不影響），有序結果以 (甲袋標號, 乙袋標號) 表示。"
            % ("、".join(map(str, a)), "、".join(map(str, b)))]
    subs = [(_N, "共有幾種等可能的有序結果？", None), (_N, "兩個標號相同的機率是多少？", None)]
    same = len(set(a) & set(b))
    ans = [str(len(a) * len(b)), _fs(Fraction(same, len(a) * len(b)))]
    fig = _svg_tree("兩袋各抽一個的樹狀圖，標色的是兩個標號相同", ["起點", "甲袋", "乙袋", "有序結果"],
                    _tree_from_pairs([(x, y) for x in a for y in b], lambda x, y: "(%s,%s)" % (x, y),
                                     lambda x, y: x == y))
    sol = ["有序結果共 %d×%d = %d 種。" % (len(a), len(b), len(a) * len(b)),
           "標號相同的有序結果有 %d 種，機率 = %d/%d = %s。" % (same, same, len(a) * len(b), ans[1])]
    return _item({"a": a, "b": b}, stem, subs, ans, sol, None, [_fig("S", "解答樹狀圖", fig)])


def _g15(rng):
    while True:
        a = sorted(rng.sample(range(1, 10), rng.randint(3, 4)))
        b = sorted(rng.sample(range(1, 10), rng.randint(3, 4)))
        w = sum(1 for x in a for y in b if x > y)
        if 0 < w < len(a) * len(b):
            break
    stem = ["甲從數字卡 %s 中隨機抽 1 張，乙從另一組數字卡 %s 中隨機抽 1 張（每張被抽到的機會均等，兩人抽卡互不影響）。"
            "數字較大者獲勝，數字相同為平手；有序結果以 (甲的數字, 乙的數字) 表示。"
            % ("、".join(map(str, a)), "、".join(map(str, b)))]
    subs = [(_N, "共有幾種等可能的有序結果？", None), (_N, "甲獲勝的機率是多少？", None)]
    ans = [str(len(a) * len(b)), _fs(Fraction(w, len(a) * len(b)))]
    fig = _svg_tree("甲、乙各抽一張的樹狀圖，標色的是甲獲勝", ["起點", "甲抽", "乙抽", "有序結果"],
                    _tree_from_pairs([(x, y) for x in a for y in b], lambda x, y: "(%s,%s)" % (x, y),
                                     lambda x, y: x > y))
    sol = ["有序結果共 %d×%d = %d 種。" % (len(a), len(b), len(a) * len(b)),
           "逐一列出 (甲,乙) 且甲 > 乙 的有序結果，共 %d 種，機率 = %s。" % (w, ans[1])]
    return _item({"a": a, "b": b}, stem, subs, ans, sol, None, [_fig("S", "解答樹狀圖", fig)])


def _g16(rng):
    n1, n2 = rng.randint(3, 5), rng.randint(3, 4)
    s1 = ["%s上衣" % c for c in rng.sample(_COLORS, n1)]
    s2 = ["%s褲子" % c for c in rng.sample(_COLORS, n2)]
    f1 = sorted(rng.sample(s1, rng.randint(1, 2)), key=s1.index)
    f2 = sorted(rng.sample(s2, rng.randint(1, 2)), key=s2.index)
    stem = ["衣櫃中有上衣 %s，以及褲子 %s，每件被選到的機會均等。從上衣與褲子各隨機選 1 件，"
            "有序結果以 (上衣, 褲子) 表示。" % ("、".join(s1), "、".join(s2)),
            "小晴喜歡的上衣是 %s，喜歡的褲子是 %s。" % ("、".join(f1), "、".join(f2))]
    subs = [(_N, "共有幾種等可能的搭配（有序結果）？", None),
            (_N, "選到的上衣與褲子都是小晴喜歡的機率是多少？", None)]
    fav = len(f1) * len(f2)
    ans = [str(n1 * n2), _fs(Fraction(fav, n1 * n2))]
    fig = _svg_tree("選上衣與褲子的樹狀圖，標色的是兩件都喜歡", ["起點", "上衣", "褲子", "搭配"],
                    _tree_from_pairs([(x, y) for x in s1 for y in s2], lambda x, y: "(%s,%s)" % (x[0], y[0]),
                                     lambda x, y: x in f1 and y in f2))
    sol = ["搭配共 %d×%d = %d 種。" % (n1, n2, n1 * n2),
           "都喜歡：上衣 %d 種 × 褲子 %d 種 = %d 種，機率 = %s。（圖中以顏色字表示件名）" % (len(f1), len(f2), fav, ans[1])]
    return _item({"s1": s1, "s2": s2, "f1": f1, "f2": f2}, stem, subs, ans, sol, None,
                 [_fig("S", "解答樹狀圖", fig)])


def _g17(rng):
    s = rng.randint(2, 12)
    good = "把點數寫成有序數對 (甲,乙)，甲、乙各取 1～6 的所有搭配都列出，(1,2) 與 (2,1) 是不同的結果"
    pool = ["只列甲 ≤ 乙 的數對 (甲,乙)，把 (1,2) 與 (2,1) 當成同一種結果",
            "只列甲、乙點數不同的數對 (甲,乙)，不列 (1,1)、(2,2) 等兩顆點數相同的結果",
            "只列甲 < 乙 的數對 (甲,乙)，其餘的結果不列出"]
    opts, letter = _opts(rng, good, rng.sample(pool, 2))
    cnt = sum(1 for a in range(1, 7) for b in range(1, 7) if a + b == s)
    stem = ["甲骰、乙骰是兩顆公正骰子，各擲一次，各自的點數 1～6 出現機會均等且互不影響；"
            "有序結果以 (甲骰點數, 乙骰點數) 表示。"]
    subs = [(_N, "共有幾種等可能的有序結果？", None),
            (_ABC, "下列哪一種列法才是完整且正確的樣本空間？", opts),
            (_N, "兩顆骰子點數和為 %d 的機率是多少？" % s, None)]
    ans = ["36", letter, _fs(Fraction(cnt, 36))]
    pairs = "、".join("(%d,%d)" % (a, s - a) for a in range(1, 7) if 1 <= s - a <= 6)
    sol = ["甲有 6 種、乙有 6 種，有序結果共 6×6 = 36 種。", "每個有序數對 (甲,乙) 都要列出，順序不同算不同結果。",
           "點數和為 %d 的有序結果有 %s，共 %d 種，機率 = %d/36 = %s。" % (s, pairs, cnt, cnt, ans[2])]
    return _item({"sum": s, "options": opts}, stem, subs, ans, sol)


def _g18(rng):
    n1,n2=rng.sample(_COLORS,2)
    a,b=rng.sample([4,6,8,12],2)
    prime=lambda n:n>1 and all(n%d!=0 for d in range(2,n))
    counts={k:sum(i+j==k for i in range(1,a+1) for j in range(1,b+1)) for k in range(2,a+b+1) if prime(k)}
    hits=sum(counts.values()); answer=str(Fraction(hits,a*b))
    stem=["同時擲兩顆公正骰子：%s骰有 %d 個面、點數 1～%d；%s骰有 %d 個面、點數 1～%d。各面出現機會均等，兩顆骰子互不影響。" %(n1,a,a,n2,b,b)]
    subs=[(_N,"兩顆骰子的點數和是質數的機率是多少？",None)]
    sol=["有序結果共 %d×%d = %d 種。"%(a,b,a*b),"和為質數的有序結果數：%s，共 %d 種。" % ("、".join("%d 有 %d 種"%(k,v) for k,v in counts.items()),hits),"機率 = %d/%d = %s。" %(hits,a*b,answer)]
    return _item({"names":[n1,n2],"sides":[a,b]},stem,subs,[answer],sol)


def _g19(rng):
    obj = rng.choice(["coin", "die"])
    truth = rng.choice([True, False])
    if obj == "coin":
        n = rng.choice([6, 8, 10, 12, 20])
        ev, p, exp, who = "出現正面", Fraction(1, 2), n // 2, "公正硬幣"
    else:
        n = rng.choice([6, 12, 18, 24, 30])
        ev, p, exp, who = "擲出 1 點", Fraction(1, 6), n // 6, "公正骰子"
    t = rng.randrange(2)
    if truth:
        txt = ["擲%s %d 次，%s的次數不一定恰好是 %d 次。" % (who, n, ev, exp),
               "%s%s的理論機率是 %s，擲 %d 次後的相對次數可能與 %s 不完全相同。" % (who, ev, p, n, p)][t]
    else:
        txt = ["擲%s %d 次，%s的次數一定恰好是 %d 次。" % (who, n, ev, exp),
               "%s%s的理論機率是 %s，所以擲 %d 次後，%s的相對次數必定恰好等於 %s。" % (who, ev, p, n, ev, p)][t]
    stem = ["試驗中的物品都是公正的，各種結果出現的機會均等，每次試驗互不影響。", "敘述：" + txt]
    subs = [(_YN, "上面的敘述是否正確？", None)]
    sol = ["理論機率描述的是每次試驗的可能性，並不保證在有限次試驗中，相對次數剛好等於理論機率。",
           "所以這個敘述" + ("正確。" if truth else "不正確。")]
    return _item({"obj": obj, "n": n, "truth": truth, "template": t, "statement": txt}, stem, subs,
                 ["是" if truth else "否"], sol)


def _g20(rng):
    n = rng.randint(10, 40)
    m = rng.randint(2, 9)
    right = Fraction(n // m, n)
    ok = rng.choice([True, False])
    if ok:
        stated = right
    else:
        cands = [Fraction(n // m + 1, n), Fraction(max(n // m - 1, 0), n), Fraction(1, m), Fraction(n // m, n + 1)]
        cands = [c for c in cands if c != right]
        stated = rng.choice(cands)
    stem = ["袋中有編號 1 到 %d 的 %d 顆球，每顆球被抽到的機會均等，隨機抽出 1 顆。" % (n, n),
            "小明說：「抽到編號是 %d 的倍數的機率是 %s。」" % (m, stated)]
    subs = [(_YN, "小明的說法正確嗎？", None)]
    sol = ["1～%d 中 %d 的倍數有 %d 個，機率 = %d/%d = %s。" % (n, m, n // m, n // m, n, right),
           "小明說的是 %s，所以說法%s。" % (stated, "正確" if ok else "不正確")]
    return _item({"n": n, "m": m, "stated": str(stated)}, stem, subs, ["是" if ok else "否"], sol)


def _g21(rng):
    digits = rng.sample(range(1, 10), 3)
    variant = rng.choice(["correct", "repeat", "omit"])
    ok_pairs = [(a, b) for a in digits for b in digits if a != b]
    if variant == "correct":
        pairs = ok_pairs
    elif variant == "repeat":
        pairs = [(a, b) for a in digits for b in digits]
    else:
        pairs = list(ok_pairs)
        pairs.pop(rng.randrange(len(pairs)))
    tree = _tree_from_pairs(pairs, lambda x, y: "%s%s" % (x, y))
    fig = _fig("A", "圖 A", _svg_tree("圖 A：用數字卡 %s 組成兩位數的樹狀圖" % "、".join(map(str, digits)),
                                      ["起點", "十位數", "個位數", "兩位數"], tree))
    stem = ["有 3 張數字卡 %s，不放回地依序抽出 2 張，第一張當十位數字、第二張當個位數字，組成一個兩位數；"
            "每張卡被抽到的機會均等。" % "、".join(map(str, digits)),
            "圖 A 的三欄依序是十位數字、個位數字、組成的兩位數。"]
    subs = [(_YN, "圖 A 是否正確且完整地列出所有可能的兩位數？", None)]
    sol = ["不放回，十位數字有 3 種，個位數字只剩 2 種，所以正確的樹狀圖有 3×2 = 6 個兩位數：%s。"
           % "、".join("%d%d" % p for p in ok_pairs),
           {"correct": "圖 A 的 6 個結果與此完全相同，所以正確。",
            "repeat": "圖 A 出現十位與個位相同的數（如 %d%d），表示放回，所以不正確。" % (digits[0], digits[0]),
            "omit": "圖 A 少了一個有效的兩位數，所以不完整、不正確。"}[variant]]
    return _item({"digits": digits, "variant": variant}, stem, subs, ["是" if variant == "correct" else "否"],
                 sol, [fig])


def _g22(rng):
    suit = rng.choice(_SUITS)
    kind = rng.choice(["字母", "數字"])
    n_s = sum(1 for r, s in _deck() if s == suit)
    n_k = sum(1 for r, s in _deck() if (r in _LETTER) == (kind == "字母"))
    stem = ["從標準撲克牌中隨機抽出 1 張。" + _DECK_NOTE,
            "字母點數是 A、J、Q、K；數字點數是 2、3、4、5、6、7、8、9、10。"]
    subs = [(_N, "抽到花色為 %s 的牌的機率是多少？" % suit, None),
            (_N, "抽到點數為%s的牌的機率是多少？" % kind, None)]
    ans = [_fs(Fraction(n_s, 52)), _fs(Fraction(n_k, 52))]
    sol = ["花色 %s 有 %d 張，機率 = %d/52 = %s。" % (suit, n_s, n_s, ans[0]),
           "點數為%s的牌有 %d 種點數 × 4 張 = %d 張，機率 = %d/52 = %s。" % (kind, n_k // 4, n_k, n_k, ans[1])]
    return _item({"suit": suit, "kind": kind}, stem, subs, ans, sol)


def _g23(rng):
    while True:
        k = rng.choice([4, 5, 6])
        mult = [rng.randint(1, 5) for _ in range(k)]
        if len(set(mult)) > 1:
            break
    t = rng.randint(1, k)
    par = rng.choice(["奇數", "偶數"])
    total = sum(mult)
    cnt = sum(m for i, m in enumerate(mult, 1) if (i % 2 == 1) == (par == "奇數"))
    stem = ["袋中有編號球：" + "、".join("編號 %d 有 %d 顆" % (i, m) for i, m in enumerate(mult, 1)) +
            "；所有球大小、重量相同，每一顆球被抽到的機會均等，隨機抽出 1 顆。"]
    subs = [(_N, "抽到編號 %d 的球的機率是多少？" % t, None), (_N, "抽到編號是%s的球的機率是多少？" % par, None)]
    ans = [_fs(Fraction(mult[t - 1], total)), _fs(Fraction(cnt, total))]
    sol = ["全部共 %d 顆球（分母是球的總數，不是編號的種類數 %d）。" % (total, k),
           "編號 %d 有 %d 顆，機率 = %s。" % (t, mult[t - 1], ans[0]),
           "編號是%s的球共 %d 顆，機率 = %s。" % (par, cnt, ans[1])]
    return _item({"mult": mult, "target": t, "parity": par}, stem, subs, ans, sol)


def _g24(rng):
    n = rng.choice([x for x in range(12, 41) if not _prime(x)])
    dv = sum(1 for x in range(1, n + 1) if n % x == 0)
    pr = sum(1 for x in range(1, n + 1) if _prime(x))
    stem = ["袋中有編號 1 到 %d 的 %d 顆球，每顆球被抽到的機會均等，隨機抽出 1 顆。" % (n, n), "質數是大於 1 且只有 1 與自己兩個正因數的整數。"]
    subs = [(_N, "抽到編號是 %d 的因數的機率是多少？" % n, None), (_N, "抽到編號是質數的機率是多少？", None)]
    ans = [_fs(Fraction(dv, n)), _fs(Fraction(pr, n))]
    sol = ["%d 的因數共 %d 個，機率 = %s。" % (n, dv, ans[0]), "1～%d 中的質數共 %d 個，機率 = %s。" % (n, pr, ans[1])]
    return _item({"n": n}, stem, subs, ans, sol)


def _g25(rng):
    o1, o2, who = rng.choice([("正", "反", "公正硬幣連續擲兩次"), ("男", "女", "某家庭有兩個小孩（依出生先後排序，每個孩子是男或女的機會均等且互不影響）")])
    x, y = rng.choice([(o1, o1), (o1, o2), (o2, o1), (o2, o2)])
    pairs = [(a, b) for a in (o1, o2) for b in (o1, o2)]
    lab = lambda a, b: a + b
    correct = _tree_from_pairs(pairs, lab)
    mix = "一%s一%s" % (o1, o2)
    merged = _tree_from_pairs(pairs, lambda a, b: mix if a != b else a + b)
    copy_ = _tree_from_pairs([(a, a) for a in (o1, o2) for _ in range(2)], lambda a, b: a + b)
    variants = [(correct, True), (merged, False), (copy_, False)]
    rng.shuffle(variants)
    figs, letter = [], None
    for i, (tr, ok) in enumerate(variants):
        L = "ABC"[i]
        figs.append(_fig(L, "圖 %s" % L, _svg_tree("圖 %s：兩次結果的樹狀圖" % L, ["起點", "第一次", "第二次", "結果"], tr)))
        if ok:
            letter = L
    stem = ["%s，每次的結果只有「%s」或「%s」，機會均等；有序結果依先後順序記錄。" % (who, o1, o2),
            "圖 A、圖 B、圖 C 的四欄依序是起點、第一次結果、第二次結果、記錄的結果。"]
    opts = ["圖 %s 是正確的樹狀圖" % L for L in "ABC"]
    subs = [(_ABC, "哪一張樹狀圖正確列出所有有序結果？", opts),
            (_N, "第一次是「%s」且第二次是「%s」的機率是多少？" % (x, y), None)]
    sol = ["第一次有 2 種結果，每種後面都接 2 種結果，有序結果共 4 種：%s，每種機率 1/4。"
           % "、".join(a + b for a, b in pairs),
           "「先%s後%s」只是其中 1 種，機率 = 1/4。" % (x, y)]
    return _item({"outcomes": [o1, o2], "order": [x, y], "letters": [("ABC"[i], "correct" if ok else "wrong")
                                                                      for i, (_, ok) in enumerate(variants)]},
                 stem, subs, [letter, "1/4"], sol, figs)


_G26 = {"prime": ("兩顆點數都是質數", {2, 3, 5}), "odd": ("兩顆點數都是奇數", {1, 3, 5}),
        "composite": ("兩顆點數都是合數", {4, 6}), "square": ("兩顆點數都是完全平方數", {1, 4}),
        "mult3": ("兩顆點數都是 3 的倍數", {3, 6}), "small": ("兩顆點數都小於 3", {1, 2})}


def _g26(rng):
    t = rng.randint(4, 11)
    key = rng.choice(sorted(_G26))
    below = sum(1 for a in range(1, 7) for b in range(1, 7) if a + b < t)
    both = len(_G26[key][1]) ** 2
    stem = ["甲骰、乙骰是兩顆公正骰子，各擲一次，各自的點數 1～6 出現機會均等且互不影響；有序結果以 (甲骰點數, 乙骰點數) 表示，共 36 種。",
            "1 既不是質數也不是合數。"]
    subs = [(_N, "兩顆骰子的點數和小於 %d 的機率是多少？" % t, None), (_N, "%s的機率是多少？" % _G26[key][0], None)]
    ans = [_fs(Fraction(below, 36)), _fs(Fraction(both, 36))]
    sol = ["點數和小於 %d 的有序結果共 %d 種，機率 = %d/36 = %s。" % (t, below, below, ans[0]),
           "每顆骰子符合的點數有 %s，共 %d 種，兩顆都符合有 %d×%d = %d 種，機率 = %s。"
           % ("、".join(map(str, sorted(_G26[key][1]))), len(_G26[key][1]), len(_G26[key][1]), len(_G26[key][1]), both, ans[1])]
    return _item({"t": t, "key": key}, stem, subs, ans, sol)


def _g27(rng):
    k = rng.randint(4, 7)
    t1 = rng.choice([True, False])
    t2 = rng.choice([True, False])
    pa = rng.sample([(a, b) for a in range(1, 7) for b in range(1, 7) if a != b], 2)
    s1 = ("公正硬幣已連續出現 %d 次正面，所以第 %d 次不會因此必定出現反面。" if t1
          else "公正硬幣已連續出現 %d 次正面，所以第 %d 次必定出現反面。") % (k, k + 1)
    (a, b), (c, d) = pa
    s2 = ("擲甲骰與乙骰，有序結果 (甲,乙)=(%d,%d) 與 (甲,乙)=(%d,%d) 的機率相同，都是 1/36。" % (a, b, c, d) if t2
          else "擲甲骰與乙骰，有序結果 (甲,乙)=(%d,%d) 的機率是 2/36，而 (甲,乙)=(%d,%d) 的機率是 1/36。" % (a, b, c, d))
    r1, l1 = _opts(rng, "每次投擲彼此獨立，前面的結果不會改變下一次的機率",
                   ["出現次數一定要補平，所以前面正面多，後面就必定反面多", "硬幣會記住之前的結果，所以下一次由前面的結果決定"])
    r2, l2 = _opts(rng, "有序數對 (甲,乙) 共 6×6 = 36 種，每一種等可能，各佔 1/36",
                   ["只要兩顆點數不同就有兩種排列，所以機率一定加倍", "點數大的結果比較難擲出，所以機率比較小"])
    stem = ["兩個敘述都假設硬幣、骰子公正，各種結果機會均等，每次投擲互不影響。",
            "敘述 (1)：" + s1, "敘述 (2)：" + s2]
    subs = [(_YN, "敘述 (1) 正確嗎？", None), (_YN, "敘述 (2) 正確嗎？", None),
            (_ABC, "下列哪一個理由最能說明第 (1) 題的判斷？", r1),
            (_ABC, "下列哪一個理由最能說明第 (2) 題的判斷？", r2)]
    ans = ["是" if t1 else "否", "是" if t2 else "否", l1, l2]
    sol = ["(1) 每次投擲獨立，前面結果不會讓下一次必定反面，所以敘述 (1)" + ("正確。" if t1 else "不正確。"),
           "(2) 有序結果共 36 種，每種機率 1/36，所以敘述 (2)" + ("正確。" if t2 else "不正確。")]
    return _item({"k": k, "t1": t1, "t2": t2, "pairs": [list(p) for p in pa], "opts1": r1, "opts2": r2},
                 stem, subs, ans, sol)


_GENS = {}
for _meta in _raw_operations.values():
    _GENS[_meta["operation"]] = globals()["_g%02d" % _meta["order"]]


# --------------------------------------------------------------- public API
def _check_args(seed, domain_operation, constraints):
    if domain_operation not in _raw_operations:
        raise ValueError("unknown domain_operation: %r" % (domain_operation,))
    if type(seed) is not int:
        raise ValueError("seed must be an int")
    if constraints not in (None, {}):
        raise ValueError("constraints are reserved; none are supported")


def _make(domain_operation, seed):
    rng = random.Random("%s|%d" % (domain_operation, seed))
    item = _GENS[domain_operation](rng)
    modes = _raw_operations[domain_operation]["modes"]
    if [s[0] for s in item["subs"]] != modes or len(item["answer"]) != len(modes):
        raise AssertionError("generator/contract mismatch for %s" % domain_operation)
    return item


def params(domain_operation, seed):
    """Abstract instance data drawn for (operation, seed)."""
    _check_args(seed, domain_operation, None)
    return copy.deepcopy(_make(domain_operation, seed)["params"])


def _raw_build(*, seed, domain_operation, constraints=None):
    _check_args(seed, domain_operation, constraints)
    item = _make(domain_operation, seed)
    return {"domain_operation": domain_operation, "answer": dict(item["answer"]),
            "givens": {"seed": seed, "source_anchor_id": _raw_operations[domain_operation]["source_anchor_id"]}}


def _raw_validate(built, constraints=None):
    try:
        if not isinstance(built, dict) or set(built) != {"domain_operation", "answer", "givens"}:
            return False
        giv = built["givens"]
        if not isinstance(giv, dict) or set(giv) != {"seed", "source_anchor_id"}:
            return False
        fresh = _raw_build(seed=giv["seed"], domain_operation=built["domain_operation"], constraints=constraints)
        return json.dumps(built, sort_keys=True, ensure_ascii=False) == json.dumps(fresh, sort_keys=True, ensure_ascii=False)
    except (ValueError, TypeError, KeyError):
        return False


_HINT = {_N: "（以最簡分數或小數作答）", _YN: "（選「是」或「否」）", _ABC: "（選 A、B 或 C）"}


def _contract_part(key, kind, value):
    if kind == _N:
        return {"key": key, "answer_type": "number", "checker": "rational_checker",
                "equivalence": "numeric_equivalence", "correct_answer": value}
    choices = ["是", "否"] if kind == _YN else ["A", "B", "C"]
    return {"key": key, "answer_type": "text_short", "checker": "text_short_checker",
            "normalization": "normalized_string", "input_type": "select", "choices": choices,
            "correct_answer": value}


def _raw_adapt(built):
    if not _raw_validate(built):
        raise ValueError("built payload failed validation")
    op = built["domain_operation"]
    meta = _raw_operations[op]
    item = _make(op, built["givens"]["seed"])
    lines = list(item["stem"])
    for i, (kind, prompt, opts) in enumerate(item["subs"], 1):
        lines.append("(%d) %s%s" % (i, prompt, _HINT[kind]))
        for letter, o in zip("ABC", opts or []):
            lines.append("　　%s. %s" % (letter, o))
    text = "\n".join(lines)
    ans = dict(item["answer"])
    return {
        "question_text": text, "question": text,
        "correct_answer": dict(ans), "answer": dict(ans),
        "answer_type": "multi_part", "presentation_mode": "multiple_inputs",
        "component_id": meta["source_anchor_id"], "problem_type_id": op,
        "source_kind": meta["source_kind"], "stage": meta["stage"], "skill_id": meta["skill_id"],
        "assessment_position": meta["assessment_position"], "domain_key": _raw_domain_key,
        "variation_available": True, "handwriting_allowed": True,
        "answer_contract": {"answer_type": "multi_part", "checker": "multi_part_answer_checker",
                            "parts": [_contract_part("part_%d" % (i + 1), s[0], ans["part_%d" % (i + 1)])
                                      for i, s in enumerate(item["subs"])]},
        "figures": copy.deepcopy(item["figures"]),
        "solution_figures": copy.deepcopy(item["solution_figures"]),
        "reference_solution": list(item["solution"]),
    }


def _raw_generate(order, seed):
    if order not in BY_ORDER:
        raise ValueError("order must be 1..27")
    built = _raw_build(seed=seed, domain_operation=BY_ORDER[order]["operation"])
    return _raw_adapt(built)


# Exact abstract contract metadata
DOMAIN_KEY='junior_high.kangxuan_3down_22_probability'
SCOPE=('junior_high', '數學3下', '2 統計與機率', '2-2 機率')
FORMAL={'junior_kx_3down_22_src01': {'order': 1, 'operation': 'junior_kx_3down_22_src01', 'source_anchor_id': 'junior_high_math_jh_3_down_2-2_in_class_practice_001_001', 'skill_id': 'jh_數學3下_UnderstandingProbability', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'yes_no']}, 'junior_kx_3down_22_src02': {'order': 2, 'operation': 'junior_kx_3down_22_src02', 'source_anchor_id': 'junior_high_math_jh_3_down_2-2_example_001_002', 'skill_id': 'jh_數學3下_UnderstandingProbability', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number']}, 'junior_kx_3down_22_src03': {'order': 3, 'operation': 'junior_kx_3down_22_src03', 'source_anchor_id': 'junior_high_math_jh_3_down_2-2_in_class_practice_002_003', 'skill_id': 'jh_數學3下_UnderstandingProbability', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number']}, 'junior_kx_3down_22_src04': {'order': 4, 'operation': 'junior_kx_3down_22_src04', 'source_anchor_id': 'junior_high_math_jh_3_down_2-2_example_002_004', 'skill_id': 'jh_數學3下_UnderstandingProbability', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number']}, 'junior_kx_3down_22_src05': {'order': 5, 'operation': 'junior_kx_3down_22_src05', 'source_anchor_id': 'junior_high_math_jh_3_down_2-2_in_class_practice_003_005', 'skill_id': 'jh_數學3下_UnderstandingProbability', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number']}, 'junior_kx_3down_22_src06': {'order': 6, 'operation': 'junior_kx_3down_22_src06', 'source_anchor_id': 'junior_high_math_jh_3_down_2-2_example_003_006', 'skill_id': 'jh_數學3下_UnderstandingProbability', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number']}, 'junior_kx_3down_22_src07': {'order': 7, 'operation': 'junior_kx_3down_22_src07', 'source_anchor_id': 'junior_high_math_jh_3_down_2-2_in_class_practice_004_007', 'skill_id': 'jh_數學3下_UnderstandingProbability', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no', 'A_B_C']}, 'junior_kx_3down_22_src08': {'order': 8, 'operation': 'junior_kx_3down_22_src08', 'source_anchor_id': 'junior_high_math_jh_3_down_2-2_in_class_practice_005_008', 'skill_id': 'jh_數學3下_UnderstandingProbability', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number']}, 'junior_kx_3down_22_src09': {'order': 9, 'operation': 'junior_kx_3down_22_src09', 'source_anchor_id': 'junior_high_math_jh_3_down_2-2_example_004_009', 'skill_id': 'jh_數學3下_UnderstandingProbability', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number']}, 'junior_kx_3down_22_src10': {'order': 10, 'operation': 'junior_kx_3down_22_src10', 'source_anchor_id': 'junior_high_math_jh_3_down_2-2_in_class_practice_006_010', 'skill_id': 'jh_數學3下_UnderstandingProbability', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number']}, 'junior_kx_3down_22_src11': {'order': 11, 'operation': 'junior_kx_3down_22_src11', 'source_anchor_id': 'junior_high_math_jh_3_down_2-2_in_class_practice_007_011', 'skill_id': 'jh_數學3下_TreeDiagram', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number']}, 'junior_kx_3down_22_src12': {'order': 12, 'operation': 'junior_kx_3down_22_src12', 'source_anchor_id': 'junior_high_math_jh_3_down_2-2_in_class_practice_008_012', 'skill_id': 'jh_數學3下_TreeDiagram', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number']}, 'junior_kx_3down_22_src13': {'order': 13, 'operation': 'junior_kx_3down_22_src13', 'source_anchor_id': 'junior_high_math_jh_3_down_2-2_example_005_013', 'skill_id': 'jh_數學3下_TreeDiagram', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no', 'A_B_C', 'number', 'number']}, 'junior_kx_3down_22_src14': {'order': 14, 'operation': 'junior_kx_3down_22_src14', 'source_anchor_id': 'junior_high_math_jh_3_down_2-2_in_class_practice_009_014', 'skill_id': 'jh_數學3下_TreeDiagram', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number']}, 'junior_kx_3down_22_src15': {'order': 15, 'operation': 'junior_kx_3down_22_src15', 'source_anchor_id': 'junior_high_math_jh_3_down_2-2_example_006_015', 'skill_id': 'jh_數學3下_TreeDiagram', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number']}, 'junior_kx_3down_22_src16': {'order': 16, 'operation': 'junior_kx_3down_22_src16', 'source_anchor_id': 'junior_high_math_jh_3_down_2-2_in_class_practice_010_016', 'skill_id': 'jh_數學3下_TreeDiagram', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number']}, 'junior_kx_3down_22_src17': {'order': 17, 'operation': 'junior_kx_3down_22_src17', 'source_anchor_id': 'junior_high_math_jh_3_down_2-2_example_007_017', 'skill_id': 'jh_數學3下_TreeDiagram', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'A_B_C', 'number']}, 'junior_kx_3down_22_src18': {'order': 18, 'operation': 'junior_kx_3down_22_src18', 'source_anchor_id': 'junior_high_math_jh_3_down_2-2_in_class_practice_011_018', 'skill_id': 'jh_數學3下_TreeDiagram', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number']}, 'junior_kx_3down_22_src19': {'order': 19, 'operation': 'junior_kx_3down_22_src19', 'source_anchor_id': 'junior_high_math_jh_3_down_2-2_in_class_practice_012_019', 'skill_id': 'jh_數學3下_UnderstandingProbability', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, 'junior_kx_3down_22_src20': {'order': 20, 'operation': 'junior_kx_3down_22_src20', 'source_anchor_id': 'junior_high_math_jh_3_down_2-2_in_class_practice_013_020', 'skill_id': 'jh_數學3下_UnderstandingProbability', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, 'junior_kx_3down_22_src21': {'order': 21, 'operation': 'junior_kx_3down_22_src21', 'source_anchor_id': 'junior_high_math_jh_3_down_2-2_in_class_practice_014_021', 'skill_id': 'jh_數學3下_TreeDiagram', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, 'junior_kx_3down_22_src22': {'order': 22, 'operation': 'junior_kx_3down_22_src22', 'source_anchor_id': 'junior_high_math_jh_3_down_2-2_exercise_001_022', 'skill_id': 'jh_數學3下_UnderstandingProbability', 'stage': 'assessment', 'assessment_position': 1, 'grading': 'objective', 'modes': ['number', 'number']}, 'junior_kx_3down_22_src23': {'order': 23, 'operation': 'junior_kx_3down_22_src23', 'source_anchor_id': 'junior_high_math_jh_3_down_2-2_exercise_002_023', 'skill_id': 'jh_數學3下_UnderstandingProbability', 'stage': 'assessment', 'assessment_position': 2, 'grading': 'objective', 'modes': ['number', 'number']}, 'junior_kx_3down_22_src24': {'order': 24, 'operation': 'junior_kx_3down_22_src24', 'source_anchor_id': 'junior_high_math_jh_3_down_2-2_exercise_003_024', 'skill_id': 'jh_數學3下_UnderstandingProbability', 'stage': 'assessment', 'assessment_position': 3, 'grading': 'objective', 'modes': ['number', 'number']}, 'junior_kx_3down_22_src25': {'order': 25, 'operation': 'junior_kx_3down_22_src25', 'source_anchor_id': 'junior_high_math_jh_3_down_2-2_exercise_004_025', 'skill_id': 'jh_數學3下_TreeDiagram', 'stage': 'assessment', 'assessment_position': 4, 'grading': 'objective', 'modes': ['A_B_C', 'number']}, 'junior_kx_3down_22_src26': {'order': 26, 'operation': 'junior_kx_3down_22_src26', 'source_anchor_id': 'junior_high_math_jh_3_down_2-2_exercise_005_026', 'skill_id': 'jh_數學3下_TreeDiagram', 'stage': 'assessment', 'assessment_position': 5, 'grading': 'objective', 'modes': ['number', 'number']}, 'junior_kx_3down_22_src27': {'order': 27, 'operation': 'junior_kx_3down_22_src27', 'source_anchor_id': 'junior_high_math_jh_3_down_2-2_exercise_006_027', 'skill_id': 'jh_數學3下_TreeDiagram', 'stage': 'assessment', 'assessment_position': 6, 'grading': 'objective', 'modes': ['yes_no', 'yes_no', 'A_B_C', 'A_B_C']}}
# Host integration: metadata derived from exact abstract contract, no raw source.
import json as _host_json
import re as _host_re
import base64 as _host_b64
import hashlib as _host_sha
import random as _host_random

OPERATIONS={k:v["order"] for k,v in FORMAL.items()}
_HOST_BY_ORDER={v["order"]:v for v in FORMAL.values()}
SKILLS=tuple(dict.fromkeys(v["skill_id"] for v in FORMAL.values()))
def anchor(order):return _HOST_BY_ORDER[order]["source_anchor_id"]
def skill_for(order):return _HOST_BY_ORDER[order]["skill_id"]
def stage(order):return _HOST_BY_ORDER[order]["stage"]
def mastery_for(order):return _HOST_BY_ORDER[order]["operation"]
def _host_tex(s):
    return _host_re.sub(r"\$([^$]+)\$",lambda m:r"\("+m.group(1)+r"\)",s)
def generate(order,seed):
    row=_HOST_BY_ORDER[order]
    raw=_raw_generate(order,seed)
    if (raw["component_id"],raw["skill_id"],raw["problem_type_id"])!=(anchor(order),skill_for(order),row["operation"]):raise ValueError("source_binding_mismatch")
    stem=_host_tex(raw["question_text"])
    if order in (13,25):
        # The three original diagram labels are already visible on the graphic;
        # don't force a phone student to scroll through three redundant statements.
        stem="\n".join(line for line in stem.splitlines() if not _host_re.match(r"^\s*[ABC]\.\s*圖\s*[ABC]\s*是正確",line))
    raw_parts=raw["answer_contract"]["parts"]
    if len(raw_parts)!=len(row["modes"]):raise ValueError("part_count_mismatch")
    parts=[]
    labels={int(m.group(1)):m.group(2).strip() for m in _host_re.finditer(r"(?m)^\s*[（(](\d+)[)）]\s*([^\n]+)",stem)}
    for idx,(part,mode) in enumerate(zip(raw_parts,row["modes"]),1):
        key="part_"+str(idx)
        if part.get("key")!=key:raise ValueError("part_key_mismatch")
        label=_host_tex(part.get("label") or part.get("prompt") or labels.get(idx) or "作答")
        part=dict(part,key=key,label=label,mode=mode)
        part.pop("correct_answer",None);part.pop("expected_answer",None)
        if mode in ("A_B_C","A_B_C_D","yes_no"):
            part["choices"]={"A_B_C":["A","B","C"],"A_B_C_D":["A","B","C","D"],"yes_no":["是","否"]}[mode]
            part.update(input_type="select",checker="text_short_checker",equivalence_type="normalized_string")
        elif mode=="expression":
            part.update(input_type="text",checker="expression_equivalence_checker",equivalence_type="expression_equivalence")
        else:
            part.update(input_type="number",checker="rational_checker",equivalence_type="numeric_equivalence")
        parts.append(part)
    answer=dict(raw["answer"])
    if set(answer)!={p["key"] for p in parts}:raise ValueError("answer_keys")
    sol=raw.get("reference_solution") or []
    if isinstance(sol,str):sol=[sol]
    payload=dict(question=stem,question_text=stem,domain_key=DOMAIN_KEY,source_kind=row["stage"],stage=row["stage"],assessment_position=row["assessment_position"],source_order=order,grading=row["grading"],reference_visibility="after_grade",input_mapping={p["key"]:p["label"] for p in parts},visual_spec=None,correct_answer=answer,answer=answer,component_id=anchor(order),problem_type_id=row["operation"],skill_id=skill_for(order),answer_type="multi_part",presentation_mode="multiple_inputs",variation_available=True,handwriting_allowed=True,answer_contract=dict(answer_type="multi_part",checker="multi_part_answer_checker",grading=row["grading"],presentation_mode="multiple_inputs",parts=parts),reference_solution=[_host_tex(t) if isinstance(t,str) else t for t in sol])
    fig=[]
    for item in raw.get("figures") or []:
        if not isinstance(item,dict):raise ValueError("unsupported figure")
        svg=item.get("svg")
        if not svg:
            uri=item.get("image_base64")
            if uri and uri.startswith("data:image/svg+xml;base64,"):svg=_host_b64.b64decode(uri.split(",",1)[1],validate=True).decode("utf8")
        if svg:
            # Retain the actual labels of separately generated figure choices/groups.
            # The combined image must show A/B/C or first/second group, not just repeat unlabeled diagrams.
            heading=item.get("title") or item.get("label") or ""
            if heading and (len(raw.get("figures") or [])>1 or item.get("label")):
                from xml.sax.saxutils import escape
                from xml.etree import ElementTree as ET
                r=ET.fromstring(svg); x,y,w,h=map(float,r.attrib["viewBox"].split())
                heading_svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:g} 40" width="{w:g}" height="40"><text x="{w/2:g}" y="28" text-anchor="middle" font-size="16" font-weight="bold">{escape(str(heading))}</text></svg>'
                fig.append({"svg":heading_svg})
            fig.append({"svg":svg})
    if not fig:fig=[{"svg":v} for v in raw.get("svgs") or [] if v]
    if not fig:
        visual=raw.get("visual") or {}
        uri=visual.get("image_base64") or visual.get("data_url") or raw.get("image_base64")
        if uri and uri.startswith("data:image/svg+xml;base64,"):fig=[{"svg":_host_b64.b64decode(uri.split(",",1)[1],validate=True).decode("utf8")}]
    if fig:
        from core.junior_generated_visual import data_url
        payload["image_base64"]=data_url(fig)
        payload["visual_spec"]={"kind":"image","placement":"stem","handwriting_allowed":True,"alt":"本題原創示意圖","choice_panels":any(p["mode"] in ("A_B_C","A_B_C_D") for p in parts)}
    return payload
def build(*,seed,domain_operation,constraints=None):
    if domain_operation not in OPERATIONS:raise ValueError("unknown operation")
    if seed is None:seed=_host_random.SystemRandom().getrandbits(32)
    if not isinstance(seed,int) or isinstance(seed,bool):raise ValueError("seed must be int")
    payload=generate(OPERATIONS[domain_operation],seed)
    return {"domain_operation":domain_operation,"answer":payload["answer"],"givens":{"seed":seed,"source_anchor_id":payload["component_id"]},"generation_fingerprint":_host_sha.sha256((str(domain_operation)+"|"+str(seed)).encode()).hexdigest()}
def validate(envelope,*,constraints=None):
    try:return build(seed=envelope["givens"]["seed"],domain_operation=envelope["domain_operation"],constraints=constraints)==envelope
    except (KeyError,TypeError,ValueError,AttributeError):return False
def adapt(matrix,*,domain_operation,**_):
    if not isinstance(matrix,dict) or matrix.get("domain_operation")!=domain_operation or not validate(matrix):raise ValueError("wrong_operation_or_candidate_envelope")
    return generate(OPERATIONS[domain_operation],matrix["givens"]["seed"])
def reviewed_order(row):
    from core.junior_kangxuan_originals import entry_for_junior_reviewed_row
    if (row.source_curriculum,row.source_volume,row.source_chapter,row.source_section)!=SCOPE:return None
    try:
        src=_host_json.loads(row.notes or "{}")["question_anchor"];n=src["source_order"]
        if src["publisher"]=="kangxuan" and src["anchor_id"]==anchor(n) and row.skill_id==skill_for(n) and entry_for_junior_reviewed_row(row):return n
    except (KeyError,ValueError,TypeError):return None
    return None
def resolve_catalog(rows):
    mapped={}
    for row in rows:
        n=reviewed_order(row)
        if n is None or n in mapped:return {}
        mapped[n]=row.id
    if set(mapped)!=set(OPERATIONS.values()):return {}
    return {anchor(n):dict(textbook_example_id=mapped[n],source_anchor_id=anchor(n),skill_id=skill_for(n),operation=mastery_for(n),mastery_type=mastery_for(n),stage=stage(n),worksheet_order=_HOST_BY_ORDER[n]["assessment_position"],graded=True) for n in sorted(mapped)}


from . import workbook_adapter as _workbook_adapter
WORKBOOK_OPERATIONS = dict(_workbook_adapter.BINDINGS)
_legacy_build, _legacy_validate, _legacy_adapt = build, validate, adapt
def build(seed,domain_operation,constraints=None):
    if domain_operation in WORKBOOK_OPERATIONS:return _workbook_adapter.build(seed=seed,domain_operation=domain_operation,constraints=constraints)
    return _legacy_build(seed=seed,domain_operation=domain_operation,constraints=constraints)
def validate(matrix):
    if matrix.get("domain_operation") in WORKBOOK_OPERATIONS:return _workbook_adapter.validate(matrix)
    return _legacy_validate(matrix)
def adapt(matrix,*,domain_operation,**kwargs):
    if domain_operation in WORKBOOK_OPERATIONS:return _workbook_adapter.adapt(matrix,domain_operation=domain_operation,**kwargs)
    return _legacy_adapt(matrix,domain_operation=domain_operation,**kwargs)
