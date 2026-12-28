# -*- coding: utf-8 -*-
"""MathB Gencode V3 candidate for junior high 數學2上 2-1 平方根與近似值.

Stdlib only.  All arithmetic is exact (Fraction / integer isqrt); rounding is
ROUND_HALF_UP.  No network, no file access, no source material.

Public API
----------
OPERATIONS                       tuple of the 29 operation names
make_envelope(operation, seed)   -> exact seed envelope (dict)
validate_envelope(env, op=None)  -> env, or raises EnvelopeError
build(operation, envelope)       -> core spec (owner metadata + spec)
adapt(operation, envelope)       -> host multipart payload
verify_payload(payload)          -> True if payload equals a fresh rebuild

build() and adapt() accept only a valid envelope for the same operation.
Nothing arbitrary is ever hashed: type/range checks come first, then the
digest of the validated (schema, domain, operation, seed) fields is compared.
"""
from __future__ import annotations

import hashlib
import json
import re
import hmac
import random
import urllib.parse
from decimal import Decimal, localcontext
from fractions import Fraction
from math import gcd, isqrt

DOMAIN_KEY = "junior_high.kangxuan_2up_21_square_roots"
_SEED_NAMESPACE = "junior_kangxuan_2up_21_square_roots"
SCHEMA = "mathb.seed_envelope.v1"
SCOPE = tuple(["junior_high", "數學2上", "2 平方根與畢氏定理", "2-1 平方根與近似值"])
SEED_LIMIT = 2 ** 32

_SK = {
    "sym": "jh_數學2上_MeaningOfSquareRootSymbol",
    "val": "jh_數學2上_ValueOfSquareRootA",
    "roots": "jh_數學2上_MeaningOfSquareRoots",
}
_MODE = {"N": "number", "R": "relation", "A": "A_D",
         "P": "square_root_pair", "Y": "yes_no"}
_CHECKER = {"number": "rational_checker", "relation": "text_short_checker",
            "A_D": "text_short_checker", "square_root_pair": "expression_checker",
            "yes_no": "text_short_checker"}
_ANCHOR = "junior_high_math_jh_2_up_2-1_"
_IC, _EX, _SA = "in_class_practice", "textbook_example", "section_assessment"

# (order, skill, anchor tag, source_kind, stage, assessment_position, grading, modes)
_ROWS = [
    (1, "sym", "in_class_practice_001", _IC, "advanced", None, "objective", "NNN"),
    (2, "sym", "example_001", _EX, "basic", None, "objective", "RRR"),
    (3, "sym", "in_class_practice_002", _IC, "advanced", None, "objective", "RR"),
    (4, "val", "in_class_practice_003", _IC, "advanced", None, "objective", "NN"),
    (5, "val", "example_002", _EX, "basic", None, "objective", "NNNN"),
    (6, "val", "in_class_practice_004", _IC, "advanced", None, "objective", "NNNN"),
    (7, "val", "example_003", _EX, "basic", None, "objective", "N"),
    (8, "val", "in_class_practice_005", _IC, "advanced", None, "objective", "N"),
    (9, "val", "example_004", _EX, "basic", None, "objective", "A"),
    (10, "val", "in_class_practice_006", _IC, "advanced", None, "objective", "A"),
    (11, "val", "example_005", _EX, "basic", None, "objective", "NNN"),
    (12, "val", "in_class_practice_007", _IC, "advanced", None, "objective", "NNN"),
    (13, "roots", "example_006", _EX, "basic", None, "objective", "PPPP"),
    (14, "roots", "in_class_practice_008", _IC, "advanced", None, "objective", "PPPP"),
    (15, "roots", "in_class_practice_009", "thinking", "advanced", None,
     "mixed_objective_reference", "Y"),
    (16, "roots", "example_007", _EX, "basic", None, "objective", "N"),
    (17, "roots", "in_class_practice_010", _IC, "advanced", None, "objective", "N"),
    (18, "sym", "in_class_practice_011", "concept_check", "basic", None, "objective", "Y"),
    (19, "val", "in_class_practice_012", "concept_check", "basic", None, "objective", "Y"),
    (20, "val", "in_class_practice_013", "concept_check", "basic", None, "objective", "Y"),
    (21, "val", "in_class_practice_014", "concept_check", "basic", None, "objective", "Y"),
    (22, "roots", "in_class_practice_015", "concept_check", "basic", None, "objective", "Y"),
    (23, "sym", "exercise_001", _SA, "assessment", 1, "objective", "RRR"),
    (24, "val", "exercise_002", _SA, "assessment", 2, "objective", "NNN"),
    (25, "val", "exercise_003", _SA, "assessment", 3, "objective", "NNN"),
    (26, "val", "exercise_004", _SA, "assessment", 4, "objective", "NNN"),
    (27, "roots", "exercise_005", _SA, "assessment", 5, "objective", "PPP"),
    (28, "roots", "exercise_006", _SA, "assessment", 6, "objective", "N"),
    (29, "roots", "exercise_007", "challenge", "assessment", 7,
     "mixed_objective_reference", "YYY"),
]

_OP_NAMES = tuple("junior_kx_2up_21_src%02d" % r[0] for r in _ROWS)
_META = {}
for _r in _ROWS:
    _op = "junior_kx_2up_21_src%02d" % _r[0]
    _META[_op] = {
        "order": _r[0], "operation": _op, "skill_id": _SK[_r[1]],
        "source_anchor_id": "%s%s_%03d" % (_ANCHOR, _r[2], _r[0]),
        "source_kind": _r[3], "stage": _r[4], "assessment_position": _r[5],
        "grading": _r[6], "modes": [_MODE[c] for c in _r[7]],
    }


# --------------------------------------------------------------------------
# seed envelope
# --------------------------------------------------------------------------
class EnvelopeError(ValueError):
    """Raised for any malformed, tampered or wrong-operation envelope."""


