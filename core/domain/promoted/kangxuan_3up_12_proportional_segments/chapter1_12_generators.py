import random
import math
from fractions import Fraction
from math import gcd


def fs(x):
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def rs(a, b):
    g = gcd(a, b)
    return f"{a // g}:{b // g}"


def rad3(k):
    return "sqrt(3)" if k == 1 else f"{k}*sqrt(3)"


class Svg:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.p = [f'<rect x="0" y="0" width="{w}" height="{h}" fill="#ffffff"/>']

    def line(self, a, b, dash=False, width=3, color="#222222"):
        d = ' stroke-dasharray="10 8"' if dash else ""
        self.p.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" '
                      f'stroke="{color}" stroke-width="{width}"{d}/>')

    def poly(self, pts, color="#222222", width=3):
        s = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
        self.p.append(f'<polygon points="{s}" fill="none" stroke="{color}" stroke-width="{width}"/>')

    def dot(self, p, r=5):
        self.p.append(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r}" fill="#222222"/>')

    def text(self, p, t):
        self.p.append(f'<text x="{p[0]:.1f}" y="{p[1] + 10:.1f}" font-size="28" font-family="sans-serif" '
                      f'text-anchor="middle" fill="#000000">{t}</text>')

    def vlabel(self, p, c, t, d=34):
        dx, dy = p[0] - c[0], p[1] - c[1]
        n = math.hypot(dx, dy) or 1.0
        self.text((p[0] + d * dx / n, p[1] + d * dy / n), t)

    def out(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
                f'width="{self.w}" height="{self.h}">' + "".join(self.p) + '</svg>')


def mapper(pts, W, H, m):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    dx = (max(xs) - min(xs)) or 1.0
    dy = (max(ys) - min(ys)) or 1.0
    s = min((W - 2 * m) / dx, (H - 2 * m) / dy)
    ox = (W - s * dx) / 2 - s * min(xs)
    oy = (H - s * dy) / 2 + s * max(ys)
    return lambda p: (ox + s * p[0], oy - s * p[1])


def lerp(p, q, t):
    t = float(t)
    return (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)


def centroid(pts):
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


def tri_from_sides(ab, bc, ca):
    x = (ab * ab + bc * bc - ca * ca) / (2 * bc)
    y = math.sqrt(ab * ab - x * x)
    return (x, y), (0.0, 0.0), (float(bc), 0.0)  # A, B, C


def pick_sides(rng):
    while True:
        ab = rng.randint(6, 14)
        bc = rng.randint(6, 14)
        ca = rng.randint(6, 14)
        if ca >= abs(ab - bc) + 2 and ca <= ab + bc - 2 and len({ab, bc, ca}) >= 2:
            return ab, bc, ca


def base(kind, seed, stem, mode, answer, givens, steps, fields=None, choices=None, diagram=None):
    return dict(kind=kind, seed=seed, stem=stem, answer_mode=mode, answer=answer, givens=givens,
                reference_steps=steps, fields=fields, choices=choices, diagram=diagram, table_data=None)


# ---------------------------------------------------------------- 12_b01
def g_12_b01(rng, seed):
    while True:
        a, b = rng.randint(3, 12), rng.randint(3, 12)
        if a != b:
            break
    s = 560.0 / max(a, b)
    sh = rng.choice([-30, 0, 30])
    B = (100.0, 350.0)
    C = (100.0 + b * s, 350.0)
    A = (100.0 + (b - a) * s / 2 + sh, 140.0)
    D = (A[0] + a * s, 140.0)
    sv = Svg(800, 480)
    sv.poly([A, B, C, D])
    sv.line(A, C, dash=True)
    c = centroid([A, B, C, D])
    for p, t in ((A, "A"), (B, "B"), (C, "C"), (D, "D")):
        sv.vlabel(p, c, t)
    sv.text(((A[0] + D[0]) / 2, 85), f"AD={a}")
    sv.text(((B[0] + C[0]) / 2, 440), f"BC={b}")
    ans = rs(a, b)
    stem = (f"梯形ABCD中，AD∥BC，AD={a}，BC={b}。連接對角線AC，將梯形分成△ACD與△ABC。"
            f"求△ACD與△ABC的面積比（△ACD：△ABC），以最簡整數比作答，格式如 2:3。")
    givens = [f"AD∥BC", f"AD={a}", f"BC={b}", "對角線AC", "△ACD與△ABC以AD、BC為底，高皆為兩平行線距離",
              f"座標示意：B(0,0)、C({b},0)，A、D在平行於BC的直線上"]
    steps = ["△ACD以AD為底，△ABC以BC為底，兩者高相同（皆為AD與BC之間距離）。",
             f"面積比等於底的比：AD：BC={a}:{b}。", f"化為最簡整數比：{ans}。"]
    return base("12_b01", seed, stem, "ratio", ans, givens, steps, diagram=sv.out())


