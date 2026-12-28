import random
from fractions import Fraction as F

SUP = {2: '²', 3: '³', 4: '⁴'}


def R(rng, lo, hi):
    while True:
        v = rng.randint(lo, hi)
        if v:
            return F(v)


def num(c, tex, p):
    c = abs(F(c))
    if c.denominator == 1:
        return str(c.numerator)
    if tex:
        return "\\frac{%d}{%d}" % (c.numerator, c.denominator)
    return ("(%d/%d)" if p > 0 else "%d/%d") % (c.numerator, c.denominator)


def mon(p):
    return "" if p == 0 else ("x" if p == 1 else "x^%d" % p)


def term(c, p, tex=False, first=False):
    c = F(c)
    a = abs(c)
    body = num(a, tex, p) if (p == 0 or a != 1) else ""
    body += mon(p)
    if c < 0:
        s = "-" if first else " - "
    else:
        s = "" if first else " + "
    return s + body


def pstr(P, tex=False, order='desc'):
    ps = sorted([p for p, c in P.items() if c != 0], reverse=(order == 'desc'))
    if not ps:
        return "0"
    return "".join(term(P[p], p, tex, i == 0) for i, p in enumerate(ps))


def tstr(lst, tex=True):
    return "".join(term(c, p, tex, i == 0) for i, (c, p) in enumerate(lst))


def M(s):
    return "\\(" + s + "\\)"


def padd(A, B, k=1):
    r = dict(A)
    for p, c in B.items():
        r[p] = r.get(p, F(0)) + k * c
    return {p: c for p, c in r.items() if c != 0}


def deg(P):
    return max(P) if P else None


def jp(P):
    return [[p, str(c)] for p, c in sorted(P.items(), reverse=True)]


def rpoly(rng, powers, lo=-9, hi=9, frac=False):
    P = {}
    for p in powers:
        c = R(rng, lo, hi)
        if frac and rng.random() < 0.4:
            c = F(rng.choice([-5, -3, -1, 1, 3, 5]), 2)
        P[p] = c
    return P


def shuf(rng, P, tex=True):
    items = [(c, p) for p, c in P.items()]
    desc = sorted(items, key=lambda t: -t[1])
    asc = list(reversed(desc))
    for _ in range(30):
        rng.shuffle(items)
        if len(items) < 3 or (items != desc and items != asc):
            break
    return tstr(items, tex)


def comb(terms, powers):
    out = []
    for p in powers:
        s = ""
        r = F(0)
        for i, (P, k) in enumerate(terms):
            v = P.get(p, F(0))
            r += k * v
            if i == 0:
                s += ("(%s)" if k == 1 else "-(%s)") % v
            else:
                s += (" + (%s)" if k == 1 else " - (%s)") % v
        nm = "常數項" if p == 0 else mon(p) + " 項係數"
        out.append("%s:%s = %s" % (nm, s, r))
    return out


def mk_choices(rng, items):
    items = list(items)
    rng.shuffle(items)
    ch = [{"label": "ABCD"[i], "text": t} for i, (t, _, _) in enumerate(items)]
    ans = [("ABCD"[i]) for i, (_, ok, _) in enumerate(items) if ok][0]
    return ch, ans, items


YN = [{"label": "A", "text": "正確"}, {"label": "B", "text": "錯誤"}]


def cell(v, p, j):
    isu = isinstance(v, str)
    if isu:
        neg = False
        sc = v
    else:
        neg = v < 0
        a = abs(v)
        sc = "" if (a == 1 and p > 0) else str(a)
    body = sc + ("x" + SUP[p] if p >= 2 else "x" if p == 1 else "")
    if isu:
        return body if j == 0 else "+ " + body
    if j == 0:
        return ("-" if neg else "") + body
    return ("- " if neg else "+ ") + body


