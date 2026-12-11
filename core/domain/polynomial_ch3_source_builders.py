# -*- coding: utf-8 -*-
"""Generic source-text routing for B1 §3-3 factoring / rational ops.

No per-example_id branches. Callers inject source_problem_text via constraints.
"""
from __future__ import annotations

import random
import re
from fractions import Fraction
from typing import Any

from core.domain import polynomial_domain as pd
from core.gencode.coordinate_math_formatter import inline_math


def _src(rng: random.Random) -> str:
    return pd._constraint_source_text(rng)


def _compact(src: str) -> str:
    return pd._compact_src(src)


def _part_count(src: str) -> int:
    compact = _compact(src).replace("（", "(").replace("）", ")")
    n = 0
    for i in range(1, 6):
        if f"({i})" in compact:
            n = i
    return n


def _wants_choice(src: str, rng: random.Random) -> bool:
    compact = _compact(src).replace("（", "(").replace("）", ")")
    return "(A)" in compact or bool(getattr(rng, "_prefer_choice", False))


def _is_prime(n: int) -> bool:
    n = abs(int(n))
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    d = 3
    while d * d <= n:
        if n % d == 0:
            return False
        d += 2
    return True


def _lin(a: int, b: int) -> dict[int, Fraction]:
    return pd._trim({1: Fraction(a), 0: Fraction(b)})


def _lin_tex(a: int, b: int) -> str:
    return pd.poly_plain(_lin(a, b))


def _pm_root_tex(neg_b: int, disc: int, den: int) -> str:
    return rf"x=\frac{{{neg_b}\pm \sqrt{{{disc}}}}}{{{den}}}"


def _distinct_ints(rng: random.Random, n: int, pool: list[int]) -> list[int]:
    out: list[int] = []
    choices = list(pool)
    rng.shuffle(choices)
    for v in choices:
        if v not in out:
            out.append(v)
        if len(out) >= n:
            break
    while len(out) < n:
        v = int(rng.choice(pool))
        if v not in out:
            out.append(v)
    return out[:n]


# ---------------------------------------------------------------------------
# Factoring
# ---------------------------------------------------------------------------

def _factoring_mode(src: str) -> str:
    if not str(src or "").strip():
        return "default"
    compact = _compact(src)
    if "質數" in src:
        return "prime_value"
    if "長方體" in src and "體積" in src:
        return "cuboid_volume"
    if "長方形" in src and ("y" in compact or "{{y}" in src) and ("周長" in src or "面積" in src):
        return "rect_diff_squares_perim"
    if ("正方形" in src or "長方形" in src) and ("周長" in src or "面積" in src):
        return "area_side_perimeter"
    if "十字" in src or ("a+b+c" in compact and "因式" in src):
        return "cross_param_sum"
    if "何者" in src and "因式" in src:
        return "which_factor"
    n = _part_count(src)
    if n >= 2:
        if "乘法公式" in src:
            if any(tok in compact for tok in ("x^3", "a^3", "x^{3", "a^{3", "x^4")):
                return "formula_cubes_multi"
            if n == 2 and "x^2-" in compact and (
                ")^2-" in compact or "(a+" in compact or "a+b" in compact
            ):
                return "diff_squares_two"
            return "formula_squares_multi"
        return "group_multi"
    if "乘法公式" in src:
        return "formula_single"
    return "single_factor"


def _bundle_parts(
    question: str,
    parts: dict[str, str],
    *,
    extra: dict[str, Any] | None = None,
    distractors: list[str] | None = None,
    explanation: list[str] | None = None,
) -> dict[str, Any]:
    canonical = parts["part_1"] if len(parts) == 1 else "；".join(parts.values())
    value: Any = parts["part_1"] if len(parts) == 1 else parts
    return {
        "givens": {"question_text": question, **(extra or {})},
        "answer": pd._answer_bundle(canonical, parts=parts, value=value),
        "distractors": list(distractors or []),
        "explanation_steps": explanation or ["依因式分解或分式運算化簡。"],
    }


def _build_single_factor(rng: random.Random) -> dict[str, Any]:
    roots = _distinct_ints(rng, rng.choice([2, 2, 3]), [-4, -3, -2, -1, 1, 2, 3, 4])
    lead = int(rng.choice([1, 1, 1, 2, -1]))
    f: dict[int, Fraction] = {0: Fraction(1)}
    for r in roots:
        f = pd._poly_mul(f, {1: Fraction(1), 0: Fraction(-r)})
    f = pd._poly_scalar_mul(f, Fraction(lead))
    factored = pd._factorization_plain(lead, roots)
    question = f"試將多項式${pd.poly_latex(f, name=None)}$因式分解。"
    return _bundle_parts(
        question,
        {"part_1": factored},
        extra={"f": {str(k): pd._frac_plain(v) for k, v in f.items()}, "roots": roots, "lead": lead},
        explanation=["展開因式分解後必須回到原多項式。"],
    )


def _source_factoring_parts(src: str, count: int) -> list[str]:
    """Read each source subproblem separately instead of reusing the first formula."""
    items = [_compact(item) for item in re.findall(r"\$([^$]+)\$", src)]
    return (items + [""] * count)[:count]


def _factoring_multi_payload(
    prompt: str, items: list[tuple[str, str]], *, explanation: list[str]
) -> dict[str, Any]:
    question = prompt + "　".join(f"({i})${expr}$" for i, (expr, _) in enumerate(items, 1))
    parts = {f"part_{i}": answer for i, (_, answer) in enumerate(items, 1)}
    return _bundle_parts(question, parts, extra={"n_parts": len(items)}, explanation=explanation)


def _coefficient_label(n: int, term: str) -> str:
    return term if n == 1 else f"{n}{term}"


