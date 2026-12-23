"""Source-faithful questions for elective mathematics A upper unit 2.

Seed 0 reproduces the imported textbook stem, including its figures.
Later seeds vary parameters within the same question type and recompute answers.
Drawing questions and proof questions keep the original textbook statement.
"""
from __future__ import annotations

from fractions import Fraction
import random
import re

import sympy as sp

from .checkers import SOURCE_CHECKER

CONTRACT_VERSION = "elective_a1_u02_source_contract_2026_12_22"
X = sp.Symbol("x", real=True)

KEYS = {
    1: "ex1", 2: "pr1", 3: "ex2", 4: "pr2", 5: "ex3", 6: "pr3", 7: "pr4",
    8: "ex4", 9: "pr5", 10: "ex5", 11: "pr6", 12: "ex6", 13: "pr7",
    14: "ex7", 15: "pr8", 16: "ex8", 17: "pr9", 18: "ex9", 19: "pr10",
    20: "ex10", 21: "pr11", 22: "ex11", 23: "pr12", 24: "ex12", 25: "pr13",
    26: "ex13", 27: "pr14", 28: "ex14", 29: "pr15", 30: "ex15", 31: "pr16",
    32: "ex16", 33: "pr17", 34: "ex17", 35: "pr18",
    36: "tf1", 37: "tf2", 38: "tf3", 39: "tf4",
    40: "basic1", 41: "basic2", 42: "basic3", 43: "basic4", 44: "basic5", 45: "basic6",
    46: "basic7", 47: "basic8", 48: "basic9", 49: "basic10", 50: "basic11", 51: "basic12",
    52: "adv13", 53: "adv14", 54: "adv15", 55: "adv16",
}

# 徒手作圖題保留教材原題。作圖本身不自動評分；可判分的定義域、值域與反函數照常判分。
DRAWING_KEYS = {"ex1", "pr1", "ex2", "pr2", "ex6", "pr7"}
DRAWING_ONLY_KEYS = {"pr2"}
# 介值定理證明題保留教材原題，以參考解法自學，不自動評分。
PROOF_KEYS = {"ex17", "pr18", "basic12"}
# 題面依附教材原圖的題目保留原題與原圖。
FIXED_FIGURE_KEYS = {"basic2", "basic6"}
FIXED_KEYS = DRAWING_KEYS | PROOF_KEYS | FIXED_FIGURE_KEYS
UNGRADED_KEYS = DRAWING_ONLY_KEYS | PROOF_KEYS


def lx(expr):
    expr = sp.sympify(expr)
    text = sp.latex(expr)
    text = text.replace(r"\left|", r"\left|").strip()
    return text


def num(value):
    value = sp.nsimplify(value)
    if value.is_Rational:
        if value.q == 1:
            return str(value.p)
        sign = "-" if value < 0 else ""
        return rf"{sign}\frac{{{abs(value.p)}}}{{{value.q}}}"
    return sp.latex(value)


def lim(point, body):
    return rf"\mathop{{lim}}\limits_{{x\to {point}}} {body}"


def part(key, label, answer, checker="number", **extra):
    item = {
        "key": key,
        "label": label,
        "answer": str(answer),
        "checker": checker,
        "input_mode": "choice" if checker in {"choice", "true_false", "single_choice", "multi_choice", "yes_no", "existence", "equality"} else "text",
        "handwriting": checker not in {"choice", "true_false", "single_choice", "multi_choice", "yes_no", "existence", "equality"},
        "scored": True,
    }
    item.update(extra)
    return item


def options(values):
    return [{"value": value, "label": value} for value in values]


YES_NO = options(["有", "沒有"])
EXISTENCE = options(["存在", "不存在"])
EQUALITY = options(["相等", "不相等"])
TRUE_FALSE = [{"value": "○", "label": "○"}, {"value": "×", "label": "×"}]


def choice_options(values):
    return [{"value": str(index), "label": f"({index}) {text}"} for index, text in enumerate(values, 1)]


def rng_for(seed, key):
    return random.Random(f"elective-a1-u02:{key}:{int(seed)}")


def original_text(source):
    return str(source.get("problem_text") or "")


def signed(value, *, first=False):
    value = sp.nsimplify(value)
    if first:
        return num(value)
    return ("+" if value >= 0 else "-") + num(abs(value))


def linear(a, b, var="x"):
    a, b = sp.nsimplify(a), sp.nsimplify(b)
    if a == 1:
        head = var
    elif a == -1:
        head = "-" + var
    else:
        head = f"{num(a)}{var}"
    if b == 0:
        return head
    return head + signed(b)


def quadratic(a, b, c):
    pieces = []
    for coefficient, power in ((a, "x^{2}"), (b, "x"), (c, "")):
        coefficient = sp.nsimplify(coefficient)
        if coefficient == 0:
            continue
        if not pieces:
            if power and coefficient == 1:
                pieces.append(power)
            elif power and coefficient == -1:
                pieces.append("-" + power)
            else:
                pieces.append(num(coefficient) + power)
        else:
            sign = "+" if coefficient > 0 else "-"
            magnitude = abs(coefficient)
            body = power if power and magnitude == 1 else num(magnitude) + power
            pieces.append(sign + body)
    return "".join(pieces) or "0"


def poly(expr):
    return sp.latex(sp.expand(expr))


# ---------------------------------------------------------------------------
# Generators
# ---------------------------------------------------------------------------

def gen_ex1(rng, source, original):
    parts = [
        part("domain", "定義域", r"\{x\in\mathbb{R}\mid x\ne 0\}", "set"),
        part("range", "值域", r"\{1,-1\}", "set"),
    ]
    return None, parts, [
        r"分式的分母不可為 0，先由這個條件找出定義域。",
        r"分別討論 \(x>0\) 與 \(x<0\) 時 \(|x|\) 等於什麼，再寫出函數值。",
        "圖形請畫在手寫區，並與參考解法中的教材圖形自行比對；作圖不自動評分。",
    ], r"定義域為 \(\{x\in\mathbb{R}\mid x\ne 0\}\)。當 \(x>0\) 時 \(y=1\)；當 \(x<0\) 時 \(y=-1\)。值域為 \(\{1,-1\}\)。圖形如教材解答圖。"


def gen_pr1(rng, source, original):
    parts = [
        part("domain", "定義域", r"\mathbb{R}", "set"),
        part("range", "值域", r"[0,\infty)", "set"),
    ]
    return None, parts, [
        r"絕對值對任意實數都有意義。",
        r"\(|x|\) 的值不會小於 0，再確認每個非負數都能成為函數值。",
        "圖形請畫在手寫區，並與參考解法自行比對；作圖不自動評分。",
    ], r"定義域為所有實數 \(\mathbb{R}\)。當 \(x\ge 0\) 時 \(y=x\)；當 \(x<0\) 時 \(y=-x\)。圖形是以原點為頂點、開口向上的 V 字形。因為 \(|x|\ge 0\)，且每個非負數都是某個 \(x\) 的絕對值，值域為 \([0,\infty)\)。"


def gen_ex2(rng, source, original):
    parts = [
        part("domain", "定義域", r"\mathbb{R}", "set"),
        part("range", "值域", r"\mathbb{Z}", "set"),
    ]
    return None, parts, [
        r"高斯函數 \([x]\) 表示不超過 \(x\) 的最大整數。",
        r"在每個區間 \(n\le x<n+1\) 上，函數值都是整數 \(n\)。",
        "圖形請畫在手寫區，並與參考解法中的教材圖形自行比對；作圖不自動評分。",
    ], r"定義域為所有實數 \(\mathbb{R}\)。當 \(n\le x<n+1\) 時，\([x]=n\)，圖形為階梯狀，每段左端為實心點、右端為空心點。值域為所有整數 \(\mathbb{Z}\)。圖形如教材解答圖。"


def gen_pr2(rng, source, original):
    parts = [part("drawing", "圖形", "自學", "drawing", scored=False)]
    return None, parts, [
        r"先列出 \(0\le x\le 6\) 中的質數 2、3、5。",
        r"\(\pi(x)\) 在每個質數處增加 1，在兩個質數之間保持不變。",
        "畫完後按「查看參考解法」自行比對；作圖不自動評分。",
    ], (
        r"小於 2 的質數不存在，所以 \(0\le x<2\) 時 \(\pi(x)=0\)。"
        r"\(2\le x<3\) 時 \(\pi(x)=1\)；\(3\le x<5\) 時 \(\pi(x)=2\)；\(5\le x\le 6\) 時 \(\pi(x)=3\)。"
        r"圖形為階梯狀：每一段的左端點是實心點，右端點是空心點；在 \(x=6\) 處函數值為 3。"
    )


def gen_ex3(rng, source, original):
    if original:
        start, base, step, inc, budget = 1250, 90, 200, 5, 500
        text = None
    else:
        start = rng.choice([1000, 1200, 1500, 1250, 1300])
        base = rng.choice([70, 80, 85, 90, 100])
        step = rng.choice([200, 250, 300, 150])
        inc = rng.choice([5, 10])
        units = rng.choice(range(20, 90))
        budget = base + inc * units
        text = (
            rf"某城市的計程車車資計費方式為：前 \({start}\) 公尺，基本收費 \({base}\) 元，超過 \({start}\) 公尺的部分，"
            rf"每 \({step}\) 公尺加收 \({inc}\) 元，不足 \({step}\) 公尺以 \({step}\) 公尺計算。已知搭乘x公尺所需支付的車資為" "\n"
            rf"\(f\left(x\right)=\left\{{\begin{{array}}{{l}} a\ ,\ 當\ 0 < x\le {start} \\ {base}+{inc}\times\left(-\left[\frac{{b-x}}{{{step}}}\right]\right)\ ,\ 當\ x>{start} \end{{array}}\right.\)" "\n"
            rf"元，其中 \(a,\ b\) 為實數，符號 \(\left[\quad\right]\) 為高斯符號，回答下列問題。" "\n"
            rf"(1)實數 \(a=\) 。" "\n" rf"(2)實數 \(b=\) 。" "\n" rf"(3)車資 \({budget}\) 元最多可搭乘多少公尺？"
        )
    units = (budget - base) // inc
    maximum = start + step * units
    parts = [
        part("p1", "(1) a", str(base)),
        part("p2", "(2) b", str(start)),
        part("p3", "(3) 最多可搭乘的公尺數", str(maximum), "quantity"),
    ]
    solution = (
        rf"(1) 基本收費為 {base} 元，所以 \(a={base}\)。" "\n"
        rf"(2) 當 \({start}<x\le {start + step}\) 時車資仍為 {base} 元，得 \(\left[\frac{{b-x}}{{{step}}}\right]=-1\)，即 \(b<x\le b+{step}\)，所以 \(b={start}\)。" "\n"
        rf"(3) 令 \({base}+{inc}\times\left(-\left[\frac{{{start}-x}}{{{step}}}\right]\right)={budget}\)，得 \(\left[\frac{{{start}-x}}{{{step}}}\right]=-{units}\)，"
        rf"即 \({start + step * (units - 1)}<x\le {maximum}\)。最多可搭乘 {maximum} 公尺。"
    )
    return text, parts, [
        "基本收費就是前段的固定車資。",
        rf"超過基本里程後，利用高斯符號 \(-1\le u<0\) 的範圍判斷係數。",
        "由指定車資反推高斯符號的值，再解不等式的右端。",
    ], solution


