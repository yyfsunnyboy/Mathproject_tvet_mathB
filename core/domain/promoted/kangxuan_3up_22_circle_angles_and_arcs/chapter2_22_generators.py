import random
import math
from fractions import Fraction


def _fs(v):
    v = Fraction(v)
    return str(v.numerator) if v.denominator == 1 else "%d/%d" % (v.numerator, v.denominator)


def _pi(c):
    c = Fraction(c)
    n, d = c.numerator, c.denominator
    s = "pi" if n == 1 else "%d*pi" % n
    return s if d == 1 else "%s/%d" % (s, d)


def pol(r, deg, c=(0.0, 0.0)):
    t = math.radians(deg)
    return (c[0] + r * math.cos(t), c[1] + r * math.sin(t))


def co(p):
    return [round(p[0], 3), round(p[1], 3)]


class Fig:
    def __init__(s, pts):
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        s.x0 = min(xs)
        s.y1 = max(ys)
        span = max(max(xs) - min(xs), max(ys) - min(ys), 1e-6)
        s.k = 440.0 / span
        s.w = int(round((max(xs) - min(xs)) * s.k + 160))
        s.h = int(round((max(ys) - min(ys)) * s.k + 160))
        s.el = []

    def X(s, p):
        return (80 + (p[0] - s.x0) * s.k, 80 + (s.y1 - p[1]) * s.k)

    def line(s, a, b, dash=False, col="#222", w=3):
        (x1, y1), (x2, y2) = s.X(a), s.X(b)
        s.el.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%d"%s/>'
                    % (x1, y1, x2, y2, col, w, ' stroke-dasharray="10 8"' if dash else ''))

    def circ(s, c, r):
        x, y = s.X(c)
        s.el.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="none" stroke="#222" stroke-width="3"/>'
                    % (x, y, r * s.k))

    def pline(s, pts, col="#c0392b", w=6):
        s.el.append('<polyline points="%s" fill="none" stroke="%s" stroke-width="%d"/>'
                    % (' '.join('%.1f,%.1f' % s.X(p) for p in pts), col, w))

    def poly(s, pts, fill="none"):
        s.el.append('<polygon points="%s" fill="%s" stroke="#222" stroke-width="3"/>'
                    % (' '.join('%.1f,%.1f' % s.X(p) for p in pts), fill))

    def dot(s, p):
        x, y = s.X(p)
        s.el.append('<circle cx="%.1f" cy="%.1f" r="5" fill="#222"/>' % (x, y))

    def lab(s, p, t, ref=None, d=34):
        x, y = s.X(p)
        ox, oy = 24.0, 36.0
        if ref is not None:
            rx, ry = s.X(ref)
            dx, dy = x - rx, y - ry
            n = math.hypot(dx, dy)
            if n > 1e-6:
                ox, oy = dx / n * d, dy / n * d
        if abs(oy) < 12:
            oy -= 24
        s.el.append('<text x="%.1f" y="%.1f" font-size="28" text-anchor="middle" fill="#111">%s</text>'
                    % (x + ox, y + oy + 10, t))

    def svg(s):
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">'
                '<rect x="0" y="0" width="%d" height="%d" fill="#ffffff"/>%s</svg>'
                % (s.w, s.h, s.w, s.h, s.w, s.h, ''.join(s.el)))


def cd(pos, segs, R=1.0, extra=None, showO=True, dashed=(), hi=None, semi=False, nolab=()):
    P = {k: pol(R, v) for k, v in pos.items()}
    if extra:
        P.update(extra)
    if showO:
        P['O'] = (0.0, 0.0)
    pts = [(-R, 0.0 if semi else -R), (R, R)] + list(P.values())
    f = Fig(pts)
    if semi:
        f.pline([pol(R, a) for a in range(0, 181, 5)], col="#222", w=3)
    else:
        f.circ((0.0, 0.0), R)
    if hi:
        a1, a2 = hi
        n = max(2, int((a2 - a1) / 5) + 1)
        f.pline([pol(R, a1 + (a2 - a1) * i / n) for i in range(n + 1)])
    ds = set(dashed)
    for a, b in segs:
        f.line(P[a], P[b], dash=((a, b) in ds or (b, a) in ds))
    for k, p in P.items():
        if k in nolab:
            continue
        f.dot(p)
        f.lab(p, k, ref=None if k == 'O' else (0.0, 0.0))
    return f.svg(), {k: co(p) for k, p in P.items()}


def _yn(stem, truth, givens, steps, svg):
    return dict(stem=stem + "(A:正確 B:錯誤)", mode='yes_no', answer='A' if truth else 'B',
                givens=givens, steps=steps,
                choices=[{'label': 'A', 'text': '正確'}, {'label': 'B', 'text': '錯誤'}], diagram=svg)


def _t0(r):
    return 10 * r.randrange(36)