def _build_group_multi(rng: random.Random, n_parts: int, src: str = "") -> dict[str, Any]:
    n_parts = max(2, min(n_parts, 3))
    items = []
    for expr in _source_factoring_parts(src, n_parts):
        if expr.startswith("(") or re.match(r"^\d+\(x[+-]", expr):
            # Repeated binomial as a common factor, before expansion.
            u = int(rng.choice([-3, -2, -1, 1, 2, 3]))
            k = int(rng.choice([2, 3, 4, 5]))
            t = pd._linear_factor_plain(u)
            t_minus_k = pd._linear_factor_plain(u + k)
            square = rf"\left({t}\right)^2"
            common = rf"\left({t}\right)"
            if expr.startswith("("):
                items.append((f"{square}-{k}{common}", f"({t})({t_minus_k})"))
            else:
                neg_factor = _lin_tex(-1, u + k)
                items.append((f"{k}{common}-{square}", f"({t})({neg_factor})"))
        elif re.match(r"^\d+x\^3", expr):
            # Group a nonmonic four-term cubic into (mx-n)(m²x²+n²).
            m, n = rng.choice([(2, 1), (3, 1), (3, 2), (4, 1), (4, 3)])
            f = pd._poly_mul(_lin(m, -n), {2: Fraction(m * m), 0: Fraction(n * n)})
            items.append((pd.poly_latex(f, name=None), f"({m}x-{n})({m * m}x^2+{n * n})"))
        else:
            sign = -1 if expr.startswith("x^3-") else 1
            p = sign * int(rng.choice([1, 2, 3]))
            c = int(rng.choice([1, 2, 3, 5]))
            f = pd._poly_mul(_lin(1, p), {2: Fraction(1), 0: Fraction(c)})
            items.append((pd.poly_latex(f, name=None), f"({_lin_tex(1, p)})(x^2+{c})"))
    return _factoring_multi_payload(
        "因式分解下列多項式：", items,
        explanation=["若兩項有相同的括號，先把該括號提出；四項式可分成兩組，找出共同因式。"],
    )


def _build_diff_squares_two(rng: random.Random, src: str) -> dict[str, Any]:
    """Two independent difference-of-squares items: x^2-k^2 and (linear)^2-m^2."""
    compact = _compact(src)
    k, m = _distinct_ints(rng, 2, [2, 3, 4, 5, 6])
    inner = "a+b" if "a+b" in compact else f"a+{int(rng.choice([1, 2, 3]))}"
    p1_exp = pd.poly_latex({2: Fraction(1), 0: Fraction(-(k * k))}, name=None)
    p1_ans = f"(x-{k})(x+{k})"
    p2_exp = rf"{{\left( {inner} \right)}}^{{2}}-{m * m}"
    if inner == "a+b":
        p2_ans = f"(a+b-{m})(a+b+{m})"
    else:
        shift = int(inner.removeprefix("a+"))
        left = _lin_tex(1, shift - m).replace("x", "a")
        right = _lin_tex(1, shift + m).replace("x", "a")
        p2_ans = f"({left})({right})" if left != "a" else f"a({right})"
    question = (
        "利用乘法公式因式分解下列各式："
        f"(1)${p1_exp}$ (2)${p2_exp}$"
    )
    return _bundle_parts(
        question,
        {"part_1": p1_ans, "part_2": p2_ans},
        extra={"k": k, "m": m, "inner": inner, "n_parts": 2},
        explanation=[
            "平方差：u^2-k^2=(u-k)(u+k)。",
            "兩小題各自因式分解，答案由常數 k、m 推導。",
        ],
    )


def _build_formula_squares_multi(rng: random.Random, n_parts: int, src: str = "") -> dict[str, Any]:
    n_parts = max(2, min(n_parts, 3))
    items = []
    for expr in _source_factoring_parts(src, n_parts):
        if "a^2" in expr and "b^2" in expr:
            a = int(rng.choice([2, 3, 4]))
            b = int(rng.choice([1, 2, 3]))
            a_term, b_term = _coefficient_label(a, "a"), _coefficient_label(b, "b")
            exp = f"{a*a}a^2+{2*a*b}ab+{_coefficient_label(b*b, 'b^2')}"
            items.append((exp, f"({a_term}+{b_term})^2"))
        elif re.fullmatch(r"\d+x\^2-\d+", expr):
            k = int(rng.choice([3, 4, 5]))
            r = int(rng.choice([2, 3, 4]))
            exp = pd.poly_latex({2: Fraction(k), 0: Fraction(-k * r * r)}, name=None)
            items.append((exp, f"{k}(x-{r})(x+{r})"))
        else:
            nonmonic = bool(re.match(r"^\d+x\^2", expr))
            a = int(rng.choice([2, 3, 4, 5])) if nonmonic else 1
            b = int(rng.choice([1, 2, 3, 4]))
            if re.match(r"^\d*x\^2-", expr):
                b = -b
            coeffs = {2: Fraction(a*a), 1: Fraction(2*a*b), 0: Fraction(b*b)}
            items.append((pd.poly_latex(coeffs, name=None), f"({_lin_tex(a, b)})^2"))
    return _factoring_multi_payload(
        "利用乘法公式因式分解下列各式：", items,
        explanation=["三項式先檢查首末項是否為平方，及中間項是否為兩底數乘積的兩倍；兩平方相減則用平方差。"],
    )


def _square_term(term: str) -> str:
    if term.isdigit():
        return str(int(term) ** 2)
    match = re.fullmatch(r"(\d*)([abx])", term)
    if match:
        coefficient = int(match.group(1) or "1")
        return _coefficient_label(coefficient ** 2, f"{match.group(2)}^2")
    return f"({term})^2"


def _product_term(u: str, v: str) -> str:
    left = re.fullmatch(r"(\d*)([ax])", u)
    right = re.fullmatch(r"(\d*)(b?)", v)
    if left and right:
        a = int(left.group(1) or "1")
        b = int(right.group(1) or "1")
        return _coefficient_label(a * b, left.group(2) + right.group(2))
    return f"({u})({v})"


def _cube_sum(u: str, v: str) -> str:
    return f"({u}+{v})({_square_term(u)}-{_product_term(u, v)}+{_square_term(v)})"


def _cube_diff(u: str, v: str) -> str:
    return f"({u}-{v})({_square_term(u)}+{_product_term(u, v)}+{_square_term(v)})"


def _build_formula_cubes_multi(rng: random.Random, n_parts: int, src: str = "") -> dict[str, Any]:
    n_parts = max(2, min(n_parts, 3))
    items = []
    for expr in _source_factoring_parts(src, n_parts):
        if "x^4" in expr:
            k = int(rng.choice([2, 3, 4]))
            exp = pd.poly_latex({4: Fraction(1), 0: Fraction(-(k**4))}, name=None)
            items.append((exp, f"(x-{k})(x+{k})(x^2+{k*k})"))
            continue
        left = re.match(r"^\d*", expr).group()
        right = int(rng.choice([1, 2, 3, 4, 5]))
        a = int(rng.choice([2, 3, 4, 5])) if left else 1
        # Preserve whether the source is a sum or difference and bivariate.
        sign = "-" if "^3-" in expr else "+"
        if "b^3" in expr:
            u, v = _coefficient_label(a, "a"), _coefficient_label(right, "b")
            exp = f"{_coefficient_label(a**3, 'a^3')}{sign}{_coefficient_label(right**3, 'b^3')}"
        else:
            u, v = _coefficient_label(a, "x"), str(right)
            exp = f"{_coefficient_label(a**3, 'x^3')}{sign}{right**3}"
        items.append((exp, _cube_diff(u, v) if sign == "-" else _cube_sum(u, v)))
    return _factoring_multi_payload(
        "利用乘法公式因式分解下列各式：", items,
        explanation=["立方和、差先找出兩個底數，再套用乘法公式；四次方之差可先用平方差並繼續分解。"],
    )


