import random
from fractions import Fraction
from math import gcd


# ---------------------------------------------------------------- helpers
def _rng(kind, seed):
    h = 7
    for ch in kind:
        h = (h * 131 + ord(ch)) % 1000000007
    return random.Random(h * 1000003 + int(seed))


def fs(q):
    q = Fraction(q)
    return str(q.numerator) if q.denominator == 1 else "%d/%d" % (q.numerator, q.denominator)


def dstr(q):
    q = Fraction(q)
    for k in range(0, 7):
        if (q * 10 ** k).denominator == 1:
            n = abs((q * 10 ** k).numerator)
            s = str(n).rjust(k + 1, "0")
            if k:
                s = s[:-k] + "." + s[-k:]
            return ("-" if q < 0 else "") + s
    return fs(q)


def P(q, dec=False):
    q = Fraction(q)
    s = dstr(q) if dec else fs(q)
    return "(%s)" % s if (s.startswith("-") or "/" in s) else s


def _disp(q, pref_dec):
    if pref_dec and (Fraction(q) * 100).denominator == 1:
        return P(q, True)
    return P(q)


def rs(a, b):
    g = gcd(abs(a), abs(b)) or 1
    a //= g
    b //= g
    if b < 0:
        a, b = -a, -b
    return "%d:%d" % (a, b)


def co(c, v):
    if c == 1:
        return v
    if c == -1:
        return "-" + v
    return "%d%s" % (c, v)


def lin(a, b, v="x"):
    s = co(a, v)
    if b > 0:
        s += "+%d" % b
    elif b < 0:
        s += "-%d" % (-b)
    return s


