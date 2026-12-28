import math
import random
from fractions import Fraction

# ---------------------------------------------------------------- helpers
PAIRS = [("ABC", "DEF"), ("PQR", "XYZ"), ("KLM", "UVW"), ("GHI", "JKL")]
ALL5 = ("SSS", "SAS", "ASA", "AAS", "RHS")
CRIT_TXT = {
    "SSS": "SSS（三邊對應相等）",
    "SAS": "SAS（兩邊及其夾角對應相等）",
    "ASA": "ASA（兩角及其夾邊對應相等）",
    "AAS": "AAS（兩角及其中一角的對邊對應相等）",
    "RHS": "RHS（直角三角形的斜邊與一股對應相等）",
}


def fs(x):
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def sqrt_str(n):
    k, m, f = 1, n, 2
    while f * f <= m:
        while m % (f * f) == 0:
            m //= f * f
            k *= f
        f += 1
    if m == 1:
        return str(k)
    return (str(k) if k > 1 else "") + "√" + str(m)


def pack(kind, seed, stem, mode, answer, givens, steps, fields=None, choices=None,
         diagram=None, table_data=None):
    return {"kind": kind, "seed": seed, "stem": stem, "answer_mode": mode,
            "answer": answer, "givens": givens, "reference_steps": steps,
            "fields": fields, "choices": choices, "diagram": diagram,
            "table_data": table_data}


def crit_choices(rng, correct, pool=ALL5, n=4):
    others = [k for k in pool if k != correct]
    rng.shuffle(others)
    opts = [correct] + others[:n - 1]
    rng.shuffle(opts)
    choices = [{"label": "ABCD"[i], "text": CRIT_TXT[k]} for i, k in enumerate(opts)]
    return choices, "ABCD"[opts.index(correct)]


def crit_pack(kind, seed, rng, stem, correct, givens, steps, fig, pool=ALL5):
    choices, ans = crit_choices(rng, correct, pool)
    g = dict(givens)
    g["choices"] = {c["label"]: c["text"] for c in choices}
    return pack(kind, seed, stem, "single_choice", ans, g, steps, choices=choices,
                diagram=fig.svg() if fig is not None else None)


def yn_pack(kind, seed, stem, ok, givens, steps):
    ch = [{"label": "A", "text": "正確"}, {"label": "B", "text": "錯誤"}]
    return pack(kind, seed, stem, "yes_no", "A" if ok else "B", givens, steps, choices=ch)


def _esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _u(dx, dy):
    d = math.hypot(dx, dy)
    if d < 1e-9:
        return (0.0, -1.0)
    return (dx / d, dy / d)


def lerp(p, q, r):
    return (p[0] + (q[0] - p[0]) * r, p[1] + (q[1] - p[1]) * r)


def cen3(pp):
    return (sum(p[0] for p in pp) / float(len(pp)), sum(p[1] for p in pp) / float(len(pp)))


# ---------------------------------------------------------------- SVG figure
class Fig:
    def __init__(self, W=900, H=540):
        self.W, self.H = W, H
        self.el, self.boxes = [], []
        self.s, self.ox, self.oy = 1.0, 0.0, 0.0

    def fit(self, pts, l=110, r=110, t=70, b=90):
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        w = max(x1 - x0, 1e-9)
        h = max(y1 - y0, 1e-9)
        aw, ah = self.W - l - r, self.H - t - b
        s = min(aw / w, ah / h)
        self.s = s
        self.ox = l + (aw - w * s) / 2.0 - x0 * s
        self.oy = t + (ah - h * s) / 2.0 + y1 * s

    def P(self, p):
        return (self.ox + p[0] * self.s, self.oy - p[1] * self.s)

    def ln(self, p, q, w=3, col="#222", dash=False):
        a, b = self.P(p), self.P(q)
        d = ' stroke-dasharray="10,8"' if dash else ""
        self.el.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="%s" stroke-width="%d"%s/>'
                       % (a[0], a[1], b[0], b[1], col, w, d))

    def poly(self, pts, fill="none", col="#222", w=3):
        s = " ".join("%.1f,%.1f" % self.P(p) for p in pts)
        self.el.append('<polygon points="%s" fill="%s" stroke="%s" stroke-width="%d" stroke-linejoin="round"/>'
                       % (s, fill, col, w))

    def dot(self, p, r=6, col="#222"):
        a = self.P(p)
        self.el.append('<circle cx="%.1f" cy="%.1f" r="%d" fill="%s"/>' % (a[0], a[1], r, col))

    def txt(self, cx, cy, t, col="#111"):
        w = sum(28 if ord(c) > 255 else 17 for c in t) + 6
        cand = [(0.0, 0.0)]
        for rr in (16, 32, 48, 64, 80):
            for k in range(8):
                a = k * math.pi / 4 + 0.3
                cand.append((rr * math.cos(a), rr * math.sin(a)))
        chosen = None
        for dx, dy in cand:
            x = min(max(cx + dx, w / 2.0 + 2), self.W - w / 2.0 - 2)
            y = min(max(cy + dy, 20), self.H - 20)
            bx = (x - w / 2.0, y - 17, x + w / 2.0, y + 17)
            if all(bx[2] <= o[0] or bx[0] >= o[2] or bx[3] <= o[1] or bx[1] >= o[3] for o in self.boxes):
                chosen = (x, y, bx)
                break
        if chosen is None:
            x = min(max(cx, w / 2.0 + 2), self.W - w / 2.0 - 2)
            y = min(max(cy, 20), self.H - 20)
            chosen = (x, y, (x - w / 2.0, y - 17, x + w / 2.0, y + 17))
        x, y, bx = chosen
        self.boxes.append(bx)
        self.el.append('<text x="%.1f" y="%.1f" font-size="28" text-anchor="middle" fill="%s">%s</text>'
                       % (x, y + 10, col, _esc(t)))

    def vlab(self, p, name, c):
        a, b = self.P(p), self.P(c)
        d = _u(a[0] - b[0], a[1] - b[1])
        self.txt(a[0] + d[0] * 34, a[1] + d[1] * 34, name)

    def elab(self, p, q, text, t=0.5, ref=None, sign=1, dist=30):
        a, b = self.P(p), self.P(q)
        mx, my = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        d = _u(b[0] - a[0], b[1] - a[1])
        nx, ny = -d[1], d[0]
        if ref is not None:
            r = self.P(ref)
            if (mx - r[0]) * nx + (my - r[1]) * ny < 0:
                nx, ny = -nx, -ny
        else:
            nx, ny = nx * sign, ny * sign
        self.txt(mx + nx * dist, my + ny * dist, text)

    def alab(self, v, a, b, text, r=60):
        V, A, B = self.P(v), self.P(a), self.P(b)
        u1 = _u(A[0] - V[0], A[1] - V[1])
        u2 = _u(B[0] - V[0], B[1] - V[1])
        p1 = (V[0] + u1[0] * r, V[1] + u1[1] * r)
        p2 = (V[0] + u2[0] * r, V[1] + u2[1] * r)
        sw = 1 if (u1[0] * u2[1] - u1[1] * u2[0]) > 0 else 0
        self.el.append('<path d="M %.1f %.1f A %d %d 0 0 %d %.1f %.1f" fill="none" stroke="#c0392b" stroke-width="3"/>'
                       % (p1[0], p1[1], r, r, sw, p2[0], p2[1]))
        bx, by = u1[0] + u2[0], u1[1] + u2[1]
        if math.hypot(bx, by) < 1e-6:
            bx, by = -u1[1], u1[0]
        bu = _u(bx, by)
        self.txt(V[0] + bu[0] * (r + 32), V[1] + bu[1] * (r + 32), text, col="#c0392b")

    def rmark(self, v, a, b, size=22):
        V, A, B = self.P(v), self.P(a), self.P(b)
        u1 = _u(A[0] - V[0], A[1] - V[1])
        u2 = _u(B[0] - V[0], B[1] - V[1])
        p1 = (V[0] + u1[0] * size, V[1] + u1[1] * size)
        p2 = (p1[0] + u2[0] * size, p1[1] + u2[1] * size)
        p3 = (V[0] + u2[0] * size, V[1] + u2[1] * size)
        self.el.append('<polyline points="%.1f,%.1f %.1f,%.1f %.1f,%.1f" fill="none" stroke="#c0392b" stroke-width="3"/>'
                       % (p1 + p2 + p3))

    def tick(self, p, q, n=1, t=0.5):
        a, b = self.P(p), self.P(q)
        mx, my = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
        d = _u(b[0] - a[0], b[1] - a[1])
        nn = (-d[1], d[0])
        for k in range(n):
            o = (k - (n - 1) / 2.0) * 12
            cx, cy = mx + d[0] * o, my + d[1] * o
            self.el.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#c0392b" stroke-width="3"/>'
                           % (cx - nn[0] * 10, cy - nn[1] * 10, cx + nn[0] * 10, cy + nn[1] * 10))

    def svg(self):
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" '
                'font-family="sans-serif"><rect x="0" y="0" width="%d" height="%d" fill="#ffffff"/>%s</svg>'
                % (self.W, self.H, self.W, self.H, self.W, self.H, "".join(self.el)))


