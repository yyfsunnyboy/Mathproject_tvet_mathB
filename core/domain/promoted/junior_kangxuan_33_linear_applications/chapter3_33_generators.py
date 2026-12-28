from fractions import Fraction
from itertools import permutations
from random import Random

NAMES = ['小安', '小宇', '小晴', '小哲', '小琪', '小浩', '小綺', '小捷']


def fs(x):
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def dec(x):
    """Display an exact terminating decimal (non-negative)."""
    x = Fraction(x)
    for k in range(7):
        y = x * 10 ** k
        if y.denominator == 1:
            s = str(int(y))
            if k == 0:
                return s
            s = s.rjust(k + 1, '0')
            return s[:-k] + '.' + s[-k:]
    return fs(x)


def more_less(delta):
    return '多' if delta > 0 else '少'


def pack(kind, seed, stem, mode, answer, givens, steps,
         fields=None, choices=None, table_data=None):
    return dict(kind=kind, seed=seed, stem=stem, answer_mode=mode, answer=answer,
                givens=givens, reference_steps=steps, fields=fields,
                choices=choices, table_data=table_data)


def lin(p, q):
    s = 'x' if p == 1 else f'{p}x'
    if q > 0:
        s += f'+{q}'
    elif q < 0:
        s += f'{q}'
    return s


# ---------------------------------------------------------------- 33_b01
def g_33_b01(rng, kind, seed):
    item, u = rng.choice([('貼紙', '張'), ('彈珠', '顆'), ('郵票', '枚'), ('書籤', '張')])
    n1, n2 = rng.sample(NAMES, 2)
    m = rng.randint(2, 4)
    c = rng.choice([-1, 1]) * rng.randint(2, 9)
    b = rng.randint(9, 40)
    a = m * b + c
    d = a - b
    stem = (f"{n1}的{item}數量是{n2}的 {m} 倍再{more_less(c)} {abs(c)} {u}，"
            f"而且{n1}比{n2}多 {d} {u}。請問兩人的{item}合計共有多少{u}？")
    steps = [f"設{n2}有 x {u}，則{n1}有 {m}x{'+' if c > 0 else '-'}{abs(c)} {u}。",
             f"列式：({m}x{'+' if c > 0 else '-'}{abs(c)}) - x = {d}，解得 x = {b}。",
             f"{n1}有 {a} {u}，合計 {a} + {b} = {a + b} {u}。"]
    return pack(kind, seed, stem, 'numeric', fs(a + b),
                {'multiplier': m, 'offset': c, 'difference': d, 'unit': u}, steps)


# ---------------------------------------------------------------- 33_b02
def g_33_b02(rng, kind, seed):
    a, b, c = rng.sample(NAMES, 3)
    z = rng.randint(25, 45)
    q = rng.randint(2, 9)
    p = rng.choice([v for v in range(2, 10) if v != q])
    s1 = rng.choice([-1, 1])
    s2 = rng.choice([-1, 1])
    y = z + s2 * q
    x = y + s1 * p
    T = x + y + z
    stem = (f"{a}、{b}、{c}三人合買一份禮物，共付 {T} 元。"
            f"{a}比{b}{more_less(s1)}付 {p} 元，{b}比{c}{more_less(s2)}付 {q} 元。"
            f"請問三人各付多少元？")
    fields = [{'key': 'a', 'label': f'{a}付的金額（元）', 'mode': 'numeric'},
              {'key': 'b', 'label': f'{b}付的金額（元）', 'mode': 'numeric'},
              {'key': 'c', 'label': f'{c}付的金額（元）', 'mode': 'numeric'}]
    steps = [f"設{c}付 t 元，則{b}付 t{s2 * q:+d} 元，{a}付 t{s2 * q + s1 * p:+d} 元。",
             f"三式相加等於 {T}，解得 t = {z}。",
             f"{a} {x} 元、{b} {y} 元、{c} {z} 元。"]
    return pack(kind, seed, stem, 'multi_field', {'a': fs(x), 'b': fs(y), 'c': fs(z)},
                {'total': T, 'diff_ab': s1 * p, 'diff_bc': s2 * q}, steps, fields=fields)


