"""Source-faithful questions for elective mathematics A upper unit 1.

Seed 0 reproduces the imported textbook stem, including its figures.
Later seeds vary parameters within the same question type and recompute answers.
"""
from __future__ import annotations

from fractions import Fraction
import random
import re

import mpmath
import sympy as sp

from .checkers import SOURCE_CHECKER
from .reference_solutions import build_reference

CONTRACT_VERSION = "elective_a1_u01_source_contract_2026_12_22"
KEYBOARD = ["fraction", "sqrt", "power", "subscript", "limit", "sigma"]

KEYS = {
    1: "ex1", 2: "pr1", 3: "pr2", 4: "ex2", 5: "pr3",
    6: "ex3", 7: "pr4", 8: "ex4", 9: "pr5", 10: "ex5",
    11: "pr6", 12: "ex6", 13: "pr7", 14: "pr8", 15: "ex7",
    16: "pr9", 17: "pr10", 18: "ex8", 19: "pr11", 20: "ex9",
    21: "pr12", 22: "ex10", 23: "pr13", 24: "ex11", 25: "pr14",
    26: "ex12", 27: "pr15", 28: "ex13", 29: "pr16", 30: "pr17",
    31: "tf1", 32: "tf2", 33: "tf3", 34: "basic1", 35: "basic2",
    36: "basic3", 37: "basic4", 38: "basic5", 39: "basic6", 40: "basic7",
    41: "basic8", 42: "adv9", 43: "adv10", 44: "adv11", 45: "adv12",
}
# 例題10 的圖上印有邊長 2 與 2√2，改動尺寸會與圖上標示衝突，因此保留原題。
# 其餘四個附圖題只改變題幹寫明的長度或面積，圖形的分割方式不變。
FIXED_FIGURE_KEYS = {"ex10"}
SCALED_FIGURE_KEYS = {"pr13", "ex11", "pr14", "basic7"}


def scaled_figure_text(source, old, new):
    text = original_text(source)
    if old not in text:
        raise ValueError(f"figure question does not contain expected quantity: {old}")
    return text.replace(old, new, 1)


def latex_number(value):
    value = sp.nsimplify(value)
    if value.has(sp.Pow) or value.has(sp.sqrt(2)):
        denested = sp.sqrtdenest(sp.expand(value))
        if not denested.has(sp.Pow) or denested.is_Pow is False:
            value = sp.expand(denested)
    if value.is_Rational:
        if value.q == 1:
            return str(value.p)
        sign = "-" if value < 0 else ""
        return rf"{sign}\frac{{{abs(value.p)}}}{{{value.q}}}"
    return sp.latex(value)


def decimal_text(value: Fraction):
    if value.denominator == 1:
        return str(value.numerator)
    return format(float(value), "f").rstrip("0").rstrip(".")


def lim(body):
    return rf"\mathop{{\lim}}\limits_{{n\to\infty}} {body}"


def part(key, label, answer, checker="number", **extra):
    item = {
        "key": key,
        "label": label,
        "answer": str(answer),
        "checker": checker,
        "input_mode": "choice" if checker in {"choice", "true_false", "single_choice", "multi_choice", "status"} else "text",
        "handwriting": checker not in {"choice", "true_false", "single_choice", "multi_choice", "status"},
        "scored": True,
    }
    item.update(extra)
    return item


def convergence_parts(prefix, label, convergent, limit):
    status = "收斂" if convergent else "發散"
    return [
        part(f"{prefix}_status", f"{label} 收斂或發散", status, "status",
             choices=[{"value": "收斂", "label": "收斂"}, {"value": "發散", "label": "發散"}]),
        part(f"{prefix}_limit", f"{label} 極限或和（發散時填「不存在」）",
             latex_number(limit) if convergent else "不存在", "limit_or_none"),
    ]


def choice_options(values):
    return [{"value": str(index), "label": f"({index}) {text}"} for index, text in enumerate(values, 1)]


def rng_for(seed, key):
    return random.Random(f"elective-a1-u01:{key}:{int(seed)}")


def original_text(source):
    return str(source.get("problem_text") or "")


# ---------------------------------------------------------------------------
# Generators. Each returns (question_text or None for original, parts, hints).
# ---------------------------------------------------------------------------

def gen_ex1(rng, source, original):
    if original:
        text = None
        values = [0, 1, -1]
    else:
        values = [rng.choice([0, 1, 2, 3, -1, -2, -3]) for _ in range(3)]
        bodies = []
        for value in values:
            if value == 0:
                denominator = rng.choice([1, 2, 3, 4])
                bodies.append(rf"\left\langle{{\frac{{{denominator}}}{{n}}}}\right\rangle")
            else:
                numerator = rng.choice([1, 2, 3])
                bodies.append(rf"\left\langle{{{value}-\frac{{{numerator}}}{{n}}}}\right\rangle")
        text = "判斷下列各無窮數列為收斂或發散數列；若為收斂數列，求其極限。\n" + " ".join(
            f"({index})\\({body}\\)。" for index, body in enumerate(bodies, 1)
        )
    if not original:
        text = text.replace("判斷下列各無窮數列為收斂或發散數列；若為收斂數列，求其極限。", "求下列各無窮數列的極限。")
    parts = [part(f"p{index}", f"({index})", latex_number(value)) for index, value in enumerate(values, 1)]
    return text, parts, ["觀察 n 越來越大時，各項是否靠近某個固定的數。"]


def sequence_choice_limit(kind, params):
    if kind == "reciprocal_power":
        return True, 0
    if kind == "constant_minus":
        return True, params["c"]
    if kind == "constant":
        return True, params["c"]
    if kind == "geometric":
        base = params["r"]
        if abs(base) < 1:
            return True, 0
        if base == 1:
            return True, 1
        return False, None
    if kind == "polynomial":
        return False, None
    if kind == "linear_down":
        return False, None
    raise ValueError(kind)


def gen_pr1(rng, source, original):
    if original:
        items = [rng_value for rng_value in [(True, 0), (True, 1), (True, -5)]]
        text = None
    else:
        c2 = rng.choice([1, 2, 3, 4, -2, -3])
        c3 = rng.choice([-1, -2, -3, -4, -6, 5, 7])
        power = rng.choice([2, 3])
        text = (
            "求下列各無窮數列的極限。\n"
            rf"(1)\(\left\langle{{\frac{{1}}{{n^{{{power}}}}}}}\right\rangle\)。 "
            rf"(2)\(\left\langle{{{c2}-\frac{{1}}{{n}}}}\right\rangle\)。 "
            rf"(3)\(\left\langle{{{c3}}}\right\rangle\)。"
        )
        items = [(True, 0), (True, c2), (True, c3)]
    parts = [part(f"p{index}", f"({index})", latex_number(limit)) for index, (_convergent, limit) in enumerate(items, 1)]
    return text, parts, ["常數數列的每一項都相同，極限就是該常數。"]


def gen_pr2(rng, source, original):
    if original:
        texts = [r"\(3^{n}\)", r"\(n^{2}+1\)", r"\(100-n\)", r"\(\frac{2}{n}\)"]
        divergent = [True, True, True, False]
        text = None
    else:
        base = rng.choice([2, 3, 4, 5])
        shift = rng.choice([1, 2, 5])
        start = rng.choice([20, 50, 100, 80])
        numerator = rng.choice([1, 2, 3, 4])
        texts = [
            rf"\(\left\langle{{{base}^{{n}}}}\right\rangle\)",
            rf"\(\left\langle{{n^{{2}}+{shift}}}\right\rangle\)",
            rf"\(\left\langle{{{start}-n}}\right\rangle\)",
            rf"\(\left\langle{{\frac{{{numerator}}}{{n}}}}\right\rangle\)",
        ]
        divergent = [True, True, True, False]
        order = list(range(4))
        rng.shuffle(order)
        texts = [texts[index] for index in order]
        divergent = [divergent[index] for index in order]
        text = "下列各無窮數列中，哪些為發散數列？\n" + " ".join(
            f"({index}){item}" for index, item in enumerate(texts, 1)
        ) + "。"
    answer = ",".join(str(index) for index, flag in enumerate(divergent, 1) if flag)
    parts = [part("choices", "發散的數列（可複選）", answer, "multi_choice", choices=choice_options(texts))]
    return text, parts, ["若各項的絕對值隨 n 無限增大，或沒有靠近固定的數，數列發散。"]