def apply_marks(f, pp, cen, mk):
    for m in mk:
        if m[0] == "s":
            f.elab(pp[m[1]], pp[m[2]], m[3], ref=cen)
        elif m[0] == "a":
            i = m[1]
            f.alab(pp[i], pp[(i + 1) % 3], pp[(i + 2) % 3], m[2])
        elif m[0] == "r":
            i = m[1]
            f.rmark(pp[i], pp[(i + 1) % 3], pp[(i + 2) % 3])
        elif m[0] == "t":
            f.tick(pp[m[1]], pp[m[2]], m[3])


def pair_fig(n1, n2, pts, m1, m2, gap=0.7):
    xs = [p[0] for p in pts]
    off = (max(xs) - min(xs)) * (1 + gap)
    p2 = [(p[0] + off, p[1]) for p in pts]
    f = Fig(1000, 520)
    f.fit(pts + p2, l=90, r=90, t=60, b=80)
    sets = ((pts, n1, m1), (p2, n2, m2))
    for pp, nm, mk in sets:
        f.poly(pp)
    for pp, nm, mk in sets:
        c = cen3(pp)
        for i in range(3):
            f.vlab(pp[i], nm[i], c)
    for pp, nm, mk in sets:
        apply_marks(f, pp, cen3(pp), mk)
    return f


def tri_aas(al, be, c):
    a, b = math.radians(al), math.radians(be)
    g = math.pi - a - b
    s0 = c * math.sin(b) / math.sin(g)
    return [(0.0, 0.0), (c, 0.0), (s0 * math.cos(a), s0 * math.sin(a))]


def tri_sas(c, b, al):
    a = math.radians(al)
    return [(0.0, 0.0), (c, 0.0), (b * math.cos(a), b * math.sin(a))]


# ---------------------------------------------------------------- 33_b01
def k_b01(kind, seed, rng):
    n1, n2 = rng.choice(PAIRS)
    while True:
        a, e = rng.randint(35, 95), rng.randint(35, 95)
        if a + e > 150:
            continue
        vals = [a, e, 180 - a - e]
        i, j = rng.choice([(2, 0), (0, 2), (2, 1), (1, 2)])
        if vals[i] != vals[j]:
            break
    pts = tri_aas(a, e, 6.0)
    fig = pair_fig(n1, n2, pts, [("a", 0, "%d°" % a)], [("a", 1, "%d°" % e)])
    stem = ("△%s≅△%s，對應頂點為 %s↔%s、%s↔%s、%s↔%s。已知 ∠%s=%d°，∠%s=%d°。"
            "求 ∠%s−∠%s 的度數（結果可能為負數）。"
            % (n1, n2, n1[0], n2[0], n1[1], n2[1], n1[2], n2[2], n1[0], a, n2[1], e, n2[i], n2[j]))
    ans = vals[i] - vals[j]
    steps = ["全等三角形對應角相等：∠%s=∠%s=%d°，∠%s=∠%s=%d°。" % (n2[0], n1[0], a, n1[1], n2[1], e),
             "∠%s=∠%s=180°−%d°−%d°=%d°，所以 ∠%s=%d°。" % (n1[2], n1[2], a, e, vals[2], n2[2], vals[2]),
             "∠%s−∠%s=%d°−%d°=%d°。" % (n2[i], n2[j], vals[i], vals[j], ans)]
    g = {"congruence": "△%s≅△%s" % (n1, n2),
         "angle_%s" % n1[0]: a, "angle_%s" % n2[1]: e, "asked": "∠%s-∠%s" % (n2[i], n2[j])}
    return pack(kind, seed, stem, "number", str(ans), g, steps, diagram=fig.svg())


# ---------------------------------------------------------------- 33_b02 family
def k_b02a(kind, seed, rng):
    A, B, C, D = rng.choice([("A", "B", "C", "D"), ("P", "Q", "R", "S"), ("K", "L", "M", "N")])
    while True:
        p, q, c = rng.randint(4, 10), rng.randint(4, 10), rng.randint(4, 12)
        if not (abs(p - q) < c < p + q):
            continue
        y = (q * q - p * p) / (2.0 * c)
        x2 = p * p - (y - c / 2.0) ** 2
        if x2 <= 0:
            continue
        x = math.sqrt(x2)
        if x >= 0.35 * c and x >= 1.5:
            break
    Ap, Bp, Cp, Dp = (0.0, c / 2.0), (0.0, -c / 2.0), (-x, y), (x, y)
    f = Fig(900, 560)
    f.fit([Ap, Bp, Cp, Dp], l=130, r=130, t=80, b=80)
    for P1, P2 in ((Ap, Bp), (Ap, Cp), (Bp, Cp), (Ap, Dp), (Bp, Dp)):
        f.ln(P1, P2)
    z = (0.0, 0.0)
    for P1, nm in ((Ap, A), (Bp, B), (Cp, C), (Dp, D)):
        f.vlab(P1, nm, z)
    f.elab(Ap, Cp, str(p), ref=z)
    f.elab(Ap, Dp, str(p), ref=z)
    f.elab(Bp, Cp, str(q), ref=z)
    f.elab(Bp, Dp, str(q), ref=z)
    f.elab(Ap, Bp, str(c), sign=1)
    stem = ("如圖，△%s%s%s 與 △%s%s%s 中，%s%s=%s%s=%d，%s%s=%s%s=%d，%s%s=%d 為兩三角形的公共邊。"
            "要說明 △%s%s%s≅△%s%s%s，應使用哪一個全等性質？"
            % (A, B, C, A, B, D, A, C, A, D, p, B, C, B, D, q, A, B, c, A, B, C, A, B, D))
    steps = ["%s%s=%s%s=%d（已知）。" % (A, C, A, D, p), "%s%s=%s%s=%d（已知）。" % (B, C, B, D, q),
             "%s%s=%s%s（公共邊）。" % (A, B, A, B), "三組對應邊都相等，故為 SSS 全等。"]
    g = {"%s%s" % (A, C): p, "%s%s" % (A, D): p, "%s%s" % (B, C): q, "%s%s" % (B, D): q,
         "%s%s" % (A, B): c, "triangles": ["△%s%s%s" % (A, B, C), "△%s%s%s" % (A, B, D)],
         "common_side": "%s%s" % (A, B)}
    return crit_pack(kind, seed, rng, stem, "SSS", g, steps, f)


def k_b02b(kind, seed, rng):
    n1, n2 = rng.choice(PAIRS)
    while True:
        al, be = rng.randint(40, 85), rng.randint(40, 85)
        if al + be <= 135:
            break
    c = rng.randint(4, 9)
    pts = tri_aas(al, be, float(c))
    mk = [("a", 0, "%d°" % al), ("a", 1, "%d°" % be), ("s", 0, 1, str(c))]
    fig = pair_fig(n1, n2, pts, mk, mk)
    stem = ("如圖，△%s 與 △%s 中，∠%s=∠%s=%d°，∠%s=∠%s=%d°，%s%s=%s%s=%d。"
            "要說明 △%s≅△%s，應使用哪一個全等性質？"
            % (n1, n2, n1[0], n2[0], al, n1[1], n2[1], be, n1[0], n1[1], n2[0], n2[1], c, n1, n2))
    steps = ["∠%s=∠%s，∠%s=∠%s（兩組對應角相等）。" % (n1[0], n2[0], n1[1], n2[1]),
             "%s%s 是 ∠%s 與 ∠%s 的夾邊，且 %s%s=%s%s。" % (n1[0], n1[1], n1[0], n1[1], n1[0], n1[1], n2[0], n2[1]),
             "兩角及其夾邊對應相等，故為 ASA 全等。"]
    g = {"angles": {n1[0]: al, n2[0]: al, n1[1]: be, n2[1]: be},
         "sides": {n1[0] + n1[1]: c, n2[0] + n2[1]: c}, "side_position": "included"}
    return crit_pack(kind, seed, rng, stem, "ASA", g, steps, fig)


