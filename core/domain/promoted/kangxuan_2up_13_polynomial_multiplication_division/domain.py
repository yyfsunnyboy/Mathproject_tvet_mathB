# -*- coding: utf-8 -*-
"""MathB Gencode V3 candidate: junior high 數學2上 1-3 多項式的乘除運算.

Candidate only (not deployed).  All arithmetic uses fractions.Fraction.
Polynomials are dicts {(ex, ey): Fraction} in the variables x and y.
"""
from __future__ import annotations

import base64
import hashlib
import json
import random
from fractions import Fraction as F

SCOPE = tuple(["junior_high", "數學2上", "1 乘法公式與多項式", "1-3 多項式的乘除運算"])
DOMAIN_KEY = "junior_high.kangxuan_2up_13_polynomial_multiplication_division"
_SEED_NAMESPACE = "junior_kangxuan_2up_13_polynomial_multiplication_division"

_SM = "jh_數學2上_PolynomialMultiplication"
_SD = "jh_數學2上_PolynomialDivision"
_SC = "jh_數學2上_ComprehensiveApplications_v2"
SKILLS = tuple([_SM, _SD, _SC])

_IP, _EX = "in_class_practice", "textbook_example"
_CC, _SA = "concept_check", "section_assessment"

# order: (skill, anchor_mid, source_kind, stage, assessment_position, modes)
# modes: E expression, N number, Y yes_no
_ROWS = [
    (_SM, "in_class_practice_001", _IP, "advanced", None, "EEE"),
    (_SM, "example_001", _EX, "basic", None, "EE"),
    (_SM, "in_class_practice_002", _IP, "advanced", None, "EE"),
    (_SM, "example_002", _EX, "basic", None, "E"),
    (_SM, "in_class_practice_003", _IP, "advanced", None, "EE"),
    (_SM, "example_003", _EX, "basic", None, "E"),
    (_SM, "in_class_practice_004", _IP, "advanced", None, "E"),
    (_SM, "example_004", _EX, "basic", None, "EEE"),
    (_SM, "in_class_practice_005", _IP, "advanced", None, "EEE"),
    (_SD, "in_class_practice_006", _IP, "advanced", None, "EEE"),
    (_SD, "example_005", _EX, "basic", None, "EE"),
    (_SD, "in_class_practice_007", _IP, "advanced", None, "EEEE"),
    (_SD, "example_006", _EX, "basic", None, "EEEE"),
    (_SD, "in_class_practice_008", _IP, "advanced", None, "EEEE"),
    (_SD, "example_007", _EX, "basic", None, "EEEE"),
    (_SD, "in_class_practice_009", _IP, "advanced", None, "EEEE"),
    (_SD, "example_008", _EX, "basic", None, "E"),
    (_SD, "in_class_practice_010", _IP, "advanced", None, "E"),
    (_SD, "example_009", _EX, "basic", None, "E"),
    (_SD, "in_class_practice_011", _IP, "advanced", None, "E"),
    (_SC, "example_010", _EX, "basic", None, "EE"),
    (_SC, "in_class_practice_012", _IP, "advanced", None, "EE"),
    (_SC, "example_011", _EX, "basic", None, "EE"),
    (_SC, "in_class_practice_013", _IP, "advanced", None, "E"),
    (_SM, "in_class_practice_014", _CC, "basic", None, "Y"),
    (_SM, "in_class_practice_015", _CC, "basic", None, "Y"),
    (_SD, "in_class_practice_016", _CC, "basic", None, "Y"),
    (_SD, "in_class_practice_017", _CC, "basic", None, "Y"),
    (_SM, "exercise_001", _SA, "assessment", 1, "EE"),
    (_SD, "exercise_002", _SA, "assessment", 2, "EEEE"),
    (_SD, "exercise_003", _SA, "assessment", 3, "N"),
    (_SD, "exercise_004", _SA, "assessment", 4, "E"),
    (_SC, "exercise_005", _SA, "assessment", 5, "E"),
    (_SC, "exercise_006", _SA, "assessment", 6, "E"),
    (_SD, "exercise_007", "challenge", "assessment", 7, "YYEE"),
]
_SPEC = {i + 1: row for i, row in enumerate(_ROWS)}
_OP_NAMES = ["junior_kx_2up_13_src%02d" % i for i in range(1, 36)]
_OP_ORDER = {op: i + 1 for i, op in enumerate(_OP_NAMES)}

DIV = r" \div "
_MODE_NAME = {"E": "expression", "N": "number", "Y": "yes_no"}


# --------------------------------------------------------------- metadata API
def _order_of(x):
    if isinstance(x, bool):
        raise ValueError("invalid order/operation: %r" % (x,))
    if isinstance(x, int) and 1 <= x <= 35:
        return x
    if isinstance(x, str) and x in _OP_ORDER:
        return _OP_ORDER[x]
    raise ValueError("unknown order/operation: %r" % (x,))


def anchor(order):
    o = _order_of(order)
    return "junior_high_math_jh_2_up_1-3_%s_%03d" % (_SPEC[o][1], o)


def skill_for(operation):
    return _SPEC[_order_of(operation)][0]


def stage(operation):
    return _SPEC[_order_of(operation)][3]


def _assessment_position(operation):
    return _SPEC[_order_of(operation)][4]


# ------------------------------------------------------------ polynomial core
def _clean(p):
    return {k: v for k, v in p.items() if v != 0}


def padd(a, b):
    r = dict(a)
    for k, v in b.items():
        r[k] = r.get(k, F(0)) + v
    return _clean(r)


def pneg(a):
    return {k: -v for k, v in a.items()}


def psub(a, b):
    return padd(a, pneg(b))


def pmul(a, b):
    r = {}
    for (i, j), u in a.items():
        for (k, l), v in b.items():
            key = (i + k, j + l)
            r[key] = r.get(key, F(0)) + u * v
    return _clean(r)


def pscale(a, c):
    return _clean({k: v * F(c) for k, v in a.items()})


def ppow(a, n):
    r = {(0, 0): F(1)}
    for _ in range(n):
        r = pmul(r, a)
    return r


def const(c):
    return _clean({(0, 0): F(c)})


def mono(c, a=0, b=0):
    return _clean({(a, b): F(c)})


def _key(e, v):
    return (e, 0) if v == 0 else (0, e)


def lin(coefs, v=0):
    """Univariate polynomial from low->high coefficients, in x (v=0) or y (v=1)."""
    return _clean({_key(i, v): F(c) for i, c in enumerate(coefs)})


def tolist(p):
    if not p:
        return []
    assert all(k[1] == 0 for k in p)
    d = max(k[0] for k in p)
    return [p.get((i, 0), F(0)) for i in range(d + 1)]


def degx(p):
    return max((k[0] for k in p), default=-1)


def evalp(p, xv):
    return sum((c * F(xv) ** k[0] for k, c in p.items()), F(0))


def _trim(l):
    l = list(l)
    while l and l[-1] == 0:
        l.pop()
    return l


def ldivmod(P, D):
    """Exact long division of coefficient lists (low->high). Returns (Q, R)."""
    P, D = _trim(P), _trim(D)
    if not D:
        raise ZeroDivisionError("zero divisor")
    R = [F(c) for c in P]
    Q = [F(0)] * max(len(P) - len(D) + 1, 0)
    while R and len(R) >= len(D):
        k = len(R) - len(D)
        c = R[-1] / D[-1]
        Q[k] = c
        for i, d in enumerate(D):
            R[i + k] -= c * d
        R = _trim(R)
    return _trim(Q), R


