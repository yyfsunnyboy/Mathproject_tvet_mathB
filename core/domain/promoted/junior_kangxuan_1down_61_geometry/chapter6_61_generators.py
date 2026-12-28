import random
import math
from fractions import Fraction as Fr
from itertools import combinations

CH = "ABCD"
LET = "ABCDEFGH"
NAMES = "甲乙丙丁戊己"
VN = {"front": "前方", "back": "後方", "left": "左方", "right": "右方", "top": "上方"}


# ---------------- basic helpers ----------------
def _rng(kind, seed):
    return random.Random(kind + str(seed))


def R(kind, seed, stem, mode, answer, givens, steps, **kw):
    d = dict(kind=kind, seed=seed, stem=stem, answer_mode=mode, answer=answer, givens=givens,
             reference_steps=steps, fields=None, choices=None, diagram=None, cube_data=None,
             visual_spec=None)
    d.update(kw)
    return d


def mk_choices(rng, correct, wrongs):
    items = [(correct, True)] + [(w, False) for w in wrongs]
    assert len({t for t, _ in items}) == 4
    rng.shuffle(items)
    ch = [{"label": CH[i], "text": t} for i, (t, _) in enumerate(items)]
    ans = next(CH[i] for i, (_, c) in enumerate(items) if c)
    return ch, ans


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def fm(v):
    s = "%.1f" % v
    return s[:-2] if s.endswith(".0") else s


def pa(pts):
    return " ".join(fm(x) + "," + fm(y) for x, y in pts)


def svg(body, w=600, h=380):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">'
            '<rect x="0" y="0" width="%d" height="%d" fill="#ffffff"/>%s</svg>' % (w, h, w, h, w, h, body))


def ln(x1, y1, x2, y2, c="#333", w=3, dash=None):
    d = ' stroke-dasharray="%s"' % dash if dash else ""
    return ('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s" stroke-linecap="round"%s/>'
            % (fm(x1), fm(y1), fm(x2), fm(y2), c, w, d))


def pg(pts, fill="none", c="#333", w=3, op=None):
    o = ' fill-opacity="%s"' % op if op is not None else ""
    return '<polygon points="%s" fill="%s" stroke="%s" stroke-width="%s" stroke-linejoin="round"%s/>' % (pa(pts), fill, c, w, o)


def pl(pts, c="#333", w=3):
    return ('<polyline points="%s" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="square" '
            'stroke-linejoin="miter"/>' % (pa(pts), c, w))


def ci(x, y, r, fill="#fff", c="#333", w=2):
    return '<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" stroke-width="%s"/>' % (fm(x), fm(y), fm(r), fill, c, w)


def rc(x, y, w, h, fill="none", c="#333", sw=2, op=None):
    o = ' fill-opacity="%s"' % op if op is not None else ""
    return '<rect x="%s" y="%s" width="%s" height="%s" fill="%s" stroke="%s" stroke-width="%s"%s/>' % (
        fm(x), fm(y), fm(w), fm(h), fill, c, sw, o)


def tx(x, y, s, size=22, fill="#111", anchor="middle", bold=False):
    b = ' font-weight="bold"' if bold else ""
    return ('<text x="%s" y="%s" font-size="%d" font-family="sans-serif" text-anchor="%s" fill="%s"%s>%s</text>'
            % (fm(x), fm(y + size * 0.35), size, anchor, fill, b, esc(s)))


def arrow(x1, y1, x2, y2, c="#333", w=3, head=14):
    a = math.atan2(y2 - y1, x2 - x1)
    p2 = (x2 - head * math.cos(a - 0.4), y2 - head * math.sin(a - 0.4))
    p3 = (x2 - head * math.cos(a + 0.4), y2 - head * math.sin(a + 0.4))
    return (ln(x1, y1, x2 - head * 0.6 * math.cos(a), y2 - head * 0.6 * math.sin(a), c, w)
            + pg([(x2, y2), p2, p3], c, c, 1))


def cross(o, a, b):
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def proper(p1, p2, p3, p4):
    return cross(p3, p4, p1) * cross(p3, p4, p2) < 0 and cross(p1, p2, p3) * cross(p1, p2, p4) < 0


def convex_order(pts):
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    return sorted(pts, key=lambda p: math.atan2(p[1] - cy, p[0] - cx))


def strict_convex(pts):
    n = len(pts)
    cr = [cross(pts[i], pts[(i + 1) % n], pts[(i + 2) % n]) for i in range(n)]
    return all(v > 0 for v in cr) or all(v < 0 for v in cr)


def area2(pts):
    n = len(pts)
    return abs(sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)))


def refl_line(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)
    fx, fy = a[0] + t * dx, a[1] + t * dy
    return (2 * fx - p[0], 2 * fy - p[1])


def axes_count(pts):
    P = [(Fr(x), Fr(y)) for x, y in pts]
    S = set(P)
    keys = set()
    for a, b in combinations(P, 2):
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        for u, v in ((a, b), (m, (m[0] - (b[1] - a[1]), m[1] + (b[0] - a[0])))):
            if all(refl_line(p, u, v) in S for p in P):
                A = v[1] - u[1]
                B = u[0] - v[0]
                C = -(A * u[0] + B * u[1])
                k = A if A != 0 else B
                keys.add((A / k, B / k, C / k))
    return len(keys)


def rand_points(rng, n, x0, x1, y0, y1, mind=110, th=5000):
    for t in range(40000):
        md = mind if t < 20000 else mind * 0.8
        pts = [(rng.randint(x0, x1), rng.randint(y0, y1)) for _ in range(n)]
        if all(math.dist(a, b) >= md for a, b in combinations(pts, 2)) and \
                all(abs(cross(*q)) > th for q in combinations(pts, 3)):
            return pts
    raise RuntimeError("points")


def lab_xy(p, c, d=26, w=600, h=380):
    dx, dy = p[0] - c[0], p[1] - c[1]
    n = math.hypot(dx, dy) or 1
    return (min(max(p[0] + dx / n * d, 20), w - 20), min(max(p[1] + dy / n * d, 20), h - 20))


def dots_labels(pts, names, c=(300, 190), col="#1b1b1b"):
    s = ""
    for p, n in zip(pts, names):
        s += ci(p[0], p[1], 6, col, col, 1)
        lx, ly = lab_xy(p, c)
        s += tx(lx, ly, n, 24, col, bold=True)
    return s


def pt_str(names, pts):
    return "、".join("%s(%s,%s)" % (n, p[0], p[1]) for n, p in zip(names, pts))


# ---------------- b01 ----------------
def _b01(rng, kind, seed, sub):
    for _ in range(50000):
        pts = [(rng.randint(-5, 5), rng.randint(-5, 5)) for _ in range(6)]
        if len(set(pts)) < 6 or any(math.dist(a, b) < 3 for a, b in combinations(pts, 2)):
            continue
        if any(cross(*t) == 0 for t in combinations(pts, 3)):
            continue
        break
    names = sorted(rng.sample(LET, 6))
    P = dict(zip(names, pts))
    if sub == "a":
        path = rng.sample(names, 2)
        stem = "在坐標平面上依序點選兩個端點，畫出線段 %s%s。" % tuple(path)
        cnt, g = 2, "目標：線段 %s%s（兩端點順序可顛倒）" % tuple(path)
        steps = ["線段由兩個端點決定。", "點選 %s 與 %s 即可。" % tuple(path)]
    elif sub == "b":
        path = rng.sample(names, 2)
        stem = "畫出射線 %s%s：以 %s 為端點，並通過 %s。請先點端點，再點方向點。" % (path[0], path[1], path[0], path[1])
        cnt, g = 2, "目標：射線 %s%s，端點 %s，通過 %s" % (path[0], path[1], path[0], path[1])
        steps = ["射線記為 端點＋經過點。", "先選 %s，再選 %s。" % tuple(path)]
    else:
        while True:
            q = rng.sample(names, 4)
            a, b, c, d = [P[n] for n in q]
            if not proper(a, b, c, d) and not proper(b, c, d, a):
                break
        path = q
        stem = "依序點選 %s、%s、%s、%s，畫出四邊形 %s%s%s%s。" % (q[0], q[1], q[2], q[3], q[0], q[1], q[2], q[3])
        cnt, g = 4, "目標：四邊形 %s，邊為 %s%s、%s%s、%s%s、%s%s" % (
            "".join(q), q[0], q[1], q[1], q[2], q[2], q[3], q[3], q[0])
        steps = ["依序連接四點並回到起點。", "邊不交叉，圍成簡單四邊形。"]
    geo = {"kind": {"a": "segment", "b": "ray", "c": "polygon"}[sub],
           "points": [{"label": n, "x": P[n][0], "y": P[n][1]} for n in names],
           "x_min": -6, "x_max": 6, "y_min": -6, "y_max": 6, "count": cnt}
    fields = [{"key": "path", "label": "依序點選", "mode": "point_path", "geometry": geo}]
    return R(kind, seed, stem, "multi_field", {"path": path},
             ["六點坐標：" + pt_str(names, [P[n] for n in names]), g], steps, fields=fields)


