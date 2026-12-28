import random
import math
from fractions import Fraction as F
from decimal import Decimal

TRIPLES = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (9, 40, 41), (12, 35, 37)]
KINDS = ["34_b01", "34_b02", "34_b03", "34_b04", "34_b05", "34_b06", "34_m01a", "34_m01b",
         "34_m02", "ch3_c06", "ch3_c07", "ch3_u02", "ch3_u05", "ch3_k03", "ch3_e01"]


# ---------------------------------------------------------------- helpers
def fmt(x):
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def show(x):
    x = F(x)
    if x.denominator == 1:
        return str(x.numerator)
    t = x.denominator
    for f in (2, 5):
        while t % f == 0:
            t //= f
    if t == 1:
        return format(Decimal(x.numerator) / Decimal(x.denominator), "f")
    return fmt(x)


def sq_split(n):
    k, r, d = 1, n, 2
    while d * d <= r:
        while r % (d * d) == 0:
            r //= d * d
            k *= d
        d += 1
    return k, r


def is_sq(n):
    r = math.isqrt(n)
    return r * r == n


def project(P, W=640, H=520, M=90):
    xs = [float(v[0]) for v in P.values()]
    ys = [float(v[1]) for v in P.values()]
    mnx, mxx, mny, mxy = min(xs), max(xs), min(ys), max(ys)
    w = max(mxx - mnx, 1e-9)
    h = max(mxy - mny, 1e-9)
    s = min((W - 2 * M) / w, (H - 2 * M) / h)
    ox = M + (W - 2 * M - w * s) / 2
    oy = M + (H - 2 * M - h * s) / 2
    T = {k: (ox + (float(v[0]) - mnx) * s, H - (oy + (float(v[1]) - mny) * s)) for k, v in P.items()}
    return T, s


def min_sep(P, skip=()):
    T, _ = project(P)
    names = [k for k in P if k not in skip and not k.startswith("_")]
    best = 1e9
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            best = min(best, math.dist(T[a], T[b]))
    return best


def svg(P, polys=(), solid=(), dashed=(), rights=(), ticks=(), skip=(), offs=None, nodots=(),
        W=640, H=520, M=90):
    offs = offs or {}
    T, s = project(P, W, H, M)
    o = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">' % (W, H, W, H),
         '<rect x="0" y="0" width="%d" height="%d" fill="#ffffff"/>' % (W, H)]
    for poly in polys:
        pts = " ".join("%.1f,%.1f" % T[k] for k in poly)
        o.append('<polygon points="%s" fill="#eef4ff" stroke="#1f2937" stroke-width="3" stroke-linejoin="round"/>' % pts)
    for a, b in solid:
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#1f2937" stroke-width="3"/>' % (T[a] + T[b]))
    for a, b in dashed:
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#2563eb" stroke-width="3" '
                 'stroke-dasharray="10 8"/>' % (T[a] + T[b]))
    for a, b in ticks:
        mx = (T[a][0] + T[b][0]) / 2
        my = (T[a][1] + T[b][1]) / 2
        dx = T[b][0] - T[a][0]
        dy = T[b][1] - T[a][1]
        n = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / n * 9, dx / n * 9
        o.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#dc2626" stroke-width="3"/>'
                 % (mx - nx, my - ny, mx + nx, my + ny))
    for v, a, b in rights:
        def u(k, v=v):
            dx = T[k][0] - T[v][0]
            dy = T[k][1] - T[v][1]
            n = math.hypot(dx, dy) or 1.0
            return dx / n, dy / n
        u1, u2 = u(a), u(b)
        z = 18
        vx, vy = T[v]
        pts = [(vx + z * u1[0], vy + z * u1[1]),
               (vx + z * (u1[0] + u2[0]), vy + z * (u1[1] + u2[1])),
               (vx + z * u2[0], vy + z * u2[1])]
        o.append('<polyline points="%s" fill="none" stroke="#1f2937" stroke-width="2.5"/>'
                 % " ".join("%.1f,%.1f" % p for p in pts))
    names = [k for k in P if k not in skip and not k.startswith("_")]
    cx = sum(T[k][0] for k in names) / len(names)
    cy = sum(T[k][1] for k in names) / len(names)
    for k in names:
        if k not in nodots:
            o.append('<circle cx="%.1f" cy="%.1f" r="4" fill="#1f2937"/>' % T[k])
        if k in offs:
            dx, dy = offs[k]
        else:
            vx, vy = T[k][0] - cx, T[k][1] - cy
            n = math.hypot(vx, vy)
            if n < 8:
                dx, dy = 0, -32
            else:
                dx, dy = vx / n * 32, vy / n * 32
        o.append('<text x="%.1f" y="%.1f" font-size="28" text-anchor="middle" font-family="sans-serif" '
                 'fill="#111111">%s</text>' % (T[k][0] + dx, T[k][1] + dy + 10, k))
    o.append("</svg>")
    return "".join(o)


def pack(kind, seed, stem, mode, ans, givens, steps, choices=None, diagram=None):
    return {"kind": kind, "seed": seed, "stem": stem, "answer_mode": mode, "answer": ans,
            "givens": givens, "reference_steps": steps, "fields": None, "choices": choices,
            "diagram": diagram, "table_data": None}


def mk_choices(texts):
    return [{"label": "ABCD"[i], "text": t} for i, t in enumerate(texts)]


