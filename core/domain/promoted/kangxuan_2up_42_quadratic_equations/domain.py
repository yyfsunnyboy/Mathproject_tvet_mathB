# -*- coding: utf-8 -*-
"""Gencode V3 candidate for junior_high 數學2上 4-2 配方法與公式解.

Stdlib only.  All arithmetic is exact (Fraction + squarefree radical numbers).
All questions and worked solutions are original and generated from the seed.

Public API
    SCOPE, SKILLS, _sonnet_OPERATIONS, DOMAIN_KEY
    _sonnet_anchor(x), _sonnet_skill_for(x), stage_for(x)     x = order int or operation name
    _sonnet_Build(seed, domain_operation) -> envelope (same operation, deterministic)
    _sonnet_Generate(order, seed)         -> _sonnet_Build(seed, _sonnet_OPERATIONS[order-1])
    _sonnet_Validate(envelope)            -> list of error strings (empty list = valid)
    _sonnet_adapt(envelope)               -> MathB payload (question_text/question/answer/correct_answer)
    student_view(envelope)        -> envelope without answers / explanations
    grade(envelope, answers)      -> {"correct", "parts", "explanation", ...}
    check_part(mode, expected, given)
"""
from __future__ import annotations

import math
import random
import re
from fractions import Fraction as F

DOMAIN_KEY = "junior_high.kangxuan_2up_42_quadratic_equations"
SCOPE = ["junior_high", "數學2上", "4 一元二次方程式", "4-2 配方法與公式解"]

_SK = {
    "SQ": "jh_數學2上_SolvingEquationsUsingSquareRootConcept",
    "CS": "jh_數學2上_SolvingQuadraticEquationsByCompletingTheSquare",
    "QF": "jh_數學2上_TheQuadraticFormula",
}
SKILLS = [_SK["SQ"], _SK["CS"], _SK["QF"]]

_PFX = "junior_high_math_jh_2_up_4-2_"
_T, _I, _C, _S, _H = ("textbook_example", "in_class_practice", "concept_check",
                      "section_assessment", "challenge")
_MODE = {"R": "root_set", "N": "number", "Y": "yes_no", "D": "discriminant_class"}
_ROWS = [
    ("example_001_001", _T, "SQ", "basic", None, "RRR"),
    ("in_class_practice_001_002", _I, "SQ", "advanced", None, "RRR"),
    ("example_002_003", _T, "SQ", "basic", None, "RR"),
    ("in_class_practice_002_004", _I, "SQ", "advanced", None, "RR"),
    ("example_003_005", _T, "CS", "basic", None, "NN"),
    ("in_class_practice_003_006", _I, "CS", "advanced", None, "NNNN"),
    ("example_004_007", _T, "CS", "basic", None, "RR"),
    ("in_class_practice_004_008", _I, "CS", "advanced", None, "RR"),
    ("example_005_009", _T, "CS", "basic", None, "R"),
    ("in_class_practice_005_010", _I, "CS", "advanced", None, "R"),
    ("example_006_011", _T, "CS", "basic", None, "RRR"),
    ("in_class_practice_006_012", _I, "CS", "advanced", None, "RRR"),
    ("in_class_practice_007_013", _I, "QF", "advanced", None, "DDD"),
    ("example_007_014", _T, "QF", "basic", None, "RR"),
    ("in_class_practice_008_015", _I, "QF", "advanced", None, "RR"),
    ("example_008_016", _T, "QF", "basic", None, "RR"),
    ("in_class_practice_009_017", _I, "QF", "advanced", None, "RR"),
    ("example_009_018", _T, "QF", "basic", None, "R"),
    ("in_class_practice_010_019", _I, "QF", "advanced", None, "R"),
    ("example_010_020", _T, "QF", "basic", None, "NR"),
    ("in_class_practice_011_021", _I, "QF", "advanced", None, "N"),
    ("in_class_practice_012_022", _C, "SQ", "basic", None, "Y"),
    ("in_class_practice_013_023", _C, "CS", "basic", None, "Y"),
    ("in_class_practice_014_024", _C, "CS", "basic", None, "Y"),
    ("in_class_practice_015_025", _C, "QF", "basic", None, "Y"),
    ("in_class_practice_016_026", _C, "QF", "basic", None, "Y"),
    ("exercise_001_027", _S, "CS", "assessment", 1, "NNNN"),
    ("exercise_002_028", _S, "QF", "assessment", 2, "RRRRRR"),
    ("exercise_003_029", _S, "QF", "assessment", 3, "N"),
    ("exercise_004_030", _H, "QF", "assessment", 4, "YYR"),
]

DISC_CHOICES = ["兩個相異的根", "兩根相等", "無解"]
YES_NO = ["是", "否"]


def _make_ops():
    ops = []
    for i, (suffix, kind, sk, _sonnet_stage, pos, modes) in enumerate(_ROWS, 1):
        ops.append({
            "order": i,
            "operation": f"junior_kx_2up_42_src{i:02d}",
            "skill_id": _SK[sk],
            "source_anchor_id": _PFX + suffix,
            "source_kind": kind,
            "stage": _sonnet_stage,
            "assessment_position": pos,
            "fields": [{"key": f"part_{j}", "mode": _MODE[m]} for j, m in enumerate(modes, 1)],
            "grading": "mixed_objective_reference" if i == 30 else "objective",
        })
    return ops


_sonnet_OPERATIONS = _make_ops()
_BY_NAME = {o["operation"]: o for o in _sonnet_OPERATIONS}


def _resolve(x):
    if isinstance(x, dict):
        x = x.get("operation", x.get("order"))
    if isinstance(x, bool):
        raise ValueError("bad operation")
    if isinstance(x, int):
        if 1 <= x <= len(_sonnet_OPERATIONS):
            return _sonnet_OPERATIONS[x - 1]
        raise ValueError(f"unknown order {x}")
    if isinstance(x, str):
        name = re.split(r"[.:/|]", x.strip())[-1]
        if name in _BY_NAME:
            return _BY_NAME[name]
    raise ValueError(f"unknown operation {x!r}")


def _sonnet_anchor(x):
    return _resolve(x)["source_anchor_id"]


def _sonnet_skill_for(x):
    return _resolve(x)["skill_id"]


def stage_for(x):
    return _resolve(x)["stage"]


# --------------------------------------------------------------------------
# exact numbers a + b√d (sums of rational multiples of squarefree radicals)
# --------------------------------------------------------------------------
class ParseError(ValueError):
    pass


def _sqfree(n):
    if n > 10 ** 12:
        raise ValueError("too large")
    s, d, p = 1, n, 2
    while p * p <= d:
        q = p * p
        while d % q == 0:
            d //= q
            s *= p
        p += 1
    return s, d


