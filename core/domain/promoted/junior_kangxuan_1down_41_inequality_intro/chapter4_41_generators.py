import random
from fractions import Fraction

SYM = {'<': '<', '<=': '≤', '>': '>', '>=': '≥'}


def _rng(kind, seed):
    return random.Random("%s|%s" % (kind, seed))


def fs(v):
    v = Fraction(v)
    if v.denominator == 1:
        return str(v.numerator)
    return "%d/%d" % (v.numerator, v.denominator)


def mixed(v):
    v = Fraction(v)
    if v.denominator == 1:
        return str(v.numerator)
    neg = v < 0
    n = abs(v)
    w = n.numerator // n.denominator
    r = n - w
    s = (str(w) + "又" if w else "") + "%d/%d" % (r.numerator, r.denominator)
    return ("-" if neg else "") + s


def lin(a, b, star=False, var='x'):
    if a == 0:
        return str(b)
    if a == 1:
        s = var
    elif a == -1:
        s = '-' + var
    else:
        s = str(a) + ('*' if star else '') + var
    if b > 0:
        s += '+' + str(b)
    elif b < 0:
        s += str(b)
    return s


def sg(n):
    return "+%d" % n if n >= 0 else "%d" % n


def ev(a, b, op, c, x):
    v = a * x + b
    if op == '<':
        return v < c
    if op == '<=':
        return v <= c
    if op == '>':
        return v > c
    return v >= c


def _pack(kind, seed, stem, mode, answer, givens, steps, fields=None,
          choices=None, table_data=None, visual_spec=None, graph_data=None):
    return dict(kind=kind, seed=seed, stem=stem, answer_mode=mode, answer=answer,
                givens=givens, reference_steps=steps, fields=fields,
                choices=choices, table_data=table_data,
                visual_spec=visual_spec, graph_data=graph_data)


def _choices(rng, items, correct_index):
    idx = list(range(len(items)))
    rng.shuffle(idx)
    ch = []
    ans = None
    for pos, j in enumerate(idx):
        lab = "ABCD"[pos]
        ch.append({'label': lab, 'text': items[j]})
        if j == correct_index:
            ans = lab
    return ch, ans


def _setup(kind, seed, stem, ineq, givens, steps, var='x'):
    fields = [{'key': 'ineq', 'label': '不等式', 'mode': 'inequality_setup', 'variable': var}]
    givens = dict(givens)
    givens['answer_inequality'] = ineq
    return _pack(kind, seed, stem, 'multi_field', {'ineq': ineq}, givens, steps, fields=fields)


def _yn(kind, seed, stem, truth, givens, steps):
    return _pack(kind, seed, stem, 'yes_no', 'A' if truth else 'B', givens, steps)


def _graph_ans(lo, up, lc, uc):
    return {'lower': None if lo is None else fs(lo), 'upper': None if up is None else fs(up),
            'lower_closed': bool(lc) if lo is not None else False,
            'upper_closed': bool(uc) if up is not None else False}


# ---------------- b01 ----------------
def g_b01a(rng, seed):
    a = rng.randint(30, 60)
    d = rng.randint(3, 15)
    p1, p2, q, u = rng.choice([("哥哥", "弟弟", "體重", "公斤"), ("姊姊", "妹妹", "身高", "公分"),
                               ("小安", "小宇", "存款", "元")])
    stem = "%s的%s為 x %s，至少比%s的 %d %s再多 %d %s。請列出 x 的不等式（不必化簡）。" % (p1, q, u, p2, a, u, d, u)
    ans = "x>=%d+%d" % (a, d)
    return _setup('41_b01a', seed, stem, ans, {'base': a, 'difference': d, 'unit': u},
                  ["「至少」表示大於或等於。", "x 要大於或等於 %d 再加 %d。" % (a, d), "不等式：x ≥ %d + %d。" % (a, d)])


ZH = {(1, 2): "二分之一", (2, 3): "三分之二", (3, 4): "四分之三", (3, 5): "五分之三", (2, 5): "五分之二"}


def g_b01b(rng, seed):
    p, q = rng.choice(list(ZH.keys()))
    a = rng.randint(12, 60)
    stem = "某校參加社團的學生有 %d 人，少於全校學生人數 x 的 %s（%d/%d）。請列出 x 的不等式（使用嚴格不等號，不必化簡）。" % (a, ZH[(p, q)], p, q)
    ans = "%d<(%d/%d)*x" % (a, p, q)
    return _setup('41_b01b', seed, stem, ans, {'known': a, 'fraction': "%d/%d" % (p, q)},
                  ["「少於」表示小於，不含等於。", "全校人數 x 的 %d/%d 為 (%d/%d)x。" % (p, q, p, q),
                   "不等式：%d < (%d/%d)x。" % (a, p, q)])