# ---------------------------------------------------------------- 33_b03
def g_33_b03(rng, kind, seed):
    item = rng.choice(['筆記本', '便當', '原子筆盒', '水果禮盒', '紀念徽章'])
    name = rng.choice(NAMES)
    p = rng.randint(6, 40)
    n1 = rng.randint(3, 10)
    k = rng.randint(1, 4)
    n2 = n1 + k
    s = rng.randint(2, p * k - 2)
    t = p * k - s
    stem = (f"{name}帶了一筆預算要買同一種{item}。若買 {n1} 個，會剩下 {s} 元；"
            f"若買 {n2} 個，則還差 {t} 元。請問{item}每個多少元？")
    steps = [f"設單價 x 元，預算相同：{n1}x + {s} = {n2}x - {t}。",
             f"移項得 {k}x = {s + t}，所以 x = {p}。"]
    return pack(kind, seed, stem, 'numeric', fs(p),
                {'n1': n1, 'surplus': s, 'n2': n2, 'shortfall': t, 'unit': '元'}, steps)


# ---------------------------------------------------------------- 33_b04
RATES = [(Fraction(4, 5), '八折'), (Fraction(3, 4), '七五折'), (Fraction(9, 10), '九折'),
         (Fraction(7, 10), '七折'), (Fraction(3, 5), '六折')]
ITEM_PAIRS = [('襯衫', '外套'), ('背包', '球鞋'), ('檯燈', '書架'), ('耳機', '鍵盤'), ('水壺', '保溫袋')]


def g_33_b04(rng, kind, seed):
    ix, iy = rng.choice(ITEM_PAIRS)
    (r1, t1), (r2, t2) = rng.sample(RATES, 2)
    while True:
        Ox = 20 * rng.randint(10, 60)
        Oy = 20 * rng.randint(10, 60)
        if abs(Ox - Oy) >= 60:
            break
    Sx = Ox * r1
    variant = rng.randint(0, 1)
    if variant == 0:
        c = 10 * rng.randint(2, 8)
        Sy = Oy * r2 - c
        stem = (f"購物節時，{ix}打{t1}後的售價是 {fs(Sx)} 元；{iy}先打{t2}，"
                f"再用一張 {c} 元折價券，實付 {fs(Sy)} 元。請問哪一件商品的原價比較高？")
        steps = [f"{ix}原價 = {fs(Sx)} ÷ {fs(r1)} = {Ox} 元。",
                 f"{iy}折價前為 {fs(Sy)} + {c} = {fs(Sy + c)} 元，原價 = {fs(Sy + c)} ÷ {fs(r2)} = {Oy} 元。",
                 "比較兩個原價即可。"]
        givens = {'rate_x': fs(r1), 'rate_y': fs(r2), 'sale_x': fs(Sx), 'sale_y': fs(Sy), 'coupon': c}
    else:
        Sy = Oy * r2
        d = Sy - Sx
        while d == 0:
            Oy += 20
            Sy = Oy * r2
            d = Sy - Sx
        stem = (f"某店中，{ix}打{t1}後的售價是 {fs(Sx)} 元；{iy}打{t2}後的售價比{ix}打折後的售價"
                f"{more_less(d)} {fs(abs(d))} 元。請問哪一件商品的原價比較高？")
        steps = [f"{ix}原價 = {fs(Sx)} ÷ {fs(r1)} = {Ox} 元。",
                 f"{iy}售價 = {fs(Sx)} {'+' if d > 0 else '-'} {fs(abs(d))} = {fs(Sy)} 元，原價 = {fs(Sy)} ÷ {fs(r2)} = {fs(Oy)} 元。",
                 "比較兩個原價即可。"]
        givens = {'rate_x': fs(r1), 'rate_y': fs(r2), 'sale_x': fs(Sx), 'sale_diff_y_minus_x': fs(d)}
    names = [ix, iy]
    rng.shuffle(names)
    choices = [{'label': 'A', 'text': names[0]}, {'label': 'B', 'text': names[1]}]
    winner = ix if Ox > Oy else iy
    ans = 'A' if names[0] == winner else 'B'
    return pack(kind, seed, stem, 'single_choice', ans, givens, steps, choices=choices)


