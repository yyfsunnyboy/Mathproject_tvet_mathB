import random
import math
from fractions import Fraction
from itertools import permutations
from collections import OrderedDict
import re
import decimal

KINDS = ["11_b01a", "11_b01b", "11_b02", "11_b03a", "11_b03b", "11_b03c",
         "11_b04", "11_b05", "11_m01", "ch1_c01", "ch1_c02", "ch1_u01"]


def _lcm(a, b):
    return a * b // math.gcd(a, b)


def _simplest(vals):
    fr = [Fraction(v) for v in vals]
    L = 1
    for f in fr:
        L = _lcm(L, f.denominator)
    ints = [int(f * L) for f in fr]
    g = 0
    for i in ints:
        g = math.gcd(g, i)
    return [i // g for i in ints]


def _rs(vals):
    return ":".join(str(i) for i in _simplest(vals))


def _fs(f):
    f = Fraction(f)
    return str(f.numerator) if f.denominator == 1 else "%d/%d" % (f.numerator, f.denominator)


def _co(n, name):
    return name if n == 1 else "%d%s" % (n, name)


def _prim_triple(rng, lo=1, hi=9, distinct=True):
    while True:
        t = [rng.randint(lo, hi) for _ in range(3)]
        g = math.gcd(math.gcd(t[0], t[1]), t[2])
        if g == 1 and (not distinct or len(set(t)) == 3):
            return t


def _pair(rng, hi=9):
    while True:
        p, q = rng.randint(1, hi), rng.randint(1, hi)
        if p != q and math.gcd(p, q) == 1:
            return p, q


def _lin(cs, names):
    s = ""
    for c, n in zip(cs, names):
        mag = abs(c)
        term = n if mag == 1 else "%d%s" % (mag, n)
        if s == "":
            s = ("-" if c < 0 else "") + term
        else:
            s += " %s %s" % ("-" if c < 0 else "+", term)
    return s


def _out(kind, seed, stem, mode, answer, givens, steps, fields=None,
         choices=None, diagram=None, table_data=None):
    return {"kind": kind, "seed": seed, "stem": stem, "answer_mode": mode,
            "answer": answer, "givens": givens, "reference_steps": steps,
            "fields": fields, "choices": choices, "diagram": diagram,
            "table_data": table_data}


# ---------------------------------------------------------------- 11_b01a
def _g_b01a(rng, kind, seed):
    nm = rng.choice([['x', 'y', 'z'], ['a', 'b', 'c']])
    while True:
        sh = rng.randrange(3)
        o = [i for i in range(3) if i != sh]
        vals = [None] * 3
        vals[sh] = Fraction(1)
        rel = []
        for i in o:
            p, q = _pair(rng)
            if rng.random() < 0.5:
                rel.append("%s:%s = %d:%d" % (nm[i], nm[sh], p, q))
                vals[i] = Fraction(p, q)
            else:
                rel.append("%s:%s = %d:%d" % (nm[sh], nm[i], p, q))
                vals[i] = Fraction(q, p)
        if len(set(vals)) > 1:
            break
    if rng.random() < 0.5:
        rel.reverse()
    ans = _rs(vals)
    stem = "已知 %s，%s，且 %s、%s、%s 皆為正數。求 %s:%s:%s（以最簡整數比作答，例如 2:3:5）。" % (
        rel[0], rel[1], nm[0], nm[1], nm[2], nm[0], nm[1], nm[2])
    steps = ["以共同項 %s 為橋梁，令 %s = 1。" % (nm[sh], nm[sh]),
             "依兩個比例式得 %s = %s，%s = %s，%s = 1。" % (
                 nm[o[0]], _fs(vals[o[0]]), nm[o[1]], _fs(vals[o[1]]), nm[sh]),
             "三項同乘分母的最小公倍數並約分，得 %s:%s:%s = %s。" % (nm[0], nm[1], nm[2], ans)]
    givens = [rel[0], rel[1], "%s、%s、%s 皆為正數" % tuple(nm), "求 %s:%s:%s" % tuple(nm)]
    return _out(kind, seed, stem, "ratio", ans, givens, steps)


# ---------------------------------------------------------------- 11_b01b
_CO = [Fraction(n) for n in range(1, 9)] + [Fraction(1, 2), Fraction(1, 3), Fraction(2, 3),
                                             Fraction(3, 4), Fraction(3, 2), Fraction(5, 2),
                                             Fraction(4, 3), Fraction(5, 3), Fraction(2, 5)]


def _ct(c, name):
    if c == 1:
        return name
    if c.denominator == 1:
        return "%d%s" % (c.numerator, name)
    return "(%d/%d)%s" % (c.numerator, c.denominator, name)


def _g_b01b(rng, kind, seed):
    nm = ['x', 'y', 'z']
    while True:
        sh = rng.randrange(3)
        o = [i for i in range(3) if i != sh]
        vals = [None] * 3
        vals[sh] = Fraction(1)
        eqs = []
        for i in o:
            ca, cb = rng.choice(_CO), rng.choice(_CO)
            if rng.random() < 0.5:
                eqs.append("%s = %s" % (_ct(ca, nm[i]), _ct(cb, nm[sh])))
                vals[i] = cb / ca
            else:
                eqs.append("%s = %s" % (_ct(ca, nm[sh]), _ct(cb, nm[i])))
                vals[i] = ca / cb
        if len(set(vals)) > 1:
            break
    ans = _rs(vals)
    stem = "已知 x、y、z 皆為正數，且 %s，%s。求 x:y:z（以最簡整數比作答，例如 2:3:5）。" % (eqs[0], eqs[1])
    steps = ["兩個等式皆為「係數×變數 = 係數×變數」，兩邊變數之比等於係數之反比。",
             "令 %s = 1，得 %s = %s，%s = %s。" % (nm[sh], nm[o[0]], _fs(vals[o[0]]), nm[o[1]], _fs(vals[o[1]])),
             "同乘最小公倍數並約分，得 x:y:z = %s。" % ans]
    givens = [eqs[0], eqs[1], "x、y、z 皆為正數（不為 0）"]
    return _out(kind, seed, stem, "ratio", ans, givens, steps)


# ---------------------------------------------------------------- 11_b02
_TN = ["圓球", "方塊", "三角塊"]


def _shape(t, cx, cy):
    st = 'stroke="#333333" stroke-width="2"'
    if t == 0:
        return '<circle cx="%d" cy="%d" r="22" fill="#f6b73c" %s/>' % (cx, cy, st)
    if t == 1:
        return '<rect x="%d" y="%d" width="40" height="40" fill="#5aa9e6" %s/>' % (cx - 20, cy - 20, st)
    return '<polygon points="%d,%d %d,%d %d,%d" fill="#7bc77b" %s/>' % (
        cx, cy - 24, cx + 25, cy + 20, cx - 25, cy + 20, st)


def _pan_items(counts, cx, yo):
    items = []
    for t in range(3):
        items += [t] * counts[t]
    rows = [items[i:i + 6] for i in range(0, len(items), 6)]
    out = []
    for r, row in enumerate(rows):
        x0 = cx - (len(row) - 1) * 28
        for idx, t in enumerate(row):
            out.append(_shape(t, x0 + idx * 56, yo + 300 - 26 - r * 54))
    return out


def _balance_svg(eqs):
    p = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 900" width="1000" height="900">',
         '<rect x="0" y="0" width="1000" height="900" fill="#ffffff"/>']
    for n, (left, right) in enumerate(eqs):
        yo = 400 * n
        Y = yo + 80
        p.append('<text x="20" y="%d" font-size="28" fill="#000000">天平%s</text>' % (yo + 40, "一二"[n]))
        p.append('<polygon points="460,%d 540,%d 500,%d" fill="#999999" stroke="#333333" stroke-width="2"/>' % (
            yo + 370, yo + 370, Y))
        p.append('<rect x="400" y="%d" width="200" height="16" fill="#666666"/>' % (yo + 370))
        p.append('<line x1="150" y1="%d" x2="850" y2="%d" stroke="#333333" stroke-width="6"/>' % (Y, Y))
        for cx, counts in ((250, left), (750, right)):
            p.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#333333" stroke-width="3"/>' % (cx, Y, cx, yo + 120))
            p.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#333333" stroke-width="3"/>' % (cx - 180, yo + 120, cx + 180, yo + 120))
            p.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#333333" stroke-width="3"/>' % (cx - 180, yo + 120, cx - 180, yo + 300))
            p.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#333333" stroke-width="3"/>' % (cx + 180, yo + 120, cx + 180, yo + 300))
            p.append('<rect x="%d" y="%d" width="360" height="10" fill="#444444"/>' % (cx - 180, yo + 300))
            p.extend(_pan_items(counts, cx, yo))
    for t, x in enumerate((150, 450, 750)):
        p.append(_shape(t, x, 850))
        p.append('<text x="%d" y="860" font-size="28" fill="#000000">%s</text>' % (x + 40, _TN[t]))
    p.append('</svg>')
    return "".join(p)


