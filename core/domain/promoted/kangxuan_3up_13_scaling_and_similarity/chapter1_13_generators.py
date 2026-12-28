import random
import math
from fractions import Fraction
from decimal import Decimal
from itertools import combinations


def fs(x):
    x = x if isinstance(x, Fraction) else Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def dec(x):
    x = x if isinstance(x, Fraction) else Fraction(x)
    d = x.denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    if d != 1:
        return fs(x)
    if x.denominator == 1:
        return str(x.numerator)
    s = format(Decimal(x.numerator) / Decimal(x.denominator), "f")
    return s.rstrip("0").rstrip(".") if "." in s else s


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


class Svg:
    def __init__(self, w, h):
        self.w, self.h, self.items = int(w), int(h), []

    def line(self, p, q, sw=3, color="#222222", dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.items.append(
            f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{color}" stroke-width="{sw}"{d}/>')

    def poly(self, pts, fill="none", color="#222222", sw=3):
        s = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        self.items.append(f'<polygon points="{s}" fill="{fill}" stroke="{color}" stroke-width="{sw}"/>')

    def rect(self, x, y, w, h, fill="none", color="#222222", sw=3):
        self.items.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" stroke="{color}" stroke-width="{sw}"/>')

    def circle(self, c, r, fill="#222222"):
        self.items.append(f'<circle cx="{c[0]:.1f}" cy="{c[1]:.1f}" r="{r}" fill="{fill}"/>')

    def text(self, p, s, size=28, anchor="middle", color="#111111"):
        self.items.append(
            f'<text x="{p[0]:.1f}" y="{p[1] + size * 0.35:.1f}" font-size="{size}" font-family="sans-serif" '
            f'text-anchor="{anchor}" fill="{color}">{esc(s)}</text>')

    def render(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
                f'width="{self.w}" height="{self.h}"><rect x="0" y="0" width="{self.w}" height="{self.h}" fill="#ffffff"/>'
                + "".join(self.items) + "</svg>")


def fit(pts, W, H, m):
    xs = [p[0] for p in pts.values()]
    ys = [p[1] for p in pts.values()]
    w = (max(xs) - min(xs)) or 1
    h = (max(ys) - min(ys)) or 1
    sc = min((W - 2 * m) / w, (H - 2 * m) / h)
    ox = (W - w * sc) / 2
    oy = (H - h * sc) / 2
    return {k: (ox + (p[0] - min(xs)) * sc, H - (oy + (p[1] - min(ys)) * sc)) for k, p in pts.items()}, sc


def cen(pts):
    pts = list(pts)
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


def lab(sv, P, name, C, d=36):
    dx, dy = P[0] - C[0], P[1] - C[1]
    n = math.hypot(dx, dy) or 1
    sv.text((P[0] + dx / n * d, P[1] + dy / n * d), name)


def sidelab(sv, P, Q, s, C, d=32):
    mx, my = (P[0] + Q[0]) / 2, (P[1] + Q[1]) / 2
    dx, dy = Q[0] - P[0], Q[1] - P[1]
    n = math.hypot(dx, dy) or 1
    nx, ny = -dy / n, dx / n
    if (mx + nx - C[0]) ** 2 + (my + ny - C[1]) ** 2 < (mx - C[0]) ** 2 + (my - C[1]) ** 2:
        nx, ny = -nx, -ny
    sv.text((mx + nx * d, my + ny * d), s)


def anglab(sv, V, C, s, d=82):
    dx, dy = C[0] - V[0], C[1] - V[1]
    n = math.hypot(dx, dy) or 1
    sv.text((V[0] + dx / n * d, V[1] + dy / n * d), s)


def ang(P, Q, R):
    v1 = (P[0] - Q[0], P[1] - Q[1])
    v2 = (R[0] - Q[0], R[1] - Q[1])
    c = (v1[0] * v2[0] + v1[1] * v2[1]) / (math.hypot(*v1) * math.hypot(*v2))
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def tri_angles(P, Q, R):
    return sorted([ang(Q, P, R), ang(P, Q, R), ang(P, R, Q)])


def sim_diff(t1, t2):
    a, b = tri_angles(*t1), tri_angles(*t2)
    return max(abs(x - y) for x, y in zip(a, b))


def pg(pts):
    return [f"{k}=({v[0]:.3f}, {v[1]:.3f})" for k, v in pts.items()]


def mk_choices(r, items):
    items = list(items)
    r.shuffle(items)
    labels = "ABCDEF"
    ch = [{"label": labels[i], "text": t} for i, (t, c) in enumerate(items)]
    ans = "".join(labels[i] for i, (t, c) in enumerate(items) if c)
    return ch, ans


def _out(kind, seed, stem, mode, answer, givens, steps, fields=None, choices=None, diagram=None):
    return {"kind": kind, "seed": seed, "stem": stem, "answer_mode": mode, "answer": answer,
            "givens": givens, "reference_steps": steps, "fields": fields, "choices": choices,
            "diagram": diagram, "table_data": None}


def lin(a, b, c):
    s = ("" if a == 1 else str(a)) + "x+" + ("" if b == 1 else str(b)) + "y"
    if c > 0:
        s += f"+{c}"
    elif c < 0:
        s += f"-{-c}"
    return s


YN = [{"label": "A", "text": "正確"}, {"label": "B", "text": "錯誤"}]
CN = {3: "三", 4: "四", 5: "五", 6: "六", 7: "七", 8: "八"}


# ---------------------------------------------------------------- 13_b01
def g_b01(r, kind, seed):
    p = r.choice([35, 40, 45, 60, 75, 80, 90, 120, 125, 140, 150, 160, 175, 250])
    n = r.choice([4, 5, 6])
    nm = "ABCDEF"[:n]
    pr = "".join(c + "'" for c in nm)
    i = r.randrange(n)
    X, Y = nm[i], nm[(i + 1) % n]
    a = r.randint(3, 24)
    an = r.choice(list(range(75, 170, 5)))
    side = Fraction(a * p, 100)
    stem = (f"多邊形 {nm} 依 {p}% 的比例縮放,得到多邊形 {pr}({X}'{Y}' 為 {X}{Y} 的對應邊)。"
            f"已知 {X}{Y}={a} cm,∠{Y}={an}°。求 {X}'{Y}' 的長度(cm)與 ∠{Y}' 的度數。"
            f"邊長請寫成整數或最簡分數(如 7/2),角度只寫數字、不含單位。")
    fields = [{"key": "side", "label": f"{X}'{Y}' 的長度(cm,整數或最簡分數)", "mode": "number"},
              {"key": "angle", "label": f"∠{Y}' 的度數(只寫數字)", "mode": "number"}]
    givens = [f"縮放比例 {p}%", f"多邊形 {nm} 為 {n} 邊形", f"{X}{Y}={a} cm", f"∠{Y}={an}°"]
    steps = [f"縮放後對應邊長 = 原長 × {p}/100,{X}'{Y}' = {a}×{p}/100 = {fs(side)} cm",
             f"縮放後形狀相同,對應角相等,∠{Y}'=∠{Y}={an}°"]
    return _out(kind, seed, stem, "multi_field", {"side": fs(side), "angle": str(an)}, givens, steps, fields=fields)


# ---------------------------------------------------------------- 13_b02
def g_b02(r, kind, seed):
    square = r.random() < 0.4
    while True:
        if square:
            W = H = r.randint(6, 14)
        else:
            W, H = r.randint(6, 16), r.randint(5, 12)
            if abs(W - H) < 2:
                continue
        t = r.randint(1, max(1, (min(W, H) - 1) // 2))
        if 2 * t < min(W, H):
            break
    w, h = W - 2 * t, H - 2 * t
    similar = (W * h == H * w)
    claim = r.random() < 0.5
    stmt = "內框矩形與外框矩形相似" if claim else "內框矩形與外框矩形不相似"
    ans = "A" if similar == claim else "B"
    stem = (f"一張矩形卡片外框的水平邊長 {W} cm、鉛直邊長 {H} cm,四邊各向內縮 {t} cm,得到與外框同心、"
            f"邊互相平行的內框矩形。判斷敘述是否正確:「{stmt}」。")
    sc = min(560 / W, 300 / H)
    cw, ch = W * sc, H * sc
    Wc = 760
    x0, y0 = (Wc - cw) / 2, 90
    sv = Svg(Wc, int(y0 + ch + 120))
    sv.rect(x0, y0, cw, ch, fill="#e8f1ff")
    sv.rect(x0 + t * sc, y0 + t * sc, w * sc, h * sc, fill="#ffffff")
    sv.text((Wc / 2, 45), f"外框 {W} cm × {H} cm")
    sv.text((Wc / 2, y0 + ch + 40), f"四邊各內縮 {t} cm")
    sv.text((Wc / 2, y0 + ch + 85), f"內框 {w} cm × {h} cm")
    givens = [f"外框 {W}×{H} cm", f"內縮 {t} cm", f"內框 {w}×{h} cm", f"敘述:{stmt}", "A=正確,B=錯誤"]
    steps = [f"內框邊長為 {w}、{h},外框比 {W}:{H},內框比 {w}:{h}",
             f"對應邊比相等 ⇔ {W}×{h} = {H}×{w};此處 {W * h} {'=' if similar else '≠'} {H * w},故{'相似' if similar else '不相似'}",
             f"敘述{'正確' if ans == 'A' else '錯誤'}"]
    return _out(kind, seed, stem, "yes_no", ans, givens, steps, choices=YN, diagram=sv.render())


# ---------------------------------------------------------------- 13_b03
def g_b03(r, kind, seed):
    n1, n2 = r.sample([5, 6, 7, 8], 2)
    trues = ["兩個正方形", f"兩個正{CN[n1]}邊形", "兩個等邊三角形", "兩個等腰直角三角形"]
    falses = ["兩個矩形", "兩個菱形", "兩個各內角都相等的五邊形", "兩個各內角都相等的六邊形",
              f"一個正{CN[n1]}邊形與一個正{CN[n2]}邊形", "兩個平行四邊形", "兩個等腰三角形"]
    k = r.choice([1, 2, 3])
    items = [(t, True) for t in r.sample(trues, k)] + [(t, False) for t in r.sample(falses, 5 - k)]
    ch, ans = mk_choices(r, items)
    stem = "下列各選項中,哪些選項的兩個圖形「一定相似」?(複選,請選出所有正確選項,答案以字母連寫,如 ACE)"
    givens = [f"{c['label']}:{c['text']}" for c in ch]
    steps = ["正方形、同邊數正多邊形、等邊三角形、等腰直角三角形的角度固定且邊長成比例,一定相似",
             "矩形、菱形、平行四邊形、等腰三角形、各角相等但邊長不定的多邊形,形狀可不同,不一定相似",
             f"一定相似的選項:{ans}"]
    return _out(kind, seed, stem, "multi_choice", ans, givens, steps, choices=ch)


# ---------------------------------------------------------------- 13_b04
def g_b04(r, kind, seed):
    while True:
        x, y = r.randint(2, 9), r.randint(2, 9)
        a, b, d, e = [r.randint(1, 4) for _ in range(4)]
        if a * e - b * d == 0:
            continue
        c, f = r.randint(-3, 4), r.randint(-3, 4)
        m, n = r.choice([(2, 3), (3, 2), (3, 4), (4, 3), (2, 5), (5, 2), (3, 5), (5, 3), (4, 5), (5, 4)])
        s1, e2 = a * x + b * y + c, d * x + e * y + f
        if s1 <= 0 or e2 <= 0 or (s1 * n) % m or (e2 * m) % n:
            continue
        e1, s2 = s1 * n // m, e2 * m // n
        t3, t4 = r.randint(2, 8), r.randint(2, 8)
        s3, s4, e3, e4 = m * t3, m * t4, n * t3, n * t4
        S = [s1, s2, s3, s4]
        if max(S) * 2 >= sum(S):
            continue
        break
    P1, P2 = sum(S), e1 + e2 + e3 + e4
    small = min(P1, P2)
    stem = (f"四邊形 ABCD ∼ 四邊形 EFGH(A↔E,B↔F,C↔G,D↔H)。AB=({lin(a, b, c)}) cm,BC={s2} cm,CD={s3} cm,DA={s4} cm;"
            f"EF={e1} cm,FG=({lin(d, e, f)}) cm,GH={e3} cm,HE={e4} cm。已知 x、y 為正數。"
            f"求 x、y 的值,以及兩個四邊形中較小者的周長(cm)。答案請寫整數或最簡分數。")
    fields = [{"key": "x", "label": "x 的值", "mode": "number"},
              {"key": "y", "label": "y 的值", "mode": "number"},
              {"key": "perimeter", "label": "較小四邊形的周長(cm)", "mode": "number"}]
    givens = [f"AB={lin(a, b, c)}", f"BC={s2}", f"CD={s3}", f"DA={s4}",
              f"EF={e1}", f"FG={lin(d, e, f)}", f"GH={e3}", f"HE={e4}", "ABCD∼EFGH,對應順序 A-E,B-F,C-G,D-H", "x>0,y>0"]
    steps = [f"由 CD:GH = {s3}:{e3} = {m}:{n},得相似比 ABCD:EFGH = {m}:{n}",
             f"AB:EF = {m}:{n} ⇒ {lin(a, b, c)} = {s1}(因 EF={e1})",
             f"BC:FG = {m}:{n} ⇒ {lin(d, e, f)} = {e2}(因 BC={s2})",
             f"聯立解得 x={x},y={y}",
             f"ABCD 周長 {P1},EFGH 周長 {P2},較小者為 {small}"]
    return _out(kind, seed, stem, "multi_field", {"x": str(x), "y": str(y), "perimeter": str(small)},
                givens, steps, fields=fields)


# ---------------------------------------------------------------- shared triangle BDP / PEC
def _bdp(r, t=None):
    last = None
    for _ in range(500):
        ax = r.choice([2.0, 2.5, 3.0, 3.5, 6.5, 7.0, 7.5, 8.0])
        ay = r.choice([5.5, 6.0, 6.5, 7.0, 7.5, 8.0])
        tt = t if t is not None else r.choice([0.3, 0.35, 0.4, 0.6, 0.65, 0.7])
        L = 10.0
        B, C, A, P = (0.0, 0.0), (L, 0.0), (ax, ay), (L * tt, 0.0)
        D = (tt * ax, tt * ay)
        E = (L + (1 - tt) * (ax - L), (1 - tt) * ay)
        aa, bb, cc = ang(B, A, C), ang(A, B, C), ang(A, C, B)
        last = {"A": A, "B": B, "C": C, "D": D, "E": E, "P": P}
        if abs(aa - bb) > 8 and abs(bb - cc) > 8 and abs(aa - cc) > 8:
            return last
    return last


def _bdp_svg(g, lens=None):
    px, _ = fit(g, 900, 640, 95)
    c = cen([px["A"], px["B"], px["C"]])
    sv = Svg(900, 640)
    sv.poly([px["A"], px["B"], px["C"]], fill="#f4f8ff")
    sv.line(px["D"], px["P"])
    sv.line(px["P"], px["E"])
    for k in "ABCDEP":
        lab(sv, px[k], k, c)
    if lens:
        sidelab(sv, px["B"], px["D"], lens[0], c)
        sidelab(sv, px["P"], px["E"], lens[1], c)
    return sv.render()


def g_b05a(r, kind, seed):
    g = _bdp(r)
    good = ["因 PE∥AB,得 ∠B=∠EPC(同位角);因 PD∥AC,得 ∠BPD=∠C(同位角),故 AA 相似",
            "因 PE∥AB,得 ∠B=∠EPC(同位角);因 PD∥AC、PE∥AB,得 ∠BDP=∠A=∠PEC,故 AA 相似"]
    bad = ["因 AB=AC 得 ∠B=∠C,又 ∠BDP=∠PEC,故 AA 相似",
           "因 ∠BPD=∠EPC(對頂角),又 ∠B=∠PEC,故 AA 相似",
           "因 ∠BDP=∠BPD 且 ∠PEC=∠PCE(等腰),故 AA 相似",
           "因 ∠A=∠BDP 且 ∠A=∠C,故 AA 相似"]
    items = [(r.choice(good), True)] + [(t, False) for t in r.sample(bad, 3)]
    ch, ans = mk_choices(r, items)
    stem = "如圖,△ABC 中,D 在 AB 上,E 在 AC 上,P 在 BC 上,且 PD∥AC、PE∥AB。下列哪一個理由可以說明 △BDP ∼ △PEC?"
    givens = pg(g) + ["PD∥AC", "PE∥AB", "D 在 AB 上,E 在 AC 上,P 在 BC 上"] + [f"{c['label']}:{c['text']}" for c in ch]
    steps = ["PE∥AB,BC 為截線 ⇒ ∠B=∠EPC;PD∥AC,BC 為截線 ⇒ ∠BPD=∠C",
             "兩組對應角相等,△BDP ∼ △PEC(AA)",
             "其餘選項引用了圖中沒有的等量或不成立的角相等"]
    return _out(kind, seed, stem, "single_choice", ans, givens, steps, choices=ch, diagram=_bdp_svg(g))


def g_b05b(r, kind, seed):
    while True:
        a, b = r.randint(3, 10), r.randint(2, 9)
        if a > b:
            break
    d = r.randint(1, 8)
    k = Fraction(d, a - b)
    tgt = r.choice(["BP", "PC", "BC"])
    val = {"BP": k * a, "PC": k * b, "BC": k * (a + b)}[tgt]
    g = _bdp(r, a / (a + b))
    stem = (f"如圖,△ABC 中,P 在 BC 上,D 在 AB 上,E 在 AC 上,PD∥AC、PE∥AB。已知 BD={a} cm,PE={b} cm,"
            f"且 BP−PC={d} cm。求 {tgt} 的長度(cm)。答案請寫整數或最簡分數。")
    givens = pg(g) + [f"BD={a}", f"PE={b}", f"BP-PC={d}", "PD∥AC", "PE∥AB"]
    steps = ["PE∥AB、PD∥AC ⇒ △BDP ∼ △PEC(AA),對應 B↔P,D↔E,P↔C",
             f"BP:PC = BD:PE = {a}:{b},設 BP={a}k,PC={b}k",
             f"BP−PC=({a}−{b})k={d} ⇒ k={fs(k)}",
             f"BP={fs(k * a)},PC={fs(k * b)},BC={fs(k * (a + b))};所求 {tgt}={fs(val)}"]
    return _out(kind, seed, stem, "number", fs(val), givens, steps, diagram=_bdp_svg(g, (str(a), str(b))))


# ---------------------------------------------------------------- 13_b06
def g_b06(r, kind, seed):
    while True:
        num, den = r.choice([(2, 1), (3, 1), (3, 2), (4, 3), (5, 2), (5, 3), (1, 2), (2, 3), (3, 4), (1, 3)])
        u, v = r.randint(1, 4), r.randint(1, 4)
        OA, OB, OC, OD = den * u, den * v, num * u, num * v
        if max(OA, OB, OC, OD) > 12:
            continue
        lo, hi = abs(OA - OB) + 1, OA + OB - 1
        if lo > hi:
            continue
        AB = r.randint(lo, hi)
        break
    CD = Fraction(AB * num, den)
    reverse = CD.denominator == 1 and r.random() < 0.5
    th = math.acos(max(-1, min(1, (OA ** 2 + OB ** 2 - AB ** 2) / (2 * OA * OB))))
    ph = math.radians(r.uniform(10, 40))
    pts = {"A": (OA * math.cos(ph), OA * math.sin(ph)), "B": (OB * math.cos(ph + th), OB * math.sin(ph + th)),
           "C": (-OC * math.cos(ph), -OC * math.sin(ph)), "D": (-OD * math.cos(ph + th), -OD * math.sin(ph + th)),
           "O": (0.0, 0.0)}
    px, _ = fit(pts, 900, 640, 100)
    sv = Svg(900, 640)
    sv.line(px["A"], px["C"])
    sv.line(px["B"], px["D"])
    sv.line(px["A"], px["B"])
    sv.line(px["C"], px["D"])
    O = px["O"]
    for k in "ABCD":
        lab(sv, px[k], k, O)
    sv.text((O[0] + 28, O[1] + 30), "O")
    for k, val in zip("ABCD", (OA, OB, OC, OD)):
        sidelab(sv, O, px[k], str(val), O, 30)
    if reverse:
        sidelab(sv, px["C"], px["D"], str(CD.numerator), O, 30)
        stem = (f"如圖,直線 AC、BD 相交於 O。OA={OA},OC={OC},OB={OB},OD={OD},CD={CD.numerator}(單位 cm)。求 AB 的長度(cm)。")
        ans = AB
        given_extra = f"CD={CD.numerator}"
        goal = "AB"
    else:
        sv_label = str(AB)
        sidelab(sv, px["A"], px["B"], sv_label, O, 30)
        stem = (f"如圖,直線 AC、BD 相交於 O。OA={OA},OC={OC},OB={OB},OD={OD},AB={AB}(單位 cm)。求 CD 的長度(cm)。"
                f"答案請寫整數或最簡分數。")
        ans = CD
        given_extra = f"AB={AB}"
        goal = "CD"
    givens = pg(pts) + [f"OA={OA}", f"OB={OB}", f"OC={OC}", f"OD={OD}", given_extra, "A、O、C 共線,B、O、D 共線"]
    steps = [f"OA:OC = {OA}:{OC} = {fs(Fraction(OA, OC))},OB:OD = {OB}:{OD} = {fs(Fraction(OB, OD))},兩比相等",
             "∠AOB=∠COD(對頂角),故 △OAB ∼ △OCD(SAS)",
             f"AB:CD = OA:OC = {fs(Fraction(OA, OC))},所求 {goal}={fs(ans)}"]
    return _out(kind, seed, stem, "number", fs(ans), givens, steps, diagram=sv.render())


# ---------------------------------------------------------------- 13_b07
def g_b07(r, kind, seed):
    while True:
        x, y = r.randint(5, 25), r.randint(5, 25)
        a1, b1, a2, b2 = [r.randint(1, 3) for _ in range(4)]
        if a1 * b2 - a2 * b1 == 0:
            continue
        c1, c2 = r.randint(-15, 15), r.randint(-15, 15)
        A1, A2 = a1 * x + b1 * y + c1, a2 * x + b2 * y + c2
        A3 = 180 - A1 - A2
        if min(A1, A2, A3) < 25 or max(A1, A2, A3) > 110:
            continue
        break
    idx = [0, 1, 2]
    r.shuffle(idx)
    i, j, k = idx
    vals = [0, 0, 0]
    vals[i], vals[j], vals[k] = A1, A2, A3
    exprs = sorted([(i, (a1, b1, c1)), (j, (a2, b2, c2))])
    known = sorted(r.sample([0, 1, 2], 2))
    pq = r.choice([(2, 3), (3, 4), (3, 2), (1, 2), (2, 1), (4, 3), (3, 5), (5, 3)])
    V1, V2 = "ABC", "DEF"
    stem = (f"△ABC 與 △DEF 中,AB:DE = BC:EF = CA:FD = {pq[0]}:{pq[1]}。"
            f"已知 ∠{V1[known[0]]}={vals[known[0]]}°,∠{V1[known[1]]}={vals[known[1]]}°;"
            f"∠{V2[exprs[0][0]]}=({lin(*exprs[0][1])})°,∠{V2[exprs[1][0]]}=({lin(*exprs[1][1])})°。"
            f"x、y 為正數,求 x、y 的值(寫整數或最簡分數)。")
    fields = [{"key": "x", "label": "x 的值", "mode": "number"}, {"key": "y", "label": "y 的值", "mode": "number"}]
    al, be, ga = [math.radians(v) for v in vals]
    pa = {"A": (0.0, 0.0), "B": (math.sin(ga), 0.0), "C": (math.sin(be) * math.cos(al), math.sin(be) * math.sin(al))}
    f = pq[1] / pq[0]
    off = max(p[0] for p in pa.values()) + 0.5
    pts = dict(pa)
    for nm, src in zip("DEF", "ABC"):
        pts[nm] = (off + pa[src][0] * f, pa[src][1] * f)
    px, _ = fit(pts, 1100, 520, 90)
    sv = Svg(1100, 520)
    sv.poly([px["A"], px["B"], px["C"]], fill="#f4f8ff")
    sv.poly([px["D"], px["E"], px["F"]], fill="#fff7ec")
    c1_, c2_ = cen([px["A"], px["B"], px["C"]]), cen([px["D"], px["E"], px["F"]])
    for kk in "ABC":
        lab(sv, px[kk], kk, c1_)
    for kk in "DEF":
        lab(sv, px[kk], kk, c2_)
    givens = [f"AB:DE=BC:EF=CA:FD={pq[0]}:{pq[1]}",
              f"∠{V1[known[0]]}={vals[known[0]]}°", f"∠{V1[known[1]]}={vals[known[1]]}°",
              f"∠{V2[exprs[0][0]]}={lin(*exprs[0][1])}", f"∠{V2[exprs[1][0]]}={lin(*exprs[1][1])}", "對應 A-D,B-E,C-F"]
    steps = ["三邊對應成比例,△ABC ∼ △DEF(SSS),對應角相等(A↔D,B↔E,C↔F)",
             f"由內角和,△ABC 三角為 {vals[0]}°、{vals[1]}°、{vals[2]}°",
             f"∠{V2[i]}={A1}°,∠{V2[j]}={A2}°,列二元一次方程組",
             f"解得 x={x},y={y}"]
    return _out(kind, seed, stem, "multi_field", {"x": str(x), "y": str(y)}, givens, steps, fields=fields,
                diagram=sv.render())


# ---------------------------------------------------------------- 13_b08
def g_b08(r, kind, seed):
    while True:
        v = r.randrange(2)
        num, den = r.choice([(2, 1), (3, 1), (3, 2), (4, 3), (1, 2), (2, 3), (3, 4), (1, 3)])
        u, w = r.randint(1, 4), r.randint(1, 4)
        if u == w:
            continue
        P, Q, P2, Q2 = ("A", "B", "C", "D") if v == 0 else ("B", "C", "D", "A")
        L = {P: den * u, P2: num * u, Q: den * w, Q2: num * w}
        th0 = math.radians(r.choice([50, 55, 60, 65, 70, 75, 80]))
        ph = math.radians(r.uniform(5, 35))
        dirs = {"A": ph, "B": ph + th0, "C": ph + math.pi, "D": ph + math.pi + th0}
        pts = {k: (L[k] * math.cos(dirs[k]), L[k] * math.sin(dirs[k])) for k in "ABCD"}
        pts["O"] = (0.0, 0.0)
        if r.random() < 0.5:
            R1, R2, S1, S2 = P, Q, P2, Q2
        else:
            R1, R2, S1, S2 = P2, Q2, P, Q
        T = lambda *ns: [pts[n] for n in ns]
        named = T("O", R1, R2)
        if sim_diff(named, T("O", S1, S2)) > 0.5:
            continue
        if sim_diff(named, T("O", R2, S1)) < 6 or sim_diff(named, T("O", R1, S2)) < 6:
            continue
        if L[R1] * L[S1] == L[R2] * L[S2]:
            continue
        break
    items = [(f"△O{S1}{S2},因 O{R1}:O{S1}=O{R2}:O{S2},且 ∠{R1}O{R2}=∠{S1}O{S2}(對頂角),故 SAS 相似", True),
             (f"△O{S1}{S2},因 O{R1}:O{S2}=O{R2}:O{S1},且 ∠{R1}O{R2}=∠{S1}O{S2}(對頂角),故 SAS 相似", False),
             (f"△O{R2}{S1},因 O{R1}:O{R2}=O{R2}:O{S1},且 ∠{R1}O{R2}=∠{R2}O{S1},故 SAS 相似", False),
             (f"△O{R1}{S2},因 O{R1}:O{S1}=O{R2}:O{S2},且 ∠{R1}O{R2}=∠{R1}O{S2},故 SAS 相似", False)]
    ch, ans = mk_choices(r, items)
    px, _ = fit(pts, 900, 640, 100)
    sv = Svg(900, 640)
    sv.poly([px["A"], px["B"], px["C"], px["D"]], fill="#f6f9ff")
    sv.line(px["A"], px["C"])
    sv.line(px["B"], px["D"])
    O = px["O"]
    for k in "ABCD":
        lab(sv, px[k], k, O)
        sidelab(sv, O, px[k], str(L[k]), O, 30)
    sv.text((O[0] + 30, O[1] + 30), "O")
    stem = (f"如圖,四邊形 ABCD 的對角線 AC、BD 相交於 O,OA={L['A']},OB={L['B']},OC={L['C']},OD={L['D']}(單位 cm)。"
            f"下列哪一個選項的三角形與 △O{R1}{R2} 相似,且所寫理由完全正確?")
    givens = pg(pts) + [f"OA={L['A']}", f"OB={L['B']}", f"OC={L['C']}", f"OD={L['D']}",
                        f"AC={L['A'] + L['C']}", f"BD={L['B'] + L['D']}"] + [f"{c['label']}:{c['text']}" for c in ch]
    steps = [f"O{R1}:O{S1} = {L[R1]}:{L[S1]},O{R2}:O{S2} = {L[R2]}:{L[S2]},兩比相等",
             f"∠{R1}O{R2}=∠{S1}O{S2}(對頂角),故 △O{R1}{R2} ∼ △O{S1}{S2}(SAS)",
             "其餘選項的比例對應或夾角相等的敘述不成立(鄰角互補,不相等)"]
    return _out(kind, seed, stem, "single_choice", ans, givens, steps, choices=ch, diagram=sv.render())


# ---------------------------------------------------------------- 13_m01
def g_m01(r, kind, seed):
    p = r.choice([160, 40, 125, 60, 75, 80, 120, 150, 175, 200, 250, 300, 35, 45, 90, 110, 135, 180, 220])
    inv = Fraction(10000, p)
    ans = (inv + Fraction(1, 2)) // 1
    ctx = r.choice(["影印機將一張設計圖", "繪圖軟體將一張圖片", "模型師將一份藍圖"])
    stem = (f"{ctx}以 {p}% 縮放後,若要再縮放一次,使結果恰好回到原來大小,第二次應設定幾 %?"
            f"請以四捨五入至整數作答(小數部分恰為 .5 時進位),只寫數字。")
    givens = [f"第一次縮放 {p}%", "第二次縮放後須回到原尺寸", "四捨五入至整數,恰為 .5 進位"]
    steps = [f"需 {p}% × x% = 100%,x = 10000/{p} = {fs(inv)}",
             f"四捨五入(half-up)得 {ans}"]
    return _out(kind, seed, stem, "number", str(ans), givens, steps)


# ---------------------------------------------------------------- 13_m02
def g_m02(r, kind, seed):
    c = r.randint(5, 16)
    b = r.randint(3, c - 1)
    AD = Fraction(b * b, c)
    BD = c - AD
    A = math.radians(r.choice([52, 58, 62, 68, 72]))
    pts = {"A": (0.0, 0.0), "B": (float(c), 0.0), "C": (b * math.cos(A), b * math.sin(A)), "D": (float(AD), 0.0)}
    px, _ = fit(pts, 900, 560, 100)
    sv = Svg(900, 560)
    sv.poly([px["A"], px["B"], px["C"]], fill="#f4f8ff")
    sv.line(px["C"], px["D"])
    cc = cen([px["A"], px["B"], px["C"]])
    for k in "ABCD":
        lab(sv, px[k], k, cc)
    sidelab(sv, px["A"], px["B"], str(c), cc, 40)
    sidelab(sv, px["A"], px["C"], str(b), cc, 32)
    stem = (f"如圖,△ABC 中,D 在 AB 上,連接 CD,且 ∠ADC=∠ACB。已知 AB={c} cm,AC={b} cm,"
            f"求 BD 的長度(cm)。答案請寫整數或最簡分數。")
    givens = pg(pts) + [f"AB={c}", f"AC={b}", "∠ADC=∠ACB", "D 在線段 AB 上"]
    steps = ["△ADC 與 △ACB 有公共角 ∠A,且 ∠ADC=∠ACB,故 △ADC ∼ △ACB(AA,D↔C,C↔B)",
             f"AD:AC = AC:AB ⇒ AD = AC²/AB = {b * b}/{c} = {fs(AD)}",
             f"BD = AB − AD = {c} − {fs(AD)} = {fs(BD)}"]
    return _out(kind, seed, stem, "number", fs(BD), givens, steps, diagram=sv.render())


# ---------------------------------------------------------------- ch1_c04
def g_c04(r, kind, seed):
    k = r.choice(["2", "3", "1/2", "1/3", "3/2", "2/3", "4"])
    sts = [("所得兩個圖形全等", True), ("所得兩個圖形的對應邊長相等", True), ("所得兩個圖形的面積相等", True),
           ("所得兩個圖形的對應角相等", True), ("所得兩個圖形的位置完全重合", False),
           ("所得兩個圖形不全等,只是相似", False), ("所得兩個圖形的面積不相等", False),
           ("所得兩個圖形的周長不相等", False)]
    st, tv = r.choice(sts)
    ans = "A" if tv else "B"
    stem = (f"將同一個圖形,分別以不同的兩點 O₁、O₂ 為位似中心,位似比都是 {k}(k>0 且 k≠1),"
            f"得到圖形甲與圖形乙。判斷敘述是否正確:「{st}」。")
    givens = [f"位似比 {k}", "位似中心 O₁≠O₂", "位似比相同", f"敘述:{st}", "A=正確,B=錯誤"]
    steps = ["兩次位似的像大小、形狀相同,彼此只差一次平移,故全等(對應邊長、角、面積、周長皆相等)",
             "位似中心不同且 k≠1,平移量不為 0,兩像不重合",
             f"敘述{'正確' if tv else '錯誤'}"]
    return _out(kind, seed, stem, "yes_no", ans, givens, steps, choices=YN)


# ---------------------------------------------------------------- ch1_u02
def g_u02(r, kind, seed):
    n1 = r.choice([5, 6, 7, 8])
    trues = ["兩個正方形", f"兩個正{CN[n1]}邊形", "兩個等邊三角形", "兩個等腰直角三角形"]
    falses = ["兩個矩形", "兩個菱形", "兩個平行四邊形", "兩個等腰三角形", "兩個直角三角形", "兩個各內角都相等的五邊形"]
    items = [(t, False) for t in r.sample(trues, 3)] + [(r.choice(falses), True)]
    ch, ans = mk_choices(r, items)
    stem = "下列哪一組圖形「不一定相似」?(只有一個正確答案)"
    givens = [f"{c['label']}:{c['text']}" for c in ch]
    steps = ["正方形、等邊三角形、等腰直角三角形、邊數相同的正多邊形,角度固定且邊成比例,必相似",
             "另一選項的圖形可有不同的角度或邊長比,不一定相似",
             f"答案 {ans}"]
    return _out(kind, seed, stem, "single_choice", ans, givens, steps, choices=ch)


# ---------------------------------------------------------------- ch1_u03
def _spec_pts(spec):
    if spec[0] == "S":
        _, s1, s2, phi = spec
        a = math.radians(phi)
        return [(0.0, 0.0), (float(s1), 0.0), (s2 * math.cos(a), s2 * math.sin(a))]
    _, x1, x2 = spec
    a1, a2 = math.radians(x1), math.radians(x2)
    d = math.sin(a2) / math.sin(a1 + a2)
    return [(0.0, 0.0), (1.0, 0.0), (d * math.cos(a1), d * math.sin(a1))]


def _spec_text(spec):
    if spec[0] == "S":
        _, s1, s2, phi = spec
        if s1 == s2:
            return f"三角形的兩邊長皆為 {s1} cm,且這兩邊的夾角為 {phi}°"
        return f"三角形的兩邊長為 {s1} cm、{s2} cm,且這兩邊的夾角為 {phi}°"
    return f"三角形的兩個內角為 {spec[1]}°、{spec[2]}°"


def g_u03(r, kind, seed):
    while True:
        beta = r.choice([40, 45, 50, 55, 65, 70, 75])
        phi = 180 - 2 * beta
        L = r.choice([4, 5, 6, 8, 10, 12])
        ref = sorted([beta, beta, phi])
        if r.random() < 0.5:
            opts = [L * 2, L * 3] + ([L // 2] if L % 2 == 0 and L // 2 >= 2 else [])
            s = r.choice(opts)
            corr = ("S", s, s, phi)
        else:
            x1, x2 = r.choice([(beta, beta), (beta, phi), (phi, beta)])
            corr = ("A", x1, x2)
        s0 = r.choice([L * 2, L * 3])
        cand = [("S", s0, s0 + r.choice([2, 3, 4]), phi)]
        p2 = phi + r.choice([-15, -10, 10, 15])
        if 25 <= p2 <= 150:
            cand.append(("S", s0, s0, p2))
        b2 = beta + r.choice([-10, 10, 15])
        if b2 >= 20 and 2 * b2 <= 160:
            cand.append(("A", b2, b2))
        b3 = beta + r.choice([-10, 10, 15])
        if b3 >= 20 and beta + b3 <= 160:
            cand.append(("A", beta, b3))
        valid = []
        for c in cand:
            tr = sorted(tri_angles(*_spec_pts(c)))
            if max(abs(x - y) for x, y in zip(tr, ref)) > 4:
                valid.append(c)
        if len(valid) < 3:
            continue
        dist = r.sample(valid, 3)
        texts = [_spec_text(s) for s in [corr] + dist]
        if len(set(texts)) < 4:
            continue
        break
    specs = [(corr, True)] + [(d, False) for d in dist]
    r.shuffle(specs)
    labels = "ABCD"
    ch = [{"label": labels[i], "text": _spec_text(sp)} for i, (sp, c) in enumerate(specs)]
    ans = "".join(labels[i] for i, (sp, c) in enumerate(specs) if c)
    sv = Svg(1080, 860)
    for i, (sp, c) in enumerate(specs):
        ox, oy = (i % 2) * 540, (i // 2) * 430
        pts = dict(enumerate(_spec_pts(sp)))
        px, _ = fit(pts, 500, 330, 75)
        px = {k: (v[0] + ox + 20, v[1] + oy + 55) for k, v in px.items()}
        cc = cen(px.values())
        sv.poly([px[0], px[1], px[2]], fill="#eef5ff")
        sv.text((ox + 60, oy + 32), f"({labels[i]})")
        if sp[0] == "S":
            sidelab(sv, px[0], px[1], str(sp[1]), cc, 32)
            sidelab(sv, px[0], px[2], str(sp[2]), cc, 32)
            anglab(sv, px[0], cc, f"{sp[3]}°")
        else:
            anglab(sv, px[0], cc, f"{sp[1]}°")
            anglab(sv, px[1], cc, f"{sp[2]}°")
    stem = (f"△ABC 中,AB=AC={L} cm,∠B={beta}°。下列哪一個三角形與 △ABC 相似?"
            f"(各圖不一定依同一比例繪製,選項文字即圖中標示的數據。)")
    givens = [f"AB=AC={L}", f"∠B={beta}°", f"∠A={phi}°"] + [f"{c['label']}:{c['text']}" for c in ch]
    steps = [f"△ABC 三內角為 {beta}°、{beta}°、{phi}°,兩腰等長",
             f"正確選項的三角形與其三內角對應相等(AA),或兩邊成比例(兩腰同比例)且夾角 {phi}°(SAS)",
             "其餘選項的角度或邊長比與 △ABC 不同"]
    return _out(kind, seed, stem, "single_choice", ans, givens, steps, choices=ch, diagram=sv.render())


# ---------------------------------------------------------------- ch1_u04
_ORI = [(1, 0), (0, 1), (1, 1), (1, -1), (2, 1), (1, 2), (2, -1), (1, -2)]


def _rect_pts(p, q, s, t):
    u, v = (s * p, s * q), (-t * q, t * p)
    return [(0, 0), u, (u[0] + v[0], u[1] + v[1]), v]


def _place(r, pts, N=7):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    w, h = max(xs) - min(xs), max(ys) - min(ys)
    if w > N or h > N:
        return None
    sx, sy = r.randint(0, N - w), r.randint(0, N - h)
    return [(x - min(xs) + sx, y - min(ys) + sy) for x, y in pts]


def g_u04(r, kind, seed):
    while True:
        p, q = r.choice([o for o in _ORI if o[0] != 0 and o[1] != 0])
        s, t = r.choice([(1, 2), (2, 1), (1, 3), (3, 1), (2, 3), (3, 2)])
        ref = _place(r, _rect_pts(p, q, s, t))
        if ref is None:
            continue
        lo, hi = min(s, t), max(s, t)
        correct = None
        for _ in range(60):
            p2, q2 = r.choice(_ORI)
            m = r.choice([1, 2, 3])
            a, b = (s * m, t * m) if r.random() < 0.5 else (t * m, s * m)
            cp = _place(r, _rect_pts(p2, q2, a, b))
            if cp is not None and (p2, q2, a, b) != (p, q, s, t):
                correct = cp
                break
        if correct is None:
            continue
        wrongs = []
        for _ in range(100):
            p3, q3 = r.choice(_ORI)
            a, b = r.randint(1, 4), r.randint(1, 4)
            if min(a, b) * hi == max(a, b) * lo:
                continue
            wp = _place(r, _rect_pts(p3, q3, a, b))
            if wp is not None and wp not in wrongs and wp != correct:
                wrongs.append(wp)
            if len(wrongs) == 2:
                break
        if len(wrongs) < 2:
            continue
        a = r.randint(3, 5)
        d = r.randint(2, 4)
        c = r.choice([1, -1, 2, -2])
        para = _place(r, [(0, 0), (a, 0), (a + c, d), (c, d)])
        if para is None:
            continue
        break
    polys = [(correct, True), (wrongs[0], False), (wrongs[1], False), (para, False)]
    r.shuffle(polys)
    labels = "ABCD"
    ch = [{"label": labels[i], "text": "四邊形頂點依序為 " + "、".join(f"({x},{y})" for x, y in pl)}
          for i, (pl, c) in enumerate(polys)]
    ans = "".join(labels[i] for i, (pl, c) in enumerate(polys) if c)
    sv = Svg(1140, 800)
    cell = 44
    panels = [("原圖", ref)] + [(f"({labels[i]})", pl) for i, (pl, c) in enumerate(polys)]
    for idx, (title, pl) in enumerate(panels):
        ox, oy = (idx % 3) * 380 + 30, (idx // 3) * 400 + 20
        for g in range(8):
            sv.line((ox + g * cell, oy), (ox + g * cell, oy + 7 * cell), sw=1.5, color="#bbbbbb")
            sv.line((ox, oy + g * cell), (ox + 7 * cell, oy + g * cell), sw=1.5, color="#bbbbbb")
        sv.poly([(ox + x * cell, oy + 7 * cell - y * cell) for x, y in pl], fill="#cfe5ff")
        sv.text((ox + 3.5 * cell, oy + 7 * cell + 38), title)
    stem = ("方格紙每格邊長為 1 單位,各圖以其方格區左下角為原點 (0,0),向右為 x 軸正向,向上為 y 軸正向。"
            "原圖矩形頂點依序為 " + "、".join(f"({x},{y})" for x, y in ref) + "。下列哪一個四邊形與原圖矩形相似?")
    givens = ["原圖頂點:" + "、".join(f"({x},{y})" for x, y in ref)] + [f"{c['label']}:{c['text']}" for c in ch]
    steps = [f"原圖矩形兩鄰邊長比為 {lo}:{hi}(兩邊皆為同一格線向量 (p,q) 與 (-q,p) 的整數倍)",
             "相似矩形須四角皆為直角且鄰邊比相同",
             "其餘選項的鄰邊比不同,或不是矩形(有鄰角非直角)"]
    return _out(kind, seed, stem, "single_choice", ans, givens, steps, choices=ch, diagram=sv.render())


# ---------------------------------------------------------------- ch1_u05
def _inter(P1, P2, P3, P4):
    x1, y1 = P1
    x2, y2 = P2
    x3, y3 = P3
    x4, y4 = P4
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    px = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / den
    py = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / den
    return (px, py)


def g_u05(r, kind, seed):
    TRUE = [("ABF", "EDF"), ("ADF", "GBF"), ("ECG", "EDA"), ("ECG", "ABG"), ("EDA", "ABG")]
    FALSE = [("ABF", "ADF"), ("EDF", "GBF"), ("ABF", "ECG"), ("ADF", "EDA"), ("EDF", "ABG"),
             ("ADF", "ECG"), ("GBF", "EDA"), ("ABF", "GBF"), ("EDF", "ADF")]
    while True:
        b = r.randint(5, 8)
        dx = r.choice([-2, -1, 1, 2])
        dy = r.randint(3, 5)
        t = r.choice([0.6, 0.65, 0.7, 0.75])
        A, B, D = (0.0, 0.0), (float(b), 0.0), (float(dx), float(dy))
        C = (b + dx, float(dy))
        E = (dx + t * b, float(dy))
        G = (b + dx / t, dy / t)
        F = _inter(B, D, A, E)
        P = {"A": A, "B": B, "C": C, "D": D, "E": E, "F": F, "G": G}
        T = lambda nm: [P[c] for c in nm]
        if any(sim_diff(T(x), T(y)) > 0.5 for x, y in TRUE):
            continue
        fl = [pr for pr in FALSE if sim_diff(T(pr[0]), T(pr[1])) > 6]
        if not fl:
            continue
        break
    false_pair = r.choice(fl)
    items = [(f"△{x} 與 △{y}", False) for x, y in r.sample(TRUE, 3)] + [(f"△{false_pair[0]} 與 △{false_pair[1]}", True)]
    ch, ans = mk_choices(r, items)
    px, _ = fit(P, 900, 640, 85)
    sv = Svg(900, 640)
    sv.poly([px["A"], px["B"], px["C"], px["D"]], fill="#f4f8ff")
    sv.line(px["B"], px["D"])
    sv.line(px["A"], px["G"])
    sv.line(px["C"], px["G"])
    cc = cen([px[k] for k in "ABCD"])
    for k in "ABCDEFG":
        lab(sv, px[k], k, cc, 34)
    stem = ("如圖,平行四邊形 ABCD 中,E 為 CD 上的一點(異於 C、D),直線 AE 交對角線 BD 於 F,交 BC 的延長線於 G。"
            "下列哪一組三角形「不一定相似」?")
    givens = pg(P) + ["ABCD 為平行四邊形", "E 在線段 CD 上", "F 為 AE 與 BD 的交點", "G 為 AE 與 BC 延長線的交點"] + \
             [f"{c['label']}:{c['text']}" for c in ch]
    steps = ["AB∥CD、AD∥BC,可用平行線得同位角、內錯角相等,找出 AA 相似",
             "△ABF∼△EDF(AB∥DE)、△ADF∼△GBF(AD∥BG)、△ECG∼△EDA∼△ABG",
             f"選項 {ans} 的兩個三角形沒有足夠的對應角相等,不一定相似"]
    return _out(kind, seed, stem, "single_choice", ans, givens, steps, choices=ch, diagram=sv.render())


# ---------------------------------------------------------------- ch1_k01
def g_k01(r, kind, seed):
    p, q = r.choice([(3, 2), (5, 4), (4, 3), (5, 3), (2, 1), (3, 1), (7, 4), (5, 2)])
    m = r.randint(1, 4)
    l, l2 = q * m, p * m
    w, h = r.randint(3, 15), r.randint(3, 15)
    ratio = Fraction(p, q)
    nw, nh = w * ratio, h * ratio
    stem = (f"長方體盒子的長、寬、高分別為 {l} cm、{w} cm、{h} cm。依同一比例放大(長、寬、高放大的倍數都相同),"
            f"使放大後的長為 {l2} cm。求放大後的寬與高(cm)。答案請寫整數或最簡分數。")
    fields = [{"key": "width", "label": "放大後的寬(cm)", "mode": "number"},
              {"key": "height", "label": "放大後的高(cm)", "mode": "number"}]
    givens = [f"原長={l}", f"原寬={w}", f"原高={h}", f"新長={l2}", "三邊放大倍數相同"]
    steps = [f"放大倍數 = {l2}/{l} = {fs(ratio)}", f"新寬 = {w}×{fs(ratio)} = {fs(nw)}", f"新高 = {h}×{fs(ratio)} = {fs(nh)}"]
    return _out(kind, seed, stem, "multi_field", {"width": fs(nw), "height": fs(nh)}, givens, steps, fields=fields)


# ---------------------------------------------------------------- ch1_k04
def g_k04(r, kind, seed):
    while True:
        num, den = r.choice([(1, 2), (1, 3), (2, 3), (1, 4), (3, 4), (2, 5), (3, 5)])
        u, v = r.randint(2, 6), r.randint(2, 6)
        c, a = den * u, den * v
        rho = Fraction(num, den)
        blo = max(abs(c - a) + 1, math.floor(rho * c) + 1)
        bhi = min(c + a - 1, math.ceil(c / rho) - 1)
        if blo > bhi:
            continue
        b = r.randint(blo, bhi)
        break
    AE, DE = num * u, num * v
    cosA = (b * b + c * c - a * a) / (2 * b * c)
    sinA = math.sqrt(max(0.0, 1 - cosA * cosA))
    pts = {"A": (0.0, 0.0), "B": (float(c), 0.0), "C": (b * cosA, b * sinA)}
    pts["D"] = (float(rho * b), 0.0)
    f = float(rho * c) / b
    pts["E"] = (pts["C"][0] * f, pts["C"][1] * f)
    px, _ = fit(pts, 900, 580, 100)
    sv = Svg(900, 580)
    sv.poly([px["A"], px["B"], px["C"]], fill="#f4f8ff")
    sv.line(px["D"], px["E"])
    cc = cen([px["A"], px["B"], px["C"]])
    for k in "ABCDE":
        lab(sv, px[k], k, cc)
    sidelab(sv, px["A"], px["E"], str(AE), cc, 34)
    sidelab(sv, px["D"], px["E"], str(DE), cc, 34)
    sidelab(sv, px["B"], px["C"], str(a), cc, 34)
    stem = (f"如圖,△ABC 中,D 在 AB 上,E 在 AC 上,且 ∠ABC=∠AED。已知 AE={AE} cm,DE={DE} cm,BC={a} cm,"
            f"求 AB 的長度(cm)。")
    givens = pg(pts) + [f"AE={AE}", f"DE={DE}", f"BC={a}", "∠ABC=∠AED", "D 在線段 AB 上,E 在線段 AC 上"]
    steps = ["∠A 為公共角,∠AED=∠ABC,故 △AED ∼ △ABC(AA),對應 A↔A,E↔B,D↔C",
             f"AE:AB = DE:CB ⇒ AB = AE×BC/DE = {AE}×{a}/{DE} = {c}"]
    return _out(kind, seed, stem, "number", str(c), givens, steps, diagram=sv.render())


# ---------------------------------------------------------------- ch1_l01
def g_l01(r, kind, seed):
    per = r.choice([100, 200, 250, 400, 500, 800, 1000, 1500, 2000, 2500, 5000])
    L = r.choice([Fraction(1), Fraction(2), Fraction(5, 2), Fraction(4), Fraction(5)])
    N = L * per
    D = Fraction(r.randint(3, 36), 2)
    ans = D * per
    sc = min(80.0, 860.0 / float(max(D, L)))
    x0 = 60.0
    W = int(max(2 * x0 + float(max(D, L)) * sc, 700))
    sv = Svg(W, 400)
    sv.text((x0, 40), "比例尺", anchor="start")
    bl = float(L) * sc
    sv.rect(x0, 85, bl, 26, fill="#dddddd")
    sv.line((x0, 70), (x0, 125))
    sv.line((x0 + bl, 70), (x0 + bl, 125))
    sv.text((x0, 160), "0")
    sv.text((x0 + bl, 160), f"{fs(N)} m")
    dl = float(D) * sc
    sv.line((x0, 270), (x0 + dl, 270), sw=4)
    sv.circle((x0, 270), 8)
    sv.circle((x0 + dl, 270), 8)
    sv.text((x0, 225), "甲")
    sv.text((x0 + dl, 225), "乙")
    sv.text((x0 + dl / 2, 335), f"圖上量得甲乙距離 {dec(D)} cm")
    stem = (f"地圖上的比例尺如圖:圖上長 {dec(L)} cm 的線段代表實際距離 {fs(N)} m。圖上量得甲、乙兩地的距離為 {dec(D)} cm,"
            f"求兩地的實際距離為多少公尺?(只寫數字)")
    givens = [f"比例尺線段圖上長 {dec(L)} cm,代表 {fs(N)} m", f"甲乙圖上距離 {dec(D)} cm"]
    steps = [f"每 1 cm 代表 {fs(N)}/{dec(L)} = {per} m", f"實際距離 = {dec(D)}×{per} = {fs(ans)} m"]
    return _out(kind, seed, stem, "number", fs(ans), givens, steps, diagram=sv.render())


_G = {"13_b01": g_b01, "13_b02": g_b02, "13_b03": g_b03, "13_b04": g_b04, "13_b05a": g_b05a,
      "13_b05b": g_b05b, "13_b06": g_b06, "13_b07": g_b07, "13_b08": g_b08, "13_m01": g_m01,
      "13_m02": g_m02, "ch1_c04": g_c04, "ch1_u02": g_u02, "ch1_u03": g_u03, "ch1_u04": g_u04,
      "ch1_u05": g_u05, "ch1_k01": g_k01, "ch1_k04": g_k04, "ch1_l01": g_l01}


def generate(kind, seed):
    if kind not in _G:
        raise ValueError(f"unknown kind: {kind}")
    r = random.Random(f"{kind}|{seed}")
    return _G[kind](r, kind, seed)