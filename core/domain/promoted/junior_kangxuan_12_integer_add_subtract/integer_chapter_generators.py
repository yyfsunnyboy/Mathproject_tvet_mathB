"""MathB 國中整數章 原創候選生成器（獨立、Python 標準函式庫）。

- 不含任何出版社原文、版面、圖或題材；所有題型皆為一般數學題的原創寫法。
- generate(kind, seed) -> dict，欄位：
    kind, seed, stem, answer_mode, answer, choices, fields, givens, reference_steps
- 精確計算（int / Fraction），同 seed 結果完全相同；單選題保證恰有一個正解。
- answer_mode:
    "true_false"     answer 為 "是" / "否"
    "single_choice"  choices 為 [{"label":"A","text":...}, ...]，answer 為正解標籤
    "multi_field"    fields 為 [{"key","label","mode","choices"?}]，answer 為 {key: 值}
    "set"            answer 為由小到大的字串清單（無序比對）
    "order"          answer 為依序排好的項目標籤清單
- 數值答案一律為標準字串："-3/4"、"12"、"0"。顯示用負號為「−」。

本檔為候選版本，尚未接入 MathB；不讀寫任何資料庫或網路。
"""
from __future__ import annotations

from fractions import Fraction
from random import Random

__all__ = ["KINDS", "generate"]

LETTERS = "ABCD"


# ---------- 格式工具 ----------

def canon(x) -> str:
    """標準答案字串（ASCII 負號、最簡分數）。"""
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def disp(x) -> str:
    """顯示字串（全形視覺負號 −）。"""
    return canon(x).replace("-", "−")


def par(x) -> str:
    """負數加括號。"""
    return f"({disp(x)})" if Fraction(x) < 0 else disp(x)


def _exp(n) -> str:
    """指數顯示：負指數加括號，如 10^(−3)。"""
    return f"({disp(n)})" if n < 0 else disp(n)


def nz(rng: Random, lo: int, hi: int) -> int:
    """lo..hi 間非零整數。"""
    while True:
        v = rng.randint(lo, hi)
        if v != 0:
            return v


def _result(kind, seed, stem, mode, answer, givens, steps, choices=None, fields=None):
    return dict(kind=kind, seed=seed, stem=stem, answer_mode=mode, answer=answer,
                choices=choices, fields=fields, givens=givens, reference_steps=steps)


def _single(rng: Random, correct: str, distractors: list[str]):
    """洗牌後回傳 (choices, answer_label)。呼叫端須保證四個文字互異且只有 correct 為真。"""
    texts = [correct, *distractors]
    if len(set(texts)) != 4:
        raise AssertionError("choices_not_distinct")
    order = list(range(4))
    rng.shuffle(order)
    choices = [{"label": LETTERS[i], "text": texts[j]} for i, j in enumerate(order)]
    answer = LETTERS[order.index(0)]
    return choices, answer


def _tf(v: bool) -> str:
    return "是" if v else "否"


# ---------- 運算式工具（給 U05 等使用） ----------

def _eval_tokens(tokens):
    """僅含 + - * / 與括號的精確求值（數字為 Fraction）。"""
    pos = 0

    def peek():
        return tokens[pos] if pos < len(tokens) else None

    def take():
        nonlocal pos
        t = tokens[pos]
        pos += 1
        return t

    def atom():
        t = take()
        if t == "(":
            v = expr()
            if take() != ")":
                raise ValueError("paren")
            return v
        return Fraction(t)

    def term():
        v = atom()
        while peek() in ("*", "/"):
            op = take()
            r = atom()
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


def _num_tok(x):
    return ["(", canon(x), ")"] if x < 0 else [canon(x)]


# ---------- C 類：觀念判斷與基本運算 ----------

def c01(rng, seed):
    k = rng.randint(2, 99)
    pool = [
        ("0 是整數。", True),
        ("0 是正整數。", False),
        ("0 是負整數。", False),
        ("0 既不是正數，也不是負數。", True),
        (f"−{k} 是整數。", True),
        (f"整數只包含正整數和負整數，不包含 0。", False),
        (f"在 −{k}、0、{k} 中，0 不是整數。", False),
    ]
    text, truth = rng.choice(pool)
    return _result("C01", seed, f"判斷下列敘述是否正確：{text}", "true_false", _tf(truth),
                   {"statement": text, "truth": truth},
                   ["整數包含正整數、0、負整數。", "0 不是正數也不是負數。"])