def _build_cross_param_sum(rng: random.Random) -> dict[str, Any]:
    a = int(rng.choice([2, 3, 4]))
    # If the other root -r/a were an integer, c could describe either root.
    r = int(rng.choice([value for value in (-3, -2, -1, 1, 2, 3) if value % a]))
    s = int(rng.choice([-3, -2, -1, 1, 2, 3]))
    # (a x + r)(x + s) = a x^2 + (a s + r) x + r s
    poly = pd._poly_mul(_lin(a, r), _lin(1, s))
    total = a + r + s
    question = (
        f"利用十字交乘法因式分解${pd.poly_latex(poly, name=None)}$，"
        f"若它可寫成 $(ax+b)(x+c)$，其中 $a,b,c$ 為整數，求 $a+b+c$。"
    )
    return pd._scalar_bundle(
        question,
        str(total),
        extra_givens={"a": a, "b": r, "c": s, "sum": total},
        explanation=["由十字交乘法讀出一次因式係數後相加。"],
    )


def _build_prime_value(rng: random.Random, src: str) -> dict[str, Any]:
    k = int(rng.choice([2, 3, 4, 5]))
    x_true = k + 1
    lead = int(rng.choice([2, 3, 4, 8]))
    const = int(rng.choice([-1, 1, 3, 5, 7, 11, 13, 17, 19]))
    p_val = lead * x_true + const
    tries = 0
    while (not _is_prime(p_val)) or p_val <= 1:
        const = int(rng.choice([1, 3, 5, 7, 11, 13, 17, 19, 23]))
        p_val = lead * x_true + const
        tries += 1
        if tries > 20:
            const = 1
            p_val = lead * x_true + const
            if not _is_prime(p_val):
                x_true = 2
                k = 1
                p_val = 5
                lead = 2
                const = 1
            break
    poly = pd._poly_mul(_lin(lead, const), _lin(1, -k))
    question = (
        f"已知$P={pd.poly_plain(poly)}$是質數，{inline_math('x')}為正整數，"
    )
    if _part_count(src) >= 2:
        question += f"試求：(1) {inline_math('x')}之值。(2) 此質數{inline_math('P')}。"
        parts = {"part_1": str(x_true), "part_2": str(p_val)}
        return _bundle_parts(
            question, parts, extra={"x": x_true, "P": p_val, "excluded_composite": True},
            explanation=["先把多項式分解；正質數的兩個正整數因式中，有一個必須等於 1。"],
        )
    question = f"若{inline_math('x')}為正整數，且$P={pd.poly_plain(poly)}$是質數，試求此質數。"
    return pd._scalar_bundle(
        question, str(p_val), extra_givens={"x": x_true, "P": p_val},
        explanation=["先把多項式分解；正質數的兩個正整數因式中，有一個必須等於 1。"],
    )


def _is_perfect_square(n: int) -> bool:
    if n < 0:
        return False
    root = int(n ** 0.5)
    return root * root == n


def _expr_ax_plus_b(a: int, b: int) -> str:
    return pd.poly_plain({1: Fraction(a), 0: Fraction(b)})


def _build_rect_diff_squares_perim(rng: random.Random) -> dict[str, Any]:
    """Rectangle area (kx+m)^2-y^2 → sides kx+m±y → perimeter 4kx+4m."""
    k = int(rng.choice([2, 3, 4]))
    m = int(rng.choice([-2, -1, 1, 2, 3]))
    peri = _expr_ax_plus_b(4 * k, 4 * m)
    area_x = {2: Fraction(k * k), 1: Fraction(2 * k * m), 0: Fraction(m * m)}
    area_tex = pd.poly_plain(area_x) + "-y^{2}"
    length = f"({_expr_ax_plus_b(k, m)}-y)"
    width = f"({_expr_ax_plus_b(k, m)}+y)"
    candidates = [
        _expr_ax_plus_b(2 * k, 2 * m),
        _expr_ax_plus_b(4 * k, -4 * m),
        _expr_ax_plus_b(2 * k, 4 * m),
        _expr_ax_plus_b(4 * k, 2 * m),
        _expr_ax_plus_b(6, 4),
        _expr_ax_plus_b(12, -4),
    ]
    distractors: list[str] = []
    for item in candidates:
        if item == peri or item in distractors:
            continue
        distractors.append(item)
        if len(distractors) >= 3:
            break
    extra_n = 1
    while len(distractors) < 3:
        cand = _expr_ax_plus_b(4 * k + extra_n, 4 * m)
        if cand != peri and cand not in distractors:
            distractors.append(cand)
        extra_n += 1
    question = (
        f"已知一長方形的面積為${area_tex}$平方單位，"
        f"若其長、寬均為$x$、$y$的一次式且$x$、$y$項的係數均為整數，"
        f"且${_expr_ax_plus_b(k, m)}>|y|$，則此長方形的周長為？"
    )
    return pd._scalar_bundle(
        question,
        peri,
        distractors=distractors,
        extra_givens={
            "k": k,
            "m": m,
            "length": length,
            "width": width,
            "perimeter": peri,
            "area": area_tex,
        },
        explanation=[
            "先寫成完全平方減 y^2，再用平方差得兩邊長。",
            "將兩個正邊長相加，再乘 2 得到周長。",
        ],
    )


def _build_area_side_perimeter(rng: random.Random) -> dict[str, Any]:
    p = int(rng.choice([2, 3, 4]))
    q = int(rng.choice([-5, -3, -2, 1, 2]))
    r = int(rng.choice([2, 3]))
    s = int(rng.choice([-5, -4, -1, 1]))
    area = pd._poly_mul(_lin(p, q), _lin(r, s))
    side = f"({_lin_tex(p, q)})" if abs(p) >= abs(r) else f"({_lin_tex(r, s)})"
    peri = f"4{side}"
    question = (
        f"已知一正方形的邊長為正整數，其面積為${pd.poly_latex(area, name=None)}$平方公分，"
        f"且邊長可寫成{inline_math('x')}的一次式，試求此正方形的周長。"
    )
    return pd._scalar_bundle(question, peri, extra_givens={"side": side, "perimeter": peri})


