import hashlib
from fractions import Fraction
from random import Random

# ---------------------------------------------------------------- helpers

def _rng(kind, seed):
    h = hashlib.sha256(("%s|%s" % (kind, int(seed))).encode("utf-8")).digest()
    return Random(int.from_bytes(h[:8], "big"))


def F(x):
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def pt(x, y):
    return "(%s, %s)" % (F(x), F(y))


def _sgn(v):
    return (v > 0) - (v < 0)


def _sn(n):
    return "+%d" % n if n >= 0 else "-%d" % (-n)


def _aff(p, v, q):
    s = ("-" if p < 0 else "") + (str(abs(p)) if abs(p) != 1 else "") + v
    if q > 0:
        s += "+%d" % q
    elif q < 0:
        s += "-%d" % (-q)
    return s


QUADS = ["第一象限", "第二象限", "第三象限", "第四象限"]
QSIGN = [(1, 1), (-1, 1), (-1, -1), (1, -1)]
YN = [{"label": "A", "text": "正確"}, {"label": "B", "text": "錯誤"}]


def _quad(sx, sy):
    return QUADS[QSIGN.index((sx, sy))]


def _num(key, label):
    return {"key": key, "label": label, "mode": "numeric"}


def _sel(key, label, vals):
    return {"key": key, "label": label, "mode": "select",
            "choices": [{"label": v, "value": v} for v in vals]}


def _abc(texts):
    return [{"label": "ABCD"[i], "text": t} for i, t in enumerate(texts)]


def _res(kind, seed, stem, mode, answer, givens, steps, fields=None, choices=None,
         table_data=None, visual_spec=None):
    return dict(kind=kind, seed=seed, stem=stem, answer_mode=mode, answer=answer,
                givens=givens, reference_steps=steps, fields=fields, choices=choices,
                table_data=table_data, visual_spec=visual_spec)


def _plane(points, xr=(-6, 6), yr=(-6, 6), lines=None, axes=True):
    xr = [int(xr[0]), int(xr[1])]
    yr = [int(yr[0]), int(yr[1])]
    return {
        "kind": "coordinate_plane", "render_required": True, "point_only_question": True,
        "scale_mode": "cartesian_equal_units", "x_range": xr, "y_range": yr,
        "axis_range": {"x_min": xr[0], "x_max": xr[1], "y_min": yr[0], "y_max": yr[1]},
        "points": [{"x": int(p[0]), "y": int(p[1]), "label": p[2]} for p in points],
        "lines": lines or [], "show_grid": True, "show_cartesian_axes": axes,
    }


def _sep(pts):
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            if (pts[i][0] - pts[j][0]) ** 2 + (pts[i][1] - pts[j][1]) ** 2 < 2:
                return False
    return True


def _walk(x, y):
    parts = []
    if x:
        parts.append(("向右" if x > 0 else "向左") + "%d格" % abs(x))
    if y:
        parts.append(("向上" if y > 0 else "向下") + "%d格" % abs(y))
    return "從原點" + "，再".join(parts)


def _rat(r):
    if r.random() < 0.5:
        return Fraction(r.choice([-1, 1]) * r.randint(1, 9))
    d = r.choice([2, 3, 4, 5])
    while True:
        n = r.randint(1, 11)
        if n % d:
            break
    return Fraction(r.choice([-1, 1]) * n, d)


# ---------------------------------------------------------------- 21_b01

def g_b01a(kind, seed):
    r = _rng(kind, seed)
    pts = [(sx * r.randint(1, 5), sy * r.randint(1, 5)) for sx, sy in QSIGN]
    labels = list("ABCD")
    r.shuffle(labels)
    P = dict(zip(labels, pts))
    fields, ans = [], {}
    for L in "ABCD":
        fields.append(_num(L + "_x", "點 %s 的橫坐標 x" % L))
        fields.append(_num(L + "_y", "點 %s 的縱坐標 y" % L))
        ans[L + "_x"] = F(P[L][0])
        ans[L + "_y"] = F(P[L][1])
    vis = _plane([(P[L][0], P[L][1], L) for L in "ABCD"])
    stem = "下圖的方格每格為 1 單位。請讀出點 A、B、C、D 的坐標，分別填入橫坐標與縱坐標。"
    steps = ["先看點在 y 軸的左側或右側，數出橫坐標。", "再看點在 x 軸的上方或下方，數出縱坐標。"] + \
            ["點 %s 的坐標是 %s。" % (L, pt(*P[L])) for L in "ABCD"]
    return _res(kind, seed, stem, "multi_field", ans,
                {"points": {L: list(P[L]) for L in "ABCD"}}, steps, fields=fields, visual_spec=vis)


def _plot_select(kind, seed, r, target, dists, tdesc):
    cands = [target] + dists
    assert len(set(cands)) == 4 and _sep(cands)
    order = cands[:]
    r.shuffle(order)
    pts = [(p[0], p[1], "ABCD"[i]) for i, p in enumerate(order)]
    ans = "ABCD"[order.index(target)]
    stem = "已知點 P 的坐標為 %s（%s）。下圖中，點 A、B、C、D 哪一個是點 P？" % (pt(*target), tdesc)
    choices = _abc(["點 %s" % c for c in "ABCD"])
    steps = ["點 P 的位置：%s。" % _walk(*target),
             "對照圖中四個點，只有一個點的橫、縱坐標都相符。",
             "答案是點 %s。" % ans]
    givens = {"target": list(target), "candidates": {"ABCD"[i]: list(p) for i, p in enumerate(order)}}
    return _res(kind, seed, stem, "single_choice", ans, givens, steps, choices=choices,
                visual_spec=_plane(pts))


