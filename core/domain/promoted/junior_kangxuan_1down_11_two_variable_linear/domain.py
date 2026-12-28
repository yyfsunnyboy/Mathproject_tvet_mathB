"""Authored Kangxuan 1-down 1-1 two-variable linear expression/equation variants.

PENDING candidate: nothing here is approved or published.  Source positions are
referenced by their reviewed anchor, never by a scratch id, and no textbook
stem, figure or answer is stored: every number below is drawn from a seeded
generator whose answer is computed by exact rational arithmetic.

Orders 1-2 are prerequisite diagnostics (no Skill, outside mastery); orders
3-32 are the thirty formal parents.
"""
from fractions import Fraction as F
from math import gcd
from random import Random, SystemRandom
import json
from core.junior_kangxuan_23_candidate import frac, ft, tex

DOMAIN_KEY = "junior_high.kangxuan_1down_11_two_variable_linear"
SCOPE = ("junior_high", "數學1下", "1 二元一次聯立方程式", "1-1 二元一次方程式")
SKILLS = tuple("jh_數學1下_" + s for s in ("LinearExpressionInTwoVariables", "LinearEquationInTwoVariables"))
EQUATION_ORDERS = set(range(15, 23)) | {26, 27}
DIAGNOSTICS = (1, 2)
EXAMPLES = dict(zip((4, 7, 9, 11, 13, 15, 17, 19, 21), range(1, 10)))
ASSESSMENT = set(range(28, 33))
TABLE_ORDERS = {6, 20, 28}
_STAGE = {**{i: "prerequisite" for i in DIAGNOSTICS},
          **{i: "basic" for i in (3, 4, 6, 7, 8, 9, 15, 17, 18, 23, 24, 25, 26, 27)},
          **{i: "advanced" for i in (5, 10, 11, 12, 13, 14, 16, 19, 20, 21, 22)},
          **{i: "assessment" for i in ASSESSMENT}}
OPERATIONS = {f"junior_kx_1down_11_src{i:02}": i for i in range(3, 33)}
DIAGNOSTIC_OPERATIONS = {f"junior_kx_1down_11_diag{i:02}": i for i in DIAGNOSTICS}
ALL_OPERATIONS = {**DIAGNOSTIC_OPERATIONS, **OPERATIONS}


def skill_for(order):
    if order not in range(3, 33):
        return None
    return SKILLS[1] if order in EQUATION_ORDERS else SKILLS[0]


def anchor(order):
    if order not in range(1, 33):
        raise ValueError("unrecognized_source_position")
    if order in ASSESSMENT:
        kind, num = "exercise", order - 27
    elif order in EXAMPLES:
        kind, num = "example", EXAMPLES[order]
    else:
        kind, num = "in_class_practice", order - sum(i <= order for i in EXAMPLES)
    return f"junior_high_math_jh_1_down_1-1_{kind}_{num:03}_{order:03}"


def stage(order):
    return _STAGE[order]


def mastery_for(order):
    # Every reviewed source parent is its own problem type; none is merged.
    return f"junior_kx_1down_11_src{order:02}"


# ---------------------------------------------------------------- polynomials
def _p(x=0, y=0, c=0):
    return (F(x), F(y), F(c))


def _add(p, q):
    return tuple(a + b for a, b in zip(p, q))


def _sub(p, q):
    return tuple(a - b for a, b in zip(p, q))


def _mul(p, k):
    return tuple(a * F(k) for a in p)


def _val(p, x, y):
    return p[0] * F(x) + p[1] * F(y) + p[2]


def _term_tex(a, var):
    if not var:
        return ft(a)
    if a == 1:
        return var
    if a == -1:
        return "-" + var
    return ft(a) + var


def _join(parts):
    if not parts:
        return "0"
    out = parts[0]
    for s in parts[1:]:
        out += s if s[0] == "-" else "+" + s
    return out


def ptex(p):
    return _join([_term_tex(a, v) for a, v in zip(p, ("x", "y", "")) if a != 0])


def pplain(p):
    parts = []
    for a, v in zip(p, ("x", "y", "")):
        if a == 0:
            continue
        if v:
            n, d = a.numerator, a.denominator
            body = (v if abs(n) == 1 else f"{abs(n)}{v}") + (f"/{d}" if d != 1 else "")
            parts.append(("-" if n < 0 else "") + body)
        else:
            parts.append(str(a))
    return _join(parts)


