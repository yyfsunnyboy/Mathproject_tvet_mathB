"""Source-faithful questions for elective mathematics A upper unit 4.

Seed 0 reproduces the imported textbook stem, including its figures.
Later seeds vary parameters within the same question type and recompute answers
from the derivatives.

Graph-drawing questions keep the textbook original.  The drawing itself is not
graded automatically; the extreme points, inflection points and the intervals
of increase, decrease and concavity that determine the graph are graded.

Questions whose statement depends on a textbook figure keep the original
question and figure.  Concept-clarification statements keep the textbook text.
On a closed interval the textbook counts endpoint extreme values as local
extreme values, and the answers follow that definition.
"""
from __future__ import annotations

import random
import re

import sympy as sp

from .checkers import SOURCE_CHECKER

CONTRACT_VERSION = "elective_a1_u04_source_contract_2026_12_23"
X = sp.Symbol("x", real=True)

ORDERED_KEYS = [
    "ex1", "pr1", "ex2", "pr2", "ex3", "pr3", "ex4", "pr4", "ex5", "pr5",
    "ex6", "pr6", "ex7", "pr7", "ex8", "pr8", "pr9", "ex9", "pr10", "ex10",
    "pr11", "ex11", "pr12", "ex12", "pr13", "ex13", "pr14", "ex14", "pr15", "ex15",
    "pr16", "ex16", "pr17",
    "tf1", "tf2", "tf3", "tf4", "tf5",
    "basic1", "basic2", "basic3", "basic4", "basic5", "basic6", "basic7", "basic8", "basic9", "basic10",
    "adv11", "adv12", "adv13", "adv14", "adv15", "adv16",
]
KEYS = {index: key for index, key in enumerate(ORDERED_KEYS, 1)}

# 描繪圖形的題目保留教材原題。作圖本身不自動評分；可判分的極值點、反曲點與區間照常判分。
DRAWING_KEYS = {"ex6", "pr6", "ex7", "pr7", "ex8", "pr8", "basic4"}
# 題面依附教材原圖的題目保留原題與原圖。
FIXED_FIGURE_KEYS = {
    "pr9", "ex14", "pr15", "ex15", "pr16", "ex16", "pr17", "basic10", "adv15", "adv16",
}
# 觀念澄清保留教材敘述，避免變題改變判斷依據。
CONCEPT_KEYS = {"tf1", "tf2", "tf3", "tf4", "tf5"}
FIXED_KEYS = DRAWING_KEYS | FIXED_FIGURE_KEYS | CONCEPT_KEYS
UNGRADED_KEYS = set()
LAST_LEARNING_ORDER = 33


def lx(expr):
    expr = sp.sympify(expr)
    expr = sp.radsimp(sp.simplify(expr)) if expr.is_number else expr
    if expr.is_number and expr.is_Rational and expr.q != 1:
        sign = "-" if expr < 0 else ""
        return "%s\\frac{%d}{%d}" % (sign, abs(expr.p), expr.q)
    return sp.latex(expr)


def num(value):
    return lx(value)


def math(text):
    return "\\(" + text + "\\)"


def poly(expr, var=X):
    return sp.latex(sp.expand(sp.sympify(expr)), order="lex")


def point(a, b):
    def coordinate(value):
        return value if isinstance(value, str) else lx(value)
    return "(%s,%s)" % (coordinate(a), coordinate(b))


def part(key, label, answer, checker="number", **extra):
    choice = checker in {"choice", "true_false", "single_choice", "multi_choice"}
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


TRUE_FALSE = [{"value": "○", "label": "○"}, {"value": "×", "label": "×"}]


def choice_options(values):
    return [{"value": str(index), "label": "(%d) %s" % (index, text)} for index, text in enumerate(values, 1)]


def rng_for(seed, key):
    return random.Random("elective-a1-u04:%s:%d" % (key, int(seed)))


def interval_latex(left, right, left_open=False, right_open=False):
    def bound(value):
        if value == -sp.oo:
            return "-\\infty"
        if value == sp.oo:
            return "\\infty"
        return lx(value)

    return "%s%s,%s%s" % (
        "(" if left_open or left == -sp.oo else "[",
        bound(left),
        bound(right),
        ")" if right_open or right == sp.oo else "]",
    )


def intervals_text(intervals, opened=False):
    if not intervals:
        return "沒有"
    return r" \cup ".join(interval_latex(a, b, opened, opened) for a, b in intervals)


def join_values(values):
    unique = []
    for value in values:
        value = sp.simplify(value)
        if all(sp.simplify(value - seen) != 0 for seen in unique):
            unique.append(value)
    if not unique:
        return "沒有"
    return ",".join(lx(value) for value in sorted(unique, key=lambda item: float(item)))


def join_points(points):
    if not points:
        return "沒有"
    return ";".join(point(a, b) for a, b in points)


def real_roots(expr):
    roots = []
    for root in sp.solve(sp.Eq(expr, 0), X):
        if root.is_real:
            root = sp.simplify(root)
            if all(sp.simplify(root - seen) != 0 for seen in roots):
                roots.append(root)
    return sorted(roots, key=lambda item: float(item))


def sign_intervals(expr, positive, opened):
    """Intervals on which a polynomial keeps the requested sign."""
    roots = real_roots(expr)
    bounds = [-sp.oo] + roots + [sp.oo]
    found = []
    for left, right in zip(bounds, bounds[1:]):
        if left == -sp.oo and right == sp.oo:
            sample = sp.Integer(0)
        elif left == -sp.oo:
            sample = right - 1
        elif right == sp.oo:
            sample = left + 1
        else:
            sample = (left + right) / 2
        value = expr.subs(X, sample)
        if (value > 0) == positive and value != 0:
            found.append((left, right))
    # Isolated zeros do not interrupt strict monotonicity of a continuous function.
    if not opened and expr != 0:
        merged = []
        for left, right in found:
            if merged and merged[-1][1] == left and left.is_finite:
                merged[-1] = (merged[-1][0], right)
            else:
                merged.append((left, right))
        found = merged
    return found


def classify_extrema(f, interval=None):
    """Return local maxima and minima as (x, f(x)), including closed-interval endpoints."""
    fp = sp.diff(f, X)
    candidates = real_roots(fp)
    if interval is not None:
        lo, hi = sp.sympify(interval[0]), sp.sympify(interval[1])
        candidates = [p for p in candidates if lo < p < hi]
        candidates = [lo] + candidates + [hi]
    maxima, minima = [], []
    eps = sp.Rational(1, 10000)
    for p in candidates:
        if interval is not None and p == sp.sympify(interval[0]):
            kind = "max" if fp.subs(X, p + eps) < 0 else "min" if fp.subs(X, p + eps) > 0 else "none"
        elif interval is not None and p == sp.sympify(interval[1]):
            kind = "max" if fp.subs(X, p - eps) > 0 else "min" if fp.subs(X, p - eps) < 0 else "none"
        else:
            left = fp.subs(X, p - eps)
            right = fp.subs(X, p + eps)
            if left > 0 and right < 0:
                kind = "max"
            elif left < 0 and right > 0:
                kind = "min"
            else:
                kind = "none"
        value = sp.simplify(f.subs(X, p))
        if kind == "max":
            maxima.append((p, value))
        elif kind == "min":
            minima.append((p, value))
    return maxima, minima


def inflection_points(f):
    fpp = sp.diff(f, X, 2)
    points = []
    eps = sp.Rational(1, 10000)
    for p in real_roots(fpp):
        left = fpp.subs(X, p - eps)
        right = fpp.subs(X, p + eps)
        if left * right < 0:
            points.append((p, sp.simplify(f.subs(X, p))))
    return points


def derivative_text(f):
    return r"\(f'(x)=%s\)，\(f''(x)=%s\)。" % (poly(sp.diff(f, X)), poly(sp.diff(f, X, 2)))


def pick(rng, values, original, default):
    return default if original else rng.choice(values)


def nonzero(rng, low, high):
    return rng.choice([v for v in range(low, high + 1) if v != 0])


# ---------------------------------------------------------------------------
# Increase and decrease
# ---------------------------------------------------------------------------

