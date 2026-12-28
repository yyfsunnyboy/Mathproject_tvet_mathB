import random
import math
from fractions import Fraction


def fs(x):
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def pt(p):
    return [round(p[0], 3), round(p[1], 3)]


def mkch(texts):
    return [{"label": "ABCDEF"[i], "text": t} for i, t in enumerate(texts)]


class Fig:
    def __init__(s, pts, W=640, H=480, pad=90):
        s.W, s.H = W, H
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        mnx, mxx, mny, mxy = min(xs), max(xs), min(ys), max(ys)
        w = max(mxx - mnx, 1e-9)
        h = max(mxy - mny, 1e-9)
        s.k = min((W - 2 * pad) / w, (H - 2 * pad) / h)
        s.ox = (W - s.k * w) / 2 - s.k * mnx
        s.oy = (H + s.k * h) / 2 + s.k * mny
        s.c = ((mnx + mxx) / 2, (mny + mxy) / 2)
        s.b = []

    def P(s, p):
        return (s.ox + s.k * p[0], s.oy - s.k * p[1])

    def line(s, p, q, c="#222", w=3, dash=None):
        x1, y1 = s.P(p)
        x2, y2 = s.P(q)
        d = ' stroke-dasharray="%s"' % dash if dash else ""
        s.b.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%d"%s/>'
                   % (x1, y1, x2, y2, c, w, d))

    def poly(s, pts, c="#222", w=3, dash=None):
        pp = " ".join("%.1f,%.1f" % s.P(p) for p in pts)
        d = ' stroke-dasharray="%s"' % dash if dash else ""
        s.b.append('<polygon points="%s" fill="none" stroke="%s" stroke-width="%d"%s/>' % (pp, c, w, d))

    def dot(s, p, r=5):
        x, y = s.P(p)
        s.b.append('<circle cx="%.1f" cy="%.1f" r="%d" fill="#222"/>' % (x, y, r))

    def txt(s, x, y, t, anchor="middle"):
        s.b.append('<text x="%.1f" y="%.1f" font-size="28" text-anchor="%s" fill="#111">%s</text>'
                   % (x, y, anchor, t))

    def lab(s, t, p, off=36):
        x, y = s.P(p)
        cx, cy = s.P(s.c)
        dx, dy = x - cx, y - cy
        n = math.hypot(dx, dy) or 1.0
        s.txt(x + off * dx / n, y + off * dy / n + 10, t)

    def labto(s, t, p, q, off=30):
        x, y = s.P(p)
        x2, y2 = s.P(q)
        dx, dy = x2 - x, y2 - y
        n = math.hypot(dx, dy) or 1.0
        s.txt(x + off * dx / n, y + off * dy / n + 10, t)

    def svg(s):
        return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">%s</svg>' % (
            s.W, s.H, s.W, s.H, "".join(s.b))


def unit(v):
    n = math.hypot(v[0], v[1])
    return (v[0] / n, v[1] / n)


def inter(p, u, q, v):
    dx, dy = q[0] - p[0], q[1] - p[1]
    det = -u[0] * v[1] + u[1] * v[0]
    s = (-dx * v[1] + v[0] * dy) / det
    return (p[0] + s * u[0], p[1] + s * u[1])


def bis(V, U, W):
    a = unit((U[0] - V[0], U[1] - V[1]))
    b = unit((W[0] - V[0], W[1] - V[1]))
    return (a[0] + b[0], a[1] + b[1])


