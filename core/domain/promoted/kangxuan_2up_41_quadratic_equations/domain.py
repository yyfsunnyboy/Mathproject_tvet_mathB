# -*- coding: utf-8 -*-
"""Gencode V3 candidate: junior high Math 2-up, 4-1 solving quadratic equations by factoring.

All questions and worked solutions are original and generated from a seeded RNG.
Stdlib only.  Exact arithmetic: Fraction and squarefree radicals a + b*sqrt(d).

Public API
    SCOPE, SKILLS, _sonnet_OPERATIONS, DOMAIN_KEY
    _sonnet_anchor(order), _sonnet_skill_for(order), stage_for(order)
    _sonnet_build(seed, domain_operation) -> envelope (same operation, deterministic)
    _sonnet_generate(order, seed)         -> _sonnet_build(seed, _sonnet_OPERATIONS[order-1])
    _sonnet_validate(envelope)            -> True iff the envelope equals a rebuild
    _sonnet_adapt(envelope)               -> MathB multipart payload
    grade(envelope, response)     -> {"correct", "parts", "explanation"}
    solution(envelope)            -> worked solution text (only after grading)
    parse_root_set / parse_number / fmt_roots / solve_quadratic / discriminant_class
"""
import math
import random
import re
import unicodedata
from fractions import Fraction as F

DOMAIN_KEY = "junior_high.kangxuan_2up_41_quadratic_equations"
SCOPE = ["junior_high", "數學2上", "4 一元二次方程式", "4-1 因式分解解一元二次方程式"]

_MQE = "jh_數學2上_MeaningOfQuadraticEquation"
_SQF = "jh_數學2上_SolvingQuadraticEquationsByFactoring"
_CA = "jh_數學2上_ComprehensiveApplications_v4"
SKILLS = [_MQE, _SQF, _CA]
_PFX = "junior_high_math_jh_2_up_4-1_"
_MODE = {"Y": "yes_no", "R": "root_set", "N": "number"}
_ICP, _EX, _CC, _SA = "in_class_practice", "textbook_example", "concept_check", "section_assessment"
_OBJ, _MIX = "objective", "mixed_objective_reference"

_T = [
    (1, _MQE, "in_class_practice_001_001", _ICP, "advanced", None, _OBJ, "YYYYY"),
    (2, _MQE, "example_001_002", _EX, "basic", None, _OBJ, "YY"),
    (3, _MQE, "in_class_practice_002_003", _ICP, "advanced", None, _OBJ, "YY"),
    (4, _SQF, "in_class_practice_003_004", _ICP, "advanced", None, _OBJ, "RR"),
    (5, _SQF, "example_002_005", _EX, "basic", None, _OBJ, "RR"),
    (6, _SQF, "in_class_practice_004_006", _ICP, "advanced", None, _OBJ, "RR"),
    (7, _SQF, "example_003_007", _EX, "basic", None, _OBJ, "R"),
    (8, _SQF, "in_class_practice_005_008", _ICP, "advanced", None, _OBJ, "RR"),
    (9, _SQF, "example_004_009", _EX, "basic", None, _OBJ, "R"),
    (10, _SQF, "in_class_practice_006_010", _ICP, "advanced", None, _OBJ, "RR"),
    (11, _SQF, "in_class_practice_007_011", "thinking", "advanced", None, _MIX, "Y"),
    (12, _SQF, "example_005_012", _EX, "basic", None, _OBJ, "RR"),
    (13, _SQF, "in_class_practice_008_013", _ICP, "advanced", None, _OBJ, "RR"),
    (14, _SQF, "example_006_014", _EX, "basic", None, _OBJ, "RRR"),
    (15, _SQF, "in_class_practice_009_015", _ICP, "advanced", None, _OBJ, "RR"),
    (16, _CA, "example_007_016", _EX, "basic", None, _OBJ, "R"),
    (17, _CA, "in_class_practice_010_017", _ICP, "advanced", None, _OBJ, "R"),
    (18, _CA, "in_class_practice_011_018", "thinking", "advanced", None, _MIX, "Y"),
    (19, _CA, "example_008_019", _EX, "basic", None, _OBJ, "R"),
    (20, _CA, "in_class_practice_012_020", _ICP, "advanced", None, _OBJ, "NR"),
    (21, _CA, "example_009_021", _EX, "basic", None, _OBJ, "NN"),
    (22, _CA, "in_class_practice_013_022", _ICP, "advanced", None, _OBJ, "NN"),
    (23, _MQE, "in_class_practice_014_023", _CC, "basic", None, _OBJ, "Y"),
    (24, _MQE, "in_class_practice_015_024", _CC, "basic", None, _OBJ, "Y"),
    (25, _SQF, "in_class_practice_016_025", _CC, "basic", None, _OBJ, "Y"),
    (26, _SQF, "in_class_practice_017_026", _CC, "basic", None, _OBJ, "Y"),
    (27, _SQF, "in_class_practice_018_027", _CC, "basic", None, _OBJ, "Y"),
    (28, _MQE, "exercise_001_028", _SA, "assessment", 1, _OBJ, "YYYY"),
    (29, _SQF, "exercise_002_029", _SA, "assessment", 2, _OBJ, "RRRRRR"),
    (30, _CA, "exercise_003_030", _SA, "assessment", 3, _OBJ, "NR"),
    (31, _SQF, "exercise_004_031", "challenge", "assessment", 4, _MIX, "YYR"),
]

_sonnet_OPERATIONS = ["junior_kx_2up_41_src%02d" % t[0] for t in _T]
SPECS = {}
for _t in _T:
    SPECS[_t[0]] = {
        "order": _t[0], "operation": "junior_kx_2up_41_src%02d" % _t[0], "skill_id": _t[1],
        "source_anchor_id": _PFX + _t[2], "source_kind": _t[3], "stage": _t[4],
        "assessment_position": _t[5], "grading": _t[6], "modes": [_MODE[c] for c in _t[7]],
    }
DISC_CHOICES = ("兩個相異的根", "兩根相等", "無解")


def _order_of(x):
    if isinstance(x, bool):
        raise ValueError("bad operation")
    if isinstance(x, int):
        if x in SPECS:
            return x
        raise ValueError("unknown order %r" % (x,))
    s = str(x).strip()
    if ":" in s:
        s = s.split(":")[-1]
    if s in _sonnet_OPERATIONS:
        return _sonnet_OPERATIONS.index(s) + 1
    if s.isdigit() and int(s) in SPECS:
        return int(s)
    raise ValueError("unknown operation %r" % (x,))


def _sonnet_anchor(x):
    return SPECS[_order_of(x)]["source_anchor_id"]


def _sonnet_skill_for(x):
    return SPECS[_order_of(x)]["skill_id"]


def stage_for(x):
    return SPECS[_order_of(x)]["stage"]


# ----------------------------------------------------------------------------
# exact numbers: a + b*sqrt(d), d squarefree
# ----------------------------------------------------------------------------
class ParseError(ValueError):
    pass


def _squarefree(m):
    if m > 10 ** 12:
        raise ParseError("too large")
    s, t, i = 1, m, 2
    while i * i <= t:
        while t % (i * i) == 0:
            t //= i * i
            s *= i
        i += 1
    return s, t


