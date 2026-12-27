"""Candidate generator for junior 3-up 2-1 (points, lines and circles).

Candidate only; not release approval. Standard library only.
Source orders 4-38 (35 operations), operation names junior_kx_3up_21_srcNN.
"""
from __future__ import annotations

import base64
import itertools
import math
import random
from fractions import Fraction
from xml.sax.saxutils import escape

_RAW_DOMAIN_KEY = "junior_kangxuan_3up_21_circle_position"
_PREFIX = "junior_high_math_jh_3_up_2-1_"
_KIND = {"ip": "in_class_practice", "ex": "textbook_example", "th": "thinking",
         "cc": "concept_check", "sa": "section_assessment", "ch": "challenge"}
_SKILL = {"C": "Circle", "P": "PointAndCirclePosition", "L": "LineAndCirclePosition",
          "T": "TangentSegment", "H": "ChordAndChordDistance"}
_STAGE = {"b": "basic", "a": "advanced", "s": "assessment"}
_META = [
    (4, "in_class_practice_004", "ip", "a", "C", None), (5, "example_001", "ex", "b", "C", None),
    (6, "in_class_practice_005", "ip", "a", "C", None), (7, "example_002", "ex", "b", "C", None),
    (8, "in_class_practice_006", "ip", "a", "C", None), (9, "example_003", "ex", "b", "C", None),
    (10, "in_class_practice_007", "ip", "a", "C", None), (11, "in_class_practice_008", "ip", "a", "P", None),
    (12, "in_class_practice_009", "ip", "a", "L", None), (13, "example_004", "ex", "b", "L", None),
    (14, "in_class_practice_010", "ip", "a", "L", None), (15, "example_005", "ex", "b", "T", None),
    (16, "in_class_practice_011", "ip", "a", "T", None), (17, "example_006", "ex", "b", "T", None),
    (18, "in_class_practice_012", "ip", "a", "T", None), (19, "in_class_practice_013", "ip", "a", "H", None),
    (20, "example_007", "ex", "b", "H", None), (21, "in_class_practice_014", "ip", "a", "H", None),
    (22, "example_008", "ex", "b", "H", None), (23, "in_class_practice_015", "ip", "a", "H", None),
    (24, "in_class_practice_016", "th", "a", "H", None), (25, "example_009", "ex", "b", "H", None),
    (26, "in_class_practice_017", "ip", "a", "H", None), (27, "in_class_practice_018", "cc", "b", "C", None),
    (28, "in_class_practice_019", "cc", "b", "P", None), (29, "in_class_practice_020", "cc", "b", "T", None),
    (30, "in_class_practice_021", "cc", "b", "T", None), (31, "in_class_practice_022", "cc", "b", "H", None),
    (32, "exercise_001", "sa", "s", "C", 1), (33, "exercise_002", "sa", "s", "C", 2),
    (34, "exercise_003", "sa", "s", "T", 3), (35, "exercise_004", "sa", "s", "T", 4),
    (36, "exercise_005", "sa", "s", "H", 5), (37, "exercise_006", "sa", "s", "H", 6),
    (38, "exercise_007", "ch", "s", "H", 7),
]
_RAW_OPERATIONS = {}
_BY_ORDER = {}
for _o, _tail, _k, _st, _sk, _pos in _META:
    _op = "junior_kx_3up_21_src%02d" % _o
    _BY_ORDER[_o] = {
        "order": _o, "operation": _op, "skill_id": "jh_數學3上_" + _SKILL[_sk],
        "source_anchor_id": "%s%s_%03d" % (_PREFIX, _tail, _o),
        "source_kind": _KIND[_k], "stage": _STAGE[_st], "assessment_position": _pos}
    _RAW_OPERATIONS[_op] = _o
VISUAL_ORDERS = {4, 5, 6, 9, 10, 11, 12, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 25, 26, 30,
                 33, 34, 35, 36, 37, 38}

PI = "\\(\\pi\\)"


# ---------------------------------------------------------------- number helpers
def _fs(x):
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def _tex(x):
    x = Fraction(x)
    s = "-" if x < 0 else ""
    x = abs(x)
    if x.denominator == 1:
        return s + str(x.numerator)
    return s + "\\frac{%d}{%d}" % (x.numerator, x.denominator)


def _m(s):
    return "\\(" + s + "\\)"


def _dec(x):
    x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    den = x.denominator
    while den % 2 == 0:
        den //= 2
    while den % 5 == 0:
        den //= 5
    if den == 1:
        return ("%.6f" % float(x)).rstrip("0").rstrip(".")
    return _m(_tex(x))


def _paren(c):
    return str(c.numerator) if c.denominator == 1 else "(%d/%d)" % (c.numerator, c.denominator)


def _expr(terms):
    out = ""
    for c, b in terms:
        c = Fraction(c)
        if c == 0:
            continue
        mag = abs(c)
        if b == "":
            t = _paren(mag)
        elif mag == 1:
            t = b
        else:
            t = _paren(mag) + "*" + b
        if not out:
            out = ("-" if c < 0 else "") + t
        else:
            out += ("-" if c < 0 else "+") + t
    return out or "0"


def _ltx(terms):
    out = ""
    for c, b in terms:
        c = Fraction(c)
        if c == 0:
            continue
        mag = abs(c)
        if b == "":
            body = _tex(mag)
        else:
            basis = "\\pi" if b == "pi" else "\\sqrt{" + b[5:-1] + "}"
            if mag == 1:
                body = basis
            elif mag.denominator == 1:
                body = str(mag.numerator) + basis
            else:
                body = "\\frac{%d}{%d}%s" % (mag.numerator, mag.denominator, basis)
        out += ("-" if c < 0 else ("+" if out else "")) + body
    return out or "0"


def _simp_sqrt(n):
    a, b, f = 1, n, 2
    while f * f <= b:
        while b % (f * f) == 0:
            b //= f * f
            a *= f
        f += 1
    return a, b


def _triples(cmax):
    out = []
    for c in range(5, cmax + 1):
        for a in range(1, c):
            b2 = c * c - a * a
            b = math.isqrt(b2)
            if b * b == b2 and 0 < a < b:
                out.append((a, b, c))
    return out


_TRIP = _triples(41)
_CH = [(c, a, b) for (a, b, c) in _TRIP] + [(c, b, a) for (a, b, c) in _TRIP]  # (r, half, dist)


def _pick_tri(rng):
    a, b, c = rng.choice(_TRIP)
    if rng.random() < 0.5:
        a, b = b, a
    return a, b, c


def _pol(r, deg):
    return (r * math.cos(math.radians(deg)), r * math.sin(math.radians(deg)))


def _rot(p, deg):
    a = math.radians(deg)
    return (p[0] * math.cos(a) - p[1] * math.sin(a), p[0] * math.sin(a) + p[1] * math.cos(a))


# ---------------------------------------------------------------- part builders
def _num(label, val, group=None, hide=False):
    return {"mode": "number", "label": label, "ans": _fs(val), "group": group, "hide": hide}


def _exp(label, terms, group=None):
    return {"mode": "expression", "label": label, "ans": _expr(terms), "group": group}


def _yn(label, truth, group=None):
    return {"mode": "yes_no", "label": label, "ans": "是" if truth else "否", "group": group}


def _abcf(label, opts, idx, group=None, hide=False):
    return {"mode": "A_B_C", "label": label, "options": list(opts), "ans": "ABC"[idx],
            "group": group, "hide": hide}


def _abc(rng, label, correct, wrongs, group=None):
    opts = [correct] + list(wrongs)
    rng.shuffle(opts)
    return _abcf(label, opts, opts.index(correct), group)


def _setopts(rng, label, sets, correct_key, group=None):
    """sets: dict key -> text; options are all sets, shuffled."""
    keys = list(sets)
    rng.shuffle(keys)
    return _abcf(label, [sets[k] for k in keys], keys.index(correct_key), group)


# ---------------------------------------------------------------- SVG figure
def _f(v):
    return "%.2f" % v


