import random
import math
import re
from fractions import Fraction
from decimal import Decimal, ROUND_HALF_UP
from itertools import combinations, permutations
from collections import OrderedDict, Counter

# ---------------------------------------------------------------- helpers
def _n(v):
    return "%.1f" % v


def svg(w, h, items):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">' % (w, h, w, h)
            + '<rect x="0" y="0" width="%d" height="%d" fill="#ffffff"/>' % (w, h)
            + ''.join(items) + '</svg>')


def ln(a, b, col="#222", sw=3, dash=False):
    return ('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%d"' % (_n(a[0]), _n(a[1]), _n(b[0]), _n(b[1]), col, sw)
            + (' stroke-dasharray="10 8"' if dash else '') + '/>')


def cc(c, r, fill="none", col="#222", sw=3):
    return '<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" stroke-width="%d"/>' % (_n(c[0]), _n(c[1]), _n(r), fill, col, sw)


def dot(c, r=6, col="#222"):
    return cc(c, r, col, col, 1)


def tx(p, s, anchor="middle", col="#111"):
    return '<text x="%s" y="%s" font-size="28" font-family="sans-serif" text-anchor="%s" fill="%s">%s</text>' % (_n(p[0]), _n(p[1]), anchor, col, s)


def pg(pts, fill="none", col="#222", sw=3):
    return '<polygon points="' + ' '.join("%s,%s" % (_n(x), _n(y)) for x, y in pts) + '" fill="%s" stroke="%s" stroke-width="%d"/>' % (fill, col, sw)


def pa(d, fill="none", col="#222", sw=3, dash=False, rule=False):
    return ('<path d="%s" fill="%s" stroke="%s" stroke-width="%d"' % (d, fill, col, sw)
            + (' stroke-dasharray="10 8"' if dash else '') + (' fill-rule="evenodd"' if rule else '') + '/>')


def rc(x, y, w, h, col="#999"):
    return '<rect x="%d" y="%d" width="%d" height="%d" fill="none" stroke="%s" stroke-width="2"/>' % (x, y, w, h, col)


def pol(c, R, deg):
    return (c[0] + R * math.cos(math.radians(deg)), c[1] - R * math.sin(math.radians(deg)))


def arc_to(c, R, a1, a2, ccw=True):
    span = (a2 - a1) % 360 if ccw else (a1 - a2) % 360
    large = 1 if span > 180 else 0
    e = pol(c, R, a2)
    return "A %s %s 0 %d %d %s %s" % (_n(R), _n(R), large, 0 if ccw else 1, _n(e[0]), _n(e[1]))


def outp(p, c, k=34):
    dx, dy = p[0] - c[0], p[1] - c[1]
    n = math.hypot(dx, dy) or 1.0
    return (p[0] + dx / n * k, p[1] + dy / n * k + 10)


def mid(p, q):
    return ((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0)


def circ_path(c, R):
    return ("M %s %s A %s %s 0 1 0 %s %s A %s %s 0 1 0 %s %s Z"
            % (_n(c[0] - R), _n(c[1]), _n(R), _n(R), _n(c[0] + R), _n(c[1]), _n(R), _n(R), _n(c[0] - R), _n(c[1])))


class Fit:
    def __init__(self, pts, w, h, m=80):
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        sx = (w - 2 * m) / (x1 - x0) if x1 > x0 else 1e9
        sy = (h - 2 * m) / (y1 - y0) if y1 > y0 else 1e9
        self.s = min(sx, sy)
        self.ox = m + ((w - 2 * m) - self.s * (x1 - x0)) / 2.0 - self.s * x0
        self.oy = h - m - ((h - 2 * m) - self.s * (y1 - y0)) / 2.0 + self.s * y0

    def __call__(self, x, y=None):
        if y is None:
            x, y = x
        return (self.ox + self.s * x, self.oy - self.s * y)


def cb(c, r):
    return [(c[0] - r, c[1] - r), (c[0] + r, c[1] + r)]


def sqfree(n):
    a, b, i = 1, n, 2
    while i * i <= b:
        while b % (i * i) == 0:
            b //= i * i
            a *= i
        i += 1
    return a, b


def sqrt_str(n):
    a, b = sqfree(n)
    if b == 1:
        return str(a)
    return "sqrt(%d)" % b if a == 1 else "%d*sqrt(%d)" % (a, b)


def fx(q):
    q = Fraction(q)
    return str(q.numerator) if q.denominator == 1 else "%d/%d" % (q.numerator, q.denominator)


def mk(terms):
    d = {}
    for c, b in terms:
        c = Fraction(c)
        if isinstance(b, int):
            a, m = sqfree(b)
            c *= a
            b = '' if m == 1 else ('r', m)
        d[b] = d.get(b, Fraction(0)) + c
    return d


def _tm(c, b):
    p, q = abs(c).numerator, abs(c).denominator
    if b == '':
        return str(p) + ('' if q == 1 else "/%d" % q)
    nm = 'pi' if b == 'pi' else "sqrt(%d)" % b[1]
    s = nm if p == 1 else "%d*%s" % (p, nm)
    if q != 1:
        s += "/%d" % q
    return s


def fmt(d, const_first=False):
    rad = sorted(k for k in d if isinstance(k, tuple))
    order = (([''] + ['pi'] + rad) if const_first else (['pi'] + rad + ['']))
    out = ''
    for b in order:
        c = d.get(b, 0)
        if c == 0:
            continue
        if not out:
            out = ('-' if c < 0 else '') + _tm(c, b)
        else:
            out += (" - " if c < 0 else " + ") + _tm(c, b)
    return out or '0'


def _res(mode, stem, answer, givens, steps, fields=None, choices=None, diagram=None):
    return dict(mode=mode, stem=stem, answer=answer, givens=givens, steps=steps,
                fields=fields, choices=choices, diagram=diagram)


def yn(stmt, truth, givens, steps):
    g = dict(givens)
    g['statement'] = stmt
    return _res('yes_no', "判斷下列敘述是否正確：" + stmt + "（A 正確，B 錯誤）",
                'A' if truth else 'B', g, steps,
                choices=[{'label': 'A', 'text': '正確'}, {'label': 'B', 'text': '錯誤'}])


def sc(stem, texts, idx, givens, steps, diagram=None):
    ch = [{'label': 'ABCD'[i], 'text': t} for i, t in enumerate(texts)]
    g = dict(givens)
    g['choice_texts'] = list(texts)
    return _res('single_choice', stem, 'ABCD'[idx], g, steps, choices=ch, diagram=diagram)


TR = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29)]


# ---------------------------------------------------------------- 21_b01
def g_b01(rng):
    r = rng.randint(3, 12)
    th = rng.choice([30, 45, 60, 72, 90, 120, 135, 150, 210, 240, 270])
    f = Fraction(th, 360)
    area = fmt(mk([(f * r * r, 'pi')]))
    per = fmt(mk([(2 * r, ''), (2 * f * r, 'pi')]), True)
    c = (400, 330)
    R = 250
    A, B = pol(c, R, 0), pol(c, R, th)
    d = "M %s %s L %s %s " % (_n(c[0]), _n(c[1]), _n(A[0]), _n(A[1])) + arc_to(c, R, 0, th) + " Z"
    lp = pol(c, 0.5 * R if th >= 60 else R + 55, th / 2.0)
    items = [pa(d, "#bcd7f5"), cc(c, R), ln(c, A), ln(c, B), dot(c),
             tx((c[0] - 30, c[1] + 45), "O"), tx(outp(A, c, 30), "A"), tx(outp(B, c, 30), "B"),
             tx((lp[0], lp[1] + 10), "%d°" % th), tx(((c[0] + A[0]) / 2.0, c[1] + 40), "r = %d" % r)]
    stem = ("圓 O 的半徑為 %d，∠AOB = %d°，陰影部分為扇形 OAB。求扇形面積，以及扇形周長（弧 AB 加兩條半徑）。"
            "答案以含 pi 的式子表示，例如 3*pi + 4。" % (r, th))
    fields = [{'key': 'area', 'label': '扇形面積', 'mode': 'expression'},
              {'key': 'perimeter', 'label': '扇形周長', 'mode': 'expression'}]
    return _res('multi_field', stem, {'area': area, 'perimeter': per},
                {'radius': r, 'central_angle_deg': th, 'center': 'O', 'shaded': 'sector OAB'},
                ["面積 = (%d/360)·pi·r²" % th, "弧長 = (%d/360)·2·pi·r" % th, "周長 = 弧長 + 2r"],
                fields=fields, diagram=svg(800, 660, items))