class Q2(object):
    __slots__ = ("a", "b", "d")

    def __init__(self, a=0, b=0, d=1):
        a = F(a)
        b = F(b)
        if d == 1:
            a += b
            b = F(0)
        if b == 0:
            d = 1
        self.a, self.b, self.d = a, b, d

    def key(self):
        return (self.a, self.b, self.d)

    def __eq__(self, o):
        return isinstance(o, Q2) and self.key() == o.key()

    def __hash__(self):
        return hash(self.key())

    def __repr__(self):
        return "Q2(%s)" % fmt_q2(self)

    def __neg__(self):
        return Q2(-self.a, -self.b, self.d)

    def __add__(self, o):
        o = _q(o)
        if self.b and o.b and self.d != o.d:
            raise ParseError("mixed radicals")
        d = self.d if self.b else o.d
        return Q2(self.a + o.a, self.b + o.b, d)

    def __sub__(self, o):
        return self + (-_q(o))

    def __mul__(self, o):
        o = _q(o)
        if self.b and o.b and self.d != o.d:
            raise ParseError("mixed radicals")
        d = self.d if self.b else o.d
        a = self.a * o.a + (self.b * o.b * d if (self.b and o.b) else 0)
        b = self.a * o.b + self.b * o.a
        return Q2(a, b, d)

    def inv(self):
        n = self.a * self.a - self.b * self.b * self.d
        if n == 0:
            raise ParseError("division by zero")
        return Q2(self.a / n, -self.b / n, self.d)

    def __truediv__(self, o):
        return self * _q(o).inv()

    def is_rational(self):
        return self.b == 0

    def __float__(self):
        return float(self.a) + float(self.b) * math.sqrt(self.d)


def _q(o):
    return o if isinstance(o, Q2) else Q2(o)


def sqrt_frac(n):
    n = F(n)
    if n < 0:
        raise ParseError("negative radicand")
    if n == 0:
        return Q2(0)
    p, q = n.numerator, n.denominator
    s, t = _squarefree(p * q)
    return Q2(0, F(s, q), t)


def fmt_frac(x):
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def _bterm(b, d):
    n, dn = b.numerator, b.denominator
    s = ("" if n == 1 else str(n)) + "√" + str(d)
    return s + ("/%d" % dn if dn != 1 else "")


def fmt_q2(v):
    if v.b == 0:
        return fmt_frac(v.a)
    bt = _bterm(abs(v.b), v.d)
    if v.a == 0:
        return ("-" if v.b < 0 else "") + bt
    return fmt_frac(v.a) + ("-" if v.b < 0 else "+") + bt


def fmt_roots(roots):
    rs = sorted(set(_q(x) for x in roots), key=float)
    if not rs:
        return "無解"
    if len(rs) == 2 and rs[0].b != 0 and rs[0].a == rs[1].a and rs[0].b == -rs[1].b:
        bt = _bterm(abs(rs[0].b), rs[0].d)
        return ("±" + bt) if rs[0].a == 0 else fmt_frac(rs[0].a) + "±" + bt
    return ", ".join(fmt_q2(x) for x in rs)


# ----------------------------------------------------------------------------
# quadratics: strict discriminant
# ----------------------------------------------------------------------------
def discriminant(a, b, c):
    a, b, c = F(a), F(b), F(c)
    return b * b - 4 * a * c


def discriminant_class(a, b, c):
    if F(a) == 0:
        raise ValueError("leading coefficient must be nonzero")
    d = discriminant(a, b, c)
    return DISC_CHOICES[0] if d > 0 else (DISC_CHOICES[1] if d == 0 else DISC_CHOICES[2])


def solve_quadratic(a, b, c):
    """Return (class, sorted list of distinct real roots as Q2).  No complex roots."""
    a, b, c = F(a), F(b), F(c)
    cls = discriminant_class(a, b, c)
    d = discriminant(a, b, c)
    if d < 0:
        return cls, []
    s = sqrt_frac(d)
    den = F(1) / (2 * a)
    roots = {(Q2(-b) - s) * den, (Q2(-b) + s) * den}
    return cls, sorted(roots, key=float)


# ----------------------------------------------------------------------------
# polynomials (lists, index = power) and printing
# ----------------------------------------------------------------------------
def pn(p):
    p = [F(c) for c in p]
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return p or [F(0)]


def padd(p, q):
    p, q = pn(p), pn(q)
    n = max(len(p), len(q))
    return pn([(p[i] if i < len(p) else 0) + (q[i] if i < len(q) else 0) for i in range(n)])


def pscale(p, k):
    return pn([F(k) * c for c in pn(p)])


def psub(p, q):
    return padd(p, pscale(q, -1))


def pmul(p, q):
    p, q = pn(p), pn(q)
    res = [F(0)] * (len(p) + len(q) - 1)
    for i, a in enumerate(p):
        for j, b in enumerate(q):
            res[i + j] += a * b
    return pn(res)


def peval(p, x):
    x = F(x)
    return sum(c * x ** k for k, c in enumerate(pn(p)))


def lin(a, b):
    return pn([b, a])


def lin_root(rt):
    rt = F(rt)
    return pn([-rt.numerator, rt.denominator])


def quad_coeffs(P):
    p = pn(P)
    if len(p) != 3:
        raise ValueError("not a quadratic polynomial")
    return p[2], p[1], p[0]


def _term(c, k):
    n, d = abs(c.numerator), c.denominator
    if k == 0:
        return str(n) + ("/%d" % d if d != 1 else "")
    return ("" if n == 1 else str(n)) + "x" + ("²" if k == 2 else "") + ("/%d" % d if d != 1 else "")


def pstr(p):
    p = pn(p)
    out = []
    for k in range(len(p) - 1, -1, -1):
        c = p[k]
        if c == 0:
            continue
        t = _term(c, k)
        if not out:
            out.append(("-" if c < 0 else "") + t)
        else:
            out.append((" - " if c < 0 else " + ") + t)
    return "".join(out) or "0"


def fstr(p):
    p = pn(p)
    return "x" if p == [0, 1] else "(" + pstr(p) + ")"


def _pref(k):
    k = F(k)
    if k == 1:
        return ""
    if k == -1:
        return "-"
    return str(k.numerator) if k.denominator == 1 else "(" + fmt_frac(k) + ")"


def prodstr(factors, k=1):
    return _pref(k) + "".join(fstr(f) for f in factors)


def fp(x):
    s = fmt_frac(x)
    return "(" + s + ")" if s.startswith("-") else s


def factor_lines(P):
    a, b, c = quad_coeffs(P)
    d = discriminant(a, b, c)
    cls, roots = solve_quadratic(a, b, c)
    if not roots:
        return ["判別式 D = b² - 4ac = %s < 0，所以此方程式沒有實數解（答：無解）。" % fmt_frac(d)]
    if not all(x.is_rational() for x in roots):
        return ["無法用有理係數因式分解，改用公式解，D = %s。" % fmt_frac(d), "得 x = %s。" % fmt_roots(roots)]
    rs = [x.a for x in roots]
    f1, f2 = lin_root(rs[0]), lin_root(rs[-1])
    pref = _pref(a / (f1[1] * f2[1]))
    if len(rs) == 1:
        return ["因式分解（完全平方）：%s%s² = 0" % (pref, fstr(f1)),
                "所以 %s = 0，得 x = %s（重根，只需寫一次）。" % (pstr(f1), fmt_frac(rs[0]))]
    return ["因式分解：%s%s%s = 0" % (pref, fstr(f1), fstr(f2)),
            "所以 %s = 0 或 %s = 0" % (pstr(f1), pstr(f2)),
            "得 x = %s 或 x = %s。" % (fmt_frac(rs[0]), fmt_frac(rs[1]))]


def _roots_str(P):
    a, b, c = quad_coeffs(P)
    return fmt_roots(solve_quadratic(a, b, c)[1])


# ----------------------------------------------------------------------------
# answer parsing and checking
# ----------------------------------------------------------------------------
_NOSOL = {"無解", "无解", "無實數解", "无实数解", "無實根", "无实根", "nosolution", "空集合", "∅"}
_NUMRE = re.compile(r"\d+(?:\.\d+)?|\.\d+")


def _norm(s):
    s = unicodedata.normalize("NFKC", s).strip().lower()
    for a, b in (("−", "-"), ("–", "-"), ("—", "-"), ("×", "*"), ("·", "*"), ("÷", "/"),
                 ("+/-", "±"), ("sqrt", "√"), ("。", ""), ("或", ","), ("和", ","),
                 ("及", ","), ("、", ","), (";", ","), ("and", ",")):
        s = s.replace(a, b)
    s = re.sub(r"\s+", "", s)
    s = s.replace("{", "").replace("}", "")
    s = re.sub(r"x\d*=", "", s)
    return s.strip(",")