def c02(rng, seed):
    a, b = rng.sample(range(1, 30), 2)
    x = rng.choice([-1, 1]) * a
    y = rng.choice([-1, 1]) * b
    farther, nearer = (x, y) if abs(x) > abs(y) else (y, x)
    claim = rng.choice(["大", "小"])
    truth = (farther > nearer) if claim == "大" else (farther < nearer)
    text = f"{disp(farther)} 到原點的距離比 {disp(nearer)} 遠，所以 {disp(farther)} 比 {disp(nearer)} {claim}。"
    return _result("C02", seed, f"判斷下列敘述是否正確：{text}", "true_false", _tf(truth),
                   {"farther": canon(farther), "nearer": canon(nearer), "claim": claim},
                   [f"|{disp(farther)}| = {abs(farther)}，|{disp(nearer)}| = {abs(nearer)}。",
                    "距離原點較遠不代表數較大；帶號數的大小要看數線上的左右位置。",
                    f"{disp(farther)} {'>' if farther > nearer else '<'} {disp(nearer)}。"])


def c03(rng, seed):
    a = nz(rng, -60, 60)
    b = -a
    fields = [
        {"key": "b", "label": "b", "mode": "numeric"},
        {"key": "opp", "label": "a 與 b 互為相反數嗎？", "mode": "select", "choices": ["是", "否"]},
    ]
    return _result("C03", seed, f"若 a = {disp(a)}，且 a + b = 0，求 b，並判斷 a 與 b 是否互為相反數。",
                   "multi_field", {"b": canon(b), "opp": "是"}, {"a": canon(a)},
                   [f"b = 0 − a = {disp(b)}。", "兩數相加為 0，則兩數互為相反數。"], fields=fields)


def c04a(rng, seed):
    k = rng.randint(2, 50)
    fields = [
        {"key": "f1", "label": "|0|", "mode": "numeric"},
        {"key": "f2", "label": f"|0| + |−{k}|", "mode": "numeric"},
        {"key": "f3", "label": "|0| 是正數嗎？", "mode": "select", "choices": ["是", "否"]},
    ]
    return _result("C04a", seed, f"依序作答：|0|、|0| + |−{k}| 的值，以及 |0| 是否為正數。", "multi_field",
                   {"f1": "0", "f2": str(k), "f3": "否"}, {"k": k},
                   ["0 到原點的距離是 0，所以 |0| = 0。", f"|0| + |−{k}| = 0 + {k} = {k}。", "0 不是正數。"],
                   fields=fields)


def c04b(rng, seed):
    k = rng.randint(2, 50)
    fields = [
        {"key": "f1", "label": "0 的相反數", "mode": "numeric"},
        {"key": "f2", "label": "0 的相反數等於 0 本身嗎？", "mode": "select", "choices": ["是", "否"]},
        {"key": "f3", "label": f"−(−0) + {k}", "mode": "numeric"},
    ]
    return _result("C04b", seed, f"依序作答：0 的相反數、它是否等於 0 本身，以及 −(−0) + {k} 的值。", "multi_field",
                   {"f1": "0", "f2": "是", "f3": str(k)}, {"k": k},
                   ["−0 = 0，0 的相反數就是 0。", f"−(−0) + {k} = 0 + {k} = {k}。"], fields=fields)


def c04c(rng, seed):
    a = nz(rng, -40, 40)
    exprs = [("f1", f"{par(a)} + 0", a), ("f2", f"{par(a)} − 0", a),
             ("f3", f"0 − {par(a)}", -a), ("f4", f"{par(a)} + {par(-a)}", 0)]
    fields = [{"key": k, "label": t, "mode": "numeric"} for k, t, _ in exprs]
    return _result("C04c", seed, "依序計算：" + "、".join(t for _, t, _ in exprs) + "。", "multi_field",
                   {k: canon(v) for k, _, v in exprs}, {"a": canon(a)},
                   ["加 0 或減 0，數不變。", f"0 − {par(a)} = {disp(-a)}（等於 a 的相反數）。", "一數加上它的相反數等於 0。"],
                   fields=fields)


def c04d(rng, seed):
    n = rng.randint(1, 9)  # 正次方；禁止 0^0
    k = nz(rng, -30, 30)
    exprs = [("f1", f"0^{n}", 0), ("f2", f"{par(k)} + 0^{n}", k), ("f3", f"{par(k)} × 0^{n}", 0)]
    fields = [{"key": key, "label": t, "mode": "numeric"} for key, t, _ in exprs]
    return _result("C04d", seed, "依序計算：" + "、".join(t for _, t, _ in exprs) + "。", "multi_field",
                   {key: canon(v) for key, _, v in exprs}, {"n": n, "k": canon(k)},
                   [f"0 的 {n} 次方是 {n} 個 0 相乘，等於 0。", "任何數乘以 0 都是 0。"], fields=fields)