class Fig:
    def __init__(self, xmin, xmax, ymin, ymax, w=360, maxh=340, pad=34):
        spanx = max(xmax - xmin, 1e-6)
        spany = max(ymax - ymin, 1e-6)
        self.s = min((w - 2 * pad) / spanx, (maxh - 2 * pad) / spany)
        self.w = float(w)
        self.h = spany * self.s + 2 * pad
        self.ox = pad - xmin * self.s + ((w - 2 * pad) - spanx * self.s) / 2.0
        self.oy = pad + ymax * self.s
        self.items = []
        self.points = {}
        self.idp = ""

    def px(self, p):
        return (self.ox + self.s * p[0], self.oy - self.s * p[1])

    def circle(self, c, r, stroke="#1f3a5f", width=2.0, fill="none", dash=None, cid=None):
        x, y = self.px(c)
        a = ' id="%s"' % cid if cid else ""
        d = ' stroke-dasharray="%s"' % dash if dash else ""
        self.items.append('<circle%s cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" stroke-width="%s"%s/>'
                          % (a, _f(x), _f(y), _f(r * self.s), fill, stroke, width, d))

    def line(self, p, q, stroke="#333333", width=2.0, dash=None):
        x1, y1 = self.px(p)
        x2, y2 = self.px(q)
        d = ' stroke-dasharray="%s"' % dash if dash else ""
        self.items.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s"%s/>'
                          % (_f(x1), _f(y1), _f(x2), _f(y2), stroke, width, d))

    def path(self, d, fill="none", stroke="#1f3a5f", width=2.0):
        self.items.append('<path d="%s" fill="%s" fill-opacity="0.85" stroke="%s" stroke-width="%s"/>'
                          % (d, fill, stroke, width))

    def poly(self, pts, fill="#cfe3f7", stroke="none", width=1.5):
        s = " ".join("%s,%s" % (_f(self.px(p)[0]), _f(self.px(p)[1])) for p in pts)
        self.items.append('<polygon points="%s" fill="%s" fill-opacity="0.85" stroke="%s" stroke-width="%s"/>'
                          % (s, fill, stroke, width))

    def text(self, s, x, y, size=15, anchor="middle", fill="#111111", weight="normal"):
        self.items.append('<text x="%s" y="%s" font-size="%d" font-family="sans-serif" text-anchor="%s" '
                          'fill="%s" font-weight="%s">%s</text>'
                          % (_f(x), _f(y + size * 0.35), size, anchor, fill, weight, escape(s)))

    def label(self, p, s, off=(0, 0), size=14):
        x, y = self.px(p)
        self.text(s, x + off[0], y + off[1], size=size)

    def pt(self, name, p, out=None, off=None, d=15, label=None, color="#c0392b", show=True, dot=True):
        x, y = self.px(p)
        if dot:
            self.points[name] = (float(p[0]), float(p[1]))
            self.items.append('<circle id="pt-%s%s" cx="%s" cy="%s" r="3.5" fill="%s"/>'
                              % (self.idp, name, _f(x), _f(y), color))
        if not show:
            return
        if off is None:
            if out is not None:
                ox_, oy_ = self.px(out)
                vx, vy = x - ox_, y - oy_
                n = math.hypot(vx, vy)
                if n < 1e-9:
                    vx, vy, n = 0.0, -1.0, 1.0
                off = (d * vx / n, d * vy / n)
            else:
                off = (0.0, -d)
        self.text(label if label is not None else name, x + off[0], y + off[1])

    def seglabel(self, p, q, text, ref=None, d=13, size=14, t=0.5):
        if not text:
            return
        x1, y1 = self.px(p)
        x2, y2 = self.px(q)
        mx, my = x1 + t * (x2 - x1), y1 + t * (y2 - y1)
        dx, dy = x2 - x1, y2 - y1
        n = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / n, dx / n
        if ref is not None:
            rx, ry = self.px(ref)
            if nx * (mx - rx) + ny * (my - ry) < 0:
                nx, ny = -nx, -ny
        self.text(text, mx + d * nx, my + d * ny, size=size)

    def right_angle(self, V, A, B, k=11):
        vx, vy = self.px(V)
        ax, ay = self.px(A)
        bx, by = self.px(B)
        ux, uy = ax - vx, ay - vy
        lu = math.hypot(ux, uy) or 1.0
        ux, uy = ux / lu, uy / lu
        wx, wy = bx - vx, by - vy
        lw = math.hypot(wx, wy) or 1.0
        wx, wy = wx / lw, wy / lw
        p1 = (vx + k * ux, vy + k * uy)
        p2 = (vx + k * (ux + wx), vy + k * (uy + wy))
        p3 = (vx + k * wx, vy + k * wy)
        self.items.append('<polyline points="%s,%s %s,%s %s,%s" fill="none" stroke="#333333" stroke-width="1.5"/>'
                          % (_f(p1[0]), _f(p1[1]), _f(p2[0]), _f(p2[1]), _f(p3[0]), _f(p3[1])))

    def angle_arc(self, V, A, B, r=24, stroke="#c0392b"):
        vx, vy = self.px(V)
        ax, ay = self.px(A)
        bx, by = self.px(B)
        a1 = math.atan2(ay - vy, ax - vx)
        a2 = math.atan2(by - vy, bx - vx)
        delta = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
        x1, y1 = vx + r * math.cos(a1), vy + r * math.sin(a1)
        x2, y2 = vx + r * math.cos(a2), vy + r * math.sin(a2)
        sweep = 1 if delta > 0 else 0
        self.items.append('<path d="M %s %s A %s %s 0 0 %d %s %s" fill="none" stroke="%s" stroke-width="2"/>'
                          % (_f(x1), _f(y1), _f(r), _f(r), sweep, _f(x2), _f(y2), stroke))
        mid = a1 + delta / 2.0
        return (vx + (r + 14) * math.cos(mid), vy + (r + 14) * math.sin(mid))

    def arc_pts(self, c, r, a1, a2):
        p1 = (c[0] + r * math.cos(math.radians(a1)), c[1] + r * math.sin(math.radians(a1)))
        p2 = (c[0] + r * math.cos(math.radians(a2)), c[1] + r * math.sin(math.radians(a2)))
        x1, y1 = self.px(p1)
        x2, y2 = self.px(p2)
        large = 1 if (a2 - a1) % 360 > 180 else 0
        R = _f(r * self.s)
        return (x1, y1), "A %s %s 0 %d 0 %s %s" % (R, R, large, _f(x2), _f(y2))

    def frame(self):
        self.items.append('<rect x="1" y="1" width="%s" height="%s" fill="none" stroke="#c8d3de"/>'
                          % (_f(self.w - 2), _f(self.h - 2)))

    def render(self, desc):
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %s %s" width="100%%" '
                'style="max-width:390px" role="img" aria-label="%s"><rect width="100%%" height="100%%" '
                'fill="#ffffff"/>%s</svg>' % (_f(self.w), _f(self.h), escape(desc), "".join(self.items)))

    def geometry(self, extra):
        g = {"transform": {"scale": self.s, "ox": self.ox, "oy": self.oy, "width": self.w, "height": self.h},
             "points": {k: [v[0], v[1]] for k, v in self.points.items()}}
        g.update(extra)
        return g


def _stack(figs, desc):
    y, parts = 0.0, []
    for f in figs:
        parts.append('<g transform="translate(0,%s)">%s</g>' % (_f(y), "".join(f.items)))
        y += f.h + 6
    total = y - 6
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 %s" width="100%%" '
            'style="max-width:390px" role="img" aria-label="%s"><rect width="100%%" height="100%%" '
            'fill="#ffffff"/>%s</svg>' % (_f(total), escape(desc), "".join(parts)))


def _data_url(svg):
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")


def _S(intro, parts, fig=None, extra=None, desc="", sol=None, data=None, blocks=None,
       table=None, svg=None, geom=None):
    if fig is not None:
        svg = fig.render(desc)
        geom = fig.geometry(extra or {})
    return {"intro": intro, "parts": parts, "svg": svg, "geom": geom, "desc": desc,
            "solution": sol or [], "data": data or {}, "blocks": blocks or {}, "table": table}


# ---------------------------------------------------------------- shared figures
def _sector_like(r, theta, a0, kind, r_label, right=False):
    fig = Fig(-r, r, -r, r)
    O = (0.0, 0.0)
    A, B = _pol(r, a0), _pol(r, a0 + theta)
    fig.circle(O, r, stroke="#9fb3c8", width=1.2, dash="4 3", cid="main-circle")
    (x1, y1), cmd = fig.arc_pts(O, r, a0, a0 + theta)
    ox, oy = fig.px(O)
    if kind == "sector":
        d = "M %s %s L %s %s %s Z" % (_f(ox), _f(oy), _f(x1), _f(y1), cmd)
    else:
        d = "M %s %s %s Z" % (_f(x1), _f(y1), cmd)
    fig.path(d, fill="#cfe3f7")
    fig.line(O, A, width=2.2)
    fig.line(O, B, width=2.2)
    fig.pt("O", O, off=(-12, 15))
    fig.pt("A", A, out=O)
    fig.pt("B", B, out=O)
    if r_label:
        fig.seglabel(O, A, r_label, ref=B)
    if right:
        fig.right_angle(O, A, B)
    else:
        fig.angle_arc(O, A, B, r=22)
    fig.label(_pol(0.5 * r, a0 + theta / 2.0), "%d°" % theta, size=13)
    return fig, {"circle": [0.0, 0.0, float(r)], "draws_circle": True, "on_circle": ["A", "B"],
                 "angles": [["O", "A", "B", float(theta)]]}


def _tangent_fig(r, d, t, rot, names, labels):
    nO, nP, nT = names
    O = (0.0, 0.0)
    P = _rot((float(d), 0.0), rot)
    T = _rot((r * r / float(d), r * t / float(d)), rot)
    xs, ys = [-r, r, P[0]], [-r, r, P[1]]
    fig = Fig(min(xs), max(xs), min(ys), max(ys))
    fig.circle(O, r, cid="main-circle")
    fig.line(O, P, dash="5 4", width=1.8)
    fig.line(O, T)
    fig.line(T, P, stroke="#c0392b", width=2.4)
    fig.right_angle(T, O, P)
    fig.pt(nO, O, off=(-12, 15))
    fig.pt(nT, T, out=O)
    fig.pt(nP, P, out=O)
    fig.seglabel(O, T, labels[0], ref=P)
    fig.seglabel(O, P, labels[1], ref=T)
    fig.seglabel(T, P, labels[2], ref=O)
    return fig, {"circle": [0.0, 0.0, float(r)], "draws_circle": True, "on_circle": [nT],
                 "perp": [[nT, nO, nP]], "roles": {"O": nO, "P": nP, "T": nT}}


def _two_tan_fig(r, d, t, labels):
    O = (0.0, 0.0)
    P = (float(d), 0.0)
    A = (r * r / float(d), r * t / float(d))
    B = (A[0], -A[1])
    fig = Fig(-r, d, -r, r)
    fig.circle(O, r, cid="main-circle")
    fig.line(O, P, dash="5 4", width=1.5)
    fig.line(O, A)
    fig.line(O, B)
    fig.line(P, A, stroke="#c0392b", width=2.4)
    fig.line(P, B, stroke="#c0392b", width=2.4)
    fig.line(A, B, dash="3 3", width=1.6)
    fig.right_angle(A, O, P)
    fig.right_angle(B, O, P)
    fig.pt("O", O, off=(-12, 15))
    fig.pt("P", P, out=O)
    fig.pt("A", A, out=O)
    fig.pt("B", B, out=O)
    fig.seglabel(O, A, labels.get("r", ""), ref=P)
    fig.seglabel(P, A, labels.get("t", ""), ref=O)
    fig.seglabel(O, P, labels.get("d", ""), ref=A, t=0.2)
    fig.seglabel(A, B, labels.get("c", ""), ref=O, d=11, t=0.35)
    return fig, {"circle": [0.0, 0.0, float(r)], "draws_circle": True, "on_circle": ["A", "B"],
                 "perp": [["A", "O", "P"], ["B", "O", "P"]]}


def _chord_fig(r, d, h, sgn, lab_om="", lab_ab="", lab_r="", shade=False):
    O = (0.0, 0.0)
    y = sgn * float(d)
    A, B, M = (-float(h), y), (float(h), y), (0.0, y)
    fig = Fig(-r, r, -r, r)
    fig.circle(O, r, cid="main-circle")
    if shade:
        fig.poly([O, M, B])
    fig.line(A, B, width=2.4)
    fig.line(O, M)
    if lab_r:
        fig.line(O, B, dash="5 4", width=1.6)
    fig.right_angle(M, O, B)
    fig.pt("O", O, off=(-12, 15))
    fig.pt("A", A, out=O)
    fig.pt("B", B, out=O)
    fig.pt("M", M, off=(11, -13 * sgn))
    fig.seglabel(O, M, lab_om, ref=A)
    fig.seglabel(A, B, lab_ab, ref=(0.0, y + sgn * 100.0), t=0.22)
    fig.seglabel(O, B, lab_r, ref=A)
    return fig, {"circle": [0.0, 0.0, float(r)], "draws_circle": True, "on_circle": ["A", "B"],
                 "perp": [["M", "O", "B"]], "midpoints": [["M", "A", "B"]]}


# ---------------------------------------------------------------- generators 4-14
_DEF = {"弦": "連接圓上任意兩點的線段", "直徑": "通過圓心且兩端點都在圓上的線段",
        "弓形": "弦與其所對的弧所圍成的圖形", "扇形": "兩條半徑與其所夾的弧所圍成的圖形",
        "半徑": "圓心到圓上任一點的線段", "圓心角": "頂點在圓心，兩邊都是半徑的角",
        "弧": "圓上任意兩點之間的一段圓周"}


