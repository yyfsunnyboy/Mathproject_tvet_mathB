import random
import math
from fractions import Fraction
from decimal import Decimal, localcontext, ROUND_HALF_UP


# ---------------------------------------------------------------- helpers
def L(s):
    return "\\(" + s + "\\)"


def RT(s):
    return "\\sqrt{" + str(s) + "}"


def FR(a, b):
    return "\\frac{%s}{%s}" % (a, b)


def is_sq(n):
    return n >= 0 and math.isqrt(n) ** 2 == n


def split_sq(n):
    s, r, f = 1, n, 2
    while f * f <= r:
        while r % (f * f) == 0:
            r //= f * f
            s *= f
        f += 1
    return s, r


def rad_str(n):
    s, r = split_sq(n)
    if r == 1:
        return str(s)
    if s == 1:
        return "sqrt(%d)" % r
    return "%d*sqrt(%d)" % (s, r)


def dstr(n, places):
    sign = "-" if n < 0 else ""
    s = str(abs(n)).zfill(places + 1)
    if places == 0:
        return sign + s
    return sign + s[:-places] + "." + s[-places:]


def sqrt_round(num, den, places, div=1):
    with localcontext() as c:
        c.prec = 80
        v = (Decimal(num) / Decimal(den)).sqrt() / Decimal(div)
        q = Decimal(1).scaleb(-places)
        return str(v.quantize(q, rounding=ROUND_HALF_UP))


def lin(pa, pb, c, va="a", vb="b"):
    s = ""
    for co, v in ((pa, va), (pb, vb)):
        if co == 0:
            continue
        sign = "-" if co < 0 else ("+" if s else "")
        mag = abs(co)
        s += sign + ("" if mag == 1 else str(mag)) + v
    if c != 0 or s == "":
        s += ("-" if c < 0 else ("+" if s else "")) + str(abs(c))
    return s


def sgn(v):
    return "(-%d)" % abs(v) if v < 0 else str(v)


def cmp(x, y):
    return (x > y) - (x < y)


def tx(x, y, s, anchor="middle", size=22):
    return ("<text x='%s' y='%s' font-size='%d' text-anchor='%s' "
            "font-family='sans-serif' fill='black'>%s</text>" % (x, y, size, anchor, s))


def ln(x1, y1, x2, y2, w=2):
    return ("<line x1='%s' y1='%s' x2='%s' y2='%s' stroke='black' stroke-width='%d'/>"
            % (x1, y1, x2, y2, w))


def svg(w, h, body):
    return ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 %d %d' width='%d' height='%d'>"
            "<rect x='0' y='0' width='%d' height='%d' fill='white'/>%s</svg>"
            % (w, h, w, h, w, h, body))


def out(kind, seed, stem, mode, answer, givens, steps, fields=None, choices=None, diagram=None):
    return dict(kind=kind, seed=seed, stem=stem, answer_mode=mode, answer=answer,
                givens=givens, reference_steps=steps, fields=fields,
                choices=choices, diagram=diagram)


def yn(kind, seed, claim, truth, givens, steps):
    g = dict(givens)
    g["claim"] = claim
    g["truth"] = bool(truth)
    ch = [{"label": "A", "text": "正確"}, {"label": "B", "text": "錯誤"}]
    return out(kind, seed, "判斷下列敘述是否正確：" + claim, "single_choice",
               "A" if truth else "B", g, steps, choices=ch)


def nonsq(r, lo, hi):
    while True:
        n = r.randint(lo, hi)
        if not is_sq(n):
            return n