def g_b01c(rng, seed):
    p, q = rng.choice(list(ZH.keys()))
    a = rng.randint(20, 80)
    stem = "水庫原有水量為 x 萬立方公尺，現在剩下 %d 萬立方公尺。已減少的水量超過現在水量的 %s（%d/%d）。請列出 x 的不等式（不必化簡）。" % (a, ZH[(p, q)], p, q)
    ans = "x-%d>(%d/%d)*%d" % (a, p, q, a)
    return _setup('41_b01c', seed, stem, ans, {'current': a, 'fraction': "%d/%d" % (p, q)},
                  ["減少的水量 = 原有 - 現在 = x - %d。" % a, "「超過」表示大於。",
                   "不等式：x - %d > (%d/%d)×%d。" % (a, p, q, a)])


def g_b01d(rng, seed):
    d = rng.randint(5, 25)
    B = d + rng.randint(20, 80)
    stem = "便當的價格為 x 元，飲料比便當便宜 %d 元。各買一份便當和一份飲料，總價最多 %d 元（可剛好等於）。請列出 x 的不等式（不必化簡；價格皆為正數）。" % (d, B)
    ans = "x+(x-%d)<=%d" % (d, B)
    return _setup('41_b01d', seed, stem, ans, {'difference': d, 'budget': B},
                  ["飲料價格為 x - %d 元。" % d, "總價 x + (x - %d)，「最多」表示小於或等於。" % d,
                   "不等式：x + (x - %d) ≤ %d。" % (d, B)])


# ---------------- b02 ----------------
def _signs(rng):
    while True:
        s1 = rng.choice([1, -1])
        s2 = rng.choice([1, -1])
        a = rng.randint(3, 20)
        b = rng.randint(3, 20)
        if s1 * a + s2 * b != 0:
            return s1, s2, a, b


def g_b02a(rng, seed):
    s1, s2, a, b = _signs(rng)
    stem = "甲有 x 元，乙比甲%s %d 元，丙比乙%s %d 元。請用 x 表示乙和丙各有多少元。" % (
        "多" if s1 > 0 else "少", a, "多" if s2 > 0 else "少", b)
    e2 = lin(1, s1 * a)
    e3 = lin(1, s1 * a + s2 * b)
    fields = [{'key': 'second', 'label': '乙的錢（元）', 'mode': 'expression'},
              {'key': 'third', 'label': '丙的錢（元）', 'mode': 'expression'}]
    return _pack('41_b02a', seed, stem, 'multi_field', {'second': e2, 'third': e3},
                 {'first': 'x', 'offset1': s1 * a, 'offset2': s2 * b, 'second_expr': e2, 'third_expr': e3},
                 ["乙 = x %s = %s。" % (sg(s1 * a), e2), "丙 = 乙 %s = %s。" % (sg(s2 * b), e3)], fields=fields)


def g_b02b(rng, seed):
    s1, s2, a, b = _signs(rng)
    T = rng.randint(100, 200)
    stem = "小美三天看書，第一天看 x 頁，第二天比第一天%s %d 頁，第三天比第二天%s %d 頁，三天合計至少 %d 頁（可剛好等於）。請列出 x 的不等式（不必化簡）。" % (
        "多" if s1 > 0 else "少", a, "多" if s2 > 0 else "少", b, T)
    e2 = "x" + sg(s1 * a)
    e3 = "x" + sg(s1 * a) + sg(s2 * b)
    ans = "x+(%s)+(%s)>=%d" % (e2, e3, T)
    return _setup('41_b02b', seed, stem, ans, {'offset1': s1 * a, 'offset2': s2 * b, 'total_min': T,
                                               'second_expr': e2, 'third_expr': e3},
                  ["第二天：%s；第三天：%s。" % (e2, e3), "「至少」表示 ≥。", "不等式：x + (%s) + (%s) ≥ %d。" % (e2, e3, T)])


def g_b03(rng, seed):
    N = rng.choice([24, 30, 36, 40, 45, 48, 50])
    p, q = rng.choice([(1, 2), (2, 3), (3, 4), (3, 5)])
    thr = Fraction(p * N, q)
    stem = "某社團共 %d 人進行表決，贊成人數 x 必須『超過』全體的 %s（%d/%d）才通過（等於不算通過）。請寫出通過時 x 的不等式（此題先不考慮 x 必須是整數）。" % (N, ZH[(p, q)], p, q)
    ans = "x>%s" % fs(thr)
    mn = thr.numerator // thr.denominator + 1
    return _setup('41_b03', seed, stem, ans, {'total': N, 'fraction': "%d/%d" % (p, q), 'threshold': fs(thr)},
                  ["全體的 %d/%d 為 %d × %d/%d = %s。" % (p, q, N, p, q, fs(thr)), "「超過」為嚴格大於：x > %s。" % fs(thr),
                   "若 x 必須為整數，最少需要 %d 人贊成。" % mn])


