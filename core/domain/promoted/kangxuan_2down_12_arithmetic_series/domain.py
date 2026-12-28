# -*- coding: utf-8 -*-
"""Deterministic generator for 1-2 等差級數 (junior high, 數學2下, chapter 1 section 2).

Standalone (standard library only).  Public API:

    build(*, seed, domain_operation, constraints=None) -> envelope dict
    validate(envelope) -> bool            (rebuilds the envelope exactly)
    adapt(matrix, *, domain_operation, **_) -> generate(order, seed) payload
    generate(order, seed) -> payload dict

All arithmetic is exact (int / fractions.Fraction); floats are only used for
SVG pixel coordinates.  Every problem is original and built from random
parameters derived from (operation, seed).
"""
import math
import random
import re
from fractions import Fraction

CD = r"\cdots"

_PREFIX = "junior_high_math_jh_2_down_1-2_"
_SKILL_S = "jh_數學2下_SumOfArithmeticSeries"
_SKILL_W = "jh_數學2下_WordProblemsOfArithmeticSeries"


# ----------------------------------------------------------------------------
# small helpers
# ----------------------------------------------------------------------------
def _M(s):
    return "$" + s + "$"


def _fs(x):
    x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    return "%d/%d" % (x.numerator, x.denominator)


def _ltx(x):
    x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    sign = "-" if x < 0 else ""
    return "%s\\frac{%d}{%d}" % (sign, abs(x.numerator), x.denominator)


def _p(v):
    """Integer text, negative numbers wrapped in parentheses."""
    return "(%d)" % v if v < 0 else str(v)


def _join(vals):
    """a+b+(-c)+... ; first term is not parenthesised."""
    return "+".join(str(v) if i == 0 else _p(v) for i, v in enumerate(vals))


def _head(a, d, last):
    return _join([a, a + d, a + 2 * d]) + "+" + CD + "+" + _p(last)


def _sn(a, d, n):
    return Fraction(n) * (2 * Fraction(a) + (n - 1) * Fraction(d)) / 2


def _ans(*vals):
    return dict(("part_%d" % (i + 1), _fs(v)) for i, v in enumerate(vals))


def _sol_count(a, d, last, n):
    return [
        r"公差 $d=%s-%s=%s$。" % (_p(a + d), _p(a), _p(d)),
        r"由 $a_n=a_1+(n-1)d$ 得 $%d=%d+(n-1)\times%s$，所以 $n=%d$。" % (last, a, _p(d), n),
    ]


def _sol_sum(a, last, n, s):
    return [r"總和 $=\frac{n(a_1+a_n)}{2}=\frac{%d\times(%d+%s)}{2}=%s$。" % (n, a, _p(last), _ltx(s))]


def _wrap_svg(w, h, body, label):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" '
            'role="img" aria-label="%s">%s</svg>' % (w, h, w, h, label, "".join(body)))


# ----------------------------------------------------------------------------
# generators: each returns dict(text, answers, solution, params[, svg, alt])
# ----------------------------------------------------------------------------
def _g01(rng, seed):
    n = rng.randint(20, 150)
    s = n * (n + 1) // 2
    text = "求 " + _M("1+2+3+" + CD + "+%d" % n) + " 的和。"
    sol = [r"首項 $a_1=1$，末項 $a_n=%d$，項數 $n=%d$。" % (n, n)] + _sol_sum(1, n, n, s)
    return dict(text=text, answers=_ans(s), solution=sol, params=dict(n=n))


def _g02(rng, seed):
    a = rng.randint(1, 15)
    d = rng.randint(1, 9)
    terms = [a + i * d for i in range(6)]
    s = 3 * (2 * a + 5 * d)
    text = "求 " + _M("+".join(str(t) for t in terms)) + " 的和。"
    sol = [r"共 6 項，首項 $a_1=%d$，末項 $a_6=%d$。" % (terms[0], terms[-1])] + _sol_sum(terms[0], terms[-1], 6, s)
    return dict(text=text, answers=_ans(s), solution=sol, params=dict(terms=terms))


def _g03(rng, seed):
    d = rng.randint(1, 8)
    e = rng.randint(1, 9)
    terms = [-e - (4 - i) * d for i in range(5)]
    s = _sn(terms[0], d, 5)
    text = "求 " + _M(_join(terms)) + " 的和。"
    sol = [r"共 5 項，首項 $a_1=%d$，末項 $a_5=%d$。" % (terms[0], terms[-1])] + _sol_sum(terms[0], terms[-1], 5, s)
    return dict(text=text, answers=_ans(s), solution=sol, params=dict(terms=terms))


def _g04(rng, seed):
    a = rng.randint(1, 20)
    d = rng.randint(2, 9)
    n = rng.randint(8, 30)
    last = a + (n - 1) * d
    s = _sn(a, d, n)
    text = "有一等差級數 " + _M(_head(a, d, last)) + "，求此級數的項數與總和。"
    sol = _sol_count(a, d, last, n) + _sol_sum(a, last, n, s)
    return dict(text=text, answers=_ans(n, s), solution=sol, params=dict(a=a, d=d, n=n, last=last))


def _g05(rng, seed):
    k = rng.randint(2, 8)
    n = rng.randint(10, 25)
    r = rng.randint(1, 12)
    last = -r
    a = (n - 1) * k - r
    d = -k
    s = _sn(a, d, n)
    text = "已知等差級數 " + _M(_head(a, d, last)) + "，求此級數的項數與總和。"
    sol = _sol_count(a, d, last, n) + _sol_sum(a, last, n, s)
    return dict(text=text, answers=_ans(n, s), solution=sol, params=dict(a=a, d=d, n=n, last=last))