class Num:
    __slots__ = ("t",)

    def __init__(self, terms=None):
        d = {}
        for k, v in (terms or {}).items():
            v = F(v)
            if v != 0:
                d[k] = v
        self.t = tuple(sorted(d.items()))

    @staticmethod
    def rat(v):
        return Num({1: F(v)})

    def _d(self):
        return dict(self.t)

    def __add__(self, o):
        d = self._d()
        for k, v in o.t:
            d[k] = d.get(k, F(0)) + v
        return Num(d)

    def __neg__(self):
        return Num({k: -v for k, v in self.t})

    def __sub__(self, o):
        return self + (-o)

    def __mul__(self, o):
        d = {}
        for k1, v1 in self.t:
            for k2, v2 in o.t:
                g = math.gcd(k1, k2)
                k = k1 * k2 // (g * g)
                d[k] = d.get(k, F(0)) + v1 * v2 * g
        return Num(d)

    def __truediv__(self, o):
        od = o._d()
        if not od:
            raise ZeroDivisionError
        if set(od) <= {1}:
            q = od[1]
            return Num({k: v / q for k, v in self.t})
        ks = [k for k in od if k != 1]
        if len(ks) != 1:
            raise ValueError("unsupported division")
        d = ks[0]
        a = od.get(1, F(0))
        b = od[d]
        den = a * a - b * b * d
        if den == 0:
            raise ZeroDivisionError
        return self * Num({1: a, d: -b}) * Num({1: F(1) / den})

    def is_rat(self):
        return all(k == 1 for k, _ in self.t)

    def rat_val(self):
        return self._d().get(1, F(0))

    def __eq__(self, o):
        return isinstance(o, Num) and self.t == o.t

    def __hash__(self):
        return hash(self.t)

    def __repr__(self):
        return f"Num({dict(self.t)})"


def _fv(n):
    return sum(float(v) * math.sqrt(d) for d, v in n.t)


def sqrt_num(f):
    f = F(f)
    if f < 0:
        raise ValueError("negative radicand")
    if f == 0:
        return Num({})
    s, d = _sqfree(f.numerator * f.denominator)
    return Num({d: F(s, f.denominator)})


def solve(a, b, c):
    """Real roots of ax^2+bx+c=0 as sorted list of Num (repeated root once)."""
    a, b, c = F(a), F(b), F(c)
    if a == 0:
        raise ValueError("leading coefficient must be nonzero")
    D = b * b - 4 * a * c
    if D < 0:
        return []
    s = sqrt_num(D)
    den = Num.rat(2 * a)
    rs = {(Num.rat(-b) + s) / den, (Num.rat(-b) - s) / den}
    return sorted(rs, key=_fv)


# --------------------------------------------------------------------------
# formatting
# --------------------------------------------------------------------------
def fs(v):
    v = F(v)
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def pr(v):
    v = F(v)
    s = fs(v)
    return f"({s})" if (v < 0 or v.denominator != 1) else s


def fmt_roots(roots):
    if not roots:
        return "無解"
    if all(r.is_rat() for r in roots):
        return ", ".join(fs(r.rat_val()) for r in sorted(roots, key=_fv))
    if len(roots) != 2:
        raise ValueError("unexpected root set")
    r1, r2 = sorted(roots, key=_fv)
    p = (r1 + r2).rat_val() / 2
    diff = r2 - r1
    if len(diff.t) != 1 or diff.t[0][0] == 1:
        raise ValueError("roots are not conjugate")
    d, v = diff.t[0]
    q = v / 2
    den = math.lcm(p.denominator, q.denominator)
    P = int(p * den)
    C = int(q * den)
    g = math.gcd(math.gcd(abs(P), C), den)
    P //= g
    C //= g
    den //= g
    rad = ("" if C == 1 else str(C)) + f"√{d}"
    if den == 1:
        return f"{P}±{rad}" if P else f"±{rad}"
    return f"({P}±{rad})/{den}" if P else f"±{rad}/{den}"


def _cb(v, var):
    if var == "":
        return fs(v)
    if v == 1:
        return var
    if v.denominator == 1:
        return f"{v}{var}"
    return f"({fs(v)}){var}"


def poly_text(a, b, c):
    """Polynomial text; a coefficient given as str is a symbol (e.g. 'k')."""
    out = ""
    for coef, var in ((a, "x²"), (b, "x"), (c, "")):
        if isinstance(coef, str):
            sign, body = "+", coef + var
        else:
            coef = F(coef)
            if coef == 0:
                continue
            sign = "-" if coef < 0 else "+"
            body = _cb(abs(coef), var)
        if not out:
            out = ("-" if sign == "-" else "") + body
        else:
            out += f" {sign} {body}"
    return out


def _std(a, b, c):
    return poly_text(a, b, c) + " = 0"


def xshift(h):
    h = F(h)
    if h == 0:
        return "x"
    return f"x + {fs(h)}" if h > 0 else f"x - {fs(-h)}"


def shift_text(k, h, r):
    k, h, r = F(k), F(h), F(r)
    kp = "" if k == 1 else fs(k)
    if h == 0:
        return f"{kp}x² = {fs(r)}"
    return f"{kp}({xshift(h)})² = {fs(r)}"


def numtxt(n):
    if not n.t:
        return "0"
    out = ""
    for d, v in n.t:
        if d == 1:
            body = fs(abs(v))
        else:
            if abs(v) == 1:
                co = ""
            elif v.denominator == 1:
                co = fs(abs(v))
            else:
                co = f"({fs(abs(v))})"
            body = co + f"√{d}"
        if not out:
            out = ("-" if v < 0 else "") + body
        else:
            out += (" - " if v < 0 else " + ") + body
    return out


def sqtxt(f):
    return numtxt(sqrt_num(f))


def sqarg(f):
    f = F(f)
    return fs(f) if f.denominator == 1 else f"({fs(f)})"


# --------------------------------------------------------------------------
# parsing of student answers (exact)
# --------------------------------------------------------------------------
_TR = str.maketrans({"−": "-", "–": "-", "—": "-", "－": "-", "×": "*", "÷": "/", "∕": "/",
                     "（": "(", "）": ")", "＋": "+", "，": ",", "＝": "="})
_TOKRE = re.compile(r"\d+\.\d+|\d+|\.\d+|sqrt|√|±|[-+*/()]", re.I)
_CAP = 32


def _tokenize(s):
    s = s.translate(_TR)
    out, i = [], 0
    while i < len(s):
        if s[i].isspace():
            i += 1
            continue
        m = _TOKRE.match(s, i)
        if not m:
            raise ParseError(f"bad character {s[i]!r}")
        out.append(m.group(0).lower())
        i = m.end()
    if not out:
        raise ParseError("empty")
    return out


def _cap(vals):
    vals = list(dict.fromkeys(vals))
    if len(vals) > _CAP:
        raise ParseError("too many alternatives")
    return vals


class _Parser:
    def __init__(self, toks):
        self.t = toks
        self.i = 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def eat(self):
        tok = self.t[self.i]
        self.i += 1
        return tok

    def expr(self):
        vals = self.term()
        while self.peek() in ("+", "-", "±"):
            op = self.eat()
            rhs = self.term()
            new = []
            for a in vals:
                for b in rhs:
                    if op == "+":
                        new.append(a + b)
                    elif op == "-":
                        new.append(a - b)
                    else:
                        new += [a + b, a - b]
            vals = _cap(new)
        return vals

    def term(self):
        vals = self.unary()
        while True:
            tok = self.peek()
            if tok in ("*", "/"):
                self.eat()
                rhs = self.unary()
                div = tok == "/"
            elif tok in ("√", "sqrt", "("):
                rhs = self.radical()
                div = False
            else:
                break
            new = []
            for a in vals:
                for b in rhs:
                    new.append(a / b if div else a * b)
            vals = _cap(new)
        return vals

    def unary(self):
        tok = self.peek()
        if tok in ("+", "-", "±"):
            self.eat()
            v = self.unary()
            if tok == "+":
                return v
            if tok == "-":
                return [-x for x in v]
            return _cap(v + [-x for x in v])
        return self.radical()

    def radical(self):
        tok = self.peek()
        if tok in ("√", "sqrt"):
            self.eat()
            arg = self.atom()
            out = []
            for x in arg:
                if not x.is_rat() or x.rat_val() < 0:
                    raise ParseError("unsupported radicand")
                out.append(sqrt_num(x.rat_val()))
            return _cap(out)
        return self.atom()

    def atom(self):
        tok = self.peek()
        if tok is None:
            raise ParseError("unexpected end")
        if tok == "(":
            self.eat()
            v = self.expr()
            if self.peek() != ")":
                raise ParseError("missing )")
            self.eat()
            return v
        if re.fullmatch(r"\d+\.\d+|\d+|\.\d+", tok):
            self.eat()
            return [Num.rat(F(tok))]
        raise ParseError(f"unexpected {tok!r}")