def geometric_status(base):
    if abs(base) < 1:
        return True, 0
    if base == 1:
        return True, 1
    return False, None


def gen_geometric_pair(rng, source, original, original_bases, intro):
    if original:
        bases = original_bases
        text = None
    else:
        first = rng.choice([Fraction(1, 2), Fraction(9, 10), Fraction(99, 100), Fraction(4, 5), Fraction(-1, 2), Fraction(-99, 100)])
        second = rng.choice([Fraction(3, 2), Fraction(2), Fraction(-3, 2), Fraction(-2), Fraction(5, 4)])
        bases = [first, second]
        text = intro + "\n" + " ".join(
            f"({index})\\(\\left\\langle{{\\left({{{decimal_text(base)}}}\\right)^{{n}}}}\\right\\rangle\\)。"
            for index, base in enumerate(bases, 1)
        )
    parts = []
    for index, base in enumerate(bases, 1):
        convergent, limit = geometric_status(float(base))
        parts.extend(convergence_parts(f"p{index}", f"({index})", convergent, limit))
    return text, parts, ["比較等比數列公比的絕對值與 1 的大小，再判斷各項是否靠近固定的數。"]


def gen_ex2(rng, source, original):
    return gen_geometric_pair(
        rng, source, original, [Fraction(99, 100), Fraction(141421, 100000)],
        "判斷下列各無窮數列為收斂或發散數列；若為收斂數列，求其極限。",
    )


def gen_pr3(rng, source, original):
    if original:
        bases = [Fraction(-99, 100), 1 - sp.sqrt(3)]
        text = None
    else:
        first_base = rng.choice([Fraction(-99, 100), Fraction(-1, 2), Fraction(1, 2), Fraction(4, 5), Fraction(-9, 10), Fraction(9, 10)])
        radical = rng.choice([2, 3, 5, 6, 7])
        offset = rng.choice([1, 2])
        second_base = offset - sp.sqrt(radical)
        # Keep the radical base inside (-1, 1), as in the source question.
        if abs(float(second_base)) >= 1:
            second_base = 1 - sp.sqrt(radical) if radical <= 3 else 2 - sp.sqrt(radical)
            if abs(float(second_base)) >= 1:
                second_base = sp.sqrt(radical) - 2 if radical >= 5 else 1 - sp.sqrt(2)
        bases = [first_base, second_base]
        second_text = sp.latex(second_base)
        text = (
            "判斷下列各無窮數列為收斂或發散數列；若為收斂數列，求其極限。\n"
            + rf"(1)\(\left\langle{{\left({{{decimal_text(first_base)}}}\right)^{{n}}}}\right\rangle\)。 "
            + rf"(2)\(\left\langle{{\left({{{second_text}}}\right)^{{n}}}}\right\rangle\)。"
        )
    parts = []
    for index, base in enumerate(bases, 1):
        convergent, limit = geometric_status(float(base))
        parts.extend(convergence_parts(f"p{index}", f"({index})", convergent, limit))
    return text, parts, ["分別計算兩個底數的絕對值，再與 1 比較，判斷乘方數列是否靠近固定的數。"]


def gen_given_limits(rng, source, original, key):
    n = sp.Symbol("n", positive=True)
    if original:
        if key == "ex3":
            first = 1 + 2 / n - 3 / n**2
            second = (5 - 1 / n) * (3 + 1 / n)
        else:
            first = sp.Rational(4, 3) + sp.Rational(2, 3) / n - sp.Rational(5, 3) / n**2
            second = (3 + 2 / (n**2 + 1)) * (1 / n - 4)
        text = None
    else:
        constant = rng.choice([-3, -2, -1, 1, 2, 3, 4, sp.Rational(1, 2), sp.Rational(5, 3)])
        left = rng.choice([-4, -2, 2, 3, 5, 6])
        right = rng.choice([-4, -3, 2, 3, 4])
        a = rng.choice([1, 2, 3])
        b = rng.choice([1, 2, 4])
        first = constant + a / n - b / n**2
        second = (left - 1 / n) * (right + 1 / n)
        second_latex = rf"\left(\left({left}-\frac{{1}}{{n}}\right)\left({right}+\frac{{1}}{{n}}\right)\right)"
        first_latex = rf"\left({latex_number(constant)}+\frac{{{a}}}{{n}}-\frac{{{b}}}{{n^{{2}}}}\right)"
        if key == "pr4":
            denominator_constant = rng.choice([1, 2, 3, 4])
            numerator = rng.choice([1, 2, 3])
            second = (left + numerator / (n**2 + denominator_constant)) * (1 / n + right)
            first = constant + sp.Rational(a, 3) / n - sp.Rational(b, 3) / n**2
            coefficient_a = sp.Rational(a, 3)
            coefficient_b = sp.Rational(b, 3)
            term_a = rf"\frac{{{coefficient_a.p}}}{{{coefficient_a.q}n}}"
            term_b = rf"\frac{{{coefficient_b.p}}}{{{coefficient_b.q}n^{{2}}}}"
            first_latex = rf"\left({latex_number(constant)}+{term_a}-{term_b}\right)"
            second_latex = rf"\left(\left({left}+\frac{{{numerator}}}{{n^{{2}}+{denominator_constant}}}\right)\left(\frac{{1}}{{n}}{right:+d}\right)\right)"
        text = (
            "求下列各極限。\n"
            + "(1)\\(" + lim(first_latex) + "\\)。 "
            + "(2)\\(" + lim(second_latex) + "\\)。"
        )
    answers = [sp.simplify(sp.limit(first, n, sp.oo)), sp.simplify(sp.limit(second, n, sp.oo))]
    parts = [
        part("p1", "(1)", latex_number(answers[0])),
        part("p2", "(2)", latex_number(answers[1])),
    ]
    return text, parts, ["利用極限的加法、減法、乘法與除法運算性質。"]


def rational_limit(num, den):
    n = sp.Symbol("n", positive=True)
    return sp.limit(num / den, n, sp.oo)


def gen_ex4(rng, source, original):
    if original:
        answers = [sp.Rational(3, 4), 0, -4]
        text = None
    else:
        a, b = rng.choice([(2, 5), (3, 4), (3, 7), (4, 3), (5, 2), (-2, 3)])
        c = rng.choice([2, 3, 4])
        d = rng.choice([3, 4, 5, -3, -4])
        large, small = rng.choice([(4, 3), (5, 2), (5, 3), (3, 2)])
        n = sp.Symbol("n", positive=True)
        first = sp.Rational(a, b)
        second = sp.limit((c * n - 3) / (n**2 + 1), n, sp.oo)
        third = sp.limit(d * large ** (n + 1) / (small**n - large**n), n, sp.oo)
        answers = [first, second, sp.simplify(third)]
        text = (
            "求下列各極限。\n"
            + "(1)\\(" + lim(rf"\frac{{{a}n^{{2}}+1}}{{{b}n^{{2}}-n}}") + "\\)。 "
            + "(2)\\(" + lim(rf"\frac{{{c}n-3}}{{n^{{2}}+1}}") + "\\)。 "
            + "(3)\\(" + lim(rf"\frac{{{d}\cdot {large}^{{n+1}}}}{{{small}^{{n}}-{large}^{{n}}}}") + "\\)。"
        )
    parts = [part(f"p{index}", f"({index})", latex_number(answer)) for index, answer in enumerate(answers, 1)]
    return text, parts, ["分子與分母同除以最高次項；指數項比較底數的大小。"]