YESNO = [{"label": "A", "text": "正確"}, {"label": "B", "text": "錯誤"}]


# ---------------------------------------------------------------- 34_b01
def k_b01(rng, kind, seed):
    while True:
        p, q, r = rng.choice(TRIPLES)
        k = rng.choice([1, 2, 3, 4])
        if rng.random() < 0.5:
            p, q = q, p
        if 0.4 <= p / q <= 2.5:
            break
    a, h, s = p * k, q * k, r * k
    per = 2 * s + 2 * a
    P = {"A": (0, h), "B": (-a, 0), "C": (a, 0), "M": (0, 0), "L": (0, 1.3 * h)}
    d = svg(P, polys=[["A", "B", "C"]], dashed=[("M", "L")], rights=[("M", "C", "L")],
            offs={"A": (38, -4)}, nodots=("L",))
    stem = ("如圖，直線 L 為線段 BC 的中垂線，M 為 BC 的中點，點 A 在直線 L 上。"
            "已知 BC＝%d 公分，△ABC 的周長為 %d 公分，求△ABC 的面積（平方公分）。" % (2 * a, per))
    steps = ["A 在 BC 的中垂線上，所以 AB＝AC。",
             "AB＝AC＝(%d−%d)÷2＝%d。" % (per, 2 * a, s),
             "M 為 BC 中點，BM＝%d，AM⊥BC，AM＝√(%d²−%d²)＝%d。" % (a, s, a, h),
             "面積＝½×%d×%d＝%d。" % (2 * a, h, a * h)]
    giv = {"BC": 2 * a, "perimeter": per, "L": "BC 的中垂線", "M": "BC 的中點", "A": "在直線 L 上"}
    return pack(kind, seed, stem, "number", fmt(a * h), giv, steps, diagram=d)


# ---------------------------------------------------------------- 34_b02
def k_b02(rng, kind, seed):
    while True:
        p, q, r = rng.choice(TRIPLES)
        k = rng.choice([1, 2, 3, 4])
        a, b, c = p * k, q * k, r * k
        x = F(b * b - a * a, 2 * b)
        if F(1, 5) <= x / b <= F(4, 5):
            break
    P = {"C": (0, 0), "A": (b, 0), "B": (0, a), "M": (b / 2, a / 2), "D": (float(x), 0)}
    d = svg(P, polys=[["A", "B", "C"]], dashed=[("M", "D")],
            rights=[("C", "A", "B"), ("M", "A", "D")])
    stem = ("如圖，△ABC 中，∠C＝90°，AB＝%d，BC＝%d。M 為 AB 的中點，AB 的中垂線與 AC 交於 D 點。"
            "求 CD 的長。" % (c, a))
    steps = ["AC＝√(%d²−%d²)＝%d。" % (c, a, b),
             "D 在 AB 的中垂線上，所以 DA＝DB。",
             "設 CD＝x，則 DA＝DB＝%d−x。" % b,
             "直角△BCD：x²+%d²＝(%d−x)²，解得 x＝%s。" % (a, b, fmt(x))]
    giv = {"angle_C": 90, "AB": c, "BC": a, "M": "AB 的中點", "D": "AB 的中垂線與 AC 的交點",
           "diagram_AC_actual": b}
    return pack(kind, seed, stem, "number", fmt(x), giv, steps, diagram=d)


# ---------------------------------------------------------------- 34_b03
def k_b03(rng, kind, seed):
    chosen = None
    for _ in range(400):
        m = rng.randint(4, 30)
        legs = [p for p in range(1, 5 * m) if 5 * p >= 2 * m and is_sq(m * m + p * p)]
        if not legs:
            continue
        p = rng.choice(legs)
        s = math.isqrt(m * m + p * p)
        if rng.random() < 0.5:
            bigger = [q for q in legs if q > p]
            if not bigger:
                continue
            d = rng.choice(bigger) - p
        else:
            d = rng.randint(2, 12)
        Ap = p + d
        Pt = {"B": (-m, 0), "C": (m, 0), "A": (0, Ap), "D": (0, p), "M": (0, 0)}
        T, sc = project(Pt)
        if sc * m * d / Ap >= 60 and min_sep(Pt) >= 60:
            chosen = (m, p, s, d, Pt)
            break
    if chosen is None:
        m, p, s, d = 12, 5, 13, 11
        chosen = (m, p, s, d, {"B": (-m, 0), "C": (m, 0), "A": (0, p + d), "D": (0, p), "M": (0, 0)})
    m, p, s, d, Pt = chosen
    ab2 = (p + d) ** 2 + m * m
    k, r = sq_split(ab2)
    if r == 1:
        ans = str(2 * m + 2 * k)
        abs_ = str(k)
    else:
        ans = "%d+%d√%d" % (2 * m, 2 * k, r)
        abs_ = "%s√%d" % (k if k > 1 else "", r)
    dg = svg(Pt, solid=[("A", "B"), ("A", "C"), ("B", "C"), ("D", "B"), ("D", "C")],
             dashed=[("A", "M")], rights=[("M", "C", "A")], offs={"D": (30, -4)})
    stem = ("如圖，A、D 兩點都在線段 BC 的中垂線上，M 為 BC 的中點，且 D 在 A、M 之間。"
            "已知 BM＝%d，BD＝%d，AD＝%d，求△ABC 的周長（若含根號，請化為最簡根式）。" % (m, s, d))
    steps = ["A、D 都在 BC 的中垂線上，所以 AB＝AC，DB＝DC，且 AM⊥BC。",
             "DM＝√(%d²−%d²)＝%d，AM＝DM+AD＝%d。" % (s, m, p, p + d),
             "AB＝AC＝√(%d²+%d²)＝√%d＝%s。" % (p + d, m, ab2, abs_),
             "周長＝BC+2AB＝%d+2×%s＝%s。" % (2 * m, abs_, ans)]
    giv = {"BM": m, "BD": s, "AD": d, "M": "BC 的中點", "AM_perp_BC": True, "order_on_line": "A、D、M"}
    return pack(kind, seed, stem, "number", ans, giv, steps, diagram=dg)


