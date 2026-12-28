import random
from fractions import Fraction as F
from math import gcd


def fs(q):
    q = F(q)
    return str(q.numerator) if q.denominator == 1 else f"{q.numerator}/{q.denominator}"


def fl(q):
    q = F(q)
    if q.denominator == 1:
        return str(q.numerator)
    s = '-' if q < 0 else ''
    return f"{s}\\frac{{{abs(q.numerator)}}}{{{q.denominator}}}"


def M(s):
    return "\\(" + s + "\\)"


def poly(terms, var='x'):
    out = ''
    for c, p in terms:
        c = F(c)
        if c == 0:
            continue
        a = abs(c)
        if p == 0:
            body = fl(a)
        else:
            body = ('' if a == 1 else fl(a)) + var + ('' if p == 1 else '^' + str(p))
        if not out:
            out = ('-' if c < 0 else '') + body
        else:
            out += (' - ' if c < 0 else ' + ') + body
    return out or '0'


def lin(a, b, v='x'):
    return poly([(a, 1), (b, 0)], v)


def cf(k):
    return '' if k == 1 else ('-' if k == -1 else str(k))


def addp(base, s):
    if s == '0':
        return base
    return base + (' - ' + s[1:] if s.startswith('-') else ' + ' + s)


def pad(p):
    p = [F(x) for x in p]
    return [F(0)] * (3 - len(p)) + p


