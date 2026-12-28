import random
from fractions import Fraction
from math import gcd


def fmt(x):
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def asum(a, d, n):
    return Fraction(n * (2 * a + (n - 1) * d), 2)


def R(kind, seed, stem, mode, ans, givens, steps, fields=None, choices=None, diagram=None):
    return {
        "kind": kind, "seed": seed, "stem": stem, "answer_mode": mode,
        "answer": ans, "givens": givens, "reference_steps": steps,
        "fields": fields, "choices": choices, "diagram": diagram, "table_data": None,
    }


def svg_wrap(w, h, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">'
            '<rect x="0" y="0" width="%d" height="%d" fill="#ffffff"/>%s</svg>') % (w, h, w, h, w, h, body)


def tri_svg(rows):
    s, h = 100, 87
    W = rows * s + 80
    cx = W // 2
    top = 20
    H = top + rows * h + 80
    b = []
    for i in range(1, rows + 1):
        yt = top + (i - 1) * h
        yb = top + i * h
        for j in range(i):
            ax = cx - (i - 1) * (s // 2) + j * s
            b.append('<polygon points="%d,%d %d,%d %d,%d" fill="#cfe3f7" stroke="#1f3a5f" stroke-width="2"/>'
                     % (ax, yt, ax - s // 2, yb, ax + s // 2, yb))
        for j in range(i - 1):
            ax = cx - (i - 1) * (s // 2) + j * s
            b.append('<polygon points="%d,%d %d,%d %d,%d" fill="#f7d6a8" stroke="#1f3a5f" stroke-width="2"/>'
                     % (ax, yt, ax + s, yt, ax + s // 2, yb))
    ly = top + rows * h + 20
    b.append('<rect x="20" y="%d" width="28" height="28" fill="#cfe3f7" stroke="#1f3a5f" stroke-width="2"/>' % ly)
    b.append('<text x="56" y="%d" font-size="20" fill="#000000">正立三角形</text>' % (ly + 22))
    b.append('<rect x="210" y="%d" width="28" height="28" fill="#f7d6a8" stroke="#1f3a5f" stroke-width="2"/>' % ly)
    b.append('<text x="246" y="%d" font-size="20" fill="#000000">倒立三角形</text>' % (ly + 22))
    return svg_wrap(W, H, "".join(b))


def g_12_b01(rng, kind, seed):
    n = rng.randint(12, 40)
    a = rng.randint(-10, 20)
    d = rng.choice([x for x in range(-8, 9) if x != 0])
    terms = [a + i * d for i in range(4)]
    last = a + (n - 1) * d
    S = asum(a, d, n)
    stem = "等差數列 %s, …, %d 的中間各項省略。把所有項相加，總和是多少？" % (", ".join(map(str, terms)), last)
    steps = ["公差 d = %d" % d, "項數 n = (%d - (%d)) ÷ %d + 1 = %d" % (last, a, d, n),
             "總和 = %d × (%d + (%d)) ÷ 2 = %s" % (n, a, last, fmt(S))]
    return R(kind, seed, stem, "number", fmt(S),
             {"first_terms": terms, "last_term": last, "middle_omitted": True, "ask": "sum"}, steps)


def g_12_b02(rng, kind, seed):
    a = rng.randint(-20, 20)
    d = rng.choice([x for x in range(-9, 10) if x != 0])
    n = rng.randint(8, 30)
    S = asum(a, d, n)
    stem = "等差數列的首項為 %d，公差為 %d。求前 %d 項的和。" % (a, d, n)
    steps = ["第 n 項 = %d + (%d-1)×(%d) = %d" % (a, n, d, a + (n - 1) * d),
             "和 = %d × (2×(%d) + (%d-1)×(%d)) ÷ 2 = %s" % (n, a, n, d, fmt(S))]
    return R(kind, seed, stem, "number", fmt(S), {"first_term": a, "common_difference": d, "n": n}, steps)


def g_12_b03(rng, kind, seed):
    while True:
        a = rng.randint(-10, 10)
        n = rng.randint(5, 15)
        S = rng.randint(-60, 200)
        d = Fraction(2 * S - 2 * a * n, n * (n - 1))
        if d != 0:
            break
    stem = "等差數列的首項為 %d，前 %d 項的和為 %d。求公差。" % (a, n, S)
    steps = ["S = n(2a + (n-1)d) ÷ 2", "%d = %d(2×(%d) + %d d) ÷ 2" % (S, n, a, n - 1),
             "d = %s" % fmt(d)]
    return R(kind, seed, stem, "number", fmt(d), {"first_term": a, "n": n, "sum": S}, steps)


def g_12_b04(rng, kind, seed):
    L = rng.choice([7, 9, 11, 13, 15])
    dark = sum(2 * i - 1 for i in range(1, L + 1) if i % 2 == 1)
    light = sum(2 * i - 1 for i in range(1, L + 1) if i % 2 == 0)
    cell, m, sh = 56, 20, 5
    b = []
    for r in range(sh):
        for c in range(sh):
            layer = max(r, c) + 1
            col = "#2f5d8a" if layer % 2 == 1 else "#f2c14e"
            b.append('<rect x="%d" y="%d" width="%d" height="%d" fill="%s" stroke="#ffffff" stroke-width="2"/>'
                     % (m + c * cell, m + r * cell, cell, cell, col))
    for c in range(sh):
        tc = "#ffffff" if (c + 1) % 2 == 1 else "#000000"
        b.append('<text x="%d" y="%d" font-size="20" text-anchor="middle" fill="%s">%d</text>'
                 % (m + c * cell + cell // 2, m + 36, tc, c + 1))
    ly = m + sh * cell + 20
    b.append('<rect x="20" y="%d" width="26" height="26" fill="#2f5d8a"/>' % ly)
    b.append('<text x="54" y="%d" font-size="20" fill="#000000">奇數層</text>' % (ly + 21))
    b.append('<rect x="170" y="%d" width="26" height="26" fill="#f2c14e"/>' % ly)
    b.append('<text x="204" y="%d" font-size="20" fill="#000000">偶數層</text>' % (ly + 21))
    b.append('<text x="20" y="%d" font-size="20" fill="#000000">格內數字為層編號（僅畫前5層）</text>' % (ly + 58))
    svg = svg_wrap(400, ly + 80, "".join(b))
    stem = ("正方形馬賽克從左上角的 1 格開始，一層一層地向右、向下加上 L 形，第 k 層有 2k-1 格。"
            "奇數層用深色，偶數層用淺色。圖中只畫出前 5 層。若整個馬賽克是邊長 %d 格的正方形，深色與淺色各有幾格？" % L)
    steps = ["邊長 %d 表示共 %d 層" % (L, L), "深色：第1,3,…,%d層，共 %d 格" % (L, dark),
             "淺色：第2,4,…,%d層，共 %d 格" % (L - 1, light)]
    fields = [{"key": "dark", "label": "深色格數", "mode": "number"},
              {"key": "light", "label": "淺色格數", "mode": "number"}]
    return R(kind, seed, stem, "multi_field", {"dark": str(dark), "light": str(light)},
             {"side": L, "layers": L, "layer_cells": "2k-1", "odd_layers_color": "dark",
              "even_layers_color": "light", "layers_drawn": 5}, steps, fields=fields, diagram=svg)


def g_12_b05(rng, kind, seed):
    n = rng.randint(5, 14)
    d = rng.randint(2, 6)
    x = rng.randint(3, 20)
    T = int(asum(x, d, n))
    stem = "小華連續 %d 天背英文單字，每天都比前一天多背 %d 個，這 %d 天共背了 %d 個。第一天背了幾個？" % (n, d, n, T)
    steps = ["%d = %d(2x + %d×%d) ÷ 2" % (T, n, n - 1, d), "2x = %s" % fmt(Fraction(2 * T, n) - (n - 1) * d),
             "x = %d" % x]
    return R(kind, seed, stem, "number", str(x), {"days": n, "daily_increase": d, "total": T}, steps)


def g_12_b06(rng, kind, seed):
    a = rng.randint(2, 10)
    d = rng.randint(1, 6)
    n = rng.randint(6, 20)
    T = int(asum(a, d, n))
    stem = "存錢筒第 1 週存 %d 元，之後每週都比前一週多存 %d 元。累計金額恰好是 %d 元時，共存了幾週？" % (a, d, T)
    steps = ["n(2×%d + (n-1)×%d) ÷ 2 = %d" % (a, d, T), "整理得 %d n² + %d n - %d = 0" % (d, 2 * a - d, 2 * T),
             "取正整數解 n = %d" % n]
    return R(kind, seed, stem, "number", str(n), {"first_week": a, "weekly_increase": d, "target_total": T}, steps)


def g_12_m01a(rng, kind, seed):
    n = rng.choice(range(7, 22, 2))
    mid = rng.randint(10, 80)
    t = (n + 1) // 2
    stem = "一個等差數列共有 %d 項，其中第 %d 項是 %d。求首項與末項的和。" % (n, t, mid)
    steps = ["第 %d 項是正中間的項" % t, "首項 + 末項 = 2 × %d = %d" % (mid, 2 * mid)]
    return R(kind, seed, stem, "number", str(2 * mid), {"n": n, "middle_index": t, "middle_term": mid}, steps)


def g_12_m01b(rng, kind, seed):
    n = rng.choice(range(7, 22, 2))
    mid = rng.randint(10, 80)
    t = (n + 1) // 2
    stem = ("一個等差級數共有 %d 項，其中第 %d 項是 %d。把首項和末項去掉後，剩下 %d 項，求這 %d 項的和。"
            % (n, t, mid, n - 2, n - 2))
    steps = ["剩下的項仍是以第 %d 項為中間項的等差級數" % t, "和 = %d × %d = %d" % (n - 2, mid, (n - 2) * mid)]
    return R(kind, seed, stem, "number", str((n - 2) * mid),
             {"n": n, "middle_index": t, "middle_term": mid, "remaining_count": n - 2}, steps)


def _first_exceed(a, d, T):
    k = 1
    while a + (k - 1) * d <= T:
        k += 1
    return k


def _m02_params(rng):
    a = rng.randint(5, 30)
    d = rng.randint(2, 9)
    k0 = rng.randint(4, 15)
    base = a + (k0 - 1) * d
    eq = rng.random() < 0.5
    T = base if eq else base + rng.randint(1, d - 1)
    return a, d, T


def g_12_m02a(rng, kind, seed):
    a, d, T = _m02_params(rng)
    k = _first_exceed(a, d, T)
    stem = ("阿明練習跳繩，第 1 天跳 %d 下，之後每天都比前一天多跳 %d 下。"
            "第幾天跳的次數第一次「超過」%d 下？（剛好等於 %d 不算超過）" % (a, d, T, T))
    steps = ["第 k 天跳 %d + (k-1)×%d 下" % (a, d), "第 %d 天為 %d，%s %d" % (k - 1, a + (k - 2) * d, "不超過", T),
             "第 %d 天為 %d，超過 %d" % (k, a + (k - 1) * d, T)]
    return R(kind, seed, stem, "number", str(k),
             {"first_day": a, "daily_increase": d, "threshold": T, "strict": True}, steps)


def g_12_m02b(rng, kind, seed):
    a, d, T = _m02_params(rng)
    k = _first_exceed(a, d, T)
    S = asum(a, d, k)
    stem = ("小美讀書，第 1 天讀 %d 頁，之後每天都比前一天多讀 %d 頁。"
            "從第 1 天起累計到某天的讀書量第一次「超過」%d 頁為止（剛好等於 %d 不算超過），這些天總共讀了幾頁？"
            % (a, d, T, T))
    steps = ["第 %d 天讀 %d 頁，是第一次超過 %d 頁" % (k, a + (k - 1) * d, T),
             "和 = %d × (2×%d + %d×%d) ÷ 2 = %s" % (k, a, k - 1, d, fmt(S))]
    return R(kind, seed, stem, "number", fmt(S),
             {"first_day": a, "daily_increase": d, "threshold": T, "strict": True,
              "compare": "daily_amount"}, steps)


def g_ch1_c04(rng, kind, seed):
    want_true = rng.random() < 0.5
    fam = None
    if want_true:
        fam = "alt"
        n = rng.choice([4, 6, 8])
    else:
        fam = rng.choice(["sq", "rect", "dbl", "alt"])
        n = rng.choice([3, 5, 7]) if fam == "alt" else rng.randint(3, 7)
    if fam == "alt":
        a = rng.randint(2, 9)
        b = rng.choice([x for x in range(2, 15) if x != a])
        terms = [a if i % 2 == 0 else b for i in range(n)]
    elif fam == "sq":
        terms = [k * k for k in range(1, n + 1)]
    elif fam == "rect":
        terms = [k * (k + 1) for k in range(1, n + 1)]
    else:
        terms = [2 ** (k - 1) for k in range(1, n + 1)]
    lhs = sum(terms)
    rhs = Fraction(n * (terms[0] + terms[-1]), 2)
    ok = (Fraction(lhs) == rhs)
    expr = "%s = %d×(%d+%d)÷2" % ("+".join(map(str, terms)), n, terms[0], terms[-1])
    stem = "小德想用等差級數公式 n×(首項+末項)÷2 來計算下面的和。判斷這個等式是否成立：%s" % expr
    steps = ["左式 = %d" % lhs, "右式 = %s" % fmt(rhs), "兩邊%s" % ("相等，成立" if ok else "不相等，不成立")]
    choices = [{"label": "A", "text": "成立"}, {"label": "B", "text": "不成立"}]
    return R(kind, seed, stem, "single_choice", "A" if ok else "B",
             {"terms": terms, "n": n, "formula": "n*(first+last)/2", "formula_n": n,
              "first": terms[0], "last": terms[-1]}, steps, choices=choices)


def g_ch1_k03(rng, kind, seed):
    n = rng.randint(8, 30)
    prev = rng.randint(-50, 300)
    an = rng.randint(-20, 40)
    cur = prev + an
    stem = "某數列的前 %d 項和為 S_%d = %d，前 %d 項和為 S_%d = %d。求第 %d 項 a_%d。" % (
        n, n, cur, n - 1, n - 1, prev, n, n)
    steps = ["a_%d = S_%d - S_%d" % (n, n, n - 1), "= %d - (%d) = %d" % (cur, prev, an)]
    return R(kind, seed, stem, "number", str(an), {"n": n, "S_n": cur, "S_n_minus_1": prev}, steps)


def g_ch1_k04(rng, kind, seed):
    while True:
        k = rng.randint(3, 12)
        L = rng.randint(1, 60)
        Rr = L + rng.randint(40, 150)
        cnt = Rr // k - (L - 1) // k
        if cnt >= 4:
            break
    f = ((L + k - 1) // k) * k
    l = (Rr // k) * k
    S = asum(f, k, cnt)
    stem = "在 %d 到 %d 的正整數中（包含 %d 與 %d），%d 的倍數共有幾個？這些倍數的總和是多少？" % (L, Rr, L, Rr, k)
    steps = ["最小倍數 %d，最大倍數 %d" % (f, l), "個數 = (%d-%d)÷%d+1 = %d" % (l, f, k, cnt),
             "總和 = %d×(%d+%d)÷2 = %s" % (cnt, f, l, fmt(S))]
    fields = [{"key": "count", "label": "個數", "mode": "number"}, {"key": "sum", "label": "總和", "mode": "number"}]
    return R(kind, seed, stem, "multi_field", {"count": str(cnt), "sum": fmt(S)},
             {"multiple_of": k, "lower": L, "upper": Rr, "inclusive": True, "positive_only": True},
             steps, fields=fields)


def g_ch1_k05(rng, kind, seed):
    j = rng.randint(8, 30)
    T = j * (j + 1) // 2
    sq, m = 26, 20
    b = []
    x0 = m
    for layer in (1, 2, 3):
        for row in range(1, layer + 1):
            for c in range(row):
                x = x0 + (layer - row) * sq // 2 + c * sq
                y = m + (row - 1) * sq
                b.append('<rect x="%d" y="%d" width="%d" height="%d" fill="#cfe3f7" stroke="#1f3a5f" stroke-width="2"/>'
                         % (x, y, sq, sq))
        b.append('<text x="%d" y="%d" font-size="20" fill="#000000">第%d層</text>' % (x0 + 4, m + 3 * sq + 30, layer))
        x0 += 3 * sq + 30
    svg = svg_wrap(x0 + 10, m + 3 * sq + 50, "".join(b))
    stem = ("積木堆成好幾層，每一層的積木都排成三角形：第 j 層的最下排有 j 塊，往上每排少 1 塊。"
            "圖中是前三層。已知其中某一「單獨一層」共有 %d 塊積木（不是所有層的總數），這是第幾層？" % T)
    steps = ["第 j 層的積木數 = 1+2+…+j = j(j+1)÷2", "j(j+1) = %d，j = %d" % (2 * T, j)]
    return R(kind, seed, stem, "number", str(j),
             {"layer_count_formula": "j(j+1)/2", "first_three_layers": [1, 3, 6], "one_layer_blocks": T}, steps,
             diagram=svg)


def g_ch1_k06(rng, kind, seed):
    n = rng.randint(6, 12)
    a1 = rng.randint(1, 3)
    d = rng.randint(1, 2)
    a2 = a1 + d
    S = asum(a1, d, n)
    tile, m = 36, 20
    maxh = a1 + 3 * d
    b = []
    base = m + maxh * tile
    for c in range(4):
        h = a1 + c * d
        for r in range(h):
            b.append('<rect x="%d" y="%d" width="%d" height="%d" fill="#e8c38b" stroke="#6b4a1e" stroke-width="2"/>'
                     % (m + c * tile, base - (r + 1) * tile, tile, tile))
        b.append('<text x="%d" y="%d" font-size="20" text-anchor="middle" fill="#000000">%d</text>'
                 % (m + c * tile + tile // 2, base + 26, c + 1))
    b.append('<text x="%d" y="%d" font-size="28" fill="#000000">…</text>' % (m + 4 * tile + 10, base - 6))
    b.append('<text x="%d" y="%d" font-size="20" fill="#000000">下方數字為排的編號（只畫前4排）</text>' % (m, base + 56))
    svg = svg_wrap(440, base + 76, "".join(b))
    stem = ("階梯側面用大小相同的正方形磚排成一排一排，每排由地面往上疊。第 1 排有 %d 塊，第 2 排有 %d 塊，"
            "之後每排都比前一排多同樣的塊數，共 %d 排。圖中只畫出前 4 排。全部共需幾塊磚？" % (a1, a2, n))
    steps = ["每排多 %d 塊" % d, "第 %d 排有 %d 塊" % (n, a1 + (n - 1) * d),
             "總數 = %d×(%d+%d)÷2 = %s" % (n, a1, a1 + (n - 1) * d, fmt(S))]
    return R(kind, seed, stem, "number", fmt(S),
             {"columns": n, "first_column_tiles": a1, "second_column_tiles": a2, "constant_increment": True,
              "columns_drawn": 4}, steps, diagram=svg)


def g_ch1_e01(rng, kind, seed):
    while True:
        n = rng.randint(4, 8)
        a = rng.randint(2, 15)
        d = rng.randint(1, 6)
        l = a + (n - 1) * d
        s = a + l
        if s % 2 == 0:
            break
    h = s // 2
    k = rng.randint(1, 4)
    good = (n - 1) * (k + 1) + 1
    cands = [x for x in range(n + 1, good + 3 * (n - 1)) if (x - 1) % (n - 1) != 0]
    bad = rng.sample(cands, 3)
    vals = [good] + bad
    rng.shuffle(vals)
    labels = "ABCD"
    choices = [{"label": labels[i], "text": str(v * h)} for i, v in enumerate(vals)]
    ans = labels[vals.index(good)]
    stem = ("原有一個等差數列共 %d 項，首項 %d，末項 %d。在每相鄰兩項之間都插入相同個數（至少 1 個）的新數，"
            "使新數列仍是等差數列，且原來各項都保留。下列何者可能是新數列所有項的總和？" % (n, a, l))
    steps = ["插入後項數 n' = (%d-1)×(每格插入個數+1)+1，所以 n'-1 是 %d 的倍數" % (n, n - 1),
             "總和 = n'×(%d+%d)÷2 = %d n'" % (a, l, h), "只有 n' = %d 符合，總和 %d" % (good, good * h)]
    return R(kind, seed, stem, "single_choice", ans,
             {"original_n": n, "first": a, "last": l, "inserted_per_gap": "same positive integer, unknown",
              "choices_values": [int(c["text"]) for c in choices], "endpoints_kept": True}, steps, choices=choices)


def g_ch1_l01(rng, kind, seed):
    r = rng.randint(5, 25)
    D = r * (r - 1) // 2
    svg = tri_svg(4)
    stem = ("三角形磚拼成一個大三角形，由上往下第 i 列有 i 個正立三角形和 i-1 個倒立三角形（圖中畫出前 4 列）。"
            "若拼到某一列為止，所有倒立三角形共有 %d 個，則共拼了幾列？" % D)
    steps = ["倒立三角形總數 = 0+1+2+…+(r-1) = r(r-1)÷2", "r(r-1) = %d，r = %d" % (2 * D, r)]
    return R(kind, seed, stem, "number", str(r),
             {"row_up_count": "i", "row_down_count": "i-1", "total_down": D, "rows_drawn": 4}, steps, diagram=svg)


def g_ch1_l03(rng, kind, seed):
    n = rng.randint(10, 30)
    svg = tri_svg(4)
    stem = ("三角形磚由上往下一列一列拼成，第 1 列有 1 個、第 2 列有 3 個、第 3 列有 5 個，之後每列都多 2 個"
            "（正立與倒立三角形都要算，圖中畫出前 4 列）。拼到第 %d 列為止，共用了幾個三角形磚？" % n)
    steps = ["第 i 列有 2i-1 個", "總數 = 1+3+…+%d = %d×(1+%d)÷2 = %d" % (2 * n - 1, n, 2 * n - 1, n * n)]
    return R(kind, seed, stem, "number", str(n * n),
             {"row_counts_first": [1, 3, 5], "row_formula": "2i-1", "n": n, "rows_drawn": 4}, steps, diagram=svg)


_GEN = {
    "12_b01": g_12_b01, "12_b02": g_12_b02, "12_b03": g_12_b03, "12_b04": g_12_b04,
    "12_b05": g_12_b05, "12_b06": g_12_b06, "12_m01a": g_12_m01a, "12_m01b": g_12_m01b,
    "12_m02a": g_12_m02a, "12_m02b": g_12_m02b, "ch1_c04": g_ch1_c04, "ch1_k03": g_ch1_k03,
    "ch1_k04": g_ch1_k04, "ch1_k05": g_ch1_k05, "ch1_k06": g_ch1_k06, "ch1_e01": g_ch1_e01,
    "ch1_l01": g_ch1_l01, "ch1_l03": g_ch1_l03,
}


def generate(kind, seed):
    if kind not in _GEN:
        raise ValueError("unknown kind: %s" % kind)
    rng = random.Random(kind + str(seed))
    return _GEN[kind](rng, kind, seed)