class _Parser(object):
    def __init__(self, t):
        self.t = t
        self.i = 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else ""

    def expr(self):
        c = self.peek()
        if c in ("+", "-", "±"):
            self.i += 1
            first = self.term()
            if c == "-":
                vals = [-x for x in first]
            elif c == "+":
                vals = first
            else:
                vals = first + [-x for x in first]
        else:
            vals = self.term()
        while self.peek() in ("+", "-", "±"):
            op = self.peek()
            self.i += 1
            t = self.term()
            new = []
            for x in vals:
                for y in t:
                    if op == "+":
                        new.append(x + y)
                    elif op == "-":
                        new.append(x - y)
                    else:
                        new.append(x + y)
                        new.append(x - y)
            vals = new
            if len(vals) > 8:
                raise ParseError("too many values")
        return vals

    def term(self):
        vals = self.factor()
        while True:
            c = self.peek()
            if c in ("*", "/"):
                self.i += 1
                op = c
                f = self.factor()
            elif c and (c.isdigit() or c in (".", "√", "(")):
                op = "*"
                f = self.factor()
            else:
                break
            vals = [(x * y if op == "*" else x / y) for x in vals for y in f]
        return vals

    def factor(self):
        c = self.peek()
        if c in ("+", "-"):
            self.i += 1
            v = self.factor()
            return [-x for x in v] if c == "-" else v
        if c == "±":
            self.i += 1
            v = self.factor()
            return v + [-x for x in v]
        return self.atom()

    def atom(self):
        c = self.peek()
        if c == "√":
            self.i += 1
            out = []
            for x in self.atom():
                if x.b != 0:
                    raise ParseError("nested radical")
                out.append(sqrt_frac(x.a))
            return out
        if c == "(":
            self.i += 1
            v = self.expr()
            if self.peek() != ")":
                raise ParseError("missing )")
            self.i += 1
            return v
        m = _NUMRE.match(self.t, self.i)
        if not m:
            raise ParseError("bad token")
        self.i = m.end()
        return [Q2(F(m.group(0)))]


def _parse_values(t):
    if not t or len(t) > 120:
        raise ParseError("empty or too long")
    p = _Parser(t)
    v = p.expr()
    if p.i != len(t):
        raise ParseError("trailing text")
    return v


def parse_root_set(s):
    """frozenset of Q2; empty frozenset means 無解."""
    if not isinstance(s, str):
        raise ParseError("not text")
    t = _norm(s)
    if t in _NOSOL:
        return frozenset()
    if not t:
        raise ParseError("empty")
    out = set()
    for piece in t.split(","):
        out.update(_parse_values(piece))
    return frozenset(out)


def parse_number(s):
    if isinstance(s, (int, F)) and not isinstance(s, bool):
        return Q2(F(s))
    if not isinstance(s, str):
        raise ParseError("not text")
    t = re.sub(r"^[a-z]\d*=", "", _norm(s))
    vals = set(_parse_values(t))
    if len(vals) != 1:
        raise ParseError("need exactly one number")
    return next(iter(vals))


def _to_yn(s):
    if not isinstance(s, str):
        return None
    t = unicodedata.normalize("NFKC", s).strip().lower()
    if t in ("是", "yes", "y", "true", "對", "对"):
        return "是"
    if t in ("否", "no", "n", "false", "錯", "错"):
        return "否"
    return None


def _check_part(mode, student, correct):
    try:
        if mode == "yes_no":
            s = _to_yn(student)
            return s is not None and s == _to_yn(correct)
        if mode == "root_set":
            return parse_root_set(student) == parse_root_set(correct)
        if mode == "number":
            return parse_number(student) == parse_number(correct)
    except (ParseError, ValueError, ZeroDivisionError):
        return False
    return False


# ----------------------------------------------------------------------------
# random helpers and part builders
# ----------------------------------------------------------------------------
def ri(r, lo, hi, nz=False, ex=()):
    for _ in range(2000):
        v = r.randint(lo, hi)
        if (nz and v == 0) or v in ex:
            continue
        return v
    raise RuntimeError("range exhausted")


def sgn(r):
    return r.choice((1, -1))


def mk(text, L, R=None, pre=()):
    return {"text": text, "P": psub(L, R if R is not None else [0]), "pre": list(pre)}


def _P_rs(item):
    return {"mode": "root_set", "text": item["text"], "answer": _roots_str(item["P"]),
            "steps": list(item["pre"]) + factor_lines(item["P"])}


def _P_yn(text, truth, steps):
    return {"mode": "yes_no", "text": text, "answer": "是" if truth else "否", "steps": list(steps)}


def _P_num(text, val, steps):
    return {"mode": "number", "text": text, "answer": fmt_frac(val), "steps": list(steps)}


_ZP = ["因為兩個式子相乘等於 0，所以其中至少有一個等於 0。"]
_SOLVE = "解下列各一元二次方程式。"


# ----------------------------------------------------------------------------
# equation item makers (all answers derived from the expanded polynomial)
# ----------------------------------------------------------------------------
def it_x_factor(r):
    G = lin(ri(r, 2, 5) * sgn(r), ri(r, 1, 9) * sgn(r))
    return mk("x" + fstr(G) + " = 0", pmul([0, 1], G), None, _ZP)


def it_two_nonmonic(r):
    while True:
        a, c = ri(r, 2, 5) * sgn(r), ri(r, 2, 5) * sgn(r)
        b, d = ri(r, 1, 9) * sgn(r), ri(r, 1, 9) * sgn(r)
        if F(-b, a) != F(-d, c):
            break
    G1, G2 = lin(a, b), lin(c, d)
    return mk(prodstr([G1, G2]) + " = 0", pmul(G1, G2), None, _ZP)


def it_frac_lead(r, rearr=False):
    while True:
        c = F(ri(r, 1, 5) * sgn(r), ri(r, 2, 6))
        if c.denominator > 1:
            break
    s = F(ri(r, -9, 9, True), r.choice((1, 1, 2, 3)))
    P = [0, -c * s, c]
    if not rearr:
        return mk(pstr(P) + " = 0", P, None, ["提出公因式 x。"])
    L, R = [0, 0, c], [0, c * s]
    return mk(pstr(L) + " = " + pstr(R), L, R, ["移項使右邊為 0：%s = 0，再提出公因式 x。" % pstr(P)])


def it_frac_lin(r, k=1):
    while True:
        co = F(ri(r, 1, 5) * sgn(r), ri(r, 2, 6))
        cn = F(ri(r, 1, 9) * sgn(r), r.choice((1, 2, 3, 4, 5)))
        if co.denominator > 1 or cn.denominator > 1:
            break
    G = pn([cn, co])
    return mk(prodstr([[0, 1], G], k) + " = 0", pscale(pmul([0, 1], G), k), None, _ZP)


def it_common(r, sign=1, integral=None):
    while True:
        Fc = lin(r.choice((1, 1, 2, 3)), ri(r, -9, 9, True))
        G1 = lin(ri(r, -4, 4, True), ri(r, -9, 9, True))
        G2 = lin(ri(r, -4, 4, True), ri(r, -9, 9, True))
        H = padd(G1, pscale(G2, sign))
        if len(H) != 2:
            continue
        rt = -H[0] / H[1]
        if rt == -Fc[0] / Fc[1]:
            continue
        if integral is True and (rt.denominator != 1 or (-Fc[0] / Fc[1]).denominator != 1):
            continue
        if integral is False and rt.denominator == 1:
            continue
        break
    op = "+" if sign > 0 else "-"
    text = "%s%s %s %s%s = 0" % (fstr(Fc), fstr(G1), op, fstr(Fc), fstr(G2))
    L = padd(pmul(Fc, G1), pscale(pmul(Fc, G2), sign))
    pre = ["提出公因式 %s：%s[%s %s %s] = 0" % (fstr(Fc), fstr(Fc), fstr(G1), op, fstr(G2)),
           "化簡括號內：%s%s = 0" % (fstr(Fc), fstr(H))]
    return mk(text, L, None, pre)