# ---------------------------------------------------------------- 21_b02
def g_b02(rng):
    th = rng.choice([60, 90, 120])
    r = rng.randint(2, 12)
    sec = Fraction(th, 360) * r * r
    if th == 90:
        tri = [(Fraction(r * r, 2), '')]
        chord = [(r, 2)]
    else:
        tri = [(Fraction(r * r, 4), 3)]
        chord = [(r, 3)] if th == 120 else [(r, '')]
    area = fmt(mk([(sec, 'pi')] + [(-c, b) for c, b in tri]))
    per = fmt(mk([(Fraction(th, 180) * r, 'pi')] + chord))
    c = (400, 300)
    R = 230
    A, B = pol(c, R, 90 + th / 2.0), pol(c, R, 90 - th / 2.0)
    d = "M %s %s " % (_n(A[0]), _n(A[1])) + arc_to(c, R, 90 + th / 2.0, 90 - th / 2.0, ccw=False) + " Z"
    items = [pa(d, "#bcd7f5"), cc(c, R), ln(c, A), ln(c, B), ln(A, B), dot(c),
             tx((c[0] + 30, c[1] + 45), "O"), tx(outp(A, c, 30), "A"), tx(outp(B, c, 30), "B"),
             tx((c[0], c[1] - 70), "%d°" % th), tx((c[0] - 70, c[1] + 40), "r = %d" % r)]
    stem = ("圓 O 的半徑為 %d，A、B 在圓上，∠AOB = %d°。陰影為弦 AB 與劣弧 AB 所圍成的弓形。"
            "求弓形面積（扇形 OAB 面積減去 △OAB 面積），以及弓形周長（弦 AB 加劣弧 AB）。"
            "答案以最簡的 pi 與根號式表示，例如 4*pi - 6*sqrt(3)。" % (r, th))
    fields = [{'key': 'area', 'label': '弓形面積', 'mode': 'expression'},
              {'key': 'perimeter', 'label': '弓形周長', 'mode': 'expression'}]
    return _res('multi_field', stem, {'area': area, 'perimeter': per},
                {'radius': r, 'central_angle_deg': th, 'shaded': 'minor segment cut by chord AB'},
                ["扇形面積 = (%d/360)·pi·r²" % th, "△OAB 面積由特殊三角形求得", "面積 = 扇形 − 三角形",
                 "周長 = 弦 AB + 劣弧 AB"],
                fields=fields, diagram=svg(800, 600, items))


# ---------------------------------------------------------------- 21_b03
def g_b03(rng):
    dq = rng.randint(2, 9)
    dp = dq + rng.randint(2, 7)
    rr = (dq + dp) / 2.0
    P = (dp * math.cos(math.radians(35)), dp * math.sin(math.radians(35)))
    Q = (dq * math.cos(math.radians(-150)), dq * math.sin(math.radians(-150)))
    F = Fit(cb((0, 0), rr) + [P, Q], 800, 700, 100)
    fo, fp, fq = F(0, 0), F(P), F(Q)
    items = [cc(fo, F.s * rr), ln(fo, fp, dash=True), ln(fo, fq, dash=True), dot(fo), dot(fp), dot(fq),
             tx((fo[0] - 28, fo[1] + 40), "O"), tx(outp(fp, fo, 30), "P"), tx(outp(fq, fo, 30), "Q"),
             tx(outp(mid(fo, fp), fo, 0) if False else (mid(fo, fp)[0] + 10, mid(fo, fp)[1] - 18), "OP = %d" % dp, "start"),
             tx((mid(fo, fq)[0] - 10, mid(fo, fq)[1] + 44), "OQ = %d" % dq, "end")]
    stem = ("點 P 在圓 O 外，點 Q 在圓 O 內，OP = %d，OQ = %d。設圓 O 的半徑為 r，則 a < r < b。請填入 a 與 b。" % (dp, dq))
    fields = [{'key': 'a', 'label': '下界 a', 'mode': 'number'}, {'key': 'b', 'label': '上界 b', 'mode': 'number'}]
    return _res('multi_field', stem, {'a': str(dq), 'b': str(dp)},
                {'OP': dp, 'OQ': dq, 'P_position': 'outside circle', 'Q_position': 'inside circle'},
                ["Q 在圓內：OQ < r", "P 在圓外：OP > r", "故 %d < r < %d" % (dq, dp)],
                fields=fields, diagram=svg(800, 700, items))


# ---------------------------------------------------------------- 21_b04
def g_b04(rng):
    while True:
        t = rng.randint(4, 12)
        d = rng.randint(1, t - 1)
        if d >= 0.32 * t:
            break
    r = Fraction(t * t - d * d, 2 * d)
    R = float(r)
    OP = R + d
    P = (OP, 0.0)
    A = (R, 0.0)
    T = (R * R / OP, R * t / OP)
    F = Fit(cb((0, 0), R) + [P], 800, 640, 90)
    fo, fp, fa, ft = F(0, 0), F(P), F(A), F(T)
    items = [cc(fo, F.s * R), ln(F(-R, 0), fp), ln(fo, ft, dash=True), ln(fp, ft, sw=4),
             dot(fo), dot(fa), dot(ft), dot(fp),
             tx((fo[0] - 28, fo[1] + 40), "O"), tx((fa[0] - 22, fa[1] - 18), "A"),
             tx(outp(ft, fo, 32), "T"), tx((fp[0] + 25, fp[1] - 18), "P"),
             tx(outp(mid(fp, ft), fo, 40), "PT = %d" % t), tx((mid(fa, fp)[0], fa[1] + 46), "PA = %d" % d)]
    stem = ("P 在圓 O 外，PT 切圓 O 於 T，PT = %d。直線 PO 與圓 O 交於 A（A 在線段 PO 上），PA = %d。"
            "求圓 O 的半徑。（填整數或最簡分數）" % (t, d))
    return _res('number', stem, fx(r), {'PT': t, 'PA': d, 'tangent_point': 'T', 'A_on_segment_PO': True},
                ["OT ⊥ PT，△OTP 為直角三角形", "OP = r + %d，(r+%d)² = r² + %d²" % (d, d, t), "r = (%d² − %d²)/(2·%d) = %s" % (t, d, d, fx(r))],
                diagram=svg(800, 640, items))