def k_b02c(kind, seed, rng):
    n1, n2 = rng.choice(PAIRS)
    while True:
        al, be = rng.randint(40, 85), rng.randint(40, 85)
        if al + be <= 135:
            break
    ga = 180 - al - be
    c = rng.randint(4, 9)
    pts = tri_aas(al, be, float(c))
    mk = [("a", 0, "%d°" % al), ("a", 2, "%d°" % ga), ("s", 0, 1, str(c))]
    fig = pair_fig(n1, n2, pts, mk, mk)
    stem = ("如圖，△%s 與 △%s 中，∠%s=∠%s=%d°，∠%s=∠%s=%d°，%s%s=%s%s=%d。"
            "要說明 △%s≅△%s，應使用哪一個全等性質？"
            % (n1, n2, n1[0], n2[0], al, n1[2], n2[2], ga, n1[0], n1[1], n2[0], n2[1], c, n1, n2))
    steps = ["∠%s=∠%s，∠%s=∠%s（兩組對應角相等）。" % (n1[0], n2[0], n1[2], n2[2]),
             "兩角的夾邊是 %s%s，而已知相等的 %s%s 不是夾邊，是 ∠%s 的對邊。" % (n1[0], n1[2], n1[0], n1[1], n1[2]),
             "兩角及其中一角的對邊對應相等，故為 AAS 全等。"]
    g = {"angles": {n1[0]: al, n2[0]: al, n1[2]: ga, n2[2]: ga},
         "sides": {n1[0] + n1[1]: c, n2[0] + n2[1]: c}, "side_position": "not included"}
    return crit_pack(kind, seed, rng, stem, "AAS", g, steps, fig)


def k_b02d(kind, seed, rng):
    n1, n2 = rng.choice(PAIRS)
    al = rng.randint(40, 110)
    c = rng.randint(4, 9)
    b = rng.choice([x for x in range(4, 10) if x != c])
    pts = tri_sas(float(c), float(b), al)
    mk = [("s", 0, 1, str(c)), ("s", 0, 2, str(b)), ("a", 0, "%d°" % al)]
    fig = pair_fig(n1, n2, pts, mk, mk)
    stem = ("如圖，△%s 與 △%s 中，%s%s=%s%s=%d，%s%s=%s%s=%d，∠%s=∠%s=%d°。"
            "要說明 △%s≅△%s，應使用哪一個全等性質？"
            % (n1, n2, n1[0], n1[1], n2[0], n2[1], c, n1[0], n1[2], n2[0], n2[2], b,
               n1[0], n2[0], al, n1, n2))
    steps = ["%s%s=%s%s，%s%s=%s%s。" % (n1[0], n1[1], n2[0], n2[1], n1[0], n1[2], n2[0], n2[2]),
             "∠%s 是這兩邊的夾角，且 ∠%s=∠%s。" % (n1[0], n1[0], n2[0]),
             "兩邊及其夾角對應相等，故為 SAS 全等。"]
    g = {"sides": {n1[0] + n1[1]: c, n2[0] + n2[1]: c, n1[0] + n1[2]: b, n2[0] + n2[2]: b},
         "angles": {n1[0]: al, n2[0]: al}, "angle_position": "included"}
    return crit_pack(kind, seed, rng, stem, "SAS", g, steps, fig)


def k_b02e(kind, seed, rng):
    n1, n2 = rng.choice(PAIRS)
    a = rng.randint(3, 10)
    b = rng.choice([x for x in range(3, 11) if x != a])
    pts = [(0.0, float(a)), (0.0, 0.0), (float(b), 0.0)]
    mk = [("r", 1), ("s", 0, 1, str(a)), ("s", 1, 2, str(b))]
    fig = pair_fig(n1, n2, pts, mk, mk)
    stem = ("如圖，△%s 與 △%s 都是直角三角形，∠%s=∠%s=90°，%s%s=%s%s=%d，%s%s=%s%s=%d。"
            "要說明 △%s≅△%s，應使用哪一個全等性質？"
            % (n1, n2, n1[1], n2[1], n1[0], n1[1], n2[0], n2[1], a, n1[1], n1[2], n2[1], n2[2], b, n1, n2))
    steps = ["兩直角三角形的兩股分別對應相等：%s%s=%s%s，%s%s=%s%s。" % (n1[0], n1[1], n2[0], n2[1], n1[1], n1[2], n2[1], n2[2]),
             "直角 ∠%s=∠%s 正是兩股的夾角。" % (n1[1], n2[1]),
             "兩邊及其夾角對應相等，故為 SAS 全等（題目未給斜邊，不能用 RHS）。"]
    g = {"right_angles": [n1[1], n2[1]], "legs": {n1[0] + n1[1]: a, n2[0] + n2[1]: a,
                                                  n1[1] + n1[2]: b, n2[1] + n2[2]: b}}
    return crit_pack(kind, seed, rng, stem, "SAS", g, steps, fig)


def k_b02f(kind, seed, rng):
    n1, n2 = rng.choice(PAIRS)
    while True:
        h = rng.randint(6, 13)
        l = rng.randint(3, h - 2)
        m = math.sqrt(h * h - l * l)
        if m >= 2.5:
            break
    pts = [(0.0, m), (0.0, 0.0), (float(l), 0.0)]
    mk = [("r", 1), ("s", 0, 2, str(h)), ("s", 1, 2, str(l))]
    fig = pair_fig(n1, n2, pts, mk, mk)
    stem = ("如圖，△%s 與 △%s 都是直角三角形，∠%s=∠%s=90°，斜邊 %s%s=%s%s=%d，%s%s=%s%s=%d。"
            "要說明 △%s≅△%s，應使用哪一個全等性質？"
            % (n1, n2, n1[1], n2[1], n1[0], n1[2], n2[0], n2[2], h, n1[1], n1[2], n2[1], n2[2], l, n1, n2))
    steps = ["兩個都是直角三角形，斜邊 %s%s=%s%s。" % (n1[0], n1[2], n2[0], n2[2]),
             "一股 %s%s=%s%s。" % (n1[1], n1[2], n2[1], n2[2]),
             "直角三角形斜邊與一股對應相等，故為 RHS 全等。"]
    g = {"right_angles": [n1[1], n2[1]], "hypotenuse": {n1[0] + n1[2]: h, n2[0] + n2[2]: h},
         "legs": {n1[1] + n1[2]: l, n2[1] + n2[2]: l}}
    return crit_pack(kind, seed, rng, stem, "RHS", g, steps, fig)


# ---------------------------------------------------------------- 33_b03
def k_b03(kind, seed, rng):
    n = rng.choice([5, 6, 8, 9, 10, 12])
    s = rng.randint(3, 12)
    th = (n - 2) * 180 // n
    names = "ABCDEFGHIJKL"[:n]
    i = rng.randrange(n)
    idx = [(i + k) % n for k in range(4)]
    V = [(math.sin(2 * math.pi * k / n), math.cos(2 * math.pi * k / n)) for k in range(n)]
    f = Fig(900, 560)
    f.fit(V, l=120, r=120, t=70, b=70)
    f.poly(V)
    f.ln(V[idx[0]], V[idx[2]], w=2, col="#2471a3", dash=True)
    f.ln(V[idx[1]], V[idx[3]], w=2, col="#2471a3", dash=True)
    z = (0.0, 0.0)
    for k in range(n):
        f.vlab(V[k], names[k], z)
    for k in range(3):
        f.elab(V[idx[k]], V[idx[k + 1]], str(s), ref=z)
    for k in (1, 2):
        f.alab(V[idx[k]], V[idx[k - 1]], V[idx[k + 1]], "%d°" % th, r=50)
    a, b, c, d = [names[j] for j in idx]
    stem = ("如圖，正%d邊形 %s 的邊長為 %d，每個內角都是 %d°。"
            "在 △%s%s%s 與 △%s%s%s 中，%s%s=%s%s=%s%s=%d，∠%s%s%s=∠%s%s%s=%d°。"
            "要說明 △%s%s%s≅△%s%s%s（%s↔%s、%s↔%s、%s↔%s），應使用哪一個全等性質？"
            % (n, names, s, th, a, b, c, b, c, d, a, b, b, c, c, d, s, a, b, c, b, c, d, th,
               a, b, c, b, c, d, a, b, b, c, c, d))
    steps = ["正多邊形各邊相等：%s%s=%s%s=%s%s=%d。" % (a, b, b, c, c, d, s),
             "正多邊形各內角相等：∠%s%s%s=∠%s%s%s=%d°。" % (a, b, c, b, c, d, th),
             "△%s%s%s 的 %s%s、%s%s 與夾角 ∠%s 分別對應 △%s%s%s 的 %s%s、%s%s 與夾角 ∠%s。"
             % (a, b, c, a, b, b, c, b, b, c, d, b, c, c, d, c),
             "兩邊及其夾角對應相等，故為 SAS 全等。"]
    g = {"n": n, "vertices": names, "side": s, "interior_angle": th,
         "triangles": ["△%s%s%s" % (a, b, c), "△%s%s%s" % (b, c, d)],
         "equal_sides": ["%s%s" % (a, b), "%s%s" % (b, c), "%s%s" % (c, d)],
         "equal_angles": ["∠%s%s%s" % (a, b, c), "∠%s%s%s" % (b, c, d)]}
    return crit_pack(kind, seed, rng, stem, "SAS", g, steps, f)


