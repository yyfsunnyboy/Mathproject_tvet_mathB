# -*- coding: utf-8 -*-
"""Candidate generator for 3-3 triangle congruence (24 operations).

Standalone, standard library only. Public API:
    build(*, seed, domain_operation, constraints=None) -> envelope dict
    validate(envelope) -> bool   (rebuilds the exact deterministic envelope)
    adapt(matrix, *, domain_operation, **_) -> payload dict
    generate(order, seed) -> payload dict
"""
import math
import random
from fractions import Fraction
from xml.sax.saxutils import escape as _esc

DOMAIN = "junior_kangxuan_2down_33_triangle_congruence"
_PFX = "junior_high_math_jh_2_down_3-3_"
_KINDS = [("example", 1), ("in_class_practice", 1), ("example", 2), ("in_class_practice", 2),
          ("example", 3), ("in_class_practice", 3), ("example", 4), ("in_class_practice", 4),
          ("example", 5), ("in_class_practice", 5), ("example", 6), ("in_class_practice", 6),
          ("example", 7), ("in_class_practice", 7), ("in_class_practice", 8),
          ("in_class_practice", 9), ("in_class_practice", 10), ("in_class_practice", 11),
          ("exercise", 1), ("exercise", 2), ("exercise", 3), ("exercise", 4),
          ("exercise", 5), ("exercise", 6)]
# n = number, y = yes/no (是/否), c = A/B/C choice
_MODES = ["nnnn", "nnn", "nyc", "yc", "nyc", "ycn", "yc", "yc", "ycn", "ycn", "ycn", "ycn",
          "ycn", "ycn", "y", "y", "y", "y", "nn", "ncncncncnc", "cccc", "ycn", "ycn", "ycyc"]


def _stage(n):
    if n in (1, 3, 5, 7, 9, 11, 13) or 15 <= n <= 18:
        return "basic"
    return "advanced" if n <= 14 else "assessment"


_SPEC = {}
for _i in range(24):
    _n = _i + 1
    _k, _j = _KINDS[_i]
    _SPEC[_n] = {"order": _n, "op": "junior_kx_2down_33_src%02d" % _n,
                 "anchor": "%s%s_%03d_%03d" % (_PFX, _k, _j, _n),
                 "stage": _stage(_n), "modes": _MODES[_i]}
_BY_OP = {v["op"]: k for k, v in _SPEC.items()}
OPERATIONS = [_SPEC[k]["op"] for k in sorted(_SPEC)]

# ---------------------------------------------------------------- text helpers


def M(s):
    return "\\(" + s + "\\)"


def _ov(s):
    return "\\overline{" + s + "}"


def _ag(s):
    return "\\angle " + s


def _dg(x):
    return str(x) + "^\\circ"


def _cg(n1, n2):
    return M("\\triangle " + "".join(n1) + "\\cong\\triangle " + "".join(n2))


def _corr(n1, n2):
    return "、".join("%s↔%s" % (a, b) for a, b in zip(n1, n2))


def _sn(n, i):
    return n[(i + 1) % 3] + n[(i + 2) % 3]


def _lin(m, n, minus="-"):
    s = "%dx" % m
    if n > 0:
        s += "+%d" % n
    elif n < 0:
        s += "%s%d" % (minus, -n)
    return s


_THM = {"SSS": "三組對應邊都相等(SSS)", "SAS": "兩組對應邊及其夾角相等(SAS)",
        "RHS": "直角、斜邊及一股對應相等(RHS)", "ASA": "兩組對應角及其夾邊相等(ASA)",
        "AAS": "兩組對應角及其中一角的對邊相等(AAS)", "AAA": "三組對應角都相等(AAA)",
        "SSA": "兩組對應邊及其中一邊的對角相等(SSA)"}
_NOT = "圖中標示的條件不成立,不能判定兩三角形全等"
_POOL = {"SSS": ["AAA", "SSA", "ASA"], "SAS": ["AAA", "SSA", "ASA"], "RHS": ["AAA", "ASA", "SSS"],
         "ASA": ["SSS", "SAS", "AAA", "SSA"], "AAS": ["SSS", "SAS", "AAA", "SSA"]}


def _choice(r, opts, correct):
    """opts: list of texts, correct: index. Returns (text 'A. ..  B. ..', letter)."""
    idx = list(range(len(opts)))
    r.shuffle(idx)
    txt = "　".join("%s. %s" % (L, opts[i]) for L, i in zip("ABC", idx))
    return txt, "ABC"[idx.index(correct)]


def _reason(r, t, ok):
    d = r.choice(_POOL[t])
    return _choice(r, [_THM[t], _NOT, _THM[d]], 0 if ok else 1)


def _reason3(r, t):
    ds = r.sample(_POOL[t], 2)
    return _choice(r, [_THM[t], _THM[ds[0]], _THM[ds[1]]], 0)


def _yn(b):
    return "是" if b else "否"


# ---------------------------------------------------------------- geometry


def _angles(S):
    a, b, c = S
    if a + b <= c + 1e-9 or a + c <= b + 1e-9 or b + c <= a + 1e-9:
        return None
    A = math.degrees(math.acos(max(-1.0, min(1.0, (b * b + c * c - a * a) / (2 * b * c)))))
    B = math.degrees(math.acos(max(-1.0, min(1.0, (a * a + c * c - b * b) / (2 * a * c)))))
    return [A, B, 180.0 - A - B]


def _okt(S, lo=20):
    g = _angles(S)
    return g is not None and min(g) >= lo and max(g) <= 150


def _tri(a0, a1, a2):
    """Local triangle; a_i is the side opposite vertex V_i. V0=(0,0), V1=(a2,0)."""
    x = (a1 * a1 + a2 * a2 - a0 * a0) / (2.0 * a2)
    y = math.sqrt(max(a1 * a1 - x * x, 0.0))
    return [(0.0, 0.0), (a2, 0.0), (x, y)]


def _sines(angs, k):
    return [k * math.sin(math.radians(a)) for a in angs]


def _orient(P, rot, flip):
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    out = []
    for x, y in P:
        if flip:
            x = -x
        out.append((x * c - y * s, x * s + y * c))
    return out


def _fit(P, w, h):
    xs = [p[0] for p in P]
    ys = [p[1] for p in P]
    return min(w / max(max(xs) - min(xs), 1e-9), h / max(max(ys) - min(ys), 1e-9))


def _scr(P, sc, c):
    xs = [p[0] for p in P]
    ys = [p[1] for p in P]
    mx = (min(xs) + max(xs)) / 2.0
    my = (min(ys) + max(ys)) / 2.0
    return [(c[0] + (x - mx) * sc, c[1] - (y - my) * sc) for x, y in P]


def _u(p, q):
    dx, dy = q[0] - p[0], q[1] - p[1]
    n = math.hypot(dx, dy) or 1.0
    return (dx / n, dy / n)


def _pol(L, deg):
    return (L * math.cos(math.radians(deg)), L * math.sin(math.radians(deg)))


def _tw(t):
    return sum(13.0 if ord(c) > 255 else 7.6 for c in t)


