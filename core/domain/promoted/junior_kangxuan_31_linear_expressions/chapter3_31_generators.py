"""Grade 7 algebra question templates: pure stdlib, deterministic, exact Fractions."""
from fractions import Fraction as F
from random import Random

KINDS = [
    "31_b01a", "31_b01b", "31_b01c", "31_b01d", "31_b01e", "31_b01f",
    "31_b02a", "31_b02b", "31_b02c", "31_b03", "31_b04",
    "31_b05a", "31_b05b", "31_b05c", "31_b05d", "31_b05e", "31_b05f", "31_b05g", "31_b05h",
    "31_b06a", "31_b06b", "31_b06c", "31_b07", "31_m01", "31_m02",
    "ch3_c01", "ch3_c02", "ch3_c05", "ch3_c06",
    "ch3_u01", "ch3_u02", "ch3_u03", "ch3_k01",
]

PTS = [F(-2), F(0), F(1), F(3)]
PTS5 = [F(-2), F(0), F(1), F(3), F(5)]


# ---------------------------------------------------------------- helpers
def fs(q):
    q = F(q)
    return str(q.numerator) if q.denominator == 1 else "%d/%d" % (q.numerator, q.denominator)


def pn(q):
    s = fs(q)
    return "(" + s + ")" if F(q) < 0 else s


def tx(c):
    c = F(c)
    m = abs(c)
    if m == 1:
        body = "x"
    elif m.denominator == 1:
        body = "%dx" % m.numerator
    else:
        body = "(%d/%d)x" % (m.numerator, m.denominator)
    return ("-" if c < 0 else "") + body


def poly(terms, sp=False):
    out = ""
    for c, isx in terms:
        c = F(c)
        if c == 0:
            continue
        body = tx(abs(c)) if isx else fs(abs(c))
        if out == "":
            out = ("-" if c < 0 else "") + body
        else:
            sign = "-" if c < 0 else "+"
            out += (" %s " % sign if sp else sign) + body
    return out or "0"


def lin(a, b, sp=False):
    return poly([(a, True), (b, False)], sp)


def nz(r, lo, hi):
    return r.choice([i for i in range(-hi, hi + 1) if abs(i) >= lo])


def proper(r, qmax=9):
    from math import gcd
    ps = [(p, q) for q in range(2, qmax + 1) for p in range(1, q) if gcd(p, q) == 1]
    return r.choice(ps)


def _E(stem, a, b, f, params, steps):
    for x in PTS:
        assert f(x) == a * x + b
    return dict(
        stem=stem + "\n請以最簡式表示（含 x 的式子）。",
        answer_mode="multi_field",
        answer={"expr": lin(a, b)},
        givens={"params": params,
                "check_points": [{"x": fs(x), "value": fs(f(x))} for x in PTS]},
        reference_steps=steps,
        fields=[{"key": "expr", "label": "化簡後的式子", "mode": "expression"}],
    )


def _N(stem, val, givens, steps, label="答案"):
    return dict(stem=stem, answer_mode="multi_field", answer={"v": fs(val)},
                givens=givens, reference_steps=steps,
                fields=[{"key": "v", "label": label, "mode": "numeric"}])


def _SC(stem, opts, ai, givens, steps):
    assert len(set(opts)) == len(opts)
    return dict(stem=stem, answer_mode="single_choice", answer="ABCDEF"[ai],
                givens=givens, reference_steps=steps,
                choices=[{"label": "ABCDEF"[i], "text": t} for i, t in enumerate(opts)])


def _tf(claim, f, g, params, steps):
    truth = all(f(x) == g(x) for x in PTS5)
    return dict(
        stem="判斷下列敘述是否正確：\n" + claim,
        answer_mode="single_choice", answer="A" if truth else "B",
        givens={"params": params,
                "check_points": [{"x": fs(x), "lhs": fs(f(x)), "rhs": fs(g(x))} for x in PTS5]},
        reference_steps=steps,
        choices=[{"label": "A", "text": "是，正確"}, {"label": "B", "text": "否，不正確"}])


# ---------------------------------------------------------------- 31_b01
def g_b01a(r):
    k = r.randint(2, 9)
    s = r.choice(["x × (-%d)" % k, "(-%d) × x" % k])
    return _E("化簡：" + s, F(-k), F(0), lambda x: x * (-k), {"k": -k},
              ["變數乘負整數，係數為該負整數", "省略乘號寫成 -%dx" % k])


