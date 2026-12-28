import random, math
from fractions import Fraction


def fs(v):
    v = Fraction(v)
    return str(v.numerator) if v.denominator == 1 else "%d/%d" % (v.numerator, v.denominator)


def rad(c, r):
    c = Fraction(c)
    if c == 0:
        return "0"
    if r == 1:
        return fs(c)
    n, d = c.numerator, c.denominator
    sg = "-" if n < 0 else ""
    n = abs(n)
    s = sg + (str(n) if n != 1 else "") + "√" + str(r)
    return s + ("/" + str(d) if d != 1 else "")


# ---------------- SVG helpers ----------------
def _f(v):
    return "%.1f" % v


def ln(p, q, col="#222", w=3, dash=None):
    d = ' stroke-dasharray="%s"' % dash if dash else ""
    return '<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%d"%s/>' % (
        _f(p[0]), _f(p[1]), _f(q[0]), _f(q[1]), col, w, d)


def pg(pts, fill="none", col="#222", w=3):
    return '<polygon points="%s" fill="%s" stroke="%s" stroke-width="%d"/>' % (
        " ".join(_f(x) + "," + _f(y) for x, y in pts), fill, col, w)


def pl(pts, col="#222", w=3):
    return '<polyline points="%s" fill="none" stroke="%s" stroke-width="%d"/>' % (
        " ".join(_f(x) + "," + _f(y) for x, y in pts), col, w)


def tx(p, s, anchor="middle", col="#000"):
    return '<text x="%s" y="%s" font-size="28" text-anchor="%s" fill="%s" font-family="sans-serif">%s</text>' % (
        _f(p[0]), _f(p[1] + 10), anchor, col, s)


def dot(p, r=5, col="#222"):
    return '<circle cx="%s" cy="%s" r="%d" fill="%s"/>' % (_f(p[0]), _f(p[1]), r, col)


def frame(W, H, items):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">'
            '<rect x="0" y="0" width="%d" height="%d" fill="#fff"/>' % (W, H, W, H, W, H)
            + "".join(items) + "</svg>")


def mapper(pts, W, H, mx=80, my=80, ox=0, oy=0, maxsc=None):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    sc = min((W - 2 * mx) / max(x1 - x0, 1e-9), (H - 2 * my) / max(y1 - y0, 1e-9))
    if maxsc:
        sc = min(sc, maxsc)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2

    def f(p):
        return (ox + W / 2 + (p[0] - cx) * sc, oy + H / 2 - (p[1] - cy) * sc)
    return f, sc


def cen(ps):
    return (sum(p[0] for p in ps) / len(ps), sum(p[1] for p in ps) / len(ps))


def unit(p, q):
    dx, dy = q[0] - p[0], q[1] - p[1]
    n = math.hypot(dx, dy) or 1
    return dx / n, dy / n


def out(p, c, d=30):
    u = unit(c, p)
    return (p[0] + u[0] * d, p[1] + u[1] * d)


def toward(p, c, d):
    u = unit(p, c)
    return (p[0] + u[0] * d, p[1] + u[1] * d)


def mid(p, q):
    return ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)


def ramark(v, p, q, s=22):
    u = unit(v, p)
    w = unit(v, q)
    a = (v[0] + u[0] * s, v[1] + u[1] * s)
    b = (a[0] + w[0] * s, a[1] + w[1] * s)
    c = (v[0] + w[0] * s, v[1] + w[1] * s)
    return pl([a, b, c], "#c00", 2)


def tick(p, q, L=12):
    m = mid(p, q)
    u = unit(p, q)
    return ln((m[0] - u[1] * L, m[1] + u[0] * L), (m[0] + u[1] * L, m[1] - u[0] * L), "#c00", 3)


def inter(p1, p2, p3, p4):
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    x4, y4 = p4
    d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / d
    return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))


def par(a, b, deg):
    t = math.radians(deg)
    A = (0.0, 0.0)
    B = (float(a), 0.0)
    D = (b * math.cos(t), b * math.sin(t))
    C = (B[0] + D[0], B[1] + D[1])
    return A, B, C, D


def par_base(a, b, deg, W=800, H=460, mx=140, my=100, diag=False, names="ABCD"):
    A, B, C, D = par(a, b, deg)
    f, sc = mapper([A, B, C, D], W, H, mx, my)
    P = [f(p) for p in (A, B, C, D)]
    c = cen(P)
    it = [pg(P)]
    if diag:
        it += [ln(P[0], P[2]), ln(P[1], P[3]), tx((c[0] + 20, c[1] - 24), "O")]
    for nm, p in zip(names, P):
        it.append(tx(out(p, c, 28), nm))
    return it, P, c


YN = [{"label": "A", "text": "正確"}, {"label": "B", "text": "錯誤"}]


def R(stem, mode, ans, givens, steps, fields=None, choices=None, diagram=None):
    return dict(stem=stem, answer_mode=mode, answer=ans, givens=givens, reference_steps=steps,
                fields=fields, choices=choices, diagram=diagram, table_data=None)


def lin(a, b, c):
    s = ""
    for co, v in ((a, "x"), (b, "y")):
        if co == 0:
            continue
        t = ("" if abs(co) == 1 else str(abs(co))) + v
        s += (("-" if co < 0 else "") + t) if not s else (("-" if co < 0 else "+") + t)
    if c != 0 or not s:
        s += str(c) if not s else (("+" if c > 0 else "-") + str(abs(c)))
    return s


def shuffled_choices(r, texts, correct_idx):
    order = list(range(len(texts)))
    r.shuffle(order)
    ch = [{"label": "ABCDEF"[i], "text": texts[j]} for i, j in enumerate(order)]
    return ch, "ABCDEF"[order.index(correct_idx)]