def g04(rng, seed):
    kinds = ["center", "inscribed", "interior"]
    rng.shuffle(kinds)
    names3 = ["甲", "乙", "丙"]
    figs, panels = [], []
    for idx, kind in enumerate(kinds):
        f = Fig(-1.6, 1.6, -1.15, 1.15, maxh=190, pad=22)
        f.idp = "p%d-" % idx
        f.circle((0.0, 0.0), 1.0, cid="circle-%d" % idx)
        a = rng.choice([15, 30, 45, 60, 75, 90, 105])
        sep = rng.choice([70, 85, 100, 115, 130])
        A, B = _pol(1.0, a), _pol(1.0, a + sep)
        if kind == "center":
            P = (0.0, 0.0)
        elif kind == "inscribed":
            P = _pol(1.0, a + sep / 2.0 + 180 + rng.choice([-20, 0, 20]))
        else:
            P = _pol(rng.choice([0.4, 0.5]), a + sep / 2.0 + 180 + rng.choice([-30, 0, 30]))
        f.line(P, A)
        f.line(P, B)
        f.angle_arc(P, A, B, r=20)
        f.pt("O", (0.0, 0.0), off=(-12, 15))
        f.pt("A", A, out=(0.0, 0.0))
        f.pt("B", B, out=(0.0, 0.0))
        if kind != "center":
            f.pt("P", P, out=(0.0, 0.0))
        f.text(names3[idx], 16, 16, size=16, weight="bold")
        f.frame()
        figs.append(f)
        panels.append({"name": names3[idx], "kind": kind,
                       "points": {"O": [0.0, 0.0], "A": list(A), "B": list(B), "P": list(P)}})
    desc = "三個圓，每個圖各標示一個角"
    svg = _stack(figs, desc)
    geom = {"circle": [0.0, 0.0, 1.0], "draws_circle": True, "panels": panels}
    order_terms = ["弦", "弓形", "直徑", "扇形"]
    wrong = {"弦": ["半徑", "弧"], "弓形": ["扇形", "弧"], "直徑": ["半徑", "圓心角"], "扇形": ["弓形", "圓心角"]}
    parts = [_abcf("三個圖中的 O 都是圓心，圖中以小弧線標示一個角。哪一個圖中標示的角是圓心角？",
                   ["圖甲", "圖乙", "圖丙"], kinds.index("center"), "【一】辨認圓心角")]
    for t in order_terms:
        parts.append(_abc(rng, "下列哪一個敘述是「%s」的意義？" % t, _DEF[t], [_DEF[w] for w in wrong[t]],
                          "【二】圓的名詞"))
    return _S("請依圖與名詞意義作答。", parts, svg=svg, geom=geom, desc=desc,
              sol=["圓心角的頂點在圓心，兩邊都是半徑。"], data={"kinds": kinds, "terms": order_terms})


def _sector_parts(r, th):
    arc = Fraction(r * th, 180)
    area = Fraction(r * r * th, 360)
    return arc, area


def _sector_spec(rng, r, th, label_pi):
    a0 = rng.choice([10, 20, 30, 40, 50, 60, 70])
    fig, extra = _sector_like(r, th, a0, "sector", "%d cm" % r)
    arc, area = _sector_parts(r, th)
    intro = "如圖，扇形 OAB 的半徑為 %d cm，圓心角 ∠AOB = %d°。答案請以含 %s 的最簡式表示（鍵盤可輸入 pi）。" % (r, th, PI)
    parts = [_exp("劣弧 AB 的弧長（單位：cm）", [(arc, "pi")]),
             _exp("扇形 OAB 的周長（含兩條半徑，單位：cm）", [(arc, "pi"), (Fraction(2 * r), "")]),
             _exp("扇形 OAB 的面積（單位：cm²）", [(area, "pi")])]
    sol = ["弧長 " + _m(_ltx([(arc, "pi")])), "周長 " + _m(_ltx([(arc, "pi"), (Fraction(2 * r), "")])),
           "面積 " + _m(_ltx([(area, "pi")]))]
    return _S(intro, parts, fig=fig, extra=extra, desc="一個扇形與其圓心角", sol=sol, data={"r": r, "theta": th})


def g05(rng, seed):
    pairs = [(r, th) for r in range(3, 13) for th in (40, 60, 72, 90, 120, 135, 150) if (r * th) % 180 == 0]
    r, th = rng.choice(pairs)
    return _sector_spec(rng, r, th, PI)


def g06(rng, seed):
    pairs = [(r, th) for r in range(4, 16) for th in (25, 35, 40, 50, 70, 75, 80, 100, 105, 110, 130, 140, 160)
             if Fraction(r * th, 180).denominator <= 9 and Fraction(r * r * th, 360).denominator <= 18]
    r, th = rng.choice(pairs)
    return _sector_spec(rng, r, th, PI)


def _area_cases(rs, thetas, maxden, rational):
    out = []
    for r in rs:
        if rational:
            for k in range(1, 41):
                th = Fraction(360 * k, r * r)
                if 0 < th < 180 and th.denominator != 1 and th.denominator <= 9:
                    out.append((r, th, Fraction(k)))
        else:
            for th in thetas:
                k = Fraction(r * r * th, 360)
                if k.denominator <= maxden:
                    out.append((r, Fraction(th), k))
    return out


def _arc_cases(rs, thetas, maxden, rational):
    out = []
    for r in rs:
        if rational:
            for m in range(1, r):
                th = Fraction(180 * m, r)
                if th.denominator != 1 and th.denominator <= 9:
                    out.append((r, th, Fraction(m)))
        else:
            for th in thetas:
                m = Fraction(r * th, 180)
                if m.denominator <= maxden:
                    out.append((r, Fraction(th), m))
    return out


def _inverse_spec(rng, thetas, rs, maxden, rat1, rat2, note):
    c1 = _area_cases(rs, thetas, maxden, rat1) or _area_cases(rs, thetas, maxden, False)
    r1, th1, k = rng.choice(c1)
    c2 = [c for c in (_arc_cases(rs, thetas, maxden, rat2) or _arc_cases(rs, thetas, maxden, False))
          if c[0] != r1 and c[1] != th1]
    r2, th2, m = rng.choice(c2)
    kt, mt = _m(_ltx([(k, "pi")])), _m(_ltx([(m, "pi")]))
    parts = [_num("某扇形的半徑為 %d cm，面積為 %s cm²。求此扇形圓心角的度數（單位：度）" % (r1, kt), th1),
             _num("另一個扇形的半徑為 %d cm，其劣弧的弧長為 %s cm。求此扇形圓心角的度數（單位：度）" % (r2, mt), th2)]
    return _S("兩小題的資料互相獨立。" + note, parts,
              sol=["面積 = " + _m("\\pi r^2\\times\\frac{\\theta}{360}") + "，弧長 = " + _m("2\\pi r\\times\\frac{\\theta}{360}")],
              data={"r1": r1, "th1": th1, "k": k, "r2": r2, "th2": th2, "m": m})


def g07(rng, seed):
    return _inverse_spec(rng, (30, 40, 45, 60, 72, 90, 120, 135, 150), list(range(3, 13)), 2, False, False, "")


def g08(rng, seed):
    return _inverse_spec(rng, (25, 35, 50, 75, 80, 100, 105, 110, 140, 160), list(range(4, 16)), 12,
                         rng.random() < 0.3, rng.random() < 0.3, "答案若不是整數，請以最簡分數作答。")


def g09(rng, seed):
    r = rng.randint(4, 12)
    a0 = rng.choice([0, 20, 45, 70, 110, 135])
    fig, extra = _sector_like(r, 90, a0, "segment", "%d cm" % r, right=True)
    area = [(Fraction(r * r, 4), "pi"), (Fraction(-r * r, 2), "")]
    bound = [(Fraction(r, 2), "pi"), (Fraction(r), "sqrt(2)")]
    intro = "如圖，圓 O 的半徑為 %d cm，∠AOB = 90°，陰影為弦 AB 與劣弧 AB 所圍成的弓形。答案請以 %s 與根號表示（鍵盤可輸入 pi、sqrt(2)）。" % (r, PI)
    parts = [_exp("陰影弓形的面積（單位：cm²）", area), _exp("陰影弓形的周界長（劣弧 AB 加弦 AB，單位：cm）", bound)]
    return _S(intro, parts, fig=fig, extra=extra, desc="圓內由弦與劣弧圍成的陰影弓形",
              sol=["面積 = 扇形 - 三角形 OAB = " + _m(_ltx(area)), "周界 = 弧長 + 弦長 = " + _m(_ltx(bound))],
              data={"r": r})


def g10(rng, seed):
    r = rng.randint(4, 12)
    a0 = rng.choice([0, 15, 40, 75, 105, 140])
    fig, extra = _sector_like(r, 60, a0, "segment", "%d cm" % r)
    area = [(Fraction(r * r, 6), "pi"), (Fraction(-r * r, 4), "sqrt(3)")]
    bound = [(Fraction(r, 3), "pi"), (Fraction(r), "")]
    intro = "如圖，圓 O 的半徑為 %d cm，△OAB 是正三角形，陰影為弦 AB 與劣弧 AB 所圍成的弓形。答案請以 %s 與根號表示（鍵盤可輸入 pi、sqrt(3)）。" % (r, PI)
    parts = [_exp("陰影弓形的面積（單位：cm²）", area), _exp("陰影弓形的周界長（劣弧 AB 加弦 AB，單位：cm）", bound)]
    return _S(intro, parts, fig=fig, extra=extra, desc="圓內由弦與劣弧圍成的陰影弓形",
              sol=["面積 = 扇形 - 正三角形 = " + _m(_ltx(area)), "周界 = " + _m(_ltx(bound))], data={"r": r})


