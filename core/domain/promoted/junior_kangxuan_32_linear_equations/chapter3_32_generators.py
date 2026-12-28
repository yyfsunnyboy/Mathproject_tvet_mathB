from math import gcd as _qa_gcd
from fractions import Fraction as F
from random import Random

_SCOPE = "g7-ch3-linear-equations-v1"

KINDS = [
    "32_b01", "32_b02a", "32_b02b", "32_b02c", "32_b03", "32_b04a", "32_b04b",
    "32_b05a", "32_b05b", "32_b05c", "32_b05d", "32_b05e", "32_b05f",
    "32_m01", "32_m02", "ch3_c03", "ch3_c04", "ch3_u04", "ch3_u05",
    "ch3_u06", "ch3_u07", "ch3_k02", "ch3_k03", "ch3_k04",
]


class _Retry(Exception):
    pass


# ---------------------------------------------------------------- helpers
def fs(q):
    q = F(q)
    return str(q.numerator) if q.denominator == 1 else "%d/%d" % (q.numerator, q.denominator)


def dec(q):
    """Integer, exact terminating decimal, or fraction string."""
    q = F(q)
    if q.denominator == 1:
        return str(q.numerator)
    for k in range(1, 7):
        if (10 ** k) % q.denominator == 0:
            n = q * 10 ** k
            neg = n < 0
            s = str(abs(int(n))).zfill(k + 1)
            s = s[:-k] + "." + s[-k:]
            s = s.rstrip("0").rstrip(".")
            return ("-" if neg else "") + s
    return fs(q)


def nz(rng, lo, hi):
    while True:
        v = rng.randint(lo, hi)
        if v != 0:
            return v


def mono(a, v="x"):
    s = dec(a)
    if "/" in s:
        s = "(" + s + ")"
    if s == "1":
        return v
    if s == "-1":
        return "-" + v
    return s + v


def join_terms(ts):
    out = ts[0]
    for t in ts[1:]:
        if t.startswith("-"):
            out += " - " + t[1:]
        else:
            out += " + " + t
    return out


def lin(a, b, v="x"):
    a, b = F(a), F(b)
    ts = []
    if a != 0:
        ts.append(mono(a, v))
    if b != 0 or not ts:
        ts.append(dec(b))
    return join_terms(ts)


def par(k, a, b, v="x"):
    ks = "" if k == 1 else ("-" if k == -1 else str(k))
    return "%s(%s)" % (ks, lin(a, b, v))


def _choices(texts):
    if len(set(texts)) != len(texts):
        raise _Retry()
    return [{"label": chr(65 + i), "text": t} for i, t in enumerate(texts)]


def _shuffle(rng, texts, correct):
    idx = list(range(len(texts)))
    rng.shuffle(idx)
    new = [texts[i] for i in idx]
    labels = [chr(65 + j) for j, i in enumerate(idx) if i in correct]
    return new, labels


def _R(stem, mode, answer, givens, steps, fields=None, choices=None, table=None):
    return dict(stem=stem, answer_mode=mode, answer=answer, givens=givens,
                reference_steps=steps, fields=fields, choices=choices, table_data=table)


def _single(rng, stem, texts, ci, givens, steps):
    new, labs = _shuffle(rng, texts, {ci})
    return _R(stem, "single_choice", labs[0], givens, steps, choices=_choices(new))


def _yesno(stem, yes, givens, steps, ytxt="是", ntxt="否"):
    ch = [{"label": "A", "text": ytxt}, {"label": "B", "text": ntxt}]
    return _R(stem, "single_choice", "A" if yes else "B", givens, steps, choices=ch)


def _eqfield(stem_ans, givens, steps, stem):
    fields = [{"key": "eq", "label": "方程式", "mode": "equation"}]
    return _R(stem, "multi_field", {"eq": stem_ans}, givens, steps, fields=fields)


def _solve(lc, lk, rc, rk):
    """lc*x+lk = rc*x+rk"""
    d = F(lc) - F(rc)
    if d == 0:
        raise _Retry()
    return (F(rk) - F(lk)) / d