def g_b01b1(kind, seed):
    r = _rng(kind, seed)
    while True:
        x = r.choice([-1, 1]) * r.randint(2, 5)
        y2 = r.choice([-1, 1]) * r.randint(2, 4)
        t = (x, 0)
        d = [(0, x), (-x, 0), (x, y2)]
        if len(set([t] + d)) == 4 and _sep([t] + d):
            break
    return _plot_select(kind, seed, r, t, d, "此點在 x 軸上")


def g_b01b2(kind, seed):
    r = _rng(kind, seed)
    while True:
        a, b = r.randint(1, 5), r.randint(1, 5)
        if a != b:
            break
    t = (-a, -b)
    d = [(a, -b), (-a, b), (-b, -a)]
    return _plot_select(kind, seed, r, t, d, "兩個坐標都是負數")


def g_b01b3(kind, seed):
    r = _rng(kind, seed)
    while True:
        a, b = r.randint(1, 5), r.randint(1, 5)
        if a != b:
            break
    t = (a, b)
    d = [(b, a), (-a, b), (a, -b)]
    return _plot_select(kind, seed, r, t, d, "兩個坐標都是正數")


def g_b01b4(kind, seed):
    r = _rng(kind, seed)
    while True:
        a, b = r.randint(1, 5), r.randint(1, 5)
        if a != b:
            break
    s = r.choice([1, -1])
    x, y = s * a, -s * b
    t = (x, y)
    d = [(-x, y), (x, -y), (y, x)]
    return _plot_select(kind, seed, r, t, d, "兩個坐標一正一負")


# ---------------------------------------------------------------- 21_b02

def _xy_fields(name="Q"):
    return [_num("x", "點 %s 的橫坐標 x" % name), _num("y", "點 %s 的縱坐標 y" % name)]


def g_b02a(kind, seed):
    r = _rng(kind, seed)
    a, b = r.randint(-5, 5), r.randint(-5, 5)
    k = r.randint(1, 6)
    s = r.choice([1, -1])
    qx, qy = a + s * k, b
    d = "右" if s > 0 else "左"
    stem = "點 P%s 向%s平移 %d 單位後得到點 Q，求點 Q 的坐標。" % (pt(a, b), d, k)
    steps = ["水平移動只改變橫坐標，縱坐標不變。",
             "向右加、向左減：橫坐標 %d %s %d = %d。" % (a, "+" if s > 0 else "-", k, qx),
             "縱坐標仍是 %d，所以 Q%s。" % (b, pt(qx, qy))]
    return _res(kind, seed, stem, "multi_field", {"x": F(qx), "y": F(qy)},
                {"P": [a, b], "direction": d, "distance": k}, steps, fields=_xy_fields())


def g_b02b(kind, seed):
    r = _rng(kind, seed)
    a, b = r.randint(-5, 5), r.randint(-5, 5)
    k = r.randint(1, 6)
    s = r.choice([1, -1])
    qx, qy = a, b + s * k
    d = "上" if s > 0 else "下"
    stem = "點 P%s 向%s平移 %d 單位後得到點 Q，求點 Q 的坐標。" % (pt(a, b), d, k)
    steps = ["鉛直移動只改變縱坐標，橫坐標不變。",
             "向上加、向下減：縱坐標 %d %s %d = %d。" % (b, "+" if s > 0 else "-", k, qy),
             "橫坐標仍是 %d，所以 Q%s。" % (a, pt(qx, qy))]
    return _res(kind, seed, stem, "multi_field", {"x": F(qx), "y": F(qy)},
                {"P": [a, b], "direction": d, "distance": k}, steps, fields=_xy_fields())


def g_b02c(kind, seed):
    r = _rng(kind, seed)
    x1, y1 = r.randint(-6, 6), r.randint(-6, 6)
    h, v = r.randint(1, 8), r.randint(1, 8)
    sh, sv = r.choice([1, -1]), r.choice([1, -1])
    x2, y2 = x1 + sh * h, y1 + sv * v
    hd = "右" if sh > 0 else "左"
    vd = "上" if sv > 0 else "下"
    stem = "點 P%s 向%s平移 h 單位、再向%s平移 v 單位後，得到點 Q%s（h、v 皆為正數）。求 h 與 v。" % (
        pt(x1, y1), hd, vd, pt(x2, y2))
    steps = ["橫坐標由 %d 變成 %d，差的絕對值是 h。" % (x1, x2),
             "h = |%d - %d| = %d。" % (x2, x1, h),
             "縱坐標由 %d 變成 %d，v = |%d - %d| = %d。" % (y1, y2, y2, y1, v)]
    return _res(kind, seed, stem, "multi_field", {"h": F(h), "v": F(v)},
                {"P": [x1, y1], "Q": [x2, y2], "h_dir": hd, "v_dir": vd}, steps,
                fields=[_num("h", "水平平移距離 h"), _num("v", "鉛直平移距離 v")])


# ---------------------------------------------------------------- 21_b03