def g11(rng, seed):
    R = 5
    on_all = [(3, 4), (4, 3), (5, 0), (0, 5), (-3, 4), (-4, 3), (-5, 0), (0, -5), (3, -4), (4, -3), (-3, -4), (-4, -3)]
    ins_all = [(x, y) for x in range(-4, 5) for y in range(-4, 5) if 0 < x * x + y * y <= 16]
    out_all = [(x, y) for x in range(-7, 8) for y in range(-7, 8) if 30 <= x * x + y * y <= 72]
    ni, no, nu = rng.choice([(1, 2, 2), (2, 1, 2), (2, 2, 1), (1, 1, 3), (3, 1, 1), (1, 3, 1)])
    chosen = ([("in", p) for p in rng.sample(ins_all, ni)] + [("on", p) for p in rng.sample(on_all, no)]
              + [("out", p) for p in rng.sample(out_all, nu)])
    rng.shuffle(chosen)
    names = sorted(rng.sample(list("PQRST"), 5))
    pts = {n: c[1] for n, c in zip(names, chosen)}
    cls = {n: c[0] for n, c in zip(names, chosen)}
    fig = Fig(-7.6, 7.6, -7.6, 7.6, pad=30)
    fig.line((-7.4, 0), (7.4, 0), stroke="#cccccc", width=1)
    fig.line((0, -7.4), (0, 7.4), stroke="#cccccc", width=1)
    fig.circle((0.0, 0.0), R, cid="main-circle")
    fig.pt("O", (0.0, 0.0), off=(-12, 15))
    for n in names:
        fig.pt(n, (float(pts[n][0]), float(pts[n][1])), out=(0.0, 0.0))
    sets = {c: "、".join(n for n in names if cls[n] == c) for c in ("in", "on", "out")}
    coords = "、".join("%s(%d, %d)" % (n, pts[n][0], pts[n][1]) for n in names)
    intro = "平面上有圓 O，圓心 O(0, 0)，半徑為 %d。另有五個點：%s（如圖）。" % (R, coords)
    g1, g2 = "【一】依位置分類", "【二】比較 O 到各點的距離與半徑"
    parts = [_setopts(rng, "在圓內部的點是哪一組？", sets, "in", g1),
             _setopts(rng, "在圓上的點是哪一組？", sets, "on", g1),
             _setopts(rng, "在圓外部的點是哪一組？", sets, "out", g1)]
    opts = ["OX 小於半徑", "OX 等於半徑", "OX 大於半徑"]
    for n in names:
        parts.append(_abcf("點 %s：O 到 %s 的距離 O%s 與半徑 %d 的關係（X 代表該點）" % (n, n, n, R), opts,
                           {"in": 0, "on": 1, "out": 2}[cls[n]], g2))
    extra = {"circle": [0.0, 0.0, float(R)], "draws_circle": True, "on_circle": [n for n in names if cls[n] == "on"],
             "inside": [n for n in names if cls[n] == "in"], "outside": [n for n in names if cls[n] == "out"]}
    return _S(intro, parts, fig=fig, extra=extra, desc="坐標平面上的圓與五個點",
              sol=["用 O 到各點距離的平方與 25 比較。"], data={"R": R, "pts": pts, "cls": cls, "names": names})


def _table_html(col_heads, row_heads, cells):
    h = '<table border="1" cellpadding="6" style="border-collapse:collapse;text-align:center"><thead><tr><th></th>'
    h += "".join("<th>%s</th>" % c for c in col_heads) + "</tr></thead><tbody>"
    for rh, row in zip(row_heads, cells):
        h += "<tr><th>%s</th>" % rh + "".join("<td>%s</td>" % c for c in row) + "</tr>"
    return h + "</tbody></table>"


def _sets_text(idx):
    return "、".join("ℓ%d" % i for i in sorted(idx))


def g12(rng, seed):
    r = rng.choice([3, 4, 5])
    dist = {"tangent": r, "secant": rng.randint(1, r - 1), "disjoint": r + rng.choice([1, 2])}
    kinds = ["tangent", "secant", "disjoint"]
    rng.shuffle(kinds)
    base = rng.choice([0, 10, 20, 30])
    Rf = r + 3.2
    fig = Fig(-Rf, Rf, -Rf, Rf, pad=30)
    fig.circle((0.0, 0.0), r, cid="main-circle")
    lines = {}
    for i, k in enumerate(kinds):
        d = float(dist[k])
        phi = math.radians(base + 90 + 120 * i)
        n = (math.cos(phi), math.sin(phi))
        t = (-math.sin(phi), math.cos(phi))
        L = math.sqrt(Rf * Rf - d * d)
        p = (d * n[0], d * n[1])
        e1 = (p[0] - L * t[0], p[1] - L * t[1])
        e2 = (p[0] + L * t[0], p[1] + L * t[1])
        fig.line(e1, e2, width=2.0)
        lines["l%d" % (i + 1)] = [list(e1), list(e2)]
        fig.pt("ℓ%d" % (i + 1), e2, out=(0.0, 0.0), dot=False)
    fig.pt("O", (0.0, 0.0), off=(-12, 15))
    fig.pt("P", _pol(r, base + 150), out=(0.0, 0.0))
    cnt = {"tangent": 1, "secant": 2, "disjoint": 0}
    G1, G2, G3 = "【一】三條直線與圓的交點個數", "【二】切線與割線", "【三】圓心到直線的距離"
    G4 = "【四】完成下表（共 2 列 3 欄；d 為圓心 O 到直線的距離，r 為圓的半徑）"
    G5 = "【五】在圓上一點作切線"
    parts = [_num("ℓ%d 與圓的交點個數" % (i + 1), cnt[k], G1) for i, k in enumerate(kinds)]
    lab = ["ℓ1", "ℓ2", "ℓ3"]
    parts.append(_abcf("與圓相切的直線是哪一條？", lab, kinds.index("tangent"), G2))
    parts.append(_abcf("與圓相交於兩點的直線（割線）是哪一條？", lab, kinds.index("secant"), G2))
    order = sorted(range(3), key=lambda i: dist[kinds[i]])
    fmt = lambda p: _m(" \\lt ".join("d_%d" % (i + 1) for i in p))
    others = [p for p in itertools.permutations(range(3)) if list(p) != order]
    wr = rng.sample(others, 2)
    opts = [fmt(order), fmt(wr[0]), fmt(wr[1])]
    rng.shuffle(opts)
    parts.append(_abcf("設 d_k 為 O 到 ℓk 的距離，由小到大的正確排列是哪一個？", opts, opts.index(fmt(order)), G3))
    types = ["disjoint", "tangent", "secant"]
    rng.shuffle(types)
    tname = {"disjoint": "相離", "tangent": "相切", "secant": "相交"}
    rel = {"disjoint": "gt", "tangent": "eq", "secant": "lt"}
    relt = {"lt": _m("d \\lt r"), "eq": _m("d = r"), "gt": _m("d \\gt r")}
    rels = ["lt", "eq", "gt"]
    rng.shuffle(rels)
    ropts = [relt[x] for x in rels]
    for c, ty in enumerate(types):
        parts.append(_num("表格第 1 列第 %d 欄（%s）：交點個數" % (c + 1, tname[ty]), cnt[ty], G4, hide=True))
    for c, ty in enumerate(types):
        parts.append(_abcf("表格第 2 列第 %d 欄（%s）：d 與 r 的關係" % (c + 1, tname[ty]), ropts,
                           rels.index(rel[ty]), G4, hide=True))
    cells = [["第 %d 格" % (7 + c) for c in range(3)], ["第 %d 格" % (10 + c) for c in range(3)]]
    html = _table_html([tname[t] for t in types], ["交點個數", "d 與 r 的關係"], cells)
    legend = "第 2 列的選項：" + "　".join("(%s) %s" % (L, t) for L, t in zip("ABC", ropts))
    table = {"rows": 2, "columns": 3, "column_headers": [tname[t] for t in types],
             "row_headers": ["交點個數", "d 與 r 的關係"],
             "cells": [["part_7", "part_8", "part_9"], ["part_10", "part_11", "part_12"]]}
    good = "連接 OP，過 P 作 OP 的垂線"
    bad = ["連接 OP，過 P 作與 OP 平行的直線", "以 P 為圓心、OP 為半徑畫弧交圓於兩點，連接這兩點的直線"]
    parts.append(_abc(rng, "要作出圓在點 P 的切線，下列哪一個作法正確？（O 為圓心）", good, bad, G5))
    return _S("如圖，O 為圓心，ℓ1、ℓ2、ℓ3 為三條直線，P 為圓上一點。", parts, fig=fig,
              extra={"circle": [0.0, 0.0, float(r)], "draws_circle": True, "lines": lines, "on_circle": ["P"]},
              desc="一個圓與三條直線", sol=["比較 O 到直線的距離 d 與半徑 r。"],
              blocks={G4: html + "\n" + legend}, table=table,
              data={"r": r, "kinds": kinds, "types": types, "rels": rels})


def g13(rng, seed):
    D = rng.randint(7, 20)
    r = Fraction(D, 2)
    kinds = ["tangent", "secant", "disjoint", rng.choice(["tangent", "secant", "disjoint"])]
    rng.shuffle(kinds)
    dists = []
    for k in kinds:
        if k == "tangent":
            dists.append(r)
        elif k == "secant":
            dists.append(Fraction(rng.randint(1, D - 1), 2))
        else:
            dists.append(r + Fraction(rng.randint(1, 6), 2))
    cnt = {"tangent": 1, "secant": 2, "disjoint": 0}
    ds = "、".join(_dec(d) for d in dists)
    intro = "圓 O 的直徑為 %d cm。圓心 O 到四條直線 ℓ1、ℓ2、ℓ3、ℓ4 的距離依序為 %s（單位：cm）。" % (D, ds)
    parts = [_num("ℓ%d 與圓的交點個數" % (i + 1), cnt[k]) for i, k in enumerate(kinds)]
    sets = {c: _sets_text([i + 1 for i, k in enumerate(kinds) if k == c]) for c in ("tangent", "secant", "disjoint")}
    parts.append(_setopts(rng, "與圓相切的直線是哪一組？", sets, "tangent"))
    parts.append(_setopts(rng, "與圓相交於兩點（割線）的直線是哪一組？", sets, "secant"))
    return _S(intro, parts, sol=["半徑 = 直徑 ÷ 2；距離等於半徑相切，小於半徑割線，大於半徑相離。"],
              data={"D": D, "dists": dists, "kinds": kinds})


def g14(rng, seed):
    s = rng.choice([2, 3, 4])
    k, m = rng.choice([(3, 1), (2, 1), (2, 2), (4, 1), (4, 2), (1, 1), (1, 2), (1, 3), (5, 1), (5, 2), (5, 3)])
    r = m * s
    ys = {i: float((k - i) * s) for i in range(1, 6)}
    W = max(r * 1.15, 2.2 * s)
    ymax = max(ys[1], r) + 0.35 * s
    ymin = min(ys[5], -r) - 0.35 * s
    fig = Fig(-W - 0.1 * s, W + 0.1 * s, ymin, ymax, pad=34)
    fig.circle((0.0, 0.0), r, cid="main-circle")
    lines = {}
    for i in range(1, 6):
        fig.line((-W, ys[i]), (W, ys[i]))
        fig.label((-W, ys[i]), "ℓ%d" % i, off=(-16, 0))
        lines["l%d" % i] = [[-W, ys[i]], [W, ys[i]]]
    fig.pt("O", (0.0, 0.0), off=(12, -12))
    cls = {}
    for i in range(1, 6):
        d = abs(i - k) * s
        cls[i] = "secant" if d < r else ("tangent" if d == r else "disjoint")
    sets = {c: _sets_text([i for i in cls if cls[i] == c]) for c in ("disjoint", "tangent", "secant")}
    intro = "如圖，ℓ1～ℓ5 是五條互相平行的直線，相鄰兩直線的距離都是 %d cm。圓 O 的圓心 O 在直線 ℓ%d 上，半徑為 %d cm。" % (s, k, r)
    parts = [_setopts(rng, "與圓不相交（相離）的直線是哪一組？", sets, "disjoint"),
             _setopts(rng, "與圓相切的直線是哪一組？", sets, "tangent"),
             _setopts(rng, "與圓相交於兩點的直線是哪一組？", sets, "secant")]
    return _S(intro, parts, fig=fig,
              extra={"circle": [0.0, 0.0, float(r)], "draws_circle": True, "lines": lines},
              desc="五條平行線與一個圓", sol=["各直線到 O 的距離為 0、s、2s…，與半徑比較。"],
              data={"s": s, "k": k, "r": r, "cls": cls})


