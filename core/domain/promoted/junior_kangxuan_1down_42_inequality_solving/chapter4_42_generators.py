from fractions import Fraction as F
from random import Random
import math

OPS = ["<", ">", "<=", ">="]
SYM = {"<": "<", ">": ">", "<=": "≤", ">=": "≥"}
FLIP = {"<": ">", ">": "<", "<=": ">=", ">=": "<="}
LET = "ABCD"


def rg(kind, seed):
    return Random(kind + ":" + str(seed))


def fs(x):
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def sg(v):
    v = F(v)
    if v == 0:
        return ""
    return ("+" if v > 0 else "-") + fs(abs(v))


def coef(a):
    a = F(a)
    if a == 1:
        return ""
    if a == -1:
        return "-"
    if a.denominator == 1:
        return str(a.numerator)
    return "(" + fs(a) + ")"


def fx(a, b=0):
    a, b = F(a), F(b)
    s = ""
    if a != 0:
        s = coef(a) + "x"
    if b != 0 or a == 0:
        if s == "":
            s = fs(b)
        else:
            s += ("+" if b > 0 else "-") + fs(abs(b))
    return s


def dec(f):
    f = F(f)
    sign = "-" if f < 0 else ""
    ab = abs(f)
    for k in range(0, 6):
        v = ab * (10 ** k)
        if v.denominator == 1:
            n = int(v)
            if k == 0:
                return sign + str(n)
            s = str(n).rjust(k + 1, "0")
            return sign + s[:-k] + "." + s[-k:]
    return sign + fs(ab)


def sdec(f):
    f = F(f)
    if f == 0:
        return ""
    return ("+" if f > 0 else "-") + dec(abs(f))


def dfx(a, b):
    a = F(a)
    c = "" if a == 1 else ("-" if a == -1 else dec(a))
    return c + "x" + sdec(b)


def pack(kind, seed, stem, mode, answer, givens, steps, fields=None, choices=None,
         table_data=None, visual_spec=None, graph_data=None):
    return dict(kind=kind, seed=seed, stem=stem, answer_mode=mode, answer=answer,
                givens=givens, reference_steps=steps, fields=fields, choices=choices,
                table_data=table_data, visual_spec=visual_spec, graph_data=graph_data)


def cho(texts):
    return [{"label": LET[i], "text": t} for i, t in enumerate(texts)]


YN = [{"label": "A", "text": "正確"}, {"label": "B", "text": "不正確"}]


def num_pack(kind, seed, stem, val, label, givens, steps):
    fields = [{"key": "answer", "label": label, "mode": "numeric"}]
    return pack(kind, seed, stem, "multi_field", {"answer": fs(val)}, givens, steps, fields=fields)


def solve_lin(La, Lb, Ra, Rb, sym):
    c = F(La) - F(Ra)
    d = F(Rb) - F(Lb)
    s2 = FLIP[sym] if c < 0 else sym
    return c, d, s2, d / c


def graph_of(s, v):
    t = fs(v)
    if s in (">", ">="):
        return dict(lower=t, upper=None, lower_closed=(s == ">="), upper_closed=False)
    return dict(lower=None, upper=t, lower_closed=False, upper_closed=(s == "<="))


def solve_steps(L, R, sym, intro=None, draw=False):
    c, d, s2, v = solve_lin(L[0], L[1], R[0], R[1], sym)
    st = list(intro or [])
    st.append("移項並合併同類項：%s %s %s" % (fx(c, 0), SYM[sym], fs(d)))
    if c < 0:
        st.append("兩邊同除以 %s（負數），不等號要反向：x %s %s" % (fs(c), SYM[s2], fs(v)))
    elif c != 1:
        st.append("兩邊同除以 %s（正數），不等號不變：x %s %s" % (fs(c), SYM[s2], fs(v)))
    if draw:
        closed = s2 in ("<=", ">=")
        st.append("數線：在 %s 處畫%s圓點，向%s畫射線" % (
            fs(v), "實心" if closed else "空心", "右" if s2 in (">", ">=") else "左"))
    return st


def pick(r, bld, lim=None):
    for _ in range(5000):
        t = bld(r)
        if t is None:
            continue
        L, R = t[2], t[3]
        c = L[0] - R[0]
        if c == 0:
            continue
        v = (R[1] - L[1]) / c
        if lim is not None and abs(v) > lim:
            continue
        return t
    raise RuntimeError("no instance")


def ineq_givens(t):
    Ls, Rs, L, R, s, intro = t
    c, d, s2, v = solve_lin(L[0], L[1], R[0], R[1], s)
    return dict(left_expression=Ls, right_expression=Rs, symbol=s,
                left_x_coeff=fs(L[0]), left_const=fs(L[1]),
                right_x_coeff=fs(R[0]), right_const=fs(R[1]),
                net_x_coeff=fs(c), net_const=fs(d))


def sd_pack(kind, seed, t):
    Ls, Rs, L, R, s, intro = t
    c, d, s2, v = solve_lin(L[0], L[1], R[0], R[1], s)
    stem = "解不等式 %s %s %s，寫出 x 的範圍，並在數線上畫出這個範圍。" % (Ls, SYM[s], Rs)
    fields = [{"key": "solution", "label": "x 的範圍", "mode": "inequality_solution"},
              {"key": "graph", "label": "數線上的圖形", "mode": "numberline_draw"}]
    ans = {"solution": "x" + s2 + fs(v), "graph": graph_of(s2, v)}
    return pack(kind, seed, stem, "multi_field", ans, ineq_givens(t),
                solve_steps(L, R, s, intro, True), fields=fields)


