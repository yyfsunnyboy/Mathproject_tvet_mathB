# -*- coding: utf-8 -*-
"""Candidate generator for junior-high Math 2-down, 3-1 (triangle / polygon angles).
Standalone, standard library only. Original sanitized inline SVG, no external assets."""
import math
import random
import html
from fractions import Fraction as F

DOMAIN_KEY = "junior_kangxuan_2down_31_triangle_polygon_angles"
_N = "AngleClassificationAndRelationships"
_T = "InteriorAndExteriorAnglesOfTriangles"
_G = "InteriorAndExteriorAnglesOfNgon"
# (order, kind, idx, stage, skill, modes)  modes: n number, y yes_no, a A_B_C, e expression
ROWS = [
    (3, 'e', 1, 'b', _N, 'nn'), (4, 'p', 3, 'a', _N, 'an'), (5, 'p', 4, 'a', _N, 'ya'),
    (6, 'p', 5, 'a', _N, 'nnnnyyy'), (7, 'p', 6, 'a', _T, 'n'), (8, 'p', 7, 'a', _T, 'nn'),
    (9, 'e', 2, 'b', _T, 'n'), (10, 'p', 8, 'a', _T, 'n'), (11, 'p', 9, 'a', _T, 'n'),
    (12, 'e', 3, 'b', _T, 'n'), (13, 'p', 10, 'a', _T, 'n'), (14, 'e', 4, 'b', _T, 'aa'),
    (15, 'p', 11, 'a', _T, 'n'), (16, 'e', 5, 'b', _T, 'aa'), (17, 'p', 12, 'a', _T, 'n'),
    (18, 'p', 13, 'a', _G, 'n'), (19, 'p', 14, 'a', _G, 'ya'), (20, 'p', 15, 'a', _G, 'n'),
    (21, 'e', 6, 'b', _G, 'n'), (22, 'p', 16, 'a', _G, 'n'), (23, 'e', 7, 'b', _G, 'n'),
    (24, 'p', 17, 'a', _G, 'n'), (25, 'p', 18, 'b', _N, 'y'), (26, 'p', 19, 'b', _T, 'y'),
    (27, 'p', 20, 'b', _T, 'y'), (28, 'p', 21, 'b', _G, 'y'), (29, 'p', 22, 'b', _G, 'y'),
    (30, 'x', 1, 's', _N, 'nnee'), (31, 'x', 2, 's', _T, 'n'), (32, 'x', 3, 's', _T, 'n'),
    (33, 'x', 4, 's', _T, 'n'), (34, 'x', 5, 's', _G, 'nnn'), (35, 'x', 6, 's', _G, 'n'),
    (36, 'x', 7, 's', _G, 'yaya'),
]
_KIND = {'e': ('example', 'textbook_example'), 'p': ('in_class_practice', 'in_class_practice'),
         'x': ('exercise', 'textbook_exercise')}
_STAGE = {'b': 'basic', 'a': 'advanced', 's': 'assessment'}
NS = [("A", "B", "C", "D", "E"), ("P", "Q", "R", "S", "T"), ("X", "Y", "Z", "W", "V")]


def op_name(order):
    return "junior_kx_2down_31_src%02d" % order


def anchor_of(row):
    return "junior_high_math_jh_2_down_3-1_%s_%03d_%03d" % (_KIND[row[1]][0], row[2], row[0])


OPERATIONS = [op_name(t[0]) for t in ROWS]


def _row(op):
    for t in ROWS:
        if op_name(t[0]) == op:
            return t
    raise ValueError("unknown domain_operation: %r" % (op,))


# ---------------------------------------------------------------- text helpers
def num(x):
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def dg(x):
    return "$%s^\\circ$" % x


def ag(n):
    return "$\\angle %s$" % n


def lin(a, b):
    s = "x" if a == 1 else "%dx" % a
    return s + ("" if b == 0 else ("+%d" % b if b > 0 else "%d" % b))


def YN(b):
    return "是" if b else "否"


def opts(r, good, bad):
    xs = [good] + list(bad)
    r.shuffle(xs)
    return "ABC"[xs.index(good)], "\n".join("%s. %s" % ("ABC"[i], t) for i, t in enumerate(xs))


# ---------------------------------------------------------------- geometry / svg
def _dir(v, p):
    return math.degrees(math.atan2(-(p[1] - v[1]), p[0] - v[0]))


def meas(v, p, q):
    a = math.atan2(p[1] - v[1], p[0] - v[0]) - math.atan2(q[1] - v[1], q[0] - v[0])
    a = abs(math.degrees(a)) % 360
    return 360 - a if a > 180 else a


def ring(v, a, rs, offs):
    return [(v[0] + r * math.cos(math.radians(a + o)), v[1] - r * math.sin(math.radians(a + o)))
            for r in rs for o in offs]


_WIDE = (0, 12, -12, 25, -25, 40, -40, 60, -60, 90, -90, 135, -135, 180)


def fit(pts, W, H, pad):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    k = min((W - 2 * pad) / max(max(xs) - min(xs), 1e-9), (H - 2 * pad) / max(max(ys) - min(ys), 1e-9))
    ox = (W - k * (max(xs) + min(xs))) / 2
    oy = (H + k * (max(ys) + min(ys))) / 2
    return lambda p: (ox + k * p[0], oy - k * p[1])


def tri(a):
    """math-coordinate triangle [A,B,C] with angles a[0],a[1],a[2] at A,B,C; B=(0,0), C=(100,0)."""
    A, B, C = [math.radians(x) for x in a]
    c = 100 * math.sin(C) / math.sin(A)
    return [(c * math.cos(B), c * math.sin(B)), (0.0, 0.0), (100.0, 0.0)]


class Svg(object):
    def __init__(s, W=360, H=240):
        s.W, s.H, s.e, s.tb, s.sg, s.ck, s.nb = W, H, [], [], [], [], 0

    def line(s, a, b, w=2, c="#1f3a5f", dash=False):
        d = ' stroke-dasharray="5 4"' if dash else ''
        s.e.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" stroke-width="%s" '
                   'stroke-linecap="round"%s/>' % (a[0], a[1], b[0], b[1], c, w, d))
        s.sg.append((a, b))

    def poly(s, ps, **k):
        for i in range(len(ps)):
            s.line(ps[i], ps[(i + 1) % len(ps)], **k)

    def chk(s, v, p, q, e):
        s.ck.append((v, p, q, e))

    def arc(s, v, p, q, r):
        a1, a2 = _dir(v, p), _dir(v, q)
        d = (a2 - a1) % 360
        if d > 180:
            a1, a2, d = a2, a1, 360 - d
        pt = lambda a: (v[0] + r * math.cos(math.radians(a)), v[1] - r * math.sin(math.radians(a)))
        p0, p1 = pt(a1), pt(a1 + d)
        s.e.append('<path d="M%.2f %.2f A%.1f %.1f 0 0 0 %.2f %.2f" fill="none" stroke="#c0392b" '
                   'stroke-width="1.6"/>' % (p0[0], p0[1], r, r, p1[0], p1[1]))
        return a1 + d / 2

    def arrow(s, a, b, t=.5, col="#2e7d32"):
        d = math.dist(a, b)
        x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        ux, uy = (b[0] - a[0]) / d, (b[1] - a[1]) / d
        q = [(x + ux * 8, y + uy * 8), (x - ux * 5 - uy * 5, y - uy * 5 + ux * 5),
             (x - ux * 5 + uy * 5, y - uy * 5 - ux * 5)]
        s.e.append('<polygon points="%s" fill="%s"/>' % (" ".join("%.2f,%.2f" % p for p in q), col))

    def _box(s, x, y, t, fs):
        w = sum(fs * (1.0 if ord(c) > 255 else .6) for c in t)
        return (x - w / 2 - 1, y - fs * .55, x + w / 2 + 1, y + fs * .55)

    def _bad(s, b):
        hard = 0
        if b[0] < 2 or b[1] < 2 or b[2] > s.W - 2 or b[3] > s.H - 2:
            hard += 1
        for o in s.tb:
            if b[0] < o[2] + 2 and o[0] < b[2] + 2 and b[1] < o[3] + 2 and o[1] < b[3] + 2:
                hard += 1
        soft = 0
        for (p, q) in s.sg:
            n = max(1, int(math.dist(p, q) / 2))
            for i in range(n + 1):
                x, y = p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n
                if b[0] <= x <= b[2] and b[1] <= y <= b[3]:
                    soft += 1
                    break
        return hard * 10 + soft

    def text(s, t, cands, fs=14, col="#111"):
        best = None
        for (x, y) in cands:
            b = s._box(x, y, t, fs)
            k = s._bad(b)
            if best is None or k < best[0]:
                best = (k, x, y, b)
            if k == 0:
                break
        k, x, y, b = best
        if k >= 10:
            s.nb += 1
        s.tb.append(b)
        s.e.append('<text x="%.2f" y="%.2f" dy=".35em" font-size="%d" text-anchor="middle" fill="%s">%s</text>'
                   % (x, y, fs, col, html.escape(t)))

    def mark(s, v, p, q, r, t=None, fs=13):
        a = s.arc(v, p, q, r)
        if t:
            w = 3.6 * len(t)
            s.text(t, ring(v, a, (r + 8 + w, r + 16 + w, r + 26 + w), _WIDE), fs, "#b03a2e")

    def vl(s, P, t, cen, fs=15):
        s.text(t, ring(P, _dir(cen, P), (13, 19, 25), (0, 15, -15, 30, -30, 60, -60, 90, -90, 135, -135, 180)),
               fs, "#222")

    def out(s, label):
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="100%%" '
                'style="max-width:%dpx;height:auto" role="img" aria-label="%s" font-family="sans-serif">%s</svg>'
                % (s.W, s.H, s.W, html.escape(label), "".join(s.e)))


