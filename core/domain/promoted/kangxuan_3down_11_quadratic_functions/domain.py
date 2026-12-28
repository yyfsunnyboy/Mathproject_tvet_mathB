# -*- coding: utf-8 -*-
"""Original deterministic generators for 3down 1-1 quadratic functions (44 operations).

Standard library only.  Public API: build, validate, adapt, generate.
"""
import base64
import itertools
import math
import random
from fractions import Fraction as F

_raw_domain_key = "junior_kangxuan_3down_11_quadratic_functions"

_SK = {
    "MQ": "jh_數學3下_MeaningOfQuadraticFunction",
    "G2": "jh_數學3下_GraphOfQuadraticFunctionYAX2K",
    "GH": "jh_數學3下_GraphOfQuadraticFunctionYAXH2K",
    "MM": "jh_數學3下_MaximumAndMinimumOfQuadraticFunction",
}
_SKILLS = (["MQ"] * 3 + ["G2"] * 10 + ["GH"] * 10 + ["MM"] * 6 + ["MQ"] + ["G2"] * 4
           + ["MM", "GH", "GH", "GH", "GH", "GH", "MM", "MM", "GH", "GH"])
_TAGS = ("P E P E P E P P E P E P P E P E P P E P P E P E P E P E P".split()
         + ["P"] * 7 + ["X"] * 8)

_raw_operations = []
_cnt = {"P": 0, "E": 0, "X": 0}
for _o in range(1, 45):
    _t = _TAGS[_o - 1]
    _cnt[_t] += 1
    _base = {"P": "in_class_practice", "E": "example", "X": "exercise"}[_t]
    if _t == "E":
        _kind, _stage = "textbook_example", "basic"
    elif _t == "X":
        _kind, _stage = ("challenge" if _o == 44 else "section_assessment"), "assessment"
    elif _o >= 30:
        _kind, _stage = "concept_check", "basic"
    else:
        _kind, _stage = "in_class_practice", "advanced"
    _raw_operations.append({
        "order": _o,
        "operation": "junior_kx_3down_11_src%02d" % _o,
        "skill_id": _SK[_SKILLS[_o - 1]],
        "source_anchor_id": "junior_high_math_jh_3_down_1-1_%s_%03d_%03d" % (_base, _cnt[_t], _o),
        "source_kind": _kind,
        "stage": _stage,
        "assessment_position": (_o - 36) if _o >= 37 else None,
    })
_BY_NAME = {o["operation"]: o for o in _raw_operations}

# ---------------------------------------------------------------- formatting


def fstr(v):
    return str(F(v))


def ftex(v):
    v = F(v)
    if v.denominator == 1:
        return str(v.numerator)
    return ("-" if v < 0 else "") + "\\frac{%d}{%d}" % (abs(v.numerator), v.denominator)


def coef(a):
    a = F(a)
    if a == 1:
        return ""
    if a == -1:
        return "-"
    return ftex(a)


def sadd(v):
    v = F(v)
    return ("+" if v > 0 else "-") + ftex(abs(v))


def vtex(a, h, k):
    a, h, k = F(a), F(h), F(k)
    if h == 0:
        core = coef(a) + "x^2"
    else:
        core = coef(a) + "(x" + sadd(-h) + ")^2"
    if k != 0:
        core += sadd(k)
    return "y=" + core


def T(s):
    return "$" + s + "$"


def pt(x, y):
    return "(" + ftex(x) + "," + ftex(y) + ")"


def pstr(c2, c1=0, c0=0):
    terms = []
    for c, m in ((F(c2), "x^2"), (F(c1), "x"), (F(c0), "")):
        if c == 0:
            continue
        cs = str(c.numerator) if c.denominator == 1 else "(%d/%d)" % (c.numerator, c.denominator)
        if m == "":
            terms.append(cs)
        elif c == 1:
            terms.append(m)
        elif c == -1:
            terms.append("-" + m)
        else:
            terms.append(cs + "*" + m)
    if not terms:
        return "0"
    return "+".join(terms).replace("+-", "-")


def vexp(a, h, k):
    a, h, k = F(a), F(h), F(k)
    return pstr(a, -2 * a * h, a * h * h + k)


def gtex(terms):
    s = ""
    for c, m in terms:
        c = F(c)
        if c == 0:
            continue
        body = (coef(abs(c)) + m) if m else ftex(abs(c))
        s += ("-" if c < 0 else ("+" if s else "")) + body
    return s


def nz(rng, lo, hi):
    return rng.choice([v for v in range(lo, hi + 1) if v != 0])


def val(a, h, k, x):
    return F(a) * (F(x) - F(h)) ** 2 + F(k)


ABS_POOL = [F(1, 4), F(1, 3), F(1, 2), F(2, 3), F(1), F(2), F(3), F(4)]
DIR = ["開口向上", "開口向下", "皆非"]
EXT = ["有最大值", "有最小值", "皆沒有"]


def other_a(rng, a, n, sign=None):
    s = sign if sign else (1 if a > 0 else -1)
    pool = [x * s for x in ABS_POOL if max(abs(a), x) / min(abs(a), x) >= F(3, 2)]
    return rng.sample(pool, n)


def choice3(rng, correct, wrongs):
    items = [correct] + list(wrongs)
    idx = [0, 1, 2]
    rng.shuffle(idx)
    return [items[i] for i in idx], "ABC"[idx.index(0)]


def pick_wrongs(rng, correct, forced, extra, n=2):
    out = []
    for c in list(forced) + rng.sample(list(extra), len(extra)):
        if c != correct and c not in out:
            out.append(c)
        if len(out) == n:
            break
    return out


def rshift(rng):
    t = rng.randint(0, 3)
    h = nz(rng, -4, 4) if t in (2, 3) else 0
    k = nz(rng, -5, 5) if t in (1, 3) else 0
    return F(h), F(k)


# ---------------------------------------------------------------- SVG


def svg_panels(options, labels=True):
    curves = [c for o in options for c in o]
    xr = max(4, max(math.ceil(abs(float(c[1]))) for c in curves) + 3)
    ys = [F(0)]
    for (a, h, k, _n) in curves:
        ys += [k, k + a * 4]
    ylo, yhi = float(min(ys)), float(max(ys))
    span = yhi - ylo
    step = 1
    for st in (1, 2, 5, 10, 20, 50):
        step = st
        if span / st <= 8:
            break
    lo = int(math.floor((ylo - 0.4 * step) / step)) * step
    hi = int(math.ceil((yhi + 0.4 * step) / step)) * step
    xstep = 1 if xr <= 8 else 2
    ph = 200
    n = len(options)
    X0, X1 = 40.0, 376.0
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="390" height="%d" viewBox="0 0 390 %d" '
           'font-family="sans-serif">' % (ph * n, ph * n),
           '<rect width="390" height="%d" fill="#ffffff"/>' % (ph * n)]
    colors = ["#1f5fbf", "#c0392b"]
    for i, opt in enumerate(options):
        oy = i * ph
        ytop, ybot = oy + 30.0, oy + ph - 16.0

        def px(x, _xr=xr):
            return X0 + (float(x) + _xr) / (2.0 * _xr) * (X1 - X0)

        def py(y, _yt=ytop, _yb=ybot):
            return _yb - (float(y) - lo) / float(hi - lo) * (_yb - _yt)

        pid = "ABC"[i] if labels else "0"
        g = ['<g id="panel%s">' % pid,
             '<rect x="1" y="%d" width="388" height="%d" fill="none" stroke="#999999"/>' % (oy + 1, ph - 2)]
        if labels:
            g.append('<text x="8" y="%d" font-size="16" font-weight="bold">%s</text>' % (oy + 21, pid))
        g.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#000000"/>' % (X0, py(0), X1, py(0)))
        g.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#000000"/>' % (px(0), ytop, px(0), ybot))
        g.append('<text x="%.2f" y="%.2f" font-size="11">x</text>' % (X1 + 4, py(0) + 4))
        g.append('<text x="%.2f" y="%.2f" font-size="11">y</text>' % (px(0) + 5, ytop - 4))
        g.append('<text x="%.2f" y="%.2f" font-size="10" text-anchor="end">O</text>' % (px(0) - 3, py(0) + 11))
        t0 = (xr // xstep) * xstep
        for t in range(-t0, t0 + 1, xstep):
            if t == 0:
                continue
            g.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#000000"/>'
                     % (px(t), py(0) - 3, px(t), py(0) + 3))
            g.append('<text class="xl" x="%.2f" y="%.2f" font-size="10" text-anchor="middle">%d</text>'
                     % (px(t), py(0) + 14, t))
        for t in range(lo, hi + 1, step):
            if t == 0:
                continue
            g.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#000000"/>'
                     % (px(0) - 3, py(t), px(0) + 3, py(t)))
            g.append('<text class="yl" x="%.2f" y="%.2f" font-size="10" text-anchor="end">%d</text>'
                     % (px(0) - 5, py(t) + 4, t))
        for ci, (a, h, k, name) in enumerate(opt):
            col = colors[ci % 2]
            dash = ' stroke-dasharray="6 4"' if ci == 1 else ""
            run = []
            runs = []
            N = 600
            for j in range(N + 1):
                x = -xr + 2.0 * xr * j / N
                y = float(a) * (x - float(h)) ** 2 + float(k)
                if lo <= y <= hi:
                    run.append((px(x), py(y)))
                else:
                    if len(run) >= 2:
                        runs.append(run)
                    run = []
            if len(run) >= 2:
                runs.append(run)
            for r in runs:
                pts = " ".join("%.2f,%.2f" % p for p in r)
                g.append('<polyline class="c" data-curve="%d" fill="none" stroke="%s" stroke-width="2"%s points="%s"/>'
                         % (ci, col, dash, pts))
            g.append('<circle class="v" data-curve="%d" cx="%.2f" cy="%.2f" r="3.5" fill="%s"/>'
                     % (ci, px(h), py(k), col))
            if name:
                lx = 200 + ci * 90
                g.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="2"%s/>'
                         % (lx, oy + 14, lx + 26, oy + 14, col, dash))
                g.append('<text x="%d" y="%d" font-size="13">%s</text>' % (lx + 32, oy + 19, name))
        # Draw axis text last with a thin white halo so shallow or shifted curves cannot obscure tick numbers.
        ticks=[x for x in g if x.startswith('<text class="xl"') or x.startswith('<text class="yl"')]
        g=[x for x in g if x not in ticks]
        g.extend(x.replace('font-size="10"', 'font-size="10" paint-order="stroke fill" stroke="#fff" stroke-width="2.2" stroke-linejoin="round"') for x in ticks)
        g.append("</g>")
        out.extend(g)
    out.append("</svg>")
    return "".join(out)


