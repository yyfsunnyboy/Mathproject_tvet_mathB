"""Source-faithful questions for elective mathematics A upper unit 3.

Seed 0 reproduces the imported textbook stem, including its figures.
Later seeds vary parameters within the same question type and recompute answers.

Example 3 asks whether |x| has a derivative at its corner x=0, where the left
derivative is -1 and the right derivative is +1.  Its variants keep the point
at the corner, so the question stays non-differentiable.  In-class practice 3
asks about |x| at x=-2, where both one-sided derivatives are -1.  Its variants
stay away from the corner, so the question stays differentiable.
"""
from __future__ import annotations

from decimal import Decimal
import random
import re

import sympy as sp

from .checkers import SOURCE_CHECKER

CONTRACT_VERSION = "elective_a1_u03_source_contract_2026_12_22"
X = sp.Symbol("x", real=True)
T = sp.Symbol("t", real=True)
N = sp.Symbol("n", integer=True, positive=True)
A_SYM = sp.Symbol("a", real=True)

KEYS = {}
for _n in range(1, 21):
    KEYS[2 * _n - 1] = "ex%d" % _n
    KEYS[2 * _n] = "pr%d" % _n
for _n, _key in enumerate(["tf1", "tf2", "tf3", "tf4"], 41):
    KEYS[_n] = _key
for _n in range(1, 12):
    KEYS[44 + _n] = "basic%d" % _n
for _n in range(12, 18):
    KEYS[44 + _n] = "adv%d" % _n

# 題面依附教材原圖的題目保留原題與原圖。
FIXED_FIGURE_KEYS = {"basic9", "adv17"}
# 觀念澄清保留教材敘述，避免變題改變判斷依據。
CONCEPT_KEYS = {"tf1", "tf2", "tf3", "tf4"}
FIXED_KEYS = set(FIXED_FIGURE_KEYS) | CONCEPT_KEYS
UNGRADED_KEYS = set()
LAST_LEARNING_ORDER = 40


def lx(expr):
    expr = sp.sympify(expr)
    if expr.is_number and expr.is_Rational and expr.q != 1:
        sign = "-" if expr < 0 else ""
        return "%s\\frac{%d}{%d}" % (sign, abs(expr.p), expr.q)
    return sp.latex(expr)


def num(value):
    return lx(value)


def math(expr):
    return "\\(" + lx(expr) + "\\)"


def part(key, label, answer, checker="number", **extra):
    choice = checker in {"choice", "true_false", "single_choice", "multi_choice", "existence", "differentiability"}
    item = {
        "key": key,
        "label": label,
        "answer": str(answer),
        "checker": checker,
        "input_mode": "choice" if choice else "text",
        "handwriting": not choice,
        "scored": True,
    }
    item.update(extra)
    return item


def options(values):
    return [{"value": value, "label": value} for value in values]


EXISTENCE = options(["存在", "不存在"])
DIFFERENTIABLE = options(["可微分", "不可微分"])
TRUE_FALSE = [{"value": "○", "label": "○"}, {"value": "×", "label": "×"}]


def choice_options(values):
    return [{"value": str(index), "label": "(%d) %s" % (index, text)} for index, text in enumerate(values, 1)]


def rng_for(seed, key):
    return random.Random("elective-a1-u03:%s:%d" % (key, int(seed)))


def signed(value):
    value = sp.nsimplify(value)
    return ("+" if value >= 0 else "-") + num(abs(value))


def poly(expr, var=X):
    return sp.latex(sp.expand(sp.sympify(expr)), order="lex")


def pm(expr):
    """LaTeX for a polynomial in x."""
    return poly(expr)


def point(a, b):
    return "(%s,%s)" % (lx(a), lx(b))


def coefficient_text(value):
    value = sp.radsimp(sp.simplify(sp.expand(value)))
    return sp.latex(value)


def line_from(slope, x0, y0):
    intercept = sp.radsimp(sp.simplify(sp.expand(y0 - slope * x0)))
    slope = sp.radsimp(sp.simplify(sp.expand(sp.nsimplify(slope))))
    if slope == 0:
        return "y=%s" % coefficient_text(intercept)
    if slope == 1:
        head = "x"
    elif slope == -1:
        head = "-x"
    elif slope.is_Add:
        head = "\\left(%s\\right)x" % coefficient_text(slope)
    else:
        head = coefficient_text(slope) + "x"
    if intercept == 0:
        return "y=" + head
    if intercept.is_Add:
        return "y=" + head + ("-\\left(%s\\right)" % coefficient_text(-intercept) if intercept.could_extract_minus_sign()
                              else "+\\left(%s\\right)" % coefficient_text(intercept))
    sign = "-" if intercept.could_extract_minus_sign() else "+"
    return "y=" + head + sign + coefficient_text(abs(intercept))


def point_slope(slope, x0, y0):
    left = "y" if y0 == 0 else "y" + signed(-sp.nsimplify(y0))
    if x0 == 0:
        right = "x"
    else:
        right = "(x" + signed(-sp.nsimplify(x0)) + ")"
    if slope == 1:
        coefficient = ""
    elif slope == -1:
        coefficient = "-"
    else:
        coefficient = lx(slope)
    return left + "=" + coefficient + right


def dec(value, places):
    return format(Decimal(str(value)), ".%df" % places)


def exact_decimal(value):
    value = sp.sympify(value)
    if value.is_Float:
        value = sp.Rational(str(value))
    if not value.is_Rational:
        raise ValueError("decimal answer is not rational")
    return Decimal(int(value.p)) / Decimal(int(value.q))


def decimal_places(value):
    text = format(Decimal(str(value)).normalize(), "f")
    return len(text.split(".")[1]) if "." in text else 0


def nonzero(rng, low, high):
    return rng.choice([v for v in range(low, high + 1) if v != 0])


def derivative(expr, var=X, order=1):
    return sp.expand(sp.diff(expr, var, order))


def random_poly(rng, degree, lead=None, low=-5, high=5, constant=True):
    coeffs = []
    for power in range(degree, -1, -1):
        if power == degree and lead is not None:
            coeffs.append(lead)
        elif power == 0 and not constant:
            coeffs.append(0)
        elif power == degree:
            coeffs.append(nonzero(rng, 1, 4))
        else:
            coeffs.append(rng.randint(low, high))
    return sum(c * X ** (degree - i) for i, c in enumerate(coeffs))


DERIVATIVE_HINTS = [
    "先確認要使用的微分公式：冪函數、乘積、商或連鎖律。",
    "把各項分別微分，再整理成最簡形式。",
]


# ---------------------------------------------------------------------------
# 導數與切線
# ---------------------------------------------------------------------------

def tangent_at(expr, a):
    slope = sp.diff(expr, X).subs(X, a)
    return slope, expr.subs(X, a), line_from(slope, a, expr.subs(X, a))


def gen_ex1(rng, source, original):
    if original:
        c, b, a = 1, 0, 2
        text = None
    else:
        c = nonzero(rng, 1, 3)
        b = rng.randint(-3, 3)
        a = nonzero(rng, -3, 3)
        text = None
    f = c * X ** 2 + b * X
    slope, value, line = tangent_at(f, a)
    if not original:
        text = ("設函數 \\(f\\left(x\\right)=" + pm(f) + "\\)。 (1)求導數 \\(f'\\left(" + str(a) + "\\right)\\)。"
                " (2)在 \\(f\\left(x\\right)\\) 的圖形上，求以點 \\(P" + point(a, value) + "\\) 為切點的切線方程式。")
    parts = [
        part("p1", "(1) f'(%d)" % a, lx(slope)),
        part("p2", "(2) 切線方程式", line, "line"),
    ]
    solution = ("(1) 由導數的定義，\\(f'\\left(%d\\right)=\\lim_{x\\to %d}\\frac{f(x)-f(%d)}{x-%d}=%s\\)。\n"
                "(2) 切線斜率為 %s，通過 \\(P%s\\)，切線方程式為 \\(%s\\)，即 \\(%s\\)。"
                % (a, a, a, a, lx(slope), lx(slope), point(a, value), point_slope(slope, a, value), line))
    return text, parts, [
        "導數 \\(f'(a)\\) 是 \\(\\lim_{x\\to a}\\frac{f(x)-f(a)}{x-a}\\)。",
        "先把分子因式分解並約去 \\(x-a\\)，再取極限。",
        "切線斜率等於切點處的導數，再用點斜式寫出切線方程式。",
    ], solution


def gen_pr1(rng, source, original):
    if original:
        c, b, a = 1, 1, 1
        text = None
    else:
        c = nonzero(rng, 1, 3)
        b = nonzero(rng, -4, 4)
        a = nonzero(rng, -3, 3)
    f = c * X ** 2 + b * X
    slope, value, line = tangent_at(f, a)
    text = None if original else (
        "設函數 \\(f\\left(x\\right)=" + pm(f) + "\\)。 (1)求導數 \\(f'\\left(" + str(a) + "\\right)\\)。"
        " (2)在 \\(f\\left(x\\right)\\) 的圖形上，求以點 \\(P" + point(a, value) + "\\) 為切點的切線方程式。")
    parts = [
        part("p1", "(1) f'(%d)" % a, lx(slope)),
        part("p2", "(2) 切線方程式", line, "line"),
    ]
    solution = ("(1) \\(f'\\left(%d\\right)=\\lim_{x\\to %d}\\frac{f(x)-f(%d)}{x-%d}=%s\\)。\n"
                "(2) 切線斜率為 %s，通過 \\(P%s\\)，切線方程式為 \\(%s\\)。"
                % (a, a, a, a, lx(slope), lx(slope), point(a, value), line))
    return text, parts, [
        "利用導數的定義計算 \\(f'(a)\\)。",
        "分子因式分解後約分，再代入趨近的值。",
        "以導數作為切線斜率，用點斜式寫方程式。",
    ], solution


def _cubic_tangent(rng, original, key):
    if original:
        f, a = (X ** 3 + 1, 1) if key == "ex2" else (X ** 3, 2)
    else:
        c = nonzero(rng, 1, 2)
        d = rng.randint(-3, 3)
        a = nonzero(rng, -3, 3)
        f = c * X ** 3 + d
    slope, value, line = tangent_at(f, a)
    text = None if original else (
        "在函數 \\(f\\left(x\\right)=" + pm(f) + "\\) 的圖形上，求以點 \\(P" + point(a, value) + "\\) 為切點的切線方程式。")
    parts = [part("p1", "切線方程式", line, "line")]
    solution = ("\\(f'\\left(%d\\right)=\\lim_{x\\to %d}\\frac{f(x)-f(%d)}{x-%d}=%s\\)。"
                "切線通過 \\(P%s\\)，方程式為 \\(%s\\)，即 \\(%s\\)。"
                % (a, a, a, a, lx(slope), point(a, value), point_slope(slope, a, value), line))
    return text, parts, [
        "切線斜率等於切點處的導數。",
        "用導數定義求 \\(f'(a)\\)，利用立方差公式約分。",
        "用點斜式寫出通過切點的直線。",
    ], solution


def gen_ex2(rng, source, original):
    return _cubic_tangent(rng, original, "ex2")


def gen_pr2(rng, source, original):
    return _cubic_tangent(rng, original, "pr2")


def abs_function(c, a, b):
    inner = X if a == 0 else X - a
    coefficient = "" if c == 1 else lx(c)
    text = coefficient + "\\left|" + pm(inner) + "\\right|"
    if b:
        text += signed(b)
    return text


