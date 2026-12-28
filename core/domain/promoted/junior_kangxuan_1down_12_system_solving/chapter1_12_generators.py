import random
import zlib
from fractions import Fraction as F
from math import gcd


# ---------- helpers ----------
def _rng(kind, seed):
    return random.Random(zlib.crc32(kind.encode("utf-8")) * 1000003 + int(seed))


def nz(r, lo, hi):
    while True:
        v = r.randint(lo, hi)
        if v != 0:
            return v


def fs(v):
    v = F(v)
    return str(v.numerator) if v.denominator == 1 else "%d/%d" % (v.numerator, v.denominator)


def poly(items):
    s = ""
    for c, v in items:
        c = F(c)
        if c == 0:
            continue
        a = abs(c)
        if v == "":
            body = fs(a)
        elif a == 1:
            body = v
        elif a.denominator == 1:
            body = str(a.numerator) + v
        else:
            body = "(%d/%d)%s" % (a.numerator, a.denominator, v)
        if s == "":
            s = ("-" if c < 0 else "") + body
        else:
            s += ("-" if c < 0 else "+") + body
    return s or "0"


def tail(items):
    s = poly(items)
    return s if s.startswith("-") else "+" + s


def eq(a, b, c):
    return poly([(a, "x"), (b, "y")]) + "=" + fs(c)


def _det(a1, b1, a2, b2):
    return a1 * b2 - a2 * b1


def _sol(a1, b1, c1, a2, b2, c2):
    d = F(_det(a1, b1, a2, b2))
    assert d != 0
    return (F(c1) * b2 - F(c2) * b1) / d, (F(a1) * c2 - F(a2) * c1) / d


def _out(kind, seed, stem, mode, answer, givens, steps, fields=None, choices=None, table_data=None):
    return dict(kind=kind, seed=seed, stem=stem, answer_mode=mode, answer=answer,
                givens=givens, reference_steps=steps, fields=fields,
                choices=choices, table_data=table_data)


def _xy_fields():
    return [{"key": "x", "label": "x 的值", "mode": "numeric"},
            {"key": "y", "label": "y 的值", "mode": "numeric"}]


def _xy_task(kind, seed, prompt, e1, e2, x, y, co, givens, steps):
    assert _sol(*co) == (F(x), F(y))
    stem = "%s\n①%s\n②%s" % (prompt, e1, e2)
    g = dict(givens)
    g.update(coefficients=[fs(c) for c in co], solution=[fs(x), fs(y)])
    return _out(kind, seed, stem, "multi_field", {"x": fs(x), "y": fs(y)}, g, steps, fields=_xy_fields())


def _choices(r, correct, wrong):
    texts = [correct] + list(wrong)
    assert len(set(texts)) == len(texts)
    order = list(range(len(texts)))
    r.shuffle(order)
    ch = [{"label": "ABCD"[i], "text": texts[j]} for i, j in enumerate(order)]
    return ch, "ABCD"[order.index(0)]


def _coefs(r, hi, cond=None, lo_abs=1):
    while True:
        v = []
        for _ in range(4):
            while True:
                t = nz(r, -hi, hi)
                if abs(t) >= lo_abs:
                    break
            v.append(t)
        a1, b1, a2, b2 = v
        if _det(a1, b1, a2, b2) == 0:
            continue
        if cond and not cond(a1, b1, a2, b2):
            continue
        return a1, b1, a2, b2


PROMPT = "解下列二元一次方程組,求 x、y 的值。"


# ---------- kinds ----------
def _b01(r, kind, seed):
    n1, u1, n2, u2 = r.choice([("原子筆", "支", "筆記本", "本"), ("飯糰", "個", "麵包", "個"),
                               ("蘋果", "顆", "橘子", "顆"), ("貼紙", "張", "卡片", "張")])
    while True:
        p = r.randint(8, 40)
        q = r.randint(5, 35)
        if p != q:
            break
    x = r.randint(2, 12)
    y = r.randint(2, 12)
    N, M = x + y, p * x + q * y
    stem = ("小芸買了%s和%s共 %d 件,總共付 %d 元。%s每%s %d 元,%s每%s %d 元。\n"
            "設買%s x %s、%s y %s,請分別列出「數量」與「總價」的方程式。"
            % (n1, n2, N, M, n1, u1, p, n2, u2, q, n1, u1, n2, u2))
    e1, e2 = eq(1, 1, N), eq(p, q, M)
    assert p * x + q * y == M and x + y == N
    fields = [{"key": "eq1", "label": "數量關係的方程式", "mode": "equation"},
              {"key": "eq2", "label": "總價關係的方程式", "mode": "equation"}]
    return _out(kind, seed, stem, "multi_field", {"eq1": e1, "eq2": e2},
                dict(price1=p, price2=q, count1=x, count2=y, total_count=N, total_cost=M),
                ["數量:x+y=%d" % N, "總價:%dx+%dy=%d" % (p, q, M)], fields=fields)