def parse_expr(s):
    """All values of an expression (± gives two); raises ParseError."""
    if not isinstance(s, str):
        raise ParseError("not text")
    toks = _tokenize(s)
    p = _Parser(toks)
    try:
        v = p.expr()
    except (ZeroDivisionError, ValueError) as e:
        raise ParseError(str(e))
    if p.i != len(toks):
        raise ParseError("trailing input")
    return v


_NO_SOL = {"無解", "无解", "無實數解", "沒有實數解", "無實數根", "沒有實數根", "無實根"}


def parse_root_set(s):
    if not isinstance(s, str):
        raise ParseError("not text")
    t = re.sub(r"[「」\"'。{}]", "", s).strip()
    if t in _NO_SOL:
        return frozenset()
    vals = set()
    for piece in re.split(r"[,;；、]|或|\bor\b", t.translate(_TR)):
        piece = piece.strip()
        if not piece:
            continue
        piece = re.sub(r"^[xX]\s*\d?\s*=\s*", "", piece)
        vals.update(parse_expr(piece))
    if not vals:
        raise ParseError("empty answer")
    return frozenset(vals)


def _norm_yn(s):
    t = str(s).strip().lower()
    if t in ("是", "對", "yes", "y", "true", "○"):
        return "是"
    if t in ("否", "不是", "錯", "no", "n", "false", "×"):
        return "否"
    return None


def _norm_disc(s):
    t = re.sub(r"\s+", "", str(s))
    return t if t in DISC_CHOICES else None


def check_part(mode, expected, given):
    try:
        if mode == "root_set":
            return parse_root_set(given) == parse_root_set(expected)
        if mode == "number":
            g = parse_expr(given)
            e = parse_expr(expected)
            return len(g) == 1 and len(e) == 1 and g[0] == e[0]
        if mode == "yes_no":
            return _norm_yn(given) == expected
        if mode == "discriminant_class":
            return _norm_disc(given) == expected
    except ParseError:
        return False
    return False


# --------------------------------------------------------------------------
# worked-solution helpers (original wording)
# --------------------------------------------------------------------------
def ex_axc(a, c, ans):
    a, c = F(a), F(c)
    u = -c / a
    return (f"移項並同除以 {fs(a)}，得 x² = {fs(u)}。開平方：x = ±√{sqarg(u)} = ±{sqtxt(u)}，"
            f"所以 x = {ans}。")


def ex_shift(k, h, r, ans):
    k, h, r = F(k), F(h), F(r)
    u = r / k
    s = ""
    if k != 1:
        s += f"兩邊同除以 {fs(k)}：({xshift(h)})² = {fs(u)}。"
    s += (f"開平方：{xshift(h)} = ±√{sqarg(u)} = ±{sqtxt(u)}，所以 x = {fs(-h)} ± {sqtxt(u)}，"
          f"即 x = {ans}。")
    return s


def ex_cs(a, b, c, ans):
    a, b, c = F(a), F(b), F(c)
    B, C = b / a, c / a
    L = []
    if a != 1:
        L.append(f"兩邊同除以 {fs(a)}：{poly_text(1, B, C)} = 0。")
    L.append(f"移項：{poly_text(1, B, 0)} = {fs(-C)}。")
    half = B / 2
    sq = half * half
    R = sq - C
    L.append(f"配方：兩邊同加 ({fs(half)})² = {fs(sq)}，得 {poly_text(1, B, sq)} = {fs(R)}，"
             f"即 ({xshift(half)})² = {fs(R)}。")
    if R < 0:
        L.append("右邊是負數，而平方不可能是負數，所以沒有實數解（無解）。")
    elif R == 0:
        L.append(f"({xshift(half)})² = 0，所以 x = {fs(-half)}（重根）。")
    else:
        L.append(f"開平方：{xshift(half)} = ±√{sqarg(R)} = ±{sqtxt(R)}，所以 x = {fs(-half)} ± {sqtxt(R)}，"
                 f"即 x = {ans}。")
    return "".join(L)


def ex_formula(a, b, c, ans):
    a, b, c = F(a), F(b), F(c)
    D = b * b - 4 * a * c
    s = (f"a = {fs(a)}，b = {fs(b)}，c = {fs(c)}。判別式 D = b² − 4ac = {pr(b)}² − 4×{pr(a)}×{pr(c)} "
         f"= {fs(D)}。")
    if D < 0:
        s += "D < 0，所以沒有實數解（無解）。"
    elif D == 0:
        s += f"D = 0，兩根相等：x = −b/(2a) = {fs(-b / (2 * a))}（重根只寫一次）。"
    else:
        s += (f"D > 0，x = (−b ± √D)/(2a) = ({fs(-b)} ± {sqtxt(D)})/{fs(2 * a)}，所以 x = {ans}。")
    return s


# --------------------------------------------------------------------------
# random helpers
# --------------------------------------------------------------------------
def _isq(n):
    return n >= 0 and math.isqrt(n) ** 2 == n


def _fsq(f):
    f = F(f)
    return f >= 0 and _isq(f.numerator) and _isq(f.denominator)


def _cls(a, b, c):
    D = F(b) * F(b) - 4 * F(a) * F(c)
    if D < 0:
        return "none"
    if D == 0:
        return "rep"
    return "rat" if _fsq(D) else "irr"


def _pick(pred, gen, n=20000):
    for _ in range(n):
        v = gen()
        if pred(v):
            return v
    raise RuntimeError("generator failed")


def _nonsq(rng, lo, hi):
    return _pick(lambda n: not _isq(n), lambda: rng.randint(lo, hi))


def _sgn(rng):
    return rng.choice([-1, 1])


def gen_irr(rng, avals, br, cr):
    t = _pick(lambda t: t[1] != 0 and t[2] != 0 and _cls(*t) == "irr",
              lambda: (rng.choice(avals), rng.randint(*br), rng.randint(*cr)))
    return tuple(F(x) for x in t)


def gen_none(rng, avals, br, cr):
    t = _pick(lambda t: t[1] != 0 and t[2] != 0 and _cls(*t) == "none",
              lambda: (rng.choice(avals), rng.randint(*br), rng.randint(*cr)))
    return tuple(F(x) for x in t)


def gen_rat(rng, pq, qr):
    def g():
        return (rng.choice(pq), rng.choice(pq), rng.randint(*qr), rng.randint(*qr))
    p, r, q, s = _pick(lambda t: t[2] != 0 and t[3] != 0 and F(t[2], t[0]) != F(t[3], t[1]), g)
    return F(p * r), F(-(p * s + q * r)), F(q * s)