def _g06(rng, seed):
    a = -rng.randint(2, 30)
    d = rng.randint(2, 7)
    n = rng.randint(10, 30)
    s = _sn(a, d, n)
    text = ("已知等差級數 " + _M(_join([a, a + d, a + 2 * d]) + "+" + CD)
            + "，求此級數前 %d 項的和。" % n)
    sol = [r"首項 $a_1=%d$，公差 $d=%d$，項數 $n=%d$。" % (a, d, n),
           r"總和 $=\frac{n[2a_1+(n-1)d]}{2}=\frac{%d\times[2\times%s+%d\times%d]}{2}=%s$。"
           % (n, _p(a), n - 1, d, _ltx(s))]
    return dict(text=text, answers=_ans(s), solution=sol, params=dict(a=a, d=d, n=n))


def _g07(rng, seed):
    a = rng.randint(5, 40)
    k = rng.randint(2, 7)
    d = -k
    n = rng.randint(8, 25)
    s = _sn(a, d, n)
    text = ("已知等差級數 " + _M(_join([a, a + d, a + 2 * d]) + "+" + CD)
            + "，求此級數前 %d 項的和。" % n)
    sol = [r"首項 $a_1=%d$，公差 $d=%d$，項數 $n=%d$。" % (a, d, n),
           r"總和 $=\frac{n[2a_1+(n-1)d]}{2}=\frac{%d\times[2\times%d+%d\times%s]}{2}=%s$。"
           % (n, a, n - 1, _p(d), _ltx(s))]
    return dict(text=text, answers=_ans(s), solution=sol, params=dict(a=a, d=d, n=n))


def _g08(rng, seed):
    a = rng.randint(1, 20)
    d = rng.randint(1, 8)
    n = rng.randint(5, 20)
    s = int(_sn(a, d, n))
    text = "有一等差級數，首項為 %d，共 %d 項，總和為 %d，求此級數的公差。" % (a, n, s)
    dd = (Fraction(2 * s, n) - 2 * a) / (n - 1)
    assert dd == d
    sol = [r"由 $S_n=\frac{n[2a_1+(n-1)d]}{2}$ 得 $%d=\frac{%d\times[2\times%d+%d\times d]}{2}$。" % (s, n, a, n - 1),
           r"解得 $d=%d$。" % d]
    return dict(text=text, answers=_ans(d), solution=sol, params=dict(a=a, d=d, n=n, S=s))


def _g09(rng, seed):
    a = rng.randint(-20, 30)
    d = rng.choice([x for x in range(-7, 8) if x != 0])
    n = rng.randint(5, 16)
    s = int(_sn(a, d, n))
    text = "已知等差級數的首項為 $a_1=%d$，共有 %d 項，且前 %d 項的和 $S_{%d}=%d$，求公差 $d$。" % (a, n, n, n, s)
    dd = (Fraction(2 * s, n) - 2 * a) / (n - 1)
    assert dd == d
    sol = [r"由 $S_{%d}=\frac{%d[2\times%s+%d\times d]}{2}=%d$，" % (n, n, _p(a), n - 1, s),
           r"得 $d=%d$。" % d]
    return dict(text=text, answers=_ans(d), solution=sol, params=dict(a=a, d=d, n=n, S=s))


def _g10(rng, seed):
    m = rng.randint(6, 12)
    total = m * (m + 1) // 2
    text = ("用積木堆成一面三角形的牆：最上面一層有 1 塊，往下每一層都比上一層多 1 塊，最下面一層有 %d 塊。"
            "圖為牆的示意圖，共需要多少塊積木？" % m)
    bw, bh, pad = 24, 14, 10
    w = m * bw + 2 * pad
    h = m * bh + 2 * pad
    body = []
    for i in range(1, m + 1):
        y = pad + (i - 1) * bh
        x0 = (w - i * bw) // 2
        fill = "#8ecae6" if i % 2 else "#ffd166"
        for j in range(i):
            body.append('<rect x="%d" y="%d" width="%d" height="%d" fill="%s" stroke="#34495e" stroke-width="1"/>'
                        % (x0 + j * bw, y, bw, bh, fill))
    svg = _wrap_svg(w, h, body, "三角形積木牆示意圖")
    sol = [r"各層積木數為 $1,2,3,\cdots,%d$，是首項 1、公差 1 的等差級數。" % m,
           r"總數 $=\frac{%d\times(1+%d)}{2}=%d$。" % (m, m, total)]
    return dict(text=text, answers=_ans(total), solution=sol, params=dict(m=m), svg=svg, alt="三角形積木牆示意圖")


def _g11(rng, seed):
    days = rng.randint(8, 20)
    k = rng.randint(2, 6)
    last = rng.randint(5, 20)
    first = last + (days - 1) * k
    total = days * (first + last) // 2
    text = ("某工廠的產量逐日減少，每天的產量都比前一天少相同的數量。第 1 天生產 %d 個，第 %d 天生產 %d 個，"
            "這 %d 天共生產多少個？" % (first, days, last, days))
    sol = [r"每天產量成等差，首項 $%d$，末項 $%d$，共 $%d$ 項。" % (first, last, days),
           r"總產量 $=\frac{%d\times(%d+%d)}{2}=%d$。" % (days, first, last, total)]
    return dict(text=text, answers=_ans(total), solution=sol, params=dict(f=first, l=last, days=days, k=k))


def _g12(rng, seed):
    a = rng.randint(10, 30)
    d = rng.randint(2, 4)
    n = rng.randint(8, 20)
    s = int(_sn(a, d, n))
    text = ("某禮堂共有 %d 排座位，除了第一排以外，每一排都比前一排多 %d 個座位，全部共有 %d 個座位。"
            "第一排有幾個座位？" % (n, d, s))
    sol = [r"設第一排有 $a_1$ 個座位，則 $\frac{%d[2a_1+%d\times%d]}{2}=%d$。" % (n, n - 1, d, s),
           r"解得 $a_1=%d$。" % a]
    return dict(text=text, answers=_ans(a), solution=sol, params=dict(a=a, d=d, n=n, S=s))


