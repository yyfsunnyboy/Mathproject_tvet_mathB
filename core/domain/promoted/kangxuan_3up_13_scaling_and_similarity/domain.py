# -*- coding: utf-8 -*-
"""Isolated Gencode V3 candidate for junior 3-up 1-3 scaling and similarity.
Not release approval. Standard library only."""
import base64
import math
import random
from decimal import Decimal
from fractions import Fraction as F
from xml.sax.saxutils import escape

_RAW_DOMAIN_KEY = "junior_kangxuan_3up_13_scaling_and_similarity"
SK_S = "jh_數學3上_ScalingFigures"
SK_P = "jh_數學3上_SimilarPolygons"
SK_T = "jh_數學3上_TriangleSimilarityProperties"
_AP = "junior_high_math_jh_3_up_1-3_"

# order, skill, anchor tail, source_kind, stage, position, modes (N number, Y yes_no, A A_B_C)
_T = [
    (1, SK_S, "in_class_practice_001_001", "in_class_practice", "advanced", None, "AN"),
    (2, SK_S, "example_001_002", "textbook_example", "basic", None, "AA"),
    (3, SK_S, "example_002_003", "textbook_example", "basic", None, "NN"),
    (4, SK_S, "in_class_practice_002_004", "in_class_practice", "advanced", None, "ANN"),
    (5, SK_P, "in_class_practice_003_005", "in_class_practice", "advanced", None, "YYYYA"),
    (6, SK_P, "example_003_006", "textbook_example", "basic", None, "YAYA"),
    (7, SK_P, "in_class_practice_004_007", "in_class_practice", "advanced", None, "YA"),
    (8, SK_P, "example_004_008", "textbook_example", "basic", None, "NNN"),
    (9, SK_P, "in_class_practice_005_009", "in_class_practice", "advanced", None, "NN"),
    (10, SK_T, "in_class_practice_006_010", "thinking", "advanced", None, "YA"),
    (11, SK_T, "example_005_011", "textbook_example", "basic", None, "YAN"),
    (12, SK_T, "in_class_practice_007_012", "in_class_practice", "advanced", None, "YAN"),
    (13, SK_T, "example_006_013", "textbook_example", "basic", None, "YAN"),
    (14, SK_T, "in_class_practice_008_014", "in_class_practice", "advanced", None, "YAN"),
    (15, SK_T, "in_class_practice_009_015", "thinking", "advanced", None, "YA"),
    (16, SK_T, "in_class_practice_010_016", "thinking", "advanced", None, "YA"),
    (17, SK_T, "example_007_017", "textbook_example", "basic", None, "YAA"),
    (18, SK_T, "in_class_practice_011_018", "in_class_practice", "advanced", None, "YYY"),
    (19, SK_S, "in_class_practice_012_019", "concept_check", "basic", None, "Y"),
    (20, SK_P, "in_class_practice_013_020", "concept_check", "basic", None, "Y"),
    (21, SK_P, "in_class_practice_014_021", "concept_check", "basic", None, "Y"),
    (22, SK_T, "in_class_practice_015_022", "concept_check", "basic", None, "Y"),
    (23, SK_S, "exercise_001_023", "section_assessment", "assessment", 1, "AN"),
    (24, SK_P, "exercise_002_024", "section_assessment", "assessment", 2, "N"),
    (25, SK_T, "exercise_003_025", "section_assessment", "assessment", 3, "AAAAAA"),
    (26, SK_T, "exercise_004_026", "section_assessment", "assessment", 4, "YAN"),
    (27, SK_T, "exercise_005_027", "section_assessment", "assessment", 5, "YAN"),
    (28, SK_T, "exercise_006_028", "challenge", "assessment", 6, "YAYA"),
]
OPS = {}
ORDER_OP = {}
for _o, _sk, _an, _kd, _st, _ps, _md in _T:
    _name = "junior_kx_3up_13_src%02d" % _o
    OPS[_name] = {"order": _o, "skill": _sk, "anchor": _AP + _an, "kind": _kd,
                  "stage": _st, "pos": _ps, "modes": _md}
    ORDER_OP[_o] = _name
VISUAL_ORDERS = {1, 2, 3, 5, 7, 8, 9, 11, 12, 13, 14, 17, 18, 23, 24, 25, 26, 27}
_GEN = {}


def _reg(order):
    def deco(fn):
        _GEN[order] = fn
        return fn
    return deco


def _rng(op, seed):
    return random.Random("%s|%s|%s" % (_RAW_DOMAIN_KEY, op, seed))


# ---------- text helpers ----------
def fs(x):
    return str(F(x))


def jv(x):
    x = F(x)
    return int(x) if x.denominator == 1 else str(x)


def numtxt(x):
    x = F(x)
    sign = "-" if x < 0 else ""
    x = abs(x)
    if x.denominator == 1:
        return sign + str(x.numerator)
    t = x.denominator
    while t % 2 == 0:
        t //= 2
    while t % 5 == 0:
        t //= 5
    if t == 1:
        return sign + format(Decimal(x.numerator) / Decimal(x.denominator), "f")
    return sign + "\\dfrac{%d}{%d}" % (x.numerator, x.denominator)


def M(s):
    return "\\(" + s + "\\)"


def Mn(x):
    return M(numtxt(x))


def eq(lhs, v):
    return M("%s=%s" % (lhs, numtxt(v)))


def ang(name):
    return M("\\angle " + name)


def angeq(name, v):
    return M("\\angle %s=%s^\\circ" % (name, numtxt(v)))


def deg(v):
    return M(numtxt(v) + "^\\circ")


def tri(name):
    return M("\\triangle " + name)


def _opts(rng, correct, wrongs):
    o = [correct] + list(wrongs)
    rng.shuffle(o)
    return o, "ABC"[o.index(correct)]


def _P(mode, label, prompt, answer, options=None):
    return {"mode": mode, "label": label, "prompt": prompt, "answer": answer, "options": options}


def YN(label, prompt, flag):
    return _P("Y", label, prompt + "（選「是」或「否」）", "是" if flag else "否")


def NUM(label, prompt, value):
    return _P("N", label, prompt + "（可用整數、分數或小數作答）", fs(value))


def ABC(label, prompt, options, letter):
    return _P("A", label, prompt, letter, options)


def dil(O, P, k):
    return (O[0] + F(k) * (P[0] - O[0]), O[1] + F(k) * (P[1] - O[1]))


# ---------- svg ----------
class Canvas:
    def __init__(self, w, h, desc):
        self.w, self.h, self.desc, self.el = w, h, desc, []

    def line(self, p, q, stroke="#334155", width=2, dash=None):
        d = ' stroke-dasharray="%s"' % dash if dash else ""
        self.el.append('<line x1="%.5f" y1="%.5f" x2="%.5f" y2="%.5f" stroke="%s" stroke-width="%s"%s stroke-linecap="round"/>'
                       % (p[0], p[1], q[0], q[1], stroke, width, d))

    def poly(self, pts, stroke="#334155", width=2, fill="none", dash=None, close=True):
        tag = "polygon" if close else "polyline"
        d = ' stroke-dasharray="%s"' % dash if dash else ""
        ps = " ".join("%.5f,%.5f" % (x, y) for x, y in pts)
        self.el.append('<%s points="%s" fill="%s" stroke="%s" stroke-width="%s"%s stroke-linejoin="round"/>'
                       % (tag, ps, fill, stroke, width, d))

    def circle(self, p, r=3.5, fill="#0f172a"):
        self.el.append('<circle cx="%.5f" cy="%.5f" r="%s" fill="%s"/>' % (p[0], p[1], r, fill))

    def rect(self, x, y, w, h, stroke="#64748b", width=1):
        self.el.append('<rect x="%.5f" y="%.5f" width="%.5f" height="%.5f" fill="none" stroke="%s" stroke-width="%s"/>'
                       % (x, y, w, h, stroke, width))

    def path(self, d, stroke="#dc2626", width=2):
        self.el.append('<path d="%s" fill="none" stroke="%s" stroke-width="%s"/>' % (d, stroke, width))

    def text(self, p, s, size=16, anchor="middle", weight="normal"):
        self.el.append('<text x="%.5f" y="%.5f" font-size="%s" text-anchor="%s" fill="#0f172a" font-family="sans-serif" font-weight="%s">%s</text>'
                       % (p[0], p[1], size, anchor, weight, escape(s)))

    def svg(self):
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="100%%" '
                'preserveAspectRatio="xMidYMid meet" role="img" aria-label="%s" style="max-width:%dpx;height:auto">%s</svg>'
                % (self.w, self.h, escape(self.desc, {'"': "&quot;"}), self.w, "".join(self.el)))


def make_fit(points, x0, y0, w, h, cap=None):
    xs = [float(p[0]) for p in points]
    ys = [float(p[1]) for p in points]
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
    dw, dh = max(maxx - minx, 1e-9), max(maxy - miny, 1e-9)
    sc = min(w / dw, h / dh)
    if cap:
        sc = min(sc, cap)
    ox, oy = x0 + (w - dw * sc) / 2, y0 + (h - dh * sc) / 2

    def f(p):
        return (ox + (float(p[0]) - minx) * sc, oy + (maxy - float(p[1])) * sc)
    f.sc = sc
    return f


def vlabel(cv, pt, cen, s, d=15, size=16):
    dx, dy = pt[0] - cen[0], pt[1] - cen[1]
    n = math.hypot(dx, dy) or 1.0
    cv.text((pt[0] + dx / n * d, pt[1] + dy / n * d + 5), s, size=size)


def centroid(pts):
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


def gap_label(cv, O, rays, s, d=18):
    angs = sorted(math.atan2(r[1] - O[1], r[0] - O[0]) for r in rays)
    best, mid = -1.0, 0.0
    for i, a in enumerate(angs):
        b = angs[i + 1] if i + 1 < len(angs) else angs[0] + 2 * math.pi
        if b - a > best:
            best, mid = b - a, a + (b - a) / 2
    cv.text((O[0] + d * math.cos(mid), O[1] + d * math.sin(mid) + 5), s)


def _unit(V, P):
    dx, dy = P[0] - V[0], P[1] - V[1]
    n = math.hypot(dx, dy) or 1.0
    return dx / n, dy / n


def arc(cv, V, U, W, r=18):
    a, b = _unit(V, U), _unit(V, W)
    p1 = (V[0] + a[0] * r, V[1] + a[1] * r)
    p2 = (V[0] + b[0] * r, V[1] + b[1] * r)
    sw = 1 if a[0] * b[1] - a[1] * b[0] > 0 else 0
    cv.path("M %.5f %.5f A %d %d 0 0 %d %.5f %.5f" % (p1[0], p1[1], r, r, sw, p2[0], p2[1]))


def rightmark(cv, V, U, W, s=11):
    a, b = _unit(V, U), _unit(V, W)
    p1 = (V[0] + a[0] * s, V[1] + a[1] * s)
    p2 = (p1[0] + b[0] * s, p1[1] + b[1] * s)
    p3 = (V[0] + b[0] * s, V[1] + b[1] * s)
    cv.poly([p1, p2, p3], stroke="#dc2626", width=1.5, close=False)


def chevron(cv, P, Q, size=6):
    mx, my = (P[0] + Q[0]) / 2, (P[1] + Q[1]) / 2
    ux, uy = _unit(P, Q)
    nx, ny = -uy, ux
    tip = (mx + ux * size / 2, my + uy * size / 2)
    w1 = (mx - ux * size / 2 + nx * size, my - uy * size / 2 + ny * size)
    w2 = (mx - ux * size / 2 - nx * size, my - uy * size / 2 - ny * size)
    cv.poly([w1, tip, w2], stroke="#dc2626", width=2, close=False)