def gen_ex3(rng, source, original):
    # Non-differentiable type: the point stays at the corner of the absolute value.
    if original:
        c, a, b = 1, 0, 0
    else:
        c = rng.choice([1, 2, 3])
        a = rng.randint(-4, 4)
        b = rng.choice([0, 0, 1, -2, 3])
    text = None if original else (
        "函數 \\(f\\left(x\\right)=" + abs_function(c, a, b) + "\\) 在 \\(x=" + str(a) + "\\) 處的導數是否存在？")
    parts = [
        part("left", "在 x=%d 的左導數" % a, lx(-c)),
        part("right", "在 x=%d 的右導數" % a, lx(c)),
        part("exists", "在 x=%d 處的導數是否存在" % a, "不存在", "existence", choices=EXISTENCE),
    ]
    coefficient = "" if c == 1 else lx(c)
    shift = "x" if a == 0 else "x-(%d)" % a if a < 0 else "x-%d" % a
    gap = "x" if a == 0 else "(%d)-x" % a if a < 0 else "%d-x" % a
    forward = "x" if a == 0 else "x-(%d)" % a if a < 0 else "x-%d" % a
    solution = ("\\(f'\\left(%d\\right)=\\lim_{x\\to %d}\\frac{f(x)-f(%d)}{%s}\\)。\n"
                "右極限為 \\(\\lim_{x\\to %d^{+}}\\frac{%s(%s)}{%s}=%s\\)，"
                "左極限為 \\(\\lim_{x\\to %d^{-}}\\frac{%s(%s)}{%s}=%s\\)。\n"
                "右極限 \\(\\ne\\) 左極限，所以極限不存在，函數在 \\(x=%d\\) 連續，但在 \\(x=%d\\) 處的導數不存在，即不可微分。"
                % (a, a, a, shift, a, coefficient, forward, shift, lx(c),
                   a, coefficient, gap, shift, lx(-c), a, a))
    return text, parts, [
        "寫出導數定義中的差商極限。",
        "分別考慮 \\(x\\) 從右側與從左側趨近，去掉絕對值。",
        "比較右極限與左極限，判斷極限是否存在。",
    ], solution


def gen_pr3(rng, source, original):
    # Differentiable type: the point stays away from the corner.
    if original:
        c, corner, b, p = 1, 0, 0, -2
    else:
        c = rng.choice([1, 2, 3])
        corner = rng.randint(-3, 3)
        b = rng.choice([0, 0, 1, -1, 2])
        offset = rng.choice([d for d in range(-5, 6) if d not in (0,)])
        p = corner + offset
    side = -1 if p < corner else 1
    derivative_value = c * side
    text = None if original else (
        "函數 \\(f\\left(x\\right)=" + abs_function(c, corner, b) + "\\) 在 \\(x=" + str(p) + "\\) 處是否可微分？")
    parts = [
        part("left", "在 x=%d 的左導數" % p, lx(derivative_value)),
        part("right", "在 x=%d 的右導數" % p, lx(derivative_value)),
        part("differentiable", "在 x=%d 處是否可微分" % p, "可微分", "differentiability", choices=DIFFERENTIABLE),
        part("value", "導數 f'(%d)" % p, lx(derivative_value)),
    ]
    region = "x<%d" % corner if side < 0 else "x>%d" % corner
    coefficient = "" if c == 1 else lx(c)
    expression = "%s(%d-x)" % (coefficient, corner) if side < 0 else "%s(x-%d)" % (coefficient, corner)
    solution = ("在 \\(%s\\) 附近，\\(f(x)=%s%s\\)，是一次函數。"
                "差商的左極限與右極限都等於 %s，所以 \\(f\\) 在 \\(x=%d\\) 處可微分，且 \\(f'\\left(%d\\right)=%s\\)。"
                % (region, expression, signed(b) if b else "", lx(derivative_value), p, p, lx(derivative_value)))
    return text, parts, [
        "判斷所討論的點在絕對值轉折點的哪一側。",
        "在該點附近去掉絕對值，函數成為一次函數。",
        "比較左導數與右導數，兩者相等時函數在該點可微分。",
    ], solution


# ---------------------------------------------------------------------------
# 導函數與微分公式
# ---------------------------------------------------------------------------

def derivative_function_question(f, lead, hints, original, domain="", symbol="f"):
    df = derivative(f)
    text = None if original else ("求函數 \\(%s\\left(x\\right)=%s\\)%s 的導函數。" % (symbol, lead, domain))
    parts = [part("p1", "導函數 %s'(x)" % symbol, lx(df), "expression")]
    solution = "\\(%s'\\left(x\\right)=%s\\)。" % (symbol, lx(df))
    return text, parts, hints, solution


def definition_solution(f, symbol="f"):
    df = derivative(f)
    return ("設 \\(a\\) 為實數。\\(%s'\\left(a\\right)=\\lim_{x\\to a}\\frac{%s(x)-%s(a)}{x-a}=%s\\)。"
            "故導函數為 \\(%s'\\left(x\\right)=%s\\)。" % (symbol, symbol, symbol, lx(df.subs(X, A_SYM)), symbol, lx(df)))


def gen_ex4(rng, source, original):
    f = X ** 3 + 2 * X ** 2 if original else nonzero(rng, 1, 3) * X ** 3 + nonzero(rng, -4, 4) * X ** 2 + rng.randint(-3, 3) * X
    text = None if original else "求函數 \\(f\\left(x\\right)=" + pm(f) + "\\) 的導函數。"
    parts = [part("p1", "導函數 f'(x)", lx(derivative(f)), "expression")]
    return text, parts, [
        "用導數定義 \\(f'(a)=\\lim_{x\\to a}\\frac{f(x)-f(a)}{x-a}\\)。",
        "利用立方差與平方差因式分解，約去 \\(x-a\\)。",
        "取極限得到 \\(f'(a)\\)，再把 \\(a\\) 換成 \\(x\\)。",
    ], definition_solution(f)


def gen_pr4(rng, source, original):
    f = 3 * X ** 2 + 4 * X if original else nonzero(rng, 1, 5) * X ** 2 + nonzero(rng, -6, 6) * X + rng.randint(-5, 5)
    text = None if original else "求函數 \\(f\\left(x\\right)=" + pm(f) + "\\) 的導函數。"
    parts = [part("p1", "導函數 f'(x)", lx(derivative(f)), "expression")]
    return text, parts, [
        "用導數定義計算 \\(f'(a)\\)。",
        "展開分子並提出公因式 \\(x-a\\) 約分。",
        "取極限後把 \\(a\\) 換成 \\(x\\)。",
    ], definition_solution(f)


def gen_ex5(rng, source, original):
    c = 1 if original else rng.choice(list(range(1, 21)))
    f = c * sp.sqrt(X)
    df = sp.simplify(sp.diff(f, X))
    text = None if original else "求函數 \\(f\\left(x\\right)=" + ("" if c == 1 else str(c)) + "\\sqrt[]{x}\\)（\\(x>0\\)）的導函數。"
    parts = [part("p1", "導函數 f'(x)", lx(df), "expression")]
    solution = ("\\(f'\\left(a\\right)=\\lim_{x\\to a}\\frac{%s\\sqrt{x}-%s\\sqrt{a}}{x-a}=\\frac{%s}{\\sqrt{x}+\\sqrt{a}}\\to\\frac{%s}{2\\sqrt{a}}\\)。"
                "故 \\(f'\\left(x\\right)=%s\\)。" % ("" if c == 1 else str(c), "" if c == 1 else str(c), lx(c), lx(c), lx(df)))
    return text, parts, [
        "寫出導數定義的差商。",
        "分子分母同乘 \\(\\sqrt{x}+\\sqrt{a}\\) 有理化，並利用平方差。",
        "約去 \\(x-a\\) 後取極限。",
    ], solution


def gen_pr5(rng, source, original):
    c = 1 if original else rng.choice([v for v in range(-12, 21) if v != 0])
    f = c / X
    df = sp.simplify(sp.diff(f, X))
    text = None if original else "求函數 \\(f\\left(x\\right)=" + lx(f) + "\\)（\\(x\\ne 0\\)）的導函數。"
    parts = [part("p1", "導函數 f'(x)", lx(df), "expression")]
    solution = ("\\(f'\\left(a\\right)=\\lim_{x\\to a}\\frac{%s-%s}{x-a}=\\lim_{x\\to a}\\frac{-%s}{xa}=-%s\\)。"
                "故 \\(f'\\left(x\\right)=%s\\)。" % (lx(c / X), lx(c / A_SYM), lx(c), lx(c / A_SYM ** 2), lx(df)))
    return text, parts, [
        "寫出導數定義的差商。",
        "分子通分後約去 \\(x-a\\)。",
        "取極限後把 \\(a\\) 換成 \\(x\\)。",
    ], solution


def gen_ex6(rng, source, original):
    f = 2 * X ** 3 - 3 * X ** 2 - 5 * X + 4 if original else random_poly(rng, 3, lead=nonzero(rng, 1, 4))
    return derivative_function_question(f, pm(f), [
        "多項式逐項微分。",
        "\\((x^n)'=nx^{n-1}\\)，常數的導數為 0。",
        "常數倍可以提到微分外。",
    ], original)


def gen_pr6(rng, source, original):
    f = 2 * X ** 4 + X ** 3 - 3 * X ** 2 + 4 * X - 8 if original else random_poly(rng, 4, lead=nonzero(rng, 1, 3))
    return derivative_function_question(f, pm(f), [
        "多項式逐項微分。",
        "\\((x^n)'=nx^{n-1}\\)，常數的導數為 0。",
        "整理各項係數。",
    ], original)


def gen_ex7(rng, source, original):
    if original:
        f, g = X ** 2 - 1, X ** 2 + X - 3
    else:
        f = X ** 2 + rng.randint(-4, 4)
        g = X ** 2 + nonzero(rng, -4, 4) * X + nonzero(rng, -5, 5)
    h = sp.expand(f * g)
    dh = derivative(h)
    text = None if original else "求函數 \\(h\\left(x\\right)=\\left(" + pm(f) + "\\right)\\left(" + pm(g) + "\\right)\\) 的導函數。"
    parts = [part("p1", "導函數 h'(x)", lx(dh), "expression")]
    solution = ("\\(h'\\left(x\\right)=\\left(%s\\right)\\left(%s\\right)+\\left(%s\\right)\\left(%s\\right)=%s\\)。"
                % (lx(derivative(f)), pm(g), pm(f), lx(derivative(g)), lx(dh)))
    return text, parts, [
        "使用乘積的微分公式 \\((fg)'=f'g+fg'\\)。",
        "分別求兩個因式的導函數。",
        "展開後合併同類項。",
    ], solution


def gen_pr7(rng, source, original):
    if original:
        f, g, a = X ** 2 + 3 * X, X ** 3 + 2 * X ** 2 - X + 3, 1
    else:
        f = X ** 2 + nonzero(rng, -4, 4) * X
        g = X ** 3 + rng.randint(-3, 3) * X ** 2 + nonzero(rng, -4, 4) * X + rng.randint(-4, 4)
        a = nonzero(rng, -2, 2)
    value = derivative(f * g).subs(X, a)
    text = None if original else ("已知函數 \\(h\\left(x\\right)=\\left(" + pm(f) + "\\right)\\left(" + pm(g)
                                  + "\\right)\\)，求 \\(h'\\left(" + str(a) + "\\right)\\) 的值。")
    parts = [part("p1", "h'(%d)" % a, lx(value))]
    solution = ("\\(h'\\left(x\\right)=\\left(%s\\right)\\left(%s\\right)+\\left(%s\\right)\\left(%s\\right)\\)，"
                "代入 \\(x=%d\\) 得 \\(h'\\left(%d\\right)=%s\\)。"
                % (lx(derivative(f)), pm(g), pm(f), lx(derivative(g)), a, a, lx(value)))
    return text, parts, [
        "使用乘積的微分公式。",
        "求出 \\(h'(x)\\) 後代入指定的 \\(x\\)。",
        "也可以先展開成多項式再微分。",
    ], solution