def g_b01b(r):
    k = r.randint(2, 12)
    s = r.choice(["%d × x" % k, "x × %d" % k])
    return _E("化簡（省略乘號）：" + s, F(k), F(0), lambda x: k * x, {"k": k},
              ["係數與變數相乘，省略乘號", "寫成 %dx" % k])


def g_b01c(r):
    p, q = proper(r)
    c = r.randint(1, 9)
    return _E("化簡：(-%d/%d) × x - %d" % (p, q, c), F(-p, q), F(-c),
              lambda x: F(-p, q) * x - c, {"p": p, "q": q, "c": c},
              ["(-%d/%d)×x 寫成 -(%d/%d)x" % (p, q, p, q), "再減 %d" % c])


def g_b01d(r):
    p, q = proper(r)
    c = r.randint(1, 9)
    return _E("化簡：%d + x × (%d/%d)" % (c, p, q), F(p, q), F(c),
              lambda x: c + x * F(p, q), {"p": p, "q": q, "c": c},
              ["x×(%d/%d) 寫成 (%d/%d)x" % (p, q, p, q), "與常數相加"])


def g_b01e(r):
    n = r.randint(2, 9)
    c = r.randint(1, 9)
    return _E("化簡：%d + x ÷ %d" % (c, n), F(1, n), F(c),
              lambda x: c + x / n, {"n": n, "c": c},
              ["x÷%d = (1/%d)x" % (n, n), "與常數相加"])


def g_b01f(r):
    n = r.randint(2, 9)
    c = r.randint(1, 9)
    return _E("化簡：x ÷ (-%d) - %d" % (n, c), F(-1, n), F(-c),
              lambda x: x / (-n) - c, {"n": n, "c": c},
              ["x÷(-%d) = -(1/%d)x" % (n, n), "再減 %d" % c])


# ---------------------------------------------------------------- 31_b02
def g_b02a(r):
    k = r.randint(2, 5)
    d = r.randint(1, 8)
    m = r.randint(1, 5)
    stem = ("小昕今年 x 歲。爸爸的年齡是小昕的 %d 倍再多 %d 歲，妹妹比小昕小 %d 歲。"
            "請用 x 分別表示爸爸與妹妹今年的年齡。" % (k, d, m))
    ans = {"dad": lin(k, d), "sis": lin(1, -m)}
    pts = [{"x": fs(x), "dad": fs(k * x + d), "sis": fs(x - m)} for x in PTS]
    return dict(stem=stem, answer_mode="multi_field", answer=ans,
                givens={"params": {"k": k, "d": d, "m": m}, "check_points": pts},
                reference_steps=["爸爸 = %d×x + %d" % (k, d), "妹妹 = x - %d" % m],
                fields=[{"key": "dad", "label": "爸爸的年齡", "mode": "expression"},
                        {"key": "sis", "label": "妹妹的年齡", "mode": "expression"}])


def g_b02b(r):
    a, b = r.choice([(10, 5), (50, 10), (5, 1), (10, 1), (50, 5)])
    n = r.randint(3, 9)
    return _E("錢包裡有 %d 元硬幣 x 枚，另外有 %d 元硬幣 %d 枚。請用 x 表示錢包內硬幣的總金額（元）。" % (a, b, n),
              F(a), F(b * n), lambda x: a * x + b * n, {"a": a, "b": b, "n": n},
              ["%d 元硬幣總額 %dx" % (a, a), "%d 元硬幣總額 %d" % (b, b * n), "相加"])


def g_b02c(r):
    item, box, unit = r.choice([("筆", "盒", "支"), ("貼紙", "包", "張"), ("餅乾", "袋", "片")])
    k = r.randint(3, 12)
    d = r.randint(1, 9)
    if r.random() < 0.5:
        txt = "另外多送 %d %s" % (d, unit)
        dd = d
    else:
        txt = "其中已用掉 %d %s" % (d, unit)
        dd = -d
    return _E("每%s有 %d %s%s，買了 x %s，%s。請用 x 表示現在共有幾%s。" % (box, k, unit, item, box, txt, unit),
              F(k), F(dd), lambda x: k * x + dd, {"k": k, "d": dd},
              ["x %s共 %dx %s" % (box, k, unit), "再調整 %+d" % dd])


