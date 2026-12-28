import random, math
from fractions import Fraction


def fmt(v):
    v = Fraction(v)
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def rad(d):
    return math.radians(d)


def pol(d):
    return (math.cos(rad(d)), math.sin(rad(d)))


def ad(p, k, u):
    return (p[0] + k * u[0], p[1] + k * u[1])


class Cv:
    def __init__(s, flip=False):
        s.flip = flip
        s.it = []
        s.xs = []
        s.ys = []
        s.pt = {}

    def _c(s, p):
        x = -p[0] if s.flip else p[0]
        s.xs.append(x)
        s.ys.append(p[1])
        return (x, p[1])

    def line(s, a, b, w=4, col="#222", dash=None):
        s.it.append(("l", s._c(a), s._c(b), w, col, dash))

    def pl(s, pts, w=4, col="#222", dash=None, closed=False):
        s.it.append(("p", [s._c(p) for p in pts], w, col, dash, closed))

    def txt(s, p, t, col="#000"):
        c = s._c(p)
        n = len(t)
        s.xs += [c[0] - 13 * n, c[0] + 13 * n]
        s.ys += [c[1] - 26, c[1] + 26]
        s.it.append(("t", c, t, col))

    def dot(s, p):
        s.it.append(("c", s._c(p)))

    def vtx(s, name, p, off=(0, 0), dot=True):
        x = -p[0] if s.flip else p[0]
        s.pt[name] = [round(x, 1), round(p[1], 1)]
        if dot:
            s.dot(p)
        s.txt((p[0] + off[0], p[1] + off[1]), name)

    def arc(s, v, a1, a2, r=55, lab=None, lr=None, col="#b00"):
        d = (a2 - a1) % 360
        pts = [(v[0] + r * math.cos(rad(a1 + d * i / 18)),
                v[1] + r * math.sin(rad(a1 + d * i / 18))) for i in range(19)]
        s.pl(pts, 3, col)
        if lab:
            m = a1 + d / 2
            q = lr or r + 40
            s.txt((v[0] + q * math.cos(rad(m)), v[1] + q * math.sin(rad(m))), lab, col)

    def svg(s):
        m = 40
        x0 = min(s.xs) - m
        x1 = max(s.xs) + m
        y0 = min(s.ys) - m
        y1 = max(s.ys) + m
        W = int(round(x1 - x0))
        H = int(round(y1 - y0))
        X = lambda x: round(x - x0, 1)
        Y = lambda y: round(y1 - y, 1)
        scale=min(1,1198/W,998/H)
        WW,HH=W*scale,H*scale
        o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WW:.3f} {HH:.3f}" width="{WW:.3f}" height="{HH:.3f}">',
             f'<g transform="scale({scale:.8f})"><rect x="0" y="0" width="{W}" height="{H}" fill="#fff"/>']
        for i in s.it:
            if i[0] == "l":
                _, a, b, w, col, dash = i
                da = f' stroke-dasharray="{dash}"' if dash else ""
                o.append(f'<line x1="{X(a[0])}" y1="{Y(a[1])}" x2="{X(b[0])}" y2="{Y(b[1])}" stroke="{col}" stroke-width="{w}"{da}/>')
            elif i[0] == "p":
                _, pts, w, col, dash, closed = i
                da = f' stroke-dasharray="{dash}"' if dash else ""
                ps = " ".join(f"{X(p[0])},{Y(p[1])}" for p in pts)
                tag = "polygon" if closed else "polyline"
                o.append(f'<{tag} points="{ps}" fill="none" stroke="{col}" stroke-width="{w}"{da}/>')
            elif i[0] == "t":
                _, c, t, col = i
                o.append(f'<text x="{X(c[0])}" y="{round(Y(c[1]) + 10, 1)}" font-size="28" text-anchor="middle" fill="{col}">{t}</text>')
            else:
                c = i[1]
                o.append(f'<circle cx="{X(c[0])}" cy="{Y(c[1])}" r="5" fill="#000"/>')
        o.append("</g></svg>")
        return "".join(o)


def R(kind, seed, stem, mode, ans, givens, steps, fields=None, choices=None, diagram=None):
    return {"kind": kind, "seed": seed, "stem": stem, "answer_mode": mode, "answer": ans,
            "givens": givens, "reference_steps": steps, "fields": fields,
            "choices": choices, "diagram": diagram, "table_data": None}


def pick(r, texts, ci):
    order = list(range(len(texts)))
    r.shuffle(order)
    ch = [{"label": "ABCDEF"[i], "text": texts[j]} for i, j in enumerate(order)]
    return ch, "ABCDEF"[order.index(ci)]


YN = [{"label": "A", "text": "正確"}, {"label": "B", "text": "錯誤"}]


def yn(kind, seed, stem, truth, givens, steps):
    return R(kind, seed, stem, "yes_no", "A" if truth else "B", givens, steps, choices=YN)


def num_fields(*pairs):
    return [{"key": k, "label": l, "mode": "number"} for k, l in pairs]


# ---------------- 41_b01 ----------------
def g_b01(r, seed):
    while True:
        h = r.randint(3, 8)
        b1 = r.randint(3, 9)
        b2 = r.randint(3, 10)
        if b1 != b2 and (b1 * h) % 2 == 0:
            break
    S1 = Fraction(b1 * h, 2)
    S2 = Fraction(b2 * h, 2)
    sc = min(820 / (b1 + b2 + 4), 300 / h)
    y1 = h * sc
    xB, xC, xE, xF = 0, b1 * sc, (b1 + 2) * sc, (b1 + 2 + b2) * sc
    ax = xB + r.uniform(0.15, 0.85) * (xC - xB)
    dx = xE + r.uniform(0.15, 0.85) * (xF - xE)
    cv = Cv()
    cv.line((-sc, 0), (xF + sc, 0))
    cv.line((-sc, y1), (xF + sc, y1))
    cv.pl([(xB, 0), (xC, 0), (ax, y1)], 4, "#06c", closed=True)
    cv.pl([(xE, 0), (xF, 0), (dx, y1)], 4, "#080", closed=True)
    for n, p, o in (("B", (xB, 0), (0, -36)), ("C", (xC, 0), (0, -36)), ("E", (xE, 0), (0, -36)),
                    ("F", (xF, 0), (0, -36)), ("A", (ax, y1), (0, 36)), ("D", (dx, y1), (0, 36))):
        cv.vtx(n, p, o)
    cv.txt(((xB + xC) / 2, -84), f"BC={b1}")
    cv.txt(((xE + xF) / 2, -84), f"EF={b2}")
    cv.txt((xF + sc + 40, y1), "L")
    cv.txt((xF + sc + 40, 0), "M")
    stem = (f"L∥M，A、D 在 L 上，B、C、E、F 依序在 M 上。BC＝{b1}，EF＝{b2}，"
            f"△ABC 的面積為 {fmt(S1)} 平方單位，求△DEF 的面積（平方單位）。")
    steps = ["L∥M，A、D 到 M 的距離都相同，設為高 h。",
             f"△ABC：BC×h÷2＝{fmt(S1)}，所以 h＝{h}。",
             f"△DEF 面積＝EF×h÷2＝{b2}×{h}÷2＝{fmt(S2)}。"]
    g = {"parallel": "L∥M", "BC": b1, "EF": b2, "area_ABC": fmt(S1), "order_on_M": "B,C,E,F",
         "coordinates": cv.pt}
    return R("41_b01", seed, stem, "number", fmt(S2), g, steps, diagram=cv.svg())