# ---------------------------------------------------------------- 43_b01a
def g_43_b01a(r):
    al = r.choice([50, 56, 64, 70, 110, 116, 124, 130])
    a = r.randint(5, 8)
    d = r.randint(a + 1, a + 4)
    t = math.radians(al)
    A = (0.0, 0.0)
    B = (float(a), 0.0)
    D = (d * math.cos(t), d * math.sin(t))
    C = (B[0] + D[0], D[1])
    h = t / 2
    AE = a * math.cos(h)
    E = (AE * math.cos(h), AE * math.sin(h))
    f = Fig([A, B, C, D, E])
    f.poly([A, B, C, D])
    f.line(A, E, "#c33")
    f.line(B, E, "#c33")
    f.dot(E)
    for n, p in zip("ABCD", [A, B, C, D]):
        f.lab(n, p)
    x, y = f.P(E)
    f.txt(x, y - 16, "E")
    return {
        "mode": "number",
        "stem": "平行四邊形ABCD中,∠DAB=%d°,AB≠AD 且不是矩形。作∠A與∠B的內角平分線,兩線相交於點E,求∠AEB的度數。" % al,
        "answer": "90",
        "givens": {"shape": "平行四邊形ABCD(頂點依序A,B,C,D)", "angle_DAB": al, "AB": a, "AD": d,
                   "coordinates": {"A": pt(A), "B": pt(B), "C": pt(C), "D": pt(D), "E": pt(E)},
                   "bisectors": "∠DAB與∠ABC的內角平分線交於E"},
        "steps": ["平行四邊形中AD∥BC,故∠A+∠B=180°。",
                  "∠EAB=∠A/2,∠EBA=∠B/2,兩者和為90°。",
                  "△ABE內角和180°,所以∠AEB=180°-90°=90°。"],
        "diagram": f.svg(),
    }


# ---------------------------------------------------------------- 43_b01b
INVALID = ["兩雙對邊分別平行的四邊形", "兩條對角線互相垂直的四邊形", "四邊都相等的四邊形",
           "兩條對角線互相平分的四邊形", "兩雙對邊分別相等的四邊形"]


def g_43_b01b(r):
    al = r.choice([50, 60, 70, 110, 120])
    a = r.randint(5, 8)
    d = r.choice([x for x in range(4, 2 * a) if x != a and 2 * x > a])
    t = math.radians(al)
    A = (0.0, 0.0)
    B = (float(a), 0.0)
    D = (d * math.cos(t), d * math.sin(t))
    C = (B[0] + D[0], D[1])
    V = [A, B, C, D]
    bs = [bis(V[i], V[i - 1], V[(i + 1) % 4]) for i in range(4)]
    E = inter(A, bs[0], B, bs[1])
    F = inter(B, bs[1], C, bs[2])
    G = inter(C, bs[2], D, bs[3])
    H = inter(D, bs[3], A, bs[0])
    pts = {"E": E, "F": F, "G": G, "H": H}
    near = {0: (E, H), 1: (E, F), 2: (F, G), 3: (G, H)}
    f = Fig(V)
    f.poly(V)
    for i in range(4):
        p, q = near[i]
        dp = math.hypot(p[0] - V[i][0], p[1] - V[i][1])
        dq = math.hypot(q[0] - V[i][0], q[1] - V[i][1])
        f.line(V[i], p if dp > dq else q, "#c33")
    f.poly([E, F, G, H], "#888", 2, "8 6")
    mids = {"E": ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2), "F": ((B[0] + C[0]) / 2, (B[1] + C[1]) / 2),
            "G": ((C[0] + D[0]) / 2, (C[1] + D[1]) / 2), "H": ((D[0] + A[0]) / 2, (D[1] + A[1]) / 2)}
    for n in "EFGH":
        f.dot(pts[n], 4)
        f.labto(n, pts[n], mids[n], 30)
    for n, p in zip("ABCD", V):
        f.lab(n, p)
    var = r.randint(1, 2)
    if var == 1:
        known = "已知四邊形EFGH的四個內角都是直角"
        correct = "四個內角都是直角的四邊形"
        bad = [x for x in INVALID]
    else:
        known = "已知四邊形EFGH兩雙對邊分別平行,且∠FEH=90°"
        correct = "有一個內角是直角的平行四邊形"
        bad = [x for x in INVALID]
    opts = [correct] + r.sample(bad, 3)
    r.shuffle(opts)
    ans = "ABCD"[opts.index(correct)]
    stem = ("平行四邊形ABCD中,AB≠AD(不是菱形)。四個內角的內角平分線依序相交於E、F、G、H"
            "(E為∠A、∠B平分線交點,F為∠B、∠C,G為∠C、∠D,H為∠D、∠A)。%s。"
            "下列哪一個條件,能依此已知直接判定EFGH一定是矩形?" % known)
    return {
        "mode": "single_choice", "stem": stem, "answer": ans, "choices": mkch(opts),
        "givens": {"AB": a, "AD": d, "angle_DAB": al, "known": known,
                   "coordinates": {"A": pt(A), "B": pt(B), "C": pt(C), "D": pt(D),
                                   "E": pt(E), "F": pt(F), "G": pt(G), "H": pt(H)},
                   "choice_texts": opts, "correct_text": correct},
        "steps": ["相鄰內角互補,所以相鄰內角平分線的交角為90°,EFGH各角皆為直角。",
                  "矩形的判定:%s。" % correct,
                  "其他選項的條件只能得到平行四邊形、菱形等,不能保證四個角為直角。"],
        "diagram": f.svg(),
    }