# ---------------------------------------------------------------- 31_b03
def g_b03(r):
    while True:
        ex = [(nz(r, 1, 5), nz(r, 1, 9)) for _ in range(3)]
        if len(set(ex)) == 3:
            break
    v1 = F(-r.randint(1, 4))
    p, q = r.choice([(1, 2), (1, 3), (2, 3), (1, 4), (3, 4), (1, 5), (2, 5)])
    v2 = F(p, q)
    while True:
        ds = r.choice(["0.4", "0.5", "0.25", "1.5", "0.2", "0.6", "0.75", "0.8"])
        if F(ds) != v2:
            break
    vals = [v1, v2, F(ds)]
    heads = ["x = " + fs(v1), "x = %d/%d" % (p, q), "x = " + ds]
    rows, fields, ans = [], [], {}
    for i, (a, b) in enumerate(ex):
        row = [lin(a, b, True)]
        for j, v in enumerate(vals):
            val = a * v + b
            if i == j:
                row.append(fs(val))
            else:
                key = "r%dc%d" % (i + 1, j + 1)
                row.append("[" + key + "]")
                ans[key] = fs(val)
                fields.append({"key": key, "label": "第%d列、%s 的值" % (i + 1, heads[j]), "mode": "numeric"})
        rows.append(row)
    stem = "下表列出三個式子在不同 x 值時的值，對角線的三格已填好。請算出標示 [rXcY]（第X列第Y欄）的六個空格。"
    return dict(stem=stem, answer_mode="multi_field", answer=ans,
                givens={"expressions": [lin(a, b) for a, b in ex], "x_values": [fs(v) for v in vals]},
                reference_steps=["把各欄的 x 值代入該列的式子", "分數與小數都以精確值計算"],
                fields=fields, table_data={"headers": ["式子"] + heads, "rows": rows})


# ---------------------------------------------------------------- 31_b04
def g_b04(r):
    p, q = r.choice([(9, 5), (5, 4), (3, 2), (7, 4), (4, 3), (5, 2), (3, 4)])
    c = r.choice([32, 20, 15, 8, -12, -5])
    t = nz(r, 1, 30)
    val = F(p, q) * t + c
    stem = ("某換算公式為 y = (%d/%d) × s %s %d。當 s = %d 時，y 的值是多少？（可寫分數或等值小數）"
            % (p, q, "+" if c > 0 else "-", abs(c), t))
    return _N(stem, val, {"p": p, "q": q, "c": c, "s": t},
              ["把 s = %d 代入" % t, "先算 (%d/%d)×%s，再加上常數" % (p, q, pn(t))], "y 的值")


# ---------------------------------------------------------------- 31_b05
def g_b05a(r):
    a = nz(r, 2, 7)
    b = r.randint(2, 5)
    c = r.randint(2, 5)
    parts = ["(%d)" % a, "(%dx)" % b, "%d" % c]
    r.shuffle(parts)
    return _E("化簡：" + " × ".join(parts), F(a * b * c), F(0), lambda x: a * (b * x) * c,
              {"a": a, "b": b, "c": c}, ["係數相乘：%d×%d×%d = %d" % (a, b, c, a * b * c), "保留 x"])


def g_b05b(r):
    k = r.randint(2, 9)
    p, q = r.choice([(2, 3), (3, 4), (4, 5), (3, 2), (5, 3), (5, 2), (2, 5)])
    return _E("化簡：%dx ÷ (-%d/%d)" % (k, p, q), F(-k * q, p), F(0),
              lambda x: (k * x) / F(-p, q), {"k": k, "p": p, "q": q},
              ["除以 (-%d/%d) 等於乘以 (-%d/%d)" % (p, q, q, p), "係數相乘"])


def g_b05c(r):
    while True:
        a, c = nz(r, 1, 9), nz(r, 1, 9)
        if a + c != 0:
            break
    b = nz(r, 2, 6)
    return _E("化簡：" + poly([(a, False), (b, True), (c, False)], True), F(b), F(a + c),
              lambda x: a + b * x + c, {"a": a, "b": b, "c": c},
              ["常數項合併：%d + %s" % (a, pn(c)), "x 項保留"])


def g_b05d(r):
    k, a, b = nz(r, 2, 9), nz(r, 1, 6), nz(r, 1, 9)
    return _E("化簡：%s × (%s)" % (pn(k), lin(a, b, True)), F(k * a), F(k * b),
              lambda x: k * (a * x + b), {"k": k, "a": a, "b": b},
              ["分配律：每一項都乘以 %s" % pn(k), "注意正負號"])