def gen_ex8(rng, source, original):
    if original:
        f, g = X ** 2 - 1, X ** 2 + X + 1
    else:
        f = X ** 2 + rng.choice([-4, -1, 1, 4, 2])
        g = X ** 2 + nonzero(rng, -3, 3) * X + rng.randint(1, 5)
    h = f / g
    dh = sp.factor(sp.together(sp.diff(h, X)))
    text = None if original else "求函數 \\(h\\left(x\\right)=\\frac{" + pm(f) + "}{" + pm(g) + "}\\) 的導函數。"
    parts = [part("p1", "導函數 h'(x)", lx(dh), "expression")]
    numerator = sp.expand(derivative(f) * g - f * derivative(g))
    solution = ("\\(h'\\left(x\\right)=\\frac{\\left(%s\\right)\\left(%s\\right)-\\left(%s\\right)\\left(%s\\right)}{\\left(%s\\right)^{2}}=\\frac{%s}{\\left(%s\\right)^{2}}\\)。"
                % (lx(derivative(f)), pm(g), pm(f), lx(derivative(g)), pm(g), pm(numerator), pm(g)))
    return text, parts, [
        "使用商的微分公式 \\(\\left(\\frac{f}{g}\\right)'=\\frac{f'g-fg'}{g^{2}}\\)。",
        "分子注意減號後要變號。",
        "展開分子並合併同類項。",
    ], solution


def gen_pr8(rng, source, original):
    if original:
        g, c, a = X ** 2 + 1, 1, 1
    else:
        g = X ** 2 + rng.randint(1, 5)
        c = nonzero(rng, 1, 3)
        a = nonzero(rng, -3, 3)
    h = c * X / g
    value = sp.simplify(sp.diff(h, X).subs(X, a))
    text = None if original else ("已知函數 \\(h\\left(x\\right)=" + lx(h) + "\\)，求 \\(h'\\left(" + str(a) + "\\right)\\) 的值。")
    parts = [part("p1", "h'(%d)" % a, lx(value))]
    solution = "\\(h'\\left(x\\right)=%s\\)，代入 \\(x=%d\\) 得 \\(h'\\left(%d\\right)=%s\\)。" % (
        lx(sp.factor(sp.together(sp.diff(h, X)))), a, a, lx(value))
    return text, parts, [
        "使用商的微分公式。",
        "求出 \\(h'(x)\\)。",
        "代入指定的 \\(x\\) 計算數值。",
    ], solution


def _reciprocal_quadratic(rng, original, key):
    if original:
        p, q = (4, 3) if key == "ex9" else (1, 1)
    else:
        p = rng.randint(1, 6)
        q = rng.randint(1, 6)
    g = p * X ** 2 + q
    h = 1 / g
    dh = sp.together(sp.diff(h, X))
    text = None if original else "求函數 \\(h\\left(x\\right)=\\frac{1}{" + pm(g) + "}\\) 的導函數。"
    parts = [part("p1", "導函數 h'(x)", lx(dh), "expression")]
    solution = "\\(h'\\left(x\\right)=\\frac{-\\left(%s\\right)}{\\left(%s\\right)^{2}}=%s\\)。" % (lx(derivative(g)), pm(g), lx(dh))
    return text, parts, [
        "把函數看成 \\(\\frac{1}{g(x)}\\)，使用商的微分公式。",
        "分子常數的導數為 0。",
        "整理分子的符號。",
    ], solution


def gen_ex9(rng, source, original):
    return _reciprocal_quadratic(rng, original, "ex9")


def gen_pr9(rng, source, original):
    return _reciprocal_quadratic(rng, original, "pr9")


def _composition(rng, original, key):
    if original:
        f, n = (X ** 2 + 3 * X + 4, 7) if key == "ex10" else (3 * X + 2, 5)
    elif key == "ex10":
        f, n = X ** 2 + nonzero(rng, -4, 4) * X + rng.randint(1, 5), rng.randint(3, 9)
    else:
        f, n = nonzero(rng, 1, 5) * X + nonzero(rng, -4, 4), rng.randint(3, 9)
    g = X ** n
    composite = f ** n
    d = sp.factor(sp.diff(composite, X))
    answer = lx(sp.Mul(n, f ** (n - 1), derivative(f), evaluate=False))
    text = None if original else ("已知函數 \\(f\\left(x\\right)=" + pm(f) + ",\\ g\\left(x\\right)=x^{" + str(n)
                                  + "}\\)，求合成函數 \\(\\left(g\\circ f\\right)\\left(x\\right)\\) 的導函數。")
    parts = [part("p1", "導函數 (g∘f)'(x)", answer, "expression")]
    solution = ("利用連鎖律，\\(\\left(g\\circ f\\right)'\\left(x\\right)=g'\\left(f\\left(x\\right)\\right)f'\\left(x\\right)\\)。"
                "\\(g'\\left(x\\right)=%dx^{%d}\\)，\\(f'\\left(x\\right)=%s\\)，所以 "
                "\\(\\left(g\\circ f\\right)'\\left(x\\right)=%d\\left(%s\\right)^{%d}\\left(%s\\right)\\)。"
                % (n, n - 1, lx(derivative(f)), n, pm(f), n - 1, lx(derivative(f))))
    return text, parts, [
        "連鎖律：\\((g\\circ f)'(x)=g'(f(x))f'(x)\\)。",
        "先求外層函數 \\(g\\) 的導函數，再代入 \\(f(x)\\)。",
        "最後乘上內層函數的導函數 \\(f'(x)\\)。",
    ], solution


def gen_ex10(rng, source, original):
    return _composition(rng, original, "ex10")


def gen_pr10(rng, source, original):
    return _composition(rng, original, "pr10")


def _power_of_inner(rng, original, key):
    if original:
        inner, n = (X ** 2 + X + 1, 3) if key == "ex11" else (2 * X - 3, 8)
    elif key == "ex11":
        inner, n = X ** 2 + nonzero(rng, -4, 4) * X + rng.randint(1, 5), rng.randint(2, 6)
    else:
        inner, n = nonzero(rng, 1, 4) * X + nonzero(rng, -5, 5), rng.randint(4, 10)
    d_inner = derivative(inner)
    coefficient = n
    answer_expr = sp.Mul(sp.expand(n * d_inner), inner ** (n - 1), evaluate=False)
    answer = lx(answer_expr)
    text = None if original else "求函數 \\(h\\left(x\\right)=\\left(" + pm(inner) + "\\right)^{" + str(n) + "}\\) 的導函數。"
    parts = [part("p1", "導函數 h'(x)", answer, "expression")]
    if sp.expand(d_inner).is_number or len(sp.Add.make_args(sp.expand(d_inner))) == 1:
        factor_text = lx(sp.expand(coefficient * d_inner))
    else:
        factor_text = "%d\\left(%s\\right)" % (n, lx(d_inner))
    solution = ("令 \\(f\\left(x\\right)=%s,\\ g\\left(x\\right)=x^{%d}\\)，則 \\(h=g\\circ f\\)。"
                "\\(h'\\left(x\\right)=%d\\left(%s\\right)^{%d}\\left(%s\\right)=%s\\left(%s\\right)^{%d}\\)。"
                % (pm(inner), n, n, pm(inner), n - 1, lx(d_inner), factor_text, pm(inner), n - 1))
    return text, parts, [
        "把函數看成內層函數與 \\(x^{%d}\\) 的合成。" % n,
        "連鎖律：先對外層微分，保留內層。",
        "再乘上內層函數的導函數。",
    ], solution


def gen_ex11(rng, source, original):
    return _power_of_inner(rng, original, "ex11")


def gen_pr11(rng, source, original):
    return _power_of_inner(rng, original, "pr11")


def gen_ex12(rng, source, original):
    if original:
        inner, m, lin, k, a = X ** 2 - X + 1, 10, X - 2, 20, 1
    else:
        a = rng.randint(-2, 3)
        # Keep both bases equal to 1 or -1 at the evaluation point, as in the textbook.
        inner = X ** 2 + nonzero(rng, -3, 3) * X
        inner = inner + rng.choice([-1, 1]) - inner.subs(X, a)
        m = rng.randint(4, 12)
        root = a - rng.choice([-1, 1])
        lin = X - root
        k = rng.randint(5, 25)
    h = inner ** m * lin ** k
    value = sp.diff(h, X).subs(X, a)
    text = None if original else ("已知函數 \\(h\\left(x\\right)=\\left(" + pm(inner) + "\\right)^{" + str(m)
                                  + "}\\left(" + pm(lin) + "\\right)^{" + str(k) + "}\\)，求 \\(h'\\left(" + str(a) + "\\right)\\) 的值。")
    parts = [part("p1", "h'(%d)" % a, lx(value))]
    solution = ("利用乘積公式與連鎖律，\\(h'\\left(x\\right)=%d\\left(%s\\right)^{%d}\\left(%s\\right)\\left(%s\\right)^{%d}"
                "+\\left(%s\\right)^{%d}\\cdot %d\\left(%s\\right)^{%d}\\)，代入 \\(x=%d\\) 得 \\(h'\\left(%d\\right)=%s\\)。"
                % (m, pm(inner), m - 1, lx(derivative(inner)), pm(lin), k, pm(inner), m, k, pm(lin), k - 1, a, a, lx(value)))
    return text, parts, [
        "把函數看成兩個因式的乘積，使用乘積公式。",
        "每個因式再用連鎖律微分。",
        "代入指定的值，注意負數的奇次方為負。",
    ], solution


def gen_pr12(rng, source, original):
    if original:
        r, m, s, q, k, a = 1, 10, 2, 5, 30, 2
    else:
        a = rng.randint(0, 4)
        r = a - rng.choice([-1, 1])
        m = rng.randint(4, 12)
        s = rng.randint(1, 3)
        q = s * a - rng.choice([-1, 1])
        k = rng.randint(5, 30)
    f = (X - r) ** m
    h = (X - r) ** m * (s * X - q) ** k
    v1 = sp.diff(f, X).subs(X, a)
    v2 = sp.diff(h, X).subs(X, a)
    text = None if original else (
        "(1)已知函數 \\(f\\left(x\\right)=\\left(" + pm(X - r) + "\\right)^{" + str(m) + "}\\)，求 \\(f'\\left(" + str(a) + "\\right)\\) 的值。 "
        "(2)已知函數 \\(h\\left(x\\right)=\\left(" + pm(X - r) + "\\right)^{" + str(m) + "}\\left(" + pm(s * X - q) + "\\right)^{" + str(k)
        + "}\\)，求 \\(h'\\left(" + str(a) + "\\right)\\) 的值。")
    parts = [
        part("p1", "(1) f'(%d)" % a, lx(v1)),
        part("p2", "(2) h'(%d)" % a, lx(v2)),
    ]
    solution = ("(1) \\(f'\\left(x\\right)=%d\\left(%s\\right)^{%d}\\)，\\(f'\\left(%d\\right)=%s\\)。\n"
                "(2) \\(h'\\left(x\\right)=%d\\left(%s\\right)^{%d}\\left(%s\\right)^{%d}+\\left(%s\\right)^{%d}\\cdot %d\\cdot %d\\left(%s\\right)^{%d}\\)，"
                "\\(h'\\left(%d\\right)=%s\\)。"
                % (m, pm(X - r), m - 1, a, lx(v1), m, pm(X - r), m - 1, pm(s * X - q), k, pm(X - r), m, k, s, pm(s * X - q), k - 1, a, lx(v2)))
    return text, parts, [
        "(1) 使用連鎖律微分 \\((x-r)^m\\)。",
        "(2) 使用乘積公式，兩個因式各用連鎖律。",
        "代入指定的值計算。",
    ], solution


# ---------------------------------------------------------------------------
# 高階導函數
# ---------------------------------------------------------------------------