def tri_sides(a, b, c):
    x = (a * a + c * c - b * b) / (2.0 * a)
    y = math.sqrt(max(c * c - x * x, 0.0))
    return [(0.0, 0.0), (float(a), 0.0), (x, y)]


def _grid_panel(cv, x0, y0, n, s, title, O, ghost=None, shape=None, closed=False, names=None):
    cv.text((x0, y0 - 8), title, size=16, anchor="start", weight="bold")
    for i in range(n + 1):
        cv.line((x0 + i * s, y0), (x0 + i * s, y0 + n * s), stroke="#cbd5e1", width=1)
        cv.line((x0, y0 + i * s), (x0 + n * s, y0 + i * s), stroke="#cbd5e1", width=1)
    cv.rect(x0, y0, n * s, n * s)

    def g(p):
        return (x0 + float(p[0]) * s, y0 + (n - float(p[1])) * s)
    if ghost:
        cv.poly([g(p) for p in ghost], stroke="#94a3b8", width=2, dash="5 4", close=closed)
    if shape:
        cv.poly([g(p) for p in shape], stroke="#2563eb", width=3.5, close=closed)
    cv.circle(g(O), 4.5, "#dc2626")
    if names and not any(nm=="O" for nm,_ in names):
        q=g(O);cv.text((q[0]-11,q[1]+15),"O")
    labelled_shape=[g(p) for nm,p in (names or []) if nm!="O"]
    center=centroid(labelled_shape) if labelled_shape else g(O)
    for nm, p in (names or []):
        q = g(p)
        cv.circle(q, 3.5)
        if nm=="O":
            cv.text((q[0]-11,q[1]+15),nm)
        else:
            dx,dy=q[0]-center[0],q[1]-center[1]
            length=math.hypot(dx,dy) or 1.
            lx,ly=q[0]+14*dx/length,q[1]+14*dy/length+5
            if ly<y0+3:lx,ly=q[0]+(15 if dx>=0 else -15),q[1]+12
            cv.text((lx,ly),nm)


def _grid_svg(O, orig, opts_by_letter, closed, names, desc):
    n, s, x0 = 12, 17, 48
    cv = Canvas(300, 28 + 4 * n * s + 3 * 44 + 16, desc)
    y = 28
    _grid_panel(cv, x0, y, n, s, "原圖", O, shape=orig, closed=closed, names=names)
    for L in "ABC":
        y += n * s + 44
        _grid_panel(cv, x0, y, n, s, "選項 " + L, O, ghost=orig, shape=opts_by_letter[L], closed=closed)
    return cv.svg()


def _poly_label_draw(cv, pts, names, f, color="#2563eb"):
    sp = [f(p) for p in pts]
    cv.poly(sp, stroke=color, width=3)
    cen = centroid(sp)
    for q, nm in zip(sp, names):
        vlabel(cv, q, cen, nm)
    return sp


def _pc(pts):
    return [[jv(c) for c in p] for p in pts]


@_reg(1)
def op01(rng):
    while True:
        d = rng.choice([2, 3, 4])
        a = rng.choice([x for x in range(1, d) if math.gcd(x, d) == 1])
        k = F(a, d)
        r = 4 // d
        O = (rng.randint(4, 8), rng.randint(4, 8))
        pts = [(i, j) for i in range(-r, r + 1) for j in range(-r, r + 1) if (i, j) != (0, 0)]
        wp, wq = rng.choice(pts), rng.choice(pts)
        if wp == wq:
            continue
        P = (O[0] + d * wp[0], O[1] + d * wp[1])
        Q = (O[0] + d * wq[0], O[1] + d * wq[1])
        good = [dil(O, P, k), dil(O, Q, k)]
        opp = [dil(O, P, -k), dil(O, Q, -k)]
        sh = rng.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
        shf = [(p[0] + sh[0], p[1] + sh[1]) for p in good]
        if len({frozenset(good), frozenset(opp), frozenset(shf)}) < 3:
            continue
        if not all(0 <= c <= 12 for seg in (good, opp, shf) for p in seg for c in p):
            continue
        break
    order = [0, 1, 2]
    rng.shuffle(order)
    cands = [good, opp, shf]
    by = {"ABC"[i]: cands[order[i]] for i in range(3)}
    letter = "ABC"[order.index(0)]
    intro = ("方格紙上有縮放中心 %s 與線段 PQ，其中 %s、%s。以 O 為中心、縮放比 %s（%s）作 PQ 的縮放圖形 P′Q′。圖中另列出三個選項的線段。"
             % (M("O(%d,%d)" % O), M("P(%d,%d)" % P), M("Q(%d,%d)" % Q), Mn(k), M("0<k<1")))
    opts = ["圖中標示「選項 %s」的線段" % L for L in "ABC"]
    parts = [ABC("選出 P′Q′", "哪一個選項的線段是 P′Q′？", opts, letter),
             NUM("P′ 的 x 坐標", "求 P′ 的 x 坐標", good[0][0])]
    svg = _grid_svg(O, [P, Q], by, False, [("O", O), ("P", P), ("Q", Q)], "縮放線段的方格圖與三個選項")
    return {"intro": intro, "parts": parts, "svg": svg,
            "data": {"grid": 12, "O": list(O), "P": list(P), "Q": list(Q), "k": fs(k),
                     "seg_options": {L: _pc(by[L]) for L in "ABC"}},
            "solution": ["P′ = O + k(P − O)，Q′ 同理，取兩點連線。", "P′ 的 x 坐標 = %s。" % fs(good[0][0])]}


@_reg(2)
def op02(rng):
    k = rng.choice([F(1, 2), F(2, 3), F(3, 2), F(2), F(3)])
    nm = rng.choice([("A", "B", "C"), ("P", "Q", "R"), ("X", "Y", "Z")])
    while True:
        A = (rng.randint(2, 4), rng.randint(1, 3))
        B = (rng.randint(7, 9), rng.randint(1, 3))
        C = (rng.randint(3, 6), rng.randint(6, 9))

        def cr(u, v):
            return u[0] * v[1] - u[1] * v[0]
        if cr((B[0] - A[0], B[1] - A[1]), (C[0] - A[0], C[1] - A[1])) == 0:
            continue
        if 0 in (cr(A, B), cr(B, C), cr(A, C)):
            continue
        break
    O = (0, 0)
    orig = [A, B, C]
    img = [(k * p[0], k * p[1]) for p in orig]
    f = make_fit([O] + orig + img, 34, 26, 292, 248)
    cv = Canvas(360, 300, "以 O 為中心的縮放：三角形與其縮放圖形")
    for p, q in zip(orig, img):
        far = p if abs(k) < 1 else q
        cv.line(f(O), f(far), stroke="#94a3b8", width=1.5, dash="4 4")
    cv.poly([f(p) for p in orig], stroke="#2563eb", width=3)
    cv.poly([f(p) for p in img], stroke="#16a34a", width=3)
    allp = [f(p) for p in orig + img]
    for q in allp:
        cv.circle(q, 3)
    Os = f(O)
    for p, s in zip(orig + img, [n for n in nm] + [n + "′" for n in nm]):
        vlabel(cv, f(p), Os, s, d=15)
    gap_label(cv, Os, allp, "O")
    t = "".join(nm)
    intro = ("%s 與其縮放圖形 %s 是以 O 為縮放中心、縮放比 %s 作出的（如圖），%s′、%s′、%s′ 分別對應 %s、%s、%s。"
             % (tri(t), tri("%s'%s'%s'" % nm), eq("k", k), nm[0], nm[1], nm[2], nm[0], nm[1], nm[2]))
    c1 = "O 與每一組對應點都在同一直線上，且 OA′:OA、OB′:OB、OC′:OC 都等於同一個縮放比 k；再由兩邊成比例且夾角相同，推得三組對應邊的比都等於同一個縮放比。"
    w1 = ["因為縮放時每一邊都增加（或減少）相同的長度，所以邊長的比相同。",
          "因為縮放前後兩個三角形的周長相等，所以對應邊的比相等。"]
    c2 = "三組對應邊的比都相等，由 SSS 相似可知兩個三角形相似，所以對應角相等，縮放不會改變角度。"
    w2 = ["因為 k 大於 1 時角會變大、k 小於 1 時角會變小，只是比例保持不變。",
          "因為縮放後對應邊長相等，所以對應角也相等。"]
    o1, l1 = _opts(rng, c1, w1)
    o2, l2 = _opts(rng, c2, w2)
    parts = [ABC("邊的比", "為什麼三組對應邊的比會相等？", o1, l1),
             ABC("角的關係", "為什麼對應角會相等（角度不變）？", o2, l2)]
    return {"intro": intro, "parts": parts, "svg": cv.svg(),
            "data": {"k": fs(k), "names": list(nm), "pts": [list(p) for p in orig]},
            "solution": ["對應點到 O 的距離都乘以同一個 k。", "三邊比相等，SSS 相似，所以對應角相等。"]}


def _regpoly(n, R=1.0):
    return [(R * math.cos(math.radians(-90 + 180.0 / n + 360.0 * i / n)),
             R * math.sin(math.radians(-90 + 180.0 / n + 360.0 * i / n))) for i in range(n)]


@_reg(3)
def op03(rng):
    n = rng.choice([3, 4, 5, 6, 8, 9, 10, 12])
    s = rng.randint(2, 12)
    k = rng.choice([F(1, 2), F(3, 2), F(2), F(3), F(2, 3), F(5, 2), F(3, 4), F(4, 3), F(5, 3)])
    pts = _regpoly(n)
    f = make_fit(pts, 40, 24, 280, 190)
    cv = Canvas(360, 270, "原來的正多邊形")
    sp = [f(p) for p in pts]
    cv.poly(sp, stroke="#2563eb", width=3)
    cv.text(((sp[0][0] + sp[-1][0]) / 2 if n > 2 else 180, max(q[1] for q in sp) + 24), "邊長 %d" % s)
    intro = ("如圖，正 %d 邊形的邊長為 %s。以正的縮放比 %s 將它縮放，得到的新圖形也是正 %d 邊形。"
             % (n, Mn(s), eq("k", k), n))
    parts = [NUM("縮放後的邊長", "求縮放後正多邊形的邊長", s * k),
             NUM("內角（度）", "求縮放後正多邊形每一個內角的度數（只填數字，不含單位）", F((n - 2) * 180, n))]
    return {"intro": intro, "parts": parts, "svg": cv.svg(),
            "data": {"n": n, "s": s, "k": fs(k)},
            "solution": ["新邊長 = 原邊長 × k。", "內角 = (n−2)×180°÷n，縮放不改變角度。"]}