def vsvg(rows, res, powers):
    n = len(powers)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 380" width="600" height="380">',
           '<rect x="0" y="0" width="600" height="380" fill="white"/>']

    def put(x, y, s, anchor="end", size=24):
        out.append('<text x="%d" y="%d" font-size="%d" text-anchor="%s" font-family="monospace" fill="black">%s</text>'
                   % (x, y, size, anchor, s))

    def edge(j):
        return 570 - 120 * (n - 1 - j)

    y = 70
    for lab, op, P in rows:
        put(15, y, lab, "start")
        if op:
            put(95, y, op, "middle", 28)
        for j, p in enumerate(powers):
            if p in P:
                put(edge(j), y, cell(P[p], p, j))
        y += 70
    yl = y - 48
    out.append('<line x1="70" y1="%d" x2="585" y2="%d" stroke="black" stroke-width="2"/>' % (yl, yl))
    yr = yl + 50
    put(95, yr, "=", "middle", 28)
    if res is None:
        put(edge(n - 1), yr, "?")
    else:
        for j, p in enumerate(powers):
            if p in res:
                put(edge(j), yr, cell(res[p], p, j))
    out.append('</svg>')
    return "\n".join(out)


def vrows_given(rows, res, powers, op):
    def conv(P):
        return {str(p): (v if isinstance(v, str) else str(v)) for p, v in P.items()}
    return {"operation": op, "column_powers": powers,
            "rows": [{"label": l, "op": o, "cells": conv(P)} for l, o, P in rows],
            "result_row": None if res is None else conv(res)}


# ---------------- kinds ----------------

def g_b01(rng, kind):
    tgt = {'a': 3, 'b': 2, 'c': 1, 'd': 0}[kind[-1]]
    polys = {}
    for d in (3, 2, 1, 0):
        pw = [0] if d == 0 else [d] + [p for p in range(d) if rng.random() < 0.7]
        polys[d] = rpoly(rng, pw, -7, 7)
    fd = rng.choice([3, 2, 1])
    polys[fd][fd] = F(rng.choice([-5, -3, -1, 1, 3, 5]), 2)
    dis = rng.choice([0, 1, 2]) if kind[-1] == 'a' else tgt
    items = []
    for d in (3, 2, 1, 0):
        lst = [(c, p) for p, c in polys[d].items()]
        rng.shuffle(lst)
        if d == dis:
            k = rng.randint(d + 1, 4)
            t = R(rng, -5, 5)
            lst.insert(rng.randint(0, len(lst)), (t, k))
            lst.insert(rng.randint(0, len(lst)), (-t, k))
        items.append((M(tstr(lst, True)), d == tgt, (lst, d)))
    ch, ans, order = mk_choices(rng, items)
    names = {3: "三次多項式", 2: "二次多項式", 1: "一次多項式", 0: "不為 0 的常數多項式"}
    stem = "下列哪一個化簡後是 x 的%s?(先合併同類項再判斷)" % names[tgt]
    cands = [{"label": ch[i]["label"], "terms": [[str(c), p] for c, p in order[i][2][0]],
              "true_degree": order[i][2][1]} for i in range(4)]
    steps = ["先把每個選項的同類項合併。"]
    for i in range(4):
        steps.append("選項 %s 化簡後次數為 %d。" % (ch[i]["label"], order[i][2][1]))
    steps.append("所以答案是 %s。" % ans)
    return dict(stem=stem, mode="single_choice", ans=ans,
                givens={"target_degree": tgt, "candidates": cands}, steps=steps, choices=ch)


def g_b02(rng, kind):
    if kind[-1] == 'a':
        P = rpoly(rng, [3, 2, 1, 0], -8, 8, frac=True)
    else:
        while True:
            P = rpoly(rng, [3, 2, 0], -9, 9)
            if len(set(abs(c) for c in P.values())) == 3:
                break
    fields = [{"key": "asc", "label": "由低次到高次排列", "mode": "ordered_ascending"},
              {"key": "desc", "label": "由高次到低次排列", "mode": "ordered_descending"},
              {"key": "degree", "label": "次數", "mode": "number"},
              {"key": "x_coef", "label": "一次項係數", "mode": "number"},
              {"key": "const", "label": "常數項", "mode": "number"}]
    ans = {"asc": pstr(P, False, 'asc'), "desc": pstr(P, False, 'desc'), "degree": "3",
           "x_coef": str(P.get(1, F(0))), "const": str(P.get(0, F(0)))}
    stem = "多項式 " + M(shuf(rng, P)) + ",請整理並填空。"
    steps = ["依次數由高到低排列:" + ans["desc"],
             "依次數由低到高排列:" + ans["asc"],
             "最高次項是 x^3,所以次數為 3。",
             "一次項係數為 %s(沒有 x 項時係數為 0)。" % ans["x_coef"],
             "常數項為 %s。" % ans["const"]]
    return dict(stem=stem, mode="multi_field", ans=ans, givens={"polynomial": jp(P)},
                steps=steps, fields=fields)