# ------------------------------------------------- good / bad equation pools
def _good(rng, v, t):
    if t == 0:
        a, b, c = nz(rng, -9, 9), nz(rng, -12, 12), nz(rng, -20, 20)
        return ("%s = %d" % (lin(a, b, v), c), True, "是等式，化簡後 %s 的係數 %d 不為 0" % (v, a))
    if t == 1:
        a, c = nz(rng, -8, 8), nz(rng, -8, 8)
        if a == c:
            raise _Retry()
        b, d = nz(rng, -9, 9), nz(rng, -9, 9)
        return ("%s = %s" % (lin(a, b, v), lin(c, d, v)), True,
                "移項後 %s 的係數為 %d，不為 0" % (v, a - c))
    if t == 2:
        k = rng.choice([2, 3, 4, 5, -2, -3])
        m, n = nz(rng, -9, 9), nz(rng, -20, 20)
        return ("%s = %d" % (par(k, 1, m, v), n), True, "展開後 %s 的係數為 %d，不為 0" % (v, k))
    d = rng.randint(2, 6)
    b, c = nz(rng, -9, 9), nz(rng, -15, 15)
    return ("%s = %d" % (join_terms(["%s/%d" % (v, d), dec(b)]), c), True,
            "是等式，只含一個未知數，且 %s 的係數為 1/%d" % (v, d))


def _bad(rng, v, w, t):
    if t == 0:
        a, b = nz(rng, -9, 9), nz(rng, -12, 12)
        return (lin(a, b, v), False, "沒有等號，只是代數式")
    if t == 1:
        a, b, d = nz(rng, -8, 8), nz(rng, -9, 9), nz(rng, -9, 9)
        if b == d:
            raise _Retry()
        return ("%s = %s" % (lin(a, b, v), lin(a, d, v)), False, "移項後未知數項消去，不是一元一次方程式")
    if t == 2:
        b, c = nz(rng, -9, 9), nz(rng, -20, 20)
        return ("%s = %d" % (join_terms([v + "²", dec(b)]), c), False, "最高次項是二次")
    if t == 3:
        a, c = nz(rng, -5, 5), nz(rng, -20, 20)
        return ("%s = %d" % (join_terms([mono(a, v), w]), c), False, "含有兩個未知數")
    if t == 4:
        p, q = rng.randint(2, 9), rng.randint(2, 9)
        return ("%d + %d = %d" % (p, q, p + q), False, "沒有未知數")
    a, b, c = nz(rng, -9, 9), nz(rng, -9, 9), nz(rng, -20, 20)
    return ("%s > %d" % (lin(a, b, v), c), False, "是不等式，不是等式")


def _vars(rng):
    v = rng.choice(["x", "y", "t"])
    w = rng.choice([c for c in "xyzt" if c != v])
    return v, w


# ---------------------------------------------------------------- kinds
def _b01(rng):
    v, w = _vars(rng)
    ng = rng.choice([2, 3])
    items = [_good(rng, v, t) for t in rng.sample(range(4), ng)]
    items += [_bad(rng, v, w, t) for t in rng.sample(range(6), 6 - ng)]
    texts = [i[0] for i in items]
    correct = {i for i, it in enumerate(items) if it[1]}
    idx = list(range(6))
    rng.shuffle(idx)
    new = [items[i] for i in idx]
    labs = [chr(65 + j) for j, i in enumerate(idx) if i in correct]
    stem = "下列六個式子中，哪些是一元一次方程式？（可複選）"
    steps = ["一元一次方程式需：是等式、只有一個未知數、化簡後未知數最高次數為 1 且係數不為 0。"]
    steps += ["%s：%s" % (chr(65 + j), new[j][2]) for j in range(6)]
    return _R(stem, "multi_choice", labs, {"items": texts}, steps,
              choices=_choices([n[0] for n in new]))


def _b02a(rng):
    sc = [("小安", "小琪", "張", "貼紙"), ("阿哲", "小瑜", "顆", "彈珠"),
          ("小宇", "小晴", "本", "故事書"), ("阿翔", "小芸", "枝", "色鉛筆")]
    A, B, u, th = rng.choice(sc)
    k, m, s = rng.randint(2, 5), rng.randint(2, 9), rng.choice([1, -1])
    x0 = rng.randint(5, 20)
    rel = k * x0 + s * m
    if rel <= 0:
        raise _Retry()
    N = x0 + rel
    stem = ("%s有 x %s%s，%s的%s是%s的 %d 倍%s %d %s，兩人合計 %d %s。"
            "設%s有 x %s，列出方程式，不必求解。"
            % (A, u, th, B, th, A, k, "多" if s > 0 else "少", m, u, N, u, A, u))
    ans = "x + (%s) = %d" % (lin(k, s * m), N)
    return _eqfield(ans, {"multiplier": k, "offset": s * m, "total": N},
                    ["設原量為 x，相關量為 %s。" % lin(k, s * m), "兩者相加等於總量。"], stem)