@_reg(4)
def op04(rng):
    n = rng.choice([3, 4, 5, 6, 8, 9, 10, 12])
    s = rng.randint(2, 12)
    k = rng.choice([F(1, 2), F(3, 2), F(2), F(3), F(2, 3), F(5, 2), F(3, 4), F(4, 3), F(5, 3)])
    kt = Mn(k)
    c = "正 %d 邊形，每邊長為原來的 %s 倍，內角大小不變" % (n, kt)
    w = ["正 %d 邊形，每邊長為原來的 %s 倍，內角也變為原來的 %s 倍" % (n, kt, kt),
         "正 %d 邊形，每邊長為原來的 %s 倍，內角大小不變" % (n + 1, kt)]
    o, l = _opts(rng, c, w)
    intro = "一個正 %d 邊形的邊長為 %s，以正的縮放比 %s 縮放後得到新圖形。" % (n, Mn(s), eq("k", k))
    parts = [ABC("新圖形", "下列哪一個描述正確？", o, l),
             NUM("新邊長", "求新圖形的邊長", s * k),
             NUM("內角（度）", "求新圖形每一個內角的度數（只填數字）", F((n - 2) * 180, n))]
    return {"intro": intro, "parts": parts, "svg": None,
            "data": {"n": n, "s": s, "k": fs(k)},
            "solution": ["縮放後仍是正 n 邊形，邊長乘以 k，角度不變。"]}


def _para(a, b, th):
    t = math.radians(th)
    D = (b * math.cos(t), b * math.sin(t))
    return [(0.0, 0.0), (float(a), 0.0), (a + D[0], D[1]), D]


@_reg(5)
def op05(rng):
    case = rng.choice([0, 1, 2])
    a0, b0 = rng.sample(range(2, 7), 2)
    m1, m2 = rng.sample(range(1, 5), 2)
    a, b, c, d = a0 * m1, b0 * m1, a0 * m2, b0 * m2
    ths = [55, 60, 65, 70, 75, 80, 100, 105, 110, 115, 120]
    th1 = rng.choice(ths)
    th2 = th1
    if case == 1:
        th2 = rng.choice([t for t in ths if t != th1])
    if case == 2:
        dd = rng.choice([1, 2, -1])
        d = b0 * m2 + dd
    same = rng.random() < 0.5
    n = rng.randint(3, 8)
    m = rng.choice([x for x in range(3, 9) if x != n])
    p1, p2 = _para(a, b, th1), _para(c, d, th2)
    f1, f2 = make_fit(p1, 35, 35, 290, 115), make_fit(p2, 35, 205, 290, 115)
    sc = min(f1.sc, f2.sc)
    f1, f2 = make_fit(p1, 35, 35, 290, 115, sc), make_fit(p2, 35, 205, 290, 115, sc)
    cv = Canvas(360, 355, "兩個平行四邊形 ABCD 與 EFGH")
    _poly_label_draw(cv, p1, "ABCD", f1)
    _poly_label_draw(cv, p2, "EFGH", f2, "#16a34a")
    intro = ("平行四邊形 ABCD 與 EFGH 的頂點依序對應（A↔E、B↔F、C↔G、D↔H），長度單位相同。\n"
             "ABCD：%s；%s。\nEFGH：%s；%s。"
             % (M("AB=%d,\\ BC=%d,\\ CD=%d,\\ DA=%d" % (a, b, a, b)),
                M("\\angle A=%d^\\circ,\\ \\angle B=%d^\\circ,\\ \\angle C=%d^\\circ,\\ \\angle D=%d^\\circ" % (th1, 180 - th1, th1, 180 - th1)),
                M("EF=%d,\\ FG=%d,\\ GH=%d,\\ HE=%d" % (c, d, c, d)),
                M("\\angle E=%d^\\circ,\\ \\angle F=%d^\\circ,\\ \\angle G=%d^\\circ,\\ \\angle H=%d^\\circ" % (th2, 180 - th2, th2, 180 - th2))))
    prop = a * d == b * c
    angeqf = th1 == th2
    if same:
        q4 = "邊數同為 %d 的任意兩個正多邊形一定相似嗎？" % n
        c5 = "正多邊形各邊相等、各角相等，所以兩個邊數相同的正多邊形對應角相等、對應邊成比例。"
        w5 = ["只要邊數相同，兩個正多邊形的邊長就一定相等，所以它們全等。",
              "只要各角相等就會相似，所以不需要檢查邊長是否成比例。"]
    else:
        q4 = "正 %d 邊形與正 %d 邊形一定相似嗎？" % (n, m)
        c5 = "邊數不同時，正多邊形的內角大小不同，對應角不會全部相等，所以不相似。"
        w5 = ["只要都是正多邊形，邊都相等，就一定相似。", "邊數不同時，只要邊長成比例就會相似。"]
    o5, l5 = _opts(rng, c5, w5)
    parts = [YN("對應邊成比例？", "ABCD 與 EFGH 的四組對應邊是否都成比例？", prop),
             YN("對應角相等？", "ABCD 與 EFGH 的四組對應角是否都相等？", angeqf),
             YN("兩者相似？", "ABCD 與 EFGH 是否相似？", prop and angeqf),
             YN("正多邊形", q4, same),
             ABC("理由", "下列哪一個理由正確說明第 (4) 小題的答案？", o5, l5)]
    return {"intro": intro, "parts": parts, "svg": cv.svg(),
            "data": {"sides1": [a, b], "sides2": [c, d], "th1": th1, "th2": th2,
                     "reg": {"same": same, "n": n, "m": m}},
            "solution": ["相似需對應邊成比例且對應角相等。", "正多邊形：邊數相同則相似；邊數不同則內角不同。"]}


@_reg(6)
def op06(rng):
    a, b = rng.sample(range(2, 10), 2)
    c = rng.randint(2, 9)
    th = rng.choice([50, 55, 60, 65, 70, 75, 80, 100, 105, 110, 120])
    s, t = rng.randint(2, 9), rng.randint(2, 9)
    st1, st2 = rng.random() < 0.5, rng.random() < 0.5
    tail1 = "，但兩者不相似。" if st1 else "，所以兩者一定相似。"
    tail2 = "，但兩者不相似。" if st2 else "，所以兩者一定相似。"
    s1 = "長方形 ABCD（%s、%s）與正方形 EFGH（邊長 %s）的各角都相等%s" % (eq("AB", a), eq("BC", b), Mn(c), tail1)
    s2 = "菱形 ABCD（邊長 %s，%s）與正方形 EFGH（邊長 %s）的對應邊都成比例%s" % (Mn(s), angeq("A", th), Mn(t), tail2)
    c2 = "各角相等還不夠，還要對應邊成比例；長方形的長寬比 %s 與正方形的 %s 不同，所以邊不成比例。" % (M("%d:%d" % (a, b)), M("1:1"))
    w2 = ["長方形與正方形的邊數相同，所以形狀一定相同。", "只要有一組對應邊相等，兩個四邊形就相似。"]
    c4 = "邊成比例還不夠，還要對應角相等；菱形的 %s，正方形的角是 %s，對應角不相等。" % (angeq("A", th), deg(90))
    w4 = ["菱形的四邊不相等，所以與正方形的邊不成比例。", "菱形與正方形的內角和不同，所以不相似。"]
    o2, l2 = _opts(rng, c2, w2)
    o4, l4 = _opts(rng, c4, w4)
    parts = [YN("敘述一", "判斷下列敘述是否正確：「" + s1 + "」", st1),
             ABC("理由一", "下列哪一個理由最能說明長方形與正方形是否相似？", o2, l2),
             YN("敘述二", "判斷下列敘述是否正確：「" + s2 + "」", st2),
             ABC("理由二", "下列哪一個理由最能說明菱形與正方形是否相似？", o4, l4)]
    return {"intro": "請分別判斷兩個獨立的敘述。", "parts": parts, "svg": None,
            "data": {"rect": [a, b], "sq": c, "rho": [s, th], "sq2": t, "st1": st1, "st2": st2},
            "solution": ["長方形與正方形：角相等但邊不成比例。", "菱形與正方形：邊成比例但角不一定相等。"]}


@_reg(7)
def op07(rng):
    sq2 = rng.random() < 0.5
    if sq2:
        W = rng.randint(3, 9)
        L = W * math.sqrt(2)
        sides = "%s，%s" % (eq("BC", W), M("AB=%d\\sqrt{2}" % W))
        data = {"kind": "sqrt2", "W": W, "L": None}
        c = "把切半後的長方形旋轉 90°，對應邊的比為 %s，且各角都是直角，所以相似。" % M("\\sqrt{2}:1")
        w = ["因為面積只剩一半，所以一定不相似。", "因為切半後長度變短，所以邊一定不成比例。"]
    else:
        while True:
            W = rng.randint(2, 9)
            Lg = rng.randint(W + 1, 14)
            if Lg != W:
                break
        L = float(Lg)
        sides = "%s，%s" % (eq("BC", W), eq("AB", Lg))
        data = {"kind": "generic", "W": W, "L": Lg}
        c = "切半後的長方形，長與寬的比和原長方形不同（不論怎麼對應，邊都不成比例），所以不相似。"
        w = ["因為兩個長方形的角都是直角，所以一定相似。", "因為面積只剩一半，所以一定不相似。"]
    pts = [(0.0, W), (L, W), (L, 0.0), (0.0, 0.0)]
    f = make_fit(pts, 30, 30, 300, 150)
    cv = Canvas(360, 220, "長方形 ABCD 被 MN 切成兩半")
    sp = [f(p) for p in pts]
    cv.poly(sp, stroke="#2563eb", width=3)
    Ms, Ns = f((L / 2, W)), f((L / 2, 0.0))
    cv.line(Ms, Ns, stroke="#16a34a", width=3)
    cen = centroid(sp)
    for q, nm in zip(sp + [Ms, Ns], "ABCDMN"):
        vlabel(cv, q, cen, nm)
    o, l = _opts(rng, c, w)
    intro = ("長方形 ABCD 中，AB 為長邊，M、N 分別是 AB、CD 的中點，沿 MN 切成兩個小長方形 AMND 與 MBCN。已知 %s。" % sides)
    parts = [YN("是否相似", "長方形 AMND 與長方形 ABCD 是否相似？（可旋轉，不限定頂點對應順序）", sq2),
             ABC("理由", "下列哪一個理由正確？", o, l)]
    return {"intro": intro, "parts": parts, "svg": cv.svg(), "data": data,
            "solution": ["小長方形的邊為 AB/2 與 BC。", "比較長寬比，必要時旋轉後對應。"]}


def quad_from_angles(a, b, c, p, q):
    ra, rb = math.radians(a), math.radians(b)
    B = (float(p), 0.0)
    C = (B[0] + q * math.cos(math.radians(180 - b)), q * math.sin(math.radians(180 - b)))
    th = math.radians(360 - b - c)
    u = (math.cos(th), math.sin(th))
    v = (math.cos(ra), math.sin(ra))
    det = -u[0] * v[1] + v[0] * u[1]
    if abs(det) < 1e-9:
        return None
    t = (-C[0] * (-v[1]) - (-v[0]) * (-C[1])) / det
    s = (u[0] * (-C[1]) - u[1] * (-C[0])) / det
    if t <= 0.2 or s <= 0.2:
        return None
    D = (s * v[0], s * v[1])
    pts = [(0.0, 0.0), B, C, D]
    for i in range(4):
        e1 = (pts[(i + 1) % 4][0] - pts[i][0], pts[(i + 1) % 4][1] - pts[i][1])
        e2 = (pts[(i + 2) % 4][0] - pts[(i + 1) % 4][0], pts[(i + 2) % 4][1] - pts[(i + 1) % 4][1])
        if e1[0] * e2[1] - e1[1] * e2[0] <= 1e-6:
            return None
    return pts