# ---------------------------------------------------------------- 33_b05
def g_33_b05(rng, kind, seed):
    for _ in range(3000):
        v1 = rng.randint(3, 12)
        v2 = rng.randint(v1 + 2, 24)
        d = rng.randint(2, 30)
        dt = Fraction(60 * d * (v2 - v1), v1 * v2)
        if dt.denominator == 1 and 5 <= dt <= 60:
            break
    else:
        v1, v2, d, dt = 6, 10, 5, Fraction(20)
    name = rng.choice(NAMES)
    place = rng.choice(['學校到圖書館', '家裡到河濱公園', '車站到市場', '社區到運動中心'])
    stem = (f"{name}從{place}走同一條路。若以每小時 {v1} 公里的速率前進，"
            f"比以每小時 {v2} 公里的速率前進多花 {dt} 分鐘。請問這條路的長度是多少公里？"
            f"（答案請以「公里」為單位）")
    steps = [f"設距離 x 公里，時間差 {dt} 分鐘 = {fs(dt / 60)} 小時。",
             f"列式：x/{v1} - x/{v2} = {fs(dt / 60)}。",
             f"解得 x = {d}（公里）。"]
    return pack(kind, seed, stem, 'numeric', fs(d),
                {'slow_speed_kmh': v1, 'fast_speed_kmh': v2, 'time_diff_min': int(dt),
                 'answer_unit': '公里'}, steps)


# ---------------------------------------------------------------- 33_b06
def g_33_b06(rng, kind, seed):
    while True:
        a = rng.randint(3, 12)
        b = rng.randint(2, 12)
        r = rng.randint(2, 4)
        k = a * r - b
        if a != b and k >= 2:
            break
    possible = (seed % 2 == 0)
    y = rng.randint(2, 12)
    if possible:
        D = k * y
    else:
        D = k * y + rng.randint(1, k - 1)
    stem = (f"遊戲場有甲、乙兩種代幣，甲種每枚價值 {a} 點，乙種每枚價值 {b} 點。"
            f"某人持有的甲種枚數是乙種枚數的 {r} 倍，且甲種代幣的總點數比乙種代幣的總點數多 {D} 點。"
            f"請問兩種代幣的枚數是否可能都是非負整數？")
    choices = [{'label': 'A', 'text': '可能'}, {'label': 'B', 'text': '不可能'}]
    steps = [f"設乙種 n 枚，則甲種 {r}n 枚。",
             f"列式：{a}×{r}n - {b}n = {D}，即 {k}n = {D}。",
             (f"n = {D // k} 為非負整數，所以可能。" if possible
              else f"n = {D}/{k} 不是整數，所以不可能。")]
    return pack(kind, seed, stem, 'single_choice', 'A' if possible else 'B',
                {'value_a': a, 'value_b': b, 'ratio': r, 'value_difference': D}, steps, choices=choices)


# ---------------------------------------------------------------- 33_m01
def g_33_m01(rng, kind, seed):
    x = rng.randint(2, 9)
    while True:
        ps = [rng.randint(1, 3) for _ in range(3)]
        qs = [rng.randint(-2, 6) for _ in range(3)]
        hs = [rng.randint(2, 8) for _ in range(3)]
        ws = [p * x + q for p, q in zip(ps, qs)]
        if (all(w >= 2 for w in ws) and hs[0] != hs[1] and hs[1] != hs[2]
                and len({(p, q) for p, q in zip(ps, qs)}) == 3):
            break
    area = sum(h * w for h, w in zip(hs, ws))
    labels = ['甲', '乙', '丙']
    exprs = [lin(p, q) for p, q in zip(ps, qs)]
    parts = '；'.join(f"{l}的寬為 ({e}) 公分、高為 {h} 公分" for l, e, h in zip(labels, exprs, hs))
    stem = (f"三個長方形甲、乙、丙由左到右緊鄰排列，底邊都在同一條水平線上，"
            f"相鄰兩個長方形只共用一條邊，沒有重疊。{parts}。"
            f"整個圖形的面積是 {area} 平方公分，且 x 為正數。請求出 x 的值。")
    table = {'headers': ['長方形', '寬（公分）', '高（公分）'],
             'rows': [[l, f'({e})', str(h)] for l, e, h in zip(labels, exprs, hs)]}
    coef = sum(h * p for h, p in zip(hs, ps))
    const = sum(h * q for h, q in zip(hs, qs))
    steps = ["總面積 = 三個長方形面積相加。",
             f"{' + '.join(f'{h}({e})' for h, e in zip(hs, exprs))} = {area}。",
             f"整理得 {coef}x {const:+d} = {area}，解得 x = {x}。"]
    return pack(kind, seed, stem, 'numeric', fs(x),
                {'widths': exprs, 'heights': hs, 'total_area': area}, steps, table_data=table)


