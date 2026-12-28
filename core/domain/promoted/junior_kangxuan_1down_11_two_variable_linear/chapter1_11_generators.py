import zlib
from fractions import Fraction as F
from random import Random


def _rng(kind, seed):
    return Random(zlib.crc32(kind.encode("utf-8")) * 1000003 + int(seed))


def fs(v):
    v = F(v)
    return str(v.numerator) if v.denominator == 1 else "%d/%d" % (v.numerator, v.denominator)


def body(c, v):
    c = abs(F(c))
    if v == "":
        return fs(c)
    if c == 1:
        return v
    return (fs(c) if c.denominator == 1 else "(" + fs(c) + ")") + v


def render(terms, sp=False):
    terms = [(F(c), v) for c, v in terms if F(c) != 0]
    if not terms:
        return "0"
    o = ""
    for i, (c, v) in enumerate(terms):
        neg = c < 0
        if i == 0:
            o += ("-" if neg else "")
        else:
            o += (" - " if neg else " + ") if sp else ("-" if neg else "+")
        o += body(c, v)
    return o


def lin(a, b, c=0, sp=False, vx="x", vy="y"):
    return render([(a, vx), (b, vy), (c, "")], sp)


def nz(r, lo, hi):
    while True:
        v = r.randint(lo, hi)
        if v:
            return v


def out(kind, seed, stem, mode, answer, givens, steps, fields=None, choices=None, table=None):
    return dict(kind=kind, seed=seed, stem=stem, answer_mode=mode, answer=answer,
                givens=givens, reference_steps=steps, fields=fields,
                choices=choices, table_data=table)


def num_out(kind, seed, stem, val, givens, steps, label="答案"):
    return out(kind, seed, stem, "multi_field", {"part_1": fs(val)}, givens, steps,
               fields=[{"key": "part_1", "label": label, "mode": "numeric"}])


def expr_out(kind, seed, stem, ans, givens, steps, label="化簡後的式子"):
    return out(kind, seed, stem, "multi_field", {"part_1": ans}, givens, steps,
               fields=[{"key": "part_1", "label": label, "mode": "expression"}])


def mc_out(kind, seed, r, stem, correct, wrong, givens, steps):
    texts = [correct] + list(wrong)
    assert len(set(texts)) == len(texts) and len(texts) in (3, 4)
    idx = list(range(len(texts)))
    r.shuffle(idx)
    L = "ABCD"
    choices = [{"label": L[i], "text": texts[j]} for i, j in enumerate(idx)]
    return out(kind, seed, stem, "single_choice", L[idx.index(0)], givens, steps, choices=choices)


def yn_out(kind, seed, stem, truth, givens, steps):
    choices = [{"label": "A", "text": "正確"}, {"label": "B", "text": "錯誤"}]
    return out(kind, seed, stem, "single_choice", "A" if truth else "B", givens, steps, choices=choices)


SC = [("原子筆", "支", "筆記本", "本"), ("蘋果", "顆", "橘子", "顆"), ("飲料", "杯", "餅乾", "包"),
      ("便當", "個", "湯品", "碗"), ("鉛筆", "支", "橡皮擦", "個"), ("麵包", "個", "牛奶", "瓶")]


def two_rates(r):
    a = r.randint(3, 30)
    b = r.randint(3, 30)
    while b == a:
        b = r.randint(3, 30)
    return a, b


def k_b01a(kind, seed, r):
    n1, u1, n2, u2 = r.choice(SC)
    a, b = two_rates(r)
    stem = "%s每%s %d 元,%s每%s %d 元。小宇買了 x %s%s和 y %s%s,共需付多少元?請用 x、y 的式子表示。" % (
        n1, u1, a, n2, u2, b, u1, n1, u2, n2)
    return expr_out(kind, seed, stem, lin(a, b), {"a": a, "b": b}, ["總價 = %d×x + %d×y" % (a, b)], "總金額(元)")


def k_b01b(kind, seed, r):
    n1, u1, n2, u2 = r.choice(SC)
    while True:
        a, b = two_rates(r)
        c, d, k = r.randint(1, 5), r.randint(1, 5), r.randint(5, 30)
        const = a * c - b * d + k
        if const != 0:
            break
    stem = "%s每%s %d 元,%s每%s %d 元。小宇買了 (x+%d) %s%s和 (y-%d) %s%s,另付運費 %d 元。請把總金額化簡成 x、y 的式子。" % (
        n1, u1, a, n2, u2, b, c, u1, n1, d, u2, n2, k)
    return expr_out(kind, seed, stem, lin(a, b, const), {"a": a, "b": b, "c": c, "d": d, "fee": k},
                    ["%d(x+%d)+%d(y-%d)+%d" % (a, c, b, d, k), "展開並合併常數得 " + lin(a, b, const)], "總金額(元)")