def _build_cuboid_volume(rng: random.Random) -> dict[str, Any]:
    e1, e2, e3 = _distinct_ints(rng, 3, [-4, -3, -2, 2, 3, 4, 5])
    a = _lin(1, -e1)
    b = _lin(1, -e2)
    c = _lin(2, e3) if abs(e3) <= 5 else _lin(1, -e3)
    lower_bound = max(Fraction(e1), Fraction(e2), Fraction(-e3, 2))
    lower_tex = (str(lower_bound.numerator) if lower_bound.denominator == 1 else
                 rf"\frac{{{lower_bound.numerator}}}{{{lower_bound.denominator}}}")
    face_ab = pd._poly_mul(a, b)
    face_bc = pd._poly_mul(b, c)
    face_ca = pd._poly_mul(c, a)
    vol = f"({pd.poly_plain(a)})({pd.poly_plain(b)})({pd.poly_plain(c)})"
    question = (
        f"長方體相鄰三面面積分別為${pd.poly_latex(face_ab, name=None)}$、"
        f"${pd.poly_latex(face_bc, name=None)}$、${pd.poly_latex(face_ca, name=None)}$"
        f"平方單位。已知$x>{lower_tex}$，求此長方體的體積。"
    )
    return pd._scalar_bundle(
        question,
        vol,
        extra_givens={"volume": vol},
        explanation=["相鄰三面分別為兩邊長之積，體積為三邊長之積。"],
    )


def _build_which_factor(rng: random.Random) -> dict[str, Any]:
    """Substitution factoring: [u(x)]^2-(p+q)u(x)+pq, then pick one linear factor of u-p."""
    r = int(rng.choice([-4, -3, -2, 2, 3, 4]))
    s = int(rng.choice([-5, -4, -1, 1, 5, 6]))
    while s in {r, -r}:
        s = int(rng.choice([-6, -5, -1, 1, 5, 6]))
    a = r + s
    p = -r * s
    q = int(rng.choice([2, 5, 7, 11, 13, 15]))
    for step in range(80):
        if q not in {p, -p} and not _is_perfect_square(a * a + 4 * q):
            break
        q = abs(q) + step + 1
    coef = p + q
    const = p * q
    u_plain = pd.poly_plain({2: Fraction(1), 1: Fraction(-a), 0: Fraction(0)})
    u_tex = rf"\left( {u_plain} \right)"
    sign_mid = "-" if coef >= 0 else "+"
    const_sign = "+" if const >= 0 else "-"
    question = (
        f"下列何者為多項式${u_tex}^{{2}}{sign_mid}{abs(coef)}{u_tex}"
        f"{const_sign}{abs(const)}$之因式？"
    )
    true = pd._linear_factor_plain(r)
    also_factor = pd._linear_factor_plain(s)
    forbidden = {true, also_factor}
    pool = [
        pd._linear_factor_plain(-r),
        pd._linear_factor_plain(-s),
        pd._linear_factor_plain(r + 1 if r + 1 not in {r, s} else r + 2),
        pd._linear_factor_plain(r - 1 if r - 1 not in {r, s} else r - 2),
        pd._linear_factor_plain(s + 2 if s + 2 not in {r, s} else s - 2),
        "x",
    ]
    distractors: list[str] = []
    for item in pool:
        if item in forbidden or item in distractors:
            continue
        distractors.append(item)
        if len(distractors) >= 3:
            break
    delta = 3
    while len(distractors) < 3:
        cand = pd._linear_factor_plain(r + delta)
        if cand not in forbidden and cand not in distractors:
            distractors.append(cand)
        delta = -delta if delta > 0 else -delta + 1
    return pd._scalar_bundle(
        question,
        true,
        distractors=distractors[:3],
        extra_givens={
            "u": u_plain,
            "u_shift": a,
            "p": p,
            "q": q,
            "correct_root": r,
            "pair_root": s,
            "also_factor": also_factor,
        },
        explanation=[
            "先令 u 為內層二次式，分解 u^2-(p+q)u+pq。",
            "代回後再分解其中一個二次因式，得到真正的一次因式。",
        ],
    )


def _ensure_choice_distractors(built: dict[str, Any], rng: random.Random, src: str) -> dict[str, Any]:
    if not _wants_choice(src, rng):
        return built
    ans = str((built.get("answer") or {}).get("value") or "").strip()
    uniq: list[str] = []
    for item in list(built.get("distractors") or []):
        text = str(item).strip()
        if text and text != ans and text not in uniq:
            uniq.append(text)
    extras = [
        "x",
        "x-1",
        "x+1",
        "x-2",
        "x+2",
        "2x+1",
        "x^2-1",
        f"{ans}+1" if ans else "x+3",
    ]
    for item in extras:
        if item == ans or item in uniq or not item:
            continue
        uniq.append(item)
        if len(uniq) >= 3:
            break
    n = 3
    while len(uniq) < 3:
        cand = f"x-{n}"
        if cand != ans and cand not in uniq:
            uniq.append(cand)
        n += 1
    built["distractors"] = uniq[:3]
    return built


def build_polynomial_factoring_from_source(rng: random.Random) -> dict[str, Any]:
    src = _src(rng)
    mode = _factoring_mode(src)
    n = _part_count(src)
    if mode == "prime_value":
        built = _build_prime_value(rng, src)
    elif mode == "cuboid_volume":
        built = _build_cuboid_volume(rng)
    elif mode == "rect_diff_squares_perim":
        built = _build_rect_diff_squares_perim(rng)
    elif mode == "area_side_perimeter":
        built = _build_area_side_perimeter(rng)
    elif mode == "cross_param_sum":
        built = _build_cross_param_sum(rng)
        if _wants_choice(src, rng):
            ans = str(built["answer"]["value"])
            built["distractors"] = pd._numeric_distractors(rng, ans)
    elif mode == "which_factor":
        built = _build_which_factor(rng)
    elif mode == "diff_squares_two":
        built = _build_diff_squares_two(rng, src)
    elif mode == "formula_cubes_multi":
        built = _build_formula_cubes_multi(rng, n or 2, src)
    elif mode == "formula_squares_multi":
        built = _build_formula_squares_multi(rng, n or 2, src)
    elif mode == "group_multi":
        built = _build_group_multi(rng, n or 2, src)
    else:
        built = _build_single_factor(rng)
    return _ensure_choice_distractors(built, rng, src)


# ---------------------------------------------------------------------------
# Rational expressions
# ---------------------------------------------------------------------------

_ARITH_LABEL_RE = re.compile(r"\$[^$]*\$|[（(]\s*([1-9])\s*[）)]")
_ARITH_FRAC_RE = re.compile(r"\\(?:dfrac|tfrac|frac)\s*\{")


def _arith_source_parts(src: str) -> list[str]:
    # Parenthesized integers inside inline math are not subpart labels.
    labels = [m for m in _ARITH_LABEL_RE.finditer(src) if m.group(1)]
    if len(labels) < 2:
        return [src]
    return [
        src[m.end():labels[i + 1].start() if i + 1 < len(labels) else len(src)]
        for i, m in enumerate(labels)
    ]