def gen_pr5(rng, source, original):
    if original:
        answers = [sp.Rational(5, 2), 0, 5]
        text = None
    else:
        a, b = rng.choice([(3, 2), (5, 2), (4, 3), (7, 2), (5, 3), (7, 3), (2, 3), (4, 5), (8, 3), (7, 4)])
        linear_shift = rng.choice([1, 2, 3, 4, 5])
        quadratic_coefficient = rng.choice([2, 3, 4, 5, 6])
        linear_coefficient = rng.choice([1, 2, 3, 4, 5])
        big = rng.choice([3, 4, 5, 6])
        small = rng.choice([value for value in (2, 3) if value < big])
        smaller = 2
        n = sp.Symbol("n", positive=True)
        first = (a * n - linear_shift) / (b * n + 1)
        second = (quadratic_coefficient * n**2 + linear_coefficient * n) / (n**3 - 1)
        third = (big ** (n + 1) - small**n) / (big**n + smaller**n)
        answers = [
            sp.simplify(sp.limit(first, n, sp.oo)),
            sp.simplify(sp.limit(second, n, sp.oo)),
            sp.simplify(sp.limit(third, n, sp.oo)),
        ]
        text = (
            "求下列各極限。\n"
            "(1)\\(" + lim(rf"\frac{{{a}n-{linear_shift}}}{{{b}n+1}}") + "\\)。 "
            + "(2)\\(" + lim(rf"\frac{{{quadratic_coefficient}n^{{2}}+{linear_coefficient}n}}{{n^{{3}}-1}}") + "\\)。 "
            + "(3)\\(" + lim(rf"\frac{{{big}^{{n+1}}-{small}^{{n}}}}{{{big}^{{n}}+{smaller}^{{n}}}}") + "\\)。"
        )
    parts = [part(f"p{index}", f"({index})", latex_number(answer)) for index, answer in enumerate(answers, 1)]
    return text, parts, ["有理式比較分子與分母的次數；指數式比較各項底數的大小。"]


def difference_limit(p, q, r, s, shift_num, shift_den):
    n = sp.Symbol("n", positive=True)
    expr = (p * n**2 + shift_num) / (n + q) - (r * n**2 + s * n + shift_den) / (n + 1)
    return sp.simplify(sp.limit(expr, n, sp.oo)), expr


def gen_difference(rng, source, original, key):
    n = sp.Symbol("n", positive=True)
    if original:
        if key == "ex5":
            expr = (n**2 + n + 1) / (n + 1) - n**2 / (n - 1)
            text = None
        elif key == "pr6":
            expr = (n**2 - 2) / n - (n**2 - 3 * n) / (n + 1)
            text = None
        else:
            expr = (n**2 + 1) / n - (n**2 - 2 * n + 5) / (n - 1)
            text = None
    else:
        coefficient = rng.choice([2, 3, 4, -2, 5])
        constant = rng.choice([1, 2, 3, 5])
        denominator_shift = rng.choice([1, 2, -1])
        if denominator_shift == 0:
            denominator_shift = 1
        expr = (n**2 + constant) / n - (n**2 - coefficient * n + constant) / (n + denominator_shift)
        denominator = f"n+{denominator_shift}" if denominator_shift > 0 else f"n-{-denominator_shift}"
        body = (
            r"\left(\frac{n^{2}+" + str(constant) + "}{n}-"
            + r"\frac{n^{2}-" + str(coefficient) + "n+" + str(constant) + "}{" + denominator + r"}\right)"
        )
        text = "求 \\(" + lim(body) + "\\) 的值。"
        text = text.replace("+-", "-").replace("--", "+")
    answer = sp.simplify(sp.limit(expr, n, sp.oo))
    return text, [part("answer", "極限", latex_number(answer))], ["先通分，再比較分子與分母的次數。"]


def sum_limit_value(kind, coefficient, base_num=None, base_den=None):
    n = sp.Symbol("n", positive=True)
    k = sp.Symbol("k", positive=True)
    if kind == "linear":
        numerator = sp.summation(coefficient * k, (k, 1, n))
        return sp.simplify(sp.limit(numerator / n**2, n, sp.oo))
    if kind == "geometric":
        numerator = sp.summation(base_num**k, (k, 0, n - 1))
        return sp.simplify(sp.limit(numerator / base_den**n, n, sp.oo))
    raise ValueError(kind)


def gen_ex6(rng, source, original):
    n = sp.Symbol("n", positive=True)
    k = sp.Symbol("k", positive=True, integer=True)
    if original:
        coefficient = 1
        text = None
    else:
        coefficient = rng.choice(list(range(2, 25)))
        denominator = "n^{3}" if coefficient == 1 else f"{coefficient}n^{{3}}"
        text = "求 \\(" + lim(rf"\frac{{1^{{2}}+2^{{2}}+3^{{2}}+\cdots+n^{{2}}}}{{{denominator}}}") + "\\) 的值。"
    answer = sp.simplify(sp.limit(sp.summation(k**2, (k, 1, n)) / (coefficient * n**3), n, sp.oo))
    return text, [part("answer", "極限", latex_number(answer))], ["先寫出平方和公式，再比較分子與分母的次數。"]


def gen_pr7(rng, source, original):
    if original:
        answer = sp.Rational(1, 2)
        text = None
    else:
        coefficient = rng.choice(list(range(1, 10)))
        denominator = rng.choice(list(range(1, 8)))
        answer = sp.Rational(coefficient, 2 * denominator)
        numerator = "1+2+\\cdots+n" if coefficient == 1 else f"{coefficient}(1+2+\\cdots+n)"
        denominator_text = "n^{2}+1" if denominator == 1 else f"{denominator}n^{{2}}+1"
        text = "求 \\(" + lim(rf"\frac{{{numerator}}}{{{denominator_text}}}") + "\\) 的值。"
    return text, [part("answer", "極限", latex_number(answer))], ["先化簡分子的等差級數，再求極限。"]


def gen_pr8(rng, source, original):
    if original:
        expansions = ["3+5+7+9", "3+3+3+3+3+3+3", "(-2)+4+(-8)+16+(-32)+64"]
        values = [24, 21, 42]
        text = None
    else:
        start = rng.choice([1, 3, 5])
        step = rng.choice([2, 3])
        count = rng.choice([4, 5])
        terms1 = [start + step * index for index in range(count)]
        constant = rng.choice([4, 5, 6, 7, 8])
        repeats = rng.choice([3, 4])
        terms2 = [constant] * repeats
        base = rng.choice([-2, -3, 2, 3])
        power_count = rng.choice([4, 5, 6])
        terms3 = [base**index for index in range(1, power_count + 1)]
        expansions = []
        for terms in (terms1, terms2, terms3):
            pieces = []
            for index, term in enumerate(terms):
                if term < 0:
                    pieces.append(f"({term})")
                elif index == 0:
                    pieces.append(str(term))
                else:
                    pieces.append(str(term))
            expansions.append("+".join(pieces))
        values = [sum(terms1), sum(terms2), sum(terms3)]
        text = (
            "將下列各式寫成連加的形式，並求其值。\n"
            rf"(1)\(\sum_{{k=1}}^{{{count}}}({step}k+{start - step})\)。 "
            rf"(2)\(\sum_{{k=1}}^{{{repeats}}}{constant}\)。 "
            rf"(3)\(\sum_{{k=1}}^{{{power_count}}}({base})^k\)。"
        )
    parts = []
    for index, (expansion, value) in enumerate(zip(expansions, values), 1):
        parts.append(part(f"p{index}_expansion", f"({index}) 連加形式", expansion, "expansion"))
        parts.append(part(f"p{index}_value", f"({index}) 的值", value))
    return text, parts, ["將 k 依序代入上下限，寫出每一項後再相加。"]