def _b02b(rng):
    n, m, s = rng.randint(3, 8), rng.randint(2, 9), rng.choice([1, -1])
    x0 = rng.randint(m + 2, m + 14)
    L = n * (x0 + s * m)
    act = "再接上 %d 公分的接頭" % m if s > 0 else "再剪去 %d 公分" % m
    stem = ("一條彩帶由 %d 段相同長度的小段接成。每一小段都是用一根 x 公分的細條%s，"
            "全長共 %d 公分。列出關於 x 的方程式，不必求解（不必化簡）。" % (n, act, L))
    ans = "%d(%s) = %d" % (n, lin(1, s * m), L)
    return _eqfield(ans, {"segments": n, "offset": s * m, "total_length": L},
                    ["每段長 %s 公分。" % lin(1, s * m), "段數 × 每段長 = 全長。"], stem)


def _b02c(rng):
    a, c = rng.randint(1, 4), rng.randint(1, 4)
    if a == c:
        raise _Retry()
    b, d = rng.randint(-3, 8), rng.randint(-3, 8)
    x0 = rng.randint(2, 9)
    l, w = a * x0 + b, c * x0 + d
    if l <= 0 or w <= 0 or l == w:
        raise _Retry()
    P = 2 * (l + w)
    stem = ("長方形 ABCD 中，AB = (%s) 公分，BC = (%s) 公分（CD 與 AB 等長，DA 與 BC 等長），"
            "周長為 %d 公分。列出關於 x 的方程式，不必求解。" % (lin(a, b), lin(c, d), P))
    ans = "2((%s) + (%s)) = %d" % (lin(a, b), lin(c, d), P)
    return _eqfield(ans, {"AB": lin(a, b), "BC": lin(c, d), "perimeter": P},
                    ["周長 = 2 ×（長 + 寬）。", "代入 AB、BC 的表示式並令其等於周長。"], stem)


def _b03(rng):
    x0 = nz(rng, -6, 6)
    wrong = rng.randrange(3)
    eqs, texts, truth, lines = [], [], [], []
    for i in range(3):
        a, b = nz(rng, -7, 7), nz(rng, -12, 12)
        c = 0 if rng.random() < 0.4 else nz(rng, -7, 7)
        if a == c:
            raise _Retry()
        d = a * x0 + b - c * x0
        if i == wrong:
            d += nz(rng, -4, 4)
        L, R = a * x0 + b, c * x0 + d
        texts.append("%s = %s" % (lin(a, b), lin(c, d)))
        truth.append(L == R)
        lines.append((L, R))
    new, labs = _shuffle(rng, texts, {i for i in range(3) if truth[i]})
    order = [texts.index(t) for t in new]
    steps = ["把 x = %d 代入，比較左右兩邊。" % x0]
    for j, i in enumerate(order):
        steps.append("%s：左邊 %d，右邊 %d，%s" % (chr(65 + j), lines[i][0], lines[i][1],
                                              "相等" if truth[i] else "不相等"))
    return _R("已知 x = %d，下列哪些方程式成立？（可複選）" % x0, "multi_choice", labs,
              {"candidate_x": x0, "equations": texts}, steps, choices=_choices(new))


def _b04common(rng, items, vals, stem, steps, givens):
    keys = ["p", "q", "r", "s"]
    fields = [{"key": k, "label": "(%d) %s" % (i + 1, items[i]), "mode": "numeric"}
              for i, k in enumerate(keys)]
    table = {"headers": ["算式", "值"],
             "rows": [[items[i], "（%s）" % keys[i]] for i in range(4)]}
    ans = {keys[i]: fs(vals[i]) for i in range(4)}
    return _R(stem, "multi_field", ans, givens, steps, fields=fields, table=table)