# ---------------- b04 ----------------
def _tbl(rng):
    w = [0, rng.randint(1, 3)]
    for _ in range(3):
        w.append(w[-1] + rng.randint(1, 3))
    fa = [rng.choice(range(60, 100, 10))]
    for _ in range(3):
        fa.append(fa[-1] + 10 * rng.randint(1, 3))
    fb = [5 + 10 * rng.randint(6, 10)]
    for _ in range(3):
        fb.append(fb[-1] + 10 * rng.randint(1, 3))
    rows = []
    for i in range(4):
        rows.append(["%d < 重量 ≤ %d" % (w[i], w[i + 1]), str(fa[i]), str(fb[i])])
    td = {'headers': ["重量範圍（公斤）", "A 類運費（元）", "B 類運費（元）"], 'rows': rows}
    return w, fa, fb, td


def _tgiven(w, fa, fb):
    return {'thresholds': w, 'fee_A': fa, 'fee_B': fb,
            'rule': '每個區間下界不含、上界含'}


def g_b04a(rng, seed):
    w, fa, fb, td = _tbl(rng)
    i = rng.choice([1, 2])
    stem = "快遞公司的運費表如下表（重量剛好等於區間上界時，屬於該區間）。某包裹重 x 公斤，選用 A 類寄送，運費為 %d 元。請寫出 x 的範圍。" % fa[i]
    ans = "%d<x<=%d" % (w[i], w[i + 1])
    fields = [{'key': 'range', 'label': 'x 的範圍', 'mode': 'inequality_chain', 'variable': 'x'}]
    g = _tgiven(w, fa, fb)
    g.update({'class': 'A', 'fee': fa[i], 'answer_inequality': ans})
    return _pack('41_b04a', seed, stem, 'multi_field', {'range': ans}, g,
                 ["A 類運費 %d 元對應第 %d 個區間。" % (fa[i], i + 1), "該區間為 %d 公斤以上不含、%d 公斤以下含。" % (w[i], w[i + 1]),
                  "所以 %s。" % ("%d < x ≤ %d" % (w[i], w[i + 1]))], fields=fields, table_data=td)


def g_b04b(rng, seed):
    w, fa, fb, td = _tbl(rng)
    i = rng.choice([2, 3])
    stem = "快遞公司的運費表如下表（重量剛好等於區間上界時，屬於該區間）。某包裹重 y 公斤，選用 B 類寄送，運費為 %d 元。請寫出 y 的範圍。" % fb[i]
    ans = "%d<y<=%d" % (w[i], w[i + 1])
    fields = [{'key': 'range', 'label': 'y 的範圍', 'mode': 'inequality_chain', 'variable': 'y'}]
    g = _tgiven(w, fa, fb)
    g.update({'class': 'B', 'fee': fb[i], 'answer_inequality': ans})
    return _pack('41_b04b', seed, stem, 'multi_field', {'range': ans}, g,
                 ["B 類運費 %d 元對應第 %d 個區間。" % (fb[i], i + 1), "該區間為 %d 公斤以上不含、%d 公斤以下含。" % (w[i], w[i + 1]),
                  "所以 %d < y ≤ %d。" % (w[i], w[i + 1])], fields=fields, table_data=td)


def g_b04c(rng, seed):
    w, fa, fb, td = _tbl(rng)
    stem = "快遞公司的運費表如下表（重量剛好等於區間上界時，屬於該區間）。某包裹重 x 公斤（x 為正數），選用 B 類寄送，運費為 %d 元。請只寫出 x 的上限不等式。" % fb[0]
    ans = "x<=%d" % w[1]
    fields = [{'key': 'range', 'label': 'x 的上限', 'mode': 'inequality_solution', 'variable': 'x'}]
    g = _tgiven(w, fa, fb)
    g.update({'class': 'B', 'fee': fb[0], 'answer_inequality': ans})
    return _pack('41_b04c', seed, stem, 'multi_field', {'range': ans}, g,
                 ["B 類運費 %d 元是第一個區間。" % fb[0], "該區間上界 %d 公斤含在內。" % w[1], "已知 x > 0，上限為 x ≤ %d。" % w[1]],
                 fields=fields, table_data=td)


def _g_b04_fwd(rng, seed, kind, cls):
    w, fa, fb, td = _tbl(rng)
    k = rng.randint(1, 4)
    fee = (fa if cls == 'A' else fb)[k - 1]
    stem = "快遞公司的運費表如下表（重量剛好等於區間上界時，屬於該區間）。某包裹重 %d 公斤，選用 %s 類寄送，運費是多少元？" % (w[k], cls)
    fields = [{'key': 'fee', 'label': '運費（元）', 'mode': 'numeric'}]
    g = _tgiven(w, fa, fb)
    g.update({'class': cls, 'weight': w[k]})
    return _pack(kind, seed, stem, 'multi_field', {'fee': str(fee)}, g,
                 ["%d 公斤恰為區間 %d < 重量 ≤ %d 的上界，含在內。" % (w[k], w[k - 1], w[k]), "%s 類該區間運費為 %d 元。" % (cls, fee)],
                 fields=fields, table_data=td)


def g_b04d(rng, seed):
    return _g_b04_fwd(rng, seed, '41_b04d', 'A')


def g_b04e(rng, seed):
    return _g_b04_fwd(rng, seed, '41_b04e', 'B')


