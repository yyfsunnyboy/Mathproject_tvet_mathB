# -*- coding: utf-8 -*-
"""3-2 尺規作圖 (junior_kangxuan_2down_32_compass_straightedge) -- 27 original operations.

Standard library only.  No network, no other files, no source art / QR.
Public API: build, validate, adapt, generate, check, SPEC.
Every figure is plain SVG (lines, dots, <path> arcs).  Each arc <path> carries
data-cx / data-cy / data-r so a test can verify that its end points really lie on the
stated circle (equal-radius relations are therefore exact, not decorative).
"""
import hashlib
import html
import math
import random
from fractions import Fraction

_P = "junior_high_math_jh_2_down_3-2_"
_S = [("example_001_001", "basic", "CC"), ("example_002_002", "basic", "CC"),
      ("in_class_practice_001_003", "advanced", "CC"), ("in_class_practice_002_004", "advanced", "CC"),
      ("example_003_005", "basic", "CC"), ("in_class_practice_003_006", "advanced", "CC"),
      ("example_004_007", "basic", "CC"), ("in_class_practice_004_008", "advanced", "CC"),
      ("example_005_009", "basic", "CC"), ("in_class_practice_005_010", "advanced", "YC"),
      ("in_class_practice_006_011", "advanced", "CC"), ("example_006_012", "basic", "CC"),
      ("in_class_practice_007_013", "advanced", "CN"), ("example_007_014", "basic", "CC"),
      ("example_008_015", "basic", "CC"), ("in_class_practice_008_016", "advanced", "CC"),
      ("in_class_practice_009_017", "advanced", "CC"), ("in_class_practice_010_018", "basic", "Y"),
      ("in_class_practice_011_019", "basic", "Y"), ("in_class_practice_012_020", "basic", "Y"),
      ("in_class_practice_013_021", "basic", "Y"), ("exercise_001_022", "assessment", "CC"),
      ("exercise_002_023", "assessment", "YC"), ("exercise_003_024", "assessment", "N"),
      ("exercise_004_025", "assessment", "YYYY"), ("exercise_005_026", "assessment", "CC"),
      ("exercise_006_027", "assessment", "YCYCYC")]
# (operation, source_anchor_id, stage, field modes) ; C=A_B_C  Y=yes_no  N=number
SPEC = [("junior_kx_2down_32_src%02d" % (i + 1), _P + a, st, m) for i, (a, st, m) in enumerate(_S)]
_ORDER = {s[0]: i + 1 for i, s in enumerate(SPEC)}
YN = ["是", "否"]
ABC = ["A", "B", "C"]


# ---------------------------------------------------------------- geometry helpers
def ang(c, p):
    return math.degrees(math.atan2(p[1] - c[1], p[0] - c[0]))


def nd(a):
    return (a + 180.0) % 360.0 - 180.0


def dist(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1])


def cinter(c1, r1, c2, r2):
    """Two intersections; first one lies to the left of c1->c2."""
    dx, dy = c2[0] - c1[0], c2[1] - c1[1]
    d = math.hypot(dx, dy)
    if d == 0 or d > r1 + r2 or d < abs(r1 - r2):
        return None
    a = (r1 * r1 - r2 * r2 + d * d) / (2 * d)
    h = math.sqrt(max(r1 * r1 - a * a, 0.0))
    mx, my = c1[0] + a * dx / d, c1[1] + a * dy / d
    return ((mx - h * dy / d, my + h * dx / d), (mx + h * dy / d, my - h * dx / d))


_STY = {"k": ("#222", 1.6, ""), "g": ("#2a6f97", 2.2, ""), "d": ("#888", 1.2, "4 3"),
        "h": ("#d62828", 3.6, ""), "arc": ("#1d6fd6", 1.3, ""), "arc2": ("#e07a00", 1.6, "")}


class Scene(object):
    """Collect primitives in math coordinates, then fit them into a responsive viewBox."""

    def __init__(self, w=320, h=210):
        self.w, self.h, self.items, self.pts = w, h, [], []
        self.f = (0.0, 0.0, 0.0, 1)

    def setf(self, ox=0.0, oy=0.0, rot=0.0, sy=1):
        self.f = (ox, oy, rot, sy)

    def T(self, p):
        ox, oy, rot, sy = self.f
        x, y, t = p[0], p[1] * sy, math.radians(rot)
        return (ox + x * math.cos(t) - y * math.sin(t), oy + x * math.sin(t) + y * math.cos(t))

    def seg(self, a, b, cls="k"):
        A, B = self.T(a), self.T(b)
        self.items.append(("L", A, B, cls))
        self.pts += [A, B]

    def arc(self, c, r, a0, a1, cls="arc"):
        rot, sy = self.f[2], self.f[3]
        if sy < 0:
            a0, a1 = -a1, -a0
        a0, a1 = a0 + rot, a1 + rot
        C = self.T(c)
        self.items.append(("A", C, r, a0, a1, cls))
        for i in range(7):
            t = math.radians(a0 + (a1 - a0) * i / 6.0)
            self.pts.append((C[0] + r * math.cos(t), C[1] + r * math.sin(t)))

    def circle(self, c, r, cls="arc"):
        self.arc(c, r, 0, 180, cls)
        self.arc(c, r, 180, 360, cls)

    def arc_at(self, c, r, p, span=24, cls="arc"):
        a = ang(c, p)
        self.arc(c, r, a - span, a + span, cls)

    def dot(self, p, label=None):
        P = self.T(p)
        self.items.append(("D", P, label, "dot"))
        self.pts.append(P)

    def tag(self, p, label):
        P = self.T(p)
        self.items.append(("D", P, label, "none"))
        self.pts.append(P)

    def svg(self, aria="尺規作圖示意圖"):
        xs, ys = [p[0] for p in self.pts], [p[1] for p in self.pts]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        m = 26.0
        bw, bh = max(x1 - x0, 1e-6), max(y1 - y0, 1e-6)
        k = min((self.w - 2 * m) / bw, (self.h - 2 * m) / bh)
        ex, ey = (self.w - bw * k) / 2.0, (self.h - bh * k) / 2.0

        def S(p):
            return (ex + (p[0] - x0) * k, self.h - (ey + (p[1] - y0) * k))
        c0 = S(((x0 + x1) / 2.0, (y0 + y1) / 2.0))
        o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" role="img" aria-label="%s" '
             'preserveAspectRatio="xMidYMid meet" style="width:100%%;height:auto;max-width:360px;display:block;'
             'margin:auto;background:#fff">' % (self.w, self.h, html.escape(aria))]
        labels = []
        for it in self.items:
            if it[0] == "L":
                a, b = S(it[1]), S(it[2])
                col, wd, da = _STY[it[3]]
                o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="%s"%s '
                         'stroke-linecap="round"/>' % (a[0], a[1], b[0], b[1], col, wd,
                                                       (' stroke-dasharray="%s"' % da) if da else ""))
            elif it[0] == "A":
                C, r, a0, a1, cls = it[1], it[2], it[3], it[4], it[5]
                col, wd, da = _STY[cls]
                st = S((C[0] + r * math.cos(math.radians(a0)), C[1] + r * math.sin(math.radians(a0))))
                en = S((C[0] + r * math.cos(math.radians(a1)), C[1] + r * math.sin(math.radians(a1))))
                cs = S(C)
                large = 1 if ((a1 - a0) % 360.0) > 180.0 else 0
                o.append('<path d="M%.2f %.2f A%.2f %.2f 0 %d 0 %.2f %.2f" fill="none" stroke="%s" '
                         'stroke-width="%s" data-cx="%.2f" data-cy="%.2f" data-r="%.2f"/>'
                         % (st[0], st[1], r * k, r * k, large, en[0], en[1], col, wd, cs[0], cs[1], r * k))
            else:
                P = S(it[1])
                if it[3] == "dot":
                    o.append('<circle cx="%.2f" cy="%.2f" r="3.2" fill="#222"/>' % P)
                if it[2]:
                    labels.append((P, it[2]))
        for P, lab in labels:
            dx, dy = P[0] - c0[0], P[1] - c0[1]
            n = math.hypot(dx, dy)
            if n < 1.0:
                dx, dy, n = 0.0, -1.0, 1.0
            tx = min(max(P[0] + 13 * dx / n, 10), self.w - 10)
            ty = min(max(P[1] + 13 * dy / n + 4, 12), self.h - 4)
            o.append('<text x="%.2f" y="%.2f" text-anchor="middle" font-size="13" font-family="sans-serif" '
                     'fill="#111" stroke="#fff" stroke-width="3" paint-order="stroke">%s</text>'
                     % (tx, ty, html.escape(lab)))
        o.append("</svg>")
        return "".join(o)


def bis_arcs(s, A, B, r1, r2, cls="arc", pad=10):
    """Equal/unequal-radius arcs centred at A and B around their intersections (local coords)."""
    I = cinter(A, r1, B, r2)
    d0 = ang(A, B)
    if I is None:
        s.arc(A, r1, d0 - 35, d0 + 35, cls)
        s.arc(B, r2, d0 + 145, d0 + 215, cls)
        return None
    dA = abs(nd(ang(A, I[0]) - d0))
    dB = abs(nd(ang(B, I[0]) - (d0 + 180)))
    s.arc(A, r1, d0 - dA - pad, d0 + dA + pad, cls)
    s.arc(B, r2, d0 + 180 - dB - pad, d0 + 180 + dB + pad, cls)
    return I


# ---------------------------------------------------------------- text helpers
def ov(x):
    return r"$\overline{%s}$" % x


def ag(x):
    return r"$\angle %s$" % x


def fmt(x):
    x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    d = x.denominator
    while d % 2 == 0:
        d //= 2
    while d % 5 == 0:
        d //= 5
    if d == 1:
        return ("%.6f" % float(x)).rstrip("0").rstrip(".")
    return str(x)


def tx(x, unit=""):
    x = Fraction(x)
    if unit and x == 1:
        return unit
    if x.denominator == 1:
        return str(x.numerator) + unit
    return r"\frac{%d}{%d}" % (x.numerator, x.denominator) + unit


def U(R, a, b):
    return round(R.uniform(a, b), 2)


def _rng(op, seed):
    h = hashlib.sha256(("kx32|%s|%d" % (op, seed)).encode("utf-8")).hexdigest()
    return random.Random(int(h[:16], 16))


def abc(seed, o, idx, R, label, stem, items):
    """items[0] is the correct (text, svg); the correct slot rotates with seed so A/B/C all occur."""
    p = (seed + o + idx) % 3
    wr = list(items[1:])
    R.shuffle(wr)
    seq = wr[:p] + [items[0]] + wr[p:]
    return {"mode": "C", "label": label, "stem": stem, "answer": ABC[p],
            "options": [{"label": ABC[i], "text": t, "svg": v} for i, (t, v) in enumerate(seq)]}


def yn(label, stem, truth):
    return {"mode": "Y", "label": label, "stem": stem, "options": None, "answer": YN[0] if truth else YN[1]}


def nm(label, stem, val):
    return {"mode": "N", "label": label, "stem": stem, "options": None, "answer": str(Fraction(val))}


def pan(fn, par, kinds, stage, cap):
    return [((cap[k] if isinstance(cap, dict) else cap), fn(par, k, stage)) for k in kinds]


