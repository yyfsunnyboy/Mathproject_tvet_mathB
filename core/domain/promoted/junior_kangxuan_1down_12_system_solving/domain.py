"""Authored Kangxuan 1-down 1-2 system-of-equations solving variants.

PENDING candidate: nothing here is approved or published.  Source positions are
referenced by their reviewed anchor, never by a scratch id, and no textbook
stem, figure or answer is stored: every system below is drawn from a seeded
generator whose integer solution is chosen first and whose answer is the exact
solution (or an exactly computed truth value).

All twenty-six reviewed parents are formal; there are no unsupported or
diagnostic positions.  Orders map to three Skills (system, substitution,
elimination) and to the three assessment slots 24-26.
"""
from fractions import Fraction as F
from math import gcd
from random import Random, SystemRandom
import json
from core.junior_kangxuan_23_candidate import frac, ft, tex

DOMAIN_KEY = "junior_high.kangxuan_1down_12_system_solving"
SCOPE = ("junior_high", "數學1下", "1 二元一次聯立方程式", "1-2 解二元一次聯立方程式")
SKILLS = tuple("jh_數學1下_" + s for s in ("SystemOfLinearEquationsInTwoVariables", "SubstitutionMethod",
                                           "EliminationMethod"))
ORDERS = tuple(range(1, 27))
EXAMPLES = (1, 3, 6, 8, 10, 12, 14, 16, 18)
ASSESSMENT = {24, 25, 26}
_SKILL = {**{i: SKILLS[0] for i in (1, 2, 20, 21, 24, 25, 26)},
          **{i: SKILLS[1] for i in range(3, 10)},
          **{i: SKILLS[2] for i in (*range(10, 20), 22, 23)}}
_STAGE = {**{i: "basic" for i in (1, 2, 3, 5, 10, 11, 20, 21, 22)},
          **{i: "advanced" for i in (4, 6, 7, 8, 9, 12, 13, 14, 15, 16, 17, 18, 19, 23)},
          **{i: "assessment" for i in ASSESSMENT}}
OPERATIONS = {f"junior_kx_1down_12_src{i:02}": i for i in ORDERS}
ALL_OPERATIONS = OPERATIONS


def skill_for(order):
    return _SKILL.get(order)


def anchor(order):
    if order not in ORDERS:
        raise ValueError("unrecognized_source_position")
    if order in ASSESSMENT:
        kind, num = "exercise", order - 23
    elif order in EXAMPLES:
        kind, num = "example", EXAMPLES.index(order) + 1
    else:
        kind, num = "in_class_practice", order - sum(i <= order for i in EXAMPLES)
    return f"junior_high_math_jh_1_down_1-2_{kind}_{num:03}_{order:03}"


def stage(order):
    return _STAGE[order]


def mastery_for(order):
    # Every reviewed source parent is its own problem type; none is merged.
    return f"junior_kx_1down_12_src{order:02}"


# ------------------------------------------------------------------ rendering
def _nz(r, lo, hi):
    return r.choice([v for v in range(lo, hi + 1) if v])


def _seq(terms):
    """Signed sum of (coefficient, variable) terms; variable '' is a constant."""
    out = ""
    for a, v in terms:
        if not a:
            continue
        body = (str(abs(a)) if (v == "" or abs(a) != 1) else "") + v
        out += ("-" if a < 0 else "+" if out else "") + body
    return out or "0"


def _lin(a, b):
    return _seq([(a, "x"), (b, "y")])


def _eq(a, b, c):
    return f"{_lin(a, b)}={c}"


def _cases(*eqs, tags=False):
    rows = [f"{e}\\quad({i})" for i, e in enumerate(eqs, 1)] if tags else list(eqs)
    return tex(r"\begin{cases}" + r"\\".join(rows) + r"\end{cases}")


def _yn(valid):
    return "是" if valid else "否"


def _num(v):
    v = F(v)
    return str(v.numerator) if v.denominator == 1 else f"{float(v):g}"


# ---------------------------------------------------------- linear primitives
def _solution(r, lo=-6, hi=8):
    return _nz(r, lo, hi), _nz(r, lo, hi)


def _through(a, b, x0, y0):
    return (a, b, a * x0 + b * y0)


def _det(e1, e2):
    return e1[0] * e2[1] - e2[0] * e1[1]


def _on(e, p):
    return e[0] * p[0] + e[1] * p[1] == e[2]