# ---------------------------------------------------------------- 22_b01
def g_b01(r):
    a, b = r.choice([(2, 1), (3, 1), (4, 1), (5, 1), (3, 2), (5, 3), (5, 4), (7, 5), (8, 1), (9, 1), (11, 1)])
    m = 360 * b // (a + b)
    R = r.randint(3, 12)
    t0 = _t0(r)
    L = Fraction(R * m, 180)
    svg, c = cd({'A': t0, 'B': t0 + m}, [('O', 'A'), ('O', 'B')], R=float(R), hi=(t0, t0 + m))
    stem = ("圓 O 的半徑為 %d,A、B 為圓上兩點,將圓分成優弧 AB 與劣弧 AB,且 優弧度數:劣弧度數 = %d:%d。"
            "求:(1) 劣弧 AB 所對的圓心角 ∠AOB(小於 180°)的度數(整數);"
            "(2) 劣弧 AB 的長(以 pi 表示,格式如 3*pi 或 7*pi/4)。" % (R, a, b))
    return dict(stem=stem, mode='multi_field',
                answer={'angle': str(m), 'arc_length': _pi(L)},
                givens={'radius': R, 'major_to_minor_arc_ratio': '%d:%d' % (a, b), 'coordinates': c},
                steps=["劣弧度數 = 360×%d/(%d+%d) = %d,所以 ∠AOB = %d°" % (b, a, b, m, m),
                       "弧長 = 2×pi×%d×%d/360 = %s" % (R, m, _pi(L))],
                fields=[{'key': 'angle', 'label': '∠AOB 的度數(整數)', 'mode': 'number'},
                        {'key': 'arc_length', 'label': '劣弧 AB 的長(pi 表示)', 'mode': 'expression'}],
                diagram=svg)