# ---------------- b02 ----------------
def k_b02a(rng, kind, seed):
    pts = rand_points(rng, 5, 80, 520, 80, 300)
    nm = rng.sample(LET, 5)
    tri = rng.sample(range(5), 3)
    sides = {frozenset(c) for c in combinations(tri, 2)}
    rest = [c for c in combinations(range(5), 2) if frozenset(c) not in sides]
    dis = rng.sample(rest, 3)
    body = ""
    for i, j in dis:
        body += ln(*pts[i], *pts[j], "#8a8a8a", 3)
    body += pg([pts[i] for i in tri], "#ffd166", "#d62828", 5, 0.7)
    body += dots_labels(pts, nm)
    tset = "".join(sorted(nm[i] for i in tri))
    allt = [c for c in combinations(range(5), 3) if set(c) != set(tri)]
    w = rng.sample(allt, 3)
    ch, ans = mk_choices(rng, "△" + tset, ["△" + "".join(sorted(nm[i] for i in c)) for c in w])
    g = ["點位置(像素)：" + pt_str(nm, pts), "黃色填色三角形的頂點：" + "、".join(sorted(nm[i] for i in tri)),
         "灰色線段：" + "、".join("%s%s" % (nm[i], nm[j]) for i, j in dis)]
    return R(kind, seed, "圖中黃色填色（紅邊）的三角形，記法為何？", "single_choice", ans, g,
             ["由三個頂點辨認三角形。", "黃色三角形頂點為 %s，記作 △%s。" % (tset, tset)],
             choices=ch, diagram=[svg(body)])


def k_b02b(rng, kind, seed):
    pts = rand_points(rng, 5, 80, 520, 80, 300)
    nm = rng.sample(LET, 5)
    pairs = list(combinations(range(5), 2))
    tg = rng.choice(pairs)
    others = [p for p in pairs if p != tg]
    drawn = rng.sample(others, 4)
    body = ""
    for i, j in drawn:
        body += ln(*pts[i], *pts[j], "#8a8a8a", 3)
    body += ln(*pts[tg[0]], *pts[tg[1]], "#e4572e", 7)
    body += dots_labels(pts, nm)
    a, b = nm[tg[0]], nm[tg[1]]
    if rng.random() < 0.5:
        a, b = b, a
    pool = list(drawn) + [p for p in others if p not in drawn]
    w = pool[:3]
    ch, ans = mk_choices(rng, "線段%s%s" % (a, b), ["線段%s%s" % (nm[i], nm[j]) for i, j in w])
    g = ["點位置(像素)：" + pt_str(nm, pts), "粗橘紅色線段端點：%s、%s" % (a, b),
         "灰色線段：" + "、".join(nm[i] + nm[j] for i, j in drawn)]
    return R(kind, seed, "圖中粗橘紅色的線段，記法為何？", "single_choice", ans, g,
             ["找出橘紅色線段的兩個端點。", "線段 %s%s 與 %s%s 相同。" % (a, b, b, a)], choices=ch, diagram=[svg(body)])


def ray_end(p, q, box=(14, 14, 586, 366)):
    dx, dy = q[0] - p[0], q[1] - p[1]
    ts = []
    if dx > 0:
        ts.append((box[2] - p[0]) / dx)
    elif dx < 0:
        ts.append((box[0] - p[0]) / dx)
    if dy > 0:
        ts.append((box[3] - p[1]) / dy)
    elif dy < 0:
        ts.append((box[1] - p[1]) / dy)
    t = min(ts)
    return (p[0] + dx * t, p[1] + dy * t)


def k_b02c(rng, kind, seed):
    nm = rng.sample(LET, 6)
    nl, nr, rn, sn, tn, un = nm
    pl_ = (rng.randint(110, 190), rng.randint(80, 120))
    pr_ = (rng.randint(380, 460), pl_[1] + rng.randint(-20, 20))
    tgt = rng.choice(["line", "ray", "seg"])
    left = rng.random() < 0.5
    r = (rng.randint(90, 150), rng.randint(205, 225))
    s = (r[0] + rng.randint(120, 200), r[1] + rng.randint(-15, 15))
    t = (rng.randint(90, 170), rng.randint(295, 315))
    u = (t[0] + rng.randint(110, 170), t[1] + rng.randint(-15, 15))
    red = "#d62828"
    body = ln(*r, *s, "#8a8a8a", 4)
    te = ray_end(t, u)
    body += ln(*t, *te, "#8a8a8a", 4) + pg([te, (te[0] - 14, te[1] - 6), (te[0] - 14, te[1] + 6)], "#8a8a8a", "#8a8a8a", 1)
    if tgt == "line":
        a, b = ray_end(pr_, pl_), ray_end(pl_, pr_)
        body += ln(*a, *b, red, 6)
        for e, o in ((a, pl_), (b, pr_)):
            ang = math.atan2(e[1] - o[1], e[0] - o[0])
            body += pg([e, (e[0] - 16 * math.cos(ang - .4), e[1] - 16 * math.sin(ang - .4)),
                        (e[0] - 16 * math.cos(ang + .4), e[1] - 16 * math.sin(ang + .4))], red, red, 1)
        ans_t = "直線%s%s" % (nl, nr)
        desc = "紅色圖形向兩端都有箭頭（無限延伸）"
    elif tgt == "ray":
        st, th = (pl_, pr_) if left else (pr_, pl_)
        e = ray_end(st, th)
        body += arrow(st[0], st[1], e[0], e[1], red, 6, 18)
        ans_t = "射線%s%s" % ((nl, nr) if left else (nr, nl))
        desc = "紅色圖形以 %s 為端點，向通過 %s 的方向延伸並有箭頭" % ((nl, nr) if left else (nr, nl))
    else:
        body += ln(*pl_, *pr_, red, 6)
        ans_t = "線段%s%s" % (nl, nr)
        desc = "紅色圖形兩端皆停在端點，沒有箭頭"
    pts = [pl_, pr_, r, s, t, u]
    for p, n in zip(pts, nm):
        body += ci(p[0], p[1], 6, "#1b1b1b", "#1b1b1b", 1) + tx(p[0], p[1] - 24, n, 24, "#1b1b1b", bold=True)
    allc = ["直線%s%s" % (nl, nr), "線段%s%s" % (nl, nr), "射線%s%s" % (nl, nr), "射線%s%s" % (nr, nl)]
    ch, ans = mk_choices(rng, ans_t, [c for c in allc if c != ans_t])
    g = ["點位置(像素)：" + pt_str(nm, pts), desc, "灰色：線段 %s%s，以及由 %s 經 %s 的射線" % (rn, sn, tn, un)]
    return R(kind, seed, "圖中紅色的圖形，記法為何？", "single_choice", ans, g,
             ["直線兩端無限延伸；射線一端固定；線段兩端固定。", "紅色圖形記作 " + ans_t + "。"],
             choices=ch, diagram=[svg(body)])