def finite_sum(kind, upper):
    k = sp.Symbol("k", integer=True, positive=True)
    if kind == "quadratic":
        return int(sp.summation(k * (k + 2), (k, 1, upper)))
    if kind == "triangular":
        return int(sp.summation(k * (k + 1) / 2, (k, 1, upper)))
    raise ValueError(kind)


def gen_finite_sum(rng, source, original, key):
    if original:
        upper = 10
        answer = 495 if key == "ex7" else 1540
        text = None
    else:
        upper = rng.choice([value for value in range(5, 31) if value not in (10, 20)])
        answer = finite_sum("quadratic" if key == "ex7" else "triangular", upper)
        if key == "ex7":
            answer = finite_sum("quadratic", upper)
            body = rf"\sum_{{k=1}}^{{{upper}}} k(k+2)"
        else:
            body = rf"\sum_{{k=1}}^{{{upper}}}\frac{{k(k+1)}}{{2}}"
        text = rf"求 \({body}\) 的值。"
    if original and key == "ex7":
        answer = finite_sum("quadratic", 10)
    return text, [part("answer", "和", answer)], ["把一般項展開，利用平方和與等差和公式計算。"]


def gen_pr10(rng, source, original):
    if original:
        options = [
            r"\(\frac{2}{3}+\frac{4}{9}+\frac{8}{27}+\cdots+\left(\frac{2}{3}\right)^n\)",
            r"\(1+\frac{2}{3}+\frac{4}{9}+\cdots+\left(\frac{2}{3}\right)^{n-1}\)",
            r"\(\frac{2}{3}+\frac{4}{9}+\frac{8}{27}+\cdots+\left(\frac{2}{3}\right)^n+\cdots\)",
            r"\(1+\frac{2}{3}+\frac{4}{9}+\cdots+\left(\frac{2}{3}\right)^{n-1}+\cdots\)",
        ]
        answer = "4"
        text = None
    else:
        numerator = rng.choice([1, 2, 3, 4, 5])
        denominator = rng.choice([2, 3, 4, 5, 6, 7])
        while numerator >= denominator or numerator == denominator:
            denominator += 1
        reduced = Fraction(numerator, denominator)
        numerator, denominator = reduced.numerator, reduced.denominator
        ratio = rf"\frac{{{numerator}}}{{{denominator}}}"
        second = sp.Rational(numerator, denominator) ** 2
        third = sp.Rational(numerator, denominator) ** 3
        infinite_from_one = rf"\(1+{ratio}+{latex_number(second)}+\cdots+\left({ratio}\right)^{{n-1}}+\cdots\)"
        options = [
            rf"\({ratio}+{latex_number(second)}+{latex_number(third)}+\cdots+\left({ratio}\right)^n\)",
            rf"\(1+{ratio}+{latex_number(second)}+\cdots+\left({ratio}\right)^{{n-1}}\)",
            rf"\({ratio}+{latex_number(second)}+{latex_number(third)}+\cdots+\left({ratio}\right)^n+\cdots\)",
            infinite_from_one,
        ]
        order = [0, 1, 2, 3]
        rng.shuffle(order)
        options = [options[index] for index in order]
        answer = str(options.index(infinite_from_one) + 1)
        text = (
            rf"下列哪個選項與 \(\sum_{{n=1}}^{{\infty}} \left({ratio}\right)^{{n-1}}\) 相等？"
            + "\n" + " ".join(f"({index}){item}" for index, item in enumerate(options, 1)) + "。"
        )
    parts = [part("choice", "選項", answer, "single_choice", choices=choice_options(options))]
    return text, parts, ["比較級數的第一項與求和記號的起始指標。"]


def infinite_geometric(first, ratio):
    first = sp.nsimplify(first)
    ratio = sp.nsimplify(ratio)
    if abs(ratio) < 1:
        return True, sp.simplify(first / (1 - ratio))
    return False, None


def gen_series_convergence(rng, source, original, key):
    if original:
        if key == "ex8":
            series = [(1, sp.Rational(1, 4)), (1, 2), (sp.Rational(1, 3), sp.Rational(1, 6))]
        elif key == "pr11":
            series = [(sp.Rational(1, 2), sp.Rational(1, 6)), (1, sp.Rational(-3, 2)), (2, 1 / sp.sqrt(2))]
        else:
            series = [(24, sp.Rational(1, 2)), (3, sp.Rational(4, 3)), (3 * sp.sqrt(3), -1 / sp.sqrt(3))]
        text = None
    else:
        firsts = [rng.choice([1, 2, 3, 4, 6])]
        ratios = [rng.choice([sp.Rational(1, 2), sp.Rational(1, 3), sp.Rational(-1, 2), sp.Rational(2, 3)])]
        series = [(firsts[0], ratios[0])]
        series.append((rng.choice([1, 2, 3]), rng.choice([2, sp.Rational(3, 2), -1, -2])))
        series.append((rng.choice([1, 2, 3]), rng.choice([sp.Rational(1, 4), sp.Rational(-1, 3), sp.Rational(3, 4)])))
        if key == "basic5":
            radical = rng.choice([2, 3, 5])
            radical_first = rng.choice([2, 3, 5]) * sp.sqrt(radical)
            radical_ratio = -1 / sp.sqrt(radical)
            series[2] = (radical_first, radical_ratio)
        if key == "pr11":
            radical = rng.choice([2, 3, 5])
            radical_first = rng.choice([1, 2, 3]) * sp.sqrt(radical) if rng.choice([True, False]) else sp.Integer(rng.choice([1, 2, 3]))
            series[2] = (radical_first, 1 / sp.sqrt(radical))
        shown = []
        for index, (first, ratio) in enumerate(series, 1):
            terms = [sp.simplify(first * ratio**power) for power in range(4)]
            shown.append(f"({index})\\(" + "+".join(latex_number(term) for term in terms).replace("+-", "-") + r"+\cdots\)。")
        text = "判斷下列各無窮等比級數為收斂或發散級數；若為收斂級數，求其和。\n" + " ".join(shown)
    parts = []
    for index, (first, ratio) in enumerate(series, 1):
        convergent, total = infinite_geometric(first, ratio)
        parts.extend(convergence_parts(f"p{index}", f"({index})", convergent, total))
    return text, parts, [r"公比的絕對值小於 1 時，無窮等比級數的和為 \(\frac{a}{1-r}\)。"]


def repeating_fraction(nonrepeat, repeat):
    # nonrepeat and repeat are digit strings after the decimal point.
    whole = 0
    if "." in str(nonrepeat):
        pass
    prefix = nonrepeat
    digits = repeat
    if prefix:
        value = Fraction(int(prefix + digits) - int(prefix), int("9" * len(digits) + "0" * len(prefix)))
    else:
        value = Fraction(int(digits), int("9" * len(digits)))
    return value + whole


def gen_ex9(rng, source, original):
    if original:
        answers = [Fraction(4, 9), Fraction(239, 990)]
        text = None
    else:
        digit = rng.choice([1, 2, 3, 5, 6, 7, 8])
        prefix = rng.choice([1, 2, 3])
        repeat = rng.choice(["12", "23", "45", "36"])
        answers = [Fraction(digit, 9), repeating_fraction(str(prefix), repeat)]
        text = (
            "將下列各循環小數化成分數。\n"
            rf"(1)\(0.\overline{{{digit}}}\)。 (2)\(0.{prefix}\overline{{{repeat}}}\)。"
        )
    parts = [
        part("p1", "(1)", latex_number(sp.Rational(answers[0].numerator, answers[0].denominator)), "fraction"),
        part("p2", "(2)", latex_number(sp.Rational(answers[1].numerator, answers[1].denominator)), "fraction"),
    ]
    return text, parts, ["把循環小數寫成無窮等比級數，再求其和。"]