# ---------------- 41_b02 ----------------
def g_b02(r, seed, t):
    kind = "41_b02" + t
    tau = r.randint(62, 78)
    par = r.random() < 0.5
    a = 0
    while a == 0 or a == 90:
        a = r.randint(46, 100)
    d = r.choice([-1, 1]) * r.randint(5, 13)
    phi1 = tau - a
    if t == "a":
        b = a if par else a + d
        phi2 = tau - b
        arcs = [(1, 180 + phi1, 180 + tau, "∠1"), (2, phi2, tau, "∠2")]
        rel, good, bad, bv = "內錯角", "相等", "不相等", b
        rays = "∠1 在 P：由 L 左向射線轉到 PQ 方向；∠2 在 Q：由 M 右向射線轉到向上的 N"
    elif t == "b":
        b = 180 - a if par else 180 - a + d
        phi2 = b + tau - 180
        arcs = [(1, 180 + phi1, 180 + tau, "∠1"), (2, tau, 180 + phi2, "∠2")]
        rel, good, bad, bv = "同側內角", "互補", "不互補", b
        rays = "兩角皆在 N 左側、L 與 M 之間"
    else:
        b = a if par else a + d
        phi2 = tau - b
        arcs = [(1, phi1, tau, "∠1"), (2, phi2, tau, "∠2")]
        rel, good, bad, bv = "同位角", "相等", "不相等", b
        rays = "兩角皆在各交點的右上方（L 右向射線與 N 向上射線所夾）"
    u = pol(tau)
    P2 = (0, 0)
    P1 = (280 * u[0], 280 * u[1])
    cv = Cv()
    cv.line((-110 * u[0], -110 * u[1]), ad(P1, 110, u))
    for P, ph in ((P1, phi1), (P2, phi2)):
        dd = pol(ph)
        cv.line(ad(P, -320, dd), ad(P, 320, dd))
    cv.txt(ad(P1, 360, pol(phi1)), "L")
    cv.txt(ad(P2, 360, pol(phi2)), "M")
    cv.txt(ad(P1, 150, u), "N")
    for k, a1, a2, lab in arcs:
        cv.arc(P1 if k == 1 else P2, a1, a2, 62, lab)
    if t == "b":
        o1, o2 = "L∥M，因為同側內角互補", "L∥M，因為同側內角不互補"
        o3, o4 = "L 與 M 不平行，因為同側內角互補", "L 與 M 不平行，因為同側內角不互補"
    else:
        o1, o2 = f"L∥M，因為{rel}相等", f"L∥M，因為{rel}不相等"
        o3, o4 = f"L 與 M 不平行，因為{rel}相等", f"L 與 M 不平行，因為{rel}不相等"
    ch, ans = pick(r, [o1, o2, o3, o4], 0 if par else 3)
    stem = f"直線 L、M 被直線 N 所截，∠1、∠2 為{rel}（見圖），∠1＝{a}°，∠2＝{bv}°。下列哪一個判斷與理由正確？"
    g = {"angle1": a, "angle2": bv, "relation": rel,
         "L_through": rp(P1) + ["方向角", phi1], "M_through": rp(P2) + ["方向角", phi2],
         "N_direction_deg": tau, "angle_position": rays}
    steps = [f"{rel}判斷：" + ("同側內角互補時 L∥M，不互補則不平行。" if t == "b" else f"{rel}相等時 L∥M，不相等則不平行。"),
             f"∠1＝{a}°，∠2＝{bv}°，" + ("兩角和為 %d°" % (a + bv) if t == "b" else "兩角" + ("相等" if a == bv else "不相等")) + "，"
             + ("所以 L∥M。" if par else "所以 L 與 M 不平行。")]
    return R(kind, seed, stem, "single_choice", ans, g, steps, choices=ch, diagram=cv.svg())


def rp(p):
    return [round(p[0], 1), round(p[1], 1)]


