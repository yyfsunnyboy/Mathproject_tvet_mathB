# -*- coding: utf-8 -*-
"""Isolated candidate generator: junior high 數學3上 1-4 相似三角形的應用.

Standard library only.  Deterministic per (operation, seed).  Not release approval.

build(seed=..., domain_operation=...) returns the full payload (a superset of
dict(domain_operation, answer, givens={seed, source_anchor_id})).
validate(envelope) returns True only if the envelope equals the rebuilt one.
"""
import base64
import html
import math
import random
from decimal import Decimal
from fractions import Fraction
from math import gcd, isqrt

_RAW_DOMAIN_KEY = "junior_kangxuan_3up_14_similarity_applications"

_SM = "jh_數學3上_SimpleMeasurement"
_AS = "jh_數學3上_AreaAndSideLengthOfSimilarTriangles"
_SR = "jh_數學3上_SimilarRightTriangles"
_PFX = "junior_high_math_jh_3_up_1-4_"

# order: (skill, anchor suffix, contract source_kind, stage, assessment_position, modes)
# modes: n number, y yes_no, c A_B_C, e expression
_SPEC = {
    1: (_SM, "example_001_001", "textbook_example", "basic", None, "n"),
    2: (_SM, "in_class_practice_001_002", "in_class_practice", "advanced", None, "n"),
    3: (_SM, "example_002_003", "textbook_example", "basic", None, "n"),
    4: (_SM, "in_class_practice_002_004", "in_class_practice", "advanced", None, "n"),
    5: (_AS, "example_003_005", "textbook_example", "basic", None, "cc"),
    6: (_AS, "in_class_practice_003_006", "in_class_practice", "advanced", None, "n"),
    7: (_AS, "example_004_007", "textbook_example", "basic", None, "n"),
    8: (_AS, "in_class_practice_004_008", "in_class_practice", "advanced", None, "ycnn"),
    9: (_AS, "in_class_practice_005_009", "in_class_practice", "advanced", None, "nn"),
    10: (_SR, "example_005_010", "textbook_example", "basic", None, "ncncnc"),
    11: (_SR, "in_class_practice_006_011", "in_class_practice", "advanced", None, "ncncnc"),
    12: (_SR, "example_006_012", "textbook_example", "basic", None, "n"),
    13: (_SR, "in_class_practice_007_013", "in_class_practice", "advanced", None, "n"),
    14: (_SR, "example_007_014", "textbook_example", "basic", None, "ne"),
    15: (_SR, "in_class_practice_008_015", "in_class_practice", "advanced", None, "en"),
    16: (_SR, "example_008_016", "textbook_example", "basic", None, "n"),
    17: (_SR, "in_class_practice_009_017", "in_class_practice", "advanced", None, "n"),
    18: (_AS, "in_class_practice_010_018", "concept_check", "basic", None, "y"),
    19: (_AS, "in_class_practice_011_019", "concept_check", "basic", None, "y"),
    20: (_SR, "in_class_practice_012_020", "concept_check", "basic", None, "y"),
    21: (_SR, "in_class_practice_013_021", "concept_check", "basic", None, "y"),
    22: (_SM, "exercise_001_022", "section_assessment", "assessment", 1, "n"),
    23: (_AS, "exercise_002_023", "section_assessment", "assessment", 2, "nn"),
    24: (_AS, "exercise_003_024", "section_assessment", "assessment", 3, "ne"),
    25: (_SR, "exercise_004_025", "section_assessment", "assessment", 4, "e"),
    26: (_AS, "exercise_005_026", "challenge", "assessment", 5, "ycnn"),
}
_VISUAL = set(range(3, 18)) | {20, 22, 23, 24, 25, 26}
_RAW_OPERATIONS = tuple("junior_kx_3up_14_src%02d" % n for n in range(1, 27))
_OP_TO_ORDER = {op: i + 1 for i, op in enumerate(_RAW_OPERATIONS)}

_TRIG = {  # standard 4-decimal table (sin, cos, tan)
    5: ("0.0872", "0.9962", "0.0875"),
    6: ("0.1045", "0.9945", "0.1051"),
    7: ("0.1219", "0.9925", "0.1228"),
    8: ("0.1392", "0.9903", "0.1405"),
    10: ("0.1736", "0.9848", "0.1763"),
    12: ("0.2079", "0.9781", "0.2126"),
    15: ("0.2588", "0.9659", "0.2679"),
}


# ----------------------------------------------------------------- helpers
def _M(s):
    return "\\(" + s + "\\)"


def _frac(a, b):
    return "\\frac{" + str(a) + "}{" + str(b) + "}"


def _fnum(x):
    x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    d = x.denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    if d == 1:
        return format(Decimal(x.numerator) / Decimal(x.denominator), "f")
    return "%d/%d" % (x.numerator, x.denominator)


def _term(x, places=2):
    return (Fraction(x) * 10 ** places).denominator == 1


def _round_half_up(x, places=0):
    s = Fraction(x) * 10 ** places
    n = (2 * s.numerator + s.denominator) // (2 * s.denominator)
    return Fraction(n, 10 ** places)


def _ps(d):
    out = {}
    for k, v in d.items():
        if isinstance(v, (Fraction, int)):
            out[k] = _fnum(v)
        else:
            out[k] = str(v)
    return out


def _letters(r, items):
    order = list(items)
    r.shuffle(order)
    mapping = {}
    lines = []
    for i, (key, text) in enumerate(order):
        L = "ABC"[i]
        mapping[key] = L
        lines.append("(%s) %s" % (L, text))
    return mapping, "\n".join(lines)


def _unit(dx, dy):
    n = math.hypot(dx, dy) or 1.0
    return dx / n, dy / n


def _fl(p):
    return [float(p[0]), float(p[1])]


class _Svg(object):
    def __init__(self, pts, w=380, h=280, margin=48):
        xs = [float(p[0]) for p in pts]
        ys = [float(p[1]) for p in pts]
        minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
        bw = max(maxx - minx, 1e-9)
        bh = max(maxy - miny, 1e-9)
        s = min((w - 2 * margin) / bw, (h - 2 * margin) / bh)
        self.s = s
        self.ox = (w - bw * s) / 2.0 - minx * s
        self.oy = (h - bh * s) / 2.0 - miny * s
        self.w, self.h = w, h
        self.parts = []
        self.center = (sum(xs) / len(xs), sum(ys) / len(ys))

    def px(self, p):
        return (self.ox + float(p[0]) * self.s, self.h - (self.oy + float(p[1]) * self.s))

    def ptext(self, x, y, t, size=15, color="#111", weight="normal"):
        self.parts.append(
            '<text x="%.1f" y="%.1f" font-size="%d" font-family="Arial, \'Noto Sans TC\', sans-serif" '
            'text-anchor="middle" fill="%s" stroke="#fff" stroke-width="3" paint-order="stroke" '
            'font-weight="%s">%s</text>' % (x, y, size, color, weight, html.escape(str(t))))

    def text(self, p, t, dx=0, dy=0, size=15, color="#111"):
        x, y = self.px(p)
        self.ptext(x + dx, y + dy, t, size, color)

    def line(self, a, b, color="#222", width=2.2, dash=None):
        x1, y1 = self.px(a)
        x2, y2 = self.px(b)
        d = ' stroke-dasharray="%s"' % dash if dash else ""
        self.parts.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" '
                          'stroke-width="%s"%s stroke-linecap="round"/>' % (x1, y1, x2, y2, color, width, d))

    def poly(self, pts, fill="none", stroke="#222", width=2.2, dash=None):
        s = " ".join("%.1f,%.1f" % self.px(p) for p in pts)
        d = ' stroke-dasharray="%s"' % dash if dash else ""
        self.parts.append('<polygon points="%s" fill="%s" stroke="%s" stroke-width="%s"%s '
                          'stroke-linejoin="round"/>' % (s, fill, stroke, width, d))

    def dot(self, p, r=3.2):
        x, y = self.px(p)
        self.parts.append('<circle cx="%.1f" cy="%.1f" r="%s" fill="#111"/>' % (x, y, r))

    def vlabel(self, name, p, center=None, dist=16):
        cx, cy = self.px(center if center is not None else self.center)
        x, y = self.px(p)
        ux, uy = _unit(x - cx, y - cy)
        self.ptext(x + ux * dist, y + uy * dist + 5, name, 16, "#111", "bold")

    def slabel(self, a, b, t, dx=None, dy=None, center=None, dist=17, color="#0b4f8a"):
        mx, my = (float(a[0]) + float(b[0])) / 2.0, (float(a[1]) + float(b[1])) / 2.0
        x, y = self.px((mx, my))
        if dx is not None or dy is not None:
            self.ptext(x + (dx or 0), y + (dy or 0), t, 15, color)
            return
        cx, cy = self.px(center if center is not None else self.center)
        ux, uy = _unit(x - cx, y - cy)
        self.ptext(x + ux * dist, y + uy * dist + 5, t, 15, color)

    def rightangle(self, v, p1, p2, size=11):
        vx, vy = self.px(v)
        a = self.px(p1)
        b = self.px(p2)
        u1 = _unit(a[0] - vx, a[1] - vy)
        u2 = _unit(b[0] - vx, b[1] - vy)
        pts = [(vx + u1[0] * size, vy + u1[1] * size),
               (vx + (u1[0] + u2[0]) * size, vy + (u1[1] + u2[1]) * size),
               (vx + u2[0] * size, vy + u2[1] * size)]
        self.parts.append('<polyline points="%s" fill="none" stroke="#222" stroke-width="1.6"/>'
                          % " ".join("%.1f,%.1f" % q for q in pts))

    def arc(self, v, p1, p2, label=None, r=26):
        vx, vy = self.px(v)
        a = self.px(p1)
        b = self.px(p2)
        u1 = _unit(a[0] - vx, a[1] - vy)
        u2 = _unit(b[0] - vx, b[1] - vy)
        cross = u1[0] * u2[1] - u1[1] * u2[0]
        sweep = 1 if cross > 0 else 0
        self.parts.append('<path d="M %.1f %.1f A %d %d 0 0 %d %.1f %.1f" fill="none" stroke="#c0392b" '
                          'stroke-width="1.8"/>' % (vx + u1[0] * r, vy + u1[1] * r, r, r, sweep,
                                                    vx + u2[0] * r, vy + u2[1] * r))
        if label:
            bx, by = _unit(u1[0] + u2[0], u1[1] + u2[1])
            self.ptext(vx + bx * (r + 16), vy + by * (r + 16) + 5, label, 15, "#c0392b")

    def tick(self, a, b, size=7):
        x1, y1 = self.px(a)
        x2, y2 = self.px(b)
        mx, my = (x1 + x2) / 2.0, (y1 + y2) / 2.0
        ux, uy = _unit(x2 - x1, y2 - y1)
        nx, ny = -uy, ux
        self.parts.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#c0392b" stroke-width="2"/>'
                          % (mx - nx * size, my - ny * size, mx + nx * size, my + ny * size))

    def render(self, alt):
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
                'role="img" aria-label="%s"><rect width="100%%" height="100%%" fill="#ffffff"/>%s</svg>'
                % (self.w, self.h, self.w, self.h, html.escape(alt, quote=True), "".join(self.parts)))