# ---------------------------------------------------------------- 21_b05
def g_b05(rng):
    qs = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
    while True:
        r1, r2 = rng.randint(1, 7), rng.randint(1, 7)
        q1, q2 = rng.sample(qs, 2)
        c1 = (q1[0] * r1, q1[1] * r1)
        c2 = (q2[0] * r2, q2[1] * r2)
        ax = rng.choice(['x', 'y'])
        dist = abs(c1[0] - c2[0]) if ax == 'x' else abs(c1[1] - c2[1])
        if (c1[0] - c2[0]) ** 2 + (c1[1] - c2[1]) ** 2 > (r1 + r2) ** 2 and dist >= 2:
            break
    E = max(abs(c1[0]) + r1, abs(c1[1]) + r1, abs(c2[0]) + r2, abs(c2[1]) + r2) + 0.6
    F = Fit([(-E, -E), (E, E)], 800, 800, 90)
    fo = F(0, 0)
    items = [ln(F(-E, 0), F(E, 0)), ln(F(0, -E), F(0, E)),
             tx((F(E, 0)[0] + 24, F(E, 0)[1] + 10), "x"), tx((F(0, E)[0] + 24, F(0, E)[1] + 8), "y"),
             tx((fo[0] + 22, fo[1] + 36), "O")]
    for (c, r, col, nm, tp, lb) in ((c1, r1, "#1f5fbf", "C1", (c1[0], 0) if ax == 'x' else (0, c1[1]), "P"),
                                    (c2, r2, "#c0392b", "C2", (c2[0], 0) if ax == 'x' else (0, c2[1]), "Q")):
        fc = F(c)
        items.append(cc(fc, F.s * r, "none", col))
        items.append(dot(fc, 5, col))
        items.append(tx((fc[0], fc[1] - 16), nm, "middle", col))
        ft = F(tp)
        items.append(dot(ft, 7, col))
        if ax == 'x':
            items.append(tx((ft[0], ft[1] + 40 if c[1] > 0 else ft[1] - 18), lb, "middle", col))
        else:
            items.append(tx((ft[0] - 28 if c[0] > 0 else ft[0] + 28, ft[1] + 10), lb, "middle", col))
    stem = ("坐標平面上兩圓 C1、C2 皆與 x 軸、y 軸相切，圓心分別為 (%d, %d)、(%d, %d)，且兩圓不重疊。"
            "C1 與 %s 軸相切於 P，C2 與 %s 軸相切於 Q。求 PQ 的長。" % (c1[0], c1[1], c2[0], c2[1], ax, ax))
    return _res('number', stem, str(dist),
                {'C1_center': list(c1), 'C2_center': list(c2), 'axis': ax, 'both_tangent_to_both_axes': True},
                ["與兩軸相切，圓心滿足 |x| = |y| = 半徑", "切點在 %s 軸上，座標分別取圓心的 %s 坐標" % (ax, ax),
                 "PQ = %d" % dist],
                diagram=svg(800, 800, items))


# ---------------------------------------------------------------- 21_b06
def g_b06(rng):
    a, b, c = rng.choice(TR[:4])
    k = rng.choice([1, 1, 2])
    r, t = (a, b) if rng.random() < 0.5 else (b, a)
    r, t, d = r * k, t * k, c * k
    ab = Fraction(2 * r * t, d)
    A = (r * r / float(d), r * t / float(d))
    B = (A[0], -A[1])
    P = (float(d), 0.0)
    F = Fit(cb((0, 0), r) + [P], 900, 700, 90)
    fo, fa, fb, fp = F(0, 0), F(A), F(B), F(P)
    items = [cc(fo, F.s * r), ln(fo, fa, dash=True), ln(fo, fb, dash=True), ln(fp, fa), ln(fp, fb), ln(fa, fb, sw=4),
             dot(fo), dot(fa), dot(fb), dot(fp),
             tx((fo[0] - 28, fo[1] + 40), "O"), tx(outp(fa, fo, 30), "A"), tx(outp(fb, fo, 30), "B"),
             tx((fp[0] + 25, fp[1] + 10), "P")]
    stem = ("圓 O 的半徑為 %d，P 為圓外一點，PA、PB 為圓 O 的兩條切線，A、B 為切點，PA = %d。求弦 AB 的長。（填整數或最簡分數）" % (r, t))
    return _res('number', stem, fx(ab), {'radius': r, 'tangent_length_PA': t, 'tangent_points': ['A', 'B']},
                ["OA ⊥ PA，OP = sqrt(%d²+%d²) = %d" % (r, t, d), "OP 垂直平分 AB，由面積：OA·PA = OP·(AB/2)",
                 "AB = 2·%d·%d/%d = %s" % (r, t, d, fx(ab))],
                diagram=svg(900, 700, items))


# ---------------------------------------------------------------- 21_b07
def g_b07(rng):
    a, b, c = rng.choice(TR[:3])
    k = rng.choice([1, 1, 2])
    r, h = (a, b) if rng.random() < 0.5 else (b, a)
    r, h, R = r * k, h * k, c * k
    cen = (400, 330)
    s = 270.0 / R
    M = (cen[0], cen[1] + r * s)
    A = (cen[0] - h * s, M[1])
    B = (cen[0] + h * s, M[1])
    items = [pa(circ_path(cen, R * s) + " " + circ_path(cen, r * s), "#f4c7a1", rule=True),
             cc(cen, R * s), cc(cen, r * s), ln(A, B, sw=4), dot(cen), dot(A), dot(B), dot(M),
             tx((cen[0] - 26, cen[1] - 14), "O"), tx(outp(A, cen, 32), "A"), tx(outp(B, cen, 32), "B"),
             tx((M[0], M[1] + 42), "M")]
    stem = ("兩圓同心於 O，大圓半徑為 %d，大圓的弦 AB = %d 與小圓相切於 M。求小圓半徑，以及兩圓之間陰影圓環的面積（以 pi 表示）。" % (R, 2 * h))
    fields = [{'key': 'r', 'label': '小圓半徑', 'mode': 'number'}, {'key': 'area', 'label': '圓環面積', 'mode': 'expression'}]
    return _res('multi_field', stem, {'r': str(r), 'area': fmt(mk([(h * h, 'pi')]))},
                {'big_radius': R, 'chord_AB': 2 * h, 'chord_tangent_to_small_circle': True},
                ["OM ⊥ AB，AM = %d" % h, "r² = %d² − %d²" % (R, h), "圓環面積 = pi(R² − r²) = pi·AM²"],
                fields=fields, diagram=svg(800, 660, items))


# ---------------------------------------------------------------- 21_b08
def g_b08(rng):
    while True:
        a, d1, b = rng.randint(2, 8), rng.randint(2, 7), rng.randint(1, 8)
        R2 = a * a + d1 * d1
        if b != a and R2 - b * b >= 4:
            break
    R = math.sqrt(R2)
    d2 = math.sqrt(R2 - b * b)
    F = Fit(cb((0, 0), R), 800, 740, 90)
    fo = F(0, 0)
    pA, pB, pC, pD = F(-a, -d1), F(a, -d1), F(-b, d2), F(b, d2)
    pM, pN = F(0, -d1), F(0, d2)
    items = [cc(fo, F.s * R), ln(pA, pB, sw=4), ln(pC, pD, sw=4), ln(fo, pM, dash=True), ln(fo, pN, dash=True),
             dot(fo), dot(pM), dot(pN), tx((fo[0] - 30, fo[1] + 10), "O", "end"),
             tx(outp(pA, fo, 30), "A"), tx(outp(pB, fo, 30), "B"), tx(outp(pC, fo, 30), "C"), tx(outp(pD, fo, 30), "D"),
             tx((pM[0] + 24, pM[1] + 40), "M"), tx((pN[0] + 24, pN[1] - 14), "N"),
             tx((pM[0] - 14, (fo[1] + pM[1]) / 2.0 + 10), "OM = %d" % d1, "end")]
    stem = ("圓 O 中，弦 AB = %d，弦 CD = %d，AB ∥ CD，圓心 O 到 AB 的距離 OM = %d（M 為垂足），N 為 O 到 CD 的垂足。"
            "求圓 O 的半徑 R，以及 ON 的長。答案以最簡根號式表示（若為整數則填整數）。" % (2 * a, 2 * b, d1))
    fields = [{'key': 'R', 'label': '半徑 R', 'mode': 'expression'}, {'key': 'ON', 'label': 'ON 的長', 'mode': 'expression'}]
    return _res('multi_field', stem, {'R': fmt(mk([(1, R2)])), 'ON': fmt(mk([(1, R2 - b * b)]))},
                {'AB': 2 * a, 'CD': 2 * b, 'OM': d1, 'AB_parallel_CD': True},
                ["AM = %d，R² = AM² + OM² = %d" % (a, R2), "CN = %d，ON² = R² − CN² = %d" % (b, R2 - b * b)],
                fields=fields, diagram=svg(800, 740, items))