def _higher_orders(rng, original, key):
    if original:
        f = X ** 3 + X ** 2 - 2 * X + 3 if key == "ex13" else X ** 4 + 5 * X + 6
    else:
        f = random_poly(rng, rng.choice([3, 4]), lead=nonzero(rng, 1, 3))
    ds = [derivative(f, order=k) for k in range(1, 5)]
    text = None if original else ("已知函數 \\(f\\left(x\\right)=" + pm(f)
                                  + "\\)，求 \\(f'\\left(x\\right),\\ f''\\left(x\\right),\\ f'''\\left(x\\right),\\ f^{\\left(4\\right)}\\left(x\\right)\\)。")
    parts = [
        part("d1", "f'(x)", lx(ds[0]), "expression"),
        part("d2", "f''(x)", lx(ds[1]), "expression"),
        part("d3", "f'''(x)", lx(ds[2]), "expression"),
        part("d4", "f⁽⁴⁾(x)", lx(ds[3]), "expression"),
    ]
    solution = "\\(f'\\left(x\\right)=%s,\\ f''\\left(x\\right)=%s,\\ f'''\\left(x\\right)=%s,\\ f^{\\left(4\\right)}\\left(x\\right)=%s\\)。" % tuple(lx(d) for d in ds)
    return text, parts, [
        "先求一階導函數 \\(f'(x)\\)。",
        "二階導函數是 \\(f'(x)\\) 的導函數，依此類推。",
        "常數的導數為 0。",
    ], solution


def gen_ex13(rng, source, original):
    return _higher_orders(rng, original, "ex13")


def gen_pr13(rng, source, original):
    return _higher_orders(rng, original, "pr13")


def taylor_terms(coeffs, c):
    pieces = []
    shift = "x" if c == 0 else "\\left(x" + signed(-c) + "\\right)"
    for k, value in enumerate(coeffs):
        value = sp.nsimplify(value)
        if value == 0:
            continue
        if k == 0:
            pieces.append(lx(value))
            continue
        power = shift if k == 1 else shift + "^{%d}" % k
        magnitude = abs(value)
        body = power if magnitude == 1 else lx(magnitude) + power
        if not pieces:
            pieces.append(("-" if value < 0 else "") + body)
        else:
            pieces.append(("+" if value > 0 else "-") + body)
    return "".join(pieces) or "0"


def taylor_form(degree, c):
    shift = "x" if c == 0 else "\\left(x" + ("+%d" % -c if c < 0 else "-%d" % c) + "\\right)"
    pieces = ["a_{0}"]
    for k in range(1, degree + 1):
        pieces.append("a_{%d}%s%s" % (k, shift, "" if k == 1 else "^{%d}" % k))
    return "+".join(pieces)


def _taylor(rng, original, key, degree=3, with_parts=False):
    if original:
        if key == "ex14":
            f, c = X ** 3 - 10 * X ** 2 + 24 * X + 1, 1
        elif key == "pr14":
            f, c = X ** 3 - X ** 2 - X + 1, 2
        else:
            f, c = 2 * X ** 3 - 9 * X ** 2 + 6 * X + 5, 1
    else:
        f = random_poly(rng, degree, lead=nonzero(rng, -3, 3), low=-10, high=10)
        c = nonzero(rng, -3, 3)
    coeffs = [sp.diff(f, X, k).subs(X, c) / sp.factorial(k) for k in range(degree + 1)]
    expansion = taylor_terms(coeffs, c)
    return f, c, coeffs, expansion


def gen_ex14(rng, source, original):
    f, c, coeffs, expansion = _taylor(rng, original, "ex14")
    text = None if original else "將 \\(f\\left(x\\right)=" + pm(f) + "\\) 表成 \\(" + taylor_form(3, c) + "\\) 的形式。"
    parts = [
        part("a0", "a₀", lx(coeffs[0])),
        part("a1", "a₁", lx(coeffs[1])),
        part("a2", "a₂", lx(coeffs[2])),
        part("a3", "a₃", lx(coeffs[3])),
        part("form", "展開式", expansion, "expression"),
    ]
    solution = ("\\(a_0=f\\left(%d\\right)=%s,\\ a_1=f'\\left(%d\\right)=%s,\\ a_2=\\frac{f''\\left(%d\\right)}{2}=%s,\\ "
                "a_3=\\frac{f'''\\left(%d\\right)}{6}=%s\\)。故 \\(f\\left(x\\right)=%s\\)。"
                % (c, lx(coeffs[0]), c, lx(coeffs[1]), c, lx(coeffs[2]), c, lx(coeffs[3]), expansion))
    return text, parts, [
        "把等式兩邊逐次微分。",
        "\\(a_k=\\frac{f^{(k)}(c)}{k!}\\)。",
        "代入 \\(x=c\\) 求出各係數。",
    ], solution


def gen_pr14(rng, source, original):
    f, c, coeffs, expansion = _taylor(rng, original, "pr14")
    text = None if original else "將 \\(f\\left(x\\right)=" + pm(f) + "\\) 表成 \\(" + taylor_form(3, c) + "\\) 的形式。"
    parts = [
        part("a0", "a₀", lx(coeffs[0])),
        part("a1", "a₁", lx(coeffs[1])),
        part("a2", "a₂", lx(coeffs[2])),
        part("a3", "a₃", lx(coeffs[3])),
        part("form", "展開式", expansion, "expression"),
    ]
    solution = ("\\(a_0=f\\left(%d\\right)=%s,\\ a_1=f'\\left(%d\\right)=%s,\\ a_2=\\frac{f''\\left(%d\\right)}{2}=%s,\\ "
                "a_3=\\frac{f'''\\left(%d\\right)}{6}=%s\\)。故 \\(f\\left(x\\right)=%s\\)。"
                % (c, lx(coeffs[0]), c, lx(coeffs[1]), c, lx(coeffs[2]), c, lx(coeffs[3]), expansion))
    return text, parts, [
        "把等式兩邊逐次微分。",
        "\\(a_k=\\frac{f^{(k)}(c)}{k!}\\)。",
        "代入指定的中心點求出各係數。",
    ], solution


# ---------------------------------------------------------------------------
# 導數的應用：切線
# ---------------------------------------------------------------------------

def _product_tangent(rng, original, key):
    if original:
        if key == "ex15":
            f1, f2, n, a = X - 1, 2 * X - 5, 3, 2
        elif key == "pr15":
            f1, f2, n, a = X, X - 3, 5, 2
        else:
            f1, f2, n, a = 1 + X, 1 - X, 3, 0
    else:
        a = rng.randint(-2, 3)
        f1 = X + rng.randint(-3, 3) if key != "basic7" else rng.choice([1, -1]) * X + rng.randint(1, 3)
        f2 = nonzero(rng, 1, 3) * X + rng.randint(-5, 5)
        n = rng.choice([3, 4, 5])
    f = f1 * f2 ** n
    slope, value, line = tangent_at(f, a)
    lead = "求函數" if key == "basic7" else "在函數"
    text = None if original else (lead + " \\(f\\left(x\\right)=\\left(" + pm(f1) + "\\right)\\left(" + pm(f2) + "\\right)^{" + str(n)
                                  + "}\\) 的圖形上，" + ("以點" if key == "basic7" else "求以點") + " \\(P" + point(a, value) + "\\) 為切點的切線方程式。")
    parts = [part("p1", "切線方程式", line, "line")]
    solution = ("\\(f'\\left(%d\\right)=%s\\)，切線通過 \\(P%s\\)，方程式為 \\(%s\\)，即 \\(%s\\)。"
                % (a, lx(slope), point(a, value), point_slope(slope, a, value), line))
    return text, parts, [
        "用乘積公式與連鎖律求 \\(f'(x)\\)。",
        "代入切點的 \\(x\\) 坐標得到切線斜率。",
        "用點斜式寫出切線方程式。",
    ], solution


def gen_ex15(rng, source, original):
    return _product_tangent(rng, original, "ex15")


def gen_pr15(rng, source, original):
    return _product_tangent(rng, original, "pr15")


def gen_basic7(rng, source, original):
    return _product_tangent(rng, original, "basic7")


def gen_ex16(rng, source, original):
    if original:
        f, m = 2 * X ** 3 + 3 * X ** 2 - 9 * X + 5, 3
        roots = [1, -2]
    else:
        r1, r2 = rng.sample(range(-4, 5), 2)
        lead = nonzero(rng, 1, 3)
        f = lead * X ** 3 + rng.randint(-4, 4) * X ** 2 + rng.randint(-6, 6) * X + rng.randint(-5, 5)
        df = derivative(f)
        # Adjust the linear coefficient so that both chosen points share one slope.
        f = f - df.coeff(X, 1) * X
        m = derivative(f).subs(X, r1)
        # Force f'(r2) = f'(r1): choose quadratic coefficient accordingly.
        quad = sp.Symbol("q")
        trial = lead * X ** 3 + quad * X ** 2 + f.coeff(X, 1) * X + f.coeff(X, 0)
        q_value = sp.solve(sp.Eq(sp.diff(trial, X).subs(X, r1), sp.diff(trial, X).subs(X, r2)), quad)[0]
        if not q_value.is_integer:
            lead = 1
            trial = X ** 3 + quad * X ** 2 + f.coeff(X, 1) * X + f.coeff(X, 0)
            q_value = sp.solve(sp.Eq(sp.diff(trial, X).subs(X, r1), sp.diff(trial, X).subs(X, r2)), quad)[0]
        f = trial.subs(quad, q_value)
        if not all(coef.is_integer for coef in sp.Poly(f, X).all_coeffs()):
            f = sp.expand(f * sp.denom(q_value))
        m = derivative(f).subs(X, r1)
        roots = [r1, r2]
    points = [point(r, f.subs(X, r)) for r in sorted(roots)]
    text = None if original else ("在函數 \\(f\\left(x\\right)=" + pm(f) + "\\) 的圖形上，已知以P為切點的切線斜率為" + lx(m) + "，求切點P的坐標。")
    parts = [part("p1", "切點 P 的坐標", "或".join(points), "points")]
    solution = ("設切點為 \\(\\left(a,f(a)\\right)\\)。\\(f'\\left(x\\right)=%s\\)，令 \\(f'(a)=%s\\)，解得 \\(a=%s\\)。"
                "切點為 \\(%s\\)。" % (lx(derivative(f)), lx(m), "\\) 或 \\(".join(str(r) for r in sorted(roots)), "\\) 或 \\(".join(points)))
    return text, parts, [
        "設切點的 \\(x\\) 坐標為 \\(a\\)。",
        "切線斜率等於 \\(f'(a)\\)，列出方程式。",
        "解出所有的 \\(a\\)，再求對應的函數值。",
    ], solution


def gen_pr16(rng, source, original):
    if original:
        p, q, m = -2, 2, 1
    else:
        p = nonzero(rng, -3, 3)
        q = rng.randint(-4, 5)
        m = nonzero(rng, -3, 3)
    # f = x^3 + a x^2 + b x passes through (p, q) and f'(p) = m.
    a_s, b_s = sp.symbols("a b")
    f = X ** 3 + a_s * X ** 2 + b_s * X
    sol = sp.solve([sp.Eq(f.subs(X, p), q), sp.Eq(sp.diff(f, X).subs(X, p), m)], [a_s, b_s], dict=True)[0]
    line_text = "%s-y%s=0" % (lx(m) + "x" if m not in (1, -1) else ("x" if m == 1 else "-x"), signed(q - m * p)) if q - m * p != 0 else None
    if line_text is None:
        line_text = ("x" if m == 1 else "-x" if m == -1 else lx(m) + "x") + "-y=0"
    text = None if original else ("已知函數 \\(f\\left(x\\right)=x^{3}+ax^{2}+bx\\) 的圖形和直線 \\(" + line_text
                                  + "\\) 相切於點 \\(" + point(p, q) + "\\)，求實數 \\(a,\\ b\\) 的值。")
    parts = [
        part("a", "a", lx(sol[a_s])),
        part("b", "b", lx(sol[b_s])),
    ]
    solution = ("切點在圖形上：\\(f\\left(%d\\right)=%d\\)。直線斜率為 %s，所以 \\(f'\\left(%d\\right)=%s\\)。"
                "聯立解得 \\(a=%s,\\ b=%s\\)。" % (p, q, lx(m), p, lx(m), lx(sol[a_s]), lx(sol[b_s])))
    return text, parts, [
        "切點在函數圖形上，代入得到一個方程式。",
        "相切表示切點處的導數等於直線的斜率。",
        "聯立兩個方程式解出 \\(a,\\ b\\)。",
    ], solution


