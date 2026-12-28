# -*- coding: utf-8 -*-
"""Gencode V3 candidate_34: 3-4 perpendicular/angle bisectors and isosceles triangles.

Standard library only, deterministic, original SVG built from computed coordinates.
Diagram point names are the letters used in the stem; helper points start with "_" or are
listed in payload["geometry_marks"]["points"].
Public API: build, validate, adapt, generate, check_part, check, _RAW_OPERATIONS.
"""
import hashlib
import math
import random
from fractions import Fraction as F
from xml.sax.saxutils import escape

_RAW_DOMAIN_KEY = "junior_kangxuan_2down_34_bisectors_isosceles"
TIER = {"basic": 1, "advanced": 2, "assessment": 3}
PFX = "junior_high_math_jh_2_down_3-4_"
PB, PBC = "jh_數學2下_PerpendicularBisectorProperty", "jh_數學2下_PerpendicularBisectorConverseProperty"
AB_, ABC_ = "jh_數學2下_AngleBisectorProperty", "jh_數學2下_AngleBisectorConverseProperty"
CA, IP = "jh_數學2下_ComprehensiveApplications", "jh_數學2下_IsoscelesTriangleProperty"
ICP = "jh_數學2下_IsoscelesTriangleConverseProperty"
AICP = "jh_數學2下_ApplicationOfIsoscelesTriangleConverseProperty"
# order, skill, stage, anchor tail, modes (n number, y yes_no, c A_B_C)
SPEC = [
    (1, PB, "advanced", "in_class_practice_001_001", "n"),
    (2, PBC, "basic", "example_001_002", "yc"),
    (3, PBC, "advanced", "in_class_practice_002_003", "nn"),
    (4, AB_, "advanced", "in_class_practice_003_004", "nn"),
    (5, ABC_, "basic", "example_002_005", "yc"),
    (6, ABC_, "advanced", "in_class_practice_004_006", "n"),
    (7, CA, "basic", "example_003_007", "n"),
    (8, CA, "advanced", "in_class_practice_005_008", "n"),
    (9, IP, "basic", "example_004_009", "n"),
    (10, IP, "advanced", "in_class_practice_006_010", "n"),
    (11, ICP, "basic", "example_005_011", "yc"),
    (12, ICP, "advanced", "in_class_practice_007_012", "c"),
    (13, AICP, "basic", "example_006_013", "yc"),
    (14, AICP, "advanced", "in_class_practice_008_014", "n"),
    (15, IP, "basic", "in_class_practice_009_015", "y"),
    (16, ABC_, "basic", "in_class_practice_010_016", "y"),
    (17, AB_, "basic", "in_class_practice_011_017", "y"),
    (18, IP, "basic", "in_class_practice_012_018", "y"),
    (19, PB, "assessment", "exercise_001_019", "n"),
    (20, AB_, "assessment", "exercise_002_020", "n"),
    (21, CA, "assessment", "exercise_003_021", "n"),
    (22, IP, "assessment", "exercise_004_022", "n"),
    (23, AICP, "assessment", "exercise_005_023", "yc"),
    (24, CA, "assessment", "exercise_006_024", "ycyc"),
]
MODE = {"n": "number", "y": "yes_no", "c": "A_B_C"}
_RAW_OPERATIONS = ["junior_kx_2down_34_src%02d" % s[0] for s in SPEC]
_BY_OP = {"junior_kx_2down_34_src%02d" % s[0]: s for s in SPEC}


# ---------------------------------------------------------------- geometry helpers
def sub(p, q): return (p[0] - q[0], p[1] - q[1])
def add(p, q): return (p[0] + q[0], p[1] + q[1])
def mul(p, k): return (p[0] * k, p[1] * k)
def dot(p, q): return p[0] * q[0] + p[1] * q[1]
def cross(p, q): return p[0] * q[1] - p[1] * q[0]
def norm(p): return math.hypot(p[0], p[1])
def unit(p): n = norm(p); return (p[0] / n, p[1] / n)
def lerp(p, q, t): return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
def rd(d): return math.radians(d)
def S(d): return math.sin(rd(d))
def C_(d): return math.cos(rd(d))


def foot(p, a, b):
    d = sub(b, a)
    return add(a, mul(d, dot(sub(p, a), d) / dot(d, d)))


def isect(p, d, q, e):
    """point where line p+s*d meets q+t*e"""
    s = cross(sub(q, p), e) / cross(d, e)
    return add(p, mul(d, s))


def tri_sides(a, b, c):
    """a=BC, b=CA, c=AB -> (A, B, C) with B at origin and C on +x axis"""
    x = (c * c + a * a - b * b) / (2.0 * a)
    return (x, math.sqrt(max(c * c - x * x, 0.0))), (0.0, 0.0), (float(a), 0.0)


def tri_angles(a, b, c):
    return tri_sides(S(a), S(b), S(c))


def ang_at(v, a, b):
    u, w = sub(a, v), sub(b, v)
    return math.degrees(math.acos(max(-1, min(1, dot(u, w) / (norm(u) * norm(w))))))


def inside_convex(poly, p, margin=0.0):
    s = None
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        c = cross(sub(b, a), sub(p, a)) / norm(sub(b, a))
        if c < margin:
            return False
    return True


def ray_hit(poly, o, d):
    best = None
    for i in range(len(poly)):
        a, b = poly[i], poly[(i + 1) % len(poly)]
        e = sub(b, a)
        den = cross(d, e)
        if abs(den) < 1e-12:
            continue
        t = cross(sub(a, o), e) / den
        u = cross(sub(a, o), d) / den
        if t > 1e-9 and -1e-9 <= u <= 1 + 1e-9 and (best is None or t < best):
            best = t
    return add(o, mul(d, best))


