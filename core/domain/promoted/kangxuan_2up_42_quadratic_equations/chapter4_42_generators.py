import random
from fractions import Fraction
from math import gcd, isqrt


def M(s):
    return "\\(" + s + "\\)"


def fs(x):
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def lf(x):
    x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    return ("-" if x < 0 else "") + "\\frac{%d}{%d}" % (abs(x.numerator), x.denominator)


def sg(x):
    return ("+" if Fraction(x) >= 0 else "") + lf(x)


def issq(n):
    return n >= 0 and isqrt(n) ** 2 == n


def simp(n):
    for c in range(isqrt(n), 0, -1):
        if n % (c * c) == 0:
            return c, n // (c * c)


def pl(terms):
    s = ""
    for c, t in terms:
        if c == 0:
            continue
        m = abs(c)
        body = (str(m) if (t == "" or m != 1) else "") + t
        if s == "":
            s = ("-" if c < 0 else "") + body
        else:
            s += ("-" if c < 0 else "+") + body
    return s or "0"


def poly(a, b, c):
    return pl([(a, "x^2"), (b, "x"), (c, "")])


def lin(p, q):
    return pl([(p, "x"), (q, "")])


def radnorm(A, B, R, D):
    if D < 0:
        A, D = -A, -D
    g = gcd(gcd(abs(A), abs(B)), D)
    return A // g, B // g, R, D // g


def rad_one(A, B, R, D, s, lat):
    if lat:
        rad = ("" if B == 1 else str(B)) + "\\sqrt{%d}" % R
    else:
        rad = ("" if B == 1 else str(B) + "*") + "sqrt(%d)" % R
    numer = (rad if s == "+" else "-" + rad) if A == 0 else str(A) + s + rad
    if D == 1:
        return numer
    if lat:
        return "\\frac{%s}{%d}" % (numer, D)
    if A == 0:
        return numer + "/" + str(D)
    return "(%s)/%d" % (numer, D)


def rad_pair(A, B, R, D):
    A, B, R, D = radnorm(A, B, R, D)
    plain = rad_one(A, B, R, D, "+", False) + "," + rad_one(A, B, R, D, "-", False)
    lat = "x=%s\\text{ 或 }x=%s" % (rad_one(A, B, R, D, "+", True), rad_one(A, B, R, D, "-", True))
    return plain, lat


def solve_full(a, b, c):
    disc = b * b - 4 * a * c
    steps = ["整理成 " + M(poly(a, b, c) + "=0") + ",得 a=%d,b=%d,c=%d。" % (a, b, c),
             "判別式 " + M("\\Delta=b^2-4ac=%d^2-4\\cdot(%d)\\cdot(%d)=%d" % (b, a, c, disc))]
    if disc < 0:
        steps.append("判別式小於 0,沒有實數解。")
        return "無解", "無實數解", steps
    if disc == 0:
        r = Fraction(-b, 2 * a)
        steps.append("判別式為 0,有重根 " + M("x=-\\frac{b}{2a}=" + lf(r)) + "。")
        return fs(r), "x=" + lf(r), steps
    if issq(disc):
        s = isqrt(disc)
        r1, r2 = sorted([Fraction(-b - s, 2 * a), Fraction(-b + s, 2 * a)])
        steps.append("代入公式 " + M("x=\\frac{-b\\pm\\sqrt{\\Delta}}{2a}=\\frac{%d\\pm %d}{%d}" % (-b, s, 2 * a)) + "。")
        lat = "x=%s\\text{ 或 }x=%s" % (lf(r1), lf(r2))
        steps.append("得 " + M(lat) + "。")
        return fs(r1) + "," + fs(r2), lat, steps
    s, R = simp(disc)
    steps.append(M("\\sqrt{%d}=%s\\sqrt{%d}" % (disc, ("" if s == 1 else str(s)), R)) + ",代入公式 " +
                 M("x=\\frac{-b\\pm\\sqrt{\\Delta}}{2a}") + "。")
    plain, lat = rad_pair(-b, s, R, 2 * a)
    steps.append("化簡得 " + M(lat) + "。")
    return plain, lat, steps