def _label_all(sv, pts, center=None):
    for name, p in pts.items():
        sv.dot(p)
        sv.vlabel(name, p, center)


def _tri_layout(adj, opp, rot, flip):
    def tf(p):
        x, y = p
        if flip:
            x = -x
        for _ in range(rot):
            x, y = -y, x
        return (float(x), float(y))
    return tf((0, 0)), tf((adj, 0)), tf((0, opp))


def _res(stem, labels, answers, ref, params, sv=None, alt=None, pts=None):
    out = {"stem": stem, "labels": labels, "answers": answers, "ref": ref, "params": _ps(params)}
    if sv is not None:
        out["svg"] = sv.render(alt)
        out["alt"] = alt
        out["points"] = {k: _fl(v) for k, v in pts.items()}
    return out


# ------------------------------------------------------------ operations
def _op01(r, seed):
    who = r.choice(["小明", "小安", "小宇", "小琪"])
    pick = None
    for _ in range(400):
        h = r.choice([150, 155, 160, 165, 170, 175, 180])
        s = r.choice([60, 75, 80, 90, 100, 120, 125, 150])
        T = Fraction(r.randint(40, 200), 10)
        H = Fraction(h, s) * T
        if _term(H) and 4 <= H <= 40 and H != T:
            pick = (h, s, T, H)
            break
    if pick is None:
        pick = (160, 80, Fraction(6), Fraction(12))
    h, s, T, H = pick
    stem = ("%s身高 %d 公分，同一時間在陽光下的影長為 %d 公分；旁邊一棵樹的影長為 %s 公尺。"
            "陽光視為平行光線，人與樹都垂直於水平地面。\n求這棵樹的高度（公尺）。" % (who, h, s, _fnum(T)))
    ref = ["平行光線使人與樹各自和影子構成相似直角三角形。",
           "對應邊成比例：樹高 ÷ 樹影 = 人高 ÷ 人影，單位需先一致。",
           "樹高 = %d ÷ %d × %s = %s 公尺。" % (h, s, _fnum(T), _fnum(H))]
    return _res(stem, ["樹高（公尺）"], [H], ref, {"h": h, "s": s, "T": T})


def _op02(r, seed):
    obj = r.choice(["旗桿", "路燈", "電塔", "大樓"])
    pick = None
    for _ in range(600):
        h = r.choice([150, 155, 160, 165, 170])
        s = r.choice([60, 64, 72, 75, 80, 90, 100, 120])
        T = Fraction(r.randint(50, 500), 10)
        H = Fraction(h, s) * T
        if _term(H) and 6 <= H <= 90:
            pick = (h, s, T, H)
            break
    if pick is None:
        pick = (160, 80, Fraction(15), Fraction(30))
    h, s, T, H = pick
    stem = ("某時刻，一位身高 %d 公分的同學，其影子較短，只有 %d 公分；同一時刻、同一地點，%s的影長為 %s 公尺。"
            "假設光線平行且物體皆與地面垂直。\n求%s的高度（公尺）。" % (h, s, obj, _fnum(T), obj))
    ref = ["同學與%s分別和影子形成相似直角三角形。" % obj,
           "高度比等於影長比：%d : %d = 高度 : %s。" % (h, s, _fnum(T)),
           "高度 = %d ÷ %d × %s = %s 公尺。" % (h, s, _fnum(T), _fnum(H))]
    return _res(stem, ["%s高度（公尺）" % obj], [H], ref, {"h": h, "s": s, "T": T})


def _op03(r, seed):
    pick = None
    for _ in range(600):
        a = r.choice([2, 3, 4, 5, 6, 8, 10, 12])
        b = r.choice([2, 3, 4, 5, 6])
        d = r.randint(2, 9)
        W = Fraction(d * a, b)
        if a != b and _term(W) and 3 <= W <= 40:
            pick = (a, b, d, W)
            break
    if pick is None:
        pick = (6, 3, 4, Fraction(8))
    a, b, d, W = pick
    P, B, C, D, E = (0, W), (0, 0), (a, 0), (a + b, 0), (a + b, -d)
    pad = max(1.0, (a + b) * 0.2)
    xl, xr = -pad, a + b + pad
    sv = _Svg([P, B, C, D, E, (xl, W), (xr, W), (xl, -d), (xr, 0)])
    sv.poly([(xl, 0), (xr, 0), (xr, W), (xl, W)], fill="#d9eefb", stroke="none")
    sv.line((xl, 0), (xr, 0), "#2e7d32", 2.5)
    sv.line((xl, W), (xr, W), "#2e7d32", 2.5)
    sv.line(P, B, dash="6 4")
    sv.line(P, E)
    sv.line(D, E)
    sv.rightangle(B, C, P)
    sv.rightangle(D, C, E)
    sv.text((xr - pad * 0.1, W / 2), "河", dx=-4, size=16, color="#2a6f97")
    pts = {"P": P, "B": B, "C": C, "D": D, "E": E}
    _label_all(sv, pts)
    sv.slabel(B, C, "%d m" % a, dy=22)
    sv.slabel(C, D, "%d m" % b, dy=22)
    sv.slabel(D, E, "%d m" % d, dx=24, dy=5)
    sv.slabel(P, B, "?", dx=-14, dy=5)
    stem = ("小明站在河岸 B 點，正對岸邊的樹 P，PB 垂直於河岸。他沿河岸走 %d 公尺到 C 點，再沿同方向走 %d 公尺到 D 點，"
            "然後垂直河岸往遠離河的方向走到 E 點，使 P、C、E 三點在同一直線上，量得 DE = %d 公尺（如圖）。\n"
            "求河寬 PB（公尺）。" % (a, b, d))
    ref = ["∠PBC = ∠EDC = 90°，且 ∠PCB = ∠ECD（對頂角），所以 △PBC ∼ △EDC (AA)。",
           "PB : DE = BC : CD，PB = %d × %d ÷ %d = %s 公尺。" % (d, a, b, _fnum(W))]
    return _res(stem, ["河寬 PB（公尺）"], [W], ref, {"a": a, "b": b, "d": d}, sv, "河寬測量示意圖", pts)


def _op04(r, seed):
    pick = None
    for _ in range(800):
        e = r.choice([6, 7, 8, 9, 10, 12])
        p = r.choice([2, 3, 4, 5])
        u = r.choice([4, 5, 6, 8, 10, 12, 15])
        if p >= e - 1:
            continue
        v = Fraction(p * u, e - p)
        if _term(v) and 2 <= v <= 40:
            pick = (e, p, u, v)
            break
    if pick is None:
        pick = (9, 3, 6, Fraction(3))
    e, p, u, v = pick
    O, Ey, Q, Tp, F = (0, 0), (0, e), (u, 0), (u, p), (u + v, 0)
    sv = _Svg([O, Ey, Q, Tp, F, (-0.1 * (u + v), 0), (u + v * 1.1, -0.15 * e)])
    sv.poly([(u, -0.12 * e), (u + v, -0.12 * e), (u + v, 0), (u, 0)], fill="#d9eefb", stroke="none")
    sv.line((-0.1 * (u + v), 0), (u + v * 1.1, 0), "#2e7d32", 2.5)
    sv.line(O, Ey, width=3)
    sv.line(Q, Tp, width=3)
    sv.line(Ey, F, dash="6 4", color="#c0392b")
    sv.rightangle(O, Q, Ey)
    sv.rightangle(Q, O, Tp)
    pts = {"O": O, "E": Ey, "Q": Q, "T": Tp, "F": F}
    _label_all(sv, pts, center=(u / 2.0, e / 2.0))
    sv.slabel(O, Ey, "%s m" % _fnum(e), dx=-26, dy=5)
    sv.slabel(Q, Tp, "%s m" % _fnum(p), dx=-26, dy=5)
    sv.slabel(O, Q, "%s m" % _fnum(u), dy=24)
    sv.slabel(Q, F, "?", dy=24)
    stem = ("觀測者站在高臺 OE 上，眼睛 E 離地面 %s 公尺，臺底 O 距河岸邊 Q 點 %s 公尺（O、Q 與對岸地面 F 點在同一水平線上）。"
            "在 Q 點垂直立一根高 %s 公尺的標竿 QT，觀測者發現 E、T、F 三點在同一直線上（如圖）。\n"
            "求河寬 QF（公尺）。" % (_fnum(e), _fnum(u), _fnum(p)))
    ref = ["過 T 作水平線交 OE 於 G，則 △EGT ∼ △TQF。",
           "EG = %s - %s，GT = %s，所以 (e-p) : u = p : QF。" % (_fnum(e), _fnum(p), _fnum(u)),
           "QF = %s × %s ÷ (%s - %s) = %s 公尺。" % (_fnum(p), _fnum(u), _fnum(e), _fnum(p), _fnum(v))]
    return _res(stem, ["河寬 QF（公尺）"], [v], ref, {"e": e, "p": p, "u": u}, sv, "高臺視線測河寬示意圖", pts)