def gen_rep(rng, ks, pq, qr):
    k, p, q = _pick(lambda t: t[2] != 0,
                    lambda: (rng.choice(ks), rng.choice(pq), rng.randint(*qr)))
    return F(k * p * p), F(-2 * k * p * q), F(k * q * q)


# --------------------------------------------------------------------------
# part constructors
# --------------------------------------------------------------------------
def X_ax(a, c):
    return lambda ans: ex_axc(a, c, ans)


def X_sh(k, h, r):
    return lambda ans: ex_shift(k, h, r, ans)


def X_cs(a, b, c):
    return lambda ans: ex_cs(a, b, c, ans)


def X_f(a, b, c):
    return lambda ans: ex_formula(a, b, c, ans)


def _root(text, a, b, c, ex, form="std"):
    a, b, c = F(a), F(b), F(c)
    ans = fmt_roots(solve(a, b, c))
    return {"mode": "root_set", "prompt": f"解方程式 {text}", "expected": ans,
            "givens": {"kind": "quad", "a": fs(a), "b": fs(b), "c": fs(c), "text": text, "form": form},
            "explanation": ex(ans)}


def _shift(k, h, r):
    k, h, r = F(k), F(h), F(r)
    return _root(shift_text(k, h, r), k, 2 * k * h, k * h * h - r, X_sh(k, h, r), "shift")


def _eq0(a, b, c, method):
    ex = X_cs(a, b, c) if method == "cs" else X_f(a, b, c)
    return _root(_std(a, b, c), a, b, c, ex)


def _num(prompt, expected, givens, expl):
    return {"mode": "number", "prompt": prompt, "expected": fs(expected), "givens": givens,
            "explanation": expl}


def _yn(prompt, truth, givens, expl):
    return {"mode": "yes_no", "prompt": prompt, "expected": "是" if truth else "否",
            "givens": givens, "explanation": expl}


# --------------------------------------------------------------------------
# builders (one per operation)
# --------------------------------------------------------------------------
def b01(rng):
    s = rng.randint(2, 12)
    p1 = _root(f"x² = {s * s}", 1, 0, -s * s, X_ax(1, -s * s), "eq")
    p2 = _shift(1, _sgn(rng) * rng.randint(1, 9), rng.randint(2, 9) ** 2)
    p3 = _shift(1, _sgn(rng) * rng.randint(1, 9), _nonsq(rng, 2, 40))
    return {"header": "利用平方根的概念，解下列一元二次方程式。", "parts": [p1, p2, p3]}


def b02(rng):
    s = rng.randint(2, 6)
    n = s * s * rng.choice([2, 3, 5, 6, 7])
    p1 = _root(f"x² = {n}", 1, 0, -n, X_ax(1, -n), "eq")
    p2 = _shift(1, -rng.randint(1, 9), rng.randint(3, 12) ** 2)
    p3 = _shift(1, -rng.randint(1, 9), _nonsq(rng, 2, 60))
    return {"header": "利用開平方求下列方程式的解（答案請化成最簡根式）。", "parts": [p1, p2, p3]}


def _eq_const(rng, irrational):
    """x^2 + c = d with x^2 = d - c."""
    c = rng.randint(2, 20)
    if irrational:
        if rng.random() < 0.5:
            n = rng.randint(2, 6) ** 2 * rng.choice([2, 3, 5, 6, 7])
        else:
            n = _nonsq(rng, 5, 80)
    else:
        n = rng.choice([rng.randint(2, 12) ** 2, _nonsq(rng, 2, 60)])
    d = c + n
    return _root(f"x² + {c} = {d}", 1, 0, c - d, X_ax(1, c - d), "eq")


def _nonmonic_sq(rng, irrational):
    k = rng.choice([2, 3, 4, 5, 8, 9])
    if irrational:
        r = _pick(lambda r: not _fsq(F(r, k)), lambda: rng.randint(2, 60))
    else:
        if k in (4, 9) and rng.random() < 0.5:
            r = rng.randint(2, 12) ** 2
        else:
            r = k * rng.randint(2, 12) ** 2
    m = rng.randint(1, min(9, r - 1))
    t = r - m
    return _root(f"{k}x² - {m} = {t}", k, 0, -r, X_ax(k, -r), "eq")


def b03(rng):
    return {"header": "先移項，再利用平方根的概念解下列方程式。",
            "parts": [_eq_const(rng, rng.random() < 0.5), _nonmonic_sq(rng, rng.random() < 0.5)]}


def b04(rng):
    n = rng.randint(3, 9) ** 2 * rng.choice([2, 3, 5, 6, 7])
    p1 = _root(_std(1, 0, -n), 1, 0, -n, X_ax(1, -n), "std")
    return {"header": "先移項，再利用平方根的概念解下列方程式（答案請化成最簡根式）。",
            "parts": [p1, _nonmonic_sq(rng, True)]}


def _cs_const(b, prompt):
    b = F(b)
    v = (b / 2) ** 2
    return _num(prompt, v, {"kind": "cs_const", "b": fs(b), "text": poly_text(1, b, 0)},
                f"一次項係數 {fs(b)} 的一半是 {fs(b / 2)}，所以 □ = {pr(b / 2)}² = {fs(v)}。")


def _cs_center(b, prompt):
    b = F(b)
    return _num(prompt, b / 2, {"kind": "cs_center", "b": fs(b), "text": poly_text(1, b, 0)},
                f"(x + △)² = x² + 2△x + △²，比較一次項得 2△ = {fs(b)}，所以 △ = {fs(b / 2)}。")


def b05(rng):
    b1 = _sgn(rng) * 2 * rng.randint(2, 10)
    b2 = _sgn(rng) * rng.choice([3, 5, 7, 9, 11, 13])
    return {"header": "補上適當的常數，使下列式子成為完全平方式。",
            "parts": [_cs_const(b1, f"要使 {poly_text(1, b1, 0)} + □ 成為完全平方式，□ 應填入多少？"),
                      _cs_const(b2, f"要使 {poly_text(1, b2, 0)} + □ 成為完全平方式，□ 應填入多少？")]}


def _frac_b(rng):
    while True:
        b = F(_sgn(rng) * rng.randint(1, 7), rng.choice([2, 3, 4, 5]))
        if b.denominator > 1:
            return b


def b06(rng):
    b1 = _sgn(rng) * 2 * rng.randint(2, 9)
    b2 = _frac_b(rng)
    parts = []
    for b in (b1, b2):
        t = poly_text(1, b, 0)
        parts.append(_cs_const(b, f"{t} + □ = (x + △)²，求 □ 的值。"))
        parts.append(_cs_center(b, f"{t} + □ = (x + △)²，求 △ 的值。"))
    return {"header": "將下列各式配成完全平方式 (x + △)²，並填出空格中的數。", "parts": parts}


def _monic_irr(rng, even):
    if even:
        m = rng.randint(1, 6)
        b = _sgn(rng) * 2 * m
    else:
        b = _sgn(rng) * rng.choice([1, 3, 5, 7, 9])
    c = _pick(lambda c: c != 0 and (b * b - 4 * c) > 0 and not _isq(b * b - 4 * c),
              lambda: rng.randint(-20, 12))
    return F(1), F(b), F(c)


def b07(rng):
    p1 = _eq0(*_monic_irr(rng, True), "cs")
    p2 = _eq0(*_monic_irr(rng, False), "cs")
    return {"header": "利用配方法解下列一元二次方程式（答案請化成最簡根式）。", "parts": [p1, p2]}