# ---------------------------------------------------------------- 33_b04
TRIP4 = [(3, 4, 5), (6, 8, 10), (5, 12, 13), (9, 12, 15), (8, 15, 17), (12, 16, 20), (15, 20, 25)]


def k_b04a(kind, seed, rng):
    e, s, L = rng.choice(TRIP4)
    A, B, C, D = (0.0, 0.0), (float(s), 0.0), (float(s), float(s)), (0.0, float(s))
    E, F = (float(s), float(e)), (float(e), float(s))
    f = Fig(900, 560)
    f.fit([A, B, C, D], l=130, r=130, t=80, b=80)
    f.poly([A, B, C, D])
    f.ln(A, E)
    f.ln(A, F)
    f.rmark(B, A, E)
    f.rmark(D, A, F)
    cen = (s / 2.0, s / 2.0)
    for P1, nm in ((A, "A"), (B, "B"), (C, "C"), (D, "D"), (E, "E"), (F, "F")):
        f.vlab(P1, nm, cen)
    f.elab(A, B, str(s), ref=cen)
    f.elab(A, D, str(s), ref=cen)
    f.tick(A, E, 2, 0.65)
    f.tick(A, F, 2, 0.65)
    stem = ("如圖，正方形 ABCD 的邊長為 %d，E 在 BC 上，F 在 CD 上，且 AE=AF=%d。"
            "要說明 △ABE≅△ADF，應使用哪一個全等性質？" % (s, L))
    steps = ["正方形中 ∠B=∠D=90°，所以 △ABE、△ADF 都是直角三角形。",
             "斜邊 AE=AF=%d，一股 AB=AD=%d。" % (L, s), "故為 RHS 全等。"]
    g = {"square": "ABCD", "side": s, "E_on": "BC", "F_on": "CD", "AE": L, "AF": L,
         "AB": s, "AD": s, "right_angles": ["B", "D"]}
    return crit_pack(kind, seed, rng, stem, "RHS", g, steps, f)


def k_b04b(kind, seed, rng):
    th = rng.randint(15, 40)
    s = rng.randint(6, 10)
    t = math.tan(math.radians(th)) * s
    A, B, C, D = (0.0, 0.0), (float(s), 0.0), (float(s), float(s)), (0.0, float(s))
    E, F = (float(s), t), (t, float(s))
    f = Fig(900, 560)
    f.fit([A, B, C, D], l=130, r=130, t=80, b=80)
    f.poly([A, B, C, D])
    f.ln(A, E)
    f.ln(A, F)
    f.tick(A, E, 1, 0.6)
    f.tick(A, F, 1, 0.6)
    cen = (s / 2.0, s / 2.0)
    for P1, nm in ((A, "A"), (B, "B"), (C, "C"), (D, "D"), (E, "E"), (F, "F")):
        f.vlab(P1, nm, cen)
    f.elab(A, B, str(s), ref=cen, dist=34)
    f.alab(A, B, E, "%d°" % th, r=110)
    ans = 90 - 2 * th
    stem = ("如圖，正方形 ABCD 的邊長為 %d，E 在 BC 上，F 在 CD 上，AE=AF，∠BAE=%d°。求 ∠EAF 的度數。" % (s, th))
    steps = ["∠B=∠D=90°，AB=AD，AE=AF，所以 △ABE≅△ADF（RHS）。",
             "對應角相等：∠DAF=∠BAE=%d°。" % th,
             "∠EAF=∠BAD−∠BAE−∠DAF=90°−%d°−%d°=%d°。" % (th, th, ans)]
    g = {"square": "ABCD", "side": s, "E_on": "BC", "F_on": "CD", "AE=AF": True, "angle_BAE": th}
    return pack(kind, seed, stem, "number", str(ans), g, steps, diagram=f.svg())


# ---------------------------------------------------------------- 33_b05
HX = {12: [5, 9, 16], 15: [8, 20], 20: [15, 21], 24: [7, 10, 18], 8: [6, 15], 16: [12, 30], 9: [12]}


def k_b05a(kind, seed, rng):
    A, B, C, D = rng.choice([("A", "B", "C", "D"), ("P", "Q", "R", "S")])
    while True:
        h = rng.choice(sorted(HX))
        xs = HX[h]
        if len(xs) >= 2:
            break
    x1, x2 = sorted(rng.sample(xs, 2))
    c = x1 + x2
    p = int(round(math.hypot(x1, h)))
    q = int(round(math.hypot(x2, h)))
    Ap, Bp, Cp, Dp = (float(x1), float(h)), (0.0, 0.0), (float(c), 0.0), (float(x2), float(h))
    f = Fig(900, 540)
    f.fit([Ap, Bp, Cp, Dp], l=120, r=120, t=80, b=90)
    for P1, P2 in ((Ap, Bp), (Ap, Cp), (Dp, Bp), (Dp, Cp), (Bp, Cp)):
        f.ln(P1, P2)
    cen = (c / 2.0, h / 2.0)
    for P1, nm in ((Ap, A), (Bp, B), (Cp, C), (Dp, D)):
        f.vlab(P1, nm, cen)
    f.elab(Ap, Bp, str(p), ref=cen)
    f.elab(Dp, Cp, str(p), ref=cen)
    f.elab(Bp, Cp, str(c), ref=cen)
    f.elab(Ap, Cp, str(q), t=0.8, ref=Dp)
    f.elab(Dp, Bp, str(q), t=0.8, ref=Ap)
    stem = ("如圖，△%s%s%s 與 △%s%s%s 部分重疊，%s%s=%s%s=%d，%s%s=%s%s=%d，%s%s=%d（為兩三角形的公共邊）。"
            "要說明 △%s%s%s≅△%s%s%s，應使用哪一個全等性質？"
            % (A, B, C, D, C, B, A, B, D, C, p, A, C, D, B, q, B, C, c, A, B, C, D, C, B))
    steps = ["%s%s=%s%s=%d，%s%s=%s%s=%d。" % (A, B, D, C, p, A, C, D, B, q),
             "%s%s=%s%s=%d（公共邊）。" % (B, C, C, B, c), "三組對應邊都相等，故為 SSS 全等。"]
    g = {"%s%s" % (A, B): p, "%s%s" % (D, C): p, "%s%s" % (A, C): q, "%s%s" % (D, B): q,
         "%s%s" % (B, C): c, "triangles": ["△%s%s%s" % (A, B, C), "△%s%s%s" % (D, C, B)]}
    return crit_pack(kind, seed, rng, stem, "SSS", g, steps, f)


def k_b05b(kind, seed, rng):
    while True:
        u, v = rng.randint(55, 80), rng.randint(22, 45)
        if u - v >= 12:
            break
    x1 = 1.0 / math.tan(math.radians(u))
    x2 = 1.0 / math.tan(math.radians(v))
    c = x1 + x2
    A, B, C, D = (x1, 1.0), (0.0, 0.0), (c, 0.0), (x2, 1.0)
    f = Fig(900, 540)
    f.fit([A, B, C, D], l=120, r=120, t=100, b=100)
    for P1, P2 in ((A, B), (A, C), (D, B), (D, C), (B, C)):
        f.ln(P1, P2)
    f.tick(A, B, 1, 0.5)
    f.tick(D, C, 1, 0.5)
    f.tick(A, C, 2, 0.30)
    f.tick(D, B, 2, 0.30)
    cen = (c / 2.0, 0.5)
    for P1, nm in ((A, "A"), (B, "B"), (C, "C"), (D, "D")):
        f.vlab(P1, nm, cen)
    f.alab(B, C, A, "%d°" % u, r=70)
    f.alab(C, B, A, "%d°" % v, r=70)
    ans = u - v
    stem = ("如圖，B、C 在同一直線上，AB=DC，AC=DB（圖中相同記號表示相等的線段），∠ABC=%d°，∠ACB=%d°。求 ∠ABD 的度數。" % (u, v))
    steps = ["AB=DC，AC=DB，BC=CB（公共邊），所以 △ABC≅△DCB（SSS）。",
             "對應角相等：∠DBC=∠ACB=%d°。" % v,
             "射線 BD 在 ∠ABC 內部，所以 ∠ABD=∠ABC−∠DBC=%d°−%d°=%d°。" % (u, v, ans)]
    g = {"AB=DC": True, "AC=DB": True, "angle_ABC": u, "angle_ACB": v, "B_C_collinear_baseline": True}
    return pack(kind, seed, stem, "number", str(ans), g, steps, diagram=f.svg())