def _b02(r, kind, seed):
    x = r.randint(-6, 6)
    y = r.randint(-6, 6)
    a1, b1, a2, b2 = _coefs(r, 5)
    c1, c2 = a1 * x + b1 * y, a2 * x + b2 * y
    wrong = [(x + b1, y - a1), (x + b2, y - a2)]
    for px, py in wrong:
        assert not (a1 * px + b1 * py == c1 and a2 * px + b2 * py == c2)
    f = lambda p: "(x, y)=(%d, %d)" % p
    ch, ans = _choices(r, f((x, y)), [f(w) for w in wrong])
    stem = "下列哪一組 (x, y) 同時滿足兩個方程式?\n①%s\n②%s" % (eq(a1, b1, c1), eq(a2, b2, c2))
    return _out(kind, seed, stem, "single_choice", ans, dict(solution=[x, y], coefficients=[a1, b1, c1, a2, b2, c2]),
                ["把各選項代入①、②檢查", "只有 (%d, %d) 同時成立" % (x, y)], choices=ch)


def _sub(r, iso):
    while True:
        x = r.randint(-6, 6)
        y = r.randint(-6, 6)
        a, c, d = nz(r, -3, 3), nz(r, -5, 5), nz(r, -5, 5)
        if iso == "x":
            b = x - a * y
            e1 = "x=" + poly([(a, "y"), (b, "")])
            co1 = (1, -a, b)
            k = c * a + d
        else:
            b = y - a * x
            e1 = "y=" + poly([(a, "x"), (b, "")])
            co1 = (-a, 1, b)
            k = c + d * a
        if k == 0 or abs(b) > 15:
            continue
        c2 = c * x + d * y
        return x, y, e1, eq(c, d, c2), co1 + (c, d, c2)


def _b03a(r, kind, seed, iso="x"):
    x, y, e1, e2, co = _sub(r, iso)
    steps = ["把①代入②,消去一個未知數", "解出一個未知數後代回①求另一個", "x=%d,y=%d" % (x, y)]
    return _xy_task(kind, seed, PROMPT, e1, e2, x, y, co, dict(method="substitution"), steps)


def _b03b(r, kind, seed):
    while True:
        x = r.randint(-6, 6)
        y = r.randint(-6, 6)
        k = r.randint(2, 4)
        a, c, d = nz(r, -4, 4), nz(r, -4, 4), nz(r, -5, 5)
        if a * c - k * d == 0:
            continue
        b = k * x - a * y
        f = c * x - d * y
        if abs(b) > 20 or abs(f) > 20:
            continue
        break
    e1 = poly([(k, "x")]) + "=" + poly([(a, "y"), (b, "")])
    e2 = poly([(d, "y"), (f, "")]) + "=" + poly([(c, "x")])
    co = (k, -a, b, c, -d, f)
    return _xy_task(kind, seed, PROMPT, e1, e2, x, y, co, dict(method="rearrange"),
                    ["將②整理成 cx-dy=f 的形式", "再用代入或加減消去求解", "x=%d,y=%d" % (x, y)])


def _b03c(r, kind, seed):
    while True:
        x = r.randint(-7, 7)
        y = r.randint(-7, 7)
        col = r.choice("xy")
        s = r.choice([1, -1])
        a1, b1 = nz(r, -6, 6), nz(r, -6, 6)
        if col == "x":
            a2, b2 = s * a1, nz(r, -6, 6)
        else:
            b2, a2 = s * b1, nz(r, -6, 6)
        if _det(a1, b1, a2, b2) != 0:
            break
    co = (a1, b1, a1 * x + b1 * y, a2, b2, a2 * x + b2 * y)
    return _xy_task(kind, seed, PROMPT, eq(*co[:3]), eq(*co[3:]), x, y, co, dict(eliminate=col, sign=s),
                    ["①與②的 %s 係數%s,直接%s消去" % (col, "相同" if s == 1 else "互為相反數", "相減" if s == 1 else "相加"),
                     "x=%d,y=%d" % (x, y)])