def g_b05e(r):
    while True:
        k, n, a, b = nz(r, 2, 9), r.randint(2, 6), nz(r, 1, 6), nz(r, 1, 9)
        if (k * a) % n != 0 or (k * b) % n != 0:
            break
    return _E("化簡：%s × (%s) ÷ %d" % (pn(k), lin(a, b, True), n), F(k * a, n), F(k * b, n),
              lambda x: k * (a * x + b) / n, {"k": k, "a": a, "b": b, "n": n},
              ["先分配 %s" % pn(k), "每項再除以 %d，化為最簡分數" % n])


def g_b05f(r):
    while True:
        k, a, b = r.randint(2, 7), r.randint(1, 6), r.randint(1, 9)
        c, d = nz(r, 1, 6), nz(r, 1, 9)
        if k * a + c != 0 and k * b + d != 0:
            break
    return _E("化簡：(-%d) × (%s) + (%s)" % (k, lin(-a, -b, True), lin(c, d, True)),
              F(k * a + c), F(k * b + d), lambda x: -k * (-a * x - b) + (c * x + d),
              {"k": k, "a": a, "b": b, "c": c, "d": d},
              ["負乘負變正：(-%d)×(%s)" % (k, lin(-a, -b)), "再與第二個式子合併同類項"])


def g_b05g(r):
    while True:
        a, b, c, d, e, f = r.randint(2, 7), r.randint(1, 6), r.randint(2, 4), r.randint(1, 4), nz(r, 1, 6), r.randint(1, 9)
        A = a - b + c * d
        B = c * e - f
        if A != 0 and B != 0:
            break
    return _E("化簡：%dx - [%dx - %d(%s)] - %d" % (a, b, c, lin(d, e, True), f), F(A), F(B),
              lambda x: a * x - (b * x - c * (d * x + e)) - f,
              {"a": a, "b": b, "c": c, "d": d, "e": e, "f": f},
              ["先算最內層：%d(%s)" % (c, lin(d, e)), "去中括號時變號", "合併同類項"])


def g_b05h(r):
    while True:
        m, n = r.sample(range(2, 8), 2)
        a, c = nz(r, 1, 6), nz(r, 1, 6)
        b, d = nz(r, 1, 8), nz(r, 1, 8)
        A, B = F(a, m) - F(c, n), F(b, m) - F(d, n)
        if A != 0 and B != 0:
            break
    return _E("化簡：(%s)/%d - (%s)/%d" % (lin(a, b, True), m, lin(c, d, True), n), A, B,
              lambda x: (a * x + b) / m - (c * x + d) / n,
              {"a": a, "b": b, "c": c, "d": d, "m": m, "n": n},
              ["通分或分別化為 x 係數與常數", "第二個分數前的減號要分配到每一項", "合併同類項"])


# ---------------------------------------------------------------- 31_b06
def g_b06a(r):
    n, d = r.randint(3, 8), r.randint(1, 9)
    dd = d if r.random() < 0.5 else -d
    return _E("把 %d 段長度相同的彩帶首尾相接（接合處不重疊），每段長 (%s) 公分。請用 x 表示全長（公分）。"
              % (n, lin(1, dd, True)), F(n), F(n * dd), lambda x: n * (x + dd),
              {"n": n, "d": dd}, ["全長 = %d × (%s)" % (n, lin(1, dd, True)), "分配律展開"])


def g_b06b(r):
    w = r.choice(["偶數", "奇數"])
    stem = "四個連續%s中，最小的數是 x。請用 x 分別表示最大的數，以及四個數的總和。" % w
    pts = [{"x": fs(x), "largest": fs(x + 6), "sum": fs(4 * x + 12)} for x in PTS]
    return dict(stem=stem, answer_mode="multi_field",
                answer={"largest": lin(1, 6), "sum": lin(4, 12)},
                givens={"parity": w, "gap": 2, "count": 4, "check_points": pts},
                reference_steps=["四數依序為 x、x+2、x+4、x+6", "總和 = 4x + 12"],
                fields=[{"key": "largest", "label": "最大的數", "mode": "expression"},
                        {"key": "sum", "label": "四個數的總和", "mode": "expression"}])