def cs_steps(a, b, c):
    B = Fraction(b, a)
    C = Fraction(c, a)
    h = B / 2
    steps = []
    steps.append("兩邊同除以 %d,移項:" % a + M("x^2" + (sg(B) + "x" if B != 0 else "") + "=" + lf(-C)))
    steps.append("兩邊加 " + M("\\left(%s\\right)^2" % lf(h)) + ",配方:" +
                 M("\\left(x%s\\right)^2=%s" % (sg(h) if h != 0 else "", lf(h * h - C))))
    disc = b * b - 4 * a * c
    if disc > 0:
        steps.append("開平方後化簡,並解出 x。")
    return steps


def mk(kind, seed, stem, mode, ans, givens, steps, fields=None, choices=None):
    return dict(kind=kind, seed=seed, stem=stem, answer_mode=mode, answer=ans, givens=givens,
                reference_steps=steps, fields=fields, choices=choices, diagram=None)


def nonsq_pos(n):
    return n > 0 and not issq(n)


def pick_choices(rng, opts):
    opts = list(opts)
    rng.shuffle(opts)
    choices = []
    ans = None
    for i, (t, ok) in enumerate(opts):
        lab = "ABCD"[i]
        choices.append({"label": lab, "text": t})
        if ok:
            ans = lab
    return choices, ans


KINDS = {}


def reg(name):
    def d(f):
        KINDS[name] = f
        return f
    return d


@reg("42_b01a")
def _(kind, seed, rng):
    while True:
        a = rng.randint(2, 9)
        v = rng.randint(2, 40)
        if not issq(a * v):
            break
    ans, lat, _s = solve_full(a, 0, -v)
    stem = "解方程式 " + M("%dx^2=%d" % (a, v)) + "。"
    steps = ["兩邊同除以 %d:" % a + M("x^2=" + lf(Fraction(v, a))),
             "開平方:" + M("x=\\pm\\sqrt{%s}" % lf(Fraction(v, a))),
             "有理化並化簡得 " + M(lat) + "。"]
    return mk(kind, seed, stem, "quadratic_roots", ans, {"a": a, "value": v}, steps)


@reg("42_b01b")
def _(kind, seed, rng):
    h = rng.choice([x for x in range(-9, 10) if x])
    m = rng.randint(2, 13)
    r1, r2 = sorted([-h - m, -h + m])
    stem = "解方程式 " + M("(%s)^2=%d" % (lin(1, h), m * m)) + "。"
    steps = ["開平方:" + M("x%s=\\pm %d" % (("+%d" % h) if h > 0 else str(h), m)),
             "所以 " + M("x=%d\\text{ 或 }x=%d" % (r1, r2)) + "。"]
    return mk(kind, seed, stem, "quadratic_roots", "%d,%d" % (r1, r2), {"h": h, "rhs": m * m}, steps)


@reg("42_b01c")
def _(kind, seed, rng):
    while True:
        n = rng.randint(2, 40)
        if not issq(n):
            break
    p = rng.randint(2, 5)
    q = rng.choice([x for x in range(-9, 10) if x])
    s, R = simp(n)
    plain, lat = rad_pair(-q, s, R, p)
    stem = "解方程式 " + M("(%s)^2-%d=0" % (lin(p, q), n)) + "。"
    steps = ["移項:" + M("(%s)^2=%d" % (lin(p, q), n)),
             "開平方:" + M("%s=\\pm\\sqrt{%d}" % (lin(p, q), n)) + ",其中 " + M("\\sqrt{%d}=%s\\sqrt{%d}" % (n, ("" if s == 1 else str(s)), R)) if s > 1 else
             "開平方:" + M("%s=\\pm\\sqrt{%d}" % (lin(p, q), n)),
             "解 x 得 " + M(lat) + "。"]
    return mk(kind, seed, stem, "quadratic_roots", plain, {"p": p, "q": q, "n": n}, steps)


