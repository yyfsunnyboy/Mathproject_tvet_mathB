import random
import math
import re
from fractions import Fraction
from math import gcd
from itertools import product
from collections import Counter

NZ9 = [i for i in range(-9, 10) if i]
NZ8 = [i for i in range(-8, 9) if i]


# ---------- basic helpers ----------
def poly_str(cs, v="x"):
    out = []
    for pw in range(len(cs) - 1, -1, -1):
        c = cs[pw]
        if c == 0:
            continue
        a = abs(c)
        if pw == 0:
            body = str(a)
        else:
            body = ("" if a == 1 else str(a)) + v + ("" if pw == 1 else "^%d" % pw)
        if not out:
            out.append(("-" if c < 0 else "") + body)
        else:
            out.append((" - " if c < 0 else " + ") + body)
    return "".join(out) if out else "0"


def pmul(a, b):
    r = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            r[i + j] += x * y
    return r


def expand(k, facs):
    r = [k]
    for p, q in facs:
        r = pmul(r, [q, p])
    return r


def lin(p, q, v="x"):
    return "(" + poly_str([q, p], v) + ")"


def fstr(k, facs, v="x"):
    cnt = Counter(tuple(f) for f in facs)
    parts = []
    for (p, q) in sorted(cnt):
        s = lin(p, q, v)
        if cnt[(p, q)] > 1:
            s += "^%d" % cnt[(p, q)]
        parts.append(s)
    pre = [] if k == 1 else [str(k)]
    return "*".join(pre + parts)


def divs(n):
    n = abs(n)
    return [d for d in range(1, n + 1) if n % d == 0]


def valid(f):
    return f[0] >= 1 and f[1] != 0 and gcd(f[0], abs(f[1])) == 1


def pick_fac(rng, pmax, qmax, sign=0, pmin=1):
    while True:
        p = rng.randint(pmin, pmax)
        q = rng.randint(1, qmax) * (sign or rng.choice((-1, 1)))
        if gcd(p, abs(q)) == 1:
            return (p, q)


def divides(f, cs):
    r = Fraction(-f[1], f[0])
    return sum(Fraction(c) * r ** i for i, c in enumerate(cs)) == 0


def pack(kind, seed, stem, mode, answer, givens, steps, fields=None, choices=None, diagram=None):
    return dict(kind=kind, seed=seed, stem=stem, answer_mode=mode, answer=answer,
                givens=givens, reference_steps=steps, fields=fields,
                choices=choices, diagram=diagram)


def mkchoices(texts):
    return [{"key": "ABCD"[i], "text": t} for i, t in enumerate(texts)]


def svg_open(w, h):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" '
            'font-family="sans-serif" font-size="22"><rect x="0" y="0" width="%d" height="%d" fill="white"/>'
            % (w, h, w, h, w, h))