def sol_pack(kind, seed, t):
    Ls, Rs, L, R, s, intro = t
    c, d, s2, v = solve_lin(L[0], L[1], R[0], R[1], s)
    stem = "解不等式 %s %s %s，並用 x 與不等號表示解。" % (Ls, SYM[s], Rs)
    fields = [{"key": "solution", "label": "不等式的解", "mode": "inequality_solution"}]
    return pack(kind, seed, stem, "multi_field", {"solution": "x" + s2 + fs(v)},
                ineq_givens(t), solve_steps(L, R, s, intro, False), fields=fields)


# ---------- builders ----------
def bld_a(r):
    a = r.randint(1, 6)
    b = r.choice([0] + [x for x in range(-9, 10) if x != 0])
    k = r.randint(-8, 8)
    s = r.choice(OPS)
    c = a * k + b
    return (fx(a, b), fs(c), (F(a), F(b)), (F(0), F(c)), s, None)


def bld_b(r):
    a = r.choice([F(-1, 2), F(-1, 3), F(-2, 3), F(-3, 4), F(-2), F(-3), F(-5), F(-3, 2), F(-4, 5), F(-1)])
    b = r.randint(-8, 8)
    c = r.randint(-8, 8)
    s = r.choice(OPS)
    return (fx(a, b), fs(c), (a, F(b)), (F(0), F(c)), s, None)


def bld_c(r, neg=False):
    a2 = r.choice([-3, -2, -1, 1, 2, 3, 4])
    cc = r.randint(1, 5)
    a1 = a2 + cc
    if neg:
        a1, a2 = a2, a2 + cc
        if a1 == 0 or a2 == 0:
            return None
    if a1 == 0 or a2 == 0:
        return None
    b1 = r.randint(-9, 9)
    k = r.randint(-8, 8)
    b2 = b1 + (a1 - a2) * k
    s = r.choice(["<", ">", "<=", ">="] if not neg else ["<", ">"])
    return (fx(a1, b1), fx(a2, b2), (F(a1), F(b1)), (F(a2), F(b2)), s, None)


def bld_d(r, signed=False):
    pool = [-5, -4, -3, -2, 2, 3, 4, 5] if signed else [2, 3, 4, 5, -2, -3]
    m1 = r.choice(pool)
    m2 = r.choice(pool)
    if m1 == m2:
        return None
    n1 = r.choice([x for x in range(-6, 7) if x != 0])
    n2 = r.choice([x for x in range(-6, 7) if x != 0])
    t1 = r.randint(-5, 5)
    t2 = r.randint(-5, 5)
    Ls = "%d(x%s)%s" % (m1, sg(n1), sg(t1))
    Rs = "%d(x%s)%s" % (m2, sg(n2), sg(t2))
    L = (F(m1), F(m1 * n1 + t1))
    R = (F(m2), F(m2 * n2 + t2))
    s = r.choice(OPS)
    intro = ["去括號並合併：左式 = %s，右式 = %s" % (fx(*L), fx(*R))]
    return (Ls, Rs, L, R, s, intro)


def bld_e(r):
    m1 = F(r.choice([2, 3, 4, 5, 6, 8, 12, 15]), 10)
    m2 = F(r.choice([-5, -3, -2, 1, 2, 3, 4, 5, 6, 7]), 10)
    n1 = r.choice([x for x in range(-6, 7) if x != 0])
    t1 = F(r.randint(-15, 15), 10)
    t2 = F(r.randint(-15, 15), 10)
    Ls = "%s(x%s)%s" % (dec(m1), sg(n1), sdec(t1))
    Rs = "%s%s" % (dfx(m2, t2), "")
    L = (m1, m1 * n1 + t1)
    R = (m2, t2)
    s = r.choice(OPS)
    intro = ["去括號並合併：左式 = %s，右式 = %s（以小數與分數精確計算）" % (dfx(L[0], L[1]), dfx(R[0], R[1]))]
    return (Ls, Rs, L, R, s, intro)


def bld_f(r):
    d1 = r.randint(2, 6)
    d2 = r.randint(2, 6)
    if d1 == d2:
        return None
    n1 = r.choice([x for x in range(-6, 7) if x != 0])
    n2 = r.choice([x for x in range(-6, 7) if x != 0])
    t = r.randint(-4, 4)
    Ls = "-(x%s)/%d" % (sg(n1), d1)
    Rs = "-(x%s)/%d%s" % (sg(n2), d2, sg(t))
    L = (F(-1, d1), F(-n1, d1))
    R = (F(-1, d2), F(-n2, d2) + t)
    s = r.choice(OPS)
    intro = ["去括號並化簡：左式 = %s，右式 = %s" % (fx(*L), fx(*R))]
    return (Ls, Rs, L, R, s, intro)


def bld_k2a(r):
    a = -r.randint(2, 9)
    b = r.randint(-9, 9)
    c = r.randint(-15, 15)
    s = r.choice(["<=", ">="])
    return (fx(a, b), fs(c), (F(a), F(b)), (F(0), F(c)), s, None)


def bld_k2b(r):
    a1 = r.choice([-6, -5, -4, -3, -2, -1, 1, 2, 3])
    a2 = a1 + r.randint(1, 5)
    if a2 == 0:
        return None
    b1 = r.randint(-9, 9)
    b2 = r.randint(-9, 9)
    s = r.choice(["<", ">"])
    return (fx(a1, b1), fx(a2, b2), (F(a1), F(b1)), (F(a2), F(b2)), s, None)