def pdiv(P, D):
    q, r = ldivmod(tolist(P), tolist(D))
    Q, R = lin(q), lin(r)
    assert padd(pmul(Q, D), R) == P
    assert (not R) or degx(R) < degx(D)
    return Q, R


def pj(p):
    return [[str(v), k[0], k[1]] for k, v in sorted(p.items())]


# ------------------------------------------------------------------ rendering
def _c(a, style):
    if a.denominator == 1:
        return str(a.numerator)
    if style == "tex":
        return "\\frac{%d}{%d}" % (a.numerator, a.denominator)
    return "%d/%d" % (a.numerator, a.denominator)


def render(p, style="tex", asc=False):
    """style: tex (LaTeX), plain (answer string, explicit *), disp (labels)."""
    if not p:
        return "0"
    keys = sorted(p, key=lambda k: (k[0] + k[1], k[0]), reverse=not asc)
    sep = "*" if style == "plain" else ""
    out = []
    for n, k in enumerate(keys):
        c = p[k]
        a = abs(c)
        parts = []
        for name, e in zip("xy", k):
            if e == 1:
                parts.append(name)
            elif e > 1:
                parts.append(("%s^{%d}" if style == "tex" else "%s^%d") % (name, e))
        mon = sep.join(parts)
        if not mon:
            body = _c(a, style)
        elif a == 1:
            body = mon
        elif a.denominator != 1 and style != "tex":
            body = "(%s)%s%s" % (_c(a, style), sep, mon)
        else:
            body = _c(a, style) + sep + mon
        if n == 0:
            out.append(("-" if c < 0 else "") + body)
        elif style == "tex":
            out.append((" - " if c < 0 else " + ") + body)
        else:
            out.append(("-" if c < 0 else "+") + body)
    return "".join(out)


def plain(p):
    return render(p, "plain")


def base(p, asc=False):
    return "(" + render(p, asc=asc) + ")"


def M(s):
    return "$" + s + "$"


def numbered(intro, texts):
    if len(texts) == 1:
        return intro + " " + texts[0]
    return intro + "\n" + "\n".join("(%d) %s" % (i, t) for i, t in enumerate(texts, 1))


# --------------------------------------------------------------- random utils
def nz(r, lo, hi):
    v = 0
    while v == 0:
        v = r.randint(lo, hi)
    return v


def rcoefs(r, deg, lo=-6, hi=6, lead=None, allnz=True):
    c = [nz(r, lo, hi) if (allnz or i == deg) else r.randint(lo, hi) for i in range(deg + 1)]
    if lead is not None:
        c[deg] = lead
    return c


def bi(r, v=0, a=(1, 4), b=(1, 8)):
    return lin([r.choice((-1, 1)) * r.randint(*b), r.choice((-1, 1)) * r.randint(*a)], v)


def sbin(r, v=0, maxp=2):
    p = r.randint(1, maxp)
    q = r.randint(0, p - 1)
    return _clean({_key(p, v): F(nz(r, -6, 6)), _key(q, v): F(nz(r, -6, 6))})


def frac(r):
    while True:
        f = F(nz(r, -7, 7), r.choice((2, 3, 4, 5, 6)))
        if f.denominator > 1:
            return f


def lin_pos(r, x0, slope=(1, 3), val=(1, 6)):
    """Linear poly s*x+b whose value at x0 is a positive integer (increasing)."""
    s = r.randint(*slope)
    v = r.randint(*val)
    return lin([v - s * x0, s])


# ---------------------------------------------------------- check constructors
def sop(terms, role="answer"):
    tot = {}
    for s, fs in terms:
        t = const(s)
        for f in fs:
            t = pmul(t, f)
        tot = padd(tot, t)
    chk = {"type": "sop", "role": role,
           "terms": [{"sign": str(F(s)), "factors": [pj(f) for f in fs]} for s, fs in terms],
           "expected": pj(tot)}
    return tot, chk


def dchk(P, D, Q, R, role="qr"):
    return {"type": "division", "role": role, "dividend": pj(P), "divisor": pj(D),
            "quotient": pj(Q), "remainder": pj(R)}


def claim_truth(P, D, Q, R):
    return padd(pmul(D, Q), R) == P and ((not R) or degx(R) < degx(D))


def dclaim(P, D, Q, R):
    return {"type": "division_claim", "role": "truth", "dividend": pj(P), "divisor": pj(D),
            "quotient": pj(Q), "remainder": pj(R), "truth": claim_truth(P, D, Q, R)}


def yn(flag):
    return "是" if flag else "否"


def ex(terms):
    """terms: [(int coef, [(poly, exp), ...])] -> (tex, sop terms)."""
    tex = ""
    st = []
    for n, (c, fs) in enumerate(terms):
        body = "".join(base(f) + ("^{%d}" % e if e != 1 else "") for f, e in fs)
        a = abs(c)
        s = (str(a) if (a != 1 or not fs) else "") + body
        if n == 0:
            tex += ("-" if c < 0 else "") + s
        else:
            tex += (" - " if c < 0 else " + ") + s
        st.append((c, [f for f, e in fs for _ in range(e)]))
    return tex, st


def sop_out(intro, items, method="利用分配律或乘法公式展開，再合併同類項。"):
    texts, parts, refs, checks = [], [], [method], []
    for i, (tex, terms) in enumerate(items, 1):
        res, chk = sop(terms)
        checks.append(chk)
        parts.append(("(%d)" % i if len(items) > 1 else "答案", plain(res)))
        refs.append("(%d) %s = %s" % (i, M(tex), M(render(res))))
        texts.append(M(tex))
    return dict(q=numbered(intro, texts), parts=parts, refs=refs, checks=checks)


def div_out(intro, divs):
    texts, parts, refs, checks = [], [], ["列直式長除法，直到餘式為 0 或次數低於除式；驗算：除式×商式＋餘式＝被除式。"], []
    n = len(divs)
    for i, (P, D, asc) in enumerate(divs, 1):
        Q, R = pdiv(P, D)
        texts.append(M(base(P) + DIV + base(D, asc)))
        pre = "(%d) " % i if n > 1 else ""
        parts.append((pre + "商式", plain(Q)))
        parts.append((pre + "餘式", plain(R)))
        refs.append("%s商式 %s，餘式 %s。" % (pre, M(render(Q)), M(render(R))))
        checks.append(dchk(P, D, Q, R))
    return dict(q=numbered(intro, texts), parts=parts, refs=refs, checks=checks)


def rebuild_out(D, Q, R, head):
    P, chk = sop([(1, [D, Q]), (1, [R])], role="dividend")
    q = "%s某多項式除以 %s 的商式為 %s，餘式為 %s，求這個多項式。" % (
        head, M(render(D)), M(render(Q)), M(render(R)))
    refs = ["被除式＝除式×商式＋餘式。",
            "%s = %s" % (M(base(D) + base(Q) + " + " + base(R)), M(render(P)))]
    return dict(q=q, parts=[("被除式", plain(P))], refs=refs,
                checks=[chk, dchk(P, D, Q, R, role="none")])


def divisor_out(D, Q, R):
    P = padd(pmul(D, Q), R)
    D2, rem = pdiv(psub(P, R), Q)
    assert not rem and D2 == D
    q = "已知多項式 %s 除以某多項式，商式為 %s，餘式為 %s，求這個除式。" % (
        M(render(P)), M(render(Q)), M(render(R)))
    refs = ["除式＝(被除式－餘式)÷商式。",
            "%s%s%s = %s" % (M(base(P) + " - " + base(R)), DIV and "÷", M(base(Q)), M(render(D)))]
    return dict(q=q, parts=[("除式", plain(D))], refs=refs,
                checks=[dchk(P, D, Q, R, role="divisor")])