def it_equal_products(r):
    while True:
        Fc = lin(r.choice((1, 1, 2, 3)), ri(r, -9, 9, True))
        G1 = lin(ri(r, -4, 4, True), ri(r, -9, 9, True))
        G2 = lin(ri(r, -4, 4, True), ri(r, -9, 9, True))
        H = psub(G1, G2)
        if len(H) == 2 and -H[0] / H[1] != -Fc[0] / Fc[1]:
            break
    rhs = fstr(G2) + fstr(Fc) if r.random() < 0.5 else fstr(Fc) + fstr(G2)
    text = "%s%s = %s" % (fstr(Fc), fstr(G1), rhs)
    pre = ["不可兩邊同除以 %s（會漏掉 %s = 0 的解），要移項。" % (fstr(Fc), pstr(Fc)),
           "移項並提出公因式：%s[%s - %s] = 0" % (fstr(Fc), fstr(G1), fstr(G2)),
           "化簡括號內：%s%s = 0" % (fstr(Fc), fstr(H))]
    return mk(text, pmul(Fc, G1), pmul(Fc, G2), pre)


def it_rearr_common(r, kind):
    while True:
        if kind == "prod":
            Fc = pn([0, 1]) if r.random() < 0.5 else lin(r.choice((1, 1, 2, 3)), ri(r, -8, 8, True))
            A = lin(ri(r, 1, 4) * sgn(r), ri(r, -9, 9, True))
            lhs = fstr(Fc) + fstr(A)
        else:
            A = lin(ri(r, 1, 4), ri(r, -9, 9, True))
            Fc = A
            lhs = fstr(A) + "²"
        c = ri(r, -9, 9, True)
        H = psub(A, [c])
        if len(H) == 2 and -H[0] / H[1] != -Fc[0] / Fc[1]:
            break
    text = lhs + " = " + prodstr([Fc], c)
    pre = ["不可直接約去 %s，應移項後提出公因式：%s[%s - %s] = 0" % (fstr(Fc), fstr(Fc), fstr(A), fp(c)),
           "化簡括號內：%s%s = 0" % (fstr(Fc), fstr(H))]
    return mk(text, pmul(Fc, A), pscale(Fc, c), pre)


def _rearranged(r, P):
    c0, c1, c2 = P
    mode = r.randrange(3)
    if mode == 0:
        L, R = [0, c1, c2], [-c0]
    elif mode == 1:
        L, R = [0, 0, c2], [-c0, -c1]
    else:
        L, R = [c0, 0, c2], [0, -c1]
    return mk(pstr(L) + " = " + pstr(R), L, R, ["移項整理成右邊為 0：%s = 0" % pstr(P)])


def it_monic_rearr(r):
    x1 = ri(r, -9, 9, True)
    x2 = ri(r, -9, 9, True, ex=(x1,))
    return _rearranged(r, pmul(lin(1, -x1), lin(1, -x2)))


def it_nonmonic_rearr(r):
    while True:
        p, rr = ri(r, 1, 4), ri(r, 1, 4)
        q, s = ri(r, -9, 9, True), ri(r, -9, 9, True)
        if p * rr >= 2 and F(q, p) != F(s, rr):
            break
    return _rearranged(r, pmul(lin(p, -q), lin(rr, -s)))


def it_neg_lead(r):
    while True:
        p, rr = ri(r, 1, 3), ri(r, 1, 3)
        q, s = ri(r, -9, 9, True), ri(r, -9, 9, True)
        if F(q, p) != F(s, rr):
            break
    P = pscale(pmul(lin(p, -q), lin(rr, -s)), -1)
    return mk(pstr(P) + " = 0", P, None, ["兩邊同乘 -1，使二次項係數為正：%s = 0" % pstr(pscale(P, -1))])


def it_common_num(r):
    k = r.choice((2, 3, 4, 5, 6))
    x1 = ri(r, -9, 9, True)
    x2 = ri(r, -9, 9, True, ex=(x1,))
    P0 = pmul(lin(1, -x1), lin(1, -x2))
    P = pscale(P0, k)
    return mk(pstr(P) + " = 0", P, None, ["每一項都有公因數 %d，兩邊同除以 %d：%s = 0" % (k, k, pstr(P0))])


def it_diff_sq(r, c, rho):
    P = pscale(psub([0, 0, 1], [F(rho) ** 2]), c)
    return mk(pstr(P) + " = 0", P, None, ["左式是平方差：a² - b² = (a + b)(a - b)，也可先把係數化簡。"])


def it_repeated(r, c, rho):
    P = pscale(pmul(lin(1, -F(rho)), lin(1, -F(rho))), c)
    return mk(pstr(P) + " = 0", P, None, ["左式是完全平方式。"])


def it_expand_nonzero(r, nonmonic):
    while True:
        if nonmonic:
            p1, p2 = ri(r, 1, 3), ri(r, 1, 3)
            if p1 * p2 == 1:
                continue
        else:
            p1 = p2 = 1
        q, s, u = ri(r, -8, 8, True), ri(r, -8, 8, True), ri(r, -6, 6)
        K = (p1 * u + q) * (p2 * u + s)
        if K == 0:
            continue
        G1, G2 = lin(p1, q), lin(p2, s)
        P = psub(pmul(G1, G2), [K])
        if discriminant(*quad_coeffs(P)) > 0:
            break
    L = pmul(G1, G2)
    pre = ["右邊不是 0，不能直接令兩個因式各等於 %d。" % K, "先展開左式：%s = %d" % (pstr(L), K),
           "移項使右邊為 0：%s = 0" % pstr(P)]
    return mk(prodstr([G1, G2]) + " = %d" % K, L, [K], pre)


def it_pull_x(r):
    a = ri(r, 2, 6) * sgn(r)
    s = ri(r, -8, 8, True)
    P = [0, -a * s, a]
    return mk(pstr(P) + " = 0", P, None, ["提出公因式 x：x(%s) = 0" % pstr([-a * s, a])])


def it_monic_plain(r):
    x1 = ri(r, -9, 9, True)
    x2 = ri(r, -9, 9, True, ex=(x1,))
    P = pmul(lin(1, -x1), lin(1, -x2))
    return mk(pstr(P) + " = 0", P, None, ["找兩數，乘積為 %d、和為 %d。" % (x1 * x2, x1 + x2)])


# ----------------------------------------------------------------------------
# classification items
# ----------------------------------------------------------------------------
def _class_item(r, kind):
    R = None
    if kind == "linear":
        while True:
            a, c = ri(r, -6, 6, True), ri(r, -6, 6, True)
            if a != c:
                break
        L, R = [ri(r, -9, 9), a], [ri(r, -9, 9), c]
        text = pstr(L) + " = " + pstr(R)
    elif kind == "quad":
        L, R = [ri(r, -9, 9), ri(r, -6, 6), ri(r, 1, 4) * sgn(r)], [ri(r, -9, 9)]
        text = pstr(L) + " = " + pstr(R)
    elif kind == "fracquad":
        while True:
            co = F(ri(r, 1, 3) * sgn(r), ri(r, 2, 4))
            if co.denominator > 1:
                break
        L, R = [0, ri(r, -6, 6, True), co], [ri(r, -9, 9, True)]
        text = pstr(L) + " = " + pstr(R)
    elif kind == "fact":
        G1, G2 = lin(ri(r, 1, 3) * sgn(r), ri(r, -9, 9, True)), lin(ri(r, 1, 3), ri(r, -9, 9, True))
        L, R = pmul(G1, G2), [0]
        text = prodstr([G1, G2]) + " = 0"
    elif kind == "prod":
        G1, G2 = lin(1, ri(r, -8, 8, True)), lin(1, ri(r, -8, 8, True))
        L, R = pmul(G1, G2), [ri(r, -9, 9, True)]
        text = prodstr([G1, G2]) + " = " + pstr(R)
    elif kind == "cancel":
        if r.random() < 0.5:
            while True:
                a, b = ri(r, -8, 8, True), ri(r, -8, 8, True)
                if a != b:
                    break
            G1, G2 = lin(1, a), lin(1, -b)
            L, R = pmul(G1, G2), [ri(r, -9, 9), 0, 1]
            text = prodstr([G1, G2]) + " = " + pstr(R)
        else:
            m = ri(r, 2, 4)
            L, R = [ri(r, -9, 9), ri(r, -6, 6, True), m], [ri(r, -9, 9), 0, m]
            text = pstr(L) + " = " + pstr(R)
    else:  # noeq
        if r.random() < 0.5:
            L = [ri(r, -9, 9), ri(r, -6, 6, True), ri(r, 1, 4) * sgn(r)]
            text = pstr(L)
        else:
            G1, G2 = lin(1, ri(r, -8, 8, True)), lin(ri(r, 1, 3), ri(r, -8, 8, True))
            L = pmul(G1, G2)
            text = prodstr([G1, G2])
    return text, L, R