def _cen(P):
    return (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P))


# ---------------------------------------------------------------- generators
def g03(r, sd):
    a = r.choice([x for x in range(15, 76) if x != 45])
    b, c = 90 - a, 90 + a
    s = "已知 %s 是銳角,%s=%s。%s 是 %s 的餘角,%s 是 %s 的補角。請分別求 %s 與 %s 的度數。" % (
        ag("A"), ag("A"), dg(a), ag("B"), ag("A"), ag("C"), ag("B"), ag("B"), ag("C"))
    return dict(s=s, p=[(b, "(1) ∠B 的度數"), (c, "(2) ∠C 的度數")],
                sol=["∠B = 90° − %d° = %d°" % (a, b), "∠C = 180° − %d° = %d°" % (b, c)])


def g04(r, sd):
    b = r.randrange(10, 81)
    a = b + 90 if sd % 6 == 0 else r.choice([x for x in list(range(20, 90)) + list(range(91, 161)) if x != b + 90])
    sa, cb = 180 - a, 90 - b
    ans = "C" if sa == cb else ("A" if sa > cb else "B")
    s = ("已知 %s=%s,%s=%s(%s 為銳角)。比較「%s 的補角」與「%s 的餘角」:\nA. %s 的補角較大\nB. %s 的餘角較大\n"
         "C. 兩者一樣大\n(1) 請選出正確的選項。(2) 兩者相差幾度?") % (ag("A"), dg(a), ag("B"), dg(b), ag("B"),
                                                         ag("A"), ag("B"), ag("A"), ag("B"))
    return dict(s=s, p=[(ans, "(1) 選項"), (abs(sa - cb), "(2) 相差的度數")],
                sol=["∠A 的補角 = 180° − %d° = %d°" % (a, sa), "∠B 的餘角 = 90° − %d° = %d°" % (b, cb),
                     "差 = %d°" % abs(sa - cb)])


def g05(r, sd):
    a = r.choice([x for x in list(range(40, 90)) + list(range(91, 141)) if x != 90])
    S = Svg(360, 165)
    for i, tt in enumerate(("情形一", "情形二")):
        O = (90 + 180 * i, 88)
        S.text(tt, [(O[0], 152)], 13, "#555")
        da = {"B": 90, "A": 90 + a, "C": (90 + a - 180) if i == 0 else (90 + 180 - a)}
        tips = {k: (O[0] + 58 * math.cos(math.radians(v)), O[1] - 58 * math.sin(math.radians(v))) for k, v in da.items()}
        for k in "ABC":
            S.line(O, tips[k])
        S.chk(O, tips["B"], tips["A"], a)
        S.chk(O, tips["B"], tips["C"], 180 - a)
        S.mark(O, tips["B"], tips["A"], 20, "%d°" % a)
        S.mark(O, tips["B"], tips["C"], 34, "%d°" % (180 - a))
        for k in "ABC":
            S.vl(tips[k], k, O)
    good, o = opts(r, "兩角可以在公共射線的同一側,此時 A、O、C 不在同一直線上,所以不一定共線",
                   ["因為兩角的和是 180°,所以 A、O、C 一定共線", "只有當兩個角相等時,A、O、C 才會共線"])
    s = ("∠AOB 與 ∠BOC 有公共射線 OB,且 ∠AOB=%s,∠BOC=%s(兩角和為 180°)。題目沒有說明 A、C 在 OB 的哪一側。"
         "圖為兩種可能的擺法。\n(1) A、O、C 三點一定在同一直線上嗎?\n(2) 選出正確的理由:\n%s") % (dg(a), dg(180 - a), o)
    return dict(s=s, p=[("否", "(1) 是否一定共線"), (good, "(2) 理由")], sv=S,
                sol=["兩角和為 180° 只說明角度,若 A、C 在 OB 同側(情形二)則不共線。", "所以不一定共線,理由為 %s。" % good])


def g06(r, sd):
    a1, a3 = r.randrange(25, 71), r.randrange(25, 71)
    a2 = 180 - a1 - a3
    S = Svg(300, 410)
    O, L, th = (150, 100), 84, r.randrange(0, 50)
    rs = [th, th + a1, th + a1 + a2]
    rs = rs + [x + 180 for x in rs]
    tips = [(O[0] + L * math.cos(math.radians(x)), O[1] - L * math.sin(math.radians(x))) for x in rs]
    for i in range(3):
        S.line(tips[i], tips[i + 3])
    vals = [a1, a2, a3, a1, a2, a3]
    for i in range(6):
        p, q = i, (i + 1) % 6
        S.chk(O, tips[p], tips[q], vals[i])
        m = S.arc(O, tips[p], tips[q], 20)
        S.text(str(i + 1), ring(O, m, (38, 46, 54, 62), (0, 6, -6, 12, -12)), 13, "#b03a2e")
    S.text("圖一", [(28, 14)], 13, "#555")
    O2, f1, sw = (150, 305), r.randrange(0, 40), r.randrange(66, 85)
    t1 = r.randrange(22, sw - 21)
    t2 = r.choice([t for t in range(22, sw - 21) if abs(t - t1) >= 6])
    E = {"e1": f1, "e2": f1 + sw, "e1p": f1 + 180, "e2p": f1 + sw + 180, "r1": f1 + t1, "r2": f1 + 180 + t2}
    T = {}
    for k, v in E.items():
        ln = 72 if k[0] == "r" else 86
        T[k] = (O2[0] + ln * math.cos(math.radians(v)), O2[1] - ln * math.sin(math.radians(v)))
    S.line(T["e1"], T["e1p"])
    S.line(T["e2"], T["e2p"])
    S.line(O2, T["r1"], 2, "#b3541e")
    S.line(O2, T["r2"], 2, "#b3541e")
    S.text("圖二", [(28, 222)], 13, "#555")
    defs = [("e1", "e2", sw, 58), ("e1p", "e2p", sw, 58), ("e1", "r1", t1, 30), ("e1p", "r2", t2, 30),
            ("r1", "e2", sw - t1, 30), ("r2", "e2p", sw - t2, 30)]
    ids = list(range(1, 7))
    r.shuffle(ids)
    for i, (p, q, v, rad) in enumerate(defs):
        S.chk(O2, T[p], T[q], v)
        m = S.arc(O2, T[p], T[q], rad)
        S.text(str(ids[i]), ring(O2, m, (rad + 12, rad + 20, rad + 28), (0, 5, -5, 10, -10, 15, -15, 22, -22)), 13, "#b03a2e")
    pairs = [(ids[0], ids[1], True), (ids[2], ids[3], False), (ids[4], ids[5], False)]
    r.shuffle(pairs)
    s = ("圖一中三條相異直線交於同一點,把周圍分成編號 1~6 的六個角。已知 %s=%s,%s=%s。\n"
         "(1)~(4) 依序求 ∠2、∠4、∠5、∠6 的度數。\n"
         "圖二中兩條直線相交,另有兩條不在同一直線上的射線(橘色)。(5)~(7) 判斷下列兩角是否為對頂角:\n"
         "(5) ∠%d 與 ∠%d  (6) ∠%d 與 ∠%d  (7) ∠%d 與 ∠%d") % (
        ag(1), dg(a1), ag(3), dg(a3), pairs[0][0], pairs[0][1], pairs[1][0], pairs[1][1], pairs[2][0], pairs[2][1])
    p = [(a2, "(1) ∠2 的度數"), (a1, "(2) ∠4 的度數"), (a2, "(3) ∠5 的度數"), (a3, "(4) ∠6 的度數")]
    for i, pr in enumerate(pairs):
        p.append((YN(pr[2]), "(%d) ∠%d 與 ∠%d 是否為對頂角" % (5 + i, pr[0], pr[1])))
    return dict(s=s, p=p, sv=S, sol=["∠1+∠2+∠3=180°,所以 ∠2=%d°" % a2, "對頂角相等:∠4=∠1、∠5=∠2、∠6=∠3",
                                     "對頂角必須由兩條直線形成;含有橘色射線的角不是對頂角。"])