def g_b03(kind, seed):
    r = _rng(kind, seed)
    while True:
        def nz():
            return abs(_rat(r)) * r.choice([-1, 1])
        raw = []
        for sx, sy in QSIGN:
            raw.append(((abs(_rat(r)) * sx), (abs(_rat(r)) * sy), _quad(sx, sy)))
        raw.append((_rat(r), Fraction(0), "x軸上"))
        raw.append((Fraction(0), _rat(r), "y軸上"))
        if len(set((p[0], p[1]) for p in raw)) == 6:
            break
    r.shuffle(raw)
    names = "ABCDEF"
    vals = QUADS + ["x軸上", "y軸上"]
    fields = [_sel(names[i], "點 %s 的位置" % names[i], vals) for i in range(6)]
    ans = {names[i]: raw[i][2] for i in range(6)}
    table = {"headers": ["點", "坐標"],
             "rows": [[names[i], pt(raw[i][0], raw[i][1])] for i in range(6)]}
    stem = "下表列出六個點的坐標。請判斷每一點在 x 軸上、y 軸上，或在哪一個象限。"
    steps = ["縱坐標為 0 的點在 x 軸上；橫坐標為 0 的點在 y 軸上，軸上的點不屬於任何象限。",
             "其他點看（橫, 縱）的正負：(+,+) 第一、(-,+) 第二、(-,-) 第三、(+,-) 第四象限。"] + \
            ["點 %s %s：%s。" % (names[i], pt(raw[i][0], raw[i][1]), raw[i][2]) for i in range(6)]
    return _res(kind, seed, stem, "multi_field", ans,
                {"points": {names[i]: [F(raw[i][0]), F(raw[i][1])] for i in range(6)}},
                steps, fields=fields, table_data=table)


# ---------------------------------------------------------------- 21_b04

def g_b04(kind, seed):
    r = _rng(kind, seed)
    var = r.randint(0, 1)
    qi = r.choice([1, 2]) if var == 0 else r.choice([2, 3])
    sx, sy = QSIGN[qi]
    sd = sy if var == 0 else sx           # sign of a-b
    sp = sx if var == 0 else sy           # sign of ab
    assert sp == -1
    sa, sb = (1, -1) if sd > 0 else (-1, 1)
    combos = [(1, -1), (-1, 1), (1, 1), (-1, -1)]
    r.shuffle(combos)

    def txt(c):
        return "a %s 0 且 b %s 0" % (">" if c[0] > 0 else "<", ">" if c[1] > 0 else "<")
    pdesc = "(ab, a-b)" if var == 0 else "(a-b, ab)"
    stem = "已知 a、b 皆不為 0，且點 %s 在%s，則下列何者正確？" % (pdesc, QUADS[qi])
    ans = "ABCD"[combos.index((sa, sb))]
    steps = ["ab 的符號由所在象限決定，得 ab < 0，所以 a、b 異號。",
             "異號時，a - b 的符號就是 a 的符號（正減負為正，負減正為負）。",
             "點在%s，所以 a - b %s 0，得 a %s 0、b %s 0。" % (
                 QUADS[qi], ">" if sd > 0 else "<", ">" if sa > 0 else "<", ">" if sb > 0 else "<")]
    return _res(kind, seed, stem, "single_choice", ans,
                {"point_form": pdesc, "quadrant": QUADS[qi], "options": [txt(c) for c in combos],
                 "correct_signs": [sa, sb]}, steps, choices=_abc([txt(c) for c in combos]))


# ---------------------------------------------------------------- 21_b05 / ch2_k02

def _pool(m, n):
    return [
        (m, lambda a, b: a), (n, lambda a, b: b),
        ("-" + m, lambda a, b: -a), ("-" + n, lambda a, b: -b),
        (m + n, lambda a, b: a * b),
        (m + "/" + n, lambda a, b: a * b), (n + "/" + m, lambda a, b: a * b),
        ("|" + m + "|", lambda a, b: 1), ("|" + n + "|", lambda a, b: 1),
        (m + "²", lambda a, b: 1), (n + "²", lambda a, b: 1),
        (m + "³", lambda a, b: a), (n + "³", lambda a, b: b),
        ("-" + m + "²", lambda a, b: -1),
        (m + "²" + n, lambda a, b: b), (m + n + "²", lambda a, b: a),
        (m + "+" + n, lambda a, b: a if a == b else None),
        ("-(" + m + "+" + n + ")", lambda a, b: -a if a == b else None),
        (m + "-" + n, lambda a, b: a if a != b else None),
        (n + "-" + m, lambda a, b: b if a != b else None),
    ]


def _derived_points(r, m, n, sm, sn, count, need_quads):
    det = [(t, f(sm, sn)) for t, f in _pool(m, n) if f(sm, sn) is not None]
    for _ in range(300):
        pairs, keys = [], set()
        guard = 0
        while len(pairs) < count and guard < 500:
            guard += 1
            tx, ty = r.sample(det, 2)
            k = (tx[0], ty[0])
            if k in keys or k == (m, n):
                continue
            keys.add(k)
            pairs.append((tx, ty))
        if len(pairs) == count and len(set(_quad(a[1], b[1]) for a, b in pairs)) >= need_quads:
            return pairs
    return pairs


def g_b05(kind, seed):
    r = _rng(kind, seed)
    qi = r.randint(0, 3)
    sm, sn = QSIGN[qi]
    pairs = _derived_points(r, "m", "n", sm, sn, 6, 3)
    fields, ans, texts = [], {}, []
    for i, (tx, ty) in enumerate(pairs):
        t = "(%s, %s)" % (tx[0], ty[0])
        texts.append(t)
        fields.append(_sel("Q%d" % (i + 1), "點 %s" % t, QUADS))
        ans["Q%d" % (i + 1)] = _quad(tx[1], ty[1])
    stem = "已知點 (m, n) 在%s（m、n 皆不為 0）。判斷下列各點分別在第幾象限。" % QUADS[qi]
    steps = ["點 (m, n) 在%s，所以 m %s 0、n %s 0。" % (QUADS[qi], ">" if sm > 0 else "<", ">" if sn > 0 else "<"),
             "依乘除同號為正、異號為負，偶次方與絕對值為正，奇次方保持原符號，判斷各坐標的正負。"] + \
            ["%s：%s。" % (texts[i], ans["Q%d" % (i + 1)]) for i in range(6)]
    return _res(kind, seed, stem, "multi_field", ans,
                {"quadrant_mn": QUADS[qi], "sign_m": sm, "sign_n": sn, "points": texts},
                steps, fields=fields)