def _arith_fraction_fields(src: str) -> list[tuple[str, int, int]]:
    def read_group(at: int) -> tuple[str, int] | None:
        while at < len(src) and src[at].isspace():
            at += 1
        if at >= len(src) or src[at] != "{":
            return None
        depth = 1
        for end in range(at + 1, len(src)):
            depth += (src[end] == "{") - (src[end] == "}")
            if not depth:
                return src[at + 1:end], end + 1
        return None

    fields = []
    for match in _ARITH_FRAC_RE.finditer(src):
        if fields and match.start() < fields[-1][2]:
            continue
        numerator = read_group(match.end() - 1)
        denominator = read_group(numerator[1]) if numerator else None
        if denominator:
            fields.append((denominator[0], match.start(), denominator[1]))
    return fields


def _arith_source_operation(src: str) -> tuple[str, str]:
    fields = _arith_fraction_fields(src)
    if len(fields) >= 2:
        first, second = fields[:2]
        operator = src[first[2]:second[1]]
        if r"\times" in operator or "×" in operator or r"\cdot" in operator:
            return "multiply", ""
        if r"\div" in operator or "÷" in operator:
            return "divide", ""
        same = _compact(first[0]) == _compact(second[0])
        return ("same" if same else "different"), "-" if re.search(r"[-−－]", operator) else "+"
    if r"\times" in src or "×" in src:
        return "multiply", ""
    if r"\div" in src or "÷" in src:
        return "divide", ""
    return "different", "+"


def _frac_tex(num: dict[int, Fraction], den: dict[int, Fraction]) -> str:
    return rf"\dfrac{{{pd.poly_plain(num)}}}{{{pd.poly_plain(den)}}}"


def _build_multiply_rational(rng: random.Random) -> tuple[str, str, dict[str, Any]]:
    a, b, c, d = _distinct_ints(rng, 4, [-4, -3, -2, -1, 1, 2, 3, 4, 5, 6])
    n1 = pd._poly_mul(_lin(1, -a), _lin(1, -b))
    d1 = pd._poly_mul(_lin(1, -c), _lin(1, -d))
    n2 = _lin(1, -d)
    d2 = _lin(1, -a)
    ans = pd._rational_plain(_lin(1, -b), _lin(1, -c))
    tex = rf"{_frac_tex(n1, d1)}\times{_frac_tex(n2, d2)}"
    return tex, ans, {"excluded": [a, c, d]}


def _build_divide_rational(rng: random.Random) -> tuple[str, str, dict[str, Any]]:
    a, b, c, d, e = _distinct_ints(rng, 5, [-5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6])
    n1 = pd._poly_mul(_lin(1, -a), _lin(1, -b))
    d1 = pd._poly_mul(_lin(1, -c), _lin(1, -d))
    n2 = _lin(1, -a)
    d2 = _lin(1, -e)
    ans = pd._rational_plain(
        pd._poly_mul(_lin(1, -b), d2),
        pd._poly_mul(_lin(1, -c), _lin(1, -d)),
    )
    tex = rf"{_frac_tex(n1, d1)}\div{_frac_tex(n2, d2)}"
    return tex, ans, {"excluded": sorted({a, c, d, e})}


def _arith_signed_rhs(tex: str, negative: bool) -> str:
    return rf"\left({tex}\right)" if negative else tex


def _build_addsub_same(rng: random.Random, sign: str) -> tuple[str, str, dict[str, Any]]:
    p = int(rng.choice([-3, -2, -1, 1, 2, 3]))
    r = int(rng.choice([-4, -2, 1, 3, 5]))
    s = int(rng.choice([-5, -3, 2, 4, 6]))
    num = _lin(1, r + (s if sign == "+" else -s))
    den = _lin(1, -p)
    ans = "1" if num == den else pd._rational_plain(num, den)
    rhs = _arith_signed_rhs(_frac_tex({0: Fraction(s)}, den), s < 0)
    tex = f"{_frac_tex(_lin(1, r), den)} {sign} {rhs}"
    return tex, ans, {"excluded": [p]}


def _build_addsub_diff(rng: random.Random, sign: str) -> tuple[str, str, dict[str, Any]]:
    p, q = _distinct_ints(rng, 2, [-4, -3, -2, 1, 2, 3, 4])
    n1, n2 = _lin(1, 1), {0: Fraction(2)}
    den1, den2 = _lin(1, -p), _lin(1, -q)
    signed_n2 = {0: Fraction(2 if sign == "+" else -2)}
    num = pd._poly_add(pd._poly_mul(n1, den2), pd._poly_mul(signed_n2, den1))
    den = pd._poly_mul(den1, den2)
    tex = f"{_frac_tex(n1, den1)} {sign} {_frac_tex(n2, den2)}"
    return tex, pd._rational_plain(num, den), {"excluded": sorted({p, q})}


_ARITH_STEPS = {
    "multiply": "先將分子與分母因式分解，再把相同的因式約掉。",
    "divide": "先把第二個分式取倒數，改成乘法，再因式分解與約分。原來的除數也不能等於 0。",
    "same": "分母相同，先保留分母，再將分子依加號或減號合併。最後檢查能不能約分。",
    "different": "先找公分母，分子和分母同乘缺少的因式。通分後，再依加號或減號合併分子。",
}


def _arith_is_coefficient_identity(source: str) -> bool:
    asks_for_coefficients = re.search(r"(?:試求|求)\$?a\$?[、，,與和及]\$?b\$?", _compact(source))
    has_affine_rhs_numerator = re.search(
        r"[=＝]\s*\\(?:dfrac|tfrac|frac)\s*\{\s*a\s*x\s*\+\s*b\s*\}", source,
    )
    return bool(asks_for_coefficients and has_affine_rhs_numerator)