def _external_tangents(f, px, py):
    a = sp.Symbol("t", real=True)
    slope = sp.diff(f, X)
    equation = sp.Eq((f.subs(X, a) - py), slope.subs(X, a) * (a - px))
    roots = sorted(set(sp.solve(equation, a)))
    lines = []
    for r in roots:
        m = sp.simplify(slope.subs(X, r))
        intercept = sp.simplify(sp.expand(f.subs(X, r) - m * r))
        lines.append(line_from(m, 0, intercept))
    return roots, lines


def _external_point(rng, original, key):
    if original:
        f, px, py = (X ** 2 - 2 * X + 2, 2, -2) if key == "ex17" else (-X ** 2 + 1, 1, 1)
    else:
        lead = rng.choice([1, -1, 2, -2])
        f = lead * X ** 2 + rng.randint(-4, 4) * X + rng.randint(-3, 3)
        # Choose two integer points of tangency so both tangent lines have integer coefficients.
        t1, t2 = rng.sample(range(-4, 5), 2)
        px = sp.Rational(t1 + t2, 2)
        py = f.subs(X, t1) + sp.diff(f, X).subs(X, t1) * (px - t1)
        if not (px.is_integer and py.is_integer):
            t2 = t1 + 2 if t1 + 2 <= 4 and t1 + 2 != t1 else t1 - 2
            px = sp.Rational(t1 + t2, 2)
            py = f.subs(X, t1) + sp.diff(f, X).subs(X, t1) * (px - t1)
    roots, lines = _external_tangents(f, px, py)
    text = None if original else ("已知 \\(P" + point(px, py) + "\\) 為二次函數 \\(f\\left(x\\right)=" + pm(f)
                                  + "\\) 圖形外一點，求過P點的切線方程式。")
    parts = [part("p1", "過 P 點的切線方程式（全部）", "或".join(lines), "lines")]
    solution = ("設切點為 \\(\\left(a,f(a)\\right)\\)，切線斜率為 \\(f'(a)\\)，也等於切點與 \\(P\\) 連線的斜率。"
                "解得 \\(a=%s\\)。切線方程式為 \\(%s\\)。" % ("\\) 或 \\(".join(lx(r) for r in roots), "\\) 與 \\(".join(lines)))
    return text, parts, [
        "設切點為 \\((a,f(a))\\)，切線斜率為 \\(f'(a)\\)。",
        "切線通過 \\(P\\)，用兩點斜率再表示一次斜率。",
        "解出所有切點，分別寫出切線方程式。",
    ], solution


def gen_ex17(rng, source, original):
    return _external_point(rng, original, "ex17")


def gen_pr17(rng, source, original):
    return _external_point(rng, original, "pr17")


# ---------------------------------------------------------------------------
# 導數的應用：一次估計
# ---------------------------------------------------------------------------

def _linear_estimate(rng, original, key):
    if original:
        if key == "ex18":
            f, c, x0 = X ** 3 - 10 * X ** 2 + 24 * X + 1, 1, Decimal("1.01")
        else:
            f, c, x0 = X ** 3 + X ** 2 + X + 1, 1, Decimal("0.97")
    else:
        f = random_poly(rng, 3, lead=nonzero(rng, 1, 2), low=-6, high=6)
        c = nonzero(rng, -2, 2)
        x0 = Decimal(c) + rng.choice([Decimal("0.01"), Decimal("0.02"), Decimal("-0.01"), Decimal("-0.02"), Decimal("-0.03"), Decimal("0.03")])
    slope = derivative(f).subs(X, c)
    value = f.subs(X, c)
    estimate = value + slope * (X - c)
    expanded = sp.expand(estimate)
    x0s = sp.Rational(str(x0))
    approx = estimate.subs(X, x0s)
    exact = f.subs(X, x0s)
    difference = abs(exact - approx)
    approx_d = exact_decimal(approx)
    exact_d = exact_decimal(exact)
    diff_d = abs(exact_d - approx_d)
    approx_places = max(2, decimal_places(approx_d))
    exact_places = decimal_places(exact_d)
    diff_places = decimal_places(diff_d)
    x0_text = format(x0, "f")
    text = None if original else (
        "設函數 \\(f\\left(x\\right)=" + pm(f) + "\\)。 (1) 求函數 \\(f\\left(x\\right)\\) 在 \\(x=" + str(c) + "\\) 附近的一次估計。 "
        "(2) 使用(1)，求 \\(f\\left(" + x0_text + "\\right)\\) 的近似值。 "
        "(3) 使用計算機計算 \\(f\\left(" + x0_text + "\\right)\\) 的精確值，並計算它與(2)求得的近似值相差多少？")
    point_form = "%s%s(x%s)" % (lx(value) + "+" if slope >= 0 else lx(value) + "-", "" if abs(slope) == 1 else lx(abs(slope)), signed(-c))
    if slope == 0:
        point_form = lx(value)
    parts = [
        part("p1", "(1) 在 x=%d 附近的一次估計" % c, lx(expanded), "expression", accepted_forms=[lx(expanded), point_form]),
        part("p2", "(2) f(%s) 的近似值" % x0_text, format(approx_d, "f"), "decimal", places=approx_places),
        part("p3_exact", "(3) f(%s) 的精確值" % x0_text, format(exact_d, "f"), "decimal", places=exact_places),
        part("p3_difference", "(3) 精確值與(2)近似值的差", format(diff_d, "f"), "decimal", places=diff_places),
    ]
    solution = ("(1) \\(f'\\left(x\\right)=%s\\)，一次估計為 \\(f\\left(%d\\right)+f'\\left(%d\\right)\\left(x%s\\right)=%s=%s\\)。\n"
                "(2) \\(f\\left(%s\\right)\\approx %s\\)。\n"
                "(3) 精確值 \\(f\\left(%s\\right)=%s\\)，與近似值相差 \\(%s\\)。"
                % (lx(derivative(f)), c, c, signed(-c), point_form, lx(expanded), x0_text, format(approx_d, "f"),
                   x0_text, format(exact_d, "f"), format(diff_d, "f")))
    return text, parts, [
        "一次估計為 \\(f(c)+f'(c)(x-c)\\)。",
        "把要估計的 \\(x\\) 代入一次估計式。",
        "精確值用計算機直接代入原函數，差取兩者之差的絕對值。",
    ], solution


def gen_ex18(rng, source, original):
    return _linear_estimate(rng, original, "ex18")


def gen_pr18(rng, source, original):
    return _linear_estimate(rng, original, "pr18")


def gen_ex19(rng, source, original):
    if original:
        n, k = 4, 5
    else:
        n = rng.randint(2, 12)
        k = rng.choice([3, 4, 5, 6])
    approx = 1 + sp.Rational(n, 10 ** k)
    approx_d = exact_decimal(approx)
    text = None if original else (
        "(1) 已知n為正整數，且 \\(f\\left(x\\right)=\\left(1+x\\right)^{n}\\)，求 \\(f\\left(x\\right)\\) 在 \\(x=0\\) 附近的一次估計。 "
        "(2) 利用(1)，求 \\(\\left(1+10^{-%d}\\right)^{%d}\\) 的近似值。" % (k, n))
    parts = [
        part("p1", "(1) 在 x=0 附近的一次估計", "1+n*x", "expression"),
        part("p2", "(2) 近似值", format(approx_d, "f"), "decimal", places=k),
    ]
    solution = ("(1) \\(f'\\left(x\\right)=n\\left(1+x\\right)^{n-1}\\)，一次估計為 \\(f(0)+f'(0)x=1+nx\\)。\n"
                "(2) \\(\\left(1+10^{-%d}\\right)^{%d}\\approx 1+%d\\times 10^{-%d}=%s\\)。" % (k, n, n, k, format(approx_d, "f")))
    return text, parts, [
        "用連鎖律求 \\(f'(x)\\)。",
        "一次估計為 \\(f(0)+f'(0)x\\)。",
        "\\(10^{-%d}\\) 很接近 0，代入一次估計式。" % k,
    ], solution


def gen_pr19(rng, source, original):
    if original:
        principal, rate, years = 1, Decimal("1.2"), 6
    else:
        principal = rng.choice([1, 2, 5, 10])
        rate = rng.choice([Decimal("1.2"), Decimal("1.5"), Decimal("0.8"), Decimal("2.5"), Decimal("1.8")])
        years = rng.randint(3, 10)
    r = sp.Rational(str(rate)) / 100
    approx = principal * (1 + years * r)
    approx_d = exact_decimal(approx)
    text = None if original else ("將本金 \\(%d\\) 萬元存入銀行，年利率%s％，每年複利計息一次，使用一次估計的方法估算存滿 \\(%d\\) 年的本利和。"
                                  % (principal, format(rate, "f"), years))
    parts = [part("p1", "本利和的估計值（萬元）", format(approx_d.normalize(), "f"), "decimal", places=max(3, decimal_places(approx_d)), unit="萬元")]
    solution = ("本利和為 \\(%d\\left(1+%s\\right)^{%d}\\)。由 \\(\\left(1+x\\right)^{%d}\\approx 1+%dx\\)，"
                "本利和約為 \\(%d\\left(1+%d\\times %s\\right)=%s\\)（萬元）。"
                % (principal, lx(r), years, years, years, principal, years, lx(r), format(approx_d.normalize(), "f")))
    return text, parts, [
        "複利本利和為本金乘以 \\((1+r)^n\\)。",
        "利率 \\(r\\) 很接近 0，使用 \\((1+x)^n\\approx 1+nx\\)。",
        "代入年數與利率計算。",
    ], solution


# ---------------------------------------------------------------------------
# 導數的應用：運動
# ---------------------------------------------------------------------------

def gen_ex20(rng, source, original):
    if original:
        height, g = Decimal("44.1"), Decimal("4.9")
    else:
        g = Decimal("4.9")
        t_land = rng.choice([sp.Rational(k, 2) for k in range(2, 17)])
        height = g * exact_decimal(t_land) ** 2
    t_land = sp.sqrt(sp.Rational(str(height)) / sp.Rational(str(g)))
    s = sp.Rational(str(g)) * T ** 2
    speed = sp.diff(s, T).subs(T, t_land)
    accel = sp.diff(s, T, 2)
    text = None if original else (
        "已知一物體從%s公尺的高處自由落下，經過t秒後落下的距離為 \\(s\\left(t\\right)=4.9t^{2}\\)（公尺），回答下列問題。 "
        "(1)該物體著地時的秒數為 秒。 (2)求該物體著地時的瞬時速度及瞬時加速度。" % format(height.normalize(), "f"))
    parts = [
        part("p1", "(1) 著地時的秒數", lx(t_land), "quantity", unit="秒"),
        part("p2_speed", "(2) 著地時的瞬時速度（公尺／秒）", format(exact_decimal(speed).normalize(), "f"), "quantity", unit="公尺／秒"),
        part("p2_acceleration", "(2) 著地時的瞬時加速度（公尺／秒²）", format(exact_decimal(accel).normalize(), "f"), "quantity", unit="公尺／秒²"),
    ]
    solution = ("(1) 令 \\(4.9t^{2}=%s\\)，得 \\(t=%s\\)（負不合）。\n"
                "(2) \\(s'\\left(t\\right)=9.8t,\\ s''\\left(t\\right)=9.8\\)。著地時瞬時速度 \\(s'\\left(%s\\right)=%s\\) 公尺／秒，"
                "瞬時加速度 \\(s''\\left(%s\\right)=9.8\\) 公尺／秒²。"
                % (format(height.normalize(), "f"), lx(t_land), lx(t_land),
                   format(exact_decimal(speed).normalize(), "f"), lx(t_land)))
    return text, parts, [
        "著地時落下距離等於高度。",
        "瞬時速度是位置函數的一階導函數。",
        "瞬時加速度是位置函數的二階導函數。",
    ], solution


