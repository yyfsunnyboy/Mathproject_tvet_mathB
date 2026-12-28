"""MathB 國中第二章 分數四則運算與章末：36 個原創變題生成器（候選版，Python 標準函式庫）。

- 全部為一般數學題的原創寫法，不含出版社原文、版面、圖或題材；不讀寫資料庫或網路。
- generate(kind, seed) -> dict：
    kind, seed, stem, answer_mode, answer, choices, fields, givens, reference_steps, visual_spec, table_data
- answer_mode：
    true_false     "是" / "否"
    single_choice  answer 為 "A"~"D"
    multi_choice   複選；answer 為正確標號的清單（由小到大），必須全部選對、不能多選
    multi_field    fields=[{key, label, mode, form?, choices?}]；mode 為 numeric 或 select
- numeric 欄位的 form：
    （未設定）       一般數值：接受等值分數、小數、整數、帶分數（如 −2 1/3）
    "simplest"       題幹明確要求最簡分數：只接受最簡分數（假分數或帶分數皆可）或整數，不接受未約分或小數
    "integer"        只接受整數
- 複選題的選項在 givens["option_templates"] 附上以 A、B、C… 代號表示的式子，供獨立測試換數驗證恆等。
- grade(question, response) 為參考判分。
"""
from __future__ import annotations

import re
import unicodedata
from fractions import Fraction as Fr
from itertools import combinations
from random import Random

__all__ = ["KINDS", "generate", "grade", "parse_number"]

LETTERS = "ABCDEF"


# ======================= 顯示 =======================

def fd(x) -> str:
    """分數顯示：−3/4、5、−7/3。"""
    x = Fr(x)
    s = str(x.numerator) if x.denominator == 1 else f"{abs(x.numerator)}/{x.denominator}"
    return ("−" + s.lstrip("-")) if x < 0 else s


def md(x) -> str:
    """帶分數顯示：−2 1/3（真分數或整數時同 fd）。"""
    x = Fr(x)
    if x.denominator == 1 or abs(x) < 1:
        return fd(x)
    w, r = divmod(abs(x.numerator), x.denominator)
    return f"{'−' if x < 0 else ''}{w} {r}/{x.denominator}"


def P(s: str, x) -> str:
    """負數加括號。"""
    return f"({s})" if Fr(x) < 0 else s


def pf(x):
    return P(fd(x), x)


def pm(x):
    return P(md(x), x)


