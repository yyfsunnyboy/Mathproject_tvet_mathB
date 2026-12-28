from random import Random
from fractions import Fraction
from math import gcd


# ---------------- helpers ----------------
def _trim(p):
    p = list(p)
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return p


def _pmul(p, q):
    r = [0] * (len(p) + len(q) - 1)
    for i, x in enumerate(p):
        for j, y in enumerate(q):
            r[i + j] += x * y
    return r


def _padd(p, q):
    n = max(len(p), len(q))
    r = [(p[i] if i < len(p) else 0) + (q[i] if i < len(q) else 0) for i in range(n)]
    return _trim(r)


def _pev(p, x):
    s = 0
    for c in reversed(p):
        s = s * x + c
    return s


def _poly_str(co, var="x"):
    terms = []
    for k in range(len(co) - 1, -1, -1):
        c = co[k]
        if c == 0:
            continue
        a = abs(c)
        if k == 0:
            body = str(a)
        else:
            v = var if k == 1 else "%s^%d" % (var, k)
            body = v if a == 1 else "%d%s" % (a, v)
        terms.append((c < 0, body))
    if not terms:
        return "0"
    s = ("-" if terms[0][0] else "") + terms[0][1]
    for neg, b in terms[1:]:
        s += (" - " if neg else " + ") + b
    return s


def _lin(a, b, var="x"):
    return _poly_str([b, a], var)


def _cs(k):
    return "" if k == 1 else ("-" if k == -1 else str(k))


def _plus(s, t):
    return s + (" - " + t[1:] if t.startswith("-") else " + " + t)


def _nz(rng, lo, hi):
    while True:
        v = rng.randint(lo, hi)
        if v:
            return v


def _want(rng, seed):
    r = rng.random() < 0.5
    try:
        return int(seed) % 2 == 0
    except Exception:
        return r