def g_b03(rng, kind):
    t = kind[-1]
    while True:
        if t == 'a':
            A = rpoly(rng, [2, 1, 0]); B = rpoly(rng, [2, 1, 0])
            terms = [(A, 1), (B, 1)]
        elif t == 'b':
            A = rpoly(rng, [2, 1, 0]); B = rpoly(rng, [1, 0])
            if not (B[1] * B[0] < 0 and any(c < 0 for c in A.values())):
                continue
            terms = [(A, 1), (B, 1)]
        elif t == 'c':
            A = rpoly(rng, [3] + rng.choice([[2], [1], [0], [2, 0], [1, 0]]))
            B = rpoly(rng, rng.choice([[2, 0], [2, 1], [2]]))
            C = rpoly(rng, [1, 0])
            terms = [(A, 1), (B, -1), (C, 1)]
        else:
            A = rpoly(rng, [2, 1, 0]); B = rpoly(rng, [2, 1, 0])
            if sum(1 for c in list(A.values()) + list(B.values()) if c < 0) < 3:
                continue
            terms = [(A, 1), (B, -1)]
        S = {}
        for P, k in terms:
            S = padd(S, P, k)
        top = 3 if t == 'c' else 2
        if deg(S) == top and len(S) >= 2:
            break
    sh = [("(%s)" % shuf(rng, P)) for P, k in terms]
    expr = sh[0]
    for i in range(1, len(terms)):
        expr += (" + " if terms[i][1] == 1 else " - ") + sh[i]
    stem = "化簡 " + M(expr) + ",結果由高次到低次寫出。"
    steps = ["去括號時,前面是減號就把括號內每一項變號。", "把同類項的係數相加減:"] + \
            comb(terms, list(range(top, -1, -1))) + ["結果:" + pstr(S)]
    return dict(stem=stem, mode="expression", ans=pstr(S),
                givens={"operands": [{"sign": k, "poly": jp(P)} for P, k in terms]}, steps=steps)


def g_b04(rng, kind):
    if kind[-1] == 'a':
        A = rpoly(rng, [3] + rng.choice([[2, 0], [1, 0]]))
        B = rpoly(rng, rng.choice([[2, 1, 0], [2, 0]]))
        k, op, sym = -1, "−", "-"
    else:
        A = rpoly(rng, [2, 1, 0])
        B = rpoly(rng, rng.choice([[3, 1, 0], [3, 2, 0]]))
        k, op, sym = 1, "+", "+"
    S = padd(A, B, k)
    pw = [3, 2, 1, 0]
    rows = [("A", "", A), ("B", op, B)]
    svg = vsvg(rows, None, pw)
    word = "減" if k == -1 else "加"
    stem = ("如圖,A = %s,B = %s,同次項上下對齊作直式%s法。求 A %s B 化簡後的多項式。"
            % (M(pstr(A, True)), M(pstr(B, True)), word, sym))
    steps = ["把 A、B 的同次項上下對齊,缺項的位置空白(係數 0)。"] + comb([(A, 1), (B, k)], pw) + ["結果:" + pstr(S)]
    g = vrows_given(rows, None, pw, "A%sB" % sym)
    g.update({"A": jp(A), "B": jp(B)})
    return dict(stem=stem, mode="expression", ans=pstr(S), givens=g, steps=steps, diagram=[svg])