def canon(x) -> str:
    x = Fr(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def dec_str(x) -> str:
    x = Fr(x)
    k = 0
    while (x * 10 ** k).denominator != 1:
        k += 1
        if k > 12:
            raise ValueError("not_finite")
    n = abs(x.numerator * 10 ** k // x.denominator)
    s = str(n).rjust(k + 1, "0")
    s = s if k == 0 else f"{s[:-k]}.{s[-k:]}"
    return ("−" if x < 0 else "") + s


# ======================= 隨機工具 =======================

def nz(rng, lo, hi):
    while True:
        v = rng.randint(lo, hi)
        if v:
            return v


def proper(rng, dmax=9):
    d = rng.randint(2, dmax)
    n = rng.randint(1, d - 1)
    return Fr(n, d) if Fr(n, d).denominator > 1 else Fr(1, d)


def mixed(rng, wmax=5, dmax=9):
    return rng.randint(1, wmax) + proper(rng, dmax)


def _q(kind, seed, stem, mode, answer, givens, steps, choices=None, fields=None, visual_spec=None, table_data=None):
    return dict(kind=kind, seed=seed, stem=stem, answer_mode=mode, answer=answer, choices=choices, fields=fields,
                givens=givens, reference_steps=steps, visual_spec=visual_spec, table_data=table_data)


def _tf(v):
    return "是" if v else "否"


def _num_fields(kind, seed, stem, items, steps, givens, form=None):
    """items: [(key, label, value)]"""
    fields = [{"key": k, "label": lab, "mode": "numeric", **({"form": form} if form else {})} for k, lab, _ in items]
    ans = {k: canon(v) for k, _, v in items}
    return _q(kind, seed, stem, "multi_field", ans, givens, steps, fields=fields)


def _single(rng, correct, distract):
    texts = [correct, *distract]
    if len(set(texts)) != 4:
        raise AssertionError("choices_not_distinct")
    order = list(range(4))
    rng.shuffle(order)
    return [{"label": LETTERS[i], "text": texts[j]} for i, j in enumerate(order)], LETTERS[order.index(0)]


def _ev(expr, env):
    import ast
    import operator as op
    ops = {ast.Add: op.add, ast.Sub: op.sub, ast.Mult: op.mul, ast.Div: op.truediv}

    def ev(n):
        if isinstance(n, ast.Expression):
            return ev(n.body)
        if isinstance(n, ast.BinOp):
            return ops[type(n.op)](ev(n.left), ev(n.right))
        if isinstance(n, ast.UnaryOp):
            return -ev(n.operand)
        if isinstance(n, ast.Constant):
            return Fr(n.value)
        return env[n.id]
    return ev(ast.parse(expr, mode="eval"))


def _consistent(pool, env, target):
    """每個選項在這組數字下的真假，必須和它「是否恆等」一致（避免碰巧相等）。"""
    t = _ev(target, env)
    return all((_ev(tpl, env) == t) == flag for _, tpl, flag in pool)


def _multi(kind, seed, rng, stem, pool, env, steps, k=5):
    """pool: [(顯示文字, 代號式子, 是否等值)]；env：代號的值。挑 k 個，至少一對一錯。"""
    while True:
        picks = rng.sample(pool, k)
        truths = [p[2] for p in picks]
        if any(truths) and not all(truths) and len({p[0] for p in picks}) == k:
            break
    choices = [{"label": LETTERS[i], "text": p[0]} for i, p in enumerate(picks)]
    ans = [LETTERS[i] for i, p in enumerate(picks) if p[2]]
    if TARGET.get(kind) and not _consistent(picks, env, TARGET[kind]):
        raise ArithmeticError("coincidental_equality")
    givens = {"env": {k_: canon(v) for k_, v in env.items()},
              "option_templates": {LETTERS[i]: p[1] for i, p in enumerate(picks)}}
    return _q(kind, seed, stem, "multi_choice", ans, givens, steps, choices=choices)


# ======================= 2-3 分數的四則運算 =======================

def k23_b01a(rng, seed):
    while True:
        q = rng.randint(2, 9)
        p = rng.randint(1, 12)
        if Fr(p, q).denominator == q:
            break
    k1, k2, k3 = rng.sample(range(2, 7), 3)
    x, y, z = -p * k1, -k2 * q, p * k3
    stem = (f"在 □ 中填入整數，使等式成立：\n−{p}/{q} = □₁/{k1 * q} = {k2 * p}/□₂ = □₃/(−{k3 * q})")
    return _num_fields("23_b01a", seed, stem, [("x", "□₁", x), ("y", "□₂", y), ("z", "□₃", z)],
                       [f"分子分母同乘以相同的非零數，值不變。", f"□₁ = {x}，□₂ = {y}，□₃ = {z}。"],
                       {"p": p, "q": q, "k1": k1, "k2": k2, "k3": k3}, form="integer")


def k23_b01b(rng, seed):
    while True:
        d = rng.randint(2, 9)
        w = rng.randint(1, 6)
        r = rng.randint(1, d - 1)
        if Fr(r, d).denominator == d:
            break
    n = w * d + r
    stem = f"在 □ 中填入整數，使等式成立：\n−{n}/{d} = −□₁ □₂/{d} = □₃/{2 * d}"
    return _num_fields("23_b01b", seed, stem, [("w", "□₁（整數部分）", w), ("r", "□₂（分子）", r), ("m", "□₃", -2 * n)],
                       [f"{n} ÷ {d} = {w} 餘 {r}，所以 −{n}/{d} = −{w} {r}/{d}。", f"分母變成 {2 * d}，分子也乘以 2：{-2 * n}。"],
                       {"n": n, "d": d}, form="integer")


def k23_b02a(rng, seed):
    case = rng.randrange(3)
    a = -mixed(rng)
    if case == 0:
        b = a
        k = rng.randint(2, 4)
        w = int(abs(a))
        r = abs(a) - w
        b_text = f"−{w} {r.numerator * k}/{r.denominator * k}"
    else:
        while True:
            b = -mixed(rng)
            if b != a:
                break
        b_text = md(b)
    rel = "=" if a == b else (">" if a > b else "<")
    fields = [{"key": "rel", "label": "□", "mode": "select", "choices": [">", "<", "="]}]
    return _q("23_b02a", seed, f"在 □ 中填入 >、< 或 =：{md(a)} □ {b_text}", "multi_field", {"rel": rel},
              {"a": canon(a), "b": canon(b)},
              [f"比較兩數的絕對值：|{md(a)}| 和 |{b_text}|。", "負數中，絕對值較大的數反而較小。"], fields=fields)


def k23_b02b(rng, seed):
    while True:
        vals = [-proper(rng, 12) for _ in range(3)]
        if len(set(vals)) == 3:
            break
    labels = list("ABC")
    order = [l for l, v in sorted(zip(labels, vals), key=lambda t: t[1])]
    fields = [{"key": f"o{i + 1}", "label": f"由小到大第 {i + 1} 個", "mode": "select", "choices": labels} for i in range(3)]
    stem = "把下列三數由小到大排列，填入代號：" + "、".join(f"{l}：{fd(v)}" for l, v in zip(labels, vals))
    return _q("23_b02b", seed, stem, "multi_field", {f"o{i + 1}": order[i] for i in range(3)},
              {"values": {l: canon(v) for l, v in zip(labels, vals)}}, ["通分後比較分子；負數絕對值大者較小。"], fields=fields)


def k23_b03a(rng, seed):
    a, b = -mixed(rng), mixed(rng)
    v = a - b
    return _num_fields("23_b03a", seed, f"計算 {pm(a)} − {md(b)}，答案寫成最簡分數。", [("v", "答案", v)],
                       [f"= −({md(-a)} + {md(b)}) = {fd(v)}。"], {"a": canon(a), "b": canon(b)}, form="simplest")


def k23_b03b(rng, seed):
    a, b, c = -proper(rng), proper(rng), -proper(rng)
    v = a + b - c
    return _num_fields("23_b03b", seed, f"計算 {pf(a)} + {fd(b)} − {pf(c)}，答案寫成最簡分數。", [("v", "答案", v)],
                       [f"減去 {pf(c)} 等於加上 {fd(-c)}。", f"通分後 = {fd(v)}。"], {"a": canon(a), "b": canon(b), "c": canon(c)},
                       form="simplest")


def k23_b04a(rng, seed):
    while True:
        m = mixed(rng)
        if m - int(m) != 0:
            break
    w, r = int(m), m - int(m)
    W, R = fd(w), fd(r)
    pool = [
        (f"−({W} + {R})", "-(W + R)", True),
        (f"(−{W}) + (−{R})", "(-W) + (-R)", True),
        (f"−{W} − {R}", "-W - R", True),
        (f"−{fd(m)}", "-(W + R)", True),
        (f"−{W} + {R}", "-W + R", False),
        (f"−({W} − {R})", "-(W - R)", False),
        (f"{W} − {R}", "W - R", False),
        (f"(−{W}) × {R}", "(-W) * R", False),
    ]
    return _multi("23_b04a", seed, rng, f"下列哪些式子和 −{md(m)} 相等？（複選）", pool, {"W": w, "R": r},
                  [f"−{md(m)} = −({W} + {R})，負號作用在整個帶分數上。"])


def k23_b04b(rng, seed):
    while True:
        a, b, c = proper(rng), proper(rng), proper(rng)
        if len({a, b, c}) == 3 and a != b + c and b != a + c and c != a + b:
            break
    A, B, C = fd(a), fd(b), fd(c)
    pool = [
        (f"−{A} − {B} + {C}", "-A - B + C", True),
        (f"(−{A}) + (−{B}) + {C}", "(-A) + (-B) + C", True),
        (f"{C} − {A} − {B}", "C - A - B", True),
        (f"−{A} − ({B} − {C})", "-A - (B - C)", True),
        (f"−{A} + {B} − {C}", "-A + B - C", False),
        (f"−{A} − {B} − {C}", "-A - B - C", False),
        (f"−({A} + {B}) − {C}", "-(A + B) - C", False),
        (f"{A} + {B} − {C}", "A + B - C", False),
    ]
    return _multi("23_b04b", seed, rng, f"下列哪些式子和 −({A} + {B} − {C}) 相等？（複選）", pool, {"A": a, "B": b, "C": c},
                  ["括號前是負號，去括號時括號內每一項都要變號。"])


def k23_b04c(rng, seed):
    while True:
        x, y, z = -proper(rng), proper(rng), proper(rng)
        if y != z and x != z - y:
            break
    X, Y, Z = fd(x), fd(y), fd(z)
    pool = [
        (f"{X} − {Y} + {Z}", "X - Y + Z", True),
        (f"{X} + (−{Y}) + {Z}", "X + (-Y) + Z", True),
        (f"{X} + {Z} − {Y}", "X + Z - Y", True),
        (f"{X} − {Y} − {Z}", "X - Y - Z", False),
        (f"{X} + {Y} − {Z}", "X + Y - Z", False),
        (f"{X} − ({Y} + {Z})", "X - (Y + Z)", False),
        (f"−({X} − {Y} + {Z})", "-(X - Y + Z)", False),
    ]
    return _multi("23_b04c", seed, rng, f"下列哪些式子和 ({X}) − ({Y} − {Z}) 相等？（複選）", pool, {"X": x, "Y": y, "Z": z},
                  ["減去 (y − z) 等於減 y 再加 z。"])


def k23_b05a(rng, seed):
    a, b = mixed(rng), mixed(rng)
    form = rng.randrange(2)
    if form == 0:
        text, v = f"{md(a)} − ({md(a)} + {md(b)})", -b
    else:
        text, v = f"{md(a)} − ({md(b)} + {md(a)})", -b
    return _num_fields("23_b05a", seed, f"計算 {text}，答案寫成最簡分數。", [("v", "答案", v)],
                       [f"{md(a)} 和 −{md(a)} 抵銷，剩下 −{md(b)} = {fd(v)}。"], {"a": canon(a), "b": canon(b), "form": form},
                       form="simplest")


def k23_b05b(rng, seed):
    a, b, c, d = (mixed(rng) for _ in range(4))
    v = a + b - (c - d)
    return _num_fields("23_b05b", seed, f"計算 {md(a)} + {md(b)} − ({md(c)} − {md(d)})，答案寫成最簡分數。", [("v", "答案", v)],
                       [f"去括號：{md(a)} + {md(b)} − {md(c)} + {md(d)}。", f"= {fd(v)}。"],
                       {"a": canon(a), "b": canon(b), "c": canon(c), "d": canon(d)}, form="simplest")


def k23_b06(rng, seed):
    a = -proper(rng, 12)
    if rng.random() < 0.5:
        a = -Fr(rng.randint(2, 15), rng.randint(2, 9))
        while a.denominator == 1:
            a = -Fr(rng.randint(2, 15), rng.randint(2, 9))
    n = -rng.randint(2, 20)
    m = mixed(rng)
    return _num_fields("23_b06", seed, f"依序寫出 {fd(a)}、{fd(Fr(n))}、{md(m)} 的倒數。",
                       [("r1", f"{fd(a)} 的倒數", 1 / a), ("r2", f"{fd(Fr(n))} 的倒數", Fr(1, n)), ("r3", f"{md(m)} 的倒數", 1 / m)],
                       ["一數乘以它的倒數等於 1；負數的倒數仍是負數。", f"{md(m)} = {fd(m)}，倒數為 {fd(1 / m)}。"],
                       {"a": canon(a), "n": n, "m": canon(m)})


def k23_b07a(rng, seed):
    m = mixed(rng)
    w, r = Fr(int(m)), m - int(m)
    x = -proper(rng)
    W, R, X = fd(w), fd(r), fd(x)
    pool = [
        (f"({W} + {R}) × ({X})", "(W + R) * X", True),
        (f"{W} × ({X}) + {R} × ({X})", "W * X + R * X", True),
        (f"−({W} × {fd(-x)} + {R} × {fd(-x)})", "-(W * (-X) + R * (-X))", True),
        (f"{fd(m)} × ({X})", "(W + R) * X", True),
        (f"{W} × ({X}) + {R}", "W * X + R", False),
        (f"{W} × {fd(-x)} − {R} × {fd(-x)}", "W * (-X) - R * (-X)", False),
        (f"{W} + {R} × ({X})", "W + R * X", False),
        (f"{W} × ({X}) − {R} × ({X})", "W * X - R * X", False),
    ]
    return _multi("23_b07a", seed, rng, f"下列哪些式子和 {md(m)} × ({X}) 相等？（複選）", pool, {"W": w, "R": r, "X": x},
                  [f"{md(m)} = {W} + {R}，再用分配律。"])


def k23_b07b(rng, seed):
    n = rng.randint(2, 12)
    m = mixed(rng)
    s = proper(rng)
    while True:
        s = proper(rng)
        if s != Fr(1, 1) and 1 / s != s:
            break
    M, S = fd(m), fd(s)
    inv = fd(1 / m)
    pool = [
        (f"{n} × {inv} × {S}", "N * (1/M) * S", True),
        (f"{n} ÷ {M} × {S}", "N / M * S", True),
        (f"{S} × {n} × {inv}", "S * N * (1/M)", True),
        (f"{n} × {M} × {S}", "N * M * S", False),
        (f"{n} × {inv} × {fd(1 / s)}", "N * (1/M) * (1/S)", False),
        (f"{n} ÷ ({M} × {S})", "N / (M * S)", False),
        (f"{fd(Fr(1, n))} × {M} × {S}", "(1/N) * M * S", False),
    ]
    return _multi("23_b07b", seed, rng, f"把 {n} ÷ {md(m)} × {S} 改寫成乘法，下列哪些式子正確？（複選）", pool,
                  {"N": Fr(n), "M": m, "S": s}, [f"除以 {md(m)} 就是乘以它的倒數 {inv}；乘以 {S} 不變。"])


def k23_b08a(rng, seed):
    a, b = -proper(rng, 12), -mixed(rng)
    return _num_fields("23_b08a", seed, f"計算 ({fd(a)}) ÷ ({md(b)})。", [("v", "答案", a / b)],
                       [f"= ({fd(a)}) × ({fd(1 / b)}) = {fd(a / b)}。"], {"a": canon(a), "b": canon(b)})


def k23_b08b(rng, seed):
    a, b, c = mixed(rng), -proper(rng), -mixed(rng)
    v = a / b * c
    return _num_fields("23_b08b", seed, f"計算 {md(a)} ÷ ({fd(b)}) × ({md(c)})。", [("v", "答案", v)],
                       [f"= {fd(a)} × ({fd(1 / b)}) × ({fd(c)}) = {fd(v)}。"], {"a": canon(a), "b": canon(b), "c": canon(c)})


def k23_b09a(rng, seed):
    a = proper(rng)
    n = -rng.randint(2, 9)
    b = proper(rng)
    v = a - n * b
    return _num_fields("23_b09a", seed, f"計算 {fd(a)} − ({fd(Fr(n))}) × {fd(b)}。", [("v", "答案", v)],
                       [f"先乘：({fd(Fr(n))}) × {fd(b)} = {fd(n * b)}。", f"{fd(a)} − ({fd(n * b)}) = {fd(v)}。"],
                       {"a": canon(a), "n": n, "b": canon(b)})


def k23_b09b(rng, seed):
    a, b = proper(rng), proper(rng)
    d1 = rng.choice([Fr(1, 4), Fr(1, 2), Fr(3, 4), Fr(1, 5), Fr(2, 5), Fr(1, 8), Fr(5, 4)])
    d2 = rng.choice([Fr(1, 4), Fr(1, 2), Fr(2, 5), Fr(3, 5), Fr(1, 5), Fr(3, 2)])
    k = -rng.randint(1, 9)
    v = a - b / d1 + Fr(k) / d2
    return _num_fields("23_b09b", seed, f"計算 {fd(a)} − {fd(b)} ÷ {dec_str(d1)} + ({fd(Fr(k))}) ÷ {dec_str(d2)}。", [("v", "答案", v)],
                       [f"{dec_str(d1)} = {fd(d1)}，{dec_str(d2)} = {fd(d2)}。", "先算除法，再由左到右加減。", f"= {fd(v)}。"],
                       {"a": canon(a), "b": canon(b), "d1": dec_str(d1), "d2": dec_str(d2), "k": k})


def k23_b09c(rng, seed):
    n = nz(rng, -20, 20)
    a = -proper(rng)
    m = -rng.randint(2, 9)
    k = -rng.randint(1, 20)
    v = Fr(n) / a * m + k
    return _num_fields("23_b09c", seed, f"計算 {P(str(n).replace('-', '−'), n)} ÷ ({fd(a)}) × ({m}) + ({k})。".replace("(-", "(−"),
                       [("v", "答案", v)],
                       [f"先由左到右乘除：{n} × ({fd(1 / a)}) × ({m}) = {fd(Fr(n) / a * m)}。", f"再加 ({k})：{fd(v)}。"],
                       {"n": n, "a": canon(a), "m": m, "k": k})


def k23_b09d(rng, seed):
    a, b = mixed(rng), mixed(rng)
    x = proper(rng) * rng.choice([1, -1])
    v = a * x + b * (-x)
    text = f"{md(a)} × {pf(x)} + {md(b)} × {pf(-x)}"
    return _num_fields("23_b09d", seed, f"利用分配律計算 {text}。", [("v", "答案", v)],
                       [f"= ({md(a)} − {md(b)}) × {pf(x)}", f"= {fd(a - b)} × {pf(x)} = {fd(v)}。"],
                       {"a": canon(a), "b": canon(b), "x": canon(x)})


def _gcd(a, b):
    while b:
        a, b = b, a % b
    return abs(a)


def k23_m01(rng, seed):
    while True:
        D = rng.randint(3, 15)
        L = -Fr(rng.randint(2, 9), rng.randint(2, 9)) - rng.randint(0, 3)
        R = -Fr(rng.randint(1, 9), rng.randint(2, 9))
        if L < R:
            ns = [n for n in range(-200, 0) if L < Fr(n, D) < R and _gcd(n, D) == 1]
            if ns:
                break
    stem = (f"n 是負整數，而且分數 n/{D} 是最簡分數（分子分母沒有大於 1 的公因數），"
            f"它的值大於 {fd(L)} 且小於 {fd(R)}。符合條件的 n 有幾個？")
    return _num_fields("23_m01", seed, stem, [("count", "個數", len(ns))],
                       [f"{fd(L)} × {D} < n < {fd(R)} × {D}，即 {fd(L * D)} < n < {fd(R * D)}。",
                        f"其中與 {D} 互質的負整數：{'、'.join(map(str, ns))}，共 {len(ns)} 個。"],
                       {"D": D, "L": canon(L), "R": canon(R)}, form="integer")


def k23_m02(rng, seed):
    while True:
        vals = []
        while len(vals) < 5:
            v = Fr(nz(rng, -9, 9), rng.randint(1, 6))
            if v not in vals:
                vals.append(v)
        if any(v < 0 for v in vals) and any(v > 0 for v in vals):
            break
    prods = [a * b * c for a, b, c in combinations(vals, 3)]
    mx, mn = max(prods), min(prods)
    stem = f"從 {'、'.join(fd(v) for v in vals)} 這五個數中任選三個相乘。所有可能的乘積中，最大值與最小值的和是多少？"
    return _num_fields("23_m02", seed, stem, [("v", "最大值 + 最小值", mx + mn)],
                       [f"最大乘積 {fd(mx)}，最小乘積 {fd(mn)}。", f"和為 {fd(mx + mn)}。"], {"values": [canon(v) for v in vals]})


# ======================= 章末 =======================

def _tf_q(kind, seed, text, truth, steps, givens):
    return _q(kind, seed, f"判斷下列敘述是否正確：{text}", "true_false", _tf(truth), {"statement": text, **givens}, steps)


def ch2_c01b(rng, seed):
    k = rng.randint(2, 30)
    x = -proper(rng)
    pool = [("0 的倒數是 0。", False, {}), ("0 沒有倒數。", True, {}), (f"{fd(x)} 的倒數是 {fd(1 / x)}。", True, {"x": canon(x)}),
            (f"{fd(x)} 的倒數是 {fd(-1 / x)}。", False, {"x": canon(x)}), (f"每一個數都有倒數，包括 0 和 {k}。", False, {}),
            (f"−{k} 的倒數是 −1/{k}。", True, {"k": k})]
    t, v, g = rng.choice(pool)
    return _tf_q("ch2_c01b", seed, t, v, ["任何數乘以 0 都是 0，不可能等於 1，所以 0 沒有倒數。"], g)


def _eq_tf(kind, seed, rng, make):
    """make(rng) -> (text, left, right)；真假由兩邊數值決定。"""
    text, left, right, kinds = make(rng)
    return _tf_q(kind, seed, f"{text} 。".replace(" 。", "。"), left == right,
                 [f"左邊 = {fd(left)}，右邊 = {fd(right)}。"], {"left": canon(left), "right": canon(right), "form": kinds})


def ch2_c03a(rng, seed):
    def make(rng):
        a, b, c = -proper(rng) if rng.random() < .5 else proper(rng), proper(rng), proper(rng)
        while b == c:
            c = proper(rng)
        if rng.random() < .5:
            return f"{pf(a)} × ({fd(b)} − {fd(c)}) = {pf(a)} × {fd(b)} − {pf(a)} × {fd(c)}", a * (b - c), a * b - a * c, "correct"
        return f"{pf(a)} × ({fd(b)} − {fd(c)}) = {pf(a)} × {fd(b)} − {fd(c)}", a * (b - c), a * b - c, "wrong"
    return _eq_tf("ch2_c03a", seed, rng, make)


def ch2_c03b(rng, seed):
    def make(rng):
        while True:
            a, b, c = Fr(nz(rng, -12, 12), rng.randint(1, 4)), proper(rng) + rng.randint(0, 2), proper(rng) + rng.randint(0, 2)
            if c * c != 1:
                break
        if rng.random() < .5:
            return f"({pf(a)} ÷ {fd(b)}) ÷ {fd(c)} = {pf(a)} ÷ ({fd(b)} ÷ {fd(c)})", a / b / c, a / (b / c), "assoc"
        return f"({pf(a)} ÷ {fd(b)}) ÷ {fd(c)} = {pf(a)} ÷ ({fd(b)} × {fd(c)})", a / b / c, a / (b * c), "correct"
    return _eq_tf("ch2_c03b", seed, rng, make)


def ch2_c03c(rng, seed):
    def make(rng):
        a, b = proper(rng) * rng.choice([1, -1]), proper(rng) * rng.choice([1, -1])
        c = Fr(nz(rng, -9, 9), rng.randint(1, 4))
        if rng.random() < .5:
            return f"({pf(a)} + {pf(b)}) ÷ {pf(c)} = {pf(a)} ÷ {pf(c)} + {pf(b)} ÷ {pf(c)}", (a + b) / c, a / c + b / c, "correct"
        while c == 1:
            c = Fr(nz(rng, -9, 9), rng.randint(1, 4))
        return f"({pf(a)} + {pf(b)}) ÷ {pf(c)} = {pf(a)} ÷ {pf(c)} + {pf(b)}", (a + b) / c, a / c + b, "wrong"
    return _eq_tf("ch2_c03c", seed, rng, make)


def ch2_c03d(rng, seed):
    def make(rng):
        while True:
            a, b = proper(rng) * rng.choice([1, -1]), proper(rng) * rng.choice([1, -1])
            c = Fr(nz(rng, -9, 9), rng.randint(1, 3))
            if a + b != 0 and c / (a + b) != c / a + c / b:
                break
        if rng.random() < .5:
            return f"{pf(c)} ÷ ({pf(a)} + {pf(b)}) = {pf(c)} ÷ {pf(a)} + {pf(c)} ÷ {pf(b)}", c / (a + b), c / a + c / b, "wrong"
        return f"{pf(c)} ÷ ({pf(a)} + {pf(b)}) = {pf(c)} × {pf(1 / (a + b))}", c / (a + b), c * (1 / (a + b)), "correct"
    return _eq_tf("ch2_c03d", seed, rng, make)


def ch2_u04(rng, seed):
    while True:
        p, q = rng.randint(1, 8), rng.randint(2, 9)
        if Fr(p, q).denominator == q and p != q:
            break
    v = Fr(-p, q)
    k = rng.randint(2, 5)
    correct = (f"(−{p} × {k})/({q} × {k})", Fr(-p * k, q * k))
    pool = [
        (f"(−{p} + {k})/({q} + {k})", Fr(-p + k, q + k)),
        (f"(−{p} − {k})/({q} − {k})", Fr(-p - k, q - k) if q != k else None),
        (f"(−{p} × {k})/{q}", Fr(-p * k, q)),
        (f"{p}/(−{q}) × (−1)", Fr(p, q)),
        (f"(−{p} + {k})/{q}", Fr(-p + k, q)),
        (f"−{p}/({q} × {k})", Fr(-p, q * k)),
    ]
    pool = [t for t in pool if t[1] is not None and t[1] != v]
    picks = rng.sample(pool, 3)
    choices, ans = _single(rng, correct[0], [t[0] for t in picks])
    return _q("ch2_u04", seed, f"下列哪一個式子的值等於 {fd(v)}？", "single_choice", ans,
              {"value": canon(v), "option_values": {c["label"]: canon(next(t[1] for t in [correct, *picks] if t[0] == c["text"])) for c in choices}},
              ["分子、分母同乘以相同的非零數，值不變；同加或同減則會改變。"], choices=choices)


def ch2_u05(rng, seed):
    a = Fr(nz(rng, -9, 9), rng.randint(1, 5))
    b = proper(rng) + rng.randint(0, 2)
    c = proper(rng) * rng.choice([1, -1])
    while b + c == 0 or c == 0:
        c = proper(rng) * rng.choice([1, -1])
    true_pool = [
        (f"{pf(a)} ÷ {fd(b)} = {pf(a)} × {fd(1 / b)}", a / b, a * (1 / b)),
        (f"若 {pf(a)} ÷ {fd(b)} = {pf(a / b)}，則 {pf(a / b)} × {fd(b)} = {pf(a)}", a / b * b, a),
        (f"{pf(a)} × ({fd(b)} + {pf(c)}) = {pf(a)} × {fd(b)} + {pf(a)} × {pf(c)}", a * (b + c), a * b + a * c),
    ]
    false_pool = [
        (f"{pf(a)} ÷ {fd(b)} = {fd(b)} ÷ {pf(a)}", a / b, b / a),
        (f"{pf(a)} ÷ ({fd(b)} + {pf(c)}) = {pf(a)} ÷ {fd(b)} + {pf(a)} ÷ {pf(c)}", a / (b + c), a / b + a / c),
        (f"{pf(a)} × ({fd(b)} + {pf(c)}) = {pf(a)} × {fd(b)} + {pf(c)}", a * (b + c), a * b + c),
        (f"若 {pf(a)} ÷ {fd(b)} = {pf(a / b)}，則 {pf(a)} × {fd(b)} = {pf(a / b)}", a * b, a / b),
        (f"{pf(a)} ÷ {fd(b)} = {pf(a)} × {fd(b)}", a / b, a * b),
    ]
    false_pool = [f for f in false_pool if f[1] != f[2]]
    t = rng.choice(true_pool)
    fs = rng.sample(false_pool, 3)
    choices, ans = _single(rng, t[0], [f[0] for f in fs])
    sides = {c_["label"]: next([canon(e[1]), canon(e[2])] for e in [t, *fs] if e[0] == c_["text"]) for c_ in choices}
    return _q("ch2_u05", seed, "下列哪一個等式正確？", "single_choice", ans, {"a": canon(a), "b": canon(b), "c": canon(c), "sides": sides},
              ["除以一數等於乘以它的倒數；乘除互為逆運算；乘法對加法有分配律，除法沒有。"], choices=choices)


def ch2_k02a(rng, seed):
    m, n = nz(rng, -9, 9), nz(rng, -9, 9)
    k = nz(rng, -12, 12)
    a, b = proper(rng), proper(rng)
    v = m * n - k * (a - b)
    text = f"{P(str(m), m)} × {P(str(n), n)} − {P(str(k), k)} × ({fd(a)} − {fd(b)})".replace("-", "−")
    return _num_fields("ch2_k02a", seed, f"計算 {text}。", [("v", "答案", v)],
                       [f"{m} × {n} = {m * n}。", f"{k} × ({fd(a - b)}) = {fd(k * (a - b))}。", f"結果 {fd(v)}。"],
                       {"m": m, "n": n, "k": k, "a": canon(a), "b": canon(b)})


def ch2_k02d(rng, seed):
    x = proper(rng) * rng.choice([1, -1])
    a, b, c = mixed(rng, 4), mixed(rng, 4), mixed(rng, 4)
    v = a * x + b * x - c * x
    text = f"{md(a)} × {pf(x)} + {md(b)} × {pf(x)} − {md(c)} × {pf(x)}"
    return _num_fields("ch2_k02d", seed, f"利用分配律計算 {text}。", [("v", "答案", v)],
                       [f"= ({md(a)} + {md(b)} − {md(c)}) × {pf(x)}", f"= {fd(a + b - c)} × {pf(x)} = {fd(v)}。"],
                       {"a": canon(a), "b": canon(b), "c": canon(c), "x": canon(x)})


def ch2_k03(rng, seed):
    while True:
        ms = [mixed(rng, 4) for _ in range(3)]
        if len(set(ms)) == 3:
            break
    C = -Fr(rng.randint(1, 30), rng.randint(1, 4))
    names = ["x", "y", "z"]
    vals = {nm: C / m for nm, m in zip(names, ms)}
    order = sorted(names, key=lambda nm: vals[nm], reverse=True)
    fields = [{"key": f"o{i + 1}", "label": f"由大到小第 {i + 1} 個", "mode": "select", "choices": names} for i in range(3)]
    stem = (f"已知 x × {md(ms[0])} = y × {md(ms[1])} = z × {md(ms[2])} = {fd(C)}。把 x、y、z 由大到小排列，填入代號。")
    return _q("ch2_k03", seed, stem, "multi_field", {f"o{i + 1}": order[i] for i in range(3)},
              {"multipliers": [canon(m) for m in ms], "C": canon(C)},
              [f"x = {fd(vals['x'])}，y = {fd(vals['y'])}，z = {fd(vals['z'])}。",
               "乘積同為負數時，乘數越大的那個未知數越接近 0，也就越大。"], fields=fields)


def ch2_e01(rng, seed):
    l1 = Fr(rng.randint(5, 40), 10)
    l2 = Fr(rng.randint(5, 40), 10)
    s = Fr(rng.randint(11, 99), 100)
    n = rng.randint(3, 9)
    total = l1 + l2 + n * s
    stem = (f"一條木條由三部分接成：左端一段長 {dec_str(l1)} 公尺，右端一段長 {dec_str(l2)} 公尺，"
            f"中間是 {n} 段相同的木塊，每段長 {dec_str(s)} 公尺（接縫不計）。整條木條長幾公尺？")
    return _num_fields("ch2_e01", seed, stem, [("v", "總長（公尺）", total)],
                       [f"{dec_str(l1)} + {dec_str(l2)} + {n} × {dec_str(s)} = {dec_str(total)}。"],
                       {"l1": dec_str(l1), "l2": dec_str(l2), "s": dec_str(s), "n": n}) | {
        "visual_spec": {"kind": "segments", "unit": "公尺",
                        "segments": [{"label": "左端", "length": dec_str(l1)}] +
                                    [{"label": f"木塊{i + 1}", "length": dec_str(s)} for i in range(n)] +
                                    [{"label": "右端", "length": dec_str(l2)}]}}


def _shop_rules(seed):
    """L01、L02、L03 共用：同 seed 同一組折扣與買送規則。"""
    rng = Random(f"ch2_l-rules-{seed}")
    pct = rng.choice([5, 6, 7, 8])            # 第二件打 pct 折
    k, m = rng.choice([(2, 1), (3, 1), (4, 1), (3, 2), (5, 2)])
    return {"second_pct": pct, "buy": k, "free": m}


def _rules_text(r):
    return (f"方案甲：每 2 件為一組，第 2 件打 {r['second_pct']} 折，落單的一件照原價。"
            f"方案乙：每 {r['buy'] + r['free']} 件為一組，只付 {r['buy']} 件的錢（買 {r['buy']} 送 {r['free']}），不足一組的件數照原價。")


def ch2_l01(rng, seed):
    r = _shop_rules(seed)
    v = (1 + Fr(r["second_pct"], 10)) / 2
    stem = f"某店促銷：每 2 件為一組，第 2 件打 {r['second_pct']} 折。剛好買 2 件時，平均每件的價錢是原價的幾分之幾？"
    return _num_fields("ch2_l01", seed, stem, [("v", "占原價的分數", v)],
                       [f"兩件共付 1 + {fd(Fr(r['second_pct'], 10))} = {fd(1 + Fr(r['second_pct'], 10))} 件原價。", f"平均 = {fd(v)}。"],
                       {"rules": r})


def ch2_l02(rng, seed):
    r = _shop_rules(seed)
    k, m = r["buy"], r["free"]
    v = Fr(k, k + m)
    stem = f"某店促銷：買 {k} 件送 {m} 件。剛好拿 {k + m} 件時，平均每件的價錢是原價的幾分之幾？"
    return _num_fields("ch2_l02", seed, stem, [("v", "占原價的分數", v)],
                       [f"付 {k} 件的錢拿 {k + m} 件，平均 = {k}/{k + m} = {fd(v)}。"], {"rules": r})


def plan_cost(r, plan, price, qty):
    if plan == "甲":
        pairs, rest = divmod(qty, 2)
        return pairs * (price + price * r["second_pct"] // 10) + rest * price
    g = r["buy"] + r["free"]
    groups, rest = divmod(qty, g)
    return groups * r["buy"] * price + rest * price


def ch2_l03(rng, seed):
    r = _shop_rules(seed)
    while True:
        p1, p2 = rng.randint(5, 40) * 10, rng.randint(5, 40) * 10
        q1, q2 = rng.randint(2, 12), rng.randint(2, 12)
        if p1 == p2 or q1 == q2:
            continue
        ca = plan_cost(r, "甲", p1, q1) + plan_cost(r, "甲", p2, q2)
        cb = plan_cost(r, "乙", p1, q1) + plan_cost(r, "乙", p2, q2)
        if ca != cb:
            break
    plan = "甲" if ca < cb else "乙"
    fields = [{"key": "plan", "label": "較便宜的方案", "mode": "select", "choices": ["甲", "乙"]},
              {"key": "cost", "label": "該方案應付（元）", "mode": "numeric", "form": "integer"}]
    stem = (f"文具店有兩種方案，每種商品各自計算、不能混搭：\n{_rules_text(r)}\n"
            f"小美要買原價 {p1} 元的筆記本 {q1} 本和原價 {p2} 元的資料夾 {q2} 個，同一次結帳只能選一種方案。"
            "哪一種方案比較便宜？應付多少元？")
    return _q("ch2_l03", seed, stem, "multi_field", {"plan": plan, "cost": str(min(ca, cb))},
              {"rules": r, "items": [{"price": p1, "qty": q1}, {"price": p2, "qty": q2}], "costA": ca, "costB": cb},
              [f"方案甲：{ca} 元；方案乙：{cb} 元。", f"方案{plan}較便宜，付 {min(ca, cb)} 元。"], fields=fields)


TARGET = {"23_b04a": "-(W + R)", "23_b04b": "-(A + B - C)", "23_b04c": "X - (Y - Z)",
          "23_b07a": "(W + R) * X", "23_b07b": "N / M * S"}

KINDS = {
    "23_b01a": k23_b01a, "23_b01b": k23_b01b, "23_b02a": k23_b02a, "23_b02b": k23_b02b, "23_b03a": k23_b03a,
    "23_b03b": k23_b03b, "23_b04a": k23_b04a, "23_b04b": k23_b04b, "23_b04c": k23_b04c, "23_b05a": k23_b05a,
    "23_b05b": k23_b05b, "23_b06": k23_b06, "23_b07a": k23_b07a, "23_b07b": k23_b07b, "23_b08a": k23_b08a,
    "23_b08b": k23_b08b, "23_b09a": k23_b09a, "23_b09b": k23_b09b, "23_b09c": k23_b09c, "23_b09d": k23_b09d,
    "23_m01": k23_m01, "23_m02": k23_m02,
    "ch2_c01b": ch2_c01b, "ch2_c03a": ch2_c03a, "ch2_c03b": ch2_c03b, "ch2_c03c": ch2_c03c, "ch2_c03d": ch2_c03d,
    "ch2_u04": ch2_u04, "ch2_u05": ch2_u05, "ch2_k02a": ch2_k02a, "ch2_k02d": ch2_k02d, "ch2_k03": ch2_k03,
    "ch2_e01": ch2_e01, "ch2_l01": ch2_l01, "ch2_l02": ch2_l02, "ch2_l03": ch2_l03,
}


def generate(kind: str, seed: int) -> dict:
    if kind not in KINDS:
        raise KeyError(f"unknown kind: {kind}")
    rng = Random(f"{kind}-{seed}")
    for _ in range(200):
        try:
            return KINDS[kind](rng, seed)
        except ArithmeticError:
            continue  # 同一 rng 繼續抽，結果仍由 seed 決定
    raise RuntimeError("generation_failed")


# ======================= 參考判分 =======================

def _norm(s):
    t = unicodedata.normalize("NFKC", str(s)).strip()
    for ch in "−－﹣‐–—":
        t = t.replace(ch, "-")
    return t


def parse_number(s, form=None) -> Fr:
    t = _norm(s)
    sign = -1 if t.startswith("-") else 1
    body = t[1:].strip() if t[:1] in "+-" else t
    if not body or body[0] in "+-":
        raise ValueError("bad")
    m = re.fullmatch(r"(\d+)\s+(\d+)/(\d+)", body)
    if m:
        w, n, d = map(int, m.groups())
        if d == 0 or n == 0 or n >= d:
            raise ValueError("bad_mixed")
        if form == "integer" or (form == "simplest" and _gcd(n, d) != 1):
            raise ValueError("form")
        return sign * (w + Fr(n, d))
    m = re.fullmatch(r"(\d+)/(\d+)", body)
    if m:
        n, d = map(int, m.groups())
        if d == 0:
            raise ValueError("zero_den")
        if form == "integer" and Fr(n, d).denominator != 1:
            raise ValueError("form")
        if form in ("simplest", "integer") and (_gcd(n, d) != 1 or d == 1):
            raise ValueError("form")
        return sign * Fr(n, d)
    if re.fullmatch(r"\d+", body):
        return sign * Fr(int(body))
    if re.fullmatch(r"\d+\.\d+", body):
        if form in ("simplest", "integer"):
            raise ValueError("form")
        return sign * Fr(body)
    raise ValueError("not_number")


def grade(q: dict, response) -> bool:
    mode = q["answer_mode"]
    if mode in ("true_false", "single_choice"):
        return str(response).strip() == q["answer"]
    if mode == "multi_choice":
        resp = response if isinstance(response, (list, tuple)) else re.split(r"[,，、\s]+", str(response).strip())
        resp = [str(x).strip().upper() for x in resp if str(x).strip()]
        return len(resp) == len(set(resp)) and sorted(resp) == sorted(q["answer"])
    if mode == "multi_field":
        if not isinstance(response, dict) or set(response) != set(q["answer"]):
            return False
        for f in q["fields"]:
            want, got = q["answer"][f["key"]], response[f["key"]]
            if f["mode"] == "select":
                if str(got).strip() != want:
                    return False
                continue
            try:
                if parse_number(got, f.get("form")) != Fr(want):
                    return False
            except (ValueError, ZeroDivisionError):
                return False
        return True
    raise ValueError(mode)


if __name__ == "__main__":
    import json
    import sys
    print(json.dumps(generate(sys.argv[1] if len(sys.argv) > 1 else "ch2_l03",
                              int(sys.argv[2]) if len(sys.argv) > 2 else 1), ensure_ascii=False, indent=2))
