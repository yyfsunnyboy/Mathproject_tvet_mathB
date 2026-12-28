"""candidate_22 -- MathB generator candidate for junior_high 數學2上 2-2 根式的運算.

Domain: junior_high.kangxuan_2up_22_radical_operations (37 operations, src01..src37).
Python stdlib only.  Exact arithmetic: a radical value is a dict
{squarefree radicand r: Fraction coefficient} with r == 1 for the rational part.

STATUS: written without execution.  UNTESTED until the host runs test_candidate_22.py.

Public API
    _META                       ordered metadata for the 37 operations
    make_seed_envelope(op, seed)     -> strict seed envelope
    validate_seed_envelope(env, op)  -> validated copy (ValueError otherwise)
    generate(op, envelope)           -> payload dict (JSON types only)
    validate_payload(payload)        -> payload (ValueError otherwise; regenerates and compares)
    grade_part(payload, key, text)   -> bool
    parse_simplest(text)             -> exact radical map, or ValueError if not simplest form
    check_simplest_radical(text, exact) -> bool
"""
from __future__ import annotations

import random
import json
import re
from fractions import Fraction
from math import gcd, isqrt

DOMAIN_KEY = "junior_high.kangxuan_2up_22_radical_operations"
ENVELOPE_SCHEMA = "mathb.seed_envelope.v1"
MAX_SEED = 2 ** 32 - 1

# --------------------------------------------------------------------------
# operation table (mirrors 2-2.contract.json; the tests compare against the file)
# --------------------------------------------------------------------------
_CODES = {
    1: "RRR", 2: "RRR", 3: "RRR", 4: "RRR", 5: "RRR", 6: "RRR", 7: "M", 8: "RRR",
    9: "RRR", 10: "RR", 11: "RR", 12: "RR", 13: "RR", 14: "M", 15: "RRR", 16: "RR",
    17: "RRRR", 18: "RRR", 19: "RR", 20: "RR", 21: "RRR", 22: "RR", 23: "RR",
    24: "RR", 25: "RR", 26: "RR", 27: "Y", 28: "Y", 29: "Y", 30: "Y", 31: "Y",
    32: "A", 33: "A", 34: "RRRRRR", 35: "RR", 36: "R", 37: "YYR",
}
_MODE = {"R": "simplest_radical", "M": "multi_choice", "Y": "yes_no", "A": "A_D"}
_EXAMPLES = {1, 3, 5, 8, 10, 12, 15, 17, 19, 21, 23, 25}
_IN_CLASS = {2, 4, 6, 7, 9, 11, 13, 14, 16, 18, 20, 22, 24, 26}
_BASIC_SKILL = set(range(1, 14)) | {27, 28, 31, 32}
_SKILL_B = "jh_數學2上_BasicPropertiesOfRadicalOperations"
_SKILL_F = "jh_數學2上_FourOperationsOfRadicals"


def _build_table():
    table = {}
    counters = {"example": 0, "in_class_practice": 0, "exercise": 0}
    for order in range(1, 38):
        if order in _EXAMPLES:
            kind, grp, stage = "textbook_example", "example", "basic"
        elif order in _IN_CLASS:
            kind, grp, stage = "in_class_practice", "in_class_practice", "advanced"
        elif 27 <= order <= 31:
            kind, grp, stage = "concept_check", "in_class_practice", "basic"
        elif 32 <= order <= 36:
            kind, grp, stage = "section_assessment", "exercise", "assessment"
        else:
            kind, grp, stage = "challenge", "exercise", "assessment"
        counters[grp] += 1
        fields = []
        for i, code in enumerate(_CODES[order], 1):
            f = {"key": "part_%d" % i, "mode": _MODE[code]}
            if code == "R":
                f["required_form"] = "simplest_radical"
            fields.append(f)
        op = "junior_kx_2up_22_src%02d" % order
        table[op] = {
            "order": order,
            "operation": op,
            "skill_id": _SKILL_B if order in _BASIC_SKILL else _SKILL_F,
            "source_anchor_id": "junior_high_math_jh_2_up_2-2_%s_%03d_%03d" % (grp, counters[grp], order),
            "source_kind": kind,
            "stage": stage,
            "assessment_position": order - 31 if order >= 32 else None,
            "fields": fields,
            "grading": "mixed_objective_reference" if order == 37 else "objective",
        }
    return table


_META = _build_table()

# --------------------------------------------------------------------------
# exact radical algebra
# --------------------------------------------------------------------------


