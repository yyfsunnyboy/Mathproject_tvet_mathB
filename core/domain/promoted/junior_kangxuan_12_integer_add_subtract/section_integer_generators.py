"""MathB 國中整數章 1-2、1-3、1-4 原創變題生成器（候選版，Python 標準函式庫）。

- 全部為一般數學題的原創寫法，不含出版社原文、版面、圖或題材；不讀寫資料庫或網路。
- generate(kind, seed) -> dict：
    kind, seed, stem, answer_mode, answer, choices, fields, givens, reference_steps,
    visual_spec（數線，若適用）, table_data（表格，若適用）
- answer_mode：
    single_choice  choices=[{label, text}]，answer 為 "A"~"D"
    multi_field    fields=[{key, label, mode, choices?, form?}]，answer 為 {key: 值}
                   mode：numeric（數值）、select（選擇）、set（集合，值為字串清單）
                   form="decimal"：須以小數形式作答（如 0.001）
    set            answer 為由小到大的字串清單
- 數值以 Fraction 精確計算；答案字串用 ASCII 負號與最簡分數（"-3/4"）；題幹顯示用「−」。
- 每個運算式欄位在 givens["tokens"][key] 附上記號序列，供獨立重算。
- grade(question, response) 為參考判分：數值比值相等、集合不計順序、選擇須完全相同。
"""
from __future__ import annotations

import re
from fractions import Fraction
from itertools import combinations
from random import Random

__all__ = ["KINDS", "generate", "grade", "render"]

LETTERS = "ABCD"


# ======================= 格式 =======================

def canon(x) -> str:
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def disp(x) -> str:
    return canon(x).replace("-", "−")


def dec(x) -> str:
    """有限小數的精確字串，如 Fraction(3,400) -> '0.0075'。"""
    x = Fraction(x)
    d = x.denominator
    k = 0
    while d % 2 == 0 or d % 5 == 0:
        d //= 2 if d % 2 == 0 else 5
    if d != 1:
        raise ValueError("not_finite_decimal")
    while (x * 10 ** k).denominator != 1:
        k += 1
    n = x * 10 ** k
    sign = "-" if n < 0 else ""
    digits = str(abs(n.numerator)).rjust(k + 1, "0")
    if k == 0:
        return sign + digits
    return f"{sign}{digits[:-k]}.{digits[-k:]}"


def ddisp(x) -> str:
    return dec(x).replace("-", "−")


def sci(m, n) -> str:
    return f"{ddisp(m)} × 10^{n}" if n >= 0 else f"{ddisp(m)} × 10^({disp(n)})"


def nz(rng, lo, hi):
    while True:
        v = rng.randint(lo, hi)
        if v:
            return v


def _divisor(rng, n):
    """n 的非零因數（正負），盡量避開 ±1。"""
    ds = [x for x in range(-9, 10) if x and n % x == 0]
    big = [x for x in ds if abs(x) > 1]
    return rng.choice(big or ds)


def _tf(v):
    return "是" if v else "否"


# ======================= 記號運算式 =======================
# 記號：數字字串（可為 "2/3"）、+ - * / ^ ( )、"u-"（負號）、"abs"（其後接括號）

def N(x):
    """帶號數的記號，負數加括號。"""
    x = Fraction(x)
    return ["(", "u-", canon(-x), ")"] if x < 0 else [canon(x)]


def render(tokens) -> str:
    out, stack = "", []
    i = 0
    while i < len(tokens):
        t = tokens[i]
        if t == "abs":
            out += "|"
            stack.append("|")
            i += 2  # 跳過其後的 "("
            continue
        if t == "(":
            out += "("
            stack.append(")")
        elif t == ")":
            out += stack.pop()
        elif t == "u-":
            out += "−"
        elif t in "+-*/":
            out += {"+": " + ", "-": " − ", "*": " × ", "/": " ÷ "}[t]
        elif t == "^":
            out += "^"
        else:
            out += disp(Fraction(t))
        i += 1
    return out


def evaluate(tokens) -> Fraction:
    pos = 0

    def peek():
        return tokens[pos] if pos < len(tokens) else None

    def take(expect=None):
        nonlocal pos
        t = tokens[pos]
        if expect and t != expect:
            raise ValueError("syntax")
        pos += 1
        return t

    def atom():
        t = take()
        if t == "(":
            v = expr()
            take(")")
            return v
        if t == "abs":
            take("(")
            v = expr()
            take(")")
            return abs(v)
        return Fraction(t)

    def power():
        b = atom()
        if peek() == "^":
            take()
            e = unary()
            if e.denominator != 1 or (b == 0 and e <= 0):
                raise ValueError("bad_power")
            return b ** int(e)
        return b

    def unary():
        if peek() == "u-":
            take()
            return -unary()
        return power()

    def term():
        v = unary()
        while peek() in ("*", "/"):
            op = take()
            r = unary()
            v = v * r if op == "*" else v / r
        return v

    def expr():
        v = term()
        while peek() in ("+", "-"):
            op = take()
            r = term()
            v = v + r if op == "+" else v - r
        return v

    v = expr()
    if pos != len(tokens):
        raise ValueError("trailing")
    return v


# ======================= 共用組裝 =======================

def _q(kind, seed, stem, mode, answer, givens, steps, choices=None, fields=None, visual_spec=None, table_data=None):
    return dict(kind=kind, seed=seed, stem=stem, answer_mode=mode, answer=answer, choices=choices,
                fields=fields, givens=givens, reference_steps=steps, visual_spec=visual_spec,
                table_data=table_data)


def _single(rng, correct, distractors):
    texts = [correct, *distractors]
    if len(set(texts)) != 4:
        raise AssertionError("choices_not_distinct")
    order = list(range(4))
    rng.shuffle(order)
    return [{"label": LETTERS[i], "text": texts[j]} for i, j in enumerate(order)], LETTERS[order.index(0)]


def _expr_fields(kind, seed, stem, exprs, steps=None, extra_givens=None):
    """exprs: [(key, tokens)]。題幹列出全部算式，各格為數值。"""
    fields, answer, toks = [], {}, {}
    for key, t in exprs:
        label = render(t)
        fields.append({"key": key, "label": label, "mode": "numeric"})
        v = evaluate(t)
        answer[key] = canon(v)
        toks[key] = t
    full_stem = stem + "\n" + "\n".join(f"({i + 1}) {f['label']}" for i, f in enumerate(fields))
    steps = steps or [f"{f['label']} = {disp(Fraction(answer[f['key']]))}" for f in fields]
    givens = {"tokens": toks, **(extra_givens or {})}
    return _q(kind, seed, full_stem, "multi_field", answer, givens, steps, fields=fields)