def monotone_choice(f, choices, increasing):
    fp = sp.diff(f, X)
    selected = []
    details = []
    for index, (left, right) in enumerate(choices, 1):
        samples = []
        if left == -sp.oo:
            start = right - 4
        else:
            start = left
        if right == sp.oo:
            stop = (left if left != -sp.oo else 0) + 4
        else:
            stop = right
        critical = [r for r in real_roots(fp) if start < r < stop]
        cuts = [start] + critical + [stop]
        signs = []
        for a, b in zip(cuts, cuts[1:]):
            signs.append(sp.sign(fp.subs(X, (a + b) / 2)))
        wanted = 1 if increasing else -1
        okay = bool(signs) and all(sign == wanted or sign == 0 for sign in signs) and any(sign == wanted for sign in signs)
        if okay:
            selected.append(str(index))
        details.append("(%d) 區間 \\(%s\\) 上，\\(f'(x)\\) %s。" % (
            index,
            interval_latex(left, right),
            ("不改變為%s" % ("正" if increasing else "負")) if okay else "有與所問增減相反的值",
        ))
    return ",".join(selected), details


def gen_monotone(rng, original, *, cubic, increasing, leading_negative, default_f, default_choices):
    if original:
        f = default_f
        choices = default_choices
    elif cubic:
        r = rng.choice([1, 2, 3])
        scale = rng.choice([1, 2, 3])
        shift = rng.randint(-4, 4)
        lead = -scale if leading_negative else scale
        f = lead * (X**3 - 3 * r**2 * X) + shift
        choices = [
            (-r - 3, -r - 1),
            (-r + 1 if r > 1 else -sp.Rational(1, 2), sp.Rational(1, 2) if r == 1 else r - 1),
            (r, r + 1),
            (r + 1, sp.oo),
        ]
        if rng.random() < 0.5:
            choices[2] = (-1 if r > 1 else 0, r + 1)
    else:
        r = rng.choice([1, 2, 3, 4])
        scale = rng.choice([1, 2])
        lead = -scale if leading_negative else scale
        # f' = 4*lead*x^2*(x+r): the repeated root at 0 does not change the sign.
        f = lead * (X**4 + sp.Rational(4, 3) * r * X**3) + rng.randint(-3, 8)
        direction_root = -r
        if increasing:
            # Include an interval that crosses the repeated root x=0, where the
            # derivative is zero without changing sign.
            middle = direction_root + 1 if direction_root + 1 < 0 else sp.Rational(direction_root, 2)
            right = rng.choice([1, 2, 3])
            choices = [
                (direction_root - 2, direction_root),
                (middle, 0),
                (0, right),
                (middle, right),
            ]
        else:
            # The repeated root lies at direction_root; intervals crossing it
            # remain strictly decreasing, as in the textbook practice.
            choices = [
                (direction_root - 2, direction_root),
                (direction_root, direction_root + 1),
                (direction_root - 2, direction_root + 1),
                (-1, rng.choice([1, 2, 3])),
            ]
    answer, details = monotone_choice(f, choices, increasing)
    word = "嚴格遞增" if increasing else "嚴格遞減"
    options_text = " ".join(
        "(%d)%s" % (index, math(interval_latex(left, right)))
        for index, (left, right) in enumerate(choices, 1)
    )
    text = "函數 %s 在下列哪些區間上為%s函數？\n%s。" % (math("f(x)=" + poly(f)), word, options_text)
    labels = [math(interval_latex(left, right)) for left, right in choices]
    parts = [part("choices", "正確的選項", answer, "multi_choice", choices=choice_options(labels))]
    solution = derivative_text(f) + "\n" + "\n".join(details) + "\n故選" + "".join("(%s)" % item for item in answer.split(",")) + "。"
    hints = [
        "先求 \\(f'(x)\\)，並找出 \\(f'(x)=0\\) 的實根。",
        "用這些實根把數線分成區間，判斷各區間中 \\(f'(x)\\) 的正負。",
        "導數在區間內只有孤立的點等於 0 時，連續函數在該區間仍可為嚴格遞增或嚴格遞減。",
    ]
    return text, parts, hints, solution


def gen_ex1(rng, source, original):
    return gen_monotone(rng, original, cubic=True, increasing=True, leading_negative=False,
                        default_f=X**3 - 3*X + 2,
                        default_choices=[(-3, -2), (0, 2), (2, 3), (2, sp.oo)])


def gen_pr1(rng, source, original):
    return gen_monotone(rng, original, cubic=True, increasing=False, leading_negative=True,
                        default_f=-X**3 + 6*X,
                        default_choices=[(-5, -2), (-1, 1), (1, 2), (2, sp.oo)])


def gen_ex2(rng, source, original):
    return gen_monotone(rng, original, cubic=False, increasing=True, leading_negative=False,
                        default_f=X**4 + 4*X**3 + 5,
                        default_choices=[(-4, -2), (-2, 0), (0, 3), (-2, 3)])


def gen_pr2(rng, source, original):
    return gen_monotone(rng, original, cubic=False, increasing=False, leading_negative=False,
                        default_f=X**4 + 8*X**3 + 18*X**2 + 8,
                        default_choices=[(-5, -3), (-3, -1), (-5, -1), (-1, 2)])


# ---------------------------------------------------------------------------
# Concavity and inflection points
# ---------------------------------------------------------------------------

def concavity_parts(f, with_inflection):
    fpp = sp.diff(f, X, 2)
    up = sign_intervals(fpp, True, True)
    down = sign_intervals(fpp, False, True)
    parts = [
        part("concave_up", "凹口向上的區間", intervals_text(up, opened=True), "interval"),
        part("concave_down", "凹口向下的區間", intervals_text(down, opened=True), "interval"),
    ]
    solution = derivative_text(f)
    solution += "\n凹口向上的區間：\\(%s\\)。凹口向下的區間：\\(%s\\)。" % (
        intervals_text(up, opened=True), intervals_text(down, opened=True))
    if with_inflection:
        points = inflection_points(f)
        parts.append(part("inflection", "反曲點", join_points(points), "point_list"))
        solution += "\n反曲點：" + ("、".join("\\(%s\\)" % point(a, b) for a, b in points) if points else "沒有") + "。"
    return parts, solution


CONCAVITY_HINTS = [
    "求二階導函數 \\(f''(x)\\)。",
    "\\(f''(x)>0\\) 的區間凹口向上，\\(f''(x)<0\\) 的區間凹口向下。",
    "凹向在某點兩側改變時，該點是反曲點。",
]


def cubic_variant(rng, leading=None):
    lead = leading if leading is not None else nonzero(rng, -3, 3)
    return lead * X**3 + rng.randint(-6, 6) * X**2 + rng.randint(-9, 9) * X + rng.randint(-6, 6)


def gen_ex3(rng, source, original):
    f = X**3 - 3*X + 2 if original else cubic_variant(rng)
    parts, solution = concavity_parts(f, False)
    text = "討論函數 %s 圖形的凹向。" % math("f(x)=" + poly(f))
    return text, parts, CONCAVITY_HINTS, solution


def gen_pr3(rng, source, original):
    f = X**2 - 4*X + 3 if original else nonzero(rng, -4, 4) * X**2 + rng.randint(-8, 8) * X + rng.randint(-6, 6)
    parts, solution = concavity_parts(f, False)
    text = "討論函數 %s 圖形的凹向。" % math("f(x)=" + poly(f))
    return text, parts, CONCAVITY_HINTS[:2], solution


def gen_ex4(rng, source, original):
    if original:
        f = X**4 - 6*X**2 + 5
    else:
        m = rng.choice([1, 2, 3])
        f = rng.choice([1, 2]) * X**4 - rng.choice([1, 2]) * 6 * m**2 * X**2 + rng.randint(-5, 8)
    parts, solution = concavity_parts(f, True)
    text = "討論函數 %s 圖形的凹向，並求其反曲點。" % math("f(x)=" + poly(f))
    return text, parts, CONCAVITY_HINTS, solution


def gen_pr4(rng, source, original):
    f = -X**3 + 6*X**2 - 9*X + 5 if original else cubic_variant(rng)
    parts, solution = concavity_parts(f, True)
    text = "討論函數 %s 圖形的凹向，並求其反曲點。" % math("f(x)=" + poly(f))
    return text, parts, CONCAVITY_HINTS, solution