@_reg(8)
def op08(rng):
    pts = None
    for _ in range(400):
        a, b, c = rng.randint(70, 110), rng.randint(75, 120), rng.randint(70, 115)
        p, q = rng.randint(3, 9), rng.randint(3, 9)
        if not 50 <= 360 - a - b - c <= 140:
            continue
        pts = quad_from_angles(a, b, c, p, q)
        if pts:
            break
    if not pts:
        a = b = c = 90
        p, q = 6, 4
        pts = quad_from_angles(a, b, c, p, q)
    r = rng.choice([x for x in range(2, 13) if x != p])
    idx = rng.randrange(3)
    k = F(r, p)
    p2 = [(x * float(k), y * float(k)) for x, y in pts]
    f1, f2 = make_fit(pts, 40, 35, 280, 135), make_fit(p2, 40, 225, 280, 135)
    scale=min(f1.sc,f2.sc)
    f1,f2=make_fit(pts,40,35,280,135,scale),make_fit(p2,40,225,280,135,scale)
    cv = Canvas(360, 400, "相似四邊形 ABCD 與 EFGH")
    _poly_label_draw(cv, pts, "ABCD", f1)
    _poly_label_draw(cv, p2, "EFGH", f2, "#16a34a")
    intro = ("四邊形 ABCD ∼ 四邊形 EFGH（頂點依序對應）。已知 %s，%s，%s，%s，%s，%s。"
             % (angeq("A", a), angeq("B", b), angeq("C", c), eq("AB", p), eq("BC", q), eq("EF", r)))
    given = [a, b, c][idx]
    parts = [NUM("對應角", "求 %s 的度數（只填數字）" % ang("EFG"[idx]), given),
             NUM("∠H", "求 %s 的度數（只填數字）" % ang("H"), 360 - a - b - c),
             NUM("FG", "求 FG 的長", F(q * r, p))]
    return {"intro": intro, "parts": parts, "svg": cv.svg(),
            "data": {"angles": [a, b, c], "p": p, "q": q, "r": r, "ask": idx},
            "solution": ["對應角相等。", "四邊形內角和 360°，∠H = ∠D。", "FG : BC = EF : AB。"]}


@_reg(9)
def op09(rng):
    v = rng.randint(1, 3)
    n2 = rng.randint(190, 280)
    beta = F(n2, 2)
    S = 360 - n2
    arcs = [0.0] * 5
    t = rng.uniform(0.4, 0.6)
    i1, i2 = (v - 1) % 5, v
    arcs[i1], arcs[i2] = S * t, S * (1 - t)
    others = [i for i in range(5) if i not in (i1, i2)]
    ws = [rng.uniform(0.7, 1.3) for _ in others]
    for i, w in zip(others, ws):
        arcs[i] = n2 * w / sum(ws)
    cum = rng.uniform(0, 360)
    pts = []
    for i in range(5):
        pts.append((math.cos(math.radians(cum)), math.sin(math.radians(cum))))
        cum += arcs[i]
    while True:
        m, n = rng.sample(range(1, 8), 2)
        if math.gcd(m, n) == 1:
            break
    e = rng.randint(1, 4)
    c = rng.randint(3, 12)
    N1, N2 = "ABCDE", "FGHIJ"
    s1 = N1[e] + N1[(e + 1) % 5]
    s2 = N2[e] + N2[(e + 1) % 5]
    p2=[(x*n/m,y*n/m) for x,y in pts]
    f1,f2=make_fit(pts,40,35,280,135),make_fit(p2,40,225,280,135)
    scale=min(f1.sc,f2.sc)
    f1,f2=make_fit(pts,40,35,280,135,scale),make_fit(p2,40,225,280,135,scale)
    cv = Canvas(360, 400, "相似五邊形 ABCDE 與 FGHIJ")
    _poly_label_draw(cv, pts, N1, f1)
    _poly_label_draw(cv, p2, N2, f2, "#16a34a")
    intro = ("五邊形 ABCDE ∼ 五邊形 FGHIJ（頂點依序對應）。已知 %s，%s，%s。"
             % (angeq(N1[v], beta), M("AB:FG=%d:%d" % (m, n)), eq(s1, c)))
    parts = [NUM("對應角", "求 %s 的度數（只填數字）" % ang(N2[v]), beta),
             NUM("對應邊", "求 %s 的長" % M(s2), F(c * n, m))]
    return {"intro": intro, "parts": parts, "svg": cv.svg(),
            "data": {"v": v, "beta": fs(beta), "m": m, "n": n, "c": c, "e": e},
            "solution": ["對應角相等。", "對應邊長的比 = 縮放比。"]}


@_reg(10)
def op10(rng):
    th = rng.randint(30, 100)
    b1, b2 = rng.sample(range(25, 150 - th), 2)
    true_stmt = rng.random() < 0.5
    txt = "只憑「一組對應角相等」，這兩個三角形%s相似。" % ("不一定" if true_stmt else "一定")
    c = "只有一組角相等並不夠；例如 %s、%s 時，兩個三角形的角度不同，所以不一定相似。" % (angeq("B", b1), angeq("E", b2))
    w = ["三角形只要有一組角相等，其餘兩角就會自動相等，所以一定相似。", "兩個三角形的大小可能不同，所以一定不相似。"]
    o, l = _opts(rng, c, w)
    intro = "%s 與 %s 中，已知 %s，其餘條件都未知。" % (tri("ABC"), tri("DEF"), M("\\angle A=\\angle D=%d^\\circ" % th))
    parts = [YN("敘述", "判斷下列敘述是否正確：「" + txt + "」", true_stmt),
             ABC("理由", "下列哪一個理由正確？", o, l)]
    return {"intro": intro, "parts": parts, "svg": None,
            "data": {"theta": th, "b1": b1, "b2": b2, "stmt_true": true_stmt},
            "solution": ["只有一組角相等，無法判定相似；其餘角可以不同。"]}


@_reg(11)
def op11(rng):
    m, n, e = rng.randint(2, 6), rng.randint(1, 6), rng.randint(2, 8)
    bc = F(e * (m + n), m)
    phi = math.radians(rng.choice([55, 60, 65, 70, 75]))
    Bp, Cp = (0.0, 0.0), (float(bc), 0.0)
    Ap = ((m + n) * math.cos(phi), (m + n) * math.sin(phi))
    t = m / float(m + n)
    Dp = (Ap[0] + (Bp[0] - Ap[0]) * t, Ap[1] + (Bp[1] - Ap[1]) * t)
    Ep = (Ap[0] + (Cp[0] - Ap[0]) * t, Ap[1] + (Cp[1] - Ap[1]) * t)
    allp = [Ap, Bp, Cp, Dp, Ep]
    f = make_fit(allp, 40, 30, 280, 220)
    cv = Canvas(360, 290, "三角形 ABC 中 DE 平行 BC")
    cv.line(f(Dp), f(Ep), stroke="#16a34a", width=3)
    sp = [f(p) for p in (Ap, Bp, Cp)]
    cv.poly(sp, stroke="#2563eb", width=3)
    chevron(cv, f(Dp), f(Ep))
    chevron(cv, f(Bp), f(Cp))
    cen = centroid(sp)
    for p, nm in zip(allp, "ABCDE"):
        vlabel(cv, f(p), cen, nm)
    c = "DE∥BC，所以 ∠ADE=∠ABC（同位角），再加上共用的 ∠A，兩組對應角相等，AA 相似。"
    w = ["三邊的長度都已知，所以可用 SSS 相似。", "DE 的長度小於 BC，所以兩個三角形一定相似。"]
    o, l = _opts(rng, c, w)
    intro = "如圖，D 在 AB 上，E 在 AC 上，且 DE∥BC。已知 %s，%s，%s。" % (eq("AD", m), eq("DB", n), eq("DE", e))
    parts = [YN("相似？", "%s 與 %s 是否相似？" % (tri("ADE"), tri("ABC")), True),
             ABC("理由", "下列哪一個理由正確？", o, l),
             NUM("BC", "求 BC 的長", bc)]
    return {"intro": intro, "parts": parts, "svg": cv.svg(),
            "data": {"m": m, "n": n, "e": e},
            "solution": ["AA 相似，AD : AB = DE : BC。", "BC = DE × AB ÷ AD。"]}


@_reg(12)
def op12(rng):
    while True:
        p, c, e = rng.randint(5, 12), rng.randint(4, 12), rng.randint(2, 11)
        if p == c or 5*e >= 4*c or 5*e*c >= 4*p*p:
            continue
        break
    ad = F(e * c, p)
    phi = math.radians(rng.choice([55, 60, 65, 70, 75]))
    A, B = (0.0, 0.0), (float(p), 0.0)
    C = (c * math.cos(phi), c * math.sin(phi))
    D = (float(ad), 0.0)
    E = (e * math.cos(phi), e * math.sin(phi))
    f = make_fit([A, B, C, D, E], 40, 30, 280, 220)
    cv = Canvas(360, 290, "三角形 ABC，D 在 AB 上、E 在 AC 上")
    cv.line(f(D), f(E), stroke="#16a34a", width=3)
    sp = [f(q) for q in (A, B, C)]
    cv.poly(sp, stroke="#2563eb", width=3)
    arc(cv, f(B), f(A), f(C), 20)
    arc(cv, f(E), f(A), f(D), 14)
    cen = centroid(sp)
    for q, nm in zip([A, B, C, D, E], "ABCDE"):
        vlabel(cv, f(q), cen, nm)
    c1 = "∠A 是共用角，且已知 ∠AED=∠ABC，兩組對應角相等，所以 △ABC∼△AED（AA）。"
    w = ["因為 DE∥BC，所以同位角相等，故相似。", "三組對應邊都成比例，所以是 SSS 相似。"]
    o, l = _opts(rng, c1, w)
    intro = ("如圖，D 在 AB 上，E 在 AC 上，已知 %s，且 %s，%s，%s，%s。"
             % (M("\\angle AED=\\angle ABC"), eq("AB", p), eq("AC", c), eq("AE", e), "DE 與 BC 不一定平行"))
    parts = [YN("相似？", "%s 與 %s（A↔A、B↔E、C↔D）是否相似？" % (tri("ABC"), tri("AED")), True),
             ABC("理由", "下列哪一個理由正確？", o, l),
             NUM("DB", "求 DB 的長", p - ad)]
    return {"intro": intro, "parts": parts, "svg": cv.svg(),
            "data": {"p": p, "c": c, "e": e},
            "solution": ["AA 相似，AB : AE = AC : AD。", "AD = AE × AC ÷ AB，DB = AB − AD。"]}


def _scissors(rng, names, phi_lo, phi_hi, who):
    X, Y, X2, Y2, Cn = names
    while True:
        m, n = rng.sample(range(1, 6), 2)
        if math.gcd(m, n) != 1:
            continue
        s, t = rng.randint(2, 3), rng.randint(2, 3)
        a, b, a2, b2 = m * s, m * t, n * s, n * t
        lo, hi = max(abs(a - b) + 1, 3), a + b - 1
        if lo > hi:
            continue
        x = rng.randint(lo, hi)
        break
    g = math.acos((a * a + b * b - x * x) / (2.0 * a * b))
    phi = math.radians(rng.randint(phi_lo, phi_hi))
    u = (math.cos(phi), math.sin(phi))
    w = (math.cos(phi + g), math.sin(phi + g))
    O = (0.0, 0.0)
    pX, pY = (a * u[0], a * u[1]), (b * w[0], b * w[1])
    pX2, pY2 = (-a2 * u[0], -a2 * u[1]), (-b2 * w[0], -b2 * w[1])
    pts = [O, pX, pY, pX2, pY2]
    f = make_fit(pts, 40, 30, 280, 220)
    cv = Canvas(360, 290, "兩線段相交形成的兩個三角形")
    cv.line(f(pX), f(pX2), stroke="#94a3b8", width=2)
    cv.line(f(pY), f(pY2), stroke="#94a3b8", width=2)
    cv.line(f(pX), f(pY), stroke="#2563eb", width=3.5)
    cv.line(f(pX2), f(pY2), stroke="#16a34a", width=3.5)
    Os = f(O)
    for q, nm in zip([pX, pY, pX2, pY2], [X, Y, X2, Y2]):
        vlabel(cv, f(q), Os, nm)
    gap_label(cv, Os, [f(q) for q in pts[1:]], Cn)
    data = {"names": list(names), "m": m, "n": n, "a": a, "b": b, "a2": a2, "b2": b2, "x": x}
    return m, n, a, b, a2, b2, x, cv.svg(), data