def _g13(rng, seed):
    a = rng.randint(3, 20)
    d = rng.randint(1, 5)
    n = rng.randint(6, 15)
    s = int(_sn(a, d, n))
    last = a + (n - 1) * d
    text = ("共有 %d 人參加活動，排成 %d 列，從第二列起每一列都比前一列多 %d 人。最後一列有幾人？" % (s, n, d))
    sol = [r"設第一列有 $a_1$ 人，則 $\frac{%d[2a_1+%d\times%d]}{2}=%d$，解得 $a_1=%d$。" % (n, n - 1, d, s, a),
           r"最後一列 $=%d+%d\times%d=%d$ 人。" % (a, n - 1, d, last)]
    return dict(text=text, answers=_ans(last), solution=sol, params=dict(a=a, d=d, n=n, S=s))


def _g14(rng, seed):
    for _ in range(400):
        m = rng.randint(5, 15)
        f = rng.randint(2, 10)
        d = rng.randint(1, 4)
        s = int(_sn(f, d, m))
        divs = [t for t in range(5, 31) if s % t == 0 and t != m]
        if divs:
            break
    else:
        raise RuntimeError("no feasible parameters")
    big_t = rng.choice(divs)
    r = s // big_t
    text = ("甲每天固定跑 %d 公里，連續跑 %d 天；乙第 1 天跑 %d 公里，之後每天都比前一天多跑 %d 公里。"
            "乙要連續跑幾天，累計的總路程才會和甲的總路程相同？" % (r, big_t, f, d))
    sol = [r"甲的總路程 $=%d\times%d=%d$ 公里。" % (r, big_t, s),
           r"乙跑 $n$ 天的總路程 $=\frac{n[2\times%d+(n-1)\times%d]}{2}=%d$，" % (f, d, s),
           r"整理後解得正整數 $n=%d$。" % m]
    return dict(text=text, answers=_ans(m), solution=sol, params=dict(m=m, f=f, d=d, T=big_t, r=r, S=s))


