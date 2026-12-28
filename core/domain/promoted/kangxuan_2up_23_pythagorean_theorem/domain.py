# -*- coding: utf-8 -*-
"""MathB Gencode V3 candidate for junior high 數學2上 2-3 畢氏定理 (28 operations).

Stdlib only.  Exact arithmetic uses fractions.Fraction and a small squarefree
radical class (Rad).  All figures are original SVG, base64 encoded, drawn from
the real numbers of the problem and never labelled with the answers.

Public API
    Build(*, seed, domain_operation, constraints=None) -> envelope
    Validate(envelope, *, domain_operation=None)       -> bool (exact rebuild)
    adapt(envelope, *, domain_operation)               -> full payload
    Generate(order, seed)                              -> full payload
    anchor(op), skill_for(op), stage(op), source_kind(op)
    SCOPE, SKILLS, OPERATIONS (op -> order)
"""
from __future__ import annotations

import base64
import json
import math
import random
from fractions import Fraction
from xml.sax.saxutils import escape

DOMAIN_KEY = "junior_high.kangxuan_2up_23_pythagorean_theorem"
SCOPE = ("junior_high", "數學2上", "2 平方根與畢氏定理", "2-3 畢氏定理")

_D = "jh_數學2上_DiscoveringPythagoreanTheorem"
_A = "jh_數學2上_ApplicationsOfPythagoreanTheorem"
_F = "jh_數學2上_DistanceFormulaOnCartesianPlane"
SKILLS = (_D, _A, _F)

_P = "junior_high_math_jh_2_up_2-3_"
_TE, _IC, _CC = "textbook_example", "in_class_practice", "concept_check"
_SA, _CH = "section_assessment", "challenge"
_TABLE = [
    (1, _D, "example_001_001", _TE, "basic"),
    (2, _D, "in_class_practice_001_002", _IC, "advanced"),
    (3, _D, "example_002_003", _TE, "basic"),
    (4, _D, "in_class_practice_002_004", _IC, "advanced"),
    (5, _A, "example_003_005", _TE, "basic"),
    (6, _A, "in_class_practice_003_006", _IC, "advanced"),
    (7, _A, "example_004_007", _TE, "basic"),
    (8, _A, "in_class_practice_004_008", _IC, "advanced"),
    (9, _A, "example_005_009", _TE, "basic"),
    (10, _A, "in_class_practice_005_010", _IC, "advanced"),
    (11, _A, "example_006_011", _TE, "basic"),
    (12, _A, "in_class_practice_006_012", _IC, "advanced"),
    (13, _A, "example_007_013", _TE, "basic"),
    (14, _A, "in_class_practice_007_014", _IC, "advanced"),
    (15, _F, "example_008_015", _TE, "basic"),
    (16, _F, "in_class_practice_008_016", _IC, "advanced"),
    (17, _F, "example_009_017", _TE, "basic"),
    (18, _F, "in_class_practice_009_018", _IC, "advanced"),
    (19, _D, "in_class_practice_010_019", _CC, "basic"),
    (20, _D, "in_class_practice_011_020", _CC, "basic"),
    (21, _A, "in_class_practice_012_021", _CC, "basic"),
    (22, _F, "in_class_practice_013_022", _CC, "basic"),
    (23, _D, "exercise_001_023", _SA, "assessment"),
    (24, _A, "exercise_002_024", _SA, "assessment"),
    (25, _A, "exercise_003_025", _SA, "assessment"),
    (26, _A, "exercise_004_026", _SA, "assessment"),
    (27, _F, "exercise_005_027", _SA, "assessment"),
    (28, _D, "exercise_006_028", _CH, "assessment"),
]
OPERATIONS = {"junior_kx_2up_23_src%02d" % t[0]: t[0] for t in _TABLE}
_BY_ORDER = {v: k for k, v in OPERATIONS.items()}

_E, _N, _Y = "expression", "number", "yes_no"
_MODES = {
    1: (_E, _E, _E), 2: (_E, _E, _E), 3: (_N, _E), 4: (_E, _E), 5: (_E, _E),
    6: (_N,), 7: (_E, _E), 8: (_E,), 9: (_E, _E), 10: (_E, _E, _E), 11: (_E,),
    12: (_N,), 13: (_N, _N), 14: (_N,), 15: (_N, _N), 16: (_N, _N), 17: (_E,),
    18: (_E,), 19: (_Y,), 20: (_Y,), 21: (_Y,), 22: (_Y,), 23: (_E, _E, _E),
    24: (_E, _E), 25: (_E,), 26: (_N,), 27: (_E, _E), 28: (_Y, _Y),
}
_CIRCLED = "①②③④"
MINUS = "−"


def _entry(op):
    if op not in OPERATIONS:
        raise ValueError("unknown domain_operation: %r" % (op,))
    return _TABLE[OPERATIONS[op] - 1]


def anchor(op):
    return _P + _entry(op)[2]


def skill_for(op):
    return _entry(op)[1]


def stage(op):
    return _entry(op)[4]


def source_kind(op):
    return _entry(op)[3]


# ----------------------------------------------------------------- exact math
def _issq(n):
    return n >= 0 and math.isqrt(n) ** 2 == n


def _sqfree(n):
    """n = k*k*d with d squarefree."""
    k, d, p = 1, n, 2
    while p * p <= d:
        q = p * p
        while d % q == 0:
            d //= q
            k *= p
        p += 1
    return k, d


def fnum(x):
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


class Rad:
    """sum of c_d * sqrt(d) with squarefree d (d=1 is the rational part)."""

    __slots__ = ("t",)

    def __init__(self, t=None):
        self.t = {d: Fraction(c) for d, c in (t or {}).items() if c != 0}

    @classmethod
    def rat(cls, x):
        return cls({1: Fraction(x)})

    @classmethod
    def sqrt(cls, q):
        q = Fraction(q)
        if q < 0:
            raise ValueError("negative radicand")
        if q == 0:
            return cls()
        k, d = _sqfree(q.numerator * q.denominator)
        return cls({d: Fraction(k, q.denominator)})

    def __add__(self, o):
        o = _r(o)
        t = dict(self.t)
        for d, c in o.t.items():
            t[d] = t.get(d, 0) + c
        return Rad(t)

    __radd__ = __add__

    def __neg__(self):
        return Rad({d: -c for d, c in self.t.items()})

    def __sub__(self, o):
        return self + (-_r(o))

    def __mul__(self, o):
        o = _r(o)
        t = {}
        for d1, c1 in self.t.items():
            for d2, c2 in o.t.items():
                k, d = _sqfree(d1 * d2)
                t[d] = t.get(d, 0) + c1 * c2 * k
        return Rad(t)

    __rmul__ = __mul__

    def __truediv__(self, q):
        q = Fraction(q)
        return Rad({d: c / q for d, c in self.t.items()})

    def __eq__(self, o):
        return isinstance(o, Rad) and self.t == o.t

    def __hash__(self):
        return hash(tuple(sorted(self.t.items())))

    def value(self):
        return sum(float(c) * math.sqrt(d) for d, c in self.t.items())

    def text(self):
        if not self.t:
            return "0"
        parts = []
        for d in sorted(self.t):
            c = self.t[d]
            n, m = abs(c).numerator, abs(c).denominator
            if d == 1:
                body = fnum(abs(c))
            else:
                body = ("" if n == 1 else "%d*" % n) + "sqrt(%d)" % d
                if m != 1:
                    body += "/%d" % m
            parts.append(("-" if c < 0 else "+", body))
        out = ("-" if parts[0][0] == "-" else "") + parts[0][1]
        for sg, b in parts[1:]:
            out += sg + b
        return out