def _uri(svg):
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")


# ---------------------------------------------------------------- question container


class Q:
    def __init__(self):
        self.lines = []
        self.parts = []
        self.figs = []
        self.sol = []
        self.meta = {"graphs": []}

    def say(self, t):
        self.lines.append(t)

    def _add(self, label, mode, ans, choices=None):
        n = len(self.parts) + 1
        self.parts.append({"key": "part_%d" % n, "label": label, "mode": mode,
                           "answer": ans, "choices": choices})
        return n

    def num(self, label, v):
        n = self._add(label, "number", fstr(v))
        self.lines.append("(%d) %s" % (n, label))

    def expr(self, label, text):
        n = self._add(label, "expression", text)
        self.lines.append("(%d) %s" % (n, label))

    def yn(self, label, truth):
        n = self._add(label, "yes_no", "是" if truth else "否", ["是", "否"])
        self.lines.append("(%d) %s（是／否）" % (n, label))

    def abc(self, label, letter, opts):
        n = self._add(label, "abc", letter, ["A", "B", "C"])
        self.lines.append("(%d) %s" % (n, label))
        for L, t in zip("ABC", opts):
            self.lines.append("　%s. %s" % (L, t))

    def graph(self, rng, label, correct, wrongs, title):
        options = [correct] + list(wrongs)
        idx = [0, 1, 2]
        rng.shuffle(idx)
        shown = [options[i] for i in idx]
        letter = "ABC"[idx.index(0)]
        self.figs.append({"title": title, "svg": svg_panels(shown)})
        self.meta["graphs"].append({"options": shown, "answer": letter, "fig": len(self.figs) - 1})
        n = self._add(label, "abc", letter, ["A", "B", "C"])
        self.lines.append("(%d) %s（請由圖中的 A、B、C 選出）" % (n, label))

    def graph1(self, rng, label, correct, wrongs, title):
        c = [(F(correct[0]), F(correct[1]), F(correct[2]), None)]
        w = [[(F(x[0]), F(x[1]), F(x[2]), None)] for x in wrongs]
        self.graph(rng, label, c, w, title)

    def answer(self):
        return {p["key"]: p["answer"] for p in self.parts}


def ask_y(q, a, h, k, xs):
    outs = []
    for x in xs:
        v = val(a, h, k, x)
        q.num("當 $x=%s$ 時，$y=$？" % ftex(x), v)
        outs.append("x=%s 時 y=%s" % (fstr(x), fstr(v)))
    q.sol.append("把 x 代入函數：" + "；".join(outs))


def dir_part(q, a):
    q.abc("此函數圖形的開口方向？", "A" if a > 0 else "B", DIR)


def vertex_parts(q, h, k, which):
    q.num("%s的 $x$ 坐標" % which, h)
    q.num("%s的 $y$ 坐標" % which, k)


# ---------------------------------------------------------------- generators


def _g01_bad(rng, kind):
    if kind == "linear":
        p = rng.choice([-4, -3, -2, 2, 3, 5])
        c = nz(rng, -6, 6)
        return (kind, {"p": p, "c": c}, "y=" + coef(F(p)) + "x" + sadd(c), False)
    if kind == "recip":
        c = rng.randint(1, 4)
        k = nz(rng, -5, 5)
        return (kind, {"c": c, "k": k}, "y=\\frac{%d}{x^2}%s" % (c, sadd(k)), False)
    if kind == "cancel":
        p = nz(rng, -5, 5)
        c = nz(rng, -5, 5)
        return (kind, {"p": p, "c": c}, "y=(x%s)^2-x^2%s" % (sadd(p), sadd(c)), False)
    m = nz(rng, -4, 4)
    return ("cubic", {"m": m}, "y=x^3" + ("+" if m > 0 else "-") + coef(F(abs(m))) + "x^2", False)


def g01(rng, q):
    a = F(rng.choice([2, 3, 4, -1, -2, -3, F(1, 2), -F(1, 2), F(2, 3)]))
    h = nz(rng, -5, 5)
    k = rng.randint(-6, 6)
    items = [("vertex", {"a": a, "h": F(h), "k": F(k)}, vtex(a, h, k), True)]
    n = rng.choice([2, 3, 5, 7])
    s = rng.choice([1, -1])
    c = rng.randint(-6, 6)
    tex = "y=" + ("-" if s < 0 else "") + "\\sqrt{%d}x^2" % n + (sadd(c) if c else "")
    items.append(("irr", {"n": n, "s": s, "c": c}, tex, True))
    kinds = rng.sample(["linear", "recip", "cancel", "cubic"], 2)
    items.append(_g01_bad(rng, kinds[0]))
    if rng.random() < 0.5:
        items.append(_g01_bad(rng, kinds[1]))
    else:
        p, r = nz(rng, -5, 5), nz(rng, -5, 5)
        items.append(("factor", {"p": p, "r": r}, "y=(x%s)(x%s)" % (sadd(p), sadd(r)), True))
    rng.shuffle(items)
    q.say("判斷下列四個函數關係式，哪些是 $x$ 的二次函數。")
    for kind, params, tex, truth in items:
        q.yn(T(tex) + " 是否為二次函數？", truth)
    q.meta["items"] = [{"kind": it[0], "params": it[1], "truth": it[3]} for it in items]
    q.sol.append("化簡後，最高次項為 x 的二次且係數不為 0 才是二次函數。")


def g02(rng, q):
    s = rng.randint(6, 60)
    P = 2 * s
    who = rng.choice(["長方形紙板", "長方形花圃", "長方形相框"])
    q.say("一個%s的周長為 $%d$ 公分，其中一邊長為 $x$ 公分，面積為 $y$ 平方公分。" % (who, P))
    q.expr("以 $x$ 表示 $y$：$y=$？", pstr(-1, s, 0))
    q.yn("$y$ 是否為 $x$ 的二次函數？", True)
    q.meta["s"] = s
    q.sol.append("另一邊為 %d-x，面積 y=x(%d-x)=-x^2+%dx，是二次函數。" % (s, s, s))


def g03(rng, q):
    t = rng.choice([1, 2, 3])
    s0 = nz(rng, -6, 8)
    unit, sub, thing = rng.choice([("組", "每組", "人"), ("排", "每排", "個座位"),
                                    ("盒", "每盒", "顆糖"), ("層", "每層", "塊磚")])
    times = "" if t == 1 else "的 %d 倍" % t
    q.say("某場佈置共有 $x$ %s，%s的數量是%s數%s再%s $%d$ %s，總數為 $y$。"
          % (unit, sub, unit, times, "多" if s0 > 0 else "少", abs(s0), thing))
    q.expr("以 $x$ 表示 $y$：$y=$？", pstr(t, s0, 0))
    q.yn("$y$ 是否為 $x$ 的二次函數？", True)
    q.meta.update(t=t, s0=s0)
    q.sol.append("y=x(%dx%+d)=%s。" % (t, s0, pstr(t, s0, 0)))