def _line_points(e, sol):
    """Other integer points on the line e that passes through sol."""
    a, b, _ = e
    g = gcd(abs(int(a)), abs(int(b)))
    return [(sol[0] + t * (int(b) // g), sol[1] - t * (int(a) // g)) for t in (-3, -2, -1, 1, 2, 3)]


def _plain_pair(r, lo=-4, hi=4, sol_range=(-4, 5)):
    for _ in range(500):
        sol = _solution(r, *sol_range)
        e1 = _through(_nz(r, lo, hi), _nz(r, lo, hi), *sol)
        e2 = _through(_nz(r, lo, hi), _nz(r, lo, hi), *sol)
        if _det(e1, e2):
            return e1, e2, sol
    raise ValueError("plain_pair_unavailable")


# ------------------------------------------------------------- system builders
# Each returns (equation texts, (x, y), exact (a, b, c) triples in text order).
def _iso_system(r, var, const):
    """One equation isolates ``var`` (optionally with a constant); integer solution."""
    for _ in range(500):
        m = r.choice((-5, -4, -3, -2, 2, 3, 4, 5))
        other0 = _nz(r, -6, 8)
        d = _nz(r, -9, 9) if const else 0
        var0 = m * other0 + d
        if var0 == 0:
            continue
        x0, y0 = (var0, other0) if var == "x" else (other0, var0)
        a, b = _nz(r, -4, 4), _nz(r, -4, 4)
        coef_var, coef_other = (a, b) if var == "x" else (b, a)
        if coef_var * m + coef_other == 0:
            continue
        other = "y" if var == "x" else "x"
        terms = [(m, other), (d, "")]
        if const and r.randrange(2):
            terms.reverse()
        iso = f"{var}={_seq(terms)}"
        iso_triple = (1, -m, d) if var == "x" else (-m, 1, d)
        std = _through(a, b, x0, y0)
        pair = [(iso, iso_triple), (_eq(*std), std)]
        if r.randrange(2):
            pair.reverse()
        return [t for t, _ in pair], (x0, y0), [e for _, e in pair]
    raise ValueError("iso_system_unavailable")


def _unit_eq(r, x0, y0):
    unit = r.choice((-1, 1))
    other = _nz(r, -6, 6)
    while abs(other) == 1:
        other = _nz(r, -6, 6)
    a, b = (unit, other) if r.randrange(2) else (other, unit)
    return _through(a, b, x0, y0)


def _unit_system(r, homogeneous):
    """Neither equation is solved for a variable; each has a coefficient +-1."""
    for _ in range(1000):
        if homogeneous:
            a, b = _nz(r, -5, 5), _nz(r, -5, 5)
            if gcd(abs(a), abs(b)) != 1:
                continue
            t = _nz(r, -3, 3)
            x0, y0 = b * t, -a * t
            e1 = (a, b, 0)
            e2 = _unit_eq(r, x0, y0)
        else:
            x0, y0 = _solution(r)
            e1, e2 = _unit_eq(r, x0, y0), _unit_eq(r, x0, y0)
        if _det(e1, e2) == 0:
            continue
        eqs = [e1, e2]
        r.shuffle(eqs)
        return [_eq(*e) for e in eqs], (x0, y0), eqs
    raise ValueError("unit_system_unavailable")


def _direct_system(r, mode):
    """One variable has opposite ('add') or equal ('sub') coefficients."""
    for _ in range(500):
        x0, y0 = _solution(r)
        cancel = r.choice("xy")
        p = _nz(r, -6, 6)
        q = -p if mode == "add" else p
        u, v = _nz(r, -6, 6), _nz(r, -6, 6)
        if (mode == "add" and u + v == 0) or (mode == "sub" and u == v):
            continue
        c1, c2 = ((p, u), (q, v)) if cancel == "x" else ((u, p), (v, q))
        eqs = [_through(*c1, x0, y0), _through(*c2, x0, y0)]
        return [_eq(*e) for e in eqs], (x0, y0), eqs
    raise ValueError("direct_system_unavailable")


def _scale_one_system(r):
    """Exactly one equation must be multiplied (by 2-4) to align a variable."""
    for _ in range(1000):
        x0, y0 = _solution(r)
        k, s = r.choice((2, 3, 4)), r.choice((-1, 1))
        b, a, p = _nz(r, -3, 3), _nz(r, -5, 5), _nz(r, -6, 6)
        q = s * k * b
        if p == s * k * a or abs(p) == abs(a):
            continue
        align_y = r.randrange(2)
        c1, c2 = ((a, b), (p, q)) if align_y else ((b, a), (q, p))
        eqs = [_through(*c1, x0, y0), _through(*c2, x0, y0)]
        if _det(*eqs) == 0:
            continue
        if r.randrange(2):
            eqs.reverse()
        return [_eq(*e) for e in eqs], (x0, y0), eqs
    raise ValueError("scale_one_unavailable")


def _scale_both_system(r):
    """No coefficient divides its partner: both equations need multiplying."""
    for _ in range(2000):
        a, p, b, q = (_nz(r, -7, 7) for _ in range(4))
        if any(abs(u) % abs(v) == 0 or abs(v) % abs(u) == 0 for u, v in ((a, p), (b, q))):
            continue
        if a * q - p * b == 0:
            continue
        x0, y0 = _solution(r)
        eqs = [_through(a, b, x0, y0), _through(p, q, x0, y0)]
        return [_eq(*e) for e in eqs], (x0, y0), eqs
    raise ValueError("scale_both_unavailable")


def _disguise(r, a, b, c, kind):
    """a*x+b*y=c with terms on both sides ('both') or as 'expression=0' ('zero')."""
    if kind == "both":
        for _ in range(200):
            rx, ry = r.randint(-3, 3), r.randint(-3, 3)
            if not (rx or ry):
                continue
            lc = r.choice((0, _nz(r, -6, 6)))
            left = [(a + rx, "x"), (b + ry, "y"), (lc, "")]
            right = [(rx, "x"), (ry, "y"), (c + lc, "")]
            if not any(t for t, _ in left) or not any(t for t, _ in right):
                continue
            r.shuffle(left)
            r.shuffle(right)
            return f"{_seq(left)}={_seq(right)}"
    terms = [(a, "x"), (b, "y"), (-c, "")]
    r.shuffle(terms)
    return f"{_seq(terms)}=0"


def _rearranged_system(r, kinds):
    for _ in range(500):
        x0, y0 = _solution(r)
        eqs = [_through(_nz(r, -5, 5), _nz(r, -5, 5), x0, y0) for _ in range(2)]
        if _det(*eqs) == 0:
            continue
        return [_disguise(r, *e, kind) for e, kind in zip(eqs, kinds)], (x0, y0), eqs
    raise ValueError("rearranged_unavailable")


def _fterm(coef, var, first):
    n, d = coef.numerator, coef.denominator
    body = var if abs(n) == 1 else f"{abs(n)}{var}"
    if d != 1:
        body = frac(body, d)
    return ("-" if n < 0 else "" if first else "+") + body


def _frac_pair(r):
    """Fractional coefficients in both equations; integer right-hand sides."""
    for _ in range(2000):
        d1, d2, d3 = r.choice((2, 3, 4, 6)), r.choice((2, 3, 4, 5, 6)), r.choice((2, 3, 4, 6))
        n1, n2, n3 = _nz(r, -3, 3), _nz(r, -3, 3), _nz(r, -4, 4)
        if d1 == d2 or gcd(abs(n1), d1) != 1 or gcd(abs(n2), d2) != 1 or gcd(abs(n3), d3) != 1:
            continue
        k = _nz(r, -3, 3)
        lcm = d1 * d3 // gcd(d1, d3)
        x0, y0 = _nz(r, -3, 3) * lcm, _nz(r, -3, 3) * d2
        a1, b1, a2 = F(n1, d1), F(n2, d2), F(n3, d3)
        if a1 * k - a2 * b1 == 0:
            continue
        c1, c2 = a1 * x0 + b1 * y0, a2 * x0 + k * y0
        tail = _seq([(k, "y")])
        texts = [_fterm(a1, "x", True) + _fterm(b1, "y", False) + f"={ft(c1)}",
                 _fterm(a2, "x", True) + (tail if tail.startswith("-") else "+" + tail) + f"={ft(c2)}"]
        return texts, (x0, y0), [(a1, b1, c1), (a2, F(k), c2)]
    raise ValueError("frac_pair_unavailable")


def _frac_rhs_pair(r):
    """A fractional equation with a fractional right side, plus an integer equation."""
    for _ in range(2000):
        d1, d2 = r.sample((2, 3, 4, 6), 2)
        n1, n2 = _nz(r, -3, 3), _nz(r, -3, 3)
        if gcd(abs(n1), d1) != 1 or gcd(abs(n2), d2) != 1:
            continue
        x0, y0 = _solution(r, -4, 6)
        a1, b1 = F(n1, d1), F(n2, d2)
        c1 = a1 * x0 + b1 * y0
        a, b = _nz(r, -5, 5), _nz(r, -5, 5)
        if c1.denominator == 1 or a1 * b - a * b1 == 0:
            continue
        std = _through(a, b, x0, y0)
        texts = [_fterm(a1, "x", True) + _fterm(b1, "y", False) + f"={ft(c1)}", _eq(*std)]
        return texts, (x0, y0), [(a1, b1, c1), std]
    raise ValueError("frac_rhs_unavailable")


def _dterm(tenths, var, first):
    body = f"{abs(tenths) / 10:g}{var}"
    return ("-" if tenths < 0 else "" if first else "+") + body


def _decimal_pair(r):
    for _ in range(1000):
        a, b = _nz(r, -9, 9), _nz(r, -9, 9)
        if a % 10 == 0 or b % 10 == 0:
            continue
        x0, y0 = _solution(r)
        p, q = _nz(r, -6, 6), _nz(r, -6, 6)
        if F(a, 10) * q - p * F(b, 10) == 0:
            continue
        c1 = F(a * x0 + b * y0, 10)
        std = _through(p, q, x0, y0)
        texts = [_dterm(a, "x", True) + _dterm(b, "y", False) + f"={_num(c1)}", _eq(*std)]
        return texts, (x0, y0), [(F(a, 10), F(b, 10), c1), std]
    raise ValueError("decimal_pair_unavailable")


def _two(r, first, second):
    for _ in range(50):
        a, b = first(r), second(r)
        if a[0] != b[0]:
            return [a, b]
    raise ValueError("two_systems_unavailable")


def _systems_for(order, r):
    if order == 3:
        return [_iso_system(r, "x", False)]
    if order == 5:
        u, v = r.sample("xy", 2)
        return _two(r, lambda g: _iso_system(g, u, False), lambda g: _iso_system(g, v, False))
    if order == 6:
        return [_iso_system(r, r.choice("xy"), True)]
    if order == 7:
        u, v = r.sample("xy", 2)
        return _two(r, lambda g: _iso_system(g, u, True), lambda g: _iso_system(g, v, True))
    if order == 8:
        return [_unit_system(r, False)]
    if order == 9:
        return [_unit_system(r, True)]
    if order == 10:
        return [_direct_system(r, "add")]
    if order == 11:
        return _two(r, lambda g: _direct_system(g, "add"), lambda g: _direct_system(g, "sub"))
    if order == 12:
        return [_scale_one_system(r)]
    if order == 13:
        return _two(r, _scale_one_system, _scale_one_system)
    if order == 14:
        return [_scale_both_system(r)]
    if order == 15:
        return _two(r, _scale_both_system, _scale_both_system)
    if order == 16:
        kinds = ["both", "zero"]
        r.shuffle(kinds)
        return [_rearranged_system(r, kinds)]
    if order == 17:
        return [_rearranged_system(r, ("both", "both"))]
    if order == 18:
        return [_frac_pair(r)]
    if order == 19:
        return [_frac_rhs_pair(r), _decimal_pair(r)]
    if order == 25:
        for _ in range(50):
            systems = [_iso_system(r, r.choice("xy"), False), _iso_system(r, r.choice("xy"), True),
                       _direct_system(r, "add"), _scale_both_system(r), _rearranged_system(r, ("both", "both")),
                       _frac_rhs_pair(r)]
            if len({tuple(s[0]) for s in systems}) == 6 and len({s[1] for s in systems}) >= 5:
                return systems
        raise ValueError("six_systems_unavailable")
    raise ValueError("unrecognized_source_position")


# --------------------------------------------------------- part/answer contract
_KIND = {
    "num": ("rational_checker", "numeric_exact"),
    "choice": ("text_short_checker", "normalized_string"),
}


def _contract_part(index, kind, label, choices=None):
    checker, equivalence = _KIND[kind]
    part = dict(key=f"part_{index}", label=label, checker=checker, checker_key=checker, equivalence_type=equivalence)
    if choices:
        part.update(input_type="select", choices=list(choices))
    return part


_REF = {
    **{i: ["先檢查兩個方程式：把選項的 x、y 代入，兩式都成立的選項才是聯立方程式的解。"] for i in (1, 2, 24)},
    3: ["把已經用 y 表示的 x 代入另一個方程式，先求出 y，再代回求 x。"],
    4: ["兩個方程式的共同解代入任一式都得到同一個 x；代入的 y 值若不是解，兩個 x 值就不會相同。"],
    5: ["已用一個未知數表示另一個時，直接代入另一式，先解出一個未知數。"],
    6: ["把含有常數項的式子代入另一式，去括號、合併後求出一個未知數，再代回求另一個。"],
    7: ["逐題找出已被解出的未知數，代入另一式；括號要先分配再合併同類項。"],
    8: ["先把其中一式整理成「x=…」或「y=…」，再代入另一式。"],
    9: ["常數項為 0 的式子整理後最容易表示成一個未知數；代入另一式求解。"],
    10: ["某未知數的係數互為相反數時，兩式相加即可消去。"],
    11: ["未知數係數相反用相加、相同用相減；先消去一個未知數，再代回求另一個。"],
    12: ["只需把其中一式乘以適當的倍數，使某個未知數的係數絕對值相同，再相加或相減。"],
    13: ["逐題判斷要乘以哪一式、乘幾倍，使某個未知數可以被消去。"],
    14: ["兩式都要乘以適當倍數，使某個未知數的係數絕對值相同。"],
    15: ["逐題找出兩個係數的最小公倍數，分別乘以兩式後相加減消去。"],
    16: ["先把兩式整理成 ax+by=c 的標準形式，再選擇代入或加減消去。"],
    17: ["兩式都要移項、合併同類項整理成標準形式，再解聯立方程式。"],
    18: ["先把含分數的式子兩邊同乘分母的公倍數，化為整係數方程式再解。"],
    19: ["分數方程式乘以分母的公倍數、小數方程式乘以 10 或 100，化為整係數後再解。"],
    20: ["用題目的數量與總金額逐項列式，與題目給的聯立方程式比對係數與等號右邊。"],
    21: ["把 x、y 的值分別代入兩個方程式；必須兩式都成立才是聯立方程式的解。"],
    22: ["把兩式的係數依指定運算相加減，看指定的未知數是否被消去。"],
    23: ["先乘以指定倍數，再相加減，檢查指定未知數的係數是否變為 0。"],
    25: ["依各小題的形式選擇代入消去法或加減消去法，最後把解代回兩式驗算。"],
}


def _choice_system(S, r, order):
    sol = _solution(r, -4, 5)
    for _ in range(500):
        e1 = _through(_nz(r, -4, 4), _nz(r, -4, 4), *sol)
        e2 = _through(_nz(r, -4, 4), _nz(r, -4, 4), *sol)
        if _det(e1, e2):
            break
    else:
        raise ValueError("choice_system_unavailable")
    p1 = r.choice(_line_points(e1, sol))
    p2 = r.choice(_line_points(e2, sol))
    if order == 24 and r.randrange(2):
        for _ in range(200):
            q = (sol[0] + _nz(r, -3, 3), sol[1] + _nz(r, -3, 3))
            if not _on(e1, q) and not _on(e2, q) and q != p1:
                p2 = q
                break
    options = [sol, p1, p2]
    r.shuffle(options)
    letters = "ABC"
    shown = "   ".join(f"{letters[i]}  x={px}、y={py}" for i, (px, py) in enumerate(options))
    S["prompt"] = (f"下列各選項中，何者是二元一次聯立方程式 {_cases(_eq(*e1), _eq(*e2))} 的解？\n{shown}")
    S.update(values=[letters[options.index(sol)]], kinds=["choice"], labels=["選擇的選項"], choices=[list(letters)])


def _verify_substitution(S, r):
    texts, (x0, y0), eqs = _iso_system(r, "x", False)
    position = next(i for i, text in enumerate(texts) if text.startswith("x="))
    iso, std = eqs[position], eqs[1 - position]
    truth = bool(r.randrange(2))
    yv = y0 if truth else y0 + r.choice((-3, -2, -1, 1, 2, 3))
    shown = _cases(*texts, tags=True)
    S["prompt"] = (f"小安解聯立方程式 {shown} 時，得到 y={yv}。若他把 y={yv} 分別代入 (1) 式與 (2) 式去求 x，"
                   "兩次求得的 x 值會相同嗎？")
    # Exact check from the stored equations, not from the target truth value.
    x_iso = -iso[1] * yv + iso[2]
    x_std = F(std[2] - std[1] * yv, std[0])
    assert (x_iso == x_std) == truth
    S.update(values=[_yn(truth)], kinds=["choice"], labels=["兩個 x 值是否相同"], choices=[["是", "否"]])


# ------------------------------------------------------------ boolean claims
_PLACES = (("郵局", "郵票", "張"), ("書局", "貼紙", "張"), ("便利商店", "糖果", "顆"), ("早餐店", "包子", "個"),
           ("文具店", "原子筆", "枝"))
_WHO = ("小佑", "小琪", "阿宏", "小晴")


def _modeled_claim(S, r):
    place, thing, unit = r.choice(_PLACES)
    who = r.choice(_WHO)
    pa, pb = r.sample(range(3, 21), 2)
    x0, y0 = r.randint(2, 15), r.randint(2, 15)
    n, m = x0 + y0, pa * x0 + pb * y0
    right = [(1, 1, n), (pa, pb, m)]
    wrong = [[(1, 1, n), (pb, pa, m)], [(1, 1, m), (pa, pb, n)], [(1, -1, n), (pa, pb, m)]]
    truth = bool(r.randrange(2))
    claim = list(right if truth else r.choice(wrong))
    if r.randrange(2):
        claim.reverse()
    S["prompt"] = (f"「{who}到{place}買 {pa} 元和 {pb} 元的{thing}，共買了 {n} {unit}，花了 {m} 元，"
                   f"若他買 x {unit} {pa} 元的、y {unit} {pb} 元的，則依題意列出二元一次聯立方程式為 "
                   f"{_cases(*[_eq(*e) for e in claim])}」這個說法是否正確？")
    S.update(values=[_yn(truth)], kinds=["choice"], labels=["說法是否正確"], choices=[["是", "否"]])


def _common_solution_claim(S, r):
    e1, e2, sol = _plain_pair(r, -5, 5, (-6, 6))
    truth = bool(r.randrange(2))
    point = sol
    if not truth:
        kind = r.choice(("e1", "e2", "none"))
        if kind == "e1":
            point = r.choice(_line_points(e1, sol))
        elif kind == "e2":
            point = r.choice(_line_points(e2, sol))
        else:
            for _ in range(200):
                point = (sol[0] + _nz(r, -3, 3), sol[1] + _nz(r, -3, 3))
                if not _on(e1, point) and not _on(e2, point):
                    break
    assert (_on(e1, point) and _on(e2, point)) == truth
    S["prompt"] = f"「x={point[0]}、y={point[1]} 是二元一次聯立方程式 {_cases(_eq(*e1), _eq(*e2))} 的解」這個說法是否正確？"
    S.update(values=[_yn(truth)], kinds=["choice"], labels=["說法是否正確"], choices=[["是", "否"]])


def _cancels(e1, e2, op, var, m=1, n=1):
    i = 0 if var == "x" else 1
    return m * e1[i] + (n * e2[i] if op == "+" else -n * e2[i]) == 0


def _operation_claim(S, r):
    mode = r.choice(("add", "sub"))
    texts, sol, eqs = _direct_system(r, mode)
    e1, e2 = eqs
    combos = [(op, var) for op in "+-" for var in "xy"]
    true_combos = [c for c in combos if _cancels(e1, e2, *c)]
    false_combos = [c for c in combos if not _cancels(e1, e2, *c)]
    truth = bool(r.randrange(2))
    op, var = r.choice(true_combos if truth else false_combos)
    sign = "＋" if op == "+" else "−"
    S["prompt"] = f"「解 {_cases(*texts, tags=True)} 時，可由①{sign}②消去 {var}」這個說法是否正確？"
    S.update(values=[_yn(truth)], kinds=["choice"], labels=["說法是否正確"], choices=[["是", "否"]])


def _mul_label(label, k):
    return label if k == 1 else f"{label}×{k}"


def _multiplier_claim(S, r):
    for _ in range(1000):
        x0, y0 = _solution(r)
        c = [_nz(r, -6, 6) for _ in range(4)]
        e1, e2 = _through(c[0], c[1], x0, y0), _through(c[2], c[3], x0, y0)
        if _det(e1, e2) == 0 or abs(c[0]) == abs(c[2]) or abs(c[1]) == abs(c[3]):
            continue
        var = r.choice("xy")
        i = 0 if var == "x" else 1
        g = gcd(abs(e1[i]), abs(e2[i]))
        m, n = abs(e2[i]) // g, abs(e1[i]) // g
        op = "-" if (e1[i] > 0) == (e2[i] > 0) else "+"
        assert _cancels(e1, e2, op, var, m, n)
        truth = bool(r.randrange(2))
        if not truth:
            other = "y" if var == "x" else "x"
            options = [(m, n, op, other), (n, m, op, var), (m, n, "+" if op == "-" else "-", var),
                       (m, n, op, other)]
            options = [o for o in options if not _cancels(e1, e2, o[2], o[3], o[0], o[1])]
            if not options:
                continue
            m, n, op, var = r.choice(options)
        assert _cancels(e1, e2, op, var, m, n) == truth
        sign = "＋" if op == "+" else "−"
        S["prompt"] = (f"「解 {_cases(_eq(*e1), _eq(*e2), tags=True)} 時，"
                       f"可由{_mul_label('①', m)}{sign}{_mul_label('②', n)} 消去 {var}」這個說法是否正確？")
        S.update(values=[_yn(truth)], kinds=["choice"], labels=["說法是否正確"], choices=[["是", "否"]])
        return
    raise ValueError("multiplier_claim_unavailable")


# ------------------------------------------------------ comparison of two methods
def _method_comparison(S, r):
    for _ in range(2000):
        x0, y0 = _solution(r, -5, 7)
        b1 = _nz(r, -5, 5)
        p, q = r.randint(2, 5), _nz(r, -6, 6)
        c1, c2 = x0 + b1 * y0, p * x0 + q * y0
        if abs(b1) == 1 or c1 == 0 or c2 == 0 or q - p * b1 == 0:
            continue
        a_err = r.choice((None, "constant", "sign", "rhs_sign"))
        b_err = r.choice((None, "move", "distribute"))
        if a_err is None and b_err is None and r.randrange(3):
            continue
        if a_err is None and b_err is None:
            a_err = r.choice(("constant", "sign", "rhs_sign"))
        # Elimination (小妍): (3) = (1) x p, (4) = (3) - (2)
        l1 = (p, p * b1, c1 if a_err == "constant" else p * c1)
        l2b = l1[1] + q if a_err == "sign" else l1[1] - q
        l2c = l1[2] + c2 if a_err == "rhs_sign" else l1[2] - c2
        # Substitution (小美): x = c1 + s*y, substitute into (2).
        s = b1 if b_err == "move" else -b1
        coef = q + p * s
        const = c2 - c1 if b_err == "distribute" else c2 - p * c1
        if l2b == 0 or coef == 0:
            continue
        break
    else:
        raise ValueError("method_comparison_unavailable")
    elim = [("①×" + str(p) + "，記為③", f"{_lin(l1[0], l1[1])}={l1[2]}"),
            ("③−②", f"{_seq([(l2b, 'y')])}={l2c}"),
            ("解得", f"y={ft(F(l2c, l2b))}")]
    rhs = _seq([(s, "y"), (c1, "")])
    subst = [("由 (1) 式", f"x={rhs}"),
             ("代入 (2) 式", f"{p}({rhs}){'+' if q > 0 else '-'}{_seq([(abs(q), 'y')])}={c2}"),
             ("整理", f"{_seq([(coef, 'y')])}={const}"),
             ("解得", f"y={ft(F(const, coef))}")]
    S["prompt"] = (f"小妍和小美兩人對於「解二元一次聯立方程式 {_cases(_eq(1, b1, c1), _eq(p, q, c2), tags=True)}」"
                   "的算式如下。判斷他們的算式是否正確，並說明你的理由。")
    S["items"] = ([(f"小妍 第{i}行", f"{lab}：{tex(t)}") for i, (lab, t) in enumerate(elim, 1)]
                  + [(f"小美 第{i}行", f"{lab}：{tex(t)}") for i, (lab, t) in enumerate(subst, 1)])
    notes = {
        None: "每一行的運算都正確。",
        "constant": "第 1 行錯誤：把①式乘以 %d 時，等號右邊的常數也要乘以 %d。" % (p, p),
        "sign": "第 2 行錯誤：③−②時，②式的 y 項係數也要變號相減，應得 y 的係數 %d。" % (p * b1 - q),
        "rhs_sign": "第 2 行錯誤：③−②時，等號右邊也要相減，應得 %d。" % (p * c1 - c2),
        "move": "第 1 行錯誤：移項時 y 項要變號，應為 x=%s。" % _seq([(-b1, "y"), (c1, "")]),
        "distribute": "第 3 行錯誤：括號外的 %d 也要乘以括號內的常數，整理後等號右邊應為 %d。" % (p, c2 - p * c1),
    }
    S["ref"] = ["小妍：" + notes[a_err], "小美：" + notes[b_err],
                "判斷方式：逐行檢查每一行是否由前一行正確推得。"]
    S.update(values=[_yn(a_err is None), _yn(b_err is None)], kinds=["choice", "choice"],
             labels=["小妍的算式是否正確", "小美的算式是否正確"], choices=[["是", "否"], ["是", "否"]])


# --------------------------------------------------------------------- the build
def generate(order, seed):
    if order not in ORDERS:
        raise ValueError("unrecognized_source_position")
    r = Random(f"kx1down12:{order}:{seed}")
    S = dict(kinds=[], values=[], choices=None, labels=None, ref=[], prompt="", items=None)
    if order in (1, 2, 24):
        _choice_system(S, r, order)
    elif order == 4:
        _verify_substitution(S, r)
    elif order == 20:
        _modeled_claim(S, r)
    elif order == 21:
        _common_solution_claim(S, r)
    elif order == 22:
        _operation_claim(S, r)
    elif order == 23:
        _multiplier_claim(S, r)
    elif order == 26:
        _method_comparison(S, r)
    else:
        systems = _systems_for(order, r)
        if len(systems) == 1:
            S["prompt"] = "解二元一次聯立方程式。\n" + _cases(*systems[0][0])
        else:
            S["prompt"] = "解下列各二元一次聯立方程式。"
            S["items"] = [(f"({i})", _cases(*s[0])) for i, s in enumerate(systems, 1)]
        values, labels = [], []
        for k, (_, (x0, y0), _) in enumerate(systems, 1):
            tag = f"({k}) " if len(systems) > 1 else ""
            values += [x0, y0]
            labels += [tag + "x", tag + "y"]
        S.update(values=[str(v) for v in values], kinds=["num"] * len(values), labels=labels)
    if not S["values"]:
        raise ValueError("unrecognized_source_position")
    if not S["ref"]:
        S["ref"] = _REF[order]
    return _finish(order, S)


def _finish(order, S):
    parts = [_contract_part(i, kind, label, S["choices"][i - 1] if S["choices"] else None)
             for i, (kind, label) in enumerate(zip(S["kinds"], S["labels"]), 1)]
    answers = {p["key"]: v for p, v in zip(parts, S["values"])}
    stem = "\n".join([S["prompt"]] + [f"{g} {t}" for g, t in S["items"]]).strip() if S["items"] else S["prompt"]
    payload = dict(question_text=stem, question=stem, correct_answer=answers, answer=answers, answer_type="multi_part",
                   presentation_mode="multiple_inputs", component_id=anchor(order), problem_type_id=mastery_for(order),
                   source_kind=stage(order), variation_available=True, handwriting_allowed=True,
                   reference_solution=S["ref"],
                   answer_contract=dict(answer_type="multi_part", checker="multi_part_answer_checker", parts=parts,
                                        presentation_mode="multiple_inputs"))
    if S["items"]:
        payload["stem_structure"] = dict(prompt=S["prompt"],
                                         items=[dict(group_label=g, text=t) for g, t in S["items"]])
    return payload


def build(*, seed, domain_operation, constraints=None):
    seed = SystemRandom().getrandbits(32) if seed is None else seed
    p = generate(OPERATIONS[domain_operation], seed)
    return {"domain_operation": domain_operation, "answer": p["correct_answer"], "givens": {"seed": seed, "source_anchor_id": p["component_id"]}}


def validate(matrix):
    try:
        return build(seed=matrix["givens"]["seed"], domain_operation=matrix["domain_operation"]) == matrix
    except (KeyError, TypeError, ValueError):
        return False


def adapt(matrix, *, domain_operation, **_):
    if matrix.get("domain_operation") != domain_operation or not validate(matrix):
        raise ValueError("wrong_operation")
    return generate(OPERATIONS[domain_operation], matrix["givens"]["seed"])


def reviewed_order(row):
    from core.junior_kangxuan_originals import entry_for_junior_reviewed_row
    if (row.source_curriculum, row.source_volume, row.source_chapter, row.source_section) != SCOPE:
        return None
    try:
        source = json.loads(row.notes or "{}")["question_anchor"]
        order = source["source_order"]
        if (source["publisher"] == "kangxuan" and source["anchor_id"] == anchor(order)
                and row.skill_id == skill_for(order) and entry_for_junior_reviewed_row(row)):
            return order
    except (KeyError, TypeError, ValueError):
        return None
    return None


def resolve_catalog(rows):
    matched = {}
    for row in rows:
        order = reviewed_order(row)
        if order is None or order in matched:
            return {}
        matched[order] = row.id
    if set(matched) != set(ORDERS):
        return {}
    return {anchor(i): dict(textbook_example_id=matched[i], source_anchor_id=anchor(i), skill_id=skill_for(i),
                            operation=f"junior_kx_1down_12_src{i:02}", mastery_type=mastery_for(i), stage=stage(i),
                            worksheet_order=i - 23 if i in ASSESSMENT else None, graded=True)
            for i in sorted(matched)}


from . import workbook_adapter as _workbook_adapter
WORKBOOK_OPERATIONS = dict(_workbook_adapter.BINDINGS)
_legacy_build, _legacy_validate, _legacy_adapt = build, validate, adapt
def build(*,seed,domain_operation,constraints=None):
    if domain_operation in WORKBOOK_OPERATIONS:return _workbook_adapter.build(seed=seed,domain_operation=domain_operation,constraints=constraints)
    return _legacy_build(seed=seed,domain_operation=domain_operation,constraints=constraints)
def validate(matrix):
    if matrix.get("domain_operation") in WORKBOOK_OPERATIONS:return _workbook_adapter.validate(matrix)
    return _legacy_validate(matrix)
def adapt(matrix,*,domain_operation,**kwargs):
    if domain_operation in WORKBOOK_OPERATIONS:return _workbook_adapter.adapt(matrix,domain_operation=domain_operation,**kwargs)
    return _legacy_adapt(matrix,domain_operation=domain_operation,**kwargs)