# ---------------- 41_b03 ----------------
def g_b03(r, seed):
    th = r.choice(list(range(50, 81)) + list(range(100, 131)))
    ax = 300 if th < 90 else 520
    H = 250
    cot = 1 / math.tan(rad(th))
    A = (ax, 0)
    B = (ax + 420, 0)
    D = (ax + H * cot, H)
    C = (B[0] + H * cot, H)
    u = pol(th)
    cv = Cv()
    cv.line((A[0] - 150, 0), (B[0] + 150, 0))
    cv.line((D[0] - 150, H), (C[0] + 150, H))
    for P, Q in ((A, D), (B, C)):
        cv.line(ad(P, -130, u), ad(Q, 130, u))
    pts = {"A": A, "B": B, "C": C, "D": D}
    offs = {"A": (-30, -30), "B": (30, -30), "C": (30, 30), "D": (-30, 30)}
    for n in "ABCD":
        cv.vtx(n, pts[n], offs[n])
    cv.txt((B[0] + 200, 0), "L1")
    cv.txt((C[0] + 200, H), "L2")
    cv.txt(ad(D, 175, u), "M1")
    cv.txt(ad(C, 175, u), "M2")
    ep = r.choice("BCD")
    et = r.choice([(0, th), (180, 180 + th)])
    sp = r.choice([n for n in "ABCD" if n != ep])
    st = r.choice([(th, 180), (th + 180, 360)])
    cv.arc(A, 0, th, 45, "∠1", 85)
    cv.arc(pts[ep], et[0], et[1], 45, "∠2", 85)
    cv.arc(pts[sp], st[0], st[1], 45, "∠3", 85)
    stem = (f"L1∥L2（水平），M1∥M2，四線相交於 A、B、C、D（見圖）。∠1＝{th}°，"
            f"求 ∠2 與 ∠3 的度數。")
    g = {"angle1": th, "coordinates": cv.pt, "L1": "y=0", "L2": f"y={H}", "M_direction_deg": th,
         "angle_defs(逆時針自起邊到終邊)": {"∠1": ["A", 0, th], "∠2": [ep, et[0], et[1]], "∠3": [sp, st[0], st[1]]}}
    steps = ["∠2 的兩邊與 ∠1 兩邊分別平行且方向對應相同（同位角或對頂角），故 ∠2＝∠1。",
             "∠3 的兩邊與 ∠1 兩邊分別平行，但其中一邊方向相反，故 ∠3 與 ∠1 互補。",
             f"∠2＝{th}°，∠3＝{180 - th}°。"]
    return R("41_b03", seed, stem, "multi_field", {"angle2": str(th), "angle3": str(180 - th)}, g, steps,
             fields=num_fields(("angle2", "∠2"), ("angle3", "∠3")), diagram=cv.svg())


# ---------------- 41_b04 ----------------
def g_b04(r, seed):
    while True:
        al = r.randint(35, 100)
        be = r.randint(35, 100)
        if al + be <= 165 and al != be:
            break
    ca = 1 / math.tan(rad(al))
    cb = 1 / math.tan(rad(be))
    Q = (0, 150)
    P = (-150 * ca, 300)
    Rr = (-150 * cb, 0)
    X = (P[0] + 130, 300)
    Y = (Rr[0] + 130, 0)
    cv = Cv(r.random() < 0.5)
    xs = [P[0], Rr[0], Q[0], X[0], Y[0]]
    lo, hi = min(xs) - 90, max(xs) + 90
    cv.line((lo, 300), (hi, 300))
    cv.line((lo, 0), (hi, 0))
    cv.pl([P, Q, Rr], 5, "#06c")
    cv.vtx("P", P, (0, 36))
    cv.vtx("X", X, (0, 36))
    cv.vtx("Q", Q, (36, 0))
    cv.vtx("R", Rr, (0, -36))
    cv.vtx("Y", Y, (0, -36))
    cv.txt((hi + 35, 300), "L")
    cv.txt((hi + 35, 0), "M")
    cv.arc(P, -al, 0, 55, f"{al}°")
    cv.arc(Rr, 0, be, 55, f"{be}°")
    cv.arc(Q, 180 - al, 180 + be, 45, "?", 85)
    stem = (f"L∥M，P、X 在 L 上，R、Y 在 M 上，折線 P-Q-R 在 L、M 之間，射線 PX 與 RY 同方向。"
            f"∠XPQ＝{al}°，∠YRQ＝{be}°，求 ∠PQR。")
    g = {"angle_XPQ": al, "angle_YRQ": be, "coordinates": cv.pt, "PX_RY": "同方向（平行於 L）"}
    steps = ["過 Q 作 QS∥L（S 與 X 反向），則 QS∥M。",
             f"∠PQS＝∠XPQ＝{al}°（內錯角），∠SQR＝∠YRQ＝{be}°（內錯角）。",
             f"∠PQR＝∠PQS＋∠SQR＝{al + be}°。"]
    return R("41_b04", seed, stem, "number", str(al + be), g, steps, diagram=cv.svg())


# ---------------- 41_b05 ----------------
def g_b05(r, seed):
    ph = r.choice(range(60, 121, 2))
    de = r.randint(20, ph - 20)
    th = 180 - ph
    A = (0, 300)
    B = (-300 / math.tan(rad(ph)), 0)
    c1, s1 = pol(-th / 2)
    c2, s2 = pol(de)
    dx, dy = B[0] - A[0], B[1] - A[1]
    det = -c1 * s2 + c2 * s1
    s = (-dx * s2 + c2 * dy) / det
    t = (c1 * dy - s1 * dx) / det
    E = (A[0] + s * c1, A[1] + s * s1)
    C = (B[0] + 130, 0)
    D = (A[0] + 130, 300)
    cv = Cv()
    lo = min(A[0], B[0]) - 150
    hi = max(A[0], B[0], E[0]) + 260
    cv.line((lo, 300), (hi, 300))
    cv.line((lo, 0), (hi, 0))
    ux = (B[0] - A[0], B[1] - A[1])
    n = math.hypot(*ux)
    uu = (ux[0] / n, ux[1] / n)
    cv.line(ad(A, -70, uu), ad(B, 70, uu))
    cv.line(A, E, 4, "#06c")
    cv.line(B, E, 4, "#080")
    cv.vtx("A", A, (-30, 30))
    cv.vtx("B", B, (-30, -30))
    cv.vtx("C", C, (0, -36))
    cv.vtx("D", D, (0, 36))
    cv.vtx("E", E, (0, -36))
    cv.txt((hi + 35, 300), "L")
    cv.txt((hi + 35, 0), "M")
    for rr in (58, 72):
        cv.arc(A, -th / 2, 0, rr)
        cv.arc(A, -th, -th / 2, rr)
    cv.arc(B, 0, de, 55, f"{de}°", 95)
    cv.arc(B, 0, ph, 110, f"{ph}°", 150)
    cv.arc(E, 180 - th / 2, 180 + de, 45, "?", 85)
    ans = 90 - ph // 2 + de
    stem = (f"L∥M，直線 N 交 L 於 A、交 M 於 B；D 在 L 上、C 在 M 上，且 C、D 在 N 的同一側。"
            f"∠ABC＝{ph}°。射線 AE 平分 ∠DAB，射線 BE 在 ∠ABC 內且 ∠CBE＝{de}°，"
            f"AE 與 BE 交於 E（E 在 L、M 之間）。求 ∠AEB。")
    g = {"angle_ABC": ph, "angle_CBE": de, "AE": "平分 ∠DAB", "coordinates": cv.pt,
         "note": "C、D 在 AB 同側，射線 AD、BC 同向"}
    steps = [f"L∥M，同側內角互補：∠DAB＝180°−{ph}°＝{th}°。",
             f"AE 平分 ∠DAB：∠BAE＝{th // 2}°。",
             f"∠ABE＝∠ABC−∠CBE＝{ph - de}°。",
             f"△ABE：∠AEB＝180°−{th // 2}°−{ph - de}°＝{ans}°。"]
    return R("41_b05", seed, stem, "number", str(ans), g, steps, diagram=cv.svg())