def dtext(n):
    ip, fp = divmod(abs(n), 10)
    return ("-" if n < 0 else "") + "%d.%d" % (ip, fp)


def k_b02(kind, seed, r):
    while True:
        e1 = (nz(r, -5, 5), nz(r, -5, 5), r.randint(-9, 9))
        e2 = (nz(r, -5, 5), nz(r, -5, 5), r.randint(-9, 9))
        if e1 != e2:
            break
    p1 = (F(-r.randint(1, 5)), F(r.randint(1, 6)))
    p2 = (F(r.randint(1, 6)), F(-r.randint(1, 5)))
    dn = r.choice([2, 4, 5, 6, 8, 15, 25, -5, -15, -25, -2, -4, -6])
    p3 = (F(dn, 10), F(r.randint(-4, 4)))
    while True:
        x4 = F(nz(r, -5, 5), r.choice([2, 3, 4, 5]))
        y4 = F(nz(r, -5, 5), r.choice([2, 3, 4, 5]))
        if x4.denominator > 1 and y4.denominator > 1:
            break
    pairs = [p1, p2, p3, p4 := (x4, y4)]
    xt = [fs(p1[0]), fs(p2[0]), dtext(dn), fs(x4)]
    yt = [fs(p1[1]), fs(p2[1]), fs(p3[1]), fs(y4)]
    ev = lambda e, p: e[0] * p[0] + e[1] * p[1] + e[2]
    cols = ["第%d組" % (i + 1) for i in range(4)]
    la = "A=" + lin(*e1)
    lb = "B=" + lin(*e2)
    rows = [{"label": "x", "cells": xt}, {"label": "y", "cells": yt},
            {"label": la, "cells": ["?"] * 4}, {"label": lb, "cells": ["?"] * 4}]
    txt = "\n".join([" | ".join(["列"] + cols)] + [" | ".join([w["label"]] + w["cells"]) for w in rows])
    stem = "已知 A=%s,B=%s。依下表給的 x、y 值,求 A、B 的值(? 為要填的格子)。\n%s" % (lin(*e1, sp=True), lin(*e2, sp=True), txt)
    fields, ans = [], {}
    for ri, (nm, e) in enumerate([("A", e1), ("B", e2)]):
        for j in range(4):
            k = "%s_%d" % (nm, j + 1)
            fields.append({"key": k, "label": "第%d組時 %s 的值" % (j + 1, nm), "mode": "numeric"})
            ans[k] = fs(ev(e, pairs[j]))
    return out(kind, seed, stem, "multi_field", ans, {"A": e1, "B": e2, "pairs": [(fs(a), fs(b)) for a, b in pairs]},
               ["把各組 x、y 代入 A、B 計算"], fields=fields, table={"columns": cols, "rows": rows})


def k_b03a(kind, seed, r):
    while True:
        vs = [r.choice("xy") for _ in range(6)]
        if 2 <= vs.count("x") <= 4:
            pass
        else:
            continue
        mags = [r.randint(1, 9) for _ in range(6)]
        terms = [((-1) ** i * mags[i], vs[i]) for i in range(6)]
        cx = sum(c for c, v in terms if v == "x")
        cy = sum(c for c, v in terms if v == "y")
        if cx and cy:
            break
    return expr_out(kind, seed, "化簡:" + render(terms, True), lin(cx, cy), {"terms": terms},
                    ["x 項係數合計 %d" % cx, "y 項係數合計 %d" % cy])


def k_b03b(kind, seed, r):
    k = r.choice([-6, -5, -4, -3, -2, 2, 3, 4, 5, 6])
    a, b, c = nz(r, -7, 7), nz(r, -7, 7), nz(r, -9, 9)
    return expr_out(kind, seed, "化簡:%d(%s)" % (k, lin(a, b, c, True)), lin(k * a, k * b, k * c),
                    {"k": k, "inner": (a, b, c)}, ["每一項都乘以 %d" % k])