def g_k02(kind, seed):
    r = _rng(kind, seed)
    qi = r.choice([1, 2])
    sa, sb = (1, -1) if qi == 1 else (-1, 1)
    pairs = _derived_points(r, "a", "b", sa, sb, 2, 1)
    fields, ans, texts = [], {}, []
    for i, (tx, ty) in enumerate(pairs):
        t = "(%s, %s)" % (tx[0], ty[0])
        texts.append(t)
        fields.append(_sel("Q%d" % (i + 1), "點 %s" % t, QUADS))
        ans["Q%d" % (i + 1)] = _quad(tx[1], ty[1])
    stem = "已知 a、b 皆不為 0，且點 (b/a, a-b) 在%s。判斷下列兩點分別在第幾象限。" % QUADS[qi]
    steps = ["b/a < 0，所以 a、b 異號。",
             "異號時 a - b 的符號與 a 相同；點在%s，a - b %s 0，所以 a %s 0、b %s 0。" % (
                 QUADS[qi], ">" if qi == 1 else "<", ">" if sa > 0 else "<", ">" if sb > 0 else "<")] + \
            ["%s：%s。" % (texts[i], ans["Q%d" % (i + 1)]) for i in range(2)]
    return _res(kind, seed, stem, "multi_field", ans,
                {"quadrant": QUADS[qi], "sign_a": sa, "sign_b": sb, "points": texts},
                steps, fields=fields)


# ---------------------------------------------------------------- 21_m01

def g_m01(kind, seed):
    r = _rng(kind, seed)
    p = r.choice([1, 2, 3, -1, -2])
    rr = r.choice([1, 2, 3, -1, -2])
    x, y = r.randint(-4, 4), r.randint(-4, 4)
    q, s = r.randint(-5, 5), r.randint(-5, 5)
    dx = r.choice([-1, 1]) * r.randint(1, 5)
    dy = r.choice([-1, 1]) * r.randint(1, 5)
    bx, by = p * x + q + dx, rr * y + s + dy
    cx, cy, ctext = r.choice([(1, 1, "x + y"), (1, -1, "x - y"), (2, 1, "2x + y"), (1, 2, "x + 2y")])
    ax_, ay_ = _aff(p, "x", q), _aff(rr, "y", s)
    hd = "右" if dx > 0 else "左"
    vd = "上" if dy > 0 else "下"
    stem = "已知點 A(%s, %s)、點 B%s。將 A 向%s平移 %d 單位、再向%s平移 %d 單位後，與 B 重合。求 %s 的值。" % (
        ax_, ay_, pt(bx, by), hd, abs(dx), vd, abs(dy), ctext)
    xs = Fraction(bx - q - dx, p)
    ys = Fraction(by - s - dy, rr)
    ans = cx * xs + cy * ys
    steps = ["平移後 A 的坐標為 (%s, %s)。" % (_aff(p, "x", q + dx), _aff(rr, "y", s + dy)),
             "與 B 重合：%s = %d，%s = %d。" % (_aff(p, "x", q + dx), bx, _aff(rr, "y", s + dy), by),
             "解得 x = %s，y = %s。" % (F(xs), F(ys)),
             "%s = %s。" % (ctext, F(ans))]
    return _res(kind, seed, stem, "multi_field", {"value": F(ans)},
                {"A": [ax_, ay_], "B": [bx, by], "move": [dx, dy], "x": F(xs), "y": F(ys),
                 "combo": ctext}, steps, fields=[_num("value", ctext + " 的值")])


# ---------------------------------------------------------------- 21_m02

def g_m02(kind, seed):
    r = _rng(kind, seed)
    nzs = [-3, -2, -1, 1, 2, 3]
    while True:
        p, q = r.choice(nzs), r.choice(nzs)
        u, v = (p, q), (-q, p)
        P = (r.randint(-5, 5), r.randint(-5, 5))
        du = P[0] * u[0] + P[1] * u[1]
        dv = P[0] * v[0] + P[1] * v[1]
        pts = [(0, 0), u, v, P]
        if du != 0 and dv != 0 and len(set(pts)) == 4 and _sep(pts):
            break
    qd = _quad(_sgn(du), _sgn(dv))
    lines = [{"through_points": [[0, 0], [u[0], u[1]]], "extend": False, "color": "#d62728"},
             {"through_points": [[0, 0], [v[0], v[1]]], "extend": False, "color": "#1f77b4"}]
    vis = _plane([(0, 0, "O"), (u[0], u[1], "M"), (v[0], v[1], "N"), (P[0], P[1], "P")],
                 lines=lines, axes=False)
    stem = ("圖中沒有畫出原本的 x 軸與 y 軸。以點 O 為原點，射線 OM 的方向為新橫軸的正方向，"
            "射線 ON 的方向為新縱軸的正方向（兩射線互相垂直）。點 P 在這個新坐標系中位於哪一個象限？")
    steps=["把 OM、ON 延伸成兩條互相垂直的坐標軸。","觀察 P 相對於兩軸的位置：新橫坐標為%s，新縱坐標為%s。"%("正" if du>0 else "負","正" if dv>0 else "負"),"所以 P 在"+qd+"。"]
    ans = "ABCD"[QUADS.index(qd)]
    return _res(kind, seed, stem, "single_choice", ans,
                {"O": [0, 0], "M": list(u), "N": list(v), "P": list(P), "dot_OM": du, "dot_ON": dv,
                 "options": QUADS}, steps, choices=_abc(QUADS), visual_spec=vis)