# ---------------------------------------------------------------- 33_b06
def b06_common(rng):
    N = rng.choice([list("ABCDEF"), list("PQRSTU")])
    A, B, C, D, E, F = N
    th = rng.randint(20, 70)
    s = rng.randint(5, 10)
    r = math.radians(th)
    Ap = (0.0, 0.0)
    Bp = (s * math.cos(r), s * math.sin(r))
    Dp = (-s * math.sin(r), s * math.cos(r))
    Cp = (Bp[0] + Dp[0], Bp[1] + Dp[1])
    Ep, Fp = (Bp[0], 0.0), (Dp[0], 0.0)
    L0, L1 = (-s * 1.05, 0.0), (s * 1.1, 0.0)
    f = Fig(900, 560)
    f.fit([L0, L1, Cp, Bp, Dp], l=110, r=110, t=70, b=90)
    f.ln(L0, L1)
    f.poly([Ap, Bp, Cp, Dp])
    f.ln(Bp, Ep)
    f.ln(Dp, Fp)
    f.rmark(Ep, Bp, Ap)
    f.rmark(Fp, Dp, Ap)
    cen = (Cp[0] / 2.0, Cp[1] / 2.0)
    f.vlab(Ap, A, Cp)
    f.vlab(Bp, B, cen)
    f.vlab(Cp, C, cen)
    f.vlab(Dp, D, cen)
    f.vlab(Ep, E, Bp)
    f.vlab(Fp, F, Dp)
    q = f.P(L1)
    f.txt(q[0] - 14, q[1] - 30, "L")
    f.alab(Ap, Ep, Bp, "%d°" % th, r=55)
    f.elab(Ap, Bp, str(s), t=0.6, ref=cen)
    return N, th, s, f


def k_b06a(kind, seed, rng):
    N, th, s, f = b06_common(rng)
    A, B, C, D, E, F = N
    stem = ("如圖，正方形 %s%s%s%s 的頂點 %s 在直線 L 上，%s、%s 在 L 的同一側，%s%s⊥L 於 %s，%s%s⊥L 於 %s，"
            "邊長 %s%s=%d，∠%s%s%s=%d°。請填入下列兩個角的度數："
            % (A, B, C, D, A, B, D, B, E, E, D, F, F, A, B, s, B, A, E, th))
    fields = [{"key": "abe", "label": "∠%s%s%s（度）" % (A, B, E), "mode": "number"},
              {"key": "daf", "label": "∠%s%s%s（度）" % (D, A, F), "mode": "number"}]
    ans = {"abe": str(90 - th), "daf": str(90 - th)}
    steps = ["△%s%s%s 中 ∠%s=90°，所以 ∠%s%s%s+∠%s%s%s=90°，得 ∠%s%s%s=90°−%d°=%d°。"
             % (A, B, E, E, A, B, E, B, A, E, A, B, E, th, 90 - th),
             "E、A、F 在同一直線上，∠%s%s%s=90°，所以 ∠%s%s%s+∠%s%s%s=90°，得 ∠%s%s%s=%d°。"
             % (B, A, D, B, A, E, D, A, F, D, A, F, 90 - th)]
    g = {"square": "%s%s%s%s" % (A, B, C, D), "side": s, "angle_%s%s%s" % (B, A, E): th,
         "perpendicular_feet": [E, F], "B_D_same_side_of_L": True}
    return pack(kind, seed, stem, "multi_field", ans, g, steps, fields=fields, diagram=f.svg())


def k_b06b(kind, seed, rng):
    N, th, s, f = b06_common(rng)
    A, B, C, D, E, F = N
    stem = ("如圖，正方形 %s%s%s%s 的頂點 %s 在直線 L 上，%s%s⊥L 於 %s，%s%s⊥L 於 %s。"
            "在 △%s%s%s 與 △%s%s%s 中，∠%s%s%s=∠%s%s%s=90°，∠%s%s%s=∠%s%s%s（皆與 ∠%s%s%s 互餘），%s%s=%s%s=%d（正方形的邊）。"
            "要說明 △%s%s%s≅△%s%s%s，應使用哪一個全等性質？"
            % (A, B, C, D, A, B, E, E, D, F, F, A, B, E, D, A, F, A, E, B, D, F, A, A, B, E, D, A, F, B, A, E,
               A, B, D, A, s, A, B, E, D, A, F))
    steps = ["∠%s%s%s=∠%s%s%s=90°。" % (A, E, B, D, F, A),
             "∠%s%s%s=∠%s%s%s，且 %s%s=%s%s。" % (A, B, E, D, A, F, A, B, D, A),
             "%s%s 不是 ∠%s%s%s 與 ∠%s%s%s 的夾邊（夾邊是 %s%s），而是 ∠%s 的對邊。" % (A, B, A, E, B, A, B, E, B, E, E),
             "兩角及其中一角的對邊對應相等，故為 AAS 全等。"]
    g = {"angle_pairs": ["∠%s%s%s=∠%s%s%s=90°" % (A, E, B, D, F, A),
                         "∠%s%s%s=∠%s%s%s" % (A, B, E, D, A, F)],
         "side_pair": "%s%s=%s%s=%d" % (A, B, D, A, s), "side_position": "not included"}
    return crit_pack(kind, seed, rng, stem, "AAS", g, steps, f)


# ---------------------------------------------------------------- 33_m01
def m01_geom(S, t):
    B, C = (0.0, 0.0), (float(S), 0.0)
    A = (S / 2.0, S * math.sqrt(3) / 2.0)
    X = [A, B, C]
    Y = [lerp(A, B, t / float(S)), lerp(B, C, t / float(S)), lerp(C, A, t / float(S))]
    return X, Y


def m01_fig(S, t, ticks=True):
    X, Y = m01_geom(S, t)
    f = Fig(900, 560)
    f.fit(X, l=110, r=110, t=70, b=80)
    cen = (S / 2.0, S * math.sqrt(3) / 6.0)
    f.poly(X)
    f.poly(Y)
    for i, nm in enumerate("ABC"):
        f.vlab(X[i], nm, cen)
    for i, nm in enumerate("DEF"):
        f.vlab(Y[i], nm, cen)
    if ticks:
        for i in range(3):
            f.tick(X[i], Y[i], 1, 0.5)
    return f, X, Y, cen


def pick_t(rng, S):
    c = [x for x in range(1, S) if 0.3 * S <= x <= 0.7 * S and 2 * x != S]
    return rng.choice(c)


def k_m01a(kind, seed, rng):
    S = rng.randint(8, 14)
    t = pick_t(rng, S)
    k = rng.randrange(3)
    f, X, Y, cen = m01_fig(S, t)
    XN, YN = "ABC", "DEF"
    Xk, Xn = XN[k], XN[(k + 1) % 3]
    Yk, Yp, Yn = YN[k], YN[(k - 1) % 3], YN[(k + 1) % 3]
    a1 = "∠%s%s%s" % (Xk, Yk, Yp)
    a2 = "∠%s%s%s" % (Xk, Yp, Yk)
    a3 = "∠%s%s%s" % (Xn, Yk, Yn)
    stem = ("如圖，正三角形 ABC 中，D、E、F 分別在 AB、BC、CA 上，AD=BE=CF（圖中相同記號表示相等的線段），"
            "且 △DEF 也是正三角形。請填入下列兩個角度和：")
    fields = [{"key": "s1", "label": "%s+%s（度）" % (a1, a2), "mode": "number"},
              {"key": "s2", "label": "%s+%s（度）" % (a1, a3), "mode": "number"}]
    steps = ["△%s%s%s 中 ∠%s=60°，所以 %s+%s=180°−60°=120°。" % (Xk, Yk, Yp, Xk, a1, a2),
             "在直線 %s%s 上，%s+∠%s%s%s+%s=180°，其中 ∠%s%s%s=60°（△DEF 為正三角形），"
             % (Xk, Xn, a1, Yp, Yk, Yn, a3, Yp, Yk, Yn),
             "所以 %s+%s=180°−60°=120°。" % (a1, a3)]
    g = {"outer": "正三角形ABC", "side": S, "inner": "正三角形DEF", "AD=BE=CF": True,
         "D_on": "AB", "E_on": "BC", "F_on": "CA", "asked": [a1 + "+" + a2, a1 + "+" + a3]}
    return pack(kind, seed, stem, "multi_field", {"s1": "120", "s2": "120"}, g, steps,
                fields=fields, diagram=f.svg())