def two_exprs(r, lo=-7, hi=7):
    return (nz(r, lo, hi), nz(r, lo, hi), nz(r, -9, 9)), (nz(r, lo, hi), nz(r, lo, hi), nz(r, -9, 9))


def k_b03c(kind, seed, r):
    while True:
        A, B = two_exprs(r)
        if A[0] + B[0] and A[1] + B[1]:
            break
    return expr_out(kind, seed, "化簡:(%s)+(%s)" % (lin(*A, sp=True), lin(*B, sp=True)),
                    lin(A[0] + B[0], A[1] + B[1], A[2] + B[2]), {"A": A, "B": B}, ["去括號後合併同類項"])


def k_b03d(kind, seed, r):
    while True:
        A, B = two_exprs(r, -6, 6)
        p = r.randint(2, 5)
        q = r.randint(2, 5)
        if p == q:
            continue
        res = [p * A[i] - q * B[i] for i in range(3)]
        if res[0] and res[1]:
            break
    return expr_out(kind, seed, "化簡:%d(%s)-%d(%s)" % (p, lin(*A, sp=True), q, lin(*B, sp=True)),
                    lin(*res), {"p": p, "q": q, "A": A, "B": B}, ["分別分配 %d 與 -%d" % (p, q), "合併同類項"])


def k_b03e(kind, seed, r):
    while True:
        A, B = two_exprs(r, -5, 5)
        m = r.choice([-3, -2, 2, 3])
        q = r.randint(2, 4)
        res = [m * (A[i] - q * B[i]) for i in range(3)]
        if res[0] and res[1]:
            break
    return expr_out(kind, seed, "化簡:%d[%s-%d(%s)]" % (m, lin(*A, sp=True), q, lin(*B, sp=True)),
                    lin(*res), {"m": m, "q": q, "A": A, "B": B}, ["先化簡小括號", "再乘以中括號外的 %d" % m])


def k_b03f(kind, seed, r):
    from math import gcd
    def fr(d):
        while True:
            n = nz(r, -7, 7)
            if gcd(abs(n), d) == 1:
                return F(n, d)
    while True:
        d1, d2 = r.sample([2, 3, 4, 5, 6], 2)
        A = (fr(d1), fr(d1), nz(r, -6, 6))
        B = (fr(d2), fr(d2), nz(r, -6, 6))
        s = [A[i] + B[i] for i in range(3)]
        if s[0] and s[1]:
            break
    return expr_out(kind, seed, "化簡:(%s)+(%s)" % (lin(*A, sp=True), lin(*B, sp=True)), lin(*s),
                    {"A": [fs(v) for v in A], "B": [fs(v) for v in B]}, ["通分後合併同類項"])


def k_b04(kind, seed, r):
    dep, ind = r.choice([("y", "x"), ("x", "y")])
    a, b, s = r.randint(2, 6), r.randint(1, 9), r.choice([1, -1])
    eq = "%s=%d%s%s%d" % (dep, a, ind, "+" if s > 0 else "-", b)
    t = lambda d, i, sg: "%s 比 %s 的 %d 倍%s %d" % (d, i, a, "多" if sg > 0 else "少", b)
    return mc_out(kind, seed, r, "已知 %s,下列哪一個敘述正確?" % eq, t(dep, ind, s),
                  [t(ind, dep, s), t(dep, ind, -s), t(ind, dep, -s)], {"eq": eq}, ["把等號左邊的量當作被比較的量,右邊 %d%s%s%d 逐項翻成文字" % (a, ind, "+" if s > 0 else "-", b)])


def k_b05a(kind, seed, r):
    n1, u1, n2, u2 = r.choice(SC)
    a, b = two_rates(r)
    x0, y0 = r.randint(1, 8), r.randint(1, 8)
    T = a * x0 + b * y0
    stem = "%s每%s %d 元,%s每%s %d 元。小美買了 x %s%s和 y %s%s,剛好花了 %d 元。請列出 x、y 的二元一次方程式。" % (
        n1, u1, a, n2, u2, b, u1, n1, u2, n2, T)
    return out(kind, seed, stem, "multi_field", {"part_1": "%s=%d" % (lin(a, b), T)},
               {"a": a, "b": b, "total": T, "hidden_pair": (x0, y0)}, ["%d x + %d y = %d" % (a, b, T)],
               fields=[{"key": "part_1", "label": "二元一次方程式", "mode": "equation"}])


