# -*- coding: utf-8 -*-
"""Candidate generator: junior high 3-up, 2-2 central angle / inscribed angle / arcs.

Candidate only (not release approval).  Standard library only, deterministic.
All figures are built from angular positions on a real circle (world coordinates,
y up) and rendered to self-contained SVG.  Every SVG element carries data-*
attributes (data-role / data-name / data-panel) so independent tests can re-parse
the geometry.  Figures never print calculated unknown values.
"""
import base64
import math
import random
from fractions import Fraction

_RAW_DOMAIN_KEY = "junior_kangxuan_3up_22_circle_angles_and_arcs"
_SK = {
    "R": "jh_數學3上_RelationshipBetweenCentralAngleAndArc",
    "I": "jh_數學3上_InscribedAngleParallelChordsAndCyclicQuadrilateral",
}
_PREFIX = "junior_high_math_jh_3_up_2-2_"
_MODE = {"n": "number", "e": "expression", "y": "yes_no", "m": "A_B_C"}

# (order, skill, anchor tag, source_kind, stage, assessment_position, modes)
_ROWS = [
    (1, "R", "example_001", "textbook_example", "basic", None, "nene"),
    (2, "R", "in_class_practice_001", "in_class_practice", "advanced", None, "e"),
    (3, "R", "example_002", "textbook_example", "basic", None, "ym"),
    (4, "R", "in_class_practice_002", "in_class_practice", "advanced", None, "ymym"),
    (5, "R", "example_003", "textbook_example", "basic", None, "n"),
    (6, "R", "in_class_practice_003", "in_class_practice", "advanced", None, "ym"),
    (7, "I", "example_004", "textbook_example", "basic", None, "nn"),
    (8, "I", "in_class_practice_004", "in_class_practice", "advanced", None, "nnn"),
    (9, "I", "example_005", "textbook_example", "basic", None, "nn"),
    (10, "I", "in_class_practice_005", "in_class_practice", "advanced", None, "nnn"),
    (11, "I", "example_006", "textbook_example", "basic", None, "nn"),
    (12, "I", "in_class_practice_006", "in_class_practice", "advanced", None, "nn"),
    (13, "I", "in_class_practice_007", "in_class_practice", "advanced", None, "n"),
    (14, "I", "example_007", "textbook_example", "basic", None, "mm"),
    (15, "I", "in_class_practice_008", "in_class_practice", "advanced", None, "mm"),
    (16, "I", "example_008", "textbook_example", "basic", None, "mm"),
    (17, "I", "in_class_practice_009", "in_class_practice", "advanced", None, "nn"),
    (18, "R", "in_class_practice_010", "concept_check", "basic", None, "y"),
    (19, "I", "in_class_practice_011", "concept_check", "basic", None, "y"),
    (20, "I", "in_class_practice_012", "concept_check", "basic", None, "y"),
    (21, "I", "in_class_practice_013", "concept_check", "basic", None, "y"),
    (22, "R", "exercise_001", "section_assessment", "assessment", 1, "e"),
    (23, "I", "exercise_002", "section_assessment", "assessment", 2, "nnnn"),
    (24, "I", "exercise_003", "section_assessment", "assessment", 3, "nn"),
    (25, "I", "exercise_004", "section_assessment", "assessment", 4, "n"),
    (26, "I", "exercise_005", "section_assessment", "assessment", 5, "n"),
    (27, "I", "exercise_006", "challenge", "assessment", 6, "ymym"),
]

OPS = {}
for _o, _sk, _tag, _kind, _stage, _pos, _modes in _ROWS:
    OPS["junior_kx_3up_22_src%02d" % _o] = {
        "order": _o,
        "skill_id": _SK[_sk],
        "source_anchor_id": "%s%s_%03d" % (_PREFIX, _tag, _o),
        "source_kind": _kind,
        "stage": _stage,
        "assessment_position": _pos,
        "fields": [{"key": "part_%d" % (i + 1), "mode": _MODE[c]} for i, c in enumerate(_modes)],
    }
_BY_ORDER = {v["order"]: k for k, v in OPS.items()}

DEG = "^\\circ"


# ----------------------------------------------------------------- text helpers
def M(s):
    return "\\(" + s + "\\)"


def fstr(x):
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def fnum(x):
    x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    return "\\frac{%d}{%d}" % (x.numerator, x.denominator)


def dg(x):
    return fnum(x) + DEG


def AN(s):
    return "\\angle " + s


def AR(s):
    return "\\overset{\\frown}{" + s + "}"


def pi_expr(c):
    c = Fraction(c)
    n, d = c.numerator, c.denominator
    top = "pi" if n == 1 else "%d*pi" % n
    return top if d == 1 else "%s/%d" % (top, d)


def pi_tex(c):
    c = Fraction(c)
    n, d = c.numerator, c.denominator
    top = "\\pi" if n == 1 else "%d\\pi" % n
    return top if d == 1 else "\\frac{%s}{%d}" % (top, d)


def pn(label, val):
    return {"kind": "number", "label": label, "answer": fstr(val)}


def pe(label, coef):
    return {"kind": "expression", "label": label, "answer": pi_expr(coef)}


def py(label, yes):
    return {"kind": "yes_no", "label": label, "answer": "是" if yes else "否"}


def pm(label, letter):
    return {"kind": "A_B_C", "label": label, "answer": letter}


def mc(rng, correct, wrongs):
    opts = [(True, correct)] + [(False, w) for w in wrongs]
    rng.shuffle(opts)
    lines = ["%s. %s" % ("ABC"[i], o[1]) for i, o in enumerate(opts)]
    letter = "ABC"[[o[0] for o in opts].index(True)]
    return lines, letter


# ------------------------------------------------------------------- geometry
def U(a):
    r = math.radians(a)
    return (math.cos(r), math.sin(r))


def P(c, r, a):
    u = U(a)
    return (c[0] + r * u[0], c[1] + r * u[1])


def _sub(p, q):
    return (p[0] - q[0], p[1] - q[1])


def _inter(p1, p2, p3, p4):
    """p1 + t(p2-p1) = p3 + u(p4-p3) -> (t, u, point)."""
    d1 = _sub(p2, p1)
    d2 = _sub(p4, p3)
    den = d1[0] * d2[1] - d1[1] * d2[0]
    r = _sub(p3, p1)
    t = (r[0] * d2[1] - r[1] * d2[0]) / den
    u = (r[0] * d1[1] - r[1] * d1[0]) / den
    return t, u, (p1[0] + t * d1[0], p1[1] + t * d1[1])


class Frame(object):
    """Angular frame: parameter t (degrees) -> world angle, random rotation/mirror."""

    def __init__(self, rng):
        self.rot = rng.randrange(0, 360)
        self.sg = rng.choice((1, -1))

    def a(self, t):
        return self.rot + self.sg * t

    def pt(self, c, r, t):
        return P(c, r, self.a(t))

    def tang(self, t, side):
        return U(self.a(t) + self.sg * 90 * side)

    def arc(self, cv, c, r, t0, t1, ends=""):
        a0, a1 = self.a(t0), self.a(t1)
        if self.sg < 0:
            a0, a1 = a1, a0
        cv.arc(c, r, a0, a1, ends)


class Canvas(object):
    def __init__(self):
        self.circles = []
        self.segs = []
        self.arcs = []
        self.pts = []
        self.ticks = []

    def circle(self, c, r, name="main"):
        self.circles.append((c, r, name))

    def seg(self, p, q, ends="", dash=False):
        self.segs.append((p, q, ends, dash))

    def arc(self, c, r, a0, a1, ends=""):
        self.arcs.append((c, r, a0, a1, ends))

    def pt(self, name, p, away=None, vec=None):
        if vec is None and away is not None:
            vec = (p[0] - away[0], p[1] - away[1])
        self.pts.append((name, p, vec))

    def tick(self, p):
        self.ticks.append(p)

    def _bbox(self):
        xs, ys = [], []
        for c, r, _n in self.circles:
            xs += [c[0] - r, c[0] + r]
            ys += [c[1] - r, c[1] + r]
        for c, r, a0, a1, _e in self.arcs:
            sp = (a1 - a0) % 360
            for i in range(25):
                q = P(c, r, a0 + sp * i / 24.0)
                xs.append(q[0])
                ys.append(q[1])
        for p, q, _e, _d in self.segs:
            xs += [p[0], q[0]]
            ys += [p[1], q[1]]
        for _n, p, _v in self.pts:
            xs.append(p[0])
            ys.append(p[1])
        return min(xs), max(xs), min(ys), max(ys)

    def render(self, W, H, pad=32, oy=0, panel="0"):
        x0, x1, y0, y1 = self._bbox()
        bw = max(x1 - x0, 1e-9)
        bh = max(y1 - y0, 1e-9)
        s = min((W - 2.0 * pad) / bw, (H - 2.0 * pad) / bh)
        ox = (W - bw * s) / 2.0 - x0 * s
        oyy = (H - bh * s) / 2.0 + y1 * s + oy

        def T(p):
            return (ox + p[0] * s, oyy - p[1] * s)

        out = []
        for c, r, name in self.circles:
            cx, cy = T(c)
            out.append('<circle data-role="circle" data-name="%s" data-panel="%s" cx="%.3f" cy="%.3f" r="%.3f" '
                       'fill="none" stroke="#2b4a7a" stroke-width="1.6"/>' % (name, panel, cx, cy, r * s))
        for c, r, a0, a1, ends in self.arcs:
            sp = (a1 - a0) % 360
            p0 = T(P(c, r, a0))
            p1 = T(P(c, r, a1))
            large = 1 if sp > 180 else 0
            out.append('<path data-role="arc" data-ends="%s" data-panel="%s" d="M %.3f %.3f A %.3f %.3f 0 %d 0 %.3f %.3f" '
                       'fill="none" stroke="#2b4a7a" stroke-width="1.8"/>' % (ends, panel, p0[0], p0[1], r * s, r * s, large, p1[0], p1[1]))
        for p, q, ends, dash in self.segs:
            a = T(p)
            b = T(q)
            out.append('<line data-role="seg" data-ends="%s" data-panel="%s" x1="%.3f" y1="%.3f" x2="%.3f" y2="%.3f" '
                       'stroke="#222" stroke-width="1.4"%s/>' % (ends, panel, a[0], a[1], b[0], b[1],
                                                                  ' stroke-dasharray="5 4"' if dash else ""))
        for p in self.ticks:
            a = T(p)
            out.append('<circle data-role="tick" data-panel="%s" cx="%.3f" cy="%.3f" r="2.2" fill="#8a8a8a"/>' % (panel, a[0], a[1]))
        for name, p, vec in self.pts:
            a = T(p)
            out.append('<circle data-role="pt" data-name="%s" data-panel="%s" cx="%.3f" cy="%.3f" r="2.8" fill="#111"/>'
                       % (name, panel, a[0], a[1]))
            if vec is None:
                dx, dy = 0.75, 0.75
            else:
                n = math.hypot(vec[0], vec[1])
                if n < 1e-9:
                    dx, dy = 0.75, 0.75
                else:
                    dx, dy = vec[0] / n, -vec[1] / n
            out.append('<text data-role="label" x="%.2f" y="%.2f" font-size="15" font-family="sans-serif" '
                       'text-anchor="middle" fill="#111">%s</text>' % (a[0] + dx * 15, a[1] + dy * 15 + 5, name))
        return "".join(out)


