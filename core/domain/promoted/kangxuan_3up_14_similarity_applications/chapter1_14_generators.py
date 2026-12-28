import random
import math
from fractions import Fraction
from decimal import Decimal, ROUND_HALF_UP


def fs(x):
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def dec(x):
    x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    d = x.denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    if d != 1:
        return fs(x)
    return format(Decimal(x.numerator) / Decimal(x.denominator), "f")


def sqf(n):
    k = 1
    f = 2
    while f * f <= n:
        while n % (f * f) == 0:
            n //= f * f
            k *= f
        f += 1
    return k, n


def expr(terms):
    dct = {}
    for c, n in terms:
        k, rr = sqf(n)
        dct[rr] = dct.get(rr, 0) + Fraction(c) * k
    out = ""
    for rr in sorted(dct):
        c = Fraction(dct[rr])
        if c == 0:
            continue
        a = abs(c)
        if rr == 1:
            s = fs(a)
        else:
            s = ("" if a.numerator == 1 else "%d*" % a.numerator) + "sqrt(%d)" % rr
            if a.denominator != 1:
                s += "/%d" % a.denominator
        out += ("-" if c < 0 else ("+" if out else "")) + s
    return out or "0"


# ---------------- SVG helpers ----------------
def N(x):
    return "%.1f" % x


def ln(a, b, w=3, dash=False, col="#222"):
    d = ' stroke-dasharray="10 8"' if dash else ""
    return '<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%d"%s/>' % (
        N(a[0]), N(a[1]), N(b[0]), N(b[1]), col, w, d)


def poly(pts, fill="none", col="#222", w=3, closed=True):
    tag = "polygon" if closed else "polyline"
    ps = " ".join("%s,%s" % (N(p[0]), N(p[1])) for p in pts)
    return '<%s points="%s" fill="%s" stroke="%s" stroke-width="%d"/>' % (tag, ps, fill, col, w)


def tx(p, s, anc="middle", col="#111"):
    return '<text x="%s" y="%s" font-size="28" font-family="sans-serif" text-anchor="%s" fill="%s">%s</text>' % (
        N(p[0]), N(p[1]), anc, col, s)


def dot(p, r=6, fill="#222"):
    return '<circle cx="%s" cy="%s" r="%d" fill="%s" stroke="#222" stroke-width="2"/>' % (N(p[0]), N(p[1]), r, fill)


def svg(W, H, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">'
            '<rect x="0" y="0" width="%d" height="%d" fill="#ffffff"/>%s</svg>') % (W, H, W, H, W, H, body)


class V:
    def __init__(self, pts, W=1000, H=640, mt=110, mb=110, ml=110, mr=110):
        xs = [float(p[0]) for p in pts]
        ys = [float(p[1]) for p in pts]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        w = max(x1 - x0, 1e-6)
        h = max(y1 - y0, 1e-6)
        aw = W - ml - mr
        ah = H - mt - mb
        self.k = min(aw / w, ah / h)
        self.ox = ml + (aw - self.k * w) / 2 - self.k * x0
        self.oy = mt + (ah + self.k * h) / 2 + self.k * y0
        self.W = W
        self.H = H

    def __call__(self, p):
        return (self.ox + self.k * float(p[0]), self.oy - self.k * float(p[1]))

    def doc(self, body):
        return svg(self.W, self.H, body)


def cen(ps):
    return (sum(p[0] for p in ps) / len(ps), sum(p[1] for p in ps) / len(ps))


def unit(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dy) or 1.0
    return dx / n, dy / n


def lab(p, c, s, d=38):
    dx, dy = p[0] - c[0], p[1] - c[1]
    n = math.hypot(dx, dy) or 1.0
    return tx((p[0] + dx / n * d, p[1] + dy / n * d + 9), s)


def ra(v, p1, p2, sz=26):
    u = unit(v, p1)
    w = unit(v, p2)
    a = (v[0] + u[0] * sz, v[1] + u[1] * sz)
    c = (v[0] + w[0] * sz, v[1] + w[1] * sz)
    b = (a[0] + w[0] * sz, a[1] + w[1] * sz)
    return poly([a, b, c], closed=False, w=2)


def arc(v, p1, p2, R=50):
    a1 = math.atan2(p1[1] - v[1], p1[0] - v[0])
    a2 = math.atan2(p2[1] - v[1], p2[0] - v[0])
    d = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
    pts = [(v[0] + R * math.cos(a1 + d * i / 10.0), v[1] + R * math.sin(a1 + d * i / 10.0)) for i in range(11)]
    return poly(pts, closed=False, w=2)


def bis(v, p1, p2, R):
    u = unit(v, p1)
    w = unit(v, p2)
    bx, by = u[0] + w[0], u[1] + w[1]
    n = math.hypot(bx, by) or 1.0
    return (v[0] + bx / n * R, v[1] + by / n * R + 9)


def hdim(x0, x1, y, s, sg=1):
    ty = y + 36 if sg > 0 else y - 18
    return (ln((x0, y), (x1, y), 2) + ln((x0, y - 10), (x0, y + 10), 2)
            + ln((x1, y - 10), (x1, y + 10), 2) + tx(((x0 + x1) / 2, ty), s))


def P(kind, seed, stem, mode, ans, givens, steps, fields=None, choices=None, diagram=None, table=None):
    return {"kind": kind, "seed": seed, "stem": stem, "answer_mode": mode, "answer": ans,
            "givens": givens, "reference_steps": steps, "fields": fields, "choices": choices,
            "diagram": diagram, "table_data": table}