def gen_pr12(rng, source, original):
    if original:
        answers = [Fraction(37, 99), Fraction(293, 90)]
        text = None
    else:
        repeat = rng.choice(["12", "23", "45", "67", "18"])
        whole = rng.choice([1, 2, 3])
        prefix = rng.choice([1, 2, 4])
        digit = rng.choice([3, 5, 6, 7])
        answers = [Fraction(int(repeat), 99), whole + repeating_fraction(str(prefix), str(digit))]
        text = (
            "將下列各循環小數化成分數。\n"
            rf"(1)\(0.\overline{{{repeat}}}\)。 (2)\({whole}.{prefix}\overline{{{digit}}}\)。"
        )
    parts = [
        part("p1", "(1)", latex_number(sp.Rational(answers[0].numerator, answers[0].denominator)), "fraction"),
        part("p2", "(2)", latex_number(sp.Rational(answers[1].numerator, answers[1].denominator)), "fraction"),
    ]
    return text, parts, ["循環節有兩位時，分母寫成 99；不循環的部分另外處理。"]


def gen_ex10(rng, source, original):
    diagonals = [sp.sqrt(6), sp.sqrt(3), sp.sqrt(6) / 2, sp.sqrt(3) / 2]
    parts = [part(f"d{index}", rf"第 {index} 條對角線", latex_number(value)) for index, value in enumerate(diagonals, 1)]
    parts.append(part("sum", "所有對角線長度的總和", r"2\sqrt{6}+2\sqrt{3}"))
    return None, parts, ["相鄰矩形的邊長比固定，對角線長度形成無窮等比級數。"]


def gen_pr13(rng, source, original):
    length = 1 if original else rng.choice([value for value in range(2, 26)])
    text = None if original else scaled_figure_text(source, r"{\overline{ AB }} =1", rf"{{\overline{{ AB }}}} ={length}")
    factor = sp.Integer(length)
    parts = [
        part("s1", r"\(S_1\)", latex_number(factor * sp.Rational(5, 3)), "fraction"),
        part("s2", r"\(S_2\)", latex_number(factor * sp.Rational(19, 9)), "fraction"),
        part("s3", r"\(S_3\)", latex_number(factor * sp.Rational(65, 27)), "fraction"),
        part("sn", r"\(S_n\)", rf"{3 * length}\left(1-\left(\frac{{2}}{{3}}\right)^{{n+1}}\right)", "expression"),
        part("limit", r"\(\lim_{n\to\infty} S_n\)", latex_number(3 * factor)),
    ]
    return text, parts, ["每次新增的線段數加倍，長度變為原來的三分之一。"]


def gen_ex11(rng, source, original):
    area = 1 if original else rng.choice([value for value in range(2, 26)])
    text = None if original else scaled_figure_text(source, "第一層黑色三角形的面積為1", f"第一層黑色三角形的面積為{area}")
    factor = sp.Integer(area)
    parts = [
        part("a2", r"\(a_2\)", latex_number(factor * sp.Rational(1, 2)), "fraction"),
        part("a3", r"\(a_3\)", latex_number(factor * sp.Rational(1, 4)), "fraction"),
        part("an", r"\(a_n\)", ("" if area == 1 else f"{area}") + (r"\cdot " if area != 1 else "") + r"\left(\frac{1}{2}\right)^{n-1}", "expression"),
        part("sum", "黑色三角形面積的總和", latex_number(2 * factor)),
    ]
    return text, parts, ["相鄰圖形中黑色三角形的面積比為固定值。"]


def gen_pr14(rng, source, original):
    area = 2 if original else rng.choice([value for value in range(1, 27) if value != 2])
    text = None if original else scaled_figure_text(source, "已知正方形ABCD的面積為2", f"已知正方形ABCD的面積為{area}")
    answer = sp.Rational(2, 3) * area
    return text, [part("answer", "所有著色等腰直角三角形面積的總和", latex_number(answer), "fraction")], [
        "相鄰兩層正方形的面積比為二分之一，著色區域每隔一層出現一次。",
        "最外層著色區域的面積是正方形面積的一半，之後每一層著色區域是前一層著色區域的四分之一。",
        r"著色面積形成首項為正方形面積的一半、公比為 \(\frac{1}{4}\) 的無窮等比級數。",
    ]


def gen_ex12(rng, source, original):
    if original:
        answer = sp.Rational(1, 3)
        text = None
    else:
        answer = rng.choice([sp.Rational(1, 2), sp.Rational(1, 4), sp.Rational(2, 3), sp.Rational(3, 4), 2])
        a = rng.choice([1, 2, 3])
        b = rng.choice([2, 3, 6])
        text = (
            rf"已知無窮數列 \(\left\langle{{c_n}}\right\rangle\) 中的每一項 \(c_n\) 都滿足" + "\n"
            + rf"\({latex_number(answer)}-\frac{{{a}}}{{{b}n}}\le c_n\le {latex_number(answer)}+\frac{{{a}}}{{{b}n}}\)，" + "\n"
            + rf"求 \({lim('c_n')}\) 的值。"
        )
    return text, [part("answer", "極限", latex_number(answer))], ["左右兩側的極限相同時，使用夾擠定理。"]


def gen_pr15(rng, source, original):
    if original:
        answer = sp.Rational(1, 3)
        text = None
    else:
        denominator = rng.choice([value for value in range(2, 12)])
        answer = sp.Rational(1, denominator)
        shift = rng.choice([1, 2, 3, 4, 5])
        text = (
            rf"已知無窮數列 \(\left\langle{{c_n}}\right\rangle\) 中的每一項 \(c_n\) 都滿足" + "\n"
            + rf"\(\frac{{n-{shift}}}{{{denominator}n}}\le c_n\le \frac{{n+{shift}}}{{{denominator}n}}\)，" + "\n"
            + rf"求 \({lim('c_n')}\) 的值。"
        )
    return text, [part("answer", "極限", latex_number(answer))], ["先求不等式左右兩側的極限。"]


def gen_ex13(rng, source, original):
    if original:
        text = None
    else:
        base = rng.choice([2, 3, 4, 5])
        power = rng.choice([1, 2, 3])
        coefficient = rng.choice([1, 2, 3, 4, 5])
        premise_power = power + 1
        start = 2
        while start ** premise_power > base ** start:
            start += 1
        # The premise must remain true for every later integer.
        while any(k ** premise_power > base ** k for k in range(start, start + 40)):
            start += 1
        numerator = f"n^{{{power}}}" if power > 1 else "n"
        if coefficient != 1:
            numerator = f"{coefficient}{numerator}"
        premise = rf"n^{{{premise_power}}}\le {base}^{{n}}"
        text = (
            rf"已知對任意正整數 \(n\ge {start}\)，不等式 \({premise}\) 恆成立，"
            + "求 \\(" + lim(rf"\frac{{{numerator}}}{{{base}^{{n}}}}") + "\\) 的值。"
        )
    return text, [part("answer", "極限", "0")], ["利用已知不等式夾出目標數列，再使用夾擠定理。"]


def gen_pr16(rng, source, original):
    if original:
        text = None
    else:
        function = rng.choice(["sin", "cos"])
        power = rng.choice([1, 2, 3])
        coefficient = rng.choice([1, 2, 3, 4, 5, 6])
        numerator = rf"\{function} n" if coefficient == 1 else rf"{coefficient}\{function} n"
        denominator = "n" if power == 1 else rf"n^{{{power}}}"
        bound = "1" if coefficient == 1 else str(coefficient)
        text = (
            rf"已知對任意正整數 \(n\)，不等式 \(-{bound}\le {numerator}\le {bound}\) 恆成立，"
            + "求 \\(" + lim(rf"\frac{{{numerator}}}{{{denominator}}}") + "\\) 的值。"
        )
    return text, [part("answer", "極限", "0")], ["正弦與餘弦的值介於 −1 與 1 之間。"]