def _tan_names_spec(rng, r, t, d, rot, names, labels, intro, parts, sol):
    fig, extra = _tangent_fig(r, d, t, rot, names, labels)
    return _S(intro, parts, fig=fig, extra=extra, desc="圓與其外一點的切線", sol=sol, data={"r": r, "t": t, "d": d})


def g15(rng, seed):
    r, t, d = _pick_tri(rng)
    return _tan_names_spec(rng, r, t, d, 0, ("O", "P", "T"), ("%d cm" % r, "%d cm" % d, "?"),
                           "如圖，圓 O 的半徑為 %d cm，P 為圓外一點，OP = %d cm，PT 切圓於 T。" % (r, d),
                           [_num("切線段 PT 的長度（單位：cm）", t)], ["PT² = OP² - OT²，OT ⟂ PT。"])


def g16(rng, seed):
    r, t, d = _pick_tri(rng)
    return _tan_names_spec(rng, r, t, d, 0, ("O", "P", "T"), ("?", "%d cm" % d, "%d cm" % t),
                           "如圖，P 為圓 O 外一點，PT 切圓於 T，PT = %d cm，OP = %d cm。" % (t, d),
                           [_num("圓 O 的半徑（單位：cm）", r)], ["OT² = OP² - PT²。"])


def g17(rng, seed):
    r, t, d = _pick_tri(rng)
    fig, extra = _two_tan_fig(r, d, t, {"r": "%d" % r, "d": "%d" % d})
    c = Fraction(2 * r * t, d)
    intro = "如圖，圓 O 的半徑為 %d cm，P 為圓外一點，OP = %d cm，PA、PB 為圓的兩條切線，A、B 為切點。答案可用最簡分數或小數。" % (r, d)
    parts = [_num("四邊形 OAPB 的周長（單位：cm）", 2 * r + 2 * t), _num("弦 AB 的長度（單位：cm）", c)]
    return _S(intro, parts, fig=fig, extra=extra, desc="圓與兩條切線", sol=["PA = PB = " + str(t), "AB = 2·r·PA÷OP"],
              data={"r": r, "t": t, "d": d})


def g18(rng, seed):
    r, t, d = _pick_tri(rng)
    fig, extra = _two_tan_fig(r, d, t, {"r": "%d" % r, "t": "%d" % t})
    intro = "如圖，圓 O 的半徑為 %d cm，PA、PB 為兩條切線，A、B 為切點，PA = PB = %d cm。答案可用最簡分數或小數。" % (r, t)
    parts = [_num("圓心 O 到 P 的距離 OP（單位：cm）", d), _num("弦 AB 的長度（單位：cm）", Fraction(2 * r * t, d))]
    return _S(intro, parts, fig=fig, extra=extra, desc="圓與兩條切線", sol=["OP² = OA² + PA²"],
              data={"r": r, "t": t, "d": d})


def g19(rng, seed):
    R = 3.0
    a1 = rng.choice([20, 30, 40])
    span = rng.choice([120, 130, 140, 150])
    angs = [a1, a1 + 0.3 * span, a1 + 0.65 * span, a1 + span]
    names = ["A", "B", "C", "D"]
    pts = {n: _pol(R, a) for n, a in zip(names, angs)}
    samp = [_pol(R, a1 + span * i / 20.0) for i in range(21)]
    xs = [p[0] for p in samp]
    ys = [p[1] for p in samp]
    fig = Fig(min(xs), max(xs), min(ys), max(ys), pad=36)
    (x1, y1), cmd = fig.arc_pts((0.0, 0.0), R, a1, a1 + span)
    fig.path("M %s %s %s" % (_f(x1), _f(y1), cmd), fill="none", width=2.4)
    fig.line(pts["A"], pts["B"], dash="5 4", width=1.6)
    fig.line(pts["C"], pts["D"], dash="5 4", width=1.6)
    for n in names:
        fig.pt(n, pts[n], out=(0.0, 0.0))
    G = "【尋找圓心】"
    parts = [_abc(rng, "已知一段圓弧（圓心未標出）。要找出這段弧所在圓的圓心，第一步應如何取弦？",
                  "在弧上任取兩條不平行的弦（例如弦 AB 與弦 CD）",
                  ["在弧上任取兩條互相平行的弦", "只取弧上的一條弦即可"], G),
             _abc(rng, "接著應如何作圖才能得到圓心？",
                  "分別作這兩條弦的垂直平分線，兩條垂直平分線的交點就是圓心",
                  ["分別作這兩條弦的垂直平分線，取它們與弧的交點作為圓心", "連接兩條弦的中點，連線的中點就是圓心"], G)]
    return _S("如圖為一段圓弧，點 A、B、C、D 在弧上。作圖題可在紙上用圓規與直尺手寫作答，手寫部分不自動批改；此處請選出正確步驟。",
              parts, fig=fig,
              extra={"circle": [0.0, 0.0, R], "draws_circle": False, "hidden_center": True, "on_circle": names},
              desc="一段圓弧與弧上四點", sol=["弦的垂直平分線必通過圓心。"], data={"pts": pts})


def g20(rng, seed):
    r, h, d = rng.choice(_CH)
    sgn = rng.choice([1, -1])
    fig, extra = _chord_fig(r, d, h, sgn, lab_om="%d cm" % d, lab_r="%d cm" % r)
    intro = "如圖，圓 O 的半徑為 %d cm，弦 AB 與圓心 O 的距離 OM = %d cm，OM ⟂ AB，M 為垂足。" % (r, d)
    parts = [_num("AM 的長度（單位：cm）", h), _num("弦 AB 的長度（單位：cm）", 2 * h)]
    return _S(intro, parts, fig=fig, extra=extra, desc="圓內的弦與圓心到弦的垂線",
              sol=["AM² = OA² - OM²，AB = 2AM"], data={"r": r, "h": h, "d": d, "sgn": sgn})


def g21(rng, seed):
    r, h, d = rng.choice(_CH)
    sgn = rng.choice([1, -1])
    fig, extra = _chord_fig(r, d, h, sgn, lab_om="?", lab_ab="%d cm" % (2 * h), lab_r="%d cm" % r, shade=True)
    intro = "如圖，圓 O 的半徑為 %d cm，弦 AB = %d cm，OM ⟂ AB，M 為垂足。" % (r, 2 * h)
    parts = [_num("圓心 O 到弦 AB 的距離 OM（單位：cm）", d), _num("直角三角形 OMB 的面積（單位：cm²）", Fraction(h * d, 2))]
    return _S(intro, parts, fig=fig, extra=extra, desc="圓內的弦與陰影直角三角形",
              sol=["MB = AB ÷ 2，OM² = OB² - MB²"], data={"r": r, "h": h, "d": d, "sgn": sgn})


def g22(rng, seed):
    while True:
        h, d1, d2 = rng.randint(2, 9), rng.randint(1, 8), rng.randint(1, 9)
        M = h * h + d1 * d1 - d2 * d2
        if d2 != d1 and M > 0 and math.isqrt(M) ** 2 != M:
            break
    a, b = _simp_sqrt(M)
    r = math.sqrt(h * h + d1 * d1)
    q = math.sqrt(M)
    fig = Fig(-r, r, -r, r)
    fig.circle((0.0, 0.0), r, cid="main-circle")
    A, B, C, D = (-float(h), float(d1)), (float(h), float(d1)), (-q, -float(d2)), (q, -float(d2))
    Mm, Nn = (0.0, float(d1)), (0.0, -float(d2))
    fig.line(A, B, width=2.4)
    fig.line(C, D, width=2.4)
    fig.line(Mm, Nn)
    fig.right_angle(Mm, (0.0, 0.0), B)
    fig.right_angle(Nn, (0.0, 0.0), D)
    fig.pt("O", (0.0, 0.0), off=(-12, 4))
    for n, p in (("A", A), ("B", B), ("C", C), ("D", D)):
        fig.pt(n, p, out=(0.0, 0.0))
    fig.pt("M", Mm, off=(11, -12))
    fig.pt("N", Nn, off=(11, 14))
    fig.seglabel(A, B, "%d cm" % (2 * h), ref=(0.0, 100.0), t=0.25)
    fig.seglabel((0.0, 0.0), Mm, "%d cm" % d1, ref=A, t=0.5)
    fig.seglabel((0.0, 0.0), Nn, "%d cm" % d2, ref=C, t=0.5)
    intro = "如圖，圓 O 中，弦 AB = %d cm，O 到 AB 的距離為 %d cm；弦 CD 與圓心 O 的距離為 %d cm（OM ⟂ AB，ON ⟂ CD）。請以最簡根式表示答案。" % (2 * h, d1, d2)
    ans = [(Fraction(2 * a), "sqrt(%d)" % b)]
    return _S(intro, [_exp("弦 CD 的長度（單位：cm）", ans)], fig=fig,
              extra={"circle": [0.0, 0.0, r], "draws_circle": True, "on_circle": ["A", "B", "C", "D"],
                     "perp": [["M", "O", "B"], ["N", "O", "D"]], "midpoints": [["M", "A", "B"], ["N", "C", "D"]]},
              desc="圓內兩條弦與圓心到弦的垂線", sol=["r² = %d，CD = 2√(r² - %d²)" % (h * h + d1 * d1, d2)],
              data={"h": h, "d1": d1, "d2": d2, "M": M})


def g23(rng, seed):
    combos = [(r, h1, d1, h2, d2) for (r, h1, d1) in _CH for (rr, h2, d2) in _CH
              if rr == r and (h1, d1) != (h2, d2)]
    r, h1, d1, h2, d2 = rng.choice(combos)
    O = (0.0, 0.0)
    A, B, C, D = (-float(h1), float(d1)), (float(h1), float(d1)), (-float(h2), float(d2)), (float(h2), float(d2))
    M, N = (0.0, float(d1)), (0.0, float(d2))
    fig = Fig(-r, r, -r, r)
    fig.circle(O, r, cid="main-circle")
    fig.line(A, B, width=2.4)
    fig.line(C, D, width=2.4)
    far = N if d2 > d1 else M
    fig.line(O, far)
    fig.right_angle(M, O, B)
    fig.right_angle(N, O, D)
    fig.pt("O", O, off=(-12, 15))
    for n, p in (("A", A), ("B", B), ("C", C), ("D", D)):
        fig.pt(n, p, out=O)
    fig.pt("M", M, off=(11, 14 if d1 > d2 else -13))
    fig.pt("N", N, off=(11, 14 if d2 > d1 else -13))
    fig.seglabel(A, B, "%d cm" % (2 * h1), ref=O, t=0.2)
    fig.seglabel(C, D, "%d cm" % (2 * h2), ref=O, t=0.2)
    fig.seglabel(O, M, "%d cm" % d1, ref=A, t=0.5) if d1 < d2 or True else None
    intro = ("如圖，圓 O 中，AB ∥ CD，且兩弦在圓心 O 的同一側，兩弦的中點 M、N 與圓心 O 在同一條直線上。"
             "AB = %d cm，CD = %d cm，O 到 AB 的距離 OM = %d cm。" % (2 * h1, 2 * h2, d1))
    return _S(intro, [_num("兩弦 AB 與 CD 之間的距離（單位：cm）", abs(d1 - d2))], fig=fig,
              extra={"circle": [0.0, 0.0, float(r)], "draws_circle": True, "on_circle": ["A", "B", "C", "D"],
                     "perp": [["M", "O", "B"], ["N", "O", "D"]], "collinear": [["O", "M", "N"]]},
              desc="圓內兩條平行弦", sol=["r² = OM² + AM²，ON² = r² - CN²，距離 = |OM - ON|"],
              data={"r": r, "h1": h1, "d1": d1, "h2": h2, "d2": d2})


