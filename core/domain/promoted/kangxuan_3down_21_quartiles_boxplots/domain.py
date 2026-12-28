# -*- coding: utf-8 -*-
"""Candidate generators for junior high 3-down 2-1 (quartiles / box plots).

Original deterministic generators (orders 2..21).  Quartile convention (source rule):
sort x_1..x_N; if N*k/4 is an integer a, Q_k = (x_a + x_{a+1}) / 2, otherwise
Q_k = x_{floor(N*k/4)+1}.  Box-plot whiskers go to the true minimum / maximum.

Public API:  build(*, seed, domain_operation, constraints=None), validate(built),
adapt(built), generate(order, seed).
"""
from __future__ import annotations

import math
import random
from decimal import Decimal
from fractions import Fraction
from xml.sax.saxutils import escape as _esc

_raw_domain_key = "junior_kangxuan_3down_21_quartiles_boxplots"
_ANCHOR = "junior_high_math_jh_3_down_2-1_"
_SK_Q = "jh_數學3下_Quartiles"
_SK_B = "jh_數學3下_BoxPlotRangeAndInterquartileRange"

# order, skill, anchor suffix, source_kind, stage, assessment_position, modes
# modes: N=number, Y=yes_no, L=A_B_C
_TABLE = [
    (2, _SK_Q, "example_001_002", "textbook_example", "basic", None, "NNN"),
    (3, _SK_Q, "in_class_practice_002_003", "in_class_practice", "advanced", None, "NNN"),
    (4, _SK_Q, "example_002_004", "textbook_example", "basic", None, "NNN"),
    (5, _SK_Q, "in_class_practice_003_005", "in_class_practice", "advanced", None, "NNN"),
    (6, _SK_Q, "example_003_006", "textbook_example", "basic", None, "NN"),
    (7, _SK_Q, "in_class_practice_004_007", "in_class_practice", "advanced", None, "NN"),
    (8, _SK_B, "example_004_008", "textbook_example", "basic", None, "NNNNNL"),
    (9, _SK_B, "in_class_practice_005_009", "in_class_practice", "advanced", None, "NNNNNL"),
    (10, _SK_B, "in_class_practice_006_010", "in_class_practice", "advanced", None, "NN"),
    (11, _SK_B, "example_005_011", "textbook_example", "basic", None, "LL"),
    (12, _SK_B, "in_class_practice_007_012", "in_class_practice", "advanced", None, "LLL"),
    (13, _SK_Q, "in_class_practice_008_013", "concept_check", "basic", None, "Y"),
    (14, _SK_Q, "in_class_practice_009_014", "concept_check", "basic", None, "Y"),
    (15, _SK_B, "in_class_practice_010_015", "concept_check", "basic", None, "Y"),
    (16, _SK_B, "in_class_practice_011_016", "concept_check", "basic", None, "Y"),
    (17, _SK_B, "exercise_001_017", "section_assessment", "assessment", 1, "NNNNN"),
    (18, _SK_Q, "exercise_002_018", "section_assessment", "assessment", 2, "NNNNN"),
    (19, _SK_B, "exercise_003_019", "section_assessment", "assessment", 3, "NNNNNNL"),
    (20, _SK_B, "exercise_004_020", "section_assessment", "assessment", 4, "LLL"),
    (21, _SK_B, "exercise_005_021", "challenge", "assessment", 5, "YYYLLL"),
]
OPS = {}
for _o, _sk, _an, _kd, _st, _ap, _md in _TABLE:
    OPS["junior_kx_3down_21_src%02d" % _o] = {
        "order": _o, "skill_id": _sk, "source_anchor_id": _ANCHOR + _an,
        "source_kind": _kd, "stage": _st, "assessment_position": _ap, "modes": _md}
ORDER_TO_OP = {m["order"]: k for k, m in OPS.items()}
_raw_operations = sorted(OPS, key=lambda k: OPS[k]["order"])

RULE = ("四分位數規則：資料由小到大排列，共 N 筆。對 Q_k（k = 1、2、3），"
        "若 N×k÷4 為整數 a，取第 a 筆與第 a+1 筆的平均；"
        "若不是整數，取第（N×k÷4 的整數部分＋1）筆。")


# ----------------------------------------------------------------- numbers
def F(x, denominator=None):
    return Fraction(x, denominator) if denominator is not None else (x if isinstance(x, Fraction) else Fraction(x))


def fmt(v):
    """Canonical text of an exact rational (terminating decimal, else a/b)."""
    v = F(v)
    if v.denominator == 1:
        return str(v.numerator)
    t = v.denominator
    for p in (2, 5):
        while t % p == 0:
            t //= p
    if t != 1:
        return "%d/%d" % (v.numerator, v.denominator)
    s = format(Decimal(v.numerator) / Decimal(v.denominator), "f")
    return s.rstrip("0").rstrip(".") if "." in s else s