def _class_truth(L, R):
    return R is not None and len(psub(L, R)) == 3


def _class_steps(L, R):
    if R is None:
        return ["這個式子沒有等號，不是方程式，所以不是一元二次方程式。"]
    P = psub(L, R)
    s = ["移項整理：%s = 0" % pstr(P)]
    if len(P) == 3:
        s.append("最高次項是二次，且 x² 的係數 %s 不為 0，所以是一元二次方程式。" % fmt_frac(P[2]))
    else:
        s.append("x² 項整理後消失，變成一次方程式，所以不是一元二次方程式。")
    return s


def _class_parts(r, kinds):
    parts = []
    for kd in kinds:
        text, L, R = _class_item(r, kd)
        parts.append(_P_yn(text, _class_truth(L, R), _class_steps(L, R)))
    return parts


_CLS = "判斷下列各式是否為一元二次方程式。"


def gen1(r):
    kinds = ["linear", "quad", "fact", "cancel", "noeq"]
    r.shuffle(kinds)
    return {"lead": _CLS, "parts": _class_parts(r, kinds)}


def gen28(r):
    kinds = ["noeq", "fracquad", "prod", "cancel"]
    r.shuffle(kinds)
    return {"lead": _CLS, "parts": _class_parts(r, kinds)}


def gen23(r):
    kind = "noeq" if r.random() < 0.75 else r.choice(("quad", "fact"))
    return {"lead": _CLS, "parts": _class_parts(r, [kind])}


# ----------------------------------------------------------------------------
# substitution items
# ----------------------------------------------------------------------------
def _eq_layout(r, x1, x2):
    P = pmul(lin(1, -x1), lin(1, -x2))
    mode = r.randrange(4)
    if mode == 0:
        L, R = P, [0]
    else:
        c0, c1, c2 = P
        if mode == 1:
            L, R = [0, c1, c2], [-c0]
        elif mode == 2:
            L, R = [0, 0, c2], [-c0, -c1]
        else:
            L, R = [c0, 0, c2], [0, -c1]
    return pstr(L) + " = " + pstr(R), pn(L), pn(R)


def _subst_line(L, R, v):
    lv, rv = peval(L, v), peval(R, v)
    return "x = %s 代入：左式 = %s，右式 = %s，%s" % (
        fmt_frac(v), fmt_frac(lv), fmt_frac(rv), "兩邊相等，所以是解。" if lv == rv else "兩邊不相等，所以不是解。")


def _two_roots(r, lo=-8, hi=8):
    x1 = ri(r, lo, hi, True)
    return x1, ri(r, lo, hi, True, ex=(x1,))


_SUB = "把數值代入方程式，判斷它是不是方程式的解。"


def gen2(r):
    truths = [True, False]
    r.shuffle(truths)
    parts = []
    for t in truths:
        x1, x2 = _two_roots(r)
        text, L, R = _eq_layout(r, x1, x2)
        v = r.choice((x1, x2)) if t else ri(r, -9, 9, ex=(x1, x2))
        parts.append(_P_yn("x=%d 是方程式 %s 的解嗎？" % (v, text), t, [_subst_line(L, R, v)]))
    return {"lead": _SUB, "parts": parts}


def gen3(r):
    t1 = r.random() < 0.5
    x1, x2 = _two_roots(r)
    text, L, R = _eq_layout(r, x1, x2)
    v = r.choice((x1, x2)) if t1 else ri(r, -9, 9, ex=(x1, x2))
    parts = [_P_yn("x=%d 是方程式 %s 的解嗎？" % (v, text), t1, [_subst_line(L, R, v)])]
    t2 = r.random() < 0.5
    y1, y2 = _two_roots(r)
    text2, L2, R2 = _eq_layout(r, y1, y2)
    if t2:
        pair = [y1, y2]
    else:
        pair = [r.choice((y1, y2)), ri(r, -9, 9, ex=(y1, y2))]
    r.shuffle(pair)
    steps = [_subst_line(L2, R2, a) for a in pair]
    steps.append("兩個數都是解才答「是」。")
    parts.append(_P_yn("x=%d 與 x=%d 都是方程式 %s 的解嗎？" % (pair[0], pair[1], text2), t2, steps))
    return {"lead": _SUB, "parts": parts}


def gen24(r):
    t = r.random() < 0.5
    x1 = ri(r, -9, -1)
    x2 = ri(r, -8, 8, True, ex=(x1,))
    text, L, R = _eq_layout(r, x1, x2)
    v = x1 if t else ri(r, -9, -1, ex=(x1, x2))
    return {"lead": _SUB, "parts": [_P_yn("x=%d 是方程式 %s 的解嗎？" % (v, text), t, [_subst_line(L, R, v)])]}


# ----------------------------------------------------------------------------
# concept checks
# ----------------------------------------------------------------------------
def gen25(r):
    a, c = ri(r, 1, 4), ri(r, 1, 4)
    b, d = ri(r, -9, 9, True), ri(r, -9, 9, True)
    u, w = F(-b, a), F(-d, c)
    if r.random() < 0.5:
        truth, pair = True, [u, w]
        r.shuffle(pair)
    else:
        truth = False
        cands = [(-u, w), (u, -w), (-u, -w), (u + 1, w), (F(b), F(d))]
        cands = [cd for cd in cands if {cd[0], cd[1]} != {u, w}]
        pair = list(r.choice(cands))
    G1, G2 = lin(a, b), lin(c, d)
    text = "方程式 %s = 0 的解是 x=%s 或 x=%s，這個說法正確嗎？" % (prodstr([G1, G2]), fmt_frac(pair[0]), fmt_frac(pair[1]))
    steps = ["乘積為 0，所以 %s = 0 或 %s = 0。" % (pstr(G1), pstr(G2)),
             "解得 x = %s 或 x = %s。" % (fmt_frac(u), fmt_frac(w)),
             "題目說的解%s這兩個值，所以說法%s。" % ("就是" if truth else "不是", "正確" if truth else "不正確")]
    return {"lead": "判斷下列說法。", "parts": [_P_yn(text, truth, steps)]}


def _cancel_case(r):
    while True:
        p = r.choice((0, 0, ri(r, -6, 6, True)))
        a, b = ri(r, -7, 7, True), ri(r, -7, 7, True)
        if a + b != p:
            return p, a, b


def gen26(r):
    if r.random() < 0.6:
        p, a, b = _cancel_case(r)
        Fc = lin(1, -p)
        eq = fstr(Fc) + fstr(lin(1, -a)) + " = " + prodstr([Fc], b)
        div, truth = pstr(Fc), True
        steps = ["%s = 0 時 x = %d，代入原方程式兩邊都是 0，所以 x = %d 是解。" % (div, p, p),
                 "同除以 %s 之後只剩 %s = %d，x = %d 這個解就消失了，會遺失解。" % (div, pstr(lin(1, -a)), b, a + b),
                 "正確做法：移項後提出公因式。"]
    else:
        k, a, c = ri(r, 2, 6), ri(r, -6, 6, True), ri(r, -9, 9, True)
        L, R = [0, -k * a, k], [k * c]
        eq = pstr(L) + " = " + pstr(R)
        div, truth = str(k), False
        steps = ["%d 是不為 0 的常數，兩邊同除以它不會改變解，所以不會遺失解。" % k]
    text = "解方程式 %s，若將等號兩邊同除以 %s，是否會遺失原方程式的解？" % (eq, div)
    return {"lead": "判斷下列做法。", "parts": [_P_yn(text, truth, steps)]}