# ---------------------------------------------------------------- 21_b
def k_b01(r, kind, seed):
    while True:
        p, q = r.randint(2, 9), r.randint(2, 9)
        if p != q and not is_sq(p * q):
            break
    A = p * q
    stem = "長方形的長為 %d、寬為 %d。若正方形的面積與此長方形相同，求長方形面積與正方形的邊長（用最簡根式表示）。" % (p, q)
    u = 40
    W, H = p * u, q * u
    body = ("<rect x='60' y='30' width='%d' height='%d' fill='none' stroke='black' stroke-width='3'/>" % (W, H)
            + tx(60 + W // 2, 30 + H + 30, str(p)) + tx(50, 30 + H // 2 + 8, str(q), "end"))
    dg = [svg(W + 120, H + 70, body)]
    fields = [{"key": "area", "label": "長方形面積", "mode": "number"},
              {"key": "side", "label": "正方形邊長", "mode": "simplest_radical"}]
    steps = ["長方形面積 = 長 × 寬 = %d × %d = %d。" % (p, q, A),
             "正方形面積相同，設邊長為 x，則 x² = %d，x > 0。" % A,
             "x = sqrt(%d) = %s。" % (A, rad_str(A))]
    return out(kind, seed, stem, "multi_field", {"area": str(A), "side": rad_str(A)},
               {"length": p, "width": q, "rect_coordinates": [[0, 0], [p, 0], [p, q], [0, q]]},
               steps, fields=fields, diagram=dg)


def k_b02a(r, kind, seed):
    target = r.choice(["gt", "eq", "lt"])
    if target == "eq":
        while True:
            a, b = r.randint(1, 9), r.randint(2, 9)
            if math.gcd(a, b) == 1:
                break
        k = r.randint(2, 4)
        p, q = (a, b), (a * k, b * k)
        if r.random() < 0.5:
            p, q = q, p
    else:
        while True:
            p = (r.randint(1, 9), r.randint(2, 9))
            q = (r.randint(1, 9), r.randint(2, 9))
            if cmp(Fraction(*p), Fraction(*q)) == (1 if target == "gt" else -1):
                break
    c = cmp(Fraction(*p), Fraction(*q))
    e1, e2 = RT(FR(*p)), RT(FR(*q))
    ch = [{"label": "A", "text": L(e1 + ">" + e2)},
          {"label": "B", "text": L(e1 + "=" + e2)},
          {"label": "C", "text": L(e1 + "<" + e2)}]
    ans = {1: "A", 0: "B", -1: "C"}[c]
    stem = "比較 %s 與 %s 的大小。" % (L(e1), L(e2))
    steps = ["兩個根號內的數都是正數，所以只要比較根號內的分數大小。",
             "通分或交叉相乘：%d×%d 與 %d×%d，即 %d 與 %d。" % (p[0], q[1], q[0], p[1], p[0] * q[1], q[0] * p[1]),
             "因此 %s。" % {"A": "第一個較大", "B": "兩者相等", "C": "第一個較小"}[ans]]
    return out(kind, seed, stem, "single_choice", ans,
               {"first_radicand": [p[0], p[1]], "second_radicand": [q[0], q[1]],
                "options": [{"label": "A", "relation": ">"}, {"label": "B", "relation": "="},
                            {"label": "C", "relation": "<"}]},
               steps, choices=ch)


def k_b02b(r, kind, seed):
    n = nonsq(r, 2, 80)
    k = r.randint(1, 9)
    e1, e2 = "-" + RT(n), "-%d" % k
    ch = [{"label": "A", "text": L(e1 + ">" + e2)},
          {"label": "B", "text": L(e1 + "=" + e2)},
          {"label": "C", "text": L(e1 + "<" + e2)}]
    if n < k * k:
        ans = "A"
    else:
        ans = "C"
    stem = "比較 %s 與 %s 的大小。" % (L(e1), L(e2))
    steps = ["先比較正數 sqrt(%d) 與 %d：兩者平方分別為 %d 與 %d。" % (n, k, n, k * k),
             "平方較大的數較大，所以 %s。" % ("sqrt(%d) < %d" % (n, k) if n < k * k else "sqrt(%d) > %d" % (n, k)),
             "加上負號後大小順序反過來，所以 %s。" % ("-sqrt(%d) > -%d" % (n, k) if n < k * k else "-sqrt(%d) < -%d" % (n, k))]
    return out(kind, seed, stem, "single_choice", ans, {"n": n, "k": k,
               "options": [{"label": "A", "relation": ">"}, {"label": "B", "relation": "="},
                           {"label": "C", "relation": "<"}]}, steps, choices=ch)


def k_b03a(r, kind, seed):
    k = r.randint(2, 30)
    return out(kind, seed, "求 %s 的值。" % L("-" + RT(k * k)), "number", str(-k),
               {"radicand": k * k},
               ["%d = %d²，所以 sqrt(%d) = %d。" % (k * k, k, k * k, k), "前面有負號，答案為 %d。" % -k])


def k_b03b(r, kind, seed):
    while True:
        p, q = r.randint(1, 15), r.randint(2, 15)
        if math.gcd(p, q) == 1 and p != q:
            break
    return out(kind, seed, "求 %s 的值。" % L(RT(FR(p * p, q * q))), "number", str(Fraction(p, q)),
               {"numerator": p * p, "denominator": q * q},
               ["分子 %d = %d²，分母 %d = %d²。" % (p * p, p, q * q, q), "所以 sqrt(%d/%d) = %d/%d。" % (p * p, q * q, p, q)])


def k_b03c(r, kind, seed):
    e = r.choice([1, 2])
    while True:
        m = r.randint(2, 30) if e == 1 else r.randint(11, 60)
        if m % 10 != 0:
            break
    v = dstr(m * m, 2 * e)
    return out(kind, seed, "求 %s 的值。" % L("-" + RT(v)), "number", "-" + dstr(m, e),
               {"radicand_decimal": v},
               ["%s = %s²。" % (v, dstr(m, e)), "sqrt(%s) = %s，加上負號得 -%s。" % (v, dstr(m, e), dstr(m, e))])


def k_b03d(r, kind, seed):
    while True:
        a = r.randint(2, 9) * r.choice([-1, 1])
        b = r.randint(2, 9) * r.choice([-1, 1])
        if a < 0 or b < 0:
            break
    ans = abs(a) * abs(b)
    expr = sgn(a) + "^2\\times " + sgn(b) + "^2"
    return out(kind, seed, "求 %s 的值。" % L(RT(expr)), "number", str(ans), {"a": a, "b": b},
               ["先算平方：%d × %d = %d。" % (a * a, b * b, a * a * b * b),
                "sqrt(%d) 是正的平方根，等於 %d；括號內的負號平方後消失。" % (a * a * b * b, ans)])


def k_b04(r, kind, seed):
    n = nonsq(r, 2, 90)
    T = math.isqrt(100 * n)
    rows = [[dstr(j, 1), dstr(j * j, 2)] for j in range(T - 1, T + 3)]
    body = "<rect x='10' y='10' width='340' height='220' fill='none' stroke='black' stroke-width='2'/>"
    for i in range(1, 5):
        body += ln(10, 10 + 44 * i, 350, 10 + 44 * i)
    body += ln(160, 10, 160, 230)
    body += tx(85, 40, "x") + tx(255, 40, "x²")
    for i, (a, b) in enumerate(rows):
        y = 10 + 44 * (i + 1) + 31
        body += tx(85, y, a) + tx(255, y, b)
    mid = Fraction(2 * T + 1, 20)
    stem = "已知 %s，下表列出幾個相鄰的 0.1 倍數 x 及其平方 x²。請把 %s 四捨五入到小數第一位。" % (L("n=%d" % n), L(RT(n)))
    ans = sqrt_round(n, 1, 1)
    steps = ["由表找出 x² 夾住 %d 的兩個相鄰數：%s 與 %s。" % (n, dstr(T, 1), dstr(T + 1, 1)),
             "所以 %s < sqrt(%d) < %s。" % (dstr(T, 1), n, dstr(T + 1, 1)),
             "再比較中點 %s：(%s)² = %s，與 %d 比較後決定靠近哪一邊。" % (dstr(2 * T + 1, 2), dstr(2 * T + 1, 2), str(float(mid * mid)), n),
             "四捨五入到小數第一位得 %s。" % ans]
    return out(kind, seed, stem, "number", ans, {"n": n, "table_header": ["x", "x^2"], "table_rows": rows},
               steps, diagram=[svg(360, 240, body)])


def k_b05a(r, kind, seed):
    while True:
        m = r.randint(200, 9999)
        if m % 10 != 0 and not is_sq(m):
            break
    v = dstr(m, 2)
    return out(kind, seed, "求 %s 的值，四捨五入到小數第四位。" % L(RT(v)), "number", sqrt_round(m, 100, 4),
               {"radicand_decimal": v}, ["%s 不是完全平方數，用計算機或逐位估計求 sqrt(%s)。" % (v, v),
                                         "取到小數第五位判斷後四捨五入到第四位。"])


def k_b05b(r, kind, seed):
    while True:
        p, q = r.randint(1, 30), r.randint(2, 30)
        if math.gcd(p, q) == 1 and not (is_sq(p) and is_sq(q)):
            break
    return out(kind, seed, "求 %s 的值，四捨五入到小數第四位。" % L(RT(FR(p, q))), "number", sqrt_round(p, q, 4),
               {"numerator": p, "denominator": q},
               ["%d/%d 不是有理數的平方，所以 sqrt(%d/%d) 是無理數。" % (p, q, p, q), "計算 %d ÷ %d 後開平方，四捨五入到小數第四位。" % (p, q)])


def k_b05c(r, kind, seed):
    n = nonsq(r, 2, 200)
    d = r.randint(2, 9)
    return out(kind, seed, "求 %s 的值，四捨五入到小數第四位。" % L(FR(RT(n), d)), "number", sqrt_round(n, 1, 4, d),
               {"n": n, "d": d},
               ["先求 sqrt(%d) 的高精度近似值。" % n, "再除以 %d，最後四捨五入到小數第四位。" % d])


def k_b06a(r, kind, seed):
    n = r.randint(2, 99)
    return out(kind, seed, "求 %d 的所有平方根。" % n, "root_pair", "±" + rad_str(n), {"n": n},
               ["正數有兩個互為相反數的平方根。", "sqrt(%d) = %s，所以平方根為 ±%s。" % (n, rad_str(n), rad_str(n))])


def k_b06b(r, kind, seed):
    e = r.choice([1, 2])
    while True:
        m = r.randint(2, 30) if e == 1 else r.randint(11, 60)
        if m % 10 != 0:
            break
    v = dstr(m * m, 2 * e)
    return out(kind, seed, "求 %s 的所有平方根。" % v, "root_pair", "±" + dstr(m, e), {"n_decimal": v},
               ["%s = %s²。" % (v, dstr(m, e)), "所以平方根為 ±%s。" % dstr(m, e)])


def k_b06c(r, kind, seed):
    while True:
        q = r.randint(2, 6)
        p = r.randint(q + 1, 4 * q)
        if math.gcd(p, q) == 1:
            break
    w, rem = divmod(p * p, q * q)
    tex = "%d\\frac{%d}{%d}" % (w, rem, q * q)
    return out(kind, seed, "求 %s 的所有平方根。" % L(tex), "root_pair", "±%d/%d" % (p, q),
               {"whole": w, "numerator": rem, "denominator": q * q},
               ["化成假分數：%d/%d。" % (p * p, q * q), "分子 %d = %d²，分母 %d = %d²。" % (p * p, p, q * q, q), "所以平方根為 ±%d/%d。" % (p, q)])


def k_b07a(r, kind, seed):
    while True:
        m = r.randint(2, 19)
        if m != 10:
            break
    d, D = dstr(m, 1), dstr(m * m, 2)
    pool = [("%s 是 %s 的一個平方根。" % (L("-" + d), L(D)), True),
            ("%s 的平方根只有 %s。" % (L(D), L(d)), False),
            ("%s 與 %s 都是 %s 的平方根。" % (L(d), L("-" + d), L(D)), True),
            ("%s 與 %s 都是 %s 的平方根。" % (L(d), L("-" + d), L(d)), False)]
    c, t = r.choice(pool)
    return yn(kind, seed, c, t, {"d": d, "D": D},
              ["先計算 %s² = %s，(-%s)² = %s。" % (d, D, d, D), "所以 ±%s 都是 %s 的平方根，但不是 %s 的平方根。" % (d, D, d)])


def k_b07b(r, kind, seed):
    n = r.randint(2, 9)
    a = n * n
    pool = [("設 %s，則 %s 是 a 的一個平方根。" % (L("a=(-%d)^2" % n), L("-%d" % n)), True),
            ("設 %s，則 a 是 %s 的平方根。" % (L("a=(-%d)^2" % n), L("-%d" % n)), False),
            ("設 %s，則 a 是 %s 的平方根。" % (L("a=(-%d)^2" % n), L(str(n))), False),
            ("設 %s，則 %s 是 a 的平方根。" % (L("a=(-%d)^2" % n), L(str(n))), True)]
    c, t = r.choice(pool)
    return yn(kind, seed, c, t, {"n": n, "a": a},
              ["a = (-%d)² = %d。" % (n, a), "%d 的平方根是 ±%d，所以 ±%d 是 a 的平方根。" % (a, n, n),
               "說「a 是 %d 或 -%d 的平方根」時方向顛倒，且負數沒有實數平方根。" % (n, n)])


def k_b07c(r, kind, seed):
    x = r.randint(2, 12)
    rad = x * x if r.random() < 0.5 else r.choice([x, 2 * x, x * x + x])
    claim = "%s 與 %s 都是 %s 的平方根。" % (L(str(x)), L("-%d" % x), L(str(rad)))
    return yn(kind, seed, claim, rad == x * x, {"x": x, "radicand": rad},
              ["檢查 %d² = %d、(-%d)² = %d。" % (x, x * x, x, x * x),
               "兩者平方都等於 %d，所以兩者是 %d 的平方根，%s。" % (x * x, x * x, "與題目所給的數相同" if rad == x * x else "與題目所給的 %d 不同" % rad)])


def k_b07d(r, kind, seed):
    N = nonsq(r, 2, 50)
    pool = [("已知 a 是 %s 的一個平方根，則 %s 也是 %s 的平方根。" % (L(str(N)), L("-a"), L(str(N))), True),
            ("在實數範圍內，%s 的兩個平方根是 a 與 %s。" % (L("-%d" % N), L("-a")), False),
            ("設 a 是 0 的平方根，則 a 與 %s 是兩個不同的實數。" % L("-a"), False),
            ("若 a 是 %s 的平方根，則 a² 與 %s 都等於 %d。" % (L(str(N)), L("(-a)^2"), N), True)]
    c, t = r.choice(pool)
    return yn(kind, seed, c, t, {"N": N},
              ["正數 N 的平方根 a 滿足 a² = N，而 (-a)² = a² = N。", "負數沒有實數平方根；0 的平方根只有 0，a = -a = 0。"])


def k_b07e(r, kind, seed):
    n = r.randint(2, 9)
    if r.random() < 0.25:
        pool = [("%s 與 %s 的值相等。" % (L("-%d^2" % n), L("(-%d)^2" % n)), False),
                ("%s 與 %s 的值相等。" % (L("(-%d)^2" % n), L("%d^2" % n)), True)]
        c, t = r.choice(pool)
        g = {"n": n}
    else:
        form, val = r.choice([("-%d^2" % n, -n * n), ("(-%d)^2" % n, n * n)])
        cl = r.choice([n * n, -n * n])
        c, t = "%s。" % L("%s=%d" % (form, cl)), cl == val
        g = {"n": n, "expression": form, "claimed_value": cl}
    return yn(kind, seed, c, t, g,
              ["-%d² 是先算 %d² 再取相反數，等於 %d。" % (n, n, -n * n), "(-%d)² 是 -%d 自乘，等於 %d。" % (n, n, n * n)])


def k_b07f(r, kind, seed):
    n = nonsq(r, 2, 30)
    rad = r.choice([n, n, n * n, -n])
    claim = "%s 是 %s 的一個平方根。" % (L(RT(n)), L(str(rad)))
    return yn(kind, seed, claim, rad == n, {"n": n, "radicand": rad},
              ["(sqrt(%d))² = %d。" % (n, n), "只有當所給的數等於 %d 時，sqrt(%d) 才是它的平方根。" % (n, n)])


def k_b08(r, kind, seed):
    while True:
        a, x, k = r.randint(2, 5), r.randint(1, 12), r.randint(2, 9)
        c = k * k - a * x
        if c != 0:
            break
    e = lin(a, 0, c, "x")
    return out(kind, seed, "若 %s，求 x 的值。" % L("-" + RT(e) + "=-%d" % k), "number", str(x),
               {"a": a, "c": c, "k": k},
               ["兩邊同乘 -1：sqrt(%s) = %d。" % (e, k), "平方：%s = %d。" % (e, k * k),
                "解得 x = %d。" % x, "檢查：%s = %d，sqrt = %d，-%d 與右邊相符。" % (e, k * k, k, k)])


# ---------------------------------------------------------------- 21_m
def k_m01a(r, kind, seed):
    n = nonsq(r, 2, 150)
    lo = math.isqrt(n)
    return out(kind, seed, "填入相鄰的兩個整數：____ < %s < ____" % L(RT(n)), "multi_field",
               {"lower": str(lo), "upper": str(lo + 1)}, {"n": n},
               ["%d² = %d < %d < %d² = %d。" % (lo, lo * lo, n, lo + 1, (lo + 1) ** 2), "所以 %d < sqrt(%d) < %d。" % (lo, n, lo + 1)],
               fields=[{"key": "lower", "label": "下界整數", "mode": "number"},
                       {"key": "upper", "label": "上界整數", "mode": "number"}])


def k_m01b(r, kind, seed):
    n = nonsq(r, 2, 150)
    lo = math.isqrt(n)
    return out(kind, seed, "填入相鄰的兩個整數：____ < %s < ____" % L("-" + RT(n)), "multi_field",
               {"lower": str(-lo - 1), "upper": str(-lo)}, {"n": n},
               ["先知 %d < sqrt(%d) < %d。" % (lo, n, lo + 1), "各乘 -1，不等號方向反轉：-%d < -sqrt(%d) < -%d。" % (lo + 1, n, lo)],
               fields=[{"key": "lower", "label": "下界整數", "mode": "number"},
                       {"key": "upper", "label": "上界整數", "mode": "number"}])


def k_m02(r, kind, seed):
    while True:
        a, b = r.randint(-4, 8), r.randint(-4, 8)
        p1, q1, p2, q2, p3, q3 = [r.choice([-3, -2, -1, 1, 2, 3, 4]) for _ in range(6)]
        if p1 * q2 - p2 * q1 == 0:
            continue
        s1, s2 = r.randint(2, 6), r.randint(2, 6)
        c1 = s1 * s1 - (p1 * a + q1 * b)
        c2 = s2 * s2 - (p2 * a + q2 * b)
        c3 = r.randint(-8, 8)
        R = p3 * a + q3 * b + c3
        if abs(c1) > 15 or abs(c2) > 15 or R < 2 or R in (s1 * s1, s2 * s2):
            continue
        if (p3, q3) in ((p1, q1), (p2, q2)):
            continue
        break
    g1, g2 = s1 * r.choice([-1, 1]), s2 * r.choice([-1, 1])
    e1, e2, e3 = lin(p1, q1, c1), lin(p2, q2, c2), lin(p3, q3, c3)
    stem = "已知 %s 的一個平方根是 %d，%s 的一個平方根是 %d，求 %s 的所有平方根。" % (L(e1), g1, L(e2), g2, L(e3))
    steps = ["平方根的平方等於原數：%s = %d，%s = %d。" % (e1, s1 * s1, e2, s2 * s2),
             "解聯立方程組得 a = %d，b = %d。" % (a, b),
             "代入 %s 得 %d。" % (e3, R), "%d 的平方根為 ±%s。" % (R, rad_str(R))]
    return out(kind, seed, stem, "root_pair", "±" + rad_str(R),
               {"expr1": {"coef_a": p1, "coef_b": q1, "const": c1, "given_root": g1},
                "expr2": {"coef_a": p2, "coef_b": q2, "const": c2, "given_root": g2},
                "expr3": {"coef_a": p3, "coef_b": q3, "const": c3}, "solution": {"a": a, "b": b}, "radicand": R},
               steps)


# ---------------------------------------------------------------- ch2
def k_c01(r, kind, seed):
    b = r.randint(2, 9)
    a = b * b
    pool = [("若 %s（a、b 為實數），則 a 是 b 的平方根。" % L("a=b^2"), False),
            ("若 %s（a、b 為實數），則 b 是 a 的平方根。" % L("a=b^2"), True),
            ("因為 %s，所以 %d 是 %d 的平方根。" % (L("%d=%d^2" % (a, b)), a, b), False),
            ("因為 %s，所以 %d 是 %d 的平方根。" % (L("%d=%d^2" % (a, b)), b, a), True)]
    c, t = r.choice(pool)
    return yn(kind, seed, c, t, {"a": a, "b": b},
              ["x 是 y 的平方根代表 x² = y。", "a = b² 代表 b 是 a 的平方根；反過來說 a 是 b 的平方根需要 a² = b，例如 b=2, a=4 時 16 ≠ 2。"])


def k_c02(r, kind, seed):
    pool = [("任何實數都有兩個互為相反數的實數平方根。", False),
            ("任何正數都有兩個互為相反數的實數平方根。", True),
            ("任何非負數都有兩個互為相反數的實數平方根。", False),
            ("任何負數都有兩個互為相反數的實數平方根。", False)]
    c, t = r.choice(pool)
    return yn(kind, seed, c, t, {}, ["正數有兩個互為相反數的實數平方根。", "0 只有一個平方根 0，負數在實數中沒有平方根。"])


def k_c03(r, kind, seed):
    pool = [("0 的平方根只有一個，就是 0。", True), ("0 沒有平方根。", False), ("0 有兩個不同的平方根。", False)]
    c, t = r.choice(pool)
    return yn(kind, seed, c, t, {}, ["x² = 0 只有 x = 0 一個解。", "所以 0 的平方根只有 0。"])


def k_c04(r, kind, seed):
    n = r.randint(2, 12)
    pool = [("正數的平方根都是正數。", False),
            ("正數有一個正的平方根與一個負的平方根。", True),
            ("%d 的平方根只有 %d。" % (n * n, n), False),
            ("%d 的平方根是 %s。" % (n * n, L("\\pm %d" % n)), True)]
    c, t = r.choice(pool)
    return yn(kind, seed, c, t, {"n": n}, ["正數 k 的平方根有兩個，分別是 sqrt(k) 與 -sqrt(k)。", "例如 %d 的平方根是 ±%d。" % (n * n, n)])


def k_c05(r, kind, seed):
    n = r.randint(2, 20)
    f, v = r.choice([("(-%s)^2" % RT(n), n), ("-(%s)^2" % RT(n), -n)])
    cl = r.choice([n, -n])
    claim = "%s。" % L("%s=%d" % (f, cl))
    return yn(kind, seed, claim, cl == v, {"n": n, "expression": f, "claimed_value": cl},
              ["(-sqrt(%d))² 是負數自乘，結果為 %d。" % (n, n), "-(sqrt(%d))² 是先平方得 %d，再取相反數為 %d。" % (n, n, -n)])


def k_c06(r, kind, seed):
    k = r.randint(2, 12)
    f, v = r.choice([(RT("(-%d)^2" % k), k), ("-" + RT("(-%d)^2" % k), -k)])
    cl = r.choice([k, -k])
    claim = "%s。" % L("%s=%d" % (f, cl))
    return yn(kind, seed, claim, cl == v, {"k": k, "expression": f, "claimed_value": cl},
              ["(-%d)² = %d。" % (k, k * k), "sqrt(%d) = %d（主平方根為正）。" % (k * k, k), "前面若有負號，結果為 %d。" % -k])


def k_c07(r, kind, seed):
    x = r.randint(4, 9)
    y = r.randint(2, x - 1)
    pool = [("若 %s，則 %s。" % (L("a^2>b^2"), L("a>b")), False),
            ("若 %s，則 %s。" % (L("a>b>0"), L("a^2>b^2")), True),
            ("若 %s，則 %s。" % (L("a^2>b^2"), L("|a|>|b|")), True),
            ("若 %s，則 %s。" % (L("a>b"), L("a^2>b^2")), False),
            ("因為 %s，所以 %s。" % (L("(-%d)^2>%d^2" % (x, y)), L("-%d>%d" % (x, y))), False)]
    c, t = r.choice(pool)
    return yn(kind, seed, c, t, {"x": x, "y": y},
              ["平方會使負號消失，所以平方的大小只反映絕對值大小。", "例如 (-5)² > 3² 但 -5 < 3；兩個正數才可由平方大小推回原來的大小。"])


def _u01_pool(N):
    return [a for a in range(1, N + 9) if not (N - a > 0 and is_sq(N - a))]


def k_u01(r, kind, seed):
    N = r.randint(30, 90)
    k = r.randint(1, math.isqrt(N - 1))
    correct = N - k * k
    pool = [a for a in _u01_pool(N) if a != correct]
    dist = r.sample(pool, 3)
    vals = [correct] + dist
    r.shuffle(vals)
    labels = "ABCD"
    ch = [{"label": labels[i], "text": L("a=%d" % vals[i])} for i in range(4)]
    ans = labels[vals.index(correct)]
    stem = "下列哪一個 a 的值，使 %s 為正整數？" % L(RT("%d-a" % N))
    steps = ["逐一計算 %d - a：" % N] + ["a=%d：%d-a=%d，%s。" % (v, N, N - v, "是正的完全平方數" if (N - v > 0 and is_sq(N - v)) else "不是正的完全平方數") for v in vals]
    return out(kind, seed, stem, "single_choice", ans, {"N": N, "options": [{"label": labels[i], "a": vals[i], "radicand": N - vals[i]} for i in range(4)]},
               steps, choices=ch)


def k_u02(r, kind, seed):
    n = r.randint(2, 12)
    tp = [L("%d" % (n * n)) + " 的平方根是 " + L("\\pm %d" % n) + "。",
          "0 的平方根是 0。",
          L(RT(n * n) + "=%d" % n) + "。",
          L("-%d" % n) + " 是 " + L(str(n * n)) + " 的一個平方根。",
          L("-" + RT(n * n) + "=-%d" % n) + "。"]
    fp = [L(str(n * n)) + " 的平方根是 " + L(str(n)) + "。",
          L("-%d" % (n * n)) + " 的平方根是 " + L("\\pm %d" % n) + "。",
          L(RT(n * n) + "=\\pm %d" % n) + "。",
          "0 有兩個不同的平方根。",
          L(RT("(-%d)^2" % n) + "=-%d" % n) + "。",
          L("-%d" % n) + " 是 " + L(str(n)) + " 的一個平方根。"]
    items = [(r.choice(tp), True)] + [(t, False) for t in r.sample(fp, 3)]
    r.shuffle(items)
    labels = "ABCD"
    ch = [{"label": labels[i], "text": items[i][0]} for i in range(4)]
    ans = labels[[i for i in range(4) if items[i][1]][0]]
    return out(kind, seed, "下列哪一個敘述是正確的？", "single_choice", ans,
               {"n": n, "options": [{"label": labels[i], "claim": items[i][0], "truth": items[i][1]} for i in range(4)]},
               ["逐項檢查：平方根 x 要滿足 x² 等於原數。", "正數有兩個平方根，sqrt 符號只表示非負的那個；負數沒有實數平方根；0 的平方根只有 0。",
                "只有選項 %s 完全正確。" % ans], choices=ch)


def k_k01(r, kind, seed):
    while True:
        a, p, s = r.randint(1, 15), r.randint(2, 5), r.randint(3, 9)
        c = s * s - p * a
        if c != 0 and abs(c) <= 30:
            break
    k = r.randint(2, 12)
    g = -s if r.random() < 0.5 else s
    e = lin(p, 0, c)
    stem = "已知 %s 的一個平方根是 %d，且 b 是 %d 的負平方根，求 %s 的值。" % (L(e), g, k * k, L("a+b"))
    return out(kind, seed, stem, "number", str(a - k),
               {"expr": {"coef_a": p, "const": c, "given_root": g}, "perfect_square": k * k, "a": a, "b": -k},
               ["%s = %d² = %d，解得 a = %d。" % (e, s, s * s, a), "b 是 %d 的負平方根，b = -%d。" % (k * k, k), "a + b = %d + (%d) = %d。" % (a, -k, a - k)])


def k_k03(r, kind, seed):
    N = r.randint(20, 80)
    vals = sorted(N - k * k for k in range(1, math.isqrt(N - 1) + 1))
    return out(kind, seed, "求所有正整數 a，使 %s 為正整數。（寫出所有 a 的值）" % L(RT("%d-a" % N)), "set", vals, {"N": N},
               ["令 %d - a = k²，其中 k 為正整數，則 a = %d - k²。" % (N, N), "a 為正整數需要 k² < %d，所以 k = 1, 2, …, %d。" % (N, math.isqrt(N - 1)),
                "a 的值為 %s。" % "、".join(map(str, vals)), "k = 0 對應 a = %d，此時 sqrt 為 0，不是正整數，故不取。" % N])


def k_k04(r, kind, seed):
    cands = []
    for k in range(2, 6):
        for m in range(2, 13):
            v2 = k * k * m
            if is_sq(v2):
                continue
            n = math.isqrt(v2)
            with localcontext() as c:
                c.prec = 50
                fr = float(Decimal(v2).sqrt() - n)
            if 0.1 <= fr <= 0.9:
                cands.append((k, m, n, fr))
    k, m, n, fr = r.choice(cands)
    x0, x1 = 100, 540
    px = round(x0 + (x1 - x0) * fr, 1)
    body = (ln(40, 90, 600, 90, 3) + ln(x0, 70, x0, 110) + ln(x1, 70, x1, 110)
            + "<circle cx='%s' cy='90' r='8' fill='black'/>" % px
            + tx(x0, 140, "a") + tx(x1, 140, "a+1") + tx(px, 55, "P"))
    stem = "數線上的點 P 表示 %s，且 P 位於相鄰整數 a 與 a+1 之間（見圖）。求整數 a。" % L("%d%s" % (k, RT(m)))
    steps = ["%d√%d = sqrt(%d)。" % (k, m, k * k * m),
             "%d² = %d < %d < %d² = %d。" % (n, n * n, k * k * m, n + 1, (n + 1) ** 2),
             "所以 %d < %d√%d < %d，a = %d。" % (n, k, m, n + 1, n)]
    return out(kind, seed, stem, "number", str(n),
               {"k": k, "m": m, "value_P": "%d*sqrt(%d)" % (k, m),
                "number_line": {"tick_a_x": x0, "tick_a_plus_1_x": x1, "P_x": px, "y": 90,
                                "P_fraction_between_ticks": round(fr, 6)}},
               steps, diagram=[svg(640, 170, body)])


_KINDS = {
    "21_b01": k_b01, "21_b02a": k_b02a, "21_b02b": k_b02b, "21_b03a": k_b03a,
    "21_b03b": k_b03b, "21_b03c": k_b03c, "21_b03d": k_b03d, "21_b04": k_b04,
    "21_b05a": k_b05a, "21_b05b": k_b05b, "21_b05c": k_b05c, "21_b06a": k_b06a,
    "21_b06b": k_b06b, "21_b06c": k_b06c, "21_b07a": k_b07a, "21_b07b": k_b07b,
    "21_b07c": k_b07c, "21_b07d": k_b07d, "21_b07e": k_b07e, "21_b07f": k_b07f,
    "21_b08": k_b08, "21_m01a": k_m01a, "21_m01b": k_m01b, "21_m02": k_m02,
    "ch2_c01": k_c01, "ch2_c02": k_c02, "ch2_c03": k_c03, "ch2_c04": k_c04,
    "ch2_c05": k_c05, "ch2_c06": k_c06, "ch2_c07": k_c07, "ch2_u01": k_u01,
    "ch2_u02": k_u02, "ch2_k01": k_k01, "ch2_k03": k_k03, "ch2_k04": k_k04,
}


def generate(kind, seed):
    if kind not in _KINDS:
        raise ValueError("unknown kind: " + str(kind))
    rng = random.Random(kind + str(seed))
    return _KINDS[kind](rng, kind, seed)