# ---------------------------------------------------------------- ch2_c

def _yn(kind, seed, stem, truth, givens, steps):
    return _res(kind, seed, stem, "single_choice", "A" if truth else "B", givens, steps,
                choices=[dict(c) for c in YN])


def g_c01(kind, seed):
    r = _rng(kind, seed)
    while True:
        a, b = r.randint(-9, 9), r.randint(-9, 9)
        if a != b:
            break
    truth = r.random() < 0.5
    T = [
        "點 P%s 的橫坐標是 %d，縱坐標是 %d。" % (pt(a, b), a, b),
        "點 %s 與點 %s 是不同的點。" % (pt(a, b), pt(b, a)),
        "寫點的坐標時，先寫橫坐標，再寫縱坐標。",
        "在點 P%s 中，橫坐標 %d 寫在逗號前面。" % (pt(a, b), a),
    ]
    Fl = [
        "點 P%s 的橫坐標是 %d，縱坐標是 %d。" % (pt(a, b), b, a),
        "點 %s 與點 %s 是同一個點。" % (pt(a, b), pt(b, a)),
        "寫點的坐標時，先寫縱坐標，再寫橫坐標。",
        "在點 P%s 中，縱坐標 %d 寫在逗號前面。" % (pt(a, b), b),
    ]
    s = r.choice(T if truth else Fl)
    steps = ["坐標 (x, y) 的順序固定：第一個是橫坐標，第二個是縱坐標。",
             "交換順序通常會得到不同的點（兩數不相等時）。",
             "所以此敘述%s。" % ("正確" if truth else "錯誤")]
    return _yn(kind, seed, "判斷下列敘述是否正確：" + s, truth, {"a": a, "b": b, "statement": s}, steps)


def g_c02(kind, seed):
    r = _rng(kind, seed)
    while True:
        a = r.choice([-1, 1]) * r.randint(1, 9)
        b = r.choice([-1, 1]) * r.randint(1, 9)
        if abs(a) != abs(b):
            break
    truth = r.random() < 0.5
    T = ["點 P%s 到 x 軸的距離是 %d。" % (pt(a, b), abs(b)),
         "點 P%s 到 y 軸的距離是 %d。" % (pt(a, b), abs(a))]
    Fl = ["點 P%s 到 x 軸的距離是 %d。" % (pt(a, b), abs(a)),
          "點 P%s 到 y 軸的距離是 %d。" % (pt(a, b), abs(b))]
    if b < 0:
        Fl.append("點 P%s 到 x 軸的距離是 %d。" % (pt(a, b), b))
    if a < 0:
        Fl.append("點 P%s 到 y 軸的距離是 %d。" % (pt(a, b), a))
    s = r.choice(T if truth else Fl)
    steps = ["到 x 軸的距離看縱坐標的絕對值 |y|。", "到 y 軸的距離看橫坐標的絕對值 |x|。",
             "距離不會是負數。", "所以此敘述%s。" % ("正確" if truth else "錯誤")]
    return _yn(kind, seed, "判斷下列敘述是否正確：" + s, truth, {"a": a, "b": b, "statement": s}, steps)


def g_c03(kind, seed):
    r = _rng(kind, seed)
    k = r.choice([-1, 1]) * r.randint(1, 9)
    truth = r.random() < 0.5
    T = ["x 軸上的每一點，縱坐標都是 0。", "y 軸上的每一點，橫坐標都是 0。",
         "點 (%d, 0) 在 x 軸上。" % k, "點 (0, %d) 在 y 軸上。" % k,
         "原點的坐標是 (0, 0)。", "坐標軸上的點不屬於任何象限。"]
    Fl = ["x 軸上的每一點，橫坐標都是 0。", "y 軸上的每一點，縱坐標都是 0。",
          "點 (0, %d) 在 x 軸上。" % k, "點 (%d, 0) 在 y 軸上。" % k,
          "原點的橫坐標是 0，但縱坐標不是 0。", "坐標軸上的點都屬於第一象限。"]
    s = r.choice(T if truth else Fl)
    steps = ["x 軸上的點縱坐標為 0，形如 (a, 0)。", "y 軸上的點橫坐標為 0，形如 (0, b)。",
             "原點 (0, 0) 是兩軸的交點；軸上的點不屬於任何象限。",
             "所以此敘述%s。" % ("正確" if truth else "錯誤")]
    return _yn(kind, seed, "判斷下列敘述是否正確：" + s, truth, {"k": k, "statement": s}, steps)


# ---------------------------------------------------------------- ch2_u