# ---------------------------------------------------------------- SVG diagram
class Dia:
    def __init__(s, pts, flip=False):
        s.p = {k: (float(v[0]), float(v[1])) for k, v in pts.items()}
        s.flip = flip
        s.segs, s.ticks, s.rights, s.arcs, s.texts, s.sides = [], [], [], [], [], []

    def seg(s, a, b, dash=False, col="#222"): s.segs.append((a, b, dash, col)); return s
    def tick(s, a, b, n): s.ticks.append((a, b, n)); return s
    def right(s, v, a, b): s.rights.append((v, a, b)); return s
    def arc(s, v, a, b, n=1): s.arcs.append((v, a, b, n)); return s
    def txt(s, v, a, b, text): s.texts.append((v, a, b, text)); return s
    def lab(s, a, b, text): s.sides.append((a, b, text)); return s

    def _xf(s):
        xs = [(-x if s.flip else x) for x, y in s.p.values()]
        ys = [y for x, y in s.p.values()]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        w, h = max(x1 - x0, 1e-9), max(y1 - y0, 1e-9)
        k = min(240 / w, 170 / h)
        ox, oy = (300 - k * w) / 2, (230 - k * h) / 2
        return lambda q: (ox + k * ((-q[0] if s.flip else q[0]) - x0), oy + k * (y1 - q[1]))

    def svg(s):
        T = s._xf()
        P = {k: T(v) for k, v in s.p.items()}
        o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 230" width="300" height="230" '
             'role="img" font-family="sans-serif">', '<rect width="300" height="230" fill="#fff"/>']
        for a, b, dash, col in s.segs:
            o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="1.6"%s/>' % (
                P[a][0], P[a][1], P[b][0], P[b][1], col, ' stroke-dasharray="5 4"' if dash else ""))
        for a, b, n in s.ticks:
            m = lerp(P[a], P[b], .5)
            d = unit(sub(P[b], P[a]))
            nv = (-d[1], d[0])
            for i in range(n):
                c = add(m, mul(d, (i - (n - 1) / 2.0) * 5))
                o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#c0392b" stroke-width="1.8"/>' % (
                    c[0] - 4.5 * nv[0], c[1] - 4.5 * nv[1], c[0] + 4.5 * nv[0], c[1] + 4.5 * nv[1]))
        for v, a, b in s.rights:
            ua, ub = unit(sub(P[a], P[v])), unit(sub(P[b], P[v]))
            p1, p3 = add(P[v], mul(ua, 9)), add(P[v], mul(ub, 9))
            p2 = add(p1, mul(ub, 9))
            o.append('<polyline points="%.2f,%.2f %.2f,%.2f %.2f,%.2f" fill="none" stroke="#2471a3" stroke-width="1.5"/>' % (
                p1[0], p1[1], p2[0], p2[1], p3[0], p3[1]))
        for v, a, b, n in s.arcs:
            a1 = math.atan2(P[a][1] - P[v][1], P[a][0] - P[v][0])
            a2 = math.atan2(P[b][1] - P[v][1], P[b][0] - P[v][0])
            df = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
            for i in range(n):
                r = 17 + 5 * i
                o.append('<path d="M %.2f %.2f A %d %d 0 0 %d %.2f %.2f" fill="none" stroke="#1e8449" stroke-width="1.5"/>' % (
                    P[v][0] + r * math.cos(a1), P[v][1] + r * math.sin(a1), r, r, 1 if df > 0 else 0,
                    P[v][0] + r * math.cos(a2), P[v][1] + r * math.sin(a2)))
        names = [k for k in P if not k.startswith("_")]
        cen = (sum(P[k][0] for k in names) / len(names), sum(P[k][1] for k in names) / len(names))
        placed = []
        for k in names:
            best, bs = None, -1e9
            for i in range(16):
                t = 2 * math.pi * i / 16
                c = (P[k][0] + 14 * math.cos(t), P[k][1] + 14 * math.sin(t))
                if not (10 <= c[0] <= 290 and 10 <= c[1] <= 220):
                    continue
                out = dot(unit(sub(P[k], cen)) if norm(sub(P[k], cen)) > 1e-6 else (0, -1), (math.cos(t), math.sin(t)))
                dm = min([norm(sub(c, q)) for kk, q in P.items() if kk != k] + [norm(sub(c, q)) for q in placed] + [99])
                sc = min(dm, 22) + 4 * out
                if sc > bs:
                    best, bs = c, sc
            best = best or P[k]
            placed.append(best)
            o.append('<text x="%.2f" y="%.2f" font-size="15" font-weight="bold" text-anchor="middle" '
                     'dominant-baseline="central" fill="#111">%s</text>' % (best[0], best[1], escape(k)))
        for a, b, text in s.sides:
            m = lerp(P[a], P[b], .5)
            d = unit(sub(P[b], P[a]))
            nv = (-d[1], d[0])
            if dot(nv, sub(m, cen)) < 0:
                nv = (-nv[0], -nv[1])
            c = add(m, mul(nv, 12))
            o.append('<text x="%.2f" y="%.2f" font-size="13" text-anchor="middle" dominant-baseline="central" '
                     'fill="#6c3483">%s</text>' % (c[0], c[1], escape(text)))
        for v, a, b, text in s.texts:
            d = add(unit(sub(P[a], P[v])), unit(sub(P[b], P[v])))
            d = unit(d) if norm(d) > 1e-6 else (0, -1)
            c = add(P[v], mul(d, 36))
            o.append('<text x="%.2f" y="%.2f" font-size="12" text-anchor="middle" dominant-baseline="central" '
                     'fill="#1e8449">%s</text>' % (c[0], c[1], escape(text)))
        o.append("</svg>")
        return "".join(o)

    def meta(s):
        eq, ea = {}, {}
        for a, b, n in s.ticks:
            eq.setdefault(str(n), []).append([a, b])
        for v, a, b, n in s.arcs:
            ea.setdefault(str(n), []).append([v, a, b])
        return {"points": {k: [round(v[0], 6), round(v[1], 6)] for k, v in s.p.items()},
                "equal_segments": eq, "equal_angles": ea,
                "right_angles": [list(r) for r in s.rights]}


# ---------------------------------------------------------------- text helpers
def N(x):
    x = F(x)
    if x.denominator == 1:
        return str(x.numerator)
    d = x.denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    if d == 1:
        s = ("%.6f" % float(x)).rstrip("0").rstrip(".")
        return s
    return "\\frac{%d}{%d}" % (x.numerator, x.denominator)


def L(x): return "$" + N(x) + "$"
def dg(x): return "$" + N(x) + "^\\circ$"
def ang(s): return "$\\angle " + s + "$"
def sg(s): return "$\\overline{" + s + "}$"
def tri(s): return "$\\triangle " + s + "$"
def astr(x):
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def nm(v, label): return ("number", F(v), label)
def yn(b, label): return ("yes_no", "是" if b else "否", label)


def opts(r, correct, wrongs):
    items = [(True, correct)] + [(False, w) for w in wrongs]
    r.shuffle(items)
    letter = "ABC"[[i for i, it in enumerate(items) if it[0]][0]]
    return "\n".join("%s：%s" % ("ABC"[i], it[1]) for i, it in enumerate(items)), ("choice", letter)


def ab(letter, label): return ("A_B_C", letter, label)