def _b04a(rng):
    k, N = rng.randint(2, 9), nz(rng, -30, 30)
    c1, c2 = rng.randint(1, 9), rng.randint(1, 9)
    m = rng.choice([2, 3, 4, 5, -2, -3])
    mult = rng.choice([F(1, 10), F(3, 10), F(1, 5), F(1, 4), F(2, 3), F(1, 2), F(3, 4)])
    ms = dec(mult)
    if "/" in ms:
        ms = "(" + ms + ")"
    items = ["%dx + %d" % (k, c1), "%dx - %d" % (k, c2), lin(k * m, 0), "%s×(%dx)" % (ms, k)]
    vals = [N + c1, N - c2, m * N, mult * N]
    stem = "已知 %dx = %d。利用等量公理，求下列各式的值。" % (k, N)
    steps = ["兩邊同加或同減同一數，等式仍成立。", "兩邊同乘同一數，等式仍成立。"]
    return _b04common(rng, items, vals, stem, steps,
                      {"k": k, "N": N, "add": c1, "sub": c2, "int_multiple": m, "rational_multiple": fs(mult)})


def _b04b(rng):
    k, N = rng.randint(2, 9), nz(rng, -30, 30)
    c1, c2 = rng.randint(1, 9), rng.randint(1, 9)
    m, d = rng.choice([2, 3, 4, 5, -2, -3]), nz(rng, -9, 9)
    q = rng.randint(2, 6)
    r = rng.choice([F(1, 2), F(1, 3), F(3, 2), F(-1, 4), F(5, 2), F(-2, 3)])
    items = ["%dx + %d" % (k, c1), "%d - %dx" % (c2, k),
             "%d×(%dx) %s %d" % (m, k, "+" if d > 0 else "-", abs(d)),
             "%dx ÷ %d %s %s" % (k, q, "+" if r > 0 else "-", fs(abs(r)))]
    vals = [N + c1, c2 - N, m * N + d, F(N, q) + r]
    stem = "已知 %dx = %d。以同一個條件，求下列四個式子的值。" % (k, N)
    steps = ["把 %dx 視為整體，其值為 %d。" % (k, N), "依序進行加、減、乘、除與加減常數。"]
    return _b04common(rng, items, vals, stem, steps,
                      {"k": k, "N": N, "c1": c1, "c2": c2, "m": m, "d": d, "q": q, "r": fs(r)})


def _num(stem, sol, givens, steps):
    return _R(stem, "numeric", fs(sol), givens, steps)


def _b05a(rng):
    a, d = rng.randint(1, 5), rng.randint(2, 9)
    if a == d:
        raise _Retry()
    c = nz(rng, -9, 9)
    e = nz(rng, -8, 8)
    n = c + e
    t = ("x/%d" % d) if a == 1 else ("%dx/%d" % (a, d))
    eq = "%s = %d" % (join_terms([t, dec(c)]), n)
    sol = F(d * (n - c), a)
    return _num("解方程式：%s。（答案以整數或最簡分數表示）" % eq, sol,
                {"a": a, "d": d, "c": c, "n": n},
                ["兩邊同減 (%d)：%s = %d。" % (c, t, n - c), "兩邊同乘 %d 再除以 %d。" % (d, a)])


def _b05b(rng):
    a, c = rng.randint(2, 7), nz(rng, -9, 9)
    if rng.random() < 0.65:
        d = c + (a - 1) * nz(rng, -8, 8)
    else:
        d = nz(rng, -12, 12)
    if d == 0 or d == c:
        raise _Retry()
    sol = _solve(-1, c, -a, d)
    return _num("解方程式：%s = %s。" % (lin(-1, c), lin(-a, d)), sol,
                {"a": a, "c": c, "d": d},
                ["移項：未知數項放一邊，常數項放另一邊。", "兩邊同除以未知數的係數。"])


def _b05c(rng):
    p = F(rng.randint(-29, 29), 10)
    q = F(rng.randint(-50, 50), 10)
    if p.denominator == 1 or q.denominator == 1:
        raise _Retry()
    r = nz(rng, -6, 6)
    x0 = nz(rng, -8, 8)
    s = q + (p - r) * x0
    if s == 0:
        raise _Retry()
    L, R = lin(p, q), lin(r, s)
    if rng.random() < 0.5:
        L, R = R, L
    return _num("解方程式：%s = %s。" % (L, R), F(x0),
                {"decimal_coef": dec(p), "int_coef": r, "consts": [dec(q), dec(s)]},
                ["兩邊同乘 10 化為整數係數，或直接移項。", "合併同類項後求 x。"])


