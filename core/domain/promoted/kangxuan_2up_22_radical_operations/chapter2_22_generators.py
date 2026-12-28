import random, math, re
from fractions import Fraction
from decimal import Decimal, Context, ROUND_HALF_UP
from math import isqrt, gcd

SQF = [2, 3, 5, 6, 7, 10, 11, 13, 14, 15]
_CTX = Context(prec=40, rounding=ROUND_HALF_UP)


def _split(n):
    a = 1
    for i in range(2, isqrt(n) + 1):
        while n % (i * i) == 0:
            n //= i * i
            a *= i
    return a, n


def nonsq(n):
    return isqrt(n) ** 2 != n


class R:
    def __init__(s, d=None):
        s.d = {k: Fraction(v) for k, v in (d or {}).items() if v != 0}

    @staticmethod
    def sq(n, c=1):
        a, b = _split(n)
        return R({b: Fraction(c) * a})

    @staticmethod
    def num(c):
        return R({1: Fraction(c)})

    def __add__(s, o):
        d = dict(s.d)
        for k, c in o.d.items():
            d[k] = d.get(k, 0) + c
        return R(d)

    def __neg__(s):
        return R({k: -c for k, c in s.d.items()})

    def __sub__(s, o):
        return s + (-o)

    def __mul__(s, o):
        out = {}
        for k1, c1 in s.d.items():
            for k2, c2 in o.d.items():
                g = gcd(k1, k2)
                k = (k1 // g) * (k2 // g)
                out[k] = out.get(k, 0) + c1 * c2 * g
        return R(out)

    def __truediv__(s, o):
        if len(o.d) == 1:
            (k, c), = o.d.items()
            return s * R({k: Fraction(1) / (c * k)})
        if len(o.d) == 2:
            (k1, c1), (k2, c2) = sorted(o.d.items())
            conj = R({k1: c1, k2: -c2})
            den = c1 * c1 * k1 - c2 * c2 * k2
            return s * conj * R.num(Fraction(1) / den)
        raise ValueError("unsupported denominator")


def eq(a, b):
    return (a - b).d == {}


def val(r):
    s = Decimal(0)
    for k, c in r.d.items():
        q = _CTX.divide(Decimal(c.numerator), Decimal(c.denominator))
        s = _CTX.add(s, _CTX.multiply(q, _CTX.sqrt(Decimal(k))))
    return s


def distinct(vals):
    for i in range(len(vals)):
        for j in range(i + 1, len(vals)):
            if abs(vals[i] - vals[j]) < Decimal("1e-9"):
                return False
    return True


def _t(m, k):
    if k == 1:
        return str(m)
    if m == 1:
        return "sqrt(%d)" % k
    return "%d*sqrt(%d)" % (m, k)


def fmt(r):
    if not r.d:
        return "0"
    D = 1
    for c in r.d.values():
        D = D * c.denominator // gcd(D, c.denominator)
    parts = [(k, int(c * D)) for k, c in sorted(r.d.items())]
    s = ""
    for i, (k, n) in enumerate(parts):
        body = _t(abs(n), k)
        if i == 0:
            s += ("-" if n < 0 else "") + body
        else:
            s += ("-" if n < 0 else "+") + body
    if D == 1:
        return s
    if len(parts) > 1:
        return "(" + s + ")/" + str(D)
    return s + "/" + str(D)


def pt(r):
    s = fmt(r) if isinstance(r, R) else str(r)
    s = re.sub(r"(\d+)\*sqrt\((\d+)\)", r"\1√\2", s)
    s = re.sub(r"sqrt\((\d+)\)", r"√\1", s)
    return s


def ok(r, rat=False):
    return bool(r.d) and (rat or any(k != 1 for k in r.d))


def S(n):
    return "\\sqrt{%s}" % n


def CT(c, n):
    return S(n) if c == 1 else "%d%s" % (c, S(n))


def FR(a, b):
    return "\\frac{%s}{%s}" % (a, b)


def M(x):
    return "\\(" + x + "\\)"


def SJ(terms):
    out = ""
    for i, (sg, b) in enumerate(terms):
        if i == 0:
            out += ("-" if sg < 0 else "") + b
        else:
            out += (" - " if sg < 0 else " + ") + b
    return out


def sp(n):
    s, t = _split(n)
    if t == 1:
        return "√%d = %d" % (n, s)
    if s == 1:
        return "√%d 已是最簡根式" % n
    return "%d = %d×%d，所以 √%d = %d√%d" % (n, s * s, t, n, s, t)


def tex_int_r(r):
    parts = []
    for k, c in sorted(r.d.items()):
        n = int(c)
        body = str(abs(n)) if k == 1 else CT(abs(n), k)
        parts.append((1 if n > 0 else -1, body))
    return SJ(parts)


def fin(kd, sd, stem, mode, ans, givens, steps, fields=None, choices=None, diagram=None):
    return dict(kind=kd, seed=sd, stem=stem, answer_mode=mode, answer=ans,
                givens=givens, reference_steps=steps, fields=fields,
                choices=choices, diagram=diagram)


# ---------------------------------------------------------------- b01
def g_b01a(g, kd, sd):
    c = g.randint(2, 6)
    a = g.randint(2, 6)
    b = g.choice(SQF)
    n = a * a * b
    ans = R.sq(n, c)
    return fin(kd, sd, "化簡 " + M(CT(c, n)) + "。", "simplest_radical", fmt(ans),
               {"coefficient": c, "radicand": n},
               ["找出根號內最大的平方因數：" + sp(n) + "。",
                "係數相乘：%d×%d = %d。" % (c, a, c * a),
                "答案：" + pt(ans) + "。"])


def g_b01b(g, kd, sd):
    while True:
        a = g.randint(2, 30)
        b = g.randint(2, 30)
        if not (nonsq(a) and nonsq(b)) or a == b:
            continue
        ans = R.sq(a) * R.sq(b)
        if ok(ans) and next(iter(ans.d.values())) > 1:
            break
    n = a * b
    return fin(kd, sd, "化簡 " + M(S(a) + "\\times" + S(b)) + "。", "simplest_radical", fmt(ans),
               {"a": a, "b": b},
               ["根號內相乘：√%d×√%d = √%d。" % (a, b, n), sp(n) + "。", "答案：" + pt(ans) + "。"])


def g_b01c(g, kd, sd):
    while True:
        a = g.randint(2, 20)
        b = g.randint(2, 20)
        if not (nonsq(a) and nonsq(b)) or a == b:
            continue
        ans = R.sq(a) / R.sq(b)
        if ok(ans) and all(c.denominator > 1 for c in ans.d.values()):
            break
    return fin(kd, sd, "化簡並將分母有理化：" + M(FR(S(a), S(b))) + "。", "simplest_radical", fmt(ans),
               {"numerator_radicand": a, "denominator_radicand": b},
               ["分子分母同乘 √%d：√%d/√%d = √%d/%d。" % (b, a, b, a * b, b),
                sp(a * b) + "，再約分。", "答案：" + pt(ans) + "。"])


def g_b01d(g, kd, sd):
    while True:
        p = g.randint(2, 11)
        q = g.randint(2, 9)
        if gcd(p, q) != 1 or p == q:
            continue
        if g.random() < 0.5:
            dv = g.randint(2, 5)
            dtex = str(dv)
            dr = R.num(dv)
            dt = "int"
        else:
            dv = g.choice([2, 3, 5, 6])
            dtex = S(dv)
            dr = R.sq(dv)
            dt = "sqrt"
        ans = R.sq(p * q) * R.num(Fraction(1, q)) / dr
        if ok(ans):
            break
    return fin(kd, sd, "化簡 " + M(S(FR(p, q)) + "\\div" + dtex) + "。", "simplest_radical", fmt(ans),
               {"p": p, "q": q, "divisor_type": dt, "divisor": dv},
               ["先化簡根號內分數：√(%d/%d) = √%d/%d。" % (p, q, p * q, q),
                "除以一個數等於乘以它的倒數，並將分母有理化。",
                "答案：" + pt(ans) + "。"])


# ---------------------------------------------------------------- b02
def g_b02(g, kd, sd):
    while True:
        b = g.choice(SQF)
        t = g.randint(1, 4)
        if t == 1:
            c = g.randint(2, 5)
            tex = CT(c, b)
            v = R.sq(b, c)
        elif t == 2:
            c = g.randint(1, 5)
            d = g.randint(2, 6)
            if gcd(c, d) != 1:
                continue
            tex = FR(CT(c, b), d)
            v = R.sq(b, Fraction(c, d))
        elif t == 3:
            a = g.randint(1, 6)
            c = g.randint(2, 5)
            tex = "%d + %s" % (a, CT(c, b))
            v = R.num(a) + R.sq(b, c)
        else:
            a = g.randint(2, 6)
            c = g.randint(1, 3)
            tex = "%d - %s" % (a, CT(c, b))
            v = R.num(a) - R.sq(b, c)
        opts = [dict(tex=tex, v=v, simplest=True, typ="simplest",
                     reason="根號內不含平方因數、分母沒有根號、也沒有可合併的同類方根，已是最簡。")]
        for typ in g.sample(["sq", "den", "fr", "like"], 3):
            if typ == "sq":
                a = g.randint(2, 5)
                b2 = g.choice(SQF)
                n = a * a * b2
                opts.append(dict(tex=S(n), v=R.sq(n), simplest=False, typ=typ,
                                 reason="根號內 %d 含平方因數 %d，還能化簡。" % (n, a * a)))
            elif typ == "den":
                c = g.randint(1, 6)
                b2 = g.choice(SQF)
                opts.append(dict(tex=FR(c, S(b2)), v=R.num(c) / R.sq(b2), simplest=False, typ=typ,
                                 reason="分母含根號，需要有理化。"))
            elif typ == "fr":
                q = g.randint(2, 9)
                ps = [x for x in range(1, 8) if gcd(x, q) == 1 and x != q]
                p = g.choice(ps)
                opts.append(dict(tex=S(FR(p, q)), v=R.sq(p * q) * R.num(Fraction(1, q)),
                                 simplest=False, typ=typ, reason="根號內是分數，需化成分母有理的形式。"))
            else:
                c1 = g.randint(1, 4)
                c2 = g.randint(1, 4)
                b2 = g.choice(SQF)
                opts.append(dict(tex=CT(c1, b2) + " + " + CT(c2, b2), v=R.sq(b2, c1 + c2),
                                 simplest=False, typ=typ, reason="同類方根尚未合併。"))
        if not distinct([val(o["v"]) for o in opts]):
            continue
        break
    g.shuffle(opts)
    L = "ABCD"
    idx = [i for i, o in enumerate(opts) if o["simplest"]][0]
    choices = [{"label": L[i], "text": M(o["tex"])} for i, o in enumerate(opts)]
    givens = {"options": [{"label": L[i], "latex": o["tex"], "type": o["typ"],
                           "exact_value": fmt(o["v"]), "is_simplest_radical": o["simplest"]}
                          for i, o in enumerate(opts)]}
    steps = ["最簡根式的條件：根號內為不含平方因數的正整數、分母不含根號、同類方根需合併。"]
    for i, o in enumerate(opts):
        steps.append("(%s) %s" % (L[i], o["reason"]))
    steps.append("所以答案是 (%s)。" % L[idx])
    return fin(kd, sd, "下列哪一個式子已經是最簡根式？", "single_choice", L[idx], givens, steps, choices=choices)


# ---------------------------------------------------------------- b03
def g_b03a(g, kd, sd):
    a = g.randint(2, 9)
    b = g.choice(SQF)
    n = a * a * b
    ans = R.sq(n)
    return fin(kd, sd, "化簡 " + M(S(n)) + "。", "simplest_radical", fmt(ans),
               {"radicand": n}, [sp(n) + "。", "答案：" + pt(ans) + "。"])


def g_b03b(g, kd, sd):
    while True:
        x = g.randint(1, 4)
        y = g.randint(1, 4)
        p = g.choice(SQF)
        q = g.choice(SQF)
        if x == 1 and y == 1:
            continue
        a = x * x * p
        b = y * y * q
        ans = R.sq(a) * R.sq(b)
        if ok(ans):
            break
    return fin(kd, sd, "化簡 " + M(S(a) + "\\times" + S(b)) + "。", "simplest_radical", fmt(ans),
               {"a": a, "b": b},
               ["先各自化簡：" + sp(a) + "；" + sp(b) + "。",
                "係數相乘、根號內相乘後再化簡。", "答案：" + pt(ans) + "。"])


def g_b03c(g, kd, sd):
    while True:
        a, b = g.sample(SQF, 2)
        c = g.randint(1, 4)
        if g.random() < 0.5:
            typ = "product"
            ans = -(R.sq(a, c) * R.sq(b))
            tex = "-" + CT(c, a) + "\\times" + S(b)
        else:
            typ = "quotient"
            ans = -(R.sq(a, c) / R.sq(b))
            tex = "-" + FR(CT(c, a), S(b))
        if ok(ans):
            break
    steps = ["負號保留在結果前面，先算 %s 的部分。" % ("乘積" if typ == "product" else "商"),
             "乘法：√%d×√%d = √%d 再化簡；除法需將分母有理化。" % (a, b, a * b) if typ == "product"
             else "分子分母同乘 √%d，使分母變成有理數。" % b,
             "答案：" + pt(ans) + "。"]
    return fin(kd, sd, "化簡 " + M(tex) + "。", "simplest_radical", fmt(ans),
               {"type": typ, "coefficient": c, "a": a, "b": b, "negative": True}, steps)


def g_b03d(g, kd, sd):
    while True:
        a, b, c = [g.choice([2, 3, 5, 6, 7, 8, 10, 12, 15, 18]) for _ in range(3)]
        c1, c2, c3 = g.randint(1, 4), g.randint(1, 4), g.randint(1, 3)
        s1 = g.choice([1, -1])
        s2 = g.choice([1, -1])
        if s1 == 1 and s2 == 1:
            continue
        pr = R.sq(a, s1 * c1) * R.sq(b, s2 * c2)
        ans = pr / R.sq(c, c3)
        if ok(ans):
            break
    tex = ("-" if s1 < 0 else "") + CT(c1, a) + "\\times(" + ("-" if s2 < 0 else "") + CT(c2, b) + ")\\div(" + CT(c3, c) + ")"
    return fin(kd, sd, "化簡 " + M(tex) + "（由左而右計算）。", "simplest_radical", fmt(ans),
               {"c1": s1 * c1, "a": a, "c2": s2 * c2, "b": b, "c3": c3, "c": c},
               ["先算乘法：" + pt(pr) + "。", "再除以 %s√%d，等於乘以倒數並有理化。" % (c3 if c3 > 1 else "", c),
                "答案：" + pt(ans) + "。"])


def g_b03e(g, kd, sd):
    while True:
        a = g.randint(1, 3)
        b = g.choice(SQF)
        n = a * a * b
        d = g.randint(1, 4)
        c = g.randint(1, 9)
        ans = R.num(c) / R.sq(n, d)
        if ok(ans):
            break
    return fin(kd, sd, "將分母有理化並化簡：" + M(FR(c, CT(d, n))) + "。", "simplest_radical", fmt(ans),
               {"numerator": c, "denominator_coefficient": d, "denominator_radicand": n},
               ["先化簡分母：" + sp(n) + "。", "分子分母同乘 √%d。" % b, "約分後得 " + pt(ans) + "。"])


def g_b03f(g, kd, sd):
    while True:
        p = g.randint(1, 13)
        q = g.randint(2, 30)
        if gcd(p, q) != 1 or not nonsq(p * q):
            continue
        break
    ans = R.sq(p * q) * R.num(Fraction(1, q))
    return fin(kd, sd, "化簡 " + M(S(FR(p, q))) + "，並將分母有理化。", "simplest_radical", fmt(ans),
               {"p": p, "q": q},
               ["√(%d/%d) = √%d/√%d，分子分母同乘 √%d 得 √%d/%d。" % (p, q, p, q, q, p * q, q),
                sp(p * q) + "。", "答案：" + pt(ans) + "。"])


# ---------------------------------------------------------------- b04
def g_b04(g, kd, sd):
    while True:
        a = g.randint(2, 5)
        b = g.choice(SQF)
        n = a * a * b
        ks = g.sample([k for k in SQF if k != b], 3)
        opts = []
        for key, corr in [(b, True)] + [(k, False) for k in ks]:
            x = g.randint(1, 4)
            c = g.randint(1, 3)
            opts.append(dict(c=c, rad=x * x * key, key=key, correct=corr))
        vals = [val(R.sq(o["rad"], o["c"])) for o in opts]
        if not distinct(vals + [val(R.sq(n))]):
            continue
        break
    g.shuffle(opts)
    L = "ABCD"
    idx = [i for i, o in enumerate(opts) if o["correct"]][0]
    choices = [{"label": L[i], "text": M(CT(o["c"], o["rad"]))} for i, o in enumerate(opts)]
    givens = {"given_radicand": n,
              "options": [{"label": L[i], "coefficient": o["c"], "radicand": o["rad"],
                           "squarefree_radicand_after_simplification": o["key"],
                           "same_type_as_given": o["correct"]} for i, o in enumerate(opts)]}
    steps = ["先化簡題目：" + sp(n) + "，所以最簡根號內是 %d。" % b]
    for i, o in enumerate(opts):
        s = R.sq(o["rad"], o["c"])
        steps.append("(%s) %s√%d 化簡後為 %s，根號內是 %d。" % (L[i], o["c"] if o["c"] > 1 else "", o["rad"], pt(s), o["key"]))
    steps.append("只有 (%s) 的根號內也是 %d，答案為 (%s)。" % (L[idx], b, L[idx]))
    return fin(kd, sd, "下列哪一個根式化簡後，根號內的數與 " + M(S(n)) + " 化簡後相同（為同類方根）？",
               "single_choice", L[idx], givens, steps, choices=choices)


# ---------------------------------------------------------------- b05 / k02a
def g_b05a(g, kd, sd, single=False):
    while True:
        if single:
            b1 = g.choice(SQF[:6])
            b2 = b1
        else:
            b1, b2 = g.sample(SQF[:6], 2)
        n = g.randint(3, 4)
        bs = [b1, b1] + [g.choice([b1, b2]) for _ in range(n - 2)]
        if not single and b2 not in bs:
            bs[-1] = b2
        g.shuffle(bs)
        ts = []
        for i, b in enumerate(bs):
            a = g.randint(1, 4)
            c = g.randint(1, 3)
            sg = 1 if i == 0 else g.choice([1, -1])
            ts.append((sg, c, a, b))
        if sum(1 for t in ts if t[2] > 1) < 2:
            continue
        ans = R()
        for sg, c, a, b in ts:
            ans = ans + R.sq(a * a * b, sg * c)
        if ok(ans):
            break
    tex = SJ([(sg, CT(c, a * a * b)) for sg, c, a, b in ts])
    steps = ["先把每一項化簡："]
    for sg, c, a, b in ts:
        steps.append("%s%s√%d = %s%d√%d" % ("-" if sg < 0 else "+", c if c > 1 else "", a * a * b, "-" if sg < 0 else "+", c * a, b))
    steps.append("合併同類方根的係數，得 " + pt(ans) + "。")
    return fin(kd, sd, "計算並化為最簡根式：" + M(tex) + "。", "simplest_radical", fmt(ans),
               {"terms": [{"sign": sg, "coefficient": c, "radicand": a * a * b} for sg, c, a, b in ts]}, steps)


def g_b05b(g, kd, sd):
    while True:
        b1, b2 = g.sample([2, 3, 5, 6, 7], 2)
        n = g.randint(2, 3)
        ts = []
        for i in range(n):
            b = b1 if i < 2 else g.choice([b1, b2])
            a = g.randint(1, 3)
            typ = "A" if i == 0 else g.choice("AB")
            c = g.randint(1, 9) if typ == "A" else g.randint(1, 4)
            sg = 1 if i == 0 else g.choice([1, -1])
            ts.append((sg, typ, c, a * a * b))
        ans = R()
        for sg, typ, c, rad in ts:
            v = R.num(c) / R.sq(rad) if typ == "A" else R.sq(rad, c)
            ans = ans + R.num(sg) * v
        if ok(ans):
            break
    parts = []
    steps = []
    for sg, typ, c, rad in ts:
        if typ == "A":
            parts.append((sg, FR(c, S(rad))))
            steps.append("分母有理化：%d/√%d = %s。" % (c, rad, pt(R.num(c) / R.sq(rad))))
        else:
            parts.append((sg, CT(c, rad)))
            steps.append("化簡：%s√%d = %s。" % (c if c > 1 else "", rad, pt(R.sq(rad, c))))
    steps.append("合併同類方根：" + pt(ans) + "。")
    return fin(kd, sd, "計算並化為最簡根式：" + M(SJ(parts)) + "。", "simplest_radical", fmt(ans),
               {"terms": [{"sign": sg, "type": "fraction_over_radical" if t == "A" else "coefficient_radical",
                           "coefficient": c, "radicand": rad} for sg, t, c, rad in ts]}, steps)


def g_b05c(g, kd, sd):
    while True:
        p, q = g.sample([2, 3, 5, 6, 7, 10], 2)
        a1, a2 = g.randint(1, 3), g.randint(1, 3)
        c1, c2 = g.randint(1, 3), g.randint(1, 3)
        s = g.choice([1, -1])
        r1, r2 = a1 * a1 * p, a2 * a2 * q
        rd = g.choice([2, 3, 5, 6, 7]) * g.choice([1, 1, 4])
        ans = (R.sq(r1, c1) + R.num(s) * R.sq(r2, c2)) / R.sq(rd)
        if ok(ans):
            break
    tex = "(" + SJ([(1, CT(c1, r1)), (s, CT(c2, r2))]) + ")\\div" + S(rd)
    return fin(kd, sd, "化簡 " + M(tex) + "。", "simplest_radical", fmt(ans),
               {"term1": {"coefficient": c1, "radicand": r1}, "term2": {"sign": s, "coefficient": c2, "radicand": r2},
                "divisor_radicand": rd},
               ["括號內先化簡：" + pt(R.sq(r1, c1)) + " 與 " + pt(R.sq(r2, c2)) + "。",
                "每一項都除以 √%d，並將分母有理化。" % rd, "答案：" + pt(ans) + "。"])


def _binom(g, kind):
    if kind == "rr":
        while True:
            m1 = g.choice([2, 3, 5, 6, 7, 8, 12, 18, 20])
            m2 = g.choice([2, 3, 5, 6, 7, 8, 12, 18, 20])
            if _split(m1)[1] != _split(m2)[1]:
                break
        c1, c2 = g.randint(1, 3), g.randint(1, 3)
        return [(1, CT(c1, m1), R.sq(m1, c1)), (g.choice([1, -1]), CT(c2, m2), R.sq(m2, c2))]
    m = g.choice([2, 3, 5, 6, 7, 8, 12])
    c = g.randint(1, 3)
    k = g.randint(1, 6)
    sg = g.choice([1, -1])
    if g.random() < 0.5:
        return [(1, CT(c, m), R.sq(m, c)), (sg, str(k), R.num(k))]
    return [(1, str(k), R.num(k)), (sg, CT(c, m), R.sq(m, c))]


def _bval(t):
    r = R()
    for sg, _, v in t:
        r = r + R.num(sg) * v
    return r


def _expand_steps(t1, t2):
    items = []
    for s1, _, v1 in t1:
        for s2, _, v2 in t2:
            pr = v1 * v2
            a = ("-" if s1 < 0 else "") + pt(v1)
            b = ("-" if s2 < 0 else "") + pt(v2)
            c = ("-" if s1 * s2 < 0 else "") + pt(pr)
            items.append("(%s)×(%s) = %s" % (a, b, c))
    return "分配律展開四項：" + "；".join(items) + "。"


def g_b05d(g, kd, sd, ri_only=False):
    while True:
        k1 = "ri" if ri_only else g.choice(["rr", "ri"])
        k2 = "ri" if ri_only else g.choice(["rr", "ri"])
        t1 = _binom(g, k1)
        t2 = _binom(g, k2)
        ans = _bval(t1) * _bval(t2)
        if ok(ans):
            break
    tex = "(" + SJ([(s, t) for s, t, _ in t1]) + ")(" + SJ([(s, t) for s, t, _ in t2]) + ")"
    gv = {"factor1": [{"sign": s, "latex": t, "exact": fmt(v)} for s, t, v in t1],
          "factor2": [{"sign": s, "latex": t, "exact": fmt(v)} for s, t, v in t2]}
    return fin(kd, sd, "展開並化為最簡根式：" + M(tex) + "。", "simplest_radical", fmt(ans), gv,
               [_expand_steps(t1, t2), "合併同類項（有理數與同類方根分別相加）。", "答案：" + pt(ans) + "。"])


# ---------------------------------------------------------------- b06
def g_b06a(g, kd, sd):
    while True:
        if g.random() < 0.5:
            m1, m2 = g.sample([2, 3, 5, 6, 7, 10], 2)
            c1, c2 = g.randint(1, 4), g.randint(1, 4)
            u, v = R.sq(m1, c1), R.sq(m2, c2)
            ut, vt = CT(c1, m1), CT(c2, m2)
        else:
            m = g.choice([2, 3, 5, 6, 7, 10, 11])
            c = g.randint(1, 4)
            k = g.randint(1, 7)
            u, v = R.sq(m, c), R.num(k)
            ut, vt = CT(c, m), str(k)
            if g.random() < 0.5:
                u, v, ut, vt = v, u, vt, ut
        ans = (u + v) * (u - v)
        if ans.d:
            break
    if g.random() < 0.5:
        tex = "(" + ut + " + " + vt + ")(" + ut + " - " + vt + ")"
        o = "+-"
    else:
        tex = "(" + ut + " - " + vt + ")(" + ut + " + " + vt + ")"
        o = "-+"
    return fin(kd, sd, "計算 " + M(tex) + "。", "simplest_radical", fmt(ans),
               {"u_latex": ut, "v_latex": vt, "u": fmt(u), "v": fmt(v), "order": o},
               ["利用平方差公式 (a+b)(a−b) = a²−b²。", "a² = %s，b² = %s。" % (pt(u * u), pt(v * v)),
                "答案：%s − %s = %s。" % (pt(u * u), pt(v * v), pt(ans))])


def g_b06b(g, kd, sd):
    while True:
        m1 = g.choice([2, 3, 5, 6, 7])
        c1 = g.randint(1, 3)
        u = R.sq(m1, c1)
        ut = CT(c1, m1)
        if g.random() < 0.5:
            m2 = g.choice([x for x in [2, 3, 5, 6, 7, 10] if x != m1])
            c2 = g.randint(1, 3)
            v = R.sq(m2, c2)
            vt = CT(c2, m2)
        else:
            k = g.randint(1, 6)
            v = R.num(k)
            vt = str(k)
        s = g.choice([1, -1])
        base = u + R.num(s) * v
        ans = base * base
        if ok(ans):
            break
    tex = "(" + ut + (" + " if s > 0 else " - ") + vt + ")^2"
    cross = R.num(2 * s) * u * v
    return fin(kd, sd, "計算 " + M(tex) + "。", "simplest_radical", fmt(ans),
               {"u_latex": ut, "v_latex": vt, "sign": s, "u": fmt(u), "v": fmt(v)},
               ["使用 (a%sb)² = a² %s 2ab + b²。" % ("+" if s > 0 else "−", "+" if s > 0 else "−"),
                "a² = %s，b² = %s，交叉項 %s2ab = %s。" % (pt(u * u), pt(v * v), "" if s > 0 else "−", pt(cross)),
                "合併：" + pt(ans) + "。"])


# ---------------------------------------------------------------- b07
def g_b07a(g, kd, sd):
    while True:
        d = g.choice([2, 3, 5, 6, 7, 10, 11])
        k = g.choice([1, 2, 3, 4, 5, -1, -2, -3, -4])
        dd = d - k * k
        if dd == 0:
            continue
        c = abs(dd) * g.randint(1, 3) if g.random() < 0.6 else g.randint(1, 12)
        ans = R.num(c) / (R.sq(d) + R.num(k))
        if ok(ans):
            break
    den = S(d) + (" + " if k > 0 else " - ") + str(abs(k))
    conj = "√%d %s %d" % (d, "−" if k > 0 else "+", abs(k))
    return fin(kd, sd, "將分母有理化並化簡：" + M(FR(c, den)) + "。", "simplest_radical", fmt(ans),
               {"numerator": c, "radicand": d, "integer_term": k},
               ["分子分母同乘分母的共軛 %s。" % conj,
                "分母：(√%d)² − %d² = %d − %d = %d。" % (d, abs(k), d, k * k, dd),
                "答案：" + pt(ans) + "。"])


def g_b07b(g, kd, sd):
    while True:
        a = g.randint(2, 9)
        b = g.randint(1, 4)
        d = g.choice([2, 3, 5, 6, 7])
        n = g.choice([2, 3, 5, 6, 7, 8, 10, 12, 18])
        ans = R.sq(n) / (R.num(a) - R.sq(d, b))
        if ok(ans):
            break
    den = SJ([(1, str(a)), (-1, CT(b, d))])
    dd = a * a - b * b * d
    return fin(kd, sd, "將分母有理化並化簡：" + M(FR(S(n), den)) + "。", "simplest_radical", fmt(ans),
               {"numerator_radicand": n, "integer": a, "coefficient": b, "denominator_radicand": d},
               ["分子分母同乘共軛 %d + %s√%d。" % (a, b if b > 1 else "", d),
                "分母：%d² − (%s√%d)² = %d − %d = %d。" % (a, b if b > 1 else "", d, a * a, b * b * d, dd),
                "分子展開並化簡後得 " + pt(ans) + "。"])


# ---------------------------------------------------------------- m01
def _pl(c, n):
    return ("" if c == 1 else str(c)) + "\u221a" + str(n)


def _svg_m01(wv, hv, ev, lab_ab, lab_be, lab_area):
    sc = 300.0 / max(wv, hv)
    W, H, E = wv * sc, hv * sc, ev * sc
    x0, y0 = 70.0, 110.0
    ax, ay = x0, y0 + H
    bx, by = x0 + W, y0 + H
    cx, cy = x0 + W, y0
    dx, dy = x0, y0
    ex, ey = bx, by - E
    vw = int(x0 + W + 70)
    vh = int(y0 + H + 95)
    f = lambda v: "%.1f" % v

    def tx(x, y, s, anchor="start", fill="#222"):
        return '<text x="%s" y="%s" font-size="22" text-anchor="%s" fill="%s">%s</text>' % (f(x), f(y), anchor, fill, s)

    p = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" font-family="sans-serif" font-size="22">' % (vw, vh, vw, vh),
         '<rect x="0" y="0" width="%d" height="%d" fill="#ffffff"/>' % (vw, vh),
         tx(vw / 2.0, 36, "\u9762\u7a4d = " + lab_area, "middle"),
         tx(vw / 2.0, 70, "\u7c97\u7dda\u8def\u5f91\uff1aE\u2192B\u2192A\u2192D", "middle", "#c0392b"),
         '<rect x="%s" y="%s" width="%s" height="%s" fill="#f4f8fb" stroke="#333333" stroke-width="2"/>' % (f(x0), f(y0), f(W), f(H)),
         '<polyline points="%s,%s %s,%s %s,%s %s,%s" fill="none" stroke="#c0392b" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"/>' % (f(ex), f(ey), f(bx), f(by), f(ax), f(ay), f(dx), f(dy)),
         '<circle cx="%s" cy="%s" r="5" fill="#c0392b"/>' % (f(ex), f(ey)),
         tx(ax - 6, ay + 26, "A", "end"),
         tx(bx + 6, by + 26, "B", "start"),
         tx(cx + 6, cy - 8, "C", "start"),
         tx(dx - 6, dy - 8, "D", "end"),
         tx(ex + 10, ey + 7, "E", "start"),
         tx((ax + bx) / 2.0, by + 62, "AB = " + lab_ab, "middle"),
         tx(bx - 10, (ey + by) / 2.0 + 7, "BE = " + lab_be, "end"),
         '</svg>']
    return "".join(p), dict(A=[ax, ay], B=[bx, by], C=[cx, cy], D=[dx, dy], E=[ex, ey], scale=sc)