# ---------------------------------------------------------------- scenes
def sc_copy(par, kind, stage):
    s = Scene()
    s.setf(0, 0, par["phi"])
    a, cx = par["a"], par["cx"]
    s.seg((-0.4, 0), (cx + 2.9, 0), "k")
    s.tag((cx + 2.9, 0.0), "L")
    s.dot((cx, 0), "C")
    s.seg((0, 1.3), (a, 1.3), "g")
    s.dot((0, 1.3), "A")
    s.dot((a, 1.3), "B")
    if stage != "main":
        r = a * {0: 1.0, 3: 1.45, 4: 0.6}[kind]
        s.arc((cx, 0), r, -30, 30)
        s.dot((cx + r, 0), "D")
        if stage == "final":
            s.seg((cx, 0), (cx + r, 0), "h")
    return s.svg()


def sc_ray(par, kind, stage):
    mode, a, b = par["mode"], par["a"], par["b"]
    s = Scene()
    s.setf(0, 0, par["phi"])
    s.seg((-0.4, 0), (a + 1.5 * b + 0.6, 0), "k")
    s.dot((0, 0), "A")
    s.seg((0, -1.3), (a, -1.3), "g")
    s.tag((a / 2.0, -1.12), "a")
    s.seg((0, -1.75), (b, -1.75), "g")
    s.tag((b / 2.0, -1.57), "b")
    if stage != "main":
        if mode == "add":
            T = {0: (a, b, 1, a + b, (0, a + b)), 1: (0, b, 1, b, (0, b)), 2: (a, b, -1, a - b, (0, a - b)),
                 3: (a, b, -1, a - b, (0, a - b)), 4: (a, 1.5 * b, 1, a + 1.5 * b, (0, a + 1.5 * b))}
        else:
            T = {0: (a, b, -1, a - b, (0, a - b)), 1: (a, b, 1, a + b, (0, a + b)), 2: (0, b, 1, b, (0, b)),
                 3: (a, b, 1, a + b, (0, a + b)), 4: (a, b, -1, a - b, (a - b, a))}
        cx, r, side, D, hl = T[kind]
        s.arc((0, 0), a, -28, 28)
        s.dot((a, 0), "B")
        if side > 0:
            s.arc((cx, 0), r, -28, 28)
        else:
            s.arc((cx, 0), r, 152, 208)
        s.dot((D, 0), "D")
        if stage == "final":
            s.seg((hl[0], 0), (hl[1], 0), "h")
    return s.svg()


def sc_cand(par, kind, stage):
    s = Scene()
    s.setf(0, 0, par["phi"])
    Ln, d = par["L"], par["d"]
    psi = math.radians(par["psi"])
    s.seg((0, 0), (Ln, 0), "k")
    s.dot((0, 0), "M")
    s.dot((Ln, 0), "N")
    P = (d * math.cos(psi), d * math.sin(psi))
    s.seg((0, 0), P, "d")
    s.dot(P, "P")
    for i, x in enumerate(par["xs"]):
        s.dot((x, 0), "Q%d" % (i + 1))
    if stage != "main":
        c, r, hit = {0: ((0, 0), d, d), 1: ((Ln, 0), d, Ln - d), 2: ((0, 0), Ln, Ln)}[kind]
        s.arc_at(c, r, (hit, 0), 30)
    return s.svg()


def sc_acopy(par, kind, stage):
    th, r = par["theta"], par["r"]
    t = math.radians(th)
    c0 = 2 * r * math.sin(t / 2)
    s = Scene()
    s.setf(0, 0, par["phi1"])
    s.seg((0, 0), (1.9, 0), "k")
    s.seg((0, 0), (1.9 * math.cos(t), 1.9 * math.sin(t)), "k")
    s.dot((0, 0), "O")
    if stage != "main":
        s.arc((0, 0), r, 0, th)
        P, Q = (r, 0), (r * math.cos(t), r * math.sin(t))
        s.dot(P, "P")
        s.dot(Q, "Q")
        s.seg(P, Q, "d")
    s.setf(4.6, 0, par["phi2"], par["sy"])
    s.seg((0, 0), (1.9, 0), "k")
    s.dot((0, 0), "O′")
    if stage != "main":
        r2, rho = {0: (r, c0), 1: (1.4 * r, c0), 2: (r, 1.4 * c0), 3: (r, 1.4 * c0), 4: (r, 0.65 * c0)}[kind]
        Q2 = cinter((0, 0), r2, (r2, 0), rho)[0]
        th2 = ang((0, 0), Q2)
        s.arc((0, 0), r2, -8, th2 + 14)
        P2 = (r2, 0)
        s.dot(P2, "P′")
        s.arc_at(P2, rho, Q2, 26)
        s.dot(Q2, "Q′")
        if stage == "final":
            t2 = math.radians(th2)
            s.seg((0, 0), (1.9 * math.cos(t2), 1.9 * math.sin(t2)), "h")
    return s.svg()


def sc_given_angles(par):
    s = Scene()
    for lab, t, ox, ph in (("α", par["alpha"], 0.0, par["phi"]), ("β", par["beta"], 4.4, par["phi2"])):
        s.setf(ox, 0, ph)
        tr = math.radians(t)
        s.seg((0, 0), (1.9, 0), "k")
        s.seg((0, 0), (1.9 * math.cos(tr), 1.9 * math.sin(tr)), "k")
        s.arc((0, 0), 0.7, 0, t, "arc2")
        s.tag((1.05 * math.cos(tr / 2), 1.05 * math.sin(tr / 2)), lab)
    s.setf(0, 0, par["phi"])
    s.dot((0, 0), "O")
    return s.svg()


def sc_angles(par, kind, stage):
    mode, a, b = par["mode"], par["alpha"], par["beta"]
    s = Scene()
    s.setf(0, 0, par["phi"])
    if mode == "add":
        fc = {0: a + b, 1: a - b, 2: min(a + 1.6 * b, 168.0), 3: a + b, 4: a + b}[kind]
        hl = {0: (0, a + b), 3: (0, a), 4: (a, a + b)}.get(kind)
        cc = (math.cos(math.radians(a)), math.sin(math.radians(a)))
    else:
        fc = {0: b, 1: -b, 2: a + b, 3: b, 4: b}[kind]
        hl = {0: (b, a), 3: (0, b), 4: (0, a)}.get(kind)
        cc = (1.0, 0.0) if kind != 2 else (math.cos(math.radians(a)), math.sin(math.radians(a)))
    big = 2.0
    for t, lab in ((0.0, "A"), (a, "B"), (fc, "C")):
        tr = math.radians(t)
        s.seg((0, 0), (big * math.cos(tr), big * math.sin(tr)), "k")
        s.tag((big * math.cos(tr), big * math.sin(tr)), lab)
    s.dot((0, 0), "O")
    s.arc((0, 0), 1.0, min(0.0, fc, a) - 6, max(0.0, fc, a) + 6)
    Rr = (math.cos(math.radians(fc)), math.sin(math.radians(fc)))
    s.dot((1.0, 0.0))
    s.dot((math.cos(math.radians(a)), math.sin(math.radians(a))))
    s.dot(Rr)
    s.arc_at(cc, dist(cc, Rr), Rr, 24, "arc2")
    if stage == "final" and hl:
        s.arc((0, 0), 0.5, hl[0], hl[1], "h")
    return s.svg()


def sc_pb(par, kind, stage):
    s = Scene()
    s.setf(0, 0, par["phi"])
    d = 3.0
    A, B = (0, 0), (d, 0)
    s.seg(A, B, "k")
    s.dot(A, "A")
    s.dot(B, "B")
    if stage == "main":
        return s.svg()
    r0 = par["r0"] * d
    c1, c2 = {0: (r0, r0), 1: (0.4 * d, 0.4 * d), 2: (0.62 * d, 0.92 * d), 3: (r0, r0), 4: (r0, r0)}[kind]
    I = bis_arcs(s, A, B, c1, c2)
    if I:
        s.dot(I[0], "C")
        s.dot(I[1], "D")
        if stage == "final":
            if kind == 0:
                s.seg(I[0], I[1], "h")
            elif kind == 3:
                s.seg(I[0], A, "h")
            else:
                X = (d / 3.0, 0)
                s.dot(X, "X")
                s.seg(I[0], X, "h")
    return s.svg()


def sc_cases(case):
    s = Scene()
    d, r = 4.0, [1.5, 2.0, 2.7][case]
    A, B = (0, 0), (d, 0)
    s.seg(A, B, "k")
    s.dot(A, "A")
    s.dot(B, "B")
    s.circle(A, r)
    s.circle(B, r)
    if case == 1:
        s.dot((2.0, 0), "M")
    if case == 2:
        I = cinter(A, r, B, r)
        s.dot(I[0], "C")
        s.dot(I[1], "D")
    return s.svg()


def sc_quarter(par, kind, stage):
    s = Scene()
    s.setf(0, 0, par["phi"])
    C, D, E = (0, 0), (4.0, 0), (2.0, 0)
    s.seg(C, D, "k")
    s.dot(C, "C")
    s.dot(D, "D")
    if stage == "main":
        return s.svg()
    bis_arcs(s, C, D, 2.6, 2.6)
    M = {0: par["tgt"], 1: 2.0, 2: 4.0 - par["tgt"]}[kind]
    if kind == 1:
        s.dot(E, "E(M)")
    else:
        s.dot(E, "E")
        a, b = (E, D) if M > 2 else (C, E)
        bis_arcs(s, a, b, 1.3, 1.3, "arc2")
        s.dot((M, 0), "M")
    return s.svg()


def bis_geom(th, r, rho1, rho2):
    t = math.radians(th)
    P, Q = (r, 0.0), (r * math.cos(t), r * math.sin(t))
    I = cinter(P, rho1, Q, rho2)
    u = (math.cos(t / 2), math.sin(t / 2))
    R = max(I, key=lambda p: p[0] * u[0] + p[1] * u[1]) if I else None
    return P, Q, R


def bis_core(s, th, r, rho1, rho2, ray, rays_only=False):
    t = math.radians(th)
    L = 2.3
    s.seg((0, 0), (L, 0), "k")
    s.seg((0, 0), (L * math.cos(t), L * math.sin(t)), "k")
    s.dot((0, 0), "O")
    s.tag((L, 0), "A")
    s.tag((L * math.cos(t), L * math.sin(t)), "B")
    if rays_only:
        return None
    s.arc((0, 0), r, -4, th + 4)
    P, Q, R = bis_geom(th, r, rho1, rho2)
    s.dot(P, "P")
    s.dot(Q, "Q")
    if R:
        s.arc_at(P, rho1, R, 22)
        s.arc_at(Q, rho2, R, 22)
        s.dot(R, "R")
        if ray:
            k = L / max(math.hypot(R[0], R[1]), 1e-9)
            s.seg((0, 0), (R[0] * k, R[1] * k), "h")
    else:
        u = (math.cos(t / 2), math.sin(t / 2))
        T = (u[0] * (r * math.cos(t / 2) + 0.5), u[1] * (r * math.cos(t / 2) + 0.5))
        s.arc_at(P, rho1, T, 22)
        s.arc_at(Q, rho2, T, 22)
    return R


def sc_bis(par, kind, stage):
    th = par["theta"]
    hc = math.sin(math.radians(th / 2))
    rho = 1.6 * hc
    s = Scene()
    s.setf(0, 0, par["phi"])
    if stage == "main":
        bis_core(s, th, 1.0, 0, 0, False, True)
    else:
        r1, r2 = {0: (rho, rho), 1: (rho, 1.5 * rho), 2: (0.7 * hc, 0.7 * hc)}[kind]
        bis_core(s, th, 1.0, r1, r2, False)
    return s.svg()