def _b05d(rng):
    k = rng.choice([2, 3, 4, 5, -2, -3, -4])
    a, b = nz(rng, -4, 4), nz(rng, -6, 6)
    c = nz(rng, 1, 6) * (-1 if k * a > 0 else 1)
    x0 = nz(rng, -6, 6)
    d = k * (a * x0 + b) - c * x0
    if rng.random() < 0.3:
        d += nz(rng, -3, 3)
    sol = _solve(k * a, k * b, c, d)
    if sol == 0:
        raise _Retry()
    return _num("解方程式：%s = %s。" % (par(k, a, b), lin(c, d)), sol,
                {"k": k, "a": a, "b": b, "c": c, "d": d},
                ["先用分配律展開括號。", "移項、合併後求 x。"])


def _b05e(rng):
    p1, p2 = nz(rng, -4, 4), nz(rng, -4, 4)
    a1, a2 = nz(rng, -3, 3), nz(rng, -3, 3)
    b1, b2 = nz(rng, -6, 6), nz(rng, -6, 6)
    if p1 * a1 == p2 * a2:
        raise _Retry()
    x0 = nz(rng, -6, 6)
    e = p1 * (a1 * x0 + b1) - p2 * (a2 * x0 + b2)
    if abs(e) > 25:
        raise _Retry()
    rt = [par(p2, a2, b2)] + ([str(e)] if e else [])
    sol = _solve(p1 * a1, p1 * b1, p2 * a2, p2 * b2 + e)
    return _num("解方程式：%s = %s。" % (par(p1, a1, b1), join_terms(rt)), sol,
                {"left": [p1, a1, b1], "right": [p2, a2, b2], "extra": e},
                ["兩邊各自用分配律展開（注意負號）。", "移項合併後求 x。"])