def _monic_pos(rng):
    if rng.random() < 0.5:
        r1, r2 = _pick(lambda t: t[0] != t[1] and t[0] * t[1] != 0 and t[0] + t[1] != 0,
                       lambda: (rng.randint(-8, 8), rng.randint(-8, 8)))
        return F(1), F(-(r1 + r2)), F(r1 * r2)
    return gen_irr(rng, [1], (-10, 10), (-12, 12))


def b08(rng):
    p1 = _eq0(*_monic_pos(rng), "cs")
    a, b, c = _pick(lambda t: t[1] != 0, lambda: _monic_pos(rng))
    if rng.random() < 0.5:
        text = f"{poly_text(1, b, 0)} = {fs(-c)}"
    else:
        text = f"x² = {poly_text(0, -b, -c)}"
    p2 = _root(text, a, b, c, X_cs(a, b, c), "eq")
    return {"header": "利用配方法解下列方程式（需要時先整理成標準式）。", "parts": [p1, p2]}


def b09(rng):
    r1 = rng.randint(10, 30)
    r2 = _pick(lambda v: v != r1, lambda: rng.randint(10, 30))
    return {"header": "利用配方法解下列一元二次方程式。",
            "parts": [_eq0(1, -(r1 + r2), r1 * r2, "cs")]}


def b10(rng):
    r1 = -rng.randint(8, 30)
    r2 = rng.randint(8, 30)
    if rng.random() < 0.5:
        r1, r2 = r2, r1
    return {"header": "利用配方法解下列一元二次方程式。",
            "parts": [_eq0(1, -(r1 + r2), r1 * r2, "cs")]}


def _nm_triplet(rng, avals, br, cr):
    p1 = _eq0(*gen_irr(rng, avals, br, cr), "cs")
    a, b, c = _pick(lambda t: t[0] > 1, lambda: gen_rep(rng, [1, 2, 3], [1, 2], (-6, 6)))
    p2 = _eq0(a, b, c, "cs")
    p3 = _eq0(*gen_none(rng, avals, br, (1, 12)), "cs")
    return [p1, p2, p3]


def b11(rng):
    return {"header": "利用配方法解下列方程式；若沒有實數解，請填「無解」。",
            "parts": _nm_triplet(rng, [2, 3], (-9, 9), (-9, 9))}


def b12(rng):
    return {"header": "利用配方法解下列方程式；若沒有實數解，請填「無解」。",
            "parts": _nm_triplet(rng, [2, 3, 4, 5, 6], (-12, 12), (-12, 12))}


def b13(rng):
    kinds = ["rep", "pos", "none"]
    rng.shuffle(kinds)
    parts = []
    names = {"rep": "兩根相等", "pos": "兩個相異的根", "none": "無解"}
    for k in kinds:
        if k == "rep":
            a, b, c = gen_rep(rng, [1, 2, 3], [1, 2, 3], (-6, 6))
        elif k == "pos":
            if rng.random() < 0.5:
                a, b, c = gen_irr(rng, [1, 2, 3], (-9, 9), (-9, 9))
            else:
                a, b, c = gen_rat(rng, [1, 2], (-6, 6))
        else:
            a, b, c = gen_none(rng, [1, 2, 3], (-8, 8), (1, 10))
        D = b * b - 4 * a * c
        text = _std(a, b, c)
        parts.append({"mode": "discriminant_class", "prompt": f"方程式 {text} 的根屬於哪一類？",
                      "expected": names[k],
                      "givens": {"kind": "disc", "a": fs(a), "b": fs(b), "c": fs(c), "text": text},
                      "explanation": f"D = b² − 4ac = {pr(b)}² − 4×{pr(a)}×{pr(c)} = {fs(D)}，"
                                     f"所以{names[k]}。"})
    return {"header": "先算判別式 D = b² − 4ac，再判斷各方程式的根。", "parts": parts}


def b14(rng):
    p1 = _eq0(*gen_irr(rng, [1, 2, 3], (-9, 9), (-9, 9)), "f")
    a, b, c = _pick(lambda t: t[0] > 1, lambda: gen_rat(rng, [1, 2, 3], (-6, 6)))
    return {"header": "利用公式解解下列方程式。", "parts": [p1, _eq0(a, b, c, "f")]}


def b15(rng):
    p1 = _eq0(*gen_rat(rng, [1, 2], (-9, 9)), "f")
    p2 = _eq0(*gen_irr(rng, [1, 2, 3], (-15, 15), (-12, 12)), "f")
    return {"header": "利用公式解解下列方程式。", "parts": [p1, p2]}


def b16(rng):
    p1 = _eq0(*gen_rep(rng, [1, 2, 3], [1, 2, 3], (-6, 6)), "f")
    p2 = _eq0(*gen_none(rng, [1, 2, 3], (-8, 8), (1, 12)), "f")
    return {"header": "利用公式解解下列方程式；若沒有實數解，請填「無解」。", "parts": [p1, p2]}


def b17(rng):
    def bval():
        if rng.random() < 0.5:
            return F(_sgn(rng) * rng.choice([1, 3, 5, 7, 9]))
        return F(_sgn(rng) * rng.choice([1, 3, 5, 7, 9]), 2)
    b1 = bval()
    p1 = _eq0(1, b1, b1 * b1 / 4, "f")
    b2, c2 = _pick(lambda t: t[1].denominator != 1,
                   lambda: (lambda b: (b, b * b / 4 + F(rng.randint(1, 9), 16)))(bval()))
    p2 = _eq0(1, b2, c2, "f")
    return {"header": "利用公式解解下列方程式；若沒有實數解，請填「無解」。", "parts": [p1, p2]}


def _neg_lead(rng, avals, br, cr, q):
    if rng.random() < 0.5:
        a, b, c = gen_irr(rng, avals, br, cr)
    else:
        a, b, c = gen_rat(rng, [1, 2, 3], q)
    return -a, -b, -c


def b18(rng):
    a, b, c = _neg_lead(rng, [1, 2, 3, 4], (-9, 9), (-9, 9), (-6, 6))
    return {"header": "利用公式解解下列方程式。", "parts": [_eq0(a, b, c, "f")]}


def b19(rng):
    a, b, c = _neg_lead(rng, [1, 2, 3, 4, 5], (-12, 12), (-12, 12), (-8, 8))
    text = f"{poly_text(0, b, c)} = {poly_text(-a, 0, 0)}"
    return {"header": "利用公式解解下列方程式（需要時先整理成標準式）。",
            "parts": [_root(text, a, b, c, X_f(a, b, c), "eq")]}