def c05a(rng, seed):
    a, b, c = rng.randint(-40, 60), nz(rng, -30, 30), nz(rng, -30, 30)
    v1 = a - b - c
    v2 = a - (b + c)
    v3 = a - (b - c)
    fields = [
        {"key": "f1", "label": f"{par(a)} − {par(b)} − {par(c)}", "mode": "numeric"},
        {"key": "f2", "label": f"{par(a)} − ({par(b)} + {par(c)})", "mode": "numeric"},
        {"key": "f3", "label": f"{par(a)} − ({par(b)} − {par(c)})", "mode": "numeric"},
        {"key": "f4", "label": "第 1 式和第 3 式相等嗎？", "mode": "select", "choices": ["是", "否"]},
    ]
    return _result("C05a", seed, "依序計算三個式子，並判斷第 1 式和第 3 式是否相等：" +
                   "；".join(f["label"] for f in fields[:3]) + "。", "multi_field",
                   {"f1": canon(v1), "f2": canon(v2), "f3": canon(v3), "f4": _tf(v1 == v3)},
                   {"a": canon(a), "b": canon(b), "c": canon(c)},
                   ["連減由左到右：a − b − c = a − (b + c)。", "a − (b − c) = a − b + c，c ≠ 0 時與 a − b − c 不相等。"],
                   fields=fields)


def _dist(rng, seed, kind, minus):
    a, b, c = nz(rng, -12, 12), nz(rng, -15, 15), nz(rng, -15, 15)
    op = "−" if minus else "+"
    inner = b - c if minus else b + c
    left = a * inner
    right = a * b - a * c if minus else a * b + a * c
    fields = [
        {"key": "f1", "label": f"{par(a)} × ({par(b)} {op} {par(c)})", "mode": "numeric"},
        {"key": "f2", "label": f"{par(a)} × {par(b)} {op} {par(a)} × {par(c)}", "mode": "numeric"},
        {"key": "f3", "label": "兩式相等嗎？", "mode": "select", "choices": ["是", "否"]},
    ]
    return _result(kind, seed, "依序計算兩個式子，並判斷是否相等：" +
                   "；".join(f["label"] for f in fields[:2]) + "。", "multi_field",
                   {"f1": canon(left), "f2": canon(right), "f3": _tf(left == right)},
                   {"a": canon(a), "b": canon(b), "c": canon(c)},
                   [f"乘法對{'減' if minus else '加'}法分配律：a × (b {op} c) = a × b {op} a × c。",
                    f"兩式都等於 {disp(left)}。"], fields=fields)


def c05b(rng, seed):
    return _dist(rng, seed, "C05b", False)


def c05c(rng, seed):
    return _dist(rng, seed, "C05c", True)


def c06(rng, seed):
    n = rng.choice([v for v in range(-9, 10) if v != 0])
    form = rng.randrange(5)
    if form == 0:      # 正確：1 ≤ m < 10
        m, ok = f"{rng.randint(1, 9)}.{rng.randint(0, 9)}{rng.randint(1, 9)}", True
    elif form == 1:    # 正確：整數係數 1~9
        m, ok = str(rng.randint(1, 9)), True
    elif form == 2:    # 錯：係數 < 1
        m, ok = f"0.{rng.randint(1, 9)}{rng.randint(1, 9)}", False
    elif form == 3:    # 錯：係數 ≥ 10
        m, ok = f"{rng.randint(10, 99)}.{rng.randint(1, 9)}", False
    else:              # 錯：係數恰為 10
        m, ok = "10", False
    text = f"{m} × 10^{_exp(n)}"
    return _result("C06", seed, f"判斷 {text} 是否為標準科學記號。", "true_false", _tf(ok),
                   {"mantissa": m, "exponent": n},
                   ["標準科學記號為 a × 10^n，其中 1 ≤ a < 10，n 為整數。",
                    f"係數 {m} {'符合' if ok else '不符合'} 1 ≤ a < 10。"])


# ---------- U 類：單選 ----------

def u01(rng, seed):
    d = rng.randint(3, 8)
    t = rng.randint(1, 2 * d - 1)
    while t == d:
        t = rng.randint(1, 2 * d - 1)
    value = Fraction(-t, d)
    # 常見錯誤：方向錯、多數一格、以 −1 為起點往左讀
    cands = [Fraction(t, d), Fraction(-(t + 1), d), Fraction(-(t - 1), d) if t > 1 else Fraction(-t, d + 1),
             -1 - Fraction(t, d), Fraction(-t, d + 1)]
    distract = []
    for c in cands:
        if c != value and c not in distract:
            distract.append(c)
        if len(distract) == 3:
            break
    choices, ans = _single(rng, disp(value), [disp(c) for c in distract])
    stem = (f"數線上從 −2 到 0，每 1 單位都等分成 {d} 小格。點 P 在原點左邊第 {t} 小格的刻度上，"
            "P 的坐標是多少？")
    return _result("U01", seed, stem, "single_choice", ans,
                   {"divisions": d, "ticks_left_of_zero": t, "value": canon(value)},
                   [f"每小格長 1/{d}。", f"往左 {t} 小格，坐標為 −{t}/{d} = {disp(value)}。"],
                   choices=choices)