def gen_ex5(rng, source, original):
    a, b = sp.symbols("a b", real=True)
    if original:
        px, py = 1, 2
    else:
        px = rng.choice([-3, -2, -1, 1, 2, 3])
        py = rng.randint(-6, 8)
    f = X**4 + a * X**2 + b
    solution_ab = sp.solve([sp.diff(f, X, 2).subs(X, px), f.subs(X, px) - py], [a, b], dict=True)[0]
    text = "已知 %s 為四次函數 %s 圖形的一個反曲點，求實數 %s 的值。" % (
        math(point(px, py)), math("f(x)=x^4+ax^2+b"), math("a,\\ b"))
    parts = [
        part("a", "a", lx(solution_ab[a])),
        part("b", "b", lx(solution_ab[b])),
    ]
    solution = (
        r"\(f''(x)=12x^2+2a\)。反曲點滿足 \(f''(%s)=0\)，且點在圖形上，\(f(%s)=%s\)。"
        % (lx(px), lx(px), lx(py))
        + "\n解得 \\(a=%s,\\ b=%s\\)。" % (lx(solution_ab[a]), lx(solution_ab[b]))
    )
    return text, parts, [r"反曲點處 \(f''=0\)。", "反曲點在函數圖形上，代入函數值。"], solution


def gen_pr5(rng, source, original):
    a, b, c = sp.symbols("a b c", real=True)
    if original:
        px, py, slope = 1, 3, 4
    else:
        px = rng.choice([-3, -2, -1, 1, 2, 3])
        py = rng.randint(-6, 8)
        slope = rng.randint(-6, 8)
    f = X**3 + a * X**2 + b * X + c
    solved = sp.solve([
        sp.diff(f, X, 2).subs(X, px),
        f.subs(X, px) - py,
        sp.diff(f, X).subs(X, px) - slope,
    ], [a, b, c], dict=True)[0]
    text = "已知點 %s 為三次函數 %s 圖形的反曲點，且以P點為切點的切線斜率為%s，求實數 %s 的值。" % (
        math("P" + point(px, py)), math("f(x)=x^3+ax^2+bx+c"), math(lx(slope)), math("a,\\ b,\\ c"))
    parts = [
        part("a", "a", lx(solved[a])),
        part("b", "b", lx(solved[b])),
        part("c", "c", lx(solved[c])),
    ]
    solution = "由 \\(f''(%s)=0\\)、\\(f(%s)=%s\\) 與 \\(f'(%s)=%s\\)，解得 \\(a=%s,\\ b=%s,\\ c=%s\\)。" % (
        lx(px), lx(px), lx(py), lx(px), lx(slope), lx(solved[a]), lx(solved[b]), lx(solved[c]))
    return text, parts, [r"反曲點處 \(f''=0\)。", "切線斜率等於該點的導數。", "點 P 在圖形上。"], solution


# ---------------------------------------------------------------------------
# Graph drawing: original stem, graded features
# ---------------------------------------------------------------------------

def drawing_parts(f, prefix="", label_prefix=""):
    maxima, minima = classify_extrema(f)
    fp = sp.diff(f, X)
    fpp = sp.diff(f, X, 2)
    increasing = sign_intervals(fp, True, False)
    decreasing = sign_intervals(fp, False, False)
    up = sign_intervals(fpp, True, True)
    down = sign_intervals(fpp, False, True)
    points = inflection_points(f)
    parts = [
        part(prefix + "local_max_points", label_prefix + "極大點", join_points(maxima), "point_list"),
        part(prefix + "local_min_points", label_prefix + "極小點", join_points(minima), "point_list"),
        part(prefix + "inflection", label_prefix + "反曲點", join_points(points), "point_list"),
        part(prefix + "increasing", label_prefix + "嚴格遞增區間", intervals_text(increasing), "monotone_interval"),
        part(prefix + "decreasing", label_prefix + "嚴格遞減區間", intervals_text(decreasing), "monotone_interval"),
        part(prefix + "concave_up", label_prefix + "凹口向上區間", intervals_text(up, opened=True), "interval"),
        part(prefix + "concave_down", label_prefix + "凹口向下區間", intervals_text(down, opened=True), "interval"),
        part(prefix + "drawing", label_prefix + "圖形", "自學", "drawing", scored=False, handwriting=True, input_mode="drawing"),
    ]
    solution = label_prefix + derivative_text(f)
    solution += "\n極大點：%s；極小點：%s；反曲點：%s。" % (
        "、".join(math(point(a, b)) for a, b in maxima) or "沒有",
        "、".join(math(point(a, b)) for a, b in minima) or "沒有",
        "、".join(math(point(a, b)) for a, b in points) or "沒有",
    )
    solution += "\n嚴格遞增區間：\\(%s\\)；嚴格遞減區間：\\(%s\\)。" % (intervals_text(increasing), intervals_text(decreasing))
    solution += "\n凹口向上區間：\\(%s\\)；凹口向下區間：\\(%s\\)。" % (intervals_text(up, True), intervals_text(down, True))
    solution += "\n依上述點與區間描繪圖形；作圖請與參考圖形自行比對，作圖不自動評分。"
    return parts, solution


DRAWING_HINTS = [
    "求 \\(f'(x)\\) 與 \\(f''(x)\\)，找出導數為 0 的點。",
    "列出遞增、遞減與凹向的區間，並求出極值點與反曲點。",
    "圖形請畫在手寫區，並與參考解法自行比對；作圖不自動評分。",
]


def drawing_question(f):
    parts, solution = drawing_parts(f)
    return None, parts, DRAWING_HINTS, solution


def gen_ex6(rng, source, original):
    return drawing_question(X**3 - 3*X + 2)


def gen_pr6(rng, source, original):
    return drawing_question(-X**3 + 6*X**2 - 9*X + 5)


def gen_ex7(rng, source, original):
    return drawing_question(X**4 - 6*X**2 + 5)


def gen_pr7(rng, source, original):
    return drawing_question(X**4 - 2*X**2 + 1)


def gen_ex8(rng, source, original):
    return drawing_question(X**3 - 3*X**2 + 4*X - 1)


def gen_pr8(rng, source, original):
    return drawing_question(-X**3 - 2*X + 3)


def gen_basic4(rng, source, original):
    first, s1 = drawing_parts(X**3 - 3*X**2 + 2, "p1_", "(1) ")
    second, s2 = drawing_parts(-X**4 + 8*X**2 - 3, "p2_", "(2) ")
    return None, first + second, DRAWING_HINTS, "(1)\n" + s1 + "\n\n(2)\n" + s2


# ---------------------------------------------------------------------------
# Extrema
# ---------------------------------------------------------------------------

EXTREMA_HINTS = [
    "求 \\(f'(x)=0\\) 的實根。",
    "用一階檢定法看導數在各候選點兩側是否變號。",
    "導數為 0 但兩側不變號的點不是極值點。",
]


def extrema_solution(f, maxima, minima, interval=None):
    text = derivative_text(f)
    if interval is not None:
        text += "\n閉區間 \\(%s\\) 的端點也可能是極值點。" % interval_latex(interval[0], interval[1])
    text += "\n極大值：%s；極小值：%s。" % (
        "、".join("\\(f(%s)=%s\\)" % (lx(p), lx(v)) for p, v in maxima) or "沒有",
        "、".join("\\(f(%s)=%s\\)" % (lx(p), lx(v)) for p, v in minima) or "沒有",
    )
    return text


def local_extrema_question(f, text, *, extrema_word=False):
    maxima, minima = classify_extrema(f)
    parts = [
        part("local_max", "極大值", join_values([v for _, v in maxima]), "number_list"),
        part("local_min", "極小值", join_values([v for _, v in minima]), "number_list"),
    ]
    return text, parts, EXTREMA_HINTS, extrema_solution(f, maxima, minima)


def gen_pr9(rng, source, original):
    # Read from the textbook figure on [-4, 6]:
    # A(-4, 5), C(-1, 1), D(2, 3), E(4, -3), F(5, -1), B(6, -2).
    # Endpoints of a closed interval are local extreme points in this textbook.
    parts = [
        part("local_max", "極大值", "5,3,-1", "number_list"),
        part("local_min", "極小值", "1,-3,-2", "number_list"),
        part("maximum", "最大值", "5"),
        part("minimum", "最小值", "-3"),
    ]
    solution = (
        "由圖形，A(-4,5) 是左端點且為局部最高點，D(2,3) 與 F(5,-1) 是波峰，"
        "所以極大值有 5、3、-1。C(-1,1)、E(4,-3) 是波谷，右端點 B(6,-2) 是局部最低點，"
        "所以極小值有 1、-3、-2。\n"
        "教材規定最大值也是一個極大值，最小值也是一個極小值。"
        "極大值中最大者為最大值 5，極小值中最小者為最小值 -3。"
    )
    return None, parts, ["觀察圖上的波峰、波谷與兩個端點。", "端點若是局部範圍內的最高點或最低點，也是極值點。", "最大值是極大值中最大者，最小值是極小值中最小者。"], solution