def g07(r, sd):
    for _ in range(100):
        x = r.randrange(8, 31)
        t = [r.randrange(30, 81), r.randrange(30, 81)]
        t.append(180 - sum(t))
        a = [r.choice([1, 2, 3]) for _ in range(3)]
        b = [v - k * x for v, k in zip(t, a)]
        if t[2] >= 20 and len(set(t)) > 1 and sum(1 for v in b if v == 0) <= 1 and all(abs(v) <= 120 for v in b):
            break
    ex = ["$(%s)^\\circ$" % lin(a[i], b[i]) for i in range(3)]
    s = "三角形 ABC 的三個內角為 ∠A=%s,∠B=%s,∠C=%s,且三個角都是正的。求 x 的值。" % tuple(ex)
    return dict(s=s, p=[(x, "x 的值")], sol=["三內角和 180°:(%s)+(%s)+(%s)=180" % tuple(lin(a[i], b[i]) for i in range(3)),
                                         "解得 x=%d" % x])


def g08(r, sd):
    v = r.randrange(35, 116)
    p = r.randrange(25, 180 - v - 24)
    k, cw, nm = r.randrange(3), r.random() < .5, r.choice(NS)[:3]
    angs = [0, 0, 0]
    o = [i for i in range(3) if i != k]
    angs[k], angs[o[0]], angs[o[1]] = v, p, 180 - v - p
    pts = tri(angs)
    f = fit(pts, 300, 230, 36)
    P = [f(q) for q in pts]
    S = Svg(300, 230)
    S.poly(P)
    seq = [0, 2, 1] if cw else [0, 1, 2]
    for i in range(3):
        S.arrow(P[seq[i]], P[seq[(i + 1) % 3]], .5)
        S.chk(P[i], P[(i + 1) % 3], P[(i + 2) % 3], angs[i])
    S.mark(P[k], P[o[0]], P[o[1]], 24, "%d°" % v)
    for i in range(3):
        S.vl(P[i], nm[i], _cen(P))
    route = " → ".join(nm[i] for i in seq + [seq[0]])
    s = ("小安沿著三角形路線 %s 走一圈(圖中箭頭為前進方向)。頂點 %s 處的內角是 %s。\n"
         "(1) 在頂點 %s 處,前進方向要轉幾度?(2) 在另外兩個頂點處,轉的角度(取正值)合計幾度?") % (route, nm[k], dg(v), nm[k])
    return dict(s=s, p=[(180 - v, "(1) 在 %s 處轉的角度" % nm[k]), (180 + v, "(2) 另兩處轉角之和")], sv=S,
                sol=["轉角是內角的補角:180° − %d° = %d°" % (v, 180 - v), "走一圈共轉 360°,另兩處合計 360° − %d° = %d°" % (180 - v, 180 + v)])


def g09(r, sd):
    c = []
    for p in range(1, 10):
        for q in range(p, 10):
            for t in range(q, 10):
                if p < t < p + q and 360 % (p + q + t) == 0:
                    c.append((p, q, t))
    p, q, t = r.choice(c)
    ans = 180 - F(360 * p, p + q + t)
    s = "三角形三個外角(每個頂點取一個)的度數比為 %d : %d : %d。求這個三角形最大的內角度數。" % (p, q, t)
    return dict(s=s, p=[(ans, "最大內角的度數")], sol=["外角和 360°,最小外角 = 360° × %d/%d" % (p, p + q + t),
                                                "最大內角對應最小外角:180° − 最小外角 = %s°" % num(ans)])


def g10(r, sd):
    while True:
        e1, e2 = r.randrange(100, 171), r.randrange(100, 171)
        if 200 <= e1 + e2 <= 340:
            break
    e3 = 360 - e1 - e2
    ans = 180 - max(e1, e2, e3)
    s = "三角形的三個外角(每個頂點取一個)中,有兩個外角分別為 %s 與 %s。求這個三角形最小的內角度數。" % (dg(e1), dg(e2))
    return dict(s=s, p=[(ans, "最小內角的度數")], sol=["第三個外角 = 360° − %d° − %d° = %d°" % (e1, e2, e3),
                                                 "最大外角對應最小內角:180° − %d° = %d°" % (max(e1, e2, e3), ans)])


def g11(r, sd):
    nm = r.choice(NS)[:4]
    A, B = r.randrange(25, 86), r.randrange(25, 86)
    while A + B > 160:
        B = r.randrange(25, 86)
    C = 180 - A - B
    pts = tri([A, B, C])
    pts.append((140.0, 0.0))
    f = fit(pts, 330, 220, 34)
    P = [f(q) for q in pts]
    S = Svg(330, 220)
    S.poly(P[:3])
    S.line(P[2], P[3])
    S.chk(P[1], P[0], P[2], B)
    S.chk(P[0], P[1], P[2], A)
    S.chk(P[2], P[0], P[3], A + B)
    S.chk(P[2], P[1], P[3], 180)
    S.mark(P[0], P[1], P[2], 24, "%d°" % A)
    S.mark(P[1], P[0], P[2], 26, "%d°" % B)
    S.mark(P[2], P[0], P[3], 26, "?")
    for i in range(3):
        S.vl(P[i], nm[i], _cen(P[:3]))
    S.vl(P[3], nm[3], P[2])
    s = "三角形 %s%s%s 的 %s%s 邊延長到 %s 點。已知 ∠%s=%s,∠%s=%s。求外角 ∠%s%s%s(圖中標 ?)的度數。" % (
        nm[0], nm[1], nm[2], nm[1], nm[2], nm[3], nm[0], dg(A), nm[1], dg(B), nm[0], nm[2], nm[3])
    return dict(s=s, p=[(A + B, "外角的度數")], sv=S, sol=["外角等於不相鄰兩內角的和", "%d° + %d° = %d°" % (A, B, A + B)])


def g12(r, sd):
    k = r.randrange(2, 6)
    A = r.randrange(8, 31)
    while (k + 1) * A > 170:
        A -= 1
    E = (k + 1) * A
    s = "三角形 ABC 中,頂點 B 的外角為 %s,且 ∠C 的度數是 ∠A 的 %d 倍。求 ∠A 的度數。" % (dg(E), k)
    return dict(s=s, p=[(A, "∠A 的度數")], sol=["B 的外角 = ∠A + ∠C = (1+%d)∠A = %d°" % (k, E), "∠A = %d° ÷ %d = %d°" % (E, k + 1, A)])


def g13(r, sd):
    nm = r.choice(NS)
    A = r.randrange(30, 101)
    B = r.randrange(25, min(70, 160 - A) + 1)
    C = 180 - A - B
    eA = 180 - A
    pts = tri([A, B, C])
    Pa, Pb, Pc = pts
    pts += [(Pc[0] + 45, 0.0), (Pa[0] + .35 * (Pa[0] - Pb[0]), Pa[1] + .35 * (Pa[1] - Pb[1]))]
    f = fit(pts, 340, 230, 34)
    P = [f(q) for q in pts]
    S = Svg(340, 230)
    S.poly(P[:3])
    S.line(P[2], P[3])
    S.line(P[0], P[4])
    S.chk(P[0], P[4], P[2], eA)
    S.chk(P[2], P[0], P[3], A + B)
    S.chk(P[1], P[0], P[2], B)
    S.mark(P[0], P[4], P[2], 24, "%d°" % eA)
    S.mark(P[2], P[0], P[3], 26, "?")
    for i in range(3):
        S.vl(P[i], nm[i], _cen(P[:3]))
    S.vl(P[3], nm[3], P[2])
    S.vl(P[4], nm[4], P[0])
    s = ("三角形 %s%s%s 中,延長 %s%s 到 %s、延長 %s%s 到 %s,得到 %s 與 %s 處的外角。已知 %s 處的外角 ∠%s%s%s=%s。"
         "求 (∠%s%s%s − ∠%s) 的度數,其中 ∠%s%s%s 為 %s 處的外角(圖中標 ?)。") % (
        nm[0], nm[1], nm[2], nm[1], nm[2], nm[3], nm[1], nm[0], nm[4], nm[0], nm[2], nm[0], nm[4], nm[0], nm[2], dg(eA),
        nm[0], nm[2], nm[3], nm[1], nm[0], nm[2], nm[3], nm[2])
    return dict(s=s, p=[(A, "差的度數")], sv=S, sol=["%s 處外角的補角就是 ∠%s=%d°" % (nm[0], nm[0], A),
                                                   "%s 處外角 = ∠%s + ∠%s,所以 差 = ∠%s = %d°" % (nm[2], nm[0], nm[1], nm[0], A)])


def bow(w, A, B, C, D):
    sn = lambda x: math.sin(math.radians(x))
    k = lambda a, b: 85 / max(sn(a), sn(b))
    k1, k2 = k(A, B), k(C, D)
    d = lambda a, L: (L * math.cos(math.radians(a)), L * math.sin(math.radians(a)))
    return {"A": d(180 - w / 2, k1 * sn(B)), "B": d(180 + w / 2, k1 * sn(A)), "D": d(-w / 2, k2 * sn(C)),
            "C": d(w / 2, k2 * sn(D)), "O": (0.0, 0.0)}