# ---------------------------------------------------------------- 21_m01
def g_m01(rng):
    s = rng.randint(2, 12)
    v = rng.choice([1, 2])
    S3 = math.sqrt(3)
    A, B, C, D = (0, 0), (s, 0), (s, s), (0, s)
    if v == 1:
        E = (s / 2.0, -s * S3 / 2)
    else:
        E = (s + s * S3 / 2, s / 2.0)
    F = Fit([A, B, C, D, E], 800, 700, 100)
    fa, fb, fc, fd, fe = F(A), F(B), F(C), F(D), F(E)
    cen = F(s / 2.0, s / 2.0)
    Rp = F.s * s
    if v == 1:
        arc = "M %s %s " % (_n(fe[0]), _n(fe[1])) + arc_to(fb, Rp, 240, 90, ccw=False)
        tri = pg([fa, fb, fe], "#ffe9a8")
        stem = ("正方形 ABCD 的邊長為 %d（A、B、C、D 依逆時針方向排列，A 在左下）。在邊 AB 的外側作正三角形 ABE（E 在正方形外）。"
                "將 △ABE 以 B 為旋轉中心沿順時針方向旋轉（取小於 180° 的旋轉角），使 E 落在 C 的位置。"
                "求 E 點所經過的圓弧長，答案以 pi 表示。" % s)
        lab = "∠ABE 與 ∠ABC"
    else:
        arc = "M %s %s " % (_n(fe[0]), _n(fe[1])) + arc_to(fb, Rp, 30, 180, ccw=True)
        tri = pg([fb, fc, fe], "#ffe9a8")
        stem = ("正方形 ABCD 的邊長為 %d（A、B、C、D 依逆時針方向排列，A 在左下）。在邊 BC 的外側作正三角形 BCE（E 在正方形外）。"
                "將 △BCE 以 B 為旋轉中心沿逆時針方向旋轉（取小於 180° 的旋轉角），使 E 落在 A 的位置。"
                "求 E 點所經過的圓弧長，答案以 pi 表示。" % s)
        lab = "∠CBE 與 ∠ABC"
    items = [tri, pg([fa, fb, fc, fd], "none"), pa(arc, "none", "#c0392b", 3, True)]
    for nm, p in (("A", fa), ("B", fb), ("C", fc), ("D", fd)):
        items.append(tx(outp(p, cen, 32), nm))
        items.append(dot(p))
    items.append(dot(fe))
    items.append(tx(outp(fe, cen, 32), "E"))
    ans = fmt(mk([(Fraction(5 * s, 6), 'pi')]))
    return _res('expression', stem, ans, {'side': s, 'variant': v, 'rotation_center': 'B', 'rotation_angle_deg': 150,
                                           'direction': 'clockwise' if v == 1 else 'counterclockwise'},
                ["旋轉角 = 60° + 90° = 150°（%s）" % lab, "E 的軌跡是以 B 為圓心、半徑 %d 的圓弧" % s, "弧長 = 150/360·2·pi·%d" % s],
                diagram=svg(800, 700, items))


# ---------------------------------------------------------------- incircle helpers
def inc_geo(a, b, c):
    ax = (a * a + c * c - b * b) / (2.0 * a)
    ay = math.sqrt(max(c * c - ax * ax, 0.0))
    A, B, C = (ax, ay), (0.0, 0.0), (float(a), 0.0)
    s = (a + b + c) / 2.0
    ar = math.sqrt(s * (s - a) * (s - b) * (s - c))
    r = ar / s
    I = ((a * A[0] + b * B[0] + c * C[0]) / (2 * s), (a * A[1]) / (2 * s))

    def along(P, Q, dd):
        L = math.hypot(Q[0] - P[0], Q[1] - P[1])
        return (P[0] + (Q[0] - P[0]) * dd / L, P[1] + (Q[1] - P[1]) * dd / L)
    D = (s - b, 0.0)
    Fp = along(B, A, s - b)
    E = along(C, A, s - c)
    return A, B, C, I, r, D, E, Fp


def inc_svg(a, b, c, sides=True):
    A, B, C, I, r, D, E, Fp = inc_geo(a, b, c)
    F = Fit([A, B, C] + cb(I, r), 900, 760, 120)
    fa, fb, fc, fi = F(A), F(B), F(C), F(I)
    items = [cc(fi, F.s * r, "#e8f1fb"), pg([fa, fb, fc], "none")]
    for p in (D, E, Fp):
        items.append(dot(F(p), 7, "#c0392b"))
    for nm, p in (("A", fa), ("B", fb), ("C", fc)):
        items.append(tx(outp(p, fi, 38), nm))
    for nm, p in (("D", D), ("E", E), ("F", Fp)):
        items.append(tx(outp(F(p), fi, 34), nm))
    if sides:
        items.append(tx(outp(mid(fb, fc), fi, 62), "BC = %d" % a))
        items.append(tx(outp(mid(fc, fa), fi, 62), "CA = %d" % b))
        items.append(tx(outp(mid(fa, fb), fi, 62), "AB = %d" % c))
    return svg(900, 760, items)


def g_m02(rng):
    while True:
        a, b, c = rng.randint(5, 15), rng.randint(5, 15), rng.randint(5, 15)
        if min(b + c - a, a + c - b, a + b - c) >= 3:
            break
    ans = {'AF': fx(Fraction(b + c - a, 2)), 'BD': fx(Fraction(a + c - b, 2)), 'CE': fx(Fraction(a + b - c, 2))}
    stem = ("△ABC 的內切圓與 BC、CA、AB 分別切於 D、E、F。BC = %d，CA = %d，AB = %d。求 AF、BD、CE 的長。（各填整數或最簡分數）" % (a, b, c))
    fields = [{'key': 'AF', 'label': 'AF 的長', 'mode': 'number'}, {'key': 'BD', 'label': 'BD 的長', 'mode': 'number'},
              {'key': 'CE', 'label': 'CE 的長', 'mode': 'number'}]
    return _res('multi_field', stem, ans, {'BC': a, 'CA': b, 'AB': c, 'touch_points': {'D': 'BC', 'E': 'CA', 'F': 'AB'}},
                ["AF = AE = x，BD = BF = y，CD = CE = z", "x+y = %d，y+z = %d，x+z = %d" % (c, a, b),
                 "x = (b+c−a)/2，y = (a+c−b)/2，z = (a+b−c)/2"],
                fields=fields, diagram=inc_svg(a, b, c, True))


# ---------------------------------------------------------------- yes/no kinds
def g_c01(rng):
    r = rng.randint(3, 10)
    rel = rng.choice(['lt', 'eq', 'gt'])
    d = {'lt': rng.randint(1, r - 1), 'eq': r, 'gt': r + rng.randint(1, 5)}[rel]
    cnt = {'lt': 2, 'eq': 1, 'gt': 0}[rel]
    truth = rng.random() < 0.5
    k = cnt if truth else rng.choice([x for x in (0, 1, 2) if x != cnt])
    if rng.random() < 0.5:
        claim = "直線 L 與圓 O 恰有 %d 個交點" % k
    else:
        claim = {0: "直線 L 與圓 O 不相交", 1: "直線 L 為圓 O 的切線", 2: "直線 L 為圓 O 的割線"}[k]
    stmt = "圓 O 的半徑為 %d，圓心 O 到直線 L 的距離為 %d。%s。" % (r, d, claim)
    return yn(stmt, truth, {'radius': r, 'distance_center_to_line': d, 'true_intersection_count': cnt},
              ["比較距離 d 與半徑 r：d<r 有 2 個交點，d=r 有 1 個，d>r 無交點", "此題 d=%d，r=%d，交點數為 %d" % (d, r, cnt)])


def g_c02(rng):
    r = rng.randint(3, 10)
    v = rng.choice([x for x in range(2, 14) if x != r])
    ang = rng.choice([30, 45, 60, 75])
    pool = [
        ("圓 O 的半徑為 %d，直線 L 切圓 O 於 T，則圓心 O 到直線 L 的距離為 %d。" % (r, r), True),
        ("圓 O 的半徑為 %d，直線 L 切圓 O 於 T，則圓心 O 到直線 L 的距離為 %d。" % (r, v), False),
        ("直線 L 切圓 O 於 T，則半徑 OT 垂直於 L。", True),
        ("直線 L 切圓 O 於 T，則 OT 與 L 的夾角為 %d°。" % ang, False),
        ("T 為圓 O 上一點，直線 L 通過 T 且 OT ⊥ L，則 L 為圓 O 的切線。", True),
        ("T 為圓 O 上一點，直線 L 通過 T，且 OT 與 L 的夾角為 %d°，則 L 為圓 O 的切線。" % ang, False),
        ("圓 O 的半徑為 %d，直線 L 與 O 的距離為 %d，則 L 為圓 O 的切線。" % (r, r), True),
        ("圓 O 的半徑為 %d，直線 L 與 O 的距離為 %d，則 L 為圓 O 的切線。" % (r, r - 1), False)]
    truth = rng.random() < 0.5
    stmt, tv = rng.choice([p for p in pool if p[1] == truth])
    return yn(stmt, tv, {'radius': r}, ["切線垂直於過切點的半徑", "圓心到切線的距離等於半徑"])


