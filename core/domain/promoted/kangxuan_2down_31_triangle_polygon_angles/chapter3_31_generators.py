import random
import math
from fractions import Fraction


def _fmt(v):
    v = Fraction(v)
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def _lin(p, b=0):
    s = "x" if p == 1 else f"{p}x"
    if b > 0:
        s += f"+{b}"
    elif b < 0:
        s += f"-{-b}"
    return s


def _res(kind, seed, stem, mode, answer, givens, steps, fields=None, choices=None, diagram=None):
    return {"kind": kind, "seed": seed, "stem": stem, "answer_mode": mode, "answer": answer,
            "givens": givens, "reference_steps": steps, "fields": fields, "choices": choices,
            "diagram": diagram, "table_data": None}


# ---------------- SVG helpers ----------------
def _f(v):
    return f"{v:.1f}"


def _unit(v):
    d = math.hypot(v[0], v[1]) or 1e-9
    return (v[0] / d, v[1] / d)


def _vec(p, q):
    return (q[0] - p[0], q[1] - p[1])


def _line(p, q, w=3, c="#222", dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{_f(p[0])}" y1="{_f(p[1])}" x2="{_f(q[0])}" y2="{_f(q[1])}" '
            f'stroke="{c}" stroke-width="{w}" stroke-linecap="round"{d}/>')


def _poly(pts, fill="none", c="#222", w=3):
    s = " ".join(f"{_f(x)},{_f(y)}" for x, y in pts)
    return f'<polygon points="{s}" fill="{fill}" stroke="{c}" stroke-width="{w}" stroke-linejoin="round"/>'


def _txt(p, s, size=28, c="#111"):
    return (f'<text x="{_f(p[0])}" y="{_f(p[1] + size * 0.35)}" font-size="{size}" '
            f'font-family="Arial, sans-serif" text-anchor="middle" fill="{c}">{s}</text>')


def _dot(p, r=4):
    return f'<circle cx="{_f(p[0])}" cy="{_f(p[1])}" r="{r}" fill="#222"/>'


def _svg(body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 440" width="600" height="440">'
            '<rect x="0" y="0" width="600" height="440" fill="white"/>' + body + '</svg>')


def _note():
    return _txt((300, 420), "示意圖,未依比例", 28, "#555")


def _fit(pts, mx, my):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    w = (max(xs) - min(xs)) or 1e-9
    h = (max(ys) - min(ys)) or 1e-9
    s = min((600 - 2 * mx) / w, (440 - 2 * my) / h)
    cx = (max(xs) + min(xs)) / 2
    cy = (max(ys) + min(ys)) / 2
    return lambda p: (300 + (p[0] - cx) * s, 220 - (p[1] - cy) * s)


def _vlabel(P, Q1, Q2, d=34):
    u1 = _unit(_vec(P, Q1))
    u2 = _unit(_vec(P, Q2))
    v = (-(u1[0] + u2[0]), -(u1[1] + u2[1]))
    if math.hypot(*v) < 1e-6:
        v = (-u1[1], u1[0])
    v = _unit(v)
    return (P[0] + d * v[0], P[1] + d * v[1])


def _clabel(P, cen, d=34):
    v = _unit(_vec(cen, P))
    return (P[0] + d * v[0], P[1] + d * v[1])


def _arc(P, u, v, r, c="#c33", w=3):
    a1 = math.atan2(-u[1], u[0])
    a2 = math.atan2(-v[1], v[0])
    d = (a2 - a1 + math.pi) % (2 * math.pi) - math.pi
    if d < 0:
        a1 = a2
        d = -d
    a3 = a1 + d
    p1 = (P[0] + r * math.cos(a1), P[1] - r * math.sin(a1))
    p2 = (P[0] + r * math.cos(a3), P[1] - r * math.sin(a3))
    return (f'<path d="M {_f(p1[0])} {_f(p1[1])} A {r} {r} 0 0 0 {_f(p2[0])} {_f(p2[1])}" '
            f'fill="none" stroke="{c}" stroke-width="{w}"/>')