def bld_k2d(r):
    pool = [F(1, 2), F(1, 3), F(2, 3), F(3, 4), F(1, 4), F(3, 5), F(-1, 2), F(-2, 3), F(-3, 4), F(5, 6), F(-1, 3)]
    f1 = r.choice(pool)
    f2 = r.choice(pool)
    if f1 == f2:
        return None
    b1 = r.randint(-8, 8)
    b2 = r.randint(-8, 8)
    s = r.choice(OPS)
    return (fx(f1, b1), fx(f2, b2), (f1, F(b1)), (f2, F(b2)), s, None)


def mk_sd(kind, bld, lim=10):
    def g(seed):
        r = rg(kind, seed)
        return sd_pack(kind, seed, pick(r, bld, lim))
    return g


def mk_sol(kind, bld, lim=None):
    def g(seed):
        r = rg(kind, seed)
        return sol_pack(kind, seed, pick(r, bld, lim))
    return g


# ---------- inequality_symbol ----------
def sym_item(kind, seed, r, stem, correct, givens, steps):
    opts = OPS[:]
    r.shuffle(opts)
    ch = cho([SYM[o] for o in opts])
    givens = dict(givens)
    givens["option_symbols"] = [c["text"] for c in ch]
    return pack(kind, seed, stem, "single_choice", LET[opts.index(correct)], givens, steps, choices=ch)


def g_b01a(seed):
    k = "42_b01a"
    r = rg(k, seed)
    a = r.choice([-5, -4, -3, -2, 2, 3, 4, 5, 6])
    b = r.randint(1, 9)
    c = r.randint(-12, 15)
    s = r.choice(OPS)
    stem = "已知 %s %s %d。兩邊同減 %d 後，得 %s ＿＿ %d。請選出空格中應填入的符號。" % (
        fx(a, b), SYM[s], c, b, fx(a, 0), c - b)
    gv = dict(expression=fx(a, b), original_symbol=s, right_value=str(c), subtracted=str(b), new_right=str(c - b))
    steps = ["兩邊同減 %d：%s %s %d" % (b, fx(a, 0), SYM[s], c - b), "兩邊同減同一個數，不等號方向不變，故填 %s" % SYM[s]]
    return sym_item(k, seed, r, stem, s, gv, steps)


def g_b01b(seed):
    k = "42_b01b"
    r = rg(k, seed)
    p = r.randint(1, 5)
    q = r.randint(1, 5)
    while p == q:
        q = r.randint(1, 5)
    rat = F(p, q)
    s_ = r.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5])
    c = p * s_
    t = q * s_
    s = r.choice(OPS)
    mult = F(q, p)
    stem = "已知 %s %s %d。兩邊同乘 %s（正數）後，得 x ＿＿ %d。請選出空格中應填入的符號。" % (
        fx(rat, 0), SYM[s], c, fs(mult), t)
    gv = dict(coefficient=fs(rat), original_symbol=s, right_value=str(c), multiplier=fs(mult), new_right=str(t))
    steps = ["兩邊同乘 %s：x %s %d" % (fs(mult), SYM[s], t), "乘以正數，不等號方向不變，故填 %s" % SYM[s]]
    return sym_item(k, seed, r, stem, s, gv, steps)


def g_b01c(seed):
    k = "42_b01c"
    r = rg(k, seed)
    a = -r.randint(2, 9)
    c = r.choice([x for x in range(-30, 31) if x != 0])
    s = r.choice(OPS)
    v = F(c, a)
    stem = "已知 %s %s %d。兩邊同除以 %d（負數）後，得 x ＿＿ %s。請選出空格中應填入的符號。" % (
        fx(a, 0), SYM[s], c, a, fs(v))
    gv = dict(coefficient=str(a), original_symbol=s, right_value=str(c), divisor=str(a), new_right=fs(v))
    steps = ["兩邊同除以 %d：x ? %s" % (a, fs(v)), "除以負數，不等號要反向：%s 變成 %s" % (SYM[s], SYM[FLIP[s]])]
    return sym_item(k, seed, r, stem, FLIP[s], gv, steps)


def g_b01d(seed):
    k = "42_b01d"
    r = rg(k, seed)
    p = r.choice([-4, -3, -2, -1, 1, 2, 3, 4, 5])
    q = r.choice([x for x in range(-9, 10) if x != 0])
    rr = r.randint(-10, 10)
    m = -r.randint(2, 5)
    s = r.choice(OPS)
    stem = "已知 %s %s %d。兩邊同乘 %d 並化簡後，得 %s ＿＿ %d。請選出空格中應填入的符號。" % (
        fx(p, q), SYM[s], rr, m, fx(m * p, m * q), m * rr)
    gv = dict(expression=fx(p, q), original_symbol=s, right_value=str(rr), multiplier=str(m),
              new_expression=fx(m * p, m * q), new_right=str(m * rr))
    steps = ["左式 %d(%s) = %s，右式 %d×%d = %d" % (m, fx(p, q), fx(m * p, m * q), m, rr, m * rr),
             "乘以負數，不等號要反向：%s 變成 %s" % (SYM[s], SYM[FLIP[s]])]
    return sym_item(k, seed, r, stem, FLIP[s], gv, steps)