# ---------------------------------------------------------------- 43_b02
def g_43_b02(r):
    p, q, s = r.choice([(3, 4, 5), (4, 3, 5), (5, 12, 13), (12, 5, 13), (6, 8, 10), (8, 6, 10),
                        (8, 15, 17), (15, 8, 17), (9, 12, 15), (12, 9, 15), (7, 24, 25), (24, 7, 25)])
    O = (0, 0)
    A = (s, 0)
    B = (s + p, q)
    C = (p, q)
    xm = s + p
    f = Fig([(-0.12 * xm, -0.15 * q), (1.15 * xm, 1.4 * q)])
    f.line((-0.1 * xm, 0), (1.1 * xm, 0), "#555", 2)
    f.line((0, -0.12 * q), (0, 1.3 * q), "#555", 2)
    x, y = f.P((1.1 * xm, 0))
    f.txt(x + 4, y + 36, "x")
    x, y = f.P((0, 1.3 * q))
    f.txt(x + 24, y + 10, "y")
    f.poly([O, A, B, C], "#c33")
    for z in (O, A, B, C):
        f.dot(z)
    x, y = f.P(O)
    f.txt(x - 14, y + 34, "O", "end")
    x, y = f.P(A)
    f.txt(x, y + 40, "A")
    x, y = f.P(B)
    f.txt(x + 14, y - 14, "B", "start")
    x, y = f.P(C)
    f.txt(x - 6, y - 20, "C(%d,%d)" % (p, q), "start")
    return {
        "mode": "multi_field",
        "stem": "坐標平面上,菱形OABC的頂點O為原點,頂點C的坐標為(%d,%d),邊OA落在x軸的正向上(A在x軸正半軸)。求菱形邊長,以及頂點B的坐標(x,y)。" % (p, q),
        "answer": {"length": str(s), "x": str(s + p), "y": str(q)},
        "fields": [{"key": "length", "label": "邊長OA", "mode": "number"},
                   {"key": "x", "label": "B點x坐標", "mode": "number"},
                   {"key": "y", "label": "B點y坐標", "mode": "number"}],
        "givens": {"O": [0, 0], "C": [p, q], "rhombus_vertex_order": "O,A,B,C", "OA_on": "x軸正向"},
        "steps": ["OC=√(%d²+%d²)=%d,菱形四邊等長,所以邊長為%d。" % (p, q, s, s),
                  "OA在x軸正向,A=(%d,0)。" % s,
                  "CB與OA平行且等長,B=C+(%d,0)=(%d,%d)。" % (s, s + p, q)],
        "diagram": f.svg(),
    }