# ---------------------------------------------------------------- 34_b04
CS = [(F(3, 5), F(4, 5)), (F(4, 5), F(3, 5)), (F(5, 13), F(12, 13)), (F(12, 13), F(5, 13)),
      (F(8, 17), F(15, 17)), (F(15, 17), F(8, 17)), (F(7, 25), F(24, 25)), (F(24, 25), F(7, 25))]


def k_b04(rng, kind, seed):
    cands = []
    for c, sn in CS:
        for p in range(4, 25):
            for q in range(4, 25):
                if p == q:
                    continue
                h = F(p * q) * sn / (p + q)
                if h.denominator not in (1, 2):
                    continue
                Dx = (q * p + p * q * c) / (p + q)
                Dy = (p * q * sn) / (p + q)
                if not (0 < Dx < p):
                    continue
                t = Dx * c + Dy * sn
                if not (0 < t < q):
                    continue
                cands.append((c, sn, p, q, h, Dx, Dy, t))
    rng.shuffle(cands)
    chosen = cands[0]
    for cd in cands:
        c, sn, p, q, h, Dx, Dy, t = cd
        Pt = {"A": (0, 0), "B": (p, 0), "C": (float(q * c), float(q * sn)), "D": (float(Dx), float(Dy)),
              "E": (float(Dx), 0), "F": (float(t * c), float(t * sn))}
        if min_sep(Pt) >= 60:
            chosen = cd
            break
    c, sn, p, q, h, Dx, Dy, t = chosen
    Pt = {"A": (0, 0), "B": (p, 0), "C": (float(q * c), float(q * sn)), "D": (float(Dx), float(Dy)),
          "E": (float(Dx), 0), "F": (float(t * c), float(t * sn))}
    dg = svg(Pt, polys=[["A", "B", "C"]], solid=[("A", "D"), ("D", "E"), ("D", "F")],
             rights=[("E", "A", "D"), ("F", "A", "D")])
    area = F(p + q) * h / 2
    stem = ("如圖，△ABC 中，AD 平分∠BAC，D 在 BC 上，DE⊥AB 於 E，DF⊥AC 於 F。"
            "已知 AB＝%d，AC＝%d，DE＝%s，求△ABC 的面積。" % (p, q, show(h)))
    steps = ["D 在∠BAC 的角平分線上，所以 DF＝DE＝%s。" % show(h),
             "△ABC 面積＝△ABD 面積＋△ACD 面積。",
             "＝½×%d×%s＋½×%d×%s＝%s。" % (p, show(h), q, show(h), fmt(area))]
    giv = {"AB": p, "AC": q, "DE": show(h), "AD": "∠BAC 的角平分線", "DE_perp_AB": True, "DF_perp_AC": True}
    return pack(kind, seed, stem, "number", fmt(area), giv, steps, diagram=dg)


# ---------------------------------------------------------------- 34_b05
def _foot(Pp, X, Y):
    dx, dy = Y[0] - X[0], Y[1] - X[1]
    t = ((Pp[0] - X[0]) * dx + (Pp[1] - X[1]) * dy) / (dx * dx + dy * dy)
    return (X[0] + t * dx, X[1] + t * dy)


def _b05_pts(A, B, C):
    r = math.radians
    a, b, c = math.sin(r(A)), math.sin(r(B)), math.sin(r(C))
    Bp, Cp = (0.0, 0.0), (a, 0.0)
    Ap = (c * math.cos(r(B)), c * math.sin(r(B)))
    s = a + b + c
    I = ((a * Ap[0] + b * Bp[0] + c * Cp[0]) / s, (a * Ap[1] + b * Bp[1] + c * Cp[1]) / s)
    return {"A": Ap, "B": Bp, "C": Cp, "P": I, "D": _foot(I, Bp, Cp), "E": _foot(I, Cp, Ap),
            "F": _foot(I, Ap, Bp)}