def gen27(r):
    K = 0 if r.random() < 0.5 else ri(r, -12, 12, True)
    truth = K == 0
    if truth:
        steps = ["乘積為 0，表示至少有一個因數是 0，所以「A = 0 或 B = 0」一定成立。"]
    else:
        steps = ["乘積是 %d，不是 0。例如 A = 1、B = %d，兩數都不是 0。" % (K, K), "所以不一定成立。"]
    text = "若兩個數 A、B 的乘積 A × B = %d，則「A = 0 或 B = 0」是否一定成立？" % K
    return {"lead": "判斷下列說法。", "parts": [_P_yn(text, truth, steps)]}


# ----------------------------------------------------------------------------
# thinking / challenge items
# ----------------------------------------------------------------------------
def gen11(r):
    p, a, b = _cancel_case(r)
    Fc = lin(1, -p)
    A = lin(1, -a)
    L, R = pmul(Fc, A), pscale(Fc, b)
    P = psub(L, R)
    eq = fstr(Fc) + fstr(A) + " = " + prodstr([Fc], b)
    text = ("小明解方程式 %s 的過程如下：\n    兩邊同除以 %s，得 %s = %d，所以 x = %d。\n請問小明的解法正確嗎？"
            % (eq, pstr(Fc), pstr(A), b, a + b))
    steps = ["小明約去 %s 時，沒有考慮 %s = 0（也就是 x = %d）的情形，所以不正確。" % (pstr(Fc), pstr(Fc), p),
             "檢查 x = %d：左式 = %s，右式 = %s，兩邊相等，所以 x = %d 也是解，卻被漏掉。"
             % (p, fmt_frac(peval(L, p)), fmt_frac(peval(R, p)), p),
             "正確做法是移項後提出公因式："] + factor_lines(P)
    return {"lead": "閱讀下面的解法並判斷。", "parts": [_P_yn(text, False, steps)]}


def gen18(r):
    while True:
        a, b, u = ri(r, -6, 6, True), ri(r, -6, 6, True), ri(r, -7, 7)
        K = (u - a) * (u - b)
        if a == b or K == 0 or abs(K) > 40 or u == a + b - u:
            continue
        A, B = a + K, b + K
        if {A, B} != {u, a + b - u}:
            break
    G1, G2 = lin(1, -a), lin(1, -b)
    L = pmul(G1, G2)
    P = psub(L, [K])
    eq = prodstr([G1, G2]) + " = %d" % K
    text = ("小明解方程式 %s 的過程如下：\n    因為乘積是 %d，所以 %s = %d 或 %s = %d，\n    得 x = %d 或 x = %d。\n請問小明的做法正確嗎？"
            % (eq, K, pstr(G1), K, pstr(G2), K, A, B))
    v = A if A not in (u, a + b - u) else B
    steps = ["乘積等於 0 才能說某個因式等於 0；這裡乘積是 %d，不是 0，所以不能這樣拆開。" % K,
             "反例：代入 x = %d，左式 = %s，但右式 = %d，兩邊不相等。" % (v, fmt_frac(peval(L, v)), K),
             "正確做法：展開並移項成 %s = 0，再因式分解：" % pstr(P)] + factor_lines(P)
    return {"lead": "閱讀下面的解法並判斷。", "parts": [_P_yn(text, False, steps)]}


def gen31(r):
    h, k = ri(r, -8, 8, True), ri(r, 2, 9)
    K = k * k
    G = lin(1, -h)
    P = psub(pmul(G, G), [K])
    good = [lin(1, -(h + k)), lin(1, -(h - k))]
    kind = r.randrange(3)
    if kind == 0:
        bad = [lin(1, -(h + K)), lin(1, -(h - K))]
    elif kind == 1:
        bad = [lin(1, -k), lin(1, k)]
    else:
        bad = [lin(1, h - k), lin(1, h + k)]
    good_first = r.random() < 0.5
    sols = [good, bad] if good_first else [bad, good]
    names = ["甲", "乙"]
    lines = []
    for nm, fs in zip(names, sols):
        rts = [-f[0] / f[1] for f in fs]
        lines.append("%s：移項得 %s² - %d = 0，因式分解得 %s = 0，所以 x = %s 或 x = %s。"
                     % (nm, fstr(G), K, prodstr(fs), fmt_frac(rts[0]), fmt_frac(rts[1])))
    stem = ["解方程式 %s² = %d，兩位同學的解法如下：" % (fstr(G), K)] + lines
    gp = "%s - %d" % (pstr(G), k)
    gm = "%s + %d" % (pstr(G), k)
    bad_prod = pmul(bad[0], bad[1])
    st = []
    for nm, fs in zip(names, sols):
        if fs is good:
            st.append(["%s的因式分解正確：%s² - %d² = (%s)(%s) = %s，兩個因式各等於 0 即得解。"
                       % (nm, fstr(G), k, gp, gm, prodstr(good))])
        else:
            st.append(["%s第一個錯誤在因式分解這一步：%s 展開是 %s，但 %s² - %d 展開是 %s，兩者不相等。"
                       % (nm, prodstr(bad), pstr(bad_prod), fstr(G), K, pstr(P)),
                       "正確的因式分解是 %s，所以%s得到的解是錯的。" % (prodstr(good), nm)])
    parts = [_P_yn("甲的解法正確嗎？", sols[0] is good, st[0]),
             _P_yn("乙的解法正確嗎？", sols[1] is good, st[1]),
             {"mode": "root_set", "text": "此方程式的所有實數解是什麼？", "answer": _roots_str(P),
              "steps": ["正確解法：" + prodstr(good) + " = 0，得 x = %d 或 x = %d。" % (h + k, h - k)]}]
    return {"lead": "閱讀兩位同學的解法並回答問題。", "stem": stem, "parts": parts}


# ----------------------------------------------------------------------------
# solve-form operations
# ----------------------------------------------------------------------------
def gen4(r):
    return {"lead": _SOLVE, "parts": [_P_rs(it_x_factor(r)), _P_rs(it_two_nonmonic(r))]}


def gen5(r):
    return {"lead": _SOLVE, "parts": [_P_rs(it_frac_lead(r, False)), _P_rs(it_frac_lead(r, True))]}


def gen6(r):
    return {"lead": _SOLVE, "parts": [_P_rs(it_frac_lin(r, 1)), _P_rs(it_frac_lin(r, r.choice((2, 3, -2, -3))))]}


def gen7(r):
    return {"lead": _SOLVE, "parts": [_P_rs(it_common(r, 1, None))]}


def gen8(r):
    return {"lead": _SOLVE, "parts": [_P_rs(it_common(r, sgn(r), True)), _P_rs(it_common(r, sgn(r), False))]}


def gen9(r):
    return {"lead": _SOLVE, "parts": [_P_rs(it_equal_products(r))]}


def gen10(r):
    return {"lead": _SOLVE, "parts": [_P_rs(it_rearr_common(r, "prod")), _P_rs(it_rearr_common(r, "square"))]}


def gen12(r):
    return {"lead": _SOLVE, "parts": [_P_rs(it_monic_rearr(r)), _P_rs(it_nonmonic_rearr(r))]}


def gen13(r):
    return {"lead": _SOLVE, "parts": [_P_rs(it_neg_lead(r)), _P_rs(it_common_num(r))]}


def gen14(r):
    p = ri(r, 2, 4)
    return {"lead": _SOLVE, "parts": [
        _P_rs(it_diff_sq(r, F(1, ri(r, 2, 5)), ri(r, 2, 9))),
        _P_rs(it_repeated(r, F(1, ri(r, 2, 4)), ri(r, -6, 6, True))),
        _P_rs(it_repeated(r, p * p, F(ri(r, -7, 7, True), p)))]}