def _op05(r, seed):
    t1, t2 = r.choice([(("A", "B", "C"), ("D", "E", "F")), (("P", "Q", "R"), ("X", "Y", "Z")),
                       (("K", "L", "M"), ("U", "V", "W"))])
    i = r.randrange(3)
    X, Y, Z = t1[i], t1[(i + 1) % 3], t1[(i + 2) % 3]
    X2, Y2, Z2 = t2[i], t2[(i + 1) % 3], t2[(i + 2) % 3]
    c = r.choice([6, 7, 8, 9])
    p = r.choice([x for x in range(2, c - 1) if 2 * x != c])
    h = r.choice([5, 6, 7, 8])
    k = r.choice([Fraction(3, 2), Fraction(2), Fraction(3, 4)])
    shift = c + 2.5
    pts = {Y: (0, 0), Z: (c, 0), X: (p, h), "H": (p, 0),
           Y2: (shift, 0), Z2: (shift + k * c, 0), X2: (shift + k * p, k * h), "N": (shift + k * p, 0)}
    sv = _Svg(list(pts.values()))
    sv.poly([pts[X], pts[Y], pts[Z]])
    sv.poly([pts[X2], pts[Y2], pts[Z2]])
    sv.line(pts[X], pts["H"], "#c0392b", 2, "6 4")
    sv.line(pts[X2], pts["N"], "#c0392b", 2, "6 4")
    sv.rightangle(pts["H"], pts[Z], pts[X])
    sv.rightangle(pts["N"], pts[Z2], pts[X2])
    for name, q in pts.items():
        sv.dot(q)
        if name in ("H", "N"):
            sv.ptext(sv.px(q)[0], sv.px(q)[1] + 20, name, 16, "#111", "bold")
        else:
            sv.vlabel(name, q)
    m1, o1 = _letters(r, [("ok", _M("\\angle %s=\\angle %s" % (Y, Y2))),
                          ("w1", _M("\\angle %s=\\angle %s" % (Y, Z2))),
                          ("w2", _M("\\angle %s=\\angle %s" % (Z, Y2)))])
    m2, o2 = _letters(r, [("ok", "AA 相似性質（兩組對應角相等）"),
                          ("w1", "SAS 相似性質（兩邊成比例且夾角相等）"),
                          ("w2", "SSS 相似性質（三邊成比例）")])
    tri1 = _M("\\triangle %s" % "".join(t1))
    tri2 = _M("\\triangle %s" % "".join(t2))
    stem = ("已知 %s ∼ %s（頂點依序對應）。作 %s 垂直 %s 於 H，作 %s 垂直 %s 於 N（如圖）。"
            "要說明對應高的比等於對應邊的比，先證明 %s ∼ %s。\n"
            "(1) 除了 %s 外，還需要哪一組角相等？\n%s\n"
            "(2) 由已知的兩組對應角相等，可使用哪一個相似性質？\n%s" % (
                tri1, tri2, _M(X + "H"), _M(Y + Z), _M(X2 + "N"), _M(Y2 + Z2),
                _M("\\triangle %s%sH" % (X, Y)), _M("\\triangle %s%sN" % (X2, Y2)),
                _M("\\angle %sH%s=\\angle %sN%s=90^\\circ" % (X, Y, X2, Y2)),
                o1, o2))
    ref = ["因為 %s ∼ %s，所以 ∠%s = ∠%s。" % ("".join(t1), "".join(t2), Y, Y2),
           "又 ∠%sH%s = ∠%sN%s = 90°，所以 △%s%sH ∼ △%s%sN (AA)。" % (X, Y, X2, Y2, X, Y, X2, Y2),
           "因此 %sH : %sN = %s%s : %s%s，對應高的比等於對應邊的比。" % (X, X2, X, Y, X2, Y2)]
    return _res(stem, ["第(1)題：相等的角（A/B/C）", "第(2)題：相似性質（A/B/C）"], [m1["ok"], m2["ok"]], ref,
                {"tri1": "".join(t1), "tri2": "".join(t2), "apex": X}, sv, "兩個相似三角形與對應高示意圖", pts)


def _two_tris(h1, h2, b1, b2, lam, names1, names2, lab_alt1, lab_alt2, base1, base2, inner1=None, inner2=None):
    A, B, C = names1
    D, E, F = names2
    gap = 0.25 * (float(b1) + float(b2)) / 2.0 + 0.5
    pts = {B: (0, 0), C: (b1, 0), A: (lam * b1, h1), "H": (lam * b1, 0)}
    x0 = float(b1) + gap
    pts.update({E: (x0, 0), F: (x0 + b2, 0), D: (x0 + lam * b2, h2), "K": (x0 + lam * b2, 0)})
    sv = _Svg(list(pts.values()), margin=44)
    sv.poly([pts[A], pts[B], pts[C]])
    sv.poly([pts[D], pts[E], pts[F]])
    sv.line(pts[A], pts["H"], "#c0392b", 2, "6 4")
    sv.line(pts[D], pts["K"], "#c0392b", 2, "6 4")
    sv.rightangle(pts["H"], pts[C], pts[A], 9)
    sv.rightangle(pts["K"], pts[F], pts[D], 9)
    for name, q in pts.items():
        sv.dot(q)
        if name in ("H", "K"):
            x, y = sv.px(q)
            sv.ptext(x, y + 20, name, 16, "#111", "bold")
        else:
            sv.vlabel(name, q)
    sv.slabel(pts[A], pts["H"], lab_alt1, dx=-14 if lam > 0.5 else 14, dy=5)
    sv.slabel(pts[D], pts["K"], lab_alt2, dx=-14 if lam > 0.5 else 14, dy=5)
    x, y = sv.px(((pts[B][0] + pts[C][0]) / 2.0, 0))
    sv.ptext(x, y + 38, base1, 15, "#0b4f8a")
    x, y = sv.px(((pts[E][0] + pts[F][0]) / 2.0, 0))
    sv.ptext(x, y + 38, base2, 15, "#0b4f8a")
    if inner1:
        sv.text((pts[A][0], pts[A][1] * 0.35), inner1, size=14)
    if inner2:
        sv.text((pts[D][0], pts[D][1] * 0.35), inner2, size=14)
    return sv, pts


def _op06(r, seed):
    pick = None
    for _ in range(800):
        h1 = r.randint(2, 16)
        h2 = r.randint(2, 16)
        s = r.randint(3, 30)
        known = r.choice([1, 2])
        hk, hu = (h1, h2) if known == 1 else (h2, h1)
        x = Fraction(s * hu, hk)
        if h1 != h2 and _term(x) and x <= 60:
            pick = (h1, h2, s, known, x)
            break
    if pick is None:
        pick = (4, 6, 8, 1, Fraction(12))
    h1, h2, s, known, x = pick
    lam = r.choice([0.3, 0.35, 0.65, 0.7])
    b1, b2 = (s, x) if known == 1 else (x, s)
    base1 = "%s" % _fnum(s) if known == 1 else "?"
    base2 = "%s" % _fnum(s) if known == 2 else "?"
    sv, pts = _two_tris(h1, h2, float(b1), float(b2), lam, ("A", "B", "C"), ("D", "E", "F"),
                        _fnum(h1), _fnum(h2), "BC=" + base1, "EF=" + base2)
    ks, us = ("BC", "EF") if known == 1 else ("EF", "BC")
    stem = ("已知 %s ∼ %s（頂點依序對應）。AH 垂直 BC 於 H，DK 垂直 EF 於 K，AH = %d 公分，DK = %d 公分，%s = %s 公分（如圖）。\n"
            "求 %s 的長度（公分）。" % (_M("\\triangle ABC"), _M("\\triangle DEF"), h1, h2, ks, _fnum(s), us))
    ref = ["相似三角形對應高的比等於對應邊的比，AH 對應 DK，BC 對應 EF。",
           "BC : EF = AH : DK = %d : %d。" % (h1, h2),
           "%s = %s × %s ÷ %s = %s 公分。" % (us, _fnum(s), _fnum(h2 if known == 1 else h1),
                                           _fnum(h1 if known == 1 else h2), _fnum(x))]
    return _res(stem, ["%s 的長度（公分）" % us], [x], ref,
                {"h1": h1, "h2": h2, "s": s, "known": known}, sv, "兩相似三角形對應高與底邊示意圖", pts)