@reg("42_b01d")
def _(kind, seed, rng):
    k = rng.randint(2, 6)
    p = rng.randint(2, 5)
    q = rng.choice([x for x in range(-9, 10) if x])
    m = rng.randint(1, 6)
    r1, r2 = sorted([Fraction(-q - m, p), Fraction(-q + m, p)])
    stem = "解方程式 " + M("%d(%s)^2=%d" % (k, lin(p, q), k * m * m)) + "。"
    steps = ["兩邊同除以 %d:" % k + M("(%s)^2=%d" % (lin(p, q), m * m)),
             "開平方:" + M("%s=\\pm %d" % (lin(p, q), m)),
             "得 " + M("x=%s\\text{ 或 }x=%s" % (lf(r1), lf(r2))) + "。"]
    return mk(kind, seed, stem, "quadratic_roots", fs(r1) + "," + fs(r2),
              {"k": k, "p": p, "q": q, "rhs": k * m * m}, steps)


@reg("42_b02")
def _(kind, seed, rng):
    x0 = rng.choice([x for x in range(-9, 10) if x])
    c = rng.randint(2, 9)
    a1, a2 = sorted([-x0 - c, -x0 + c])
    stem = ("已知 " + M("x=%d" % x0) + " 是關於 x 的方程式 " + M("(x+a)^2=%d" % (c * c)) +
            " 的一個解,其中 a 為常數。求 a 的所有可能值。")
    steps = ["代入 " + M("x=%d" % x0) + ":" + M("(%d+a)^2=%d" % (x0, c * c)),
             "開平方:" + M("%d+a=\\pm %d" % (x0, c)),
             "所以 " + M("a=%d\\text{ 或 }a=%d" % (a1, a2)) + "。"]
    return mk(kind, seed, stem, "quadratic_roots", "%d,%d" % (a1, a2), {"x0": x0, "rhs": c * c}, steps)


@reg("42_b03a")
def _(kind, seed, rng):
    h = rng.randint(2, 9)
    stem = "配方:填入適當的正數,使 " + M("x^2+%dx+\\square=(x+\\square)^2" % (2 * h)) + " 成立。請依序填第一個與第二個空格。"
    fields = [{"key": "constant", "label": "第一個空格", "mode": "number"},
              {"key": "shift", "label": "第二個空格", "mode": "number"}]
    steps = ["一次項係數 %d 的一半為 %d。" % (2 * h, h),
             "第一個空格填 " + M("%d^2=%d" % (h, h * h)) + ",第二個空格填 %d。" % h]
    return mk(kind, seed, stem, "multi_field", {"constant": str(h * h), "shift": str(h)},
              {"b": 2 * h}, steps, fields=fields)


@reg("42_b03b")
def _(kind, seed, rng):
    while True:
        d = rng.randint(2, 8)
        n = rng.randint(1, 15)
        if gcd(n, d) == 1:
            break
    r = Fraction(n, d)
    half = r / 2
    stem = "配方:填入適當的正分數,使 " + M("x^2-%sx+\\square=(x-\\square)^2" % lf(r)) + " 成立。請依序填第一個與第二個空格。"
    fields = [{"key": "constant", "label": "第一個空格", "mode": "number"},
              {"key": "shift", "label": "第二個空格", "mode": "number"}]
    steps = ["一次項係數的一半為 " + M(lf(half)) + "。",
             "第一個空格填 " + M("\\left(%s\\right)^2=%s" % (lf(half), lf(half * half))) + ",第二個空格填 " + M(lf(half)) + "。"]
    return mk(kind, seed, stem, "multi_field", {"constant": fs(half * half), "shift": fs(half)},
              {"b": "-" + fs(r)}, steps, fields=fields)


def gen_nonsq(rng, alo, ahi, bset, cset, need_pos=True):
    while True:
        a = rng.randint(alo, ahi)
        b = rng.choice(bset)
        c = rng.choice(cset)
        if a == 0 or c == 0:
            continue
        d = b * b - 4 * a * c
        if nonsq_pos(d):
            return a, b, c


@reg("42_b04a")
def _(kind, seed, rng):
    while True:
        h = rng.choice([x for x in range(-6, 7) if x])
        c = rng.randint(-15, 15)
        if nonsq_pos(h * h - c):
            break
    b = 2 * h
    ans, lat, _s = solve_full(1, b, c)
    stem = "用配方法解方程式 " + M(poly(1, b, c) + "=0") + "。"
    steps = cs_steps(1, b, c) + ["解得 " + M(lat) + "。"]
    return mk(kind, seed, stem, "quadratic_roots", ans, {"a": 1, "b": b, "c": c}, steps)


