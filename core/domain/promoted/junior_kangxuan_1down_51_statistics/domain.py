# -*- coding: utf-8 -*-
"""Gencode V3 candidate: 國中數學1下 5-1 統計圖表與資料分析 (36 formal operations, orders 4-39).

Pure Python stdlib, seeded, exact ``fractions.Fraction`` arithmetic, original data.
The three prerequisite diagnostics (orders 1-3) are excluded from the catalog.

Public API
----------
DOMAIN_KEY, FORMAL, resolve_catalog(), generate(order_or_operation, seed),
reference_grade(payload, answers), student_view(payload)

Payload shape (all JSON serializable)
-------------------------------------
Student-facing keys (``STUDENT_KEYS``): question_text, parts, tables, figures.
  parts[]   : id, label, input_type (number | single_choice | drawing), answer_type
              (number | single_choice | boolean | reference_only), graded, and
              ``choices`` [{id, label}] for single_choice (ordinary real choices; booleans
              are 正確/錯誤 choices, never typed text), optional ``unit``.
  tables[]  : true table_data {id, title, columns, rows}.
  figures[] : generated inline SVG ({kind: "inline_svg", svg}); no answer is drawn on them.
Hidden / post-submit keys: answer_contract, correct_answer, solution,
  reference_drawings (ungraded drawing references, reveal == "after_submit"),
  audit_data (raw generated data for independent tests), reference_notes (only op 39).

answer_contract = {checker: "multi_part_answer_checker", parts: [graded...], reference_only}
  graded part = {id, expected, checker, required_form, points}

PROPOSED HOST SHAPES (nothing here assumes the host already supports them):
  * top-level checker name ``multi_part_answer_checker`` (as requested by the task).
  * per-part checker names ``number_equivalent`` (expected is a canonical Fraction string;
    integer / finite decimal / fraction input of equal value is correct) and
    ``choice_id_exact`` (expected is the id of the correct choice).
  * part input_type ``drawing`` / answer_type ``reference_only`` is NOT graded; no
    drawing grader exists or is pretended. Pure drawing operations (9, 12) have an empty
    graded list; free-text reasons (op 39) are reference-only, not auto-graded.
``reference_grade`` below is a self-contained reference implementation of these checkers.
"""
from __future__ import annotations

import html
import math
import random
import re
import unicodedata
from fractions import Fraction

DOMAIN_KEY = "junior_kangxuan_1down_51"
OP_PREFIX = "junior_kx_1down_51_src"
STUDENT_KEYS = ("question_text", "parts", "tables", "figures")

SKILLS = {
    "C": "jh_數學1下_StatisticalChartsInDailyLife",
    "G": "jh_數學1下_GroupedFrequencyDistributionAndCharts",
    "M": "jh_數學1下_MeanMedianAndMode",
}

# (order, skill, stage, assessment_position, source_kind)
_SPEC = [
    (4, "C", "advanced", None, "in_class_practice"),
    (5, "C", "advanced", None, "in_class_practice"),
    (6, "C", "advanced", None, "in_class_practice"),
    (7, "C", "advanced", None, "in_class_practice"),
    (8, "G", "advanced", None, "in_class_practice"),
    (9, "G", "advanced", None, "in_class_practice"),
    (10, "G", "basic", None, "textbook_example"),
    (11, "G", "advanced", None, "in_class_practice"),
    (12, "G", "advanced", None, "in_class_practice"),
    (13, "G", "basic", None, "textbook_example"),
    (14, "G", "advanced", None, "in_class_practice"),
    (15, "M", "advanced", None, "in_class_practice"),
    (16, "M", "advanced", None, "in_class_practice"),
    (17, "M", "basic", None, "textbook_example"),
    (18, "M", "advanced", None, "in_class_practice"),
    (19, "M", "basic", None, "textbook_example"),
    (20, "M", "advanced", None, "in_class_practice"),
    (21, "M", "basic", None, "textbook_example"),
    (22, "M", "advanced", None, "in_class_practice"),
    (23, "M", "basic", None, "textbook_example"),
    (24, "M", "advanced", None, "in_class_practice"),
    (25, "M", "basic", None, "textbook_example"),
    (26, "M", "advanced", None, "in_class_practice"),
    (27, "M", "basic", None, "textbook_example"),
    (28, "M", "advanced", None, "in_class_practice"),
    (29, "M", "basic", None, "textbook_example"),
    (30, "M", "advanced", None, "in_class_practice"),
    (31, "G", "basic", None, "concept_check"),
    (32, "M", "basic", None, "concept_check"),
    (33, "M", "basic", None, "concept_check"),
    (34, "M", "basic", None, "concept_check"),
    (35, "G", "assessment", 1, "section_assessment"),
    (36, "G", "assessment", 2, "section_assessment"),
    (37, "M", "assessment", 3, "section_assessment"),
    (38, "M", "assessment", 4, "section_assessment"),
    (39, "M", "assessment", 5, "challenge"),
]
_GRADING = {6: "mixed_objective_reference", 35: "mixed_objective_reference",
            39: "mixed_objective_reference", 9: "reference_only", 12: "reference_only"}
_ANCHOR_PREFIX = {"in_class_practice": "in_class_practice", "concept_check": "in_class_practice",
                  "textbook_example": "example", "section_assessment": "exercise",
                  "challenge": "exercise"}


def operation_id(order):
    return f"{OP_PREFIX}{int(order):02d}"


def _build_formal():
    counters = {"in_class_practice": 3, "example": 0, "exercise": 0}  # orders 1-3 used 3 in-class anchors
    formal = {}
    for order, sk, stage, pos, kind in _SPEC:
        pre = _ANCHOR_PREFIX[kind]
        counters[pre] += 1
        formal[operation_id(order)] = {
            "operation": operation_id(order),
            "order": order,
            "source_anchor_id": f"junior_high_math_jh_1_down_5-1_{pre}_{counters[pre]:03d}_{order:03d}",
            "skill_id": SKILLS[sk],
            "stage": stage,
            "assessment_position": pos,
            "source_kind": kind,
            "grading_mode": _GRADING.get(order, "objective"),
        }
    return formal


FORMAL = _build_formal()
_BY_ORDER = {v["order"]: k for k, v in FORMAL.items()}


def resolve_catalog(order_or_operation=None):
    """Catalog of the 36 formal operations (prerequisite diagnostics are excluded)."""
    if order_or_operation is not None:
        return dict(FORMAL[_BY_ORDER[_resolve_order(order_or_operation)]])
    ops = [dict(FORMAL[_BY_ORDER[o]]) for o in sorted(_BY_ORDER)]
    return {"domain_key": DOMAIN_KEY, "operations": ops, "operation_count": len(ops),
            "excluded_prerequisite_diagnostic_orders": [1, 2, 3]}


def _resolve_order(x):
    if isinstance(x, bool):
        raise TypeError("order_or_operation must be int or str")
    if isinstance(x, str):
        s = x.strip()
        if s in FORMAL:
            return FORMAL[s]["order"]
        if s.isdigit():
            x = int(s)
        else:
            raise KeyError(f"unknown operation {x!r}")
    if not isinstance(x, int):
        raise TypeError("order_or_operation must be int or str")
    if x in (1, 2, 3):
        raise ValueError("prerequisite_diagnostic orders 1-3 are excluded from the catalog")
    if x not in _BY_ORDER:
        raise ValueError(f"order {x} is not a formal operation (4-39)")
    return x


# ----------------------------------------------------------------- number helpers
def fmt(x):
    """Exact display: integer, finite decimal, else a/b."""
    x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    d = x.denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    if d != 1:
        return f"{x.numerator}/{x.denominator}"
    k = 1
    while (x * 10 ** k).denominator != 1:
        k += 1
    n = int(x * 10 ** k)
    neg = n < 0
    s = str(abs(n)).rjust(k + 1, "0")
    s = (s[:-k] + "." + s[-k:]).rstrip("0").rstrip(".")
    return ("-" if neg else "") + s