def build_rational_expression_from_source(rng: random.Random) -> dict[str, Any]:
    rendered = []
    answers = {}
    excluded_by_part = {}
    explanations = []
    constraints = getattr(rng, "_constraints", None) or {}
    # Published wrappers provide the same source under two keys; do not read it twice.
    source = constraints.get("source_problem_text") or constraints.get("source_question_text")
    source = str(source or _src(rng))
    if _arith_is_coefficient_identity(source):
        return _identity_ab(rng)
    parts = _arith_source_parts(source)
    for index, part in enumerate(parts, 1):
        operation, sign = _arith_source_operation(part)
        if operation == "multiply":
            tex, answer, givens = _build_multiply_rational(rng)
        elif operation == "divide":
            tex, answer, givens = _build_divide_rational(rng)
        elif operation == "same":
            tex, answer, givens = _build_addsub_same(rng, sign)
        else:
            tex, answer, givens = _build_addsub_diff(rng, sign)
        key = f"part_{index}"
        rendered.append(inline_math(tex))
        answers[key] = answer
        excluded_by_part[key] = givens["excluded"]
        restrictions = r",\; ".join(rf"x\ne {value}" for value in givens["excluded"])
        label = f"({index}) " if len(parts) > 1 else ""
        explanations.append(f"{label}原式的限制：{inline_math(restrictions)}。{_ARITH_STEPS[operation]}")
    if len(rendered) == 1:
        return pd._scalar_bundle(
            f"將{rendered[0]}化為最簡式。", answers["part_1"],
            extra_givens={"excluded": excluded_by_part["part_1"], "require_reduced_rational": True},
            explanation=explanations,
        )
    question = "將下列各式化為最簡式：" + " ".join(f"({i}){item}" for i, item in enumerate(rendered, 1))
    excluded = sorted({value for values in excluded_by_part.values() for value in values})
    return _bundle_parts(
        question, answers,
        extra={"excluded": excluded, "excluded_by_part": excluded_by_part, "require_reduced_rational": True},
        explanation=explanations,
    )


# ---------------------------------------------------------------------------
# Rational equations
# ---------------------------------------------------------------------------

def _eq_mode(src: str) -> str:
    compact = _compact(src)
    if "Q(x)" in compact:
        return "exam_identity_abc"
    if ("a、b" in src or "a,b" in compact or "試求a" in compact) and "ax+b" in compact:
        return "identity_ab"
    if "(A)" in compact.replace("（", "("):
        return "choice_quadratic" if "pm" in compact or "sqrt" in compact else "choice_linear"
    if _part_count(src) >= 2:
        return "multi_solve"
    fractions = re.findall(r"\\(?:[dt]?frac)\s*\{([^{}]+)\}", src)
    if compact.count("frac") == 2 and len(fractions) == 2 and _compact(fractions[0]) == _compact(fractions[1]):
        return "proportion"
    if compact.count("frac") >= 3:
        if len(fractions) >= 2 and all(re.fullmatch(r"[+-]?\d+", value.strip()) for value in fractions[:2]):
            return "multi_denominator_linear"
        return "clear_denoms"
    before_eq = src.split("=", 1)[0]
    outside_term = r"\$\s*x\s*([+-])\s*\\(?:[dt]?frac)"
    two_roots = re.search(outside_term, before_eq)
    if two_roots:
        return "quadratic_subtract" if two_roots.group(1) == "-" else "quadratic_add"
    return "simple"


def _eq_excluded(*values: int | Fraction) -> str:
    return "、".join(str(v) for v in values)


def _quadratic_two_roots(rng: random.Random, *, subtract: bool) -> dict[str, Any]:
    pole = int(rng.choice([-3, -2, -1, 0, 1, 2, 3]))
    if subtract:
        offsets = [-int(rng.choice([1, 2, 3, 4])), int(rng.choice([2, 3, 4, 5]))]
    else:
        offsets = _distinct_ints(rng, 2, [1, 2, 3, 4, 5])
    roots = sorted(pole + d for d in offsets)
    rhs = sum(roots) - pole
    coefficient = abs(offsets[0] * offsets[1])
    sign = "-" if subtract else "+"
    question = rf"解分式方程式$x{sign}\dfrac{{{coefficient}}}{{{pd._linear_factor_plain(pole)}}}={rhs}$，寫出所有解。"
    answer = " 或 ".join(f"x={root}" for root in roots)
    return pd._scalar_bundle(
        question,
        answer,
        extra_givens={"excluded": [pole], "solution_sets": {"part_1": roots}},
        explanation=[
            f"分母不可為零，先排除 x={pole}。",
            "等式兩邊同乘分母，得到二次方程式，再因式分解。",
            f"兩個候選根都沒有讓原分母為零，所以兩個都要保留：{answer}。",
        ],
    )


def _no_solution_eq(rng: random.Random) -> dict[str, Any]:
    p, q = _distinct_ints(rng, 2, [-3, -2, -1, 0, 1, 2, 3])
    a = int(rng.choice([1, 2, 3]))
    p_tex, q_tex = pd._linear_factor_plain(p), pd._linear_factor_plain(q)
    constant = a * (p - q)
    question = rf"解分式方程式$\dfrac{{{a}}}{{{p_tex}}}=\dfrac{{{constant}}}{{({p_tex})({q_tex})}}$。"
    return pd._scalar_bundle(
        question,
        "無解",
        extra_givens={"excluded": [p, q], "solution_sets": {"part_1": []}},
        explanation=[f"原分母排除 x={_eq_excluded(p, q)}。去分母後只得到 x={p}，不合原式，因此無解。"],
    )


def _multi_denominator_linear(rng: random.Random) -> dict[str, Any]:
    p, q, root = _distinct_ints(rng, 3, [-4, -3, -2, -1, 0, 1, 2, 3, 4])
    a, b = int(rng.choice([1, 2, 3, 4])), int(rng.choice([2, 3, 4, 5]))
    c = int(rng.choice([v for v in [1, 2, 3, 4, 5] if v != a + b]))
    d = (a + b - c) * root - a * q - b * p
    p_tex, q_tex = pd._linear_factor_plain(p), pd._linear_factor_plain(q)
    question = (
        rf"解分式方程式$\dfrac{{{a}}}{{{p_tex}}}+\dfrac{{{b}}}{{{q_tex}}}"
        rf"=\dfrac{{{pd.poly_plain(_lin(c, d))}}}{{({p_tex})({q_tex})}}$。"
    )
    return pd._scalar_bundle(
        question,
        str(root),
        extra_givens={"solution": root, "excluded": [p, q]},
        explanation=[f"先排除 x={_eq_excluded(p, q)}；等式兩邊同乘公分母後，解一次方程式，再驗根。"],
    )


def _simple_prop_eq(rng: random.Random) -> dict[str, Any]:
    b = int(rng.choice([-3, -2, -1, 1, 2, 3]))
    k = int(rng.choice([2, 3, -2]))
    s = int(rng.choice([-4, -3, -1, 1, 3, 4]))
    while s == b:
        s = int(rng.choice([-4, -3, -1, 1, 3, 4]))
    # (s - a)/(s - b) = k  ⇒  a = s - k(s - b)
    a = s - k * (s - b)
    question = (
        f"解分式方程式$\\dfrac{{{pd.poly_plain(_lin(1, -a))}}}{{{pd.poly_plain(_lin(1, -b))}}}={k}$。"
    )
    return pd._scalar_bundle(
        question,
        str(s),
        extra_givens={"solution": s, "excluded": [b]},
        explanation=[f"定義域 x≠{b}；去分母後回代，增根須排除。"],
    )