def _bow_svg(nm, w, A, B, C, D, labels):
    P = bow(w, A, B, C, D)
    f = fit(list(P.values()), 340, 210, 36)
    Q = {k: f(v) for k, v in P.items()}
    S = Svg(340, 210)
    S.line(Q["A"], Q["D"])
    S.line(Q["B"], Q["C"])
    S.line(Q["A"], Q["B"])
    S.line(Q["D"], Q["C"])
    O = Q["O"]
    for (v, p, q, e) in [("A", "B", "O", A), ("B", "A", "O", B), ("D", "C", "O", D), ("C", "D", "O", C)]:
        S.chk(Q[v], Q[p], Q[q], e)
    S.chk(O, Q["A"], Q["B"], w)
    S.chk(O, Q["D"], Q["C"], w)
    S.chk(O, Q["A"], Q["D"], 180)
    S.chk(O, Q["B"], Q["C"], 180)
    S.arc(O, Q["A"], Q["B"], 16)
    S.arc(O, Q["D"], Q["C"], 16)
    S.arc(O, Q["A"], Q["B"], 21)
    S.arc(O, Q["D"], Q["C"], 21)
    if labels:
        for (v, p, q, t) in [("A", "B", "O", labels[0]), ("B", "A", "O", labels[1]),
                             ("D", "C", "O", labels[3]), ("C", "D", "O", labels[2])]:
            S.mark(Q[v], Q[p], Q[q], 20, t)
    for k, name in zip("ABCD", nm):
        S.vl(Q[k], name, O)
    S.text("O", ring(O, 90, (14, 18), (0, 90, -90, 180, 45, -45, 135, -135)), 14, "#222")
    return S


def g14(r, sd):
    nm = r.choice(NS)[:4]
    w = r.randrange(40, 101)
    A = r.randrange(25, 180 - w - 24)
    C = r.randrange(25, 180 - w - 24)
    B, D = 180 - w - A, 180 - w - C
    S = _bow_svg(nm, w, A, B, C, D, None)
    a, b, c, d = nm
    good1, o1 = opts(r, "∠%s + ∠%s = ∠%s + ∠%s" % (a, b, c, d), ["∠%s + ∠%s = ∠%s + ∠%s" % (a, c, b, d), "∠%s + ∠%s = ∠%s + ∠%s" % (a, d, b, c)])
    good2, o2 = opts(r, "∠%sO%s 與 ∠%sO%s 是對頂角而相等,且兩個三角形的內角和都是 180°,所以兩邊各自扣掉相等的角後相等" % (a, b, d, c),
                     ["因為兩個三角形全等,所以對應角相等", "因為 %s%s 平行 %s%s,所以同位角相等" % (a, b, d, c)])
    s = ("線段 %s%s 與 %s%s 相交於 O,連接 %s%s、%s%s 得到兩個三角形(圖為示意圖)。\n"
         "(1) 哪一個等式一定成立?\n%s\n(2) 要說明這個等式,哪一個理由正確?\n%s") % (a, d, b, c, a, b, d, c, o1, o2)
    return dict(s=s, p=[(good1, "(1) 等式"), (good2, "(2) 理由")], sv=S,
                sol=["∠%sO%s = ∠%sO%s(對頂角)" % (a, b, d, c), "兩個三角形內角和都是 180°,所以 ∠%s+∠%s = ∠%s+∠%s" % (a, b, c, d)])


def g15(r, sd):
    nm = NS[0][:4]
    for _ in range(300):
        x, a, C = r.randrange(12, 41), r.choice([2, 3]), r.randrange(25, 81)
        D = r.randrange(20, 71)
        B = D + C - x
        if 20 <= B <= 90 and 180 - x - B >= 20 and C + D <= 160 and C - a * x != 0:
            break
    else:
        x, a, C, D, B = 20, 2, 50, 30, 60
    b = C - a * x
    w = 180 - x - B
    S = _bow_svg(nm, w, x, B, C, D, ["x°", "%d°" % B, "(%s)°" % lin(a, b), "%d°" % D])
    s = ("線段 AD 與 BC 相交於 O,連接 AB、CD(圖為示意圖)。已知 ∠A=%s,∠B=%s,∠C=%s,∠D=%s。"
         "利用 ∠A+∠B=∠C+∠D 求 x 的值。") % (dg("x"), dg(B), "$(%s)^\\circ$" % lin(a, b), dg(D))
    return dict(s=s, p=[(x, "x 的值")], sv=S, sol=["兩三角形的 ∠AOB=∠DOC(對頂角)", "x+%d = (%s)+%d,解得 x=%d" % (B, lin(a, b), D, x)])


def g16(r, sd):
    a1, a2, be, de = r.randrange(15, 36), r.randrange(15, 36), r.randrange(15, 41), r.randrange(15, 41)
    sn = lambda x: math.sin(math.radians(x))
    c = 70.0
    AB = c * sn(180 - a1 - be) / sn(be)
    AD = c * sn(180 - a2 - de) / sn(de)
    pts = [(0.0, 0.0), (AB * math.cos(math.radians(-90 - a1)), AB * math.sin(math.radians(-90 - a1))), (0.0, -c),
           (AD * math.cos(math.radians(-90 + a2)), AD * math.sin(math.radians(-90 + a2)))]
    f = fit(pts, 320, 230, 36)
    A, B, C, D = [f(p) for p in pts]
    S = Svg(320, 230)
    S.poly([A, B, C, D])
    tot = a1 + a2 + be + de
    S.chk(C, B, D, tot)
    S.chk(A, B, C, a1)
    S.chk(A, C, D, a2)
    S.chk(B, A, C, be)
    S.chk(D, A, C, de)
    S.chk(A, B, D, a1 + a2)
    S.mark(A, B, D, 24, "%d°" % (a1 + a2))
    S.mark(B, A, C, 24, "%d°" % be)
    S.mark(D, A, C, 24, "%d°" % de)
    S.mark(C, B, D, 18, "?")
    S.vl(A, "A", C)
    S.vl(B, "B", A)
    S.vl(D, "D", A)
    S.vl(C, "C", A)
    g1, o1 = opts(r, "∠BCD = ∠A + ∠ABC + ∠ADC", ["∠BCD + ∠A = ∠ABC + ∠ADC", "∠BCD = 360° − (∠A + ∠ABC + ∠ADC)"])
    g2, o2 = opts(r, "連接 AC 並延長,用外角等於不相鄰兩內角的和,分別處理 ∠BCE 與 ∠DCE 後相加",
                  ["過 C 作 AB 的平行線,因為同位角相等,直接得到結果", "四邊形內角和是 360°,直接把 ∠BCD 當成內角代入"])
    s = ("凹四邊形 ABCD(箭頭形)中,C 為凹進去的頂點,∠BCD 指的是凹口處較小的角(不是大於 180° 的內角)。"
         "已知 ∠A=%s,∠ABC=%s,∠ADC=%s。\n(1) 哪一個關係成立?\n%s\n(2) 哪一種輔助線說明正確?\n%s") % (
        dg(a1 + a2), dg(be), dg(de), o1, o2)
    return dict(s=s, p=[(g1, "(1) 關係"), (g2, "(2) 說明")], sv=S,
                sol=["延長 AC 到 E,∠BCE=∠BAC+∠ABC,∠DCE=∠CAD+∠ADC", "相加得 ∠BCD=∠A+∠ABC+∠ADC = %d°" % tot])


def _rot(v, a):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c)