TRI = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (9, 12, 15), (6, 8, 10), (10, 24, 26)]
BIS = []
for _a in range(3, 49):
    for _b in range(3, 49):
        _c = math.isqrt(_a * _a + _b * _b)
        if _c * _c == _a * _a + _b * _b and _c <= 60 and (_a * _b) % (_b + _c) == 0:
            BIS.append((_a, _b, _c, _a * _b // (_b + _c)))


def rt_dia(r, s, Lg, hyp_ticks=True, show=()):
    """right angle C at origin, B=(0,s), A=(Lg,0), P on CA with PA=PB, M midpoint of AB"""
    x = F(Lg * Lg - s * s, 2 * Lg)
    A, B, Cc, Pp = (float(Lg), 0.0), (0.0, float(s)), (0.0, 0.0), (float(x), 0.0)
    Mm = lerp(A, B, .5)
    d = Dia({"A": A, "B": B, "C": Cc, "P": Pp, "M": Mm}, r.random() < .5)
    for a, b in (("A", "B"), ("B", "C"), ("C", "A"), ("P", "B"), ("P", "M")):
        d.seg(a, b, a == "P" and b == "M")
    d.tick("A", "M", 1).tick("M", "B", 1).tick("P", "A", 2).tick("P", "B", 2)
    d.right("C", "A", "B").right("M", "P", "A")
    return d, x


# ---------------------------------------------------------------- operations
def op01(r):
    x = r.randint(9, 15); b = r.randint(4, x - 3); a = r.randint(x - b + 1, x + b - 1)
    A, B, Cc = tri_sides(a, b, x)
    cb = (x * x + a * a - b * b) / (2.0 * x * a)
    D = add(B, mul(unit(sub(A, B)), a / (2 * cb)))
    d = Dia({"A": A, "B": B, "C": Cc, "D": D, "M": lerp(B, Cc, .5)}, r.random() < .5)
    d.seg("A", "B").seg("B", "C").seg("C", "A").seg("D", "C").seg("D", "M", True)
    d.tick("B", "D", 1).tick("D", "C", 1).tick("B", "M", 2).tick("M", "C", 2).right("M", "D", "C").lab("A", "C", str(b))
    stem = ("如圖，%s中，D在%s上，直線DM為%s的中垂線（M為%s的中點）。已知%s=%s，%s的周長為%s，求%s的長度。" % (
        tri("ABC"), sg("AB"), sg("BC"), sg("BC"), sg("AC"), L(b), tri("ADC"), L(x + b), sg("AB")))
    sol = ["D在BC的中垂線上，所以DB=DC。", "△ADC周長=AD+DC+AC=AD+DB+AC=AB+AC。", "AB=%d-%d=%d。" % (x + b, b, x)]
    return stem, [nm(x, "AB的長度")], d, sol


def op02(r):
    eq = r.random() < .5
    if eq:
        pa = pb = r.randint(5, 10); c = r.randint(3, 2 * pa - 2)
    else:
        pa = r.randint(5, 10); pb = pa + r.choice([-3, -2, -1, 1, 2, 3]); c = r.randint(abs(pa - pb) + 2, pa + pb - 2)
    P, A, B = tri_sides(c, pb, pa)
    M = foot(P, A, B)
    d = Dia({"P": P, "A": A, "B": B, "M": M}, r.random() < .5)
    d.seg("P", "A").seg("P", "B").seg("A", "B").seg("P", "M", True).right("M", "P", "A")
    if eq:
        d.tick("P", "A", 1).tick("P", "B", 1)
    else:
        d.lab("P", "A", str(pa)).lab("P", "B", str(pb))
    if eq:
        o, (_, lt) = opts(r, "因為PA=PB（斜邊相等）、PM為公共邊且∠PMA=∠PMB=90°，所以△PMA≅△PMB（RHS），得AM=BM，P在AB的中垂線上。",
                          ["因為∠PAM=∠PBM且∠PMA=∠PMB，三角相等所以AM=BM。", "因為PM=AB，所以P在AB的中垂線上。"])
    else:
        o, (_, lt) = opts(r, "因為PA≠PB，P到A、B兩端點不等距，所以P不在AB的中垂線上。",
                          ["因為PM⊥AB，所以P一定在AB的中垂線上。", "因為P在AB外，所以P不可能在AB的中垂線上。"])
    stem = ("如圖，P為線段%s外一點，PM⊥%s於M，已知%s=%s，%s=%s。\n(1) P是否在%s的中垂線上？\n(2) 選出正確的判斷理由：\n%s" % (
        sg("AB"), sg("AB"), sg("PA"), L(pa), sg("PB"), L(pb), sg("AB"), o))
    sol = ["P在中垂線上⇔PA=PB。", "PA=%d，PB=%d，%s。" % (pa, pb, "相等，可用RHS證明△PMA≅△PMB" if eq else "不相等，故不在中垂線上")]
    return stem, [yn(eq, "P是否在AB的中垂線上"), ab(lt, "理由")], d, sol


def op03(r):
    s, Lg, h = r.choice(TRI[:5] + TRI[:3]); k = r.choice([1, 1, 2])
    s, Lg, h = s * k, Lg * k, h * k
    if s > Lg: s, Lg = Lg, s
    d, x = rt_dia(r, s, Lg)
    stem = ("如圖，%s中，∠C=90°，M為斜邊%s的中點，P在%s上，且PM⊥%s。已知%s=%s，%s=%s。\n(1) 求%s的長度。\n(2) 求%s的周長。" % (
        tri("ABC"), sg("AB"), sg("AC"), sg("AB"), sg("BC"), L(s), sg("AM"), L(F(h, 2)), sg("AC"), tri("PBC")))
    sol = ["PM為AB的中垂線，AB=%d，AC=√(%d²-%d²)=%d。" % (h, h, s, Lg), "PB=PA，△PBC周長=PB+PC+BC=PA+PC+BC=AC+BC=%d+%d=%d。" % (Lg, s, Lg + s)]
    return stem, [nm(Lg, "AC的長度"), nm(Lg + s, "△PBC的周長")], d, sol


def op04(r):
    a, b, c, dd = r.choice(BIS)
    A, B, Cc, D = (0.0, float(b)), (float(a), 0.0), (0.0, 0.0), (float(dd), 0.0)
    E = foot(D, A, B)
    d = Dia({"A": A, "B": B, "C": Cc, "D": D, "E": E}, r.random() < .5)
    d.seg("A", "B").seg("B", "C").seg("C", "A").seg("A", "D").seg("D", "E")
    d.tick("D", "C", 1).tick("D", "E", 1).right("C", "A", "B").right("E", "D", "A").arc("A", "C", "D", 1).arc("A", "D", "E", 1)
    area = F(c * dd, 2)
    stem = ("如圖，%s中，∠C=90°，%s平分∠BAC交%s於D，DE⊥%s於E。已知%s=%s，D到%s的距離（即%s）為%s。\n(1) 求%s的長度。\n(2) 求%s的面積。" % (
        tri("ABC"), sg("AD"), sg("BC"), sg("AB"), sg("AB"), L(c), sg("AC"), sg("CD"), L(dd), sg("DE"), tri("ABD")))
    sol = ["D在∠BAC的平分線上，所以DE=DC=%d。" % dd, "△ABD面積=AB×DE÷2=%d×%d÷2=%s。" % (c, dd, astr(area))]
    return stem, [nm(dd, "DE的長度"), nm(area, "△ABD的面積")], d, sol


def _angle_pt(r, th, a, b):
    t = rd(th)
    return ((b + a * math.cos(t)) / math.sin(t), a)


def op05(r):
    eq = r.random() < .5
    while True:
        th = r.choice([50, 60, 70, 80, 90, 100, 110, 120])
        a = r.randint(3, 6); b = a if eq else a + r.choice([-2, -1, 1, 2])
        if b < 2 or (b == a) != eq: continue
        px, py = _angle_pt(r, th, a, b)
        u2 = (C_(th), S(th)); Pp = (px, py)
        if px > .3 and dot(Pp, u2) > .3 and px < 12: break
    D, E = (px, 0.0), mul(u2, dot(Pp, u2))
    ra, rb = (max(px, norm(E)) + 1.4, 0), mul(u2, max(px, norm(E)) + 1.4)
    d = Dia({"O": (0, 0), "A": (ra[0], 0), "B": rb, "P": Pp, "D": D, "E": E}, r.random() < .5)
    d.seg("O", "A").seg("O", "B").seg("O", "P").seg("P", "D").seg("P", "E").right("D", "P", "O").right("E", "P", "O")
    if eq: d.tick("P", "D", 1).tick("P", "E", 1)
    else: d.lab("P", "D", str(a)).lab("P", "E", str(b))
    if eq:
        o, (_, lt) = opts(r, "△OPD與△OPE中，OP為公共斜邊，PD=PE，且為直角三角形，所以△OPD≅△OPE（RHS），∠POD=∠POE。",
                          ["因為OD=OE（三邊相等，SSS），所以△OPD≅△OPE。", "因為∠OPD=∠OPE=90°，所以OP平分∠AOB。"])
    else:
        o, (_, lt) = opts(r, "PD≠PE，無法得到△OPD≅△OPE，所以不能保證OP平分∠AOB。",
                          ["因為PD⊥OA、PE⊥OB，所以OP一定平分∠AOB。", "因為OP是公共邊，所以∠POD=∠POE。"])
    stem = ("如圖，P在∠AOB內部，PD⊥%s於D，PE⊥%s於E，已知%s=%s，%s=%s。\n(1) 射線OP是否平分∠AOB？\n(2) 選出正確的判斷理由：\n%s" % (
        sg("OA"), sg("OB"), sg("PD"), L(a), sg("PE"), L(b), o))
    return stem, [yn(eq, "OP是否平分∠AOB"), ab(lt, "理由")], d, ["角內一點到兩邊等距⇔在角平分線上。PD=%d，PE=%d。" % (a, b)]


def op06(r):
    while True:
        al = r.randint(15, 40); be = r.randint(30, 85); cc = 180 - 2 * al - be
        if 20 <= cc <= 85: break
    A, B, Cc = tri_angles(2 * al, be, cc)
    D = lerp(B, Cc, S(cc) / (S(cc) + S(be)))
    E, Fp = foot(D, A, B), foot(D, A, Cc)
    d = Dia({"A": A, "B": B, "C": Cc, "D": D, "E": E, "F": Fp}, r.random() < .5)
    d.seg("A", "B").seg("B", "C").seg("C", "A").seg("A", "D").seg("D", "E").seg("D", "F")
    d.tick("D", "E", 1).tick("D", "F", 1).right("E", "D", "A").right("F", "D", "A").arc("A", "B", "D", 1).arc("A", "D", "C", 1)
    stem = ("如圖，%s中，D在%s上，DE⊥%s於E，DF⊥%s於F，且%s=%s。已知%s=%s，%s=%s，求%s的度數。" % (
        tri("ABC"), sg("BC"), sg("AB"), sg("AC"), sg("DE"), sg("DF"), ang("BAD"), dg(al), ang("B"), dg(be), ang("C")))
    return stem, [nm(cc, "∠C的度數")], d, ["DE=DF，D在∠A的平分線上，∠BAC=2×%d°=%d°。" % (al, 2 * al), "∠C=180°-%d°-%d°=%d°。" % (2 * al, be, cc)]


def op07(r):
    h = r.randint(5, 12); t = r.randint(2, h - 1); w = t + r.randint(3, 6)
    e = F(h * h + t * t, 2 * h)
    d = Dia({"A": (0, h), "B": (0, 0), "C": (w, 0), "D": (t, h), "E": (0, float(e))}, r.random() < .5)
    d.seg("A", "B").seg("B", "C").seg("C", "D").seg("D", "A").seg("E", "D")
    d.tick("E", "B", 1).tick("E", "D", 1).right("B", "A", "C").right("A", "B", "D").lab("A", "B", str(h)).lab("A", "D", str(t))
    stem = ("如圖，梯形ABCD中，%s∥%s，%s⊥%s，%s=%s，%s=%s。E在%s上，且E到B、D兩點等距（EB=ED）。求%s的長度。" % (
        sg("AD"), sg("BC"), sg("AB"), sg("BC"), sg("AB"), L(h), sg("AD"), L(t), sg("AB"), sg("BE")))
    sol = ["設BE=x，則ED=x，AE=%d-x。" % h, "直角△AED：(%d-x)²+%d²=x²。" % (h, t), "x=(%d²+%d²)/(2×%d)=%s。" % (h, t, h, astr(e))]
    return stem, [nm(e, "BE的長度")], d, sol


def op08(r):
    s, Lg, h = r.choice(TRI); k = r.choice([1, 1, 2])
    s, Lg, h = s * k, Lg * k, h * k
    if s > Lg: s, Lg = Lg, s
    d, x = rt_dia(r, s, Lg)
    stem = ("如圖，%s中，∠C=90°，%s=%s，%s=%s，%s=%s。斜邊%s的中垂線交%s於P（M為%s的中點）。求%s的長度。" % (
        tri("ABC"), sg("BC"), L(s), sg("AC"), L(Lg), sg("AB"), L(h), sg("AB"), sg("AC"), sg("AB"), sg("CP")))
    sol = ["設CP=x，PA=PB=%d-x。" % Lg, "(%d-x)²=x²+%d²。" % (Lg, s), "x=(%d²-%d²)/(2×%d)=%s。" % (Lg, s, Lg, astr(x))]
    return stem, [nm(x, "CP的長度")], d, sol


def op09(r):
    while True:
        be, ga = r.randint(35, 70), r.randint(35, 70)
        al = 180 - be - ga
        if al > max(be, ga) + 5: break
    A, B, Cc = tri_angles(al, be, ga)
    ab_, ac_ = norm(sub(A, B)), norm(sub(A, Cc))
    D = add(B, mul(unit(sub(Cc, B)), ab_)); E = add(Cc, mul(unit(sub(B, Cc)), ac_))
    d = Dia({"A": A, "B": B, "C": Cc, "D": D, "E": E}, r.random() < .5)
    d.seg("A", "B").seg("B", "C").seg("C", "A").seg("A", "D").seg("A", "E")
    d.tick("A", "B", 1).tick("B", "D", 1).tick("A", "C", 2).tick("C", "E", 2).txt("A", "E", "D", "?")
    ans = F(be + ga, 2)
    stem = ("如圖，%s中，D、E在%s上，%s=%s，%s=%s。已知%s=%s，%s=%s，求%s的度數。" % (
        tri("ABC"), sg("BC"), sg("AB"), sg("BD"), sg("AC"), sg("CE"), ang("B"), dg(be), ang("C"), dg(ga), ang("DAE")))
    sol = ["∠BAD=(180°-%d°)/2，∠CAE=(180°-%d°)/2。" % (be, ga), "∠DAE=∠BAD+∠CAE-∠BAC=(%d°+%d°)/2=%s°。" % (be, ga, astr(ans))]
    return stem, [nm(ans, "∠DAE的度數")], d, sol


def op10(r):
    ga = r.randint(18, 44)
    A, B, Cc = tri_angles(180 - 3 * ga, 2 * ga, ga)
    D = add(Cc, mul(unit(sub(B, Cc)), norm(sub(A, B))))
    d = Dia({"A": A, "B": B, "C": Cc, "D": D}, r.random() < .5)
    d.seg("A", "B").seg("B", "C").seg("C", "A").seg("A", "D")
    d.tick("A", "B", 1).tick("A", "D", 1).tick("D", "C", 1)
    stem = ("如圖，%s中，D在%s上，且%s=%s=%s。已知%s=%s，求%s的度數。" % (
        tri("ABC"), sg("BC"), sg("AB"), sg("AD"), sg("DC"), ang("C"), dg(ga), ang("B")))
    sol = ["DA=DC，所以∠DAC=∠C=%d°。" % ga, "∠ADB為△ADC外角，∠ADB=2×%d°=%d°。" % (ga, 2 * ga), "AB=AD，所以∠B=∠ADB=%d°。" % (2 * ga)]
    return stem, [nm(2 * ga, "∠B的度數")], d, sol


def op11(r):
    eq = r.random() < .5
    while True:
        if eq:
            be = ga = r.randint(35, 80)
        else:
            be, ga = r.randint(30, 100), r.randint(30, 100)
        al = 180 - be - ga
        if al >= 15 and len({al, be, ga}) == (2 if eq else 3) and (eq or True) and (be != 60 or not eq): break
    A, B, Cc = tri_angles(al, be, ga)
    d = Dia({"A": A, "B": B, "C": Cc}, r.random() < .5)
    d.seg("A", "B").seg("B", "C").seg("C", "A").txt("B", "A", "C", "%d°" % be).txt("C", "B", "A", "%d°" % ga)
    if eq: d.arc("B", "A", "C", 1).arc("C", "B", "A", 1)
    if eq:
        o, (_, lt) = opts(r, "AB=AC，因為∠B=∠C（等角對等邊）。", ["AB=BC，因為∠B=∠C。", "BC=AC，因為∠A=∠B。"])
    else:
        o, (_, lt) = opts(r, "三個角的度數互不相等，所以三邊長互不相等。", ["AB=AC，因為∠B與∠C都是銳角。", "BC=AC，因為∠A最小。"])
    stem = ("如圖，%s中，%s=%s，%s=%s。\n(1) %s是否為等腰三角形？\n(2) 選出正確的判斷：\n%s" % (
        tri("ABC"), ang("B"), dg(be), ang("C"), dg(ga), tri("ABC"), o))
    return stem, [yn(eq, "是否為等腰三角形"), ab(lt, "判斷")], d, ["∠A=%d°，三角分別為%d°、%d°、%d°。" % (al, al, be, ga)]


def op12(r):
    while True:
        x = r.randint(30, 80); y = 180 - 2 * x
        if x != 60 and y != x and y > 10: break
    vs = ["A", "B", "C"]; r.shuffle(vs)
    ap, b1, b2 = vs
    ang_of = {ap: y, b1: x, b2: x}
    A, B, Cc = tri_angles(ang_of["A"], ang_of["B"], ang_of["C"])
    d = Dia({"A": A, "B": B, "C": Cc}, r.random() < .5)
    d.seg("A", "B").seg("B", "C").seg("C", "A")
    g1 = r.choice([b1, b2]); P = {"A": A, "B": B, "C": Cc}
    for v in (ap, g1):
        o1, o2 = [k for k in "ABC" if k != v]
        d.txt(v, o1, o2, "%d°" % ang_of[v])
    sides = ["AB", "AC", "BC"]
    corr = "".join(sorted([ap + b1, ap + b2]))
    pair = lambda p, q: "%s=%s" % (p, q)
    corr_t = pair(*sorted([ap + b1, ap + b2], key=lambda z: "".join(sorted(z))))
    cs = ["".join(sorted(z)) for z in (ap + b1, ap + b2)]
    corr_t = "=".join(sorted(cs))
    wr = ["=".join(p) for p in (("AB", "AC"), ("AB", "BC"), ("AC", "BC")) if "=".join(p) != corr_t]
    o, (_, lt) = opts(r, corr_t, wr)
    stem = ("如圖，%s中，%s=%s，%s=%s。下列哪一個等式一定成立？\n%s" % (
        tri("ABC"), ang(ap), dg(y), ang(g1), dg(x), o))
    return stem, [ab(lt, "選出正確等式")], d, ["第三角=180°-%d°-%d°=%d°，與%d°相等，等角對等邊。" % (x, y, x, x)]


def op13(r):
    eq = r.random() < .5
    while True:
        u = r.randrange(40, 78, 2); ph = u // 2 if eq else r.randint(8, u - 8)
        if eq or (ph * 2 != u and len({ph, u - ph, 180 - u}) == 3): break
    ga = 180 - 2 * u
    Cc, A, B = (0.0, 0.0), (1.0, 0.0), (C_(ga), S(ga))
    ad = norm(sub(A, B)) * S(ph) / S(u - ph)
    D = (1 + ad, 0.0)
    d = Dia({"A": A, "B": B, "C": Cc, "D": D}, r.random() < .5)
    d.seg("D", "C").seg("A", "B").seg("B", "C").seg("B", "D")
    d.tick("C", "A", 1).tick("C", "B", 1).arc("A", "C", "B", 1).arc("B", "C", "A", 1)
    if eq:
        o, (_, lt) = opts(r, "∠CAB是△ABD的外角，∠CAB=∠D+∠ABD，故∠D=∠ABD，所以AB=AD。", ["因為AC=BC，所以AB=AD。", "因為∠ABC=2∠ABD，所以AB=2AD。"])
    else:
        o, (_, lt) = opts(r, "△ABD的三個內角互不相等，所以△ABD不是等腰三角形。", ["因為AC=BC，所以△ABD一定是等腰三角形。", "因為D、A、C共線，所以AB=AD。"])
    stem = ("如圖，D、A、C在同一直線上，且%s=%s。已知%s=%s，%s=%s。\n(1) %s是否為等腰三角形？\n(2) 選出正確的理由：\n%s" % (
        sg("AC"), sg("BC"), ang("ABC"), dg(u), ang("ABD"), dg(ph), tri("ABD"), o))
    return stem, [yn(eq, "△ABD是否為等腰三角形"), ab(lt, "理由")], d, ["AC=BC，∠CAB=∠ABC=%d°，∠D=%d°-%d°=%d°。" % (u, u, ph, u - ph)]


def op14(r):
    m, n = r.choice([(3, 5), (4, 5), (5, 13), (12, 13), (8, 17), (15, 17)]); k = r.choice([1, 1, 2])
    q = n * k; p = q + 2 * m * k
    be = math.degrees(math.acos(m / n)); al = be / 2
    A, B, Cc = tri_angles(al, be, 180 - 3 * al)
    kk = q / norm(sub(Cc, B)); A, B, Cc = [mul(v, kk) for v in (A, B, Cc)]
    D = lerp(B, A, (p - q) / p)
    d = Dia({"A": A, "B": B, "C": Cc, "D": D}, r.random() < .5)
    d.seg("A", "B").seg("B", "C").seg("C", "A").seg("C", "D")
    d.arc("A", "B", "C", 1).arc("C", "A", "D", 1).arc("B", "A", "C", 2).arc("D", "C", "B", 2)
    stem = ("如圖，%s中，D在%s上，且%s=%s，%s=%s。已知%s=%s，%s=%s，求%s的長度。" % (
        tri("ABC"), sg("AB"), ang("A"), ang("ACD"), ang("CDB"), ang("B"), sg("AB"), L(p), sg("BC"), L(q), sg("BD")))
    return stem, [nm(p - q, "BD的長度")], d, ["∠A=∠ACD，所以AD=CD。", "∠CDB=∠B，所以CD=CB=%d，AD=%d。" % (q, q), "BD=AB-AD=%d-%d=%d。" % (p, q, p - q)]


def op15(r):
    v = r.choice([0, 1, 2]); a = r.randint(8, 14)
    if v == 2:
        b = a + r.choice([-3, -2, 2, 3]); c = a; bc = r.randint(abs(b - c) + 2, b + c - 2)
    else:
        b = c = a; bc = r.randint(6, 2 * a - 4)
    A, B, Cc = tri_sides(bc, b, c)
    M = lerp(B, Cc, .5)
    pts = {"A": A, "B": B, "C": Cc}
    d = Dia(pts, r.random() < .5)
    d.seg("A", "B").seg("B", "C").seg("C", "A")
    if v in (0, 2):
        pts["M"] = M; pts["_T"] = (M[0], max(A[1], 1) * 1.3); d.p.update({"M": M, "_T": pts["_T"]})
        d.seg("M", "_T", True, "#8e44ad").right("M", "_T", "C").tick("B", "M", 2).tick("M", "C", 2)
        if v == 0: d.tick("A", "B", 1).tick("A", "C", 1)
        else: d.lab("A", "B", str(c)).lab("A", "C", str(b))
    else:
        Nn = lerp(A, B, .5); nv = unit((-(B[1] - A[1]), B[0] - A[0])); k = .6 * norm(sub(A, B))
        d.p.update({"N": Nn, "_L1": add(Nn, mul(nv, k)), "_L2": add(Nn, mul(nv, -k))})
        d.seg("_L1", "_L2", True, "#8e44ad").right("N", "A", "_L1").tick("A", "N", 2).tick("N", "B", 2).tick("A", "B", 1).tick("A", "C", 1)
    yes = v == 0
    stem = {0: "如圖，%s中，AB=AC，直線L為底邊%s的中垂線。L是否平分頂角%s？" % (tri("ABC"), sg("BC"), ang("BAC")),
            1: "如圖，%s中，AB=AC，直線L為腰%s的中垂線。L是否平分頂角%s？" % (tri("ABC"), sg("AB"), ang("BAC")),
            2: "如圖，%s中，%s=%s，%s=%s（兩腰不等），直線L為%s的中垂線。L是否平分%s？" % (tri("ABC"), sg("AB"), L(c), sg("AC"), L(b), sg("BC"), ang("BAC"))}[v]
    sol = {0: "AB=AC，A在BC的中垂線上，L過頂點A且AM平分頂角。", 1: "AB的中垂線不經過端點A，故不可能平分∠A。", 2: "AB≠AC，A不在BC的中垂線上，L不過A。"}[v]
    return stem, [yn(yes, "L是否平分頂角")], d, [sol]


def op16(r):
    v = r.choice("abc"); th = r.choice([50, 60, 70, 80, 90, 100, 110, 120]); t = rd(th)
    u1, u2, bis = (1.0, 0.0), (math.cos(t), math.sin(t)), (math.cos(t / 2), math.sin(t / 2))
    if v in "ab":
        P = mul(bis, r.uniform(2.2, 3.4)); D, E = foot(P, (0, 0), u1), foot(P, (0, 0), u2)
        m = max(norm(D), norm(E)) + 1.3
        d = Dia({"O": (0, 0), "A": mul(u1, m), "B": mul(u2, m), "P": P, "D": D, "E": E}, r.random() < .5)
        d.seg("O", "A").seg("O", "B").seg("P", "D").seg("P", "E").seg("O", "P", True)
        d.tick("P", "D", 1).tick("P", "E", 1).right("D", "P", "O").right("E", "P", "O")
        if v == "a":
            stem = "如圖，P在∠AOB內部，PD⊥OA於D，PE⊥OB於E，且PD=PE。P是否一定在∠AOB的角平分線上？"
            sol = "角內一點到兩邊等距，則此點在角平分線上。"
        else:
            stem = "如圖，P在∠AOB的角平分線上，PD⊥OA於D，PE⊥OB於E。是否一定PD=PE？"
            sol = "角平分線上的點到兩邊等距。"
        return stem, [yn(True, "判斷")], d, [sol]
    while True:
        oa = r.randint(4, 7); ob = oa + r.choice([-3, -2, 2, 3])
        if ob < 2: continue
        A, B = mul(u1, oa), mul(u2, ob); M = lerp(A, B, .5); nv = unit((-(B[1] - A[1]), B[0] - A[0]))
        c = []
        for i in range(-30, 31):
            s = i * .1; P = add(M, mul(nv, s))
            if cross(u1, P) > .5 and cross(P, u2) > .5 and abs(cross(bis, P)) > .6 and norm(P) < 8: c.append(P)
        if c: break
    P = r.choice(c)
    d = Dia({"O": (0, 0), "A": A, "B": B, "P": P, "_M": M}, r.random() < .5)
    d.seg("O", "A").seg("O", "B").seg("P", "A").seg("P", "B").seg("P", "_M", True).tick("P", "A", 1).tick("P", "B", 1)
    stem = "如圖，A、B分別在∠AOB的兩邊上（OA=%s，OB=%s），P在∠AOB內部且PA=PB。P是否一定在∠AOB的角平分線上？" % (oa, ob)
    return stem, [yn(False, "判斷")], d, ["PA=PB表示P在線段AB的中垂線上，與角平分線是不同的軌跡；OA≠OB時兩者不同。"]


def op17(r):
    eq = r.random() < .5; c = r.randint(6, 12)
    b = c if eq else c + r.choice([-3, -2, 2, 3])
    a = r.randint(abs(b - c) + 2, b + c - 2)
    A, B, Cc = tri_sides(a, b, c)
    D = lerp(B, Cc, c / (b + c))
    d = Dia({"A": A, "B": B, "C": Cc, "D": D}, r.random() < .5)
    d.seg("A", "B").seg("B", "C").seg("C", "A").seg("A", "D").arc("A", "B", "D", 1).arc("A", "D", "C", 1)
    if eq: d.tick("A", "B", 1).tick("A", "C", 1)
    d.lab("A", "B", str(c)).lab("A", "C", str(b))
    stem = "如圖，%s中，%s平分%s，D在%s上，%s=%s，%s=%s。是否一定%s=%s？" % (tri("ABC"), sg("AD"), ang("BAC"), sg("BC"), sg("AB"), L(c), sg("AC"), L(b), sg("BD"), sg("CD"))
    sol = "AB=AC，等腰三角形頂角平分線也是中線。" if eq else "角平分線只保證D到兩邊等距；BD:CD=AB:AC=%d:%d≠1。" % (c, b)
    return stem, [yn(eq, "是否BD=CD")], d, [sol]


def op18(r):
    al = r.randrange(20, 130, 2); true = (180 - al) // 2
    ok = r.random() < .5
    x = true if ok else true + r.choice([-8, -6, -4, -2, 2, 4, 6, 8, 10])
    base = (180 - al) / 2
    A, B, Cc = tri_angles(al, base, base)
    d = Dia({"A": A, "B": B, "C": Cc}, r.random() < .5)
    d.seg("A", "B").seg("B", "C").seg("C", "A").tick("A", "B", 1).tick("A", "C", 1).txt("A", "B", "C", "%d°" % al)
    stem = "如圖，%s中，AB=AC，%s=%s。小明算出%s=%s，這個答案正確嗎？" % (tri("ABC"), ang("A"), dg(al), ang("B"), dg(x))
    return stem, [yn(ok, "答案是否正確")], d, ["底角=(180°-%d°)/2=%d°。" % (al, true)]


def op19(r):
    u, v, w = r.choice(TRI); k = r.choice([1, 1, 2]); u, v, w = u * k, v * k, w * k
    m, bc = (u, v) if r.random() < .5 else (v, u)
    A, B, Cc = (0.0, float(m)), (float(bc), 0.0), (0.0, 0.0)
    D = add(A, mul(unit(sub(A, B)), m)); Nn = lerp(Cc, D, .5)
    d = Dia({"A": A, "B": B, "C": Cc, "D": D, "N": Nn}, r.random() < .5)
    d.seg("B", "D").seg("B", "C").seg("C", "A").seg("C", "D").seg("A", "N", True, "#8e44ad")
    d.tick("A", "C", 1).tick("A", "D", 1).tick("C", "N", 2).tick("N", "D", 2).right("C", "A", "B").right("N", "A", "D")
    stem = ("如圖，%s中，A在%s上，直線AN為%s的中垂線（N為%s的中點），∠ACB=90°。已知%s=%s=%s，%s=%s，求%s的長度。" % (
        tri("BCD"), sg("BD"), sg("CD"), sg("CD"), sg("AC"), sg("AD"), L(m), sg("BD"), L(w + m), sg("BC")))
    return stem, [nm(bc, "BC的長度")], d, ["AB=BD-AD=%d-%d=%d。" % (w + m, m, w), "直角△ABC：BC=√(%d²-%d²)=%d。" % (w, m, bc)]


def op20(r):
    while True:
        b1, b2 = r.randint(6, 14), r.randint(6, 14)
        lo, hi = -(-15 * b1 * b2 // 100), 45 * b1 * b2 // 100
        if hi >= lo: break
    s = r.randint(lo, hi)
    al = math.degrees(math.asin(2.0 * s / (b1 * b2)))
    A, B, Cc = (0.0, 0.0), (float(b1), 0.0), (b2 * C_(al), b2 * S(al))
    D = lerp(B, Cc, b1 / (b1 + b2)); E, Fp = foot(D, A, B), foot(D, A, Cc)
    d = Dia({"A": A, "B": B, "C": Cc, "D": D, "E": E, "F": Fp}, r.random() < .5)
    d.seg("A", "B").seg("B", "C").seg("C", "A").seg("A", "D").seg("D", "E").seg("D", "F")
    d.tick("D", "E", 1).tick("D", "F", 1).right("E", "D", "A").right("F", "D", "A").arc("A", "B", "D", 1).arc("A", "D", "C", 1)
    h = F(2 * s, b1 + b2)
    stem = ("如圖，%s中，%s平分%s交%s於D，DE⊥%s於E，DF⊥%s於F。已知%s=%s，%s=%s，%s的面積為%s，求%s的長度。" % (
        tri("ABC"), sg("AD"), ang("BAC"), sg("BC"), sg("AB"), sg("AC"), sg("AB"), L(b1), sg("AC"), L(b2), tri("ABC"), L(s), sg("DE")))
    return stem, [nm(h, "DE的長度")], d, ["DE=DF=h。", "△ABC面積=△ABD+△ACD=(AB+AC)×h÷2。", "h=2×%d÷(%d+%d)=%s。" % (s, b1, b2, astr(h))]


def op21(r):
    x = r.randint(6, 29); t = 90 - 3 * x
    A, B, Cc, D = (0.0, 0.0), (1.0, 0.0), (0.0, math.tan(rd(2 * x))), (0.0, math.tan(rd(x)))
    M = lerp(B, Cc, .5)
    O = isect(B, sub(D, B), M, (-(Cc[1] - B[1]), Cc[0] - B[0]))
    d = Dia({"A": A, "B": B, "C": Cc, "D": D, "M": M, "O": O}, r.random() < .5)
    d.seg("A", "B").seg("B", "C").seg("C", "A").seg("B", "D").seg("M", "O", True, "#8e44ad").seg("O", "C")
    d.tick("B", "M", 1).tick("M", "C", 1).tick("O", "B", 2).tick("O", "C", 2).right("A", "B", "C").right("M", "O", "C")
    d.arc("B", "A", "D", 1).arc("B", "D", "C", 1).txt("C", "D", "O", "%d°" % t)
    stem = ("如圖，%s中，∠A=90°，直線OM為%s的中垂線（M為%s的中點），%s平分%s，D在%s上，且%s與直線OM交於O。已知%s=%s，求%s的度數。" % (
        tri("ABC"), sg("BC"), sg("BC"), sg("BD"), ang("ABC"), sg("AC"), sg("BD"), ang("DCO"), dg(t), ang("COD")))
    return stem, [nm(2 * x, "∠COD的度數")], d, ["設∠ABD=∠DBC=x，OB=OC得∠OCB=x。", "∠ACB=90°-2x，∠DCO=90°-3x=%d°，x=%d°。" % (t, x), "∠COD=∠OBC+∠OCB=2x=%d°。" % (2 * x)]


def op22(r):
    al, ep = r.randint(40, 110), r.randint(40, 110)
    c1, c2 = r.uniform(3, 4.5), r.uniform(3, 4.5)
    A = (c1 / 2, c1 / 2 / math.tan(rd(al / 2))); E = (c1 + c2 / 2, c2 / 2 / math.tan(rd(ep / 2)))
    d = Dia({"A": A, "B": (0, 0), "C": (c1, 0), "D": (c1 + c2, 0), "E": E}, r.random() < .5)
    d.seg("B", "D").seg("A", "B").seg("A", "C").seg("E", "C").seg("E", "D")
    d.tick("A", "B", 1).tick("A", "C", 1).tick("E", "C", 2).tick("E", "D", 2).arc("C", "A", "E", 1).txt("C", "A", "E", "?")
    s = al + ep
    stem = ("如圖，B、C、D在同一直線上，%s=%s，%s=%s。已知%s+%s=%s，求%s的度數。" % (
        sg("AB"), sg("AC"), sg("EC"), sg("ED"), ang("BAC"), ang("CED"), dg(s), ang("ACE")))
    return stem, [nm(F(s, 2), "∠ACE的度數")], d, ["∠ACB=(180°-∠A)/2，∠ECD=(180°-∠E)/2。", "∠ACE=180°-∠ACB-∠ECD=(∠A+∠E)/2=%s°。" % astr(F(s, 2))]


def op23(r):
    va = r.random() < .5
    A, B, Cc = tri_angles(36, 72, 72)
    D = lerp(A, B, norm(sub(B, Cc)) / norm(sub(A, B)))
    d = Dia({"A": A, "B": B, "C": Cc, "D": D}, r.random() < .5)
    d.seg("A", "B").seg("B", "C").seg("C", "A").seg("C", "D")
    d.tick("A", "D", 1).tick("C", "D", 1).tick("B", "C", 1).arc("C", "A", "D", 1).arc("C", "D", "B", 1)
    if va:
        o, (_, lt) = opts(r, "∠CDB是△ACD的外角，∠CDB=2∠A；BC=CD得∠B=∠CDB=2∠A，又∠ACB=2∠ACD=2∠A，故∠B=∠ACB，AB=AC。",
                          ["因為AD=CD，所以AB=AC。", "因為CD平分∠ACB，所以∠B=∠ACB。"])
        q, ans, qs = "△ABC是否為等腰三角形", True, "(1) %s是否為等腰三角形？" % tri("ABC")
    else:
        o, (_, lt) = opts(r, "∠B=∠CDB=72°，∠DCB=36°，BD是36°所對的邊，所以BD≠BC。",
                          ["因為BC=CD，所以BD=BC。", "因為AD=CD，所以BD=BC。"])
        q, ans, qs = "BD是否等於BC", False, "(1) %s是否等於%s？" % (sg("BD"), sg("BC"))
    stem = ("如圖，%s中，D在%s上，%s平分%s，且%s=%s=%s。\n%s\n(2) 選出正確的理由：\n%s" % (
        tri("ABC"), sg("AB"), sg("CD"), ang("ACB"), sg("AD"), sg("CD"), sg("BC"), qs, o))
    return stem, [yn(ans, q), ab(lt, "理由")], d, ["設∠A=α，則∠ACD=∠DCB=α，∠CDB=2α，∠B=2α，∠ACB=2α，α=36°。"]


def op24(r):
    flip = r.random() < .5
    for _ in range(400):
        poly = [(math.cos(rd(90 + 72 * i)) * rr, math.sin(rd(90 + 72 * i)) * rr) for i, rr in enumerate([r.uniform(5.2, 6) for _ in range(5)])]
        O = (r.uniform(-.5, .5), r.uniform(-.5, .5)); be = r.uniform(0, 360); hf = r.uniform(22, 48)
        ub = (C_(be), S(be))
        P = add(O, mul((C_(be + r.uniform(15, 65)), S(be + r.uniform(0, 1))), 0))
        p1, p2 = r.uniform(15, 65), r.uniform(15, 65); r1, r2 = r.uniform(1.6, 3.2), r.uniform(1.6, 3.2)
        P = add(O, mul((C_(be + p1), S(be + p1)), r1)); Q = add(O, mul((C_(be - p2), S(be - p2)), r2))
        if abs(r1 - r2) < .6 or not (inside_convex(poly, P, .5) and inside_convex(poly, Q, .5)): continue
        Mp = lerp(P, Q, .5); pq = sub(Q, P)
        X = isect(P, pq, O, ub); Y = isect(Mp, (-pq[1], pq[0]), O, ub)
        if not (inside_convex(poly, X, .4) and inside_convex(poly, Y, .4)): continue
        if abs(norm(sub(X, P)) - norm(sub(X, Q))) < .4 or norm(sub(X, Y)) < .8: continue
        break
    pts = {"O": O, "P": P, "Q": Q, "X": X, "Y": Y, "_M": Mp}
    for i, v in enumerate(poly): pts["_V%d" % i] = v
    for nme, dr in (("a", (C_(be + hf), S(be + hf))), ("b", (-C_(be + hf), -S(be + hf))), ("c", (C_(be - hf), S(be - hf))), ("e", (-C_(be - hf), -S(be - hf))),
                    ("f", ub), ("g", (-ub[0], -ub[1])), ("h", unit((-pq[1], pq[0]))), ("i", unit((pq[1], -pq[0])))):
        pts["_E" + nme] = ray_hit(poly, O if nme in "abcefg" else Mp, dr)
    d = Dia(pts, flip)
    for i in range(5): d.seg("_V%d" % i, "_V%d" % ((i + 1) % 5), False, "#7f8c8d")
    d.seg("_Ea", "_Eb", False, "#b9770e").seg("_Ec", "_Ee", False, "#b9770e").seg("_Ef", "_Eg", True, "#1e8449").seg("_Eh", "_Ei", True, "#8e44ad").seg("P", "Q")
    d.tick("P", "_M", 1).tick("_M", "Q", 1).right("_M", "Q", "_Eh")
    first_x = r.random() < .5
    okX = ("在角平分線上，到兩條步道等距；但X只是線段PQ上的點，XP≠XQ，所以不符合。",
           ["X在線段PQ上，所以XP=XQ，兩個條件都符合。", "X在角平分線上，所以一定同時到P、Q等距。"])
    okY = ("Y在角平分線上，到兩條步道等距；Y又在PQ的中垂線上，YP=YQ，兩個條件都符合。",
           ["Y只在PQ的中垂線上，不一定到兩條步道等距，所以不符合。", "Y不是PQ的中點，所以不符合。"])
    cand = [("X", "甲：作兩步道所夾角（含P、Q的一側）的角平分線，與線段PQ的交點X", False, okX),
            ("Y", "乙：作兩步道所夾角（含P、Q的一側）的角平分線，與PQ中垂線的交點Y", True, okY)]
    if not first_x: cand.reverse()
    parts, lines = [], []
    for i, (nme, desc, valid, (ct, wr)) in enumerate(cand):
        o, (_, lt) = opts(r, ct, wr)
        lines.append("(%d) %s。此處是否到兩條步道及P、Q四者都等距？\n(%d) 選出理由：\n%s" % (2 * i + 1, desc, 2 * i + 2, o))
        parts += [yn(valid, "%s是否符合" % nme), ab(lt, "%s的理由" % nme)]
    stem = "如圖，五邊形公園內有兩條相交於O的步道（金色實線），P、Q為兩處設施。要找一處到兩條步道等距、且到P、Q等距的位置。\n" + "\n".join(lines)
    return stem, parts, d, ["到兩路等距⇔在角平分線上；到P、Q等距⇔在PQ的中垂線上。", "X在線段PQ上但不是PQ中點(OP≠OQ)，Y為角平分線與中垂線交點。"]


_OPF = {"junior_kx_2down_34_src%02d" % (i + 1): f for i, f in enumerate(
    [op01, op02, op03, op04, op05, op06, op07, op08, op09, op10, op11, op12, op13, op14, op15, op16, op17, op18, op19, op20, op21, op22, op23, op24])}


# ---------------------------------------------------------------- runtime
def _rng(op, seed):
    return random.Random(int(hashlib.sha256(("%s|%s|%s" % (_RAW_DOMAIN_KEY, op, seed)).encode()).hexdigest()[:16], 16))


def _spec(op):
    if op not in _BY_OP:
        raise ValueError("unknown operation: %r" % (op,))
    return _BY_OP[op]


def _payload(op, seed):
    order, skill, stage, tail, modes = _spec(op)
    anchor = PFX + tail
    stem, parts, dia, sol = _OPF[op](_rng(op, seed))
    assert len(parts) == len(modes) and all(MODE[m] == p[0] for m, p in zip(modes, parts)), op
    ans, specs = {}, []
    for i, (mode, val, label) in enumerate(parts, 1):
        key = "part_%d" % i
        ans[key] = astr(val) if mode == "number" else val
        sp = {"key": key, "label": label}
        if mode == "number":
            sp.update(checker="rational_checker", checker_key="rational_checker", equivalence_type="numeric_equivalence", mode="number")
        elif mode == "expression":
            sp.update(checker="expression_checker", checker_key="expression_checker", equivalence_type="algebraic_equivalence", mode=mode)
        else:
            sp.update(checker="text_short_checker", checker_key="text_short_checker", equivalence_type="normalized_string", mode=mode,
                      input_type="select", choices=["是", "否"] if mode == "yes_no" else ["A", "B", "C"])
        specs.append(sp)
    meta = dia.meta()
    return {
        "question_text": stem, "question": stem, "correct_answer": dict(ans), "answer": ans,
        "answer_type": "multi_part", "presentation_mode": "multiple_inputs",
        "component_id": anchor, "problem_type_id": op, "source_kind": stage, "skill_id": skill,
        "stage": stage, "tier": TIER[stage], "assessment_position": order - 18 if order >= 19 else None,
        "variation_available": True, "handwriting_allowed": True,
        "answer_contract": {"answer_type": "multi_part", "checker": "multi_part_answer_checker", "parts": specs},
        "reference_solution": sol, "svg": dia.svg(),
        "geometry_marks": meta, "marks": {k: 1 for k in ans}, "seed": seed, "order": order,
    }


def generate(order, seed):
    if not isinstance(order, int) or not 1 <= order <= 24:
        raise ValueError("order must be 1..24")
    return _payload(_RAW_OPERATIONS[order - 1], seed)


def build(*, seed, domain_operation, constraints=None):
    spec = _spec(domain_operation)
    p = _payload(domain_operation, seed)
    return {"domain_operation": domain_operation, "answer": p["answer"],
            "givens": {"seed": seed, "source_anchor_id": PFX + spec[3]}}


def validate(envelope):
    try:
        op, g = envelope["domain_operation"], envelope["givens"]
        ok = build(seed=g["seed"], domain_operation=op) == envelope and set(g) == {"seed", "source_anchor_id"}
    except Exception:
        return False
    return ok


def adapt(matrix, *, domain_operation, **_):
    seed = matrix.get("seed", 0) if isinstance(matrix, dict) else (matrix if isinstance(matrix, int) else 0)
    return generate(_spec(domain_operation)[0], seed)


def _norm(s): return "".join(str(s).split()).upper()


def check_part(spec, resp):
    if spec["mode"] == "number":
        try:
            return F(str(resp).strip().replace("°", "").replace(" ", ""))
        except (ValueError, ZeroDivisionError):
            return None
    return _norm(resp)


def check(payload, responses):
    out = {}
    for sp in payload["answer_contract"]["parts"]:
        k = sp["key"]; want = payload["answer"][k]; got = responses.get(k)
        if got is None:
            out[k] = False
        elif sp["mode"] == "number":
            out[k] = check_part(sp, got) is not None and check_part(sp, got) == check_part(sp, want)
        else:
            out[k] = check_part(sp, got) == check_part(sp, want)
    return out


import json as _host_json
import base64
import random
import re as _host_re
_raw_generate=generate
SCOPE=('junior_high', '數學2下', '3 三角形的基本性質', '3-4 中垂線與角平分線的性質')
DOMAIN_KEY='junior_high.kangxuan_2down_34_bisectors_isosceles'
FORMAL={r["operation"]:r for r in ({'order': 1, 'operation': 'junior_kx_2down_34_src01', 'skill_id': 'jh_數學2下_PerpendicularBisectorProperty', 'source_anchor_id': 'junior_high_math_jh_2_down_3-4_in_class_practice_001_001', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 2, 'operation': 'junior_kx_2down_34_src02', 'skill_id': 'jh_數學2下_PerpendicularBisectorConverseProperty', 'source_anchor_id': 'junior_high_math_jh_2_down_3-4_example_001_002', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 3, 'operation': 'junior_kx_2down_34_src03', 'skill_id': 'jh_數學2下_PerpendicularBisectorConverseProperty', 'source_anchor_id': 'junior_high_math_jh_2_down_3-4_in_class_practice_002_003', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 4, 'operation': 'junior_kx_2down_34_src04', 'skill_id': 'jh_數學2下_AngleBisectorProperty', 'source_anchor_id': 'junior_high_math_jh_2_down_3-4_in_class_practice_003_004', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 5, 'operation': 'junior_kx_2down_34_src05', 'skill_id': 'jh_數學2下_AngleBisectorConverseProperty', 'source_anchor_id': 'junior_high_math_jh_2_down_3-4_example_002_005', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 6, 'operation': 'junior_kx_2down_34_src06', 'skill_id': 'jh_數學2下_AngleBisectorConverseProperty', 'source_anchor_id': 'junior_high_math_jh_2_down_3-4_in_class_practice_004_006', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 7, 'operation': 'junior_kx_2down_34_src07', 'skill_id': 'jh_數學2下_ComprehensiveApplications', 'source_anchor_id': 'junior_high_math_jh_2_down_3-4_example_003_007', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 8, 'operation': 'junior_kx_2down_34_src08', 'skill_id': 'jh_數學2下_ComprehensiveApplications', 'source_anchor_id': 'junior_high_math_jh_2_down_3-4_in_class_practice_005_008', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 9, 'operation': 'junior_kx_2down_34_src09', 'skill_id': 'jh_數學2下_IsoscelesTriangleProperty', 'source_anchor_id': 'junior_high_math_jh_2_down_3-4_example_004_009', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 10, 'operation': 'junior_kx_2down_34_src10', 'skill_id': 'jh_數學2下_IsoscelesTriangleProperty', 'source_anchor_id': 'junior_high_math_jh_2_down_3-4_in_class_practice_006_010', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 11, 'operation': 'junior_kx_2down_34_src11', 'skill_id': 'jh_數學2下_IsoscelesTriangleConverseProperty', 'source_anchor_id': 'junior_high_math_jh_2_down_3-4_example_005_011', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 12, 'operation': 'junior_kx_2down_34_src12', 'skill_id': 'jh_數學2下_IsoscelesTriangleConverseProperty', 'source_anchor_id': 'junior_high_math_jh_2_down_3-4_in_class_practice_007_012', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C',)}, {'order': 13, 'operation': 'junior_kx_2down_34_src13', 'skill_id': 'jh_數學2下_ApplicationOfIsoscelesTriangleConverseProperty', 'source_anchor_id': 'junior_high_math_jh_2_down_3-4_example_006_013', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 14, 'operation': 'junior_kx_2down_34_src14', 'skill_id': 'jh_數學2下_ApplicationOfIsoscelesTriangleConverseProperty', 'source_anchor_id': 'junior_high_math_jh_2_down_3-4_in_class_practice_008_014', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 15, 'operation': 'junior_kx_2down_34_src15', 'skill_id': 'jh_數學2下_IsoscelesTriangleProperty', 'source_anchor_id': 'junior_high_math_jh_2_down_3-4_in_class_practice_009_015', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 16, 'operation': 'junior_kx_2down_34_src16', 'skill_id': 'jh_數學2下_AngleBisectorConverseProperty', 'source_anchor_id': 'junior_high_math_jh_2_down_3-4_in_class_practice_010_016', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 17, 'operation': 'junior_kx_2down_34_src17', 'skill_id': 'jh_數學2下_AngleBisectorProperty', 'source_anchor_id': 'junior_high_math_jh_2_down_3-4_in_class_practice_011_017', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 18, 'operation': 'junior_kx_2down_34_src18', 'skill_id': 'jh_數學2下_IsoscelesTriangleProperty', 'source_anchor_id': 'junior_high_math_jh_2_down_3-4_in_class_practice_012_018', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 19, 'operation': 'junior_kx_2down_34_src19', 'skill_id': 'jh_數學2下_PerpendicularBisectorProperty', 'source_anchor_id': 'junior_high_math_jh_2_down_3-4_exercise_001_019', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 1, 'grading': 'objective', 'modes': ('number',)}, {'order': 20, 'operation': 'junior_kx_2down_34_src20', 'skill_id': 'jh_數學2下_AngleBisectorProperty', 'source_anchor_id': 'junior_high_math_jh_2_down_3-4_exercise_002_020', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 2, 'grading': 'objective', 'modes': ('number',)}, {'order': 21, 'operation': 'junior_kx_2down_34_src21', 'skill_id': 'jh_數學2下_ComprehensiveApplications', 'source_anchor_id': 'junior_high_math_jh_2_down_3-4_exercise_003_021', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 3, 'grading': 'objective', 'modes': ('number',)}, {'order': 22, 'operation': 'junior_kx_2down_34_src22', 'skill_id': 'jh_數學2下_IsoscelesTriangleProperty', 'source_anchor_id': 'junior_high_math_jh_2_down_3-4_exercise_004_022', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 4, 'grading': 'objective', 'modes': ('number',)}, {'order': 23, 'operation': 'junior_kx_2down_34_src23', 'skill_id': 'jh_數學2下_ApplicationOfIsoscelesTriangleConverseProperty', 'source_anchor_id': 'junior_high_math_jh_2_down_3-4_exercise_005_023', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 5, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 24, 'operation': 'junior_kx_2down_34_src24', 'skill_id': 'jh_數學2下_ComprehensiveApplications', 'source_anchor_id': 'junior_high_math_jh_2_down_3-4_exercise_006_024', 'source_kind': 'challenge', 'stage': 'assessment', 'assessment_position': 6, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'yes_no', 'A_B_C')})}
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
    diagram=payload.pop("diagram_svg",None) or payload.pop("svg",None);visual={"svg":diagram,"alt":"幾何題目附圖"} if diagram else payload.pop("visual",None);payload.pop("image",None);payload.pop("svg",None);payload.pop("givens",None);payload.pop("variant",None);payload.pop("seed",None);payload.pop("order",None);payload.pop("visual",None);payload.pop("geometry_marks",None);payload.pop("marks",None)
    if visual:
        from core.junior_generated_visual import data_url
        svg=visual.get("svg")
        if not svg:
            uri=visual.get("data_url",visual.get("image_url",""))
            if not uri.startswith("data:image/svg+xml;base64,"):raise ValueError("unexpected_generated_visual")
            svg=base64.b64decode(uri.split(",",1)[1],validate=True).decode("utf8")
        payload["image_base64"]=data_url([{"svg":svg}]);payload["visual_spec"]={"kind":"image","placement":"stem","handwriting_allowed":True,"alt":visual.get("alt",visual.get("alt_text",""))}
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