# ---------------------------------------------------------------- 33_m02
def g_33_m02(rng, kind, seed):
    n = 2 * rng.randint(1, 20)
    vals = [n, n + 2, n + 4, n + 6]
    S = sum(vals)
    people = rng.sample(NAMES, 4)
    found = None
    for _ in range(800):
        q, r, t = rng.sample(range(4), 3)
        g = rng.randrange(4)
        u = rng.randrange(4)
        if u == g:
            continue
        sols = set()
        for perm in permutations(vals):
            if perm[g] != max(vals):
                continue
            if 2 * perm[q] != perm[r] + perm[t]:
                continue
            sols.add(perm[u])
        if len(sols) == 1:
            found = (q, r, t, g, u, next(iter(sols)))
            break
    if found is None:
        q, r, t, g, u = 1, 2, 3, 2, 3
        found = (q, r, t, g, u, n + 2)
    q, r, t, g, u, val = found
    P = people
    stem = (f"{P[0]}、{P[1]}、{P[2]}、{P[3]}四人各抽到一張數字卡，四張卡上是四個互不相同的連續偶數，"
            f"總和為 {S}。已知{P[g]}抽到的數最大，且{P[q]}的數恰好是{P[r]}與{P[t]}兩人的數的平均。"
            f"請問{P[u]}抽到的數是多少？")
    steps = [f"設最小的偶數為 m，四數為 m、m+2、m+4、m+6，和為 4m+12 = {S}，得 m = {n}。",
             f"四數為 {vals[0]}、{vals[1]}、{vals[2]}、{vals[3]}。{P[g]}是最大的 {vals[3]}。",
             "逐一檢查各種分配，只有一種分配滿足「平均」條件。",
             f"因此{P[u]}的數是 {val}。"]
    return pack(kind, seed, stem, 'numeric', fs(val),
                {'sum': S, 'greatest': P[g], 'mean_person': P[q], 'mean_of': [P[r], P[t]],
                 'asked': P[u]}, steps)


# ---------------------------------------------------------------- ch3_k05
def g_ch3_k05(rng, kind, seed):
    r, t = rng.choice(RATES)
    while True:
        p = 20 * rng.randint(5, 20)
        c = 10 * rng.randint(1, 6)
        D = p * (1 + r) - 2 * (p - c)
        if D != 0:
            break
    D = Fraction(D)
    ctx = rng.choice(['陶藝體驗課', '攀岩體驗課', '烘焙課程', '電影特映場'])
    stem = (f"兩人同行購買{ctx}，每人的原價相同。方案甲：兩人各折價 {c} 元；"
            f"方案乙：第一人付原價，第二人打{t}。方案乙的總金額比方案甲{more_less(D)} {fs(abs(D))} 元。"
            f"請問每人的原價是多少元？")
    steps = ["設每人原價 x 元。",
             f"方案甲總額 2(x-{c})，方案乙總額 x + {fs(r)}x。",
             f"列式：(x + {fs(r)}x) - 2(x-{c}) = {fs(D)}，解得 x = {p}。"]
    return pack(kind, seed, stem, 'numeric', fs(p),
                {'fixed_discount': c, 'rate': fs(r), 'total_difference_b_minus_a': fs(D)}, steps)