def _reasons13(rng):
    c = "SAS 相似：夾角為對頂角而相等，且夾這個角的兩組邊成比例。"
    pool = ["SSS 相似：三組對應邊都成比例。",
            "AA 相似：因為已知兩線段端點的連線平行，所以內錯角相等。",
            "RHS 相似：因為相交的角是直角。"]
    rng.shuffle(pool)
    return _opts(rng, c, pool[:2])


@_reg(13)
def op13(rng):
    names = ("A", "B", "D", "C", "O")
    m, n, a, b, a2, b2, x, svg, data = _scissors(rng, names, 20, 70, "op13")
    o, l = _reasons13(rng)
    intro = ("如圖，線段 AD 與 BC 相交於 O。已知 %s，%s，%s，%s，%s。"
             % (eq("OA", a), eq("OD", a2), eq("OB", b), eq("OC", b2), eq("AB", x)))
    parts = [YN("相似？", "%s 與 %s（O↔O、A↔D、B↔C）是否相似？" % (tri("OAB"), tri("ODC")), True),
             ABC("理由", "下列哪一個理由正確？", o, l),
             NUM("DC", "求 DC 的長", F(x * n, m))]
    return {"intro": intro, "parts": parts, "svg": svg, "data": data,
            "solution": ["對頂角相等且 OA : OD = OB : OC，SAS 相似。", "DC = AB × OD ÷ OA。"]}


@_reg(14)
def op14(rng):
    names = ("P", "Q", "R", "S", "T")
    m, n, a, b, a2, b2, x, svg, data = _scissors(rng, names, -10, 10, "op14")
    o, l = _reasons13(rng)
    intro = ("如圖，線段 PR 與 QS 相交於 T，已知 %s，%s（兩個比相同），%s。"
             % (M("TP:TR=%d:%d" % (m, n)), M("TQ:TS=%d:%d" % (m, n)), eq("PQ", x)))
    parts = [YN("相似？", "%s 與 %s（T↔T、P↔R、Q↔S）是否相似？" % (tri("TPQ"), tri("TRS")), True),
             ABC("理由", "下列哪一個理由正確？", o, l),
             NUM("RS", "求 RS 的長", F(x * n, m))]
    return {"intro": intro, "parts": parts, "svg": svg, "data": data,
            "solution": ["對頂角相等且夾邊成比例，SAS 相似。", "RS = PQ × TR ÷ TP。"]}


def _yn_stmt(rng, yes_text, no_text):
    t = rng.random() < 0.5
    return (yes_text if t else no_text), t


@_reg(15)
def op15(rng):
    while True:
        m, th = rng.randint(8, 14), rng.randint(25, 55)
        lo = int(math.floor(m * math.sin(math.radians(th)))) + 1
        if lo <= m - 1:
            break
    n = rng.randint(lo, m - 1)
    k = rng.choice([2, 3])
    txt, t = _yn_stmt(rng, "這兩個三角形不一定相似。", "這兩個三角形一定相似。")
    c = "相等的角 ∠B 不是 AB、AC 的夾角（這是 SSA），不符合 SAS；AC 比 AB 短時可以作出兩種形狀不同的三角形，所以不一定相似。"
    w = ["兩組邊成比例且有一組角相等，所以符合 SAS 相似。", "AB:DE=AC:DF 再加上 ∠B=∠E，三個角必定都相等，所以相似。"]
    o, l = _opts(rng, c, w)
    intro = ("%s 與 %s 中，%s，%s，%s，%s，且 %s。"
             % (tri("ABC"), tri("DEF"), eq("AB", m), eq("AC", n), eq("DE", m * k), eq("DF", n * k),
                M("\\angle B=\\angle E=%d^\\circ" % th)))
    parts = [YN("敘述", "判斷下列敘述是否正確：「" + txt + "」", t), ABC("理由", "下列哪一個理由正確？", o, l)]
    return {"intro": intro, "parts": parts, "svg": None,
            "data": {"m": m, "n": n, "theta": th, "k": k, "stmt_true": t},
            "solution": ["∠B 並非 AB、AC 的夾角，是 SSA，不能判定相似。"]}


@_reg(16)
def op16(rng):
    m, n, k = rng.randint(3, 9), rng.randint(3, 9), rng.choice([2, 3, 4])
    txt, t = _yn_stmt(rng, "只有這兩組邊成比例，不一定能判定兩個三角形相似。", "只有這兩組邊成比例，就一定能判定兩個三角形相似。")
    c = "只有兩組邊成比例，缺少夾角相等或第三組邊成比例的條件，所以無法判定相似。"
    w = ["兩組邊成比例就符合 SSS，因此一定相似。", "兩組邊成比例時，夾角一定相等，所以符合 SAS。"]
    o, l = _opts(rng, c, w)
    intro = ("%s 與 %s 中，%s，%s，%s，%s，其餘條件都未知。"
             % (tri("ABC"), tri("DEF"), eq("AB", m), eq("BC", n), eq("DE", m * k), eq("EF", n * k)))
    parts = [YN("敘述", "判斷下列敘述是否正確：「" + txt + "」", t), ABC("理由", "下列哪一個理由正確？", o, l)]
    return {"intro": intro, "parts": parts, "svg": None,
            "data": {"m": m, "n": n, "k": k, "stmt_true": t},
            "solution": ["兩邊成比例但缺少夾角或第三邊，無法判定。"]}


@_reg(17)
def op17(rng):
    while True:
        m, s, n = rng.sample(range(2, 8), 3)
        if m + s > n and s + n > m and m + n > s:
            break
    AB, BC, AC, CD, DA = m * m, m * s, m * n, n * s, n * n
    xB = (AB ** 2 + AC ** 2 - BC ** 2) / (2.0 * AC)
    yB = math.sqrt(max(AB ** 2 - xB ** 2, 0.0))
    xD = (DA ** 2 + AC ** 2 - CD ** 2) / (2.0 * AC)
    yD = -math.sqrt(max(DA ** 2 - xD ** 2, 0.0))
    pts = [(0.0, 0.0), (xB, yB), (float(AC), 0.0), (xD, yD)]
    f = make_fit(pts, 40, 30, 280, 220)
    cv = Canvas(360, 290, "四邊形 ABCD 與對角線 AC")
    sp = [f(p) for p in pts]
    cv.poly(sp, stroke="#2563eb", width=3)
    cv.line(sp[0], sp[2], stroke="#16a34a", width=2.5, dash="6 4")
    cen = centroid(sp)
    for q, nm in zip(sp, "ABCD"):
        vlabel(cv, q, cen, nm)
    asked = rng.choice([("ABC", "ACD"), ("BCA", "CDA"), ("BAC", "CAD")])
    names = ["CAD", "ACD", "CDA"]
    texts = [ang(x) for x in names]
    rng.shuffle(texts)
    letter = "ABC"[texts.index(ang(asked[1]))]
    o2, l2 = _opts(rng, "SSS 相似：三組對應邊的比都相等。",
                   ["SAS 相似：兩組邊成比例且夾角相等。", "AA 相似：兩組對應角相等。"])
    intro = ("四邊形 ABCD 的對角線 AC 同時是 %s 與 %s 的一邊。已知 %s，%s，%s，%s，%s。"
             % (tri("ABC"), tri("ACD"), eq("AB", AB), eq("BC", BC), eq("AC", AC), eq("CD", CD), eq("DA", DA)))
    parts = [YN("相似？", "%s 與 %s（A↔A、B↔C、C↔D）是否相似？" % (tri("ABC"), tri("ACD")), True),
             ABC("判定性質", "應使用下列哪一個相似性質？", o2, l2),
             ABC("對應角", "%s 在 %s 中的對應角是哪一個？" % (ang(asked[0]), tri("ACD")), texts, letter)]
    return {"intro": intro, "parts": parts, "svg": cv.svg(),
            "data": {"m": m, "s": s, "n": n, "asked": list(asked)},
            "solution": ["AB:AC = BC:CD = CA:AD，SSS 相似。", "對應頂點 A↔A、B↔C、C↔D。"]}


def _valid_tri(t):
    a, b, c = sorted(t)
    return a > 0 and a + b > c


def _prop3(t1, t2):
    s1, s2 = sorted(t1), sorted(t2)
    return s1[0] * s2[1] == s1[1] * s2[0] and s1[0] * s2[2] == s1[2] * s2[0]


@_reg(18)
def op18(rng):
    while True:
        base = [rng.randint(3, 9) for _ in range(3)]
        if _valid_tri(base):
            break
    flags = rng.choice([[1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 0], [1, 0, 1], [0, 1, 1]])
    v = rng.randint(1, 4)
    ref = [x * v for x in base]
    cands = []
    for fl in flags:
        if fl:
            u = rng.choice([x for x in range(1, 5) if x != v])
            sd = [x * u for x in base]
        else:
            while True:
                nb = list(base)
                nb[rng.randrange(3)] += rng.choice([-2, -1, 1, 2])
                if _valid_tri(nb) and not _prop3(nb, base):
                    break
            u = rng.randint(1, 4)
            sd = [x * u for x in nb]
        rng.shuffle(sd)
        cands.append(sd)
    cv = Canvas(360, 600, "參考三角形與三個候選三角形")
    titles = ["參考三角形", "候選 A", "候選 B", "候選 C"]
    for i, sd in enumerate([ref] + cands):
        y0 = i * 150
        pts = tri_sides(*sd)
        f = make_fit(pts, 130, y0 + 14, 210, 118)
        cv.poly([f(p) for p in pts], stroke="#2563eb" if i == 0 else "#16a34a", width=3)
        cv.text((16, y0 + 80), titles[i], anchor="start", weight="bold")
    lines = ["參考三角形的三邊長為 %s。" % M("%d,\\ %d,\\ %d" % tuple(ref)), "候選三角形的三邊長（順序不代表對應）："]
    for L, sd in zip("ABC", cands):
        lines.append("候選 %s：%s" % (L, M("%d,\\ %d,\\ %d" % tuple(sd))))
    parts = [YN("候選 " + L, "候選 %s 是否與參考三角形相似？" % L, bool(fl)) for L, fl in zip("ABC", flags)]
    return {"intro": "\n".join(lines), "parts": parts, "svg": cv.svg(),
            "data": {"ref": ref, "cands": cands},
            "solution": ["把三邊由小到大排列，檢查比是否相等。"]}