def _op07(r, seed):
    pick = None
    for _ in range(500):
        m = r.randint(1, 9)
        n = r.randint(1, 9)
        if m == n or gcd(m, n) != 1:
            continue
        g = r.randint(1, 3)
        known = r.choice([1, 2])
        t = r.randint(1, 8)
        mk, mu = (m, n) if known == 1 else (n, m)
        h1, h2 = m * g, n * g
        Sk = mk * mk * t
        Su = mu * mu * t
        if Su <= 600:
            pick = (h1, h2, known, Sk, Su)
            break
    if pick is None:
        pick = (4, 6, 1, 20 * 4 // 4 * 1, 45)
    h1, h2, known, Sk, Su = pick
    lam = r.choice([0.3, 0.4, 0.6, 0.7])
    sv, pts = _two_tris(h1, h2, 1.3 * h1, 1.3 * h2, lam, ("A", "B", "C"), ("D", "E", "F"),
                        str(h1), str(h2), "", "",
                        "S=%d" % Sk if known == 1 else "S=?", "S=%d" % Sk if known == 2 else "S=?")
    kn, un = ("ABC", "DEF") if known == 1 else ("DEF", "ABC")
    stem = ("已知 %s ∼ %s，AH、DK 分別是 BC、EF 邊上的高，AH = %d 公分，DK = %d 公分（如圖）。"
            "若 %s 的面積為 %d 平方公分，求 %s 的面積（平方公分）。" % (
                _M("\\triangle ABC"), _M("\\triangle DEF"), h1, h2, _M("\\triangle " + kn), Sk,
                _M("\\triangle " + un)))
    ref = ["相似三角形面積比等於對應高比的平方。",
           "面積比 = (%d : %d)^2 = %d : %d。" % (h1, h2, h1 * h1, h2 * h2),
           "所求面積 = %d 平方公分。" % Su]
    return _res(stem, ["%s 的面積（平方公分）" % un], [Su], ref,
                {"h1": h1, "h2": h2, "S": Sk, "known": known}, sv, "兩相似三角形對應高示意圖", pts)


def _mid_leg_figure(AC, BC, AB):
    A, B, Cc = (AC, 0), (0, BC), (0, 0)
    D = (Fraction(AC, 2), 0)
    t = Fraction(AC * AC, 2 * AB * AB)
    E = (AC - t * AC, t * BC)
    pts = {"A": A, "B": B, "C": Cc, "D": D, "E": E}
    sv = _Svg([A, B, Cc])
    sv.poly([A, B, Cc])
    sv.line(D, E, "#c0392b", 2.2)
    sv.rightangle(Cc, A, B)
    sv.rightangle(E, D, A, 9)
    sv.tick(A, D)
    sv.tick(D, Cc)
    _label_all(sv, pts)
    sv.slabel(A, Cc, str(AC), dy=36)
    sv.slabel(B, Cc, str(BC), dx=-24, dy=5)
    sv.slabel(A, B, str(AB), dx=22, dy=-8)
    return sv, pts


_T8 = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25)]


def _op08(r, seed):
    a, b, c = r.choice(_T8)
    k = r.choice([1, 2, 3])
    a, b, c = a * k, b * k, c * k
    AC, BC = (a, b) if r.random() < 0.5 else (b, a)
    true_stmt = (int(seed) % 2 == 0)
    order = "ABC" if true_stmt else "ACB"
    stmt = _M("\\triangle ADE \\sim \\triangle A%s%s" % (order[1], order[2]))
    m, opts = _letters(r, [("ok", "兩三角形有公共角 ∠A，且 ∠AED = ∠ACB = 90°（AA）"),
                           ("w1", "D 為 AC 中點，所以 AD = DC，兩三角形一定全等"),
                           ("w2", "DE 平行 BC，所以 ∠ADE = ∠ABC")])
    ratio = Fraction(AC * AC, 4 * c * c)
    sv, pts = _mid_leg_figure(AC, BC, c)
    stem = ("直角三角形 ABC 中，∠C = 90°，AC = %d，BC = %d，AB = %d。D 為 AC 的中點，過 D 作 DE 垂直 AB 於 E（如圖）。\n"
            "(1) 依頂點順序，敘述「%s」是否成立？\n"
            "(2) 選出能說明 △ADE 與 △ABC 相似的理由：\n%s\n"
            "(3)(4) 兩三角形各取自己的斜邊作對應邊。將 △ADE 的面積 : △ABC 的面積 化為最簡整數比，"
            "第(3)題填前項，第(4)題填後項。" % (AC, BC, c, stmt, opts))
    ref = ["∠A 共用、∠AED = ∠ACB = 90°，所以 △ADE ∼ △ABC，對應為 A→A、D→B、E→C。",
           "△ADE 的斜邊是 AD，對應 △ABC 的斜邊 AB；AD = %s。" % _fnum(Fraction(AC, 2)),
           "面積比 = AD^2 : AB^2 = %d : %d。" % (ratio.numerator, ratio.denominator)]
    return _res(stem, ["第(1)題：是否相似", "第(2)題：理由（A/B/C）", "第(3)題：面積比前項（△ADE）",
                       "第(4)題：面積比後項（△ABC）"],
                ["是" if true_stmt else "否", m["ok"], ratio.numerator, ratio.denominator], ref,
                {"AC": AC, "BC": BC, "AB": c, "order": order}, sv, "直角三角形中點與垂線示意圖", pts)


_T9 = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25)]


def _op09(r, seed):
    a, b, c = r.choice(_T9)
    k = r.choice([1, 2, 3])
    p, q, hyp = a * k, b * k, c * k
    if r.random() < 0.5:
        p, q = q, p
    A, B, Cc = (2 * p, 0), (0, 2 * q), (0, 0)
    D, E, F = (p, q), (0, q), (p, 0)
    sv = _Svg([A, B, Cc])
    sv.poly([A, B, Cc])
    sv.poly([D, E, F], fill="#fdebd0", stroke="#c0392b", width=2.2)
    sv.rightangle(D, E, F, 9)
    pts = {"A": A, "B": B, "C": Cc, "D": D, "E": E, "F": F}
    _label_all(sv, pts)
    sv.slabel(D, E, "DE=%d" % p, dy=-9)
    sv.slabel(D, F, "DF=%d" % q, dx=26, dy=5)
    per = 2 * (p + q + hyp)
    area = 2 * p * q
    stem = ("△ABC 三邊的中點分別為 D（AB）、E（BC）、F（CA），連接後得到 △DEF，且 △DEF 為直角三角形，∠EDF = 90°，"
            "DE = %d，DF = %d（如圖）。\n(1) 求 △ABC 的周長。\n(2) 求 △ABC 的面積。" % (p, q))
    ref = ["中點連線的長度是對應邊的一半，△DEF ∼ △ABC，相似比 1 : 2。",
           "EF = %d，△ABC 周長 = 2 × (%d + %d + %d) = %d。" % (hyp, p, q, hyp, per),
           "△DEF 面積 = %s，△ABC 面積 = 4 × %s = %d。" % (_fnum(Fraction(p * q, 2)), _fnum(Fraction(p * q, 2)), area)]
    return _res(stem, ["△ABC 的周長", "△ABC 的面積"], [per, area], ref, {"p": p, "q": q}, sv,
                "三邊中點三角形示意圖", pts)


_FUNC_WORD = {"sin": "對邊 ÷ 斜邊", "cos": "鄰邊 ÷ 斜邊", "tan": "對邊 ÷ 鄰邊"}


def _trig_core(r, seed, triples, names, right_idx, funcs):
    base = r.choice(triples)
    k = r.choice([1, 2])
    a, b, c = base[0] * k, base[1] * k, base[2] * k
    opp, adj = (a, b) if r.random() < 0.5 else (b, a)
    rv = names[right_idx]
    others = [n for i, n in enumerate(names) if i != right_idx]
    tv = r.choice(others)
    ov = others[0] if others[1] == tv else others[1]
    Rp, Tp, Op = _tri_layout(adj, opp, r.randrange(4), r.random() < 0.5)
    pts = {rv: Rp, tv: Tp, ov: Op}
    sv = _Svg(list(pts.values()))
    sv.poly([Rp, Tp, Op])
    sv.rightangle(Rp, Tp, Op)
    sv.arc(Tp, Rp, Op, "θ")
    _label_all(sv, pts)
    sv.slabel(Rp, Tp, str(adj))
    sv.slabel(Rp, Op, str(opp))
    sv.slabel(Tp, Op, str(c))
    ratio = {"sin": Fraction(opp, c), "cos": Fraction(adj, c), "tan": Fraction(opp, adj)}
    mp, opts = _letters(r, [("sin", _M("\\sin\\theta")), ("cos", _M("\\cos\\theta")), ("tan", _M("\\tan\\theta"))])
    lines = []
    labels = []
    answers = []
    for j, f in enumerate(funcs):
        lines.append("(%d) 求 θ 的%s，化為最簡分數。\n(%d) 上一題的比值是哪一個三角函數？" % (2 * j + 1, _FUNC_WORD[f], 2 * j + 2))
        labels += ["第(%d)題：θ 的%s" % (2 * j + 1, _FUNC_WORD[f]), "第(%d)題：函數代號（A/B/C）" % (2 * j + 2)]
        answers += [ratio[f], mp[f]]
    stem = ("在直角三角形 %s 中，∠%s = 90°，%s%s = %d，%s%s = %d，%s%s = %d。令 θ = ∠%s（如圖，所有邊長單位相同）。\n"
            "三角函數代號：\n%s\n%s\n比值皆為正數，請以最簡分數作答。" % (
                "".join(names), rv, ov, rv, opp, tv, rv, adj, tv, ov, c, tv, opts, "\n".join(lines)))
    ref = ["θ 的對邊是 %s%s = %d，鄰邊是 %s%s = %d，斜邊是 %s%s = %d。" % (ov, rv, opp, tv, rv, adj, tv, ov, c)]
    for f in funcs:
        ref.append("%s θ = %s = %s。" % (f, _FUNC_WORD[f], _fnum(ratio[f])))
    params = {"opp": opp, "adj": adj, "hyp": c, "theta_vertex": tv, "right_vertex": rv, "other_vertex": ov}
    return _res(stem, labels, answers, ref, params, sv, "直角三角形與銳角 θ 示意圖", pts)