def g24(rng, seed):
    r = rng.choice([5, 10, 13, 15, 17, 20, 25])
    c1, c2 = rng.sample(list(range(4, 2 * r - 1, 2)), 2)
    d1sq = Fraction(r * r) - Fraction(c1, 2) ** 2
    d2sq = Fraction(r * r) - Fraction(c2, 2) ** 2
    true_rel = "less" if d1sq < d2sq else "greater"
    truth = seed % 2 == 0
    claim = true_rel if truth else ("greater" if true_rel == "less" else "less")
    word = {"less": "小於", "greater": "大於"}[claim]
    st = ("圓 O 與圓 O′ 是兩個半徑都為 %d cm 的圓。圓 O 中有一弦 AB = %d cm，圓 O′ 中有一弦 CD = %d cm。"
          "小明說：「O 到 AB 的距離%s O′ 到 CD 的距離。」小明的說法正確嗎？" % (r, c1, c2, word))
    G = "【判斷與理由】"
    good = "兩圓半徑相同，d² = r² - (弦長÷2)²，弦越長，圓心到弦的距離越短"
    parts = [_yn(st, truth, G),
             _abc(rng, "判斷這個說法時，應根據下列哪一個理由？", good,
                  ["弦越長，圓心到弦的距離越長", "兩圓的圓心位置不同，所以無法比較"], G)]
    return _S("請判斷下面的說法。", parts, sol=["半徑相同時，弦越長，圓心到弦的距離越短。"],
              data={"r": r, "c1": c1, "c2": c2, "claim": claim, "truth": truth})


def g25(rng, seed):
    r, e, a = rng.choice(_CH)
    O = (0.0, 0.0)
    A, B = (-float(a), -float(e)), (float(a), -float(e))
    T, E = (0.0, float(r)), (0.0, -float(e))
    fig = Fig(-r, r, -e, r, pad=38)
    b_ang = math.degrees(math.atan2(-e, a))
    a_ang = math.degrees(math.atan2(-e, -a)) + 360.0
    (x1, y1), cmd = fig.arc_pts(O, r, b_ang, a_ang)
    fig.path("M %s %s %s Z" % (_f(x1), _f(y1), cmd), fill="#e8f1fb", width=2.6)
    fig.line((-r * 1.05, -float(e)), (r * 1.05, -float(e)), stroke="#555555", width=2.4)
    fig.line(E, T, dash="5 4", width=1.6)
    fig.pt("A", A, off=(-12, 14))
    fig.pt("B", B, off=(12, 14))
    fig.pt("T", T, show=False)
    fig.pt("E", E, show=False)
    fig.seglabel(E, T, "%d m" % (r + e), ref=B, t=0.5)
    fig.seglabel(A, B, "%d m" % (2 * a), ref=T, t=0.5)
    intro = "如圖，某隧道的截面是圓的一部分（頂部圓弧比半圓大）。路面 AB 寬 %d m，隧道最高點到路面的高度為 %d m。" % (2 * a, r + e)
    return _S(intro, [_num("此圓的半徑（單位：m）", r)], fig=fig,
              extra={"circle": [0.0, 0.0, float(r)], "draws_circle": False, "on_circle": ["A", "B", "T"]},
              desc="隧道截面：圓弧與水平路面", sol=["r = (h² + (w÷2)²) ÷ (2h)"],
              data={"r": r, "h": r + e, "w": 2 * a})


def g26(rng, seed):
    r, e, a = rng.choice(_CH)
    O = (0.0, 0.0)
    A, B = (-float(a), -float(e)), (float(a), -float(e))
    Bt, E = (0.0, -float(r)), (0.0, -float(e))
    fig = Fig(-r, r, -r, r, pad=38)
    fig.circle(O, r, cid="main-circle")
    fig.line(A, B, width=2.6)
    fig.line(E, Bt, dash="5 4", width=1.6)
    fig.pt("A", A, off=(-12, -12))
    fig.pt("B", B, off=(12, -12))
    fig.pt("Bt", Bt, show=False)
    fig.pt("E", E, show=False)
    fig.seglabel(E, Bt, "%d m" % (r - e), ref=B, t=0.5)
    fig.seglabel(A, B, "%d m" % (2 * a), ref=Bt, t=0.5)
    intro = "如圖，某圓形管道的橫截面中，水平地板 AB 寬 %d m，地板在圓心的下方，地板到管道最低處的高度為 %d m。" % (2 * a, r - e)
    return _S(intro, [_num("管道截面圓的半徑（單位：m）", r)], fig=fig,
              extra={"circle": [0.0, 0.0, float(r)], "draws_circle": True, "on_circle": ["A", "B", "Bt"]},
              desc="圓形管道截面與水平地板", sol=["r = (h² + (w÷2)²) ÷ (2h)"],
              data={"r": r, "h": r - e, "w": 2 * a})


def g27(rng, seed):
    r = rng.randint(3, 15)
    th = rng.choice([20, 30, 40, 45, 60, 72, 90, 100, 120, 135, 150])
    true = Fraction(r * th, 180)
    truth = seed % 2 == 0
    if truth:
        x = true
    else:
        x = rng.choice([c for c in (Fraction(r * th, 360), Fraction(r * th, 90), Fraction(r * r * th, 360)) if c != true])
    xt = _m(_ltx([(x, "pi")]))
    st = "半徑為 %d cm、圓心角為 %d° 的弧，弧長為 %s cm。這個說法正確嗎？" % (r, th, xt)
    return _S("請判斷下面的說法。", [_yn(st, truth)], sol=["弧長 = " + _m(_ltx([(true, "pi")]))],
              data={"r": r, "theta": th, "x": x, "truth": truth})


def g28(rng, seed):
    pos = rng.choice(["內部", "圓上", "外部"])
    correct = {"內部": "gt", "圓上": "eq", "外部": "lt"}[pos]
    d = Fraction(rng.randint(4, 40), 2)
    truth = seed % 2 == 0
    claim = correct if truth else rng.choice([c for c in ("gt", "eq", "lt") if c != correct])
    sym = {"gt": "\\gt", "eq": "=", "lt": "\\lt"}[claim]
    st = "已知點 P 在圓 O 的%s，且 OP = %s cm，所以圓 O 的半徑 r 滿足 %s。這個推論正確嗎？" % (
        pos, _dec(d), _m("r %s %s" % (sym, _tex(d))))
    return _S("請判斷下面的推論。", [_yn(st, truth)], sol=["點在圓內：OP 小於 r；圓上：OP 等於 r；圓外：OP 大於 r。"],
              data={"pos": pos, "d": d, "claim": claim, "truth": truth})


def g29(rng, seed):
    r, t = rng.randint(3, 12), rng.randint(2, 12)
    truth = seed % 2 == 0
    good = [("gt", "OQ 大於 OT"), ("sqrt", "OQ = √(%d)" % (r * r + t * t))]
    bad = [("lt", "OQ 小於 OT"), ("eq", "OQ 等於 OT"), ("sum", "OQ = %d" % (r + t))]
    kind, txt = rng.choice(good if truth else bad)
    st = "直線 L 切圓 O 於 T，圓半徑 OT = %d cm，Q 是 L 上異於 T 的一點，TQ = %d cm。有人說：「%s」。這個說法正確嗎？" % (r, t, txt)
    return _S("請判斷下面的說法。", [_yn(st, truth)], sol=["OQ² = OT² + TQ²，所以 OQ > OT。"],
              data={"r": r, "t": t, "kind": kind, "truth": truth})


def g30(rng, seed):
    r, t, d = _pick_tri(rng)
    truth = seed % 2 == 0
    if truth:
        x = t
    else:
        x = rng.choice([c for c in (d - r, t + 1, t - 1, d + r) if c > 0 and c != t])
    fig, extra = _tangent_fig(r, d, t, 0, ("O", "P", "T"), ("%d cm" % r, "%d cm" % d, ""))
    st = "圓 O 的半徑為 %d cm，P 為圓外一點，OP = %d cm，PT 切圓於 T。有人說 PT = %d cm。這個說法正確嗎？" % (r, d, x)
    return _S("請判斷下面的說法。", [_yn(st, truth)], fig=fig, extra=extra, desc="圓與其外一點的切線",
              sol=["PT = √(OP² - OT²) = %d" % t], data={"r": r, "d": d, "x": x, "truth": truth})


def g31(rng, seed):
    want = seed % 2 == 0
    if want:
        pool = [(x, y) for x in _CH for y in _CH if x[0] == y[0] and x[1] > y[1]]
    else:
        pool = [(x, y) for x in _CH for y in _CH if x[0] != y[0] and x[1] > y[1] and x[2] > y[2]]
    (r1, h1, d1), (r2, h2, d2) = rng.choice(pool)
    truth = (r1 * r1 - h1 * h1) < (r2 * r2 - h2 * h2)
    if r1 == r2:
        cond = "兩圓的半徑都是 %d cm" % r1
    else:
        cond = "圓 O₁ 的半徑為 %d cm，圓 O₂ 的半徑為 %d cm" % (r1, r2)
    st = ("%s。圓 O₁ 中有一弦 AB = %d cm，圓 O₂ 中有一弦 CD = %d cm。小華說：「因為 AB 比 CD 長，所以 O₁ 到 AB 的距離一定比 O₂ 到 CD 的距離短。」"
          "小華的說法正確嗎？" % (cond, 2 * h1, 2 * h2))
    return _S("請判斷下面的說法。", [_yn(st, truth)], sol=["只有在半徑相同時，弦越長距離才越短；半徑不同需分別計算。"],
              data={"r1": r1, "h1": h1, "r2": r2, "h2": h2, "truth": truth})