def k_b05(rng, kind, seed):
    best = None
    for _ in range(300):
        A = rng.choice(range(40, 101, 2))
        B = rng.randint(35, 110)
        C = 180 - A - B
        if C < 35 or abs(B - C) < 12:
            continue
        Pt = _b05_pts(A, B, C)
        if min_sep(Pt) >= 52:
            best = (A, B, C, Pt)
            break
    if best is None:
        best = (60, 50, 70, _b05_pts(60, 50, 70))
    A, B, C, Pt = best
    dg = svg(Pt, polys=[["A", "B", "C"]],
             solid=[("P", "B"), ("P", "C"), ("P", "D"), ("P", "E"), ("P", "F")],
             rights=[("D", "C", "P"), ("E", "A", "P"), ("F", "B", "P")], offs={"P": (0, -30)})
    ans = 90 + A // 2
    stem = ("如圖，P 為△ABC 內部一點，PD⊥BC 於 D，PE⊥CA 於 E，PF⊥AB 於 F，且 PD＝PE＝PF。"
            "已知∠A＝%d°，求∠BPC 的度數。" % A)
    steps = ["P 到三邊的距離相等且在三角形內部，所以 P 是內心，BP、CP 分別平分∠B、∠C。",
             "∠PBC+∠PCB＝½(∠B+∠C)＝½(180°−%d°)＝%d°。" % (A, (180 - A) // 2),
             "∠BPC＝180°−%d°＝%d°。" % ((180 - A) // 2, ans)]
    giv = {"angle_A": A, "PD_PE_PF_equal": True, "feet": "D 在 BC、E 在 CA、F 在 AB",
           "diagram_actual_angle_B": B, "diagram_actual_angle_C": C}
    return pack(kind, seed, stem, "number", str(ans), giv, steps, diagram=dg)


# ---------------------------------------------------------------- 34_b06
def k_b06(rng, kind, seed):
    A = 25
    for _ in range(200):
        A = rng.randint(12, 38)
        ra = math.radians(A)
        Pt = {"C": (0, 0), "A": (1, 0), "B": (0, math.tan(ra)), "D": (1 - 1 / (2 * math.cos(ra) ** 2), 0)}
        if min_sep(Pt) >= 60:
            break
    ra = math.radians(A)
    Pt = {"C": (0, 0), "A": (1, 0), "B": (0, math.tan(ra)), "D": (1 - 1 / (2 * math.cos(ra) ** 2), 0)}
    dg = svg(Pt, polys=[["A", "B", "C"]], solid=[("B", "D")], rights=[("C", "A", "B")],
             ticks=[("D", "A"), ("D", "B")])
    th = 90 - 2 * A
    stem = ("如圖，△ABC 中，∠C＝90°，D 在 AC 上，且 DA＝DB。若∠CBD＝%d°，求∠A 的度數。" % th)
    steps = ["DA＝DB，所以∠DBA＝∠A。",
             "直角△BCD 中，∠BDC＝90°−%d°＝%d°。" % (th, 90 - th),
             "∠BDC 是△ABD 的外角，∠BDC＝∠A+∠DBA＝2∠A。",
             "∠A＝%d°÷2＝%d°。" % (90 - th, A)]
    giv = {"angle_C": 90, "DA_eq_DB": True, "D": "在 AC 上", "angle_CBD": th}
    return pack(kind, seed, stem, "number", str(A), giv, steps, diagram=dg)


# ---------------------------------------------------------------- 34_m01a / m01b
def _iso(rng):
    for _ in range(300):
        p, q, r = rng.choice(TRIPLES)
        k = rng.choice([1, 2, 3, 4])
        if rng.random() < 0.5:
            p, q = q, p
        a, h, s = p * k, q * k, r * k
        Pt = {"A": (0, h), "B": (-a, 0), "C": (a, 0),
              "D": (a * s / (s + 2 * a), 2 * a * h / (s + 2 * a))}
        if 0.4 <= p / q <= 2.5 and min_sep(Pt) >= 60:
            return a, h, s, Pt
    a, h, s = 3, 4, 5
    return a, h, s, {"A": (0, h), "B": (-a, 0), "C": (a, 0),
                     "D": (a * s / (s + 2 * a), 2 * a * h / (s + 2 * a))}


def _iso_svg(Pt):
    return svg(Pt, polys=[["A", "B", "C"]], solid=[("B", "D")], ticks=[("A", "B"), ("A", "C")])


def k_m01a(rng, kind, seed):
    a, h, s, Pt = _iso(rng)
    stem = ("如圖，△ABC 中，AB＝AC＝%d，BC＝%d，BD 平分∠ABC 且交 AC 於 D。求△ABC 的面積。" % (s, 2 * a))
    steps = ["作 A 到 BC 的高 AM，因 AB＝AC，M 為 BC 中點，BM＝%d。" % a,
             "AM＝√(%d²−%d²)＝%d。" % (s, a, h),
             "面積＝½×%d×%d＝%d。（角平分線 BD 不影響底與高）" % (2 * a, h, a * h)]
    giv = {"AB": s, "AC": s, "BC": 2 * a, "BD": "∠ABC 的角平分線", "D": "在 AC 上"}
    return pack(kind, seed, stem, "number", fmt(a * h), giv, steps, diagram=_iso_svg(Pt))


def k_m01b(rng, kind, seed):
    a, h, s, Pt = _iso(rng)
    mode = 0  # source asks ratio of the two adjacent subtriangle areas
    if mode == 0:
        ans = F(s, 2 * a)
        q = "△ABD 的面積 ÷ △CBD 的面積 的值（以最簡分數表示）"
        steps = ["D 在∠ABC 的角平分線上，D 到 AB、BC 的距離相等，設為 r。",
                 "△ABD 面積＝½×AB×r，△CBD 面積＝½×BC×r。",
                 "面積比＝AB：BC＝%d：%d，所以比值為 %s。" % (s, 2 * a, fmt(ans))]
    else:
        ans = F(2 * a, s + 2 * a)
        q = "△CBD 的面積 ÷ △ABC 的面積 的值（以最簡分數表示）"
        steps = ["D 在角平分線上，AD：DC＝AB：BC＝%d：%d。" % (s, 2 * a),
                 "△CBD 與△ABC 同高（B 到 AC），面積比＝DC：AC。",
                 "DC：AC＝%d：%d，所以比值為 %s。" % (2 * a, s + 2 * a, fmt(ans))]
    stem = ("如圖，△ABC 中，AB＝AC＝%d，BC＝%d，BD 平分∠ABC 且交 AC 於 D。求%s。" % (s, 2 * a, q))
    giv = {"AB": s, "AC": s, "BC": 2 * a, "BD": "∠ABC 的角平分線", "D": "在 AC 上"}
    return pack(kind, seed, stem, "number", fmt(ans), giv, steps, diagram=_iso_svg(Pt))


# ---------------------------------------------------------------- 34_m02
def _m02_pts(be):
    r = math.radians(be)
    Ax = 2 * math.cos(r) ** 2
    Ay = 2 * math.cos(r) * math.sin(r)
    return {"B": (0, 0), "D": (1, 0), "C": (2 * Ax - 1, 0), "A": (Ax, Ay)}


def k_m02(rng, kind, seed):
    be = 25
    for _ in range(100):
        be = rng.randint(16, 40)
        if min_sep(_m02_pts(be)) >= 60:
            break
    Pt = _m02_pts(be)
    dg = svg(Pt, solid=[("A", "B"), ("A", "C"), ("B", "C"), ("A", "D")],
             ticks=[("D", "B"), ("D", "A"), ("A", "C")])
    which = rng.choice(["DAC", "C", "BAC"])
    if which == "DAC":
        name, ans = "∠DAC", 180 - 4 * be
    elif which == "C":
        name, ans = "∠C", 2 * be
    else:
        name, ans = "∠BAC", 180 - 3 * be
    stem = ("如圖，B、D、C 在同一直線上，D 在 B、C 之間，且 DB＝DA＝AC。已知∠B＝%d°，求%s 的度數。"
            % (be, name))
    steps = ["DB＝DA，所以∠DAB＝∠B＝%d°，∠ADB＝180°−2×%d°＝%d°。" % (be, be, 180 - 2 * be),
             "∠ADC＝180°−∠ADB＝%d°。" % (2 * be),
             "AD＝AC，所以∠C＝∠ADC＝%d°，∠DAC＝180°−2×%d°＝%d°。" % (2 * be, 2 * be, 180 - 4 * be),
             "∠BAC＝∠BAD+∠DAC＝%d°+%d°＝%d°。因此%s＝%d°。" % (be, 180 - 4 * be, 180 - 3 * be, name, ans)]
    giv = {"B_D_C": "共線，D 在 B、C 之間", "DB=DA=AC": True, "angle_B": be}
    return pack(kind, seed, stem, "number", str(ans), giv, steps, diagram=dg)


# ---------------------------------------------------------------- ch3_c06
def k_c06(rng, kind, seed):
    v, a, b, p = rng.choice([("O", "A", "B", "P"), ("V", "X", "Y", "Q"), ("O", "M", "N", "K"), ("B", "A", "C", "P")])
    ang = "∠%s%s%s" % (a, v, b)
    d = rng.randint(2, 9)
    d2 = d + rng.randint(1, 4)
    t = rng.randint(0, 4)
    if t == 0:
        txt = "點 %s 在%s 的內部，且 %s 到直線 %s%s、%s%s 的距離都是 %d 公分，則 %s 在%s 的角平分線上。" % (
            p, ang, p, v, a, v, b, d, p, ang)
        ok, why = True, "角內部到兩邊等距的點在角平分線上，敘述正確。"
    elif t == 1:
        txt = "點 %s 在%s 的角平分線上，若 %s 到 %s%s 的距離為 %d 公分，則 %s 到 %s%s 的距離也是 %d 公分。" % (
            p, ang, p, v, a, d, p, v, b, d)
        ok, why = True, "角平分線上的點到角的兩邊等距，敘述正確。"
    elif t == 2:
        txt = "%s 內部有一點 %s，若 %s 到兩邊的距離相等，則射線 %s%s 平分%s。" % (ang, p, p, v, p, ang)
        ok, why = True, "角內部到兩邊等距的點在角平分線上，所以 %s%s 平分該角，敘述正確。" % (v, p)
    elif t == 3:
        txt = "點 %s 在%s 的內部，%s 到 %s%s 的距離為 %d 公分，到 %s%s 的距離為 %d 公分，則 %s 在%s 的角平分線上。" % (
            p, ang, p, v, a, d, v, b, d2, p, ang)
        ok, why = False, "角平分線上的點到兩邊等距，但 %d≠%d，所以 %s 不在角平分線上，敘述錯誤。" % (d, d2, p)
    else:
        txt = "點 %s 在%s 的外部，且 %s 到直線 %s%s、%s%s 的距離都是 %d 公分，則 %s 一定在%s 的角平分線（射線）上。" % (
            p, ang, p, v, a, v, b, d, p, ang)
        ok, why = False, "角平分線射線在角的內部，外部的點不可能在其上（外部等距點在外角平分線上），敘述錯誤。"
    stem = "判斷下列敘述是否正確：" + txt
    giv = {"statement": txt, "distances": [d, d2] if t == 3 else [d]}
    return pack(kind, seed, stem, "yes_no", "A" if ok else "B", giv, [why], choices=[dict(x) for x in YESNO])


# ---------------------------------------------------------------- ch3_c07
def k_c07(rng, kind, seed):
    p, q, r = rng.choice(TRIPLES)
    k = rng.choice([1, 2, 3, 4])
    if rng.random() < 0.5:
        p, q = q, p
    a, h, s = p * k, q * k, r * k
    base = "△ABC 中，AB＝AC＝%d，BC＝%d，AD 平分∠BAC 且交 BC 於 D" % (s, 2 * a)
    base_e = "△ABC 中，AB＝AC＝%d，BC＝%d，BE 平分∠ABC 且交 AC 於 E" % (s, 2 * a)
    t = rng.randint(0, 6)
    if t == 0:
        txt, ok, why = base + "，則 D 為 BC 的中點，且 AD⊥BC。", True, "等腰三角形頂角平分線也是底邊的中線與高，敘述正確。"
    elif t == 1:
        txt, ok, why = base + "，則 BD＝%d，AD＝%d。" % (a, h), True, "BD＝½BC＝%d，AD＝√(%d²−%d²)＝%d，敘述正確。" % (a, s, a, h)
    elif t == 2:
        txt, ok, why = base + "，則 AD 同時是△ABC 的中線與高。", True, "頂角平分線與底邊上的中線、高重合，敘述正確。"
    elif t == 3:
        w = a + rng.randint(1, 3)
        txt, ok, why = base + "，則 BD＝%d。" % w, False, "D 為 BC 中點，BD＝%d，不是 %d，敘述錯誤。" % (a, w)
    elif t == 4:
        w = h + rng.randint(1, 3)
        txt, ok, why = base + "，則 AD＝%d。" % w, False, "AD＝√(%d²−%d²)＝%d，不是 %d，敘述錯誤。" % (s, a, h, w)
    elif t == 5:
        txt, ok, why = base_e + "，則 E 為 AC 的中點。", False, "AE：EC＝AB：BC＝%d：%d，不相等，E 不是中點，敘述錯誤。" % (s, 2 * a)
    else:
        txt, ok, why = base_e + "，則 BE⊥AC。", False, "只有頂角平分線有此性質；底角平分線 BE 一般不垂直 AC（此三角形不是正三角形），敘述錯誤。"
    stem = "判斷下列敘述是否正確：" + txt
    giv = {"statement": txt, "AB": s, "AC": s, "BC": 2 * a}
    return pack(kind, seed, stem, "yes_no", "A" if ok else "B", giv, [why], choices=[dict(x) for x in YESNO])


# ---------------------------------------------------------------- ch3_u02
def k_u02(rng, kind, seed):
    while True:
        m = rng.randint(2, 6)
        n = rng.randint(2, 7)
        if n != m and 0.6 <= n / m <= 2.5:
            break
    T_ = [("以 C 為圓心、CA 為半徑畫圓，此圓會通過 B 點。", "C 在 AB 中垂線上，CA＝CB。"),
          ("以 D 為圓心、DA 為半徑畫圓，此圓會通過 B 點。", "D 為 AB 中點，DA＝DB。"),
          ("線段 AB 是以 D 為圓心、DA 為半徑之圓的一條直徑。", "DA＝DB 且 D 在 AB 上。"),
          ("以 C 為圓心、CB 為半徑畫圓，此圓會通過 A 點。", "C 在 AB 中垂線上，CA＝CB。"),
          ("點 C 到 A、B 兩點的距離相等。", "中垂線上的點到線段兩端等距。")]
    F_ = [("以 C 為圓心、CD 為半徑畫圓，此圓會通過 A 點。", "CD＝%d，而 CA＝√(%d²+%d²)≠CD。" % (n, m, n)),
          ("以 A 為圓心、AD 為半徑畫圓，此圓會通過 B 點。", "AD＝%d，而 AB＝%d，AD≠AB。" % (m, 2 * m)),
          ("以 D 為圓心、DC 為半徑畫圓，此圓會通過 A 點。", "DC＝%d，而 DA＝%d，兩者不相等。" % (n, m)),
          ("以 B 為圓心、BD 為半徑畫圓，此圓會通過 C 點。", "BD＝%d，而 BC＝√(%d²+%d²)≠BD。" % (m, m, n))]
    f = rng.choice(F_)
    ts = rng.sample(T_, 3)
    items = [(x[0], True, x[1]) for x in ts] + [(f[0], False, f[1])]
    rng.shuffle(items)
    ans = "ABCD"[[i for i, x in enumerate(items) if not x[1]][0]]
    Pt = {"A": (-m, 0), "B": (m, 0), "C": (0, n), "D": (0, 0)}
    dg = svg(Pt, solid=[("A", "B"), ("A", "C"), ("B", "C")], dashed=[("C", "D")], rights=[("D", "B", "C")])
    stem = ("如圖，D 為線段 AB 的中點，點 C 在 AB 的中垂線上，AB＝%d，CD＝%d。下列敘述何者錯誤？" % (2 * m, n))
    steps = ["C 在 AB 的中垂線上，所以 CA＝CB，且 D 為 AB 中點，DA＝DB＝%d。" % m,
             "錯誤的敘述為：%s理由：%s" % (f[0], f[1])]
    giv = {"AB": 2 * m, "CD": n, "D": "AB 的中點", "C": "在 AB 的中垂線上",
           "choices": {"ABCD"[i]: x[0] for i, x in enumerate(items)}}
    return pack(kind, seed, stem, "single_choice", ans, giv, steps,
                choices=mk_choices([x[0] for x in items]), diagram=dg)


# ---------------------------------------------------------------- ch3_u05
def _inter(p1, d1, p2, d2):
    den = d1[0] * d2[1] - d1[1] * d2[0]
    if den == 0:
        return None
    t = ((p2[0] - p1[0]) * d2[1] - (p2[1] - p1[1]) * d2[0]) / den
    return (p1[0] + t * d1[0], p1[1] + t * d1[1])


def _bis(V, U, W, lu, lw):
    return (V, ((U[0] - V[0]) / lu + (W[0] - V[0]) / lw, (U[1] - V[1]) / lu + (W[1] - V[1]) / lw))


def _pb(X, Y):
    return (((X[0] + Y[0]) / 2, (X[1] + Y[1]) / 2), (-(Y[1] - X[1]), Y[0] - X[0]))


def _d2(P, Q):
    return (P[0] - Q[0]) ** 2 + (P[1] - Q[1]) ** 2


def _dl2(P, X, Y):
    cr = (Y[0] - X[0]) * (P[1] - X[1]) - (Y[1] - X[1]) * (P[0] - X[0])
    return cr * cr / ((Y[0] - X[0]) ** 2 + (Y[1] - X[1]) ** 2)


def k_u05(rng, kind, seed):
    tris = []
    for h in range(6, 41):
        legs = [p for p in range(2, 60) if is_sq(h * h + p * p)]
        for i in range(len(legs)):
            for j in range(i + 1, len(legs)):
                p, q = legs[i], legs[j]
                if h * h > p * q and 0.6 <= (p + q) / h <= 2.2:
                    tris.append((h, p, q))
    rng.shuffle(tris)
    best = None
    best_sep = -1
    for h, p, q in tris[:400]:
        if rng.random() < 0.5:
            p, q = q, p
        A, C, B = (F(-p), F(0)), (F(q), F(0)), (F(0), F(h))
        LAB, LBC, LAC = math.isqrt(h * h + p * p), math.isqrt(h * h + q * q), p + q
        X1 = _inter(*_pb(A, C), *_bis(B, A, C, LAB, LBC))
        X2 = _inter(*_pb(A, B), *_bis(C, A, B, LAC, LBC))
        X3 = _inter(*_pb(B, C), *_bis(A, B, C, LAB, LAC))
        X4 = _inter(*_pb(A, B), *_pb(A, C))
        xs = [X1, X2, X3, X4]
        if any(x is None for x in xs):
            continue
        sat = [(_d2(x, A) == _d2(x, C)) and (_dl2(x, A, B) == _dl2(x, B, C)) for x in xs]
        if sat != [True, False, False, False]:
            continue
        perm = ["P", "Q", "R", "S"]
        rng.shuffle(perm)
        Pt = {"A": (float(A[0]), 0.0), "B": (0.0, float(h)), "C": (float(q), 0.0)}
        for x, nm in zip(xs, perm):
            Pt[nm] = (float(x[0]), float(x[1]))
        sp = min_sep(Pt)
        if sp > best_sep:
            best_sep = sp
            best = (h, p, q, xs, perm, Pt, LAB, LBC, LAC)
        if sp >= 55:
            break
    h, p, q, xs, perm, Pt, LAB, LBC, LAC = best
    dg = svg(Pt, polys=[["A", "B", "C"]])
    ans = "ABCD"[["P", "Q", "R", "S"].index(perm[0])]
    stem = ("如圖，△ABC 的三邊長各不相等，P、Q、R、S 為圖中標示的四個點。"
            "哪一個點到 A、C 兩點的距離相等，且到直線 AB、直線 BC 的距離也相等？")
    steps = ["到 A、C 距離相等 → 點在 AC 的中垂線上。",
             "到直線 AB、BC 距離相等且在∠B 內部的平分線上 → 點在∠B 的內角平分線上。",
             "所求為 AC 的中垂線與∠B 平分線的交點，即點 %s；其餘三點不同時滿足兩條件。" % perm[0]]
    giv = {"A": "(%d, 0)" % -p, "B": "(0, %d)" % h, "C": "(%d, 0)" % q, "AB": LAB, "BC": LBC, "AC": LAC,
           "points": {perm[i]: "(%s, %s)" % (fmt(xs[i][0]), fmt(xs[i][1])) for i in range(4)},
           "choices": {"A": "點 P", "B": "點 Q", "C": "點 R", "D": "點 S"}}
    return pack(kind, seed, stem, "single_choice", ans, giv, steps,
                choices=mk_choices(["點 P", "點 Q", "點 R", "點 S"]), diagram=dg)


# ---------------------------------------------------------------- ch3_k03
def k_k03(rng, kind, seed):
    chosen = None
    for _ in range(300):
        m = rng.randint(2, 6)
        mp = F(rng.randint(2, 12), 2)
        pq = F(rng.randint(2, 12), 2)
        Pt = {"A": (-m, 0), "B": (m, 0), "M": (0, 0), "P": (0, float(mp)), "Q": (0, float(mp + pq))}
        if min_sep(Pt) >= 60:
            chosen = (m, mp, pq, Pt)
            break
    if chosen is None:
        m, mp, pq = 3, F(2), F(3)
        chosen = (m, mp, pq, {"A": (-m, 0), "B": (m, 0), "M": (0, 0), "P": (0, 2.0), "Q": (0, 5.0)})
    m, mp, pq, Pt = chosen
    dg = svg(Pt, polys=[["P", "A", "B"]], solid=[("Q", "A")], dashed=[("P", "Q"), ("M", "P")],
             rights=[("M", "B", "P")], offs={"P": (36, -16)})
    s1 = m * mp
    s2 = m * pq / 2
    mq = mp + pq
    stem = ("如圖，直線 L 為線段 AB 的中垂線，M 為 AB 的中點，P、Q 在直線 L 上，且 M、P、Q 依序排列在 AB 的同一側。"
            "已知 AB＝%d，△PAB 的面積為 %s，△PQA 的面積為 %s，求 MQ 的長。" % (2 * m, show(s1), show(s2)))
    steps = ["△PAB 以 AB 為底，高為 MP：½×%d×MP＝%s，MP＝%s。" % (2 * m, show(s1), fmt(mp)),
             "A 到直線 L 的距離為 AM＝%d；△PQA 以 PQ 為底，高為 %d：½×PQ×%d＝%s，PQ＝%s。" % (m, m, m, show(s2), fmt(pq)),
             "M、P、Q 依序排列，MQ＝MP+PQ＝%s。" % fmt(mq)]
    giv = {"AB": 2 * m, "area_PAB": show(s1), "area_PQA": show(s2), "L": "AB 的中垂線",
           "order": "M、P、Q 依序在同一側"}
    return pack(kind, seed, stem, "number", fmt(mq), giv, steps, diagram=dg)


# ---------------------------------------------------------------- ch3_e01
def _e01_pts(be, ga):
    r = math.radians
    al = 180 - be - ga
    a, b, c = math.sin(r(al)), math.sin(r(be)), math.sin(r(ga))
    A = (c * math.cos(r(be)), c * math.sin(r(be)))
    CD = b / (2 * math.cos(r(ga)))
    BE = a * c / (c + b)
    return {"B": (0.0, 0.0), "C": (a, 0.0), "A": A, "D": (a - CD, 0.0), "E": (BE, 0.0),
            "N": ((A[0] + a) / 2, A[1] / 2)}


def k_e01(rng, kind, seed):
    chosen = None
    for _ in range(400):
        be = rng.randint(30, 100)
        ga = rng.randint(30, 70)
        if (be + ga) % 2:
            continue
        al = 180 - be - ga
        if al < 30 or be + 2 * ga >= 180:
            continue
        if abs(180 - be - 3 * ga) < 20:
            continue
        Pt = _e01_pts(be, ga)
        if min_sep(Pt) >= 58:
            chosen = (be, ga, Pt)
            break
    if chosen is None:
        chosen = (70, 30, _e01_pts(70, 30))
    be, ga, Pt = chosen
    al = 180 - be - ga
    ans = abs(180 - be - 3 * ga) // 2
    dg = svg(Pt, polys=[["A", "B", "C"]], solid=[("A", "D"), ("A", "E")], dashed=[("N", "D")],
             rights=[("N", "C", "D")])
    pool = {al // 2, ga, 180 - be - 2 * ga, ans + 10, ans + 20, abs(ans - 10), ans + 5, be // 2}
    pool = sorted(x for x in pool if x != ans and 0 < x < 180)
    ds = rng.sample(pool, 3)
    vals = [ans] + ds
    rng.shuffle(vals)
    letter = "ABCD"[vals.index(ans)]
    stem = ("如圖，△ABC 中，∠B＝%d°，∠C＝%d°。N 為 AC 的中點，D 在 BC 上且 DN⊥AC；E 在 BC 上且 AE 平分∠BAC。"
            "求∠DAE 的度數。" % (be, ga))
    steps = ["DN 是 AC 的中垂線，所以 DA＝DC，∠DAC＝∠C＝%d°。" % ga,
             "∠BAC＝180°−%d°−%d°＝%d°，∠EAC＝%d°÷2＝%d°。" % (be, ga, al, al, al // 2),
             "∠DAE＝|∠EAC−∠DAC|＝|%d°−%d°|＝%d°。" % (al // 2, ga, ans)]
    giv = {"angle_B": be, "angle_C": ga, "N": "AC 的中點", "DN_perp_AC": True, "D": "在 BC 上",
           "AE": "∠BAC 的角平分線，E 在 BC 上",
           "choices": {"ABCD"[i]: "%d°" % v for i, v in enumerate(vals)}}
    return pack(kind, seed, stem, "single_choice", letter, giv, steps,
                choices=mk_choices(["%d°" % v for v in vals]), diagram=dg)


# ---------------------------------------------------------------- dispatch
_REG = {"34_b01": k_b01, "34_b02": k_b02, "34_b03": k_b03, "34_b04": k_b04, "34_b05": k_b05,
        "34_b06": k_b06, "34_m01a": k_m01a, "34_m01b": k_m01b, "34_m02": k_m02,
        "ch3_c06": k_c06, "ch3_c07": k_c07, "ch3_u02": k_u02, "ch3_u05": k_u05,
        "ch3_k03": k_k03, "ch3_e01": k_e01}


def generate(kind, seed):
    fn = _REG.get(kind)
    if fn is None:
        raise ValueError("unknown kind: %s" % kind)
    rng = random.Random("%s|%s" % (kind, seed))
    return fn(rng, kind, seed)