def _op10(r, seed):
    return _trig_core(r, seed, [(3, 4, 5), (5, 12, 13), (8, 15, 17)], ("A", "B", "C"), 2, ["sin", "cos", "tan"])


def _op11(r, seed):
    return _trig_core(r, seed, [(7, 24, 25), (20, 21, 29), (9, 40, 41), (12, 35, 37)], ("P", "Q", "R"), 1,
                      ["tan", "cos", "sin"])


def _incline(L, ang, unknown):
    th = math.radians(ang)
    O = (0.0, 0.0)
    X = (L * math.cos(th), 0.0)
    Y = (L * math.cos(th), L * math.sin(th))
    pts = {"O": O, "X": X, "Y": Y}
    sv = _Svg([O, X, Y, (0, -0.15 * L), (0, 0.3 * L)])
    sv.poly([O, X, Y])
    sv.rightangle(X, O, Y, 9)
    sv.arc(O, X, Y, "%d°" % ang, r=34)
    _label_all(sv, pts, center=(L * 0.6, 0.05 * L))
    sv.slabel(O, Y, "%d m" % L, dy=-14)
    if unknown == "v":
        sv.slabel(X, Y, "?", dx=18, dy=5)
    else:
        sv.slabel(O, X, "?", dy=26)
    return sv, pts


def _op12(r, seed):
    ang = r.choice([5, 6, 7, 8, 10])
    L = r.randrange(120, 901, 10)
    sn, cs, tn = _TRIG[ang]
    ans = _round_half_up(L * Fraction(sn))
    sv, pts = _incline(L, ang, "v")
    stem = ("一條緩坡步道全長 %d 公尺，與水平面的夾角為 %d°（如圖）。已知 %s，%s，%s。\n"
            "求這條步道上升的垂直高度（公尺），四捨五入到整數位；請直接使用題目給的近似值計算。" % (
                L, ang, _M("\\sin %d^\\circ \\approx %s" % (ang, sn)), _M("\\cos %d^\\circ \\approx %s" % (ang, cs)),
                _M("\\tan %d^\\circ \\approx %s" % (ang, tn))))
    ref = ["垂直高度 = 斜邊 × sin %d° ≈ %d × %s = %s。" % (ang, L, sn, _fnum(L * Fraction(sn))),
           "四捨五入到整數：%s 公尺。" % _fnum(ans)]
    return _res(stem, ["垂直高度（公尺，整數）"], [ans], ref, {"L": L, "angle": ang, "sin": sn, "cos": cs, "tan": tn},
                sv, "斜坡步道示意圖", pts)


def _op13(r, seed):
    ang = r.choice([8, 10, 12, 15])
    L = r.randrange(60, 401, 10)
    sn, cs, tn = _TRIG[ang]
    ans = _round_half_up(L * Fraction(cs))
    sv, pts = _incline(L, ang, "h")
    stem = ("纜車軌道全長 %d 公尺，與水平面成 %d° 角（如圖）。已知 %s，%s，%s。\n"
            "求軌道在水平地面上的投影長度（公尺），四捨五入到整數位；請使用題目給的近似值。" % (
                L, ang, _M("\\sin %d^\\circ \\approx %s" % (ang, sn)), _M("\\cos %d^\\circ \\approx %s" % (ang, cs)),
                _M("\\tan %d^\\circ \\approx %s" % (ang, tn))))
    ref = ["水平投影 = 斜邊 × cos %d° ≈ %d × %s = %s。" % (ang, L, cs, _fnum(L * Fraction(cs))),
           "四捨五入到整數：%s 公尺。" % _fnum(ans)]
    return _res(stem, ["水平投影長度（公尺，整數）"], [ans], ref, {"L": L, "angle": ang, "sin": sn, "cos": cs, "tan": tn},
                sv, "軌道水平投影示意圖", pts)


def _op14(r, seed):
    a = r.randint(2, 15)
    given = r.choice(["AC", "BC"])
    other = "BC" if given == "AC" else "AC"
    A, B, Cc = (a, 0), (0, a), (0, 0)
    pts = {"A": A, "B": B, "C": Cc}
    sv = _Svg([A, B, Cc])
    sv.poly([A, B, Cc])
    sv.rightangle(Cc, A, B)
    sv.arc(A, Cc, B, "45°", r=30)
    sv.arc(B, Cc, A, "45°", r=30)
    _label_all(sv, pts)
    sv.slabel(A, Cc, str(a) if given == "AC" else "?")
    sv.slabel(B, Cc, str(a) if given == "BC" else "?")
    stem = ("直角三角形 ABC 中，∠C = 90°，∠A = 45°，%s = %d（如圖）。\n"
            "(1) 求另一股 %s 的長。\n(2) 求斜邊 AB 的精確長度，請用最簡根式表示，不要四捨五入。" % (given, a, other))
    expr = "%d*sqrt(2)" % a
    ref = ["∠A = 45°，所以 ∠B = 45°，三角形為等腰直角三角形，%s = %d。" % (other, a),
           "AB = %d × √2。" % a]
    return _res(stem, ["另一股 %s 的長" % other, "斜邊 AB（最簡根式）"], [a, expr], ref,
                {"a": a, "given": given}, sv, "45-45-90 直角三角形示意圖", pts)


def _op15(r, seed):
    s = r.randint(2, 12)
    A, B, Cc = (s, 0), (0, s * math.sqrt(3)), (0, 0)
    pts = {"A": A, "B": B, "C": Cc}
    sv = _Svg([A, B, Cc])
    sv.poly([A, B, Cc])
    sv.rightangle(Cc, A, B)
    sv.arc(A, Cc, B, "60°", r=30)
    sv.arc(B, Cc, A, "30°", r=30)
    _label_all(sv, pts)
    sv.slabel(A, Cc, str(s))
    sv.slabel(B, Cc, "?", dx=-18, dy=5)
    stem = ("直角三角形 ABC 中，∠C = 90°，∠A = 60°，∠B = 30°。較短的股 AC 與 60° 角相鄰，AC = %d（如圖）。\n"
            "(1) 求較長的股 BC 的精確長度，請用最簡根式表示。\n(2) 求斜邊 AB 的長。" % s)
    ref = ["30°-60°-90° 三角形三邊比為 1 : √3 : 2，AC 對 30° 角。",
           "BC = %d√3，AB = %d。" % (s, 2 * s)]
    return _res(stem, ["長股 BC（最簡根式）", "斜邊 AB"], ["%d*sqrt(3)" % s, 2 * s], ref, {"s": s}, sv,
                "30-60-90 直角三角形示意圖", pts)


def _op16(r, seed):
    H = r.randint(8, 60)
    n = isqrt(2 * H * H * 10000)
    up = (2 * n + 1) ** 2 <= 4 * 2 * H * H * 10000
    ans = Fraction(n + (1 if up else 0), 100)
    Pp, Bp, Tp = (-H, 0), (0, 0), (0, H)
    pts = {"P": Pp, "B": Bp, "T": Tp}
    sv = _Svg([Pp, Bp, Tp, (-H * 1.1, 0), (H * 0.3, 0)])
    sv.line((-H * 1.1, 0), (H * 0.3, 0), "#2e7d32", 2.5)
    sv.line(Bp, Tp, width=4)
    sv.line(Pp, Tp, color="#c0392b")
    sv.rightangle(Bp, Pp, Tp)
    sv.arc(Pp, Bp, Tp, "45°", r=36)
    _label_all(sv, pts, center=(-H * 0.4, H * 0.3))
    sv.slabel(Bp, Tp, "%d m" % H, dx=26, dy=5)
    sv.slabel(Pp, Tp, "?", dx=-16, dy=-6)
    stem = ("從地面 P 點看一棟大樓頂端 T，仰角為 45°。大樓底部 B 與 P 在同一水平地面，大樓高 BT = %d 公尺（如圖）。\n"
            "視線 PT 視為直線，求 PT 的長度（公尺），四捨五入到小數第 2 位。" % H)
    ref = ["仰角 45°，所以 △PBT 為等腰直角三角形，PB = BT = %d。" % H,
           "PT = %d√2 ≈ %s 公尺。" % (H, _fnum(ans))]
    return _res(stem, ["視線長 PT（公尺，小數第 2 位）"], [ans], ref, {"H": H}, sv, "仰角 45° 示意圖", pts)


def _op17(r, seed):
    h = Fraction(r.randint(12, 120), 10)
    ans = 2 * h
    hf = float(h)
    Pp, Qp, Rp = (0.0, 0.0), (hf * math.sqrt(3), 0.0), (hf * math.sqrt(3), hf)
    pts = {"P": Pp, "Q": Qp, "R": Rp}
    sv = _Svg([Pp, Qp, Rp])
    sv.poly([Pp, Qp, Rp])
    sv.rightangle(Qp, Pp, Rp)
    sv.arc(Pp, Qp, Rp, "30°", r=40)
    _label_all(sv, pts, center=(hf * 1.2, hf * 0.3))
    sv.slabel(Qp, Rp, "%s m" % _fnum(h), dx=30, dy=5)
    sv.slabel(Pp, Rp, "?", dx=-14, dy=-8)
    stem = ("一座手扶梯與水平面的夾角為 30°，從 P 到 R 的垂直上升高度 QR = %s 公尺（如圖）。\n"
            "求手扶梯的斜線長度 PR（公尺），可用整數、小數或分數作答。" % _fnum(h))
    ref = ["∠P = 30°、∠Q = 90°，所以 QR 是 30° 角的對邊，PR = 2 × QR。",
           "PR = 2 × %s = %s 公尺。" % (_fnum(h), _fnum(ans))]
    return _res(stem, ["斜線長度 PR（公尺）"], [ans], ref, {"h": h}, sv, "30° 手扶梯示意圖", pts)