# ------------------------------------------------------------------ SVG tools
def svg_uri(svg):
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")


def _svg(w, h, title, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
            'role="img"><title>%s</title><rect x="0" y="0" width="%d" height="%d" fill="#ffffff"/>%s</svg>'
            % (w, h, w, h, title, w, h, body))


def _t(x, y, s, anchor="middle", rot=False):
    tr = ' transform="rotate(-90 %d %d)"' % (x, y) if rot else ""
    return ('<text x="%d" y="%d" font-size="14" font-family="sans-serif" text-anchor="%s"%s>%s</text>'
            % (x, y, anchor, tr, s))


def _rect(x, y, w, h, fill, stroke="#333333"):
    assert w > 0 and h > 0
    return ('<rect x="%d" y="%d" width="%d" height="%d" fill="%s" stroke="%s" stroke-width="2"/>'
            % (x, y, w, h, fill, stroke))


# ----------------------------------------------------------- generators 1..10
def g01(r):
    def m1():
        while True:
            a, b = r.randint(1, 3), 0
            if a + b > 0:
                return mono(nz(r, -6, 6), a, b)
    A_, B_ = m1(), m1()
    C_ = mono(nz(r, -5, 5), r.randint(1, 3), 0)
    D_ = mono(frac(r), r.randint(1, 3), 0)
    E_ = mono(frac(r), r.randint(1, 3), 0)
    items = [(base(A_) + base(B_), [(1, [A_, B_])]),
             (base(C_) + "^{2}", [(1, [C_, C_])]),
             (base(D_) + base(E_), [(1, [D_, E_])])]
    return sop_out("計算下列各式：", items, "係數相乘，同底數的冪指數相加。")


def g02(r):
    m1, b1 = mono(nz(r, -4, 4), r.randint(1, 2)), sbin(r)
    m2, b2 = mono(nz(r, -4, 4), r.randint(1, 2)), sbin(r)
    items = [(base(m1) + base(b1), [(1, [m1, b1])]),
             (base(b2) + base(m2), [(1, [b2, m2])])]
    return sop_out("展開並化簡下列各式：", items)


def g03(r):
    m1 = mono(-r.randint(1, 4), r.randint(1, 2))
    b1 = sbin(r)
    m2 = mono(-r.randint(1, 4), 0, r.randint(1, 2))
    b2 = sbin(r, v=1)
    items = [(base(m1) + base(b1), [(1, [m1, b1])]),
             (base(b2) + base(m2), [(1, [b2, m2])])]
    return sop_out("計算下列各式：", items)


def g04(r):
    Q_ = lin(rcoefs(r, 2))
    L_ = lin(rcoefs(r, 1))
    return sop_out("展開並化簡：", [(base(Q_) + base(L_), [(1, [Q_, L_])])])


def g05(r):
    if r.random() < 0.5:
        a1, a2, t = r.randint(1, 3), r.randint(1, 3), nz(r, -4, 4)
        u, v = lin([t * a1, a1]), lin([-t * a2, a2])
    else:
        u, v = bi(r), bi(r)
    if r.random() < 0.5:
        t, w = nz(r, -3, 3), r.choice((-1, 1))
        s = w * t
        u2, v2 = lin([s, 1]), lin([s * s, -s, 1])
    else:
        u2, v2 = bi(r), lin(rcoefs(r, 2))
    items = [(base(u) + base(v), [(1, [u, v])]), (base(u2) + base(v2), [(1, [u2, v2])])]
    return sop_out("展開並化簡下列各式：", items)


def g06(r):
    Q_ = lin([nz(r, -6, 6), 0, nz(r, -5, 5)])
    b = lin([nz(r, -6, 6), r.choice((-1, 1))])
    return sop_out("展開並化簡：", [(base(Q_) + base(b), [(1, [Q_, b])])])


def g07(r):
    Q_ = lin([nz(r, -6, 6), 0, nz(r, -5, 5)])
    b = lin([nz(r, -6, 6), r.choice((-1, 1)) * r.randint(2, 4)])
    return sop_out("展開並化簡：", [(base(b) + base(Q_), [(1, [b, Q_])])])


def g08(r):
    v = r.choice((0, 1))
    P1 = lin([r.randint(1, 7), r.randint(1, 4)], v)
    P2 = lin([-r.randint(1, 7), r.randint(1, 4)], v)
    a3, b3 = r.randint(1, 4), r.randint(1, 7)
    P3a, P3b = lin([b3, a3], v), lin([-b3, a3], v)
    items = [(base(P1) + "^{2}", [(1, [P1, P1])]),
             (base(P2) + "^{2}", [(1, [P2, P2])]),
             (base(P3a) + base(P3b), [(1, [P3a, P3b])])]
    return sop_out("利用乘法公式展開下列各式：", items, "和的平方、差的平方、平方差公式。")


def g09(r):
    P1 = lin([r.randint(1, 8), -r.randint(1, 4)])
    m, n = r.randint(1, 4), r.randint(1, 7)
    P2a, P2b = lin([n, m], 1), lin([-n, m], 1)
    P3 = lin([-r.randint(1, 7), -r.randint(1, 4)])
    items = [(base(P1, asc=True) + "^{2}", [(1, [P1, P1])]),
             (base(P2a) + base(P2b), [(1, [P2a, P2b])]),
             (base(P3) + "^{2}", [(1, [P3, P3])])]
    return sop_out("利用乘法公式展開下列各式：", items, "和的平方、差的平方、平方差公式。")


def _mdiv(A_, B_):
    (ka, ca), = A_.items()
    (kb, cb), = B_.items()
    assert ka[0] >= kb[0] and ka[1] >= kb[1]
    return mono(ca / cb, ka[0] - kb[0], ka[1] - kb[1])


def g10(r):
    pairs = []
    a = r.randint(2, 4)
    e = r.randint(1, a - 1)
    b = 0
    f = 0
    d, q = nz(r, -4, 4), nz(r, -5, 5)
    pairs.append((mono(d * q, a, b), mono(d, e, f)))
    a, b = r.randint(1, 3), 0
    pairs.append((mono(nz(r, -9, 9), a, b), mono(nz(r, -9, 9), a, b)))
    a = r.randint(2, 4)
    e = r.randint(1, a - 1)
    b = 0
    f = 0
    pairs.append((mono(frac(r), a, b), mono(frac(r), e, f)))
    texts, parts, checks, refs = [], [], [], ["係數相除，同底數的冪指數相減。"]
    for i, (A_, B_) in enumerate(pairs, 1):
        Q_ = _mdiv(A_, B_)
        assert pmul(B_, Q_) == A_
        texts.append(M(base(A_) + DIV + base(B_)))
        parts.append(("(%d)" % i, plain(Q_)))
        checks.append(dchk(A_, B_, Q_, {}, role="q"))
        refs.append("(%d) 商為 %s" % (i, M(render(Q_))))
    return dict(q=numbered("計算下列各式：", texts), parts=parts, refs=refs, checks=checks)


# ---------------------------------------------------------- generators 11..20
def g11(r):
    P = lin([nz(r, -9, 9), nz(r, -9, 9), nz(r, -6, 6)])
    D = mono(nz(r, -4, 4), 1)
    return div_out("求下列除法的商式與餘式：", [(P, D, False)])


