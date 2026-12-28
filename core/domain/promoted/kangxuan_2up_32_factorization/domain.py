# -*- coding: utf-8 -*-
"""MathB 國二上 3-2 利用十字交乘法做因式分解 -- 19 個原創隨機題型 (stdlib only, 無網路)。

公開 API:
    SCOPE, SKILLS, OPERATIONS
    generate(order, seed) / anchor(order) / skill_for(order) / stage(order)
    build(*, seed, domain_operation, constraints=None) -> envelope
    validate(envelope) -> True (不合法時 raise ValueError)
    adapt(matrix, *, domain_operation) -> 完整題目 dict
    student_view(problem) -> 不含答案/seed/解答的學生端內容
    grade(problem, response) -> {"correct", "parts", "reference_solution"}
"""
from __future__ import annotations

import copy
import json
import random
import re
from fractions import Fraction
from math import gcd, isqrt

SCOPE = ("junior_high", "數學2上", "3 因式分解", "3-2 利用十字交乘法做因式分解")
DOMAIN_KEY = "junior_high.kangxuan_2up_32_factorization"

_S1 = "jh_數學2上_FactoringQuadraticsWithLeadingCoefficientOne"
_S2 = "jh_數學2上_FactoringQuadraticsWithLeadingCoefficientNotOne"
_S3 = "jh_數學2上_ComprehensiveApplications_v3"
SKILLS = (_S1, _S2, _S3)

# order, skill, anchor tail, source_kind, stage, assessment_position, field modes
# F=factorized_expression, Y=yes_no, N=number
_ROWS = (
    (1, _S1, "example_001_001", "textbook_example", "basic", None, "FF"),
    (2, _S1, "in_class_practice_001_002", "in_class_practice", "advanced", None, "FF"),
    (3, _S1, "example_002_003", "textbook_example", "basic", None, "FF"),
    (4, _S1, "in_class_practice_002_004", "in_class_practice", "advanced", None, "FF"),
    (5, _S2, "example_003_005", "textbook_example", "basic", None, "FF"),
    (6, _S2, "in_class_practice_003_006", "in_class_practice", "advanced", None, "FF"),
    (7, _S2, "example_004_007", "textbook_example", "basic", None, "FF"),
    (8, _S2, "in_class_practice_004_008", "in_class_practice", "advanced", None, "FF"),
    (9, _S3, "example_005_009", "textbook_example", "basic", None, "F"),
    (10, _S3, "in_class_practice_005_010", "in_class_practice", "advanced", None, "FF"),
    (11, _S3, "example_006_011", "textbook_example", "basic", None, "F"),
    (12, _S3, "in_class_practice_006_012", "in_class_practice", "advanced", None, "FF"),
    (13, _S1, "in_class_practice_007_013", "concept_check", "basic", None, "Y"),
    (14, _S1, "in_class_practice_008_014", "concept_check", "basic", None, "Y"),
    (15, _S1, "in_class_practice_009_015", "concept_check", "basic", None, "Y"),
    (16, _S1, "exercise_001_016", "section_assessment", "assessment", 1, "NN"),
    (17, _S3, "exercise_002_017", "section_assessment", "assessment", 2, "FFFFFF"),
    (18, _S3, "exercise_003_018", "section_assessment", "assessment", 3, "N"),
    (19, _S3, "exercise_004_019", "challenge", "assessment", 4, "YYF"),
)

OPERATIONS = {f"junior_kx_2up_32_src{r[0]:02d}": r[0] for r in _ROWS}
_OP_BY_ORDER = {v: k for k, v in OPERATIONS.items()}
_META = {
    r[0]: {
        "operation": f"junior_kx_2up_32_src{r[0]:02d}",
        "skill_id": r[1],
        "source_anchor_id": "junior_high_math_jh_2_up_3-2_" + r[2],
        "source_kind": r[3],
        "stage": r[4],
        "assessment_position": r[5],
        "modes": r[6],
    }
    for r in _ROWS
}