class Fig(object):
    def __init__(s, w, h):
        s.w, s.h, s.e, s.boxes, s.clash = w, h, [], [], 0

    # ---- primitives
    def seg(s, p, q, col="#23395d", w=1.8, dash=None):
        d = ' stroke-dasharray="%s"' % dash if dash else ""
        s.e.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%s"%s/>'
                   % (p[0], p[1], q[0], q[1], col, w, d))

    def poly(s, P, fill="#f3f7ff", col="#23395d", w=1.8):
        pts = " ".join("%.1f,%.1f" % p for p in P)
        s.e.append('<polygon data-shape="1" points="%s" fill="%s" stroke="%s" stroke-width="%s" '
                   'stroke-linejoin="round"/>' % (pts, fill, col, w))

    def path(s, d, col="#0b6e4f", w=1.6, dash=None):
        da = ' stroke-dasharray="%s"' % dash if dash else ""
        s.e.append('<path d="%s" fill="none" stroke="%s" stroke-width="%s"%s/>' % (d, col, w, da))

    def circ(s, c, r, fill="#fff", col="#23395d"):
        s.e.append('<circle cx="%.1f" cy="%.1f" r="%s" fill="%s" stroke="%s" stroke-width="1.4"/>'
                   % (c[0], c[1], r, fill, col))

    def rect(s, x, y, w, h, col="#c9d3e3"):
        s.e.append('<rect x="%s" y="%s" width="%s" height="%s" fill="none" stroke="%s" stroke-width="1"/>'
                   % (x, y, w, h, col))

    def carc(s, c, r, t0, t1, col="#7a869a", dash="4 3"):
        """Circle arc around c (screen coords, math angles in degrees, y up)."""
        a = (c[0] + r * math.cos(math.radians(t0)), c[1] - r * math.sin(math.radians(t0)))
        b = (c[0] + r * math.cos(math.radians(t1)), c[1] - r * math.sin(math.radians(t1)))
        sw = 0 if t1 > t0 else 1
        s.path("M%.1f,%.1f A%.1f,%.1f 0 0 %d %.1f,%.1f" % (a[0], a[1], r, r, sw, b[0], b[1]),
               col=col, w=1.3, dash=dash)

    # ---- text with collision avoidance
    def _free(s, x, y, t):
        hw = _tw(t) / 2.0 + 2
        if x - hw < 2 or x + hw > s.w - 2 or y - 9 < 2 or y + 9 > s.h - 2:
            return False
        for (a, b, c, d) in s.boxes:
            if x - hw < c and x + hw > a and y - 9 < d and y + 9 > b:
                return False
        return True

    def put(s, x, y, t, col="#111", bold=False):
        hw = _tw(t) / 2.0 + 2
        s.boxes.append((x - hw, y - 9, x + hw, y + 9))
        s.e.append('<text x="%.1f" y="%.1f" text-anchor="middle" font-size="13" fill="%s" '
                   'stroke="#fff" stroke-width="3" paint-order="stroke"%s>%s</text>'
                   % (x, y + 4.5, col, ' font-weight="bold"' if bold else "", _esc(t)))

    def place(s, cands, t, **kw):
        for (x, y) in cands:
            if s._free(x, y, t):
                s.put(x, y, t, **kw)
                return
        s.clash += 1
        s.put(cands[0][0], cands[0][1], t, **kw)

    # ---- marks and labels
    def ticks(s, p, q, n):
        m = ((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0)
        u = _u(p, q)
        nx, ny = -u[1], u[0]
        for k in range(n):
            o = (k - (n - 1) / 2.0) * 5
            cx, cy = m[0] + u[0] * o, m[1] + u[1] * o
            s.seg((cx + nx * 5, cy + ny * 5), (cx - nx * 5, cy - ny * 5), col="#b3261e", w=1.8)

    def arc(s, v, p, q, n, r0=16):
        d1, d2 = _u(v, p), _u(v, q)
        sw = 1 if d1[0] * d2[1] - d1[1] * d2[0] > 0 else 0
        for k in range(n):
            r = r0 + 4.5 * k
            a = (v[0] + d1[0] * r, v[1] + d1[1] * r)
            b = (v[0] + d2[0] * r, v[1] + d2[1] * r)
            s.path("M%.1f,%.1f A%.1f,%.1f 0 0 %d %.1f,%.1f" % (a[0], a[1], r, r, sw, b[0], b[1]))

    def rmark(s, v, p, q, z=11):
        d1, d2 = _u(v, p), _u(v, q)
        a = (v[0] + d1[0] * z, v[1] + d1[1] * z)
        b = (a[0] + d2[0] * z, a[1] + d2[1] * z)
        c = (v[0] + d2[0] * z, v[1] + d2[1] * z)
        s.path("M%.1f,%.1f L%.1f,%.1f L%.1f,%.1f" % (a[0], a[1], b[0], b[1], c[0], c[1]), col="#0b6e4f")

    def vlabel(s, pt, name, cen):
        d = _u(cen, pt)
        out = []
        for k in (14, 20, 27):
            for rot in (0, 35, -35):
                c, sn = math.cos(math.radians(rot)), math.sin(math.radians(rot))
                out.append((pt[0] + (d[0] * c - d[1] * sn) * k, pt[1] + (d[0] * sn + d[1] * c) * k))
        s.place(out, name, bold=True)

    def ring(s, pt, name):
        out = []
        for k in (15, 22):
            for a in range(0, 360, 45):
                out.append((pt[0] + k * math.cos(math.radians(a)), pt[1] + k * math.sin(math.radians(a))))
        s.place(out, name, bold=True)

    def slabel(s, p, q, t, cen):
        m = ((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0)
        u = _u(p, q)
        n = (-u[1], u[0])
        if (m[0] - cen[0]) * n[0] + (m[1] - cen[1]) * n[1] < 0:
            n = (-n[0], -n[1])
        out = [(m[0] + n[0] * k + u[0] * j, m[1] + n[1] * k + u[1] * j)
               for k in (13, 21, 29) for j in (0, 14, -14)]
        s.place(out, str(t))

    def alabel(s, v, p, q, t, ks=(32, 40, 48, 56), offs=(0,)):
        d1, d2 = _u(v, p), _u(v, q)
        bx, by = d1[0] + d2[0], d1[1] + d2[1]
        n = math.hypot(bx, by)
        if n < 1e-6:
            bx, by, n = -d1[1], d1[0], 1.0
        b = (bx / n, by / n)
        pp = (-b[1], b[0])
        out = [(v[0] + b[0] * k + pp[0] * o, v[1] + b[1] * k + pp[1] * o) for o in offs for k in ks]
        s.place(out, str(t), col="#0b4f3a")

    def tri(s, P, names=None, st=None, ar=None, rt=(), stx=None, atx=None, fill="#f3f7ff", idx=1):
        cen = (sum(p[0] for p in P) / 3.0, sum(p[1] for p in P) / 3.0)
        pts = " ".join("%.1f,%.1f" % p for p in P)
        s.e.append('<polygon data-tri="%d" points="%s" fill="%s" stroke="#23395d" stroke-width="1.8" '
                   'stroke-linejoin="round"/>' % (idx, pts, fill))
        for i in range(3):
            if st and i in st:
                s.ticks(P[(i + 1) % 3], P[(i + 2) % 3], st[i])
        for i in range(3):
            v, p, q = P[i], P[(i + 1) % 3], P[(i + 2) % 3]
            if ar and i in ar:
                s.arc(v, p, q, ar[i])
            if i in rt:
                s.rmark(v, p, q)
        if names:
            for i in range(3):
                s.vlabel(P[i], names[i], cen)
        if stx:
            for i, t in stx.items():
                s.slabel(P[(i + 1) % 3], P[(i + 2) % 3], t, cen)
        if atx:
            for i, t in atx.items():
                s.alabel(P[i], P[(i + 1) % 3], P[(i + 2) % 3], t)

    def svg(s, alt):
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="100%%" '
                'style="max-width:%dpx;height:auto" role="img" aria-label="%s" font-family="sans-serif">'
                '<rect width="%d" height="%d" fill="#ffffff"/>%s</svg>'
                % (s.w, s.h, s.w, _esc(alt), s.w, s.h, "".join(s.e)))


def _cen(P):
    return (sum(p[0] for p in P) / float(len(P)), sum(p[1] for p in P) / float(len(P)))


def _pair(r, S1, S2, sp1, sp2, n1=None, n2=None, W=360, H=200):
    best = None
    for _ in range(60):
        r1 = r.choice([0, 15, -15, 30, -30])
        r2 = r.choice([a for a in range(0, 360, 15) if 45 <= (a - r1) % 360 <= 315])
        f2 = r.random() < 0.5
        P1 = _orient(_tri(*S1), r1, False)
        P2 = _orient(_tri(*S2), r2, f2)
        sc = min(_fit(P1, 128, 118), _fit(P2, 128, 118))
        f = Fig(W, H)
        f.tri(_scr(P1, sc, (90, 100)), n1, idx=1, **sp1)
        f.tri(_scr(P2, sc, (270, 100)), n2, idx=2, **sp2)
        if best is None or f.clash < best.clash:
            best = f
        if f.clash == 0:
            break
    return best


def _names(r):
    sets = ["ABC", "DEF", "GHI", "PQR", "XYZ", "KLM", "UVW"]
    a, b = r.sample(sets, 2)
    n2 = list(b)
    r.shuffle(n2)
    return list(a), n2


def _I(label, text):
    return (label, text)


def _res(intro, items, ans, ref, fig, alt):
    return {"intro": intro, "items": items, "ans": [str(a) for a in ans], "ref": ref,
            "svg": fig.svg(alt), "clash": fig.clash, "alt": alt}


# Pythagorean data
_TR = {}
for _h in range(5, 40):
    for _u2 in range(3, 41):
        _c = math.isqrt(_h * _h + _u2 * _u2)
        if _c * _c == _h * _h + _u2 * _u2 and _h / 3.0 <= _u2 <= 2.0 * _h:
            _TR.setdefault(_h, []).append((_u2, _c))
_TR = dict((k, v) for k, v in _TR.items() if len(v) >= 2)
_T8 = []
for _a in range(3, 60):
    for _b in range(_a + 1, 80):
        _c = math.isqrt(_a * _a + _b * _b)
        if _c * _c == _a * _a + _b * _b and _c <= 85 and _b <= 2.5 * _a:
            _T8.append((_a, _b, _c))
_BYC = {}
_BYL = {}
for _t in _T8:
    _BYC.setdefault(_t[2], []).append(_t)
    _BYL.setdefault(_t[0], []).append(_t)
    _BYL.setdefault(_t[1], []).append(_t)
_BYC = dict((k, v) for k, v in _BYC.items() if len(v) >= 2)
_BYL = dict((k, v) for k, v in _BYL.items() if len(v) >= 2)
_SMALL = [t for t in _T8 if t[2] <= 30]

# ---------------------------------------------------------------- generators


def g1(r):
    n1, n2 = _names(r)
    while True:
        a, e = r.randrange(35, 90, 5), r.randrange(30, 85, 5)
        c = 180 - a - e
        if c >= 25 and len({a, e, c}) == 3:
            break
    S = _sines([a, e, c], 100.0)
    f = _pair(r, S, S, dict(atx={0: "%d°" % a}), dict(atx={1: "%d°" % e}), n1, n2)
    asks = [(n1[1], e), (n1[2], c), (n2[0], a), (n2[2], c)]
    r.shuffle(asks)
    intro = "如圖,%s(頂點依序對應),已知 %s、%s。" % (
        _cg(n1, n2), M(_ag(n1[0]) + "=" + _dg(a)), M(_ag(n2[1]) + "=" + _dg(e)))
    items = [_I("∠%s 的度數" % nm, M(_ag(nm)) + " 的度數是多少度?") for nm, _ in asks]
    ref = ["全等三角形的對應角相等,三角形內角和為 180°。",
           "∠%s=%d°,∠%s=%d°,第三個角為 180°-%d°-%d°=%d°。" % (n1[0], a, n1[1], e, a, e, c)]
    return _res(intro, items, [v for _, v in asks], ref, f, "兩個全等三角形示意圖")


def g2(r):
    n1, n2 = _names(r)
    while True:
        S = r.sample(range(4, 14), 3)
        if _okt(S, 22):
            break
    k = r.randrange(3)
    i, j = [x for x in range(3) if x != k]
    if r.random() < 0.5:
        sp1, sp2 = dict(stx={i: S[i], j: S[j]}), dict(stx={k: S[k]})
        asks = [(n1, k), (n2, i), (n2, j)]
    else:
        sp2, sp1 = dict(stx={i: S[i], j: S[j]}), dict(stx={k: S[k]})
        asks = [(n2, k), (n1, i), (n1, j)]
    f = _pair(r, S, S, sp1, sp2, n1, n2)
    intro = "如圖,%s(頂點依序對應),圖中標出三條邊的長度。" % _cg(n1, n2)
    items = [_I("%s 的長度" % _sn(nm, x), M(_ov(_sn(nm, x))) + " 的長度是多少?") for nm, x in asks]
    ref = ["全等三角形的對應邊相等。", "對應邊:%s。" % _corr(n1, n2)]
    return _res(intro, items, [S[x] for _, x in asks], ref, f, "兩個全等三角形示意圖")


def g3(r):
    n1, n2 = _names(r)
    ok = r.random() < 0.5
    while True:
        m, n, x = r.randint(2, 4), r.randint(-3, 5), r.randint(2, 8)
        k = m * x + n
        u, v = r.randint(4, 12), r.randint(4, 12)
        u2, v2 = u, v
        if not ok:
            d = r.choice([-2, -1, 1, 2])
            if r.random() < 0.5:
                u2 = u + d
            else:
                v2 = v + d
        if k > 0 and u2 > 0 and v2 > 0 and _okt((u, v, k)) and _okt((u2, v2, k)):
            break
    f = _pair(r, (u, v, k), (u2, v2, k), dict(stx={2: _lin(m, n, "−"), 0: u, 1: v}),
              dict(stx={2: k, 0: u2, 1: v2}), n1, n2)
    intro = "如圖,兩個三角形的邊長如圖所標示,x 為正整數。對應頂點:%s。" % _corr(n1, n2)
    reason, L = _reason(r, "SSS", ok)
    items = [_I("x 的值", M("x") + " 的值是多少?"),
             _I("兩三角形是否全等", "%s 與 %s 是否全等?" % (M("\\triangle " + "".join(n1)), M("\\triangle " + "".join(n2)))),
             _I("判斷理由", "判斷的理由是:" + reason)]
    ref = ["由 %s=%d 得 x=%d。" % (_lin(m, n), k, x), "三組對應邊%s。" % ("都相等,故全等(SSS)" if ok else "不全相等,不能判定全等")]
    return _res(intro, items, [x, _yn(ok), L], ref, f, "兩個三角形邊長示意圖")


def g4(r):
    ok = r.random() < 0.5
    while True:
        S1 = [r.randint(3, 12) for _ in range(3)]
        S2 = S1[:]
        r.shuffle(S2)
        if not ok:
            q = r.randrange(3)
            S2[q] += r.choice([-2, -1, 1, 2])
        if _okt(S1, 20) and _okt(S2, 20) and (sorted(S1) == sorted(S2)) == ok:
            break
    f = _pair(r, S1, S2, dict(stx=dict(enumerate(S1))), dict(stx=dict(enumerate(S2))))
    reason, L = _reason(r, "SSS", ok)
    intro = "如圖,兩個三角形的三邊長都標示在圖上。"
    items = [_I("兩三角形是否全等", "這兩個三角形是否全等?"), _I("判斷理由", "判斷的理由是:" + reason)]
    ref = ["三邊長由小到大:%s 與 %s。" % (sorted(S1), sorted(S2)), "SSS 要求三組對應邊都相等。"]
    return _res(intro, items, [_yn(ok), L], ref, f, "兩個三角形邊長示意圖")


def g5(r):
    ok = r.random() < 0.5
    phi = r.randrange(30, 81, 5)
    while True:
        th = 2 * phi if ok else 2 * phi + r.choice([-30, -25, -20, -15, -10, 10, 15, 20, 25, 30])
        if th - phi >= 25 and th <= 170:
            break
    D, A = (0, 0), _pol(84, 90)
    B, C = _pol(88, 90 + phi), _pol(88, 90 - (th - phi))
    P = _scr(_orient([D, A, B, C], 0, r.random() < 0.5), 1.0, (180, 118))
    D, A, B, C = P
    f = Fig(360, 236)
    for q in (A, B, C):
        f.seg(D, q)
    f.seg(A, B)
    f.seg(A, C)
    f.ticks(D, B, 1)
    f.ticks(D, C, 1)
    f.arc(D, A, B, 1, 20)
    f.arc(D, B, C, 1, 46)
    cen = _cen(P)
    for q, nm in ((A, "A"), (B, "B"), (C, "C")):
        f.vlabel(q, nm, D)
    f.ring(D, "D")
    f.alabel(D, A, B, "%d°" % phi, ks=(34, 42, 50))
    f.alabel(D, B, C, "%d°" % th, ks=(64, 72, 82), offs=(0, 18, -18))
    reason, L = _reason(r, "SAS", ok)
    intro = "如圖,%s,%s,%s。" % (M(_ov("BD") + "=" + _ov("CD")), M(_ag("ADB") + "=" + _dg(phi)), M(_ag("BDC") + "=" + _dg(th)))
    items = [_I("∠ADC 的度數", M(_ag("ADC")) + " 的度數是多少度?"),
             _I("兩三角形是否全等", "%s 與 %s 是否全等?" % (M("\\triangle ABD"), M("\\triangle ACD"))),
             _I("判斷理由", "判斷的理由是:" + reason)]
    ref = ["∠ADC=∠BDC-∠ADB=%d°-%d°=%d°。" % (th, phi, th - phi),
           "BD=CD,AD 為共用邊,夾角 ∠ADB 與 ∠ADC %s。" % ("相等,故 SAS 全等" if ok else "不相等,不能用 SAS")]
    return _res(intro, items, [th - phi, _yn(ok), L], ref, f, "兩個共用一邊的三角形示意圖")


def g6(r):
    ok = r.random() < 0.5
    while True:
        if ok:
            p, q, b = r.randint(4, 9), r.randint(4, 9), r.randint(3, 12)
            q2 = q
            good = p != q and _okt((p, q, b), 22)
        else:
            p = r.randint(6, 11)
            q, q2 = r.sample(range(2, p), 2)
            b = math.sqrt(p * p - q * q2)
            good = _okt((p, q, b), 15) and _okt((p, q2, b), 15)
        if good:
            break
    Bx = (p * p + b * b - q * q) / (2.0 * b)
    By = math.sqrt(max(p * p - Bx * Bx, 0))
    Dx = (q2 * q2 + b * b - p * p) / (2.0 * b)
    Dy = -math.sqrt(max(q2 * q2 - Dx * Dx, 0))
    P = _scr(_orient([(0, 0), (Bx, By), (b, 0), (Dx, Dy)], r.randrange(0, 360, 15), r.random() < 0.5),
             1.0, (180, 112))
    sc = min(_fit(P, 210, 160), 40.0)
    P = _scr(_orient([(0, 0), (Bx, By), (b, 0), (Dx, Dy)], 0, False), 1.0, (0, 0))
    rot, fl = r.randrange(0, 360, 15), r.random() < 0.5
    P = _scr(_orient([(0, 0), (Bx, By), (b, 0), (Dx, Dy)], rot, fl), 1.0, (180, 112))
    sc = min(_fit(_orient([(0, 0), (Bx, By), (b, 0), (Dx, Dy)], rot, fl), 210, 160), 40.0)
    P = _scr(_orient([(0, 0), (Bx, By), (b, 0), (Dx, Dy)], rot, fl), sc, (180, 112))
    A, B, C, D = P
    f = Fig(360, 224)
    f.poly(P)
    f.seg(A, C, w=1.2)
    f.ticks(A, B, 1)
    f.ticks(C, D, 1)
    if ok:
        f.arc(A, B, C, 1)
        f.arc(C, D, A, 1)
    else:
        f.arc(B, A, C, 1)
        f.arc(D, C, A, 1)
    cen = _cen(P)
    for q_, nm in zip(P, "ABCD"):
        f.vlabel(q_, nm, cen)
    f.slabel(A, B, str(p), cen)
    f.slabel(B, C, str(q), cen)
    perim = 2 * p + q + q2
    reason, L = _reason(r, "SAS", ok)
    intro = "如圖,四邊形 ABCD 中 AC 為對角線,四邊形的周長為 %d,圖中標出 %s、%s 的長度及相等的記號。" % (
        perim, M(_ov("AB")), M(_ov("BC")))
    items = [_I("兩三角形是否全等", "%s 與 %s 是否全等?" % (M("\\triangle ABC"), M("\\triangle CDA"))),
             _I("判斷理由", "判斷的理由是:" + reason),
             _I("DA 的長度", M(_ov("DA")) + " 的長度是多少?")]
    ref = ["DA=周長-AB-BC-CD=%d-%d-%d-%d=%d。" % (perim, p, q, p, q2),
           "標記的角%s兩邊的夾角。" % ("是" if ok else "不是")]
    return _res(intro, items, [_yn(ok), L, q2], ref, f, "四邊形與對角線示意圖")


def g7(r):
    ok = r.random() < 0.5
    h = r.choice(sorted(_TR))
    u1, c1 = r.choice(_TR[h])
    v1, c2 = (u1, c1) if ok else r.choice([t for t in _TR[h] if t[0] != u1])
    pts = [(0, h), (-u1, 0), (v1, 0), (0, 0)]
    sc = min(_fit(pts, 230, 140), 14.0)
    P = _scr(_orient(pts, 0, r.random() < 0.5), sc, (180, 112))
    A, B, C, D = P
    f = Fig(360, 224)
    f.poly([A, B, C])
    f.seg(A, D)
    f.rmark(D, A, C if C[0] > D[0] else B)
    cen = _cen([A, B, C])
    for q_, nm in ((A, "A"), (B, "B"), (C, "C")):
        f.vlabel(q_, nm, cen)
    f.vlabel(D, "D", A)
    f.slabel(A, B, str(c1), cen)
    f.slabel(A, C, str(c2), cen)
    reason, L = _reason(r, "RHS", ok)
    intro = "如圖,%s 中,%s 於 D 點,圖中標出 %s、%s 的長度。" % (
        M("\\triangle ABC"), M(_ov("AD") + "\\perp" + _ov("BC")), M(_ov("AB")), M(_ov("AC")))
    items = [_I("兩直角三角形是否全等", "%s 與 %s 是否全等?" % (M("\\triangle ABD"), M("\\triangle ACD"))),
             _I("判斷理由", "判斷的理由是:" + reason)]
    ref = ["兩個三角形的直角在 D,AD 為共同的一股,斜邊 AB 與 AC %s。" % ("相等,故 RHS 全等" if ok else "不相等,不全等")]
    return _res(intro, items, [_yn(ok), L], ref, f, "高線分成兩個直角三角形示意圖")


def g8(r):
    mode = r.choice(["yes", "yes", "noA", "noB"])
    if mode == "yes":
        a, b, c = r.choice(_T8)
        L = r.choice([a, b])
        S1 = (a, b, c) if r.random() < 0.5 else (b, a, c)
        S2 = (S1[1], S1[0], c)
        H1 = H2 = c
        L1 = L2 = L
    elif mode == "noA":
        c = r.choice(sorted(_BYC))
        t1, t2 = r.sample(_BYC[c], 2)
        S1, S2 = (t1[0], t1[1], c), (t2[1], t2[0], c)
        H1 = H2 = c
        L1, L2 = r.choice(t1[:2]), r.choice(t2[:2])
    else:
        L1 = L2 = r.choice(sorted(_BYL))
        t1, t2 = r.sample(_BYL[L1], 2)
        S1, S2 = ((t1[0], t1[1], t1[2]), (t2[1], t2[0], t2[2]))
        H1, H2 = t1[2], t2[2]
    ok = mode == "yes"
    n1, n2 = _names(r)
    i1 = 0 if S1[0] == L1 else 1
    i2 = 0 if S2[0] == L2 else 1
    sp1 = dict(rt={2}, stx={2: H1, i1: L1})
    sp2 = dict(rt={2}, stx={2: H2, i2: L2})
    f = _pair(r, S1, S2, sp1, sp2, n1, n2, H=210)
    reason, Lt = _reason(r, "RHS", ok)
    intro = "如圖,兩個直角三角形的斜邊與其中一股的長度如圖所標示。"
    items = [_I("兩直角三角形是否全等", "這兩個直角三角形是否全等?"), _I("判斷理由", "判斷的理由是:" + reason)]
    ref = ["斜邊 %d 與 %d,一股 %d 與 %d。" % (H1, H2, L1, L2), "RHS 需要斜邊與一股都對應相等。"]
    return _res(intro, items, [_yn(ok), Lt], ref, f, "兩個直角三角形示意圖")


def g9(r):
    t = r.randrange(15, 36, 5)
    s = 130.0
    tn = math.tan(math.radians(t))
    Bp, Cp, Dp, Ap = (0, 0), (s, 0), (s, s), (0, s)
    Ep, Fp = (0, s * tn), (s - s * tn, s)
    pts = [Ap, Bp, Cp, Dp, Ep, Fp]
    S = _scr(_orient(pts, 0, r.random() < 0.5), 1.0, (180, 125))
    A, B, C, D, E, F = S
    f = Fig(360, 252)
    f.poly([A, B, C, D])
    f.seg(C, E)
    f.seg(C, F)
    f.seg(E, F)
    f.rmark(B, A if abs(A[1] - B[1]) > 1 else C, C if abs(C[1] - B[1]) < 1 else A)
    f.rmark(D, C, A)
    f.ticks(B, C, 1)
    f.ticks(C, D, 1)
    f.arc(C, B, E, 1, 26)
    f.arc(C, D, F, 1, 26)
    cen = _cen([A, B, C, D])
    for q_, nm in zip(S, "ABCDEF"):
        f.vlabel(q_, nm, cen)
    f.alabel(C, B, E, "%d°" % t, ks=(40, 48, 56))
    reason, L = _reason(r, "ASA", True)
    intro = "如圖,ABCD 為正方形,E、F 分別在 %s、%s 上,且 %s。" % (M(_ov("AB")), M(_ov("AD")), M(_ag("BCE") + "=" + _ag("DCF") + "=" + _dg(t)))
    items = [_I("兩三角形是否全等", "%s 與 %s 是否全等?" % (M("\\triangle CBE"), M("\\triangle CDF"))),
             _I("判斷理由", "判斷的理由是:" + reason),
             _I("∠CEF 的度數", M(_ag("CEF")) + " 的度數是多少度?")]
    ref = ["∠B=∠D=90°,BC=DC,∠BCE=∠DCF,故 ASA 全等,CE=CF。",
           "∠ECF=90°-2×%d°=%d°,∠CEF=(180°-%d°)÷2=%d°。" % (t, 90 - 2 * t, 90 - 2 * t, 45 + t)]
    return _res(intro, items, ["是", L, 45 + t], ref, f, "正方形與兩個三角形示意圖")


def g10(r):
    var = r.choice([1, 2])
    a, b = r.sample(range(4, 10), 2)
    phi = r.randrange(40, 81, 5)
    th = r.randrange(0, 180, 15)
    u, v = _pol(1, th), _pol(1, th + phi)
    pts = [(0, 0), (a * u[0], a * u[1]), (b * v[0], b * v[1]), (-b * v[0], -b * v[1]), (-a * u[0], -a * u[1])]
    sc = min(_fit(pts, 250, 160), 26.0)
    O, A, B, C, D = _scr(pts, sc, (180, 118))
    f = Fig(360, 236)
    f.seg(A, D)
    f.seg(B, C)
    f.seg(A, B)
    f.seg(D, C)
    f.arc(O, A, B, 2, 18)
    f.arc(O, D, C, 2, 18)
    if var == 1:
        f.ticks(O, A, 1)
        f.ticks(O, D, 1)
        f.arc(A, O, B, 1)
        f.arc(D, O, C, 1)
    else:
        f.ticks(O, B, 1)
        f.ticks(O, C, 1)
        f.arc(B, O, A, 1)
        f.arc(C, O, D, 1)
    cen = _cen([A, B, C, D])
    for q_, nm in ((A, "A"), (B, "B"), (C, "C"), (D, "D")):
        f.vlabel(q_, nm, O)
    f.ring(O, "O")
    if var == 1:
        f.slabel(O, B, str(b), cen)
        ask, val, given = "OC", b, "OB=%d" % b
    else:
        f.slabel(O, A, str(a), cen)
        ask, val, given = "OD", a, "OA=%d" % a
    reason, L = _reason(r, "ASA", True)
    intro = "如圖,直線 AD 與直線 BC 相交於 O 點,圖中標出相等的邊與角,並標出 %s 的長度。" % given.replace("=", " = ")
    items = [_I("兩三角形是否全等", "%s 與 %s 是否全等?" % (M("\\triangle AOB"), M("\\triangle DOC"))),
             _I("判斷理由", "判斷的理由是:" + reason),
             _I("%s 的長度" % ask, M(_ov(ask)) + " 的長度是多少?")]
    ref = ["對頂角相等,再加上圖中標示的一組角與一組邊,滿足 ASA。", "對應邊相等:%s=%d。" % (ask, val)]
    return _res(intro, items, ["是", L, val], ref, f, "兩條直線相交形成的蝴蝶結三角形示意圖")


def g11(r):
    n1, n2 = _names(r)
    while True:
        p, q, rr = r.sample(range(4, 13), 3)
        if _okt((rr, q, p), 22):
            break
    mk = dict(st={0: 1}, ar={0: 1, 1: 2})
    f = _pair(r, (rr, q, p), (rr, q, p), dict(stx={2: p, 1: q}, **mk), dict(stx={0: rr}, **mk), n1, n2)
    reason, L = _reason(r, "AAS", True)
    intro = "如圖,%s 與 %s(頂點依序對應),相同記號表示相等的邊或角。" % (
        M("\\triangle " + "".join(n1)), M("\\triangle " + "".join(n2)))
    items = [_I("兩三角形是否全等", "兩個三角形是否全等?"), _I("判斷理由", "判斷的理由是:" + reason),
             _I("周長", M("\\triangle " + "".join(n2)) + " 的周長是多少?")]
    ref = ["兩角與一個非夾邊對應相等,AAS 全等,三邊對應相等。", "周長=%d+%d+%d=%d。" % (p, q, rr, p + q + rr)]
    return _res(intro, items, ["是", L, p + q + rr], ref, f, "兩個三角形標記示意圖")


def g12(r):
    n1, n2 = _names(r)
    while True:
        m, n, x = r.randint(2, 4), r.randint(-3, 5), r.randint(2, 9)
        k = m * x + n
        p, q = r.randint(4, 12), r.randint(4, 12)
        if k > 0 and _okt((k, q, p), 22):
            break
    mk = dict(st={0: 1}, ar={0: 1, 1: 2})
    f = _pair(r, (k, q, p), (k, q, p), dict(stx={0: _lin(m, n, "−")}, **mk), dict(stx={0: k}, **mk), n1, n2)
    reason, L = _reason(r, "AAS", True)
    intro = "如圖,%s 與 %s(頂點依序對應),相同記號表示相等的邊或角,x 為正整數。" % (
        M("\\triangle " + "".join(n1)), M("\\triangle " + "".join(n2)))
    items = [_I("兩三角形是否全等", "兩個三角形是否全等?"), _I("判斷理由", "判斷的理由是:" + reason),
             _I("x 的值", M("x") + " 的值是多少?")]
    ref = ["AAS 全等,對應邊相等:%s=%d,得 x=%d。" % (_lin(m, n), k, x)]
    return _res(intro, items, ["是", L, x], ref, f, "兩個三角形標記示意圖")


def g13(r):
    h, m = r.randrange(12, 41, 2), r.randrange(12, 41, 2)
    T = 2 * h + m
    r1, r2 = 112.0, 80.0
    B0 = (0, 0)
    C0, E0 = _pol(r2, 0), _pol(r2, h)
    A0, D0 = _pol(r1, h + m), _pol(r1, 2 * h + m)
    pts = [B0, C0, E0, A0, D0]
    ori = _orient(pts, r.randrange(0, 360, 15), r.random() < 0.5)
    sc = min(_fit(ori, 250, 170), 1.0)
    B, C, E, A, D = _scr(ori, sc, (180, 124))
    f = Fig(360, 248)
    for q in (C, E, A, D):
        f.seg(B, q)
    f.seg(A, C)
    f.seg(D, E)
    f.ticks(B, A, 1)
    f.ticks(B, D, 1)
    f.ticks(B, C, 2)
    f.ticks(B, E, 2)
    f.ticks(A, C, 3)
    f.ticks(D, E, 3)
    f.arc(B, A, E, 1, 24)
    f.arc(B, D, C, 1, 46)
    cen = _cen([B, C, E, A, D])
    f.vlabel(B, "B", cen)
    for q_, nm in ((C, "C"), (E, "E"), (A, "A"), (D, "D")):
        f.vlabel(q_, nm, B)
    f.alabel(B, A, E, "%d°" % m, ks=(40, 48, 56))
    f.alabel(B, D, C, "%d°" % T, ks=(66, 76), offs=(0, 18, -18))
    reason, L = _reason(r, "SSS", True)
    intro = "如圖,%s,B 為共同頂點,%s,%s。" % (M("\\triangle ABC\\cong\\triangle DBE"), M(_ag("ABE") + "=" + _dg(m)), M(_ag("DBC") + "=" + _dg(T)))
    items = [_I("兩三角形是否全等", "圖中標示的邊長記號是否足以判斷兩三角形全等?"),
             _I("判斷理由", "判斷的理由是:" + reason),
             _I("∠ABD 的度數", M(_ag("ABD")) + " 的度數是多少度?")]
    ref = ["三組邊對應相等,SSS 全等,∠ABC=∠DBE,故 ∠CBE=∠ABD。",
           "∠ABD=(∠DBC-∠ABE)÷2=(%d°-%d°)÷2=%d°。" % (T, m, h)]
    return _res(intro, items, ["是", L, h], ref, f, "兩個重疊的全等三角形示意圖")


def g14(r):
    a, b, c = r.choice(_SMALL)
    if r.random() < 0.5:
        a, b = b, a
    pts = [(0, 0), (c, 0), (b, 0), (b, a), (b * b / float(c), a * b / float(c))]
    ori = _orient(pts, 0, r.random() < 0.5)
    sc = min(_fit(ori, 250, 150), 30.0)
    C, B, D, A, E = _scr(ori, sc, (180, 112))
    f = Fig(360, 224)
    f.poly([C, B, A])
    f.seg(A, D)
    f.seg(B, E)
    f.rmark(D, A, C)
    f.rmark(E, B, C)
    f.ticks(C, A, 1)
    f.ticks(C, B, 1)
    f.arc(C, B, A, 1, 22)
    cen = _cen([C, B, A])
    for q_, nm in ((C, "C"), (B, "B"), (A, "A")):
        f.vlabel(q_, nm, cen)
    f.vlabel(D, "D", A if D[1] <= A[1] else cen)
    f.vlabel(E, "E", B)
    f.slabel(A, D, str(a), cen)
    f.slabel(C, D, str(b), cen)
    reason, L = _reason(r, "AAS", True)
    intro = "如圖,%s 中 %s,%s 於 D,%s 於 E,已知 %s、%s。" % (
        M("\\triangle ABC"), M(_ov("CA") + "=" + _ov("CB")), M(_ov("AD") + "\\perp" + _ov("BC")),
        M(_ov("BE") + "\\perp" + _ov("AC")), M(_ov("AD") + "=" + str(a)), M(_ov("CD") + "=" + str(b)))
    items = [_I("兩直角三角形是否全等", "%s 與 %s 是否全等?" % (M("\\triangle ACD"), M("\\triangle BCE"))),
             _I("判斷理由", "判斷的理由是:" + reason),
             _I("AE 的長度", M(_ov("AE")) + " 的長度是多少?")]
    ref = ["∠ADC=∠BEC=90°,∠C 共用,AC=BC,故 AAS 全等,CE=CD=%d。" % b,
           "AC=%d,AE=AC-CE=%d-%d=%d。" % (c, c, b, c - b)]
    return _res(intro, items, ["是", L, c - b], ref, f, "等腰三角形兩條高示意圖")


def _angle_claim(r):
    n1, n2 = _names(r)
    while True:
        a, e = r.randrange(35, 90, 5), r.randrange(30, 85, 5)
        c = 180 - a - e
        if c >= 25 and len({a, e, c}) == 3:
            break
    S = _sines([a, e, c], 100.0)
    f = _pair(r, S, S, dict(atx={0: "%d°" % a}), dict(atx={1: "%d°" % e}), n1, n2)
    return n1, n2, a, e, c, f


def g15(r):
    n1, n2, a, e, c, f = _angle_claim(r)
    ok = r.random() < 0.5
    cand = [x for x in (c + 10, c - 10, 180 - a, 180 - e, a + e, c + 5) if x != c and 0 < x < 180]
    val = c if ok else r.choice(cand)
    intro = "如圖,%s(頂點依序對應),已知 %s、%s。" % (_cg(n1, n2), M(_ag(n1[0]) + "=" + _dg(a)), M(_ag(n2[1]) + "=" + _dg(e)))
    items = [_I("敘述是否正確", "敘述「%s」是否正確?" % M(_ag(n2[2]) + "=" + _dg(val)))]
    ref = ["∠%s 對應 ∠%s,度數為 180°-%d°-%d°=%d°。" % (n2[2], n1[2], a, e, c)]
    return _res(intro, items, [_yn(ok)], ref, f, "兩個全等三角形示意圖")


def g16(r):
    if r.random() < 0.5:
        prod = r.choice([24, 36, 48, 60, 72])
        fp = [(b, prod // b) for b in range(3, 13) if prod % b == 0 and 3 <= prod // b <= 12]
        (b1, h1), (b2, h2) = r.sample(fp, 2)
        sc = min(125.0 / max(b1, b2), 100.0 / max(h1, h2), 14.0)
        f = Fig(360, 210)
        for (b, h, cx) in ((b1, h1, 90), (b2, h2, 270)):
            x = round(b * r.choice([0.25, 0.4, 0.6, 0.75]), 2)
            P = _scr([(0, 0), (b, 0), (x, h)], sc, (cx, 102))
            f.tri(P, idx=1 if cx < 180 else 2, stx={2: b})
            foot = (P[2][0], P[0][1])
            f.seg(P[2], foot, col="#7a869a", dash="4 3", w=1.3)
            tgt = P[1] if (b - x) >= x else P[0]
            f.rmark(foot, P[2], tgt, 9)
            my = (P[2][1] + foot[1]) / 2.0
            f.place([(foot[0] + 14, my), (foot[0] - 14, my), (foot[0] + 22, my), (foot[0] - 22, my)], str(h))
        intro = "如圖,兩個三角形的底與高如圖所標示。"
        items = [_I("敘述是否正確", "敘述「面積相等的兩個三角形一定全等」是否正確?")]
        ref = ["兩三角形面積都是 %d÷2=%d,但形狀不同,不全等。" % (b1 * h1, b1 * h1 // 2)]
        return _res(intro, items, ["否"], ref, f, "兩個底與高不同的三角形示意圖")
    n1, n2 = _names(r)
    while True:
        S = [r.randint(4, 12) for _ in range(3)]
        if _okt(S, 22):
            break
    f = _pair(r, S, S, dict(), dict(), n1, n2)
    intro = "如圖,%s(頂點依序對應)。" % _cg(n1, n2)
    items = [_I("敘述是否正確", "敘述「兩個全等三角形的面積一定相等」是否正確?")]
    ref = ["全等三角形可以完全重合,所以面積相等。"]
    return _res(intro, items, ["是"], ref, f, "兩個全等三角形示意圖")


def _ssa(r):
    p = r.randint(6, 11)
    while True:
        q1, q2 = r.sample(range(2, p), 2)
        b = math.sqrt(p * p - q1 * q2)
        if _okt((q1, b, p), 15) and _okt((q2, b, p), 15):
            return p, q1, q2, b


def g17(r):
    if r.random() < 0.5:
        while True:
            p, q = r.randint(4, 12), r.randint(4, 12)
            ang = r.randrange(40, 111, 5)
            if p == q or abs(ang - 90) < 9:
                continue
            S = [math.sqrt(p * p + q * q - 2 * p * q * math.cos(math.radians(ang))), q, p]
            if _okt(S, 22):
                break
        mk = dict(st={2: 1, 0: 2}, ar={1: 1})
        f = _pair(r, S, S, mk, mk)
        ok = True
        ref = ["兩組對應邊及其夾角相等,符合 SAS,所以一定全等。"]
    else:
        p, q1, q2, b = _ssa(r)
        mk = dict(st={2: 1, 1: 2}, ar={1: 1})
        f = _pair(r, (q1, b, p), (q2, b, p), mk, mk)
        ok = False
        ref = ["相等的角是兩條相等邊中其中一邊的對角(SSA),不是夾角,圖中兩個三角形其實不全等。"]
    intro = "如圖,相同記號表示相等的邊或角。"
    items = [_I("是否一定全等", "依圖中標示的條件,這兩個三角形是否一定全等?")]
    return _res(intro, items, [_yn(ok)], ref, f, "兩個三角形標記示意圖")


def g18(r):
    while True:
        a, b = r.randrange(40, 90, 5), r.randrange(40, 90, 5)
        c = 180 - a - b
        if c >= 30 and len({a, b, c}) == 3:
            break
    ok = r.random() < 0.5
    L = r.choice([4, 6, 8])
    k = 1 if ok else r.choice([Fraction(3, 2), 2])
    S1 = _sines([a, b, c], 1.0)
    S1 = [x * L / S1[0] for x in S1]
    S2 = [x * float(k) for x in S1]
    L2 = int(L * k)
    mk = dict(ar={0: 1, 1: 2, 2: 3})
    f = _pair(r, S1, S2, dict(stx={0: L}, **mk), dict(stx={0: L2}, **mk))
    intro = "如圖,兩個三角形的三組對應角分別相等(以弧線標記),並標出一組對應邊的長度。"
    items = [_I("是否一定全等", "這兩個三角形是否一定全等?")]
    ref = ["三角分別相等且標出的對應邊長 %d 與 %d %s。" % (L, L2, "相等,屬 AAS 全等" if ok else "不相等,只是相似,不全等")]
    return _res(intro, items, [_yn(ok)], ref, f, "兩個三角形標記示意圖")


def g19(r):
    n1, n2 = _names(r)
    while True:
        x = r.randint(2, 8)
        m1, n_1 = r.randint(2, 4), r.randint(-2, 4)
        m2 = r.choice([v for v in (2, 3, 4, 5) if v != m1])
        val = m1 * x + n_1
        n_2 = val - m2 * x
        u, v = r.randint(4, 12), r.randint(4, 12)
        if val > 0 and -5 <= n_2 <= 6 and _okt((u, v, val), 22):
            break
    f = _pair(r, (u, v, val), (u, v, val), dict(stx={2: _lin(m1, n_1, "−"), 0: u}),
              dict(stx={2: _lin(m2, n_2, "−"), 1: v}), n1, n2)
    intro = "如圖,%s(頂點依序對應),各邊長如圖所標示,x 為正整數。" % _cg(n1, n2)
    items = [_I("x 的值", M("x") + " 的值是多少?"), _I("周長", M("\\triangle " + "".join(n1)) + " 的周長是多少?")]
    ref = ["對應邊相等:%s=%s,得 x=%d。" % (_lin(m1, n_1), _lin(m2, n_2), x),
           "三邊為 %d、%d、%d,周長 %d。" % (val, u, v, val + u + v)]
    return _res(intro, items, [x, val + u + v], ref, f, "兩個全等三角形示意圖")


def _rand_shape(r, t):
    while True:
        if t == "SSS":
            S = [r.uniform(5, 10) for _ in range(3)]
            mk = dict(st={0: 1, 1: 2, 2: 3})
        elif t == "SAS":
            b, c, A = r.uniform(5, 10), r.uniform(5, 10), r.uniform(35, 130)
            S = [math.sqrt(b * b + c * c - 2 * b * c * math.cos(math.radians(A))), b, c]
            mk = dict(st={1: 1, 2: 2}, ar={0: 1})
        elif t == "RHS":
            l1, l2 = r.uniform(4, 9), r.uniform(4, 9)
            S = [l1, l2, math.hypot(l1, l2)]
            mk = dict(st={2: 1, 0: 2}, rt={2})
        else:
            A1, B1 = r.uniform(30, 90), r.uniform(30, 90)
            C1 = 180 - A1 - B1
            if t == "ASA":
                S = _sines([C1, A1, B1], 1.0)
                mk = dict(ar={1: 1, 2: 2}, st={0: 1})
            else:
                S = _sines([A1, B1, C1], 1.0)
                mk = dict(ar={0: 1, 1: 2}, st={0: 1})
        k = r.uniform(7, 10) / max(S)
        S = [x * k for x in S]
        g = _angles(S)
        if g is None or min(g) < 24:
            continue
        if t != "RHS" and any(abs(x - 90) < 9 for x in g):
            continue
        return S, mk


def g20(r):
    types = ["SSS", "SAS", "RHS", "ASA", "AAS"]
    while True:
        shapes = [_rand_shape(r, t) for t in types]
        srt = [sorted(s[0]) for s in shapes]
        if all(max(abs(srt[i][k] - srt[j][k]) for k in range(3)) >= 0.9
               for i in range(5) for j in range(i + 1, 5)):
            break
    order = list(range(10))
    r.shuffle(order)
    slots = {}
    ori = {}
    for i, (S, mk) in enumerate(shapes):
        for s in (order[2 * i], order[2 * i + 1]):
            slots[s] = i
            ori[s] = _orient(_tri(*S), r.randrange(0, 360, 15), r.random() < 0.5)
    sc = min(_fit(P, 124, 92) for P in ori.values())
    f = Fig(360, 650)
    for s in range(10):
        x0, y0 = (s % 2) * 180, (s // 2) * 130
        f.rect(x0 + 2, y0 + 2, 176, 126)
        f.circ((x0 + 17, y0 + 17), 11, fill="#eef4ff")
        f.put(x0 + 17, y0 + 17, str(s + 1), bold=True)
        P = _scr(ori[s], sc, (x0 + 102, y0 + 74))
        f.tri(P, idx=s + 1, **shapes[slots[s]][1])
    pairs = []
    for i in range(5):
        a, b = order[2 * i], order[2 * i + 1]
        if r.random() < 0.5:
            a, b = b, a
        pairs.append((a, b, types[i]))
    pairs.sort()
    intro = ("下圖有 10 個三角形(編號 1~10),恰好可分成 5 組全等三角形。圖中相同數量的短線表示邊相等,"
             "相同數量的弧線表示角相等,小方塊表示直角。請依序回答五組(每組由圖中編號最小的指定號碼開始)。")
    items, ans, ref = [], [], []
    for k, (a, b, t) in enumerate(pairs):
        pool = [x for x in types if x != t and not ({x, t} == {"ASA", "AAS"})]
        opts = [t] + r.sample(pool, 2)
        txt, L = _choice(r, opts, 0)
        items.append(_I("第 %d 組 與 %d 號全等的編號" % (k + 1, a + 1), "第 %d 組:與第 %d 號三角形全等的是第幾號?" % (k + 1, a + 1)))
        items.append(_I("第 %d 組 全等理由" % (k + 1), "第 %d 組:%d 號與該號碼的三角形全等的理由是:%s" % (k + 1, a + 1, txt)))
        ans += [b + 1, L]
        ref.append("第 %d 號與第 %d 號全等,理由 %s。" % (a + 1, b + 1, t))
    return _res(intro, items, ans, ref, f, "十個三角形編號圖,共五組全等")


def g21(r):
    a, b, c = r.choice(_SMALL)
    names = list("PQR")
    r.shuffle(names)
    np_, nq, nr = names
    sc = 112.0 / max(a, b)
    f = Fig(360, 224)
    L = _scr([(0, 0), (a, 0), (0, b)], sc, (88, 112))
    C, B, A = L
    f.tri([C, B, A], None, st=None, rt={0}, idx=1)
    f.ticks(C, B, 1)
    f.ticks(B, A, 2)
    cen = _cen(L)
    for q_, nm in ((A, "A"), (B, "B"), (C, "C")):
        f.vlabel(q_, nm, cen)
    sgn = 1 if r.random() < 0.5 else -1
    Rp = (222 if sgn == 1 else 332, 196)
    Qp = (Rp[0] + sgn * a * sc, Rp[1])
    Pp = (Rp[0], Rp[1] - b * sc)
    f.seg((Rp[0] - sgn * 14, Rp[1]), (Qp[0] + sgn * 20, Qp[1]), col="#9aa7bb", w=1.3)
    f.seg((Rp[0], Rp[1] + 0), (Rp[0], Pp[1] - 16), col="#9aa7bb", w=1.3)
    f.tri([Rp, Qp, Pp], None, idx=2)
    f.rmark(Rp, Qp, Pp)
    base = 0 if sgn == 1 else 180
    f.carc(Rp, a * sc, base - 22, base + 22)
    tp = math.degrees(math.atan2(b * sc, -sgn * a * sc))
    f.carc(Qp, c * sc, tp - 14, tp + 14)
    cn = _cen([Rp, Qp, Pp])
    f.vlabel(Rp, nr, cn)
    f.vlabel(Qp, nq, cn)
    f.vlabel(Pp, np_, cn)
    ln = "".join
    steps = ("作法:(1) 作一直線,在直線上取點 %s,過 %s 作直線的垂線;(2) 以 %s 為圓心、%s 長為半徑畫弧,交直線於 %s;"
             "(3) 以 %s 為圓心、%s 長為半徑畫弧,交垂線於 %s;連接 %s、%s,得 %s。"
             % (nr, nr, nr, M(_ov("BC")), nq, nq, M(_ov("AB")), np_, np_, nq, M("\\triangle " + ln(names))))
    intro = "如圖,%s 中 %s。%s 並比較兩個直角三角形。" % (M("\\triangle ABC"), M(_ag("C") + "=90^\\circ"), steps)
    angs = [np_, nq, nr]
    o1 = [M(_ag(x)) for x in angs]
    t1, l1 = _choice(r, o1, 2)
    sides = [(nq, nr), (np_, nr), (np_, nq)]
    o2 = [M(_ov("".join(s_)) + "=" + _ov("BC")) for s_ in sides]
    t2, l2 = _choice(r, o2, 0)
    o3 = [M(_ov("".join(s_)) + "=" + _ov("AB")) for s_ in sides]
    t3, l3 = _choice(r, o3, 2)
    t4, l4 = _reason3(r, "RHS")
    items = [_I("對應的直角", "與 %s 對應的直角是:%s" % (M(_ag("C")), t1)),
             _I("相等的一股", "這兩個直角三角形中,相等的一股是:%s" % t2),
             _I("相等的斜邊", "這兩個直角三角形中,相等的斜邊是:%s" % t3),
             _I("全等理由", "因此兩三角形全等的理由是:%s" % t4)]
    ref = ["∠%s=90° 對應 ∠C,%s%s=BC,%s%s=AB,故 RHS 全等。" % (nr, nq, nr, np_, nq)]
    return _res(intro, items, [l1, l2, l3, l4], ref, f, "直角三角形與尺規作圖示意圖")


def g22(r):
    while True:
        p, q = r.randint(3, 9), r.randint(3, 9)
        if p != q:
            break
    rr = math.hypot(p, q)
    pts = [(0, 0), (p * p / rr, p * q / rr), (rr, 0), (p * p / rr, -p * q / rr)]
    ori = _orient(pts, r.randrange(0, 360, 15), r.random() < 0.5)
    sc = min(_fit(ori, 230, 150), 30.0)
    P = _scr(ori, sc, (180, 112))
    A, B, C, D = P
    f = Fig(360, 224)
    f.poly(P)
    f.seg(A, C, w=1.2)
    f.rmark(B, A, C)
    f.rmark(D, A, C)
    f.arc(A, C, B, 1, 22)
    f.arc(A, C, D, 1, 22)
    cen = _cen(P)
    for q_, nm in zip(P, "ABCD"):
        f.vlabel(q_, nm, cen)
    f.slabel(A, B, str(p), cen)
    f.slabel(C, D, str(q), cen)
    reason, L = _reason(r, "AAS", True)
    intro = "如圖,四邊形 ABCD 中 %s,且 %s(弧線標記),圖中標出 %s、%s 的長度。" % (
        M(_ag("B") + "=" + _ag("D") + "=90^\\circ"), M(_ag("BAC") + "=" + _ag("DAC")), M(_ov("AB")), M(_ov("CD")))
    items = [_I("兩三角形是否全等", "%s 與 %s 是否全等?" % (M("\\triangle ABC"), M("\\triangle ADC"))),
             _I("判斷理由", "判斷的理由是:" + reason),
             _I("四邊形面積", "四邊形 ABCD 的面積是多少?")]
    ref = ["AAS 全等,BC=DC=%d,AB=AD=%d。" % (q, p), "面積=2×(%d×%d÷2)=%d。" % (p, q, p * q)]
    return _res(intro, items, ["是", L, p * q], ref, f, "共斜邊的兩個直角三角形示意圖")


def g23(r):
    s = r.choice([4, 6, 8, 10, 12])
    k = float(s)
    pts = [(0, k), (0, 0), (k, 0), (k, k), (0, k / 2), (k / 2, 0), (k, -k / 2)]
    sc = min(_fit(pts, 190, 170), 30.0)
    A, B, C, D, Pp, Q, R = _scr(_orient(pts, 0, r.random() < 0.5), sc, (180, 118))
    f = Fig(360, 244)
    f.poly([A, B, C, D])
    f.seg(Pp, R)
    f.seg(C, R)
    f.ticks(A, Pp, 1)
    f.ticks(Pp, B, 1)
    f.ticks(B, Q, 2)
    f.ticks(Q, C, 2)
    f.rmark(B, Pp, Q, 10)
    f.rmark(C, Q, R, 10)
    f.arc(Q, Pp, B, 1, 14)
    f.arc(Q, R, C, 1, 14)
    cen = _cen([A, B, C, D])
    for q_, nm in zip([A, B, C, D], "ABCD"):
        f.vlabel(q_, nm, cen)
    f.vlabel(Pp, "P", cen)
    f.vlabel(R, "R", cen)
    f.place([(Q[0], Q[1] + 15), (Q[0] + 6, Q[1] + 20), (Q[0] - 8, Q[1] + 22)], "Q", bold=True)
    f.slabel(A, B, str(s), cen)
    reason, L = _reason(r, "ASA", True)
    intro = ("如圖,正方形 ABCD 的邊長為 %d,P、Q 分別為 %s、%s 的中點,延長 PQ 交直線 DC 於 R(R 在 C 之外)。"
             % (s, M(_ov("AB")), M(_ov("BC"))))
    items = [_I("兩三角形是否全等", "%s 與 %s 是否全等?" % (M("\\triangle BPQ"), M("\\triangle CRQ"))),
             _I("判斷理由", "判斷的理由是:" + reason),
             _I("四邊形 APRD 面積", "四邊形 APRD 的面積是多少?")]
    ref = ["ASA 全等,CR=BP=%d。" % (s // 2), "APRD 為梯形,面積=(%d+%d)×%d÷2=%d。" % (s // 2, 3 * s // 2, s, s * s)]
    return _res(intro, items, ["是", L, s * s], ref, f, "正方形與中點連線延長示意圖")


def g24(r):
    while True:
        b, c = r.randrange(35, 76, 5), r.randrange(35, 76, 5)
        if 75 <= b + c <= 125 and (b, c) != (60, 60):
            break
    m = r.randint(5, 9)
    sb, sc_, sbc = (math.sin(math.radians(x)) for x in (b, c, b + c))
    AB = sc_ / sbc
    Lpx = min(100.0, 72.0 / (AB * sb))
    Ax, Ay = AB * math.cos(math.radians(b)) * Lpx, AB * sb * Lpx
    f = Fig(360, 444)
    ok_all = []
    for cell in range(3):
        x0, y0 = (cell % 2) * 180, (cell // 2) * 222
        f.rect(x0 + 2, y0 + 2, 176, 218)
        Bp = (x0 + 40, y0 + 108)
        Cp = (Bp[0] + Lpx, Bp[1])
        Ap = (Bp[0] + Ax, Bp[1] - Ay)
        cen = _cen([Ap, Bp, Cp])
        cap = ["圖1 原三角形", "圖2 作法甲", "圖3 作法乙"][cell]
        f.put(x0 + 90, y0 + 211, cap)
        if cell == 0:
            f.poly([Ap, Bp, Cp])
            f.arc(Bp, Cp, Ap, 1, 22)
            f.arc(Cp, Bp, Ap, 2, 22)
            for q_, nm in ((Ap, "A"), (Bp, "B"), (Cp, "C")):
                f.vlabel(q_, nm, cen)
            f.alabel(Bp, Cp, Ap, "%d°" % b, ks=(40, 48))
            f.alabel(Cp, Bp, Ap, "%d°" % c, ks=(40, 48))
            f.slabel(Bp, Cp, str(m), cen)
            continue
        f.poly([Ap, Bp, Cp], fill="#fafafa", col="#b8c2d3", w=1.2)
        if cell == 1:
            Dp = (Ap[0], Bp[1] + Ay)
            f.poly([Bp, Cp, Dp])
            f.arc(Bp, Cp, Dp, 1, 22)
            f.arc(Cp, Bp, Dp, 2, 22)
        else:
            Dp = (Bp[0] + Lpx / 2.0, Bp[1] + Lpx * math.sqrt(3) / 2.0)
            f.poly([Bp, Cp, Dp])
            f.carc(Bp, Lpx, -72, -48, col="#0b6e4f")
            f.carc(Cp, Lpx, -132, -108, col="#0b6e4f")
        cm = _cen([Bp, Cp, Dp])
        for q_, nm in ((Ap, "A"), (Bp, "B"), (Cp, "C")):
            f.vlabel(q_, nm, cen)
        f.vlabel(Dp, "D", cm)
    swap = r.random() < 0.5
    S1 = "兩角及其夾邊對應相等(ASA)"
    S2 = M("BD=CD=BC") + ",%s 是正三角形,但 %s 不是正三角形,故不全等" % (M("\\triangle DBC"), M("\\triangle ABC"))
    S3 = "只有 %s 相等,其餘條件不足,無法判定全等" % M(_ov("BC"))
    t1, l1 = _choice(r, [S1, S2, S3], 0)
    t2, l2 = _choice(r, [S1, S2, S3], 1)
    dm = {"甲": ("甲", "是", t1, l1), "乙": ("乙", "否", t2, l2)}
    seq = ["乙", "甲"] if swap else ["甲", "乙"]
    intro = ("%s 中 %s,%s,%s(圖1,且 %s 不是正三角形)。在 BC 的另一側作點 D:"
             "作法甲:作 %s、%s,兩邊交於 D(圖2);"
             "作法乙:分別以 B、C 為圓心、BC 為半徑畫弧,兩弧交於 D(圖3)。"
             % (M("\\triangle ABC"), M(_ag("B") + "=" + _dg(b)), M(_ag("C") + "=" + _dg(c)), M(_ov("BC") + "=" + str(m)),
                M("\\triangle ABC"), M(_ag("CBD") + "=" + _ag("ABC")), M(_ag("BCD") + "=" + _ag("ACB"))))
    items, ans = [], []
    for nm in seq:
        _, yn, txt, L = dm[nm]
        items.append(_I("作法%s 是否全等" % nm, "作法%s:%s 與 %s 是否全等?" % (nm, M("\\triangle DBC"), M("\\triangle ABC"))))
        items.append(_I("作法%s 理由" % nm, "作法%s 的判斷理由是:%s" % (nm, txt)))
        ans += [yn, L]
    ref = ["作法甲:兩角及其夾邊對應相等,ASA 全等。", "作法乙:D 與 B、C 距離都等於 BC,△DBC 為正三角形,與非正三角形 △ABC 不全等。"]
    return _res(intro, items, ans, ref, f, "原三角形與兩種作圖方法示意圖")


_G = {1: g1, 2: g2, 3: g3, 4: g4, 5: g5, 6: g6, 7: g7, 8: g8, 9: g9, 10: g10, 11: g11, 12: g12,
      13: g13, 14: g14, 15: g15, 16: g16, 17: g17, 18: g18, 19: g19, 20: g20, 21: g21, 22: g22,
      23: g23, 24: g24}

# ---------------------------------------------------------------- public API


def _rng(op, seed):
    return random.Random("%s|%s|%d" % (DOMAIN, op, seed))


def _check_seed(seed):
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an int")


def _core(order, seed):
    spec = _SPEC[order]
    G = _G[order](_rng(spec["op"], seed))
    assert len(G["items"]) == len(spec["modes"]) == len(G["ans"])
    return spec, G


def build(*, seed, domain_operation, constraints=None):
    _check_seed(seed)
    if domain_operation not in _BY_OP:
        raise ValueError("unknown domain_operation: %r" % (domain_operation,))
    if constraints is not None and not isinstance(constraints, dict):
        raise ValueError("constraints must be a dict or None")
    order = _BY_OP[domain_operation]
    spec, G = _core(order, seed)
    return {"domain_operation": domain_operation,
            "answer": dict(("part_%d" % (i + 1), a) for i, a in enumerate(G["ans"])),
            "givens": {"seed": seed, "source_anchor_id": spec["anchor"]}}


def validate(envelope):
    try:
        if not isinstance(envelope, dict) or set(envelope) != {"domain_operation", "answer", "givens"}:
            return False
        g = envelope["givens"]
        if not isinstance(g, dict) or set(g) != {"seed", "source_anchor_id"}:
            return False
        op = envelope["domain_operation"]
        if op not in _BY_OP or isinstance(g["seed"], bool) or not isinstance(g["seed"], int):
            return False
        if g["source_anchor_id"] != _SPEC[_BY_OP[op]]["anchor"]:
            return False
        return build(seed=g["seed"], domain_operation=op) == envelope
    except Exception:
        return False


def generate(order, seed):
    if order not in _SPEC:
        raise ValueError("order must be 1..24")
    _check_seed(seed)
    spec, G = _core(order, seed)
    lines = [G["intro"]]
    parts, ans = [], {}
    for i, (md, (label, text), a) in enumerate(zip(spec["modes"], G["items"], G["ans"])):
        key = "part_%d" % (i + 1)
        ans[key] = a
        lines.append("(%d) %s" % (i + 1, text))
        p = {"key": key, "label": label}
        if md == "n":
            p.update({"checker": "rational_checker", "checker_key": "rational_checker",
                      "equivalence_type": "numeric_equivalence"})
        else:
            p.update({"checker": "text_short_checker", "checker_key": "text_short_checker",
                      "equivalence_type": "normalized_string", "input_type": "select", "ui": "buttons",
                      "choices": ["是", "否"] if md == "y" else ["A", "B", "C"]})
        parts.append(p)
    q = "\n".join(lines)
    return {"question_text": q, "question": q,
            "correct_answer": "; ".join("%s=%s" % (k, v) for k, v in ans.items()),
            "answer": ans, "answer_type": "multi_part", "presentation_mode": "multiple_inputs",
            "component_id": spec["anchor"], "problem_type_id": spec["op"], "source_kind": spec["stage"],
            "variation_available": True, "handwriting_allowed": True,
            "answer_contract": {"answer_type": "multi_part", "checker": "multi_part_answer_checker", "parts": parts},
            "reference_solution": G["ref"],
            "visual": {"type": "svg", "svg": G["svg"], "alt": G["alt"], "layout_clashes": G["clash"]},
            "diagram_svg": G["svg"]}


def adapt(matrix, *, domain_operation, **_):
    if domain_operation not in _BY_OP:
        raise ValueError("unknown domain_operation: %r" % (domain_operation,))
    seed = 0
    if isinstance(matrix, dict):
        seed = matrix.get("seed", matrix.get("givens", {}).get("seed", 0) if isinstance(matrix.get("givens"), dict) else 0)
    elif isinstance(matrix, int) and not isinstance(matrix, bool):
        seed = matrix
    return generate(_BY_OP[domain_operation], seed)


import json as _host_json
import base64
import random
import re as _host_re
_raw_generate=generate
SCOPE=('junior_high', '數學2下', '3 三角形的基本性質', '3-3 三角形的全等性質')
DOMAIN_KEY='junior_high.kangxuan_2down_33_triangle_congruence'
FORMAL={r["operation"]:r for r in ({'order': 1, 'operation': 'junior_kx_2down_33_src01', 'skill_id': 'jh_數學2下_MeaningOfCongruentTriangles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-3_example_001_001', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'number')}, {'order': 2, 'operation': 'junior_kx_2down_33_src02', 'skill_id': 'jh_數學2下_MeaningOfCongruentTriangles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-3_in_class_practice_001_002', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number')}, {'order': 3, 'operation': 'junior_kx_2down_33_src03', 'skill_id': 'jh_數學2下_SSSCongruencePostulate', 'source_anchor_id': 'junior_high_math_jh_2_down_3-3_example_002_003', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'yes_no', 'A_B_C')}, {'order': 4, 'operation': 'junior_kx_2down_33_src04', 'skill_id': 'jh_數學2下_SSSCongruencePostulate', 'source_anchor_id': 'junior_high_math_jh_2_down_3-3_in_class_practice_002_004', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 5, 'operation': 'junior_kx_2down_33_src05', 'skill_id': 'jh_數學2下_SASCongruencePostulate', 'source_anchor_id': 'junior_high_math_jh_2_down_3-3_example_003_005', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'yes_no', 'A_B_C')}, {'order': 6, 'operation': 'junior_kx_2down_33_src06', 'skill_id': 'jh_數學2下_SASCongruencePostulate', 'source_anchor_id': 'junior_high_math_jh_2_down_3-3_in_class_practice_003_006', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'number')}, {'order': 7, 'operation': 'junior_kx_2down_33_src07', 'skill_id': 'jh_數學2下_RHSCongruencePostulate', 'source_anchor_id': 'junior_high_math_jh_2_down_3-3_example_004_007', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 8, 'operation': 'junior_kx_2down_33_src08', 'skill_id': 'jh_數學2下_RHSCongruencePostulate', 'source_anchor_id': 'junior_high_math_jh_2_down_3-3_in_class_practice_004_008', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 9, 'operation': 'junior_kx_2down_33_src09', 'skill_id': 'jh_數學2下_ASACongruencePostulate', 'source_anchor_id': 'junior_high_math_jh_2_down_3-3_example_005_009', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'number')}, {'order': 10, 'operation': 'junior_kx_2down_33_src10', 'skill_id': 'jh_數學2下_ASACongruencePostulate', 'source_anchor_id': 'junior_high_math_jh_2_down_3-3_in_class_practice_005_010', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'number')}, {'order': 11, 'operation': 'junior_kx_2down_33_src11', 'skill_id': 'jh_數學2下_AASCongruenceTheorem', 'source_anchor_id': 'junior_high_math_jh_2_down_3-3_example_006_011', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'number')}, {'order': 12, 'operation': 'junior_kx_2down_33_src12', 'skill_id': 'jh_數學2下_AASCongruenceTheorem', 'source_anchor_id': 'junior_high_math_jh_2_down_3-3_in_class_practice_006_012', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'number')}, {'order': 13, 'operation': 'junior_kx_2down_33_src13', 'skill_id': 'jh_數學2下_ApplicationsOfTriangleCongruence', 'source_anchor_id': 'junior_high_math_jh_2_down_3-3_example_007_013', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'number')}, {'order': 14, 'operation': 'junior_kx_2down_33_src14', 'skill_id': 'jh_數學2下_ApplicationsOfTriangleCongruence', 'source_anchor_id': 'junior_high_math_jh_2_down_3-3_in_class_practice_007_014', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'number')}, {'order': 15, 'operation': 'junior_kx_2down_33_src15', 'skill_id': 'jh_數學2下_MeaningOfCongruentTriangles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-3_in_class_practice_008_015', 'source_kind': 'in_class_practice', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 16, 'operation': 'junior_kx_2down_33_src16', 'skill_id': 'jh_數學2下_PropertiesOfCongruentTriangles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-3_in_class_practice_009_016', 'source_kind': 'in_class_practice', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 17, 'operation': 'junior_kx_2down_33_src17', 'skill_id': 'jh_數學2下_PropertiesOfCongruentTriangles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-3_in_class_practice_010_017', 'source_kind': 'in_class_practice', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 18, 'operation': 'junior_kx_2down_33_src18', 'skill_id': 'jh_數學2下_PropertiesOfCongruentTriangles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-3_in_class_practice_011_018', 'source_kind': 'in_class_practice', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 19, 'operation': 'junior_kx_2down_33_src19', 'skill_id': 'jh_數學2下_MeaningOfCongruentTriangles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-3_exercise_001_019', 'source_kind': 'textbook_exercise', 'stage': 'assessment', 'assessment_position': 1, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 20, 'operation': 'junior_kx_2down_33_src20', 'skill_id': 'jh_數學2下_PropertiesOfCongruentTriangles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-3_exercise_002_020', 'source_kind': 'textbook_exercise', 'stage': 'assessment', 'assessment_position': 2, 'grading': 'objective', 'modes': ('number', 'A_B_C', 'number', 'A_B_C', 'number', 'A_B_C', 'number', 'A_B_C', 'number', 'A_B_C')}, {'order': 21, 'operation': 'junior_kx_2down_33_src21', 'skill_id': 'jh_數學2下_RHSCongruencePostulate', 'source_anchor_id': 'junior_high_math_jh_2_down_3-3_exercise_003_021', 'source_kind': 'textbook_exercise', 'stage': 'assessment', 'assessment_position': 3, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C', 'A_B_C', 'A_B_C')}, {'order': 22, 'operation': 'junior_kx_2down_33_src22', 'skill_id': 'jh_數學2下_ApplicationsOfTriangleCongruence', 'source_anchor_id': 'junior_high_math_jh_2_down_3-3_exercise_004_022', 'source_kind': 'textbook_exercise', 'stage': 'assessment', 'assessment_position': 4, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'number')}, {'order': 23, 'operation': 'junior_kx_2down_33_src23', 'skill_id': 'jh_數學2下_ApplicationsOfTriangleCongruence', 'source_anchor_id': 'junior_high_math_jh_2_down_3-3_exercise_005_023', 'source_kind': 'textbook_exercise', 'stage': 'assessment', 'assessment_position': 5, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'number')}, {'order': 24, 'operation': 'junior_kx_2down_33_src24', 'skill_id': 'jh_數學2下_PropertiesOfCongruentTriangles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-3_exercise_006_024', 'source_kind': 'textbook_exercise', 'stage': 'assessment', 'assessment_position': 6, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'yes_no', 'A_B_C')})}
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