def _arrow(p, q, pos=0.55, c="#1a5fb4"):
    u = _unit(_vec(p, q))
    m = (p[0] + (q[0] - p[0]) * pos, p[1] + (q[1] - p[1]) * pos)
    tip = (m[0] + 12 * u[0], m[1] + 12 * u[1])
    base = (m[0] - 10 * u[0], m[1] - 10 * u[1])
    n = (-u[1], u[0])
    b1 = (base[0] + 10 * n[0], base[1] + 10 * n[1])
    b2 = (base[0] - 10 * n[0], base[1] - 10 * n[1])
    return _line(p, q, 4, c) + _poly([tip, b1, b2], c, c, 1)


def _tri_base(angP, angQ):
    """P=(0,0), Q=(1,0); return apex R with angles angP at P and angQ at Q (degrees)."""
    angR = 180 - angP - angQ
    r = math.sin(math.radians(angQ)) / math.sin(math.radians(angR))
    return (r * math.cos(math.radians(angP)), r * math.sin(math.radians(angP)))


# ---------------- generators ----------------
def _g_b01a(rng, k, s):
    a = rng.choice([v for v in range(15, 76) if v != 45])
    stem = f"∠1 = {a}°。∠2 是 ∠1 的餘角,∠3 是 ∠2 的餘角。求 ∠3 的度數。"
    steps = [f"∠2 = 90° − {a}° = {90 - a}°", f"∠3 = 90° − {90 - a}° = {a}°"]
    g = {"angle1": a, "relation1": "∠2 與 ∠1 互餘", "relation2": "∠3 與 ∠2 互餘", "ask": "∠3"}
    return _res(k, s, stem, "number", str(a), g, steps)


def _g_b01b(rng, k, s):
    a = rng.choice([v for v in range(10, 81) if v != 45])
    stem = f"∠A = {a}°。求 ∠A 的補角與 ∠A 的餘角相差多少度?(取正值)"
    steps = [f"∠A 的補角 = 180° − {a}° = {180 - a}°", f"∠A 的餘角 = 90° − {a}° = {90 - a}°",
             f"差 = {180 - a}° − {90 - a}° = 90°"]
    g = {"angle_A": a, "compare": "補角與餘角"}
    return _res(k, s, stem, "number", "90", g, steps)


def _g_b02(rng, k, s):
    while True:
        x = rng.randint(6, 30)
        p1, p2 = rng.sample(range(2, 10), 2)
        th = rng.randint(96, 168)
        b1 = th - p1 * x
        b2 = th - p2 * x
        if abs(b1) <= 60 and abs(b2) <= 60:
            break
    e1, e2 = _lin(p1, b1), _lin(p2, b2)
    psi = 180 - th
    t = rng.randint(12, 40)
    O = (300, 215)
    R = 150

    def pt(a, r):
        return (O[0] + r * math.cos(math.radians(a)), O[1] - r * math.sin(math.radians(a)))
    angs = {"D": t, "A": t + psi, "B": t + 180, "C": t + 180 + psi}
    body = _line(pt(angs["A"], R), pt(angs["C"], R), 4) + _line(pt(angs["B"], R), pt(angs["D"], R), 4)
    for nm, a in angs.items():
        body += _txt(pt(a, R + 32), nm)
    body += _dot(O) + _txt(pt(t + psi / 2, 54), "O", 24)
    uA = (math.cos(math.radians(angs["A"])), -math.sin(math.radians(angs["A"])))
    uB = (math.cos(math.radians(angs["B"])), -math.sin(math.radians(angs["B"])))
    uC = (math.cos(math.radians(angs["C"])), -math.sin(math.radians(angs["C"])))
    uD = (math.cos(math.radians(angs["D"])), -math.sin(math.radians(angs["D"])))
    body += _arc(O, uA, uB, 40) + _arc(O, uC, uD, 40)
    svg = _svg(body)
    x_sol = Fraction(b2 - b1, p1 - p2)
    stem = (f"兩直線 AC 與 BD 相交於 O 點(如圖),∠AOB = ({e1})°,∠COD = ({e2})°。"
            f"先求 x,再填入 ∠AOB 與其鄰角 ∠BOC 的度數。")
    steps = [f"∠AOB 與 ∠COD 是對頂角,所以 {e1} = {e2}", f"解得 x = {_fmt(x_sol)}",
             f"∠AOB = {th}°(鈍角)", f"∠BOC 與 ∠AOB 互補,∠BOC = 180° − {th}° = {psi}°"]
    fields = [{"key": "obtuse", "label": "鈍角 ∠AOB(度)", "mode": "number"},
              {"key": "acute", "label": "銳角 ∠BOC(度)", "mode": "number"}]
    g = {"lines": ["AC", "BD"], "intersection": "O", "angle_AOB": f"({e1})°", "angle_COD": f"({e2})°"}
    return _res(k, s, stem, "multi_field", {"obtuse": str(th), "acute": str(psi)}, g, steps, fields=fields, diagram=svg)