def _order(x):
    if isinstance(x, str) and x in OPERATIONS:
        return OPERATIONS[x]
    if isinstance(x, int) and not isinstance(x, bool) and x in _META:
        return x
    raise ValueError(f"unknown order/operation: {x!r}")


def _check_seed(seed):
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ValueError("seed must be an int")


def anchor(order):
    return _META[_order(order)]["source_anchor_id"]


def skill_for(order):
    return _META[_order(order)]["skill_id"]


def stage(order):
    return _META[_order(order)]["stage"]


# --------------------------------------------------------------------------
# 整數多項式顯示 (高次在前)
# --------------------------------------------------------------------------
def _poly(cs):
    n = len(cs) - 1
    out = ""
    for i, c in enumerate(cs):
        k = n - i
        if c == 0:
            continue
        a = abs(c)
        body = ("" if (a == 1 and k > 0) else str(a)) + ("x²" if k == 2 else "x" if k == 1 else "")
        if not out:
            out = ("-" if c < 0 else "") + body
        else:
            out += ("-" if c < 0 else "+") + body
    return out or "0"


def _lin(p, q):
    return _poly([p, q])


def _fac(k, facs):
    pre = "" if k == 1 else "-" if k == -1 else str(k)
    if len(facs) == 2 and facs[0] == facs[1]:
        return f"{pre}({_lin(*facs[0])})^2"
    return pre + "".join(f"({_lin(p, q)})" for p, q in facs)


def _mulint(a, b):
    res = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            res[i + j] += x * y
    return res


def _expand(k, facs):
    poly = [k]
    for p, q in facs:
        poly = _mulint(poly, [p, q])
    return poly


def _n(v):
    return f"({v})" if v < 0 else str(v)


# --------------------------------------------------------------------------
# 運算式檢查器 (algebraic_equivalence + fully_factorized)
# --------------------------------------------------------------------------
class _Bad(Exception):
    pass


_NORM = {ord(a): b for a, b in {
    "−": "-", "–": "-", "－": "-", "＋": "+", "×": "*", "·": "*", "（": "(", "）": ")",
    "［": "(", "］": ")", "[": "(", "]": ")", "²": "^2", "³": "^3", "X": "x", "＾": "^",
}.items()}


def _trim(p):
    p = list(p)
    while len(p) > 1 and p[-1] == 0:
        p.pop()
    return p


def _padd(a, b):
    n = max(len(a), len(b))
    return _trim([(a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) for i in range(n)])