# ---------------------------------------------------------------- 12_b02
def g_12_b02(rng, seed):
    ab, bc, ca = pick_sides(rng)
    ad = rng.randint(2, max(2, ab - 2))
    bd = ab - ad
    de = Fraction(ca * bd, ab)
    ce = Fraction(bc * ad, ab)
    A, B, C = tri_from_sides(ab, bc, ca)
    D = lerp(B, A, Fraction(bd, ab))
    E = lerp(B, C, Fraction(bd, ab))
    f = mapper([A, B, C], 800, 560, 100)
    A2, B2, C2, D2, E2 = map(f, (A, B, C, D, E))
    sv = Svg(800, 560)
    sv.poly([A2, B2, C2])
    sv.line(D2, E2)
    sv.dot(D2)
    sv.dot(E2)
    c = centroid([A2, B2, C2])
    for p, t in ((A2, "A"), (B2, "B"), (C2, "C"), (D2, "D"), (E2, "E")):
        sv.vlabel(p, c, t)
    stem = (f"△ABC中，AB={ab}，BC={bc}，CA={ca}。D在AB上，AD={ad}，過D作DE∥AC交BC於E。"
            f"求DE與CE的長。可填整數、分數或等值小數（如 7/2）。")
    fields = [dict(key="DE", label="DE的長", mode="number"), dict(key="CE", label="CE的長", mode="number")]
    ans = {"DE": fs(de), "CE": fs(ce)}
    givens = [f"AB={ab}", f"BC={bc}", f"CA={ca}", f"AD={ad}", "D在AB上，E在BC上，DE∥AC",
              f"座標示意：B(0,0)、C({bc},0)，A({fs(Fraction(ab*ab+bc*bc-ca*ca, 2*bc))}, 正值)"]
    steps = [f"BD=AB-AD={ab}-{ad}={bd}。", f"DE∥AC，△BDE∽△BAC，BD/BA=DE/AC=BE/BC={fs(Fraction(bd, ab))}。",
             f"DE={ca}×{bd}/{ab}={fs(de)}。", f"CE/BC=AD/AB，CE={bc}×{ad}/{ab}={fs(ce)}。"]
    return base("12_b02", seed, stem, "multi_field", ans, givens, steps, fields=fields, diagram=sv.out())


# ---------------------------------------------------------------- 12_b03
def g_12_b03(rng, seed):
    a, b = rng.randint(2, 4), rng.randint(2, 5)
    T = Fraction((a + b) ** 2, a)
    bd = Fraction(b * (a + b), a)
    theta = math.radians(rng.randint(58, 76))
    Tf = float(T)
    A = (Tf * math.cos(theta), Tf * math.sin(theta))
    B = (0.0, 0.0)
    C = (Tf * rng.choice([0.9, 1.0, 1.15, 1.3]), 0.0)
    F = lerp(A, B, Fraction(a, 1) / T)
    D = lerp(A, B, Fraction(a + b, 1) / T)
    E = lerp(A, C, Fraction(a, a + b))
    f = mapper([A, B, C], 800, 580, 100)
    P = {k: f(v) for k, v in dict(A=A, B=B, C=C, D=D, E=E, F=F).items()}
    sv = Svg(800, 580)
    sv.poly([P["A"], P["B"], P["C"]])
    sv.line(P["D"], P["E"])
    sv.line(P["F"], P["E"])
    sv.line(P["D"], P["C"], dash=True)
    c = centroid([P["A"], P["B"], P["C"]])
    for k in "ABCDEF":
        if k in "DEF":
            sv.dot(P[k])
        sv.vlabel(P[k], c, k)
    ratio = rs(a, b)
    stem = (f"△ABC中，F、D在AB上且A、F、D、B依序排列，E在AC上，DE∥BC，FE∥DC。"
            f"已知AF={a}，FD={b}。求AE:EC（最簡整數比，格式如 2:3）與BD的長（整數或最簡分數）。")
    fields = [dict(key="ratio", label="AE:EC（最簡整數比）", mode="ratio"),
              dict(key="BD", label="BD的長", mode="number")]
    ans = {"ratio": ratio, "BD": fs(bd)}
    givens = [f"AF={a}", f"FD={b}", "A、F、D、B依序在AB上", "E在AC上", "DE∥BC", "FE∥DC",
              "△ADC中FE∥DC；△ABC中DE∥BC"]
    steps = [f"△ADC中FE∥DC，AE:EC=AF:FD={a}:{b}，最簡為{ratio}。",
             f"AD=AF+FD={a + b}。△ABC中DE∥BC，AD:DB=AE:EC={a}:{b}。",
             f"BD=AD×{b}/{a}={fs(bd)}。"]
    return base("12_b03", seed, stem, "multi_field", ans, givens, steps, fields=fields, diagram=sv.out())