def u02(rng, seed):
    k = rng.randint(2, 30)
    pool = [
        (f"{k} 的相反數是 −{k}。", True),
        (f"−(−{k}) 的相反數是 {k}。", False),
        ("0 的相反數是 0。", True),
        (f"−{k} 與 {k} 到原點的距離相等。", True),
        ("一數的相反數一定是負數。", False),
        (f"|−{k}| 的相反數是 {k}。", False),
        ("兩數互為相反數，則兩數相加等於 0。", True),
    ]
    while True:
        picks = rng.sample(pool, 3)
        truth = tuple(p[1] for p in picks)
        if any(truth):
            break
    names = ["甲", "乙", "丙"]
    combos = ["只有甲", "只有乙", "只有丙", "甲、乙", "甲、丙", "乙、丙", "甲、乙、丙"]
    def combo_of(tv):
        chosen = [n for n, v in zip(names, tv) if v]
        return {1: "只有" + chosen[0]}.get(len(chosen), "、".join(chosen)) if chosen else None
    correct = combo_of(truth)
    others = [c for c in combos if c != correct]
    rng.shuffle(others)
    choices, ans = _single(rng, correct, others[:3])
    stem = "下列敘述中，哪些正確？\n" + "\n".join(f"{n}：{p[0]}" for n, p in zip(names, picks))
    return _result("U02", seed, stem, "single_choice", ans,
                   {"statements": [p[0] for p in picks], "truth": list(truth)},
                   [f"{n}：{'正確' if p[1] else '錯誤'}。" for n, p in zip(names, picks)], choices=choices)


def u03(rng, seed):
    a = rng.randint(2, 9)
    d = rng.randint(3, 8)
    good = [x for x in range(-20, 21) if abs(-a + x) > d]
    bad = [x for x in range(-20, 21) if abs(-a + x) <= d]
    x0 = rng.choice(good)
    wrong = rng.sample(bad, 3)
    choices, ans = _single(rng, disp(x0), [disp(w) for w in wrong])
    stem = f"−{a} 加上下列哪一個數後，結果到原點的距離大於 {d}？"
    return _result("U03", seed, stem, "single_choice", ans,
                   {"base": -a, "distance": d, "options": [int(Fraction(c["text"].replace("−", "-"))) for c in choices]},
                   [f"−{a} + {par(x0)} = {disp(-a + x0)}，|{disp(-a + x0)}| = {abs(-a + x0)} > {d}。",
                    "其他選項的結果到原點距離都不超過 " + str(d) + "。"], choices=choices)


def u04(rng, seed):
    while True:
        a, b, c = nz(rng, -9, 9), nz(rng, -9, 9), nz(rng, -9, 9)
        eqs = [
            (f"{par(a)} × ({par(b)} + {par(c)}) = {par(a)} × {par(b)} + {par(a)} × {par(c)}", a * (b + c), a * b + a * c),
            (f"{par(a)} × ({par(b)} + {par(c)}) = {par(a)} × {par(b)} + {par(c)}", a * (b + c), a * b + c),
            (f"{par(a)} × ({par(b)} − {par(c)}) = {par(a)} × {par(b)} + {par(a)} × {par(c)}", a * (b - c), a * b + a * c),
            (f"({par(a)} + {par(b)}) × {par(c)} = {par(a)} + {par(b)} × {par(c)}", (a + b) * c, a + b * c),
            (f"{par(a)} × ({par(b)} − {par(c)}) = {par(a)} × {par(b)} − {par(c)}", a * (b - c), a * b - c),
        ]
        correct = eqs[0]
        false_ones = [e for e in eqs[1:] if e[1] != e[2]]
        if len(false_ones) >= 3:
            break
    picks = rng.sample(false_ones, 3)
    choices, ans = _single(rng, correct[0], [p[0] for p in picks])
    return _result("U04", seed, "下列哪一個等式正確？", "single_choice", ans,
                   {"a": a, "b": b, "c": c,
                    "equations": [{"text": e[0], "left": canon(e[1]), "right": canon(e[2])} for e in [correct, *picks]]},
                   ["乘法對加法分配律：a × (b + c) = a × b + a × c。",
                    "其他選項代入數值後兩邊不相等。"], choices=choices)