# ---------------- 42_b01 ----------------
def g_42_b01(r):
    while True:
        x = r.randint(4, 28)
        y = r.randint(3, 24)
        co = [r.randint(-3, 5) for _ in range(8)]
        Av = r.randint(40, 140)
        if Av == 90:
            continue
        tg = [Av, 180 - Av, Av, 180 - Av]
        cs = [tg[i] - co[2 * i] * x - co[2 * i + 1] * y for i in range(4)]
        if any(abs(c) > 80 for c in cs):
            continue
        if any(co[2 * i] == 0 and co[2 * i + 1] == 0 for i in range(4)):
            continue
        if all(co[2 * i] == 0 for i in range(4)) or all(co[2 * i + 1] == 0 for i in range(4)):
            continue
        det = (co[0] - co[4]) * (co[1] + co[3]) - (co[1] - co[5]) * (co[0] + co[2])
        if det == 0:
            continue
        break
    ex = ["(%s)°" % lin(co[2 * i], co[2 * i + 1], cs[i]) for i in range(4)]
    A, B, C, D = par(4.6, 2.8, Av)
    f, sc = mapper([A, B, C, D], 1000, 520, 260, 110)
    P = [f(p) for p in (A, B, C, D)]
    c = cen(P)
    it = [pg(P)]
    for nm, p, e in zip("ABCD", P, ex):
        o = out(p, c, 24)
        it.append(tx(o, "%s %s" % (nm, e), "start" if p[0] >= c[0] else "end"))
    stem = "平行四邊形 ABCD 中，∠A=%s，∠B=%s，∠C=%s，∠D=%s，其中 x、y 為正整數。求 x、y 的值。" % tuple(ex)
    steps = ["對角相等：∠A=∠C，∠B=∠D。", "鄰角互補：∠A+∠B=180°。", "解聯立方程式得 x=%d，y=%d。" % (x, y)]
    return R(stem, "multi_field", {"x": str(x), "y": str(y)},
             {"angles": {"A": ex[0], "B": ex[1], "C": ex[2], "D": ex[3]}, "x_y_positive_integers": True},
             steps, fields=[{"key": "x", "label": "x", "mode": "number"}, {"key": "y", "label": "y", "mode": "number"}],
             diagram=frame(1000, 520, it))


# ---------------- cube construction (b02 / m02) ----------------
def _cube(r, names):
    while True:
        al = r.randint(95, 140)
        be = r.randint(95, 140)
        ga = 360 - al - be
        if 85 <= ga <= 165 and 90 not in (al, be, ga):
            break
    th0 = r.randint(10, 80)
    ths = [th0, th0 + al, th0 + al + be]
    ls = [r.choice([2.0, 2.3, 2.6, 2.9]) for _ in range(3)]
    X = [(l * math.cos(math.radians(t)), l * math.sin(math.radians(t))) for l, t in zip(ls, ths)]
    Y12 = (X[0][0] + X[1][0], X[0][1] + X[1][1])
    Y23 = (X[1][0] + X[2][0], X[1][1] + X[2][1])
    Y31 = (X[2][0] + X[0][0], X[2][1] + X[0][1])
    pts = [(0.0, 0.0)] + X + [Y12, Y23, Y31]
    f, sc = mapper(pts, 900, 700, 110, 90)
    S = [f(p) for p in pts]
    fills = ["#e8f1fb", "#eaf6e8", "#fdf1e0"]
    it = [pg([S[0], S[1], S[4], S[2]], fills[0]), pg([S[0], S[2], S[5], S[3]], fills[1]),
          pg([S[0], S[3], S[6], S[1]], fills[2])]
    O = S[0]
    for i in range(1, 7):
        it.append(tx(out(S[i], O, 30), names[i]))
    gm = math.radians(ths[2] + ga / 2)
    it.append(tx((O[0] + 34 * math.cos(gm), O[1] - 34 * math.sin(gm)), names[0]))
    return al, be, ga, ths, S, it


def g_42_b02(r):
    nm = ["O", "A", "B", "C", "D", "E", "F"]
    al, be, ga, ths, S, it = _cube(r, nm)
    O = S[0]
    for t, v in ((ths[0] + al / 2, al), (ths[1] + be / 2, be)):
        m = math.radians(t)
        it.append(tx((O[0] + 72 * math.cos(m), O[1] - 72 * math.sin(m)), "%d°" % v))
    stem = ("如圖，三個平行四邊形 OADB、OBEC、OCFA 共用頂點 O 且兩兩共用一邊，並在 O 點周圍不重疊地拼合。"
            "已知 ∠AOB=%d°，∠BOC=%d°。求 ∠COA 與 ∠OAF 的度數。" % (al, be))
    steps = ["O 點周角 360°：∠COA=360°-%d°-%d°=%d°。" % (al, be, ga),
             "平行四邊形 OCFA 中，∠COA 與 ∠OAF 為鄰角，互補：∠OAF=180°-%d°=%d°。" % (ga, 180 - ga)]
    return R(stem, "multi_field", {"COA": str(ga), "OAF": str(180 - ga)},
             {"parallelograms": ["OADB", "OBEC", "OCFA"], "AOB": al, "BOC": be, "around_O_total": 360},
             steps, fields=[{"key": "COA", "label": "∠COA（度）", "mode": "number"},
                            {"key": "OAF", "label": "∠OAF（度）", "mode": "number"}],
             diagram=frame(900, 700, it))