# ---------------------------------------------------------------- 12_b04
def g_12_b04(rng, seed):
    while True:
        a, b = rng.randint(40, 90), rng.randint(35, 80)
        c = 180 - a - b
        if c >= 30 and c != a and c != b:
            break
    ra, rb = math.radians(a), math.radians(b)
    rc = math.radians(c)
    ab = math.sin(rc) / math.sin(ra)
    B = (0.0, 0.0)
    C = (1.0, 0.0)
    A = (ab * math.cos(rb), ab * math.sin(rb))
    D = lerp(A, B, 0.5)
    E = lerp(A, C, 0.5)
    f = mapper([A, B, C], 800, 520, 110)
    P = {k: f(v) for k, v in dict(A=A, B=B, C=C, D=D, E=E).items()}
    sv = Svg(800, 520)
    sv.poly([P["A"], P["B"], P["C"]])
    sv.line(P["D"], P["E"])
    sv.dot(P["D"])
    sv.dot(P["E"])
    cen = centroid([P["A"], P["B"], P["C"]])
    sv.vlabel(P["A"], cen, f"A {a}°", 44)
    sv.vlabel(P["B"], cen, f"B {b}°", 50)
    sv.vlabel(P["C"], cen, "C", 34)
    sv.vlabel(P["D"], cen, "D")
    sv.vlabel(P["E"], cen, "E")
    stem = f"△ABC中，D、E分別為AB、AC的中點，∠A={a}°，∠B={b}°。求∠AED的度數（只填數字，單位為度）。"
    givens = [f"∠A={a}°", f"∠B={b}°", "D為AB中點", "E為AC中點"]
    steps = [f"∠C=180°-{a}°-{b}°={c}°。", "D、E為中點，DE∥BC。", f"同位角相等，∠AED=∠C={c}°。"]
    return base("12_b04", seed, stem, "number", str(c), givens, steps, diagram=sv.out())


# ---------------------------------------------------------------- 12_b05
def g_12_b05(rng, seed):
    ab, bc, ca = pick_sides(rng)
    de = Fraction(bc, 2)
    per = Fraction(ab + bc + ca, 2)
    A, B, C = tri_from_sides(ab, bc, ca)
    D, E = lerp(A, B, 0.5), lerp(A, C, 0.5)
    f = mapper([A, B, C], 800, 560, 100)
    P = {k: f(v) for k, v in dict(A=A, B=B, C=C, D=D, E=E).items()}
    sv = Svg(800, 560)
    sv.poly([P["A"], P["B"], P["C"]])
    sv.line(P["D"], P["E"])
    sv.dot(P["D"])
    sv.dot(P["E"])
    cen = centroid([P["A"], P["B"], P["C"]])
    for k in "ABCDE":
        sv.vlabel(P[k], cen, k)
    stem = (f"△ABC中，AB={ab}，BC={bc}，CA={ca}，D、E分別為AB、AC的中點。"
            f"求DE的長與△ADE的周長。可填整數、分數或等值小數（如 7/2）。")
    fields = [dict(key="DE", label="DE的長", mode="number"),
              dict(key="perimeter", label="△ADE的周長", mode="number")]
    ans = {"DE": fs(de), "perimeter": fs(per)}
    givens = [f"AB={ab}", f"BC={bc}", f"CA={ca}", "D為AB中點", "E為AC中點"]
    steps = [f"DE為中線段，DE=BC/2={fs(de)}。", f"AD=AB/2={fs(Fraction(ab, 2))}，AE=CA/2={fs(Fraction(ca, 2))}。",
             f"△ADE周長=AD+AE+DE={fs(per)}（為△ABC周長的一半）。"]
    return base("12_b05", seed, stem, "multi_field", ans, givens, steps, fields=fields, diagram=sv.out())