def g_m01(g, kd, sd):
    while True:
        p, q = g.sample([2, 3, 5, 6, 7], 2)
        a, c = g.randint(1, 3), g.randint(1, 3)
        w, h = R.sq(p, a), R.sq(q, c)
        wv, hv = float(val(w)), float(val(h))
        if not (0.6 <= wv / hv <= 1.7):
            continue
        eb = g.choice([p, q])
        k = g.randint(1, 3)
        e = R.sq(eb, k)
        ev = float(val(e))
        if not (0.25 * hv <= ev <= 0.75 * hv):
            continue
        Sa = w * h
        if not eq(Sa / w, h):
            continue
        ans = e + w + h
        if ok(ans):
            break
    key, coef = next(iter(Sa.d.items()))
    coef = int(coef)
    svg, pts = _svg_m01(wv, hv, ev, _pl(a, p), _pl(k, eb), _pl(coef, key))
    stem = ("長方形 ABCD 的面積為 " + M(CT(coef, key)) + " 平方單位，AB = " + M(CT(a, p)) +
            "，點 E 在 BC 上且 BE = " + M(CT(k, eb)) + "（如圖）。沿著粗線 E→B→A→D 走一趟，路徑總長為多少？")
    givens = {"area": {"coefficient": coef, "radicand": key},
              "AB": {"coefficient": a, "radicand": p},
              "BE": {"coefficient": k, "radicand": eb},
              "coordinates_exact": {"A": ["0", "0"], "B": [fmt(w), "0"], "C": [fmt(w), fmt(h)],
                                    "D": ["0", fmt(h)], "E": [fmt(w), fmt(e)]},
              "constraints": ["ABCD is a rectangle", "E lies strictly between B and C on BC",
                              "route E-B-A-D follows sides EB, BA, AD"],
              "route": ["E", "B", "A", "D"],
              "svg_coordinates": pts}
    steps = ["長方形面積 = AB × AD，所以 AD = 面積 ÷ AB。",
             "AD = %s ÷ %s = %s。" % (pt(Sa), pt(w), pt(h)),
             "路徑 = EB + BA + AD = %s + %s + %s。" % (pt(e), pt(w), pt(h)),
             "合併同類方根，答案：" + pt(ans) + "。"]
    return fin(kd, sd, stem, "simplest_radical", fmt(ans), givens, steps, diagram=[svg])