def _u05_expr(rng):
    t = rng.randrange(4)
    if t == 0:
        a, b, c = nz(rng, -20, 20), nz(rng, -9, 9), nz(rng, -9, 9)
        toks = [*_num_tok(a), "+", *_num_tok(b), "*", *_num_tok(c)]
        text = f"{par(a)} + {par(b)} × {par(c)}"
    elif t == 1:
        a, b, c = nz(rng, -20, 20), nz(rng, -20, 20), nz(rng, -9, 9)
        toks = ["(", *_num_tok(a), "-", *_num_tok(b), ")", "*", *_num_tok(c)]
        text = f"({par(a)} − {par(b)}) × {par(c)}"
    elif t == 2:
        d, q, a = nz(rng, -9, 9), nz(rng, -9, 9), nz(rng, -20, 20)
        toks = [*_num_tok(a), "-", *_num_tok(d * q), "/", *_num_tok(d)]
        text = f"{par(a)} − {par(d * q)} ÷ {par(d)}"
    else:
        a, b, c = nz(rng, -15, 15), nz(rng, -15, 15), nz(rng, -15, 15)
        toks = [*_num_tok(a), "-", *_num_tok(b), "+", *_num_tok(c)]
        text = f"{par(a)} − {par(b)} + {par(c)}"
    return text, toks, _eval_tokens(toks)


def u05(rng, seed):
    while True:
        items = []
        while len(items) < 4:
            e = _u05_expr(rng)
            if e[2] != 0 and all(e[0] != i[0] for i in items):
                items.append(e)
        if sum(1 for e in items if e[2] > 0) == 1:
            break
    correct = next(e for e in items if e[2] > 0)
    others = [e for e in items if e is not correct]
    choices, ans = _single(rng, correct[0], [o[0] for o in others])
    return _result("U05", seed, "下列哪一個算式的值是正數？", "single_choice", ans,
                   {"expressions": [{"text": e[0], "tokens": e[1], "value": canon(e[2])} for e in items]},
                   [f"{e[0]} = {disp(e[2])}" for e in items], choices=choices)


def u06(rng, seed):
    n = rng.randint(1, 6)
    p = 10 ** n
    correct = f"1/{p}"
    distract = [f"−{p}", f"−1/{p}", f"1/{10 * n}" if 10 * n != p else f"1/{p * 10}"]
    choices, ans = _single(rng, correct, distract)
    return _result("U06", seed, f"10^(−{n}) 等於下列哪一個數？", "single_choice", ans,
                   {"n": n, "value": canon(Fraction(1, p))},
                   [f"10^(−{n}) = 1 / 10^{n} = 1/{p}。", "負指數不是負數，也不是指數乘以 10。"], choices=choices)


# ---------- K 類：多格作答 ----------

def k01(rng, seed):
    while True:
        a, b = rng.sample(range(1, 10), 2)
        p, q = rng.randint(1, 5), rng.randint(2, 6)
        c = rng.randint(1, 9)
        e = rng.randint(1, 9)
        items = [
            (f"−{a}", Fraction(-a)),
            (f"|−{b}|", Fraction(b)),
            (f"−(−{p}/{q})", Fraction(p, q)),
            (f"−|{e}|", Fraction(-e)),
            (f"−{c}/{q + 1}", Fraction(-c, q + 1)),
        ]
        if len({v for _, v in items}) == 5:
            break
    labels = list("ABCDE")
    rng.shuffle(items)
    tagged = list(zip(labels, items))
    order = [lab for lab, (_, v) in sorted(tagged, key=lambda t: t[1][1])]
    stem = "由小到大排列下列各數，依序填入代號：" + "、".join(f"{lab}：{t}" for lab, (t, _) in tagged)
    return _result("K01", seed, stem, "order", order,
                   {"items": [{"label": lab, "text": t, "value": canon(v)} for lab, (t, v) in tagged]},
                   [f"{lab} = {disp(v)}" for lab, (t, v) in tagged] + ["依數線由左到右排列。"])


def k02(rng, seed):
    m = rng.randint(-8, 8)
    k = rng.randint(1, 9)
    s = nz(rng, -9, 9)
    direction = "右" if s > 0 else "左"
    qs = sorted({m - k + s, m + k + s})
    stem = (f"數線上點 P 到 {disp(m)} 的距離為 {k}。把 P 向{direction}移動 {abs(s)} 個單位得到 Q，"
            "列出 Q 所有可能的坐標，用逗號分隔。")
    return _result("K02", seed, stem, "set", [canon(v) for v in qs],
                   {"center": m, "distance": k, "shift": s},
                   [f"P = {disp(m)} − {k} = {disp(m - k)} 或 P = {disp(m)} + {k} = {disp(m + k)}。",
                    f"向{direction}移 {abs(s)}：Q = {disp(m - k + s)} 或 {disp(m + k + s)}。"])