def gen15(r):
    while True:
        rho = F(ri(r, 1, 9), ri(r, 2, 6))
        if rho.denominator > 1:
            break
    while True:
        rho2 = F(ri(r, -9, 9, True), r.choice((2, 3, 4)))
        if rho2.denominator > 1:
            break
    return {"lead": _SOLVE, "parts": [_P_rs(it_diff_sq(r, 1, rho)), _P_rs(it_repeated(r, 1, rho2))]}


def gen16(r):
    return {"lead": _SOLVE, "parts": [_P_rs(it_expand_nonzero(r, False))]}


def gen17(r):
    return {"lead": _SOLVE, "parts": [_P_rs(it_expand_nonzero(r, True))]}


def gen29(r):
    items = [it_pull_x(r), it_common(r, sgn(r), None), it_rearr_common(r, "prod"), it_monic_plain(r),
             it_repeated(r, 1, ri(r, -9, 9, True)) if r.random() < 0.5 else it_repeated(r, 4, F(ri(r, -5, 5, True), 2)),
             it_expand_nonzero(r, True)]
    return {"lead": _SOLVE, "parts": [_P_rs(i) for i in items]}


# ----------------------------------------------------------------------------
# parameter / known-root operations
# ----------------------------------------------------------------------------
def _param_case(r, ask_k, rational_other, a_choices):
    for _ in range(5000):
        a = r.choice(a_choices)
        rt = ri(r, -6, 6, True)
        s = F(ri(r, -9, 9, True), a) if rational_other else F(ri(r, -6, 6, True))
        if s == rt or (rational_other and s.denominator == 1):
            continue
        b, c = -a * (rt + s), a * rt * s
        if b.denominator != 1 or c.denominator != 1:
            continue
        b, c = int(b), int(c)
        if ask_k:
            p, k = ri(r, -3, 3, True), ri(r, -9, 9, True)
            q = b - p * k
            if abs(q) > 60:
                continue
        else:
            p, q, k = 1, 0, b
            if abs(k) > 30:
                continue
        return {"a": a, "rt": rt, "s": s, "b": b, "c": c, "p": p, "q": q, "k": k}
    raise RuntimeError("no parameter case")


def _param_eq(cs):
    a, p, q, c = cs["a"], cs["p"], cs["q"], cs["c"]
    if (p, q) == (1, 0):
        mid = " + kx"
    else:
        pk = "k" if p == 1 else ("-k" if p == -1 else "%dk" % p)
        qt = "" if q == 0 else (" + %d" % q if q > 0 else " - %d" % -q)
        mid = " + (%s%s)x" % (pk, qt)
    return pstr([0, 0, a]) + mid + (" + %d" % c if c > 0 else " - %d" % -c) + " = 0"


def _param_steps(cs):
    a, rt, s, b, c, p, q, k = (cs[x] for x in ("a", "rt", "s", "b", "c", "p", "q", "k"))
    const0 = a * rt * rt + q * rt + c
    st = ["因為 x = %d 是根，把 x = %d 代入方程式，左式要等於 0。" % (rt, rt),
          "整理得 %sk + %s = 0，所以 k = %d。" % (fp(p * rt), fp(const0), k),
          "代回 k：方程式為 %s = 0" % pstr([c, b, a])]
    st += factor_lines([c, b, a])
    st.append("已知一根是 %d，所以另一個根是 x = %s。" % (rt, fmt_frac(s)))
    return st


def _P_rs_manual(text, roots, steps):
    return {"mode": "root_set", "text": text, "answer": fmt_roots([Q2(x) for x in roots]), "steps": list(steps)}


def _param_gen(r, ask_k, rational_other, a_choices):
    cs = _param_case(r, ask_k, rational_other, a_choices)
    eq = _param_eq(cs)
    kdesc = "整數" if ask_k else "常數"
    stem = ["已知 x = %d 是方程式 %s 的一個根，其中 k 為%s。" % (cs["rt"], eq, kdesc)]
    steps = _param_steps(cs)
    other = _P_rs_manual("求此方程式的另一個根。", {cs["s"]}, steps)
    if ask_k:
        return {"lead": "根據下列條件回答問題。", "stem": stem,
                "parts": [_P_num("求 k 的值。", F(cs["k"]), steps[:3]), other]}
    return {"lead": "根據下列條件回答問題。", "stem": stem, "parts": [other]}


def gen19(r):
    return _param_gen(r, False, False, (1, 1, 2, 3))


def gen20(r):
    return _param_gen(r, True, False, (1, 1, 2, 3))


def gen30(r):
    return _param_gen(r, True, True, (2, 3, 4))


def _vieta(r, m_choices, allow_half):
    while True:
        m = r.choice(m_choices)
        x1 = ri(r, -6, 6, True)
        if allow_half and m % 2 == 0 and r.random() < 0.5:
            x2 = F(2 * ri(r, -5, 4) + 1, 2)
        else:
            x2 = F(ri(r, -6, 6, True))
        if x1 != x2 and x1 + x2 != 0 and x2 != 0:
            break
    a, b = -m * (x1 + x2), m * x1 * x2
    mm = "" if m == 1 else str(m)
    P = pscale(pmul(lin(1, -x1), lin(1, -x2)), m)
    stem = ["已知方程式 %sx² + ax + b = 0 的兩根為 %s 與 %s。" % (mm, fmt_frac(x1), fmt_frac(x2))]
    steps = ["兩根為 %s、%s，所以方程式可寫成 %s(x - %s)(x - %s) = 0。" % (fmt_frac(x1), fmt_frac(x2), fp(m), fp(x1), fp(x2)),
             "展開得 %s = 0，對照 %sx² + ax + b = 0。" % (pstr(P), mm)]
    return {"lead": "根據下列條件回答問題。", "stem": stem,
            "parts": [_P_num("求 a 的值。", a, steps + ["a = %s" % fmt_frac(a)]),
                      _P_num("求 b 的值。", b, steps + ["b = %s" % fmt_frac(b)])]}


def gen21(r):
    return _vieta(r, (2, 3, 4), True)


def gen22(r):
    return _vieta(r, (1,), False)


GEN = {n: globals()["gen%d" % n] for n in range(1, 32)}

_INSTR = {
    "root_set": "作答說明（解）：寫出所有實數解，多個解用逗號隔開，例如「2, -1/2」；兩解為 a+b√c 與 a-b√c 時，可寫成 a±b√c；可用整數、分數或有限小數；重根只寫一次；沒有實數解請寫「無解」。",
    "number": "作答說明（數值）：請填整數、分數或有限小數，例如「-3/2」或「-1.5」。",
    "yes_no": "作答說明（是非）：請選「是」或「否」。",
}


# ----------------------------------------------------------------------------
# envelope
# ----------------------------------------------------------------------------
def _compose(order, seed):
    spec = SPECS[order]
    rng = random.Random("%s|%s|%d" % (DOMAIN_KEY, spec["operation"], seed))
    g = GEN[order](rng)
    parts = g["parts"]
    if [p["mode"] for p in parts] != spec["modes"]:
        raise RuntimeError("mode mismatch in operation %d" % order)
    lines = [g["lead"]] + list(g.get("stem", []))
    for i, p in enumerate(parts, 1):
        lines.append("(%d) %s" % (i, p["text"]))
    seen = []
    for p in parts:
        if p["mode"] not in seen:
            seen.append(p["mode"])
    lines += [_INSTR[m] for m in seen]
    qt = "\n".join(lines)
    fields = []
    for i, p in enumerate(parts, 1):
        f = {"key": "part_%d" % i, "mode": p["mode"], "label": "第 %d 小題" % i}
        if p["mode"] == "yes_no":
            f["choices"] = ["是", "否"]
        fields.append(f)
    ans = {"part_%d" % i: p["answer"] for i, p in enumerate(parts, 1)}
    env = {
        "domain_key": DOMAIN_KEY, "operation": spec["operation"], "domain_operation": spec["operation"],
        "order": order, "seed": seed, "skill_id": spec["skill_id"],
        "source_anchor_id": spec["source_anchor_id"], "source_kind": spec["source_kind"],
        "stage": spec["stage"], "assessment_position": spec["assessment_position"],
        "grading": spec["grading"], "question_text": qt, "question": qt, "fields": fields,
        "answer": dict(ans), "correct_answer": dict(ans),
    }
    sol = ["【解答與說明】"]
    for i, p in enumerate(parts, 1):
        sol.append("(%d) 答案：%s" % (i, p["answer"]))
        sol.extend("    " + s for s in p["steps"])
    return env, "\n".join(sol)