def _g_b03a(rng, k, s):
    while True:
        x = rng.randint(5, 25)
        a = [rng.randint(1, 4) for _ in range(3)]
        rem = 180 - x * sum(a)
        if rem < 0:
            continue
        c1, c2 = rng.randint(0, rem), rng.randint(0, rem)
        lo, hi = sorted((c1, c2))
        b = [lo, hi - lo, rem - hi]
        ang = [a[i] * x + b[i] for i in range(3)]
        if all(35 <= v <= 110 for v in ang) and len(set(ang)) >= 2:
            break
    ex = [_lin(a[i], b[i]) for i in range(3)]
    R = _tri_base(ang[1], ang[2])
    Bm, Cm, Am = (0, 0), (1, 0), R
    f = _fit([Bm, Cm, Am], 100, 90)
    Bp, Cp, Ap = f(Bm), f(Cm), f(Am)
    body = _poly([Ap, Bp, Cp], "#f4f8ff", "#222", 4)
    body += _txt(_vlabel(Ap, Bp, Cp), "A") + _txt(_vlabel(Bp, Ap, Cp), "B") + _txt(_vlabel(Cp, Ap, Bp), "C")
    stem = (f"△ABC 中,∠A = ({ex[0]})°,∠B = ({ex[1]})°,∠C = ({ex[2]})°。"
            f"先求 x,再填入三個內角的度數。")
    sa, sb = sum(a), sum(b)
    steps = [f"內角和 180°:({ex[0]}) + ({ex[1]}) + ({ex[2]}) = 180", f"{sa}x + {sb} = 180,x = {x}",
             f"∠A = {ang[0]}°,∠B = {ang[1]}°,∠C = {ang[2]}°"]
    fields = [{"key": "A", "label": "∠A(度)", "mode": "number"}, {"key": "B", "label": "∠B(度)", "mode": "number"},
              {"key": "C", "label": "∠C(度)", "mode": "number"}]
    g = {"angle_A": f"({ex[0]})°", "angle_B": f"({ex[1]})°", "angle_C": f"({ex[2]})°"}
    return _res(k, s, stem, "multi_field", {"A": str(ang[0]), "B": str(ang[1]), "C": str(ang[2])}, g, steps,
                fields=fields, diagram=_svg(body))