def k03(rng, seed):
    while True:
        nums = []
        for _ in range(4):
            mant = Fraction(rng.randint(10, 99), 10)  # 1.0 ~ 9.9
            n = rng.randint(-6, 6)
            nums.append((mant, n, mant * Fraction(10) ** n))
        if len({v for *_, v in nums}) == 4:
            break
    labels = list("ABCD")
    tagged = list(zip(labels, nums))
    order = [lab for lab, (*_, v) in sorted(tagged, key=lambda t: t[1][2])]
    def show(m, n):
        ms = f"{float(m):.1f}"
        return f"{ms} × 10^{_exp(n)}"
    stem = "由小到大排列：" + "、".join(f"{lab}：{show(m, n)}" for lab, (m, n, _) in tagged) + "，依序填代號。"
    return _result("K03", seed, stem, "order", order,
                   {"items": [{"label": lab, "mantissa": canon(m), "exponent": n, "value": canon(v)}
                              for lab, (m, n, v) in tagged]},
                   ["先比 10 的次方，次方大者較大；次方相同再比係數。"])


def k04a(rng, seed):
    a, b, c, d = nz(rng, -12, 12), nz(rng, -20, 20), nz(rng, -20, 20), nz(rng, -20, 20)
    v = a * b + a * c - a * d
    text = f"{par(a)} × {par(b)} + {par(a)} × {par(c)} − {par(a)} × {par(d)}"
    return _result("K04a", seed, f"計算 {text}。", "multi_field", {"f1": canon(v)},
                   {"a": a, "b": b, "c": c, "d": d},
                   [f"= {par(a)} × ({par(b)} + {par(c)} − {par(d)})", f"= {par(a)} × {par(b + c - d)} = {disp(v)}"],
                   fields=[{"key": "f1", "label": "值", "mode": "numeric"}])


def k04b(rng, seed):
    x = nz(rng, 1, 30) * rng.choice([-1, 1])
    y = -nz(rng, 1, 30) * (1 if x > 0 else -1)  # 異號
    fields = [
        {"key": "f1", "label": f"{par(x)} + {par(y)}", "mode": "numeric"},
        {"key": "f2", "label": f"|{par(x)} + {par(y)}|", "mode": "numeric"},
        {"key": "f3", "label": f"|{disp(x)}| − |{disp(y)}|", "mode": "numeric"},
    ]
    return _result("K04b", seed, "依序計算：" + "；".join(f["label"] for f in fields) + "。", "multi_field",
                   {"f1": canon(x + y), "f2": canon(abs(x + y)), "f3": canon(abs(x) - abs(y))},
                   {"x": x, "y": y},
                   [f"{par(x)} + {par(y)} = {disp(x + y)}。", f"|{disp(x + y)}| = {abs(x + y)}。",
                    f"|{disp(x)}| − |{disp(y)}| = {abs(x)} − {abs(y)} = {disp(abs(x) - abs(y))}。"],
                   fields=fields)


def k04c(rng, seed):
    a, b, c, d = rng.randint(-30, 30), rng.randint(1, 30), nz(rng, -20, 20), nz(rng, -20, 20)
    v = a - (-b) - (c - d)
    text = f"{par(a)} − (−{b}) − ({par(c)} − {par(d)})"
    return _result("K04c", seed, f"計算 {text}。", "multi_field", {"f1": canon(v)},
                   {"a": a, "b": b, "c": c, "d": d},
                   [f"減去 −{b} 等於加上 {b}。", f"({par(c)} − {par(d)}) = {disp(c - d)}。", f"結果 {disp(v)}。"],
                   fields=[{"key": "f1", "label": "值", "mode": "numeric"}])


def k04d(rng, seed):
    a, e = rng.randint(-30, 30), nz(rng, -20, 20)
    dv, q, c = nz(rng, -9, 9), nz(rng, -9, 9), nz(rng, -9, 9)
    b = dv * q  # 先 b ÷ dv 整除
    toks = [*_num_tok(a), "+", *_num_tok(b), "/", *_num_tok(dv), "*", *_num_tok(c), "-", *_num_tok(e)]
    v = _eval_tokens(toks)
    assert v.denominator == 1
    text = f"{par(a)} + {par(b)} ÷ {par(dv)} × {par(c)} − {par(e)}"
    return _result("K04d", seed, f"計算 {text}。", "multi_field", {"f1": canon(v)},
                   {"tokens": toks},
                   [f"先乘除由左到右：{par(b)} ÷ {par(dv)} = {disp(q)}，{par(q)} × {par(c)} = {disp(q * c)}。",
                    f"再加減：{par(a)} + {par(q * c)} − {par(e)} = {disp(v)}。"],
                   fields=[{"key": "f1", "label": "值", "mode": "numeric"}])