# ---------- word problems ----------
def g_b03(seed):
    k = "42_b03"
    r = rg(k, seed)
    p = r.choice([2, 3, 4, 5])
    m = r.randint(8, 16)
    q = r.choice([4, 5, 6, 8, 10])
    n = r.randint(10, 16)
    x0 = r.randint(3, n - 3)
    res = r.randint(1, q)
    T = m * p + q * (x0 - 1) + res
    stem = ("某次數學測驗中，選擇題答對一題得 %d 分，填充題答對一題得 %d 分，答錯不扣分。"
            "小明選擇題答對 %d 題，填充題共有 %d 題。若他的總分要至少 %d 分，填充題至少要答對幾題？") % (p, q, m, n, T)
    gv = dict(points_choice=p, points_fill=q, choice_correct=m, fill_total=n, target=T)
    val = math.ceil(F(T - m * p, q))
    steps = ["設填充題答對 x 題：%d×%d + %d x ≥ %d" % (p, m, q, T),
             "%d x ≥ %d，x ≥ %s" % (q, T - m * p, fs(F(T - m * p, q))),
             "x 為整數且 x ≤ %d，最小值為 %d" % (n, val)]
    return num_pack(k, seed, stem, val, "至少答對的填充題題數", gv, steps)


def g_b04(seed):
    k = "42_b04"
    r = rg(k, seed)
    d = r.randint(1, 4)
    b = r.randint(2, 6)
    a = b + d
    rr = r.randint(5, 30)
    stem = ("老師要把一批獎品分給一些學生。若每人分 %d 個，獎品的總數不夠分給全部學生；"
            "若每人分 %d 個，則剩下 %d 個。學生至少有幾人？") % (a, b, rr)
    val = rr // d + 1
    gv = dict(larger_each=a, smaller_each=b, leftover=rr)
    steps = ["設學生 x 人，獎品共 %d x + %d 個" % (b, rr),
             "每人分 %d 個不夠：%d x + %d < %d x" % (a, b, rr, a),
             "%d < %d x，x > %s" % (rr, d, fs(F(rr, d))),
             "x 為整數，最小為 %d" % val]
    return num_pack(k, seed, stem, val, "學生至少人數", gv, steps)


def g_b05a(seed):
    k = "42_b05a"
    r = rg(k, seed)
    while True:
        a = r.randint(1, 8)
        b = r.randint(2, 12)
        m = r.randint(2, 5)
        n = r.randint(2, 6)
        v = F(n * b, m) - a
        if v > 0:
            break
    stem = ("甲箱每個重 %d 公斤，乙箱每個重 %d 公斤，丙箱每個重 x 公斤。把 1 個甲箱和 1 個丙箱視為一組，"
            "已知 %d 組的總重比 %d 個乙箱的總重還重，求 x 的範圍。") % (a, b, m, n)
    gv = dict(weight_A=a, weight_B=b, groups=m, B_count=n, relation="heavier",
              inequality="%d(%d+x) > %d*%d" % (m, a, n, b))
    steps = ["列式：%d(%d + x) > %d×%d" % (m, a, n, b), "%d + x > %s" % (a, fs(F(n * b, m))),
             "x > %s" % fs(v)]
    fields = [{"key": "solution", "label": "x 的範圍", "mode": "inequality_solution"}]
    return pack(k, seed, stem, "multi_field", {"solution": "x>" + fs(v)}, gv, steps, fields=fields)


def g_b05b(seed):
    k = "42_b05b"
    r = rg(k, seed)
    while True:
        a = r.randint(1, 9)
        b = r.randint(3, 14)
        m = r.randint(2, 5)
        n = r.randint(2, 7)
        v = F(n * b, m) - a
        if v > 0:
            break
    stem = ("A 袋每袋重 %d 公斤，B 袋每袋重 %d 公斤，C 袋每袋重 x 公斤。把 1 袋 A 和 1 袋 C 視為一組，"
            "已知 %d 組的總重比 %d 袋 B 的總重還輕，且 x 為正數，寫出 x 的上界不等式（只需寫上界）。") % (a, b, m, n)
    gv = dict(weight_A=a, weight_B=b, groups=m, B_count=n, relation="lighter",
              inequality="%d(%d+x) < %d*%d" % (m, a, n, b))
    steps = ["列式：%d(%d + x) < %d×%d" % (m, a, n, b), "%d + x < %s" % (a, fs(F(n * b, m))),
             "x < %s（且 x > 0）" % fs(v)]
    fields = [{"key": "solution", "label": "x 的範圍", "mode": "inequality_solution"}]
    return pack(k, seed, stem, "multi_field", {"solution": "x<" + fs(v)}, gv, steps, fields=fields)