# ---------------------------------------------------------------- 43_b03
def g_43_b03(r):
    m = r.randint(8, 16)
    n = r.randint(6, 13)
    u = m * r.choice([0.3, 0.35, 0.4, 0.62, 0.68])
    A = (0, u)
    C = (0, u - m)
    B = (-n / 2, 0)
    D = (n / 2, 0)
    O = (0, 0)
    f = Fig([A, B, C, D])
    f.poly([A, B, C, D])
    f.line(A, C, "#c33")
    f.line(B, D, "#c33")
    f.dot(O)
    x, y = f.P(O)
    f.txt(x + 22, y - 12, "O")
    f.lab("A", A)
    f.lab("B", B)
    f.lab("C", C)
    f.lab("D", D)
    ar = Fraction(m * n, 2)
    return {
        "mode": "number",
        "stem": "鳶形ABCD中,AB=AD,CB=CD,兩對角線AC、BD相交於O,AC⊥BD,且AC平分BD(O為BD中點)。已知AC=%d,BD=%d,求鳶形ABCD的面積。" % (m, n),
        "answer": fs(ar),
        "givens": {"AC": m, "BD": n, "AB=AD": True, "CB=CD": True, "AC_perp_BD": True, "O_midpoint_of_BD": True,
                   "AO≠OC": True},
        "steps": ["AC⊥BD,面積=兩對角線乘積的一半。", "面積=%d×%d÷2=%s。" % (m, n, fs(ar))],
        "diagram": f.svg(),
    }


# ---------------------------------------------------------------- 43_b04
def g_43_b04(r):
    th = r.choice([20, 25, 30, 35, 40, 50, 55, 60, 65, 70])
    s = 6.0
    t = math.radians(th)
    A = (0.0, 0.0)
    B = (s, 0.0)
    C = (s, s)
    D = (0.0, s)
    E = (s * math.cos(t), s * math.sin(t))
    F = (E[0] - s * math.sin(t), E[1] + s * math.cos(t))
    G = (-s * math.sin(t), s * math.cos(t))
    P = (s * (1 - math.sin(t)) / math.cos(t), s)
    f = Fig([A, B, C, D, E, F, G, P])
    f.poly([A, B, C, D])
    f.poly([A, E, F, G], "#1a5fb4")
    f.dot(P)
    for n, p in (("A", A), ("B", B), ("C", C), ("D", D), ("G", G), ("F", F)):
        f.lab(n, p)
    x, y = f.P(E)
    f.txt(x + 8, y + 40, "E")
    x, y = f.P(P)
    f.txt(x + 14, y - 16, "P", "start")
    ans = 90 - th
    return {
        "mode": "number",
        "stem": "正方形ABCD與正方形AEFG邊長相同,且有共同頂點A,兩者的頂點都依逆時針順序命名。正方形AEFG是由ABCD繞A逆時針旋轉得到,使∠BAE=%d°(E在正方形ABCD內部)。邊EF與邊CD相交於P,求∠CPE的度數(此角小於90°)。" % th,
        "answer": str(ans),
        "givens": {"side": 6, "rotation_deg_ccw": th, "coordinates": {"A": pt(A), "B": pt(B), "C": pt(C), "D": pt(D),
                                                                           "E": pt(E), "F": pt(F), "G": pt(G), "P": pt(P)},
                   "angle_BAE": th, "P": "EF與CD的交點"},
        "steps": ["AB⊥BC,AE⊥EF,兩組邊同時旋轉θ=%d°,故EF與BC的夾角為%d°。" % (th, th),
                  "BC⊥CD,所以EF與CD所成的銳角為90°-%d°=%d°。" % (th, ans),
                  "∠CPE為此銳角,答案%d°。" % ans],
        "diagram": f.svg(),
    }


# ---------------------------------------------------------------- 43_b05
CLS = {
    "sq": "正方形(四邊皆等長且四個內角皆為直角)",
    "rect": "矩形(四個內角皆為直角,可能是正方形,也可能不是)",
    "rho": "菱形(四邊皆等長,可能是正方形,也可能不是)",
    "par": "一般平行四邊形(任意兩組對邊分別平行的四邊形,可能是矩形或菱形,也可能不是)",
    "iso": "等腰梯形(恰有一組對邊平行,另一組對邊為等長的兩腰)",
    "kite": "一般鳶形(兩組鄰邊分別相等的四邊形,菱形可視為其特例)",
}