def g17(r, sd):
    w = r.randrange(40, 71)
    A = r.randrange(25, 180 - w - 24)
    B = 180 - w - A
    d, e = r.randrange(15, 41), r.randrange(15, 41)
    sn = lambda x: math.sin(math.radians(x))
    m = max(sn(A), sn(B))
    u = lambda a, L: (L * math.cos(math.radians(a)), L * math.sin(math.radians(a)))
    Pa, Pb = u(90 + w / 2, 80 * sn(B) / m), u(90 - w / 2, 80 * sn(A) / m)
    Pd, Pe, C0 = u(270 - w / 2, 85), u(270 + w / 2, 85), (0.0, 0.0)

    def side(Q, T, ang):
        v = (C0[0] - Q[0], C0[1] - Q[1])
        n = math.hypot(*v)
        v = (v[0] / n, v[1] / n)
        wv = (T[0] - Q[0], T[1] - Q[1])
        sg = 1 if v[0] * wv[1] - v[1] * wv[0] > 0 else -1
        return _rot(v, sg * ang)
    d1, d2 = side(Pd, Pe, d), side(Pe, Pd, e)
    det = -d1[0] * d2[1] + d2[0] * d1[1]
    t = ((Pe[0] - Pd[0]) * (-d2[1]) + d2[0] * (Pe[1] - Pd[1])) / det
    Pf = (Pd[0] + t * d1[0], Pd[1] + t * d1[1])
    names = [("A", "B", "C", "D", "E", "F"), ("P", "Q", "R", "S", "T", "U")][sd % 2]
    pts = [Pa, Pb, C0, Pd, Pe, Pf]
    f = fit(pts, 330, 270, 36)
    A_, B_, C_, D_, E_, F_ = [f(p) for p in pts]
    S = Svg(330, 270)
    S.line(A_, E_)
    S.line(B_, D_)
    S.line(A_, B_)
    S.line(D_, F_)
    S.line(E_, F_)
    S.chk(C_, A_, B_, w)
    S.chk(C_, D_, E_, w)
    S.chk(C_, A_, E_, 180)
    S.chk(C_, B_, D_, 180)
    S.chk(A_, B_, C_, A)
    S.chk(B_, A_, C_, B)
    S.chk(D_, C_, F_, d)
    S.chk(E_, C_, F_, e)
    S.chk(F_, D_, E_, w + d + e)
    S.arc(C_, A_, B_, 14)
    S.arc(C_, D_, E_, 14)
    S.mark(A_, B_, C_, 24, "%d°" % A)
    S.mark(B_, A_, C_, 24, "%d°" % B)
    S.mark(D_, C_, F_, 26, "%d°" % d)
    S.mark(E_, C_, F_, 26, "%d°" % e)
    S.mark(F_, D_, E_, 18, "?")
    for P_, nmx in zip([A_, B_, D_, E_], [names[0], names[1], names[3], names[4]]):
        S.vl(P_, nmx, C_)
    S.vl(F_, names[5], C_)
    S.text(names[2], ring(C_, 90, (14, 18), (0, 90, -90, 180, 45, -45)), 14, "#222")
    a, b, c, dd, ee, ff = names
    s = ("直線 %s%s 與 %s%s 相交於 %s。上方三角形 %s%s%s 的 ∠%s=%s,∠%s=%s;下方凹四邊形 %s%s%s%s 中 %s 為凹口,"
         "∠%s%s%s=%s,∠%s%s%s=%s。求凹口的小角 ∠%s%s%s(圖中標 ?)的度數。") % (
        a, ee, b, dd, c, a, b, c, a, dg(A), b, dg(B), c, dd, ff, ee, ff, c, dd, ff, dg(d), c, ee, ff, dg(e), dd, ff, ee)
    return dict(s=s, p=[(w + d + e, "∠%s%s%s 的度數" % (dd, ff, ee))], sv=S,
                sol=["∠%s%s%s = 180° − %d° − %d° = %d°(對頂角 ∠%s%s%s)" % (a, c, b, A, B, w, dd, c, ee),
                     "凹口小角 = ∠%s + ∠%s + ∠%s = %d° + %d° + %d° = %d°" % (c, dd, ee, w, d, e, w + d + e)])


def g18(r, sd):
    n = r.randrange(5, 21)
    return dict(s="一個 %d 邊形的內角和是多少度?" % n, p=[((n - 2) * 180, "內角和的度數")],
                sol=["(n − 2) × 180° = (%d − 2) × 180° = %d°" % (n, (n - 2) * 180)])


def g19(r, sd):
    n = r.randrange(5, 10)
    nm = [chr(65 + i) for i in range(n)]
    S = Svg(300, 240)
    c, R, rot = (150, 120), 88, r.randrange(0, 72)
    V = [(c[0] + R * math.cos(math.radians(rot + 360.0 * k / n)), c[1] - R * math.sin(math.radians(rot + 360.0 * k / n)))
         for k in range(n)]
    O = (c[0] + r.randrange(-8, 9), c[1] + r.randrange(-8, 9))
    S.poly(V)
    for v in V:
        S.line(O, v, 1.4, "#7a8fa6")
    for k in range(n):
        S.chk(O, V[k], V[(k + 1) % n], meas(O, V[k], V[(k + 1) % n]))
    for k in range(n):
        S.vl(V[k], nm[k], c)
    S.text("O", ring(O, 0, (11, 15), tuple(range(0, 360, 20))), 14, "#222")
    good, o = opts(r, "n×180° 把中心 O 周圍的 360° 也算進去了,所以內角和要再減去 360°,即 (n×180 − 360)°",
                   ["n×180° 就是多邊形的內角和,因為每個三角形的角都是多邊形的內角", "內角和要在 n×180° 再加上 360°"])
    s = ("多邊形內部有一點 O,連接 O 與各頂點,把多邊形分成 %d 個三角形(圖中 O 在多邊形內)。小華說:「多邊形的內角和就等於 "
         "%d × 180°。」\n(1) 小華的說法對嗎?\n(2) 選出正確的理由:\n%s") % (n, n, o)
    return dict(s=s, p=[("否", "(1) 說法是否正確"), (good, "(2) 理由")], sv=S,
                sol=["%d 個三角形內角和共 %d° ,其中 O 周圍的 360° 不是多邊形的內角" % (n, n * 180), "內角和 = %d° − 360° = %d°" % (n * 180, (n - 2) * 180)])


N20 = [5, 6, 8, 9, 10, 12, 15, 18, 20, 24, 30, 36]


def g20(r, sd):
    n = r.choice(N20)
    return dict(s="某枚紀念幣的形狀是正 %d 邊形。它的每一個內角是多少度?" % n, p=[(180 - F(360, n), "每個內角的度數")],
                sol=["外角 = 360° ÷ %d = %s°" % (n, num(F(360, n))), "內角 = 180° − 外角 = %s°" % num(180 - F(360, n))])


def g21(r, sd):
    n = r.choice(N20)
    return dict(s="一個正多邊形的每一個內角都是 %s。這個正多邊形有幾個邊?" % dg(num(180 - F(360, n))), p=[(n, "邊數")],
                sol=["外角 = 180° − %s° = %s°" % (num(180 - F(360, n)), num(F(360, n))), "邊數 = 360° ÷ 外角 = %d" % n])


def g22(r, sd):
    n = r.choice([12, 15, 18, 20, 24, 30, 36, 40, 45, 60, 72])
    return dict(s="已知某正多邊形一個內角的度數為 %s,請求出它的邊數。" % dg(num(180 - F(360, n))), p=[(n, "邊數")],
                sol=["外角 = %s°" % num(F(360, n)), "邊數 = 360 ÷ %s = %d" % (num(F(360, n)), n)])


def g23(r, sd):
    k = r.randrange(2, 12)
    return dict(s="一個正多邊形的每個內角度數是它外角度數的 %d 倍。這個正多邊形有幾個邊?" % k, p=[(2 * k + 2, "邊數")],
                sol=["內角 + 外角 = 180°,(%d+1)×外角 = 180°,外角 = %s°" % (k, num(F(180, k + 1))), "邊數 = 360° ÷ 外角 = %d" % (2 * k + 2)])


def g24(r, sd):
    p, q = r.choice([(1, x) for x in range(2, 15)] + [(2, x) for x in range(3, 14, 2)])
    n = 2 + F(2 * q, p)
    return dict(s="一個正多邊形的每個外角是每個內角的 $\\frac{%d}{%d}$。這個正多邊形有幾個邊?" % (p, q), p=[(n, "邊數")],
                sol=["設外角 = %d t、內角 = %d t,則 %d t = 180°" % (p, q, p + q), "外角 = %s°,邊數 = 360° ÷ 外角 = %s" % (num(F(180 * p, p + q)), num(n))])