def _numline(points, lo=None, hi=None, extra=None):
    xs = [Fraction(p["x"]) for p in points]
    lo = lo if lo is not None else int(min(xs)) - 2
    hi = hi if hi is not None else int(max(xs)) + 2
    spec = {"kind": "number_line", "min": lo, "max": hi, "unit": 1,
            "points": [{"label": p["label"], "x": canon(p["x"])} for p in points]}
    spec.update(extra or {})
    return spec


# ======================= 1-2 整數的加減 =======================

def k12_b01(rng, seed):
    s = rng.randint(-9, 9)
    a, b = rng.sample(range(1, 10), 2)  # a ≠ b，保證四個算式值互異
    d1, d2 = rng.choice([1, -1]), rng.choice([1, -1])
    word = lambda d: "右" if d > 0 else "左"

    def expr(e1, e2):
        t = N(s) + ["+" if e1 > 0 else "-", str(a), "+" if e2 > 0 else "-", str(b)]
        return t

    combos = [(d1, d2)] + [(x, y) for x in (1, -1) for y in (1, -1) if (x, y) != (d1, d2)]
    token_list = [expr(x, y) for x, y in combos]
    texts = [render(t) for t in token_list]
    choices, ans = _single(rng, texts[0], texts[1:])
    tok_by_label = {c["label"]: token_list[texts.index(c["text"])] for c in choices}
    stem = (f"數線上一點從 {disp(s)} 出發，先向{word(d1)}移動 {a} 個單位，再向{word(d2)}移動 {b} 個單位。"
            "下列哪一個算式可以表示終點的坐標？")
    return _q("12_b01", seed, stem, "single_choice", ans,
              {"start": s, "moves": [d1 * a, d2 * b], "choice_tokens": tok_by_label},
              ["向右移動用加，向左移動用減。", f"終點 = {texts[0]} = {disp(s + d1 * a + d2 * b)}。"],
              choices=choices,
              visual_spec=_numline([{"label": "起點", "x": s}], -20, 20, {"moves": [d1 * a, d2 * b]}))


def k12_b02(rng, seed):
    a, b = rng.randint(2, 40), rng.randint(2, 40)
    c, d = rng.sample(range(2, 50), 2)
    e, f = rng.randint(2, 40), rng.randint(2, 40)
    sg = rng.choice([1, -1])
    return _expr_fields("12_b02", seed, "計算下列各題：", [
        ("f1", N(-a) + ["+"] + N(-b)),
        ("f2", N(-c * sg) + ["+"] + N(d * sg)),
        ("f3", N(-e) + ["+"] + N(f) + ["+"] + N(e)),
    ], extra_givens={"labels": ["同為負數", "異號", "三項抵銷"]})


def k12_b03a(rng, seed):
    a, b, c, d, e = (rng.randint(1, 40) for _ in range(5))
    return _expr_fields("12_b03a", seed, "計算下列各題：", [
        ("f1", N(-a) + ["-"] + N(b)),
        ("f2", N(-c) + ["-"] + N(-d)),
        ("f3", N(e) + ["-"] + N(-e)),
        ("f4", ["0", "-"] + N(-rng.randint(1, 40))),
    ], extra_givens={"labels": ["負減正", "負減負", "正減相反數", "零減負"]})


def k12_b03b(rng, seed):
    return _expr_fields("12_b03b", seed, "計算下列連續減法：", [
        ("f1", N(nz(rng, -30, 30)) + ["-"] + N(nz(rng, -30, 30)) + ["-"] + N(nz(rng, -30, 30))),
        ("f2", N(nz(rng, -30, 30)) + ["-"] + N(nz(rng, -30, 30)) + ["-"] + N(nz(rng, -30, 30)) + ["-"] + N(nz(rng, -30, 30))),
    ])


def k12_b04(rng, seed):
    a, b, c = nz(rng, -30, 30), nz(rng, -30, 30), nz(rng, -30, 30)
    p, q, r = rng.randint(1, 30), nz(rng, -20, 20), nz(rng, -20, 20)
    x, y = rng.randint(2, 40), rng.randint(2, 40)
    u, v, w = nz(rng, -25, 25), nz(rng, -25, 25), nz(rng, -25, 25)
    return _expr_fields("12_b04", seed, "計算下列各題：", [
        ("f1", N(a) + ["-", "("] + N(b) + ["-"] + N(c) + [")"]),
        ("f2", ["abs", "("] + N(-p) + [")", "-", "abs", "("] + N(q) + ["-"] + N(r) + [")"]),
        ("f3", N(x) + ["+"] + N(-y) + ["-"] + N(x) + ["+"] + N(y)),
        ("f4", N(u) + ["-", "("] + N(v) + ["+"] + N(w) + [")", "+"] + N(-u)),
    ], extra_givens={"labels": ["含括號", "含絕對值", "抵銷", "綜合"]})


def k12_b05a(rng, seed):
    p, q = rng.sample(range(-30, 31), 2)
    fields = [{"key": "dist", "label": "AB 的距離", "mode": "numeric"}]
    return _q("12_b05a", seed, f"數線上 A({disp(p)})、B({disp(q)})，求 A、B 兩點的距離。", "multi_field",
              {"dist": canon(abs(p - q))}, {"A": p, "B": q},
              [f"距離 = |{disp(p)} − ({disp(q)})| = {abs(p - q)}。"], fields=fields,
              visual_spec=_numline([{"label": "A", "x": p}, {"label": "B", "x": q}]))


def k12_b05b(rng, seed):
    a, d = rng.randint(-20, 20), rng.randint(1, 15)
    fields = [{"key": "pos", "label": "P 的坐標（列出所有可能）", "mode": "set"}]
    return _q("12_b05b", seed, f"數線上 A 點坐標為 {disp(a)}，P 點到 A 點的距離為 {d}，P 點的坐標可能是多少？",
              "multi_field", {"pos": [canon(a - d), canon(a + d)]}, {"A": a, "distance": d},
              [f"P = {disp(a)} − {d} = {disp(a - d)} 或 P = {disp(a)} + {d} = {disp(a + d)}。"], fields=fields,
              visual_spec=_numline([{"label": "A", "x": a}], a - d - 2, a + d + 2))