def g_c03(rng):
    truth = rng.random() < 0.5
    k = 2 if truth else rng.choice([0, 1, 3])
    if rng.random() < 0.5:
        stmt = "P 為圓 O 外一點，則過 P 可作圓 O 的切線恰有 %d 條。" % k
        g = {'P_position': 'outside'}
    else:
        r = rng.randint(2, 8)
        d = r + rng.randint(1, 6)
        stmt = "圓 O 的半徑為 %d，OP = %d，則過 P 可作圓 O 的切線恰有 %d 條。" % (r, d, k)
        g = {'radius': r, 'OP': d}
    return yn(stmt, truth, g, ["圓外一點恰可作兩條切線", "兩條切線的切線長相等"])


def g_c04(rng):
    truth = rng.random() < 0.5
    if rng.random() < 0.6:
        r = rng.randint(2, 9)
        k = 1 if truth else rng.choice([0, 2])
        stmt = "點 P 在圓 O 上（半徑 %d，OP = %d），則過 P 可作圓 O 的切線恰有 %d 條。" % (r, r, k)
        g = {'radius': r, 'OP': r, 'position': 'on circle'}
    else:
        r = rng.randint(3, 9)
        d = rng.randint(1, r - 1)
        k = 0 if truth else rng.choice([1, 2])
        stmt = "點 Q 在圓 O 內（半徑 %d，OQ = %d），則過 Q 可作圓 O 的切線恰有 %d 條。" % (r, d, k)
        g = {'radius': r, 'OQ': d, 'position': 'inside circle'}
    return yn(stmt, truth, g, ["圓上一點恰有 1 條切線", "圓內一點沒有切線"])


def g_c05(rng):
    kind = rng.choice(['cmp', 'eq', 'gen'])
    truth = rng.random() < 0.5
    if kind == 'cmp':
        l2 = rng.randint(4, 12)
        l1 = l2 + rng.randint(2, 6)
        rel = "小於" if truth else rng.choice(["大於", "等於"])
        stmt = ("圓 O 中，弦 AB = %d，弦 CD = %d，O 到 AB 的距離為 m，O 到 CD 的距離為 n，則 m %s n。" % (l1, l2, rel))
        g = {'AB': l1, 'CD': l2}
    elif kind == 'eq':
        l = rng.randint(4, 14)
        rel = "等於" if truth else rng.choice(["小於", "大於"])
        stmt = "圓 O 中，弦 AB = 弦 CD = %d，O 到 AB 的距離為 m，O 到 CD 的距離為 n，則 m %s n。" % (l, rel)
        g = {'AB': l, 'CD': l}
    else:
        stmt = "在同一圓中，弦的弦心距愈%s，弦愈長。" % ("小" if truth else "大")
        g = {}
    return yn(stmt, truth, g, ["同圓中，弦愈長，弦心距愈小；等長弦的弦心距相等"])


def g_c09(rng):
    pool = [("圓 O 中，弦 AB 的垂直平分線必通過圓心 O。", True),
            ("圓 O 中，過圓心 O 且垂直於弦 AB 的直線必平分弦 AB。", True),
            ("圓 O 中，弦 AB 的垂直平分線不一定通過圓心 O。", False),
            ("圓 O 中，過圓心 O 的任一直線必平分弦 AB（AB 不是直徑）。", False),
            ("圓 O 中，平分弦 AB 的直線必通過圓心 O。", False),
            ("圓 O 中，連接圓心 O 與弦 AB 中點（AB 不是直徑）的直線必垂直於 AB。", True)]
    truth = rng.random() < 0.5
    stmt, tv = rng.choice([p for p in pool if p[1] == truth])
    return yn(stmt, tv, {}, ["弦的垂直平分線必過圓心", "圓心與非直徑弦的中點連線垂直於該弦"])