def g_u01(kind, seed):
    r = _rng(kind, seed)
    a, b = r.randint(-5, 5), r.randint(-5, 5)
    h, v = r.randint(1, 6), r.randint(1, 6)
    sh, sv = r.choice([1, -1]), r.choice([1, -1])
    fx, fy = a + sh * h, b + sv * v
    correct = (fx, fy)
    cands = [(a - sh * h, fy), (fx, b - sv * v), (fy, fx), (a - sh * h, b - sv * v)]
    d = []
    for c in cands:
        if c != correct and c not in d:
            d.append(c)
    d = r.sample(d, 3)
    opts = [correct] + d
    r.shuffle(opts)
    hd = "右" if sh > 0 else "左"
    vd = "上" if sv > 0 else "下"
    stem = "點 P%s 先向%s平移 %d 單位，再向%s平移 %d 單位，得到的點坐標是哪一個？" % (
        pt(a, b), hd, h, vd, v)
    steps = ["左右移動改變橫坐標：%d %s %d = %d。" % (a, "+" if sh > 0 else "-", h, fx),
             "上下移動改變縱坐標：%d %s %d = %d。" % (b, "+" if sv > 0 else "-", v, fy),
             "所以得到 %s。" % pt(fx, fy)]
    return _res(kind, seed, stem, "single_choice", "ABCD"[opts.index(correct)],
                {"P": [a, b], "move": [sh * h, sv * v], "options": [list(o) for o in opts]},
                steps, choices=_abc([pt(*o) for o in opts]))


def g_u02(kind, seed):
    r = _rng(kind, seed)
    ax = r.choice(["x", "y"])
    while True:
        a = r.choice([i for i in range(-6, 7) if i])
        d = r.randint(2, 6)
        if abs(a) != d:
            break

    def mk(t, u):
        return (t, u) if ax == "x" else (u, t)

    def valid(P):
        return (P[1] == 0 and abs(P[0] - a) == d) if ax == "x" else (P[0] == 0 and abs(P[1] - a) == d)
    c = r.choice([a + d, a - d])
    A, correct = mk(a, 0), mk(c, 0)
    pool = [mk(a, d), mk(a, -d), mk(0, a + d), mk(0, a - d), mk(a + d + 1, 0), mk(a - d - 1, 0),
            mk(d, 0), mk(-d, 0)]
    pool = [p for p in dict.fromkeys(pool) if not valid(p) and p != correct]
    opts = [correct] + r.sample(pool, 3)
    r.shuffle(opts)
    assert sum(1 for o in opts if valid(o)) == 1
    name = "x 軸" if ax == "x" else "y 軸"
    stem = "點 A%s 在 %s 上，點 P 也在 %s 上，且 A、P 兩點相距 %d 單位。下列哪一個點可能是 P？（只有一個選項符合）" % (
        pt(*A), name, name, d)
    sols = [mk(a + d, 0), mk(a - d, 0)]
    steps = ["P 在 %s 上，所以只有%s坐標會改變，另一個坐標維持 0。" % (name, "橫" if ax == "x" else "縱"),
             "從 A 左右（或上下）走 %d 單位，會得到 %s 或 %s。" % (d, pt(*sols[0]), pt(*sols[1])),
             "選項中只有 %s 符合。" % pt(*correct)]
    return _res(kind, seed, stem, "single_choice", "ABCD"[opts.index(correct)],
                {"A": list(A), "axis": name, "distance": d, "valid_points": [list(s) for s in sols],
                 "options": [list(o) for o in opts]}, steps, choices=_abc([pt(*o) for o in opts]))


# ---------------------------------------------------------------- ch2_k01

def g_k01a(kind, seed):
    r = _rng(kind, seed)
    while True:
        a, b = r.randint(-5, 5), r.randint(-5, 5)
        h = r.choice([-1, 1]) * r.randint(1, 8)
        v = r.choice([-1, 1]) * r.randint(1, 8)
        if a + h != 0 and b + v != 0:
            break
    x, y = a + h, b + v
    qd = _quad(_sgn(x), _sgn(y))
    hd = "右" if h > 0 else "左"
    vd = "上" if v > 0 else "下"
    stem = "點 P%s 向%s平移 %d 單位、再向%s平移 %d 單位後得到點 Q。求 Q 的坐標，並判斷 Q 在第幾象限。" % (
        pt(a, b), hd, abs(h), vd, abs(v))
    fields = _xy_fields() + [_sel("quadrant", "點 Q 所在象限", QUADS)]
    steps = ["橫坐標：%d %s %d = %d。" % (a, "+" if h > 0 else "-", abs(h), x),
             "縱坐標：%d %s %d = %d。" % (b, "+" if v > 0 else "-", abs(v), y),
             "Q%s，橫、縱坐標都不為 0，位於%s。" % (pt(x, y), qd)]
    return _res(kind, seed, stem, "multi_field", {"x": F(x), "y": F(y), "quadrant": qd},
                {"P": [a, b], "move": [h, v]}, steps, fields=fields)


def g_k01b(kind, seed):
    r = _rng(kind, seed)
    p = r.choice([1, 2, 3, -1, -2])
    rr = r.choice([1, 2, 3, -1, -2])
    m, n = r.randint(-4, 4), r.randint(-4, 4)
    q, s = r.randint(-5, 5), r.randint(-5, 5)
    fx, fy = p * m + q, rr * n + s
    h = r.choice([-1, 1]) * r.randint(1, 6)
    v = r.choice([-1, 1]) * r.randint(1, 6)
    a, b = fx - h, fy - v
    hd = "右" if h > 0 else "左"
    vd = "上" if v > 0 else "下"
    stem = "點 A%s 向%s平移 %d 單位、再向%s平移 %d 單位後，得到點 B(%s, %s)。求 m + n 的值。" % (
        pt(a, b), hd, abs(h), vd, abs(v), _aff(p, "m", q), _aff(rr, "n", s))
    ms, ns = Fraction(fx - q, p), Fraction(fy - s, rr)
    steps = ["平移後的坐標為 (%d, %d)。" % (fx, fy),
             "%s = %d，解得 m = %s。" % (_aff(p, "m", q), fx, F(ms)),
             "%s = %d，解得 n = %s。" % (_aff(rr, "n", s), fy, F(ns)),
             "m + n = %s。" % F(ms + ns)]
    return _res(kind, seed, stem, "multi_field", {"value": F(ms + ns)},
                {"A": [a, b], "move": [h, v], "B": [_aff(p, "m", q), _aff(rr, "n", s)],
                 "m": F(ms), "n": F(ns)}, steps, fields=[_num("value", "m + n 的值")])