def multi(r, prop, good, steps):
    keys = list(CLS)
    r.shuffle(keys)
    texts = [CLS[k] for k in keys]
    ans = "".join(sorted("ABCDEF"[i] for i, k in enumerate(keys) if k in good))
    stem = ("下列六種四邊形類別中,哪些類別的所有圖形「一定」都具有以下性質:%s?"
            "(請全選。此題問的是各類別必然成立的一般性質,不是互斥分類;只在部分特例才成立者不選。)" % prop)
    return {"mode": "multi_choice", "stem": stem, "answer": ans, "choices": mkch(texts),
            "givens": {"property": prop, "choice_texts": texts, "true_classes": sorted(CLS[k] for k in good),
                       "convention": "梯形為恰一組對邊平行;類別皆指該類全部圖形"},
            "steps": steps}


def g_43_b05a(r):
    return multi(r, "兩組對邊的長度都分別相等", {"sq", "rect", "rho", "par"},
                 ["平行四邊形的兩組對邊分別相等,故平行四邊形、矩形、菱形、正方形都成立。",
                  "等腰梯形只有兩腰相等,一般鳶形只有鄰邊相等,不一定成立。"])


def g_43_b05b(r):
    return multi(r, "兩組對角的角度都分別相等", {"sq", "rect", "rho", "par"},
                 ["平行四邊形的兩組對角分別相等,故其特例矩形、菱形、正方形也成立。",
                  "等腰梯形是同一底上的底角相等,對角不一定相等;一般鳶形只有一組對角相等。"])


def g_43_b05c(r):
    return multi(r, "兩條對角線長度相等", {"sq", "rect", "iso"},
                 ["矩形(含正方形)與等腰梯形的對角線等長。",
                  "一般平行四邊形、菱形的對角線不一定等長;一般鳶形也不一定。"])


def g_43_b05d(r):
    return multi(r, "兩條對角線互相垂直", {"sq", "rho", "kite"},
                 ["菱形(含正方形)與鳶形的對角線互相垂直。",
                  "矩形、一般平行四邊形、等腰梯形的對角線不一定垂直。"])


# ---------------------------------------------------------------- 43_b06
def g_43_b06(r):
    a = r.randint(3, 9)
    b = a + r.randint(2, 10)
    ratio = Fraction(3 * a + b, a + 3 * b)
    x0 = (b - a) * r.choice([0.2, 0.35, 0.5])
    h = max(4.0, (a + b) / 3.0)
    B = (0.0, 0.0)
    C = (float(b), 0.0)
    A = (x0, h)
    D = (x0 + a, h)

    def mix(P, Q, k):
        return (P[0] + (Q[0] - P[0]) * k, P[1] + (Q[1] - P[1]) * k)
    E, G = mix(A, B, 0.25), mix(A, B, 0.75)
    F, H = mix(D, C, 0.25), mix(D, C, 0.75)
    f = Fig([A, B, C, D])
    f.poly([A, B, C, D])
    f.line(E, F, "#c33")
    f.line(G, H, "#c33")
    for n, p in (("A", A), ("B", B), ("C", C), ("D", D), ("E", E), ("F", F), ("G", G), ("H", H)):
        f.dot(p, 4)
        f.lab(n, p, 34)
    return {
        "mode": "number",
        "stem": "梯形ABCD中,AD∥BC,AD=%d,BC=%d。在腰AB上取E、G,在腰DC上取F、H,使AE=AB的1/4,AG=AB的3/4,DF=DC的1/4,DH=DC的3/4。"
                "求EF與GH長度的比值 EF/GH(以最簡分數表示)。" % (a, b),
        "answer": fs(ratio),
        "givens": {"AD": a, "BC": b, "AD_parallel_BC": True, "AE/AB": "1/4", "AG/AB": "3/4", "DF/DC": "1/4",
                   "DH/DC": "3/4", "coordinates": {"A": pt(A), "B": pt(B), "C": pt(C), "D": pt(D)}},
        "steps": ["EF、GH都平行於兩底,長度隨距上底的比例線性變化。",
                  "EF=%d+(%d-%d)×1/4=%s;GH=%d+(%d-%d)×3/4=%s。" % (
                      a, b, a, fs(Fraction(3 * a + b, 4)), a, b, a, fs(Fraction(a + 3 * b, 4))),
                  "EF/GH=%s。" % fs(ratio)],
        "diagram": f.svg(),
    }