def _wrap(inner, W, H):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" '
            'style="max-width:100%%;height:auto" role="img" aria-label="圓與相關線段的示意圖">'
            '<rect width="%d" height="%d" fill="#ffffff"/>%s</svg>' % (W, H, W, H, W, H, inner))


def _fig(cv, H=310):
    return _wrap(cv.render(390, H), 390, H), H


def _task(stem, parts, solution, svg=None, height=310, scene=None, panels=1):
    return {"stem": stem, "parts": parts, "solution": solution, "svg": svg, "height": height,
            "scene": scene or {}, "panels": panels}


O0 = (0.0, 0.0)


def _lab_all(cv, pp, away=O0, skip=()):
    for n in pp:
        if n not in skip:
            cv.pt(n, pp[n], away=away)


def _poly4(rng, lo, hi):
    for _ in range(2000):
        p = rng.choice(range(lo, hi + 1, 10))
        q = rng.choice(range(lo, hi + 1, 10))
        r = rng.choice(range(lo, hi + 1, 10))
        s = 360 - p - q - r
        if lo <= s <= hi:
            return p, q, r, s
    return 90, 90, 90, 90


# --------------------------------------------------------------------- builders
def b01(rng, seed):
    r1 = rng.randint(3, 6)
    r2 = r1 + rng.randint(2, 4)
    th = rng.choice(range(30, 151, 10))
    fr = Frame(rng)
    k = r1 / float(r2)
    cv = Canvas()
    cv.circle(O0, 1.0, "outer")
    cv.circle(O0, k, "inner")
    A, B, C, D = fr.pt(O0, k, 0), fr.pt(O0, k, th), fr.pt(O0, 1.0, 0), fr.pt(O0, 1.0, th)
    cv.seg(O0, C, "OC")
    cv.seg(O0, D, "OD")
    cv.pt("O", O0, vec=(0.7, -0.7))
    cv.pt("A", A, vec=fr.tang(0, -1))
    cv.pt("B", B, vec=fr.tang(th, 1))
    cv.pt("C", C, away=O0)
    cv.pt("D", D, away=O0)
    svg, H = _fig(cv)
    stem = "\n".join([
        "同心圓的圓心為 " + M("O") + "，小圓半徑為 " + M(str(r1)) + "，大圓半徑為 " + M(str(r2)) +
        "。射線 " + M("OC") + " 交小圓於 " + M("A") + "、交大圓於 " + M("C") + "；射線 " + M("OD") + " 交小圓於 " +
        M("B") + "、交大圓於 " + M("D") + "，且 " + M(AN("AOB") + "=" + dg(th)) + "（見圖，弧皆指劣弧）。",
        "(1) 小圓上 " + M(AR("AB")) + " 的度數（單位：度）",
        "(2) 小圓上 " + M(AR("AB")) + " 的弧長（以 " + M("\\pi") + " 表示）",
        "(3) 大圓上 " + M(AR("CD")) + " 的度數（單位：度）",
        "(4) 大圓上 " + M(AR("CD")) + " 的弧長（以 " + M("\\pi") + " 表示）",
    ])
    parts = [pn("小圓劣弧 AB 的度數（度）", th),
             pe("小圓劣弧 AB 的弧長（以 π 表示）", Fraction(r1 * th, 180)),
             pn("大圓劣弧 CD 的度數（度）", th),
             pe("大圓劣弧 CD 的弧長（以 π 表示）", Fraction(r2 * th, 180))]
    sol = ["弧的度數等於所對圓心角的度數，兩圓的圓心角相同，所以兩弧度數都是 " + M(dg(th)) + "。",
           "弧長 = " + M("2\\pi r\\times\\frac{n}{360}") + "。小圓：" + M("2\\pi\\times %d\\times\\frac{%d}{360}=%s" % (r1, th, pi_tex(Fraction(r1 * th, 180)))),
           "大圓：" + M("2\\pi\\times %d\\times\\frac{%d}{360}=%s" % (r2, th, pi_tex(Fraction(r2 * th, 180))))]
    return _task(stem, parts, sol, svg, H, {"r1": r1, "r2": r2, "theta": th})


def b02(rng, seed):
    R = rng.randint(4, 16)
    th = rng.choice(range(30, 151, 10))
    fr = Frame(rng)
    cv = Canvas()
    fr.arc(cv, O0, 1.0, 0, th, "AB")
    fr.arc(cv, O0, 0.5, 0, th, "MN")
    A, B, Mp, N = fr.pt(O0, 1.0, 0), fr.pt(O0, 1.0, th), fr.pt(O0, 0.5, 0), fr.pt(O0, 0.5, th)
    cv.seg(O0, A, "OA")
    cv.seg(O0, B, "OB")
    ub = U(fr.a(th / 2.0))
    cv.pt("O", O0, vec=(-ub[0], -ub[1]))
    cv.pt("A", A, vec=fr.tang(0, -1))
    cv.pt("B", B, vec=fr.tang(th, 1))
    cv.pt("M", Mp, vec=fr.tang(0, -1))
    cv.pt("N", N, vec=fr.tang(th, 1))
    svg, H = _fig(cv)
    coef = Fraction(R * th, 360)
    stem = "\n".join([
        "扇形 " + M("OAB") + " 的半徑為 " + M(str(R)) + "，圓心角 " + M(AN("AOB") + "=" + dg(th)) + "。" + M("M") + "、" + M("N") +
        " 分別是半徑 " + M("OA") + "、" + M("OB") + " 的中點，以 " + M("O") + " 為圓心作 " + M(AR("MN")) + "（見圖）。",
        "求 " + M(AR("AB")) + " 的弧長與 " + M(AR("MN")) + " 的弧長之差（以 " + M("\\pi") + " 表示；只比較兩段弧，不含半徑邊）。"])
    sol = [M(AR("AB") + "=2\\pi\\times %d\\times\\frac{%d}{360}=%s" % (R, th, pi_tex(Fraction(R * th, 180)))),
           M(AR("MN")) + " 所在圓的半徑為 " + M("%s" % fnum(Fraction(R, 2))) + "，" + M(AR("MN") + "=%s" % pi_tex(Fraction(R * th, 360))),
           "差 = " + M(pi_tex(coef))]
    return _task(stem, [pe("兩段弧長之差（以 π 表示）", coef)], sol, svg, H, {"R": R, "theta": th})


def b03(rng, seed):
    th = rng.choice(range(30, 111, 10))
    gap = rng.choice(range(20, 61, 10))
    fr = Frame(rng)
    cv = Canvas()
    cv.circle(O0, 1.0)
    pp = {"A": fr.pt(O0, 1.0, 0), "B": fr.pt(O0, 1.0, th), "C": fr.pt(O0, 1.0, th + gap), "D": fr.pt(O0, 1.0, 2 * th + gap)}
    cv.seg(pp["A"], pp["B"], "AB")
    cv.seg(pp["C"], pp["D"], "CD")
    for n in "ABCD":
        cv.seg(O0, pp[n], "O" + n, dash=True)
    cv.pt("O", O0, vec=(0.7, -0.7))
    _lab_all(cv, pp)
    svg, H = _fig(cv)
    lines, letter = mc(rng, "因為 " + M("OA=OB=OC=OD") + "（半徑），且 " + M(AN("AOB") + "=" + AN("COD")) + "（等弧所對的圓心角相等），所以 " +
                       M("\\triangle OAB\\cong\\triangle OCD") + "（SAS），得 " + M("AB=CD"),
                       ["因為 " + M("\\triangle OAB") + " 與 " + M("\\triangle OCD") + " 三個內角分別相等（AAA），所以兩三角形全等，得 " + M("AB=CD"),
                        "因為 " + M("AB") + "、" + M("CD") + " 都不通過圓心，所以兩弦一定等長"])
    stem = "\n".join(["圓 " + M("O") + " 中，" + M(AR("AB")) + " 與 " + M(AR("CD")) + " 都是劣弧，且度數相等，皆為 " + M(dg(th)) + "（見圖）。",
                      "(1) 弦 " + M("AB") + " 與弦 " + M("CD") + " 是否等長？",
                      "(2) 選出正確的理由："] + lines)
    sol = [M(AN("AOB") + "=" + AN("COD") + "=" + dg(th)) + "，" + M("OA=OB=OC=OD") + "。",
           M("\\triangle OAB\\cong\\triangle OCD") + "（SAS），所以對應邊 " + M("AB=CD") + "。"]
    parts = [py("弦 AB 與弦 CD 是否等長？", True), pm("理由選項", letter)]
    return _task(stem, parts, sol, svg, H, {"theta": th})


def b04(rng, seed):
    th = rng.choice(range(30, 111, 10))
    gap = rng.choice(range(20, 61, 10))
    fr = Frame(rng)
    cv = Canvas()
    cv.circle(O0, 1.0)
    pp = {"A": fr.pt(O0, 1.0, 0), "B": fr.pt(O0, 1.0, th), "C": fr.pt(O0, 1.0, th + gap), "D": fr.pt(O0, 1.0, 2 * th + gap)}
    cv.seg(pp["A"], pp["B"], "AB")
    cv.seg(pp["C"], pp["D"], "CD")
    for n in "ABCD":
        cv.seg(O0, pp[n], "O" + n, dash=True)
    cv.pt("O", O0, vec=(0.7, -0.7))
    _lab_all(cv, pp)
    svg, H = _fig(cv)
    l1, a1 = mc(rng, "因為 " + M("OA=OB=OC=OD") + " 且 " + M("AB=CD") + "，所以 " + M("\\triangle OAB\\cong\\triangle OCD") + "（SSS 全等），得 " +
                M(AN("AOB") + "=" + AN("COD")) + "，兩劣弧度數相等",
                ["因為同圓的半徑都相等，所以不必用到弦長，就能直接得到 " + M(AN("AOB") + "=" + AN("COD")),
                 "因為 " + M("AB=CD") + "，所以 " + M("AB") + "、" + M("CD") + " 所對的圓周角都是直角"])
    l2, a2 = mc(rng, "同圓的半徑相同，兩弧的度數又相等，所以弧長 " + M("2\\pi r\\times\\frac{n}{360}") + " 也相等",
                ["因為 " + M("\\triangle OAB\\cong\\triangle OCD") + "（SSS），所以弧長等於弦長，故弧長相等",
                 "因為弧長一定等於它所對應的弦長，且兩弦等長，所以弧長相等"])
    stem = "\n".join(["圓 " + M("O") + " 中，弦 " + M("AB") + " 與弦 " + M("CD") + " 等長（兩弦都不是直徑，" + M(AR("AB")) + "、" + M(AR("CD")) + " 為劣弧，見圖）。",
                      "(1) 劣弧 " + M(AR("AB")) + " 與 " + M(AR("CD")) + " 的度數是否相等？",
                      "(2) 選出理由："] + l1 + ["(3) 劣弧 " + M(AR("AB")) + " 與 " + M(AR("CD")) + " 的弧長是否相等？", "(4) 選出理由："] + l2)
    sol = ["由 SSS 全等得圓心角相等，故弧度數相等；同圓半徑相同、度數相等，所以弧長相等。"]
    parts = [py("兩劣弧的度數是否相等？", True), pm("(2) 理由選項", a1),
             py("兩劣弧的弧長是否相等？", True), pm("(4) 理由選項", a2)]
    return _task(stem, parts, sol, svg, H, {"theta": th})