def g_b06c(r):
    n, s = r.randint(2, 5), r.randint(60, 99)
    return _E("小芸前 %d 次小考都得 x 分，第 %d 次得 %d 分。請用 x 表示這 %d 次小考的平均分數。" % (n, n + 1, s, n + 1),
              F(n, n + 1), F(s, n + 1), lambda x: (n * x + s) / (n + 1), {"n": n, "s": s},
              ["總分 = %dx + %d" % (n, s), "除以 %d 次" % (n + 1)])


def g_b07(r):
    P = r.choice([1200, 1500, 1800, 2000, 2400, 3000])
    while True:
        z, s = r.choice([7, 8, 9]), r.choice([5, 10, 15, 20, 25])
        if F(z, 10) * (1 + F(s, 100)) < 1:
            break
    d, u = F(z, 10), 1 + F(s, 100)
    plans = [(0, "先打 %d 折，再加收 %d%% 手續費" % (z, s), P * d * u),
             (1, "先加收 %d%% 手續費，再打 %d 折" % (s, z), P * u * d),
             (2, "不打折也不加收，直接付原價", F(P))]
    r.shuffle(plans)
    low = min(p[2] for p in plans)
    labels = "ABC"
    ans = [labels[i] for i, p in enumerate(plans) if p[2] == low]
    assert len(ans) == 2 and all(plans[labels.index(l)][0] in (0, 1) for l in ans)
    return dict(stem="同一件商品原價 %d 元。下列三種方案中，哪些方案的付款總額最低？（可複選，只比較這三種）" % P,
                answer_mode="multi_choice", answer=ans,
                givens={"price": P, "discount_zhe": z, "surcharge_percent": s,
                        "totals": {labels[i]: fs(p[2]) for i, p in enumerate(plans)}},
                reference_steps=["折扣與加成都是乘法，乘法可交換", "前兩案同為 原價×%s×%s" % (fs(d), fs(u)), "與原價比較大小"],
                choices=[{"label": labels[i], "text": p[1]} for i, p in enumerate(plans)])


# ---------------------------------------------------------------- 31_m
def g_m01(r):
    S = r.randint(7, 14)
    return dict(
        stem="某兩位數的十位數字與個位數字的和是 %d，且個位數字為 x。請用 x 分別表示原來的兩位數，以及兩個數字對調後的兩位數。" % S,
        answer_mode="multi_field", answer={"orig": lin(-9, 10 * S), "rev": lin(9, S)},
        givens={"digit_sum": S,
                "check_points": [{"x": fs(x), "orig": fs(10 * (S - x) + x), "rev": fs(10 * x + (S - x))} for x in PTS]},
        reference_steps=["十位數字 = %d - x" % S, "原數 = 10(%d - x) + x" % S, "對調後 = 10x + (%d - x)" % S],
        fields=[{"key": "orig", "label": "原來的兩位數", "mode": "expression"},
                {"key": "rev", "label": "對調後的兩位數", "mode": "expression"}])


def g_m02(r):
    p, q = r.choice([(1, 3), (1, 4), (1, 5), (2, 5), (1, 6), (3, 8), (2, 7)])
    d = r.randint(1, 6)
    f = F(p, q)
    stem = ("一條緞帶全長 x 公尺，剪成三段：\n示意：|第一段|第二段|第三段|\n"
            "第一段長是全長的 %d/%d，第二段長是全長的 %d/%d 再多 %d 公尺，其餘為第三段。"
            "請用 x 表示第三段的長度（公尺）。" % (p, q, p, q, d))
    return _E(stem, 1 - 2 * f, F(-d), lambda x: x - f * x - (f * x + d), {"p": p, "q": q, "d": d},
              ["第一段 = (%d/%d)x" % (p, q), "第二段 = (%d/%d)x + %d" % (p, q, d), "第三段 = 全長 - 前兩段"])


# ---------------------------------------------------------------- ch3 judge
def g_c01(r):
    v = r.choice("xyat")
    t = r.choice([0, 1, 2])
    if t == 0:
        k = r.randint(2, 9)
        claim = "%d + %s 可以改寫成 %d%s（也就是 %d×%s）。" % (k, v, k, v, k, v)
        f, g = (lambda x: k + x), (lambda x: k * x)
        st = ["取不同的 %s 值代入比較" % v, "加法與乘法結果不同"]
    elif t == 1:
        n = r.randint(3, 5)
        claim = " + ".join([v] * n) + " 可以改寫成 %d%s。" % (n, v)
        f, g = (lambda x: sum([x] * n, F(0))), (lambda x: n * x)
        st = ["相同的數連加 %d 次就是乘以 %d" % (n, n)]
    else:
        k = r.randint(2, 9)
        claim = "%s - %d 可以改寫成 %s×(-%d)。" % (v, k, v, k)
        f, g = (lambda x: x - k), (lambda x: x * (-k))
        st = ["取不同的 %s 值代入比較" % v, "減法與乘法結果不同"]
    return _tf(claim, f, g, {"variable": v}, st)