def k12_b05c(rng, seed):
    while True:
        den = rng.choice([1, 2, 3, 4, 5])
        p = Fraction(rng.randint(-40, 40), den)
        q = Fraction(rng.randint(-40, 40), den)
        if p != q:
            break
    m = (p + q) / 2
    fields = [{"key": "mid", "label": "M 的坐標", "mode": "numeric"}]
    return _q("12_b05c", seed, f"數線上 A({disp(p)})、B({disp(q)})，M 為 AB 的中點，求 M 的坐標。", "multi_field",
              {"mid": canon(m)}, {"A": canon(p), "B": canon(q)},
              [f"M = ({disp(p)} + ({disp(q)})) ÷ 2 = {disp(m)}。"], fields=fields,
              visual_spec=_numline([{"label": "A", "x": p}, {"label": "B", "x": q}]))


STATIONS = "甲乙丙丁戊"


def _m01_scene(seed):
    """12_m01a、12_m01b 共用：同 seed 同場景。"""
    rng = Random(f"12_m01-scene-{seed}")
    while True:
        xs = sorted(rng.sample(range(-12, 13), 5))
        if min(b - a for a, b in zip(xs, xs[1:])) >= 2:
            break
    origin = rng.randrange(5)
    xs = [x - xs[origin] for x in xs]  # 以某站為原點
    return {"stations": [{"name": n, "x": x} for n, x in zip(STATIONS, xs)], "origin": STATIONS[origin]}


def _scene_text(scene):
    parts = "、".join(f"{s['name']}站 {disp(s['x'])}" for s in scene["stations"])
    return f"一條東西向的直路上有五個站，以{scene['origin']}站為原點、向東為正，坐標依序為：{parts}。"


def k12_m01a(rng, seed):
    scene = _m01_scene(seed)
    st = rng.choice(scene["stations"])
    d = rng.randint(1, 12)
    ans = sorted({st["x"] - d, st["x"] + d})
    stem = _scene_text(scene) + f"小明站在離{st['name']}站 {d} 個單位的地方，他所在位置的坐標可能是多少？列出所有可能。"
    return _q("12_m01a", seed, stem, "set", [canon(v) for v in ans],
              {"scene": scene, "station": st["name"], "distance": d},
              [f"{st['name']}站坐標 {disp(st['x'])}，向西或向東 {d} 個單位：{disp(ans[0])}、{disp(ans[1])}。"],
              visual_spec=_numline([{"label": s["name"], "x": s["x"]} for s in scene["stations"]], -20, 20))


def k12_m01b(rng, seed):
    scene = _m01_scene(seed)
    xs = [s["x"] for s in scene["stations"]]
    while True:
        p = rng.randint(xs[0] + 1, xs[-1] - 1)
        if p in xs:
            continue
        a, b = rng.sample(scene["stations"], 2)
        d1, d2 = abs(p - a["x"]), abs(p - b["x"])
        cands = {a["x"] - d1, a["x"] + d1} & {b["x"] - d2, b["x"] + d2}
        if cands == {p}:
            break
    intervals = [f"{STATIONS[i]}站和{STATIONS[i + 1]}站之間" for i in range(4)]
    k = next(i for i in range(4) if xs[i] < p < xs[i + 1])
    choices, ans = _single(rng, intervals[k], [t for i, t in enumerate(intervals) if i != k])
    stem = (_scene_text(scene) + f"小華在這條路上，離{a['name']}站 {d1} 個單位，離{b['name']}站 {d2} 個單位。"
            "小華在哪兩個相鄰的站之間？")
    return _q("12_m01b", seed, stem, "single_choice", ans,
              {"scene": scene, "A": a["name"], "dA": d1, "B": b["name"], "dB": d2, "position": p},
              [f"離{a['name']}站 {d1}：{disp(a['x'] - d1)} 或 {disp(a['x'] + d1)}。",
               f"離{b['name']}站 {d2}：{disp(b['x'] - d2)} 或 {disp(b['x'] + d2)}。",
               f"同時符合的是 {disp(p)}，在{intervals[k]}。"],
              choices=choices,
              visual_spec=_numline([{"label": s["name"], "x": s["x"]} for s in scene["stations"]], -20, 20))


# 3×3 幻方：每格是 (c, x, y) 的線性式
_MAGIC = [[(1, 0, -1), (1, 1, 1), (1, -1, 0)],
          [(1, -1, 1), (1, 0, 0), (1, 1, -1)],
          [(1, 1, 0), (1, -1, -1), (1, 0, 1)]]


def _rank(rows):
    m = [list(map(Fraction, r)) for r in rows]
    rank, col = 0, 0
    ncol = len(m[0]) if m else 0
    while rank < len(m) and col < ncol:
        piv = next((i for i in range(rank, len(m)) if m[i][col] != 0), None)
        if piv is None:
            col += 1
            continue
        m[rank], m[piv] = m[piv], m[rank]
        for i in range(len(m)):
            if i != rank and m[i][col] != 0:
                f = m[i][col] / m[rank][col]
                m[i] = [a - f * b for a, b in zip(m[i], m[rank])]
        rank += 1
        col += 1
    return rank


def k12_m02(rng, seed):
    while True:
        c, x, y = rng.randint(-5, 5), nz(rng, -6, 6), nz(rng, -6, 6)
        if abs(x) == abs(y):
            continue
        grid = [[c * u + x * v + y * w for (u, v, w) in row] for row in _MAGIC]
        flat = [v for row in grid for v in row]
        if len(set(flat)) == 9 and any(v < 0 for v in flat):
            break
    cells = [(r, k) for r in range(3) for k in range(3)]
    while True:
        known = rng.sample(cells, 4)
        if _rank([_MAGIC[r][k] for r, k in known]) == 3:
            break
    blanks = [cell for cell in cells if cell not in known]
    keys = [f"r{r + 1}c{k + 1}" for r, k in blanks]
    rows = [[disp(grid[r][k]) if (r, k) in known else None for k in range(3)] for r in range(3)]
    fields = [{"key": key, "label": f"第 {r + 1} 列第 {k + 1} 行", "mode": "numeric"} for key, (r, k) in zip(keys, blanks)]
    return _q("12_m02", seed,
              "下表是一個 3×3 幻方：每一列、每一行和兩條對角線上的三個數相加都相等。填出 5 個空格。",
              "multi_field", {key: canon(grid[r][k]) for key, (r, k) in zip(keys, blanks)},
              {"known": [{"row": r, "col": k, "value": grid[r][k]} for r, k in known], "magic_sum": 3 * c},
              ["中心格等於幻和的三分之一；先找只缺一格的線求出它。", f"幻和為 {disp(3 * c)}。"],
              fields=fields, table_data={"rows": rows})