# ---------------- 14_b01 ----------------
def g_14_b01(r, seed):
    while True:
        s1 = r.randint(2, 8)
        h1 = r.randint(2, 9)
        q = s1 // math.gcd(h1, s1)
        s2 = q * r.randint(1, 6) if r.random() < 0.7 else r.randint(2, 16)
        if s2 != s1 and s2 <= 18:
            break
    h2 = Fraction(h1 * s2, s1)
    o1, o2 = r.choice([("木樁", "大樹"), ("標竿", "路燈柱"), ("竹竿", "旗桿"), ("欄杆柱", "電線桿")])
    gap = max(1.0, (s1 + s2) * 0.12)
    x2 = s1 + gap
    hh = float(h2)
    v = V([(-0.6, 0), (x2 + s2 + 0.6, 0), (0, h1), (x2, hh)])
    z = v((0, 0))[1]
    b = ln(v((-0.6, 0)), v((x2 + s2 + 0.6, 0)), 4)
    b += ln(v((0, 0)), v((s1, 0)), 10, col="#999") + ln(v((x2, 0)), v((x2 + s2, 0)), 10, col="#999")
    b += ln(v((0, 0)), v((0, h1)), 6) + ln(v((x2, 0)), v((x2, hh)), 6)
    b += ln(v((0, h1)), v((s1, 0)), 3, True) + ln(v((x2, hh)), v((x2 + s2, 0)), 3, True)
    t1 = v((0, h1))
    t2 = v((x2, hh))
    b += tx((t1[0], t1[1] - 16), "%d m" % h1) + tx((t2[0], t2[1] - 16), "? m")
    b += tx(((v((0, 0))[0] + v((s1, 0))[0]) / 2, z + 44), "%d m" % s1)
    b += tx(((v((x2, 0))[0] + v((x2 + s2, 0))[0]) / 2, z + 44), "%d m" % s2)
    stem = ("同一時刻陽光可視為平行光線，{a}與{b}都垂直於水平地面。{a}高 {h1} 公尺、影長 {s1} 公尺；"
            "{b}的影長為 {s2} 公尺。求{b}的高度（公尺）。答案以整數或最簡分數表示。").format(
        a=o1, b=o2, h1=h1, s1=s1, s2=s2)
    steps = ["平行光線使兩個直角三角形相似（AA）。", "高：影長 對應成比例：%d : %d = h : %d。" % (h1, s1, s2),
             "h = %d × %d ÷ %d = %s 公尺。" % (h1, s2, s1, fs(h2))]
    return P("14_b01", seed, stem, "number", fs(h2),
             {"第一物高(公尺)": h1, "第一物影長(公尺)": s1, "第二物影長(公尺)": s2}, steps, diagram=v.doc(b))


