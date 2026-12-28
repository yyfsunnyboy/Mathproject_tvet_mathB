import random
from fractions import Fraction as F


def fs(v):
    v = F(v)
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def solve2(a1, b1, c1, a2, b2, c2):
    """Solve a1*x+b1*y=c1, a2*x+b2*y=c2 exactly (nonsingular only)."""
    a1, b1, c1, a2, b2, c2 = map(F, (a1, b1, c1, a2, b2, c2))
    d = a1 * b2 - a2 * b1
    assert d != 0
    return (c1 * b2 - c2 * b1) / d, (a1 * c2 - a2 * c1) / d


def nf(key, label):
    return {"key": key, "label": label, "mode": "numeric"}


def pack(kind, seed, stem, answer, givens, steps, fields=None, choices=None,
         table=None, mode="multi_field"):
    return {
        "kind": kind, "seed": seed, "stem": stem, "answer_mode": mode,
        "answer": answer, "givens": givens, "reference_steps": steps,
        "fields": fields, "choices": choices, "table_data": table,
    }


def aff(a, b, c):
    parts = []
    if a:
        parts.append(("" if a == 1 else str(a)) + "x")
    if b:
        parts.append(("" if b == 1 else str(b)) + "y")
    s = "+".join(parts)
    if c:
        s += "+" + str(c)
    return s


# ---------------------------------------------------------------- b01
def g_b01(kind, seed, r):
    pairs = [("原子筆", "自動鉛筆", "支"), ("蘋果", "橘子", "顆"),
             ("便當", "飲料", "份"), ("筆記本", "資料夾", "本"),
             ("包子", "饅頭", "個")]
    n1, n2, u = r.choice(pairs)
    p, q = r.sample(range(8, 61), 2)
    a, b = r.sample(range(3, 31), 2)
    n, cost = a + b, p * a + q * b
    x, y = solve2(1, 1, n, p, q, cost)
    assert (x, y) == (a, b) and x > 0 and y > 0
    stem = (f"合作社今天共賣出 {n} {u}{n1}與{n2}，其中{n1}每{u} {p} 元，"
            f"{n2}每{u} {q} 元，總共收入 {cost} 元。\n"
            f"請問{n1}與{n2}各賣出多少{u}？")
    return pack(kind, seed, stem, {"part_1": fs(x), "part_2": fs(y)},
                {"p": p, "q": q, "total": n, "income": cost},
                [f"設{n1} x {u}、{n2} y {u}", f"x+y={n}", f"{p}x+{q}y={cost}",
                 "解聯立方程式"],
                [nf("part_1", f"{n1}（{u}）"), nf("part_2", f"{n2}（{u}）")])


# ---------------------------------------------------------------- b02
def g_b02(kind, seed, r):
    while True:
        a1, b1, a2, b2 = [r.randint(1, 4) for _ in range(4)]
        if a1 * b2 - a2 * b1 != 0:
            break
    A, B = r.sample([5 * k for k in range(2, 15)], 2)
    W1, W2 = a1 * A + b1 * B, a2 * A + b2 * B
    x, y = solve2(a1, b1, W1, a2, b2, W2)
    assert (x, y) == (A, B)
    stem = (f"甲球每個重量相同，乙球每個重量也相同。\n"
            f"天平一：左盤放 {a1} 個甲球與 {b1} 個乙球，右盤放 {W1} 公克砝碼，恰好平衡。\n"
            f"天平二：左盤放 {a2} 個甲球與 {b2} 個乙球，右盤放 {W2} 公克砝碼，恰好平衡。\n"
            f"請問 1 個甲球加 1 個乙球共重多少公克？")
    return pack(kind, seed, stem, {"part_1": fs(x + y)},
                {"coef1": (a1, b1), "coef2": (a2, b2), "W1": W1, "W2": W2},
                [f"設甲 x 公克、乙 y 公克", f"{a1}x+{b1}y={W1}", f"{a2}x+{b2}y={W2}",
                 "解出 x、y 後相加"],
                [nf("part_1", "甲球＋乙球的重量（公克）")])


# ---------------------------------------------------------------- b03
def g_b03(kind, seed, r):
    while True:
        a, b, c = r.randint(1, 3), r.randint(1, 3), r.randint(0, 5)
        if 1 + b - a != 0:
            break
    x0, y0 = r.sample(range(1, 16), 2)
    z = a * x0 + b * y0 + c
    M1, M2 = x0 + y0, y0 + z
    T = M1 + M2
    x, y = solve2(1, 1, M1, 1 + a, 2 + b, T - c)
    assert (x, y) == (x0, y0)
    e = aff(a, b, c)
    stem = (f"下面是一個數字塔，每個數都等於它正下方相鄰兩數的和。\n"
            f"第三層：{T}\n"
            f"第二層：{M1}　？\n"
            f"第一層：x　y　{e}\n"
            f"請求出 x 與 y 的值。")
    return pack(kind, seed, stem, {"part_1": fs(x), "part_2": fs(y)},
                {"a": a, "b": b, "c": c, "M1": M1, "T": T},
                [f"x+y={M1}", f"第二層右格為 y+({e})", f"頂端：x+2y+({e})={T}",
                 "整理後解聯立方程式"],
                [nf("part_1", "x"), nf("part_2", "y")])