def k_m01b(kind, seed, rng):
    S = rng.randint(8, 14)
    t = pick_t(rng, S)
    variant = "ASA"  # assigned skill is ASA; do not mix AAS into it
    f, X, Y, cen = m01_fig(S, t, ticks=False)
    A, B, C = X
    D, E, F = Y
    f.alab(A, D, F, "60°", r=40)
    f.alab(B, E, D, "60°", r=40)
    if variant == "AAS":
        f.alab(D, A, F, "α", r=40)
        f.alab(E, B, D, "α", r=40)
        f.tick(D, F, 2, 0.5)
        f.tick(E, D, 2, 0.5)
        given = "∠A=∠B=60°，∠ADF=∠BED，DF=ED"
        steps = ["△ADF 與 △BED 中，∠A=∠B=60°。", "∠ADF=∠BED。",
                 "DF=ED（正三角形 DEF 的邊）。",
                 "DF、ED 不是 ∠A 與 ∠ADF 的夾邊（夾邊是 AD、BE），故為 AAS 全等。"]
        gv = {"angles": ["∠A=∠B=60°", "∠ADF=∠BED"], "sides": ["DF=ED"], "side_position": "not included"}
    else:
        f.alab(F, A, D, "β", r=40)
        f.alab(D, B, E, "β", r=40)
        f.tick(A, F, 1, 0.5)
        f.tick(B, D, 1, 0.5)
        given = "∠A=∠B=60°，AF=BD，∠AFD=∠BDE"
        steps = ["△ADF 與 △BED 中，∠A=∠B=60°。", "AF=BD（AF=AC−CF，BD=AB−AD，且 AC=AB、CF=AD）。",
                 "∠AFD=∠BDE。", "AF 是 ∠A 與 ∠AFD 的夾邊，BD 是 ∠B 與 ∠BDE 的夾邊，故為 ASA 全等。"]
        gv = {"angles": ["∠A=∠B=60°", "∠AFD=∠BDE"], "sides": ["AF=BD"], "side_position": "included"}
    for P1, nm in ():
        pass
    for i in range(3):
        pass
    stem = ("如圖，正三角形 ABC 中，D、E、F 分別在 AB、BC、CA 上，且 △DEF 為正三角形，AD=BE=CF。"
            "只使用下列三組條件：%s（圖中相同記號表示相等）。要說明 △ADF≅△BED（A↔B、D↔E、F↔D），應使用哪一個全等性質？" % given)
    gv["triangles"] = ["△ADF", "△BED"]
    return crit_pack(kind, seed, rng, stem, variant, gv, steps, f, pool=("SSS", "SAS", "ASA", "AAS"))


T3 = [(3, 8, 7), (5, 8, 7), (7, 15, 13), (8, 15, 13), (5, 21, 19), (6, 16, 14), (10, 16, 14)]


def k_m01c(kind, seed, rng):
    t, u, d = rng.choice(T3)
    if rng.random() < 0.5:
        t, u = u, t
    S = t + u
    f, X, Y, cen = m01_fig(S, t)
    f.elab(X[1], X[2], str(S), ref=cen)
    f.elab(Y[0], Y[1], str(d), ref=Y[2])
    ans = S + d
    stem = ("如圖，正三角形 ABC 的邊長為 %d，D、E、F 分別在 AB、BC、CA 上，AD=BE=CF（圖中相同記號表示相等的線段），"
            "且 △DEF 也是正三角形，DE=%d。求 △ADF 的周長。" % (S, d))
    steps = ["因 CF=AD，所以 AF=AC−CF=AC−AD=%d−AD，即 AD+AF=%d。" % (S, S),
             "△DEF 為正三角形，DF=DE=%d。" % d,
             "△ADF 的周長=AD+AF+DF=%d+%d=%d。" % (S, d, ans)]
    g = {"AB=BC=CA": S, "DE": d, "AD=BE=CF": True, "DEF_equilateral": True}
    return pack(kind, seed, stem, "number", str(ans), g, steps, diagram=f.svg())


# ---------------------------------------------------------------- 33_m02
def m02_geom(w, h):
    L2 = float(w * w + h * h)
    tt = (h * h) / L2
    proj = (tt * w, tt * h)
    E = (2 * proj[0], 2 * proj[1] - h)
    lam = h / (h - E[1])
    P = (w + lam * (E[0] - w), 0.0)
    return E, P


def m02_fig(w, h):
    A, B, C, D = (0.0, 0.0), (float(w), 0.0), (float(w), float(h)), (0.0, float(h))
    E, P = m02_geom(w, h)
    f = Fig(900, 560)
    f.fit([A, B, C, D, E], l=130, r=130, t=80, b=90)
    f.poly([A, B, C, D])
    f.ln(A, C, w=2, col="#2471a3", dash=True)
    f.ln(A, E)
    f.ln(C, E)
    f.dot(P)
    f.rmark(B, A, C)
    f.rmark(E, A, C)
    cen = (w / 2.0, h / 2.0)
    f.vlab(A, "A", cen)
    f.vlab(B, "B", cen)
    f.vlab(C, "C", cen)
    f.vlab(D, "D", cen)
    f.vlab(E, "E", P)
    f.vlab(P, "P", E)
    f.elab(D, C, str(w), ref=cen)
    f.elab(B, C, str(h), ref=cen)
    return f


def k_m02a(kind, seed, rng):
    w = rng.randint(6, 12)
    h = rng.randint(3, w - 1)
    f = m02_fig(w, h)
    stem = ("如圖，長方形 ABCD 的 AB=%d，BC=%d，沿對角線 AC 摺疊，使 D 落在 E，CE 與 AB 相交於 P。"
            "已知 AE=CB（AE=AD=BC）、∠E=∠B=90°、∠APE=∠CPB（對頂角）。"
            "要說明 △AEP≅△CBP，應使用哪一個全等性質？" % (w, h))
    steps = ["摺疊後 AE=AD，而 AD=BC，所以 AE=CB。", "∠E=∠D=90°=∠B。", "∠APE=∠CPB（對頂角）。",
             "兩角及其中一角的對邊（AE 是 ∠APE 的對邊）對應相等，"
             "故為 AAS 全等。"]
    g = {"rectangle": "ABCD", "AB": w, "BC": h, "fold_line": "AC", "D_image": "E",
         "P": "CE 與 AB 的交點", "equal_pairs": ["AE=CB", "∠E=∠B=90°", "∠APE=∠CPB"]}
    return crit_pack(kind, seed, rng, stem, "AAS", g, steps, f, pool=("SSS", "SAS", "ASA", "AAS"))


def k_m02b(kind, seed, rng):
    w = rng.randint(5, 12)
    h = rng.randint(3, w - 1)
    f = m02_fig(w, h)
    ans = Fraction(w * w + h * h, 2 * w)
    stem = ("如圖，長方形 ABCD 的 AB=%d，BC=%d，沿對角線 AC 摺疊，使 D 落在 E，CE 與 AB 相交於 P。求 AP 的長。" % (w, h))
    steps = ["△AEP≅△CBP（AAS），所以 PA=PC。",
             "設 AP=x，則 PC=x，PB=%d−x。" % w,
             "在直角三角形 PBC 中：x²=(%d−x)²+%d²。" % (w, h),
             "展開得 %d·2x=%d²+%d²，所以 x=%s。" % (w, w, h, fs(ans))]
    g = {"AB": w, "BC": h, "width_gt_height": True, "fold_line": "AC", "P": "CE 與 AB 的交點"}
    return pack(kind, seed, stem, "number", fs(ans), g, steps, diagram=f.svg())


# ---------------------------------------------------------------- ch3 judgement
def k_c02(kind, seed, rng):
    lst = ["SSS", "SAS", "ASA", "AAS", "RHS"]
    ok = rng.random() < 0.5
    if not ok:
        lst[rng.randrange(5)] = rng.choice(["SSA", "AAA"])
    rng.shuffle(lst)
    stem = ("判斷：三角形的全等性質共有 %s 五種（其中 RHS 只用於直角三角形）。這個說法是否正確？" % "、".join(lst))
    steps = ["正確的五種全等性質為 SSS、SAS、ASA、AAS、RHS。"]
    if ok:
        steps.append("題目列出的五種與此完全相同，所以正確。")
    else:
        bad = [x for x in lst if x in ("SSA", "AAA")][0]
        steps.append("題目列出了 %s，它不是全等性質，所以錯誤。" % bad)
    return yn_pack(kind, seed, stem, ok, {"listed": lst}, steps)