def g_42_m02(r):
    nm = ["O", "P", "Q", "R", "S", "T", "U"]
    al, be, ga, ths, S, it = _cube(r, nm)
    for idx, v in ((4, al), (5, be)):
        p = toward(S[idx], S[0], 64)
        it.append(tx(p, "%d°" % v))
    stem = ("如圖，平行四邊形 OPSQ、OQTR、ORUP 共用頂點 O，且在 O 點周圍不重疊地拼合。"
            "已知 ∠PSQ=%d°，∠QTR=%d°。求 ∠SQT 與 ∠OPU 的度數。" % (al, be))
    steps = ["平行四邊形對角相等：∠POQ=∠PSQ=%d°，∠QOR=∠QTR=%d°。" % (al, be),
             "周角：∠ROP=360°-%d°-%d°=%d°。" % (al, be, ga),
             "QS∥OP、QT∥OR，故 ∠SQT=∠POR=%d°。" % ga,
             "平行四邊形 ORUP 中鄰角互補：∠OPU=180°-%d°=%d°。" % (ga, 180 - ga)]
    return R(stem, "multi_field", {"SQT": str(ga), "OPU": str(180 - ga)},
             {"parallelograms": ["OPSQ", "OQTR", "ORUP"], "PSQ": al, "QTR": be},
             steps, fields=[{"key": "SQT", "label": "∠SQT（度）", "mode": "number"},
                            {"key": "OPU", "label": "∠OPU（度）", "mode": "number"}],
             diagram=frame(900, 700, it))


# ---------------- 42_b03 ----------------
def g_42_b03(r):
    p, q = r.choice([(1, 2), (2, 3), (3, 4), (2, 5), (3, 5), (4, 5), (5, 6), (3, 7), (4, 7)])
    d = r.randint(2, 12)
    a = Fraction(d * q, q - p)
    b = a * Fraction(p, q)
    per = 2 * (a + b)
    it, P, c = par_base(float(a / a * 4.8), float(b / a * 4.8), 65)
    stem = "平行四邊形 ABCD 中，AB 比 BC 長 %d cm，且 BC 的長度為 CD 的 %d/%d 倍。求平行四邊形 ABCD 的周長（cm）。" % (d, p, q)
    steps = ["CD=AB，設 AB=a，則 BC=(%d/%d)a。" % (p, q), "a-(%d/%d)a=%d，得 AB=%s，BC=%s。" % (p, q, d, fs(a), fs(b)),
             "周長=2(AB+BC)=%s。" % fs(per)]
    return R(stem, "number", fs(per), {"AB-BC": d, "BC/CD": "%d/%d" % (p, q), "unit": "cm"}, steps,
             diagram=frame(800, 460, it))


# ---------------- 42_b04 ----------------
TRI = [(3, 4, 5), (5, 12, 13), (6, 8, 10), (8, 15, 17), (9, 12, 15), (7, 24, 25), (12, 16, 20), (15, 20, 25), (20, 21, 29)]


def g_42_b04(r):
    m, n, s = r.choice(TRI)
    if r.random() < 0.5:
        m, n = n, m
    A, B, C, D = (-m, 0), (0, -n), (m, 0), (0, n)
    f, sc = mapper([A, B, C, D], 800, 450, 120, 40, 0, 120)
    S = [f(p) for p in (A, B, C, D)]
    O = f((0, 0))
    it = [tx((30, 40), "AC = %d" % (2 * m), "start"), tx((30, 80), "BD = %d" % (2 * n), "start"),
          pg(S), ln(S[0], S[2]), ln(S[1], S[3]), ramark(O, S[2], S[3], 20), tx((O[0] - 24, O[1] - 26), "O")]
    for nm, p in zip("ABCD", S):
        it.append(tx(out(p, O, 30), nm))
    stem = "平行四邊形 ABCD 的兩對角線 AC、BD 相交於 O，且 AC⊥BD，AC=%d，BD=%d。求 OA、AB、△AOB 面積與平行四邊形 ABCD 面積。" % (2 * m, 2 * n)
    ans = {"OA": str(m), "AB": str(s), "S_AOB": fs(Fraction(m * n, 2)), "S_ABCD": str(2 * m * n)}
    steps = ["對角線互相平分：OA=%d，OB=%d。" % (m, n), "直角三角形 AOB：AB=√(%d²+%d²)=%d。" % (m, n, s),
             "△AOB 面積=%d×%d÷2=%s。" % (m, n, fs(Fraction(m * n, 2))), "四個小三角形全等，面積共 4×%s=%d。" % (fs(Fraction(m * n, 2)), 2 * m * n)]
    return R(stem, "multi_field", ans, {"AC": 2 * m, "BD": 2 * n, "AC_perp_BD": True}, steps,
             fields=[{"key": "OA", "label": "OA", "mode": "number"}, {"key": "AB", "label": "AB", "mode": "number"},
                     {"key": "S_AOB", "label": "△AOB 面積", "mode": "number"},
                     {"key": "S_ABCD", "label": "平行四邊形 ABCD 面積", "mode": "number"}],
             diagram=frame(800, 570, it))