def gen_pr20(rng, source, original):
    if original:
        v0, t0 = 50, 2
    else:
        v0 = rng.choice([20, 30, 40, 49, 60, 98])
        t0 = rng.randint(1, 6)
    s = v0 * T - sp.Rational("4.9") * T ** 2
    speed = sp.diff(s, T).subs(T, t0)
    accel = sp.diff(s, T, 2)
    text = None if original else ("已知某質點作直線運動時，時間t秒的位置函數為 \\(s\\left(t\\right)=" + format(v0) + "t-4.9t^{2}\\)（公尺），"
                                  "求此質點在 \\(t=" + str(t0) + "\\) 的瞬時速度及瞬時加速度。")
    parts = [
        part("speed", "瞬時速度（公尺／秒）", format(exact_decimal(speed).normalize(), "f")),
        part("acceleration", "瞬時加速度（公尺／秒²）", format(exact_decimal(accel).normalize(), "f")),
    ]
    solution = ("\\(s'\\left(t\\right)=%d-9.8t,\\ s''\\left(t\\right)=-9.8\\)。\\(s'\\left(%d\\right)=%s\\) 公尺／秒，"
                "瞬時加速度為 \\(-9.8\\) 公尺／秒²。" % (v0, t0, format(exact_decimal(speed).normalize(), "f")))
    return text, parts, [
        "瞬時速度是 \\(s'(t)\\)。",
        "瞬時加速度是 \\(s''(t)\\)。",
        "代入指定的時間。",
    ], solution


# ---------------------------------------------------------------------------
# 章末：觀念澄清
# ---------------------------------------------------------------------------

def _true_false(statement, answer, solution, hints):
    parts = [part("p1", "判斷（○ 或 ×）", answer, "true_false", choices=TRUE_FALSE)]
    return None, parts, hints, solution


def gen_tf1(rng, source, original):
    if original:
        a, wrong = 2, False
    else:
        a = rng.randint(-3, 5)
        wrong = rng.random() < 0.5
    point_text = str(a)
    if wrong:
        statement = "\\(f'\\left(%s\\right)=\\mathop{lim}\\limits_{x\\to %s}\\frac{f\\left(x\\right)+f\\left(%s\\right)}{x-%s}\\)" % (point_text, point_text, point_text, point_text)
        answer = "×"
        solution = "導數定義的分子是 \\(f(x)-f(%s)\\)，敘述寫成相加，所以錯誤。" % point_text
    else:
        statement = "\\(f'\\left(%s\\right)=\\mathop{lim}\\limits_{x\\to %s}\\frac{f\\left(x\\right)-f\\left(%s\\right)}{x-%s}\\)" % (point_text, point_text, point_text, point_text)
        answer = "○"
        solution = "這是導數 \\(f'(%s)\\) 的定義，所以正確。" % point_text
    text = None if original else "關於多項式函數 \\(f\\left(x\\right)\\)。下列敘述對的打「○」，錯的打「×」。 " + statement + "。"
    return _true_false(statement, answer, solution, [
        "回想導數在一點的定義。",
        "注意差商分子是函數值的差。",
        "與定義逐項比較。",
    ])


def gen_tf2(rng, source, original):
    if original:
        a, wrong = 2, False
    else:
        a = rng.randint(-3, 5)
        wrong = rng.random() < 0.5
    if wrong:
        statement = "以點 \\(\\left(%d,\\ f\\left(%d\\right)\\right)\\) 為切點的切線方程式為 \\(y-f\\left(%d\\right)=f\\left(%d\\right)\\left(x-%d\\right)\\)" % (a, a, a, a, a)
        answer = "×"
        solution = "切線斜率是 \\(f'(%d)\\)，敘述用了 \\(f(%d)\\)，所以錯誤。" % (a, a)
    else:
        statement = "以點 \\(\\left(%d,\\ f\\left(%d\\right)\\right)\\) 為切點的切線方程式為 \\(y-f\\left(%d\\right)=f'\\left(%d\\right)\\left(x-%d\\right)\\)" % (a, a, a, a, a)
        answer = "○"
        solution = "切線通過 \\((%d,f(%d))\\)，斜率為 \\(f'(%d)\\)，點斜式即為敘述中的方程式，所以正確。" % (a, a, a)
    text = None if original else "關於多項式函數 \\(f\\left(x\\right)\\)。下列敘述對的打「○」，錯的打「×」。 " + statement + "。"
    return _true_false(statement, answer, solution, [
        "切線的斜率等於切點處的導數。",
        "用點斜式寫出通過切點的直線。",
        "比較敘述中的斜率。",
    ])


def gen_tf3(rng, source, original):
    if original:
        a, wrong = 2, False
    else:
        a = rng.randint(-3, 5)
        wrong = rng.random() < 0.5
    if wrong:
        statement = "\\(f\\left(x\\right)\\) 在 \\(x=%d\\) 附近的一次估計為 \\(f'\\left(%d\\right)+f\\left(%d\\right)\\left(x-%d\\right)\\)" % (a, a, a, a)
        answer = "×"
        solution = "一次估計是 \\(f(%d)+f'(%d)(x-%d)\\)，敘述把 \\(f\\) 與 \\(f'\\) 對調，所以錯誤。" % (a, a, a)
    else:
        statement = "\\(f\\left(x\\right)\\) 在 \\(x=%d\\) 附近的一次估計為 \\(f\\left(%d\\right)+f'\\left(%d\\right)\\left(x-%d\\right)\\)" % (a, a, a, a)
        answer = "○"
        solution = "函數在 \\(x=%d\\) 附近的一次估計就是 \\(f(%d)+f'(%d)(x-%d)\\)，所以正確。" % (a, a, a, a)
    text = None if original else "關於多項式函數 \\(f\\left(x\\right)\\)。下列敘述對的打「○」，錯的打「×」。 " + statement + "。"
    return _true_false(statement, answer, solution, [
        "回想一次估計的公式。",
        "常數項是函數值，一次項係數是導數。",
        "比較敘述中的各項。",
    ])


def gen_tf4(rng, source, original):
    if original:
        radicand, claim_not = 3, True
    else:
        radicand = rng.choice([2, 3, 5, 6, 7])
        claim_not = rng.random() < 0.5
    word = "不可微分" if claim_not else "可微分"
    statement = "\\(f\\left(x\\right)\\) 在 \\(x=\\sqrt[]{%d}\\) 處%s" % (radicand, word)
    answer = "×" if claim_not else "○"
    solution = "多項式函數在每一個實數處都可微分，\\(\\sqrt{%d}\\) 是實數，所以 \\(f\\) 在 \\(x=\\sqrt{%d}\\) 處可微分。敘述%s。" % (
        radicand, radicand, "錯誤" if claim_not else "正確")
    text = None if original else "關於多項式函數 \\(f\\left(x\\right)\\)。下列敘述對的打「○」，錯的打「×」。 " + statement + "。"
    return _true_false(statement, answer, solution, [
        "多項式函數的導函數仍是多項式。",
        "判斷 \\(\\sqrt{%d}\\) 是否為實數。" % radicand,
        "多項式函數在所有實數處都可微分。",
    ])


# ---------------------------------------------------------------------------
# 章末：基礎題與進階題
# ---------------------------------------------------------------------------

def gen_basic1(rng, source, original):
    f = X ** 3 - 2 * X ** 2 + 5 * X - 4 if original else random_poly(rng, 3, lead=nonzero(rng, 1, 3))
    text = None if original else "已知 \\(f\\left(x\\right)=" + pm(f) + "\\)，求 \\(f'\\left(x\\right)\\) 與 \\(f''\\left(x\\right)\\)。"
    parts = [
        part("d1", "f'(x)", lx(derivative(f)), "expression"),
        part("d2", "f''(x)", lx(derivative(f, order=2)), "expression"),
    ]
    solution = "\\(f'\\left(x\\right)=%s,\\ f''\\left(x\\right)=%s\\)。" % (lx(derivative(f)), lx(derivative(f, order=2)))
    return text, parts, ["逐項微分求 \\(f'(x)\\)。", "再對 \\(f'(x)\\) 微分得到 \\(f''(x)\\)。", "整理係數。"], solution


def gen_basic2(rng, source, original):
    if original:
        f, g, a = X ** 2 + 1, X ** 2 + 2 * X - 1, 1
    else:
        f = X ** 2 + rng.randint(-3, 4)
        g = X ** 2 + nonzero(rng, -4, 4) * X + nonzero(rng, -4, 4)
        a = nonzero(rng, -2, 2)
    value = derivative(f * g).subs(X, a)
    text = None if original else ("已知函數 \\(f\\left(x\\right)=\\left(" + pm(f) + "\\right)\\left(" + pm(g) + "\\right)\\)，求 \\(f'\\left(" + str(a) + "\\right)\\) 的值。")
    parts = [part("p1", "f'(%d)" % a, lx(value))]
    solution = "利用乘積公式，\\(f'\\left(x\\right)=\\left(%s\\right)\\left(%s\\right)+\\left(%s\\right)\\left(%s\\right)\\)，\\(f'\\left(%d\\right)=%s\\)。" % (
        lx(derivative(f)), pm(g), pm(f), lx(derivative(g)), a, lx(value))
    return text, parts, ["使用乘積的微分公式。", "求出導函數。", "代入指定的值。"], solution


def gen_basic3(rng, source, original):
    if original:
        g, c, a = X ** 2 + X + 3, 1, 0
    else:
        g = X ** 2 + rng.randint(-3, 3) * X + rng.randint(1, 6)
        c = nonzero(rng, 1, 4)
        a = rng.randint(-2, 2)
        if g.subs(X, a) == 0:
            a = 0
    h = c * X / g
    value = sp.simplify(sp.diff(h, X).subs(X, a))
    text = None if original else ("已知函數 \\(f\\left(x\\right)=" + lx(h) + "\\)，求 \\(f'\\left(" + str(a) + "\\right)\\) 的值。")
    parts = [part("p1", "f'(%d)" % a, lx(value))]
    solution = "利用商的微分公式，\\(f'\\left(x\\right)=%s\\)，\\(f'\\left(%d\\right)=%s\\)。" % (lx(sp.factor(sp.together(sp.diff(h, X)))), a, lx(value))
    return text, parts, ["使用商的微分公式。", "求出導函數。", "代入指定的值。"], solution


def gen_basic4(rng, source, original):
    if original:
        c, n = 1, 2
    else:
        c = nonzero(rng, 1, 5)
        n = rng.randint(2, 5)
    h = c / X ** n
    dh = sp.simplify(sp.diff(h, X))
    text = None if original else "已知函數 \\(f\\left(x\\right)=" + lx(h) + "\\)，求 \\(f'\\left(x\\right)\\)。"
    parts = [part("p1", "f'(x)", lx(dh), "expression")]
    solution = "\\(f\\left(x\\right)=%sx^{-%d}\\)，\\(f'\\left(x\\right)=%s\\)。" % ("" if c == 1 else lx(c), n, lx(dh))
    return text, parts, ["把分式寫成負指數。", "使用 \\((x^n)'=nx^{n-1}\\)。", "再寫回分式。"], solution


def gen_basic5(rng, source, original):
    if original:
        f1, m, f2, k, a = X - 3, 5, X ** 2 - 5, 3, 2
    else:
        a = rng.randint(-2, 3)
        f1 = X - (a + rng.choice([-1, 1]))
        m = rng.randint(2, 6)
        f2 = X ** 2 - (a ** 2 + rng.choice([-1, 1]))
        k = rng.randint(2, 4)
    h = f1 ** m * f2 ** k
    value = sp.diff(h, X).subs(X, a)
    text = None if original else ("已知函數 \\(f\\left(x\\right)=\\left(" + pm(f1) + "\\right)^{" + str(m) + "}\\left(" + pm(f2) + "\\right)^{" + str(k)
                                  + "}\\)，求 \\(f'\\left(" + str(a) + "\\right)\\) 的值。")
    parts = [part("p1", "f'(%d)" % a, lx(value))]
    solution = "利用乘積公式與連鎖律求 \\(f'(x)\\)，代入 \\(x=%d\\) 得 \\(f'\\left(%d\\right)=%s\\)。" % (a, a, lx(value))
    return text, parts, ["使用乘積公式。", "兩個因式各用連鎖律微分。", "代入指定的值，注意負數的次方。"], solution