# ---------------------------------------------------------------- ch3_k06
def g_ch3_k06(rng, kind, seed):
    a, b = rng.sample(range(2, 10), 2)
    y = rng.randint(3, 15)
    d = rng.randint(2, 8)
    x = y + d
    T = a * x + b * y
    t1, t2 = rng.choice([('選擇題', '計算題'), ('是非題', '填充題'), ('單選題', '簡答題')])
    stem = (f"一份測驗只有{t1}與{t2}。{t1}每題 {a} 分，{t2}每題 {b} 分，"
            f"{t1}比{t2}多 {d} 題。全部答對時共得 {T} 分。請問這份測驗共有幾題？")
    steps = [f"設{t2}有 y 題，則{t1}有 y+{d} 題。",
             f"列式：{a}(y+{d}) + {b}y = {T}，解得 y = {y}。",
             f"總題數 = {y} + {x} = {x + y} 題。"]
    return pack(kind, seed, stem, 'numeric', fs(x + y),
                {'points_a': a, 'points_b': b, 'count_difference': d, 'total_points': T}, steps)


# ---------------------------------------------------------------- ch3_k07
def g_ch3_k07(rng, kind, seed):
    u = rng.randint(6, 15)
    r = rng.randint(2, u - 2)
    q0 = rng.randint(10, 30)
    ns = q0 + rng.randint(3, 25)
    F = (u - r) * ns + r * q0
    place, unit = rng.choice([('共享工作室', '小時'), ('3D 列印工坊', '小時'),
                              ('自助洗衣店', '次'), ('桌遊空間', '小時')])
    stem = (f"{place}有兩種收費方式。方案甲：月費 {F} 元，可使用前 {q0} {unit}，"
            f"超過的部分每{unit}加收 {r} 元。方案乙：不收月費，每{unit} {u} 元。"
            f"當使用量超過 {q0} {unit}且兩方案的費用恰好相同時，使用量是多少{unit}？")
    steps = [f"設使用 x {unit}（x > {q0}）：甲 = {F} + {r}(x-{q0})，乙 = {u}x。",
             f"令兩者相等，解得 x = {ns}。",
             f"檢查 {ns} > {q0}，且 {q0} {unit}內乙的費用最多 {u * q0} < {F}，未達甲的月費，故只有一個交點。"]
    return pack(kind, seed, stem, 'numeric', fs(ns),
                {'monthly_fee': F, 'included': q0, 'extra_rate': r, 'unit_price': u, 'unit': unit}, steps)


# ---------------------------------------------------------------- ch3_e01
def g_ch3_e01(rng, kind, seed):
    while True:
        pa = 10 * rng.randint(4, 12)
        pb = 10 * rng.randint(4, 12)
        if pa != pb:
            break
    disc = 10 * rng.randint(1, 3)
    pc = pa + pb - disc
    z = rng.randint(3, 15)
    na = rng.randint(3, 20)
    nb = rng.randint(3, 20)
    a = na + z
    b = nb + z
    T = pa * na + pb * nb + pc * z
    stem = (f"社區科學節有甲館與乙館。每位參加者恰買一種票：只進甲館 {pa} 元、只進乙館 {pb} 元，"
            f"或兩館通票 {pc} 元。結果進入甲館的共有 {a} 人（含通票）、進入乙館的共有 {b} 人（含通票），"
            f"票房收入共 {T} 元。請問共有幾位不同的參加者？")
    steps = [f"設通票有 z 人，則只買甲館 {a}-z 人、只買乙館 {b}-z 人。",
             f"列式：{pa}({a}-z) + {pb}({b}-z) + {pc}z = {T}，解得 z = {z}。",
             f"總人數 = {a} + {b} - {z} = {a + b - z}。"]
    return pack(kind, seed, stem, 'numeric', fs(a + b - z),
                {'price_a': pa, 'price_b': pb, 'price_both': pc, 'count_a': a,
                 'count_b': b, 'revenue': T}, steps)