# ---------------- b03 ----------------
def k_b03(rng, kind, seed):
    nm = rng.sample(LET, 6)
    Ln, Rn = nm[:3], nm[3:]
    y1 = rng.randint(55, 85)
    y2 = y1 + rng.randint(60, 90)
    y3 = y2 + rng.randint(60, 90)
    ys = [y1, y2, y3]
    a = [rng.randint(70, 110), rng.randint(130, 190), rng.randint(60, 170)]
    Lp = [(300 - a[i], ys[i]) for i in range(3)]
    Rp = [(300 + a[i], ys[i]) for i in range(3)]
    i, j = rng.sample(range(3), 2)
    body = pg(Lp + Rp[::-1], "#dbeafe", "#243b55", 4) + ln(300, 25, 300, 355, "#d62828", 3, "10,6")
    segs = [(Lp[k], Rp[k]) for k in range(3)] + [(Lp[i], Rp[j])]
    for p, q in segs:
        body += ln(*p, *q, "#6a4c93", 3, "6,5")
    for k in range(3):
        body += ci(*Lp[k], 6, "#111", "#111", 1) + ci(*Rp[k], 6, "#111", "#111", 1)
        body += tx(Lp[k][0] - 24, Lp[k][1], Ln[k], 24, bold=True) + tx(Rp[k][0] + 24, Rp[k][1], Rn[k], 24, bold=True)
    wrong = "線段%s%s" % (Ln[i], Rn[j])
    ch, ans = mk_choices(rng, wrong, ["線段%s%s" % (Ln[k], Rn[k]) for k in range(3)])
    g = ["多邊形頂點(像素)：" + pt_str(Ln + Rn, Lp + Rp), "對稱軸：紅色虛線 x=300",
         "對稱點對：" + "、".join("%s與%s" % (Ln[k], Rn[k]) for k in range(3)),
         "紫色虛線候選線段：" + "、".join("%s%s" % (Ln[k], Rn[k]) for k in range(3)) + "、%s%s" % (Ln[i], Rn[j])]
    return R(kind, seed, "圖形對紅色虛線線對稱。下列哪一條線段「不是」被對稱軸垂直平分？", "single_choice", ans, g,
             ["對稱點的連線被對稱軸垂直平分。", "%s 與 %s 不是對稱點，故 %s 不被垂直平分。" % (Ln[i], Rn[j], wrong)],
             choices=ch, diagram=[svg(body)])


# ---------------- b04 ----------------
LCOL = ["#c0392b", "#1d6fa5", "#2a7d3f", "#8e44ad", "#b9770e", "#117a8b"]


def axis_task(rng, outline, lines, true, nsel):
    n = len(lines)
    perm = rng.sample(range(n), n)
    nm = [NAMES[perm[i]] for i in range(n)]
    body = pg(outline, "#eaf2fb", "#243b55", 4)
    for i, l in enumerate(lines):
        p, q = l["p"], l["q"]
        e0, e1 = l.get("e0", 28), l.get("e1", 28)
        d = math.dist(p, q)
        u = ((q[0] - p[0]) / d, (q[1] - p[1]) / d)
        A = (p[0] - u[0] * e0, p[1] - u[1] * e0)
        B = (q[0] + u[0] * e1, q[1] + u[1] * e1)
        body += ln(*A, *B, LCOL[i], 3, "9,6")
        lx = (A[0] - u[0] * 26, A[1] - u[1] * 26) if l["lab"] == 0 else (B[0] + u[0] * 26, B[1] + u[1] * 26)
        body += tx(min(max(lx[0], 20), 580), min(max(lx[1], 20), 360), nm[i], 24, LCOL[i], bold=True)
    if nsel == 1:
        ch = [{"label": CH[k], "text": "直線" + NAMES[k]} for k in range(n)]
        ans = CH[NAMES.index(nm[true[0]])]
    else:
        ts = frozenset(true)
        allc = [c for c in combinations(range(n), nsel) if frozenset(c) != ts]
        w = rng.sample(allc, 3)

        def t(c):
            return "、".join(sorted((nm[i] for i in c), key=NAMES.index))
        ch, ans = mk_choices(rng, t(true), [t(c) for c in w])
    g = sorted("%s：%s" % (nm[i], lines[i]["desc"]) for i in range(n))
    return svg(body), ch, ans, g


def k_b04a(rng, kind, seed):
    for _ in range(20000):
        n = rng.choice([4, 5])
        angs = sorted(rng.uniform(0, 360) for _ in range(n))
        gaps = [(angs[(i + 1) % n] - angs[i]) % 360 for i in range(n)]
        if min(gaps) < 45 or max(gaps) > 150:
            continue
        pts = [(round(300 + rng.randint(85, 160) * math.cos(math.radians(t))),
                round(190 + rng.randint(85, 160) * math.sin(math.radians(t)))) for t in angs]
        if len(set(pts)) == n and axes_count(pts) == 0:
            break
    body = pg(pts, "#fde2c8", "#243b55", 4) + "".join(ci(x, y, 6, "#111", "#111", 1) for x, y in pts)
    ch, ans = mk_choices(rng, "0條", ["1條", "2條", "4條"])
    return R(kind, seed, "下列多邊形有幾條線對稱軸？", "single_choice", ans,
             ["多邊形頂點(像素，依序)：" + "、".join("(%s,%s)" % p for p in pts), "邊長與角度皆不對稱"],
             ["逐一檢驗各條可能的對稱軸，沒有任何一條能使圖形左右重合。", "故有 0 條對稱軸。"],
             choices=ch, diagram=[svg(body)])