@reg("42_b04b")
def _(kind, seed, rng):
    while True:
        h = rng.choice([x for x in range(-6, 7) if x])
        c = rng.choice([x for x in range(-12, 13) if x])
        b = 2 * h
        if nonsq_pos(b * b + 4 * c):
            break
    ans, lat, _s = solve_full(-1, b, c)
    stem = "解方程式 " + M(poly(-1, b, c) + "=0") + "。"
    steps = cs_steps(-1, b, c) + ["解得 " + M(lat) + "。"]
    return mk(kind, seed, stem, "quadratic_roots", ans, {"a": -1, "b": b, "c": c}, steps)


@reg("42_b04c")
def _(kind, seed, rng):
    a, b, c = gen_nonsq(rng, 2, 4, [x for x in range(-9, 10) if x], list(range(-9, 10)))
    ans, lat, _s = solve_full(a, b, c)
    stem = "用配方法解方程式 " + M(poly(a, b, c) + "=0") + "。"
    steps = cs_steps(a, b, c) + ["解得 " + M(lat) + "。"]
    return mk(kind, seed, stem, "quadratic_roots", ans, {"a": a, "b": b, "c": c}, steps)


@reg("42_b04d")
def _(kind, seed, rng):
    while True:
        m = rng.randint(2, 9)
        N = rng.randint(20, 90)
        if nonsq_pos(m * m + N):
            break
    ans, lat, _s = solve_full(1, -2 * m, -N)
    stem = "用配方法解方程式 " + M("x(x-%d)=%d" % (2 * m, N)) + "。"
    steps = ["展開並移項:" + M(poly(1, -2 * m, -N) + "=0")] + cs_steps(1, -2 * m, -N) + ["解得 " + M(lat) + "。"]
    return mk(kind, seed, stem, "quadratic_roots", ans, {"m2": 2 * m, "N": N}, steps)


def gen_cls(rng, cls, used):
    while True:
        if cls == 0:
            k = rng.randint(1, 4)
            r = rng.choice([x for x in range(-5, 6) if x])
            t = (k, -2 * k * r, k * r * r)
        else:
            a = rng.randint(1, 4)
            b = rng.randint(-9, 9)
            c = rng.randint(-9, 9)
            if b == 0 or c == 0:
                continue
            d = b * b - 4 * a * c
            if not ((cls > 0 and d > 0) or (cls < 0 and d < 0)):
                continue
            t = (a, b, c)
        if t not in used:
            used.add(t)
            return t


def b05(kind, seed, rng, target, qtext):
    used = set()
    eqs = {1: gen_cls(rng, 1, used), 0: gen_cls(rng, 0, used), -1: gen_cls(rng, -1, used)}
    opts = [(M(poly(*eqs[c]) + "=0"), c == target) for c in (1, 0, -1)]
    choices, ans = pick_choices(rng, opts)
    steps = []
    givens = {"equations": []}
    for ch, (txt, ok) in zip(choices, [(o[0], o[1]) for o in sorted(opts, key=lambda o: [c["text"] for c in choices].index(o[0]))]):
        pass
    for c in (1, 0, -1):
        a, b, cc = eqs[c]
        d = b * b - 4 * a * cc
        lab = [ch["label"] for ch in choices if ch["text"] == M(poly(a, b, cc) + "=0")][0]
        givens["equations"].append({"label": lab, "a": a, "b": b, "c": cc, "discriminant": d})
        steps.append("選項 %s:" % lab + M("\\Delta=%d^2-4\\cdot%d\\cdot(%d)=%d" % (b, a, cc, d)) +
                     (",大於 0,兩相異實根。" if d > 0 else ",等於 0,重根。" if d == 0 else ",小於 0,無實數解。"))
    steps.append("故答案為 %s。" % ans)
    return mk(kind, seed, qtext, "single_choice", ans, givens, steps, choices=choices)


@reg("42_b05a")
def _(kind, seed, rng):
    return b05(kind, seed, rng, 1, "下列哪一個方程式有兩相異實根?")


@reg("42_b05b")
def _(kind, seed, rng):
    return b05(kind, seed, rng, 0, "下列哪一個方程式有兩個相等的實根(重根)?")