def _pmul(a, b):
    res = [Fraction(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            res[i + j] += x * y
    return _trim(res)


def _nmul(a, b):
    lin = None if a[1] is None or b[1] is None else a[1] + b[1]
    return (_pmul(a[0], b[0]), lin)


def _nneg(a):
    return ([-c for c in a[0]], a[1])


class _Parser:
    def __init__(self, s):
        s = re.sub(r"\s+", "", s.translate(_NORM))
        if not s or len(s) > 120:
            raise _Bad
        toks = re.findall(r"\d+|[x+\-*()^]", s)
        if "".join(toks) != s:
            raise _Bad
        self.t, self.i = toks, 0

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else None

    def eat(self):
        tok = self.peek()
        if tok is None:
            raise _Bad
        self.i += 1
        return tok

    def parse(self):
        node = self.expr()
        if self.peek() is not None:
            raise _Bad
        return node

    def expr(self):
        sign = 1
        if self.peek() in ("+", "-"):
            sign = -1 if self.eat() == "-" else 1
        first = self.term()
        terms = [_nneg(first) if sign < 0 else first]
        while self.peek() in ("+", "-"):
            op = self.eat()
            t = self.term()
            terms.append(_nneg(t) if op == "-" else t)
        if len(terms) == 1:
            return terms[0]
        poly = [Fraction(0)]
        for t in terms:
            poly = _padd(poly, t[0])
        deg = len(poly) - 1
        lin = [] if deg <= 0 else [poly] if deg == 1 else None
        return (poly, lin)

    def term(self):
        node = self.power()
        while True:
            tok = self.peek()
            if tok == "*":
                self.eat()
                node = _nmul(node, self.power())
            elif tok in ("(", "x"):
                node = _nmul(node, self.power())
            else:
                return node

    def power(self):
        base = self.atom()
        if self.peek() == "^":
            self.eat()
            e = self.eat()
            if not e.isdigit() or not 1 <= int(e) <= 4:
                raise _Bad
            node = base
            for _ in range(int(e) - 1):
                node = _nmul(node, base)
            return node
        return base

    def atom(self):
        tok = self.eat()
        if tok.isdigit():
            return ([Fraction(int(tok))], [])
        if tok == "x":
            return ([Fraction(0), Fraction(1)], [[Fraction(0), Fraction(1)]])
        if tok == "(":
            node = self.expr()
            if self.eat() != ")":
                raise _Bad
            return node
        raise _Bad


def _parse(s):
    return _Parser(s).parse()


def _check_factorized(resp, expected):
    """展開後與標準答案相等、且為完全因式分解 (每個一次因式為互質整係數、個數相同)。"""
    try:
        poly, lin = _parse(resp)
        epoly, elin = _parse(expected)
    except (_Bad, ValueError, RecursionError):
        return False
    if lin is None or len(lin) != len(elin) or poly != epoly:
        return False
    for l in lin:
        if len(l) != 2 or l[1] == 0:
            return False
        if l[0].denominator != 1 or l[1].denominator != 1:
            return False
        if gcd(abs(int(l[0])), abs(int(l[1]))) != 1:
            return False
    return True


def _check_number(resp, expected):
    try:
        v = Fraction(str(resp).strip().translate(_NORM).replace(" ", ""))
    except (ValueError, ZeroDivisionError):
        return False
    return v == Fraction(expected)


# --------------------------------------------------------------------------
# 題目產生工具
# --------------------------------------------------------------------------
def _same(rnd, hi, sign):
    r, s = rnd.sample(range(1, hi + 1), 2)
    return [(1, sign * r), (1, sign * s)]


def _opp(rnd, hi, pos):
    u, v = rnd.sample(range(1, hi + 1), 2)
    if (u > v) != pos:
        u, v = v, u
    f = [(1, u), (1, -v)]
    rnd.shuffle(f)
    return f


def _nm(rnd, cs, ms, pmax, qmax, distinct=False, nonunit=True):
    """(px+q)(rx+s)，各因式係數互質；cs/ms 為常數項/一次項的指定正負號 (None 表任意)。"""
    while True:
        p, r = rnd.randint(1, pmax), rnd.randint(1, pmax)
        q = rnd.choice((-1, 1)) * rnd.randint(1, qmax)
        s = rnd.choice((-1, 1)) * rnd.randint(1, qmax)
        if gcd(p, abs(q)) != 1 or gcd(r, abs(s)) != 1 or (p, q) == (r, s):
            continue
        if nonunit and p * r == 1:
            continue
        if distinct and p == r:
            continue
        c, mid = q * s, p * s + q * r
        if mid == 0:
            continue
        if cs is not None and (c > 0) != (cs > 0):
            continue
        if ms is not None and (mid > 0) != (ms > 0):
            continue
        return [(p, q), (r, s)]


def _sq(rnd, sign):
    while True:
        k, m, n = rnd.randint(2, 9), rnd.randint(1, 3), rnd.randint(1, 8)
        if gcd(m, n) == 1:
            return (k, [(m, sign * n), (m, sign * n)])


def _ref(i, poly, k, f, a):
    (p1, q1), (p2, q2) = f
    mid = p1 * q2 + p2 * q1
    pre = "" if k == 1 else f"先提出 {k}；"
    return (f"({i}) {poly} = {a}：{pre}首項 {p1}×{p2}、常數項 {q1}×{q2}，"
            f"交乘和 {p1}×{_n(q2)}+{p2}×{_n(q1)} = {mid}")


_FACT_INSTR = ("將下列各式因式分解到不能再分解為止（一次因式的係數須為整數，"
               "可用 ^2 或 ² 表示平方，例如 2(x+1)(3x-2)）：")


def _factor_problem(items):
    lines, ans, refs = [_FACT_INSTR], {}, []
    for i, (k, f) in enumerate(items, 1):
        poly = _poly(_expand(k, f))
        a = _fac(k, f)
        lines.append(f"({i}) {poly}")
        ans[f"part_{i}"] = a
        refs.append(_ref(i, poly, k, f, a))
    return "\n".join(lines), ans, "\n".join(refs)


def _factorable(b, c):
    d = b * b - 4 * c
    return d >= 0 and isqrt(d) ** 2 == d


def _g01(rnd):
    return _factor_problem([(1, _same(rnd, 9, 1)), (1, _same(rnd, 9, -1))])


def _g02(rnd):
    return _factor_problem([(1, _same(rnd, 12, -1)), (1, _same(rnd, 12, 1))])


def _g03(rnd):
    return _factor_problem([(1, _opp(rnd, 9, True)), (1, _opp(rnd, 9, False))])


def _g04(rnd):
    return _factor_problem([(1, _opp(rnd, 12, False)), (1, _opp(rnd, 12, True))])


def _g05(rnd):
    return _factor_problem([(1, _nm(rnd, 1, 1, 4, 6)), (1, _nm(rnd, 1, -1, 4, 6))])


def _g06(rnd):
    return _factor_problem([(1, _nm(rnd, 1, -1, 5, 8, distinct=True)),
                            (1, _nm(rnd, 1, 1, 5, 8, distinct=True))])


def _g07(rnd):
    return _factor_problem([(1, _nm(rnd, -1, 1, 4, 6)), (1, _nm(rnd, -1, -1, 4, 6))])


def _g08(rnd):
    return _factor_problem([(1, _nm(rnd, -1, -1, 5, 8, distinct=True)),
                            (1, _nm(rnd, -1, 1, 5, 8, distinct=True))])


def _g09(rnd):
    pool = [i for i in range(-9, 10) if i]
    while True:
        u, v = rnd.sample(pool, 2)
        if u + v != 0:
            break
    return _factor_problem([(-1, [(1, u), (1, v)])])


def _g10(rnd):
    return _factor_problem([(-1, _nm(rnd, None, None, 4, 7)), (-1, _nm(rnd, None, None, 4, 7))])


def _g11(rnd):
    return _factor_problem([_sq(rnd, rnd.choice((-1, 1)))])


def _g12(rnd):
    s = rnd.choice((-1, 1))
    return _factor_problem([_sq(rnd, s), _sq(rnd, -s)])


def _yn_tail():
    return "（請回答「是」或「否」）"


def _g13(rnd):
    pool = [i for i in range(-9, 10) if i]
    if rnd.random() < 0.5:
        while True:
            r, s = rnd.choice(pool), rnd.choice(pool)
            if r + s != 0:
                break
        b, c = r + s, r * s
    else:
        while True:
            b = rnd.choice([i for i in range(-10, 11) if i])
            c = rnd.choice([i for i in range(-20, 21) if i])
            if not _factorable(b, c):
                break
    ok = _factorable(b, c)
    poly = _poly([1, b, c])
    head = rnd.choice(("在整數係數的範圍內，", "只允許整數係數時，"))
    q = f"{head}二次式 {poly} 能否分解成兩個一次因式的乘積？{_yn_tail()}"
    d = b * b - 4 * c
    ref = (f"判別式 {b}²-4×{_n(c)} = {d}，" +
           ("是完全平方數，可找到兩個整數 r、s 使 r+s、rs 符合，故可分解。" if ok
            else "不是完全平方數（或為負），找不到合適的整數因數對，故不能分解。"))
    return q, {"part_1": "是" if ok else "否"}, ref


def _g14(rnd):
    pool = [i for i in range(-9, 10) if i]
    while True:
        r, s = rnd.sample(pool, 2)
        if r + s != 0:
            break
    kind = rnd.choice(("ok", "ok", "flip", "mixed", "swap"))
    facs = {"ok": [(1, r), (1, s)], "flip": [(1, -r), (1, -s)],
            "mixed": [(1, r), (1, -s)], "swap": [(1, -r), (1, s)]}[kind]
    rnd.shuffle(facs)
    same = _expand(1, facs) == [1, r + s, r * s]
    poly = _poly([1, r + s, r * s])
    q = f"判斷下列等式是否對所有 x 都成立：\n{poly} = {_fac(1, facs)}\n{_yn_tail()}"
    ref = (f"展開右式得 {_poly(_expand(1, facs))}，" + ("與左式相同，等式成立。" if same else
           f"與左式 {poly} 不同（注意正負號），等式不成立。"))
    return q, {"part_1": "是" if same else "否"}, ref


def _g15(rnd):
    kind = rnd.choice(("sq", "sq", "non", "plus"))
    if kind == "sq":
        k = rnd.randint(2, 12) ** 2
        c = -k
    elif kind == "non":
        while True:
            k = rnd.randint(2, 60)
            if isqrt(k) ** 2 != k:
                break
        c = -k
    else:
        c = rnd.randint(1, 40)
    ok = _factorable(0, c)
    poly = _poly([1, 0, c])
    q = (f"二次式 {poly} 沒有一次項（一次項係數為 0）。"
         f"它能否在整數係數的範圍內分解成兩個一次因式的乘積？{_yn_tail()}")
    ref = ("沒有一次項不代表不能分解：" +
           (f"{poly} = (x+{isqrt(-c)})(x-{isqrt(-c)})，是平方差。" if ok
            else f"{poly} 找不到兩個整數 r、s 使 r+s=0 且 rs={c}，故不能分解。"))
    return q, {"part_1": "是" if ok else "否"}, ref


def _g16(rnd):
    pool = [i for i in range(-9, 10) if i]
    while True:
        a, b = rnd.choice(pool), rnd.choice(pool)
        if a + b != 0:
            break
    poly = _poly([1, a + b, a * b])
    q = (f"已知 {poly} = (x+a)(x+b)，其中 a、b 為整數。\n"
         f"(1) 求 a+b 的值。\n(2) 求 ab 的值。")
    ref = (f"(x+a)(x+b) = x²+(a+b)x+ab，與 {poly} 比較得 a+b = {a + b}，ab = {a * b}"
           f"（例如 a={a}、b={b}）。")
    return q, {"part_1": a + b, "part_2": a * b}, ref


def _g17(rnd):
    return _factor_problem([
        (1, _same(rnd, 9, rnd.choice((-1, 1)))),
        (1, _opp(rnd, 9, rnd.choice((True, False)))),
        (1, _nm(rnd, 1, rnd.choice((-1, 1)), 4, 6)),
        (1, _nm(rnd, -1, rnd.choice((-1, 1)), 4, 6)),
        (-1, _nm(rnd, None, None, 3, 7, nonunit=False)),
        (rnd.randint(2, 6), _nm(rnd, None, None, 2, 6, nonunit=False)),
    ])


def _g18(rnd):
    pool = [i for i in range(-9, 10) if i]
    while True:
        a, m, n = rnd.sample(pool, 3)
        if a + m != 0 and a + n != 0:
            break
    pa = _poly([1, a + m, a * m])
    pb = _poly([1, a + n, a * n])
    q = (f"已知兩個二次式 A = {pa}，B = {pb}，且它們恰有一個共同的一次因式 x+a（a 為整數）。"
         f"求 a 的值。")
    ref = f"A = (x+{_n(a)})(x+{_n(m)})，B = (x+{_n(a)})(x+{_n(n)})，共同因式為 x+{_n(a)}，故 a = {a}。"
    return q, {"part_1": a}, ref


def _worked(name, f1, f2):
    (p, q), (r, s) = f1, f2
    return (f"{name}：左欄 {p}、{r}，右欄 {q}、{s}，"
            f"交乘和 = {p}×{_n(s)}+{r}×{_n(q)} = {p * s + r * q}，"
            f"常數項 = {_n(q)}×{_n(s)}。{name}的答案：{_fac(1, [f1, f2])}")


def _g19(rnd):
    while True:
        (p, q), (r, s) = _nm(rnd, None, None, 3, 6, nonunit=False)
        b, c = p * s + q * r, q * s
        ts = [1, -1, 2, -2]
        rnd.shuffle(ts)
        wa = None
        for t in ts:
            q2, s2 = q + p * t, s - r * t
            if q2 != 0 and s2 != 0 and q2 * s2 != c:
                wa = ((p, q2), (r, s2))
                break
        if wa is None:
            continue
        if p != r and q != s and rnd.random() < 0.5:
            wb = ((p, s), (r, q))
        else:
            wb = ((p, -q), (r, -s))
        break
    poly = _poly([p * r, b, c])
    ans = _fac(1, [(p, q), (r, s)])
    midb = wb[0][0] * wb[1][1] + wb[1][0] * wb[0][1]
    qa = (f"某題要將 {poly} 因式分解。兩位同學用十字交乘法的解法如下：\n"
          f"{_worked('甲', *wa)}\n{_worked('乙', *wb)}\n"
          f"(1) 甲的答案是否正確？{_yn_tail()}\n(2) 乙的答案是否正確？{_yn_tail()}\n"
          f"(3) 請寫出 {poly} 完全因式分解後的正確結果。")
    ref = (f"甲：交乘和 {b} 與原式一次項相符，但常數項 {wa[0][1]}×{_n(wa[1][1])} = "
           f"{wa[0][1] * wa[1][1]} ≠ {c}，所以甲錯（第一個錯誤在常數項的乘積）。\n"
           f"乙：常數項 {c} 正確，但交乘和 = {midb} ≠ {b}，所以乙錯。\n"
           f"正確答案：{poly} = {ans}")
    return qa, {"part_1": "否", "part_2": "否", "part_3": ans}, ref


_GEN = {1: _g01, 2: _g02, 3: _g03, 4: _g04, 5: _g05, 6: _g06, 7: _g07, 8: _g08, 9: _g09,
        10: _g10, 11: _g11, 12: _g12, 13: _g13, 14: _g14, 15: _g15, 16: _g16, 17: _g17,
        18: _g18, 19: _g19}

_YN = ["是", "否"]


def _contract(n):
    parts = []
    for i, mode in enumerate(_META[n]["modes"], 1):
        key = f"part_{i}"
        base = {"key": key, "checker_key": key}
        if mode == "F":
            base.update(label=f"({i}) 因式分解", input_type="text",
                        checker="expression_checker", equivalence_type="algebraic_equivalence",
                        required_form="fully_factorized")
        elif mode == "Y":
            base.update(label=f"({i}) 是或否", input_type="select", choices=list(_YN),
                        checker="choice_checker", equivalence_type="exact")
        else:
            base.update(label=f"({i}) 數值", input_type="number",
                        checker="number_checker", equivalence_type="exact_value")
        parts.append(base)
    return {"answer_type": "multi_part", "parts": parts}


def generate(order, seed):
    n = _order(order)
    _check_seed(seed)
    rnd = random.Random(f"kx32|{n}|{seed}")
    question, answer, ref = _GEN[n](rnd)
    m = _META[n]
    return {
        "operation": m["operation"],
        "domain_operation": m["operation"],
        "component_id": m["operation"],
        "order": n,
        "scope": list(SCOPE),
        "source_anchor_id": m["source_anchor_id"],
        "skill_id": m["skill_id"],
        "source_kind": m["source_kind"],
        "stage": m["stage"],
        "assessment_position": m["assessment_position"],
        "seed": seed,
        "question": question,
        "answer_type": "multi_part",
        "answer": dict(answer),
        "correct_answer": dict(answer),
        "answer_contract": _contract(n),
        "reference_solution": ref,
    }


# --------------------------------------------------------------------------
# build / validate / adapt
# --------------------------------------------------------------------------
def build(*, seed, domain_operation, constraints=None):
    if constraints:
        raise ValueError("constraints are not supported")
    n = _order(domain_operation)
    if not isinstance(domain_operation, str):
        raise ValueError("domain_operation must be an operation name")
    p = generate(n, seed)
    return {
        "domain_operation": domain_operation,
        "answer": dict(p["answer"]),
        "givens": {"seed": seed, "source_anchor_id": p["source_anchor_id"]},
    }


def _dump(x):
    return json.dumps(x, ensure_ascii=False, sort_keys=True)


def validate(envelope):
    if not isinstance(envelope, dict) or set(envelope) != {"domain_operation", "answer", "givens"}:
        raise ValueError("bad envelope shape")
    op = envelope["domain_operation"]
    if not isinstance(op, str) or op not in OPERATIONS:
        raise ValueError("unknown domain_operation")
    g = envelope["givens"]
    if not isinstance(g, dict) or set(g) != {"seed", "source_anchor_id"}:
        raise ValueError("bad givens")
    _check_seed(g["seed"])
    if _dump(envelope) != _dump(build(seed=g["seed"], domain_operation=op)):
        raise ValueError("envelope does not match exact rebuild")
    return True


def adapt(matrix, *, domain_operation):
    validate(matrix)
    if matrix["domain_operation"] != domain_operation:
        raise ValueError("domain_operation mismatch")
    return generate(OPERATIONS[domain_operation], matrix["givens"]["seed"])


# --------------------------------------------------------------------------
# 學生端 / 批改
# --------------------------------------------------------------------------
def student_view(problem):
    keys = ("operation", "order", "source_anchor_id", "skill_id", "source_kind", "stage",
            "assessment_position", "question", "answer_type")
    view = {k: problem[k] for k in keys}
    view["answer_contract"] = copy.deepcopy(problem["answer_contract"])
    return view


def grade(problem, response):
    results = {}
    for part in problem["answer_contract"]["parts"]:
        key = part["key"]
        given = response.get(key) if isinstance(response, dict) else None
        expected = problem["answer"][key]
        if given is None:
            ok = False
        elif part["checker"] == "expression_checker":
            ok = _check_factorized(str(given), expected)
        elif part["checker"] == "choice_checker":
            ok = str(given).strip() in part["choices"] and str(given).strip() == expected
        else:
            ok = _check_number(given, expected)
        results[key] = ok
    return {"correct": all(results.values()), "parts": results,
            "reference_solution": problem["reference_solution"]}


# MathB host contract; original candidate math remains unchanged.
_RAW_GENERATE = generate
FORMAL={op:dict(_META[n],order=n,grading="mixed_objective_reference" if n==19 else "objective") for op,n in OPERATIONS.items()}

def mastery_for(order):return _META[_order(order)]["operation"]

def generate(order,seed):
    n=_order(order);op=mastery_for(n);q=_RAW_GENERATE(n,seed);m=FORMAL[op]
    parts=[];answer={k:str(v) for k,v in q["answer"].items()}
    for origin in q["answer_contract"]["parts"]:
        p=dict(origin)
        if p["checker"]=="number_checker":p.update(checker="rational_checker",equivalence_type="numeric_equivalence")
        if p["checker"]=="choice_checker":p.update(checker="text_short_checker",equivalence_type="normalized_string",choices=["是","否"])
        if p.get("required_form")=="fully_factorized":p["primitive_factors"]=True
        p["checker_key"]=p["checker"];parts.append(p)
    text=q["question"];ref=q["reference_solution"]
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