def sc_bis25(par):
    s = Scene()
    s.setf(0, 0, par["phi"])
    bis_core(s, par["theta"], 1.0, par["rho1"], par["rho2"], True)
    return s.svg()


def sc_perp_on(par, kind, stage):
    r, Rr = 1.0, par["R"]
    s = Scene()
    s.setf(0, 0, par["phi"])
    s.seg((-2.5, 0), (2.5, 0), "k")
    s.tag((2.55, 0), "L")
    P = (0, 0)
    s.dot(P, "P")
    if stage == "main":
        return s.svg()
    X, Y = (-r, 0), (r, 0)
    s.arc(P, r, -26, 26)
    s.arc(P, r, 154, 206)
    s.dot(X, "X")
    s.dot(Y, "Y")
    if kind == 2:
        T = (0, 0.9)
        s.arc_at(X, 0.6 * r, T, 22)
        s.arc_at(Y, 0.6 * r, T, 22)
        return s.svg()
    R2 = Rr * (1.35 if kind in (1, 4) else 1.0)
    Z = cinter(X, Rr, Y, R2)[0]
    s.arc_at(X, Rr, Z, 22)
    s.arc_at(Y, R2, Z, 22)
    s.dot(Z, "Z")
    if stage == "final":
        if kind == 3:
            s.seg(X, Z, "h")
        else:
            s.seg(P, (1.2 * Z[0], 1.2 * Z[1]), "h")
    return s.svg()


def sc_perp_off(par, kind, stage):
    px, h, r, Rr = par["px"], par["h"], par["r"], par["R"]
    s = Scene()
    s.setf(0, 0, par["phi"])
    w = math.sqrt(r * r - h * h)
    s.seg((px - 2.7, 0), (px + 2.7, 0), "k")
    s.tag((px + 2.75, 0.0), "L")
    P = (px, h)
    s.dot(P, "P")
    if stage == "main":
        return s.svg()
    if kind == 1:
        s.arc(P, 0.6 * h, -130, -50)
        return s.svg()
    X, Y = (px - w, 0.0), (px + w, 0.0)
    s.arc_at(P, r, X, 22)
    s.arc_at(P, r, Y, 22)
    s.dot(X, "A" if stage == "full" else "X")
    s.dot(Y, "B" if stage == "full" else "Y")
    R2 = Rr * (1.4 if kind in (2, 4) else 1.0)
    Q = cinter(X, Rr, Y, R2)[1]
    s.arc_at(X, Rr, Q, 22)
    s.arc_at(Y, R2, Q, 22)
    s.dot(Q, "Q")
    if stage == "final":
        if kind == 3:
            s.seg(P, X, "h")
        else:
            s.seg(P, Q, "h")
    if stage == "full":
        s.seg(P, Q, "g")
        s.dot((px, 0.0), "M")
    return s.svg()


def sc_perp_tri(par, kind, stage):
    ax, ay, t = par["ax"], par["ay"], par["t"]
    Bp, Cp, A = (0.0, 0.0), (4.0, 0.0), (ax, ay)
    m = 4.0 * t
    M = (m, 0.0)
    s = Scene()
    s.setf(0, 0, par["phi"])
    for u, v in ((A, Bp), (Bp, Cp), (Cp, A)):
        s.seg(u, v, "k")
    s.dot(A, "A")
    s.dot(Bp, "B")
    s.dot(Cp, "C")
    s.dot(M, "M")
    if stage == "main":
        return s.svg()

    def top(x):
        return ay * x / ax if x <= ax else ay * (4.0 - x) / (4.0 - ax)
    r = 0.55 * min(m, 4.0 - m)
    X, Y = (m - r, 0.0), (m + r, 0.0)
    style = 1 if kind in (1, 3) else (2 if kind == 2 else 0)
    if style == 1:
        Z = bis_arcs(s, Bp, Cp, 2.6, 2.6)[0]
        s.dot(Z, "Z")
    else:
        s.arc(M, r, -24, 24)
        s.arc(M, r, 156, 204)
        s.dot(X, "X")
        s.dot(Y, "Y")
        R1 = 1.5 * r
        R2 = R1 * (1.4 if style == 2 else 1.0)
        Z = cinter(X, R1, Y, R2)[0]
        s.arc_at(X, R1, Z, 20)
        s.arc_at(Y, R2, Z, 20)
        s.dot(Z, "Z")
    if stage == "final":
        if kind == 0:
            s.seg(M, (m, 0.9 * top(m)), "h")
        elif kind == 3:
            s.seg((2.0, 0.0), (2.0, 0.9 * top(2.0)), "h")
        else:
            s.seg(M, A, "h")
    return s.svg()


def sc_tri(par, kind, stage):
    c, bx, h, mode = par["c"], par["bx"], par["h"], par.get("mode","foot")
    nU, nV, nW = par["names"]
    Up, Vp, Wp, H = (0.0, 0.0), (c, 0.0), (bx, h), (bx, 0.0)
    r = 1.45 * h
    w = math.sqrt(r * r - h * h)
    Rr = 1.4 * w
    s = Scene()
    s.setf(0, 0, par["phi"])
    for a_, b_ in ((Up, Vp), (Up, Wp), (Vp, Wp)):
        s.seg(a_, b_, "k")
    s.dot(Up, nU)
    s.dot(Vp, nV)
    s.dot(Wp, nW)
    if stage == "main":
        return s.svg()
    if mode == "foot":
        if bx < 0:
            s.seg((bx - 0.4, 0), (0, 0), "d")
        if bx > c:
            s.seg((c, 0), (bx + 0.4, 0), "d")
        lu, lv = math.hypot(bx, h), math.hypot(bx - c, h)
        F = {0: H, 1: (c / 2.0, 0.0), 2: (c * lu / (lu + lv), 0.0)}[kind]
        s.dot(F, "H")
        s.seg(Wp, F, "h")
    elif mode == "ext":
        left = bx < 0
        if kind == 0:
            if left:
                s.seg((bx - 0.4, 0), (0, 0), "d")
            else:
                s.seg((c, 0), (bx + 0.4, 0), "d")
        elif kind == 1:
            if left:
                s.seg((c, 0), (c - bx + 0.4, 0), "d")
            else:
                s.seg((c - bx - 0.4, 0), (0, 0), "d")
        s.dot(H, "H")
        s.seg(Wp, H, "d")
    else:
        lo, hi = min(0.0, bx - w - 0.4), max(c, bx + w + 0.4)
        if lo < 0:
            s.seg((lo, 0), (0, 0), "d")
        if hi > c:
            s.seg((c, 0), (hi, 0), "d")
        X, Y = (bx - w, 0.0), (bx + w, 0.0)
        if kind == 1:
            s.arc(Wp, 0.8 * h, -125, -55)
            return s.svg()
        s.arc_at(Wp, r, X, 20)
        s.arc_at(Wp, r, Y, 20)
        s.dot(X, "X")
        s.dot(Y, "Y")
        R2 = Rr * (1.4 if kind == 2 else 1.0)
        Z = cinter(X, Rr, Y, R2)[1]
        s.arc_at(X, Rr, Z, 20)
        s.arc_at(Y, R2, Z, 20)
        s.dot(Z, "Z")
    return s.svg()


def sc_equi(par, kind, stage):
    L = 2.5
    A, B = (0.0, 0.0), (L, 0.0)
    r1, r2 = {0: (L, L), 1: (1.3 * L, 1.3 * L), 2: (L, 1.4 * L), 3: (1.3 * L, 1.3 * L), 4: (L, 1.4 * L)}[kind]
    s = Scene()
    s.setf(0, 0, par["phi"])
    col = "h" if stage == "final" else "k"
    s.seg(A, B, col)
    s.dot(A, "A")
    s.dot(B, "B")
    if stage == "main":
        return s.svg()
    C = cinter(A, r1, B, r2)[0]
    s.arc_at(A, r1, C, 26)
    s.arc_at(B, r2, C, 26)
    s.dot(C, "C")
    if stage in ("final", "full"):
        s.seg(A, C, col)
        s.seg(B, C, col)
    return s.svg()


SEQS = [(("C", "A", "B"), ("D", "A", "C"), ("E", "C", "D")),
        (("C", "A", "B"), ("D", "C", "B"), ("E", "C", "D")),
        (("C", "A", "B"), ("D", "A", "C"), ("E", "A", "D")),
        (("C", "A", "B"), ("D", "C", "B"), ("E", "D", "B"))]


def sc_mid(par):
    pos = {"A": Fraction(0), "B": Fraction(1)}
    W = 4.0
    s = Scene()
    s.setf(0, 0, par["phi"])
    s.seg((0, 0), (W, 0), "k")
    for i, (n, p, q) in enumerate(par["seq"]):
        pos[n] = (pos[p] + pos[q]) / 2
        x1, x2 = float(pos[p]) * W, float(pos[q]) * W
        r = 0.7 * abs(x2 - x1)
        bis_arcs(s, (min(x1, x2), 0.0), (max(x1, x2), 0.0), r, r, ("arc", "arc2")[i % 2])
    for n in sorted(pos):
        s.dot((float(pos[n]) * W, 0.0), n)
    return s.svg(), pos


def sc_acmp(par):
    s = Scene()
    r = 1.1
    for i, (t, ox) in enumerate(((par["t1"], 0.0), (par["t2"], 4.2))):
        s.setf(ox, 0, par["ph"][i])
        tr = math.radians(t)
        s.seg((0, 0), (1.9, 0), "k")
        s.seg((0, 0), (1.9 * math.cos(tr), 1.9 * math.sin(tr)), "k")
        s.dot((0, 0), "O" if i == 0 else "O′")
        s.arc((0, 0), r, 0, t)
        P, Q = (r, 0), (r * math.cos(tr), r * math.sin(tr))
        s.dot(P, "P" if i == 0 else "P′")
        s.dot(Q, "Q" if i == 0 else "Q′")
        s.seg(P, Q, "d")
        s.tag((1.5 * math.cos(tr / 2), 1.5 * math.sin(tr / 2)), "∠%d" % (i + 1))
    return s.svg()


def sc_line(par):
    s = Scene()
    s.setf(0, 0, par["phi"])
    s.seg((0, 0), (5, 0), "k")
    s.tag((-0.15, 0), "◀")
    s.tag((5.15, 0), "▶")
    s.tag((2.5, -0.5), "L")
    s.seg((1.3, 0), (3.7, 0), "g")
    s.dot((1.3, 0), "A")
    s.dot((3.7, 0), "B")
    return s.svg()


def sc_multi(par):
    th, k = par["theta"], par["k"]
    s = Scene()
    s.setf(0, 0, par["phi"])
    n = 2 ** k
    for j in range(n + 1):
        t = math.radians(th * j / float(n))
        s.seg((0, 0), (2.0 * math.cos(t), 2.0 * math.sin(t)), "k" if j in (0, n) else "d")
    s.arc((0, 0), 1.2, 0, th)
    s.dot((0, 0), "O")
    return s.svg()