def _b05f(rng):
    d1, d2 = rng.sample(range(2, 10), 2)
    a, c = nz(rng, -3, 3), nz(rng, -3, 3)
    b, e = rng.randint(-6, 6), rng.randint(-6, 6)
    if b == e or F(a, d1) == F(c, d2):
        raise _Retry()

    def xt(n, d):
        core = "x" if abs(n) == 1 else "%dx" % abs(n)
        return ("-" if n < 0 else "") + core + "/%d" % d
    L = join_terms([xt(a, d1)] + ([dec(b)] if b else []))
    R = join_terms([xt(c, d2)] + ([dec(e)] if e else []))
    sol = _solve(F(a, d1), b, F(c, d2), e)
    if sol == 0 or abs(sol.numerator) > 200 or sol.denominator > 40:
        raise _Retry()
    return _num("解方程式：%s = %s。（答案以整數或最簡分數表示）" % (L, R), sol,
                {"d1": d1, "d2": d2, "a": a, "c": c, "b": b, "e": e},
                ["兩邊同乘 %d 與 %d 的公倍數 %d 去分母。" % (d1, d2, d1 * d2 // _qa_gcd(d1, d2)),
                 "移項合併後求 x。"])


def _m01(rng):
    x0 = nz(rng, -6, 6)
    p, r = nz(rng, -7, 7), nz(rng, -7, 7)
    if p == r:
        raise _Retry()
    q = nz(rng, -9, 9)
    s = q + (p - r) * x0
    k = nz(rng, -6, 6)
    if rng.random() < 0.5:
        b = nz(rng, -9, 9)
        n = k * x0 + b
        second = "%s = %d" % (join_terms(["kx", dec(b)]), n)
    else:
        m = nz(rng, -6, 6)
        if x0 + m == 0:
            raise _Retry()
        n = k * (x0 + m)
        second = "k(%s) = %d" % (lin(1, m), n)
    return _num("方程式 %s = %s 與方程式 %s 的解相同（且解不為 0）。求 k 的值。"
                % (lin(p, q), lin(r, s), second), F(k),
                {"first": [p, q, r, s], "second": second},
                ["先解第一個方程式得 x。", "把 x 代入第二個方程式，解 k。"])


def _m02(rng):
    d1, d2 = rng.sample(range(2, 8), 2)
    a, c = nz(rng, -4, 4), nz(rng, -4, 4)
    b, e = nz(rng, -8, 8), nz(rng, -8, 8)
    A, B = F(a, d1) + F(c, d2), F(b, d1) + F(e, d2)
    if A == 0 or B == 0:
        raise _Retry()
    sol = -B / A
    if abs(sol.numerator) > 200 or sol.denominator > 40:
        raise _Retry()
    E1, E2 = "(%s)/%d" % (lin(a, b), d1), "(%s)/%d" % (lin(c, e), d2)
    return _num("已知 %s 與 %s 互為相反數，求 x。（答案以整數或最簡分數表示）" % (E1, E2), sol,
                {"expr1": E1, "expr2": E2},
                ["互為相反數，兩數相加為 0。", "兩邊同乘 %d 去分母後解 x。" % (d1 * d2)])


def _c03(rng):
    v, w = _vars(rng)
    allgood = rng.random() < 0.5
    items = [_good(rng, v, t) for t in rng.sample(range(4), 3 if allgood else 2)]
    if not allgood:
        items.append(_bad(rng, v, w, rng.randint(0, 5)))
        rng.shuffle(items)
    stem = "判斷：下列三個式子是否全部都是一元一次方程式？\n" + "\n".join(
        "(%d) %s" % (i + 1, it[0]) for i, it in enumerate(items))
    steps = ["(%d) %s" % (i + 1, it[2]) for i, it in enumerate(items)]
    return _yesno(stem, allgood, {"items": [i[0] for i in items]}, steps,
                  "是，全部都是", "不是，至少有一個不是")


def _c04(rng):
    a, b, c = nz(rng, -6, 6), nz(rng, -9, 9), nz(rng, -20, 20)
    valid = rng.random() < 0.5
    t = rng.randint(0, 2)
    sub = "減去 %d" % b if b > 0 else "加上 %d" % -b
    add = "加上 %d" % b if b > 0 else "減去 %d" % -b
    if valid:
        if t == 0:
            desc, res = "兩邊都%s" % sub, "%s = %d" % (lin(a, 0), c - b)
        elif t == 1:
            m = rng.choice([2, 3, 4, -2, -3])
            desc, res = "兩邊都乘以 %d" % m, "%s = %d" % (lin(m * a, m * b), m * c)
        else:
            m = rng.randint(1, 9)
            desc, res = "兩邊都加上 %d" % m, "%s = %d" % (lin(a, b + m), c + m)
    else:
        if t == 0:
            desc, res = "左邊%s，右邊%s" % (sub, add), "%s = %d" % (lin(a, 0), c + b)
        elif t == 1:
            m = rng.choice([2, 3, 4, -2, -3])
            if c + m == m * c:
                raise _Retry()
            desc, res = "左邊乘以 %d，右邊加上 %d" % (m, m), "%s = %d" % (lin(m * a, m * b), c + m)
        else:
            desc, res = "左邊%s，右邊不變" % sub, "%s = %d" % (lin(a, 0), c)
    stem = "已知方程式 %s = %d。小明的步驟：%s，得到 %s。這個步驟是否符合等量公理（等號兩邊做相同的運算）？" % (
        lin(a, b), c, desc, res)
    return _yesno(stem, valid, {"equation": [a, b, c], "step": desc},
                  ["等量公理要求等號兩邊同時做相同的運算。", "檢查左右兩邊所做的運算是否一致。"],
                  "符合", "不符合")


def _u04(rng):
    d, c, n = rng.randint(2, 9), nz(rng, -9, 9), rng.randint(2, 15)
    if n == c:
        raise _Retry()
    minus_c = "%d - %d" % (n, c) if c > 0 else "%d + %d" % (n, -c)
    plus_c = "%d + %d" % (n, c) if c > 0 else "%d - %d" % (n, -c)
    cand = [
        ("x = (%s) × %d" % (minus_c, d), F(d * (n - c))),
        ("x = (%s) × %d" % (plus_c, d), F(d * (n + c))),
        ("x = (%s) ÷ %d" % (minus_c, d), F(n - c, d)),
        ("x = %s ÷ %d" % (minus_c.replace(" %s " % ("-" if c > 0 else "+"), " %s " % ("-" if c > 0 else "+")) if False else
                         ("%d - %d" % (n, c) if c > 0 else "%d + %d" % (n, -c)), d), F(0)),
        ("x = (%s) + %d" % (minus_c, d), F(n - c + d)),
    ]
    cand[3] = ("x = %d %s %d ÷ %d" % (n, "-" if c > 0 else "+", abs(c), d), n - F(c, d))
    pick = [cand[0]] + [cand[i] for i in rng.sample([1, 2, 3, 4], 3)]
    if len(set(p[1] for p in pick)) != 4:
        raise _Retry()
    texts = [p[0] for p in pick]
    eq = "%s = %d" % (join_terms(["x/%d" % d, dec(c)]), n)
    return _single(rng, "解方程式 %s 時，下列哪一個算式可以求出 x？" % eq, texts, 0,
                   {"d": d, "c": c, "n": n},
                   ["先兩邊減 (%d)，得 x/%d = %d。" % (c, d, n - c), "再兩邊乘 %d。" % d])


def _u05(rng):
    p, q = F(rng.randint(-29, 29), 10), F(rng.randint(-50, 50), 10)
    r = F(rng.randint(-29, 29), 10)
    x0 = nz(rng, -8, 8)
    s = q + (p - r) * x0
    if any(t.denominator == 1 for t in (p, q, r, s)) or p == r:
        raise _Retry()
    orig = "%s = %s" % (lin(p, q), lin(r, s))

    def E(a, b, c, d):
        return "%s = %s" % (lin(a, b), lin(c, d)), _solve(a, b, c, d)
    opts = [E(10 * p, 10 * q, 10 * r, 10 * s),
            E(10 * p, 100 * q, 10 * r, 100 * s),
            E(100 * p, 10 * q, 100 * r, 10 * s),
            E(10 * p, 10 * q, 10 * r, -10 * s)]
    if opts[0][1] != x0 or any(o[1] == x0 for o in opts[1:]):
        raise _Retry()
    texts = [o[0] for o in opts]
    return _single(rng, "方程式 %s 的解為何？下列哪一個整數係數方程式與它的解完全相同？" % orig
                   if False else "下列哪一個整數係數方程式，與 %s 的解完全相同？" % orig,
                   texts, 0, {"decimal_equation": orig},
                   ["各項同乘 10，係數與常數都變成整數，解不變。", "其他選項的縮放不一致，解會改變。"])


def _u06(rng):
    x0 = nz(rng, -6, 6)
    a, c = nz(rng, -6, 6), nz(rng, -6, 6)
    if a == c:
        raise _Retry()
    b = nz(rng, -9, 9)
    d = a * x0 + b - c * x0
    if d == 0:
        raise _Retry()
    m = rng.choice([2, 3, 4, 5, 6, -2, -3, -4])
    cands = [x0 * m, F(x0, m), x0 + m, x0 - m]
    seen, ds = {F(x0)}, []
    for v in cands:
        if F(v) not in seen:
            seen.add(F(v))
            ds.append(F(v))
    if len(ds) < 3:
        raise _Retry()
    ds = rng.sample(ds, 3)
    texts = ["x = %d" % x0] + ["x = %s" % fs(v) for v in ds]
    stem = ("已知 %s = %s 的解為 x = %d。把等號兩邊同乘 %d，得到 %d(%s) = %d(%s)。"
            "新方程式的解是下列何者？" % (lin(a, b), lin(c, d), x0, m, m, lin(a, b), m, lin(c, d)))
    return _single(rng, stem, texts, 0, {"equation": [a, b, c, d], "root": x0, "multiplier": m},
                   ["兩邊同乘同一個不為 0 的數，所得方程式與原方程式有相同的解。"])


def _u07(rng):
    p, q = rng.choice([(1, 2), (2, 3), (3, 4), (2, 5), (3, 5), (1, 3)])
    t, m = rng.randint(2, 8), rng.randint(1, 8)
    L = q * t
    sm = p * t + m
    if sm >= L:
        raise _Retry()
    N = L + sm
    ob, unit, prop = rng.choice([("兩條繩子", "公尺", "長度"), ("兩桶果汁", "公升", "容量"),
                                 ("兩袋米", "公斤", "重量")])
    texts = ["x + (%d/%d)(x - %d) = %d" % (q, p, m, N),
             "x + (%d/%d)x + %d = %d" % (p, q, m, N),
             "x + (%d/%d)(x + %d) = %d" % (q, p, m, N),
             "x + (%d/%d)(x - %d) = %d" % (p, q, m, N)]
    roots = [(F(N) + F(m * q, p)) / (1 + F(q, p)),
             (N - F(m)) / (1 + F(p, q)),
             (F(N) - F(m * q, p)) / (1 + F(q, p)),
             (F(N) + F(m * p, q)) / (1 + F(p, q))]
    if roots[0] != sm or len(set(roots)) != 4:
        raise _Retry()
    stem = ("%s的%s合計 %d %s，較小的那一個是較大的那一個的 %d/%d 再多 %d %s。"
            "設較小的為 x %s，下列哪一個方程式可以求出 x？" % (ob, prop, N, unit, p, q, m, unit, unit))
    return _single(rng, stem, texts, 0, {"total": N, "fraction": "%d/%d" % (p, q), "extra": m},
                   ["較小 x = (p/q)×較大 + m，所以較大 = (x - m)×(q/p)。", "較小 + 較大 = 總和。"])


def _k02(rng):
    a, b = nz(rng, -9, 9), nz(rng, -9, 9)
    if a == b:
        raise _Retry()
    c = nz(rng, -30, 30)
    stem = "已知 %s = %s，求 (%s) - (%s) 的值。" % (lin(a, 0), lin(b, c), mono(a), mono(b))
    return _num(stem, F(c), {"a": a, "b": b, "c": c},
                ["兩邊同減 (%s)：左邊 - (%s) 即為所求。" % (mono(b), mono(b)), "右邊剩下常數項。"])


def _k03(rng):
    x0 = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4, F(1, 2), F(-1, 2), F(3, 2)])
    x0 = F(x0)
    c = F(nz(rng, -9, 9), rng.choice([2, 3, 4]))
    f = F(nz(rng, -9, 9), rng.choice([2, 3, 4]))
    e = nz(rng, -5, 5)
    if c == f:
        raise _Retry()
    k = (e * x0 + f - c) / x0
    if k == 0 or k == e:
        raise _Retry()
    eq = "%s = %s" % (join_terms(["kx", dec(c)]), lin(e, f))
    return _num("已知 x = %s 是方程式 %s 的解，求 k 的值。（答案以整數或最簡分數表示）" % (fs(x0), eq),
                k, {"root": fs(x0), "equation": eq},
                ["把 x = %s 代入方程式。" % fs(x0), "得到關於 k 的一次方程式，解出 k。"])