def g32(rng, seed):
    r = rng.randint(3, 15)
    th = rng.choice([36, 45, 50, 60, 72, 75, 80, 100, 120, 135, 144, 150, 160])
    arc, area = _sector_parts(r, th)
    intro = "一個扇形的半徑為 %d cm，圓心角為 %d°。答案請以含 %s 的最簡式表示（鍵盤可輸入 pi）。" % (r, th, PI)
    parts = [_exp("扇形的面積（單位：cm²）", [(area, "pi")]), _exp("扇形的劣弧弧長（單位：cm）", [(arc, "pi")])]
    return _S(intro, parts, sol=["面積 " + _m(_ltx([(area, "pi")])), "弧長 " + _m(_ltx([(arc, "pi")]))],
              data={"r": r, "theta": th})


def g33(rng, seed):
    th = rng.choice([60, 90, 120])
    r = rng.choice([4, 6, 8, 10, 12])
    a0 = rng.choice([0, 25, 50, 80, 115])
    fig, extra = _sector_like(r, th, a0, "segment", "%d cm" % r, right=(th == 90))
    sector = Fraction(r * r * th, 360)
    if th == 90:
        tri = Fraction(r * r, 2)
        tri_txt = "%d cm²" % tri
        ans = [(sector, "pi"), (-tri, "")]
    else:
        c = Fraction(r * r, 4)
        tri_txt = "%d√3 cm²" % c
        ans = [(sector, "pi"), (-c, "sqrt(3)")]
    intro = ("如圖，圓 O 的半徑為 %d cm，∠AOB = %d°，△OAB 的面積為 %s。陰影為弦 AB 與劣弧 AB 所圍成的弓形。"
             "答案請以 %s 與根號表示（鍵盤可輸入 pi、sqrt(3)）。" % (r, th, tri_txt, PI))
    return _S(intro, [_exp("陰影弓形的面積（單位：cm²）", ans)], fig=fig, extra=extra, desc="圓內由弦與劣弧圍成的陰影弓形",
              sol=["弓形面積 = 扇形面積 - 三角形面積 = " + _m(_ltx(ans))], data={"r": r, "theta": th, "tri": tri_txt})


def g34(rng, seed):
    phi = rng.choice([40, 50, 60, 70, 80, 100, 110, 120, 130, 140])
    r = 3.0
    alpha = 90 - phi / 2.0
    d = r / math.cos(math.radians(alpha))
    O, P = (0.0, 0.0), (d, 0.0)
    A = (r * math.cos(math.radians(alpha)), r * math.sin(math.radians(alpha)))
    B = (A[0], -A[1])
    fig = Fig(-r, d, -r, r)
    fig.circle(O, r, cid="main-circle")
    for p, q in ((O, A), (O, B), (P, A), (P, B)):
        fig.line(p, q)
    fig.right_angle(A, O, P)
    fig.right_angle(B, O, P)
    lp = fig.angle_arc(P, A, B, r=26)
    fig.text("%d°" % phi, lp[0] - 8, lp[1])
    lo = fig.angle_arc(O, A, B, r=18)
    fig.text("?", lo[0], lo[1])
    fig.pt("O", O, off=(-12, 15))
    fig.pt("P", P, out=O)
    fig.pt("A", A, out=O)
    fig.pt("B", B, out=O)
    intro = "如圖，PA、PB 為圓 O 的兩條切線，A、B 為切點，∠APB = %d°。" % phi
    return _S(intro, [_num("圓心角 ∠AOB 的度數（單位：度）", 180 - phi)], fig=fig,
              extra={"circle": [0.0, 0.0, r], "draws_circle": True, "on_circle": ["A", "B"],
                     "perp": [["A", "O", "P"], ["B", "O", "P"]], "angles": [["P", "A", "B", float(phi)]]},
              desc="圓與兩條切線的夾角", sol=["四邊形 OAPB 中 ∠A = ∠B = 90°，內角和 360°。"], data={"phi": phi})


def g35(rng, seed):
    r, t, d = _pick_tri(rng)
    rot = rng.choice([30, 100, 150, 210, 260, 330])
    return _tan_names_spec(rng, r, t, d, rot, ("O", "Q", "A"), ("%d cm" % r, "%d cm" % d, "?"),
                           "如圖，圓 O 的半徑為 %d cm，Q 為圓外一點，OQ = %d cm，QA 切圓於 A。" % (r, d),
                           [_num("切線段 QA 的長度（單位：cm）", t)], ["QA² = OQ² - OA²"])


def g36(rng, seed):
    r, h, d = rng.choice(_CH)
    sgn = rng.choice([1, -1])
    fig, extra = _chord_fig(r, d, h, sgn, lab_om="?", lab_ab="%d cm" % (2 * h))
    intro = "圓 O 的面積為 %s cm²，弦 AB = %d cm，OM ⟂ AB，M 為垂足（如圖）。" % (_m("%d\\pi" % (r * r)), 2 * h)
    return _S(intro, [_num("圓心 O 到弦 AB 的距離 OM（單位：cm）", d)], fig=fig, extra=extra,
              desc="圓內的弦與圓心到弦的垂線", sol=["先由 πr² 求 r，再用 OM² = r² - (AB÷2)²。"],
              data={"k": r * r, "h": h, "d": d, "sgn": sgn})


def g37(rng, seed):
    cand = [(r, a1, e1, a2, e2) for (r, a1, e1) in _CH for (rr, a2, e2) in _CH
            if rr == r and e2 < e1 and (e1 - e2) >= 0.15 * r]
    r, a1, e1, a2, e2 = rng.choice(cand)
    h1, h2 = r - e1, r - e2
    O = (0.0, 0.0)
    fig = Fig(-r, r, -r, r, pad=38)
    fig.circle(O, r, cid="main-circle")
    ang_a = math.degrees(math.atan2(-e1, -a1)) + 360.0
    ang_b = math.degrees(math.atan2(-e1, a1)) + 360.0
    (x1, y1), cmd = fig.arc_pts(O, r, ang_a, ang_b)
    fig.path("M %s %s %s Z" % (_f(x1), _f(y1), cmd), fill="#cfe3f7", width=2.0)
    C, D = (-float(a2), -float(e2)), (float(a2), -float(e2))
    fig.line(C, D, stroke="#c0392b", dash="6 4", width=1.8)
    fig.pt("A", (-float(a1), -float(e1)), off=(-12, 14))
    fig.pt("B", (float(a1), -float(e1)), off=(12, 14))
    fig.pt("C", C, off=(-12, -12))
    fig.pt("D", D, off=(12, -12))
    fig.label((0.0, -float(e1)), "水面寬 %d cm" % (2 * a1), off=(0, -10), size=13)
    fig.label((0.0, -float(e2)), "新水位：水深 %d cm" % h2, off=(0, -10), size=13)
    fig.label((0.0, -float(r)), "原水深 %d cm" % h1, off=(0, 18), size=13)
    intro = ("如圖，圓形排水管的橫截面中，水深 %d cm 時水面寬 %d cm（水位在圓心下方）。"
             "當水深上升到 %d cm（仍在圓心下方）時，水面寬為多少？" % (h1, 2 * a1, h2))
    return _S(intro, [_num("新水位的水面寬 CD（單位：cm）", 2 * a2)], fig=fig,
              extra={"circle": [0.0, 0.0, float(r)], "draws_circle": True, "on_circle": ["A", "B", "C", "D"]},
              desc="圓形排水管截面與兩個水位", sol=["先求 r = (h² + (w÷2)²) ÷ (2h)，再算新水位的半寬。"],
              data={"h1": h1, "w1": 2 * a1, "h2": h2, "r": r})