_ENV_KEYS = frozenset({"schema", "domain_key", "operation", "seed", "digest"})


def _digest(operation, seed):
    text = "%s|%s|%s|%d" % (SCHEMA, DOMAIN_KEY, operation, seed)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _check_seed(seed):
    if type(seed) is not int or not 0 <= seed < SEED_LIMIT:
        raise EnvelopeError("seed must be an int in [0, 2**32)")


def _check_op(operation):
    if type(operation) is not str or operation not in _META:
        raise EnvelopeError("unknown operation")


def make_envelope(operation, seed):
    _check_op(operation)
    _check_seed(seed)
    return {"schema": SCHEMA, "domain_key": DOMAIN_KEY, "operation": operation,
            "seed": seed, "digest": _digest(operation, seed)}


def validate_envelope(envelope, operation=None):
    """Exact validation; structural checks come before any hashing."""
    if not isinstance(envelope, dict) or set(envelope) != _ENV_KEYS:
        raise EnvelopeError("envelope must have exactly the standard keys")
    if envelope["schema"] != SCHEMA or envelope["domain_key"] != DOMAIN_KEY:
        raise EnvelopeError("wrong schema or domain")
    _check_op(envelope["operation"])
    _check_seed(envelope["seed"])
    if operation is not None:
        _check_op(operation)
        if envelope["operation"] != operation:
            raise EnvelopeError("envelope belongs to another operation")
    dg = envelope["digest"]
    if type(dg) is not str or len(dg) != 64 or not dg.isascii():
        raise EnvelopeError("bad digest")
    if not hmac.compare_digest(dg, _digest(envelope["operation"], envelope["seed"])):
        raise EnvelopeError("digest mismatch")
    return envelope


# --------------------------------------------------------------------------
# exact helpers
# --------------------------------------------------------------------------
def M(s):
    return "$" + s + "$"


def SQ(s):
    return "\\sqrt{" + s + "}"


def _cmp(x, y):
    return ">" if x > y else ("<" if x < y else "=")


def _frac_str(r):
    return str(r.numerator) if r.denominator == 1 else "%d/%d" % (r.numerator, r.denominator)


def _is_term(r):
    d = r.denominator
    for p in (2, 5):
        while d % p == 0:
            d //= p
    return d == 1


def _scaled(n, k):
    sign = "-" if n < 0 else ""
    s = str(abs(n)).rjust(k + 1, "0")
    return sign + (s if k == 0 else s[:-k] + "." + s[-k:])