def b20(rng):
    if rng.random() < 0.5:
        m = rng.randint(1, 8)
        b = _sgn(rng) * 2 * m
        k = F(m * m)
        sym, real = (F(1), F(b), "k"), (F(1), F(b), k)
    else:
        t = rng.randint(1, 4)
        s = _sgn(rng) * rng.randint(1, 4)
        b, c = 2 * t * s, t * t
        k = F(s * s)
        sym, real = ("k", F(b), F(c)), (k, F(b), F(c))
    text = _std(*sym)
    sa = sym[0] if isinstance(sym[0], str) else fs(sym[0])
    sc = sym[2] if isinstance(sym[2], str) else fs(sym[2])
    g = {"a": sa, "b": fs(sym[1]), "c": sc, "text": text}
    A_ = sa if isinstance(sym[0], str) else pr(sym[0])
    C_ = sc if isinstance(sym[2], str) else pr(sym[2])
    D_txt = f"D = {pr(real[1])}² − 4×{A_}×{C_}"
    p1 = _num(f"若方程式 {text} 有兩個相等的實數根，則 k = ？",
              k, dict(g, kind="param_zero_disc"),
              f"兩根相等時 D = 0。{D_txt} = 0，解得 k = {fs(k)}。")
    ans = fmt_roots(solve(*real))
    p2 = {"mode": "root_set", "prompt": f"承上題，當 k = {fs(k)} 時，方程式 {text} 的根為何？",
          "expected": ans, "givens": dict(g, kind="quad_param", param_part="part_1"),
          "explanation": f"代入 k = {fs(k)}，方程式為 {_std(*real)}。" + ex_formula(*real, ans)}
    return {"header": "利用判別式 D = b² − 4ac 解下列問題。", "parts": [p1, p2]}


def b21(rng):
    a = rng.randint(1, 5)
    b = _sgn(rng) * rng.randint(1, 12)
    q = F(b * b, 4 * a)
    kmax = math.ceil(q) - 1
    text = _std(a, b, "k")
    return {"header": "利用判別式 D = b² − 4ac 解下列問題。",
            "parts": [_num(f"若方程式 {text} 有兩個相異的實數根，則整數 k 最大是多少？", kmax,
                           {"kind": "param_two_roots", "a": str(a), "b": str(b), "text": text},
                           f"兩個相異實根需 D > 0：{b}² − 4×{a}×k > 0，即 k < {fs(q)}。"
                           f"k 必須嚴格小於 {fs(q)}，所以最大整數 k = {kmax}。")]}


def b22(rng):
    h = _sgn(rng) * rng.randint(1, 9)
    n = _nonsq(rng, 2, 30)
    kind = rng.choice(["ok", "plus", "sign", "noshift"])
    center = -h if kind in ("ok", "plus") else (h if kind == "sign" else 0)
    pm = kind != "plus"
    claim = ("" if center == 0 else str(center)) + ("±" if pm else "+") + f"√{n}"
    truth = center == -h and pm
    text = shift_text(1, h, n)
    roots = fmt_roots(solve(1, 2 * h, h * h - n))
    return {"header": "判斷下列解方程式的寫法是否正確。",
            "parts": [_yn(f"解方程式 {text}，小明寫出答案「x = {claim}」。小明的答案完整且正確嗎？", truth,
                          {"kind": "claim_roots", "a": "1", "b": str(2 * h), "c": str(h * h - n),
                           "text": text, "center": str(center), "radicand": n, "pm": pm},
                          f"開平方得 {xshift(h)} = ±√{n}，所以 x = {roots}（兩個解，且平移量為 {-h}）。")]}


def b23(rng):
    p = rng.randint(1, 4)
    q = _sgn(rng) * rng.randint(1, 6)
    a, b, c = p * p, 2 * p * q, q * q
    truth = rng.random() < 0.5
    if not truth:
        if rng.random() < 0.5:
            c += rng.choice([-2, -1, 1, 2, 3])
        else:
            b += rng.choice([-2, -1, 1, 2])
    D = b * b - 4 * a * c
    text = poly_text(a, b, c)
    return {"header": "判斷下列多項式是否為完全平方式（可寫成 (px + q)² 的形式）。",
            "parts": [_yn(f"{text} 是完全平方式嗎？", D == 0,
                          {"kind": "perfect_square", "a": str(a), "b": str(b), "c": str(c), "text": text},
                          f"判別式 D = {b}² − 4×{a}×{c} = {D}，" +
                          ("D = 0 且 a 是完全平方數，所以是完全平方式。" if D == 0
                           else "D ≠ 0，所以不是完全平方式。"))]}


def b24(rng):
    b = _sgn(rng) * rng.randint(1, 12)
    half2 = F(b, 2) ** 2
    kind = rng.choice(["positive", "negative", "value", "value"])
    t = poly_text(1, b, 0)
    if kind == "positive":
        claim, truth, val = "□ 一定是正數", True, ""
    elif kind == "negative":
        claim, truth, val = "□ 可以是負數", False, ""
    else:
        v = rng.choice([half2, -half2, half2 + rng.randint(1, 3)])
        claim, truth, val = f"□ 可以填 {fs(v)}", v == half2, fs(v)
    return {"header": "判斷下列說法是否正確。",
            "parts": [_yn(f"在 {t} + □ 的空格中填入一個數，使它成為完全平方式。小華說：「{claim}。」小華說得對嗎？",
                          truth,
                          {"kind": "missing_const", "b": str(b), "claim": kind, "value": val, "text": t},
                          f"空格必須是 (b/2)² = ({fs(F(b, 2))})² = {fs(half2)}，唯一且為正數。")]}


def _dclass(D):
    return "none" if D < 0 else ("one" if D == 0 else "two")


_CONC = {"none": "沒有實數解", "one": "有兩個相等的實數解", "two": "有兩個相異的實數解"}


def b25(rng):
    target = rng.choice(["none", "none", "two", "one"])
    if target == "none":
        a, b, c = gen_none(rng, [1, 2, 3], (-8, 8), (1, 10))
    elif target == "one":
        a, b, c = gen_rep(rng, [1, 2], [1, 2], (-6, 6))
    else:
        a, b, c = gen_irr(rng, [1, 2, 3], (-8, 8), (-8, 8))
    a, b, c = int(a), int(b), int(c)
    D = b * b - 4 * a * c
    mode = rng.choice(["ok", "badD", "badconc"])
    Dc, conc = D, _dclass(D)
    if mode == "badD":
        Dc = b * b + 4 * a * c
        if Dc == D:
            Dc = D + 4
        conc = _dclass(Dc)
    elif mode == "badconc":
        conc = rng.choice([k for k in _CONC if k != _dclass(D)])
    truth = Dc == D and conc == _dclass(D)
    text = _std(a, b, c)
    return {"header": "判斷下列計算與結論是否正確。",
            "parts": [_yn(f"方程式 {text} 的判別式為 D，小芳算出 D = {Dc}，並因此判斷此方程式{_CONC[conc]}。"
                          f"小芳的計算與判斷都正確嗎？", truth,
                          {"kind": "disc_claim", "a": str(a), "b": str(b), "c": str(c), "text": text,
                           "claimed_D": str(Dc), "claim_class": conc},
                          f"D = b² − 4ac = {pr(b)}² − 4×{pr(a)}×{pr(c)} = {D}，D "
                          + ("< 0" if D < 0 else ("= 0" if D == 0 else "> 0"))
                          + f"，所以此方程式{_CONC[_dclass(D)]}。")]}


def b26(rng):
    a, b, c = gen_irr(rng, [1, 2, 3], (-9, 9), (-9, 9))
    D = b * b - 4 * a * c
    if rng.random() < 0.5:
        den = 2 * a
    else:
        den = rng.choice([x for x in (a, 4 * a, F(2), a * a) if x != 2 * a])
    text = _std(a, b, c)
    return {"header": "判斷下列公式解的寫法是否正確。",
            "parts": [_yn(f"用公式解解 {text} 時，某同學寫出 x = ({fs(-b)} ± √{fs(D)}) / {fs(den)}。"
                          f"其中分母 {fs(den)} 的寫法正確嗎？（分子已確認無誤）", den == 2 * a,
                          {"kind": "formula_denominator", "a": fs(a), "b": fs(b), "c": fs(c), "text": text,
                           "claimed_den": fs(den)},
                          f"公式 x = (−b ± √D)/(2a) 的分母是 2a = 2×{pr(a)} = {fs(2 * a)}。")]}


