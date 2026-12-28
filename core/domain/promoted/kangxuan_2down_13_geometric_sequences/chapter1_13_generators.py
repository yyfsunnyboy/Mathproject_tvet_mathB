import random
from fractions import Fraction
from math import gcd, isqrt


def fs(x):
    return str(Fraction(x))


def sq(t):
    return ", ".join(x if isinstance(x, str) else fs(x) for x in t)


def dec(x):
    x = Fraction(x)
    for p in range(0, 7):
        y = x * 10 ** p
        if y.denominator == 1:
            n = int(y)
            s = str(abs(n)).rjust(p + 1, "0")
            if p:
                s = s[:-p] + "." + s[-p:]
            return ("-" if n < 0 else "") + s
    raise ValueError("not terminating")


def rad(c, m):
    if c == 0:
        return "0"
    if c == 1:
        return "sqrt(%d)" % m
    if c == -1:
        return "-sqrt(%d)" % m
    return "%d*sqrt(%d)" % (c, m)


def radz(c, m):
    s = "-" if c < 0 else ""
    a = abs(c)
    return s + ("" if a == 1 else str(a)) + "√" + str(m)


def lin(a, b):
    s = "x" if a == 1 else "-x" if a == -1 else "%dx" % a
    if b > 0:
        s += "+%d" % b
    elif b < 0:
        s += "-%d" % (-b)
    return s


def isgeo(t):
    t = [Fraction(v) for v in t]
    return all(v != 0 for v in t) and all(t[i] * t[i + 2] == t[i + 1] ** 2 for i in range(len(t) - 2))


YN = [{"label": "A", "text": "正確"}, {"label": "B", "text": "不正確"}]


def yn(truth):
    return [dict(c) for c in YN], ("A" if truth else "B")


def res(stem, mode, answer, givens, steps, fields=None, choices=None, table=None):
    return dict(stem=stem, mode=mode, answer=answer, givens=givens, steps=steps,
                fields=fields, choices=choices, table=table)


def fld(key, label, mode="number"):
    return {"key": key, "label": label, "mode": mode}


def g_b01a(R):
    r = R.choice([-2, -3, -4, -5])
    a = R.choice([-1, 1]) * R.randint(1, 5)
    n = R.choice([4, 5])
    t = [a * r ** i for i in range(n)]
    stem = "已知 %s 是一個等比數列，且各項正負相間。求這個數列的公比。" % sq(t)
    return res(stem, "number", fs(r),
               {"terms": t, "is_geometric": True, "signs_alternate": True},
               ["公比等於後項除以前項", "%d ÷ %d = %s" % (t[1], t[0], fs(r))])