# ---------------------------------------------------------------- m02
def g_m02(g, kd, sd):
    while True:
        s = g.choice([2, 3, 5])
        a = g.randint(2, 6)
        b = g.randint(1, a - 1)
        n = a * a * s
        m = b * b * s + 1
        if m < 2 or n - m < 3:
            continue
        k0 = g.randint(3, 15)
        if k0 in (m, n, m - 1):
            continue
        single = R.sq(k0) - R.sq(k0 - 1)
        total = R.sq(n) - R.sq(m - 1)
        if fmt(single) == fmt(total):
            continue
        break
    stem = ("(1) 將 " + M(FR(1, S(k0) + "+" + S(k0 - 1))) + " 的分母有理化，化為最簡根式。\n"
            "(2) 令 " + M("a_k=" + FR(1, S("k") + "+" + S("k-1"))) + "，求 k 從 %d 連續加到 %d 的總和 " % (m, n) +
            M("a_{%d}+a_{%d}+\\cdots+a_{%d}" % (m, m + 1, n)) + "。")
    fields = [{"key": "single", "label": "(1) 有理化後的結果", "mode": "simplest_radical"},
              {"key": "sum", "label": "(2) 總和", "mode": "simplest_radical"}]
    steps = ["(1) 分子分母同乘 √%d − √%d：分母變成 %d − %d = 1。" % (k0, k0 - 1, k0, k0 - 1),
             "所以 1/(√%d+√%d) = √%d − √%d = %s。" % (k0, k0 - 1, k0, k0 - 1, pt(single)),
             "(2) 每一項 a_k = √k − √(k−1)，相加時中間項兩兩抵消。",
             "總和 = √%d − √%d = %s − %s = %s。" % (n, m - 1, pt(R.sq(n)), pt(R.sq(m - 1)), pt(total))]
    return fin(kd, sd, stem, "multi_field", {"single": fmt(single), "sum": fmt(total)},
               {"k0": k0, "sum_start": m, "sum_end": n, "term_formula": "1/(sqrt(k)+sqrt(k-1))"},
               steps, fields=fields)