# ---------------------------------------------------------------- scenarios
def b01(R, seed, o):
    a = U(R, 1.1, 1.8)
    par = {"a": a, "cx": round(a + 0.8, 2), "phi": U(R, -25, 25)}
    p1 = abc(seed, o, 0, R, "圓規半徑", "(1) 要在 $L$ 上量取與 " + ov("AB") + " 等長的線段，圓規半徑應如何取？",
             [("把圓規兩腳張開到 A、B 兩端，半徑等於 " + ov("AB"), None),
              ("把圓規兩腳張開到 A、C 兩端，半徑等於 " + ov("AC"), None),
              ("半徑任意取，不必和 " + ov("AB") + " 比較", None)])
    p2 = abc(seed, o, 1, R, "作圖結果", "(2) 以 C 為圓心作弧交 $L$ 於 D。哪一個選項的紅色粗線 " + ov("CD") + " 與 " + ov("AB") + " 等長？",
             pan(sc_copy, par, (0, 3, 4), "final", "紅色粗線為 " + ov("CD")))
    return dict(intro="給定未標刻度的線段 " + ov("AB") + " 與直線 $L$ 上一點 $C$，要在 $L$ 上作點 $D$，使 " + ov("CD") + "＝" + ov("AB") + "。",
                main=sc_copy(par, 0, "main"), parts=[p1, p2],
                sol=["圓規兩腳量取 AB 的長，保持不動。", "以 C 為圓心、AB 長為半徑作弧，交 L 於 D，則 CD = AB。"])


def b02(R, seed, o):
    a = U(R, 1.3, 1.8)
    b = U(R, 0.5, a - 0.35)
    par = {"mode": "add", "a": a, "b": b, "phi": U(R, -25, 25)}
    p1 = abc(seed, o, 0, R, "第二段弧", "(1) 先以 A 為圓心、半徑 $a$ 作弧交射線於 B。第二段弧應如何作？",
             pan(sc_ray, par, (0, 1, 2), "step",
                 {0: "以 B 為圓心、半徑 $b$，向遠離 A 的一側作弧交射線於 D",
                  1: "以 A 為圓心、半徑 $b$ 作弧交射線於 D",
                  2: "以 B 為圓心、半徑 $b$，向 A 的一側作弧交射線於 D"}))
    p2 = abc(seed, o, 1, R, "和的線段", "(2) 哪一個選項中，紅色粗線 " + ov("AD") + " 等於 $a+b$？",
             pan(sc_ray, par, (0, 3, 4), "final", "紅色粗線為 " + ov("AD")))
    return dict(intro="給定未標刻度的兩線段 $a$、$b$，要在射線上作 " + ov("AD") + "＝$a+b$。",
                main=sc_ray(par, 0, "main"), parts=[p1, p2],
                sol=["先量 a 得 B，再從 B 往外量 b 得 D。", "AD = AB + BD = a + b。"])


def b03(R, seed, o):
    Ln, d, psi = 3.3, U(R, 1.2, 2.0), U(R, 48, 75)
    pos = (seed + o + 1) % 3
    ws = [round(d - R.uniform(0.5, 0.7), 2), round(d + R.uniform(0.5, 0.7), 2)]
    R.shuffle(ws)
    xs = ws[:pos] + [d] + ws[pos:]
    par = {"L": Ln, "d": d, "psi": psi, "xs": xs, "phi": U(R, -20, 20)}
    p1 = abc(seed, o, 0, R, "圓規取法", "(1) 要在 " + ov("MN") + " 上找出點 Q，使 " + ov("MQ") + "＝" + ov("MP") + "。哪一個選項的作弧方式正確？",
             pan(sc_cand, par, (0, 1, 2), "step",
                 {0: "以 M 為圓心、" + ov("MP") + " 為半徑作弧", 1: "以 N 為圓心、" + ov("MP") + " 為半徑作弧",
                  2: "以 M 為圓心、" + ov("MN") + " 為半徑作弧"}))
    p2 = {"mode": "C", "label": "交點位置", "stem": "(2) 依正確作法，弧與 " + ov("MN") + " 的交點是哪一個候選點？",
          "answer": ABC[pos], "options": [{"label": ABC[i], "text": "點 Q%d" % (i + 1), "svg": None} for i in range(3)]}
    return dict(intro="給定線段 " + ov("MN") + " 與其外一點 $P$，圖中 MN 上標出三個候選點 Q1、Q2、Q3。",
                main=sc_cand(par, 0, "main"), parts=[p1, p2],
                sol=["以 M 為圓心、MP 為半徑作弧。", "弧與 MN 的交點 Q 滿足 MQ = MP。"])


def b04(R, seed, o):
    a = U(R, 1.4, 1.9)
    b = U(R, 0.5, a - 0.4)
    par = {"mode": "sub", "a": a, "b": b, "phi": U(R, -25, 25)}
    p1 = abc(seed, o, 0, R, "第二段弧", "(1) 已在射線上以 A 為圓心、半徑 $a$ 作弧交於 B。要作 $a-b$，第二段弧應如何作？",
             pan(sc_ray, par, (0, 1, 2), "step",
                 {0: "以 B 為圓心、半徑 $b$，向 A 的一側作弧交射線於 D", 1: "以 B 為圓心、半徑 $b$，向遠離 A 的一側作弧交射線於 D",
                  2: "以 A 為圓心、半徑 $b$ 作弧交射線於 D"}))
    p2 = abc(seed, o, 1, R, "差的線段", "(2) 哪一個選項中，紅色粗線等於 $a-b$？",
             pan(sc_ray, par, (0, 3, 4), "final", "紅色粗線為所求線段"))
    return dict(intro="給定未標刻度的兩線段 $a$、$b$（$a>b$），要在射線上作長度 $a-b$ 的線段 " + ov("AD") + "。",
                main=sc_ray(par, 0, "main"), parts=[p1, p2],
                sol=["先量 a 得 B，再從 B 向 A 的方向量 b 得 D。", "AD = a - b。"])