def _median(xs):
    s = sorted(xs)
    n = len(s)
    if n % 2:
        return Fraction(s[n // 2])
    return Fraction(s[n // 2 - 1] + s[n // 2], 2)


def _expand(vals, counts):
    return [v for v, c in zip(vals, counts) for _ in range(c)]


def _partition(rng, total, k, lo=1):
    extra = total - k * lo
    bars = sorted(rng.sample(range(extra + k - 1), k - 1))
    res, prev = [], -1
    for x in bars:
        res.append(x - prev - 1 + lo)
        prev = x
    res.append(extra + k - 2 - prev + lo)
    return res


def _idx(seed, order, space):
    return (int(seed) * 1000003 + order) % space


_N_SET = (20, 25, 40, 50)  # totals that give finite-decimal means

# ----------------------------------------------------------------- class intervals
RULE = "分組規則：各組包含下限、不含上限；最後一組同時包含下限與最高邊界（上限）。"


def _edges(start, width, n):
    return [start + width * i for i in range(n + 1)]


def _label(edges, i):
    lo, hi = edges[i], edges[i + 1]
    if i == len(edges) - 2:
        return f"{fmt(lo)}以上{fmt(hi)}以下"
    return f"{fmt(lo)}以上未滿{fmt(hi)}"


def _labels(edges):
    return [_label(edges, i) for i in range(len(edges) - 1)]


def _mids(edges):
    return [Fraction(edges[i] + edges[i + 1], 2) for i in range(len(edges) - 1)]


def _gi(v, edges):
    n = len(edges) - 1
    for i in range(n):
        if edges[i] <= v < edges[i + 1] or (i == n - 1 and v == edges[-1]):
            return i
    raise ValueError("value outside classes")


def _group_at(freqs, pos):
    acc = 0
    for i, f in enumerate(freqs):
        acc += f
        if pos <= acc:
            return i
    raise ValueError


def _median_group(freqs):
    n = sum(freqs)
    g1, g2 = _group_at(freqs, (n + 1) // 2), _group_at(freqs, n // 2 + 1)
    return g1 if g1 == g2 else None


def _wmean(xs, fs):
    return sum(Fraction(x) * f for x, f in zip(xs, fs)) / sum(fs)


# ----------------------------------------------------------------- contexts
CAT_THEMES = [
    ("班上同學最喜歡的水果", ["蘋果", "香蕉", "芭樂", "葡萄", "芒果", "西瓜", "柳丁", "鳳梨"], "人數"),
    ("社團活動選填人數", ["籃球", "羽球", "合唱", "美術", "棋藝", "科學", "攝影", "烘焙"], "人數"),
    ("上學的交通方式", ["步行", "腳踏車", "公車", "捷運", "機車", "汽車", "校車", "滑板車"], "人數"),
    ("午餐飲料票選", ["紅茶", "綠茶", "豆漿", "牛奶", "柚子茶", "麥茶", "檸檬汁", "氣泡水"], "杯數"),
    ("圖書館借閱類別", ["小說", "漫畫", "科普", "歷史", "詩集", "雜誌", "傳記", "旅遊"], "本數"),
]
_HCTX = [("某班數學小考成績", "分數（分）"), ("七年級學生一分鐘跳繩次數", "次數（下）"),
         ("學生每週運動時間", "時間（分鐘）"), ("社區居民每日步行時間", "時間（分鐘）")]
_DCTX = [("每位學生一個月借閱的書本數", "本數"), ("每位學生家中飼養的寵物數", "寵物數"),
         ("每次投籃練習的進球數", "進球數"), ("每戶家庭擁有的手機數", "手機數")]
_LINE_THEMES = [
    ("三間書店每月營業額", "{}月", "月份", "營業額（萬元）", ["晨光書店", "星河書店", "木棉書店", "青禾書店"]),
    ("三個城市每月平均氣溫", "{}月", "月份", "氣溫（°C）", ["海港市", "山城市", "平原市", "湖畔市"]),
    ("三個班級每週平均閱讀時間", "第{}週", "週次", "分鐘", ["甲班", "乙班", "丙班", "丁班"]),
]
_ROWPAIRS = [("男生", "女生"), ("七年級", "八年級"), ("住宿生", "通學生"), ("甲班", "乙班")]
_NUM_FORM = "整數、有限小數或分數皆可（數值相等即正確）"

# ----------------------------------------------------------------- SVG helpers
_L, _R, _T, _BT = 84, 550, 68, 280
_COL = ["#2b6cb0", "#c05621", "#2f855a", "#805ad5", "#b83280", "#718096"]


def _e(s):
    return html.escape(str(s), quote=True)


def _wrap(title, body, w=580, h=350):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-label="{_e(title)}" font-family="sans-serif" font-size="22">'
            f'<rect width="{w}" height="{h}" fill="#ffffff"/>{body}</svg>')


def _step(mx):
    return 1 if mx <= 8 else (2 if mx <= 16 else (5 if mx <= 45 else 10))


def _ymax(mx, step):
    return (int(mx) // step + 1) * step


def _Y(v, ymax):
    return _BT - (_BT - _T) * float(v) / ymax


def _axes(title, ymax, step, xlabel, ylabel):
    mid = (_L + _R) // 2
    ym = (_T + _BT) // 2
    out = [f'<text x="{mid}" y="27" text-anchor="middle" font-size="24" font-weight="bold">{_e(title)}</text>']
    v = 0
    while v <= ymax:
        y = _Y(v, ymax)
        out.append(f'<line x1="{_L}" y1="{y:.1f}" x2="{_R}" y2="{y:.1f}" stroke="#cbd5e0" stroke-width="1"/>')
        out.append(f'<text x="{_L - 6}" y="{y + 6:.1f}" font-size="19" text-anchor="end">{v}</text>')
        v += step
    out.append(f'<line x1="{_L}" y1="{_T}" x2="{_L}" y2="{_BT}" stroke="#2d3748" stroke-width="1.5"/>')
    out.append(f'<line x1="{_L}" y1="{_BT}" x2="{_R}" y2="{_BT}" stroke="#2d3748" stroke-width="1.5"/>')
    out.append(f'<text x="16" y="{ym}" text-anchor="middle" transform="rotate(-90 16 {ym})">{_e(ylabel)}</text>')
    out.append(f'<text x="{mid}" y="339" text-anchor="middle">{_e(xlabel)}</text>')
    return "".join(out)


def _bar_svg(title, cats, vals, xlabel, ylabel):
    step = _step(max(vals))
    ymax = _ymax(max(vals), step)
    n = len(cats)
    slot = (_R - _L) / n
    bw = slot * 0.56
    body = _axes(title, ymax, step, xlabel, ylabel)
    for i, (c, v) in enumerate(zip(cats, vals)):
        cx = _L + slot * (i + 0.5)
        y = _Y(v, ymax)
        body += (f'<rect x="{cx - bw / 2:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{_BT - y:.1f}" '
                 f'fill="#63b3ed" stroke="#2c5282"/>')
        body += f'<text x="{cx:.1f}" y="{_BT + 24}" text-anchor="middle">{_e(c)}</text>'
    return _wrap(title, body)


def _hist_svg(title, edges, freqs, xlabel, ylabel, blank=False):
    step = _step(max(freqs))
    ymax = _ymax(max(freqs), step)
    n = len(freqs)
    slot = (_R - _L) / n
    body = _axes(title, ymax, step, xlabel, ylabel)
    for i in range(n + 1):
        body += f'<text x="{_L + slot * i:.1f}" y="{_BT + 24}" text-anchor="middle">{_e(fmt(edges[i]))}</text>'
    if not blank:
        for i, f in enumerate(freqs):
            y = _Y(f, ymax)
            body += (f'<rect x="{_L + slot * i:.1f}" y="{y:.1f}" width="{slot:.1f}" height="{_BT - y:.1f}" '
                     f'fill="#90cdf4" stroke="#1a365d"/>')
    return _wrap(title, body)


def _poly_svg(title, xlabels, series, xlabel, ylabel, blank=False, scale_max=None):
    mx = scale_max if scale_max is not None else max(v for _, vs in series for v in vs)
    step = _step(mx)
    ymax = _ymax(mx, step)
    n = len(xlabels)
    slot = (_R - _L) / n
    body = _axes(title, ymax, step, xlabel, ylabel)
    for i, lab in enumerate(xlabels):
        body += f'<text x="{_L + slot * (i + 0.5):.1f}" y="{_BT + 24}" text-anchor="middle">{_e(lab)}</text>'
    if not blank:
        dashes = ["", "6 3", "2 3"]
        for j, (name, vs) in enumerate(series):
            col = _COL[j % len(_COL)]
            pts = " ".join(f"{_L + slot * (i + 0.5):.1f},{_Y(v, ymax):.1f}" for i, v in enumerate(vs))
            dash = f' stroke-dasharray="{dashes[j % 3]}"' if dashes[j % 3] else ""
            body += f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2.2"{dash}/>'
            for i, v in enumerate(vs):
                body += (f'<circle cx="{_L + slot * (i + 0.5):.1f}" cy="{_Y(v, ymax):.1f}" r="3.5" fill="{col}"/>')
            if len(series) > 1:
                lx = _L + j * 153
                body += (f'<line x1="{lx}" y1="49" x2="{lx + 26}" y2="49" stroke="{col}" stroke-width="2.2"{dash}/>'
                         f'<text x="{lx + 32}" y="55" font-size="19">{_e(name)}</text>')
    return _wrap(title, body)


def _pie_svg(title, labels, fracs):
    cx, cy, r = 148, 183, 120
    ang = -math.pi / 2
    body = f'<text x="290" y="27" text-anchor="middle" font-size="24" font-weight="bold">{_e(title)}</text>'
    for i, (lab, f) in enumerate(zip(labels, fracs)):
        a2 = ang + 2 * math.pi * float(f)
        x1, y1 = cx + r * math.cos(ang), cy + r * math.sin(ang)
        x2, y2 = cx + r * math.cos(a2), cy + r * math.sin(a2)
        large = 1 if f > Fraction(1, 2) else 0
        body += (f'<path d="M {cx} {cy} L {x1:.2f} {y1:.2f} A {r} {r} 0 {large} 1 {x2:.2f} {y2:.2f} Z" '
                 f'fill="{_COL[i % len(_COL)]}" fill-opacity="0.45" stroke="#2d3748"/>')
        ly = 65 + i * 43
        body += (f'<rect x="294" y="{ly - 16}" width="21" height="21" fill="{_COL[i % len(_COL)]}" fill-opacity="0.45" stroke="#2d3748"/>'
                 f'<text x="324" y="{ly}" font-size="20">{_e(lab)} {fmt(f * 100)}%（{fmt(f * 360)}°）</text>')
        ang = a2
    return _wrap(title, body)


def _pie_blank_svg(title):
    cx, cy, r = 290, 185, 115
    body = (f'<text x="290" y="27" text-anchor="middle" font-size="24" font-weight="bold">{_e(title)}</text>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="#2d3748"/>'
            f'<line x1="{cx}" y1="{cy}" x2="{cx}" y2="{cy - r}" stroke="#2d3748"/>'
            f'<circle cx="{cx}" cy="{cy}" r="3" fill="#2d3748"/>'
            f'<text x="290" y="338" font-size="20" text-anchor="middle">請由圓心向上的半徑起，順時針依序畫出各扇形</text>')
    return _wrap(title, body)


def _fig(fid, title, svg):
    return {"id": fid, "title": title, "kind": "inline_svg", "alt": title, "svg": svg}


def _ref(rid, label, svg):
    return {"id": rid, "label": label, "kind": "inline_svg", "svg": svg,
            "reveal": "after_submit", "graded": False}


def _table(tid, title, columns, rows):
    return {"id": tid, "title": title, "columns": [str(c) for c in columns],
            "rows": [[str(c) for c in r] for r in rows]}


def _freq_table(tid, title, edges, freqs, head="人數"):
    rows = [[lab, f] for lab, f in zip(_labels(edges), freqs)] + [["合計", sum(freqs)]]
    return _table(tid, title, ["組別", head], rows)


# ----------------------------------------------------------------- part builder
class _B:
    def __init__(self):
        self.parts, self.graded, self.correct = [], [], {}

    def num(self, pid, label, value, unit=""):
        value = Fraction(value)
        p = {"id": pid, "label": label, "input_type": "number", "answer_type": "number", "graded": True}
        if unit:
            p["unit"] = unit
        self.parts.append(p)
        self.graded.append({"id": pid, "expected": str(value), "checker": "number_equivalent",
                            "required_form": _NUM_FORM, "points": 1})
        self.correct[pid] = fmt(value) + unit

    def choice(self, pid, label, options, idx, answer_type="single_choice"):
        choices = [{"id": chr(65 + i), "label": str(o)} for i, o in enumerate(options)]
        self.parts.append({"id": pid, "label": label, "input_type": "single_choice",
                           "answer_type": answer_type, "choices": choices, "graded": True})
        self.graded.append({"id": pid, "expected": choices[idx]["id"], "checker": "choice_id_exact",
                            "required_form": "選擇其中一個選項", "points": 1})
        self.correct[pid] = choices[idx]["label"]

    def tf(self, pid, label, truth):
        self.choice(pid, label, ["正確", "錯誤"], 0 if truth else 1, answer_type="boolean")

    def draw(self, pid, label):
        self.parts.append({"id": pid, "label": label, "input_type": "drawing",
                           "answer_type": "reference_only", "graded": False})
        self.correct[pid] = "作圖題不自動評分；送出後請對照參考圖（reference_drawings）。"


def _finish(order, seed, b, q, solution, audit, tables=None, figures=None, refs=None, notes=None):
    meta = FORMAL[operation_id(order)]
    payload = {
        "domain_key": DOMAIN_KEY,
        "operation": meta["operation"],
        "order": order,
        "seed": seed,
        "source_anchor_id": meta["source_anchor_id"],
        "skill_id": meta["skill_id"],
        "stage": meta["stage"],
        "assessment_position": meta["assessment_position"],
        "grading_mode": meta["grading_mode"],
        "question_text": q,
        "parts": b.parts,
        "tables": tables or [],
        "figures": figures or [],
        "answer_contract": {"checker": "multi_part_answer_checker", "parts": b.graded,
                            "reference_only": not b.graded},
        "correct_answer": b.correct,
        "solution": solution,
        "reference_drawings": refs or [],
        "audit_data": audit,
    }
    if notes:
        payload["reference_notes"] = notes
    return payload


# ----------------------------------------------------------------- generators
def _g04(rng, seed):
    title, pool, unit = rng.choice(CAT_THEMES)
    k = rng.choice((5, 6))
    cats = rng.sample(pool, k)
    vals = [2 * x for x in rng.sample(range(2, 15), k)]
    rank = sorted(range(k), key=lambda i: -vals[i])
    b = _B()
    for r in range(3):
        b.choice(f"part_{r + 1}", f"第{r + 1}名是哪一類？", cats, rank[r])
    q = f"下圖是「{title}」的長條圖，縱軸表示{unit}。請依{unit}由多到少，選出前三名。"
    sol = "；".join(f"第{r + 1}名：{cats[rank[r]]}（{vals[rank[r]]}）" for r in range(3))
    fig = _fig("fig_1", title, _bar_svg(title, cats, vals, "類別", unit))
    return _finish(4, seed, b, q, sol, {"cats": cats, "vals": vals}, figures=[fig])


def _g05(rng, seed):
    title, fx, xl, yl, pool = rng.choice(_LINE_THEMES)
    names = rng.sample(pool, 3)
    s0 = rng.randint(1, 6)
    xs = [fx.format(s0 + i) for i in range(6)]
    perm = rng.sample(range(3), 3)
    vals = [[], [], []]
    for _ in range(6):
        lo = rng.randint(8, 20)
        mid = lo + rng.randint(2, 6)
        hi = mid + rng.randint(2, 6)
        vals[perm[2]].append(lo)
        vals[perm[1]].append(mid)
        vals[perm[0]].append(hi)
    b = _B()
    b.choice("part_1", "哪一條折線在所有時段都最高？", names, perm[0])
    b.choice("part_2", "哪一條折線在所有時段都最低？", names, perm[2])
    q = f"下圖是「{title}」的折線圖，三條折線以顏色與線型區分。請判斷哪一條折線在每個時段都是最高、哪一條都是最低。"
    sol = f"每個時段比較三個點，始終最高：{names[perm[0]]}；始終最低：{names[perm[2]]}。"
    fig = _fig("fig_1", title, _poly_svg(title, xs, list(zip(names, vals)), xl, yl))
    return _finish(5, seed, b, q, sol, {"series": [[n, v] for n, v in zip(names, vals)]}, figures=[fig])


def _g06(rng, seed):
    title, pool, unit = rng.choice(CAT_THEMES)
    cats = rng.sample(pool, 3)
    T = rng.choice(_N_SET)
    fs = _partition(rng, T, 3, 2)
    fr = [Fraction(f, T) for f in fs]
    b = _B()
    for i in range(3):
        b.num(f"part_{i + 1}", f"「{cats[i]}」所占的百分率", fr[i] * 100, "%")
    b.draw("drawing_1", "依百分率畫出圓形圖（不自動評分，送出後可看參考圖）")
    q = (f"調查「{title}」，共 {T}（{unit}），各類次數如表。請先求各類所占的百分率（%），"
         f"再把圓形圖畫在空白圓上。")
    sol = "；".join(f"{cats[i]}：{fs[i]}÷{T}×100%＝{fmt(fr[i] * 100)}%，圓心角＝{fmt(fr[i] * 360)}°" for i in range(3))
    tables = [_table("t_1", title, ["類別", unit], [[c, f] for c, f in zip(cats, fs)] + [["合計", T]])]
    figs = [_fig("blank_pie", "空白圓形圖作答區", _pie_blank_svg("空白圓形圖"))]
    refs = [_ref("ref_pie", "參考圓形圖", _pie_svg(title, cats, fr))]
    return _finish(6, seed, b, q, sol, {"cats": cats, "freqs": fs}, tables, figs, refs)


def _g07(rng, seed):
    title, pool, unit = rng.choice(CAT_THEMES)
    cols = rng.sample(pool, 3)
    rows = list(rng.choice(_ROWPAIRS))
    while True:
        m = [[rng.randint(1, 5) for _ in range(3)] for _ in range(2)]
        ct = [m[0][c] + m[1][c] for c in range(3)]
        if ct.count(max(ct)) == 1:
            break
    recs = []
    for r in range(2):
        for c in range(3):
            recs += [(rows[r], cols[c])] * m[r][c]
    rng.shuffle(recs)
    b = _B()
    n = 0
    for r in range(2):
        for c in range(3):
            n += 1
            b.num(f"part_{n}", f"{rows[r]}・{cols[c]}的人數", m[r][c], "人")
        n += 1
        b.num(f"part_{n}", f"{rows[r]}的合計", sum(m[r]), "人")
    for c in range(3):
        n += 1
        b.num(f"part_{n}", f"{cols[c]}的合計", ct[c], "人")
    n += 1
    b.num(f"part_{n}", "總計", sum(ct), "人")
    b.choice("part_13", "哪一種選擇的人數最多？", cols, ct.index(max(ct)))
    blank = "＿"
    tables = [
        _table("t_records", f"「{title}」原始調查紀錄", ["編號", "組別", "選擇"],
               [[i + 1, r, c] for i, (r, c) in enumerate(recs)]),
        _table("t_blank", "整理表（請依序填入12個空格）", [""] + cols + ["合計"],
               [[rows[0], blank, blank, blank, blank], [rows[1], blank, blank, blank, blank],
                ["合計", blank, blank, blank, blank]]),
    ]
    q = (f"下面是 {len(recs)} 位同學「{title}」的原始調查紀錄。請整理成2×3的資料列聯表，"
         f"依列由左而右、再由上而下填入12個空格（含各列合計、各行合計與總計），並選出人數最多的選擇。")
    sol = "逐筆畫記後得到：" + "；".join(f"{rows[r]}：" + "、".join(str(x) for x in m[r]) for r in range(2)) \
        + f"；各行合計 {'、'.join(str(x) for x in ct)}，總計 {len(recs)}。"
    return _finish(7, seed, b, q, sol, {"rows": rows, "cols": cols, "records": [list(x) for x in recs]}, tables)


def _g08(rng, seed):
    edges = [40, 60, 80, 100]
    subj = rng.choice(["數學", "國文", "英語", "自然"])
    n = rng.randint(16, 24)
    sc = sorted([60, 80, 100] + [rng.randint(40, 100) for _ in range(n - 3)])
    si = rng.choice([i for i, v in enumerate(sc) if v in (60, 80, 100)])
    fr = [0, 0, 0]
    for v in sc:
        fr[_gi(v, edges)] += 1
    labs = _labels(edges)
    b = _B()
    for i in range(3):
        b.num(f"part_{i + 1}", f"「{labs[i]}」的人數", fr[i], "人")
    b.choice("part_4", f"座號 {si + 1} 的同學分數為 {sc[si]} 分，應歸入哪一組？", labs, _gi(sc[si], edges))
    q = f"下表是某班{subj}小考成績（已由低到高排列）。分成三組：{'、'.join(labs)}。{RULE}請求各組人數，並判斷指定同學的組別。"
    sol = f"依規則逐一歸組得 {fr[0]}、{fr[1]}、{fr[2]} 人；{sc[si]} 分歸入「{labs[_gi(sc[si], edges)]}」。"
    tables = [_table("t_scores", f"{subj}小考成績", ["座號", "分數"], [[i + 1, v] for i, v in enumerate(sc)])]
    return _finish(8, seed, b, q, sol, {"edges": edges, "scores": sc, "student_index": si}, tables)


def _hist_pair(name, edges, freqs, xlabel):
    title = f"{name}直方圖"
    return (_hist_svg(title, edges, freqs, xlabel, "人數", blank=True),
            _hist_svg(title, edges, freqs, xlabel, "人數"))


def _g09(rng, seed):
    name, xl = rng.choice(_HCTX)
    start = rng.choice((40, 50, 60))
    edges = _edges(start, 10, 4)
    fr = [rng.randint(2, 14) for _ in range(4)]
    blank, full = _hist_pair(name, edges, fr, xl)
    b = _B()
    b.draw("drawing_1", "在空白座標上畫出直方圖（不自動評分，送出後可看參考圖）")
    q = f"下表是「{name}」的次數分配表。{RULE}請畫出直方圖。"
    sol = "各組畫成相鄰長方形，寬度為組距10，高度為該組次數。"
    return _finish(9, seed, b, q, sol, {"edges": edges, "freqs": fr},
                   [_freq_table("t_freq", name, edges, fr)], [_fig("blank_hist", "空白直方圖作答區", blank)],
                   [_ref("ref_hist", "參考直方圖", full)])


def _g10(rng, seed):
    name, xl = rng.choice(_HCTX)
    edges = _edges(rng.choice((30, 40, 50)), 10, 6)
    while True:
        fr = [rng.randint(1, 15) for _ in range(6)]
        if fr.count(max(fr)) == 1:
            break
    j = rng.randint(0, 4)
    labs = _labels(edges)
    b = _B()
    b.choice("part_1", "人數最多的是哪一組？", labs, fr.index(max(fr)))
    b.num("part_2", f"「{labs[j]}」與「{labs[j + 1]}」兩組的人數合計", fr[j] + fr[j + 1], "人")
    q = f"下圖是「{name}」的直方圖，縱軸為人數。{RULE}"
    sol = f"最高長方形為「{labs[fr.index(max(fr))]}」；{fr[j]}＋{fr[j + 1]}＝{fr[j] + fr[j + 1]}。"
    fig = _fig("fig_1", name, _hist_svg(f"{name}直方圖", edges, fr, xl, "人數"))
    return _finish(10, seed, b, q, sol, {"edges": edges, "freqs": fr, "j": j}, figures=[fig])


def _g11(rng, seed):
    name, xl = rng.choice(_HCTX)
    edges = _edges(rng.choice((40, 50, 60)), 10, 5)
    fr = [rng.randint(1, 12) for _ in range(5)]
    t = rng.randint(2, 4)
    b = _B()
    b.num("part_1", "全部的人數", sum(fr), "人")
    b.num("part_2", f"未滿 {edges[t]} 的人數", sum(fr[:t]), "人")
    q = f"下圖是「{name}」的直方圖，縱軸為人數。{RULE}"
    sol = f"全部：{'＋'.join(map(str, fr))}＝{sum(fr)}；未滿{edges[t]}：{'＋'.join(map(str, fr[:t]))}＝{sum(fr[:t])}。"
    fig = _fig("fig_1", name, _hist_svg(f"{name}直方圖", edges, fr, xl, "人數"))
    return _finish(11, seed, b, q, sol, {"edges": edges, "freqs": fr, "t": t}, figures=[fig])


def _poly_labels(edges):
    w = edges[1] - edges[0]
    m = _mids(edges)
    return [fmt(m[0] - w)] + [fmt(x) for x in m] + [fmt(m[-1] + w)]


def _g12(rng, seed):
    name, xl = rng.choice(_HCTX)
    edges = _edges(rng.choice((30, 40, 50)), 10, 5)
    fr = [rng.randint(2, 14) for _ in range(5)]
    title = f"{name}的次數分配折線圖"
    xs = _poly_labels(edges)
    blank = _poly_svg(title, xs, [("次數", [0] + fr + [0])], "組中點", "人數", blank=True, scale_max=max(fr))
    full = _poly_svg(title, xs, [("次數", [0] + fr + [0])], "組中點", "人數")
    b = _B()
    b.draw("drawing_1", "在空白座標上畫出次數分配折線圖（不自動評分，送出後可看參考圖）")
    q = (f"下表是「{name}」的次數分配表。{RULE}請以各組組中點為橫坐標畫出次數分配折線圖，"
         f"並在左右兩端各加一組次數為0的組，使折線兩端回到0。")
    sol = "描出（組中點，次數）各點，左右各補一點次數為0，再依序連成折線。"
    return _finish(12, seed, b, q, sol, {"edges": edges, "freqs": fr},
                   [_freq_table("t_freq", name, edges, fr)], [_fig("blank_poly", "空白折線圖作答區", blank)],
                   [_ref("ref_poly", "參考次數分配折線圖", full)])


def _mid_table(edges):
    return _table("t_mid", "組中點對照", ["組中點", "組別"],
                  [[fmt(m), lab] for m, lab in zip(_mids(edges), _labels(edges))])


def _g13(rng, seed):
    name, xl = rng.choice(_HCTX)
    edges = _edges(rng.choice((30, 40, 50)), 10, 5)
    while True:
        a = [rng.randint(1, 12) for _ in range(5)]
        c = [rng.randint(1, 12) for _ in range(5)]
        d = [abs(x - y) for x, y in zip(a, c)]
        t = rng.randint(2, 4)
        if d.count(max(d)) == 1 and sum(a[:t]) != sum(c[:t]):
            break
    names = ["甲班", "乙班"]
    labs = _labels(edges)
    b = _B()
    b.choice("part_1", "哪一組兩班人數相差最多？", labs, d.index(max(d)))
    b.choice("part_2", f"未滿 {edges[t]} 的總人數較多的是哪一班？", names, 0 if sum(a[:t]) > sum(c[:t]) else 1)
    q = f"下圖是兩班「{name}」的次數分配折線圖，橫軸為組中點、縱軸為人數。{RULE}"
    sol = f"各組差：{'、'.join(map(str, d))}；未滿{edges[t]}：甲{sum(a[:t])}人、乙{sum(c[:t])}人。"
    xs = _poly_labels(edges)
    fig = _fig("fig_1", name, _poly_svg(f"{name}的次數分配折線圖", xs,
                                        [("甲班", [0] + a + [0]), ("乙班", [0] + c + [0])], "組中點", "人數"))
    return _finish(13, seed, b, q, sol, {"edges": edges, "a": a, "b": c, "t": t, "names": names},
                   [_mid_table(edges)], [fig])


def _g14(rng, seed):
    name, xl = rng.choice(_HCTX)
    edges = _edges(rng.choice((30, 40, 50)), 10, 5)
    while True:
        a = [rng.randint(1, 12) for _ in range(5)]
        c = [rng.randint(1, 12) for _ in range(5)]
        g = rng.randint(0, 4)
        t = rng.randint(2, 4)
        if a[g] != c[g] and sum(a[t:]) != sum(c[t:]):
            break
    names = ["甲班", "乙班"]
    labs = _labels(edges)
    b = _B()
    b.num("part_1", f"「{labs[g]}」這一組，兩班人數相差幾人？", abs(a[g] - c[g]), "人")
    b.choice("part_2", f"{edges[t]}以上的總人數較多的是哪一班？", names, 0 if sum(a[t:]) > sum(c[t:]) else 1)
    q = f"下圖是兩班「{name}」的次數分配折線圖，橫軸為組中點、縱軸為人數。{RULE}"
    sol = f"{labs[g]}：|{a[g]}－{c[g]}|＝{abs(a[g] - c[g])}；{edges[t]}以上：甲{sum(a[t:])}人、乙{sum(c[t:])}人。"
    xs = _poly_labels(edges)
    fig = _fig("fig_1", name, _poly_svg(f"{name}的次數分配折線圖", xs,
                                        [("甲班", [0] + a + [0]), ("乙班", [0] + c + [0])], "組中點", "人數"))
    return _finish(14, seed, b, q, sol, {"edges": edges, "a": a, "b": c, "g": g, "t": t, "names": names},
                   [_mid_table(edges)], [fig])


def _g15(rng, seed):
    a, c = Fraction(rng.randint(30, 180), 4), Fraction(rng.randint(30, 180), 4)
    p, r = rng.randint(3, 20), rng.randint(3, 20)
    val = a * p + c * r
    b = _B()
    b.num("part_1", "算式的值", val)
    q = f"使用計算機計算：{fmt(a)} × {p} ＋ {fmt(c)} × {r} 的值。"
    sol = f"{fmt(a * p)} ＋ {fmt(c * r)} ＝ {fmt(val)}。"
    return _finish(15, seed, b, q, sol, {"a": str(a), "b": p, "c": str(c), "d": r})


def _g16(rng, seed):
    prices = [rng.randint(20, 99) for _ in range(5)]
    shop = rng.choice(["水壺", "計算機", "背包", "檯燈"])
    b = _B()
    b.num("part_1", "平均單價", Fraction(sum(prices), 5), "元")
    q = f"五家商店同款{shop}的單價依序為 {'、'.join(map(str, prices))}（元）。這款{shop}的平均單價是多少元？"
    sol = f"({'＋'.join(map(str, prices))})÷5＝{fmt(Fraction(sum(prices), 5))}。"
    return _finish(16, seed, b, q, sol, {"prices": prices})


def _g17(rng, seed):
    sc = [rng.randint(45, 100) for _ in range(5)]
    b = _B()
    b.num("part_1", "五科平均分數", Fraction(sum(sc), 5), "分")
    q = "下表是小宇這學期五個科目的成績，求五科的平均分數。"
    sol = f"({'＋'.join(map(str, sc))})÷5＝{fmt(Fraction(sum(sc), 5))}。"
    tables = [_table("t_scores", "各科成績", ["科目", "分數"], [[s, v] for s, v in zip(["國文", "英語", "數學", "自然", "社會"], sc)])]
    return _finish(17, seed, b, q, sol, {"scores": sc}, tables)


def _g18(rng, seed):
    n = rng.choice((5, 10))
    what = rng.choice(["練習投籃次數", "閱讀頁數（十頁）", "背單字個數（十個）"])
    cnt = [rng.randint(1, 15) for _ in range(n)]
    b = _B()
    b.num("part_1", "平均每天的數量", Fraction(sum(cnt), n))
    q = f"下表是小美連續 {n} 天的「{what}」紀錄，求平均每天的數量。"
    sol = f"{sum(cnt)}÷{n}＝{fmt(Fraction(sum(cnt), n))}。"
    tables = [_table("t_days", what, ["天數", "數量"], [[f"第{i + 1}天", v] for i, v in enumerate(cnt)])]
    return _finish(18, seed, b, q, sol, {"counts": cnt}, tables)


def _disc(rng, k=5):
    name, vn = rng.choice(_DCTX)
    s, step = rng.randint(0, 3), 1
    vals = [s + step * i for i in range(k)]
    return name, vn, vals


def _g19(rng, seed):
    name, vn, vals = _disc(rng)
    N = rng.choice(_N_SET)
    cnt = _partition(rng, N, 5, 1)
    m = _wmean(vals, cnt)
    b = _B()
    b.num("part_1", f"平均{vn}", m)
    q = f"下表是「{name}」的次數分配表，共 {N} 筆資料。求平均{vn}。"
    sol = f"({'＋'.join(f'{v}×{c}' for v, c in zip(vals, cnt))})÷{N}＝{fmt(m)}。"
    tables = [_table("t_freq", name, [vn, "次數"], [[v, c] for v, c in zip(vals, cnt)] + [["合計", N]])]
    return _finish(19, seed, b, q, sol, {"values": vals, "counts": cnt}, tables)


def _g20(rng, seed):
    name, vn, vals = _disc(rng)
    na, nb = rng.choice(_N_SET), rng.choice(_N_SET)
    ca, cb = _partition(rng, na, 5, 1), _partition(rng, nb, 5, 1)
    b = _B()
    b.num("part_1", f"甲的平均{vn}", _wmean(vals, ca))
    b.num("part_2", f"乙的平均{vn}", _wmean(vals, cb))
    q = f"甲、乙兩人各自記錄「{name}」，次數如表（甲共 {na} 筆、乙共 {nb} 筆）。分別求兩人的平均{vn}。"
    sol = f"甲：{fmt(_wmean(vals, ca))}；乙：{fmt(_wmean(vals, cb))}。"
    tables = [_table("t_freq", name, [vn, "甲的次數", "乙的次數"],
                     [[v, x, y] for v, x, y in zip(vals, ca, cb)] + [["合計", na, nb]])]
    return _finish(20, seed, b, q, sol, {"values": vals, "counts_a": ca, "counts_b": cb}, tables)


def _g21(rng, seed):
    name, xl = rng.choice(_HCTX)
    edges = _edges(rng.choice((30, 40, 50)), 10, 5)
    N = rng.choice(_N_SET)
    fr = _partition(rng, N, 5, 1)
    m = _wmean(_mids(edges), fr)
    b = _B()
    b.num("part_1", "以組中點估計的平均數", m)
    q = f"下表是「{name}」的分組次數表。{RULE}以組中點代表各組，求平均數。"
    sol = f"組中點：{'、'.join(fmt(x) for x in _mids(edges))}；Σ組中點×次數÷{N}＝{fmt(m)}。"
    return _finish(21, seed, b, q, sol, {"edges": edges, "freqs": fr}, [_freq_table("t_freq", name, edges, fr)])


def _g22(rng, seed):
    name, xl = rng.choice(_HCTX)
    edges = _edges(rng.choice((30, 40, 50)), 10, 5)
    N = rng.choice(_N_SET)
    fr = _partition(rng, N, 5, 1)
    m = _wmean(_mids(edges), fr)
    b = _B()
    b.num("part_1", "以組中點估計的平均數", m)
    q = f"下圖是「{name}」的次數分配折線圖，橫軸為組中點、縱軸為人數。{RULE}先讀出各組人數，再求平均數。"
    sol = f"讀圖得各組人數 {'、'.join(map(str, fr))}（共 {N}）；平均數＝{fmt(m)}。"
    fig = _fig("fig_1", name, _poly_svg(f"{name}的次數分配折線圖", _poly_labels(edges),
                                        [("次數", [0] + fr + [0])], "組中點", "人數"))
    return _finish(22, seed, b, q, sol, {"edges": edges, "freqs": fr}, [_mid_table(edges)], [fig])


def _g23(rng, seed):
    sa, sb = rng.sample((7, 9, 11), 2)
    a = [rng.randint(10, 99) for _ in range(sa)]
    c = [rng.randint(10, 99) for _ in range(sb)]
    b = _B()
    b.num("part_1", "甲組資料的中位數", _median(a))
    b.num("part_2", "乙組資料的中位數", _median(c))
    q = f"甲組資料：{'、'.join(map(str, a))}；乙組資料：{'、'.join(map(str, c))}。分別求兩組的中位數。"
    sol = f"甲排序：{'、'.join(map(str, sorted(a)))}，中位數 {fmt(_median(a))}；乙排序：{'、'.join(map(str, sorted(c)))}，中位數 {fmt(_median(c))}。"
    return _finish(23, seed, b, q, sol, {"a": a, "b": c})


def _g24(rng, seed):
    sa, sb = rng.choice((7, 9, 11)), rng.choice((6, 8, 10))
    a = [rng.randint(10, 99) for _ in range(sa)]
    c = [rng.randint(10, 99) for _ in range(sb)]
    b = _B()
    b.num("part_1", f"甲組（{sa}筆）資料的中位數", _median(a))
    b.num("part_2", f"乙組（{sb}筆）資料的中位數", _median(c))
    q = f"甲組資料：{'、'.join(map(str, a))}；乙組資料：{'、'.join(map(str, c))}。分別求兩組的中位數。"
    sol = f"甲中位數 {fmt(_median(a))}；乙取中間兩數的平均，中位數 {fmt(_median(c))}。"
    return _finish(24, seed, b, q, sol, {"a": a, "b": c})


def _disc_table(tid, name, vn, vals, cnt):
    return _table(tid, name, [vn, "次數"], [[v, c] for v, c in zip(vals, cnt)] + [["合計", sum(cnt)]])


def _g25(rng, seed):
    name, vn, vals = _disc(rng)
    N = rng.choice(range(15, 42, 2))
    cnt = _partition(rng, N, 5, 1)
    med = _median(_expand(vals, cnt))
    b = _B()
    b.num("part_1", f"{vn}的中位數", med)
    q = f"下表是「{name}」的次數分配表，共 {N} 筆資料。求{vn}的中位數。"
    sol = f"共 {N} 筆，中位數是第 {(N + 1) // 2} 筆，對應 {fmt(med)}。"
    return _finish(25, seed, b, q, sol, {"values": vals, "counts": cnt}, [_disc_table("t_freq", name, vn, vals, cnt)])


def _g26(rng, seed):
    name, vn, vals = _disc(rng)
    while True:
        N = rng.choice(range(16, 41, 2))
        cnt = _partition(rng, N, 5, 1)
        ex = _expand(vals, cnt)
        if ex[N // 2 - 1] != ex[N // 2]:
            break
    med = _median(ex)
    b = _B()
    b.num("part_1", f"{vn}的中位數", med)
    q = f"下表是「{name}」的次數分配表，共 {N} 筆資料。求{vn}的中位數。"
    sol = f"第 {N // 2}、{N // 2 + 1} 筆分別是 {ex[N // 2 - 1]}、{ex[N // 2]}，中位數＝{fmt(med)}。"
    return _finish(26, seed, b, q, sol, {"values": vals, "counts": cnt}, [_disc_table("t_freq", name, vn, vals, cnt)])


def _median_group_case(rng):
    edges = _edges(rng.choice((30, 40, 50)), 10, 5)
    while True:
        N = rng.randint(15, 41)
        fr = _partition(rng, N, 5, 1)
        g = _median_group(fr)
        if g is not None:
            return edges, fr, g


def _g27(rng, seed):
    name, xl = rng.choice(_HCTX)
    edges, fr, g = _median_group_case(rng)
    labs = _labels(edges)
    b = _B()
    b.choice("part_1", "中位數落在哪一組？", labs, g)
    q = f"下表是「{name}」的分組次數表，共 {sum(fr)} 筆資料。{RULE}求中位數所在的組別。"
    sol = f"中位數位置在第 {(sum(fr) + 1) // 2} 筆，累積次數到達該位置的是「{labs[g]}」。"
    return _finish(27, seed, b, q, sol, {"edges": edges, "freqs": fr}, [_freq_table("t_freq", name, edges, fr)])


def _g28(rng, seed):
    name, xl = rng.choice(_HCTX)
    edges, fr, g = _median_group_case(rng)
    labs = _labels(edges)
    b = _B()
    b.choice("part_1", "中位數落在哪一組？", labs, g)
    q = f"下圖是「{name}」的次數分配折線圖，橫軸為組中點、縱軸為人數。{RULE}先讀出各組人數，再求中位數所在的組別。"
    sol = f"總人數 {sum(fr)}，中位數位置在第 {(sum(fr) + 1) // 2} 筆，落在「{labs[g]}」。"
    fig = _fig("fig_1", name, _poly_svg(f"{name}的次數分配折線圖", _poly_labels(edges),
                                        [("次數", [0] + fr + [0])], "組中點", "人數"))
    return _finish(28, seed, b, q, sol, {"edges": edges, "freqs": fr}, [_mid_table(edges)], [fig])


def _g29(rng, seed):
    title, pool, unit = rng.choice(CAT_THEMES)
    k = rng.choice((5, 6))
    cats = rng.sample(pool, k)
    while True:
        cnt = [rng.randint(2, 15) for _ in range(k)]
        if cnt.count(max(cnt)) == 1:
            break
    b = _B()
    b.choice("part_1", "這組資料的眾數是哪一類？", cats, cnt.index(max(cnt)))
    q = f"下表是「{title}」的次數表。請選出眾數（出現次數最多的類別）。"
    sol = f"次數最多的是 {cats[cnt.index(max(cnt))]}（{max(cnt)}）。"
    tables = [_table("t_freq", title, ["類別", unit], [[c, f] for c, f in zip(cats, cnt)])]
    return _finish(29, seed, b, q, sol, {"cats": cats, "counts": cnt}, tables)


def _g30(rng, seed):
    name, vn, _ = _disc(rng)
    s = rng.randint(0, 3)
    vals = [s + i for i in range(rng.choice((5, 6)))]
    while True:
        h = [rng.randint(1, 14) for _ in vals]
        if h.count(max(h)) == 1 and vals[h.index(max(h))] != max(h):
            break
    mode = vals[h.index(max(h))]
    b = _B()
    b.num("part_1", f"這組資料的眾數（{vn}）", mode)
    q = f"下圖是「{name}」的長條圖，橫軸為{vn}、縱軸為人數。請求出這組資料的眾數。"
    sol = f"最高的長條對應{vn} {mode}（人數 {max(h)}），眾數是 {mode}，不是 {max(h)}。"
    fig = _fig("fig_1", name, _bar_svg(name, [str(v) for v in vals], h, vn, "人數"))
    return _finish(30, seed, b, q, sol, {"values": vals, "heights": h}, figures=[fig])


def _g31(rng, seed):
    i0, truth = divmod(_idx(seed, 31, 96), 2)
    i0, ei = divmod(i0, 4)
    si, wi = divmod(i0, 3)
    start, w, n = (30, 40, 50, 60)[si % 4], (5, 10, 20)[wi], 4
    edges = _edges(start, w, n)
    e = ei + 1
    v = edges[e]
    correct = e if e < n else n - 1
    claim = correct if truth == 0 else correct - 1
    labs = _labels(edges)
    b = _B()
    b.tf("part_1", "小華的說法是否正確？", truth == 0)
    q = (f"某次測驗成績分成四組：{'、'.join(labs)}。{RULE}一位同學的成績恰為 {v} 分，"
         f"小華說：「他應歸入『{labs[claim]}』這一組。」")
    sol = f"{v} 分應歸入「{labs[correct]}」，所以小華的說法{'正確' if truth == 0 else '錯誤'}。"
    tables = [_table("t_classes", "分組", ["組別"], [[x] for x in labs])]
    return _finish(31, seed, b, q, sol, {"edges": edges, "value": v, "claim_index": claim}, tables)


def _g32(rng, seed):
    i0, truth = divmod(_idx(seed, 32, 48), 2)
    i0, mode = divmod(i0, 2)
    ni, si = divmod(i0, 3)
    N, start = _N_SET[ni % 4], (30, 40, 50)[si]
    edges = _edges(start, 10, 4)
    fr = _partition(rng, N, 4, 1)
    mids = _mids(edges)
    mean = _wmean(mids, fr)
    if truth == 0:
        nums, val, mname = mids, mean, "midpoint"
    elif mode == 0:
        nums, val, mname = mids, mean + rng.choice([-2, -1, 1, 2]), "midpoint"
    else:
        nums = [Fraction(x) for x in edges[:-1]]
        val, mname = _wmean(nums, fr), "lower"
    expr = "(" + " + ".join(f"{fmt(x)}×{f}" for x, f in zip(nums, fr)) + f") ÷ {N} = {fmt(val)}"
    b = _B()
    b.tf("part_1", "小明的算式與答案是否都正確？", truth == 0)
    q = f"下表是某次測驗成績的分組次數表。{RULE}小明以組中點代表各組，列式求 {N} 位同學的平均：{expr}。"
    sol = f"正確的平均為 {fmt(mean)}。小明的算式與答案{'都正確' if truth == 0 else '有誤'}。"
    return _finish(32, seed, b, q, sol, {"edges": edges, "freqs": fr, "mode": mname, "claim_value": str(val)},
                   [_freq_table("t_freq", "成績分組次數", edges, fr)])


def _g33(rng, seed):
    truth = _idx(seed, 33, 2) == 0
    size = rng.choice((7, 9))
    while True:
        data = [rng.randint(10, 99) for _ in range(size)]
        med = sorted(data)[size // 2]
        if data[size // 2] != med:
            break
    claim = med if truth else data[size // 2]
    b = _B()
    b.tf("part_1", "小美的說法是否正確？", truth)
    q = f"一列資料依原順序為：{'、'.join(map(str, data))}。小美說：「這組資料的中位數是 {claim}。」"
    sol = f"先由小到大排列：{'、'.join(map(str, sorted(data)))}，中位數是 {med}，所以小美的說法{'正確' if truth else '錯誤'}。"
    return _finish(33, seed, b, q, sol, {"data": data, "claim": claim})


def _g34(rng, seed):
    truth = _idx(seed, 34, 2) == 0
    title, pool, unit = rng.choice(CAT_THEMES)
    cats = rng.sample(pool, 4)
    while True:
        cnt = [rng.randint(1, 6) for _ in range(4)]
        if cnt.count(max(cnt)) == 1:
            break
    items = [c for c, k in zip(cats, cnt) for _ in range(k)]
    rng.shuffle(items)
    mode = cats[cnt.index(max(cnt))]
    claim = mode if truth else rng.choice([c for c in cats if c != mode])
    b = _B()
    b.tf("part_1", "小傑的說法是否正確？", truth)
    q = f"「{title}」的未整理紀錄為：{'、'.join(items)}。小傑說：「這組資料的眾數是{claim}。」"
    sol = f"{mode}出現 {max(cnt)} 次最多，眾數是{mode}，所以小傑的說法{'正確' if truth else '錯誤'}。"
    return _finish(34, seed, b, q, sol, {"data": items, "claim": claim})


def _g35(rng, seed):
    name, xl = rng.choice(_HCTX)
    edges = _edges(rng.choice((30, 40, 50, 60)), 10, 5)
    fr = _partition(rng, 25, 5, 2)
    data = []
    for i, f in enumerate(fr):
        data.append(edges[i])
        if i == 4:
            data.append(edges[5])
            rest, hi = f - 2, edges[5]
        else:
            rest, hi = f - 1, edges[i + 1] - 1
        data += [rng.randint(edges[i], hi) for _ in range(rest)]
    rng.shuffle(data)
    labs = _labels(edges)
    b = _B()
    for i in range(5):
        b.num(f"part_{i + 1}", f"「{labs[i]}」的次數", fr[i], "人")
    b.draw("drawing_1", "畫出直方圖（不自動評分，送出後可看參考圖）")
    b.draw("drawing_2", "畫出次數分配折線圖（不自動評分，送出後可看參考圖）")
    q = (f"下表是 25 位學生「{name}」的原始資料。分成五組：{'、'.join(labs)}。{RULE}"
         f"請完成次數分配表，並畫出直方圖與次數分配折線圖。")
    sol = f"逐筆歸組得各組次數 {'、'.join(map(str, fr))}（合計25）。"
    tables = [_table("t_raw", f"{name}原始資料", [f"數值{i + 1}" for i in range(5)],
                     [data[r * 5:(r + 1) * 5] for r in range(5)])]
    title = f"{name}"
    figs = [_fig("blank_hist", "空白直方圖作答區",
                 _hist_svg(f"{title}直方圖", edges, fr, xl, "人數", blank=True)),
            _fig("blank_poly", "空白折線圖作答區",
                 _poly_svg(f"{title}折線圖", _poly_labels(edges), [("次數", [0] + fr + [0])], "組中點", "人數",
                           blank=True, scale_max=max(fr)))]
    refs = [_ref("ref_hist", "參考直方圖", _hist_svg(f"{title}直方圖", edges, fr, xl, "人數")),
            _ref("ref_poly", "參考次數分配折線圖",
                 _poly_svg(f"{title}折線圖", _poly_labels(edges), [("次數", [0] + fr + [0])], "組中點", "人數"))]
    return _finish(35, seed, b, q, sol, {"edges": edges, "data": data}, tables, figs, refs)


def _g36(rng, seed):
    name, xl = rng.choice(_HCTX)
    n = rng.choice((5, 6))
    edges = _edges(rng.choice((30, 40, 50)), 10, n)
    while True:
        fr = [rng.randint(2, 14) for _ in range(n)]
        if fr.count(max(fr)) == 1 and _median_group(fr) is not None:
            break
    labs = _labels(edges)
    hi = fr.index(max(fr))
    mg = _median_group(fr)
    b = _B()
    b.num("part_1", "全部的人數", sum(fr), "人")
    b.choice("part_2", "人數最多的是哪一組？", labs, hi)
    b.num("part_3", "人數最多那一組的人數", max(fr), "人")
    b.choice("part_4", "中位數落在哪一組？", labs, mg)
    q = f"下圖是「{name}」的直方圖，縱軸為人數。{RULE}"
    sol = f"總人數 {sum(fr)}；最高為「{labs[hi]}」{max(fr)} 人；中位數落在「{labs[mg]}」。"
    fig = _fig("fig_1", name, _hist_svg(f"{name}直方圖", edges, fr, xl, "人數"))
    return _finish(36, seed, b, q, sol, {"edges": edges, "freqs": fr}, figures=[fig])


def _g37(rng, seed):
    N = rng.choice(_N_SET)
    while True:
        prices = rng.sample(range(10, 100, 5), 5)
        cnt = _partition(rng, N, 5, 1)
        if cnt.count(max(cnt)) == 1:
            break
    mean = _wmean(prices, cnt)
    med = _median(_expand(prices, cnt))
    mode = prices[cnt.index(max(cnt))]
    b = _B()
    b.num("part_1", "平均每件單價", mean, "元")
    b.num("part_2", "單價的中位數", med, "元")
    b.num("part_3", "單價的眾數", mode, "元")
    q = (f"文具店某日賣出五種單價不同的筆記本，共 {N} 件，各單價的件數如表（最後一種的件數未寫出，"
         f"請由總件數推得）。求這 {N} 件的平均單價、中位數與眾數。")
    rows = [[p, c] for p, c in zip(prices[:4], cnt[:4])] + [[prices[4], "未知"]]
    sol = f"最後一種為 {N}－{sum(cnt[:4])}＝{cnt[4]} 件；平均 {fmt(mean)}，中位數 {fmt(med)}，眾數 {mode}。"
    return _finish(37, seed, b, q, sol, {"prices": prices, "counts": cnt, "total": N},
                   [_table("t_sales", "筆記本銷售", ["單價（元）", "件數"], rows)])


def _g38(rng, seed):
    w = rng.choice((5, 10))
    edges = _edges(rng.choice((0, 5, 10, 15)), w, 6)
    N = rng.choice(_N_SET)
    fr = _partition(rng, N, 6, 1)
    m = _wmean(_mids(edges), fr)
    b = _B()
    b.num("part_1", "以組中點估計的平均通勤時間", m, "分鐘")
    q = f"下表是 {N} 位學生通勤分鐘數的分組次數表。{RULE}以組中點代表各組，求平均通勤時間。"
    sol = f"組中點：{'、'.join(fmt(x) for x in _mids(edges))}；平均＝{fmt(m)} 分鐘。"
    return _finish(38, seed, b, q, sol, {"edges": edges, "freqs": fr},
                   [_freq_table("t_freq", "通勤時間（分鐘）", edges, fr)])


def _g39(rng, seed):
    i0, ta = divmod(_idx(seed, 39, 48), 2)
    i0, tb = divmod(i0, 2)
    ni, si = divmod(i0, 3)
    N, start = _N_SET[ni % 4], (40, 50, 60)[si]
    edges = _edges(start, 10, 5)
    fr = _partition(rng, N, 5, 1)
    mean = _wmean(_mids(edges), fr)
    cm = mean if ta == 0 else mean + rng.choice([-5, -3, 3, 5])
    k = rng.randint(1, 4)
    labs = _labels(edges)
    cg = k if tb == 0 else k - 1
    name = rng.choice(["某班數學小考成績", "某班英語小考成績"])
    b = _B()
    b.tf("part_1", "小芸的說法（平均）是否正確？", ta == 0)
    b.tf("part_2", "小凱的說法（組距端點）是否正確？", tb == 0)
    q = (f"下圖是「{name}」的直方圖（共 {N} 人），縱軸為人數。{RULE}"
         f"小芸說：「以組中點代表各組，全班平均是 {fmt(cm)} 分。」"
         f"小凱說：「成績恰為 {edges[k]} 分的學生，在直方圖中被算在『{labs[cg]}』這一組。」"
         f"請分別判斷兩人的說法是否正確（理由不自動評分，送出後提供參考）。")
    notes = [
        {"part_id": "part_1", "reason": f"以組中點估計平均為 {fmt(mean)}，小芸{'正確' if ta == 0 else '錯誤'}。"},
        {"part_id": "part_2", "reason": f"{edges[k]} 分是「{labs[k]}」的下限，各組含下限不含上限，應算在「{labs[k]}」，小凱{'正確' if tb == 0 else '錯誤'}。"},
    ]
    sol = "；".join(n["reason"] for n in notes)
    fig = _fig("fig_1", name, _hist_svg(f"{name}直方圖", edges, fr, "分數（分）", "人數"))
    return _finish(39, seed, b, q, sol, {"edges": edges, "freqs": fr, "claim_mean": str(cm),
                                         "claim_edge_index": k, "claim_group": cg},
                   figures=[fig], notes=notes)


_GEN = {4: _g04, 5: _g05, 6: _g06, 7: _g07, 8: _g08, 9: _g09, 10: _g10, 11: _g11, 12: _g12,
        13: _g13, 14: _g14, 15: _g15, 16: _g16, 17: _g17, 18: _g18, 19: _g19, 20: _g20,
        21: _g21, 22: _g22, 23: _g23, 24: _g24, 25: _g25, 26: _g26, 27: _g27, 28: _g28,
        29: _g29, 30: _g30, 31: _g31, 32: _g32, 33: _g33, 34: _g34, 35: _g35, 36: _g36,
        37: _g37, 38: _g38, 39: _g39}
assert sorted(_GEN) == sorted(_BY_ORDER)


def generate(order_or_operation, seed):
    """Deterministic JSON-serializable payload for one formal operation and seed."""
    order = _resolve_order(order_or_operation)
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed must be an int")
    rng = random.Random(f"{DOMAIN_KEY}|{order}|{seed}")
    return _GEN[order](rng, seed)


def student_view(payload):
    """Only the student-facing keys (no answers)."""
    return {k: payload[k] for k in STUDENT_KEYS}


# ----------------------------------------------------------------- reference grader
_MIXED = re.compile(r"([+-]?)(\d+)\s+(\d+)/(\d+)")
_PLAIN = re.compile(r"[+-]?\d+(?:\.\d+)?(?:/\d+(?:\.\d+)?)?")


def _parse_number(v):
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, int):
        return Fraction(v)
    if isinstance(v, Fraction):
        return v
    if isinstance(v, float):
        if v != v or v in (float("inf"), float("-inf")):
            return None
        return Fraction(repr(v))
    if not isinstance(v, str):
        return None
    s = unicodedata.normalize("NFKC", v).strip().replace(",", "")
    s = s.rstrip("%").strip()
    if len(s) > 40:
        return None
    m = _MIXED.fullmatch(s)
    if m:
        den = int(m.group(4))
        if den == 0:
            return None
        val = int(m.group(2)) + Fraction(int(m.group(3)), den)
        return -val if m.group(1) == "-" else val
    if not _PLAIN.fullmatch(s):
        return None
    if "/" in s:
        a, d = s.split("/")
        if Fraction(d) == 0:
            return None
        return Fraction(a) / Fraction(d)
    return Fraction(s)


def _norm_choice(v, part):
    ids = {c["id"] for c in part["choices"]}
    by_label = {c["label"]: c["id"] for c in part["choices"]}
    if isinstance(v, bool):
        return by_label.get("正確" if v else "錯誤")
    if isinstance(v, str):
        s = v.strip()
        if s.upper() in ids:
            return s.upper()
        return by_label.get(s)
    return None


def reference_grade(payload, answers):
    """Reference implementation of multi_part_answer_checker for this module's payloads."""
    contract = payload["answer_contract"]
    graded = contract.get("parts", [])
    if not graded:
        return {"checker": contract["checker"], "status": "reference_only", "graded": False,
                "correct_count": 0, "total": 0, "score": None, "all_correct": None, "parts": {}}
    answers = answers or {}
    pmap = {p["id"]: p for p in payload["parts"]}
    res = {}
    for g in graded:
        sub = answers.get(g["id"])
        if g["checker"] == "number_equivalent":
            val = _parse_number(sub)
            ok = val is not None and val == Fraction(g["expected"])
        elif g["checker"] == "choice_id_exact":
            ok = _norm_choice(sub, pmap[g["id"]]) == g["expected"]
        else:
            raise ValueError(f"unsupported checker {g['checker']!r}")
        res[g["id"]] = {"correct": bool(ok)}
    c = sum(1 for r in res.values() if r["correct"])
    t = len(graded)
    return {"checker": contract["checker"], "graded": True,
            "status": "correct" if c == t else ("partial" if c else "wrong"),
            "correct_count": c, "total": t, "score": c / t, "all_correct": c == t, "parts": res}

# MathB host adapter for original statistical charts.
from random import SystemRandom
from core.junior_generated_visual import data_url as _chart_data
from core.junior_kangxuan_1down_ch4_host import resolve_catalog as _resolve_host_catalog
_raw_generate=generate
SCOPE=("junior_high","數學1下","5 統計","5-1 統計圖表與資料分析")
DOMAIN_KEY="junior_high.kangxuan_1down_51_statistics"
for _op,_meta in FORMAL.items():_meta["domain_operation"]=_op
OPERATIONS={op:m["order"] for op,m in FORMAL.items()}
SKILLS=tuple(sorted(set(m["skill_id"] for m in FORMAL.values())))
def anchor(n):return FORMAL[operation_id(_resolve_order(n))]["source_anchor_id"]
def skill_for(n):return FORMAL[operation_id(_resolve_order(n))]["skill_id"]

def generate(order_or_operation,seed):
    q=_raw_generate(order_or_operation,seed);n=q["order"];audit=q.pop("audit_data")
    raw_parts=q.pop("parts");tables=q.pop("tables",[]);figures=q.pop("figures",[])
    refs=q.pop("reference_drawings",[]);notes=q.pop("reference_notes",None)
    pmap={x["id"]:x for x in raw_parts};c=q["answer_contract"];answers={g["id"]:g["expected"] for g in c["parts"]};q["correct_answer"]=answers
    parts=[]
    for i,g in enumerate(c["parts"]):
        k=g["id"];x=pmap[k];unit=x.get("unit")
        p=dict(key=k,label=x["label"]+("（"+unit+"）" if unit else ""),answer_order=i,answer_type="short_answer",input_type="text")
        if g["checker"]=="number_equivalent":
            p.update(checker="rational_checker",equivalence_type="rational_equivalent")
            if unit=="%":p["required_form"]="junior_statistics_percentage"
        else:
            p.update(checker="choice_label_checker",equivalence_type="choice_label",required_form="junior_option_label",input_type="select",
                     choices=[dict(label=v["id"],value=v["id"],text=v["label"]) for v in x["choices"]])
        parts.append(p)
    if n==7:
        # Textbook skill is establishing the contingency table from given counts,
        # not adding an unrelated tallying exercise.
        rows,cols=audit["rows"],audit["cols"];records=audit["records"]
        given="；".join(row+"："+ "、".join(f"{col} {records.count([row,col])} 人" for col in cols) for row in rows)
        q["question_text"]=given+"。請完成資料列聯表（含列、行與總計），並選出人數最多的選擇。"
        tables=[t for t in tables if t["id"]=="t_blank"]
    if n==8 and len(tables)==1:
        t=tables[0]
        if t["columns"]==["座號","分數"]:
            r=t["rows"];half=(len(r)+1)//2
            t["columns"]=["座號","分數","座號","分數"]
            t["rows"]=[r[i]+(r[i+half] if i+half<len(r) else ["",""]) for i in range(half)]
    if tables:
        width=max(len(t["columns"]) for t in tables);rows=[]
        for t in tables:
            rows.append([t["title"]]+[""]*(width-1))
            rows.extend([list(r)+[""]*(width-len(r)) for r in [t["columns"]]+t["rows"]])
            if len(tables)>1:rows.append([""]*width)
        q["table_data"]=dict(type="table",interaction_mode="readonly",rows=rows)
        if n==7:
            t=tables[0]
            blank=[dict(row=i//4,col=i%4+1,field_key=part["key"],label=part["label"],input_type="number") for i,part in enumerate(parts[:12])]
            choice=parts[12]
            blank.append(dict(row=3,col=0,field_key=choice["key"],label=choice["label"],input_type="select"))
            q["table_data"]=dict(type="table_fill",headers=t["columns"],rows=t["rows"],blank_cells=blank,answer_order=[part["key"] for part in parts])
    if figures:
        q["image_base64"]=_chart_data(figures)
        q["visual_spec"]={"kind":"image","placement":"stem_with_handwriting" if refs else "stem","handwriting_allowed":bool(refs)}
    q["reference_solution"]=[q["solution"]]
    if notes:q["reference_solution"] += [str(notes)]
    if refs:q["reference_image"]=_chart_data(refs)
    if n in (9,12):
        q["reference_solution"].append("各組次數："+ "；".join(f"{r[0]}：{r[1]} 人" for t in tables for r in t["rows"] if r[0]!="合計"))
    elif n in (6,35):
        q["question_text"]+="\n作圖請在下方計算紙完成；自動評分只檢查填答欄。"
    q.update(question=q["question_text"],component_id=q["source_anchor_id"],problem_type_id=q["operation"],source_kind=q["stage"],variation_available=True,handwriting_allowed=True)
    if not parts:
        spec={"drawing_type":"statistics_reference","reference":q["reference_solution"]}
        q.update(answer_type="drawing",presentation_mode="canvas",graded=False,correct_answer=spec,answer=spec,expected_drawing_spec=spec,
                 grading_status="reference_only",needs_drawing_review=True,
                 answer_contract=dict(answer_type="drawing",presentation_mode="canvas",checker="free_response_drawing_checker",checker_key="free_response_drawing_checker",equivalence_type="drawing_equivalence",expected_drawing_spec=spec,graded=False,reference_only=True))
    else:
        q.update(answer_type="multi_part",presentation_mode="multiple_inputs",graded=True,answer=answers,answer_contract=dict(answer_type="multi_part",checker="multi_part_answer_checker",presentation_mode="multiple_inputs",parts=parts))
        if refs or notes:q["ungraded_components"]=[{"kind":"drawing" if refs else "written_reason","graded":False,"reason":"reference_only"}]
    return q

def build(seed,domain_operation,constraints=None):
    if constraints:raise ValueError("unsupported constraints")
    seed=SystemRandom().getrandbits(32) if seed is None else seed
    q=generate(domain_operation,seed)
    return {"domain_operation":domain_operation,"answer":q["correct_answer"],"givens":{"seed":seed,"source_anchor_id":q["source_anchor_id"]}}

def validate(matrix):
    try:return build(matrix["givens"]["seed"],matrix["domain_operation"])==matrix
    except (KeyError,TypeError,ValueError):return False

def adapt(matrix,*,domain_operation,**_):
    if matrix.get("domain_operation")!=domain_operation or not validate(matrix):raise ValueError("matrix identity")
    return generate(domain_operation,matrix["givens"]["seed"])

def resolve_catalog(rows):
    result=_resolve_host_catalog(rows,FORMAL,SCOPE)
    for x in result.values():
        if OPERATIONS[x["operation"]] in (9,12):x.update(graded=False,needs_drawing_review=True)
    return result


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