def _dec_str(r):
    k = 0
    while (10 ** k) % r.denominator:
        k += 1
    return _scaled(r.numerator * (10 ** k // r.denominator), k)


def _forms(r):
    out = [_frac_str(r)]
    if r.denominator != 1 and _is_term(r):
        out.append(_dec_str(r))
    return out


def _tex(r):
    sign = "-" if r < 0 else ""
    r = abs(r)
    if r.denominator == 1:
        return sign + str(r.numerator)
    return sign + "\\frac{%d}{%d}" % (r.numerator, r.denominator)


def _tex_mixed(r):
    w, rem = divmod(r.numerator, r.denominator)
    if rem == 0:
        return str(w)
    if w == 0:
        return "\\frac{%d}{%d}" % (rem, r.denominator)
    return "%d\\frac{%d}{%d}" % (w, rem, r.denominator)


def _issq_frac(r):
    return (isqrt(r.numerator) ** 2 == r.numerator
            and isqrt(r.denominator) ** 2 == r.denominator)


def _round_sqrt(r, places):
    """sqrt(r) rounded half-up to `places` decimals, as an exact decimal string."""
    x = r * (10 ** (2 * places))
    t = isqrt(x.numerator // x.denominator)
    if x >= Fraction(2 * t + 1, 2) ** 2:
        t += 1
    return _scaled(t, places)


def _nonsq(rng, lo, hi):
    while True:
        n = rng.randint(lo, hi)
        if isqrt(n) ** 2 != n:
            return n


def _prop_frac(rng, maxden, nonsq=False):
    while True:
        b = rng.randint(2, maxden)
        r = Fraction(rng.randint(1, b - 1), b)
        if nonsq and _issq_frac(r):
            continue
        return r


def _imp_frac(rng, maxden):
    while True:
        b = rng.randint(2, maxden)
        r = Fraction(rng.randint(b + 1, 4 * b), b)
        if r.denominator > 1 and not _issq_frac(r):
            return r


def _dec(rng, places, klo, khi, nonsq=False):
    """Positive terminating decimal k/10**places whose last digit is nonzero."""
    while True:
        k = rng.randint(klo, khi)
        if k % 10 == 0:
            continue
        r = Fraction(k, 10 ** places)
        if nonsq and _issq_frac(r):
            continue
        return r


def _two_fracs(rng, maxden):
    while True:
        a, b = _prop_frac(rng, maxden), _prop_frac(rng, maxden)
        if a != b:
            return a, b


def _coprime(rng, alo, ahi, blo, bhi):
    while True:
        a, b = rng.randint(alo, ahi), rng.randint(blo, bhi)
        if gcd(a, b) == 1 and b >= 2:
            return a, b


def _lin(a, b):
    head = "x" if a == 1 else ("-x" if a == -1 else "%dx" % a)
    return head + ("+%d" % b if b > 0 else "-%d" % -b)


# --------------------------------------------------------------------------
# question container
# --------------------------------------------------------------------------
class _Q:
    def __init__(self, intro):
        self.intro = intro
        self.lines, self.parts = [], []
        self.answer, self.accepted = {}, {}
        self.sol, self.refs = [], []
        self.figure = None

    def _add(self, line, mode, answer, accepted, **extra):
        k = len(self.parts) + 1
        key = "part_%d" % k
        self.lines.append("(%d) %s" % (k, line))
        part = {"key": key, "label": "(%d)" % k, "mode": mode,
                "checker": _CHECKER[mode]}
        part.update(extra)
        self.parts.append(part)
        self.answer[key] = answer
        self.accepted[key] = list(accepted)

    def num(self, line, value):
        forms = _forms(value)
        self._add(line, "number", forms[0], forms, input="number")

    def numstr(self, line, s):
        self._add(line, "number", s, [s], input="number")

    def rel(self, line, symbol):
        ch = [{"value": ">", "label": "＞"}, {"value": "<", "label": "＜"},
              {"value": "=", "label": "＝"}]
        self._add(line, "relation", symbol, [symbol], choices=ch, ui="buttons")

    def yn(self, line, truth, labels=("正確", "錯誤")):
        ch = [{"value": "yes", "label": labels[0]}, {"value": "no", "label": labels[1]}]
        a = "yes" if truth else "no"
        self._add(line, "yes_no", a, [a], choices=ch, ui="buttons")

    def ad(self, line, letter):
        ch = [{"value": c, "label": c} for c in "ABCD"]
        self._add(line, "A_D", letter, [letter], choices=ch, ui="buttons")

    def pair(self, line, answer, alts):
        self._add(line, "square_root_pair", answer, [answer] + list(alts),
                  required_form="junior_square_root_pair",
                  hint="兩個平方根寫在同一欄，可寫成 ±(…) 或用逗號分隔兩個值")

    def text(self):
        out = [self.intro, ""]
        if self.figure:
            out += ["![%s](%s)" % (self.figure["alt"], self.figure["data_url"]), ""]
        return "\n".join(out + self.lines)


_NUM_NOTE = "可用整數、分數或小數作答。"
_REL_INTRO = "請比較左式與右式的大小，選出「左式 ？ 右式」中正確的符號。"
_OK = {True: "正確", False: "不成立"}


# --------------------------------------------------------------------------
# generators (one per operation order)
# --------------------------------------------------------------------------
def _g01(rng):
    q = _Q("下列各式中，$\\sqrt{a}$ 表示 $a$ 的正平方根。請求出各式的值。" + _NUM_NOTE)
    n = rng.randint(2, 60)
    f = _prop_frac(rng, 12)
    d = _dec(rng, rng.choice((1, 2)), 11, 99)
    for t, v in ((str(n), Fraction(n)), (_tex(f), f), (_dec_str(d), d)):
        q.num(M("\\left(" + SQ(t) + "\\right)^{2}") + " 的值", v)
        q.sol.append(M("(" + SQ(t) + ")^{2}=" + t) + "，因為正數先開正平方根再平方會回到原數。")
    return q


def _g02(rng):
    q = _Q(_REL_INTRO)
    a, b, c = rng.sample(range(2, 41), 3)
    for x, y in ((a, b), (b, c)):
        s = _cmp(x, y)
        q.rel(M(SQ(str(x))) + " 與 " + M(SQ(str(y))), s)
        q.sol.append("被開方數 %d %s %d，正數的正平方根大小順序相同，所以 %s。"
                     % (x, s, y, M(SQ(str(x)) + s + SQ(str(y)))))
    r1, r2 = _two_fracs(rng, 12)
    s = _cmp(r1, r2)
    q.rel(M(SQ(_tex(r1))) + " 與 " + M(SQ(_tex(r2))), s)
    q.sol.append("通分比較被開方數：%s %s %s，所以 %s。"
                 % (_frac_str(r1), s, _frac_str(r2), M(SQ(_tex(r1)) + s + SQ(_tex(r2)))))
    return q


def _g03(rng):
    q = _Q(_REL_INTRO)
    a = rng.randint(5, 60)
    b = a + rng.choice((-1, 1)) * rng.randint(1, 3)
    s = _cmp(a, b)
    q.rel(M(SQ(str(a))) + " 與 " + M(SQ(str(b))), s)
    q.sol.append("%d %s %d，所以 %s。" % (a, s, b, M(SQ(str(a)) + s + SQ(str(b)))))
    w = rng.randint(2, 12)
    mixed = w + _prop_frac(rng, 9)
    n = rng.choice((w, w + 1))
    if rng.random() < 0.5:
        left, right, sym = str(n), _tex_mixed(mixed), _cmp(n, mixed)
    else:
        left, right, sym = _tex_mixed(mixed), str(n), _cmp(mixed, n)
    q.rel(M(SQ(left)) + " 與 " + M(SQ(right)), sym)
    q.sol.append("帶分數 %s 化為假分數是 %s，與 %d 比較被開方數後得 %s。"
                 % (M(_tex_mixed(mixed)), M(_tex(mixed)), n, M(SQ(left) + sym + SQ(right))))
    return q


def _g04(rng):
    q = _Q("求下列各平方根的值（根號表示正平方根）。" + _NUM_NOTE)
    k1 = rng.randint(11, 40)
    k2 = rng.choice([k for k in range(21, 61) if k != k1])
    for k in (k1, k2):
        q.num(M(SQ(str(k * k))) + " 的值", Fraction(k))
        q.sol.append("因為 %s，所以 %s。" % (M("%d^{2}=%d" % (k, k * k)), M(SQ(str(k * k)) + "=%d" % k)))
    return q


def _g05(rng):
    q = _Q("求下列各式的值（根號表示正平方根）。" + _NUM_NOTE)
    b, e = rng.randint(2, 9), rng.choice((4, 6))
    q.num(M(SQ("%d^{%d}" % (b, e))) + " 的值", Fraction(b ** (e // 2)))
    q.sol.append(M("%d^{%d}=(%d^{%d})^{2}" % (b, e, b, e // 2)) + "，所以值為 %d。" % (b ** (e // 2)))
    k = rng.randint(6, 25)
    q.num(M(SQ(str(k * k))) + " 的值", Fraction(k))
    q.sol.append("因為 %s，所以值為 %d。" % (M("%d^{2}=%d" % (k, k * k)), k))
    f = _prop_frac(rng, 9)
    q.num(M(SQ("\\left(" + _tex(f) + "\\right)^{2}")) + " 的值", f)
    q.sol.append("平方後再開正平方根，得到 " + M(_tex(f)) + "。")
    d = _dec(rng, 1, 2, 29)
    q.num(M(SQ("\\left(" + _dec_str(d) + "\\right)^{2}")) + " 的值", d)
    q.sol.append("平方後再開正平方根，得到 " + M(_dec_str(d)) + "。")
    return q


def _g06(rng):
    q = _Q("求下列各式的值（根號表示正平方根）。" + _NUM_NOTE)
    b, e = rng.randint(2, 12), rng.choice((4, 6, 8))
    q.num(M(SQ("%d^{%d}" % (b, e))) + " 的值", Fraction(b ** (e // 2)))
    q.sol.append(M("%d^{%d}=(%d^{%d})^{2}" % (b, e, b, e // 2)) + "，所以值為 %d。" % (b ** (e // 2)))
    k = rng.randint(26, 60)
    q.num(M(SQ(str(k * k))) + " 的值", Fraction(k))
    q.sol.append("因為 %s，所以值為 %d。" % (M("%d^{2}=%d" % (k, k * k)), k))
    a, b2 = _coprime(rng, 2, 12, 2, 12)
    q.num(M(SQ(_tex(Fraction(a * a, b2 * b2)))) + " 的值", Fraction(a, b2))
    q.sol.append("分子、分母各是平方數：%s，所以值為 %s。"
                 % (M("%d=%d^{2},\\ %d=%d^{2}" % (a * a, a, b2 * b2, b2)), M(_tex(Fraction(a, b2)))))
    root = _dec(rng, rng.choice((1, 2)), 11, 99)
    q.num(M(SQ(_dec_str(root * root))) + " 的值", root)
    q.sol.append("%s，所以值為 %s。" % (M("%s^{2}=%s" % (_dec_str(root), _dec_str(root * root))), M(_dec_str(root))))
    return q


def _bound_sol(n):
    k = isqrt(100 * n)
    lo, hi, mid = Fraction(k, 10), Fraction(k + 1, 10), Fraction(2 * k + 1, 20)
    below = n < mid * mid
    return [
        "因為 %s，" % M("%s^{2}=%s<%d<%s^{2}=%s" % (_dec_str(lo), _dec_str(lo * lo), n,
                                                   _dec_str(hi), _dec_str(hi * hi))),
        "所以 %s。" % M("%s<%s<%s" % (_dec_str(lo), SQ(str(n)), _dec_str(hi))),
        "再取中點 %s，%s，而 %d %s這個平方值，" % (
            M(_dec_str(mid)), M("%s^{2}=%s" % (_dec_str(mid), _dec_str(mid * mid))), n,
            "小於" if below else "大於"),
        "所以四捨五入到小數第一位為 %s。" % M(_dec_str(lo if below else hi)),
    ]


def _g07(rng, lo=2, hi=50):
    q = _Q("用逐次逼近法求下列平方根的近似值，並四捨五入到小數第一位。" + _NUM_NOTE)
    n = _nonsq(rng, lo, hi)
    q.numstr(M(SQ(str(n))) + " 的近似值（四捨五入到小數第一位）", _round_sqrt(Fraction(n), 1))
    q.sol += _bound_sol(n)
    return q


def _g08(rng):
    return _g07(rng, 51, 300)


def _nearest(n, pts):
    pts = sorted(pts)
    below = [p for p in pts if p * p < n]
    above = [p for p in pts if p * p > n]
    if not below:
        return above[0]
    if not above:
        return below[-1]
    m = (below[-1] + above[0]) / 2
    return below[-1] if n < m * m else above[0]


def _pick_points(rng, n, lo, hi, gap, margin):
    with localcontext() as ctx:
        ctx.prec = 40
        r = Decimal(n).sqrt()
        for _ in range(20000):
            ts = sorted(rng.sample(range(10 * lo + 2, 10 * hi - 1), 4))
            if any(b - a < gap for a, b in zip(ts, ts[1:])):
                continue
            d = sorted(abs(Decimal(t) / 10 - r) for t in ts)
            if d[0] <= Decimal("0.6") and d[1] - d[0] >= margin:
                return ts
    raise RuntimeError("no point set found")


def _svg(lo, hi, pts):
    w = 100 * (hi - lo) + 80

    def X(t):
        return 40 + (t - 10 * lo) * 10

    s = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="110" viewBox="0 0 %d 110" role="img">' % (w, w),
         '<rect x="0" y="0" width="%d" height="110" fill="#ffffff"/>' % w,
         '<line x1="40" y1="60" x2="%d" y2="60" stroke="#222222" stroke-width="2"/>' % (w - 40)]
    for t in range(10 * lo, 10 * hi + 1):
        major = t % 10 == 0
        h = 9 if major else 4
        s.append('<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="#222222" stroke-width="1"/>'
                 % (X(t), 60 - h, X(t), 60 + h))
        if major:
            s.append('<text x="%d" y="90" fill="#222222" font-size="14" text-anchor="middle">%d</text>'
                     % (X(t), t // 10))
    for t, letter in pts:
        s.append('<circle cx="%d" cy="60" r="6" fill="#d00000"/>' % X(t))
        s.append('<text x="%d" y="40" fill="#d00000" font-size="16" font-weight="bold" text-anchor="middle">%s</text>'
                 % (X(t), letter))
    s.append("</svg>")
    return "data:image/svg+xml;charset=utf-8," + urllib.parse.quote("".join(s), safe="")


def _g09(rng, adv=False):
    q = _Q("數線上有四個紅色的點 A、B、C、D，相鄰刻度之間的小格為 0.1。請回答下列問題。")
    n = _nonsq(rng, 5, 150) if adv else _nonsq(rng, 2, 40)
    k = isqrt(n)
    lo, hi = k - 1, k + 2
    ts = _pick_points(rng, n, lo, hi, 2 if adv else 3,
                      Decimal("0.03") if adv else Decimal("0.06"))
    letters = rng.sample("ABCD", 4)
    tn = int(_nearest(n, [Fraction(t, 10) for t in ts]) * 10)
    ans = letters[ts.index(tn)]
    q.figure = {"kind": "svg", "data_url": _svg(lo, hi, list(zip(ts, letters))),
                "alt": "數線上有紅色點 A、B、C、D"}
    q.ad("數線上哪一個點最接近 %s？" % M(SQ(str(n))), ans)
    q.sol.append("因為 %s，所以 %s。" % (M("%d^{2}=%d<%d<%d^{2}=%d" % (k, k * k, n, k + 1, (k + 1) ** 2)),
                                        M("%d<%s<%d" % (k, SQ(str(n)), k + 1))))
    below = [Fraction(t, 10) for t in ts if Fraction(t, 10) ** 2 < n]
    above = [Fraction(t, 10) for t in ts if Fraction(t, 10) ** 2 > n]
    if below and above:
        m = (max(below) + min(above)) / 2
        q.sol.append("夾住 %s 的兩點，其中點為 %s，%s，與 %d 比較後可知最近的點是 %s。"
                     % (M(SQ(str(n))), M(_dec_str(m)), M("%s^{2}=%s" % (_dec_str(m), _dec_str(m * m))), n, ans))
    else:
        q.sol.append("四個點都在 %s 的同一側，最靠近它的點是 %s。" % (M(SQ(str(n))), ans))
    return q


def _g10(rng):
    return _g09(rng, True)


def _calc(rng, shapes, adv):
    q = _Q("用計算機求下列平方根的近似值，並四捨五入到小數第四位。" + _NUM_NOTE)
    for shape in shapes:
        if shape == "int":
            r = Fraction(_nonsq(rng, 100, 999) if adv else _nonsq(rng, 2, 99))
            tx = str(r.numerator)
        elif shape == "dec":
            r = _dec(rng, rng.choice((1, 2)), 11, 999 if adv else 99, True)
            tx = _dec_str(r)
        elif shape == "prop":
            r = _prop_frac(rng, 15, True)
            tx = _tex(r)
        else:
            r = _imp_frac(rng, 12)
            tx = _tex(r)
        ans = _round_sqrt(r, 4)
        q.numstr(M(SQ(tx)) + " 的近似值（四捨五入到小數第四位）", ans)
        q.sol.append("計算機顯示 %s 約為 %s（第五位以後依四捨五入處理）。" % (M(SQ(tx)), M(ans)))
    return q


def _g11(rng):
    return _calc(rng, ("int", "dec", "prop"), False)


def _g12(rng):
    return _calc(rng, ("int", "dec", "imp"), True)


def _g26(rng):
    return _calc(rng, ("int", "imp", "dec"), True)


def _pair_rat(r, shown_tex):
    ans = "%s,%s" % (_frac_str(r), _frac_str(-r))
    alts = ["±" + _frac_str(r)]
    if r.denominator != 1 and _is_term(r):
        alts += ["%s,%s" % (_dec_str(r), _dec_str(-r)), "±" + _dec_str(r)]
    sol = "因為 %s，所以平方根為 %s。" % (M("(\\pm %s)^{2}=%s" % (_tex(r), shown_tex)), M("\\pm " + _tex(r)))
    return ans, alts, sol


def _pair_item(rng, kind, adv):
    if kind == "ns":
        n = _nonsq(rng, 40, 200) if adv else _nonsq(rng, 2, 40)
        return (str(n), "sqrt(%d),-sqrt(%d)" % (n, n), ["±sqrt(%d)" % n],
                "%d 不是完全平方數，兩個平方根為 %s。" % (n, M("\\pm " + SQ(str(n)))))
    if kind == "sq":
        k = rng.randint(16, 40) if adv else rng.randint(2, 15)
        r = Fraction(k)
        sh = str(k * k)
    elif kind == "fr":
        top = 15 if adv else 9
        a, b = _coprime(rng, 2, top, 2, top)
        r = Fraction(a, b)
        sh = _tex(r * r)
    elif kind == "dec":
        if adv:
            p, d = rng.choice((1, 2)), rng.choice([x for x in range(11, 100) if x % 10])
        else:
            p, d = 1, rng.choice([x for x in range(2, 20) if x % 10])
        r = Fraction(d, 10 ** p)
        sh = _dec_str(r * r)
    else:  # mixed
        b = rng.randint(2, 7)
        a = rng.choice([x for x in range(b + 1, 4 * b + 1) if gcd(x, b) == 1])
        r = Fraction(a, b)
        sh = _tex_mixed(r * r)
    ans, alts, sol = _pair_rat(r, sh)
    return sh, ans, alts, sol


def _pairs(rng, kinds, adv):
    q = _Q("求下列各數的平方根。每一題的兩個平方根都要寫出，並填在同一欄。")
    for kind in kinds:
        sh, ans, alts, sol = _pair_item(rng, kind, adv)
        q.pair(M(sh) + " 的平方根", ans, alts)
        q.sol.append(sol)
    return q


def _g13(rng):
    return _pairs(rng, ("ns", "sq", "fr", "dec"), False)


def _g14(rng):
    return _pairs(rng, ("ns", "sq", "fr", "dec"), True)


def _g27(rng):
    return _pairs(rng, ("ns", "dec", "mixed"), True)


def _g15(rng):
    q = _Q("判斷下列敘述是否正確。")
    kind = rng.choice(("int", "frac", "dec"))
    if kind == "int":
        tx = "-%d" % rng.randint(1, 50)
    elif kind == "frac":
        tx = _tex(-_prop_frac(rng, 12))
    else:
        tx = "-" + _dec_str(_dec(rng, 1, 11, 99))
    has = rng.random() < 0.5
    q.yn(M(tx) + (" 在實數範圍內有平方根。" if has else " 在實數範圍內沒有平方根。"), not has)
    q.sol.append("任何實數的平方都不小於 0，而 %s 是負數，所以沒有任何實數的平方會等於它。" % M(tx))
    q.refs.append("實數 $x$ 滿足 $x^{2}\\ge 0$，因此負數不可能是某個實數的平方，也就沒有實數平方根。")
    return q


def _g16(rng):
    q = _Q("根據平方根的意義求 $x$ 的值：先平方，再檢查符號。" + _NUM_NOTE)
    c = rng.randint(2, 9)
    a = rng.randint(2, 6)
    while True:
        x = rng.randint(-6, 8)
        b = c * c - a * x
        if b != 0:
            break
    q.num("已知 %s 的負平方根是 %s，求 %s 的值" % (M(_lin(a, b)), M("-%d" % c), M("x")), Fraction(x))
    q.sol += ["負平方根為 %s，表示 %s。" % (M("-%d" % c), M("%s=%d^{2}=%d" % (_lin(a, b), c, c * c))),
              "解得 %s。" % M("x=%d" % x),
              "檢查：根號內等於 %d，為正數，且 %s，符合負平方根。" % (c * c, M("-" + SQ(str(c * c)) + "=-%d" % c))]
    return q


def _g17(rng):
    q = _Q("根據平方根的意義，精確求出 $x$ 的值並檢查符號。" + _NUM_NOTE)
    a = rng.choice([v for v in range(-9, 10) if abs(v) >= 2])
    b = rng.choice([v for v in range(-20, 21) if v != 0])
    cc = Fraction(rng.randint(2, 19), 2)
    c_tx = _tex(cc) if rng.random() < 0.5 else _dec_str(cc)
    x = (cc * cc - b) / a
    q.num("已知 %s 的正平方根是 %s，求 %s 的值" % (M(_lin(a, b)), M(c_tx), M("x")), x)
    q.sol += ["正平方根為 %s，所以 %s。" % (M(c_tx), M("%s=\\left(%s\\right)^{2}=%s" % (_lin(a, b), c_tx, _tex(cc * cc)))),
              "解得 %s。" % M("x=" + _tex(x)),
              "檢查：根號內等於 %s，為正數，且正平方根 %s 為正，符合題意。" % (M(_tex(cc * cc)), M(c_tx))]
    return q


def _g18(rng):
    q = _Q("判斷下列敘述是否正確（根號表示正平方根）。")
    r1, r2 = _two_fracs(rng, 12)
    actual = ">" if r1 > r2 else "<"
    truth = rng.random() < 0.5
    sign = actual if truth else ("<" if actual == ">" else ">")
    q.yn(M(SQ(_tex(r1)) + sign + SQ(_tex(r2))), truth)
    q.sol.append("正數的大小順序與其正平方根相同；%s %s %s，所以敘述%s。"
                 % (_frac_str(r1), actual, _frac_str(r2), "正確" if truth else "錯誤"))
    return q


def _g19(rng):
    q = _Q("判斷下列等式是否正確（根號表示正平方根）。")
    k = rng.randint(4, 40)
    truth = rng.random() < 0.5
    stated = k if truth else rng.choice([v for v in (k + 1, k - 1, 2 * k) if v > 0 and v != k])
    q.yn(M(SQ(str(k * k)) + "=%d" % stated), truth)
    q.sol.append("因為 %s，所以 %d 的正平方根是 %d，等式%s。"
                 % (M("%d^{2}=%d" % (k, k * k)), k * k, k, _OK[truth]))
    return q


def _g20(rng):
    q = _Q("判斷下列等式是否正確（根號表示正平方根）。")
    b = rng.randint(2, 6)
    a = rng.choice([v for v in range(b + 1, 4 * b + 1) if gcd(v, b) == 1])
    r = Fraction(a, b)
    truth = rng.random() < 0.5
    if truth:
        p = r
    else:
        while True:
            p = r + rng.choice((-1, 1)) * Fraction(rng.randint(1, 2), b)
            if p > 1 and p.denominator > 1 and p != r:
                break
    q.yn(M(SQ(_tex_mixed(r * r)) + "=" + _tex_mixed(p)), truth)
    q.sol.append("化成假分數：%s，且 %s，所以正平方根為 %s，等式%s。"
                 % (M(_tex(r * r)), M("\\left(%s\\right)^{2}=%s" % (_tex(r), _tex(r * r))),
                    M(_tex_mixed(r)), _OK[truth]))
    return q


def _g21(rng):
    q = _Q("判斷下列等式是否正確（根號表示正平方根）。")
    p = rng.choice((1, 2))
    root = Fraction(rng.choice([v for v in range(11, 100) if v % 10]), 10 ** p)
    truth = rng.random() < 0.5
    stated = root if truth else rng.choice((root * 10, root / 10, root + Fraction(1, 10 ** p)))
    q.yn(M(SQ(_dec_str(root * root)) + "=" + _dec_str(stated)), truth)
    q.sol.append("%s，所以正平方根是 %s，等式%s。"
                 % (M("%s^{2}=%s" % (_dec_str(root), _dec_str(root * root))), M(_dec_str(root)), _OK[truth]))
    return q


def _g22(rng):
    q = _Q("判斷下列敘述是否正確。")
    n = _nonsq(rng, 2, 40)
    N, S, NS = str(n), SQ(str(n)), "-" + SQ(str(n))
    A, B, truth = rng.choice([(S, N, True), (NS, N, True), (N, S, False), (N, NS, False)])
    q.yn(M(A) + " 是 " + M(B) + " 的平方根。", truth)
    q.sol.append("%s 的平方根是 %s 與 %s；「被開方數」與「平方根」的角色不能對調，所以敘述%s。"
                 % (M(N), M(S), M(NS), "正確" if truth else "錯誤"))
    return q


def _g23(rng):
    q = _Q(_REL_INTRO)
    while True:
        da = _dec(rng, rng.choice((1, 2)), 11, 99)
        db = _dec(rng, rng.choice((1, 2)), 11, 99)
        if da != db:
            break
    s = _cmp(da, db)
    q.rel(M(SQ(_dec_str(da))) + " 與 " + M(SQ(_dec_str(db))), s)
    q.sol.append("比較被開方數 %s 與 %s，得 %s。" % (_dec_str(da), _dec_str(db), M(SQ(_dec_str(da)) + s + SQ(_dec_str(db)))))
    r1, r2 = _two_fracs(rng, 12)
    s = _cmp(r1, r2)
    q.rel(M(SQ(_tex(r1))) + " 與 " + M(SQ(_tex(r2))), s)
    q.sol.append("通分後比較被開方數，得 %s。" % M(SQ(_tex(r1)) + s + SQ(_tex(r2))))
    a, b = rng.sample(range(2, 61), 2)
    s = _cmp(-a, -b)
    q.rel(M("-" + SQ(str(a))) + " 與 " + M("-" + SQ(str(b))), s)
    q.sol.append("%s；兩邊同乘 -1，不等號方向要反過來，得 %s。"
                 % (M(SQ(str(a)) + _cmp(a, b) + SQ(str(b))), M("-" + SQ(str(a)) + s + "-" + SQ(str(b)))))
    return q


def _g24(rng):
    q = _Q("求下列各式的值（根號表示正平方根）。" + _NUM_NOTE)
    f = _prop_frac(rng, 12) * rng.choice((1, -1))
    q.num(M(SQ("\\left(" + _tex(f) + "\\right)^{2}")) + " 的值", abs(f))
    q.sol.append("先平方得 %s，開正平方根得 %s。" % (M(_tex(f * f)), M(_tex(abs(f)))))
    k = rng.randint(5, 30)
    q.num(M("-" + SQ(str(k * k))) + " 的值", Fraction(-k))
    q.sol.append("%d 的正平方根是 %d，前面的負號保留，得 %s。" % (k * k, k, M("-%d" % k)))
    d = _dec(rng, 1, 2, 29) * rng.choice((1, -1))
    q.num(M(SQ("\\left(" + _dec_str(d) + "\\right)^{2}")) + " 的值", abs(d))
    q.sol.append("先平方得 %s，開正平方根得 %s。" % (M(_dec_str(d * d)), M(_dec_str(abs(d)))))
    return q


def _g25(rng):
    q = _Q("下列各題的答案皆為整數。")
    n = _nonsq(rng, 3, 150)
    k = isqrt(n)
    q.num("%s 的整數部分" % M(SQ(str(n))), Fraction(k))
    q.num("%s 介於兩個連續整數之間，較小的整數" % M("-" + SQ(str(n))), Fraction(-(k + 1)))
    q.num("%s 介於兩個連續整數之間，較大的整數" % M("-" + SQ(str(n))), Fraction(-k))
    q.sol += ["因為 %s，所以 %s，整數部分為 %d。" % (M("%d^{2}=%d<%d<%d^{2}=%d" % (k, k * k, n, k + 1, (k + 1) ** 2)),
                                                    M("%d<%s<%d" % (k, SQ(str(n)), k + 1)), k),
              "各邊乘以 -1 並反向：%s。" % M("-%d<-%s<-%d" % (k + 1, SQ(str(n)), k)),
              "所以較小的整數為 %d，較大的整數為 %d。" % (-(k + 1), -k)]
    return q


def _g28(rng):
    q = _Q("已知下列等式成立（根號表示正平方根），求 $x$ 的值，並確認根號內為正數。" + _NUM_NOTE)
    k = rng.randint(2, 40)
    a = rng.choice([v for v in range(-9, 10) if abs(v) >= 2])
    b = rng.choice([v for v in range(-15, 16) if v != 0])
    x = Fraction(k - b, a)
    q.num(M(SQ(_lin(a, b)) + "=" + SQ(str(k))) + "，求 " + M("x") + " 的值", x)
    q.sol += ["兩邊的正平方根相等，所以被開方數相等：%s。" % M("%s=%d" % (_lin(a, b), k)),
              "解得 %s。" % M("x=" + _tex(x)),
              "檢查：根號內等於 %d，為正數，定義域成立。" % k]
    return q


def _g29(rng):
    m, n = rng.sample(range(2, 31), 2)
    q = _Q("設 $m=%d$、$n=%d$ 是兩個不相等的正數，$a$ 是 $m$ 的任一個實數平方根，"
           "$b$ 是 $n$ 的任一個實數平方根。判斷下列敘述是否正確。" % (m, n))
    t1 = rng.random() < 0.5
    q.yn("$a$ 可能是負數。" if t1 else "$a$ 一定是正數。", t1)
    t2 = rng.random() < 0.5
    sym = ">" if m > n else "<"
    claim = ("a^{2}%sb^{2}" if t2 else "a%sb") % sym
    q.yn("因為 $m%sn$，所以 $%s$ 一定成立。" % (sym, claim), t2)
    t3 = rng.random() < 0.5
    q.yn("$b$ 可能是負數。" if t3 else "$b$ 一定不是負數。", t3)
    q.sol += ["正數有兩個互為相反數的實數平方根，所以 $a$、$b$ 都可能是正數，也都可能是負數。",
              "平方後 $a^{2}=m$、$b^{2}=n$，所以 $a^{2}$ 與 $b^{2}$ 的大小順序一定與 $m$、$n$ 相同。"]
    if m > n:
        cex = "反例：$m>n$，取 $a=-%s$、$b=%s$，則 $a<b$，所以「$a>b$ 一定成立」是錯的。" % (SQ(str(m)), SQ(str(n)))
    else:
        cex = "反例：$m<n$，取 $a=%s$、$b=-%s$，則 $a>b$，所以「$a<b$ 一定成立」是錯的。" % (SQ(str(m)), SQ(str(n)))
    q.refs += [cex, "正數的實數平方根有一正一負兩個，因此 $a$ 不一定是正數，$b$ 也可能是負數。"]
    return q


_GEN = {1: _g01, 2: _g02, 3: _g03, 4: _g04, 5: _g05, 6: _g06, 7: _g07, 8: _g08,
        9: _g09, 10: _g10, 11: _g11, 12: _g12, 13: _g13, 14: _g14, 15: _g15,
        16: _g16, 17: _g17, 18: _g18, 19: _g19, 20: _g20, 21: _g21, 22: _g22,
        23: _g23, 24: _g24, 25: _g25, 26: _g26, 27: _g27, 28: _g28, 29: _g29}


# --------------------------------------------------------------------------
# public builders
# --------------------------------------------------------------------------
def _owner(op):
    m = _META[op]
    return {"operation": op, "domain_key": DOMAIN_KEY, "scope": list(SCOPE),
            "skill_id": m["skill_id"], "source_anchor_id": m["source_anchor_id"],
            "source_kind": m["source_kind"], "stage": m["stage"],
            "assessment_position": m["assessment_position"], "order": m["order"]}


def _make_q(op, envelope):
    rng = random.Random("%s|%s|%d" % (_SEED_NAMESPACE, op, envelope["seed"]))
    q = _GEN[_META[op]["order"]](rng)
    if [p["mode"] for p in q.parts] != _META[op]["modes"]:
        raise RuntimeError("field modes drifted from the contract")
    return q



FORMAL = _META
OPERATIONS = {k:v["order"] for k,v in FORMAL.items()}
SKILLS = tuple(_SK.values())

def _op(order):
    if type(order) is int and 1<=order<=len(_OP_NAMES):return _META[_OP_NAMES[order-1]]
    if order in _META:return _META[order]
    raise ValueError("unknown operation")

def anchor(order):return _op(order)["source_anchor_id"]
def skill_for(order):return _op(order)["skill_id"]
def stage(order):return _op(order)["stage"]
def mastery_for(order):return _op(order)["operation"]

def generate(order,seed):
    m=_op(order);op=m["operation"];e=make_envelope(op,seed);q=_make_q(op,e)
    parts=[]
    for orig in q.parts:
        part=dict(orig);mode=part["mode"]
        part["checker_key"]=part["checker"]
        part["equivalence_type"]="numeric_equivalence" if mode=="number" else "normalized_string" if mode in ("relation","A_D","yes_no") else "algebraic_equivalence"
        part["input_type"]="number" if mode=="number" else "text" if mode=="square_root_pair" else "select"
        if "choices" in part:part["choices"]=[c["value"] if isinstance(c,dict) else c for c in part["choices"]]
        if mode=="square_root_pair":part["required_form"]="junior_square_root_pair"
        part.pop("ui",None)
        parts.append(part)
    answer=dict(q.answer)
    for part in parts:
        if part["mode"]=="yes_no":
            part["choices"]=["是","否"]
            answer[part["key"]]={"yes":"是","no":"否"}[answer[part["key"]]]
    text=q.text()
    result=dict(question_text=text,question=text,correct_answer=dict(answer),answer=answer,answer_type="multi_part",
        presentation_mode="multiple_inputs",component_id=m["source_anchor_id"],problem_type_id=op,source_kind=m["stage"],
        skill_id=m["skill_id"],domain_key=DOMAIN_KEY,stage=m["stage"],source_order=m["order"],assessment_position=m["assessment_position"],
        grading=m["grading"],variation_available=True,handwriting_allowed=True,reference_visibility="after_grade",
        answer_contract=dict(answer_type="multi_part",checker="multi_part_answer_checker",parts=parts,grading=m["grading"],presentation_mode="multiple_inputs"),
        reference_solution=list(q.sol)+list(q.refs),input_mapping={part["key"]:part["label"] for part in parts})
    if q.figure:
        from core.junior_generated_visual import data_url
        url=q.figure["data_url"]
        if not url.startswith("data:image/svg+xml;charset=utf-8,"):raise ValueError("unexpected_visual")
        svg=urllib.parse.unquote(url.split(",",1)[1])
        result["image_base64"]=data_url([{"svg":svg}])
        result["visual_spec"]={"kind":"image","placement":"stem","handwriting_allowed":True}
        # Remove model's Markdown image URL and let the standard handwriting figure renderer show it once.
        text=re.sub(r"^!\[[^\n]*?\]\(data:image/svg\+xml[^\n]*\)\s*$","",text,flags=re.M)
        result["question_text"]=result["question"]=text
    return result

def build(*,seed,domain_operation,constraints=None):
    if domain_operation not in OPERATIONS:raise ValueError("unknown operation")
    seed=random.SystemRandom().getrandbits(32) if seed is None else seed
    q=generate(domain_operation,seed)
    return {"domain_operation":domain_operation,"answer":q["answer"],"givens":{"seed":seed,"source_anchor_id":anchor(domain_operation)}}

def validate(envelope,**_):
    try:
        return isinstance(envelope,dict) and build(seed=envelope["givens"]["seed"],domain_operation=envelope["domain_operation"])==envelope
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