def g_c02(r):
    v = r.choice("xyat")
    m = r.randint(2, 4)
    opts = [("-%s 表示 (-1)×%s。" % (v, v), lambda x: -1 * x),
            ("-%s 表示 %s×(-1)。" % (v, v), lambda x: x * (-1)),
            ("-%s 與 0 - %s 相等。" % (v, v), lambda x: 0 - x),
            ("-%s 的意思是 %s 的 (-1) 倍。" % (v, v), lambda x: -1 * x),
            ("-%s 表示 (+1)×%s。" % (v, v), lambda x: x),
            ("-%s 表示 (-%d)×%s。" % (v, m, v), lambda x: -m * x),
            ("-%s 表示 -1 + %s。" % (v, v), lambda x: -1 + x)]
    claim, g = r.choice(opts)
    return _tf(claim, lambda x: -x, g, {"variable": v},
               ["負號代表乘以 -1", "代入數值驗證兩邊是否相等"])


def g_c05(r):
    while True:
        a, b, c = nz(r, 1, 8), nz(r, 1, 8), nz(r, 1, 9)
        if a + b != 0 and a * b != a + b:
            break
    E = poly([(a, True), (c, False), (b, True)], True)
    good = lin(a + b, c, True)
    bad = r.choice([fs(a + b + c), lin(a + b, 0, True), lin(a * b, c, True)])
    R = good if r.random() < 0.5 else bad
    Rf = {good: (a + b, c), fs(a + b + c): (0, a + b + c), lin(a + b, 0, True): (a + b, 0),
          lin(a * b, c, True): (a * b, c)}[R]
    return _tf("%s = %s。" % (E, R), lambda x: a * x + c + b * x, lambda x: Rf[0] * x + Rf[1],
               {"a": a, "b": b, "c": c}, ["同類項只合併係數", "x 項不能和常數項合併"])


def g_c06(r):
    k, a, b = nz(r, 2, 8), nz(r, 1, 6), nz(r, 1, 9)
    good = (k * a, k * b)
    wrongs = [(k * a, b), (k * a, -k * b), (a, k * b)]
    wrongs = [w for w in wrongs if w != good]
    R = good if r.random() < 0.5 else r.choice(wrongs)
    return _tf("%s(%s) = %s。" % (pn(k), lin(a, b, True), lin(R[0], R[1], True)),
               lambda x: k * (a * x + b), lambda x: R[0] * x + R[1],
               {"k": k, "a": a, "b": b}, ["分配律：括號內每一項都要乘 %s" % pn(k)])