def quartiles(values):
    xs = sorted(F(v) for v in values)
    n = len(xs)
    out = []
    for k in (1, 2, 3):
        t = Fraction(n * k, 4)
        if t.denominator == 1:
            a = int(t)
            out.append((xs[a - 1] + xs[a]) / 2)
        else:
            out.append(xs[t.numerator // t.denominator])
    return tuple(out)


def five_number(values):
    xs = sorted(F(v) for v in values)
    return (xs[0],) + quartiles(xs) + (xs[-1],)


def expand(vals, counts):
    return [F(v) for v, c in zip(vals, counts) for _ in range(c)]


def _qsteps(xs):
    """Reference-solution lines for quartiles of a sorted list."""
    n = len(xs)
    lines = ["由小到大排列：" + "、".join(fmt(x) for x in xs) + "，N = %d。" % n]
    for k in (1, 2, 3):
        t = Fraction(n * k, 4)
        if t.denominator == 1:
            a = int(t)
            lines.append("N×%d÷4 = %d 為整數，Q%d = (第%d筆 + 第%d筆)÷2 = (%s + %s)÷2 = %s。" % (
                k, a, k, a, a + 1, fmt(xs[a - 1]), fmt(xs[a]), fmt((xs[a - 1] + xs[a]) / 2)))
        else:
            r = t.numerator // t.denominator + 1
            lines.append("N×%d÷4 = %s 不是整數，Q%d = 第 %d 筆 = %s。" % (k, fmt(t), k, r, fmt(xs[r - 1])))
    return lines


# --------------------------------------------------------------------- SVG
SVG_W = 360
_L, _R = 46, 338


def _n(x):
    s = ("%.2f" % x).rstrip("0").rstrip(".")
    return s if s not in ("-0", "") else "0"


def _t(x, y, s, anchor="middle", extra=""):
    return '<text x="%s" y="%s" text-anchor="%s"%s>%s</text>' % (
        _n(x), _n(y), anchor, (" " + extra) if extra else "", _esc(s))


class Axis:
    def __init__(self, lo, hi):
        self.lo, self.hi = F(lo), F(hi)

    def x(self, v):
        return round(_L + float((F(v) - self.lo) / (self.hi - self.lo)) * (_R - _L), 2)


def _wrap(h, body, label):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="100%%" '
            'style="max-width:%dpx;height:auto" role="img" aria-label="%s" '
            'font-family="sans-serif" font-size="11">%s</svg>' % (SVG_W, h, SVG_W, _esc(label), body))


def _nice_axis(lo_v, hi_v):
    span = F(hi_v) - F(lo_v)
    step = 50
    for s in (1, 2, 5, 10, 20, 50):
        if span / s <= 6:
            step = s
            break
    lo = math.floor(F(lo_v) / step) * step - step
    hi = math.ceil(F(hi_v) / step) * step + step
    return lo, hi, list(range(lo, hi + 1, step))


def _xaxis(ax, y, ticks):
    out = ['<line x1="%d" y1="%s" x2="%d" y2="%s" stroke="#333"/>' % (_L, _n(y), _R, _n(y))]
    for tk in ticks:
        X = ax.x(tk)
        out.append('<line data-tick="%s" x1="%s" y1="%s" x2="%s" y2="%s" stroke="#333"/>' % (
            fmt(tk), _n(X), _n(y), _n(X), _n(y + 4)))
        out.append(_t(X, y + 17, fmt(tk)))
    return "".join(out)


def _box_group(ax, five, ymid, key):
    mn, q1, q2, q3, mx = [ax.x(v) for v in five]
    h = 24
    top = ymid - h / 2
    attrs = " ".join('data-%s="%s"' % (k, fmt(v)) for k, v in zip(("min", "q1", "q2", "q3", "max"), five))
    st = 'stroke="#1f2937" stroke-width="1.5"'
    return (
        '<g data-kind="boxplot" data-label="%s" %s>' % (_esc(key), attrs)
        + '<line data-part="whisker-low" x1="%s" y1="%s" x2="%s" y2="%s" %s/>' % (_n(mn), _n(ymid), _n(q1), _n(ymid), st)
        + '<line data-part="cap-min" x1="%s" y1="%s" x2="%s" y2="%s" %s/>' % (_n(mn), _n(ymid - 7), _n(mn), _n(ymid + 7), st)
        + '<rect data-part="box" x="%s" y="%s" width="%s" height="%d" fill="#dbeafe" %s/>' % (_n(q1), _n(top), _n(q3 - q1), h, st)
        + '<line data-part="median" x1="%s" y1="%s" x2="%s" y2="%s" stroke="#b91c1c" stroke-width="2"/>' % (_n(q2), _n(top), _n(q2), _n(top + h))
        + '<line data-part="whisker-high" x1="%s" y1="%s" x2="%s" y2="%s" %s/>' % (_n(q3), _n(ymid), _n(mx), _n(ymid), st)
        + '<line data-part="cap-max" x1="%s" y1="%s" x2="%s" y2="%s" %s/>' % (_n(mx), _n(ymid - 7), _n(mx), _n(ymid + 7), st)
        + "</g>")


def boxes_svg(items, vline=None, vlabel="", label="盒狀圖", show_values=False):
    """items: list of (key, display_label, five-number tuple).  Shared axis."""
    allv = [v for _, _, f5 in items for v in f5] + ([F(vline)] if vline is not None else [])
    lo, hi, ticks = _nice_axis(min(allv), max(allv))
    ax = Axis(lo, hi)
    top = 40 if vline is not None else 16
    ph = 112 if show_values else 56
    axy = top + ph * len(items) + 4
    body = []
    for tk in ticks:
        X = ax.x(tk)
        body.append('<line x1="%s" y1="%d" x2="%s" y2="%s" stroke="#e5e7eb"/>' % (_n(X), top - 4, _n(X), _n(axy)))
    for i, (key, disp, f5) in enumerate(items):
        ymid = top + ph * i + (82 if show_values else ph / 2)
        body.append(_t(4, ymid + 4, disp, "start", 'font-weight="bold"'))
        body.append(_box_group(ax, f5, ymid, key))
        if show_values:
            # Put endpoint labels directly on the graph, with staggered rows.
            right = [-100.0] * 5
            for v in sorted(set(f5)):
                x = ax.x(v)
                label_text = fmt(v)
                half = 3.4 * len(label_text)
                j = next(j for j, end in enumerate(right) if x - half > end + 2)
                right[j] = x + half
                y = ymid - 21 - 13*j
                body.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="#64748b" stroke-width="0.6"/>' % (_n(x), _n(y+3), _n(x), _n(ymid-13)))
                body.append(_t(x,y,label_text))
    body.append(_xaxis(ax, axy, ticks))
    if vline is not None:
        X = ax.x(vline)
        body.append('<line data-kind="cutoff" data-value="%s" x1="%s" y1="%d" x2="%s" y2="%s" '
                    'stroke="#059669" stroke-width="1.5" stroke-dasharray="4 3"/>' % (
                        fmt(vline), _n(X), top - 8, _n(X), _n(axy)))
        body.append(_t(X, top - 14, vlabel, "middle", 'fill="#059669"'))
    return _wrap(axy + 26, "".join(body), label)


def _ytop(maxc):
    m = maxc + 1
    step = 1 if m <= 7 else 2 if m <= 14 else 5
    return step, math.ceil(m / step) * step


_PT, _PB = 36, 186


def _yaxis(step, top):
    out = ['<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#333"/>' % (_L, _PT, _L, _PB)]
    for v in range(0, top + 1, step):
        y = _PB - (_PB - _PT) * v / top
        out.append('<line data-ytick="%d" x1="%d" y1="%s" x2="%d" y2="%s" stroke="#333"/>' % (v, _L - 4, _n(y), _L, _n(y)))
        out.append(_t(_L - 7, y + 4, str(v), "end"))
        if v:
            out.append('<line x1="%d" y1="%s" x2="%d" y2="%s" stroke="#e5e7eb"/>' % (_L + 1, _n(y), _R, _n(y)))
    return "".join(out), (lambda c: _PB - (_PB - _PT) * c / top)


def hist_svg(start, width, counts, unit="", label="直方圖"):
    k = len(counts)
    bounds = [start + width * i for i in range(k + 1)]
    ax = Axis(bounds[0], bounds[-1])
    step, top = _ytop(max(counts))
    ya, yy = _yaxis(step, top)
    body = [ya]
    for i, c in enumerate(counts):
        x0, x1 = ax.x(bounds[i]), ax.x(bounds[i + 1])
        body.append('<rect data-kind="bar" data-lower="%d" data-upper="%d" data-count="%d" x="%s" y="%s" '
                    'width="%s" height="%s" fill="#93c5fd" stroke="#1e3a8a"/>' % (
                        bounds[i], bounds[i + 1], c, _n(x0), _n(yy(c)), _n(x1 - x0), _n(_PB - yy(c))))
        body.append(_t((x0 + x1) / 2, yy(c) - 4, str(c)))
    body.append(_xaxis(ax, _PB, bounds))
    body.append(_t(4, 14, "次數", "start"))
    body.append(_t(_R, _PB + 34, unit, "end"))
    return _wrap(_PB + 42, "".join(body), label)


def polygon_svg(start, width, counts, unit="", label="次數分配折線圖"):
    k = len(counts)
    bounds = [start + width * i for i in range(-1, k + 2)]  # one empty class each side
    ax = Axis(bounds[0], bounds[-1])
    step, top = _ytop(max(counts))
    ya, yy = _yaxis(step, top)
    body = [ya]
    ext = [0] + list(counts) + [0]
    mids = [F(bounds[j] + bounds[j + 1], 2) for j in range(len(ext))]
    pts = " ".join("%s,%s" % (_n(ax.x(m)), _n(yy(c))) for m, c in zip(mids, ext))
    body.append('<polyline data-kind="polygon" points="%s" fill="none" stroke="#b45309" stroke-width="2"/>' % pts)
    for m, c in zip(mids, ext):
        cx, cy = ax.x(m), yy(c)
        body.append('<circle data-kind="vertex" data-x="%s" data-count="%d" cx="%s" cy="%s" r="3" fill="#b45309"/>' % (
            fmt(m), c, _n(cx), _n(cy)))
        body.append(_t(cx, cy - 8, str(c)))
    body.append(_xaxis(ax, _PB, bounds))
    body.append(_t(4, 14, "次數", "start"))
    body.append(_t(_R, _PB + 34, unit, "end"))
    return _wrap(_PB + 42, "".join(body), label)


def bar_svg(vals, counts, unit="", label="次數長條圖"):
    ax = Axis(vals[0] - 1, vals[-1] + 1)
    step, top = _ytop(max(counts))
    ya, yy = _yaxis(step, top)
    body = [ya]
    for v, c in zip(vals, counts):
        x0, x1 = ax.x(F(v) - F(3, 10)), ax.x(F(v) + F(3, 10))
        body.append('<rect data-kind="bar" data-value="%d" data-count="%d" x="%s" y="%s" width="%s" height="%s" '
                    'fill="#86efac" stroke="#14532d"/>' % (v, c, _n(x0), _n(yy(c)), _n(x1 - x0), _n(_PB - yy(c))))
        body.append(_t(ax.x(v), yy(c) - 4, str(c)))
    body.append(_xaxis(ax, _PB, list(vals)))
    body.append(_t(4, 14, "次數", "start"))
    body.append(_t(_R, _PB + 34, unit, "end"))
    return _wrap(_PB + 42, "".join(body), label)


# ------------------------------------------------------------- generic bits
CONTEXTS = [("某班同學的數學小考成績", "分"), ("某社團成員每週的運動次數", "次"),
            ("某書店每日賣出的雜誌數量", "本"), ("某班同學每日閱讀時間", "分鐘"),
            ("某果園每棵樹採收的箱數", "箱"), ("某校社團每次活動的出席人數", "人")]
CONTEXT_TENTHS = ("某實驗小組測得的樹葉長度", "公分")
CONTEXT_GROUP = [("某班同學的體重", "公斤"), ("某班同學一週的運動時間", "分鐘"),
                 ("某校學生通勤所需時間", "分鐘"), ("某班同學的跳遠成績", "公分")]


def _ctx(rng, tenths=False):
    return list(CONTEXT_TENTHS) if tenths else list(rng.choice(CONTEXTS))


def _draw_values(rng, n, lo, hi, tenths=False, min_distinct=5):
    sc = 10 if tenths else 1
    while True:
        pool = rng.sample(range(lo * sc, hi * sc + 1), k=max(min_distinct + 1, (2 * n) // 3))
        vals = [Fraction(rng.choice(pool), sc) for _ in range(n)]
        d = len(set(vals))
        if min_distinct <= d < n:
            return vals


def _letters(modes):
    return modes


def _nums(vals):
    return "、".join(fmt(v) for v in vals)


def _ans(*items):
    return {"part_%d" % (i + 1): a for i, a in enumerate(items)}


Q_SUBS = ["(1) 第一四分位數 Q1 = ？", "(2) 第二四分位數（中位數）Q2 = ？", "(3) 第三四分位數 Q3 = ？"]


# ------------------------------------------------------------- generators
def g_raw(rng, c, odd):
    tenths = rng.random() < 0.35
    lo, hi = (10, 48) if tenths else (40, 98)
    while True:
        n = rng.choice([9, 11, 13, 15, 17, 19]) if odd else rng.choice([10, 14, 18])
        vals = _draw_values(rng, n, lo, hi, tenths)
        order = vals[:]
        if odd:
            rng.shuffle(order)
            if order == sorted(vals):
                continue
        else:
            order = sorted(vals)
        q = quartiles(vals)
        return {"kind": "raw", "ctx": _ctx(rng, tenths), "data": [fmt(v) for v in order],
                "sorted": not odd, "answer": _ans(*[fmt(x) for x in q])}


def r_raw(s):
    desc, unit = s["ctx"]
    note = "（已由小到大排列）" if s["sorted"] else "（尚未排序）"
    xs = sorted(F(v) for v in s["data"])
    return {"stem": "%s（單位：%s），共 %d 筆%s。\n資料：%s\n%s" % (
        desc, unit, len(xs), note, "、".join(s["data"]), RULE),
        "subs": Q_SUBS, "svgs": [], "choices": {}, "sol": _qsteps(xs)}


def _table_answers(vals, counts):
    xs = expand(vals, counts)
    return xs, quartiles(xs)


def g_table(rng, c, kind):
    if kind == "src04":
        while True:
            k = rng.randint(5, 7)
            counts = [rng.randint(2, 9) for _ in range(k)]
            if sum(counts) % 4 == 2 and 20 <= sum(counts) <= 44:
                break
        start, step = rng.randint(0, 5), 1
        zl = zh = False
    elif kind == "src05":
        while True:
            k = rng.randint(5, 7)
            counts = [rng.randint(1, 10) for _ in range(k)]
            if sum(counts) % 2 == 0 and 24 <= sum(counts) <= 48 and len(set(counts)) >= 4:
                break
        start, step = rng.choice([(60, 5), (5, 1), (70, 2)])
        zl = zh = False
    else:  # src10, src17
        pz = 0.4 if kind == "src10" else 0.6
        while True:
            k = rng.randint(5, 7)
            counts = [rng.randint(1, 9) for _ in range(k)]
            zl, zh = rng.random() < pz, rng.random() < pz
            if zl:
                counts[0] = 0
            if zh:
                counts[-1] = 0
            if 18 <= sum(counts) <= 46:
                break
        start, step = rng.choice([(0, 1), (1, 1), (2, 1), (10, 5)])
    vals = [start + step * i for i in range(k)]
    xs = expand(vals, counts)
    q = quartiles(xs)
    if kind in ("src04", "src05"):
        ans = _ans(*[fmt(x) for x in q])
    elif kind == "src10":
        ans = _ans(fmt(xs[-1] - xs[0]), fmt(q[2] - q[0]))
    else:
        ans = _ans(fmt(q[1]), fmt(q[0]), fmt(q[2]), fmt(xs[-1] - xs[0]), fmt(q[2] - q[0]))
    return {"kind": kind, "ctx": _ctx(rng), "values": vals, "counts": counts, "answer": ans}


def r_table(s):
    desc, unit = s["ctx"]
    vals, counts = s["values"], s["counts"]
    xs = expand(vals, counts)
    stem = "%s（單位：%s）的次數分配表如下（次數為 0 表示沒有人）：\n數值：%s\n次數：%s\n%s" % (
        desc, unit, _nums(vals), _nums(counts), RULE)
    k = s["kind"]
    if k in ("src04", "src05"):
        subs = Q_SUBS
    elif k == "src10":
        subs = ["(1) 全距 = ？（以最大值減最小值，只考慮次數大於 0 的數值）", "(2) 四分位距 IQR = Q3 − Q1 = ？"]
    else:
        subs = ["(1) 中位數 Q2 = ？", "(2) 第一四分位數 Q1 = ？", "(3) 第三四分位數 Q3 = ？",
                "(4) 全距 = ？（只考慮次數大於 0 的數值）", "(5) 四分位距 IQR = Q3 − Q1 = ？"]
    sol = ["把次數展開成 N = %d 筆資料。" % len(xs)] + _qsteps(xs)
    sol.append("最小值 %s、最大值 %s（只取次數大於 0 的數值），全距 = %s，IQR = Q3 − Q1 = %s。" % (
        fmt(xs[0]), fmt(xs[-1]), fmt(xs[-1] - xs[0]), fmt(quartiles(xs)[2] - quartiles(xs)[0])))
    return {"stem": stem, "subs": subs, "svgs": [], "choices": {}, "sol": sol}


def _class_of_rank(counts, r):
    cum = 0
    for i, c in enumerate(counts):
        cum += c
        if r <= cum:
            return i
    raise ValueError


def _quartile_class(counts, k):
    n = sum(counts)
    t = Fraction(n * k, 4)
    ranks = [int(t), int(t) + 1] if t.denominator == 1 else [t.numerator // t.denominator + 1]
    idx = {_class_of_rank(counts, r) for r in ranks}
    return idx.pop() if len(idx) == 1 else None


def g_hist(rng, c, kind):
    while True:
        k = rng.randint(5, 7) if kind != "src07" else rng.randint(5, 6)
        counts = [rng.randint(2, 12) for _ in range(k)]
        n = sum(counts)
        if not 30 <= n <= 70:
            continue
        if kind == "src06" and n % 4 != 0 and _quartile_class(counts, 3) is not None:
            break
        if kind == "src07" and n % 4 != 0 and _quartile_class(counts, 1) is not None:
            break
        if kind == "src18" and _quartile_class(counts, 1) is not None and _quartile_class(counts, 3) is not None:
            break
    width = rng.choice([5, 10])
    start = width * rng.randint(2, 6)
    ctx = list(rng.choice(CONTEXT_GROUP))
    lows = [start + width * i for i in range(k)]
    if kind == "src06":
        i = _quartile_class(counts, 3)
        ans = _ans(str(lows[i]), str(lows[i] + width))
    elif kind == "src07":
        i = _quartile_class(counts, 1)
        ans = _ans(str(lows[i]), str(lows[i] + width))
    else:
        i1, i3 = _quartile_class(counts, 1), _quartile_class(counts, 3)
        ans = _ans(str(n), str(lows[i1]), str(lows[i1] + width), str(lows[i3]), str(lows[i3] + width))
    return {"kind": kind, "ctx": ctx, "start": start, "width": width, "counts": counts, "answer": ans}


def r_hist(s):
    desc, unit = s["ctx"]
    st, w, counts = s["start"], s["width"], s["counts"]
    bounds = [st + w * i for i in range(len(counts) + 1)]
    n = sum(counts)
    k = s["kind"]
    if k == "src06":
        stem = ("%s（單位：%s）的直方圖如圖，各組組距相同，長條上方數字為該組次數；"
                "每組包含組下限、不含組上限。\n"
                "第三四分位數 Q3 的位置落在哪一組？請填入該組的下限與上限。\n%s" % (desc, unit, RULE))
        subs = ["(1) Q3 所在組的下限 = ？", "(2) Q3 所在組的上限 = ？"]
        svg = hist_svg(st, w, counts, unit, "直方圖")
        sol = ["總次數 N = %d。" % n, "N×3÷4 = %s 不是整數，Q3 為第 %d 筆。" % (fmt(Fraction(3 * n, 4)), 3 * n // 4 + 1)]
        i = _quartile_class(counts, 3)
    elif k == "src07":
        stem = ("%s（單位：%s）的次數分配折線圖如圖，折線的頂點位於各組組中點，頂點上方數字為該組次數；"
                "水平軸刻度為各組的組界（兩端另加一個次數為 0 的組）。每組包含組下限、不含組上限。\n"
                "第一四分位數 Q1 的位置落在哪一組？請填入該組的下限與上限（組界，不是組中點）。\n%s" % (desc, unit, RULE))
        subs = ["(1) Q1 所在組的下限 = ？", "(2) Q1 所在組的上限 = ？"]
        svg = polygon_svg(st, w, counts, unit, "次數分配折線圖")
        sol = ["各組次數：" + "、".join(map(str, counts)) + "，N = %d。" % n,
               "N×1÷4 = %s 不是整數，Q1 為第 %d 筆。" % (fmt(Fraction(n, 4)), n // 4 + 1)]
        i = _quartile_class(counts, 1)
    else:
        stem = ("%s（單位：%s）的直方圖如圖，各組組距相同，長條上方數字為該組次數；每組包含組下限、不含組上限。\n"
                "請先求總人數 N，再分別找出 Q1、Q3 所在的組（填入組的下限與上限）。\n%s" % (desc, unit, RULE))
        subs = ["(1) 總次數 N = ？", "(2) Q1 所在組的下限 = ？", "(3) Q1 所在組的上限 = ？",
                "(4) Q3 所在組的下限 = ？", "(5) Q3 所在組的上限 = ？"]
        svg = hist_svg(st, w, counts, unit, "直方圖")
        sol = ["總次數 N = %d。" % n]
        i = None
    if i is not None:
        cum = sum(counts[:i])
        sol.append("累積次數到第 %d 組前為 %d 筆，到第 %d 組為 %d 筆，所以所求位置在組界 %d～%d。" % (
            i, cum, i + 1, cum + counts[i], bounds[i], bounds[i + 1]))
    else:
        for kk in (1, 3):
            j = _quartile_class(counts, kk)
            sol.append("Q%d 所需的資料位置都在組界 %d～%d 這一組。" % (kk, bounds[j], bounds[j + 1]))
    return {"stem": stem, "subs": subs, "svgs": [svg], "choices": {}, "sol": sol}


# --- box plot choice
def _pick_distractors(rng, correct, cands, need=2):
    gap = max(Fraction(1), (correct[4] - correct[0]) / 14)
    shift = math.ceil(gap)
    chosen = []

    def ok(t):
        if any(t[i] > t[i + 1] for i in range(4)) or t[0] < 0 or t[1] >= t[3] or t[0] >= t[4]:
            return False
        for o in [correct] + chosen:
            if max(abs(t[i] - o[i]) for i in range(5)) < gap:
                return False
        return True

    for t in cands:
        t = tuple(F(v) for v in t)
        if len(chosen) < need and ok(t):
            chosen.append(t)
    guard = 0
    while len(chosen) < need and guard < 5000:
        guard += 1
        t = list(correct)
        for i in rng.sample(range(5), rng.choice([1, 2])):
            t[i] += rng.choice([-1, 1]) * (shift + rng.randint(0, 4))
        t = tuple(t)
        if ok(t):
            chosen.append(t)
    return chosen


def _interp(xs, k):
    xs = sorted(F(v) for v in xs)
    pos = Fraction((len(xs) - 1) * k, 4)
    f = pos.numerator // pos.denominator
    if pos == f:
        return xs[f]
    return xs[f] + (pos - f) * (xs[f + 1] - xs[f])


def _shuffle_opts(rng, correct, wrong):
    opts = [tuple(correct)] + [tuple(w) for w in wrong]
    rng.shuffle(opts)
    return [[fmt(v) for v in o] for o in opts], "ABC"[opts.index(tuple(correct))]


def g_box_raw(rng, c, kind):
    while True:
        if kind == "src08":
            n = rng.choice([12, 16, 20])
        else:
            n = rng.choice([7, 11, 15, 19])
        vals = _draw_values(rng, n, 20, 95, False, min_distinct=6)
        xs = sorted(vals)
        f5 = five_number(xs)
        if not (f5[0] < f5[1] < f5[3] < f5[4]):
            continue
        if kind == "src08":
            a, b = n // 4, 3 * n // 4
            cands = [(xs[1], f5[1], f5[2], f5[3], xs[-2]),
                     (xs[0], xs[a - 1], f5[2], xs[b - 1], xs[-1]),
                     (xs[0], xs[a], f5[2], xs[b], xs[-1]),
                     (xs[0], f5[1], xs[n // 2 - 1], f5[3], xs[-1])]
            wrong = _pick_distractors(rng, f5, cands)
        else:
            ip = (xs[0], _interp(xs, 1), _interp(xs, 2), _interp(xs, 3), xs[-1])
            cands = [ip, (xs[1], f5[1], f5[2], f5[3], xs[-2]), (xs[0], f5[1], xs[(n - 1) // 2 - 1], f5[3], xs[-1])]
            wrong = _pick_distractors(rng, f5, cands)
            if tuple(ip) not in [tuple(w) for w in wrong]:
                continue
        if len(wrong) < 2:
            continue
        order = xs if kind == "src08" else rng.sample(xs, n)
        opts, letter = _shuffle_opts(rng, f5, wrong)
        ans = _ans(*[fmt(v) for v in f5], letter)
        return {"kind": kind, "ctx": _ctx(rng), "data": [fmt(v) for v in order], "sorted": kind == "src08",
                "options": opts, "answer": ans}


def _opts_svg(opts):
    items = [("ABC"[i], "ABC"[i], tuple(F(v) for v in o)) for i, o in enumerate(opts)]
    return boxes_svg(items, label="三個橫向盒狀圖 A、B、C", show_values=True)


_OPT_MEANING = "選項 A、B、C 分別是圖中由上而下標示 A、B、C 的三個橫向盒狀圖（鬚端點為最小值與最大值，盒子兩端為 Q1、Q3，紅線為中位數）。"


def r_box_raw(s):
    desc, unit = s["ctx"]
    xs = sorted(F(v) for v in s["data"])
    f5 = five_number(xs)
    note = "（已由小到大排列）" if s["sorted"] else "（尚未排序）"
    stem = "%s（單位：%s），共 %d 筆%s。\n資料：%s\n%s\n%s" % (
        desc, unit, len(xs), note, "、".join(s["data"]), RULE, _OPT_MEANING)
    subs = ["(1) 最小值 = ？", "(2) 第一四分位數 Q1 = ？", "(3) 中位數 Q2 = ？", "(4) 第三四分位數 Q3 = ？",
            "(5) 最大值 = ？", "(6) 哪一個盒狀圖（A、B、C）是這組資料正確的盒狀圖？"]
    sol = _qsteps(xs) + ["五數摘要：最小值 %s、Q1 %s、Q2 %s、Q3 %s、最大值 %s；鬚線延伸到真正的最小值與最大值，故選 %s。" % (
        fmt(f5[0]), fmt(f5[1]), fmt(f5[2]), fmt(f5[3]), fmt(f5[4]), s["answer"]["part_6"])]
    return {"stem": stem, "subs": subs, "svgs": [_opts_svg(s["options"])],
            "choices": {"part_6": {"A": "圖中標示 A 的盒狀圖", "B": "圖中標示 B 的盒狀圖", "C": "圖中標示 C 的盒狀圖"}},
            "sol": sol}


def g_bar19(rng, c):
    while True:
        k = rng.randint(7, 9)
        counts = [rng.randint(0, 9) for _ in range(k)]
        if rng.random() < 0.6:
            counts[0] = 0
        if rng.random() < 0.6:
            counts[-1] = 0
        if sum(counts) < 24 or sum(counts) > 52 or counts.count(0) == 0:
            continue
        start = rng.randint(2, 6)
        vals = [start + i for i in range(k)]
        xs = expand(vals, counts)
        f5 = five_number(xs)
        if not (f5[0] < f5[1] < f5[3] < f5[4]):
            continue
        distinct = [v for v, cn in zip(vals, counts) if cn > 0]
        un = five_number(distinct) if len(distinct) >= 5 else None
        ip = (xs[0], _interp(xs, 1), _interp(xs, 2), _interp(xs, 3), xs[-1])
        cands = []
        if un:
            cands.append(un)
        cands.append((F(vals[0]), f5[1], f5[2], f5[3], F(vals[-1])))
        cands.append(ip)
        wrong = _pick_distractors(rng, f5, cands)
        if len(wrong) < 2:
            continue
        opts, letter = _shuffle_opts(rng, f5, wrong)
        iqr = f5[3] - f5[1]
        ans = _ans(*[fmt(v) for v in f5], fmt(iqr), letter)
        return {"kind": "src19", "ctx": _ctx(rng), "values": vals, "counts": counts, "options": opts, "answer": ans}


def r_bar19(s):
    desc, unit = s["ctx"]
    vals, counts = s["values"], s["counts"]
    xs = expand(vals, counts)
    f5 = five_number(xs)
    stem = ("%s（單位：%s）的次數長條圖如圖（長條上方數字為次數，次數 0 的數值也標出）。\n%s\n%s" % (
        desc, unit, RULE, _OPT_MEANING + "（盒狀圖的最小值、最大值指有人出現的最小與最大數值。）"))
    subs = ["(1) 最小值 = ？", "(2) 第一四分位數 Q1 = ？", "(3) 中位數 Q2 = ？", "(4) 第三四分位數 Q3 = ？",
            "(5) 最大值 = ？", "(6) 四分位距 IQR = ？", "(7) 哪一個盒狀圖（A、B、C）是正確的？"]
    sol = ["將次數展開，N = %d。" % len(xs)] + _qsteps(xs) + [
        "最小值 %s、最大值 %s（只看次數大於 0 的數值），IQR = %s，答案為 %s。" % (
            fmt(f5[0]), fmt(f5[4]), fmt(f5[3] - f5[1]), s["answer"]["part_7"])]
    return {"stem": stem, "subs": subs, "svgs": [bar_svg(vals, counts, unit), _opts_svg(s["options"])],
            "choices": {"part_7": {"A": "圖中標示 A 的盒狀圖", "B": "圖中標示 B 的盒狀圖", "C": "圖中標示 C 的盒狀圖"}},
            "sol": sol}


# --- pairs of summaries
def _split(rng, total):
    a = rng.randint(1, total - 1)
    return a, total - a


def _five(m, u, v, w, z):
    return (m, m + u, m + u + v, m + u + v + w, m + u + v + w + z)


def _pair(rng, rel_r, rel_i, m_lo=30, m_hi=55):
    while True:
        iqr1, tail1 = rng.randint(6, 16), rng.randint(4, 14)
        iqr2 = iqr1 - rel_i * rng.randint(2, 5)
        r2 = iqr1 + tail1 - rel_r * rng.randint(2, 6)
        tail2 = r2 - iqr2
        if iqr2 < 2 or tail2 < 2:
            continue
        out = []
        for iq, tl in ((iqr1, tail1), (iqr2, tail2)):
            v, w = _split(rng, iq)
            u, z = _split(rng, tl)
            out.append(_five(rng.randint(m_lo, m_hi), u, v, w, z))
        return out


def _cmp(a, b):
    return "A" if a > b else "B" if a < b else "C"


def _rng_iqr(f):
    return f[4] - f[0], f[3] - f[1]


CMP_CHOICES = {"A": "第一組較大", "B": "第二組較大", "C": "兩組相同"}


def g_two11(rng, c):
    rel_r, rel_i = rng.choice([(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)])
    f1, f2 = _pair(rng, rel_r, rel_i)
    (r1, i1), (r2, i2) = _rng_iqr(f1), _rng_iqr(f2)
    return {"kind": "src11", "f1": [fmt(v) for v in f1], "f2": [fmt(v) for v in f2],
            "answer": _ans(_cmp(r1, r2), _cmp(i1, i2))}


def _summary_text(label, f):
    return "%s：最小值 %s、Q1 %s、Q2 %s、Q3 %s、最大值 %s" % (label, *[fmt(v) for v in f])


def r_two11(s):
    f1, f2 = tuple(F(v) for v in s["f1"]), tuple(F(v) for v in s["f2"])
    stem = ("第一組與第二組的成績盒狀圖如圖（單位：分；鬚端點為最小值與最大值，盒子兩端為 Q1、Q3，紅線為中位數）。\n"
            "選項意義：A＝第一組較大；B＝第二組較大；C＝兩組相同。")
    subs = ["(1) 哪一組的全距較大？（A、B、C）", "(2) 哪一組的四分位距 IQR 較大？（A、B、C）"]
    (r1, i1), (r2, i2) = _rng_iqr(f1), _rng_iqr(f2)
    sol = ["全距：第一組 %s，第二組 %s。" % (fmt(r1), fmt(r2)), "IQR：第一組 %s，第二組 %s。" % (fmt(i1), fmt(i2))]
    svg = boxes_svg([("first", "第一組", f1), ("second", "第二組", f2)], label="兩組盒狀圖", show_values=True)
    return {"stem": stem, "subs": subs, "svgs": [svg],
            "choices": {"part_1": CMP_CHOICES, "part_2": CMP_CHOICES}, "sol": sol}


def g_two12(rng, c):
    while True:
        rel_r, rel_i = rng.choice([(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)])
        p1, p2 = _pair(rng, rel_r, rel_i, 20, 35)
        low_first = rng.random() < 0.5
        lo_g, hi_g = (p1, p2) if low_first else (p2, p1)
        g = rng.randint(2, 6)
        off = lo_g[2] + g - hi_g[1]
        hi_g = tuple(v + off for v in hi_g)
        if hi_g[4] > 100:
            continue
        cut = lo_g[2] + rng.randint(1, g - 1)
        f1, f2 = (lo_g, hi_g) if low_first else (hi_g, lo_g)
        (r1, i1), (r2, i2) = _rng_iqr(f1), _rng_iqr(f2)
        return {"kind": "src12", "f1": [fmt(v) for v in f1], "f2": [fmt(v) for v in f2], "cut": cut,
                "answer": _ans(_cmp(r1, r2), _cmp(i1, i2), "A" if low_first else "B")}


def r_two12(s):
    f1, f2 = tuple(F(v) for v in s["f1"]), tuple(F(v) for v in s["f2"])
    cut = s["cut"]
    stem = ("第一組與第二組人數相同，成績盒狀圖如圖（單位：分；鬚端點為最小值與最大值，盒子兩端為 Q1、Q3，紅線為中位數），"
            "綠色虛線標出 c = %d 分。\n"
            "選項意義：A＝第一組較大（較多）；B＝第二組較大（較多）；C＝兩組相同（一樣多）。" % cut)
    subs = ["(1) 哪一組的全距較大？（A、B、C）", "(2) 哪一組的四分位距 IQR 較大？（A、B、C）",
            "(3) 成績低於 c 分的人數，哪一組較多？（A、B、C）"]
    (r1, i1), (r2, i2) = _rng_iqr(f1), _rng_iqr(f2)
    low = "第一組" if s["answer"]["part_3"] == "A" else "第二組"
    sol = ["全距：第一組 %s，第二組 %s。" % (fmt(r1), fmt(r2)), "IQR：第一組 %s，第二組 %s。" % (fmt(i1), fmt(i2)),
           "%s的中位數 Q2 小於 c，所以至少一半的人低於 c；另一組的 Q1 大於 c，所以低於 c 的人至多四分之一。故%s較多。" % (low, low)]
    svg = boxes_svg([("first", "第一組", f1), ("second", "第二組", f2)], vline=cut, vlabel="c = %d" % cut, label="兩組盒狀圖", show_values=True)
    return {"stem": stem, "subs": subs, "svgs": [svg],
            "choices": {"part_1": CMP_CHOICES, "part_2": CMP_CHOICES, "part_3": CMP_CHOICES}, "sol": sol}


# --- concept checks
YN = ("是", "否")


def _tf(c, default):
    t = (c or {}).get("truth")
    return default if t is None else bool(t)


def g_c13(rng, c):
    want = _tf(c, rng.random() < 0.5)
    kinds = [("distinct", "Q1、Q2、Q3 三個數兩兩不相等"), ("q1q2", "Q1 與 Q2 相等"), ("q2q3", "Q2 與 Q3 相等")]
    while True:
        n = rng.choice([8, 9, 10, 11, 12, 13, 14])
        pool_k = rng.choice([3, 4, 5, 8, 10])
        pool = rng.sample(range(1, 40), pool_k)
        data = [rng.choice(pool) for _ in range(n)]
        q = quartiles(data)
        kd, text = rng.choice(kinds)
        truth = (len({q[0], q[1], q[2]}) == 3) if kd == "distinct" else (q[0] == q[1] if kd == "q1q2" else q[1] == q[2])
        if truth == want:
            return {"kind": "src13", "data": [str(v) for v in data], "claim": kd, "claim_text": text,
                    "answer": _ans("是" if truth else "否")}


def r_c13(s):
    xs = sorted(F(v) for v in s["data"])
    q = quartiles(xs)
    stem = "一組資料共 %d 筆（尚未排序）：\n資料：%s\n%s\n敘述：這組資料的%s。" % (len(xs), "、".join(s["data"]), RULE, s["claim_text"])
    sol = _qsteps(xs) + ["Q1 = %s，Q2 = %s，Q3 = %s；資料有重複時四分位數可以相等，所以要依實際數值判斷。" % tuple(fmt(v) for v in q)]
    return {"stem": stem, "subs": ["(1) 上面的敘述是否正確？（是／否）"], "svgs": [],
            "choices": {"part_1": {"是": "敘述正確", "否": "敘述不正確"}}, "sol": sol}


def g_c14(rng, c):
    want = _tf(c, rng.random() < 0.5)
    while True:
        n = rng.choice([7, 8, 9, 10, 11, 12, 13])
        data = _draw_values(rng, n, 10, 60, False, min_distinct=5)
        rng.shuffle(data)
        xs = sorted(data)
        q1 = quartiles(xs)[0]
        if want:
            claim = q1
        else:
            pool = set(xs[max(0, n // 4 - 1): n // 4 + 3])
            pool |= {(xs[i] + xs[i + 1]) / 2 for i in range(max(0, n // 4 - 1), min(n - 1, n // 4 + 2))}
            pool.discard(q1)
            if not pool:
                continue
            claim = rng.choice(sorted(pool))
        return {"kind": "src14", "data": [fmt(v) for v in data], "claim": fmt(claim),
                "answer": _ans("是" if claim == q1 else "否")}


def r_c14(s):
    xs = sorted(F(v) for v in s["data"])
    stem = "一組資料共 %d 筆（尚未排序）：\n資料：%s\n%s\n小華說：這組資料的第一四分位數 Q1 = %s。" % (
        len(xs), "、".join(s["data"]), RULE, s["claim"])
    return {"stem": stem, "subs": ["(1) 小華的說法是否正確？（是／否）"], "svgs": [],
            "choices": {"part_1": {"是": "說法正確", "否": "說法不正確"}}, "sol": _qsteps(xs)}


_FIVE_NAMES = ["最小值", "Q1", "Q2", "Q3", "最大值"]


def g_c15(rng, c):
    want = _tf(c, rng.random() < 0.5)
    if rng.random() < 0.5:
        if want:
            known = list(range(5))
        else:
            known = sorted(rng.sample(range(5), rng.choice([3, 4])))
            if rng.random() < 0.3:
                known = [1, 2, 3]
        extra = rng.choice([[], ["全距"]]) if not want else []
        return {"kind": "src15", "mode": "known", "known": [_FIVE_NAMES[i] for i in known] + extra,
                "answer": _ans("是" if want else "否")}
    k = 5 if want else rng.choice([3, 4])
    return {"kind": "src15", "mode": "count", "k": k, "answer": _ans("是" if k == 5 else "否")}


def r_c15(s):
    if s["mode"] == "known":
        text = "已知一組資料的%s，就足以畫出鬚端點為最小值與最大值的完整盒狀圖。" % "、".join(s["known"])
        need = "完整盒狀圖需要最小值、Q1、Q2、Q3、最大值這五個數；已知的是：" + "、".join(s["known"]) + "。"
    else:
        text = "要畫出鬚端點為最小值與最大值的完整盒狀圖，只要知道其中 %d 個不同的五數摘要（最小值、Q1、Q2、Q3、最大值）就足夠了。" % s["k"]
        need = "需要全部五個數（最小值、Q1、Q2、Q3、最大值）才能畫出完整盒狀圖。"
    return {"stem": "敘述：" + text, "subs": ["(1) 上面的敘述是否正確？（是／否）"], "svgs": [],
            "choices": {"part_1": {"是": "敘述正確", "否": "敘述不正確"}}, "sol": [need]}


def g_c16(rng, c):
    want = _tf(c, rng.random() < 0.5)
    while True:
        n = rng.randint(6, 12)
        data = _draw_values(rng, n, 10, 90, False, min_distinct=4)
        rng.shuffle(data)
        xs = sorted(data)
        mx, mn = xs[-1], xs[0]
        if want:
            cm, cn, cr = mx, mn, mx - mn
        else:
            t = rng.choice(["range", "max", "min"])
            if t == "range":
                cm, cn = mx, mn
                cr = mx - mn + rng.choice([-2, -1, 1, 2, 10])
            elif t == "max":
                cm, cn = xs[-2], mn
                cr = cm - cn
            else:
                cm, cn = mx, xs[1]
                cr = cm - cn
            if (cm, cn, cr) == (mx, mn, mx - mn):
                continue
        truth = cm == mx and cn == mn and cr == mx - mn
        return {"kind": "src16", "data": [fmt(v) for v in data], "cmax": fmt(cm), "cmin": fmt(cn), "crange": fmt(cr),
                "answer": _ans("是" if truth else "否")}


def r_c16(s):
    xs = sorted(F(v) for v in s["data"])
    stem = "一組資料共 %d 筆（尚未排序）：\n資料：%s\n小明說：最大值是 %s，最小值是 %s，所以全距是 %s。" % (
        len(xs), "、".join(s["data"]), s["cmax"], s["cmin"], s["crange"])
    sol = ["實際最大值 %s、最小值 %s，全距 = %s。" % (fmt(xs[-1]), fmt(xs[0]), fmt(xs[-1] - xs[0]))]
    return {"stem": stem, "subs": ["(1) 小明的三個數值（最大值、最小值、全距）是否全部正確？（是／否）"], "svgs": [],
            "choices": {"part_1": {"是": "三個數值全部正確", "否": "至少有一個數值不正確"}}, "sol": sol}


# --- three groups
def _band(f, s):
    s = F(s)
    if s in f:
        return None
    if s < f[0]:
        return -1
    if s > f[4]:
        return 4
    return sum(1 for v in f if v < s) - 1


BAND_NAMES = ["最小值～Q1", "Q1～Q2", "Q2～Q3", "Q3～最大值"]


def g_three20(rng, c):
    while True:
        s = rng.randint(55, 85)
        bands = rng.sample(range(4), 3)
        groups = []
        for b in bands:
            f = [0] * 5
            f[b] = s - rng.randint(1, 8)
            f[b + 1] = s + rng.randint(1, 8)
            for i in range(b - 1, -1, -1):
                f[i] = f[i + 1] - rng.randint(2, 12)
            for i in range(b + 2, 5):
                f[i] = f[i - 1] + rng.randint(2, 12)
            groups.append(tuple(f))
        if min(g[0] for g in groups) < 10 or max(g[4] for g in groups) > 100:
            continue
        rg = [g[4] - g[0] for g in groups]
        iq = [g[3] - g[1] for g in groups]
        if len(set(rg)) < 3 or len(set(iq)) < 3:
            continue
        low = bands.index(min(bands))
        return {"kind": "src20", "score": s, "groups": [[fmt(v) for v in g] for g in groups],
                "answer": _ans("ABC"[iq.index(min(iq))], "ABC"[rg.index(max(rg))], "ABC"[low])}


def r_three20(s):
    gs = [tuple(F(v) for v in g) for g in s["groups"]]
    sc = s["score"]
    stem = ("A、B、C 三組的成績盒狀圖如圖（單位：分；鬚端點為最小值與最大值，盒子兩端為 Q1、Q3，紅線為中位數），"
            "綠色虛線標出同一個分數 s = %d 分。\n"
            "作答時 A、B、C 都是指組別。「名次最差」是指分數 s 在該組中的相對位置最低（落在最靠下的四分位區間）。" % sc)
    subs = ["(1) 哪一組的四分位距 IQR 最小？（A、B、C）", "(2) 哪一組的全距最大？（A、B、C）",
            "(3) 同樣得到 s 分，在哪一組的名次最差？（A、B、C）"]
    grp = {"A": "A 組", "B": "B 組", "C": "C 組"}
    sol = ["IQR：" + "、".join("%s 組 %s" % ("ABC"[i], fmt(g[3] - g[1])) for i, g in enumerate(gs)) + "。",
           "全距：" + "、".join("%s 組 %s" % ("ABC"[i], fmt(g[4] - g[0])) for i, g in enumerate(gs)) + "。",
           "s 所在區間：" + "、".join("%s 組在「%s」" % ("ABC"[i], BAND_NAMES[_band(g, sc)]) for i, g in enumerate(gs)) + "。"]
    svg = boxes_svg([("ABC"[i], "%s 組" % "ABC"[i], g) for i, g in enumerate(gs)], vline=sc, vlabel="s = %d" % sc,
                    label="三組盒狀圖", show_values=True)
    return {"stem": stem, "subs": subs, "svgs": [svg],
            "choices": {"part_1": grp, "part_2": grp, "part_3": grp}, "sol": sol}


def _rand_five(rng):
    return _five(rng.randint(20, 70), *[rng.randint(2, 14) for _ in range(4)])


def g_three21(rng, c):
    for _ in range(20000):
        want = [rng.random() < 0.5 for _ in range(3)]
        gs = [_rand_five(rng) for _ in range(3)]
        if any(f[4]>100 for f in gs):continue
        pairs = [(x, y) for x in range(3) for y in range(3) if x != y]
        if len({g[1] for g in gs}) < 3:
            continue
        c1 = [(x, y) for x, y in pairs if (gs[x][3] > gs[y][4] if want[0] else gs[y][4] >= gs[x][4])]
        lo_s, hi_s = min(g[0] for g in gs), max(g[4] for g in gs)
        c2 = []
        for x, y in pairs:
            if x < y:
                for sc in range(lo_s, hi_s + 1):
                    bx, by = _band(gs[x], sc), _band(gs[y], sc)
                    if bx in (0, 1, 2, 3) and by in (0, 1, 2, 3) and (bx == by) == want[1]:
                        c2.append((x, y, sc))
        c3 = [(x, y) for x, y in pairs if (gs[x][1] > gs[y][1] if want[2] else gs[x][1] < gs[y][1])]
        if not (c1 and c2 and c3):
            continue
        p1, p2, p3 = rng.choice(c1), rng.choice(c2), rng.choice(c3)
        perms = [rng.sample(range(3), 3) for _ in range(3)]
        corr = [0 if want[0] else 2, 0 if want[1] else 1, 0 if want[2] else 1]
        letters = ["ABC"[perms[i].index(corr[i])] for i in range(3)]
        ans = _ans(*["是" if w else "否" for w in want], *letters)
        return {"kind": "src21", "groups": [[fmt(v) for v in g] for g in gs], "p1": list(p1),
                "p2": [p2[0], p2[1]], "score": p2[2], "p3": list(p3), "perms": perms, "answer": ans}
    raise RuntimeError("src21 generation failed")


def _meanings21(s):
    (x1, y1), (x2, y2), (x3, y3) = s["p1"], s["p2"], s["p3"]
    N = lambda i: "ABC"[i] + " 組"
    sc = s["score"]
    base = [
        [("%s 的 Q3 高於 %s 的最大值，所以 %s 至少四分之一的人高於 %s 的最高分" % (N(x1), N(y1), N(x1), N(y1))),
         ("%s 的 Q3 高於 %s 的 Q3，所以 %s 至少四分之一的人高於 %s 的最高分" % (N(x1), N(y1), N(x1), N(y1))),
         ("%s 的最大值不低於 %s 的最大值，所以 %s 沒有人高於 %s 的最高分" % (N(y1), N(x1), N(x1), N(y1)))],
        ["s = %d 在 %s 與 %s 落在相同的四分位區間，所以相對位置相同" % (sc, N(x2), N(y2)),
         "s = %d 在 %s 與 %s 落在不同的四分位區間，所以相對位置不同" % (sc, N(x2), N(y2)),
         "只要分數相同，在各組的名次就一定相同，與組別無關"],
        ["%s 盒子的左端（Q1）在 %s 盒子左端的右邊（較大）" % (N(x3), N(y3)),
         "%s 盒子的左端（Q1）在 %s 盒子左端的左邊（較小）" % (N(x3), N(y3)),
         "只要比較兩組鬚線最左端（最小值）就能決定 Q1 的大小"],
    ]
    return base


def r_three21(s):
    gs = [tuple(F(v) for v in g) for g in s["groups"]]
    (x1, y1), (x2, y2), (x3, y3) = s["p1"], s["p2"], s["p3"]
    sc = s["score"]
    N = lambda i: "ABC"[i] + " 組"
    stem = ("A、B、C 三組人數相同，成績盒狀圖如圖（單位：分；鬚端點為最小值與最大值，盒子兩端為 Q1、Q3，紅線為中位數），"
            "綠色虛線標出分數 s = %d 分。\n"
            "請由圖判斷；「A 組」「B 組」「C 組」是組別，理由選項另以 A、B、C 作答。\n"
            "理由選項的意義在每個小題下列出。" % sc)
    stmts = [
        "(1) 敘述：%s 至少有四分之一的人，成績高於 %s 的最高分。是否正確？（是／否）" % (N(x1), N(y1)),
        "(2) 敘述：若 %s 某人與 %s 某人的分數都是 s = %d 分，則兩人在各自組內所屬的四分位區間（最小值～Q1、Q1～Q2、Q2～Q3、Q3～最大值）相同。是否正確？（是／否）" % (N(x2), N(y2), sc),
        "(3) 敘述：%s 的 Q1 大於 %s 的 Q1。是否正確？（是／否）" % (N(x3), N(y3)),
    ]
    meanings = _meanings21(s)
    subs = list(stmts)
    choices = {}
    for i in range(3):
        opts = {"ABC"[j]: meanings[i][s["perms"][i][j]] for j in range(3)}
        subs.append("(%d) 第 (%d) 小題的理由，請選 A、B 或 C。選項 A：%s；選項 B：%s；選項 C：%s。" % (
            4 + i, 1 + i, opts["A"], opts["B"], opts["C"]))
        choices["part_%d" % (4 + i)] = opts
    for k in (1, 2, 3):
        choices["part_%d" % k] = {"是": "敘述正確", "否": "敘述不正確"}
    sol = ["(1) Q3(%s) = %s，Max(%s) = %s，Max(%s) = %s。" % (N(x1), fmt(gs[x1][3]), N(y1), fmt(gs[y1][4]), N(x1), fmt(gs[x1][4])),
           "(2) s 在 %s 落在「%s」，在 %s 落在「%s」。" % (N(x2), BAND_NAMES[_band(gs[x2], sc)], N(y2), BAND_NAMES[_band(gs[y2], sc)]),
           "(3) Q1(%s) = %s，Q1(%s) = %s。" % (N(x3), fmt(gs[x3][1]), N(y3), fmt(gs[y3][1]))]
    svg = boxes_svg([("ABC"[i], "%s 組" % "ABC"[i], g) for i, g in enumerate(gs)], vline=sc, vlabel="s = %d" % sc,
                    label="三組盒狀圖", show_values=True)
    return {"stem": stem, "subs": subs, "svgs": [svg], "choices": choices, "sol": sol}


GEN = {
    "src02": lambda r, c: g_raw(r, c, False), "src03": lambda r, c: g_raw(r, c, True),
    "src04": lambda r, c: g_table(r, c, "src04"), "src05": lambda r, c: g_table(r, c, "src05"),
    "src06": lambda r, c: g_hist(r, c, "src06"), "src07": lambda r, c: g_hist(r, c, "src07"),
    "src08": lambda r, c: g_box_raw(r, c, "src08"), "src09": lambda r, c: g_box_raw(r, c, "src09"),
    "src10": lambda r, c: g_table(r, c, "src10"), "src11": g_two11, "src12": g_two12,
    "src13": g_c13, "src14": g_c14, "src15": g_c15, "src16": g_c16,
    "src17": lambda r, c: g_table(r, c, "src17"), "src18": lambda r, c: g_hist(r, c, "src18"),
    "src19": g_bar19, "src20": g_three20, "src21": g_three21,
}
REN = {
    "src02": r_raw, "src03": r_raw, "src04": r_table, "src05": r_table, "src06": r_hist, "src07": r_hist,
    "src08": r_box_raw, "src09": r_box_raw, "src10": r_table, "src11": r_two11, "src12": r_two12,
    "src13": r_c13, "src14": r_c14, "src15": r_c15, "src16": r_c16, "src17": r_table, "src18": r_hist,
    "src19": r_bar19, "src20": r_three20, "src21": r_three21,
}


# ------------------------------------------------------------------ API
def _check_seed(seed):
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an int")


def _raw_build(*, seed, domain_operation, constraints=None):
    if domain_operation not in OPS:
        raise ValueError("unknown operation: %r" % (domain_operation,))
    _check_seed(seed)
    cons = dict(constraints or {})
    rng = random.Random("%s|%d|%s" % (domain_operation, seed, repr(sorted(cons.items()))))
    spec = GEN[domain_operation[-5:]](rng, cons)
    answer = spec.pop("answer")
    return {"domain_operation": domain_operation, "answer": answer,
            "givens": {"seed": seed, "source_anchor_id": OPS[domain_operation]["source_anchor_id"]},
            "constraints": cons, "spec": spec}


def _raw_validate(built):
    try:
        op = built["domain_operation"]
        seed = built["givens"]["seed"]
        cons = built.get("constraints") or {}
        again = _raw_build(seed=seed, domain_operation=op, constraints=cons)
    except (KeyError, TypeError, AttributeError) as exc:
        raise ValueError("malformed build: %s" % exc)
    if again != built:
        raise ValueError("build does not match a deterministic rebuild (tampered)")
    return True


def _part_contract(key, mode, prompt):
    if mode == "N":
        return {"key": key, "answer_type": "number", "checker": "rational_checker",
                "equivalence": "numeric_equivalence", "input_type": "number", "prompt": prompt}
    ch = ["是", "否"] if mode == "Y" else ["A", "B", "C"]
    return {"key": key, "answer_type": "yes_no" if mode == "Y" else "A_B_C", "checker": "text_short_checker",
            "normalization": "normalized_string", "input_type": "select", "choices": ch, "prompt": prompt}


def _raw_adapt(built):
    _raw_validate(built)
    op = built["domain_operation"]
    meta = OPS[op]
    r = REN[op[-5:]]({**built["spec"], "answer": built["answer"]})
    subs = r["subs"]
    text = "\n".join([r["stem"]] + subs)
    modes = meta["modes"]
    parts = [_part_contract("part_%d" % (i + 1), m, subs[i]) for i, m in enumerate(modes)]
    svgs = r["svgs"]
    return {
        "question_text": text, "question": text, "stem": r["stem"], "subquestions": list(subs),
        "correct_answer": dict(built["answer"]), "answer": dict(built["answer"]),
        "answer_type": "multi_part", "presentation_mode": "multiple_inputs",
        "component_id": meta["source_anchor_id"], "problem_type_id": op,
        "source_kind": meta["source_kind"], "stage": meta["stage"], "skill_id": meta["skill_id"],
        "assessment_position": meta["assessment_position"],
        "variation_available": True, "handwriting_allowed": True,
        "answer_contract": {"answer_type": "multi_part", "checker": "multi_part_answer_checker", "parts": parts},
        "choices": r["choices"], "figure_svg": svgs[0] if svgs else "", "svgs": list(svgs),
        "svg": "\n".join(svgs), "reference_solution": list(r["sol"]), "domain_key": _raw_domain_key,
    }


def _raw_generate(order, seed):
    if order not in ORDER_TO_OP:
        raise ValueError("unknown order: %r" % (order,))
    return _raw_adapt(_raw_build(seed=seed, domain_operation=ORDER_TO_OP[order]))


# Exact abstract contract metadata
DOMAIN_KEY='junior_high.kangxuan_3down_21_quartiles_boxplots'
SCOPE=('junior_high', '數學3下', '2 統計與機率', '2-1 資料的分析')
FORMAL={'junior_kx_3down_21_src02': {'order': 2, 'operation': 'junior_kx_3down_21_src02', 'source_anchor_id': 'junior_high_math_jh_3_down_2-1_example_001_002', 'skill_id': 'jh_數學3下_Quartiles', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number']}, 'junior_kx_3down_21_src03': {'order': 3, 'operation': 'junior_kx_3down_21_src03', 'source_anchor_id': 'junior_high_math_jh_3_down_2-1_in_class_practice_002_003', 'skill_id': 'jh_數學3下_Quartiles', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number']}, 'junior_kx_3down_21_src04': {'order': 4, 'operation': 'junior_kx_3down_21_src04', 'source_anchor_id': 'junior_high_math_jh_3_down_2-1_example_002_004', 'skill_id': 'jh_數學3下_Quartiles', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number']}, 'junior_kx_3down_21_src05': {'order': 5, 'operation': 'junior_kx_3down_21_src05', 'source_anchor_id': 'junior_high_math_jh_3_down_2-1_in_class_practice_003_005', 'skill_id': 'jh_數學3下_Quartiles', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number']}, 'junior_kx_3down_21_src06': {'order': 6, 'operation': 'junior_kx_3down_21_src06', 'source_anchor_id': 'junior_high_math_jh_3_down_2-1_example_003_006', 'skill_id': 'jh_數學3下_Quartiles', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number']}, 'junior_kx_3down_21_src07': {'order': 7, 'operation': 'junior_kx_3down_21_src07', 'source_anchor_id': 'junior_high_math_jh_3_down_2-1_in_class_practice_004_007', 'skill_id': 'jh_數學3下_Quartiles', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number']}, 'junior_kx_3down_21_src08': {'order': 8, 'operation': 'junior_kx_3down_21_src08', 'source_anchor_id': 'junior_high_math_jh_3_down_2-1_example_004_008', 'skill_id': 'jh_數學3下_BoxPlotRangeAndInterquartileRange', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number', 'number', 'number', 'A_B_C']}, 'junior_kx_3down_21_src09': {'order': 9, 'operation': 'junior_kx_3down_21_src09', 'source_anchor_id': 'junior_high_math_jh_3_down_2-1_in_class_practice_005_009', 'skill_id': 'jh_數學3下_BoxPlotRangeAndInterquartileRange', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number', 'number', 'number', 'A_B_C']}, 'junior_kx_3down_21_src10': {'order': 10, 'operation': 'junior_kx_3down_21_src10', 'source_anchor_id': 'junior_high_math_jh_3_down_2-1_in_class_practice_006_010', 'skill_id': 'jh_數學3下_BoxPlotRangeAndInterquartileRange', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number']}, 'junior_kx_3down_21_src11': {'order': 11, 'operation': 'junior_kx_3down_21_src11', 'source_anchor_id': 'junior_high_math_jh_3_down_2-1_example_005_011', 'skill_id': 'jh_數學3下_BoxPlotRangeAndInterquartileRange', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['A_B_C', 'A_B_C']}, 'junior_kx_3down_21_src12': {'order': 12, 'operation': 'junior_kx_3down_21_src12', 'source_anchor_id': 'junior_high_math_jh_3_down_2-1_in_class_practice_007_012', 'skill_id': 'jh_數學3下_BoxPlotRangeAndInterquartileRange', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['A_B_C', 'A_B_C', 'A_B_C']}, 'junior_kx_3down_21_src13': {'order': 13, 'operation': 'junior_kx_3down_21_src13', 'source_anchor_id': 'junior_high_math_jh_3_down_2-1_in_class_practice_008_013', 'skill_id': 'jh_數學3下_Quartiles', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, 'junior_kx_3down_21_src14': {'order': 14, 'operation': 'junior_kx_3down_21_src14', 'source_anchor_id': 'junior_high_math_jh_3_down_2-1_in_class_practice_009_014', 'skill_id': 'jh_數學3下_Quartiles', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, 'junior_kx_3down_21_src15': {'order': 15, 'operation': 'junior_kx_3down_21_src15', 'source_anchor_id': 'junior_high_math_jh_3_down_2-1_in_class_practice_010_015', 'skill_id': 'jh_數學3下_BoxPlotRangeAndInterquartileRange', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, 'junior_kx_3down_21_src16': {'order': 16, 'operation': 'junior_kx_3down_21_src16', 'source_anchor_id': 'junior_high_math_jh_3_down_2-1_in_class_practice_011_016', 'skill_id': 'jh_數學3下_BoxPlotRangeAndInterquartileRange', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, 'junior_kx_3down_21_src17': {'order': 17, 'operation': 'junior_kx_3down_21_src17', 'source_anchor_id': 'junior_high_math_jh_3_down_2-1_exercise_001_017', 'skill_id': 'jh_數學3下_BoxPlotRangeAndInterquartileRange', 'stage': 'assessment', 'assessment_position': 1, 'grading': 'objective', 'modes': ['number', 'number', 'number', 'number', 'number']}, 'junior_kx_3down_21_src18': {'order': 18, 'operation': 'junior_kx_3down_21_src18', 'source_anchor_id': 'junior_high_math_jh_3_down_2-1_exercise_002_018', 'skill_id': 'jh_數學3下_Quartiles', 'stage': 'assessment', 'assessment_position': 2, 'grading': 'objective', 'modes': ['number', 'number', 'number', 'number', 'number']}, 'junior_kx_3down_21_src19': {'order': 19, 'operation': 'junior_kx_3down_21_src19', 'source_anchor_id': 'junior_high_math_jh_3_down_2-1_exercise_003_019', 'skill_id': 'jh_數學3下_BoxPlotRangeAndInterquartileRange', 'stage': 'assessment', 'assessment_position': 3, 'grading': 'objective', 'modes': ['number', 'number', 'number', 'number', 'number', 'number', 'A_B_C']}, 'junior_kx_3down_21_src20': {'order': 20, 'operation': 'junior_kx_3down_21_src20', 'source_anchor_id': 'junior_high_math_jh_3_down_2-1_exercise_004_020', 'skill_id': 'jh_數學3下_BoxPlotRangeAndInterquartileRange', 'stage': 'assessment', 'assessment_position': 4, 'grading': 'objective', 'modes': ['A_B_C', 'A_B_C', 'A_B_C']}, 'junior_kx_3down_21_src21': {'order': 21, 'operation': 'junior_kx_3down_21_src21', 'source_anchor_id': 'junior_high_math_jh_3_down_2-1_exercise_005_021', 'skill_id': 'jh_數學3下_BoxPlotRangeAndInterquartileRange', 'stage': 'assessment', 'assessment_position': 5, 'grading': 'objective', 'modes': ['yes_no', 'yes_no', 'yes_no', 'A_B_C', 'A_B_C', 'A_B_C']}}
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
