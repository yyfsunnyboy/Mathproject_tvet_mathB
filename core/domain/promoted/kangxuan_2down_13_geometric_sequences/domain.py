# -*- coding: utf-8 -*-
"""Candidate 13: 數學2下 1-3 等比數列 (26 deterministic variants).

Standalone, standard library only.  Public API:
    build(*, seed, domain_operation, constraints=None) -> envelope dict
    validate(envelope) -> bool        (rebuilds the envelope exactly)
    adapt(matrix, *, domain_operation, **_) -> generate(order, seed) payload
    generate(order, seed) -> full multi-part payload
    check_answers(payload, responses) -> {part_key: bool}   (local grader)

All arithmetic is exact (fractions.Fraction); floats are only used for SVG
coordinates and for the numeric sampling inside the local expression grader.
Expression answers use the notation  sqrt(n), ^, /, *  (e.g. "2*sqrt(3)", "r^2").
"""
from __future__ import annotations

import ast
import hashlib
import math
import random
from fractions import Fraction

__all__ = ["build", "validate", "adapt", "generate", "check_answers",
           "DOMAIN_KEY", "SPECS", "BY_OPERATION"]

DOMAIN_KEY = "junior_kangxuan_2down_13_geometric_sequences"
_PREFIX = "junior_high_math_jh_2_down_1-3_"
_SKILL = {
    "S": "jh_數學2下_GeometricSequence",
    "N": "jh_數學2下_NthTermOfGeometricSequence",
    "M": "jh_數學2下_GeometricMean",
}

# order, skill, anchor tail, stage, assessment_position
_META = [
    (1, "S", "in_class_practice_001_001", "advanced", None),
    (2, "S", "example_001_002", "basic", None),
    (3, "S", "in_class_practice_002_003", "advanced", None),
    (4, "S", "example_002_004", "basic", None),
    (5, "S", "in_class_practice_003_005", "advanced", None),
    (6, "N", "example_003_006", "basic", None),
    (7, "N", "in_class_practice_004_007", "advanced", None),
    (8, "N", "in_class_practice_005_008", "review", None),
    (9, "N", "example_004_009", "basic", None),
    (10, "N", "in_class_practice_006_010", "advanced", None),
    (11, "N", "example_005_011", "basic", None),
    (12, "N", "in_class_practice_007_012", "advanced", None),
    (13, "M", "example_006_013", "basic", None),
    (14, "M", "in_class_practice_008_014", "advanced", None),
    (15, "M", "example_007_015", "basic", None),
    (16, "M", "in_class_practice_009_016", "advanced", None),
    (17, "S", "in_class_practice_010_017", "review", None),
    (18, "S", "in_class_practice_011_018", "basic", None),
    (19, "N", "in_class_practice_012_019", "basic", None),
    (20, "M", "in_class_practice_013_020", "basic", None),
    (21, "S", "exercise_001_021", "assessment", 1),
    (22, "N", "exercise_002_022", "assessment", 2),
    (23, "N", "exercise_003_023", "assessment", 3),
    (24, "M", "exercise_004_024", "assessment", 4),
    (25, "M", "exercise_005_025", "assessment", 5),
    (26, "S", "exercise_006_026", "assessment", 6),
]


def _kind_of(tail):
    if tail.startswith("in_class_practice"):
        return "in_class_practice"
    if tail.startswith("example"):
        return "textbook_example"
    return "textbook_exercise"


SPECS = {}
for _o, _sk, _tail, _stage, _pos in _META:
    SPECS[_o] = {
        "order": _o,
        "operation": "junior_kx_2down_13_src%02d" % _o,
        "skill_id": _SKILL[_sk],
        "anchor": _PREFIX + _tail,
        "origin_kind": _kind_of(_tail),
        "stage": _stage,
        "assessment_position": _pos,
    }
BY_OPERATION = {s["operation"]: s for s in SPECS.values()}

_MODE_INFO = {
    "number": ("rational_checker", "numeric_equivalence", "text"),
    "expression": ("expression_checker", "algebraic_equivalence", "text"),
    "yes_no": ("text_short_checker", "normalized_string", "select"),
    "A_B_C": ("text_short_checker", "normalized_string", "select"),
}
_CHOICES = {"yes_no": ["是", "否"], "A_B_C": ["A", "B", "C"]}
_SELECT_HINT = {"yes_no": "（是／否）", "A_B_C": "（A／B／C）"}


# ----------------------------------------------------------------- helpers
def _norm_seed(seed):
    if isinstance(seed, bool):
        raise TypeError("seed must be an integer")
    if isinstance(seed, int):
        return seed
    if isinstance(seed, str) and seed.strip().lstrip("-").isdigit():
        return int(seed.strip())
    raise TypeError("seed must be an integer")


def _rng(order, seed):
    return random.Random("jh13|%d|%d" % (order, seed))


def _fs(x):
    return str(Fraction(x))


def _tex(x):
    x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    sign = "-" if x < 0 else ""
    return sign + "\\frac{" + str(abs(x.numerator)) + "}{" + str(x.denominator) + "}"


def _dec(x):
    x = Fraction(x)
    k = 0
    while (x * 10 ** k).denominator != 1:
        k += 1
        if k > 12:
            raise ValueError("not a terminating decimal")
    n = int(x * 10 ** k)
    sign = "-" if n < 0 else ""
    n = abs(n)
    if k == 0:
        return sign + str(n)
    s = str(n).rjust(k + 1, "0")
    return sign + s[:-k] + "." + s[-k:]


def _m(s):
    return "$" + s + "$"


def _seq(items):
    return _m(", ".join(items))


SQ = r"\square"


def _isqrt_split(n):
    """n = q*q*p with p square-free -> (q, p)."""
    q = math.isqrt(n)
    while q > 1:
        if n % (q * q) == 0:
            return q, n // (q * q)
        q -= 1
    return 1, n


def _rad_term(coef, k, e):
    """coef * (sqrt k)**e  ->  (rational coefficient, odd flag)."""
    return Fraction(coef) * Fraction(k) ** (e // 2), e % 2


def _rad_expr(c, k, odd):
    c = Fraction(c)
    if not odd:
        return _fs(c)
    if c == 1:
        return "sqrt(%d)" % k
    if c == -1:
        return "-sqrt(%d)" % k
    return "%s*sqrt(%d)" % (_fs(c), k)


def _rad_tex(c, k, odd):
    c = Fraction(c)
    if not odd:
        return _tex(c)
    root = "\\sqrt{" + str(k) + "}"
    if c == 1:
        return root
    if c == -1:
        return "-" + root
    return _tex(c) + root


def _mono_expr(c, var):
    c = Fraction(c)
    if c == 1:
        return var
    if c == -1:
        return "-" + var
    if c.denominator == 1:
        return "%d*%s" % (c.numerator, var)
    return "%d/%d*%s" % (c.numerator, c.denominator, var)


def _mono_tex(c, var):
    c = Fraction(c)
    if c == 1:
        return var
    if c == -1:
        return "-" + var
    return _tex(c) + var


def _cpow_tex(c, var, k):
    if k == 0:
        return str(c)
    pre = "" if c == 1 else ("-" if c == -1 else str(c))
    return pre + var + ("" if k == 1 else "^{" + str(k) + "}")


def _lin_x(a):
    if a == 0:
        return "x"
    return "x+%d" % a if a > 0 else "x-%d" % (-a)


def _paren(x):
    x = Fraction(x)
    return "(" + _tex(x) + ")" if x < 0 else _tex(x)


def _num(label, val):
    return {"mode": "number", "label": label, "answer": _fs(val)}


def _expr(label, s):
    return {"mode": "expression", "label": label, "answer": s}


def _yn(label, truth):
    return {"mode": "yes_no", "label": label, "answer": "是" if truth else "否"}


def _abc(label, letter):
    return {"mode": "A_B_C", "label": label, "answer": letter}


def _abc_options(rng, correct, wrongs):
    opts = [correct] + list(wrongs)
    if len(set(opts)) != 3:
        raise ValueError("ambiguous options")
    rng.shuffle(opts)
    letters = "ABC"
    lines = ["(%s) %s" % (letters[i], opts[i]) for i in range(3)]
    return lines, letters[opts.index(correct)]


def _nz(lo, hi):
    return [v for v in range(lo, hi + 1) if v != 0]


# --------------------------------------------------------------- SVG pieces
def _f(v):
    return "%.1f" % float(v)


def _svg_open(vb_w, vb_h, title):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="100%%" '
            'preserveAspectRatio="xMidYMid meet" role="img" style="max-width:480px;height:auto">'
            '<title>%s</title>' % (vb_w, vb_h, title))