# ---------------------------------------------------------------- ch3_u01
def _form(r, kind, T):
    if kind == 1:
        p = r.choice([p for p in range(2, abs(T) // 2 + 1) if T % p == 0])
        return "%d × (%s)" % (p, tx(T // p))
    if kind == 2:
        n = r.randint(2, 5)
        return "%s ÷ %d" % (tx(T * n), n)
    if kind == 3:
        a = r.choice([i for i in range(-12, 13) if i not in (0, T)])
        return poly([(a, True), (T - a, True)], True)
    if kind == 4:
        while True:
            a, b = nz(r, 1, 6), nz(r, 1, 6)
            if T - a - b != 0:
                return poly([(a, True), (b, True), (T - a - b, True)], True)
    c = nz(r, 1, 9)
    return poly([(c, False), (T, True), (-c, False)], True)


def g_u01(r):
    while True:
        T = r.choice([-12, -10, -9, -8, -6, 6, 8, 9, 10, 12, 15])
        kinds = r.sample([1, 2, 3, 4, 5], 3)
        good = [_form(r, k, T) for k in kinds]
        if r.random() < 0.5:
            T2 = T + r.choice([-2, -1, 1, 2])
            if T2 == 0:
                continue
            bad = _form(r, r.choice([2, 3, 4, 5]), T2)
        else:
            c1, c2 = nz(r, 1, 9), nz(r, 1, 9)
            if c1 == c2:
                continue
            bad = poly([(c1, False), (T, True), (-c2, False)], True)
        allf = good + [bad]
        if len(set(allf)) == 4:
            break
    idx = list(range(4))
    r.shuffle(idx)
    opts = [allf[i] for i in idx]
    ai = idx.index(3)
    return _SC("下列哪一個式子化簡後不等於 %s？" % tx(T), opts, ai,
               {"target": tx(T), "options": opts},
               ["把每個選項化簡成 ax + b 的形式", "比較係數與常數項", "只有一個不是 %s" % tx(T)])


# ---------------------------------------------------------------- ch3_u02
def g_u02(r):
    item, unit = r.choice([("彈珠", "顆"), ("貼紙", "張"), ("書籤", "張"), ("貝殼", "個")])
    k = r.randint(2, 6)
    d = nz(r, 2, 9)
    H, M = (F(k), F(0)), (F(1), F(d))

    def claim(who, typ, v):
        a = H if who == "H" else M
        name = "阿豪" if who == "H" else "小美"
        if typ == "m":
            return "%s的%s數量是小宇的 %d 倍。" % (name, item, v), (a[0] == v and a[1] == 0)
        return "%s的%s比小宇%s %d %s。" % (name, item, "多" if v > 0 else "少", abs(v), unit), (a[0] == 1 and a[1] == v)

    trues = [claim("H", "m", k), claim("M", "d", d)]
    good = r.choice(trues)
    pool = [("M", "m", abs(d)), ("M", "m", k), ("H", "d", k), ("H", "d", -k), ("H", "m", k + 1),
            ("M", "d", -d), ("M", "m", 2)]
    if k - 1 >= 2:
        pool.append(("H", "m", k - 1))
    falses = {}
    for w, t, v in pool:
        txt, tr = claim(w, t, v)
        if not tr and txt not in [x[0] for x in trues]:
            falses[txt] = tr
    wrong = r.sample(sorted(falses), 3)
    opts = wrong + [good[0]]
    r.shuffle(opts)
    ai = opts.index(good[0])
    stem = "小宇有 x %s%s，阿豪有 %dx %s，小美有 %s %s。下列哪一個敘述正確？" % (unit, item, k, unit, lin(1, d, True), unit)
    return _SC(stem, opts, ai, {"k": k, "d": d, "holdings": ["x", "%dx" % k, lin(1, d)]},
               ["%dx 是 x 乘以 %d，所以是 %d 倍" % (k, k, k), "%s 是 x 加上常數，是多或少 %d" % (lin(1, d), abs(d)),
                "逐一比較係數與常數項"])


# ---------------------------------------------------------------- ch3_u03
def g_u03(r):
    while True:
        m, n = r.choice([(2, 3), (3, 4), (2, 5), (3, 5), (4, 5), (3, 2), (4, 3), (5, 2), (5, 3), (5, 4), (2, 7), (3, 7)])
        a, c, b, d = nz(r, 1, 5), nz(r, 1, 5), nz(r, 1, 8), nz(r, 1, 8)
        L = m * n
        if a * n - c * m == 0 or b * n - d * m == 0:
            continue
        first = r.choice([None, 1, 2, 3])
        errs = set()
        if first:
            errs.add(first)
            if first < 3 and r.random() < 0.4:
                errs.add(r.randint(first + 1, 3))
        P1, P2 = n, m
        if 1 in errs:
            if r.random() < 0.5:
                P1 = n + 1
            else:
                P2 = m + 1
        v1 = (P1 * a - P2 * c, P1 * b - P2 * d)
        t = [P1 * a, P1 * b, -P2 * c, -P2 * d]
        if 2 in errs:
            if r.random() < 0.5:
                t[3] = -t[3]
            else:
                t[2] = -t[2]
        v2 = (t[0] + t[2], t[1] + t[3])
        X, Y = v2
        if 3 in errs:
            cands = [(X, t[1] - t[3]), (t[0] - t[2], Y), (X + Y, 0)]
            cands = [x for x in cands if x != (X, Y)]
            X, Y = r.choice(cands)
        v3 = (X, Y)
        if X == 0 or Y == 0:
            continue
        vals = [(a * n - c * m, b * n - d * m), v1, v2, v3]
        ans = "D"
        for i in (1, 2, 3):
            if vals[i] != vals[i - 1]:
                ans = "ABC"[i - 1]
                break
        if first is None:
            if ans != "D":
                continue
        elif ans != "ABC"[first - 1]:
            continue
        break
    stepA = "= (%d(%s) - %d(%s))/%d" % (P1, lin(a, b, True), P2, lin(c, d, True), L)
    stepB = "= (%s)/%d" % (poly([(t[0], True), (t[1], False), (t[2], True), (t[3], False)], True), L)
    stepC = "= (%s)/%d" % (lin(X, Y, True), L)
    stem = ("小傑化簡 (%s)/%d - (%s)/%d，過程如下：\n原式\nA. %s\nB. %s\nC. %s\n"
            "請選出第一個出現錯誤的步驟；若三步都正確，選 D。"
            % (lin(a, b, True), m, lin(c, d, True), n, stepA, stepB, stepC))
    opts = ["A 步驟", "B 步驟", "C 步驟", "三個步驟都沒有錯"]
    return _SC(stem, opts, "ABCD".index(ans),
               {"params": {"a": a, "b": b, "c": c, "d": d, "m": m, "n": n},
                "step_numerators_over_L": [[fs(p), fs(q)] for p, q in vals], "L": L},
               ["把每一步與前一步的分子（同分母 %d）比較" % L, "通分時分子要乘上與分母相同的倍數",
                "去括號時減號要分配到每一項", "第一個與前一步不相等的步驟即為答案"])


# ---------------------------------------------------------------- ch3_k01
def g_k01(r):
    while True:
        m, n = r.sample(range(2, 8), 2)
        g = nz(r, 1, 3)
        a, c = m * g, n * g
        b, d = nz(r, 1, 9), nz(r, 1, 9)
        val = F(b, m) - F(d, n)
        if val != 0:
            break
    f = lambda x: (a * x + b) / m - (c * x + d) / n
    for x in PTS:
        assert f(x) == val
    stem = ("化簡 (%s)/%d - (%s)/%d 後，x 的係數會消去，結果是一個常數。這個常數是多少？（可寫分數或等值小數）"
            % (lin(a, b, True), m, lin(c, d, True), n))
    return _N(stem, val, {"params": {"a": a, "b": b, "c": c, "d": d, "m": m, "n": n},
                          "check_points": [{"x": fs(x), "value": fs(f(x))} for x in PTS]},
              ["x 的係數：%d/%d - %d/%d = 0" % (a, m, c, n), "常數：%d/%d - %d/%d" % (b, m, d, n), "通分後計算"],
              "化簡後的常數")


# ---------------------------------------------------------------- dispatch
_GEN = {
    "31_b01a": g_b01a, "31_b01b": g_b01b, "31_b01c": g_b01c, "31_b01d": g_b01d,
    "31_b01e": g_b01e, "31_b01f": g_b01f,
    "31_b02a": g_b02a, "31_b02b": g_b02b, "31_b02c": g_b02c,
    "31_b03": g_b03, "31_b04": g_b04,
    "31_b05a": g_b05a, "31_b05b": g_b05b, "31_b05c": g_b05c, "31_b05d": g_b05d,
    "31_b05e": g_b05e, "31_b05f": g_b05f, "31_b05g": g_b05g, "31_b05h": g_b05h,
    "31_b06a": g_b06a, "31_b06b": g_b06b, "31_b06c": g_b06c, "31_b07": g_b07,
    "31_m01": g_m01, "31_m02": g_m02,
    "ch3_c01": g_c01, "ch3_c02": g_c02, "ch3_c05": g_c05, "ch3_c06": g_c06,
    "ch3_u01": g_u01, "ch3_u02": g_u02, "ch3_u03": g_u03, "ch3_k01": g_k01,
}


def generate(kind, seed):
    fn = _GEN.get(kind)
    if fn is None:
        raise ValueError("unknown kind: %r" % (kind,))
    r = Random("%s|%d" % (kind, int(seed)))
    d = fn(r)
    return {
        "kind": kind,
        "seed": seed,
        "stem": d["stem"],
        "answer_mode": d["answer_mode"],
        "answer": d["answer"],
        "givens": d["givens"],
        "reference_steps": d["reference_steps"],
        "fields": d.get("fields"),
        "choices": d.get("choices"),
        "table_data": d.get("table_data"),
    }