# ---------------- 14_b02 ----------------
def g_14_b02(r, seed):
    while True:
        p = r.randint(2, 8)
        w1 = r.randint(2, 9)
        q = (p // math.gcd(p, w1)) * r.randint(1, 4) if r.random() < 0.7 else r.randint(2, 12)
        if q != p and q <= 14:
            break
    w2 = Fraction(w1 * q, p)
    sx = r.choice([1, -1])
    sy = r.choice([1, -1])
    A = (-sx * p, sy * w1)
    Bp = (sx * q, -sy * float(w2))
    Pp = (-sx * p, 0)
    Qp = (sx * q, 0)
    O = (0, 0)
    ea = (-sx * (p + 0.8), 0)
    eb = (sx * (q + 0.8), 0)
    v = V([A, Bp, Pp, Qp, ea, eb], H=720, mt=150, mb=150)
    vA, vB, vP, vQ, vO = v(A), v(Bp), v(Pp), v(Qp), v(O)
    b = ln(v(ea), v(eb), 4) + ln(vA, vB, 3) + ln(vA, vP, 4) + ln(vB, vQ, 4)
    b += ra(vP, vA, vO) + ra(vQ, vB, vO) + dot(vO)
    b += lab(vA, vO, "A") + lab(vB, vO, "B") + tx((vO[0], vO[1] + (-20 if sy > 0 else 44)), "O") if False else ""
    b += lab(vA, vO, "A") + lab(vB, vO, "B")
    b += tx((vO[0] + 26, vO[1] + (-16 if sy > 0 else 40)), "O", "start") if False else ""
    b += tx((vO[0], vO[1] + (-16 if sy > 0 else 40) * (1 if False else 1)), "") if False else ""
    b += tx((vP[0], vP[1] + (38 if sy > 0 else -14)), "P")
    b += tx((vQ[0], vQ[1] + (-14 if sy > 0 else 38)), "Q")
    b += tx((vO[0] + (28 if sx > 0 else -28), vO[1] + (-14 if sy < 0 else 38) if False else vO[1] + 9 + (-26 if sy > 0 else 26)),
            "O", "start" if sx > 0 else "end") if False else ""
    b += tx((vO[0] + (-34 * sx), vO[1] + (-14 if sy < 0 else 38)), "O") if False else ""
    b += tx((vO[0] - sx * 4, vO[1] + (38 if sy < 0 else -14)), "O") if False else ""
    # O label placed on the Q-side outside region (opposite side of A, near O)
    b += tx((vO[0] + sx * 30, vO[1] + (-14 if sy > 0 else 38)), "O")
    b += tx((vA[0] - sx * 18, (vA[1] + vP[1]) / 2 + 9), "%d m" % w1, "end" if sx > 0 else "start")
    b += tx((vB[0] + sx * 18, (vB[1] + vQ[1]) / 2 + 9), "? m", "start" if sx > 0 else "end")
    b += hdim(vP[0], vO[0], vO[1] + 78 * sy, "%d m" % p, sy)
    b += hdim(vO[0], vQ[0], vO[1] - 78 * sy, "%d m" % q, -sy)
    b += tx((v(eb)[0], v(eb)[1] + (-14 if sy > 0 else 38)), "l")
    stem = ("直線 l 為河岸，O 在 l 上，A、B 分別在 l 的兩側，且 A、O、B 三點共線。P、Q 在 l 上並分別在 O 的兩側，"
            "PA ⊥ l，QB ⊥ l。已知 PA = {w1} 公尺，OP = {p} 公尺，OQ = {q} 公尺。求 QB 的長度（公尺）。"
            "答案以整數或最簡分數表示。").format(w1=w1, p=p, q=q)
    steps = ["∠APO = ∠BQO = 90°，且 ∠AOP = ∠BOQ（對頂角），故 △APO ∼ △BQO。",
             "PA : QB = OP : OQ，即 %d : QB = %d : %d。" % (w1, p, q),
             "QB = %d × %d ÷ %d = %s 公尺。" % (w1, q, p, fs(w2))]
    return P("14_b02", seed, stem, "number", fs(w2),
             {"PA(公尺)": w1, "OP(公尺)": p, "OQ(公尺)": q,
              "位置關係": "A、O、B共線，O在l上，PA⊥l於P，QB⊥l於Q，P、Q分居O兩側，A、B分居l兩側"},
             steps, diagram=v.doc(b))


# ---------------- 14_b03 ----------------
def g_14_b03(r, seed):
    while True:
        ha = r.randint(140, 190)
        hb = r.randint(140, 190)
        if abs(ha - hb) >= 10:
            break
    tot = ha + hb
    hi = max(ha, hb)
    cands = [d for d in range(6, 25) if (hi * d) % tot == 0]
    d = r.choice(cands) if cands and r.random() < 0.75 else r.randint(6, 20)
    ans = Fraction(hi * d, tot)
    xm = ha * d / float(tot)
    eL, eR = ha / 100.0, hb / 100.0
    v = V([(-0.4, 0), (d + 0.4, 0), (0, eL), (d, eR)], mb=200)
    gy = v((0, 0))[1]
    pL, pR, pM = v((0, eL)), v((d, eR)), v((xm, 0))
    b = ln(v((-0.4, 0)), v((d + 0.4, 0)), 4)
    b += ln(v((0, 0)), pL, 5) + ln(v((d, 0)), pR, 5)
    b += ln(pL, pM, 3) + ln(pM, pR, 3)
    b += dot(pL, 9, "#fff") + dot(pR, 9, "#fff")
    b += '<rect x="%s" y="%s" width="64" height="10" fill="#666"/>' % (N(pM[0] - 32), N(pM[1] - 5))
    b += tx((pL[0] - 18, pL[1] + 9), "%d cm" % ha, "end") + tx((pR[0] + 18, pR[1] + 9), "%d cm" % hb, "start")
    b += tx((pL[0], gy + 44), "甲") + tx((pR[0], gy + 44), "乙") + tx((pM[0], gy + 44), "M")
    b += hdim(pL[0], pR[0], gy + 100, "%d m" % d)
    stem = ("水平地面上，甲、乙兩人相距 {d} 公尺，眼睛離地高度分別為 {ha} 公分、{hb} 公分。"
            "在兩人之間的地面上 M 點放一面小平面鏡（三者在同一鉛直平面上），甲恰好從鏡中看到乙的眼睛，"
            "光線入射角等於反射角。求 M 到眼睛較高者的水平距離（公尺）。答案以整數或最簡分數表示。").format(
        d=d, ha=ha, hb=hb)
    steps = ["入射角 = 反射角，故甲、乙與鏡點形成的兩個直角三角形相似。",
             "設甲到 M 為 x：%d : x = %d : (%d − x)，x = %d×%d÷%d。" % (ha, hb, d, ha, d, tot),
             "較高者眼高 %d 公分，其到 M 的距離 = %d×%d÷%d = %s 公尺。" % (hi, hi, d, tot, fs(ans))]
    return P("14_b03", seed, stem, "number", fs(ans),
             {"兩人距離(公尺)": d, "甲眼高(公分)": ha, "乙眼高(公分)": hb,
              "座標": "甲在(0,0)，乙在(%d,0)，鏡在地面 M" % d}, steps, diagram=v.doc(b))


# ---------------- 14_b04 ----------------
def g_14_b04(r, seed):
    while True:
        m = r.randint(1, 6)
        n = r.randint(1, 6)
        if m != n and math.gcd(m, n) == 1 and m + n <= 8:
            break
    k = r.randint(1, 4)
    S = k * (m + n) ** 2
    small = k * m * m
    c = r.uniform(7, 9)
    ax = r.uniform(2.5, 5.5)
    A, B, C = (ax, 6.0), (0.0, 0.0), (c, 0.0)
    t = m / float(m + n)
    D = (A[0] + t * (B[0] - A[0]), A[1] + t * (B[1] - A[1]))
    E = (A[0] + t * (C[0] - A[0]), A[1] + t * (C[1] - A[1]))
    v = V([A, B, C])
    vs = [v(p) for p in (A, B, C, D, E)]
    ce = cen(vs[:3])
    b = poly(vs[:3], w=4) + ln(vs[3], vs[4], 4)
    for p, s in zip(vs, "ABCDE"):
        b += lab(p, ce, s)
    b += tx((30, 56), "AD:DB=%d:%d" % (m, n), "start")
    fields = [{"key": "ae_ec", "label": "AE:EC（最簡整數比 a:b）", "mode": "ratio"},
              {"key": "perimeter_ratio", "label": "△ADE 周長：△ABC 周長（最簡整數比 a:b）", "mode": "ratio"},
              {"key": "area", "label": "△ADE 面積（平方公分，整數或最簡分數）", "mode": "number"}]
    ans = {"ae_ec": "%d:%d" % (m, n), "perimeter_ratio": "%d:%d" % (m, m + n), "area": str(small)}
    stem = ("△ABC 中，D 在 AB 上、E 在 AC 上，DE ∥ BC，AD:DB = {m}:{n}，△ABC 面積為 {S} 平方公分。"
            "請依指定格式作答：(1) AE:EC，(2) △ADE 周長與△ABC 周長之比，(3) △ADE 面積。").format(m=m, n=n, S=S)
    steps = ["DE ∥ BC，故 AE:EC = AD:DB = %d:%d。" % (m, n), "△ADE ∼ △ABC，相似比 AD:AB = %d:%d，周長比同為 %d:%d。" % (m, m + n, m, m + n),
             "面積比 = %d:%d，△ADE 面積 = %d × %d/%d = %d。" % (m * m, (m + n) ** 2, S, m * m, (m + n) ** 2, small)]
    return P("14_b04", seed, stem, "multi_field", ans, {"AD:DB": "%d:%d" % (m, n), "△ABC面積": S, "DE∥BC": True},
             steps, fields=fields, diagram=v.doc(b))


# ---------------- 14_b05 ----------------
TRI5 = [(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17), (20, 21, 29), (9, 12, 15), (12, 16, 20)]


def g_14_b05(r, seed):
    a, b_, c = r.choice(TRI5)
    if r.random() < 0.5:
        a, b_ = b_, a
    la, lb = a, b_
    ang = r.choice(["A", "B"])
    opp, adj = (lb, la) if ang == "A" else (la, lb)
    tan, sin, cos = Fraction(opp, adj), Fraction(opp, c), Fraction(adj, c)
    sx = r.choice([1, -1])
    C0, A0, B0 = (0, 0), (sx * la, 0), (0, lb)
    v = V([A0, B0, C0])
    vA, vB, vC = v(A0), v(B0), v(C0)
    ce = cen([vA, vB, vC])
    body = poly([vA, vB, vC], w=4) + ra(vC, vA, vB)
    body += lab(vA, ce, "A") + lab(vB, ce, "B") + lab(vC, ce, "C")
    body += tx(((vA[0] + vC[0]) / 2, vC[1] + 46), str(la))
    body += tx((vC[0] - sx * 16, (vB[1] + vC[1]) / 2 + 9), str(lb), "end" if sx == 1 else "start")
    body += lab(((vA[0] + vB[0]) / 2, (vA[1] + vB[1]) / 2), ce, str(c), 40)
    vt, p1, p2 = (vA, vC, vB) if ang == "A" else (vB, vC, vA)
    body += arc(vt, p1, p2, 50) + tx(bis(vt, p1, p2, 95), "θ")
    fields = [{"key": "tan", "label": "tan θ（整數或最簡分數）", "mode": "number"},
              {"key": "sin", "label": "sin θ（整數或最簡分數）", "mode": "number"},
              {"key": "cos", "label": "cos θ（整數或最簡分數）", "mode": "number"}]
    ans = {"tan": fs(tan), "sin": fs(sin), "cos": fs(cos)}
    stem = ("△ABC 中，∠C = 90°，CA = {la}，CB = {lb}，AB = {c}（同一長度單位）。設 ∠{ang} = θ，"
            "求 tan θ、sin θ、cos θ。").format(la=la, lb=lb, c=c, ang=ang)
    steps = ["∠%s 的對邊 = %d，鄰邊 = %d，斜邊 = %d。" % (ang, opp, adj, c),
             "tan θ = 對邊/鄰邊 = %s；sin θ = 對邊/斜邊 = %s；cos θ = 鄰邊/斜邊 = %s。" % (fs(tan), fs(sin), fs(cos))]
    return P("14_b05", seed, stem, "multi_field", ans,
             {"CA": la, "CB": lb, "AB": c, "直角": "C", "θ": "∠" + ang}, steps, fields=fields, diagram=v.doc(body))


# ---------------- 14_b06 ----------------
ANG6 = [15, 20, 25, 35, 40, 50, 55, 65, 70]


def g_14_b06(r, seed):
    th = r.choice(ANG6)
    Lstr = r.choice(["4", "5", "6", "7", "8", "9", "10", "12", "4.5", "6.5", "7.5", "8.5"])
    h0 = r.choice(["0.6", "0.8", "1.2", "1.5", "2"])
    rad = math.radians(th)
    sn, cs, tn = "%.4f" % math.sin(rad), "%.4f" % math.cos(rad), "%.4f" % math.tan(rad)
    ans = (Decimal(Lstr) * Decimal(sn) + Decimal(h0)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    name, base = r.choice([("輸送帶", "支架"), ("斜坡棧道", "平台")])
    Lf, h0f = float(Lstr), float(h0)
    Lc, Lv = Lf * math.cos(rad), Lf * math.sin(rad)
    P0, T = (0, h0f), (Lc, h0f + Lv)
    v = V([(-0.8, 0), (Lc + 1.5, 0), T], mr=150)
    vP0, vT, vG = v(P0), v(T), v((Lc, 0))
    vH = v((Lc, h0f))
    b = ln(v((-0.8, 0)), v((Lc + 1.5, 0)), 4) + ln(v((0, 0)), vP0, 8) + ln(vP0, vT, 8, col="#036")
    b += ln(vP0, vH, 3, True) + ln(vG, vT, 3, True) + ra(vH, vP0, vT)
    b += arc(vP0, vH, vT, 60) + tx((vP0[0] + 100, vP0[1] + 44), "%d°" % th)
    mx, my = (vP0[0] + vT[0]) / 2, (vP0[1] + vT[1]) / 2
    b += tx((mx - math.sin(rad) * 48, my - math.cos(rad) * 48 + 9), "%s m" % Lstr)
    b += tx((vP0[0] - 16, (vP0[1] + v((0, 0))[1]) / 2 + 9), "%s m" % h0, "end")
    b += tx((vT[0] + 16, (vT[1] + vG[1]) / 2 + 9), "? m", "start")
    stem = ("一條{n}長 {L} 公尺，下端固定在離水平地面 {h} 公尺高的{b}上，與水平面夾角 {t}°（上端較高）。"
            "已知 sin {t}° ≈ {s}，cos {t}° ≈ {c}，tan {t}° ≈ {tn}。以這些近似值計算，"
            "{n}上端離地面的高度為多少公尺？四捨五入到小數第一位。").format(
        n=name, L=Lstr, h=h0, b=base, t=th, s=sn, c=cs, tn=tn)
    steps = ["上端比下端高 L·sin θ = %s × %s。" % (Lstr, sn),
             "離地高度 = %s + %s × %s = %s（四捨五入前）。" % (h0, Lstr, sn, str(Decimal(Lstr) * Decimal(sn) + Decimal(h0))),
             "四捨五入到小數第一位：%s 公尺。" % str(ans)]
    table = {"headers": ["角度", "sin", "cos", "tan"], "rows": [["%d°" % th, sn, cs, tn]]}
    return P("14_b06", seed, stem, "number", str(ans),
             {"長度(公尺)": Lstr, "下端離地(公尺)": h0, "與水平夾角(度)": th, "sin": sn, "cos": cs, "tan": tn},
             steps, diagram=v.doc(b), table=table)


# ---------------- 14_b07 ----------------
def g_14_b07(r, seed):
    d = r.randint(2, 9)
    sx = r.choice([1, -1])
    s3 = math.sqrt(3)
    B0, C0, A0 = (0, 0), (sx * d, 0), (0, d * s3)
    v = V([A0, B0, C0])
    vA, vB, vC = v(A0), v(B0), v(C0)
    ce = cen([vA, vB, vC])
    b = poly([vA, vB, vC], w=4) + ra(vB, vC, vA)
    b += lab(vA, ce, "A") + lab(vB, ce, "B") + lab(vC, ce, "C")
    b += lab(((vA[0] + vC[0]) / 2, (vA[1] + vC[1]) / 2), ce, "%d" % (2 * d), 44)
    b += arc(vA, vB, vC, 60) + tx(bis(vA, vB, vC, 130), "30°")
    b += arc(vC, vB, vA, 50) + tx(bis(vC, vB, vA, 95), "60°")
    area = expr([(Fraction(d * d, 2), 3)])
    per = expr([(3 * d, 1), (d, 3)])
    fields = [{"key": "area", "label": "面積（平方單位，最簡根式，如 3*sqrt(3)/2）", "mode": "expression"},
              {"key": "perimeter", "label": "周長（最簡根式，如 6+2*sqrt(3)）", "mode": "expression"}]
    stem = "直角三角形 ABC 中，∠B = 90°，∠A = 30°，∠C = 60°，斜邊 AC = %d。求面積與周長（精確值）。" % (2 * d)
    steps = ["30°-60°-90° 邊長比 1 : √3 : 2，斜邊 %d，故 BC = %d，AB = %d√3。" % (2 * d, d, d),
             "面積 = ½ × %d × %d√3 = %s。" % (d, d, area), "周長 = %d + %d + %d√3 = %s。" % (2 * d, d, d, per)]
    return P("14_b07", seed, stem, "multi_field", {"area": area, "perimeter": per},
             {"∠B": 90, "∠A": 30, "∠C": 60, "AC": 2 * d}, steps, fields=fields, diagram=v.doc(b))


# ---------------- 14_b08 ----------------
def g_14_b08(r, seed):
    h = r.randint(2, 12)
    aB = r.choice([45, 30])
    aC = 75 - aB
    sd = r.choice([1, -1])
    s3 = math.sqrt(3)
    dist = lambda a: h if a == 45 else h * s3
    B0, C0, A0, D0 = (-sd * dist(aB), 0), (sd * dist(aC), 0), (0, h), (0, 0)
    v = V([A0, B0, C0, D0])
    vA, vB, vC, vD = v(A0), v(B0), v(C0), v(D0)
    ce = cen([vA, vB, vC])
    b = poly([vA, vB, vC], w=4) + ln(vA, vD, 3, True) + ra(vD, vB, vA)
    b += lab(vA, ce, "A") + lab(vB, ce, "B") + lab(vC, ce, "C") + tx((vD[0], vD[1] + 44), "D")
    b += tx((vD[0] + 16, (vA[1] + vD[1]) / 2 + 9), str(h), "start")
    for vt, p1, ang in ((vB, vC, aB), (vC, vB, aC)):
        R = 90 if ang == 45 else 130
        b += arc(vt, p1, vA, 50) + tx(bis(vt, p1, vA, R), "%d°" % ang)
    ans = expr([(3 * h, 1), (h, 2), (h, 3)])
    stem = ("△ABC 中，AD ⊥ BC 於 D（D 在 BC 上），AD = {h}，∠B = {aB}°，∠C = {aC}°。"
            "求△ABC 的周長（最簡根式，如 12+4*sqrt(2)+4*sqrt(3)）。").format(h=h, aB=aB, aC=aC)
    big, small = ("B", "C") if aB == 45 else ("C", "B")
    steps = ["45° 的直角三角形：另一股 = %d，斜邊 = %d√2。" % (h, h), "30° 的直角三角形：對邊 %d，另一股 = %d√3，斜邊 = %d。" % (h, h, 2 * h),
             "BC = %d + %d√3；周長 = %d√2 + %d + %d + %d√3 = %s。" % (h, h, h, 2 * h, h, h, ans)]
    return P("14_b08", seed, stem, "expression", ans, {"AD": h, "∠B": aB, "∠C": aC, "AD⊥BC": True}, steps,
             diagram=v.doc(b))


# ---------------- 14_m01 ----------------
def g_14_m01(r, seed):
    H = r.choice([6, 8, 9, 10, 12])
    cand = [Fraction(x, 10) for x in (12, 15, 16, 18, 20, 24)]
    h = r.choice([c for c in cand if c * 2 < H])
    k = r.randint(2, 4)
    D = H * k
    y = h * k
    s2 = h * y / (H - h)
    x = D - y
    flip = r.random() < 0.5
    X = (lambda t: D - t) if flip else (lambda t: t)
    hf, Hf = float(h), float(H)
    xp, xe2 = X(float(x)), X(float(x - s2))
    v = V([(-0.8, 0), (D + 0.8, 0), (0, Hf), (D, Hf)], mb=200)
    z = v((0, 0))[1]
    b = ln(v((-0.8, 0)), v((D + 0.8, 0)), 4)
    b += ln(v((xp, 0)), v((X(D), 0)), 10, col="#999") + ln(v((xp, 0)), v((xe2, 0)), 10, col="#bbb")
    b += ln(v((X(0), 0)), v((X(0), Hf)), 7) + ln(v((X(D), 0)), v((X(D), Hf)), 7)
    b += ln(v((xp, 0)), v((xp, hf)), 6)
    b += ln(v((X(0), Hf)), v((X(D), 0)), 3, True) + ln(v((X(D), Hf)), v((xe2, 0)), 3, True)
    b += dot(v((X(0), Hf)), 8) + dot(v((X(D), Hf)), 8)
    b += tx((v((X(0), 0))[0], z + 44), "甲") + tx((v((X(D), 0))[0], z + 44), "乙")
    left_is_a = not flip
    for pos, is_a in ((0, left_is_a), (D, not left_is_a)):
        pass
    lx = v((0, Hf / 2))
    rx = v((D, Hf / 2))
    b += tx((lx[0] - 18, lx[1] + 9), "%s m" % dec(H), "end") + tx((rx[0] + 18, rx[1] + 9), "%s m" % dec(H), "start")
    pp = v((xp, hf / 2))
    b += tx((pp[0] + 16, pp[1] + 9), "%s m" % dec(h), "start")
    b += hdim(v((0, 0))[0], v((D, 0))[0], z + 100, "%d m" % D)
    fields = [{"key": "dist", "label": "人到乙燈底部的距離（公尺，整數或最簡分數）", "mode": "number"},
              {"key": "shadow", "label": "乙燈照出的人影長度（公尺，整數或最簡分數）", "mode": "number"}]
    stem = ("甲、乙兩盞路燈等高，燈高皆 {H} 公尺，相距 {D} 公尺。身高 {h} 公尺的人站在兩燈之間，"
            "燈與人皆垂直於水平地面且三者在同一直線上。甲燈照出的人影，影子末端恰好在乙燈底部。"
            "求 (1) 人到乙燈底部的距離，(2) 乙燈照出的人影長度。").format(H=dec(H), D=D, h=dec(h))
    steps = ["甲燈：燈高 %s 對應 %d，人高 %s 對應人到乙燈距離 y：y = %s×%d÷%s = %s。" % (dec(H), D, dec(h), dec(h), D, dec(H), fs(y)),
             "乙燈：設影長 s，(%s)/(%s) = s/(y+s) 的相似關係，得 s = h·y ÷ (H−h)。" % (dec(h), dec(H)),
             "s = %s × %s ÷ %s = %s。" % (dec(h), fs(y), dec(H - h), fs(s2))]
    return P("14_m01", seed, stem, "multi_field", {"dist": fs(y), "shadow": fs(s2)},
             {"燈高(公尺)": dec(H), "兩燈距離(公尺)": D, "人高(公尺)": dec(h), "條件": "甲燈的人影末端在乙燈底部"},
             steps, fields=fields, diagram=v.doc(b))


# ---------------- 14_m02 ----------------
def g_14_m02(r, seed):
    n = r.randint(2, 12)
    dd = n / math.sqrt(2)
    sx = r.choice([1, -1])
    Dp, Bp, Cp, Ap = (-sx * dd, 0), (0, 0), (sx * dd * (math.sqrt(3) - 1), 0), (-sx * dd, dd)
    v = V([Ap, Dp, Cp, Bp])
    vA, vB, vC, vD = v(Ap), v(Bp), v(Cp), v(Dp)
    ce = cen([vA, vB, vC, vD])
    b = poly([vA, vB, vC], w=4) + ln(vD, vB, 3, True) + ln(vA, vD, 3, True) + ra(vD, vA, vB)
    b += lab(vA, ce, "A") + tx((vB[0], vB[1] + 44), "B") + tx((vD[0], vD[1] + 44), "D") + lab(vC, ce, "C")
    b += tx(((vA[0] + vB[0]) / 2 - sx * 38, (vA[1] + vB[1]) / 2 + 9), str(n))
    b += arc(vB, vA, vC, 50) + tx(bis(vB, vA, vC, 80), "135°")
    b += arc(vC, vB, vA, 50) + tx(bis(vC, vB, vA, 130), "30°")
    k2 = n * n
    ans = expr([(Fraction(k2, 4), 3), (Fraction(-k2, 4), 1)])
    stem = ("△ABC 中，∠B = 135°，∠C = 30°，AB = {n}。自 A 作 BC 延長線的垂線，垂足為 D（B 在 D 與 C 之間）。"
            "求△ABC 面積（最簡根式，如 -9/4+9*sqrt(3)/4）。").format(n=n)
    steps = ["∠ABD = 45°，△ABD 為 45°-45°-90°：AD = BD = %d√2/2。" % n,
             "△ADC 中 ∠C = 30°：DC = √3·AD。BC = DC − BD = AD(√3 − 1)。",
             "面積 = ½ × BC × AD = ½ × AD²(√3 − 1) = %d²(√3−1)/4 = %s。" % (n, ans)]
    return P("14_m02", seed, stem, "expression", ans, {"∠B": 135, "∠C": 30, "AB": n, "AD⊥BC延長線於D": True},
             steps, diagram=v.doc(b))


# ---------------- ch1_c05 ----------------
def g_ch1_c05(r, seed):
    while True:
        p = r.randint(1, 9)
        q = r.randint(1, 9)
        if p != q and math.gcd(p, q) == 1:
            break
    true = r.random() < 0.5
    if true:
        a, b = p * p, q * q
    else:
        a, b = r.choice([(p, q), (q * q, p * p)])
    stem = ("△ABC ∼ △DEF，AB 與 DE 為對應邊，且 AB:DE = {p}:{q}。判斷敘述："
            "「△ABC 與△DEF 的面積比為 {a}:{b}」是否正確？").format(p=p, q=q, a=a, b=b)
    steps = ["相似三角形面積比 = 對應邊比的平方。", "正確面積比 = %d²:%d² = %d:%d。" % (p, q, p * p, q * q),
             "敘述的面積比為 %d:%d，故%s。" % (a, b, "正確" if true else "錯誤")]
    choices = [{"label": "A", "text": "正確"}, {"label": "B", "text": "錯誤"}]
    return P("ch1_c05", seed, stem, "yes_no", "A" if true else "B",
             {"AB:DE": "%d:%d" % (p, q), "敘述面積比": "%d:%d" % (a, b)}, steps, choices=choices)


# ---------------- ch1_k03 ----------------
def g_ch1_k03(r, seed):
    e = Fraction(r.choice([14, 15, 16, 17, 18]), 10)
    a = r.randint(2, 8)
    dd = Fraction(r.choice([2, 3, 4, 5, 6, 8, 10]), 10)
    top = min(36, 14 * a)
    cands = [b for b in range(a + 4, top + 1) if (dd * b / a).denominator == 1]
    b = r.choice(cands) if cands and r.random() < 0.7 else r.randint(a + 4, top)
    extra = dd * b / a
    total = e + extra
    ef, df, Hf = float(e), float(dd), float(total)
    obj = r.choice(["旗桿", "大樓", "電塔", "大樹"])
    v = V([(-0.5, 0), (b + 0.8, 0), (0, ef), (a, ef + df), (b, Hf)], H=720, mb=240, mr=150)
    gy = v((0, 0))[1]
    pe, pT, pB = v((0, ef)), v((a, ef + df)), v((b, Hf))
    bd = ln(v((-0.5, 0)), v((b + 0.8, 0)), 4) + ln(v((0, 0)), pe, 5) + dot(pe, 8, "#fff")
    bd += ln(v((a, 0)), pT, 5) + ln(v((b, 0)), pB, 8)
    bd += ln(pe, v((b, ef)), 2, True) + ln(pe, pB, 3, True)
    bd += tx((pe[0] - 16, pe[1] + 9), "%s m" % dec(e), "end") + tx((pB[0] + 16, pB[1] + 9), "? m", "start")
    bd += tx((30, 56), "桿頂高於眼睛 %s m" % dec(dd), "start")
    bd += hdim(v((0, 0))[0], v((a, 0))[0], gy + 60, "%d m" % a)
    bd += hdim(v((0, 0))[0], v((b, 0))[0], gy + 170, "%d m" % b)
    stem = ("觀察者眼睛離地 {e} 公尺，站在水平地面上。他前方水平距離 {a} 公尺處豎立一根標竿，竿頂比他的眼睛高 {d} 公尺。"
            "沿視線看去，眼睛、竿頂與{o}頂端恰在同一直線上；{o}底部與他的水平距離為 {b} 公尺。標竿與{o}皆垂直地面。"
            "求{o}的高度（公尺）。答案以整數或最簡分數表示。").format(e=dec(e), a=a, d=dec(dd), b=b, o=obj)
    steps = ["以眼睛為頂點，標竿與%s形成的兩個直角三角形相似。" % obj, "高出眼睛的部分 x：%s : %d = x : %d，x = %s。" % (dec(dd), a, b, fs(extra)),
             "高度 = %s + %s = %s 公尺。" % (dec(e), fs(extra), fs(total))]
    return P("ch1_k03", seed, stem, "number", fs(total),
             {"眼高(公尺)": dec(e), "到標竿水平距離(公尺)": a, "竿頂高於眼睛(公尺)": dec(dd), "到目標水平距離(公尺)": b},
             steps, diagram=v.doc(bd))


# ---------------- ch1_k05 ----------------
TRI_K5 = [(3, 4, 5), (6, 8, 10), (5, 12, 13), (8, 15, 17), (12, 16, 20), (9, 12, 15), (15, 20, 25), (7, 24, 25), (20, 21, 29)]


def g_ch1_k05(r, seed):
    p, q, c = r.choice(TRI_K5)
    if r.random() < 0.5:
        p, q = q, p
    sx = r.choice([1, -1])
    B0, A0, C0 = (0, 0), (0, p), (sx * q, 0)
    D0, F0, E0 = (sx * q / 2.0, 0), (0, p / 2.0), (sx * q / 2.0, p / 2.0)
    v = V([A0, B0, C0])
    vA, vB, vC, vD, vE, vF = [v(t) for t in (A0, B0, C0, D0, E0, F0)]
    ce = cen([vA, vB, vC])
    b = poly([vA, vB, vC], w=4) + poly([vD, vE, vF], col="#c33", w=4) + ra(vB, vC, vA)
    for pt, s in ((vA, "A"), (vB, "B"), (vC, "C"), (vD, "D"), (vE, "E"), (vF, "F")):
        b += lab(pt, ce, s)
    b += tx((30, 56), "AB=%d  BC=%d" % (p, q), "start")
    area, per = Fraction(p * q, 8), Fraction(p + q + c, 2)
    fields = [{"key": "area", "label": "△DEF 面積（平方單位，整數或最簡分數）", "mode": "number"},
              {"key": "perimeter", "label": "△DEF 周長（單位，整數或最簡分數）", "mode": "number"}]
    stem = ("直角三角形 ABC 中，∠B = 90°，AB = {p}，BC = {q}。D、E、F 分別為 BC、CA、AB 的中點。"
            "求△DEF 的面積與周長。").format(p=p, q=q)
    steps = ["AC = √(%d²+%d²) = %d。" % (p, q, c), "△DEF ∼ △ABC，相似比 1:2，面積比 1:4：面積 = ½×%d×%d÷4 = %s。" % (p, q, fs(area)),
             "周長 = (%d+%d+%d)÷2 = %s。" % (p, q, c, fs(per))]
    return P("ch1_k05", seed, stem, "multi_field", {"area": fs(area), "perimeter": fs(per)},
             {"AB": p, "BC": q, "∠B": 90, "D,E,F": "BC,CA,AB的中點"}, steps, fields=fields, diagram=v.doc(b))


# ---------------- ch1_k06 ----------------
def g_ch1_k06(r, seed):
    t = r.randint(3, 18)
    sx = r.choice([1, -1])
    s3 = math.sqrt(3)
    B0, C0, A0 = (0, 0), (sx * t, 0), (0, t * s3)
    D0, E0 = (0, t * s3 / 3), (sx * 2 * t / 3.0, t * s3 / 3)
    v = V([A0, B0, C0])
    vA, vB, vC, vD, vE = [v(q) for q in (A0, B0, C0, D0, E0)]
    ce = cen([vA, vB, vC])
    b = poly([vA, vB, vC], w=4) + ln(vC, vD, 3) + ln(vD, vE, 3) + ra(vB, vC, vA)
    for pt, s in ((vA, "A"), (vB, "B"), (vC, "C"), (vD, "D"), (vE, "E")):
        b += lab(pt, ce, s)
    b += arc(vC, vB, vD, 50) + arc(vC, vD, vA, 64)
    b += tx((vC[0] - sx * 75, vC[1] + 46), "60°") + tx(((vB[0] + vC[0]) / 2, vB[1] + 46), str(t))
    ans = Fraction(2 * t, 3)
    stem = ("△ABC 中，∠B = 90°，∠C = 60°，BC = {t}。CD 平分 ∠ACB 並交 AB 於 D，E 在 AC 上且 DE ∥ BC。"
            "求 DE 的長度。答案以整數或最簡分數表示。").format(t=t)
    steps = ["∠BCD = 30°，BD = BC·tan30° = %d√3/3；AB = BC·tan60° = %d√3。" % (t, t),
             "AD = AB − BD = 2·%d√3/3，AD:AB = 2:3。" % t, "DE ∥ BC ⇒ △ADE ∼ △ABC，DE = (2/3)×%d = %s。" % (t, fs(ans))]
    return P("ch1_k06", seed, stem, "number", fs(ans), {"∠B": 90, "∠C": 60, "BC": t, "CD": "∠ACB的角平分線", "DE∥BC": True},
             steps, diagram=v.doc(b))


# ---------------- ch1_e01 ----------------
def g_ch1_e01(r, seed):
    S = r.choice(list(range(12, 49, 2)))
    u = r.randint(1, S)
    T = S // 2 + u
    ans = Fraction(u * u, T)
    L = math.sqrt(2.0 * T)
    hg, Hg = S / L, 2.0 * T / L
    ex = L * r.uniform(0.3, 0.7)
    rr = hg / Hg
    A0, B0, E0 = (0, 0), (L, 0), (ex, Hg)
    F0 = (ex * rr, hg)
    G0 = (L + (ex - L) * rr, hg)
    D0 = (F0[0] - L * rr / 2, hg)
    C0 = (D0[0] + L, hg)
    v = V([A0, B0, E0, D0, C0], H=720, mt=130, mb=130)
    vA, vB, vC, vD, vE, vF, vG = [v(q) for q in (A0, B0, C0, D0, E0, F0, G0)]
    ce = cen([vA, vB, vE])
    b = poly([vA, vB, vC, vD], w=4) + ln(vA, vE, 3) + ln(vB, vE, 3) + dot(vF, 5) + dot(vG, 5)
    b += lab(vA, ce, "A") + lab(vB, ce, "B") + lab(vC, ce, "C") + lab(vD, ce, "D") + lab(vE, ce, "E")
    b += tx((vF[0] - 26, vF[1] - 14), "F") + tx((vG[0] + 26, vG[1] - 14), "G")
    stem = ("平行四邊形 ABCD 中 AB ∥ DC，面積為 {S} 平方公分。E 在直線 DC 上方，△EAB 面積為 {T} 平方公分，"
            "EA、EB 分別交 DC 於 F、G。求△EFG 的面積（平方公分）。答案以整數或最簡分數表示。").format(S=S, T=T)
    steps = ["設 AB 上的高：平行四邊形高 h，△EAB 高 H。S = AB·h，T = ½AB·H ⇒ h/H = S/(2T) = %s。" % fs(Fraction(S, 2 * T)),
             "△EFG ∼ △EAB（FG ∥ AB），相似比 (H−h)/H = 1 − S/(2T) = %s。" % fs(1 - Fraction(S, 2 * T)),
             "面積 = T × (相似比)² = (T − S/2)²/T = %d²/%d = %s。" % (u, T, fs(ans))]
    return P("ch1_e01", seed, stem, "number", fs(ans),
             {"平行四邊形ABCD面積": S, "△EAB面積": T, "F,G": "EA、EB與DC的交點", "AB∥DC": True},
             steps, diagram=v.doc(b))


# ---------------- ch1_l02 ----------------
def g_ch1_l02(r, seed):
    s = r.choice([Fraction(1, 5), Fraction(1, 4), Fraction(3, 10), Fraction(2, 5), Fraction(1, 2), Fraction(3, 5)])
    m = r.choice([3, 4, 5, 6, 8])
    l = s * m
    cands = [d for d in range(m - 1, 25) if d % (m - 1) == 0]
    d = r.choice(cands) if r.random() < 0.75 else r.randint(3, 16)
    x = Fraction(d, m - 1)
    sm, lg = r.choice([("小盆栽", "路燈柱"), ("玩具人偶", "大樹"), ("模型旗桿", "電線桿"), ("小石柱", "涼亭柱")])
    xf, sf, lf = float(x), float(s), float(l)
    v = V([(-0.6, 0), (xf + d + 1.2, 0), (xf, sf), (xf + d, lf)], mb=200, mr=150)
    z = v((0, 0))[1]
    pO, pS, pL = v((0, 0)), v((xf, sf)), v((xf + d, lf))
    b = ln(v((-0.6, 0)), v((xf + d + 1.2, 0)), 4) + ln(v((xf, 0)), pS, 7) + ln(v((xf + d, 0)), pL, 7)
    b += ln(pO, pL, 3, True) + dot(pO, 9, "#fff")
    b += tx((pO[0], z + 44), "相機")
    b += tx((pS[0] + 16, (pS[1] + z) / 2 + 9), "%s m" % dec(s), "start")
    b += tx((pL[0] + 16, (pL[1] + z) / 2 + 9), "%s m" % dec(l), "start")
    b += hdim(v((xf, 0))[0], v((xf + d, 0))[0], z + 80, "%d m" % d)
    stem = ("相機鏡頭貼近水平地面，與{a}、{b}的底部排在同一條水平直線上，兩物皆垂直地面。{a}高 {s} 公尺，{b}高 {l} 公尺，"
            "兩物底部相距 {d} 公尺（{b}較遠）。從鏡頭看去，兩物頂端恰在同一條視線上。求相機到{a}底部的水平距離（公尺）。"
            "答案以整數或最簡分數表示。").format(a=sm, b=lg, s=dec(s), l=dec(l), d=d)
    steps = ["設相機到%s距離為 x，兩直角三角形（以鏡頭為頂點）相似。" % sm, "%s : x = %s : (x + %d)。" % (dec(s), dec(l), d),
             "x = %s×%d ÷ (%s − %s) = %s 公尺。" % (dec(s), d, dec(l), dec(s), fs(x))]
    return P("ch1_l02", seed, stem, "number", fs(x),
             {"小物高(公尺)": dec(s), "大物高(公尺)": dec(l), "兩物底距(公尺)": d, "相機高度": "貼地(0)"},
             steps, diagram=v.doc(b))


GEN = {
    "14_b01": g_14_b01, "14_b02": g_14_b02, "14_b03": g_14_b03, "14_b04": g_14_b04,
    "14_b05": g_14_b05, "14_b06": g_14_b06, "14_b07": g_14_b07, "14_b08": g_14_b08,
    "14_m01": g_14_m01, "14_m02": g_14_m02, "ch1_c05": g_ch1_c05, "ch1_k03": g_ch1_k03,
    "ch1_k05": g_ch1_k05, "ch1_k06": g_ch1_k06, "ch1_e01": g_ch1_e01, "ch1_l02": g_ch1_l02,
}


def generate(kind, seed):
    if kind not in GEN:
        raise ValueError("unknown kind: %s" % (kind,))
    r = random.Random("%s|%s" % (kind, seed))
    return GEN[kind](r, seed)