# ---------------- 41_b06 ----------------
def zig(cv, n, h, dx):
    pts = [(i * dx, 0 if i % 2 == 0 else h) for i in range(n)]
    cv.line((-90, 0), ((n - 1) * dx + 120, 0))
    cv.line((-90, h), ((n - 1) * dx + 120, h))
    cv.pl(pts, 5, "#06c")
    cv.txt(((n - 1) * dx + 160, h), "L")
    cv.txt(((n - 1) * dx + 160, 0), "M")
    for i, p in enumerate(pts):
        cv.vtx("PQRST"[i], p, (0, -36) if i % 2 == 0 else (0, 36))
    return pts


def g_b06a(r, seed):
    al = r.randint(35, 70)
    h = 200
    dx = h / math.tan(rad(al))
    eq = r.random() < 0.5
    cv = Cv()
    zig(cv, 3, h, dx)
    Q = (dx, h)
    Rr = (2 * dx, 0)
    cv.arc(Q, 180, 180 + al, 55, "∠1")
    cv.arc(Q, -al, 0, 55, "∠2")
    cv.arc(Rr, 180 - al, 180, 55, "∠3")
    cv.arc(Rr, 0, 180 - al, 55, "∠4")
    if eq:
        pair = "∠1 與 ∠3"
        texts = ["相等：∠1＝∠2（反射定律），又 L∥M 使 ∠2＝∠3（內錯角）",
                 "相等：因為 ∠1 與 ∠3 是同側內角",
                 "不相等：因為 ∠1 與 ∠3 互補",
                 "不相等：反射定律只對同一個反射點成立，無法比較 ∠1 與 ∠3"]
    else:
        pair = "∠1 與 ∠4"
        texts = ["不相等：∠1＝∠2＝∠3，而 ∠3＋∠4＝180°，且 ∠1≠90°，所以 ∠1≠∠4",
                 "相等：∠1＝∠2（反射），所以 ∠1＝∠4",
                 "相等：L∥M，內錯角相等，所以 ∠1＝∠4",
                 "不相等：因為 L 與 M 不平行"]
    ch, ans = pick(r, texts, 0)
    stem = (f"L∥M，光線由 M 上的 P 射到 L 上的 Q，反射後射到 M 上的 R；在 Q 反射時入射角等於反射角，即 ∠1＝∠2。"
            f"已知 ∠1＝{al}°。判斷 {pair} 是否相等，下列何者的結論與理由正確？")
    g = {"angle1": al, "reflection_at_Q": "∠1＝∠2", "L∥M": True, "coordinates": cv.pt,
         "angle_defs": {"∠1": "Q：QP 與 L 左向射線", "∠2": "Q：QR 與 L 右向射線",
                        "∠3": "R：RQ 與 M 左向射線", "∠4": "R：RQ 與 M 右向射線"}}
    steps = [f"反射：∠2＝∠1＝{al}°。", f"QR 為截線，L∥M，∠2 與 ∠3 為內錯角，∠3＝{al}°。",
             f"∠3＋∠4＝180°，∠4＝{180 - al}°。",
             (f"∠1＝∠3＝{al}°，相等。" if eq else f"∠1＝{al}°，∠4＝{180 - al}°，不相等。")]
    return R("41_b06a", seed, stem, "single_choice", ans, g, steps, choices=ch, diagram=cv.svg())


def g_b06b(r, seed):
    al = r.randint(46, 70)
    h = 180
    dx = h / math.tan(rad(al))
    typ = r.choice(["PQ_RS", "QR_ST", "PQ_ST"])
    cv = Cv()
    pts = zig(cv, 5, h, dx)
    P, Q, Rr, S, T = pts
    if typ == "PQ_RS":
        X, Y, tr = "PQ", "RS", "M"
        cv.arc(P, 0, al, 55, "∠1")
        cv.arc(Rr, 0, al, 55, "∠2")
        v2 = al
    elif typ == "QR_ST":
        X, Y, tr = "QR", "ST", "L"
        cv.arc(Q, -al, 0, 55, "∠1")
        cv.arc(S, -al, 0, 55, "∠2")
        v2 = al
    else:
        X, Y, tr = "PQ", "ST", "L"
        cv.arc(Q, 180, 180 + al, 55, "∠1")
        cv.arc(S, 180, 360 - al, 55, "∠2")
        v2 = 180 - al
    par = typ != "PQ_ST"
    if par:
        texts = [f"{X}∥{Y}：由 L∥M 與反射定律可推得 ∠1＝∠2，同位角相等，所以兩線平行",
                 f"{X} 與 {Y} 不平行：因為 ∠1 與 ∠2 不相等",
                 f"{X}∥{Y}：因為 ∠1 與 ∠2 互補",
                 f"{X} 與 {Y} 不平行：反射定律只保證同一頂點兩側的角相等，不能推到另一頂點"]
    else:
        texts = [f"{X} 與 {Y} 不平行：∠1＝{al}°、∠2＝{180 - al}°，同位角不相等",
                 f"{X}∥{Y}：因為兩者都是反射後的光線",
                 f"{X}∥{Y}：因為 ∠1＝∠2",
                 f"{X} 與 {Y} 不平行：因為 ∠1＝∠2"]
    ch, ans = pick(r, texts, 0)
    stem = (f"L∥M，光線由 M 上的 P 出發，依序在 L 上的 Q、M 上的 R、L 上的 S 反射，最後到達 M 上的 T；"
            f"每次反射皆入射角＝反射角（光線與鏡面所夾兩側的角相等）。PQ 與 M 所夾的銳角為 {al}°。"
            f"圖中 ∠1、∠2 為直線 {tr} 與 {X}、{Y} 所成的同位角，判斷 {X} 與 {Y} 的關係，何者正確？")
    g = {"alpha": al, "segments": ["PQ", "QR", "RS", "ST"], "coordinates": cv.pt,
         "transversal": tr, "angle1": al, "angle2": v2}
    steps = [f"L∥M 且反射相等，各段與 L、M 的銳角皆為 {al}°，路徑為等角鋸齒。",
             f"同位角 ∠1＝{al}°，∠2＝{v2}°。",
             ("同位角相等，故 %s∥%s。" % (X, Y)) if par else f"同位角 {al}°≠{180 - al}°，故 {X} 與 {Y} 不平行。"]
    return R("41_b06b", seed, stem, "single_choice", ans, g, steps, choices=ch, diagram=cv.svg())