def _sonnet_build(seed, domain_operation):
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an int")
    return _compose(_order_of(domain_operation), seed)[0]


def _sonnet_generate(order, seed):
    return _sonnet_build(seed, _sonnet_OPERATIONS[_order_of(order) - 1])


def solution(envelope):
    """Worked solution of the rebuilt question.  Call only after grading."""
    return _compose(_order_of(envelope["operation"]), envelope["seed"])[1]


def _sonnet_validate(envelope):
    try:
        return envelope == _sonnet_build(envelope["seed"], envelope["operation"])
    except Exception:
        return False


def _sonnet_adapt(envelope):
    if not _sonnet_validate(envelope):
        raise ValueError("envelope does not match its rebuild")
    fields = []
    for f in envelope["fields"]:
        g = dict(f)
        if f["mode"] == "yes_no":
            g["input"] = "buttons"
        elif f["mode"] == "number":
            g["input"] = "text"
            g["checker"] = "rational_checker"
            g["match"] = "numeric_equivalence"
        else:
            g["input"] = "text"
            g["checker"] = "root_set"
        fields.append(g)
    return {
        "domain_key": envelope["domain_key"], "operation": envelope["operation"],
        "skill_id": envelope["skill_id"], "source_anchor_id": envelope["source_anchor_id"],
        "stage": envelope["stage"], "grading": envelope["grading"],
        "question_text": envelope["question_text"], "question": envelope["question"],
        "fields": fields, "answer": dict(envelope["answer"]),
        "correct_answer": dict(envelope["correct_answer"]),
    }


def grade(envelope, response):
    parts = {}
    response = response if isinstance(response, dict) else {}
    for f in envelope["fields"]:
        key = f["key"]
        parts[key] = _check_part(f["mode"], response.get(key), envelope["correct_answer"][key])
    explanation = None
    try:
        ref, sol = _compose(_order_of(envelope["operation"]), envelope["seed"])
        if ref["correct_answer"] == envelope["correct_answer"]:
            explanation = sol
    except Exception:
        explanation = None
    return {"correct": all(parts.values()), "parts": parts, "explanation": explanation}


import json
_RAW_GENERATE=_sonnet_generate
_RAW_OP_LIST=list(_sonnet_OPERATIONS)
_HOST_REFERENCE=solution

# MathB host adapter: original candidate math, existing shared grading contract.
SCOPE=tuple(SCOPE);SKILLS=tuple(SKILLS)
OPERATIONS={op:n for n,op in enumerate(_RAW_OP_LIST,1)}
def mastery_for(order):
    if isinstance(order,int):return next(op for op,n in OPERATIONS.items() if n==order)
    if order in OPERATIONS:return order
    raise ValueError("unknown operation")

def anchor(order):return _RAW_GENERATE(OPERATIONS[mastery_for(order)],0)["source_anchor_id"]
def skill_for(order):return _RAW_GENERATE(OPERATIONS[mastery_for(order)],0)["skill_id"]
def stage(order):return _RAW_GENERATE(OPERATIONS[mastery_for(order)],0)["stage"]
FORMAL={}
for op,n in OPERATIONS.items():
    q=_RAW_GENERATE(n,0)
    FORMAL[op]=dict(order=n,operation=op,source_anchor_id=q["source_anchor_id"],skill_id=q["skill_id"],source_kind=q["source_kind"],stage=q["stage"],assessment_position=q["assessment_position"],grading=q["grading"])

def generate(order,seed):
    op=mastery_for(order);n=OPERATIONS[op];q=_RAW_GENERATE(n,seed);m=FORMAL[op]
    answer={k:str(v) for k,v in q["answer"].items()};parts=[]
    for i,origin in enumerate(q["fields"],1):
        mode=origin["mode"];p=dict(key=origin["key"],label=origin.get("label") or f"({i})",mode=mode)
        if mode=="number":p.update(checker="rational_checker",input_type="number",equivalence_type="numeric_equivalence")
        elif mode=="yes_no":p.update(checker="text_short_checker",input_type="select",equivalence_type="normalized_string",choices=["是","否"])
        elif mode=="root_set":p.update(checker="expression_checker",input_type="math_expression",equivalence_type="algebraic_equivalence",required_form="junior_quadratic_root_set")
        elif mode=="discriminant_class":
            # Single and mixed choice fields display explicit options, not a text box.
            p.update(checker="text_short_checker",input_type="select",equivalence_type="normalized_string",choices=["兩個相異的根","兩根相等","無解"])
        else:p.update(checker="text_short_checker",input_type="text",equivalence_type="normalized_string",required_form="junior_no_solution" if mode=="no_solution" else "")
        p["checker_key"]=p["checker"];parts.append(p)
    text=q["question_text"];ref=_HOST_REFERENCE(q)
    result=dict(question_text=text,question=text,answer=answer,correct_answer=dict(answer),answer_type="multi_part",presentation_mode="multiple_inputs",component_id=m["source_anchor_id"],problem_type_id=op,source_kind=m["stage"],stage=m["stage"],skill_id=m["skill_id"],domain_key=DOMAIN_KEY,source_order=n,assessment_position=m["assessment_position"],grading=m["grading"],variation_available=True,handwriting_allowed=True,reference_visibility="after_grade",reference_solution=ref.splitlines() if isinstance(ref,str) else list(ref),answer_contract=dict(answer_type="multi_part",checker="multi_part_answer_checker",parts=parts,grading=m["grading"],presentation_mode="multiple_inputs"),input_mapping={p["key"]:p["label"] for p in parts})
    if q.get("figure_svg"):
        from core.junior_generated_visual import data_url
        result["image_base64"]=data_url([{"svg":q["figure_svg"]}])
        result["visual_spec"]={"kind":"image","placement":"stem","handwriting_allowed":True}
    return result

def build(*,seed,domain_operation,constraints=None):
    if constraints:raise ValueError("unsupported constraints")
    if domain_operation not in OPERATIONS:raise ValueError("unknown operation")
    seed=random.SystemRandom().getrandbits(32) if seed is None else seed
    q=generate(domain_operation,seed)
    return dict(domain_operation=domain_operation,answer=q["answer"],givens=dict(seed=seed,source_anchor_id=anchor(domain_operation)))

def validate(envelope,**_):
    try:return isinstance(envelope,dict) and build(seed=envelope["givens"]["seed"],domain_operation=envelope["domain_operation"])==envelope
    except (KeyError,ValueError,TypeError,AttributeError):return False

def adapt(matrix,*,domain_operation,**_):
    if not isinstance(matrix,dict) or matrix.get("domain_operation")!=domain_operation or not validate(matrix):raise ValueError("wrong envelope")
    return generate(domain_operation,matrix["givens"]["seed"])

def reviewed_order(row):
    from core.junior_kangxuan_originals import entry_for_junior_reviewed_row
    if (row.source_curriculum,row.source_volume,row.source_chapter,row.source_section)!=SCOPE:return None
    try:
        source=json.loads(row.notes or "{}")["question_anchor"];order=source["source_order"]
        if source["publisher"]=="kangxuan" and source["anchor_id"]==anchor(order) and row.skill_id==skill_for(order) and entry_for_junior_reviewed_row(row):return order
    except (KeyError,ValueError,TypeError,StopIteration):return None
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