def _graph_pos_common(rng, q, a, xs, title_tex, wrong_extra, forced=()):
    ask_y(q, a, 0, 0, xs)
    q.graph1(rng, "下列哪一個圖形是 %s 的圖形？" % T(title_tex), (a, 0, 0),
             pick_wrongs(rng, (a, F(0), F(0)), forced, wrong_extra), "候選圖形")


def g04(rng, q):
    a = F(rng.choice([1, 2, 3, 4, 5]))
    xs = rng.choice([[-2, -1, 0, 1, 2], [-4, -2, 0, 2, 4], [-3, -1, 0, 1, 3], [-3, -2, 0, 2, 3]])
    q.say("已知二次函數 %s。" % T(vtex(a, 0, 0)))
    extra = [(-a, F(0), F(0))] + [(b, F(0), F(0)) for b in other_a(rng, a, 3)]
    _graph_pos_common(rng, q, a, xs, vtex(a, 0, 0), extra)
    q.meta.update(a=a, h=F(0), k=F(0), xs=xs)


def g05(rng, q):
    a = rng.choice([F(1, 2), F(1, 3), F(2, 3), F(3, 2), F(1, 4), F(3, 4), F(5, 2)])
    xs = rng.choice([[-3, -2, -1, 0, 1, 2, 3], [-6, -4, -2, 0, 2, 4, 6]])
    q.say("已知二次函數 %s，請完成下列函數值並選出圖形。" % T(vtex(a, 0, 0)))
    extra = [(-a, F(0), F(0))] + [(b, F(0), F(0)) for b in other_a(rng, a, 3)]
    _graph_pos_common(rng, q, a, xs, vtex(a, 0, 0), extra)
    q.meta.update(a=a, h=F(0), k=F(0), xs=xs)


def g06(rng, q):
    a = F(rng.choice([-1, -2, -3, -4, -F(1, 2), -F(3, 2)]))
    xs = rng.choice([[-2, -1, 0, 1, 2], [-4, -2, 0, 2, 4], [-3, -1, 0, 1, 3]])
    q.say("已知二次函數 %s，圖形開口向下。" % T(vtex(a, 0, 0)))
    extra = [(-a, F(0), F(0))] + [(b, F(0), F(0)) for b in other_a(rng, a, 3)]
    _graph_pos_common(rng, q, a, xs, vtex(a, 0, 0), extra, forced=[(-a, F(0), F(0))])
    q.meta.update(a=a, h=F(0), k=F(0), xs=xs)


def g07(rng, q):
    a1 = F(rng.choice([-1, -2, -3, -4, -F(1, 2), -F(3, 2)]))
    a2 = rng.choice(other_a(rng, a1, 3))
    d1, d2 = rng.sample([1, 2, 3], 2)
    xs1 = [-2 * d1, -d1, 0, d1, 2 * d1]
    xs2 = [-2 * d2, -d2, 0, d2, 2 * d2]
    q.say("已知甲：%s，乙：%s。" % (T(vtex(a1, 0, 0)), T(vtex(a2, 0, 0))))
    q.say("先求甲的函數值：")
    ask_y(q, a1, 0, 0, xs1)
    q.say("再求乙的函數值：")
    ask_y(q, a2, 0, 0, xs2)
    a3 = rng.choice([b for b in other_a(rng, a1, 4) if abs(b) != abs(a2)])

    def two(x, y):
        return [(F(x), F(0), F(0), "甲"), (F(y), F(0), F(0), "乙")]
    cands = [two(a2, a1)]
    pool = [two(a1, -a2), two(-a1, a2), two(a1, a3)]
    cands.append(rng.choice(pool))
    q.graph(rng, "下列哪一個圖形同時正確畫出甲、乙兩個函數的圖形？", two(a1, a2), cands, "候選圖形")
    q.meta.update(a1=a1, a2=a2, xs1=xs1, xs2=xs2)


def g08(rng, q):
    pos = rng.sample(ABS_POOL, 3)
    neg = rng.sample(ABS_POOL, 3)
    items = [(x, ) + rshift(rng) for x in pos] + [(-x, ) + rshift(rng) for x in neg]
    rng.shuffle(items)
    names = ["甲", "乙", "丙", "丁", "戊", "己"]
    q.say("有六個二次函數：" + "；".join("%s：%s" % (names[i], T(vtex(*items[i]))) for i in range(6)) + "。")
    for i in range(6):
        q.abc("%s的圖形開口方向？" % names[i], "A" if items[i][0] > 0 else "B", DIR)
    gm = {}
    for tag, sign, word in (("pos", 1, "開口向上"), ("neg", -1, "開口向下")):
        idx = [i for i in range(6) if items[i][0] * sign > 0]
        idx.sort(key=lambda i: abs(items[i][0]))
        correct = tuple(names[i] for i in idx)
        gm[tag] = idx
        wrongs = rng.sample([p for p in itertools.permutations(correct) if p != correct], 2)
        opts, letter = choice3(rng, "→".join(correct), ["→".join(w) for w in wrongs])
        q.abc("%s的三個函數，圖形開口由寬到窄的排序為？" % word, letter, opts)
    q.meta.update(items=items, pos_order=gm["pos"], neg_order=gm["neg"])
    q.sol.append("開口方向看 a 的正負；|a| 愈小，開口愈寬。")


def _shape_graph(rng, q, a, h, k, xs, tex, forced, extra):
    ask_y(q, a, h, k, xs)
    q.graph1(rng, "下列哪一個圖形是 %s 的圖形？" % T(tex), (a, h, k),
             pick_wrongs(rng, (F(a), F(h), F(k)), forced, extra), "候選圖形")


def g09(rng, q):
    a = F(rng.choice([1, 2, 3, F(1, 2)]))
    k = F(nz(rng, -6, 6))
    xs = rng.choice([[-2, -1, 0, 1, 2], [-4, -2, 0, 2, 4]])
    q.say("已知二次函數 %s。" % T(vtex(a, 0, k)))
    b = other_a(rng, a, 1)[0]
    _shape_graph(rng, q, a, 0, k, xs, vtex(a, 0, k), [(a, F(0), -k)], [(-a, F(0), k), (b, F(0), k)])
    q.meta.update(a=a, h=F(0), k=k, xs=xs)


def g10(rng, q):
    a = F(rng.choice([1, 2, 3, F(1, 2), F(2, 3)]))
    k = F(nz(rng, -6, 6))
    xs = [-2, -1, 0, 1, 2]
    q.say("已知二次函數 %s。" % T(vtex(a, 0, k)))
    ask_y(q, a, 0, k, xs)
    q.num("此圖形的對稱軸為直線 $x=$？", 0)
    dir_part(q, a)
    vertex_parts(q, 0, k, "最低點")
    b = other_a(rng, a, 1)[0]
    pw = pick_wrongs(rng, (a, F(0), k), [(a, F(0), -k)], [(-a, F(0), k), (b, F(0), k)])
    q.graph1(rng, "下列哪一個圖形是 %s 的圖形？" % T(vtex(a, 0, k)), (a, 0, k), pw, "候選圖形")
    q.meta.update(a=a, h=F(0), k=k, xs=xs)


def g11(rng, q):
    a = F(rng.choice([-1, -2, -3, -F(1, 2), -F(3, 2)]))
    k = F(nz(rng, -6, 6))
    xs = rng.choice([[-2, -1, 0, 1, 2], [-4, -2, 0, 2, 4]])
    q.say("已知二次函數 %s。" % T(vtex(a, 0, k)))
    b = other_a(rng, a, 1)[0]
    _shape_graph(rng, q, a, 0, k, xs, vtex(a, 0, k), [(a, F(0), -k)], [(-a, F(0), k), (b, F(0), k)])
    q.meta.update(a=a, h=F(0), k=k, xs=xs)