# ---------------- b05 ----------------
def g_b05(rng, seed):
    while True:
        a = rng.choice([2, 3, 4, 5, -2, -3, -4])
        b = rng.randint(-8, 8)
        c = rng.randint(-12, 15)
        t = Fraction(c - b, a)
        if t.denominator != 1 and abs(t) <= 8:
            break
    op = rng.choice(['<', '<=', '>', '>='])
    k = rng.choice([1, 2])
    vals = [t, t + k, t - k]
    rng.shuffle(vals)
    flags = [ev(a, b, op, c, v) for v in vals]
    texts = [mixed(v) for v in vals]
    labels = "ABC"
    choices = [{'label': labels[i], 'text': texts[i]} for i in range(3)]
    ans = [labels[i] for i in range(3) if flags[i]]
    stem = "已知不等式 %s %s %d。下列哪些數是它的解？（可複選）" % (lin(a, b), SYM[op], c)
    steps = ["把各選項代入 %s，比較是否 %s %d。" % (lin(a, b), SYM[op], c)]
    for i in range(3):
        steps.append("%s：%s×(%s)%s = %s，%s。" % (labels[i], a, texts[i], sg(b), fs(a * vals[i] + b), "成立" if flags[i] else "不成立"))
    return _pack('41_b05', seed, stem, 'multi_choice', ans,
                 {'a': a, 'b': b, 'c': c, 'op': op, 'boundary': fs(t), 'candidates': [fs(v) for v in vals],
                  'satisfied': flags}, steps, choices=choices)


# ---------------- b06 ----------------
def _draw_fields():
    return [{'key': 'graph', 'label': '數線圖', 'mode': 'numberline_draw'}]


def _nonint(rng, positive):
    while True:
        d = rng.choice([2, 3, 4, 5])
        n = rng.randint(1, 9 * d - 1)
        v = Fraction(n, d)
        if v.denominator != 1:
            return v if positive else -v


def g_b06a(rng, seed):
    r = _nonint(rng, True)
    stem = "請在數線上畫出不等式 x > %s 的解。" % fs(r)
    return _pack('41_b06a', seed, stem, 'multi_field', {'graph': _graph_ans(r, None, False, False)},
                 {'inequality': "x>%s" % fs(r), 'endpoint': fs(r)},
                 ["x > %s 不含 %s，端點畫空心圓。" % (fs(r), fs(r)), "解在右側，向右畫射線。"], fields=_draw_fields())


def g_b06b(rng, seed):
    r = _nonint(rng, False)
    stem = "請在數線上畫出不等式 x ≤ %s 的解。" % fs(r)
    return _pack('41_b06b', seed, stem, 'multi_field', {'graph': _graph_ans(None, r, False, True)},
                 {'inequality': "x<=%s" % fs(r), 'endpoint': fs(r)},
                 ["x ≤ %s 含 %s，端點畫實心圓。" % (fs(r), fs(r)), "解在左側，向左畫射線。"], fields=_draw_fields())


def g_b06c(rng, seed):
    lo = rng.randint(-9, -4)
    up = lo + rng.randint(2, 5)
    if up > -1:
        up = -1
    stem = "請在數線上畫出不等式 %d ≥ x ≥ %d 的解。" % (up, lo)
    return _pack('41_b06c', seed, stem, 'multi_field', {'graph': _graph_ans(lo, up, True, True)},
                 {'inequality': "%d>=x>=%d" % (up, lo), 'lower': lo, 'upper': up},
                 ["%d ≥ x ≥ %d 等同 %d ≤ x ≤ %d。" % (up, lo, lo, up), "兩端都含，皆畫實心圓，中間連線。"], fields=_draw_fields())


def g_b06d(rng, seed):
    lo = _nonint(rng, False)
    if rng.random() < 0.5:
        up = Fraction(rng.randint(1, 9))
    else:
        up = _nonint(rng, True)
    stem = "請在數線上畫出不等式 %s ≤ x < %s 的解。" % (fs(lo), fs(up))
    return _pack('41_b06d', seed, stem, 'multi_field', {'graph': _graph_ans(lo, up, True, False)},
                 {'inequality': "%s<=x<%s" % (fs(lo), fs(up)), 'lower': fs(lo), 'upper': fs(up)},
                 ["左端 %s 含，畫實心圓；右端 %s 不含，畫空心圓。" % (fs(lo), fs(up)), "兩端之間連線。"], fields=_draw_fields())


# ---------------- m01 ----------------
def g_m01a(rng, seed):
    n = rng.randint(3, 6)
    f = rng.randint(20, 60)
    L = rng.randint(5, 20)
    B = f + L + n * rng.randint(8, 20) + rng.randint(1, n)
    stem = "小華帶了 %d 元，買 %d 枝價格相同的筆（每枝 x 元）和 1 本 %d 元的筆記本，找回的錢『多於』%d 元。請列出 x 的不等式（不必化簡）。" % (B, n, f, L)
    ans = "%d-(%d*x+%d)>%d" % (B, n, f, L)
    return _setup('41_m01a', seed, stem, ans, {'budget': B, 'count': n, 'fixed_cost': f, 'change_min': L},
                  ["花費 = %dx + %d。" % (n, f), "找回的錢 = %d - (%dx + %d)。" % (B, n, f), "「多於」為嚴格大於：%s。" % ans])