def _g_b03b(rng, k, s):
    while True:
        S = rng.choice([6, 8, 9, 12, 15, 18, 20, 24])
        x = 360 // S
        c1, c2 = rng.randint(1, S - 1), rng.randint(1, S - 1)
        lo, hi = sorted((c1, c2))
        m = [lo, hi - lo, S - hi]
        if min(m) < 1 or len(set(m)) == 1 and S not in (6,) and rng.random() < 0.9:
            continue
        ext = [mi * x for mi in m]
        if all(45 <= e <= 135 for e in ext) and len(set(m)) >= 2:
            break
    inter = [180 - e for e in ext]
    Rm = _tri_base(inter[1], inter[2])
    Bm, Cm, Am = (0, 0), (1, 0), Rm
    f = _fit([Bm, Cm, Am], 110, 100)
    Bp, Cp, Ap = f(Bm), f(Cm), f(Am)
    L = 70
    body = _poly([Ap, Bp, Cp], "#f4f8ff", "#222", 4)
    # extensions: at A extend CA, at B extend AB, at C extend BC
    specs = [(Ap, Cp, Bp, "1"), (Bp, Ap, Cp, "2"), (Cp, Bp, Ap, "3")]
    for V, frm, other, lab in specs:
        ue = _unit(_vec(frm, V))
        end = (V[0] + L * ue[0], V[1] + L * ue[1])
        body += _line(V, end, 4)
        uo = _unit(_vec(V, other))
        bis = _unit((uo[0] + ue[0], uo[1] + ue[1]))
        body += _arc(V, uo, ue, 30)
        body += _txt((V[0] + 58 * bis[0], V[1] + 58 * bis[1]), lab, 28, "#c33")
    body += _txt(_vlabel(Ap, Bp, Cp, 44), "A") + _txt(_vlabel(Bp, Ap, Cp, 44), "B") + _txt(_vlabel(Cp, Ap, Bp, 44), "C")
    ex = [_lin(mi, 0) for mi in m]
    stem = (f"△ABC 的三個頂點各取一個外角(如圖,依序為 ∠1、∠2、∠3),"
            f"∠1 = ({ex[0]})°,∠2 = ({ex[1]})°,∠3 = ({ex[2]})°。求這三個外角的度數。")
    steps = ["三角形的外角和為 360°", f"({ex[0]}) + ({ex[1]}) + ({ex[2]}) = 360,{S}x = 360,x = {x}",
             f"∠1 = {ext[0]}°,∠2 = {ext[1]}°,∠3 = {ext[2]}°(皆小於 180°)"]
    fields = [{"key": "e1", "label": "∠1(度)", "mode": "number"}, {"key": "e2", "label": "∠2(度)", "mode": "number"},
              {"key": "e3", "label": "∠3(度)", "mode": "number"}]
    g = {"exterior_1": f"({ex[0]})°", "exterior_2": f"({ex[1]})°", "exterior_3": f"({ex[2]})°",
         "extensions": "延長 CA、AB、BC"}
    return _res(k, s, stem, "multi_field", {"e1": str(ext[0]), "e2": str(ext[1]), "e3": str(ext[2])}, g, steps,
                fields=fields, diagram=_svg(body))


def _g_b04(rng, k, s):
    while True:
        a = rng.randint(35, 80)
        B = rng.randint(35, 100)
        C = 180 - a - B
        if C >= 35:
            break
    Cm = _tri_base(a, B)
    Am, Bm = (0, 0), (1, 0)
    f = _fit([Am, Bm, Cm], 110, 100)
    Ap, Bp, Cp = f(Am), f(Bm), f(Cm)
    body = _poly([Ap, Bp, Cp], "none", "#999", 2)
    body += _arrow(Ap, Bp) + _arrow(Bp, Cp) + _arrow(Cp, Ap)
    body += _arc(Ap, _unit(_vec(Ap, Bp)), _unit(_vec(Ap, Cp)), 40)
    body += _txt(_vlabel(Ap, Bp, Cp), "A") + _txt(_vlabel(Bp, Ap, Cp), "B") + _txt(_vlabel(Cp, Ap, Bp), "C")
    body += _note()
    stem = (f"小安沿三角形小徑 ABC 行走:由 A 出發走向 B,在 B 轉彎後走向 C,在 C 再轉彎後朝向 A 前進。"
            f"每次轉彎都向同一側轉,轉角取 0° 到 180° 之間。已知 ∠A = {a}°(如圖)。"
            f"求小安在 B、C 兩處轉彎的角度總和。")
    ans = 180 + a
    steps = ["在 B 轉彎的角度 = ∠B 的外角 = 180° − ∠B", "在 C 轉彎的角度 = ∠C 的外角 = 180° − ∠C",
             "總和 = 360° − (∠B + ∠C)", f"∠B + ∠C = 180° − {a}° = {180 - a}°", f"總和 = 360° − {180 - a}° = {ans}°"]
    g = {"angle_A": a, "path": "A→B→C→A", "turn_points": ["B", "C"], "turn_range": "0°到180°"}
    return _res(k, s, stem, "number", str(ans), g, steps, diagram=_svg(body))


