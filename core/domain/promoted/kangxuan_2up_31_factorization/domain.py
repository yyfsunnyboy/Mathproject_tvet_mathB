"""Deterministic generator for junior high 數學2上 3-1 factorization (Gencode V3, candidate_31).

stdlib only; exact int/Fraction algebra; original randomized items; no network.
Public API: SCOPE, SKILLS, OPERATIONS, generate, anchor, skill_for, stage, student_view,
grade, check_part, build/Build, validate, adapt.
"""
import json
import math
import random
import re
from fractions import Fraction

SCOPE = ("junior_high", "數學2上", "3 因式分解", "3-1 利用提公因式與乘法公式做因式分解")
DOMAIN_KEY = "junior_high.kangxuan_2up_31_factorization"
_A = "junior_high_math_jh_2_up_3-1_"

_AF, _PF, _CF, _MF = ("PolynomialFactorAndMultiple", "PolynomialFactorization",
                      "FactorizationByTakingCommonFactors", "FactorizationByMultiplicationFormulas")
_TE, _IC, _CC, _SA, _CH = ("textbook_example", "in_class_practice", "concept_check",
                           "section_assessment", "challenge")
# order: (anchor suffix, skill, source_kind, stage, assessment_position, mode codes)
# codes: Y yes_no, F factorized_expression, N number, M multi_choice, A A_D, E expression
META = {
    4: ("in_class_practice_004_004", _AF, _IC, "advanced", None, "YY"),
    5: ("in_class_practice_005_005", _AF, _IC, "advanced", None, "YYYY"),
    6: ("example_001_006", _PF, _TE, "basic", None, "YF"),
    7: ("in_class_practice_006_007", _PF, _IC, "advanced", None, "YF"),
    8: ("example_002_008", _PF, _TE, "basic", None, "N"),
    9: ("in_class_practice_007_009", _PF, _IC, "advanced", None, "N"),
    10: ("in_class_practice_008_010", _CF, _IC, "advanced", None, "MAA"),
    11: ("example_003_011", _CF, _TE, "basic", None, "FFF"),
    12: ("in_class_practice_009_012", _CF, _IC, "advanced", None, "FFF"),
    13: ("example_004_013", _CF, _TE, "basic", None, "FF"),
    14: ("in_class_practice_010_014", _CF, _IC, "advanced", None, "FF"),
    15: ("in_class_practice_011_015", _MF, _IC, "advanced", None, "EEEE"),
    16: ("example_005_016", _MF, _TE, "basic", None, "FF"),
    17: ("in_class_practice_012_017", _MF, _IC, "advanced", None, "FF"),
    18: ("example_006_018", _MF, _TE, "basic", None, "FF"),
    19: ("in_class_practice_013_019", _MF, _IC, "advanced", None, "FF"),
    20: ("in_class_practice_014_020", _MF, _IC, "advanced", None, "NENE"),
    21: ("example_007_021", _MF, _TE, "basic", None, "FF"),
    22: ("in_class_practice_015_022", _MF, _IC, "advanced", None, "FF"),
    23: ("example_008_023", _MF, _TE, "basic", None, "FF"),
    24: ("in_class_practice_016_024", _MF, _IC, "advanced", None, "FF"),
    25: ("in_class_practice_017_025", _AF, _CC, "basic", None, "Y"),
    26: ("in_class_practice_018_026", _AF, _CC, "basic", None, "Y"),
    27: ("in_class_practice_019_027", _CF, _CC, "basic", None, "Y"),
    28: ("in_class_practice_020_028", _CF, _CC, "basic", None, "Y"),
    29: ("in_class_practice_021_029", _MF, _CC, "basic", None, "Y"),
    30: ("exercise_001_030", _AF, _SA, "assessment", 1, "M"),
    31: ("exercise_002_031", _PF, _SA, "assessment", 2, "YYF"),
    32: ("exercise_003_032", _PF, _SA, "assessment", 3, "NN"),
    33: ("exercise_004_033", _CF, _SA, "assessment", 4, "A"),
    34: ("exercise_005_034", _MF, _SA, "assessment", 5, "FFFFFF"),
    35: ("exercise_006_035", _CF, _CH, "assessment", 6, "YYF"),
}
OPERATIONS = {f"junior_kx_2up_31_src{o:02d}": o for o in META}
SKILLS = tuple(dict.fromkeys("jh_數學2上_" + m[1] for m in META.values()))
YES, NO = "是", "否"
_MODE = {"Y": "yes_no", "F": "factorized_expression", "N": "number", "M": "multi_choice",
         "A": "A_D", "E": "expression"}


# ---------------------------------------------------------------- polynomial algebra
def _co(o):
    return o if isinstance(o, Poly) else Poly({(0, 0): o})


class Poly:
    """Sparse polynomial in x,y with Fraction coefficients; key=(deg_x, deg_y)."""
    __slots__ = ("t",)

    def __init__(self, t=None):
        self.t = {k: Fraction(v) for k, v in (t or {}).items() if v}

    def __add__(s, o):
        r = dict(s.t)
        for k, v in _co(o).t.items():
            r[k] = r.get(k, 0) + v
        return Poly(r)
    __radd__ = __add__

    def __neg__(s):
        return Poly({k: -v for k, v in s.t.items()})

    def __sub__(s, o):
        return s + (-_co(o))

    def __rsub__(s, o):
        return _co(o) + (-s)

    def __mul__(s, o):
        r = {}
        for (a, b), v in s.t.items():
            for (c, d), w in _co(o).t.items():
                r[(a + c, b + d)] = r.get((a + c, b + d), 0) + v * w
        return Poly(r)
    __rmul__ = __mul__

    def __pow__(s, n):
        r = Poly({(0, 0): 1})
        for _ in range(n):
            r = r * s
        return r

    def __eq__(s, o):
        return s.t == _co(o).t

    def __hash__(s):
        return hash(frozenset(s.t.items()))

    def ev(s, xv, yv=0):
        return sum(v * Fraction(xv) ** a * Fraction(yv) ** b for (a, b), v in s.t.items())

    def is_const(s):
        return all(k == (0, 0) for k in s.t)


X = Poly({(1, 0): 1})
Y = Poly({(0, 1): 1})


def lin(a, b, v=None):
    return a * (X if v is None else v) + b


def mono(c, ex, ey=0):
    return Poly({(ex, ey): c})


def _num(v):
    v = Fraction(v)
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def _c(n):
    return "" if n == 1 else str(n)


def fmt(p, asc=False):
    if not p.t:
        return "0"
    keys = sorted(p.t, key=lambda k: (k[0] + k[1], k[0]), reverse=not asc)
    out = ""
    for i, k in enumerate(keys):
        c = p.t[k]
        m = "".join(n + (f"^{e}" if e > 1 else "") for n, e in (("x", k[0]), ("y", k[1])) if e)
        body = (_num(abs(c)) if (not m or abs(c) != 1) else "") + m
        out += (("-" if c < 0 else "") + body) if i == 0 else ((" - " if c < 0 else " + ") + body)
    return out