def _op18(r, seed):
    while True:
        m, n = r.randint(1, 9), r.randint(1, 9)
        if m != n and gcd(m, n) == 1:
            break
    true_stmt = (int(seed) % 2 == 0)
    x, y = (m * m, n * n) if true_stmt else (m, n)
    t1, t2 = r.choice([("ABC", "DEF"), ("PQR", "XYZ"), ("KLM", "UVW")])
    stem = ("已知 %s ∼ %s，對應高的比為 %d : %d。\n敘述：「兩個三角形的面積比為 %d : %d。」\n這個敘述是否正確？" % (
        _M("\\triangle " + t1), _M("\\triangle " + t2), m, n, x, y))
    ref = ["相似三角形的面積比等於對應高比的平方。",
           "面積比應為 %d : %d。" % (m * m, n * n),
           "所以敘述%s。" % ("正確" if true_stmt else "不正確")]
    return _res(stem, ["敘述是否正確"], ["是" if true_stmt else "否"], ref, {"m": m, "n": n, "x": x, "y": y})


def _op19(r, seed):
    S = r.choice(range(24, 241, 24))
    true_stmt = (int(seed) % 2 == 0)
    claim = Fraction(S, 4) if true_stmt else r.choice([Fraction(S, 2), Fraction(S, 3), Fraction(S, 8)])
    t = r.choice(["ABC", "PQR", "XYZ"])
    mids = {"ABC": "DEF", "PQR": "STU", "XYZ": "UVW"}[t]
    stem = ("△%s 的面積為 %d 平方公分，%s 分別是三邊的中點，連接三個中點得到 △%s。\n"
            "敘述：「△%s 的面積是 %s 平方公分。」\n這個敘述是否正確？" % (
                t, S, "、".join(mids), mids, mids, _fnum(claim)))
    ref = ["三邊中點連成的三角形與原三角形相似，相似比 1 : 2，面積比 1 : 4。",
           "面積應為 %s 平方公分，所以敘述%s。" % (_fnum(Fraction(S, 4)), "正確" if true_stmt else "不正確")]
    return _res(stem, ["敘述是否正確"], ["是" if true_stmt else "否"], ref, {"S": S, "claim": claim})


def _op20(r, seed):
    names = r.choice([("A", "B", "C"), ("P", "Q", "R"), ("X", "Y", "Z")])
    base = r.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25)])
    k = r.choice([1, 2])
    a, b, c = base[0] * k, base[1] * k, base[2] * k
    opp, adj = (a, b) if r.random() < 0.5 else (b, a)
    rv = names[2]
    tv = r.choice([names[0], names[1]])
    ov = names[0] if tv == names[1] else names[1]
    Rp, Tp, Op = _tri_layout(adj, opp, r.randrange(4), r.random() < 0.5)
    pts = {rv: Rp, tv: Tp, ov: Op}
    sv = _Svg(list(pts.values()))
    sv.poly([Rp, Tp, Op])
    sv.rightangle(Rp, Tp, Op)
    sv.arc(Tp, Rp, Op, "θ")
    _label_all(sv, pts)
    sv.slabel(Rp, Tp, str(adj))
    sv.slabel(Rp, Op, str(opp))
    sv.slabel(Tp, Op, str(c))
    sides = {"opp": ov + rv, "adj": tv + rv, "hyp": tv + ov}
    true_stmt = (int(seed) % 2 == 0)
    if true_stmt:
        num, den = sides["opp"], sides["adj"]
    else:
        pairs = [(x, y) for x in sides.values() for y in sides.values() if x != y and (x, y) != (sides["opp"], sides["adj"])]
        num, den = r.choice(pairs)
    stem = ("如圖，直角三角形 %s 中，∠%s = 90°，圖中標示的 θ 為 ∠%s，三邊長已標在圖上。\n"
            "敘述：%s\n這個敘述是否正確？" % ("".join(names), rv, tv, _M("\\tan\\theta=" + _frac(num, den))))
    ref = ["θ = ∠%s，對邊是 %s，鄰邊是 %s，斜邊是 %s。" % (tv, sides["opp"], sides["adj"], sides["hyp"]),
           "tan θ = 對邊 ÷ 鄰邊 = %s ÷ %s，所以敘述%s。" % (sides["opp"], sides["adj"], "正確" if true_stmt else "不正確")]
    return _res(stem, ["敘述是否正確"], ["是" if true_stmt else "否"], ref,
                {"theta_vertex": tv, "right_vertex": rv, "num": num, "den": den}, sv, "直角三角形與銳角 θ 示意圖", pts)


def _op21(r, seed):
    names = r.choice([("A", "B", "C"), ("P", "Q", "R"), ("X", "Y", "Z")])
    angs = [30, 60, 90]
    r.shuffle(angs)
    val = {30: ("1", "1"), 60: ("sqrt(3)", "\\sqrt{3}"), 90: ("2", "2")}
    true_stmt = (int(seed) % 2 == 0)
    order = list(angs)
    if not true_stmt:
        while order == angs:
            order = list(angs)
            r.shuffle(order)
    sides = [names[1] + names[2], names[2] + names[0], names[0] + names[1]]
    claim_tex = ":".join(val[a][1] for a in order)
    stem = ("在 △%s 中，∠%s = %d°，∠%s = %d°，∠%s = %d°。\n敘述：%s\n這個敘述是否正確？" % (
        "".join(names), names[0], angs[0], names[1], angs[1], names[2], angs[2],
        _M(":".join(sides) + "=" + claim_tex)))
    ref = ["30°-60°-90° 三角形，30°、60°、90° 所對的邊長比為 1 : √3 : 2。",
           "依題目角度，正確的邊長比為 %s。" % ":".join(val[a][0] for a in angs)]
    return _res(stem, ["敘述是否正確"], ["是" if true_stmt else "否"], ref,
                {"A": angs[0], "B": angs[1], "C": angs[2], "c1": val[order[0]][0], "c2": val[order[1]][0],
                 "c3": val[order[2]][0]})


def _op22(r, seed):
    pick = None
    for _ in range(600):
        h1, h2 = r.randint(2, 12), r.randint(2, 12)
        d = r.randint(6, 40)
        be = Fraction(d * h1, h1 + h2)
        if h1 != h2 and _term(be):
            pick = (h1, h2, d, be)
            break
    if pick is None:
        pick = (3, 6, 18, Fraction(6))
    h1, h2, d, be = pick
    A, B, Cc, D, E = (0, h1), (0, 0), (d, 0), (d, -h2), (be, 0)
    pts = {"A": A, "B": B, "C": Cc, "D": D, "E": E}
    sv = _Svg([A, B, Cc, D])
    sv.line(B, Cc, width=3)
    sv.line(A, B)
    sv.line(Cc, D)
    sv.line(A, D, "#c0392b")
    sv.rightangle(B, Cc, A)
    sv.rightangle(Cc, B, D)
    _label_all(sv, pts, center=(d / 2.0, 0))
    sv.slabel(A, B, "%d m" % h1, dx=-30, dy=5)
    sv.slabel(Cc, D, "%d m" % h2, dx=30, dy=5)
    sv.slabel(B, Cc, "%d m" % d, dy=-26)
    sv.slabel(B, E, "?", dy=26)
    stem = ("水平步道上有 B、C 兩點，BC = %d 公尺。A 點在 B 點正上方，AB = %d 公尺；D 點在 C 點正下方，CD = %d 公尺。"
            "一條直線路徑從 A 到 D，與步道 BC 交於 E 點（如圖）。\n求 BE 的長度（公尺）。" % (d, h1, h2))
    ref = ["AB 垂直 BC，CD 垂直 BC，且 ∠AEB = ∠DEC（對頂角），所以 △ABE ∼ △DCE。",
           "BE : EC = AB : CD = %d : %d，BE = %d × %d ÷ (%d + %d) = %s 公尺。" % (h1, h2, d, h1, h1, h2, _fnum(be))]
    return _res(stem, ["BE 的長度（公尺）"], [be], ref, {"h1": h1, "h2": h2, "d": d}, sv, "兩側直角三角形路線示意圖", pts)