def split_square(n):
    """n = s*s*f with f squarefree; returns (s, f)."""
    if not isinstance(n, int) or n < 1:
        raise ValueError("positive integer required")
    s, f, m, p = 1, 1, n, 2
    while p * p <= m:
        e = 0
        while m % p == 0:
            m //= p
            e += 1
        if e:
            s *= p ** (e // 2)
            if e % 2:
                f *= p
        p += 1
    return s, f * m


def _clean(d):
    return {k: v for k, v in d.items() if v != 0}


def r_const(q):
    return _clean({1: Fraction(q)})


def r_add(a, b):
    d = dict(a)
    for k, v in b.items():
        d[k] = d.get(k, Fraction(0)) + v
    return _clean(d)


def _scale(a, c):
    return _clean({k: v * c for k, v in a.items()})


def r_sub(a, b):
    return r_add(a, _scale(b, -1))


def r_mul(a, b):
    d = {}
    for ka, va in a.items():
        for kb, vb in b.items():
            s, f = split_square(ka * kb)
            d[f] = d.get(f, Fraction(0)) + va * vb * s
    return _clean(d)


def r_sqrt_frac(q):
    q = Fraction(q)
    if q < 0:
        raise ValueError("negative radicand")
    if q == 0:
        return {}
    s, f = split_square(q.numerator * q.denominator)
    return {f: Fraction(s, q.denominator)}


def r_div(a, b):
    if not b:
        raise ZeroDivisionError("zero divisor")
    if len(b) == 1:
        (k, c), = b.items()
        return r_mul(a, {k: Fraction(1) / (c * k)})
    if len(b) == 2:
        (k1, c1), (k2, c2) = sorted(b.items())
        conj = {k1: c1, k2: -c2}
        den = r_mul(b, conj)
        if set(den) - {1}:
            raise ArithmeticError("conjugate product not rational")
        if not den:
            raise ZeroDivisionError("zero divisor")
        return r_mul(r_mul(a, conj), {1: Fraction(1) / den[1]})
    raise ValueError("unsupported divisor")


def _exact(v):
    return [[k, "%d/%d" % (c.numerator, c.denominator)] for k, c in sorted(v.items())]


def exact_to_map(lst):
    out = {}
    for k, c in lst:
        out[int(k)] = Fraction(c)
    return out


def rad_tex(m):
    if not m:
        return "0"
    parts = []
    for k in sorted(m):
        c = m[k]
        neg, a = c < 0, abs(c)
        if k == 1:
            body = str(a.numerator) if a.denominator == 1 else "\\frac{%d}{%d}" % (a.numerator, a.denominator)
        else:
            r = "\\sqrt{%d}" % k
            num = r if a.numerator == 1 else "%d%s" % (a.numerator, r)
            body = num if a.denominator == 1 else "\\frac{%s}{%d}" % (num, a.denominator)
        parts.append((neg, body))
    out = ""
    for i, (neg, body) in enumerate(parts):
        if i == 0:
            out += ("-" if neg else "") + body
        else:
            out += (" - " if neg else " + ") + body
    return out


# --------------------------------------------------------------------------
# expression nodes: tuples (kind, ...).  JSON form uses lists.
#   int n | frac p q | dec "0.18" | mixed w p q | sqrt x | paren x
#   add/sub/mul/tmul/div a b | fr a b (fraction bar) | pow a n
# --------------------------------------------------------------------------


def I(n):
    return ("int", n)


def S(n):
    return ("sqrt", ("int", n))


def CS(c, n):
    return S(n) if c == 1 else ("mul", I(c), S(n))


def ADD(a, b):
    return ("add", a, b)


def SUB(a, b):
    return ("sub", a, b)


def MUL(a, b):
    return ("mul", a, b)


def TM(a, b):
    return ("tmul", a, b)


def DV(a, b):
    return ("div", a, b)


def FR(a, b):
    return ("fr", a, b)


def P(a):
    return ("paren", a)


def J(x):
    if isinstance(x, (tuple, list)):
        return [J(i) for i in x]
    return x


def ev(n):
    k = n[0]
    if k == "int":
        return r_const(n[1])
    if k == "frac":
        return r_const(Fraction(n[1], n[2]))
    if k == "dec":
        return r_const(Fraction(n[1]))
    if k == "mixed":
        return r_const(n[1] + Fraction(n[2], n[3]))
    if k == "paren":
        return ev(n[1])
    if k == "sqrt":
        v = ev(n[1])
        if set(v) - {1}:
            raise ValueError("radicand must be rational")
        return r_sqrt_frac(v.get(1, Fraction(0)))
    if k == "add":
        return r_add(ev(n[1]), ev(n[2]))
    if k == "sub":
        return r_sub(ev(n[1]), ev(n[2]))
    if k in ("mul", "tmul"):
        return r_mul(ev(n[1]), ev(n[2]))
    if k in ("div", "fr"):
        return r_div(ev(n[1]), ev(n[2]))
    if k == "pow":
        base, out = ev(n[1]), r_const(1)
        for _ in range(n[2]):
            out = r_mul(out, base)
        return out
    raise ValueError("unknown node " + str(k))


def _isnum(n):
    return n[0] in ("int", "frac", "dec", "mixed")


def _numval(n):
    k = n[0]
    if k == "int":
        return Fraction(n[1])
    if k == "frac":
        return Fraction(n[1], n[2])
    if k == "dec":
        return Fraction(n[1])
    return n[1] + Fraction(n[2], n[3])


def _numtex(n):
    k = n[0]
    if k == "int":
        return str(n[1])
    if k == "frac":
        return "%s\\frac{%d}{%d}" % ("-" if n[1] < 0 else "", abs(n[1]), n[2])
    if k == "dec":
        return n[1]
    return "%d\\frac{%d}{%d}" % (n[1], n[2], n[3])


def _juxt(n):
    return n[0] == "mul" and n[1][0] in ("int", "frac", "dec") and n[2][0] in ("sqrt", "add", "sub")


def _level(n):
    k = n[0]
    if k in ("int", "frac", "dec"):
        return 3 if _numval(n) < 0 else 4
    if k in ("mixed", "sqrt", "fr", "pow", "paren"):
        return 4
    if k in ("add", "sub"):
        return 1
    if k == "mul" and _juxt(n):
        return 3 if _numval(n[1]) < 0 else 4
    return 2


def tex(n, need=0, lead=False):
    s = _raw(n)
    lv = _level(n)
    if lv < need or (lv == 3 and not lead):
        return "(" + s + ")"
    return s


def _raw(n):
    k = n[0]
    if _isnum(n):
        return _numtex(n)
    if k == "sqrt":
        return "\\sqrt{" + tex(n[1], 0, True) + "}"
    if k == "fr":
        return "\\frac{" + tex(n[1], 0, True) + "}{" + tex(n[2], 0, True) + "}"
    if k == "paren":
        return "(" + tex(n[1], 0, True) + ")"
    if k == "pow":
        b = n[1]
        if b[0] == "sqrt" or (b[0] == "int" and b[1] >= 0):
            bs = tex(b, 0, True)
        else:
            bs = "(" + tex(b, 0, True) + ")"
        return bs + "^{%d}" % n[2]
    if k == "add":
        return tex(n[1], 1, True) + " + " + tex(n[2], 2)
    if k == "sub":
        return tex(n[1], 1, True) + " - " + tex(n[2], 2)
    if k == "mul" and _juxt(n):
        return _numtex(n[1]) + tex(n[2], 4)
    if k in ("mul", "tmul"):
        return tex(n[1], 2, True) + " \\times " + tex(n[2], 3)
    if k == "div":
        right = tex(n[2], 99) if n[2][0] in ("mul", "tmul", "div") else tex(n[2], 3)
        return tex(n[1], 2, True) + " \\div " + right
    raise ValueError("unknown node " + str(k))


# --------------------------------------------------------------------------
# student answer parser / simplest radical checker
# --------------------------------------------------------------------------


def _norm(text):
    s = text.strip()
    for a in ("$", "\\left", "\\right", "\\,", "\\;", "\\!"):
        s = s.replace(a, "")
    s = (s.replace("\\dfrac", "frac").replace("\\tfrac", "frac").replace("\\frac", "frac")
         .replace("\\sqrt", "sqrt").replace("√", "sqrt").replace("\\cdot", "*")
         .replace("\\times", "*").replace("−", "-").replace("＋", "+"))
    return re.sub(r"\s+", "", s)


def _mul_factor(a, b):
    ia, ib = bool(set(a) - {1}), bool(set(b) - {1})
    if ia and ib:
        raise ValueError("product of radical factors is not simplified")
    if (ia and len(a) > 1) or (ib and len(b) > 1):
        raise ValueError("unexpanded product")
    return r_mul(a, b)


class _Parser:
    def __init__(self, s):
        self.s = s
        self.i = 0

    def peek(self):
        return self.s[self.i] if self.i < len(self.s) else ""

    def expect(self, ch):
        if self.peek() != ch:
            raise ValueError("expected " + ch)
        self.i += 1

    def expr(self):
        sign = 1
        if self.peek() in ("+", "-"):
            sign = -1 if self.peek() == "-" else 1
            self.i += 1
        terms, total, seen = [], {}, set()
        while True:
            t = self.term()
            if seen & set(t):
                raise ValueError("like terms not combined")
            seen |= set(t)
            terms.append(t)
            total = r_add(total, _scale(t, sign))
            c = self.peek()
            if c in ("+", "-"):
                sign = 1 if c == "+" else -1
                self.i += 1
            else:
                break
        if len(terms) > 1 and any(not t for t in terms):
            raise ValueError("zero term")
        return total

    def term(self):
        val = None
        while True:
            c = self.peek()
            if c == "" or c in "+-)}":
                break
            if c == "*":
                self.i += 1
                continue
            if c == "/":
                if val is None:
                    raise ValueError("syntax")
                self.i += 1
                d = self.factor()
                if not d or set(d) - {1}:
                    raise ValueError("denominator must be a nonzero rational")
                val = _scale(val, Fraction(1) / d[1])
                continue
            f = self.factor()
            val = f if val is None else _mul_factor(val, f)
        if val is None:
            raise ValueError("empty term")
        return val

    def factor(self):
        s, i = self.s, self.i
        if s.startswith("frac", i):
            self.i += 4
            self.expect("{")
            num = self.expr()
            self.expect("}")
            self.expect("{")
            den = self.expr()
            self.expect("}")
            if not den or set(den) - {1}:
                raise ValueError("denominator must be a nonzero rational")
            return _scale(num, Fraction(1) / den[1])
        if s.startswith("sqrt", i):
            self.i += 4
            close = {"{": "}", "(": ")"}.get(self.peek())
            if close:
                self.i += 1
            m = re.match(r"\d+", s[self.i:])
            if not m:
                raise ValueError("radicand must be a positive integer")
            n = int(m.group())
            self.i += m.end()
            if close:
                self.expect(close)
            if n < 2 or n > 10 ** 9 or split_square(n)[0] != 1:
                raise ValueError("radicand must be squarefree and greater than 1")
            return {n: Fraction(1)}
        if s[i:i + 1] == "(":
            self.i += 1
            v = self.expr()
            self.expect(")")
            return v
        m = re.match(r"\d+(?:\.\d+)?", s[i:])
        if m:
            self.i += m.end()
            return r_const(Fraction(m.group()))
        raise ValueError("unexpected input")


def parse_simplest(text):
    """Parse a student answer; ValueError unless it is a valid *simplest* exact radical form."""
    if not isinstance(text, str) or not text.strip() or len(text) > 200:
        raise ValueError("bad answer text")
    p = _Parser(_norm(text))
    v = p.expr()
    if p.i != len(p.s):
        raise ValueError("trailing input")
    return v


def check_simplest_radical(text, exact):
    try:
        return parse_simplest(text) == exact_to_map(exact)
    except (ValueError, ZeroDivisionError, ArithmeticError):
        return False


# --------------------------------------------------------------------------
# seed envelope
# --------------------------------------------------------------------------


def make_seed_envelope(operation, seed):
    return validate_seed_envelope(
        {"schema": ENVELOPE_SCHEMA, "operation": operation, "seed": seed}, operation)


def validate_seed_envelope(envelope, operation=None):
    if not isinstance(envelope, dict):
        raise ValueError("seed envelope must be a dict")
    if set(envelope) != {"schema", "operation", "seed"}:
        raise ValueError("seed envelope keys must be exactly schema/operation/seed")
    if envelope["schema"] != ENVELOPE_SCHEMA:
        raise ValueError("bad envelope schema")
    op = envelope["operation"]
    if not isinstance(op, str) or op not in _META:
        raise ValueError("unknown operation in envelope")
    if operation is not None and op != operation:
        raise ValueError("envelope belongs to a different operation")
    seed = envelope["seed"]
    if type(seed) is not int or not 0 <= seed <= MAX_SEED:
        raise ValueError("seed must be an int in [0, 2**31-1]")
    return dict(envelope)


# --------------------------------------------------------------------------
# generator helpers
# --------------------------------------------------------------------------
SQF = [n for n in range(2, 70) if split_square(n)[0] == 1]
SQF_S = [n for n in SQF if n <= 15]
NSQ = [n for n in range(2, 41) if isqrt(n) ** 2 != n]
STEM_SIMPLE = "化為最簡根式："
YN = [{"value": "yes", "label": "正確"}, {"value": "no", "label": "錯誤"}]


def sgn(rng):
    return rng.choice((1, -1))


def cop(rng, plo, phi, qlo, qhi):
    while True:
        p, q = rng.randint(plo, phi), rng.randint(qlo, qhi)
        if gcd(p, q) == 1:
            return p, q


def nonsq(rng, fmax=11):
    return rng.randint(2, 6) ** 2 * rng.choice([x for x in SQF if x <= fmax])


def decstr(n, places):
    s = ("%d.%0" + str(places) + "d") % (n // 10 ** places, n % 10 ** places)
    s = s.rstrip("0")
    return s[:-1] if s.endswith(".") else s


def term_node(c, n):
    return I(c) if n == 1 else CS(c, n)


def lin(terms):
    acc = term_node(terms[0][0], terms[0][1])
    for c, n in terms[1:]:
        acc = SUB(acc, term_node(-c, n)) if c < 0 else ADD(acc, term_node(c, n))
    return acc


def rand_lin(rng, rads, signs=None, lo=1, hi=9):
    fams = {split_square(n)[1] for n in rads}
    while True:
        cs = []
        for i in range(len(rads)):
            sg = signs[i] if signs else (1 if i == 0 else rng.choice((1, -1)))
            cs.append(rng.randint(lo, hi) * sg)
        node = lin(list(zip(cs, rads)))
        if set(ev(node)) == fams:
            return node


def irrational(node):
    return bool(set(ev(node)) - {1})


def fnode(q):
    return I(q.numerator) if q.denominator == 1 else ("frac", q.numerator, q.denominator)


def mnode(q):
    if q.denominator > 1 and q > 1:
        w = q.numerator // q.denominator
        return ("mixed", w, q.numerator - w * q.denominator, q.denominator)
    return fnode(q)


def rp(expr, shown=None):
    v = ev(expr)
    return {"mode": "simplest_radical", "prompt": "$" + (shown if shown is not None else tex(expr, 0, True)) + "$",
            "answer": rad_tex(v), "exact": _exact(v), "expr": J(expr)}


def rl(stem, exprs):
    return {"stem": stem, "parts": [rp(e) for e in exprs]}


def yn(prompt, truth):
    return {"mode": "yes_no", "prompt": prompt, "answer": "yes" if truth else "no"}


def cpart(mode, prompt, answer, texts, labels):
    return {"mode": mode, "prompt": prompt, "answer": answer,
            "choices": [{"value": l, "label": l, "text": "$" + t + "$"} for l, t in zip(labels, texts)]}


def opt_lines(labels, texts):
    return "\n".join("(%s) $%s$" % (l, t) for l, t in zip(labels, texts))


def fam_node(rng, mm, kind):
    """A form whose simplest radical is (rational) * sqrt(mm)."""
    if kind == "int":
        return S(rng.randint(2, 5) ** 2 * mm)
    if kind == "coef":
        return CS(rng.randint(2, 4), rng.randint(2, 4) ** 2 * mm)
    if kind == "frac":
        t = rng.choice([x for x in range(2, 7) if gcd(x, mm) == 1])
        return ("sqrt", ("frac", mm, t * t))
    if kind == "den":
        return FR(I(rng.randint(1, 9)), S(mm))
    return ("sqrt", ("dec", decstr(mm * rng.randint(1, 3) ** 2, 2)))


def prod_node(rng, m):
    while True:
        N = rng.randint(1, 4) ** 2 * m
        divs = [d for d in range(2, N) if N % d == 0]
        if divs:
            d = rng.choice(divs)
            return TM(S(d), S(N // d))


def quot_node(rng, m):
    B = rng.choice([2, 3, 5, 6, 7])
    return DV(S(B * rng.randint(1, 3) ** 2 * m), S(B))


def mixed_node(rng, m):
    while True:
        u, v = rng.randint(1, 4), rng.choice([2, 3, 4, 5])
        if gcd(m * u, v) != 1:
            continue
        val = Fraction(m * u * u, v * v)
        if val <= 1:
            continue
        w = val.numerator // val.denominator
        return ("sqrt", ("mixed", w, val.numerator - w * val.denominator, val.denominator))


def mixed_square(rng):
    b = rng.choice([2, 3, 4, 5])
    a = rng.choice([x for x in range(b + 1, 3 * b) if gcd(x, b) == 1])
    v = Fraction(a * a, b * b)
    w = v.numerator // v.denominator
    return ("mixed", w, v.numerator - w * v.denominator, v.denominator)


# --------------------------------------------------------------------------
# generators (one per operation): rng -> dict(stem/question, parts, givens)
# --------------------------------------------------------------------------


def g01(rng):
    m1, m2, m3 = rng.sample(SQF_S, 3)
    k = rng.randint(2, 9) * sgn(rng)
    p, q = cop(rng, 1, 8, 2, 9)
    k3 = rng.randint(2, 9) * sgn(rng)
    d = rng.randint(2, 9)
    return rl(STEM_SIMPLE, [TM(I(k), S(m1)), TM(("frac", p * sgn(rng), q), S(m2)),
                            TM(I(k3), FR(S(m3), I(d)))])


def g02(rng):
    m1, m2, m3 = rng.sample(SQF_S, 3)
    p1, q1 = cop(rng, 1, 8, 2, 9)
    p2, q2 = cop(rng, 1, 8, 2, 9)
    k = rng.randint(2, 9) * sgn(rng)
    d = rng.randint(2, 9)
    return rl(STEM_SIMPLE, [TM(("frac", p1 * sgn(rng), q1), S(m1)),
                            TM(S(m2), ("frac", p2 * sgn(rng), q2)),
                            TM(FR(S(m3), I(d)), I(k))])


def g03(rng):
    m, n = rng.sample(SQF_S, 2)
    m2, n2 = rng.sample(SQF_S, 2)
    m3 = rng.choice(SQF_S)
    e1 = TM(S(m), S(n))
    e2 = TM(P(CS(-rng.randint(2, 7), m2)), P(CS(rng.randint(2, 7), n2)))
    e3 = TM(P(CS(rng.randint(2, 7) * sgn(rng), m3)), P(CS(rng.randint(2, 7) * sgn(rng), m3)))
    return rl(STEM_SIMPLE, [e1, e2, e3])


def g04(rng):
    m, n = rng.sample(SQF_S, 2)
    m2 = rng.choice(SQF_S)
    m3, n3 = rng.sample(SQF_S, 2)
    p1, q1 = cop(rng, 1, 8, 2, 9)
    p2, q2 = cop(rng, 1, 8, 2, 9)
    p3, q3 = cop(rng, 1, 8, 2, 9)
    p4, q4 = cop(rng, 1, 8, 2, 9)
    c = rng.randint(2, 6) * sgn(rng)
    a = rng.randint(2, 6)
    e1 = TM(P(MUL(("frac", -p1, q1), S(m))), P(MUL(("frac", p2, q2), S(n))))
    e2 = TM(P(MUL(("frac", p3 * sgn(rng), q3), S(m2))), P(CS(c, m2)))
    e3 = TM(P(CS(-a, m3)), P(MUL(("frac", p4, q4), S(n3))))
    return rl(STEM_SIMPLE, [e1, e2, e3])


def g05(rng):
    A, B, C2, D2 = rng.sample(NSQ, 4)
    A2, B2 = rng.sample(NSQ, 2)
    a, b = rng.randint(2, 9) * sgn(rng), rng.randint(2, 9) * sgn(rng)
    e1 = DV(S(A), S(B))
    e2 = DV(CS(a, A2), CS(b, B2))
    e3 = DV(FR(S(C2), S(D2)), FR(S(B), S(A2 if A2 != D2 else A)))
    return rl(STEM_SIMPLE, [e1, e2, e3])


def _cns(rng, B):
    while True:
        c = rng.randint(2, 20)
        if isqrt(B * c) ** 2 != B * c:
            return c


def g06(rng):
    B1, B2, B3 = rng.sample([2, 3, 5, 6, 7, 10, 11], 3)
    c1, c2, c3 = _cns(rng, B1), _cns(rng, B2), _cns(rng, B3)
    a, b = rng.randint(2, 9) * sgn(rng), rng.randint(2, 9) * sgn(rng)
    a3 = rng.randint(2, 9) * sgn(rng)
    e1 = DV(S(B1 * c1), S(B1))
    e2 = DV(CS(a, B2 * c2), CS(b, B2))
    e3 = DV(CS(a3, B3 * c3), S(B3))
    return rl(STEM_SIMPLE, [e1, e2, e3])


def g07(rng):
    flag_neg, flag_rat = rng.random() < 0.5, rng.random() < 0.5
    if not (flag_neg or flag_rat):
        flag_neg = True
    items = []
    while True:
        n = rng.randint(2, 99)
        if isqrt(n) ** 2 != n and n % 10 != 0:
            break
    ds = decstr(n, 2)
    items.append(("dec_radicand", ("sqrt", ("dec", ds)), False, {"radicand": ds}))
    N = nonsq(rng)
    items.append(("nonsquarefree", S(N), False, {"radicand": N}))
    c = rng.randint(2, 9)
    mr = rng.choice(SQF_S) if flag_neg else nonsq(rng)
    items.append(("coef_sqrt", CS(-c, mr), flag_neg, {"coef": -c, "radicand": mr}))
    p, q = cop(rng, 1, 8, 2, 9)
    mr2 = rng.choice(SQF_S) if flag_rat else nonsq(rng)
    items.append(("rational_coef_sqrt", MUL(("frac", p, q), S(mr2)), flag_rat,
                  {"p": p, "q": q, "radicand": mr2}))
    a, m3 = rng.randint(1, 9), rng.choice(SQF_S)
    items.append(("radical_denominator", FR(I(a), S(m3)), False, {"num": a, "radicand": m3}))
    q2 = rng.choice([2, 3, 5, 6, 7, 8, 10, 11, 12])
    p2 = rng.choice([x for x in range(1, q2) if gcd(x, q2) == 1])
    items.append(("fraction_radicand", ("sqrt", ("frac", p2, q2)), False, {"p": p2, "q": q2}))
    qa, qb = rng.sample(SQF_S, 2)
    items.append(("radical_quotient", FR(S(qa), S(qb)), False, {"a": qa, "b": qb}))
    rng.shuffle(items)
    labels = "ABCDEFG"
    texts = [tex(it[1], 0, True) for it in items]
    ans = ",".join(l for l, it in zip(labels, items) if it[2])
    q_text = "下列各式中，哪些已是最簡根式？（可複選）\n" + opt_lines(labels, texts)
    return {"question": q_text,
            "parts": [cpart("multi_choice", "請選出所有最簡根式。", ans, texts, labels)],
            "givens": {"options": [{"label": l, "kind": it[0], "expr": J(it[1]), "params": it[3]}
                                   for l, it in zip(labels, items)]}}


def _two_nonsq(rng, fmax=11):
    while True:
        A, B = nonsq(rng, fmax), nonsq(rng, fmax)
        if A != B:
            return A, B


def g08(rng):
    p = rng.choice([2, 3, 5, 7])
    k = rng.choice([3, 5, 7] if p <= 3 else [3, 5])
    A, B = _two_nonsq(rng)
    return rl(STEM_SIMPLE, [("sqrt", ("pow", I(p), k)), S(nonsq(rng)), TM(S(A), S(B))])


def g09(rng):
    p = rng.choice([2, 3, 5, 6, 7])
    k = rng.choice([3, 5])
    A, B = _two_nonsq(rng, 15)
    return rl(STEM_SIMPLE, [("sqrt", ("pow", I(p), k)), CS(rng.randint(2, 5), nonsq(rng, 15)), TM(S(A), S(B))])


def g10(rng):
    return rl(STEM_SIMPLE, [FR(I(rng.randint(2, 12)), S(rng.choice(SQF_S))),
                            FR(I(rng.randint(2, 15)), S(nonsq(rng)))])


def g11(rng):
    return rl(STEM_SIMPLE, [FR(I(rng.randint(2, 12)), CS(rng.randint(2, 5), rng.choice(SQF_S))),
                            FR(S(rng.choice(SQF_S)), S(nonsq(rng)))])


def g12(rng):
    while True:
        pl = rng.choice([1, 2])
        d = ("sqrt", ("dec", decstr(rng.randint(2, 19 if pl == 1 else 99), pl)))
        if irrational(d) and "." in d[1][1]:
            break
    while True:
        p, q = rng.randint(1, 9), rng.randint(2, 12)
        f = ("sqrt", ("frac", p, q))
        if gcd(p, q) == 1 and irrational(f):
            break
    return rl(STEM_SIMPLE, [d, f])


def g13(rng):
    while True:
        d = ("sqrt", ("dec", decstr(rng.randint(2, 49), 1)))
        if irrational(d) and "." in d[1][1]:
            break
    while True:
        p, q = rng.randint(5, 15), rng.randint(2, 9)
        f = ("sqrt", ("frac", p, q))
        if gcd(p, q) == 1 and irrational(f):
            break
    return rl(STEM_SIMPLE, [d, f])


def g14(rng):
    kinds = ["int", "frac", "den", "dec"]
    while True:
        m = rng.choice(SQF[:10])
        target = S(m) if rng.random() < 0.5 else CS(rng.randint(2, 5), m)
        nodes = []
        for kd in kinds:
            mm = m if rng.random() < 0.5 else rng.choice([x for x in SQF[:12] if x != m])
            nodes.append(fam_node(rng, mm, kd))
        nodes.insert(1, S(rng.randint(2, 9) ** 2))
        fk = rng.choice(kinds)
        mm = m if rng.random() < 0.5 else rng.choice([x for x in SQF[:12] if x != m])
        nodes.append(fam_node(rng, mm, fk))
        texts = [tex(n, 0, True) for n in nodes]
        ok = [set(ev(n)) == {m} for n in nodes]
        if any(ok) and len(set(texts)) == 6:
            break
    labels = "ABCDEF"
    ans = ",".join(l for l, o in zip(labels, ok) if o)
    q_text = "下列哪些與 $%s$ 是同類方根？（可複選）\n%s" % (tex(target, 0, True), opt_lines(labels, texts))
    return {"question": q_text,
            "parts": [cpart("multi_choice", "請選出所有同類方根。", ans, texts, labels)],
            "givens": {"target": J(target),
                       "options": [{"label": l, "expr": J(n)} for l, n in zip(labels, nodes)]}}


def g15(rng):
    m, n, m3, n3 = rng.sample(SQF_S, 4)
    return rl("計算並化為最簡根式：", [rand_lin(rng, [m, m], signs=[1, 1]),
                                     rand_lin(rng, [m3, m3], signs=[1, -1]),
                                     rand_lin(rng, [n3, n, n3, n])])


def g16(rng):
    m, n, m2, n2 = rng.sample(SQF_S, 4)
    return rl("計算並化為最簡根式：", [rand_lin(rng, [m, m, m], signs=[1, -1, -1]),
                                     rand_lin(rng, [m2, n2, m2, n2], signs=[1, -1, -1, 1])])


def g17(rng):
    m = rng.choice(SQF_S[:6])
    ss = rng.sample(range(2, 7), 3)
    e1 = rand_lin(rng, [s * s * m for s in ss], signs=[1, -1, 1], lo=1, hi=3)
    while True:
        a, b = mixed_square(rng), mixed_square(rng)
        if a != b:
            break
    e2 = (ADD if rng.random() < 0.5 else SUB)(("sqrt", a), ("sqrt", b))
    m3 = rng.choice(SQF_S[:6])
    while True:
        e3 = (ADD if rng.random() < 0.5 else SUB)(FR(I(rng.randint(2, 9)), S(m3)), S(rng.randint(2, 4) ** 2 * m3))
        if set(ev(e3)) == {m3}:
            break
    m4, n4 = rng.sample(SQF_S, 2)
    k1, k2 = rng.sample(range(2, 7), 2)
    e4 = SUB(MUL(I(k1), ADD(S(m4), S(n4))), MUL(I(k2), SUB(S(m4), S(n4))))
    return rl("先化簡再計算，結果化為最簡根式：", [e1, e2, e3, e4])


def g18(rng):
    m, m2, m3, n3 = rng.sample(SQF_S, 4)
    s1, s2 = rng.sample(range(2, 7), 2)
    e1 = rand_lin(rng, [s1 * s1 * m, s2 * s2 * m], signs=[1, -1], lo=1, hi=3)
    while True:
        e2 = ADD(FR(I(rng.randint(2, 9)), S(rng.randint(2, 4) ** 2 * m2)), S(rng.randint(2, 4) ** 2 * m2))
        if set(ev(e2)) == {m2}:
            break
    a, b, c, d = [rng.randint(1, 5) for _ in range(4)]
    e3 = rand_lin(rng, [a * a * m3, b * b * n3, c * c * m3, d * d * n3], lo=1, hi=3)
    return rl("先化簡再計算，結果化為最簡根式：", [e1, e2, e3])


def g19(rng):
    while True:
        m, v = rng.choice([2, 3, 5, 6, 7]), rng.randint(2, 5)
        u1, u2 = rng.randint(1, 4), rng.randint(1, 4)
        fs = [Fraction(u * u * m, v * v) for u in (u1, u2, u1 + u2)]
        if all(f.denominator > 1 for f in fs):
            break
    sq = [("sqrt", fnode(f)) for f in fs]
    e1 = SUB(ADD(sq[0], sq[1]), sq[2]) if rng.random() < 0.5 else SUB(SUB(sq[2], sq[0]), sq[1])
    fr3 = []
    while len(fr3) < 3:
        p, q = cop(rng, 1, 9, 2, 9)
        fr3.append(("sqrt", ("frac", p, q)))
    e2 = SUB(TM(fr3[0], fr3[1]), fr3[2])
    return rl("計算並化為最簡根式：", [e1, e2])


def g20(rng):
    w = rng.randint(1, 4)
    q = rng.randint(2, 7)
    p = rng.choice([x for x in range(1, q) if gcd(x, q) == 1])
    p2, q2 = cop(rng, 1, 6, 2, 9)
    e1 = SUB(("sqrt", ("mixed", w, p, q)), TM(I(rng.randint(2, 5)), ("sqrt", ("frac", p2, q2))))
    m = rng.choice(SQF_S)
    e2 = SUB(FR(I(1), S(m)), CS(rng.randint(2, 6), m))
    return rl("計算並化為最簡根式：", [e1, e2])


def _nsq_mult(rng, a):
    while True:
        x = rng.randint(2, 6)
        if isqrt(a * x) ** 2 != a * x:
            return x


def g21(rng):
    a = rng.choice([2, 3, 5, 6, 7])
    x = _nsq_mult(rng, a)
    c = rng.choice([n for n in NSQ if n <= 24 and n != a * x])
    e1 = TM(S(a), ADD(S(a * x), S(c)))
    a2 = rng.choice([2, 3, 5, 6, 7])
    x2 = _nsq_mult(rng, a2)
    y2 = rng.choice([y for y in range(2, 9) if y != x2 and isqrt(a2 * y) ** 2 != a2 * y])
    e2 = DV(ADD(S(a2 * x2), S(a2 * y2)), S(a2))
    m = rng.choice(SQF_S)
    e3 = TM(ADD(I(rng.randint(1, 6)), CS(rng.randint(1, 6), m)), SUB(I(rng.randint(1, 6)), CS(rng.randint(1, 6), m)))
    return rl("計算並化為最簡根式：", [e1, e2, e3])


def g22(rng):
    d = rng.choice(SQF_S[:6])
    xs = []
    while len(xs) < 3:
        x = rng.randint(2, 9)
        if isqrt(d * x) ** 2 != d * x:
            xs.append(x)
    e1 = DV(lin([(1, d * xs[0]), (sgn(rng), d * xs[1]), (sgn(rng), d * xs[2])]), S(d))
    m, n = rng.sample(SQF_S, 2)
    e2 = TM(ADD(CS(rng.randint(1, 4), m), CS(rng.randint(1, 4), n)),
            SUB(CS(rng.randint(1, 4), m), CS(rng.randint(1, 4), n)))
    return rl("計算並化為最簡根式：", [e1, e2])


def g23(rng):
    m = rng.choice(SQF_S)
    a, b = rng.randint(2, 9), rng.randint(1, 4)
    e1 = TM(ADD(I(a), CS(b, m)), SUB(I(a), CS(b, m)))
    n = rng.choice(SQF_S)
    e2 = ("pow", ADD(I(rng.randint(1, 9)), CS(rng.randint(1, 4), n)), 2)
    return rl("利用乘法公式計算並化為最簡根式：", [e1, e2])


def g24(rng):
    m, n = rng.sample(SQF_S, 2)
    b = rng.randint(1, 4)
    e1 = TM(ADD(S(m), CS(b, n)), SUB(S(m), CS(b, n)))
    m2 = rng.choice(SQF_S)
    e2 = ("pow", SUB(CS(rng.randint(1, 4), m2), I(rng.randint(1, 9))), 2)
    return rl("利用乘法公式計算並化為最簡根式：", [e1, e2])


def g25(rng):
    a, b, a2, b2 = rng.sample(SQF_S, 4)
    e1 = FR(I(rng.randint(2, 12)), (ADD if rng.random() < 0.5 else SUB)(S(a), S(b)))
    e2 = FR(CS(rng.randint(1, 4), rng.choice(SQF_S)), (ADD if rng.random() < 0.5 else SUB)(S(a2), S(b2)))
    return rl("將分母有理化，並化為最簡根式：", [e1, e2])


def g26(rng):
    m, m2 = rng.sample(SQF_S, 2)
    e1 = FR(I(rng.randint(2, 12)), ADD(I(rng.randint(1, 9)), S(m)))
    e2 = FR(S(rng.choice(SQF_S)), SUB(I(rng.randint(1, 9)), CS(rng.randint(1, 4), m2)))
    return rl("將分母有理化，並化為最簡根式：", [e1, e2])


def _eq_item(stem, lhs, rhs):
    truth = ev(lhs) == ev(rhs)
    return {"question": stem + "\n$" + tex(lhs, 0, True) + " = " + tex(rhs, 0, True) + "$",
            "parts": [yn("請判斷是否成立。", truth)],
            "givens": {"lhs": J(lhs), "rhs": J(rhs)}}


def g27(rng):
    var = rng.choice(["F1", "F3", "T2", "T1"])
    d = rng.choice([2, 3, 5, 6, 7]) if var == "T1" else rng.randint(2, 9)
    while True:
        c = rng.randint(2, 30)
        A = d * c if var in ("F1", "T1") else rng.choice(NSQ)
        if isqrt(A) ** 2 != A and (var != "F3" or A % d != 0):
            break
    if var == "T2":
        lhs, rhs = DV(P(S(A)), I(d)), ("sqrt", DV(I(A), ("pow", I(d), 2)))
    elif var == "T1":
        lhs, rhs = DV(P(S(A)), S(d)), ("sqrt", DV(I(A), I(d)))
    else:
        lhs, rhs = DV(P(S(A)), I(d)), ("sqrt", DV(I(A), I(d)))
    return _eq_item("判斷下列等式是否成立：", lhs, rhs)


def g28(rng):
    if rng.random() < 0.5:
        if rng.random() < 0.5:
            form, m = "coef_sqrt", rng.choice(SQF[:14])
            c = rng.choice([x for x in range(-9, 10) if abs(x) >= 2])
            node, params = CS(c, m), {"coef": c, "radicand": m}
        else:
            form, m = "sqrt_over_int", rng.choice(SQF[:14])
            a, b = cop(rng, 1, 7, 2, 9)
            node, params = FR(CS(a, m), I(b)), {"num": a, "den": b, "radicand": m}
    else:
        kind = rng.choice(["nonsq", "over_sqrt", "over_coef", "sqrt_frac", "frac_nonsq"])
        if kind == "nonsq":
            N, c = nonsq(rng), rng.randint(1, 6)
            form, node, params = "coef_sqrt", CS(c, N), {"coef": c, "radicand": N}
        elif kind == "over_sqrt":
            a, m = rng.randint(1, 9), rng.choice(SQF[:14])
            form, node, params = "over_sqrt", FR(I(a), S(m)), {"num": a, "radicand": m}
        elif kind == "over_coef":
            a, b, m = rng.randint(1, 9), rng.randint(2, 5), rng.choice(SQF[:14])
            form, node, params = "over_sqrt", FR(I(a), CS(b, m)), {"num": a, "radicand": m}
        elif kind == "sqrt_frac":
            p, q = cop(rng, 1, 9, 2, 12)
            form, node, params = "sqrt_frac", ("sqrt", ("frac", p, q)), {"p": p, "q": q}
        else:
            N = nonsq(rng)
            a, b = cop(rng, 1, 7, 2, 9)
            form, node, params = "sqrt_over_int", FR(CS(a, N), I(b)), {"num": a, "den": b, "radicand": N}
    ok = False
    if form == "coef_sqrt":
        ok = split_square(params["radicand"])[0] == 1
    elif form == "sqrt_over_int":
        ok = split_square(params["radicand"])[0] == 1 and gcd(params["num"], params["den"]) == 1
    return {"question": "判斷下列根式是否已是最簡根式：\n$" + tex(node, 0, True) + "$",
            "parts": [yn("請判斷是否為最簡根式。", ok)],
            "givens": {"form": form, "params": params, "expr": J(node)}}


def g29(rng):
    m = rng.choice(SQF[:10])
    same = rng.random() < 0.5
    m2 = m if same else rng.choice([x for x in SQF[:10] if x != m])
    k1, k2 = rng.sample(["int", "coef", "frac", "den"], 2)
    A, B = fam_node(rng, m, k1), fam_node(rng, m2, k2)
    truth = set(ev(A)) == set(ev(B))
    return {"question": "判斷下列兩式化為最簡根式後，根號內的數是否相同：\n$%s$ 與 $%s$" % (tex(A, 0, True), tex(B, 0, True)),
            "parts": [yn("請判斷根號內的數是否相同。", truth)],
            "givens": {"a": J(A), "b": J(B)}}


def g30(rng):
    truth = rng.random() < 0.5
    if truth or rng.random() < 0.6:
        m = rng.choice(SQF_S)
        s1, s2 = rng.sample(range(2, 7), 2)
        minus = rng.random() < 0.5
        if minus and s1 < s2:
            s1, s2 = s2, s1
        A, B = s1 * s1 * m, s2 * s2 * m
        lhs = (SUB if minus else ADD)(S(A), S(B))
        if truth:
            rad = (s1 - s2) ** 2 * m if minus else (s1 + s2) ** 2 * m
        else:
            rad = A - B if minus else A + B
        rhs = S(rad)
    else:
        while True:
            a, b = rng.sample(NSQ, 2)
            if isqrt(a + b) ** 2 != a + b:
                break
        lhs, rhs = ADD(S(a), S(b)), S(a + b)
    return _eq_item("判斷下列等式是否成立：", lhs, rhs)


def g31(rng):
    m, s = rng.choice(SQF_S), rng.randint(1, 4)
    N, a = s * s * m, rng.choice([1, 1, 2, 3, 4, 5, 6])
    D = s * m
    mode = rng.choice(["true", "plusD", "usesN"])
    if mode == "plusD":
        D += rng.choice([1, 2, 3])
    elif mode == "usesN":
        D = N
    return _eq_item("判斷下列等式是否成立：", FR(I(a), S(N)), FR(CS(a, m), I(D)))


def g32(rng):
    m, m2 = rng.sample(SQF_S, 2)
    p, q = cop(rng, 1, 8, 2, 9)
    N, c, a = nonsq(rng), rng.choice([1, 2, 3]), rng.randint(1, 9)
    q2 = rng.choice([2, 3, 5, 6, 7, 8, 10, 11, 12])
    p2 = rng.choice([x for x in range(1, q2) if gcd(x, q2) == 1])
    items = [("rational_coef", MUL(("frac", p, q), S(m)), {"p": p, "q": q, "radicand": m}),
             ("nonsquarefree", CS(c, N), {"coef": c, "radicand": N}),
             ("irrational_denominator", FR(I(a), S(m2)), {"num": a, "radicand": m2}),
             ("fraction_radicand", ("sqrt", ("frac", p2, q2)), {"p": p2, "q": q2})]
    rng.shuffle(items)
    labels = "ABCD"
    texts = [tex(it[1], 0, True) for it in items]
    ans = next(l for l, it in zip(labels, items) if it[0] == "rational_coef")
    q_text = "下列哪一個是最簡根式？\n" + opt_lines(labels, texts)
    return {"question": q_text,
            "parts": [cpart("A_D", "請選出唯一的最簡根式。", ans, texts, labels)],
            "givens": {"options": [{"label": l, "kind": it[0], "expr": J(it[1]), "params": it[2]}
                                   for l, it in zip(labels, items)]}}


def g33(rng):
    while True:
        m = rng.choice(SQF[:10])
        m2 = rng.choice([x for x in SQF[:10] if x != m])
        target = S(m) if rng.random() < 0.5 else CS(rng.randint(2, 5), m)
        same = [prod_node(rng, m), quot_node(rng, m), mixed_node(rng, m)]
        odd = rng.choice([prod_node, quot_node, mixed_node, lambda r, k: S(r.randint(2, 5) ** 2 * k)])(rng, m2)
        nodes = same + [odd]
        texts = [tex(n, 0, True) for n in nodes]
        if (len(set(texts)) == 4 and all(set(ev(n)) == {m} for n in same) and set(ev(odd)) == {m2}):
            break
    order = list(range(4))
    rng.shuffle(order)
    nodes = [nodes[i] for i in order]
    texts = [texts[i] for i in order]
    labels = "ABCD"
    ans = labels[order.index(3)]
    q_text = "下列哪一個與 $%s$ 不是同類方根？\n%s" % (tex(target, 0, True), opt_lines(labels, texts))
    return {"question": q_text,
            "parts": [cpart("A_D", "請選出唯一不是同類方根的選項。", ans, texts, labels)],
            "givens": {"target": J(target),
                       "options": [{"label": l, "expr": J(n)} for l, n in zip(labels, nodes)]}}


def g34(rng):
    m, n, m2, n2, m3 = rng.sample(SQF_S, 5)
    e1 = TM(P(CS(-rng.randint(2, 7), m)), P(CS(rng.randint(2, 7), n)))
    p, q = cop(rng, 1, 8, 2, 9)
    w = rng.randint(1, 4)
    d = rng.randint(2, 7)
    r = rng.choice([x for x in range(1, d) if gcd(x, d) == 1])
    e2 = DV(("sqrt", ("frac", p, q)), ("sqrt", ("mixed", w, r, d)))
    s1, s2 = rng.sample(range(2, 5), 2)
    while True:
        e3 = lin([(rng.randint(2, 9), 1), (rng.randint(1, 3), s1 * s1 * m3), (-rng.randint(1, 9), 1),
                  (-rng.randint(1, 3), s2 * s2 * m3)])
        if set(ev(e3)) == {1, m3}:
            break
    a, b, c = rng.sample(range(2, 6), 3)
    e4 = rand_lin(rng, [a * a * m, b * b * n2, c * c * m], signs=[1, 1, 1], lo=1, hi=1)
    dd = rng.choice(SQF_S[:6])
    x, y = rng.sample([v for v in range(2, 9) if isqrt(dd * v) ** 2 != dd * v], 2)
    e5 = DV(ADD(S(dd * x), CS(rng.randint(2, 4), dd * y)), S(dd))
    a6, b6, c6, d6 = rng.sample([2, 3, 5, 6, 7, 10], 4)
    e6 = TM(ADD(S(a6), S(b6)), SUB(S(c6), S(d6)))
    return rl("計算並化為最簡根式：", [e1, e2, e3, e4, e5, e6])


def g35(rng):
    m, n = rng.sample(SQF_S, 2)

    def coef():
        c = rng.choice([1, 2, 3, 4, 5])
        return c * (sgn(rng) if c > 1 else 1)
    a, b = CS(coef(), m), CS(coef(), n)
    stem = "設 $a=%s$，$b=%s$，利用乘法公式求下列各式的值，並化為最簡根式：" % (tex(a, 0, True), tex(b, 0, True))
    parts = [rp(TM(ADD(a, b), SUB(a, b)), shown="(a+b)(a-b)"),
             rp(("pow", ADD(a, b), 2), shown="(a+b)^{2}")]
    return {"stem": stem, "parts": parts, "givens": {"a": J(a), "b": J(b)}}


def g36(rng):
    while True:
        form, op = rng.choice([0, 1, 2]), rng.choice(["add", "sub"])
        if form == 0:
            a, b = rng.sample(SQF_S, 2)
            den = (op, S(a), S(b))
        elif form == 1:
            den = (op, I(rng.randint(1, 9)), CS(rng.randint(1, 4), rng.choice(SQF_S)))
        else:
            m, n = rng.sample(SQF_S, 2)
            den = (op, CS(rng.randint(2, 4), m), S(n))
        e = FR(I(rng.randint(2, 12)), den)
        try:
            ev(e)
        except (ZeroDivisionError, ArithmeticError, ValueError):
            continue
        return rl("將分母有理化，並化為最簡根式：", [e])


def g37(rng):
    while True:
        w1, q1 = rng.randint(1, 6), rng.randint(2, 9)
        w2, q2 = rng.randint(1, 6), rng.randint(2, 9)
        p1, p2 = rng.randint(1, q1 - 1), rng.randint(1, q2 - 1)
        if gcd(p1, q1) != 1 or gcd(p2, q2) != 1:
            continue
        X, Y = w1 + Fraction(p1, q1), w2 + Fraction(p2, q2)
        if X <= Y:
            continue
        correct = r_sub(r_sqrt_frac(X), r_sqrt_frac(Y))
        wrong1 = r_sub(r_add(r_sqrt_frac(Fraction(w1)), r_sqrt_frac(Fraction(p1, q1))),
                       r_add(r_sqrt_frac(Fraction(w2)), r_sqrt_frac(Fraction(p2, q2))))
        wrong2 = r_sqrt_frac(X - Y)
        if not correct or correct == wrong1 or correct == wrong2 or wrong1 == wrong2:
            continue
        break
    mx, my = ("mixed", w1, p1, q1), ("mixed", w2, p2, q2)
    target = SUB(("sqrt", mx), ("sqrt", my))
    mid1 = SUB(SUB(ADD(S(w1), ("sqrt", ("frac", p1, q1))), S(w2)), ("sqrt", ("frac", p2, q2)))
    sol1 = "甲：$%s = %s = %s$" % (tex(target, 0, True), tex(mid1, 0, True), rad_tex(wrong1))
    sol2 = "乙：$%s = %s = %s = %s$" % (tex(target, 0, True), tex(("sqrt", SUB(mx, my)), 0, True),
                                      tex(("sqrt", mnode(X - Y)), 0, True), rad_tex(wrong2))
    question = ("計算 $%s$。兩位同學的算法如下，請判斷並求出正確結果：\n%s\n%s\n"
                "(1) 甲的算法是否正確？\n(2) 乙的算法是否正確？\n(3) 正確的最簡結果為何？") % (
        tex(target, 0, True), sol1, sol2)
    reference = ("甲的第一個錯誤：帶分數不能把整數部分與分數部分分別開根號，"
                 "$\\sqrt{a+b}\\ne\\sqrt{a}+\\sqrt{b}$。"
                 "乙的第一個錯誤：根號內的數不能直接相減，$\\sqrt{x}-\\sqrt{y}\\ne\\sqrt{x-y}$。"
                 "正確：$%s = %s - (%s) = %s$。") % (
        tex(target, 0, True), rad_tex(r_sqrt_frac(X)), rad_tex(r_sqrt_frac(Y)), rad_tex(correct))
    return {"question": question,
            "parts": [yn("甲的算法是否正確？", False), yn("乙的算法是否正確？", False),
                      {"mode": "simplest_radical", "prompt": "正確的最簡結果為何？",
                       "answer": rad_tex(correct), "exact": _exact(correct), "expr": J(target)}],
            "reference": reference,
            "givens": {"x": [w1, p1, q1], "y": [w2, p2, q2]}}


GENERATORS = {i: globals()["g%02d" % i] for i in range(1, 38)}

# --------------------------------------------------------------------------
# assembly / validation / grading
# --------------------------------------------------------------------------


def _assemble(meta, env, g):
    fields = meta["fields"]
    if len(fields) != len(g["parts"]):
        raise AssertionError("part count mismatch for " + meta["operation"])
    parts, answer, exact, exprs = [], {}, {}, {}
    for i, (f, pd) in enumerate(zip(fields, g["parts"]), 1):
        key, mode = f["key"], f["mode"]
        if pd["mode"] != mode:
            raise AssertionError("part mode mismatch for " + meta["operation"])
        part = {"key": key, "label": "(%d)" % i, "mode": mode, "prompt": pd["prompt"]}
        if mode == "simplest_radical":
            part.update(required_form="simplest_radical", checker="expression_checker",
                        equivalence="algebraic_equivalence", input_type="text")
            exact[key] = pd["exact"]
            exprs[key] = pd["expr"]
        elif mode == "yes_no":
            part.update(input_type="buttons", checker="choice_checker", choices=[dict(c) for c in YN])
        elif mode == "A_D":
            part.update(input_type="buttons", checker="text_short_checker", choices=pd["choices"])
        else:
            part.update(required_form="junior_option_label_set", input_type="multiselect",
                        checker="option_label_set_checker", choices=pd["choices"])
        parts.append(part)
        answer[key] = pd["answer"]
    if "question" in g:
        question = g["question"]
    elif len(parts) == 1:
        question = g["stem"] + "\n" + parts[0]["prompt"]
    else:
        question = g["stem"] + "\n" + "\n".join("(%d) %s" % (i, p["prompt"]) for i, p in enumerate(parts, 1))
    givens = dict(g.get("givens", {}))
    if exprs:
        givens["exprs"] = exprs
    return {
        "operation": meta["operation"],
        "skill_id": meta["skill_id"],
        "source_anchor_id": meta["source_anchor_id"],
        "source_kind": meta["source_kind"],
        "stage": meta["stage"],
        "assessment_position": meta["assessment_position"],
        "domain_key": DOMAIN_KEY,
        "grading": meta["grading"],
        "seed_envelope": dict(env),
        "question": question,
        "parts": parts,
        "answer": answer,
        "answer_exact": exact,
        "reference": g.get("reference"),
        "givens": givens,
    }


def _generate_raw(operation, seed_envelope):
    """Deterministic: same operation + same envelope -> identical payload.  No hashing of other data."""
    if not isinstance(operation, str) or operation not in _META:
        raise ValueError("unknown operation")
    env = validate_seed_envelope(seed_envelope, operation)
    meta = _META[operation]
    rng = random.Random(env["seed"] * 64 + meta["order"])
    return _assemble(meta, env, GENERATORS[meta["order"]](rng))



SCOPE = ('junior_high', '數學2上', '2 平方根與畢氏定理', '2-2 根式的運算')
SKILLS = tuple(sorted({m["skill_id"] for m in _META.values()}))
FORMAL = _META
OPERATIONS = {op:m["order"] for op,m in FORMAL.items()}

def _op(order):
    if type(order) is int:
        order=f"junior_kx_2up_22_src{order:02d}"
    if order not in FORMAL:raise ValueError("unknown operation")
    return FORMAL[order]
def anchor(order):return _op(order)["source_anchor_id"]
def skill_for(order):return _op(order)["skill_id"]
def stage(order):return _op(order)["stage"]
def mastery_for(order):return _op(order)["operation"]

def generate(order,seed):
    m=_op(order);op=m["operation"];q=_generate_raw(op,make_seed_envelope(op,seed))
    parts=[];answers=dict(q["answer"]);reference=[]
    for orig in q["parts"]:
        part=dict(orig);mode=part["mode"];part.pop("prompt",None);part.pop("equivalence",None)
        if mode=="simplest_radical":
            part.update(checker="expression_checker",checker_key="expression_checker",equivalence_type="algebraic_equivalence",required_form="simplest_radical",input_type="text")
            # Exact canonical solution derived from verified radical coefficient representation.
            reference.append(f'{part["label"]} $ {answers[part["key"]]} $')
        else:
            part.update(checker="text_short_checker",checker_key="text_short_checker",equivalence_type="normalized_string",input_type="multi_select" if mode=="multi_choice" else "select")
            if mode=="yes_no":
                part["choices"]=["是","否"];answers[part["key"]]={"yes":"是","no":"否"}[answers[part["key"]]]
            elif mode=="multi_choice":
                part["choices"]=[{"label":c["label"],"value":c["value"],"text":""} for c in part["choices"]]
            else:part["choices"]=[c["value"] if isinstance(c,dict) else c for c in part["choices"]]
            reference.append(f'{part["label"]} {answers[part["key"]]}')
        parts.append(part)
    # Use existing answer contract, and keep the full option expressions in question text.
    if q.get("reference"):reference.insert(0,q["reference"])
    return dict(question_text=q["question"],question=q["question"],correct_answer=dict(answers),answer=answers,
                answer_type="multi_part",presentation_mode="multiple_inputs",component_id=m["source_anchor_id"],
                problem_type_id=op,source_kind=m["stage"],skill_id=m["skill_id"],domain_key=DOMAIN_KEY,stage=m["stage"],
                source_order=m["order"],assessment_position=m["assessment_position"],grading=m["grading"],
                variation_available=True,handwriting_allowed=True,reference_visibility="after_grade",reference_solution=reference,
                answer_contract=dict(answer_type="multi_part",checker="multi_part_answer_checker",parts=parts,grading=m["grading"],presentation_mode="multiple_inputs"),
                input_mapping={p["key"]:p["label"] for p in parts})

def build(*, seed,domain_operation,constraints=None):
    if domain_operation not in OPERATIONS:raise ValueError("unknown operation")
    if seed is None:seed=random.SystemRandom().getrandbits(32)
    q=generate(domain_operation,seed)
    return dict(domain_operation=domain_operation,answer=q["answer"],givens=dict(seed=seed,source_anchor_id=anchor(domain_operation)))

def validate(envelope,**_):
    try:return isinstance(envelope,dict) and build(seed=envelope["givens"]["seed"],domain_operation=envelope["domain_operation"])==envelope
    except (KeyError,ValueError,TypeError,AttributeError):return False

def adapt(matrix,*,domain_operation,**_):
    if not isinstance(matrix,dict) or matrix.get("domain_operation")!=domain_operation or not validate(matrix):raise ValueError("invalid same-operation envelope")
    return generate(domain_operation,matrix["givens"]["seed"])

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
    return {anchor(n):dict(textbook_example_id=mapped[n],source_anchor_id=anchor(n),skill_id=skill_for(n),operation=mastery_for(n),mastery_type=mastery_for(n),stage=stage(n),worksheet_order=_op(n)["assessment_position"],graded=True) for n in sorted(mapped)}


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