@_reg(19)
def op19(rng):
    shape = rng.choice([("三角形", "ABC"), ("四邊形", "ABCD"), ("五邊形", "ABCDE")])
    th = rng.randint(20, 160)
    k = rng.choice([F(1, 2), F(1, 3), F(2, 3), F(3, 2), F(2), F(3), F(5, 2), F(3, 4)])
    true_stmt = rng.random() < 0.5
    shown = F(th) if true_stmt else k * th
    intro = ("將%s %s 以縮放比 %s 縮放，原圖 %s，縮放後得到的對應角 %s。"
             % (shape[0], M(shape[1]), eq("k", k), angeq("A", th), angeq("A'", shown)))
    parts = [YN("是否正確", "這個縮放後的角度結果是否正確？", true_stmt)]
    return {"intro": intro, "parts": parts, "svg": None,
            "data": {"theta": th, "k": fs(k), "shown": fs(shown), "stmt_true": true_stmt},
            "solution": ["縮放不改變角度，對應角相等。"]}


@_reg(20)
def op20(rng):
    n = rng.randint(4, 8)
    tot = (n - 2) * 180
    while True:
        angs = [rng.randint(60, 150) for _ in range(n - 1)]
        last = tot - sum(angs)
        if 40 <= last <= 170:
            angs.append(last)
            break
    always = rng.random() < 0.5
    txt = "只憑對應角都相等，這兩個多邊形%s相似。" % ("一定" if always else "不一定")
    intro = "兩個 %d 邊形的對應角依序都是 %s。" % (n, "、".join(deg(a) for a in angs))
    parts = [YN("敘述", "判斷下列敘述是否正確：「" + txt + "」", not always)]
    return {"intro": intro, "parts": parts, "svg": None,
            "data": {"n": n, "angles": angs, "claim": "always" if always else "not_always"},
            "solution": ["邊數至少 4 時，角相等不保證邊成比例（如長方形與正方形）。"]}


@_reg(21)
def op21(rng):
    n = rng.randint(3, 12)
    m = rng.choice([x for x in range(3, 13) if x != n])
    kind = rng.choice(["same_always", "same_not_always", "diff_never", "diff_possible"])
    texts = {"same_always": "邊數同為 %d 的兩個正多邊形一定相似。" % n,
             "same_not_always": "邊數同為 %d 的兩個正多邊形不一定相似。" % n,
             "diff_never": "正 %d 邊形與正 %d 邊形不可能相似。" % (n, m),
             "diff_possible": "正 %d 邊形與正 %d 邊形有可能相似。" % (n, m)}
    truth = kind in ("same_always", "diff_never")
    parts = [YN("敘述", "判斷下列敘述是否正確：「" + texts[kind] + "」", truth)]
    return {"intro": "請判斷關於正多邊形的敘述。", "parts": parts, "svg": None,
            "data": {"kind": kind, "n": n, "m": m},
            "solution": ["邊數相同的正多邊形相似；邊數不同則內角不同，不相似。"]}


@_reg(22)
def op22(rng):
    kind = rng.choice(["same", "perm", "mismatch", "insufficient"])
    a = rng.randint(30, 100)
    b = rng.randint(30, 150 - a)
    c = 180 - a - b
    if kind == "same":
        x, y = a, b
    elif kind == "perm":
        x, y = rng.sample([a, b, c], 2)
        if sorted([x, y, 180 - x - y]) != sorted([a, b, c]):
            x, y = a, c
    elif kind == "mismatch":
        while True:
            dlt = rng.choice([-20, -15, -10, -5, -3, 3, 5, 10, 15, 20])
            x, y = a, b + dlt
            if y > 0 and x + y < 180 and sorted([x, y, 180 - x - y]) != sorted([a, b, c]):
                break
    else:
        x, y = a, None
    similar = kind in ("same", "perm")
    if kind == "insufficient":
        intro = "%s 與 %s 中，已知 %s，其餘角度未知。" % (tri("ABC"), tri("DEF"), M("\\angle A=\\angle D=%d^\\circ" % a))
    else:
        intro = ("%s 中 %s、%s；%s 中 %s、%s。"
                 % (tri("ABC"), angeq("A", a), angeq("B", b), tri("DEF"), angeq("D", x), angeq("E", y)))
    parts = [YN("是否相似", "這兩個三角形一定相似嗎？（不限定頂點對應順序）", similar)]
    return {"intro": intro, "parts": parts, "svg": None,
            "data": {"kind": kind, "ang1": [a, b], "ang2": [x, y]},
            "solution": ["三角形內角和 180°，三個角對應相等才相似（AAA）。"]}


T1 = [(0, -1), (1, 0), (1, 1), (0, 1), (-1, 0)]
T2 = [(2, 0), (1, 2), (-1, 2), (-2, 0), (0, -2)]
_DIH = [lambda x, y: (x, y), lambda x, y: (-x, y), lambda x, y: (x, -y), lambda x, y: (-x, -y),
        lambda x, y: (y, x), lambda x, y: (-y, x), lambda x, y: (y, -x), lambda x, y: (-y, -x)]


@_reg(23)
def op23(rng):
    while True:
        k, d, tps = rng.choice([(F(1, 2), 2, [T1, T2]), (F(1, 3), 3, [T1]), (F(2, 3), 3, [T1]),
                                (F(1, 4), 4, [T1]), (F(3, 4), 4, [T1]), (F(2), 1, [T1, T2])])
        T = rng.choice(tps)
        tf = rng.choice(_DIH)
        O = (rng.randint(5, 7), rng.randint(5, 7))
        ws = [tf(*w) for w in T]
        poly = [(O[0] + d * w[0], O[1] + d * w[1]) for w in ws]
        good = [dil(O, p, k) for p in poly]
        opp = [dil(O, p, -k) for p in poly]
        sh = rng.choice([(1, 0), (-1, 0), (0, 1), (0, -1)])
        shf = [(p[0] + sh[0], p[1] + sh[1]) for p in good]
        if len({frozenset(good), frozenset(opp), frozenset(shf)}) < 3:
            continue
        if not all(0 <= c <= 12 for pl in (poly, good, opp, shf) for p in pl for c in p):
            continue
        cand = [i for i, p in enumerate(poly) if p[0] != O[0]]
        if not cand:
            continue
        break
    vi = rng.choice(cand)
    order = [0, 1, 2]
    rng.shuffle(order)
    cs = [good, opp, shf]
    by = {"ABC"[i]: cs[order[i]] for i in range(3)}
    letter = "ABC"[order.index(0)]
    nm = "PQRST"
    svg = _grid_svg(O, poly, by, True, [(nm[i], poly[i]) for i in range(5)], "縮放五邊形的方格圖與三個選項")
    intro = ("方格紙上有縮放中心 %s 與五邊形 PQRST，頂點為 %s。以 O 為中心、縮放比 %s（正數）作縮放，P′、Q′、R′、S′、T′ 為對應點。"
             % (M("O(%d,%d)" % O), "、".join(M("%s(%d,%d)" % (nm[i], poly[i][0], poly[i][1])) for i in range(5)), eq("k", k)))
    parts = [ABC("選出縮放圖形", "哪一個選項的五邊形是 P′Q′R′S′T′？", ["圖中標示「選項 %s」的五邊形" % L for L in "ABC"], letter),
             NUM("x 坐標變化", "頂點 %s 移到 %s′ 後，x 坐標增加多少？（向右為正、向左為負）" % (nm[vi], nm[vi]),
                 (k - 1) * (poly[vi][0] - O[0]))]
    return {"intro": intro, "parts": parts, "svg": svg,
            "data": {"grid": 12, "O": list(O), "poly": _pc(poly), "k": fs(k), "vi": vi,
                     "poly_options": {L: _pc(by[L]) for L in "ABC"}},
            "solution": ["每個頂點 V′ = O + k(V − O)。", "x 坐標變化 = (k−1)(x − O 的 x)。"]}


@_reg(24)
def op24(rng):
    W = rng.randint(6, 16)
    w = rng.randint(3, W - 1)
    H = rng.randint(4, 14)
    h = F(H * w, W)
    pts1 = [(0.0, float(H)), (float(W), float(H)), (float(W), 0.0), (0.0, 0.0)]
    cx, cy = W / 2.0, H / 2.0
    hw, hh = w / 2.0, float(h) / 2.0
    pts2 = [(cx - hw, cy + hh), (cx + hw, cy + hh), (cx + hw, cy - hh), (cx - hw, cy - hh)]
    f = make_fit(pts1, 50, 30, 260, 190)
    cv = Canvas(360, 250, "兩個同中心且相似的長方形")
    sp1 = [f(p) for p in pts1]
    sp2 = [f(p) for p in pts2]
    cv.poly(sp1, stroke="#2563eb", width=3)
    cv.poly(sp2, stroke="#16a34a", width=3)
    c1, c2 = centroid(sp1), centroid(sp2)
    for q, nm in zip(sp1, "ABCD"):
        vlabel(cv, q, c1, nm, d=14)
    for q, nm in zip(sp2, "EFGH"):
        vlabel(cv, q, c2, nm, d=-14)
    intro = ("長方形 ABCD 與長方形 EFGH 相似（A↔E、B↔F、C↔G、D↔H），EFGH 在 ABCD 內且兩者同中心。已知 %s，%s，%s。"
             % (eq("AB", W), eq("EF", w), eq("AD", H)))
    parts = [NUM("AD − EH", "求 AD − EH 的值", F(H) - h)]
    return {"intro": intro, "parts": parts, "svg": cv.svg(),
            "data": {"W": W, "w": w, "H": H},
            "solution": ["EH = AD × EF ÷ AB。", "AD − EH。"]}


def _angs(pts):
    out = []
    for i in range(3):
        a, b, c = pts[i], pts[(i + 1) % 3], pts[(i + 2) % 3]
        v1, v2 = (a[0] - b[0], a[1] - b[1]), (c[0] - b[0], c[1] - b[1])
        out.append(math.degrees(math.acos(max(-1, min(1, (v1[0] * v2[0] + v1[1] * v2[1]) / (math.hypot(*v1) * math.hypot(*v2)))))))
    return sorted(out)


def _tri_angles(p, q):
    pr, qr = math.radians(p), math.radians(q)
    ac = math.sin(qr) / math.sin(pr + qr)
    return [(0.0, 0.0), (1.0, 0.0), (ac * math.cos(pr), ac * math.sin(pr))]


def _tri_iso(L, w):
    h = math.radians(w) / 2
    return [(-L * math.sin(h), 0.0), (L * math.sin(h), 0.0), (0.0, L * math.cos(h))]