def b05(rng, seed):
    n = rng.choice([5, 6, 8, 9, 10, 12])
    k = rng.randint(2, n // 2)
    s = rng.randrange(n)
    L = "ABCDEFGHIJKL"[:n]
    fr = Frame(rng)
    cv = Canvas()
    cv.circle(O0, 1.0)
    V = [fr.pt(O0, 1.0, i * 360.0 / n) for i in range(n)]
    for i in range(n):
        cv.seg(V[i], V[(i + 1) % n], L[i] + L[(i + 1) % n])
    X, Y = L[s], L[(s + k) % n]
    cv.seg(O0, V[s], "O" + X)
    cv.seg(O0, V[(s + k) % n], "O" + Y)
    cv.pt("O", O0, vec=(0.7, -0.7))
    for i in range(n):
        cv.pt(L[i], V[i], away=O0)
    svg, H = _fig(cv)
    val = Fraction(360 * k, n)
    stem = "\n".join(["正 " + M(str(n)) + " 邊形 " + M("".join(L)) + " 內接於圓 " + M("O") + "（頂點依序如圖標示），連接 " + M("O" + X) + "、" + M("O" + Y) + "。",
                      "求圓心角 " + M(AN(X + "O" + Y)) + " 的度數（此角不大於 " + M("180" + DEG) + "；請依圖數出 " + M(X) + " 到 " + M(Y) + " 之間相隔的邊數）。"])
    sol = ["正 " + M(str(n)) + " 邊形各頂點把圓周等分成 " + M(str(n)) + " 份，每份圓心角 " + M("\\frac{360}{%d}=%s" % (n, dg(Fraction(360, n)))) + "。",
           M(X) + " 到 " + M(Y) + " 之間相隔 " + M(str(k)) + " 邊，所以 " + M(AN(X + "O" + Y) + "=%d\\times %s=%s" % (k, dg(Fraction(360, n)), dg(val)))]
    return _task(stem, [pn("∠%sO%s 的度數（度）" % (X, Y), val)], sol, svg, H, {"n": n, "k": k, "X": X, "Y": Y})


def b06(rng, seed):
    s = rng.choice(range(90, 171, 10))
    u = rng.choice(range(20, s - 19, 10))
    fr = Frame(rng)
    cv = Canvas()
    cv.circle(O0, 1.0)
    pp = {"A": fr.pt(O0, 1.0, 0), "C": fr.pt(O0, 1.0, u), "B": fr.pt(O0, 1.0, s), "D": fr.pt(O0, 1.0, s + u)}
    cv.seg(pp["A"], pp["B"], "AB")
    cv.seg(pp["C"], pp["D"], "CD")
    _lab_all(cv, pp)
    svg, H = _fig(cv)
    lines, letter = mc(rng, "同圓中弦長相等，劣弧 " + M("AB") + " 與劣弧 " + M("CD") + " 相等；兩弧都含有共同的劣弧 " + M("CB") + "，各減去它後，得 " + M(AR("AC") + "=" + AR("BD")),
                       ["因為兩弦相交，對頂角相等，所以 " + M(AR("AC") + "=" + AR("BD")),
                        "因為 " + M("OA=OB=OC=OD") + "（半徑相等），所以任兩段弧都相等"])
    stem = "\n".join(["圓上四點 " + M("A") + "、" + M("C") + "、" + M("B") + "、" + M("D") + " 沿圓周依序排列，弦 " + M("AB") + " 與弦 " + M("CD") + " 在圓內相交，且 " +
                      M("AB=CD") + "（兩弦都不是直徑，見圖）。",
                      "(1) 劣弧 " + M(AR("AC")) + " 與劣弧 " + M(AR("BD")) + " 是否相等？",
                      "(2) 選出理由："] + lines)
    sol = [M(AR("AB") + "=" + AR("CD")) + "，且 " + M(AR("AB") + "=" + AR("AC") + "+" + AR("CB")) + "、" + M(AR("CD") + "=" + AR("CB") + "+" + AR("BD")) + "，所以 " + M(AR("AC") + "=" + AR("BD")) + "。"]
    return _task(stem, [py("劣弧 AC 與劣弧 BD 是否相等？", True), pm("理由選項", letter)], sol, svg, H, {"s": s, "u": u})


def _diam(rng, x, y, extra_bd):
    fr = Frame(rng)
    cv = Canvas()
    cv.circle(O0, 1.0)
    T = {"A": 0, "C": x, "B": 180, "D": 180 + y}
    pp = dict((n, fr.pt(O0, 1.0, t)) for n, t in T.items())
    for e in ("AB", "CD", "AC", "BC", "AD"):
        cv.seg(pp[e[0]], pp[e[1]], e)
    if extra_bd:
        cv.seg(pp["B"], pp["D"], "BD")
    cv.pt("O", O0, vec=U(fr.a(90)))
    _lab_all(cv, pp)
    return cv


def b07(rng, seed):
    x = rng.choice(range(40, 141, 10))
    y = rng.choice(range(20, 161, 10))
    cv = _diam(rng, x, y, False)
    svg, H = _fig(cv)
    a1 = Fraction(x, 2)
    a2 = Fraction(180 - y, 2)
    stem = "\n".join(["" + M("AB") + " 是圓 " + M("O") + " 的直徑，" + M("C") + "、" + M("D") + " 分別位於直徑 " + M("AB") + " 的兩側半圓上（見圖）。已知 " +
                      M(AN("ADC") + "=" + dg(a1)) + "，劣弧 " + M(AR("BD")) + " 的度數為 " + M(dg(y)) + "。",
                      "(1) 求 " + M(AN("ABC")) + " 的度數", "(2) 求 " + M(AN("ACD")) + " 的度數"])
    sol = [M(AN("ABC")) + " 與 " + M(AN("ADC")) + " 都對劣弧 " + M(AR("AC")) + "（" + M("B") + "、" + M("D") + " 都不在這段弧上），所以 " + M(AN("ABC") + "=" + dg(a1)) + "。",
           "半圓 " + M(AR("ADB")) + " 為 " + M("180" + DEG) + "，劣弧 " + M(AR("AD") + "=180" + DEG + "-%d" % y + DEG + "=" + dg(180 - y)) + "，所以 " + M(AN("ACD") + "=" + dg(a2)) + "。"]
    return _task(stem, [pn("∠ABC 的度數（度）", a1), pn("∠ACD 的度數（度）", a2)], sol, svg, H, {"x": x, "y": y, "given": a1})


def b08(rng, seed):
    x = rng.choice(range(50, 131, 10))
    y = rng.choice(range(30, 151, 10))
    cv = _diam(rng, x, y, True)
    svg, H = _fig(cv)
    a1 = Fraction(x, 2)
    a2 = Fraction(180 - y, 2)
    stem = "\n".join(["圓 " + M("O") + " 的直徑為 " + M("AB") + "，弦 " + M("CD") + " 與直徑 " + M("AB") + " 相交，" + M("C") + "、" + M("D") + " 在 " + M("AB") + " 的兩側半圓上（見圖）。已知 " +
                      M(AN("ADC") + "=" + dg(a1)) + "，劣弧 " + M(AR("BD")) + " 的度數為 " + M(dg(y)) + "。",
                      "(1) 求 " + M(AN("ABC")), "(2) 求 " + M(AN("ABD")), "(3) 求 " + M(AN("ACD")) + "（皆以度數作答）"])
    sol = [M(AN("ABC") + "=" + AN("ADC") + "=" + dg(a1)) + "（同對劣弧 " + M(AR("AC")) + "）。",
           "劣弧 " + M(AR("AD") + "=" + dg(180 - y)) + "，" + M(AN("ABD")) + " 與 " + M(AN("ACD")) + " 都對此弧，皆為 " + M(dg(a2)) + "。"]
    parts = [pn("∠ABC 的度數（度）", a1), pn("∠ABD 的度數（度）", a2), pn("∠ACD 的度數（度）", a2)]
    return _task(stem, parts, sol, svg, H, {"x": x, "y": y, "given": a1})


def b09(rng, seed):
    th = rng.choice(range(60, 161, 10))
    f = rng.choice([0.3, 0.5, 0.7])
    tb = rng.randrange(th + 40, 321)
    fr = Frame(rng)
    cv = Canvas()
    cv.circle(O0, 1.0)
    pp = {"A": fr.pt(O0, 1.0, 0), "D": fr.pt(O0, 1.0, th * f), "C": fr.pt(O0, 1.0, th), "B": fr.pt(O0, 1.0, tb)}
    for e in ("AD", "DC", "CB", "BA"):
        cv.seg(pp[e[0]], pp[e[1]], e)
    cv.seg(O0, pp["A"], "OA", dash=True)
    cv.seg(O0, pp["C"], "OC", dash=True)
    cv.pt("O", O0, vec=U(fr.a(th / 2.0 + 180)))
    _lab_all(cv, pp)
    svg, H = _fig(cv)
    a1 = Fraction(th, 2)
    a2 = 180 - a1
    stem = "\n".join(["圓 " + M("O") + " 上有 " + M("A") + "、" + M("B") + "、" + M("C") + "、" + M("D") + " 四點，" + M(AN("AOC") + "=" + dg(th)) + "（小於 " + M("180" + DEG) + " 的圓心角）。" +
                      M("D") + " 在劣弧 " + M(AR("AC")) + " 上，" + M("B") + " 在優弧 " + M(AR("AC")) + " 上（見圖）。依序求：",
                      "(1) " + M(AN("ABC")), "(2) " + M(AN("ADC"))])
    sol = [M("B") + " 在優弧上，所對的弧是劣弧 " + M(AR("AC")) + "（" + M(dg(th)) + "），所以 " + M(AN("ABC") + "=" + dg(a1)) + "。",
           M("D") + " 在劣弧上，所對的弧是優弧，" + M(AN("ADC") + "=\\frac{360-%d}{2}=%s" % (th, dg(a2))) + "。"]
    return _task(stem, [pn("∠ABC 的度數（度）", a1), pn("∠ADC 的度數（度）", a2)], sol, svg, H, {"theta": th})


def b10(rng, seed):
    t1 = rng.choice(range(40, 161, 10))
    phi = rng.randint(20, 80)
    t3 = rng.choice(range(60, 161, 10))
    inner = ""
    spec = [(1, t1, "major"), (2, 2 * phi, "major"), (3, t3, "minor")]
    for i, (pnl, cen, side) in enumerate(spec):
        fr = Frame(rng)
        f = rng.choice([0.4, 0.5, 0.6])
        cv = Canvas()
        cv.circle(O0, 1.0)
        tc = cen + (360 - cen) * f if side == "major" else cen * f
        pp = {"A": fr.pt(O0, 1.0, 0), "B": fr.pt(O0, 1.0, cen), "C": fr.pt(O0, 1.0, tc)}
        cv.seg(O0, pp["A"], "OA")
        cv.seg(O0, pp["B"], "OB")
        cv.seg(pp["C"], pp["A"], "CA")
        cv.seg(pp["C"], pp["B"], "CB")
        cv.pt("O", O0, vec=U(fr.a(cen / 2.0 + 180)))
        _lab_all(cv, pp)
        inner += cv.render(390, 240, pad=34, oy=i * 240, panel=str(pnl))
        inner += ('<text data-role="panel" x="14" y="%d" font-size="16" font-weight="bold" font-family="sans-serif">(%d)</text>' % (i * 240 + 24, pnl))
        if i < 2:
            inner += '<line data-role="sep" x1="0" y1="%d" x2="390" y2="%d" stroke="#bbb" stroke-width="1"/>' % ((i + 1) * 240, (i + 1) * 240)
    svg = _wrap(inner, 390, 720)
    stem = "\n".join(["下列三張圖（圖 (1)～(3) 由上而下排列）中，" + M("O") + " 都是圓心。",
                      "(1) 圖 (1)：" + M(AN("AOB") + "=" + dg(t1)) + "（小於 " + M("180" + DEG) + "），" + M("C") + " 在優弧 " + M(AR("AB")) + " 上，求 " + M(AN("ACB")) + "。",
                      "(2) 圖 (2)：" + M("C") + " 在優弧 " + M(AR("AB")) + " 上，" + M(AN("ACB") + "=" + dg(phi)) + "，求圓心角 " + M(AN("AOB")) + "（小於 " + M("180" + DEG) + "）。",
                      "(3) 圖 (3)：" + M(AN("AOB") + "=" + dg(t3)) + "（小於 " + M("180" + DEG) + "），" + M("C") + " 在劣弧 " + M(AR("AB")) + " 上，求 " + M(AN("ACB")) + "。"])
    sol = ["(1) 圓周角為所對弧的一半：" + M(dg(Fraction(t1, 2))) + "。", "(2) 圓心角為圓周角的兩倍：" + M(dg(2 * phi)) + "。",
           "(3) " + M("C") + " 在劣弧上，所對的弧是優弧 " + M(dg(360 - t3)) + "，圓周角為 " + M(dg(180 - Fraction(t3, 2))) + "（鈍角）。"]
    parts = [pn("圖 (1) ∠ACB 的度數（度）", Fraction(t1, 2)), pn("圖 (2) ∠AOB 的度數（度）", 2 * phi),
             pn("圖 (3) ∠ACB 的度數（度）", 180 - Fraction(t3, 2))]
    return _task(stem, parts, sol, svg, 720, {"theta1": t1, "phi": phi, "theta3": t3}, panels=3)


def b11(rng, seed):
    p = rng.choice(range(30, 91, 10))
    q = rng.choice(range(30, 91, 10))
    r = rng.choice(range(30, 91, 10))
    fr = Frame(rng)
    cv = Canvas()
    cv.circle(O0, 1.0)
    pp = {"A": fr.pt(O0, 1.0, 0), "D": fr.pt(O0, 1.0, p), "C": fr.pt(O0, 1.0, p + q), "B": fr.pt(O0, 1.0, p + q + r)}
    for e in ("AD", "DC", "CB", "BA"):
        cv.seg(pp[e[0]], pp[e[1]], e)
    cv.seg(O0, pp["C"], "OC", dash=True)
    cv.seg(O0, pp["D"], "OD", dash=True)
    cv.pt("O", O0, vec=U(fr.a(p + q / 2.0 + 180)))
    _lab_all(cv, pp)
    svg, H = _fig(cv)
    given = Fraction(q + r, 2)
    a1 = Fraction(p + q, 2)
    stem = "\n".join(["圓 " + M("O") + " 上的四點 " + M("A") + "、" + M("D") + "、" + M("C") + "、" + M("B") + " 沿圓周依此順序排列（見圖）。已知 " + M(AN("COD") + "=" + dg(q)) + "，劣弧 " + M(AR("AD")) + " 的度數為 " +
                      M(dg(p)) + "，" + M(AN("DAB") + "=" + dg(given)) + "。",
                      "(1) 求 " + M(AN("ABC")) + "（所對的弧為 " + M(AR("ADC")) + "）的度數", "(2) 求劣弧 " + M(AR("BC")) + " 的度數"])
    sol = [M(AR("ADC") + "=" + AR("AD") + "+" + AR("DC") + "=%d+%d=%d" % (p, q, p + q) + DEG) + "，所以 " + M(AN("ABC") + "=" + dg(a1)) + "。",
           M(AN("DAB")) + " 對 " + M(AR("DCB")) + "，所以 " + M(AR("DCB") + "=2\\times%s=%s" % (fnum(given), dg(2 * given))) + "，" +
           M(AR("BC") + "=%d-%d=%d" % (int(2 * given), q, r) + DEG) + "；四段弧合計 " + M("360" + DEG) + "。"]
    return _task(stem, [pn("∠ABC 的度數（度）", a1), pn("劣弧 BC 的度數（度）", r)], sol, svg, H, {"p": p, "q": q, "r": r, "given": given})


def b12(rng, seed):
    n = rng.choice([9, 10, 12, 15, 18, 20])
    idx = sorted(rng.sample(range(n), 4))
    fr = Frame(rng)
    cv = Canvas()
    cv.circle(O0, 1.0)
    for i in range(n):
        if i not in idx:
            cv.tick(fr.pt(O0, 1.0, i * 360.0 / n))
    pp = dict((nm, fr.pt(O0, 1.0, idx[j] * 360.0 / n)) for j, nm in enumerate("ABCD"))
    for e in ("AB", "BC", "CD", "DA", "AC"):
        cv.seg(pp[e[0]], pp[e[1]], e)
    _lab_all(cv, pp)
    svg, H = _fig(cv)
    steps = idx[1] - idx[0]
    a1 = Fraction(180 * steps, n)
    stem = "\n".join(["圓周被分成 " + M(str(n)) + " 等份，圖中灰色小點與 " + M("A") + "、" + M("B") + "、" + M("C") + "、" + M("D") + " 都是等分點，" + M("A") + "、" + M("B") + "、" + M("C") + "、" + M("D") +
                      " 沿圓周依序排列（見圖）。",
                      "(1) 求 " + M(AN("ACB")) + "（它所對的是不含 " + M("C") + " 的弧 " + M(AR("AB")) + "）的度數",
                      "(2) 求 " + M(AN("ABC") + "+" + AN("ADC")) + " 的度數"])
    sol = ["每一等份的弧為 " + M("\\frac{360}{%d}=%s" % (n, dg(Fraction(360, n)))) + "，不含 " + M("C") + " 的弧 " + M(AR("AB")) + " 共 " + M(str(steps)) + " 份，" +
           M(AN("ACB") + "=\\frac{1}{2}\\times%d\\times%s=%s" % (steps, dg(Fraction(360, n)), dg(a1))),
           M("B") + "、" + M("D") + " 在弦 " + M("AC") + " 的兩側，圓內接四邊形對角互補：" + M(AN("ABC") + "+" + AN("ADC") + "=180" + DEG)]
    return _task(stem, [pn("∠ACB 的度數（度）", a1), pn("∠ABC+∠ADC 的度數（度）", 180)], sol, svg, H, {"n": n, "idx": idx})


def b13(rng, seed):
    th = rng.randint(15, 75)
    fr = Frame(rng)
    cv = Canvas()
    fr.arc(cv, O0, 1.0, 0, 180, "AB")
    pp = {"A": fr.pt(O0, 1.0, 0), "B": fr.pt(O0, 1.0, 180), "C": fr.pt(O0, 1.0, 180 - 2 * th)}
    cv.seg(pp["A"], pp["B"], "AB")
    cv.seg(pp["A"], pp["C"], "AC")
    cv.seg(pp["C"], pp["B"], "CB")
    cv.pt("O", O0, vec=U(fr.a(270)))
    _lab_all(cv, pp)
    svg, H = _fig(cv, 260)
    stem = "\n".join(["半圓的直徑為 " + M("AB") + "，" + M("C") + " 為半圓弧上異於 " + M("A") + "、" + M("B") + " 的一點（見圖）。已知 " + M(AN("CAB") + "=" + dg(th)) + "，求 " + M(AN("ABC")) + " 的度數。"])
    sol = [M("AB") + " 為直徑，所以 " + M(AN("ACB") + "=90" + DEG) + "，" + M(AN("ABC") + "=90" + DEG + "-%d" % th + DEG + "=" + dg(90 - th))]
    return _task(stem, [pn("∠ABC 的度數（度）", 90 - th)], sol, svg, H, {"theta": th})


def _trap(rng):
    x = rng.choice(range(30, 81, 10))
    w = rng.choice(range(40, 141, 10))
    fr = Frame(rng)
    cv = Canvas()
    cv.circle(O0, 1.0)
    pp = {"A": fr.pt(O0, 1.0, 0), "C": fr.pt(O0, 1.0, x), "D": fr.pt(O0, 1.0, x + w), "B": fr.pt(O0, 1.0, 2 * x + w)}
    cv.seg(pp["A"], pp["B"], "AB")
    cv.seg(pp["C"], pp["D"], "CD")
    cv.seg(pp["A"], pp["C"], "AC")
    cv.seg(pp["B"], pp["D"], "BD")
    cv.seg(pp["A"], pp["D"], "AD", dash=True)
    _lab_all(cv, pp)
    return cv, x, w


def b14(rng, seed):
    cv, x, w = _trap(rng)
    svg, H = _fig(cv)
    l1, a1 = mc(rng, "因為 " + M("AB\\parallel CD") + "，" + M("AD") + " 為截線，所以內錯角 " + M(AN("BAD") + "=" + AN("ADC")),
                ["因為 " + M(AN("BAD")) + " 與 " + M(AN("ADC")) + " 都是圓周角，且對同一條弧，所以相等",
                 "因為圓內接四邊形的對角互補，所以 " + M(AN("BAD") + "=" + AN("ADC"))])
    l2, a2 = mc(rng, "同圓中，相等的圓周角所對的弧相等：" + M(AN("BAD")) + " 對 " + M(AR("BD")) + "，" + M(AN("ADC")) + " 對 " + M(AR("AC")),
                ["因為 " + M("AB\\parallel CD") + "，所以 " + M(AR("AC")) + " 與 " + M(AR("BD")) + " 自然相等，不需再說明",
                 "因為 " + M("OA=OB=OC=OD") + "（半徑相等），所以任兩段弧都相等"])
    stem = "\n".join(["圓上四點 " + M("A") + "、" + M("C") + "、" + M("D") + "、" + M("B") + " 依序排列，弦 " + M("AB\\parallel CD") + "（見圖）。要證明：劣弧 " + M(AR("AC") + "=" + AR("BD")) + "。連接 " + M("AD") + " 後：",
                      "(1) 說明 " + M(AN("BAD") + "=" + AN("ADC")) + " 的理由："] + l1 +
                     ["(2) 由 " + M(AN("BAD") + "=" + AN("ADC")) + " 推得 " + M(AR("AC") + "=" + AR("BD")) + " 的理由："] + l2)
    sol = ["內錯角相等得 " + M(AN("BAD") + "=" + AN("ADC")) + "；等圓周角對等弧，故 " + M(AR("AC") + "=" + AR("BD")) + "。"]
    return _task(stem, [pm("(1) 理由選項", a1), pm("(2) 理由選項", a2)], sol, svg, H, {"x": x, "w": w})


def b15(rng, seed):
    cv, x, w = _trap(rng)
    svg, H = _fig(cv)
    l1, a1 = mc(rng, "同圓中，相等的弧所對的圓周角相等：" + M(AN("BAD")) + " 對 " + M(AR("BD")) + "，" + M(AN("ADC")) + " 對 " + M(AR("AC")) + "，故 " + M(AN("BAD") + "=" + AN("ADC")),
                ["因為 " + M(AN("BAD")) + " 與 " + M(AN("ADC")) + " 是內錯角，所以相等",
                 "因為相等的弧所對的弦互相平行，所以 " + M(AN("BAD") + "=" + AN("ADC"))])
    l2, a2 = mc(rng, M(AN("BAD") + "=" + AN("ADC")) + " 是 " + M("AD") + " 截 " + M("AB") + "、" + M("CD") + " 所成的內錯角；內錯角相等，兩直線平行",
                ["同旁內角相等，兩直線平行",
                 "對頂角相等，所以兩直線平行"])
    stem = "\n".join(["圓上四點 " + M("A") + "、" + M("C") + "、" + M("D") + "、" + M("B") + " 依序排列，已知劣弧 " + M(AR("AC") + "=" + AR("BD")) + "（見圖）。要證明：" + M("AB\\parallel CD") + "。連接 " + M("AD") + " 後：",
                      "(1) 說明 " + M(AN("BAD") + "=" + AN("ADC")) + " 的理由："] + l1 +
                     ["(2) 由 " + M(AN("BAD") + "=" + AN("ADC")) + " 推得 " + M("AB\\parallel CD") + " 的理由："] + l2)
    sol = ["等弧所對圓周角相等，得內錯角相等，故 " + M("AB\\parallel CD") + "。"]
    return _task(stem, [pm("(1) 理由選項", a1), pm("(2) 理由選項", a2)], sol, svg, H, {"x": x, "w": w})


def _quad_ext(rng, p, q, r):
    fr = Frame(rng)
    cv = Canvas()
    cv.circle(O0, 1.0)
    pp = {"A": fr.pt(O0, 1.0, 0), "B": fr.pt(O0, 1.0, p), "C": fr.pt(O0, 1.0, p + q), "D": fr.pt(O0, 1.0, p + q + r)}
    E = (pp["C"][0] + 0.5 * (pp["C"][0] - pp["B"][0]), pp["C"][1] + 0.5 * (pp["C"][1] - pp["B"][1]))
    for e in ("AB", "BC", "CD", "DA"):
        cv.seg(pp[e[0]], pp[e[1]], e)
    cv.seg(pp["C"], E, "CE")
    _lab_all(cv, pp)
    cv.pt("E", E, away=O0)
    return cv


def b16(rng, seed):
    p, q, r, s = _poly4(rng, 50, 130)
    cv = _quad_ext(rng, p, q, r)
    svg, H = _fig(cv)
    l1, a1 = mc(rng, "圓內接四邊形的對角互補",
                ["同弧所對的圓周角相等", "三角形的內角和為 " + M("180" + DEG)])
    l2, a2 = mc(rng, M("B") + "、" + M("C") + "、" + M("E") + " 在同一直線上，" + M(AN("BCD")) + " 與 " + M(AN("DCE")) + " 是線性對（互補）",
                ["對頂角相等", "圓周角等於所對圓心角的一半"])
    stem = "\n".join(["圓內接四邊形 " + M("ABCD") + " 中，延長 " + M("BC") + " 至 " + M("E") + "（見圖）。要證明：" + M(AN("DCE") + "=" + AN("BAD")) + "。",
                      "(1) 步驟①：" + M(AN("BAD") + "+" + AN("BCD") + "=180" + DEG) + "，理由為："] + l1 +
                     ["(2) 步驟②：" + M(AN("BCD") + "+" + AN("DCE") + "=180" + DEG) + "，理由為："] + l2)
    sol = ["①對角互補，②線性對，兩式都等於 " + M("180" + DEG) + "，故 " + M(AN("DCE") + "=" + AN("BAD")) + "。"]
    return _task(stem, [pm("步驟① 理由選項", a1), pm("步驟② 理由選項", a2)], sol, svg, H, {"p": p, "q": q, "r": r, "s": s})


def b17(rng, seed):
    p, q, r, s = _poly4(rng, 40, 150)
    cv = _quad_ext(rng, p, q, r)
    svg, H = _fig(cv)
    abc = Fraction(r + s, 2)
    bad = Fraction(q + r, 2)
    stem = "\n".join(["圓內接四邊形 " + M("ABCD") + " 中，延長 " + M("BC") + " 至 " + M("E") + "（見圖）。已知 " + M(AN("ABC") + "=" + dg(abc)) + "，" + M(AN("BAD") + "=" + dg(bad)) + "。",
                      "(1) 求 " + M(AN("ADC")), "(2) 求 " + M(AN("DCE"))])
    sol = [M(AN("ADC") + "=180" + DEG + "-" + dg(abc) + "=" + dg(180 - abc)) + "（圓內接四邊形對角互補）。",
           M(AN("DCE") + "=180" + DEG + "-" + AN("BCD") + "=" + AN("BAD") + "=" + dg(bad)) + "。"]
    return _task(stem, [pn("∠ADC 的度數（度）", 180 - abc), pn("∠DCE 的度數（度）", bad)], sol, svg, H,
                 {"p": p, "q": q, "r": r, "s": s, "abc": abc, "bad": bad})


def _truth(seed):
    return int(seed) % 2 == 0


def b18(rng, seed):
    th = rng.choice(range(30, 171, 10))
    truth = _truth(seed)
    m = th if truth else rng.choice([c for c in (2 * th, 360 - th, 180 - th, th // 2) if c != th and c > 0])
    fr = Frame(rng)
    cv = Canvas()
    cv.circle(O0, 1.0)
    pp = {"A": fr.pt(O0, 1.0, 0), "B": fr.pt(O0, 1.0, th)}
    cv.seg(O0, pp["A"], "OA")
    cv.seg(O0, pp["B"], "OB")
    cv.pt("O", O0, vec=U(fr.a(th / 2.0 + 180)))
    _lab_all(cv, pp)
    svg, H = _fig(cv)
    stem = "\n".join(["圓 " + M("O") + " 中，" + M("A") + "、" + M("B") + " 在圓上，" + M(AN("AOB") + "=" + dg(th)) + "（圓心 " + M("O") + "，見圖）。小明說：「劣弧 " + M(AR("AB")) + " 的度數是 " + M(dg(m)) + "。」",
                      "小明的說法是否正確？"])
    sol = ["圓心角的度數等於它所對劣弧的度數，所以劣弧 " + M(AR("AB")) + " 為 " + M(dg(th)) + "。小明說的是 " + M(dg(m)) + "，" + ("正確。" if truth else "不正確。")]
    return _task(stem, [py("小明的說法是否正確？", truth)], sol, svg, H, {"theta": th, "asserted": m, "truth": truth})


def b19(rng, seed):
    x = rng.choice(range(40, 161, 10))
    truth = _truth(seed)
    m = x // 2 if truth else rng.choice([x, 180 - x // 2, x // 2 + 10, 2 * x])
    fr = Frame(rng)
    cv = Canvas()
    cv.circle(O0, 1.0)
    f = rng.choice([0.4, 0.5, 0.6])
    pp = {"A": fr.pt(O0, 1.0, 0), "B": fr.pt(O0, 1.0, x), "C": fr.pt(O0, 1.0, x + (360 - x) * f)}
    cv.seg(pp["C"], pp["A"], "CA")
    cv.seg(pp["C"], pp["B"], "CB")
    cv.pt("O", O0, vec=U(fr.a(x / 2.0 + 180)))
    _lab_all(cv, pp)
    svg, H = _fig(cv)
    stem = "\n".join(["圓 " + M("O") + " 上有 " + M("A") + "、" + M("B") + "、" + M("C") + " 三點，劣弧 " + M(AR("AB")) + " 的度數為 " + M(dg(x)) + "，" + M("C") + " 在優弧 " + M(AR("AB")) + " 上（見圖）。小華說：「" +
                      M(AN("ACB") + "=" + dg(m)) + "。」", "小華的說法是否正確？"])
    sol = [M("C") + " 在優弧上，" + M(AN("ACB")) + " 所對的弧是劣弧 " + M(AR("AB")) + "，所以 " + M(AN("ACB") + "=" + dg(Fraction(x, 2))) + "。小華說的是 " + M(dg(m)) + "，" + ("正確。" if truth else "不正確。")]
    return _task(stem, [py("小華的說法是否正確？", truth)], sol, svg, H, {"arc": x, "asserted": m, "truth": truth})


def b20(rng, seed):
    th = rng.choice(range(40, 171, 10))
    truth = _truth(seed)
    m = th // 2 if truth else rng.choice([th, 180 - th // 2, 2 * th, th // 2 + 10])
    fr = Frame(rng)
    cv = Canvas()
    cv.circle(O0, 1.0)
    f = rng.choice([0.4, 0.5, 0.6])
    pp = {"A": fr.pt(O0, 1.0, 0), "C": fr.pt(O0, 1.0, th), "B": fr.pt(O0, 1.0, th + (360 - th) * f)}
    cv.seg(O0, pp["A"], "OA")
    cv.seg(O0, pp["C"], "OC")
    cv.seg(pp["B"], pp["A"], "BA")
    cv.seg(pp["B"], pp["C"], "BC")
    cv.pt("O", O0, vec=U(fr.a(th / 2.0 + 180)))
    _lab_all(cv, pp)
    svg, H = _fig(cv)
    stem = "\n".join(["圓 " + M("O") + " 中，" + M("A") + "、" + M("C") + " 在圓上，" + M(AN("AOC") + "=" + dg(th)) + "（小於 " + M("180" + DEG) + "），" + M("B") + " 在優弧 " + M(AR("AC")) + " 上（見圖）。小玲說：「" +
                      M(AN("ABC") + "=" + dg(m)) + "。」", "小玲的說法是否正確？"])
    sol = [M("B") + " 在優弧上，" + M(AN("ABC")) + " 是圓心角 " + M(AN("AOC")) + " 的一半，等於 " + M(dg(Fraction(th, 2))) + "。小玲說的是 " + M(dg(m)) + "，" + ("正確。" if truth else "不正確。")]
    return _task(stem, [py("小玲的說法是否正確？", truth)], sol, svg, H, {"theta": th, "asserted": m, "truth": truth})


def b21(rng, seed):
    truth = _truth(seed)
    variant = "true" if truth else rng.choice(["a", "b"])
    fr = Frame(rng)
    cv = Canvas()
    cv.circle(O0, 1.0)
    if variant in ("true", "a"):
        tc = rng.choice(list(range(30, 151, 10)) + list(range(210, 331, 10)))
        pp = {"A": fr.pt(O0, 1.0, 0), "B": fr.pt(O0, 1.0, 180), "C": fr.pt(O0, 1.0, tc)}
        cv.seg(pp["A"], pp["B"], "AB")
        base = "圓 " + M("O") + " 上有相異三點 " + M("A") + "、" + M("B") + "、" + M("C") + "，且 " + M("AB") + " 是直徑（見圖）。"
        if variant == "true":
            claim = "小安說：「" + M(AN("ACB") + "=90" + DEG) + "。」" if seed % 4 == 0 else "小安說：「△ABC 為直角三角形，直角在 C 點。」"
            expl = "直徑所對的圓周角是直角，" + M(AN("ACB")) + " 對直徑 " + M("AB") + "，所以是直角，說法正確。"
        else:
            claim = "小安說：「" + M(AN("CAB") + "=90" + DEG) + "。」"
            expl = M("A") + " 是直徑的端點，" + M(AN("CAB")) + " 並不是對直徑的圓周角，它小於 " + M("90" + DEG) + "，說法不正確。"
    else:
        sep = rng.choice(range(80, 161, 10))
        tc = rng.randrange(sep + 30, 331)
        pp = {"A": fr.pt(O0, 1.0, 0), "B": fr.pt(O0, 1.0, sep), "C": fr.pt(O0, 1.0, tc)}
        cv.seg(pp["A"], pp["B"], "AB")
        base = "圓 " + M("O") + " 上有相異三點 " + M("A") + "、" + M("B") + "、" + M("C") + "，弦 " + M("AB") + " 不通過圓心，不是直徑（見圖）。"
        claim = "小安說：「" + M(AN("ACB") + "=90" + DEG) + "。」"
        expl = "只有對直徑的圓周角才一定是直角；" + M("AB") + " 不是直徑，所以 " + M(AN("ACB")) + " 不是直角，說法不正確。"
    cv.seg(pp["A"], pp["C"], "AC")
    cv.seg(pp["C"], pp["B"], "CB")
    cv.pt("O", O0, vec=(0.7, -0.7))
    _lab_all(cv, pp)
    svg, H = _fig(cv)
    stem = "\n".join([base + claim, "小安的說法是否正確？"])
    return _task(stem, [py("小安的說法是否正確？", truth)], [expl], svg, H, {"variant": variant, "truth": truth})


def b22(rng, seed):
    r1 = rng.randint(3, 6)
    r2 = r1 + rng.randint(2, 4)
    th = rng.choice(range(30, 151, 10))
    fr = Frame(rng)
    k = r1 / float(r2)
    cv = Canvas()
    cv.circle(O0, 1.0, "outer")
    cv.circle(O0, k, "inner")
    A, B, C, D = fr.pt(O0, k, 0), fr.pt(O0, k, th), fr.pt(O0, 1.0, 0), fr.pt(O0, 1.0, th)
    cv.seg(O0, C, "OC")
    cv.seg(O0, D, "OD")
    cv.pt("O", O0, vec=(0.7, -0.7))
    cv.pt("A", A, vec=fr.tang(0, -1))
    cv.pt("B", B, vec=fr.tang(th, 1))
    cv.pt("C", C, away=O0)
    cv.pt("D", D, away=O0)
    svg, H = _fig(cv)
    L = Fraction(r2 * th, 180)
    ans = L * r1 / r2
    stem = "\n".join(["同心圓的圓心為 " + M("O") + "，大圓半徑為 " + M(str(r2)) + "，小圓半徑為 " + M(str(r1)) + "。射線 " + M("OC") + "、" + M("OD") + " 分別交小圓於 " + M("A") + "、" + M("B") +
                      "，交大圓於 " + M("C") + "、" + M("D") + "（見圖）。大圓上劣弧 " + M(AR("CD")) + " 的弧長為 " + M(pi_tex(L)) + "。",
                      "求小圓上劣弧 " + M(AR("AB")) + " 的弧長（以 " + M("\\pi") + " 表示）。"])
    sol = ["同圓心角下，弧長與半徑成正比：" + M(AR("AB") + ":" + AR("CD") + "=%d:%d" % (r1, r2)),
           M(AR("AB") + "=" + pi_tex(L) + "\\times\\frac{%d}{%d}=%s" % (r1, r2, pi_tex(ans)))]
    return _task(stem, [pe("小圓劣弧 AB 的弧長（以 π 表示）", ans)], sol, svg, H, {"r1": r1, "r2": r2, "L": L})


def b23(rng, seed):
    h = rng.randint(10, 40)
    g = rng.randint(10, 80 - h)
    e = 180 - 2 * (g + h)
    bpos = 180 - 2 * h
    fr = Frame(rng)
    cv = Canvas()
    cv.circle(O0, 1.0)
    T = {"D": 0, "E": e, "B": bpos, "C": 180, "A": 360 - 2 * h}
    pp = dict((n, fr.pt(O0, 1.0, t)) for n, t in T.items())
    for s in ("AB", "CD", "EA", "EB", "ED", "DB"):
        cv.seg(pp[s[0]], pp[s[1]], s)
    cv.pt("O", O0, vec=U(fr.a(90)))
    _lab_all(cv, pp)
    svg, H = _fig(cv)
    stem = "\n".join(["" + M("AB") + "、" + M("CD") + " 都是圓 " + M("O") + " 的直徑，" + M("D") + "、" + M("E") + "、" + M("B") + "、" + M("C") + "、" + M("A") + " 五點沿圓周依序排列（見圖）。已知 " +
                      M(AN("EAB") + "=" + dg(g)) + "，" + M(AN("DBA") + "=" + dg(h)) + "。（弧皆指劣弧）",
                      "(1) 求 " + M(AR("AD")) + " 的度數", "(2) 求 " + M(AN("EDB")) + " 的度數",
                      "(3) 求 " + M(AR("DE")) + " 的度數", "(4) 求 " + M(AN("EDC")) + " 的度數"])
    sol = [M(AR("AD") + "=2" + AN("DBA") + "=" + dg(2 * h)) + "。", M(AN("EDB") + "=" + AN("EAB") + "=" + dg(g)) + "（同對 " + M(AR("EB")) + "）。",
           M(AR("DE") + "=180" + DEG + "-" + AR("AD") + "-" + AR("EB") + "=" + dg(e)) + "。",
           M(AN("EDC") + "=\\frac{1}{2}" + AR("EC") + "=" + dg(g + h)) + "。"]
    parts = [pn("劣弧 AD 的度數（度）", 2 * h), pn("∠EDB 的度數（度）", g), pn("劣弧 DE 的度數（度）", e), pn("∠EDC 的度數（度）", g + h)]
    return _task(stem, parts, sol, svg, H, {"g": g, "h": h, "e": e})


def b24(rng, seed):
    th = rng.choice(range(40, 171, 2))
    f = rng.choice([0.4, 0.5, 0.6])
    fr = Frame(rng)
    cv = Canvas()
    cv.circle(O0, 1.0)
    pp = {"A": fr.pt(O0, 1.0, 0), "C": fr.pt(O0, 1.0, th), "B": fr.pt(O0, 1.0, th + (360 - th) * f)}
    cv.seg(O0, pp["A"], "OA")
    cv.seg(O0, pp["C"], "OC")
    cv.seg(pp["B"], pp["A"], "BA")
    cv.seg(pp["B"], pp["C"], "BC")
    cv.pt("O", O0, vec=U(fr.a(th / 2.0 + 180)))
    _lab_all(cv, pp)
    svg, H = _fig(cv)
    stem = "\n".join(["圓 " + M("O") + " 中，" + M(AN("AOC") + "=" + dg(th)) + "（小於 " + M("180" + DEG) + " 的圓心角），" + M("B") + " 在優弧 " + M(AR("AC")) + " 上（見圖）。",
                      "(1) 求劣弧 " + M(AR("AC")) + " 的度數", "(2) 求 " + M(AN("ABC")) + " 的度數"])
    sol = ["劣弧 " + M(AR("AC")) + " 的度數等於圓心角：" + M(dg(th)) + "。", M(AN("ABC") + "=\\frac{1}{2}\\times" + dg(th) + "=" + dg(Fraction(th, 2))) + "。"]
    return _task(stem, [pn("劣弧 AC 的度數（度）", th), pn("∠ABC 的度數（度）", Fraction(th, 2))], sol, svg, H, {"theta": th})


def b25(rng, seed):
    m = rng.choice(range(40, 141, 2))
    td = rng.choice([100, 90, 80, 70, 60, 50])
    fr = Frame(rng)
    cv = Canvas()
    cv.circle(O0, 1.0)
    pp = {"A": fr.pt(O0, 1.0, 270 - m / 2.0), "B": fr.pt(O0, 1.0, 270 + m / 2.0), "C": fr.pt(O0, 1.0, 180), "D": fr.pt(O0, 1.0, td)}
    cv.seg(pp["A"], pp["B"], "AB")
    cv.seg(O0, pp["C"], "OC")
    cv.pt("O", O0, vec=U(fr.a(270)))
    _lab_all(cv, pp)
    svg, H = _fig(cv)
    ans = 270 - Fraction(m, 2)
    stem = "\n".join(["圓 " + M("O") + " 中，弦 " + M("AB") + " 平行半徑 " + M("OC") + "（" + M("C") + " 在靠近 " + M("A") + " 的一側），劣弧 " + M(AR("AB")) + " 的度數為 " + M(dg(m)) + "，" +
                      M("D") + " 在由 " + M("C") + " 經 " + M("D") + " 到 " + M("B") + " 的那一段長弧上（見圖）。",
                      "求優弧 " + M(AR("CDB")) + " 的度數（注意是優弧，不是劣弧）。"])
    sol = ["劣弧 " + M(AR("AC")) + " 為 " + M("\\frac{180-%d}{2}=%s" % (m, dg(Fraction(180 - m, 2)))) + "（" + M("AB\\parallel OC") + "，平行弦所夾的弧相等，且半圓 " + M("180" + DEG) + "）。",
           "劣弧 " + M(AR("CB") + "=360" + DEG + "-" + AR("CDB")) + "，所以優弧 " + M(AR("CDB") + "=180" + DEG + "+\\frac{180-%d}{2}=%s" % (m, dg(ans))) + "。"]
    return _task(stem, [pn("優弧 CDB 的度數（度）", ans)], sol, svg, H, {"m": m, "td": td})


def b26(rng, seed):
    chosen = None
    for _ in range(600):
        p = rng.choice(range(30, 121, 10))
        q = rng.choice(range(30, 121, 10))
        r = rng.choice(range(30, 121, 10))
        s = 360 - p - q - r
        if s < 30 or s > 170 or s - q < 30 or p - r < 30:
            continue
        fr = Frame(rng)
        pp = {"A": fr.pt(O0, 1.0, 0), "B": fr.pt(O0, 1.0, p), "C": fr.pt(O0, 1.0, p + q), "D": fr.pt(O0, 1.0, p + q + r)}
        t1, u1, E = _inter(pp["A"], pp["B"], pp["D"], pp["C"])
        t2, u2, F = _inter(pp["A"], pp["D"], pp["B"], pp["C"])
        if t1 > 1.05 and u1 > 1.05 and t2 > 1.05 and u2 > 1.05 and max(abs(E[0]), abs(E[1]), abs(F[0]), abs(F[1])) <= 3.2:
            chosen = (p, q, r, s, fr, pp, E, F)
            break
    if chosen is None:
        p, q, r, s = 110, 40, 50, 160
        fr = Frame(rng)
        pp = {"A": fr.pt(O0, 1.0, 0), "B": fr.pt(O0, 1.0, p), "C": fr.pt(O0, 1.0, p + q), "D": fr.pt(O0, 1.0, p + q + r)}
        E = _inter(pp["A"], pp["B"], pp["D"], pp["C"])[2]
        F = _inter(pp["A"], pp["D"], pp["B"], pp["C"])[2]
        chosen = (p, q, r, s, fr, pp, E, F)
    p, q, r, s, fr, pp, E, F = chosen
    cv = Canvas()
    cv.circle(O0, 1.0)
    cv.seg(pp["A"], E, "AE")
    cv.seg(pp["D"], E, "DE")
    cv.seg(pp["A"], F, "AF")
    cv.seg(pp["B"], F, "BF")
    _lab_all(cv, pp)
    cv.pt("E", E, away=O0)
    cv.pt("F", F, away=O0)
    svg, H = _fig(cv, 330)
    A_ = Fraction(q + r, 2)
    F_ = Fraction(p - r, 2)
    E_ = 180 - 2 * A_ - F_
    stem = "\n".join(["圓內接四邊形 " + M("ABCD") + " 中，延長 " + M("AB") + "、" + M("DC") + " 相交於 " + M("E") + "，延長 " + M("AD") + "、" + M("BC") + " 相交於 " + M("F") + "（兩交點都在圓外，見圖）。已知 " +
                      M(AN("DAB") + "=" + dg(A_)) + "，" + M(AN("AFB") + "=" + dg(F_)) + "。",
                      "求 " + M(AN("AED")) + " 的度數。"])
    sol = ["圓內接四邊形 " + M(AN("DCB") + "=180" + DEG + "-" + AN("DAB") + "=" + dg(180 - A_)) + "。",
           "在 " + M("\\triangle ABF") + " 中，" + M(AN("ABC") + "=180" + DEG + "-" + AN("DAB") + "-" + AN("AFB")) + "；" + "在 " + M("\\triangle EBC") + " 中，" + M(AN("E") + "=180" + DEG + "-" + AN("EBC") + "-" + AN("ECB")) + "。",
           M(AN("E") + "=180" + DEG + "-2\\times" + dg(A_) + "-" + dg(F_) + "=" + dg(E_))]
    return _task(stem, [pn("∠AED 的度數（度）", E_)], sol, svg, H, {"p": p, "q": q, "r": r, "s": s, "A": A_, "F": F_})


def b27(rng, seed):
    chosen = None
    for _ in range(2000):
        u = rng.choice(range(30, 111, 10))
        v = rng.choice(range(30, 111, 10))
        w = rng.choice(range(40, 121, 10))
        z = 360 - u - v - w
        if abs(u - v) >= 30 and z >= 30:
            chosen = (u, v, w, z)
            break
    if chosen is None:
        chosen = (30, 90, 60, 180)
    u, v, w, z = chosen
    fr = Frame(rng)
    cv = Canvas()
    cv.circle(O0, 1.0)
    pp = {"A": fr.pt(O0, 1.0, 0), "C": fr.pt(O0, 1.0, u), "B": fr.pt(O0, 1.0, u + w), "D": fr.pt(O0, 1.0, u + w + v)}
    for e in ("AB", "CD", "AC", "BD"):
        cv.seg(pp[e[0]], pp[e[1]], e)
    Pp = _inter(pp["A"], pp["B"], pp["C"], pp["D"])[2]
    _lab_all(cv, pp)
    cv.pt("P", Pp, vec=(0.5, 0.9))
    svg, H = _fig(cv)
    first = rng.choice((1, 2))
    l1, a1 = mc(rng, "同一個圓中，" + M(AN("CAB")) + " 與 " + M(AN("CDB")) + " 都是對同一條弧 " + M(AR("CB")) + " 的圓周角，同弧所對的圓周角相等",
                ["因為 " + M(AN("CAB")) + " 與 " + M(AN("CDB")) + " 是對頂角，所以相等",
                 "因為 " + M(AN("CAB")) + " 與 " + M(AN("CDB")) + " 都是圓心角，圓心角一定相等"])
    l2, a2 = mc(rng, "對頂角本來就相等；圓內兩弦的夾角 " + M(AN("APC") + "=\\frac{1}{2}(" + AR("AC") + "+" + AR("BD") + ")") + "，只能決定兩弧的和，無法單獨決定 " + M(AR("AC")) + " 與 " + M(AR("BD")) + " 的大小關係",
                ["" + M("P") + " 在圓內，對頂角相等就表示它們所對的弧相等，所以推論成立",
                 "因為 " + M(AN("APC")) + " 是圓周角，等於 " + M(AR("AC")) + " 的一半，" + M(AN("BPD")) + " 等於 " + M(AR("BD")) + " 的一半，所以兩弧相等"])
    claims = {
        1: ("圖中 " + M(AN("CAB") + "=" + AN("CDB")) + "。", True, l1, a1),
        2: ("圖中弦 " + M("AB") + "、" + M("CD") + " 相交於圓內一點 " + M("P") + "。因為 " + M(AN("APC") + "=" + AN("BPD")) + "（對頂角），所以 " + M(AR("AC") + "=" + AR("BD")) + "（皆為劣弧）。", False, l2, a2),
    }
    order = [first, 3 - first]
    names = ["一", "二"]
    lines = ["圓上四點 " + M("A") + "、" + M("C") + "、" + M("B") + "、" + M("D") + " 依序排列，弦 " + M("AB") + "、" + M("CD") + " 相交於 " + M("P") + "（見圖）。判斷下列兩個敘述是否成立，並選出理由。"]
    parts = []
    sol = []
    for i, c in enumerate(order):
        text, truth, opts, letter = claims[c]
        lines.append("敘述" + names[i] + "：" + text)
        lines.append("敘述" + names[i] + " 是否成立？理由選項：")
        lines += opts
        parts.append(py("敘述" + names[i] + " 是否成立？", truth))
        parts.append(pm("敘述" + names[i] + " 的理由選項", letter))
        sol.append("敘述" + names[i] + "：" + ("成立（同弧圓周角相等）。" if truth else "不成立（對頂角相等不能推得兩弧相等）。"))
    return _task("\n".join(lines), parts, sol, svg, H, {"first": first, "u": u, "v": v, "w": w, "z": z})


_BUILDERS = {1: b01, 2: b02, 3: b03, 4: b04, 5: b05, 6: b06, 7: b07, 8: b08, 9: b09, 10: b10, 11: b11, 12: b12, 13: b13,
             14: b14, 15: b15, 16: b16, 17: b17, 18: b18, 19: b19, 20: b20, 21: b21, 22: b22, 23: b23, 24: b24, 25: b25,
             26: b26, 27: b27}


# ------------------------------------------------------------------- public API
def _seed(seed):
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed must be an int")
    return seed


def _op(domain_operation):
    if domain_operation not in OPS:
        raise ValueError("unknown domain_operation: %r" % (domain_operation,))
    return OPS[domain_operation]


def _make(domain_operation, seed):
    meta = _op(domain_operation)
    seed = _seed(seed)
    rng = random.Random("%s|%s|%d" % (_RAW_DOMAIN_KEY, domain_operation, seed))
    t = _BUILDERS[meta["order"]](rng, seed)
    kinds = [p["kind"] for p in t["parts"]]
    if kinds != [f["mode"] for f in meta["fields"]]:
        raise AssertionError("part kinds do not match contract for %s" % domain_operation)
    return t


def scene(domain_operation, seed):
    """Internal geometry givens (for independent tests); not part of the payload."""
    return dict(_make(domain_operation, seed)["scene"])


def _part_spec(i, p):
    key = "part_%d" % (i + 1)
    k = p["kind"]
    d = {"key": key, "label": p["label"], "mode": k}
    if k == "number":
        d.update(checker="rational_checker", checker_key="rational_checker", equivalence_type="numeric_equivalence", input_type="number")
    elif k == "expression":
        d.update(checker="expression_checker", checker_key="expression_checker", equivalence_type="algebraic_equivalence", input_type="expression")
    else:
        d.update(checker="text_short_checker", checker_key="text_short_checker", equivalence_type="normalized_string", input_type="select",
                 choices=["是", "否"] if k == "yes_no" else ["A", "B", "C"])
    return d


def _payload(domain_operation, seed, order_hint=None):
    meta = _op(domain_operation)
    t = _make(domain_operation, seed)
    parts = [_part_spec(i, p) for i, p in enumerate(t["parts"])]
    answer = dict(("part_%d" % (i + 1), p["answer"]) for i, p in enumerate(t["parts"]))
    shown = "；".join("(%d) %s" % (i + 1, p["answer"]) for i, p in enumerate(t["parts"]))
    out = {
        "question_text": t["stem"],
        "question": t["stem"],
        "correct_answer": dict(answer),
        "answer": answer,
        "answer_type": "multi_part",
        "presentation_mode": "multiple_inputs",
        "component_id": meta["source_anchor_id"],
        "problem_type_id": domain_operation,
        "source_kind": meta["source_kind"],
        "stage": meta["stage"],
        "assessment_position": meta["assessment_position"],
        "skill_id": meta["skill_id"],
        "variation_available": True,
        "handwriting_allowed": True,
        "answer_contract": {"answer_type": "multi_part", "checker": "multi_part_answer_checker", "parts": parts},
        "reference_solution": list(t["solution"]),
        "domain_operation": domain_operation,
        "givens": {"seed": seed, "source_anchor_id": meta["source_anchor_id"]},
    }
    if order_hint is not None:
        out["matrix_order"] = order_hint
    if t["svg"]:
        url = "data:image/svg+xml;base64," + base64.b64encode(t["svg"].encode("utf-8")).decode("ascii")
        out["image"] = url
        out["visual"] = {"type": "svg", "image_data_url": url, "width": 390, "height": t["height"], "responsive": True,
                         "panels": t["panels"], "alt": "與題意相符的圓形示意圖，未標示任何待求的角度或弧度"}
    return out


def build(*, seed, domain_operation, constraints=None):
    if constraints is not None and not isinstance(constraints, dict):
        raise TypeError("constraints must be a dict or None")
    meta = _op(domain_operation)
    t = _make(domain_operation, seed)
    return {
        "domain_operation": domain_operation,
        "answer": dict(("part_%d" % (i + 1), p["answer"]) for i, p in enumerate(t["parts"])),
        "givens": {"seed": seed, "source_anchor_id": meta["source_anchor_id"]},
    }


def validate(envelope, *, constraints=None):
    """Rebuild deterministically; return True if identical, else raise ValueError."""
    try:
        expected = build(seed=envelope["givens"]["seed"], domain_operation=envelope["domain_operation"], constraints=constraints)
        got = dict((k, envelope[k]) for k in ("domain_operation", "answer", "givens"))
    except (KeyError, TypeError, AttributeError, ValueError) as exc:
        raise ValueError("malformed envelope: %s" % exc)
    if got != expected:
        raise ValueError("envelope does not match deterministic rebuild (tampered answer/seed/anchor/op)")
    return True


def generate_by_order(order, seed):
    if order not in _BY_ORDER:
        raise ValueError("unknown order: %r" % (order,))
    return _payload(_BY_ORDER[order], seed, order_hint=order)


def adapt(matrix, *, domain_operation, **_):
    _op(domain_operation)

    def generate(order, seed):
        return _payload(domain_operation, seed, order_hint=order)

    return generate


SCOPE=('junior_high', '數學3上', '2 圓', '2-2 圓心角、圓周角與弧的關係')
DOMAIN_KEY='junior_high.kangxuan_3up_22_circle_angles_and_arcs'
FORMAL={v["operation"]:v for v in ({'order': 1, 'operation': 'junior_kx_3up_22_src01', 'skill_id': 'jh_數學3上_RelationshipBetweenCentralAngleAndArc', 'source_anchor_id': 'junior_high_math_jh_3_up_2-2_example_001_001', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'expression', 'number', 'expression')}, {'order': 2, 'operation': 'junior_kx_3up_22_src02', 'skill_id': 'jh_數學3上_RelationshipBetweenCentralAngleAndArc', 'source_anchor_id': 'junior_high_math_jh_3_up_2-2_in_class_practice_001_002', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('expression',)}, {'order': 3, 'operation': 'junior_kx_3up_22_src03', 'skill_id': 'jh_數學3上_RelationshipBetweenCentralAngleAndArc', 'source_anchor_id': 'junior_high_math_jh_3_up_2-2_example_002_003', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 4, 'operation': 'junior_kx_3up_22_src04', 'skill_id': 'jh_數學3上_RelationshipBetweenCentralAngleAndArc', 'source_anchor_id': 'junior_high_math_jh_3_up_2-2_in_class_practice_002_004', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'yes_no', 'A_B_C')}, {'order': 5, 'operation': 'junior_kx_3up_22_src05', 'skill_id': 'jh_數學3上_RelationshipBetweenCentralAngleAndArc', 'source_anchor_id': 'junior_high_math_jh_3_up_2-2_example_003_005', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 6, 'operation': 'junior_kx_3up_22_src06', 'skill_id': 'jh_數學3上_RelationshipBetweenCentralAngleAndArc', 'source_anchor_id': 'junior_high_math_jh_3_up_2-2_in_class_practice_003_006', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 7, 'operation': 'junior_kx_3up_22_src07', 'skill_id': 'jh_數學3上_InscribedAngleParallelChordsAndCyclicQuadrilateral', 'source_anchor_id': 'junior_high_math_jh_3_up_2-2_example_004_007', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 8, 'operation': 'junior_kx_3up_22_src08', 'skill_id': 'jh_數學3上_InscribedAngleParallelChordsAndCyclicQuadrilateral', 'source_anchor_id': 'junior_high_math_jh_3_up_2-2_in_class_practice_004_008', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number')}, {'order': 9, 'operation': 'junior_kx_3up_22_src09', 'skill_id': 'jh_數學3上_InscribedAngleParallelChordsAndCyclicQuadrilateral', 'source_anchor_id': 'junior_high_math_jh_3_up_2-2_example_005_009', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 10, 'operation': 'junior_kx_3up_22_src10', 'skill_id': 'jh_數學3上_InscribedAngleParallelChordsAndCyclicQuadrilateral', 'source_anchor_id': 'junior_high_math_jh_3_up_2-2_in_class_practice_005_010', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number')}, {'order': 11, 'operation': 'junior_kx_3up_22_src11', 'skill_id': 'jh_數學3上_InscribedAngleParallelChordsAndCyclicQuadrilateral', 'source_anchor_id': 'junior_high_math_jh_3_up_2-2_example_006_011', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 12, 'operation': 'junior_kx_3up_22_src12', 'skill_id': 'jh_數學3上_InscribedAngleParallelChordsAndCyclicQuadrilateral', 'source_anchor_id': 'junior_high_math_jh_3_up_2-2_in_class_practice_006_012', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 13, 'operation': 'junior_kx_3up_22_src13', 'skill_id': 'jh_數學3上_InscribedAngleParallelChordsAndCyclicQuadrilateral', 'source_anchor_id': 'junior_high_math_jh_3_up_2-2_in_class_practice_007_013', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 14, 'operation': 'junior_kx_3up_22_src14', 'skill_id': 'jh_數學3上_InscribedAngleParallelChordsAndCyclicQuadrilateral', 'source_anchor_id': 'junior_high_math_jh_3_up_2-2_example_007_014', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 15, 'operation': 'junior_kx_3up_22_src15', 'skill_id': 'jh_數學3上_InscribedAngleParallelChordsAndCyclicQuadrilateral', 'source_anchor_id': 'junior_high_math_jh_3_up_2-2_in_class_practice_008_015', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 16, 'operation': 'junior_kx_3up_22_src16', 'skill_id': 'jh_數學3上_InscribedAngleParallelChordsAndCyclicQuadrilateral', 'source_anchor_id': 'junior_high_math_jh_3_up_2-2_example_008_016', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 17, 'operation': 'junior_kx_3up_22_src17', 'skill_id': 'jh_數學3上_InscribedAngleParallelChordsAndCyclicQuadrilateral', 'source_anchor_id': 'junior_high_math_jh_3_up_2-2_in_class_practice_009_017', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 18, 'operation': 'junior_kx_3up_22_src18', 'skill_id': 'jh_數學3上_RelationshipBetweenCentralAngleAndArc', 'source_anchor_id': 'junior_high_math_jh_3_up_2-2_in_class_practice_010_018', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 19, 'operation': 'junior_kx_3up_22_src19', 'skill_id': 'jh_數學3上_InscribedAngleParallelChordsAndCyclicQuadrilateral', 'source_anchor_id': 'junior_high_math_jh_3_up_2-2_in_class_practice_011_019', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 20, 'operation': 'junior_kx_3up_22_src20', 'skill_id': 'jh_數學3上_InscribedAngleParallelChordsAndCyclicQuadrilateral', 'source_anchor_id': 'junior_high_math_jh_3_up_2-2_in_class_practice_012_020', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 21, 'operation': 'junior_kx_3up_22_src21', 'skill_id': 'jh_數學3上_InscribedAngleParallelChordsAndCyclicQuadrilateral', 'source_anchor_id': 'junior_high_math_jh_3_up_2-2_in_class_practice_013_021', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 22, 'operation': 'junior_kx_3up_22_src22', 'skill_id': 'jh_數學3上_RelationshipBetweenCentralAngleAndArc', 'source_anchor_id': 'junior_high_math_jh_3_up_2-2_exercise_001_022', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 1, 'grading': 'objective', 'modes': ('expression',)}, {'order': 23, 'operation': 'junior_kx_3up_22_src23', 'skill_id': 'jh_數學3上_InscribedAngleParallelChordsAndCyclicQuadrilateral', 'source_anchor_id': 'junior_high_math_jh_3_up_2-2_exercise_002_023', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 2, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'number')}, {'order': 24, 'operation': 'junior_kx_3up_22_src24', 'skill_id': 'jh_數學3上_InscribedAngleParallelChordsAndCyclicQuadrilateral', 'source_anchor_id': 'junior_high_math_jh_3_up_2-2_exercise_003_024', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 3, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 25, 'operation': 'junior_kx_3up_22_src25', 'skill_id': 'jh_數學3上_InscribedAngleParallelChordsAndCyclicQuadrilateral', 'source_anchor_id': 'junior_high_math_jh_3_up_2-2_exercise_004_025', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 4, 'grading': 'objective', 'modes': ('number',)}, {'order': 26, 'operation': 'junior_kx_3up_22_src26', 'skill_id': 'jh_數學3上_InscribedAngleParallelChordsAndCyclicQuadrilateral', 'source_anchor_id': 'junior_high_math_jh_3_up_2-2_exercise_005_026', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 5, 'grading': 'objective', 'modes': ('number',)}, {'order': 27, 'operation': 'junior_kx_3up_22_src27', 'skill_id': 'jh_數學3上_InscribedAngleParallelChordsAndCyclicQuadrilateral', 'source_anchor_id': 'junior_high_math_jh_3_up_2-2_exercise_006_027', 'source_kind': 'challenge', 'stage': 'assessment', 'assessment_position': 6, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'yes_no', 'A_B_C')})}
# Host integration: metadata derived from exact abstract contract, no raw source.
import json as _host_json
import re as _host_re
import base64 as _host_b64
import hashlib as _host_sha
import random as _host_random
_raw_generate=globals().get("generate") or globals().get("generate_by_order")
_raw_build=build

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
    payload=_raw_generate(order,seed) if _raw_generate is not None else _raw_build(seed=seed,domain_operation=row["operation"])
    if payload["component_id"]!=anchor(order) or payload["skill_id"]!=skill_for(order) or payload["problem_type_id"]!=row["operation"]:raise ValueError("source_binding_mismatch")
    parts=payload["answer_contract"]["parts"]
    if len(parts)!=len(row["modes"]):raise ValueError("part_count_mismatch")
    for part,mode in zip(parts,row["modes"]):
        part["mode"]=mode;part["label"]=_host_tex(part["label"])
        if "choices" not in part:part["input_type"]="number" if mode=="number" else "text"
    stem=_host_tex(payload["question_text"])
    payload.update(question=stem,question_text=stem,domain_key=DOMAIN_KEY,source_kind=row["stage"],stage=row["stage"],assessment_position=row["assessment_position"],source_order=order,grading=row["grading"],reference_visibility="after_grade",input_mapping={p["key"]:p["label"] for p in parts},visual_spec=None)
    payload["reference_solution"]=[_host_tex(t) if isinstance(t,str) else t for t in payload["reference_solution"]]
    payload["answer_contract"].update(grading=row["grading"],presentation_mode="multiple_inputs")
    visual=payload.pop("visual",None) or {}
    uri=payload.pop("image",None) or visual.get("data_url") or visual.get("image")
    for key in ("svg","givens","params","problem_data","generation_fingerprint","contract_source_kind","order","debug"):
        payload.pop(key,None)
    if uri:
        from core.junior_generated_visual import data_url
        if not uri.startswith("data:image/svg+xml;base64,"):raise ValueError("unexpected_generated_visual")
        svg=_host_b64.b64decode(uri.split(",",1)[1],validate=True).decode("utf8")
        payload["image_base64"]=data_url([{"svg":svg}])
        payload["visual_spec"]={"kind":"image","placement":"stem","handwriting_allowed":True,"alt":visual.get("alt","本題原創示意圖")}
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