def _pan_text(c):
    return " + ".join("%d 個%s" % (c[t], _TN[t]) for t in range(3) if c[t] > 0)


def _g_b02(rng, kind, seed):
    while True:
        m = [rng.randint(1, 9) for _ in range(3)]
        if len(set(m)) == 3:
            break
    sh = rng.randrange(3)
    o = [i for i in range(3) if i != sh]
    eqs = []
    for i in o:
        A, B = (i, sh) if rng.random() < 0.5 else (sh, i)
        g = math.gcd(m[A], m[B])
        left = [0, 0, 0]
        right = [0, 0, 0]
        left[A] = m[B] // g
        right[B] = m[A] // g
        if rng.random() < 0.5:
            s = rng.randint(1, 2)
            left[B] += s
            right[B] += s
        eqs.append((left, right))
    rng.shuffle(eqs)
    ans = _rs(m)
    stem = "如圖，兩個天平皆呈平衡；同一種物品質量相同。求 圓球:方塊:三角塊 的質量比（最簡整數比，例如 2:3:5）。"
    givens = ["天平一：左盤 %s；右盤 %s" % (_pan_text(eqs[0][0]), _pan_text(eqs[0][1])),
              "天平二：左盤 %s；右盤 %s" % (_pan_text(eqs[1][0]), _pan_text(eqs[1][1])),
              "兩個天平皆平衡", "求 圓球:方塊:三角塊 的質量比"]
    steps = ["兩邊若有相同物品先同時取走，得到兩種物品的質量關係。",
             "由兩個關係以共同物品為橋梁，把三種質量換成同一單位。",
             "約分後 圓球:方塊:三角塊 = %s。" % ans]
    return _out(kind, seed, stem, "ratio", ans, givens, steps, diagram=_balance_svg(eqs))