def _b03d(r, kind, seed):
    def cond(a1, b1, a2, b2):
        return (abs(a1) != abs(a2) and abs(b1) != abs(b2) and abs(a1) % abs(a2) != 0 and abs(a2) % abs(a1) != 0
                and abs(b1) % abs(b2) != 0 and abs(b2) % abs(b1) != 0)
    a1, b1, a2, b2 = _coefs(r, 7, cond, 2)
    x = r.randint(-6, 6)
    y = r.randint(-6, 6)
    co = (a1, b1, a1 * x + b1 * y, a2, b2, a2 * x + b2 * y)
    return _xy_task(kind, seed, PROMPT, eq(*co[:3]), eq(*co[3:]), x, y, co, dict(method="multiply-eliminate"),
                    ["將兩式乘上適當整數,使某未知數的係數絕對值相同", "加減消去後求解", "x=%d,y=%d" % (x, y)])


def _b03e(r, kind, seed):
    while True:
        x = r.randint(-6, 6)
        y = r.randint(-6, 6)
        rows = []
        ok = True
        for _ in range(2):
            p, q, s, t = [nz(r, -5, 5) for _ in range(4)]
            A, B = p - s, q - t
            rr = r.randint(-8, 8)
            u = rr + A * x + B * y
            if A == 0 or B == 0 or abs(u) > 40:
                ok = False
            rows.append((p, q, rr, s, t, u, A, B))
        if not ok:
            continue
        if _det(rows[0][6], rows[0][7], rows[1][6], rows[1][7]) != 0:
            break
    es = []
    co = ()
    for p, q, rr, s, t, u, A, B in rows:
        es.append(poly([(p, "x"), (q, "y"), (rr, "")]) + "=" + poly([(s, "x"), (t, "y"), (u, "")]))
        co += (A, B, u - rr)
    return _xy_task(kind, seed, PROMPT, es[0], es[1], x, y, co, dict(method="rearrange-then-solve"),
                    ["先把含 x、y 的項移到左邊,常數移到右邊", "整理為 Ax+By=C 後解方程組", "x=%d,y=%d" % (x, y)])


def _frac_sys(r):
    def fc():
        while True:
            v = F(nz(r, -3, 3), r.randint(2, 6))
            if v.denominator > 1:
                return v
    while True:
        a1, b1, a2, b2 = fc(), fc(), fc(), fc()
        if _det(a1, b1, a2, b2) == 0:
            continue
        x = r.randint(-6, 6)
        y = r.randint(-6, 6)
        c1, c2 = a1 * x + b1 * y, a2 * x + b2 * y
        if max(c1.denominator, c2.denominator) > 12:
            continue
        return x, y, (a1, b1, c1, a2, b2, c2)


def _b03f(r, kind, seed):
    x, y, co = _frac_sys(r)
    return _xy_task(kind, seed, PROMPT, eq(*co[:3]), eq(*co[3:]), x, y, co, dict(method="clear-denominators"),
                    ["各式乘上分母的最小公倍數,化成整數係數", "再用加減消去求解", "x=%d,y=%d" % (x, y)])


def _b04(r, kind, seed):
    p, q = nz(r, -5, 5), nz(r, -5, 5)
    a, b = nz(r, -6, 6), nz(r, -6, 6)
    m, n = nz(r, -5, 5), nz(r, -5, 5)
    c1, c2 = a * p + m * q, n * p + b * q
    e1 = "ax" + tail([(m, "y")]) + "=" + str(c1)
    e2 = poly([(n, "x")]) + "+by=" + str(c2)
    stem = "已知 (x, y)=(%d, %d) 是方程組\n①%s\n②%s\n的解(a、b 為常數),求 a、b 的值。" % (p, q, e1, e2)
    fields = [{"key": "a", "label": "a 的值", "mode": "numeric"}, {"key": "b", "label": "b 的值", "mode": "numeric"}]
    return _out(kind, seed, stem, "multi_field", {"a": str(a), "b": str(b)},
                dict(solution=[p, q], a=a, b=b), ["把 x=%d、y=%d 代入①求 a" % (p, q), "代入②求 b"], fields=fields)