# ---------------- 41_m01 ----------------
def g_m01(r, seed):
    while True:
        a, b, c, d = [r.randint(85, 125) for _ in range(4)]
        e = 540 - a - b - c - d
        if not (75 <= e <= 135) or d + e < 195:
            continue
        dirs = [0, 180 - b, 360 - b - c, 540 - b - c - d, 180 + a]
        u = [pol(x) for x in dirs]
        L = [240, r.randint(160, 240), r.randint(140, 220)]
        W = (-sum(L[i] * u[i][0] for i in range(3)), -sum(L[i] * u[i][1] for i in range(3)))
        det = u[3][0] * u[4][1] - u[3][1] * u[4][0]
        p = (W[0] * u[4][1] - W[1] * u[4][0]) / det
        q = (u[3][0] * W[1] - u[3][1] * W[0]) / det
        if p < 80 or q < 80:
            continue
        pts = [(0, 0)]
        for i in range(3):
            pts.append(ad(pts[-1], L[i], u[i]))
        pts.append(ad(pts[-1], p, u[3]))
        t = pts[2]
        tp = [(x + t[0], y + t[1]) for x, y in pts]
        al = pts + tp
        if max(x for x, _ in al) - min(x for x, _ in al) > 980 or max(y for _, y in al) - min(y for _, y in al) > 820:
            continue
        break
    cv = Cv()
    cv.pl(pts, 5, "#06c", closed=True)
    cv.pl(tp, 3, "#777", "10 8", closed=True)
    cen = (sum(x for x, _ in pts) / 5, sum(y for _, y in pts) / 5)
    cen2 = (sum(x for x, _ in tp) / 5, sum(y for _, y in tp) / 5)

    def lab(name, p, c):
        dx_, dy_ = p[0] - c[0], p[1] - c[1]
        n = math.hypot(dx_, dy_) or 1
        cv.vtx(name, p, (40 * dx_ / n, 40 * dy_ / n))

    for i, nm in enumerate(["A", "B", "C", "D", "E"]):
        if nm == "C":
            lab("C(A′)", pts[2], cen)
        else:
            lab(nm, pts[i], cen)
    for i, nm in enumerate(["A′", "B′", "C′", "D′", "E′"]):
        if i > 0:
            lab(nm, tp[i], cen2)
    dcd = (360 - b - c) % 360
    cv.arc(pts[2], a, dcd, 50, "?", 90)
    ans = d + e - 180
    stem = (f"凸五邊形 ABCDE 平移後得 A′B′C′D′E′，平移方向與距離使 A′ 與 C 重合。"
            f"∠A＝{a}°，∠B＝{b}°，∠C＝∠BCD＝{c}°，∠D＝∠CDE＝{d}°（皆為五邊形內角）。求 ∠DCE′。")
    g = {"A": a, "B": b, "C": c, "D": d, "translation": "向量 AC（A→A′＝C）", "coordinates": cv.pt,
         "note": "A′、B′、C′、D′、E′ 的座標為各原頂點加上 C 的座標"}
    steps = [f"內角和 540°：∠E＝540°−({a}+{b}+{c}+{d})°＝{e}°。",
             "平移使 CE′∥AE。過 D 作 DH∥AE，則 DH∥CE′。",
             f"∠EDH＝180°−∠E＝{180 - e}°（同側內角），∠CDH＝∠CDE−∠EDH＝{d}°−{180 - e}°＝{ans}°。",
             f"∠DCE′＝∠CDH＝{ans}°（內錯角）。"]
    return R("41_m01", seed, stem, "number", str(ans), g, steps, diagram=cv.svg())


# ---------------- 41_m02 ----------------
def g_m02(r, seed):
    th = r.randint(15, 35)
    s = 200
    c_, s_ = math.cos(rad(th)), math.sin(rad(th))
    A = (0, 0)
    B = (s * c_, -s * s_)
    D = (-s * s_, -s * c_)
    C = (B[0] + D[0], B[1] + D[1])
    h = s * (s_ + c_)
    tt = (-h - D[1]) / (D[1] - B[1])
    E = (D[0] + tt * (D[0] - B[0]), -h)
    H = (110, 0)
    G = (C[0] + 110, -h)
    F = (E[0] + 110, -h)
    cv = Cv()
    lo = min(E[0], A[0]) - 120
    hi = max(G[0], H[0], B[0]) + 100
    cv.line((lo, 0), (hi, 0))
    cv.line((lo, -h), (hi, -h))
    cv.pl([A, B, C, D], 5, "#06c", closed=True)
    cv.line(A, C, 3, "#06c")
    cv.line(B, E, 3, "#080")
    for n, p, o in (("A", A, (0, 36)), ("H", H, (0, 36)), ("B", B, (36, 0)), ("C", C, (0, -36)),
                    ("D", D, (-36, 0)), ("E", E, (0, -36)), ("G", G, (0, -36)), ("F", F, (0, -36))):
        cv.vtx(n, p, o)
    cv.txt((hi + 35, 0), "L")
    cv.txt((hi + 35, -h), "M")
    cv.arc(A, -th, 0, 70, f"{th}°", 115)
    cv.arc(C, 0, 90 - th, 60, "∠1", 105)
    cv.arc(E, 0, 45 - th, 110, "∠2", 160)
    stem = (f"L∥M，正方形 ABCD（A、B、C、D 依序排列）的 A 在 L 上、C 在 M 上，B、D 在 L、M 之間；"
            f"BD 延長線（過 D）交 M 於 E。射線 AH、CG、EF 同方向且平行於 L。∠HAB＝{th}°。"
            f"圖中 ∠1＝∠BCG，∠2＝∠DEF，求 ∠1、∠2。")
    g = {"angle_HAB": th, "square_side": s, "coordinates": cv.pt, "L": "y=0", "M": f"y={round(-h, 1)}",
         "rays": "AH、CG、EF 方向為 +x"}
    steps = ["延長 AB 交 M 於 K，∠BKC＝∠HAB＝%d°（同位角）。" % th,
             f"∠ABC＝90°，△BCK 中 ∠BCG＝90°−{th}°＝{90 - th}°。",
             f"∠ABD＝45°（對角線），∠KBE＝135°，△BKE 中 ∠BEK＝180°−135°−{th}°＝{45 - th}°，即 ∠DEF。"]
    return R("41_m02", seed, stem, "multi_field", {"BCG": str(90 - th), "DEF": str(45 - th)}, g, steps,
             fields=num_fields(("BCG", "∠1（∠BCG）"), ("DEF", "∠2（∠DEF）")), diagram=cv.svg())