def _g15(rng, seed):
    for _ in range(400):
        d = rng.randint(1, 4)
        t = rng.randint(d, d + 5)
        n = rng.randint(4, 12)
        b = t + (n - 1) * d
        s = n * (t + b) // 2
        sols = [k for k in range(1, b // d + 2)
                if b - (k - 1) * d >= 1 and k * (2 * b - (k - 1) * d) == 2 * s]
        if sols == [n]:
            break
    else:
        raise RuntimeError("no feasible parameters")
    text = ("將圓木堆成每層一列的形狀：最下層有 %d 根，往上每一層都比下一層少 %d 根，最上層至少有 1 根，"
            "全部共 %d 根。求共堆了幾層，以及最上層有幾根。" % (b, d, s))
    sol = [r"設共有 $n$ 層，最上層為 $%d-(n-1)\times%d$。" % (b, d),
           r"由 $\frac{n[%d+(%d-(n-1)\times%d)]}{2}=%d$ 解得 $n=%d$（另一個解不合題意）。" % (b, b, d, s, n),
           r"最上層 $=%d-%d\times%d=%d$ 根。" % (b, n - 1, d, t)]
    return dict(text=text, answers=_ans(n, t), solution=sol, params=dict(n=n, t=t, b=b, d=d, S=s))


_DEF_SERIES = "所謂等差級數，是把等差數列的各項用加號連接起來的式子。"


def _g16(rng, seed):
    truth = (seed % 2 == 0)
    n = rng.randint(4, 6)
    a = rng.randint(-6, 12)
    d = rng.choice([-5, -4, -3, -2, 2, 3, 4, 5, 6])
    terms = [a + i * d for i in range(n)]
    if truth:
        expr = _join(terms)
        kind = "plus_arith"
        sol = ["各項用加號連接，且相鄰兩項的差都是 $%d$，所以是等差級數。" % d]
    elif rng.random() < 0.5:
        expr = r",\;".join(str(t) for t in terms)
        kind = "comma_arith"
        sol = ["這是用逗號隔開的等差數列，不是用加號連接的式子，所以不是等差級數。"]
    else:
        idx = rng.randint(1, n - 2)
        delta = rng.choice([1, 2, 3])
        t2 = list(terms)
        t2[idx] += delta
        expr = _join(t2)
        kind = "plus_nonarith"
        sol = ["相鄰兩項的差不全相同，各項不成等差數列，所以不是等差級數。"]
    text = _DEF_SERIES + "下列的式子是不是等差級數？" + _M(expr)
    return dict(text=text, answers={"part_1": "是" if truth else "否"}, solution=sol,
                params=dict(truth=truth, kind=kind))


def _g17(rng, seed):
    truth = (seed % 2 == 0)
    n = rng.randint(4, 8)
    c = rng.choice([x for x in range(-9, 10) if x != 0])
    if truth:
        terms = [c] * n
        sol = ["各項都是 $%d$，相鄰兩項的差都是 $0$，差都相同，所以是等差級數。" % c]
    else:
        j = rng.randint(1, n - 1)
        k = rng.choice([1, 2, 3, 4])
        terms = [c] * j + [c + k] * (n - j)
        sol = ["相鄰兩項的差有 $0$ 也有 $%d$，並不全部相同，所以不是等差級數。" % k]
    text = ("各項的差都相同的數列稱為等差數列，把等差數列的各項用加號連接起來，就是等差級數。"
            "下列的式子是不是等差級數？" + _M(_join(terms)))
    return dict(text=text, answers={"part_1": "是" if truth else "否"}, solution=sol,
                params=dict(truth=truth, terms=terms))


def _g18(rng, seed):
    truth = (seed % 2 == 0)
    a = -rng.randint(3, 30)
    d = rng.randint(2, 7)
    n = rng.randint(8, 20)
    last = a + (n - 1) * d
    s = _sn(a, d, n)
    inner = "%d+%s" % (a, _p(last))
    options = [
        (r"S=%d\times(%s)=%s" % (n, inner, _ltx(n * (a + last))), Fraction(n * (a + last))),
        (r"S=\frac{%d\times(%s)}{2}=%s" % (n - 1, inner, _ltx(Fraction((n - 1) * (a + last), 2))),
         Fraction((n - 1) * (a + last), 2)),
        (r"S=\frac{%d\times(%d+%s)}{2}=%s" % (n, -a, _p(last), _ltx(Fraction(n * (-a + last), 2))),
         Fraction(n * (-a + last), 2)),
        (r"S=\frac{%d\times(%d-%s)}{2}=%s" % (n, last, _p(a), _ltx(Fraction(n * (last - a), 2))),
         Fraction(n * (last - a), 2)),
    ]
    if truth:
        calc = r"S=\frac{%d\times(%s)}{2}=%s" % (n, inner, _ltx(s))
        shown = s
    else:
        options = [o for o in options if o[1] != s]
        calc, shown = rng.choice(options)
    assert (shown == s) == truth
    text = ("有一等差級數 " + _M(_head(a, d, last)) + "，共 %d 項。小明用下面的方式計算它的總和：\n" % n
            + _M(calc) + "\n小明的計算完全正確嗎？")
    if truth:
        sol = [r"總和公式 $S=\frac{n(a_1+a_n)}{2}$，代入 $n=%d$、$a_1=%d$、$a_n=%d$ 得 $S=%s$，小明的計算正確。"
               % (n, a, last, _ltx(s))]
    else:
        sol = [r"正確的總和是 $\frac{%d\times(%d+%s)}{2}=%s$，小明的算式或結果與此不同，所以不正確。"
               % (n, a, _p(last), _ltx(s))]
    return dict(text=text, answers={"part_1": "是" if truth else "否"}, solution=sol,
                params=dict(truth=truth, a=a, d=d, n=n, last=last, shown=shown))


def _g19(rng, seed):
    truth = (seed % 2 == 0)
    a = rng.randint(1, 15)
    d = rng.choice([x for x in range(-6, 10) if x != 0])
    da = _p(d)
    true_forms = [
        (r"\frac{n[2\times%d+(n-1)\times%s]}{2}" % (a, da), lambda n: Fraction(n * (2 * a + (n - 1) * d), 2)),
        (r"n\times%d+\frac{n(n-1)\times%s}{2}" % (a, da), lambda n: n * a + Fraction(n * (n - 1) * d, 2)),
        (r"\frac{n[%d+(%d+(n-1)\times%s)]}{2}" % (a, a, da), lambda n: Fraction(n * (a + a + (n - 1) * d), 2)),
    ]
    wrong_forms = [
        (r"\frac{n[2\times%d+n\times%s]}{2}" % (a, da), lambda n: Fraction(n * (2 * a + n * d), 2)),
        (r"\frac{(n-1)[2\times%d+(n-1)\times%s]}{2}" % (a, da),
         lambda n: Fraction((n - 1) * (2 * a + (n - 1) * d), 2)),
        (r"\frac{n[2\times%d+(n-2)\times%s]}{2}" % (a, da), lambda n: Fraction(n * (2 * a + (n - 2) * d), 2)),
        (r"\frac{n[%d+(n-1)\times%s]}{2}" % (a, da), lambda n: Fraction(n * (a + (n - 1) * d), 2)),
    ]
    form = rng.choice(true_forms if truth else wrong_forms)
    same = all(form[1](n) == _sn(a, d, n) for n in range(1, 9))
    assert same == truth
    text = ("已知等差級數的首項為 $a_1=%d$，公差為 $d=%d$。小華認為前 $n$ 項的和為 " % (a, d)
            + _M("S_n=" + form[0]) + "。這個式子是否正確？")
    if truth:
        sol = [r"前 $n$ 項和 $S_n=\frac{n[2a_1+(n-1)d]}{2}$，小華的式子與它相等，正確。"]
    else:
        sol = [r"前 $n$ 項和應為 $\frac{n[2\times%d+(n-1)\times%s]}{2}$，小華的式子與它不同，不正確。" % (a, da)]
    return dict(text=text, answers={"part_1": "是" if truth else "否"}, solution=sol,
                params=dict(truth=truth, a=a, d=d))


def _g20(rng, seed):
    n = rng.randint(10, 30)
    k = rng.randint(2, 9)
    last = rng.randint(-30, 20)
    a = last + (n - 1) * k
    d = -k
    s = _sn(a, d, n)
    text = "一個等差級數的前三項為 " + _M(_join([a, a + d, a + 2 * d]) + "+" + CD) + "，且末項為 $%d$。求此級數的項數與總和。" % last
    sol = _sol_count(a, d, last, n) + _sol_sum(a, last, n, s)
    return dict(text=text, answers=_ans(n, s), solution=sol, params=dict(a=a, d=d, n=n, last=last))


def _g21(rng, seed):
    k = rng.randint(3, 12)
    m = rng.randint(6, 25)
    r = rng.randint(0, k - 1)
    big_n = m * k + r
    total = k * m * (m + 1) // 2
    text = "求 1 到 %d 之間（包含 1 與 %d）所有 %d 的倍數的總和。" % (big_n, big_n, k)
    sol = [r"%d 的倍數為 $%d,%d,\cdots,%d$，共 $%d$ 項，首項 $%d$，末項 $%d$。" % (k, k, 2 * k, m * k, m, k, m * k),
           r"總和 $=\frac{%d\times(%d+%d)}{2}=%d$。" % (m, k, m * k, total)]
    return dict(text=text, answers=_ans(total), solution=sol, params=dict(k=k, N=big_n))


def _g22(rng, seed):
    a = rng.randint(10, 60)
    d = -rng.randint(2, 9)
    n = rng.randint(8, 25)
    s = _sn(a, d, n)
    text = "一個等差級數的首項為 %d，公差為 %d，求此級數前 %d 項的和。" % (a, d, n)
    sol = [r"總和 $=\frac{n[2a_1+(n-1)d]}{2}=\frac{%d\times[2\times%d+%d\times(%d)]}{2}=%s$。"
           % (n, a, n - 1, d, _ltx(s))]
    return dict(text=text, answers=_ans(s), solution=sol, params=dict(a=a, d=d, n=n))


def _g23(rng, seed):
    d = -rng.randint(1, 8)
    a = rng.randint(10, 60)
    n = rng.randint(5, 15)
    s = int(_sn(a, d, n))
    text = "一個等差級數的首項為 %d，共 %d 項，總和為 %d，求此級數的公差。" % (a, n, s)
    dd = (Fraction(2 * s, n) - 2 * a) / (n - 1)
    assert dd == d
    sol = [r"由 $%d=\frac{%d[2\times%d+%d\times d]}{2}$，" % (s, n, a, n - 1), r"解得 $d=%d$。" % d]
    return dict(text=text, answers=_ans(d), solution=sol, params=dict(a=a, d=d, n=n, S=s))


def _g24(rng, seed):
    for _ in range(500):
        a = rng.randint(-10, 20)
        m = rng.choice([x for x in range(-60, 61) if abs(x) >= 10])
        last = a + m
        n = rng.randint(6, 15)
        if a + last != 0 and (n * (a + last)) % 2 == 0:
            break
    else:
        raise RuntimeError("no feasible parameters")
    s = n * (a + last) // 2
    d = Fraction(last - a, n - 1)
    text = ("一個等差級數的首項為 %d，末項為 %d，總和為 %d，求此級數的項數與公差。（公差請用整數或最簡分數作答）"
            % (a, last, s))
    sol = [r"由 $S=\frac{n(a_1+a_n)}{2}$ 得 $%d=\frac{n\times(%s+%s)}{2}$，所以 $n=%d$。" % (s, _p(a), _p(last), n),
           r"由 $a_n=a_1+(n-1)d$ 得 $d=\frac{%s-%s}{%d}=%s$。" % (_p(last), _p(a), n - 1, _ltx(d))]
    return dict(text=text, answers=_ans(n, d), solution=sol, params=dict(a=a, l=last, S=s, n=n, d=d))


def _hex_svg(s, r):
    lmax = s - 1 + 2 * (r - 1)
    u = min(14.0, 130.0 / lmax)
    cr = 4.0
    half = lmax * u + cr + 14
    size = int(round(2 * half))
    cx = cy = size / 2.0
    colors = ["#1d4e89", "#2a9d8f", "#e76f51", "#7b5ea7", "#c9a227"]
    body = []
    for j in range(r):
        side = s - 1 + 2 * j
        radius = side * u
        verts = [(cx + radius * math.cos(math.radians(-90 + 60 * k)),
                  cy + radius * math.sin(math.radians(-90 + 60 * k))) for k in range(6)]
        for k in range(6):
            x0, y0 = verts[k]
            x1, y1 = verts[(k + 1) % 6]
            for i in range(side):  # end vertex belongs to the next edge: no double counting
                t = i / float(side)
                body.append('<circle cx="%.2f" cy="%.2f" r="%.1f" fill="%s" stroke="#222222" stroke-width="0.8"/>'
                            % (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, cr, colors[j % len(colors)]))
    return _wrap_svg(size, size, body, "同心正六邊形棋子排列示意圖")


def _g25(rng, seed):
    s = rng.randint(2, 4)
    r = rng.randint(3, 5)
    counts = [6 * (s + 2 * j - 1) for j in range(r)]
    total = sum(counts)
    text = ("用棋子排成由內向外的同心正六邊形，共 %d 層。每一層的棋子都排在正六邊形的邊上，六個頂點各放一個棋子"
            "（頂點的棋子同時在相鄰兩邊上，只算一個）。最內層每一邊有 %d 個棋子（含兩端的頂點），"
            "每往外一層，每一邊的棋子數就多 2 個。圖為示意圖，全部共需要多少個棋子？" % (r, s))
    sol = [r"每層的棋子數為 $6\times(\text{每邊個數}-1)$：$%s$。" % ",".join(str(c) for c in counts),
           r"這是首項 $%d$、公差 $12$、共 $%d$ 項的等差級數。" % (counts[0], r),
           r"總數 $=\frac{%d\times(%d+%d)}{2}=%d$。" % (r, counts[0], counts[-1], total)]
    return dict(text=text, answers=_ans(total), solution=sol, params=dict(s=s, r=r),
                svg=_hex_svg(s, r), alt="同心正六邊形棋子排列示意圖")


def _inv_svg():
    sp, rad, pad = 22, 6, 12
    w = 7 * sp + 2 * pad
    row_h = 20
    top_gap = 40
    h = top_gap + 4 * row_h + pad
    cx = w / 2.0
    body = []
    for i in range(1, 5):  # bottom row = 1 item, each row up has 2 more
        cnt = 2 * i - 1
        y = h - pad - rad - (i - 1) * row_h
        for j in range(cnt):
            x = cx + (j - (cnt - 1) / 2.0) * sp
            body.append('<circle cx="%.1f" cy="%.1f" r="%d" fill="#f4a261" stroke="#264653" stroke-width="1.2"/>'
                        % (x, y, rad))
    body.append('<line x1="%.1f" y1="%d" x2="%.1f" y2="%d" stroke="#264653" stroke-width="3" '
                'stroke-linecap="round" stroke-dasharray="1 7"/>' % (cx, top_gap - 6, cx, 8))
    return _wrap_svg(w, h, body, "倒三角形排列示意圖，只畫出最下面四列")


def _g26(rng, seed):
    n = rng.randint(6, 14)
    total = n * n
    text = ("將球排成倒三角形：最下面一列有 1 個球，往上每一列都比下面一列多 2 個球，全部共 %d 個球。"
            "圖中只畫出最下面的 4 列，虛線表示往上繼續排。共排了幾列？" % total)
    sol = [r"各列球數為 $1,3,5,\cdots$，第 $n$ 列有 $2n-1$ 個，前 $n$ 列共 $\frac{n[1+(2n-1)]}{2}=n^2$ 個。",
           r"由 $n^2=%d$ 得 $n=%d$。" % (total, n)]
    return dict(text=text, answers=_ans(n), solution=sol, params=dict(n=n, T=total),
                svg=_inv_svg(), alt="倒三角形排列示意圖")


def _g27(rng, seed):
    t1 = (seed % 2 == 0)
    t2 = ((seed // 2) % 2 == 0)
    p = rng.randint(2, 12)
    q = p + rng.randint(1, 5)
    k = rng.randint(2, 9)
    last1 = p if t1 else q
    claim1 = (r"有一等差級數共有 $n$ 項（$n\ge 2$），首項為 $-%d$，末項為 $%d$。敘述：這個級數的總和為 $0$。"
              % (p, last1))
    reasons1 = [
        r"總和 $=\frac{n(a_1+a_n)}{2}$，而 $a_1+a_n=0$，所以總和為 $0$。",
        r"總和 $=\frac{n(a_1+a_n)}{2}$，而 $a_1+a_n\ne 0$，所以總和不為 $0$。",
        r"因為項數 $n\ge 2$，所以總和一定不為 $0$。",
    ]
    ok1 = 0 if t1 else 1
    if t2:
        claim2 = "有一等差級數。敘述：前 %d 項的和不一定比前 %d 項的和大。" % (k + 1, k)
    else:
        claim2 = "有一等差級數。敘述：前 %d 項的和一定比前 %d 項的和大。" % (k + 1, k)
    base2 = r"前 %d 項的和比前 %d 項的和多加了第 %d 項 $a_{%d}$；" % (k + 1, k, k + 1, k + 1)
    reasons2 = [
        base2 + r"若 $a_{%d}\le 0$，和就不會變大。" % (k + 1),
        base2 + r"等差級數的每一項都是正數，所以和一定變大。",
        base2 + r"這一項等於公差 $d$，所以只要 $d>0$，和就一定變大。",
    ]
    ok2 = 0

    def layout(reasons, ok):
        order = [0, 1, 2]
        rng.shuffle(order)
        lines = ["%s. %s" % ("ABC"[i], reasons[o]) for i, o in enumerate(order)]
        return lines, "ABC"[order.index(ok)]

    lines1, letter1 = layout(reasons1, ok1)
    lines2, letter2 = layout(reasons2, ok2)
    text = ("判斷下列兩個敘述是否正確，並各選出正確無誤的理由。\n"
            "敘述 (1)：" + claim1 + "\n理由選項：\n" + "\n".join(lines1) + "\n"
            "敘述 (2)：" + claim2 + "\n理由選項：\n" + "\n".join(lines2))
    answers = {"part_1": "是" if t1 else "否", "part_2": letter1,
               "part_3": "是" if t2 else "否", "part_4": letter2}
    sol = [r"(1) 總和 $=\frac{n(a_1+a_n)}{2}$，首末兩項的和為 $%d$，所以敘述%s。"
           % (last1 - p, "正確" if t1 else "不正確"),
           r"(2) 前 $k+1$ 項的和比前 $k$ 項的和多加第 $k+1$ 項，若這一項為 $0$ 或負數，和不會變大，"
           r"所以敘述%s。" % ("正確" if t2 else "不正確")]
    return dict(text=text, answers=answers, solution=sol, params=dict(t1=t1, t2=t2))


# ----------------------------------------------------------------------------
# operation registry (embedded; not read from disk)
# ----------------------------------------------------------------------------
_N = "number"
_YN = "yes_no"
_ABC = "A_B_C"

_ROWS = [
    (1, "in_class_practice_001_001", "advanced", _SKILL_S, [_N], ["總和"], _g01),
    (2, "example_001_002", "basic", _SKILL_S, [_N], ["總和"], _g02),
    (3, "in_class_practice_002_003", "advanced", _SKILL_S, [_N], ["總和"], _g03),
    (4, "example_002_004", "basic", _SKILL_S, [_N, _N], ["項數", "總和"], _g04),
    (5, "in_class_practice_003_005", "advanced", _SKILL_S, [_N, _N], ["項數", "總和"], _g05),
    (6, "example_003_006", "basic", _SKILL_S, [_N], ["前幾項的和"], _g06),
    (7, "in_class_practice_004_007", "advanced", _SKILL_S, [_N], ["前幾項的和"], _g07),
    (8, "example_004_008", "basic", _SKILL_S, [_N], ["公差"], _g08),
    (9, "in_class_practice_005_009", "advanced", _SKILL_S, [_N], ["公差"], _g09),
    (10, "example_005_010", "basic", _SKILL_W, [_N], ["積木總數"], _g10),
    (11, "in_class_practice_006_011", "advanced", _SKILL_W, [_N], ["總產量"], _g11),
    (12, "example_006_012", "basic", _SKILL_W, [_N], ["第一排座位數"], _g12),
    (13, "in_class_practice_007_013", "advanced", _SKILL_W, [_N], ["最後一列人數"], _g13),
    (14, "example_007_014", "basic", _SKILL_W, [_N], ["乙需要的天數"], _g14),
    (15, "in_class_practice_008_015", "advanced", _SKILL_W, [_N, _N], ["層數", "最上層的根數"], _g15),
    (16, "in_class_practice_009_016", "basic", _SKILL_S, [_YN], ["是否為等差級數"], _g16),
    (17, "in_class_practice_010_017", "basic", _SKILL_S, [_YN], ["是否為等差級數"], _g17),
    (18, "in_class_practice_011_018", "basic", _SKILL_S, [_YN], ["計算是否正確"], _g18),
    (19, "in_class_practice_012_019", "basic", _SKILL_S, [_YN], ["式子是否正確"], _g19),
    (20, "exercise_001_020", "assessment", _SKILL_S, [_N, _N], ["項數", "總和"], _g20),
    (21, "exercise_002_021", "assessment", _SKILL_S, [_N], ["倍數的總和"], _g21),
    (22, "exercise_003_022", "assessment", _SKILL_S, [_N], ["前幾項的和"], _g22),
    (23, "exercise_004_023", "assessment", _SKILL_S, [_N], ["公差"], _g23),
    (24, "exercise_005_024", "assessment", _SKILL_S, [_N, _N], ["項數", "公差"], _g24),
    (25, "exercise_006_025", "assessment", _SKILL_W, [_N], ["棋子總數"], _g25),
    (26, "exercise_007_026", "assessment", _SKILL_W, [_N], ["列數"], _g26),
    (27, "exercise_008_027", "assessment", _SKILL_S, [_YN, _ABC, _YN, _ABC],
     ["敘述 (1) 是否正確", "敘述 (1) 的理由", "敘述 (2) 是否正確", "敘述 (2) 的理由"], _g27),
]

_OPS = {}
_BY_ORDER = {}
for _o, _anchor, _stage, _skill, _modes, _labels, _fn in _ROWS:
    _name = "junior_kx_2down_12_src%02d" % _o
    _meta = dict(order=_o, op=_name, anchor=_PREFIX + _anchor + "", stage=_stage, skill=_skill,
                 modes=list(_modes), labels=list(_labels), gen=_fn)
    _OPS[_name] = _meta
    _BY_ORDER[_o] = _meta

OPERATIONS = sorted(_OPS)

_CHOICES = {_YN: ["是", "否"], _ABC: ["A", "B", "C"]}


def _check_seed(seed):
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an int")
    return seed


def _meta_for_op(op):
    if op not in _OPS:
        raise ValueError("unknown domain_operation: %r" % (op,))
    return _OPS[op]


def _leaks(d):
    text_ints = set(int(x) for x in re.findall(r"\d+", d["text"]))
    for v in d["answers"].values():
        try:
            f = Fraction(v)
        except (ValueError, ZeroDivisionError):
            continue
        if f.denominator == 1 and abs(f.numerator) >= 10 and abs(f.numerator) in text_ints:
            return True
    return False


def _data(op, seed):
    """Internal: full generated data (including params) for (op, seed)."""
    meta = _meta_for_op(op)
    seed = _check_seed(seed)
    rng = random.Random("%s|%d" % (op, seed))
    d = None
    for _ in range(80):
        d = meta["gen"](rng, seed)
        if not _leaks(d):
            break
    return d


# ----------------------------------------------------------------------------
# public API
# ----------------------------------------------------------------------------
def build(*, seed, domain_operation, constraints=None):
    meta = _meta_for_op(domain_operation)
    seed = _check_seed(seed)
    d = _data(domain_operation, seed)
    return {
        "domain_operation": domain_operation,
        "answer": dict(d["answers"]),
        "givens": {"seed": seed, "source_anchor_id": meta["anchor"]},
    }


def validate(envelope, **_):
    try:
        if not isinstance(envelope, dict) or set(envelope) != {"domain_operation", "answer", "givens"}:
            return False
        givens = envelope["givens"]
        if not isinstance(givens, dict) or set(givens) != {"seed", "source_anchor_id"}:
            return False
        expected = build(seed=givens["seed"], domain_operation=envelope["domain_operation"])
    except Exception:
        return False
    return expected == envelope


def generate(order, seed):
    if isinstance(order, bool) or order not in _BY_ORDER:
        raise ValueError("unknown order: %r" % (order,))
    meta = _BY_ORDER[order]
    seed = _check_seed(seed)
    d = _data(meta["op"], seed)
    parts = []
    for i, (mode, label) in enumerate(zip(meta["modes"], meta["labels"])):
        spec = {"key": "part_%d" % (i + 1), "label": label}
        if mode == _N:
            spec.update(checker="rational_checker", checker_key="rational_checker",
                        equivalence_type="numeric_equivalence")
        else:
            spec.update(checker="text_short_checker", checker_key="text_short_checker",
                        equivalence_type="normalized_string", input_type="select",
                        choices=list(_CHOICES[mode]), widget="buttons")
        parts.append(spec)
    answer = dict(d["answers"])
    payload = {
        "question_text": d["text"],
        "question": d["text"],
        "correct_answer": ", ".join(answer["part_%d" % (i + 1)] for i in range(len(parts))),
        "answer": answer,
        "answer_type": "multi_part",
        "presentation_mode": "multiple_inputs",
        "component_id": meta["anchor"],
        "problem_type_id": meta["op"],
        "source_kind": meta["stage"],
        "variation_available": True,
        "handwriting_allowed": True,
        "answer_contract": {"answer_type": "multi_part", "checker": "multi_part_answer_checker", "parts": parts},
        "reference_solution": list(d["solution"]),
    }
    if d.get("svg"):
        payload["visual"] = {"type": "svg", "svg": d["svg"], "alt": d.get("alt", "")}
    return payload


def adapt(matrix, *, domain_operation, **_):
    meta = _meta_for_op(domain_operation)
    seed = 0
    if isinstance(matrix, dict):
        seed = matrix.get("seed")
        if seed is None and isinstance(matrix.get("givens"), dict):
            seed = matrix["givens"].get("seed")
        if seed is None:
            seed = 0
    elif isinstance(matrix, int) and not isinstance(matrix, bool):
        seed = matrix
    return generate(meta["order"], seed)


# MathB host binding: preserve audited source identity and three-tier contracts.
import json as _host_json
import base64
import random
import re as _host_re
_raw_generate=generate
SCOPE=('junior_high', '數學2下', '1 數列與級數', '1-2 等差級數')
DOMAIN_KEY="junior_high.kangxuan_2down_12_arithmetic_series"
FORMAL={r["operation"]:r for r in ({'order': 1, 'operation': 'junior_kx_2down_12_src01', 'skill_id': 'jh_數學2下_SumOfArithmeticSeries', 'source_anchor_id': 'junior_high_math_jh_2_down_1-2_in_class_practice_001_001', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 2, 'operation': 'junior_kx_2down_12_src02', 'skill_id': 'jh_數學2下_SumOfArithmeticSeries', 'source_anchor_id': 'junior_high_math_jh_2_down_1-2_example_001_002', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 3, 'operation': 'junior_kx_2down_12_src03', 'skill_id': 'jh_數學2下_SumOfArithmeticSeries', 'source_anchor_id': 'junior_high_math_jh_2_down_1-2_in_class_practice_002_003', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 4, 'operation': 'junior_kx_2down_12_src04', 'skill_id': 'jh_數學2下_SumOfArithmeticSeries', 'source_anchor_id': 'junior_high_math_jh_2_down_1-2_example_002_004', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 5, 'operation': 'junior_kx_2down_12_src05', 'skill_id': 'jh_數學2下_SumOfArithmeticSeries', 'source_anchor_id': 'junior_high_math_jh_2_down_1-2_in_class_practice_003_005', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 6, 'operation': 'junior_kx_2down_12_src06', 'skill_id': 'jh_數學2下_SumOfArithmeticSeries', 'source_anchor_id': 'junior_high_math_jh_2_down_1-2_example_003_006', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 7, 'operation': 'junior_kx_2down_12_src07', 'skill_id': 'jh_數學2下_SumOfArithmeticSeries', 'source_anchor_id': 'junior_high_math_jh_2_down_1-2_in_class_practice_004_007', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 8, 'operation': 'junior_kx_2down_12_src08', 'skill_id': 'jh_數學2下_SumOfArithmeticSeries', 'source_anchor_id': 'junior_high_math_jh_2_down_1-2_example_004_008', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 9, 'operation': 'junior_kx_2down_12_src09', 'skill_id': 'jh_數學2下_SumOfArithmeticSeries', 'source_anchor_id': 'junior_high_math_jh_2_down_1-2_in_class_practice_005_009', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 10, 'operation': 'junior_kx_2down_12_src10', 'skill_id': 'jh_數學2下_WordProblemsOfArithmeticSeries', 'source_anchor_id': 'junior_high_math_jh_2_down_1-2_example_005_010', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 11, 'operation': 'junior_kx_2down_12_src11', 'skill_id': 'jh_數學2下_WordProblemsOfArithmeticSeries', 'source_anchor_id': 'junior_high_math_jh_2_down_1-2_in_class_practice_006_011', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 12, 'operation': 'junior_kx_2down_12_src12', 'skill_id': 'jh_數學2下_WordProblemsOfArithmeticSeries', 'source_anchor_id': 'junior_high_math_jh_2_down_1-2_example_006_012', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 13, 'operation': 'junior_kx_2down_12_src13', 'skill_id': 'jh_數學2下_WordProblemsOfArithmeticSeries', 'source_anchor_id': 'junior_high_math_jh_2_down_1-2_in_class_practice_007_013', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 14, 'operation': 'junior_kx_2down_12_src14', 'skill_id': 'jh_數學2下_WordProblemsOfArithmeticSeries', 'source_anchor_id': 'junior_high_math_jh_2_down_1-2_example_007_014', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 15, 'operation': 'junior_kx_2down_12_src15', 'skill_id': 'jh_數學2下_WordProblemsOfArithmeticSeries', 'source_anchor_id': 'junior_high_math_jh_2_down_1-2_in_class_practice_008_015', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 16, 'operation': 'junior_kx_2down_12_src16', 'skill_id': 'jh_數學2下_SumOfArithmeticSeries', 'source_anchor_id': 'junior_high_math_jh_2_down_1-2_in_class_practice_009_016', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 17, 'operation': 'junior_kx_2down_12_src17', 'skill_id': 'jh_數學2下_SumOfArithmeticSeries', 'source_anchor_id': 'junior_high_math_jh_2_down_1-2_in_class_practice_010_017', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 18, 'operation': 'junior_kx_2down_12_src18', 'skill_id': 'jh_數學2下_SumOfArithmeticSeries', 'source_anchor_id': 'junior_high_math_jh_2_down_1-2_in_class_practice_011_018', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 19, 'operation': 'junior_kx_2down_12_src19', 'skill_id': 'jh_數學2下_SumOfArithmeticSeries', 'source_anchor_id': 'junior_high_math_jh_2_down_1-2_in_class_practice_012_019', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 20, 'operation': 'junior_kx_2down_12_src20', 'skill_id': 'jh_數學2下_SumOfArithmeticSeries', 'source_anchor_id': 'junior_high_math_jh_2_down_1-2_exercise_001_020', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 1, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 21, 'operation': 'junior_kx_2down_12_src21', 'skill_id': 'jh_數學2下_SumOfArithmeticSeries', 'source_anchor_id': 'junior_high_math_jh_2_down_1-2_exercise_002_021', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 2, 'grading': 'objective', 'modes': ('number',)}, {'order': 22, 'operation': 'junior_kx_2down_12_src22', 'skill_id': 'jh_數學2下_SumOfArithmeticSeries', 'source_anchor_id': 'junior_high_math_jh_2_down_1-2_exercise_003_022', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 3, 'grading': 'objective', 'modes': ('number',)}, {'order': 23, 'operation': 'junior_kx_2down_12_src23', 'skill_id': 'jh_數學2下_SumOfArithmeticSeries', 'source_anchor_id': 'junior_high_math_jh_2_down_1-2_exercise_004_023', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 4, 'grading': 'objective', 'modes': ('number',)}, {'order': 24, 'operation': 'junior_kx_2down_12_src24', 'skill_id': 'jh_數學2下_SumOfArithmeticSeries', 'source_anchor_id': 'junior_high_math_jh_2_down_1-2_exercise_005_024', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 5, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 25, 'operation': 'junior_kx_2down_12_src25', 'skill_id': 'jh_數學2下_WordProblemsOfArithmeticSeries', 'source_anchor_id': 'junior_high_math_jh_2_down_1-2_exercise_006_025', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 6, 'grading': 'objective', 'modes': ('number',)}, {'order': 26, 'operation': 'junior_kx_2down_12_src26', 'skill_id': 'jh_數學2下_WordProblemsOfArithmeticSeries', 'source_anchor_id': 'junior_high_math_jh_2_down_1-2_exercise_007_026', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 7, 'grading': 'objective', 'modes': ('number',)}, {'order': 27, 'operation': 'junior_kx_2down_12_src27', 'skill_id': 'jh_數學2下_SumOfArithmeticSeries', 'source_anchor_id': 'junior_high_math_jh_2_down_1-2_exercise_008_027', 'source_kind': 'challenge', 'stage': 'assessment', 'assessment_position': 8, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'yes_no', 'A_B_C')})}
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