def gen_pr3(rng, source, original):
    if original:
        start, base, inc, minutes, budget = 6, 15, Fraction(5, 2), Fraction(39, 2), 100
        text = None
        time_text = r"19 分30秒"
    else:
        start = rng.choice([5, 6, 8, 10])
        base = rng.choice([10, 12, 15, 20])
        inc = rng.choice([Fraction(5, 2), Fraction(2), Fraction(3), Fraction(3, 2)])
        whole = rng.choice(range(12, 40))
        minutes = Fraction(2 * whole + 1, 2)
        steps_needed = -(-(minutes - start).numerator // (minutes - start).denominator)
        units = rng.choice([u for u in range(10, 40) if (inc * u).denominator == 1])
        budget = base + inc * units
        mins = int(minutes)
        time_text = f"{mins} 分30秒"
        text = (
            r"已知租借某共乘機車x分鐘所需支付的租金為" "\n"
            rf"\(f\left(x\right)=\left\{{\begin{{array}}{{l}} {base}\ ,\ 當\ 0 < x\le {start} \\ {base}+{num(sp.Rational(inc.numerator, inc.denominator))}\times\left(-\left[{start}-x\right]\right)\ ,\ 當\ x>{start} \end{{array}}\right.\)" "\n"
            r"元，其中符號 \(\left[\quad\right]\) 為高斯符號，回答下列問題。" "\n"
            rf"(1)租借 \({mins}\) 分30秒的租金為多少元？" "\n" rf"(2)租金 \({num(sp.Rational(budget.numerator, budget.denominator))}\) 元最多可使用多少時間？"
        )
    extra = minutes - start
    count = -((-extra.numerator) // extra.denominator)
    rent = base + inc * count
    units = int((budget - base) / inc)
    longest = start + units
    parts = [
        part("p1", "(1) 租金（元）", num(sp.Rational(rent.numerator, rent.denominator)), "quantity"),
        part("p2", "(2) 最多可使用的分鐘數", str(longest), "quantity"),
    ]
    solution = (
        rf"(1) {time_text}為 \({num(sp.Rational(minutes.numerator, minutes.denominator))}\) 分鐘。"
        rf"\(-\left[{start}-{num(sp.Rational(minutes.numerator, minutes.denominator))}\right]={count}\)，"
        rf"租金為 \({base}+{num(sp.Rational(inc.numerator, inc.denominator))}\times {count}={num(sp.Rational(rent.numerator, rent.denominator))}\) 元。" "\n"
        rf"(2) 令 \({base}+{num(sp.Rational(inc.numerator, inc.denominator))}\times\left(-\left[{start}-x\right]\right)={num(sp.Rational(budget))}\)，得 \(-\left[{start}-x\right]={units}\)，"
        rf"即 \({longest - 1}<x\le {longest}\)。最多可使用 {longest} 分鐘。"
    )
    return text, parts, [
        "先把分與秒換成以分鐘為單位的數。",
        r"超過基本時間後，每增加一分鐘（不足一分鐘以一分鐘計）加收一次費用。",
        "由租金反推加收次數，取不等式允許的最大時間。",
    ], solution


def gen_pr4(rng, source, original):
    if original:
        text = None
        statements = [
            (r"\(f\left(x\right)\) 為偶函數", True),
            (r"\(f\left(x\right)\) 的圖形對稱於y軸", True),
            (r"\(g\left(x\right)\) 的圖形對稱於原點", True),
            (r"\(h\left(x\right)\) 為偶函數", False),
            (r"\(h\left(x\right)\) 為奇函數", False),
        ]
    else:
        c1 = rng.choice([2, 3, 4, 5, 6])
        c2 = rng.choice([1, 2, 3, 4])
        c3 = rng.choice([1, 2, 3, 5])
        power = rng.choice([2, 4, 6])
        odd_power = rng.choice([3, 5])
        text = (
            rf"已知函數 \(f\left(x\right)={c1}x^{{{power}}}+{c2},\ g\left(x\right)=\sin x,\ h\left(x\right)=x^{{{odd_power}}}+{c3}\)，選出所有正確的選項。" "\n"
            rf"(1)\(f\left(x\right)\) 為偶函數 (2)\(f\left(x\right)\) 的圖形對稱於y軸" "\n"
            rf"(3)\(g\left(x\right)\) 的圖形對稱於原點 (4)\(h\left(x\right)\) 為偶函數" "\n"
            rf"(5)\(h\left(x\right)\) 為奇函數。"
        )
        statements = [
            (r"\(f(x)\) 為偶函數", True),
            (r"\(f(x)\) 的圖形對稱於 y 軸", True),
            (r"\(g(x)\) 的圖形對稱於原點", True),
            (r"\(h(x)\) 為偶函數", False),
            (r"\(h(x)\) 為奇函數", False),
        ]
        # Vary which function is odd or even by swapping h's constant sometimes.
        if rng.random() < 0.5:
            text = text.replace(rf"h\left(x\right)=x^{{{odd_power}}}+{c3}", rf"h\left(x\right)=x^{{{odd_power}}}+{c3}x")
            statements[4] = (r"\(h(x)\) 為奇函數", True)
    answer = ",".join(str(i) for i, (_s, ok) in enumerate(statements, 1) if ok)
    parts = [part("choice", "正確的選項", answer, "multi_choice", choices=choice_options([s for s, _ in statements]))]
    lines = []
    for i, (s, ok) in enumerate(statements, 1):
        lines.append(f"({i}) {'正確' if ok else '錯誤'}。")
    solution = (
        r"偶函數滿足 \(f(-x)=f(x)\)，圖形對稱於 y 軸；奇函數滿足 \(f(-x)=-f(x)\)，圖形對稱於原點。" "\n"
        + "\n".join(lines) + f"\n正確選項為 {'、'.join('(' + t + ')' for t in answer.split(','))}。"
    )
    return text, parts, [
        r"把 \(x\) 換成 \(-x\)，比較 \(f(-x)\) 與 \(f(x)\)、\(-f(x)\)。",
        r"偶函數的圖形對稱於 y 軸，奇函數的圖形對稱於原點。",
        r"\(\sin(-x)=-\sin x\)。",
    ], solution


def gen_ex4(rng, source, original):
    if original:
        a, b = 0, 1
        text = None
    else:
        a = rng.choice([-3, -2, -1, 0, 1, 2])
        b = rng.choice([v for v in range(-1, 6) if v > a + 1])
        text = (
            rf"已知函數 \(f\left(x\right)=\sqrt{{x{signed(-a) if a else ''}}}\) 與 \(g\left(x\right)=\sqrt{{{b}-x}}\)，求下列函數及其定義域。" "\n"
            r"(1)\(\left(f+g\right)\left(x\right)\)。 (2)\(\left(f-g\right)\left(x\right)\)。 (3)\(\left(fg\right)\left(x\right)\)。 (4)\(\left(\frac{f}{g}\right)\left(x\right)\)。"
        )
    fx = sp.sqrt(X - a)
    gx = sp.sqrt(b - X)
    inside = rf"{a}\le x\le {b}"
    quotient_domain = rf"{a}\le x< {b}"
    parts = []
    expressions = [fx + gx, fx - gx, fx * gx, fx / gx]
    for index, expr in enumerate(expressions, 1):
        domain = inside if index < 4 else quotient_domain
        parts.append(part(f"p{index}_expr", f"({index}) 函數", lx(expr), "expression"))
        parts.append(part(f"p{index}_domain", f"({index}) 定義域", domain.replace(r"\le", "<="), "set"))
    solution = (
        rf"\(f(x)\) 的定義域為 \(x\ge {a}\)，\(g(x)\) 的定義域為 \(x\le {b}\)，交集為 \({inside}\)。" "\n"
        + "\n".join(
            rf"({i}) \({lx(expr)}\)，定義域為 \({(inside if i < 4 else quotient_domain)}\)。"
            for i, expr in enumerate(expressions, 1)
        )
        + rf"\n商的分母 \(g(x)\) 不可為 0，所以排除 \(x={b}\)。".replace("\\n", "\n")
    )
    return text, parts, [
        "先分別找出兩個函數的定義域，和、差、積的定義域是兩者的交集。",
        "商的定義域還要排除使分母為 0 的點。",
        "根式相乘或相除時，可以合併成一個根式。",
    ], solution


def gen_pr5(rng, source, original):
    if original:
        r = 2
        text = None
    else:
        r = rng.choice([-5, -4, -3, -2, -1, 1, 3, 4, 5])
        text = (
            rf"已知函數 \(f\left(x\right)={quadratic(1, 0, -r * r)}\) 與 \(g\left(x\right)={linear(1, -r)}\)，求下列函數及其定義域。" "\n"
            r"(1)\(\left(f+g\right)\left(x\right)\)。 (2)\(\left(\frac{f}{g}\right)\left(x\right)\)。"
        )
    f = X**2 - r**2
    g = X - r
    parts = [
        part("p1_expr", "(1) 函數", poly(f + g), "expression"),
        part("p1_domain", "(1) 定義域", r"\mathbb{R}", "set"),
        part("p2_expr", "(2) 函數", linear(1, r), "expression"),
        part("p2_domain", "(2) 定義域", f"x != {r}", "set"),
    ]
    solution = (
        rf"(1) \((f+g)(x)={poly(f + g)}\)，定義域為所有實數 \(\mathbb{{R}}\)。" "\n"
        rf"(2) \(\left(\frac{{f}}{{g}}\right)(x)=\frac{{({linear(1, -r)})({linear(1, r)})}}{{{linear(1, -r)}}}={linear(1, r)}\)。"
        rf"分母不可為 0，定義域為 \(x\ne {r}\)。約分後的式子在 \(x={r}\) 仍有值，但原分式在該點沒有定義。"
    )
    return text, parts, [
        "兩個多項式的和，定義域是所有實數。",
        r"分子可以因式分解，與分母約去共同因式。",
        "約分前的分母不可為 0，定義域要排除這個點。",
    ], solution


def compose_pair(f, g):
    return sp.expand(g.subs(X, f)), sp.expand(f.subs(X, g))


def gen_ex5(rng, source, original):
    if original:
        m, c = 3, 2
        text = None
    else:
        m = rng.choice([2, 3, 4, 5, -2, -3])
        c = rng.choice([-4, -3, -1, 1, 2, 3, 5])
        n = rng.choice([sp.Rational(1, 2), sp.Rational(1, 3), 2, -1, sp.Rational(-1, 2)])
        d = rng.choice([-2, -1, 0, 1, 2, 3])
        text = (
            rf"已知函數 \(f\left(x\right)={linear(m, c)}\) 與 \(g\left(x\right)={linear(n, d)}\)，求下列合成函數。" "\n"
            r"(1)\(\left(g\circ f\right)\left(x\right)\)。 (2)\(\left(f\circ g\right)\left(x\right)\)。"
        )
    f = m * X + c
    g = (sp.Rational(1, m) * X - sp.Rational(c, m)) if original else (n * X + d)
    gf, fg = compose_pair(f, g)
    parts = [
        part("p1", r"(1) \((g\circ f)(x)\)", poly(gf), "expression"),
        part("p2", r"(2) \((f\circ g)(x)\)", poly(fg), "expression"),
    ]
    solution = (
        rf"(1) \((g\circ f)(x)=g(f(x))=g({lx(f)})={poly(gf)}\)。" "\n"
        rf"(2) \((f\circ g)(x)=f(g(x))=f({lx(g)})={poly(fg)}\)。"
    )
    return text, parts, [
        r"\((g\circ f)(x)=g(f(x))\)，先把 \(f(x)\) 代入 \(g\)。",
        r"\((f\circ g)(x)=f(g(x))\)，先把 \(g(x)\) 代入 \(f\)。",
        "代入後展開並合併同類項。",
    ], solution


def gen_pr6(rng, source, original):
    if original:
        p, q, s = 1, 1, 3
        text = None
    else:
        p = rng.choice([-3, -2, -1, 1, 2, 3])
        q = rng.choice([-2, -1, 0, 1, 2, 4])
        s = rng.choice([-4, -2, -1, 1, 2, 3, 4])
        text = (
            rf"已知函數 \(f\left(x\right)={quadratic(1, p, q)}\) 與 \(g\left(x\right)={linear(1, -s)}\)，求下列合成函數。" "\n"
            r"(1)\(\left(g\circ f\right)\left(x\right)\)。 (2)\(\left(f\circ g\right)\left(x\right)\)。"
        )
    f = X**2 + p * X + q
    g = X - s
    gf, fg = compose_pair(f, g)
    parts = [
        part("p1", r"(1) \((g\circ f)(x)\)", poly(gf), "expression"),
        part("p2", r"(2) \((f\circ g)(x)\)", poly(fg), "expression"),
    ]
    solution = (
        rf"(1) \((g\circ f)(x)=f(x){signed(-s)}={poly(gf)}\)。" "\n"
        rf"(2) \((f\circ g)(x)=({lx(g)})^2+({p})({lx(g)})+({q})={poly(fg)}\)。"
    )
    return text, parts, [
        r"\((g\circ f)(x)\) 是把 \(f(x)\) 代入 \(g\)。",
        r"\((f\circ g)(x)\) 是把 \(g(x)\) 代入 \(f\) 中的每一個 \(x\)。",
        "展開平方項後合併同類項。",
    ], solution


def inverse_question(m, c, drawing):
    inverse = sp.expand((X - c) / m)
    parts = [
        part("exists", "是否有反函數", "有", "yes_no", choices=YES_NO),
        part("inverse", "反函數", lx(inverse), "expression"),
    ]
    tail = "畫圖部分請在手寫區完成，並與參考解法自行比對；作圖不自動評分。" if drawing else ""
    solution = (
        rf"令 \(y={lx(m * X + c)}\)，解得 \(x={lx(inverse.subs(X, sp.Symbol('y')))}\)。交換 \(x\)、\(y\)，反函數為 \(g(x)={lx(inverse)}\)。" "\n"
        rf"檢查：\(g(f(x))={lx(sp.expand(inverse.subs(X, m * X + c)))}\)，\(f(g(x))={lx(sp.expand((m * inverse + c)))}\)，所以有反函數。"
        + ("\n反函數的圖形與原函數的圖形對稱於直線 \\(y=x\\)。" + tail if drawing else "")
    )
    return parts, solution


def gen_ex6(rng, source, original):
    parts, solution = inverse_question(sp.Rational(-1, 2), 1, True)
    solution += "\n三條圖形如教材解答圖。"
    return None, parts, [
        r"令 \(y=f(x)\)，把 \(x\) 用 \(y\) 表示。",
        r"交換 \(x\) 與 \(y\) 得到反函數，再用合成確認兩者互為反函數。",
        r"反函數與原函數的圖形對稱於直線 \(y=x\)。作圖不自動評分。",
    ], solution


def gen_pr7(rng, source, original):
    parts, solution = inverse_question(2, 0, True)
    return None, parts, [
        r"令 \(y=2x\)，把 \(x\) 用 \(y\) 表示。",
        r"交換 \(x\) 與 \(y\) 得到反函數。",
        r"三條圖形畫在同一坐標平面，反函數與原函數對稱於 \(y=x\)。作圖不自動評分。",
    ], solution


def gen_basic5(rng, source, original):
    if original:
        m, c = sp.Rational(1, 2), 1
        text = None
    else:
        m = rng.choice([sp.Rational(1, 2), sp.Rational(1, 3), 2, 3, -2, sp.Rational(-1, 3), 4])
        c = rng.choice([-3, -2, -1, 1, 2, 3])
        text = rf"函數 \(f\left(x\right)={lx(m * X + c)}\) 是否有反函數？若有，求此反函數。"
    parts, solution = inverse_question(m, c, False)
    return text, parts, [
        r"一次函數的斜率不為 0 時，不同的 \(x\) 對應不同的函數值，所以有反函數。",
        r"令 \(y=f(x)\)，解出 \(x\)，再交換 \(x\) 與 \(y\)。",
        "用合成函數檢查所得的函數是否為反函數。",
    ], solution


def gen_ex7(rng, source, original):
    if original:
        a, b, c = 1, 2, 2
        text = None
    else:
        a = rng.choice([-3, -2, -1, 1, 2, 3])
        b = rng.choice([-4, -2, -1, 1, 3, 4])
        c = rng.choice([-3, -2, -1, 0, 1, 3, 4])
        limit_function = lim(c, r"f\left(x\right)")
        text = rf"已知函數 \(f\left(x\right)={linear(a, b)}\)，求 \({limit_function}\)。"
    value = a * c + b
    parts = [part("limit", "極限", num(value))]
    solution = rf"直線 \(y={linear(a, b)}\) 上，當 \(x\) 從左邊或右邊趨近 {c} 時，函數值趨近 \({linear(a, b).replace('x', '(' + str(c) + ')')}={num(value)}\)。所以 \({lim(c, 'f(x)')}={num(value)}\)。"
    return text, parts, [
        "一次函數的圖形是直線。",
        r"觀察 \(x\) 從左右兩側趨近指定值時，函數值趨近哪個數。",
        "連續函數的極限等於該點的函數值。",
    ], solution


def gen_pr8(rng, source, original):
    if original:
        c, r = 1, -2
        text = None
    else:
        c = rng.choice([-3, -2, -1, 1, 2, 3, 4])
        r = rng.choice([v for v in range(-5, 6) if v != c])
        numerator = sp.expand((X - c) * (X - r))
        text = ((r"已知函數 \(f\left(x\right)=\frac{{{}}}{{{}}}\)（\(x\ne {}\)），求 \({}\)。").format(poly(numerator), linear(1, -c), c, lim(c, r'f\left(x\right)')))
    value = c - r
    solution = (
        rf"當 \(x\ne {c}\) 時，\(\frac{{({linear(1, -c)})({linear(1, -r)})}}{{{linear(1, -c)}}}={linear(1, -r)}\)。" "\n"
        rf"所以 \({lim(c, 'f(x)')}={lim(c, '(' + linear(1, -r) + ')')}={num(value)}\)。"
    )
    return text, [part("limit", "極限", num(value))], [
        "分子可以因式分解。",
        rf"在 \(x\ne {c}\) 時約去共同因式。",
        "約分後代入趨近的值。",
    ], solution


def gen_ex8(rng, source, original):
    if original:
        right, left, value, c = 2 * X + 2, -X + 2, 1, 0
        text = None
    else:
        c = rng.choice([-2, -1, 0, 1, 2])
        level = rng.choice([-2, -1, 1, 2, 3, 4])
        m1 = rng.choice([1, 2, 3, -1])
        m2 = rng.choice([1, 2, -1, -2])
        right = m1 * X + (level - m1 * c)
        left = m2 * X + (level - m2 * c)
        value = rng.choice([level, level + 1, level - 1, level + 2])
        text = (
            ((r"設函數\(f\left(x\right)=\left\{{\begin{{array}}{{l}} {}\ ,\ 當\ x>{} \\ {}\ ,\ 當\ x={} \\ {}\ ,\ 當\ x<{} \end{{array}}\right.\)。").format(poly(right), c, value, c, poly(left), c) + "\n" + (r"(1)求 \({}\)。").format(lim(c, r'f\left(x\right)')) + "\n" + (r"(2)極限 \({}\) 與函數值 \(f\left({}\right)\) 是否相等？").format(lim(c, r'f\left(x\right)'), c))
        )
    equal = "相等" if value == level_of(right, c) else "不相等"
    level = level_of(right, c)
    parts = [
        part("p1", "(1) 極限", num(level)),
        part("p2", "(2) 極限與函數值是否相等", equal, "equality", choices=EQUALITY),
    ]
    solution = (
        rf"(1) 右極限為 \({num(level_of(right, c))}\)，左極限為 \({num(level_of(left, c))}\)，兩者相同，所以 \({lim(c, 'f(x)')}={num(level)}\)。" "\n"
        rf"(2) \(f({c})={value}\)，極限為 {num(level)}，兩者{equal}。"
    )
    return text, parts, [
        "分別從右側與左側讓 x 趨近分界點，計算兩側的極限。",
        "左右極限相同時，極限存在且等於這個共同值。",
        "極限只看趨近時的函數值，與該點本身的函數值分開比較。",
    ], solution


def level_of(expr, c):
    return sp.simplify(expr.subs(X, c))


def gen_pr9(rng, source, original):
    if original:
        right, left, value, c = -X**2 + 2, X + 2, 2, 0
        text = None
    else:
        c = rng.choice([-1, 0, 1, 2])
        level = rng.choice([-1, 1, 2, 3, 4])
        right = -X**2 + level + c**2
        slope = rng.choice([1, 2, -1])
        left = slope * X + level - slope * c
        value = rng.choice([level, level - 1, level + 1])
        text = (
            ((r"設函數\(f\left(x\right)=\left\{{\begin{{array}}{{l}} {}\ ,\ 當\ x>{} \\ {}\ ,\ 當\ x={} \\ {}\ ,\ 當\ x<{} \end{{array}}\right.\)。").format(poly(right), c, value, c, poly(left), c) + "\n" + (r"(1)求 \({}\)。 (2)極限 \({}\) 與函數值 \(f\left({}\right)\) 是否相等？").format(lim(c, r'f\left(x\right)'), lim(c, r'f\left(x\right)'), c))
        )
    level = level_of(right, c)
    equal = "相等" if value == level else "不相等"
    parts = [
        part("p1", "(1) 極限", num(level)),
        part("p2", "(2) 極限與函數值是否相等", equal, "equality", choices=EQUALITY),
    ]
    solution = (
        rf"(1) 右極限 \({lim(str(c) + '^{+}', '(' + poly(right) + ')')}={num(level)}\)，左極限 \({lim(str(c) + '^{-}', '(' + poly(left) + ')')}={num(level_of(left, c))}\)，所以極限為 {num(level)}。" "\n"
        rf"(2) \(f({c})={value}\)，與極限 {num(level)} {equal}。"
    )
    return text, parts, [
        "右側使用右側的式子，左側使用左側的式子。",
        "左右極限相同時極限存在。",
        "把極限與該點的函數值比較。",
    ], solution


def gen_ex9(rng, source, original):
    if original:
        k = 1
        text = None
    else:
        k = rng.choice([1, 2, 3, 4, 5])
        coefficient = "" if k == 1 else str(k)
        text = rf"設函數 \(f\left(x\right)=\frac{{{coefficient}\left|x\right|}}{{x}}\)（\(x\ne 0\)），討論 \(f\left(x\right)\) 在 \(x=0\) 的極限是否存在？"
    parts = [
        part("right", r"右極限 \(\lim_{x\to 0^{+}}f(x)\)", num(k)),
        part("left", r"左極限 \(\lim_{x\to 0^{-}}f(x)\)", num(-k)),
        part("exists", r"\(\lim_{x\to 0}f(x)\) 是否存在", "不存在", "existence", choices=EXISTENCE),
    ]
    solution = (
        rf"當 \(x>0\) 時，\(f(x)={k}\)；當 \(x<0\) 時，\(f(x)={-k}\)。" "\n"
        rf"右極限為 {k}，左極限為 {-k}，左右極限不相等，所以 \(f(x)\) 在 \(x=0\) 的極限不存在。"
    )
    return text, parts, [
        r"當 \(x>0\) 時 \(|x|=x\)，當 \(x<0\) 時 \(|x|=-x\)。",
        "分別求右極限與左極限。",
        "左右極限不相等時，極限不存在。",
    ], solution


def gen_pr10(rng, source, original):
    if original:
        c, right, left = 1, X + 1, -2 * X + 3
        text = None
    else:
        c = rng.choice([-2, -1, 0, 1, 2, 3])
        r_level = rng.choice([-2, -1, 1, 2, 3, 4])
        l_level = rng.choice([v for v in [-3, -2, -1, 0, 1, 2, 3, 5] if v != r_level] + ([r_level] if rng.random() < 0.3 else []))
        m1 = rng.choice([1, 2, 3])
        m2 = rng.choice([-2, -1, 1])
        right = m1 * X + r_level - m1 * c
        left = m2 * X + l_level - m2 * c
        text = (
            ((r"設函數 \(f\left(x\right)=\left\{{\begin{{array}}{{l}} {}\ ,\ 當\ x>{} \\ {}\ ,\ 當\ x<{} \end{{array}}\right.\)。").format(poly(right), c, poly(left), c) + "\n" + (r"(1)求右極限 \({}\)。").format(lim(str(c) + '^{+}', r'f\left(x\right)')) + "\n" + (r"(2)求左極限 \({}\)。").format(lim(str(c) + '^{-}', r'f\left(x\right)')) + "\n" + (r"(3)極限 \({}\) 是否存在？").format(lim(c, r'f\left(x\right)')))
        )
    rv, lv = level_of(right, c), level_of(left, c)
    exists = "存在" if rv == lv else "不存在"
    parts = [
        part("p1", "(1) 右極限", num(rv)),
        part("p2", "(2) 左極限", num(lv)),
        part("p3", "(3) 極限是否存在", exists, "existence", choices=EXISTENCE),
    ]
    solution = (
        rf"(1) \({lim(str(c) + '^{+}', 'f(x)')}={lim(str(c) + '^{+}', '(' + poly(right) + ')')}={num(rv)}\)。" "\n"
        rf"(2) \({lim(str(c) + '^{-}', 'f(x)')}={lim(str(c) + '^{-}', '(' + poly(left) + ')')}={num(lv)}\)。" "\n"
        rf"(3) 左右極限{'相等，所以極限存在，且等於 ' + num(rv) if exists == '存在' else '不相等，所以極限不存在'}。"
    )
    return text, parts, [
        rf"右極限使用 \(x>{c}\) 的式子。",
        rf"左極限使用 \(x<{c}\) 的式子。",
        "左右極限相等時極限存在；不相等時極限不存在。",
    ], solution


def direct_limit(point, expr):
    return sp.simplify(sp.limit(expr, X, point))


def gen_ex10(rng, source, original):
    if original:
        exprs = [(-1, X**100 - 2 * X + 3), (1, (X**2 + X + 3) / (X + 2)), (2, (X + 2) / (X - 1) + (X + 1) / (X - 3))]
        bodies = [r"\left(x^{100}-2x+3\right)", r"\frac{x^{2}+x+3}{x+2}", r"\left(\frac{x+2}{x-1}+\frac{x+1}{x-3}\right)"]
        text = None
    else:
        power = rng.choice([4, 6, 8, 10, 12])
        p1 = rng.choice([-2, -1, 1])
        k1 = rng.choice([-3, -2, 2, 3])
        c1 = rng.choice([1, 2, 3, 4])
        p2 = rng.choice([-1, 0, 1, 2])
        d2 = rng.choice([v for v in [-3, -2, -1, 1, 2, 3] if v != p2])
        p3 = rng.choice([-2, -1, 0, 1, 2, 3])
        d3a = rng.choice([v for v in [-2, -1, 0, 1, 3, 4] if v != p3])
        d3b = rng.choice([v for v in [-3, -1, 1, 4, 5] if v != p3 and v != d3a])
        exprs = [
            (p1, X**power + k1 * X + c1),
            (p2, (X**2 + X + c1) / (X - d2)),
            (p3, (X + 2) / (X - d3a) + (X + 1) / (X - d3b)),
        ]
        bodies = [
            rf"\left({poly(exprs[0][1])}\right)",
            rf"\frac{{{poly(X**2 + X + c1)}}}{{{linear(1, -d2)}}}",
            rf"\left(\frac{{x+2}}{{{linear(1, -d3a)}}}+\frac{{x+1}}{{{linear(1, -d3b)}}}\right)",
        ]
        text = "求下列極限。\n" + " ".join(f"({i})\\({lim(p, body)}\\)。" for i, ((p, _e), body) in enumerate(zip(exprs, bodies), 1))
    values = [direct_limit(p, e) for p, e in exprs]
    parts = [part(f"p{i}", f"({i})", num(v)) for i, v in enumerate(values, 1)]
    solution = "\n".join(
        rf"({i}) 直接代入 \(x={p}\)：\({lim(p, body)}={num(v)}\)。"
        for i, ((p, _e), body, v) in enumerate(zip(exprs, bodies, values), 1)
    )
    return text, parts, [
        "多項式函數可以直接代入趨近的值。",
        "有理函數在分母不為 0 的點可以直接代入。",
        "兩個分式的和，可以分別求極限再相加。",
    ], solution


def gen_pr11(rng, source, original):
    if original:
        p1, base1, power = -1, 3 * X + 2, 8
        p2, num2, den2 = 3, X**2 + 3, X + 1
        p3, expr3 = 1, (2 * X + 1) / (X - 3) + (X - 1) / (X + 1)
        bodies = [r"\left(3x+2\right)^{8}", r"\frac{x^{2}+3}{x+1}", r"\left(\frac{2x+1}{x-3}+\frac{x-1}{x+1}\right)"]
        text = None
    else:
        p1 = rng.choice([-2, -1, 0, 1])
        k = rng.choice([2, 3, -1, -2])
        c = rng.choice([-1, 1, 2, 3])
        base1 = k * X + c
        power = rng.choice([2, 3, 4, 6, 8])
        p2 = rng.choice([0, 1, 2, 3])
        den_root = rng.choice([v for v in [-3, -2, -1, 1, 2] if v != p2])
        num2 = X**2 + rng.choice([1, 2, 3, 4])
        den2 = X - den_root
        p3 = rng.choice([-1, 0, 1, 2])
        d1 = rng.choice([v for v in [-3, 3, 4, -2] if v != p3])
        d2 = rng.choice([v for v in [-4, 3, 5, -5] if v != p3 and v != d1])
        expr3 = (2 * X + 1) / (X - d1) + (X - 1) / (X - d2)
        bodies = [
            rf"\left({poly(base1)}\right)^{{{power}}}",
            rf"\frac{{{poly(num2)}}}{{{poly(den2)}}}",
            rf"\left(\frac{{2x+1}}{{{linear(1, -d1)}}}+\frac{{x-1}}{{{linear(1, -d2)}}}\right)",
        ]
        text = "求下列極限。\n" + " ".join(
            f"({i})\\({lim(p, body)}\\)。" for i, (p, body) in enumerate(zip([p1, p2, p3], bodies), 1)
        )
    values = [direct_limit(p1, base1**power), direct_limit(p2, num2 / den2), direct_limit(p3, expr3)]
    parts = [part(f"p{i}", f"({i})", num(v)) for i, v in enumerate(values, 1)]
    solution = "\n".join(
        rf"({i}) 直接代入：\({lim(p, body)}={num(v)}\)。"
        for i, (p, body, v) in enumerate(zip([p1, p2, p3], bodies, values), 1)
    )
    return text, parts, [
        "乘方的極限等於極限的乘方。",
        "分母在趨近點不為 0 時，可以直接代入。",
        "和的極限等於極限的和。",
    ], solution


def gen_ex11(rng, source, original):
    if original:
        c1, r1 = 3, 2
        c2, n2 = 2, 1
        text = None
    else:
        c1 = rng.choice([-3, -2, -1, 1, 2, 3, 4])
        r1 = rng.choice([v for v in range(-4, 5) if v != c1])
        c2 = rng.choice([-2, -1, 1, 2, 3])
        n2 = rng.choice([v for v in range(-4, 5) if v != -c2])
        text = (
            ("求下列極限。\n" + (r"(1)\({}\)。 ").format(lim(c1, rf'\frac{{{poly(sp.expand((X - c1) * (X - r1)))}}}{{{linear(1, -c1)}}}')) + (r"(2)\({}\)。").format(lim(c2, rf'\frac{{{linear(1, n2)}}}{{{linear(1, -c2)}}}')))
        )
    value = c1 - r1
    parts = [
        part("p1", "(1)", num(value)),
        part("p2", "(2)", "不存在", "limit_or_none"),
    ]
    solution = (
        rf"(1) 當 \(x\ne {c1}\) 時，\(\frac{{({linear(1, -c1)})({linear(1, -r1)})}}{{{linear(1, -c1)}}}={linear(1, -r1)}\)，極限為 \({num(value)}\)。" "\n"
        rf"(2) 分母在 \(x={c2}\) 為 0，分子為 \({num(c2 + n2)}\ne 0\)。若極限存在為 \(L\)，分子的極限會等於 \(L\cdot 0=0\)，與分子極限不為 0 矛盾，所以極限不存在。"
    )
    return text, parts, [
        "分子與分母在趨近點都是 0 時，先因式分解並約分。",
        "分母趨近 0 而分子不趨近 0 時，考慮極限是否可能存在。",
        "極限不存在時，在該欄填「不存在」。",
    ], solution


def gen_pr12(rng, source, original):
    if original:
        c, r, s, k = 2, -2, 1, 9
        text = None
    else:
        c = rng.choice([-3, -2, -1, 1, 2, 3])
        r = rng.choice([v for v in range(-4, 5) if v != c and v != -c])
        s = rng.choice([v for v in range(-4, 5) if v != c])
        k = rng.choice([2, 3, 5, 7, 9])
        text = (
            ("求下列極限。\n" + (r"(1)\({}\)。 ").format(lim(c, rf'\frac{{{(poly(sp.expand((X - c) * (X - r))))}}}{{{poly(sp.expand((X - c) * (X - s)))}}}')) + (r"(2)\({}\)。").format(lim(c, rf'\frac{{{k}}}{{{poly(sp.expand((X - c) * (X - s)))}}}')))
        )
    value = sp.Rational(c - r, c - s)
    parts = [part("p1", "(1)", num(value)), part("p2", "(2)", "不存在", "limit_or_none")]
    solution = (
        rf"(1) 當 \(x\ne {c}\) 時，分式化簡為 \(\frac{{{linear(1, -r)}}}{{{linear(1, -s)}}}\)，代入 \(x={c}\) 得 \({num(value)}\)。" "\n"
        rf"(2) 分母在 \(x={c}\) 為 0，分子 {k} 不為 0，所以極限不存在。"
    )
    return text, parts, [
        "分子與分母都因式分解，約去共同因式。",
        "約分後代入趨近的值。",
        "分子不為 0、分母趨近 0 時，極限不存在；該欄填「不存在」。",
    ], solution


def gen_ex12(rng, source, original):
    if original:
        c, s, t = -3, -1, 2
        first_num = X - 2
        second_num = 3 * X - 1
        text = None
    else:
        c = rng.choice([-4, -3, -2, 1, 2, 3])
        s = rng.choice([v for v in range(-4, 5) if v != c])
        t = rng.choice([v for v in range(-4, 5) if v != c and v != -s])
        # (x - t)/(x - c) + second/( (x-c)(x-s) ) = (x + s - t?)/(x - s) after combining.
        first_num = X + s - (c - t) * 0 - t + t
        first_num = X - t
        # combined numerator: (x - t)(x - s) + second = (x - c)(x - u)
        u = rng.choice([v for v in range(-4, 5) if v != c])
        second_num = sp.expand((X - c) * (X - u) - (X - t) * (X - s))
        text = ((r"求 \({}\)。").format(lim(c, rf'\left(\frac{{{poly(first_num)}}}{{{linear(1, -c)}}}+\frac{{{poly(second_num)}}}{{{poly(sp.expand((X - c) * (X - s)))}}}\right)')))
    combined = sp.cancel(first_num / (X - c) + second_num / ((X - c) * (X - s)))
    value = sp.simplify(combined.subs(X, c))
    parts = [part("limit", "極限", num(value))]
    solution = (
        rf"兩個分式在 \(x={c}\) 的極限各自不存在，先通分合併：" "\n"
        rf"\(\frac{{{poly(first_num)}}}{{{linear(1, -c)}}}+\frac{{{poly(second_num)}}}{{{poly(sp.expand((X - c) * (X - s)))}}}={lx(combined)}\)（\(x\ne {c}\)）。" "\n"
        rf"所以極限為 \({num(value)}\)。"
    )
    return text, parts, [
        "兩個分式各自的極限不存在，不能分開取極限。",
        "先通分，把兩個分式合併成一個分式。",
        "約去共同因式後再代入。",
    ], solution


def gen_pr13(rng, source, original):
    if original:
        c, s, k1, k2 = 2, -1, 1, 9
        text = None
    else:
        c = rng.choice([-3, -2, -1, 1, 2, 3])
        s = rng.choice([v for v in range(-4, 5) if v != c])
        k1 = rng.choice([v for v in [-2, -1, 1, 2, 3] if c + v != 0])
        # choose k2 constant so numerator cancels (x-c): set second numerator constant
        k2 = sp.expand((c + k1) * (c - s))
        text = ((r"求 \({}\)。").format(lim(c, rf'\left(\frac{{{linear(1, k1)}}}{{{linear(1, -c)}}}-\frac{{{num(-k2) if k2 < 0 else num(k2)}}}{{{poly(sp.expand((X - c) * (X - s)))}}}\right)'))).replace(rf"-\frac{{{num(-k2) if k2 < 0 else num(k2)}}}", (rf"+\frac{{{num(-k2)}}}" if k2 < 0 else rf"-\frac{{{num(k2)}}}"))
    expr = (X + k1) / (X - c) - k2 / ((X - c) * (X - s))
    combined = sp.cancel(expr)
    value = sp.simplify(combined.subs(X, c))
    parts = [part("limit", "極限", num(value))]
    solution = (
        rf"通分：\(\frac{{{linear(1, k1)}}}{{{linear(1, -c)}}}-{'(' + num(k2) + ')' if k2 < 0 else num(k2)}\cdot\frac{{1}}{{{poly(sp.expand((X - c) * (X - s)))}}}=\frac{{({linear(1, k1)})({linear(1, -s)})-({num(k2)})}}{{({linear(1, -c)})({linear(1, -s)})}}={lx(combined)}\)（\(x\ne {c}\)）。" "\n"
        rf"極限為 \({num(value)}\)。"
    )
    return text, parts, [
        "先通分，把兩個分式合併。",
        "分子因式分解後約去與分母共同的因式。",
        "化簡後代入趨近的值。",
    ], solution


def gen_ex13(rng, source, original):
    if original:
        c, b, a = 2, -1, -2
        text = None
    else:
        c = rng.choice([-3, -2, -1, 1, 2, 3])
        b = rng.choice([-4, -3, -2, -1, 1, 2, 3])
        a = -(c**2 + b * c)
        text = (
            ((r"設a為實數，且極限 \({}\) 存在。").format(lim(c, rf'\frac{{{quadratic(1, b, 0)}+a}}{{{linear(1, -c)}}}')) + "\n" + "(1)求a的值。 (2)求此極限。")
        )
    root = -b - c
    value = c - root
    parts = [part("p1", "(1) a", num(a)), part("p2", "(2) 極限", num(value))]
    solution = (
        rf"(1) 分母在 \(x={c}\) 為 0，極限存在時分子在 \(x={c}\) 也必須為 0：\(({c})^2+({b})\cdot({c})+a=0\)，得 \(a={num(a)}\)。" "\n"
        rf"(2) \(\frac{{{poly(X**2 + b * X + a)}}}{{{linear(1, -c)}}}={linear(1, -root)}\)（\(x\ne {c}\)），極限為 \({num(value)}\)。"
    )
    return text, parts, [
        "分母在趨近點為 0，極限要存在，分子在該點也必須為 0。",
        "由分子為 0 求出 a。",
        "代入 a 後因式分解並約分，再求極限。",
    ], solution


def gen_pr14(rng, source, original):
    if original:
        c, s, k, a = -1, 2, 3, 4
        text = None
    else:
        c = rng.choice([-3, -2, -1, 1, 2])
        s = rng.choice([v for v in range(-3, 5) if v != c])
        k = rng.choice([1, 2, 3, 4, 5, -2])
        a = sp.Rational(-(c**2 + k), c)
        if not a.is_integer:
            k = -c**2 + c * rng.choice([-2, -1, 1, 2, 3])
            a = sp.Rational(-(c**2 + k), c)
        text = (
            ((r"設a為實數，且極限 \({}\) 存在。").format(lim(c, rf'\frac{{{quadratic(1, 0, k)}+ax}}{{{poly(sp.expand((X - c) * (X - s)))}}}')) + "\n" + "(1)求a的值。 (2)求此極限。")
        )
    numerator = X**2 + a * X + k
    root = sp.simplify(-k / c) if c != 0 else None
    reduced = sp.cancel(numerator / ((X - c) * (X - s)))
    value = sp.simplify(reduced.subs(X, c))
    parts = [part("p1", "(1) a", num(a)), part("p2", "(2) 極限", num(value))]
    solution = (
        rf"(1) 分母在 \(x={c}\) 為 0。極限存在時，分子在 \(x={c}\) 為 0：\(({c})^2+a\cdot({c})+{k}=0\)，得 \(a={num(a)}\)。" "\n"
        rf"(2) 代入後 \(\frac{{{poly(numerator)}}}{{{poly(sp.expand((X - c) * (X - s)))}}}={lx(reduced)}\)（\(x\ne {c}\)），極限為 \({num(value)}\)。"
    )
    return text, parts, [
        "分母可以因式分解，找出在趨近點為 0 的因式。",
        "極限存在時分子在趨近點必須為 0，由此求 a。",
        "約分後代入求極限。",
    ], solution


def gen_ex14(rng, source, original):
    if original:
        c, L = 1, 7
        text = None
    else:
        c = rng.choice([-3, -2, -1, 1, 2, 3])
        L = rng.choice([-5, -4, -2, 1, 3, 4, 5, 6, 7])
        text = ((r"已知 \({}={}\)，求實數 \(a,\ b\) 的值。").format(lim(c, rf'\frac{{x^{{2}}+ax+b}}{{{linear(1, -c)}}}'), L))
    k = c - L
    a = -(c + k)
    b = c * k
    parts = [part("a", "a", num(a)), part("b", "b", num(b))]
    solution = (
        rf"極限存在且分母在 \(x={c}\) 為 0，所以分子有因式 \({linear(1, -c)}\)。令 \(x^2+ax+b=({linear(1, -c)})({linear(1, -k)})\)。" "\n"
        rf"極限為 \({c}-({k})={L}\)，得另一根為 {k}。" "\n"
        rf"\(({linear(1, -c)})({linear(1, -k)})={poly(sp.expand((X - c) * (X - k)))}\)，所以 \(a={num(a)},\ b={num(b)}\)。"
    )
    return text, parts, [
        rf"分母在 \(x={c}\) 為 0，分子必須含有因式 \({linear(1, -c)}\)。",
        "把分子寫成兩個一次因式的乘積，約分後利用已知的極限值。",
        "展開乘積，比較係數得到 a 與 b。",
    ], solution


def gen_pr15(rng, source, original):
    if original:
        c, L, a, b = 2, -3, 3, -1
        text = None
    else:
        # c = -1 gives a double root and a limit of 0, which leaves a undetermined.
        c = rng.choice([-2, 1, 2, 3])
        b = sp.Rational(2 - c**2, c)
        a = rng.choice([v for v in range(-4, 6) if v != c])
        L = sp.Rational(c + sp.Rational(2, c), c - a)
        if not b.is_integer:
            c = 2
            b = -1
            a = rng.choice([v for v in range(-4, 6) if v != c])
            L = sp.Rational(c + sp.Rational(2, c), c - a)
        text = ((r"已知 \({}={}\)，求實數 \(a,\ b\) 的值。").format(lim(c, rf'\frac{{{quadratic(1, 0, -2)}+bx}}{{\left({linear(1, -c)}\right)\left(x-a\right)}}'), num(L)))
    parts = [part("a", "a", num(a)), part("b", "b", num(b))]
    solution = (
        rf"分母在 \(x={c}\) 為 0，分子在 \(x={c}\) 必須為 0：\(({c})^2+({c})b-2=0\)，得 \(b={num(b)}\)。" "\n"
        rf"此時分子為 \(({linear(1, -c)})({linear(1, sp.Rational(2, c))})\)，約分後極限為 \(\frac{{{lx(linear(1, sp.Rational(2, c), str(c)))}}}{{{c}-a}}={num(L)}\)，得 \(a={num(a)}\)。"
    )
    return text, parts, [
        "極限存在時，分子在趨近點必須為 0，先由此求 b。",
        "分子因式分解並約去共同因式。",
        "利用已知的極限值求出 a。",
    ], solution


def squeeze(power, trig, original_text_value=None):
    return rf"-|x|^{{{power}}}\le x^{{{power} if power > 1 else ''}}\{trig}\frac{{1}}{{x}}\le |x|^{{{power}}}"


def gen_ex15(rng, source, original):
    if original:
        power, trig = 1, "sin"
        text = None
    else:
        power = rng.choice([1, 2, 3])
        trig = rng.choice(["sin", "cos"])
        factor = "x" if power == 1 else f"x^{{{power}}}"
        text = ((r"已知 \(x\ne 0\)，不等式 \(-1\le \{} \frac{{1}}{{x}}\le 1\) 恆成立，求 \({}\)。").format(trig, lim(0, factor + chr(92) + trig + r'\frac{1}{x}')))
    factor = "|x|" if power == 1 else rf"|x|^{{{power}}}"
    parts = [part("limit", "極限", "0")]
    solution = (
        ((r"由 \(-1\le \{}\frac{{1}}{{x}}\le 1\)，得 \(-{}\le x{}{}\frac{{1}}{{x}}\le {}\)。").format(trig, factor, '' if power == 1 else '^{' + str(power) + '}', '\\' + trig, factor) + "\n" + (r"\({}=0\)，\({}=0\)，由夾擠定理，所求極限為 0。").format(lim(0, '-' + factor), lim(0, factor)))
    )
    return text, parts, [
        rf"\(\{trig}\frac{{1}}{{x}}\) 的值介於 \(-1\) 與 1 之間。",
        "依 x 的正負分別乘上不等式，整理成以絕對值表示的夾擠不等式。",
        "兩側都趨近 0，使用夾擠定理。",
    ], solution


def gen_pr16(rng, source, original):
    if original:
        power, trig = 2, "cos"
        text = None
    else:
        power = rng.choice([2, 3, 4])
        trig = rng.choice(["sin", "cos"])
        text = ((r"已知 \(x\ne 0\)，不等式 \(-1\le \{} \frac{{1}}{{x}}\le 1\) 恆成立，求 \({}\)。").format(trig, lim(0, f'x^{{{power}}}' + chr(92) + trig + r' \frac{1}{x}')))
    parts = [part("limit", "極限", "0")]
    solution = (
        rf"\(-|x|^{{{power}}}\le x^{{{power}}}\{trig}\frac{{1}}{{x}}\le |x|^{{{power}}}\)。兩側在 \(x\to 0\) 時都趨近 0，由夾擠定理，極限為 0。"
    )
    return text, parts, [
        rf"\(x^{{{power}}}\) 在 \(x\ne 0\) 時與絕對值的關係要依次數判斷。",
        rf"得到 \(-|x|^{{{power}}}\le x^{{{power}}}\{trig}\frac{{1}}{{x}}\le |x|^{{{power}}}\)。",
        "兩側極限都是 0，使用夾擠定理。",
    ], solution


def gen_basic10(rng, source, original):
    return gen_ex15(rng, source, True) if original else gen_ex15(rng, source, False)


def continuity(c, right, left_expr_builder, original):
    pass


def gen_ex16(rng, source, original):
    if original:
        c, right, slope = 1, X**2 - 4 * X + 6, 1
        text = None
    else:
        c = rng.choice([-2, -1, 0, 1, 2])
        p = rng.choice([-4, -3, -2, 1, 2, 3])
        q = rng.choice([-2, 0, 1, 3, 4, 6])
        right = X**2 + p * X + q
        slope = rng.choice([-2, -1, 1, 2, 3])
        text = rf"已知函數\(f\left(x\right)=\left\{{\begin{{array}}{{l}} {poly(right)}\ ,\ 當\ x\ge {c} \\ {linear(slope, 0)}+a\ ,\ 當\ x<{c} \end{{array}}\right.\)為連續函數，求實數a的值。"
    value = level_of(right, c)
    a = value - slope * c
    parts = [part("a", "a", num(a))]
    solution = (
        rf"連續需要 \({lim(c, 'f(x)')}=f({c})\)。" "\n"
        rf"右極限與 \(f({c})\) 為 \({num(value)}\)，左極限為 \({num(slope * c)}+a\)。" "\n"
        rf"\({num(slope * c)}+a={num(value)}\)，得 \(a={num(a)}\)。"
    )
    return text, parts, [
        rf"各段在分界點以外都是多項式，只需檢查 \(x={c}\) 處是否連續。",
        "連續的條件是極限等於函數值，左右極限都要等於函數值。",
        "令左極限等於函數值，解出 a。",
    ], solution


def gen_pr17(rng, source, original):
    if original:
        c, right, slope = 0, X**2 + 2 * X + 3, -2
        text = None
    else:
        c = rng.choice([-2, -1, 0, 1, 2])
        p = rng.choice([-3, -1, 1, 2, 4])
        q = rng.choice([-1, 0, 2, 3, 5])
        right = X**2 + p * X + q
        slope = rng.choice([-3, -2, -1, 1, 2])
        text = rf"已知函數\(f\left(x\right)=\left\{{\begin{{array}}{{l}} {poly(right)}\ ,\ 當\ x\ge {c} \\ {linear(slope, 0)}+a\ ,\ 當\ x<{c} \end{{array}}\right.\)在 \(x={c}\) 處連續，求實數a的值。"
    value = level_of(right, c)
    a = value - slope * c
    parts = [part("a", "a", num(a))]
    solution = rf"\(f({c})={num(value)}\)，左極限為 \({num(slope * c)}+a\)。連續時兩者相等，得 \(a={num(a)}\)。"
    return text, parts, [
        rf"在 \(x={c}\) 連續，表示左右極限與函數值相等。",
        rf"函數值由 \(x\ge {c}\) 的式子計算。",
        "左極限由左側式子計算，令它等於函數值。",
    ], solution


def gen_basic11(rng, source, original):
    if original:
        c, right, constant = 1, X**2 + 5, -2
        text = None
    else:
        c = rng.choice([-3, -2, -1, 1, 2, 3])
        q = rng.choice([-2, 0, 1, 3, 5])
        right = X**2 + q
        constant = rng.choice([-4, -3, -2, -1, 1, 2])
        text = rf"已知函數\(f\left(x\right)=\left\{{\begin{{array}}{{l}} {poly(right)}\ ,\ 當\ x\ge {c} \\ ax{signed(constant)}\ ,\ 當\ x<{c} \end{{array}}\right.\)在 \(x={c}\) 處連續，求實數a的值。"
    value = level_of(right, c)
    a = sp.Rational(value - constant, c)
    parts = [part("a", "a", num(a))]
    coefficient = "a" if c == 1 else "-a" if c == -1 else f"{c}a"
    solution = rf"\(f({c})={num(value)}\)，左極限為 \({coefficient}{signed(constant)}\)。令 \({coefficient}{signed(constant)}={num(value)}\)，得 \(a={num(a)}\)。"
    return text, parts, [
        rf"在 \(x={c}\) 連續時，左極限等於函數值。",
        rf"函數值使用 \(x\ge {c}\) 的式子。",
        "由等式解出 a。",
    ], solution


def proof_solution(kind):
    if kind == "ex17":
        return (
            r"\(f(x)=(x-49)^2(x-51)^2+2x\) 是多項式函數，所以是連續函數。" "\n"
            r"\(f(49)=2\times 49=98\)，\(f(51)=2\times 51=102\)。" "\n"
            r"100 介於 \(f(49)\) 與 \(f(51)\) 之間。由介值定理，在 49 與 51 之間至少有一實數 c，使得 \(f(c)=100\)。"
        )
    if kind == "pr18":
        return (
            r"\(f(x)=x^3-x^2+x\) 是多項式函數，所以是連續函數。" "\n"
            r"\(f(2)=8-4+2=6\)，\(f(3)=27-9+3=21\)。" "\n"
            r"10 介於 6 與 21 之間。由介值定理，在 2 與 3 之間至少有一實數 c，使得 \(f(c)=10\)。"
        )
    return (
        r"\(f(x)=x^3+x\) 是多項式函數，所以是連續函數。" "\n"
        r"\(f(3)=27+3=30\)，\(f(4)=64+4=68\)。" "\n"
        r"64 介於 30 與 68 之間。由介值定理，在 3 與 4 之間至少有一實數 c，使得 \(f(c)=64\)。"
    )


def gen_proof(kind):
    def generator(rng, source, original):
        parts = [part("proof", "證明", "自學", "proof", scored=False)]
        return None, parts, [
            "多項式函數是連續函數。",
            "計算區間兩個端點的函數值。",
            "確認目標值介於兩個端點的函數值之間，再引用介值定理。證明不自動評分，請與參考解法自行比對。",
        ], proof_solution(kind)
    return generator


def tf_part(answer):
    return [part("choice", "○ 或 ×", answer, "true_false", choices=TRUE_FALSE)]


def gen_tf1(rng, source, original):
    if original:
        m, n, claimed = 2, 3, 5
        text = None
    else:
        m = rng.choice([2, 3])
        n = rng.choice([2, 3, 4])
        degree = m * n
        claimed = rng.choice([degree, degree - 1, degree + 1, m + n])
        words = {2: "二", 3: "三", 4: "四", 5: "五", 6: "六", 7: "七", 8: "八", 9: "九", 10: "十", 11: "十一", 12: "十二", 13: "十三"}
        text = (
            "下列敘述對的打「○」，錯的打「×」。\n"
            rf"若函數 \(f\left(x\right)=x^{{{m}}}+3,\ g\left(x\right)=x^{{{n}}}+2\)，則 \(\left(g\circ f\right)\left(x\right)\) 為{words.get(claimed, str(claimed))}次多項式函數。"
        )
    composition = sp.expand((X**m + 3) ** n + 2)
    degree = sp.degree(composition, X)
    answer = "○" if degree == claimed else "×"
    return text, tf_part(answer), [
        r"\((g\circ f)(x)=g(f(x))\)。",
        "把 f(x) 代入 g，展開後看最高次項。",
        "次數是最高次項的次數。",
    ], rf"\((g\circ f)(x)=(x^{{{m}}}+3)^{{{n}}}+2={poly(composition)}\)，為 {degree} 次多項式。敘述稱 {claimed} 次，所以為 {answer}。"


def gen_tf2(rng, source, original):
    if original:
        c, claimed = 1, -1
        text = None
    else:
        c = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        claimed = rng.choice([-c, c])
        text = (
            "下列敘述對的打「○」，錯的打「×」。\n"
            rf"函數 \(f\left(x\right)={linear(1, c)}\) 的反函數為 \(g\left(x\right)={linear(1, claimed)}\)。"
        )
    answer = "○" if claimed == -c else "×"
    return text, tf_part(answer), [
        r"由 \(y=x+c\) 解出 \(x=y-c\)。",
        "交換 x 與 y 得到反函數。",
        "也可以計算合成，檢查結果是否為 x。",
    ], rf"\(f(x)={linear(1, c)}\) 的反函數為 \(g(x)={linear(1, -c)}\)。敘述中的函數為 \({linear(1, claimed)}\)，所以為 {answer}。"


def gen_tf3(rng, source, original):
    if original:
        c = 1
        text = None
        says_missing = True
    else:
        c = rng.choice([-3, -2, -1, 1, 2, 3])
        says_missing = rng.random() < 0.5
        word = "不存在" if says_missing else "存在"
        text = (
            ("下列敘述對的打「○」，錯的打「×」。\n" + (r"極限 \({}\) {}。").format(lim(c, rf'\frac{{{quadratic(1, 0, -c * c)}}}{{{linear(1, -c)}}}'), word))
        )
    answer = "×" if says_missing else "○"
    return text, tf_part(answer), [
        rf"分子 \(x^2-{c}^2\) 可以因式分解。",
        rf"在 \(x\ne {c}\) 時約去共同因式。",
        "約分後的式子在趨近點有極限。",
    ], rf"當 \(x\ne {c}\) 時，\(\frac{{{quadratic(1, 0, -c * c)}}}{{{linear(1, -c)}}}={linear(1, c)}\)，極限為 {num(2 * c)}，極限存在。敘述為 {answer}。"


def gen_tf4(rng, source, original):
    if original:
        c, v = 1, 3
        text = None
    else:
        c = rng.choice([-2, -1, 0, 1, 2, 3])
        v = rng.choice([-4, -1, 2, 3, 5, 6])
        text = (
            ("下列敘述對的打「○」，錯的打「×」。\n" + (r"若多項式函數 \(f\left(x\right)\) 滿足 \(f\left({}\right)={}\)，則 \({}={}\)。").format(c, v, lim(c, r'f\left(x\right)'), v))
        )
    return text, tf_part("○"), [
        "多項式函數在每一點都連續。",
        "連續函數在一點的極限等於該點的函數值。",
        "把函數值代入連續的條件。",
    ], rf"多項式函數是連續函數，所以 \({lim(c, 'f(x)')}=f({c})={v}\)。敘述為 ○。"


def gen_basic1(rng, source, original):
    if original:
        p, q, r = 2, 4, 9
        text = None
    else:
        p = rng.choice([-4, -2, 2, 4, 6])
        q = rng.choice([2, 3, 4, 5, 6])
        r = rng.choice([1, 4, 9, 16, 25])
        text = (
            "求下列函數的定義域與值域。\n"
            r"(1) \(f\left(x\right)=\sin x\)。" "\n"
            rf"(2) \(f\left(x\right)={quadratic(1, p, q)}\)。" "\n"
            rf"(3) \(f\left(x\right)=\sqrt{{{r}-x^{{2}}}}\)。"
        )
    vertex = q - sp.Rational(p**2, 4)
    root = sp.sqrt(r)
    parts = [
        part("p1_domain", "(1) 定義域", r"\mathbb{R}", "set"),
        part("p1_range", "(1) 值域", "[-1,1]", "set"),
        part("p2_domain", "(2) 定義域", r"\mathbb{R}", "set"),
        part("p2_range", "(2) 值域", rf"[{num(vertex)},\infty)", "set"),
        part("p3_domain", "(3) 定義域", f"[{num(-root)},{num(root)}]", "set"),
        part("p3_range", "(3) 值域", f"[0,{num(root)}]", "set"),
    ]
    solution = (
        r"(1) \(\sin x\) 對所有實數有定義，定義域為 \(\mathbb{R}\)；\(-1\le\sin x\le 1\)，值域為 \([-1,1]\)。" "\n"
        rf"(2) 多項式的定義域為 \(\mathbb{{R}}\)。\({quadratic(1, p, q)}=\left({linear(1, sp.Rational(p, 2))}\right)^2+{num(vertex)}\ge {num(vertex)}\)，值域為 \([{num(vertex)},\infty)\)。" "\n"
        rf"(3) 根號內須滿足 \({r}-x^2\ge 0\)，定義域為 \([{num(-root)},{num(root)}]\)。根號的值不小於 0，且在 \(x=0\) 時為 {num(root)}，值域為 \([0,{num(root)}]\)。"
    )
    return text, parts, [
        r"\(\sin x\) 的值介於 \(-1\) 與 1 之間。",
        "二次函數配方後可以看出最小值。",
        r"根號內的式子必須大於或等於 0，根號的值不會是負數。",
    ], solution


def gen_basic2(rng, source, original):
    parts = [part("p1", "(1) 能量顯示格數", "2"), part("p2", "(2) 最多挨了幾拳", "9")]
    return None, parts, [
        r"把拳數代入 \(\left[\frac{60}{x+11}\right]\)。",
        r"高斯符號等於 3，表示 \(3\le \frac{60}{x+11}<4\)。",
        "解不等式後取符合條件的最大整數拳數。",
    ], r"(1) \(\left[\frac{60}{13+11}\right]=\left[2.5\right]=2\)。" "\n" r"(2) \(3\le\frac{60}{x+11}<4\)，得 \(4<x\le 9\)，最多挨了 9 拳。"


def gen_basic3(rng, source, original):
    if original:
        c, b = 2, 3
        text = None
    else:
        c = rng.choice([-3, -1, 1, 2, 4])
        b = rng.choice([-1, 1, 2, 3, 4, 5])
        text = (
            rf"已知函數 \(f\left(x\right)={linear(1, c)}\) 與 \(g\left(x\right)=\sqrt{{{b}-x}}\)，求下列函數及其定義域。" "\n"
            r"(1) \(\left(f-g\right)\left(x\right)\)。" "\n" r"(2) \(\left(\frac{f}{g}\right)\left(x\right)\)。"
        )
    parts = [
        part("p1_expr", "(1) 函數", f"{linear(1, c)}-sqrt({b}-x)", "expression"),
        part("p1_domain", "(1) 定義域", f"x <= {b}", "set"),
        part("p2_expr", "(2) 函數", f"({linear(1, c)})/sqrt({b}-x)", "expression"),
        part("p2_domain", "(2) 定義域", f"x < {b}", "set"),
    ]
    solution = (
        rf"\(f\) 的定義域為 \(\mathbb{{R}}\)，\(g\) 的定義域為 \(x\le {b}\)。" "\n"
        rf"(1) \((f-g)(x)={linear(1, c)}-\sqrt{{{b}-x}}\)，定義域為 \(x\le {b}\)。" "\n"
        rf"(2) \(\left(\frac{{f}}{{g}}\right)(x)=\frac{{{linear(1, c)}}}{{\sqrt{{{b}-x}}}}\)。分母不可為 0，定義域為 \(x<{b}\)。"
    )
    return text, parts, [
        rf"根號內 \({b}-x\) 必須大於或等於 0。",
        "差的定義域是兩個定義域的交集。",
        "商還要排除分母為 0 的點。",
    ], solution


def gen_basic4(rng, source, original):
    if original:
        m, c, d = 2, 3, 1
        text = None
    else:
        m = rng.choice([-3, -2, -1, 2, 3])
        c = rng.choice([-4, -2, 1, 3, 5])
        d = rng.choice([-3, -1, 1, 2, 4])
        text = (
            rf"已知函數 \(f\left(x\right)={linear(m, c)}\) 與 \(g\left(x\right)={quadratic(1, 0, d)}\)，求下列各合成函數。" "\n"
            r"(1) \(\left(g\circ f\right)\left(x\right)\)。" "\n" r"(2) \(\left(f\circ g\right)\left(x\right)\)。"
        )
    f = m * X + c
    g = X**2 + d
    gf, fg = compose_pair(f, g)
    parts = [part("p1", r"(1) \((g\circ f)(x)\)", poly(gf), "expression"), part("p2", r"(2) \((f\circ g)(x)\)", poly(fg), "expression")]
    solution = (
        rf"(1) \((g\circ f)(x)=({lx(f)})^2+({d})={poly(gf)}\)。" "\n"
        rf"(2) \((f\circ g)(x)={m}({lx(g)})+({c})={poly(fg)}\)。"
    )
    return text, parts, [
        r"\((g\circ f)(x)=g(f(x))\)。",
        r"\((f\circ g)(x)=f(g(x))\)。",
        "展開並合併同類項。",
    ], solution


def gen_basic6(rng, source, original):
    statements = [
        r"\(\lim_{x\to 1}f(x)=1\)",
        r"\(\lim_{x\to 2}f(x)=0\)",
        r"\(\lim_{x\to 3}f(x)=2\)",
        r"\(\lim_{x\to 4}f(x)=2\)",
    ]
    parts = [part("choice", "正確的選項", "1", "multi_choice", choices=choice_options(statements))]
    solution = (
        r"依圖，\(x\to 1\) 時函數值從兩側趨近 1，(1) 正確。" "\n"
        r"\(x=2\) 的左右兩側趨近不同的值，極限不存在，(2) 錯誤。" "\n"
        r"\(x\to 3\) 時函數值趨近 1，該點的函數值 2 不影響極限，(3) 錯誤。" "\n"
        r"\(x=4\) 的左右兩側分別趨近 2 與 1，極限不存在，(4) 錯誤。" "\n"
        "正確選項只有 (1)。"
    )
    return None, parts, [
        "極限看的是 x 趨近該點時函數值趨近的數。",
        "左右兩側趨近的值不同時，極限不存在。",
        "空心點與實心點表示該點的函數值，不一定等於極限。",
    ], solution


def gen_basic7(rng, source, original):
    if original:
        items = [(1, X**2 + X - 3), (0, (X**2 - 4) / (X**2 + 2 * X + 4)), (3, (2 * X - 1) / (X + 1) - (3 * X + 1) / (X**2 - 1))]
        bodies = [r"\left(x^{2}+x-3\right)", r"\frac{x^{2}-4}{x^{2}+2x+4}", r"\left(\frac{2x-1}{x+1}-\frac{3x+1}{x^{2}-1}\right)"]
        text = None
    else:
        p1 = rng.choice([-2, -1, 0, 1, 2])
        e1 = X**2 + rng.choice([-2, -1, 1, 2]) * X + rng.choice([-3, -1, 2, 4])
        p2 = rng.choice([-1, 0, 1])
        e2 = (X**2 - rng.choice([1, 4, 9])) / (X**2 + 2 * X + rng.choice([3, 4, 5]))
        p3 = rng.choice([2, 3, 4])
        e3 = (2 * X - 1) / (X + 1) - (3 * X + 1) / (X**2 - 1)
        items = [(p1, e1), (p2, e2), (p3, e3)]
        bodies = [
            rf"\left({poly(e1)}\right)",
            rf"\frac{{{poly(sp.numer(e2))}}}{{{poly(sp.denom(e2))}}}",
            r"\left(\frac{2x-1}{x+1}-\frac{3x+1}{x^{2}-1}\right)",
        ]
        text = "求下列極限。\n" + "\n".join(rf"({i}) \({lim(p, body)}\)。" for i, ((p, _e), body) in enumerate(zip(items, bodies), 1))
    values = [direct_limit(p, e) for p, e in items]
    parts = [part(f"p{i}", f"({i})", num(v)) for i, v in enumerate(values, 1)]
    solution = "\n".join(rf"({i}) 分母在趨近點不為 0，直接代入得 \({num(v)}\)。" for i, v in enumerate(values, 1))
    return text, parts, [
        "多項式可以直接代入。",
        "有理函數的分母在趨近點不為 0 時可以直接代入。",
        "差的極限等於極限的差。",
    ], solution


def gen_basic8(rng, source, original):
    if original:
        text = None
        items = [
            (3, (X**2 - 5 * X + 6) / (X**2 - 8 * X + 15)),
            (2, (X - 1) / (X**2 + X - 6)),
            (3, (X - 4) / (X - 3) + 2 / (X**2 - 4 * X + 3)),
            (1, 1 / (X - 1) - (5 * X - 2) / (X**3 - 1)),
        ]
    else:
        c = rng.choice([2, 3, 4])
        r = rng.choice([v for v in [0, 1, 5, 6] if v != c])
        s = rng.choice([v for v in [-1, 0, 1, 5, 6, 7] if v != c and v != r])
        items = [
            (c, sp.expand((X - c) * (X - r)) / sp.expand((X - c) * (X - s))),
            (2, (X - 1) / (X**2 + X - 6)),
            (3, (X - 4) / (X - 3) + 2 / (X**2 - 4 * X + 3)),
            (1, 1 / (X - 1) - (5 * X - 2) / (X**3 - 1)),
        ]
        text = (
            ("求下列極限。\n" + (r"(1) \({}\)。").format(lim(c, rf'\frac{{{poly(sp.expand((X - c) * (X - r)))}}}{{{poly(sp.expand((X - c) * (X - s)))}}}')) + "\n" + (r"(2) \({}\)。").format(lim(2, r'\frac{x-1}{x^{2}+x-6}')) + "\n" + (r"(3) \({}\)。").format(lim(3, r'\left(\frac{x-4}{x-3}+\frac{2}{x^{2}-4x+3}\right)')) + "\n" + (r"(4) \({}\)。").format(lim(1, r'\left(\frac{1}{x-1}-\frac{5x-2}{x^{3}-1}\right)')))
        )
    values = []
    for index, (p, e) in enumerate(items):
        if index == 1:
            values.append("不存在")
        else:
            values.append(num(sp.simplify(sp.cancel(e).subs(X, p))))
    parts = [
        part(f"p{i}", f"({i})", v, "limit_or_none" if v == "不存在" else "number")
        for i, v in enumerate(values, 1)
    ]
    solution = (
        rf"(1) 約去共同因式後代入，極限為 \({values[0]}\)。" "\n"
        r"(2) 分母 \((x-2)(x+3)\) 在 \(x=2\) 為 0，分子為 1，極限不存在。" "\n"
        rf"(3) 通分並約分後，極限為 \({values[2]}\)。" "\n"
        rf"(4) \(x^3-1=(x-1)(x^2+x+1)\)，通分並約分後，極限為 \({values[3]}\)。"
    )
    return text, parts, [
        "分子與分母同時為 0 時，因式分解並約分。",
        "分母為 0、分子不為 0 時，極限不存在。",
        "兩個分式相加減時先通分。極限不存在的欄位填「不存在」。",
    ], solution


def gen_basic9(rng, source, original):
    if original:
        c, b = -2, 1
        text = None
    else:
        c = rng.choice([-4, -3, -2, -1, 1, 2, 3])
        b = rng.choice([-3, -2, -1, 1, 2, 4])
        text = (
            ((r"設a為實數，且極限 \({}\) 存在。").format(lim(c, rf'\frac{{{quadratic(1, b, 0)}+a}}{{{linear(1, -c)}}}')) + "\n" + "(1) 求a的值。" + "\n" + "(2) 求此極限。")
        )
    a = -(c**2 + b * c)
    root = -b - c
    value = c - root
    parts = [part("p1", "(1) a", num(a)), part("p2", "(2) 極限", num(value))]
    solution = (
        rf"(1) 分子在 \(x={c}\) 必須為 0：\(({c})^2+({b})({c})+a=0\)，得 \(a={num(a)}\)。" "\n"
        rf"(2) 約分後為 \({linear(1, -root)}\)，極限為 \({num(value)}\)。"
    )
    return text, parts, [
        "分母在趨近點為 0，分子也必須為 0。",
        "由分子為 0 求 a。",
        "約分後代入求極限。",
    ], solution


def gen_adv13(rng, source, original):
    if original:
        c, L = 1, 5
        text = None
    else:
        c = rng.choice([-2, -1, 1, 2, 3])
        L = rng.choice([2, 3, 4, 5, 6, -3])
        text = (
            ((r"已知多項式 \(f\left(x\right)\) 滿足 \({}={}\)，選出所有正確的選項。").format(lim(c, r'f\left(x\right)'), L) + "\n" + (r"(1) \({}={}\)").format(lim(c, rf'\left(f\left(x\right)+\frac{{{linear(1, -c)}}}{{x}}\right)'), L) + "\n" + (r"(2) \({}={}\)").format(lim(c, r'\frac{f\left(x\right)}{2}'), L) + "\n" + (r"(3) \(f\left({}\right)={}\)").format(c, L) + "\n" + (r"(4) \({}={}\)").format(lim(c, rf'\frac{{f\left(x\right)}}{{{linear(1, -c)}}}'), L) + "\n" + (r"(5) \({}={}\)。").format(lim(c, r'\left(xf\left(x\right)\right)'), num(L * c)))
        )
    statements = [
        rf"\(\lim_{{x\to {c}}}\left(f(x)+\frac{{{linear(1, -c)}}}{{x}}\right)={L}\)",
        rf"\(\lim_{{x\to {c}}}\frac{{f(x)}}{{2}}={L}\)",
        rf"\(f({c})={L}\)",
        rf"\(\lim_{{x\to {c}}}\frac{{f(x)}}{{{linear(1, -c)}}}={L}\)",
        rf"\(\lim_{{x\to {c}}}\left(xf(x)\right)={num(L * c)}\)",
    ]
    # Option (5) states the limit equals c*L, which is the limit of x*f(x).
    correct = [1, 3, 5]
    answer = ",".join(map(str, correct))
    parts = [part("choice", "正確的選項", answer, "multi_choice", choices=choice_options(statements))]
    reasons = {
        1: rf"(1) \(\frac{{{linear(1, -c)}}}{{x}}\) 在 \(x\to {c}\) 時趨近 0，和的極限為 {L}，正確。",
        2: rf"(2) 極限為 \({num(sp.Rational(L, 2))}\)，與 {L} 不同，錯誤。",
        3: rf"(3) 多項式連續，\(f({c})=\lim_{{x\to {c}}}f(x)={L}\)，正確。",
        4: rf"(4) 分子趨近 {L}，分母趨近 0，極限不存在，錯誤。",
        5: rf"(5) 極限為 \({c}\times {L}={num(c * L)}\)，{'正確' if 5 in correct else '錯誤'}。",
    }
    solution = rf"多項式 \(f\) 連續，且 \(\lim_{{x\to {c}}}f(x)={L}\)。" + "\n" + "\n".join(reasons[i] for i in range(1, 6)) + f"\n正確選項為 {'、'.join('(' + str(i) + ')' for i in correct)}。"
    return text, parts, [
        "多項式函數連續，極限等於函數值。",
        "利用極限的四則運算逐一判斷。",
        "分母趨近 0 而分子不趨近 0 時，極限不存在。",
    ], solution


def gen_adv14(rng, source, original):
    if original:
        c, L = 2, 4
        text = None
    else:
        c = rng.choice([-3, -2, -1, 1, 2, 3])
        L = rng.choice([v for v in [-4, -2, -1, 1, 2, 3, 4] if True])
        text = ((r"已知 \({}={}\)，求實數 \(a,\ b\) 的值。").format(lim(c, rf'\frac{{{quadratic(1, 0, -c * c)}}}{{x^{{2}}+ax+b}}'), num(L)))
    # numerator (x-c)(x+c); denominator must be (x-c)(x-r)/? with limit (c + c)/(c - r) = L
    # (x^2 - c^2)/((x - c)(x - r)) -> 2c/(c - r) = L => c - r = 2c/L => r = c - 2c/L
    r = sp.nsimplify(c - sp.Rational(2 * c, L))
    denominator = sp.expand((X - c) * (X - r))
    a = sp.Poly(denominator, X).coeff_monomial(X)
    b = sp.Poly(denominator, X).coeff_monomial(1)
    parts = [part("a", "a", num(a)), part("b", "b", num(b))]
    solution = (
        rf"分子 \({quadratic(1, 0, -c * c)}=({linear(1, -c)})({linear(1, c)})\)。極限存在且不為 0，分母必須含因式 \({linear(1, -c)}\)，"
        rf"令分母為 \(({linear(1, -c)})({linear(1, -r)})\)。" "\n"
        rf"約分後極限為 \(\frac{{{num(2 * c)}}}{{{c}-({num(r)})}}={num(L)}\)。" "\n"
        rf"分母展開為 \({poly(denominator)}\)，所以 \(a={num(a)},\ b={num(b)}\)。"
    )
    return text, parts, [
        "分子因式分解，找出在趨近點為 0 的因式。",
        "極限為有限且不為 0 的數時，分母也要含有相同的因式。",
        "約分後利用已知極限求出另一個因式，再展開比較係數。",
    ], solution


def gen_adv15(rng, source, original):
    if original:
        p, q, L1, L2 = 1, 2, 1, 2
        text = None
    else:
        p = rng.choice([-2, -1, 0, 1])
        q = rng.choice([v for v in [1, 2, 3, 4] if v > p])
        L1 = rng.choice([-3, -2, -1, 1, 2, 3])
        L2 = rng.choice([v for v in [-3, -2, -1, 1, 2, 4] if (v > 0) == (L1 > 0)])
        text = ((r"已知三次多項式 \(f\left(x\right)\) 滿足 \({}={},\ {}={}\)，求 \(f\left(x\right)\)。").format(lim(p, rf'\frac{{f\left(x\right)}}{{{linear(1, -p)}}}'), L1, lim(q, rf'\frac{{f\left(x\right)}}{{{linear(1, -q)}}}'), L2))
    # f(x) = k (x-p)(x-q)(x-r)
    # limit at p: k (p-q)(p-r) = L1 ; at q: k (q-p)(q-r) = L2
    k, r = sp.symbols("k r")
    solutions = sp.solve([k * (p - q) * (p - r) - L1, k * (q - p) * (q - r) - L2], [k, r], dict=True)
    sol = solutions[0]
    f = sp.expand(sol[k] * (X - p) * (X - q) * (X - sol[r]))
    parts = [part("f", r"\(f(x)\)", poly(f), "expression")]
    solution = (
        rf"兩個極限存在，分母分別在 \(x={p}\) 與 \(x={q}\) 為 0，所以 \(f({p})=f({q})=0\)。"
        rf"三次多項式可寫成 \(f(x)=k({linear(1, -p)})({linear(1, -q)})({linear(1, -sp.nsimplify(sol[r]))})\)。" "\n"
        rf"由兩個極限得 \(k={num(sol[k])}\)，第三個根為 \({num(sol[r])}\)。" "\n"
        rf"展開得 \(f(x)={poly(f)}\)。"
    )
    return text, parts, [
        rf"極限存在時，\(f\) 在 \(x={p}\) 與 \(x={q}\) 的值都是 0。",
        "三次多項式含有這兩個一次因式，再設第三個因式與係數。",
        "約分後代入兩個極限條件，解出未知數並展開。",
    ], solution


def gen_adv16(rng, source, original):
    if original:
        c1, c2 = 2, -1
        text = None
    else:
        c1 = rng.choice([1, 2, 3, 4])
        c2 = rng.choice([-4, -3, -2, -1])
        text = (
            ("求下列極限。\n" + (r"(1) \({}\)。").format(lim(c1, rf'\frac{{\left|x\right|-x}}{{\left|x\right|-{c1}}}')) + "\n" + (r"(2) \({}\)。").format(lim(c2, rf'\frac{{{poly(sp.expand((X - c2) * (X + c2 - 1 - 2 * c2 + c2)))}}}{{\left|x\right|-{abs(c2)}}}')))
        )
    if original:
        second_num = X**2 - X - 2
    else:
        second_num = sp.expand((X - c2) * (X - (1 - c2)))
        text = (
            ("求下列極限。\n" + (r"(1) \({}\)。").format(lim(c1, rf'\frac{{\left|x\right|-x}}{{\left|x\right|-{c1}}}')) + "\n" + (r"(2) \({}\)。").format(lim(c2, rf'\frac{{{poly(second_num)}}}{{\left|x\right|-{abs(c2)}}}')))
        )
    first = sp.limit((sp.Abs(X) - X) / (sp.Abs(X) - c1), X, c1)
    second = sp.limit(second_num / (sp.Abs(X) - abs(c2)), X, c2)
    parts = [part("p1", "(1)", num(first)), part("p2", "(2)", num(second))]
    solution = (
        rf"(1) 在 \(x={c1}>0\) 附近，\(|x|=x\)，分子為 0，所以極限為 {num(first)}。" "\n"
        rf"(2) 在 \(x={c2}<0\) 附近，\(|x|=-x\)。分子 \({poly(second_num)}=({linear(1, -c2)})({'(x-2)' if original else linear(1, -(1 - c2))})\)，"
        rf"分母為 \(-({linear(1, -c2)})\)，約分後極限為 {num(second)}。"
    )
    return text, parts, [
        "在趨近點附近判斷 x 的正負，去掉絕對值。",
        "正的附近 |x|=x，負的附近 |x|=-x。",
        "去掉絕對值後因式分解並約分。",
    ], solution


GENERATORS = {
    "ex1": gen_ex1, "pr1": gen_pr1, "ex2": gen_ex2, "pr2": gen_pr2, "ex3": gen_ex3, "pr3": gen_pr3,
    "pr4": gen_pr4, "ex4": gen_ex4, "pr5": gen_pr5, "ex5": gen_ex5, "pr6": gen_pr6, "ex6": gen_ex6,
    "pr7": gen_pr7, "ex7": gen_ex7, "pr8": gen_pr8, "ex8": gen_ex8, "pr9": gen_pr9, "ex9": gen_ex9,
    "pr10": gen_pr10, "ex10": gen_ex10, "pr11": gen_pr11, "ex11": gen_ex11, "pr12": gen_pr12,
    "ex12": gen_ex12, "pr13": gen_pr13, "ex13": gen_ex13, "pr14": gen_pr14, "ex14": gen_ex14,
    "pr15": gen_pr15, "ex15": gen_ex15, "pr16": gen_pr16, "ex16": gen_ex16, "pr17": gen_pr17,
    "ex17": gen_proof("ex17"), "pr18": gen_proof("pr18"),
    "tf1": gen_tf1, "tf2": gen_tf2, "tf3": gen_tf3, "tf4": gen_tf4,
    "basic1": gen_basic1, "basic2": gen_basic2, "basic3": gen_basic3, "basic4": gen_basic4,
    "basic5": gen_basic5, "basic6": gen_basic6, "basic7": gen_basic7, "basic8": gen_basic8,
    "basic9": gen_basic9, "basic10": gen_basic10, "basic11": gen_basic11, "basic12": gen_proof("basic12"),
    "adv13": gen_adv13, "adv14": gen_adv14, "adv15": gen_adv15, "adv16": gen_adv16,
}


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
    original = seed == 0 or key in FIXED_KEYS
    rng = rng_for(seed, key)
    text, parts, hints, solution = GENERATORS[key](rng, source, original)
    if original or text is None:
        text = original_text(source)
        # MathType imported a variable-like italic lim; normalize its operator display.
        text = re.sub(r"\\mathop\s*\{\s*lim\s*\}\s*\\limits", r"\\lim\\limits", text)
        if key in {"ex1", "ex2", "ex6", "ex7", "ex8", "ex9", "ex15", "ex16", "ex17"} and source.get("detailed_solution"):
            imported = re.sub(r"[ \t]*\t[ \t]*", " ", str(source["detailed_solution"]).strip())
            solution = imported + "\n\n參考答案：\n" + solution
    else:
        text = clean_variant_text(text)
    solution = solution.replace("\t", " ")
    solution = re.sub(r"\+\s*-(?=\d)", "-", solution)
    if key in DRAWING_KEYS and key not in DRAWING_ONLY_KEYS:
        instruction = "作圖部分請在手寫區完成，並查看參考解法自行比對；作圖不自動評分。下方欄位只批改可判分的部分。"
    elif key in UNGRADED_KEYS:
        instruction = "本題保留教材原題，不自動評分。完成後請查看參考解法自行比對，再按「下一題」繼續。"
    else:
        instruction = None
    hints = list(hints)[:3]
    ungraded = key in UNGRADED_KEYS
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
        "correct_answer": answers if answers else {"reference": "自學"},
        "answer": answers if answers else {"reference": "自學"},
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
        "auto_graded": not ungraded,
        "graded": not ungraded,
        "records_skill_mastery": order <= 35 and not ungraded,
        "chapter_assessment": order > 35,
        "assessment_total_score": False if order > 35 else None,
        "question_layout": "general_high_multipart",
        "variation_available": key not in FIXED_KEYS,
        "generator_mode": "original_fallback" if key in FIXED_KEYS else "generated",
        "original_retention_reason": (
            "徒手作圖題保留教材原題；作圖不自動評分。" if key in DRAWING_KEYS
            else "證明題保留教材原題，以參考解法自學，不自動評分。" if key in PROOF_KEYS
            else "題面依附教材原圖，保留原題與原圖。" if key in FIXED_FIGURE_KEYS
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
        "drawing_question": key in DRAWING_KEYS,
        "drawing_graded": False if key in DRAWING_KEYS else None,
        "source_contract_version": CONTRACT_VERSION,
        "handwriting": {
            "enabled": True,
            "fields": [item["key"] for item in parts if item.get("handwriting")],
        },
    }
    if ungraded:
        question["check_mode"] = "ungraded_self_study"
        question["grading_mode"] = "ungraded_self_study"
    if instruction:
        question["answer_instruction"] = instruction
    if key in {"ex11", "pr12", "basic8"}:
        question.setdefault("answer_instruction", "極限不存在的小題，請填「不存在」。")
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
    elif key in DRAWING_KEYS:
        question["visual_spec"] = {
            "kind": "blank_coordinate_plane",
            "usage": "practice_scratchpad_background",
            "placement": "handwriting",
            "handwriting_allowed": True,
        }
    else:
        question["visual_spec"] = {"kind": "handwriting", "handwriting_allowed": True, "placement": "handwriting"}
    return question
