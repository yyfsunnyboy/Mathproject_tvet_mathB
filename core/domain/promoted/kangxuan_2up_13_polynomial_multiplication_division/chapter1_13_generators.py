import random
import math
import re
from fractions import Fraction


class _Retry(Exception):
    pass


def _need(c):
    if not c:
        raise _Retry()


# ---------------- polynomial helpers (dict power -> Fraction) ----------------
def mk(d):
    return {k: Fraction(v) for k, v in d.items() if v != 0}


def lin(a, b):
    return mk({1: a, 0: b})


def padd(a, b):
    r = dict(a)
    for k, v in b.items():
        r[k] = r.get(k, 0) + v
    return mk(r)


def pneg(a):
    return {k: -v for k, v in a.items()}


def psub(a, b):
    return padd(a, pneg(b))


def pmul(a, b):
    r = {}
    for i, x in a.items():
        for j, y in b.items():
            r[i + j] = r.get(i + j, 0) + x * y
    return mk(r)


def pscale(a, c):
    return mk({k: v * c for k, v in a.items()})


def deg(a):
    return max(a) if a else -1


def pdivmod(a, b):
    q = {}
    r = dict(a)
    db = deg(b)
    lb = b[db]
    while r and deg(r) >= db:
        dr = deg(r)
        c = r[dr] / lb
        k = dr - db
        q[k] = q.get(k, 0) + c
        r = psub(r, pmul(b, {k: c}))
    return mk(q), r


# ---------------- formatting ----------------
_SUP = {2: "\u00b2", 3: "\u00b3"}


def _var(k, mode):
    if k == 0:
        return ""
    if k == 1:
        return "x"
    if mode == "svg" and k in _SUP:
        return "x" + _SUP[k]
    return "x^%d" % k


def _fnum(a, mode):
    a = Fraction(a)
    if a.denominator == 1:
        return str(a.numerator)
    if mode == "latex":
        return "\\frac{%d}{%d}" % (a.numerator, a.denominator)
    return "(%d/%d)" % (a.numerator, a.denominator)


def _tp(v, k, mode):
    if isinstance(v, str):
        return False, v + _var(k, mode)
    v = Fraction(v)
    neg = v < 0
    a = abs(v)
    if k == 0:
        body = _fnum(a, mode)
    elif a == 1:
        body = _var(k, mode)
    else:
        body = _fnum(a, mode) + _var(k, mode)
    return neg, body


def _join(parts, mode):
    if not parts:
        return "0"
    minus = "\u2212" if mode == "svg" else "-"
    out = ""
    for i, (neg, body) in enumerate(parts):
        if i == 0:
            out += (minus if neg else "") + body
        else:
            out += ((" %s " % minus) if neg else " + ") + body
    return out


def raw(pairs, mode="latex"):
    return _join([_tp(v, k, mode) for v, k in pairs], mode)


def pstr(p, mode="plain"):
    if not p:
        return "0"
    return raw([(p[k], k) for k in sorted(p, reverse=True)], mode)


def L(p):
    return pstr(p, "latex")


def par(p):
    return "(" + L(p) + ")"


def M(s):
    return "\\(" + s + "\\)"


def nstr(v):
    return str(Fraction(v))


def pg(p):
    return {"expr": pstr(p), "terms": [[k, p[k]] for k in sorted(p, reverse=True)]}