def g12(r):
    kinds = [True, False]
    r.shuffle(kinds)
    divs = []
    for exact in kinds:
        k, a, b = nz(r, -4, 4), nz(r, -6, 6), nz(r, -6, 6)
        if exact:
            divs.append((lin([0, b, a]), mono(k, 1), False))
        else:
            c = nz(r, -6, 6)
            divs.append((lin([c, b, a]), mono(k, r.choice((1, 2))), False))
    return div_out("求下列除法的商式與餘式：", divs)


def _bin_div_case(r, exact):
    m = nz(r, -6, 6)
    D = lin([m, 1])
    Q = lin([nz(r, -5, 5), nz(r, -3, 3)])
    R = const(0) if exact else const(nz(r, -9, 9))
    return padd(pmul(D, Q), R), D


def g13(r):
    kinds = [True, False]
    r.shuffle(kinds)
    divs = []
    for exact in kinds:
        P, D = _bin_div_case(r, exact)
        divs.append((P, D, False))
    return div_out("求下列除法的商式與餘式：", divs)


def g14(r):
    p = r.choice((2, 3, 4)) * r.choice((-1, 1))
    D1 = lin([nz(r, -6, 6), p])
    D2 = lin([nz(r, -6, 6), 1])
    P1 = lin(rcoefs(r, 2, -9, 9))
    P2 = lin(rcoefs(r, 2, -9, 9))
    return div_out("求下列除法的商式與餘式（係數可為分數）：", [(P1, D1, False), (P2, D2, False)])


def g15(r):
    divs = []
    for _ in range(2):
        divs.append((lin(rcoefs(r, 2, -6, 6)), lin(rcoefs(r, 2, -4, 4)), False))
    return div_out("求下列兩個二次式相除的商式與餘式：", divs)


def g16(r):
    while True:
        D1 = lin(rcoefs(r, 2, -5, 5, lead=r.choice((-4, -3, -2, 2, 3, 4))))
        P1 = lin(rcoefs(r, 2, -9, 9))
        if int(P1[(2, 0)]) % abs(int(D1[(2, 0)])) != 0:
            break
    D2 = lin([0, nz(r, -5, 5), nz(r, -4, 4)])
    P2 = lin(rcoefs(r, 2, -6, 6))
    out = div_out("求下列除法的商式與餘式（第 (2) 題的除式未依降冪排列，請先整理）：",
                  [(P1, D1, False), (P2, D2, True)])
    return out


def g17(r):
    D = lin([nz(r, -6, 6), r.choice((1, 2, 3)) * r.choice((-1, 1))])
    Q = lin(rcoefs(r, 2, -6, 6))
    R = const(nz(r, -9, 9))
    return rebuild_out(D, Q, R, "")


def g18(r):
    D = lin(rcoefs(r, 2, -4, 4))
    Q = lin(rcoefs(r, 1, -6, 6))
    R = lin(rcoefs(r, 1, -6, 6))
    return rebuild_out(D, Q, R, "")


def g19(r):
    dd = r.choice((1, 2))
    D = lin(rcoefs(r, dd, -5, 5, lead=r.randint(1, 2)))
    Q = lin(rcoefs(r, r.choice((1, 2)), -4, 4))
    R = lin(rcoefs(r, dd - 1, -6, 6))
    return divisor_out(D, Q, R)


def g20(r):
    dd = r.choice((1, 2))
    D = lin(rcoefs(r, dd, -5, 5, lead=-r.randint(2, 4)))
    Q = lin(rcoefs(r, r.choice((1, 2)), -4, 4, lead=r.choice((2, 3, -2, -3))))
    R = lin(rcoefs(r, dd - 1, -6, 6))
    return divisor_out(D, Q, R)


# ---------------------------------------------------------- generators 21..24
def g21(r):
    P = lin([nz(r, -6, 6), r.randint(1, 3)])
    L_ = lin([nz(r, -5, 5), nz(r, -3, 3)])
    t1, s1 = ex([(1, [(P, 2)]), (nz(r, -3, 3), [(L_, 1)])])
    u, v = lin([nz(r, -5, 5), 1]), lin([nz(r, -5, 5), 1])
    w, z = lin([nz(r, -5, 5), 1]), lin([nz(r, -5, 5), 1])
    t2, s2 = ex([(r.randint(2, 4), [(u, 1), (v, 1)]), (-r.randint(2, 4), [(w, 1), (z, 1)])])
    return sop_out("化簡下列各式：", [(t1, s1), (t2, s2)])


def g22(r):
    P = lin([nz(r, -5, 5), 1])
    L_ = lin([nz(r, -5, 5), 1])
    t1, s1 = ex([(nz(r, -9, 9), []), (r.choice((-3, -2, 2, 3)), [(P, 2)]), (nz(r, -4, 4), [(L_, 1)])])
    a, c = r.randint(1, 3), r.randint(1, 3)
    b, d = nz(r, -6, 6), nz(r, -6, 6)
    while True:
        e, f = nz(r, -6, 6), nz(r, -6, 6)
        if (e, f) != (b, d):
            break
    u1, u2, w1, w2 = lin([b, a]), lin([d, c]), lin([e, a]), lin([f, c])
    t2, s2 = ex([(1, [(u1, 1), (u2, 1)]), (-1, [(w1, 1), (w2, 1)])])
    return sop_out("化簡下列各式：", [(t1, s1), (t2, s2)])


def _label(p):
    return render(p, "disp")