def gen_pr17(rng, source, original):
    mpmath.mp.dps = 50
    if original:
        exponents = [1000, -1000, 10000, -10000]
        text = None
    else:
        small = rng.choice([100, 500, 1000, 2000])
        large = small * rng.choice([5, 10])
        exponents = [small, -small, large, -large]
        order = list(range(4))
        rng.shuffle(order)
        exponents = [exponents[index] for index in order]
    values = []
    options = []
    for exponent in exponents:
        magnitude = abs(exponent)
        if exponent > 0:
            value = (1 + mpmath.mpf(1) / magnitude) ** magnitude
            options.append(rf"\(\left(1+\frac{{1}}{{{magnitude}}}\right)^{{{magnitude}}}\)")
        else:
            value = (1 - mpmath.mpf(1) / magnitude) ** magnitude
            options.append(rf"\(\left(1-\frac{{1}}{{{magnitude}}}\right)^{{{magnitude}}}\)")
        values.append(value)
    distances = [abs(value - mpmath.e) for value in values]
    answer = str(distances.index(min(distances)) + 1)
    if not original:
        text = "選出最接近 \\(e\\) 的選項。\n" + " ".join(f"({index}){item}" for index, item in enumerate(options, 1))
    parts = [part("choice", "最接近 e 的選項", answer, "single_choice", choices=choice_options(options))]
    return text, parts, ["回想常數 e 的數列定義，並比較各選項中底數與指數的形式。"]


def gen_true_false(rng, source, original, key):
    if original:
        answers = {"tf1": "×", "tf2": "○", "tf3": "×"}
        text = None
        answer = answers[key]
    else:
        if key == "tf1":
            constant = rng.choice([value for value in range(-12, 13) if value not in (0,)])
            claim_divergent = rng.choice([True, False])
            statement = rf"無窮數列 \(\left\langle{{{constant}}}\right\rangle\) 為{'發散' if claim_divergent else '收斂'}數列。"
            answer = "×" if claim_divergent else "○"
        elif key == "tf2":
            coefficient = rng.choice([-1, 1, 2, -3])
            power = rng.choice([1, 2, 3])
            claim_zero = rng.choice([True, False])
            claimed = "0" if claim_zero else str(rng.choice([1, 2]))
            statement = rf"無窮數列 \(\left\langle{{\frac{{{coefficient}(-1)^n}}{{n^{{{power}}}}}}}\right\rangle\) 的極限為 {claimed}。"
            answer = "○" if claim_zero else "×"
        else:
            ratio = rng.choice([
                "-1", "2", "-2", "3", "-3", "4",
                r"\frac{1}{2}", r"-\frac{1}{3}", r"\frac{2}{3}", r"-\frac{1}{2}",
                r"\frac{1}{3}", r"\frac{3}{4}", r"-\frac{2}{3}", r"\frac{1}{4}", r"-\frac{3}{4}",
                "5", "-5", r"\frac{1}{5}", r"-\frac{1}{4}", r"\frac{2}{5}", r"-\frac{3}{5}",
                r"\frac{4}{5}", r"-\frac{1}{5}", r"\frac{3}{5}",
            ])
            value = sp.Rational(ratio.replace(r"\frac{", "").replace("}", "").replace("{", "/")) if "frac" in ratio else sp.Integer(ratio)
            statement = rf"無窮等比級數 \(1+({ratio})+({ratio})^2+({ratio})^3+\cdots\) 的和為 \(\frac{{1}}{{1-({ratio})}}\)。"
            answer = "○" if abs(value) < 1 else "×"
        text = "下列敘述對的打「○」，錯的打「×」。\n" + statement
    parts = [part("answer", "○ 或 ×", answer, "true_false",
                  choices=[{"value": "○", "label": "○"}, {"value": "×", "label": "×"}])]
    return text, parts, ["依收斂的定義或無窮等比級數的收斂條件判斷。"]


def gen_basic1(rng, source, original):
    if original:
        items = [(True, 0), (True, 2), (False, None), (True, 0)]
        text = None
    else:
        constant = rng.choice([1, 2, 3, 4, -2])
        base = rng.choice([2, 3, 4])
        numerator = rng.choice([2, 3, 4])
        denominator = numerator + rng.choice([1, 2, 3])
        items = [(True, 0), (True, constant), (False, None), (True, 0)]
        text = (
            "判斷下列各無窮數列為收斂或發散數列；若為收斂數列，求其極限。\n"
            rf"(1)\(\left\langle{{\frac{{{rng.choice([2, 3, 4])}}}{{n+{rng.choice([1, 2, 3])}}}}}\right\rangle\)。 "
            rf"(2)\(\left\langle{{{constant}-\frac{{1}}{{n^{{2}}}}}}\right\rangle\)。 "
            rf"(3)\(\left\langle{{{base}^{{n}}}}\right\rangle\)。 "
            rf"(4)\(\left\langle{{\frac{{(-{numerator})^{{n}}}}{{{denominator}^{{n+1}}}}}}\right\rangle\)。"
        )
    parts = []
    for index, (convergent, limit) in enumerate(items, 1):
        parts.extend(convergence_parts(f"p{index}", f"({index})", convergent, limit))
    return text, parts, ["逐一判斷各項是否趨近固定值；底數絕對值大於 1 的乘方會發散。"]


def gen_basic2(rng, source, original):
    if original:
        answers = [2, 6]
        text = None
    else:
        constant = rng.choice([1, 2, 3, 4, -1])
        left = rng.choice([2, 3, 4])
        right = rng.choice([2, 3, 5])
        answers = [constant, left * right]
        text = (
            "求下列各極限。\n"
            "(1)\\(" + lim(rf"\left(\frac{{15}}{{n^{{2}}}}-\left(\frac{{2}}{{3}}\right)^{{n}}+{constant}\right)") + "\\)。 "
            + "(2)\\(" + lim(rf"\left(\left({left}+\frac{{1}}{{5^{{n}}}}\right)\left({right}-\frac{{1}}{{n}}\right)\right)") + "\\)。"
        )
    parts = [part(f"p{index}", f"({index})", latex_number(answer)) for index, answer in enumerate(answers, 1)]
    return text, parts, ["利用極限的四則運算，並注意趨近 0 的項。"]


def gen_basic3(rng, source, original):
    if original:
        answers = [-2, 0, 3]
        text = None
    else:
        a = rng.choice([-3, -2, 2, 3, 4])
        b = rng.choice([1, 2, 4])
        small, large = rng.choice([(2, 3), (2, 5), (3, 4), (3, 5)])
        shift = rng.choice([0, 1, 2])
        answers = [sp.Rational(a, b), 0, sp.Integer(large) ** shift]
        text = (
            "求下列各極限。\n"
            "(1)\\(" + lim(rf"\frac{{{a}n^{{2}}+1}}{{{b}n^{{2}}-1}}") + "\\)。 "
            + "(2)\\(" + lim(rf"\frac{{2n^{{2}}-n+3}}{{n^{{3}}+n+1}}") + "\\)。 "
            + "(3)\\(" + lim(rf"\frac{{{small}^{{n}}+{large}^{{n+{shift}}}}}{{{small}^{{n+1}}+{large}^{{n}}}}") + "\\)。"
        )
    parts = [part(f"p{index}", f"({index})", latex_number(answer)) for index, answer in enumerate(answers, 1)]
    return text, parts, ["比較次數，或將分子與分母同除以較大的指數項。"]


def gen_basic5(rng, source, original):
    return gen_series_convergence(rng, source, original, "basic5")