def g12(rng, q):
    a = F(rng.choice([-1, -2, -3, -F(1, 2), -F(2, 3)]))
    k = F(nz(rng, -6, 6))
    xs = [-2, -1, 0, 1, 2]
    q.say("已知二次函數 %s。" % T(vtex(a, 0, k)))
    ask_y(q, a, 0, k, xs)
    q.num("此圖形的對稱軸為直線 $x=$？", 0)
    dir_part(q, a)
    vertex_parts(q, 0, k, "最高點")
    b = other_a(rng, a, 1)[0]
    pw = pick_wrongs(rng, (a, F(0), k), [(a, F(0), -k)], [(-a, F(0), k), (b, F(0), k)])
    q.graph1(rng, "下列哪一個圖形是 %s 的圖形？" % T(vtex(a, 0, k)), (a, 0, k), pw, "候選圖形")
    q.meta.update(a=a, h=F(0), k=k, xs=xs)


def g13(rng, q):
    a1 = F(rng.choice([1, 2, 3, F(1, 2)]))
    a2 = -rng.choice([v for v in (F(1), F(2), F(3), F(1, 2), F(3, 2)) if v != a1])
    m = rng.sample(range(1, 9), 4)
    cases = [(a1, F(0), F(m[0])), (a1, F(0), -F(m[1])), (a2, F(0), F(m[2])), (a2, F(0), -F(m[3]))]
    rng.shuffle(cases)
    for i, (a, h, k) in enumerate(cases):
        q.say("情形%s：將 %s 的圖形向%s平移 $%s$ 單位，所得圖形有%s。"
              % ("一二三四"[i], T(vtex(a, 0, 0)), "上" if k > 0 else "下", ftex(abs(k)),
                 "最低點（頂點）" if a > 0 else "最高點（頂點）"))
        q.expr("所得函數的關係式 $y=$？", pstr(a, 0, k))
        q.num("頂點的 $x$ 坐標", 0)
        q.num("頂點的 $y$ 坐標", k)
    q.meta["cases"] = cases


def g14(rng, q):
    a = F(rng.choice([1, 2, 3, F(1, 2)]))
    h = F(nz(rng, -5, 5))
    xs = [h + d for d in (-2, -1, 0, 1, 2)]
    q.say("已知二次函數 %s。" % T(vtex(a, h, 0)))
    b = other_a(rng, a, 1)[0]
    _shape_graph(rng, q, a, h, 0, xs, vtex(a, h, 0), [(a, -h, F(0))], [(-a, h, F(0)), (b, h, F(0))])
    q.meta.update(a=a, h=h, k=F(0), xs=xs)


def g15(rng, q):
    a = F(rng.choice([1, 2, 3, F(1, 2), F(2, 3)]))
    h = F(nz(rng, -5, 5))
    xs = [h + d for d in (-2, -1, 0, 1, 2)]
    q.say("已知二次函數 %s。" % T(vtex(a, h, 0)))
    ask_y(q, a, h, 0, xs)
    q.num("此圖形的對稱軸為直線 $x=$？", h)
    dir_part(q, a)
    vertex_parts(q, h, 0, "最低點")
    b = other_a(rng, a, 1)[0]
    pw = pick_wrongs(rng, (a, h, F(0)), [(a, -h, F(0))], [(-a, h, F(0)), (b, h, F(0))])
    q.graph1(rng, "下列哪一個圖形是 %s 的圖形？" % T(vtex(a, h, 0)), (a, h, 0), pw, "候選圖形")
    q.meta.update(a=a, h=h, k=F(0), xs=xs)


def g16(rng, q):
    a = F(rng.choice([-1, -2, -3, -F(1, 2), -F(3, 2)]))
    h = F(nz(rng, -5, 5))
    xs = [h + d for d in (-2, -1, 0, 1, 2)]
    q.say("已知二次函數 %s。" % T(vtex(a, h, 0)))
    b = other_a(rng, a, 1)[0]
    _shape_graph(rng, q, a, h, 0, xs, vtex(a, h, 0), [(a, -h, F(0))], [(-a, h, F(0)), (b, h, F(0))])
    q.meta.update(a=a, h=h, k=F(0), xs=xs)


def g17(rng, q):
    a = F(rng.choice([-1, -2, -3, -F(1, 2), -F(2, 3)]))
    h = F(nz(rng, -5, 5))
    xs = [h + d for d in (-2, -1, 0, 1, 2)]
    q.say("已知二次函數 %s。" % T(vtex(a, h, 0)))
    ask_y(q, a, h, 0, xs)
    q.num("此圖形的對稱軸為直線 $x=$？", h)
    dir_part(q, a)
    vertex_parts(q, h, 0, "最高點")
    b = other_a(rng, a, 1)[0]
    pw = pick_wrongs(rng, (a, h, F(0)), [(a, -h, F(0))], [(-a, h, F(0)), (b, h, F(0))])
    q.graph1(rng, "下列哪一個圖形是 %s 的圖形？" % T(vtex(a, h, 0)), (a, h, 0), pw, "候選圖形")
    q.meta.update(a=a, h=h, k=F(0), xs=xs)


def g18(rng, q):
    a1 = F(rng.choice([1, 2, 3, F(1, 2)]))
    a2 = -rng.choice([v for v in (F(1), F(2), F(3), F(1, 2), F(3, 2)) if v != a1])
    m = rng.sample(range(1, 8), 4)
    cases = [(a1, -F(m[0]), F(0)), (a1, F(m[1]), F(0)), (a2, -F(m[2]), F(0)), (a2, F(m[3]), F(0))]
    rng.shuffle(cases)
    for i, (a, h, k) in enumerate(cases):
        q.say("情形%s：將 %s 的圖形向%s平移 $%s$ 單位。"
              % ("一二三四"[i], T(vtex(a, 0, 0)), "右" if h > 0 else "左", ftex(abs(h))))
        q.expr("所得函數的關係式 $y=$？", vexp(a, h, 0))
        q.num("頂點的 $x$ 坐標", h)
        q.num("頂點的 $y$ 坐標", 0)
    q.meta["cases"] = cases


def g19(rng, q):
    a = F(rng.choice([1, 2, 3, -1, -2, -3, F(1, 2), -F(1, 2)]))
    h, k = F(nz(rng, -4, 4)), F(nz(rng, -5, 5))
    xs = [h + d for d in (-2, -1, 0, 1, 2)]
    q.say("已知二次函數 %s。" % T(vtex(a, h, k)))
    cands = [(a, -h, k), (a, h, -k), (-a, h, k), (a, -h, -k)]
    _shape_graph(rng, q, a, h, k, xs, vtex(a, h, k), [], cands)
    q.meta.update(a=a, h=h, k=k, xs=xs)


def g20(rng, q):
    a = F(rng.choice([1, 2, 3, -1, -2, -3, F(1, 2), -F(2, 3), F(3, 2)]))
    h, k = F(nz(rng, -6, 6)), F(nz(rng, -6, 6))
    q.say("函數甲：%s，函數乙：%s。" % (T(vtex(a, 0, 0)), T(vtex(a, h, k))))
    q.say("乙的圖形可由甲的圖形平移得到。規定向右、向上為正，向左、向下為負。")
    q.num("水平方向平移量（單位）", h)
    q.num("鉛直方向平移量（單位）", k)
    q.meta.update(a=a, h=h, k=k)


def g21(rng, q):
    a1 = F(rng.choice([-1, -2, -3, -F(1, 2), -F(3, 2)]))
    a2 = F(rng.choice([1, 2, 3, 4, F(1, 2), F(2, 3)]))
    h1 = nz(rng, -6, 6)
    h2 = -rng.choice([v for v in range(1, 7)]) if h1 > 0 else rng.randint(1, 6)
    k1 = nz(rng, -6, 6)
    k2 = -rng.randint(1, 6) if k1 > 0 else rng.randint(1, 6)
    f1, f2 = (a1, F(h1), F(k1)), (a2, F(h2), F(k2))
    q.say("函數甲：%s，函數乙：%s。" % (T(vtex(*f1)), T(vtex(*f2))))
    vertex_parts(q, f1[1], f1[2], "甲的頂點")
    vertex_parts(q, f2[1], f2[2], "乙的頂點")
    q.meta.update(f1=f1, f2=f2)


def _count_func(rng, c, apool, kpool, hpool):
    a = F(rng.choice(apool)) * rng.choice([1, -1])
    h = F(rng.choice(hpool))
    m = F(rng.choice(kpool))
    s = 1 if a > 0 else -1
    if c == 2:
        k = -s * m
    elif c == 0:
        k = s * m
    else:
        k = F(0)
    return (a, h, k)


def g22(rng, q):
    counts = [0, 1, 2]
    rng.shuffle(counts)
    fs = [_count_func(rng, c, [1, 2, 3, F(1, 2)], [1, 2, 3, 4, 5], list(range(-5, 6))) for c in counts]
    q.say("下列三個函數的圖形與 $x$ 軸的交點個數各是多少？")
    names = ["甲", "乙", "丙"]
    for n, f in zip(names, fs):
        q.num("%s：%s 的圖形與 $x$ 軸有幾個交點？" % (n, T(vtex(*f))), counts[names.index(n)])
    q.meta.update(funcs=fs, counts=counts)