# ---------------------------------------------------------------- ch2_u03
def g_u03(g, kd, sd):
    while True:
        L = "ABCD"
        if g.random() < 0.5:
            k = g.randint(3, 30)
            if not (nonsq(k) and nonsq(k - 1)):
                continue
            x = R.sq(k) + R.sq(k - 1)
            y = R.sq(k) - R.sq(k - 1)
            xt = S(k) + "+" + S(k - 1)
            yt = S(k) + "-" + S(k - 1)
            cl = [(M("xy=1") + "，所以 x、y 互為倒數", eq(x * y, R.num(1))),
                  (M("xy=-1") + "，所以 x、y 互為負倒數", eq(x * y, R.num(-1))),
                  (M("x+y=0") + "，所以 x、y 互為相反數", eq(x + y, R.num(0))),
                  (M("x=y"), eq(x, y))]
            gv = {"x": {"latex": xt, "exact": fmt(x)}, "y": {"latex": yt, "exact": fmt(y)},
                  "product": fmt(x * y), "variant": "reciprocal"}
            steps = ["xy = (√%d+√%d)(√%d−√%d) = %d − %d = 1。" % (k, k - 1, k, k - 1, k, k - 1),
                     "乘積為 1，所以 x 與 y 互為倒數。"]
        else:
            a = g.randint(1, 6)
            d = g.choice([2, 3, 5, 6, 7, 10, 11, 13])
            x = R.num(a) + R.sq(d)
            y = R.num(a) - R.sq(d)
            N = a * a - d
            Mv = a * a + d
            xt = str(a) + "+" + S(d)
            yt = str(a) + "-" + S(d)
            ypos = val(y) > 0
            cl = []
            for pv in (N, Mv):
                for sgn in (True, False):
                    truth = eq(x * y, R.num(pv)) and (ypos == sgn)
                    cl.append((M("xy=%d" % pv) + "，且 " + M("y") + (" 為正數" if sgn else " 為負數"), truth))
            gv = {"x": {"latex": xt, "exact": fmt(x)}, "y": {"latex": yt, "exact": fmt(y)},
                  "product": fmt(x * y), "y_is_positive": bool(ypos), "variant": "sign"}
            steps = ["xy = (%d+√%d)(%d−√%d) = %d − %d = %d。" % (a, d, a, d, a * a, d, N),
                     "比較 %d 與 √%d：%s，所以 y = %d−√%d 為%s。" % (a, d, "%d > √%d" % (a, d) if ypos else "%d < √%d" % (a, d), a, d, "正數" if ypos else "負數")]
        if sum(1 for _, t in cl if t) != 1:
            continue
        g.shuffle(cl)
        idx = [i for i, (_, t) in enumerate(cl) if t][0]
        break
    choices = [{"label": L[i], "text": c[0]} for i, c in enumerate(cl)]
    gv["options"] = [{"label": L[i], "claim": c[0], "is_true": c[1]} for i, c in enumerate(cl)]
    steps.append("只有 (%s) 的敘述正確。" % L[idx])
    return fin(kd, sd, "設 " + M("x=" + xt) + "，" + M("y=" + yt) + "。下列哪一個敘述正確？",
               "single_choice", L[idx], gv, steps, choices=choices)