# ---------------------------------------------------------------- 12_b06
def g_12_b06(rng, seed):
    while True:
        a, b = rng.randint(2, 8), rng.randint(2, 8)
        if b > a:
            break
    d = rng.randint(1,12)
    want = "DE"
    de = Fraction(d*a,b-a)
    ef = de*Fraction(b,a)
    res=de
    s = 320.0 / (a + b)
    y1 = 100.0
    y2 = y1 + a * s
    y3 = y2 + b * s
    k1 = rng.choice([-0.3, -0.15, 0.15, 0.3])
    k2 = rng.choice([-0.3, -0.15, 0.15, 0.3])
    x1, x2 = 250.0, 520.0

    def pt(x0, k, y):
        return (x0 + k * (y - y1), y)

    A, B, C = pt(x1, k1, y1), pt(x1, k1, y2), pt(x1, k1, y3)
    D, E, F = pt(x2, k2, y1), pt(x2, k2, y2), pt(x2, k2, y3)
    sv = Svg(840, 540)
    for y, n in ((y1, "l1"), (y2, "l2"), (y3, "l3")):
        sv.line((80, y), (740, y))
        sv.text((795, y), n)
    sv.line((A[0] - 30 * k1 * 0 + k1 * -30, y1 - 30), C if False else (C[0] + k1 * 30, y3 + 30))
    sv.line((D[0] - k2 * 30, y1 - 30), (F[0] + k2 * 30, y3 + 30))
    for p, t, dx in ((A, "A", -34), (B, "B", -34), (C, "C", -34), (D, "D", 34), (E, "E", 34), (F, "F", 34)):
        sv.dot(p)
        sv.text((p[0] + dx, p[1] - 22), t)
    stem = (f"l1∥l2∥l3，兩條直線分別交三線於A、B、C與D、E、F（A、D在l1，B、E在l2，C、F在l3）。"
            f"已知AB={a}，BC={b}，DF比DE的2倍多{d}。求DE的長。")
    givens = ["l1∥l2∥l3", f"AB={a}", f"BC={b}", f"DF=2DE+{d}", f"求{want}",
              "平行線截兩直線，對應線段成比例"]
    steps = [f"平行線截線段成比例：DE:EF=AB:BC={a}:{b}。", f"設DE=x，則EF={b}/{a}x；由 DF=DE+EF=2DE+{d}，解得 x={fs(de)}。",
             f"所求{want}={fs(res)}。"]
    return base("12_b06", seed, stem, "number", fs(res), givens, steps, diagram=sv.out())


# ---------------------------------------------------------------- 12_b07
def g_12_b07(rng, seed):
    n = rng.randint(4, 7)
    k = rng.randint(1, n - 1)
    L = rng.randint(6, 30)
    ac = Fraction(L * k, n)
    ratio = rs(k, n - k)
    A, B = (100.0, 440.0), (700.0, 440.0)
    th = math.radians(55)
    step = 58.0
    pts = [(A[0] + step * i * math.cos(th), A[1] - step * i * math.sin(th)) for i in range(n + 1)]
    sv = Svg(800, 520)
    sv.line(A, B)
    sv.line(A, (pts[n][0] + 25 * math.cos(th), pts[n][1] - 25 * math.sin(th)))
    sv.line(pts[n], B)
    Cc = lerp(A, B, Fraction(k, n))
    sv.line(pts[k], Cc, dash=True)
    for i in range(1, n + 1):
        sv.dot(pts[i], 6)
        sv.text((pts[i][0] - 48, pts[i][1]), f"P{i}")
    sv.dot(A)
    sv.dot(B)
    sv.dot(Cc)
    sv.text((A[0] - 26, A[1] + 8), "A")
    sv.text((B[0] + 26, B[1] + 8), "B")
    sv.text((Cc[0], Cc[1] + 42), "C")
    stem = (f"線段AB={L}。在從A出發的射線上，以圓規依序截取等距點P1、P2、…、P{n}"
            f"（AP1=P1P2=…=P{n - 1}P{n}），連接P{n}B，再過P{k}作P{n}B的平行線交AB於C。"
            f"求AC:CB（最簡整數比，格式如 2:3）與AC的長（整數或最簡分數）。")
    fields = [dict(key="ratio", label="AC:CB（最簡整數比）", mode="ratio"),
              dict(key="AC", label="AC的長", mode="number")]
    ans = {"ratio": ratio, "AC": fs(ac)}
    givens = [f"AB={L}", f"射線上等距點共{n}個，P{n}為最遠點", f"AP{k}:P{k}P{n}={k}:{n - k}",
              f"P{k}C∥P{n}B，C在AB上"]
    steps = [f"P{k}C∥P{n}B，所以AC:CB=AP{k}:P{k}P{n}={k}:{n - k}，最簡為{ratio}。",
             f"AC=AB×{k}/{n}={fs(ac)}。"]
    return base("12_b07", seed, stem, "multi_field", ans, givens, steps, fields=fields, diagram=sv.out())