def g23(r):
    x0 = r.randint(1, 4)
    L2, W2 = lin_pos(r, x0, (1, 3), (1, 5)), lin_pos(r, x0, (1, 3), (1, 5))
    m = r.randint(1, 3)
    L1, W1 = padd(L2, const(2 * m)), padd(W2, const(2 * m))
    perim, c1 = sop([(2, [L1]), (2, [W1]), (2, [L2]), (2, [W2])])
    area, c2 = sop([(1, [L1, W1]), (-1, [L2, W2])])
    xr = x0 + 3
    Lv, Wv = evalp(L1, xr), evalp(W1, xr)
    sc = min(F(300) / Lv, F(170) / Wv)
    Lp, Wp, off = int(Lv * sc), int(Wv * sc), int(m * sc)
    ox, oy = 90, 40
    body = (_rect(ox, oy, Lp, Wp, "#9ecbff") + _rect(ox + off, oy + off, Lp - 2 * off, Wp - 2 * off, "#ffffff")
            + _t(ox + Lp // 2, oy - 10, _label(L1))
            + _t(ox - 10, oy + Wp // 2, _label(W1), rot=True)
            + _t(ox + Lp // 2, oy + off + 20, _label(L2))
            + _t(ox + off + 18, oy + Wp // 2, _label(W2), rot=True))
    svg = _svg(440, 250, "外層與內層長方形", body)
    q = ("如圖，外層長方形的長為 %s、寬為 %s；內層空白長方形的長為 %s、寬為 %s（單位：公分），"
         "其中 %s。塗色部分是兩個長方形之間的框，求：\n(1) 塗色部分的周長（外層周長加內層周長）\n(2) 塗色部分的面積"
         % (M(render(L1)), M(render(W1)), M(render(L2)), M(render(W2)), M("x > %d" % x0)))
    refs = ["周長＝外層周長＋內層周長；面積＝外層面積－內層面積。",
            "(1) %s" % M(render(perim)), "(2) %s" % M(render(area))]
    return dict(q=q, parts=[("(1) 周長", plain(perim)), ("(2) 面積", plain(area))], refs=refs,
                checks=[c1, c2], svg=svg,
                domain=dict(var="x", min=str(x0), positive=[pj(L2), pj(W2), pj(L1), pj(W1)],
                            ordered=[[pj(L2), pj(L1)], [pj(W2), pj(W1)]]))


def g24(r):
    x0 = r.randint(1, 4)
    top = lin_pos(r, x0, (1, 3), (1, 6))
    s0 = r.randint(1, 3)
    bottom = padd(top, const(2 * s0))
    h = lin_pos(r, x0, (1, 3), (1, 6))
    S = padd(top, bottom)
    A_ = pmul(padd(top, const(s0)), h)
    Q, R = pdiv(pscale(A_, 2), S)
    assert Q == h and not R
    xr = x0 + 3
    Tv, Bv, Hv = evalp(top, xr), evalp(bottom, xr), evalp(h, xr)
    sc = min(F(320) / Bv, F(150) / Hv)
    Tp, Bp, Hp = int(Tv * sc), int(Bv * sc), int(Hv * sc)
    ox, by = 60, 210
    off = (Bp - Tp) // 2
    ty = by - Hp
    pts = "%d,%d %d,%d %d,%d %d,%d" % (ox, by, ox + Bp, by, ox + off + Tp, ty, ox + off, ty)
    body = ('<polygon points="%s" fill="#ffe6a8" stroke="#333333" stroke-width="2"/>' % pts
            + '<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#cc3333" stroke-width="2" stroke-dasharray="6 4"/>'
            % (ox + off, ty, ox + off, by)
            + '<polyline points="%d,%d %d,%d %d,%d" fill="none" stroke="#cc3333" stroke-width="1.5"/>'
            % (ox + off, by - 10, ox + off + 10, by - 10, ox + off + 10, by)
            + _t(ox + off + Tp // 2, ty - 8, _label(top)) + _t(ox + Bp // 2, by + 22, _label(bottom))
            + _t(ox + off + 18, ty + Hp // 2, "h", "start"))
    svg = _svg(440, 250, "梯形與高", body)
    q = ("如圖，梯形的上底為 %s、下底為 %s（單位：公分），面積為 %s 平方公分，其中 %s。"
         "已知梯形面積＝(上底＋下底)×高÷2，求高 %s（以 %s 的多項式表示）。"
         % (M(render(top)), M(render(bottom)), M(render(A_)), M("x > %d" % x0), M("h"), M("x")))
    refs = ["高＝面積×2÷(上底＋下底)。", "%s = %s" % (M(base(pscale(A_, 2)) + DIV + base(S)), M(render(h)))]
    return dict(q=q, parts=[("高 h", plain(h))], refs=refs,
                checks=[dchk(pscale(A_, 2), S, h, {}, role="q")], svg=svg,
                domain=dict(var="x", min=str(x0), positive=[pj(top), pj(bottom), pj(h)],
                            ordered=[[pj(top), pj(bottom)]]))


# ---------------------------------------------------------- generators 25..28
def _claim_out(q, terms, claim, correct_text):
    res, chk = sop(terms)
    c = {"type": "sop_claim", "role": "truth", "terms": chk["terms"], "claimed": pj(claim),
         "truth": claim == res}
    refs = ["正確的結果為 %s。" % M(correct_text(res)), "因此原式%s。" % ("正確" if claim == res else "不正確")]
    return dict(q=q, parts=[("是否正確", yn(claim == res))], refs=refs, checks=[c])


def g25(r):
    want = r.random() < 0.5
    if r.random() < 0.7:
        c, a, n = nz(r, -4, 4), r.randint(1, 4), r.randint(2, 3)
        B_ = mono(c, a)
        correct = ppow(B_, n)
        cands = [x for x in (mono(c * n, a * n), mono(c ** n, a + n), mono(c, a * n)) if x != correct]
        claim = correct if want else r.choice(cands)
        tex = base(B_) + "^{%d} = %s" % (n, render(claim))
        terms = [(1, [B_] * n)]
    else:
        c, d = nz(r, -5, 5), nz(r, -5, 5)
        a, b = r.randint(2, 4), r.randint(2, 4)
        if a == b == 2:
            b = 3
        A_, B_ = mono(c, a), mono(d, b)
        correct = pmul(A_, B_)
        cands = [mono(c * d, a * b), mono(c + d, a + b) if c + d else mono(c * d, a * b + 1)]
        claim = correct if want else r.choice([x for x in cands if x != correct])
        tex = base(A_) + base(B_) + " = " + render(claim)
        terms = [(1, [A_, B_])]
    return _claim_out("判斷下列等式是否正確：" + M(tex), terms, claim, render)


def g26(r):
    m = mono(nz(r, -4, 4), r.randint(1, 2))
    b = sbin(r)
    ks = sorted(b)
    t1, t2 = {ks[0]: b[ks[0]]}, {ks[1]: b[ks[1]]}
    correct = pmul(m, b)
    ck = sorted(correct)
    flip = dict(correct)
    kk = r.choice(ck)
    flip[kk] = -flip[kk]
    cands = [flip, padd(pmul(m, t1), t2), padd(pmul(m, t2), t1)]
    cands = [x for x in cands if x != correct]
    claim = correct if r.random() < 0.5 else r.choice(cands)
    tex = base(m) + base(b) + " = " + render(claim)
    return _claim_out("判斷下列展開是否正確：" + M(tex), [(1, [m, b])], claim, render)


def g27(r):
    while True:
        dd = r.choice((1, 2))
        dp = max(dd, r.choice((2, 3)))
        D = lin(rcoefs(r, dd, -5, 5, lead=r.choice((1, 1, -1))))
        P = lin(rcoefs(r, dp, -6, 6))
        Q, R = pdiv(P, D)
        if R:
            break
    v = r.choice((0, 1, 2))
    Qc, Rc = Q, R
    if v == 1:
        Rc = padd(R, const(nz(r, -3, 3)))
    elif v == 2:
        k = nz(r, -2, 2)
        Qc, Rc = padd(Q, const(k)), psub(R, pscale(D, k))
    chk = dclaim(P, D, Qc, Rc)
    q = "某生計算 %s，得商式 %s、餘式 %s。這個結果是否正確？" % (
        M(base(P) + DIV + base(D)), M(render(Qc)), M(render(Rc)))
    refs = ["正確結果需同時滿足：被除式＝除式×商式＋餘式，且餘式為 0 或次數低於除式。",
            "實際商式 %s，餘式 %s。" % (M(render(Q)), M(render(R)))]
    return dict(q=q, parts=[("是否正確", yn(chk["truth"]))], refs=refs, checks=[chk])


def g28(r):
    dd = r.choice((1, 2))
    D = lin(rcoefs(r, dd, -5, 5, lead=r.choice((1, 2, -1))))
    Q = lin(rcoefs(r, r.choice((1, 2)), -4, 4))
    R = lin(rcoefs(r, dd - 1, -6, 6))
    P = padd(pmul(D, Q), R)
    v = r.choice((0, 1, 2))
    if v == 0:
        Dc = D
    elif v == 1:
        Dc = padd(D, mono(nz(r, -3, 3), r.randint(0, dd - 1)))
    else:
        Dc = pneg(D)
    truth = padd(pmul(Dc, Q), R) == P
    chk = {"type": "divisor_claim", "role": "truth", "dividend": pj(P), "quotient": pj(Q),
           "remainder": pj(R), "claimed_divisor": pj(Dc), "truth": truth}
    q = "已知 %s 除以某多項式時，商式為 %s、餘式為 %s。某生求得除式為 %s，這個答案是否正確？" % (
        M(render(P)), M(render(Q)), M(render(R)), M(render(Dc)))
    refs = ["除式＝(被除式－餘式)÷商式，實際除式為 %s。" % M(render(D))]
    return dict(q=q, parts=[("是否正確", yn(truth))], refs=refs, checks=[chk])


# ---------------------------------------------------------- generators 29..35
def g29(r):
    u, v = bi(r), bi(r)
    a, b = r.randint(1, 4), r.randint(1, 7)
    P = lin([-b, a]) if r.random() < 0.5 else lin([b, -a])
    items = [(base(u) + base(v), [(1, [u, v])]), (base(P, asc=(P[(1, 0)] < 0)) + "^{2}", [(1, [P, P])])]
    return sop_out("展開並化簡下列各式：", items)


def g30(r):
    D1 = lin([nz(r, -6, 6), r.choice((1, 2, 3)) * r.choice((-1, 1))])
    P1 = lin(rcoefs(r, 2, -9, 9))
    D2 = lin(rcoefs(r, 2, -4, 4))
    P2 = lin(rcoefs(r, 2, -6, 6))
    return div_out("求下列除法的商式與餘式：", [(P1, D1, False), (P2, D2, False)])


def g31(r):
    while True:
        p = r.choice((2, 3, 4)) * r.choice((-1, 1))
        q = r.choice((1, 2, 3, 4)) * r.choice((-1, 1))
        m, n = nz(r, -6, 6), nz(r, -6, 6)
        mid = p * n + m * q
        if mid != 0:
            break
    D = lin([m, p])
    basep = lin([0, mid, p * q])
    k = m * n
    P = padd(basep, const(k))
    Q, R = pdiv(P, D)
    assert not R
    chk = {"type": "param", "role": "number", "base": pj(basep), "divisor": pj(D), "answer": str(k)}
    q = "若多項式 %s 可被 %s 整除，求常數 %s 的值。" % (M(render(basep) + " + k"), M(render(D)), M("k"))
    refs = ["整除表示餘式為 0；令 %s 代入得餘式 %s，故 k = %d。" % (
        M("x = " + render(const(F(-m,p)))),
        M("k - (%d)" % k), k)]
    return dict(q=q, parts=[("k 的值", str(k))], refs=refs, checks=[chk])


def g32(r):
    D = lin([nz(r, -6, 6), r.choice((1, 2, 3)) * r.choice((-1, 1))])
    Q = lin([nz(r, -6, 6), nz(r, -4, 4)])
    R = const(nz(r, -9, 9))
    return rebuild_out(D, Q, R, "已知")


def g33(r):
    P = lin([nz(r, -6, 6), nz(r, -4, 4)])
    u = lin([nz(r, -6, 6), nz(r, -4, 4)])
    v = lin([-u[(0, 0)], u[(1, 0)]])
    tex, st = ex([(1, [(P, 2)]), (-1, [(u, 1), (v, 1)])])
    return sop_out("展開並化簡：", [(tex, st)])


def g34(r):
    x0 = r.randint(1, 3)
    w = lin_pos(r, x0, (1, 2), (1, 3))
    A_, B_ = lin_pos(r, x0, (1, 3), (2, 6)), lin_pos(r, x0, (1, 3), (2, 6))
    L, W = padd(A_, w), padd(B_, w)
    area, chk = sop([(1, [psub(L, w), psub(W, w)])])
    xr = x0 + 3
    Lv, Wv, wv = evalp(L, xr), evalp(W, xr), evalp(w, xr)
    sc = min(F(300) / Lv, F(170) / Wv)
    Lp, Wp, wp = int(Lv * sc), int(Wv * sc), max(int(wv * sc), 6)
    ox, oy = 60, 40
    vx, hy = ox + (Lp - wp) // 3, oy + (Wp - wp) // 3
    body = (_rect(ox, oy, Lp, Wp, "#d9f2d0")
            + _rect(vx, oy, wp, Wp, "#bdbdbd", "#666666") + _rect(ox, hy, Lp, wp, "#bdbdbd", "#666666")
            + _t(ox + Lp // 2, oy - 10, _label(L)) + _t(ox - 10, oy + Wp // 2, _label(W), rot=True)
            + _t(vx + wp // 2, oy + Wp + 20, _label(w)) + _t(ox + Lp + 8, hy + wp // 2 + 5, _label(w), "start"))
    svg = _svg(480, 270, "田地與道路", body)
    q = ("如圖，長方形田地的長為 %s 公尺、寬為 %s 公尺，其中 %s。田地中有一條縱向道路與一條橫向道路，"
         "兩條道路都貫穿整塊田地，且寬度都是 %s 公尺（灰色部分）。求其餘可耕種部分的面積（以 %s 的多項式表示，展開並化簡）。"
         % (M(render(L)), M(render(W)), M("x > %d" % x0), M(render(w)), M("x")))
    refs = ["耕地面積＝(長－路寬)(寬－路寬)。", "%s = %s" % (M(base(A_) + base(B_)), M(render(area)))]
    return dict(q=q, parts=[("耕地面積", plain(area))], refs=refs, checks=[chk], svg=svg,
                domain=dict(var="x", min=str(x0),
                            positive=[pj(w), pj(A_), pj(B_), pj(L), pj(W)],
                            ordered=[[pj(w), pj(L)], [pj(w), pj(W)]]))


def g35(r):
    while True:
        p = r.choice((1, 2))
        m = nz(r, -5, 5)
        c0, c1, c2 = nz(r, -6, 6), nz(r, -6, 6), nz(r, -6, 6)
        q1 = F(c2, p)
        r1 = c1 - q1 * m
        r1w = c1 + q1 * m
        if r1 != 0 and r1w != 0:
            break
    D = lin([m, p])
    P = lin([c0, c1, c2])
    T1 = mono(q1, 1)
    prod1 = pmul(T1, D)
    rem1 = lin([c0, r1])
    rem1w = lin([c0, r1w])
    Q, R = pdiv(P, D)
    q0w = r1w / p
    prod2w = pmul(const(q0w), D)
    Rw = const(c0 - q0w * m)
    Qw = lin([q0w, q1])
    Rj = rem1                    # stops too early: remainder has same degree as divisor
    Qj = T1
    s1 = M(render(mono(c2, 2)) + DIV + render(mono(p, 1)) + " = " + render(T1))
    s2 = M(base(T1) + base(D) + " = " + render(prod1))
    jia = ("甲：\n  第 1 步：%s，%s\n  相減：%s\n  甲認為計算到此結束：商式 %s，餘式 %s。"
           % (s1, s2, M(base(P) + " - " + base(prod1) + " = " + render(rem1)),
              M(render(Qj)), M(render(Rj))))
    yi = ("乙：\n  第 1 步：%s，%s\n  相減：%s\n  第 2 步：%s，%s\n  相減：%s\n  乙得到：商式 %s，餘式 %s。"
          % (s1, s2, M(base(P) + " - " + base(prod1) + " = " + render(rem1w)),
             M(render(mono(r1w, 1)) + DIV + render(mono(p, 1)) + " = " + render(const(q0w))),
             M(base(const(q0w)) + base(D) + " = " + render(prod2w)),
             M(base(rem1w) + " - " + base(prod2w) + " = " + render(Rw)),
             M(render(Qw)), M(render(Rw))))
    q = ("甲、乙兩位同學計算 %s，過程如下：\n%s\n%s\n請回答：\n"
         "(1) 甲的算法是否正確？\n(2) 乙的算法是否正確？\n(3) 正確的商式\n(4) 正確的餘式\n"
         "（可另外簡述錯誤原因，不計分。）" % (M(base(P) + DIV + base(D)), jia, yi))
    c_j, c_y = dclaim(P, D, Qj, Rj), dclaim(P, D, Qw, Rw)
    assert not c_j["truth"] and not c_y["truth"]
    refs = ["甲的錯誤：停得太早。餘式 %s 的次數與除式 %s 相同，還能繼續除。" % (M(render(Rj)), M(render(D))),
            "乙的錯誤：第 1 步相減時符號算錯，%s 應為 %s，而不是 %s。" % (
                M(render(mono(c1, 1)) + " - " + base(mono(q1 * m, 1))), M(render(rem1)), M(render(rem1w))),
            "正確商式 %s，餘式 %s；驗算 %s。" % (M(render(Q)), M(render(R)), M(base(D) + base(Q) + " + " + base(R)))]
    return dict(q=q, parts=[("(1) 甲是否正確", "否"), ("(2) 乙是否正確", "否"),
                            ("(3) 正確的商式", plain(Q)), ("(4) 正確的餘式", plain(R))],
                refs=refs, checks=[c_j, c_y, dchk(P, D, Q, R)])


_GENS = {i: globals()["g%02d" % i] for i in range(1, 36)}


# -------------------------------------------------------------------- payload
def _check_seed(seed):
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be int")
    return seed


def _part(i, label, mode):
    key = "part_%d" % i
    p = {"key": key, "label": label, "mode": _MODE_NAME[mode]}
    if mode == "N":
        p.update(checker="rational_checker", checker_key="rational_checker",
                 equivalence_type="numeric_equivalence")
    elif mode == "E":
        p.update(checker="expression_checker", checker_key="expression_checker",
                 equivalence_type="algebraic_equivalence")
    else:
        p.update(checker="text_short_checker", checker_key="text_short_checker",
                 equivalence_type="normalized_string", input_type="select", choices=["是", "否"])
    return p


def _generate_raw(order, seed=0):
    o = _order_of(order)
    seed = _check_seed(seed)
    skill, _mid, _kind, stg, apos, modes = _SPEC[o]
    r = random.Random("%s|%d|%d" % (_SEED_NAMESPACE, o, seed))
    g = _GENS[o](r)
    if len(g["parts"]) != len(modes):
        raise AssertionError("part count mismatch for order %d" % o)
    parts, answer = [], {}
    for i, ((label, ans), mode) in enumerate(zip(g["parts"], modes), 1):
        parts.append(_part(i, label, mode))
        answer["part_%d" % i] = ans
    q = g["q"]
    payload = {
        "question_text": q,
        "question": q,
        "correct_answer": "；".join("%s %s" % (lab, a) for (lab, a) in g["parts"]),
        "answer": answer,
        "answer_type": "multi_part",
        "presentation_mode": "multiple_inputs",
        "component_id": anchor(o),
        "problem_type_id": _OP_NAMES[o - 1],
        "source_kind": stg,
        "stage": stg,
        "assessment_position": apos,
        "skill_id": skill,
        "seed": seed,
        "variation_available": True,
        "handwriting_allowed": True,
        "answer_contract": {"answer_type": "multi_part", "checker": "multi_part_answer_checker",
                            "parts": parts},
        "reference_solution": list(g["refs"]),
        "private_reference": {"operation": _OP_NAMES[o - 1], "seed": seed,
                              "checks": g["checks"], "domain": g.get("domain")},
    }
    if g.get("svg"):
        payload["image_url"] = svg_uri(g["svg"])
    return payload




FORMAL = {'junior_kx_2up_13_src01': {'order': 1, 'operation': 'junior_kx_2up_13_src01', 'skill_id': 'jh_數學2上_PolynomialMultiplication', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_in_class_practice_001_001', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_13_src02': {'order': 2, 'operation': 'junior_kx_2up_13_src02', 'skill_id': 'jh_數學2上_PolynomialMultiplication', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_example_001_002', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_13_src03': {'order': 3, 'operation': 'junior_kx_2up_13_src03', 'skill_id': 'jh_數學2上_PolynomialMultiplication', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_in_class_practice_002_003', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_13_src04': {'order': 4, 'operation': 'junior_kx_2up_13_src04', 'skill_id': 'jh_數學2上_PolynomialMultiplication', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_example_002_004', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_13_src05': {'order': 5, 'operation': 'junior_kx_2up_13_src05', 'skill_id': 'jh_數學2上_PolynomialMultiplication', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_in_class_practice_003_005', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_13_src06': {'order': 6, 'operation': 'junior_kx_2up_13_src06', 'skill_id': 'jh_數學2上_PolynomialMultiplication', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_example_003_006', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_13_src07': {'order': 7, 'operation': 'junior_kx_2up_13_src07', 'skill_id': 'jh_數學2上_PolynomialMultiplication', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_in_class_practice_004_007', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_13_src08': {'order': 8, 'operation': 'junior_kx_2up_13_src08', 'skill_id': 'jh_數學2上_PolynomialMultiplication', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_example_004_008', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_13_src09': {'order': 9, 'operation': 'junior_kx_2up_13_src09', 'skill_id': 'jh_數學2上_PolynomialMultiplication', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_in_class_practice_005_009', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_13_src10': {'order': 10, 'operation': 'junior_kx_2up_13_src10', 'skill_id': 'jh_數學2上_PolynomialDivision', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_in_class_practice_006_010', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_13_src11': {'order': 11, 'operation': 'junior_kx_2up_13_src11', 'skill_id': 'jh_數學2上_PolynomialDivision', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_example_005_011', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_13_src12': {'order': 12, 'operation': 'junior_kx_2up_13_src12', 'skill_id': 'jh_數學2上_PolynomialDivision', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_in_class_practice_007_012', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_13_src13': {'order': 13, 'operation': 'junior_kx_2up_13_src13', 'skill_id': 'jh_數學2上_PolynomialDivision', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_example_006_013', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_13_src14': {'order': 14, 'operation': 'junior_kx_2up_13_src14', 'skill_id': 'jh_數學2上_PolynomialDivision', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_in_class_practice_008_014', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_13_src15': {'order': 15, 'operation': 'junior_kx_2up_13_src15', 'skill_id': 'jh_數學2上_PolynomialDivision', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_example_007_015', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_13_src16': {'order': 16, 'operation': 'junior_kx_2up_13_src16', 'skill_id': 'jh_數學2上_PolynomialDivision', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_in_class_practice_009_016', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_13_src17': {'order': 17, 'operation': 'junior_kx_2up_13_src17', 'skill_id': 'jh_數學2上_PolynomialDivision', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_example_008_017', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_13_src18': {'order': 18, 'operation': 'junior_kx_2up_13_src18', 'skill_id': 'jh_數學2上_PolynomialDivision', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_in_class_practice_010_018', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_13_src19': {'order': 19, 'operation': 'junior_kx_2up_13_src19', 'skill_id': 'jh_數學2上_PolynomialDivision', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_example_009_019', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_13_src20': {'order': 20, 'operation': 'junior_kx_2up_13_src20', 'skill_id': 'jh_數學2上_PolynomialDivision', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_in_class_practice_011_020', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_13_src21': {'order': 21, 'operation': 'junior_kx_2up_13_src21', 'skill_id': 'jh_數學2上_ComprehensiveApplications_v2', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_example_010_021', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_13_src22': {'order': 22, 'operation': 'junior_kx_2up_13_src22', 'skill_id': 'jh_數學2上_ComprehensiveApplications_v2', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_in_class_practice_012_022', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_13_src23': {'order': 23, 'operation': 'junior_kx_2up_13_src23', 'skill_id': 'jh_數學2上_ComprehensiveApplications_v2', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_example_011_023', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_13_src24': {'order': 24, 'operation': 'junior_kx_2up_13_src24', 'skill_id': 'jh_數學2上_ComprehensiveApplications_v2', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_in_class_practice_013_024', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_13_src25': {'order': 25, 'operation': 'junior_kx_2up_13_src25', 'skill_id': 'jh_數學2上_PolynomialMultiplication', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_in_class_practice_014_025', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_13_src26': {'order': 26, 'operation': 'junior_kx_2up_13_src26', 'skill_id': 'jh_數學2上_PolynomialMultiplication', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_in_class_practice_015_026', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_13_src27': {'order': 27, 'operation': 'junior_kx_2up_13_src27', 'skill_id': 'jh_數學2上_PolynomialDivision', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_in_class_practice_016_027', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_13_src28': {'order': 28, 'operation': 'junior_kx_2up_13_src28', 'skill_id': 'jh_數學2上_PolynomialDivision', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_in_class_practice_017_028', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective'}, 'junior_kx_2up_13_src29': {'order': 29, 'operation': 'junior_kx_2up_13_src29', 'skill_id': 'jh_數學2上_PolynomialMultiplication', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_exercise_001_029', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 1, 'grading': 'objective'}, 'junior_kx_2up_13_src30': {'order': 30, 'operation': 'junior_kx_2up_13_src30', 'skill_id': 'jh_數學2上_PolynomialDivision', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_exercise_002_030', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 2, 'grading': 'objective'}, 'junior_kx_2up_13_src31': {'order': 31, 'operation': 'junior_kx_2up_13_src31', 'skill_id': 'jh_數學2上_PolynomialDivision', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_exercise_003_031', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 3, 'grading': 'objective'}, 'junior_kx_2up_13_src32': {'order': 32, 'operation': 'junior_kx_2up_13_src32', 'skill_id': 'jh_數學2上_PolynomialDivision', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_exercise_004_032', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 4, 'grading': 'objective'}, 'junior_kx_2up_13_src33': {'order': 33, 'operation': 'junior_kx_2up_13_src33', 'skill_id': 'jh_數學2上_ComprehensiveApplications_v2', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_exercise_005_033', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 5, 'grading': 'objective'}, 'junior_kx_2up_13_src34': {'order': 34, 'operation': 'junior_kx_2up_13_src34', 'skill_id': 'jh_數學2上_ComprehensiveApplications_v2', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_exercise_006_034', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 6, 'grading': 'objective'}, 'junior_kx_2up_13_src35': {'order': 35, 'operation': 'junior_kx_2up_13_src35', 'skill_id': 'jh_數學2上_PolynomialDivision', 'source_anchor_id': 'junior_high_math_jh_2_up_1-3_exercise_007_035', 'source_kind': 'challenge', 'stage': 'assessment', 'assessment_position': 7, 'grading': 'mixed_objective_reference'}}
OPERATIONS = {name: op["order"] for name, op in FORMAL.items()}

def generate(order, seed):
    order = _order_of(order)
    result = _generate_raw(order, seed)
    op = FORMAL[result["problem_type_id"]]
    parts = result["answer_contract"]["parts"]
    result.update(domain_key=DOMAIN_KEY, grading=op["grading"],source_order=order,
                  correct_answer=dict(result["answer"]), reference_visibility="after_grade",
                  input_mapping={p["key"]:p["label"] for p in parts})
    result.pop("seed", None)
    result.pop("private_reference", None)
    result["answer_contract"].update(grading=op["grading"],presentation_mode="multiple_inputs")
    for part in parts:
        if part.get("input_type")!="select":
            part["input_type"]="number" if part["checker"]=="rational_checker" else "text"
    uri=result.pop("image_url",None)
    if uri:
        from core.junior_generated_visual import data_url
        if not isinstance(uri,str) or not uri.startswith("data:image/svg+xml;base64,"):raise ValueError("unexpected_generated_visual")
        svg=base64.b64decode(uri.split(",",1)[1],validate=True).decode("utf8")
        result["image_base64"]=data_url([{"svg":svg}])
        result["visual_spec"]={"kind":"image","placement":"stem","handwriting_allowed":True}
    return result

def build(*, seed, domain_operation, constraints=None):
    order=_order_of(domain_operation)
    seed=_check_seed(random.SystemRandom().getrandbits(32) if seed is None else seed)
    p=generate(order,seed)
    return {"domain_operation":domain_operation,"answer":p["answer"],"givens":{"seed":seed,"source_anchor_id":anchor(order)}}

def validate(envelope,**_):
    try:
        if not isinstance(envelope,dict):return False
        op=envelope["domain_operation"]
        return op in OPERATIONS and build(seed=envelope["givens"]["seed"],domain_operation=op)==envelope
    except (KeyError,ValueError,TypeError,AttributeError):return False

def adapt(matrix, *, domain_operation, **_):
    if not isinstance(matrix,dict) or matrix.get("domain_operation")!=domain_operation or not validate(matrix):
        raise ValueError("wrong_operation_or_candidate_envelope")
    return generate(OPERATIONS[domain_operation],matrix["givens"]["seed"])

def mastery_for(order):
    return _OP_NAMES[_order_of(order)-1]

def reviewed_order(row):
    from core.junior_kangxuan_originals import entry_for_junior_reviewed_row
    if (row.source_curriculum,row.source_volume,row.source_chapter,row.source_section)!=SCOPE:return None
    try:
        source=json.loads(row.notes or "{}")["question_anchor"];order=source["source_order"]
        if source["publisher"]=="kangxuan" and source["anchor_id"]==anchor(order) and row.skill_id==skill_for(order) and entry_for_junior_reviewed_row(row):return order
    except (KeyError,ValueError,TypeError):return None
    return None

def resolve_catalog(rows):
    mapped={}
    for row in rows:
        n=reviewed_order(row)
        if n is None or n in mapped:return {}
        mapped[n]=row.id
    if set(mapped)!=set(OPERATIONS.values()):return {}
    return {anchor(n):dict(textbook_example_id=mapped[n],source_anchor_id=anchor(n),skill_id=skill_for(n),operation=mastery_for(n),mastery_type=mastery_for(n),stage=stage(n),worksheet_order=FORMAL[mastery_for(n)]["assessment_position"],graded=True) for n in sorted(mapped)}


from . import workbook_adapter as _workbook_adapter
WORKBOOK_OPERATIONS = dict(_workbook_adapter.BINDINGS)
_legacy_build, _legacy_validate, _legacy_adapt = build, validate, adapt
def build(seed,domain_operation,constraints=None):
    if domain_operation in WORKBOOK_OPERATIONS:return _workbook_adapter.build(seed=seed,domain_operation=domain_operation,constraints=constraints)
    return _legacy_build(seed=seed,domain_operation=domain_operation,constraints=constraints)
def validate(matrix):
    if matrix.get("domain_operation") in WORKBOOK_OPERATIONS:return _workbook_adapter.validate(matrix)
    return _legacy_validate(matrix)
def adapt(matrix,*,domain_operation,**kwargs):
    if domain_operation in WORKBOOK_OPERATIONS:return _workbook_adapter.adapt(matrix,domain_operation=domain_operation,**kwargs)
    return _legacy_adapt(matrix,domain_operation=domain_operation,**kwargs)