def g23(rng, q):
    counts = [0, 1, 2]
    rng.shuffle(counts)
    fs = []
    for c in counts:
        if c == 1:
            a = F(rng.choice([1, 2, 3, F(1, 2), F(2, 3)])) * rng.choice([1, -1])
            fs.append((a, F(rng.choice([F(1, 2), F(3, 2), F(5, 2), F(-1, 2), F(-3, 2), F(-5, 2), F(1, 3)])), F(0)))
        else:
            fs.append(_count_func(rng, c, [1, 2, 3, F(1, 2), F(3, 4)],
                                  [F(1, 2), F(3, 2), F(5, 2), F(1, 3), F(2, 3), F(7, 2), F(4, 3)],
                                  list(range(-4, 5))))
    q.say("下列三個函數的圖形與 $x$ 軸的交點個數各是多少？")
    for n, f, c in zip(["甲", "乙", "丙"], fs, counts):
        q.num("%s：%s 的圖形與 $x$ 軸有幾個交點？" % (n, T(vtex(*f))), c)
    q.meta.update(funcs=fs, counts=counts)


def _two_ext(rng, q, f_list):
    for n, f in zip(["甲", "乙"], f_list):
        q.say("函數%s：%s。" % (n, T(vtex(*f))))
        q.num("%s取得極值時的 $x$ 值（頂點 $x$ 坐標）" % n, f[1])
        q.num("%s的極值（頂點 $y$ 坐標）" % n, f[2])
        q.abc("%s有最大值或最小值？" % n, "A" if f[0] < 0 else "B", EXT)
    q.meta["cases"] = f_list


def g24(rng, q):
    a1 = F(rng.choice([1, 2, 3]))
    a2 = -F(rng.choice([1, 2, 3]))
    fl = [(a1, F(nz(rng, -6, 6)), F(rng.randint(-6, 6))), (a2, F(nz(rng, -6, 6)), F(rng.randint(-6, 6)))]
    rng.shuffle(fl)
    _two_ext(rng, q, fl)


def g25(rng, q):
    r = F(rng.choice([F(1, 2), F(1, 3), F(2, 3), F(3, 2), F(3, 4)]))
    i = rng.choice([1, 2, 3])
    if rng.random() < 0.5:
        a1, a2 = r, -F(i)
    else:
        a1, a2 = F(i), -r
    fl = [(a1, F(nz(rng, -6, 6)), F(rng.randint(-6, 6))), (a2, F(nz(rng, -6, 6)), F(rng.randint(-6, 6)))]
    rng.shuffle(fl)
    _two_ext(rng, q, fl)


def g26(rng, q):
    a = F(rng.choice([1, 2, 3, -1, -2, -3]))
    h, k = nz(rng, -4, 4), rng.randint(-5, 5)
    c = a * h * h + k
    q.say("二次函數的圖形頂點為 %s，且通過點 %s。" % (T(pt(h, k)), T(pt(0, c))))
    q.expr("此函數的關係式 $y=$？", vexp(a, h, k))
    q.meta.update(a=a, h=F(h), k=F(k), c=c)


def g27(rng, q):
    k = rng.randint(-6, 6)
    p = nz(rng, -4, 4)
    qy = k + nz(rng, -9, 9)
    a = F(qy - k, p * p)
    q.say("二次函數的圖形頂點在 $y$ 軸上，坐標為 %s，且通過點 %s。" % (T(pt(0, k)), T(pt(p, qy))))
    q.expr("此函數的關係式 $y=$？", pstr(a, 0, k))
    q.meta.update(k=F(k), p=F(p), qy=F(qy))


def g28(rng, q):
    a = F(rng.choice([1, 2, 3, F(1, 2)]))
    h = F(nz(rng, 1, 6))
    p = h + nz(rng, -3, 3)
    qy = a * (p - h) ** 2 + nz(rng, -5, 5)
    k = qy - a * (p - h) ** 2
    q.say("二次函數的圖形是由 %s 的圖形平移得到，其對稱軸為直線 $x=%s$，且通過點 %s。"
          % (T(vtex(a, 0, 0)), ftex(h), T(pt(p, qy))))
    q.num("頂點的 $x$ 坐標", h)
    q.num("頂點的 $y$ 坐標", k)
    q.meta.update(a=a, h=h, p=p, qy=qy)


def g29(rng, q):
    a = F(rng.choice([-1, -2, -3, -F(1, 2), -F(2, 3), 2, F(3, 2)]))
    h = F(nz(rng, -6, -1))
    p = h + nz(rng, -3, 3)
    qy = F(rng.randint(-8, 8))
    k = qy - a * (p - h) ** 2
    q.say("一個二次函數的圖形與 %s 的圖形形狀相同、開口方向也相同，對稱軸為 $x=%s$，並通過點 %s。"
          % (T(vtex(a, 0, 0)), ftex(h), T(pt(p, qy))))
    q.num("頂點的 $x$ 坐標", h)
    q.num("頂點的 $y$ 坐標", k)
    q.meta.update(a=a, h=h, p=F(p), qy=qy)


def g30(rng, q):
    A = rng.randint(1, 3)
    cancel = rng.random() < 0.5
    B = A if cancel else rng.choice([v for v in (1, 2, 3, 4) if v != A])
    p, s, r = nz(rng, -4, 4), nz(rng, -4, 4), nz(rng, -4, 4)
    tex = "y=%s(x%s)^2-%s(x%s)(x%s)" % (coef(F(A)), sadd(p), coef(F(B)), sadd(s), sadd(r))
    q.say("化簡下列函數，判斷敘述是否正確。")
    q.yn("函數 %s 是 $x$ 的二次函數。" % T(tex), A != B)
    q.meta.update(A=A, B=B, p=p, s=s, r=r)
    q.sol.append("展開後 x^2 的係數為 %d-%d=%d。" % (A, B, A - B))


def g31(rng, q):
    a = F(rng.choice([1, 2, 3, 4, 5, F(1, 2), F(3, 2)])) * rng.choice([1, -1])
    b, c = nz(rng, -6, 6), nz(rng, -6, 6)
    terms = [(a, "x^2"), (F(b), "x"), (F(c), "")]
    rng.shuffle(terms)
    truth = rng.random() < 0.5
    up = (a > 0) == truth
    q.yn("二次函數 %s 的圖形%s。" % (T("y=" + gtex(terms)), "開口向上" if up else "開口向下"), truth)
    q.meta.update(a=a, b=F(b), c=F(c), claim_up=up)


def g32(rng, q):
    x1, x2 = rng.sample(ABS_POOL, 2)
    a1, a2 = x1 * rng.choice([1, -1]), x2 * rng.choice([1, -1])
    f1, f2 = (a1,) + rshift(rng), (a2,) + rshift(rng)
    truth = rng.random() < 0.5
    wider = abs(a1) < abs(a2)
    big = (wider == truth)
    q.say("函數甲：%s，函數乙：%s。" % (T(vtex(*f1)), T(vtex(*f2))))
    q.yn("甲的圖形開口比乙的圖形開口%s。" % ("大" if big else "小"), truth)
    q.meta.update(f1=f1, f2=f2, claim_big=big)


def g33(rng, q):
    a = F(rng.choice([1, 2, 3, -1, -2, -3, F(1, 2), -F(1, 2)]))
    k = F(nz(rng, -6, 6))
    tt = "max" if a < 0 else "min"
    claim = (tt, F(0), k)
    truth = rng.random() < 0.5
    if not truth:
        w = rng.choice(["type", "value", "x"])
        if w == "type":
            claim = ("min" if tt == "max" else "max", F(0), k)
        elif w == "value":
            claim = (tt, F(0), -k)
        else:
            claim = (tt, k, k)
    q.yn("函數 %s 在 $x=%s$ 時有%s值 $%s$。" % (T(vtex(a, 0, k)), ftex(claim[1]),
                                              "最大" if claim[0] == "max" else "最小", ftex(claim[2])), truth)
    q.meta.update(a=a, k=k, claim=claim)


def g34(rng, q):
    a = F(rng.choice([1, 2, 3, -1, -2, -3, F(1, 2), -F(2, 3)]))
    k = F(nz(rng, -7, 7))
    td = "上" if k > 0 else "下"
    cdir, cd = td, abs(k)
    truth = rng.random() < 0.5
    if not truth:
        if rng.random() < 0.5:
            cdir = "下" if td == "上" else "上"
        else:
            cd = abs(k) + rng.choice([1, 2])
    q.yn("將 %s 的圖形向%s平移 $%s$ 單位，可得 %s 的圖形。"
         % (T(vtex(a, 0, 0)), cdir, ftex(cd), T(vtex(a, 0, k))), truth)
    q.meta.update(a=a, k=k, cdir=cdir, cd=cd)