# ---------------------------------------------------------------- 43_m01
def g_43_m01(r):
    g = r.choice([x for x in range(64, 117, 2) if x != 90])
    s = 6.0
    t = math.radians(g)
    C = (0.0, 0.0)
    D = (s, 0.0)
    B = (s * math.cos(t), s * math.sin(t))
    A = (B[0] + D[0], B[1] + D[1])
    E = (s / 2, s * math.sqrt(3) / 2)
    f = Fig([A, B, C, D])
    f.poly([A, B, C, D])
    for z in (A, B, C, D):
        f.line(E, z, "#c33", 2)
    f.dot(E)
    f.lab("A", A)
    f.lab("B", B)
    f.lab("C", C)
    f.lab("D", D)
    x, y = f.P(E)
    f.txt(x, y - 16, "E")
    a1 = 120 - g // 2
    a2 = 30 + g // 2
    return {
        "mode": "multi_field",
        "stem": "菱形ABCD中,∠BCD=%d°(即BC與CD的夾角)。以邊CD為一邊,向菱形內部作正三角形CDE,連接EA、EB。求∠CEB與∠DEA的度數。" % g,
        "answer": {"CEB": str(a1), "DEA": str(a2)},
        "fields": [{"key": "CEB", "label": "∠CEB(度)", "mode": "number"},
                   {"key": "DEA", "label": "∠DEA(度)", "mode": "number"}],
        "givens": {"angle_BCD": g, "rhombus_vertex_order": "A,B,C,D", "triangle_CDE": "正三角形,E在菱形內部",
                   "coordinates": {"A": pt(A), "B": pt(B), "C": pt(C), "D": pt(D), "E": pt(E)}},
        "steps": ["CE=CD=CB,∠BCE=%d°-60°=%d°,△CBE為等腰三角形,∠CEB=(180°-%d°)÷2=%d°。" % (g, g - 60, g - 60, a1),
                  "∠ADC=180°-%d°=%d°,∠ADE=%d°-60°=%d°,DA=DE,∠DEA=(180°-%d°)÷2=%d°。" % (
                      g, 180 - g, 180 - g, 120 - g, 120 - g, a2)],
        "diagram": f.svg(),
    }