# ======================= 1-3 整數的乘除 =======================

def k13_b01a(rng, seed):
    a, b = rng.randint(2, 15), rng.randint(2, 15)
    c, d, e = rng.randint(2, 9), rng.randint(2, 9), rng.randint(2, 9)
    p, q, r = rng.choice([4, 5, 25, 20]), rng.randint(2, 30), rng.choice([2, 4, 5])
    w, x, y, z = (rng.randint(2, 6) for _ in range(4))
    return _expr_fields("13_b01a", seed, "計算下列各題：", [
        ("f1", N(a) + ["*"] + N(-b)),
        ("f2", N(-rng.randint(1, 30)) + ["*", "0"]),
        ("f3", N(-c) + ["*"] + N(-d) + ["*"] + N(-e)),
        ("f4", N(-p) + ["*", "("] + N(q) + ["*"] + N(-r) + [")"]),
        ("f5", N(-w) + ["*"] + N(x) + ["*"] + N(-y) + ["*"] + N(-z)),
    ], extra_givens={"labels": ["正乘負", "乘以零", "三個負數", "結合律", "四個因數"]})


def k13_b01b(rng, seed):
    a, b, c = nz(rng, -9, 9), nz(rng, -9, 9), nz(rng, -9, 9)
    q1 = nz(rng, -9, 9)
    d, e = nz(rng, -9, 9), nz(rng, -9, 9)
    f, g, h = nz(rng, -6, 6), nz(rng, -6, 6), nz(rng, -6, 6)
    return _expr_fields("13_b01b", seed, "計算下列各題（皆可整除）：", [
        ("f1", N(a * c * q1) + ["/"] + N(c) + ["*"] + N(b)),            # 先除後乘
        ("f2", N(d) + ["*"] + N(e * q1) + ["/"] + N(e)),                # 先乘後除
        ("f3", N(f * g * h) + ["/"] + N(f) + ["/"] + N(g)),             # 連除
    ])


def k13_b02(rng, seed):
    fs = rng.sample(range(2, 13), 4)
    prod = fs[0] * fs[1] * fs[2] * fs[3]
    negs = rng.choice([[0], [0, 1, 2], [1], [3], [0, 2, 3], [1, 2, 3]])
    signed = [-f if i in negs else f for i, f in enumerate(fs)]
    zi = rng.randrange(4)
    with_zero = [0 if i == zi else f for i, f in enumerate(fs)]
    ex = [
        ("f1", sum(([*N(f), "*"] for f in reversed(fs)), [])[:-1]),
        ("f2", sum(([*N(f), "*"] for f in signed), [])[:-1]),
        ("f3", sum(([*N(f), "*"] for f in with_zero), [])[:-1]),
    ]
    head = " × ".join(map(str, fs))
    return _expr_fields("13_b02", seed, f"已知 {head} = {prod}，利用這個結果求下列各題：", ex,
                        extra_givens={"factors": fs, "product": prod})


def k13_b03(rng, seed):
    while True:
        exprs, claims, ok = [], [], []
        for i in range(5):
            t = rng.randrange(3)
            if t == 0:
                tk = N(nz(rng, -12, 12)) + ["*"] + N(nz(rng, -12, 12))
            elif t == 1:
                dv = nz(rng, -9, 9)
                tk = N(dv * nz(rng, -9, 9)) + ["/"] + N(dv)
            else:
                tk = N(nz(rng, -9, 9)) + ["*"] + N(nz(rng, -9, 9)) + ["*"] + N(nz(rng, -5, 5))
            v = evaluate(tk)
            right = rng.random() < 0.5
            claim = v if right or v == 0 else -v
            exprs.append(tk)
            claims.append(claim)
            ok.append(claim == v)
        if any(ok) and not all(ok):
            break
    p, q = rng.choice([(2, 1), (4, 2), (5, 3), (3, 1)])
    keys = [f"v{i + 1}" for i in range(5)]
    fields = [{"key": k, "label": f"第 {i + 1} 題的正確答案", "mode": "numeric"} for i, k in enumerate(keys)]
    fields.append({"key": "score", "label": "小安的得分", "mode": "numeric"})
    score = p * sum(ok) - q * (5 - sum(ok))
    answer = {k: canon(evaluate(t)) for k, t in zip(keys, exprs)}
    answer["score"] = canon(score)
    lines = "\n".join(f"({i + 1}) {render(t)} = {disp(c)}" for i, (t, c) in enumerate(zip(exprs, claims)))
    stem = (f"小安寫了下面五題的答案。每題答對得 {p} 分、答錯扣 {q} 分。\n{lines}\n"
            "寫出每題的正確答案，並求小安的得分。")
    return _q("13_b03", seed, stem, "multi_field", answer,
              {"tokens": dict(zip(keys, exprs)), "claims": [canon(c) for c in claims], "right": p, "wrong": q},
              [f"第 {i + 1} 題 {'對' if o else '錯'}。" for i, o in enumerate(ok)] +
              [f"得分 = {p} × {sum(ok)} − {q} × {5 - sum(ok)} = {disp(score)}。"],
              fields=fields, table_data={"rows": [[str(i + 1), render(t), disp(c)] for i, (t, c) in enumerate(zip(exprs, claims))],
                                         "header": ["題號", "算式", "小安的答案"]})


def k13_b04(rng, seed):
    a, b, c = nz(rng, -15, 15), nz(rng, -15, 15), nz(rng, -6, 6)
    while (a - b) * c == 0:
        a, b = nz(rng, -15, 15), nz(rng, -15, 15)
    d1 = _divisor(rng, (a - b) * c)
    p, q = nz(rng, -20, 20), nz(rng, -20, 20)
    while p == q:
        q = nz(rng, -20, 20)
    k = _divisor(rng, abs(p - q))
    r = nz(rng, -20, 20)
    s, t = nz(rng, -9, 9), nz(rng, -9, 9)
    while s == t:
        t = nz(rng, -9, 9)
    m = (s - t) * nz(rng, -6, 6)
    w = nz(rng, -6, 6)
    g = rng.randint(1, 9)
    hh = nz(rng, -6, 6)
    ii = nz(rng, -6, 6)
    jj = ii * nz(rng, -9, 9)
    return _expr_fields("13_b04", seed, "計算下列各題（除法皆整除）：", [
        ("f1", ["("] + N(a) + ["-"] + N(b) + [")", "*"] + N(c) + ["/"] + N(d1)),
        ("f2", ["abs", "("] + N(p) + ["-"] + N(q) + [")", "/"] + N(k) + ["+"] + N(r)),
        ("f3", N(m) + ["/", "("] + N(s) + ["-"] + N(t) + [")", "*"] + N(w)),
        ("f4", ["u-", "abs", "("] + N(-g) + [")", "*"] + N(hh) + ["-"] + N(jj) + ["/"] + N(ii)),
    ])