def gen_ex9(rng, source, original):
    if original:
        f = X**4 - 6*X**2 + 5
    else:
        m2 = rng.choice([1, 2, 3, 4, 5])
        f = rng.choice([1, 2]) * (X**4 - 2 * m2 * X**2) + rng.randint(-6, 8)
    text = "求函數 %s 的極大值與極小值。" % math("f(x)=" + poly(f))
    return local_extrema_question(f, text)


def gen_pr10(rng, source, original):
    if original:
        f = X**3 - 12*X + 2
    else:
        r = rng.choice([1, 2, 3])
        f = nonzero(rng, -2, 2) * (X**3 - 3 * r**2 * X) + rng.randint(-5, 5)
    text = "求函數 %s 的極大值與極小值。" % math("f(x)=" + poly(f))
    return local_extrema_question(f, text)


def gen_ex11(rng, source, original):
    if original:
        f = -X**4 + 8*X**2 - 3
    else:
        m2 = rng.choice([1, 2, 3, 4])
        f = -rng.choice([1, 2]) * (X**4 - 2 * m2 * X**2) + rng.randint(-6, 6)
    text = "求函數 %s 的極大值與極小值。" % math("f(x)=" + poly(f))
    return local_extrema_question(f, text)


def gen_pr12(rng, source, original):
    if original:
        f = X**3 - 6*X**2 + 9*X + 4
    else:
        p = rng.randint(-3, 2)
        q = p + rng.choice([1, 2, 3])
        lead = nonzero(rng, -2, 2)
        f = sp.expand(sp.integrate(3 * lead * (X - p) * (X - q), X)) + rng.randint(-5, 6)
    text = "求函數 %s 的極大值與極小值。" % math("f(x)=" + poly(f))
    return local_extrema_question(f, text)


def gen_ex12(rng, source, original):
    if original:
        f = X**4 + 4*X**3 + 2
    else:
        r = rng.choice([1, 2, 3, 4])
        lead = rng.choice([1, 2])
        f = sp.expand(lead * (X**4 + sp.Rational(4, 3) * r * X**3)) + rng.randint(-4, 6)
    text = "求函數 %s 的極值。" % math("f(x)=" + poly(f))
    return local_extrema_question(f, text)


def gen_pr13(rng, source, original):
    if original:
        f = 3*X**5 - 5*X**3 + 2
    else:
        r = rng.choice([1, 2])
        lead = nonzero(rng, 1, 3)
        # f' = lead * x^2 * (x^2 - r^2), repeated root at 0 without sign change.
        f = sp.expand(sp.integrate(lead * 5 * X**2 * (X**2 - r**2), X)) + rng.randint(-4, 5)
    text = "求函數 %s 的極值。" % math("f(x)=" + poly(f))
    return local_extrema_question(f, text)


def closed_interval_question(f, interval, include_local):
    maxima, minima = classify_extrema(f, interval)
    values = [v for _, v in maxima + minima]
    parts = []
    if include_local:
        parts.extend([
            part("local_max", "極大值", join_values([v for _, v in maxima]), "number_list"),
            part("local_min", "極小值", join_values([v for _, v in minima]), "number_list"),
        ])
    parts.extend([
        part("maximum", "最大值", lx(max(values, key=float))),
        part("minimum", "最小值", lx(min(values, key=float))),
    ])
    solution = extrema_solution(f, maxima, minima, interval)
    solution += "\n最大值為 \\(%s\\)，最小值為 \\(%s\\)。" % (lx(max(values, key=float)), lx(min(values, key=float)))
    text = "求函數 %s 在閉區間 %s 上的最大值與最小值。" % (
        math("f(x)=" + poly(f)), math(interval_latex(interval[0], interval[1])))
    hints = [
        "求 \\(f'(x)=0\\) 在閉區間內的實根。",
        "閉區間的兩個端點也可能是極值點，把端點的函數值一起比較。",
        "比較候選點的函數值，最大者為最大值，最小者為最小值。",
    ]
    return text, parts, hints, solution


def gen_ex10(rng, source, original):
    if original:
        return closed_interval_question(X**3 - 3*X + 2, (-3, 3), False)
    r = rng.choice([1, 2])
    f = nonzero(rng, -2, 2) * (X**3 - 3 * r**2 * X) + rng.randint(-4, 4)
    lo = -r - rng.choice([1, 2, 3])
    hi = r + rng.choice([1, 2, 3])
    return closed_interval_question(f, (lo, hi), False)


def gen_pr11(rng, source, original):
    if original:
        return closed_interval_question(-X**3 - 3*X**2 + 9*X + 2, (-4, 2), False)
    f = cubic_variant(rng)
    roots = real_roots(sp.diff(f, X))
    if len(roots) < 2:
        f = X**3 - 3*X + rng.randint(-3, 3)
        roots = [-1, 1]
    lo = int(sp.floor(roots[0])) - rng.choice([1, 2])
    hi = int(sp.ceiling(roots[-1])) + rng.choice([1, 2])
    return closed_interval_question(f, (lo, hi), False)


def gen_basic6(rng, source, original):
    if original:
        return closed_interval_question(-X**3 + 3*X, (0, 2), False)
    r = rng.choice([1, 2])
    f = -nonzero(rng, 1, 2) * (X**3 - 3 * r**2 * X) + rng.randint(-3, 3)
    return closed_interval_question(f, (0, r + rng.choice([1, 2])), False)


def gen_basic5(rng, source, original):
    if original:
        f1 = X**3 - 9*X**2 + 15*X + 7
        f2 = 3*X**4 - 8*X**3 + 6*X**2 + 5
    else:
        p = rng.randint(-3, 1)
        q = p + rng.choice([2, 3, 4])
        f1 = sp.expand(sp.integrate(3 * nonzero(rng, -2, 2) * (X - p) * (X - q), X)) + rng.randint(-5, 8)
        s = rng.choice([-2, -1, 1, 2])
        f2 = sp.expand(sp.integrate(12 * nonzero(rng, 1, 2) * X * (X - s)**2, X)) + rng.randint(-3, 6)
    m1, n1 = classify_extrema(f1)
    m2, n2 = classify_extrema(f2)
    parts = [
        part("p1_local_max", "(1) 極大值", join_values([v for _, v in m1]), "number_list"),
        part("p1_local_min", "(1) 極小值", join_values([v for _, v in n1]), "number_list"),
        part("p2_local_max", "(2) 極大值", join_values([v for _, v in m2]), "number_list"),
        part("p2_local_min", "(2) 極小值", join_values([v for _, v in n2]), "number_list"),
    ]
    text = "求下列各函數的極大值與極小值。\n(1) %s。\n(2) %s。" % (
        math("f(x)=" + poly(f1)), math("f(x)=" + poly(f2)))
    solution = "(1) " + extrema_solution(f1, m1, n1) + "\n(2) " + extrema_solution(f2, m2, n2)
    return text, parts, EXTREMA_HINTS, solution


def cubic_from_conditions(equations, symbols):
    solved = sp.solve(equations, symbols, dict=True)
    if len(solved) != 1:
        raise ValueError("cubic conditions do not determine a unique function")
    return solved[0]