def gen_basic6(rng, source, original):
    if original:
        first = 4
        third = sp.Rational(4, 9)
        text = None
    else:
        first = rng.choice([2, 3, 4, 5, 6, 7, 8, 9, 10, 12])
        ratio_abs = rng.choice([sp.Rational(1, 2), sp.Rational(1, 3), sp.Rational(2, 3), sp.Rational(1, 4), sp.Rational(3, 4)])
        third = sp.simplify(first * ratio_abs**2)
        text = (
            rf"有一無窮等比級數，其第一項為 {first}，第三項為 \({latex_number(third)}\)，求此級數的和。"
            + "\n（有兩解）"
        )
    ratio = sp.sqrt(sp.simplify(third / first))
    answers = sorted([sp.simplify(first / (1 - ratio)), sp.simplify(first / (1 + ratio))], key=lambda value: float(value))
    expected = [latex_number(value) for value in answers]
    parts = [
        part("solution_1", "其中一解", expected[0], "number", solution_set="sums", solution_values=expected),
        part("solution_2", "另一解", expected[1], "number", solution_set="sums", solution_values=expected),
    ]
    return text, parts, ["由第三項與第一項的比求出公比的平方，公比有正、負兩種可能。"]


def gen_basic7(rng, source, original):
    area = 1 if original else rng.choice([value for value in range(2, 26)])
    text = None if original else scaled_figure_text(source, r"面積為 \(1\) 的正三角形", rf"面積為 \({area}\) 的正三角形")
    factor = sp.Integer(area)
    parts = [
        part("s1", r"\(S_1\)", latex_number(factor * sp.Rational(1, 4)), "fraction"),
        part("s2", r"\(S_2\)", latex_number(factor * sp.Rational(7, 16)), "fraction"),
        part("sn", r"\(S_n\)", ("" if area == 1 else f"{area}") + (r"\left(" if area != 1 else "") + r"1-\left(\frac{3}{4}\right)^n" + (r"\right)" if area != 1 else ""), "expression"),
        part("limit", r"\(\lim_{n\to\infty} S_n\)", latex_number(factor)),
    ]
    return text, parts, ["每次塗黑的面積是尚未塗色面積的四分之一。"]


def gen_basic8(rng, source, original):
    if original:
        first = 1050
        text = None
    else:
        first = rng.choice([100 * value for value in range(2, 26) if 100 * value != 1050])
        text = (
            "比特幣是以區塊鏈作為技術的加密貨幣，其發行數量的規則為「下一個週期的發行數量為上一個週期的一半」，舉例如下。\n"
            rf"(1) 第 \(1\) 個週期發行 \({first}\) 萬顆。" + "\n"
            rf"(2) 第 \(2\) 個週期發行 \({first // 2}\) 萬顆。" + "\n"
            rf"(3) 第 \(3\) 個週期發行 {decimal_text(Fraction(first, 4))} 萬顆。" + "\n"
            "如果依照以上的規則（無窮地）繼續下去，試求比特幣發行的總數量。"
        )
    return text, [part("answer", "總數量（萬顆）", 2 * first, "quantity")], [
        r"發行量形成公比為 \(\frac{1}{2}\) 的無窮等比級數。"
    ]


def gen_adv9(rng, source, original):
    if original:
        answers = [1, 0]
        text = None
    else:
        coefficient = rng.choice(list(range(1, 13)))
        base = rng.choice([2, 3, 4, 5])
        larger = base + rng.choice([1, 2, 3])
        answers = [sp.Rational(coefficient, 2), 0]
        text = (
            "求下列各極限。\n"
            "(1)\\(" + lim(rf"\frac{{{coefficient}+{2 * coefficient}+{3 * coefficient}+\cdots+{coefficient}n}}{{n^{{2}}}}") + "\\)。 "
            + "(2)\\(" + lim(rf"\frac{{1+{base}+{base}^{{2}}+\cdots+{base}^{{n-1}}}}{{{larger}^{{n}}}}") + "\\)。"
        )
    parts = [part(f"p{index}", f"({index})", latex_number(answer)) for index, answer in enumerate(answers, 1)]
    return text, parts, ["先求有限和的公式，再計算極限。"]


def gen_adv10(rng, source, original):
    if original:
        top, bottom = 3, 5
        text = None
    else:
        # bottom == top + 1 makes the first two displayed terms equal.
        # bottom = 3 only allows top = 2, which has that relation.
        bottom = rng.choice(list(range(4, 13)))
        top = rng.choice([value for value in range(2, 9) if value < bottom and bottom != value + 1])
        displayed = []
        for power in (1, 2, 3):
            value = Fraction(top ** power - 1, bottom ** power)
            if value.denominator == 1:
                displayed.append(str(value.numerator))
            else:
                displayed.append(rf"\frac{{{value.numerator}}}{{{value.denominator}}}")
        text = rf"求無窮級數 \({displayed[0]}+{displayed[1]}+{displayed[2]}+\cdots+\frac{{{top}^{{n}}-1}}{{{bottom}^{{n}}}}+\cdots\) 的和。"
    answer = sp.simplify(
        sp.Rational(top, bottom) / (1 - sp.Rational(top, bottom))
        - sp.Rational(1, bottom) / (1 - sp.Rational(1, bottom))
    )
    return text, [part("answer", "和", latex_number(answer), "fraction")], [
        "把一般項拆成兩個無窮等比級數，分別求和後相減。"
    ]


def gen_adv11(rng, source, original):
    if original:
        faces = 6
        winning = 1
        text = None
    else:
        faces = rng.choice(list(range(4, 13)))
        winning = rng.choice([value for value in range(1, 5) if value < faces])
        points = "、".join(rf"\({value}\)" for value in range(faces - winning + 1, faces + 1))
        condition = f"當擲出點數為 {points} 時" if winning == 1 else f"當擲出點數為 {points} 之一時"
        text = (
            f"甲、乙兩人輪流投擲一粒有 {faces} 個面的公正骰子，約定如下：{condition}，此人獲勝；"
            "當擲出其他點數時，改由另一人投擲。已知由甲先投擲，求甲獲勝的機率。"
        )
    p = sp.Rational(winning, faces)
    q = 1 - p
    answer = sp.simplify(p / (1 - q**2))
    return text, [part("answer", "甲獲勝的機率", latex_number(answer), "fraction")], [
        "甲可在第 1、3、5……次投擲時獲勝，將這些機率相加形成無窮等比級數。"
    ]


def gen_adv12(rng, source, original):
    if original:
        limit_a = 3
        multiplier = 3
        added = 2
        text = None
    else:
        multiplier = rng.choice([2, 3, 4, 5, 6])
        limit_b = rng.choice([1, 2, 3, 4])
        limit_a = multiplier * limit_b
        # Lower and upper bounds meet at the same limit only when
        # limit_b + added = limit_a = multiplier * limit_b.
        added = limit_a - limit_b
        text = (
            rf"已知對任意正整數 \(n\)，不等式 \(b_n+{added}+\frac{{1}}{{n}}\le a_n\le {multiplier}b_n\) 恆成立，" + "\n"
            + rf"且 \({lim('a_n')}={limit_a}\)，求 \({lim('b_n')}\) 的值。"
        )
    # Original: b_n + (2n+1)/n <= a_n <= 3 b_n, lim a_n = 3.
    # If lim b_n = L: L + 2 <= 3 <= 3L, so L = 1.
    if original:
        answer = 1
    else:
        answer = sp.Rational(limit_a, multiplier)
    return text, [part("answer", "極限", latex_number(answer))], [
        "對不等式取極限，得到所求極限同時滿足的上下界。"
    ]