def _prim(b, a):
    g = gcd(abs(a), abs(b))
    s = 1 if a > 0 else -1
    return s * g, (abs(a) // g, (s * b) // g)


def _comb(c, items):
    facs = {}
    for a, b in items:
        k, t = _prim(b, a)
        c *= k
        facs[t] = facs.get(t, 0) + 1
    return c, facs


def _order(facs):
    return sorted(facs, key=lambda t: (Fraction(-t[1], t[0]), t[0]))


def _lin_ans(a, b, var):
    if b == 0:
        return var
    t = var if a == 1 else "%d*%s" % (a, var)
    return "(%s%+d)" % (t, b)


def _fs(c, facs, var="x"):
    parts = []
    for t in _order(facs):
        s = _lin_ans(t[0], t[1], var)
        if facs[t] > 1:
            s += "^%d" % facs[t]
        parts.append(s)
    pre = "" if c == 1 else ("-" if c == -1 else "%d*" % c)
    return pre + "*".join(parts)


def _hum(c, facs, var="x"):
    s = ""
    for t in _order(facs):
        u = _lin(t[0], t[1], var)
        if t != (1, 0):
            u = "(" + u + ")"
        if facs[t] > 1:
            u += "^%d" % facs[t]
        s += u
    return _cs(c) + s


def _expand(c, facs):
    p = [c]
    for (a, b), e in facs.items():
        for _ in range(e):
            p = _pmul(p, [b, a])
    return p


def _res(kind, seed, stem, mode, answer, givens, steps, fields=None, choices=None, diagram=None):
    return {"kind": kind, "seed": seed, "stem": stem, "answer_mode": mode, "answer": answer,
            "givens": givens, "reference_steps": steps, "fields": fields,
            "choices": choices, "diagram": diagram}


def _yn(kind, seed, stem, truth, givens, steps):
    ch = [{"key": "A", "text": "正確"}, {"key": "B", "text": "錯誤"}]
    g = dict(givens)
    g["statement_is_true"] = bool(truth)
    return _res(kind, seed, stem, "single_choice", "A" if truth else "B", g, steps, choices=ch)


def _mc(rng, correct, wrongs):
    items = [(correct, True)] + [(w, False) for w in wrongs]
    assert len(set(t for t, _ in items)) == 4
    rng.shuffle(items)
    keys = "ABCD"
    ch = [{"key": keys[i], "text": items[i][0]} for i in range(4)]
    ans = [keys[i] for i in range(4) if items[i][1]][0]
    return ch, ans


def _fact_res(kind, seed, stem, poly, c, facs, var, givens, steps):
    assert _expand(c, facs) == _trim(poly)
    g = dict(givens)
    g["variable"] = var
    g["expression_coeffs_low_to_high"] = list(poly)
    g["content"] = c
    g["linear_factors"] = [{"a": t[0], "b": t[1], "exp": facs[t]} for t in _order(facs)]
    steps = list(steps) + ["答案：" + _hum(c, facs, var)]
    return _res(kind, seed, stem, "fully_factorized", _fs(c, facs, var), g, steps)


def _fields(*labels):
    return [{"key": "p%d" % (i + 1), "label": l, "mode": "number"} for i, l in enumerate(labels)]


def _dv(p):
    return "(" + _lin(1, -p) + ")"


# ---------------- 31_b ----------------
def g_31_b01(rng, kind, seed):
    ps = rng.sample(range(-6, 7), 3)
    rs = rng.sample([v for v in range(-9, 10) if v], 3)
    i = rng.randrange(3)
    j = rng.choice([t for t in range(3) if t != i])
    k = rng.randrange(3)

    def sub(r):
        return "f(x) - %d" % r if r > 0 else "f(x) + %d" % (-r)

    correct = "%s 是 %s 的倍式" % (sub(rs[i]), _dv(ps[i]))
    wrongs = ["%s 是 %s 的倍式" % (sub(rs[i]), _dv(ps[j])),
              "%s 是 %s 的倍式" % (sub(-rs[i]), _dv(ps[i])),
              "f(x) 是 %s 的倍式" % _dv(ps[k])]
    ch, ans = _mc(rng, correct, wrongs)
    stem = "已知多項式 f(x) 除以 %s 的餘式為 %d，除以 %s 的餘式為 %d，除以 %s 的餘式為 %d。下列哪一個敘述一定正確？" % (
        _lin(1, -ps[0]), rs[0], _lin(1, -ps[1]), rs[1], _lin(1, -ps[2]), rs[2])
    steps = ["由餘式定理，f(%d) = %d，f(%d) = %d，f(%d) = %d。" % (ps[0], rs[0], ps[1], rs[1], ps[2], rs[2]),
             "所以 f(x) - %d 在 x = %d 時的值為 %d - %d = 0，故 %s 整除 f(x) - %d。" % (
                 rs[i], ps[i], rs[i], rs[i], _lin(1, -ps[i]), rs[i]),
             "其他選項代入後的值分別為 %d、%d、%d，皆不為 0，所以不成立。" % (
                 rs[j] - rs[i], 2 * rs[i], rs[k])]
    g = {"divisor_roots": ps, "remainders": rs, "target_index": i,
         "remainders_distinct_nonzero": True, "correct_statement": correct}
    return _res(kind, seed, stem, "single_choice", ans, g, steps, choices=ch)


def g_31_b02a(rng, kind, seed):
    want = _want(rng, seed)
    r = _nz(rng, -6, 6)
    a = rng.randint(1, 3)
    d = _nz(rng, -6, 6)
    f = _pmul([-r, 1], [d, a])
    if not want:
        f[0] += _nz(rng, -4, 4)
    f = _trim(f)
    val = _pev(f, r)
    assert (val == 0) == want
    lin = _lin(1, -r)
    stem = "判斷下列敘述是否正確：二次式 %s 可以被 %s 整除。" % (_poly_str(f), lin)
    steps = ["令 %s = 0，得 x = %d。" % (lin, r),
             "把 x = %d 代入二次式，得 %d。" % (r, val),
             "餘式為 0 才能整除；此值%s0，所以敘述%s。" % ("等於" if want else "不等於", "正確" if want else "錯誤")]
    g = {"quadratic_coeffs_low_to_high": f, "divisor": {"a": 1, "b": -r}, "root": str(r), "value_at_root": str(val)}
    return _yn(kind, seed, stem, want, g, steps)


def g_31_b02b(rng, kind, seed):
    want = _want(rng, seed)
    while True:
        p = rng.choice([2, 3, 4, 5])
        q = _nz(rng, -7, 7)
        if gcd(p, abs(q)) == 1:
            break
    m = rng.randint(1, 3)
    n = _nz(rng, -7, 7)
    f = _pmul([q, p], [n, m])
    if not want:
        f[0] += _nz(rng, -4, 4)
    f = _trim(f)
    root = Fraction(-q, p)
    val = _pev(f, root)
    assert (val == 0) == want
    lin = _lin(p, q)
    stem = "判斷下列敘述是否正確：二次式 %s 可以被 %s 整除。" % (_poly_str(f), lin)
    steps = ["令 %s = 0，得 x = %s。" % (lin, root),
             "把 x = %s 代入二次式，得 %s。" % (root, val),
             "餘式為 0 才能整除；此值%s0，所以敘述%s。" % ("等於" if want else "不等於", "正確" if want else "錯誤")]
    g = {"quadratic_coeffs_low_to_high": f, "divisor": {"a": p, "b": q}, "root": str(root), "value_at_root": str(val)}
    return _yn(kind, seed, stem, want, g, steps)


def g_31_b03(rng, kind, seed):
    while True:
        a1 = rng.choice([1, 1, 2])
        b1 = _nz(rng, -7, 7)
        a2 = rng.choice([1, 2, 3])
        b2 = _nz(rng, -7, 7)
        if gcd(a1, abs(b1)) == 1 and gcd(a2, abs(b2)) == 1 and (a1, b1) != (a2, b2):
            break
    c = rng.choice([1, 1, 2, 3, -1, -2])
    poly = [c * x for x in _pmul([b1, a1], [b2, a2])]
    cc, facs = _comb(c, [(a1, b1), (a2, b2)])
    stem = "已知 %s 是多項式 %s 的一個因式。請在整數範圍內將此多項式完全因式分解。" % (_lin(a1, b1), _poly_str(poly))
    steps = ["用已知因式 %s 去除原式（長除法或比較係數），得商式 %s。" % (_lin(a1, b1), _poly_str([c * b2, c * a2])),
             "所以原式 = (%s)(%s)。" % (_lin(a1, b1), _poly_str([c * b2, c * a2])),
             "商式若有公因數要提出，並確認每個一次因式的係數互質。"]
    return _fact_res(kind, seed, stem, poly, cc, facs, "x", {"known_factor": {"a": a1, "b": b1}}, steps)


def g_31_b04(rng, kind, seed):
    while True:
        p = rng.choice([1, 1, 2, 3])
        q = _nz(rng, -7, 7)
        a = _nz(rng, -7, 7)
        b = _nz(rng, -7, 7)
        if a + b != 0:
            break
    A, B, C = p * a, p * b + q * a, q * b
    stem = "已知 %s = (%s)(ax + b)，其中 a、b 為整數且等式對所有 x 都成立，求 a + b 的值。" % (
        _poly_str([C, B, A]), _lin(p, q))
    steps = ["展開右式：(%s)(ax + b) = %dx^2 + (%s)x + (%s)。" % (_lin(p, q), p, "%db + %da" % (p, q), "%db" % q),
             "比較 x^2 項係數：%da = %d，所以 a = %d。" % (p, A, a),
             "比較常數項：%db = %d，所以 b = %d。" % (q, C, b),
             "所以 a + b = %d。" % (a + b)]
    g = {"known_factor": {"a": p, "b": q}, "expanded_coeffs_low_to_high": [C, B, A], "unknown_factor": "ax+b"}
    return _res(kind, seed, stem, "number", str(Fraction(a + b)), g, steps)


def g_31_b05(rng, kind, seed):
    m = rng.choice([2, 3, 4, 5, -2, -3])
    p = rng.choice([1, 2, 3])
    q = _nz(rng, -7, 7)
    A = m * p
    a = m * q
    stem = "若 %sx^2 + ax + b = %sx(%s) 對所有 x 都成立，求 a、b 的值。" % (A, _cs(m), _lin(p, q))
    steps = ["展開右式：%sx(%s) = %sx^2 + (%d)x。" % (_cs(m), _lin(p, q), A, a),
             "比較 x 項係數得 a = %d。" % a,
             "右式沒有常數項，所以 b = 0。"]
    g = {"left": {"x2_coeff": A, "x_coeff": "a", "const": "b"}, "right_monomial_coeff": m,
         "right_linear": {"a": p, "b": q}}
    return _res(kind, seed, stem, "multi_field", {"a": str(a), "b": "0"}, g, steps,
                fields=[{"key": "a", "label": "a", "mode": "number"}, {"key": "b", "label": "b", "mode": "number"}])


def g_31_b06a(rng, kind, seed):
    pool = [(a, b) for a in (1, 2, 3) for b in range(-6, 7) if b and gcd(a, abs(b)) == 1]
    L1, L2, L3, L4 = rng.sample(pool, 4)
    fl = [L1, L2]
    gl = [L1, L3]
    rng.shuffle(fl)
    rng.shuffle(gl)
    c1 = rng.choice([1, 1, 2, 3])
    c2 = rng.choice([1, 1, 2, 3])

    def show(c, ls):
        return _cs(c) + "".join("(%s)" % _lin(*L) for L in ls)

    ch, ans = _mc(rng, "(%s)" % _lin(*L1), ["(%s)" % _lin(*L2), "(%s)" % _lin(*L3), "(%s)" % _lin(*L4)])
    stem = "已知 f(x) = %s，g(x) = %s。下列哪一個一次式是 f(x) 與 g(x) 的公因式？" % (show(c1, fl), show(c2, gl))
    steps = ["f(x) 的一次因式有 (%s)、(%s)。" % (_lin(*L1), _lin(*L2)),
             "g(x) 的一次因式有 (%s)、(%s)。" % (_lin(*L1), _lin(*L3)),
             "兩者都有的是 (%s)。" % _lin(*L1)]
    g = {"f": {"content": c1, "factors": [list(L) for L in fl]}, "g": {"content": c2, "factors": [list(L) for L in gl]},
         "common_factor": list(L1), "option_factors": [list(L1), list(L2), list(L3), list(L4)]}
    return _res(kind, seed, stem, "single_choice", ans, g, steps, choices=ch)


def g_31_b06b(rng, kind, seed):
    while True:
        l1 = rng.choice([1, 1, 2])
        l0 = _nz(rng, -6, 6)
        m1, n1 = rng.randint(1, 3), rng.randint(1, 3)
        m0, n0 = rng.randint(-8, 8), rng.randint(-8, 8)
        if gcd(l1, abs(l0)) == 1 and m1 != n1 and (m1, m0) != (n1, n0):
            break
    d1, d0 = m1 - n1, m0 - n0
    poly = _padd(_pmul([l0, l1], [m0, m1]), [-x for x in _pmul([l0, l1], [n0, n1])])
    c, facs = _comb(1, [(l1, l0), (d1, d0)])
    L = "(%s)" % _lin(l1, l0)
    stem = "將 %s(%s) - %s(%s) 在整數範圍內完全因式分解。" % (L, _lin(m1, m0), L, _lin(n1, n0))
    steps = ["兩項都有公因式 %s，提出：%s[(%s) - (%s)]。" % (L, L, _lin(m1, m0), _lin(n1, n0)),
             "化簡中括號：%s。" % _lin(d1, d0),
             "若 %s 還有公因數，要一併提出到最前面。" % _lin(d1, d0)]
    g = {"common_factor": {"a": l1, "b": l0}, "first_other": {"a": m1, "b": m0}, "second_other": {"a": n1, "b": n0}}
    return _fact_res(kind, seed, stem, poly, c, facs, "x", g, steps)


def g_31_b07a(rng, kind, seed):
    a = rng.randint(2, 9)
    stem = "完成下列和的平方展開式，①②③ 都填正整數：(x + ①)^2 = x^2 + 2×②×x + ③^2 = x^2 + %dx + %d。" % (2 * a, a * a)
    steps = ["(x + a)^2 = x^2 + 2×a×x + a^2。", "x 的係數 2a = %d，所以 a = %d。" % (2 * a, a),
             "常數項 a^2 = %d，與 a = %d 相符。" % (a * a, a), "①、②、③ 都是 %d。" % a]
    f = _fields("①：括號內的常數", "②：2×②×x 中的②", "③：③^2 中的③")
    return _res(kind, seed, stem, "multi_field", {"p1": str(a), "p2": str(a), "p3": str(a)},
                {"identity": "(x+a)^2=x^2+2ax+a^2", "x_coeff": 2 * a, "const": a * a}, steps, fields=f)


def g_31_b07b(rng, kind, seed):
    a = rng.randint(2, 9)
    stem = "完成下列差的平方展開式，①②③④ 都填正整數：(x - %d)^2 = x^2 - 2×①×x + ②^2 = x^2 - ③x + ④。" % a
    steps = ["(x - a)^2 = x^2 - 2×a×x + a^2，這裡 a = %d。" % a,
             "①、② 都是 %d。" % a, "③ = 2×%d = %d。" % (a, 2 * a), "④ = %d^2 = %d。" % (a, a * a)]
    f = _fields("①：2×①×x 中的①", "②：②^2 中的②", "③：x 的係數（取正整數）", "④：常數項")
    return _res(kind, seed, stem, "multi_field", {"p1": str(a), "p2": str(a), "p3": str(2 * a), "p4": str(a * a)},
                {"identity": "(x-a)^2=x^2-2ax+a^2", "a": a}, steps, fields=f)


def g_31_b07c(rng, kind, seed):
    m = rng.randint(2, 5)
    a = rng.randint(2, 9)
    stem = "完成下列平方差公式，①②③④ 都填正整數：%dx^2 - %d = (①x)^2 - (②)^2 = (%dx + ③)(%dx - ④)。" % (m * m, a * a, m, m)
    steps = ["%d = %d^2，所以第一個平方底數是 %dx，① = %d。" % (m * m, m, m, m),
             "%d = %d^2，所以第二個平方底數是 %d，② = %d。" % (a * a, a, a, a),
             "A^2 - B^2 = (A + B)(A - B)，所以 ③ = ④ = %d。" % a]
    f = _fields("①：第一個平方底數中 x 的係數", "②：第二個平方底數", "③：和因式中的常數", "④：差因式中的常數")
    return _res(kind, seed, stem, "multi_field", {"p1": str(m), "p2": str(a), "p3": str(a), "p4": str(a)},
                {"x2_coeff": m * m, "const": a * a, "m": m, "a": a}, steps, fields=f)


def g_31_b08a(rng, kind, seed):
    while True:
        a = _nz(rng, -7, 7)
        k = _nz(rng, -7, 7)
        if a + k != 0:
            break
    s = _lin(1, a)
    expr = _plus("(%s)^2" % s, _cs(k) + "(%s)" % s)
    poly = _padd(_pmul([a, 1], [a, 1]), [k * a, k])
    c, facs = _comb(1, [(1, a), (1, a + k)])
    stem = "將 %s 在整數範圍內完全因式分解。" % expr
    steps = ["兩項都有公因式 (%s)，提出得 (%s)[(%s) %s %d]。" % (s, s, s, "+" if k > 0 else "-", abs(k)),
             "化簡中括號：%s。" % _lin(1, a + k)]
    return _fact_res(kind, seed, stem, poly, c, facs, "x", {"a": a, "k": k}, steps)


def g_31_b08b(rng, kind, seed):
    p = _nz(rng, -6, 6)
    m1, n1 = rng.randint(1, 3), rng.randint(1, 3)
    m0, n0 = _nz(rng, -7, 7), _nz(rng, -7, 7)
    C = [-p, 1]
    poly = _padd(_pmul([m0, m1], C), _pmul([n0, n1], C))
    c, facs = _comb(1, [(1, -p), (m1 + n1, m0 + n0)])
    stem = "將 (%s)(%s) - (%s)(%d - x) 在整數範圍內完全因式分解。" % (_lin(m1, m0), _lin(1, -p), _lin(n1, n0), p)
    steps = ["注意 %d - x = -(%s)，所以 -(%s)(%d - x) = +(%s)(%s)。" % (p, _lin(1, -p), _lin(n1, n0), p, _lin(n1, n0), _lin(1, -p)),
             "提出公因式 (%s)：(%s)[(%s) + (%s)]。" % (_lin(1, -p), _lin(1, -p), _lin(m1, m0), _lin(n1, n0)),
             "中括號化簡為 %s，若有公因數要提出。" % _lin(m1 + n1, m0 + n0)]
    return _fact_res(kind, seed, stem, poly, c, facs, "x", {"p": p, "first": [m1, m0], "second": [n1, n0]}, steps)


def g_31_b08c(rng, kind, seed):
    m = rng.randint(2, 6)
    p = _nz(rng, -6, 6)
    poly = _padd([m * x for x in _pmul([0, 1], [-p, 1])], _pmul([-p, 1], [-p, 1]))
    c, facs = _comb(1, [(1, -p), (m + 1, -p)])
    stem = "將 %dx(%s) + (%d - x)^2 在整數範圍內完全因式分解。" % (m, _lin(1, -p), p)
    steps = ["因為 (%d - x)^2 = (%s)^2，兩項有公因式 (%s)。" % (p, _lin(1, -p), _lin(1, -p)),
             "提出：(%s)[%dx + (%s)]。" % (_lin(1, -p), m, _lin(1, -p)),
             "中括號化簡為 %s，若有公因數要提出。" % _lin(m + 1, -p)]
    return _fact_res(kind, seed, stem, poly, c, facs, "x", {"m": m, "p": p}, steps)


def g_31_b08d(rng, kind, seed):
    a = rng.randint(2, 4)
    b = _nz(rng, -7, 7)
    c0 = rng.randint(1, 9)
    poly = _padd(_pmul([b, a], [b, a]), [-c0 * c0])
    c, facs = _comb(1, [(a, b - c0), (a, b + c0)])
    stem = "將 (%s)^2 - %d 在整數範圍內完全因式分解。" % (_lin(a, b), c0 * c0)
    steps = ["%d = %d^2，用平方差公式：A^2 - B^2 = (A + B)(A - B)。" % (c0 * c0, c0),
             "得 (%s + %d)(%s - %d) = (%s)(%s)。" % (_lin(a, b), c0, _lin(a, b), c0, _lin(a, b + c0), _lin(a, b - c0)),
             "再把每個一次式的公因數提出。"]
    return _fact_res(kind, seed, stem, poly, c, facs, "x", {"a": a, "b": b, "c": c0}, steps)


def g_31_b08e(rng, kind, seed):
    k = rng.randint(2, 6)
    a = _nz(rng, -7, 7)
    poly = [k * a * a, 2 * k * a, k]
    c, facs = _comb(k, [(1, a), (1, a)])
    stem = "將 %s 在整數範圍內完全因式分解。" % _poly_str(poly, "y")
    steps = ["先提出各項的公因數 %d：%d(%s)。" % (k, k, _poly_str([a * a, 2 * a, 1], "y")),
             "括號內是完全平方式：y^2 %s %dy + %d = (%s)^2。" % ("+" if a > 0 else "-", 2 * abs(a), a * a, _lin(1, a, "y"))]
    return _fact_res(kind, seed, stem, poly, c, facs, "y", {"k": k, "a": a}, steps)


def g_31_b08f(rng, kind, seed):
    while True:
        p = rng.randint(2, 5)
        q = _nz(rng, -7, 7)
        if gcd(p, abs(q)) == 1:
            break
    poly = [q * q, 2 * p * q, p * p]
    c, facs = _comb(1, [(p, q), (p, q)])
    stem = "將 %s 在整數範圍內完全因式分解。" % _poly_str(poly)
    steps = ["首項 %dx^2 = (%dx)^2，末項 %d = %d^2。" % (p * p, p, q * q, abs(q)),
             "中間項 %dx 的符號為%s，且等於 2×%dx×(%d)。" % (2 * p * q, "負" if q < 0 else "正", p, q),
             "所以是完全平方式 (%s)^2。" % _lin(p, q)]
    return _fact_res(kind, seed, stem, poly, c, facs, "x", {"p": p, "q": q}, steps)


# ---------------- 31_m ----------------
def g_31_m01a(rng, kind, seed):
    while True:
        a = _nz(rng, -6, 6)
        k = _nz(rng, -6, 6)
        if a + k != 0:
            break
    s = _lin(1, a)
    expr = _plus("(%s)^2" % s, _lin(k, k * a))
    poly = _padd(_pmul([a, 1], [a, 1]), [k * a, k])
    c, facs = _comb(1, [(1, a), (1, a + k)])
    stem = "將 %s 在整數範圍內完全因式分解。" % expr
    steps = ["把 %s 改寫成 %s(%s)。" % (_lin(k, k * a), _cs(k), s),
             "提出公因式 (%s)：(%s)[(%s) %s %d]。" % (s, s, s, "+" if k > 0 else "-", abs(k)),
             "化簡中括號：%s。" % _lin(1, a + k)]
    return _fact_res(kind, seed, stem, poly, c, facs, "x", {"a": a, "k": k}, steps)


def g_31_m01b(rng, kind, seed):
    base = rng.choice([100, 200, 500, 1000])
    a = _nz(rng, -6, 6)
    k = rng.randint(2, 9)
    x0 = base - a
    expr = _plus("(x %s %d)^2" % ("+" if a > 0 else "-", abs(a)), _lin(k, k * a))
    val = base * (base + k)
    chk = (x0 + a) ** 2 + k * x0 + k * a
    assert chk == val
    stem = "已知 x = %d，求 %s 的值。" % (x0, expr)
    steps = ["把 %s 改寫成 %s(%s)，提出公因式 (%s)。" % (_lin(k, k * a), _cs(k), _lin(1, a), _lin(1, a)),
             "原式 = (%s)(%s)。" % (_lin(1, a), _lin(1, a + k)),
             "代入 x = %d：%d × %d = %d。" % (x0, base, base + k, val)]
    g = {"x": x0, "expression": expr, "a": a, "k": k}
    return _res(kind, seed, stem, "number", str(Fraction(val)), g, steps)


def g_31_m02(rng, kind, seed):
    k = rng.choice([2, 3, 4, 5])
    m = rng.choice([1, 2, 3])
    b = _nz(rng, -6, 6)
    A, B, a = k * m * m, 2 * k * m * b, k * b * b
    inner = ("x" if m == 1 else "%dx" % m) + " + b"
    stem = "已知 %s + a = %d(%s)^2 對所有 x 都成立，其中 a 為常數，b 為整數，求 a、b 的值。" % (_poly_str([0, B, A]), k, inner)
    steps = ["展開右式：%d(%s)^2 = %dx^2 + %dbx + %db^2。" % (k, inner, A, 2 * k * m, k),
             "比較 x 項係數：%db = %d，所以 b = %d。" % (2 * k * m, B, b),
             "比較常數項：a = %db^2 = %d。" % (k, a)]
    g = {"x2_coeff": A, "x_coeff": B, "factor_k": k, "leading_m": m}
    return _res(kind, seed, stem, "multi_field", {"a": str(a), "b": str(b)}, g, steps,
                fields=[{"key": "a", "label": "a", "mode": "number"}, {"key": "b", "label": "b", "mode": "number"}])


# ---------------- ch3 ----------------
def g_ch3_c01(rng, kind, seed):
    want = _want(rng, seed)
    while True:
        c1 = rng.choice([1, 1, 2, 3])
        c0 = _nz(rng, -6, 6)
        P = (rng.randint(1, 3), _nz(rng, -6, 6))
        Q = (rng.randint(1, 3), _nz(rng, -6, 6))
        if gcd(c1, abs(c0)) == 1 and P != Q:
            break
    A = _pmul([c0, c1], [P[1], P[0]])
    B = _pmul([c0, c1], [Q[1], Q[0]])
    if want:
        claim = "C 是 A、B 的公因式"
    else:
        claim = rng.choice(["C 是 A、B 的倍式", "A 是 C 與 B 的公因式"])
    stem = "設 A = %s，B = %s，C = %s，且 A、B 都是 C 的倍式。判斷下列敘述是否正確：%s。" % (
        _poly_str(A), _poly_str(B), _lin(c1, c0), claim)
    steps = ["A = (%s)(%s)，B = (%s)(%s)，所以 A、B 都是 C 的倍式。" % (_lin(c1, c0), _lin(*P), _lin(c1, c0), _lin(*Q)),
             "C 同時是 A 與 B 的因式，所以 C 是 A、B 的公因式。",
             "C 次數為 1，A、B 次數為 2，所以 C 不可能是 A、B 的倍式，A 也不可能是 C 的因式。"]
    g = {"A": A, "B": B, "C": [c0, c1], "claim": claim}
    return _yn(kind, seed, stem, want, g, steps)


def g_ch3_c02(rng, kind, seed):
    want = _want(rng, seed)
    rz = rng.random() < 0.5
    positive = (rz == want)
    r = _nz(rng, -5, 5)
    Q = [rng.randint(-5, 5), rng.randint(-5, 5), rng.randint(1, 2)]
    R = 0 if rz else _nz(rng, -9, 9)
    f = _padd(_pmul([-r, 1], Q), [R])
    assert _pev(f, r) == R
    lin = _lin(1, -r)
    claim = "%s %s f(x) 的因式" % (lin, "是" if positive else "不是")
    stem = "已知 f(x) = %s，且 f(x) 除以 %s 的餘式為 %d。判斷下列敘述是否正確：%s。" % (_poly_str(f), lin, R, claim)
    steps = ["多項式 f(x) 可被 %s 整除，若且唯若除以 %s 的餘式為 0。" % (lin, lin),
             "這裡餘式為 %d，%s 0。" % (R, "等於" if rz else "不等於"),
             "所以 %s 整除 f(x)，%s。" % ("確實" if rz else "不", "敘述" + ("正確" if want else "錯誤"))]
    g = {"f_coeffs_low_to_high": f, "divisor_root": r, "remainder": R, "claim_positive": positive}
    return _yn(kind, seed, stem, want, g, steps)


def g_ch3_c03(rng, kind, seed):
    want = _want(rng, seed)
    p1, p2 = rng.choice([1, 1, 2]), rng.choice([1, 2, 3])
    q1, q2 = _nz(rng, -7, 7), _nz(rng, -7, 7)
    E = _pmul([q1, p1], [q2, p2])
    F = "(%s)(%s)" % (_lin(p1, q1), _lin(p2, q2))
    lhs, rhs = (_poly_str(E), F) if want else (F, _poly_str(E))
    stem = "判斷下列敘述是否正確：把 %s 寫成 %s，這個過程是因式分解。" % (lhs, rhs)
    steps = ["因式分解是把多項式寫成幾個多項式的乘積。", "展開則是把乘積化成多項式的和與差。",
             "這個過程是由%s變成%s，所以是%s。" % ("和差形式", "乘積", "因式分解") if want else
             "這個過程是由乘積變成和差形式，所以是展開，不是因式分解。"]
    g = {"expanded_coeffs": E, "factors": [[p1, q1], [p2, q2]], "direction": "expanded_to_product" if want else "product_to_expanded"}
    return _yn(kind, seed, stem, want, g, steps)


def g_ch3_c04(rng, kind, seed):
    want = _want(rng, seed)
    while True:
        a = _nz(rng, -8, 8)
        b = _nz(rng, -8, 8)
        if a != b and a + b != 0 and a * b != a + b:
            break
    eq = "%s = (%s)(%s)" % (_poly_str([a * b, a + b, 1]), _lin(1, a), _lin(1, b))
    if want:
        claims = ["常數項 %d 是 %d 與 %d 的乘積" % (a * b, a, b), "x 的係數 %d 是 %d 與 %d 的和" % (a + b, a, b)]
    else:
        claims = ["常數項 %d 是 %d 與 %d 的和" % (a * b, a, b), "x 的係數 %d 是 %d 與 %d 的積" % (a + b, a, b)]
    claim = claims[rng.randrange(2)]
    stem = "已知 %s。判斷下列敘述是否正確：%s。" % (eq, claim)
    steps = ["展開 (x + a)(x + b) = x^2 + (a + b)x + ab。", "所以 x 的係數是 a + b = %d，常數項是 ab = %d。" % (a + b, a * b),
             "兩數的和是 %d，積是 %d，兩者不相等，可據此判斷敘述。" % (a + b, a * b)]
    g = {"a": a, "b": b, "sum": a + b, "product": a * b, "claim": claim}
    return _yn(kind, seed, stem, want, g, steps)


def g_ch3_u01(rng, kind, seed):
    while True:
        A = rng.choice([1, 1, 2, 3])
        r = _nz(rng, -6, 6)
        d = _nz(rng, -8, 8)
        B = d - A * r
        k = -r * d
        if B == 0:
            continue
        f = [k, B, A]
        ds = [d, B - A * r, B, -d]
        if len(set(ds)) != 4:
            continue
        if any(_pev(f, Fraction(-x, A)) == 0 for x in ds[1:]):
            continue
        break
    ch, ans = _mc(rng, "(%s)" % _lin(A, d), ["(%s)" % _lin(A, x) for x in ds[1:]])
    stem = "已知 k 為常數，且 %s 是 %s 的一個因式。下列哪一個是它的另一個一次因式？" % (_lin(1, -r), _poly_str([0, B, A]) + " + k")
    steps = ["令 %s = 0，得 x = %d，代入 %s，得 k = %d。" % (_lin(1, -r), r, _poly_str([0, B, A]) + " + k", k),
             "原式為 %s，除以 %s 得商式 %s。" % (_poly_str(f), _lin(1, -r), _lin(A, d)),
             "其他選項代入它們的根後，原式都不為 0，所以不是因式。"]
    g = {"quadratic_coeffs_low_to_high_with_k": [0, B, A], "known_factor": {"a": 1, "b": -r}, "k": k,
         "other_factor": {"a": A, "b": d}, "option_constants": ds}
    return _res(kind, seed, stem, "single_choice", ans, g, steps, choices=ch)


def g_ch3_u03(rng, kind, seed):
    while True:
        a = _nz(rng, -7, 7)
        b = _nz(rng, -7, 7)
        if a != b and a + b != 0:
            break
    s = a + b
    P = "(%s)(%s)" % (_lin(1, a), _lin(1, b))
    E = _poly_str([a * b, s, 1])
    S1 = _plus("x(%s)" % _lin(1, s), str(a * b))
    S2 = _plus("(%s)^2" % _lin(1, a), _cs(b - a) + "(%s)" % _lin(1, a))
    assert _pmul([a, 1], [b, 1]) == [a * b, s, 1]
    ch, ans = _mc(rng, P, [E, S1, S2])
    stem = "下列四個式子的值都相同。哪一個已經寫成因式分解的形式（整個式子是乘積）？"
    steps = ["因式分解的結果必須整個式子是幾個多項式的乘積。",
             "%s 是加減形式，%s 是乘積加常數，%s 是兩項相加，都不是整個式子相乘。" % (E, S1, S2),
             "只有 %s 是乘積。" % P]
    g = {"a": a, "b": b, "options": [P, E, S1, S2], "equal_polynomial_coeffs": [a * b, s, 1]}
    return _res(kind, seed, stem, "single_choice", ans, g, steps, choices=ch)


def g_ch3_k01(rng, kind, seed):
    r = _nz(rng, -5, 5)
    p1, p2 = rng.randint(1, 3), rng.randint(1, 3)
    s, t = _nz(rng, -6, 6), _nz(rng, -6, 6)
    f = _pmul([-r, 1], [s, p1])
    g = _pmul([-r, 1], [t, p2])
    a, b = f[1], g[0]
    assert p1 * r * r + a * r + f[0] == 0 and p2 * r * r + g[1] * r + b == 0
    fs = _plus("%sx^2 + ax" % _cs(p1), str(f[0]))
    gs = _plus(_poly_str([0, g[1], p2]), "b")
    stem = "已知二次式 f(x) = %s 與 g(x) = %s 有公因式 %s，求 a、b 的值。" % (fs, gs, _lin(1, -r))
    steps = ["公因式 %s 也是 f(x)、g(x) 的因式，所以 f(%d) = 0，g(%d) = 0。" % (_lin(1, -r), r, r),
             "f(%d) = %d + %da + %d = 0，得 a = %d。" % (r, p1 * r * r, r, f[0], a),
             "g(%d) = %d + %d + b = 0，得 b = %d。" % (r, p2 * r * r, g[1] * r, b)]
    gv = {"common_root": r, "f": {"x2": p1, "x": "a", "const": f[0]}, "g": {"x2": p2, "x": g[1], "const": "b"}}
    return _res(kind, seed, stem, "multi_field", {"a": str(a), "b": str(b)}, gv, steps,
                fields=[{"key": "a", "label": "a（f(x) 的 x 係數）", "mode": "number"},
                        {"key": "b", "label": "b（g(x) 的常數項）", "mode": "number"}])


def g_ch3_k02a(rng, kind, seed):
    while True:
        a = _nz(rng, -7, 7)
        k = _nz(rng, -9, 9)
        if a + k != 0:
            break
    s = _lin(1, a)
    expr = "%s(%s) + (%s)^2" % (_cs(k), s, s)
    poly = _padd(_pmul([a, 1], [a, 1]), [k * a, k])
    c, facs = _comb(1, [(1, a), (1, a + k)])
    stem = "將 %s 在整數範圍內完全因式分解。" % expr
    steps = ["兩項都有公因式 (%s)，提出：(%s)[%s + (%s)]。" % (s, s, str(k), s),
             "化簡中括號：%s。" % _lin(1, a + k)]
    return _fact_res(kind, seed, stem, poly, c, facs, "x", {"a": a, "k": k}, steps)


def g_ch3_k02d(rng, kind, seed):
    while True:
        p = rng.randint(1, 3)
        q = _nz(rng, -8, 8)
        if gcd(p, abs(q)) == 1:
            break
    poly = [-q * q, -2 * p * q, -p * p]
    c, facs = _comb(-1, [(p, q), (p, q)])
    stem = "將 %s 在整數範圍內完全因式分解。" % _poly_str(poly)
    steps = ["先提出 -1：-(%s)。" % _poly_str([q * q, 2 * p * q, p * p]),
             "括號內是完全平方式 (%s)^2。" % _lin(p, q)]
    return _fact_res(kind, seed, stem, poly, c, facs, "x", {"p": p, "q": q}, steps)


def g_ch3_k02f(rng, kind, seed):
    k = rng.choice([2, 3, 5])
    a = rng.choice([1, 2, 3])
    b = _nz(rng, -6, 6)
    c0 = rng.randint(1, 6)
    poly = _padd([k * x for x in _pmul([b, a], [b, a])], [-k * c0 * c0])
    c, facs = _comb(k, [(a, b - c0), (a, b + c0)])
    stem = "將 %d(%s)^2 - %d 在整數範圍內完全因式分解。" % (k, _lin(a, b), k * c0 * c0)
    steps = ["先提出 %d：%d[(%s)^2 - %d]，因為 %d = %d × %d^2。" % (k, k, _lin(a, b), c0 * c0, k * c0 * c0, k, c0),
             "用平方差公式：(%s + %d)(%s - %d) = (%s)(%s)。" % (_lin(a, b), c0, _lin(a, b), c0, _lin(a, b + c0), _lin(a, b - c0)),
             "再把一次式中的公因數提出，與 %d 合併。" % k]
    return _fact_res(kind, seed, stem, poly, c, facs, "x", {"k": k, "a": a, "b": b, "c": c0}, steps)


_G = {
    "31_b01": g_31_b01, "31_b02a": g_31_b02a, "31_b02b": g_31_b02b, "31_b03": g_31_b03,
    "31_b04": g_31_b04, "31_b05": g_31_b05, "31_b06a": g_31_b06a, "31_b06b": g_31_b06b,
    "31_b07a": g_31_b07a, "31_b07b": g_31_b07b, "31_b07c": g_31_b07c,
    "31_b08a": g_31_b08a, "31_b08b": g_31_b08b, "31_b08c": g_31_b08c, "31_b08d": g_31_b08d,
    "31_b08e": g_31_b08e, "31_b08f": g_31_b08f,
    "31_m01a": g_31_m01a, "31_m01b": g_31_m01b, "31_m02": g_31_m02,
    "ch3_c01": g_ch3_c01, "ch3_c02": g_ch3_c02, "ch3_c03": g_ch3_c03, "ch3_c04": g_ch3_c04,
    "ch3_u01": g_ch3_u01, "ch3_u03": g_ch3_u03, "ch3_k01": g_ch3_k01,
    "ch3_k02a": g_ch3_k02a, "ch3_k02d": g_ch3_k02d, "ch3_k02f": g_ch3_k02f,
}


def generate(kind, seed):
    if kind not in _G:
        raise ValueError("unknown kind: %s" % kind)
    rng = Random(kind + str(seed))
    return _G[kind](rng, kind, seed)