def pa(p, asc=False):
    return "(" + fmt(p, asc) + ")"


def ucoef(p):
    """Univariate (x) coefficients low->high."""
    d = max((k[0] for k in p.t), default=-1)
    assert all(k[1] == 0 for k in p.t)
    return [p.t.get((i, 0), Fraction(0)) for i in range(d + 1)]


def ints(p, deg):
    return [int(p.t.get((i, 0), 0)) for i in range(deg, -1, -1)]


def pdivmod(n, d):
    nn, dd = ucoef(n), ucoef(d)
    r = nn[:]
    q = [Fraction(0)] * max(len(nn) - len(dd) + 1, 0)
    while r and len(r) >= len(dd):
        c = r[-1] / dd[-1]
        sh = len(r) - len(dd)
        q[sh] = c
        for i, v in enumerate(dd):
            r[sh + i] -= c * v
        r.pop()
        while r and r[-1] == 0:
            r.pop()
    return (Poly({(i, 0): v for i, v in enumerate(q)}), Poly({(i, 0): v for i, v in enumerate(r)}))


def divides(d, n):
    return not pdivmod(n, d)[1].t


def _root(L):
    c = ucoef(L)
    return -c[0] / c[1]


def _prim(a, b):
    return math.gcd(abs(a), abs(b)) == 1


def nz(rng, lo, hi):
    while True:
        v = rng.randint(lo, hi)
        if v:
            return v


def factored(factors, const=1):
    """Canonical fully factored string: integer content/sign pulled to the front."""
    c = Fraction(const)
    fs = []
    for f in factors:
        g = 0
        for v in f.t.values():
            assert v.denominator == 1
            g = math.gcd(g, int(v))
        f = f * Fraction(1, g)
        if f.t[max(f.t)] < 0:
            f, c = -f, -c
        c *= g
        fs.append(f)
    groups = []
    for f in fs:
        for gp in groups:
            if gp[0] == f:
                gp[1] += 1
                break
        else:
            groups.append([f, 1])
    groups.sort(key=lambda gp: len(gp[0].t) > 1)  # monomial factors (x, y) first
    s = ""
    for f, n in groups:
        if len(f.t) == 1:
            assert fmt(f) in ("x", "y")
            s += fmt(f) + (f"^{n}" if n > 1 else "")
        else:
            s += "(" + fmt(f) + ")" + (f"^{n}" if n > 1 else "")
    c = int(c)
    pre = "" if c == 1 else ("-" if c == -1 else str(c))
    return (pre + s) if s else str(c)


# ---------------------------------------------------------------- expression parser / checker
class ParseError(ValueError):
    pass


_TOK = re.compile(r"\d+(?:\.\d+)?|[xy]|[-+*/^()]")
_SUB = (("−", "-"), ("–", "-"), ("－", "-"), ("＋", "+"), ("×", "*"), ("·", "*"), ("⋅", "*"),
        ("（", "("), ("）", ")"), ("²", "^2"), ("³", "^3"), ("＾", "^"))


class _Parser:
    def __init__(self, toks):
        self.t, self.i = toks, 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def take(self):
        v = self.peek()
        if v is None:
            raise ParseError("eof")
        self.i += 1
        return v

    def expr(self):
        first = self.term()
        terms = [first[0]]
        while self.peek() in ("+", "-"):
            op = self.take()
            t = self.term()[0]
            terms.append(t if op == "+" else -t)
        if len(terms) == 1:
            return first
        tot = Poly()
        for t in terms:
            tot = tot + t
        return tot, [tot]

    def term(self):
        poly, fac = self.unary()
        while True:
            n = self.peek()
            if n == "*":
                self.take()
                p2, f2 = self.unary()
            elif n == "/":
                self.take()
                p2, f2 = self.power()
                if not p2.is_const() or not p2.t:
                    raise ParseError("division")
                p2 = Poly({(0, 0): 1 / p2.t[(0, 0)]})
                f2 = [p2]
            elif n in ("(", "x", "y"):
                p2, f2 = self.power()
            else:
                return poly, fac
            poly, fac = poly * p2, fac + f2

    def unary(self):
        if self.peek() == "-":
            self.take()
            p, f = self.unary()
            return -p, f + [Poly({(0, 0): -1})]
        if self.peek() == "+":
            self.take()
            return self.unary()
        return self.power()

    def power(self):
        p, f = self.primary()
        if self.peek() == "^":
            self.take()
            e = self.take()
            if not e.isdigit() or int(e) > 8:
                raise ParseError("exponent")
            n = int(e)
            p, f = p ** n, f * n
        return p, f

    def primary(self):
        t = self.take()
        if t == "(":
            r = self.expr()
            if self.take() != ")":
                raise ParseError("paren")
            return r
        if t == "x":
            return X, [X]
        if t == "y":
            return Y, [Y]
        if t[0].isdigit():
            c = Poly({(0, 0): Fraction(t)})
            return c, [c]
        raise ParseError(t)


def parse(s):
    """Return (poly, top-level multiplicative factor list)."""
    if not isinstance(s, str) or len(s) > 300:
        raise ParseError("input")
    s = s.strip().lower()
    for a, b in _SUB:
        s = s.replace(a, b)
    s = re.sub(r"\s+", "", s)
    if not s:
        raise ParseError("empty")
    toks, i = [], 0
    while i < len(s):
        m = _TOK.match(s, i)
        if not m:
            raise ParseError("char")
        toks.append(m.group())
        i = m.end()
    p = _Parser(toks)
    r = p.expr()
    if p.i != len(toks):
        raise ParseError("trailing")
    return r