def g_m01b(rng, seed):
    n = rng.randint(3, 6)
    f = rng.randint(20, 60)
    L = rng.randint(5, 20)
    k = rng.randint(6, 18)
    r = rng.randint(0, n - 1)
    D = n * k + r
    B = D + f + L
    pm = max(p for p in range(1, 200) if Fraction(B) - (n * p + f) > L)
    vals = [pm, pm + 1, pm + 2, pm + 3]
    good = [v for v in vals if B - (n * v + f) > L]
    assert good == [pm]
    items = ["%d 元" % v for v in vals]
    ch, ans = _choices(rng, items, 0)
    stem = "小華帶了 %d 元，買 %d 枝價格相同的筆和 1 本 %d 元的筆記本，找回的錢要『多於』%d 元（剛好等於不算）。已知每枝筆的價格是整數元，下列哪一個價格可能是每枝筆的價格？" % (B, n, f, L)
    steps = ["列式：%d - (%dp + %d) > %d。" % (B, n, f, L), "化簡：%dp < %d。" % (n, D),
             "p < %s，整數 p 最大為 %d。" % (fs(Fraction(D, n)), pm),
             "只有 %d 元符合；%d 元時找回 %d 元，%s。" % (pm, pm + 1, B - (n * (pm + 1) + f), "未多於 %d 元" % L)]
    return _pack('41_m01b', seed, stem, 'single_choice', ans,
                 {'budget': B, 'count': n, 'fixed_cost': f, 'change_min': L, 'max_integer_price': pm,
                  'options': vals}, steps, choices=ch)


# ---------------- m02 ----------------
def g_m02a(rng, seed):
    a = rng.randint(30, 60)
    b = rng.randint(20, 50)
    while b == a:
        b = rng.randint(20, 50)
    R = rng.randint(10, 30)
    S = a + b - R
    stem = "某店有 A 商品 %d 件、B 商品 %d 件，賣出一些後，A、B 兩種商品共剩下 %d 件。若賣出 A 商品 x 件，請用 x 表示賣出 B 商品的件數。" % (a, b, R)
    fields = [{'key': 'b_sold', 'label': '賣出 B 的件數', 'mode': 'expression'}]
    return _pack('41_m02a', seed, stem, 'multi_field', {'b_sold': "%d-x" % S},
                 {'stock_A': a, 'stock_B': b, 'remaining': R, 'total_removed': S},
                 ["共賣出 %d + %d - %d = %d 件。" % (a, b, R, S), "B 賣出 = 總賣出 - A 賣出 = %d - x。" % S], fields=fields)