def k04e(rng, seed):
    a, b = rng.randint(2, 6), rng.randint(2, 5)
    n, m = rng.randint(2, 3), rng.randint(2, 3)
    c, d = rng.randint(-9, 9), rng.randint(-9, 9)
    v = (-a) ** n + (-b) ** m - (c - d) ** 2
    text = f"(−{a})^{n} + (−{b})^{m} − ({par(c)} − {par(d)})^2"
    return _result("K04e", seed, f"計算 {text}。", "multi_field", {"f1": canon(v)},
                   {"a": a, "b": b, "n": n, "m": m, "c": c, "d": d},
                   [f"(−{a})^{n} = {disp((-a) ** n)}，(−{b})^{m} = {disp((-b) ** m)}。",
                    f"({par(c)} − {par(d)})^2 = {disp(c - d)}^2 = {(c - d) ** 2}。", f"結果 {disp(v)}。"],
                   fields=[{"key": "f1", "label": "值", "mode": "numeric"}])


def k05(rng, seed):
    length = rng.choice([3, 4])
    top = -rng.randint(1, 6)
    start = top - length + 1
    nums = list(range(start, top + 1))
    prod = 1
    for x in nums:
        prod *= x
    t = rng.randint(1, length + 4)
    shifted = [x + t for x in nums]
    sprod = 1
    for x in shifted:
        sprod *= x
    listed = "、".join(par(x) for x in nums)
    fields = [
        {"key": "sign", "label": "乘積的正負", "mode": "select", "choices": ["正", "負"]},
        {"key": "prod", "label": "乘積", "mode": "numeric"},
        {"key": "shift", "label": f"每個數加 {t} 後的乘積", "mode": "numeric"},
    ]
    return _result("K05", seed,
                   f"{length} 個連續整數 {listed} 都是負數。判斷它們乘積的正負，求乘積，再求每個數都加 {t} 後的乘積。",
                   "multi_field", {"sign": "正" if prod > 0 else "負", "prod": canon(prod), "shift": canon(sprod)},
                   {"numbers": nums, "shift": t},
                   [f"{length} 個負數相乘，負數個數為{'偶' if length % 2 == 0 else '奇'}數，乘積為{'正' if prod > 0 else '負'}。",
                    f"乘積 = {disp(prod)}。", "加 " + str(t) + " 後為 " + "、".join(par(x) for x in shifted) +
                    (f"，其中有 0，乘積為 0。" if 0 in shifted else f"，乘積 = {disp(sprod)}。")],
                   fields=fields)


# ---------- E / L 類：情境 ----------