def k_c03(kind, seed, rng):
    t = rng.randrange(5)
    a = rng.randint(3, 12)
    b = rng.choice([x for x in range(3, 13) if x != a])
    if t == 0:
        stem, ok = "△ABC 與 △DEF 都是正三角形，且 AB=DE=%d。因此 △ABC≅△DEF。" % a, True
        st = "正三角形三邊相等、三角都是 60°，一組對應邊相等時，由 SAS 或 ASA 可得全等。"
    elif t == 1:
        stem, ok = "△ABC 與 △DEF 都是正三角形，AB=%d，DE=%d。因此 △ABC≅△DEF。" % (a, b), False
        st = "兩邊長不同，大小不同，不全等。"
    elif t == 2:
        stem, ok = "任意兩個正三角形一定全等。", False
        st = "邊長不同的正三角形不全等。"
    elif t == 3:
        stem, ok = "兩個正三角形，只要有一組對應邊相等，就會全等。", True
        st = "正三角形的三邊都相等、三角都是 60°，一邊相等則三邊皆相等，為 SSS 全等。"
    else:
        stem, ok = "兩個正三角形，只要有一組對應角相等，就會全等。", False
        st = "正三角形的角都是 60°，對應角一定相等，但大小可以不同（AAA 不是全等性質）。"
    stem += "這個說法是否正確？"
    return yn_pack(kind, seed, stem, ok, {"statement_type": t, "a": a, "b": b}, [st])


def k_c04(kind, seed, rng):
    n1, n2 = rng.choice(PAIRS)
    A, B, C = n1
    D, E, F = n2
    while True:
        x, y = rng.randint(30, 80), rng.randint(30, 80)
        if x != y and x + y <= 150:
            break
    z = rng.randint(4, 12)
    ok = rng.random() < 0.5
    side = ("%s%s=%s%s=%d" % (B, C, E, F, z)) if ok else ("%s%s=%s%s=%d" % (A, C, E, F, z))
    stem = ("△%s 與 △%s 中，∠%s=∠%s=%d°，∠%s=∠%s=%d°，%s。小華說：「所以 △%s≅△%s。」這個說法是否正確？"
            % (n1, n2, A, D, x, B, E, y, side, n1, n2))
    if ok:
        steps = ["%s%s 對應 %s%s，且是 ∠%s 的對邊。" % (B, C, E, F, A), "兩角及其中一角的對邊對應相等，為 AAS 全等，所以正確。"]
    else:
        steps = ["%s%s 對應的是 %s%s，不是 %s%s，已知相等的邊不是對應邊。" % (A, C, D, F, E, F),
                 "兩個三角形相似但不一定同大小（因 ∠%s≠∠%s），所以不一定全等，說法錯誤。" % (A, B)]
    g = {"angles": {A: x, D: x, B: y, E: y}, "side_pair": side, "corresponding": ok}
    return yn_pack(kind, seed, stem, ok, g, steps)


def k_c05(kind, seed, rng):
    n1, n2 = rng.choice(PAIRS)
    A, B, C = n1
    D, E, F = n2
    while True:
        al, a = rng.randint(25, 70), rng.randint(6, 14)
        lo = a * math.sin(math.radians(al))
        cand = [b for b in range(3, a) if b > lo + 0.05]
        if cand:
            b = rng.choice(cand)
            break
    sure = rng.random() < 0.5
    claim = ("這樣 △%s≅△%s 一定成立。" % (n1, n2)) if sure else ("這樣 △%s 與 △%s 不一定全等。" % (n1, n2))
    stem = ("△%s 與 △%s 中，%s%s=%s%s=%d，%s%s=%s%s=%d，∠%s=∠%s=%d°。小明說：「%s」這個說法是否正確？"
            % (n1, n2, A, B, D, E, a, B, C, E, F, b, A, D, al, claim))
    steps = ["已知是兩邊及其中一邊的對角（SSA），∠%s 不是 %s%s、%s%s 的夾角。" % (A, A, B, B, C),
             "C 在從 A 出發、與 AB 夾 %d° 的射線上；B 到此射線的距離小於 %s%s=%d，且 %s%s=%d<%s%s，"
             "所以射線上有兩個點使 BC=%d，可畫出兩個形狀不同的三角形。" % (al, B, C, b, B, C, b, A, B, b),
             "因此不一定全等。"]
    ok = not sure
    g = {"AB": a, "BC": b, "angle_A": al, "claim": "一定全等" if sure else "不一定全等"}
    return yn_pack(kind, seed, stem, ok, g, steps)


def k_u01(kind, seed, rng):
    h = rng.randint(8, 15)
    l = rng.randint(3, h - 3)
    x, y = rng.randint(3, 9), rng.randint(3, 9)
    al = rng.randint(25, 65)
    valid = ["斜邊 AB=DE=%d，且 AC=DF=%d" % (h, l),
             "AC=DF=%d，且 BC=EF=%d" % (x, y),
             "斜邊 AB=DE=%d，且 ∠A=∠D=%d°" % (h, al),
             "AC=DF=%d，且 ∠A=∠D=%d°" % (x, al)]
    why = ["斜邊與一股（RHS）", "兩股（SAS）", "斜邊與一銳角（AAS）", "一股與其鄰角（ASA）"]
    bad = ["∠A=∠D=%d°，且 ∠B=∠E=%d°" % (al, 90 - al), "斜邊 AB=DE=%d" % h, "AC=DF=%d" % x,
           "兩個三角形的面積相等", "兩個三角形的周長相等"]
    head = "△ABC 與 △DEF 都是直角三角形，∠C=∠F=90°，對應頂點為 A↔D、B↔E、C↔F。"
    if rng.random() < 0.5:
        idx = rng.sample(range(4), 3)
        texts = [valid[i] for i in idx] + [bad[0]]
        correct_text = bad[0]
        q = "下列哪一個條件「無法」保證 △ABC≅△DEF？"
        steps = ["兩個銳角對應相等（AAA）只能保證形狀相同，大小可以不同，不能保證全等。",
                 "其餘三個選項分別為 " + "、".join(why[i] for i in idx) + "，都能保證全等。"]
    else:
        i = rng.randrange(4)
        bs = rng.sample(bad, 3)
        texts = [valid[i]] + bs
        correct_text = valid[i]
        q = "下列哪一個條件可以保證 △ABC≅△DEF？"
        steps = ["選項「" + valid[i] + "」是 " + why[i] + "，可保證全等。",
                 "其他選項只有 AAA、單一邊或面積/周長相等，都不能保證全等。"]
    rng.shuffle(texts)
    choices = [{"label": "ABCD"[k], "text": tx} for k, tx in enumerate(texts)]
    ans = "ABCD"[texts.index(correct_text)]
    g = {"right_angles": ["C", "F"], "choices": {c["label"]: c["text"] for c in choices}}
    return pack(kind, seed, head + q, "single_choice", ans, g, steps, choices=choices)


# ---------------------------------------------------------------- ch3_k04
def k_k04(kind, seed, rng):
    p, q = rng.randint(2, 12), rng.randint(2, 12)
    A, B, C, D = (0.0, 0.0), (float(p), 0.0), (float(p), float(q)), (0.0, float(q))
    f = Fig(900, 540)
    f.fit([A, B, C, D], l=130, r=130, t=80, b=90)
    f.poly([A, B, C, D])
    f.ln(A, C, w=3, col="#2471a3")
    f.rmark(B, A, C)
    f.rmark(D, A, C)
    cen = (p / 2.0, q / 2.0)
    for P1, nm in ((A, "A"), (B, "B"), (C, "C"), (D, "D")):
        f.vlab(P1, nm, cen)
    f.elab(A, B, str(p), ref=cen)
    f.elab(B, C, str(q), ref=cen)
    ans = sqrt_str(p * p + q * q)
    stem = ("如圖，四邊形 ABCD 中，AC 為對角線，∠B=∠D=90°，∠BAC=∠DCA，AB=%d，BC=%d。求 AC 的長（以最簡根式或整數表示）。" % (p, q))
    steps = ["△ABC 與 △CDA 中，∠B=∠D=90°，∠BAC=∠DCA，AC=CA，所以 △ABC≅△CDA（AAS）。",
             "得 CD=AB，DA=BC，兩組對邊分別相等，且有一個直角，所以 ABCD 是長方形。",
             "在直角三角形 ABC 中，AC²=%d²+%d²=%d，所以 AC=%s。" % (p, q, p * p + q * q, ans)]
    g = {"AB": p, "BC": q, "right_angles": ["B", "D"], "equal_angles": "∠BAC=∠DCA"}
    return pack(kind, seed, stem, "number", ans, g, steps, diagram=f.svg())