@reg("42_b05c")
def _(kind, seed, rng):
    return b05(kind, seed, rng, -1, "下列哪一個方程式沒有實數解?")


@reg("42_b06a")
def _(kind, seed, rng):
    while True:
        r1 = rng.choice([x for x in range(-9, 10) if x])
        r2 = rng.choice([x for x in range(-9, 10) if x])
        if r1 != r2:
            break
    b, c = -(r1 + r2), r1 * r2
    ans, lat, steps = solve_full(1, b, c)
    stem = "用公式解解方程式 " + M(poly(1, b, c) + "=0") + "。"
    return mk(kind, seed, stem, "quadratic_roots", ans, {"a": 1, "b": b, "c": c}, steps)


@reg("42_b06b")
def _(kind, seed, rng):
    while True:
        u = rng.randint(2, 5)
        v = rng.choice([x for x in range(-6, 7) if x])
        if gcd(u, abs(v)) == 1:
            break
    k = rng.randint(1, 3)
    A, B, C = k * u * u, 2 * k * u * v, k * v * v
    rhs = pl([(-B, "x")])
    stem = "用公式解解方程式 " + M("%s=%s" % (pl([(A, "x^2"), (C, "")]), rhs)) + "。"
    ans, lat, steps = solve_full(A, B, C)
    steps = ["移項整理成一般式。"] + steps
    return mk(kind, seed, stem, "quadratic_roots", ans, {"lhs": [A, 0, C], "rhs_x_coefficient": -B}, steps)


@reg("42_b06c")
def _(kind, seed, rng):
    a, b, c = gen_nonsq(rng, -5, -1, [x for x in range(-9, 10) if x], list(range(-9, 10)))
    ans, lat, steps = solve_full(a, b, c)
    stem = "用公式解解方程式 " + M(poly(a, b, c) + "=0") + "。"
    return mk(kind, seed, stem, "quadratic_roots", ans, {"a": a, "b": b, "c": c}, steps)


@reg("42_b06d")
def _(kind, seed, rng):
    while True:
        a = rng.randint(1, 4)
        b = rng.randint(-8, 8)
        c = rng.randint(1, 12)
        if b * b - 4 * a * c < 0:
            break
    ans, lat, steps = solve_full(a, b, c)
    stem = "用公式解解方程式 " + M(poly(a, b, c) + "=0") + "。若沒有實數解,請填「無解」。"
    return mk(kind, seed, stem, "quadratic_roots", ans, {"a": a, "b": b, "c": c}, steps)


@reg("42_b07")
def _(kind, seed, rng):
    a, b, c = gen_nonsq(rng, 1, 4, [x for x in range(-9, 10) if x], list(range(-9, 10)))
    ans, lat, steps = solve_full(a, b, c)
    prod = Fraction(c, a)
    stem = "設 " + M("\\alpha,\\beta") + " 為方程式 " + M(poly(a, b, c) + "=0") + " 的兩個實根,求 " + M("\\alpha\\beta") + " 的值。"
    steps = steps + ["兩根乘積 " + M("\\alpha\\beta=\\frac{c}{a}=" + lf(prod)) + "(也可將兩根相乘驗證)。"]
    return mk(kind, seed, stem, "number", fs(prod), {"a": a, "b": b, "c": c}, steps)


@reg("42_m01")
def _(kind, seed, rng):
    a = rng.randint(1, 3)
    h = rng.choice([x for x in range(-6, 7) if x])
    R = rng.choice([2, 3, 5, 6, 7, 10, 11, 13])
    p = -2 * a * h
    c = a * (h * h - R)
    lead = "" if a == 1 else str(a)
    eq = "%sx^2+px%s%d=0" % (lead, "+" if c > 0 else "-", abs(c))
    stem = "已知關於 x 的方程式 " + M(eq) + " 的兩根為 " + M("%d\\pm\\sqrt{%d}" % (h, R)) + ",其中 p 為常數。求 p。"
    steps = ["兩根和 " + M("(%d+\\sqrt{%d})+(%d-\\sqrt{%d})=%d" % (h, R, h, R, 2 * h)) + "。",
             "由根與係數 " + M("-\\frac{p}{%d}=%d" % (a, 2 * h)) + ",得 " + M("p=%d" % p) + "。",
             "檢驗兩根積 " + M("%d^2-%d=%d" % (h, R, h * h - R)) + ",且 " + M("\\frac{%d}{%d}=%d" % (c, a, h * h - R)) + ",相符。"]
    return mk(kind, seed, stem, "number", str(p), {"a": a, "c": c, "h": h, "R": R}, steps)