def e01(rng, seed):
    u, v = rng.randint(2, 30) * 5, rng.randint(2, 30) * 5
    p, q = rng.randint(2, 9), rng.randint(2, 9)
    total = u * p + v * q
    pay = ((total // 500) + 1) * 500
    fields = [
        {"key": "total", "label": "總金額（元）", "mode": "numeric"},
        {"key": "change", "label": "找回（元）", "mode": "numeric"},
    ]
    return _result("E01", seed,
                   f"筆記本每本 {u} 元，買 {p} 本；原子筆每支 {v} 元，買 {q} 支。付 {pay} 元，求總金額和應找回多少元。",
                   "multi_field", {"total": str(total), "change": str(pay - total)},
                   {"u": u, "p": p, "v": v, "q": q, "pay": pay},
                   [f"{u} × {p} + {v} × {q} = {u * p} + {v * q} = {total}。", f"{pay} − {total} = {pay - total}。"],
                   fields=fields)


def _stores(seed):
    """L01 / L02 共用的店家規則。由 seed 決定，與題型無關。"""
    rng = Random(f"L-stores-{seed}")
    base = rng.randint(12, 30) * 10
    s1 = dict(name="甲店", unit=base, rule="pct", pct=rng.choice([7, 8, 9]),
              ship=rng.choice([60, 80, 100]), free=rng.randint(8, 15) * 100)
    s2 = dict(name="乙店", unit=base + rng.choice([-20, -10, 10, 20]), rule="every", every=rng.randint(5, 10) * 100,
              off=rng.choice([50, 80, 100]), ship=rng.choice([60, 80, 100]), free=rng.randint(8, 15) * 100)
    s3 = dict(name="丙店", unit=base + rng.choice([-30, -10, 10, 30]), rule="each", each=rng.choice([30, 40, 50, 60]),
              min_qty=rng.randint(4, 7), ship=rng.choice([60, 80, 100, 120, 150]), free=rng.randint(8, 15) * 100)
    return [s1, s2, s3]


def _store_text(s):
    if s["rule"] == "pct":
        r = f"全部打 {s['pct']} 折"
    elif s["rule"] == "every":
        r = f"每滿 {s['every']} 元折 {s['off']} 元"
    else:
        r = f"買滿 {s['min_qty']} 件每件折 {s['each']} 元（未滿不折）"
    return f"{s['name']}：每件 {s['unit']} 元，{r}；折後滿 {s['free']} 元免運，否則運費 {s['ship']} 元"


def store_cost(s, n):
    """回傳 (折後金額, 運費, 應付)。全為整數。"""
    gross = s["unit"] * n
    if s["rule"] == "pct":
        net = gross * s["pct"] // 10  # unit 為 10 的倍數，必整除
        assert gross * s["pct"] % 10 == 0
    elif s["rule"] == "every":
        net = gross - (gross // s["every"]) * s["off"]
    else:
        net = gross - (s["each"] * n if n >= s["min_qty"] else 0)
    ship = 0 if net >= s["free"] else s["ship"]
    return net, ship, net + ship


def l01(rng, seed):
    stores = _stores(seed)
    while True:
        n = rng.randint(2, 8)
        costs = {s["name"]: store_cost(s, n)[2] for s in stores}
        vals = sorted(set(costs.values()))
        if len(vals) >= 2:
            # 預算介於兩個價格之間，保證答案非空且不是全部
            lo, hi = vals[0], vals[-1]
            budget = (lo + hi) // 2 // 10 * 10
            if lo <= budget < hi:
                break
    ok = sorted(name for name, c in costs.items() if c <= budget)
    stem = ("三家店賣同一款商品：\n" + "\n".join(_store_text(s) for s in stores) +
            f"\n要買 {n} 件、預算 {budget} 元（含運費），哪些店付得起？列出所有店名，用逗號分隔。")
    return _result("L01", seed, stem, "set", ok,
                   {"stores": stores, "n": n, "budget": budget, "costs": costs},
                   [f"{name}：應付 {c} 元。" for name, c in costs.items()] + [f"不超過 {budget} 元的是 {'、'.join(ok)}。"])


def l02(rng, seed):
    stores = _stores(seed)
    n1 = rng.randint(2, 6)
    n2 = n1 + rng.randint(2, 5)
    table = [(store_cost(s, n)[2], s["name"], n) for s in stores for n in range(n1, n2 + 1)]  # 逐一驗證每個整數
    best = min(t[0] for t in table)
    winners = [t for t in table if t[0] == best]
    unique = len(winners) == 1
    base = ("三家店賣同一款商品：\n" + "\n".join(_store_text(s) for s in stores) +
            f"\n至少要買 {n1} 件、至多買 {n2} 件，件數為整數。")
    fields = [{"key": "price", "label": "最低應付（元）", "mode": "numeric"}]
    answer = {"price": str(best)}
    if unique:
        _, name, n = winners[0]
        fields += [{"key": "store", "label": "店家", "mode": "select", "choices": [s["name"] for s in stores]},
                   {"key": "qty", "label": "件數", "mode": "numeric"}]
        answer.update(store=name, qty=str(n))
        stem = base + "在哪一家店買幾件，應付金額（含運費）最低？最低是多少元？"
    else:
        stem = base + "應付金額（含運費）最低是多少元？"
    return _result("L02", seed, stem, "multi_field", answer,
                   {"stores": stores, "range": [n1, n2], "unique": unique,
                    "table": [{"store": nm, "n": n, "pay": c} for c, nm, n in table]},
                   [f"逐一計算 {n1}～{n2} 件在三家店的應付金額，最低為 {best} 元。",
                    "注意：買較多件可能因免運而更便宜。"] +
                   ([f"最低者為{winners[0][1]}買 {winners[0][2]} 件。"] if unique else ["有多種買法同為最低價，只問金額。"]),
                   fields=fields)


KINDS = {
    "C01": c01, "C02": c02, "C03": c03, "C04a": c04a, "C04b": c04b, "C04c": c04c, "C04d": c04d,
    "C05a": c05a, "C05b": c05b, "C05c": c05c, "C06": c06,
    "U01": u01, "U02": u02, "U03": u03, "U04": u04, "U05": u05, "U06": u06,
    "K01": k01, "K02": k02, "K03": k03, "K04a": k04a, "K04b": k04b, "K04c": k04c, "K04d": k04d,
    "K04e": k04e, "K05": k05, "E01": e01, "L01": l01, "L02": l02,
}


def generate(kind: str, seed: int) -> dict:
    if kind not in KINDS:
        raise KeyError(f"unknown kind: {kind}")
    rng = Random(f"{kind}-{seed}")
    return KINDS[kind](rng, seed)


if __name__ == "__main__":
    import json
    import sys
    k = sys.argv[1] if len(sys.argv) > 1 else "U05"
    s = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    print(json.dumps(generate(k, s), ensure_ascii=False, indent=2))