# ---------------------------------------------------------------- ch2_k02
def g_k02b(g, kd, sd):
    while True:
        a, b, c = [g.choice([2, 3, 5, 6, 7, 8, 10, 12, 14, 15, 18, 20]) for _ in range(3)]
        c1, c3 = g.randint(1, 3), g.randint(1, 3)
        pr = R.sq(a, c1) * R.sq(b)
        ans = pr / R.sq(c, c3)
        if ok(ans):
            break
    tex = CT(c1, a) + "\\times" + S(b) + "\\div(" + CT(c3, c) + ")"
    return fin(kd, sd, "化簡 " + M(tex) + "（由左而右計算）。", "simplest_radical", fmt(ans),
               {"c1": c1, "a": a, "b": b, "c3": c3, "c": c},
               ["先乘：" + pt(pr) + "。", "再除以 %s√%d：乘以倒數並將分母有理化。" % (c3 if c3 > 1 else "", c),
                "答案：" + pt(ans) + "。"])


def g_k02d(g, kd, sd):
    while True:
        p = g.choice([2, 3, 5, 6, 7, 8, 12, 18, 20])
        sg = g.choice([1, -1])
        if g.random() < 0.5:
            q = g.choice([2, 3, 5, 6, 7, 8, 12, 18, 20])
            dparts = [(1, S(p)), (sg, S(q))]
            den = R.sq(p) + R.num(sg) * R.sq(q)
        else:
            k = g.randint(1, 5)
            dparts = [(1, S(p)), (sg, str(k))]
            den = R.sq(p) + R.num(sg * k)
        if len(den.d) != 2:
            continue
        m = g.choice([2, 3, 5, 6, 7])
        c1 = g.randint(1, 4)
        if g.random() < 0.5:
            k2 = g.randint(1, 5)
            s2 = g.choice([1, -1])
            nparts = [(1, CT(c1, m)), (s2, str(k2))]
            num = R.sq(m, c1) + R.num(s2 * k2)
        else:
            nparts = [(1, CT(c1, m))]
            num = R.sq(m, c1)
        ans = num / den
        if ok(ans):
            break
    k1, c1d = sorted(den.d.items())[0]
    return fin(kd, sd, "將分母有理化並化簡：" + M(FR(SJ(nparts), SJ(dparts))) + "。", "simplest_radical", fmt(ans),
               {"numerator": fmt(num), "denominator": fmt(den),
                "numerator_terms": [{"sign": s, "latex": t} for s, t in nparts],
                "denominator_terms": [{"sign": s, "latex": t} for s, t in dparts]},
               ["先化簡分母為 " + pt(den) + "，找出它的共軛式。",
                "分子分母同乘共軛式，分母由平方差得到有理數。",
                "分子展開並合併後，答案：" + pt(ans) + "。"])