def g35(rng, q):
    a = F(rng.choice([1, 2, 3, -1, -2, -3, F(1, 2), -F(1, 2)]))
    h, k = F(nz(rng, -5, 5)), F(nz(rng, -6, 6))
    tt = "max" if a < 0 else "min"
    claim = (tt, h, k)
    truth = rng.random() < 0.5
    if not truth:
        w = rng.choice(["type", "value", "x"])
        if w == "type":
            claim = ("min" if tt == "max" else "max", h, k)
        elif w == "value":
            claim = (tt, h, -k)
        else:
            claim = (tt, -h, k)
    q.yn("函數 %s 在 $x=%s$ 時有%s值 $%s$。" % (T(vtex(a, h, k)), ftex(claim[1]),
                                              "最大" if claim[0] == "max" else "最小", ftex(claim[2])), truth)
    q.meta.update(a=a, h=h, k=k, claim=claim)


def g36(rng, q):
    c = rng.choice([0, 1, 2])
    a, h, k = _count_func(rng, c, [1, 2, 3, F(1, 2), F(2, 3)], [1, 2, 3, 4, F(1, 2), F(3, 2)], list(range(-5, 6)))
    truth = rng.random() < 0.5
    n = c if truth else rng.choice([v for v in (0, 1, 2) if v != c])
    q.yn("函數 %s 的圖形與 $x$ 軸恰有 $%d$ 個交點。" % (T(vtex(a, h, k)), n), truth)
    q.meta.update(a=a, h=h, k=k, n=n)


def _group(rng, q, a, h, k, tag, xs):
    q.say("【%s】函數 %s。" % (tag, T(vtex(a, h, k))))
    ask_y(q, a, h, k, xs)
    dir_part(q, a)
    q.num("頂點的 $x$ 坐標", h)
    q.num("頂點的 $y$ 坐標", k)
    q.num("對稱軸為直線 $x=$？", h)


def g37(rng, q):
    a1 = F(rng.choice([1, 2, 3, F(1, 2)]))
    k1 = F(nz(rng, -6, 6))
    g1 = (a1, F(0), k1)
    _group(rng, q, a1, 0, k1, "第一題", [-2, -1, 0, 1, 2])
    b = other_a(rng, a1, 1)[0]
    pw = pick_wrongs(rng, g1, [(a1, F(0), -k1)], [(-a1, F(0), k1), (b, F(0), k1)])
    q.graph1(rng, "第一題：下列哪一個圖形是 %s 的圖形？" % T(vtex(*g1)), g1, pw, "第一題候選圖形")
    a2 = F(rng.choice([-1, -2, -3, -F(1, 2), -F(3, 2)]))
    h2, k2 = F(nz(rng, -4, 4)), F(nz(rng, -5, 5))
    g2 = (a2, h2, k2)
    _group(rng, q, a2, h2, k2, "第二題", [h2 + d for d in (-2, -1, 0, 1, 2)])
    pw2 = pick_wrongs(rng, g2, [], [(a2, -h2, k2), (a2, h2, -k2), (-a2, h2, k2), (a2, -h2, -k2)])
    q.graph1(rng, "第二題：下列哪一個圖形是 %s 的圖形？" % T(vtex(*g2)), g2, pw2, "第二題候選圖形")
    q.meta.update(g1=g1, g2=g2)


def g38(rng, q):
    a = F(rng.choice([1, 2, 3, -1, -2, -3, F(1, 2), -F(1, 2)]))
    k1 = F(nz(rng, -6, 6))
    k2 = F(rng.choice([v for v in range(-6, 7) if v not in (0, k1)]))
    h = F(nz(rng, -6, 6))
    q.say("將函數 %s 的圖形平移後，得到函數 %s 的圖形。規定向右、向上為正，向左、向下為負。"
          % (T(vtex(a, 0, k1)), T(vtex(a, h, k2))))
    q.num("水平方向平移量（單位）", h)
    q.num("鉛直方向平移量（單位）", k2 - k1)
    q.meta.update(a=a, k1=k1, h=h, k2=k2)


def g39(rng, q):
    fs = [(F(rng.choice([1, 2, 3, -1, -2, -3])), F(0), F(nz(rng, -7, 7))),
          (F(rng.choice([1, 2, 3, -1, -2, -3])), F(nz(rng, -7, 7)), F(0)),
          (F(rng.choice([1, 2, 3, -1, -2, -3])), F(nz(rng, -6, 6)), F(nz(rng, -6, 6))),
          (F(rng.choice([F(1, 2), F(1, 3), F(2, 3), F(3, 2), -F(1, 2), -F(1, 3), -F(3, 2)])),
           F(nz(rng, -6, 6)), F(nz(rng, -6, 6)))]
    rng.shuffle(fs)
    for f in fs:
        q.num("%s 的頂點 $x$ 坐標" % T(vtex(*f)), f[1])
        q.num("%s 的頂點 $y$ 坐標" % T(vtex(*f)), f[2])
    q.meta["funcs"] = fs


def g40(rng, q):
    c = rng.choice([0, 1, 2])
    a, h, k = _count_func(rng, c, [1, 2, 3, 4, F(1, 2), F(1, 3)], [1, 2, 3, 4, 5, F(1, 2)], list(range(-6, 7)))
    q.say("函數 %s。" % T(vtex(a, h, k)))
    q.num("此函數的圖形與 $x$ 軸有幾個交點？", c)
    q.meta.update(a=a, h=h, k=k)


def g41(rng, q):
    a3 = F(rng.choice([F(1, 2), F(1, 3), F(2, 3), F(3, 2)])) * rng.choice([1, -1])
    al = [F(rng.choice([1, 2, 3])), -F(rng.choice([1, 2, 3])), a3]
    rng.shuffle(al)
    types = ["v", "h", "hv"]
    rng.shuffle(types)
    fs = []
    for a, t in zip(al, types):
        h = F(nz(rng, -5, 5)) if t in ("h", "hv") else F(0)
        k = F(nz(rng, -6, 6)) if t in ("v", "hv") else F(0)
        fs.append((a, h, k))
    for n, f in zip(["甲", "乙", "丙"], fs):
        q.say("函數%s：%s。" % (n, T(vtex(*f))))
        q.num("%s取得極值時的 $x$ 值" % n, f[1])
        q.abc("%s有最大值或最小值？" % n, "A" if f[0] < 0 else "B", EXT)
        q.num("%s的極值" % n, f[2])
    q.meta["funcs"] = fs


def g42(rng, q):
    a = F(rng.choice([1, 2, 3, -1, -2, -3, F(1, 2), -F(1, 2), F(2, 3)]))
    h, k = nz(rng, -4, 4), nz(rng, -5, 5)
    p = h + nz(rng, -3, 3)
    qy = a * (p - h) ** 2 + k
    q.say("已知二次函數 %s（$a\\neq 0$）的圖形頂點為 %s，且通過點 %s。"
          % (T("y=a(x" + sadd(-h) + ")^2+k"), T(pt(h, k)), T(pt(p, qy))))
    q.num("$a$ 的值", a)
    q.num("$k$ 的值", k)
    q.meta.update(a=a, h=F(h), k=F(k), p=F(p), qy=qy)


def g43(rng, q):
    a = F(rng.choice([1, 2, 3, -1, -2, -3, F(1, 2), -F(1, 2), F(2, 3)]))
    d = nz(rng, -5, 5)
    h = F(d)
    t = d + nz(rng, -3, 3)
    q.say("將 %s 的圖形向%s平移 $%d$ 單位，得到新函數的圖形。" % (T(vtex(a, 0, 0)), "右" if d > 0 else "左", abs(d)))
    q.num("新函數的圖形上，$x=%d$ 時的 $y$ 值？" % t, a * (t - h) ** 2)
    q.meta.update(a=a, h=h, t=F(t))


