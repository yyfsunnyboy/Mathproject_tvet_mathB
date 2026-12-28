# -*- coding: utf-8 -*-
"""GenCode V3 candidate for 5-1 資料整理與統計圖表 (junior high, 數學2上).

Deterministic, seeded generators for the 21 contract operations.
Standard library only (Fractions for all arithmetic).  All text and SVG charts are
original.  Class intervals are lower-inclusive / upper-exclusive.

Public API:
    SCOPE, SKILLS, DOMAIN_KEY, OPERATIONS
    generate(order_or_operation, seed)
    anchor(x), skill_for(x), stage(x)
    build(*, seed, domain_operation, constraints=None)
    validate(item), adapt(item, *, seed=None, constraints=None)
    student_view(item), grade(item, response)

Item layout (top-level keys only): prompt, question_text, answer, answer_contract,
reference_solution, [image], [table_data], [reference_plot], meta.
Nothing in an item is a URL / external link.
"""
from __future__ import annotations

import copy
import hashlib
import html
import json
import math
import random
import re
import unicodedata
from collections.abc import Mapping
from decimal import Decimal
from fractions import Fraction

SCOPE = ["junior_high", "數學2上", "5 統計資料處理", "5-1 資料整理與統計圖表"]
DOMAIN_KEY = "junior_high.kangxuan_2up_51_statistics"
SK_CUM = "jh_數學2上_CumulativeFrequencyDistributionAndLineChart"
SK_REL = "jh_數學2上_RelativeAndCumulativeRelativeFrequencyDistributionAndLineChart"
SKILLS = [SK_CUM, SK_REL]

_PFX = "junior_high_math_jh_2_up_5-1_"
# (order, skill, anchor suffix, kind, stage, position, modes, grading)
_ic, _n, _p, _tc, _yn = "interval_choice", "number", "percent", "two_choice", "yes_no"
_TABLE = [
    (1, SK_CUM, "in_class_practice_001_001", "in_class_practice", "advanced", None, [_ic, _n, _n], "objective"),
    (2, SK_CUM, "in_class_practice_002_002", "in_class_practice", "advanced", None, [_n, _n], "objective"),
    (3, SK_CUM, "in_class_practice_003_003", "in_class_practice", "advanced", None, [_n] * 4, "mixed_objective_reference"),
    (4, SK_CUM, "example_001_004", "textbook_example", "basic", None, [_tc] * 3, "objective"),
    (5, SK_CUM, "in_class_practice_004_005", "in_class_practice", "advanced", None, [_n, _n], "objective"),
    (6, SK_REL, "in_class_practice_005_006", "in_class_practice", "advanced", None, [_ic, _p], "objective"),
    (7, SK_REL, "in_class_practice_006_007", "in_class_practice", "advanced", None, [_p] * 8, "mixed_objective_reference"),
    (8, SK_REL, "in_class_practice_007_008", "in_class_practice", "advanced", None,
     [_n] * 6 + [_p] * 7 + [_n, _p], "objective"),
    (9, SK_REL, "in_class_practice_008_009", "in_class_practice", "advanced", None, [_p] * 9, "mixed_objective_reference"),
    (10, SK_REL, "example_002_010", "textbook_example", "basic", None, [_p] * 13 + [_n], "mixed_objective_reference"),
    (11, SK_REL, "in_class_practice_009_011", "in_class_practice", "advanced", None, [_p, _p, _n], "objective"),
    (12, SK_REL, "example_003_012", "textbook_example", "basic", None, [_tc, _tc], "objective"),
    (13, SK_REL, "in_class_practice_010_013", "in_class_practice", "advanced", None, [_p, _p, _tc], "objective"),
    (14, SK_CUM, "in_class_practice_011_014", "concept_check", "basic", None, [_yn], "objective"),
    (15, SK_REL, "in_class_practice_012_015", "concept_check", "basic", None, [_yn], "objective"),
    (16, SK_REL, "in_class_practice_013_016", "concept_check", "basic", None, [_yn], "objective"),
    (17, SK_CUM, "exercise_001_017", "section_assessment", "assessment", 1, [_n, _p], "objective"),
    (18, SK_REL, "exercise_002_018", "section_assessment", "assessment", 2, [_n], "objective"),
    (19, SK_REL, "exercise_003_019", "section_assessment", "assessment", 3, [_n] * 4 + [_p, _p], "objective"),
    (20, SK_REL, "exercise_004_020", "section_assessment", "assessment", 4, [_tc] * 3, "objective"),
    (21, SK_CUM, "exercise_005_021", "challenge", "assessment", 5, [_yn] * 3, "mixed_objective_reference"),
]
_sonnet_OPERATIONS = [
    {
        "order": o,
        "operation": "junior_kx_2up_51_src%02d" % o,
        "skill_id": sk,
        "source_anchor_id": _PFX + suf,
        "source_kind": kind,
        "stage": stg,
        "assessment_position": pos,
        "fields": [{"key": "part_%d" % (i + 1), "mode": m} for i, m in enumerate(modes)],
        "grading": gr,
    }
    for (o, sk, suf, kind, stg, pos, modes, gr) in _TABLE
]
_BY_ORDER = {op["order"]: op for op in _sonnet_OPERATIONS}
_BY_NAME = {op["operation"]: op for op in _sonnet_OPERATIONS}


def _lookup(x):
    if isinstance(x, bool):
        raise ValueError("invalid operation reference: %r" % (x,))
    if isinstance(x, int):
        if x in _BY_ORDER:
            return _BY_ORDER[x]
    elif isinstance(x, str):
        name = re.split(r"[:/]", x.strip())[-1]
        if name in _BY_NAME:
            return _BY_NAME[name]
    raise ValueError("unknown operation: %r" % (x,))


def anchor(x):
    return _lookup(x)["source_anchor_id"]


def skill_for(x):
    return _lookup(x)["skill_id"]


def stage(x):
    return _lookup(x)["stage"]


# ----------------------------------------------------------------------------
# numeric helpers
# ----------------------------------------------------------------------------
def _canon(x):
    """Exact canonical text: terminating decimal, else 'p/q'."""
    x = Fraction(x)
    d = x.denominator
    a = b = 0
    while d % 2 == 0:
        d //= 2
        a += 1
    while d % 5 == 0:
        d //= 5
        b += 1
    if d != 1:
        return "%d/%d" % (x.numerator, x.denominator)
    k = max(a, b)
    if k == 0:
        return str(x.numerator)
    v = x.numerator * 10 ** k // x.denominator
    neg = v < 0
    s = str(abs(v)).rjust(k + 1, "0")
    s = s[:-k] + "." + s[-k:]
    return ("-" if neg else "") + s


def _jn(x):
    x = Fraction(x)
    return x.numerator if x.denominator == 1 else float(x)


def _cum0(vals):
    out = [0]
    for v in vals:
        out.append(out[-1] + v)
    return out


def _rng(op, seed):
    h = hashlib.sha256(("%s|%s|%d" % (DOMAIN_KEY, op, seed)).encode("utf-8")).digest()
    return random.Random(int.from_bytes(h[:8], "big"))


def _until(gen, ok, tries=3000):
    for _ in range(tries):
        v = gen()
        if ok(v):
            return v
    raise RuntimeError("generation failed")


def _compose(rng, total, n, minv=1):
    u = [minv] * n
    for _ in range(total - minv * n):
        u[rng.randrange(n)] += 1
    return u


def _ordinal_cn(i):
    return "第 %d" % i


# ----------------------------------------------------------------------------
# contexts and class intervals
# ----------------------------------------------------------------------------
CONTEXTS = [
    dict(subject="數學小考成績", unit="分", w=10, starts=[30, 40, 50]),
    dict(subject="立定跳遠成績", unit="公分", w=10, starts=[120, 130, 140]),
    dict(subject="每週課外閱讀時間", unit="分鐘", w=20, starts=[20, 40, 60]),
    dict(subject="一分鐘跳繩次數", unit="下", w=20, starts=[60, 80, 100]),
    dict(subject="書包重量", unit="公斤", w=2, starts=[2, 4, 6]),
    dict(subject="每日使用平板的時間", unit="分鐘", w=15, starts=[0, 15, 30]),
]
CTX_AGE = dict(subject="社區居民年齡", unit="歲", w=10, starts=[0, 10, 20])
CTX_WORK = dict(subject="員工每月加班時數", unit="小時", w=5, starts=[0, 5, 10])


def _bounds(rng, ctx, n):
    lo = rng.choice(ctx["starts"])
    # A regular quiz score is out of 100; keep every populated bin plausible.
    if ctx["subject"] == "數學小考成績":
        lo = min(lo, 100 - n * ctx["w"])
    return [lo + i * ctx["w"] for i in range(n + 1)]


def _il(lo, hi):
    return "%d以上未滿%d" % (lo, hi)


def _iv(lo, hi):
    return "[%d,%d)" % (lo, hi)


def _ichoices(b):
    return [{"value": _iv(b[i], b[i + 1]), "label": _il(b[i], b[i + 1])} for i in range(len(b) - 1)]


_AB = [{"value": "A", "label": "A"}, {"value": "B", "label": "B"}]
_YN = [{"value": "yes", "label": "是（正確）"}, {"value": "no", "label": "否（不正確）"}]


def _pc(x):
    return _canon(x) + "%"


# ----------------------------------------------------------------------------
# SVG charts (original, responsive)
# ----------------------------------------------------------------------------
_FONT = "Noto Sans TC, Microsoft JhengHei, PingFang TC, sans-serif"
_W, _H = 640, 420
_ML, _MR, _MT, _MB = 94, 30, 94, 82
_C_TXT, _C_GRID, _C_AX = "#1f2328", "#d0d7de", "#57606a"
_COLORS = ["#0b6bcb", "#c2410c"]


def _e(s):
    return html.escape(str(s), quote=True)


def _num(x):
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else _canon(x)