def _m01(r, kind, seed):
    while True:
        x = r.randint(1, 8)
        y = r.randint(1, 8)
        L = r.randint(6, 30)
        sd = []
        for _ in range(3):
            a, b = r.randint(-2, 4), r.randint(-2, 4)
            sd.append((a, b, L - a * x - b * y))
        if any(a == 0 and b == 0 for a, b, _ in sd):
            continue
        if len({(a, b) for a, b, _ in sd}) < 3 or any(abs(c) > 30 for _, _, c in sd):
            continue
        (a1, b1, c1), (a2, b2, c2), (a3, b3, c3) = sd
        A1, B1, C1 = a1 - a2, b1 - b2, c2 - c1
        A2, B2, C2 = a2 - a3, b2 - b3, c3 - c2
        if _det(A1, B1, A2, B2) == 0:
            continue
        if _sol(A1, B1, C1, A2, B2, C2) != (F(x), F(y)):
            continue
        break
    ex = [poly([(a, "x"), (b, "y"), (c, "")]) for a, b, c in sd]
    for a, b, c in sd:
        assert a * x + b * y + c == L
    stem = ("一個正三角形的三邊長(單位:公分)分別為\n第一邊:%s\n第二邊:%s\n第三邊:%s\n求這個正三角形的邊長。"
            % tuple(ex))
    fields = [{"key": "length", "label": "邊長(公分)", "mode": "numeric"}]
    return _out(kind, seed, stem, "multi_field", {"length": str(L)}, dict(x=x, y=y, sides=sd),
                ["正三角形三邊相等,列出兩個等式", "解得 x=%d、y=%d" % (x, y), "代入任一邊得 %d" % L], fields=fields)


def _m02(r, kind, seed):
    while True:
        x, y = nz(r, -5, 5), nz(r, -5, 5)
        a1, b1, a3, b3 = _coefs(r, 5)
        break
    m, p = nz(r, -5, 5), nz(r, -5, 5)
    a, b = nz(r, -6, 6), nz(r, -6, 6)
    c1, c3 = a1 * x + b1 * y, a3 * x + b3 * y
    n, q = a * x + m * y, p * x + b * y
    j1 = "ax" + tail([(m, "y")]) + "=" + str(n)
    y2 = poly([(p, "x")]) + "+by=" + str(q)
    stem = ("方程組甲:\n①%s\n②%s\n方程組乙:\n①%s\n②%s\n已知甲、乙兩方程組有相同的解,求 a、b 的值。"
            % (eq(a1, b1, c1), j1, eq(a3, b3, c3), y2))
    assert _sol(a1, b1, c1, a3, b3, c3) == (F(x), F(y))
    fields = [{"key": "a", "label": "a 的值", "mode": "numeric"}, {"key": "b", "label": "b 的值", "mode": "numeric"}]
    return _out(kind, seed, stem, "multi_field", {"a": str(a), "b": str(b)},
                dict(solution=[x, y], a=a, b=b),
                ["甲①與乙①都是完整方程式,聯立求得 x=%d、y=%d" % (x, y), "代入甲②得 a", "代入乙②得 b"], fields=fields)


def _c03(r, kind, seed):
    x, y = r.randint(-6, 6), r.randint(-6, 6)
    a1, b1, a2, b2 = _coefs(r, 6)
    c1, c2 = a1 * x + b1 * y, a2 * x + b2 * y
    truth = r.random() < 0.5
    if not truth:
        d = nz(r, -4, 4)
        if r.random() < 0.5:
            c1 += d
        else:
            c2 += d
    stem = "判斷 (x, y)=(%d, %d) 是否為下列方程組的解。\n①%s\n②%s" % (x, y, eq(a1, b1, c1), eq(a2, b2, c2))
    ok = (a1 * x + b1 * y == c1) and (a2 * x + b2 * y == c2)
    assert ok == truth
    ch = [{"label": "A", "text": "正確"}, {"label": "B", "text": "錯誤"}]
    return _out(kind, seed, stem, "single_choice", "A" if truth else "B",
                dict(pair=[x, y], coefficients=[a1, b1, c1, a2, b2, c2]),
                ["把 x、y 分別代入①、②", "兩式都成立才是解"], choices=ch)