def _norm(f):
    if f.is_const():
        return None
    den = 1
    for v in f.t.values():
        den = den * v.denominator // math.gcd(den, v.denominator)
    cs = {k: int(v * den) for k, v in f.t.items()}
    g = 0
    for v in cs.values():
        g = math.gcd(g, v)
    sg = -1 if cs[max(cs)] < 0 else 1
    return tuple(sorted((k, sg * v // g) for k, v in cs.items()))


def _signature(fs):
    return sorted(n for n in map(_norm, fs) if n is not None)


def check_expression(given, correct, factored_form):
    try:
        sp, sf = parse(given)
    except (ParseError, ZeroDivisionError, ValueError):
        return False
    rp, rf = parse(correct)
    if sp != rp:
        return False
    if not factored_form:return True
    for f in sf:
        if f.is_const():continue
        if any(v.denominator!=1 for v in f.t.values()):return False
        g=0
        for v in f.t.values():g=math.gcd(g,abs(int(v)))
        if g!=1:return False
    return _signature(sf) == _signature(rf)


# ---------------------------------------------------------------- answer contract / grading
def _part_spec(key, label, code, choices):
    spec = {"key": key, "label": label, "mode": _MODE[code], "choices": None, "required_form": None}
    if code == "Y":
        spec.update(input_type="select", choices=[YES, NO], checker="choice_checker",
                    checker_key="exact_choice", equivalence_type="exact_match")
    elif code == "A":
        spec.update(input_type="select", choices=choices or list("ABCD"), checker="choice_checker",
                    checker_key="exact_choice", equivalence_type="exact_match")
    elif code == "M":
        spec.update(input_type="multi_select", choices=choices or list("ABCD"),
                    checker="option_set_checker", checker_key="exact_set",
                    equivalence_type="exact_set", required_form="junior_option_label_set")
    elif code == "N":
        spec.update(input_type="number", checker="number_checker", checker_key="exact_rational",
                    equivalence_type="numeric_equivalence")
    else:
        spec.update(input_type="expression", checker="expression_checker",
                    checker_key="algebraic_equivalence", equivalence_type="algebraic_equivalence")
        if code == "F":
            spec["required_form"] = "fully_factorized"
    return spec


def check_part(spec, correct, given):
    if not isinstance(given, str):
        return False
    g = given.strip()
    ch = spec["checker"]
    if ch == "choice_checker":
        return g.upper() == correct if spec["mode"] == "A_D" else g == correct
    if ch == "option_set_checker":
        got = [t.upper() for t in re.split(r"[,，、\s]+", g) if t]
        return bool(got) and set(got) <= set(spec["choices"]) and set(got) == set(correct.split(","))
    if ch == "number_checker":
        try:
            return Fraction(g.replace("−", "-")) == Fraction(correct)
        except (ValueError, ZeroDivisionError):
            return False
    return check_expression(g, correct, spec["required_form"] == "fully_factorized")


def grade(item, response):
    keys = [p["key"] for p in item["answer_contract"]["parts"]]
    if not isinstance(response, dict) or set(response) - set(keys):
        raise ValueError("response keys must be a subset of the part keys")
    res = {p["key"]: check_part(p, item["correct_answer"][p["key"]], response.get(p["key"]))
           for p in item["answer_contract"]["parts"]}
    return {"parts": res, "correct": all(res.values()), "reference_solution": item["reference_solution"]}


_PUBLIC = ("domain_key", "domain_operation", "component_id", "skill_id", "source_anchor_id",
           "source_kind", "stage", "assessment_position", "prompt", "answer_type", "answer_contract")


def student_view(item):
    return {k: item[k] for k in _PUBLIC}


# ---------------------------------------------------------------- shared part generators
def _two_lin(rng):
    while True:
        a, c = rng.choice([1, 2, 3, -1, -2]), rng.choice([1, 2, 3, -1, -2])
        b, d = nz(rng, -6, 6), nz(rng, -6, 6)
        if a * d != b * c:
            return lin(a, b), lin(c, d)


def irred_quad(rng):
    while True:
        a, b, c = rng.choice([1, 2, 3]), nz(rng, -5, 5), nz(rng, -5, 5)
        d = b * b - 4 * a * c
        if math.gcd(math.gcd(a, abs(b)), abs(c)) == 1 and not (d >= 0 and math.isqrt(d) ** 2 == d):
            return a * X * X + b * X + c


def _B(rng, pmax=3):
    while True:
        p, q = rng.randint(1, pmax), nz(rng, -6, 6)
        if _prim(p, q):
            return lin(p, q)


def pg_mono(rng, adv):
    g, e = rng.choice([2, 3, 4, 5, 6]), rng.choice([1, 1, 2])
    if not adv:
        inner = irred_quad(rng) if rng.random() < .5 else _B(rng)
        return fmt(g * X ** e * inner), factored([X] * e + [inner], g)
    f = rng.choice([1, 2])
    while True:
        a, b = nz(rng, -4, 4), nz(rng, -4, 4)
        if _prim(a, b):
            break
    inner = a * X + b * Y
    return fmt(-g * X ** e * Y ** f * inner), factored([X] * e + [Y] * f + [inner], -g)


def pg_two(rng, adv):
    V = Y if adv else X
    L1, L2 = lin(rng.choice([1, 2, 3]), nz(rng, -5, 5), V), lin(nz(rng, -3, 3), nz(rng, -5, 5), V)
    while True:
        u = nz(rng, -4, 4) if adv else rng.choice([1, 2, 3])
        v = nz(rng, -3, 3)
        C = u * L1 + v * L2
        if C.t.get((0, 1) if adv else (1, 0), 0) and C.t.get((0, 0), 0):
            break
    n = "y" if adv else "x"
    s1 = ("-" if u < 0 else "") + _c(abs(u))
    disp = f"{s1}{n}({fmt(L1)}) {'+' if v > 0 else '-'} {_c(abs(v))}{n}({fmt(L2)})"
    return disp, factored([V, C])


def pg_binom(rng, adv):
    B = _B(rng)
    c, d = nz(rng, -3, 3), nz(rng, -6, 6)
    C = lin(c, d)
    if not adv:
        e = nz(rng, -6, 6)
        return (f"({fmt(B)})({fmt(C)}) {'+' if e > 0 else '-'} {_c(abs(e))}({fmt(B)})",
                factored([B, lin(c, d + e)]))
    while True:
        s, F = rng.choice([1, -1]), lin(nz(rng, -3, 3), nz(rng, -6, 6))
        if c + s * ucoef(F)[1]:
            break

    def prod(o):
        return f"({fmt(B)})({fmt(o)})" if rng.random() < .5 else f"({fmt(o)})({fmt(B)})"
    return f"{prod(C)} {'+' if s > 0 else '-'} {prod(F)}", factored([B, C + s * F])


def pg_rev(rng, adv):
    B = _B(rng)
    R = -B
    while True:
        U = lin(nz(rng, -3, 3), nz(rng, -6, 6))
        if adv:
            V = lin(nz(rng, -3, 3), nz(rng, -6, 6))
            if ucoef(U)[1] != ucoef(V)[1]:
                break
        else:
            V = Poly({(0, 0): nz(rng, -6, 6)})
            break
    if adv:
        disp = f"({fmt(B)})({fmt(U)}) + ({fmt(V)})({fmt(R, True)})"
    else:
        t = int(V.t[(0, 0)])
        disp = f"({fmt(B)})({fmt(U)}) {'+' if t > 0 else '-'} {_c(abs(t))}({fmt(R, True)})"
    return disp, factored([B, U - V])


def pg_opp(rng, adv):
    B = _B(rng, 3 if adv else 2)
    R = -B
    while True:
        U = lin(nz(rng, -4, 4), nz(rng, -6, 6))
        if ucoef(U)[1] != ucoef(B)[1]:
            break
    if adv and rng.random() < .5:
        return f"({fmt(R, True)})^2 - ({fmt(B)})({fmt(U)})", factored([B, U - B], -1)
    return f"({fmt(B)})({fmt(U)}) - ({fmt(R, True)})^2", factored([B, U - B])


def pg_dsq(rng, kind):
    sg = 1
    if kind == "uni":
        a, b = rng.randint(1, 5), rng.randint(2, 9)
        base, f = a * a * X * X - b * b, [a * X - b, a * X + b]
    elif kind == "unit":
        a = rng.randint(2, 6)
        base, f, sg = a * a * X * X - 1, [a * X - 1, a * X + 1], rng.choice([1, -1])
    else:
        while True:
            a, b = rng.randint(1, 4), rng.randint(1, 5)
            if math.gcd(a, b) == 1:
                break
        base, f = a * a * X * X - b * b * Y * Y, [a * X - b * Y, a * X + b * Y]
        sg = -1 if kind == "bi_rev" else 1
    return fmt(sg * base), factored(f, sg)


def pg_binint(rng, rev, zero=False):
    p, r = rng.choice([1, 2, 3]), rng.randint(2, 8)
    if zero:
        q = rng.choice([r, -r])
    else:
        while True:
            q = nz(rng, -6, 6)
            if abs(q) != r:
                break
    B = lin(p, q)
    if not rev:
        return f"({fmt(B)})^2 - {r * r}", factored([B - r, B + r])
    return f"{r * r} - ({fmt(B)})^2", factored([r - B, r + B])


def pg_bb(rng):
    while True:
        p, r = rng.randint(1, 4), rng.randint(1, 4)
        if p != r:
            break
    q = nz(rng, -5, 5)
    s = rng.choice([q, -q]) if rng.random() < .5 else nz(rng, -5, 5)
    return (f"({fmt(lin(p, q))})^2 - ({fmt(lin(r, s))})^2",
            factored([lin(p - r, q - s), lin(p + r, q + s)]))


def pg_ps(rng, s, monic, V, asc):
    if monic:
        a, b = 1, rng.randint(2, 9)
    else:
        while True:
            a, b = rng.randint(2, 5), rng.randint(1, 7)
            if math.gcd(a, b) == 1:
                break
    base = lin(a, s * b, V)
    return fmt(base ** 2, asc), factored([base, base])


def _R(prompt, answers, params=None, sol="", labels=None, choices=None):
    return dict(prompt=prompt, answers=answers, params=params or {}, sol=sol,
                labels=labels, choices=choices or {})


def _factor_item(rng, makers, head="將下列各式完全因式分解（答案請寫成乘積形式）："):
    ex, refs = zip(*[m(rng) for m in makers])
    lines = [f"({i}) {e}" for i, e in enumerate(ex, 1)]
    return _R(head + "\n" + "\n".join(lines), list(refs), {"expressions": list(ex)},
              "\n".join(f"({i}) {e} = {r}" for i, (e, r) in enumerate(zip(ex, refs), 1)))


# ---------------------------------------------------------------- operations
def yn(b):
    return YES if b else NO


def _div_note(L, Q):
    r = _root(L)
    v = Q.ev(r)
    return (f"令 {fmt(L)}=0 得 x={_num(r)}，代入 {fmt(Q)} 得 {_num(v)}，"
            + ("為 0，是因式（倍式）。" if v == 0 else "不為 0，不是因式（倍式）。"))


def g04(rng):
    def lq(want):
        L = lin(rng.choice([1, 2, 3, -1, -2, -3]), nz(rng, -7, 7))
        Q = L * lin(rng.choice([1, 2, 3, -1, -2]), nz(rng, -7, 7))
        return L, (Q if want else Q + nz(rng, -5, 5))
    L1, Q1 = lq(rng.random() < .5)
    L2, Q2 = lq(rng.random() < .5)
    return _R(f"(1) 一次式 {pa(L1)} 是否為 {fmt(Q1)} 的因式？\n(2) {fmt(Q2)} 是否為一次式 {pa(L2)} 的倍式？",
              [yn(divides(L1, Q1)), yn(divides(L2, Q2))],
              {"L1": ints(L1, 1), "Q1": ints(Q1, 2), "L2": ints(L2, 1), "Q2": ints(Q2, 2)},
              "(1) " + _div_note(L1, Q1) + "\n(2) " + _div_note(L2, Q2))


_TRUE_FORMS = ("F_of_P", "P_mult_F")
_FALSE_FORMS = ("P_of_F", "F_mult_P")


def _stmt(form, F, P, pd):
    f = pa(F)
    if form == "F_of_P":
        return f"{f} 是 {pd} 的因式", divides(F, P)
    if form == "P_mult_F":
        return f"{pd} 是 {f} 的倍式", divides(F, P)
    if form == "P_of_F":
        return f"{pd} 是 {f} 的因式", divides(P, F)
    return f"{f} 是 {pd} 的倍式", divides(P, F)


def g05(rng):
    A, B = _two_lin(rng)
    P = A * B
    truths = [rng.random() < .5 for _ in range(4)]
    if len(set(truths)) == 1:
        truths[3] = not truths[3]
    lines, ans, st = [], [], []
    for i, t in enumerate(truths, 1):
        name = rng.choice("AB")
        form = rng.choice(_TRUE_FORMS if t else _FALSE_FORMS)
        text, tv = _stmt(form, A if name == "A" else B, P, "P")
        lines.append(f"({i}) {text}")
        ans.append(yn(tv))
        st.append({"factor": name, "form": form})
    return _R(f"已知 P = {pa(A)}{pa(B)}。判斷下列敘述是否正確：\n" + "\n".join(lines), ans,
              {"A": ints(A, 1), "B": ints(B, 1), "statements": st},
              "因式必整除乘積，乘積是其因式的倍式；反方向（乘積是因式、因式是倍式）不成立。")


def g_div(rng, adv):
    while True:
        a, b, c, d = rng.choice([2, 3, 4]), nz(rng, -6, 6), rng.choice([1, 2, 3]), nz(rng, -6, 6)
        if _prim(a, b) and _prim(c, d):
            break
    k = rng.choice([-1, -2, 2, 3]) if adv else 1
    F1, F2 = lin(a, b), lin(c, d)
    if adv and rng.random() < .5:
        F1, F2 = F2, F1
    Q = k * F1 * F2
    if rng.random() < .7:
        L = rng.choice([F1, F2])
        if adv and rng.random() < .5:
            L = -L
    else:
        L = rng.choice([F1, F2]) + nz(rng, -3, 3)
    ref = factored([F1, F2], k)
    note = _div_note(L, Q)
    if divides(L, Q):
        q, _ = pdivmod(Q, L)
        note += f"（除法：({fmt(Q)}) ÷ ({fmt(L)}) = {fmt(q)}）"
    return _R(f"已知一次式 {pa(L)}。\n(1) {pa(L)} 是否為 {fmt(Q)} 的因式？\n(2) 將 {fmt(Q)} 完全因式分解（寫成乘積）。",
              [yn(divides(L, Q)), ref], {"L": ints(L, 1), "Q": ints(Q, 2)},
              f"(1) {note}\n(2) {fmt(Q)} = {ref}")


def g06(rng):
    return g_div(rng, False)


def g07(rng):
    return g_div(rng, True)


def g08(rng):
    p, q, k = rng.choice([2, 3, 4, 5, -2, -3]), nz(rng, -6, 6), nz(rng, -6, 6)
    while p * k + q == 0:
        k = nz(rng, -6, 6)
    left = p * X * X + (p * k + q) * X + q * k
    return _R(f"已知 {fmt(left)} = {pa(lin(p, q))}(x + k)，求常數 k。", [str(k)],
              {"left": ints(left, 2), "linear": [p, q]},
              f"比較常數項：{q}·k = {q * k}，所以 k = {k}；再驗算 x 項：{p}k + {q} = {p * k + q}。")


def g09(rng):
    a, q, c, k = rng.choice([2, 3, 4]), rng.randint(1, 6), rng.choice([1, 2, 3, -1, -2]), nz(rng, -6, 6)
    left = (a * X - q) * lin(c, k)
    return _R(f"已知 {fmt(left)} = {pa(lin(a, -q))}({fmt(c * X)} + k)，求常數 k。", [str(k)],
              {"left": ints(left, 2), "linear": [a, -q], "cx": c},
              f"比較常數項：(-{q})·k = {-q * k}，所以 k = {k}。")


def _mdiv(d, m):
    (dx, dy), dc = next(iter(d.t.items()))
    (mx, my), mc = next(iter(m.t.items()))
    return dx <= mx and dy <= my and int(mc) % int(dc) == 0


def _split(P, C):
    """Display P = C*D as a factored product; return (text, [[a,b],[c,d]])."""
    D, _ = pdivmod(P, C)
    return (f"{pa(C)}^2" if D == C else f"{pa(C)}{pa(D)}"), [ints(C, 1), ints(D, 1)]


def _common_pair(rng, repeat):
    while True:
        p, q0 = rng.choice([1, 1, 2, 3]), nz(rng, -6, 6)
        if not _prim(p, q0):
            continue
        C = lin(p, q0)
        r, s, t = nz(rng, -6, 6), nz(rng, -6, 6), nz(rng, -6, 6)
        if len({r, s, t}) < 3:
            continue
        N = [lin(1, r), lin(1, s), lin(1, t)]
        P, Q = (C * C, C * N[0]) if repeat else (C * N[0], C * N[1])
        opts = [C] + N
        flags = [divides(o, P) and divides(o, Q) for o in opts]
        if sum(flags) != 1:
            continue
        order = list(range(4))
        rng.shuffle(order)
        opts = [opts[i] for i in order]
        flags = [flags[i] for i in order]
        return C, P, Q, opts, "ABCD"[flags.index(True)]


def g10(rng):
    g = rng.choice([2, 3, 4, 6])
    M1 = mono(g * rng.choice([1, 2, 3]) * rng.choice([1, -1]), rng.randint(1, 3), rng.randint(0, 2))
    M2 = mono(g * rng.choice([1, 2, 3]) * rng.choice([1, -1]), rng.randint(1, 3), rng.randint(0, 2))
    U = [mono(c, ex, ey) for c in (1, -1, 2, -2, 3, -3, 4, -4, 6, -6) for ex in range(4)
         for ey in range(3) if not (abs(c) == 1 and ex == 0 and ey == 0)]
    both = lambda m: _mdiv(m, M1) and _mdiv(m, M2)
    T = [m for m in U if both(m)]
    Fl = [m for m in U if not both(m)]
    kt = 4 if (rng.random() < .25 and len(T) >= 4) else min(rng.choice([1, 2, 3]), len(T))
    opts = rng.sample(T, kt) + rng.sample(Fl, 4 - kt)
    rng.shuffle(opts)
    a1 = ",".join(L for L, o in zip("ABCD", opts) if both(o))
    keyof = lambda m: [int(next(iter(m.t.values()))), *next(iter(m.t))]
    C2, P2, Q2, o2, a2 = _common_pair(rng, False)
    C3, P3, Q3, o3, a3 = _common_pair(rng, True)
    pd2, qd2, pd3, qd3 = _split(P2, C2), _split(Q2, C2), _split(P3, C3), _split(Q3, C3)
    prompt = (f"(1) 下列哪些是 {fmt(M1)} 與 {fmt(M2)} 的公因式？（可複選，以逗號分隔，例如 A,C）\n   "
              + "  ".join(f"({L}) {fmt(o)}" for L, o in zip("ABCD", opts))
              + f"\n(2) 下列哪一個是 {pd2[0]} 與 {qd2[0]} 的一次公因式？（單選）\n   "
              + "  ".join(f"({L}) {pa(o)}" for L, o in zip("ABCD", o2))
              + f"\n(3) 下列哪一個是 {pd3[0]} 與 {qd3[0]} 的一次公因式？（單選）\n   "
              + "  ".join(f"({L}) {pa(o)}" for L, o in zip("ABCD", o3)))
    params = {"part1": {"M1": keyof(M1), "M2": keyof(M2), "options": [keyof(o) for o in opts]},
              "part2": {"P": pd2[1], "Q": qd2[1], "options": [ints(o, 1) for o in o2]},
              "part3": {"P": pd3[1], "Q": qd3[1], "options": [ints(o, 1) for o in o3]}}
    return _R(prompt, [a1, a2, a3], params, "逐項檢查係數與次方是否同時整除兩式；一次公因式必須同時出現在兩式的因式中。")


def g11(rng):
    return _factor_item(rng, [lambda r: pg_mono(r, False), lambda r: pg_two(r, False),
                              lambda r: pg_binom(r, False)])


def g12(rng):
    return _factor_item(rng, [lambda r: pg_mono(r, True), lambda r: pg_two(r, True),
                              lambda r: pg_binom(r, True)])


def g13(rng):
    return _factor_item(rng, [lambda r: pg_rev(r, False), lambda r: pg_opp(r, False)])


def g14(rng):
    return _factor_item(rng, [lambda r: pg_rev(r, True), lambda r: pg_opp(r, True)])


def g15(rng):
    a, b = rng.randint(1, 4), rng.randint(1, 9)
    while True:
        c, d = rng.randint(1, 4), rng.randint(1, 5)
        if math.gcd(c, d) == 1:
            break
    m, n = rng.randint(1, 4), rng.randint(1, 9)
    e1, e2, e3 = a * a * X * X - b * b, c * c * X * X - d * d * Y * Y, m * m * Y * Y - n * n
    ans = [fmt(lin(a, -b)), fmt(c * X + d * Y), fmt(m * Y + n), fmt(m * Y - n)]
    prompt = (f"完成下列平方差的因式分解：\n(1) {fmt(e1)} = {pa(lin(a, b))}(□)，□ 為差的一次式\n"
              f"(2) {fmt(e2)} = {pa(c * X - d * Y)}(□)，□ 為和的一次式\n"
              f"(3)(4) {fmt(e3)} = (□₃)(□₄)，第 (3) 格填「和」的一次式、第 (4) 格填「差」的一次式")
    return _R(prompt, ans, {"a": a, "b": b, "c": c, "d": d, "m": m, "n": n},
              "a²−b² = (a+b)(a−b)：" + "；".join(ans),
              labels=["(1) 差", "(2) 和", "(3) 和", "(4) 差"])


def g16(rng):
    return _factor_item(rng, [lambda r: pg_dsq(r, "uni"), lambda r: pg_dsq(r, "bi")])


def g17(rng):
    return _factor_item(rng, [lambda r: pg_dsq(r, "unit"), lambda r: pg_dsq(r, "bi_rev")])


def g18(rng):
    return _factor_item(rng, [lambda r: pg_binint(r, False), lambda r: pg_binint(r, True)])


def g19(rng):
    return _factor_item(rng, [lambda r: pg_binint(r, r.random() < .5, True), pg_bb])


def g20(rng):
    def sq(sg, V):
        a, b = rng.randint(1, 4), rng.randint(2, 9)
        return a, b, (a * V + sg * b) ** 2
    a1, b1, p1 = sq(1, X)
    a2, b2, p2 = sq(1, Y)
    a3, b3, p3 = sq(-1, X)
    a4, b4, p4 = sq(-1, Y)
    prompt = (f"利用和的平方、差的平方公式，在 □ 內填入適當的數或單項式：\n"
              f"(1) {fmt(p1)} = ({fmt(a1 * X)} + □)^2\n(2) {fmt(p2)} = (□ + {b2})^2\n"
              f"(3) {fmt(p3)} = ({fmt(a3 * X)} - □)^2\n(4) {fmt(p4)} = (□ - {b4})^2")
    return _R(prompt, [str(b1), fmt(a2 * Y), str(b3), fmt(a4 * Y)],
              {"a": [a1, a2, a3, a4], "b": [b1, b2, b3, b4]}, "由首項與末項平方、中項為兩倍乘積判斷。")


def g21(rng):
    return _factor_item(rng, [lambda r: pg_ps(r, 1, True, X, False), lambda r: pg_ps(r, 1, False, Y, False)])


def g22(rng):
    return _factor_item(rng, [lambda r: pg_ps(r, 1, True, Y, True), lambda r: pg_ps(r, 1, False, X, True)])


def g23(rng):
    return _factor_item(rng, [lambda r: pg_ps(r, -1, True, X, False), lambda r: pg_ps(r, -1, False, Y, False)])


def g24(rng):
    return _factor_item(rng, [lambda r: pg_ps(r, -1, True, Y, True), lambda r: pg_ps(r, -1, False, X, True)])


def g25(rng):
    A, B = _two_lin(rng)
    P = A * B
    t = rng.random() < .5
    text, tv = _stmt(rng.choice(_TRUE_FORMS if t else _FALSE_FORMS), rng.choice([A, B]), P, fmt(P))
    return _R(f"已知 {pa(A)}{pa(B)} = {fmt(P)}。判斷「{text}」是否正確。", [yn(tv)],
              {"A": ints(A, 1), "B": ints(B, 1), "statement": text},
              "整式的乘積是各因式的倍式；因式整除乘積，反過來不成立。")


def g26(rng):
    a, b = rng.randint(1, 4), rng.randint(1, 9)
    P = a * a * X * X - b * b
    if rng.random() < .5:
        L = rng.choice([1, -1]) * lin(a, rng.choice([b, -b]))
    else:
        while True:
            L = rng.choice([1, -1]) * lin(rng.randint(1, 4), nz(rng, -9, 9))
            if not divides(L, P):
                break
    return _R(f"{pa(L)} 是否為 {fmt(P)} 的因式？", [yn(divides(L, P))],
              {"P": ints(P, 2), "L": ints(L, 1)}, f"{fmt(P)} = {factored([lin(a, -b), lin(a, b)])}。")


def _rand_u(rng):
    degs = rng.sample([0, 1, 2], rng.choice([2, 3]))
    return sum((mono(nz(rng, -4, 4), d) for d in degs), Poly())


def g27(rng):
    want = rng.random() < .5
    while True:
        k, e, sg = rng.choice([2, 3, 4, 6]), rng.choice([1, 2]), rng.choice([1, -1])
        G = mono(sg * k, e)
        P, Q = G * _rand_u(rng), G * _rand_u(rng)
        if want:
            d, e2 = rng.choice([x for x in (1, 2, 3, 4, 6) if k % x == 0]), rng.randint(0, e)
            if d == 1 and e2 == 0:
                continue
            m = mono(rng.choice([1, -1]) * d, e2)
        else:
            m = mono(rng.choice([1, -1]) * rng.choice([k, 2 * k, 3 * k, 5]), rng.randint(1, e + 1))
        truth = all(_mdiv(m, mono(v, a)) for pp in (P, Q) for (a, _), v in pp.t.items())
        if truth == want:
            break
    pl = lambda p: [[int(v), a] for (a, _), v in sorted(p.t.items())]
    return _R(f"{fmt(m)} 是否為 {fmt(P)} 與 {fmt(Q)} 的公因式？", [yn(truth)],
              {"P": pl(P), "Q": pl(Q), "m": [int(next(iter(m.t.values()))), next(iter(m.t))[0]]},
              "逐項檢查係數是否被整除且 x 的次方不超過各項。")


def g28(rng):
    want = rng.random() < .5
    B = _B(rng)
    R = -B
    U, t = lin(nz(rng, -3, 3), nz(rng, -6, 6)), nz(rng, -6, 6)
    expr = f"({fmt(B)})({fmt(U)}) {'+' if t > 0 else '-'} {_c(abs(t))}({fmt(R, True)})"
    poly = B * U + t * R
    W = U - t if want else rng.choice([U + t, U])
    prop = f"({fmt(B)})({fmt(W)})"
    return _R(f"某生將 {expr} 化為 {prop}。乘開後與原式是否完全相同（此因式分解是否正確）？",
              [yn(poly == B * W)], {"expression": expr, "proposal": prop},
              f"{fmt(R, True)} = -({fmt(B)})，提出 {pa(B)} 後第二因式為 {fmt(U - t)}。")


def g29(rng):
    while True:
        a, b = rng.randint(1, 4), rng.randint(1, 5)
        if math.gcd(a, b) == 1:
            break
    D = a * a * X * X - b * b * Y * Y
    pairs = [(a * X - b * Y, a * X + b * Y), (a * a * X - b * Y, a * a * X + b * Y),
             (a * X - b * b * Y, a * X + b * b * Y), (a * X - b * Y, a * a * X + b * Y)]
    f1, f2 = pairs[0 if rng.random() < .5 else rng.randint(1, 3)]
    if rng.random() < .5:
        f1, f2 = f2, f1
    prop = f"({fmt(f1)})({fmt(f2)})"
    return _R(f"某生將 {fmt(D)} 因式分解為 {prop}，此結果是否正確？", [yn(f1 * f2 == D)],
              {"expression": fmt(D), "proposal": prop}, f"{fmt(D)} = {factored([a * X - b * Y, a * X + b * Y])}。")


def g30(rng):
    while True:
        a, b, c, d = rng.choice([1, 2, 3]), nz(rng, -6, 6), rng.choice([1, 2, 3, -1]), nz(rng, -6, 6)
        F1, F2 = lin(a, b), lin(c, d)
        D1 = lin(a, b + rng.choice([-2, -1, 1, 2]))
        if a * d != b * c and not divides(D1, F1 * F2):
            break
    P = F1 * F2
    opts = [F1, F2, P, -F1, D1, F2 * F2]
    rng.shuffle(opts)
    shown = [pa(o, True) if o == -F1 else pa(o) for o in opts]
    ans = ",".join(L for L, o in zip("ABCDEF", opts) if divides(o, P))
    return _R(f"已知 P = {pa(F1)}{pa(F2)}。下列哪些是 P 的因式？（可複選，以逗號分隔）\n"
              + "  ".join(f"({L}) {s}" for L, s in zip("ABCDEF", shown)),
              [ans], {"F1": ints(F1, 1), "F2": ints(F2, 1), "options": [ints(o, 2) for o in opts]},
              "兩個一次因式、乘積本身、以及與因式只差負號者皆為因式。", choices={0: list("ABCDEF")})


def g31(rng):
    while True:
        a, b, c, d = rng.choice([1, 2, 3]), nz(rng, -6, 6), rng.choice([1, 2, 3]), nz(rng, -6, 6)
        if _prim(a, b) and _prim(c, d):
            break
    F1, F2 = lin(a, b), lin(c, d)
    Q = F1 * F2
    base = rng.choice([F1, F2])
    while True:
        false = base + nz(rng, -3, 3)
        if not divides(false, Q):
            break
    true = rng.choice([F1, F2])
    L1, L2 = (true, false) if rng.random() < .5 else (false, true)
    ref = factored([F1, F2])
    return _R(f"二次式 {fmt(Q)} 有人提出兩個一次因式：\n(1) {pa(L1)}  (2) {pa(L2)}\n判斷 (1)(2) 是否為因式，並完全因式分解 {fmt(Q)}。",
              [yn(divides(L1, Q)), yn(divides(L2, Q)), ref],
              {"Q": ints(Q, 2), "L1": ints(L1, 1), "L2": ints(L2, 1)}, f"{fmt(Q)} = {ref}")


def g32(rng):
    while True:
        p, r, q, s = rng.choice([1, 2, 3, -1, -2]), rng.choice([1, 2, 3, 4]), nz(rng, -6, 6), nz(rng, -6, 6)
        m = p * s + q * r
        if m:
            break
    return _R(f"已知 ax^2 {'+' if m > 0 else '-'} {abs(m)}x + c = {pa(lin(p, q))}{pa(lin(r, s))}，求 a 與 c。",
              [str(p * r), str(q * s)], {"m": m, "F1": [p, q], "F2": [r, s]},
              f"首項 a = {p}·{r}；常數項 c = {q}·{s}。")


def g33(rng):
    pool = ([lin(1, k) for k in range(-7, 8) if k] + [lin(2, k) for k in (-5, -3, -1, 1, 3, 5)]
            + [lin(3, k) for k in (-5, -4, -2, -1, 1, 2, 4, 5)])
    o = rng.choice("ABCD")
    fs = rng.sample(pool, 6)
    if o == "D":
        polys = [fs[0] * fs[1], fs[2] * fs[3], fs[4] * fs[5]]
    else:
        i, j = {"A": (0, 1), "B": (0, 2), "C": (1, 2)}[o]
        polys = [None] * 3
        polys[i], polys[j], polys[3 - i - j] = fs[0] * fs[1], fs[0] * fs[2], fs[3] * fs[4]
    P, Q, R = polys
    return _R(f"P = {fmt(P)}，Q = {fmt(Q)}，R = {fmt(R)}。哪兩式有一次公因式？\n"
              "(A) P 與 Q  (B) P 與 R  (C) Q 與 R  (D) 任兩式都沒有一次公因式",
              [o], {"P": ints(P, 2), "Q": ints(Q, 2), "R": ints(R, 2)}, "先把三式因式分解再比較一次因式。")


def g34(rng):
    return _factor_item(rng, [lambda r: pg_binom(r, False), lambda r: pg_rev(r, False),
                              lambda r: pg_opp(r, False), lambda r: pg_dsq(r, "bi"),
                              lambda r: pg_ps(r, 1, False, X, False), lambda r: pg_ps(r, -1, False, Y, False)])


def g35(rng):
    B = _B(rng)
    c, d = nz(rng, -3, 3), nz(rng, -6, 6)
    C = lin(c, d)
    expr = f"({fmt(B)})({fmt(C)}) - ({fmt(B)})"
    r1 = f"({fmt(B)})({fmt(C)})"
    r2 = fmt(B * (C - 1))
    ref = factored([B, C - 1])
    resp = [("甲", f"{expr} = {r1}", r1), ("乙", f"{expr} = ({fmt(B)})({fmt(C - 1)}) = {r2}", r2)]
    if rng.random() < .5:
        resp.reverse()
    head = ("下列兩位同學化簡 " + expr + "。請依「最後一行答案是否為正確且已完全因式分解的形式」判斷，"
            "而不是只判斷最後答案與原式是否相等。\n"
            + "\n".join(f"{n}：{w}" for n, w, _ in resp)
            + "\n(1) 甲的作法是否正確？\n(2) 乙的作法是否正確？\n(3) 寫出 " + expr + " 完全因式分解的正確結果。")
    sol = ("甲的第一個概念錯誤：提出 " + pa(B) + " 後，第二項剩下 -1 被漏掉，應為 " + f"{fmt(C - 1)}。\n"
           "乙的中間式正確，但最後把乘積展開，不是因式分解形式。\n" + f"正確答案：{ref}")
    return _R(head, [NO, NO, ref], {"expression": expr, "responses": {n: [w, f] for n, w, f in resp}}, sol)


GEN = {o: globals()[f"g{o:02d}"] for o in META}


# ---------------------------------------------------------------- public API
def _order(o):
    if isinstance(o, str):
        if o in OPERATIONS:
            return OPERATIONS[o]
        raise ValueError(f"unknown operation {o!r}")
    if isinstance(o, bool) or not isinstance(o, int) or o not in META:
        raise ValueError(f"unknown source order {o!r}")
    return o


def _seed(s):
    if isinstance(s, bool) or not isinstance(s, int) or s < 0:
        raise ValueError("seed must be a non-negative int")
    return s


def anchor(order):
    return _A + META[_order(order)][0]


def skill_for(order):
    return "jh_數學2上_" + META[_order(order)][1]


def stage(order):
    return META[_order(order)][3]


def generate(order, seed):
    order, seed = _order(order), _seed(seed)
    op = f"junior_kx_2up_31_src{order:02d}"
    sfx, skill, kind, stg, pos, modes = META[order]
    rng = random.Random(f"{DOMAIN_KEY}|{op}|{seed}")
    g = GEN[order](rng)
    assert len(g["answers"]) == len(modes)
    labels = g["labels"] or [f"({i})" for i in range(1, len(modes) + 1)]
    parts = [_part_spec(f"part_{i}", labels[i - 1], m, g["choices"].get(i - 1))
             for i, m in enumerate(modes, 1)]
    ans = {p["key"]: a for p, a in zip(parts, g["answers"])}
    return {
        "domain_key": DOMAIN_KEY, "domain_operation": op, "operation": op, "component_id": op,
        "order": order, "skill_id": "jh_數學2上_" + skill, "source_anchor_id": _A + sfx,
        "source_kind": kind, "stage": stg, "assessment_position": pos, "seed": seed,
        "prompt": g["prompt"], "answer_type": "multi_part",
        "answer_contract": {"answer_type": "multi_part", "parts": parts},
        "params": g["params"], "correct_answer": dict(ans), "answer": dict(ans),
        "reference_solution": g["sol"],
    }


def build(*, seed, domain_operation, constraints=None):
    if constraints:
        raise ValueError("constraints are not supported")
    it = generate(_order(domain_operation), seed)
    return {"domain_operation": domain_operation, "answer": dict(it["answer"]),
            "givens": {"seed": seed, "source_anchor_id": it["source_anchor_id"]}}


Build = build


def validate(payload):
    if not isinstance(payload, dict) or set(payload) != {"domain_operation", "answer", "givens"}:
        raise ValueError("bad envelope keys")
    giv = payload["givens"]
    if not isinstance(giv, dict) or set(giv) != {"seed", "source_anchor_id"}:
        raise ValueError("bad givens keys")
    if build(seed=giv["seed"], domain_operation=payload["domain_operation"]) != payload:
        raise ValueError("envelope does not rebuild exactly")
    return True


def adapt(matrix, *, domain_operation):
    validate(matrix)
    if matrix["domain_operation"] != domain_operation:
        raise ValueError("domain_operation mismatch")
    return {"domain_operation": matrix["domain_operation"], "answer": dict(matrix["answer"]),
            "givens": dict(matrix["givens"])}



# MathB host adapter -- exact source-reviewed operation bindings.
_RAW_GENERATE=generate
FORMAL={op:dict(order=n,operation=op,source_anchor_id=anchor(n),skill_id=skill_for(n),source_kind=_RAW_GENERATE(n,0)["source_kind"],stage=stage(n),assessment_position=_RAW_GENERATE(n,0)["assessment_position"],grading="mixed_objective_reference" if n==35 else "objective") for op,n in OPERATIONS.items()}
def mastery_for(order):
    return next(op for op,n in OPERATIONS.items() if n==order) if isinstance(order,int) else order

def generate(order,seed):
    q=_RAW_GENERATE(order,seed);op=q["operation"];m=FORMAL[op];n=m["order"]
    answer={k:str(v) for k,v in q["answer"].items()};parts=[]
    for origin in q["answer_contract"]["parts"]:
        p=dict(origin);mode=p["mode"]
        if mode=="number":p.update(checker="rational_checker",input_type="number",equivalence_type="numeric_equivalence")
        elif mode=="yes_no":p.update(checker="text_short_checker",input_type="select",equivalence_type="normalized_string")
        elif mode=="A_D":p.update(checker="choice_label_checker",input_type="select",equivalence_type="choice_label")
        elif mode=="multi_choice":p.update(checker="text_short_checker",input_type="select",choices=[{"label":c,"value":c} for c in p["choices"]],equivalence_type="normalized_string",required_form="junior_option_label_set")
        else:p.update(checker="expression_checker",input_type="text",equivalence_type="algebraic_equivalence")
        if p.get("required_form")=="fully_factorized":p["primitive_factors"]=True
        p["checker_key"]=p["checker"];parts.append(p)
    text=q["prompt"];ref=q["reference_solution"]
    text=text.replace("以逗號分隔，例如 A,C","按選項按鈕，可複選").replace("以逗號分隔","可複選")
    text=text.replace("可複選，可複選", "可複選")
    # The original two factor blanks are unordered. Their products must match;
    # grade the full expression in one input instead of imposing a false order.
    # Preserve the two original fields and allow either ordering via pair group.
    if n==15:
        text=text.replace("第 (3) 格填「和」的一次式、第 (4) 格填「差」的一次式","第 (3)、(4) 格依任意順序填兩個因式")
        parts[2]["commutative_pair"]="factor_pair_15";parts[3]["commutative_pair"]="factor_pair_15"
    # Convert plain polynomial runs to MathJax, leaving labels and prose intact.
    def math_run(match):
        raw=match.group(0);value=raw.strip()
        if not any(v in value for v in ("x","y","²","³","⁴","^")):return raw
        value=value.replace("²","^2").replace("³","^3").replace("⁴","^4").replace("−","-")
        return raw[:len(raw)-len(raw.lstrip())]+r"\(" + value + r"\)"+raw[len(raw.rstrip()):]
    text=re.sub(r"[0-9xy+\-−*/^²³⁴().= ]+",math_run,text)
    return dict(question_text=text,question=text,answer=answer,correct_answer=dict(answer),answer_type="multi_part",presentation_mode="multiple_inputs",component_id=m["source_anchor_id"],problem_type_id=op,source_kind=m["stage"],stage=m["stage"],skill_id=m["skill_id"],domain_key=DOMAIN_KEY,source_order=n,assessment_position=m["assessment_position"],grading=m["grading"],variation_available=True,handwriting_allowed=True,reference_visibility="after_grade",reference_solution=ref.splitlines() if isinstance(ref,str) else list(ref),answer_contract=dict(answer_type="multi_part",checker="multi_part_answer_checker",parts=parts,grading=m["grading"],presentation_mode="multiple_inputs"),input_mapping={p["key"]:p["label"] for p in parts})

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