@_reg(25)
def op25(rng):
    circ = "①②③"
    for _ in range(300):
        x, y, z = rng.sample(range(3, 9), 3)
        p, q = rng.randint(40, 80), rng.randint(40, 70)
        r = 180 - p - q
        w = rng.choice([30, 36, 40, 44, 50, 80, 90, 100, 110, 120])
        if not _valid_tri([x, y, z]):
            continue
        sh = [_angs(tri_sides(x, y, z)), sorted([p, q, r]), sorted([w, (180 - w) / 2.0, (180 - w) / 2.0])]
        if all(max(abs(u - v) for u, v in zip(sh[i], sh[j])) >= 10 for i in range(3) for j in range(i + 1, 3)):
            break
    else:
        x, y, z, p, q, r, w = 3, 4, 5, 50, 60, 70, 100
    kinds = ["SSS", "AA", "ISO"]
    rng.shuffle(kinds)
    partner = list("ABC")
    rng.shuffle(partner)
    if partner==list("ABC"):partner[0],partner[1]=partner[1],partner[0]
    tops, bots, tdesc, bdesc, tdata = [], {}, [], {}, []
    for t, kd in enumerate(kinds):
        if kd == "SSS":
            s1, s2 = rng.sample([1, 2, 3, 4], 2)
            a1 = [x * s1, y * s1, z * s1]
            a2 = [x * s2, y * s2, z * s2]
            rng.shuffle(a1)
            rng.shuffle(a2)
            tp, bp = tri_sides(*a1), tri_sides(*a2)
            td = "三邊長為 %s" % M("%d,\\ %d,\\ %d" % tuple(a1))
            bd = "三邊長為 %s" % M("%d,\\ %d,\\ %d" % tuple(a2))
            dt = {"kind": kd, "top": a1, "bot": a2}
        elif kd == "AA":
            ta, ba = rng.sample([p, q, r], 2), rng.sample([p, q, r], 2)
            tp, bp = _tri_angles(*ta), _tri_angles(*ba)
            td = "有兩個內角為 %s、%s" % (deg(ta[0]), deg(ta[1]))
            bd = "有兩個內角為 %s、%s" % (deg(ba[0]), deg(ba[1]))
            dt = {"kind": kd, "top": ta, "bot": ba}
        else:
            L1, L2 = rng.sample([3, 4, 5, 6, 7, 8], 2)
            tp, bp = _tri_iso(L1, w), _tri_iso(L2, w)
            td = "是等腰三角形，兩腰各長 %s，頂角為 %s" % (Mn(L1), deg(w))
            bd = "是等腰三角形，兩腰各長 %s，頂角為 %s" % (Mn(L2), deg(w))
            dt = {"kind": kd, "top": [L1, w], "bot": [L2, w]}
        if rng.random() < 0.5:
            bp = [(-u, v) for u, v in bp]
        tops.append(tp)
        L = partner[t]
        bots[L] = bp
        tdesc.append(td)
        bdesc[L] = bd
        tdata.append(dt)
    cv = Canvas(360, 270, "兩列共六個三角形")
    for t in range(3):
        f = make_fit(tops[t], t * 120 + 14, 32, 92, 80)
        cv.poly([f(u) for u in tops[t]], stroke="#2563eb", width=3)
        cv.text((t * 120 + 10, 22), circ[t], anchor="start", weight="bold")
    for j, L in enumerate("ABC"):
        f = make_fit(bots[L], j * 120 + 14, 172, 92, 80)
        cv.poly([f(u) for u in bots[L]], stroke="#16a34a", width=3)
        cv.text((j * 120 + 10, 162), L, anchor="start", weight="bold")
    intro = "下面有六個三角形，上列為 ①②③，下列為 A、B、C（圖為示意）。\n" + "\n".join(
        ["%s：%s" % (circ[t], tdesc[t]) for t in range(3)] + ["%s：%s" % (L, bdesc[L]) for L in "ABC"]) + \
        "\n每個上列三角形都恰好與一個下列三角形相似。"
    sets = {"SSS": ("SSS 相似：三組對應邊的長度成比例。", ["SAS 相似：兩組對應邊成比例，且夾角相等。", "AA 相似：兩組對應角相等。"]),
            "AA": ("AA 相似：兩組對應角相等。", ["SSS 相似：三組對應邊的長度成比例。", "SAS 相似：兩組對應邊成比例，且夾角相等。"]),
            "ISO": ("AA 與 SAS 都可以判定相似（兩者皆成立）。", ["只能用 SAS，不能用 AA。", "只能用 SSS 判定。"])}
    parts = []
    for t in range(3):
        parts.append(ABC("%s 的搭檔" % circ[t], "%s 的相似三角形是哪一個？" % circ[t],
                         ["圖中標示「%s」的三角形" % L for L in "ABC"], partner[t]))
    for t in range(3):
        c, w2 = sets[kinds[t]]
        o, l = _opts(rng, c, w2)
        parts.append(ABC("%s 的性質" % circ[t], "僅根據題目所給條件，%s 與其搭檔相似的判定性質，下列哪一項正確？" % circ[t], o, l))
    return {"intro": intro, "parts": parts, "svg": cv.svg(),
            "data": {"kinds": kinds, "partner": partner, "tri": tdata},
            "solution": ["比較三角形的角度或邊長比，找出搭檔。", "再依已知條件選擇 AA、SAS 或 SSS。"]}


@_reg(26)
def op26(rng):
    w = rng.randint(5, 12)
    h = rng.randint(max(3, int(math.ceil(0.6 * w))), w - 1)
    A, B, C, D = (0.0, 0.0), (float(w), 0.0), (float(w), float(h)), (0.0, float(h))
    G = (h * h / float(w), 0.0)
    tt = (D[0] * C[0] + D[1] * C[1]) / (w * w + h * h)
    E = (tt * C[0], tt * C[1])
    f = make_fit([A, B, C, D, G], 40, 30, 280, 200)
    cv = Canvas(360, 270, "長方形 ABCD，DG 垂直於對角線 AC")
    sp = [f(q) for q in (A, B, C, D)]
    cv.poly(sp, stroke="#2563eb", width=3)
    cv.line(f(A), f(C), stroke="#64748b", width=2.5, dash="6 4")
    cv.line(f(D), f(G), stroke="#16a34a", width=3)
    rightmark(cv, f(A), f(B), f(D))
    rightmark(cv, f(E), f(A), f(D))
    cen = centroid(sp)
    for q, nm in zip([A, B, C, D, E, G], "ABCDEG"):
        if nm=="E":
            x,y=f(q);cv.text((x+22,y+4),"E")
        else:vlabel(cv, f(q), cen, nm, d=14)
    c = "∠DAG=∠ABC=90°，且 ∠ADG 與 ∠BAC 都是 ∠DAC 的餘角而相等，兩組對應角相等，AA 相似。"
    wr = ["DG∥AC，所以同位角相等，故相似。", "DG=AC，所以兩個三角形全等，因此相似。"]
    o, l = _opts(rng, c, wr)
    intro = ("長方形 ABCD 中，%s，%s，連接對角線 AC。過 D 作 AC 的垂線，交 AC 於 E，並交 AB 於 G。" % (eq("AB", w), eq("BC", h)))
    parts = [YN("相似？", "%s 與 %s（D↔A、A↔B、G↔C）是否相似？" % (tri("DAG"), tri("ABC")), True),
             ABC("理由", "下列哪一個理由正確？", o, l),
             NUM("AG", "求 AG 的長", F(h * h, w))]
    return {"intro": intro, "parts": parts, "svg": cv.svg(),
            "data": {"w": w, "h": h},
            "solution": ["AA 相似，DA : AB = AG : BC。", "AG = DA × BC ÷ AB。"]}


@_reg(27)
def op27(rng):
    while True:
        v = rng.randint(2, 5)
        u = rng.randint(1, v - 1)
        s, t = rng.randint(1, 6), rng.randint(1, 6)
        if math.gcd(u, v) != 1 or s == t:
            continue
        d, e, c, p = u * s, u * t, v * s, v * t
        if not (d < p and e < c):
            continue
        lo, hi = abs(d - e) + 1, d + e - 1
        if lo > hi:
            continue
        x = rng.randint(lo, hi)
        break
    cosA = (d * d + e * e - x * x) / (2.0 * d * e)
    sinA = math.sqrt(max(1 - cosA * cosA, 0.0))
    A, B = (0.0, 0.0), (float(p), 0.0)
    C, D, E = (c * cosA, c * sinA), (float(d), 0.0), (e * cosA, e * sinA)
    f = make_fit([A, B, C, D, E], 40, 30, 280, 220)
    cv = Canvas(360, 290, "三角形 ABC 與不平行於 BC 的線段 DE")
    cv.line(f(D), f(E), stroke="#16a34a", width=3)
    sp = [f(q) for q in (A, B, C)]
    cv.poly(sp, stroke="#2563eb", width=3)
    cen = centroid(sp)
    for q, nm in zip([A, B, C, D, E], "ABCDE"):
        vlabel(cv, f(q), cen, nm)
    cr = "∠A 是共用角，且 AD:AC=AE:AB（夾 ∠A 的兩組邊成比例，D↔C、E↔B），所以 SAS 相似。"
    wr = ["DE∥BC，所以同位角相等，AA 相似。", "三組對應邊都成比例，所以是 SSS 相似。"]
    o, l = _opts(rng, cr, wr)
    intro = ("如圖，D 在 AB 上，E 在 AC 上。已知 %s，%s，%s，%s，%s。"
             % (eq("AD", d), eq("AC", c), eq("AE", e), eq("AB", p), eq("DE", x)))
    parts = [YN("相似？", "%s 與 %s（A↔A、D↔C、E↔B）是否相似？" % (tri("ADE"), tri("ACB")), True),
             ABC("理由", "下列哪一個理由正確？", o, l),
             NUM("BC", "求 BC 的長", F(x * v, u))]
    return {"intro": intro, "parts": parts, "svg": cv.svg(),
            "data": {"u": u, "v": v, "s": s, "t": t, "x": x},
            "solution": ["SAS 相似，DE : CB = AD : AC。", "CB = DE × AC ÷ AD。"]}


@_reg(28)
def op28(rng):
    a, b = rng.randint(30, 100), rng.randint(30, 60)
    c = 180 - a - b
    k = rng.choice([F(3, 2), F(2), F(3), F(1, 2), F(2, 3)])
    s0 = rng.randint(4, 12)
    ang_first = rng.random() < 0.5
    cl_ang = "把三個角都乘以縮放比，令 %s、%s、%s，並令 %s" % (angeq("A'", k * a), angeq("B'", k * b), angeq("C'", k * c), eq("B'C'", k * s0))
    cl_aa = "令 %s、%s，並令 %s" % (angeq("A'", a), angeq("B'", b), eq("B'C'", k * s0))
    ra = ("三角形內角和一定是 180°；各角乘以 k 後總和變成 k×180°，不等於 180°，所以這樣的三角形不存在，相似圖形的對應角相等而不是乘以 k。",
          ["縮放時角度也要跟著乘以縮放比，所以這個作法正確。", "只要邊長乘以 k 就好，角度可以任意訂。"])
    rb = ("兩組對應角相等（AA）就能使兩個三角形相似，且 B′C′ : BC = k，所以其他邊也都是 k 倍。",
          ["必須三組對應角都乘以 k 才相似。", "只知道一邊的長度，無法決定三角形的形狀，所以不能保證相似。"])
    order = [("ang", cl_ang, ra, False), ("aa", cl_aa, rb, True)]
    if not ang_first:
        order.reverse()
    parts = []
    for i, (kd, cl, rs, ok) in enumerate(order, 1):
        parts.append(YN("作法%s結果" % "一二"[i - 1], "作法%s：%s。這個作法能得到與 %s 相似、各邊為原來 %s 倍的三角形嗎？" % ("一二"[i - 1], cl, tri("ABC"), Mn(k)), ok))
        o, l = _opts(rng, rs[0], rs[1])
        parts.append(ABC("作法%s理由" % "一二"[i - 1], "對作法%s，下列哪一個理由正確？" % "一二"[i - 1], o, l))
    intro = ("%s 中，%s、%s、%s，%s。兩位同學各想作一個與它相似、各邊為原來 %s 倍的 %s（A↔A′、B↔B′、C↔C′）。"
             % (tri("ABC"), angeq("A", a), angeq("B", b), angeq("C", c), eq("BC", s0), Mn(k), tri("A'B'C'")))
    return {"intro": intro, "parts": parts, "svg": None,
            "data": {"angles": [a, b, c], "k": fs(k), "s0": s0, "kinds": [o[0] for o in order]},
            "solution": ["相似三角形對應角相等；內角和必為 180°。"]}


