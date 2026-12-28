import random
import math
import re
from fractions import Fraction
from itertools import combinations
from collections import OrderedDict


class Retry(Exception):
    pass


SUPD = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")
YN = [{'label': 'A', 'text': '正確'}, {'label': 'B', 'text': '錯誤'}]


def powstr(b, e):
    return str(b) + str(e).translate(SUPD) if e > 1 else str(b)


def simp(n):
    a, b, f = 1, n, 2
    while f * f <= b:
        while b % (f * f) == 0:
            b //= f * f
            a *= f
        f += 1
    return a, b


def sq_str(n):
    a, b = simp(n)
    if b == 1:
        return str(a)
    return ("" if a == 1 else str(a)) + "√" + str(b)


def is_sq(n):
    r = math.isqrt(n)
    return r * r == n


def gt_sum(p, q, r):
    # sqrt(p)+sqrt(q) > sqrt(r), exact
    D = r - p - q
    if D < 0:
        return True
    return 4 * p * q > D * D


def tri_ok_sq(ns):
    p, q, r = ns
    return gt_sum(p, q, r) and gt_sum(p, r, q) and gt_sum(q, r, p)


def dec(t):
    return "%d.%d" % (t // 10, t % 10)


def fstr(fr):
    fr = Fraction(fr)
    return str(fr.numerator) if fr.denominator == 1 else "%d/%d" % (fr.numerator, fr.denominator)


def cmpw(x, y):
    return "大於" if x > y else ("等於" if x == y else "小於")


def mk_choices(rng, correct, wrongs):
    opts = [correct] + list(wrongs)
    rng.shuffle(opts)
    ch = [{'label': 'ABCD'[i], 'text': t} for i, t in enumerate(opts)]
    return ch, 'ABCD'[opts.index(correct)]


def fixed_choices(texts, idx):
    return [{'label': 'ABCD'[i], 'text': t} for i, t in enumerate(texts)], 'ABCD'[idx]


def pack(kind, seed, stem, mode, answer, givens, steps, fields=None, choices=None, diagram=None):
    return OrderedDict([
        ('kind', kind), ('seed', seed), ('stem', stem), ('answer_mode', mode),
        ('answer', answer), ('givens', givens), ('reference_steps', steps),
        ('fields', fields), ('choices', choices), ('diagram', diagram), ('table_data', None)])


# ---------------------------------------------------------------- SVG helpers
def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def tw(t):
    return sum(28 if ord(ch) > 0x2E7F else 17 for ch in t) + 4


class Svg:
    def __init__(self, w=800, h=600):
        self.w, self.h = w, h
        self.el = ['<rect x="0" y="0" width="%d" height="%d" fill="#ffffff"/>' % (w, h)]
        self.boxes = []

    def line(self, p, q, sw=3, col="#222222", dash=None):
        d = ' stroke-dasharray="%s"' % dash if dash else ''
        self.el.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%s"%s/>'
                       % (p[0], p[1], q[0], q[1], col, sw, d))

    def poly(self, pts, col="#222222"):
        s = " ".join("%.1f,%.1f" % (x, y) for x, y in pts)
        self.el.append('<polygon points="%s" fill="none" stroke="%s" stroke-width="3" stroke-linejoin="round"/>' % (s, col))

    def dot(self, p, r=5):
        self.el.append('<circle cx="%.1f" cy="%.1f" r="%d" fill="#222222"/>' % (p[0], p[1], r))

    def text(self, x, y, t):
        w = tw(t)
        self.boxes.append((x - w / 2.0, y - 17, x + w / 2.0, y + 17))
        self.el.append('<text x="%.1f" y="%.1f" font-size="28" text-anchor="middle" font-family="sans-serif" fill="#000000">%s</text>'
                       % (x, y + 10, esc(t)))

    def render(self, note=True):
        if note:
            self.text(self.w / 2.0, 565, "圖形為示意，未必依實際比例")
        bs = self.boxes
        for i, b in enumerate(bs):
            if b[0] < 2 or b[1] < 2 or b[2] > self.w - 2 or b[3] > self.h - 2:
                raise Retry()
            for c in bs[:i]:
                if b[0] < c[2] + 4 and c[0] < b[2] + 4 and b[1] < c[3] + 2 and c[1] < b[3] + 2:
                    raise Retry()
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">%s</svg>'
                % (self.w, self.h, self.w, self.h, "".join(self.el)))


def fit(pts, x0=120, y0=80, x1=680, y1=480):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    sx = (x1 - x0) / (max(xs) - min(xs)) if max(xs) > min(xs) else 1e9
    sy = (y1 - y0) / (max(ys) - min(ys)) if max(ys) > min(ys) else 1e9
    s = min(sx, sy)
    cxm = (max(xs) + min(xs)) / 2.0
    cym = (max(ys) + min(ys)) / 2.0
    return [((x0 + x1) / 2.0 + (x - cxm) * s, (y0 + y1) / 2.0 - (y - cym) * s) for x, y in pts]


def tri_pts(a, b, c):
    # returns math coords A,B,C with BC=a, CA=b, AB=c
    ax = (c * c + a * a - b * b) / (2.0 * a)
    h2 = c * c - ax * ax
    if h2 <= 0:
        raise Retry()
    h = math.sqrt(h2)
    if h < 0.22 * max(a, b, c):
        raise Retry()
    return (ax, h), (0.0, 0.0), (a, 0.0)


def centroid(pts):
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


def vlabel(sv, p, center, t, extra=20):
    vx, vy = p[0] - center[0], p[1] - center[1]
    L = math.hypot(vx, vy) or 1.0
    ux, uy = vx / L, vy / L
    d = extra + abs(ux) * tw(t) / 2.0 + abs(uy) * 17
    sv.text(p[0] + ux * d, p[1] + uy * d, t)