def g_b05c(seed):
    k = "42_b05c"
    r = rg(k, seed)
    while True:
        a = r.randint(1, 6)
        b = r.randint(4, 14)
        m1 = r.randint(2, 4)
        n1 = r.randint(2, 6)
        m2 = m1
        kk = m1
        n2 = r.randint(2, 7)
        L = F(n1 * b, m1) - a
        U = F(n2 * b - kk * a, m2)
        if L < 1 or U > 25:
            continue
        inside = [w for w in range(1, 40) if L < w < U]
        if not inside:
            continue
        outside = [w for w in range(1, math.ceil(U) + 4) if not (L < w < U)]
        outside.sort(key=lambda w: (L - w) if w <= L else (w - U))
        near = outside[:6]
        if len(near) < 3:
            continue
        correct = r.choice(inside)
        opts = [correct] + r.sample(near, 3)
        r.shuffle(opts)
        break

    def ok(w):
        return m1 * (a + w) > n1 * b and m2 * w + kk * a < n2 * b
    assert sum(1 for w in opts if ok(w)) == 1
    stem = ("甲每個重 %d 公斤，乙每個重 %d 公斤，丙每個重 x 公斤。"
            "條件一：%d 個甲與 %d 個丙合起來的總重，比 %d 個乙的總重還重。"
            "條件二：%d 個丙與 %d 個甲合起來的總重，比 %d 個乙的總重還輕。"
            "下列哪一個 x 值同時符合兩個條件？") % (a, b, m1, m1, n1, m2, kk, n2)
    ch = cho(["x = %d 公斤" % w for w in opts])
    gv = dict(weight_A=a, weight_B=b, cond1="%d(%d+x) > %d*%d" % (m1, a, n1, b),
              cond2="%d x + %d*%d < %d*%d" % (m2, kk, a, n2, b),
              options=[str(w) for w in opts])
    steps = ["條件一：%d(%d + x) > %d×%d，x > %s" % (m1, a, n1, b, fs(L)),
             "條件二：%d x + %d×%d < %d×%d，x < %s" % (m2, kk, a, n2, b, fs(U)),
             "所以 %s < x < %s，只有 %d 在範圍內" % (fs(L), fs(U), correct)]
    return pack(k, seed, stem, "single_choice", LET[opts.index(correct)], gv, steps, choices=ch)


def g_m01(seed):
    k = "42_m01"
    r = rg(k, seed)
    while True:
        p = r.choice([2, 3, 4, -2, -3])
        b = r.randint(-6, 6)
        a0 = r.choice([x for x in range(-8, 9) if x != 0])
        t = r.randint(-5, 5)
        s = r.choice(OPS)
        c = b + p * t
        kv = t - a0
        if abs(kv) <= 12:
            break
    s2 = FLIP[s] if p < 0 else s
    stem = "已知關於 x 的不等式 %d(x+a)%s %s %d 的解為 x %s %d，求 a 的值。" % (p, sg(b), SYM[s], c, SYM[s2], kv)
    gv = dict(multiplier=p, constant=b, right_value=c, original_symbol=s, solution="x%s%d" % (s2, kv))
    steps = ["兩邊減 %d：%d(x+a) %s %d" % (b, p, SYM[s], c - b),
             "兩邊同除以 %d%s：x + a %s %d" % (p, "（負數，不等號反向）" if p < 0 else "", SYM[s2], t),
             "x %s %d - a" % (SYM[s2], t),
             "與已知解 x %s %d 比較：%d - a = %d，所以 a = %d" % (SYM[s2], kv, t, kv, a0)]
    return num_pack(k, seed, stem, a0, "a 的值", gv, steps)


def g_m02(seed):
    k = "42_m02"
    r = rg(k, seed)
    while True:
        u = r.randint(3, 8)
        q = r.choice([40, 45, 50, 55, 60, 70, 80])
        p = q - r.choice([10, 15, 20, 25])
        if p <= 0:
            continue
        F0 = q * u + r.randint(20, 250)
        T = F(F0 - p * u, q - p)
        n = math.floor(T) + 1
        if n > u and n <= 60:
            break
    stem = ("健身房有兩種收費方式。方案甲：付費用 %d 元可使用 %d 次，超過 %d 次後，每多用一次再付 %d 元；"
            "方案乙：每次使用付 %d 元。使用次數至少要幾次（整數），方案甲的總費用才會比方案乙便宜？") % (F0, u, u, p, q)
    gv = dict(plan_A_fee=F0, plan_A_included=u, plan_A_extra=p, plan_B_per_use=q)

    def ca(n_):
        return F0 + p * (n_ - u) if n_ > u else F0

    steps = ["使用 x 次（x > %d）：甲 = %d + %d(x - %d)，乙 = %d x" % (u, F0, p, u, q),
             "甲 < 乙：%d + %d(x - %d) < %d x，x > %s" % (F0, p, u, q, fs(T)),
             "x = %d：甲 %d 元，乙 %d 元，甲不比乙便宜" % (n - 1, ca(n - 1), q * (n - 1)),
             "x = %d：甲 %d 元，乙 %d 元，甲較便宜，且 %d > %d" % (n, ca(n), q * n, n, u)]
    return num_pack(k, seed, stem, n, "最少使用次數", gv, steps)


# ---------- yes/no & choice reasoning ----------
def g_c04(seed):
    k = "ch4_c04"
    r = rg(k, seed)
    b = r.randint(-5, 6)
    a = b + r.randint(1, 6)
    c = -r.randint(1, 6)
    reverse = r.random() < 0.5
    sym = "<" if reverse else ">"
    stem = ("已知 a > b，且 c 為負數（例如 a = %d、b = %d、c = %d）。小華說：「兩邊同時加 c 之後，不等號方向會%s，"
            "所以 a + c %s b + c。」這個說法正確嗎？") % (a, b, c, "改變" if reverse else "不變", sym)
    gv = dict(a=a, b=b, c=c, a_plus_c=a + c, b_plus_c=b + c, claim="a+c %s b+c" % sym)
    steps = ["a + c = %d，b + c = %d，且 %d > %d" % (a + c, b + c, a + c, b + c),
             "加上同一個數（不論正負），不等號方向都不變",
             "所以 a + c > b + c，小華的說法%s" % ("不正確" if reverse else "正確")]
    return pack(k, seed, stem, "yes_no", "B" if reverse else "A", gv, steps, choices=YN)