# ---------------------------------------------------------------- ch2_e01

def g_e01(kind, seed):
    r = _rng(kind, seed)
    u = r.randint(2, 5)
    while True:
        a1, a2, b = r.randint(-5, 5), r.randint(-5, 5), r.randint(-5, 5)
        if abs(a2 - a1) >= 2:
            break
    while True:
        c, d1, d2 = r.randint(-5, 5), r.randint(-5, 5), r.randint(-5, 5)
        if abs(d2 - d1) >= 2:
            break
    while True:
        x1, y1, x2, y2 = [r.randint(-5, 5) for _ in range(4)]
        dx, dy = x2 - x1, y2 - y1
        if dx and dy and abs(dx) != abs(dy):
            break
    R1, R2 = u * abs(a2 - a1), u * abs(d2 - d1)
    hdir = "東" if dx > 0 else "西"
    vdir = "北" if dy > 0 else "南"
    opp = {"東": "西", "西": "東", "北": "南", "南": "北"}

    def T(h, hn, v, vn):
        return "向%s %d 公里，再向%s %d 公里" % (h, hn, v, vn)
    X, Y = abs(dx) * u, abs(dy) * u
    correct = T(hdir, X, vdir, Y)
    cands = [T(opp[hdir], X, vdir, Y), T(hdir, X, opp[vdir], Y), T(hdir, Y, vdir, X),
             T(hdir, abs(dx), vdir, abs(dy))]
    opts = [correct] + r.sample(cands, 3)
    r.shuffle(opts)
    assert len(set(opts)) == 4
    stem = ("某地圖的每個方格邊長代表相同的實際距離，x 軸正向為東、y 軸正向為北。"
            "已知 A%s 到 B%s 的實際距離是 %d 公里，C%s 到 D%s 的實際距離是 %d 公里。"
            "小華從 S%s 出發，只走東西、南北方向前往 T%s，下列哪一個走法正確？") % (
        pt(a1, b), pt(a2, b), R1, pt(c, d1), pt(c, d2), R2, pt(x1, y1), pt(x2, y2))
    steps = ["A、B 相距 %d 格，實際 %d 公里，所以每格 %d 公里（C、D 也相符）。" % (abs(a2 - a1), R1, u),
             "S 到 T：橫向差 %d 格、縱向差 %d 格。" % (dx, dy),
             "換算成實際距離：%d 公里與 %d 公里，方向%s與%s。" % (X, Y, hdir, vdir),
             "答案：%s。" % correct]
    return _res(kind, seed, stem, "single_choice", "ABCD"[opts.index(correct)],
                {"unit_km_per_cell": u, "A": [a1, b], "B": [a2, b], "C": [c, d1], "D": [c, d2],
                 "S": [x1, y1], "T": [x2, y2], "options": opts}, steps, choices=_abc(opts))


# ---------------------------------------------------------------- routes

_COLORS = ["#d62728", "#1f77b4", "#2ca02c", "#ff7f0e", "#9467bd"]
_NAMES = "PQRSTUV"


def _route_ok(pts):
    seen = []
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        n = abs(x2 - x1) + abs(y2 - y1)
        sx, sy = _sgn(x2 - x1), _sgn(y2 - y1)
        for k in range(n):
            seen.append((x1 + sx * k, y1 + sy * k))
    seen.append(pts[-1])
    return len(seen) == len(set(seen)) and (0, 0) not in pts


def _make_route(r, nseg):
    for _ in range(3000):
        x, y = r.randint(-5, 5), r.randint(-5, 5)
        pts = [(x, y)]
        horiz = r.random() < 0.5
        ok = True
        for _s in range(nseg):
            L = r.randint(2, 4) * r.choice([1, -1])
            x, y = (x + L, y) if horiz else (x, y + L)
            if abs(x) > 6 or abs(y) > 6:
                ok = False
                break
            pts.append((x, y))
            horiz = not horiz
        if ok and _route_ok(pts):
            return pts
    return [(-3, -2), (1, -2), (1, 1), (-2, 1), (-2, 4)]


def _dname(dx, dy):
    return "東" if dx > 0 else "西" if dx < 0 else "北" if dy > 0 else "南"


def _segs(pts):
    out = []
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        out.append((_dname(x2 - x1, y2 - y1), abs(x2 - x1) + abs(y2 - y1)))
    return out


def _route_visual(pts):
    xs = [p[0] for p in pts] + [0]
    ys = [p[1] for p in pts] + [0]
    lines = [{"through_points": [[a[0], a[1]], [b[0], b[1]]], "extend": False,
              "color": _COLORS[i % len(_COLORS)]} for i, (a, b) in enumerate(zip(pts, pts[1:]))]
    return _plane([(p[0], p[1], _NAMES[i]) for i, p in enumerate(pts)],
                  xr=(min(xs) - 1, max(xs) + 1), yr=(min(ys) - 1, max(ys) + 1), lines=lines)