def g_b05(rng, kind):
    while True:
        A = rpoly(rng, [2, 1, 0], -8, 8)
        B = rpoly(rng, [2, 1, 0], -8, 8)
        Rr = padd(A, B, -1)
        if len(Rr) == 3:
            break
    pw = [2, 1, 0]
    Ad = dict(A); Ad[2] = "a"
    Bd = dict(B); Bd[1] = "b"
    Rd = dict(Rr); Rd[0] = "c"
    rows = [("A", "", Ad), ("B", "−", Bd)]
    svg = vsvg(rows, Rd, pw)
    ans = A[2] + B[1] + Rr[0]
    stem = "下面是多項式 A 減 B 的直式計算,a、b、c 都是整數係數(可為負數),求 a + b + c。"
    steps = ["x^2 項:a - (%s) = %s,所以 a = %s。" % (B[2], Rr[2], A[2]),
             "x 項:(%s) - b = %s,所以 b = %s。" % (A[1], Rr[1], B[1]),
             "常數項:(%s) - (%s) = c,所以 c = %s。" % (A[0], B[0], Rr[0]),
             "a + b + c = %s。" % ans]
    g = vrows_given(rows, Rd, pw, "A-B=R")
    g.update({"unknowns": ["a", "b", "c"], "asked": "a+b+c"})
    return dict(stem=stem, mode="number", ans=str(ans), givens=g, steps=steps, diagram=[svg])


def g_b06(rng, kind):
    while True:
        A = rpoly(rng, [2, 1, 0]); B = rpoly(rng, [2, 1, 0]); C = rpoly(rng, [2, 1, 0])
        S = padd(padd(A, B, -1), C, 1)
        if len(S) >= 2:
            break
    stem = "化簡 " + M("(%s) - [(%s) - (%s)]" % (pstr(A, True), pstr(B, True), pstr(C, True))) + "。"
    steps = ["先去中括號:A - [B - C] = A - B + C。"] + comb([(A, 1), (B, -1), (C, 1)], [2, 1, 0]) + \
            ["結果:" + pstr(S)]
    return dict(stem=stem, mode="expression", ans=pstr(S),
                givens={"A": jp(A), "B": jp(B), "C": jp(C), "form": "A-[B-C]"}, steps=steps)


def g_b07(rng, kind):
    while True:
        P = rpoly(rng, [2, 1, 0]); Q = rpoly(rng, [2, 1, 0])
        B = padd(P, Q)
        if deg(B) == 2 and len(B) >= 2:
            break
    stem = "已知多項式 B 減去 " + M("(%s)" % pstr(P, True)) + " 的結果是 " + M("(%s)" % pstr(Q, True)) + ",求 B。"
    steps = ["B - P = Q,所以 B = P + Q。"] + comb([(P, 1), (Q, 1)], [2, 1, 0]) + ["B = " + pstr(B)]
    return dict(stem=stem, mode="expression", ans=pstr(B),
                givens={"P": jp(P), "Q": jp(Q), "equation": "B-P=Q"}, steps=steps)


def g_m01(rng, kind):
    while True:
        A = rpoly(rng, [2, 1, 0]); B = rpoly(rng, [2, 1, 0]); C = rpoly(rng, [2, 1, 0])
        D = padd(A, B, -1); S = padd(B, C)
        V = padd(padd(A, B), C, -1)
        if D and S and C and V and deg(D) is not None:
            break
    stem = ("已知 A = %s,A - B = %s,B + C = %s。求 (1) C;(2) A + B - C。"
            % (M(pstr(A, True)), M(pstr(D, True)), M(pstr(S, True))))
    steps = ["B = A - (A - B):" + pstr(B),
             "C = (B + C) - B:" + pstr(C),
             "A + B - C = " + pstr(V)]
    fields = [{"key": "C", "label": "C", "mode": "expression"},
              {"key": "value", "label": "A + B - C", "mode": "expression"}]
    return dict(stem=stem, mode="multi_field", ans={"C": pstr(C), "value": pstr(V)},
                givens={"A": jp(A), "A_minus_B": jp(D), "B_plus_C": jp(S)}, steps=steps, fields=fields)