def _r(o):
    return o if isinstance(o, Rad) else Rad.rat(o)


# ----------------------------------------------------------- integer triples
ALL = sorted((a, b, math.isqrt(a * a + b * b)) for a in range(3, 100) for b in range(a + 1, 100)
             if _issq(a * a + b * b) and math.isqrt(a * a + b * b) <= 100)
_LEG = {}
for _a, _b, _c in ALL:
    _LEG.setdefault(_a, []).append((_b, _c))
    _LEG.setdefault(_b, []).append((_a, _c))
_SHARED_LEG = {h: sorted(v) for h, v in _LEG.items() if len(v) >= 2}
_BYHYP = {}
for _a, _b, _c in ALL:
    _BYHYP.setdefault(_c, []).append((_a, _b))
_HYP2 = sorted(c for c, v in _BYHYP.items() if len(v) >= 2)


# ------------------------------------------------------------------ svg parts
def _f(v):
    s = "%.2f" % v
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def _svg(w, h, body):
    w, h = int(math.ceil(w)), int(math.ceil(h))
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">'
            '<rect width="%d" height="%d" fill="#ffffff"/>' % (w, h, w, h, w, h)
            + "".join(body) + "</svg>")


def _t(x, y, s, anchor_="middle", size=15):
    return ('<text x="%s" y="%s" font-size="%d" text-anchor="%s" font-family="sans-serif" '
            'fill="#111">%s</text>' % (_f(x), _f(y + 5), size, anchor_, escape(str(s))))


def _ln(p, q, cls="seg", stroke="#222", w=2, dash=None):
    da = ' stroke-dasharray="%s"' % dash if dash else ""
    return ('<line class="%s" x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s"%s/>'
            % (cls, _f(p[0]), _f(p[1]), _f(q[0]), _f(q[1]), stroke, w, da))


def _poly(pts, cls, stroke="#222", fill="none", w=2, dash=None):
    ps = " ".join(_f(x) + "," + _f(y) for x, y in pts)
    da = ' stroke-dasharray="%s"' % dash if dash else ""
    return ('<polygon class="%s" points="%s" fill="%s" stroke="%s" stroke-width="%s"%s/>'
            % (cls, ps, fill, stroke, w, da))


def _rmark(v, p1, p2, s=10.0):
    def unit(p):
        dx, dy = p[0] - v[0], p[1] - v[1]
        L = math.hypot(dx, dy) or 1.0
        return dx / L, dy / L
    u1, u2 = unit(p1), unit(p2)
    a = (v[0] + u1[0] * s, v[1] + u1[1] * s)
    b = (a[0] + u2[0] * s, a[1] + u2[1] * s)
    c = (v[0] + u2[0] * s, v[1] + u2[1] * s)
    return ('<path class="right-angle" d="M %s %s L %s %s L %s %s" fill="none" '
            'stroke="#222" stroke-width="1.5"/>' % (_f(a[0]), _f(a[1]), _f(b[0]), _f(b[1]),
                                                     _f(c[0]), _f(c[1])))


def _seglabel(p, q, txt, off=14.0, flip=False):
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = dy / L, -dx / L
    if flip:
        nx, ny = -nx, -ny
    return _t((p[0] + q[0]) / 2 + nx * off, (p[1] + q[1]) / 2 + ny * off, txt)


def _tri_panel(ox, oy, a, b, la, lb, lc, box=(150, 110), alt=None):
    a, b = float(a), float(b)
    s = min(box[0] / a, box[1] / b)
    by = oy + box[1]
    P0, P1, P2 = (ox, by), (ox + a * s, by), (ox, by - b * s)
    out = [_poly([P0, P1, P2], "tri"), _rmark(P0, P1, P2),
           _seglabel(P0, P1, la, 16, True), _seglabel(P2, P0, lb, 16, True),
           _seglabel(P1, P2, lc, 14, True)]
    if alt:
        dx, dy = P2[0] - P1[0], P2[1] - P1[1]
        t = ((P0[0] - P1[0]) * dx + (P0[1] - P1[1]) * dy) / (dx * dx + dy * dy)
        F = (P1[0] + t * dx, P1[1] + t * dy)
        out += [_ln(P0, F, "altitude", dash="5,3"),
                _rmark(F, P0, P1, s=min(9.0, 0.3 * math.hypot(F[0] - P0[0], F[1] - P0[1]))),
                _seglabel(P0, F, alt, 22, True)]
    return out


def _iso_svg(s, b, hlabel=None):
    h = math.sqrt(s * s - b * b / 4.0)
    u = min(260.0 / b, 170.0 / h)
    ox, top = 40.0, 24.0
    by = top + h * u
    A, B1, B2 = (ox + b * u / 2, top), (ox, by), (ox + b * u, by)
    M = (A[0], by)
    out = [_poly([A, B1, B2], "iso"), _ln(A, M, "altitude", dash="5,3"),
           _rmark(M, A, B2, s=min(9.0, 0.3 * h * u)),
           _seglabel(B1, A, s, 14), _seglabel(A, B2, s, 14), _seglabel(B1, B2, b, 16, True)]
    if hlabel:
        out.append(_seglabel(A, M, hlabel, 14))
    return _svg(ox + b * u + 60, by + 50, out)