def k_b05b(kind, seed, r):
    n1, u1, n2, u2 = r.choice(SC)
    while True:
        a, b = two_rates(r)
        x0, y0 = r.randint(2, 8), r.randint(2, 8)
        T = a * x0 + b * y0
        cand = {(y0, x0), (x0 + 1, y0), (x0, y0 + 1), (x0 - 1, y0), (x0, y0 - 1), (x0 + 1, y0 + 1), (x0 + 2, y0)}
        cand = [p for p in cand if p != (x0, y0) and p[0] > 0 and p[1] > 0 and a * p[0] + b * p[1] != T]
        if len(cand) >= 3:
            break
    cand.sort()
    wr = r.sample(cand, 3)
    f = lambda p: "x=%d,y=%d" % p
    stem = "%s每%s %d 元,%s每%s %d 元。小美買了 x %s%s和 y %s%s(x、y 為正整數),共花 %d 元。下列哪一組可能是 x、y 的值?" % (
        n1, u1, a, n2, u2, b, u1, n1, u2, n2, T)
    return mc_out(kind, seed, r, stem, f((x0, y0)), [f(p) for p in wr], {"a": a, "b": b, "total": T},
                  ["代入 %d x + %d y 檢查是否等於 %d" % (a, b, T)])


def k_b06(kind, seed, r):
    a, b = nz(r, -6, 6), nz(r, -6, 6)
    c = r.randint(-12, 20)
    g = [None] * 4
    v = [F(nz(r, -3, 4)), F(nz(r, -3, 4)), F(nz(r, -3, 3), 2) if r.random() < .5 else F(r.choice([1, 2, -1, -2]), 3),
         F(nz(r, -5, 5), 2)]
    while v[2].denominator == 1:
        v[2] = F(nz(r, -5, 5), 2)
    while v[3].denominator == 1:
        v[3] = F(nz(r, -5, 5), 2)
    xs, ys, ans, fields = [], [], {}, []
    for j in range(4):
        if j % 2 == 0:
            x = v[j]
            y = (c - a * x) / F(b)
            xs.append(fs(x)); ys.append("?")
            k = "c%d_y" % (j + 1)
            fields.append({"key": k, "label": "第%d組的 y 值" % (j + 1), "mode": "numeric"}); ans[k] = fs(y)
        else:
            y = v[j]
            x = (c - b * y) / F(a)
            ys.append(fs(y)); xs.append("?")
            k = "c%d_x" % (j + 1)
            fields.append({"key": k, "label": "第%d組的 x 值" % (j + 1), "mode": "numeric"}); ans[k] = fs(x)
    cols = ["第%d組" % (i + 1) for i in range(4)]
    rows = [{"label": "x", "cells": xs}, {"label": "y", "cells": ys}]
    eq = "%s=%d" % (lin(a, b), c)
    txt = "\n".join([" | ".join(["列"] + cols)] + [" | ".join([w["label"]] + w["cells"]) for w in rows])
    stem = "二元一次方程式 %s 的四組解如下表,請把 ? 的值求出來。\n%s" % (eq, txt)
    return out(kind, seed, stem, "multi_field", ans, {"a": a, "b": b, "c": c}, ["把已知的值代入 %s 後解一元一次方程式" % eq],
               fields=fields, table={"columns": cols, "rows": rows})