def g_m02(rng, kind):
    def wr(t):
        while True:
            v = R(rng, -9, 9)
            if v != t:
                return v
    while True:
        Q = rpoly(rng, [2, 1, 0], -6, 6)
        T = rpoly(rng, [2, 1, 0], -6, 6)
        X = padd(T, Q)
        if X.get(2):
            break
    R1 = {2: T[2], 1: wr(T[1]), 0: wr(T[0])}
    R2 = {2: wr(T[2]), 1: T[1], 0: wr(T[0])}
    R3 = {2: wr(T[2]), 1: wr(T[1]), 0: T[0]}
    a, b, c = X.get(2, F(0)), X.get(1, F(0)), X.get(0, F(0))
    stem = ("二次多項式 X = ax^2 + bx + c,要計算 X - (%s)。甲算得 %s,乙算得 %s,丙算得 %s。"
            "已知三人都只有一項係數正確:甲只有二次項係數正確,乙只有一次項係數正確,丙只有常數項係數正確。求 a、b、c。"
            % (M(pstr(Q, True)), M(pstr(R1, True)), M(pstr(R2, True)), M(pstr(R3, True))))
    steps = ["正確的 X - Q 的二次項係數是 %s、一次項係數是 %s、常數項是 %s。" % (T[2], T[1], T[0]),
             "a = %s + (%s) = %s" % (T[2], Q[2], a),
             "b = %s + (%s) = %s" % (T[1], Q[1], b),
             "c = %s + (%s) = %s" % (T[0], Q[0], c)]
    fields = [{"key": k, "label": k, "mode": "number"} for k in "abc"]
    return dict(stem=stem, mode="multi_field", ans={"a": str(a), "b": str(b), "c": str(c)},
                givens={"Q": jp(Q), "results": {"甲": jp(R1), "乙": jp(R2), "丙": jp(R3)},
                        "only_correct": {"甲": 2, "乙": 1, "丙": 0}}, steps=steps, fields=fields)


def g_c01(rng, kind):
    pw = rng.choice([[2, 1, 0], [3, 1, 0], [3, 2, 1], [2, 1]])
    P = rpoly(rng, pw, -9, 9)
    t = P[1]
    truth = rng.random() < 0.5
    claim = t if truth else -t
    stem = "判斷:多項式 " + M(shuf(rng, P)) + " 的一次項係數是 " + M(str(claim)) + "。"
    steps = ["一次項是 %s,係數連同符號是 %s。" % (term(P[1], 1, False, True), t),
             "題目說的是 %s,所以敘述%s。" % (claim, "正確" if truth else "錯誤")]
    return dict(stem=stem, mode="yes_no", ans="A" if truth else "B",
                givens={"polynomial": jp(P), "asked_power": 1, "claimed_coefficient": str(claim)},
                steps=steps, choices=YN)


def g_c02(rng, kind):
    while True:
        cancel = rng.random() < 0.5
        P = rpoly(rng, [2, 1, 0], -8, 8)
        Q = rpoly(rng, [2, 1, 0], -8, 8)
        if cancel:
            Q[2] = -P[2]
        elif Q[2] == -P[2]:
            continue
        S = padd(P, Q)
        if S:
            break
    d = deg(S)
    if rng.random() < 0.5:
        claim = d
    else:
        claim = rng.choice([x for x in (0, 1, 2) if x != d])
    truth = claim == d
    stem = ("判斷:%s 與 %s 都是二次多項式,它們的和的次數是 %d。"
            % (M(pstr(P, True)), M(pstr(Q, True)), claim))
    steps = ["相加:" + pstr(S),
             ("二次項互相抵消," if cancel else "二次項沒有抵消,") + "和的次數是 %d。" % d,
             "題目說 %d,所以敘述%s。" % (claim, "正確" if truth else "錯誤")]
    return dict(stem=stem, mode="yes_no", ans="A" if truth else "B",
                givens={"P": jp(P), "Q": jp(Q), "sum": jp(S), "claimed_degree": claim},
                steps=steps, choices=YN)