def b27(rng):
    parts = []
    for b in (_sgn(rng) * 2 * rng.randint(2, 9), _sgn(rng) * rng.choice([3, 5, 7, 9, 11])):
        rhs = rng.randint(1, 30)
        t = f"{poly_text(1, b, 0)} = {rhs}"
        pre = f"以配方法解 {t} 時，兩邊同加 □，左邊就能寫成 (x + △)²，"
        k1 = _cs_const(b, pre + "求 □ 的值。")
        k2 = _cs_center(b, pre + "求 △ 的值。")
        for k in (k1, k2):
            k["givens"]["text"] = t
        parts += [k1, k2]
    return {"header": "配方法填空。", "parts": parts}


def b28(rng):
    n = rng.choice([rng.randint(2, 12) ** 2, _nonsq(rng, 2, 60)])
    p1 = _root(f"x² = {n}", 1, 0, -n, X_ax(1, -n), "eq")
    k = rng.choice([2, 3, 4, 5])
    r = k * rng.choice([rng.randint(2, 9) ** 2, _nonsq(rng, 2, 30)])
    p2 = _shift(k, _sgn(rng) * rng.randint(1, 8), r)
    r1 = rng.randint(10, 25)
    r2 = -rng.randint(8, 25)
    p3 = _eq0(1, -(r1 + r2), r1 * r2, "cs")
    p4 = _eq0(*gen_irr(rng, [1, 2, 3], (-12, 12), (-12, 12)), "f")
    p5 = _eq0(*gen_rep(rng, [1, 2, 3], [1, 2, 3], (-6, 6)), "f")
    p6 = _eq0(*gen_none(rng, [1, 2, 3], (-8, 8), (1, 12)), "f")
    return {"header": "解下列方程式；若沒有實數解，請填「無解」。", "parts": [p1, p2, p3, p4, p5, p6]}


def b29(rng):
    b = _sgn(rng) * rng.randint(0, 12)
    c = rng.randint(1, 9)
    q = F(b * b, 4 * c)
    amin = q.numerator // q.denominator + 1
    text = _std("a", b, c)
    return {"header": "利用判別式解下列問題。",
            "parts": [_num(f"若方程式 {text} 沒有實數解（a 為整數且 a ≠ 0），則 a 的最小值是多少？", amin,
                           {"kind": "param_no_roots", "b": str(b), "c": str(c), "text": text},
                           f"沒有實數解需 D < 0：{b}² − 4×a×{c} < 0，即 a > {fs(q)}。"
                           f"a 必須嚴格大於 {fs(q)}，所以最小的整數 a = {amin}。")]}


def b30(rng):
    m = rng.randint(2, 5)
    b = _sgn(rng) * 2 * m
    c = -rng.randint(1, m * m - 1)
    h = F(b, 2)
    R = m * m - c   # correct radicand (b/2)^2 - c
    S = c + m * m   # radicand after the sign error
    eq = _std(1, b, c)
    tA = [f"{poly_text(1, b, 0)} = {-c}",
          f"{poly_text(1, b, h * h)} = {fs(-c + h * h)}",
          f"({xshift(b)})² = {R}",
          f"{xshift(b)} = ±√{R}",
          f"x = {-b} ± √{R}"]
    tB = [f"{poly_text(1, b, 0)} = {c}",
          f"{poly_text(1, b, h * h)} = {fs(c + h * h)}",
          f"({xshift(h)})² = {S}",
          f"{xshift(h)} = ±√{S}",
          f"x = {fs(-h)} ± √{S}"]
    body = (f"方程式：{eq}。兩位同學各自解題，過程如下。\n甲的解法：\n"
            + "\n".join(f"  第 {i} 行：{s}" for i, s in enumerate(tA, 1))
            + "\n乙的解法：\n" + "\n".join(f"  第 {i} 行：{s}" for i, s in enumerate(tB, 1)))
    true_set = frozenset(solve(1, b, c))
    ca = frozenset({Num.rat(-b) + sqrt_num(R), Num.rat(-b) - sqrt_num(R)})
    cb = frozenset({Num.rat(-h) + sqrt_num(S), Num.rat(-h) - sqrt_num(S)})
    ans = fmt_roots(solve(1, b, c))
    gA = {"kind": "worked", "which": "A", "a": "1", "b": str(b), "c": str(c), "text": eq,
          "claimed_center": str(-b), "claimed_radicand": str(R)}
    gB = {"kind": "worked", "which": "B", "a": "1", "b": str(b), "c": str(c), "text": eq,
          "claimed_center": fs(-h), "claimed_radicand": str(S)}
    parts = [
        _yn("甲的解法完全正確嗎？", ca == true_set, gA,
            f"甲最後的根是 {-b} ± √{R}，與正確的根不同。"),
        _yn("乙的解法完全正確嗎？", cb == true_set, gB,
            f"乙最後的根是 {fs(-h)} ± √{S}，與正確的根不同。"),
        {"mode": "root_set", "prompt": f"請寫出方程式 {eq} 的正確解。", "expected": ans,
         "givens": {"kind": "quad", "a": "1", "b": str(b), "c": str(c), "text": eq, "form": "std"},
         "explanation": ex_cs(1, b, c, ans)},
    ]
    ref = (f"甲的第一個錯誤在第 3 行：第 2 行配方正確，但左邊的完全平方式應是 ({xshift(h)})²，"
           f"也就是要用「一次項係數的一半 {fs(h)}」，甲卻寫成 ({xshift(b)})²。"
           f"乙的第一個錯誤在第 1 行：移項時常數項 {c} 要變號，應得 {poly_text(1, b, 0)} = {-c}，"
           f"乙卻寫成 {c}。正確解答：" + ex_cs(1, b, c, ans))
    return {"header": "下面是兩位同學對同一個方程式的解法，請判斷並求出正確答案。", "body": body,
            "parts": parts, "reference": {"first_error_line": {"part_1": 3, "part_2": 1},
                                          "correct_roots": ans, "text": ref}}


_BUILDERS = {i: globals()[f"b{i:02d}"] for i in range(1, 31)}

_HELP = {
    "root_set": ("【作答說明】求方程式的解：若有兩個相異的實數根，請用逗號分開（例如 -2, 5），"
                 "或寫成 ± 的形式（例如 3±√2、(1±√5)/2）；兩根相等（重根）只需寫一次；"
                 "若沒有實數解，請填「無解」。含根號的答案請寫成最簡根式，不能用近似值；"
                 "整數、分數或有限小數皆可。"),
    "number": "【作答說明】數值題請填整數、分數或小數（例如 25/4 或 6.25）。",
    "yes_no": "【作答說明】判斷題請選「是」或「否」。",
    "discriminant_class": "【作答說明】請從「兩個相異的根」「兩根相等」「無解」三個選項中選一個。",
}