# ---------------------------------------------------------------- b04
def g_b04(kind, seed, r):
    for _ in range(10000):
        k = r.randint(3, 5)
        c = r.randint(6, 15)
        A = k * c
        j = r.randint(2, k - 1)
        n = r.randint(2, 10)
        d = A + n - j * (c + n)
        if 28 <= A <= 55 and 1 <= d <= 20:
            break
    SA, SC = solve2(1, -k, 0, 1, -j, j * n + d - n)
    assert (SA, SC) == (A, c)
    stem = (f"今年爸爸的年齡是孩子的 {k} 倍。{n} 年後，爸爸的年齡會比孩子那時年齡的 "
            f"{j} 倍多 {d} 歲。\n請問今年爸爸與孩子各幾歲？")
    return pack(kind, seed, stem, {"part_1": fs(SA), "part_2": fs(SC)},
                {"k": k, "j": j, "n": n, "d": d},
                [f"設爸爸 x 歲、孩子 y 歲", f"x={k}y", f"x+{n}={j}(y+{n})+{d}",
                 "代入解出 y，再求 x"],
                [nf("part_1", "爸爸今年年齡（歲）"), nf("part_2", "孩子今年年齡（歲）")])


# ---------------------------------------------------------------- m01
def g_m01(kind, seed, r):
    p, q = r.choice([(1, 2), (1, 3), (2, 3), (3, 4), (1, 4)])
    r1 = r.randint(2, 4)
    mult = r.randint(2, 7)
    kids = q * mult
    adults = r.randint(4, 20)
    N = adults + kids
    R = r1 * adults + p * mult
    x, y = solve2(1, 1, N, r1, F(p, q), R)
    assert (x, y) == (adults, kids)
    stem = (f"露營活動共有 {N} 人，包含大人與小孩。準備的饅頭恰好吃完，共 {R} 個。\n"
            f"每位大人吃 {r1} 個，每 {q} 位小孩合吃 {p} 個。\n"
            f"請問大人與小孩各有幾人？")
    return pack(kind, seed, stem, {"part_1": fs(x), "part_2": fs(y)},
                {"adult_rate": r1, "kid_rate": f"{p}/{q}", "N": N, "R": R},
                ["設大人 x 人、小孩 y 人", f"x+y={N}", f"{r1}x+({p}/{q})y={R}",
                 "解聯立方程式"],
                [nf("part_1", "大人（人）"), nf("part_2", "小孩（人）")])


# ---------------------------------------------------------------- m02
def g_m02(kind, seed, r):
    a = r.randint(1, 8)
    b = r.randint(a + 1, 9)
    s = a + b
    k = r.randint(2, 6)
    R = 9 * k * (b - a)
    d = F(R, 9 * k)
    bb, aa = (s + d) / 2, (s - d) / 2
    assert bb.denominator == 1 and aa.denominator == 1 and aa >= 1
    P = int(10 * aa + bb)
    assert P == 10 * a + b
    stem = (f"某商品的標價是兩位數的整數元，十位數字與個位數字的和為 {s}。\n"
            f"結帳時店員把兩個數字顛倒輸入，使 {k} 件商品每件都多收了錢，"
            f"事後共退還顧客 {R} 元。\n請問這項商品原本的標價是多少元？")
    return pack(kind, seed, stem, {"part_1": fs(P)},
                {"digit_sum": s, "items": k, "refund": R},
                ["設原價十位 x、個位 y", f"x+y={s}",
                 f"(10y+x)-(10x+y)=9(y-x)，{k} 件共 {R} 元", f"y-x={fs(d)}",
                 "解出 x、y 再組成原價"],
                [nf("part_1", "原本標價（元）")])