def g_u03(rng, kind):
    dA = rng.randint(1, 4)
    dB = rng.choice([x for x in range(1, 5) if x != dA])
    A = rpoly(rng, [dA] + [p for p in range(dA) if rng.random() < 0.6])
    B = rpoly(rng, [dB] + [p for p in range(dB) if rng.random() < 0.6])
    k = F(rng.choice([-3, -2, 2, 3, 4]))
    mx, mn = max(dA, dB), min(dA, dB)
    pool = []
    for v in (dA + dB, mn, mx + 1, abs(dA - dB), mx - 1, mx + 2):
        if v != mx and v >= 0 and v not in pool:
            pool.append(v)
    vals = sorted([mx] + pool[:3])
    ch = [{"label": "ABCD"[i], "text": "%d 次" % v} for i, v in enumerate(vals)]
    ans = "ABCD"[vals.index(mx)]
    stem = ("A = %s,B = %s,k = %s(k 不為 0)。請問 A + kB 的次數是多少?"
            % (M(pstr(A, True)), M(pstr(B, True)), k))
    steps = ["A 的次數是 %d,B 的次數是 %d,兩者不同。" % (dA, dB),
             "kB 的次數仍是 %d(k 不為 0)。" % dB,
             "次數較高的那一項沒有東西可以抵消,所以 A + kB 的次數是 %d。" % mx]
    return dict(stem=stem, mode="single_choice", ans=ans,
                givens={"A": jp(A), "B": jp(B), "k": str(k), "degA": dA, "degB": dB},
                steps=steps, choices=ch)


def g_k04(rng, kind):
    while True:
        a = R(rng, -6, 6); b = R(rng, -6, 6)
        p1 = R(rng, -6, 6); q1 = R(rng, -6, 6); q2 = R(rng, -6, 6)
        L = a + q2; C = a + b
        if L != 0:
            break
    Ps = "ax^2" + term(p1, 1, True) + " + b"
    Qs = term(q2, 2, True, True) + term(q1, 1, True) + " + a"
    stem = ("已知 P = %s,Q = %s,且 P + Q 的二次項係數是 %s,常數項是 %s。求 a、b。"
            % (M(Ps), M(Qs), L, C))
    steps = ["P + Q 的二次項係數是 a + (%s) = %s,所以 a = %s。" % (q2, L, a),
             "P + Q 的常數項是 b + a = %s,所以 b = %s - (%s) = %s。" % (C, C, a, b)]
    fields = [{"key": "a", "label": "a", "mode": "number"}, {"key": "b", "label": "b", "mode": "number"}]
    return dict(stem=stem, mode="multi_field", ans={"a": str(a), "b": str(b)},
                givens={"P": {"x^2": "a", "x^1": str(p1), "x^0": "b"},
                        "Q": {"x^2": str(q2), "x^1": str(q1), "x^0": "a"},
                        "sum_leading": str(L), "sum_constant": str(C)},
                steps=steps, fields=fields)


G = {}
for _s in "abcd":
    G["12_b01" + _s] = g_b01
    G["12_b03" + _s] = g_b03
for _s in "ab":
    G["12_b02" + _s] = g_b02
    G["12_b04" + _s] = g_b04
G.update({"12_b05": g_b05, "12_b06": g_b06, "12_b07": g_b07, "12_m01": g_m01, "12_m02": g_m02,
          "ch1_c01": g_c01, "ch1_c02": g_c02, "ch1_u03": g_u03, "ch1_k04": g_k04})
KINDS = list(G.keys())


def generate(kind, seed):
    if kind not in G:
        raise ValueError("unknown kind: %s" % kind)
    rng = random.Random(kind + str(seed))
    r = G[kind](rng, kind)
    return {"kind": kind, "seed": seed, "stem": r["stem"], "answer_mode": r["mode"],
            "answer": r["ans"], "givens": r["givens"], "reference_steps": r["steps"],
            "fields": r.get("fields"), "choices": r.get("choices"), "diagram": r.get("diagram")}