def _proportion_common_num(rng: random.Random) -> dict[str, Any]:
    r = int(rng.choice([-5, -3, -2, 2, 3, 5]))
    p = int(rng.choice([1, 2, 3]))
    q = int(rng.choice([-3, -1, 1, 4]))
    s = q + int(rng.choice([-2, -1, 1, 2]))
    while s == q:
        s += 1
    # (x-r)/(p x+q) = (x-r)/(p x+s) → x=r if r not a pole
    while p * r + q == 0 or p * r + s == 0:
        r += 1
    question = (
        f"解分式方程式$\\dfrac{{{pd.poly_plain(_lin(1, -r))}}}{{{pd.poly_plain(_lin(p, q))}}}"
        f"=\\dfrac{{{pd.poly_plain(_lin(1, -r))}}}{{{pd.poly_plain(_lin(p, s))}}}$。"
    )
    return pd._scalar_bundle(
        question,
        str(r),
        extra_givens={"solution": r, "excluded": [str(Fraction(-q, p)), str(Fraction(-s, p))]},
        explanation=[
            f"分母不可為零，先排除 x={_eq_excluded(Fraction(-q, p), Fraction(-s, p))}。",
            "不要直接約掉相同的分子，否則會漏掉分子等於零的情況；先去分母、整理，再驗根。",
        ],
    )


def _clear_denoms_eq(rng: random.Random, *, mode: str = "choice") -> dict[str, Any]:
    if mode == "choice":
        p, q, c = _distinct_ints(rng, 3, [-4, -3, -2, 1, 2, 3, 4, 5])
        m = int(rng.choice([d for d in [-3, -2, -1, 1, 2, 3] if (q - p) * d > 0 and d != c - p]))
        # Clearing denominators gives (x-c)(x-q), with x=q extraneous.
        numerator = (q - p) * m
        s_coef, r_coef = c - m - p, -m - q
        p_tex, q_tex = pd._linear_factor_plain(p), pd._linear_factor_plain(q)
        lhs = rf"\dfrac{{{numerator}}}{{({p_tex})({q_tex})}}+\dfrac{{{pd.poly_plain(_lin(1, r_coef))}}}{{{q_tex}}}"
        rhs = rf"\dfrac{{{s_coef}}}{{{p_tex}}}"
    else:
        q = int(rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]))
        p = -q
        c = int(rng.choice([v for v in range(-5, 6) if v not in {p, q}]))
        p_tex, q_tex = pd._linear_factor_plain(p), pd._linear_factor_plain(q)
        denominator = pd.poly_plain({2: Fraction(1), 0: Fraction(-q * q)})
        if mode == "subtract":
            a, b = rng.choice([
                (a, a - q + p + c) for a in [-4, -3, -2, -1, 1, 2, 3, 4]
                if -a * q + (a - q + p + c) * p - c * q != 0
            ])
            rhs_constant = -a * q + b * p - c * q
            lhs = rf"\dfrac{{{pd.poly_plain(_lin(2, a))}}}{{{p_tex}}}-\dfrac{{{pd.poly_plain(_lin(1, b))}}}{{{q_tex}}}"
            rhs = rf"\dfrac{{{rhs_constant}}}{{{denominator}}}"
        else:
            b = int(rng.choice([n for n in [1, 2, 3, 4] if n != -c]))
            rhs_numerator = pd.poly_plain(_lin(b + c, -b * p - c * q))
            lhs = rf"\dfrac{{x}}{{{p_tex}}}+\dfrac{{{b}}}{{{q_tex}}}"
            rhs = rf"\dfrac{{{rhs_numerator}}}{{{denominator}}}"
    question = f"解分式方程式${lhs}={rhs}$。"
    return pd._scalar_bundle(
        question,
        str(c),
        extra_givens={"solution": c, "excluded": [p, q], "extraneous": q},
        explanation=[
            f"先排除使分母為零的 x={_eq_excluded(p, q)}。",
            f"等式兩邊同乘公分母，化簡得候選根 x={c}、x={q}。",
            f"x={q} 使原分母為零，是增根；只有 x={c} 合於原方程式。",
        ],
    )


def _choice_linear_eq(rng: random.Random) -> dict[str, Any]:
    built = _clear_denoms_eq(rng)
    sol = str((built.get("givens") or {}).get("solution") or built["answer"]["value"])
    excluded = list((built.get("givens") or {}).get("excluded") or [])
    extra_wrong = [str(v) for v in excluded[:2]]
    pool = [str(int(sol) + d) for d in (-3, -2, -1, 1, 2, 3, 4) if str(int(sol) + d) != sol]
    distractors: list[str] = []
    for item in extra_wrong + pool:
        label = f"x={item}"
        if label == f"x={sol}" or label in distractors:
            continue
        distractors.append(label)
        if len(distractors) >= 3:
            break
    while len(distractors) < 3:
        distractors.append(f"x={int(sol) + 10 + len(distractors)}")
    built["answer"] = pd._answer_bundle(f"x={sol}", parts={"part_1": f"x={sol}"}, value=f"x={sol}")
    built["distractors"] = distractors
    built["givens"]["question_text"] = str(built["givens"].get("question_text") or "").replace("解分式方程式", "試求方程式").rstrip("。") + "之解為？"
    return built


def _choice_quadratic_eq(rng: random.Random) -> dict[str, Any]:
    p = int(rng.choice([1, 2, 3, 5]))
    # x/(p-x)=1/x → x^2 + x - p = 0, disc=1+4p
    disc = 1 + 4 * p
    ans = _pm_root_tex(-1, disc, 2)
    d2 = disc + 4 if disc + 4 != disc else disc + 8
    d3 = 1 + 4 * (p + 1)
    if d3 == disc:
        d3 = disc + 12
    distractors = [
        _pm_root_tex(-2, disc, 2),
        _pm_root_tex(-1, d3 if d3 != disc else 3, 2),
        _pm_root_tex(-2, 3 if disc != 3 else 5, 2),
    ]
    seen = {ans}
    uniq = []
    for item in distractors:
        if item not in seen:
            seen.add(item)
            uniq.append(item)
    while len(uniq) < 3:
        extra = _pm_root_tex(-1, disc + 8 + len(uniq), 2)
        if extra not in seen:
            seen.add(extra)
            uniq.append(extra)
    question = rf"試求方程式$\dfrac{{x}}{{{p}-x}}=\dfrac{{1}}{{x}}$之解為？"
    # both roots: x≠0, x≠p. For p=1, roots of x^2+x-1: neither 0 nor 1.
    return pd._scalar_bundle(
        question,
        ans,
        distractors=uniq[:3],
        extra_givens={"p": p, "disc": disc, "excluded": [0, p], "both_roots_valid": True},
        explanation=["去分母得二次方程，兩根均須回代確認不使分母為 0。"],
    )