def _k04(rng):
    b, a = rng.randint(2, 5), rng.randint(1, 4)
    c, d = nz(rng, -5, 5), rng.randint(1, 6)
    x0 = nz(rng, -3, 5)
    n = a * x0 + c + d
    if not 1 <= n <= 12:
        raise _Retry()
    stem = "已知 %d^(%s) × %d^%d = %d^%d，求 x 的值。" % (b, lin(a, c), b, d, b, n)
    return _num(stem, F(x0), {"base": b, "coef": a, "const": c, "exp_add": d, "right_exp": n},
                ["同底數相乘，指數相加：(%s) + %d。" % (lin(a, c), d), "底數相同且大於 1，指數必相等，解一次方程式。"])


_GEN = {
    "32_b01": _b01, "32_b02a": _b02a, "32_b02b": _b02b, "32_b02c": _b02c, "32_b03": _b03,
    "32_b04a": _b04a, "32_b04b": _b04b, "32_b05a": _b05a, "32_b05b": _b05b,
    "32_b05c": _b05c, "32_b05d": _b05d, "32_b05e": _b05e, "32_b05f": _b05f,
    "32_m01": _m01, "32_m02": _m02, "ch3_c03": _c03, "ch3_c04": _c04,
    "ch3_u04": _u04, "ch3_u05": _u05, "ch3_u06": _u06, "ch3_u07": _u07,
    "ch3_k02": _k02, "ch3_k03": _k03, "ch3_k04": _k04,
}


def generate(kind, seed):
    if kind not in _GEN:
        raise ValueError("unknown kind: %r" % (kind,))
    for attempt in range(500):
        rng = Random("%s:%s:%s:%d" % (_SCOPE, kind, seed, attempt))
        try:
            r = _GEN[kind](rng)
        except _Retry:
            continue
        return dict(kind=kind, seed=seed, stem=r["stem"], answer_mode=r["answer_mode"],
                    answer=r["answer"], givens=r["givens"], reference_steps=r["reference_steps"],
                    fields=r["fields"], choices=r["choices"], table_data=r["table_data"])
    raise RuntimeError("could not generate %s for seed %r" % (kind, seed))