# ---------------- ch4_c ----------------
def g_c01(r, seed):
    x, y, z = r.choice([("a", "b", "c"), ("L", "M", "N"), ("m", "n", "l")])
    pre = "在同一平面上，"
    S = [(f"{pre}相異兩直線 {x}、{y} 都垂直於直線 {z}，則 {x}∥{y}。", True),
         (f"{pre}相異兩直線 {x}、{y} 都垂直於直線 {z}，則 {x} 與 {y} 必相交。", False),
         (f"{pre}相異兩直線 {x}、{y} 都垂直於直線 {z}，則 {x}⊥{y}。", False),
         (f"{pre}{x}⊥{z}，{y}∥{x}，則 {y}⊥{z}。", True),
         (f"{pre}{x}⊥{y}，{y}⊥{z}，且 {x}、{z} 相異，則 {x}⊥{z}。", False),
         (f"{pre}{x}⊥{y}，{y}⊥{z}，且 {x}、{z} 相異，則 {x}∥{z}。", True)]
    t, v = r.choice(S)
    return yn("ch4_c01", seed, "判斷下列敘述是否正確：" + t, v, {"statement": t, "truth": v},
              ["同一平面上，垂直於同一直線的兩相異直線，與該直線形成的同位角皆為 90°，所以兩直線平行。",
               "依此判斷敘述：" + ("正確。" if v else "錯誤。")])


def g_c02(r, seed):
    rel, eq = r.choice([("同位角", True), ("內錯角", True), ("同側內角", False)])
    truth = r.random() < 0.5
    good = "相等" if eq else "互補"
    bad = "互補" if eq else "相等"
    if r.random() < 0.5:
        w = good if truth else bad
        t = f"L∥M 且直線 N 與 L、M 相交時，{rel}{w}。"
        g = {"relation": rel, "claimed": w}
    else:
        x = r.choice([k for k in range(40, 141) if k != 90])
        yt = x if eq else 180 - x
        yv = yt if truth else (180 - x if eq else x)
        t = f"L∥M，直線 N 截 L、M，∠1、∠2 為{rel}，∠1＝{x}°，則 ∠2＝{yv}°。"
        g = {"relation": rel, "angle1": x, "angle2_claimed": yv}
    g.update({"statement": t, "truth": truth})
    return yn("ch4_c02", seed, "判斷下列敘述是否正確：" + t, truth, g,
              ["兩直線平行時：同位角相等、內錯角相等、同側內角互補。", "依此判斷敘述：" + ("正確。" if truth else "錯誤。")])


def g_c03(r, seed):
    pre = "L、M 為同一平面上相異兩直線，N 為截線，"
    S = [("若同位角相等，則 L∥M。", True), ("若 L∥M，則同位角相等。", True),
         ("同位角相等是 L∥M 的充要條件。", True), ("若 L 與 M 不平行，則同位角仍可能相等。", False),
         ("若同位角互補，則 L∥M 一定成立。", False), ("同位角相等只是 L∥M 的必要條件，並非充分條件。", False)]
    if r.random() < 0.5:
        t, v = r.choice(S)
        t = pre + t
    else:
        x = r.choice([k for k in range(40, 141) if k != 90])
        y = r.choice([k for k in range(40, 141) if k != x])
        same = r.random() < 0.5
        y2 = x if same else y
        concl = r.choice(["L∥M", "L 與 M 不平行"])
        v = (same and concl == "L∥M") or ((not same) and concl != "L∥M")
        t = pre + f"∠1、∠2 為同位角，∠1＝{x}°，∠2＝{y2}°，所以 {concl}。"
    return yn("ch4_c03", seed, "判斷下列敘述是否正確：" + t, v, {"statement": t, "truth": v},
              ["同一平面上，兩相異直線被截線所截：同位角相等 ⇔ 兩直線平行。", "依此判斷敘述：" + ("正確。" if v else "錯誤。")])