def gen_basic6(rng, source, original):
    if original:
        degree = 2
        f = A_SYM * X ** 2 + sp.Symbol("b") * X + sp.Symbol("c")
        shown = "ax^{2}+bx+c"
    else:
        degree = rng.choice([2, 3])
        if degree == 2:
            f = A_SYM * X ** 2 + sp.Symbol("b") * X + sp.Symbol("c")
            shown = "ax^{2}+bx+c"
        else:
            f = A_SYM * X ** 3 + sp.Symbol("b") * X ** 2 + sp.Symbol("c") * X + sp.Symbol("d")
            shown = "ax^{3}+bx^{2}+cx+d"
    order = degree + 1
    name = "f'''" if order == 3 else "f^{(4)}"
    label = "三階導函數 f'''(x)" if order == 3 else "四階導函數 f⁽⁴⁾(x)"
    text = None if original else "已知函數 \\(f\\left(x\\right)=" + shown + "\\)，求" + ("三" if order == 3 else "四") + "階導函數 \\(" + name + "\\left(x\\right)\\)。"
    parts = [part("p1", label, "0", "expression")]
    solution = "%d 次多項式逐次微分，第 %d 階導函數為 \\(%s\\left(x\\right)=0\\)。" % (degree, order, name)
    return text, parts, ["逐次微分。", "每微分一次，次數降低 1。", "常數的導數為 0。"], solution


def gen_basic8(rng, source, original):
    if original:
        f, m = X ** 3 - X + 3, 2
        roots = [-1, 1]
    else:
        r = rng.randint(1, 3)
        lead = rng.choice([1, 2])
        f = lead * X ** 3 + rng.randint(-3, 3) * X + rng.randint(-4, 4)
        m = derivative(f).subs(X, r)
        roots = [-r, r]
    lines = [line_from(m, r, f.subs(X, r)) for r in roots]
    text = None if original else "求函數 \\(f\\left(x\\right)=" + pm(f) + "\\) 圖形上斜率為 \\(" + lx(m) + "\\) 的切線方程式。"
    parts = [part("p1", "斜率為 %s 的切線方程式（全部）" % lx(m), "或".join(lines), "lines")]
    solution = ("\\(f'\\left(x\\right)=%s\\)，令 \\(f'(a)=%s\\)，得 \\(a=%s\\)。切線方程式為 \\(%s\\)。"
                % (lx(derivative(f)), lx(m), "\\) 或 \\(".join(str(r) for r in roots), "\\) 與 \\(".join(lines)))
    return text, parts, ["切線斜率等於切點處的導數。", "解出導數等於指定斜率的所有點。", "分別用點斜式寫出切線。"], solution


def gen_basic9(rng, source, original):
    parts = [
        part("p1", "(1) 直線 L 的方程式", "y=-3x+3", "line"),
        part("p2", "(2) 切點 B 的坐標", "(1,0)", "points"),
        part("p3", "(3) 圖形與 L 的所有交點坐標", "(1,0)或(-2,9)", "points"),
    ]
    solution = ("(1) 設切點 \\(B\\left(t,-t^{3}+1\\right)\\)，切線斜率為 \\(-3t^{2}\\)。切線通過 \\(A(0,3)\\)，"
                "得 \\(3+t^{3}-1=3t^{3}\\)，\\(t=1\\)。斜率為 \\(-3\\)，\\(L:y=-3x+3\\)。\n"
                "(2) \\(B\\left(1,0\\right)\\)。\n"
                "(3) 解 \\(-x^{3}+1=-3x+3\\)，即 \\((x-1)^{2}(x+2)=0\\)，交點為 \\((1,0)\\) 與 \\((-2,9)\\)。")
    return None, parts, [
        "設切點的 \\(x\\) 坐標為 \\(t\\)，寫出切線方程式。",
        "切線通過 \\(A\\)，代入求出 \\(t\\)。",
        "聯立函數與直線，解出所有交點；切點是重根。",
    ], solution


def gen_basic10(rng, source, original):
    f, c, coeffs, expansion = _taylor(rng, original, "basic10")
    x0 = Decimal(c) + Decimal("0.01")
    x0s = sp.Rational(str(x0))
    exact = exact_decimal(f.subs(X, x0s))
    rounded = exact.quantize(Decimal("0.01"))
    linear_value = coeffs[0] + coeffs[1] * sp.Rational("0.01")
    linear_d = exact_decimal(linear_value)
    x0_text = format(x0, "f")
    text = None if original else (
        "設函數 \\(f\\left(x\\right)=" + pm(f) + "\\)。 (1) 將 \\(f\\left(x\\right)\\) 表示為 \\(\\left(" + pm(X - c) + "\\right)\\) 的多項式。 "
        "(2) 利用(1)，求 \\(f\\left(" + x0_text + "\\right)\\) 的近似值到小數點以下第二位（第三位四捨五入）。 "
        "(3) 利用 \\(f\\left(x\\right)\\) 在 \\(x=" + str(c) + "\\) 附近的一次估計，求 \\(f\\left(" + x0_text + "\\right)\\) 的近似值。")
    parts = [
        part("p1", "(1) 表示為 (%s) 的多項式" % pm(X - c), expansion, "expression"),
        part("p2", "(2) f(%s) 到小數點以下第二位的近似值" % x0_text, format(rounded, "f"), "decimal", places=2),
        part("p3", "(3) 一次估計所得 f(%s) 的近似值" % x0_text, format(linear_d.normalize(), "f"), "decimal", places=max(2, decimal_places(linear_d))),
    ]
    solution = ("(1) \\(f\\left(x\\right)=%s\\)。\n(2) 代入 \\(x=%s\\)，得 %s，四捨五入到小數點以下第二位為 %s。\n"
                "(3) 一次估計取前兩項，\\(f\\left(%s\\right)\\approx %s\\)。"
                % (expansion, x0_text, format(exact, "f"), format(rounded, "f"), x0_text, format(linear_d.normalize(), "f")))
    return text, parts, [
        "利用 \\(a_k=\\frac{f^{(k)}(c)}{k!}\\) 展開。",
        "代入後依題意四捨五入。",
        "一次估計只取常數項與一次項。",
    ], solution


def gen_basic11(rng, source, original):
    if original:
        half, v = sp.Rational(1, 2), 2
    else:
        half = sp.Rational(rng.choice([1, 2, 3, 4]), 2)
        v = rng.randint(2, 9)
    s = -half * T ** 2 + v * T
    stop = sp.solve(sp.diff(s, T), T)[0]
    distance = s.subs(T, stop)
    text = None if original else ("在筆直公路上行駛的一輛汽車，從煞車到停車這段時間內，測得煞車後在t秒內前進的距離為 \\(s\\left(t\\right)="
                                  + lx(-half) + "t^{2}+" + str(v) + "t\\) 公尺。試問此輛汽車在煞車後前進多少公尺才停止？")
    parts = [part("p1", "停止前前進的距離（公尺）", lx(distance), "quantity", unit="公尺")]
    solution = "速度 \\(s'\\left(t\\right)=%s\\)。停止時速度為 0，\\(t=%s\\)。前進距離 \\(s\\left(%s\\right)=%s\\) 公尺。" % (
        lx(sp.diff(s, T)), lx(stop), lx(stop), lx(distance))
    return text, parts, ["速度是距離函數的導函數。", "停止時速度為 0，求出時間。", "把時間代回距離函數。"], solution


def gen_adv12(rng, source, original):
    if original:
        df, x0, y0 = 2 * X + 3, 1, 2
    else:
        df = nonzero(rng, 1, 4) * X + nonzero(rng, -5, 5)
        x0 = rng.randint(-3, 3)
        y0 = rng.randint(-5, 5)
    base = sp.integrate(df, X)
    constant = y0 - base.subs(X, x0)
    f = sp.expand(base + constant)
    text = None if original else ("已知二次函數 \\(f\\left(x\\right)\\) 的導函數為 \\(f'\\left(x\\right)=" + pm(df) + "\\)，且 \\(f\\left("
                                  + str(x0) + "\\right)=" + str(y0) + "\\)，求 \\(f\\left(x\\right)\\)。")
    parts = [part("p1", "f(x)", lx(f), "expression")]
    solution = "由 \\(f'\\left(x\\right)=%s\\)，\\(f\\left(x\\right)=%s+C\\)。由 \\(f\\left(%d\\right)=%d\\) 得 \\(C=%s\\)，\\(f\\left(x\\right)=%s\\)。" % (
        pm(df), pm(base), x0, y0, lx(constant), pm(f))
    return text, parts, ["找出微分後等於 \\(f'(x)\\) 的多項式。", "別忘了常數項 \\(C\\)。", "用已知的函數值決定 \\(C\\)。"], solution


def gen_adv13(rng, source, original):
    if original:
        inner, lin, fv, dfv, x0 = X ** 3 - 5 * X, -3 * X, 3, -1, 2
    else:
        inner = X ** 3 + nonzero(rng, -6, 6) * X + rng.randint(-3, 3)
        lin = nonzero(rng, -4, 4) * X
        fv = nonzero(rng, -4, 4)
        dfv = rng.randint(-4, 4)
        x0 = nonzero(rng, -3, 3)
    value = derivative(inner).subs(X, x0) * fv + inner.subs(X, x0) * dfv + derivative(lin).subs(X, x0)
    text = None if original else ("已知多項式 \\(f\\left(x\\right)\\) 滿足 \\(f\\left(" + str(x0) + "\\right)=" + str(fv) + ",\\ f'\\left(" + str(x0)
                                  + "\\right)=" + str(dfv) + ",\\ g\\left(x\\right)=\\left(" + pm(inner) + "\\right)f\\left(x\\right)" + signed(lin.coeff(X, 1))
                                  + "x\\)，求 \\(g'\\left(" + str(x0) + "\\right)\\) 的值。")
    parts = [part("p1", "g'(%d)" % x0, lx(value))]
    solution = ("\\(g'\\left(x\\right)=\\left(%s\\right)f\\left(x\\right)+\\left(%s\\right)f'\\left(x\\right)%s\\)，代入 \\(x=%d\\) 與已知值得 \\(g'\\left(%d\\right)=%s\\)。"
                % (lx(derivative(inner)), pm(inner), signed(lin.coeff(X, 1)), x0, x0, lx(value)))
    return text, parts, ["對乘積使用乘積公式微分。", "代入已知的 \\(f\\) 與 \\(f'\\) 的值。", "不需要求出 \\(f(x)\\) 本身。"], solution


def gen_adv14(rng, source, original):
    if original:
        f, p, q = -X ** 2 + 4 * X, -1, 3
    else:
        lead = rng.choice([-2, -1, 1, 2])
        f = lead * X ** 2 + rng.randint(-4, 4) * X + rng.randint(-3, 3)
        p, q = sorted(rng.sample(range(-4, 5), 2))
    k = sp.Rational(p + q, 2)
    slope = (f.subs(X, q) - f.subs(X, p)) / (q - p)
    text = None if original else ("設函數 \\(f\\left(x\\right)=" + pm(f) + "\\) 的圖形在 \\(x=" + str(p) + ",\\ k,\\ " + str(q)
                                  + "\\) 處的點分別為 \\(A,\\ B,\\ C\\)。已知以B點為切點的切線與直線AC平行，求實數k的值。")
    parts = [part("p1", "k", lx(k))]
    solution = ("直線 \\(AC\\) 的斜率為 \\(\\frac{f(%d)-f(%d)}{%d-(%d)}=%s\\)。令 \\(f'\\left(k\\right)=%s\\)，其中 \\(f'\\left(x\\right)=%s\\)，得 \\(k=%s\\)。"
                % (q, p, q, p, lx(slope), lx(slope), lx(derivative(f)), lx(k)))
    return text, parts, ["平行的直線斜率相等。", "用兩點求直線 \\(AC\\) 的斜率。", "令 \\(f'(k)\\) 等於這個斜率。"], solution