def gen_ex13(rng, source, original):
    a, b, c, d = sp.symbols("a b c d", real=True)
    if original:
        p, pv, q, qv = 0, 2, 2, -2
    else:
        p = rng.randint(-3, 1)
        q = p + rng.choice([1, 2, 3])
        pv = rng.randint(0, 6)
        qv = pv - rng.choice([2, 3, 4, 5, 6])
    f = a*X**3 + b*X**2 + c*X + d
    solved = cubic_from_conditions([
        sp.diff(f, X).subs(X, p), sp.diff(f, X).subs(X, q),
        f.subs(X, p) - pv, f.subs(X, q) - qv,
    ], [a, b, c, d])
    result = sp.expand(f.subs(solved))
    text = "已知三次函數 %s 在 %s 處有極大值%s，在 %s 處有極小值 %s，求 %s。" % (
        math("f(x)"), math("x=%s" % lx(p)), math(lx(pv)), math("x=%s" % lx(q)), math(lx(qv)), math("f(x)"))
    parts = [part("function", "f(x)", poly(result), "function")]
    solution = "設 \\(f(x)=ax^3+bx^2+cx+d\\)。由 \\(f'(%s)=0\\)、\\(f'(%s)=0\\)、\\(f(%s)=%s\\)、\\(f(%s)=%s\\)，得 \\(f(x)=%s\\)。" % (
        lx(p), lx(q), lx(p), lx(pv), lx(q), lx(qv), poly(result))
    return text, parts, ["三次函數在極值處的導數為 0。", "把兩個極值點的函數值代入。", "解聯立方程式求係數。"], solution


def gen_pr14(rng, source, original):
    a, b = sp.symbols("a b", real=True)
    if original:
        p, value, constant = 1, 3, 5
        kind = "極小值"
    else:
        p = nonzero(rng, -3, 3)
        value = rng.randint(-5, 8)
        constant = rng.randint(-4, 8)
    f = X**3 + a*X**2 + b*X + constant
    solved = sp.solve([sp.diff(f, X).subs(X, p), f.subs(X, p) - value], [a, b], dict=True)[0]
    if not original:
        kind = "極小值" if sp.diff(f.subs(solved), X, 2).subs(X, p) > 0 else "極大值"
    text = "已知函數 %s 在 %s 處有%s%s，求實數 %s 的值。" % (
        math("f(x)=" + poly(X**3) + "+ax^2+bx" + ("+" + str(constant) if constant > 0 else str(constant) if constant < 0 else "")),
        math("x=%s" % lx(p)), kind, math(lx(value)), math("a,\\ b"))
    parts = [part("a", "a", lx(solved[a])), part("b", "b", lx(solved[b]))]
    second = sp.diff(f.subs(solved), X, 2).subs(X, p)
    solution = "由 \\(f'(%s)=0\\) 與 \\(f(%s)=%s\\)，得 \\(a=%s,\\ b=%s\\)。此時 \\(f''(%s)=%s\\)，符合%s。" % (
        lx(p), lx(p), lx(value), lx(solved[a]), lx(solved[b]), lx(p), lx(second), kind)
    return text, parts, ["極值處導數為 0。", "代入該點的函數值。"], solution


def gen_basic7(rng, source, original):
    a, b = sp.symbols("a b", real=True)
    if original:
        lead, linear, p, value = 2, 12, 1, 3
    else:
        lead = nonzero(rng, 1, 3)
        linear = rng.randint(-12, 12)
        p = nonzero(rng, -3, 3)
        value = rng.randint(-6, 8)
    f = lead*X**3 + a*X**2 + linear*X + b
    solved = sp.solve([sp.diff(f, X).subs(X, p), f.subs(X, p) - value], [a, b], dict=True)[0]
    second = sp.diff(f.subs(solved), X, 2).subs(X, p)
    if original:
        kind = "極大值"
    else:
        if second == 0:
            # A stationary point with zero second derivative is not an extremum here.
            linear += 1 if p >= 0 else -1
            f = lead*X**3 + a*X**2 + linear*X + b
            solved = sp.solve([sp.diff(f, X).subs(X, p), f.subs(X, p) - value], [a, b], dict=True)[0]
            second = sp.diff(f.subs(solved), X, 2).subs(X, p)
        kind = "極大值" if second < 0 else "極小值"
    linear_text = "" if linear == 0 else ("+" if linear > 0 else "-") + ("" if abs(linear) == 1 else str(abs(linear))) + "x"
    text = "已知函數 %s 在 %s 處有%s%s，求實數 %s 的值。" % (
        math("f(x)=" + poly(lead*X**3) + "+ax^2" + linear_text + "+b"),
        math("x=%s" % lx(p)), kind, math(lx(value)), math("a,\\ b"))
    parts = [part("a", "a", lx(solved[a])), part("b", "b", lx(solved[b]))]
    second = sp.diff(f.subs(solved), X, 2).subs(X, p)
    solution = "由 \\(f'(%s)=0\\) 與 \\(f(%s)=%s\\)，得 \\(a=%s,\\ b=%s\\)。此時 \\(f''(%s)=%s\\)，符合%s。" % (
        lx(p), lx(p), lx(value), lx(solved[a]), lx(solved[b]), lx(p), lx(second), kind)
    return text, parts, ["極值處導數為 0。", "代入函數值。"], solution


def tangent_line(slope, intercept):
    if intercept == 0:
        tail = ""
    elif intercept > 0:
        tail = "+" + lx(intercept)
    else:
        tail = "-" + lx(-intercept)
    head = "x" if slope == 1 else "-x" if slope == -1 else lx(slope) + "x"
    return "y=" + head + tail


def gen_basic8(rng, source, original):
    a, b, c, d = sp.symbols("a b c d", real=True)
    if original:
        p, pv, tx, ty, slope = 2, -2, 3, 2, 9
    else:
        p = rng.randint(-2, 2)
        tx = p + rng.choice([1, 2])
        pv = rng.randint(-5, 2)
        ty = rng.randint(-3, 6)
        slope = nonzero(rng, -9, 9)
    intercept = ty - slope * tx
    f = a*X**3 + b*X**2 + c*X + d
    solved = cubic_from_conditions([
        sp.diff(f, X).subs(X, p), f.subs(X, p) - pv,
        f.subs(X, tx) - ty, sp.diff(f, X).subs(X, tx) - slope,
    ], [a, b, c, d])
    result = sp.expand(f.subs(solved))
    if solved[a] == 0 or sp.diff(result, X, 2).subs(X, p) <= 0:
        # Keep a cubic whose stated point is a local minimum, as in the textbook.
        return gen_basic8(rng, source, True) if original else _basic8_fallback(rng)
    text = "已知三次函數 %s 在 %s 處有極小值 %s，且此函數的圖形在 %s 與直線 %s 相切，求 %s。" % (
        math("f(x)"), math("x=%s" % lx(p)), math(lx(pv)), math(point(tx, ty)), math(tangent_line(slope, intercept)), math("f(x)"))
    parts = [part("function", "f(x)", poly(result), "function")]
    solution = "由 \\(f'(%s)=0\\)、\\(f(%s)=%s\\)、\\(f(%s)=%s\\) 與 \\(f'(%s)=%s\\)，得 \\(f(x)=%s\\)。" % (
        lx(p), lx(p), lx(pv), lx(tx), lx(ty), lx(tx), lx(slope), poly(result))
    return text, parts, ["極小值處導數為 0。", "相切表示通過切點，且導數等於直線斜率。"], solution


def _basic8_fallback(rng):
    a, b, c, d = sp.symbols("a b c d", real=True)
    shift = rng.randint(-3, 4)
    lift = rng.randint(-4, 4)
    p, pv, tx, ty, slope = 2 + shift, -2 + lift, 3 + shift, 2 + lift, 9
    f = a*X**3 + b*X**2 + c*X + d
    solved = cubic_from_conditions([
        sp.diff(f, X).subs(X, p), f.subs(X, p) - pv,
        f.subs(X, tx) - ty, sp.diff(f, X).subs(X, tx) - slope,
    ], [a, b, c, d])
    result = sp.expand(f.subs(solved))
    if solved[a] == 0 or sp.diff(result, X, 2).subs(X, p) <= 0:
        raise ValueError("basic8 variant is not a local minimum")
    text = "已知三次函數 %s 在 %s 處有極小值 %s，且此函數的圖形在 %s 與直線 %s 相切，求 %s。" % (
        math("f(x)"), math("x=%s" % p), math(lx(pv)), math(point(tx, ty)), math(tangent_line(slope, ty - slope * tx)), math("f(x)"))
    return text, [part("function", "f(x)", poly(result), "function")], ["極小值處導數為 0。", "相切表示通過切點，且導數等於直線斜率。"], "\\(f(x)=%s\\)。" % poly(result)