def fact_steps(k, facs, v, cs):
    st = []
    base = [c // k for c in cs]
    if k != 1:
        st.append("先提出共同的數字因數 %d，得到 %d(%s)。" % (k, k, poly_str(base, v)))
    (p1, q1), (p2, q2) = sorted(facs)
    st.append("括號內二次項係數 %d 拆成 %d × %d，常數項 %d 拆成 %d × %d。" % (base[2], p1, p2, base[0], q1, q2))
    st.append("十字交乘：%d×%d + %d×%d = %d，剛好等於一次項係數 %d。" % (p1, q2, p2, q1, p1 * q2 + p2 * q1, base[1]))
    st.append("所以 %s = %s。" % (poly_str(cs, v), fstr(k, facs, v)))
    return st


def fact_pack(kind, seed, v, k, facs):
    facs = sorted(tuple(f) for f in facs)
    cs = expand(k, facs)
    stem = "將 %s 因式分解，分解到不能再分解為止（數字因數要提出，各一次因式的係數需互質；答案以 * 連接各因式）。" % poly_str(cs, v)
    givens = {"variable": v, "expression": poly_str(cs, v),
              "coefficients_desc": [cs[2], cs[1], cs[0]],
              "numeric_factor": k, "linear_factors": [list(f) for f in facs]}
    return pack(kind, seed, stem, "fully_factorized", fstr(k, facs, v), givens,
                fact_steps(k, facs, v, cs))


# ---------- cross multiplication ----------
def row_solutions(p1, p2, b, c):
    sol = []
    for d in divs(c):
        for q1 in (d, -d):
            q2 = c // q1
            if p1 * q2 + p2 * q1 == b:
                sol.append((q1, q2))
    return sol


def cross_svg(v, p1, p2, expr):
    W, H = 820, 490
    s = [svg_open(W, H)]
    s.append('<text x="30" y="40">十字交乘：%s</text>' % expr)
    l1 = ("" if p1 == 1 else str(p1)) + v
    l2 = ("" if p2 == 1 else str(p2)) + v
    s.append('<text x="60" y="165" font-size="30">%s</text>' % l1)
    s.append('<text x="60" y="275" font-size="30">%s</text>' % l2)
    s.append('<line x1="135" y1="150" x2="290" y2="255" stroke="black" stroke-width="2"/>')
    s.append('<line x1="135" y1="260" x2="290" y2="145" stroke="black" stroke-width="2"/>')

    def box(x, y, w, n):
        return ('<rect x="%d" y="%d" width="%d" height="50" fill="white" stroke="black" stroke-width="2"/>'
                '<text x="%d" y="%d">(%d)</text>' % (x, y, w, x, y - 8, n))
    s.append(box(300, 125, 90, 1))
    s.append(box(300, 235, 90, 2))
    s.append(box(470, 235, 90, 3))
    s.append(box(470, 125, 90, 4))
    s.append('<text x="575" y="267">(3) 左上 × 右下</text>')
    s.append('<text x="575" y="157">(4) 左下 × 右上</text>')
    s.append(box(470, 335, 90, 5))
    s.append('<text x="575" y="367">(5) = (3) + (4)</text>')
    s.append(box(300, 420, 300, 6))
    s.append('<text x="615" y="452">(6) 因式分解</text>')
    s.append('</svg>')
    return "".join(s)


def b01(rng, kind, seed, monic):
    while True:
        if monic:
            p1 = p2 = 1
            q1 = rng.choice(NZ9)
            q2 = rng.choice(NZ9)
            if q1 > q2:
                q1, q2 = q2, q1
        else:
            p1 = rng.randint(1, 3)
            p2 = rng.randint(max(2, p1 + 1), 5)
            q1 = rng.choice(NZ8)
            q2 = rng.choice(NZ8)
            if gcd(p1, abs(q1)) != 1 or gcd(p2, abs(q2)) != 1:
                continue
        a, b, c = p1 * p2, p1 * q2 + p2 * q1, q1 * q2
        if b == 0:
            continue
        sol = row_solutions(p1, p2, b, c)
        if monic:
            sol = [t for t in sol if t[0] <= t[1]]
        if len(sol) == 1:
            break
    v = "x"
    cs = [c, b, a]
    expr = poly_str(cs, v)
    fields = [
        {"key": "r1", "label": "(1) 第一列右側的常數", "mode": "number"},
        {"key": "r2", "label": "(2) 第二列右側的常數", "mode": "number"},
        {"key": "cross1", "label": "(3) 左上係數 × 右下常數 的積", "mode": "number"},
        {"key": "cross2", "label": "(4) 左下係數 × 右上常數 的積", "mode": "number"},
        {"key": "cross_sum", "label": "(5) (3) 與 (4) 相加的結果", "mode": "number"},
        {"key": "factored", "label": "(6) 完整的因式分解結果", "mode": "fully_factorized"},
    ]
    ans = {"r1": str(q1), "r2": str(q2), "cross1": str(p1 * q2), "cross2": str(p2 * q1),
           "cross_sum": str(b), "factored": fstr(1, [(p1, q1), (p2, q2)], v)}
    rule = "規定 (1) ≤ (2)。" if monic else "左側兩列的一次項係數已如圖所示，依圖中順序填寫。"
    stem = ("用十字交乘法分解 %s。請填寫圖中 (1)～(6) 六個空格：(1)(2) 為右側兩個帶正負號的常數，"
            "(3)(4) 為兩組交叉相乘的積，(5) 為兩積的和，(6) 為完整的因式分解（以 * 連接各因式）。%s" % (expr, rule))
    givens = {"variable": v, "expression": expr, "coefficients_desc": [a, b, c],
              "left_column": [p1, p2], "right_constants": [q1, q2],
              "ordering_rule": "c<=d" if monic else "left column order as displayed (p1<p2)"}
    steps = ["二次項係數 %d 拆成左側 %d 與 %d；常數項 %d 拆成右側 (1)×(2)。" % (a, p1, p2, c),
             "試出右側常數為 %d 與 %d。" % (q1, q2),
             "交叉相乘：(3) = %d×%d = %d，(4) = %d×%d = %d。" % (p1, q2, p1 * q2, p2, q1, p2 * q1),
             "(5) = %d + %d = %d，等於一次項係數 %d，檢查成功。" % (p1 * q2, p2 * q1, b, b),
             "因式分解結果：%s。" % fstr(1, [(p1, q1), (p2, q2)], v)]
    return pack(kind, seed, stem, "multi_field", ans, givens, steps, fields=fields,
                diagram=[cross_svg(v, p1, p2, expr)])


# ---------- factorization kinds ----------
def k_b03a(rng, kind, seed):
    while True:
        c, d = rng.choice(NZ9), rng.choice(NZ9)
        if c * d < 0 and c + d != 0:
            break
    return fact_pack(kind, seed, "x", 1, [(1, c), (1, d)])


def k_b03b(rng, kind, seed):
    while True:
        sg = rng.choice((-1, 1))
        f1, f2 = pick_fac(rng, 3, 7, sg), pick_fac(rng, 3, 7, sg)
        if f1 != f2 and f1[0] * f2[0] >= 2:
            break
    return fact_pack(kind, seed, "x", 1, [f1, f2])


def k_b03c(rng, kind, seed):
    while True:
        f1, f2 = pick_fac(rng, 3, 8), pick_fac(rng, 3, 8)
        if f1 != f2 and expand(-1, [f1, f2])[1] != 0:
            break
    return fact_pack(kind, seed, "y", -1, [f1, f2])


def k_b03d(rng, kind, seed):
    k = rng.randint(2, 7)
    f = pick_fac(rng, 3, 6)
    return fact_pack(kind, seed, "x", k, [f, f])


def k_m01a(rng, kind, seed):
    while True:
        f1, f2 = pick_fac(rng, 4, 8), pick_fac(rng, 4, 8)
        if f1 != f2 and f1[1] * f2[1] < 0 and f1[0] * f2[0] >= 2 and expand(1, [f1, f2])[1] != 0:
            break
    return fact_pack(kind, seed, "x", 1, [f1, f2])


def k_k02b(rng, kind, seed):
    while True:
        f1, f2 = pick_fac(rng, 3, 8), pick_fac(rng, 3, 8)
        if f1 != f2 and 2 <= f1[0] * f2[0] <= 8 and expand(1, [f1, f2])[1] != 0:
            break
    return fact_pack(kind, seed, "x", 1, [f1, f2])


def k_k02c(rng, kind, seed):
    while True:
        f1, f2 = pick_fac(rng, 5, 9, pmin=2), pick_fac(rng, 5, 9, pmin=2)
        if f1 != f2 and f1[1] * f2[1] < 0 and expand(1, [f1, f2])[1] != 0:
            break
    return fact_pack(kind, seed, "t", 1, [f1, f2])


def k_k02e(rng, kind, seed):
    k = -rng.randint(2, 6)
    while True:
        f1, f2 = pick_fac(rng, 2, 7), pick_fac(rng, 2, 7)
        if f1 != f2:
            break
    return fact_pack(kind, seed, "x", k, [f1, f2])


# ---------- single choice: factorization ----------
def k_b02(rng, kind, seed):
    while True:
        f1, f2 = pick_fac(rng, 3, 8), pick_fac(rng, 3, 8)
        if f1 != f2 and expand(1, [f1, f2])[1] != 0:
            break
    cs = expand(1, [f1, f2])
    (p1, q1), (p2, q2) = f1, f2
    pairs = [((p1, -q1), (p2, -q2)), ((p1, q2), (p2, q1)), ((p1, -q2), (p2, -q1)),
             ((p1, q1), (p2, -q2)), ((p1, -q1), (p2, q2)), ((p2, q1), (p1, q2)),
             ((p1, q1 + 1), (p2, q2)), ((p1, q1), (p2, q2 - 1))]
    pool = {}

    def add(a, b):
        if valid(a) and valid(b):
            pr = tuple(sorted((a, b)))
            c2 = tuple(expand(1, list(pr)))
            if c2 != tuple(cs) and c2 not in pool:
                pool[c2] = pr
    for a, b in pairs:
        add(a, b)
    while len(pool) < 3:
        add(pick_fac(rng, 3, 8), pick_fac(rng, 3, 8))
    opts = [tuple(sorted((f1, f2)))] + rng.sample(list(pool.values()), 3)
    order = list(range(4))
    rng.shuffle(order)
    expr = poly_str(cs, "x")
    texts = []
    for i in order:
        pr = opts[i]
        texts.append("%s = %s%s" % (expr, lin(pr[0][0], pr[0][1]), lin(pr[1][0], pr[1][1])))
    ans = "ABCD"[order.index(0)]
    givens = {"variable": "x", "expression": expr, "coefficients_desc": [cs[2], cs[1], cs[0]],
              "options": [{"key": "ABCD"[j], "factors": [list(f) for f in opts[i]],
                           "expanded_desc": expand(1, list(opts[i]))[::-1]} for j, i in enumerate(order)],
              "correct_key": ans}
    steps = ["把每個選項的兩個一次式乘開，與 %s 比較。" % expr,
             "正確的乘積為 %s%s，展開後為 %s。" % (lin(*f1), lin(*f2), expr),
             "其餘三個選項展開後的一次項或常數項與原式不同，所以只有 %s 正確。" % ans]
    return pack(kind, seed, "下列哪一個因式分解是正確的？", "single_choice", ans, givens, steps,
                choices=mkchoices(texts))


def k_b04(rng, kind, seed):
    while True:
        fa, fb, fc = pick_fac(rng, 3, 7), pick_fac(rng, 3, 7), pick_fac(rng, 3, 7)
        if len({fa, fb, fc}) < 3:
            continue
        P1, P2 = expand(1, [fa, fb]), expand(1, [fa, fc])
        fd = None
        for cand in [(fa[0], -fa[1]), (fa[0], fa[1] + 1), (fa[0], fa[1] - 1), (fa[0] + 1, fa[1])]:
            if valid(cand) and cand not in (fa, fb, fc) and not divides(cand, P1) and not divides(cand, P2):
                fd = cand
                break
        if fd is None:
            continue
        opts = [fa, fb, fc, fd]
        both = [f for f in opts if divides(f, P1) and divides(f, P2)]
        if both == [fa]:
            break
    order = list(range(4))
    rng.shuffle(order)
    shown = [opts[i] for i in order]
    ans = "ABCD"[order.index(0)]
    stem = "甲 = %s，乙 = %s。下列哪一個一次式同時是甲與乙的因式？" % (poly_str(P1), poly_str(P2))
    texts = [poly_str([f[1], f[0]]) for f in shown]
    givens = {"variable": "x", "poly_a_desc": P1[::-1], "poly_b_desc": P2[::-1],
              "options": [{"key": "ABCD"[j], "p": f[0], "q": f[1], "root": str(Fraction(-f[1], f[0])),
                           "divides_a": divides(f, P1), "divides_b": divides(f, P2)} for j, f in enumerate(shown)],
              "correct_key": ans}
    steps = ["把甲因式分解：%s = %s%s。" % (poly_str(P1), lin(*fa), lin(*fb)),
             "把乙因式分解：%s = %s%s。" % (poly_str(P2), lin(*fa), lin(*fc)),
             "兩式都含有 %s，其他一次因式只出現在其中一式或都不是因式，所以答案是 %s。" % (lin(*fa), ans)]
    return pack(kind, seed, stem, "single_choice", ans, givens, steps, choices=mkchoices(texts))


# ---------- evaluation ----------
def k_m01b(rng, kind, seed):
    while True:
        f1, f2 = pick_fac(rng, 4, 9), pick_fac(rng, 4, 9)
        if f1 != f2 and f1[0] * f2[0] >= 2 and expand(1, [f1, f2])[1] != 0:
            break
    cs = expand(1, [f1, f2])
    N = rng.randint(60, 999)
    val = cs[2] * N * N + cs[1] * N + cs[0]
    v2 = (f1[0] * N + f1[1]) * (f2[0] * N + f2[1])
    assert val == v2
    expr = poly_str(cs, "x")
    stem = "已知 x = %d，求 %s 的值。（可先因式分解再代入計算）" % (N, expr)
    givens = {"variable": "x", "x_value": N, "expression": expr, "coefficients_desc": [cs[2], cs[1], cs[0]],
              "linear_factors": [list(f1), list(f2)]}
    steps = ["先因式分解：%s = %s%s。" % (expr, lin(*f1), lin(*f2)),
             "代入 x = %d：第一個因式為 %d，第二個因式為 %d。" % (N, f1[0] * N + f1[1], f2[0] * N + f2[1]),
             "相乘得 %d × %d = %d。" % (f1[0] * N + f1[1], f2[0] * N + f2[1], val)]
    return pack(kind, seed, stem, "number", str(Fraction(val)), givens, steps)


# ---------- tiles ----------
def tile_svg(v, n1, n2, n3):
    W, H = 800, 360
    s = [svg_open(W, H)]
    s.append('<text x="40" y="45">%s × %s 的正方形磚</text>' % (v, v))
    s.append('<text x="290" y="45">%s × 1 的長方形磚</text>' % v)
    s.append('<text x="540" y="45">1 × 1 的小正方形磚</text>')
    s.append('<rect x="60" y="80" width="120" height="120" fill="#cfe8ff" stroke="black" stroke-width="2"/>')
    s.append('<rect x="300" y="120" width="120" height="40" fill="#ffe3b3" stroke="black" stroke-width="2"/>')
    s.append('<rect x="560" y="120" width="40" height="40" fill="#d9f2d0" stroke="black" stroke-width="2"/>')
    s.append('<text x="40" y="250">數量：%d 塊</text>' % n1)
    s.append('<text x="290" y="250">數量：%d 塊</text>' % n2)
    s.append('<text x="540" y="250">數量：%d 塊</text>' % n3)
    s.append('<text x="40" y="320">（圖僅示意三種磚的形狀，並非實際比例）</text>')
    s.append('</svg>')
    return "".join(s)


def pos_facs(a, b, c):
    s = set()
    for p1 in divs(a):
        p2 = a // p1
        for q1 in divs(c):
            q2 = c // q1
            if p1 * q2 + p2 * q1 == b:
                s.add(tuple(sorted(((p1, q1), (p2, q2)))))
    return s


def tile_rect(rng, pmax, qmax):
    while True:
        f1 = pick_fac(rng, pmax, qmax, 1)
        f2 = pick_fac(rng, pmax, qmax, 1)
        if f1 == f2 or f1[0] * f2[0] < 2:
            continue
        cs = expand(1, [f1, f2])
        if len(pos_facs(cs[2], cs[1], cs[0])) == 1:
            return f1, f2, cs


def tile_givens(v, cs, f1, f2):
    return {"variable": v,
            "tiles": [{"type": "square", "sides": [v, v], "count": cs[2]},
                      {"type": "rectangle", "sides": [v, "1"], "count": cs[1]},
                      {"type": "unit_square", "sides": ["1", "1"], "count": cs[0]}],
            "area_coefficients_desc": [cs[2], cs[1], cs[0]],
            "rectangle_rule": "all tiles used, no overlap, no gap; both side lengths are linear in the variable with positive integer coefficients",
            "linear_factors": [list(f1), list(f2)]}


def k_m02(rng, kind, seed):
    v = "x"
    f1, f2, cs = tile_rect(rng, 3, 5)
    (p1, q1), (p2, q2) = f1, f2
    stem = ("有三種磚：邊長 x 的正方形 %d 塊、長 x 寬 1 的長方形 %d 塊、邊長 1 的小正方形 %d 塊。"
            "將全部磚不重疊、無空隙地拼成一個長方形，且長與寬都是 x 的一次式（x 的係數與常數都是正整數）。"
            "求此長方形的周長（以 x 表示）。" % (cs[2], cs[1], cs[0]))
    ans = poly_str([2 * (q1 + q2), 2 * (p1 + p2)], v)
    steps = ["總面積為 %s。" % poly_str(cs, v),
             "因式分解得 %s%s，所以長與寬分別為 %s 與 %s。" % (lin(p1, q1, v), lin(p2, q2, v), poly_str([q1, p1], v), poly_str([q2, p2], v)),
             "周長 = 2 × (長 + 寬) = 2 × (%s) = %s。" % (poly_str([q1 + q2, p1 + p2], v), ans)]
    return pack(kind, seed, stem, "expression", ans, tile_givens(v, cs, f1, f2), steps,
                diagram=[tile_svg(v, cs[2], cs[1], cs[0])])


def k_l02(rng, kind, seed):
    v = "a"
    f1, f2, cs = tile_rect(rng, 4, 6)
    (p1, q1), (p2, q2) = f1, f2
    stem = ("有三種磚：邊長 a 的正方形 %d 塊、長 a 寬 1 的長方形 %d 塊、邊長 1 的小正方形 %d 塊。"
            "將全部磚不重疊、無空隙地拼成一個長方形，且長與寬都是 a 的一次式（a 的係數與常數都是正整數）。"
            "求此長方形的長與寬之和（以 a 表示）。" % (cs[2], cs[1], cs[0]))
    ans = poly_str([q1 + q2, p1 + p2], v)
    steps = ["總面積為 %s。" % poly_str(cs, v),
             "因式分解得 %s%s，長與寬分別為 %s 與 %s。" % (lin(p1, q1, v), lin(p2, q2, v), poly_str([q1, p1], v), poly_str([q2, p2], v)),
             "長與寬之和為 %s。" % ans]
    return pack(kind, seed, stem, "expression", ans, tile_givens(v, cs, f1, f2), steps,
                diagram=[tile_svg(v, cs[2], cs[1], cs[0])])


def k_l01(rng, kind, seed):
    v = "a"
    n1, n2, n3 = rng.randint(1, 9), rng.randint(1, 9), rng.randint(1, 9)
    stem = ("有三種磚：邊長 a 的正方形 %d 塊、長 a 寬 1 的長方形 %d 塊、邊長 1 的小正方形 %d 塊。"
            "求全部磚的總面積（以 a 表示的多項式）。" % (n1, n2, n3))
    ans = poly_str([n3, n2, n1], v)
    givens = {"variable": v,
              "tiles": [{"type": "square", "sides": [v, v], "count": n1},
                        {"type": "rectangle", "sides": [v, "1"], "count": n2},
                        {"type": "unit_square", "sides": ["1", "1"], "count": n3}]}
    steps = ["大正方形每塊面積 a^2，共 %d 塊：%d a^2。" % (n1, n1),
             "長方形每塊面積 a，共 %d 塊：%d a。" % (n2, n2),
             "小正方形每塊面積 1，共 %d 塊：%d。" % (n3, n3),
             "總面積 = %s。" % ans]
    return pack(kind, seed, stem, "expression", ans, givens, steps, diagram=[tile_svg(v, n1, n2, n3)])


# ---------- expansion coefficient ----------
def k_u02(rng, kind, seed):
    while True:
        p, r = rng.randint(1, 4), rng.randint(1, 3)
        q = rng.choice([i for i in range(-7, 8) if i])
        if max(p, r) < 2:
            continue
        correct = (r, p * q)
        cand = [(1, p * q), (r, -p * q), (p, r * q), (r, p + q), (p * r, q), (r, r * q), (p, p * q)]
        pool = []
        for c in cand:
            if c != correct and c not in pool and c != (0, 0):
                pool.append(c)
        if len(pool) >= 3:
            break
    opts = [correct] + rng.sample(pool, 3)
    order = list(range(4))
    rng.shuffle(order)
    f1 = "(%sx + a)" % ("" if p == 1 else str(p))
    f2 = lin(r, q, "x")
    stem = "a 為常數。將 %s%s 展開後，x 項的係數為下列哪一個？" % (f1, f2)
    texts = [poly_str([opts[i][1], opts[i][0]], "a") for i in order]
    ans = "ABCD"[order.index(0)]
    givens = {"factor1": {"x_coeff": p, "constant": "a"}, "factor2": {"x_coeff": r, "constant": q},
              "options": [{"key": "ABCD"[j], "a_coeff": opts[i][0], "constant": opts[i][1]} for j, i in enumerate(order)],
              "correct_key": ans}
    steps = ["x 項由兩部分組成：%d x × %d 與 a × %d x。" % (p, q, r),
             "合併得 (%d)x + %d a x，也就是係數為 %s。" % (p * q, r, poly_str([p * q, r], "a")),
             "只有選項 %s 與此相同。" % ans]
    return pack(kind, seed, stem, "single_choice", ans, givens, steps, choices=mkchoices(texts))


# ---------- three polynomials ----------
def k_u04(rng, kind, seed):
    while True:
        fs = [pick_fac(rng, 3, 7) for _ in range(5)]
        if len(set(fs)) < 5:
            continue
        s, a1, a2, b1, b2 = fs
        pair = rng.choice([(0, 1), (0, 2), (1, 2)])
        third = 3 - pair[0] - pair[1]
        sets = [None] * 3
        sets[pair[0]] = [s, a1]
        sets[pair[1]] = [s, a2]
        sets[third] = [b1, b2]
        share = [(i, j) for i in range(3) for j in range(i + 1, 3) if set(sets[i]) & set(sets[j])]
        if share == [pair]:
            break
    forms = [0, 1, 2]
    rng.shuffle(forms)
    names = ["甲", "乙", "丙"]
    lines, gl = [], []
    for i in range(3):
        fl = list(sets[i])
        rng.shuffle(fl)
        k = rng.choice((2, 3, -2, -3)) if forms[i] == 2 else 1
        cs = expand(k, fl)
        if forms[i] == 0:
            txt = poly_str(cs)
        elif forms[i] == 1:
            txt = "".join(lin(*f) for f in fl)
        else:
            txt = str(k) + "".join(lin(*f) for f in fl)
        lines.append("%s = %s" % (names[i], txt))
        gl.append({"label": names[i], "form": forms[i], "numeric_factor": k,
                   "linear_factors": [list(f) for f in fl], "coefficients_desc": cs[::-1],
                   "roots": [str(Fraction(-f[1], f[0])) for f in fl]})
    labels = ["甲與乙", "甲與丙", "乙與丙"]
    texts = labels + ["任兩式都沒有共同的一次因式"]
    ans = "ABC"[[(0, 1), (0, 2), (1, 2)].index(pair)]
    stem = "三個多項式如下：" + "；".join(lines) + "。哪一組有共同的一次因式？（恰有一組成立）"
    givens = {"polynomials": gl, "options": [{"key": "ABCD"[i], "text": texts[i]} for i in range(4)], "correct_key": ans}
    steps = ["把三式都化成一次因式的乘積（必要時先展開或因式分解）。",
             "比較各式的一次因式，只有 %s 含有相同的一次因式 %s。" % (labels["ABC".index(ans)], lin(*s)),
             "其餘兩組的一次因式都不相同，所以答案是 %s。" % ans]
    return pack(kind, seed, stem, "single_choice", ans, givens, steps, choices=mkchoices(texts))


# ---------- unknown integers a, b, c ----------
def solve_abc(m, A, B, C):
    if A % m:
        return []
    b = A // m
    sol = []
    for d in divs(C):
        for a in (d, -d):
            c = C // a
            if m * c + b * a == B:
                sol.append((a, b, c))
    return sol


def gen_abc(rng, mchoices, bvals):
    while True:
        m = rng.choice(mchoices)
        a, c = rng.choice(NZ9), rng.choice(NZ9)
        b = rng.choice(bvals)
        A, B, C = m * b, m * c + a * b, a * c
        if solve_abc(m, A, B, C) == [(a, b, c)]:
            return m, a, b, c, A, B, C


def k_u05(rng, kind, seed):
    m, a, b, c, A, B, C = gen_abc(rng, [2, 3, 4], [-4, -3, -2, -1, 1, 2, 3, 4])
    val = {"a": a, "b": b, "c": c}
    while True:
        pool = {}
        for _ in range(16):
            t = rng.randint(0, 7)
            x = rng.choice("abc")
            vx = val[x]
            if t == 0:
                sg = rng.choice((1, -1))
                pool["%s 為%s數" % (x, "正" if sg > 0 else "負")] = (vx > 0) == (sg > 0)
            elif t == 1:
                par = rng.choice((0, 1))
                pool["%s 為%s數" % (x, "偶" if par == 0 else "奇")] = vx % 2 == par
            elif t == 2:
                k = rng.randint(2, 5)
                pool["%s 是 %d 的倍數" % (x, k)] = vx % k == 0
            elif t == 3:
                t0 = a + c + rng.choice((0, 0, 1, -1, 2, -2))
                pool["a + c = %d" % t0] = (a + c == t0)
            elif t == 4:
                t0 = b + c + rng.choice((0, 0, 1, -1, 2, -2))
                pool["b + c = %d" % t0] = (b + c == t0)
            elif t == 5:
                sm = rng.choice((True, False))
                pool["a 與 c %s" % ("同號" if sm else "異號")] = ((a * c > 0) == sm)
            elif t == 6:
                if abs(a) != abs(c):
                    gt = rng.choice((True, False))
                    pool["|a| %s |c|" % (">" if gt else "<")] = ((abs(a) > abs(c)) == gt)
            else:
                sm = rng.choice((True, False))
                pool["a 與 b %s" % ("同號" if sm else "異號")] = ((a * b > 0) == sm)
        T = [k for k, tv in pool.items() if tv]
        F = [k for k, tv in pool.items() if not tv]
        if len(T) >= 3 and F:
            break
    items = [(t, True) for t in rng.sample(T, 3)] + [(rng.choice(F), False)]
    rng.shuffle(items)
    ans = "ABCD"[[i for i, it in enumerate(items) if not it[1]][0]]
    stem = ("已知 a、b、c 都是整數，且 %s = (%dx + a)(bx + c)。下列哪一個敘述是錯誤的？" % (poly_str([C, B, A]), m))
    givens = {"variable": "x", "first_factor_x_coeff": m, "expression_coefficients_desc": [A, B, C],
              "unique_integer_solution": {"a": a, "b": b, "c": c},
              "options": [{"key": "ABCD"[i], "text": it[0], "is_true": it[1]} for i, it in enumerate(items)],
              "correct_key": ans}
    steps = ["比較 x^2 係數：%d × b = %d，所以 b = %d。" % (m, A, b),
             "比較常數項：a × c = %d；比較 x 項：%d c + %d a = %d。" % (C, m, b, B),
             "依常數項的整數因數逐一試驗，唯一滿足的是 a = %d，c = %d。" % (a, c),
             "逐項檢查各敘述，只有選項 %s 不成立。" % ans]
    return pack(kind, seed, stem, "single_choice", ans, givens, steps,
                choices=mkchoices([it[0] for it in items]))


def k_e01(rng, kind, seed):
    m, a, b, c, A, B, C = gen_abc(rng, [2, 3, 5], [1, 2, 3, 4])
    s = a + b + c
    cands = [a + b - c, a - b + c, -a + b + c, a - b - c, s + 1, s - 1]
    pool = []
    for x in cands:
        if x != s and x not in pool:
            pool.append(x)
    while len(pool) < 3:
        x = s + rng.choice((-4, -3, -2, 2, 3, 4))
        if x != s and x not in pool:
            pool.append(x)
    opts = [s] + rng.sample(pool, 3)
    rng.shuffle(opts)
    ans = "ABCD"[opts.index(s)]
    stem = ("已知 a、b、c 都是整數，且 %s = (%dx + a)(bx + c)。求 a + b + c 的值。" % (poly_str([C, B, A]), m))
    givens = {"variable": "x", "first_factor_x_coeff": m, "expression_coefficients_desc": [A, B, C],
              "unique_integer_solution": {"a": a, "b": b, "c": c}, "correct_sum": s,
              "options": [{"key": "ABCD"[i], "value": o} for i, o in enumerate(opts)], "correct_key": ans}
    steps = ["比較 x^2 係數：%d × b = %d，所以 b = %d。" % (m, A, b),
             "常數項 a × c = %d，且 x 項 %d c + %d a = %d。" % (C, m, b, B),
             "試整數因數，唯一解為 a = %d，c = %d。" % (a, c),
             "a + b + c = %d + %d + %d = %d。" % (a, b, c, s)]
    return pack(kind, seed, stem, "single_choice", ans, givens, steps,
                choices=mkchoices([str(o) for o in opts]))


BUILDERS = {
    "32_b01a": lambda r, k, s: b01(r, k, s, True),
    "32_b01b": lambda r, k, s: b01(r, k, s, False),
    "32_b02": k_b02,
    "32_b03a": k_b03a,
    "32_b03b": k_b03b,
    "32_b03c": k_b03c,
    "32_b03d": k_b03d,
    "32_b04": k_b04,
    "32_m01a": k_m01a,
    "32_m01b": k_m01b,
    "32_m02": k_m02,
    "ch3_u02": k_u02,
    "ch3_u04": k_u04,
    "ch3_u05": k_u05,
    "ch3_k02b": k_k02b,
    "ch3_k02c": k_k02c,
    "ch3_k02e": k_k02e,
    "ch3_e01": k_e01,
    "ch3_l01": k_l01,
    "ch3_l02": k_l02,
}


def generate(kind, seed):
    if kind not in BUILDERS:
        raise ValueError("unknown kind: %s" % kind)
    rng = random.Random(kind + str(seed))
    return BUILDERS[kind](rng, kind, seed)