def elabel(sv, p, q, center, t, extra=14):
    mx, my = (p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    if (mx - center[0]) * nx + (my - center[1]) * ny < 0:
        nx, ny = -nx, -ny
    d = extra + abs(nx) * tw(t) / 2.0 + abs(ny) * 17
    sv.text(mx + nx * d, my + ny * d, t)


def free_dir(p, others):
    angs = [math.atan2(q[1] - p[1], q[0] - p[0]) for q in others]
    best, bs = 0.0, -1.0
    for k in range(72):
        t = 2 * math.pi * k / 72
        m = min(abs((t - a + math.pi) % (2 * math.pi) - math.pi) for a in angs)
        if m > bs:
            bs, best = m, t
    return best


def flabel(sv, p, others, t, extra=18):
    a = free_dir(p, others)
    ux, uy = math.cos(a), math.sin(a)
    d = extra + abs(ux) * tw(t) / 2.0 + abs(uy) * 17
    sv.text(p[0] + ux * d, p[1] + uy * d, t)


def alabel(sv, V, P, Q, t, d=105):
    u1 = (P[0] - V[0], P[1] - V[1])
    u2 = (Q[0] - V[0], Q[1] - V[1])
    l1, l2 = math.hypot(*u1), math.hypot(*u2)
    bx = u1[0] / l1 + u2[0] / l2
    by = u1[1] / l1 + u2[1] / l2
    L = math.hypot(bx, by) or 1.0
    sv.text(V[0] + bx / L * d, V[1] + by / L * d, t)


def tick(sv, p, q, n):
    mx, my = (p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy) or 1.0
    ux, uy = dx / L, dy / L
    vx, vy = -uy, ux
    for k in range(n):
        o = (k - (n - 1) / 2.0) * 12
        cx, cy = mx + ux * o, my + uy * o
        sv.line((cx - vx * 10, cy - vy * 10), (cx + vx * 10, cy + vy * 10), sw=3)


def draw_poly(sv, pts, names, sides=None):
    c = centroid(pts)
    sv.poly(pts)
    for p, nm in zip(pts, names):
        vlabel(sv, p, c, nm)
    if sides:
        n = len(pts)
        for i, t in enumerate(sides):
            if t:
                elabel(sv, pts[i], pts[(i + 1) % n], c, t)


# ---------------------------------------------------------------- generators
def g_b01a(rng, kind, seed):
    case = rng.choice(['ok', 'eq', 'bad'])
    a, b = rng.randint(2, 15), rng.randint(2, 15)
    if case == 'ok':
        c = rng.randint(abs(a - b) + 1, a + b - 1)
    elif case == 'eq':
        c = a + b
    else:
        c = a + b + rng.randint(1, 6)
    L = [a, b, c]
    rng.shuffle(L)
    s = sorted(L)
    truth = s[0] + s[1] > s[2]
    stem = "三條線段的長度分別為 %d、%d、%d 公分。敘述：「這三條線段可以圍成一個三角形。」是否正確？" % tuple(L)
    steps = ["由小到大排列：%d、%d、%d。" % tuple(s),
             "較短兩邊之和 %d＋%d＝%d，%s最長邊 %d。" % (s[0], s[1], s[0] + s[1], cmpw(s[0] + s[1], s[2]), s[2]),
             "三角形任兩邊之和必須嚴格大於第三邊，" + ("故可以圍成三角形，敘述正確。" if truth else "故不能圍成三角形，敘述錯誤。")]
    return pack(kind, seed, stem, 'yes_no', 'A' if truth else 'B',
                {"lengths": L, "unit": "公分"}, steps, choices=[dict(x) for x in YN])


def g_b01b(rng, kind, seed):
    want = rng.random() < 0.5
    use_eq = (not want) and rng.random() < 0.35
    for _ in range(600):
        if use_eq:
            n0 = rng.choice([2, 3, 5, 6, 7, 10])
            k1, k2 = rng.randint(1, 3), rng.randint(1, 3)
            ns = [k1 * k1 * n0, k2 * k2 * n0, (k1 + k2) ** 2 * n0]
        else:
            ns = [rng.randint(2, 80) for _ in range(3)]
        if len(set(ns)) < 3 and not use_eq:
            continue
        if all(is_sq(n) for n in ns):
            continue
        if tri_ok_sq(ns) == want:
            break
    else:
        raise Retry()
    truth = tri_ok_sq(ns)
    L = ns[:]
    rng.shuffle(L)
    p, q, r = sorted(ns)
    D = r - p - q
    steps = ["最長邊為 %s，較短兩邊為 %s、%s。" % (sq_str(r), sq_str(p), sq_str(q)),
             "兩短邊和的平方＝%d＋%d＋2√%d＝%d＋2√%d，需與 %d 比較，即比較 2√%d 與 %d。" % (p, q, p * q, p + q, p * q, r, p * q, D)]
    if D < 0:
        steps.append("右邊為負數，左邊為正數，所以兩短邊和的平方大於 %d，成立。" % r)
    else:
        steps.append("兩邊皆非負，平方後比較 %d 與 %d：%s。" % (4 * p * q, D * D, cmpw(4 * p * q, D * D)))
    steps.append("兩短邊之和%s最長邊，" % ("大於" if truth else "不大於") + ("可以圍成三角形，敘述正確。" if truth else "不能圍成三角形，敘述錯誤。"))
    stem = "三條線段的長度分別為 %s、%s、%s 公分。敘述：「這三條線段可以圍成一個三角形。」是否正確？" % tuple(sq_str(n) for n in L)
    return pack(kind, seed, stem, 'yes_no', 'A' if truth else 'B',
                {"lengths": [sq_str(n) for n in L], "unit": "公分"}, steps, choices=[dict(x) for x in YN])


def g_b01c(rng, kind, seed):
    a, b = rng.randint(10, 70), rng.randint(10, 70)
    delta = rng.choice([-2, -1, 0, 0, 1, 2])
    c = a + b + delta
    L = [a, b, c]
    rng.shuffle(L)
    s = sorted(L)
    truth = s[0] + s[1] > s[2]
    stem = "三條線段的長度分別為 %s、%s、%s 公分。敘述：「這三條線段可以圍成一個三角形。」是否正確？" % tuple(dec(x) for x in L)
    steps = ["由小到大排列：%s、%s、%s。" % tuple(dec(x) for x in s),
             "較短兩邊之和 %s＋%s＝%s，%s最長邊 %s。" % (dec(s[0]), dec(s[1]), dec(s[0] + s[1]), cmpw(s[0] + s[1], s[2]), dec(s[2])),
             "和必須嚴格大於最長邊，" + ("故可以圍成三角形，敘述正確。" if truth else "故不能圍成三角形，敘述錯誤。")]
    return pack(kind, seed, stem, 'yes_no', 'A' if truth else 'B',
                {"lengths": [dec(x) for x in L], "unit": "公分"}, steps, choices=[dict(x) for x in YN])


def g_b02(rng, kind, seed):
    a, b = rng.randint(2, 20), rng.randint(2, 20)
    lo, hi = abs(a - b), a + b
    stem = "一個三角形的兩邊長分別為 %d 公分與 %d 公分，且第三邊長為整數（公分）。第三邊最長可能是多少公分？" % (a, b)
    steps = ["第三邊 x 須滿足 |%d－%d|＜x＜%d＋%d，即 %d＜x＜%d。" % (a, b, a, b, lo, hi),
             "x 為整數且嚴格小於 %d，最大值為 %d。" % (hi, hi - 1)]
    return pack(kind, seed, stem, 'number', str(hi - 1), {"sides": [a, b], "unit": "公分", "third_side_integer": True}, steps)


def g_b03(rng, kind, seed):
    ns = rng.sample(range(2, 70), 3)
    if all(is_sq(n) for n in ns) or not tri_ok_sq(ns):
        raise Retry()
    na, nb, nc = ns  # BC, CA, AB
    a, b, c = [math.sqrt(n) for n in ns]
    A, B, C = tri_pts(a, b, c)
    P = fit([A, B, C])
    sv = Svg()
    draw_poly(sv, P, ["A", "B", "C"], [sq_str(nc), sq_str(na), sq_str(nb)])
    svg = sv.render()
    idx = ns.index(max(ns))
    ans = "ABC"[idx]
    side = ["BC", "CA", "AB"][idx]
    stem = "△ABC 中，BC＝%s 公分，CA＝%s 公分，AB＝%s 公分。哪一個內角最大？" % (sq_str(na), sq_str(nb), sq_str(nc))
    steps = ["平方比較：BC²＝%d，CA²＝%d，AB²＝%d。" % (na, nb, nc),
             "最長邊為 %s（平方 %d 最大）。" % (side, max(ns)),
             "大邊對大角，∠%s 是最長邊 %s 的對角，故 ∠%s 最大。" % (ans, side, ans)]
    ch = [{'label': l, 'text': '∠' + l} for l in "ABC"]
    return pack(kind, seed, stem, 'single_choice', ans,
                {"BC": sq_str(na), "CA": sq_str(nb), "AB": sq_str(nc), "unit": "公分"}, steps, choices=ch, diagram=svg)


def g_b04(rng, kind, seed):
    c1, c2 = rng.randint(3, 11), rng.randint(3, 11)  # AB, DA
    up = rng.choice([1, -1])
    if up == 1:
        a1, a2 = c1 + rng.randint(1, 4), c2 + rng.randint(1, 4)
    else:
        a1, a2 = c1 - rng.randint(1, 3), c2 - rng.randint(1, 3)
        if a1 < 2 or a2 < 2:
            raise Retry()
    lo = max(abs(a1 - c1), abs(a2 - c2))
    hi = min(a1 + c1, a2 + c2)
    if hi - lo < 2:
        raise Retry()
    d = lo + (hi - lo) * rng.uniform(0.3, 0.7)
    Bx = (c1 * c1 + d * d - a1 * a1) / (2 * d)
    Dx = (c2 * c2 + d * d - a2 * a2) / (2 * d)
    By2, Dy2 = c1 * c1 - Bx * Bx, c2 * c2 - Dx * Dx
    if By2 <= 0 or Dy2 <= 0:
        raise Retry()
    By, Dy = math.sqrt(By2), math.sqrt(Dy2)
    if By < 0.18 * d or Dy < 0.18 * d:
        raise Retry()

    def ang(x, y, z):  # angle opposite side z, adjacent x,y
        return math.degrees(math.acos((x * x + y * y - z * z) / (2 * x * y)))
    angA = ang(c1, d, a1) + ang(c2, d, a2)
    angC = ang(a1, d, c1) + ang(a2, d, c2)
    if angA > 165 or angC > 165:
        raise Retry()
    P = fit([(0, 0), (Bx, By), (d, 0), (Dx, -Dy)])
    sv = Svg()
    draw_poly(sv, P, ["A", "B", "C", "D"], [str(c1), str(a1), str(a2), str(c2)])
    sv.line(P[0], P[2], sw=2, col="#555555", dash="8,6")
    svg = sv.render()
    sym = ">" if up == 1 else "<"
    ch, ans = fixed_choices(["∠DAB ＞ ∠BCD", "∠DAB ＜ ∠BCD", "∠DAB ＝ ∠BCD"], 0 if up == 1 else 1)
    stem = "四邊形 ABCD 中，AB＝%d，BC＝%d，CD＝%d，DA＝%d（公分），連接對角線 AC。比較 ∠DAB 與 ∠BCD 的大小。" % (c1, a1, a2, c2)
    r1 = "BC＞AB，所以 ∠BAC＞∠BCA" if up == 1 else "BC＜AB，所以 ∠BAC＜∠BCA"
    r2 = "CD＞DA，所以 ∠CAD＞∠ACD" if up == 1 else "CD＜DA，所以 ∠CAD＜∠ACD"
    steps = ["△ABC 中：%d%s%d，%s（大邊對大角）。" % (a1, sym, c1, r1),
             "△ACD 中：%d%s%d，%s。" % (a2, sym, c2, r2),
             "AC 在四邊形內部，∠DAB＝∠BAC＋∠CAD，∠BCD＝∠BCA＋∠ACD。",
             "兩個不等式同向相加，得 ∠DAB %s ∠BCD。" % sym]
    return pack(kind, seed, stem, 'single_choice', ans,
                {"AB": c1, "BC": a1, "CD": a2, "DA": c2, "unit": "公分", "diagonal": "AC"}, steps, choices=ch, diagram=svg)


def g_b05(rng, kind, seed):
    a1, g1, a2, g2 = [rng.randint(22, 95) for _ in range(4)]
    b1, b2 = 180 - a1 - g1, 180 - a2 - g2
    if min(b1, b2) < 22 or len({a1, g1, b1}) < 3 or len({a2, g2, b2}) < 3:
        raise Retry()
    if a1 + a2 > 165 or g1 + g2 > 165:
        raise Retry()
    t1 = {'AB': g1, 'BC': a1, 'AC': b1}
    t2 = {'CD': a2, 'DA': g2, 'AC': b2}
    nodes = ['AB', 'BC', 'CD', 'DA', 'AC']
    gt = {(x, y): False for x in nodes for y in nodes}
    for t in (t1, t2):
        for x in t:
            for y in t:
                if t[x] > t[y]:
                    gt[(x, y)] = True
    for k in nodes:
        for i in nodes:
            for j in nodes:
                if gt[(i, k)] and gt[(k, j)]:
                    gt[(i, j)] = True
    ext = ['AB', 'BC', 'CD', 'DA']
    for x, y in combinations(ext, 2):
        if not (gt[(x, y)] or gt[(y, x)]):
            raise Retry()
    order = sorted(ext, key=lambda s: -sum(1 for o in ext if gt[(s, o)]))
    sa = math.radians
    lens = {'AB': math.sin(sa(g1)) / math.sin(sa(b1)), 'BC': math.sin(sa(a1)) / math.sin(sa(b1)),
            'CD': math.sin(sa(a2)) / math.sin(sa(b2)), 'DA': math.sin(sa(g2)) / math.sin(sa(b2))}
    if sorted(ext, key=lambda s: -lens[s]) != order:
        raise Retry()
    B = (lens['AB'] * math.cos(sa(a1)), lens['AB'] * math.sin(sa(a1)))
    D = (lens['DA'] * math.cos(sa(a2)), -lens['DA'] * math.sin(sa(a2)))
    P = fit([(0, 0), B, (1.0, 0), D])
    sv = Svg()
    draw_poly(sv, P, ["A", "B", "C", "D"])
    sv.line(P[0], P[2], sw=2, col="#555555", dash="8,6")
    svg = sv.render()

    def ostr(t):
        return " > ".join(sorted(t, key=lambda s: -t[s]))
    correct = " > ".join(order)
    wrongs = []
    for i in range(3):
        o = order[:]
        o[i], o[i + 1] = o[i + 1], o[i]
        wrongs.append(" > ".join(o))
    ch, ans = mk_choices(rng, correct, wrongs)
    stem = ("四邊形 ABCD 的對角線為 AC。已知 ∠BAC＝%d°，∠ABC＝%d°，∠BCA＝%d°，∠DAC＝%d°，∠ADC＝%d°，∠DCA＝%d°。"
            "下列哪一個是 AB、BC、CD、DA 由長到短的排列？") % (a1, b1, g1, a2, b2, g2)
    steps = ["△ABC 中大角對大邊：%s。" % ostr(t1),
             "△ACD 中大角對大邊：%s。" % ostr(t2),
             "兩個三角形以 AC 為共同邊串起來比較，得四邊由長到短：%s。" % correct]
    return pack(kind, seed, stem, 'single_choice', ans,
                {"angles": {"BAC": a1, "ABC": b1, "BCA": g1, "DAC": a2, "ADC": b2, "DCA": g2}, "diagonal": "AC"},
                steps, choices=ch, diagram=svg)


def _pyth(vals):
    s = sorted(vals)
    return s[0] ** 2 + s[1] ** 2 == s[2] ** 2


def g_b06a(rng, kind, seed):
    yes_list = [[(3, '3'), (4, '2²'), (5, '5')], [(8, '2³'), (15, '15'), (17, '17')],
                [(9, '3²'), (12, '12'), (15, '15')], [(9, '3²'), (40, '40'), (41, '41')],
                [(16, '2⁴'), (63, '63'), (65, '65')], [(25, '5²'), (60, '60'), (65, '65')],
                [(7, '7'), (24, '24'), (25, '5²')], [(32, '2⁵'), (24, '24'), (40, '40')],
                [(8, '2³'), (6, '6'), (10, '10')], [(36, '6²'), (48, '48'), (60, '60')]]
    if rng.random() < 0.4:
        items = [tuple(x) for x in rng.choice(yes_list)]
    elif rng.random() < 0.55:
        base = rng.choice([(3, 4, 5), (5, 12, 13), (6, 8, 10), (8, 15, 17)])
        e = rng.choice([2, 3])
        items = [(x ** e, powstr(x, e)) for x in base]
    else:
        items = []
        seen = set()
        while len(items) < 3:
            bb, ee = rng.randint(2, 9), rng.randint(1, 3)
            if bb ** ee in seen:
                continue
            seen.add(bb ** ee)
            items.append((bb ** ee, powstr(bb, ee)))
    rng.shuffle(items)
    vals = [v for v, _ in items]
    s = sorted(vals)
    truth = _pyth(vals)
    stem = "三條線段的長度分別為 %s、%s、%s 公分。敘述：「以這三條線段為三邊，可以作出一個直角三角形。」是否正確？" % tuple(e for _, e in items)
    conv = "；".join("%s＝%d" % (e, v) for v, e in items if e != str(v))
    steps = []
    if conv:
        steps.append("先算出實際長度：" + conv + "。")
    steps.append("由小到大：%d、%d、%d。" % tuple(s))
    steps.append("%d²＋%d²＝%d＋%d＝%d，%d²＝%d。" % (s[0], s[1], s[0] ** 2, s[1] ** 2, s[0] ** 2 + s[1] ** 2, s[2], s[2] ** 2))
    steps.append("兩者%s，" % ("相等" if truth else "不相等") + ("滿足畢氏定理的逆敘述，是直角三角形，敘述正確。" if truth else "不是直角三角形，敘述錯誤。"))
    return pack(kind, seed, stem, 'yes_no', 'A' if truth else 'B',
                {"lengths": [e for _, e in items], "values": vals, "unit": "公分"}, steps, choices=[dict(x) for x in YN])


def _rad_right(rng, kind, seed, mixed):
    if mixed:
        case = rng.choices(['r', 'n', 'x'], [4, 4, 2])[0]
    else:
        case = rng.choices(['r', 'n'], [5, 5])[0]
    for _ in range(800):
        p, q = rng.randint(2, 45), rng.randint(2, 45)
        if case == 'r':
            r = p + q
        elif case == 'n':
            r = p + q + rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        else:
            r = p + q + rng.randint(8, 40)
        if r < 2:
            continue
        ns = [p, q, r]
        if len(set(ns)) < 3:
            continue
        sq = [is_sq(n) for n in ns]
        if mixed and not (any(sq) and not all(sq)):
            continue
        if (not mixed) and any(sq):
            continue
        s = sorted(ns)
        right = s[0] + s[1] == s[2]
        feas = tri_ok_sq(ns)
        if case == 'r' and not right:
            continue
        if case != 'r' and right:
            continue
        if mixed and case == 'n' and not feas:
            continue
        if mixed and case == 'x' and feas:
            continue
        break
    else:
        raise Retry()
    L = ns[:]
    rng.shuffle(L)
    s = sorted(ns)
    right = s[0] + s[1] == s[2]
    feas = tri_ok_sq(ns)
    steps = ["各長度平方：%s。" % "、".join("(%s)²＝%d" % (sq_str(n), n) for n in s),
             "最長邊平方 %d；兩短邊平方和 %d＋%d＝%d，兩者%s。" % (s[2], s[0], s[1], s[0] + s[1], "相等" if right else "不相等")]
    if right:
        steps.append("由畢氏定理的逆敘述，這三邊構成直角三角形，敘述正確。")
    elif not feas:
        steps.append("且最長邊不小於兩短邊之和，連三角形都不能構成，敘述錯誤。")
    else:
        steps.append("平方關係不成立，三角形存在但不是直角三角形，敘述錯誤。")
    stem = "三條線段的長度分別為 %s、%s、%s 公分。敘述：「以這三條線段為三邊，可以作出一個直角三角形。」是否正確？" % tuple(sq_str(n) for n in L)
    return pack(kind, seed, stem, 'yes_no', 'A' if right else 'B',
                {"lengths": [sq_str(n) for n in L], "unit": "公分"}, steps, choices=[dict(x) for x in YN])


def g_b06b(rng, kind, seed):
    return _rad_right(rng, kind, seed, True)


def g_b06c(rng, kind, seed):
    return _rad_right(rng, kind, seed, False)


def g_m01a(rng, kind, seed):
    s, t, l = rng.choice([(3, 4, 5), (4, 3, 5), (6, 8, 10), (8, 6, 10), (5, 12, 13), (12, 5, 13)])
    m = rng.randint(3, 9)
    if s > 1.5 * m:
        raise Retry()
    sg = rng.choice([1, -1])
    A, B, C, D = (sg * s, t), (-m, 0), (m, 0), (-sg * s, -t)
    M = (0, 0)
    P = fit([A, B, C, D, M])
    pA, pB, pC, pD, pM = P
    sv = Svg()
    sv.line(pA, pB)
    sv.line(pA, pC)
    sv.line(pB, pC)
    sv.line(pA, pD)
    sv.line(pC, pD)
    tick(sv, pB, pM, 1)
    tick(sv, pM, pC, 1)
    tick(sv, pA, pM, 2)
    tick(sv, pM, pD, 2)
    c = centroid([pA, pB, pC, pD])
    for p, nm in ((pA, "A"), (pB, "B"), (pC, "C"), (pD, "D")):
        vlabel(sv, p, c, nm)
    flabel(sv, pM, [pA, pB, pC, pD], "M")
    svg = sv.render()
    ch, ans = mk_choices(rng, "SAS 全等", ["SSS 全等", "ASA 全等", "AAS 全等"])
    stem = ("△ABC 中，M 是 BC 的中點，BC＝%d 公分，AM＝%d 公分。延長 AM 到 D，使 MD＝AM＝%d 公分，連接 CD。"
            "要說明 △ABM ≅ △DCM，最適合的全等性質是哪一個？") % (2 * m, l, l)
    steps = ["M 是 BC 中點，所以 BM＝CM＝%d 公分。" % m,
             "AM＝DM＝%d 公分。" % l,
             "∠AMB 與 ∠DMC 是對頂角，所以 ∠AMB＝∠DMC。",
             "兩邊與其夾角對應相等，故 △ABM ≅ △DCM（SAS）。"]
    return pack(kind, seed, stem, 'single_choice', ans,
                {"BC": 2 * m, "AM": l, "MD": l, "BM": m, "MC": m, "unit": "公分"}, steps, choices=ch, diagram=svg)


def g_m01b(rng, kind, seed):
    b, c = rng.randint(3, 14), rng.randint(3, 14)
    if b == c:
        raise Retry()
    lo, hi = abs(b - c), b + c
    a = lo + (hi - lo) * rng.uniform(0.35, 0.65)
    A, B, C = tri_pts(a, float(b), float(c))
    M = ((B[0] + C[0]) / 2.0, (B[1] + C[1]) / 2.0)
    D = (2 * M[0] - A[0], 2 * M[1] - A[1])
    P = fit([A, B, C, D, M])
    pA, pB, pC, pD, pM = P
    sv = Svg()
    for u, v in ((pA, pB), (pA, pC), (pB, pC), (pA, pD), (pC, pD)):
        sv.line(u, v)
    tick(sv, pB, pM, 1)
    tick(sv, pM, pC, 1)
    tick(sv, pA, pM, 2)
    tick(sv, pM, pD, 2)
    cen = centroid([pA, pB, pC, pD])
    for p, nm in ((pA, "A"), (pB, "B"), (pC, "C"), (pD, "D")):
        vlabel(sv, p, cen, nm)
    elabel(sv, pA, pB, cen, str(c))
    elabel(sv, pC, pA, cen, str(b))
    flabel(sv, pM, [pA, pB, pC, pD], "M")
    svg = sv.render()
    lower, upper = Fraction(lo, 2), Fraction(hi, 2)
    stem = ("△ABC 中，M 是 BC 的中點，AB＝%d 公分，AC＝%d 公分。延長 AM 到 D，使 MD＝AM，連接 CD。"
            "求 AM 的長度範圍：____ ＜ AM ＜ ____（公分）。") % (c, b)
    steps = ["△ABM 與 △DCM：BM＝CM，∠AMB＝∠DMC（對頂角），AM＝DM，所以全等（SAS），CD＝AB＝%d。" % c,
             "△ACD 的三邊為 AC＝%d，CD＝%d，AD＝2AM。" % (b, c),
             "三角形兩邊差＜第三邊＜兩邊和：|%d－%d|＜2AM＜%d＋%d，即 %d＜2AM＜%d。" % (b, c, b, c, lo, hi),
             "同除以 2：%s＜AM＜%s。" % (fstr(lower), fstr(upper))]
    fields = [{'key': 'lower', 'label': '下界', 'mode': 'number'}, {'key': 'upper', 'label': '上界', 'mode': 'number'}]
    return pack(kind, seed, stem, 'multi_field', {'lower': fstr(lower), 'upper': fstr(upper)},
                {"AB": c, "AC": b, "unit": "公分", "M": "BC中點", "MD": "AM"}, steps, fields=fields, diagram=svg)


def g_m02(rng, kind, seed):
    n1, n2, n3 = rng.choice([("A", "B", "C"), ("P", "Q", "R"), ("X", "Y", "Z"), ("D", "E", "F")])
    x = rng.randint(20, 90)
    y = x + rng.randint(5, 40)
    lo, hi = (y - x) / 10.0, (x + y) / 10.0
    a = lo + (hi - lo) * rng.uniform(0.3, 0.7)
    if rng.random() < 0.5:
        ab, ac = x, y
        short_name, opp = n1 + n2, n3
    else:
        ab, ac = y, x
        short_name, opp = n1 + n3, n2
    A, B, C = tri_pts(a, ac / 10.0, ab / 10.0)
    P = fit([A, B, C])
    sv = Svg()
    draw_poly(sv, P, [n1, n2, n3], [dec(ab), None, dec(ac)])
    svg = sv.render()
    ch, ans = mk_choices(rng, "銳角", ["直角", "鈍角", "無法判斷"])
    stem = "△%s%s%s 中，%s%s＝%s 公分，%s%s＝%s 公分，第三邊長未知。∠%s 是哪一種角？" % (
        n1, n2, n3, n1, n2, dec(ab), n1, n3, dec(ac), opp)
    short, long_ = (dec(min(ab, ac)), dec(max(ab, ac)))
    other = n2 if opp == n3 else n3
    steps = ["%s＝%s 公分是較短邊，其對角 ∠%s 小於較長邊 %s 的對角 ∠%s。" % (short_name, short, opp, n1 + other, other),
             "若 ∠%s ≥ 90°，則 ∠%s ＞ ∠%s ≥ 90°，兩角和超過 180°，與內角和 180° 矛盾。" % (opp, other, opp),
             "所以 ∠%s 一定是銳角。" % opp]
    return pack(kind, seed, stem, 'single_choice', ans,
                {"%s%s" % (n1, n2): dec(ab), "%s%s" % (n1, n3): dec(ac), "unit": "公分", "asked_angle": opp}, steps, choices=ch, diagram=svg)


def g_u03(rng, kind, seed):
    n1, n2, n3 = rng.choice([("家", "學校", "圖書館"), ("公園", "車站", "書店"), ("營地", "瞭望台", "溪邊"), ("郵局", "市場", "體育館")])
    d1, d2 = rng.randint(15, 60), rng.randint(15, 60)
    if d1 == d2:
        raise Retry()
    lo, hi = abs(d1 - d2), d1 + d2
    valid = rng.sample(range(lo + 1, hi), 3)
    bk = rng.choice(['lo', 'hi', 'lo-', 'hi+'])
    if bk == 'lo':
        bad = lo
    elif bk == 'hi':
        bad = hi
    elif bk == 'lo-':
        if lo < 2:
            raise Retry()
        bad = lo - rng.randint(1, min(lo - 1, 8))
    else:
        bad = hi + rng.randint(1, 8)
    ch, ans = mk_choices(rng, dec(bad) + " 公里", [dec(v) + " 公里" for v in valid])
    stem = "%s、%s、%s 三處不在同一直線上。%s到%s的距離是 %s 公里，%s到%s的距離是 %s 公里。下列哪一個不可能是%s到%s的距離？" % (
        n1, n2, n3, n1, n2, dec(d1), n2, n3, dec(d2), n1, n3)
    steps = ["三處構成三角形，第三邊 x 須滿足 |%s－%s|＜x＜%s＋%s，即 %s＜x＜%s。" % (dec(d1), dec(d2), dec(d1), dec(d2), dec(lo), dec(hi)),
             "等於邊界值時三點共線，不合；%s 公里不在 %s 與 %s 之間（嚴格），所以不可能。" % (dec(bad), dec(lo), dec(hi)),
             "其餘三個選項皆嚴格落在範圍內。"]
    return pack(kind, seed, stem, 'single_choice', ans,
                {"d1": dec(d1), "d2": dec(d2), "unit": "公里", "collinear": False}, steps, choices=ch)


def g_u04(rng, kind, seed):
    a, b, c = rng.randint(4, 14), rng.randint(4, 14), rng.randint(4, 14)
    if not (a + b > c and a + c > b and b + c > a):
        raise Retry()
    A, B, C = tri_pts(float(a), float(b), float(c))
    M = ((B[0] + C[0]) / 2.0, 0.0)
    P = fit([A, B, C, M])
    pA, pB, pC, pM = P
    sv = Svg()
    sv.poly([pA, pB, pC])
    sv.line(pA, pM)
    tick(sv, pB, pM, 1)
    tick(sv, pM, pC, 1)
    cen = centroid([pA, pB, pC])
    for p, nm in ((pA, "A"), (pB, "B"), (pC, "C")):
        vlabel(sv, p, cen, nm)
    elabel(sv, pA, pB, cen, str(c))
    elabel(sv, pC, pA, cen, str(b))
    sv.text(pM[0], pM[1] + 36, "M")
    svg = sv.render()
    useAC = rng.random() < 0.5
    if useAC:
        X, other, tgt = "BM", "MC", "AC"
        ct = ["AM + BM ＞ AC", "AM + BM ＜ AC", "AM + BM ＝ AC", "無法判斷"]
        stem = "△ABC 中，M 是 BC 的中點，AB＝%d，BC＝%d，CA＝%d（公分），連接 AM。比較 AM＋BM 與 AC 的大小。" % (c, a, b)
        steps = ["M 是中點，BM＝MC。", "△AMC 中，兩邊和大於第三邊：AM＋MC＞AC（A、M、C 不共線）。", "以 BM 代換 MC，得 AM＋BM＞AC。"]
    else:
        ct = ["AM + CM ＞ AB", "AM + CM ＜ AB", "AM + CM ＝ AB", "無法判斷"]
        stem = "△ABC 中，M 是 BC 的中點，AB＝%d，BC＝%d，CA＝%d（公分），連接 AM。比較 AM＋CM 與 AB 的大小。" % (c, a, b)
        steps = ["M 是中點，CM＝MB。", "△AMB 中，兩邊和大於第三邊：AM＋MB＞AB（A、M、B 不共線）。", "以 CM 代換 MB，得 AM＋CM＞AB。"]
    ch, ans = fixed_choices(ct, 0)
    return pack(kind, seed, stem, 'single_choice', ans, {"AB": c, "BC": a, "CA": b, "unit": "公分", "M": "BC中點"}, steps, choices=ch, diagram=svg)


def g_k01(rng, kind, seed):
    al, be = rng.randint(35, 85), rng.randint(35, 85)
    if abs(al - be) < 6 or al + be > 150:
        raise Retry()
    ga = 180 - al - be
    sa = math.radians
    bb = math.sin(sa(be)) / math.sin(sa(ga))
    A, B, C = (0.0, 0.0), (1.0, 0.0), (bb * math.cos(sa(al)), bb * math.sin(sa(al)))
    P = fit([A, B, C])
    pA, pB, pC = P
    sv = Svg()
    sv.poly(P)
    cen = centroid(P)
    for p, nm in ((pA, "A"), (pB, "B"), (pC, "C")):
        vlabel(sv, p, cen, nm)
    alabel(sv, pA, pB, pC, "%d°" % al)
    alabel(sv, pB, pA, pC, "%d°" % be)
    svg = sv.render()
    noun, verb, dist = rng.choice([("兩位登山者", "步行", "路程"), ("兩艘小船", "航行", "航程"), ("兩架無人機", "飛行", "飛行距離")])
    longer = "甲" if be > al else "乙"
    texts = ["甲（從 A 出發）的%s較長" % dist, "乙（從 B 出發）的%s較長" % dist, "兩者的%s一樣長" % dist, "無法判斷"]
    ch, ans = fixed_choices(texts, 0 if longer == "甲" else 1)
    stem = "甲、乙%s分別從 A、B 兩處出發，各自沿直線%s到同一個會合點 C。已知 ∠A＝%d°，∠B＝%d°。哪一個敘述正確？" % (noun, verb, al, be)
    steps = ["甲走 AC，乙走 BC；AC 是 ∠B 的對邊，BC 是 ∠A 的對邊。",
             "∠B＝%d° %s ∠A＝%d°，大角對大邊，所以 AC %s BC。" % (be, "＞" if be > al else "＜", al, "＞" if be > al else "＜"),
             "因此%s的%s較長。" % (longer, dist)]
    return pack(kind, seed, stem, 'single_choice', ans, {"angle_A": al, "angle_B": be, "meeting_point": "C"}, steps, choices=ch, diagram=svg)


def g_k05(rng, kind, seed):
    x, y = rng.randint(4, 10), rng.randint(4, 10)  # AB, AC
    if x == y or max(x, y) > 2 * min(x, y):
        raise Retry()
    A, B = (0.0, 0.0), (float(x), 0.0)
    C = (y * 0.5, y * math.sqrt(3) / 2)
    P = fit([A, B, C])
    pA, pB, pC = P
    sv = Svg()
    draw_poly(sv, P, ["A", "B", "C"], [str(x), None, str(y)])
    alabel(sv, pA, pB, pC, "60°")
    svg = sv.render()
    ask = rng.choice(["B", "C"])
    opp, oth = (y, x) if ask == "B" else (x, y)
    greater = opp > oth
    texts = ["大於 60°", "小於 60°", "等於 60°", "無法判斷"]
    correct = texts[0] if greater else texts[1]
    ch, ans = mk_choices(rng, correct, [t for t in texts if t != correct])
    otherv = "C" if ask == "B" else "B"
    oside = "AC" if ask == "B" else "AB"
    nside = "AB" if ask == "B" else "AC"
    stem = "△ABC 中，∠A＝60°，AB＝%d 公分，AC＝%d 公分。∠%s 與 60° 比較，結果為何？" % (x, y, ask)
    steps = ["∠B＋∠C＝180°－60°＝120°。",
             "∠%s 的對邊是 %s＝%d，∠%s 的對邊是 %s＝%d，%d %s %d，所以 ∠%s %s ∠%s。" % (
                 ask, oside, opp, otherv, nside, oth, opp, "＞" if greater else "＜", oth, ask, "＞" if greater else "＜", otherv),
             "兩角和為 120°，較大的角大於 60°，較小的角小於 60°，所以 ∠%s %s 60°。" % (ask, "大於" if greater else "小於")]
    return pack(kind, seed, stem, 'single_choice', ans, {"angle_A": 60, "AB": x, "AC": y, "unit": "公分", "asked_angle": ask}, steps, choices=ch, diagram=svg)


def g_l02(rng, kind, seed):
    a, b, c = rng.randint(5, 13), rng.randint(5, 13), rng.randint(5, 13)
    if b == c or not (a + b > c and a + c > b and b + c > a):
        raise Retry()
    A, B, C = tri_pts(float(a), float(b), float(c))
    s = float(a + b + c)
    I = ((a * A[0] + b * B[0] + c * C[0]) / s, (a * A[1] + b * B[1] + c * C[1]) / s)
    P = fit([A, B, C, I])
    pA, pB, pC, pI = P
    sv = Svg()
    sv.poly([pA, pB, pC])
    for v in (pA, pB, pC):
        sv.line(v, pI, sw=2, col="#555555", dash="8,6")
    sv.dot(pI)
    cen = centroid([pA, pB, pC])
    for p, nm in ((pA, "A"), (pB, "B"), (pC, "C")):
        vlabel(sv, p, cen, nm)
    elabel(sv, pA, pB, cen, str(c))
    elabel(sv, pB, pC, cen, str(a))
    elabel(sv, pC, pA, cen, str(b))
    flabel(sv, pI, [pA, pB, pC], "I", extra=14)
    svg = sv.render()
    longer = "甲" if c > b else "乙"
    texts = ["甲路線較長", "乙路線較長", "兩條路線一樣長", "無法判斷"]
    ch, ans = fixed_choices(texts, 0 if longer == "甲" else 1)
    stem = ("△ABC 中，AB＝%d，BC＝%d，CA＝%d（公分），I 是內心（三內角平分線的交點）。"
            "甲路線：A→B→I；乙路線：A→C→I（皆沿線段行走）。哪一條路線較長？") % (c, a, b)
    big, small = ("B", "C") if c > b else ("C", "B")
    bigside, smallside = ("AB", "AC") if c > b else ("AC", "AB")
    steps = ["因 %s＞%s，在較長邊 %s 上取 E，使 AE＝%s。" % (bigside, smallside, bigside, smallside),
             "AI 平分 ∠A，所以 ∠EAI＝∠%sAI，又 AE＝%s、AI 共用，故 △AEI ≅ △A%sI（SAS），得 EI＝%sI。" % (small, smallside, small, small),
             "路線 A→%s→I 的長 ＝ AE＋E%s＋%sI；路線 A→%s→I 的長 ＝ AE＋EI。" % (big, big, big, small),
             "共同的 AE 消去後比較 E%s＋%sI 與 EI：△E%sI 中（I 不在 %s 上）兩邊和大於第三邊，E%s＋%sI＞EI。" % (big, big, big, bigside, big, big),
             "所以經過 %s 的路線較長，即%s路線較長。" % (big, longer)]
    return pack(kind, seed, stem, 'single_choice', ans,
                {"AB": c, "BC": a, "CA": b, "unit": "公分", "I": "內心", "route_甲": "A→B→I", "route_乙": "A→C→I"},
                steps, choices=ch, diagram=svg)


GEN = {
    "35_b01a": g_b01a, "35_b01b": g_b01b, "35_b01c": g_b01c, "35_b02": g_b02, "35_b03": g_b03,
    "35_b04": g_b04, "35_b05": g_b05, "35_b06a": g_b06a, "35_b06b": g_b06b, "35_b06c": g_b06c,
    "35_m01a": g_m01a, "35_m01b": g_m01b, "35_m02": g_m02, "ch3_u03": g_u03, "ch3_u04": g_u04,
    "ch3_k01": g_k01, "ch3_k05": g_k05, "ch3_l02": g_l02,
}


def generate(kind, seed):
    if kind not in GEN:
        raise ValueError("unknown kind: %s" % kind)
    rng = random.Random("%s|%s" % (kind, seed))
    for _ in range(1000):
        try:
            return dict(GEN[kind](rng, kind, seed))
        except Retry:
            continue
    raise RuntimeError("generation failed")