def gen_adv11(rng, source, original):
    a, b, c, d = sp.symbols("a b c d", real=True)
    if original:
        p, pv, ix, iy = -1, 3, 0, -1
    else:
        ix = rng.randint(-2, 2)
        p = ix - rng.choice([1, 2])
        pv = rng.randint(0, 6)
        iy = pv - rng.choice([1, 2, 3, 4])
    f = a*X**3 + b*X**2 + c*X + d
    solved = cubic_from_conditions([
        sp.diff(f, X).subs(X, p), f.subs(X, p) - pv,
        sp.diff(f, X, 2).subs(X, ix), f.subs(X, ix) - iy,
    ], [a, b, c, d])
    result = sp.expand(f.subs(solved))
    text = "已知三次函數 %s 在 %s 處有極大值%s，且 %s 是其圖形的反曲點，求 %s。" % (
        math("f(x)"), math("x=%s" % lx(p)), math(lx(pv)), math(point(ix, iy)), math("f(x)"))
    parts = [part("function", "f(x)", poly(result), "function")]
    solution = "由 \\(f'(%s)=0\\)、\\(f(%s)=%s\\)、\\(f''(%s)=0\\)、\\(f(%s)=%s\\)，得 \\(f(x)=%s\\)。" % (
        lx(p), lx(p), lx(pv), lx(ix), lx(ix), lx(iy), poly(result))
    return text, parts, ["極大值處 \\(f'=0\\)。", "三次函數的反曲點處 \\(f''=0\\)。", "兩點都在圖形上。"], solution


def gen_adv12(rng, source, original):
    if original:
        r, level, linear = 1, 3, -3
        f = X**3 + linear * X
    else:
        r = rng.choice([1, 2, 3])
        level = rng.randint(-4, 6)
        f = X**3 - 3 * r**2 * X
    maxima, minima = classify_extrema(f)
    candidates = sorted({sp.simplify(level - v) for _, v in maxima + minima}, key=float)
    text = "已知函數 %s 的圖形與直線 %s 相切，求實數k的值（兩解）。" % (
        math("f(x)=" + poly(f) + "+k"), math("y=%s" % lx(level)))
    parts = [part("k", "k", join_values(candidates), "number_list")]
    solution = "水平直線 \\(y=%s\\) 與圖形相切時，切點是極大點或極小點。\\(%s\\) 的極大值為 \\(%s\\)，極小值為 \\(%s\\)，所以 \\(k=%s\\)。" % (
        lx(level), poly(f), join_values([v for _, v in maxima]), join_values([v for _, v in minima]),
        "\\) 或 \\(".join(lx(v) for v in candidates))
    return text, parts, ["水平切線的斜率為 0，切點在 \\(f'=0\\) 處。", "切點的函數值等於直線的高度。"], solution


def gen_adv13(rng, source, original):
    if original:
        p, q, probe = 1, 2, 3
    else:
        p = rng.randint(-3, 2)
        q = p + rng.choice([1, 2, 3])
        probe = q + rng.choice([1, 2])
    mid = sp.Rational(p + q, 2)
    # f' = -c (x-p)(x-q), c > 0.
    statements = [
        "%s 為三次多項式函數" % math("f(x)"),
        "在 %s 的圖形上，以 %s 為切點的切線之斜率為正數" % (math("f(x)"), math(point(probe, "f(%s)" % lx(probe)))),
        "%s 的圖形恰有一個反曲點 %s" % (math("f(x)"), math(point(mid, "f(%s)" % lx(mid)))),
        "%s 在 %s 處有極大值" % (math("f(x)"), math("x=%s" % lx(p))),
        "%s 在區間 %s 的圖形是凹口向下" % (math("f(x)"), math(interval_latex(q, sp.oo, True, True))),
    ]
    text = "設多項式函數 %s 滿足 %s 的圖形為開口向下的拋物線，且該拋物線通過 %s 與 %s 二點。選出所有正確的選項。\n" % (
        math("f(x)"), math("f'(x)"), math(point(p, 0)), math(point(q, 0)))
    text += "\n".join("(%d) %s" % (index, statement) for index, statement in enumerate(statements, 1)) + "。"
    parts = [part("choices", "正確的選項", "1,3,5", "multi_choice", choices=choice_options(statements))]
    factor_p = lx(X - p)
    factor_q = lx(X - q)
    solution = (
        "\\(f'(x)=-c(%s)(%s)\\)，\\(c>0\\)，所以 \\(f\\) 是三次多項式，(1) 正確。\n"
        "\\(f'(%s)<0\\)，切線斜率為負，(2) 錯誤。\n"
        "\\(f''\\) 在拋物線頂點 \\(x=%s\\) 變號，反曲點為 \\(%s\\)，(3) 正確。\n"
        "\\(f'\\) 在 \\(x=%s\\) 由負變正，此處為極小值，(4) 錯誤。\n"
        "\\(x>%s\\) 時 \\(f''(x)<0\\)，凹口向下，(5) 正確。\n故選(1)(3)(5)。"
    ) % (factor_p, factor_q, lx(probe), lx(mid), point(mid, "f(%s)" % lx(mid)), lx(p), lx(mid))
    return text, parts, ["開口向下且通過兩個零點的拋物線可寫成 \\(-c(x-p)(x-q)\\)。", "導數的正負決定切線斜率與增減。", "二階導數的正負決定凹向。"], solution


def gen_basic1(rng, source, original):
    if original:
        f = -2*X**3 + 3*X**2 + 12*X - 10
        wrong_point = (1, 3)
    else:
        p = rng.randint(-3, 0)
        q = p + rng.choice([2, 3, 4])
        lead = -rng.choice([1, 2])
        f = sp.expand(sp.integrate(3 * lead * (X - p) * (X - q), X)) + rng.randint(-10, 5)
        wrong_point = None
    roots = real_roots(sp.diff(f, X))
    p, q = roots[0], roots[-1]
    infl = inflection_points(f)[0]
    if wrong_point is None:
        wrong_point = (infl[0] + 1, infl[1])
    statements = [
        "%s 在區間 %s 上是遞增函數" % (math("f(x)"), math(interval_latex(p, q))),
        "%s 在區間 %s 上是遞減函數" % (math("f(x)"), math(interval_latex(q, sp.oo))),
        "%s 在區間 %s 的圖形是凹口向下" % (math("f(x)"), math(interval_latex(infl[0] + sp.Rational(1, 2), sp.oo, True, True))),
        "%s 圖形的反曲點為 %s" % (math("f(x)"), math(point(*wrong_point))),
    ]
    answers = []
    fp = sp.diff(f, X)
    fpp = sp.diff(f, X, 2)
    checks = [
        all(fp.subs(X, p + (q - p) * sp.Rational(i, 10)) >= 0 for i in range(11)),
        all(fp.subs(X, q + sp.Rational(i, 2)) <= 0 for i in range(1, 12)),
        fpp.subs(X, infl[0] + 1) < 0 and infl[0] + sp.Rational(1, 2) > infl[0],
        sp.simplify(f.subs(X, wrong_point[0]) - wrong_point[1]) == 0 and any(sp.simplify(wrong_point[0] - a) == 0 for a, _ in inflection_points(f)),
    ]
    for index, ok in enumerate(checks, 1):
        if ok:
            answers.append(str(index))
    text = "關於函數 %s，選出所有正確的選項。\n" % math("f(x)=" + poly(f))
    text += "\n".join("(%d) %s" % (index, statement) for index, statement in enumerate(statements, 1)) + "。"
    parts = [part("choices", "正確的選項", ",".join(answers), "multi_choice", choices=choice_options(statements))]
    solution = derivative_text(f) + "\n反曲點為 \\(%s\\)。\n" % point(*infl)
    solution += "\n".join("(%d) %s。" % (i, "正確" if str(i) in answers else "錯誤") for i in range(1, 5))
    solution += "\n故選" + "".join("(%s)" % item for item in answers) + "。"
    return text, parts, ["由 \\(f'\\) 判斷增減。", "由 \\(f''\\) 判斷凹向。", "反曲點必須在圖形上，且凹向在該點改變。"], solution