def k_m01(kind, seed, r):
    a, b = r.randint(1, 4), r.randint(1, 4)
    p, q = two_rates(r)
    T = a * p + b * q
    k = r.randint(2, 5)
    P = (k * T // 100 + 1) * 100
    stem = "買 %d 支筆和 %d 本筆記本共 %d 元。若照同樣的搭配買 %d 組,並付 %d 元,應找回多少元?" % (a, b, T, k, P)
    return num_out(kind, seed, stem, P - k * T, {"a": a, "b": b, "bundle": T, "k": k, "pay": P, "p": p, "q": q},
                   ["%d 組的價錢 = %d × %d = %d" % (k, k, T, k * T), "找回 = %d - %d" % (P, k * T)], "找回金額(元)")


def sols(c1, c2, N):
    return [(m, (N - c1 * m) // c2) for m in range(1, N // c1 + 1) if N - c1 * m > 0 and (N - c1 * m) % c2 == 0]


def box_params(r):
    while True:
        c1, c2 = r.randint(8, 15), r.randint(3, 7)
        N = r.randint(60, 120)
        p1, p2 = r.randint(20, 45), r.randint(8, 25)
        S = sols(c1, c2, N)
        if 2 <= len(S) <= 6:
            yield c1, c2, N, p1, p2, S
            return


def k_m02a(kind, seed, r):
    while True:
        c1, c2, N, p1, p2, S = next(box_params(r))
        cost = lambda s: s[0] * p1 + s[1] * p2
        pr = [(s, t) for s in S for t in S if s != t and cost(s) != cost(t)]
        if pr:
            break
    s, t = r.choice(pr)
    stem = ("倉庫要把 %d 件貨物剛好裝滿大箱與小箱。大箱每個可裝 %d 件、費用 %d 元;小箱每個可裝 %d 件、費用 %d 元。\n"
            "方案甲:大箱 %d 個、小箱 %d 個。\n方案乙:大箱 %d 個、小箱 %d 個。\n哪一個方案花費較少?") % (
        N, c1, p1, c2, p2, s[0], s[1], t[0], t[1])
    ca, cb = cost(s), cost(t)
    corr = "方案甲較省" if ca < cb else "方案乙較省"
    wr = ["方案乙較省" if ca < cb else "方案甲較省", "兩個方案花費相同"]
    return mc_out(kind, seed, r, stem, corr, wr, {"c1": c1, "c2": c2, "N": N, "p1": p1, "p2": p2, "costs": (ca, cb)},
                  ["甲:%d×%d+%d×%d=%d" % (s[0], p1, s[1], p2, ca), "乙:%d×%d+%d×%d=%d" % (t[0], p1, t[1], p2, cb)])


def k_m02b(kind, seed, r):
    while True:
        c1, c2, N, p1, p2, S = next(box_params(r))
        cs = sorted(s[0] * p1 + s[1] * p2 for s in S)
        if cs[0] < cs[1]:
            break
    best = min(S, key=lambda s: s[0] * p1 + s[1] * p2)
    stem = ("倉庫要把 %d 件貨物剛好裝滿大箱與小箱,兩種箱子都至少用 1 個。大箱每個可裝 %d 件、費用 %d 元;"
            "小箱每個可裝 %d 件、費用 %d 元。花費最少時,大箱、小箱各用幾個?總費用是多少元?") % (N, c1, p1, c2, p2)
    ans = {"big": str(best[0]), "small": str(best[1]), "cost": str(best[0] * p1 + best[1] * p2)}
    fields = [{"key": "big", "label": "大箱個數", "mode": "numeric"}, {"key": "small", "label": "小箱個數", "mode": "numeric"},
              {"key": "cost", "label": "最少總費用(元)", "mode": "numeric"}]
    return out(kind, seed, stem, "multi_field", ans, {"c1": c1, "c2": c2, "N": N, "p1": p1, "p2": p2, "all_solutions": S},
               ["列出 %d m + %d n = %d 的所有正整數解" % (c1, c2, N), "逐一計算費用並比較"], fields=fields)


def k_c01(kind, seed, r):
    a, b, c = r.randint(2, 9), r.randint(2, 9), r.randint(1, 20)
    forms = [(lin(a, b) + "=" + str(c), True), ("y=" + lin(a, 0, b), True), ("%dx=%dy+%d" % (a, b, c), True),
             (lin(a, b, -c) + "=0", True), (lin(a, b, c), False), ("xy+%dx=%d" % (a, c), False),
             ("x^2+%dy=%d" % (b, c), False), ("%dx+%d=%d" % (a, b, c), False), ("%dx+%d/y=%d" % (a, b, c), False)]
    e, t = r.choice(forms)
    return yn_out(kind, seed, "判斷:「%s」是二元一次方程式。" % e, t, {"expr": e},
                  ["二元一次方程式需有等號、含兩個未知數且每項次數不超過 1"])


def k_c02(kind, seed, r):
    a, b, c = nz(r, -9, 9), nz(r, -9, 9), r.randint(-15, 20)
    eq = "%s=%d" % (lin(a, b), c)
    if r.random() < .5:
        st, t = "此方程式有無限多組解。", True
    else:
        st, t = "此方程式恰有 %d 組解。" % r.randint(1, 4), False
    return yn_out(kind, seed, "方程式 %s 中,x、y 可以是任意實數。判斷:%s" % (eq, st), t, {"eq": eq},
                  ["任選 x 都可求出對應的 y,所以有無限多組解"])


def k_c04(kind, seed, r):
    p, q = r.sample(range(2, 10), 2)
    rr = r.randint(3, 30)
    k = r.randint(2, 4)
    opts = [("%s=%d" % (lin(p, q, 0, False, "a", "b"), rr), True),
            ("%s=%d" % (lin(k * p, k * q, 0, False, "a", "b"), k * rr), True),
            ("%da=%d-%db" % (p, rr, q), True),
            ("%s=%d" % (lin(q, p, 0, False, "a", "b"), rr), False),
            ("%da-%db=%d" % (p, q, rr), False),
            ("%s=%d" % (lin(k * p, k * q, 0, False, "a", "b"), rr), False)]
    e, t = r.choice(opts)
    stem = "若 (x,y)=(a,b) 是方程式 %s=%d 的一組解,判斷:「%s」一定成立。" % (lin(p, q), rr, e)
    return yn_out(kind, seed, stem, t, {"p": p, "q": q, "r": rr}, ["解代入後得 %da+%db=%d" % (p, q, rr), "比較各式是否與它等價"])


def k_u02(kind, seed, r):
    while True:
        a, b, c = r.randint(2, 9), r.randint(2, 9), r.randint(20, 70)
        n = sum(1 for x in range(1, c) if c - a * x > 0 and (c - a * x) % b == 0)
        if 2 <= n <= 6:
            break
    w2 = n - 1
    texts = ["%d 組" % n, "%d 組" % (n + 1), "%d 組" % w2, "無限多組"]
    return mc_out(kind, seed, r, "方程式 %s=%d 的正整數解 (x,y) 共有幾組?" % (lin(a, b), c), texts[0], texts[1:],
                  {"a": a, "b": b, "c": c}, ["x 從 1 起逐一代入,檢查 y 是否為正整數"])


def k_k01a(kind, seed, r):
    g = r.randint(2, 4)
    p0, q0, r0 = r.randint(1, 5), nz(r, -5, 5), nz(r, -6, 8)
    k = r.choice([-4, -3, -2, 2, 3, 4])
    m = nz(r, -9, 9)
    stem = "已知 %s=%d,求 %s 的值。" % (lin(g * p0, g * q0), g * r0, lin(k * p0, k * q0, m, True))
    return num_out(kind, seed, stem, k * r0 + m, {"g": g, "base": (p0, q0, r0), "k": k, "m": m},
                   ["兩邊同除以 %d 得 %s=%d" % (g, lin(p0, q0), r0), "乘以 %d 再加 %d" % (k, m)])


def k_k01b(kind, seed, r):
    a, b = nz(r, -5, 5), nz(r, -5, 5)
    x0, y0 = r.randint(-4, 4), r.randint(-4, 4)
    c, d = nz(r, 2, 5), nz(r, -6, 6)
    V = a * x0 + b * y0
    s, e = r.choice([-5, -4, -3, -2, 2, 3, 4, 5]), nz(r, -9, 9)
    form = render([(c, "m"), (d, "")])
    stem = "已知 x=%d、y=%d 是方程式 %s=%s 的解(m 為常數)。求 %d(%s)%s%d 的值。" % (
        x0, y0, lin(a, b), form, s, form, "+" if e > 0 else "-", abs(e))
    return num_out(kind, seed, stem, s * V + e, {"a": a, "b": b, "x": x0, "y": y0, "c": c, "d": d, "e": e, "s": s},
                   ["代入得 %s = %d" % (form, V), "所求 = %d×(%d)+(%d)" % (s, V, e)])


KINDS = {"11_b01a": k_b01a, "11_b01b": k_b01b, "11_b02": k_b02, "11_b03a": k_b03a, "11_b03b": k_b03b,
         "11_b03c": k_b03c, "11_b03d": k_b03d, "11_b03e": k_b03e, "11_b03f": k_b03f, "11_b04": k_b04,
         "11_b05a": k_b05a, "11_b05b": k_b05b, "11_b06": k_b06, "11_m01": k_m01, "11_m02a": k_m02a,
         "11_m02b": k_m02b, "ch1_c01": k_c01, "ch1_c02": k_c02, "ch1_c04": k_c04, "ch1_u02": k_u02,
         "ch1_k01a": k_k01a, "ch1_k01b": k_k01b}


def generate(kind, seed):
    if kind not in KINDS:
        raise ValueError("unknown kind: %s" % kind)
    return KINDS[kind](kind, seed, _rng(kind, seed))