# ---------------- ch4_u01 ----------------
def g_u01(r, seed):
    typ = r.choice(["corr", "alt", "same"])
    while True:
        t1 = r.randint(55, 80)
        t2 = t1 + r.randint(15, 38)
        if t2 != 90 and t1 != 90 and t2 <= 120:
            break
    H = 260
    cx, dx_ = 0, 300
    cv = Cv()
    ends = {}
    for k, (tau, x0) in enumerate(((t1, cx), (t2, dx_))):
        u = pol(tau)
        low = (x0, 0)
        up = (x0 + H / math.tan(rad(tau)), H)
        ends[k] = (low, up)
        cv.line(ad(low, -90, u), ad(up, 110, u))
    lo = -150
    hi = dx_ + 380
    cv.line((lo, H), (hi, H))
    cv.line((lo, 0), (hi, 0))
    cv.txt((hi + 35, H), "L")
    cv.txt((hi + 35, 0), "M")
    for (low, up), n1, n2 in ((ends[0], "C", "A"), (ends[1], "D", "B")):
        cv.vtx(n1, low, (0, -36), True)
        cv.vtx(n2, up, (0, 36), True)
    cv.txt(ad(ends[0][1], 190, pol(t1)), "T1")
    cv.txt(ad(ends[1][1], 190, pol(t2)), "T2")
    spec = {"corr": ((0, "t"), (0, "t")), "alt": ((180, 180), (0, "t")), "same": ((180, 180), ("t", 180))}[typ]

    def rays(k, tau, up):
        (a1, a2) = spec[0] if up else spec[1]
        f = lambda v: v
        if typ == "corr":
            return (0, tau)
        if typ == "alt":
            return (180, 180 + tau) if up else (0, tau)
        return (180, 180 + tau) if up else (tau, 180)

    nm = [("1", "2", t1, ends[0]), ("3", "4", t2, ends[1])]
    for n_up, n_lo, tau, (low, up) in nm:
        ra = rays(0, tau, True)
        rb = rays(0, tau, False)
        cv.arc(up, ra[0], ra[1], 55, "∠" + n_up)
        cv.arc(low, rb[0], rb[1], 55, "∠" + n_lo)
    sum_t = typ == "same"
    rel_ok = "∠1＋∠2＝180°" if sum_t else "∠1＝∠2"
    rel_bad = "∠1＝∠2" if sum_t else "∠1＋∠2＝180°"
    texts = [rel_ok + "（L∥M，T1 為截線）", rel_bad + "（L∥M，T1 為截線）", "∠1＝∠3（因為 L∥M）",
             "∠2＝∠4（因為 L∥M）"]
    ch, ans = pick(r, texts, 0)
    rn = {"corr": "同位角", "alt": "內錯角", "same": "同側內角"}[typ]
    stem = (f"L∥M，T1、T2 為兩條不平行的截線（見圖）。∠1、∠2 為 T1 截 L、M 所成的{rn}，"
            f"∠3、∠4 為 T2 截 L、M 所成的對應位置的{rn}。已知 ∠1＝{t1}°，∠3＝{t2}°。下列哪一個關係一定成立？")
    g = {"angle1": t1, "angle3": t2, "T1_direction_deg": t1, "T2_direction_deg": t2, "coordinates": cv.pt,
         "L": f"y={H}", "M": "y=0", "relation": rn}
    steps = [f"∠1、∠2 為 T1 所截的{rn}，L∥M，故" + ("互補。" if sum_t else "相等。"),
             f"∠1＝{t1}°≠∠3＝{t2}°，且 ∠2、∠4 也因此不相等，其餘選項皆不成立。"]
    return R("ch4_u01", seed, stem, "single_choice", ans, g, steps, choices=ch, diagram=cv.svg())


# ---------------- ch4_k01 ----------------
def g_k01(r, seed):
    x = r.randint(30, 80)
    stem = (f"∠A 與 ∠B 的兩邊分別平行（兩角的位置與開口方向未指定），且 ∠A 為銳角，∠A＝{x}°。"
            f"∠B 的度數有哪兩種可能？請由小到大填入。")
    g = {"angleA": x, "orientation": "未指定", "sides": "兩邊分別平行"}
    steps = ["兩邊分別平行的兩角，若開口方向相同（或兩邊都反向）則相等；若一邊同向、一邊反向則互補。",
             f"∠B＝{x}° 或 {180 - x}°。"]
    return R("ch4_k01", seed, stem, "multi_field", {"smaller": str(x), "larger": str(180 - x)}, g, steps,
             fields=num_fields(("smaller", "較小的可能度數"), ("larger", "較大的可能度數")))


# ---------------- ch4_k02 ----------------
def g_k02(r, seed):
    while True:
        al = r.randint(40, 80)
        ga = r.randint(40, 140)
        if 95 <= al + ga <= 250:
            break
    L1, L2 = 170, 150
    P = (0, 0)
    Q = ad(P, L1, pol(-al))
    Rr = ad(Q, L2, pol(-al - 90))
    L3 = 100 / math.sin(rad(ga))
    S = ad(Rr, L3, pol(ga - 180))
    X = (130, 0)
    Y = (S[0] + 130, S[1])
    cv = Cv(r.random() < 0.5)
    xs = [P[0], Q[0], Rr[0], S[0], X[0], Y[0]]
    lo, hi = min(xs) - 90, max(xs) + 90
    cv.line((lo, 0), (hi, 0))
    cv.line((lo, S[1]), (hi, S[1]))
    cv.pl([P, Q, Rr, S], 5, "#06c")
    cv.vtx("P", P, (0, 36))
    cv.vtx("X", X, (0, 36))
    cv.vtx("Q", Q, (40, 0))
    cv.vtx("R", Rr, (-40, 0))
    cv.vtx("S", S, (0, -36))
    cv.vtx("Y", Y, (0, -36))
    uP, uR = pol(180 - al), pol(-al - 90)
    q1 = ad(Q, 28, uP)
    q2 = ad(q1, 28, uR)
    q3 = ad(Q, 28, uR)
    cv.pl([q1, q2, q3], 3, "#b00")
    cv.txt((hi + 35, 0), "L")
    cv.txt((hi + 35, S[1]), "M")
    cv.arc(P, -al, 0, 55, f"{al}°")
    cv.arc(S, 0, ga, 55, f"{ga}°")
    cv.arc(Rr, ga - 180, 90 - al, 45, "?", 85)
    ans = 270 - al - ga
    stem = (f"L∥M，折線 P-Q-R-S 的 P 在 L 上、S 在 M 上，Q、R 在 L、M 之間，∠PQR＝90°。"
            f"X 在 L 上、Y 在 M 上，射線 PX 與 SY 同方向，∠XPQ＝{al}°，∠YSR＝{ga}°。求 ∠QRS。")
    g = {"angle_XPQ": al, "angle_YSR": ga, "angle_PQR": 90, "coordinates": cv.pt, "PX_SY": "同方向（平行於 L）"}
    steps = ["過 R 作 RV∥L，V 與 X 同方向（RV∥M）。",
             f"過 Q 作 L 的平行線，由內錯角與 ∠PQR＝90° 得 ∠QRV＝90°−{al}°＝{90 - al}°（內錯角）。",
             f"∠VRS＝180°−∠YSR＝{180 - ga}°（同側內角互補）。",
             f"∠QRS＝{90 - al}°＋{180 - ga}°＝{ans}°。"]
    return R("ch4_k02", seed, stem, "number", str(ans), g, steps, diagram=cv.svg())