def _plain(o):
    if isinstance(o, Fraction):
        return fs(o)
    if isinstance(o, dict):
        return {k: _plain(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_plain(v) for v in o]
    return o


def _out(kind, seed, stem, mode, answer, givens, steps, fields=None,
         choices=None, table_data=None, visual_spec=None):
    return dict(kind=kind, seed=seed, stem=stem, answer_mode=mode,
                answer=_plain(answer), givens=_plain(givens),
                reference_steps=list(steps), fields=fields, choices=choices,
                table_data=table_data, visual_spec=visual_spec)


def _numeric(kind, seed, stem, ans, givens, steps):
    return _out(kind, seed, stem, "numeric", fs(ans), givens, steps,
                fields=[{"key": "value", "label": "答案", "mode": "numeric"}])


def _multi(kind, seed, stem, fields, answer, givens, steps):
    return _out(kind, seed, stem, "multi_field", answer, givens, steps, fields=fields)


def _ratio(kind, seed, stem, ans, givens, steps, label="最簡整數比"):
    return _out(kind, seed, stem, "ratio_simplest", ans, givens, steps,
                fields=[{"key": "ratio", "label": label, "mode": "ratio_simplest"}])


def _choices(texts):
    return [{"label": "ABCD"[i], "text": t} for i, t in enumerate(texts)]


def _yesno(kind, seed, stem, truth, givens, steps):
    return _out(kind, seed, stem, "yes_no", "A" if truth else "B", givens, steps,
                choices=[{"label": "A", "text": "正確"}, {"label": "B", "text": "錯誤"}])


def _pf(r, hi=9):
    while True:
        n = r.randint(1, hi)
        d = r.randint(2, hi)
        if n % d != 0 and gcd(n, d) == 1:
            return Fraction(n, d)


def _pdec(r):
    while True:
        n = r.randint(1, 39)
        if n % 10 != 0:
            return Fraction(n, 10)


def _sg(r):
    return r.choice([-1, 1])


# ---------------------------------------------------------------- 31_b
def g_31_b01(r, seed):
    b = r.randint(3, 12)
    h1, h2 = r.sample(range(2, 13), 2)
    s1, s2 = Fraction(b * h1, 2), Fraction(b * h2, 2)
    stem = ("△ABC 與 △DEF 的底邊長都是 %d 公分,高分別是 %d 公分、%d 公分。"
            "(三角形面積=底×高÷2)\n"
            "(1) △ABC 面積與 △DEF 面積的比值(△ABC:△DEF)是多少?\n"
            "(2) △DEF 的面積是 △ABC 面積的幾倍?") % (b, h1, h2)
    fields = [{"key": "part_1", "label": "(1) 面積比值", "mode": "numeric"},
              {"key": "part_2", "label": "(2) △DEF 是 △ABC 的幾倍", "mode": "numeric"}]
    ans = {"part_1": fs(s1 / s2), "part_2": fs(s2 / s1)}
    giv = {"base": b, "h1": h1, "h2": h2, "area1": s1, "area2": s2}
    steps = ["△ABC 面積=%d×%d÷2=%s" % (b, h1, fs(s1)),
             "△DEF 面積=%d×%d÷2=%s" % (b, h2, fs(s2)),
             "(1) 比值=%s÷%s=%s" % (fs(s1), fs(s2), fs(s1 / s2)),
             "(2) △DEF 是 △ABC 的 %s÷%s=%s 倍" % (fs(s2), fs(s1), fs(s2 / s1))]
    return _multi("31_b01", seed, stem, fields, ans, giv, steps)


def g_31_b02(r, seed):
    ts = [Fraction(3, 2), Fraction(5, 2), Fraction(7, 2), 2, 3, 4, 5]
    while True:
        d1, d2 = r.randrange(60, 321, 10), r.randrange(60, 321, 10)
        t1, t2 = Fraction(r.choice(ts)), Fraction(r.choice(ts))
        v1, v2 = d1 / t1, d2 / t2
        if v1 != v2:
            break
    ans = v1 / v2
    stem = ("甲行程:行駛 %d 公里,花 %s 小時;乙行程:行駛 %d 公里,花 %s 小時。"
            "平均速率=距離÷時間(單位:公里/小時)。求甲平均速率與乙平均速率的比值(甲:乙)。"
            "答案可寫成分數或小數。") % (d1, dstr(t1), d2, dstr(t2))
    giv = {"d1": d1, "t1": t1, "d2": d2, "t2": t2, "v1": v1, "v2": v2}
    steps = ["甲平均速率=%d÷%s=%s 公里/小時" % (d1, dstr(t1), fs(v1)),
             "乙平均速率=%d÷%s=%s 公里/小時" % (d2, dstr(t2), fs(v2)),
             "比值=%s÷%s=%s" % (fs(v1), fs(v2), fs(ans))]
    return _numeric("31_b02", seed, stem, ans, giv, steps)


def g_31_b03a(r, seed):
    while True:
        a, b = -_pf(r), -_pf(r)
        if a != b:
            break
    ans = a / b
    stem = "求 %s:%s 的比值。" % (P(a), P(b))
    steps = ["比值=%s÷%s" % (P(a), P(b)), "負數除以負數得正數,除以分數等於乘以倒數",
             "結果=%s" % fs(ans)]
    return _numeric("31_b03a", seed, stem, ans, {"first": a, "second": b}, steps)


def g_31_b03b(r, seed):
    d = _pdec(r) * _sg(r)
    f = _pf(r) * (-1 if d > 0 else 1)
    pair = [("d", d), ("f", f)]
    r.shuffle(pair)
    (n1, q1), (n2, q2) = pair
    t1 = P(q1, True) if n1 == "d" else P(q1)
    t2 = P(q2, True) if n2 == "d" else P(q2)
    ans = q1 / q2
    stem = "求 %s:%s 的比值。" % (t1, t2)
    steps = ["先把小數化成分數:%s=%s" % (dstr(d), fs(d)),
             "兩數異號,比值為負數", "比值=%s÷%s=%s" % (P(q1), P(q2), fs(ans))]
    return _numeric("31_b03b", seed, stem, ans, {"first": q1, "second": q2}, steps)


def g_31_b04a(r, seed):
    while True:
        b, c, d = _sg(r) * r.randint(2, 12), _sg(r) * r.randint(2, 12), _sg(r) * r.randint(2, 12)
        if abs(b) != abs(d):
            break
    x = Fraction(b * c, d)
    stem = "已知 x:%s=%s:%s,求 x 的值。" % (P(b), P(c), P(d))
    steps = ["內項乘積=外項乘積:x×%s=%s×%s" % (P(d), P(b), P(c)),
             "x=%s×%s÷%s=%s" % (P(b), P(c), P(d), fs(x))]
    return _numeric("31_b04a", seed, stem, x, {"b": b, "c": c, "d": d}, steps)


def g_31_b04b(r, seed):
    a = _pdec(r) * _sg(r)
    c = _pdec(r) * _sg(r)
    d = _sg(r) * r.randint(2, 12)
    x = a * d / c
    stem = "已知 %s:x=%s:%s,求 x 的值。" % (P(a, True), P(c, True), P(d))
    steps = ["內項乘積=外項乘積:%s×%s=x×%s" % (P(a, True), P(d), P(c, True)),
             "x=%s×%s÷%s=%s" % (P(a, True), P(d), P(c, True), fs(x))]
    return _numeric("31_b04b", seed, stem, x, {"a": a, "c": c, "d": d}, steps)


def g_31_b05(r, seed):
    A, B, M = r.choice([("糖", "水", "糖水"), ("紅色顏料", "白色顏料", "粉紅色顏料"),
                        ("咖啡", "牛奶", "咖啡牛奶")])
    while True:
        a, b = r.randint(2, 15), r.randint(2, 15)
        if a != b:
            break
    g = gcd(a, b)
    p = r.randint(2, 5) * (a // g)
    ans = Fraction(p * b, a)
    stem = ("將%s %d 公克與%s %d 公克混合成%s。若再加入%s %d 公克,"
            "要使%s的濃淡與原來完全相同,%s需再加入多少公克?") % (A, a, B, b, M, A, p, M, B)
    steps = ["原來比例 %s:%s=%d:%d" % (A, B, a, b),
             "設需加入 %s x 公克:%d:%d=%d:x" % (B, a, b, p),
             "%d×x=%d×%d,x=%s" % (a, b, p, fs(ans))]
    return _numeric("31_b05", seed, stem, ans, {"a": a, "b": b, "p": p}, steps)


def g_31_b06a(r, seed):
    def rat():
        sty = r.choice(["dec", "frac"])
        q = (_pdec(r) if sty == "dec" else _pf(r)) * _sg(r)
        return q, sty == "dec"
    (a, da), (b, db), (c, dc) = rat(), rat(), rat()
    d = b * c / a
    vals = [a, b, c, d]
    prefs = [da, db, dc, False]
    i = r.randrange(4)
    terms = [_disp(vals[k], prefs[k]) for k in range(4)]
    terms[i] = "x"
    x = vals[i]
    stem = "解比例式 %s:%s=%s:%s,求 x 的值。" % tuple(terms)
    steps = ["內項乘積=外項乘積", "列出 %s 後解出 x" % "式子", "x=%s" % fs(x)]
    steps[1] = "把四項依序記為 a、b、c、d,則 a×d=b×c,代入已知項解 x"
    return _numeric("31_b06a", seed, stem, x, {"terms": vals, "missing_index": i}, steps)


def g_31_b06b(r, seed):
    while True:
        a, d = _sg(r) * r.randint(1, 6), _sg(r) * r.randint(1, 6)
        b, e = _sg(r) * r.randint(1, 9), _sg(r) * r.randint(1, 9)
        c, f = _sg(r) * r.randint(2, 9), _sg(r) * r.randint(2, 9)
        if f * a - c * d != 0:
            break
    x = Fraction(c * e - f * b, f * a - c * d)
    stem = "解 (%s)/%s=(%s)/%s,求 x 的值。" % (lin(a, b), P(c), lin(d, e), P(f))
    steps = ["交叉相乘:%s×(%s)=%s×(%s)" % (P(f), lin(a, b), P(c), lin(d, e)),
             "展開並移項:(%d)x=%d" % (f * a - c * d, c * e - f * b),
             "x=%s" % fs(x)]
    return _numeric("31_b06b", seed, stem, x,
                    {"a": a, "b": b, "c": c, "d": d, "e": e, "f": f}, steps)


def _homog(r):
    while True:
        a0, b0 = r.randint(1, 7), r.randint(1, 7)
        if a0 != b0 and gcd(a0, b0) == 1:
            break
    k = r.randint(1, 3)
    rr, q = r.randint(1, 5), r.randint(1, 5)
    p, s = rr + k * b0, q + k * a0
    eq = "%s+%s=%s+%s" % (co(p, "x"), co(q, "y"), co(rr, "x"), co(s, "y"))
    return a0, b0, (p, q, rr, s), eq


def g_31_b07a(r, seed):
    a0, b0, (p, q, rr, s), eq = _homog(r)
    stem = "已知 x、y 都不為 0,且 %s。求 x:y(請以最簡整數比表示)。" % eq
    steps = ["移項:(%d-%d)x=(%d-%d)y" % (p, rr, s, q),
             "即 %dx=%dy" % (p - rr, s - q),
             "x:y=%d:%d,化成最簡整數比 %d:%d" % (s - q, p - rr, a0, b0)]
    return _ratio("31_b07a", seed, stem, "%d:%d" % (a0, b0),
                  {"equation": eq, "coeffs": [p, q, rr, s]}, steps, "x:y")


def g_31_b07b(r, seed):
    while True:
        a0, b0, cf, eq = _homog(r)
        m, n, u, v = [_sg(r) * r.randint(1, 5) for _ in range(4)]
        den, num = u * a0 + v * b0, m * a0 + n * b0
        if den != 0 and num != 0:
            break
    ans = Fraction(num, den)
    stem = "已知 x、y 都不為 0,且 %s。求 (%s):(%s) 的比值。" % (eq, lin(m, n * 0, "x") if False else "%sx%+dy" % ("" if m == 1 else ("-" if m == -1 else m), n),
                                                           "%sx%+dy" % ("" if u == 1 else ("-" if u == -1 else u), v))
    steps = ["由等式得 x:y=%d:%d,令 x=%dt、y=%dt(t≠0)" % (a0, b0, a0, b0),
             "分子=%dt,分母=%dt" % (num, den), "比值=%s" % fs(ans)]
    return _numeric("31_b07b", seed, stem, ans,
                    {"equation": eq, "x_to_y": [a0, b0], "num_coeffs": [m, n], "den_coeffs": [u, v]}, steps)


def g_31_b08a(r, seed):
    while True:
        m, n = r.randint(2, 12), r.randint(2, 12)
        if m != n:
            break
    g = gcd(m, n)
    ans = "%d:%d" % (n // g, m // g)
    stem = "甲、乙兩數都是正數,且甲的 %d 倍等於乙的 %d 倍。求 甲:乙(請以最簡整數比表示)。" % (m, n)
    steps = ["%d×甲=%d×乙" % (m, n), "甲:乙=%d:%d" % (n, m), "同除以 %d,得 %s" % (g, ans)]
    return _ratio("31_b08a", seed, stem, ans, {"m": m, "n": n}, steps, "甲:乙")


def g_31_b08b(r, seed):
    while True:
        m, n = r.randint(2, 9), r.randint(2, 9)
        if m != n:
            break
    g = gcd(m, n)
    n1, m1 = n // g, m // g
    T = r.randint(2, 9) * (n1 + m1)
    x, y = Fraction(T * n1, n1 + m1), Fraction(T * m1, n1 + m1)
    stem = "甲、乙兩數都是正數,甲的 %d 倍等於乙的 %d 倍,且甲+乙=%d。求甲、乙各是多少?" % (m, n, T)
    fields = [{"key": "part_1", "label": "甲", "mode": "numeric"},
              {"key": "part_2", "label": "乙", "mode": "numeric"}]
    steps = ["%d×甲=%d×乙,所以 甲:乙=%d:%d" % (m, n, n1, m1),
             "共 %d 份,每份=%d÷%d=%s" % (n1 + m1, T, n1 + m1, fs(Fraction(T, n1 + m1))),
             "甲=%s,乙=%s" % (fs(x), fs(y))]
    return _multi("31_b08b", seed, stem, fields, {"part_1": fs(x), "part_2": fs(y)},
                  {"m": m, "n": n, "total": T}, steps)


def g_31_b09(r, seed):
    found = None
    for _ in range(5000):
        a, b = r.randint(1, 9), r.randint(1, 9)
        c, d = r.randint(1, 9), r.randint(1, 9)
        if gcd(a, b) != 1 or gcd(c, d) != 1 or a * d == b * c:
            continue
        k, m = r.randint(2, 12), r.randint(1, 8)
        A, B = a * k, b * k
        A2, B2 = c * m, d * m
        if A2 < A and B2 > B:
            found = (a, b, c, d, k, A, B, A - A2, B2 - B)
            break
    if not found:
        found = (5, 3, 3, 5, 6, 30, 18, 18, 2)
    a, b, c, d, k, A, B, p, q = found
    stem = ("甲、乙兩袋米原有重量(公斤)的比為 %d:%d。從甲袋取出 %d 公斤,再在乙袋加入 %d 公斤後,"
            "甲:乙=%d:%d。原來甲、乙兩袋各有多少公斤?") % (a, b, p, q, c, d)
    fields = [{"key": "part_1", "label": "甲原有(公斤)", "mode": "numeric"},
              {"key": "part_2", "label": "乙原有(公斤)", "mode": "numeric"}]
    steps = ["設甲原有 %dt 公斤,乙原有 %dt 公斤" % (a, b),
             "(%dt-%d):(%dt+%d)=%d:%d" % (a, p, b, q, c, d),
             "交叉相乘:%d(%dt-%d)=%d(%dt+%d)" % (d, a, p, c, b, q),
             "解得 t=%d,甲=%d,乙=%d" % (k, A, B)]
    return _multi("31_b09", seed, stem, fields, {"part_1": str(A), "part_2": str(B)},
                  {"ratio": [a, b], "dec_first": p, "inc_second": q, "new_ratio": [c, d]}, steps)


# ---------------------------------------------------------------- 31_m
def g_31_m01a(r, seed):
    q = r.randint(3, 9)
    p = r.randint(1, q - 1)
    f = Fraction(p, q)
    stem = ("甲原有 a 元,乙原有 b 元(a、b 為正數)。乙把自己原有金額的 %s 給甲。"
            "轉移後,甲、乙各有多少元?(請用 a、b 表示)") % fs(f)
    fields = [{"key": "part_1", "label": "甲(元)", "mode": "expression"},
              {"key": "part_2", "label": "乙(元)", "mode": "expression"}]
    ans = {"part_1": "a+(%d/%d)*b" % (p, q), "part_2": "(%d/%d)*b" % (q - p, q)}
    steps = ["轉移的金額=(%d/%d)×b" % (p, q), "甲=a+(%d/%d)b" % (p, q),
             "乙=b-(%d/%d)b=(%d/%d)b" % (p, q, q - p, q)]
    return _multi("31_m01a", seed, stem, fields, ans,
                  {"fraction": f, "variables": ["a", "b"]}, steps)


def g_31_m01b(r, seed):
    q = r.randint(5, 12)
    p = r.randint(1, (q - 1) // 2)
    f = Fraction(p, q)
    ans = Fraction(q - 2 * p, q)
    stem = ("甲原有 a 元,乙原有 b 元(a、b 為正數)。乙把自己原有金額的 %s 給甲後,兩人金額恰好相等。"
            "求 a:b 的比值。") % fs(f)
    steps = ["轉移後 甲=a+(%s)b,乙=(1-%s)b" % (fs(f), fs(f)),
             "兩者相等:a+(%s)b=(%s)b" % (fs(f), fs(1 - f)),
             "a=(%s)b,所以 a:b 的比值=%s" % (fs(ans), fs(ans))]
    return _numeric("31_m01b", seed, stem, ans, {"fraction": f}, steps)


def g_31_m02a(r, seed):
    while True:
        a, b = r.randint(2, 9), r.randint(1, 8)
        if a > b and gcd(a, b) == 1:
            break
    k = r.choice([2, 3, 4, 5, 6, 8, 10])
    c = (a - b) * k
    stem = ("一長方形的長與寬的比為 %d:%d。從長方形的一端沿長邊方向裁去一段長 %d 公分、"
            "寬與原長方形相同的長條後,剩下的部分恰為正方形。求原長方形的長與寬各是多少公分?") % (a, b, c)
    fields = [{"key": "part_1", "label": "長(公分)", "mode": "numeric"},
              {"key": "part_2", "label": "寬(公分)", "mode": "numeric"}]
    steps = ["設長=%dt、寬=%dt" % (a, b), "裁後為正方形:%dt-%d=%dt" % (a, c, b),
             "(%d-%d)t=%d,t=%d" % (a, b, c, k), "長=%d,寬=%d" % (a * k, b * k)]
    return _multi("31_m02a", seed, stem, fields, {"part_1": str(a * k), "part_2": str(b * k)},
                  {"ratio": [a, b], "cut": c}, steps)


def g_31_m02b(r, seed):
    best = None
    for _ in range(3000):
        a, b = r.randint(2, 8), r.randint(1, 7)
        if not (a > b and gcd(a, b) == 1):
            continue
        k = r.randint(2, 9)
        L, W = a * k, b * k
        if W < 2:
            continue
        c = r.randint(1, W - 1)
        g = gcd(L, W - c)
        e, f = L // g, (W - c) // g
        if e <= 20 and f <= 20:
            best = (a, b, k, c, e, f)
            break
    if not best:
        best = (3, 2, 4, 3, 12, 5)
    a, b, k, c, e, f = best
    stem = ("一長方形的長與寬的比為 %d:%d。把短邊方向裁去寬 %d 公分、長與原長方形相同的長條後,"
            "剩下長方形的長與寬的比變成 %d:%d。求原長方形的長與寬各是多少公分?") % (a, b, c, e, f)
    fields = [{"key": "part_1", "label": "原長(公分)", "mode": "numeric"},
              {"key": "part_2", "label": "原寬(公分)", "mode": "numeric"}]
    steps = ["設原長=%dt、原寬=%dt" % (a, b), "%dt:(%dt-%d)=%d:%d" % (a, b, c, e, f),
             "交叉相乘:%d×%dt=%d(%dt-%d)" % (f, a, e, b, c),
             "解得 t=%d,長=%d,寬=%d" % (k, a * k, b * k)]
    return _multi("31_m02b", seed, stem, fields, {"part_1": str(a * k), "part_2": str(b * k)},
                  {"ratio": [a, b], "cut": c, "new_ratio": [e, f]}, steps)


# ---------------------------------------------------------------- ch3 c
def g_ch3_c01(r, seed):
    while True:
        a, b = _sg(r) * r.randint(2, 12), _sg(r) * r.randint(2, 12)
        if abs(a) != abs(b):
            break
    v = Fraction(a, b)
    var = r.choice(["ok", "swap_ratio", "swap_mult", "neg"])
    claim, subj, ref = v, a, b
    if var == "swap_ratio":
        claim = 1 / v
    elif var == "neg":
        claim = -v
    elif var == "swap_mult":
        subj, ref = b, a
    ok = (claim == v) and (Fraction(subj) == claim * ref)
    stem = "判斷下列敘述是否正確:「%s:%s 的比值是 %s,也就是 %s 是 %s 的 %s 倍。」" % (
        P(a), P(b), fs(claim), P(subj), P(ref), fs(claim))
    steps = ["%s:%s 的比值=%s÷%s=%s" % (P(a), P(b), P(a), P(b), fs(v)),
             "「%s 是 %s 的幾倍」就是 %s÷%s" % (P(subj), P(ref), P(subj), P(ref)),
             "比對敘述中的 %s,可判斷為%s" % (fs(claim), "正確" if ok else "錯誤")]
    return _yesno("ch3_c01", seed, stem, ok, {"a": a, "b": b, "claimed": claim, "subject": subj, "ref": ref}, steps)


def g_ch3_c02(r, seed):
    while True:
        u, v = r.randint(1, 6), r.randint(1, 6)
        m1, m2 = _sg(r) * r.randint(1, 5), _sg(r) * r.randint(1, 5)
        if u != v and gcd(u, v) == 1 and abs(m1) != abs(m2):
            break
    p, q, rr, s = m1 * u, m1 * v, m2 * u, m2 * v
    kinds = {"cross": ((p, s), (q, rr)), "outer_first": ((p, rr), (q, s)), "same_pair": ((p, q), (rr, s))}
    key = r.choice(list(kinds))
    (x1, x2), (y1, y2) = kinds[key]
    truth = x1 * x2 == y1 * y2
    stem = "已知 %s:%s=%s:%s。判斷「%s×%s=%s×%s」是否正確?" % (
        P(p), P(q), P(rr), P(s), P(x1), P(x2), P(y1), P(y2))
    steps = ["四項為 %s、%s、%s、%s,且比值相等" % (P(p), P(q), P(rr), P(s)),
             "內項乘積=外項乘積:%s×%s=%s×%s" % (P(q), P(rr), P(p), P(s)),
             "算出 %s×%s=%d,%s×%s=%d" % (P(x1), P(x2), x1 * x2, P(y1), P(y2), y1 * y2),
             "兩者%s,故敘述%s" % ("相等" if truth else "不相等", "正確" if truth else "錯誤")]
    return _yesno("ch3_c02", seed, stem, truth, {"terms": [p, q, rr, s], "statement": key}, steps)


def g_ch3_c03(r, seed):
    T = ["a×d=b×c", "b×c=a×d", "a:c=b:d", "d:b=c:a", "b:a=d:c"]
    F = ["a×c=b×d", "a×b=c×d", "a+b=c+d", "a:d=b:c", "a-b=c-d"]
    truth = r.choice([True, False])
    st = r.choice(T if truth else F)
    stem = "若 a:b=c:d,且 a、b、c、d 都不為 0,則「%s」一定成立嗎?" % st
    steps = ["a:b=c:d 表示 a/b=c/d", "兩邊同乘 b×d(皆不為 0):a×d=b×c",
             "「%s」%s由 a×d=b×c 推得" % (st, "可以" if truth else "不能")]
    return _yesno("ch3_c03", seed, stem, truth, {"relation": "a:b=c:d", "statement": st}, steps)


# ---------------------------------------------------------------- ch3 u
def g_ch3_u01(r, seed):
    def t_int(ok):
        while True:
            a, b = _sg(r) * r.randint(2, 15), _sg(r) * r.randint(2, 15)
            if abs(a) != abs(b):
                break
        v = Fraction(a, b)
        c = v if ok else r.choice([1 / v, -v])
        return "%s:%s 的比值是 %s" % (P(a), P(b), fs(c)), c == v

    def t_dec(ok):
        while True:
            n1, n2 = r.randint(1, 39), r.randint(1, 39)
            if n1 % 10 and n2 % 10 and n1 != n2:
                break
        v = Fraction(n1, n2)
        c = v if ok else 1 / v
        return "%s:%s 的比值是 %s" % (dstr(Fraction(n1, 10)), dstr(Fraction(n2, 10)), fs(c)), c == v

    def t_frac(ok):
        while True:
            x, y = _pf(r), _pf(r)
            if x != y:
                break
        v = x / y
        c = v if ok else 1 / v
        return "%s:%s 的比值是 %s" % (P(x), P(y), fs(c)), c == v

    def t_scale(ok):
        while True:
            a, b = r.randint(2, 9), r.randint(2, 9)
            if a != b and gcd(a, b) == 1:
                break
        k = r.randint(2, 6)
        other = (a * k, b * k) if ok else r.choice([(a, b * 10), (b, a)])
        txt = "%s:%s 的比值與 %d:%d 的比值相同" % (dstr(Fraction(a, 10)), dstr(Fraction(b, 10)), other[0], other[1])
        return txt, Fraction(a, b) == Fraction(other[0], other[1])

    gens = [t_int, t_dec, t_frac, t_scale]
    r.shuffle(gens)
    bad = r.randrange(4)
    items = [g(i != bad) for i, g in enumerate(gens)]
    flags = [t for _, t in items]
    ans = "ABCD"[flags.index(False)]
    stem = "下列四個敘述中,只有一個是錯誤的,請選出錯誤的敘述。"
    steps = ["逐一把比值算出:前項÷後項;小數可同乘 10 化成整數比", "核對各敘述的數值是否相符",
             "不相符的是選項 %s" % ans]
    return _out("ch3_u01", seed, stem, "single_choice", ans,
                {"truth_flags": flags}, steps, choices=_choices([t for t, _ in items]))


def g_ch3_u02(r, seed):
    ncols = r.choice([4, 5])
    nrows = r.choice([3, 4, 5])
    m = r.choice([1, 2]) if nrows >= 4 else 1
    widths = r.sample(range(1, 9), ncols)
    for _ in range(50):
        marked = []
        for c in range(ncols):
            for rr in r.sample(range(nrows), m):
                marked.append((c, rr))
        if len(set(rr for _, rr in marked)) >= 2:
            break
    xs = [0]
    for w in widths:
        xs.append(xs[-1] + w)
    W = xs[-1]
    area = sum(widths[c] for c, _ in marked)
    ans = Fraction(area, W * nrows)
    pool = [Fraction(m, ncols), Fraction(m, nrows + 1), Fraction(m + 1, nrows),
            Fraction(m, ncols + nrows), Fraction(1, ncols * nrows), Fraction(1, nrows + ncols)]
    cand = []
    for q in pool:
        if q != ans and q < 1 and q not in cand:
            cand.append(q)
    k = 2
    while len(cand) < 3:
        q = Fraction(1, k)
        if q != ans and q not in cand:
            cand.append(q)
        k += 1
    r.shuffle(cand)
    opts = [ans] + cand[:3]
    r.shuffle(opts)
    label = "ABCD"[opts.index(ans)]
    lines = []

    def seg(x1, y1, x2, y2):
        lines.append({"through_points": [[x1, y1], [x2, y2]], "extend": False, "color": "#334155"})
    seg(0, 0, W, 0)
    seg(W, 0, W, nrows)
    seg(W, nrows, 0, nrows)
    seg(0, nrows, 0, 0)
    for x in xs[1:-1]:
        seg(x, 0, x, nrows)
    for y in range(1, nrows):
        seg(0, y, W, y)
    pts = [{"x": xs[c] + widths[c] / 2, "y": rr + 0.5, "label": "★"} for c, rr in marked]
    vs = {"type": "coordinate_plane", "render_required": True,
          "scale_mode": "cartesian_equal_units",
          "x_range": [-1, W + 1], "y_range": [-1, nrows + 1],
          "axis_range": {"x_min": -1, "x_max": W + 1, "y_min": -1, "y_max": nrows + 1},
          "points": pts, "lines": lines, "show_grid": False, "show_cartesian_axes": False}
    stem = ("下圖的長方形被分成列高都相同、但每一欄寬度不同的小格。每個 ★ 標在一個被選取的小格中心;"
            "請數有幾個被選取的小格,★ 只是記號,不是面積。被選取的小格面積合計占整個長方形面積的幾分之幾?")
    steps = ["每一欄各有 %d 個被選取的小格,列高皆相同" % m,
             "每欄被選取部分的面積=該欄寬×%d 列高,整欄面積=該欄寬×%d 列高" % (m, nrows),
             "所以每欄都占 %d/%d,欄寬不同也不影響" % (m, nrows), "答案 %s" % fs(ans)]
    giv = {"column_widths": widths, "row_count": nrows, "row_height": 1,
           "marked_cells": [{"column": c, "row": rr} for c, rr in marked],
           "marked_area": area, "total_area": W * nrows}
    return _out("ch3_u02", seed, stem, "single_choice", label, giv, steps,
                choices=_choices([fs(q) for q in opts]), visual_spec=vs)


def g_ch3_u03(r, seed):
    names = r.choice([("a", "b", "c", "d"), ("x", "y", "z", "w"), ("p", "q", "r", "s")])
    base = {frozenset((0, 3)), frozenset((1, 2))}
    import itertools
    imp, non = [], []
    for t in itertools.permutations(range(4)):
        cross = {frozenset((t[0], t[3])), frozenset((t[1], t[2]))}
        (imp if cross == base else non).append(t)
    pick_i = r.sample(imp, 3)
    pick_n = r.choice(non)
    opts = [(t, True) for t in pick_i] + [(pick_n, False)]
    r.shuffle(opts)

    def txt(t):
        n = names
        return "%s:%s=%s:%s" % (n[t[0]], n[t[1]], n[t[2]], n[t[3]])
    ans = "ABCD"[[o[1] for o in opts].index(False)]
    n = names
    stem = "已知 %s×%s=%s×%s,且 %s、%s、%s、%s 都不為 0。下列哪一個比例式不一定成立?" % (
        n[0], n[3], n[1], n[2], n[0], n[1], n[2], n[3])
    steps = ["比例式 p:q=r:s 等價於 p×s=q×r(各項不為 0)",
             "逐項交叉相乘,看是否得到 %s×%s=%s×%s" % (n[0], n[3], n[1], n[2]),
             "交叉相乘後不是此等式的選項 %s 不一定成立" % ans]
    return _out("ch3_u03", seed, stem, "single_choice", ans,
                {"given_relation": "%s*%s=%s*%s" % (n[0], n[3], n[1], n[2]),
                 "options_implied": [o[1] for o in opts]}, steps,
                choices=_choices([txt(o[0]) for o in opts]))


# ---------------------------------------------------------------- ch3 k
def g_ch3_k01(r, seed):
    while True:
        a, c = _sg(r) * r.randint(1, 5), _sg(r) * r.randint(1, 5)
        b, d = _sg(r) * r.randint(1, 9), _sg(r) * r.randint(1, 9)
        e, f = _sg(r) * r.randint(1, 7), _sg(r) * r.randint(1, 7)
        if f * a - e * c == 0:
            continue
        x = Fraction(e * d - f * b, f * a - e * c)
        if c * x + d != 0:
            break
    stem = "解比例式 (%s):(%s)=%d:%d,求 x 的值。" % (lin(a, b), lin(c, d), e, f)
    steps = ["內項乘積=外項乘積:(%s)×%d=(%s)×%d" % (lin(c, d), e, lin(a, b), f),
             "整理:(%d)x=%d" % (f * a - e * c, e * d - f * b),
             "x=%s,代回確認分母 %s 不為 0" % (fs(x), lin(c, d))]
    return _numeric("ch3_k01", seed, stem, x, {"coeffs": [a, b, c, d, e, f]}, steps)


def g_ch3_k02a(r,seed):
    while True:
        a,b=r.randint(1,8),r.randint(1,8)
        if a!=b and gcd(a,b)==1:break
    u,v,p,q=r.randint(1,5),r.randint(1,5),r.randint(1,5),r.randint(1,5)
    t=r.randint(1,6);rhs=(p*a+q*b)*t
    ans=rs(u*a,v*b)
    stem="已知 x:y=%d:%d，且 %dx+%dy=%d。求 %dx:%dy（請以最簡整數比表示）。"%(a,b,p,q,rhs,u,v)
    steps=["令 x=%dt、y=%dt"%(a,b),"代入比例，%dx:%dy=(%d×%d):(%d×%d)"%(u,v,u,a,v,b),"化為最簡整數比 "+ans]
    return _ratio("ch3_k02a",seed,stem,ans,{"xy":[a,b],"p":p,"q":q,"rhs":rhs,"u":u,"v":v},steps,"最簡整數比")


def g_ch3_k02b(r,seed):
    while True:
        a,b=r.randint(1,8),r.randint(1,8)
        if a!=b and gcd(a,b)==1:break
    p,q=r.randint(1,5),r.randint(1,5);t=r.randint(1,6);rhs=(p*a+q*b)*t;u=r.randint(1,4);c=_sg(r)*r.randint(1,9)
    x,y=a*t,b*t;ans=Fraction(-u*x+c,x-y)
    stem="已知 x:y=%d:%d，且 %dx+%dy=%d。求 (-%dx%+d):(x-y) 的比值。"%(a,b,p,q,rhs,u,c)
    steps=["令 x=%dt、y=%dt"%(a,b),"代入線性等式求 t=%d，故 x=%d、y=%d"%(t,x,y),"比值=(-%d×%d%+d)÷(%d-%d)=%s"%(u,x,c,x,y,fs(ans))]
    return _numeric("ch3_k02b",seed,stem,ans,{"xy":[a,b],"p":p,"q":q,"rhs":rhs,"u":u,"c":c},steps)

def _comps(n, pref=()):
    if n == 0:
        yield pref
        return
    for q in range(1, n + 1):
        for c in _comps(n - q, pref + (q,)):
            yield c


_SEQS = [c for c in _comps(7) if len(c) >= 2 and c[-1] >= 2]


def g_ch3_k04(r, seed):
    q = r.choice(_SEQS)
    n = len(q)
    d = [0] * (n + 2)
    d[n], d[n + 1] = 1, 0
    for i in range(n, 0, -1):
        d[i - 1] = q[i - 1] * d[i] + d[i + 1]
    L, S = d[0], d[1]
    x = y = 0
    w, h = L, S
    sq = []
    for qi in q:
        if w >= h:
            for j in range(qi):
                sq.append((x + j * h, y, h))
            x += qi * h
            w -= qi * h
        else:
            for j in range(qi):
                sq.append((x, y + j * w, w))
            y += qi * w
            h -= qi * w
    W, H = L, S
    if r.random() < 0.5:
        sq = [(yy, xx, s) for xx, yy, s in sq]
        W, H = H, W
    if r.random() < 0.5:
        sq = [(W - xx - s, yy, s) for xx, yy, s in sq]
    if r.random() < 0.5:
        sq = [(xx, H - yy - s, s) for xx, yy, s in sq]
    assert len(sq) == 7 and sum(s * s for _, _, s in sq) == W * H
    hs, vs_ = set(), set()
    for xx, yy, s in sq:
        for i in range(s):
            hs.add((yy, xx + i))
            hs.add((yy + s, xx + i))
            vs_.add((xx, yy + i))
            vs_.add((xx + s, yy + i))
    lines = []

    def merge(units, horizontal):
        grp = {}
        for a, b in units:
            grp.setdefault(a, []).append(b)
        for a in sorted(grp):
            bs = sorted(grp[a])
            st = prev = bs[0]
            for bb in bs[1:] + [None]:
                if bb is not None and bb == prev + 1:
                    prev = bb
                    continue
                p1, p2 = ([st, a], [prev + 1, a]) if horizontal else ([a, st], [a, prev + 1])
                lines.append({"through_points": [p1, p2], "extend": False, "color": "#334155"})
                if bb is not None:
                    st = prev = bb
    merge(hs, True)
    merge(vs_, False)
    pad = round(max(W, H) * 0.12, 2)
    pts = [{"x": 0, "y": 0, "label": "A"}, {"x": W, "y": 0, "label": "B"},
           {"x": W, "y": H, "label": "C"}, {"x": 0, "y": H, "label": "D"}]
    vsp = {"type": "coordinate_plane", "render_required": True,
           "scale_mode": "cartesian_equal_units",
           "x_range": [-pad, W + pad], "y_range": [-pad, H + pad],
           "axis_range": {"x_min": -pad, "x_max": W + pad, "y_min": -pad, "y_max": H + pad},
           "points": pts, "lines": lines, "show_grid": False, "show_cartesian_axes": False}
    first = r.choice(["AB", "BC"])
    ans = rs(W, H) if first == "AB" else rs(H, W)
    second = "BC" if first == "AB" else "AB"
    stem = ("下圖的長方形 ABCD 恰由 7 個正方形拼成,圖中沒有標示任何長度。"
            "請只根據圖中正方形共邊、邊長相等的關係,求 %s:%s(請以最簡整數比表示)。") % (first, second)
    sides = sorted(set(s for _, _, s in sq))
    steps = ["以最小正方形邊長為 1,依相鄰正方形共用邊逐一推出其他正方形邊長,依序為 %s" % "、".join(map(str, sides)),
             "AB=%d,BC=%d" % (W, H), "%s:%s=%s" % (first, second, ans)]
    giv = {"quotients": list(q), "width": W, "height": H,
           "squares": [{"x": a, "y": b, "side": s} for a, b, s in sq],
           "asked": [first, second]}
    return _ratio("ch3_k04", seed, stem, ans, giv, steps, "%s:%s" % (first, second)) | {"visual_spec": vsp}


def g_ch3_k05(r, seed):
    A, M = r.choice([("鹽", "鹽水"), ("糖", "糖水"), ("酒精", "消毒液")])
    a = r.randint(1, 9)
    b = r.randint(a + 1, 20)
    g = gcd(a, b)
    T = r.randint(2, 8) * (b // g)
    ans = Fraction(T * a, b)
    stem = ("某種%s中,%s的質量與整份%s的質量比為 %d:%d(即每 %d 公克%s含%s %d 公克)。"
            "現調製同濃度的%s共 %d 公克,其中含%s多少公克?") % (M, A, M, a, b, b, M, A, a, M, T, A)
    steps = ["設含%s x 公克,x:%d=%d:%d" % (A, T, a, b), "%d×x=%d×%d" % (b, T, a),
             "x=%s" % fs(ans)]
    return _numeric("ch3_k05", seed, stem, ans, {"a": a, "b": b, "total": T}, steps)


def g_ch3_k06(r, seed):
    while True:
        a, b = r.randint(2, 9), r.randint(2, 9)
        if a != b:
            break
    g = gcd(a, b)
    m = r.randint(2, 6)
    A, B = a * m, b * m
    p = r.randint(1, 4) * (a // g)
    ans = Fraction(p * b, a)
    stem = ("調製麵團時,麵粉與水的質量比固定為 %d:%d。目前有麵粉 %d 公克、水 %d 公克,恰符合此比例。"
            "若麵粉再增加 %d 公克,水需再增加多少公克才能維持比例?") % (a, b, A, B, p)
    steps = ["新麵粉 %d 公克,設水需增加 x 公克" % (A + p),
             "(%d):(%d+x)=%d:%d" % (A + p, B, a, b), "%d(%d+x)=%d×%d,x=%s" % (a, B, b, A + p, fs(ans))]
    steps[2] = "%d×(%d+x)=%d×%d,x=%s" % (a, B, b, A + p, fs(ans))
    return _numeric("ch3_k06", seed, stem, ans, {"ratio": [a, b], "flour": A, "water": B, "added": p}, steps)


# ---------------------------------------------------------------- ch3 e
def g_ch3_e01(r, seed):
    while True:
        u, v = r.randint(2, 7), r.randint(2, 7)
        if u != v and gcd(u, v) == 1:
            break
    g = r.randint(2, 6)
    N1, N2 = g * u, g * v
    k = r.randint(1, g - 1)
    n = N1 - u * k
    ans = k * v
    stem = ("小明有一筆固定預算,若全部買鉛筆可買 %d 支,若全部買筆記本可買 %d 本(兩種商品單價固定,"
            "且各自剛好花完預算)。他先買了 %d 支鉛筆,剩下的錢全部用來買筆記本,可買幾本?") % (N1, N2, n)
    steps = ["預算=%d 支鉛筆的價錢,先買 %d 支後剩 %d 支鉛筆的錢" % (N1, n, N1 - n),
             "鉛筆數:筆記本數與單價成反比,%d 支鉛筆的錢=%d 本筆記本的錢" % (N1, N2),
             "剩下可買筆記本 (%d)×%d÷%d=%d 本" % (N1 - n, N2, N1, ans)]
    return _numeric("ch3_e01", seed, stem, ans, {"pencils_total": N1, "notebooks_total": N2, "bought": n}, steps)


_GEN = {
    "31_b01": g_31_b01, "31_b02": g_31_b02, "31_b03a": g_31_b03a, "31_b03b": g_31_b03b,
    "31_b04a": g_31_b04a, "31_b04b": g_31_b04b, "31_b05": g_31_b05,
    "31_b06a": g_31_b06a, "31_b06b": g_31_b06b, "31_b07a": g_31_b07a, "31_b07b": g_31_b07b,
    "31_b08a": g_31_b08a, "31_b08b": g_31_b08b, "31_b09": g_31_b09,
    "31_m01a": g_31_m01a, "31_m01b": g_31_m01b, "31_m02a": g_31_m02a, "31_m02b": g_31_m02b,
    "ch3_c01": g_ch3_c01, "ch3_c02": g_ch3_c02, "ch3_c03": g_ch3_c03,
    "ch3_u01": g_ch3_u01, "ch3_u02": g_ch3_u02, "ch3_u03": g_ch3_u03,
    "ch3_k01": g_ch3_k01, "ch3_k02a": g_ch3_k02a, "ch3_k02b": g_ch3_k02b,
    "ch3_k04": g_ch3_k04, "ch3_k05": g_ch3_k05, "ch3_k06": g_ch3_k06, "ch3_e01": g_ch3_e01,
}

KINDS = list(_GEN)


def generate(kind, seed):
    if kind not in _GEN:
        raise ValueError("unknown kind: %s" % kind)
    return _GEN[kind](_rng(kind, seed), seed)