def pmul(a, b):
    r = [F(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            r[i + j] += F(x) * F(y)
    return r


def psub(a, b):
    return [x - y for x, y in zip(pad(a), pad(b))]


def ev(n, t):
    return n[0] * t * t + n[1] * t + n[2]


def nets(n):
    return [fs(x) for x in n]


def netstr(n):
    return poly([(n[0], 2), (n[1], 1), (n[2], 0)]) + " = 0"


def nz(rng, lo, hi):
    while True:
        v = rng.randint(lo, hi)
        if v:
            return v


def sroots(*r):
    return ",".join(fs(x) for x in sorted(set(F(x) for x in r)))


def place(rng, items):
    items = items[:]
    rng.shuffle(items)
    ch, ans, ex = [], None, []
    for i, (t, ok, e) in enumerate(items):
        L = 'ABCDEF'[i]
        ch.append({"label": L, "text": t})
        ex.append({"label": L, "text": t, **e})
        if ok:
            ans = L
    return ch, ans, ex


YN = [{"label": "A", "text": "正確"}, {"label": "B", "text": "不正確"}]


# ---------------------------------------------------------------- 41_b01
def g_41_b01(rng):
    v = rng.choice(['x', 'y'])
    L = lambda a, b: lin(a, b, v)
    P = lambda t: poly(t, v)
    m = rng.choice([1, 2, 3, -1, -2])
    a = nz(rng, -5, 5)
    b = nz(rng, -5, 5)
    n = rng.randint(-6, 6)
    c = rng.randint(-9, 9)
    k = 0 if rng.random() < .5 else rng.choice([x for x in range(-3, 4) if x not in (0, m)])
    net = psub(pmul([m, a], [1, b]), [k, n, c])
    good = (f"({L(m, a)})({L(1, b)}) = {P([(k, 2), (n, 1), (c, 0)])}", net)

    def d_c1():
        a = nz(rng, -5, 5)
        kk = rng.choice([x for x in range(-9, 10) if x != 2 * a])
        c = rng.randint(-9, 9)
        return f"({L(1, a)})^2 = {P([(1, 2), (kk, 1), (c, 0)])}", psub(pmul([1, a], [1, a]), [1, kk, c])

    def d_c2():
        b = nz(rng, -5, 5)
        c = nz(rng, -5, 5)
        d = rng.choice([x for x in range(-8, 9) if x not in (0, b + c)])
        return f"({L(1, b)})({L(1, c)}) = {v}({L(1, d)})", psub(pmul([1, b], [1, c]), [1, d, 0])

    def d_c3():
        kk = rng.choice([1, 2, 3, -2])
        n = nz(rng, -7, 7)
        c = nz(rng, -9, 9)
        return f"{P([(kk, 2), (n, 1)])} = {P([(kk, 2), (c, 0)])}", psub([kk, n, 0], [kk, 0, c])

    def d_lin():
        u = rng.choice([2, 3, -2])
        w = rng.choice([x for x in range(-4, 5) if x != u])
        b = nz(rng, -5, 5)
        z = rng.randint(-9, 9)
        return f"{u}({L(1, b)}) = {P([(w, 1), (z, 0)])}", psub([0, u, u * b], [0, w, z])

    def d_noeq():
        return P([(rng.choice([1, 2, 3, -1]), 2), (nz(rng, -6, 6), 1), (rng.randint(-9, 9), 0)]), None

    ds = [rng.choice([d_c1, d_c2, d_c3, d_lin]) for _ in range(0)]
    pool = [d_c1, d_c2, d_c3, d_lin, d_noeq]
    chosen = rng.sample(pool, 3)
    items = [(M(good[0]), True, {"net": nets(net), "why": f"展開整理後 {M(netstr(net))}，二次項係數 {fs(net[0])} ≠ 0，是一元二次方程式。"})]
    for f in chosen:
        t, nt = f()
        if nt is None:
            items.append((M(t), False, {"net": None, "why": "沒有等號，只是多項式，不是方程式。"}))
        else:
            assert nt[0] == 0 and nt[1] != 0
            items.append((M(t), False, {"net": nets(nt), "why": f"整理後 {M(netstr(nt))}，二次項消去，是一元一次方程式。"}))
    ch, ans, ex = place(rng, items)
    stem = f"下列哪一個是關於 {M(v)} 的一元二次方程式？（請先展開並整理再判斷）"
    steps = [f"({e['label']}) {e['text']}：{e['why']}" for e in ex]
    return stem, "single_choice", ans, {"variable": v, "options": ex}, steps, None, ch


# ---------------------------------------------------------------- equation builder
def make_eq(rng, typ, tgt):
    if typ == 'std':
        while True:
            a = rng.choice([1, 2, 3, -1, -2, F(1, 2), F(3, 2), F(1, 3), F(-1, 2)])
            b = rng.choice([F(k, 2) for k in range(-9, 10)] + list(range(-6, 7)))
            c = -(a * tgt * tgt + b * tgt)
            if (c != 0 or tgt == 0) and b != 0:
                break
        return poly([(a, 2), (b, 1), (c, 0)]) + " = 0", [F(a), F(b), F(c)]
    if typ == 'prod':
        p = rng.choice([1, 2, 3])
        q = -p * tgt
        r = rng.choice([1, 2, 3, -1, -2])
        s = nz(rng, -6, 6)
        f1, f2 = f"({lin(p, q)})", f"({lin(r, s)})"
        if rng.random() < .5:
            f1, f2 = f2, f1
        return f1 + f2 + " = 0", pmul([p, q], [r, s])
    if typ == 'const':
        p = nz(rng, -6, 6)
        q = nz(rng, -6, 6)
        k = (tgt + p) * (tgt + q)
        return f"({lin(1, p)})({lin(1, q)}) = {k}", [F(1), F(p + q), F(p * q - k)]
    if typ == 'sq':
        p = nz(rng, -6, 6)
        k = (tgt + p) ** 2
        return f"({lin(1, p)})^2 = {k}", [F(1), F(2 * p), F(p * p - k)]
    if typ == 'lin':
        p = nz(rng, -3, 3)
        r = rng.choice([x for x in range(-3, 4) if x != p])
        q = rng.randint(-6, 6)
        s = q + (p - r) * tgt
        return f"{lin(p, q)} = {lin(r, s)}", [F(0), F(p - r), F(q - s)]
    raise ValueError(typ)


def g_41_b02(rng):
    t = nz(rng, -5, 5)
    types = ['std', 'prod', 'const']
    text, net = make_eq(rng, rng.choice(types), t)
    assert ev(net, t) == 0 and net[0] != 0
    seen = {text}
    items = [(M(text), True, {"net": nets(net), "value": "0"})]
    while len(items) < 4:
        tgt = rng.choice([-t, t + 1, t - 1, t + 2, 1 - t, nz(rng, -6, 6)])
        text, net = make_eq(rng, rng.choice(types), tgt)
        if text in seen or ev(net, t) == 0:
            continue
        seen.add(text)
        items.append((M(text), False, {"net": nets(net), "value": fs(ev(net, t))}))
    ch, ans, ex = place(rng, items)
    stem = f"已知 {M(f'x={t}')} 是某個方程式的解，下列哪一個方程式符合？"
    steps = [f"({e['label']}) 代入 x={t}，左邊減右邊 = {e['value']}，" + ("等於 0，成立。" if e['value'] == "0" else "不等於 0，不成立。") for e in ex]
    return stem, "single_choice", ans, {"candidate": t, "options": ex}, steps, None, ch


def g_41_b03(rng):
    while True:
        p = rng.randint(1, 5)
        r = rng.randint(1, 5)
        q = nz(rng, -9, 9)
        s = nz(rng, -9, 9)
        x1, x2 = F(-q, p), F(-s, r)
        if x1 != x2:
            break
    a, b = max(x1, x2), min(x1, x2)
    ans = a + 2 * b
    stem = f"方程式 {M(f'({lin(p, q)})({lin(r, s)}) = 0')} 的兩相異解為 {M('a')}、{M('b')}，且 {M('a>b')}。求 {M('a+2b')} 的值。"
    steps = [f"令兩個因式分別為 0，得 x = {fs(x1)} 或 x = {fs(x2)}。",
             f"所以 a = {fs(a)}，b = {fs(b)}。",
             f"a + 2b = {fs(a)} + 2×({fs(b)}) = {fs(ans)}。"]
    return stem, "number", fs(ans), {"factors": [[p, q], [r, s]], "roots": [fs(a), fs(b)]}, steps, None, None


def g_41_b04(rng):
    while True:
        a = nz(rng, -6, 6)
        p = nz(rng, -4, 5)
        k = rng.choice([2, 3, 4, -2, -3, 5])
        if p == k:
            continue
        q = rng.randint(-8, 8)
        r2 = F(k * a - q, p - k)
        if r2 != -a:
            break
    eq = f"({lin(1, a)})({lin(p, q)}) = {cf(k)}({lin(1, a)})^2"
    s1 = f"{lin(p, q)} = {cf(k)}({lin(1, a)})"
    s2 = f"{lin(p, q)} = {poly([(k, 1), (k * a, 0)])}"
    s3 = f"x = {fl(r2)}"
    stem = (f"某生解方程式 {M(eq)} 的過程如下（若第1步合理，其後各步的運算皆正確）：\n"
            f"步驟1：兩邊同除以 {M(lin(1, a))}，得 {M(s1)}\n"
            f"步驟2：去括號，得 {M(s2)}\n"
            f"步驟3：移項化簡，得 {M(s3)}\n"
            f"請問他最先出錯的是哪一步？")
    items = [("第 1 步", True, {}), ("第 2 步", False, {}), ("第 3 步", False, {}), ("三步都沒有錯", False, {})]
    ch, ans, ex = place(rng, items)
    steps = [f"第1步同除 x{'+' if a > 0 else '-'}{abs(a)} 時，x = {-a} 會使該因式為 0，不能除，會遺失 x = {-a} 這個解。",
             f"正確做法：移項提公因式 {M(f'({lin(1, a)})({lin(p - k, q - k * a)}) = 0')}。",
             f"所以 x = {-a} 或 x = {fs(r2)}；某生只得到 x = {fs(r2)}，漏掉 x = {-a}。",
             "第2、3步的代數運算本身正確，錯誤出現在第1步。"]
    return stem, "single_choice", ans, {"equation": eq, "lost_root": str(-a), "other_root": fs(r2)}, steps, None, ch


def g_41_b05a(rng):
    while True:
        m = rng.randint(1, 3)
        n = nz(rng, -6, 6)
        p = nz(rng, -3, 3)
        r = nz(rng, -3, 3)
        q = nz(rng, -7, 7)
        s = nz(rng, -7, 7)
        sg = rng.choice([1, -1])
        if p + sg * r == 0:
            continue
        x1 = F(-n, m)
        x2 = F(-(q + sg * s), p + sg * r)
        if x1 != x2:
            break
    cfs = lin(m, n)
    eq = f"({cfs})({lin(p, q)}) {'+' if sg > 0 else '-'} ({cfs})({lin(r, s)}) = 0"
    stem = f"解方程式 {M(eq)}。（若有兩個解，請都寫出）"
    steps = [f"提出公因式 {M(cfs)}：{M(f'({cfs})[({lin(p, q)}) {chr(43) if sg > 0 else chr(45)} ({lin(r, s)})] = 0')}",
             f"化簡：{M(f'({cfs})({lin(p + sg * r, q + sg * s)}) = 0')}",
             f"所以 x = {fs(x1)} 或 x = {fs(x2)}。",
             f"注意：不可兩邊同除以 {cfs}，否則會漏掉公因式的根 x = {fs(x1)}。"]
    return stem, "quadratic_roots", sroots(x1, x2), {"common": [m, n], "f1": [p, q], "f2": [r, s], "sign": sg}, steps, None, None


def g_41_b05b(rng):
    while True:
        a = nz(rng, -6, 6)
        p = nz(rng, -4, 5)
        k = rng.choice([2, 3, 4, -2, -3, 5])
        if p == k:
            continue
        r2 = rng.randint(-7, 7)
        if r2 == -a:
            continue
        q = k * a - (p - k) * r2
        break
    eq = f"({lin(1, a)})({lin(p, q)}) = {cf(k)}({lin(1, a)})^2"
    stem = f"解方程式 {M(eq)}。"
    steps = [f"移項：{M(f'({lin(1, a)})({lin(p, q)}) - {k}({lin(1, a)})^2 = 0') if k > 0 else M(f'({lin(1, a)})({lin(p, q)}) + {-k}({lin(1, a)})^2 = 0')}",
             f"提出公因式 {M(lin(1, a))}：{M(f'({lin(1, a)})({lin(p - k, q - k * a)}) = 0')}",
             f"所以 x = {-a} 或 x = {r2}。",
             f"不可先同除 {lin(1, a)}，否則漏掉 x = {-a}。"]
    return stem, "quadratic_roots", sroots(-a, r2), {"a": a, "p": p, "q": q, "k": k}, steps, None, None


def g_41_b05c(rng):
    while True:
        p = rng.randint(1, 4)
        r = rng.randint(2, 5)
        q = nz(rng, -7, 7)
        s = nz(rng, -7, 7)
        if gcd(p, abs(q)) != 1 or gcd(r, abs(s)) != 1 or F(-q, p) == F(-s, r):
            continue
        A, B, C = p * r, p * s + q * r, q * s
        if gcd(gcd(A, abs(B)), abs(C)) != 1:
            continue
        break
    stem = f"解方程式 {M(poly([(A, 2), (B, 1), (C, 0)]) + ' = 0')}。"
    steps = [f"用十字交乘因式分解：{M(f'({lin(p, q)})({lin(r, s)}) = 0')}",
             f"所以 x = {fs(F(-q, p))} 或 x = {fs(F(-s, r))}。"]
    return stem, "quadratic_roots", sroots(F(-q, p), F(-s, r)), {"coefficients": [A, B, C]}, steps, None, None


def g_41_b05d(rng):
    while True:
        p = rng.randint(2, 6)
        q = rng.randint(1, 9)
        if gcd(p, q) == 1:
            break
    form = rng.randint(0, 2)
    if form == 0:
        eq = f"{p * p}x^2 - {q * q} = 0"
    elif form == 1:
        eq = f"({p}x)^2 - {q * q} = 0"
    else:
        eq = f"{p * p}x^2 = {q * q}"
    stem = f"解方程式 {M(eq)}。"
    steps = [f"化為 {M(f'({p}x)^2 - {q}^2 = 0')}。",
             f"平方差：{M(f'({p}x+{q})({p}x-{q}) = 0')}",
             f"所以 x = {fs(F(-q, p))} 或 x = {fs(F(q, p))}。"]
    return stem, "quadratic_roots", sroots(F(-q, p), F(q, p)), {"p": p, "q": q, "form": form}, steps, None, None


def g_41_b05e(rng):
    while True:
        p = rng.randint(1, 4)
        q = nz(rng, -7, 7)
        if gcd(p, abs(q)) == 1:
            break
    A, B, C = p * p, 2 * p * q, q * q
    form = rng.randint(0, 2)
    if form == 0:
        eq = f"{poly([(A, 2), (B, 1)])} = {poly([(-C, 0)])}"
    elif form == 1:
        eq = f"{poly([(A, 2), (C, 0)])} = {poly([(-B, 1)])}"
    else:
        eq = f"{poly([(A, 2)])} = {poly([(-B, 1), (-C, 0)])}"
    root = F(-q, p)
    stem = f"解方程式 {M(eq)}。（若兩解相同，寫一個即可）"
    steps = [f"移項整理：{M(poly([(A, 2), (B, 1), (C, 0)]) + ' = 0')}",
             f"配成完全平方：{M(f'({lin(p, q)})^2 = 0')}",
             f"所以 x = {fs(root)}（重根）。"]
    return stem, "quadratic_roots", fs(root), {"standard": [A, B, C]}, steps, None, None


def g_41_b05f(rng):
    while True:
        a = nz(rng, -6, 6)
        b = nz(rng, -6, 6)
        r1 = rng.randint(-8, 8)
        r2 = -(a + b) - r1
        c = a * b - r1 * r2
        if r1 != r2 and c != 0:
            break
    stem = f"解方程式 {M(f'({lin(1, a)})({lin(1, b)}) = {c}')}。"
    steps = [f"展開：{M(poly([(1, 2), (a + b, 1), (a * b, 0)]) + f' = {c}')}",
             f"移項：{M(poly([(1, 2), (a + b, 1), (a * b - c, 0)]) + ' = 0')}",
             f"因式分解：{M(f'({lin(1, -r1)})({lin(1, -r2)}) = 0')}",
             f"所以 x = {r1} 或 x = {r2}。"]
    return stem, "quadratic_roots", sroots(r1, r2), {"a": a, "b": b, "c": c}, steps, None, None


def g_41_b06(rng):
    while True:
        k = rng.choice([1, 2, 3, 4, -1, -2, -3])
        r1 = F(rng.randint(-8, 8), rng.choice([1, 1, 2, 3]))
        r2 = F(rng.randint(-8, 8), rng.choice([1, 1, 2, 3]))
        a = -k * (r1 + r2)
        b = k * r1 * r2
        if r1 != r2 and a.denominator == 1 and b.denominator == 1 and a != 0 and b != 0:
            break
    eq = poly([(k, 2)]) + " + ax + b = 0"
    stem = f"已知方程式 {M(eq)} 的兩個相異解為 {M('x=' + fl(r1))} 與 {M('x=' + fl(r2))}，求常數 {M('a')}、{M('b')}。"
    steps = [f"由兩根得 {M(f'{cf(k)}(x - ({fl(r1)}))(x - ({fl(r2)})) = 0')}。",
             f"展開：x^2 項係數 {k}，x 項係數 {-k}×({fs(r1)} + {fs(r2)}) = {fs(a)}，常數項 {k}×({fs(r1)})×({fs(r2)}) = {fs(b)}。",
             f"所以 a = {fs(a)}，b = {fs(b)}。"]
    fields = [{"key": "a", "label": "a", "mode": "number"}, {"key": "b", "label": "b", "mode": "number"}]
    return stem, "multi_field", {"a": fs(a), "b": fs(b)}, {"k": k, "roots": [fs(r1), fs(r2)]}, steps, fields, None


def g_41_m01(rng):
    while True:
        p = rng.randint(2, 5)
        r = rng.randint(2, 5)
        q = nz(rng, -9, 9)
        s = nz(rng, -9, 9)
        if p == r:
            continue
        x1 = F(s - q, p - r)
        x2 = F(-(q + s), p + r)
        if x1 != x2:
            break
    eq = f"({lin(p, q)})^2 = ({lin(r, s)})^2"
    stem = f"解方程式 {M(eq)}。"
    steps = [f"移項並用平方差：{M(f'[({lin(p, q)}) + ({lin(r, s)})][({lin(p, q)}) - ({lin(r, s)})] = 0')}",
             f"化簡：{M(f'({lin(p + r, q + s)})({lin(p - r, q - s)}) = 0')}",
             f"所以 x = {fs(x2)} 或 x = {fs(x1)}。"]
    return stem, "quadratic_roots", sroots(x1, x2), {"p": p, "q": q, "r": r, "s": s}, steps, None, None


def isprime(n):
    return n > 1 and all(n % d for d in range(2, int(n ** .5) + 1))


def g_41_m02(rng):
    while True:
        S = rng.randint(10, 24)
        pairs = []
        for p in range(2, S):
            c = S - p
            if isprime(p) and c > 1 and not isprime(c):
                pairs.append((p, c))
        ks = sorted(set(p * c for p, c in pairs))
        if 2 <= len(ks) <= 6:
            break
    stem = (f"已知關於 {M('x')} 的方程式 {M(f'x^2 - {S}x + k = 0')}（{M('k')} 為正整數）的兩根中，"
            f"一根為質數，另一根為合數。求所有可能的 {M('k')} 值。")
    steps = [f"兩根和為 {S}，兩根積為 k。設質數根為 p，則合數根為 {S}-p，且需為大於 1 的合數。",
             "逐一檢查質數 p：" + "；".join(f"p={p} 時另一根 {c}，k={p * c}" for p, c in pairs),
             f"所有可能的 k：{', '.join(map(str, ks))}。"]
    return stem, "set", ks, {"sum": S, "pairs": [list(x) for x in pairs]}, steps, None, None


# ---------------------------------------------------------------- yes/no
def g_ch4_c01(rng):
    truth = rng.random() < .5
    while True:
        L = rng.randint(1, 4)
        a = nz(rng, -5, 5)
        b = nz(rng, -5, 5)
        L2 = rng.choice([x for x in range(0, 6) if x != L]) if truth else L
        d = rng.randint(-6, 6)
        e = rng.randint(-9, 9)
        net = [F(L - L2), F(L * (a + b) - d), F(L * a * b - e)]
        if truth or net[1] != 0:
            break
    eq = f"{cf(L)}({lin(1, a)})({lin(1, b)}) = {poly([(L2, 2), (d, 1), (e, 0)])}"
    stem = f"判斷下列敘述是否正確：方程式 {M(eq)} 整理後是 {M('x')} 的一元二次方程式。"
    steps = [f"展開並移項：{M(netstr(net))}。"]
    steps.append("二次項係數不為 0，所以敘述正確。" if truth else "二次項係數為 0，二次項消去，剩下一次方程式，所以敘述不正確。")
    return stem, "yes_no", 'A' if truth else 'B', {"equation": eq, "net": nets(net)}, steps, None, YN


def g_ch4_c02(rng):
    var = rng.choice(['and_f', 'or_t', 'one_f', 'eq_t', 'eq_and_f', 'common_f'])
    a = nz(rng, -6, 6)
    b = rng.choice([x for x in range(-6, 7) if x not in (0, a)])
    p = rng.randint(2, 4)
    if var == 'or_t':
        claim, ok = "設實數 u、v 滿足 uv = 0，則 u = 0 或 v = 0 至少有一個成立（兩者同時為 0 也算）。", True
        st = ["若 uv = 0，且 u ≠ 0，兩邊除以 u 得 v = 0。所以至少有一個為 0。"]
    elif var == 'and_f':
        claim, ok = "設實數 u、v 滿足 uv = 0，則 u = 0 且 v = 0。", False
        st = ["反例：u = 0、v = 5 時 uv = 0，但 v ≠ 0。", "正確的結論是「u = 0 或 v = 0」。"]
    elif var == 'one_f':
        claim, ok = "設實數 u、v 滿足 uv = 0，則 u、v 恰有一個等於 0。", False
        st = ["反例：u = v = 0 時 uv = 0，但兩者都是 0，並非恰有一個。"]
    elif var == 'eq_t':
        eq = f"({lin(1, a)})({lin(1, b)}) = 0"
        claim, ok = f"若 {eq}，則 x = {-a} 或 x = {-b}。".replace(eq, M(eq)), True
        st = [f"兩因式的乘積為 0，故 {lin(1, a)} = 0 或 {lin(1, b)} = 0，得 x = {-a} 或 x = {-b}。"]
    elif var == 'eq_and_f':
        eq = f"({lin(1, a)})({lin(1, b)}) = 0"
        claim, ok = f"若 {eq}，則 x = {-a} 且 x = {-b}。".replace(eq, M(eq)), False
        st = [f"{-a} ≠ {-b}，x 不可能同時等於兩個不同的數。", f"正確結論是 x = {-a} 或 x = {-b}。"]
    else:
        eq = f"({lin(1, a)})({lin(p, p * a)}) = 0"
        claim, ok = f"對於 {eq}，每個解 x 都使兩個因式中恰有一個等於 0。".replace(eq, M(eq)), False
        st = [f"{lin(p, p * a)} = {p}({lin(1, a)})，x = {-a} 時兩個因式同時為 0，所以「恰有一個」不成立。"]
    stem = "判斷下列敘述是否正確：" + claim
    return stem, "yes_no", 'A' if ok else 'B', {"variant": var, "claim": claim}, st, None, YN


def g_ch4_c03(rng):
    truth = rng.random() < .5
    while True:
        a = nz(rng, -6, 6)
        b = nz(rng, -6, 6)
        r1 = rng.randint(-8, 8)
        r2 = -(a + b) - r1
        c = a * b - r1 * r2
        if r1 != r2 and abs(c) >= 2:
            bad = [r for r in (r1, r2) if r + a != c and r + b != c]
            if bad:
                break
    eq = f"({lin(1, a)})({lin(1, b)}) = {c}"
    if truth:
        claim = f"方程式 {M(eq)} 的每個解 x 都使 {M(lin(1, a))} ≠ 0 且 {M(lin(1, b))} ≠ 0。"
        steps = [f"乘積為 {c} ≠ 0，所以兩個因式都不可能為 0，敘述正確。"]
    else:
        claim = f"方程式 {M(eq)} 的每個解 x 都滿足 {M(lin(1, a) + '=' + str(c))} 或 {M(lin(1, b) + '=' + str(c))}。"
        r = bad[0]
        steps = [f"整理得 {M(f'({lin(1, -r1)})({lin(1, -r2)}) = 0')}，x = {r1} 或 x = {r2}。",
                 f"取 x = {r}：{r + a}×{r + b} = {c}，但 {r + a} ≠ {c} 且 {r + b} ≠ {c}，反例成立，敘述不正確。",
                 "乘積等於非零常數時，不能推出某一個因式等於該常數（零乘積性質只適用於乘積為 0）。"]
    return "判斷下列敘述是否正確：" + claim, "yes_no", 'A' if truth else 'B', {"equation": eq, "roots": [r1, r2], "c": c}, steps, None, YN


def g_ch4_c04(rng):
    truth = rng.random() < .5
    while True:
        a = nz(rng, -6, 6)
        p = nz(rng, -4, 4)
        r = rng.choice([x for x in range(-4, 5) if x not in (0, p)])
        t = rng.randint(-6, 6)
        s = rng.randint(-7, 7)
        q = s + (r - p) * t
        if t != -a:
            break
    eq = f"({lin(1, a)})({lin(p, q)}) = ({lin(1, a)})({lin(r, s)})"
    if truth:
        claim = (f"有人移項後提出公因式 {M(lin(1, a))}，得到 x = {-a} 或 x = {t}，並宣稱這就是方程式 {M(eq)} 的全部解。")
    else:
        claim = (f"有人將方程式 {M(eq)} 兩邊同除以 {M(lin(1, a))}，解得 x = {t}，因此宣稱此方程式的解只有 x = {t}。")
    steps = [f"移項提公因式：{M(f'({lin(1, a)})({lin(p - r, q - s)}) = 0')}",
             f"所以 x = {-a} 或 x = {t}（完整解集合）。",
             f"同除 {lin(1, a)} 時，x = {-a} 會使它為 0，不能除，會遺失 x = {-a}。"]
    steps.append("該說法給出完整解集合，敘述正確。" if truth else "該說法漏掉 x = " + str(-a) + "，敘述不正確。")
    return "判斷下列敘述是否正確：" + claim, "yes_no", 'A' if truth else 'B', {"equation": eq, "full_solution": [str(-a), str(t)], "claim_complete": truth}, steps, None, YN


# ---------------------------------------------------------------- ch4_u / k
def g_ch4_u01(rng):
    h = nz(rng, -6, 6)
    b = nz(rng, -6, 6)
    c = nz(rng, -9, 9)
    me = poly([(1, 1), (-h, 0)], 'm')
    eq = addp(f"({me})x^2", poly([(b, 1), (c, 0)])) + " = 0"
    items = [(M(f"m \\neq {h}"), True, {}), (M(f"m = {h}"), False, {}),
             (M(f"m \\neq {-h}"), False, {}), (M(f"m > {h}"), False, {})]
    ch, ans, ex = place(rng, items)
    stem = f"已知關於 {M('x')} 的方程式 {M(eq)}（{M('m')} 為常數）。此方程式為一元二次方程式的充要條件（恰好的條件）是下列哪一個？"
    steps = [f"一元二次方程式要求二次項係數 {M(me)} ≠ 0，即 m ≠ {h}。",
             f"m = {h} 時二次項消失，不是二次方程式。", f"m > {h} 只是充分條件，會漏掉 m < {h} 的情形；m ≠ {-h} 則把該排除的 {h} 放進去了。"]
    return stem, "single_choice", ans, {"h": h, "equation": eq, "options": ex}, steps, None, ch


def g_ch4_u02(rng):
    t = nz(rng, -5, 5)
    types = ['std', 'prod', 'const', 'sq', 'lin']
    S = set(rng.sample(range(4), rng.randint(1, 3)))
    eqs = []
    for i in range(4):
        typ = rng.choice(types)
        while True:
            tgt = t if i in S else rng.choice([-t, t + 1, t - 1, nz(rng, -6, 6)])
            text, net = make_eq(rng, typ, tgt)
            if (ev(net, t) == 0) == (i in S):
                break
        eqs.append((text, net))
    near = [frozenset(S ^ {i}) for i in range(4) if (S ^ {i})]
    others = [frozenset(c) for c in ((m >> 0) for m in [])]
    allsub = [frozenset(i for i in range(4) if m >> i & 1) for m in range(1, 16)]
    allsub = [x for x in allsub if x != frozenset(S)]
    rng.shuffle(near)
    opts = near[:3]
    rest = [x for x in allsub if x not in opts]
    rng.shuffle(rest)
    while len(opts) < 3:
        opts.append(rest.pop())
    lab = lambda s: "僅 " + "".join(f"({i + 1})" for i in sorted(s))
    items = [(lab(frozenset(S)), True, {"set": sorted(i + 1 for i in S)})] + [(lab(o), False, {"set": sorted(i + 1 for i in o)}) for o in opts]
    ch, ans, ex = place(rng, items)
    lines = "\n".join(f"({i + 1}) {M(e[0])}" for i, e in enumerate(eqs))
    stem = f"已知 {M(f'x={t}')}。下列四個方程式中，哪些以 {M(f'x={t}')} 為解？\n{lines}\n請選出正確的選項。"
    steps = [f"({i + 1}) 代入 x={t}：左邊減右邊 = {fs(ev(e[1], t))}，" + ("成立。" if ev(e[1], t) == 0 else "不成立。") for i, e in enumerate(eqs)]
    steps.append("成立的方程式為：" + "".join(f"({i + 1})" for i in sorted(S)) + "。")
    giv = {"candidate": t, "equations": [{"index": i + 1, "text": e[0], "net": nets(e[1]), "value": fs(ev(e[1], t))} for i, e in enumerate(eqs)], "options": ex}
    return stem, "single_choice", ans, giv, steps, None, ch


def g_ch4_u05(rng):
    a = nz(rng, -6, 6)
    b = nz(rng, -6, 6)
    c = nz(rng, -6, 6)
    r = F(c, b)
    e1 = poly([(a, 2)]) + " = 0"
    e2 = poly([(b, 2)]) + " = " + poly([(c, 1)])
    good = f"共同解為 x = 0，但第二個方程式還有另一解 x = {fl(r)}，所以兩者的解不完全相同"
    wrong = [f"兩個方程式的解完全相同，都只有 x = 0",
             f"兩個方程式沒有共同的解",
             f"兩個方程式的解完全相同，都是 x = 0 或 x = {fl(r)}",
             f"第一個方程式的解為 x = 0 或 x = {fl(r)}，與第二個方程式相同"]
    items = [(good, True, {})] + [(w, False, {}) for w in rng.sample(wrong, 3)]
    items = [(M_(t), ok, e) for t, ok, e in items] if False else items
    ch, ans, ex = place(rng, items)
    stem = f"比較方程式 (1) {M(e1)} 與 (2) {M(e2)} 的解，下列哪一個敘述正確？（{M('a')}、{M('b')}、{M('c')} 如式所示皆為非零常數）"
    steps = [f"(1) {a}x^2 = 0，得 x = 0（重根），解集合為 {{0}}。",
             f"(2) 移項提公因式：x({b}x - {c}) = 0，得 x = 0 或 x = {fs(r)}，解集合為 {{0, {fs(r)}}}。",
             f"兩者共同解為 x = 0，但 {fs(r)} ≠ 0，故解集合不完全相同。"]
    return stem, "single_choice", ans, {"a": a, "b": b, "c": c, "eq1": e1, "eq2": e2, "options": ex}, steps, None, ch


def g_ch4_k01a(rng):
    a = nz(rng, -9, 9)
    b = nz(rng, -9, 9)
    eq = poly([(a, 2)]) + " = " + poly([(b, 1)])
    stem = f"解方程式 {M(eq)}。（請寫出所有解，勿兩邊同除以 {M('x')}）"
    steps = [f"移項：{M(poly([(a, 2), (-b, 1)]) + ' = 0')}",
             f"提出 x：{M(f'x({lin(a, -b)}) = 0')}",
             f"x = 0 或 x = {fs(F(b, a))}。若兩邊同除以 x 會漏掉 x = 0。"]
    return stem, "quadratic_roots", sroots(0, F(b, a)), {"a": a, "b": b}, steps, None, None


def g_ch4_k01b(rng):
    while True:
        p = nz(rng, -8, 8)
        q = rng.randint(2, 5)
        r = nz(rng, -9, 9)
        if F(-p) != F(-r, q):
            break
    f1, f2 = f"({lin(1, p)})", f"({lin(q, r)})"
    if rng.random() < .5:
        f1, f2 = f2, f1
    stem = f"解方程式 {M(f1 + f2 + ' = 0')}。"
    steps = [f"令 {lin(1, p)} = 0，得 x = {-p}。", f"令 {lin(q, r)} = 0，得 x = {fs(F(-r, q))}。"]
    return stem, "quadratic_roots", sroots(-p, F(-r, q)), {"p": p, "q": q, "r": r}, steps, None, None


def g_ch4_k02(rng):
    while True:
        p = rng.choice([1, 2, 3])
        s = F(rng.randint(-8, 8), rng.choice([1, 2]))
        t = F(rng.randint(-8, 8), rng.choice([1, 2]))
        u = -p * (s + t)
        v = p * s * t
        if s != t and u.denominator == 1 and v.denominator == 1:
            break
    k = rng.choice([1, 2, 3, -1])
    b = nz(rng, -7, 7)
    pa = poly([(p, 2), (u, 1), (v, 0)], 'a')
    eq = addp(poly([(k, 2), (b, 1)]), "(" + pa + ")") if False else poly([(k, 2), (b, 1)]) + " + (" + pa + ") = 0"
    stem = f"已知 {M('x=0')} 是關於 {M('x')} 的方程式 {M(eq)} 的一個解（{M('a')} 為常數），求 {M('a')} 的所有可能值。"
    steps = [f"代入 x = 0：{M(pa + ' = 0')}。",
             f"因式分解：{M(f'{cf(p)}(a - ({fl(s)}))(a - ({fl(t)})) = 0')}。",
             f"所以 a = {fs(s)} 或 a = {fs(t)}。二次項係數 {k} ≠ 0，方程式恆為二次方程式，兩值皆可。"]
    return stem, "quadratic_roots", sroots(s, t), {"k": k, "b": b, "constant_poly": [p, int(u), int(v)]}, steps, None, None


G = {
    "41_b01": g_41_b01, "41_b02": g_41_b02, "41_b03": g_41_b03, "41_b04": g_41_b04,
    "41_b05a": g_41_b05a, "41_b05b": g_41_b05b, "41_b05c": g_41_b05c, "41_b05d": g_41_b05d,
    "41_b05e": g_41_b05e, "41_b05f": g_41_b05f, "41_b06": g_41_b06,
    "41_m01": g_41_m01, "41_m02": g_41_m02,
    "ch4_c01": g_ch4_c01, "ch4_c02": g_ch4_c02, "ch4_c03": g_ch4_c03, "ch4_c04": g_ch4_c04,
    "ch4_u01": g_ch4_u01, "ch4_u02": g_ch4_u02, "ch4_u05": g_ch4_u05,
    "ch4_k01a": g_ch4_k01a, "ch4_k01b": g_ch4_k01b, "ch4_k02": g_ch4_k02,
}


def generate(kind, seed):
    if kind not in G:
        raise ValueError("unknown kind: " + str(kind))
    rng = random.Random(kind + str(seed))
    stem, mode, ans, giv, steps, fields, choices = G[kind](rng)
    return {"kind": kind, "seed": seed, "stem": stem, "answer_mode": mode, "answer": ans,
            "givens": giv, "reference_steps": steps, "fields": fields, "choices": choices, "diagram": None}