def g44(rng, q):
    a = F(rng.choice([1, 2, -1, -2, F(1, 2), -F(1, 2)]))
    h = F(rng.randint(-3, 3))
    k1 = F(nz(rng, -4, 4))
    k2 = F(rng.choice([v for v in range(-4, 5) if v != k1 and abs(v - k1) >= 2]))
    f1, f2 = (a, h, k1), (a, h, k2)
    q.say("甲：%s，乙：%s。下圖為兩個函數的圖形（藍色實線為甲，紅色虛線為乙）。" % (T(vtex(*f1)), T(vtex(*f2))))
    q.figs.append({"title": "甲、乙兩函數圖形", "svg": svg_panels([[(a, h, k1, "甲"), (a, h, k2, "乙")]], labels=False)})
    q.meta["graphs"].append({"options": [[(a, h, k1, "甲"), (a, h, k2, "乙")]], "answer": None, "fig": 0})
    t1 = rng.random() < 0.5
    c1 = "甲、乙兩圖形的開口大小相同" if t1 else rng.choice(["甲的圖形開口比乙的圖形大", "乙的圖形開口比甲的圖形大"])
    q.yn("敘述一：%s。" % c1, t1)
    d = k2 - k1
    td = "上" if d > 0 else "下"
    cdir, cd = td, abs(d)
    t2 = rng.random() < 0.5
    if not t2:
        if rng.random() < 0.5:
            cdir = "下" if td == "上" else "上"
        else:
            cd = abs(d) + rng.choice([1, 2])
    q.yn("敘述二：乙的圖形可由甲的圖形向%s平移 $%s$ 單位得到。" % (cdir, ftex(cd)), t2)
    o1, l1 = choice3(rng, "兩函數的 $|a|$ 相同", ["甲的 $|a|$ 比乙的 $|a|$ 大", "甲的 $|a|$ 比乙的 $|a|$ 小"])
    q.abc("針對敘述一，哪一個是正確的判斷依據？", l1, o1)
    hi = "乙的頂點比甲的頂點高 %s 單位" % ftex(abs(d))
    lo = "乙的頂點比甲的頂點低 %s 單位" % ftex(abs(d))
    same = "乙的頂點與甲的頂點等高"
    cor, wr = (hi, [lo, same]) if d > 0 else (lo, [hi, same])
    o2, l2 = choice3(rng, cor, wr)
    q.abc("針對敘述二，哪一個是正確的事實？", l2, o2)
    q.meta.update(a=a, h=h, k1=k1, k2=k2, t1=t1, t2=t2, cdir=cdir, cd=cd)


_GEN = {i + 1: f for i, f in enumerate([
    g01, g02, g03, g04, g05, g06, g07, g08, g09, g10, g11, g12, g13, g14, g15, g16, g17, g18,
    g19, g20, g21, g22, g23, g24, g25, g26, g27, g28, g29, g30, g31, g32, g33, g34, g35, g36,
    g37, g38, g39, g40, g41, g42, g43, g44])}


# ---------------------------------------------------------------- public API


def _make(order, seed):
    op = _raw_operations[order - 1]["operation"]
    rng = random.Random("%s#%d" % (op, int(seed)))
    q = Q()
    _GEN[order](rng, q)
    return q


def _raw_build(*, seed, domain_operation, constraints=None):
    if domain_operation not in _BY_NAME:
        raise ValueError("unknown operation: %r" % (domain_operation,))
    info = _BY_NAME[domain_operation]
    q = _make(info["order"], seed)
    return {"domain_operation": domain_operation, "answer": q.answer(),
            "givens": {"seed": int(seed), "source_anchor_id": info["source_anchor_id"]}}


def _raw_validate(built):
    try:
        if not isinstance(built, dict):
            return False
        op = built["domain_operation"]
        giv = built["givens"]
        if op not in _BY_NAME or not isinstance(giv, dict):
            return False
        if isinstance(giv["seed"], bool) or not isinstance(giv["seed"], int):
            return False
        return _raw_build(seed=giv["seed"], domain_operation=op) == built
    except Exception:
        return False


def _contract_part(p):
    base = {"key": p["key"], "label": p["label"]}
    m = p["mode"]
    if m == "number":
        base.update(checker="rational_checker", checker_key="rational_checker",
                    equivalence_type="numeric_equivalence")
    elif m == "expression":
        base.update(checker="symbolic_expression_checker", checker_key="symbolic_expression_checker",
                    equivalence_type="mathematical_equivalence")
    else:
        base.update(checker="text_short_checker", checker_key="text_short_checker",
                    equivalence_type="normalized_string", input_type="select", choices=list(p["choices"]))
    return base


def _raw_adapt(built):
    if not _raw_validate(built):
        raise ValueError("invalid or tampered build")
    op = built["domain_operation"]
    info = _BY_NAME[op]
    q = _make(info["order"], built["givens"]["seed"])
    text = "\n".join(q.lines)
    ans = q.answer()
    sol = list(q.sol) + ["答案：" + "；".join("%s=%s" % (k, v) for k, v in ans.items())]
    payload = {
        "question_text": text,
        "question": text,
        "correct_answer": dict(ans),
        "answer": dict(ans),
        "answer_type": "multi_part",
        "presentation_mode": "multiple_inputs",
        "component_id": info["source_anchor_id"],
        "problem_type_id": op,
        "domain_key": _raw_domain_key,
        "source_kind": info["source_kind"],
        "stage": info["stage"],
        "skill_id": info["skill_id"],
        "assessment_position": info["assessment_position"],
        "variation_available": True,
        "handwriting_allowed": True,
        "answer_contract": {"answer_type": "multi_part", "checker": "multi_part_answer_checker",
                            "parts": [_contract_part(p) for p in q.parts]},
        "reference_solution": sol,
    }
    if q.figs:
        figs = []
        for i, f in enumerate(q.figs):
            figs.append({"id": "fig_%d" % (i + 1), "title": f["title"], "mime_type": "image/svg+xml",
                         "image_base64": _uri(f["svg"]), "alt": f["title"]})
        payload["figures"] = figs
        payload["visual"] = {"type": "svg", "image_base64": figs[0]["image_base64"], "alt": figs[0]["alt"]}
    return payload


def _raw_generate(order, seed):
    if isinstance(order, str):
        info = _BY_NAME[order]
    else:
        info = _raw_operations[int(order) - 1]
    return _raw_adapt(_raw_build(seed=seed, domain_operation=info["operation"]))