def k_b04b(rng, kind, seed):
    L = 2 * rng.randint(130, 160)
    h = rng.randint(140, 200)
    up = rng.random() < 0.5
    yb, ya = (300, 300 - h) if up else (80, 80 + h)
    cx = 300
    A, B, C = (cx, ya), (cx - L // 2, yb), (cx + L // 2, yb)
    M = ((A[0] + C[0]) / 2, (A[1] + C[1]) / 2)
    dx, dy = B[0] - A[0], B[1] - A[1]
    t = ((C[0] - A[0]) * dx + (C[1] - A[1]) * dy) / (dx * dx + dy * dy)
    F = (A[0] + t * dx, A[1] + t * dy)
    lines = [dict(p=A, q=(cx, yb), e0=25, e1=25, lab=1, desc="由頂點（兩等邊交點）垂直連到底邊中點的直線"),
             dict(p=B, q=M, e0=0, e1=30, lab=1, desc="由左底角連到右側腰中點的直線"),
             dict(p=C, q=F, e0=0, e1=30, lab=1, desc="由右底角垂直連到左側腰的直線"),
             dict(p=A, q=(cx - L / 4, yb), e0=25, e1=25, lab=1, desc="由頂點連到底邊左四分之一點的直線")]
    s, ch, ans, g = axis_task(rng, [A, B, C], lines, [0], 1)
    g = ["等腰三角形（兩腰相等、非正三角形），頂點(%s,%s)、底邊兩端(%s,%s)與(%s,%s)（像素）" % (A + B + C)] + g
    return R(kind, seed, "下圖為等腰三角形（兩腰等長、三邊不全相等）。哪一條直線是它的對稱軸？", "single_choice", ans, g,
             ["等腰三角形的對稱軸通過頂角並垂直平分底邊。", "只有由頂點到底邊中點的直線符合。"], choices=ch, diagram=[s])


def k_b04c(rng, kind, seed):
    w = rng.randint(240, 320)
    h = rng.randint(110, 170)
    cx, cy = 300, 190
    l, r, t, b = cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2
    lines = [dict(p=(cx, t), q=(cx, b), lab=0, desc="連接上、下兩邊中點的直線"),
             dict(p=(l, cy), q=(r, cy), lab=1, desc="連接左、右兩邊中點的直線"),
             dict(p=(l, t), q=(r, b), lab=0, desc="左上角到右下角的對角線"),
             dict(p=(r, t), q=(l, b), lab=1, desc="右上角到左下角的對角線")]
    s, ch, ans, g = axis_task(rng, [(l, t), (r, t), (r, b), (l, b)], lines, [0, 1], 2)
    g = ["長方形，寬 %s、高 %s（像素），不是正方形" % (w, h)] + g
    return R(kind, seed, "下圖為長方形（長≠寬），哪一組直線都是它的對稱軸？", "single_choice", ans, g,
             ["長方形（非正方形）有 2 條對稱軸：兩組對邊中點的連線。", "對角線不是對稱軸。"], choices=ch, diagram=[s])


def k_b04d(rng, kind, seed):
    l, r, t, b = 200, 400, 90, 290
    lines = [dict(p=(300, t), q=(300, b), lab=0, desc="連接上、下兩邊中點的直線"),
             dict(p=(l, 190), q=(r, 190), lab=0, desc="連接左、右兩邊中點的直線"),
             dict(p=(l, t), q=(r, b), lab=0, desc="左上角到右下角的對角線"),
             dict(p=(r, t), q=(l, b), lab=0, desc="右上角到左下角的對角線"),
             dict(p=(l, t), q=(r, 190), e0=0, e1=30, lab=1, desc="由左上角連到右邊中點的直線"),
             dict(p=(l, b), q=(r, 190), e0=30, e1=0, lab=0, desc="由左下角連到右邊中點的直線")]
    s, ch, ans, g = axis_task(rng, [(l, t), (r, t), (r, b), (l, b)], lines, [0, 1, 2, 3], 4)
    g = ["正方形，邊長 200（像素）"] + g
    return R(kind, seed, "下圖為正方形，哪一組直線恰為它的全部 4 條對稱軸？", "single_choice", ans, g,
             ["正方形的對稱軸：兩條對邊中點連線、兩條對角線，共 4 條。", "由頂點連到邊中點的直線不是對稱軸。"],
             choices=ch, diagram=[s])


def k_b04e(rng, kind, seed):
    cx, cy = 300, 190
    p = rng.randint(120, 160)
    q = rng.randint(70, 100)
    out = [(cx - p, cy), (cx, cy - q), (cx + p, cy), (cx, cy + q)]
    lines = [dict(p=(cx - p, cy), q=(cx + p, cy), lab=1, desc="水平方向的對角線"),
             dict(p=(cx, cy - q), q=(cx, cy + q), lab=0, desc="鉛直方向的對角線"),
             dict(p=(cx - p / 2, cy + q / 2), q=(cx + p / 2, cy - q / 2), lab=1, desc="連接右上邊與左下邊中點的直線"),
             dict(p=(cx - p / 2, cy - q / 2), q=(cx + p / 2, cy + q / 2), lab=0, desc="連接左上邊與右下邊中點的直線")]
    s, ch, ans, g = axis_task(rng, out, lines, [0, 1], 2)
    g = ["菱形，兩對角線長 %s 與 %s（像素，不相等，故不是正方形）" % (2 * p, 2 * q)] + g
    return R(kind, seed, "下圖為菱形（不是正方形），哪一組直線都是它的對稱軸？", "single_choice", ans, g,
             ["菱形的兩條對角線互相垂直平分，也是對稱軸。", "對邊中點的連線不是對稱軸（非正方形）。"],
             choices=ch, diagram=[s])


def k_b04f(rng, kind, seed):
    if rng.random() < 0.5:
        for _ in range(1000):
            w = rng.randint(200, 280)
            s = rng.choice([-1, 1]) * rng.randint(50, 90)
            h = rng.randint(110, 170)
            x0 = 300 - (w + s) // 2
            y0 = 190 - h // 2
            pts = [(x0, y0 + h), (x0 + w, y0 + h), (x0 + w + s, y0), (x0 + s, y0)]
            if axes_count(pts) == 0:
                break
        nm = "平行四邊形（不是矩形也不是菱形）"
    else:
        sg = rng.choice([1, -1])
        base = [(0, 0), (2, 0), (2, 1), (3, 1), (3, 2), (1, 2), (1, 1), (0, 1)]
        pts = [(int(300 + sg * (x - 1.5) * 80), 110 + y * 80) for x, y in base]
        assert axes_count(pts) == 0
        nm = "階梯形（由兩列方塊錯開組成）"
    body = pg(pts, "#e6f4d7", "#243b55", 4) + "".join(ci(x, y, 5, "#111", "#111", 1) for x, y in pts)
    ch, ans = mk_choices(rng, "0條", ["1條", "2條", "4條"])
    return R(kind, seed, "下列圖形有幾條線對稱軸？", "single_choice", ans,
             ["圖形：" + nm, "頂點(像素，依序)：" + "、".join("(%s,%s)" % q for q in pts)],
             ["此圖形旋轉 180° 可與自身重合，但那是點對稱。", "任何直線翻摺都無法使兩側重合，故有 0 條對稱軸。"],
             choices=ch, diagram=[svg(body)])


# ---------------- b05 ----------------
def k_b05(rng, kind, seed, axis):
    n = rng.choice([3, 4])
    sg = rng.choice([1, -1])
    if axis == "vertical":
        def side(p):
            return sg * p[0] >= 1
    else:
        def side(p):
            return sg * (p[1] - p[0]) >= 1
    for _ in range(200000):
        pts = [(rng.randint(-5, 5), rng.randint(-5, 5)) for _ in range(n)]
        if len(set(pts)) < n or not all(side(p) for p in pts):
            continue
        pts = convex_order(pts)
        if strict_convex(pts) and area2(pts) >= 8:
            break
    rf = [(-x, y) for x, y in pts] if axis == "vertical" else [(y, x) for x, y in pts]
    geo = {"kind": "polygon", "axis": axis, "original": [list(p) for p in pts],
           "x_min": -5, "x_max": 5, "y_min": -5, "y_max": 5, "count": n}
    fields = [{"key": "path", "label": "依序點選鏡射後的頂點", "mode": "grid_path", "geometry": geo}]
    ax = "y 軸（直線 x=0）" if axis == "vertical" else "直線 y=x"
    ps = "、".join("(%s,%s)" % p for p in pts)
    return R(kind, seed, "多邊形的頂點依序為 %s。畫出它對%s的線對稱圖形，並依序點選鏡射後的頂點。" % (ps, ax),
             "multi_field", {"path": [list(p) for p in rf]},
             ["原圖形頂點(依序)：" + ps, "對稱軸：" + ax, "原圖形完全位於對稱軸一側且不碰到軸"],
             ["對 x=0 鏡射：(x,y)→(-x,y)。" if axis == "vertical" else "對 y=x 鏡射：(x,y)→(y,x)。",
              "鏡射後頂點依序為 " + "、".join("(%s,%s)" % p for p in rf) + "。"], fields=fields)


# ---------------- fold (b06, m01) ----------------
def orbit(a, b):
    return sorted({(sx * p, sy * q) for sx in (1, -1) for sy in (1, -1) for p, q in ((a, b), (b, a))})


def holes_sq(x0, y0, size, holes, r=6):
    u = size / 12.0
    cx, cy = x0 + size / 2, y0 + size / 2
    s = rc(x0, y0, size, size, "#fff", "#333", 3)
    s += ln(cx, y0, cx, y0 + size, "#9ab", 2, "6,5") + ln(x0, cy, x0 + size, cy, "#9ab", 2, "6,5")
    s += ln(x0, y0 + size, x0 + size, y0, "#9ab", 2, "6,5") + ln(x0, y0, x0 + size, y0 + size, "#9ab", 2, "6,5")
    for x, y in holes:
        s += ci(cx + x * u, cy - y * u, r, "#222", "#222", 1)
    return s


def k_b06(rng, kind, seed):
    a = rng.randint(3, 5)
    b = rng.randint(1, a - 1)
    cor = orbit(a, b)
    d1 = sorted({(sx * a, sy * b) for sx in (1, -1) for sy in (1, -1)})
    d2 = sorted({(sx * b, sy * a) for sx in (1, -1) for sy in (1, -1)})
    d3 = orbit(a, rng.choice([v for v in range(1, a) if v != b]))
    rm = rng.choice(cor)
    d4 = [p for p in cor if p != rm]
    pats = [cor] + rng.sample([d1, d2, d3, d4], 3)
    assert len({tuple(p) for p in pats}) == 4
    rng.shuffle(pats)
    ans = CH[next(i for i, p in enumerate(pats) if p == cor)]
    # left reference square
    x0, y0, sz = 40, 80, 216
    u = sz / 12.0
    cx, cy = x0 + sz / 2, y0 + sz / 2
    body = rc(x0, y0, sz, sz, "#fff", "#333", 3)
    body += pg([(cx, cy), (cx + 6 * u, cy), (cx + 6 * u, cy - 6 * u)], "#ffe9a8", "#e0a800", 1, 0.8)
    body += ln(cx, y0 - 8, cx, y0 + sz, "#1d6fa5", 3, "8,6") + ln(x0, cy, x0 + sz + 8, cy, "#1d6fa5", 3, "8,6")
    body += ln(cx, cy, x0 + sz + 4, y0 - 4, "#8e44ad", 3, "8,6")
    body += tx(cx, 62, "摺1", 20, "#1d6fa5", bold=True) + tx(x0 + sz + 36, cy, "摺2", 20, "#1d6fa5", bold=True)
    body += tx(x0 + sz + 26, y0 - 20, "摺3", 20, "#8e44ad", bold=True)
    px, py = cx + a * u, cy - b * u
    body += ci(px, py, 7, "#d62828", "#d62828", 1) + tx(px + 6, py + 20, "P", 20, "#d62828", bold=True)
    body += tx(cx, 330, "陰影＝摺好後的區域", 20)
    ref = svg(body, 420, 350)
    body = ""
    for i in range(4):
        gx, gy = 30 + (i % 2) * 190, 45 + (i // 2) * 170
        body += tx(gx + 30, gy - 14, "圖 " + CH[i], 22, bold=True) + holes_sq(gx, gy, 140, pats[i])
    ch = [{"label": CH[i], "text": "圖 " + CH[i]} for i in range(4)]
    g = ["正方形範圍 -6≤x≤6，-6≤y≤6，中心為原點", "摺線依序為 x=0、y=0、y=x（摺3在第一象限內）",
         "摺好後的區域為 0≤y≤x，打洞位置 P(%s,%s)" % (a, b)]
    for i in range(4):
        g.append("圖%s 的孔洞：%s" % (CH[i], "、".join("(%s,%s)" % q for q in pats[i])))
    return R(kind, seed, "正方形紙依序沿 x=0、y=0、y=x 對摺（圖中虛線），摺好後在紅點 P 處打一個洞。展開後的孔洞圖樣是哪一個？",
             "single_choice", ans, g,
             ["P(%s,%s) 對 x=0、y=0 鏡射得 (±%s,±%s) 共 4 點。" % (a, b, a, b),
              "再對 y=x 鏡射，每點多出 (±%s,±%s)，共 8 個孔。" % (b, a)],
             choices=ch, diagram=[ref,svg(body, 420, 390)])


def k_m01(rng, kind, seed):
    tri = [(a, b) for a in range(2, 6) for b in range(1, a)]
    for _ in range(5000):
        c4 = rng.sample(tri, 4)
        if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 >= 2 for p, q in combinations(c4, 2)):
            break
    tgt = c4[0]
    order = list(range(4))
    rng.shuffle(order)
    place = {c4[k]: CH[order[k]] for k in range(4)}
    body = tx(150, 60, "展開後", 22, bold=True) + holes_sq(30, 90, 240, orbit(*tgt))
    body += tx(480, 60, "摺好後的區域", 22, bold=True)
    ox, oy, u = 370, 320, 36
    body += pg([(ox, oy), (ox + 6 * u, oy), (ox + 6 * u, oy - 6 * u)], "#fff6d5", "#333", 3)
    for (a, b), L in place.items():
        body += ci(ox + a * u, oy - b * u, 7, "#fff", "#d62828", 3) + tx(ox + a * u + 22, oy - b * u, L, 22, "#d62828", bold=True)
    ch = [{"label": CH[i], "text": "點 " + CH[i]} for i in range(4)]
    ans = place[tgt]
    g = ["正方形範圍 -6≤x≤6，-6≤y≤6", "依序沿 x=0、y=0、y=x 對摺，摺好後區域為 0≤y≤x",
         "展開後孔洞：" + "、".join("(%s,%s)" % q for q in orbit(*tgt)),
         "候選點：" + "、".join("%s(%s,%s)" % (place[c], c[0], c[1]) for c in sorted(place, key=lambda c: place[c]))]
    return R(kind, seed, "正方形紙依序沿 x=0、y=0、y=x 三條線對摺後打一個洞，展開後的孔洞如左圖。右圖三角形為摺好後的區域，哪一個點是打洞位置？",
             "single_choice", ans, g,
             ["展開圖的 8 個孔中，只有一個落在 0<y<x 的區域，就是原打洞位置 (%s,%s)。" % tgt,
              "該點在圖中標為 " + ans + "。"], choices=ch, diagram=[svg(body, 640, 380)])


# ---------------- cubes ----------------
def masks(h):
    m = {k: set() for k in VN}
    for y in range(3):
        for x in range(3):
            for z in range(1, h[y][x] + 1):
                m["front"].add((x, z - 1))
                m["back"].add((2 - x, z - 1))
                m["right"].add((y, z - 1))
                m["left"].add((2 - y, z - 1))
            if h[y][x] > 0:
                m["top"].add((x, y))
    return {k: [list(c) for c in sorted(v)] for k, v in m.items()}


def rand_heights(rng):
    while True:
        h = [[rng.choice([0, 1, 1, 2, 2, 3]) for _ in range(3)] for _ in range(3)]
        n = sum(1 for r in h for v in r if v > 0)
        if 5 <= n <= 8 and max(map(max, h)) == 3 and sum(map(sum, h)) <= 16 and all(h[y-1][x+1] <= h[y][x] for y in (1,2) for x in (0,1)):
            return h


def iso(h, marks=(), ox=120, oy=235, a=40, b=44):
    def P(x, y, z):
        return (ox + (x + y) * a, oy + (x - y) * a / 2 - z * b)
    cubes = sorted(((x, y, z) for y in range(3) for x in range(3) for z in range(h[y][x])),
                   key=lambda c: c[0] - c[1] + c[2])
    s = ""
    for x, y, z in cubes:
        s += pg([P(x, y, z + 1), P(x + 1, y, z + 1), P(x + 1, y + 1, z + 1), P(x, y + 1, z + 1)], "#f7e9b8", "#4a3b12", 2)
        s += pg([P(x, y, z), P(x + 1, y, z), P(x + 1, y, z + 1), P(x, y, z + 1)], "#e2b95a", "#4a3b12", 2)
        s += pg([P(x + 1, y, z), P(x + 1, y + 1, z), P(x + 1, y + 1, z + 1), P(x + 1, y, z + 1)], "#c08f35", "#4a3b12", 2)
    for lab, x, y, z in marks:
        px, py = P(x + .5, y + .5, z)
        s += ci(px, py, 16, "#fff", "#d62828", 3) + tx(px, py, lab, 20, "#d62828", bold=True)
    t, hd = P(1.5, -0.3, 0), P(1.5, -1.9, 0)
    s += arrow(t[0], t[1], hd[0], hd[1], "#0b6e4f", 4) + tx(hd[0] - 18, hd[1] + 20, "前", 24, "#0b6e4f", bold=True)
    return s


def maskgrid(cells, x0, y0, s=50, title="視圖"):
    o = ""
    for c, r in cells:
        o += rc(x0 + c * s, y0 + (2 - r) * s, s, s, "#4f8cc9", "none", 0)
    for i in range(4):
        o += ln(x0, y0 + i * s, x0 + 3 * s, y0 + i * s, "#333", 2) + ln(x0 + i * s, y0, x0 + i * s, y0 + 3 * s, "#333", 2)
    return o + tx(x0 + 1.5 * s, y0 - 20, title, 22, bold=True)


def hstr(h):
    return "高度矩陣 heights[y][x]（y=0為前排，x=0為左側）：" + "；".join("第%d排 %s" % (y, h[y]) for y in range(3))


def k_b07(rng, kind, seed, view):
    h = rand_heights(rng)
    m = masks(h)[view]
    note = {"front": "從前方看（下排為地面）", "right": "從右方看（前方在圖左側，下排為地面）",
            "top": "從正上方看（前方在圖下方）"}[view]
    fields = [{"key": "cells", "label": "點選有方塊的方格", "mode": "grid_fill",
               "geometry": {"width": 3, "height": 3, "view": view}}]
    cd = {"heights": h, "marked": [], "view_masks": []}
    return R(kind, seed, "如圖，由單位立方體堆成的立體，綠色箭頭「前」指出前方。請在 3×3 方格中選出%s的圖形。" % note,
             "multi_field", {"cells": m}, [hstr(h), "視角：" + note],
             ["逐欄/逐排找出該方向看得到的方塊位置。", "有方塊的方格（col,row，row 由下數起）：" + str(m)],
             fields=fields, cube_data=cd, diagram=[svg(iso(h))])


def k_b08(rng, kind, seed, pool):
    while True:
        h = rand_heights(rng)
        ms = masks(h)
        v = rng.choice(pool)
        if all(ms[v] != ms[k] for k in VN if k != v):
            break
    wr = rng.sample([k for k in VN if k != v], 3)
    ch, ans = mk_choices(rng, "從%s看" % VN[v], ["從%s看" % VN[k] for k in wr])
    body = iso(h) + maskgrid(ms[v], 400, 130)
    cd = {"heights": h, "marked": [], "view_masks": [{"label": "視圖", "cells": ms[v], "width": 3, "height": 3}]}
    return R(kind, seed, "右圖「視圖」是上方立體從某個方向正投影所看到的圖形（依實際觀察方向畫出，從上往下看時前方在圖下方）。請問是從哪個方向看？",
             "single_choice", ans, [hstr(h), "視圖有方塊的方格(col,row，row由下數起)：" + str(ms[v])],
             ["分別求出各方向的視圖。", "只有從%s看的圖形與「視圖」相同。" % VN[v]],
             choices=ch, cube_data=cd, diagram=[svg(body)])


def k_e01(rng, kind, seed):
    for _ in range(50000):
        h = rand_heights(rng)
        view = rng.choice(["front", "back", "left", "right"])
        base = masks(h)[view]
        cand = [(x, y) for y in range(3) for x in range(3) if h[y][x] >= 1 and
                all(h[yy][xx] <= h[y][x] for yy in range(3) for xx in range(3)
                    if (xx, yy) != (x, y) and xx >= x and yy <= y)]
        if len(cand) < 4:
            continue
        pick = rng.sample(cand, 4)
        res, after = [], []
        for x, y in pick:
            h2 = [r[:] for r in h]
            h2[y][x] -= 1
            mm = masks(h2)[view]
            after.append(mm)
            res.append(mm != base)
        if sum(res) == 1:
            ask, ok = "changed", res.index(True)
            break
        if sum(res) == 3:
            ask, ok = "same", res.index(False)
            break
    marks = [(CH[i], pick[i][0], pick[i][1], h[pick[i][1]][pick[i][0]]) for i in range(4)]
    vm = [{"label": "原圖", "cells": base, "width": 3, "height": 3}] + \
         [{"label": "移除" + CH[i], "cells": after[i], "width": 3, "height": 3} for i in range(4)]
    cd = {"heights": h, "marked": [{"label": CH[i], "x": pick[i][0], "y": pick[i][1], "z": h[pick[i][1]][pick[i][0]]}
                                   for i in range(4)], "view_masks": vm}
    q = "改變" if ask == "changed" else "不變"
    ch = [{"label": CH[i], "text": "方塊 " + CH[i]} for i in range(4)]
    g = [hstr(h), "A~D 各為所在直柱最上層的方塊（z＝該柱高度），頂面皆可見",
         "標示位置(x,y,z)：" + "、".join("%s(%s,%s,%s)" % (m[0], m[1], m[2], m[3]) for m in marks),
         "從%s看的原視圖：%s" % (VN[view], base)] + \
        ["移除%s後的視圖：%s" % (CH[i], after[i]) for i in range(4)]
    return R(kind, seed, "如圖，A、B、C、D 是各直柱最上層的方塊（綠色箭頭「前」指出前方）。若只移走其中一個，哪一個移走後，從%s看到的視圖會%s？"
             % (VN[view], q), "single_choice", CH[ok], g,
             ["分別移走 A~D，重新求%s視圖並與原圖比較。" % VN[view],
              "只有方塊 %s 使視圖%s。" % (CH[ok], q)],
             choices=ch, cube_data=cd, diagram=[svg(iso(h, marks))])


# ---------------- m02 ----------------
def k_m02(rng, kind, seed):
    w = rng.randint(3, 8)
    g = rng.randint(2, 8)
    h = rng.randint(3, 9)
    W = 2 * w + g
    s = min(440 / W, 190 / h)
    x0 = (600 - W * s) / 2
    yt = 70
    yb = yt + h * s
    xr = x0 + W * s
    body = rc(x0, yt, w * s, h * s, "#cfe8ff", "#243b55", 3) + rc(x0 + (w + g) * s, yt, w * s, h * s, "#cfe8ff", "#243b55", 3)
    ax = x0 + W * s / 2
    body += ln(ax, yt - 12, ax, yb + 12, "#d62828", 3, "10,6")
    gy = yt - 22
    body += ln(x0 + w * s, gy, x0 + (w + g) * s, gy, "#222", 2) + ln(x0 + w * s, gy - 7, x0 + w * s, gy + 7, "#222", 2)
    body += ln(x0 + (w + g) * s, gy - 7, x0 + (w + g) * s, gy + 7, "#222", 2) + tx(ax, gy - 18, str(g), 22, bold=True)
    wy = yb + 30
    body += ln(x0, wy, xr, wy, "#222", 2) + ln(x0, wy - 7, x0, wy + 7, "#222", 2) + ln(xr, wy - 7, xr, wy + 7, "#222", 2)
    body += tx(ax, wy + 24, str(W), 22, bold=True)
    hx = xr + 26
    body += ln(hx, yt, hx, yb, "#222", 2) + ln(hx - 7, yt, hx + 7, yt, "#222", 2) + ln(hx - 7, yb, hx + 7, yb, "#222", 2)
    body += tx(hx + 22, (yt + yb) / 2, str(h), 22, bold=True)
    area = 2 * w * h
    return R(kind, seed, "如圖，兩個全等的長方形左右對稱於紅色虛線。圖中標示：全寬 %d、兩長方形內側間距 %d、長方形高 %d（單位：公分）。求兩長方形的面積和（平方公分）。" % (W, g, h),
             "multi_field", {"value": str(area)},
             ["左右兩個全等長方形，紅色虛線為對稱軸", "全寬 %d、內側間距 %d、高 %d" % (W, g, h)],
             ["每個長方形的寬 ＝ (全寬 − 間距) ÷ 2 ＝ (%d − %d) ÷ 2 ＝ %d。" % (W, g, w),
              "面積和 ＝ 2 × %d × %d ＝ %d。" % (w, h, area)],
             fields=[{"key": "value", "label": "面積和（平方公分）", "mode": "number"}], diagram=[svg(body)])


# ---------------- l01 ----------------
def gen_chain(rng):
    while True:
        k = rng.choice([3, 4])
        ys = sorted(rng.sample(range(1, 6), k), reverse=True)
        ch = [(-rng.randint(1, 3), y) for y in ys]
        if min(x for x, _ in ch) == -3 and set(ch) != {(x, 6 - y) for x, y in ch}:
            return ch


def k_l01(rng, kind, seed):
    while True:
        cs = [gen_chain(rng) for _ in range(3)]
        if all(set(cs[i]) != set(cs[j]) for i, j in combinations(range(3), 2)):
            break

    def full(i, right):
        return [(0, 6)] + cs[i] + [(0, 0)] + right

    def good(i):
        return [(-x, y) for x, y in reversed(cs[i])]

    def bad(i):
        if rng.random() < 0.5:
            return sorted([(-x, 6 - y) for x, y in cs[i]], key=lambda p: p[1])
        j = rng.choice([k for k in range(3) if k != i])
        return good(j)
    subs = [s for r in (1, 2, 3) for s in combinations(range(3), r)]
    wsubs = rng.sample(subs, 3)
    opts = [[full(i, good(i)) for i in range(3)]]
    for s in wsubs:
        opts.append([full(i, bad(i)) if i in s else full(i, good(i)) for i in range(3)])
    order = list(range(4))
    rng.shuffle(order)
    opts = [opts[k] for k in order]
    ans = CH[order.index(0)]

    def dp(poly, x0, y0, u, fill):
        return pg([(x0 + (x + 3) * u, y0 + (6 - y) * u) for x, y in poly], fill, "#222", 2)
    body = ""
    u = 20
    for i in range(3):
        x0, y0 = 20 + i * 160, 45
        body += tx(x0 + 3 * u, 28, "卡 %d" % (i + 1), 22, bold=True)
        for k in range(7):
            body += ln(x0 + k * u, y0, x0 + k * u, y0 + 6 * u, "#ccc", 1) + ln(x0, y0 + k * u, x0 + 6 * u, y0 + k * u, "#ccc", 1)
        body += dp([(0, 6)] + cs[i] + [(0, 0)], x0, y0, u, "#9ad0f5") + ln(x0 + 3 * u, y0, x0 + 3 * u, y0 + 6 * u, "#d62828", 3, "8,5")
    body += tx(245, 188, "每列由左至右依序是卡1、卡2、卡3 的補全圖", 20)
    panels=[svg(body,500,215)]
    u2 = 19
    for r in range(4):
        body=""
        y0 = 40
        body += tx(28, y0 + 50, "圖 " + CH[r], 22, bold=True)
        for i in range(3):
            x0 = 65 + i * 142
            body += dp(opts[r][i], x0, y0, u2, "#ffd6a5") + ln(x0 + 3 * u2, y0, x0 + 3 * u2, y0 + 6 * u2, "#d62828", 2, "6,4")
        panels.append(svg(body,500,168))
    ch = [{"label": CH[i], "text": "圖 " + CH[i]} for i in range(4)]
    g = ["對稱軸為各卡片中央的紅色虛線（x=0，格子座標 x:-3~3，y:0~6）"]
    for i in range(3):
        g.append("卡%d 左半邊頂點：%s" % (i + 1, [(0, 6)] + cs[i] + [(0, 0)]))
    for r in range(4):
        g.append("圖%s 三個補全圖的頂點：%s" % (CH[r], opts[r]))
    return R(kind, seed, "三張卡片各有半個圖形，紅色虛線是鏡面。哪一列的三個補全圖，都是對應卡片對虛線的鏡射補全？",
             "single_choice", ans, g,
             ["補全圖＝半邊圖形加上它對虛線的鏡射 (x,y)→(-x,y)。", "只有圖 %s 的三個補全圖都符合。" % ans],
             choices=ch, diagram=panels)


# ---------------- l02 ----------------
GL = {
    "A": [(0, 6), (2, 0), (4, 6)], "H": [(0, 0), (0, 6)], "I": [(2, 0), (2, 6)], "M": [(0, 6), (0, 0), (2, 3.5), (4, 0), (4, 6)],
    "T": [(0, 0), (4, 0)], "U": [(0, 0), (0, 5), (1, 6), (3, 6), (4, 5), (4, 0)], "V": [(0, 0), (2, 6), (4, 0)],
    "W": [(0, 0), (1, 6), (2, 2.5), (3, 6), (4, 0)], "X": [(0, 0), (4, 6)], "Y": [(0, 0), (2, 3), (4, 0)],
    "F": [(0, 6), (0, 0), (4, 0)], "G": [(4, 1), (3, 0), (1, 0), (0, 1), (0, 5), (1, 6), (4, 6), (4, 3), (2, 3)],
    "L": [(0, 0), (0, 6), (4, 6)], "R": [(0, 6), (0, 0), (3, 0), (4, 1), (4, 2), (3, 3), (0, 3)],
    "Z": [(0, 0), (4, 0), (0, 6), (4, 6)], "P": [(0, 6), (0, 0), (3, 0), (4, 1), (4, 2), (3, 3), (0, 3)],
    "J": [(4, 0), (4, 5), (3, 6), (1, 6), (0, 5)], "O": None,
}
EXTRA = {"A": [[(0.67, 4), (3.33, 4)]], "H": [[(4, 0), (4, 6)], [(0, 3), (4, 3)]],
         "I": [[(0.8, 0), (3.2, 0)], [(0.8, 6), (3.2, 6)]], "T": [[(2, 0), (2, 6)]], "X": [[(4, 0), (0, 6)]],
         "Y": [[(2, 3), (2, 6)]], "F": [[(0, 3), (3, 3)]], "R": [[(0, 3), (4, 6)]]}
OCT = [(1, 0), (3, 0), (4, 1), (4, 5), (3, 6), (1, 6), (0, 5), (0, 1)]
SYM = "AHIMOTUVWXY"
ASYM = "FGLRZPJ"
WORDS = ["MATH", "WHAT", "MIX", "TAX", "HAT", "YAM", "AIM", "TOY", "OUT", "WAX", "VAT", "HAM", "MAT", "WHY", "WAY", "MAX", "HIT"]


def glyph(ch, x0, y0, s=12):
    def tr(p):
        return (x0 + p[0] * s, y0 + p[1] * s)
    if ch == "O":
        return pg([tr(p) for p in OCT], "none", "#1b2a49", 8)
    o = pl([tr(p) for p in GL[ch]], "#1b2a49", 8)
    for st in EXTRA.get(ch, []):
        o += pl([tr(p) for p in st], "#1b2a49", 8)
    return o


def k_l02(rng, kind, seed):
    while True:
        word = rng.choice(WORDS)
        na = rng.choice([2, 3])
        tot = len(word) + na
        if tot > 7:
            continue
        asl = rng.sample(ASYM, na)
        pos = set(rng.sample(range(tot), na))
        letters, flags = [], []
        wi = ai = 0
        for i in range(tot):
            if i in pos:
                letters.append(asl[ai])
                flags.append(False)
                ai += 1
            else:
                letters.append(word[wi])
                flags.append(True)
                wi += 1
        si = [i for i, f in enumerate(flags) if f]
        ai_ = [i for i, f in enumerate(flags) if not f]

        def join(keep):
            return "".join(letters[i] for i in range(tot) if i in keep)
        cor = join(set(si))
        d = [join(set(si) | {ai_[0]}), join(set(si) | {ai_[-1]}), join(set(si) - {si[len(si) // 2]})]
        if len({cor, *d}) == 4:
            break
    ch, ans = mk_choices(rng, cor, d)
    xs = (600 - ((tot - 1) * 70 + 48)) / 2
    body = tx(300, 90, "字母列（方塊字型）", 22, bold=True)
    for i, c in enumerate(letters):
        body += glyph(c, xs + i * 70, 150)
    g = ["字母由左至右：" + " ".join(letters), "每個字母畫在 4×6 的方格內（筆畫座標，y向下）"]
    for c in sorted(set(letters)):
        if c == "O":
            g.append("O：封閉八邊形 " + str(OCT))
        else:
            g.append("%s：折線 %s%s" % (c, GL[c], (" 另有 " + str(EXTRA[c])) if c in EXTRA else ""))
    return R(kind, seed, "上列字母由左至右排列。刪去「不是線對稱圖形」的字母後，剩下的字母依序組成哪一個單字？", "single_choice", ans, g,
             ["線對稱的字母：A、H、I、M、O、T、U、V、W、X、Y；非線對稱：F、G、L、R、Z、P、J。",
              "刪去 %s 後剩下 %s。" % ("、".join(letters[i] for i in ai_), cor)], choices=ch, diagram=[svg(body)])


# ---------------- l03 ----------------
PAL = ["#e07a5f", "#3d85c6", "#6a994e", "#f2b134", "#8e7dbe", "#c0568b"]
AXN = {"v": "x=0", "h": "y=0", "d": "y=x", "e": "y=-x"}


def refl(p, ax):
    x, y = p
    return {"v": (-x, y), "h": (x, -y), "d": (y, x), "e": (-y, -x)}[ax]


def canon(poly, col):
    n = len(poly)
    best = None
    for seq in (poly, poly[::-1]):
        for i in range(n):
            t = tuple(seq[i:] + seq[:i])
            if best is None or t < best:
                best = t
    return (col, best)


def sig(polys, ax=None):
    return sorted(canon([refl(p, ax) if ax else p for p in poly], col) for poly, col in polys)


def emb_axes(polys):
    s0 = sig(polys)
    return [ax for ax in "vhde" if sig(polys, ax) == s0]


def side_ok(p, ax):
    return p[0] >= 8 if ax == "v" else (p[1] >= 8 if ax == "h" else p[0] - p[1] >= 10)


def half_poly(rng, ax):
    for _ in range(500):
        m = rng.choice([3, 4])
        pts = [(rng.randint(-52, 52), rng.randint(-52, 52)) for _ in range(m)]
        if len(set(pts)) < m or not all(side_ok(p, ax) for p in pts):
            continue
        pts = convex_order(pts)
        if strict_convex(pts) and area2(pts) >= 1600:
            return pts
    return None


def make_emb(rng, sym):
    while True:
        ax = rng.choice("vhd")
        npairs = 1
        cols = rng.sample(PAL, npairs + 1)
        polys = []
        okk = True
        for k in range(npairs):
            hp = half_poly(rng, ax)
            if hp is None:
                okk = False
                break
            polys.append((hp, cols[k]))
            polys.append(([refl(p, ax) for p in hp], cols[k]))
        if not okk:
            continue
        if False:
            c = rng.choice([[(0, -20), (20, 0), (0, 20), (-20, 0)], [(-15, -15), (15, -15), (15, 15), (-15, 15)]])
            polys.append((c, cols[-1]))
        if not sym:
            i = 1
            poly, col = polys[i]
            if False:
                poly = [(poly[0][0] + 8, poly[0][1] - 6)] + poly[1:]
            else:
                col = rng.choice([c for c in PAL if c != col])
            polys[i] = (poly, col)
        if (len(emb_axes(polys)) > 0) == sym:
            return polys


def k_l03(rng, kind, seed):
    while True:
        ns = rng.randint(4, 6)
        flags = [True] * ns + [False] * (9 - ns)
        rng.shuffle(flags)
        embs = [make_emb(rng, f) for f in flags]
        seq = rng.sample(range(1, 10), 5)
        bits = [flags[i - 1] for i in seq]
        if 1 <= sum(bits) <= 4:
            break
    code = "".join("○" if b else "×" for b in bits)
    wrongs = []
    for k in rng.sample(range(5), 3):
        bb = bits[:]
        bb[k] = not bb[k]
        wrongs.append("".join("○" if b else "×" for b in bb))
    ch, ans = mk_choices(rng, code, wrongs)
    body = ""
    for i, polys in enumerate(embs):
        x0, y0 = 20 + (i % 3) * 200, 20 + (i // 3) * 200
        ex, ey = x0 + 95, y0 + 100
        body += rc(x0, y0, 190, 190, "#fafafa", "#999", 2) + tx(x0 + 20, y0 + 22, str(i + 1), 22, "#222", bold=True)
        for poly, col in polys:
            body += pg([(ex + x, ey + y) for x, y in poly], col, "#333", 2, 0.9)
    g = ["九個徽章為 3×3 排列，編號 1~9 由左到右、由上到下", "檢查順序：" + "、".join(map(str, seq)),
         "圖面座標以徽章中心為原點，x向右、y向下"]
    for i, polys in enumerate(embs):
        ax = emb_axes(polys)
        g.append("徽章%d：%s；對稱軸：%s" % (i + 1, "；".join("%s %s" % (c, [tuple(p) for p in poly]) for poly, c in polys),
                                         "、".join(AXN[a] for a in ax) if ax else "無"))
    return R(kind, seed, "圖中九個徽章為原創幾何圖案。依序檢查 %s 號徽章：有線對稱者記「○」，沒有者記「×」。哪一個代碼正確？"
             % "、".join(map(str, seq)), "single_choice", ans, g,
             ["用翻摺檢查每個徽章是否有對稱軸（形狀與顏色都要重合）。", "依序得到 " + code + "。"],
             choices=ch, diagram=[svg(body, 640, 640)])


# ---------------- registry ----------------
GEN = {
    "61_b01a": lambda r, k, s: _b01(r, k, s, "a"),
    "61_b01b": lambda r, k, s: _b01(r, k, s, "b"),
    "61_b01c": lambda r, k, s: _b01(r, k, s, "c"),
    "61_b02a": k_b02a, "61_b02b": k_b02b, "61_b02c": k_b02c,
    "61_b03": k_b03,
    "61_b04a": k_b04a, "61_b04b": k_b04b, "61_b04c": k_b04c,
    "61_b04d": k_b04d, "61_b04e": k_b04e, "61_b04f": k_b04f,
    "61_b05a": lambda r, k, s: k_b05(r, k, s, "vertical"),
    "61_b05b": lambda r, k, s: k_b05(r, k, s, "diagonal"),
    "61_b06": k_b06,
    "61_b07a": lambda r, k, s: k_b07(r, k, s, "front"),
    "61_b07b": lambda r, k, s: k_b07(r, k, s, "right"),
    "61_b07c": lambda r, k, s: k_b07(r, k, s, "top"),
    "61_b08a": lambda r, k, s: k_b08(r, k, s, ["front", "back", "top"]),
    "61_b08b": lambda r, k, s: k_b08(r, k, s, ["left", "right"]),
    "61_m01": k_m01, "61_m02": k_m02,
    "ch6_e01": k_e01, "ch6_l01": k_l01, "ch6_l02": k_l02, "ch6_l03": k_l03,
}
KINDS = list(GEN)


def generate(kind, seed):
    if kind not in GEN:
        raise ValueError("unknown kind: %s" % kind)
    return GEN[kind](_rng(kind, seed), kind, seed)