# ---------------------------------------------------------------- k04
def g_k04(kind, seed, r):
    items = [("飯糰", "豆漿"), ("鉛筆", "橡皮擦"), ("蘋果", "香蕉"),
             ("貼紙", "尺"), ("餅乾", "果汁")]
    n1, n2 = r.choice(items)
    pa, pb = r.sample(range(5, 61), 2)
    while True:
        a1, b1, a2, b2 = [r.randint(1, 6) for _ in range(4)]
        if a1 * b2 - a2 * b1 != 0:
            break
    c1, c2 = a1 * pa + b1 * pb, a2 * pa + b2 * pb
    x, y = solve2(a1, b1, c1, a2, b2, c2)
    assert (x, y) == (pa, pb)
    stem = (f"小美買了 {a1} 個{n1}和 {b1} 個{n2}，共付 {c1} 元。\n"
            f"小華買了 {a2} 個{n1}和 {b2} 個{n2}，共付 {c2} 元。\n"
            f"（同一種商品單價相同）請問{n1}與{n2}每個各多少元？")
    return pack(kind, seed, stem, {"part_1": fs(x), "part_2": fs(y)},
                {"buy1": (a1, b1, c1), "buy2": (a2, b2, c2)},
                [f"{a1}x+{b1}y={c1}", f"{a2}x+{b2}y={c2}", "消去一個未知數後求解"],
                [nf("part_1", f"{n1}單價（元）"), nf("part_2", f"{n2}單價（元）")])


# ---------------------------------------------------------------- k05
def g_k05(kind, seed, r):
    u = r.randint(2, 9)
    s0, t0 = 3 * u, 4 * u
    m = r.choice([1, 2])
    if m == 1:
        c = u
        rel = f"三角形的邊長比正方形的邊長多 {u} 公分"
    else:
        c = -2 * u
        rel = f"三角形的邊長比正方形邊長的 2 倍少 {2 * u} 公分"
    assert t0 - m * s0 == c
    s, t = solve2(4, -3, 0, -m, 1, c)
    assert (s, t) == (s0, t0) and s > 0 and t > 0
    stem = (f"一個正三角形與一個正方形的周長相同。{rel}。\n"
            f"請求出正方形邊長、正三角形邊長，以及它們共同的周長。")
    return pack(kind, seed, stem,
                {"part_1": fs(s), "part_2": fs(t), "part_3": fs(4 * s)},
                {"m": m, "c": c},
                ["設正方形邊長 x、三角形邊長 y", "周長相等：4x=3y",
                 f"y={m}x{'+' if c > 0 else '-'}{abs(c)}" if m == 1 else
                 f"y=2x-{abs(c)}", "解出 x、y，再算周長 4x"],
                [nf("part_1", "正方形邊長（公分）"), nf("part_2", "正三角形邊長（公分）"),
                 nf("part_3", "周長（公分）")])


# ---------------------------------------------------------------- e01
def g_e01(kind, seed, r):
    # Equal half-rate comparison makes the price difference recoverable without a supplied total.
    low=100*r.randint(2,12)
    diff=100*r.randint(1,12)
    high=low+diff
    sp=r.choice([5,10,15,20,25])
    rp=2*sp
    gap=F(sp*diff,100)
    stem=(f"某商店提供兩種折扣。甲方案：只有價格較低的那件商品減價 {rp}%，另一件不打折。"
          f"乙方案：兩件商品一律減價 {sp}%。\n"
          f"購買兩件原價不同的商品，甲方案比乙方案多付 {fs(gap)} 元。兩件商品的原價相差多少元？")
    return pack(kind,seed,stem,{"part_1":fs(diff)},
                {"rp":rp,"sp":sp,"gap":fs(gap)},
                ["設較高、較低原價為 x、y。","比較兩方案付款差，利用折扣率關係消去總額。",
                 f"付款差 = {sp}% × (x-y)，故用付款差除以 {sp}% 得價差。"],
                [nf("part_1","原價相差（元）")])

def g_l01(kind, seed, r):
    t1 = 10 * r.randint(5, 10)
    t2 = t1 + 10 * r.randint(5, 15)
    r1 = r.randint(2, 4)
    r2 = r1 + r.randint(1, 2)
    r3 = r2 + r.randint(1, 3)
    base = 50 * r.randint(0, 3)
    band = r.choice([2, 3])
    if band == 2:
        U = r.randint(t1 + 1, t2)
    else:
        U = r.randint(t2 + 1, t2 + 80)

    def fee(u):
        return (base + r1 * min(u, t1) + r2 * max(0, min(u, t2) - t1)
                + r3 * max(0, u - t2))

    Fee = fee(U)
    rem = Fee - base
    if band == 2:
        rem2 = rem - r1 * t1
        sol = t1 + F(rem2, r2)
        cond = f"已知本月用電量超過 {t1} 度，但不超過 {t2} 度。"
    else:
        rem2 = rem - r1 * t1 - r2 * (t2 - t1)
        sol = t2 + F(rem2, r3)
        cond = f"已知本月用電量超過 {t2} 度。"
    assert sol == U and fee(U) == Fee
    rows = [[f"0～{t1} 度", f"每度 {r1} 元"],
            [f"超過 {t1}～{t2} 度的部分", f"每度 {r2} 元"],
            [f"超過 {t2} 度的部分", f"每度 {r3} 元"]]
    stem = (f"某地電費由基本費 {base} 元加上分段用電費組成，分段費率如下：\n"
            + "\n".join(f"・{a}：{b}" for a, b in rows)
            + f"\n小林家本月電費共 {Fee} 元。{cond}\n請問本月用電多少度？")
    return pack(kind, seed, stem, {"part_1": fs(sol)},
                {"t1": t1, "t2": t2, "rates": (r1, r2, r3), "base": base, "fee": Fee},
                ["先扣除基本費", "扣掉已滿的前面各段費用", "剩餘金額 ÷ 該段費率，再加上該段起點"],
                [nf("part_1", "用電量（度）")],
                table={"headers": ["用電區間", "費率"], "rows": rows})