def gen_basic2(rng, source, original):
    a, b = sp.symbols("a b", real=True)
    if original:
        p, q, left, right = 2, 5, -3, 8
    else:
        p = rng.randint(-2, 3)
        q = p + rng.choice([2, 3, 4])
        left = p - rng.choice([2, 3, 4])
        right = q + rng.choice([2, 3])
    f = 2*X**3 + a*X**2 + b*X + 3
    solved = sp.solve([sp.diff(f, X).subs(X, p), sp.diff(f, X).subs(X, q)], [a, b], dict=True)[0]
    text = "已知 %s 在區間 %s 上為遞減函數，在區間 %s 與 %s 上為遞增函數，求實數 %s 的值。" % (
        math("f(x)=2x^3+ax^2+bx+3"), math(interval_latex(p, q)),
        math(interval_latex(left, p)), math(interval_latex(q, right)), math("a,\\ b"))
    parts = [part("a", "a", lx(solved[a])), part("b", "b", lx(solved[b]))]
    solution = "增減在 \\(x=%s\\) 與 \\(x=%s\\) 改變，所以 \\(f'(%s)=f'(%s)=0\\)。解得 \\(a=%s,\\ b=%s\\)，此時 \\(f'(x)=%s\\)。" % (
        lx(p), lx(q), lx(p), lx(q), lx(solved[a]), lx(solved[b]), sp.latex(sp.factor(sp.diff(f.subs(solved), X))))
    return text, parts, ["遞增與遞減的分界點滿足 \\(f'=0\\)。", "兩個分界點給出兩個方程式。"], solution


def gen_basic3(rng, source, original):
    a, b = sp.symbols("a b", real=True)
    if original:
        px, py, constant = 1, 8, 1
    else:
        px = nonzero(rng, -3, 3)
        py = rng.randint(-6, 9)
        constant = rng.randint(-4, 5)
    f = X**3 + a*X**2 + b*X + constant
    solved = sp.solve([sp.diff(f, X, 2).subs(X, px), f.subs(X, px) - py], [a, b], dict=True)[0]
    constant_text = "" if constant == 0 else ("+" + str(constant) if constant > 0 else str(constant))
    text = "已知點 %s 為三次函數 %s 圖形的反曲點，求實數 %s 的值。" % (
        math(point(px, py)), math("f(x)=x^3+ax^2+bx" + constant_text), math("a,\\ b"))
    parts = [part("a", "a", lx(solved[a])), part("b", "b", lx(solved[b]))]
    solution = "由 \\(f''(%s)=0\\) 與 \\(f(%s)=%s\\)，得 \\(a=%s,\\ b=%s\\)。" % (
        lx(px), lx(px), lx(py), lx(solved[a]), lx(solved[b]))
    return text, parts, ["反曲點處 \\(f''=0\\)。", "反曲點在圖形上。"], solution


# ---------------------------------------------------------------------------
# Concept clarification
# ---------------------------------------------------------------------------

def concept(answer, solution):
    return None, [part("truth", "判斷", answer, "true_false", choices=TRUE_FALSE)], [
        "回想多項式函數的極值、反曲點與導數的關係。",
        "可以找一個具體的多項式函數檢查敘述。",
    ], solution


def gen_tf1(rng, source, original):
    return concept("○", r"多項式函數的二階導函數存在。若 \((1,f(1))\) 是反曲點，凹向在 \(x=1\) 改變，所以 \(f''(1)=0\)。敘述正確。")


def gen_tf2(rng, source, original):
    return concept("○", r"多項式函數處處可微分。若在 \(x=2\) 處有極值，則 \(f'(2)=0\)。敘述正確。")


def gen_tf3(rng, source, original):
    return concept("×", r"例如 \(f(x)=x^3\)，\(f'(0)=0\)，但 \(f\) 在 \(x=0\) 兩側都遞增，沒有極值。導數為 0 不一定有極值。敘述錯誤。")


def gen_tf4(rng, source, original):
    return concept("○", r"多項式函數在閉區間上連續，依極值定理，在閉區間上有最大值也有最小值。敘述正確。")


def gen_tf5(rng, source, original):
    return concept("○", r"若 \(f'(4)=0\) 且 \(f''(4)<0\)，由二階檢定法，\(f\) 在 \(x=4\) 處有極大值。敘述正確。")


# ---------------------------------------------------------------------------
# Optimization
# ---------------------------------------------------------------------------

def gen_ex14(rng, source, original):
    parts = [
        part("height", "(1) 盒子的高度", r"\sqrt{3}x", "expression"),
        part("function", "(2) f(x)", "18(x^3-12x^2+36x)", "function"),
        part("x", "(3) 最大容積時的 x", "2"),
        part("volume", "(3) 最大容積", "576"),
    ]
    solution = (
        r"盒子的高度為 \(\sqrt{3}x\) 公寸，\(0<x<6\)。"
        r"\(f(x)=18x(6-x)^2=18(x^3-12x^2+36x)\)。"
        r"\(f'(x)=54(x-2)(x-6)\)，在 \(x=2\) 時容積最大，最大容積為 \(f(2)=576\) 立方公寸。"
    )
    return None, parts, [r"由 \(30^\circ-60^\circ-90^\circ\) 三角形求高度。", r"底面邊長為 \(12-2x\)。", r"在 \(0<x<6\) 上求容積的最大值。"], solution


def gen_pr15(rng, source, original):
    volume = X * (8 - 2*X) * (5 - 2*X)
    roots = [r for r in real_roots(sp.diff(volume, X)) if 0 < r < sp.Rational(5, 2)]
    best = roots[0]
    parts = [part("x", "截去的正方形邊長", lx(best))]
    solution = r"容積 \(V(x)=x(8-2x)(5-2x)\)，\(0<x<\frac{5}{2}\)。\(V'(x)=0\) 在範圍內的根為 \(x=%s\)，此時容積最大，為 %s。" % (
        lx(best), lx(volume.subs(X, best)))
    return None, parts, ["截去邊長 x 的正方形後，長為 8-2x，寬為 5-2x，高為 x。", "在允許範圍內求容積最大值。"], solution


def gen_ex15(rng, source, original):
    parts = [part("area", "梯形的最大面積", "32")]
    solution = r"梯形面積 \(f(x)=(x+3)(9-x^2)\)，\(0<x<3\)。\(f'(x)=-3(x+3)(x-1)\)，在 \(x=1\) 時面積最大，最大面積為 32。"
    return None, parts, ["設 C 的 x 坐標為 x，寫出上底、下底與高。", "求面積函數在 0<x<3 的最大值。"], solution


def gen_pr16(rng, source, original):
    area = 2*X*(12 - X**2)
    parts = [part("area", "矩形的最大面積", "32")]
    solution = r"矩形面積 \(A(x)=2x(12-x^2)\)，\(0<x<2\sqrt{3}\)。\(A'(x)=24-6x^2\)，在 \(x=2\) 時最大，最大面積為 32。"
    return None, parts, ["設矩形在第一象限的頂點 x 坐標為 x。", "面積為寬乘高，求最大值。"], solution


def gen_ex16(rng, source, original):
    parts = [
        part("function", "(1) f(x)", r"-\frac{1}{32}x^3+\frac{3}{16}x^2", "function"),
        part("rate", "(2) 高度變化率的最大值", r"\frac{3}{8}"),
        part("point", "(2) 此時飛機的坐標", r"(2,\frac{1}{2})", "point_list"),
    ]
    solution = (
        r"\(f(x)=-\frac{1}{32}x^3+\frac{3}{16}x^2\)。"
        r"高度變化率為 \(f'(x)=-\frac{3}{32}x^2+\frac{3}{8}x\)，在 \(x=2\) 最大，最大值為 \(\frac{3}{8}\)，"
        r"此時坐標為 \(\left(2,\frac{1}{2}\right)\)。"
    )
    return None, parts, ["三次函數通過兩點且兩點有水平切線。", r"高度變化率是 \(f'(x)\)，求它的最大值。"], solution


def gen_pr17(rng, source, original):
    parts = [part("function", "f(x)", r"\frac{2}{125}x^3+\frac{3}{25}x^2", "function")]
    solution = r"由 \(f(-5)=1\)、\(f(0)=0\)、\(f'(-5)=0\)、\(f'(0)=0\)，得 \(f(x)=\frac{2}{125}x^3+\frac{3}{25}x^2\)。"
    return None, parts, ["設三次函數。", "兩端點在圖形上且有水平切線，列出四個條件。"], solution