# ---------------------------------------------------------------- 22_b02
def g_b02(r):
    x = r.randint(12, 40)
    s = 2 * r.randint(x + 10, 85)
    cdarc = r.randint(40, 360 - s - 40)
    t0 = _t0(r)
    pos = {'A': t0, 'B': t0 + 2 * x, 'C': t0 + s, 'D': t0 + s + cdarc}
    svg, c = cd(pos, [('A', 'B'), ('B', 'C'), ('C', 'D'), ('D', 'A'), ('A', 'C'), ('B', 'D')], showO=False)
    stem = ("圓上有 A、B、C、D 四點,依 A、B、C、D 的順序排列。已知 ∠ACB = %d°,且由 A 經 B 到 C 的弧 ABC(不含 D)的度數為 %d°。"
            "求:弧 AB(不含 C、D)的度數、∠ADB 的度數、∠BDC 的度數(皆為整數)。" % (x, s))
    return dict(stem=stem, mode='multi_field',
                answer={'arc_AB': str(2 * x), 'angle_ADB': str(x), 'angle_BDC': str(s // 2 - x)},
                givens={'angle_ACB': x, 'arc_ABC_not_containing_D': s, 'order': 'A,B,C,D', 'coordinates': c},
                steps=["弧 AB = 2∠ACB = %d°" % (2 * x),
                       "∠ADB 與 ∠ACB 對同弧 AB,故 ∠ADB = %d°" % x,
                       "弧 BC = %d − %d = %d°,∠BDC = %d°" % (s, 2 * x, s - 2 * x, s // 2 - x)],
                fields=[{'key': 'arc_AB', 'label': '弧 AB 的度數', 'mode': 'number'},
                        {'key': 'angle_ADB', 'label': '∠ADB 的度數', 'mode': 'number'},
                        {'key': 'angle_BDC', 'label': '∠BDC 的度數', 'mode': 'number'}],
                diagram=svg)


# ---------------------------------------------------------------- 22_b03
def g_b03(r):
    t = r.randint(20, 70)
    tb = _t0(r)
    dl = r.randint(25, 155)
    pos = {'B': tb, 'D': tb + 180, 'A': tb + 180 - 2 * t, 'C': tb + 180 + dl}
    svg, c = cd(pos, [('B', 'D'), ('A', 'B'), ('O', 'A'), ('A', 'C'), ('B', 'C')])
    stem = ("BD 為圓 O 的直徑,A、C 為圓上兩點且分別在直徑 BD 的兩側,OA 為半徑。已知 ∠ABO = %d°。"
            "求 ∠AOB 與 ∠ACB 的度數(整數)。" % t)
    return dict(stem=stem, mode='multi_field',
                answer={'angle_AOB': str(180 - 2 * t), 'angle_ACB': str(90 - t)},
                givens={'angle_ABO': t, 'BD_is_diameter': True, 'A_C_opposite_sides_of_BD': True, 'coordinates': c},
                steps=["OA = OB,∠OAB = ∠ABO = %d°,∠AOB = 180 − 2×%d = %d°" % (t, t, 180 - 2 * t),
                       "C 在優弧 AB 上,∠ACB = ∠AOB/2 = %d°" % (90 - t)],
                fields=[{'key': 'angle_AOB', 'label': '∠AOB 的度數', 'mode': 'number'},
                        {'key': 'angle_ACB', 'label': '∠ACB 的度數', 'mode': 'number'}],
                diagram=svg)


# ---------------------------------------------------------------- 22_b04
def g_b04(r):
    while True:
        a, b, c = [10 * r.randint(3, 15) for _ in range(3)]
        d = 360 - a - b - c
        if 30 <= d <= 150 and d != b:
            break
    A, B = (b + c) // 2, (c + d) // 2
    t0 = _t0(r)
    pos = {'A': t0, 'B': t0 + a, 'C': t0 + a + b, 'D': t0 + a + b + c}
    svg, co_ = cd(pos, [('A', 'B'), ('B', 'C'), ('C', 'D'), ('D', 'A'), ('O', 'C'), ('O', 'D')])
    stem = ("圓內接四邊形 ABCD,A、B、C、D 依序在圓 O 上。已知 ∠DAB = %d°,∠ABC = %d°,圓心角 ∠COD = %d°(對應劣弧 CD)。"
            "求:弧 CDA(經過 D,從 C 到 A 的弧)的度數;(弧 AD 的度數)−(弧 BC 的度數)(可為負;AD、BC 皆為不含其他頂點的弧);"
            "弧 AB(不含 C、D)的度數。" % (A, B, c))
    return dict(stem=stem, mode='multi_field',
                answer={'arc_CDA': str(2 * B), 'diff_AD_minus_BC': str(d - b), 'arc_AB': str(a)},
                givens={'angle_DAB': A, 'angle_ABC': B, 'angle_COD': c, 'order': 'A,B,C,D', 'coordinates': co_},
                steps=["弧 CDA = 2∠ABC = %d°;弧 BCD = 2∠DAB = %d°" % (2 * B, 2 * A),
                       "弧 AD − 弧 BC = (弧CDA − 弧CD) − (弧BCD − 弧CD) = %d − %d = %d" % (2 * B, 2 * A, d - b),
                       "弧 BC = %d − %d = %d°,弧 AB = 360 − %d − %d = %d°" % (2 * A, c, b, 2 * B, b, a)],
                fields=[{'key': 'arc_CDA', 'label': '弧 CDA 的度數', 'mode': 'number'},
                        {'key': 'diff_AD_minus_BC', 'label': '弧 AD − 弧 BC 的度數(可為負)', 'mode': 'number'},
                        {'key': 'arc_AB', 'label': '弧 AB 的度數', 'mode': 'number'}],
                diagram=svg)


# ---------------------------------------------------------------- 22_b05
def g_b05(r):
    while True:
        p = 10 * r.randint(2, 10)
        e = 10 * r.randint(2, 10)
        q = 10 * r.randint(2, 8)
        rr = 360 - p - e - 2 * q
        if rr >= 30 and p + e <= 170:
            break
    Aa = 90 + (p + e) // 2
    Ba = 90 - (p + e) // 2
    pos = {'A': Aa, 'B': Ba, 'E': Ba + e, 'D': Ba - q, 'C': Aa + q}
    svg, c = cd(pos, [('A', 'B'), ('C', 'D'), ('E', 'C'), ('E', 'A')], showO=False)
    k = (e + q) // 2
    stem = ("圓上有 A、B、C、D、E 五點,弦 AB ∥ 弦 CD,且 C、D 在 AB 的同一側(下方),E 在弧 AB(不含 C、D)上。"
            "已知弧 BE(不含 A)的度數為 %d°,∠ECD = %d°。求 ∠AEC 的度數(整數)。" % (e, k))
    return dict(stem=stem, mode='number', answer=str(q // 2),
                givens={'AB_parallel_CD': True, 'arc_BE': e, 'angle_ECD': k, 'coordinates': c},
                steps=["∠ECD 對弧 EBD,弧 EBD = 2×%d = %d°,故弧 BD = %d − %d = %d°" % (k, 2 * k, 2 * k, e, q),
                       "AB ∥ CD,所夾的弧相等:弧 AC = 弧 BD = %d°" % q,
                       "∠AEC 對弧 AC,所以 ∠AEC = %d°" % (q // 2)],
                diagram=svg)


# ---------------------------------------------------------------- 22_b06
def g_b06(r):
    while True:
        m, n = r.choice([(1, 1), (1, 1), (2, 1), (1, 2), (3, 2), (2, 3), (3, 1), (1, 3), (4, 3), (3, 4)])
        g = r.randint(8, 30)
        x = 2 * g
        y = Fraction(x * n, m)
        if y.denominator == 1 and 10 <= y <= 170 - 2 * x:
            y = int(y)
            break
    pos = {'A': 180, 'B': 0, 'C': 180 - x, 'D': x, 'E': 180 - x - y}
    svg, c = cd(pos, [('A', 'B'), ('C', 'D'), ('O', 'C'), ('O', 'E'), ('B', 'C'), ('D', 'E')])
    par = (x == y)
    stem = ("AB 為圓 O 的水平直徑(A 在左、B 在右),弦 CD ∥ AB 且在 AB 上方(C 在左、D 在右),E 在弧 CD(不含 A、B)上。"
            "已知劣弧 AC:劣弧 CE = %d:%d,∠BCD = %d°。求 ∠COE 的度數(整數),並判斷 DE 是否平行 BC(yes_no 欄位以 A 或 B 作答)。" % (m, n, g))
    return dict(stem=stem, mode='multi_field',
                answer={'angle_COE': str(y), 'DE_parallel_BC': 'A' if par else 'B'},
                givens={'ratio_arcAC_arcCE': '%d:%d' % (m, n), 'angle_BCD': g, 'AB_diameter': True,
                        'CD_parallel_AB': True, 'coordinates': c},
                steps=["弧 BD = 2∠BCD = %d°,CD ∥ AB 故弧 AC = 弧 BD = %d°" % (x, x),
                       "弧 CE = %d×%d/%d = %d°,所以 ∠COE = %d°" % (x, n, m, y, y),
                       "DE ∥ BC 需 弧 BD = 弧 CE;此處 %d° %s %d°,故%s" % (x, '=' if par else '≠', y, '平行' if par else '不平行')],
                fields=[{'key': 'angle_COE', 'label': '∠COE 的度數(整數)', 'mode': 'number'},
                        {'key': 'DE_parallel_BC', 'label': 'DE 是否平行 BC?(A:是 B:否)', 'mode': 'yes_no'}],
                diagram=svg)


# ---------------------------------------------------------------- 22_b07
def g_b07(r):
    order = r.choice([1, 2])
    if order == 1:
        g = 5 * r.randint(10, 16)
        s = 180 - 2 * g
        pos = {'A': 180, 'B': 0, 'D': 180 - s, 'C': s}
        arc_cd = 4 * g - 180
        od = "A、D、C、B"
    else:
        g = 5 * r.randint(2, 8)
        t = 2 * g
        pos = {'A': 180, 'B': 0, 'C': 180 - t, 'D': t}
        arc_cd = 180 - 4 * g
        od = "A、C、D、B"
    svg, c = cd(pos, [('A', 'B'), ('A', 'D'), ('B', 'C'), ('B', 'D')], semi=True)
    stem = ("AB 為半圓的直徑,C、D 在半圓弧上,依 %s 的順序排列,且弦 AD = 弦 BC。已知 ∠BAD = %d°。"
            "求 ∠ABD 與弧 CD(半圓弧上不含 A、B 的弧)的度數(整數)。" % (od, g))
    return dict(stem=stem, mode='multi_field',
                answer={'angle_ABD': str(90 - g), 'arc_CD': str(arc_cd)},
                givens={'AB_diameter': True, 'AD_equals_BC': True, 'order_on_arc': od, 'angle_BAD': g, 'coordinates': c},
                steps=["AB 為直徑,∠ADB = 90°,所以 ∠ABD = 90 − %d = %d°" % (g, 90 - g),
                       "弦 AD = 弦 BC,對應的劣弧相等;由 ∠BAD = %d° 得弧 BD = %d°,配合半圓 180° 求得弧 CD = %d°" % (g, 2 * g, arc_cd)],
                fields=[{'key': 'angle_ABD', 'label': '∠ABD 的度數', 'mode': 'number'},
                        {'key': 'arc_CD', 'label': '弧 CD 的度數', 'mode': 'number'}],
                diagram=svg)


# ---------------------------------------------------------------- 22_b08
def g_b08(r):
    while True:
        a, b, c = [10 * r.randint(3, 15) for _ in range(3)]
        d = 360 - a - b - c
        if not (30 <= d <= 150 and a - c >= 40):
            continue
        t0 = _t0(r)
        A, B, C, D = [pol(1.0, t0 + v) for v in (0, a, a + b, a + b + c)]
        d1 = (D[0] - A[0], D[1] - A[1])
        d2 = (C[0] - B[0], C[1] - B[1])
        rx, ry = B[0] - A[0], B[1] - A[1]
        det = -d1[0] * d2[1] + d2[0] * d1[1]
        if abs(det) < 1e-6:
            continue
        u = (-rx * d2[1] + d2[0] * ry) / det
        v = (d1[0] * ry - d1[1] * rx) / det
        P = (A[0] + u * d1[0], A[1] + u * d1[1])
        if u > 1.05 and v > 1.05 and math.hypot(P[0], P[1]) <= 5:
            break
    pp = (a - c) // 2
    q = 180 - (a + b) // 2
    ans = (b + c) // 2
    pos = {'A': t0, 'B': t0 + a, 'C': t0 + a + b, 'D': t0 + a + b + c}
    svg, co_ = cd(pos, [('A', 'P'), ('B', 'P'), ('A', 'B'), ('C', 'D')], extra={'P': P}, showO=False)
    stem = ("圓內接四邊形 ABCD(A、B、C、D 依序在圓上),AD 延長過 D、BC 延長過 C,兩延長線交於圓外一點 P。"
            "在 △PCD 中,∠P = %d°,∠PDC = %d°。求 ∠BAD 的度數(整數)。" % (pp, q))
    return dict(stem=stem, mode='number', answer=str(ans),
                givens={'angle_P': pp, 'angle_PDC': q, 'cyclic_order': 'A,B,C,D', 'coordinates': co_},
                steps=["△PCD 內角和:∠PCD = 180 − %d − %d = %d°" % (pp, q, 180 - pp - q),
                       "∠BCD = 180 − ∠PCD = %d°" % (pp + q),
                       "圓內接四邊形對角互補:∠BAD = 180 − %d = %d°" % (pp + q, ans)],
                diagram=svg)


# ---------------------------------------------------------------- 22_m01
def g_m01(r):
    while True:
        u = 10 * r.randint(2, 10)
        tot = 360 - 3 * u
        a = 10 * r.randint(3, 15)
        c = tot - a
        if 30 <= c <= 150 and 30 <= a <= 150:
            break
    t0 = _t0(r)
    pos = {'A': t0, 'B': t0 + a, 'C': t0 + a + u, 'D': t0 + a + u + c, 'E': t0 + a + 2 * u + c}
    segs = [('A', 'B'), ('B', 'C'), ('C', 'D'), ('D', 'E'), ('E', 'A'), ('C', 'E'), ('B', 'E')]
    svg, co_ = cd(pos, segs, showO=False)
    al, ga, be = a // 2, c // 2, u // 2
    stem = ("圓上有 A、B、C、D、E 五點依序排列,弦 AB ∥ 弦 CE,弦 BE ∥ 弦 CD。已知 ∠AEB = %d°,∠CED = %d°。求 ∠BEC 的度數(整數)。" % (al, ga))
    return dict(stem=stem, mode='number', answer=str(be),
                givens={'order': 'A,B,C,D,E', 'AB_parallel_CE': True, 'BE_parallel_CD': True,
                        'angle_AEB': al, 'angle_CED': ga, 'coordinates': co_},
                steps=["AB ∥ CE 得 弧 BC = 弧 EA;BE ∥ CD 得 弧 BC = 弧 DE,設其為 x",
                       "∠AEB + ∠BEC + ∠CED = ∠AED = 180° − x(x 為弧 DE 度數的... 即 ∠AED 對弧 ABCD = 360 − 2x)",
                       "令 ∠BEC = β,則 x = 2β,%d + β + %d = 180 − 2β,β = %d°" % (al, ga, be)],
                diagram=svg)


# ---------------------------------------------------------------- 22_m02
def g_m02(r):
    k = 5 * r.randint(2, 16)
    pos = {'A': 180, 'B': 0, 'C': k, 'D': 2 * k}
    svg, c = cd(pos, [('A', 'B'), ('A', 'D'), ('O', 'C'), ('C', 'D')], semi=True)
    stem = ("AB 為半圓的直徑,O 為圓心,C、D 在半圓弧上且 C 在弧 BD 上,弦 AD ∥ 半徑 OC。已知弧 CD 的度數為 %d°。求弧 AD 的度數(整數)。" % k)
    return dict(stem=stem, mode='number', answer=str(180 - 2 * k),
                givens={'AB_diameter': True, 'AD_parallel_OC': True, 'arc_CD': k, 'coordinates': c},
                steps=["AD ∥ OC,∠OCD... 利用平行得 ∠ADC 與 ∠DCO 的關係,可得弧 BC = 弧 CD = %d°" % k,
                       "弧 AD = 180 − 弧 BC − 弧 CD = 180 − %d − %d = %d°" % (k, k, 180 - 2 * k)],
                diagram=svg)


# ---------------------------------------------------------------- ch2_c06
def g_c06(r):
    v = r.choice([0, 1, 2, 3])
    t0 = _t0(r)
    if v in (0, 1):
        x = r.randint(10, 80)
        mm = 2 * x
        claim = 2 * x if v == 0 else r.choice([q for q in (x, 180 - x, 2 * x + 10, 2 * x - 10, x + 90) if q != 2 * x and 0 < q < 360])
        stem = "圓 O 上有 A、B、C 三點,C 在優弧 AB 上,已知圓周角 ∠ACB = %d°。則劣弧 AB 所對的圓心角 ∠AOB = %d°。此敘述是否正確?" % (x, claim)
        truth = (claim == 2 * x)
        steps = ["同弧所對圓心角為圓周角的 2 倍,∠AOB = 2×%d = %d°" % (x, 2 * x)]
        giv = {'angle_ACB': x, 'C_on_major_arc': True, 'claimed_AOB': claim}
        cpos = t0 + mm + (360 - mm) // 2
    elif v == 2:
        mm = 10 * r.randint(6, 14)
        stem = "圓 O 上有 A、B、C 三點,C 在優弧 AB 上。劣弧 AB 所對的圓心角 ∠AOB 恆等於圓周角 ∠ACB 的 2 倍。此敘述是否正確?"
        truth = True
        steps = ["C 在優弧 AB 上時,∠ACB 與 ∠AOB 對同一劣弧 AB,∠AOB = 2∠ACB"]
        giv = {'C_on_major_arc': True}
        cpos = t0 + mm + (360 - mm) // 2
    else:
        mm = 10 * r.randint(6, 14)
        stem = "圓 O 上有 A、B、C 三點,C 在劣弧 AB 上。劣弧 AB 所對的圓心角 ∠AOB 恆等於 2∠ACB。此敘述是否正確?"
        truth = False
        steps = ["C 在劣弧 AB 上時,∠ACB 對優弧 AB,∠ACB = (360 − ∠AOB)/2,不是 ∠AOB/2,故敘述錯誤"]
        giv = {'C_on_minor_arc': True}
        cpos = t0 + mm // 2
    svg, c = cd({'A': t0, 'B': t0 + mm, 'C': cpos}, [('O', 'A'), ('O', 'B'), ('C', 'A'), ('C', 'B')])
    giv['coordinates'] = c
    giv['minor_arc_AB'] = mm
    return _yn(stem, truth, giv, steps, svg)


# ---------------------------------------------------------------- ch2_c07
def g_c07(r):
    v = r.choice([0, 1, 2, 3])
    t0 = _t0(r)
    extra = None
    if v in (0, 1):
        pos = {'A': t0, 'B': t0 + 180, 'C': t0 + r.randint(40, 140)}
        segs = [('A', 'B'), ('A', 'C'), ('B', 'C')]
        if v == 0:
            stem = "AB 為圓 O 的直徑,C 為圓上異於 A、B 的任一點。則 ∠ACB = 90°。此敘述是否正確?"
            steps = ["直徑所對的圓周角為直角"]
        else:
            stem = "A、B、C 為圓 O 上三點,且 ∠ACB = 90°。則 AB 必為圓 O 的直徑。此敘述是否正確?"
            steps = ["∠ACB = 90° 對弧 AB 為 180°,所以 AB 是直徑"]
        truth = True
    elif v == 2:
        m = 10 * r.randint(10, 16)
        pos = {'A': t0, 'B': t0 + m, 'C': t0 + m + (360 - m) // 2}
        segs = [('O', 'A'), ('O', 'B'), ('C', 'A'), ('C', 'B'), ('A', 'B')]
        stem = "圓 O 中,弦 AB 所對的圓心角 ∠AOB = %d°,C 在優弧 AB 上。則 ∠ACB = 90°。此敘述是否正確?" % m
        truth = False
        steps = ["∠ACB = %d/2 = %d°,不是 90°" % (m, m // 2)]
    else:
        pos = {'A': t0, 'B': t0 + 180}
        extra = {'C': pol(0.55, t0 + r.randint(40, 140))}
        segs = [('A', 'B'), ('A', 'C'), ('B', 'C')]
        stem = "AB 為圓 O 的直徑,C 為圓內部一點(不在 AB 上)。則 ∠ACB = 90°。此敘述是否正確?"
        truth = False
        steps = ["C 在以 AB 為直徑的圓內部時,∠ACB > 90°,敘述錯誤"]
    svg, c = cd(pos, segs, extra=extra)
    return _yn(stem, truth, {'case': v, 'coordinates': c}, steps, svg)


# ---------------------------------------------------------------- ch2_c08
def g_c08(r):
    v = r.choice([0, 1, 2, 3, 4])
    if v == 4:
        pts = {'A': (0.0, 0.0), 'B': (4.0, 0.0), 'C': (5.2, 2.0), 'D': (1.2, 2.0)}
        f = Fig(list(pts.values()))
        f.poly([pts[k] for k in 'ABCD'])
        ctr = (2.6, 1.0)
        for k, p in pts.items():
            f.dot(p)
            f.lab(p, k, ref=ctr)
        stem = "平行四邊形 ABCD(∠A 不是直角)的對角 ∠A 與 ∠C 互補。此敘述是否正確?"
        return _yn(stem, False, {'coordinates': {k: list(p) for k, p in pts.items()}},
                   ["平行四邊形對角相等,∠A = ∠C ≠ 90° 時不互補"], f.svg())
    while True:
        a, b, c, d = [10 * r.randint(4, 14) for _ in range(3)] + [0]
        d = 360 - a - b - c
        if 40 <= d <= 140 and a != c and b + c != 180 and a + d != 180:
            break
    t0 = _t0(r)
    pos = {'A': t0, 'B': t0 + a, 'C': t0 + a + b, 'D': t0 + a + b + c}
    svg, co_ = cd(pos, [('A', 'B'), ('B', 'C'), ('C', 'D'), ('D', 'A')], showO=False)
    Aa, Bb = (b + c) // 2, (c + d) // 2
    giv = {'cyclic_order': 'A,B,C,D', 'coordinates': co_}
    if v == 0:
        stem = "四邊形 ABCD 內接於圓,則 ∠A + ∠C = 180°。此敘述是否正確?"
        truth, steps = True, ["圓內接四邊形對角互補"]
    elif v in (1, 2):
        claim = 180 - Bb if v == 1 else 180 - Bb + r.choice([-10, 10])
        stem = "四邊形 ABCD 內接於圓,∠B = %d°。則 ∠D = %d°。此敘述是否正確?" % (Bb, claim)
        truth = (claim == 180 - Bb)
        steps = ["對角互補,∠D = 180 − %d = %d°" % (Bb, 180 - Bb)]
        giv['angle_B'] = Bb
    else:
        stem = "四邊形 ABCD 內接於圓,則相鄰兩角 ∠A 與 ∠B 恆互補。此敘述是否正確?"
        truth, steps = False, ["互補的是對角;相鄰角僅在 AD ∥ BC 時才互補,並非恆成立"]
    return _yn(stem, truth, giv, steps, svg)


# ---------------------------------------------------------------- ch2_c10
def g_c10(r):
    r1, r2 = r.sample([2, 3, 4, 5, 6], 2)
    th = 10 * r.randint(4, 12)
    prop = r.choice(['度數', '長度'])
    claim = r.choice(['相等', '不相等'])
    truth = (prop == '度數') == (claim == '相等')
    c1, c2 = (0.0, 0.0), (float(r1 + r2 + 1), 0.0)
    f = Fig([(-r1, -r1), (r1, r1), (c2[0] - r2, -r2), (c2[0] + r2, r2)])
    f.circ(c1, r1)
    f.circ(c2, r2)
    P = {'A': pol(r1, 90 + th / 2, c1), 'B': pol(r1, 90 - th / 2, c1),
         'C': pol(r2, 90 + th / 2, c2), 'D': pol(r2, 90 - th / 2, c2)}
    f.line(c1, P['A'])
    f.line(c1, P['B'])
    f.line(c2, P['C'])
    f.line(c2, P['D'])
    for k in 'AB':
        f.dot(P[k])
        f.lab(P[k], k, ref=c1)
    for k in 'CD':
        f.dot(P[k])
        f.lab(P[k], k, ref=c2)
    f.dot(c1)
    f.lab(c1, 'O')
    f.dot(c2)
    f.lab(c2, 'P')
    stem = ("圓 O 的半徑為 %d,圓 P 的半徑為 %d。A、B 在圓 O 上,C、D 在圓 P 上,且 ∠AOB = ∠CPD = %d°。"
            "則劣弧 AB 與劣弧 CD 的%s%s。此敘述是否正確?" % (r1, r2, th, prop, claim))
    return _yn(stem, truth,
               {'radius_O': r1, 'radius_P': r2, 'central_angle': th, 'property': prop, 'claim': claim,
                'coordinates': {'O': [0, 0], 'P': co(c2), 'A': co(P['A']), 'B': co(P['B']), 'C': co(P['C']), 'D': co(P['D'])}},
               ["同圓心角所對弧的度數都等於圓心角 %d°,所以度數相等" % th,
                "弧長 = 2×pi×半徑×%d/360,半徑不同所以弧長不相等" % th], f.svg())


# ---------------------------------------------------------------- ch2_u05
def g_u05(r):
    case = r.choice([1, 2])
    m = r.choice([50, 60, 70, 80, 90, 100, 110, 130, 140])
    t0 = _t0(r)
    maj = 360 - m
    j = lambda: r.randint(-6, 6)
    if case == 1:
        pos = {'M': t0, 'N': t0 + m, 'P': t0 + m + int(maj * 0.2) + j(), 'Q': t0 + m + int(maj * 0.5) + j(),
               'R': t0 + m + int(maj * 0.8) + j()}
        where = "P、Q、R 三點都在優弧 MN 上"
        correct = "∠MPN = ∠MQN = ∠MRN"
        wrong = ["∠MPN > ∠MQN > ∠MRN", "∠MRN = 180° − ∠MPN", "∠MPN + ∠MQN = 180°"]
        steps = ["三角都對劣弧 MN(%d°),圓周角皆為 %s°,三者相等" % (m, _fs(Fraction(m, 2)))]
    else:
        pos = {'M': t0, 'N': t0 + m, 'P': t0 + m + int(maj * 0.33) + j(), 'Q': t0 + m + int(maj * 0.7) + j(),
               'R': t0 + m // 2 + j()}
        where = "P、Q 在優弧 MN 上,R 在劣弧 MN 上"
        correct = "∠MPN = ∠MQN,且 ∠MRN = 180° − ∠MPN"
        wrong = ["∠MPN = ∠MQN = ∠MRN", "∠MPN > ∠MQN", "∠MQN = ∠MRN"]
        steps = ["P、Q 在優弧上,∠MPN = ∠MQN = %s°" % _fs(Fraction(m, 2)),
                 "R 在劣弧上,∠MRN = 180° − %s° = %s°,與前兩者不相等" % (_fs(Fraction(m, 2)), _fs(180 - Fraction(m, 2)))]
    texts = [correct] + wrong
    r.shuffle(texts)
    letters = 'ABCD'
    choices = [{'label': letters[i], 'text': texts[i]} for i in range(4)]
    ans = letters[texts.index(correct)]
    svg, c = cd(pos, [('P', 'M'), ('P', 'N'), ('Q', 'M'), ('Q', 'N'), ('R', 'M'), ('R', 'N')], showO=False)
    stem = "M、N 為圓上兩點,劣弧 MN 的度數為 %d°,%s,並連接 PM、PN、QM、QN、RM、RN。下列哪一個敘述正確?" % (m, where)
    return dict(stem=stem, mode='single_choice', answer=ans,
                givens={'minor_arc_MN': m, 'placement': where, 'coordinates': c}, steps=steps,
                choices=choices, diagram=svg)


# ---------------------------------------------------------------- ch2_k04
def g_k04(r):
    p = 2 * r.randint(10, 35)
    phi = 90 - p
    P = (1.0 / math.sin(math.radians(p)), 0.0)
    pos = {'A': phi, 'B': 0, 'C': 180, 'D': 180 - phi}
    svg, c = cd(pos, [('C', 'P'), ('P', 'A'), ('O', 'A'), ('A', 'D'), ('C', 'D'), ('A', 'B')], extra={'P': P})
    stem = ("PA 與圓 O 相切於 A 點,直徑 BC 所在的直線通過圓外一點 P,且 B 在 O、P 之間。弦 AD ∥ BC,D 與 A 在 BC 的同側。"
            "已知 ∠P = %d°,求圓內接四邊形 ABCD 的 ∠ADC 的度數(整數)。" % p)
    return dict(stem=stem, mode='number', answer=str(135 - p // 2),
                givens={'angle_P': p, 'PA_tangent_at_A': True, 'BC_diameter': True, 'AD_parallel_BC': True,
                        'radius': 1, 'coordinates': c},
                steps=["OA ⊥ PA,∠AOP = 90 − %d = %d°,即弧 AB = %d°" % (p, phi, phi),
                       "AD ∥ BC,弧 CD = 弧 AB = %d°,弧 AC(經 B)= %d°" % (phi, 180 + phi),
                       "∠ADC = %d°/2 = %d°" % (180 + phi, 135 - p // 2)],
                diagram=svg)


# ---------------------------------------------------------------- ch2_k07
def g_k07(r):
    R = r.choice([10, 12, 16, 18, 20, 24, 30, 40])
    T = r.choice([12, 24, 36, 48, 60])
    th = r.choice([60, 90, 120, 180])
    t = T * th // 360
    h = Fraction(R) * {60: Fraction(1, 2), 90: Fraction(1), 120: Fraction(3, 2), 180: Fraction(2)}[th]
    Rf = float(R)
    xP = Rf * math.sin(math.radians(th))
    pos = {'A': -90, 'P': -90 + th}
    extra = {'G1': (-1.3 * Rf, -Rf), 'G2': (1.3 * Rf, -Rf)}
    segs = [('O', 'A'), ('O', 'P'), ('G1', 'G2')]
    dashed = [('G1', 'G2')]
    if th != 180:
        extra['H'] = (xP, -Rf)
        segs.append(('P', 'H'))
        dashed.append(('P', 'H'))
    svg, c = cd(pos, segs, R=Rf, extra=extra, dashed=dashed, nolab=('G1', 'G2'))
    stem = ("某摩天輪半徑為 %d 公尺,以逆時針方向等速轉動,每 %d 分鐘轉一圈。小明在最低點 A 上車,%d 分鐘後到達位置 P。"
            "此時小明比最低點 A 高多少公尺?(整數作答)" % (R, T, t))
    return dict(stem=stem, mode='number', answer=_fs(h),
                givens={'radius_m': R, 'period_min': T, 'elapsed_min': t, 'rotation_deg': th,
                        'start': 'lowest point A', 'direction': 'counterclockwise', 'coordinates': c},
                steps=["轉過角度 = 360°×%d/%d = %d°" % (t, T, th),
                       "高度增加 = R − R·cos(%d°) = %d×(1 − (%s)) = %s 公尺" % (
                           th, R, _fs({60: Fraction(1, 2), 90: 0, 120: Fraction(-1, 2), 180: -1}[th]), _fs(h))],
                diagram=svg)


G = {'22_b01': g_b01, '22_b02': g_b02, '22_b03': g_b03, '22_b04': g_b04, '22_b05': g_b05,
     '22_b06': g_b06, '22_b07': g_b07, '22_b08': g_b08, '22_m01': g_m01, '22_m02': g_m02,
     'ch2_c06': g_c06, 'ch2_c07': g_c07, 'ch2_c08': g_c08, 'ch2_c10': g_c10, 'ch2_u05': g_u05,
     'ch2_k04': g_k04, 'ch2_k07': g_k07}


def generate(kind, seed):
    fn = G.get(kind)
    if fn is None:
        raise ValueError("unknown kind: %s" % kind)
    r = random.Random("%s|%s" % (kind, seed))
    d = fn(r)
    return {'kind': kind, 'seed': seed, 'stem': d['stem'], 'answer_mode': d['mode'],
            'answer': d['answer'], 'givens': d['givens'], 'reference_steps': d['steps'],
            'fields': d.get('fields'), 'choices': d.get('choices'),
            'diagram': d.get('diagram'), 'table_data': None}