# ---------------------------------------------------------------- 11_b03a
def _g_b03a(rng, kind, seed):
    a = _prim_triple(rng, 1, 9)
    ans = _rs([a[0] + a[1], a[1] + a[2], a[2] + a[0]])
    stem = "已知 x:y:z = %d:%d:%d，且 x、y、z 皆為正數。求 (x+y):(y+z):(z+x)（最簡整數比，例如 2:3:5）。" % tuple(a)
    steps = ["令 x = %dk，y = %dk，z = %dk。" % tuple(a),
             "x+y = %dk，y+z = %dk，z+x = %dk。" % (a[0] + a[1], a[1] + a[2], a[2] + a[0]),
             "約分得 %s。" % ans]
    return _out(kind, seed, stem, "ratio", ans, ["x:y:z = %d:%d:%d" % tuple(a), "x、y、z 為正數",
                                                  "求 (x+y):(y+z):(z+x)"], steps)


# ---------------------------------------------------------------- 11_b03b
def _g_b03b(rng, kind, seed):
    a = _prim_triple(rng, 1, 8)
    k = rng.randint(2, 9)
    while True:
        cs = [rng.choice([-3, -2, -1, 1, 2, 3]) for _ in range(3)]
        val = k * sum(c * t for c, t in zip(cs, a))
        if min(cs) < 0 < max(cs) and val > 0:
            break
    T = k * sum(a)
    e = _lin(cs, ['x', 'y', 'z'])
    stem = "已知 x:y:z = %d:%d:%d，且 x+y+z = %d。求 %s 的值（整數）。" % (a[0], a[1], a[2], T, e)
    steps = ["令 x = %dk，y = %dk，z = %dk，則 %dk = %d，k = %d。" % (a[0], a[1], a[2], sum(a), T, k),
             "x = %d，y = %d，z = %d。" % (k * a[0], k * a[1], k * a[2]),
             "%s = %d。" % (e, val)]
    return _out(kind, seed, stem, "number", str(val),
                ["x:y:z = %d:%d:%d" % tuple(a), "x+y+z = %d" % T, "求 %s" % e], steps)