def _acopy(R, seed, o, wide):
    th, r = U(R, 35, 80), U(R, 0.9, 1.2)
    if wide:
        p1_, p2_ = U(R, -60, 60), U(R, -60, 60)
        if abs(p1_ - p2_) < 20:
            p2_ = p1_ + 30
        sy = 1 if (seed // 2) % 2 == 0 else -1
    else:
        p1_, p2_, sy = U(R, -20, 20), U(R, -20, 20), 1
    return {"theta": th, "r": r, "phi1": p1_, "phi2": p2_, "sy": sy}


def b05(R, seed, o):
    par = _acopy(R, seed, o, False)
    p1 = abc(seed, o, 0, R, "弧與弦長", "(1) 要把 " + ag("O") + " 複製到 O′ 的射線上。哪一個選項的作法正確？",
             pan(sc_acopy, par, (0, 1, 2), "step",
                 {0: "兩弧半徑相同；再以 P′ 為圓心、" + ov("PQ") + " 為半徑作弧交前弧於 Q′",
                  1: "O′ 處的弧半徑較大；再以 P′ 為圓心、" + ov("PQ") + " 為半徑作弧",
                  2: "兩弧半徑相同；但以 P′ 為圓心、比 " + ov("PQ") + " 更長的半徑作弧"}))
    p2 = abc(seed, o, 1, R, "複製的角", "(2) 作射線 O′Q′ 後，哪一個選項的 ∠P′O′Q′ 與 ∠POQ 相等？",
             pan(sc_acopy, par, (0, 3, 4), "final", "紅色射線為 O′Q′"))
    return dict(intro="給定 " + ag("O") + "（未標度數）與另一條射線 O′P′，要用尺規作出與 " + ag("O") + " 相等的角。",
                main=sc_acopy(par, 0, "main"), parts=[p1, p2],
                sol=["在 O、O′ 以相同半徑作弧。", "量 PQ 的弦長，以 P′ 為圓心作弧交 Q′，連 O′Q′。"])


def b06(R, seed, o):
    par = _acopy(R, seed, o, True)
    p1 = abc(seed, o, 0, R, "找 Q′", "(1) 射線方向與已知角不同，如何找出 Q′？哪一個選項的作法正確？",
             pan(sc_acopy, par, (0, 2, 1), "step",
                 {0: "O、O′ 作相同半徑的弧；以 P′ 為圓心、" + ov("PQ") + " 為半徑作弧，交點為 Q′",
                  2: "O、O′ 作相同半徑的弧；以 P′ 為圓心、較長的半徑作弧",
                  1: "O′ 的弧半徑改大；以 P′ 為圓心、" + ov("PQ") + " 為半徑作弧"}))
    p2 = abc(seed, o, 1, R, "輸出圖形", "(2) 哪一個選項得到的角與 " + ag("POQ") + " 相等？",
             pan(sc_acopy, par, (0, 4, 3), "final", "紅色射線為 O′Q′"))
    return dict(intro="已知 " + ag("O") + "，要在方向不同的射線 O′P′ 旁作出與它相等的角。",
                main=sc_acopy(par, 0, "main"), parts=[p1, p2],
                sol=["相同半徑作弧，轉移弦長 PQ。", "三邊對應相等，所以兩角相等。"])


def b07(R, seed, o):
    al = U(R, 50, 85)
    be = U(R, 25, min(al - 15, 60))
    par = {"mode": "add", "alpha": al, "beta": be, "phi": U(R, -15, 15), "phi2": U(R, -25, 25)}
    p1 = abc(seed, o, 0, R, "放置的位置", "(1) 已作 " + ag("AOB") + "＝α。要在 OB 旁再轉移 β，應怎麼放？",
             pan(sc_angles, par, (0, 1, 2), "step",
                 {0: "在 OB 的外側（遠離 OA 的一側），以 β 的弦長轉移", 1: "在 OB 的內側（朝向 OA 的一側）轉移 β",
                  2: "在 OB 外側，但弦長取得比 β 的弦長更長"}))
    p2 = abc(seed, o, 1, R, "和角", "(2) 哪一個選項中，紅色弧標示的角等於 α＋β？",
             pan(sc_angles, par, (0, 3, 4), "final", "紅色弧標示所求的角"))
    return dict(intro="給定 ∠α 與 ∠β（α＋β 小於 180°），要作出 ∠α＋∠β。",
                main=sc_given_angles(par), parts=[p1, p2],
                sol=["先作 ∠AOB＝α，再在 OB 外側作 ∠BOC＝β。", "∠AOC＝α＋β。"])


def b08(R, seed, o):
    al = U(R, 60, 110)
    be = U(R, 20, min(al - 25, 60))
    par = {"mode": "sub", "alpha": al, "beta": be, "phi": U(R, -15, 15), "phi2": U(R, -25, 25)}
    p1 = abc(seed, o, 0, R, "放置的位置", "(1) 已有 " + ag("AOB") + "＝α。要減去較小的 β，應從公共邊 OA 怎麼轉移？",
             pan(sc_angles, par, (0, 1, 2), "step",
                 {0: "從 OA 起，向 OB 的一側轉移 β，得射線 OC", 1: "從 OA 起，向 OB 的另一側轉移 β", 2: "從 OB 起，向外側轉移 β"}))
    p2 = abc(seed, o, 1, R, "剩餘的角", "(2) 哪一個選項中，紅色弧標示的角等於 α－β？",
             pan(sc_angles, par, (0, 3, 4), "final", "紅色弧標示所求的角"))
    return dict(intro="給定 ∠α 與較小的 ∠β（β 小於 α），要作出 ∠α－∠β。",
                main=sc_given_angles(par), parts=[p1, p2],
                sol=["以 OA 為公共邊，在 OB 同側作 ∠AOC＝β。", "∠COB＝α－β。"])


def b09(R, seed, o):
    par = {"phi": U(R, -30, 30), "r0": U(R, 0.6, 0.7)}
    p1 = abc(seed, o, 0, R, "圓規半徑", "(1) 以 A、B 為圓心作弧，求兩弧交於兩點 C、D。哪一個選項的半徑取法正確？",
             pan(sc_pb, par, (0, 1, 2), "step",
                 {0: "兩弧半徑相同，且大於 " + ov("AB") + " 的一半，交於 C、D", 1: "兩弧半徑相同，但小於 " + ov("AB") + " 的一半",
                  2: "兩弧半徑不同，交於 C、D"}))
    p2 = abc(seed, o, 1, R, "連線", "(2) 得到交點 C、D 後，哪一個選項的紅線是 " + ov("AB") + " 的中垂線？",
             pan(sc_pb, par, (0, 3, 4), "final", "紅線為所作的直線"))
    return dict(intro="給定未標刻度的線段 " + ov("AB") + "，要作它的中垂線。",
                main=sc_pb(par, 0, "main"), parts=[p1, p2],
                sol=["兩弧半徑相同且大於 AB 的一半，才會交於兩點。", "連接兩交點 C、D，即為中垂線。"])


def b10(R, seed, o):
    case = [2, 0, 2, 1][(seed + o) % 4]
    sym = (seed // 4) % 2 == 1
    ks = {0: [Fraction(1, 2), Fraction(3, 4)], 1: [Fraction(1)], 2: [Fraction(5, 4), Fraction(3, 2)]}[case]
    k = ks[(seed // 8) % len(ks)]
    half = [3, 4, 5, 6][(seed // 4) % 4]
    if sym:
        given = "$AB=2a$，半徑 $r=" + tx(k, "a") + "$"
    else:
        given = "$AB=" + fmt(2 * half) + "$ cm，半徑 $r=" + fmt(half * k) + "$ cm"
    caps = ["r 小於 AB 的一半：兩圓相離，沒有交點，作不出中垂線", "r 等於 AB 的一半：兩圓只在 AB 中點相切，只有一個交點，作不出中垂線",
            "r 大於 AB 的一半：兩圓相交於兩點 C、D，連接 CD 即為中垂線"]
    items = [(caps[case], sc_cases(case))] + [(caps[c], sc_cases(c)) for c in range(3) if c != case]
    p1 = yn("兩圓相交兩點", "(1) 以 A、B 為圓心、同一半徑 $r$ 作兩個圓，兩圓是否相交於兩點，能用來作中垂線？", case == 2)
    p2 = abc(seed, o, 1, R, "正確說明", "(2) 哪一個選項正確說明了這個半徑的結果？", items)
    par = {"phi": 0.0, "r0": 0.65}
    return dict(intro="以線段 AB 的兩端 A、B 為圓心、同一半徑 $r$ 作圓，要用交點作中垂線。已知 " + given + "。",
                main=sc_pb(par, 0, "main"), parts=[p1, p2],
                sol=["比較 r 與 AB 的一半。", "r 大於一半時才有兩個交點；等於一半相切，小於一半相離。"])


def b11(R, seed, o):
    tgt = 3.0 if seed % 2 == 0 else 1.0
    par = {"phi": U(R, -20, 20), "tgt": tgt}
    ratio = "3：1" if tgt == 3.0 else "1：3"
    right = tgt == 3.0
    okt = "先作 " + ov("CD") + " 的中點 E，再作 " + ov("ED" if right else "CE") + " 的中點 M"
    w1 = "先作 " + ov("CD") + " 的中點 E，再作 " + ov("CE" if right else "ED") + " 的中點 M"
    w2 = "只作 " + ov("CD") + " 的中點 E，並把 E 當作 M"
    p1 = abc(seed, o, 0, R, "作法順序", "(1) 哪一個選項的作法順序可以得到 " + ov("CM") + "：" + ov("MD") + "＝" + ratio + "？",
             [(okt, None), (w1, None), (w2, None)])
    p2 = abc(seed, o, 1, R, "點 M 位置", "(2) 哪一個選項的點 M 使 " + ov("CM") + "：" + ov("MD") + "＝" + ratio + "？",
             pan(sc_quarter, par, (0, 1, 2), "final", "點 M 如圖"))
    return dict(intro="給定線段 " + ov("CD") + "，要用作中點的方法，找出點 M 使 " + ov("CM") + "：" + ov("MD") + "＝" + ratio + "。",
                main=sc_quarter(par, 0, "main"), parts=[p1, p2],
                sol=["第一次作 CD 的中點 E。", "再作含 M 那一半的中點，就得到 1/4 或 3/4 的位置。"])


_BIS_CAP = {0: "分別以 P、Q 為圓心、相同半徑作弧，交於 R", 1: "分別以 P、Q 為圓心、不同半徑作弧，交於 R",
            2: "分別以 P、Q 為圓心，取很小的相同半徑作弧，兩弧沒有相交"}


def b12(R, seed, o):
    par = {"theta": U(R, 45, 80), "phi": U(R, -25, 25)}
    p1 = abc(seed, o, 0, R, "平分作法", "(1) 先以 O 為圓心作弧交兩邊於 P、Q。哪一個選項的後續作法正確？",
             pan(sc_bis, par, (0, 1, 2), "step", _BIS_CAP))
    p2 = abc(seed, o, 1, R, "平分理由", "(2) 作射線 OR 後，哪一個選項正確說明 OR 平分角？",
             [("OP＝OQ（同一弧的半徑）、PR＝QR（相同半徑）、OR 為公共邊，所以三角形 OPR 與 OQR 全等，得 ∠POR＝∠QOR", None),
              ("因為 OR 的長度等於弧的半徑，所以 OR 平分角", None),
              ("因為 PQ 與 OR 的長度相等，所以 ∠POR＝∠QOR", None)])
    return dict(intro="給定 ∠AOB，要作它的角平分線。", main=sc_bis(par, 0, "main"), parts=[p1, p2],
                sol=["以 O 為圓心作弧得 P、Q。", "以 P、Q 為圓心、相同半徑作弧得 R，連 OR。"])


def b13(R, seed, o):
    par = {"theta": 90.0, "phi": U(R, -25, 25)}
    k = 1 + seed % 3
    p1 = abc(seed, o, 0, R, "平分作法", "(1) 要平分這個直角。哪一個選項的作法正確？",
             pan(sc_bis, par, (0, 1, 2), "step", _BIS_CAP))
    p2 = nm("度數", "(2) 把這個直角用尺規連續平分 " + str(k) + " 次，每個小角是幾度？（可用分數，如 45/2）", Fraction(90, 2 ** k))
    return dict(intro="給定直角 ∠AOB，依角平分線的作法平分它。", main=sc_bis(par, 0, "main"), parts=[p1, p2],
                sol=["每平分一次，角變成原來的一半。", "90°÷2^%d＝%s°。" % (k, fmt(Fraction(90, 2 ** k)))])


def b14(R, seed, o):
    par = {"phi": U(R, -20, 20), "R": U(R, 1.4, 1.7)}
    p1 = abc(seed, o, 0, R, "作法", "(1) 直線 $L$ 上有一點 $P$，要作過 $P$ 的垂線。哪一個選項的作法正確？",
             pan(sc_perp_on, par, (0, 1, 2), "step",
                 {0: "以 P 為圓心作弧交 L 於 X、Y；再以 X、Y 為圓心、相同半徑作弧交於 Z",
                  1: "以 P 為圓心作弧交 L 於 X、Y；再以 X、Y 為圓心、不同半徑作弧",
                  2: "以 P 為圓心作弧交 L 於 X、Y；再以 X、Y 為圓心、太小的半徑作弧，兩弧沒有相交"}))
    p2 = abc(seed, o, 1, R, "垂線", "(2) 哪一個選項的紅線是過 $P$ 且垂直 $L$ 的直線？",
             pan(sc_perp_on, par, (0, 3, 4), "final", "紅線為所作的直線"))
    return dict(intro="直線 $L$ 上有一點 $P$，要作過 $P$ 且垂直 $L$ 的直線。", main=sc_perp_on(par, 0, "main"), parts=[p1, p2],
                sol=["PX＝PY（同一圓的半徑）。", "ZX＝ZY（相同半徑），所以 PZ 是 XY 的中垂線，即垂直 L。"])


def _off_par(R, seed):
    h = U(R, 0.8, 1.1)
    r = 1.5
    w = math.sqrt(r * r - h * h)
    Rr = round(w * 1.3, 3)
    for f in (1.3, 1.45, 1.7, 1.2):
        Rr = round(w * f, 3)
        if abs(math.sqrt(Rr * Rr - w * w) - h) > 0.25 * h:
            break
    return {"px": U(R, -0.4, 0.4), "h": h, "r": r, "R": Rr, "phi": U(R, -20, 20)}


def b15(R, seed, o):
    par = _off_par(R, seed)
    p1 = abc(seed, o, 0, R, "作法", "(1) 直線 $L$ 外有一點 $P$，要作過 $P$ 的垂線。哪一個選項的作法正確？",
             pan(sc_perp_off, par, (0, 1, 2), "step",
                 {0: "以 P 為圓心作弧交 L 於 X、Y；再以 X、Y 為圓心、相同半徑作弧交於 Q",
                  1: "以 P 為圓心、半徑太短，弧碰不到 L",
                  2: "以 P 為圓心作弧交 L 於 X、Y；再以 X、Y 為圓心、不同半徑作弧"}))
    p2 = abc(seed, o, 1, R, "垂線", "(2) 哪一個選項的紅線是過 $P$ 且垂直 $L$ 的直線？",
             pan(sc_perp_off, par, (0, 3, 4), "final", "紅線為所作的直線"))
    return dict(intro="直線 $L$ 外有一點 $P$，要作過 $P$ 且垂直 $L$ 的直線。注意：$L$ 不一定平分 " + ov("PQ") + "。",
                main=sc_perp_off(par, 0, "main"), parts=[p1, p2],
                sol=["PX＝PY，QX＝QY。", "P、Q 都在 XY 的中垂線上，所以 PQ 垂直 L。"])


def b16(R, seed, o):
    par = {"ax": U(R, 1.2, 2.8), "ay": U(R, 2.7, 3.3), "t": [0.3, 0.35, 0.4, 0.6, 0.65, 0.7][(seed + o) % 6], "phi": U(R, -15, 15)}
    p1 = abc(seed, o, 0, R, "作法", "(1) $M$ 在 " + ov("BC") + " 上但不是中點，要作過 $M$ 的垂線。哪一個選項的作法正確？",
             pan(sc_perp_tri, par, (0, 1, 2), "step",
                 {0: "以 M 為圓心作弧交 BC 於 X、Y；再以 X、Y 為圓心、相同半徑作弧交於 Z",
                  1: "分別以 B、C 為圓心、相同半徑作弧交於 Z",
                  2: "以 M 為圓心作弧交 BC 於 X、Y；再以 X、Y 為圓心、不同半徑作弧"}))
    p2 = abc(seed, o, 1, R, "垂線", "(2) 哪一個選項的紅線是過 $M$ 且垂直 " + ov("BC") + " 的直線？",
             pan(sc_perp_tri, par, (0, 3, 4), "final", "紅線為所作的直線"))
    return dict(intro="三角形 ABC 中，$M$ 是 " + ov("BC") + " 上的一點（不一定是中點），要作過 $M$ 且垂直 " + ov("BC") + " 的直線。",
                main=sc_perp_tri(par, 0, "main"), parts=[p1, p2],
                sol=["在 M 的兩側取等距點 X、Y。", "以 X、Y 為圓心、相同半徑作弧得 Z，連 MZ。"])


def _arc_caps(nm_):
    return {0: "以 " + nm_ + " 為圓心作弧交直線於 X、Y；再以 X、Y 為圓心、相同半徑作弧交於 Z",
            1: "以 " + nm_ + " 為圓心、半徑太短，弧碰不到直線", 2: "以 " + nm_ + " 為圓心作弧交直線於 X、Y；再以 X、Y 為圓心、不同半徑作弧"}


def b17(R, seed, o):
    c, h = 3.4, U(R, 1.6, 2.3)
    obt = (seed + o) % 2 == 1
    if obt:
        bx = -U(R, 0.7, 1.3) if (seed // 2) % 2 == 0 else c + U(R, 0.7, 1.3)
    else:
        bx = round(R.choice([R.uniform(0.15, 0.38), R.uniform(0.62, 0.85)]) * c, 2)
    base = {"c": c, "bx": bx, "h": h, "phi": U(R, -15, 15), "names": ("A", "C", "B")}
    pf, pa = dict(base, mode="foot"), dict(base, mode="arc")
    p1 = abc(seed, o, 0, R, "垂足與高", "(1) 要作 B 到 AC 所在直線的高 BH。哪一個選項標出的 H 與紅線正確？",
             pan(sc_tri, pf, (0, 1, 2), "step",
                 {0: "BH 垂直 AC 所在直線，H 為垂足", 1: "H 為 AC 的中點", 2: "H 為 ∠B 的角平分線與 AC 的交點"}))
    p2 = abc(seed, o, 1, R, "作弧方式", "(2) 要用尺規作出這條垂線。哪一個選項的作弧方式正確？",
             pan(sc_tri, pa, (0, 1, 2), "step", _arc_caps("B")))
    kind = "鈍角" if obt else "銳角"
    return dict(intro="三角形 ABC 為" + kind + "三角形，要作 B 到 AC 的高（垂足 H 要落在 AC 所在的直線上）。",
                main=sc_tri(base, 0, "main"), parts=[p1, p2],
                sol=["高是垂直 AC 所在直線的線段。", "以 B 為圓心作弧交直線於 X、Y，再以 X、Y 為圓心相同半徑作弧，連接得垂線。"])


def b18(R, seed, o):
    t1 = U(R, 35, 60)
    t2 = round(t1 + R.uniform(18, 28), 2)
    if (seed // 2) % 2 == 1:
        t1, t2 = t2, t1
    big = 1 if t1 > t2 else 2
    small = 3 - big
    truth = (seed + o) % 2 == 0
    T = ["不用量角器，只要在兩個角的頂點以相同半徑作弧，比較所截出的弦長，就能比較兩角的大小。",
         "用圓規在兩個角上取相同半徑作弧並比較弦長，不必量出度數，也能知道哪個角較大。",
         "兩弧半徑相同時，圖中 ∠%d 所截的弦較長，所以 ∠%d 比另一個角大。" % (big, big)]
    F = ["一定要用量角器量出度數，才能比較兩個角的大小。", "兩弧半徑不同時，也能直接用弦長的長短判斷哪個角較大。",
         "兩弧半徑相同時，圖中 ∠%d 所截的弦較長，所以 ∠%d 比另一個角大。" % (small, small)]
    stmt = R.choice(T if truth else F)
    par = {"t1": t1, "t2": t2, "ph": (U(R, -15, 15), U(R, -15, 15))}
    return dict(intro="圖中 ∠1、∠2 各以頂點為圓心、相同半徑作弧，並連出弦。", main=sc_acmp(par),
                parts=[yn("敘述判斷", "(1) 下列敘述是否正確？" + stmt, truth)],
                sol=["同半徑時，弦越長，所對的角越大。", "比較兩角只需圓規與直尺，不需要量角器。"])


def b19(R, seed, o):
    truth = (seed + o) % 2 == 0
    T = ["線段 AB 有一條通過其中點且垂直 AB 的直線，就是它的中垂線，而且只有一條。",
         "直線 $L$ 向兩端無限延伸，沒有中點，因此不談 $L$ 本身的中垂線。",
         "在直線 $L$ 上任取兩點 A、B，線段 AB 恰有一條中垂線。",
         "線段 AB 的中垂線上任一點到 A、B 的距離相等。"]
    F = ["整條直線 $L$ 恰有一條中垂線。", "整條直線 $L$ 有一個中點，過中點的垂線就是 $L$ 的中垂線。",
         "線段 AB 有無限多條中垂線。", "只要把直線 $L$ 向兩端延長，就一定能找到唯一的中垂線。"]
    stmt = T[(seed // 2) % 4] if truth else F[(seed // 2) % 4]
    return dict(intro="圖中直線 $L$ 向兩端無限延伸，A、B 是 $L$ 上的兩點。", main=sc_line({"phi": U(R, -15, 15)}),
                parts=[yn("敘述判斷", "(1) 下列敘述是否正確？" + stmt, truth)],
                sol=["中垂線是針對「線段」定義：過中點且垂直。", "整條直線沒有中點。"])


def b20(R, seed, o):
    th = [48, 72, 96, 120, 144, 168][(seed // 2) % 6]
    k = 2 + seed % 2
    X = Fraction(th, 2 ** k)
    truth = (seed + o) % 2 == 0
    shown = X
    if not truth:
        shown = [v for v in (Fraction(th, k), Fraction(th, 2 ** (k - 1)), Fraction(th, 2 * k)) if v != X][0]
    stmt = "將 $%d^\\circ$ 的角用尺規連續平分 %d 次，所得每一個小角都是 $%s^\\circ$。" % (th, k, fmt(shown))
    par = {"theta": 80.0, "k": k, "phi": U(R, -15, 15)}
    return dict(intro="角每平分一次，就把每個角再分成相等的兩份。", main=sc_multi(par),
                parts=[yn("敘述判斷", "(1) 下列敘述是否正確？" + stmt, truth)],
                sol=["平分 k 次，角變成原來的 1/2^k。", "%d°÷%d＝%s°。" % (th, 2 ** k, fmt(X))])


def b21(R, seed, o):
    eq = (seed + o) % 2 == 0
    par = _off_par(R, seed)
    par["R"] = par["r"] * (1.0 if eq else [1.3, 1.6][(seed // 2) % 2])
    txt = "第一次作弧（P 為圓心）半徑為 $r$，第二次作弧（A、B 為圓心）半徑為 $R$。本圖中 $R$ 與 $r$ " + ("相同" if eq else "不相同") + "。"
    return dict(intro="直線 $L$ 外有一點 $P$。以 $P$ 為圓心作弧交 $L$ 於 A、B，再以 A、B 為圓心作弧交於 Q，PQ 交 $L$ 於 M。" + txt,
                main=sc_perp_off(par, 0, "full"),
                parts=[yn("PM 與 MQ", "(1) 在這個作圖中，" + ov("PM") + "＝" + ov("MQ") + " 是否一定成立？", eq)],
                sol=["Q 的位置由第二次半徑 R 決定。", "只有 R 與 r 相同時，Q 才是 P 的對稱點，PM＝MQ。"])


def b22(R, seed, o):
    par = {"phi": U(R, -25, 25)}
    p1 = abc(seed, o, 0, R, "作圖順序", "(1) 要作以 " + ov("AB") + " 為一邊的正三角形 ABC。哪一個選項的作圖順序正確？",
             [("分別以 A、B 為圓心，" + ov("AB") + " 長為半徑各作弧，兩弧交於 C，連接 AC、BC", None),
              ("分別以 A、B 為圓心，同一個比 " + ov("AB") + " 長的半徑各作弧，兩弧交於 C，連接 AC、BC", None),
              ("以 A 為圓心、" + ov("AB") + " 長為半徑作弧，以 B 為圓心、更長的半徑作弧，交於 C，連接 AC、BC", None)])
    p2 = abc(seed, o, 1, R, "作圖結果", "(2) 哪一個選項的紅色三角形是正三角形？",
             pan(sc_equi, par, (0, 3, 4), "final", "紅色線段為三角形的三邊"))
    return dict(intro="給定未標刻度的線段 " + ov("AB") + "，要作正三角形。", main=sc_equi(par, 0, "main"), parts=[p1, p2],
                sol=["AC＝AB（半徑）、BC＝AB（半徑）。", "所以 AB＝BC＝CA。"])


def b23(R, seed, o):
    ty = [0, 1, 0, 2][(seed + o) % 4]
    par = {"phi": U(R, -25, 25)}
    how = ["分別以 A、B 為圓心，以 " + ov("AB") + " 的長為半徑作弧，交於 C",
           "分別以 A、B 為圓心，以同一個比 " + ov("AB") + " 長的半徑作弧，交於 C",
           "以 A 為圓心、" + ov("AB") + " 長為半徑，以 B 為圓心、更長的半徑作弧，交於 C"]
    rs = ["AC、BC 都等於所取半徑 " + ov("AB") + "，所以 AB＝BC＝CA",
          "AC＝BC（同半徑），但半徑不等於 " + ov("AB") + "，所以只能確定是等腰三角形",
          "AC 與 BC 的半徑不同，所以三邊不全相等"]
    p1 = yn("是否正三角形", "(1) 連接 AC、BC 後，三角形 ABC 是正三角形嗎？", ty == 0)
    p2 = abc(seed, o, 1, R, "判斷理由", "(2) 哪一個選項是正確的理由？", [(rs[ty], None)] + [(rs[i], None) for i in range(3) if i != ty])
    return dict(intro="作法：" + how[ty] + "，連接 AC、BC。", main=sc_equi(par, ty, "full"), parts=[p1, p2],
                sol=["比較 AC、BC、AB 三邊。", "只有三邊都等於同一個半徑時才是正三角形。"])


def b24(R, seed, o):
    seq = SEQS[seed % 4]
    par = {"seq": seq, "phi": U(R, -15, 15)}
    svg, pos = sc_mid(par)
    words = "，".join("%s 為 %s 的中點" % (n, ov(p + q)) for n, p, q in seq)
    val = pos["E"]
    return dict(intro="在線段 " + ov("AB") + " 上連續作中點：" + words + "。設 " + ov("AB") + " 為 1 個單位。",
                main=svg, parts=[nm("AE：AB", "(1) 求 " + ov("AE") + "：" + ov("AB") + " 的值（以最簡分數表示，如 3/8）。", val)],
                sol=["依序算出各中點的位置。", "AE：AB＝%s。" % str(val)])


def b25(R, seed, o):
    th = U(R, 45, 85)
    eq = seed % 3 != 2
    hc = math.sin(math.radians(th / 2))
    rho1 = round(1.6 * hc, 3)
    rho2 = rho1 if eq else round(rho1 * 1.45, 3)
    P, Q, Rp = bis_geom(th, 1.0, rho1, rho2)
    O_ = (0.0, 0.0)
    f4 = [("OR", "OP"), ("OR", "PR"), ("PQ", "OR")][(seed // 3) % 3]
    ds = {"OR": dist(O_, Rp), "OP": 1.0, "PR": dist(P, Rp), "PQ": dist(P, Q)}
    a1, a2 = ang(O_, Rp), th - ang(O_, Rp)
    tr = [True, abs(dist(P, Rp) - dist(Q, Rp)) < 1e-6, abs(a1 - a2) < 1e-6, abs(ds[f4[0]] - ds[f4[1]]) < 1e-6]
    sec = "（兩弧半徑相同）" if eq else "（兩弧半徑不同）"
    par = {"theta": th, "rho1": rho1, "rho2": rho2, "phi": U(R, -20, 20)}
    stems = ["(1) 此圖中，" + ov("OP") + "＝" + ov("OQ") + " 是否成立？",
             "(2) 第二次作弧" + sec + "，" + ov("PR") + "＝" + ov("QR") + " 是否成立？",
             "(3) 此圖中，" + ag("POR") + "＝" + ag("QOR") + " 是否成立？",
             "(4) 此圖中，" + ov(f4[0]) + "＝" + ov(f4[1]) + " 是否一定成立？"]
    labs = ["第一次半徑", "第二次半徑", "兩個小角", "額外的相等"]
    return dict(intro="給定 ∠AOB。以 O 為圓心作弧交兩邊於 P、Q；再分別以 P、Q 為圓心作弧，" + ("取相同半徑" if eq else "取不同半徑") + "，兩弧在角內交於 R，連接 OR。",
                main=sc_bis25(par), parts=[yn(labs[i], stems[i], tr[i]) for i in range(4)],
                sol=["OP＝OQ 是同一弧的半徑。", "PR＝QR 只有第二次半徑相同時成立；角相等也只在此時成立。", "OR 與半徑長度沒有必然相等關係。"])


def b26(R, seed, o):
    c, h = 3.4, U(R, 1.6, 2.3)
    left = (seed // 2) % 2 == 0
    bx = -U(R, 0.7, 1.3) if left else c + U(R, 0.7, 1.3)
    base = {"c": c, "bx": bx, "h": h, "phi": U(R, -15, 15), "names": ("A", "B", "C")}
    pe, pa = dict(base, mode="ext"), dict(base, mode="arc")
    good, bad = ("延長 " + ov("BA") + " 越過 A", "延長 " + ov("AB") + " 越過 B")
    if not left:
        good, bad = bad, good
    p1 = abc(seed, o, 0, R, "延長方向", "(1) 三角形的垂足落在線段 " + ov("AB") + " 之外。要作 C 到 AB 的高，應如何延長？",
             pan(sc_tri, pe, (0, 1, 2), "step", {0: good, 1: bad, 2: "不延長，直接在線段 " + ov("AB") + " 上作垂線"}))
    p2 = abc(seed, o, 1, R, "作弧方式", "(2) 延長後要作垂線。哪一個選項的作弧方式正確？", pan(sc_tri, pa, (0, 1, 2), "step", _arc_caps("C")))
    return dict(intro="三角形 ABC 中 ∠" + ("A" if left else "B") + " 為鈍角，要作 C 到 AB 的高。垂足 H 落在線段 AB 的延長線上。",
                main=sc_tri(base, 0, "main"), parts=[p1, p2],
                sol=["垂足在線段外，必須先延長 AB 到涵蓋垂足。", "再用同一個作垂線的方法，從 C 向直線 AB 作垂線。"])


_RS = {(0, True): "兩次作弧所用的圓規半徑相同，所以 PA＝PB＝QA＝QB",
       (0, False): "PA＝PB 是第一次作弧的半徑，QA＝QB 是第二次作弧的半徑；兩次半徑不同，所以四段不全相等",
       (1, True): "R 與 r 相同時，Q 是 P 對 L 的對稱點，所以 PM＝MQ",
       (1, False): "Q 的位置由第二次半徑 R 決定；R 與 r 不同時，MQ 與 PM 不相等，L 不會平分 PQ",
       (2, True): "PA＝PB 且 QA＝QB，所以 P、Q 都在 AB 的中垂線上，PQ 垂直 AB"}
_GEN = {0: ["因為 PQ 垂直 AB，所以四段一定相等", "因為 P、Q 都在 AB 的中垂線上，所以四段一定相等"],
        1: ["因為 PQ 垂直 L，所以 L 一定平分 PQ", "因為 PA＝PB，所以 L 一定平分 PQ"],
        2: ["因為 PQ 的長度等於圓規半徑，所以 PQ 垂直 AB", "因為 L 平分 PQ，所以 PQ 垂直 AB"]}


def b27(R, seed, o):
    eq = seed % 2 == 0
    par = _off_par(R, seed)
    par["R"] = par["r"] * (1.0 if eq else [1.3, 1.6][(seed // 2) % 2])
    tr = [eq, eq, True]
    stems = ["(%d) 在這張圖中，PA、PB、QA、QB 這四段是否都相等？", "(%d) 在這張圖中，$L$ 是否平分 " + ov("PQ") + "（PM＝MQ）？",
             "(%d) 在這張圖中，" + ov("PQ") + " 是否垂直 " + ov("AB") + "？"]
    labs = ["四段半徑", "L 平分 PQ", "PQ 垂直 AB"]
    parts = []
    for c in range(3):
        t = tr[c]
        parts.append(yn("判斷：" + labs[c], stems[c] % (2 * c + 1), t))
        if c < 2:
            items = [(_RS[(c, t)], None), (_RS[(c, not t)], None), (_GEN[c][(seed // 2 + c) % 2], None)]
        else:
            items = [(_RS[(2, True)], None), (_GEN[2][0], None), (_GEN[2][1], None)]
        parts.append(abc(seed, o, 2 * c + 1, R, "理由：" + labs[c], "(%d) 選出支持上一題判斷的正確理由。" % (2 * c + 2), items))
    txt = "第一次作弧半徑為 $r$（P 為圓心），第二次作弧半徑為 $R$（A、B 為圓心）。本圖中 $R$ 與 $r$ " + ("相同" if eq else "不相同") + "。"
    return dict(intro="直線 $L$ 外有一點 $P$。以 $P$ 為圓心作弧交 $L$ 於 A、B，再以 A、B 為圓心作弧交於 Q，PQ 交 $L$ 於 M。" + txt,
                main=sc_perp_off(par, 0, "full"), parts=parts,
                sol=["PA＝PB、QA＝QB，所以 PQ 垂直 AB。", "四段是否全等、L 是否平分 PQ，取決於 R 與 r 是否相同。"])


BUILDERS = {1: b01, 2: b02, 3: b03, 4: b04, 5: b05, 6: b06, 7: b07, 8: b08, 9: b09, 10: b10, 11: b11, 12: b12, 13: b13,
            14: b14, 15: b15, 16: b16, 17: b17, 18: b18, 19: b19, 20: b20, 21: b21, 22: b22, 23: b23, 24: b24, 25: b25,
            26: b26, 27: b27}


# ---------------------------------------------------------------- public API
def _order(op):
    if op not in _ORDER:
        raise ValueError("unknown domain_operation: %r" % (op,))
    return _ORDER[op]


def _seed(seed):
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an int")
    return seed


def _scenario(order, seed):
    return BUILDERS[order](_rng(SPEC[order - 1][0], seed), seed, order)


def build(*, seed, domain_operation, constraints=None):
    order, seed = _order(domain_operation), _seed(seed)
    sc = _scenario(order, seed)
    return {"domain_operation": domain_operation,
            "answer": dict(("part_%d" % (i + 1), p["answer"]) for i, p in enumerate(sc["parts"])),
            "givens": {"seed": seed, "source_anchor_id": SPEC[order - 1][1]}}


def validate(envelope):
    try:
        op, g = envelope["domain_operation"], envelope["givens"]
        if g["source_anchor_id"] != SPEC[_order(op) - 1][1]:
            return False
        return build(seed=g["seed"], domain_operation=op) == envelope
    except Exception:
        return False


def _part_spec(i, p):
    key = "part_%d" % (i + 1)
    d = {"key": key, "label": p["label"]}
    if p["mode"] == "N":
        d.update(checker="rational_checker", checker_key="rational_checker", equivalence_type="numeric_equivalence")
        return d
    d.update(checker="text_short_checker", checker_key="text_short_checker", equivalence_type="normalized_string",
             input_type="select", choices=list(YN) if p["mode"] == "Y" else list(ABC))
    if p["options"]:
        d["options"] = p["options"]
    return d


def _esc(t):
    return html.escape(t, quote=False)


def _html(sc):
    o = ['<div class="kx32" style="max-width:100%">']
    if sc["main"]:
        o.append('<div class="kx32-main" style="margin:4px 0">' + sc["main"] + "</div>")
    for p in sc["parts"]:
        if not p["options"] or not any(x["svg"] for x in p["options"]):
            continue
        o.append('<div class="kx32-part" style="margin:8px 0"><div style="font-weight:700;margin-bottom:4px">'
                 + _esc(p["label"]) + '</div><div style="display:flex;flex-wrap:wrap;gap:8px">')
        for x in p["options"]:
            o.append('<figure style="margin:0;flex:1 1 150px;min-width:140px;max-width:100%;border:1px solid #cbd5e1;'
                     'border-radius:8px;padding:6px;background:#fff"><figcaption style="font-weight:700">選項 '
                     + x["label"] + "</figcaption>" + (x["svg"] or "") + '<div style="font-size:13px;overflow-wrap:anywhere">'
                     + _esc(x["text"]) + "</div></figure>")
        o.append("</div></div>")
    o.append("</div>")
    return "".join(o)


def generate(order, seed):
    seed = _seed(seed)
    if not isinstance(order, int) or order < 1 or order > len(SPEC):
        raise ValueError("order out of range")
    op, anchor, stage, _m = SPEC[order - 1]
    sc = _scenario(order, seed)
    ans = dict(("part_%d" % (i + 1), p["answer"]) for i, p in enumerate(sc["parts"]))
    text_opts = []
    for p in sc["parts"]:
        if p["options"] and not any(x["svg"] for x in p["options"]):
            text_opts.append(p["stem"] + "\n" + "\n".join("(%s) %s" % (x["label"], x["text"]) for x in p["options"]))
        else:
            text_opts.append(p["stem"])
    qt = sc["intro"] + "\n" + "\n".join(text_opts) + "\n（請用按鈕選擇答案；手寫區可畫出作圖過程，作圖筆跡不評分。）"
    return {"question_text": qt, "question": qt,
            "correct_answer": "；".join("%s=%s" % (k, ans[k]) for k in sorted(ans)),
            "answer": ans, "answer_type": "multi_part", "presentation_mode": "multiple_inputs",
            "component_id": anchor, "problem_type_id": op, "source_kind": stage,
            "variation_available": True, "handwriting_allowed": True,
            "answer_contract": {"answer_type": "multi_part", "checker": "multi_part_answer_checker",
                                "parts": [_part_spec(i, p) for i, p in enumerate(sc["parts"])]},
            "reference_solution": list(sc["sol"]), "visual_html": _html(sc), "seed": seed}


def _seed_of(matrix):
    if isinstance(matrix, dict):
        if "seed" in matrix:
            return matrix["seed"]
        if isinstance(matrix.get("givens"), dict) and "seed" in matrix["givens"]:
            return matrix["givens"]["seed"]
        raise ValueError("matrix has no seed")
    return matrix


def adapt(matrix, *, domain_operation, **_):
    return generate(_order(domain_operation), _seed(_seed_of(matrix)))


def _num(v):
    return Fraction(str(v).strip().replace(" ", ""))


def check(payload, response):
    """Objective grading: returns {part_key: bool}.  Freehand strokes are never graded."""
    out = {}
    for p in payload["answer_contract"]["parts"]:
        k = p["key"]
        want, got = payload["answer"][k], response.get(k)
        try:
            if p["checker"] == "rational_checker":
                out[k] = _num(got) == _num(want)
            else:
                out[k] = got is not None and str(got).strip() == str(want).strip()
        except Exception:
            out[k] = False
    return out


import json as _host_json
import base64
import random
import re as _host_re
_raw_generate=generate
SCOPE=('junior_high', '數學2下', '3 三角形的基本性質', '3-2 尺規作圖')
DOMAIN_KEY='junior_high.kangxuan_2down_32_compass_straightedge'
FORMAL={r["operation"]:r for r in ({'order': 1, 'operation': 'junior_kx_2down_32_src01', 'skill_id': 'jh_數學2下_ConstructingEqualLineSegmentsAndAngles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-2_example_001_001', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 2, 'operation': 'junior_kx_2down_32_src02', 'skill_id': 'jh_數學2下_ConstructingEqualLineSegmentsAndAngles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-2_example_002_002', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 3, 'operation': 'junior_kx_2down_32_src03', 'skill_id': 'jh_數學2下_ConstructingEqualLineSegmentsAndAngles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-2_in_class_practice_001_003', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 4, 'operation': 'junior_kx_2down_32_src04', 'skill_id': 'jh_數學2下_ConstructingEqualLineSegmentsAndAngles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-2_in_class_practice_002_004', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 5, 'operation': 'junior_kx_2down_32_src05', 'skill_id': 'jh_數學2下_ConstructingEqualLineSegmentsAndAngles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-2_example_003_005', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 6, 'operation': 'junior_kx_2down_32_src06', 'skill_id': 'jh_數學2下_ConstructingEqualLineSegmentsAndAngles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-2_in_class_practice_003_006', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 7, 'operation': 'junior_kx_2down_32_src07', 'skill_id': 'jh_數學2下_ConstructingEqualLineSegmentsAndAngles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-2_example_004_007', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 8, 'operation': 'junior_kx_2down_32_src08', 'skill_id': 'jh_數學2下_ConstructingEqualLineSegmentsAndAngles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-2_in_class_practice_004_008', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 9, 'operation': 'junior_kx_2down_32_src09', 'skill_id': 'jh_數學2下_ConstructingPerpendicularBisectorsAndAngleBisectors', 'source_anchor_id': 'junior_high_math_jh_2_down_3-2_example_005_009', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 10, 'operation': 'junior_kx_2down_32_src10', 'skill_id': 'jh_數學2下_ConstructingPerpendicularBisectorsAndAngleBisectors', 'source_anchor_id': 'junior_high_math_jh_2_down_3-2_in_class_practice_005_010', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 11, 'operation': 'junior_kx_2down_32_src11', 'skill_id': 'jh_數學2下_ConstructingPerpendicularBisectorsAndAngleBisectors', 'source_anchor_id': 'junior_high_math_jh_2_down_3-2_in_class_practice_006_011', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 12, 'operation': 'junior_kx_2down_32_src12', 'skill_id': 'jh_數學2下_ConstructingPerpendicularBisectorsAndAngleBisectors', 'source_anchor_id': 'junior_high_math_jh_2_down_3-2_example_006_012', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 13, 'operation': 'junior_kx_2down_32_src13', 'skill_id': 'jh_數學2下_ConstructingPerpendicularBisectorsAndAngleBisectors', 'source_anchor_id': 'junior_high_math_jh_2_down_3-2_in_class_practice_007_013', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'number')}, {'order': 14, 'operation': 'junior_kx_2down_32_src14', 'skill_id': 'jh_數學2下_ConstructingPerpendicularBisectorsAndAngleBisectors', 'source_anchor_id': 'junior_high_math_jh_2_down_3-2_example_007_014', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 15, 'operation': 'junior_kx_2down_32_src15', 'skill_id': 'jh_數學2下_ConstructingPerpendicularBisectorsAndAngleBisectors', 'source_anchor_id': 'junior_high_math_jh_2_down_3-2_example_008_015', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 16, 'operation': 'junior_kx_2down_32_src16', 'skill_id': 'jh_數學2下_ConstructingPerpendicularBisectorsAndAngleBisectors', 'source_anchor_id': 'junior_high_math_jh_2_down_3-2_in_class_practice_008_016', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 17, 'operation': 'junior_kx_2down_32_src17', 'skill_id': 'jh_數學2下_ConstructingPerpendicularBisectorsAndAngleBisectors', 'source_anchor_id': 'junior_high_math_jh_2_down_3-2_in_class_practice_009_017', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 18, 'operation': 'junior_kx_2down_32_src18', 'skill_id': 'jh_數學2下_ConstructingEqualLineSegmentsAndAngles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-2_in_class_practice_010_018', 'source_kind': 'in_class_practice', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 19, 'operation': 'junior_kx_2down_32_src19', 'skill_id': 'jh_數學2下_ConstructingPerpendicularBisectorsAndAngleBisectors', 'source_anchor_id': 'junior_high_math_jh_2_down_3-2_in_class_practice_011_019', 'source_kind': 'in_class_practice', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 20, 'operation': 'junior_kx_2down_32_src20', 'skill_id': 'jh_數學2下_ConstructingPerpendicularBisectorsAndAngleBisectors', 'source_anchor_id': 'junior_high_math_jh_2_down_3-2_in_class_practice_012_020', 'source_kind': 'in_class_practice', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 21, 'operation': 'junior_kx_2down_32_src21', 'skill_id': 'jh_數學2下_ConstructingPerpendicularBisectorsAndAngleBisectors', 'source_anchor_id': 'junior_high_math_jh_2_down_3-2_in_class_practice_013_021', 'source_kind': 'in_class_practice', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 22, 'operation': 'junior_kx_2down_32_src22', 'skill_id': 'jh_數學2下_ConstructingEqualLineSegmentsAndAngles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-2_exercise_001_022', 'source_kind': 'textbook_exercise', 'stage': 'assessment', 'assessment_position': 1, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 23, 'operation': 'junior_kx_2down_32_src23', 'skill_id': 'jh_數學2下_ConstructingEqualLineSegmentsAndAngles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-2_exercise_002_023', 'source_kind': 'textbook_exercise', 'stage': 'assessment', 'assessment_position': 2, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 24, 'operation': 'junior_kx_2down_32_src24', 'skill_id': 'jh_數學2下_ConstructingPerpendicularBisectorsAndAngleBisectors', 'source_anchor_id': 'junior_high_math_jh_2_down_3-2_exercise_003_024', 'source_kind': 'textbook_exercise', 'stage': 'assessment', 'assessment_position': 3, 'grading': 'objective', 'modes': ('number',)}, {'order': 25, 'operation': 'junior_kx_2down_32_src25', 'skill_id': 'jh_數學2下_ConstructingPerpendicularBisectorsAndAngleBisectors', 'source_anchor_id': 'junior_high_math_jh_2_down_3-2_exercise_004_025', 'source_kind': 'textbook_exercise', 'stage': 'assessment', 'assessment_position': 4, 'grading': 'objective', 'modes': ('yes_no', 'yes_no', 'yes_no', 'yes_no')}, {'order': 26, 'operation': 'junior_kx_2down_32_src26', 'skill_id': 'jh_數學2下_ConstructingPerpendicularBisectorsAndAngleBisectors', 'source_anchor_id': 'junior_high_math_jh_2_down_3-2_exercise_005_026', 'source_kind': 'textbook_exercise', 'stage': 'assessment', 'assessment_position': 5, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 27, 'operation': 'junior_kx_2down_32_src27', 'skill_id': 'jh_數學2下_ConstructingPerpendicularBisectorsAndAngleBisectors', 'source_anchor_id': 'junior_high_math_jh_2_down_3-2_exercise_006_027', 'source_kind': 'textbook_exercise', 'stage': 'assessment', 'assessment_position': 6, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'yes_no', 'A_B_C', 'yes_no', 'A_B_C')})}
OPERATIONS={k:v["order"] for k,v in FORMAL.items()}
_HOST_BY_ORDER={v["order"]:v for v in FORMAL.values()}
SKILLS=tuple(dict.fromkeys(v["skill_id"] for v in FORMAL.values()))
def anchor(order):return _HOST_BY_ORDER[order]["source_anchor_id"]
def anchor(order):return _HOST_BY_ORDER[order]["source_anchor_id"]
def skill_for(order):return _HOST_BY_ORDER[order]["skill_id"]
def stage(order):return _HOST_BY_ORDER[order]["stage"]
def mastery_for(order):return _HOST_BY_ORDER[order]["operation"]

def _host_tex(s):
    return _host_re.sub(r"\$([^$]+)\$", lambda m:r"\("+m.group(1)+r"\)", s)

def generate(order,seed):
    row=_HOST_BY_ORDER[order]; payload=_raw_generate(order,seed)
    if payload["component_id"]!=anchor(order) or (payload.get("skill_id") and payload["skill_id"]!=skill_for(order)):raise ValueError("source_binding_mismatch")
    parts=payload["answer_contract"]["parts"]
    if len(parts)!=len(row["modes"]):raise ValueError("part_count_mismatch")
    for part,mode in zip(parts,row["modes"]):
        part["mode"]=mode;part["label"]=_host_tex(part["label"])
        if "choices" not in part:part["input_type"]="number" if mode=="number" else "text"
    stem=_host_tex(payload["question_text"]); payload.update(correct_answer=dict(payload["answer"]),skill_id=skill_for(order),question=stem,question_text=stem,domain_key=DOMAIN_KEY,source_kind=row["stage"],stage=row["stage"],assessment_position=row["assessment_position"],source_order=order,grading=row["grading"],reference_visibility="after_grade",input_mapping={p["key"]:p["label"] for p in parts},visual_spec=None)
    payload["reference_solution"]=[_host_tex(t) if isinstance(t,str) else t for t in payload["reference_solution"]]
    payload["answer_contract"].update(grading=row["grading"],presentation_mode="multiple_inputs")
    from core.junior_generated_visual import data_url,NS
    from xml.etree import ElementTree as ET
    payload.pop("visual_html",None);payload.pop("seed",None)
    sc=_scenario(order,seed)
    figures=[]
    def panel(svg,caption):
        root=ET.fromstring(svg)
        root.attrib.pop("style",None)
        x,y,width,height=map(float,root.attrib["viewBox"].split())
        outer=ET.Element(NS+"svg",{"viewBox":f"0 0 {width:g} {height+24:g}"})
        label=ET.SubElement(outer,NS+"text",{"x":"12","y":"17","font-size":"14","fill":"#111","font-weight":"bold"})
        label.text=caption
        root.set("x","0");root.set("y","24");root.set("width",f"{width:g}");root.set("height",f"{height:g}")
        outer.append(root)
        return {"svg":ET.tostring(outer,encoding="unicode")}
    if sc["main"]: figures.append(panel(sc["main"],"題目附圖"))
    choice_panels=False
    lines=[sc["intro"]]
    for i,(part,sp) in enumerate(zip(sc["parts"],parts),1):
        opts=part.get("options") or []
        sp.pop("options",None)
        lines.append(part["stem"])
        if opts and len(set(x["text"] for x in opts))>1:
            lines.extend(f"({x['label']}) {x['text']}" for x in opts)
        if any(x.get("svg") for x in opts):
            choice_panels=True
            for x in opts:
                if x.get("svg"):figures.append(panel(x["svg"],f"第{i}小題　選項 {x['label']}"))
    payload["question_text"]=payload["question"]=_host_tex("\n".join(lines))
    if figures:
        payload["image_base64"]=data_url(figures)
        payload["visual_spec"]={"kind":"image","placement":"stem","choice_panels":choice_panels,"handwriting_allowed":True,"alt":"尺規作圖示意圖及選項"}
    return payload

def build(*,seed,domain_operation,constraints=None):
    if domain_operation not in OPERATIONS:raise ValueError("unknown operation")
    if seed is None:seed=random.SystemRandom().getrandbits(32)
    payload=generate(OPERATIONS[domain_operation],seed)
    return {"domain_operation":domain_operation,"answer":payload["answer"],"givens":{"seed":seed,"source_anchor_id":payload["component_id"]}}

def validate(envelope):
    try:return build(seed=envelope["givens"]["seed"],domain_operation=envelope["domain_operation"])==envelope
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