# ---------------- 42_b05 ----------------
def g_42_b05(r):
    k = r.choice([2, 3])
    S_ = ["AD = BC", "AB ∥ DC", r.choice(["∠A = ∠C", "∠B = ∠D"]), "AO = CO（O 為對角線 AC、BD 的交點）"]
    N_ = [r.choice(["AB = DC", "∠B = ∠C", "AC = BD"]), "AC ⊥ BD", "∠A = ∠B", "AB = AD"]
    suff = r.sample(S_, k)
    non = r.sample(N_, 5 - k)
    allc = [(t, True) for t in suff] + [(t, False) for t in non]
    r.shuffle(allc)
    ch = [{"label": "ABCDE"[i], "text": t} for i, (t, _) in enumerate(allc)]
    ans = "".join("ABCDE"[i] for i, (_, s) in enumerate(allc) if s)
    A = (r.uniform(0.6, 1.3), 3.0)
    D = (r.uniform(4.2, 5.0), 3.0)
    B = (0.0, 0.0)
    C = (r.uniform(5.8, 6.6), 0.0)
    f, sc = mapper([A, B, C, D], 800, 460, 120, 100)
    P = [f(p) for p in (A, B, C, D)]
    c = cen(P)
    O = f(inter(A, C, B, D))
    it = [pg(P), ln(P[0], P[2]), ln(P[1], P[3]), tx((O[0], O[1] + 30), "O")]
    for nm, p in zip("ABCD", P):
        it.append(tx(out(p, c, 28), nm))
    stem = ("凸四邊形 ABCD（四個內角均小於 180°）中，AD ∥ BC，兩對角線 AC、BD 交於 O。"
            "下列哪些條件「單獨成立時」，可確定 ABCD 一定是平行四邊形？（多選，選出所有正確的選項）")
    steps = ["AD∥BC 已有一組對邊平行，再補：AD=BC，或 AB∥DC，或一組對角相等，或 AO=CO（由 AAS 得 △AOD≅△COB）皆可推得平行四邊形。",
             "AB=DC、∠B=∠C、AC=BD 可為等腰梯形；AC⊥BD、∠A=∠B、AB=AD 可為一般（直角）梯形，皆不能確定。"]
    return R(stem, "multi_choice", ans, {"AD_parallel_BC": True, "convex": True, "choices": {c_["label"]: c_["text"] for c_ in ch}},
             steps, choices=ch, diagram=frame(800, 460, it))


# ---------------- 42_b06 ----------------
def g_42_b06(r):
    th = r.choice([50, 55, 60, 65, 70, 75, 105, 110, 115, 120, 125])
    a = r.randint(4, 8)
    b = r.randint(3, 6)
    A, B, C, D = par(a, b, th)
    f, sc = mapper([A, B, C, D, (D[0] - 1.0, D[1]), (C[0] + 0.6, C[1])], 900, 500, 120, 100)
    PA, PB, PC, PD = [f(p) for p in (A, B, C, D)]
    c = cen([PA, PB, PC, PD])
    rr = a * sc
    ph = 0.22
    arc = '<path d="M %s %s A %s %s 0 0 1 %s %s" fill="none" stroke="#c00" stroke-width="3"/>' % (
        _f(PD[0] + rr * math.cos(ph)), _f(PD[1] - rr * math.sin(ph)), _f(rr), _f(rr),
        _f(PD[0] + rr * math.cos(ph)), _f(PD[1] + rr * math.sin(ph)))
    it = [ln((PD[0] - 70, PD[1]), (PC[0] + 60, PC[1]), "#06c", 3, "10,6"), tx((PC[0] + 85, PC[1]), "ℓ", "start", "#06c"),
          ln(PA, PB), ln(PA, PD), ln(PB, PC), ln(PD, PC), arc]
    for nm, p in (("A", PA), ("B", PB), ("C", PC), ("D", PD)):
        it.append(tx(out(p, c, 28), nm))
    it.append(tx(toward(PA, c, 80), "%d°" % th))
    it.append(tx((mid(PA, PB)[0], mid(PA, PB)[1] + 36), "%d" % a))
    it.append(tx(out(mid(PA, PD), c, 30), "%d" % b))
    stem = ("已知 ∠DAB=%d°，AB=%d，AD=%d（A、B、D 位置如圖）。作圖步驟：(1) 過 D 作直線 ℓ∥AB；"
            "(2) 以 D 為圓心、AB 長為半徑畫弧，交 ℓ 於直線 AD 的 B 同側之點 C；(3) 連接 BC。"
            "此作圖所得四邊形 ABCD 為平行四邊形，依據作圖直接得到的條件，應使用哪一個判別性質？" % (th, a, b))
    good = "一組對邊平行且相等"
    bad = ["兩組對邊分別相等", "對角線互相平分", "兩組對角分別相等", "一組對邊平行且另一組對邊相等"]
    texts = [good] + r.sample(bad, 3)
    ch, ans = shuffled_choices(r, texts, 0)
    steps = ["ℓ∥AB，故 DC∥AB。", "DC=AB（由作圖半徑）。", "一組對邊平行且相等，故 ABCD 為平行四邊形。"]
    return R(stem, "single_choice", ans, {"angle_DAB": th, "AB": a, "AD": b, "choices": {c_["label"]: c_["text"] for c_ in ch}},
             steps, choices=ch, diagram=frame(900, 500, it))


# ---------------- 42_m01 ----------------
def g_42_m01(r):
    b = r.randint(4, 9)
    c = r.randint(2, 6)
    a = b + c
    t = r.choice([55, 60, 65, 70])
    tr = math.radians(t)
    A = (0.0, 0.0)
    B = (float(a), 0.0)
    D = (b * math.cos(tr), b * math.sin(tr))
    C = (B[0] + D[0], B[1] + D[1])
    E = (D[0] + b, D[1])
    F = (B[0] + a / b * D[0], B[1] + a / b * D[1])
    f, sc = mapper([A, B, C, D, E, F], 1000, 520, 190, 90)
    S = {k: f(v) for k, v in zip("ABCDEF", (A, B, C, D, E, F))}
    cc = cen([S[k] for k in "ABCD"])
    it = [pg([S[k] for k in "ABCD"]), ln(S["A"], S["F"], "#06c", 3, "10,6")]
    for k in "ABCDEF":
        it.append(tx(out(S[k], cc, 28), k))
    it.append(tx(out(mid(S["A"], S["D"]), cc, 70), "AD=%d" % b, "end"))
    it.append(tx(out(mid(S["C"], S["F"]), cc, 20), "CF=%d" % c, "start"))
    stem = ("平行四邊形 ABCD 中，∠DAB 的角平分線交 CD 於 E，交 BC 的延長線於 F。已知 AD=%d，CF=%d。求 AB 的長度與平行四邊形 ABCD 的周長。" % (b, c))
    steps = ["AB∥CD 且 AE 平分 ∠DAB，得 ∠DAE=∠AED，故 DE=AD=%d。" % b,
             "CE∥AB，∠CEF=∠BAF=∠CFE（AD∥BF），故 CE=CF=%d。" % c,
             "AB=CD=DE+EC=%d+%d=%d。" % (b, c, a), "周長=2(AB+AD)=2(%d+%d)=%d。" % (a, b, 2 * (a + b))]
    return R(stem, "multi_field", {"AB": str(a), "perimeter": str(2 * (a + b))}, {"AD": b, "CF": c, "AE_bisects_DAB": True},
             steps, fields=[{"key": "AB", "label": "AB", "mode": "number"}, {"key": "perimeter", "label": "周長", "mode": "number"}],
             diagram=frame(1000, 520, it))