def _u01(r, kind, seed):
    x, y = r.randint(-6, 6), r.randint(-6, 6)
    a1, b1, a2, b2 = _coefs(r, 5)
    c1, c2 = a1 * x + b1 * y, a2 * x + b2 * y
    pool = [(x + b1, y - a1), (x - b1, y + a1), (x + b2, y - a2), (x - b2, y + a2)]
    if (y, x) != (x, y):
        pool.append((y, x))
    pool = list(dict.fromkeys(pool))
    wrong = r.sample(pool, 3)
    for px, py in wrong:
        assert (px, py) != (x, y)
        assert not (a1 * px + b1 * py == c1 and a2 * px + b2 * py == c2)
    f = lambda p: "(%d, %d)" % p
    ch, ans = _choices(r, f((x, y)), [f(w) for w in wrong])
    stem = "下列哪一個有序數對 (x, y) 是方程組的解?\n①%s\n②%s" % (eq(a1, b1, c1), eq(a2, b2, c2))
    return _out(kind, seed, stem, "single_choice", ans, dict(solution=[x, y]),
                ["逐一代入兩式檢查", "只有一組同時成立"], choices=ch)


def _u03(r, kind, seed):
    while True:
        p = r.randint(10, 40)
        q = p - r.randint(2, 9)
        x, y = r.randint(3, 15), r.randint(2, 14)
        if x > y and q >= 3:
            break
    N, d = x + y, (p - q) * (x - y)
    S0 = poly([(p, "x"), (q, "y")])
    S1 = poly([(q, "x"), (p, "y")])
    assert (p * x + q * y) - (q * x + p * y) == d
    good = "x+y=%d\n%s=%s-%d" % (N, S1, S0, d)
    wrong = ["x+y=%d\n%s=%s+%d" % (N, S1, S0, d),
             "x-y=%d\n%s=%s-%d" % (N, S1, S0, d),
             "%s=%d\n%s=%s-%d" % (S0, N, S1, S0, d)]
    ch, ans = _choices(r, good, wrong)
    stem = ("甲飲料每瓶 %d 元,乙飲料每瓶 %d 元。小明買甲 x 瓶、乙 y 瓶,共 %d 瓶。"
            "結帳時店員把兩種飲料的單價弄反,結果比應付金額少收 %d 元。\n哪一組方程式可以求出 x、y?" % (p, q, N, d))
    return _out(kind, seed, stem, "single_choice", ans, dict(p=p, q=q, x=x, y=y, total=N, diff=d),
                ["數量:x+y=%d" % N, "弄反價格的金額 = 應付金額 − %d" % d], choices=ch)


def _u04(r, kind, seed):
    while True:
        a = r.randint(2, 6)
        b = nz(r, -7, 7)
        c = nz(r, -12, 12)
        if abs(b) >= 2 and b != a:
            break
    num = poly([(c, ""), (-b, "y")])
    good = "x=(%s)/%d" % (num, a)
    cand = ["x=(%s)/%d" % (poly([(c, ""), (b, "y")]), a),
            "x=(%s)/%d" % (poly([(b, "y"), (-c, "")]), a),
            "x=%s" % num,
            "x=(%s)/(%d)" % (num, b) if b < 0 else "x=(%s)/%d" % (num, b)]
    wrong = r.sample(cand, 3)
    ch, ans = _choices(r, good, wrong)
    stem = "將方程式 %s 改寫成 x 用 y 表示,下列何者正確?" % (poly([(a, "x"), (b, "y")]) + "=" + str(c))
    return _out(kind, seed, stem, "single_choice", ans, dict(a=a, b=b, c=c),
                ["移項:%dx=%s" % (a, num), "兩邊同除以 %d" % a], choices=ch)