def g38(rng, seed):
    pool = [(r, h1, d1, h2, d2) for (r, h1, d1) in _CH for (rr, h2, d2) in _CH if rr == r and h1 > h2]
    r, h1, d1, h2, d2 = rng.choice(pool)
    err1, err2 = seed % 2 == 0, (seed // 2) % 2 == 0
    O = (0.0, 0.0)
    A, B, C, D = (-float(h1), float(d1)), (float(h1), float(d1)), (-float(h2), -float(d2)), (float(h2), -float(d2))
    M, N = (0.0, float(d1)), (0.0, -float(d2))
    fig = Fig(-r, r, -r, r)
    fig.circle(O, r, cid="main-circle")
    fig.line(A, B, width=2.4)
    fig.line(C, D, width=2.4)
    fig.line(M, N)
    fig.right_angle(M, O, B)
    fig.right_angle(N, O, D)
    fig.pt("O", O, off=(-12, 4))
    for n, p in (("A", A), ("B", B), ("C", C), ("D", D)):
        fig.pt(n, p, out=O)
    fig.pt("M", M, off=(11, -12))
    fig.pt("N", N, off=(11, 14))
    c1 = rng.choice(["＞", "＝"]) if err1 else "＜"
    s2 = rng.choice(["＞", "＜"]) if err2 else "＝"
    intro = ("如圖，圓 O 的半徑為 %d cm，弦 AB = %d cm，弦 CD = %d cm，OM ⟂ AB，ON ⟂ CD，M、N 為垂足。" % (r, 2 * h1, 2 * h2))
    G1, G2 = "【一】弦長與距離的大小", "【二】平方和的大小"
    r1 = "半徑固定時，d² = r² - (弦長÷2)²，弦越長，圓心到弦的距離越短"
    r2 = "每一組的 (弦長÷2)² + (圓心到弦的距離)² 都等於 r²（畢氏定理）"
    parts = [_yn("小明說：「因為 AB＞CD，所以 OM %s ON。」這個說法有錯誤嗎？" % c1, err1, G1),
             _abc(rng, "判斷小明說法時，應根據下列哪一個理由？", r1,
                  ["弦越長，圓心到弦的距離越長", "圓心到弦的距離與弦長無關"], G1),
             _yn("小華說：「(AB÷2)² + OM² %s (CD÷2)² + ON²。」這個說法有錯誤嗎？" % s2, err2, G2),
             _abc(rng, "判斷小華說法時，應根據下列哪一個理由？", r2,
                  ["弦越長，平方和越大", "圓心到弦的距離越大，平方和越大"], G2)]
    return _S(intro, parts, fig=fig,
              extra={"circle": [0.0, 0.0, float(r)], "draws_circle": True, "on_circle": ["A", "B", "C", "D"],
                     "perp": [["M", "O", "B"], ["N", "O", "D"]]},
              desc="圓內兩條弦與圓心到弦的垂線", sol=["兩個平方和都等於 r²。"],
              data={"r": r, "h1": h1, "d1": d1, "h2": h2, "d2": d2, "c1": c1, "s2": s2, "err1": err1, "err2": err2})


# ---------------------------------------------------------------- payload / runtime
_GEN = {n: globals()["g%02d" % n] for n in _BY_ORDER}


def _spec_for(order, seed):
    meta = _BY_ORDER[order]
    rng = random.Random("%s|%d" % (meta["operation"], seed))
    spec = _GEN[order](rng, seed)
    spec["order"] = order
    return spec


def _checker_for(mode):
    if mode == "number":
        return {"checker": "rational_checker", "checker_key": "rational_checker",
                "equivalence_type": "numeric_equivalence"}
    if mode == "expression":
        return {"checker": "expression_checker", "checker_key": "expression_checker",
                "equivalence_type": "algebraic_equivalence"}
    base = {"checker": "text_short_checker", "checker_key": "text_short_checker",
            "equivalence_type": "normalized_string", "input_type": "select"}
    base["choices"] = ["是", "否"] if mode == "yes_no" else ["A", "B", "C"]
    return base


def _compose(spec):
    lines = [spec["intro"]]
    last = None
    for i, p in enumerate(spec["parts"], 1):
        g = p.get("group")
        if g and g != last:
            lines.append("")
            lines.append(g)
            blk = spec["blocks"].get(g)
            if blk:
                lines.append(blk)
            last = g
        if p.get("hide"):
            continue
        line = "%d. %s" % (i, p["label"])
        if p["mode"] == "A_B_C":
            line += "\n" + "　".join("(%s) %s" % (L, t) for L, t in zip("ABC", p["options"]))
        elif p["mode"] == "yes_no":
            line += "（請選「是」或「否」）"
        lines.append(line)
    return "\n".join(lines)


def _make_payload(order, seed):
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be int")
    meta = _BY_ORDER[order]
    spec = _spec_for(order, seed)
    answer, cparts = {}, []
    for i, p in enumerate(spec["parts"], 1):
        key = "part_%d" % i
        answer[key] = p["ans"]
        c = {"key": key, "label": "%d. %s" % (i, p["label"]), "mode": p["mode"]}
        c.update(_checker_for(p["mode"]))
        if p["mode"] == "A_B_C":
            c["option_labels"] = dict(zip("ABC", p["options"]))
        cparts.append(c)
    text = _compose(spec)
    payload = {
        "question_text": text, "question": text, "correct_answer": dict(answer), "answer": dict(answer),
        "answer_type": "multi_part", "presentation_mode": "multiple_inputs",
        "component_id": meta["source_anchor_id"], "problem_type_id": meta["operation"],
        "source_kind": meta["source_kind"], "source_item_kind": meta["source_kind"], "stage": meta["stage"],
        "skill_id": meta["skill_id"], "assessment_position": meta["assessment_position"],
        "variation_available": True, "handwriting_allowed": True,
        "answer_contract": {"answer_type": "multi_part", "checker": "multi_part_answer_checker", "parts": cparts},
        "reference_solution": list(spec["solution"]),
        "domain_operation": meta["operation"],
        "givens": {"seed": seed, "source_anchor_id": meta["source_anchor_id"]},
    }
    if spec["table"]:
        payload["table"] = spec["table"]
    if spec["svg"]:
        url = _data_url(spec["svg"])
        payload["image"] = url
        payload["visual"] = {"type": "svg", "image": url, "alt": spec["desc"], "viewport_width": 390,
                             "geometry": spec["geom"], "freehand_autograde": False}
    return payload


def build(*, seed, domain_operation, constraints=None):
    if domain_operation not in _RAW_OPERATIONS:
        raise ValueError("unknown domain_operation")
    p = _make_payload(_RAW_OPERATIONS[domain_operation], seed)
    return {"domain_operation": domain_operation, "answer": dict(p["answer"]),
            "givens": {"seed": seed, "source_anchor_id": p["component_id"]},
            "generation_fingerprint": __import__("hashlib").sha256((str(domain_operation)+"|"+str(seed)).encode()).hexdigest()}


def validate(envelope, *, constraints=None):
    try:
        if set(envelope) != {"domain_operation", "answer", "givens", "generation_fingerprint"}:
            return False
        if set(envelope["givens"]) != {"seed", "source_anchor_id"}:
            return False
        return build(seed=envelope["givens"]["seed"], domain_operation=envelope["domain_operation"]) == envelope
    except Exception:
        return False


def generate(order, seed):
    if isinstance(order, str):
        order = _RAW_OPERATIONS[order]
    return _make_payload(int(order), seed)


def adapt(matrix, *, domain_operation, **_):
    fixed = _RAW_OPERATIONS[domain_operation]

    def generate_for(order, seed):
        return _make_payload(fixed, seed)

    return generate_for


SCOPE=('junior_high', '數學3上', '2 圓', '2-1 點、直線與圓之間的位置關係')
DOMAIN_KEY='junior_high.kangxuan_3up_21_circle_position'
FORMAL={v["operation"]:v for v in ({'order': 4, 'operation': 'junior_kx_3up_21_src04', 'skill_id': 'jh_數學3上_Circle', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_in_class_practice_004_004', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C', 'A_B_C', 'A_B_C', 'A_B_C')}, {'order': 5, 'operation': 'junior_kx_3up_21_src05', 'skill_id': 'jh_數學3上_Circle', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_example_001_005', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('expression', 'expression', 'expression')}, {'order': 6, 'operation': 'junior_kx_3up_21_src06', 'skill_id': 'jh_數學3上_Circle', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_in_class_practice_005_006', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('expression', 'expression', 'expression')}, {'order': 7, 'operation': 'junior_kx_3up_21_src07', 'skill_id': 'jh_數學3上_Circle', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_example_002_007', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 8, 'operation': 'junior_kx_3up_21_src08', 'skill_id': 'jh_數學3上_Circle', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_in_class_practice_006_008', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 9, 'operation': 'junior_kx_3up_21_src09', 'skill_id': 'jh_數學3上_Circle', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_example_003_009', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('expression', 'expression')}, {'order': 10, 'operation': 'junior_kx_3up_21_src10', 'skill_id': 'jh_數學3上_Circle', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_in_class_practice_007_010', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('expression', 'expression')}, {'order': 11, 'operation': 'junior_kx_3up_21_src11', 'skill_id': 'jh_數學3上_PointAndCirclePosition', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_in_class_practice_008_011', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C', 'A_B_C', 'A_B_C', 'A_B_C', 'A_B_C', 'A_B_C', 'A_B_C')}, {'order': 12, 'operation': 'junior_kx_3up_21_src12', 'skill_id': 'jh_數學3上_LineAndCirclePosition', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_in_class_practice_009_012', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'A_B_C', 'A_B_C', 'A_B_C', 'number', 'number', 'number', 'A_B_C', 'A_B_C', 'A_B_C', 'A_B_C')}, {'order': 13, 'operation': 'junior_kx_3up_21_src13', 'skill_id': 'jh_數學3上_LineAndCirclePosition', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_example_004_013', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'number', 'A_B_C', 'A_B_C')}, {'order': 14, 'operation': 'junior_kx_3up_21_src14', 'skill_id': 'jh_數學3上_LineAndCirclePosition', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_in_class_practice_010_014', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C', 'A_B_C')}, {'order': 15, 'operation': 'junior_kx_3up_21_src15', 'skill_id': 'jh_數學3上_TangentSegment', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_example_005_015', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 16, 'operation': 'junior_kx_3up_21_src16', 'skill_id': 'jh_數學3上_TangentSegment', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_in_class_practice_011_016', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 17, 'operation': 'junior_kx_3up_21_src17', 'skill_id': 'jh_數學3上_TangentSegment', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_example_006_017', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 18, 'operation': 'junior_kx_3up_21_src18', 'skill_id': 'jh_數學3上_TangentSegment', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_in_class_practice_012_018', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 19, 'operation': 'junior_kx_3up_21_src19', 'skill_id': 'jh_數學3上_ChordAndChordDistance', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_in_class_practice_013_019', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 20, 'operation': 'junior_kx_3up_21_src20', 'skill_id': 'jh_數學3上_ChordAndChordDistance', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_example_007_020', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 21, 'operation': 'junior_kx_3up_21_src21', 'skill_id': 'jh_數學3上_ChordAndChordDistance', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_in_class_practice_014_021', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 22, 'operation': 'junior_kx_3up_21_src22', 'skill_id': 'jh_數學3上_ChordAndChordDistance', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_example_008_022', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('expression',)}, {'order': 23, 'operation': 'junior_kx_3up_21_src23', 'skill_id': 'jh_數學3上_ChordAndChordDistance', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_in_class_practice_015_023', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 24, 'operation': 'junior_kx_3up_21_src24', 'skill_id': 'jh_數學3上_ChordAndChordDistance', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_in_class_practice_016_024', 'source_kind': 'thinking', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 25, 'operation': 'junior_kx_3up_21_src25', 'skill_id': 'jh_數學3上_ChordAndChordDistance', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_example_009_025', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 26, 'operation': 'junior_kx_3up_21_src26', 'skill_id': 'jh_數學3上_ChordAndChordDistance', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_in_class_practice_017_026', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 27, 'operation': 'junior_kx_3up_21_src27', 'skill_id': 'jh_數學3上_Circle', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_in_class_practice_018_027', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 28, 'operation': 'junior_kx_3up_21_src28', 'skill_id': 'jh_數學3上_PointAndCirclePosition', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_in_class_practice_019_028', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 29, 'operation': 'junior_kx_3up_21_src29', 'skill_id': 'jh_數學3上_TangentSegment', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_in_class_practice_020_029', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 30, 'operation': 'junior_kx_3up_21_src30', 'skill_id': 'jh_數學3上_TangentSegment', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_in_class_practice_021_030', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 31, 'operation': 'junior_kx_3up_21_src31', 'skill_id': 'jh_數學3上_ChordAndChordDistance', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_in_class_practice_022_031', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 32, 'operation': 'junior_kx_3up_21_src32', 'skill_id': 'jh_數學3上_Circle', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_exercise_001_032', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 1, 'grading': 'objective', 'modes': ('expression', 'expression')}, {'order': 33, 'operation': 'junior_kx_3up_21_src33', 'skill_id': 'jh_數學3上_Circle', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_exercise_002_033', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 2, 'grading': 'objective', 'modes': ('expression',)}, {'order': 34, 'operation': 'junior_kx_3up_21_src34', 'skill_id': 'jh_數學3上_TangentSegment', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_exercise_003_034', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 3, 'grading': 'objective', 'modes': ('number',)}, {'order': 35, 'operation': 'junior_kx_3up_21_src35', 'skill_id': 'jh_數學3上_TangentSegment', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_exercise_004_035', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 4, 'grading': 'objective', 'modes': ('number',)}, {'order': 36, 'operation': 'junior_kx_3up_21_src36', 'skill_id': 'jh_數學3上_ChordAndChordDistance', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_exercise_005_036', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 5, 'grading': 'objective', 'modes': ('number',)}, {'order': 37, 'operation': 'junior_kx_3up_21_src37', 'skill_id': 'jh_數學3上_ChordAndChordDistance', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_exercise_006_037', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 6, 'grading': 'objective', 'modes': ('number',)}, {'order': 38, 'operation': 'junior_kx_3up_21_src38', 'skill_id': 'jh_數學3上_ChordAndChordDistance', 'source_anchor_id': 'junior_high_math_jh_3_up_2-1_exercise_007_038', 'source_kind': 'challenge', 'stage': 'assessment', 'assessment_position': 7, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'yes_no', 'A_B_C')})}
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