def g25(r, sd):
    comp = (sd // 2) % 2 == 0
    tot = 90 if comp else 180
    x = r.randrange(25, 66)
    y = tot - x
    if sd % 2:
        y += r.choice([-1, 1]) * r.randrange(5, 21)
    name = "互餘" if comp else "互補"
    return dict(s="∠1=%s,∠2=%s。因此 ∠1 與 ∠2 %s。這句話正確嗎?" % (dg(x), dg(y), name), p=[(YN(x + y == tot), "是否正確")],
                sol=["%d° + %d° = %d°,%s需要和為 %d°" % (x, y, x + y, name, tot)])


def g26(r, sd):
    a, b = r.randrange(30, 91), r.randrange(30, 81)
    c = 180 - a - b
    if sd % 2:
        c += r.choice([-1, 1]) * r.randrange(5, 21)
    return dict(s="三角形的兩個內角分別是 %s 與 %s,小明說第三個內角是 %s。他說得對嗎?" % (dg(a), dg(b), dg(c)),
                p=[(YN(c == 180 - a - b), "是否正確")], sol=["第三角 = 180° − %d° − %d° = %d°" % (a, b, 180 - a - b)])


def g27(r, sd):
    while True:
        e1, e2 = r.randrange(40, 151), r.randrange(40, 151)
        e3 = 360 - e1 - e2
        if 20 <= e3 <= 170:
            break
    if sd % 2:
        e3 += r.choice([x for x in (-30, -20, -10, 10, 20, 30) if 0 < e3 + x < 180])
    return dict(s="三個角的度數 %s、%s、%s(都小於 180°),可能是某個三角形三個外角(每個頂點取一個)嗎?" % (dg(e1), dg(e2), dg(e3)),
                p=[(YN(e1 + e2 + e3 == 360), "是否可能")], sol=["三角形三個外角的和為 360°;這三角的和是 %d°" % (e1 + e2 + e3)])


def g28(r, sd):
    n = r.randrange(5, 15)
    t = (n - 2) * 180
    c = t if sd % 2 == 0 else r.choice([(n - 1) * 180, n * 180, (n - 2) * 360])
    return dict(s="小美說:「%d 邊形的內角和是 %s。」她說得對嗎?" % (n, dg(c)), p=[(YN(c == t), "是否正確")],
                sol=["(%d − 2) × 180° = %d°" % (n, t)])


def g29(r, sd):
    n = r.choice([5, 6, 8, 9, 10, 12])
    t = (n - 2) * 180
    if sd % 2 == 0:
        s = "某個 %d 邊形的內角和是 %s,所以這個 %d 邊形的每個內角一定都是 %s。這句話正確嗎?" % (n, dg(t), n, dg(t // n))
    else:
        s = "一個正 %d 邊形的內角和是 %s,所以它的每個內角都是 %s。這句話正確嗎?" % (n, dg(t), dg(t // n))
    return dict(s=s, p=[(YN(sd % 2 == 1), "是否正確")], sol=["內角和相同的多邊形,各角不一定相等;只有正多邊形的各內角才相等。"])


def g30(r, sd):
    A, b = r.randrange(20, 71), r.randrange(10, 41)
    return dict(s=("已知 ∠A 與 ∠B 互餘,∠A 與 ∠C 互補。\n(1) 若 ∠A=%s,求 ∠B。(2) 同上,求 ∠C。\n"
                   "(3) 若 ∠B=a°,用 a 表示 ∠A(度)。(4) 若 ∠A=(k+%d)°,用 k 表示 ∠C(度)。") % (dg(A), b),
                p=[(90 - A, "(1) ∠B 的度數"), (180 - A, "(2) ∠C 的度數"), ("90-a", "(3) ∠A(用 a 表示)"), ("%d-k" % (180 - b), "(4) ∠C(用 k 表示)")],
                sol=["∠B = 90° − ∠A,∠C = 180° − ∠A", "∠A = 90° − a", "∠C = 180° − (k+%d)° = %d° − k" % (b, 180 - b)])


def g31(r, sd):
    A, B = r.randrange(30, 81), r.randrange(25, 71)
    C = 180 - A - B
    x = r.randrange(5, 26)
    a, c = r.choice([1, 2, 3]), r.choice([1, 2, 3])
    b, d = B - a * x, C - c * x
    ask = r.choice("BC")
    s = "三角形 ABC 中,∠A=%s,∠B=%s,∠C=%s。求 ∠%s 的度數。" % (dg(A), "$(%s)^\\circ$" % lin(a, b), "$(%s)^\\circ$" % lin(c, d), ask)
    return dict(s=s, p=[(B if ask == "B" else C, "∠%s 的度數" % ask)],
                sol=["(%d)+(%s)+(%s)=180,解得 x=%d" % (A, lin(a, b), lin(c, d), x), "代入得 ∠%s = %d°" % (ask, B if ask == "B" else C)])


def g32(r, sd):
    nm = r.choice(NS)
    A = r.randrange(30, 81)
    C = r.randrange(25, 71)
    B = 180 - A - C
    eB, eC = A + C, 180 - C
    pts = tri([A, B, C])
    Pa, Pb, Pc = pts
    pts += [(Pb[0] + .4 * (Pb[0] - Pa[0]), Pb[1] + .4 * (Pb[1] - Pa[1])), (Pc[0] + 45, 0.0)]
    f = fit(pts, 340, 230, 34)
    P = [f(q) for q in pts]
    S = Svg(340, 230)
    S.poly(P[:3])
    S.line(P[1], P[3])
    S.line(P[2], P[4])
    S.chk(P[1], P[3], P[2], eB)
    S.chk(P[2], P[0], P[4], eC)
    S.chk(P[0], P[1], P[2], A)
    S.chk(P[1], P[3], P[0], 180)
    S.mark(P[0], P[1], P[2], 24, "%d°" % A)
    S.mark(P[1], P[3], P[2], 26, "%d°" % eB)
    S.mark(P[2], P[0], P[4], 26, "?")
    for i in range(3):
        S.vl(P[i], nm[i], _cen(P[:3]))
    S.vl(P[3], nm[3], P[1])
    S.vl(P[4], nm[4], P[2])
    s = ("三角形 %s%s%s 中,延長 %s%s 到 %s、延長 %s%s 到 %s。已知 ∠%s=%s,%s 處的外角 ∠%s%s%s=%s。求 %s 處的外角 ∠%s%s%s(圖中標 ?)。") % (
        nm[0], nm[1], nm[2], nm[0], nm[1], nm[3], nm[1], nm[2], nm[4], nm[0], dg(A), nm[1], nm[3], nm[1], nm[2], dg(eB), nm[2], nm[0], nm[2], nm[4])
    return dict(s=s, p=[(eC, "外角的度數")], sv=S,
                sol=["∠%s = %d° − %d° = %d°" % (nm[2], eB, A, C), "%s 處外角 = 180° − %d° = %d°" % (nm[2], C, eC)])


def g33(r, sd):
    nm = r.choice(NS)[:5]
    S = Svg(320, 260)
    c = (160, 138)
    for _ in range(30):
        jit = [(r.uniform(-5, 5), r.uniform(-.06, .06)) for _ in range(5)]
        P = [(c[0] + 100 * (1 + j[1]) * math.cos(math.radians(90 + 72 * k + j[0])),
              c[1] - 100 * (1 + j[1]) * math.sin(math.radians(90 + 72 * k + j[0]))) for k, j in enumerate(jit)]
        cr = [(P[(k + 1) % 5][0] - P[k][0]) * (P[(k + 2) % 5][1] - P[(k + 1) % 5][1]) -
              (P[(k + 1) % 5][1] - P[k][1]) * (P[(k + 2) % 5][0] - P[(k + 1) % 5][0]) for k in range(5)]
        if all(x < 0 for x in cr) or all(x > 0 for x in cr):
            break
    else:
        P = [(c[0] + 100 * math.cos(math.radians(90 + 72 * k)), c[1] - 100 * math.sin(math.radians(90 + 72 * k))) for k in range(5)]
    for k in range(5):
        S.line(P[k], P[(k + 2) % 5])
    for k in range(5):
        S.chk(P[k], P[(k + 2) % 5], P[(k - 2) % 5], meas(P[k], P[(k + 2) % 5], P[(k - 2) % 5]))
        S.arc(P[k], P[(k + 2) % 5], P[(k - 2) % 5], 20)
    for k in range(5):
        S.vl(P[k], nm[k], c)
    path = "→".join(nm[(2 * i) % 5] for i in range(5)) + "→" + nm[0]
    s = "圖中的五角星形由折線 %s 構成,五個尖角分別是 ∠%s、∠%s、∠%s、∠%s、∠%s。求這五個角的度數和。" % ((path,) + tuple(nm))
    return dict(s=s, p=[(180, "五個尖角的和(度)")], sv=S,
                sol=["利用外角定理與對頂角,五個尖角的和等於一個三角形的內角和", "= 180°"])


_C34 = []
for _p in range(1, 13):
    for _q in range(1, 5):
        if math.gcd(_p, _q) == 1 and _p != _q:
            _m = F(_p, _q)
            _y = F(540) / (4 * _m + 1)
            if _y.denominator == 1 and (_m * _y).denominator == 1 and 10 <= _y < 180 and _m * _y < 180:
                _C34.append(_m)


def g34(r, sd):
    m = r.choice(_C34)
    y = F(540) / (4 * m + 1)
    nm = r.choice(NS)
    ms = "%d" % m.numerator if m.denominator == 1 else "$\\frac{%d}{%d}$" % (m.numerator, m.denominator)
    s = ("凸五邊形 %s%s%s%s%s 中,%s、%s、%s、%s 四個內角的度數相等,且每一個都是 ∠%s 的 %s 倍。\n"
         "(1) 求 ∠%s。(2) 求 ∠%s。(3) 求 %s 與 %s 兩處外角的度數和。") % (
        nm[0], nm[1], nm[2], nm[3], nm[4], nm[0], nm[1], nm[2], nm[3], nm[4], ms, nm[4], nm[0], nm[4], nm[0])
    return dict(s=s, p=[(y, "(1) ∠%s 的度數" % nm[4]), (m * y, "(2) ∠%s 的度數" % nm[0]), (360 - y - m * y, "(3) 兩外角的和")],
                sol=["五邊形內角和 540°:(4×%s+1)×∠%s = 540°" % (num(m), nm[4]), "∠%s = %s°,其餘每角 %s°" % (nm[4], num(y), num(m * y)),
                     "外角和 = (180−%s)+(180−%s) = %s°" % (num(y), num(m * y), num(360 - y - m * y))])


def g35(r, sd):
    pr = [(3, 3), (3, 4), (4, 3), (3, 5), (5, 3)]
    n, m = pr[sd % 5] if sd % 2 == 0 else r.choice(pr)
    en, em = 360.0 / n, 360.0 / m
    gap = F(360, n) + F(360, m) - 180
    s_ = 60.0

    def pg(k, x0):
        pts, cur, e = [(x0, 0.0)], (x0, 0.0), 360.0 / k
        for i in range(k - 1):
            cur = (cur[0] + s_ * math.cos(math.radians(i * e)), cur[1] + s_ * math.sin(math.radians(i * e)))
            pts.append(cur)
        return pts
    p1, p2 = pg(n, -s_), pg(m, 0.0)
    allp = p1 + p2 + [(-s_ - 25, 0.0), (s_ + 25, 0.0)]
    f = fit(allp, 340, 210, 30)
    Q1, Q2 = [f(p) for p in p1], [f(p) for p in p2]
    L0, L1 = f((-s_ - 25, 0.0)), f((s_ + 25, 0.0))
    S = Svg(340, 210)
    S.line(L0, L1, 1.6, "#888")
    S.poly(Q1)
    S.poly(Q2)
    Pp = Q2[0]
    S.chk(Pp, Q1[2], Q2[m - 1], float(gap))
    S.chk(Pp, Q1[0], Q2[1], 180)
    S.chk(Pp, Q1[0], Q1[2], 180 - en)
    S.chk(Pp, Q2[1], Q2[m - 1], 180 - em)
    S.mark(Pp, Q1[2], Q2[m - 1], 22, "?")
    S.text("P", [(Pp[0], Pp[1] + 16), (Pp[0] + 14, Pp[1] + 16), (Pp[0] - 14, Pp[1] + 16)], 15, "#222")
    s = ("正 %d 邊形與正 %d 邊形各有一邊在直線 L 上,兩者在 L 上的點 P 相接(共用頂點 P),且兩多邊形不重疊。"
         "求兩多邊形在 P 處的兩條斜邊之間的夾角(圖中標 ?)的度數。") % (n, m)
    return dict(s=s, p=[(gap, "夾角的度數")], sv=S,
                sol=["正 %d 邊形的外角 = %s°,正 %d 邊形的外角 = %s°" % (n, num(F(360, n)), m, num(F(360, m))),
                     "夾角 = 180° − 兩內角 = 外角之和 − 180° = %s°" % num(gap)])


def g36(r, sd):
    nm = r.choice([("S", "T", "U", "W"), ("P", "Q", "M", "N")])
    while True:
        u, w = r.randrange(70, 131), r.randrange(70, 131)
        if abs(u - w) >= 10:
            break
    pu = r.randrange(25, 180 - u - 24)
    pw = r.randrange(25, 180 - w - 24)
    sn = lambda x: math.sin(math.radians(x))
    cu, cw = 100 * sn(180 - u - pu) / sn(u), 100 * sn(180 - w - pw) / sn(w)
    pts = [(0.0, 0.0), (100.0, 0.0), (cu * math.cos(math.radians(pu)), cu * math.sin(math.radians(pu))),
           (cw * math.cos(math.radians(-pw)), cw * math.sin(math.radians(-pw)))]
    f = fit(pts, 340, 260, 34)
    Sx, Tx, Ux, Wx = [f(p) for p in pts]
    S = Svg(340, 260)
    for X in (Ux, Wx):
        S.line(Sx, X)
        S.line(X, Tx)
        S.arrow(Sx, X, .4)
        S.arrow(X, Tx, .6)
    S.chk(Ux, Sx, Tx, u)
    S.chk(Wx, Sx, Tx, w)
    S.mark(Ux, Sx, Tx, 24, "%d°" % u)
    S.mark(Wx, Sx, Tx, 24, "%d°" % w)
    cen = _cen([Sx, Tx, Ux, Wx])
    S.vl(Sx, nm[0], cen)
    S.vl(Tx, nm[1], cen)
    S.vl(Ux, nm[2], cen)
    S.vl(Wx, nm[3], cen)
    t1 = sd % 2 == 0
    t2 = (sd // 2) % 2 == 0
    claim1 = "路線一在 %s 處要轉的角度是 %s" % (nm[2], dg(180 - u) if t1 else dg(u))
    big = (nm[3] if u > w else nm[2]) if t2 else (nm[2] if u > w else nm[3])
    d = abs(u - w)
    claim2 = "兩條路線中,在 %s 處轉的角度比另一處大,而且大 %s" % (big, dg(d))
    g2, o2 = opts(r, "轉彎角是前進方向與下一段方向的夾角,等於內角的補角(180° 減內角)",
                  ["轉彎角就是圖上標的內角,不需要再計算", "轉彎角等於 360° 減內角"])
    g4, o4 = opts(r, "兩處轉角分別是 180°−%d° 與 180°−%d°,內角越小轉角越大,兩轉角相差就是兩內角相差 %d°" % (u, w, d),
                  ["兩條路線起點與終點相同,所以兩處轉角一定相同", "內角越大轉角越大,所以直接比內角即可"])
    s = ("從 %s 到 %s 有兩條路線:路線一經過 %s,路線二經過 %s(圖中箭頭為前進方向)。圖上標的是彎處的內角,"
         "∠%s%s%s=%s,∠%s%s%s=%s。\n(1) 判斷:「%s」\n(2) 哪一個理由正確?\n%s\n(3) 判斷:「%s」\n(4) 哪一個理由正確?\n%s") % (
        nm[0], nm[1], nm[2], nm[3], nm[0], nm[2], nm[1], dg(u), nm[0], nm[3], nm[1], dg(w), claim1, o2, claim2, o4)
    return dict(s=s, p=[(YN(t1), "(1) 說法是否正確"), (g2, "(2) 理由"), (YN(t2), "(3) 說法是否正確"), (g4, "(4) 理由")], sv=S,
                sol=["轉彎角 = 180° − 內角:%d° 與 %d°" % (180 - u, 180 - w), "兩處轉角相差 %d°,內角較小的彎處轉得較大" % d])


G = {3: g03, 4: g04, 5: g05, 6: g06, 7: g07, 8: g08, 9: g09, 10: g10, 11: g11, 12: g12, 13: g13, 14: g14, 15: g15,
     16: g16, 17: g17, 18: g18, 19: g19, 20: g20, 21: g21, 22: g22, 23: g23, 24: g24, 25: g25, 26: g26, 27: g27,
     28: g28, 29: g29, 30: g30, 31: g31, 32: g32, 33: g33, 34: g34, 35: g35, 36: g36}


# ---------------------------------------------------------------- runtime API
def _spec(op, seed):
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be int")
    t = _row(op)
    sp = G[t[0]](random.Random("%s|%d" % (op, seed)), seed)
    if len(sp["p"]) != len(t[5]):
        raise RuntimeError("part count mismatch for %s" % op)
    return t, sp


def _answers(t, sp):
    out = {}
    for i, (m, (ans, _)) in enumerate(zip(t[5], sp["p"]), 1):
        out["part_%d" % i] = num(ans) if m == 'n' else str(ans)
    return out


def build(*, seed, domain_operation, constraints=None):
    t, sp = _spec(domain_operation, seed)
    return {"domain_operation": domain_operation, "answer": _answers(t, sp),
            "givens": {"seed": seed, "source_anchor_id": anchor_of(t)}}


def validate(envelope, *_, **__):
    try:
        return envelope == build(seed=envelope["givens"]["seed"], domain_operation=envelope["domain_operation"])
    except Exception:
        return False


_PART = {'n': ("rational_checker", "numeric_equivalence"), 'e': ("expression_checker", "algebraic_equivalence"),
         'y': ("text_short_checker", "normalized_string"), 'a': ("text_short_checker", "normalized_string")}


def _payload(op, seed):
    t, sp = _spec(op, seed)
    ans = _answers(t, sp)
    parts = []
    for i, (m, (_, label)) in enumerate(zip(t[5], sp["p"]), 1):
        ck, eq = _PART[m]
        d = {"key": "part_%d" % i, "label": label, "checker": ck, "checker_key": ck, "equivalence_type": eq}
        if m in "ya":
            d["input_type"] = "select"
            d["choices"] = ["是", "否"] if m == 'y' else ["A", "B", "C"]
        parts.append(d)
    sv = sp.get("sv")
    return {"question_text": sp["s"], "question": sp["s"], "correct_answer": dict(ans), "answer": ans,
            "answer_type": "multi_part", "presentation_mode": "multiple_inputs", "component_id": anchor_of(t),
            "problem_type_id": op, "source_kind": _STAGE[t[3]], "variation_available": True, "handwriting_allowed": True,
            "answer_contract": {"answer_type": "multi_part", "checker": "multi_part_answer_checker", "parts": parts},
            "reference_solution": list(sp["sol"]), "skill_id": "jh_數學2下_" + t[4],
            "diagram_svg": sv.out("題目附圖(依題目數據精確繪製)") if sv else None}


def adapt(matrix, *, domain_operation, **_):
    _row(domain_operation)

    def generate(order, seed):
        return _payload(domain_operation, seed)
    return generate


def geometry_checks(domain_operation, seed):
    """Test helper: drawn-angle checks (vertex, p, q, expected degrees), label boxes, overlap count."""
    t, sp = _spec(domain_operation, seed)
    sv = sp.get("sv")
    if sv is None:
        return None
    return {"checks": sv.ck, "boxes": sv.tb, "W": sv.W, "H": sv.H, "label_conflicts": sv.nb}

# MathB host binding: preserve audited source identity and three-tier contracts.
import json as _host_json
import base64
import random
import re as _host_re
def _raw_generate(order,seed):return _payload(op_name(order),seed)
SCOPE=('junior_high', '數學2下', '3 三角形的基本性質', '3-1 三角形與多邊形的內角與外角')
DOMAIN_KEY="junior_high.kangxuan_2down_31_triangle_polygon_angles"
FORMAL={r["operation"]:r for r in ({'order': 3, 'operation': 'junior_kx_2down_31_src03', 'skill_id': 'jh_數學2下_AngleClassificationAndRelationships', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_example_001_003', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 4, 'operation': 'junior_kx_2down_31_src04', 'skill_id': 'jh_數學2下_AngleClassificationAndRelationships', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_in_class_practice_003_004', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'number')}, {'order': 5, 'operation': 'junior_kx_2down_31_src05', 'skill_id': 'jh_數學2下_AngleClassificationAndRelationships', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_in_class_practice_004_005', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 6, 'operation': 'junior_kx_2down_31_src06', 'skill_id': 'jh_數學2下_AngleClassificationAndRelationships', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_in_class_practice_005_006', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'number', 'yes_no', 'yes_no', 'yes_no')}, {'order': 7, 'operation': 'junior_kx_2down_31_src07', 'skill_id': 'jh_數學2下_InteriorAndExteriorAnglesOfTriangles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_in_class_practice_006_007', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 8, 'operation': 'junior_kx_2down_31_src08', 'skill_id': 'jh_數學2下_InteriorAndExteriorAnglesOfTriangles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_in_class_practice_007_008', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 9, 'operation': 'junior_kx_2down_31_src09', 'skill_id': 'jh_數學2下_InteriorAndExteriorAnglesOfTriangles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_example_002_009', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 10, 'operation': 'junior_kx_2down_31_src10', 'skill_id': 'jh_數學2下_InteriorAndExteriorAnglesOfTriangles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_in_class_practice_008_010', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 11, 'operation': 'junior_kx_2down_31_src11', 'skill_id': 'jh_數學2下_InteriorAndExteriorAnglesOfTriangles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_in_class_practice_009_011', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 12, 'operation': 'junior_kx_2down_31_src12', 'skill_id': 'jh_數學2下_InteriorAndExteriorAnglesOfTriangles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_example_003_012', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 13, 'operation': 'junior_kx_2down_31_src13', 'skill_id': 'jh_數學2下_InteriorAndExteriorAnglesOfTriangles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_in_class_practice_010_013', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 14, 'operation': 'junior_kx_2down_31_src14', 'skill_id': 'jh_數學2下_InteriorAndExteriorAnglesOfTriangles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_example_004_014', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 15, 'operation': 'junior_kx_2down_31_src15', 'skill_id': 'jh_數學2下_InteriorAndExteriorAnglesOfTriangles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_in_class_practice_011_015', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 16, 'operation': 'junior_kx_2down_31_src16', 'skill_id': 'jh_數學2下_InteriorAndExteriorAnglesOfTriangles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_example_005_016', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C')}, {'order': 17, 'operation': 'junior_kx_2down_31_src17', 'skill_id': 'jh_數學2下_InteriorAndExteriorAnglesOfTriangles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_in_class_practice_012_017', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 18, 'operation': 'junior_kx_2down_31_src18', 'skill_id': 'jh_數學2下_InteriorAndExteriorAnglesOfNgon', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_in_class_practice_013_018', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 19, 'operation': 'junior_kx_2down_31_src19', 'skill_id': 'jh_數學2下_InteriorAndExteriorAnglesOfNgon', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_in_class_practice_014_019', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C')}, {'order': 20, 'operation': 'junior_kx_2down_31_src20', 'skill_id': 'jh_數學2下_InteriorAndExteriorAnglesOfNgon', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_in_class_practice_015_020', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 21, 'operation': 'junior_kx_2down_31_src21', 'skill_id': 'jh_數學2下_InteriorAndExteriorAnglesOfNgon', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_example_006_021', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 22, 'operation': 'junior_kx_2down_31_src22', 'skill_id': 'jh_數學2下_InteriorAndExteriorAnglesOfNgon', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_in_class_practice_016_022', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 23, 'operation': 'junior_kx_2down_31_src23', 'skill_id': 'jh_數學2下_InteriorAndExteriorAnglesOfNgon', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_example_007_023', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 24, 'operation': 'junior_kx_2down_31_src24', 'skill_id': 'jh_數學2下_InteriorAndExteriorAnglesOfNgon', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_in_class_practice_017_024', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 25, 'operation': 'junior_kx_2down_31_src25', 'skill_id': 'jh_數學2下_AngleClassificationAndRelationships', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_in_class_practice_018_025', 'source_kind': 'in_class_practice', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 26, 'operation': 'junior_kx_2down_31_src26', 'skill_id': 'jh_數學2下_InteriorAndExteriorAnglesOfTriangles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_in_class_practice_019_026', 'source_kind': 'in_class_practice', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 27, 'operation': 'junior_kx_2down_31_src27', 'skill_id': 'jh_數學2下_InteriorAndExteriorAnglesOfTriangles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_in_class_practice_020_027', 'source_kind': 'in_class_practice', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 28, 'operation': 'junior_kx_2down_31_src28', 'skill_id': 'jh_數學2下_InteriorAndExteriorAnglesOfNgon', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_in_class_practice_021_028', 'source_kind': 'in_class_practice', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 29, 'operation': 'junior_kx_2down_31_src29', 'skill_id': 'jh_數學2下_InteriorAndExteriorAnglesOfNgon', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_in_class_practice_022_029', 'source_kind': 'in_class_practice', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 30, 'operation': 'junior_kx_2down_31_src30', 'skill_id': 'jh_數學2下_AngleClassificationAndRelationships', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_exercise_001_030', 'source_kind': 'textbook_exercise', 'stage': 'assessment', 'assessment_position': 1, 'grading': 'objective', 'modes': ('number', 'number', 'expression', 'expression')}, {'order': 31, 'operation': 'junior_kx_2down_31_src31', 'skill_id': 'jh_數學2下_InteriorAndExteriorAnglesOfTriangles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_exercise_002_031', 'source_kind': 'textbook_exercise', 'stage': 'assessment', 'assessment_position': 2, 'grading': 'objective', 'modes': ('number',)}, {'order': 32, 'operation': 'junior_kx_2down_31_src32', 'skill_id': 'jh_數學2下_InteriorAndExteriorAnglesOfTriangles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_exercise_003_032', 'source_kind': 'textbook_exercise', 'stage': 'assessment', 'assessment_position': 3, 'grading': 'objective', 'modes': ('number',)}, {'order': 33, 'operation': 'junior_kx_2down_31_src33', 'skill_id': 'jh_數學2下_InteriorAndExteriorAnglesOfTriangles', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_exercise_004_033', 'source_kind': 'textbook_exercise', 'stage': 'assessment', 'assessment_position': 4, 'grading': 'objective', 'modes': ('number',)}, {'order': 34, 'operation': 'junior_kx_2down_31_src34', 'skill_id': 'jh_數學2下_InteriorAndExteriorAnglesOfNgon', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_exercise_005_034', 'source_kind': 'textbook_exercise', 'stage': 'assessment', 'assessment_position': 5, 'grading': 'objective', 'modes': ('number', 'number', 'number')}, {'order': 35, 'operation': 'junior_kx_2down_31_src35', 'skill_id': 'jh_數學2下_InteriorAndExteriorAnglesOfNgon', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_exercise_006_035', 'source_kind': 'textbook_exercise', 'stage': 'assessment', 'assessment_position': 6, 'grading': 'objective', 'modes': ('number',)}, {'order': 36, 'operation': 'junior_kx_2down_31_src36', 'skill_id': 'jh_數學2下_InteriorAndExteriorAnglesOfNgon', 'source_anchor_id': 'junior_high_math_jh_2_down_3-1_exercise_007_036', 'source_kind': 'textbook_exercise', 'stage': 'assessment', 'assessment_position': 7, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'yes_no', 'A_B_C')})}
OPERATIONS={k:v["order"] for k,v in FORMAL.items()}
_HOST_BY_ORDER={v["order"]:v for v in FORMAL.values()}
SKILLS=tuple(dict.fromkeys(v["skill_id"] for v in FORMAL.values()))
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
    diagram=payload.pop("diagram_svg",None);visual={"svg":diagram,"alt":"幾何題目附圖"} if diagram else payload.pop("visual",None);payload.pop("image",None);payload.pop("svg",None);payload.pop("givens",None);payload.pop("variant",None);payload.pop("seed",None);payload.pop("order",None)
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