# ---------------------------------------------------------------- ch3_l01
def g_ch3_l01(rng, kind, seed):
    f = rng.randint(30, 60)
    e = rng.choice([5, 8, 10, 12])
    t0 = rng.randint(2, 4)
    w = rng.choice([1, 2])
    bb = rng.randint(4, 10)
    k = rng.randint(3, 5)
    cap = bb * k
    capped = rng.random() < 0.4
    steps_n = k + rng.randint(1, 3) if capped else rng.randint(1, k - 1)
    if rng.random() < 0.75:
        extra = rng.choice([Fraction(m, 2) for m in range(1, 2 * w)])
    else:
        extra = Fraction(0)
    d = Fraction(t0) + steps_n * w + extra
    full = (d - t0) // w
    bonus = min(cap, bb * full)
    total = f + bonus + e
    stem = (f"外送員每完成一單可得固定費 {f} 元。距離獎金規則：送餐距離不超過 {t0} 公里不給獎金；"
            f"超過 {t0} 公里的部分，每滿 {w} 公里加 {bb} 元（不足 {w} 公里的部分不算），"
            f"距離獎金最多 {cap} 元。此外每單另加給雨天津貼 {e} 元。"
            f"某一單的送餐距離為 {dec(d)} 公里，這一單共可得多少元？")
    steps = [f"超出部分 = {dec(d)} - {t0} = {dec(d - t0)} 公里，完整的 {w} 公里有 {full} 段。",
             f"距離獎金 = min({cap}, {bb}×{full}) = {bonus} 元。",
             f"總額 = {f} + {bonus} + {e} = {total} 元。"]
    return pack(kind, seed, stem, 'numeric', fs(total),
                {'base_fee': f, 'threshold_km': t0, 'step_km': w, 'step_bonus': bb,
                 'bonus_cap': cap, 'add_on': e, 'distance_km': dec(d)}, steps)


# ---------------------------------------------------------------- ch3_l02
def g_ch3_l02(rng, kind, seed):
    f = rng.randint(30, 50)
    e = rng.choice([5, 10, 15])
    per = f + e
    b1 = 10 * rng.randint(3, 5)
    b2 = b1 + 10 * rng.randint(3, 5)
    b3 = b2 + 10 * rng.randint(3, 5)
    r1 = 100 * rng.randint(2, 4)
    r2 = r1 + 100 * rng.randint(3, 6)
    r3 = r2 + 100 * rng.randint(4, 8)
    tiers = [(1, b1, 0), (b1 + 1, b2, r1), (b2 + 1, b3, r2), (b3 + 1, b3 + 40, r3)]
    lo_t, hi_t, R = tiers[rng.randrange(4)]
    width = rng.randint(4, 8)
    lo = rng.randint(lo_t, hi_t - width)
    hi = lo + width
    n = rng.randint(lo, hi)
    M = 5 * rng.randint(20, 80)
    P = n * per + M + R
    table = {'headers': ['當月完成件數', '額外獎金（元）'],
             'rows': [[f'1～{b1}', '0'], [f'{b1 + 1}～{b2}', str(r1)],
                      [f'{b2 + 1}～{b3}', str(r2)], [f'{b3 + 1}以上', str(r3)]]}
    stem = (f"某配送員每完成一件任務可得基本費 {f} 元，另加給 {e} 元；月底另有里程費合計 {M} 元；"
            f"再依當月完成件數領取一筆額外獎金（見表）。已知本月完成件數在 {lo} 到 {hi} 件之間（含），"
            f"本月實領共 {P} 元。請問本月完成幾件任務？")
    steps = [f"件數 {lo}～{hi} 都落在同一個獎金級距，額外獎金為 {R} 元。",
             f"每件 {f} + {e} = {per} 元，列式：{per}n + {M} + {R} = {P}。",
             f"解得 n = {n}，且在 {lo}～{hi} 內。"]
    return pack(kind, seed, stem, 'numeric', fs(n),
                {'base_fee': f, 'add_on': e, 'mileage_total': M, 'payout': P,
                 'count_range': [lo, hi]}, steps, table_data=table)


_G = {
    '33_b01': g_33_b01, '33_b02': g_33_b02, '33_b03': g_33_b03, '33_b04': g_33_b04,
    '33_b05': g_33_b05, '33_b06': g_33_b06, '33_m01': g_33_m01, '33_m02': g_33_m02,
    'ch3_k05': g_ch3_k05, 'ch3_k06': g_ch3_k06, 'ch3_k07': g_ch3_k07,
    'ch3_e01': g_ch3_e01, 'ch3_l01': g_ch3_l01, 'ch3_l02': g_ch3_l02,
}

KINDS = list(_G)


def generate(kind, seed):
    if kind not in _G:
        raise ValueError(f"unknown kind: {kind}")
    rng = Random(f"{kind}:{seed}")
    return _G[kind](rng, kind, seed)