# ---------------------------------------------------------------- ch2_e01
def g_e01(g, kd, sd):
    while True:
        d = g.choice([2, 3, 5, 6, 7])
        x, y = g.randint(1, 4), g.randint(1, 3)
        p = g.randint(1, 6)
        q = g.choice([-3, -2, -1, 1, 2, 3])
        Wd = R.num(p) + R.sq(d, q)
        if val(Wd) <= 0 or p + q == 0:
            continue
        Ld = R.num(x) + R.sq(d, y)
        Sa = Ld * Wd
        if not eq(Sa / Ld, Wd):
            continue
        break
    stem = ("一個長方形的面積為 " + M(tex_int_r(Sa)) + "，其中一邊長為 " + M(tex_int_r(Ld)) +
            "。已知另一邊長可寫成 " + M("a+b" + S(d)) + "（a、b 為整數），求 " + M("a+b") + " 的值。")
    return fin(kd, sd, stem, "number", str(Fraction(p + q)),
               {"area": fmt(Sa), "length": fmt(Ld), "radicand": d,
                "width_form": "a+b*sqrt(%d)" % d, "width_exact": fmt(Wd)},
               ["寬 = 面積 ÷ 長 = (%s) ÷ (%s)。" % (pt(Sa), pt(Ld)),
                "分子分母同乘 %s 的共軛式，分母變成有理數 %d。" % (pt(Ld), x * x - y * y * d),
                "化簡得寬 = %s，所以 a = %d，b = %d。" % (pt(Wd), p, q),
                "a + b = %d。" % (p + q)])