# --------------------------------------------------------------------------
# envelope
# --------------------------------------------------------------------------
def _sonnet_Build(seed, domain_operation):
    op = _resolve(domain_operation)
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed must be int")
    rng = random.Random(f"{DOMAIN_KEY}|{op['operation']}|{seed}")
    spec = _BUILDERS[op["order"]](rng)
    parts = spec["parts"]
    if [p["mode"] for p in parts] != [f["mode"] for f in op["fields"]]:
        raise AssertionError("field modes differ from contract")
    lines = [spec["header"]]
    if spec.get("body"):
        lines.append(spec["body"])
    for m in ("root_set", "number", "yes_no", "discriminant_class"):
        if any(p["mode"] == m for p in parts):
            lines.append(_HELP[m])
    for i, p in enumerate(parts, 1):
        lines.append(f"({i}) {p['prompt']}")
    qt = "\n".join(lines)
    fields, answer, givens, prompts, expl = [], {}, {}, {}, []
    for i, (p, f) in enumerate(zip(parts, op["fields"]), 1):
        key = f["key"]
        fd = {"key": key, "mode": p["mode"]}
        if p["mode"] == "number":
            fd["rational_checker"] = "numeric_equivalence"
        elif p["mode"] == "yes_no":
            fd["buttons"] = list(YES_NO)
        elif p["mode"] == "discriminant_class":
            fd["choices"] = list(DISC_CHOICES)
        else:
            fd["checker"] = "root_set_exact_unordered"
        fields.append(fd)
        answer[key] = p["expected"]
        givens[key] = p["givens"]
        prompts[key] = p["prompt"]
        expl.append(f"({i}) {p['explanation']}")
    env = {
        "domain_key": DOMAIN_KEY,
        "operation": op["operation"],
        "order": op["order"],
        "skill_id": op["skill_id"],
        "source_anchor_id": op["source_anchor_id"],
        "source_kind": op["source_kind"],
        "stage": op["stage"],
        "assessment_position": op["assessment_position"],
        "grading": op["grading"],
        "seed": seed,
        "question_text": qt,
        "question": qt,
        "fields": fields,
        "prompts": prompts,
        "givens": givens,
        "answer": dict(answer),
        "correct_answer": dict(answer),
        "explanation": "\n".join(expl),
        "explanation_visibility": "after_grade",
    }
    if spec.get("reference"):
        env["reference"] = spec["reference"]
    return env


def _sonnet_Generate(order, seed):
    return _sonnet_Build(seed, _resolve(order)["operation"])


def _sonnet_adapt(envelope):
    payload = {
        "domain_key": envelope["domain_key"],
        "operation": envelope["operation"],
        "skill_id": envelope["skill_id"],
        "source_anchor_id": envelope["source_anchor_id"],
        "stage": envelope["stage"],
        "grading": envelope["grading"],
        "question_text": envelope["question_text"],
        "question": envelope["question"],
        "fields": [dict(f) for f in envelope["fields"]],
        "answer": dict(envelope["answer"]),
        "correct_answer": dict(envelope["correct_answer"]),
        "explanation": envelope["explanation"],
        "explanation_visibility": "after_grade",
        "hide_until_graded": ["answer", "correct_answer", "explanation", "reference"],
    }
    if "reference" in envelope:
        payload["reference"] = envelope["reference"]
    return payload


def student_view(envelope):
    return {"operation": envelope["operation"], "question_text": envelope["question_text"],
            "question": envelope["question"], "fields": [dict(f) for f in envelope["fields"]]}


def grade(envelope, answers):
    parts = {}
    for f in envelope["fields"]:
        key = f["key"]
        parts[key] = check_part(f["mode"], envelope["correct_answer"][key], (answers or {}).get(key, ""))
    out = {"correct": all(parts.values()), "parts": parts, "explanation": envelope["explanation"]}
    if "reference" in envelope:
        out["reference"] = envelope["reference"]
    return out


def _eval_poly(a, b, c, x):
    return Num.rat(a) * x * x + Num.rat(b) * x + Num.rat(c)


def _sonnet_Validate(envelope):
    errs = []
    try:
        op = _resolve(envelope["operation"])
        rebuilt = _sonnet_Build(envelope["seed"], op["operation"])
    except Exception as e:  # noqa: BLE001
        return [f"cannot rebuild: {e}"]
    if rebuilt != envelope:
        errs.append("envelope differs from deterministic rebuild")
    if envelope.get("answer") != envelope.get("correct_answer"):
        errs.append("answer and correct_answer differ")
    if [(f["key"], f["mode"]) for f in envelope.get("fields", [])] != \
            [(f["key"], f["mode"]) for f in op["fields"]]:
        errs.append("fields differ from contract")
    qt = envelope.get("question_text", "")
    if envelope.get("explanation", "\0") in qt:
        errs.append("explanation leaked in question")
    for f in envelope.get("fields", []):
        key, mode = f["key"], f["mode"]
        exp = envelope["answer"].get(key)
        g = envelope["givens"].get(key, {})
        if mode == "root_set":
            try:
                rs = parse_root_set(exp)
            except ParseError:
                errs.append(f"{key}: unparsable root set")
                continue
            if g.get("kind") == "quad":
                a, b, c = F(g["a"]), F(g["b"]), F(g["c"])
                if rs != frozenset(solve(a, b, c)):
                    errs.append(f"{key}: root set differs from solver")
                for r in rs:
                    if _eval_poly(a, b, c, r).t:
                        errs.append(f"{key}: root does not satisfy equation")
                if (not rs) != (b * b - 4 * a * c < 0):
                    errs.append(f"{key}: 無解 used incorrectly")
                if fmt_roots(sorted(rs, key=_fv)) != exp:
                    errs.append(f"{key}: answer not canonical")
        elif mode == "number":
            try:
                v = parse_expr(exp)
            except ParseError:
                errs.append(f"{key}: unparsable number")
                continue
            if len(v) != 1 or not v[0].is_rat():
                errs.append(f"{key}: number not rational")
        elif mode == "yes_no":
            if exp not in YES_NO:
                errs.append(f"{key}: bad yes/no")
        elif mode == "discriminant_class":
            if exp not in DISC_CHOICES:
                errs.append(f"{key}: bad discriminant class")
        if exp is not None and len(exp) >= 4 and exp in envelope.get("prompts", {}).get(key, ""):
            errs.append(f"{key}: answer visible in prompt")
    return errs


__all__ = ["SCOPE", "SKILLS", "OPERATIONS", "DOMAIN_KEY", "anchor", "skill_for", "stage_for",
           "Build", "Generate", "Validate", "adapt", "student_view", "grade", "check_part",
           "parse_root_set", "parse_expr", "solve", "fmt_roots", "ParseError"]


import json
_RAW_GENERATE=_sonnet_Generate
_RAW_OP_LIST=[x["operation"] for x in _sonnet_OPERATIONS]
def _HOST_REFERENCE(q):return q["explanation"]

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
            p.update(checker="choice_label_checker",input_type="select",equivalence_type="choice_label",choices=["A","B","C"])
            answer[p["key"]]={"兩個相異的根":"A","兩根相等":"B","無解":"C"}[answer[p["key"]]]
        else:p.update(checker="text_short_checker",input_type="text",equivalence_type="normalized_string",required_form="junior_no_solution" if mode=="no_solution" else "")
        p["checker_key"]=p["checker"];parts.append(p)
    text=q["question_text"];ref=_HOST_REFERENCE(q)
    if any(p["mode"]=="discriminant_class" for p in parts):text+="\n(A) 兩個相異的根 (B) 兩根相等 (C) 無解"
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