def g_c05(seed):
    k = "ch4_c05"
    r = rg(k, seed)
    lo = r.randint(-6, 5)
    up = r.randint(lo + 1, 6)
    lc = r.random() < 0.5
    uc = r.random() < 0.5
    match = r.random() < 0.5
    tl, tu = lc, uc
    if not match:
        while (tl, tu) == (lc, uc):
            tl = r.random() < 0.5
            tu = r.random() < 0.5
    disp = "%d %s x %s %d" % (lo, "≤" if tl else "<", "≤" if tu else "<", up)
    canon = "%d%sx%s%d" % (lo, "<=" if tl else "<", "<=" if tu else "<", up)
    gd = dict(lower=str(lo), upper=str(up), lower_closed=lc, upper_closed=uc)
    stem = "上方數線圖（已繪出）所表示的範圍，是否正好等於不等式 %s？" % disp
    gv = dict(target_inequality=canon, target_lower=str(lo), target_upper=str(up),
              target_lower_closed=tl, target_upper_closed=tu, graph=gd)
    steps = ["圖形端點為 %d 與 %d，與題目不等式的端點相同" % (lo, up),
             "左端點：圖形%s，題目%s；右端點：圖形%s，題目%s" % (
                 "實心" if lc else "空心", "含等號" if tl else "不含等號",
                 "實心" if uc else "空心", "含等號" if tu else "不含等號"),
             "兩端是否含等號都一致才正確，所以答案為%s" % ("正確" if match else "不正確")]
    vs = dict(type="numberline", range=[-8, 8], segment=gd)
    return pack(k, seed, stem, "yes_no", "A" if match else "B", gv, steps, choices=YN,
                visual_spec=vs, graph_data=gd)


def g_c06(seed):
    k = "ch4_c06"
    r = rg(k, seed)
    s = r.choice(OPS)
    kv = r.choice([x for x in range(-6, 7) if x != 0])
    A = -r.randint(2, 6)
    var = r.choice(["ok", "sym", "sign"])
    s2 = FLIP[s]
    th = A * kv
    if var == "sym":
        s2 = s
    elif var == "sign":
        th = -A * kv
    stem = "已知 x %s %d，且 a = %d（負數）。下列結論是否正確：%s %s %d？" % (SYM[s], kv, A, fx(A, 0), SYM[s2], th)
    gv = dict(original="x%s%d" % (s, kv), a=A, claim="%dx%s%d" % (A, s2, th))
    steps = ["兩邊同乘 %d：左式 %dx，右式 %d×%d = %d" % (A, A, A, kv, A * kv),
             "乘以負數，不等號反向：%dx %s %d" % (A, SYM[FLIP[s]], A * kv),
             "題目結論%s" % ("正確" if var == "ok" else "不正確")]
    return pack(k, seed, stem, "yes_no", "A" if var == "ok" else "B", gv, steps, choices=YN)


def g_u03(seed):
    k = "ch4_u03"
    r = rg(k, seed)
    c = r.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6])
    km = r.randint(2, 5)
    bad = r.randint(0, 3)
    op = "+" if c > 0 else "-"
    cc = "(%d)" % c if c < 0 else str(c)

    def txt(t, good):
        if t == 0:
            return "a %s %d %s b %s %d" % (op, abs(c), ">" if good else "<", op, abs(c))
        if t == 1:
            return "%da %s %db" % (km, ">" if good else "<", km)
        if t == 2:
            return "-%da %s -%db" % (km, "<" if good else ">", km)
        return "%s + a %s %s + b" % (cc, ">" if good else "<", cc)

    order = r.sample(range(4), 4)
    texts = [txt(t, t != bad) for t in order]
    stem = "已知 a > 0 > b（所以 a > b）。下列四個由 a > b 推得的不等式中，哪一個是錯誤的？"
    gv = dict(condition="a>0>b", c=c, k=km, options=texts)
    steps = ["加同一個數、乘正數、交換加法順序，不等號方向都不變",
             "乘負數時不等號要反向：-%da < -%db" % (km, km),
             "錯誤的是：%s" % texts[order.index(bad)]]
    return pack(k, seed, stem, "single_choice", LET[order.index(bad)], gv, steps, choices=cho(texts))