# ---------------------------------------------------------------- ch2_u01
def g_u01(rng):
    types = ['sector', 'onc', 'inside', 'outside']
    rng.shuffle(types)
    pw, ph, R = 500, 450, 130
    items = []
    for i, tp in enumerate(types):
        ox, oy = (i % 2) * pw, (i // 2) * ph
        c = (ox + 250, oy + 260)
        items.append(rc(ox + 4, oy + 4, pw - 8, ph - 8))
        items.append(tx((ox + 40, oy + 50), "ABCD"[i]))
        if tp == 'sector':
            V = c
            a1, a2 = 20, 110
        elif tp == 'onc':
            V = pol(c, R, 250)
            a1, a2 = 30, 140
        elif tp == 'inside':
            V = (c[0] + 35, c[1] + 45)
            a1, a2 = 30, 140
        else:
            V = pol(c, 1.6 * R, 90)
            al = math.degrees(math.acos(1 / 1.6))
            a1, a2 = 90 - al, 90 + al
        p1 = pol(c, R, a1)
        d = "M %s %s L %s %s " % (_n(V[0]), _n(V[1]), _n(p1[0]), _n(p1[1])) + arc_to(c, R, a1, a2) + " Z"
        items.append(pa(d, "#bcd7f5"))
        items.append(cc(c, R))
        items.append(dot(c))
        items.append(tx((c[0] - 30, c[1] + 40), "O"))
        if tp != 'sector':
            items.append(dot(V, 6, "#c0392b"))
            if tp == 'onc':
                items.append(tx(outp(V, c, 32), "P"))
            elif tp == 'inside':
                items.append(tx((V[0] + 24, V[1] + 34), "P"))
            else:
                items.append(tx((V[0] + 26, V[1] + 10), "P"))
    idx = types.index('sector')
    stem = "下列四圖中，O 為圓心，陰影區域皆由一段圓弧與兩條線段圍成。哪一圖的陰影區域是此圓的扇形？"
    texts = ["圖 %s 的陰影區域" % L for L in "ABCD"]
    return sc(stem, texts, idx, {'panels': {"ABCD"[i]: types[i] for i in range(4)},
                                  'definition': 'sector requires both straight sides to be radii meeting at center O'},
              ["扇形的兩條直線邊都是半徑，交點在圓心 O", "只有交點為圓心的圖符合"], svg(1000, 900, items))


# ---------------------------------------------------------------- ch2_u02
def g_u02(rng):
    r = rng.choice([4, 5, 6])
    types = ['secant', 'tangent', 'outside']
    rng.shuffle(types)
    ds = []
    for t in types:
        ds.append(rng.randint(1, r - 1) if t == 'secant' else (r if t == 'tangent' else r + rng.randint(1, 3)))
    s = 270.0 / (r + 3)
    c = (400, 400)
    H1, H2, H3 = (c[0], c[1] - ds[0] * s), (c[0] + ds[1] * s, c[1]), (c[0], c[1] + ds[2] * s)
    items = [cc(c, r * s), dot(c), tx((c[0] - 30, c[1] + 10), "O", "end"),
             ln((c[0] - 350, H1[1]), (c[0] + 350, H1[1]), "#1f5fbf"),
             ln((H2[0], c[1] - 350), (H2[0], c[1] + 350), "#c0392b"),
             ln((c[0] - 350, H3[1]), (c[0] + 350, H3[1]), "#2e8b57"),
             ln(c, H1, dash=True), ln(c, H2, dash=True), ln(c, H3, dash=True),
             dot(H1), dot(H2), dot(H3),
             tx((c[0] - 345, H1[1] - 12), "l1", "start", "#1f5fbf"),
             tx((H2[0] + 14, c[1] - 318), "l2", "start", "#c0392b"),
             tx((c[0] - 345, H3[1] + 38), "l3", "start", "#2e8b57"),
             tx((c[0] + 12, (c[1] + H1[1]) / 2.0 + 10), "OH1 = %d" % ds[0], "start"),
             tx(((c[0] + H2[0]) / 2.0, c[1] + 40), "OH2 = %d" % ds[1]),
             tx((c[0] + 12, (c[1] + H3[1]) / 2.0 + 10), "OH3 = %d" % ds[2], "start")]
    claims = {'secant': "與圓 O 交於兩點", 'tangent': "為圓 O 的切線", 'outside': "與圓 O 沒有交點"}
    ti = rng.randrange(3)
    true_pair = (ti, types[ti])
    falses = [(i, t) for i in range(3) for t in claims if t != types[i]]
    fl = rng.sample(falses, 3)
    opts = [true_pair] + fl
    rng.shuffle(opts)
    texts = ["l%d %s" % (i + 1, claims[t]) for i, t in opts]
    idx = opts.index(true_pair)
    stem = ("圓 O 的半徑為 %d。直線 l1、l2、l3 與圓心 O 的距離分別為 OH1 = %d、OH2 = %d、OH3 = %d"
            "（H1、H2、H3 為垂足，如圖）。下列敘述何者正確？" % (r, ds[0], ds[1], ds[2]))
    return sc(stem, texts, idx, {'radius': r, 'distances': {'l1': ds[0], 'l2': ds[1], 'l3': ds[2]}},
              ["距離 < 半徑：割線；距離 = 半徑：切線；距離 > 半徑：不相交"], svg(800, 800, items))


# ---------------------------------------------------------------- ch2_u03
def g_u03(rng):
    r = rng.randint(4, 12)
    rel = rng.choice(['lt', 'eq', 'gt'])
    if rel == 'lt':
        ok, bad, word = rng.choice([20, 30, 40, 45, 50, 55]), rng.sample([60, 75, 90, 120, 150], 3), "小於"
    elif rel == 'eq':
        ok, bad, word = 60, rng.sample([30, 45, 90, 120, 150], 3), "等於"
    else:
        ok, bad, word = rng.choice([70, 90, 110, 130, 150]), rng.sample([20, 30, 45, 60], 3), "大於"
    opts = [ok] + bad
    rng.shuffle(opts)
    stem = ("圓 O 的半徑為 %d，弦 AB 的長%s半徑 %d，且 ∠AOB 為小於 180° 的圓心角。下列何者可能是 ∠AOB 的度數？"
            "（提示：弦長等於半徑時，△OAB 為正三角形。）" % (r, word, r))
    return sc(stem, ["%d°" % x for x in opts], opts.index(ok),
              {'radius': r, 'relation_chord_to_radius': word, 'angle_less_than_180': True},
              ["弦長 = 半徑時 ∠AOB = 60°", "弦愈長，圓心角愈大"])


# ---------------------------------------------------------------- ch2_u04
def g_u04(rng):
    x, y, z = rng.sample(range(2, 10), 3)
    a, b, c = y + z, x + z, x + y
    truep = ["AE = AF", "BD = BF", "CD = CE"]
    falsep = ["AF = BF", "BD = CD", "AE = CE", "AF = CD", "BF = CE"]
    bad = rng.choice(falsep)
    opts = truep + [bad]
    rng.shuffle(opts)
    stem = ("△ABC 的內切圓 O 與 BC、CA、AB 分別切於 D、E、F，AB = %d，BC = %d，CA = %d（如圖）。下列哪一個等式不成立？" % (c, a, b))
    return sc(stem, opts, opts.index(bad), {'AB': c, 'BC': a, 'CA': b, 'tangent_lengths': {'A': x, 'B': y, 'C': z}},
              ["同一點引出的兩條切線長相等：AE=AF，BD=BF，CD=CE", "三邊不全相等，其他等式不成立"],
              inc_svg(a, b, c, True))


# ---------------------------------------------------------------- ch2_k01
def g_k01(rng):
    a, b, c = rng.choice(TR[:3])
    k = rng.choice([1, 1, 2])
    p, q, h = a * k, b * k, c * k
    if rng.random() < 0.5:
        p, q = q, p
    dist = {'B': p, 'D': q, 'C': h}
    conds = []
    names = ['B', 'C', 'D']
    for ni in range(1, 3):
        for S in combinations(names, ni):
            rest = [n for n in names if n not in S]
            for nt in range(1, len(rest) + 1):
                for T in combinations(rest, nt):
                    lo = max(dist[n] for n in S)
                    up = min(dist[n] for n in T)
                    if lo < up:
                        conds.append((S, T, lo, up))
    c1, c2 = rng.sample(conds, 2)

    def txt(cd):
        return "%s 在圓內，且 %s 在圓外" % ('、'.join(cd[0]), '、'.join(cd[1]))
    F = Fit([(0, 0), (p, q)], 800, 640, 110)
    fa, fb, fc, fd = F(0, 0), F(p, 0), F(p, q), F(0, q)
    cen = mid(fa, fc)
    items = [pg([fa, fb, fc, fd]), dot(fa, 8, "#c0392b"),
             tx(outp(fa, cen, 30), "A"), tx(outp(fb, cen, 30), "B"), tx(outp(fc, cen, 30), "C"), tx(outp(fd, cen, 30), "D"),
             tx((mid(fa, fb)[0], fa[1] + 80), "AB = %d" % p), tx((fa[0] - 56, mid(fa, fd)[1] + 10), "AD = %d" % q, "end")]
    stem = ("矩形 ABCD 中，AB = %d，AD = %d。以頂點 A 為圓心、r 為半徑作圓（r > 0）。\n"
            "(1) 若 %s，則 a1 < r < b1。\n(2) 若 %s，則 a2 < r < b2。\n請填入 a1、b1、a2、b2。" % (p, q, txt(c1), txt(c2)))
    fields = [{'key': 'a1', 'label': '(1) 下界 a1', 'mode': 'number'}, {'key': 'b1', 'label': '(1) 上界 b1', 'mode': 'number'},
              {'key': 'a2', 'label': '(2) 下界 a2', 'mode': 'number'}, {'key': 'b2', 'label': '(2) 上界 b2', 'mode': 'number'}]
    ans = {'a1': str(c1[2]), 'b1': str(c1[3]), 'a2': str(c2[2]), 'b2': str(c2[3])}
    return _res('multi_field', stem, ans,
                {'AB': p, 'AD': q, 'AC': h, 'center': 'A', 'condition1': txt(c1), 'condition2': txt(c2)},
                ["AB = %d，AD = %d，AC = %d" % (p, q, h), "圓內：距離 < r；圓外：距離 > r", "下界取圓內頂點的最大距離，上界取圓外頂點的最小距離"],
                fields=fields, diagram=svg(800, 640, items))


# ---------------------------------------------------------------- ch2_k02
def g_k02(rng):
    a = rng.randint(2, 12)
    F = Fit([(0, 0), (a, a)], 700, 700, 110)
    fa, fb, fc, fd = F(0, 0), F(a, 0), F(a, a), F(0, a)
    R = F.s * a
    d = ("M %s %s " % (_n(fb[0]), _n(fb[1])) + arc_to(fa, R, 0, 90) + " " + arc_to(fc, R, 180, 270) + " Z")
    cen = mid(fa, fc)
    items = [pa(d, "#bcd7f5"), pg([fa, fb, fc, fd]),
             tx(outp(fa, cen, 30), "A"), tx(outp(fb, cen, 30), "B"), tx(outp(fc, cen, 30), "C"), tx(outp(fd, cen, 30), "D"),
             tx((mid(fa, fb)[0], fa[1] + 72), "AB = %d" % a)]
    stem = ("正方形 ABCD 的邊長為 %d（A、B、C、D 依逆時針排列，A 在左下）。以 A 為圓心、AB 為半徑作四分之一圓弧 BD；"
            "以 C 為圓心、CB 為半徑作四分之一圓弧 BD。兩弧圍成的陰影（透鏡形）面積為何？答案以 pi 表示。" % a)
    ans = fmt(mk([(Fraction(a * a, 2), 'pi'), (-a * a, '')]))
    return _res('expression', stem, ans, {'side': a, 'arcs': 'quarter circles centered A and C, both radius side'},
                ["兩個四分之一圓面積和 = 2·(1/4)·pi·%d² " % a, "兩者覆蓋整個正方形，重疊處（陰影）被多算一次", "陰影 = 兩扇形面積和 − 正方形面積"],
                diagram=svg(700, 700, items))


# ---------------------------------------------------------------- ch2_k03
def g_k03(rng):
    t = rng.randint(3, 9)
    if rng.random() < 0.4:
        r2 = rng.randint(1, t - 1) ** 2
    else:
        r2 = rng.choice([m for m in range(2, t * t) if math.isqrt(m) ** 2 != m])
    d2 = r2 + t * t
    r = math.sqrt(r2)
    s = t + r
    F = Fit([(0, 0), (s, s)], 800, 700, 100)
    fa, fb, fc, fd = F(0, 0), F(s, 0), F(s, s), F(0, s)
    fo, fe, ff = F(r, r), F(r, 0), F(0, r)
    cen = mid(fa, fc)
    items = [pg([fa, fb, fc, fd]), cc(fo, F.s * r, "#e8f1fb"), ln(fo, fb, dash=True), ln(fo, fe, dash=True),
             dot(fo), dot(fe), dot(ff),
             tx(outp(fa, cen, 30), "A"), tx(outp(fb, cen, 30), "B"), tx(outp(fc, cen, 30), "C"), tx(outp(fd, cen, 30), "D"),
             tx((fo[0] - 6, fo[1] - 16), "O"), tx((fe[0], fe[1] + 44), "E"), tx((ff[0] - 24, ff[1] + 10), "F", "end"),
             tx((mid(fe, fb)[0], fb[1] + 82), "BE = %d" % t),
             tx((mid(fo, fb)[0] + 26, mid(fo, fb)[1] - 16), "OB = %s" % sqrt_str(d2))]
    stem = ("正方形 ABCD 中，圓 O 與邊 AB、AD 相切，切點分別為 E（在 AB 上）、F（在 AD 上），且圓在正方形內部。"
            "B 在圓外，BE = %d，OB = %s。求正方形 ABCD 的邊長。答案以最簡根號式表示。" % (t, sqrt_str(d2)))
    ans = fmt(mk([(t, ''), (1, r2)]), True)
    return _res('expression', stem, ans, {'BE': t, 'OB_squared': d2, 'tangent_sides': ['AB', 'AD']},
                ["OE ⊥ AB，△OEB 為直角三角形：r² = OB² − BE² = %d" % r2, "AEOF 為正方形，AE = r", "邊長 = AE + EB = r + %d" % t],
                diagram=svg(800, 700, items))


# ---------------------------------------------------------------- ch2_k05
def g_k05(rng):
    phi = rng.randint(40, 120)
    d = 1.0 / math.sin(math.radians(phi / 2.0))
    al = 90 - phi / 2.0
    A = (math.cos(math.radians(al)), math.sin(math.radians(al)))
    B = (A[0], -A[1])
    P = (d, 0.0)
    F = Fit(cb((0, 0), 1.0) + [P, (d + 1.15, 0)], 900, 700, 90)
    fo, fa, fb, fp = F(0, 0), F(A), F(B), F(P)
    items = [cc(fo, F.s), ln(fo, fa, dash=True), ln(fo, fb, dash=True), ln(fp, fa, sw=4), ln(fp, fb, sw=4),
             dot(fo), dot(fa), dot(fb), dot(fp),
             tx((fo[0] - 28, fo[1] + 40), "O"), tx(outp(fa, fo, 30), "A"), tx(outp(fb, fo, 30), "B"),
             tx((fp[0] + 28, fp[1] + 10), "P", "start"), tx((fp[0] + 28, fp[1] + 56), "∠APB = %d°" % phi, "start")]
    stem = ("P 為圓 O 外一點，PA、PB 為圓 O 的兩條切線，A、B 為切點，∠APB = %d°。求劣弧 AB 的度數。" % phi)
    return _res('number', stem, str(180 - phi), {'angle_APB_deg': phi, 'tangent_points': ['A', 'B']},
                ["OA ⊥ PA，OB ⊥ PB，四邊形 OAPB 內角和 360°", "∠AOB = 360° − 90° − 90° − %d° = %d°" % (phi, 180 - phi), "劣弧 AB 的度數等於 ∠AOB"],
                diagram=svg(900, 700, items))


# ---------------------------------------------------------------- ch2_k06
def g_k06(rng):
    m = rng.randint(1, 8)
    M = m + rng.randint(2, 12)
    r = (M - m) / 2.0
    d = (M + m) / 2.0
    P = (d, 0.0)
    T = (r * r / d, r * math.sqrt(d * d - r * r) / d)
    F = Fit(cb((0, 0), r) + [P], 900, 700, 90)
    fo, fp, ft = F(0, 0), F(P), F(T)
    fn, ff = F(r, 0), F(-r, 0)
    items = [cc(fo, F.s * r), ln(ff, fp), ln(fp, ft, dash=True), ln(fo, ft, dash=True),
             dot(fo), dot(fn), dot(ff), dot(ft), dot(fp),
             tx((fo[0] - 28, fo[1] + 40), "O"), tx(outp(ft, fo, 30), "T"), tx((fp[0] + 25, fp[1] - 18), "P"),
             tx((mid(fn, fp)[0], fn[1] + 44), "PN = %d" % m), tx((mid(ff, fp)[0], ff[1] + 88), "PF = %d" % M)]
    stem = ("P 為圓 O 外一點，直線 PO 交圓於 N、F（N 較靠近 P），PN = %d（P 到圓的最短距離），PF = %d（P 到圓的最遠距離）。"
            "過 P 作圓 O 的切線 PT（T 為切點），求切線長 PT。答案以最簡根號式表示。" % (m, M))
    return _res('expression', stem, sqrt_str(m * M), {'PN': m, 'PF': M, 'collinear': ['P', 'N', 'O', 'F']},
                ["NF = 直徑 = %d，半徑 r = %s，OP = r + %d" % (M - m, fx(Fraction(M - m, 2)), m),
                 "PT² = OP² − r² = PN·PF = %d" % (m * M), "PT = sqrt(%d)" % (m * M)],
                diagram=svg(900, 700, items))


# ---------------------------------------------------------------- ch2_e01
def g_e01(rng):
    while True:
        R = rng.randint(5, 13)
        u = rng.randint(3, R - 1)
        v = rng.randint(1, u - 1)
        if u > v:
            break
    n = R * R - u * u + v * v
    oc = math.sqrt(u * u - v * v)
    ac = math.sqrt(n)
    F = Fit(cb((0, 0), R), 800, 740, 90)
    fo = F(0, 0)
    fa, fbb, fcc, fdd = F(-ac, -oc), F(ac, -oc), F(0, -oc), F(-v, -oc)
    items = [cc(fo, F.s * R), ln(fa, fbb, sw=4), ln(fo, fdd, sw=4), ln(fo, fcc, dash=True),
             dot(fo), dot(fa), dot(fbb), dot(fcc), dot(fdd),
             tx((fo[0] - 28, fo[1] - 14), "O"), tx(outp(fa, fo, 32), "A"), tx(outp(fbb, fo, 32), "B"),
             tx((fcc[0] + 26, fcc[1] + 40), "C"), tx((fdd[0] - 20, fdd[1] + 40), "D"),
             tx((mid(fo, fdd)[0] - 14, mid(fo, fdd)[1] - 6), "OD = %d" % u, "end"),
             tx((mid(fdd, fcc)[0], fdd[1] + 84), "CD = %d" % v)]
    stem = ("圓 O 的半徑為 %d，C 為弦 AB 的中點，D 在線段 AC 上（D 介於 A、C 之間），OD = %d，CD = %d。求弦 AB 的長。答案以最簡根號式表示。" % (R, u, v))
    return _res('expression', stem, fmt(mk([(1, 4 * n)])), {'radius': R, 'OD': u, 'CD': v, 'C_is_midpoint_of_AB': True},
                ["C 為弦中點，故 OC ⊥ AB", "OC² = OD² − CD² = %d" % (u * u - v * v),
                 "AC² = OA² − OC² = %d，AB = 2·AC = 2·sqrt(%d)" % (n, n)],
                diagram=svg(800, 740, items))


# ---------------------------------------------------------------- racetrack helpers
def track_path(F, x0, x1, r):
    p1, p2, p3, p4 = F(x0, r), F(x1, r), F(x1, -r), F(x0, -r)
    Rp = F.s * r
    return ("M %s %s L %s %s A %s %s 0 0 1 %s %s L %s %s A %s %s 0 0 1 %s %s Z"
            % (_n(p1[0]), _n(p1[1]), _n(p2[0]), _n(p2[1]), _n(Rp), _n(Rp), _n(p3[0]), _n(p3[1]),
               _n(p4[0]), _n(p4[1]), _n(Rp), _n(Rp), _n(p1[0]), _n(p1[1])))


def g_l01(rng):
    d = rng.randint(20, 60)
    L = int(math.pi * d) + rng.randint(40, 120)
    x = (L - math.pi * d) / 2.0
    F = Fit([(-d / 2.0, -d / 2.0), (x + d / 2.0, d / 2.0)], 1000, 520, 90)
    r = d / 2.0
    items = [pa(track_path(F, 0, x, r), "#eeeeee"), ln(F(0, r), F(0, -r), dash=True),
             tx((F(0, 0)[0] + 12, F(0, 0)[1] + 10), "d = %d" % d, "start"),
             tx((F(x / 2.0, r)[0], F(x / 2.0, r)[1] - 18), "x"),
             tx((F(x / 2.0, -r)[0], F(x / 2.0, -r)[1] + 44), "內緣全長 %d" % L)]
    stem = ("某跑道的內緣由兩條相同的直線段（各長 x 公尺）與兩個半圓組成（如圖），兩個半圓合成直徑 %d 公尺的圓，內緣全長 %d 公尺。"
            "求 x，以含 pi 的式子表示。" % (d, L))
    ans = fmt(mk([(Fraction(L, 2), ''), (Fraction(-d, 2), 'pi')]), True)
    return _res('expression', stem, ans, {'diameter': d, 'inner_total_length': L, 'straight_segments': 2, 'semicircles': 2},
                ["全長 = 2x + pi·d", "x = (%d − %d·pi)/2" % (L, d)], diagram=svg(1000, 520, items))


def g_l02(rng):
    found = None
    for _ in range(400):
        L1 = rng.choice([120, 132, 144, 156, 168, 180, 192, 204, 216, 228, 240])
        w = rng.randint(3, 6)
        n = rng.randint(2, 4)
        r1 = L1 / 12.0
        x = (L1 - 2 * math.pi * r1) / 2.0
        rn = r1 + (n - 1) * w
        Fi = Fit([(-rn, -rn), (x + rn, rn)], 1000, 640, 70)
        if Fi.s * w >= 44:
            found = (L1, w, n, r1, x, Fi)
            break
    if not found:
        L1, w, n = 120, 6, 2
        r1 = L1 / 12.0
        x = (L1 - 2 * math.pi * r1) / 2.0
        rn = r1 + (n - 1) * w
        found = (L1, w, n, r1, x, Fit([(-rn, -rn), (x + rn, rn)], 1000, 640, 70))
    L1, w, n, r1, x, Fi = found
    items = []
    for k in range(1, n + 1):
        rk = r1 + (k - 1) * w
        items.append(pa(track_path(Fi, 0, x, rk), "none", "#1f5fbf" if k == 1 else "#222"))
        p = Fi(x / 2.0, rk)
        items.append(tx((p[0], p[1] - 8), str(k)))
    stem = ("跑道每一道的跑線都由兩條相同的直線段與兩個半圓組成，各道直線段長度相同、半圓同心；相鄰兩道的間距為 %d 公尺，"
            "第 1 道在最內側且跑線全長 %d 公尺。求第 %d 道跑線的全長（公尺），以含 pi 的式子表示。" % (w, L1, n))
    ans = fmt(mk([(L1, ''), (2 * (n - 1) * w, 'pi')]), True)
    return _res('expression', stem, ans, {'lane1_total': L1, 'lane_spacing': w, 'target_lane': n},
                ["直線段長不變，兩個半圓合成一圓", "第 %d 道半圓半徑比第 1 道多 %d" % (n, (n - 1) * w),
                 "全長增加 2·pi·%d" % ((n - 1) * w)],
                diagram=svg(1000, 640, items))


def g_l03(rng):
    w = rng.choice(["0.9", "1.0", "1.2", "1.22", "1.25", "1.5"])
    pis = rng.choice(["3.14", "3.1416"])
    a = rng.randint(1, 3)
    k = rng.randint(1, 3)
    b = a + k
    val = (Decimal(2) * Decimal(pis) * Decimal(w) * Decimal(k)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    gap, x = 2.5, 8.0
    r0 = 4.0
    rmax = r0 + gap * k
    Fi = Fit([(-rmax, -rmax), (x + rmax, rmax), (x / 2.0, -rmax - 1.8)], 1000, 620, 70)
    items = []
    for j in range(k + 1):
        rj = r0 + gap * j
        items.append(pa(track_path(Fi, 0, x, rj)))
        p = Fi(x / 2.0, rj)
        items.append(tx((p[0], p[1] - 8), str(a + j)))
    items.append(ln(Fi(x / 2.0, -r0), Fi(x / 2.0, -rmax), "#c0392b", 5))
    fl = Fi(x / 2.0, -rmax)
    items.append(tx((fl[0], fl[1] + 42), "終點線"))
    stem = ("跑道由兩條相同的直線段與兩個半圓彎道組成，相鄰兩道寬 %s 公尺，第 1 道在最內側。每位選手沿各自跑道的中線跑一圈（含兩個半圓彎道），"
            "終點線在同一位置。為使各道選手所跑距離相同，第 %d 道的起跑點要比第 %d 道前移多少公尺？取 pi = %s，答案四捨五入到小數第二位。"
            % (w, b, a, pis))
    return _res('number', stem, str(val), {'lane_width': w, 'inner_lane': a, 'outer_lane': b, 'lane_offset': k, 'pi_value': pis},
                ["兩條跑道每個彎道的半徑差為 %d×%s 公尺" % (k, w), "一圈有兩個半圓，合成一圓，周長差 = 2·pi·半徑差",
                 "2×%s×%s×%d = %s" % (pis, w, k, str(val))],
                diagram=svg(1000, 620, items))


# ---------------------------------------------------------------- dispatcher
GEN = OrderedDict([
    ("21_b01", g_b01), ("21_b02", g_b02), ("21_b03", g_b03), ("21_b04", g_b04),
    ("21_b05", g_b05), ("21_b06", g_b06), ("21_b07", g_b07), ("21_b08", g_b08),
    ("21_m01", g_m01), ("21_m02", g_m02),
    ("ch2_c01", g_c01), ("ch2_c02", g_c02), ("ch2_c03", g_c03), ("ch2_c04", g_c04),
    ("ch2_c05", g_c05), ("ch2_c09", g_c09),
    ("ch2_u01", g_u01), ("ch2_u02", g_u02), ("ch2_u03", g_u03), ("ch2_u04", g_u04),
    ("ch2_k01", g_k01), ("ch2_k02", g_k02), ("ch2_k03", g_k03), ("ch2_k05", g_k05),
    ("ch2_k06", g_k06), ("ch2_e01", g_e01),
    ("ch2_l01", g_l01), ("ch2_l02", g_l02), ("ch2_l03", g_l03),
])


def generate(kind, seed):
    if kind not in GEN:
        raise ValueError("unknown kind: %s" % kind)
    rng = random.Random("%s|%s" % (kind, seed))
    d = GEN[kind](rng)
    return {
        'kind': kind,
        'seed': seed,
        'stem': d['stem'],
        'answer_mode': d['mode'],
        'answer': d['answer'],
        'givens': d['givens'],
        'reference_steps': d['steps'],
        'fields': d.get('fields'),
        'choices': d.get('choices'),
        'diagram': d.get('diagram'),
        'table_data': None,
    }