@reg("42_m02")
def _(kind, seed, rng):
    k = rng.randint(2, 7)
    c = rng.randint(1, 9)
    m = Fraction(4 * c, k * k)
    x = Fraction(k, 2)
    stem = ("已知關於 x 的方程式 " + M("mx^2-%dmx+%d=0" % (k, c)) + "(" + M("m\\neq 0") + ")有重根。求 m 的值與此重根。")
    fields = [{"key": "m", "label": "m 的值", "mode": "number"},
              {"key": "x", "label": "重根 x", "mode": "number"}]
    steps = ["有重根 " + M("\\Delta=(%dm)^2-4\\cdot m\\cdot %d=0" % (k, c)) + ",即 " + M("%dm(%dm-%d)=0" % (1, k * k // gcd(k * k, 4) if False else 1, 0)) if False else
             "有重根,故 " + M("\\Delta=(-%dm)^2-4m\\cdot %d=%dm^2-%dm=0" % (k, c, k * k, 4 * c)),
             "因 " + M("m\\neq 0") + ",得 " + M("m=" + lf(m)) + "。",
             "重根 " + M("x=-\\frac{b}{2a}=\\frac{%dm}{2m}=%s" % (k, lf(x))) + "。"]
    return mk(kind, seed, stem, "multi_field", {"m": fs(m), "x": fs(x)}, {"k": k, "c": c}, steps, fields=fields)


YN = [{"label": "A", "text": "正確"}, {"label": "B", "text": "錯誤"}]


@reg("ch4_c05")
def _(kind, seed, rng):
    k = rng.randint(1, 4)
    r = rng.choice([x for x in range(-6, 7) if x])
    a, b, c = k, -2 * k * r, k * r * r
    truth = rng.random() < 0.5
    if not truth:
        while True:
            t = rng.choice(["b", "c", "a"])
            d = rng.choice([-2, -1, 1, 2])
            a2, b2, c2 = a, b, c
            if t == "b":
                b2 += d
            elif t == "c":
                c2 += d
            else:
                a2 += d
            if a2 != 0 and b2 * b2 - 4 * a2 * c2 != 0 and b2 != 0 and c2 != 0:
                a, b, c = a2, b2, c2
                break
    disc = b * b - 4 * a * c
    stem = "判斷下列敘述是否正確:方程式 " + M(poly(a, b, c) + "=0") + " 有兩個相等的實根(重根)。"
    steps = [M("\\Delta=%d^2-4\\cdot%d\\cdot(%d)=%d" % (b, a, c, disc)) + "。",
             "判別式" + ("等於 0,有重根,敘述正確。" if disc == 0 else "不等於 0,沒有重根,敘述錯誤。")]
    return mk(kind, seed, stem, "yes_no", "A" if disc == 0 else "B", {"a": a, "b": b, "c": c, "discriminant": disc},
              steps, choices=[dict(x) for x in YN])


@reg("ch4_c06")
def _(kind, seed, rng):
    while True:
        h = rng.choice([x for x in range(-6, 7) if x])
        k = rng.randint(1, 9)
        if k != h and k != -h:
            break
    v = rng.choice(["true", "one", "sign"])
    if v == "true":
        claim = "解為 " + M("x=%d" % (h + k)) + " 或 " + M("x=%d" % (h - k))
    elif v == "one":
        claim = "只有一個解 " + M("x=%d" % (h + k))
    else:
        claim = "解為 " + M("x=%d" % (h + k)) + " 或 " + M("x=%d" % (k - h))
    stem = "判斷下列敘述是否正確:方程式 " + M("(%s)^2=%d" % (lin(1, -h), k * k)) + " 的" + claim + "。"
    steps = ["兩邊開平方要取正、負兩個:" + M("x%s=\\pm %d" % (("-%d" % h) if h > 0 else ("+%d" % -h), k)),
             "所以 " + M("x=%d" % (h + k)) + " 或 " + M("x=%d" % (h - k)) + "。",
             "敘述" + ("正確。" if v == "true" else "錯誤。")]
    return mk(kind, seed, stem, "yes_no", "A" if v == "true" else "B", {"h": h, "k": k, "rhs": k * k, "claim": v},
              steps, choices=[dict(x) for x in YN])


@reg("ch4_u03")
def _(kind, seed, rng):
    p = rng.randint(1, 4)
    q = rng.choice([x for x in range(-6, 7) if x])
    good = (p * p, 2 * p * q, q * q)
    seen = {good}
    ds = []
    while len(ds) < 3:
        A, B, C = good
        t = rng.choice("ABC")
        d = rng.choice([-3, -2, -1, 1, 2, 3])
        if t == "A":
            A += d
        elif t == "B":
            B += d
        else:
            C += d
        if A <= 0 or B == 0 or C == 0 or B * B - 4 * A * C == 0 or (A, B, C) in seen:
            continue
        seen.add((A, B, C))
        ds.append((A, B, C))
    opts = [(M(poly(*good)), True)] + [(M(poly(*t)), False) for t in ds]
    choices, ans = pick_choices(rng, opts)
    stem = "下列哪一個式子是某個一次二項式的完全平方?"
    steps = ["正確選項 " + M(poly(*good) + "=(%s)^2" % lin(p, q)) + "。",
             "其餘選項的 " + M("b^2-4ac") + " 都不為 0,不是完全平方。"]
    return mk(kind, seed, stem, "single_choice", ans,
              {"correct": list(good), "distractors": [list(t) for t in ds]}, steps, choices=choices)


@reg("ch4_u04")
def _(kind, seed, rng):
    k = rng.randint(1, 4)
    r = rng.choice([x for x in range(-5, 6) if x])
    good = (k, -2 * k * r, k * r * r)
    seen = {good}
    ds = []
    while len(ds) < 3:
        A, B, C = good
        t = rng.choice("ABC")
        d = rng.choice([-3, -2, -1, 1, 2, 3])
        if t == "A":
            A += d
        elif t == "B":
            B += d
        else:
            C += d
        if A <= 0 or B == 0 or C == 0 or B * B - 4 * A * C == 0 or (A, B, C) in seen:
            continue
        seen.add((A, B, C))
        ds.append((A, B, C))
    opts = [(M(poly(*good) + "=0"), True)] + [(M(poly(*t) + "=0"), False) for t in ds]
    choices, ans = pick_choices(rng, opts)
    stem = "下列哪一個方程式恰好有兩個相等的實根(重根)?"
    steps = []
    for t in [good] + ds:
        steps.append(M(poly(*t) + "=0") + ":" + M("\\Delta=%d" % (t[1] ** 2 - 4 * t[0] * t[2])) + "。")
    steps.append("只有 " + M(poly(*good) + "=0") + " 的判別式為 0。")
    return mk(kind, seed, stem, "single_choice", ans,
              {"correct": list(good), "distractors": [list(t) for t in ds]}, steps, choices=choices)


@reg("ch4_k01c")
def _(kind, seed, rng):
    h = rng.randint(1, 6)
    Mv = rng.randint(2, 30)
    N = 2 * h * h + 2 * Mv
    ans, lat, _s = solve_full(1, 0, -Mv)
    stem = "解方程式 " + M("(x+%d)^2+(x-%d)^2=%d" % (h, h, N)) + "。"
    steps = ["展開:" + M("2x^2+%d=%d" % (2 * h * h, N)),
             "整理:" + M("x^2=%d" % Mv),
             "開平方並化簡得 " + M(lat) + "。"]
    return mk(kind, seed, stem, "quadratic_roots", ans, {"h": h, "rhs": N}, steps)


@reg("ch4_k01d")
def _(kind, seed, rng):
    while True:
        a = rng.randint(2, 5)
        b = rng.choice([x for x in range(-9, 10) if x])
        c = rng.choice([x for x in range(-9, 10) if x])
        if nonsq_pos(b * b + 4 * a * c):
            break
    ans, lat, _s = solve_full(a, b, -c)
    stem = "解方程式 " + M("%s=%d" % (pl([(a, "x^2"), (b, "x")]), c)) + "。"
    steps = ["移項:" + M(poly(a, b, -c) + "=0")] + cs_steps(a, b, -c) + ["解得 " + M(lat) + "。"]
    return mk(kind, seed, stem, "quadratic_roots", ans, {"a": a, "b": b, "rhs": c}, steps)


@reg("ch4_k03")
def _(kind, seed, rng):
    while True:
        a = rng.randint(2, 6)
        k = rng.randint(1, 20)
        if not issq(a * k):
            break
    h = rng.choice([x for x in range(-8, 9) if x])
    s, R = simp(a * k)
    coef = Fraction(2 * s, a)
    n, d = coef.numerator, coef.denominator
    body = ("" if n == 1 else "%d*" % n) + "sqrt(%d)" % R
    plain = body if d == 1 else body + "/%d" % d
    latb = ("" if n == 1 else str(n)) + "\\sqrt{%d}" % R
    lat = latb if d == 1 else "\\frac{%s}{%d}" % (latb, d)
    stem = ("設 " + M("\\alpha>\\beta") + " 為方程式 " + M("%d(%s)^2=%d" % (a, lin(1, h), k)) + " 的兩根,求 " +
            M("\\alpha-\\beta") + " 的值。")
    steps = ["兩邊同除以 %d:" % a + M("(%s)^2=%s" % (lin(1, h), lf(Fraction(k, a)))),
             "開平方:" + M("x=%d\\pm\\sqrt{%s}" % (-h, lf(Fraction(k, a)))),
             M("\\alpha-\\beta=2\\sqrt{%s}=\\frac{2\\sqrt{%d}}{%d}=%s" % (lf(Fraction(k, a)), a * k, a, lat)) + "。"]
    return mk(kind, seed, stem, "expression", plain, {"a": a, "h": h, "k": k}, steps)


@reg("ch4_k04")
def _(kind, seed, rng):
    p = rng.choice([x for x in range(-8, 9) if x])
    while True:
        q = rng.randint(1, 30)
        if q != p * p:
            break
    c = p * p - q
    stem = ("將方程式 " + M(poly(1, -2 * p, c) + "=0") + " 配方成 " + M("(x-p)^2=q") + ",其中 p、q 為整數。求 p+q 的值。")
    steps = ["一次項係數 %d 的一半為 %d,故 " % (-2 * p, -p) + M("p=%d" % p) + "。",
             "兩邊加 " + M("%d^2" % p) + ":" + M("(x%s)^2=%d" % (("-%d" % p) if p > 0 else ("+%d" % -p), p * p - c)) + ",故 " + M("q=%d" % q) + "。",
             M("p+q=%d" % (p + q)) + "。"]
    return mk(kind, seed, stem, "number", str(p + q), {"b": -2 * p, "c": c}, steps)


@reg("ch4_e01")
def _(kind, seed, rng):
    a = rng.choice([x for x in range(-8, 9) if x])
    while True:
        q = rng.randint(1, 30)
        if q != a * a:
            break
    B = 2 * a
    b = a * a - q
    eq = "x^2" + ("+" if B > 0 else "-") + "%dx+b=0" % abs(B)
    stem = ("已知方程式 " + M(eq) + " 可配方成 " + M("(x+a)^2=%d" % q) + ",其中 a、b 為整數。求 a+b 的值。")
    steps = ["比較一次項:" + M("2a=%d" % B) + ",得 " + M("a=%d" % a) + "。",
             "展開 " + M("(x+a)^2=%d" % q) + " 得 " + M("x^2+%dx+%d-%d=0" % (B, a * a, q)) if B > 0 else
             "展開 " + M("(x+a)^2=%d" % q) + " 得 " + M("x^2%dx+%d-%d=0" % (B, a * a, q)),
             "所以 " + M("b=a^2-%d=%d" % (q, b)) + ",故 " + M("a+b=%d" % (a + b)) + "。"]
    return mk(kind, seed, stem, "number", str(a + b), {"B": B, "q": q}, steps)


def generate(kind, seed):
    if kind not in KINDS:
        raise ValueError("unknown kind: " + str(kind))
    rng = random.Random(kind + str(seed))
    return KINDS[kind](kind, seed, rng)