def gen_basic9(rng, source, original):
    if original:
        denominator = 3
        upper = 3
    else:
        denominator = rng.choice([1, 2, 3, 4, 5, 6, 7, 8, 9])
        upper = denominator
    scale = 1 if original else rng.choice([1, 2, 3, 4])
    f = scale * X**2 * (1 - X / sp.Integer(denominator))
    best = sp.Rational(2 * denominator, 3)
    text = (
        "設服用某藥物後，體溫會隨著吸收劑量變化。已知吸收劑量x毫克與體溫變化 %s 度的關係式為\n"
        "%s，其中 %s。\n試問當吸收劑量為多少毫克時，體溫變化最大？"
    ) % (math("f(x)"), math("f(x)=" + sp.latex(f)), math("0\\le x\\le %s" % lx(upper)))
    parts = [part("dose", "吸收劑量", lx(best))]
    solution = r"\(f'(x)=%s\)。在 \(0\le x\le %s\) 上，\(x=%s\) 時體溫變化最大，最大值為 \(f(%s)=%s\)。" % (
        poly(sp.diff(f, X)), lx(upper), lx(best), lx(best), lx(f.subs(X, best)))
    return text, parts, [r"求 \(f'(x)=0\)。", "比較臨界點與端點的函數值。"], solution


def gen_basic10(rng, source, original):
    parts = [
        part("relation", "(1) x與y的關係式", "x^2+y^2=900", "relation"),
        part("range", "(2) x的範圍", "0<x<30", "range"),
        part("function", "(3) f(x)", "k*x*(900-x^2)", "function"),
        part("x", "(4) x", r"10\sqrt{3}"),
        part("y", "(4) y", r"10\sqrt{6}"),
    ]
    solution = (
        r"矩形的對角線是圓的直徑，所以 \(x^2+y^2=30^2=900\)，且 \(0<x<30\)。"
        r"\(f(x)=kx(900-x^2)\)。\(f'(x)=k(900-3x^2)\)，在 \(x=10\sqrt{3}\) 時強度最大，此時 \(y=10\sqrt{6}\)。"
    )
    return None, parts, ["矩形對角線等於圓的直徑 30。", "把 y² 用 x 表示，寫出強度函數。", "求導數為 0 的正根。"], solution


def gen_adv14(rng, source, original):
    if original:
        radius, power = 1, 4
    else:
        radius = rng.choice([1, 2, 3, 4, 5])
        power = rng.choice([2, 3, 4, 5, 6])
    velocity = (radius - X) * X**power
    best = sp.Rational(power * radius, power + 1)
    text = (
        "咳嗽是利用氣管收縮所產生的壓力差，加速氣體流動，進而將氣管中的氣體或異物排出體外。"
        "假設原來氣管的半徑為 %s 單位，當氣管收縮後的半徑為x單位時，氣體流動的速度 %s 可用函數\n"
        "%s\n表示，其中c是一個固定的正數。\n當氣管收縮後的半徑x為多少單位時，氣體流動的速度最大？"
    ) % (math(lx(radius)), math("V(x)"), math("V(x)=c(%s-x)x^%d" % (lx(radius), power) if radius != 1 else "V(x)=c(1-x)x^%d" % power))
    parts = [part("x", "半徑 x", lx(best))]
    solution = r"\(V(x)=c(%s)\)，\(V'(x)=c %s(%s-%sx)\)。在 \(0<x<%s\) 中，\(x=%s\) 時速度最大。" % (
        lx(sp.expand(velocity)), lx(X**(power-1)), lx(power * radius), lx(power + 1), lx(radius), lx(best))
    return text, parts, ["展開速度函數並求導。", "在允許的半徑範圍內判斷最大值。"], solution


def gen_adv15(rng, source, original):
    parts = [
        part("area", "△ABC面積的最大值", "8"),
        part("point", "此時P點的坐標", "(2,4)", "point_list"),
    ]
    solution = (
        r"設 \(P(t,t^2)\)，\(0<t<3\)。切線為 \(y-t^2=2t(x-t)\)，與 x 軸交於 \(x=\frac{t}{2}\)，"
        r"與 \(x=3\) 交於縱坐標 \(6t-t^2\)。面積 \(A(t)=\frac{1}{2}\left(3-\frac{t}{2}\right)(6t-t^2)\)。"
        r"\(A'(t)=0\) 得 \(t=2\)，最大面積為 8，此時 \(P(2,4)\)。"
    )
    return None, parts, ["寫出 P 點的切線。", "求切線與 x 軸、直線 x=3 的交點。", "寫出三角形面積並求最大值。"], solution


def gen_adv16(rng, source, original):
    parts = [
        part("a", "(1) a", "4"),
        part("b", "(1) b", "1"),
        part("range", "(2) x的範圍", "0<x<6", "range"),
        part("function", "(3) f(x)", r"\frac{1}{3}x(144-4x^2)", "function"),
        part("x", "(4) x", r"2\sqrt{3}"),
    ]
    solution = (
        r"每個等腰三角形由正方形中心延伸到邊，側面三角形由頂點到底邊中點的斜高等於 6。"
        r"底面正方形邊長為 y，底面中心到底邊中點的距離為 \(\frac{y}{2}\)，所以 \(x^2+\left(\frac{y}{2}\right)^2=6^2\)，"
        r"即 \(4x^2+y^2=144\)，\(a=4,\ b=1\)。由 \(y>0\)、\(x>0\) 得 \(0<x<6\)。"
        r"\(f(x)=\frac{1}{3}y^2x=\frac{1}{3}x(144-4x^2)\)。\(f'(x)=48-4x^2\)，在 \(x=2\sqrt{3}\) 時體積最大。"
    )
    return None, parts, ["側面三角形的斜高等於正方形邊長的一半。", "用勾股定理寫出 x 與 y 的關係。", "體積為底面積與高乘積的三分之一。"], solution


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


TEXTBOOK_SOLUTION_KEYS = {"ex%d" % n for n in range(1, 17)}


def _build(source, seed=0):
    order = int(source["source_order"])
    key = KEYS[order]
    seed = int(seed or 0)
    original = seed == 0 or key in FIXED_KEYS
    rng = rng_for(seed, key)
    text, parts, hints, solution = GENERATORS[key](rng, source, original)
    if original or text is None:
        text = str(source.get("problem_text") or "")
        # Original Word sign tables were flattened cell-by-cell. Use the exact
        # generated derivatives/points/intervals instead of an ambiguous cell list.
        # The verified original source remains immutable.
        if key in TEXTBOOK_SOLUTION_KEYS - {"ex6", "ex7", "ex8"} and source.get("detailed_solution"):
            imported = re.sub(r"[ \t]*\t[ \t]*", " ", str(source["detailed_solution"]).strip())
            solution = imported + "\n\n參考答案：\n" + solution
    else:
        text = clean_variant_text(text)
    solution = solution.replace("\t", " ")
    hints = list(hints)[:3]
    while len(hints) < 3:
        hints.append("完成後檢查答案是否符合題目的條件與所問的範圍。")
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
            "徒手作圖題保留教材原題；作圖不自動評分，可判分的極值點、反曲點與區間照常判分。" if key in DRAWING_KEYS
            else "題面依附教材原圖，保留原題與原圖。" if key in FIXED_FIGURE_KEYS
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
        "drawing_question": key in DRAWING_KEYS,
        "drawing_graded": False if key in DRAWING_KEYS else None,
        "source_contract_version": CONTRACT_VERSION,
        "handwriting": {
            "enabled": True,
            "fields": [item["key"] for item in parts if item.get("handwriting")],
        },
    }
    if key in DRAWING_KEYS:
        question["answer_instruction"] = "作圖部分請在手寫區完成，並查看參考解法自行比對；作圖不自動評分。下方欄位只批改可判分的極值點、反曲點與區間。沒有的點請填「沒有」。"
    if key.startswith("tf"):
        question["answer_instruction"] = "敘述正確請選「○」，錯誤請選「×」。"
    if any(item["checker"] == "multi_choice" for item in parts):
        question["answer_instruction"] = "請選出所有正確的選項。"
    if any(item["checker"] == "number_list" for item in parts):
        question.setdefault("answer_instruction", "若有多個值，請全部寫出，並以逗號或「或」隔開；沒有時請填「沒有」。")
    if any(item["checker"] in {"interval", "monotone_interval"} for item in parts) and key not in DRAWING_KEYS:
        question.setdefault("answer_instruction", "區間可用區間符號或聯集表示；沒有時請填「沒有」。")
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