def _promo(rng):
    pb = rng.choice(range(20, 55, 5))
    d = rng.choice(range(10, 70, 10))
    pa = 2 * pb + d
    T = rng.randint(30, 60)
    x0 = rng.randint(3, T // 2 - 4)
    r = rng.randint(0, d - 1)
    M = pb * T + d * (x0 - 1) + r
    a = T // 2 + rng.randint(3, 10)
    b = T + rng.randint(3, 12)
    return dict(pb=pb, pa=pa, T=T, M=M, a=a, b=b, R=a + b - T)


def _minx(P):
    for x in range(1, (P['T'] - 1) // 2 + 1):
        if x <= P['a'] and P['T'] - x <= P['b'] and P['pa'] * x + P['pb'] * (P['T'] - 2 * x) > P['M']:
            return x
    return None


def g_m02b(rng, seed):
    P = _promo(rng)
    stem = ("某店有 A 商品 %d 件、B 商品 %d 件，A 每件 %d 元，B 每件 %d 元。活動為「買 1 件 A 送 1 件 B」，送的 B 不收錢，其餘 B 照原價賣。"
            "今天共賣出（含贈品）%d 件商品，其中 A 賣出 x 件（每件 A 都送 1 件 B），且另有付費購買的 B。若營業額要『超過』%d 元，請列出 x 的不等式（不必化簡）。") % (
        P['a'], P['b'], P['pa'], P['pb'], P['T'], P['M'])
    ans = "%d*x+%d*(%d-2*x)>%d" % (P['pa'], P['pb'], P['T'], P['M'])
    steps = ["贈送的 B 有 x 件，付費 B 有 %d - x - x = %d - 2x 件。" % (P['T'], P['T']),
             "營業額 = %dx + %d(%d - 2x)。" % (P['pa'], P['pb'], P['T']), "「超過」為嚴格大於：%s。" % ans]
    return _setup('41_m02b', seed, stem, ans, dict(P, free_B_counted_in_total=True), steps)


def g_m02c(rng, seed):
    P = _promo(rng)
    x0 = _minx(P)
    vals = [x0 - 2, x0 - 1, x0, x0 + 1]
    items = ["%d 件" % v for v in vals]
    ch, ans = _choices(rng, items, 2)
    stem = ("某店有 A 商品 %d 件、B 商品 %d 件，A 每件 %d 元，B 每件 %d 元。活動為「買 1 件 A 送 1 件 B」，送的 B 不收錢，其餘 B 照原價賣。"
            "今天賣出（含贈品）後，兩種商品共剩下 %d 件，且 A、B 的賣出件數都不是 0，並有付費購買的 B。若營業額要『超過』%d 元，A 至少要賣出幾件？") % (
        P['a'], P['b'], P['pa'], P['pb'], P['R'], P['M'])
    d = P['pa'] - 2 * P['pb']
    steps = ["總賣出 %d + %d - %d = %d 件，付費 B 有 %d - 2x 件。" % (P['a'], P['b'], P['R'], P['T'], P['T']),
             "營業額 %dx + %d(%d - 2x) > %d。" % (P['pa'], P['pb'], P['T'], P['M']),
             "化簡 %dx > %d，x > %s。" % (d, P['M'] - P['pb'] * P['T'], fs(Fraction(P['M'] - P['pb'] * P['T'], d))),
             "最小整數 x = %d。" % x0]
    g = dict(P)
    g.update({'total_removed': P['T'], 'min_x': x0, 'options': vals})
    return _pack('41_m02c', seed, stem, 'single_choice', ans, g, steps, choices=ch)


# ---------------- ch4_c ----------------
def g_c01(rng, seed):
    words = [("不小於", '>='), ("不大於", '<='), ("至少", '>='), ("至多", '<='), ("超過", '>'), ("小於", '<'),
             ("不超過", '<='), ("未達", '<')]
    w, s = rng.choice(words)
    n = rng.randint(-9, 12)
    truth = rng.random() < 0.5
    shown = s if truth else rng.choice([t for t in SYM if t != s])
    stem = "判斷下列敘述是否正確：「x %s %d，可以寫成 x %s %d。」" % (w, n, SYM[shown], n)
    return _yn('ch4_c01', seed, stem, truth, {'phrase': w, 'number': n, 'shown_symbol': shown, 'correct_symbol': s},
               ["「%s」對應符號 %s。" % (w, SYM[s]), "敘述使用 %s，所以%s。" % (SYM[shown], "正確" if truth else "不正確")])


def g_c02(rng, seed):
    a = rng.choice([2, 3, 4, 5, -2, -3])
    b = rng.randint(-6, 6)
    c = rng.randint(-8, 12)
    op = rng.choice(['<', '<=', '>', '>='])
    case = rng.randint(1, 4)
    ineq = "%s %s %d" % (lin(a, b), SYM[op], c)
    eq = "%s = %d" % (lin(a, b), c)
    if case == 1:
        st, truth = "不等式 %s 的解有無限多個。" % ineq, True
    elif case == 2:
        st, truth = "不等式 %s 恰好只有一個解。" % ineq, False
    elif case == 3:
        st, truth = "方程式 %s 恰好只有一個解。" % eq, True
    else:
        st, truth = "方程式 %s 有無限多個解。" % eq, False
    stem = "x 可以是任意實數，判斷下列敘述是否正確：「%s」" % st
    return _yn('ch4_c02', seed, stem, truth, {'a': a, 'b': b, 'c': c, 'case': case},
               ["x 的係數 %d 不為 0。" % a, "一元一次不等式的解是一段範圍（射線），有無限多個；一元一次方程式的解只有一個。",
                "所以敘述%s。" % ("正確" if truth else "不正確")])


def g_c03(rng, seed):
    v = Fraction(rng.randint(-12, 12), rng.choice([1, 2, 4]))
    op = rng.choice(['<', '<=', '>', '>='])
    claim = rng.choice(['min', 'max'])
    lower_ray = op in ('>', '>=')
    truth = (claim == 'min') == lower_ray and op in ('<=', '>=')
    stem = "x 可以是任意實數。判斷下列敘述是否正確：「滿足 x %s %s 的所有 x 中，有%s值 %s。」" % (
        SYM[op], fs(v), "最小" if claim == 'min' else "最大", fs(v))
    return _yn('ch4_c03', seed, stem, truth, {'endpoint': fs(v), 'op': op, 'claim': claim},
               ["x %s %s 的解是一條射線，向%s延伸。" % (SYM[op], fs(v), "右" if lower_ray else "左"),
                "只有端點被包含（≤ 或 ≥）且端點在延伸方向的反側時，端點才是最%s值。" % ("小" if lower_ray else "大"),
                "所以敘述%s。" % ("正確" if truth else "不正確")])


def g_c05(rng, seed):
    lo = rng.randint(-6, 5)
    up = rng.randint(lo + 1, 6)
    lc = rng.random() < 0.5
    uc = rng.random() < 0.5
    match = rng.random() < 0.5
    tl, tu = lc, uc
    if not match:
        f = rng.choice([(True, False), (False, True), (True, True)])
        tl = lc != f[0]
        tu = uc != f[1]
    tgt = "%d %s x %s %d" % (lo, '≤' if tl else '<', '≤' if tu else '<', up)
    stem = "請看下方數線圖，判斷圖中畫出的範圍是否就是不等式 %s 的解？" % tgt
    gd = {'lower': str(lo), 'upper': str(up), 'lower_closed': lc, 'upper_closed': uc}
    truth = (tl == lc and tu == uc)
    tg = "%d%sx%s%d" % (lo, '<=' if tl else '<', '<=' if tu else '<', up)
    return _pack('ch4_c05', seed, stem, 'yes_no', 'A' if truth else 'B',
                 {'graph_lower': lo, 'graph_upper': up, 'graph_lower_closed': lc, 'graph_upper_closed': uc,
                  'target_inequality': tg, 'target_lower_closed': tl, 'target_upper_closed': tu},
                 ["比較圖形端點與不等式端點：兩者都是 %d 與 %d。" % (lo, up),
                  "再比較兩端是空心或實心：與不等式的 < 或 ≤ 是否一致。", "結果：%s。" % ("一致，符合" if truth else "不一致，不符合")],
                 visual_spec={'type': 'numberline', 'min': -7, 'max': 7, 'segment': 'graph_data'}, graph_data=gd)


# ---------------- ch4_u ----------------
def g_u01(rng, seed):
    while True:
        a=rng.randint(2,5);b=rng.randint(-6,6);limit=rng.randint(7,15)
        op=rng.choice(['>','>=']);c=rng.randint(8,40)
        valid=[x for x in range(1,limit) if ev(a,b,op,c,x)]
        n=len(valid)
        if 2<=n<=limit-3:break
    vals=[n-1,n,n+1,n+2]
    ch,ans=_choices(rng,["%d 個"%v for v in vals],1)
    t=Fraction(c-b,a)
    stem="在小於 %d 的正整數中，有幾個是不等式 %s %s %d 的解？"%(limit,lin(a,b),SYM[op],c)
    steps=["x %s %s"%(SYM[op],fs(t)),"符合條件的正整數："+", ".join(map(str,valid)),"共 %d 個。"%n]
    return _pack('ch4_u01',seed,stem,'single_choice',ans,dict(a=a,b=b,c=c,op=op,limit=limit,bound=fs(t),count=n,options=vals),steps,choices=ch)

def g_u02(rng, seed):
    while True:
        a = rng.choice([2, 3, 4, 5, -2, -3, -4])
        b = rng.randint(-6, 6)
        op = rng.choice(['<', '<=', '>', '>='])
        c = rng.randint(-10, 12)
        t = Fraction(c - b, a)
        if t.denominator != 1 and abs(t) <= 8:
            break
    up = (a > 0) == (op in ('>', '>='))
    s = 1 if up else -1
    d1 = Fraction(1, rng.choice([2, 3, 4]))
    d2 = Fraction(1, rng.choice([2, 3, 4]))
    if op in ('<', '>'):
        vals = [t + s * d1, t, t - s * d2, t - s * (1 + d1)]
    else:
        vals = [t, t - s * d1, t - s * (1 + d2), t - s * (2 + d1)]
    flags = [ev(a, b, op, c, v) for v in vals]
    assert flags.count(True) == 1 and flags[0] and len(set(vals)) == 4
    items = [mixed(v) for v in vals]
    ch, ans = _choices(rng, items, 0)
    stem = "下列哪一個數是不等式 %s %s %d 的解？" % (lin(a, b), SYM[op], c)
    steps = ["先求邊界：%dx = %d，x = %s。" % (a, c - b, fs(t)),
             "解為 x %s %s。" % (SYM[('>' if up else '<') if op in ('<', '>') else ('>=' if up else '<=')], fs(t)),
             "逐一檢查，只有 %s 符合。" % items[0]]
    return _pack('ch4_u02', seed, stem, 'single_choice', ans,
                 {'a': a, 'b': b, 'c': c, 'op': op, 'boundary': fs(t), 'options': [fs(v) for v in vals]}, steps, choices=ch)


def g_u05(rng, seed):
    q = rng.choice([8, 10, 12, 15, 18])
    p = q + rng.choice([4, 5, 6, 8, 10])
    N = rng.randint(10, 20)
    k = rng.randint(2, N - 2)
    M = q * N + (p - q) * k
    good = "%dx+%d(%d-x)≤%d" % (p, q, N, M)
    items = [good,
             "%dx+%d(%d-x)≥%d" % (p, q, N, M),
             "%dx+%d(%d-x)<%d" % (p, q, N, M),
             "%dx+%d(%d+x)≤%d" % (p, q, N, M)]
    ch, ans = _choices(rng, items, 0)
    stem = "某人買甲、乙兩種飲料共 %d 瓶，兩種都有買。甲每瓶 %d 元，乙每瓶 %d 元，總花費不超過 %d 元。設甲買 x 瓶，下列哪一個不等式正確？" % (N, p, q, M)
    steps = ["乙買 %d - x 瓶。" % N, "總花費 %dx + %d(%d - x)。" % (p, q, N), "「不超過」為 ≤，故選 %s。" % good]
    return _pack('ch4_u05', seed, stem, 'single_choice', ans,
                 {'price_A': p, 'price_B': q, 'total_count': N, 'budget': M,
                  'correct_inequality': "%d*x+%d*(%d-x)<=%d" % (p, q, N, M)}, steps, choices=ch)


# ---------------- ch4_k / l ----------------
def g_k01a(rng, seed):
    a = rng.randint(2, 5)
    pa = rng.choice([40, 45, 50, 55, 60])
    pb = rng.choice([15, 20, 25, 30])
    B = a * pa + pb * rng.randint(2, 8) + rng.randint(1, pb - 1)
    stem = "小傑帶了 %d 元，買 %d 個每個 %d 元的便當和 x 瓶每瓶 %d 元的飲料，付款後還有找零（錢不能剛好用完）。請列出 x 的不等式（只列式，不必求解）。" % (B, a, pa, pb)
    ans = "%d*%d+%d*x<%d" % (a, pa, pb, B)
    return _setup('ch4_k01a', seed, stem, ans, {'budget': B, 'fixed_count': a, 'fixed_price': pa, 'unit_price': pb},
                  ["花費 = %d×%d + %dx。" % (a, pa, pb), "有找零表示花費少於 %d 元。" % B, "不等式：%s。" % ans])


def g_k01b(rng, seed):
    a = rng.randint(2, 5)
    pa = rng.choice([40, 45, 50, 55, 60])
    m = rng.randint(2, 6)
    pb = rng.choice([15, 20, 25, 30])
    cost = a * pa + m * pb
    B = cost + rng.choice([-15, -5, 0, 0, 5, 15])
    strict = True
    cond = "花費必須少於預算（要有找零）" if strict else "花費不可超過預算（可剛好用完）"
    truth = cost < B if strict else cost <= B
    stem = "小傑帶了 %d 元，要買 %d 個每個 %d 元的便當和 %d 瓶每瓶 %d 元的飲料。條件：%s。這些錢是否足夠？" % (B, a, pa, m, pb, cond)
    return _yn('ch4_k01b', seed, stem, truth,
               {'budget': B, 'fixed_count': a, 'fixed_price': pa, 'extra_count': m, 'extra_price': pb,
                'total_cost': cost, 'strict': strict},
               ["總花費 = %d×%d + %d×%d = %d 元。" % (a, pa, m, pb, cost),
                "比較 %d %s %d：%s。" % (cost, '<' if strict else '≤', B, "成立" if truth else "不成立"),
                "所以%s。" % ("足夠" if truth else "不足夠")])


def g_l01(rng, seed):
    l = rng.randint(2, 5)
    h = l + rng.randint(1, 4)
    N = rng.randint(10, 30)
    stem = "體育器材室有實心球和躲避球共 %d 個，每個實心球重 %d 公斤，每個躲避球重 %d 公斤。若實心球有 x 個，請用 x 表示全部器材的總重量（公斤）。" % (N, h, l)
    ans = lin(h - l, l * N, star=True)
    fields = [{'key': 'mass', 'label': '總重量（公斤）', 'mode': 'expression'}]
    return _pack('ch4_l01', seed, stem, 'multi_field', {'mass': ans},
                 {'total_count': N, 'heavy_mass': h, 'light_mass': l},
                 ["躲避球有 %d - x 個。" % N, "總重 = %dx + %d(%d - x)。" % (h, l, N), "化簡：%s。" % ans], fields=fields)


G = {
    '41_b01a': g_b01a, '41_b01b': g_b01b, '41_b01c': g_b01c, '41_b01d': g_b01d,
    '41_b02a': g_b02a, '41_b02b': g_b02b, '41_b03': g_b03,
    '41_b04a': g_b04a, '41_b04b': g_b04b, '41_b04c': g_b04c, '41_b04d': g_b04d, '41_b04e': g_b04e,
    '41_b05': g_b05, '41_b06a': g_b06a, '41_b06b': g_b06b, '41_b06c': g_b06c, '41_b06d': g_b06d,
    '41_m01a': g_m01a, '41_m01b': g_m01b, '41_m02a': g_m02a, '41_m02b': g_m02b, '41_m02c': g_m02c,
    'ch4_c01': g_c01, 'ch4_c02': g_c02, 'ch4_c03': g_c03, 'ch4_c05': g_c05,
    'ch4_u01': g_u01, 'ch4_u02': g_u02, 'ch4_u05': g_u05,
    'ch4_k01a': g_k01a, 'ch4_k01b': g_k01b, 'ch4_l01': g_l01,
}


def generate(kind, seed):
    if kind not in G:
        raise ValueError("unknown kind: %s" % kind)
    return G[kind](_rng(kind, seed), seed)