def g_l01(kind, seed):
    r=_rng(kind,seed)
    pts=_make_route(r,r.choice([4,5]))
    n=len(pts);segs=_segs(pts);u=r.choice([1,2,3]);names=list(_NAMES[:n])
    i=r.randint(2,n-2);correct=names[i];opts=[correct]+r.sample([x for x in names if x!=correct],3);r.shuffle(opts)
    directions="、再".join("向%s走 %d 公里"%(d,u*L) for d,L in segs[:i])
    stem=("下圖是方格地圖，每一格代表 %d 公里，上方為北、右方為東。沿標記路線依序從 %s 出發，"
          "%s後，請問到達哪個地標？")%(u,names[0],directions)
    steps=["依照圖上方向及每格距離，逐段在地圖上移動。","最後到達地標 "+correct+"。"]
    return _res(kind,seed,stem,"single_choice","ABCD"[opts.index(correct)],
                {"vertices":{names[k]:list(pts[k]) for k in range(n)},
                 "segments":[[names[k],names[k+1],segs[k][0],segs[k][1]] for k in range(n-1)],
                 "unit_km":u,"start":names[0],"moves":[[d,u*L] for d,L in segs[:i]],"meeting":correct,
                 "options":["地標 %s"%o for o in opts]},
                steps,choices=_abc(["地標 %s"%o for o in opts]),visual_spec=_route_visual(pts))

def g_l02(kind, seed):
    r = _rng(kind, seed)
    pts = _make_route(r, r.choice([4, 5]))
    n = len(pts)
    segs = _segs(pts)
    u = r.choice([2, 3])
    span = r.choice([3, 4]) if n >= 5 else 3
    if span > n - 1:
        span = 3
    i = r.randint(0, n - 1 - span)
    j = i + span
    names = list(_NAMES[:n])
    opp = {"東": "西", "西": "東", "北": "南", "南": "北"}

    def fmt(seq):
        return " → ".join("向%s %d 公里" % (d, L) for d, L in seq)
    sub = segs[i:j]
    correct_seq = [(d, u * L) for d, L in sub]
    correct = fmt(correct_seq)
    cands = []
    nx = sum({"東": 1, "西": -1}.get(d, 0) * L for d, L in correct_seq)
    ny = sum({"北": 1, "南": -1}.get(d, 0) * L for d, L in correct_seq)
    net = []
    if nx:
        net.append(("東" if nx > 0 else "西", abs(nx)))
    if ny:
        net.append(("北" if ny > 0 else "南", abs(ny)))
    if net:
        cands.append(fmt(net))
    for k in range(len(correct_seq)):
        seq = list(correct_seq)
        seq[k] = (opp[seq[k][0]], seq[k][1])
        cands.append(fmt(seq))
    for k in range(len(correct_seq) - 1):
        seq = list(correct_seq)
        seq[k] = (seq[k][0], correct_seq[k + 1][1])
        seq[k + 1] = (seq[k + 1][0], correct_seq[k][1])
        cands.append(fmt(seq))
    cands.append(fmt([(d, L // u) for d, L in correct_seq]))
    d = []
    for c in cands:
        if c != correct and c not in d:
            d.append(c)
    opts = [correct] + r.sample(d, 3)
    r.shuffle(opts)
    assert len(set(opts)) == 4
    route = "→".join(names)
    stem = ("下圖是一張方格地圖，每一格邊長代表 %d 公里，圖上方為北、右方為東。路線依序為 %s。"
            "小安要沿著路線從 %s 走到 %s，下列哪一個依序描述了每段移動的方向與距離？") % (
        u, route, names[i], names[j])
    steps = ["沿路線 %s 到 %s，經過 %d 段，每段都要照路線方向走，不能直接走對角。" % (names[i], names[j], span),
             "逐段讀出格數並乘以 %d 公里：" % u + "，".join(
                 "%s%s 向%s %d 格 = %d 公里" % (names[i + k], names[i + k + 1], sub[k][0], sub[k][1], u * sub[k][1])
                 for k in range(span)) + "。",
             "答案：%s。" % correct]
    return _res(kind, seed, stem, "single_choice", "ABCD"[opts.index(correct)],
                {"vertices": {names[k]: list(pts[k]) for k in range(n)},
                 "segments": [[names[k], names[k + 1], segs[k][0], segs[k][1]] for k in range(n - 1)],
                 "unit_km": u, "start": names[i], "target": names[j], "options": opts},
                steps, choices=_abc(opts), visual_spec=_route_visual(pts))


# ---------------------------------------------------------------- dispatch

GENERATORS = {
    "21_b01a": g_b01a, "21_b01b1": g_b01b1, "21_b01b2": g_b01b2, "21_b01b3": g_b01b3,
    "21_b01b4": g_b01b4, "21_b02a": g_b02a, "21_b02b": g_b02b, "21_b02c": g_b02c,
    "21_b03": g_b03, "21_b04": g_b04, "21_b05": g_b05, "21_m01": g_m01, "21_m02": g_m02,
    "ch2_c01": g_c01, "ch2_c02": g_c02, "ch2_c03": g_c03, "ch2_u01": g_u01, "ch2_u02": g_u02,
    "ch2_k01a": g_k01a, "ch2_k01b": g_k01b, "ch2_k02": g_k02, "ch2_e01": g_e01,
    "ch2_l01": g_l01, "ch2_l02": g_l02,
}
KINDS = list(GENERATORS)


def generate(kind, seed):
    if kind not in GENERATORS:
        raise KeyError("unknown kind: %s" % kind)
    return GENERATORS[kind](kind, int(seed))