def _u05(r, kind, seed):
    def norm(p, q):
        return (-p, -q) if p < 0 else (p, q)

    def comb(c1, c2):
        g = gcd(abs(c1), abs(c2))
        return norm(c2 // g, -c1 // g)

    def txt(p, q):
        t1 = "①" if p == 1 else "①×%d" % p
        t2 = "②" if abs(q) == 1 else "②×%d" % abs(q)
        return t1 + (" + " if q > 0 else " − ") + t2

    a1, b1, a2, b2 = _coefs(r, 6)
    col = r.choice("xy")
    cx, cy = (a1, a2), (b1, b2)
    mine, other = (cx, cy) if col == "x" else (cy, cx)
    good = comb(*mine)
    oth = comb(*other)
    assert good[0] * mine[0] + good[1] * mine[1] == 0
    assert oth[0] * mine[0] + oth[1] * mine[1] != 0
    pool = []
    for p in range(1, 5):
        for q in range(-4, 5):
            if q and p * mine[0] + q * mine[1] != 0 and p * other[0] + q * other[1] != 0 and (p, q) not in (good, oth):
                pool.append((p, q))
    ex = r.sample(pool, 2)
    ch, ans = _choices(r, txt(*good), [txt(*oth)] + [txt(*e) for e in ex])
    c1, c2 = a1 * 2 + b1 * 3, a2 * 2 + b2 * 3
    stem = ("對方程組\n①%s\n②%s\n要消去 x(只留下 y),下列哪一個運算可以做到?"
            if col == "x" else
            "對方程組\n①%s\n②%s\n要消去 y(只留下 x),下列哪一個運算可以做到?") % (eq(a1, b1, c1), eq(a2, b2, c2))
    return _out(kind, seed, stem, "single_choice", ans, dict(eliminate=col, coefficients=[a1, b1, a2, b2]),
                ["找出使 %s 係數相消的倍數" % col, "另一個未知數的係數不會同時消失"], choices=ch)


def _k02b(r, kind, seed):
    a1, b1, a2, b2 = _coefs(r, 7)
    x, y = r.randint(-7, 7), r.randint(-7, 7)
    co = (a1, b1, a1 * x + b1 * y, a2, b2, a2 * x + b2 * y)
    return _xy_task(kind, seed, PROMPT, eq(*co[:3]), eq(*co[3:]), x, y, co, dict(method="elimination"),
                    ["選一個未知數,把係數化成相同或相反", "加減消去求解", "x=%d,y=%d" % (x, y)])


def _k03(r, kind, seed):
    p, q = nz(r, -5, 5), nz(r, -5, 5)
    a, b = nz(r, -6, 6), nz(r, -6, 6)
    c1 = a * p + b * q
    if r.random() < 0.5:
        e2 = "bx-ay"
        c2 = b * p - a * q
        co = (p, q, c1, -q, p, c2)
    else:
        e2 = "ax-by"
        c2 = a * p - b * q
        co = (p, q, c1, p, -q, c2)
    assert _sol(*co) == (F(a), F(b))
    stem = ("已知 (x, y)=(%d, %d) 是方程組\n①ax+by=%d\n②%s=%d\n的解(a、b 為常數),求 a、b 的值。"
            % (p, q, c1, e2, c2))
    fields = [{"key": "a", "label": "a 的值", "mode": "numeric"}, {"key": "b", "label": "b 的值", "mode": "numeric"}]
    return _out(kind, seed, stem, "multi_field", {"a": str(a), "b": str(b)},
                dict(solution=[p, q], a=a, b=b),
                ["把 x、y 代入兩式,得到關於 a、b 的方程組", "解此方程組得 a=%d、b=%d" % (a, b)], fields=fields)


_KINDS = {
    "12_b01": _b01,
    "12_b02": _b02,
    "12_b03a": lambda r, k, s: _b03a(r, k, s, "x"),
    "12_b03b": _b03b,
    "12_b03c": _b03c,
    "12_b03d": _b03d,
    "12_b03e": _b03e,
    "12_b03f": _b03f,
    "12_b04": _b04,
    "12_m01": _m01,
    "12_m02": _m02,
    "ch1_c03": _c03,
    "ch1_u01": _u01,
    "ch1_u03": _u03,
    "ch1_u04": _u04,
    "ch1_u05": _u05,
    "ch1_k02a": lambda r, k, s: _b03a(r, k, s, r.choice("xy")),
    "ch1_k02b": _k02b,
    "ch1_k02c": _b03f,
    "ch1_k03": _k03,
}


def generate(kind, seed):
    if kind not in _KINDS:
        raise ValueError("unknown kind: %s" % kind)
    r = _rng(kind, seed)
    return _KINDS[kind](r, kind, seed)