def g_u04(seed):
    k = "ch4_u04"
    r = rg(k, seed)
    nz = [x for x in range(-6, 7) if x != 0]
    while True:
        d = r.randint(2, 5)
        m = r.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        n = r.choice(nz)
        rr = r.choice([-3, -2, -1, 1, 2, 3])
        t = r.choice(nz)
        s = r.choice(OPS)
        e = r.randint(1, 4)
        var = r.choice([0, 1])
        cc0 = m - d * rr
        if cc0 == 0:
            continue
        rc, rt, s1 = d * rr, d * t, s
        if e == 1:
            if var == 0:
                s1 = FLIP[s]
            else:
                rt = t
        st1 = "%s %s %s" % (fx(m, n), SYM[s1], fx(rc, rt))
        cc = m + rc if e == 2 else m - rc
        if cc == 0:
            continue
        st2 = "%s %s %s" % (fx(cc, n), SYM[s1], fs(rt))
        rhs = rt + n if e == 3 else rt - n
        st3 = "%s %s %s" % (fx(cc, 0), SYM[s1], fs(rhs))
        s4 = FLIP[s1] if cc < 0 else s1
        if e == 4:
            s4 = s1 if cc < 0 else FLIP[s1]
        st4 = "x %s %s" % (SYM[s4], fs(F(rhs) / cc))
        break
    sts = [st1, st2, st3, st4]
    names = ["兩邊同乘 %d 去分母" % d, "把含 x 的項移到左邊", "把常數項移到右邊", "兩邊同除以 x 的係數"]
    orig = "(%s)/%d %s %s" % (fx(m, n), d, SYM[s], fx(rr, t))
    lines = "".join("第 %d 步（%s）：%s；" % (i + 1, names[i], sts[i]) for i in range(4))
    stem = "解不等式 %s。小明的解題過程如下：%s其中恰有一步是第一個出現錯誤的，是哪一步？（之後的步驟只依前一步的結果繼續計算）" % (orig, lines)
    ch = cho(["第 %d 步：%s" % (i + 1, sts[i]) for i in range(4)])
    # correct derivation
    cs1 = "%s %s %s" % (fx(m, n), SYM[s], fx(d * rr, d * t))
    cs2 = "%s %s %s" % (fx(cc0, n), SYM[s], fs(d * t))
    cs3 = "%s %s %s" % (fx(cc0, 0), SYM[s], fs(d * t - n))
    s4c = FLIP[s] if cc0 < 0 else s
    cs4 = "x %s %s" % (SYM[s4c], fs(F(d * t - n) / cc0))
    gv = dict(original=orig, m=m, n=n, d=d, r=rr, t=t, symbol=s, steps=sts,
              correct_steps=[cs1, cs2, cs3, cs4])
    steps = ["正確過程：" + "；".join([cs1, cs2, cs3, cs4]),
             "小明第 %d 步開始與正確推導不符（%s），此前各步皆正確" % (e, st1 if e == 1 else sts[e - 1]),
             "答案：第 %d 步" % e]
    return pack(k, seed, stem, "single_choice", LET[e - 1], gv, steps, choices=ch)


def g_k01c(seed):
    k = "ch4_k01c"
    r = rg(k, seed)
    n = r.randint(2, 5)
    p = r.choice([15, 20, 25, 30, 35])
    q = r.choice([8, 10, 12, 15, 18, 20])
    x0 = r.randint(2, 9)
    res = r.randint(1, q)
    B = n * p + q * x0 + res
    stem = ("小美帶了 %d 元去買東西，她先買了 %d 個麵包，每個 %d 元，再買 x 瓶飲料，每瓶 %d 元，"
            "付完錢後還有找零（剩下的錢大於 0 元）。x 最多是多少？") % (B, n, p, q)
    T = F(B - n * p, q)
    val = math.ceil(T) - 1
    assert val == x0
    gv = dict(budget=B, fixed_count=n, fixed_price=p, unit_price=q, inequality="%d + %d x < %d" % (n * p, q, B))
    steps = ["列式：%d×%d + %d x < %d" % (n, p, q, B), "%d x < %d，x < %s" % (q, B - n * p, fs(T)),
             "x 為整數（嚴格小於），最大為 %d" % val]
    return num_pack(k, seed, stem, val, "x 的最大值", gv, steps)


def g_k03(seed):
    k = "ch4_k03"
    r = rg(k, seed)
    p = r.choice([10, 15, 20, 25, 30, 35, 40, 45])
    S = r.randint(5, 60) * 10 + r.choice([0, 0, 5])
    val = math.ceil(F(100 * S, p))
    stem = "某商品降價 %d%%，小華想省下至少 %d 元。若原價為整數元，商品原價最少是多少元？" % (p, S)
    gv = dict(discount_percent=p, min_saving=S)
    steps = ["設原價 x 元，省下 x×%d/100 元" % p, "x×%d/100 ≥ %d，x ≥ %s" % (p, S, fs(F(100 * S, p))),
             "x 為整數，最小為 %d" % val]
    return num_pack(k, seed, stem, val, "原價最少（元）", gv, steps)


def g_k04(seed):
    k = "ch4_k04"
    r = rg(k, seed)
    while True:
        d = r.choice([30, 40, 50, 60, 80])
        M = r.randint(15, 30) * 100
        T = r.randint(2, 12) * 50
        n = math.floor(F(M - T, d)) + 1
        if n <= 30 and M - d * n >= 0:
            break
    stem = ("小宇的帳戶月初有 %d 元，之後每天固定花 %d 元（沒有其他收入）。"
            "第幾天結束時，帳戶餘額會第一次低於 %d 元？") % (M, d, T)
    gv = dict(start=M, daily=d, threshold=T)
    steps = ["第 x 天結束後餘額為 %d - %d x" % (M, d), "%d - %d x < %d，x > %s" % (M, d, T, fs(F(M - T, d))),
             "x 為整數，最小為 %d（第 %d 天餘額 %d 元，仍不低於 %d）" % (n, n - 1, M - d * (n - 1), T)]
    return num_pack(k, seed, stem, n, "第幾天", gv, steps)