def _g_b05(rng, k, s):
    while True:
        x = rng.randint(4, 25)
        p = rng.randint(2, 6)
        A = rng.randint(30, 75)
        B = rng.randint(30, 75)
        if A == B:
            continue
        e = A + B
        q = e - p * x
        if 65 <= e <= 150 and abs(q) <= 50 and q != 0:
            break
    Cint = 180 - A - B
    Am0 = _tri_base(B, Cint)
    Bm, Cm, Dm = (0, 0), (1, 0), (1.5, 0)
    f = _fit([Bm, Cm, Am0, Dm], 100, 100)
    Bp, Cp, Ap, Dp = f(Bm), f(Cm), f(Am0), f(Dm)
    body = _poly([Ap, Bp, Cp], "#f4f8ff", "#222", 4) + _line(Cp, Dp, 4)
    body += _arc(Cp, _unit(_vec(Cp, Ap)), (1, 0), 36)
    body += _txt(_vlabel(Ap, Bp, Cp), "A") + _txt(_vlabel(Bp, Ap, Cp), "B")
    body += _txt((Cp[0], Cp[1] + 40), "C") + _txt((Dp[0] + 32, Dp[1]), "D")
    ex = _lin(p, q)
    stem = f"△ABC 中,延長 BC 到 D 點(如圖),∠ACD = ({ex})°,∠A = {A}°,∠B = {B}°。求 x。"
    steps = ["∠ACD 是 △ABC 的外角,等於兩個不相鄰內角的和", f"{ex} = {A} + {B} = {e}", f"{p}x = {e - q},x = {x}"]
    g = {"angle_A": A, "angle_B": B, "exterior_ACD": f"({ex})°", "extension": "BC 延長到 D"}
    return _res(k, s, stem, "number", str(x), g, steps, diagram=_svg(body))