GEN = {
    "22_b01a": g_b01a, "22_b01b": g_b01b, "22_b01c": g_b01c, "22_b01d": g_b01d,
    "22_b02": g_b02,
    "22_b03a": g_b03a, "22_b03b": g_b03b, "22_b03c": g_b03c, "22_b03d": g_b03d,
    "22_b03e": g_b03e, "22_b03f": g_b03f,
    "22_b04": g_b04,
    "22_b05a": g_b05a, "22_b05b": g_b05b, "22_b05c": g_b05c, "22_b05d": g_b05d,
    "22_b06a": g_b06a, "22_b06b": g_b06b,
    "22_b07a": g_b07a, "22_b07b": g_b07b,
    "22_m01": g_m01, "22_m02": g_m02,
    "ch2_u03": g_u03,
    "ch2_k02a": lambda g, k, s: g_b05a(g, k, s, True),
    "ch2_k02b": g_k02b,
    "ch2_k02c": lambda g, k, s: g_b05d(g, k, s, True),
    "ch2_k02d": g_k02d,
    "ch2_e01": g_e01,
}

KINDS = list(GEN)


def generate(kind, seed):
    if kind not in GEN:
        raise ValueError("unknown kind: " + str(kind))
    g = random.Random(kind + str(seed))
    return GEN[kind](g, kind, seed)