def k13_b05(rng, seed):
    a = rng.randint(2, 19)
    b, c = rng.randint(11, 60), rng.randint(11, 60)
    near = rng.choice([99, 101, 199, 999, 1001, 98, 102])
    k = nz(rng, -25, 25)
    near2 = rng.choice([49, 51, 999, 201, 299])
    j = rng.randint(2, 30)
    x, y = rng.randint(2, 40), rng.randint(2, 40)
    m = rng.randint(2, 15)
    return _expr_fields("13_b05", seed, "利用分配律計算下列各題：", [
        ("f1", N(-a) + ["*"] + N(b) + ["+"] + N(-a) + ["*"] + N(c)),
        ("f2", N(near) + ["*"] + N(k)),
        ("f3", N(-j) + ["*"] + N(near2)),
        ("f4", N(-m) + ["*"] + N(x) + ["-"] + N(-m) + ["*"] + N(y)),
    ], extra_givens={"labels": ["負公因數", "近整十百千", "近整十百千", "負公因數"]})


def k13_b06(rng, seed):
    total = rng.choice([20, 25, 30, 40, 50])
    right = rng.randint(total // 3, total - 2)
    blank = rng.randint(0, total - right - 1)
    wrong = total - right - blank
    p, q = rng.choice([(4, 1), (5, 2), (3, 1), (5, 1), (4, 2)])
    score = p * right - q * wrong
    fields = [{"key": "score", "label": "總分", "mode": "numeric"}]
    stem = (f"一份測驗共 {total} 題，答對一題得 {p} 分，答錯一題倒扣 {q} 分，未作答不給分也不扣分。"
            f"小芳答對 {right} 題、未作答 {blank} 題，其餘都答錯，她的總分是多少？")
    return _q("13_b06", seed, stem, "multi_field", {"score": canon(score)},
              {"total": total, "right": right, "blank": blank, "p": p, "q": q},
              [f"答錯 {total} − {right} − {blank} = {wrong} 題。",
               f"總分 = {p} × {right} + ({disp(-q)}) × {wrong} = {disp(score)}。"], fields=fields)


def k13_b07(rng, seed):
    a, b = rng.randint(1, 6), rng.randint(1, 6)
    n = rng.randint(5, 20)
    k = rng.randint(0, n)
    start = rng.randint(-10, 10)
    end = start + a * k - b * (n - k)
    fields = [{"key": "end", "label": "最後的坐標", "mode": "numeric"}]
    stem = (f"一枚棋子放在數線上 {disp(start)} 的位置。擲一枚硬幣，出現正面就向右移 {a} 格，出現反面就向左移 {b} 格。"
            f"共擲了 {n} 次，其中正面 {k} 次。棋子最後停在哪個坐標？")
    return _q("13_b07", seed, stem, "multi_field", {"end": canon(end)},
              {"start": start, "right": a, "left": b, "n": n, "heads": k},
              [f"反面 {n - k} 次。", f"{disp(start)} + {a} × {k} + ({disp(-b)}) × {n - k} = {disp(end)}。"],
              fields=fields)


def k13_m01(rng, seed):
    p, q = rng.randint(2, 5), rng.randint(1, 3)
    x, y, z = rng.randint(1, 15), rng.randint(1, 15), rng.randint(0, 6)
    total = x + y + z
    score = p * x - q * y
    fields = [{"key": "made", "label": "投進的次數", "mode": "numeric"}]
    stem = (f"投籃遊戲：投進得 {p} 分，沒投進扣 {q} 分，踩線犯規得 0 分。阿哲共投了 {total} 次，"
            f"其中犯規 {z} 次，總分是 {disp(score)} 分。他投進了幾次？")
    return _q("13_m01", seed, stem, "multi_field", {"made": canon(x)},
              {"p": p, "q": q, "total": total, "foul": z, "score": score},
              [f"沒犯規的有 {total - z} 次。", f"設投進 x 次，{p}x − {q}({total - z} − x) = {disp(score)}。",
               f"x = {x}。"], fields=fields)


def _distinct_nine(rng):
    while True:
        nums = rng.sample([v for v in range(-12, 13) if v], 9)
        if any(v < 0 for v in nums) and any(v > 0 for v in nums):
            return nums


def _best(nums, k, maximize):
    best, sets = None, []
    for comb in combinations(nums, k):
        p = 1
        for v in comb:
            p *= v
        if best is None or (p > best if maximize else p < best):
            best, sets = p, [comb]
        elif p == best:
            sets.append(comb)
    return best, sets


def _m02(kind, rng, seed, k, maximize):
    while True:
        nums = _distinct_nine(rng)
        best, sets = _best(nums, k, maximize)
        if len(sets) == 1:
            break
    pick = sorted(sets[0])
    word = "最大" if maximize else "最小"
    stem = (f"從 {'、'.join(disp(v) for v in nums)} 這九個數中選出 {k} 個相乘，要使乘積{word}，"
            f"應選哪 {k} 個數？")
    return _q(kind, seed, stem, "set", [canon(v) for v in pick], {"numbers": nums, "k": k, "best": best},
              [f"乘積{word}為 {disp(best)}，選 {'、'.join(disp(v) for v in pick)}。",
               "先看負數個數決定正負，再比較絕對值。"])


def k13_m02a(rng, seed):
    return _m02("13_m02a", rng, seed, 3, True)


def k13_m02b(rng, seed):
    return _m02("13_m02b", rng, seed, 4, False)


# ======================= 1-4 指數律與科學記號 =======================

def k14_b01(rng, seed):
    kinds = rng.sample(["pos", "negpar", "outside", "frac"], 4)
    fields, answer, items = [], {}, []
    for i, t in enumerate(kinds):
        n = rng.randint(2, 6)
        if t == "pos":
            b = rng.randint(2, 9)
            text, base, sign = " × ".join([str(b)] * n), Fraction(b), "無"
        elif t == "negpar":
            b = rng.randint(2, 9)
            text, base, sign = " × ".join([f"(−{b})"] * n), Fraction(-b), "無"
        elif t == "outside":
            b = rng.randint(2, 9)
            text, base, sign = "−(" + " × ".join([str(b)] * n) + ")", Fraction(b), "−"
        else:
            num, den = rng.choice([(1, 2), (2, 3), (3, 4), (1, 5), (2, 5), (3, 5)])
            neg = rng.random() < 0.5
            one = f"(−{num}/{den})" if neg else f"({num}/{den})"
            text, base, sign = " × ".join([one] * n), Fraction(-num if neg else num, den), "無"
        k = f"q{i + 1}"
        fields += [{"key": f"{k}_sign", "label": f"({i + 1}) 括號外符號", "mode": "select", "choices": ["無", "−"]},
                   {"key": f"{k}_base", "label": f"({i + 1}) 底數", "mode": "numeric"},
                   {"key": f"{k}_exp", "label": f"({i + 1}) 指數", "mode": "numeric"}]
        answer.update({f"{k}_sign": sign, f"{k}_base": canon(base), f"{k}_exp": str(n)})
        items.append({"text": text, "type": t, "base": canon(base), "exp": n, "sign": sign})
    stem = ("把下列連乘寫成指數形式，分別填出括號外的符號、底數和指數。\n" +
            "\n".join(f"({i + 1}) {it['text']}" for i, it in enumerate(items)))
    return _q("14_b01", seed, stem, "multi_field", answer, {"items": items},
              ["負數或分數當底數時要加括號，括號外的負號不屬於底數。"], fields=fields)


def k14_b02(rng, seed):
    a, n = rng.randint(2, 9), rng.randint(2, 4)
    b, m = rng.randint(2, 6), rng.randint(2, 5)
    c, k = rng.randint(2, 6), rng.randint(2, 4)
    d, e = rng.randint(2, 9), rng.choice([2, 4])
    return _expr_fields("14_b02", seed, "計算下列各題：", [
        ("f1", [str(a), "^", str(n)]),
        ("f2", ["(", "u-", str(b), ")", "^", str(m)]),
        ("f3", ["u-", "(", "u-", str(c), ")", "^", str(k)]),
        ("f4", ["u-", str(d), "^", str(e)]),
    ], extra_givens={"labels": ["正底數", "負底數（奇或偶次）", "括號外負號", "負號不在括號內的偶次方"]})


def k14_b03(rng, seed):
    forms = []
    while True:
        forms = []
        for i in range(6):
            a, n = rng.randint(2, 9), rng.randint(2, 5)
            f = rng.randrange(4)
            if f == 0:
                tk = ["(", "u-", str(a), ")", "^", str(n)]
            elif f == 1:
                tk = ["u-", str(a), "^", str(n)]
            elif f == 2:
                tk = ["u-", "(", "u-", str(a), ")", "^", str(n)]
            else:
                tk = [str(a), "^", str(n)]
            forms.append(tk)
        vals = [evaluate(t) > 0 for t in forms]
        if any(vals) and not all(vals):
            break
    keys = [f"p{i + 1}" for i in range(6)]
    fields = [{"key": k, "label": f"{render(t)} 是正數嗎？", "mode": "select", "choices": ["是", "否"]}
              for k, t in zip(keys, forms)]
    stem = "判斷下列各數是否為正數：\n" + "\n".join(f"({i + 1}) {render(t)}" for i, t in enumerate(forms))
    return _q("14_b03", seed, stem, "multi_field", {k: _tf(evaluate(t) > 0) for k, t in zip(keys, forms)},
              {"tokens": dict(zip(keys, forms))},
              ["負底數的偶次方為正、奇次方為負；括號外的負號最後再加上。"], fields=fields)


def k14_b04(rng, seed):
    n = rng.randint(3, 9)
    seq = []
    for i in range(1, n + 1):
        seq += ["(", "u-", "1", ")", "^", str(i), "+"]
    seq = seq[:-1]
    a, b, c = nz(rng, -6, 6), rng.randint(2, 5), nz(rng, -20, 20)
    p, q, r = nz(rng, -9, 9), nz(rng, -9, 9), rng.randint(2, 4)
    while p == q:
        q = nz(rng, -9, 9)
    d = rng.randint(2, 6)
    dv = _divisor(rng, d * d)
    w = nz(rng, -5, 5)
    return _expr_fields("14_b04", seed, "計算下列各題：", [
        ("f1", seq),
        ("f2", N(a) + ["*"] + N(b) + ["^", "2", "-"] + N(c)),
        ("f3", ["("] + N(p) + ["-"] + N(q) + [")", "^", "2", "*"] + N(r)),
        ("f4", ["u-", str(d), "^", "2", "/"] + N(dv) + ["*"] + N(w)),
    ], extra_givens={"labels": ["−1 的連續次方", "乘減", "括號平方", "負號乘除"]})


def k14_b05a(rng, seed):
    n = rng.randint(1, 7)
    v = Fraction(1, 10 ** n)
    fields = [{"key": "num", "label": "分數的分子", "mode": "numeric"},
              {"key": "den", "label": "分數的分母", "mode": "numeric"},
              {"key": "dec", "label": "小數", "mode": "numeric", "form": "decimal"}]
    return _q("14_b05a", seed, f"把 10^({disp(-n)}) 分別寫成分數（分子為 1）和小數。", "multi_field",
              {"num": "1", "den": str(10 ** n), "dec": dec(v)}, {"exponent": -n},
              [f"10^({disp(-n)}) = 1/10^{n} = 1/{10 ** n} = {dec(v)}。"], fields=fields)


def k14_b05b(rng, seed):
    n = rng.randint(1, 9)
    fields = [{"key": "exp", "label": "指數", "mode": "numeric"}]
    return _q("14_b05b", seed, f"把 {dec(Fraction(1, 10 ** n))} 寫成 10 的次方，指數是多少？", "multi_field",
              {"exp": str(-n)}, {"decimal": dec(Fraction(1, 10 ** n))},
              [f"小數點後第 {n} 位是 1，所以等於 10^({disp(-n)})。"], fields=fields)


def _mantissa(rng, sig=None):
    sig = sig or rng.randint(1, 3)
    digits = [rng.randint(1, 9)] + [rng.randint(0, 9) for _ in range(sig - 1)]
    if sig > 1 and digits[-1] == 0:
        digits[-1] = rng.randint(1, 9)
    return Fraction(int("".join(map(str, digits))), 10 ** (sig - 1))


def _sci_fields(prefix, label):
    return [{"key": f"{prefix}_m", "label": f"{label} 係數", "mode": "numeric", "form": "decimal"},
            {"key": f"{prefix}_e", "label": f"{label} 指數", "mode": "numeric"}]


def _to_sci(v):
    v = Fraction(v)
    e = 0
    while v >= 10:
        v /= 10
        e += 1
    while v < 1:
        v *= 10
        e -= 1
    return v, e


def k14_b06(rng, seed):
    items = []
    m = _mantissa(rng, rng.randint(2, 3)); e = rng.randint(8, 12)
    items.append(("大整數", m * 10 ** e, str(int(m * 10 ** e))))
    m = _mantissa(rng, rng.randint(2, 4)); e = rng.randint(3, 5)
    while (m * 10 ** e).denominator != 1:
        e += 1
    items.append(("一般整數", m * 10 ** e, str(int(m * 10 ** e))))
    m = _mantissa(rng, rng.randint(1, 3)); e = -rng.randint(2, 6)
    items.append(("小數", m * Fraction(10) ** e, dec(m * Fraction(10) ** e)))
    while True:
        den = 2 ** rng.randint(0, 4) * 5 ** rng.randint(0, 4)
        num = rng.randint(1, 9)
        f = Fraction(num, den)
        if f.denominator > 1 and f < 1:
            break
    items.append(("分數", f, f"{f.numerator}/{f.denominator}"))
    rng.shuffle(items)
    fields, answer = [], {}
    for i, (_, v, _) in enumerate(items):
        mm, ee = _to_sci(v)
        fields += _sci_fields(f"q{i + 1}", f"({i + 1})")
        answer[f"q{i + 1}_m"], answer[f"q{i + 1}_e"] = dec(mm), str(ee)
    stem = "把下列各數寫成科學記號 a × 10^n（1 ≤ a < 10），填出係數 a 和指數 n：\n" + \
           "\n".join(f"({i + 1}) {s}" for i, (_, _, s) in enumerate(items))
    return _q("14_b06", seed, stem, "multi_field", answer,
              {"items": [{"type": t, "value": canon(v), "shown": s} for t, v, s in items]},
              ["移動小數點，使係數介於 1 和 10 之間；向左移幾位指數加幾，向右移幾位指數減幾。"], fields=fields)


def k14_b07a(rng, seed):
    from_u, to_u, k = rng.choice([("公里", "公尺", 3), ("公里", "公分", 5), ("公里", "毫米", 6), ("公噸", "公克", 6)])
    m = _mantissa(rng, rng.randint(1, 3))
    j = rng.randint(1, 4)
    while (m * 10 ** j).denominator != 1:
        j += 1
    x = int(m * 10 ** j)
    v = x * 10 ** k
    mm, ee = _to_sci(v)
    fields = _sci_fields("a", "")
    stem = f"{x} {from_u}等於多少{to_u}？用科學記號 a × 10^n 表示，填出 a 和 n。（1 {from_u} = 10^{k} {to_u}）"
    return _q("14_b07a", seed, stem, "multi_field", {"a_m": dec(mm), "a_e": str(ee)},
              {"value": x, "from": from_u, "to": to_u, "power": k},
              [f"{x} × 10^{k} = {sci(mm, ee)}。"], fields=fields)


def k14_b07b(rng, seed):
    unit = rng.choice([("毫米", "公尺", -3), ("微米", "公尺", -6), ("公分", "公里", -5), ("毫克", "公斤", -6)])
    from_u, to_u, k = unit
    m = _mantissa(rng, rng.randint(1, 3))
    j = rng.randint(-2, 2)
    x = m * Fraction(10) ** j
    v = x * Fraction(10) ** k
    mm, ee = _to_sci(v)
    fields = _sci_fields("a", "")
    stem = (f"{dec(x)} {from_u}等於多少{to_u}？用科學記號 a × 10^n 表示，填出 a 和 n。"
            f"（1 {from_u} = 10^({disp(k)}) {to_u}）")
    return _q("14_b07b", seed, stem, "multi_field", {"a_m": dec(mm), "a_e": str(ee)},
              {"value": dec(x), "from": from_u, "to": to_u, "power": k},
              [f"{dec(x)} × 10^({disp(k)}) = {sci(mm, ee)}。"], fields=fields)


def k14_b08(rng, seed):
    m = _mantissa(rng, rng.randint(1, 2))
    e = -rng.randint(2, 5)
    avg = m * Fraction(10) ** e
    n = rng.choice([4, 5, 8, 20, 25, 40, 50, 125, 200, 250, 500])
    total = avg * n
    fields = _sci_fields("a", "")
    stem = f"一疊紙共 {n} 張，總厚度為 {dec(total)} 公分。平均每張紙厚幾公分？用科學記號 a × 10^n 表示，填出 a 和 n。"
    return _q("14_b08", seed, stem, "multi_field", {"a_m": dec(m), "a_e": str(e)},
              {"count": n, "total": dec(total)},
              [f"{dec(total)} ÷ {n} = {dec(avg)} = {sci(m, e)}。"], fields=fields)


def k14_b09(rng, seed):
    m = _mantissa(rng, rng.randint(1, 4))
    places = len(dec(m).split(".")[1]) if "." in dec(m) else 0
    n = rng.randint(max(places, 2), 15)
    value = int(m * 10 ** n)
    fields = [{"key": "digits", "label": "位數", "mode": "numeric"}]
    return _q("14_b09", seed, f"把 {sci(m, n)} 寫成一般的整數，這個整數是幾位數？", "multi_field",
              {"digits": str(n + 1)}, {"mantissa": dec(m), "exponent": n},
              [f"{sci(m, n)} = {value}。", f"係數是個位數，乘以 10^{n} 後共 {n + 1} 位。"], fields=fields)


def k14_b10(rng, seed):
    while True:
        g1 = [(_mantissa(rng, 2), e) for e in rng.sample(range(-6, 7), 3)]
        e2 = rng.randint(-8, 8)
        g2 = [(m, e2) for m in {_mantissa(rng, 2) for _ in range(6)}][:3]
        if len(g2) == 3 and len({m for m, _ in g2}) == 3:
            break
    lab1, lab2 = list("ABC"), list("DEF")
    val = lambda me: me[0] * Fraction(10) ** me[1]
    o1 = [l for l, me in sorted(zip(lab1, g1), key=lambda t: val(t[1]))]
    o2 = [l for l, me in sorted(zip(lab2, g2), key=lambda t: val(t[1]))]
    fields = ([{"key": f"g1_{i + 1}", "label": f"第一組由小到大第 {i + 1} 個", "mode": "select", "choices": lab1} for i in range(3)] +
              [{"key": f"g2_{i + 1}", "label": f"第二組由小到大第 {i + 1} 個", "mode": "select", "choices": lab2} for i in range(3)])
    answer = {f"g1_{i + 1}": o1[i] for i in range(3)} | {f"g2_{i + 1}": o2[i] for i in range(3)}
    stem = ("把下列兩組數各自由小到大排列，填代號。\n第一組：" +
            "、".join(f"{l}：{sci(m, e)}" for l, (m, e) in zip(lab1, g1)) + "\n第二組：" +
            "、".join(f"{l}：{sci(m, e)}" for l, (m, e) in zip(lab2, g2)))
    return _q("14_b10", seed, stem, "multi_field", answer,
              {"group1": [{"label": l, "m": dec(m), "e": e} for l, (m, e) in zip(lab1, g1)],
               "group2": [{"label": l, "m": dec(m), "e": e} for l, (m, e) in zip(lab2, g2)]},
              ["係數都在 1 和 10 之間時，指數大的數較大；指數相同時比較係數。"], fields=fields)


def k14_m01(rng, seed):
    b = rng.randint(2, 9)
    levels = rng.randint(3, 5)  # 容器層數
    names = ["倉庫", "貨櫃", "大箱", "中箱", "小盒"][:levels]
    items = b ** levels
    containers = sum(b ** i for i in range(levels))
    desc = "；".join(f"每個{names[i]}裡有 {b} 個{names[i + 1]}" for i in range(levels - 1))
    fields = [{"key": "items", "label": "零件總數", "mode": "numeric"},
              {"key": "boxes", "label": "容器總數（含最外層）", "mode": "numeric"}]
    stem = (f"一個{names[0]}裡的物品這樣裝：{desc}；每個{names[-1]}裡有 {b} 個零件。"
            f"這個{names[0]}裡一共有多少個零件？包含{names[0]}本身，一共有多少個容器？")
    return _q("14_m01", seed, stem, "multi_field", {"items": str(items), "boxes": str(containers)},
              {"branch": b, "levels": levels},
              [f"零件 = {b}^{levels} = {items}。", "容器 = " + " + ".join(f"{b}^{i}" for i in range(levels)) + f" = {containers}。"],
              fields=fields)


def k14_m02a(rng, seed):
    m = _mantissa(rng, rng.randint(2, 4))
    places = len(dec(m).split(".")[1])
    d = rng.randint(places + 1, 16)
    fields = [{"key": "exp", "label": "n", "mode": "numeric"}]
    return _q("14_m02a", seed, f"某正整數寫成科學記號是 {ddisp(m)} × 10^n，它是 {d} 位數。求 n。", "multi_field",
              {"exp": str(d - 1)}, {"mantissa": dec(m), "digits": d},
              [f"係數是 1 位整數，{d} 位數表示要乘以 10^{d - 1}，n = {d - 1}。"], fields=fields)


def k14_m02b(rng, seed):
    m = _mantissa(rng, rng.randint(1, 3))
    k = rng.randint(2, 12)
    fields = [{"key": "exp", "label": "n", "mode": "numeric"}]
    return _q("14_m02b", seed,
              f"某正數寫成科學記號是 {ddisp(m)} × 10^n。把它寫成小數時，小數點後第 {k} 位是第一個不為 0 的數字。求 n。",
              "multi_field", {"exp": str(-k)}, {"mantissa": dec(m), "first_nonzero_place": k},
              [f"第一個非 0 數字在小數點後第 {k} 位，代表 10^({disp(-k)})，n = {disp(-k)}。"], fields=fields)


KINDS = {
    "12_b01": k12_b01, "12_b02": k12_b02, "12_b03a": k12_b03a, "12_b03b": k12_b03b, "12_b04": k12_b04,
    "12_b05a": k12_b05a, "12_b05b": k12_b05b, "12_b05c": k12_b05c, "12_m01a": k12_m01a,
    "12_m01b": k12_m01b, "12_m02": k12_m02,
    "13_b01a": k13_b01a, "13_b01b": k13_b01b, "13_b02": k13_b02, "13_b03": k13_b03, "13_b04": k13_b04,
    "13_b05": k13_b05, "13_b06": k13_b06, "13_b07": k13_b07, "13_m01": k13_m01, "13_m02a": k13_m02a,
    "13_m02b": k13_m02b,
    "14_b01": k14_b01, "14_b02": k14_b02, "14_b03": k14_b03, "14_b04": k14_b04, "14_b05a": k14_b05a,
    "14_b05b": k14_b05b, "14_b06": k14_b06, "14_b07a": k14_b07a, "14_b07b": k14_b07b, "14_b08": k14_b08,
    "14_b09": k14_b09, "14_b10": k14_b10, "14_m01": k14_m01, "14_m02a": k14_m02a, "14_m02b": k14_m02b,
}


def generate(kind: str, seed: int) -> dict:
    if kind not in KINDS:
        raise KeyError(f"unknown kind: {kind}")
    return KINDS[kind](Random(f"{kind}-{seed}"), seed)


# ======================= 參考判分 =======================

_DEC = re.compile(r"^-?\d+(\.\d+)?$")


def _num(s):
    s = str(s).strip().replace("−", "-").replace("－", "-").replace(",", "")
    return Fraction(s)


def _set(v):
    items = v if isinstance(v, (list, tuple)) else re.split(r"[,，、\s]+", str(v).strip())
    items = [i for i in items if str(i).strip()]
    vals = [_num(i) for i in items]
    if len(vals) != len(set(vals)):
        raise ValueError("duplicate")
    return set(vals)


def _field_ok(field, want, got):
    try:
        if field["mode"] == "select":
            return str(got).strip() == want
        if field["mode"] == "set":
            return _set(got) == _set(want)
        if field.get("form") == "decimal" and not _DEC.match(str(got).strip().replace("−", "-")):
            return False
        return _num(got) == _num(want)
    except (ValueError, ZeroDivisionError, TypeError):
        return False


def grade(q: dict, response) -> bool:
    mode = q["answer_mode"]
    if mode == "single_choice":
        return response == q["answer"]
    if mode == "set":
        try:
            return _set(response) == _set(q["answer"])
        except (ValueError, ZeroDivisionError):
            return False
    if mode == "multi_field":
        if not isinstance(response, dict) or set(response) != set(q["answer"]):
            return False
        return all(_field_ok(f, q["answer"][f["key"]], response[f["key"]]) for f in q["fields"])
    raise ValueError(mode)


if __name__ == "__main__":
    import json
    import sys
    print(json.dumps(generate(sys.argv[1] if len(sys.argv) > 1 else "12_m02",
                              int(sys.argv[2]) if len(sys.argv) > 2 else 1), ensure_ascii=False, indent=2))