# ---------------------------------------------------------------- 43_m02
def g_43_m02(r):
    a0, b0, c0 = r.choice([(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (12, 35, 37)])
    k = r.choice([1, 1, 2]) if c0 <= 13 else 1
    a, b, c = a0 * k, b0 * k, c0 * k
    h = Fraction(a * b, c)
    bh = Fraction(a * a, c)
    cd = c - 2 * bh
    mid = (c + cd) / 2
    A = (0.0, 0.0)
    B = (float(c), 0.0)
    C = (float(c - bh), float(h))
    D = (float(bh), float(h))
    f = Fig([A, B, C, D])
    f.poly([A, B, C, D])
    f.line(A, C, "#c33", 2, "8 6")
    f.lab("A", A)
    f.lab("B", B)
    f.lab("C", C)
    f.lab("D", D)
    return {
        "mode": "multi_field",
        "stem": "等腰梯形ABCD中,AB∥CD,AB為較長底,AB=%d,腰BC=%d,且對角線AC⊥BC。求梯形的高、較短底CD,以及中線長。" % (c, a),
        "answer": {"height": fs(h), "CD": fs(cd), "midsegment": fs(mid)},
        "fields": [{"key": "height", "label": "梯形的高", "mode": "number"},
                   {"key": "CD", "label": "較短底CD", "mode": "number"},
                   {"key": "midsegment", "label": "中線長", "mode": "number"}],
        "givens": {"AB": c, "BC": a, "AD=BC": True, "AB_parallel_CD": True, "AC_perp_BC": True,
                   "coordinates": {"A": pt(A), "B": pt(B), "C": pt(C), "D": pt(D)}},
        "steps": ["直角△ACB中,斜邊AB=%d,BC=%d,AC=%d。" % (c, a, b),
                  "高=BC×AC÷AB=%s;BC在AB上的射影BH=BC²÷AB=%s。" % (fs(h), fs(bh)),
                  "CD=AB-2BH=%s;中線=(AB+CD)÷2=%s。" % (fs(cd), fs(mid))],
        "diagram": f.svg(),
    }


# ---------------------------------------------------------------- yes/no
def yn(r, tr, fa, intro):
    truth = r.random() < 0.5
    st, why = r.choice(tr if truth else fa)
    return {"mode": "yes_no", "stem": intro + st, "answer": "A" if truth else "B",
            "choices": [{"label": "A", "text": "正確"}, {"label": "B", "text": "錯誤"}],
            "givens": {"statement": st, "truth_value": truth},
            "steps": [why]}


def g_ch4_c07(r):
    tr = [("菱形的兩條對角線互相垂直,而且互相平分。", "菱形是平行四邊形,對角線互相平分;又四邊相等,對角線互相垂直。"),
          ("若四邊形是菱形,則它的兩條對角線會互相垂直平分。", "這是菱形的對角線性質。"),
          ("兩條對角線互相垂直且互相平分的四邊形是菱形。", "互相平分得平行四邊形,再加對角線垂直得鄰邊相等,故為菱形。")]
    fa = [("菱形的兩條對角線一定等長。", "只有正方形的對角線才等長,一般菱形不等長。"),
          ("菱形的兩條對角線互相垂直,但不一定互相平分。", "菱形是平行四邊形,對角線一定互相平分。"),
          ("兩條對角線互相垂直的四邊形一定是菱形。", "鳶形的對角線也互相垂直,但鄰邊不一定全等。"),
          ("菱形的對角線一定互相垂直且等長。", "一般菱形對角線不等長。")]
    return yn(r, tr, fa, "判斷下列敘述是否正確:")


def g_ch4_c08(r):
    tr = [("兩條對角線互相平分的四邊形一定是平行四邊形,但不一定是矩形。", "對角線互相平分可判定平行四邊形;矩形還需對角線等長或有直角。"),
          ("若四邊形的兩條對角線互相平分,則它是平行四邊形;但只憑此條件,不能保證它是矩形。", "一般平行四邊形的對角線互相平分,卻不一定有直角。")]
    fa = [("兩條對角線互相平分的四邊形一定是矩形。", "一般平行四邊形的對角線也互相平分,但不是矩形。"),
          ("兩條對角線互相平分的四邊形不一定是平行四邊形。", "對角線互相平分可以判定為平行四邊形。"),
          ("兩條對角線互相平分的四邊形一定是菱形。", "一般平行四邊形的對角線互相平分,但鄰邊不一定相等。")]
    return yn(r, tr, fa, "判斷下列敘述是否正確:")


# ---------------------------------------------------------------- ch4_k03
def g_ch4_k03(r):
    opts = {12: [(13, 5), (15, 9), (20, 16)], 8: [(10, 6), (17, 15)], 15: [(17, 8), (25, 20)],
            4: [(5, 3)], 6: [(10, 8)]}
    while True:
        h = r.choice(list(opts))
        l1, p1 = r.choice(opts[h])
        l2, p2 = r.choice(opts[h])
        if (p1 + p2) % 2 == 0:
            break
    a = r.randint(4, 9)
    b = a + p1 + p2
    m = (a + b) // 2
    B = (0.0, 0.0)
    C = (float(b), 0.0)
    A = (float(p1), float(h))
    D = (float(p1 + a), float(h))
    E = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
    F = ((D[0] + C[0]) / 2, (D[1] + C[1]) / 2)
    f = Fig([A, B, C, D])
    f.poly([A, B, C, D])
    f.line(E, F, "#c33", 3, "8 6")
    for n, p in (("A", A), ("B", B), ("C", C), ("D", D), ("E", E), ("F", F)):
        f.lab(n, p)
    return {
        "mode": "number",
        "stem": "梯形ABCD中,AD∥BC,E、F分別為腰AB、DC的中點,中線EF=%d,腰AB=%d,腰CD=%d。求梯形ABCD的周長。" % (m, l1, l2),
        "answer": str(2 * m + l1 + l2),
        "givens": {"EF": m, "AB": l1, "CD": l2, "AD_parallel_BC": True, "E_F_midpoints_of_legs": True,
                   "coordinates": {"A": pt(A), "B": pt(B), "C": pt(C), "D": pt(D)}},
        "steps": ["中線長=(上底+下底)÷2,所以AD+BC=2×%d=%d。" % (m, 2 * m),
                  "周長=AD+BC+AB+CD=%d+%d+%d=%d。" % (2 * m, l1, l2, 2 * m + l1 + l2)],
        "diagram": f.svg(),
    }


# ---------------------------------------------------------------- ch4_k05
def g_ch4_k05(r):
    H = {12: {13: 5, 15: 9, 20: 16, 37: 35}, 8: {10: 6, 17: 15}, 15: {17: 8, 25: 20, 39: 36},
         20: {25: 15, 29: 21}, 24: {25: 7, 26: 10, 30: 18}}
    h = r.choice(list(H))
    s1, s2 = r.sample(sorted(H[h]), 2)
    u, v = H[h][s1], H[h][s2]
    A = (0.0, float(u))
    C = (0.0, float(-v))
    B = (float(-h), 0.0)
    D = (float(h), 0.0)
    O = (0.0, 0.0)
    f = Fig([A, B, C, D])
    f.poly([A, B, C, D])
    f.line(B, D, "#c33", 2, "8 6")
    f.line(A, C, "#c33", 2, "8 6")
    f.dot(O)
    x, y = f.P(O)
    f.txt(x + 22, y - 12, "O")
    for n, p in (("A", A), ("B", B), ("C", C), ("D", D)):
        f.lab(n, p)
    return {
        "mode": "number",
        "stem": "凸鳶形ABCD中,AB=AD=%d,CB=CD=%d,對角線BD為水平線,AC與BD垂直相交於O(A、C分居BD兩側),且O為BD中點,BO=%d。求鳶形ABCD的面積。" % (s1, s2, h),
        "answer": str(h * (u + v)),
        "givens": {"AB": s1, "AD": s1, "CB": s2, "CD": s2, "BO": h, "OD": h, "AC_perp_BD": True,
                   "coordinates": {"O": [0, 0], "B": [-h, 0], "D": [h, 0], "A": [0, u], "C": [0, -v]}},
        "steps": ["AO=√(%d²-%d²)=%d,CO=√(%d²-%d²)=%d。" % (s1, h, u, s2, h, v),
                  "AC=%d+%d=%d,BD=%d。" % (u, v, u + v, 2 * h),
                  "面積=AC×BD÷2=%d×%d÷2=%d。" % (u + v, 2 * h, h * (u + v))],
        "diagram": f.svg(),
    }


GEN = {
    "43_b01a": g_43_b01a, "43_b01b": g_43_b01b, "43_b02": g_43_b02, "43_b03": g_43_b03,
    "43_b04": g_43_b04, "43_b05a": g_43_b05a, "43_b05b": g_43_b05b, "43_b05c": g_43_b05c,
    "43_b05d": g_43_b05d, "43_b06": g_43_b06, "43_m01": g_43_m01, "43_m02": g_43_m02,
    "ch4_c07": g_ch4_c07, "ch4_c08": g_ch4_c08, "ch4_k03": g_ch4_k03, "ch4_k05": g_ch4_k05,
}


def generate(kind, seed):
    if kind not in GEN:
        raise ValueError("unknown kind: %s" % kind)
    r = random.Random("%s|%s" % (kind, seed))
    d = GEN[kind](r)
    return {
        "kind": kind,
        "seed": seed,
        "stem": d["stem"],
        "answer_mode": d["mode"],
        "answer": d["answer"],
        "givens": d["givens"],
        "reference_steps": d["steps"],
        "fields": d.get("fields"),
        "choices": d.get("choices"),
        "diagram": d.get("diagram"),
        "table_data": None,
    }