# ---------------------------------------------------------------- 12_m01
def g_12_m01(rng, seed):
    s = rng.choice([4, 6, 8, 10, 12, 14, 16])
    v = rng.choice(["B", "C"])
    h = s * math.sqrt(3) / 2
    Bp, Cp = (0.0, 0.0), (float(s), 0.0)
    A, D = (s / 2, h), (s / 2, -h)
    f = mapper([A, D, Bp, Cp], 800, 640, 100)
    P = {k: f(x) for k, x in dict(A=A, B=Bp, C=Cp, D=D).items()}
    if v == "B":
        M, N = lerp(A, Bp, 0.5), lerp(D, Bp, 0.5)
        m1, m2, vx = "AB", "BD", "B"
    else:
        M, N = lerp(A, Cp, 0.5), lerp(D, Cp, 0.5)
        m1, m2, vx = "AC", "CD", "C"
    M2, N2 = f(M), f(N)
    sv = Svg(800, 640)
    sv.poly([P["A"], P["B"], P["D"], P["C"]])
    sv.line(P["B"], P["C"], dash=True)
    sv.line(M2, N2)
    sv.dot(M2)
    sv.dot(N2)
    cen = centroid(list(P.values()))
    for k in "ABCD":
        sv.vlabel(P[k], cen, k)
    sv.vlabel(M2, cen, "M")
    sv.vlabel(N2, cen, "N")
    ans = rad3(s // 2)
    stem = (f"△ABC與△DBC皆為邊長{s}的正三角形，共用邊BC，A、D在BC的兩側，使ABDC成為菱形。"
            f"M、N分別為{m1}、{m2}的中點（兩邊共用頂點{vx}）。求MN的長，以最簡根式表示（如 2*sqrt(3)）。")
    givens = [f"AB=BC=CA=DB=DC={s}", "A、D在BC異側", "ABDC為菱形，BC與AD為兩對角線",
              f"M為{m1}中點，N為{m2}中點",
              f"座標示意：B(0,0)、C({s},0)、A({s / 2:g},{s}*sqrt(3)/2)、D({s / 2:g},-{s}*sqrt(3)/2)"]
    steps = [f"AD為菱形另一條對角線，AD=2×{s}×sqrt(3)/2={rad3(s)}。",
             f"M、N為△{'ABD' if v == 'B' else 'ACD'}兩邊中點，MN為中線段，MN∥AD。", f"MN=AD/2={ans}。"]
    return base("12_m01", seed, stem, "expression", ans, givens, steps, diagram=sv.out())


# ---------------------------------------------------------------- ch1_c03
def g_ch1_c03(rng, seed):
    bc = rng.choice([8, 10, 12, 14, 16, 18, 20])
    h = bc // 2
    k = rng.choice([3, 4, 5])
    cases = [
        (True, f"△ABC中，D、E分別為AB、AC的中點，BC={bc}，則DE∥BC且DE={h}。",
         [f"BC={bc}", "D、E為AB、AC中點", f"DE∥BC且DE={h}"],
         f"中線段平行第三邊且等於一半，DE={bc}/2={h}，敘述正確。"),
        (False, f"△ABC中，D、E分別為AB、AC的中點，BC={bc}，則DE∥BC且DE={bc * 2}。",
         [f"BC={bc}", "D、E為AB、AC中點", f"DE={bc * 2}"],
         f"DE應為BC的一半={h}，不是{bc * 2}，敘述錯誤。"),
        (False, f"△ABC中，D、E分別在AB、AC上且DE∥BC，則DE一定等於BC的一半。",
         ["D、E在AB、AC上", "DE∥BC", "D、E不一定為中點"],
         "只有D、E為中點時DE才等於BC的一半；一般DE∥BC只能得到成比例，敘述錯誤。"),
        (True, f"△ABC中，D為AB中點，E在AC上且DE∥BC，則E為AC中點，且DE={h}（BC={bc}）。",
         ["D為AB中點", "E在AC上", "DE∥BC", f"BC={bc}"],
         f"由AD:DB=AE:EC=1:1，E為中點，DE=BC/2={h}，敘述正確。"),
        (True, f"△ABC中，D為AB中點，E為BC中點，AC={bc}，則DE∥AC且DE={h}。",
         ["D為AB中點", "E為BC中點", f"AC={bc}"],
         f"D、E為AB、BC中點，連線平行第三邊AC且等於其一半={h}，敘述正確。"),
        (False, f"△ABC中，D、E分別為AB、AC的中點，若DE={h}，則BC={h // 1 if h % 2 else h // 2}。",
         ["D、E為AB、AC中點", f"DE={h}"],
         f"BC=2DE={bc}，不是{h // 1 if h % 2 else h // 2}，敘述錯誤。"),
        (False, f"△ABC中，D為AB中點，E在AC上且AE=AC×1/{k}，則DE∥BC。",
         ["D為AB中點", f"AE:AC=1:{k}", f"k={k}"],
         f"若DE∥BC，需AE:AC=AD:AB=1:2，但此處為1:{k}，敘述錯誤。"),
    ]
    if k == 2:
        pass
    t, st, gv, ex = rng.choice(cases)
    ans = "A" if t else "B"
    stem = f"判斷下列敘述是否正確：{st}"
    ch = [dict(label="A", text="正確"), dict(label="B", text="錯誤")]
    return base("ch1_c03", seed, stem, "yes_no", ans, gv, [ex], choices=ch)


# ---------------------------------------------------------------- ch1_k02
def g_ch1_k02(rng, seed):
    while True:
        p, q = rng.randint(1, 4), rng.randint(1, 4)
        if gcd(p, q) != 1:
            continue
        bt = rng.randint(6, 24)
        m = rng.randint(4, 24)
        x = Fraction(m * (p + q) - p * bt, q)
        if x > 0 and x != bt:
            break
    xf = float(x)
    Wd = max(float(bt), xf)
    s = 560.0 / Wd
    B = (100.0, 360.0)
    C = (100.0 + bt * s, 360.0)
    A = (100.0 + (bt - xf) * s / 2 + rng.choice([-30, 0, 30]), 130.0)
    D = (A[0] + xf * s, 130.0)
    t = Fraction(p, p + q)
    Pp, Qp = lerp(A, B, t), lerp(D, C, t)
    sv = Svg(800, 480)
    sv.poly([A, B, C, D])
    sv.line(Pp, Qp, dash=True)
    sv.dot(Pp)
    sv.dot(Qp)
    cen = centroid([A, B, C, D])
    for pt, nm in ((A, "A"), (B, "B"), (C, "C"), (D, "D"), (Pp, "P"), (Qp, "Q")):
        sv.vlabel(pt, cen, nm)
    stem = (f"梯形ABCD中，AD∥BC，P在AB上、Q在CD上，且PQ∥BC，AP:PB={p}:{q}。"
            f"已知PQ={m}，BC={bt}，求AD的長，可填整數、分數或等值小數。")
    givens = ["AD∥PQ∥BC", f"AP:PB={p}:{q}", f"PQ={m}", f"BC={bt}", "P在AB上，Q在CD上"]
    steps = [f"PQ=AD+(BC-AD)×AP/AB=(AD×{q}+BC×{p})/{p + q}。",
             f"{m}=(AD×{q}+{bt}×{p})/{p + q}，AD×{q}={m * (p + q)}-{bt * p}。", f"AD={fs(x)}。"]
    return base("ch1_k02", seed, stem, "number", fs(x), givens, steps, diagram=sv.out())


GEN = {
    "12_b01": g_12_b01, "12_b02": g_12_b02, "12_b03": g_12_b03, "12_b04": g_12_b04,
    "12_b05": g_12_b05, "12_b06": g_12_b06, "12_b07": g_12_b07, "12_m01": g_12_m01,
    "ch1_c03": g_ch1_c03, "ch1_k02": g_ch1_k02,
}


def generate(kind, seed):
    if kind not in GEN:
        raise ValueError("unknown kind: " + str(kind))
    rng = random.Random(f"{kind}|{seed}")
    return GEN[kind](rng, seed)