# Exact abstract contract metadata
DOMAIN_KEY='junior_high.kangxuan_3down_11_quadratic_functions'
SCOPE=('junior_high', '數學3下', '1 二次函數', '1-1 二次函數的圖形與最大值、最小值')
FORMAL={'junior_kx_3down_11_src01': {'order': 1, 'operation': 'junior_kx_3down_11_src01', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_in_class_practice_001_001', 'skill_id': 'jh_數學3下_MeaningOfQuadraticFunction', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no', 'yes_no', 'yes_no', 'yes_no']}, 'junior_kx_3down_11_src02': {'order': 2, 'operation': 'junior_kx_3down_11_src02', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_example_001_002', 'skill_id': 'jh_數學3下_MeaningOfQuadraticFunction', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['expression', 'yes_no']}, 'junior_kx_3down_11_src03': {'order': 3, 'operation': 'junior_kx_3down_11_src03', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_in_class_practice_002_003', 'skill_id': 'jh_數學3下_MeaningOfQuadraticFunction', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['expression', 'yes_no']}, 'junior_kx_3down_11_src04': {'order': 4, 'operation': 'junior_kx_3down_11_src04', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_example_002_004', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAX2K', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number', 'number', 'number', 'A_B_C']}, 'junior_kx_3down_11_src05': {'order': 5, 'operation': 'junior_kx_3down_11_src05', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_in_class_practice_003_005', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAX2K', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number', 'number', 'number', 'number', 'number', 'A_B_C']}, 'junior_kx_3down_11_src06': {'order': 6, 'operation': 'junior_kx_3down_11_src06', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_example_003_006', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAX2K', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number', 'number', 'number', 'A_B_C']}, 'junior_kx_3down_11_src07': {'order': 7, 'operation': 'junior_kx_3down_11_src07', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_in_class_practice_004_007', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAX2K', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number', 'number', 'number', 'number', 'number', 'number', 'number', 'number', 'A_B_C']}, 'junior_kx_3down_11_src08': {'order': 8, 'operation': 'junior_kx_3down_11_src08', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_in_class_practice_005_008', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAX2K', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['A_B_C', 'A_B_C', 'A_B_C', 'A_B_C', 'A_B_C', 'A_B_C', 'A_B_C', 'A_B_C']}, 'junior_kx_3down_11_src09': {'order': 9, 'operation': 'junior_kx_3down_11_src09', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_example_004_009', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAX2K', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number', 'number', 'number', 'A_B_C']}, 'junior_kx_3down_11_src10': {'order': 10, 'operation': 'junior_kx_3down_11_src10', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_in_class_practice_006_010', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAX2K', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number', 'number', 'number', 'number', 'A_B_C', 'number', 'number', 'A_B_C']}, 'junior_kx_3down_11_src11': {'order': 11, 'operation': 'junior_kx_3down_11_src11', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_example_005_011', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAX2K', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number', 'number', 'number', 'A_B_C']}, 'junior_kx_3down_11_src12': {'order': 12, 'operation': 'junior_kx_3down_11_src12', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_in_class_practice_007_012', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAX2K', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number', 'number', 'number', 'number', 'A_B_C', 'number', 'number', 'A_B_C']}, 'junior_kx_3down_11_src13': {'order': 13, 'operation': 'junior_kx_3down_11_src13', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_in_class_practice_008_013', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAX2K', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['expression', 'number', 'number', 'expression', 'number', 'number', 'expression', 'number', 'number', 'expression', 'number', 'number']}, 'junior_kx_3down_11_src14': {'order': 14, 'operation': 'junior_kx_3down_11_src14', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_example_006_014', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAXH2K', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number', 'number', 'number', 'A_B_C']}, 'junior_kx_3down_11_src15': {'order': 15, 'operation': 'junior_kx_3down_11_src15', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_in_class_practice_009_015', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAXH2K', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number', 'number', 'number', 'number', 'A_B_C', 'number', 'number', 'A_B_C']}, 'junior_kx_3down_11_src16': {'order': 16, 'operation': 'junior_kx_3down_11_src16', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_example_007_016', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAXH2K', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number', 'number', 'number', 'A_B_C']}, 'junior_kx_3down_11_src17': {'order': 17, 'operation': 'junior_kx_3down_11_src17', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_in_class_practice_010_017', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAXH2K', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number', 'number', 'number', 'number', 'A_B_C', 'number', 'number', 'A_B_C']}, 'junior_kx_3down_11_src18': {'order': 18, 'operation': 'junior_kx_3down_11_src18', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_in_class_practice_011_018', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAXH2K', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['expression', 'number', 'number', 'expression', 'number', 'number', 'expression', 'number', 'number', 'expression', 'number', 'number']}, 'junior_kx_3down_11_src19': {'order': 19, 'operation': 'junior_kx_3down_11_src19', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_example_008_019', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAXH2K', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number', 'number', 'number', 'A_B_C']}, 'junior_kx_3down_11_src20': {'order': 20, 'operation': 'junior_kx_3down_11_src20', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_in_class_practice_012_020', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAXH2K', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number']}, 'junior_kx_3down_11_src21': {'order': 21, 'operation': 'junior_kx_3down_11_src21', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_in_class_practice_013_021', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAXH2K', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number', 'number']}, 'junior_kx_3down_11_src22': {'order': 22, 'operation': 'junior_kx_3down_11_src22', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_example_009_022', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAXH2K', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number']}, 'junior_kx_3down_11_src23': {'order': 23, 'operation': 'junior_kx_3down_11_src23', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_in_class_practice_014_023', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAXH2K', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number']}, 'junior_kx_3down_11_src24': {'order': 24, 'operation': 'junior_kx_3down_11_src24', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_example_010_024', 'skill_id': 'jh_數學3下_MaximumAndMinimumOfQuadraticFunction', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'A_B_C', 'number', 'number', 'A_B_C']}, 'junior_kx_3down_11_src25': {'order': 25, 'operation': 'junior_kx_3down_11_src25', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_in_class_practice_015_025', 'skill_id': 'jh_數學3下_MaximumAndMinimumOfQuadraticFunction', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'A_B_C', 'number', 'number', 'A_B_C']}, 'junior_kx_3down_11_src26': {'order': 26, 'operation': 'junior_kx_3down_11_src26', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_example_011_026', 'skill_id': 'jh_數學3下_MaximumAndMinimumOfQuadraticFunction', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['expression']}, 'junior_kx_3down_11_src27': {'order': 27, 'operation': 'junior_kx_3down_11_src27', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_in_class_practice_016_027', 'skill_id': 'jh_數學3下_MaximumAndMinimumOfQuadraticFunction', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['expression']}, 'junior_kx_3down_11_src28': {'order': 28, 'operation': 'junior_kx_3down_11_src28', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_example_012_028', 'skill_id': 'jh_數學3下_MaximumAndMinimumOfQuadraticFunction', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number']}, 'junior_kx_3down_11_src29': {'order': 29, 'operation': 'junior_kx_3down_11_src29', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_in_class_practice_017_029', 'skill_id': 'jh_數學3下_MaximumAndMinimumOfQuadraticFunction', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number']}, 'junior_kx_3down_11_src30': {'order': 30, 'operation': 'junior_kx_3down_11_src30', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_in_class_practice_018_030', 'skill_id': 'jh_數學3下_MeaningOfQuadraticFunction', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, 'junior_kx_3down_11_src31': {'order': 31, 'operation': 'junior_kx_3down_11_src31', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_in_class_practice_019_031', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAX2K', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, 'junior_kx_3down_11_src32': {'order': 32, 'operation': 'junior_kx_3down_11_src32', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_in_class_practice_020_032', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAX2K', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, 'junior_kx_3down_11_src33': {'order': 33, 'operation': 'junior_kx_3down_11_src33', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_in_class_practice_021_033', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAX2K', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, 'junior_kx_3down_11_src34': {'order': 34, 'operation': 'junior_kx_3down_11_src34', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_in_class_practice_022_034', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAX2K', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, 'junior_kx_3down_11_src35': {'order': 35, 'operation': 'junior_kx_3down_11_src35', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_in_class_practice_023_035', 'skill_id': 'jh_數學3下_MaximumAndMinimumOfQuadraticFunction', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, 'junior_kx_3down_11_src36': {'order': 36, 'operation': 'junior_kx_3down_11_src36', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_in_class_practice_024_036', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAXH2K', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, 'junior_kx_3down_11_src37': {'order': 37, 'operation': 'junior_kx_3down_11_src37', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_exercise_001_037', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAXH2K', 'stage': 'assessment', 'assessment_position': 1, 'grading': 'objective', 'modes': ['number', 'number', 'number', 'number', 'number', 'A_B_C', 'number', 'number', 'number', 'A_B_C', 'number', 'number', 'number', 'number', 'number', 'A_B_C', 'number', 'number', 'number', 'A_B_C']}, 'junior_kx_3down_11_src38': {'order': 38, 'operation': 'junior_kx_3down_11_src38', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_exercise_002_038', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAXH2K', 'stage': 'assessment', 'assessment_position': 2, 'grading': 'objective', 'modes': ['number', 'number']}, 'junior_kx_3down_11_src39': {'order': 39, 'operation': 'junior_kx_3down_11_src39', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_exercise_003_039', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAXH2K', 'stage': 'assessment', 'assessment_position': 3, 'grading': 'objective', 'modes': ['number', 'number', 'number', 'number', 'number', 'number', 'number', 'number']}, 'junior_kx_3down_11_src40': {'order': 40, 'operation': 'junior_kx_3down_11_src40', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_exercise_004_040', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAXH2K', 'stage': 'assessment', 'assessment_position': 4, 'grading': 'objective', 'modes': ['number']}, 'junior_kx_3down_11_src41': {'order': 41, 'operation': 'junior_kx_3down_11_src41', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_exercise_005_041', 'skill_id': 'jh_數學3下_MaximumAndMinimumOfQuadraticFunction', 'stage': 'assessment', 'assessment_position': 5, 'grading': 'objective', 'modes': ['number', 'A_B_C', 'number', 'number', 'A_B_C', 'number', 'number', 'A_B_C', 'number']}, 'junior_kx_3down_11_src42': {'order': 42, 'operation': 'junior_kx_3down_11_src42', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_exercise_006_042', 'skill_id': 'jh_數學3下_MaximumAndMinimumOfQuadraticFunction', 'stage': 'assessment', 'assessment_position': 6, 'grading': 'objective', 'modes': ['number', 'number']}, 'junior_kx_3down_11_src43': {'order': 43, 'operation': 'junior_kx_3down_11_src43', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_exercise_007_043', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAXH2K', 'stage': 'assessment', 'assessment_position': 7, 'grading': 'objective', 'modes': ['number']}, 'junior_kx_3down_11_src44': {'order': 44, 'operation': 'junior_kx_3down_11_src44', 'source_anchor_id': 'junior_high_math_jh_3_down_1-1_exercise_008_044', 'skill_id': 'jh_數學3下_GraphOfQuadraticFunctionYAXH2K', 'stage': 'assessment', 'assessment_position': 8, 'grading': 'objective', 'modes': ['yes_no', 'yes_no', 'A_B_C', 'A_B_C']}}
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