def g_b01b(R):
    truth = R.random() < 0.5
    if truth:
        if R.random() < 0.5:
            r = R.choice([2, 3, 4])
            a = R.randint(1, 4)
            t = [a * r ** i for i in range(4)]
        else:
            q = R.choice([2, 3])
            a = -R.randint(1, 3) * q ** 3
            t = [a // q ** i for i in range(4)]
    else:
        while True:
            vals = sorted(R.sample(range(1, 31), 4))
            t = [-v for v in reversed(vals)] if R.random() < 0.5 else vals
            if not isgeo(t):
                break
    claim = "這個數列是等比數列"
    stem = "有一個數列：%s。判斷下列敘述是否正確：「%s。」" % (sq(t), claim)
    ch, ans = yn(isgeo(t))
    ratios = [str(Fraction(t[i + 1], t[i])) for i in range(3)]
    return res(stem, "single_choice", ans,
               {"terms": t, "claim": "the sequence is geometric", "terms_increasing": True},
               ["依序計算後項除以前項：" + "、".join(ratios),
                "商全部相同才是等比數列"], choices=ch)


def g_b01c(R):
    while True:
        r = Fraction(R.choice([-1, 1]) * R.randint(1, 5), R.randint(2, 5))
        a = Fraction(R.choice([-1, 1]) * R.randint(1, 5), R.randint(2, 6))
        t = [a * r ** i for i in range(4)]
        if abs(r) != 1 and any(v.denominator > 1 for v in t):
            break
    stem = "已知 %s 是一個等比數列，求它的公比。" % sq(t)
    return res(stem, "number", fs(r),
               {"terms": [fs(v) for v in t], "is_geometric": True},
               ["公比 = 第2項 ÷ 第1項", "%s ÷ (%s) = %s" % (fs(t[1]), fs(t[0]), fs(r))])


def g_b02a(R):
    r = R.choice([-2, -3, -4])
    a = R.choice([-1, 1]) * R.randint(1, 3)
    t = [a * r ** i for i in range(5)]
    i = R.randint(1, 3)
    known = {i, i + 1}
    shown = [str(t[k]) if k in known else "□" for k in range(5)]
    blanks = [k for k in range(5) if k not in known]
    stem = "等比數列的公比為負數，前 5 項依序為 %s。請填入空格中的數。" % sq(shown)
    fields = [fld("t%d" % (k + 1), "第%d項" % (k + 1)) for k in blanks]
    ans = {"t%d" % (k + 1): str(t[k]) for k in blanks}
    givens = {"length": 5, "known": {str(k + 1): t[k] for k in sorted(known)},
              "blank_positions": [k + 1 for k in blanks], "ratio_negative": True}
    return res(stem, "multi_field", ans, givens,
               ["公比 = %d ÷ %d = %d" % (t[i + 1], t[i], r), "往前除以公比、往後乘以公比"], fields=fields)


def g_b02b(R):
    r = R.choice([2, -2, 3, -3, 4, -4, 5, -5])
    d = Fraction(R.choice([-1, 1]) * R.randint(1, 30), 10)
    t3, t4 = d, d * r
    t2, t1 = d / r, d / r ** 2
    stem = "等比數列共 4 項，依序為 □、□、%s、%s。請以最簡分數或整數填入前兩項。" % (dec(t3), dec(t4))
    fields = [fld("t1", "第1項"), fld("t2", "第2項")]
    return res(stem, "multi_field", {"t1": fs(t1), "t2": fs(t2)},
               {"length": 4, "known": {"3": dec(t3), "4": dec(t4)}, "blank_positions": [1, 2]},
               ["公比 = %s ÷ %s = %d" % (dec(t4), dec(t3), r), "第2項 = 第3項 ÷ 公比，第1項 = 第2項 ÷ 公比"],
               fields=fields)


def g_b02c(R):
    m = R.choice([2, 3, 5, 6, 7, 10, 11])
    c = R.choice([-1, 1]) * R.randint(1, 4)
    r = R.choice([2, 3, -2, -3, 4, -4])
    stem = "等比數列的前 4 項依序為 %s、%s、□、□。請填入第 3、4 項（化為最簡根式）。" % (radz(c, m), radz(c * r, m))
    fields = [fld("t3", "第3項", "expression"), fld("t4", "第4項", "expression")]
    return res(stem, "multi_field", {"t3": rad(c * r * r, m), "t4": rad(c * r ** 3, m)},
               {"length": 4, "known": {"1": rad(c, m), "2": rad(c * r, m)}, "radicand": m,
                "blank_positions": [3, 4]},
               ["公比 = %d" % r, "第3項 = 第2項 × 公比，第4項 = 第3項 × 公比"], fields=fields)


def _nth(R, even):
    r = R.choice([-2, -3, -4, Fraction(-1, 2), Fraction(-1, 3), Fraction(-2, 3), Fraction(-3, 2)])
    a = R.choice([-1, 1]) * R.randint(1, 9)
    n = R.choice([4, 6]) if even else R.choice([5, 7])
    v = a * Fraction(r) ** (n - 1)
    stem = "等比數列的首項為 %d，公比為 %s，求第 %d 項。" % (a, fs(r), n)
    return res(stem, "number", fs(v), {"first_term": a, "ratio": fs(r), "index": n},
               ["a_n = a_1 × r^(n-1)", "a_%d = %d × (%s)^%d = %s" % (n, a, fs(r), n - 1, fs(v))])


def g_b03a(R):
    return _nth(R, True)


def g_b03b(R):
    return _nth(R, False)


def g_b04(R):
    f = R.choice([2, 3, 4, 5])
    k = R.randint(6, 9) if f == 2 else R.randint(4, 6)
    s = R.choice([2, 3, 5, 6, 7])
    X = s * f ** (k - 1)
    stem = ("某影片上架後第 1 小時有 %d 人觀看，之後每過 1 小時，累計觀看人數都變成前一小時的 %d 倍。"
            "第幾小時的觀看人數會是 %d 人？" % (s, f, X))
    return res(stem, "number", str(k), {"start": s, "factor": f, "target": X, "first_hour_index": 1},
               ["第 n 小時人數為 %d × %d^(n-1)" % (s, f), "%d ÷ %d = %d = %d^%d" % (X, s, f ** (k - 1), f, k - 1),
                "n - 1 = %d，所以 n = %d" % (k - 1, k)])


def g_b05(R):
    rs = [2, 3, -2, -3, Fraction(3, 2), Fraction(-2, 3), Fraction(1, 2), Fraction(-3, 2)]
    while True:
        k = R.choice([1, 2, 3, -1, -2])
        m = R.choice([1, 2, -1, -2])
        a = [k, k * m, k * m * m]
        x0 = R.choice([-1, 1]) * R.randint(1, 5)
        r = R.choice(rs)
        den = Fraction(r).denominator
        c = R.choice([-1, 1]) * R.randint(1, 3) * den * den
        t = [Fraction(c), c * Fraction(r), c * Fraction(r) ** 2]
        b = [int(t[i] - a[i] * x0) for i in range(3)]
        D = 2 * a[1] * b[1] - a[0] * b[2] - a[2] * b[0]
        if D != 0:
            break
    N = b[0] * b[2] - b[1] ** 2
    x = Fraction(N, D)
    r = t[1] / t[0]
    es = [lin(a[i], b[i]) for i in range(3)]
    stem = "已知 %s、%s、%s 依序成等比數列，求 x 的值與公比。" % tuple(es)
    return res(stem, "multi_field", {"x": fs(x), "r": fs(r)},
               {"expressions": es, "coefficients": [[a[i], b[i]] for i in range(3)], "terms_nonzero": True},
               ["中間項平方 = 前項 × 後項", "(%s)^2 = (%s)(%s)，x^2 項消去後得一次方程式" % tuple([es[1], es[0], es[2]]),
                "x = %s，公比 = 第2項 ÷ 第1項 = %s" % (fs(x), fs(r))],
               fields=[fld("x", "x 的值"), fld("r", "公比")])


def _cuv(R, cmax=5, umax=4):
    c = R.randint(1, cmax)
    u, v = R.sample(range(1, umax + 1), 2)
    return c, u, v


def g_b06a(R):
    c, u, v = _cuv(R)
    s, t, g = c * u * u, c * v * v, c * u * v
    k = R.randint(1, 5)
    stem = "等比數列 a_n 中，a_%d = %d，a_%d = %d，求 a_%d 的所有可能值，由小到大填入。" % (k, s, k + 2, t, k + 1)
    return res(stem, "multi_field", {"small": str(-g), "large": str(g)},
               {"index_low": k, "value_low": s, "index_high": k + 2, "value_high": t, "ask_index": k + 1,
                "endpoints_positive": True},
               ["a_%d^2 = a_%d × a_%d = %d" % (k + 1, k, k + 2, s * t), "a_%d = ±%d" % (k + 1, g)],
               fields=[fld("small", "較小值"), fld("large", "較大值")])


def g_b06b(R):
    c, u, v = _cuv(R)
    s, t = c * u * u, c * v * v
    r = Fraction(v, u)
    k = R.randint(1, 5)
    stem = "等比數列 a_n 中，a_%d = %d，a_%d = %d，求公比的所有可能值，由小到大填入。" % (k, s, k + 2, t)
    return res(stem, "multi_field", {"small": fs(-r), "large": fs(r)},
               {"index_low": k, "value_low": s, "index_high": k + 2, "value_high": t, "terms_positive": True},
               ["r^2 = %d ÷ %d = %s" % (t, s, fs(r * r)), "r = ±%s" % fs(r)],
               fields=[fld("small", "較小公比"), fld("large", "較大公比")])


def g_b06c(R):
    m = R.choice([2, 2, 4])
    c, u, v = _cuv(R, 4, 3 if m == 4 else 4)
    c *= R.choice([-1, 1])
    s, t = c * u * u, c * v * v
    rho = Fraction(v, u)
    v1 = Fraction(s) / rho ** (m - 1)
    vals = sorted([v1, -v1])
    stem = "等比數列 a_n 中，a_%d = %d，a_%d = %d，求所有可能的首項 a_1，由小到大填入。" % (m, s, m + 2, t)
    return res(stem, "multi_field", {"small": fs(vals[0]), "large": fs(vals[1])},
               {"index_low": m, "value_low": s, "index_high": m + 2, "value_high": t, "first_given_index_even": True},
               ["r^2 = %s，r = ±%s" % (fs(rho * rho), fs(rho)), "a_1 = a_%d ÷ r^%d，兩種 r 的正負號相反" % (m, m - 1)],
               fields=[fld("small", "較小的首項"), fld("large", "較大的首項")])


def g_b07(R):
    c = R.choice([Fraction(v) for v in [-5, -4, -3, -2, 2, 3, 4, 5]] + [Fraction(-1, 2), Fraction(2, 3), Fraction(-3, 2)])
    stem = "五個非零數 a、b、c、d、e 依序成等比數列，且 c = %s，求 a×b×c×d×e。" % fs(c)
    return res(stem, "number", fs(c ** 5), {"length": 5, "middle_index": 3, "middle_value": fs(c)},
               ["a×e = b×d = c^2", "乘積 = c^5 = (%s)^5 = %s" % (fs(c), fs(c ** 5))])


def g_m01(R):
    while True:
        r = Fraction(R.choice([-1, 1]) * R.randint(1, 4), R.randint(1, 3))
        if abs(r) != 1:
            break
    a = R.choice([-1, 1]) * R.randint(1, 5)
    stem = ("等比數列 a_1, a_2, a_3, … 的各項都不為 0，首項 a_1 = %d，公比為 %s。"
            "令 b_1 = a_1a_2，b_2 = a_3a_4，b_3 = a_5a_6，依此類推。求數列 b_1, b_2, b_3, … 的公比。" % (a, fs(r)))
    return res(stem, "number", fs(r ** 4), {"a1": a, "ratio": fs(r), "pairing": "disjoint adjacent pairs (1,2),(3,4),(5,6)"},
               ["b_(n+1) ÷ b_n = (a_(2n+1)a_(2n+2)) ÷ (a_(2n-1)a_(2n)) = r^4", "r^4 = %s" % fs(r ** 4)])


def g_m02(R):
    p = R.choice([2, 3, 5, 7, 11, 13])
    stem = ("三個正整數 a、b、c 依序成等比數列，a 與 c 不相等，且 a×c 的正平方根為 %d。"
            "求 a、c 中較小的數與較大的數。" % p)
    return res(stem, "multi_field", {"small": "1", "large": str(p * p)},
               {"geometric_mean": p, "positive_integers": True, "endpoints_distinct": True, "middle_is_prime": True},
               ["a×c = %d，%d 是質數，所以因數組只有 1×%d 或兩端相等" % (p * p, p, p * p), "a、c 不相等，所以是 1 與 %d" % (p * p)],
               fields=[fld("small", "較小的數"), fld("large", "較大的數")])


def g_c05(R):
    c = R.choice([-1, 1]) * R.randint(2, 9) if R.random() < 0.8 else R.choice([-1])
    t = sq([c] * 5)
    kinds = [("數列 %s 既是等差數列，也是等比數列。" % t, True),
             ("數列 %s 的公差為 0，公比為 1。" % t, True),
             ("數列 %s 是等差數列，但不是等比數列。" % t, False),
             ("數列 %s 是等比數列，但不是等差數列。" % t, False),
             ("數列 %s 的公比為 %d。" % (t, c), False)]
    if c == 1:
        kinds = kinds[:4]
    stmt, truth = R.choice(kinds)
    ch, ans = yn(truth)
    return res("判斷下列敘述是否正確：「%s」" % stmt, "single_choice", ans,
               {"terms": [c] * 5, "statement": stmt, "terms_nonzero": True},
               ["相鄰兩項的差都是 0，是等差數列，公差 0", "相鄰兩項的商都是 1，是等比數列，公比 1"], choices=ch)


def g_c06(R):
    c = R.choice([-1, 1]) * R.randint(1, 4)
    u, v = R.sample(range(1, 5), 2)
    a, b, g = c * u * u, c * v * v, abs(c) * u * v
    typ = R.choice(["both", "opp", "pos", "neg", "wrong"])
    if typ == "both":
        cl, truth = "x 可以是 %d，也可以是 %d" % (g, -g), True
    elif typ == "opp":
        cl, truth = "x 有兩個可能值，且兩者互為相反數", True
    elif typ == "pos":
        cl, truth = "x 只能是 %d" % g, False
    elif typ == "neg":
        cl, truth = "x 只能是 %d" % (-g), False
    else:
        h = g + R.choice([1, 2, 3])
        cl, truth = "x 可以是 %d，也可以是 %d" % (h, -h), False
    ch, ans = yn(truth)
    return res("已知 %d、x、%d 依序成等比數列。判斷下列敘述是否正確：「%s。」" % (a, b, cl),
               "single_choice", ans,
               {"first": a, "last": b, "unknown_position": 2, "claim": cl, "terms_same_sign": True},
               ["x^2 = (%d)(%d) = %d" % (a, b, a * b), "x = ±%d，兩個符號都可以，且 x 不為 0" % g], choices=ch)


def g_u04(R):
    r = Fraction(R.choice([2, 3, -2, -3, Fraction(1, 2), Fraction(-1, 2), Fraction(3, 2), Fraction(-2, 3)]))
    c = R.choice([-1, 1]) * R.randint(1, 3)
    a = c * r.denominator ** 3
    t = [a * r ** i for i in range(4)]
    k = R.choice([2, 3, -2, -3, 5])
    names = ["把這個數列的項反過來排列", "把每一項都變成相反數", "把每一項都乘以 %d" % k, "把每一項都換成它的倒數"]
    true = [1 / r, r, r, 1 / r]
    false = [r, -r, k * r, -1 / r]
    ci = R.randrange(4)
    claims = [true[i] if i == ci else false[i] for i in range(4)]
    order = list(range(4))
    R.shuffle(order)
    choices, ans = [], None
    texts = []
    for pos, i in enumerate(order):
        lab = "ABCD"[pos]
        tx = "%s，新數列的公比為 %s" % (names[i], fs(claims[i]))
        texts.append(tx)
        choices.append({"label": lab, "text": tx})
        if i == ci:
            ans = lab
    stem = "等比數列 %s, … 的各項都不為 0。下列哪一個敘述正確？" % sq(t)
    return res(stem, "single_choice", ans,
               {"terms": [fs(v) for v in t], "multiplier": k,
                "options": [{"transform": names[i], "claimed_ratio": fs(claims[i])} for i in order]},
               ["原公比 r = %s" % fs(r), "反過來與取倒數的公比是 1/r，取相反數與乘常數的公比仍是 r"], choices=choices)


def g_u05(R):
    sg = {1: "正數", -1: "負數"}
    cn = {"pos": "一定是正數", "neg": "一定是負數", "any": "可能是正數，也可能是負數"}

    def at(s1, s2, c):
        return {"pos": s1 < 0 < s2, "neg": s1 > 0 > s2, "any": s1 == s2}[c]

    def gt(s1, c):
        return {"pos": s1 > 0, "neg": s1 < 0, "any": False}[c]

    target = R.randrange(4)
    pool = []
    for s1 in (1, -1):
        for s2 in (1, -1):
            for c1 in cn:
                for c2 in cn:
                    x, y = at(s1, s2, c1), gt(s1, c2)
                    o = 0 if x and y else 1 if x else 2 if y else 3
                    if o == target:
                        pool.append((s1, s2, c1, c2))
    s1, s2, c1, c2 = R.choice(pool)
    stem = ("有一個等差數列和一個等比數列，兩者的第 1 項都是%s，第 2 項都是%s（等比數列各項不為 0）。"
            "(1) 等差數列的第 3 項 a_3 %s。(2) 等比數列的第 3 項 a_3 %s。哪一個選項正確？"
            % (sg[s1], sg[s2], cn[c1], cn[c2]))
    texts = ["(1)(2) 都正確", "只有 (1) 正確", "只有 (2) 正確", "(1)(2) 都不正確"]
    choices = [{"label": "ABCD"[i], "text": texts[i]} for i in range(4)]
    return res(stem, "single_choice", "ABCD"[target],
               {"first_sign": "positive" if s1 > 0 else "negative", "second_sign": "positive" if s2 > 0 else "negative",
                "statement_1": {"sequence": "arithmetic", "claim_on_a3": c1},
                "statement_2": {"sequence": "geometric", "claim_on_a3": c2}},
               ["等差：a_3 = 2a_2 - a_1；等比：a_3 = a_2^2 ÷ a_1，正負號與 a_1 相同",
                "逐一判斷 (1)(2) 後選出對應選項"], choices=choices)


def g_k07(R):
    f = R.choice([2, 3, 4, 5])
    k = R.randint(6, 9) if f == 2 else R.randint(5, 7)
    s = R.choice([2, 3, 4, 5, 6, 7])
    vals = [s, s * f, s * f * f]
    X = s * f ** (k - 1)
    rows = [[str(i + 1), str(vals[i])] for i in range(3)]
    stem = ("某遊戲中的魔法藤蔓，每一期的長度都是前一期的固定倍數。下表是前 3 期的長度（公分）。"
            "第幾期的長度會是 %d 公分？" % X)
    return res(stem, "number", str(k), {"table_rows": rows, "target": X, "constant_multiple_each_period": True},
               ["公比 = %d ÷ %d = %d" % (vals[1], vals[0], f), "%d ÷ %d = %d^%d，所以是第 %d 期" % (X, s, f, k - 1, k)],
               table={"headers": ["期數", "長度（公分）"], "rows": rows})


def g_k08(R):
    c = R.choice([Fraction(v) for v in [-9, -7, -5, -4, -3, -2, 2, 3, 4, 5, 6, 8]] + [Fraction(-1, 2), Fraction(2, 3), Fraction(-3, 4)])
    stem = "三個非零數 a、b、c 依序成等比數列，且 b = %s，求 a×b×c。" % fs(c)
    return res(stem, "number", fs(c ** 3), {"length": 3, "middle_index": 2, "middle_value": fs(c)},
               ["a×c = b^2", "a×b×c = b^3 = (%s)^3 = %s" % (fs(c), fs(c ** 3))])


G = {"13_b01a": g_b01a, "13_b01b": g_b01b, "13_b01c": g_b01c, "13_b02a": g_b02a, "13_b02b": g_b02b,
     "13_b02c": g_b02c, "13_b03a": g_b03a, "13_b03b": g_b03b, "13_b04": g_b04, "13_b05": g_b05,
     "13_b06a": g_b06a, "13_b06b": g_b06b, "13_b06c": g_b06c, "13_b07": g_b07, "13_m01": g_m01,
     "13_m02": g_m02, "ch1_c05": g_c05, "ch1_c06": g_c06, "ch1_u04": g_u04, "ch1_u05": g_u05,
     "ch1_k07": g_k07, "ch1_k08": g_k08}


def generate(kind, seed):
    R = random.Random(kind + str(seed))
    d = G[kind](R)
    return {"kind": kind, "seed": seed, "stem": d["stem"], "answer_mode": d["mode"], "answer": d["answer"],
            "givens": d["givens"], "reference_steps": d["steps"], "fields": d["fields"],
            "choices": d["choices"], "diagram": None, "table_data": d["table"]}