def gen_adv15(rng, source, original):
    if original:
        c, m = 1, -1
    else:
        c = rng.choice([1, 4, 9, 16, 2, 3])
        m = -rng.choice([1, 4, 9]) if c in (1, 4, 9, 16) else -1
        if c in (2, 3):
            m = -c
    f = c / X
    # -c/t^2 = m
    t = sp.sqrt(sp.Rational(-c, m))
    cases = []
    for root in (t, -t):
        y = f.subs(X, root)
        b = sp.simplify(y - m * root)
        cases.append((root, y, b))
    cases.sort(key=lambda item: -item[0])
    slope_text = "-x" if m == -1 else lx(m) + "x"
    text = None if original else ("已知直線 \\(y=" + slope_text + "+b\\) 為函數 \\(y=" + lx(f) + "\\) 圖形的一條切線，求切點及實數b的值。")
    parts = [
        part("pos_point", "切點的 x 坐標為正的一組：切點", point(cases[0][0], cases[0][1]), "points"),
        part("pos_b", "切點的 x 坐標為正的一組：b", lx(cases[0][2])),
        part("neg_point", "切點的 x 坐標為負的一組：切點", point(cases[1][0], cases[1][1]), "points"),
        part("neg_b", "切點的 x 坐標為負的一組：b", lx(cases[1][2])),
    ]
    solution = ("設切點 \\(x\\) 坐標為 \\(t\\)。\\(y'=%s\\)，令 \\(%s=%s\\)，得 \\(t=%s\\)。"
                "切點為 \\(%s\\)，\\(b=%s\\)；或切點為 \\(%s\\)，\\(b=%s\\)。"
                % (lx(sp.diff(f, X)), lx(sp.diff(f, X).subs(X, sp.Symbol("t"))), lx(m), "\\pm " + lx(t),
                   point(cases[0][0], cases[0][1]), lx(cases[0][2]), point(cases[1][0], cases[1][1]), lx(cases[1][2])))
    return text, parts, ["設切點的 \\(x\\) 坐標為 \\(t\\)。", "切線斜率等於該點的導數。", "切點在直線上，代入求 \\(b\\)；兩種情形都要列出。"], solution


def gen_adv16(rng, source, original):
    if original:
        px, py, lin = -1, 5, -5
    else:
        px = nonzero(rng, -3, 3)
        py = rng.randint(-6, 8)
        lin = nonzero(rng, -6, 6)
    a = -3 * px
    b = py - (px ** 3 + a * px ** 2 + lin * px)
    text = None if original else ("已知在函數 \\(f\\left(x\\right)=x^{3}+ax^{2}" + signed(lin) + "x+b\\) 圖形上所有切線的斜率中，以 \\(P"
                                  + point(px, py) + "\\) 為切點的切線斜率最小，求實數 \\(a,\\ b\\) 的值。")
    parts = [
        part("a", "a", lx(a)),
        part("b", "b", lx(b)),
    ]
    solution = ("\\(f'\\left(x\\right)=3x^{2}+2ax%s\\)，是開口向上的拋物線，最小值在頂點 \\(x=-\\frac{a}{3}\\)。"
                "頂點為 \\(x=%d\\)，得 \\(a=%d\\)。\\(P\\) 在圖形上，得 \\(b=%s\\)。" % (signed(lin), px, a, lx(b)))
    return text, parts, ["切線斜率就是 \\(f'(x)\\)。", "\\(f'(x)\\) 是二次函數，最小值在頂點。", "點 \\(P\\) 在圖形上，可求出 \\(b\\)。"], solution


def gen_adv17(rng, source, original):
    choices = choice_options([
        r"\(f'\left(0\right)>f'\left(1\right)\)",
        r"圖形在 \(x=1\) 處的切線與y軸的交點坐標為 \(\left(0,\ f\left(1\right)-f'\left(1\right)\right)\)",
        r"\(f\left(1\right)>f'\left(1\right)\)",
        r"\(f'\left(0\right)>f\left(1\right)\)",
    ])
    parts = [part("p1", "所有正確的選項", "1,2,3,4", "multi_choice", choices=choices)]
    solution = ("圖形通過原點，在 \\(0\\le x\\le 1\\) 遞增且斜率逐漸變小。\n"
                "(1) 斜率遞減，\\(f'(0)>f'(1)\\)，正確。\n"
                "(2) \\(x=1\\) 處切線為 \\(y-f(1)=f'(1)(x-1)\\)，與 \\(y\\) 軸交於 \\((0,f(1)-f'(1))\\)，正確。\n"
                "(3) 圖形在此段向下彎，切線在圖形上方，切線與 \\(y\\) 軸交點的縱坐標 \\(f(1)-f'(1)>f(0)=0\\)，所以 \\(f(1)>f'(1)\\)，正確。\n"
                "(4) 由原點到 \\((1,f(1))\\) 的割線斜率為 \\(f(1)\\)，小於起點的切線斜率 \\(f'(0)\\)，正確。\n"
                "故 (1)、(2)、(3)、(4) 都正確。")
    return None, parts, [
        "導數是切線的斜率，觀察圖形斜率的變化。",
        "寫出 \\(x=1\\) 處切線的方程式，令 \\(x=0\\) 求與 \\(y\\) 軸的交點。",
        "比較切線、割線與圖形的上下位置。",
    ], solution


GENERATORS = {}
for _name, _function in list(globals().items()):
    if _name.startswith("gen_"):
        GENERATORS[_name[4:]] = _function


def clean_variant_text(text):
    text = re.sub(r"(?<![0-9])1x", "x", text)
    text = text.replace("+-", "-").replace("--", "+")
    text = re.sub(r"\+\s*0(?![0-9.])", "", text)
    return text


_VARIANT_CACHE = {}


def _signature(question):
    choices = []
    for item in question["answer_contract"]["parts"]:
        choices.append(tuple(str(choice.get("label")) for choice in item.get("choices") or []))
    text = re.sub(r"\s+", "", question["question_text"])
    return (text, tuple(choices))


def build(source, seed=0):
    order = int(source["source_order"])
    key = KEYS[order]
    seed = int(seed or 0)
    if seed == 0 or key in FIXED_KEYS or seed > 19:
        return _build(source, seed)
    cache_key = (key, seed, source.get("problem_text"))
    if cache_key in _VARIANT_CACHE:
        # A cached variant may carry the internal attempt seed used to avoid a
        # duplicate question. Report the requested seed so repeated calls match.
        cached = dict(_VARIANT_CACHE[cache_key])
        cached["seed"] = seed
        return cached
    used = {_signature(_build(source, 0))}
    chosen = None
    for previous in range(1, seed + 1):
        candidate = _build(source, previous)
        attempt = 0
        while _signature(candidate) in used and attempt < 400:
            attempt += 1
            candidate = _build(source, 20 + previous * 401 + attempt)
        used.add(_signature(candidate))
        chosen = candidate
        _VARIANT_CACHE[(key, previous, source.get("problem_text"))] = dict(candidate)
    chosen = dict(chosen)
    chosen["seed"] = seed
    return chosen


TEXTBOOK_SOLUTION_KEYS = {"ex%d" % n for n in range(1, 21)}


def _build(source, seed=0):
    order = int(source["source_order"])
    key = KEYS[order]
    seed = int(seed or 0)
    original = seed == 0 or key in FIXED_KEYS
    rng = rng_for(seed, key)
    text, parts, hints, solution = GENERATORS[key](rng, source, original)
    if original or text is None:
        text = str(source.get("problem_text") or "")
        text = re.sub(r"\\mathop\s*\{\s*lim\s*\}\s*\\limits", r"\\lim\\limits", text)
        if key in TEXTBOOK_SOLUTION_KEYS and source.get("detailed_solution"):
            imported = re.sub(r"[ \t]*\t[ \t]*", " ", str(source["detailed_solution"]).strip())
            solution = imported + "\n\n參考答案：\n" + solution
    else:
        text = clean_variant_text(text)
    solution = solution.replace("\t", " ")
    hints = list(hints)[:3]
    contract = {
        "answer_type": "multi_part",
        "checker_key": SOURCE_CHECKER,
        "parts": parts,
        "presentation_mode": "multi_part",
    }
    answers = {item["key"]: item["answer"] for item in parts if item.get("scored", True)}
    question = {
        "question_text": text,
        "question": text,
        "correct_answer": answers,
        "answer": answers,
        "answer_contract": contract,
        "answer_type": "multi_part",
        "checker": SOURCE_CHECKER,
        "checker_key": SOURCE_CHECKER,
        "presentation_mode": "multi_part",
        "hints": hints,
        "tutor_hints": hints,
        "handwriting_hints": hints,
        "part_hints": hints,
        "handwriting_allowed": True,
        "auto_graded": True,
        "graded": True,
        "records_skill_mastery": order <= LAST_LEARNING_ORDER,
        "chapter_assessment": order > LAST_LEARNING_ORDER,
        "assessment_total_score": False if order > LAST_LEARNING_ORDER else None,
        "question_layout": "general_high_multipart",
        "variation_available": key not in FIXED_KEYS,
        "generator_mode": "original_fallback" if key in FIXED_KEYS else "generated",
        "original_retention_reason": (
            "題面依附教材原圖，保留原題與原圖。" if key in FIXED_FIGURE_KEYS
            else "觀念澄清保留教材敘述。" if key in CONCEPT_KEYS
            else None
        ),
        "explanation": solution,
        "detailed_solution": solution,
        "reference_solution": solution,
        "source_id": source.get("id"),
        "textbook_example_id": source.get("id"),
        "source_order": order,
        "builder_key": key,
        "skill_id": source.get("skill_id"),
        "seed": seed,
        "variant": not original,
        "fixed_source": key in FIXED_KEYS,
        "fixed_original": key in FIXED_KEYS,
        "source_contract_version": CONTRACT_VERSION,
        "handwriting": {
            "enabled": True,
            "fields": [item["key"] for item in parts if item.get("handwriting")],
        },
    }
    if key in {"ex3"}:
        question["answer_instruction"] = "請分別填寫左導數與右導數，並選擇在該點的導數是否存在。"
    if key == "pr3":
        question["answer_instruction"] = "請分別填寫左導數與右導數，選擇是否可微分，並填寫導數的值。"
    if key in {"ex18", "pr18"}:
        question["answer_instruction"] = "第 (3) 小題有兩個答案，請分別填寫「精確值」與「精確值與(2)近似值的差」兩欄；差請填正值。"
    if key in {"ex16", "ex17", "pr17", "basic8"}:
        question["answer_instruction"] = "若有多個答案，請全部寫出，並以「或」隔開。"
    if key == "basic9":
        question["answer_instruction"] = "第 (3) 小題請寫出所有交點坐標，並以「或」隔開。"
    if key == "adv15":
        question["answer_instruction"] = "兩組答案請依切點 x 坐標的正負，分別填入對應的切點與 b。"
    if key.startswith("tf"):
        question["answer_instruction"] = "敘述正確請選「○」，錯誤請選「×」。"
    figures = list(source.get("figures") or [])
    question["figures"] = figures
    question["image_assets"] = figures
    if figures:
        question["image_url"] = figures[0].get("url") or figures[0].get("path")
        question["visual_spec"] = {
            "kind": "image",
            "usage": "practice_scratchpad_background",
            "placement": "stem_with_handwriting",
            "handwriting_allowed": True,
            "count": len(figures),
            "option_figure": False,
            "background_separate_from_ink": True,
        }
    else:
        question["visual_spec"] = {"kind": "handwriting", "handwriting_allowed": True, "placement": "handwriting"}
    return question