def js(o):
    if isinstance(o, Fraction):
        return o.numerator if o.denominator == 1 else str(o)
    if isinstance(o, dict):
        return {str(k): js(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [js(v) for v in o]
    return o


def nz(rng, lo, hi):
    v = 0
    while v == 0:
        v = rng.randint(lo, hi)
    return v


def rpoly(rng, d, cmax):
    c = {d: nz(rng, -cmax, cmax)}
    for k in range(d):
        c[k] = rng.randint(-cmax, cmax)
    return mk(c)


def ld_steps(P, D):
    steps = []
    r = dict(P)
    q = {}
    db = deg(D)
    lb = D[db]
    while r and deg(r) >= db:
        dr = deg(r)
        k = dr - db
        t = mk({k: r[dr] / lb})
        prod = pmul(D, t)
        q = padd(q, t)
        nr = psub(r, prod)
        steps.append("首項相除:" + M(pstr(mk({dr: r[dr]}), "latex") + "\\div(" + pstr(mk({db: lb}), "latex") + ")=" + L(t))
                     + ";" + M(L(t) + "\\times" + par(D) + "=" + L(prod)) + ";相減得 " + M(L(nr)))
        r = nr
    steps.append("餘式次數已小於除式次數,所以商式為 " + M(L(q)) + ",餘式為 " + M(L(r)) + "。")
    return steps, q, r


_YN = [{"label": "A", "text": "正確"}, {"label": "B", "text": "錯誤"}]


def _yn(truth):
    return "A" if truth else "B"


# ---------------- svg helpers ----------------
def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _t(x, y, s, anchor="middle", size=22):
    return ('<text x="%d" y="%d" font-size="%d" text-anchor="%s" font-family="sans-serif" fill="#111111">%s</text>'
            % (x, y, size, anchor, _esc(s)))


def _svg(w, h, items):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">' % (w, h, w, h)
            + "".join(items) + "</svg>")


def _line(x1, y1, x2, y2, w=2):
    return '<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#111111" stroke-width="%d"/>' % (x1, y1, x2, y2, w)


# ---------------- generators: chapter 13 expansion ----------------
def g_b01a(rng):
    a = nz(rng, -5, 5)
    n = rng.choice([1, 2])
    b = nz(rng, -5, 5)
    c = nz(rng, -9, 9)
    mono = mk({n: a})
    bi = lin(b, c)
    prod = pmul(mono, bi)
    _need(len(prod) == 2)
    expr = pstr(mono, "latex") + par(bi)
    steps = ["用分配律,單項式分別乘以括號內的每一項。",
             M(expr + "=" + raw([(a * b, n + 1), (a * c, n)])),
             "兩項不是同類項,依 x 的降冪排列:" + M(L(prod))]
    return dict(stem="展開 " + M(expr) + ",並依 x 的降冪排列寫出答案。", answer=pstr(prod),
                givens={"expression": expr, "monomial": pg(mono), "binomial": pg(bi), "order": "descending"}, steps=steps)


def g_b01b(rng):
    a = nz(rng, -4, 4)
    c = nz(rng, -4, 4)
    b = nz(rng, -8, 8)
    d = nz(rng, -8, 8)
    _need((a, b) != (c, d))
    A = lin(a, b)
    B = lin(c, d)
    prod = pmul(A, B)
    _need(len(prod) == 3)
    steps = ["用分配律把每一項都乘開:",
             M(par(A) + par(B) + "=" + raw([(a * c, 2), (a * d, 1), (b * c, 1), (b * d, 0)])),
             "合併同類項,依降冪排列:" + M(L(prod))]
    return dict(stem="展開 " + M(par(A) + par(B)) + ",合併同類項後依 x 的降冪排列。", answer=pstr(prod),
                givens={"factors": [pg(A), pg(B)], "order": "descending"}, steps=steps)


def g_b01c(rng):
    a = nz(rng, -4, 4)
    b = nz(rng, -8, 8)
    A = lin(a, b)
    prod = pmul(A, A)
    steps = ["用公式 " + M("(A+B)^2=A^2+2AB+B^2") + ",取 " + M("A=" + L(mk({1: a}))) + "," + M("B=" + str(b)) + "。",
             M(par(A) + "^2=" + raw([(a * a, 2), (2 * a * b, 1), (b * b, 0)])),
             "答案:" + M(L(prod))]
    return dict(stem="展開 " + M(par(A) + "^2") + ",並依 x 的降冪排列。", answer=pstr(prod),
                givens={"binomial": pg(A), "power": 2, "order": "descending"}, steps=steps)


def g_b01d(rng):
    a = rng.randint(2, 6)
    b = rng.randint(1, 9)
    F1 = lin(a, b)
    F2 = lin(a, -b)
    prod = pmul(F1, F2)
    if rng.random() < 0.5:
        F1, F2 = F2, F1
    steps = ["兩個括號是共軛式,用平方差公式 " + M("(A+B)(A-B)=A^2-B^2") + "。",
             "取 " + M("A=" + L(mk({1: a}))) + "," + M("B=" + str(b)) + ",得 " + M(raw([(a * a, 2), (-b * b, 0)])),
             "答案:" + M(L(prod))]
    return dict(stem="展開 " + M(par(F1) + par(F2)) + ",並依 x 的降冪排列。", answer=pstr(prod),
                givens={"factors": [pg(F1), pg(F2)], "order": "descending"}, steps=steps)


# ---------------- division by monomial ----------------
def g_b02a(rng):
    m = rng.randint(2, 5)
    n = rng.randint(1, m - 1)
    a = nz(rng, -12, 12)
    b = rng.choice([-6, -5, -4, -3, -2, 2, 3, 4, 5, 6])
    _need(a % b != 0)
    A = mk({m: a})
    B = mk({n: b})
    Q = mk({m - n: Fraction(a, b)})
    steps = ["係數相除:" + M(str(a) + "\\div(" + str(b) + ")=" + _fnum(abs(Fraction(a, b)), "latex")).replace("=", "=" + ("-" if Fraction(a, b) < 0 else ""), 1) if False else
             "係數相除:" + M(str(a) + "\\div(" + str(b) + ")=" + ("-" if Fraction(a, b) < 0 else "") + _fnum(abs(Fraction(a, b)), "latex")),
             "x 的次方相除,指數相減:" + M("x^%d\\div x^%d=" % (m, n) + _var(m - n, "latex")),
             "答案:" + M(L(Q))]
    return dict(stem="計算 " + M("(" + L(A) + ")\\div(" + L(B) + ")") + "(x≠0),結果以最簡係數表示。", answer=pstr(Q),
                givens={"dividend": pg(A), "divisor": pg(B), "x_nonzero": True}, steps=steps)


def g_b02b(rng):
    a = nz(rng, -12, 12)
    b = nz(rng, -12, 12)
    c = rng.choice([-6, -5, -4, -3, -2, 2, 3, 4, 5, 6])
    _need(a % c != 0 or b % c != 0)
    A = mk({2: a, 1: b})
    B = mk({1: c})
    Q = mk({1: Fraction(a, c), 0: Fraction(b, c)})
    steps = ["多項式除以單項式,每一項都除以 " + M(L(B)) + "。",
             M(raw([(a, 2)]) + "\\div(" + L(B) + ")=" + L(mk({1: Fraction(a, c)})) + ";" + raw([(b, 1)]) + "\\div(" + L(B) + ")=" + _fnum(abs(Fraction(b, c)), "latex").join(["-" if Fraction(b, c) < 0 else "", ""])),
             "答案:" + M(L(Q))]
    return dict(stem="計算 " + M("(" + L(A) + ")\\div(" + L(B) + ")") + "(x≠0),並寫成展開式。", answer=pstr(Q),
                givens={"dividend": pg(A), "divisor": pg(B), "x_nonzero": True}, steps=steps)


# ---------------- polynomial division ----------------
_F_QR_C = [{"key": "quotient", "label": "商式", "mode": "expression"},
           {"key": "remainder", "label": "餘式", "mode": "number"}]
_F_QR_L = [{"key": "quotient", "label": "商式", "mode": "number"},
           {"key": "remainder", "label": "餘式", "mode": "expression"}]


def g_b03a(rng):
    p = rng.choice([1, 1, 1, 2, -1])
    q = nz(rng, -6, 6)
    if rng.random() < 0.5:
        u = Fraction(nz(rng, -4, 4))
        v = Fraction(nz(rng, -6, 6))
    else:
        u = Fraction(nz(rng, -7, 7), 2)
        v = Fraction(nz(rng, -9, 9), 2)
    r = nz(rng, -9, 9)
    D = lin(p, q)
    Q = lin(u, v)
    P = padd(pmul(D, Q), mk({0: r}))
    _need(deg(P) == 2 and len(P) == 3)
    qq, rr = pdivmod(P, D)
    _need(qq == Q and rr == mk({0: r}))
    steps, q2, r2 = ld_steps(P, D)
    return dict(stem="求 " + M(par(P) + "\\div" + par(D)) + " 的商式與餘式。(餘式的次數必須小於除式的次數,所以餘式是常數。)",
                answer={"quotient": pstr(Q), "remainder": nstr(r)},
                givens={"dividend": pg(P), "divisor": pg(D), "remainder_degree_less_than": 1}, steps=steps,
                fields=_F_QR_C)


def g_b03b(rng):
    a = nz(rng, -3, 3)
    b = nz(rng, -5, 5)
    c = nz(rng, -6, 6)
    k = nz(rng, -4, 4)
    r = nz(rng, -5, 5)
    s = nz(rng, -6, 6)
    D = mk({2: a, 1: b, 0: c})
    R = lin(r, s)
    P = padd(pscale(D, k), R)
    _need(len(P) == 3)
    qq, rr = pdivmod(P, D)
    _need(qq == mk({0: k}) and rr == R)
    steps, q2, r2 = ld_steps(P, D)
    return dict(stem="求 " + M(par(P) + "\\div" + par(D)) + " 的商式與餘式。(餘式的次數必須小於除式的次數 2,商式是常數,餘式是一次式。)",
                answer={"quotient": nstr(k), "remainder": pstr(R)},
                givens={"dividend": pg(P), "divisor": pg(D), "remainder_degree_less_than": 2}, steps=steps,
                fields=_F_QR_L)


def g_b04(rng):
    u = nz(rng, -6, 6)
    v = nz(rng, -6, 6)
    p = nz(rng, -3, 3)
    q = nz(rng, -6, 6)
    A = lin(u, v)
    Lf = lin(p, q)
    P = pmul(A, Lf)
    _need(len(P) == 3)
    qq, rr = pdivmod(P, Lf)
    _need(qq == A and not rr)
    steps = ["未知多項式 " + M("A") + " 乘以 " + M(par(Lf)) + " 得 " + M(L(P)) + ",所以 " + M("A=(" + L(P) + ")\\div" + par(Lf)) + "。"]
    s2, q2, r2 = ld_steps(P, Lf)
    steps += s2
    steps.append("答案:" + M("A=" + L(A)))
    return dict(stem="某多項式 " + M("A") + " 乘以 " + M(par(Lf)) + " 後得到 " + M(L(P)) + ",求 " + M("A") + "。",
                answer=pstr(A), givens={"product": pg(P), "known_factor": pg(Lf), "unknown": "A"}, steps=steps)


def g_b05(rng):
    u = nz(rng, -4, 4)
    v = nz(rng, -5, 5)
    p = nz(rng, -3, 3)
    q = nz(rng, -6, 6)
    r = nz(rng, -9, 9)
    Q = lin(u, v)
    B = lin(p, q)
    P = padd(pmul(Q, B), mk({0: r}))
    _need(len(P) == 3)
    qq, rr = pdivmod(P, B)
    _need(qq == Q and rr == mk({0: r}))
    T = psub(P, mk({0: r}))
    steps = ["除法關係式:被除式 = 除式 × 商式 + 餘式,即 " + M(L(P) + "=B\\times" + par(Q) + "+" + par(mk({0: r}))) + "。",
             "移項得 " + M("B\\times" + par(Q) + "=" + L(P) + "-" + par(mk({0: r})) + "=" + L(T)) + "。",
             "所以 " + M("B=(" + L(T) + ")\\div" + par(Q)) + "。"]
    s2, q2, r2 = ld_steps(T, Q)
    steps += s2
    steps.append("答案:" + M("B=" + L(B)))
    return dict(stem="多項式 " + M(L(P)) + " 除以一次式 " + M("B") + ",得商式 " + M(L(Q)) + "、餘式 " + M(str(r))
                + "。求 " + M("B") + "。", answer=pstr(B),
                givens={"dividend": pg(P), "quotient": pg(Q), "remainder": r, "divisor_degree": 1, "unknown": "B"}, steps=steps)


# ---------------- mixed operations ----------------
def g_b06a(rng):
    a = nz(rng, -3, 3)
    b = nz(rng, -6, 6)
    c = nz(rng, -4, 4)
    d = nz(rng, -4, 4)
    e = nz(rng, -6, 6)
    f = nz(rng, -9, 9)
    A = lin(a, b)
    Bn = lin(d, e)
    sq = pmul(A, A)
    pr = pscale(pmul(mk({1: 1}), Bn), c)
    res = padd(padd(sq, pr), mk({0: f}))
    _need(len(res) == 3)
    parts = [(False, "(" + L(A) + ")^2"),
             (c < 0, ("" if abs(c) == 1 else str(abs(c))) + "x(" + L(Bn) + ")"),
             (f < 0, str(abs(f)))]
    expr = _join(parts, "latex")
    steps = [M(par(A) + "^2=" + L(sq)),
             M(("" if abs(c) == 1 else str(abs(c))) + "x" + par(Bn) + "=" + L(pmul(mk({1: abs(c)}), Bn))) + ",再帶入正負號:" + M(L(pr)),
             "全部相加並合併同類項:" + M(L(sq) + ("-" if f < 0 else "+") + str(abs(f)) + "+(" + L(pr) + ")") + " " + "得 " + M(L(res))]
    return dict(stem="化簡 " + M(expr) + ",並展開成最簡多項式。", answer=pstr(res),
                givens={"expression": expr, "terms": [pg(sq), pg(pr), {"constant": f}]}, steps=steps)


def g_b06b(rng):
    a = rng.randint(1, 4)
    b = nz(rng, -6, 6)
    c = nz(rng, -8, 8)
    d = nz(rng, -4, 4)
    e = nz(rng, -6, 6)
    Qd = mk({2: -a, 1: b, 0: c})
    Bn = lin(d, e)
    sq = pmul(Bn, Bn)
    res = psub(Qd, sq)
    _need(len(res) == 3)
    expr = _join([(False, "(" + L(Qd) + ")"), (True, "(" + L(Bn) + ")^2")], "latex")
    steps = [M(par(Bn) + "^2=" + L(sq)),
             "減去一個多項式,要把括號內每一項變號:" + M(raw([(-a, 2), (b, 1), (c, 0), (-sq.get(2, 0), 2), (-sq.get(1, 0), 1), (-sq.get(0, 0), 0)])),
             "合併同類項:" + M(L(res))]
    return dict(stem="化簡 " + M(expr) + "。", answer=pstr(res),
                givens={"expression": expr, "first": pg(Qd), "squared_binomial": pg(Bn)}, steps=steps)


def g_b06c(rng):
    a, c, e, g = (nz(rng, -3, 3) for _ in range(4))
    b, d, f, h = (nz(rng, -6, 6) for _ in range(4))
    A1, B1, A2, B2 = lin(a, b), lin(c, d), lin(e, f), lin(g, h)
    _need((a, b) != (c, d) and (e, f) != (g, h) and (a, b) != (e, f) and (c, d) != (g, h))
    p1 = pmul(A1, B1)
    p2 = pmul(A2, B2)
    res = padd(p1, p2)
    _need(len(res) == 3 and len(p1) == 3 and len(p2) == 3)
    steps = [M(par(A1) + par(B1) + "=" + L(p1)),
             M(par(A2) + par(B2) + "=" + L(p2)),
             "兩式相加並合併同類項:" + M(L(res))]
    return dict(stem="化簡 " + M(par(A1) + par(B1) + "+" + par(A2) + par(B2)) + "。", answer=pstr(res),
                givens={"products": [[pg(A1), pg(B1)], [pg(A2), pg(B2)]]}, steps=steps)


def g_b06d(rng):
    k = rng.randint(2, 5)
    a = nz(rng, -3, 3)
    b = nz(rng, -6, 6)
    Lb = lin(a, b)
    sq = pmul(Lb, Lb)
    qq, rr = pdivmod(sq, Lb)
    _need(qq == Lb and not rr)
    res = padd(pscale(Lb, -k), pneg(qq))
    expr = "-" + str(k) + par(Lb) + "-\\left[" + par(sq) + "\\div" + par(Lb) + "\\right]"
    steps = [M(par(sq) + "=" + par(Lb) + "^2") + ",所以 " + M(par(sq) + "\\div" + par(Lb) + "=" + L(qq)) + "。",
             M("-" + str(k) + par(Lb) + "=" + L(pscale(Lb, -k))),
             M(L(pscale(Lb, -k)) + "-" + par(qq) + "=" + L(res))]
    return dict(stem="化簡 " + M(expr) + "(其中 " + M(L(Lb) + "\\ne 0") + ")。", answer=pstr(res),
                givens={"multiple": -k, "binomial": pg(Lb), "binomial_square_expanded": pg(sq), "nonzero_divisor": True},
                steps=steps)


# ---------------- m01 reverse long division ----------------
def g_m01(rng):
    a=nz(rng,-5,5);b=nz(rng,-6,6);q1=nz(rng,-4,4);q0=nz(rng,-5,5);r=nz(rng,-7,7)
    D=lin(a,b);Q=lin(q1,q0);R=mk({0:r});P=padd(pmul(D,Q),R)
    qq,rr=pdivmod(P,D);_need(qq==Q and rr==R)
    c=a*q1;f=b*q1;g=a*q0;d=f+g;e=b*q0+r;_need(d!=0 and e!=0)
    vals=dict(a=a,b=b,c=c,d=d,e=e,f=f,g=g);total=sum(vals.values())
    dividend={2:'c',1:'d',0:'e'};quot={1:q1,0:q0};rowA={2:c,1:'f'};diff={1:g,0:'e'};rowB={1:'g',0:b*q0};rem={0:r}
    items=[];colx={2:280,1:405,0:530}
    def row(y,cells):
        first=True
        for k in (2,1,0):
            if k in cells:
                neg,body=_tp(cells[k],k,'svg');prefix=('−' if neg else '') if first else ('− ' if neg else '+ ');first=False;items.append(_t(colx[k],y,prefix+body,'end',24))
    items.append(_t(158,110,raw([('a',1),('b',0)],'svg'),'end',24));items.append(_line(172,78,545,78));items.append(_line(172,78,172,124))
    row(60,quot);row(110,dividend);row(160,rowA);items.append(_t(190,160,'−','middle',24));items.append(_line(180,172,545,172));row(210,diff);row(260,rowB);items.append(_t(190,260,'−','middle',24));items.append(_line(180,272,545,272));row(310,rem)
    diagram=_svg(570,340,items)
    stem='下圖是多項式直式除法。a、b、c、d、e、f、g 都代表係數，求 a+b+c+d+e+f+g。'
    steps=[f'商式一次項係數 {q1}，第一列二次項係數 {c}，所以 a={c}÷({q1})={a}。',f'商式常數項 {q0}，第二列常數項 {b*q0}，所以 b={b*q0}÷({q0})={b}。',f'c={c}，f={b}×({q1})={f}，g={a}×({q0})={g}。',f'由減法得 d=f+g={d}，e={b*q0}+({r})={e}。',f'七個係數總和為 {total}。']
    return dict(stem=stem,answer=nstr(total),steps=steps,diagram=[diagram],givens={'divisor_terms':[[1,'a'],[0,'b']],'dividend_terms':[[2,'c'],[1,'d'],[0,'e']],'quotient':pg(Q),'remainder':pg(R),'rows':[{'label':'quotient','cells':quot},{'label':'dividend','cells':dividend},{'label':'product1','cells':rowA},{'label':'difference','cells':diff},{'label':'product2','cells':rowB},{'label':'remainder','cells':rem}],'unknowns':['a','b','c','d','e','f','g'],'solution':vals,'sum':total})


# ---------------- m02 composite geometry ----------------
def g_m02(rng):
    a = rng.choice([1, 1, 2])
    b = rng.choice([1, 1, 2])
    c = rng.choice([1, 2])
    p = rng.randint(1, 5)
    m = rng.randint(1, 6)
    n = rng.randint(1, 6)
    t = rng.randint(1, 3)
    _need((b, m) != (c, n))
    S = lin(a, p)
    W = lin(b, m)
    H = lin(c, n)
    area = padd(padd(pmul(S, S), pscale(pmul(W, H), 2)), mk({0: -2 * t * t}))
    _need(len(area) == 3)
    xmin = max(Fraction(t - m, b), Fraction(t - n, c), Fraction(2 * t - p, a), Fraction(0))
    items = [
        '<rect x="200" y="170" width="180" height="180" fill="#dbeafe" stroke="#1e3a8a" stroke-width="3"/>',
        '<rect x="140" y="40" width="100" height="170" fill="#fde68a" fill-opacity="0.6" stroke="#92400e" stroke-width="3"/>',
        '<rect x="340" y="310" width="170" height="100" fill="#fde68a" fill-opacity="0.6" stroke="#92400e" stroke-width="3"/>',
        '<rect x="200" y="170" width="40" height="40" fill="#9ca3af" stroke="#374151" stroke-width="2"/>',
        '<rect x="340" y="310" width="40" height="40" fill="#9ca3af" stroke="#374151" stroke-width="2"/>',
        _t(220, 197, str(t), "middle", 20), _t(360, 337, str(t), "middle", 20),
        _t(310, 160, pstr(S), "middle", 22), _t(190, 30, pstr(H), "middle", 22),
        _t(130, 130, pstr(W), "end", 22), _t(425, 440, pstr(W), "middle", 22),
        _t(520, 367, pstr(H), "start", 22),
        _t(300, 262, "正方形", "middle", 20), _t(445, 385, "長方形", "middle", 20), _t(190, 100, "長方形", "middle", 20),
        _t(20, 495, "灰色小正方形的邊長為 " + str(t), "start", 20)]
    svg = _svg(640, 520, items)
    stem = ("如圖,一個邊長為 " + M(L(S)) + " 的正方形與兩個全等的長方形(兩邊長分別為 " + M(L(W)) + "、" + M(L(H))
            + ")組成一個圖形。每個長方形都與正方形重疊一個邊長為 " + M(str(t)) + " 的小正方形,兩個長方形彼此不重疊,且 "
            + M("x>" + _fnum(xmin, "latex")) + "。求整個圖形的面積(重疊部分只算一次),並化為 x 的最簡多項式。")
    steps = ["兩個長方形互不重疊,所以總面積 = 正方形面積 + 兩個長方形面積 - 兩塊重疊面積。",
             M("(" + L(S) + ")^2=" + L(pmul(S, S))),
             M("2" + par(W) + par(H) + "=" + L(pscale(pmul(W, H), 2))),
             M("2\\times " + str(t) + "^2=" + str(2 * t * t)),
             "面積 = " + M(L(area))]
    return dict(stem=stem, answer=pstr(area), steps=steps, diagram=[svg],
                givens={"square_side": pg(S), "rectangle_sides": [pg(W), pg(H)], "overlap_side": t, "overlap_count": 2,
                        "rectangles_disjoint": True, "x_lower_bound": xmin, "formula": "S^2+2*W*H-2*t^2"})


# ---------------- chapter 1 true/false ----------------
def _example(rng):
    dd, dq, dr = rng.choice([(1, 1, 0), (1, 2, 0), (2, 0, 1), (2, 1, 1), (1, 0, 0), (2, 1, 0), (2, 0, 0)])
    D = rpoly(rng, dd, 3)
    Qp = rpoly(rng, dq, 3)
    R = rpoly(rng, dr, 5)
    P = padd(pmul(D, Qp), R)
    return P, D, Qp, R


def g_c03(rng):
    P, D, Q, R = _example(rng)
    dq, dr = deg(Q), deg(R)
    ident = M(L(P) + "=" + par(D) + par(Q) + "+" + par(R))
    base = ("已知 " + M(L(P)) + " 除以 " + M(L(D)) + ",商式為 " + M(L(Q)) + ",餘式為 " + M(L(R)) + "(餘式不為 0),即 " + ident
            + "。(非零常數的次數為 0。)")
    steps = ["商式 " + M(L(Q)) + " 的次數是 %d,餘式 " % dq + M(L(R)) + " 的次數是 %d。" % dr]
    if rng.random() < 0.35:
        claim = "在多項式除法中,只要餘式不為 0,餘式的次數就一定小於商式的次數。"
        truth = False
        steps += ["本例的次數比較只是其中一個例子,不能推到所有情形。",
                  "反例:" + M("x^2+x=(x^2+1)(1)+(x-1)") + ",商式 1 的次數是 0,餘式 " + M("x-1") + " 的次數是 1,餘式次數反而較大。",
                  "所以這個一般性敘述錯誤。"]
        cl = {"type": "general", "relation": "less"}
    else:
        rel = rng.choice(["小於", "等於", "大於"])
        truth = {"小於": dr < dq, "等於": dr == dq, "大於": dr > dq}[rel]
        claim = "在這個除法中,餘式的次數" + rel + "商式的次數。"
        steps.append("比較次數:%d 與 %d,所以敘述" % (dr, dq) + ("正確" if truth else "錯誤") + "。")
        cl = {"type": "specific", "relation": rel}
    return dict(stem=base + "判斷下列敘述是否正確:" + claim, answer=_yn(truth), choices=_YN, steps=steps,
                givens={"dividend": pg(P), "divisor": pg(D), "quotient": pg(Q), "remainder": pg(R),
                        "deg_quotient": dq, "deg_remainder": dr, "claim": cl, "claim_text": claim, "truth": truth})


def g_c04(rng):
    v = rng.randint(1, 4)
    steps = []
    giv = {}
    if v == 1:
        claim = "多項式 A 除以多項式 B(B≠0),若餘式不為 0,則餘式的次數一定小於 B 的次數。"
        truth = True
        steps = ["除法結束的條件就是餘式為 0,或餘式的次數小於除式的次數。", "若餘式次數不小於 B 的次數,還可以繼續除,所以敘述正確。"]
    elif v == 2:
        claim = "多項式 A 除以多項式 B(B≠0),若餘式不為 0,則餘式的次數可以等於 B 的次數。"
        truth = False
        steps = ["餘式的次數必須小於除式的次數。", "若相等,還能再除一次,所以敘述錯誤。"]
    elif v == 3:
        claim = "多項式 A 除以多項式 B(B≠0),若餘式不為 0,則餘式的次數一定大於 B 的次數。"
        truth = False
        steps = ["正確的規則是餘式次數小於除式次數,不是大於。", "所以敘述錯誤。"]
    else:
        p = nz(rng, -3, 3)
        q = nz(rng, -6, 6)
        u = nz(rng, -4, 4)
        w = nz(rng, -6, 6)
        good = rng.random() < 0.5
        D = lin(p, q)
        Q = lin(u, w)
        R = mk({0: nz(rng, -9, 9)}) if good else lin(nz(rng, -4, 4), nz(rng, -8, 8))
        P = padd(pmul(D, Q), R)
        claim = ("已知 " + M(L(P) + "=" + par(D) + par(Q) + "+" + par(R)) + "。因為這是恆等式,所以 " + M(L(Q)) + " 是 " + M(L(P) + "\\div" + par(D))
                 + " 的商式," + M(L(R)) + " 是餘式。")
        truth = deg(R) < deg(D)
        giv = {"dividend": pg(P), "divisor": pg(D), "quotient": pg(Q), "remainder": pg(R), "deg_remainder": deg(R), "deg_divisor": deg(D)}
        if truth:
            steps = ["除式次數是 1,餘式 " + M(L(R)) + " 是常數,次數 0 小於 1,符合除法的條件。", "所以敘述正確。"]
        else:
            s2, q2, r2 = ld_steps(P, D)
            steps = ["餘式 " + M(L(R)) + " 的次數是 1,不小於除式次數 1,所以還沒除完。"] + s2 + ["實際的商式與餘式是 " + M(L(q2)) + "、" + M(L(r2)) + ",所以敘述錯誤。"]
    giv.update({"claim_text": claim, "truth": truth, "variant": v})
    return dict(stem="判斷下列敘述是否正確:" + claim, answer=_yn(truth), choices=_YN, steps=steps, givens=giv)


def g_c05(rng):
    v = rng.randint(1, 4)
    giv = {}
    if v == 1:
        claim = "多項式 A 能被多項式 B(B≠0)整除,若且唯若 A 除以 B 的餘式為 0。"
        truth = True
        steps = ["整除表示 A = B × 商式,沒有剩下的部分,所以餘式為 0。", "反過來,餘式為 0 時 A = B × 商式,所以 A 被 B 整除。敘述正確。"]
    elif v == 2:
        claim = "若 A 除以 B(B≠0)的餘式是常數,則 A 一定能被 B 整除。"
        truth = False
        steps = ["只有餘式是 0 才會整除。", "例如 " + M("x+3=(x+1)(1)+2") + ",餘式 2 是常數但不整除。敘述錯誤。"]
    elif v == 3:
        claim = "若 A 除以 B(B≠0)的商式是常數,則 A 一定不能被 B 整除。"
        truth = False
        steps = ["例如 " + M("2x+2=(x+1)(2)+0") + ",商式是常數 2,餘式為 0,可以整除。", "所以敘述錯誤。"]
    else:
        p = nz(rng, -3, 3)
        q = nz(rng, -6, 6)
        u = nz(rng, -4, 4)
        w = nz(rng, -6, 6)
        zero = rng.random() < 0.5
        D = lin(p, q)
        Q = lin(u, w)
        R = mk({0: 0 if zero else nz(rng, -9, 9)})
        P = padd(pmul(D, Q), R)
        pos = rng.random() < 0.5
        claim = ("已知 " + M(L(P) + "=" + par(D) + par(Q) + "+" + par(R)) + ",其中 " + M(par(R)) + " 是餘式。"
                 + ("多項式 " + M(L(P)) + " 可以被 " + M(L(D)) + " 整除。" if pos else "多項式 " + M(L(P)) + " 不能被 " + M(L(D)) + " 整除。"))
        truth = zero if pos else (not zero)
        steps = ["餘式是 " + M(L(R)) + "," + ("等於 0,所以 P 可被 D 整除。" if zero else "不等於 0,所以 P 不能被 D 整除。"),
                 "敘述" + ("正確" if truth else "錯誤") + "。"]
        giv = {"dividend": pg(P), "divisor": pg(D), "quotient": pg(Q), "remainder": pg(R), "remainder_is_zero": zero, "statement_says_divisible": pos}
    giv.update({"claim_text": claim, "truth": truth, "variant": v})
    return dict(stem="判斷下列敘述是否正確:" + claim, answer=_yn(truth), choices=_YN, steps=steps, givens=giv)


# ---------------- k kinds ----------------
def g_k05(rng):
    p = nz(rng, -4, 4)
    q = nz(rng, -5, 5)
    if rng.random() < 0.35:
        Lc = nz(rng, -13, 13)
        n = Fraction(Lc, p)
    else:
        n = Fraction(nz(rng, -6, 6))
        Lc = n * p
    if rng.random() < 0.35:
        C = nz(rng, -13, 13)
        m = Fraction(C, q)
    else:
        m = Fraction(nz(rng, -6, 6))
        C = m * q
    _need(Fraction(Lc).denominator == 1 and Fraction(C).denominator == 1)
    xc = p * q + m * n
    _need(xc != 0)
    prod = mk({2: p * n, 1: xc, 0: m * q})
    _need(prod[2] == Lc and prod[0] == C)
    fac = "(" + L(mk({1: p})) + "+m)(nx" + ("-" if q < 0 else "+") + str(abs(q)) + ")"
    steps = [M(fac) + " 展開後 " + M("x^2") + " 項係數是 " + M("p\\cdot n") + ",常數項是 " + M("m\\cdot q") + "。",
             M("%d n=%d" % (p, Lc)) + ",所以 n = " + nstr(n) + ";" + M("%d m=%d" % (q, C)) + ",所以 m = " + nstr(m) + "。",
             "x 項係數 = " + M("%d\\cdot %d+m n" % (p, q)) + " = " + nstr(p * q) + " + (" + nstr(m * n) + ") = " + nstr(xc) + "。"]
    return dict(stem="已知 " + M(fac) + "(m、n 為常數)展開後," + M("x^2") + " 項的係數為 " + M(str(Lc)) + ",常數項為 " + M(str(C))
                + "。求 x 項的係數。", answer=nstr(xc),
                givens={"p": p, "q": q, "leading_coefficient": Lc, "constant_term": C, "unknowns": ["m", "n"], "m": m, "n": n},
                steps=steps)


def _k06(rng, sparse):
    p = rng.choice([2, 3, 4, -2, -3])
    q = nz(rng, -5, 5)
    a = nz(rng, -9, 9)
    if not sparse:
        b = nz(rng, -9, 9)
        c = nz(rng, -9, 9)
    elif rng.random() < 0.5:
        b, c = 0, nz(rng, -9, 9)
    else:
        b, c = nz(rng, -9, 9), 0
    P = mk({2: a, 1: b, 0: c})
    D = lin(p, q)
    Q, R = pdivmod(P, D)
    _need(deg(R) == 0 and deg(Q) == 1)
    if not sparse:
        _need(any(v.denominator != 1 for v in Q.values()))
    steps, q2, r2 = ld_steps(P, D)
    note = "(缺項照樣處理,係數視為 0。)" if sparse else ""
    return dict(stem="求 " + M(par(P) + "\\div" + par(D)) + " 的商式與餘式。(餘式的次數須小於除式的次數,所以餘式是常數。)" + note,
                answer={"quotient": pstr(Q), "remainder": nstr(R[0])},
                givens={"dividend": pg(P), "divisor": pg(D), "remainder_degree_less_than": 1}, steps=steps, fields=_F_QR_C)


def g_k06a(rng):
    return _k06(rng, False)


def g_k06b(rng):
    return _k06(rng, True)


def g_k07a(rng):
    a = nz(rng, -4, 4)
    b = nz(rng, -6, 6)
    A = lin(a, b)
    Cj = lin(a, -b)
    sq = pmul(A, A)
    pr = pmul(A, Cj)
    res = psub(sq, pr)
    _need(len(res) == 2)
    steps = [M(par(A) + "^2=" + L(sq)),
             "用平方差:" + M(par(A) + par(Cj) + "=" + L(pr)),
             "相減(去括號時變號):" + M(L(sq) + "-(" + L(pr) + ")=" + L(res))]
    return dict(stem="化簡 " + M(par(A) + "^2-" + par(A) + par(Cj)) + "。", answer=pstr(res),
                givens={"binomial": pg(A), "conjugate": pg(Cj)}, steps=steps)


def g_k07b(rng):
    case = rng.choice([1, 2])
    a = nz(rng, -5, 5)
    b = nz(rng, -6, 6)
    if case == 1:
        c = nz(rng, -6, 6)
        A = lin(a, b)
        B = lin(-a, c)
        _need(b + c != 0 and b * b != c * c)
    else:
        c = nz(rng, -5, 5)
        A = lin(a, b)
        B = lin(c, -b)
        _need(a * a != c * c)
    res = psub(pmul(A, A), pmul(B, B))
    _need(len(res) == 2)
    s1 = psub(A, B)
    s2 = padd(A, B)
    _need(pmul(s1, s2) == res)
    steps = ["用平方差公式 " + M("A^2-B^2=(A-B)(A+B)") + "。",
             M("A-B=" + L(s1)) + ",," .replace(",,", ",") + M("A+B=" + L(s2)),
             M(par(s1) + par(s2) + "=" + L(res)),
             "答案:" + M(L(res))]
    return dict(stem="利用平方差公式化簡 " + M(par(A) + "^2-" + par(B) + "^2") + ",並寫成展開式。", answer=pstr(res),
                givens={"first_binomial": pg(A), "second_binomial": pg(B), "case": "opposite_x_coefficient" if case == 1 else "opposite_constant"},
                steps=steps)


_GEN = {
    "13_b01a": (g_b01a, "ordered_descending"), "13_b01b": (g_b01b, "ordered_descending"),
    "13_b01c": (g_b01c, "ordered_descending"), "13_b01d": (g_b01d, "ordered_descending"),
    "13_b02a": (g_b02a, "expression"), "13_b02b": (g_b02b, "expression"),
    "13_b03a": (g_b03a, "multi_field"), "13_b03b": (g_b03b, "multi_field"),
    "13_b04": (g_b04, "expression"), "13_b05": (g_b05, "expression"),
    "13_b06a": (g_b06a, "expression"), "13_b06b": (g_b06b, "expression"),
    "13_b06c": (g_b06c, "expression"), "13_b06d": (g_b06d, "expression"),
    "13_m01": (g_m01, "number"), "13_m02": (g_m02, "expression"),
    "ch1_c03": (g_c03, "single_choice"), "ch1_c04": (g_c04, "single_choice"), "ch1_c05": (g_c05, "single_choice"),
    "ch1_k05": (g_k05, "number"),
    "ch1_k06a": (g_k06a, "multi_field"), "ch1_k06b": (g_k06b, "multi_field"),
    "ch1_k07a": (g_k07a, "expression"), "ch1_k07b": (g_k07b, "expression"),
}


def generate(kind, seed):
    if kind not in _GEN:
        raise ValueError("unknown kind: %s" % kind)
    rng = random.Random(kind + str(seed))
    fn, mode = _GEN[kind]
    res = None
    for _ in range(5000):
        try:
            res = fn(rng)
            break
        except _Retry:
            continue
    if res is None:
        raise RuntimeError("could not generate " + kind)
    return {
        "kind": kind,
        "seed": seed,
        "stem": res["stem"],
        "answer_mode": mode,
        "answer": res["answer"],
        "givens": js(res["givens"]),
        "reference_steps": res["steps"],
        "fields": res.get("fields"),
        "choices": res.get("choices"),
        "diagram": res.get("diagram"),
    }