# ---------------------------------------------------------------- 11_b03c
def _g_b03c(rng, kind, seed):
    a = _prim_triple(rng, 1, 8)
    k = rng.randint(2, 8)
    w = [rng.randint(1, 5) for _ in range(3)]
    W = k * sum(x * y for x, y in zip(w, a))
    adj = rng.sample(range(1, 13), 3)
    new = [k * a[i] + adj[i] for i in range(3)]
    ans = _rs(new)
    e = _lin(w, ['x', 'y', 'z'])
    stem = ("已知 x:y:z = %d:%d:%d，且 %s = %d。若 x 增加 %d、y 增加 %d、z 增加 %d，"
            "求新的 x:y:z（最簡整數比，例如 2:3:5）。") % (a[0], a[1], a[2], e, W, adj[0], adj[1], adj[2])
    steps = ["令 x = %dk，y = %dk，z = %dk，代入 %s = %d。" % (a[0], a[1], a[2], e, W),
             "解得 k = %d，故 x = %d，y = %d，z = %d。" % (k, k * a[0], k * a[1], k * a[2]),
             "增加後為 %d、%d、%d，約分得 %s。" % (new[0], new[1], new[2], ans)]
    return _out(kind, seed, stem, "ratio", ans,
                ["x:y:z = %d:%d:%d" % tuple(a), "%s = %d" % (e, W),
                 "x 增加 %d，y 增加 %d，z 增加 %d" % tuple(adj)], steps)


# ---------------------------------------------------------------- 11_b04
_SC = [("園遊會售票處", "張", [("兒童票", [30, 40, 50]), ("學生票", [60, 80, 90]), ("成人票", [100, 120, 150])]),
       ("社團義賣攤位", "個", [("手作書籤", [15, 20, 25]), ("小盆栽", [40, 50, 60]), ("帆布袋", [80, 90, 110])]),
       ("校慶小吃區", "份", [("飯糰", [25, 30, 35]), ("紅茶", [15, 20, 25]), ("雞排", [55, 60, 70])])]