# ---------------------------------------------------------------- ch3_k06
def k_k06(kind, seed, rng):
    while True:
        m, h = rng.randint(1, 3), rng.randint(2, 5)
        b1 = rng.randint(-6, -2)
        B, C, A = (b1, 0), (b1 + 2 * m, 0), (b1 + m, h)
        mode = rng.choice(["H", "V"])
        sg = rng.choice([1, -1])
        if mode == "H":
            p, q = rng.randint(1, 5), rng.randint(-2, 4)
            E, F, D = (p, q), (p + 2 * m, q), (p + m, q + sg * h)
            side = "上方（y 座標比直線 EF 大）" if sg == 1 else "下方（y 座標比直線 EF 小）"
        else:
            p, q = rng.randint(-2, 6), rng.randint(-3, 3)
            E, F, D = (p, q), (p, q + 2 * m), (p + sg * h, q + m)
            side = "右側（x 座標比直線 EF 大）" if sg == 1 else "左側（x 座標比直線 EF 小）"
        pts = [B, C, A, E, F, D, (0, 0)]
        xs = [t[0] for t in pts]
        ys = [t[1] for t in pts]
        if max(xs) - min(xs) <= 17 and max(ys) - min(ys) <= 11:
            break
    S = m * h
    gx0, gx1 = min(xs) - 1, max(xs) + 1
    gy0, gy1 = min(ys) - 1, max(ys) + 1
    f = Fig(1000, 620)
    f.fit([(gx0, gy0), (gx1, gy1)], l=80, r=60, t=50, b=70)
    for x in range(gx0, gx1 + 1):
        f.ln((x, gy0), (x, gy1), w=1, col="#d0d0d0")
    for y in range(gy0, gy1 + 1):
        f.ln((gx0, y), (gx1, y), w=1, col="#d0d0d0")
    f.ln((gx0, 0), (gx1, 0), w=3)
    f.ln((0, gy0), (0, gy1), w=3)
    step = 1 if f.s >= 48 else 2
    for x in range(gx0, gx1 + 1):
        if x != 0 and x % step == 0:
            px, py = f.P((x, 0))
            f.txt(px, py + 26, str(x))
    for y in range(gy0, gy1 + 1):
        if y != 0 and y % step == 0:
            px, py = f.P((0, y))
            f.txt(px - 28, py, str(y))
    o = f.P((0, 0))
    f.txt(o[0] - 24, o[1] + 26, "O")
    ex = f.P((gx1, 0))
    f.txt(ex[0] - 20, ex[1] - 28, "x")
    ey = f.P((0, gy1))
    f.txt(ey[0] + 24, ey[1] + 20, "y")
    f.ln(B, C, w=5, col="#2471a3")
    f.ln(E, F, w=5, col="#c0392b")
    for P1 in (B, C, E, F):
        f.dot(P1, 7)
    f.vlab(B, "B", C)
    f.vlab(C, "C", B)
    f.vlab(E, "E", F)
    f.vlab(F, "F", E)
    stem = ("座標平面上，△ABC 中 B(%d, 0)、C(%d, 0)，AB=AC，A 在 x 軸上方，△ABC 的面積為 %d。"
            "△DEF≅△ABC，且 A↔D、B↔E、C↔F，其中 E(%d, %d)、F(%d, %d)，D 在直線 EF 的%s。"
            "請填入 A、D 兩點的座標：" % (B[0], C[0], S, E[0], E[1], F[0], F[1], side))
    fields = [{"key": "ax", "label": "A 的 x 座標", "mode": "number"},
              {"key": "ay", "label": "A 的 y 座標", "mode": "number"},
              {"key": "dx", "label": "D 的 x 座標", "mode": "number"},
              {"key": "dy", "label": "D 的 y 座標", "mode": "number"}]
    ans = {"ax": str(A[0]), "ay": str(A[1]), "dx": str(D[0]), "dy": str(D[1])}
    steps = ["BC=%d，AB=AC，所以 A 的 x 座標是 B、C 的中點 %d。" % (2 * m, A[0]),
             "面積 %d=BC×高÷2=%d×高÷2，高=%d，A 在 x 軸上方，所以 A(%d, %d)。" % (S, 2 * m, h, A[0], A[1]),
             "全等三角形對應邊相等：EF=BC=%d，DE=DF=AB，且 D 到直線 EF 的距離等於 A 到 BC 的距離 %d。" % (2 * m, h),
             "D 在 EF 中垂線上且位於指定一側，所以 D(%d, %d)。" % (D[0], D[1])]
    g = {"B": list(B), "C": list(C), "area": S, "AB=AC": True, "A_above_x_axis": True,
         "E": list(E), "F": list(F), "D_side": side, "correspondence": "A↔D,B↔E,C↔F"}
    return pack(kind, seed, stem, "multi_field", ans, g, steps, fields=fields, diagram=f.svg())


# ---------------------------------------------------------------- ch3_l01
def k_l01(kind, seed, rng):
    A, B, C, D = rng.choice([("A", "B", "C", "D"), ("P", "Q", "R", "S"), ("K", "L", "M", "N")])
    while True:
        a = rng.randint(8, 13)
        c = rng.randint(5, a - 2)
        b = rng.randint(abs(a - c) + 2, a + c - 2)
        xa = (a * a + c * c - b * b) / (2.0 * a)
        y2 = c * c - xa * xa
        if y2 > 0 and math.sqrt(y2) >= 2.5:
            ya = math.sqrt(y2)
            break
    Bp, Cp, Ap = (0.0, 0.0), (float(a), 0.0), (xa, ya)
    s = float(a + b + c)
    Ip = ((a * Ap[0] + b * Bp[0] + c * Cp[0]) / s, (a * Ap[1] + b * Bp[1] + c * Cp[1]) / s)
    Dp = (float(c), 0.0)
    f = Fig(900, 540)
    f.fit([Ap, Bp, Cp], l=110, r=110, t=80, b=90)
    f.poly([Ap, Bp, Cp])
    for P1 in (Ap, Bp, Cp, Dp):
        f.ln(Ip, P1, w=2, col="#2471a3")
    f.dot(Ip)
    f.tick(Bp, Ap, 2, 0.5)
    f.tick(Bp, Dp, 2, 0.5)
    cen = cen3([Ap, Bp, Cp])
    f.vlab(Ap, A, cen)
    f.vlab(Bp, B, cen)
    f.vlab(Cp, C, cen)
    f.vlab(Dp, D, cen)
    f.vlab(Ip, "I", Bp)
    f.elab(Bp, Ap, str(c), ref=cen)
    f.elab(Cp, Ap, str(b), ref=cen)
    f.elab(Bp, Cp, str(a), ref=(a / 2.0, 3.0), dist=60)
    stem = ("如圖，△%s%s%s 中 %s%s=%d，%s%s=%d，%s%s=%d，I 為 △%s%s%s 的內心。%s 在 %s%s 上，且 %s%s=%s%s。"
            "要說明 △%s%s%s≅△%s%s%s，應使用哪一個全等性質？"
            % (A, B, C, A, B, c, B, C, a, C, A, b, A, B, C, D, B, C, B, D, B, A, A, B, I_ := "I", D, B, I_))
    steps = ["I 是內心，所以 %sI 平分 ∠%s，即 ∠%s%sI=∠%s%sI。" % (B, B, A, B, D, B),
             "%s%s=%s%s（已知）。" % (B, A, B, D), "%sI=%sI（公共邊）。" % (B, B),
             "兩邊及其夾角對應相等，故為 SAS 全等。"]
    g = {"AB": c, "BC": a, "CA": b, "I": "incenter", "D_on": "BC", "BD=BA": True,
         "triangles": ["△%s%s%s" % (A, B, I_), "△%s%s%s" % (D, B, I_)], "vertex_names": [A, B, C, D]}
    return crit_pack(kind, seed, rng, stem, "SAS", g, steps, f)


# ---------------------------------------------------------------- dispatch
KINDS = {
    "33_b01": k_b01, "33_b02a": k_b02a, "33_b02b": k_b02b, "33_b02c": k_b02c,
    "33_b02d": k_b02d, "33_b02e": k_b02e, "33_b02f": k_b02f, "33_b03": k_b03,
    "33_b04a": k_b04a, "33_b04b": k_b04b, "33_b05a": k_b05a, "33_b05b": k_b05b,
    "33_b06a": k_b06a, "33_b06b": k_b06b, "33_m01a": k_m01a, "33_m01b": k_m01b,
    "33_m01c": k_m01c, "33_m02a": k_m02a, "33_m02b": k_m02b, "ch3_c02": k_c02,
    "ch3_c03": k_c03, "ch3_c04": k_c04, "ch3_c05": k_c05, "ch3_u01": k_u01,
    "ch3_k04": k_k04, "ch3_k06": k_k06, "ch3_l01": k_l01,
}


def generate(kind, seed):
    if kind not in KINDS:
        raise ValueError("unknown kind: %s" % kind)
    rng = random.Random("%s|%s" % (kind, seed))
    return KINDS[kind](kind, seed, rng)