def _axis(maxv, percent):
    cands = [5, 10, 20, 25, 50] if percent else [1, 2, 5, 10, 20, 25, 50, 100]
    for g in cands:
        ymax = math.ceil(Fraction(maxv) / g) * g
        ymax = max(ymax, g)
        if ymax // g <= 20:
            return ymax, g, math.ceil((ymax // g) / 10)
    return 100, 5, 2


def _chart_body(title, xlabel, ylabel, xticks, xmin, xmax, ymax, grid, lab, series, percent, kind, label_points):
    pw, ph = _W - _ML - _MR, _H - _MT - _MB

    def sx(x):
        return _ML + float((Fraction(x) - xmin) / (xmax - xmin)) * pw

    def sy(y):
        return _H - _MB - float(Fraction(y) / ymax) * ph

    o = ['<rect x="0" y="0" width="%d" height="%d" fill="#ffffff" data-chart="%s"/>' % (_W, _H, kind)]
    o.append('<text x="%d" y="27" text-anchor="middle" font-size="22" font-weight="bold" fill="%s" font-family="%s">%s</text>'
             % (_W // 2, _C_TXT, _FONT, _e(title)))
    k = 0
    while k * grid <= ymax:
        yy = sy(k * grid)
        o.append('<line x1="%d" y1="%.1f" x2="%d" y2="%.1f" stroke="%s" stroke-width="1"/>' % (_ML, yy, _W - _MR, yy, _C_GRID))
        if k % lab == 0:
            o.append('<text x="%d" y="%.1f" text-anchor="end" font-size="18" fill="%s" font-family="%s">%s</text>'
                     % (_ML - 8, yy + 6, _C_TXT, _FONT, _e(_num(k * grid) + ("%" if percent else ""))))
        k += 1
    for xt in xticks:
        xx = sx(xt)
        o.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="%s" stroke-width="1"/>' % (xx, _MT, xx, _H - _MB, _C_GRID))
        o.append('<text x="%.1f" y="%d" text-anchor="middle" font-size="18" fill="%s" font-family="%s">%s</text>'
                 % (xx, _H - _MB + 24, _C_TXT, _FONT, _e(_num(xt))))
    o.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="2"/>' % (_ML, _H - _MB, _W - _MR, _H - _MB, _C_AX))
    o.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="2"/>' % (_ML, _MT, _ML, _H - _MB, _C_AX))
    o.append('<text x="%d" y="%d" text-anchor="middle" font-size="20" fill="%s" font-family="%s">%s</text>'
             % ((_ML + _W - _MR) // 2, _H - 15, _C_TXT, _FONT, _e(xlabel)))
    o.append('<text transform="translate(18 %d) rotate(-90)" text-anchor="middle" font-size="20" fill="%s" font-family="%s">%s</text>'
             % ((_MT + _H - _MB) // 2, _C_TXT, _FONT, _e(ylabel)))
    lx = _ML
    for s in series:
        da = ' stroke-dasharray="6 4"' if s.get("dash") else ""
        o.append('<line x1="%d" y1="53" x2="%d" y2="53" stroke="%s" stroke-width="2.5"%s/>' % (lx, lx + 26, s["color"], da))
        if s["marker"] == "square":
            o.append('<rect x="%d" y="49" width="8" height="8" fill="%s"/>' % (lx + 9, s["color"]))
        else:
            o.append('<circle cx="%d" cy="53" r="4.5" fill="%s"/>' % (lx + 13, s["color"]))
        o.append('<text x="%d" y="59" font-size="18" fill="%s" font-family="%s">%s</text>' % (lx + 32, _C_TXT, _FONT, _e(s["name"])))
        lx += 200
    for s in series:
        pts = s["points"]
        if not pts:
            continue
        o.append('<polyline fill="none" stroke="%s" stroke-width="2.5" data-kind="%s" data-series="%s" data-points="%s" points="%s"/>'
                 % (s["color"], kind, _e(s["name"]), " ".join("%s,%s" % (_num(x), _num(y)) for x, y in pts),
                    " ".join("%.1f,%.1f" % (sx(x), sy(y)) for x, y in pts)))
        for x, y in pts:
            if s["marker"] == "square":
                o.append('<rect x="%.1f" y="%.1f" width="8" height="8" fill="%s"/>' % (sx(x) - 4, sy(y) - 4, s["color"]))
            else:
                o.append('<circle cx="%.1f" cy="%.1f" r="4.5" fill="%s"/>' % (sx(x), sy(y), s["color"]))
            if label_points and y != 0:
                o.append('<text x="%.1f" y="%.1f" text-anchor="middle" font-size="18" fill="%s" font-family="%s">%s</text>'
                         % (sx(x), sy(y) - 10, _C_TXT, _FONT, _e(_num(y) + ("%" if percent else ""))))
    return "".join(o)


def _plot(kind, ctx, b, series, percent, ymax_hint, title, blank=False):
    """kind: 'polygon' (points at class midpoints) or 'ogive' (upper boundaries, initial 0)."""
    n = len(b) - 1
    w = b[1] - b[0]
    unit = ctx["unit"]
    if kind == "polygon":
        mids = [Fraction(b[i] + b[i + 1], 2) for i in range(n)]
        xt = [mids[0] - w] + mids + [mids[-1] + w]
        xl = "組中點（單位：%s）" % unit
        yl = "相對次數（%）" if percent else "次數（單位：人）"
    else:
        xt = [Fraction(x) for x in b]
        xl = "組界（單位：%s）" % unit
        yl = "累積相對次數（%）" if percent else "累積次數（單位：人）"
    ymax, grid, lab = _axis(ymax_hint, percent)
    ser = []
    if blank:
        ser.append(dict(name="請在這裡描點並連線", color="#6e7781", marker="circle", points=[], dash=True))
    else:
        for idx, (name, vals) in enumerate(series):
            if kind == "polygon":
                pts = [(xt[0], 0)] + [(mids[i], vals[i]) for i in range(n)] + [(xt[-1], 0)]
            else:
                pts = [(xt[i], vals[i]) for i in range(n + 1)]
            ser.append(dict(name=name, color=_COLORS[idx], marker=("circle", "square")[idx], points=pts, dash=False))
    body = _chart_body(title, xl, yl, xt, xt[0], xt[-1], ymax, grid, lab, ser, percent,
                       "blank-" + kind if blank else kind, len(ser) == 1 and not blank)
    return body, ([] if blank else ser[0]["points"]), xl, yl


def _svg_doc(bodies, title, desc):
    h = _H * len(bodies)
    g = "".join('<g transform="translate(0,%d)">%s</g>' % (i * _H, bd) for i, bd in enumerate(bodies))
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="100%%" '
            'style="max-width:%dpx;height:auto" preserveAspectRatio="xMidYMid meet" role="img" aria-label="%s">'
            '<title>%s</title><desc>%s</desc>%s</svg>' % (_W, h, _W, _e(title), _e(title), _e(desc), g))


def _chart_image(kind, ctx, b, series, percent, ymax_hint, title, desc, blank=False):
    body, _pts, _, _ = _plot(kind, ctx, b, series, percent, ymax_hint, title, blank)
    return _svg_doc([body], title, desc)


def _refplot(kind, ctx, b, series, percent, ymax_hint, title, note):
    body, pts, xl, yl = _plot(kind, ctx, b, series, percent, ymax_hint, title)
    return {
        "type": kind,
        "title": title,
        "svg": _svg_doc([body], title, note),
        "points": [{"x": _jn(x), "y": _jn(y)} for x, y in pts],
        "x_label": xl,
        "y_label": yl,
        "note": note,
    }


# ----------------------------------------------------------------------------
# tables
# ----------------------------------------------------------------------------
def _tbl(caption, columns, rows):
    return {"caption": caption, "columns": columns, "rows": rows}


def _t(s):
    return {"kind": "text", "text": str(s)}


def _in(key):
    return {"kind": "input", "key": key}


def _unk():
    return {"kind": "text", "text": "？", "unknown": True}


def K(i):
    return "part_%d" % i


def _ref(steps, data):
    return {"steps": steps, "text": "\n".join(steps), "data": data}


def _part(label, mode, answer, unit=""):
    return {"label": label, "mode": mode, "answer": answer, "unit": unit}


def _other(a, b, which):
    return b if a == which else a


# ----------------------------------------------------------------------------
# operations 1-21.  Each returns a spec dict.
# ----------------------------------------------------------------------------
def _op01(rng):
    ctx = rng.choice(CONTEXTS)
    n = rng.choice([5, 6])
    f = _until(lambda: [rng.randint(2, 14) for _ in range(n)],
               lambda f: f.count(max(f)) == 1 and 1 <= f.index(max(f)) <= n - 2)
    b = _bounds(rng, ctx, n)
    m = f.index(max(f))
    title = "%s次數分布多邊形" % ctx["subject"]
    img = _chart_image("polygon", ctx, b, [("人數", f)], False, max(f), title, "各組組中點的人數連成的折線圖，兩端各補一個次數為 0 的點。")
    u = ctx["unit"]
    prompt = ("下圖是某班同學「%s」的次數分布多邊形。橫軸是各組的組中點（單位：%s），縱軸是人數（單位：人）；"
              "每一組都是「下限以上、未滿上限」。請依圖回答。" % (ctx["subject"], u))
    parts = [
        _part("(1) 人數最多的是哪一組？", _ic, _iv(b[m], b[m + 1])),
        _part("(2) 人數最多的那一組有幾人？", _n, f[m], "人"),
        _part("(3) 人數最多那一組左右相鄰兩組的人數合計是幾人？", _n, f[m - 1] + f[m + 1], "人"),
    ]
    steps = ["多邊形最高的點在組中點 %s，所以眾數所在組是 %s。" % (_num(Fraction(b[m] + b[m + 1], 2)), _il(b[m], b[m + 1])),
             "這一組有 %d 人。" % f[m], "左右兩組是 %d 人與 %d 人，合計 %d 人。" % (f[m - 1], f[m + 1], f[m - 1] + f[m + 1])]
    return dict(prompt=prompt, parts=parts, image=img, choices={1: _ichoices(b)}, ref=_ref(steps, {"bounds": b, "freq": f}))


def _op02(rng):
    ctx = rng.choice(CONTEXTS)
    n = 6
    f = [rng.randint(1, 12) for _ in range(n)]
    N = sum(f)
    b = _bounds(rng, ctx, n)
    c0 = _cum0(f)
    k1, k2 = rng.sample(range(1, n), 2)
    u = ctx["unit"]
    rows = [[_t("未滿 %d" % b[i]), _t(c0[i])] for i in range(n + 1)]
    table = _tbl("%s的累積次數分布表" % ctx["subject"], ["組界（單位：%s）" % u, "累積次數（人）"], rows)
    prompt = "下表是某班同學「%s」的累積次數分布表，每一組都是「下限以上、未滿上限」。表中最後一列代表全班人數。" % ctx["subject"]
    parts = [
        _part("(1) %s未滿 %d %s的有幾人？" % (ctx["subject"], b[k1], u), _n, c0[k1], "人"),
        _part("(2) %s在 %d %s以上（含 %d）的有幾人？" % (ctx["subject"], b[k2], u, b[k2]), _n, N - c0[k2], "人"),
    ]
    steps = ["未滿 %d 的累積次數直接看表：%d 人。" % (b[k1], c0[k1]),
             "全班 %d 人，未滿 %d 有 %d 人，所以 %d 以上有 %d − %d = %d 人。" % (N, b[k2], c0[k2], b[k2], N, c0[k2], N - c0[k2])]
    return dict(prompt=prompt, parts=parts, table=table,
                ref=_ref(steps, {"bounds": b, "freq": f, "k1": k1, "k2": k2}))


def _op03(rng):
    ctx = rng.choice(CONTEXTS)
    n = 4
    f = [rng.randint(2, 12) for _ in range(n)]
    N = sum(f)
    b = _bounds(rng, ctx, n)
    c0 = _cum0(f)
    u = ctx["unit"]
    rows = [[_t(_il(b[i], b[i + 1])), _t(f[i]), _in(K(i + 1))] for i in range(n)] + [[_t("合計"), _t(N), _t("—")]]
    table = _tbl("%s的次數分布與累積次數" % ctx["subject"],
                 ["組別（單位：%s）" % u, "次數（人）", "累積次數（人）"], rows)
    prompt = ("下表是 %d 位同學「%s」的次數分布。請先在表格的「累積次數」欄由上到下填入四個數，"
              "再到下方空白坐標格中，自己描出累積次數折線（先在最小組下限標 0，再依序標各組上限）。" % (N, ctx["subject"]))
    title = "累積次數折線圖（空白）"
    img = _chart_image("ogive", ctx, b, None, False, N, title, "空白的累積次數折線圖座標格，橫軸為組界，縱軸為累積人數。", blank=True)
    parts = [_part("(%d) 累積次數表第 %d 列（未滿 %d）" % (i + 1, i + 1, b[i + 1]), _n, c0[i + 1], "人") for i in range(n)]
    steps = ["累積次數是把這一組與前面各組的次數加起來。"] +\
            ["未滿 %d：%d 人。" % (b[i + 1], c0[i + 1]) for i in range(n)] +\
            ["作圖時先標 (%d, 0)，再標各組上限對應的點，並依序連線。" % b[0]]
    rp = _refplot("ogive", ctx, b, [("累積次數", c0)], False, N, "累積次數折線圖（參考答案）",
                  "起點為 (%d, 0)，其後各點的橫坐標是各組上限，縱坐標是累積次數。" % b[0])
    return dict(prompt=prompt, parts=parts, table=table, image=img, reference_plot=rp,
                ref=_ref(steps, {"bounds": b, "freq": f}))


def _op04(rng):
    ctx = rng.choice(CONTEXTS)
    n = 6
    N = rng.randint(30, 40)

    def gen():
        ta, tb = rng.sample([n - 3, n - 2, n - 1], 2)
        fa = _compose(rng, N, ta + 1) + [0] * (n - 1 - ta)
        fb = _compose(rng, N, tb + 1) + [0] * (n - 1 - tb)
        return fa, fb, ta, tb

    def ok(v):
        ca, cb = _cum0(v[0]), _cum0(v[1])
        return any(ca[k] != cb[k] for k in range(1, n))

    fa, fb, ta, tb = _until(gen, ok)
    ca, cb = _cum0(fa), _cum0(fb)
    diff = [k for k in range(1, n) if ca[k] != cb[k]]
    k1 = rng.choice(diff)
    k2 = rng.choice(diff)
    b = _bounds(rng, ctx, n)
    u = ctx["unit"]
    title = "A、B 兩班累積次數折線圖"
    img = _chart_image("ogive", ctx, b, [("A 班", ca), ("B 班", cb)], False, N, title,
                       "兩條累積次數折線，藍色圓點為 A 班，橘色方塊為 B 班。")
    prompt = ("A 班與 B 班各有 %d 位同學參加「%s」的測量。下圖是兩班的累積次數折線圖，橫軸是組界（單位：%s），"
              "縱軸是累積人數（單位：人）。每一組都是「下限以上、未滿上限」。請選出正確的班級。" % (N, ctx["subject"], u))
    parts = [
        _part("(1) %s未滿 %d %s的人數，哪一班比較多？" % (ctx["subject"], b[k1], u), _tc, "A" if ca[k1] > cb[k1] else "B"),
        _part("(2) %s在 %d %s以上（含 %d）的人數，哪一班比較多？" % (ctx["subject"], b[k2], u, b[k2]), _tc,
              "A" if N - ca[k2] > N - cb[k2] else "B"),
        _part("(3) 全部同學中，%s最高的那些人所在的組別，哪一班的組別比較高？" % ctx["subject"], _tc, "A" if ta > tb else "B"),
    ]
    steps = ["未滿 %d：A 班 %d 人，B 班 %d 人。" % (b[k1], ca[k1], cb[k1]),
             "%d 以上：A 班 %d − %d = %d 人，B 班 %d − %d = %d 人。" % (b[k2], N, ca[k2], N - ca[k2], N, cb[k2], N - cb[k2]),
             "折線最後一次往上升的位置就是最高的有人的組：A 班在第 %d 組，B 班在第 %d 組。" % (ta + 1, tb + 1)]
    return dict(prompt=prompt, parts=parts, image=img, choices={1: _AB, 2: _AB, 3: _AB},
                ref=_ref(steps, {"bounds": b, "freq_a": fa, "freq_b": fb, "k1": k1, "k2": k2}))


def _op05(rng):
    ctx = rng.choice(CONTEXTS)
    n = 6
    f = [rng.randint(2, 9) for _ in range(n)]
    N = sum(f)
    c0 = _cum0(f)
    b = _bounds(rng, ctx, n)
    k = rng.randint(1, n - 1)
    u = ctx["unit"]
    title = "%s累積次數折線圖" % ctx["subject"]
    img = _chart_image("ogive", ctx, b, [("累積人數", c0)], False, N, title, "累積次數折線圖，各點標有累積人數。")
    prompt = ("下圖是某班同學「%s」的累積次數折線圖。橫軸是組界（單位：%s），縱軸是累積人數（單位：人）。" % (ctx["subject"], u))
    parts = [
        _part("(1) 全班共有幾人？", _n, N, "人"),
        _part("(2) %s在 %d %s以上（含 %d）的有幾人？" % (ctx["subject"], b[k], u, b[k]), _n, N - c0[k], "人"),
    ]
    steps = ["折線最右邊的點代表全班人數：%d 人。" % N,
             "未滿 %d 的有 %d 人，所以 %d 以上有 %d − %d = %d 人。" % (b[k], c0[k], b[k], N, c0[k], N - c0[k])]
    return dict(prompt=prompt, parts=parts, image=img, ref=_ref(steps, {"bounds": b, "freq": f, "k": k}))


def _op06(rng):
    ctx = rng.choice(CONTEXTS)
    n = rng.choice([5, 6])
    uu = _until(lambda: _compose(rng, 40, n), lambda v: v.count(max(v)) == 1)
    m = uu.index(max(uu))
    b = _bounds(rng, ctx, n)
    k = rng.randint(2, n - 1)
    pct = [Fraction(5 * x, 2) for x in uu]
    rows = [[_t(_il(b[i], b[i + 1])), _t(_canon(pct[i]))] for i in range(n)] + [[_t("合計"), _t("100")]]
    table = _tbl("%s的相對次數分布表" % ctx["subject"], ["組別（單位：%s）" % ctx["unit"], "相對次數（%）"], rows)
    prompt = "下表是某校抽樣調查「%s」的相對次數分布表，相對次數以百分比表示。" % ctx["subject"]
    ans2 = sum(pct[:k])
    parts = [
        _part("(1) 相對次數最大的是哪一組？", _ic, _iv(b[m], b[m + 1])),
        _part("(2) 未滿 %d %s的同學占全體的百分之幾？" % (b[k], ctx["unit"]), _p, ans2, "%"),
    ]
    steps = ["相對次數最大的是 %s%%，在 %s。" % (_canon(pct[m]), _il(b[m], b[m + 1])),
             "未滿 %d 就是前 %d 組相對次數相加：%s = %s%%。" % (b[k], k, " + ".join(_canon(x) for x in pct[:k]), _canon(ans2))]
    return dict(prompt=prompt, parts=parts, table=table, choices={1: _ichoices(b)},
                ref=_ref(steps, {"bounds": b, "units": uu, "k": k}))


def _op07(rng):
    ctx = rng.choice(CONTEXTS)
    n = 6
    N = rng.choice([20, 25, 40, 50, 80])
    f = _until(lambda: _compose(rng, N, n), lambda v: max(v) * 2 <= N)
    b = _bounds(rng, ctx, n)
    i = rng.randint(0, n - 3)
    j = rng.randint(i + 2, n)
    pct = [Fraction(100 * x, N) for x in f]
    u = ctx["unit"]
    rows = [[_t(_il(b[t], b[t + 1])), _t(f[t]), _in(K(t + 1))] for t in range(n)] + [[_t("合計"), _t(N), _in(K(7))]]
    table = _tbl("%s的次數與相對次數" % ctx["subject"], ["組別（單位：%s）" % u, "次數（人）", "相對次數（%）"], rows)
    prompt = ("下表是 %d 位同學「%s」的次數分布。請在「相對次數（%%）」欄填入各組與合計的百分比，"
              "再回答第 (8) 題；另外可在下方空白坐標格中，於各組組中點描點並連成相對次數多邊形（兩端各補 0 的點）。" % (N, ctx["subject"]))
    title = "相對次數多邊形（空白）"
    img = _chart_image("polygon", ctx, b, None, True, 50, title, "空白的相對次數多邊形座標格，橫軸為組中點，縱軸為百分比。", blank=True)
    parts = [_part("(%d) 第 %d 組（%s）的相對次數（%%）" % (t + 1, t + 1, _il(b[t], b[t + 1])), _p, pct[t], "%") for t in range(n)]
    parts.append(_part("(7) 合計的相對次數（%）", _p, Fraction(100), "%"))
    ans8 = sum(pct[i:j])
    parts.append(_part("(8) %s在 %d 以上、未滿 %d %s的同學占全體的百分之幾？" % (ctx["subject"], b[i], b[j], u), _p, ans8, "%"))
    steps = ["相對次數 = 該組次數 ÷ 總次數 × 100%%，總次數是 %d。" % N] +\
            ["第 %d 組：%d ÷ %d × 100%% = %s%%。" % (t + 1, f[t], N, _canon(pct[t])) for t in range(n)] +\
            ["合計 100%。", "%d 到 %d 的各組次數合計 %d 人，占 %s%%。" % (b[i], b[j], sum(f[i:j]), _canon(ans8))]
    rp = _refplot("polygon", ctx, b, [("相對次數", pct)], True, 50, "相對次數多邊形（參考答案）",
                  "各點的橫坐標是組中點，縱坐標是相對次數，左右兩端各補一個 0%。")
    return dict(prompt=prompt, parts=parts, table=table, image=img, reference_plot=rp,
                ref=_ref(steps, {"bounds": b, "freq": f, "N": N, "i": i, "j": j}))


def _op08(rng):
    ctx = rng.choice(CONTEXTS)
    n = 6
    N = rng.choice([20, 25, 40, 50])
    f = _compose(rng, N, n)
    b = _bounds(rng, ctx, n)
    c0 = _cum0(f)
    k = rng.randint(2, n - 1)
    i = rng.randint(0, n - 3)
    j = rng.randint(i + 2, n)
    u = ctx["unit"]
    rows = [[_t(_il(b[t], b[t + 1])), _t(f[t]), _in(K(t + 1)), _in(K(7 + t))] for t in range(n)]
    table = _tbl("%s的累積分布表" % ctx["subject"], ["組別（單位：%s）" % u, "次數（人）", "累積次數（人）", "累積相對次數（%）"], rows)
    prompt = ("下表是 %d 位同學「%s」的次數分布。「累積次數」欄由上到下是 (1)～(6)，「累積相對次數（%%）」欄由上到下是 (7)～(12)。"
              "請填完表格後再回答 (13)～(15)。" % (N, ctx["subject"]))
    parts = [_part("(%d) 累積次數：未滿 %d" % (t + 1, b[t + 1]), _n, c0[t + 1], "人") for t in range(n)]
    parts += [_part("(%d) 累積相對次數（%%）：未滿 %d" % (7 + t, b[t + 1]), _p, Fraction(100 * c0[t + 1], N), "%") for t in range(n)]
    parts.append(_part("(13) 未滿 %d %s的同學占全體的百分之幾？" % (b[k], u), _p, Fraction(100 * c0[k], N), "%"))
    parts.append(_part("(14) %s在 %d 以上、未滿 %d %s的有幾人？" % (ctx["subject"], b[i], b[j], u), _n, sum(f[i:j]), "人"))
    parts.append(_part("(15) 上一題的人數占全體的百分之幾？", _p, Fraction(100 * sum(f[i:j]), N), "%"))
    steps = ["累積次數依序是 %s。" % "、".join(str(x) for x in c0[1:]),
             "累積相對次數 = 累積次數 ÷ %d × 100%%：%s。" % (N, "、".join(_pc(Fraction(100 * x, N)) for x in c0[1:])),
             "未滿 %d 就是第 %d 列的累積相對次數。" % (b[k], k),
             "%d 到 %d 的次數合計 %d 人，占 %s。" % (b[i], b[j], sum(f[i:j]), _pc(Fraction(100 * sum(f[i:j]), N)))]
    return dict(prompt=prompt, parts=parts, table=table,
                ref=_ref(steps, {"bounds": b, "freq": f, "N": N, "k": k, "i": i, "j": j}))


def _op09(rng):
    ctx = rng.choice(CONTEXTS)
    n = 8
    N = rng.choice([20, 25, 40, 50])
    f = _compose(rng, N, n)
    b = _bounds(rng, ctx, n)
    c0 = _cum0(f)
    cp = [Fraction(100 * x, N) for x in c0]
    k = rng.randint(2, n - 1)
    u = ctx["unit"]
    rows = [[_t(_il(b[t], b[t + 1])), _t(f[t]), _t(_canon(Fraction(100 * f[t], N))), _in(K(t + 1))] for t in range(n)]
    table = _tbl("%s的相對次數分布" % ctx["subject"], ["組別（單位：%s）" % u, "次數（人）", "相對次數（%）", "累積相對次數（%）"], rows)
    prompt = ("下表是 %d 位同學「%s」的次數與相對次數。請由上到下填入累積相對次數 (1)～(8)，再回答 (9)；"
              "也可以在下方空白坐標格中描出累積相對次數折線（起點 0%%，之後標各組上限）。" % (N, ctx["subject"]))
    title = "累積相對次數折線圖（空白）"
    img = _chart_image("ogive", ctx, b, None, True, 100, title, "空白的累積相對次數折線圖座標格。", blank=True)
    parts = [_part("(%d) 累積相對次數（%%）：未滿 %d" % (t + 1, b[t + 1]), _p, cp[t + 1], "%") for t in range(n)]
    parts.append(_part("(9) %s在 %d %s以上（含 %d）的同學占全體的百分之幾？" % (ctx["subject"], b[k], u, b[k]), _p, 100 - cp[k], "%"))
    steps = ["累積相對次數是把相對次數由上往下累加：%s。" % "、".join(_pc(x) for x in cp[1:]),
             "%d 以上 = 100%% − 未滿 %d 的 %s = %s。" % (b[k], b[k], _pc(cp[k]), _pc(100 - cp[k]))]
    rp = _refplot("ogive", ctx, b, [("累積相對次數", cp)], True, 100, "累積相對次數折線圖（參考答案）",
                  "起點為 (%d, 0%%)，其後各點的橫坐標是各組上限。" % b[0])
    return dict(prompt=prompt, parts=parts, table=table, image=img, reference_plot=rp,
                ref=_ref(steps, {"bounds": b, "freq": f, "N": N, "k": k}))


def _op10(rng):
    ctx = rng.choice(CONTEXTS)
    n = 6
    N = rng.choice([20, 25, 40, 50])
    f = _compose(rng, N, n)
    b = _bounds(rng, ctx, n)
    c0 = _cum0(f)
    pct = [Fraction(100 * x, N) for x in f]
    cp = [Fraction(100 * x, N) for x in c0]
    k1 = rng.randint(2, n - 1)
    k2 = rng.randint(2, n - 1)
    u = ctx["unit"]
    rows = [[_t(_il(b[t], b[t + 1])), _in(K(t + 1)), _in(K(7 + t))] for t in range(n)]
    table = _tbl("%s的相對次數與累積相對次數" % ctx["subject"], ["組別（單位：%s）" % u, "相對次數（%）", "累積相對次數（%）"], rows)
    prompt = ("某班共 %d 位同學，下方上圖是「%s」的相對次數多邊形（橫軸為組中點，單位：%s）。"
              "請依圖填表：「相對次數」欄由上到下是 (1)～(6)，「累積相對次數」欄由上到下是 (7)～(12)；"
              "再回答 (13)、(14)。下圖是空白坐標格，可自行畫累積相對次數折線。" % (N, ctx["subject"], u))
    t1 = "%s相對次數多邊形" % ctx["subject"]
    b1, _, _, _ = _plot("polygon", ctx, b, [("相對次數", pct)], True, max(pct), t1)
    b2, _, _, _ = _plot("ogive", ctx, b, None, True, 100, "累積相對次數折線圖（空白）", blank=True)
    img = _svg_doc([b1, b2], t1 + "與空白累積相對次數座標格", "上圖為已給的相對次數多邊形，下圖為空白的累積相對次數座標格。")
    parts = [_part("(%d) 第 %d 組的相對次數（%%）" % (t + 1, t + 1), _p, pct[t], "%") for t in range(n)]
    parts += [_part("(%d) 累積相對次數（%%）：未滿 %d" % (7 + t, b[t + 1]), _p, cp[t + 1], "%") for t in range(n)]
    parts.append(_part("(13) 未滿 %d %s的同學占全體的百分之幾？" % (b[k1], u), _p, cp[k1], "%"))
    parts.append(_part("(14) %s在 %d %s以上（含 %d）的同學有幾人？" % (ctx["subject"], b[k2], u, b[k2]), _n, N - c0[k2], "人"))
    steps = ["由多邊形讀出各組相對次數：%s。" % "、".join(_pc(x) for x in pct),
             "累積相對次數：%s。" % "、".join(_pc(x) for x in cp[1:]),
             "未滿 %d 的是 %s。" % (b[k1], _pc(cp[k1])),
             "%d 以上占 %s，全班 %d 人，所以有 %d 人。" % (b[k2], _pc(100 - cp[k2]), N, N - c0[k2])]
    rp = _refplot("ogive", ctx, b, [("累積相對次數", cp)], True, 100, "累積相對次數折線圖（參考答案）",
                  "起點為 (%d, 0%%)，其後各點的橫坐標是各組上限。" % b[0])
    return dict(prompt=prompt, parts=parts, table=table, image=img, reference_plot=rp,
                ref=_ref(steps, {"bounds": b, "freq": f, "N": N, "k1": k1, "k2": k2}))


def _op11(rng):
    ctx = rng.choice(CONTEXTS)
    n = 6
    N = rng.choice(list(range(40,401,40)))
    uu = _compose(rng, 40, n)
    b = _bounds(rng, ctx, n)
    cu = _cum0(uu)
    cp = [Fraction(5 * x, 2) for x in cu]
    k1 = rng.randint(1, n - 1)
    k2 = rng.randint(1, n - 1)
    k3 = rng.choice([k for k in range(1, n) if k != k1])
    u = ctx["unit"]
    title = "%s累積相對次數折線圖" % ctx["subject"]
    img = _chart_image("ogive", ctx, b, [("累積相對次數", cp)], True, 100, title, "累積相對次數折線圖，各點標有百分比。")
    prompt = ("某年級共有 %d 位同學，下圖是「%s」的累積相對次數折線圖。橫軸是組界（單位：%s），縱軸是累積相對次數（%%）。"
              % (N, ctx["subject"], u))
    parts = [
        _part("(1) 未滿 %d %s的同學占全體的百分之幾？" % (b[k1], u), _p, cp[k1], "%"),
        _part("(2) %d %s以上（含 %d）的同學占全體的百分之幾？" % (b[k2], u, b[k2]), _p, 100 - cp[k2], "%"),
        _part("(3) 小宇的%s剛好是 %d %s，成績比他低（未滿 %d）的同學有幾人？" % (ctx["subject"], b[k3], u, b[k3]), _n,
              Fraction(N * cu[k3], 40), "人"),
    ]
    steps = ["未滿 %d 的點高度是 %s。" % (b[k1], _pc(cp[k1])),
             "%d 以上是 100%% − %s = %s。" % (b[k2], _pc(cp[k2]), _pc(100 - cp[k2])),
             "未滿 %d 占 %s，%d × %s = %d 人。" % (b[k3], _pc(cp[k3]), N, _pc(cp[k3]), N * cu[k3] // 40)]
    return dict(prompt=prompt, parts=parts, image=img,
                ref=_ref(steps, {"bounds": b, "units": uu, "N": N, "k1": k1, "k2": k2, "k3": k3}))


def _op12(rng):
    ctx = rng.choice(CONTEXTS)
    n = 6

    def gen():
        return _compose(rng, 20, n, 0), _compose(rng, 20, n, 0)

    def ok(v):
        a, b_ = v
        ca, cb = _cum0(a), _cum0(b_)
        return any(a[g] != b_[g] for g in range(1, n - 1)) and any(ca[k] != cb[k] for k in range(1, n))

    ua, ub = _until(gen, ok)
    ca, cb = _cum0(ua), _cum0(ub)
    g = rng.choice([g for g in range(1, n - 1) if ua[g] != ub[g]])
    k2 = rng.choice([k for k in range(1, n) if ca[k] != cb[k]])
    b = _bounds(rng, ctx, n)
    u = ctx["unit"]
    pa = [5 * x for x in ca]
    pb = [5 * x for x in cb]
    title = "A、B 兩班累積相對次數折線圖"
    img = _chart_image("ogive", ctx, b, [("A 班", pa), ("B 班", pb)], True, 100, title,
                       "兩條累積相對次數折線，藍色圓點為 A 班，橘色方塊為 B 班。")
    prompt = ("下圖是 A、B 兩班「%s」的累積相對次數折線圖。橫軸是組界（單位：%s），縱軸是累積相對次數（%%）。請選出正確的班級。"
              % (ctx["subject"], u))
    ga, gb = 5 * ua[g], 5 * ub[g]
    parts = [
        _part("(1) %d 以上、未滿 %d %s的同學占全班的百分比，哪一班比較小？" % (b[g], b[g + 1], u), _tc, "A" if ga < gb else "B"),
        _part("(2) %d %s以上（含 %d）的同學占全班的百分比，哪一班比較高？" % (b[k2], u, b[k2]), _tc,
              "A" if 100 - pa[k2] > 100 - pb[k2] else "B"),
    ]
    steps = ["該組百分比 = 上限的累積 − 下限的累積：A 班 %d%% − %d%% = %d%%，B 班 %d%% − %d%% = %d%%。"
             % (pa[g + 1], pa[g], ga, pb[g + 1], pb[g], gb),
             "%d 以上：A 班 %d%%，B 班 %d%%。" % (b[k2], 100 - pa[k2], 100 - pb[k2])]
    return dict(prompt=prompt, parts=parts, image=img, choices={1: _AB, 2: _AB},
                ref=_ref(steps, {"bounds": b, "units_a": ua, "units_b": ub, "g": g, "k2": k2}))


def _op13(rng):
    ctx = rng.choice(CONTEXTS)
    n = 6
    z = rng.choice(["a", "b", None])
    g = rng.randint(1, n - 2)

    def comp(zero):
        if zero:
            u = _compose(rng, 20, n - 1, 1)
            u.insert(g, 0)
            return u
        return _compose(rng, 20, n, 1)

    def gen():
        return comp(z == "a"), comp(z == "b")

    def ok(v):
        ca, cb = _cum0(v[0]), _cum0(v[1])
        return any(ca[k] != cb[k] for k in range(1, n))

    ua, ub = _until(gen, ok)
    ca, cb = _cum0(ua), _cum0(ub)
    kp = rng.choice([k for k in range(1, n) if ca[k] != cb[k]])
    b = _bounds(rng, ctx, n)
    u = ctx["unit"]
    pa = [5 * x for x in ca]
    pb = [5 * x for x in cb]
    title = "A、B 兩班累積相對次數折線圖"
    img = _chart_image("ogive", ctx, b, [("A 班", pa), ("B 班", pb)], True, 100, title,
                       "兩條累積相對次數折線，藍色圓點為 A 班，橘色方塊為 B 班。")
    prompt = ("下圖是 A、B 兩班「%s」的累積相對次數折線圖。橫軸是組界（單位：%s），縱軸是累積相對次數（%%）。"
              "及格分數是 %d %s（%d %s以上含 %d 為及格）。" % (ctx["subject"], u, b[kp], u, b[kp], u, b[kp]))
    ga, gb = 5 * ua[g], 5 * ub[g]
    parts = [
        _part("(1) A 班在 %d 以上、未滿 %d %s的同學占全班的百分之幾？" % (b[g], b[g + 1], u), _p, ga, "%"),
        _part("(2) B 班在 %d 以上、未滿 %d %s的同學占全班的百分之幾？" % (b[g], b[g + 1], u), _p, gb, "%"),
        _part("(3) 以 %d %s為及格，哪一班的及格百分比比較高？" % (b[kp], u), _tc, "A" if 100 - pa[kp] > 100 - pb[kp] else "B"),
    ]
    steps = ["A 班：%d%% − %d%% = %d%%；B 班：%d%% − %d%% = %d%%（若相減為 0，代表那一組沒有人）。"
             % (pa[g + 1], pa[g], ga, pb[g + 1], pb[g], gb),
             "及格百分比：A 班 100%% − %d%% = %d%%，B 班 100%% − %d%% = %d%%。" % (pa[kp], 100 - pa[kp], pb[kp], 100 - pb[kp])]
    return dict(prompt=prompt, parts=parts, image=img, choices={3: _AB},
                ref=_ref(steps, {"bounds": b, "units_a": ua, "units_b": ub, "g": g, "kp": kp}))


def _op14(rng):
    ctx = rng.choice(CONTEXTS)
    n = rng.choice([5, 6])
    f = [rng.randint(2, 12) for _ in range(n)]
    N = sum(f)
    c0 = _cum0(f)
    b = _bounds(rng, ctx, n)
    k = rng.randint(1, n - 1)
    truth = rng.random() < 0.5
    real = N - c0[k]
    if truth:
        claim = real
    else:
        cands = sorted({c0[k], real + 1, real - 1, real + 2, real - 2, f[k]} - {real})
        claim = rng.choice([c for c in cands if c >= 0])
    u = ctx["unit"]
    rows = [[_t("未滿 %d" % b[i]), _t(c0[i])] for i in range(n + 1)]
    table = _tbl("%s的累積次數分布表" % ctx["subject"], ["組界（單位：%s）" % u, "累積次數（人）"], rows)
    prompt = ("下表是某班同學「%s」的累積次數分布表，每一組都是「下限以上、未滿上限」。小美說：「%s在 %d %s以上（含 %d）的有 %d 人。」"
              % (ctx["subject"], ctx["subject"], b[k], u, b[k], claim))
    parts = [_part("小美的說法正確嗎？", _yn, "yes" if truth else "no")]
    steps = ["全班 %d 人，未滿 %d 有 %d 人，所以 %d 以上有 %d − %d = %d 人。" % (N, b[k], c0[k], b[k], N, c0[k], real),
             "小美說 %d 人，所以她的說法%s。" % (claim, "正確" if truth else "不正確")]
    return dict(prompt=prompt, parts=parts, table=table, choices={1: _YN},
                ref=_ref(steps, {"bounds": b, "freq": f, "k": k, "claimed": claim}))


def _op15(rng):
    ctx = rng.choice(CONTEXTS)
    n = rng.choice([5, 6])
    uu = _compose(rng, 40, n)
    pct = [Fraction(5 * x, 2) for x in uu]
    b = _bounds(rng, ctx, n)
    k = rng.randint(2, n - 1)
    real = sum(pct[:k])
    truth = rng.random() < 0.5
    if truth:
        claim = real
    else:
        cands = {pct[k - 1], real + 5, real - 5, real + Fraction(5, 2), real - Fraction(5, 2)} - {real}
        claim = rng.choice(sorted(c for c in cands if 0 < c <= 100))
    u = ctx["unit"]
    title = "%s相對次數多邊形" % ctx["subject"]
    img = _chart_image("polygon", ctx, b, [("相對次數", pct)], True, max(pct), title, "相對次數多邊形，各點標有百分比。")
    prompt = ("下圖是某校抽樣調查「%s」的相對次數多邊形，橫軸是組中點（單位：%s），縱軸是相對次數（%%）。"
              "阿哲說：「未滿 %d %s的同學占全體的 %s%%。」" % (ctx["subject"], u, b[k], u, _canon(claim)))
    parts = [_part("阿哲的說法正確嗎？", _yn, "yes" if truth else "no")]
    steps = ["未滿 %d 是前 %d 組相加：%s = %s%%。" % (b[k], k, " + ".join(_canon(x) for x in pct[:k]), _canon(real)),
             "阿哲說 %s%%，所以他的說法%s。" % (_canon(claim), "正確" if truth else "不正確")]
    return dict(prompt=prompt, parts=parts, image=img, choices={1: _YN},
                ref=_ref(steps, {"bounds": b, "units": uu, "k": k, "claimed_percent": _canon(claim)}))


def _op16(rng):
    ctx = rng.choice(CONTEXTS)
    n = 5
    N = rng.choice([20, 25, 40, 50])
    f = _compose(rng, N, n, 2)
    b = _bounds(rng, ctx, n)
    c0 = _cum0(f)
    k = rng.randint(1, n - 1)
    lo, hi = b[k], b[k + 1]
    truth = rng.random() < 0.5
    kind = rng.choice(["single", "cumulative", "sum_rel", "monotone", "last_cum"])
    u = ctx["unit"]
    base = "某班共 %d 位同學，「%s」在 %d 以上、未滿 %d %s這一組有 %d 人（分數以「人數 ÷ 全班人數」表示，不約分）。" % (N, ctx["subject"], lo, hi, u, f[k])
    claim = None
    if kind == "single":
        num = f[k] if truth else c0[k + 1]
        text = base + "說法：這一組的「相對次數」是 %d/%d。" % (num, N)
        claim = {"kind": kind, "numerator": num, "N": N, "k": k, "freq": f}
        expl = "相對次數只算這一組：%d/%d，不要把前面的組加進來。" % (f[k], N)
    elif kind == "cumulative":
        num = c0[k + 1] if truth else f[k]
        text = base + "說法：「未滿 %d %s」的「累積相對次數」是 %d/%d。" % (hi, u, num, N)
        claim = {"kind": kind, "numerator": num, "N": N, "k": k, "freq": f}
        expl = "累積相對次數要把第 1 組到這一組都加起來：%d/%d。" % (c0[k + 1], N)
    elif kind == "sum_rel":
        which = "相對次數" if truth else "累積相對次數"
        text = "說法：把一份資料「所有組的%s」全部加起來，結果等於 100%%。" % which
        claim = {"kind": kind, "what": "relative" if truth else "cumulative"}
        expl = "各組相對次數的總和是 100%；各組累積相對次數加起來會大於 100%（有兩組以上時）。"
    elif kind == "monotone":
        text = "說法：組界越大時，累積相對次數%s。" % ("不會變小" if truth else "有可能變小")
        claim = {"kind": kind, "what": "never_decrease" if truth else "may_decrease"}
        expl = "每多算一組就多加上非負的相對次數，所以累積相對次數只會增加或不變，不會減少。"
    else:
        if truth:
            text = "說法：這個班級最後一組的累積相對次數是 100%。"
        else:
            text = "說法：這個班級最後一組（有 %d 人）的累積相對次數是 %s%%。" % (f[-1], _canon(Fraction(100 * f[-1], N)))
        claim = {"kind": kind, "percent": "100" if truth else _canon(Fraction(100 * f[-1], N)), "N": N, "last": f[-1]}
        expl = "最後一組的累積相對次數包含全班，所以是 100%%；最後一組自己的相對次數才是 %s%%。" % _canon(Fraction(100 * f[-1], N))
    parts = [_part("這個說法正確嗎？", _yn, "yes" if truth else "no")]
    steps = [expl, "所以這個說法%s。" % ("正確" if truth else "不正確")]
    data = {"bounds": b, "freq": f, "k": k, "claim": claim}
    return dict(prompt=text, parts=parts, choices={1: _YN}, ref=_ref(steps, data))


def _op17(rng):
    ctx = rng.choice(CONTEXTS)
    n = 6
    N = rng.choice([20, 25, 40, 50, 80])
    f = _compose(rng, N, n)
    c0 = _cum0(f)
    b = _bounds(rng, ctx, n)
    kp = rng.randint(1, n - 1)
    k2 = rng.choice([k for k in range(1, n) if k != kp])
    u = ctx["unit"]
    title = "%s累積次數折線圖" % ctx["subject"]
    img = _chart_image("ogive", ctx, b, [("累積人數", c0)], False, N, title, "累積次數折線圖，各點標有累積人數。")
    prompt = ("下圖是某班同學「%s」的累積次數折線圖。橫軸是組界（單位：%s），縱軸是累積人數（單位：人）。"
              "%d %s以上（含 %d）算及格。" % (ctx["subject"], u, b[kp], u, b[kp]))
    parts = [
        _part("(1) 不及格（未滿 %d %s）的有幾人？" % (b[kp], u), _n, c0[kp], "人"),
        _part("(2) %d %s以上（含 %d）的同學占全班的百分之幾？" % (b[k2], u, b[k2]), _p, Fraction(100 * (N - c0[k2]), N), "%"),
    ]
    steps = ["未滿 %d 的累積人數是 %d 人。" % (b[kp], c0[kp]),
             "全班 %d 人，%d 以上有 %d 人，占 %d ÷ %d × 100%% = %s。" % (N, b[k2], N - c0[k2], N - c0[k2], N, _pc(Fraction(100 * (N - c0[k2]), N)))]
    return dict(prompt=prompt, parts=parts, image=img, ref=_ref(steps, {"bounds": b, "freq": f, "kp": kp, "k2": k2}))


def _op18(rng):
    ctx = rng.choice(CONTEXTS)
    n = rng.choice([5, 6])
    N = rng.choice(list(range(40,401,40)))
    uu = _until(lambda: _compose(rng, 40, n), lambda v: v.count(max(v)) == 1)
    m = uu.index(max(uu))
    pct = [Fraction(5 * x, 2) for x in uu]
    b = _bounds(rng, ctx, n)
    fm = N * uu[m] // 40
    u = ctx["unit"]
    title = "%s相對次數多邊形" % ctx["subject"]
    img = _chart_image("polygon", ctx, b, [("相對次數", pct)], True, max(pct), title, "相對次數多邊形，各點標有百分比。")
    prompt = ("下圖是某年級同學「%s」的相對次數多邊形，橫軸是組中點（單位：%s），縱軸是相對次數（%%）。"
              "已知人數最多的那一組有 %d 人。" % (ctx["subject"], u, fm))
    parts = [_part("這個年級共有幾位同學？", _n, N, "人")]
    steps = ["多邊形最高的點是 %s%%，就是人數最多的那一組。" % _canon(pct[m]),
             "這一組 %d 人占全體 %s%%，所以全體 = %d ÷ %s%% = %d 人。" % (fm, _canon(pct[m]), fm, _canon(pct[m]), N)]
    return dict(prompt=prompt, parts=parts, image=img, ref=_ref(steps, {"bounds": b, "units": uu, "N": N, "modal_count": fm}))


def _solve19(n, N, f, c, p):
    f, c, p = list(f), list(c), list(p)
    changed = True
    while changed:
        changed = False
        for i in range(n):
            if f[i] is None and p[i] is not None:
                f[i] = p[i] * N / 100
                changed = True
            if p[i] is None and f[i] is not None:
                p[i] = f[i] * 100 / N
                changed = True
            prev = 0 if i == 0 else c[i - 1]
            if c[i] is None and f[i] is not None and prev is not None:
                c[i] = prev + f[i]
                changed = True
            if f[i] is None and c[i] is not None and prev is not None:
                f[i] = c[i] - prev
                changed = True
            if i > 0 and c[i - 1] is None and c[i] is not None and f[i] is not None:
                c[i - 1] = c[i] - f[i]
                changed = True
        if c[n - 1] is None:
            c[n - 1] = Fraction(N)
            changed = True
    return all(v is not None for v in f + c + p)


def _op19(rng):
    ctx = CTX_AGE
    n = 5
    N = rng.choice([40, 50, 80, 100, 200])
    f = _compose(rng, N, n, 2)
    c0 = _cum0(f)
    p = [Fraction(100 * x, N) for x in f]
    b = _bounds(rng, ctx, n)

    def gen():
        return sorted(rng.sample(range(n), 2)), sorted(rng.sample(range(n), 2)), sorted(rng.sample(range(n), 2))

    def ok(v):
        fm_, cm_, pm_ = v
        if any(i in fm_ and i in cm_ and i in pm_ for i in range(n)):
            return False
        return _solve19(n, N, [None if i in fm_ else Fraction(f[i]) for i in range(n)],
                        [None if i in cm_ else Fraction(c0[i + 1]) for i in range(n)],
                        [None if i in pm_ else p[i] for i in range(n)])

    fm_, cm_, pm_ = _until(gen, ok)
    k = rng.randint(2, n - 1)
    rows = []
    for i in range(n):
        rows.append([_t(_il(b[i], b[i + 1])),
                     _in(K(1 + fm_.index(i))) if i in fm_ else _t(f[i]),
                     _in(K(3 + cm_.index(i))) if i in cm_ else _t(c0[i + 1]),
                     _unk() if i in pm_ else _t(_canon(p[i]))])
    rows.append([_t("合計"), _t(N), _t(N), _t("100")])
    table = _tbl("社區居民年齡分布表", ["年齡組（單位：歲）", "人數（人）", "累積人數（人）", "相對次數（%）"], rows)
    prompt = ("下表是某社區 %d 位居民的年齡分布，有些格子被擦掉了。需要填寫的人數與累積人數是輸入格 (1)～(4)；"
              "相對次數（%%）欄的「？」不用填，但要用來回答 (5)。" % N)
    parts = [_part("(%d) 缺少的人數：%s" % (1 + j, _il(b[i], b[i + 1])), _n, f[i], "人") for j, i in enumerate(fm_)]
    parts += [_part("(%d) 缺少的累積人數：未滿 %d 歲" % (3 + j, b[i + 1]), _n, c0[i + 1], "人") for j, i in enumerate(cm_)]
    parts.append(_part("(5) 兩個「？」相對次數（%）的和", _p, p[pm_[0]] + p[pm_[1]], "%"))
    parts.append(_part("(6) 未滿 %d 歲的累積相對次數（%%）" % b[k], _p, Fraction(100 * c0[k], N), "%"))
    steps = ["總人數 %d：人數 = 累積人數的差；相對次數 = 人數 ÷ %d × 100%%。" % (N, N),
             "缺少的人數：%s；缺少的累積人數：%s。" % ("、".join(str(f[i]) for i in fm_), "、".join(str(c0[i + 1]) for i in cm_)),
             "兩個「？」是 %s%% 與 %s%%，和是 %s。" % (_canon(p[pm_[0]]), _canon(p[pm_[1]]), _pc(p[pm_[0]] + p[pm_[1]])),
             "未滿 %d 歲有 %d 人，占 %s。" % (b[k], c0[k], _pc(Fraction(100 * c0[k], N)))]
    return dict(prompt=prompt, parts=parts, table=table,
                ref=_ref(steps, {"bounds": b, "freq": f, "N": N, "freq_missing": fm_, "cum_missing": cm_,
                                 "pct_missing": pm_, "k": k}))


def _op20(rng):
    ctx = CTX_WORK
    n = 6
    NA, NB = rng.choice([40, 60, 80, 100, 120]), rng.choice([40, 60, 80, 100, 120])

    def gen():
        ta, tb = rng.sample([n - 3, n - 2, n - 1], 2)
        ua = _compose(rng, 20, ta + 1) + [0] * (n - 1 - ta)
        ub = _compose(rng, 20, tb + 1) + [0] * (n - 1 - tb)
        i = rng.randint(0, n - 2)
        j = rng.randint(i + 1, n - 1)
        k = rng.randint(1, n - 2)
        T = rng.randint(k + 1, n - 1)
        return ua, ub, ta, tb, i, j, k, T

    def ok(v):
        ua, ub, ta, tb, i, j, k, T = v
        ca, cb = _cum0(ua), _cum0(ub)
        if ca[j] - ca[i] == cb[j] - cb[i]:
            return False
        if ca[k] == 0 or cb[k] == 0:
            return False
        return NA * (20 - ca[T]) != NB * (20 - cb[T])

    ua, ub, ta, tb, i, j, k, T = _until(gen, ok)
    ca, cb = _cum0(ua), _cum0(ub)
    b = _bounds(rng, ctx, n)
    pa = [5 * x for x in ca]
    pb = [5 * x for x in cb]
    xa, xb = NA * ca[k] // 20, NB * cb[k] // 20
    u = ctx["unit"]
    title = "A、B 兩公司累積相對次數折線圖"
    img = _chart_image("ogive", ctx, b, [("A 公司", pa), ("B 公司", pb)], True, 100, title,
                       "兩條累積相對次數折線，藍色圓點為 A 公司，橘色方塊為 B 公司。")
    prompt = ("A、B 兩家公司各抽樣一批員工，調查「%s」。下圖是兩家公司的累積相對次數折線圖，橫軸是組界（單位：%s），"
              "縱軸是累積相對次數（%%）。每一組都是「下限以上、未滿上限」。請選出 A 或 B。" % (ctx["subject"], u))
    cntA, cntB = NA * (20 - ca[T]) // 20, NB * (20 - cb[T]) // 20
    parts = [
        _part("(1) 加班時數在 %d 以上、未滿 %d %s的員工，占全公司比例較大的是哪一家？" % (b[i], b[j], u), _tc,
              "A" if ca[j] - ca[i] > cb[j] - cb[i] else "B"),
        _part("(2) 未滿 %d %s的員工，A 公司有 %d 人、B 公司有 %d 人。那麼 %d %s以上（含 %d）的實際人數，哪一家公司比較多？"
              % (b[k], u, xa, xb, b[T], u, b[T]), _tc, "A" if cntA > cntB else "B"),
        _part("(3) 加班時數最高的員工所在的組別，哪一家公司的組別比較高？", _tc, "A" if ta > tb else "B"),
    ]
    steps = ["(1) A 公司 %d%% − %d%% = %d%%，B 公司 %d%% − %d%% = %d%%。" % (pa[j], pa[i], pa[j] - pa[i], pb[j], pb[i], pb[j] - pb[i]),
             "(2) 未滿 %d 時，A 公司占 %d%%，所以 A 公司共 %d 人；B 公司占 %d%%，共 %d 人。%d 以上：A 公司 %d 人，B 公司 %d 人。"
             % (b[k], pa[k], NA, pb[k], NB, b[T], cntA, cntB),
             "(3) 折線最後一次上升的組：A 公司第 %d 組，B 公司第 %d 組。" % (ta + 1, tb + 1)]
    return dict(prompt=prompt, parts=parts, image=img, choices={1: _AB, 2: _AB, 3: _AB},
                ref=_ref(steps, {"bounds": b, "N_a": NA, "N_b": NB, "units_a": ua, "units_b": ub,
                                 "i": i, "j": j, "k": k, "T": T, "count_below_a": xa, "count_below_b": xb}))


def _op21(rng):
    ctx = rng.choice(CONTEXTS)
    n = 6
    N = rng.choice([20, 25, 40, 50, 80])
    f = _compose(rng, N, n)
    c0 = _cum0(f)
    b = _bounds(rng, ctx, n)
    u = ctx["unit"]
    subject = ctx["subject"]
    # statement 1
    s1_exact = rng.random() < 0.5
    if s1_exact:
        x = rng.randint(b[n - 1], b[n] - 1)
        t1 = "根據這張圖，可以確定全班「最高的成績」剛好是 %d %s。" % (x, u)
        a1 = "no"
        e1 = "分組資料只知道最高的成績落在 %s 這一組，無法知道剛好是多少，所以不正確。" % _il(b[n - 1], b[n])
        d1 = {"kind": "exact", "value": x}
    else:
        t1 = "根據這張圖，可以確定全班「最高的成績」落在「%s」這一組。" % _il(b[n - 1], b[n])
        a1 = "yes"
        e1 = "最後一組有 %d 人（累積由 %d 增加到 %d），所以最高的成績確實在這一組，只是不知道確切分數。" % (f[-1], c0[n - 1], N)
        d1 = {"kind": "interval", "index": n - 1}
    # statement 2
    r = rng.randint(1, N)
    jj = next(j for j in range(n) if N - c0[j + 1] + 1 <= r <= N - c0[j])
    t2v = rng.random() < 0.5
    cj = jj if t2v else rng.choice([j for j in range(n) if j != jj])
    t2 = "把全班成績由高到低排列，第 %d 名的成績落在「%s」這一組。" % (r, _il(b[cj], b[cj + 1]))
    e2 = "由高到低數：%d 以上的有 %d 人，所以第 %d 名落在 %s。" % (b[jj], N - c0[jj], r, _il(b[jj], b[jj + 1]))
    # statement 3
    k = rng.randint(1, n - 1)
    real = Fraction(100 * (N - c0[k]), N)
    t3v = rng.random() < 0.5
    if t3v:
        claim = real
    else:
        cands = {Fraction(100 * c0[k], N), real + Fraction(100, N), real - Fraction(100, N), real + 10, real - 10} - {real}
        claim = rng.choice(sorted(c for c in cands if 0 < c < 100))
    t3 = "成績在 %d %s以上（含 %d）的同學占全班的 %s%%。" % (b[k], u, b[k], _canon(claim))
    e3 = "%d 以上有 %d 人，占 %d ÷ %d × 100%% = %s。" % (b[k], N - c0[k], N - c0[k], N, _pc(real))
    if "成績" not in subject:
        t1=t1.replace("最高的成績", subject+"的最大值")
        e1=e1.replace("最高的成績", subject+"的最大值").replace("確切分數", "確切數值")
        t2=t2.replace("成績", subject)
        t3=t3.replace("成績", subject)
    title = "%s累積次數折線圖" % ctx["subject"]
    img = _chart_image("ogive", ctx, b, [("累積人數", c0)], False, N, title, "累積次數折線圖，各點標有累積人數。")
    prompt = ("下圖是某班 %d 位同學「%s」的累積次數折線圖。橫軸是組界（單位：%s），縱軸是累積人數（單位：人）。"
              "請判斷下面三個敘述是否正確：\n（一）%s\n（二）%s\n（三）%s" % (N, ctx["subject"], u, t1, t2, t3))
    parts = [_part("敘述（一）是否正確？", _yn, a1), _part("敘述（二）是否正確？", _yn, "yes" if t2v else "no"),
             _part("敘述（三）是否正確？", _yn, "yes" if t3v else "no")]
    steps = ["（一）" + e1, "（二）" + e2 + ("敘述正確。" if t2v else "敘述的組別不同，不正確。"),
             "（三）" + e3 + ("敘述正確。" if t3v else "敘述的百分比不同，不正確。")]
    return dict(prompt=prompt, parts=parts, image=img, choices={1: _YN, 2: _YN, 3: _YN},
                ref=_ref(steps, {"bounds": b, "freq": f, "s1": d1, "rank": r, "claimed_class": cj, "k": k,
                                 "claimed_percent": _canon(claim)}))


_GENERATORS = {i: globals()["_op%02d" % i] for i in range(1, 22)}

# ----------------------------------------------------------------------------
# assembly
# ----------------------------------------------------------------------------
_MODE_INFO = {
    "number": ("number", "rational_equal", "decimal_fraction_equivalent", "可輸入整數、小數或分數"),
    "percent": ("percent", "percent_rational_equal", "percent_sign_optional_decimal_fraction",
                "可輸入 22.5、22.5% 或等值小數比例0.225"),
    "interval_choice": ("choice_buttons", "choice_exact", "exact_choice", "請按一個組別按鈕"),
    "two_choice": ("choice_buttons", "choice_exact", "exact_choice", "請按 A 或 B"),
    "yes_no": ("choice_buttons", "choice_exact", "exact_choice", "請按「是」或「否」"),
}


def _table_slots(table):
    slots = {}
    if table:
        for r, row in enumerate(table["rows"]):
            for c, cell in enumerate(row):
                if cell.get("kind") == "input":
                    slots[cell["key"]] = {"row": r, "column_index": c, "column": table["columns"][c]}
    return slots


def _assemble(op, seed, spec, constraints=None):
    modes = [f["mode"] for f in op["fields"]]
    if [p["mode"] for p in spec["parts"]] != modes:
        raise RuntimeError("field modes do not match contract for %s" % op["operation"])
    table = spec.get("table")
    slots = _table_slots(table)
    parts, answer = [], {}
    for idx, p in enumerate(spec["parts"], 1):
        key = K(idx)
        mode = p["mode"]
        itype, checker, eq, hint = _MODE_INFO[mode]
        if mode in ("number", "percent"):
            choices = []
            answer[key] = _canon(p["answer"])
        else:
            choices = copy.deepcopy(spec.get("choices", {}).get(idx))
            if mode == "yes_no":
                choices = copy.deepcopy(_YN)
            answer[key] = p["answer"]
            if choices is None or answer[key] not in [c["value"] for c in choices]:
                raise RuntimeError("bad choice answer in %s %s" % (op["operation"], key))
        parts.append({
            "key": key, "label": p["label"], "mode": mode, "input_type": itype, "checker": checker,
            "checker_key": key, "equivalence_type": eq, "choices": choices, "unit": p["unit"], "hint": hint,
            "group": "table" if key in slots else "other", "location": slots.get(key),
        })
    if set(slots) - set(answer):
        raise RuntimeError("table slot without field in %s" % op["operation"])
    has_ref = "reference_plot" in spec or op["order"] == 21
    contract = {
        "grading": op["grading"],
        "parts": parts,
        "groups": {g: [p["key"] for p in parts if p["group"] == g] for g in ("table", "other")},
        "reference": {"scored": False, "after_grade": has_ref,
                      "kind": "plot" if "reference_plot" in spec else ("reasoning" if op["order"] == 21 else None)},
    }
    question = spec["prompt"] + "\n" + "\n".join(p["label"] for p in parts)
    if any(p["mode"]=="percent" for p in parts):question += "\n百分比可寫百分數（例如20%或20），也可寫等值小數比例0.2；0.2%則不同。"
    item = {
        "prompt": spec["prompt"],
        "question_text": question,
        "answer": answer,
        "answer_contract": contract,
        "reference_solution": spec["ref"],
    }
    if spec.get("image"):
        item["image"] = spec["image"]
    if table:
        item["table_data"] = table
    if "reference_plot" in spec:
        item["reference_plot"] = spec["reference_plot"]
    item["meta"] = {
        "domain_key": DOMAIN_KEY, "operation": op["operation"], "order": op["order"], "seed": seed,
        "skill_id": op["skill_id"], "source_anchor_id": op["source_anchor_id"], "stage": op["stage"],
        "assessment_position": op["assessment_position"], "constraints": copy.deepcopy(constraints) if constraints else None,
    }
    return item


def _check_seed(seed):
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed must be an int")


def _sonnet_generate(order_or_operation, seed):
    op = _lookup(order_or_operation)
    _check_seed(seed)
    spec = _GENERATORS[op["order"]](_rng(op["operation"], seed))
    return _assemble(op, seed, spec)


_ALLOWED_CONSTRAINTS = {"stage", "skill_id", "source_anchor_id", "assessment_position", "source_kind", "grading"}


def _sonnet_build(*, seed, domain_operation, constraints=None):
    op = _lookup(domain_operation)
    if constraints:
        if not isinstance(constraints, Mapping):
            raise TypeError("constraints must be a mapping")
        for ck, cv in constraints.items():
            if ck not in _ALLOWED_CONSTRAINTS:
                raise ValueError("unsupported constraint: %r" % (ck,))
            if op[ck] != cv:
                raise ValueError("constraint %s=%r not satisfied by %s" % (ck, cv, op["operation"]))
    _check_seed(seed)
    spec = _GENERATORS[op["order"]](_rng(op["operation"], seed))
    return _assemble(op, seed, spec, dict(constraints) if constraints else None)


def _sonnet_adapt(item, *, seed=None, constraints=None):
    """Return a new variant of the same operation (different seed, same contract)."""
    meta = item["meta"]
    op = _lookup(meta["operation"])
    start = meta["seed"] + 1 if seed is None else seed
    cand = _sonnet_build(seed=start, domain_operation=op["operation"], constraints=constraints)
    if seed is None:
        for s in range(start + 1, start + 60):
            if cand["question_text"] != item["question_text"] or cand["answer"] != item["answer"]:
                break
            cand = _sonnet_build(seed=s, domain_operation=op["operation"], constraints=constraints)
    return cand


# ----------------------------------------------------------------------------
# parsing, grading, student view, validation
# ----------------------------------------------------------------------------
_NUM_RE = re.compile(r"^([+-]?)(\d+(?:\.\d*)?|\.\d+)$")
_FRAC_RE = re.compile(r"^([+-]?)(\d+)\s*/\s*(\d+)$")
_YES = {"yes", "y", "true", "是", "對", "正確"}
_NO = {"no", "n", "false", "否", "錯", "不正確"}


def _parse_rational(raw, allow_percent):
    if raw is None or isinstance(raw, bool):
        return None
    if isinstance(raw, int):
        return Fraction(raw)
    if isinstance(raw, Fraction):
        return raw
    if isinstance(raw, float):
        if raw != raw or raw in (float("inf"), float("-inf")):
            return None
        return Fraction(Decimal(repr(raw)))
    if not isinstance(raw, str):
        return None
    s = unicodedata.normalize("NFKC", raw).strip()
    if s.endswith("%"):
        if not allow_percent:
            return None
        s = s[:-1].strip()
    if not s or len(s) > 30:
        return None
    m = _NUM_RE.match(s)
    if m:
        return Fraction(Decimal(m.group(1) + m.group(2)))
    m = _FRAC_RE.match(s)
    if m and int(m.group(3)) != 0:
        v = Fraction(int(m.group(2)), int(m.group(3)))
        return -v if m.group(1) == "-" else v
    return None


def _parse_choice(raw, part):
    if not isinstance(raw, str):
        return None
    s = unicodedata.normalize("NFKC", raw).strip()
    if not s:
        return None
    for c in part["choices"]:
        if s == c["value"] or s == c["label"] or s.lower() == c["value"].lower():
            return c["value"]
    if part["mode"] == "yes_no":
        if s.lower() in _YES:
            return "yes"
        if s.lower() in _NO:
            return "no"
    return None


def grade(item, response):
    parts = item["answer_contract"]["parts"]
    resp = response if isinstance(response, Mapping) else {}
    res = {}
    for p in parts:
        key = p["key"]
        raw = resp.get(key)
        if raw is None or (isinstance(raw, str) and not raw.strip()):
            st = "missing"
        elif p["mode"] in ("number", "percent"):
            v = _parse_rational(raw, p["mode"] == "percent")
            if v is None:
                st = "invalid"
            else:
                target = _parse_rational(item["answer"][key], True)
                explicit_percent = isinstance(raw,str) and unicodedata.normalize("NFKC",raw).strip().endswith("%")
                correct = v == target or (p["mode"] == "percent" and not explicit_percent and v * 100 == target)
                st = "correct" if correct else "wrong"
        else:
            v = _parse_choice(raw, p)
            st = "invalid" if v is None else ("correct" if v == item["answer"][key] else "wrong")
        res[key] = {"status": st, "correct": st == "correct"}
    groups = {}
    for g in ("table", "other"):
        keys = [p["key"] for p in parts if p["group"] == g]
        groups[g] = {"earned": sum(res[k]["correct"] for k in keys), "total": len(keys)}
    earned = sum(r["correct"] for r in res.values())
    complete = all(r["status"] not in ("missing", "invalid") for r in res.values())
    out = {
        "correct": earned == len(parts), "complete": complete, "earned": earned, "total": len(parts),
        "score": earned / len(parts) if parts else 0.0, "parts": res, "groups": groups,
        "unexpected_keys": sorted(str(k) for k in resp if k not in res),
    }
    if complete:
        out["reference_solution"] = copy.deepcopy(item["reference_solution"])
        if "reference_plot" in item:
            out["reference_plot"] = copy.deepcopy(item["reference_plot"])
    return out


def student_view(item):
    ac = item["answer_contract"]
    keep = ("key", "label", "mode", "input_type", "choices", "unit", "hint", "group", "location")
    view = {
        "prompt": item["prompt"],
        "question_text": item["question_text"],
        "answer_contract": {
            "grading": ac["grading"],
            "parts": [{k: copy.deepcopy(p[k]) for k in keep} for p in ac["parts"]],
            "groups": copy.deepcopy(ac["groups"]),
            "reference_after_grade": ac["reference"]["after_grade"],
        },
        "meta": {k: item["meta"][k] for k in ("domain_key", "operation", "order", "skill_id", "source_anchor_id",
                                              "stage", "assessment_position")},
    }
    if "image" in item:
        view["image"] = item["image"]
    if "table_data" in item:
        view["table_data"] = copy.deepcopy(item["table_data"])
    return view


def _monotone_ok(points):
    ys = [p["y"] for p in points]
    return bool(points) and points[0]["y"] == 0 and all(a <= b for a, b in zip(ys, ys[1:]))


def _sonnet_validate(item):
    errors = []
    try:
        meta = item["meta"]
        op = _lookup(meta["operation"])
        if meta.get("domain_key") != DOMAIN_KEY or meta.get("order") != op["order"]:
            errors.append("meta mismatch")
        for k in ("skill_id", "source_anchor_id", "stage", "assessment_position"):
            if meta.get(k) != op[k]:
                errors.append("meta.%s mismatch" % k)
        ac = item["answer_contract"]
        if [(p["key"], p["mode"]) for p in ac["parts"]] != [(f["key"], f["mode"]) for f in op["fields"]]:
            errors.append("answer_contract parts differ from contract fields")
        if list(item["answer"]) != [f["key"] for f in op["fields"]]:
            errors.append("answer keys differ from contract fields")
        fresh = _sonnet_generate(op["order"], meta["seed"])
        for k in set(fresh) | set(item):
            if k != "meta" and fresh.get(k) != item.get(k):
                errors.append("content differs from regeneration: %s" % k)
        full = grade(item, item["answer"])
        if not (full["correct"] and full["complete"]):
            errors.append("reference answer does not grade correct")
        if grade(item, {})["correct"] or grade(item, {})["complete"]:
            errors.append("empty response accepted")
        for p in ac["parts"]:
            bad = dict(item["answer"])
            if p["mode"] in ("number", "percent"):
                bad[p["key"]] = _canon(_parse_rational(item["answer"][p["key"]], True) + 1)
            else:
                bad[p["key"]] = next(c["value"] for c in p["choices"] if c["value"] != item["answer"][p["key"]])
            if grade(item, bad)["correct"]:
                errors.append("wrong value accepted for %s" % p["key"])
        slots = set(_table_slots(item.get("table_data")))
        if slots != set(ac["groups"]["table"]):
            errors.append("table slots differ from table-group fields")
        if "reference_plot" in item and not _monotone_ok(item["reference_plot"]["points"])\
                and item["reference_plot"]["type"] == "ogive":
            errors.append("reference ogive not monotone from 0")
        sv = json.dumps(student_view(item), ensure_ascii=False)
        for secret in ("reference_solution", "reference_plot", "checker", "\"answer\""):
            if secret in sv:
                errors.append("student view leaks %s" % secret)
        if "reference_plot" in item and item["reference_plot"]["svg"] in sv:
            errors.append("student view leaks reference plot")
    except Exception as exc:  # noqa: BLE001 - report any malformed item as invalid
        errors.append("exception: %s: %s" % (type(exc).__name__, exc))
    return {"valid": not errors, "errors": errors}


# Host adaptation: source-pinned, native structured table and approved SVG.
SCOPE=tuple(SCOPE);SKILLS=tuple(SKILLS)
OPERATIONS={x["operation"]:x["order"] for x in _sonnet_OPERATIONS}
FORMAL={x["operation"]:dict(x) for x in _sonnet_OPERATIONS}
def mastery_for(order):return _lookup(order)["operation"]

def generate(order,seed):
    q=_sonnet_generate(order,seed);op=q["meta"]["operation"];m=FORMAL[op];n=m["order"]
    parts=[];answer=dict(q["answer"])
    for i,origin in enumerate(q["answer_contract"]["parts"],1):
        mode=origin["mode"];p=dict(key=origin["key"],label=origin["label"],mode=mode,answer_order=i-1)
        if mode=="number":p.update(checker="rational_checker",input_type="number",equivalence_type="numeric_equivalence")
        elif mode=="percent":p.update(checker="rational_checker",input_type="percent",equivalence_type="numeric_equivalence",required_form="junior_statistics_percentage_equivalent")
        elif mode=="yes_no":
            p.update(checker="text_short_checker",input_type="select",equivalence_type="normalized_string",choices=["是","否"])
            answer[p["key"]]="是" if answer[p["key"]]=="yes" else "否"
        elif mode=="two_choice":
            p.update(checker="choice_label_checker",input_type="select",equivalence_type="choice_label",choices=["A","B"])
        else:
            p.update(checker="text_short_checker",input_type="select",equivalence_type="normalized_string",choices=[dict(value=c["value"],text=c["label"],label=c["label"]) for c in origin["choices"]])
        p["checker_key"]=p["checker"];parts.append(p)
    text=q["question_text"]
    if any(p["mode"]=="percent" for p in parts) and "0.2" not in text:text+="\n百分比可寫百分數（20%或20），也可寫等值小數比例0.2；0.2%不同。"
    if n in (3,7,9,10):text+="\n作圖請在下方計算紙完成；自動評分只檢查填答欄，答對後可對照參考圖。"
    result=dict(question_text=text,question=text,answer=answer,correct_answer=dict(answer),answer_type="multi_part",presentation_mode="multiple_inputs",component_id=m["source_anchor_id"],problem_type_id=op,source_kind=m["stage"],stage=m["stage"],skill_id=m["skill_id"],domain_key=DOMAIN_KEY,source_order=n,assessment_position=m["assessment_position"],grading=m["grading"],variation_available=True,handwriting_allowed=True,reference_visibility="after_grade",reference_solution=list(q["reference_solution"]["steps"]),answer_contract=dict(answer_type="multi_part",checker="multi_part_answer_checker",parts=parts,grading=m["grading"],presentation_mode="multiple_inputs"),input_mapping={p["key"]:p["label"] for p in parts})
    if q.get("table_data"):
        t=q["table_data"];rows=[];blank=[];by={part["key"]:part for part in parts}
        for r,row in enumerate(t["rows"]):
            rr=[]
            for c,cell in enumerate(row):
                if cell.get("kind")=="input":
                    k=cell["key"];rr.append("")
                    blank.append(dict(row=r,col=c,field_key=k,label=f"({by[k]['answer_order']+1})",input_type=by[k]["input_type"]))
                else:rr.append(cell.get("text",""))
            rows.append(rr)
        if blank:
            covered={b["field_key"] for b in blank}
            for part in parts:
                if part["key"] not in covered:
                    # Existing table-fill renderer owns all fields; present extra
                    # calculation as a labeled final row, never silently drop it.
                    rr=[part["label"]]+[""]*(len(t["columns"])-1);r=len(rows);rows.append(rr)
                    blank.append(dict(row=r,col=len(rr)-1,field_key=part["key"],label=part["label"],input_type=part["input_type"]))
            result["table_data"]=dict(type="table_fill",headers=t["columns"],rows=rows,blank_cells=blank,answer_order=[p["key"] for p in parts])
        else:result["table_data"]=dict(type="table",interaction_mode="readonly",rows=[t["columns"]]+rows)
    if q.get("image"):
        from core.junior_generated_visual import data_url
        result["image_base64"]=data_url([{"svg":q["image"]}])
        result["visual_spec"]={"kind":"image","placement":"stem_with_handwriting" if n in (3,7,9,10) else "stem","handwriting_allowed":True}
        if n in (3,7,9,10):result["visual_spec"]["junior_geometry_ratio"]=(2 if n==10 else 1)*_H/_W
    if q.get("reference_plot"):
        from core.junior_generated_visual import data_url
        result["reference_image"]=data_url([{"svg":q["reference_plot"]["svg"]}])
    return result

def build(*,seed,domain_operation,constraints=None):
    if constraints:raise ValueError("unsupported constraints")
    if domain_operation not in OPERATIONS:raise ValueError("unknown operation")
    seed=random.SystemRandom().getrandbits(32) if seed is None else seed
    q=generate(domain_operation,seed)
    return dict(domain_operation=domain_operation,answer=q["answer"],givens=dict(seed=seed,source_anchor_id=anchor(domain_operation)))

def validate(envelope,**_):
    try:return isinstance(envelope,dict) and build(seed=envelope["givens"]["seed"],domain_operation=envelope["domain_operation"])==envelope
    except (KeyError,ValueError,TypeError,AttributeError):return False

def adapt(matrix,*,domain_operation,**_):
    if not isinstance(matrix,dict) or matrix.get("domain_operation")!=domain_operation or not validate(matrix):raise ValueError("wrong envelope")
    return generate(domain_operation,matrix["givens"]["seed"])

def reviewed_order(row):
    from core.junior_kangxuan_originals import entry_for_junior_reviewed_row
    if (row.source_curriculum,row.source_volume,row.source_chapter,row.source_section)!=SCOPE:return None
    try:
        source=json.loads(row.notes or "{}")["question_anchor"];order=source["source_order"]
        if source["publisher"]=="kangxuan" and source["anchor_id"]==anchor(order) and row.skill_id==skill_for(order) and entry_for_junior_reviewed_row(row):return order
    except (KeyError,ValueError,TypeError,StopIteration):return None
    return None

def resolve_catalog(rows):
    mapped={}
    for row in rows:
        n=reviewed_order(row)
        if n is None or n in mapped:return {}
        mapped[n]=row.id
    if set(mapped)!=set(OPERATIONS.values()):return {}
    return {anchor(n):dict(textbook_example_id=mapped[n],source_anchor_id=anchor(n),skill_id=skill_for(n),operation=mastery_for(n),mastery_type=mastery_for(n),stage=stage(n),worksheet_order=FORMAL[mastery_for(n)]["assessment_position"],graded=True) for n in sorted(mapped)}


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