# ---------------- ch4_k04 ----------------
def tri_inc(A, B, C):
    a = math.dist(B, C)
    b = math.dist(C, A)
    c = math.dist(A, B)
    s = a + b + c
    I = ((a * A[0] + b * B[0] + c * C[0]) / s, (a * A[1] + b * B[1] + c * C[1]) / s)
    t = I[1] / A[1]
    D = (B[0] + t * (A[0] - B[0]), I[1])
    E = (C[0] + t * (A[0] - C[0]), I[1])
    return I, D, E


def inc_fig(A, B, C):
    I, D, E = tri_inc(A, B, C)
    cv = Cv()
    cv.pl([A, B, C], 5, "#06c", closed=True)
    cv.line(D, E, 4, "#080")
    cv.line(B, I, 3, "#b00")
    cv.line(C, I, 3, "#b00")
    cv.vtx("A", A, (0, 36))
    cv.vtx("B", B, (-32, -32))
    cv.vtx("C", C, (32, -32))
    cv.vtx("D", D, (-36, 0))
    cv.vtx("E", E, (36, 0))
    cv.vtx("I", I, (0, -38))
    return cv, I, D, E


def g_k04a(r, seed):
    while True:
        Bd = r.choice(range(44, 81, 2))
        Cd = r.choice(range(44, 81, 2))
        if 80 <= Bd + Cd <= 130:
            break
    a = 500
    Ad = 180 - Bd - Cd
    c = a * math.sin(rad(Cd)) / math.sin(rad(Ad))
    B = (0, 0)
    C = (a, 0)
    A = (c * math.cos(rad(Bd)), c * math.sin(rad(Bd)))
    cv, I, D, E = inc_fig(A, B, C)
    for rr in (60, 72):
        cv.arc(B, 0, Bd / 2, rr)
        cv.arc(B, Bd / 2, Bd, rr)
        cv.arc(C, 180 - Cd, 180 - Cd / 2, rr)
        cv.arc(C, 180 - Cd / 2, 180, rr)
    cv.arc(B, 0, Bd, 110, f"{Bd}°", 150, "#555")
    cv.arc(C, 180 - Cd, 180, 110, f"{Cd}°", 150, "#555")
    cv.arc(I, 180, 180 + Bd / 2, 45, "∠1", 95)
    cv.arc(I, -Cd / 2, 0, 45, "∠2", 95)
    stem = (f"△ABC 中，BI、CI 分別平分 ∠B、∠C 且交於 I；過 I 作 DE∥BC，D 在 AB、E 在 AC。"
            f"∠B＝{Bd}°，∠C＝{Cd}°。圖中 ∠1＝∠DIB，∠2＝∠EIC，求 ∠1、∠2。")
    g = {"angleB": Bd, "angleC": Cd, "I": "∠B、∠C 平分線交點", "DE": "過 I 且 DE∥BC", "coordinates": cv.pt}
    steps = [f"BI 平分 ∠B：∠IBC＝{Bd // 2}°。", f"DE∥BC，∠DIB＝∠IBC＝{Bd // 2}°（內錯角）。",
             f"CI 平分 ∠C：∠ICB＝{Cd // 2}°，∠EIC＝∠ICB＝{Cd // 2}°（內錯角）。"]
    return R("ch4_k04a", seed, stem, "multi_field", {"DIB": str(Bd // 2), "EIC": str(Cd // 2)}, g, steps,
             fields=num_fields(("DIB", "∠DIB"), ("EIC", "∠EIC")), diagram=cv.svg())


def g_k04b(r, seed):
    while True:
        b = r.randint(7, 15)
        c = r.randint(7, 15)
        a = r.randint(abs(b - c) + 3, b + c - 3)
        if a >= 5:
            break
    ax = (c * c + a * a - b * b) / (2 * a)
    ay = math.sqrt(c * c - ax * ax)
    xr = max(a, ax) - min(0, ax)
    sc = min(640 / xr, 560 / ay)
    B = (0, 0)
    C = (a * sc, 0)
    A = (ax * sc, ay * sc)
    cv, I, D, E = inc_fig(A, B, C)
    cv.txt(((A[0] + B[0]) / 2 - 50, (A[1] + B[1]) / 2), str(c))
    cv.txt(((A[0] + C[0]) / 2 + 50, (A[1] + C[1]) / 2), str(b))
    cv.txt((C[0] / 2, -60), str(a))
    ans = b + c
    stem = (f"△ABC 中，AB＝{c}，AC＝{b}，BC＝{a}。I 為內心；過 I 作 DE∥BC，D 在 AB、E 在 AC。"
            f"求△ADE 的周長。")
    g = {"AB": c, "AC": b, "BC": a, "I": "內心", "DE": "過 I 且 DE∥BC", "coordinates": cv.pt}
    steps = ["BI 平分 ∠B，DE∥BC，∠DIB＝∠IBC＝∠DBI，所以 DB＝DI。",
             "同理 EC＝EI，故 DE＝DI＋IE＝DB＋EC。",
             f"△ADE 周長＝AD＋AE＋DE＝(AD＋DB)＋(AE＋EC)＝AB＋AC＝{c}＋{b}＝{ans}。"]
    return R("ch4_k04b", seed, stem, "number", str(ans), g, steps, diagram=cv.svg())


GEN = {
    "41_b01": g_b01,
    "41_b02a": lambda r, s: g_b02(r, s, "a"),
    "41_b02b": lambda r, s: g_b02(r, s, "b"),
    "41_b02c": lambda r, s: g_b02(r, s, "c"),
    "41_b03": g_b03,
    "41_b04": g_b04,
    "41_b05": g_b05,
    "41_b06a": g_b06a,
    "41_b06b": g_b06b,
    "41_m01": g_m01,
    "41_m02": g_m02,
    "ch4_c01": g_c01,
    "ch4_c02": g_c02,
    "ch4_c03": g_c03,
    "ch4_u01": g_u01,
    "ch4_k01": g_k01,
    "ch4_k02": g_k02,
    "ch4_k04a": g_k04a,
    "ch4_k04b": g_k04b,
}


def generate(kind, seed):
    if kind not in GEN:
        raise ValueError("unknown kind: " + str(kind))
    r = random.Random(f"{kind}|{seed}")
    return GEN[kind](r, seed)