# ---------------- ch4_c04 / c05 ----------------
def _par_info(r):
    a = r.randint(4, 8)
    b = r.choice([x for x in range(3, 8) if x != a])
    th = r.choice([55, 60, 65, 70, 75, 105, 110, 115, 120])
    return a, b, th


def g_ch4_c04(r):
    a, b, th = _par_info(r)
    pool = [("對角線 AC 把平行四邊形 ABCD 分成的 △ABC 與 △CDA 全等。", True),
            ("對角線 BD 把平行四邊形 ABCD 分成的 △ABD 與 △CDB 全等。", True),
            ("兩對角線交於 O，則 △AOB ≅ △COD。", True),
            ("兩對角線交於 O，則 △AOB ≅ △BOC 恆成立。", False),
            ("對角線 AC 把平行四邊形 ABCD 分成的兩個三角形面積相等，但一般並不全等。", False),
            ("△ABC ≅ △BCD 對此平行四邊形成立。", False)]
    t, v = r.choice(pool)
    it, P, c = par_base(a, b, th, diag=True)
    stem = "平行四邊形 ABCD（非矩形、非菱形）中，AB=%d，BC=%d，∠A=%d°，兩對角線交於 O。判斷下列敘述是否正確：%s" % (a, b, th, t)
    steps = ["平行四邊形的對角線把它分成兩個全等三角形（SSS）：△ABC≅△CDA、△ABD≅△CDB。",
             "O 為對角線中點，△AOB≅△COD、△AOD≅△COB；但 AB≠BC 且對角線不等，故其他組合不一定全等。"]
    return R(stem, "yes_no", "A" if v else "B", {"AB": a, "BC": b, "angle_A": th, "statement": t}, steps,
             choices=YN, diagram=frame(800, 460, it))


def g_ch4_c05(r):
    a, b, th = _par_info(r)
    pool = [("∠C = %d°" % th, True), ("∠B = %d°" % (180 - th), True), ("∠D = %d°" % (180 - th), True),
            ("∠B = %d°（相鄰兩角相等）" % th, False), ("∠D = %d°（∠D 與 ∠A 相等）" % th, False),
            ("∠B 與 ∠C 相等，皆為 %d°" % th, False)]
    t, v = r.choice(pool)
    it, P, c = par_base(a, b, th)
    it.append(tx(toward(P[0], c, 85), "%d°" % th))
    it.append(tx((mid(P[0], P[1])[0], mid(P[0], P[1])[1] + 38), "%d" % a))
    it.append(tx(out(mid(P[1], P[2]), c, 36), "%d" % b))
    stem = "平行四邊形 ABCD（非矩形、非菱形）中，AB=%d，BC=%d，∠A=%d°。判斷下列敘述是否正確：%s" % (a, b, th, t)
    steps = ["平行四邊形對角相等：∠C=∠A=%d°，∠D=∠B。" % th, "鄰角互補：∠B=∠D=180°-%d°=%d°，鄰角並不相等（非矩形）。" % (th, 180 - th)]
    return R(stem, "yes_no", "A" if v else "B", {"AB": a, "BC": b, "angle_A": th, "statement": t}, steps,
             choices=YN, diagram=frame(800, 460, it))


# ---------------- ch4_c06 ----------------
def g_ch4_c06(r):
    L = r.randint(4, 9)
    M = r.randint(3, 8)
    pairs = [("AB", "DC", "AD", "BC"), ("AD", "BC", "AB", "DC")]
    p1, p2, q1, q2 = r.choice(pairs)
    same = r.random() < 0.5
    if same:
        t = "%s ∥ %s，且 %s = %s = %d" % (p1, p2, p1, p2, L)
    else:
        t = "%s ∥ %s，且 %s = %s = %d" % (p1, p2, q1, q2, M)
    stem = "四邊形 ABCD 為凸四邊形且不退化。若 %s，則 ABCD 一定是平行四邊形。此敘述是否正確？" % t
    steps = (["同一組對邊平行且相等，可判定為平行四邊形。"] if same else
             ["一組對邊平行，卻是另一組對邊相等：可能為等腰梯形（兩腰相等、兩底不等），不一定是平行四邊形。"])
    return R(stem, "yes_no", "A" if same else "B", {"convex_nondegenerate": True, "condition": t}, steps, choices=YN, diagram=None)