def _exam_identity_abc(rng: random.Random) -> dict[str, Any]:
    """Q=ax+b, f=g determines a,b; rational eq in Q and (x-p); ask a^2+b^2+c^2."""
    a = 1
    b = int(rng.choice([-3, -2, -1, 1, 2]))
    p = int(rng.choice([-3, -2, 2, 3, 4]))
    c = int(rng.choice([-5, -4, -3, 3, 4, 5]))
    r_q = -b  # since a=1
    while c in {p, r_q} or p == r_q:
        c = int(rng.choice([-6, -5, -4, 3, 4, 5, 6]))
        p = int(rng.choice([-4, -3, 2, 3, 5]))
        if p == r_q:
            p = r_q + 3
    k = b - c + p
    m = b * (k + c)
    lead_g = 2 * a - b
    const = -1
    total = a * a + b * b + c * c
    g_tex = pd.poly_plain({2: Fraction(lead_g), 1: Fraction(a), 0: Fraction(const)})
    const_tex = pd._term_latex(Fraction(const), 0, first=False)
    pole_factor = pd._linear_factor_plain(p)
    question = (
        r"已知多項式$Q\left( x \right)=ax+b$，"
        r"$f\left( x \right)=\left( 2a-b \right)x^{2}+ax"
        + const_tex
        + r"$，$g\left( x \right)="
        + g_tex
        + r"$，且$f\left( x \right)=g\left( x \right)$。"
        r"若分式方程式$\dfrac{x}{Q\left( x \right)}+\dfrac{"
        + str(k)
        + r"}{"
        + pole_factor
        + r"}=\dfrac{"
        + str(m)
        + r"}{\left("
        + pole_factor
        + r"\right)Q\left(x\right)}$的解為$x=c$，求$a^{2}+b^{2}+c^{2}$。"
    )
    near = [total + d for d in (-14, -8, -6, 4, 8, 9, 14, 16) if total + d > 0 and total + d != total]
    distractors = [str(v) for v in near[:3]]
    while len(distractors) < 3:
        distractors.append(str(total + 10 + len(distractors)))
    return pd._scalar_bundle(
        question,
        str(total),
        distractors=distractors,
        extra_givens={
            "a": a,
            "b": b,
            "c": c,
            "p": p,
            "excluded": [r_q, p],
            "extraneous": r_q,
            "value": total,
        },
        explanation=[
            "由 f=g 比較係數得 a,b，故 Q 確定。",
            f"先排除分母為零的 x={_eq_excluded(r_q, p)}，再去分母求解。",
            f"驗根後保留 c={c}，代入 a²+b²+c²。",
        ],
    )


def _identity_ab(rng: random.Random) -> dict[str, Any]:
    p, q = _distinct_ints(rng, 2, [2, 3, 4, -2, -3])
    r, s = _distinct_ints(rng, 2, [-4, -1, 1, 4, 5])
    A, B = int(rng.choice([1, 2, 3])), int(rng.choice([1, 2, 3]))
    # A/(p x+r) - B/(q x+s) = (ax+b)/((p x+r)(q x+s))
    # num = A(qx+s)-B(px+r) = (Aq-Bp)x + (As-Br)
    a_coef = A * q - B * p
    b_coef = A * s - B * r
    lhs = (
        rf"\dfrac{{{A}}}{{{pd.poly_plain(_lin(p, r))}}}-\dfrac{{{B}}}{{{pd.poly_plain(_lin(q, s))}}}"
    )
    den = pd._poly_mul(_lin(p, r), _lin(q, s))
    question = (
        f"已知${lhs}=\\dfrac{{ax+b}}{{{pd.poly_plain(den)}}}$，"
        f"試求{inline_math('a')}、{inline_math('b')}之值。"
    )
    return _bundle_parts(
        question,
        {"part_1": str(a_coef), "part_2": str(b_coef)},
        extra={"a": a_coef, "b": b_coef},
        explanation=["通分後比較分子係數。"],
    )


def _multi_solve(rng: random.Random) -> dict[str, Any]:
    first, second = _simple_prop_eq(rng), _no_solution_eq(rng)
    first_givens, second_givens = first["givens"], second["givens"]
    question = (
        f"解下列分式方程式：(1)${first_givens['question_text'].split('$')[1]}$ "
        f"(2)${second_givens['question_text'].split('$')[1]}$"
    )
    return _bundle_parts(
        question,
        {"part_1": str(first_givens["solution"]), "part_2": "無解"},
        extra={
            "excluded_1": first_givens["excluded"],
            "excluded_2": second_givens["excluded"],
            "solution_sets": {"part_2": []},
        },
        explanation=[f"（1）{first['explanation_steps'][0]}", f"（2）{second['explanation_steps'][0]}"],
    )


def _eq_source(rng: random.Random) -> str:
    """Use one authoritative stem; generated components carry it under both aliases."""
    constraints = getattr(rng, "_constraints", None)
    if not isinstance(constraints, dict):
        return ""
    envelopes = (constraints, constraints.get("v3_induced_spec"), constraints.get("phase1_classification"))
    for envelope in envelopes:
        if isinstance(envelope, dict):
            for key in ("source_question_text", "source_problem_text"):
                text = str(envelope.get(key) or "").strip()
                if text:
                    return text
    return ""


def build_rational_equation_from_source(rng: random.Random) -> dict[str, Any]:
    src = _eq_source(rng)
    mode = _eq_mode(src)
    if mode == "exam_identity_abc":
        return _exam_identity_abc(rng)
    if mode == "identity_ab":
        return _identity_ab(rng)
    if mode == "choice_quadratic":
        return _choice_quadratic_eq(rng)
    if mode == "choice_linear":
        return _choice_linear_eq(rng)
    if mode == "multi_solve":
        return _multi_solve(rng)
    if mode == "proportion":
        return _proportion_common_num(rng)
    if mode == "multi_denominator_linear":
        return _multi_denominator_linear(rng)
    if mode == "clear_denoms":
        lhs = src.split("=", 1)[0]
        join = re.search(r"\{[^{}]+\}\s*([+-])\s*\\(?:[dt]?frac)", lhs)
        style = "subtract" if join and join.group(1) == "-" else "add"
        return _clear_denoms_eq(rng, mode=style)
    if mode.startswith("quadratic_"):
        return _quadratic_two_roots(rng, subtract=mode == "quadratic_subtract")
    return _simple_prop_eq(rng)