def pfrac(p):
    """Canonical plain answer: one reduced fraction over a common denominator."""
    lcm = 1
    for a in p:
        lcm = lcm * a.denominator // gcd(lcm, a.denominator)
    ints = [int(a * lcm) for a in p]
    g = gcd(gcd(abs(ints[0]), abs(ints[1])), gcd(abs(ints[2]), lcm))
    q = _p(*(i // g for i in ints))
    lcm //= g
    return pplain(q) if lcm == 1 else f"({pplain(q)})/{lcm}"


def _nz(r, lo, hi):
    return r.choice([v for v in range(lo, hi + 1) if v])


def _poly(r, x=None, y=None, c=None):
    return _p(_nz(r, *x) if x else 0, _nz(r, *y) if y else 0, _nz(r, *c) if c else 0)


def _num(v):
    v = F(v)
    return str(v.numerator) if v.denominator == 1 else f"{float(v):g}"


def _yn(valid):
    return "是" if valid else "否"


def _seq_tex(terms):
    out = ""
    for i, (a, v) in enumerate(terms):
        body = (str(abs(a)) if (v == "" or abs(a) != 1) else "") + v
        out += ("-" if a < 0 else "+" if i else "") + body
    return out


# --------------------------------------------------------------- part contract
_KIND = {
    "num": ("rational_checker", "numeric_exact", None),
    "choice": ("text_short_checker", "normalized_string", None),
    "eq": ("linear_equation_equivalent_checker", "linear_equation_equivalent", None),
    "weq": ("linear_equation_equivalent_checker", "linear_equation_equivalent", "junior_word_equation"),
    "expr": ("expression_equivalence_checker", "expression_equivalence", None),
    "xexpr": ("expression_equivalence_checker", "expression_equivalence", "expanded"),
    "fexpr": ("expression_equivalence_checker", "expression_equivalence", "kx31_simplified_linear_fraction"),
    "pairs": ("linear_solution_pairs_checker", "distinct_linear_solution_pairs", None),
}


def _contract_part(index, kind, label=None, choices=None, extra=None):
    checker, equivalence, form = _KIND[kind]
    part = dict(key=f"part_{index}", label=label or str(index), checker=checker, checker_key=checker,
                equivalence_type=equivalence)
    if form:
        part["required_form"] = form
    if kind in {"eq", "weq", "expr", "xexpr", "fexpr"}:
        part["input_type"] = "math_expression"
    if choices:
        part.update(input_type="select", choices=list(choices))
    if extra:
        part.update(extra)
    return part


# ------------------------------------------------------------------ the pools
_BUY = (("海報紙", "張", "麥克筆", "枝"), ("筆記本", "本", "原子筆", "枝"), ("蘋果", "顆", "橘子", "顆"),
        ("飯糰", "個", "豆漿", "杯"), ("色紙", "張", "膠水", "瓶"), ("餅乾", "包", "泡芙", "顆"))
_PAIRS_PRICE = ((32, 10), (25, 8), (18, 6), (40, 12), (24, 9), (36, 15))
_DISHES = (("雞肉飯", "肉圓"), ("便當", "飲料"), ("牛肉麵", "滷蛋"), ("水餃", "酸辣湯"))


def _pairs_for_table(r, n):
    ints = list(range(-4, 6))
    fractions = [F(1, 2), F(-1, 2), F(3, 2), F(1, 3), F(-2, 3), F(2, 5), F(-1, 5)]
    for _ in range(200):
        pairs = [(F(r.choice(ints)), F(r.choice(ints))) for _ in range(n)]
        # The last two columns carry exact fractions, as the source tables do.
        for j in range(n - 2, n):
            if r.random() < 0.75 or j == n - 1:
                if r.random() < 0.5:
                    pairs[j] = (r.choice(fractions), pairs[j][1])
                else:
                    pairs[j] = (pairs[j][0], r.choice(fractions))
        if len(set(pairs)) == n and any(v.denominator != 1 for pair in pairs for v in pair):
            return pairs
    raise ValueError("table_pairs_unavailable")


def _value_table(r, n, headline):
    pairs = _pairs_for_table(r, n)
    first = _poly(r, (-5, 5), (-5, 5))
    second = _poly(r, (-4, 4), (-4, 4), (-6, 6))
    exprs = [first, second]
    values = [_val(e, x, y) for e in exprs for x, y in pairs]
    rows = [[tex(ptex(e))] + [""] * n for e in exprs]
    blanks = [dict(row=i, col=j + 1, field_key=f"part_{i * n + j + 1}", input_type="fraction",
                   label=f"第{i + 1}列、第{j + 1}欄") for i in range(2) for j in range(n)]
    table = dict(type="table_fill", headers=["代數式 ｜ (x, y)"] + [tex(f"({ft(x)}, {ft(y)})") for x, y in pairs],
                 rows=rows, blank_cells=blanks, answer_order=[b["field_key"] for b in blanks])
    return table, [str(v) for v in values], headline


def _like(r, nx, ny, nc, signed):
    for _ in range(500):
        lo, hi = (-7, 7) if signed else (1, 8)
        terms = ([(_nz(r, lo, hi), "x") for _ in range(nx)] + [(_nz(r, lo, hi), "y") for _ in range(ny)]
                 + [(_nz(r, lo, hi), "") for _ in range(nc)])
        r.shuffle(terms)
        total = [sum(a for a, v in terms if v == var) for var in ("x", "y", "")]
        if total[0] and total[1] and (not nc or total[2]):
            return _seq_tex(terms), _p(*total)
    raise ValueError("like_terms_unavailable")


def _nonzero_xy(p):
    return p[0] != 0 and p[1] != 0


def _count_solutions(a, b, n, positive):
    low = 1 if positive else 0
    return sum(1 for x in range(low, n // a + 1) if n - a * x >= low * b and (n - a * x) % b == 0)


def generate(order, seed):
    if order not in range(1, 33):
        raise ValueError("unrecognized_source_position")
    r = Random(f"kx1down11:{order}:{seed}")
    S = dict(kinds=[], values=[], choices=None, labels=None, ref=[], prompt="", items=None, table=None,
             presentation="multiple_inputs", extra=None)

    def setv(values, kinds, labels=None, choices=None, ref=None):
        S.update(values=[str(v) for v in values], kinds=list(kinds), labels=labels, choices=choices)
        if ref is not None:
            S["ref"] = ref

    def items(prompt, rows):
        S["prompt"] = prompt
        S["items"] = [(f"({i})", t) for i, t in enumerate(rows, 1)]

    X, Y = tex("x"), tex("y")
    if order == 1:
        a = r.randint(2, 6)
        days = r.randint(5, 12)
        h = r.randint(140, 175)
        d = r.randint(6, 25)
        total = 2 * h - d
        items("依題意列出一元一次方程式（不必求解）。",
              [f"小安一天看 {a} 本故事書，{X} 天可看完 {a * days} 本：",
               f"小華的身高為 {Y} 公分，小宇比小華矮 {d} 公分，兩人的身高和為 {total} 公分："])
        setv([f"{a}x={a * days}", f"y+(y-{d})={total}"], ["weq", "weq"], ["(1)", "(2)"],
             ref=["(1) 每天看的本數乘以天數等於總本數。", "(2) 小宇的身高是 y 減去差距，兩人相加等於身高和。"])
    elif order == 2:
        while True:
            p, s, q, rr = r.randint(2, 5), r.randint(1, 4), r.randint(1, 6), r.randint(1, 6)
            root1 = F(rr - q, p + s)
            if root1.denominator != 1:
                break
        w = r.randint(2, 4)
        root2 = r.randint(-5, 6)
        u, v = r.randint(1, 6), r.randint(1, 6)
        t = (1 - w) * root2 + u + v
        left = f"{p}x+{q}={rr}-" + ("x" if s == 1 else f"{s}x")
        items("解下列各一元一次方程式（填入 x 的值）。",
              [tex(left), tex(f"(x+{u})+({v}-{w}x)={t}")])
        setv([root1, root2], ["num", "num"], ["(1) x", "(2) x"],
             ref=["移項後合併同類項再除以 x 的係數，代回原式驗算。"])
    elif order == 3:
        A, ua, B, ub = r.choice(_BUY)
        a, b, c, d = r.sample(range(2, 10), 4)
        items(f"甲、乙兩班各買了一些{A}與{B}，已知{A} 1 {ua} {X} 元，{B} 1 {ub} {Y} 元，則（以 x、y 表示）：",
              [f"甲班買了 {a} {ua}{A}、{b} {ub}{B}，共花了多少元？", f"乙班買了 {c} {ua}{A}、{d} {ub}{B}，共花了多少元？"])
        setv([pplain(_p(a, b)), pplain(_p(c, d))], ["expr", "expr"], ["(1) 共花（元）", "(2) 共花（元）"],
             ref=["總價等於各物單價乘以數量後相加。"])
    elif order == 4:
        c1, c2 = r.choice([(50, 10), (10, 5), (5, 1), (50, 5), (10, 1)])
        total = r.choice(range(200, 1001, 50))
        S["prompt"] = (f"小安身上原有 {c1} 元及 {c2} 元硬幣共 {total} 元，吃午餐用了 {X} 個 {c1} 元硬幣，"
                       f"買文具花掉 {Y} 個 {c2} 元硬幣，那麼小安身上還有多少錢？（以 x、y 列式）")
        setv([pplain(_p(-c1, -c2, total))], ["expr"], ["剩下（元）"], ref=["原有金額減去花掉的硬幣金額。"])
    elif order == 5:
        A, ua, B, ub = r.choice(_BUY)
        a, b = r.randint(2, 5), r.randint(2, 6)
        pay = r.choice((300, 400, 500, 600))
        S["prompt"] = (f"阿明在店裡買了 {a} {ua}{A}與 {b} {ub}{B}。已知{A} 1 {ua} {X} 元，{B} 1 {ub} {Y} 元，"
                       f"若阿明付給老闆 {pay} 元後，老闆還要找錢，則老闆應找給阿明多少元？（以 x、y 列式）")
        setv([pplain(_p(-a, -b, pay))], ["expr"], ["找錢（元）"], ref=["找錢等於付出的錢減去總價。"])
    elif order in (6, 28):
        n = 4 if order == 6 else 3
        table, values, _ = _value_table(r, n, None)
        S["prompt"] = "在下表空格中，填入各二元一次式的值（把每欄的 x、y 值代入各列的式子）。"
        S["table"], S["presentation"] = table, "table_fill"
        setv(values, ["num"] * len(values), [b["label"] for b in table["blank_cells"]],
             ref=["逐欄代入 x、y；遇到負數或分數時先加括號再計算。"])
    elif order in (7, 8):
        e1, v1 = _like(r, 2, 2, 0, False)
        e2, v2 = _like(r, 2, 2, 2, True)
        items("化簡下列各式。", [tex(e1), tex(e2)])
        setv([pplain(v1), pplain(v2)], ["xexpr", "xexpr"], ["(1)", "(2)"], ref=["x 項、y 項與常數項分別合併。"])
    elif order == 9:
        while True:
            p1 = _poly(r, (-13, 13), (-6, 6))
            p2 = _poly(r, (-13, 13), (-6, 6))
            p3 = _poly(r, (-4, 4), (-7, 7), (-6, 6))
            p4 = _poly(r, (-4, 4), (-7, 7), (-6, 6))
            v1, v2 = _add(p1, p2), _sub(p3, p4)
            if _nonzero_xy(v1) and _nonzero_xy(v2) and v2[2] != 0:
                break
        items("化簡下列各式。", [tex(f"({ptex(p1)})+({ptex(p2)})"), tex(f"({ptex(p3)})-({ptex(p4)})")])
        setv([pplain(v1), pplain(v2)], ["xexpr", "xexpr"], ["(1)", "(2)"],
             ref=["加號前的括號直接去掉；減號後的括號內每一項都要變號。"])
    elif order == 10:
        while True:
            p1 = _poly(r, (-9, 9), (-9, 9))
            p2 = _poly(r, (-9, 9), (-9, 9))
            p3 = _poly(r, (-9, 9), (-9, 9), (-9, 9))
            p4 = _poly(r, (-9, 9), (-9, 9), (-9, 9))
            v1, v2 = _add(p1, p2), _sub(p3, p4)
            if _nonzero_xy(v1) and _nonzero_xy(v2) and v2[2] != 0:
                break

        def cells(p):
            return [(_term_tex(a, v) if i == 0 or a < 0 else "+" + _term_tex(a, v)) for i, (a, v) in
                    enumerate(zip(p, ("x", "y", "")))]
        top, bottom = cells(p3), cells(p4)
        vertical = (r"\begin{array}{rrrr} & " + " & ".join(top) + r" \\ -( & " + " & ".join(bottom[:2]) + " & "
                    + bottom[2] + r") \\ \hline \end{array}")
        items("化簡下列各式（(1) 橫式相加；(2) 直式相減，上下對齊同類項）。", [tex(f"({ptex(p1)})+({ptex(p2)})"), tex(vertical)])
        setv([pplain(v1), pplain(v2)], ["xexpr", "xexpr"], ["(1)", "(2)"],
             ref=["直式相減時，下列整列變號後再逐行加總。"])
    elif order == 11:
        while True:
            k = r.randint(2, 4)
            p1 = _poly(r, (1, 5), (1, 6), (-6, 6))
            a, b = r.randint(2, 6), r.randint(2, 4)
            q1, q2 = _poly(r, (1, 4), (-4, -1)), _poly(r, (2, 7), (-5, 5), (-6, 6))
            m, t, u, v = r.randint(2, 7), r.randint(2, 3), r.randint(3, 8), r.randint(2, 7)
            v1 = _mul(p1, k)
            v2 = _sub(_mul(q1, a), _mul(q2, b))
            v3 = _p(t * (u - v), -1 - t, m)
            if u != v and _nonzero_xy(v2) and v3[0] != 0 and v1[2] != 0:
                break
        items("化簡下列各式。",
              [tex(f"{k}({ptex(p1)})"), tex(f"{a}({ptex(q1)})-{b}({ptex(q2)})"),
               tex(f"{m}-y+{t}[{u}x-({v}x+y)]")])
        setv([pplain(v1), pplain(v2), pplain(v3)], ["xexpr"] * 3, ["(1)", "(2)", "(3)"],
             ref=["先由內層括號往外去括號，再分配係數並合併同類項。"])
    elif order == 12:
        while True:
            a, b = r.randint(2, 6), r.randint(2, 5)
            q1 = _poly(r, (2, 7), (-6, -1))
            q2 = _poly(r, (-6, -1), (1, 1), (1, 9))
            k, t, u, v, w = r.randint(2, 9), r.randint(2, 4), r.randint(2, 4), r.randint(2, 5), r.randint(2, 9)
            v1 = _sub(_mul(q1, a), _mul(q2, b))
            inner = _p(v, u - 1, -w)
            v2 = _p(1 - t * v, -t * (u - 1), -k + t * w)
            if _nonzero_xy(v1) and _nonzero_xy(v2) and v1[2] != 0 and v2[2] != 0:
                break
        items("化簡下列各式。",
              [tex(f"{a}({ptex(q1)})-{b}({ptex(q2)})"),
               tex(f"x-{k}-{t}[{u}y+({ptex(_p(v, -1, -w))})]")])
        setv([pplain(v1), pplain(v2)], ["xexpr", "xexpr"], ["(1)", "(2)"],
             ref=["兩種括號都要去：內層、外層各自分配係數。"])
    elif order in (13, 14):
        for _ in range(500):
            m, n = r.choice(((2, 3), (3, 2), (2, 3), (4, 3), (3, 4), (2, 5)))
            if order == 13:
                p, q = m * _nz(r, -3, 3), _nz(r, -5, 5)
                rr, s = n * _nz(r, -3, 3), _nz(r, -5, 5)
                v1 = _p(F(p, m), F(rr, n), F(q, m) + F(s, n))
                text1 = f"{frac(1, m)}({ptex(_p(p, 0, q))})+{frac(1, n)}({ptex(_p(0, rr, s))})"
                a, b, c, d, e, f = (_nz(r, 1, 5), _nz(r, -5, 5), _nz(r, -6, 6), _nz(r, 1, 5), _nz(r, -5, 5), _nz(r, -6, 6))
                mm, nn = r.choice(((3, 2), (2, 3), (4, 3), (3, 4), (5, 3), (3, 5)))
                A, B = _p(a, b, c), _p(d, e, f)
                v2 = _sub(_mul(A, F(1, mm)), _mul(B, F(1, nn)))
                text2 = f"{frac(ptex(A), mm)}-{frac(ptex(B), nn)}"
            else:
                a, c = _nz(r, -5, 5), _nz(r, -5, 5)
                b, d = m * _nz(r, -3, 3), n * _nz(r, -4, 4)
                v1 = _p(F(a, m) - F(c, n), F(b, m) - F(d, n), 0)
                text1 = f"{frac(1, m)}({ptex(_p(a, b))})-{frac(1, n)}({ptex(_p(c, d))})"
                mm, nn = r.choice(((3, 5), (5, 3), (2, 3), (3, 4), (4, 5)))
                A, B = _p(_nz(r, 1, 4), _nz(r, -5, 5), _nz(r, -3, 3)), _p(_nz(r, -4, 4), _nz(r, -5, 5), 0)
                v2 = _add(_mul(A, F(1, mm)), _mul(B, F(1, nn)))
                text2 = f"{frac(ptex(A), mm)}+{frac(ptex(B), nn)}"
            if (v1[0] != 0 and v1[1] != 0 and v2[0] != 0 and v2[1] != 0
                    and any(x.denominator != 1 for x in v1 + v2)):
                break
        else:
            raise ValueError("fraction_expression_unavailable")
        items("化簡下列各式。", [tex(text1), tex(text2)])
        setv([pfrac(v1), pfrac(v2)], ["fexpr", "fexpr"], ["(1)", "(2)"],
             ref=["分數乘括號先分配；兩個分式相加減要先通分，再合併同類項。"])
    elif order == 15:
        A, B = r.choice((("鋁罐", "寶特瓶"), ("舊報紙", "紙箱"), ("玻璃瓶", "鐵罐")))
        pa, pb = r.choice(_PAIRS_PRICE)
        x0, y0 = r.randint(2, 6), r.randint(2, 6)
        total = x0 + y0
        money = pa * x0 + pb * y0
        items(f"已知{A}每公斤回收價為 {pa} 元，{B}每公斤回收價為 {pb} 元，若回收{A} {X} 公斤、{B} {Y} 公斤，"
              "則依題意列出二元一次方程式。",
              [f"{A}與{B}的回收量共 {total} 公斤。", f"{A}與{B}的回收價總計為 {money} 元。"])
        setv([f"x+y={total}", f"{pa}x+{pb}y={money}"], ["eq", "eq"], ["(1)", "(2)"],
             ref=["(1) 兩種回收量相加。 (2) 單價乘回收量後相加。"])
    elif order == 16:
        A, B = r.choice(_DISHES)
        x0, y0 = r.choice(range(40, 101, 5)), r.choice(range(20, 71, 5))
        a1, b1 = r.randint(3, 6), r.randint(3, 6)
        a2, b2 = r.randint(1, a1 - 1), r.randint(1, b1 - 1)
        total1 = a1 * x0 + b1 * y0
        diff = (a1 - a2) * x0 + (b1 - b2) * y0
        items(f"若{A}一份 {X} 元、{B}一份 {Y} 元，則依題意列出二元一次方程式。",
              [f"媽媽買了 {a1} 份{A}和 {b1} 份{B}，共花 {total1} 元：",
               f"承(1)，阿姨買了 {a2} 份{A}和 {b2} 份{B}，比媽媽少付 {diff} 元："])
        setv([f"{a1}x+{b1}y={total1}", f"{a2}x+{b2}y={total1 - diff}"], ["eq", "eq"], ["(1)", "(2)"],
             ref=["(2) 阿姨付的錢等於媽媽付的錢減去差額。"])
    elif order in (17, 18):
        for _ in range(500):
            p, q = (r.choice((2, 3, 4, 5)), -r.choice((3, 4, 5, 6))) if order == 17 else (1, r.choice((4, 5, 6, 7)))
            x1, y1 = _nz(r, -5, 5), _nz(r, -5, 5)
            c = p * x1 + q * y1
            truth = [bool(r.randrange(2)), bool(r.randrange(2))]
            shown1 = (F(x1), F(y1) if truth[0] else F(y1) + r.choice((-1, 1)))
            xs = [v for v in range(-4, 5) if v and v != x1]
            r.shuffle(xs)
            x2 = next((v for v in xs if (F(c - p * v, q)).denominator != 1), None)
            if x2 is None:
                continue
            y2 = F(c - p * x2, q)
            shown2 = (F(x2), y2 if truth[1] else y2 + F(r.choice((-1, 1)), abs(q)))
            break
        else:
            raise ValueError("verify_pairs_unavailable")
        eq = f"{ptex(_p(p, q))}={c}"
        pair_text = [tex(f"x={ft(a)}") + "、" + tex(f"y={ft(b)}") for a, b in (shown1, shown2)]
        items(f"判斷下列各組數是否為二元一次方程式 {tex(eq)} 的解。", pair_text)
        setv([_yn(p * shown1[0] + q * shown1[1] == c), _yn(p * shown2[0] + q * shown2[1] == c)],
             ["choice", "choice"], ["(1)", "(2)"], choices=[["是", "否"]] * 2,
             ref=["把 x、y 代入左式，算出的值與右式相等才是解。"])
    elif order == 19:
        for _ in range(500):
            a, b, c = r.randint(2, 5), r.choice((1, 1, 2, 3)), r.randint(4, 14)
            sols = [(F(x), F(c - a * x, b)) for x in range(-3, 9) if (c - a * x) % b == 0]
            if len(sols) >= 4:
                break
        else:
            raise ValueError("solution_pairs_unavailable")
        sample = ", ".join(f"({_num(x)},{_num(y)})" for x, y in sols[:4])
        S["prompt"] = f"找出二元一次方程式 {tex(ptex(_p(a, b)) + '=' + str(c))} 的四組不同的解（以 (x, y) 表示，各組之間用逗號分隔）。"
        setv([sample], ["pairs"], ["四組解 (x, y)"], ref=["任選 x 代入求 y（或任選 y 求 x），四組不同且滿足方程式即可；參考答案只是其中一種。"])
        S["extra"] = [dict(equation=dict(a=a, b=b, c=c), count=4)]
    elif order == 20:
        for _ in range(500):
            a, c = r.randint(2, 4), r.randint(5, 12)
            known_x = sorted(r.sample(range(4), 2))
            cols, values = [], []
            xs = r.sample([F(v) for v in (-2, -1, 0, 1, 2, 3)] + [F(1, 2), F(3, 2)], 2)
            ys = r.sample([F(v) for v in (-3, -1, 1, 2, 3, 4, 5, 6)], 2)
            xs_iter, ys_iter = iter(xs), iter(ys)
            for j in range(4):
                if j in known_x:
                    x = next(xs_iter)
                    cols.append(("x", x))
                    values.append(F(c) - a * x)
                else:
                    y = next(ys_iter)
                    cols.append(("y", y))
                    values.append((F(c) - y) / a)
            if any(v.denominator != 1 for v in values):
                break
        else:
            raise ValueError("solution_table_unavailable")
        row_x = ["x"] + [tex(ft(v)) if k == "x" else "" for k, v in cols]
        row_y = ["y"] + [tex(ft(v)) if k == "y" else "" for k, v in cols]
        blanks = [dict(row=1 if k == "x" else 0, col=j + 1, field_key=f"part_{j + 1}", input_type="fraction",
                       label=f"第{j + 1}組的{'y' if k == 'x' else 'x'}") for j, (k, _) in enumerate(cols)]
        S["table"] = dict(type="table_fill", headers=["", "第1組", "第2組", "第3組", "第4組"], rows=[row_x, row_y],
                          blank_cells=blanks, answer_order=[b["field_key"] for b in blanks])
        S["presentation"] = "table_fill"
        S["prompt"] = f"在下表的空格中填入適當的數，使配對的 x、y 值都是二元一次方程式 {tex(ptex(_p(a, 1)) + '=' + str(c))} 的解。"
        setv(values, ["num"] * 4, [b["label"] for b in blanks], ref=["已知一個未知數，代入方程式求另一個。"])
    elif order in (21, 22):
        for _ in range(2000):
            if order == 21:
                pa, pb, n = r.randint(2, 9), r.randint(2, 9), r.randint(20, 90)
                if pa == pb:
                    continue
                positive = False
            else:
                pa, pb, n = r.choice((10, 20, 30, 40)), r.choice((50, 60, 70, 80)), 10 * r.randint(15, 50)
                positive = True
            count = _count_solutions(pa, pb, n, positive)
            if 2 <= count <= 6:
                break
        else:
            raise ValueError("solution_count_unavailable")
        if order == 21:
            A, B, u = r.choice((("彈珠糖", "牛奶糖", "顆"), ("原子筆", "鉛筆", "枝"), ("貼紙", "書籤", "張")))
            S["prompt"] = (f"小盈想買{A}及{B}兩種商品，已知{A} 1 {u} {pa} 元、{B} 1 {u} {pb} 元，"
                           f"若他共消費了 {n} 元，且商品可只買一種，則他有幾種可能的買法？")
        else:
            A, B, u = r.choice((("明信片", "書籤", "張"), ("紀念章", "鑰匙圈", "個"), ("貼紙", "卡片", "張")))
            S["prompt"] = (f"小妍在商店裡看到{A}一{u} {pa} 元、{B}一{u} {pb} 元，共花了 {n} 元買這兩種商品，"
                           "且每一種至少買一個，那麼有幾種可能的買法？")
        setv([count], ["num"], ["買法數"], ref=["列出 ax+by=總價 的所有符合條件的整數解並計數。"])
    elif order in (23, 24, 25, 26, 27):
        valid = bool(r.randrange(2))
        if order == 23:
            A, ua, B, ub = r.choice(_BUY)
            a, b = r.sample(range(2, 8), 2)
            shown = _p(a, b) if valid else _p(b, a)
            S["prompt"] = (f"「若{A}每{ua} {X} 元、{B}每{ub} {Y} 元，則小澄買 {a} {ua}{A}與 {b} {ub}{B}，"
                           f"共花了 {tex(ptex(shown))} 元」這個說法是否正確？")
        elif order == 24:
            a, b, c = _nz(r, 2, 6), _nz(r, 2, 6), _nz(r, -6, 6)
            x0, y0 = _nz(r, -3, 4), _nz(r, -3, 4)
            truth = a * x0 - b * y0 + c
            shown = truth if valid else truth + r.choice((-1, 1)) * r.randint(1, 4)
            S["prompt"] = f"「當 x={x0}、y={y0} 時，{tex(ptex(_p(a, -b, c)))} 的值為 {shown}」這個說法是否正確？"
        elif order == 25:
            while True:
                a, b, c0, k = r.randint(2, 6), r.randint(2, 6), r.randint(1, 4), r.randint(1, 6)
                right = _p(a + c0, b, k)
                wrong = r.choice((_p(a + c0, b + k, 0), _p(a + c0, b, 0), _p(a + c0 + b, 0, k)))
                if right != wrong:
                    break
            terms = [(a, "x"), (b, "y"), (c0, "x"), (k, "")]
            r.shuffle(terms)
            S["prompt"] = f"「{tex(_seq_tex(terms))} 化簡的結果為 {tex(ptex(right if valid else wrong))}」這個說法是否正確？"
        elif order == 26:
            a, b, c = r.randint(2, 9), r.randint(2, 9), r.randint(20, 60)
            if valid:
                text = f"(x+{a})+(y+{b})={c}"
            else:
                text = r.choice((f"(x+{a})(y+{b})={c}", f"(x+{a})+(x+{b})={c}", f"(x+{a})+(y+{b})"))
            S["prompt"] = f"「{tex(text)} 為二元一次方程式」這個說法是否正確？"
        else:
            a, b, x0, y0 = r.randint(2, 6), r.randint(2, 6), _nz(r, -4, 4), _nz(r, -4, 4)
            c = a * x0 + b * y0
            shown = c if valid else c + r.choice((-1, 1)) * r.randint(1, 5)
            S["prompt"] = (f"「x={x0}、y={y0} 為二元一次方程式 {tex(ptex(_p(a, b, -shown)) + '=0')} 的解」"
                           "這個說法是否正確？")
        setv([_yn(valid)], ["choice"], ["是否正確"], choices=[["是", "否"]],
             ref=["逐項檢查敘述中的係數、代入值或化簡結果。"])
    elif order == 29:
        while True:
            p1, p2 = _poly(r, (1, 5), (-9, 9), (-9, 9)), _poly(r, (-5, 5), (-9, 9), (-9, 9))
            a, b, pp, qq, cc, dd, e0 = (r.randint(2, 5), r.randint(2, 5), _nz(r, 1, 5), _nz(r, 1, 5),
                                        _nz(r, 1, 6), _nz(r, 1, 5), _nz(r, 1, 3))
            m = r.choice((2, 3, 4))
            q1 = _poly(r, (1, 3), (1, 3), (-3, 3))
            q2 = _poly(r, (1, 5), (-5, -1), (1, 9))
            tt = r.randint(2, 6)
            mm, nn = r.choice(((4, 5), (5, 4), (3, 5), (5, 3), (3, 4), (4, 3)))
            A, B = _p(_nz(r, 1, 5), _nz(r, -5, 5), _nz(r, -6, 6)), _p(_nz(r, 1, 5), _nz(r, -5, 5), _nz(r, -6, 6))
            v1 = _add(p1, p2)
            v2 = _p(a * pp - b * cc, -a * qq + b * dd, -b * e0)
            v3 = _sub(_mul(_mul(q1, m), F(1, m)), _mul(q2, tt))
            v4 = _sub(_mul(A, F(1, mm)), _mul(B, F(1, nn)))
            if (_nonzero_xy(v1) and _nonzero_xy(v2) and _nonzero_xy(v3) and _nonzero_xy(v4)
                    and v3[2].denominator == 1 and v4[0] != 0 and v4[1] != 0 and v4[2] != 0):
                break
        inner = _mul(q1, m)
        items("化簡下列各式。",
              [tex(f"{ptex(p1)}+({ptex(p2)})"),
               tex(f"{a}({ptex(_p(pp, -qq))})-{b}[{cc}x-({dd}y-{e0})]"),
               tex(f"{frac(1, m)}({ptex(inner)})-{tt}({ptex(q2)})"),
               tex(f"{frac(ptex(A), mm)}-{frac(ptex(B), nn)}")])
        setv([pplain(v1), pplain(v2), pplain(v3), pfrac(v4)], ["xexpr", "xexpr", "xexpr", "fexpr"],
             ["(1)", "(2)", "(3)", "(4)"], ref=["去括號、分配係數、通分後合併同類項。"])
    elif order == 30:
        for _ in range(500):
            L = _p(_nz(r, 3, 9), _nz(r, -5, -1), -r.randint(10, 30))
            W = _p(_nz(r, -4, -1), _nz(r, 5, 12), r.randint(8, 25))
            end = r.choice((15, 20, 25, 30))
            value = _add(_mul(_add(L, W), 2), _p(0, 0, 2 * end))
            if _nonzero_xy(value):
                break
        S["prompt"] = (f"學校有一塊長方形的花圃，長為 ({tex(ptex(L))}) 公分、寬為 ({tex(ptex(W))}) 公分。"
                       f"老師要小雪用一條繩子將花圃四周圍起來，若繩子兩端各預留 {end} 公分用來打結，則小雪要準備多長的繩子？")
        setv([pplain(value)], ["xexpr"], ["繩長（公分）"], ref=["繩長 = 長方形周長 + 兩端預留的長度。"])
    elif order == 31:
        want = bool(r.randrange(2))
        # Pick from feasible combinations instead of repeatedly sampling an
        # impossible target after the servings have already been fixed.
        for _ in range(100):
            s1, s2, s3, s4, s5, s6 = (r.choice((2, 3, 4, 5)), r.choice((3, 4, 5)), r.choice((F(1), F(3, 2), F(2))),
                                      r.choice((3, 4)), r.choice((2, 3)), r.choice((3, 4, 5)))
            c2, c4, c5, c6 = r.choice((55, 75, 100)), r.choice((25, 40)), r.choice((60, 70)), r.choice((45, 50))
            base = s2 * c2 + s4 * c4 + s5 * c5 + s6 * c6
            feasible = [(x, y, threshold, s1*x+s3*y+base)
                        for x in range(180, 281, 10) for y in range(120, 201, 10)
                        for threshold in (1800, 2000, 2200)
                        if ((s1*x+s3*y+base >= threshold) == want
                            and 20 <= abs(s1*x+s3*y+base-threshold) <= 200)]
            if feasible:
                x0, y0, target, total = r.choice(feasible)
                break
        else:
            raise ValueError("nutrition_totals_unavailable")
        names = ("全榖雜糧類", "豆魚蛋肉類", "乳品類", "蔬菜類", "水果類", "油脂與堅果種子類")
        servings = (s1, s2, s3, s4, s5, s6)
        kcal = (X, str(c2), Y, str(c4), str(c5), str(c6))
        S["table"] = dict(interaction_mode="readonly", headers=["食物類別", "建議份數", "一份的熱量（大卡）"],
                          rows=[[n, _num(s), k] for n, s, k in zip(names, servings, kcal)])
        items("下表是每日飲食的建議份數與各類食物一份的熱量，試回答下列問題。",
              ["某人今日依照表中的建議份數攝取，則共攝取多少大卡的熱量？（以 x、y 列式）",
               f"承(1)，已知全榖雜糧類一份 {x0} 大卡、乳品類一份 {y0} 大卡，試問他今日是否達到每日需攝取的 {target} 大卡熱量？"])
        setv([pplain(_p(s1, s3, base)), _yn(total >= target)], ["fexpr", "choice"], ["(1) 熱量（大卡）", "(2) 是否達到"],
             choices=[[], ["是", "否"]], ref=["熱量 = 各類份數乘每份熱量後相加；再與目標熱量比較。"])
    elif order == 32:
        for _ in range(2000):
            m, n = r.choice(((3, 4), (4, 3), (2, 3), (3, 2), (3, 5), (5, 3), (4, 5), (2, 5)))
            A, B = _p(_nz(r, 1, 5), _nz(r, -5, 5), _nz(r, -6, 6)), _p(_nz(r, 1, 5), _nz(r, -5, 5), _nz(r, -6, 6))
            good = _sub(_mul(A, n), _mul(B, m))
            kind = r.choice(("distribute", "multiplier"))
            if kind == "distribute":
                bad = _add(_sub(_mul(A, n), _mul(_p(B[0], B[1]), m)), _p(0, 0, m * B[2]))
                bad_numbers, bad_line = (n, m), 3
            else:
                bad = _sub(_mul(A, m), _mul(B, n))
                bad_numbers, bad_line = (m, n), 1
            mn = m * n
            reduced = gcd(gcd(abs(int(good[0])), abs(int(good[1]))), gcd(abs(int(good[2])), mn)) == 1
            if reduced and bad != good and _nonzero_xy(good):
                break
        else:
            raise ValueError("comparison_working_unavailable")

        def lines(mult, numerator):
            u, v = mult
            return [f"{frac(f'{u}({ptex(A)})', mn)}-{frac(f'{v}({ptex(B)})', mn)}",
                    frac(f"{u}({ptex(A)})-{v}({ptex(B)})", mn), frac(ptex(numerator), mn)]
        good_lines, bad_lines = lines((n, m), good), lines(bad_numbers, bad)
        first_wrong = r.choice((True, False))
        pair = [("甲", bad_lines if first_wrong else good_lines), ("乙", good_lines if first_wrong else bad_lines)]
        S["prompt"] = (f"以下是甲、乙兩位同學化簡 {tex(frac(ptex(A), m) + '-' + frac(ptex(B), n))} 的過程。"
                       "判斷他們的解法是否正確；若不正確，請標出開始發生錯誤的那一行，並寫出正確的化簡結果。")
        S["items"] = [(f"{who}第{i}行", tex(line)) for who, ls in pair for i, line in enumerate(ls, 1)]
        setv([_yn(not first_wrong), _yn(first_wrong), str(bad_line), pfrac(_p(*(x / mn for x in good)))],
             ["choice", "choice", "choice", "fexpr"],
             ["甲的解法是否正確", "乙的解法是否正確", "不正確的解法，第一個錯誤在第幾行", "正確的化簡結果"],
             choices=[["是", "否"], ["是", "否"], ["1", "2", "3"], []],
             ref=["通分時兩個分子要分別乘上對方的分母；減去整個括號時，括號內每一項都要變號。"])
    if not S["values"]:
        raise ValueError("unrecognized_source_position")
    return _finish(order, S)


def _finish(order, S):
    values, kinds = S["values"], S["kinds"]
    labels = S["labels"] or [str(i) for i in range(1, len(values) + 1)]
    parts = []
    for i, (kind, label) in enumerate(zip(kinds, labels), 1):
        choices = S["choices"][i - 1] if S["choices"] else None
        extra = S["extra"][i - 1] if S["extra"] else None
        parts.append(_contract_part(i, kind, label, choices, extra))
    answers = {p["key"]: v for p, v in zip(parts, values)}
    if S["items"]:
        stem = "\n".join([S["prompt"]] + [f"{g} {t}" for g, t in S["items"]]).strip()
    else:
        stem = S["prompt"]
    payload = dict(question_text=stem, question=stem, correct_answer=answers, answer=answers, answer_type="multi_part",
                   presentation_mode=S["presentation"], component_id=anchor(order),
                   problem_type_id=(f"junior_kx_1down_11_diag{order:02}" if order in DIAGNOSTICS
                                    else mastery_for(order)),
                   source_kind=stage(order), variation_available=True,
                   handwriting_allowed=True, reference_solution=S["ref"],
                   answer_contract=dict(answer_type="multi_part", checker="multi_part_answer_checker", parts=parts,
                                        presentation_mode=S["presentation"]))
    if S["items"]:
        payload["stem_structure"] = dict(prompt=S["prompt"],
                                         items=[dict(group_label=g, text=t) for g, t in S["items"]])
    if S["table"]:
        payload["table_data"] = S["table"]
    return payload


def build(*, seed, domain_operation, constraints=None):
    seed = SystemRandom().getrandbits(32) if seed is None else seed
    p = generate(ALL_OPERATIONS[domain_operation], seed)
    return {"domain_operation": domain_operation, "answer": p["correct_answer"], "givens": {"seed": seed, "source_anchor_id": p["component_id"]}}


def validate(matrix):
    try:
        return build(seed=matrix["givens"]["seed"], domain_operation=matrix["domain_operation"]) == matrix
    except (KeyError, TypeError, ValueError):
        return False


def adapt(matrix, *, domain_operation, **_):
    if matrix.get("domain_operation") != domain_operation or not validate(matrix):
        raise ValueError("wrong_operation")
    return generate(ALL_OPERATIONS[domain_operation], matrix["givens"]["seed"])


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
    if set(matched) != set(range(3, 33)):
        return {}
    return {anchor(i): dict(textbook_example_id=matched[i], source_anchor_id=anchor(i), skill_id=skill_for(i),
                            operation=f"junior_kx_1down_11_src{i:02}", mastery_type=mastery_for(i), stage=stage(i),
                            worksheet_order=i - 27 if i in ASSESSMENT else None, graded=True)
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