# ---------------------------------------------------------------- l02
def g_l02(kind, seed, r):
    for _ in range(20000):
        t1 = 10 * r.randint(10, 15)
        t2 = t1 + 10 * r.randint(10, 20)
        r1 = r.randint(2, 4)
        r2 = r1 + r.randint(1, 2)
        r3 = r2 + r.randint(1, 3)
        U0 = r.randint(t1 + 10, t2 + 100)
        a = r.randint(1, 4)
        b = r.randint(1, 5)
        if a == b:
            continue
        D = r.randint(8, 14)
        if U0 - (a + b) * D < 0:
            continue

        def fee(u):
            return (r1 * min(u, t1) + r2 * max(0, min(u, t2) - t1)
                    + r3 * max(0, u - t2))

        x0, y0 = r.randint(1, D), r.randint(1, D)
        S = fee(U0) - fee(U0 - a * x0 - b * y0)
        true = [(x, y) for x in range(1, D + 1) for y in range(1, D + 1)
                if fee(U0) - fee(U0 - a * x - b * y) == S]
        if (x0, y0) in true and 2 <= len(true) <= 3:
            break
    else:
        raise RuntimeError("no parameters")
    tset = set(true)
    cand = []
    for (x, y) in true:
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1), (1, 1), (-1, -1)]:
            q = (x + dx, y + dy)
            if 1 <= q[0] <= D and 1 <= q[1] <= D and q not in tset and q not in cand:
                cand.append(q)
    r.shuffle(cand)
    need = 5 - len(true)
    dis = cand[:need]
    while len(dis) < need:
        q = (r.randint(1, D), r.randint(1, D))
        if q not in tset and q not in dis:
            dis.append(q)
    opts = true + dis
    r.shuffle(opts)
    labels = "ABCDE"
    choices = [{"label": labels[i], "text": f"甲少開 {x} 夜、乙少開 {y} 夜"}
               for i, (x, y) in enumerate(opts)]
    answer = sorted(labels[i] for i, p in enumerate(opts) if p in tset)
    rows = [[f"0～{t1} 度", f"每度 {r1} 元"],
            [f"超過 {t1}～{t2} 度的部分", f"每度 {r2} 元"],
            [f"超過 {t2} 度的部分", f"每度 {r3} 元"]]
    stem = ("某住戶的電費依分段費率計算（不含基本費）：\n"
            + "\n".join(f"・{p}：{q}" for p, q in rows)
            + f"\n本月若不調整，預計用電 {U0} 度。甲電器每夜耗電 {a} 度，乙電器每夜耗電 {b} 度。"
              f"本月可讓甲電器少開 x 夜、乙電器少開 y 夜（x、y 都是 1 到 {D} 的整數）。\n"
              f"若要使本月電費恰好減少 {S} 元，下列哪些 (x, y) 可行？（可複選）")
    return pack(kind, seed, stem, answer,
                {"t1": t1, "t2": t2, "rates": (r1, r2, r3), "U0": U0, "a": a, "b": b,
                 "D": D, "saving": S, "true_pairs": sorted(true)},
                ["電費隨用電量嚴格遞增，故省下金額相同代表減少的度數相同",
                 "求出省下 S 元所需的減少度數 R（逐段計算）", f"解 {a}x+{b}y=R，1≤x,y≤{D}",
                 "逐一檢查各選項是否滿足"],
                choices=choices, table={"headers": ["用電區間", "費率"], "rows": rows},
                mode="multi_choice")


GEN = {
    "13_b01": g_b01, "13_b02": g_b02, "13_b03": g_b03, "13_b04": g_b04,
    "13_m01": g_m01, "13_m02": g_m02, "ch1_k04": g_k04, "ch1_k05": g_k05,
    "ch1_e01": g_e01, "ch1_l01": g_l01, "ch1_l02": g_l02,
}


def generate(kind, seed):
    if kind not in GEN:
        raise ValueError(f"unknown kind: {kind}")
    rng = random.Random(f"{kind}|{seed}")  # string seeding is stable across runs
    return GEN[kind](kind, seed, rng)