def _g_b06(rng, k, s):
    n = rng.randint(5, 8)
    while True:
        r = [180 // n] * n
        r[0] += 180 - sum(r)
        for _ in range(30):
            i, j = rng.sample(range(n), 2)
            dd = rng.randint(1, 6)
            if r[i] - dd >= 12 and r[j] + dd <= 58:
                r[i] -= dd
                r[j] += dd
        ang = [180 - r[i - 1] - r[i] for i in range(n)]
        if all(60 <= a <= 160 for a in ang) and len(set(ang)) >= 3:
            break
    L = "ABCDEFGH"[:n]
    off = rng.randint(0, 359)
    cum = off
    pts = []
    for i in range(n):
        pts.append((math.cos(math.radians(cum)), math.sin(math.radians(cum))))
        cum += 2 * r[i]
    f = _fit(pts, 110, 90)
    pp = [f(p) for p in pts]
    body = _poly(pp, "#f4f8ff", "#222", 4)
    for i in range(n):
        body += _txt(_vlabel(pp[i], pp[i - 1], pp[(i + 1) % n]), L[i])
    terms = []
    i = 0
    while i < n - 1:
        if i + 1 < n - 1:
            terms.append(f"∠{L[i]} + ∠{L[i + 1]} = {ang[i] + ang[i + 1]}°")
            i += 2
        else:
            terms.append(f"∠{L[i]} = {ang[i]}°")
            i += 1
    total = (n - 2) * 180
    known = sum(ang[:n - 1])
    stem = f"凸 {n} 邊形 {L} 中(如圖),{ '、'.join(terms) }。求 ∠{L[-1]} 的度數。"
    steps = [f"{n} 邊形內角和 = ({n} − 2) × 180° = {total}°", f"已知各角和 = {known}°",
             f"∠{L[-1]} = {total}° − {known}° = {ang[-1]}°"]
    g = {"n": n, "given_sums": terms, "interior_sum": total}
    return _res(k, s, stem, "number", str(ang[-1]), g, steps, diagram=_svg(body))


def _regpoly(kk):
    pts = [(0.0, 0.0), (1.0, 0.0)]
    for j in range(1, kk - 1):
        th = math.radians(360 * j / kk)
        last = pts[-1]
        pts.append((last[0] + math.cos(th), last[1] + math.sin(th)))
    return pts


def _g_b07(rng, k, s):
    while True:
        n, m = rng.sample([3, 4, 5, 6, 8, 9, 10, 12], 2)
        if abs(360/n - 360/m) >= 25:
            break
    pn, pm = _regpoly(n), _regpoly(m)
    f = _fit(pn + pm, 100, 90)
    Pn = [f(p) for p in pn]
    Pm = [f(p) for p in pm]
    cn = (sum(p[0] for p in Pn) / n, sum(p[1] for p in Pn) / n)
    cm = (sum(p[0] for p in Pm) / m, sum(p[1] for p in Pm) / m)
    body = _poly(Pn, "none", "#1f77b4", 4) + _poly(Pm, "none", "#d62728", 4)
    A, B = Pn[0], Pn[1]
    body += _txt((A[0] - 28, A[1] + 30), "A") + _txt((B[0] + 28, B[1] + 30), "B")
    E, F = Pn[-1], Pm[-1]
    labels = [(E, "E", "#1f77b4"), (F, "F", "#d62728")]
    labels.sort(key=lambda item: item[0][1])
    cx = min(E[0], F[0]) - 55
    ymid = (E[1] + F[1]) / 2
    for (pt, name, color), yy in zip(labels, (ymid - 32, ymid + 32)):
        body += _dot(pt) + _line(pt, (cx + 14, yy), 2, color) + _txt((cx, yy), name, 28, color)
    stem = (f"正 {n} 邊形(藍)與正 {m} 邊形(紅)共用邊 AB,且位在 AB 的同一側(如圖)。"
            f"E 是正 {n} 邊形中與 A 相鄰、且不是 B 的頂點,F 是正 {m} 邊形中與 A 相鄰、且不是 B 的頂點。求 ∠EAF 的度數。")
    In = 180 - Fraction(360, n)
    Im = 180 - Fraction(360, m)
    ans = abs(In - Im)
    steps = [f"正 {n} 邊形每個內角 = 180° − 360°/{n} = {_fmt(In)}°", f"正 {m} 邊形每個內角 = 180° − 360°/{m} = {_fmt(Im)}°",
             "兩個內角都以 AB 為一邊且在同側,∠EAF 為兩內角之差", f"∠EAF = |{_fmt(In)}° − {_fmt(Im)}°| = {_fmt(ans)}°"]
    g = {"polygon_1": f"正{n}邊形", "polygon_2": f"正{m}邊形", "shared_side": "AB", "same_side": True}
    return _res(k, s, stem, "number", _fmt(ans), g, steps, diagram=_svg(body))


def _g_b08(rng, k, s):
    n = rng.choice([5, 6, 8, 9, 10, 12, 15, 18, 20, 24, 30, 36])
    T = (n - 2) * 180
    ans = Fraction(360, n)
    stem = f"某正多邊形的內角和為 {T}°。求它每一個外角的度數。"
    steps = [f"(n − 2) × 180° = {T}°,n − 2 = {n - 2},n = {n}", f"正 {n} 邊形外角和 360°,每個外角 = 360° ÷ {n} = {_fmt(ans)}°"]
    return _res(k, s, stem, "number", _fmt(ans), {"interior_sum": T, "regular": True}, steps)


def _g_m01(rng, k, s):
    while True:
        x, y = rng.randint(45, 75), rng.randint(45, 75)
        z = 180 - x - y
        if 45 <= z <= 75:
            break
    Rm = _tri_base(x, y)
    Pm, Qm = (0, 0), (1, 0)
    f = _fit([Pm, Qm, Rm], 160, 165)
    P, Q, R = f(Pm), f(Qm), f(Rm)
    K = 70

    def ext(V, W):
        u = _unit(_vec(W, V))
        return (V[0] + K * u[0], V[1] + K * u[1])
    A, B = ext(P, R), ext(P, Q)
    C, D = ext(Q, P), ext(Q, R)
    E, F = ext(R, Q), ext(R, P)
    body = ""
    for tri in ([P, A, B], [Q, C, D], [R, E, F]):
        body += _poly(tri, "#e8f0ff", "#222", 3)
    body += _poly([P, Q, R], "#fff3d6", "#222", 4)
    for lab, pt, a, b in (("A", A, P, B), ("B", B, P, A), ("C", C, Q, D), ("D", D, Q, C), ("E", E, R, F), ("F", F, R, E)):
        body += _txt(_vlabel(pt, a, b), lab)
    body += _note()
    stem = ("圖中間有一個三角形,它每個頂點處的兩邊都向外延長,各與一條線段圍成一個小三角形,"
            "共三個小三角形(每個小三角形都以中間三角形的一個頂點為頂點)。"
            "∠A、∠B、∠C、∠D、∠E、∠F 分別是三個小三角形外側的六個內角。求 ∠A+∠B+∠C+∠D+∠E+∠F 的度數。")
    steps = ["每個小三角形內角和為 180°,三個共 540°",
             "小三角形在中間三角形頂點處的角與中間三角形的內角是對頂角,三個合計 = 中間三角形內角和 = 180°",
             "六個外側角之和 = 540° − 180° = 360°"]
    g = {"corner_triangles": 3, "outer_angles": ["∠A", "∠B", "∠C", "∠D", "∠E", "∠F"],
         "pairs": ["A,B", "C,D", "E,F"]}
    return _res(k, s, stem, "number", "360", g, steps, diagram=_svg(body))


def _g_m02(rng, k, s):
    phi = rng.randint(10, 38)
    g_ = rng.randint(15, 45)
    eps = phi + g_
    mid = (phi + eps) / 2
    r = math.tan(math.radians(mid))
    W = min(400.0, 280.0 / r)
    H = W * r
    x0 = 300 - W / 2
    y1 = 215 + H / 2
    A = (x0, y1)
    B = (x0 + W, y1)
    C = (x0 + W, y1 - H)
    D = (x0, y1 - H)
    F = (x0 + W, y1 - W * math.tan(math.radians(phi)))
    E = (x0 + H / math.tan(math.radians(eps)), y1 - H)
    body = _poly([A, B, C, D], "#f4f8ff", "#222", 4) + _line(A, E, 4, "#c33") + _line(A, F, 4, "#1a5fb4")
    body += _txt((A[0] - 28, A[1] + 32), "A") + _txt((B[0] + 28, B[1] + 32), "B")
    body += _txt((C[0] + 28, C[1] - 28), "C") + _txt((D[0] - 28, D[1] - 28), "D")
    body += _txt((E[0], E[1] - 32), "E") + _txt((F[0] + 30, F[1]), "F")
    stem = (f"長方形 ABCD 中,A 在左下角,B 在右下角,AB 為水平邊(如圖)。從 A 作兩條射線,分別交 DC 於 E、交 BC 於 F,"
            f"∠EAF = {g_}°。求 ∠BAE + ∠DAF 的度數。")
    ans = 90 + g_
    steps = ["∠DAE + ∠EAF + ∠FAB = 90°,故 ∠DAE + ∠FAB = 90° − " + f"{g_}° = {90 - g_}°",
             "∠BAE = 90° − ∠DAE 的關係不成立,改用:∠BAE = ∠BAF + ∠EAF,∠DAF = ∠DAE + ∠EAF",
             f"∠BAE + ∠DAF = (∠BAF + ∠DAE) + 2∠EAF 不適用於此圖;射線 AE 在上、AF 在下,∠BAE = ∠BAF + {g_}°,∠DAF = 90° − ∠BAF",
             f"相加得 ∠BAE + ∠DAF = {g_}° + 90° = {ans}°"]
    g = {"rectangle": "ABCD", "A": "左下", "E_on": "DC", "F_on": "BC", "angle_EAF": g_}
    return _res(k, s, stem, "number", str(ans), g, steps, diagram=_svg(body))


def _g_c01(rng, k, s):
    n = rng.choice([4, 5, 6, 8, 9, 10, 12])
    e = _fmt(Fraction(360, n))
    items = [
        (True, f"正 {n} 邊形的每一個外角都相等。", "正多邊形各內角相等、各邊相等,所以每個頂點的外角(180° 減內角)都相等。"),
        (False, f"任意凸 {n} 邊形的每一個外角都相等。", "一般凸多邊形各內角不一定相等,例如長方形以外的四邊形,所以外角不一定相等。"),
        (True, f"正 {n} 邊形的每一個外角都是 {e}°。", f"外角和 360°,正 {n} 邊形外角都相等,每個 = 360° ÷ {n} = {e}°。"),
        (False, f"任意凸 {n} 邊形的每一個外角都是 {e}°。", f"只有外角和是 360°;一般凸 {n} 邊形的外角不一定相等,不能都是 360° ÷ {n}。"),
        (True, f"任意凸 {n} 邊形(每個頂點取一個外角)的外角和為 360°。", "凸多邊形的外角和恆為 360°,與邊數及是否正多邊形無關。"),
        (False, f"正 {n} 邊形的外角和與一般凸 {n} 邊形的外角和不相等。", "兩者外角和都是 360°,所以相等。"),
        (False, f"每個外角都相等的凸 {n} 邊形一定是正 {n} 邊形。", f"外角都相等表示內角都相等,但邊長不一定相等(例如長方形),所以不一定是正多邊形(n ≥ 4)。"),
    ]
    ok, text, why = rng.choice(items)
    stem = f"判斷下列敘述是否正確:{text}"
    choices = [{"label": "A", "text": "正確"}, {"label": "B", "text": "錯誤"}]
    steps = [why, "所以答案是「正確」" if ok else "所以答案是「錯誤」"]
    g = {"proposition": text, "n": n}
    return _res(k, s, stem, "yes_no", "A" if ok else "B", g, steps, choices=choices)


def _g_k02(rng, k, s):
    while True:
        x = rng.randint(4, 30)
        p, q, r = rng.randint(1, 5), rng.randint(1, 5), rng.randint(1, 5)
        A, B, C = p * x, q * x, r * x
        th = 180 - A - B
        d = (p + q - r) * x
        if A < 90 and B < 90 and 40 <= th <= 110 and 30 <= d <= 110 and 25 <= C < 120:
            break
    phA, phB = 180 - A, B
    sin = lambda v: math.sin(math.radians(v))
    ds = lambda a, l: (l * math.cos(math.radians(a)), l * math.sin(math.radians(a)))
    O = (0.0, 0.0)
    Am = ds(phA, sin(B))
    Bm = ds(phB, sin(A))
    Cm = ds(phB + 180, sin(d))
    Dm = ds(phA + 180, sin(C))
    f = _fit([O, Am, Bm, Cm, Dm], 110, 100)
    Op, Ap, Bp, Cp, Dp = f(O), f(Am), f(Bm), f(Cm), f(Dm)
    body = _poly([Ap, Op, Bp], "#f4f8ff", "#222", 3) + _poly([Cp, Op, Dp], "#fff3d6", "#222", 3)
    body += _line(Ap, Dp, 4) + _line(Bp, Cp, 4)
    body += _txt(_vlabel(Ap, Op, Bp), "A") + _txt(_vlabel(Bp, Op, Ap), "B")
    body += _txt(_vlabel(Cp, Op, Dp), "C") + _txt(_vlabel(Dp, Op, Cp), "D")
    bis = math.radians((phA - 180 + phB) / 2)
    body += _txt((Op[0] + 32 * math.cos(bis), Op[1] - 32 * math.sin(bis)), "O")
    ea, eb, ec = _lin(p), _lin(q), _lin(r)
    stem = (f"直線 AD 與直線 BC 相交於 O 點(如圖),△OAB 中 ∠A = ({ea})°,∠B = ({eb})°;"
            f"△OCD 中 ∠C = ({ec})°,∠D = {d}°。求 x。")
    steps = ["∠AOB 與 ∠COD 是對頂角,相等", f"∠AOB = 180° − ({ea}) − ({eb}),∠COD = 180° − ({ec}) − {d}",
             f"180 − {p + q}x = 180 − {r}x − {d}", f"{d} = {p + q - r}x,x = {x}"]
    g = {"collinear": ["A,O,D", "B,O,C"], "angle_A": f"({ea})°", "angle_B": f"({eb})°",
         "angle_C": f"({ec})°", "angle_D": f"{d}°"}
    return _res(k, s, stem, "number", str(x), g, steps, diagram=_svg(body))


_KINDS = {
    "31_b01a": _g_b01a, "31_b01b": _g_b01b, "31_b02": _g_b02, "31_b03a": _g_b03a, "31_b03b": _g_b03b,
    "31_b04": _g_b04, "31_b05": _g_b05, "31_b06": _g_b06, "31_b07": _g_b07, "31_b08": _g_b08,
    "31_m01": _g_m01, "31_m02": _g_m02, "ch3_c01": _g_c01, "ch3_k02": _g_k02,
}


def generate(kind, seed):
    fn = _KINDS.get(kind)
    if fn is None:
        raise ValueError(f"unknown kind: {kind}")
    rng = random.Random(f"{kind}|{seed}")
    return fn(rng, kind, seed)