def _plane(points, segs=(), closed=None):
    xs = [0] + [p[0] for p in points.values()]
    ys = [0] + [p[1] for p in points.values()]
    x0, x1, y0, y1 = min(xs) - 1, max(xs) + 1, min(ys) - 1, max(ys) + 1
    u = min(32.0, 360.0 / (x1 - x0), 300.0 / (y1 - y0))
    ml, mr, mt, mb = 24.0, 90.0, 24.0, 24.0

    def X(x):
        return ml + (x - x0) * u

    def Y(y):
        return mt + (y1 - y) * u
    out = []
    for i in range(x0, x1 + 1):
        out.append(_ln((X(i), Y(y0)), (X(i), Y(y1)), "grid", "#dddddd", 1))
    for j in range(y0, y1 + 1):
        out.append(_ln((X(x0), Y(j)), (X(x1), Y(j)), "grid", "#dddddd", 1))
    out.append(_ln((X(x0), Y(0)), (X(x1), Y(0)), "axis", "#444444", 1.5))
    out.append(_ln((X(0), Y(y0)), (X(0), Y(y1)), "axis", "#444444", 1.5))
    out += [_t(X(x1) + 12, Y(0), "x"), _t(X(0), Y(y1) - 12, "y"), _t(X(0) - 9, Y(0) + 13, "O")]
    if closed:
        out.append(_poly([(X(points[n][0]), Y(points[n][1])) for n in closed], "track",
                         "#1f5fbf", "none", 3))
    for a, b in segs:
        out.append(_ln((X(points[a][0]), Y(points[a][1])), (X(points[b][0]), Y(points[b][1])),
                       "seg", "#1f5fbf", 2.5))
    for n, (x, y) in points.items():
        cx, cy = X(x), Y(y)
        out.append('<circle id="pt-%s" class="pt" cx="%s" cy="%s" r="4" fill="#c0392b"/>'
                   % (n, _f(cx), _f(cy)))
        # Draw point letters in a contrasting white badge; keep full
        # coordinates in a dedicated legend below the grid, not across axes.
        lx=cx+13 if x<=0 else cx-13;ly=cy-13 if y>=0 else cy+13
        out.append('<rect x="%s" y="%s" width="20" height="20" rx="3" fill="white" stroke="#b0b0b0"/>' % (_f(lx-10),_f(ly-10)))
        out.append(_t(lx,ly,n,size=15))
    W=max(ml+(x1-x0)*u+mr,280);bottom=Y(y0)+24
    for i,(n,(x,y)) in enumerate(points.items()):
        out.append(_t(20+(i%2)*(W/2),bottom+(i//2)*25,"%s(%d, %d)"%(n,x,y),"start",18))
    return _svg(W,bottom+((len(points)+1)//2)*25+10,out)


# ------------------------------------------------------------------ operations
def _non_square(r, lo, hi):
    while True:
        p, q = r.randint(lo, hi), r.randint(lo, hi)
        if p != q and not _issq(p * p + q * q):
            return p, q


def _hyp(x, y):
    return math.isqrt(x * x + y * y)


def _g01(r):
    p, q = _non_square(r, 2, 9)
    x, y, _z = r.choice([t for t in ALL if t[2] <= 30])
    if r.random() < 0.5:
        x, y = y, x
    c = r.randint(5, 13)
    a = r.randint(2, c - 1)
    b = math.sqrt(c * c - a * a)
    out = (_tri_panel(40, 20, p, q, p, q, "c") + _tri_panel(230, 20, x, y, x, y, "c")
           + _tri_panel(420, 20, a, b, a, "b", c))
    text = ("如圖,有三個直角三角形。①兩股長分別為 %d 與 %d,求斜邊 c 的長。"
            "②兩股長分別為 %d 與 %d,求斜邊 c 的長。③斜邊長為 %d,一股長為 %d,求另一股 b 的長。"
            "(答案請化為最簡根式)" % (p, q, x, y, c, a))
    return text, _svg(620, 175, out), [
        (_E, Rad.sqrt(p * p + q * q)), (_E, Rad.sqrt(x * x + y * y)), (_E, Rad.sqrt(c * c - a * a))]


def _g02(r):
    x, y, _z = r.choice([t for t in ALL if t[2] <= 30])
    if r.random() < 0.5:
        x, y = y, x
    while True:
        c = r.randint(6, 16)
        a = r.randint(2, c - 1)
        if not _issq(c * c - a * a):
            break
    while True:
        u, v, _w = r.choice([t for t in ALL if t[2] <= 40])
        if (u, v) != (x, y) and (v, u) != (x, y):
            break
    if r.random() < 0.5:
        u, v = v, u
    b = math.sqrt(c * c - a * a)
    out = (_tri_panel(40, 20, x, y, x, y, "c") + _tri_panel(230, 20, a, b, a, "b", c)
           + _tri_panel(420, 20, u, v, u, v, "c"))
    text = ("如圖,有三個直角三角形。①兩股長分別為 %d 與 %d,求斜邊 c 的長。"
            "②斜邊長為 %d,一股長為 %d,求另一股 b 的長。③兩股長分別為 %d 與 %d,求斜邊 c 的長。"
            "(答案請化為最簡根式)" % (x, y, c, a, u, v))
    return text, _svg(620, 175, out), [
        (_E, Rad.rat(_hyp(x, y))), (_E, Rad.sqrt(c * c - a * a)), (_E, Rad.rat(_hyp(u, v)))]


def _g03(r):
    x, y, z = r.choice([t for t in ALL if t[2] <= 20])
    if r.random() < 0.5:
        x, y = y, x
    a, h, m = x, y, z
    e = r.randint(1, 6)
    sc = min(240.0 / (a + e), 150.0 / h)
    ox, oy = 50.0, 25.0
    D, A = (ox, oy + h * sc), (ox, oy)
    B, C = (ox + a * sc, D[1]), (ox + (a + e) * sc, D[1])
    out = [_ln(A, D, "seg"), _ln(D, C, "seg"), _ln(A, B, "seg"), _ln(A, C, "seg"),
           _rmark(D, A, B), _t(A[0] - 14, A[1] - 12, "A"), _t(D[0] - 14, D[1] + 14, "D"),
           _t(B[0], B[1] + 38, "B"), _t(C[0] + 12, C[1] + 14, "C"),
           _seglabel(A, D, h, 14, True), _seglabel(A, B, m, 14, True), _seglabel(A, C, "b", 14),
           _seglabel(D, B, "a", 16, True), _seglabel(B, C, e, 16, True)]
    text = ("如圖,B 在 DC 上,∠D 為直角。已知 AD=%d,AB=%d,BC=%d。①求 DB 的長 a;②求 AC 的長 b(化為最簡根式)。"
            % (h, m, e))
    return text, _svg(ox + (a + e) * sc + 70, D[1] + 60, out), [(_N, Fraction(a)),
                                                               (_E, Rad.sqrt(h * h + (a + e) ** 2))]


def _g04(r):
    p, q = _non_square(r, 2, 9)
    d2 = p * p + q * q
    d = math.sqrt(d2)
    rr = r.randint(2, math.isqrt(d2 - 1))
    ad2 = d2 - rr * rr
    ad = math.sqrt(ad2)
    Bm = (p * p / d, p * q / d)
    Dm = (ad2 / d, -ad * rr / d)
    hB, hD = Bm[1], -Dm[1]
    sc = min(260.0 / d, 170.0 / (hB + hD))
    ox, oy = 40.0, 25.0 + hB * sc

    def pt(m):
        return (ox + m[0] * sc, oy - m[1] * sc)
    A, B, C, D = pt((0, 0)), pt(Bm), pt((d, 0)), pt(Dm)
    out = [_poly([A, B, C, D], "quad"), _ln(A, C, "diagonal", dash="5,3"),
           _rmark(B, A, C), _rmark(D, A, C),
           _t(A[0] - 14, A[1], "A"), _t(B[0], B[1] - 14, "B"), _t(C[0] + 14, C[1], "C"),
           _t(D[0], D[1] + 16, "D"),
           _seglabel(A, B, p, 14), _seglabel(B, C, q, 14), _seglabel(C, D, rr, 14),
           _seglabel(D, A, "x", 14), _seglabel(A, C, "c", 12, True)]
    text = ("如圖,四邊形 ABCD 中,∠B 與 ∠D 都是直角,AB=%d,BC=%d,CD=%d。"
            "①求對角線 AC 的長 c;②求 AD 的長 x。(答案請化為最簡根式)" % (p, q, rr))
    return text, _svg(ox + d * sc + 60, oy + hD * sc + 50, out), [
        (_E, Rad.sqrt(d2)), (_E, Rad.sqrt(ad2))]


def _g05(r):
    p, q = _non_square(r, 2, 9)
    n = p * p + q * q
    out = _tri_panel(60, 25, p, q, p, q, "c", box=(200, 140), alt="h")
    text = ("如圖,直角三角形的兩股長分別為 %d 與 %d,從直角頂點作斜邊的垂線,垂足為斜邊上的點。"
            "①求斜邊 c 的長;②求這條垂線(斜邊上的高)h 的長。(答案請化為最簡根式)" % (p, q))
    return text, _svg(320, 215, out), [(_E, Rad.sqrt(n)), (_E, Rad.sqrt(n) * Fraction(p * q, n))]


def _g06(r):
    while True:
        x, y, z = r.choice(ALL)
        if z <= 45:
            break
    a, b = (x, y) if r.random() < 0.5 else (y, x)
    out = _tri_panel(60, 25, a, b, a, "b", z, box=(200, 140), alt="h")
    text = ("如圖,直角三角形的斜邊長為 %d,一股長為 %d。從直角頂點作斜邊的垂線 h,求這條垂線(斜邊上的高)h 的長。"
            "(可用分數或小數作答)" % (z, a))
    return text, _svg(320, 215, out), [(_N, Fraction(a * b, z))]


def _iso_pick(r, slo, shi):
    s = r.randint(slo, shi)
    b = r.randint(2, int(1.6 * s))
    return s, b


def _iso_parts(s, b):
    h = Rad.sqrt(Fraction(4 * s * s - b * b, 4))
    return h, h * Fraction(b, 2)


def _g07(r):
    s, b = _iso_pick(r, 5, 13)
    h, area = _iso_parts(s, b)
    text = ("如圖,等腰三角形的兩腰長都是 %d,底邊長為 %d。①求底邊上的高 h;②求這個三角形的面積。"
            "(答案請化為最簡根式)" % (s, b))
    return text, _iso_svg(s, b, "h"), [(_E, h), (_E, area)]


def _g08(r):
    s, b = _iso_pick(r, 4, 15)
    text = ("如圖,等腰三角形的兩腰長都是 %d,底邊長為 %d,虛線為底邊上的高。求這個三角形的面積。"
            "(答案請化為最簡根式)" % (s, b))
    return text, _iso_svg(s, b), [(_E, _iso_parts(s, b)[1])]


def _g24(r):
    s, b = _iso_pick(r, 6, 17)
    h, area = _iso_parts(s, b)
    text = ("如圖,等腰三角形 ABC 的兩腰 AB、AC 都是 %d,底邊 BC 為 %d。①求底邊上的高 h;②求 △ABC 的面積。"
            "(答案請化為最簡根式)" % (s, b))
    return text, _iso_svg(s, b, "h"), [(_E, h), (_E, area)]


def _g09(r):
    n = r.randint(2, 12)
    text = "如圖,正三角形的邊長為 %d。①求高 h;②求面積。(答案請化為最簡根式)" % n
    return text, _iso_svg(n, n, "h"), [(_E, Rad({3: Fraction(n, 2)})),
                                      (_E, Rad({3: Fraction(n * n, 4)}))]


def _g10(r):
    s, n = r.randint(2, 8), r.randint(2, 5)
    u2 = min(300.0 / (n * s), 40.0, 150.0 / (1.9 * s))
    htri = 110 * math.sqrt(3) / 2
    hcomp = s * u2 * (1 + math.sqrt(3) / 2)
    by = 24 + max(hcomp, htri)
    L0, L1, L2, M = (30, by), (140, by), (85, by - htri), (85, by)
    out = [_poly([L0, L1, L2], "tri"), _ln(L2, M, "altitude", dash="5,3"), _rmark(M, L2, L1),
           _seglabel(L0, L1, s, 16, True), _seglabel(L2, M, "h", 14)]
    su = s * u2
    for i in range(n):
        x = 190 + i * su
        out.append(_poly([(x, by), (x + su, by), (x + su, by - su), (x, by - su)], "sq"))
        out.append(_poly([(x, by - su), (x + su, by - su), (x + su / 2, by - su - su * math.sqrt(3) / 2)],
                         "tri2"))
    out.append(_t(190 + su / 2, by + 18, s))
    text = ("邊長為 %d 的正三角形:①求高 h;②求面積。③如圖右,%d 個邊長為 %d 的正方形排成一列,"
            "每個正方形上方各接一個正三角形(邊長與正方形相同),求整個圖形的總面積。"
            "(答案請化為最簡根式)" % (s, n, s))
    return text, _svg(190 + n * su + 40, by + 40, out), [
        (_E, Rad({3: Fraction(s, 2)})), (_E, Rad({3: Fraction(s * s, 4)})),
        (_E, Rad({1: n * s * s, 3: Fraction(n * s * s, 4)}))]


def _g11(r):
    w, h = r.randint(3, 12), r.randint(4, 15)
    w2, h2 = 2 * w, h
    u = min(460.0 / (3 * w), 150.0 / h)
    ox, oy = 30.0, 30.0
    x2 = ox + w * u + 60
    R1 = [(ox, oy), (ox + w * u, oy), (ox + w * u, oy + h * u), (ox, oy + h * u)]
    R2 = [(x2, oy), (x2 + w2 * u, oy), (x2 + w2 * u, oy + h * u), (x2, oy + h * u)]
    out = [_poly(R1, "rect"), _ln(R1[0], R1[2], "diagonal", dash="5,3"), _poly(R2, "rect"),
           _ln(R2[0], R2[2], "diagonal", dash="5,3"),
           _seglabel(R1[0], R1[1], w, 14), _seglabel(R1[1], R1[2], h, 14),
           _seglabel(R2[0], R2[1], w2, 14), _seglabel(R2[1], R2[2], h2, 14),
           _t(ox + w * u / 2, oy + h * u + 22, "①"), _t(x2 + w2 * u / 2, oy + h * u + 22, "②")]
    text = ("某折疊式手機的螢幕是長方形。如圖①為折疊時:寬 %d 公分、高 %d 公分;如圖②為展開後:"
            "寬 %d 公分、高 %d 公分。展開後的對角線比折疊時的對角線長多少公分?(答案請化為最簡根式)"
            % (w, h, w2, h2))
    return text, _svg(x2 + w2 * u + 50, oy + h * u + 50, out), [
        (_E, Rad.sqrt(w2 * w2 + h2 * h2) - Rad.sqrt(w * w + h * h))]


def _g12(r):
    n, s = r.randint(2, 5), r.randint(2, 10)
    Dg = s * math.sqrt(2)
    u = min(280.0 / (n * Dg), 30.0)
    cx, y0 = 50 + Dg * u / 2, 20.0
    out = []
    for i in range(n):
        t = y0 + i * Dg * u
        top, rt = (cx, t), (cx + Dg * u / 2, t + Dg * u / 2)
        bot, lf = (cx, t + Dg * u), (cx - Dg * u / 2, t + Dg * u / 2)
        out.append(_poly([top, rt, bot, lf], "diamond"))
        if i == 0:
            out += [_rmark(rt, top, bot, s=8), _seglabel(top, rt, s, 14)]
    text = ("如圖,把 %d 個邊長都是 %d 公分的正方形轉成菱形的樣子,頂點對頂點由上往下疊成一直行。"
            "已知 √2 取 1.4,求這一直行由最上方頂點到最下方頂點的總長(公分)。" % (n, s))
    return text, _svg(100 + Dg * u + 20, y0 + n * Dg * u + 30, out), [(_N, Fraction(n * s) * Fraction("1.4"))]


def _g13(r):
    L = r.choice(_HYP2)
    (a1, b1), (a2, b2) = r.sample(_BYHYP[L], 2)
    combos = [(h1, f1, h2, f2) for (h1, f1) in ((a1, b1), (b1, a1)) for (h2, f2) in ((a2, b2), (b2, a2))
              if h2 > h1]
    h1, f1, h2, f2 = r.choice(combos)
    u = h2 - h1
    sc = min(240.0 / f1, 220.0 / h2)
    ox = 70.0
    by = 20 + h2 * sc
    O = (ox, by)

    def X(x):
        return ox + x * sc

    def Y(y):
        return by - y * sc
    out = [_ln((ox, Y(h2) - 12), O, "wall", "#444444", 4), _ln(O, (X(f1) + 20, by), "floor", "#444444", 4),
           _ln((X(f1), by), (ox, Y(h1)), "ladder"), _ln((X(f2), by), (ox, Y(h2)), "ladder2", dash="6,4"),
           _rmark(O, (ox, Y(h1)), (X(f1), by)),
           _seglabel((X(f1), by), (ox, Y(h1)), L, 14, True), _seglabel(O, (ox, Y(h1)), "h", 16),
           _seglabel((ox, Y(h1)), (ox, Y(h2)), u, 16), _seglabel(O, (X(f1), by), f1, 16, True),
           _seglabel((X(f2), by), (X(f1), by), "d", 34, True)]
    text = ("如圖,一支長 %d 公尺的梯子斜靠在牆上,梯腳離牆 %d 公尺。①求梯子頂端離地面的高度 h(公尺);"
            "②若梯子頂端沿牆向上滑動 %d 公尺(實線為原位置,虛線為新位置),求梯腳向牆移動的距離 d(公尺)。"
            % (L, f1, u))
    return text, _svg(X(f1) + 60, by + 60, out), [(_N, Fraction(h1)), (_N, Fraction(f1 - f2))]


def _g14(r):
    H = r.choice(sorted(_SHARED_LEG))
    (f0, L), (f1, D) = sorted(r.sample(_SHARED_LEG[H], 2), reverse=True)
    m = f0 - f1
    ext = L - D
    ext_x, ext_y = ext * f1 / D, ext * H / D
    top = H + ext_y
    sc = min(260.0 / (f0 + ext_x), 230.0 / top)
    ox = 50 + ext_x * sc
    by = 20 + top * sc

    def X(x):
        return ox + x * sc

    def Y(y):
        return by - y * sc
    T, F0, F1, E, O = (ox, Y(H)), (X(f0), by), (X(f1), by), (ox - ext_x * sc, Y(top)), (ox, by)
    out = [_ln(O, T, "wall", "#444444", 4), _ln(O, (X(f0) + 20, by), "floor", "#444444", 4),
           _ln(F0, T, "ladder0", "#888888", 2, "6,4"), _ln(F1, E, "ladder"),
           '<circle class="top" cx="%s" cy="%s" r="3" fill="#222"/>' % (_f(T[0]), _f(T[1])),
           _rmark(O, T, F0), _seglabel(F0, T, L, 14, True), _seglabel(O, T, H, 16),
           _seglabel(F1, F0, m, 16, True), _seglabel(T, E, "x", 14, True)]
    text = ("如圖,一支長 %d 公尺的梯子,頂端剛好靠在高 %d 公尺的牆頂(灰色虛線為原位置)。"
            "把梯腳向牆移近 %d 公尺後,梯子仍靠著牆頂(實線),梯子會超出牆頂 x 公尺,求 x(公尺)。"
            % (L, H, m))
    return text, _svg(X(f0) + 60, by + 60, out), [(_N, Fraction(L - D))]


def _g15(r):
    while True:
        x1, x2 = r.sample(range(1, 10), 2)
        y1, y2 = r.sample(range(1, 10), 2)
        y, x = r.randint(1, 9), r.randint(1, 9)
        pts = [(x1, y), (x2, y), (x, y1), (x, y2)]
        if len(set(pts)) == 4:
            break
    P = dict(zip("ABCD", pts))
    text = ("座標平面上有四點 A(%d, %d)、B(%d, %d)、C(%d, %d)、D(%d, %d)。①求 AB 的長;②求 CD 的長。"
            % tuple(v for p in pts for v in p))
    return text, _plane(P, [("A", "B"), ("C", "D")]), [(_N, Fraction(abs(x1 - x2))), (_N, Fraction(abs(y1 - y2)))]


def _g16(r):
    while True:
        x, y = r.randint(-8, 8), r.randint(-8, 8)
        y1, y2 = r.sample(range(-8, 9), 2)
        x1, x2 = r.sample(range(-8, 9), 2)
        pts = [(x, y1), (x, y2), (x1, y), (x2, y)]
        if len(set(pts)) == 4 and min(v for p in pts for v in p) < 0:
            break
    P = dict(zip("PQRS", pts))
    text = ("座標平面上有四點 P(%d, %d)、Q(%d, %d)、R(%d, %d)、S(%d, %d)。①求 PQ 的長;②求 RS 的長。"
            % tuple(v for p in pts for v in p))
    return text, _plane(P, [("P", "Q"), ("R", "S")]), [(_N, Fraction(abs(y1 - y2))), (_N, Fraction(abs(x1 - x2)))]


def _two_points(r, lo, hi, need_neg):
    while True:
        x1, y1, x2, y2 = [r.randint(lo, hi) for _ in range(4)]
        if x1 != x2 and y1 != y2 and (not need_neg or min(x1, y1, x2, y2) < 0):
            return x1, y1, x2, y2


def _g17(r):
    x1, y1, x2, y2 = _two_points(r, 1, 9, False)
    P = {"A": (x1, y1), "B": (x2, y2)}
    text = "座標平面上有兩點 A(%d, %d)、B(%d, %d),求 AB 的長。(答案請化為最簡根式)" % (x1, y1, x2, y2)
    return text, _plane(P, [("A", "B")]), [(_E, Rad.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2))]


def _g18(r):
    x1, y1, x2, y2 = _two_points(r, -8, 8, True)
    P = {"P": (x1, y1), "Q": (x2, y2)}
    text = "座標平面上有兩點 P(%d, %d)、Q(%d, %d),求 PQ 的長。(答案請化為最簡根式)" % (x1, y1, x2, y2)
    return text, _plane(P, [("P", "Q")]), [(_E, Rad.sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2))]


def _g19(r):
    x, y, z = r.choice([t for t in ALL if t[2] <= 40])
    sides = [x, y, z]
    if r.random() < 0.5:
        while True:
            cand = list(sides)
            cand[r.randrange(3)] += r.choice((-1, 1))
            if len(set(cand)) == 3 and min(cand) > 0:
                sides = cand
                break
    a, b, c = sorted(sides)
    text = "有三個正整數 a=%d、b=%d、c=%d,其中 c 是最長邊。請問 a²+b²=c² 是否成立?" % (a, b, c)
    return text, None, [(_Y, a * a + b * b == c * c)]


def _g20(r):
    form = r.random()
    if form < 0.4:
        p, q = r.sample(range(3, 20), 2)
        text = "直角三角形的兩邊長分別為 %d 公分與 %d 公分(題目未說明哪一邊是斜邊)。第三邊的長是否能唯一確定?" % (p, q)
        ans = False
    elif form < 0.5:
        p = r.randint(3, 20)
        text = "直角三角形的兩邊長分別為 %d 公分與 %d 公分(題目未說明哪一邊是斜邊)。第三邊的長是否能唯一確定?" % (p, p)
        ans = True
    elif form < 0.75:
        p, q = sorted(r.sample(range(3, 20), 2))
        text = "直角三角形的斜邊長為 %d 公分,一股長為 %d 公分。第三邊的長是否能唯一確定?" % (q, p)
        ans = True
    else:
        p, q = r.sample(range(3, 20), 2)
        text = "直角三角形的兩股長分別為 %d 公分與 %d 公分。第三邊(斜邊)的長是否能唯一確定?" % (p, q)
        ans = True
    return text, None, [(_Y, ans)]


def _g21(r):
    k = r.choice([n for n in range(2, 21) if not _issq(n)])
    if r.random() < 0.5:
        m = r.randint(1, 3)
        c, d = k * m, 4 * m
    else:
        c, d = r.choice([(k, 2), (k * k, 4), (k + 1, 4), (2 * k, 4)])
    text = "邊長為 √%d 的正三角形,面積是 %d√3/%d。這個說法是否正確?" % (k, c, d)
    return text, None, [(_Y, Fraction(c, d) == Fraction(k, 4))]


def _o(v):
    return str(v) if v >= 0 else "(%d)" % v


def _g22(r):
    want = r.random() < 0.5
    for _ in range(300):
        x1, y1, x2, y2 = [r.randint(-6, 8) for _ in range(4)]
        if (x1, y1) == (x2, y2):
            continue
        d2 = (x1 - x2) ** 2 + (y1 - y2) ** 2
        kind = r.choice(["ok", "ok2", "swap", "same"])
        u = {"ok": (x1, x2, y1, y2), "ok2": (x2, x1, y2, y1),
             "swap": (x1, y2, y1, x2), "same": (x1, y1, x2, y2)}[kind]
        val = (u[0] - u[1]) ** 2 + (u[2] - u[3]) ** 2
        if (val == d2) == want:
            break
    text = ("座標平面上有兩點 P(%d, %d)、Q(%d, %d)。小明計算 PQ=√((%s%s%s)²+(%s%s%s)²)。這個算式是否正確?"
            % (x1, y1, x2, y2, _o(u[0]), MINUS, _o(u[1]), _o(u[2]), MINUS, _o(u[3])))
    return text, None, [(_Y, val == d2)]


def _g23(r):
    p, q = _non_square(r, 2, 9)
    w, h = r.randint(3, 12), r.randint(3, 12)
    while w == h:
        h = r.randint(3, 12)
    out = _tri_panel(40, 20, p, q, p, q, "c")
    u = min(190.0 / w, 120.0 / h)
    ox, oy = 280.0, 25.0
    A, B = (ox, oy + h * u), (ox + w * u, oy + h * u)
    C, Dd = (ox + w * u, oy), (ox, oy)
    dx, dy = C[0] - A[0], C[1] - A[1]
    t = ((B[0] - A[0]) * dx + (B[1] - A[1]) * dy) / (dx * dx + dy * dy)
    F = (A[0] + t * dx, A[1] + t * dy)
    out += [_poly([A, B, C, Dd], "rect"), _ln(A, C, "diagonal"), _ln(B, F, "altitude", dash="5,3"),
            _rmark(F, B, C, s=8),
            _t(A[0] - 14, A[1] + 4, "A"), _t(B[0] + 12, B[1] + 14, "B"), _t(C[0] + 12, C[1] - 4, "C"),
            _t(Dd[0] - 12, Dd[1] - 4, "D"),
            _seglabel(A, B, w, 16, True), _seglabel(B, C, h, 14, True), _seglabel(A, C, "d", 14),
            _seglabel(B, F, "x", 14, True)]
    text = ("①如圖左,直角三角形的兩股長分別為 %d 與 %d,求斜邊 c 的長。"
            "②如圖右,長方形 ABCD 的長 AB=%d、寬 BC=%d,求對角線 AC 的長 d。"
            "③求頂點 B 到對角線 AC 的距離 x。(答案請化為最簡根式)" % (p, q, w, h))
    return text, _svg(ox + w * u + 50, oy + h * u + 55, out), [
        (_E, Rad.sqrt(p * p + q * q)), (_E, Rad.sqrt(w * w + h * h)),
        (_E, Rad.sqrt(Fraction((w * h) ** 2, w * w + h * h)))]


def _g25(r):
    s = r.randint(2, 12)
    u = 240.0 / (s * (1 + math.sqrt(3)))
    su, ht = s * u, s * u * math.sqrt(3) / 2
    x0, y0 = 30 + ht, 30 + ht
    Pq = [(x0, y0), (x0 + su, y0), (x0 + su, y0 + su), (x0, y0 + su)]
    out = [_poly(Pq, "sq")]
    cx, cy = x0 + su / 2, y0 + su / 2
    for (p, q) in zip(Pq, Pq[1:] + Pq[:1]):
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        nx, ny = mx - cx, my - cy
        L = math.hypot(nx, ny)
        apex = (mx + nx / L * ht, my + ny / L * ht)
        out.append(_poly([p, q, apex], "tri"))
    out.append(_t(cx, y0 + su - 14, s))
    text = "如圖,正方形的邊長為 %d,在它的四個邊上各向外作一個正三角形,得到四角星形。求此圖形的總面積。(答案請化為最簡根式)" % s
    return text, _svg(x0 + su + ht + 30, y0 + su + ht + 30, out), [(_E, Rad({1: s * s, 3: s * s}))]


def _g26(r):
    x, y, z = r.choice([t for t in ALL if t[2] <= 17])
    rr, q = (x, y) if r.random() < 0.5 else (y, x)
    W, H = q + 2 * rr, r.randint(3, 10)
    sl = z
    u = min(300.0 / W, 260.0 / (H + q))
    ox, oy = 40.0, 25.0

    def pt(x_, y_):
        return (ox + x_ * u, oy + (H + q - y_) * u)
    tape = [pt(0, 0), pt(W, 0), pt(W, H), pt(rr + q, H + q), pt(rr, H + q), pt(0, H)]
    lower = [pt(0, 0), pt(W, 0), pt(W, H), pt(0, H)]
    upper = [pt(rr, H), pt(rr + q, H), pt(rr + q, H + q), pt(rr, H + q)]
    out = [_poly(lower, "block", "#888888", "#f3f3f3", 1.5), _poly(upper, "block", "#888888", "#e6eef8", 1.5),
           _poly(tape, "tape", "#d00000", "none", 4), _rmark(tape[0], tape[1], tape[5], 9),
           _seglabel(tape[0], tape[1], W, 18, True), _seglabel(tape[1], tape[2], H, 18, True),
           _seglabel(tape[4], tape[3], q, 16)]
    text = ("如圖,下方長方形的寬為 %d 公分、高為 %d 公分;上方正方形的邊長為 %d 公分,置於下方長方形上方的正中央。"
            "紅色膠帶沿著整個圖形的外圍繞一圈,其中兩側各有一段斜邊,連接下方長方形上方的兩個頂點與上方正方形"
            "上方的兩個頂點。求紅色膠帶的總長(公分)。" % (W, H, q))
    return text, _svg(ox + W * u + 70, oy + (H + q) * u + 50, out), [(_N, Fraction(W + 2 * H + 2 * sl + q))]


def _convex(P):
    sg = set()
    for i in range(4):
        a, b, c = P[i], P[(i + 1) % 4], P[(i + 2) % 4]
        cr = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
        if cr == 0:
            return False
        sg.add(cr > 0)
    return len(sg) == 1


def _g27(r):
    quad = None
    for _ in range(4000):
        xa, xb = r.sample(range(-6, 9), 2)
        ya = r.randint(-6, 2)
        xc = r.randint(-6, 9)
        yc, yd = r.sample(range(-6, 9), 2)
        if xb == xc or ya == yc or xc == xa or yd == ya:
            continue
        P = [(xa, ya), (xb, ya), (xc, yc), (xc, yd)]
        if _convex(P):
            quad = P
            break
    if quad is None:
        quad = [(0, 0), (6, 0), (8, 3), (8, 9)]
    (xa, ya), (xb, _), (xc, yc), (_, yd) = quad
    Pd = dict(zip("ABCD", quad))
    text = ("賽車場的跑道有四個轉彎處 A(%d, %d)、B(%d, %d)、C(%d, %d)、D(%d, %d),"
            "依 A、B、C、D 的順序連成封閉跑道。其中 AB 是水平路段,CD 是垂直路段。"
            "①求 AB+CD 的長;②求 BC+DA 的長。(答案請化為最簡根式)" % tuple(v for p in quad for v in p))
    p1 = Rad.rat(abs(xb - xa) + abs(yc - yd))
    p2 = Rad.sqrt((xb - xc) ** 2 + (ya - yc) ** 2) + Rad.sqrt((xc - xa) ** 2 + (yd - ya) ** 2)
    return text, _plane(Pd, closed="ABCD"), [(_E, p1), (_E, p2)]


def _g28(r):
    x, y, _z = r.choice([t for t in ALL if t[2] <= 25])
    a, b = (x, y) if r.random() < 0.5 else (y, x)
    area_c = "兩股上正方形面積的平方和,等於斜邊上正方形面積的平方"
    per_c = "兩股上正方形周長的平方和,等於斜邊上正方形周長的平方"
    swap = r.random() < 0.5
    first, second = (per_c, area_c) if swap else (area_c, per_c)
    truth = {area_c: False, per_c: True}
    w, h = a + 2 * b, 2 * a + b
    u = min(300.0 / w, 300.0 / h)

    def pt(x_, y_):
        return (20 + (x_ + b) * u, 20 + (a + b - y_) * u)
    P, Q, n = (a, 0), (0, b), (b, a)
    out = [_poly([pt(0, 0), pt(a, 0), pt(a, -a), pt(0, -a)], "sq", "#222", "#fde9d9"),
           _poly([pt(0, 0), pt(0, b), pt(-b, b), pt(-b, 0)], "sq", "#222", "#dbeedd"),
           _poly([pt(*P), pt(*Q), pt(Q[0] + n[0], Q[1] + n[1]), pt(P[0] + n[0], P[1] + n[1])],
                 "sq", "#222", "#dde8f8"),
           _poly([pt(0, 0), pt(*P), pt(*Q)], "tri", "#222", "#ffffff"),
           _rmark(pt(0, 0), pt(*P), pt(*Q), 9)]
    text = ("如圖,直角三角形的兩股長分別為 %d 與 %d,分別以三邊為邊長向外作正方形。"
            "①判斷:「%s」是否正確?②判斷:「%s」是否正確?" % (a, b, first, second))
    c2 = a * a + b * b
    ref = ("設兩股為 a、b,斜邊為 c,則 a²+b²=c²。面積的平方和為 a⁴+b⁴,斜邊正方形面積的平方為 c⁴=(a²+b²)²,"
           "兩者差 2a²b²≠0,所以不成立(本題 %d²+%d²=%d,但 %d²=%d)。周長的平方和為 (4a)²+(4b)²=16(a²+b²)=16c²=(4c)²,"
           "所以成立。" % (a * a, b * b, a ** 4 + b ** 4, c2, c2 * c2))
    return text, _svg(40 + w * u, 40 + h * u, out), [(_Y, truth[first]), (_Y, truth[second])], ref


_GEN = {1: _g01, 2: _g02, 3: _g03, 4: _g04, 5: _g05, 6: _g06, 7: _g07, 8: _g08, 9: _g09, 10: _g10,
        11: _g11, 12: _g12, 13: _g13, 14: _g14, 15: _g15, 16: _g16, 17: _g17, 18: _g18, 19: _g19,
        20: _g20, 21: _g21, 22: _g22, 23: _g23, 24: _g24, 25: _g25, 26: _g26, 27: _g27, 28: _g28}


# -------------------------------------------------------------------- payload
def _rng(op, seed):
    return random.Random("%s|%s|%d" % (DOMAIN_KEY, op, seed))


def _check_seed(seed):
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed must be int")
    return seed


def _enc(mode, val):
    if mode == _E:
        return _r(val).text()
    if mode == _N:
        return fnum(val)
    return "是" if val else "否"


def _part_spec(i, mode):
    spec = {"key": "part_%d" % i, "label": _CIRCLED[i - 1], "input_type": mode, "choices": []}
    if mode == _E:
        spec.update(checker="expression_checker", checker_key="expression_checker",
                    equivalence_type="algebraic_equivalence")
    elif mode == _N:
        spec.update(checker="rational_checker", checker_key="rational_checker",
                    equivalence_type="exact_rational", accept_decimal=True)
    else:
        spec.update(checker="choice_checker", checker_key="choice_checker",
                    equivalence_type="exact_choice", choices=["是", "否"])
    return spec


def _payload(op, seed):
    _entry(op)
    order = OPERATIONS[op]
    res = _GEN[order](_rng(op, seed))
    text, svg, parts = res[0], res[1], res[2]
    modes = tuple(m for m, _ in parts)
    if modes != _MODES[order]:
        raise AssertionError("field modes differ from contract for %s" % op)
    answer = {"part_%d" % i: _enc(m, v) for i, (m, v) in enumerate(parts, 1)}
    payload = {
        "domain_key": DOMAIN_KEY, "domain_operation": op, "component_id": op,
        "problem_type_id": DOMAIN_KEY + "." + op, "skill_id": skill_for(op), "stage": stage(op),
        "source_kind": source_kind(op), "source_anchor_id": anchor(op),
        "question_text": text, "question": text,
        "answer": dict(answer), "correct_answer": dict(answer),
        "answer_contract": {"parts": [_part_spec(i, m) for i, m in enumerate(modes, 1)]},
        "image": base64.b64encode(svg.encode("utf-8")).decode("ascii") if svg else None,
        "image_mime": "image/svg+xml" if svg else None,
    }
    if len(res) > 3:
        payload["reference"] = res[3]
    return payload


def Build(*, seed, domain_operation, constraints=None):
    _entry(domain_operation)
    seed = _check_seed(seed)
    if constraints:
        raise ValueError("no constraints are supported by this candidate")
    p = _payload(domain_operation, seed)
    return {"domain_operation": domain_operation, "answer": dict(p["answer"]),
            "givens": {"seed": seed, "source_anchor_id": anchor(domain_operation)}}


def Validate(envelope, *, domain_operation=None):
    """True only if the envelope equals an exact rebuild from its own seed."""
    try:
        op = envelope["domain_operation"]
        if domain_operation is not None and op != domain_operation:
            return False
        return Build(seed=envelope["givens"]["seed"], domain_operation=op) == envelope
    except (KeyError, TypeError, ValueError):
        return False


def adapt(matrix, *, domain_operation):
    """Turn a same-operation Build envelope into the full payload."""
    if not isinstance(matrix, dict) or matrix.get("domain_operation") != domain_operation:
        raise ValueError("envelope belongs to a different operation")
    if not Validate(matrix, domain_operation=domain_operation):
        raise ValueError("envelope does not match an exact rebuild")
    return _payload(domain_operation, matrix["givens"]["seed"])


def Generate(order, seed):
    if isinstance(order, bool) or order not in _BY_ORDER:
        raise ValueError("order must be 1..28")
    return _payload(_BY_ORDER[order], _check_seed(seed))


build, validate, generate = Build, Validate, Generate


# MathB host binding (candidate remains gated on approved review).
_RAW_GENERATE = Generate
_RAW_ANCHOR, _RAW_SKILL, _RAW_STAGE = anchor, skill_for, stage

def _op(order):
    if type(order) is int and order in _BY_ORDER:return _BY_ORDER[order]
    if isinstance(order,str) and order in OPERATIONS:return order
    raise ValueError("unknown operation")

def anchor(order):return _RAW_ANCHOR(_op(order))
def skill_for(order):return _RAW_SKILL(_op(order))
def stage(order):return _RAW_STAGE(_op(order))
def mastery_for(order):return _op(order)
FORMAL={op:dict(order=n,operation=op,source_anchor_id=anchor(n),skill_id=skill_for(n),source_kind=source_kind(op),stage=stage(n),assessment_position=n-22 if n>=23 else None,grading="mixed_objective_reference" if n==28 else "objective") for op,n in OPERATIONS.items()}

def generate(order,seed):
    op=_op(order);n=OPERATIONS[op];q=_RAW_GENERATE(n,seed);meta=FORMAL[op]
    parts=[];answers=dict(q["answer"])
    for item in q["answer_contract"]["parts"]:
        part=dict(item);mode=part["input_type"]
        part["mode"]=mode
        if mode=="number":part.update(input_type="number",equivalence_type="numeric_equivalence")
        elif mode=="yes_no":part.update(input_type="select",checker="text_short_checker",checker_key="text_short_checker",equivalence_type="normalized_string",choices=["是","否"])
        else:part.update(input_type="text",equivalence_type="algebraic_equivalence")
        if n in (1,2,3,4,5,7,8,9,10,11,17,18,23,24,25,27) and mode in ("number","expression"):
            part.update(checker="expression_checker",checker_key="expression_checker",equivalence_type="algebraic_equivalence",required_form="simplest_radical")
        parts.append(part)
    text=q["question_text"];ref=[str(q["reference"])] if q.get("reference") else [f'{p["label"]} {answers[p["key"]]}' for p in parts]
    result=dict(question_text=text,question=text,answer=answers,correct_answer=dict(answers),answer_type="multi_part",presentation_mode="multiple_inputs",component_id=meta["source_anchor_id"],problem_type_id=op,source_kind=meta["stage"],stage=meta["stage"],skill_id=meta["skill_id"],domain_key=DOMAIN_KEY,source_order=n,assessment_position=meta["assessment_position"],grading=meta["grading"],variation_available=True,handwriting_allowed=True,reference_visibility="after_grade",reference_solution=ref,answer_contract=dict(answer_type="multi_part",checker="multi_part_answer_checker",parts=parts,grading=meta["grading"],presentation_mode="multiple_inputs"),input_mapping={p["key"]:p["label"] for p in parts})
    if q.get("image"):
        from core.junior_generated_visual import data_url
        if q.get("image_mime")!="image/svg+xml":raise ValueError("unexpected diagram format")
        result["image_base64"]=data_url([{"svg":base64.b64decode(q["image"],validate=True).decode("utf8")}])
        result["visual_spec"]={"kind":"image","placement":"stem","handwriting_allowed":True}
    return result

def build(*,seed,domain_operation,constraints=None):
    if constraints:raise ValueError("unsupported constraints")
    seed=_check_seed(random.SystemRandom().getrandbits(32) if seed is None else seed)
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
    except (KeyError,ValueError,TypeError):return None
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