def _op23(r, seed):
    pick = None
    for _ in range(300):
        AB = r.randint(6, 20)
        DE = r.randint(2, AB - 2)
        if 2 * DE != AB and AB <= 5 * DE:
            pick = (AB, DE)
            break
    if pick is None:
        pick = (12, 4)
    AB, DE = pick
    EC = AB - DE
    s = r.randint(2, 4)
    H = 4
    A, B = (0, 0), (AB, 0)
    D, Cc = (s, H), (s + AB, H)
    E = (s + DE, H)
    F = (Fraction(AB * (s + DE), DE), Fraction(AB * H, DE))
    pts = {"A": A, "B": B, "C": Cc, "D": D, "E": E, "F": F}
    sv = _Svg([A, B, Cc, D, F], margin=40)
    sv.poly([A, B, Cc, D])
    sv.line(Cc, F, dash="6 4")
    sv.line(A, F, "#c0392b")
    _label_all(sv, pts, center=(AB / 2.0, H))
    sv.slabel(A, B, "AB=%d" % AB, dy=30)
    sv.slabel(D, E, "DE=%d" % DE, dy=-12)
    var = 1 if int(seed) % 2 == 0 else 2
    if var == 1:
        ratio = Fraction(EC * EC, AB * AB)
        ask = "△FEC 的面積 : △FAB 的面積"
        lab = ["面積比前項（△FEC）", "面積比後項（△FAB）"]
    else:
        ratio = Fraction(DE * DE, EC * EC)
        ask = "△EDA 的面積 : △ECF 的面積"
        lab = ["面積比前項（△EDA）", "面積比後項（△ECF）"]
    stem = ("平行四邊形 ABCD 中，AB 平行 DC，AB = %d，E 在 DC 上且 DE = %d。射線 AE 與射線 BC 的延長線交於 F 點（如圖）。\n"
            "將 %s 化為最簡整數比；第(1)題填前項，第(2)題填後項。" % (AB, DE, ask))
    ref = ["EC = %d - %d = %d。" % (AB, DE, EC),
           ("EC 平行 AB，△FEC ∼ △FAB，相似比 EC : AB = %d : %d。" % (EC, AB)) if var == 1 else
           ("AD 平行 CF，△EDA ∼ △ECF，相似比 DE : EC = %d : %d。" % (DE, EC)),
           "面積比 = %d : %d。" % (ratio.numerator, ratio.denominator)]
    return _res(stem, lab, [ratio.numerator, ratio.denominator], ref, {"AB": AB, "DE": DE, "var": var}, sv,
                "平行四邊形與延長線相似三角形示意圖", pts)


def _op24(r, seed):
    s = r.choice(range(8, 41, 4))
    h = s * math.sqrt(3) / 2.0
    A, B, Cc = (0.0, 0.0), (float(s), 0.0), (s / 2.0, h)

    def mid(p, q):
        return ((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0)
    D, E, F = mid(B, Cc), mid(Cc, A), mid(A, B)
    G, H, I = mid(E, F), mid(F, D), mid(D, E)
    pts = {"A": A, "B": B, "C": Cc, "D": D, "E": E, "F": F, "G": G, "H": H, "I": I}
    sv = _Svg([A, B, Cc], margin=52)
    sv.poly([A, B, Cc])
    sv.poly([D, E, F], stroke="#c0392b")
    sv.poly([G, H, I], stroke="#1f6f8b")
    _label_all(sv, pts)
    sv.slabel(A, B, "%d" % s, dy=34)
    total = Fraction(21 * s, 4)
    n = s * s // 16
    expr = "sqrt(3)" if n == 1 else "%d*sqrt(3)" % n
    stem = ("正三角形 ABC 的邊長為 %d。D、E、F 分別是 BC、CA、AB 的中點，連成 △DEF；G、H、I 分別是 EF、FD、DE 的中點，"
            "再連成 △GHI（如圖）。圖中這三個三角形的邊互不重疊。\n"
            "(1) 求 △ABC、△DEF、△GHI 三個三角形的周長總和（每條線段只算一次）。\n"
            "(2) 求 △DEF 的面積，請用最簡根式表示。" % s)
    ref = ["△DEF 邊長為 %s，△GHI 邊長為 %s。" % (_fnum(Fraction(s, 2)), _fnum(Fraction(s, 4))),
           "周長總和 = 3 × (%d + %s + %s) = %s。" % (s, _fnum(Fraction(s, 2)), _fnum(Fraction(s, 4)), _fnum(total)),
           "△DEF 面積 = (√3/4) × (%s)^2 = %s√3。" % (_fnum(Fraction(s, 2)), n)]
    return _res(stem, ["三個三角形周長總和", "△DEF 面積（最簡根式）"], [total, expr], ref, {"s": s}, sv,
                "正三角形連續中點三角形示意圖", pts)


def _op25(r, seed):
    d = r.randint(4, 40)
    hgt = d * (math.sqrt(3) + 1) / 2.0
    Tb, Tt = (0.0, 0.0), (0.0, hgt)
    Q, R = (-hgt, 0.0), (-hgt * math.sqrt(3), 0.0)
    pts = {"R": R, "Q": Q, "B": Tb, "T": Tt}
    sv = _Svg([R, Q, Tb, Tt, (hgt * 0.2, 0)], margin=48)
    sv.line((R[0] - 0.05 * hgt, 0), (hgt * 0.2, 0), "#2e7d32", 2.5)
    sv.line(Tb, Tt, width=4)
    sv.line(R, Tt, color="#c0392b")
    sv.line(Q, Tt, color="#1f6f8b")
    sv.rightangle(Tb, Q, Tt)
    sv.arc(R, Tb, Tt, "30°", r=44)
    sv.arc(Q, Tb, Tt, "45°", r=32)
    _label_all(sv, pts, center=(-hgt, hgt * 0.4))
    sv.slabel(R, Q, "%d m" % d, dy=28)
    sv.slabel(Tb, Tt, "?", dx=22, dy=5)
    stem = ("在水平地面上，從 R 點測得鐵塔頂端 T 的仰角為 30°；朝塔底 B 直線前進 %d 公尺到 Q 點，再測得仰角為 45°"
            "（R、Q、B 在同一水平直線上，BT 垂直地面，如圖）。不計觀測者身高。\n"
            "求鐵塔高度 BT（公尺），請用根式表示；有理化或未有理化的等值寫法都可以。" % d)
    expr = "%d*(sqrt(3)+1)/2" % d
    ref = ["設 BT = h。∠Q = 45°，所以 QB = h；∠R = 30°，所以 RB = √3 h。",
           "RQ = RB - QB = (√3 - 1)h = %d。" % d,
           "h = %d ÷ (√3 - 1) = %d(√3 + 1)/2。" % (d, d)]
    return _res(stem, ["鐵塔高度 BT（根式）"], [expr], ref, {"d": d}, sv, "兩次仰角測量示意圖", pts)


_T26 = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29)]


def _op26(r, seed):
    a, b, c = r.choice(_T26)
    k = r.choice([1, 2])
    a, b, c = a * k, b * k, c * k
    AC, BC = max(a, b), min(a, b)
    ratio = Fraction(AC * AC, 4 * c * c)
    var = 1 if int(seed) % 2 == 0 else 2
    if var == 1:
        steps = [("s1", "因 ∠A 為共同角，且 ∠AED = ∠ACB = 90°，所以 △ADE ∼ △ACB。"),
                 ("s2", "因 D 為 AC 中點，把 AD : AC = 1 : 2 當作兩相似三角形的對應邊比。"),
                 ("s3", "面積比等於對應邊比的平方，所以 1^2 : 2^2 = 1 : 4。")]
        wrong = "s2"
    else:
        steps = [("s1", "因 D 為 AC 中點，所以 AD : AC = 1 : 2。"),
                 ("s2", "因 ∠A 為共同角，且 ∠AED = ∠ACB = 90°，所以 △ADE ∼ △ACB。"),
                 ("s3", "把 AD : AC = 1 : 2 當作相似比，得面積比 1^2 : 2^2 = 1 : 4。")]
        wrong = "s3"
    lines = ["(%s) %s" % ("ABC"[i], t) for i, (_, t) in enumerate(steps)]
    letter = "ABC"[[k_ for k_, _ in steps].index(wrong)]
    sv, pts = _mid_leg_figure(AC, BC, c)
    stem = ("直角三角形 ABC 中，∠C = 90°，AC = %d（較長的股），BC = %d，AB = %d。D 為 AC 的中點，過 D 作 DE 垂直 AB 於 E（如圖）。\n"
            "某同學的解法如下：\n%s\n同學的結論是 △ADE 與 △ACB 的面積比為 1 : 4。\n"
            "(1) 這個結論是否正確？\n(2) 第一個出錯的步驟是哪一個？\n"
            "(3)(4) 求正確的面積比 △ADE : △ACB（最簡整數比），第(3)題填前項，第(4)題填後項。" % (
                AC, BC, c, "\n".join(lines)))
    ref = ["△ADE ∼ △ABC 的對應邊是 AD ↔ AB、AE ↔ AC、DE ↔ BC；AD : AC 不是對應邊比。",
           "面積比 = AD^2 : AB^2 = (%s)^2 : %d^2 = %d : %d。" % (_fnum(Fraction(AC, 2)), c, ratio.numerator, ratio.denominator)]
    return _res(stem, ["第(1)題：結論是否正確", "第(2)題：第一個錯誤步驟（A/B/C）", "第(3)題：面積比前項",
                       "第(4)題：面積比後項"],
                ["否", letter, ratio.numerator, ratio.denominator], ref,
                {"AC": AC, "BC": BC, "AB": c, "var": var}, sv, "直角三角形中點與錯誤分析示意圖", pts)


_FUNCS = {n: globals()["_op%02d" % n] for n in range(1, 27)}


# ----------------------------------------------------------- public API
def _part(i, label, mode):
    p = {"key": "part_%d" % i, "label": label}
    if mode == "n":
        p.update(checker="rational_checker", checker_key="rational_checker", equivalence_type="numeric_equivalence")
    elif mode == "e":
        p.update(checker="expression_checker", checker_key="expression_checker",
                 equivalence_type="algebraic_equivalence")
    else:
        p.update(checker="text_short_checker", checker_key="text_short_checker",
                 equivalence_type="normalized_string", input_type="select",
                 choices=["是", "否"] if mode == "y" else ["A", "B", "C"])
    return p