# ---------- assembly and public api ----------
def _part_contract(key, label, mode):
    if mode == "N":
        return {"key": key, "label": label, "checker": "rational_checker", "checker_key": "rational_checker",
                "equivalence_type": "numeric_equivalence"}
    return {"key": key, "label": label, "checker": "text_short_checker", "checker_key": "text_short_checker",
            "equivalence_type": "normalized_string", "input_type": "select",
            "choices": ["是", "否"] if mode == "Y" else ["A", "B", "C"]}


def _make(op, seed, order=None):
    if op not in OPS:
        raise ValueError("unknown domain_operation: %r" % (op,))
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be int")
    meta = OPS[op]
    spec = _GEN[meta["order"]](_rng(op, seed))
    parts = spec["parts"]
    if "".join(p["mode"] for p in parts) != meta["modes"]:
        raise AssertionError("field modes differ from contract for " + op)
    lines = [spec["intro"]]
    specs, answer, optmap = [], {}, {}
    for i, p in enumerate(parts, 1):
        key = "part_%d" % i
        lines.append("(%d) %s" % (i, p["prompt"]))
        if p["mode"] == "A":
            for L, tx in zip("ABC", p["options"]):
                lines.append("　(%s) %s" % (L, tx))
            optmap[key] = dict(zip("ABC", p["options"]))
        specs.append(_part_contract(key, "(%d) %s" % (i, p["label"]), p["mode"]))
        answer[key] = p["answer"]
    qt = "\n".join(lines)
    data = dict(spec["data"])
    data["options"] = optmap
    payload = {
        "question_text": qt, "question": qt,
        "correct_answer": dict(answer), "answer": dict(answer),
        "answer_type": "multi_part", "presentation_mode": "multiple_inputs",
        "component_id": meta["anchor"], "problem_type_id": op,
        "source_kind": meta["kind"], "stage": meta["stage"], "skill_id": meta["skill"],
        "variation_available": True, "handwriting_allowed": True,
        "answer_contract": {"answer_type": "multi_part", "checker": "multi_part_answer_checker", "parts": specs},
        "reference_solution": list(spec["solution"]),
        "domain_operation": op, "domain_key": _RAW_DOMAIN_KEY,
        "givens": {"seed": seed, "source_anchor_id": meta["anchor"]},
        "order": meta["order"] if order is None else order,
        "assessment_position": meta["pos"], "problem_data": data,
    }
    if spec.get("svg"):
        url = "data:image/svg+xml;base64," + base64.b64encode(spec["svg"].encode("utf-8")).decode("ascii")
        payload["image"] = url
        payload["visual"] = {"type": "svg", "image": url, "responsive": True,
                             "alt": "本題的原創示意圖", "view_box_min_width_px": 320}
    return payload


def build(*, seed, domain_operation, constraints=None):
    p = _make(domain_operation, seed)
    return {"domain_operation": domain_operation, "answer": dict(p["answer"]),
            "givens": {"seed": seed, "source_anchor_id": OPS[domain_operation]["anchor"]},
            "generation_fingerprint": __import__("hashlib").sha256((str(domain_operation)+"|"+str(seed)).encode()).hexdigest()}


def validate(envelope, *, constraints=None):
    try:
        op = envelope["domain_operation"]
        seed = envelope["givens"]["seed"]
        return build(seed=seed, domain_operation=op) == envelope
    except Exception:
        return False


def generate_payload(domain_operation, seed, order=None):
    return _make(domain_operation, seed, order)


def generate(order, seed):
    return _make(ORDER_OP[order], seed, order)


def adapt(matrix, *, domain_operation, **_):
    if domain_operation not in OPS:
        raise ValueError("unknown domain_operation: %r" % (domain_operation,))

    def _generate(order, seed):
        return _make(domain_operation, seed, order)
    return _generate


SCOPE=('junior_high', '數學3上', '1 相似形', '1-3 縮放與相似')
DOMAIN_KEY='junior_high.kangxuan_3up_13_scaling_and_similarity'
FORMAL={v["operation"]:v for v in ({'order': 1, 'operation': 'junior_kx_3up_13_src01', 'skill_id': 'jh_數學3上_ScalingFigures', 'source_anchor_id': 'junior_high_math_jh_3_up_1-3_in_class_practice_001_001', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'number')}, {'order': 2, 'operation': 'junior_kx_3up_13_src02', 'skill_id': 'jh_數學3上_ScalingFigures', 'source_anchor_id': 'junior_high_math_jh_3_up_1-3_example_001_002', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 3, 'operation': 'junior_kx_3up_13_src03', 'skill_id': 'jh_數學3上_ScalingFigures', 'source_anchor_id': 'junior_high_math_jh_3_up_1-3_example_002_003', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 4, 'operation': 'junior_kx_3up_13_src04', 'skill_id': 'jh_數學3上_ScalingFigures', 'source_anchor_id': 'junior_high_math_jh_3_up_1-3_in_class_practice_002_004', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'number', 'number')}, {'order': 5, 'operation': 'junior_kx_3up_13_src05', 'skill_id': 'jh_數學3上_SimilarPolygons', 'source_anchor_id': 'junior_high_math_jh_3_up_1-3_in_class_practice_003_005', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'yes_no', 'yes_no', 'yes_no', 'A_B_C')}, {'order': 6, 'operation': 'junior_kx_3up_13_src06', 'skill_id': 'jh_數學3上_SimilarPolygons', 'source_anchor_id': 'junior_high_math_jh_3_up_1-3_example_003_006', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'yes_no', 'A_B_C')}, {'order': 7, 'operation': 'junior_kx_3up_13_src07', 'skill_id': 'jh_數學3上_SimilarPolygons', 'source_anchor_id': 'junior_high_math_jh_3_up_1-3_in_class_practice_004_007', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 8, 'operation': 'junior_kx_3up_13_src08', 'skill_id': 'jh_數學3上_SimilarPolygons', 'source_anchor_id': 'junior_high_math_jh_3_up_1-3_example_004_008', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number')}, {'order': 9, 'operation': 'junior_kx_3up_13_src09', 'skill_id': 'jh_數學3上_SimilarPolygons', 'source_anchor_id': 'junior_high_math_jh_3_up_1-3_in_class_practice_005_009', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 10, 'operation': 'junior_kx_3up_13_src10', 'skill_id': 'jh_數學3上_TriangleSimilarityProperties', 'source_anchor_id': 'junior_high_math_jh_3_up_1-3_in_class_practice_006_010', 'source_kind': 'thinking', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 11, 'operation': 'junior_kx_3up_13_src11', 'skill_id': 'jh_數學3上_TriangleSimilarityProperties', 'source_anchor_id': 'junior_high_math_jh_3_up_1-3_example_005_011', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'number')}, {'order': 12, 'operation': 'junior_kx_3up_13_src12', 'skill_id': 'jh_數學3上_TriangleSimilarityProperties', 'source_anchor_id': 'junior_high_math_jh_3_up_1-3_in_class_practice_007_012', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'number')}, {'order': 13, 'operation': 'junior_kx_3up_13_src13', 'skill_id': 'jh_數學3上_TriangleSimilarityProperties', 'source_anchor_id': 'junior_high_math_jh_3_up_1-3_example_006_013', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'number')}, {'order': 14, 'operation': 'junior_kx_3up_13_src14', 'skill_id': 'jh_數學3上_TriangleSimilarityProperties', 'source_anchor_id': 'junior_high_math_jh_3_up_1-3_in_class_practice_008_014', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'number')}, {'order': 15, 'operation': 'junior_kx_3up_13_src15', 'skill_id': 'jh_數學3上_TriangleSimilarityProperties', 'source_anchor_id': 'junior_high_math_jh_3_up_1-3_in_class_practice_009_015', 'source_kind': 'thinking', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 16, 'operation': 'junior_kx_3up_13_src16', 'skill_id': 'jh_數學3上_TriangleSimilarityProperties', 'source_anchor_id': 'junior_high_math_jh_3_up_1-3_in_class_practice_010_016', 'source_kind': 'thinking', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 17, 'operation': 'junior_kx_3up_13_src17', 'skill_id': 'jh_數學3上_TriangleSimilarityProperties', 'source_anchor_id': 'junior_high_math_jh_3_up_1-3_example_007_017', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'A_B_C')}, {'order': 18, 'operation': 'junior_kx_3up_13_src18', 'skill_id': 'jh_數學3上_TriangleSimilarityProperties', 'source_anchor_id': 'junior_high_math_jh_3_up_1-3_in_class_practice_011_018', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'yes_no', 'yes_no')}, {'order': 19, 'operation': 'junior_kx_3up_13_src19', 'skill_id': 'jh_數學3上_ScalingFigures', 'source_anchor_id': 'junior_high_math_jh_3_up_1-3_in_class_practice_012_019', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 20, 'operation': 'junior_kx_3up_13_src20', 'skill_id': 'jh_數學3上_SimilarPolygons', 'source_anchor_id': 'junior_high_math_jh_3_up_1-3_in_class_practice_013_020', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 21, 'operation': 'junior_kx_3up_13_src21', 'skill_id': 'jh_數學3上_SimilarPolygons', 'source_anchor_id': 'junior_high_math_jh_3_up_1-3_in_class_practice_014_021', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 22, 'operation': 'junior_kx_3up_13_src22', 'skill_id': 'jh_數學3上_TriangleSimilarityProperties', 'source_anchor_id': 'junior_high_math_jh_3_up_1-3_in_class_practice_015_022', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 23, 'operation': 'junior_kx_3up_13_src23', 'skill_id': 'jh_數學3上_ScalingFigures', 'source_anchor_id': 'junior_high_math_jh_3_up_1-3_exercise_001_023', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 1, 'grading': 'objective', 'modes': ('A_B_C', 'number')}, {'order': 24, 'operation': 'junior_kx_3up_13_src24', 'skill_id': 'jh_數學3上_SimilarPolygons', 'source_anchor_id': 'junior_high_math_jh_3_up_1-3_exercise_002_024', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 2, 'grading': 'objective', 'modes': ('number',)}, {'order': 25, 'operation': 'junior_kx_3up_13_src25', 'skill_id': 'jh_數學3上_TriangleSimilarityProperties', 'source_anchor_id': 'junior_high_math_jh_3_up_1-3_exercise_003_025', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 3, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C', 'A_B_C', 'A_B_C', 'A_B_C', 'A_B_C')}, {'order': 26, 'operation': 'junior_kx_3up_13_src26', 'skill_id': 'jh_數學3上_TriangleSimilarityProperties', 'source_anchor_id': 'junior_high_math_jh_3_up_1-3_exercise_004_026', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 4, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'number')}, {'order': 27, 'operation': 'junior_kx_3up_13_src27', 'skill_id': 'jh_數學3上_TriangleSimilarityProperties', 'source_anchor_id': 'junior_high_math_jh_3_up_1-3_exercise_005_027', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 5, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'number')}, {'order': 28, 'operation': 'junior_kx_3up_13_src28', 'skill_id': 'jh_數學3上_TriangleSimilarityProperties', 'source_anchor_id': 'junior_high_math_jh_3_up_1-3_exercise_006_028', 'source_kind': 'challenge', 'stage': 'assessment', 'assessment_position': 6, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'yes_no', 'A_B_C')})}

# Host integration: metadata derived from exact abstract contract, no raw source.
import json as _host_json
import re as _host_re
import base64 as _host_b64
import hashlib as _host_sha
import random as _host_random
_raw_generate=globals().get("generate")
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
    if order in (1, 18, 23) and payload.get("visual_spec"):
        payload["visual_spec"]["choice_panels"]=True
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