# ---------------- ch4_u02 ----------------
def g_ch4_u02(r):
    a = r.randint(4, 9)
    b = r.choice([x for x in range(3, 9) if x != a])
    th = r.choice([30, 45, 60, 120, 135, 150])
    if th in (30, 150):
        area = fs(Fraction(a * b, 2))
    elif th in (45, 135):
        area = rad(Fraction(a * b, 2), 2)
    else:
        area = rad(Fraction(a * b, 2), 3)
    cats = [("CD = %d cm" % a, "CD = %d cm" % b),
            ("∠C = %d°" % th, "∠C = %d°" % (180 - th)),
            ("∠B = %d°" % (180 - th), "∠B = %d°" % th),
            ("面積小於 %d cm²" % (a*b), "面積為 %d×%d = %d cm²" % (a, b, a * b))]
    fi = r.randrange(4)
    texts = [cats[i][1] if i == fi else cats[i][0] for i in range(4)]
    order = list(range(4))
    r.shuffle(order)
    ch = [{"label": "ABCD"[i], "text": texts[j]} for i, j in enumerate(order)]
    ans = "ABCD"[order.index(fi)]
    it, P, c = par_base(a, b, th)
    it.append(tx(toward(P[0], c, 85), "%d°" % th))
    it.append(tx((mid(P[0], P[1])[0], mid(P[0], P[1])[1] + 38), "%d" % a))
    it.append(tx(out(mid(P[0], P[3]), c, 36), "%d" % b))
    stem = "平行四邊形 ABCD 中，AB=%d cm，AD=%d cm，∠A=%d°。下列敘述何者錯誤？" % (a, b, th)
    steps = ["對邊相等：CD=AB=%d。" % a, "對角相等：∠C=∠A=%d°；鄰角互補：∠B=%d°。" % (th, 180 - th),
             "因∠A不是直角，AD在垂直AB方向的高小於AD；面積=底×高，小於AB×AD。"]
    return R(stem, "single_choice", ans, {"AB": a, "AD": b, "angle_A": th, "choices": {c_["label"]: c_["text"] for c_ in ch}},
             steps, choices=ch, diagram=frame(800, 460, it))