def _svg_tree(b):
    ys = [34, 104, 174]
    leaves = b * b
    x0, x1 = 120.0, 380.0
    l2 = [x0 + (x1 - x0) * i / (leaves - 1) for i in range(leaves)]
    l1 = [sum(l2[j * b:(j + 1) * b]) / b for j in range(b)]
    l0 = [sum(l1) / b]
    levels = [l0, l1, l2]
    out = [_svg_open(400, 210, "分枝樹狀圖")]
    for lv in (1, 2):
        for j, cx in enumerate(levels[lv]):
            px = levels[lv - 1][j // b]
            out.append('<line x1="%s" y1="%d" x2="%s" y2="%d" stroke="#4a6fa5" stroke-width="2"/>'
                       % (_f(px), ys[lv - 1], _f(cx), ys[lv]))
    for lv in range(3):
        for cx in levels[lv]:
            out.append('<circle cx="%s" cy="%d" r="9" fill="#e8f0fe" stroke="#1f4e9c" stroke-width="2"/>'
                       % (_f(cx), ys[lv]))
    for lv in range(3):
        out.append('<text x="10" y="%d" font-size="14" fill="#222">第%d層</text>' % (ys[lv] + 5, lv + 1))
    out.append("</svg>")
    return "".join(out)


def _svg_bounce(H, hs):
    ground = 205
    top = 140
    s = Fraction(top) / Fraction(H)
    xs = [70, 190, 310, 430]
    out = [_svg_open(450, 268, "球的落下與反彈示意圖")]
    out.append('<line x1="20" y1="%d" x2="445" y2="%d" stroke="#555" stroke-width="2"/>' % (ground, ground))
    out.append('<line x1="70" y1="%s" x2="70" y2="%d" stroke="#999" stroke-width="1.5" stroke-dasharray="4 4"/>'
               % (_f(ground - top), ground))
    for i in range(3):
        mid = (xs[i] + xs[i + 1]) / 2.0
        cy = ground - 2 * Fraction(hs[i]) * s
        out.append('<path d="M %d %d Q %s %s %d %d" fill="none" stroke="#1f4e9c" stroke-width="2"/>'
                   % (xs[i], ground, _f(mid), _f(cy), xs[i + 1], ground))
    for i in range(4):
        out.append('<circle cx="%d" cy="%d" r="3" fill="#555"/>' % (xs[i], ground))
    out.append('<circle cx="70" cy="%s" r="6" fill="#d9534f"/>' % _f(ground - top))
    out.append('<text x="70" y="18" font-size="13" text-anchor="middle" fill="#222">釋放高度</text>')
    out.append('<text x="70" y="42" font-size="13" text-anchor="middle" fill="#222">%s 公分</text>' % _fs(H))
    for i in range(3):
        mid = (xs[i] + xs[i + 1]) / 2.0
        py = ground - Fraction(hs[i]) * s
        out.append('<text x="%s" y="%s" font-size="13" text-anchor="middle" fill="#222">第%d次反彈</text>'
                   % (_f(mid), "228", i + 1))
        out.append('<text x="%s" y="%s" font-size="13" text-anchor="middle" fill="#222">%s 公分</text>'
                   % (_f(mid), "250", _fs(hs[i])))
    out.append('<text x="22" y="220" font-size="13" fill="#222">地面</text>')
    out.append("</svg>")
    return "".join(out)


# ------------------------------------------------------------------ builders
def _op1(rng, seed):
    kinds = ["non", "dec", "const", "alt"]
    rng.shuffle(kinds)
    lines = ["判斷下列各數列是否為等比數列；每一小題有三個選項，請選出最符合的一項。"]
    parts, sol = [], []
    for i, kind in enumerate(kinds, 1):
        if kind == "non":
            a = rng.randint(1, 6)
            d = rng.randint(1, 4)
            terms = [Fraction(a + d * j) for j in range(4)]
            r1, r2 = terms[1] / terms[0], terms[2] / terms[1]
            correct = "不是等比數列"
            wrongs = ["是等比數列，公比為 " + _m(_tex(r1)), "是等比數列，公比為 " + _m(_tex(r2))]
            shown = [_tex(t) for t in terms]
            why = "相鄰兩項的比分別是 $%s$、$%s$，並不相等，所以不是等比數列。" % (_tex(r1), _tex(r2))
        elif kind == "dec":
            r = rng.choice([Fraction(1, 5), Fraction(2, 5), Fraction(1, 2), Fraction(4, 5)])
            a = Fraction(rng.choice([10, 20, 25, 40, 50, 100]))
            terms = [a * r ** j for j in range(4)]
            correct = "是等比數列，公比為 " + _m(_dec(r))
            wrongs = ["是等比數列，公比為 " + _m(_dec(1 / r)), "不是等比數列"]
            shown = [_dec(t) for t in terms]
            why = "每一項都是前一項的 $%s$ 倍，是等比數列，公比為 $%s$。" % (_dec(r), _dec(r))
        elif kind == "const":
            c = rng.choice(_nz(-9, 9))
            terms = [Fraction(c)] * 4
            correct = "是等比數列，公比為 " + _m("1")
            wrongs = ["不是等比數列", "是等比數列，公比為 " + _m("0")]
            shown = [str(c)] * 4
            why = "每一項都是前一項的 $1$ 倍，是等比數列，公比為 $1$。"
        else:
            u, v = rng.choice([(1, 2), (2, 3), (1, 3), (3, 2), (3, 4)])
            r = -Fraction(u, v)
            a = Fraction(rng.choice([-1, 1]) * rng.randint(1, 2) * v ** 3)
            terms = [a * r ** j for j in range(4)]
            correct = "是等比數列，公比為 " + _m(_tex(r))
            wrongs = ["是等比數列，公比為 " + _m(_tex(-r)), "不是等比數列"]
            shown = [_tex(t) for t in terms]
            why = "每一項都是前一項乘以 $%s$，正負交替，是等比數列，公比為 $%s$。" % (_tex(r), _tex(r))
        opts, letter = _abc_options(rng, correct, wrongs)
        lines.append("(%d) 數列：%s" % (i, _seq(shown + [r"\cdots"])))
        lines.extend(opts)
        parts.append(_abc("第 (%d) 小題的選項" % i, letter))
        sol.append("(%d) %s" % (i, why))
    return {"stem": "\n".join(lines), "parts": parts, "solution": sol}


def _op2(rng, seed):
    a, r = rng.randint(1, 5), rng.randint(2, 4)
    t = [a * r ** j for j in range(4)]
    b, s, n = rng.randint(1, 5), rng.choice([-2, -3]), rng.randint(5, 6)
    ans = b * s ** (n - 1)
    stem = ("(1) 等比數列 $\\langle a_n\\rangle$ 的首項 $a_1=%d$，公比 $r=%d$，寫出它的前四項。\n"
            "(2) 另一個等比數列 $\\langle b_n\\rangle$ 的首項 $b_1=%d$，公比 $r=%d$，求第 $%d$ 項 $b_{%d}$。"
            % (a, r, b, s, n, n))
    parts = [_num("(1) 第 1 項", t[0]), _num("(1) 第 2 項", t[1]), _num("(1) 第 3 項", t[2]),
             _num("(1) 第 4 項", t[3]), _num("(2) 第 %d 項" % n, ans)]
    sol = ["(1) 每項乘以公比 $%d$：$%s$。" % (r, ", ".join(map(str, t))),
           "(2) $b_{%d}=%d\\times(%d)^{%d}=%d$。" % (n, b, s, n - 1, ans)]
    return {"stem": stem, "parts": parts, "solution": sol}


def _op3(rng, seed):
    a, r = -rng.randint(1, 5), rng.randint(2, 4)
    t = [a * r ** j for j in range(5)]
    c, n = rng.choice(_nz(-9, 9)), rng.randint(10, 41)
    ans = c * (-1) ** (n - 1)
    stem = ("(1) 等比數列 $\\langle a_n\\rangle$ 的首項 $a_1=%d$，公比 $r=%d$，寫出它的前五項。\n"
            "(2) 另一個等比數列 $\\langle b_n\\rangle$ 的首項 $b_1=%d$，公比 $r=-1$，求第 $%d$ 項 $b_{%d}$。"
            % (a, r, c, n, n))
    parts = [_num("(1) 第 %d 項" % (j + 1), t[j]) for j in range(5)] + [_num("(2) 第 %d 項" % n, ans)]
    sol = ["(1) 每項乘以公比 $%d$：$%s$。" % (r, ", ".join(map(str, t))),
           "(2) $b_{%d}=%d\\times(-1)^{%d}=%d$。" % (n, c, n - 1, ans)]
    return {"stem": stem, "parts": parts, "solution": sol}


def _op4(rng, seed):
    # (1) integer sequence, two missing ends
    a, r = rng.randint(1, 4), rng.randint(2, 4)
    sa = [a * r ** j for j in range(5)]
    # (2) ratio sqrt(k): a2*sqrt k, a2*k, a2*k*sqrt k, ?, ?
    k = rng.choice([2, 3, 5, 6, 7])
    a2 = rng.randint(1, 4)
    g1 = _rad_term(a2, k, 1)
    g2 = _rad_term(a2, k, 2)
    g3 = _rad_term(a2, k, 3)
    s4 = _rad_term(a2, k, 4)
    s5 = _rad_term(a2, k, 5)
    # (3) symbolic ends, rational ratio u/v
    var = rng.choice(["a", "b", "m", "n", "x", "y"])
    u, v = rng.choice([(1, 2), (1, 3), (2, 3), (3, 2)])
    kk = rng.choice([1, 2])
    e1 = kk * v ** 4
    mids = [kk * u * v ** 3, kk * u * u * v * v, kk * u ** 3 * v]
    e2 = kk * u ** 4
    stem = ("(1) 在整數等比數列中填入兩端的空格：%s\n"
            "(2) 等比數列的前三項為 %s，求接下來的兩項：%s\n"
            "(3) 設 $%s\\ne0$，在等比數列中填入兩端的空格：%s"
            % (_seq([SQ] + [str(x) for x in sa[1:4]] + [SQ]),
               _seq([_rad_tex(*g1[:1], k, g1[1]), _rad_tex(g2[0], k, g2[1]), _rad_tex(g3[0], k, g3[1])]),
               _seq([SQ, SQ]),
               var, _seq([SQ] + [_mono_tex(x, var) for x in mids] + [SQ])))
    parts = [_num("(1) 左端空格", sa[0]), _num("(1) 右端空格", sa[4]),
             _num("(2) 第 4 項", s4[0]),
             _expr("(2) 第 5 項", _rad_expr(s5[0], k, s5[1])),
             _expr("(3) 左端空格", _mono_expr(e1, var)), _expr("(3) 右端空格", _mono_expr(e2, var))]
    sol = ["(1) 公比為 $%d$，左端為 $%d$，右端為 $%d$。" % (r, sa[0], sa[4]),
           "(2) 公比為 $\\sqrt{%d}$，第 4 項為 $%s$，第 5 項為 $%s$。"
           % (k, _rad_tex(s4[0], k, s4[1]), _rad_tex(s5[0], k, s5[1])),
           "(3) 公比為 $\\frac{%d}{%d}$，左端為 $%s$，右端為 $%s$。"
           % (u, v, _mono_tex(e1, var), _mono_tex(e2, var))]
    return {"stem": stem, "parts": parts, "solution": sol}


def _op5(rng, seed):
    # (1) rational / integer sequence
    u, v = rng.choice([(1, 2), (2, 3), (3, 2), (1, 3), (2, 1), (3, 1)])
    sgn = rng.choice([1, -1])
    k, w = rng.choice([1, 2]), rng.choice([1, 1, 2, 3])
    r = Fraction(sgn * u, v)
    a = Fraction(k * v ** 4, w)
    ta = [a * r ** j for j in range(5)]
    # (2) radical ratio  T_i = a2 * s^i * (sqrt k)^(i+1)
    kk = rng.choice([2, 3, 5, 6, 7])
    a2 = rng.randint(1, 3)
    s = rng.choice([1, -1])
    tb = [_rad_term(a2 * s ** i, kk, i + 1) for i in range(5)]
    # (3) symbolic, negative integer ratio
    var = rng.choice(["a", "b", "m", "n", "x", "y"])
    rc = rng.choice([-2, -3])
    kc = rng.choice([1, 2, 3])
    tc = [kc * rc ** j for j in range(5)]
    stem = ("(1) 在等比數列中填入兩端的空格：%s\n"
            "(2) 在等比數列中填入兩端的空格：%s\n"
            "(3) 設 $%s\\ne0$，在等比數列中填入兩端的空格：%s"
            % (_seq([SQ] + [_tex(x) for x in ta[1:4]] + [SQ]),
               _seq([SQ] + [_rad_tex(c, kk, o) for c, o in tb[1:4]] + [SQ]),
               var, _seq([SQ] + [_mono_tex(x, var) for x in tc[1:4]] + [SQ])))
    parts = [_num("(1) 左端空格", ta[0]), _num("(1) 右端空格", ta[4]),
             _expr("(2) 左端空格", _rad_expr(tb[0][0], kk, tb[0][1])),
             _expr("(2) 右端空格", _rad_expr(tb[4][0], kk, tb[4][1])),
             _expr("(3) 左端空格", _mono_expr(tc[0], var)), _expr("(3) 右端空格", _mono_expr(tc[4], var))]
    sol = ["(1) 公比為 $%s$，左端為 $%s$，右端為 $%s$。" % (_tex(r), _tex(ta[0]), _tex(ta[4])),
           "(2) 由相鄰項的比得公比 $%s\\sqrt{%d}$，左端為 $%s$，右端為 $%s$。"
           % ("-" if s < 0 else "", kk, _rad_tex(tb[0][0], kk, tb[0][1]), _rad_tex(tb[4][0], kk, tb[4][1])),
           "(3) 公比為 $%d$，左端為 $%s$，右端為 $%s$。" % (rc, _mono_tex(tc[0], var), _mono_tex(tc[4], var))]
    return {"stem": stem, "parts": parts, "solution": sol}


def _op6(rng, seed):
    r = rng.choice([2, 3, 4])
    n = rng.randint(4, 8 if r == 2 else 6)
    a = rng.choice(_nz(-5, 5))
    ans = a * r ** (n - 1)
    stem = "等比數列的首項為 $%d$，公比為 $%d$，求第 $%d$ 項。" % (a, r, n)
    return {"stem": stem, "parts": [_num("第 %d 項" % n, ans)],
            "solution": ["$a_{%d}=%d\\times %d^{%d}=%d$。" % (n, a, r, n - 1, ans)]}


def _op7(rng, seed):
    m = rng.choice([2, 4, 5, 8, 10])
    r = Fraction(1, m)
    a = rng.choice([-1, 1]) * rng.randint(2, 15)
    n = rng.randint(4, 6)
    ans = a * r ** (n - 1)
    stem = "等比數列的首項為 $%d$，公比為 $%s$，求第 $%d$ 項（可用分數或小數作答）。" % (a, _dec(r), n)
    return {"stem": stem, "parts": [_num("第 %d 項" % n, ans)],
            "solution": ["$a_{%d}=%d\\times(%s)^{%d}=%s$。" % (n, a, _dec(r), n - 1, _tex(ans))]}


def _op8(rng, seed):
    var = rng.choice(["r", "q", "t"])
    c = rng.choice(_nz(-4, 5))
    g = rng.choice([2, 2, 3])
    n = rng.randint(5, 7) if g == 2 else 7
    terms = [_cpow_tex(c, var, k) for k in range(n)]
    idx = list(range(1, n + 1, g))
    stem = ("已知 $%s\\ne0$，且數列 %s 的各項都不為 $0$，是公比為 $%s$ 的等比數列。\n"
            "(1) 把這個數列由最後一項到第一項倒過來排列，新數列是等比數列嗎？\n"
            "(2) 這個新數列的公比為何？（以 $%s$ 表示；次方用 ^，分數用 /）\n"
            "(3) 只取原數列的第 %s 項，依原來的順序排成新數列，它是等比數列嗎？\n"
            "(4) 這個新數列的公比為何？（以 $%s$ 表示）"
            % (var, _seq(terms + [r"\cdots"]), var, var, "、".join(str(i) for i in idx), var))
    parts = [_yn("(1) 倒過來排列", True), _expr("(2) 倒排後的公比", "1/%s" % var),
             _yn("(3) 取出的子數列", True), _expr("(4) 子數列的公比", "%s^%d" % (var, g))]
    sol = ["(1) 倒排後相鄰兩項的比都是 $\\frac{1}{%s}$，所以仍是等比數列。" % var,
           "(2) 公比為 $\\frac{1}{%s}$。" % var,
           "(3) 取出的相鄰兩項相隔 %d 個公比，比值都是 $%s^{%d}$，是等比數列。" % (g, var, g),
           "(4) 公比為 $%s^{%d}$。" % (var, g)]
    return {"stem": stem, "parts": parts, "solution": sol}


def _op9(rng, seed):
    if rng.random() < 0.4:
        p = rng.choice([0, 1, 2])
        q = rng.choice([1, 1, -1, 2])
        n = rng.randint(5, 6) if q == 2 else rng.randint(5, 7)
        first = Fraction(10) ** p
        r = Fraction(10) ** q
    else:
        u, v = rng.choice([(2, 1), (3, 1), (4, 1), (3, 2), (2, 3), (4, 3), (5, 2)])
        kk = rng.randint(1, 3)
        first = Fraction(kk * v * v)
        r = Fraction(u, v)
        n = rng.randint(5, 7)
    t = [first * r ** j for j in range(3)]
    ans = first * r ** (n - 1)
    shown = [_dec(x) for x in t]
    stem = "正的等比數列前三項依序為 %s，求公比與第 $%d$ 項。（可用分數或小數作答）" % (_seq(shown + [r"\cdots"]), n)
    parts = [_num("公比", r), _num("第 %d 項" % n, ans)]
    sol = ["公比 $=\\frac{%s}{%s}=%s$。" % (shown[1], shown[0], _tex(r)),
           "第 %d 項 $=%s\\times(%s)^{%d}=%s$。" % (n, shown[0], _tex(r), n - 1, _tex(ans))]
    return {"stem": stem, "parts": parts, "solution": sol}


def _op10(rng, seed):
    u, v = rng.choice([(2, 1), (3, 1), (1, 2), (2, 3), (3, 2)])
    r = -Fraction(u, v)
    first = Fraction(rng.choice([-1, 1]) * rng.randint(1, 3) * v * v)
    n = rng.randint(5, 7)
    t = [first * r ** j for j in range(3)]
    ans = first * r ** (n - 1)
    stem = "等比數列的前三項依序為 %s，求公比與第 $%d$ 項。（可用分數或小數作答）" % (
        _seq([_tex(x) for x in t] + [r"\cdots"]), n)
    parts = [_num("公比", r), _num("第 %d 項" % n, ans)]
    sol = ["公比 $=\\frac{%s}{%s}=%s$。" % (_tex(t[1]), _tex(t[0]), _tex(r)),
           "第 %d 項 $=%s\\times(%s)^{%d}=%s$。" % (n, _tex(first), _tex(r), n - 1, _tex(ans))]
    return {"stem": stem, "parts": parts, "solution": sol}


def _op11(rng, seed):
    b = rng.choice([2, 3])
    m = rng.randint(4, 7 if b == 2 else 5)
    cnt = b ** (m - 1)
    stem = ("下圖是一棵分枝樹：第 1 層只有 1 個節點，從第 1 層開始，每個節點都向下分出相同數目的新節點，"
            "圖中只畫出前三層。若某一層共有 $%d$ 個節點，則它是第幾層？" % cnt)
    sol = ["由圖可看出每個節點分出 $%d$ 個新節點，所以第 $n$ 層有 $%d^{n-1}$ 個節點。" % (b, b),
           "$%d^{n-1}=%d$，得 $n=%d$。" % (b, cnt, m)]
    return {"stem": stem, "parts": [_num("層數", m)], "solution": sol,
            "svg": _svg_tree(b), "meta": {"branching": b, "count": cnt}}


def _op12(rng, seed):
    t0 = rng.choice([Fraction(1, 10), Fraction(1, 5), Fraction(1, 20), Fraction(1, 25), Fraction(1, 4)])
    n = rng.randint(5, 10)
    target = t0 * 2 ** n
    stem = ("一張紙的厚度是 $%s$ 公釐（對折 0 次）。每對折一次，厚度就變成原來的 2 倍。"
            "要對折幾次，厚度才恰為 $%s$ 公釐？" % (_dec(t0), _dec(target)))
    sol = ["對折 $n$ 次後的厚度為 $%s\\times2^{n}$ 公釐。" % _dec(t0),
           "$%s\\times2^{n}=%s$，所以 $2^{n}=%s$，$n=%d$。" % (_dec(t0), _dec(target), _tex(target / t0), n)]
    return {"stem": stem, "parts": [_num("對折次數", n)], "solution": sol}


def _op13(rng, seed):
    while True:
        a, b = rng.randint(1, 12), rng.randint(1, 12)
        if math.isqrt(a * b) ** 2 != a * b:
            break
    q, p = _isqrt_split(a * b)
    stem = ("在 $-%d$ 與 $-%d$ 之間插入一個實數 $x$，使 $-%d,\\ x,\\ -%d$ 成等比數列。"
            "請分別求出 $x<0$ 與 $x>0$ 的兩個值。" % (a, b, a, b))
    parts = [_expr("x 為負數時的值（x<0）", _rad_expr(-q, p, 1)),
             _expr("x 為正數時的值（x>0）", _rad_expr(q, p, 1))]
    sol = ["等比中項滿足 $x^2=(-%d)(-%d)=%d$。" % (a, b, a * b),
           "所以 $x=\\pm%s$：負的是 $%s$，正的是 $%s$。"
           % (_rad_tex(q, p, 1), _rad_tex(-q, p, 1), _rad_tex(q, p, 1))]
    return {"stem": stem, "parts": parts, "solution": sol, "meta": {"N": a * b}}


def _op14(rng, seed):
    p = rng.choice([1, 2, 3, 5])
    t, u = rng.sample(range(1, 6), 2)
    a, b = p * t * t, p * u * u
    s = p * t * u
    stem = ("在 $%d$ 與 $%d$ 之間插入一個實數 $x$，使 $%d,\\ x,\\ %d$ 成等比數列。"
            "請分別求出 $x<0$ 與 $x>0$ 的兩個值。" % (a, b, a, b))
    parts = [_num("x 為負數時的值（x<0）", -s), _num("x 為正數時的值（x>0）", s)]
    sol = ["等比中項滿足 $x^2=%d\\times%d=%d$。" % (a, b, a * b),
           "所以 $x=\\pm%d$：負的是 $%d$，正的是 $%d$。" % (s, -s, s)]
    return {"stem": stem, "parts": parts, "solution": sol}


def _op15(rng, seed):
    pool = [Fraction(v) for v in _nz(-9, 9)] + [Fraction(1, 2), Fraction(-1, 2), Fraction(2, 3),
                                                Fraction(-2, 3), Fraction(3, 2), Fraction(-3, 2)]
    x = rng.choice(pool)
    stem = "三個非零實數 $a,\\ b,\\ c$ 依序成等比數列，且中間項 $b=%s$，求 $abc$ 的值。" % _tex(x)
    sol = ["等比數列滿足 $b^2=ac$，所以 $abc=b\\cdot b^2=b^3$。",
           "$abc=(%s)^3=%s$。" % (_tex(x), _tex(x ** 3))]
    return {"stem": stem, "parts": [_num("abc 的值", x ** 3)], "solution": sol}


def _op16(rng, seed):
    pool = [Fraction(v) for v in _nz(-9, 9)] + [Fraction(1, 2), Fraction(-1, 2), Fraction(2, 3),
                                                Fraction(-3, 2), Fraction(5, 2)]
    x = rng.choice(pool)
    stem = ("五個非零實數 $a_1,a_2,a_3,a_4,a_5$ 依序成等比數列，且中間項 $a_3=%s$，"
            "求 $a_1\\cdot a_5$ 的值。" % _tex(x))
    sol = ["$a_1,a_3,a_5$ 也成等比數列，所以 $a_3^2=a_1a_5$。",
           "$a_1a_5=(%s)^2=%s$。" % (_tex(x), _tex(x * x))]
    return {"stem": stem, "parts": [_num("a1·a5 的值", x * x)], "solution": sol}


def _op17(rng, seed):
    if rng.random() < 0.5:
        c = rng.choice(_nz(-9, 9))
        desc = "各項都等於 $%d$ 的常數數列 $%d,%d,%d,%d,\\cdots$" % (c, c, c, c, c)
    else:
        sym = rng.choice(["k", "c", "m"])
        desc = "各項都等於同一個非零常數 $%s$ 的數列 $%s,%s,%s,%s,\\cdots$" % ((sym,) * 5)
    stem = ("考慮%s。\n(1) 這個數列能同時是等差數列與等比數列嗎？\n"
            "(2) 把它當成等差數列時，公差 $d$ 是多少？\n"
            "(3) 把它當成等比數列時，公比 $r$ 是多少？" % desc)
    parts = [_yn("(1) 同時是等差與等比", True), _num("(2) 公差 d", 0), _num("(3) 公比 r", 1)]
    sol = ["(1) 相鄰兩項的差都是 $0$，相鄰兩項的比都是 $1$，所以兩者都是。",
           "(2) $d=0$。", "(3) $r=1$。"]
    return {"stem": stem, "parts": parts, "solution": sol}


def _op18(rng, seed):
    truth = (seed + 18) % 2 == 0
    a = rng.choice([Fraction(1, 5), Fraction(2, 5), Fraction(1, 2), Fraction(6, 5), Fraction(5, 2), Fraction(3)])
    r = rng.choice([Fraction(1, 10), Fraction(1, 5), Fraction(3, 10), Fraction(1, 2), Fraction(3, 5),
                    Fraction(3, 2), Fraction(5, 2), Fraction(-1, 2), Fraction(-3, 10)])
    terms = [a * r ** j for j in range(4)]
    if truth:
        claim = r
    else:
        claim = r + Fraction(1, 10)
        if claim == 0:
            claim = r - Fraction(1, 10)
    stem = "等比數列的前四項為 %s。小明說這個數列的公比是 $%s$，他的說法正確嗎？" % (
        _seq([_dec(t) for t in terms] + [r"\cdots"]), _dec(claim))
    sol = ["第 2 項 $\\div$ 第 1 項 $=%s\\div %s=%s$，所以公比是 $%s$。"
           % (_dec(terms[1]), _dec(terms[0]), _dec(r), _dec(r)),
           "小明的說法%s。" % ("正確" if truth else "不正確")]
    return {"stem": stem, "parts": [_yn("小明的說法", truth)], "solution": sol}


def _op19(rng, seed):
    truth = (seed + 19) % 2 == 0
    a = rng.choice(_nz(-6, 6))
    q = rng.choice([Fraction(2), Fraction(3), Fraction(4), Fraction(1, 2), Fraction(2, 3)])
    qb = _tex(q) if q.denominator == 1 else "\\left(" + _tex(q) + "\\right)"
    neg = "(-%s)" % _tex(q) if q.denominator == 1 else "\\left(-" + _tex(q) + "\\right)"
    ap = _paren(a)
    if truth:
        claim = (ap + "\\cdot" + neg + "^{n-1}") if rng.random() < 0.5 else \
            ("(-1)^{n-1}\\cdot" + ap + "\\cdot" + qb + "^{n-1}")
    else:
        claim = (ap + "\\cdot" + neg + "^{n}") if rng.random() < 0.6 else \
            ("(-1)^{n}\\cdot" + ap + "\\cdot" + qb + "^{n-1}")
    r = -q
    first_terms = [_tex(a * r ** j) for j in range(3)]
    stem = ("等比數列的首項 $a_1=%d$，公比 $r=%s$。小華寫出第 $n$ 項的公式為 $a_n=%s$，這個公式正確嗎？"
            % (a, _tex(r), claim))
    sol = ["正確的公式是 $a_n=%s\\cdot(%s)^{n-1}$，前三項為 $%s$。" % (_paren(a), _tex(r), ", ".join(first_terms)),
           "小華的公式%s。" % ("正確" if truth else "不正確（指數或符號有誤）")]
    return {"stem": stem, "parts": [_yn("小華的公式", truth)], "solution": sol}


def _op20(rng, seed):
    truth = (seed + 20) % 2 == 0
    a1 = rng.choice(_nz(-3, 3))
    r = rng.choice([2, 3, -2, -3])
    g = rng.choice([1, 2])
    p = rng.randint(g + 1, 6)
    h = g + 1
    an = lambda k: a1 * r ** (k - 1)
    if truth:
        claim = "$a_{%d}$ 是 $a_{%d}$ 與 $a_{%d}$ 的等比中項，即 $a_{%d}^2=a_{%d}\\cdot a_{%d}$" % (
            p, p - g, p + g, p, p - g, p + g)
        real = an(p) ** 2 == an(p - g) * an(p + g)
    elif rng.random() < 0.5:
        claim = "$a_{%d}$ 是 $a_{%d}$ 與 $a_{%d}$ 的中間項，即 $2a_{%d}=a_{%d}+a_{%d}$" % (
            p, p - g, p + g, p, p - g, p + g)
        real = 2 * an(p) == an(p - g) + an(p + g)
    else:
        claim = "$a_{%d}$ 是 $a_{%d}$ 與 $a_{%d}$ 的等比中項，即 $a_{%d}^2=a_{%d}\\cdot a_{%d}$" % (
            p, p - g, p + h, p, p - g, p + h)
        real = an(p) ** 2 == an(p - g) * an(p + h)
    if real != truth:
        raise AssertionError("claim truth mismatch")
    stem = "等比數列 $\\langle a_n\\rangle$ 的首項 $a_1=%d$，公比 $r=%d$。有人說：%s。這個說法正確嗎？" % (a1, r, claim)
    sol = ["由 $a_n=%d\\times(%d)^{n-1}$ 可算出相關各項的值。" % (a1, r),
           "等比中項的關係是中間項的平方等於前後兩項（與中間項距離相同）的乘積，而不是算術平均。",
           "這個說法%s。" % ("正確" if truth else "不正確")]
    return {"stem": stem, "parts": [_yn("這個說法", truth)], "solution": sol}


def _op21(rng, seed):
    s1 = rng.choice([1, -1])
    u1, v1 = rng.choice([(2, 1), (3, 1), (1, 2), (2, 3)])
    r1 = -Fraction(u1, v1)
    a1 = Fraction(s1 * rng.choice([1, 2]) * v1 ** 4)
    t1 = [a1 * r1 ** j for j in range(5)]
    u2, v2 = rng.choice([(2, 1), (3, 1), (1, 2), (2, 3), (3, 2)])
    r2 = Fraction(u2, v2)
    a2 = Fraction(rng.choice([1, 2]) * v2 ** 4)
    t2 = [a2 * r2 ** j for j in range(5)]
    s3 = rng.choice([1, -1])
    u3, v3 = rng.choice([(2, 1), (3, 1), (1, 2), (2, 3), (3, 2)])
    r3 = -Fraction(u3, v3)
    a3 = Fraction(s3 * rng.choice([1, 2]) * v3 ** 4)
    t3 = [a3 * r3 ** j for j in range(5)]
    stem = ("(1) 公比為負數的等比數列 %s，求後面兩項。\n"
            "(2) 公比為正數的等比數列 %s，求兩端的空格。\n"
            "(3) 公比為負數的等比數列 %s，求前面三項。"
            % (_seq([_tex(x) for x in t1[:3]] + [SQ, SQ]),
               _seq([SQ] + [_tex(x) for x in t2[1:4]] + [SQ]),
               _seq([SQ, SQ, SQ] + [_tex(x) for x in t3[3:]])))
    parts = [_num("(1) 第 4 項", t1[3]), _num("(1) 第 5 項", t1[4]),
             _num("(2) 左端空格", t2[0]), _num("(2) 右端空格", t2[4]),
             _num("(3) 第 1 項", t3[0]), _num("(3) 第 2 項", t3[1]), _num("(3) 第 3 項", t3[2])]
    sol = ["(1) 公比 $%s$，後兩項為 $%s,\\ %s$。" % (_tex(r1), _tex(t1[3]), _tex(t1[4])),
           "(2) 公比 $%s$，左端為 $%s$，右端為 $%s$。" % (_tex(r2), _tex(t2[0]), _tex(t2[4])),
           "(3) 由最後兩項得公比 $%s$，往前依序除以公比得 $%s,\\ %s,\\ %s$。"
           % (_tex(r3), _tex(t3[0]), _tex(t3[1]), _tex(t3[2]))]
    return {"stem": stem, "parts": parts, "solution": sol}


def _op22(rng, seed):
    u, v = rng.choice([(2, 1), (3, 1), (1, 2), (2, 3), (3, 2)])
    s = rng.choice([1, -1])
    r = Fraction(s * u, v)
    m = rng.randint(2, 4)
    k = rng.choice([1, 2, 3])
    a1 = Fraction(k * v ** m) * rng.choice([1, 1, -1])
    am, am1 = a1 * r ** (m - 1), a1 * r ** m
    gap = rng.choice([2, 3])
    p = rng.randint(1, m + 2)
    q = p + gap
    stem = ("等比數列 $\\langle a_n\\rangle$ 中，$a_{%d}=%s$，$a_{%d}=%s$。\n"
            "求：(1) 公比 $r$；(2) 首項 $a_1$；(3) $a_{%d}\\div a_{%d}$ 的值。"
            % (m, _tex(am), m + 1, _tex(am1), q, p))
    parts = [_num("(1) 公比 r", r), _num("(2) 首項 a1", a1), _num("(3) a%d ÷ a%d" % (q, p), r ** gap)]
    sol = ["(1) $r=\\frac{a_{%d}}{a_{%d}}=%s$。" % (m + 1, m, _tex(r)),
           "(2) $a_1=a_{%d}\\div r^{%d}=%s$。" % (m, m - 1, _tex(a1)),
           "(3) $a_{%d}\\div a_{%d}=r^{%d}=%s$。" % (q, p, gap, _tex(r ** gap))]
    return {"stem": stem, "parts": parts, "solution": sol}


def _op23(rng, seed):
    f, H, nmax = rng.choice([
        (Fraction(1, 2), None, 5), (Fraction(2, 3), None, 5), (Fraction(3, 4), None, 5)])
    if f == Fraction(1, 2):
        H = Fraction(32 * rng.randint(1, 8))
    elif f == Fraction(2, 3):
        H = Fraction(243 * rng.randint(1, 2))
    else:
        H = Fraction(1024)
    n = rng.choice([4, 5])
    hs = [H * f ** j for j in range(1, 4)]
    target = H * f ** n
    stem = ("一顆球從 $%s$ 公分的高度被釋放（釋放不算反彈），落地後第 1 次反彈會升到某個高度，"
            "之後每一次反彈的高度都是前一次高度的相同倍數。圖中標出釋放高度與前三次反彈的高度。"
            "第幾次反彈的高度恰為 $%s$ 公分？" % (_fs(H), _fs(target)))
    sol = ["由圖知第 1 次反彈高度是釋放高度的 $%s$ 倍，且每次都乘以相同倍數 $%s$。" % (_tex(f), _tex(f)),
           "第 $n$ 次反彈的高度為 $%s\\times(%s)^{n}$ 公分，令它等於 $%s$，得 $n=%d$。"
           % (_fs(H), _tex(f), _fs(target), n)]
    return {"stem": stem, "parts": [_num("反彈次數", n)], "solution": sol,
            "svg": _svg_bounce(H, hs),
            "meta": {"H": H, "heights": hs, "scale": Fraction(140) / H, "ground": 205}}


def _op24(rng, seed):
    while True:
        a, b, c = rng.sample(range(-9, 10), 3)
        d = 2 * b - a - c
        if d == 0:
            continue
        x = Fraction(a * c - b * b, d)
        if x.denominator <= 6:
            break
    stem = ("實數 $x$ 使 $%s,\\ %s,\\ %s$ 依序成等比數列，且三項都不為 $0$，求 $x$ 的值。"
            % (_lin_x(a), _lin_x(b), _lin_x(c)))
    sol = ["等比中項：$(%s)^2=(%s)(%s)$。" % (_lin_x(b), _lin_x(a), _lin_x(c)),
           "展開後 $x^2$ 項消去，得 $%d\\,x=%d$，所以 $x=%s$。" % (d, a * c - b * b, _tex(x))]
    return {"stem": stem, "parts": [_num("x 的值", x)], "solution": sol}


def _op25(rng, seed):
    mm = rng.choice([1, 2])
    t, u = rng.sample(range(1, 5), 2)
    p, q, s = mm * t * t, mm * u * u, mm * t * u
    stem = ("五個實數 $a_1,a_2,a_3,a_4,a_5$ 依序成等比數列，其中 $a_2=%d>0$，$a_4=%d>0$，"
            "但中間項 $a_3$ 的正負未知。求 $a_1a_3a_5$ 可能的兩個值，並分別填入負值與正值。" % (p, q))
    parts = [_num("乘積為負數的值", -s ** 3), _num("乘積為正數的值", s ** 3)]
    sol = ["$a_3^2=a_2a_4=%d$，所以 $a_3=\\pm%d$。" % (p * q, s),
           "又 $a_1a_5=a_3^2$，所以 $a_1a_3a_5=a_3^3$。",
           "$a_3=-%d$ 時乘積為 $%d$；$a_3=%d$ 時乘積為 $%d$。" % (s, -s ** 3, s, s ** 3)]
    return {"stem": stem, "parts": parts, "solution": sol}


def _op26(rng, seed):
    v1 = (seed % 2) == 0
    v2 = ((seed // 2) % 2) == 0
    a = rng.randint(1, 9)
    c1 = ("當公比 $r>0$ 時，第三項不一定比第一項大。" if v1 else "當公比 $r>0$ 時，第三項一定比第一項大。")
    c2 = ("當公比 $r<0$ 時，第二項為負數且第三項為正數。" if v2 else "當公比 $r<0$ 時，第二項與第三項都是負數。")
    o1, l1 = _abc_options(
        rng,
        "第三項 $=a_1r^2$；當 $0<r<1$ 時 $r^2<1$，第三項比第一項小，所以 $r>0$ 不能保證第三項較大",
        ["公比為正數時，數列每一項都比前一項大，所以第三項一定最大",
         "第三項 $=a_1r^2$ 而 $r^2>0$，所以第三項一定比第一項大"])
    o2, l2 = _abc_options(
        rng,
        "第二項 $=a_1r$ 是正數乘負數，為負；第三項 $=a_1r^2$，而 $r^2>0$，所以為正",
        ["公比 $r$ 為負，所以第二項與第三項都含有負號，兩項都是負數",
         "公比為負時，第一項以後的每一項都與第一項異號，所以第二項與第三項都是負數"])
    stem = ("等比數列的前三項為 $a_1,\\ a_1r,\\ a_1r^2$，其中首項 $a_1=%d>0$。\n"
            "說法一：%s\n說法一的判斷與理由選項：\n%s\n"
            "說法二：%s\n說法二的判斷與理由選項：\n%s"
            % (a, c1, "\n".join(o1), c2, "\n".join(o2)))
    parts = [_yn("說法一是否正確", v1), _abc("說法一的理由", l1),
             _yn("說法二是否正確", v2), _abc("說法二的理由", l2)]
    sol = ["說法一：第三項 $=a_1r^2$，只有 $r>1$ 時才一定比第一項大；$0<r<1$ 時反而較小。",
           "說法二：$r<0$ 時第二項 $a_1r<0$，第三項 $a_1r^2>0$。"]
    return {"stem": stem, "parts": parts, "solution": sol}


_BUILDERS = {i: globals()["_op%d" % i] for i in range(1, 27)}


# ---------------------------------------------------------------- public API
def _spec_for_order(order):
    if isinstance(order, bool) or order not in SPECS:
        raise ValueError("unknown order: %r" % (order,))
    return SPECS[order]


def _construct(order, seed):
    """Internal: raw builder output incl. optional meta (never sent to students)."""
    spec = _spec_for_order(order)
    seed = _norm_seed(seed)
    return _BUILDERS[spec["order"]](_rng(spec["order"], seed), seed)


def generate(order, seed):
    spec = _spec_for_order(order)
    seed = _norm_seed(seed)
    d = _construct(order, seed)
    answer, contract_parts = {}, []
    for i, p in enumerate(d["parts"], 1):
        key = "part_%d" % i
        checker, equiv, input_type = _MODE_INFO[p["mode"]]
        label = p["label"] + _SELECT_HINT.get(p["mode"], "")
        item = {"key": key, "label": label, "mode": p["mode"], "checker": checker,
                "checker_key": checker, "equivalence_type": equiv, "input_type": input_type}
        if p["mode"] in _CHOICES:
            item["choices"] = list(_CHOICES[p["mode"]])
        if p["mode"] == "expression":
            item["input_format"] = "sqrt(n) for roots, ^ for powers, / for fractions"
        contract_parts.append(item)
        answer[key] = p["answer"]
    payload = {
        "question_text": d["stem"],
        "question": d["stem"],
        "correct_answer": "; ".join("%s=%s" % (k, v) for k, v in answer.items()),
        "answer": answer,
        "answer_type": "multi_part",
        "presentation_mode": "multiple_inputs",
        "component_id": spec["anchor"],
        "problem_type_id": spec["operation"],
        "source_kind": spec["stage"],
        "origin_kind": spec["origin_kind"],
        "stage": spec["stage"],
        "skill_id": spec["skill_id"],
        "assessment_position": spec["assessment_position"],
        "variation_available": True,
        "handwriting_allowed": True,
        "answer_contract": {"answer_type": "multi_part", "checker": "multi_part_answer_checker",
                            "parts": contract_parts},
        "reference_solution": list(d["solution"]),
    }
    if "svg" in d:
        payload["svg"] = d["svg"]
        payload["visual"] = {"type": "svg", "svg": d["svg"]}
    return payload


def build(*, seed, domain_operation, constraints=None):
    if domain_operation not in BY_OPERATION:
        raise ValueError("unknown domain_operation: %r" % (domain_operation,))
    if constraints is not None and not isinstance(constraints, dict):
        raise TypeError("constraints must be a dict or None")
    spec = BY_OPERATION[domain_operation]
    seed = _norm_seed(seed)
    payload = generate(spec["order"], seed)
    return {"domain_operation": domain_operation,
            "answer": dict(payload["answer"]),
            "givens": {"seed": seed, "source_anchor_id": spec["anchor"]}}


def validate(envelope):
    try:
        op = envelope["domain_operation"]
        givens = envelope["givens"]
        spec = BY_OPERATION[op]
        if givens.get("source_anchor_id") != spec["anchor"]:
            return False
        if set(givens) != {"seed", "source_anchor_id"}:
            return False
        return build(seed=givens["seed"], domain_operation=op) == envelope
    except Exception:
        return False


def _seed_from_matrix(matrix):
    if isinstance(matrix, bool):
        return 0
    if isinstance(matrix, int):
        return matrix
    if isinstance(matrix, dict):
        if "seed" in matrix:
            return _norm_seed(matrix["seed"])
        g = matrix.get("givens")
        if isinstance(g, dict) and "seed" in g:
            return _norm_seed(g["seed"])
        return 0
    if isinstance(matrix, str):
        digest = hashlib.sha256(matrix.encode("utf-8")).hexdigest()
        return int(digest[:8], 16)
    return 0


def adapt(matrix, *, domain_operation, **_):
    if domain_operation not in BY_OPERATION:
        raise ValueError("unknown domain_operation: %r" % (domain_operation,))
    return generate(BY_OPERATION[domain_operation]["order"], _seed_from_matrix(matrix))


# ------------------------------------------------------------ local grader
def _ev(node, env):
    if isinstance(node, ast.Expression):
        return _ev(node.body, env)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) \
            and not isinstance(node.value, bool):
        return float(node.value)
    if isinstance(node, ast.Name):
        return env[node.id]
    if isinstance(node, ast.UnaryOp):
        v = _ev(node.operand, env)
        if isinstance(node.op, ast.USub):
            return -v
        if isinstance(node.op, ast.UAdd):
            return v
    if isinstance(node, ast.BinOp):
        l, r = _ev(node.left, env), _ev(node.right, env)
        if isinstance(node.op, ast.Add):
            return l + r
        if isinstance(node.op, ast.Sub):
            return l - r
        if isinstance(node.op, ast.Mult):
            return l * r
        if isinstance(node.op, ast.Div):
            return l / r
        if isinstance(node.op, ast.Pow):
            if abs(r) > 50:
                raise ValueError("exponent too large")
            out = l ** r
            if isinstance(out, complex):
                raise ValueError("complex")
            return out
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "sqrt" \
            and len(node.args) == 1 and not node.keywords:
        v = _ev(node.args[0], env)
        if v < 0:
            raise ValueError("negative root")
        return math.sqrt(v)
    raise ValueError("unsupported syntax")


def _parse_expr(s):
    return ast.parse(str(s).strip().replace("^", "**").replace("−", "-"), mode="eval")


def _expr_equal(given, expected):
    try:
        tg, te = _parse_expr(given), _parse_expr(expected)
        names = {n.id for t in (tg, te) for n in ast.walk(t) if isinstance(n, ast.Name)} - {"sqrt"}
        for sample in range(3):
            env = {nm: 1.7 + 1.3 * sample + 0.37 * i for i, nm in enumerate(sorted(names))}
            if sample == 1:
                env = {nm: -2.3 + 0.61 * i for i, nm in enumerate(sorted(names))}
            x, y = _ev(tg, env), _ev(te, env)
            if abs(x - y) > 1e-9 * max(1.0, abs(x), abs(y)):
                return False
        return True
    except Exception:
        return False


def _number_equal(given, expected):
    try:
        g = Fraction(str(given).strip().replace(" ", "").replace("−", "-"))
        return g == Fraction(expected)
    except (ValueError, ZeroDivisionError):
        return False


def check_answers(payload, responses):
    result = {}
    for part in payload["answer_contract"]["parts"]:
        key = part["key"]
        expected = payload["answer"][key]
        given = responses.get(key)
        if given is None:
            result[key] = False
        elif part["mode"] == "number":
            result[key] = _number_equal(given, expected)
        elif part["mode"] == "expression":
            result[key] = _expr_equal(given, expected)
        else:
            result[key] = str(given).strip().upper() == str(expected).strip().upper()
    return result


# MathB host binding: preserve audited source identity and three-tier contracts.
import json as _host_json
import base64
import random
import re as _host_re
_raw_generate=generate
SCOPE=('junior_high', '數學2下', '1 數列與級數', '1-3 等比數列')
DOMAIN_KEY="junior_high.kangxuan_2down_13_geometric_sequences"
FORMAL={r["operation"]:r for r in ({'order': 1, 'operation': 'junior_kx_2down_13_src01', 'skill_id': 'jh_數學2下_GeometricSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-3_in_class_practice_001_001', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C', 'A_B_C', 'A_B_C')}, {'order': 2, 'operation': 'junior_kx_2down_13_src02', 'skill_id': 'jh_數學2下_GeometricSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-3_example_001_002', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'number', 'number')}, {'order': 3, 'operation': 'junior_kx_2down_13_src03', 'skill_id': 'jh_數學2下_GeometricSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-3_in_class_practice_002_003', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'number', 'number', 'number')}, {'order': 4, 'operation': 'junior_kx_2down_13_src04', 'skill_id': 'jh_數學2下_GeometricSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-3_example_002_004', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'expression', 'expression', 'expression')}, {'order': 5, 'operation': 'junior_kx_2down_13_src05', 'skill_id': 'jh_數學2下_GeometricSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-3_in_class_practice_003_005', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'expression', 'expression', 'expression', 'expression')}, {'order': 6, 'operation': 'junior_kx_2down_13_src06', 'skill_id': 'jh_數學2下_NthTermOfGeometricSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-3_example_003_006', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 7, 'operation': 'junior_kx_2down_13_src07', 'skill_id': 'jh_數學2下_NthTermOfGeometricSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-3_in_class_practice_004_007', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 8, 'operation': 'junior_kx_2down_13_src08', 'skill_id': 'jh_數學2下_NthTermOfGeometricSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-3_in_class_practice_005_008', 'source_kind': 'thinking', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'expression', 'yes_no', 'expression')}, {'order': 9, 'operation': 'junior_kx_2down_13_src09', 'skill_id': 'jh_數學2下_NthTermOfGeometricSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-3_example_004_009', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 10, 'operation': 'junior_kx_2down_13_src10', 'skill_id': 'jh_數學2下_NthTermOfGeometricSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-3_in_class_practice_006_010', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 11, 'operation': 'junior_kx_2down_13_src11', 'skill_id': 'jh_數學2下_NthTermOfGeometricSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-3_example_005_011', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 12, 'operation': 'junior_kx_2down_13_src12', 'skill_id': 'jh_數學2下_NthTermOfGeometricSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-3_in_class_practice_007_012', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 13, 'operation': 'junior_kx_2down_13_src13', 'skill_id': 'jh_數學2下_GeometricMean', 'source_anchor_id': 'junior_high_math_jh_2_down_1-3_example_006_013', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('expression', 'expression')}, {'order': 14, 'operation': 'junior_kx_2down_13_src14', 'skill_id': 'jh_數學2下_GeometricMean', 'source_anchor_id': 'junior_high_math_jh_2_down_1-3_in_class_practice_008_014', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 15, 'operation': 'junior_kx_2down_13_src15', 'skill_id': 'jh_數學2下_GeometricMean', 'source_anchor_id': 'junior_high_math_jh_2_down_1-3_example_007_015', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 16, 'operation': 'junior_kx_2down_13_src16', 'skill_id': 'jh_數學2下_GeometricMean', 'source_anchor_id': 'junior_high_math_jh_2_down_1-3_in_class_practice_009_016', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 17, 'operation': 'junior_kx_2down_13_src17', 'skill_id': 'jh_數學2下_GeometricSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-3_in_class_practice_010_017', 'source_kind': 'thinking', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'number', 'number')}, {'order': 18, 'operation': 'junior_kx_2down_13_src18', 'skill_id': 'jh_數學2下_GeometricSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-3_in_class_practice_011_018', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 19, 'operation': 'junior_kx_2down_13_src19', 'skill_id': 'jh_數學2下_NthTermOfGeometricSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-3_in_class_practice_012_019', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 20, 'operation': 'junior_kx_2down_13_src20', 'skill_id': 'jh_數學2下_GeometricMean', 'source_anchor_id': 'junior_high_math_jh_2_down_1-3_in_class_practice_013_020', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 21, 'operation': 'junior_kx_2down_13_src21', 'skill_id': 'jh_數學2下_GeometricSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-3_exercise_001_021', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 1, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'number', 'number', 'number', 'number')}, {'order': 22, 'operation': 'junior_kx_2down_13_src22', 'skill_id': 'jh_數學2下_NthTermOfGeometricSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-3_exercise_002_022', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 2, 'grading': 'objective', 'modes': ('number', 'number', 'number')}, {'order': 23, 'operation': 'junior_kx_2down_13_src23', 'skill_id': 'jh_數學2下_NthTermOfGeometricSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-3_exercise_003_023', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 3, 'grading': 'objective', 'modes': ('number',)}, {'order': 24, 'operation': 'junior_kx_2down_13_src24', 'skill_id': 'jh_數學2下_GeometricMean', 'source_anchor_id': 'junior_high_math_jh_2_down_1-3_exercise_004_024', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 4, 'grading': 'objective', 'modes': ('number',)}, {'order': 25, 'operation': 'junior_kx_2down_13_src25', 'skill_id': 'jh_數學2下_GeometricMean', 'source_anchor_id': 'junior_high_math_jh_2_down_1-3_exercise_005_025', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 5, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 26, 'operation': 'junior_kx_2down_13_src26', 'skill_id': 'jh_數學2下_GeometricSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-3_exercise_006_026', 'source_kind': 'challenge', 'stage': 'assessment', 'assessment_position': 6, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'yes_no', 'A_B_C')})}
OPERATIONS={k:v["order"] for k,v in FORMAL.items()}
_HOST_BY_ORDER={v["order"]:v for v in FORMAL.values()}
SKILLS=tuple(dict.fromkeys(v["skill_id"] for v in FORMAL.values()))
def anchor(order):return _HOST_BY_ORDER[order]["source_anchor_id"]
def skill_for(order):return _HOST_BY_ORDER[order]["skill_id"]
def stage(order):return _HOST_BY_ORDER[order]["stage"]
def mastery_for(order):return _HOST_BY_ORDER[order]["operation"]

def _host_tex(s):
    return _host_re.sub(r"\$([^$]+)\$", lambda m:r"\("+m.group(1)+r"\)", s)

def generate(order,seed):
    row=_HOST_BY_ORDER[order]; payload=_raw_generate(order,seed)
    if payload["component_id"]!=anchor(order) or (payload.get("skill_id") and payload["skill_id"]!=skill_for(order)):raise ValueError("source_binding_mismatch")
    parts=payload["answer_contract"]["parts"]
    if len(parts)!=len(row["modes"]):raise ValueError("part_count_mismatch")
    for part,mode in zip(parts,row["modes"]):
        part["mode"]=mode;part["label"]=_host_tex(part["label"])
        if "choices" not in part:part["input_type"]="number" if mode=="number" else "text"
    stem=_host_tex(payload["question_text"]); payload.update(correct_answer=dict(payload["answer"]),skill_id=skill_for(order),question=stem,question_text=stem,domain_key=DOMAIN_KEY,source_kind=row["stage"],stage=row["stage"],assessment_position=row["assessment_position"],source_order=order,grading=row["grading"],reference_visibility="after_grade",input_mapping={p["key"]:p["label"] for p in parts},visual_spec=None)
    payload["reference_solution"]=[_host_tex(t) if isinstance(t,str) else t for t in payload["reference_solution"]]
    payload["answer_contract"].update(grading=row["grading"],presentation_mode="multiple_inputs")
    visual=payload.pop("visual",None);payload.pop("image",None);payload.pop("svg",None);payload.pop("givens",None)
    if visual:
        from core.junior_generated_visual import data_url
        svg=visual.get("svg")
        if not svg:
            uri=visual.get("data_url",visual.get("image_url",""))
            if not uri.startswith("data:image/svg+xml;base64,"):raise ValueError("unexpected_generated_visual")
            svg=base64.b64decode(uri.split(",",1)[1],validate=True).decode("utf8")
        payload["image_base64"]=data_url([{"svg":svg}]);payload["visual_spec"]={"kind":"image","placement":"stem","handwriting_allowed":True,"alt":visual.get("alt","")}
    return payload

def build(*,seed,domain_operation,constraints=None):
    if domain_operation not in OPERATIONS:raise ValueError("unknown operation")
    if seed is None:seed=random.SystemRandom().getrandbits(32)
    payload=generate(OPERATIONS[domain_operation],seed)
    return {"domain_operation":domain_operation,"answer":payload["answer"],"givens":{"seed":seed,"source_anchor_id":payload["component_id"]}}

def validate(envelope):
    try:return build(seed=envelope["givens"]["seed"],domain_operation=envelope["domain_operation"])==envelope
    except (KeyError,TypeError,ValueError,AttributeError):return False

def adapt(matrix,*,domain_operation,**_):
    if not isinstance(matrix,dict) or matrix.get("domain_operation")!=domain_operation or not validate(matrix):raise ValueError("wrong_operation_or_candidate_envelope")
    return generate(OPERATIONS[domain_operation],matrix["givens"]["seed"])

def reviewed_order(row):
    from core.junior_kangxuan_originals import entry_for_junior_reviewed_row
    if (row.source_curriculum,row.source_volume,row.source_chapter,row.source_section)!=SCOPE:return None
    try:
        src=_host_json.loads(row.notes or "{}")["question_anchor"];n=src["source_order"]
        if src["publisher"]=="kangxuan" and src["anchor_id"]==anchor(n) and row.skill_id==skill_for(n) and entry_for_junior_reviewed_row(row):return n
    except (KeyError,ValueError,TypeError):return None
    return None

def resolve_catalog(rows):
    mapped={}
    for row in rows:
        n=reviewed_order(row)
        if n is None or n in mapped:return {}
        mapped[n]=row.id
    if set(mapped)!=set(OPERATIONS.values()):return {}
    return {anchor(n):dict(textbook_example_id=mapped[n],source_anchor_id=anchor(n),skill_id=skill_for(n),operation=mastery_for(n),mastery_type=mastery_for(n),stage=stage(n),worksheet_order=_HOST_BY_ORDER[n]["assessment_position"],graded=True) for n in sorted(mapped)}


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