def _g_b04(rng, kind, seed):
    store, unit, items = rng.choice(_SC)
    names = [n for n, _ in items]
    prices = [rng.choice(p) for _, p in items]
    a = _prim_triple(rng, 1, 9)
    k = rng.randint(2, 15)
    R = k * sum(p * c for p, c in zip(prices, a))
    t = rng.randrange(3)
    ans = k * a[t]
    stem = "某%s販售三種商品，單價如表。已知%s、%s、%s 的賣出數量比為 %d:%d:%d，總營收共 %d 元。求%s共賣出幾%s？" % (
        store, names[0], names[1], names[2], a[0], a[1], a[2], R, names[t], unit)
    table = {"columns": ["品項", "單價（元）"], "rows": [[names[i], prices[i]] for i in range(3)]}
    steps = ["設三種數量分別為 %d k、%d k、%d k。" % tuple(a),
             "營收 = (%d×%d + %d×%d + %d×%d)k = %dk = %d。" % (
                 prices[0], a[0], prices[1], a[1], prices[2], a[2], R // k, R),
             "k = %d，故%s共 %d×%d = %d %s。" % (k, names[t], a[t], k, ans, unit)]
    givens = ["%s 單價 %d 元" % (names[i], prices[i]) for i in range(3)] + [
        "數量比 %s:%s:%s = %d:%d:%d" % (names[0], names[1], names[2], a[0], a[1], a[2]),
        "總營收 %d 元" % R, "求 %s 的賣出數量" % names[t]]
    return _out(kind, seed, stem, "number", str(ans), givens, steps, table_data=table)


# ---------------------------------------------------------------- 11_b05
def _g_b05(rng, kind, seed):
    while True:
        a, b, c = _prim_triple(rng, 1, 7, False)
        k = rng.randint(3, 12)
        A, B, C = k * a, k * b, k * c
        t1 = rng.randint(1, min(A - 1, 20))
        t2 = rng.randint(1, min(B - 1, 20))
        p, q, r = _simplest([A - t1, B - t2, C + t1 + t2])
        if a * q - b * p != 0 and (p, q, r) != tuple(_simplest([a, b, c])):
            break
    stem = ("甲、乙、丙三個箱子內彈珠數量的比原為 %d:%d:%d。從甲箱取出 %d 顆、從乙箱取出 %d 顆，"
            "都放入丙箱後，三箱彈珠數量的比變為 %d:%d:%d。求原來甲、乙、丙三箱各有幾顆彈珠（皆填整數）。") % (
        a, b, c, t1, t2, p, q, r)
    fields = [{"key": "a", "label": "甲箱原有彈珠數（整數）", "mode": "number"},
              {"key": "b", "label": "乙箱原有彈珠數（整數）", "mode": "number"},
              {"key": "c", "label": "丙箱原有彈珠數（整數）", "mode": "number"}]
    ans = {"a": str(A), "b": str(B), "c": str(C)}
    steps = ["設原有 %dk、%dk、%dk 顆；移動後為 %dm、%dm、%dm 顆。" % (a, b, c, p, q, r),
             "%dk − %d = %dm，%dk − %d = %dm。" % (a, t1, p, b, t2, q),
             "解得 k = %d，故原有 %d、%d、%d 顆。" % (k, A, B, C)]
    givens = ["原比 甲:乙:丙 = %d:%d:%d" % (a, b, c), "甲箱取出 %d 顆放入丙箱" % t1,
              "乙箱取出 %d 顆放入丙箱" % t2, "後來比 甲:乙:丙 = %d:%d:%d" % (p, q, r)]
    return _out(kind, seed, stem, "multi_field", ans, givens, steps, fields=fields)


# ---------------------------------------------------------------- 11_m01
def _is_sq(f):
    return (math.isqrt(f.numerator) ** 2 == f.numerator and
            math.isqrt(f.denominator) ** 2 == f.denominator)


def _sqrt_str(f):
    f = Fraction(f)
    n, d = f.numerator, f.denominator
    M = n * d
    s = math.isqrt(M)
    while s > 1 and M % (s * s) != 0:
        s -= 1
    t = M // (s * s)
    coef = Fraction(s, d)
    if t == 1:
        return _fs(coef)
    cn, cd = coef.numerator, coef.denominator
    num = "sqrt(%d)" % t if cn == 1 else "%d*sqrt(%d)" % (cn, t)
    return num if cd == 1 else "%s/%d" % (num, cd)


def _sq_pair(rng, perfect):
    if perfect:
        while True:
            u, v = rng.randint(1, 6), rng.randint(1, 6)
            if u != v and math.gcd(u, v) == 1:
                return v * v, u * u
    while True:
        p, q = _pair(rng, 12)
        if not _is_sq(Fraction(q, p)):
            return p, q


def _g_m01(rng, kind, seed):
    cat = rng.choice(["both", "one", "none"])
    if cat == "both":
        f1, f2 = True, True
    elif cat == "none":
        f1, f2 = False, False
    else:
        f1 = rng.random() < 0.5
        f2 = not f1
    p, q = _sq_pair(rng, f1)
    r, s = _sq_pair(rng, f2)
    A2, A3 = Fraction(q, p), Fraction(s, r)
    area = _rs([1, A2, A3])
    s2, s3 = _sqrt_str(A2), _sqrt_str(A3)
    stem = ("正方形甲、乙、丙的面積滿足 甲:乙 = %d:%d，甲:丙 = %d:%d。"
            "(1) 求面積比 甲:乙:丙（最簡整數比，例如 2:3:5）；"
            "(2) 邊長比 甲:乙:丙 = 1:□:□，請分別填入乙、丙的邊長（甲的邊長視為 1），"
            "以最簡分數或最簡根式表示，例如 3/2、2*sqrt(3)、sqrt(2)/2。") % (p, q, r, s)
    fields = [{"key": "area", "label": "面積比 甲:乙:丙（最簡整數比，如 2:3:5）", "mode": "ratio"},
              {"key": "side_b", "label": "乙的邊長（甲為 1，最簡分數或根式）", "mode": "expression"},
              {"key": "side_c", "label": "丙的邊長（甲為 1，最簡分數或根式）", "mode": "expression"}]
    ans = {"area": area, "side_b": s2, "side_c": s3}
    steps = ["令甲面積為 1，則乙面積 = %s，丙面積 = %s。" % (_fs(A2), _fs(A3)),
             "同乘最小公倍數並約分，面積比 = %s。" % area,
             "邊長比為面積比的平方根：乙 = sqrt(%s) = %s，丙 = sqrt(%s) = %s。" % (_fs(A2), s2, _fs(A3), s3)]
    givens = ["甲、乙、丙皆為正方形", "面積比 甲:乙 = %d:%d" % (p, q), "面積比 甲:丙 = %d:%d" % (r, s),
              "邊長比以甲邊長為 1 標準化"]
    return _out(kind, seed, stem, "multi_field", ans, givens, steps, fields=fields)


# ---------------------------------------------------------------- yes/no
_YN = [{"label": "A", "text": "正確"}, {"label": "B", "text": "錯誤"}]


def _g_c01(rng, kind, seed):
    a = _prim_triple(rng, 1, 9)
    nm = ['x', 'y', 'z']
    p, q = rng.sample(range(3), 2)
    r = 3 - p - q
    if rng.random() < 0.5:
        al, be = a[q], a[p]
    else:
        al, be = rng.choice([(a[p], a[q]), (a[q], a[r]), (a[r], a[p])])
    truth = al * a[p] == be * a[q]
    L, R = _co(al, nm[p]), _co(be, nm[q])
    if rng.random() < 0.5:
        L, R = R, L
    stmt = "%s = %s" % (L, R)
    stem = "已知 x、y、z 為不等於 0 的正數，且 x:y:z = %d:%d:%d。判斷交叉相乘等式「%s」是否正確。" % (a[0], a[1], a[2], stmt)
    steps = ["令 x = %dk，y = %dk，z = %dk，k > 0。" % tuple(a),
             "等式兩邊代入：左右各為 %s。" % ("相同" if truth else "不同"),
             "故此等式%s。" % ("正確" if truth else "錯誤")]
    return _out(kind, seed, stem, "yes_no", "A" if truth else "B",
                ["x:y:z = %d:%d:%d" % tuple(a), "x、y、z 為不等於 0 的正數", "敘述：%s" % stmt,
                 "A=正確，B=錯誤"], steps, choices=[dict(c) for c in _YN])


def _q_stmt(rng, a, want):
    nm = ['x', 'y', 'z']
    V = [Fraction(t) for t in a]
    while True:
        i, j = rng.sample(range(3), 2)
        k = 3 - i - j
        f = rng.randrange(3)
        if f == 0:
            m, n = (a[i], a[j]) if want else (a[j], a[i])
            text = "%s/%s = %d/%d" % (nm[i], nm[j], m, n)
            lhs, rhs = V[i] / V[j], Fraction(m, n)
        elif f == 1:
            m, n = (a[i], a[j]) if want else (a[j], a[i])
            text = "%s/%d = %s/%d" % (nm[i], m, nm[j], n)
            lhs, rhs = V[i] / m, V[j] / n
        else:
            lhs = (V[i] + V[j]) / V[k]
            if want:
                m, n = a[i] + a[j], a[k]
            else:
                m, n = a[i] + a[k], a[j]
            text = "(%s+%s)/%s = %d/%d" % (nm[i], nm[j], nm[k], m, n)
            rhs = Fraction(m, n)
        if (lhs == rhs) == want:
            return text, want


def _g_c02(rng, kind, seed):
    a = _prim_triple(rng, 1, 9)
    want = rng.random() < 0.5
    stmt, truth = _q_stmt(rng, a, want)
    stem = "已知 x、y、z 皆為不等於 0 的正數，且 x:y:z = %d:%d:%d。判斷商的等式「%s」是否正確。" % (a[0], a[1], a[2], stmt)
    steps = ["令 x = %dk，y = %dk，z = %dk，k > 0。" % tuple(a),
             "代入後 k 會約去，比較左右兩邊的值。",
             "故此等式%s。" % ("正確" if truth else "錯誤")]
    return _out(kind, seed, stem, "yes_no", "A" if truth else "B",
                ["x:y:z = %d:%d:%d" % tuple(a), "x、y、z 為不等於 0 的正數", "敘述：%s" % stmt,
                 "A=正確，B=錯誤"], steps, choices=[dict(c) for c in _YN])


# ---------------------------------------------------------------- ch1_u01
def _u_cand(rng, V):
    nm = ['x', 'y', 'z']
    f = rng.randrange(4)
    want = rng.random() < 0.5
    if f == 0:
        t = list(V)
        if not want:
            if rng.random() < 0.5:
                i, j = rng.sample(range(3), 2)
                t[i], t[j] = t[j], t[i]
            else:
                t[rng.randrange(3)] += rng.choice([1, 2])
        truth = (t[0] * V[1] == t[1] * V[0]) and (t[1] * V[2] == t[2] * V[1])
        return "x:y:z = %d:%d:%d" % tuple(t), truth
    i, j = rng.sample(range(3), 2)
    if f == 1:
        m, n = (V[i], V[j]) if want else (V[j], V[i])
        return "%s/%s = %d/%d" % (nm[i], nm[j], m, n), V[i] * n == V[j] * m
    if f == 2:
        m, n = (V[j], V[i]) if want else (V[i], V[j])
        return "%s = %s" % (_co(m, nm[i]), _co(n, nm[j])), m * V[i] == n * V[j]
    m, n = (V[i], V[j]) if want else (V[j], V[i])
    return "%s:%s = %d:%d" % (nm[i], nm[j], m, n), V[i] * n == V[j] * m


def _g_u01(rng, kind, seed):
    while True:
        p, q = _pair(rng)
        r, s = _pair(rng)
        X, Y, Z = _simplest([Fraction(p, q), Fraction(r, s), 1])
        if len({X, Y, Z}) < 3:
            continue
        V = [X, Y, Z]
        T, F = OrderedDict(), OrderedDict()
        for _ in range(400):
            text, truth = _u_cand(rng, V)
            (T if truth else F)[text] = True
            if len(T) >= 6 and len(F) >= 3:
                break
        if len(T) >= 3 and len(F) >= 1:
            break
    tl = list(T.keys())
    fl = list(F.keys())
    chosen = rng.sample(tl, 3)
    false_text = rng.choice(fl)
    opts = chosen + [false_text]
    rng.shuffle(opts)
    letters = "ABCD"
    choices = [{"label": letters[i], "text": opts[i]} for i in range(4)]
    ans = letters[opts.index(false_text)]
    stem = "已知 x、y、z 皆為不等於 0 的正數，且 x:z = %d:%d，y:z = %d:%d。下列哪一個敘述是錯誤的？" % (p, q, r, s)
    steps = ["令 z = 1，則 x = %s，y = %s。" % (_fs(Fraction(p, q)), _fs(Fraction(r, s))),
             "同乘公分母並約分，得 x:y:z = %d:%d:%d。" % (X, Y, Z),
             "逐項檢查比、商與交叉相乘關係，只有選項 %s 不成立。" % ans]
    givens = ["x:z = %d:%d" % (p, q), "y:z = %d:%d" % (r, s), "x、y、z 皆為不等於 0 的正數"] + [
        "選項%s：%s" % (c["label"], c["text"]) for c in choices]
    return _out(kind, seed, stem, "single_choice", ans, givens, steps, choices=choices)


_DISPATCH = {"11_b01a": _g_b01a, "11_b01b": _g_b01b, "11_b02": _g_b02,
             "11_b03a": _g_b03a, "11_b03b": _g_b03b, "11_b03c": _g_b03c,
             "11_b04": _g_b04, "11_b05": _g_b05, "11_m01": _g_m01,
             "ch1_c01": _g_c01, "ch1_c02": _g_c02, "ch1_u01": _g_u01}


def generate(kind, seed):
    if kind not in _DISPATCH:
        raise ValueError("unknown kind: %s" % kind)
    rng = random.Random("%s|%s" % (kind, seed))
    return _DISPATCH[kind](rng, kind, seed)