# ---------------- ch4_u03 ----------------
def g_ch4_u03(r):
    types = ["ok"] + r.sample(["w1", "w2", "w3", "w4"], 3)
    r.shuffle(types)
    items = []
    its = []
    sc = 40
    for k, ty in enumerate(types):
        p, q, s_, t_ = [r.randint(2, 5) for _ in range(4)]
        while q == p:
            q = r.randint(2, 5)
        while t_ == s_:
            t_ = r.randint(2, 5)
        if ty == "ok":
            v = (p, p, q, q)
        elif ty == "w1":
            v = (p, p, s_, t_)
        elif ty == "w2":
            v = (p, q, s_, s_)
        elif ty == "w3":
            v = (p, q, p, q)
        else:
            v = (p, q, s_, t_)
        items.append(v)
        ox, oy = (k % 2) * 600, (k // 2) * 500
        M = (ox + 300, oy + 270)
        f1 = math.radians(r.randint(8, 35))
        f2 = f1 + math.radians(r.randint(65, 110))
        u1 = (math.cos(f1), -math.sin(f1))
        u2 = (math.cos(f2), -math.sin(f2))
        PM, MQ, RM, MS = v
        P_ = (M[0] + u1[0] * PM * sc, M[1] + u1[1] * PM * sc)
        Q_ = (M[0] - u1[0] * MQ * sc, M[1] - u1[1] * MQ * sc)
        R_ = (M[0] + u2[0] * RM * sc, M[1] + u2[1] * RM * sc)
        S_p = (M[0] - u2[0] * MS * sc, M[1] - u2[1] * MS * sc)
        its.append('<rect x="%d" y="%d" width="580" height="480" fill="none" stroke="#999" stroke-width="2"/>' % (ox + 10, oy + 10))
        its.append(tx((ox + 30, oy + 45), "(%s)" % "ABCD"[k], "start"))
        its += [ln(P_, Q_), ln(R_, S_p), dot(M)]
        for nmn, pt in (("P", P_), ("Q", Q_), ("R", R_), ("S", S_p)):
            its.append(tx(out(pt, M, 28), nmn))
        its.append(tx((M[0] + 18, M[1] + 30), "M", "start"))
        for (pt, ln_) in ((P_, PM), (Q_, MQ), (R_, RM), (S_p, MS)):
            m = mid(M, pt)
            d = unit(M, pt)
            its.append(tx((m[0] - d[1] * 26, m[1] + d[0] * 26), str(ln_)))
    ans = "ABCD"[types.index("ok")]
    ch = [{"label": "ABCD"[i], "text": "圖(%s)：PM=%d，MQ=%d，RM=%d，MS=%d" % (("ABCD"[i],) + items[i])} for i in range(4)]
    stem = "下列四圖中，線段 PQ 與 RS 相交於 M，圖上數字為各小段長度。若依序連接 P、R、Q、S 四點，哪一圖可確定得到平行四邊形？"
    steps = ["兩線段互相平分（PM=MQ 且 RM=MS）時，四邊形 PRQS 的對角線互相平分，故為平行四邊形。", "只有圖(%s)同時滿足兩個條件。" % ans]
    return R(stem, "single_choice", ans, {"panels": {c_["label"]: c_["text"] for c_ in ch}}, steps, choices=ch, diagram=frame(1200, 1000, its))


# ---------------- ch4_u04 ----------------
def g_ch4_u04(r):
    d1 = r.randint(2, 6)
    d2 = r.choice([x for x in range(2, 7) if x != d1])
    W = d1 + d2
    h = 3.0
    s = r.choice([1.0, 1.5, 2.0])
    k = r.randrange(4)
    nm = ["ABCD"[(i + k) % 4] for i in range(4)]
    V = [(0, 0), (W, 0), (W + s, h), (s, h)]
    Pm = (s + d1, h)
    f, sc = mapper(V + [Pm], 900, 480, 130, 100)
    S = [f(v) for v in V]
    PP = f(Pm)
    c = cen(S)
    it = [pg(S), ln(PP, S[0]), ln(PP, S[1]), dot(PP)]
    for n_, p in zip(nm, S):
        it.append(tx(out(p, c, 28), n_))
    it.append(tx((PP[0], PP[1] - 34), "P"))
    n0, n1, n2, n3 = nm
    correct = "△P%s%s 與 △P%s%s 的面積和 = △P%s%s 的面積" % (n1, n2, n3, n0, n0, n1)
    wrong = ["△P%s%s 與 △P%s%s 的面積和 = 2×△P%s%s 的面積" % (n1, n2, n3, n0, n0, n1),
             "△P%s%s 的面積 = △P%s%s 的面積" % (n1, n2, n3, n0),
             "△P%s%s 的面積 = 平行四邊形面積的 1/3" % (n0, n1),
             "△P%s%s 與 △P%s%s 的面積和 = 平行四邊形面積的 1/4" % (n1, n2, n3, n0),
             "三個三角形 △P%s%s、△P%s%s、△P%s%s 的面積都相等" % (n1, n2, n3, n0, n0, n1)]
    texts = [correct] + r.sample(wrong, 3)
    ch, ans = shuffled_choices(r, texts, 0)
    stem = ("平行四邊形 %s%s%s%s 中，P 為邊 %s%s 上一點，%sP=%d，P%s=%d（P 不是 %s%s 的中點）。連接 P%s、P%s。下列何者正確？" % (
        n0, n1, n2, n3, n2, n3, n3, d1, n2, d2, n2, n3, n0, n1))
    steps = ["△P%s%s 的底 %s%s 與平行四邊形同底、同高，面積為平行四邊形的一半。" % (n0, n1, n0, n1),
             "兩側三角形的底 %d 與 %d 之和為 %s%s，高等於平行四邊形的高，面積和為平行四邊形的一半。" % (d1, d2, n2, n3),
             "故外側兩三角形面積和 = 中間三角形面積。"]
    return R(stem, "single_choice", ans, {"vertices": nm, "P_on": n2 + n3, "d1": d1, "d2": d2,
                                           "choices": {c_["label"]: c_["text"] for c_ in ch}}, steps, choices=ch, diagram=frame(900, 480, it))


# ---------------- ch4_e01 ----------------
def g_ch4_e01(r):
    legs = r.choice([(3, 4, 5), (5, 12, 13), (6, 8, 10), (8, 15, 17), (9, 12, 15), (7, 24, 25), (12, 16, 20)])
    b, h, s = legs
    if r.random() < 0.5:
        b, h = h, b
    A, B, C, D, E, Fp = (0, 0), (b, 0), (0, h), (-b, h), (0, -h), (-b, 0)
    f, sc = mapper([A, B, C, D, E, Fp], 800, 620, 110, 90)
    S = {k: f(v) for k, v in zip("ABCDEF", (A, B, C, D, E, Fp))}
    it = [pg([S[k] for k in "ABCD"]), pg([S[k] for k in "ADFE"]), ln(S["C"], S["E"]),
          ramark(S["A"], S["B"], S["C"], 22), tick(S["A"], S["C"]), tick(S["A"], S["E"])]
    for k in "BCDEF":
        it.append(ttx_ := tx(out(S[k], S["A"], 30), k))
    it.append(tx((S["A"][0] + 26, S["A"][1] + 32), "A"))
    m = mid(S["A"], S["B"])
    it.append(tx((m[0], m[1] + 40), "AB=%d" % b))
    m2 = mid(S["A"], S["D"])
    it.append(tx((m2[0] - 45, m2[1] - 20), "AD=%d" % s, "end"))
    stem = ("平行四邊形 ABCD 中，AC⊥AB，AB=%d，AD=%d。延長 CA 至 E，使 A 為 CE 的中點，再作平行四邊形 ADFE（與 ABCD 共用邊 AD）。求平行四邊形 ADFE 的周長。" % (b, s))
    steps = ["BC=AD=%d，直角三角形 ABC：AC=√(%d²-%d²)=%d。" % (s, s, b, h), "A 為 CE 中點，AE=AC=%d。" % h,
             "平行四邊形 ADFE 的相鄰兩邊 AD=%d、AE=%d，周長=2(%d+%d)=%d。" % (s, h, s, h, 2 * (s + h))]
    return R(stem, "number", str(2 * (s + h)), {"AB": b, "AD": s, "AC_perp_AB": True, "A_midpoint_of_CE": True,
                                                "coordinates": {"A": A, "B": B, "C": C, "D": D, "E": E, "F": Fp}},
             steps, diagram=frame(800, 620, it))


# ---------------- ch4_l01 ----------------
def g_ch4_l01(r):
    L = r.randint(6, 9)
    sc = 44
    h = 4
    sl = r.choice([1, 1.5, 2])
    case = r.choice(["eq", "gt", "lt"])
    if case == "eq":
        k = L
        m = r.randint(2, L - 2)
        n = L - m
    elif case == "gt":
        k = L
        tot = r.randint(4, L - 1)
        m = r.randint(2, tot - 2)
        n = tot - m
    else:
        k = r.randint(3, L - 1)
        m = r.randint(2, L - 2)
        n = L - m
    yb = 400
    yt = yb - h * sc
    it = []
    cols = "#f4b183"
    for pi, ox in enumerate((0, 600)):
        x0 = ox + 60
        pgn = [(x0, yb), (x0 + L * sc, yb), (x0 + L * sc + sl * sc, yt), (x0 + sl * sc, yt)]
        it.append(pg(pgn))
        it.append(tx((ox + 40, 50), "甲" if pi == 0 else "乙", "start"))

        def top(t):
            return (x0 + sl * sc + t * sc, yt)
        if pi == 0:
            ap = top(r.uniform(0.5, L - 0.5))
            it.append(pg([(x0, yb), (x0 + k * sc, yb), ap], cols))
            it.append(tx((x0 + k * sc / 2, yb + 45), str(k)))
        else:
            t2 = r.uniform(0.5, L / 2)
            t3 = r.uniform(L / 2, L - 0.5)
            it.append(pg([(x0, yb), (x0 + m * sc, yb), top(t2)], cols))
            it.append(pg([(x0 + m * sc, yb), (x0 + (m + n) * sc, yb), top(t3)], cols))
            it.append(tx((x0 + m * sc / 2, yb + 45), str(m)))
            it.append(tx((x0 + m * sc + n * sc / 2, yb + 45), str(n)))
    rel = {"eq": "甲＝乙", "gt": "甲＞乙", "lt": "甲＜乙"}[case]
    texts = ["甲＞乙", "甲＝乙", "甲＜乙", "無法判斷"]
    ch, ans = shuffled_choices(r, texts, texts.index(rel))
    stem = ("甲、乙為兩個全等的平行四邊形，底邊長均為 %d。甲圖陰影為一個三角形，底為 %d（在底邊上），頂點在對邊上；"
            "乙圖陰影為兩個三角形，底分別為 %d 與 %d（相鄰地在底邊上），頂點都在對邊上。比較甲、乙陰影面積（甲圖面積與乙圖面積）的大小關係。" % (L, k, m, n))
    steps = ["兩平行四邊形全等，高 h 相同。", "甲陰影面積=½·%d·h；乙陰影面積=½·(%d+%d)·h=½·%d·h。" % (k, m, n, m + n), "故 %s。" % rel]
    return R(stem, "single_choice", ans, {"base": L, "jia_base": k, "yi_bases": [m, n], "choices": {c_["label"]: c_["text"] for c_ in ch}},
             steps, choices=ch, diagram=frame(1200, 500, it))


# ---------------- ch4_l02 ----------------
def g_ch4_l02(r):
    kk = r.choice([2, 3])
    while True:
        d1, d2, q1 = r.randint(2, 6), r.randint(2, 6), r.randint(2, 8)
        W = d1 + d2
        q2 = W - q1
        if q2 >= 2 and 2 <= q1 < W:
            break
    a, b, c, x = d1 * kk, d2 * kk, q1 * kk, q2 * kk
    h = 2 * kk
    sl = 1.5
    sc = min(44,480/(W+sl))
    yb = 410
    yt = yb - h * sc
    it = []
    for pi, ox in enumerate((0, 600)):
        x0 = ox + 50
        A = (x0, yb)
        B = (x0 + W * sc, yb)
        C = (x0 + (W + sl) * sc, yt)
        D = (x0 + sl * sc, yt)
        Pp = (D[0] + d1 * sc, yt)
        Q = (x0 + q1 * sc, yb)
        if pi == 0:
            it += [pg([Pp, A, D], "#f4b183"), pg([Pp, B, C], "#9dc3e6"), pg([A, B, C, D])]
            it += [ln(Pp, A), ln(Pp, B)]
            it.append(tx(cen([Pp, A, D]), str(a)))
            it.append(tx(cen([Pp, B, C]), str(b)))
        else:
            it += [pg([Pp, A, Q], "#f4b183"), pg([Pp, Q, B], "#c5e0b4"), pg([A, B, C, D])]
            it += [ln(Pp, A), ln(Pp, B), ln(Pp, Q)]
            it.append(tx(cen([Pp, A, Q]), str(c)))
            it.append(tx(cen([Pp, Q, B]), "x"))
        cc = cen([A, B, C, D])
        for n_, p in (("A", A), ("B", B), ("C", C), ("D", D)):
            it.append(tx(out(p, cc, 28), n_))
        it.append(tx((Pp[0], Pp[1] - 32), "P"))
        if pi == 1:
            it.append(tx((Q[0], Q[1] + 36), "Q"))
    stem = ("甲、乙為兩個全等的平行四邊形 ABCD，P 在 CD 上，圖中數字為各色塊的面積（平方單位）。"
            "甲圖兩個陰影三角形 △PAD、△PBC 面積分別為 %d、%d；乙圖中 Q 在 AB 上，△PAQ 面積為 %d，△PQB 面積為 x。求 x。" % (a, b, c))
    steps = ["平行四邊形全等，故面積相等。", "甲：△PAD+△PBC=½平行四邊形；乙：△PAQ+△PQB=△PAB=½平行四邊形。",
             "所以 %d+%d=%d+x，x=%d。" % (a, b, c, x)]
    return R(stem, "number", str(x), {"S_PAD": a, "S_PBC": b, "S_PAQ": c, "unit": "square units"}, steps, diagram=frame(1200, 500, it))


GEN = {
    "42_b01": g_42_b01, "42_b02": g_42_b02, "42_b03": g_42_b03, "42_b04": g_42_b04,
    "42_b05": g_42_b05, "42_b06": g_42_b06, "42_m01": g_42_m01, "42_m02": g_42_m02,
    "ch4_c04": g_ch4_c04, "ch4_c05": g_ch4_c05, "ch4_c06": g_ch4_c06, "ch4_u02": g_ch4_u02,
    "ch4_u03": g_ch4_u03, "ch4_u04": g_ch4_u04, "ch4_e01": g_ch4_e01, "ch4_l01": g_ch4_l01,
    "ch4_l02": g_ch4_l02,
}


def generate(kind, seed):
    if kind not in GEN:
        raise ValueError("unknown kind: %s" % kind)
    r = random.Random("%s:%s" % (kind, seed))
    d = GEN[kind](r)
    out_ = {"kind": kind, "seed": seed}
    out_.update(d)
    return out_