GENERATORS = {
    "ex1": gen_ex1,
    "pr1": gen_pr1,
    "pr2": gen_pr2,
    "ex2": gen_ex2,
    "pr3": gen_pr3,
    "ex3": lambda rng, source, original: gen_given_limits(rng, source, original, "ex3"),
    "pr4": lambda rng, source, original: gen_given_limits(rng, source, original, "pr4"),
    "ex4": gen_ex4,
    "pr5": gen_pr5,
    "ex5": lambda rng, source, original: gen_difference(rng, source, original, "ex5"),
    "pr6": lambda rng, source, original: gen_difference(rng, source, original, "pr6"),
    "ex6": gen_ex6,
    "pr7": gen_pr7,
    "pr8": gen_pr8,
    "ex7": lambda rng, source, original: gen_finite_sum(rng, source, original, "ex7"),
    "pr9": lambda rng, source, original: gen_finite_sum(rng, source, original, "pr9"),
    "pr10": gen_pr10,
    "ex8": lambda rng, source, original: gen_series_convergence(rng, source, original, "ex8"),
    "pr11": lambda rng, source, original: gen_series_convergence(rng, source, original, "pr11"),
    "ex9": gen_ex9,
    "pr12": gen_pr12,
    "ex10": gen_ex10,
    "pr13": gen_pr13,
    "ex11": gen_ex11,
    "pr14": gen_pr14,
    "ex12": gen_ex12,
    "pr15": gen_pr15,
    "ex13": gen_ex13,
    "pr16": gen_pr16,
    "pr17": gen_pr17,
    "tf1": lambda rng, source, original: gen_true_false(rng, source, original, "tf1"),
    "tf2": lambda rng, source, original: gen_true_false(rng, source, original, "tf2"),
    "tf3": lambda rng, source, original: gen_true_false(rng, source, original, "tf3"),
    "basic1": gen_basic1,
    "basic2": gen_basic2,
    "basic3": gen_basic3,
    "basic4": lambda rng, source, original: gen_difference(rng, source, original, "basic4"),
    "basic5": gen_basic5,
    "basic6": gen_basic6,
    "basic7": gen_basic7,
    "basic8": gen_basic8,
    "adv9": gen_adv9,
    "adv10": gen_adv10,
    "adv11": gen_adv11,
    "adv12": gen_adv12,
}


def clean_variant_text(text):
    """Normalize generated notation without changing the mathematical value."""
    text = text.replace("+-", "-").replace("--", "+")
    text = re.sub(r"\+0(?=[)}\]])", "", text)
    text = re.sub(r"\^\{n\+0\}", "^{n}", text)
    text = re.sub(r"\^\{1\}", "", text)
    text = re.sub(r"(?<![0-9.])1n(?![0-9])", "n", text)
    text = re.sub(r"(?<![0-9])1\(\\cdots", r"(\\cdots", text)
    text = re.sub(r"(?<![0-9])1\(1\+", r"(1+", text)
    text = re.sub(r"\\frac\{(-?)1\(-1\)\^n\}", r"\\frac{\1(-1)^n}", text)
    text = re.sub(r"\\frac\{([1-9])(-1)\^n\}", r"\\frac{\1(-1)^n}", text)

    def simplify_fraction(match):
        numerator = int(match.group(1))
        denominator = int(match.group(2))
        value = Fraction(numerator, denominator)
        if value.denominator == 1:
            return str(value.numerator)
        return rf"\frac{{{value.numerator}}}{{{value.denominator}}}"

    text = re.sub(
        r"\\frac\{(\d+)\}\{(\d+)n\}",
        lambda match: (
            rf"\frac{{{Fraction(int(match.group(1)), int(match.group(2))).numerator}}}{{n}}"
            if Fraction(int(match.group(1)), int(match.group(2))).denominator == 1
            else rf"\frac{{{Fraction(int(match.group(1)), int(match.group(2))).numerator}}}{{{Fraction(int(match.group(1)), int(match.group(2))).denominator}n}}"
        ),
        text,
    )
    text = re.sub(
        r"(?<![0-9])(\d+)\\cdot 3\\left",
        lambda match: str(3 * int(match.group(1))) + r"\left",
        text,
    )
    text = re.sub(r"\\frac\{-(\d+)\}\{(\d+)\}", r"-\\frac{\1}{\2}", text)
    text = re.sub(r"(?<![0-9])-1\(-1\)\^n", r"-(-1)^n", text)
    return text


_VARIANT_CACHE = {}


def _signature(question):
    choices = []
    for item in question["answer_contract"]["parts"]:
        choices.append(tuple(str(choice.get("label")) for choice in item.get("choices") or []))
    text = re.sub(r"\s+", "", question["question_text"])
    return (text, tuple(choices))


def build(source, seed=0):
    """Build a question, keeping seeds 1 through 19 distinct from earlier seeds."""
    order = int(source["source_order"])
    key = KEYS[order]
    seed = int(seed or 0)
    if seed == 0 or key in FIXED_FIGURE_KEYS or seed > 19:
        return _build(source, seed)
    cache_key = (key, seed, source.get("problem_text"))
    if cache_key in _VARIANT_CACHE:
        cached = dict(_VARIANT_CACHE[cache_key])
        # The cached variant keeps the seed used to build it; report the requested seed.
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


def _build(source, seed=0):
    order = int(source["source_order"])
    key = KEYS[order]
    seed = int(seed or 0)
    original = seed == 0 or key in FIXED_FIGURE_KEYS
    if key in SCALED_FIGURE_KEYS and seed != 0:
        original = False
    rng = rng_for(seed, key)
    text, parts, hints = GENERATORS[key](rng, source, original)
    if original or text is None:
        text = original_text(source)
    else:
        text = clean_variant_text(text)
        for item in parts:
            if isinstance(item.get("answer"), str) and item.get("checker") == "expression":
                item["answer"] = clean_variant_text(item["answer"])
            for choice in item.get("choices") or []:
                if isinstance(choice, dict) and isinstance(choice.get("label"), str):
                    choice["label"] = clean_variant_text(choice["label"])
    figures = list(source.get("figures") or [])
    solution = str(source.get("detailed_solution") or "") if original else ""
    hints = list(hints)
    extras = [
        "先確認題目要求的是數列的極限、級數的和，或是收斂與發散的判斷。",
        "把計算過程寫在手寫區，再將每個小題的結果填入對應欄位。",
    ]
    for extra in extras:
        if len(hints) >= 3:
            break
        if extra not in hints:
            hints.append(extra)
    solution = build_reference(key, solution, parts, hints)
    contract = {
        "answer_type": "multi_part",
        "checker_key": SOURCE_CHECKER,
        "parts": parts,
        "presentation_mode": "multi_part",
    }
    question = {
        "question_text": text,
        "question": text,
        "correct_answer": {item["key"]: item["answer"] for item in parts},
        "answer": {item["key"]: item["answer"] for item in parts},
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
        "records_skill_mastery": order <= 30,
        "chapter_assessment": order > 30,
        "assessment_total_score": False if order > 30 else None,
        "question_layout": "general_high_multipart",
        "variation_available": key not in FIXED_FIGURE_KEYS,
        "generator_mode": "original_fallback" if key in FIXED_FIGURE_KEYS else "generated",
        "original_retention_reason": "教材原圖印有邊長 2 與 2√2，改變尺寸會與圖上標示衝突，因此保留原題與原圖。" if key in FIXED_FIGURE_KEYS else None,
        "explanation": solution,
        "detailed_solution": solution,
        "keyboard_groups": list(KEYBOARD),
        "source_id": source.get("id"),
        "textbook_example_id": source.get("id"),
        "source_order": order,
        "builder_key": key,
        "skill_id": source.get("skill_id"),
        "seed": seed,
        "variant": not original,
        "fixed_source": key in FIXED_FIGURE_KEYS,
        "fixed_original": key in FIXED_FIGURE_KEYS,
        "figures": figures,
        "image_assets": figures,
        "source_contract_version": CONTRACT_VERSION,
        "graded": True,
        "handwriting": {
            "enabled": any(item.get("handwriting") for item in parts),
            "fields": [item["key"] for item in parts if item.get("handwriting")],
        },
    }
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
    if key == "basic6":
        question["answer_instruction"] = "兩個解都要寫出，兩個解的先後可以交換。"
    if key in {"ex9", "pr12"}:
        question["answer_instruction"] = "請寫成分數。"
    return question