def build(*, seed, domain_operation, constraints=None):
    if domain_operation not in _OP_TO_ORDER:
        raise ValueError("unknown domain_operation: %r" % (domain_operation,))
    seed = int(seed)
    n = _OP_TO_ORDER[domain_operation]
    skill, suffix, kind, stage, pos, modes = _SPEC[n]
    anchor = _PFX + suffix
    r = random.Random("%s|%s|%d" % (_RAW_DOMAIN_KEY, domain_operation, seed))
    res = _FUNCS[n](r, seed)
    if len(res["labels"]) != len(modes) or len(res["answers"]) != len(modes):
        raise RuntimeError("field count mismatch")
    parts, answer = [], {}
    for i, mode in enumerate(modes):
        parts.append(_part(i + 1, res["labels"][i], mode))
        v = res["answers"][i]
        answer["part_%d" % (i + 1)] = _fnum(v) if mode == "n" else str(v)
    payload = {
        "domain_operation": domain_operation,
        "question_text": res["stem"],
        "question": res["stem"],
        "correct_answer": dict(answer),
        "answer": answer,
        "answer_type": "multi_part",
        "presentation_mode": "multiple_inputs",
        "component_id": anchor,
        "problem_type_id": domain_operation,
        "source_kind": kind,
        "contract_source_kind": kind,
        "generation_fingerprint": __import__("hashlib").sha256((str(domain_operation)+"|"+str(seed)).encode()).hexdigest(),
        "stage": stage,
        "assessment_position": pos,
        "skill_id": skill,
        "variation_available": True,
        "handwriting_allowed": True,
        "answer_contract": {"answer_type": "multi_part", "checker": "multi_part_answer_checker", "parts": parts},
        "reference_solution": list(res["ref"]),
        "params": res["params"],
        "givens": {"seed": seed, "source_anchor_id": anchor},
    }
    if n in _VISUAL:
        url = "data:image/svg+xml;base64," + base64.b64encode(res["svg"].encode("utf-8")).decode("ascii")
        payload["image"] = url
        payload["visual"] = {"type": "svg", "image": url, "alt": res["alt"], "original": True,
                             "width": 380, "height": 280, "points": res["points"]}
    elif "svg" in res:
        raise RuntimeError("unexpected visual")
    return payload


def validate(envelope, *, constraints=None):
    try:
        if not isinstance(envelope, dict):
            return False
        givens = envelope.get("givens")
        op = envelope.get("domain_operation")
        if not isinstance(givens, dict) or op not in _OP_TO_ORDER:
            return False
        rebuilt = build(seed=givens.get("seed"), domain_operation=op, constraints=constraints)
        return envelope == rebuilt
    except Exception:
        return False


def adapt(matrix, *, domain_operation, **_):
    def generate(order, seed):
        return build(seed=seed, domain_operation=domain_operation)
    return generate


SCOPE=('junior_high', '數學3上', '1 相似形', '1-4 相似三角形的應用')
DOMAIN_KEY='junior_high.kangxuan_3up_14_similarity_applications'
FORMAL={v["operation"]:v for v in ({'order': 1, 'operation': 'junior_kx_3up_14_src01', 'skill_id': 'jh_數學3上_SimpleMeasurement', 'source_anchor_id': 'junior_high_math_jh_3_up_1-4_example_001_001', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 2, 'operation': 'junior_kx_3up_14_src02', 'skill_id': 'jh_數學3上_SimpleMeasurement', 'source_anchor_id': 'junior_high_math_jh_3_up_1-4_in_class_practice_001_002', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 3, 'operation': 'junior_kx_3up_14_src03', 'skill_id': 'jh_數學3上_SimpleMeasurement', 'source_anchor_id': 'junior_high_math_jh_3_up_1-4_example_002_003', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 4, 'operation': 'junior_kx_3up_14_src04', 'skill_id': 'jh_數學3上_SimpleMeasurement', 'source_anchor_id': 'junior_high_math_jh_3_up_1-4_in_class_practice_002_004', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 5, 'operation': 'junior_kx_3up_14_src05', 'skill_id': 'jh_數學3上_AreaAndSideLengthOfSimilarTriangles', 'source_anchor_id': 'junior_high_math_jh_3_up_1-4_example_003_005', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 6, 'operation': 'junior_kx_3up_14_src06', 'skill_id': 'jh_數學3上_AreaAndSideLengthOfSimilarTriangles', 'source_anchor_id': 'junior_high_math_jh_3_up_1-4_in_class_practice_003_006', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 7, 'operation': 'junior_kx_3up_14_src07', 'skill_id': 'jh_數學3上_AreaAndSideLengthOfSimilarTriangles', 'source_anchor_id': 'junior_high_math_jh_3_up_1-4_example_004_007', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 8, 'operation': 'junior_kx_3up_14_src08', 'skill_id': 'jh_數學3上_AreaAndSideLengthOfSimilarTriangles', 'source_anchor_id': 'junior_high_math_jh_3_up_1-4_in_class_practice_004_008', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'number', 'number')}, {'order': 9, 'operation': 'junior_kx_3up_14_src09', 'skill_id': 'jh_數學3上_AreaAndSideLengthOfSimilarTriangles', 'source_anchor_id': 'junior_high_math_jh_3_up_1-4_in_class_practice_005_009', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 10, 'operation': 'junior_kx_3up_14_src10', 'skill_id': 'jh_數學3上_SimilarRightTriangles', 'source_anchor_id': 'junior_high_math_jh_3_up_1-4_example_005_010', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'A_B_C', 'number', 'A_B_C', 'number', 'A_B_C')}, {'order': 11, 'operation': 'junior_kx_3up_14_src11', 'skill_id': 'jh_數學3上_SimilarRightTriangles', 'source_anchor_id': 'junior_high_math_jh_3_up_1-4_in_class_practice_006_011', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'A_B_C', 'number', 'A_B_C', 'number', 'A_B_C')}, {'order': 12, 'operation': 'junior_kx_3up_14_src12', 'skill_id': 'jh_數學3上_SimilarRightTriangles', 'source_anchor_id': 'junior_high_math_jh_3_up_1-4_example_006_012', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 13, 'operation': 'junior_kx_3up_14_src13', 'skill_id': 'jh_數學3上_SimilarRightTriangles', 'source_anchor_id': 'junior_high_math_jh_3_up_1-4_in_class_practice_007_013', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 14, 'operation': 'junior_kx_3up_14_src14', 'skill_id': 'jh_數學3上_SimilarRightTriangles', 'source_anchor_id': 'junior_high_math_jh_3_up_1-4_example_007_014', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'expression')}, {'order': 15, 'operation': 'junior_kx_3up_14_src15', 'skill_id': 'jh_數學3上_SimilarRightTriangles', 'source_anchor_id': 'junior_high_math_jh_3_up_1-4_in_class_practice_008_015', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('expression', 'number')}, {'order': 16, 'operation': 'junior_kx_3up_14_src16', 'skill_id': 'jh_數學3上_SimilarRightTriangles', 'source_anchor_id': 'junior_high_math_jh_3_up_1-4_example_008_016', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 17, 'operation': 'junior_kx_3up_14_src17', 'skill_id': 'jh_數學3上_SimilarRightTriangles', 'source_anchor_id': 'junior_high_math_jh_3_up_1-4_in_class_practice_009_017', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 18, 'operation': 'junior_kx_3up_14_src18', 'skill_id': 'jh_數學3上_AreaAndSideLengthOfSimilarTriangles', 'source_anchor_id': 'junior_high_math_jh_3_up_1-4_in_class_practice_010_018', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 19, 'operation': 'junior_kx_3up_14_src19', 'skill_id': 'jh_數學3上_AreaAndSideLengthOfSimilarTriangles', 'source_anchor_id': 'junior_high_math_jh_3_up_1-4_in_class_practice_011_019', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 20, 'operation': 'junior_kx_3up_14_src20', 'skill_id': 'jh_數學3上_SimilarRightTriangles', 'source_anchor_id': 'junior_high_math_jh_3_up_1-4_in_class_practice_012_020', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 21, 'operation': 'junior_kx_3up_14_src21', 'skill_id': 'jh_數學3上_SimilarRightTriangles', 'source_anchor_id': 'junior_high_math_jh_3_up_1-4_in_class_practice_013_021', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 22, 'operation': 'junior_kx_3up_14_src22', 'skill_id': 'jh_數學3上_SimpleMeasurement', 'source_anchor_id': 'junior_high_math_jh_3_up_1-4_exercise_001_022', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 1, 'grading': 'objective', 'modes': ('number',)}, {'order': 23, 'operation': 'junior_kx_3up_14_src23', 'skill_id': 'jh_數學3上_AreaAndSideLengthOfSimilarTriangles', 'source_anchor_id': 'junior_high_math_jh_3_up_1-4_exercise_002_023', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 2, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 24, 'operation': 'junior_kx_3up_14_src24', 'skill_id': 'jh_數學3上_AreaAndSideLengthOfSimilarTriangles', 'source_anchor_id': 'junior_high_math_jh_3_up_1-4_exercise_003_024', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 3, 'grading': 'objective', 'modes': ('number', 'expression')}, {'order': 25, 'operation': 'junior_kx_3up_14_src25', 'skill_id': 'jh_數學3上_SimilarRightTriangles', 'source_anchor_id': 'junior_high_math_jh_3_up_1-4_exercise_004_025', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 4, 'grading': 'objective', 'modes': ('expression',)}, {'order': 26, 'operation': 'junior_kx_3up_14_src26', 'skill_id': 'jh_數學3上_AreaAndSideLengthOfSimilarTriangles', 'source_anchor_id': 'junior_high_math_jh_3_up_1-4_exercise_005_026', 'source_kind': 'challenge', 'stage': 'assessment', 'assessment_position': 5, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'number', 'number')})}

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