def g_k05(seed):
    k = "ch4_k05"
    r = rg(k, seed)
    v1, v2 = r.sample([10, 12, 15, 18, 20, 24, 28], 2)
    H = r.choice([F(1), F(3, 2), F(2), F(5, 2), F(3)])
    val = H * v1 * v2 / (v1 + v2)
    stem = ("小明騎車去郊外，去程時速 %d 公里，回程走同一條路，時速 %d 公里。若來回的騎行時間合計不超過 %s 小時"
            "（不計停留），單程距離最遠是多少公里？（可用分數作答）") % (v1, v2, dec(H))
    gv = dict(outbound_speed=v1, return_speed=v2, max_hours=fs(H))
    L = v1 * v2 // math.gcd(v1, v2)
    steps = ["設單程 x 公里：x/%d + x/%d ≤ %s" % (v1, v2, fs(H)),
             "兩邊同乘 %d：%d x + %d x ≤ %s" % (L, L // v1, L // v2, fs(H * L)),
             "x ≤ %s" % fs(val), "單程最遠 %s 公里" % fs(val)]
    return num_pack(k, seed, stem, val, "單程最遠距離（公里）", gv, steps)


def g_e01(seed):
    k = "ch4_e01"
    r = rg(k, seed)
    while True:
        n = r.randint(2, 5)
        p = r.choice([20, 25, 30, 40, 45, 50, 60])
        q = r.choice([8, 10, 12, 15, 18, 20, 25])
        f = r.choice([F(4, 5), F(17, 20), F(9, 10), F(3, 4), F(7, 10)])
        x0 = r.randint(2, 10)
        cost0 = (n * p + q * x0) * f
        B = math.ceil(cost0) + r.randint(0, max(0, int(q * f) - 2))
        val = math.floor((F(B) / f - n * p) / q)
        if val >= 1:
            break
    pct = int(f * 100)
    stem = ("小玲買 %d 本筆記本，每本原價 %d 元，再買 x 枝筆，每枝原價 %d 元。結帳時全部商品都按原價的 %d%% 計價。"
            "她帶了 %d 元，x 最多是多少？（兩種商品都有買）") % (n, p, q, pct, B)
    gv = dict(fixed_count=n, fixed_price=p, unit_price=q, pay_percent=pct, budget=B)
    steps = ["列式：(%d×%d + %d x)×%d/100 ≤ %d" % (n, p, q, pct, B),
             "%d + %d x ≤ %s" % (n * p, q, fs(F(B) / f)), "x ≤ %s" % fs((F(B) / f - n * p) / q),
             "x 為整數，最大為 %d" % val]
    return num_pack(k, seed, stem, val, "x 的最大值", gv, steps)


def g_l02(seed):
    k = "ch4_l02"
    r = rg(k, seed)
    while True:
        N = r.randint(8, 14)
        ws = r.randint(2, 4)
        d = r.randint(1, 3)
        wl = ws + d
        m = r.randint(1, 3)
        kc = r.randint(2, 5)
        U = m + kc - 1
        if U > N - 1:
            continue
        W = ws * N + d * U + r.randint(0, d - 1)
        xs = [x for x in range(1, N) if x >= m and wl * x + ws * (N - x) <= W]
        if 2 <= len(xs) <= 5:
            break
    stem = ("登山社要準備 %d 支登山杖，長杖每支重 %d 公斤，短杖每支重 %d 公斤，兩種杖都至少要有 1 支。"
            "規定長杖至少 %d 支，且全部登山杖的總重不得超過 %d 公斤。設長杖有 x 支，則短杖有 (%d - x) 支。"
            "請列出所有可能的 x 值。") % (N, wl, ws, m, W, N)
    gv = dict(total_count=N, long_weight=wl, short_weight=ws, min_long=m, max_total_weight=W,
              short_count_rule="%d - x" % N)
    steps = ["總重：%d x + %d(%d - x) ≤ %d" % (wl, ws, N, W), "%d x ≤ %d，x ≤ %s" % (d, W - ws * N, fs(F(W - ws * N, d))),
             "x ≥ %d 且 x ≤ %d（短杖至少 1 支）" % (m, N - 1)]
    for x in xs:
        steps.append("x = %d：長杖 %d 支、短杖 %d 支，總重 %d 公斤" % (x, x, N - x, wl * x + ws * (N - x)))
    fields = [{"key": "x_values", "label": "所有可能的長杖支數 x", "mode": "set"}]
    return pack(k, seed, stem, "multi_field", {"x_values": [str(x) for x in xs]}, gv, steps, fields=fields)


KINDS = {
    "42_b01a": g_b01a, "42_b01b": g_b01b, "42_b01c": g_b01c, "42_b01d": g_b01d,
    "42_b02a": mk_sd("42_b02a", bld_a),
    "42_b02b": mk_sd("42_b02b", bld_b),
    "42_b02c": mk_sd("42_b02c", bld_c),
    "42_b02d": mk_sd("42_b02d", lambda r: bld_d(r, False)),
    "42_b02e": mk_sd("42_b02e", bld_e),
    "42_b02f": mk_sd("42_b02f", bld_f),
    "42_b03": g_b03, "42_b04": g_b04,
    "42_b05a": g_b05a, "42_b05b": g_b05b, "42_b05c": g_b05c,
    "42_m01": g_m01, "42_m02": g_m02,
    "ch4_c04": g_c04, "ch4_c05": g_c05, "ch4_c06": g_c06,
    "ch4_u03": g_u03, "ch4_u04": g_u04,
    "ch4_k01c": g_k01c,
    "ch4_k02a": mk_sol("ch4_k02a", bld_k2a),
    "ch4_k02b": mk_sol("ch4_k02b", bld_k2b),
    "ch4_k02c": mk_sol("ch4_k02c", lambda r: bld_d(r, True)),
    "ch4_k02d": mk_sol("ch4_k02d", bld_k2d),
    "ch4_k03": g_k03, "ch4_k04": g_k04, "ch4_k05": g_k05,
    "ch4_e01": g_e01, "ch4_l02": g_l02,
}


def generate(kind, seed):
    if kind not in KINDS:
        raise ValueError("unknown kind: " + str(kind))
    return KINDS[kind](seed)