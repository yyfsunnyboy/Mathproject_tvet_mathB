"""MathB 國中第二章 因數與倍數：25 個原創變題生成器（候選版，Python 標準函式庫）。

- 全部為一般數學題的原創寫法，不含出版社原文、版面、圖或題材；不讀寫資料庫或網路。
- generate(kind, seed) -> dict：
    kind, seed, stem, answer_mode, answer, choices, fields, givens, reference_steps, visual_spec, table_data
- answer_mode：true_false（"是"/"否"）、single_choice（"A"~"D"）、set（字串清單，由小到大）、multi_field
- fields 的 mode：
    numeric        數值
    select         選擇
    set            集合（全部成員、不重複；值為字串清單）
    pair_set       因數對集合，值如 ["1×48", "2×24"]；比對時 a×b 與 b×a 視為相同
    factorization  標準質因數分解，值如 "2^3×3×5"；判分時：底數必須是質數、指數為正整數、
                   每個質數只出現一次、乘積等於原數；允許因數順序交換；拒絕合數底數、
                   重複底數（2×2×2）、或只填乘積。
- grade(question, response) 為參考判分。
"""
from __future__ import annotations

import re
from random import Random

__all__ = ["KINDS", "generate", "grade", "divisors", "factorize", "is_prime", "parse_factorization"]

LETTERS = "ABCD"


# ======================= 基本數論（自寫） =======================

def is_prime(n: int) -> bool:
    if n < 2:
        return False
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return True


def divisors(n: int) -> list[int]:
    small, large = [], []
    i = 1
    while i * i <= n:
        if n % i == 0:
            small.append(i)
            if i != n // i:
                large.append(n // i)
        i += 1
    return small + large[::-1]


def factorize(n: int) -> dict[int, int]:
    out, p = {}, 2
    while p * p <= n:
        while n % p == 0:
            out[p] = out.get(p, 0) + 1
            n //= p
        p += 1
    if n > 1:
        out[n] = out.get(n, 0) + 1
    return out


def fact_text(f: dict[int, int]) -> str:
    return "×".join(f"{p}^{e}" if e > 1 else str(p) for p, e in sorted(f.items()))


def fact_display(f):
    return " × ".join(f"{p}^{e}" if e > 1 else str(p) for p, e in sorted(f.items()))


PRIMES = [p for p in range(2, 100) if is_prime(p)]


def _q(kind, seed, stem, mode, answer, givens, steps, choices=None, fields=None, visual_spec=None, table_data=None):
    return dict(kind=kind, seed=seed, stem=stem, answer_mode=mode, answer=answer, choices=choices, fields=fields,
                givens=givens, reference_steps=steps, visual_spec=visual_spec, table_data=table_data)


def _tf(v):
    return "是" if v else "否"


def _single(rng, correct, distractors):
    texts = [correct, *distractors]
    if len(set(texts)) != 4:
        raise AssertionError("choices_not_distinct")
    order = list(range(4))
    rng.shuffle(order)
    return [{"label": LETTERS[i], "text": texts[j]} for i, j in enumerate(order)], LETTERS[order.index(0)]


def _sset(xs):
    return [str(x) for x in sorted(set(xs))]


def _composite(rng, lo, hi):
    while True:
        n = rng.randint(lo, hi)
        if not is_prime(n) and n > 3:
            return n


# ======================= 2-1 =======================

def k21_b01(rng, seed):
    a, b = rng.randint(2, 15), rng.randint(2, 15)
    n = a * b
    pairs = [f"{d}×{n // d}" for d in divisors(n) if d <= n // d]
    fields = [{"key": "pairs", "label": "所有因數對（a×b，a ≤ b）", "mode": "pair_set"},
              {"key": "sum", "label": f"{n} 的所有正因數的和", "mode": "numeric"}]
    stem = (f"一塊長方形地磚的面積是 {a} × {b} 平方單位。若長和寬都是正整數，列出所有可能的長寬組合（因數對），"
            f"並求 {n} 的所有正因數的和。")
    return _q("21_b01", seed, stem, "multi_field", {"pairs": pairs, "sum": str(sum(divisors(n)))},
              {"a": a, "b": b, "N": n},
              [f"{n} = " + " = ".join(pairs) + "。", f"因數和 = {' + '.join(map(str, divisors(n)))} = {sum(divisors(n))}。"],
              fields=fields)


def k21_b02(rng, seed):
    p = rng.choice([2, 3, 5, 7])
    n = p ** 6
    ds = divisors(n)  # 1, p, ..., p^6
    while True:
        hidden = sorted(rng.sample(range(1, 7), rng.randint(3, 4)))  # 不藏 1
        shown = [i for i in range(1, 7) if i not in hidden]
        if shown:
            break
    row = [str(d) if i not in hidden else None for i, d in enumerate(ds)]
    fields = [{"key": "N", "label": "N", "mode": "numeric"}] + \
             [{"key": f"d{i + 1}", "label": f"第 {i + 1} 個因數", "mode": "numeric"} for i in hidden]
    answer = {"N": str(n)} | {f"d{i + 1}": str(ds[i]) for i in hidden}
    stem = ("某正整數 N 恰有 7 個正因數，由小到大排成下表，部分被遮住。利用「成對的因數相乘等於 N」，"
            "求 N 和被遮住的因數。")
    return _q("21_b02", seed, stem, "multi_field", answer, {"count": 7, "row": row},
              ["第 1 個與第 7 個、第 2 個與第 6 個、第 3 個與第 5 個因數相乘都等於 N，第 4 個自乘等於 N。",
               f"N = {n} = {p}^6。"],
              fields=fields, table_data={"header": [f"第{i + 1}個" for i in range(7)], "rows": [row]})


def k21_b03(rng, seed):
    n = _composite(rng, 12, 120)
    return _q("21_b03", seed, f"若 {n}/n 是正整數，列出所有可能的正整數 n。", "set", _sset(divisors(n)), {"N": n},
              [f"n 必須是 {n} 的正因數：{'、'.join(map(str, divisors(n)))}。"])


def _missing_digit(rng, test, last=False, length=None):
    while True:
        L = length or rng.randint(5, 6)
        digits = [rng.randint(1, 9)] + [rng.randint(0, 9) for _ in range(L - 1)]
        pos = L - 1 if last else rng.randint(1, L - 1)
        ok = [d for d in range(10) if test(int("".join(map(str, digits[:pos] + [d] + digits[pos + 1:]))))]
        if ok:
            return digits, pos, ok


def _show(digits, pos):
    return "".join("□" if i == pos else str(d) for i, d in enumerate(digits))


def _k21_b04(kind, rng, seed, m):
    digits, pos, ok = _missing_digit(rng, lambda x: x % m == 0, length=6)
    return _q(kind, seed, f"六位數 {_show(digits, pos)} 是 {m} 的倍數，□ 可以填哪些數字？列出所有可能。", "set",
              _sset(ok), {"digits": digits, "missing_pos": pos, "divisor": m},
              [{3: "各位數字和是 3 的倍數。", 9: "各位數字和是 9 的倍數。",
                11: "奇數位數字和與偶數位數字和的差是 11 的倍數。"}[m], f"□ = {'、'.join(map(str, ok))}。"])


def k21_b04a(rng, seed):
    return _k21_b04("21_b04a", rng, seed, 3)


def k21_b04b(rng, seed):
    return _k21_b04("21_b04b", rng, seed, 9)


def k21_b04c(rng, seed):
    return _k21_b04("21_b04c", rng, seed, 11)


def _k21_b05(kind, rng, seed, a, b):
    digits, pos, ok = _missing_digit(rng, lambda x: x % a == 0 and x % b == 0, last=True)
    return _q(kind, seed, f"{_show(digits, pos)} 同時是 {a} 和 {b} 的倍數，個位數 □ 可以填哪些數字？列出所有可能。",
              "set", _sset(ok), {"digits": digits, "missing_pos": pos, "divisors": [a, b]},
              [f"同時是 {a} 和 {b} 的倍數，就是 {a * b} 的倍數。", f"□ = {'、'.join(map(str, ok))}。"])


def k21_b05a(rng, seed):
    return _k21_b05("21_b05a", rng, seed, 2, 3)


def k21_b05b(rng, seed):
    return _k21_b05("21_b05b", rng, seed, 3, 4)


def _tf_item(kind, seed, text, truth, steps, givens=None):
    return _q(kind, seed, f"判斷下列敘述是否正確：{text}", "true_false", _tf(truth), {"statement": text, "truth": truth, **(givens or {})}, steps)


def k21_b06a(rng, seed):
    p = rng.choice([q for q in PRIMES if 2 < q < 60])
    pool = [("2 是唯一的偶數質數。", True), ("最小的質數是 2。", True), ("最小的質數是 1。", False),
            (f"{p} 是偶數質數。", False), ("偶數質數有兩個以上。", False), (f"除了 2 以外，{p} 也是偶數質數。", False)]
    t, v = rng.choice(pool)
    return _tf_item("21_b06a", seed, t, v, ["2 是質數中唯一的偶數，也是最小的質數。"])


def k21_b06b(rng, seed):
    p, q = rng.sample([x for x in PRIMES if x < 40], 2)
    form = rng.randrange(4)
    if form == 0:
        t, v = f"{p} × {q} 是合數。", True
    elif form == 1:
        t, v = f"{p} × {q} 是質數。", False
    elif form == 2:
        t, v = "兩個質數相乘的結果一定是合數。", True
    else:
        t, v = f"{p} × {p} 是質數。", False
    return _tf_item("21_b06b", seed, t, v, ["兩個質數相乘，乘積至少有 1、兩個質數本身和乘積這些因數，所以是合數。"], {"p": p, "q": q})


def k21_b06c(rng, seed):
    pool = [("1 是質數。", False), ("1 是合數。", False), ("1 既不是質數也不是合數。", True),
            ("正整數不是質數就是合數。", False), ("1 只有一個正因數。", True)]
    t, v = rng.choice(pool)
    return _tf_item("21_b06c", seed, t, v, ["1 只有 1 個正因數，不符合質數（恰有 2 個）或合數（3 個以上）的定義。"])


def _pairs(n):
    return sum(1 for d in divisors(n) if d <= n // d)


def k21_b06d(rng, seed):
    p = rng.choice([x for x in PRIMES if 5 <= x <= 47])
    c = _composite(rng, 6, 60)
    claim = rng.choice(["少", "多", "一樣多"])
    pp, pc = _pairs(p), _pairs(c)
    truth = {"少": pp < pc, "多": pp > pc, "一樣多": pp == pc}[claim]
    t = (f"用 {p} 個相同的正方形排成一個長方形（長、寬都是整數，長 ≥ 寬），可排出的不同長方形種數，"
         f"比用 {c} 個正方形排出的種數{claim}。")
    return _tf_item("21_b06d", seed, t, truth,
                    [f"{p} 是質數，只有 1 × {p} 一種。", f"{c} 的因數對有 {pc} 種。"], {"prime": p, "composite": c, "claim": claim})


def _ladder(seed):
    """21_b07a、21_b07b 共用：同 seed 同一條短除。"""
    rng = Random(f"21_b07-ladder-{seed}")
    while True:
        k = rng.randint(5, 7)
        fs = sorted(rng.choice([2, 2, 2, 3, 3, 5, 7, 11]) for _ in range(k))
        n = 1
        for f in fs:
            n *= f
        if not (100 <= n <= 30000 and len(set(fs)) >= 2):
            continue
        divs = fs[:-1]  # 最後一個質數留在底下
        dividends = [n]
        for d in divs:
            dividends.append(dividends[-1] // d)
        if _hide_options(divs, dividends):
            return n, divs, dividends


def _hide_options(divs, dividends):
    """所有「藏 5 格仍可唯一推回」的組合。"""
    from itertools import combinations
    cells = [("d", i) for i in range(len(divs))] + [("q", i) for i in range(len(dividends))]
    good = []
    for hide in combinations(cells, 5):
        hd = [None if ("d", i) in hide else v for i, v in enumerate(divs)]
        hq = [None if ("q", i) in hide else v for i, v in enumerate(dividends)]
        sd, sq = _solve_ladder(hd, hq)
        if None not in sd and None not in sq:
            good.append(hide)
    return good


def _solve_ladder(divs, dividends):
    """divs/dividends 中 None 表示未知；用相鄰關係推出。回傳是否全部唯一決定。"""
    divs, dividends = list(divs), list(dividends)
    changed = True
    while changed:
        changed = False
        for i, d in enumerate(divs):
            a, b = dividends[i], dividends[i + 1]
            if d is None and a is not None and b is not None and b and a % b == 0:
                divs[i] = a // b
                changed = True
            elif a is None and d is not None and b is not None:
                dividends[i] = d * b
                changed = True
            elif b is None and d is not None and a is not None and a % d == 0:
                dividends[i + 1] = a // d
                changed = True
    return divs, dividends


def k21_b07a(rng, seed):
    n, divs, dividends = _ladder(seed)
    hide = list(rng.choice(_hide_options(divs, dividends)))
    hd = [None if ("d", i) in hide else v for i, v in enumerate(divs)]
    hq = [None if ("q", i) in hide else v for i, v in enumerate(dividends)]
    rows = [[str(hd[i]) if hd[i] is not None else None, str(hq[i]) if hq[i] is not None else None] for i in range(len(divs))]
    rows.append(["", str(hq[-1]) if hq[-1] is not None else None])
    fields, answer = [], {}
    for kind_, i in sorted(hide, key=lambda t: (t[1], t[0])):
        key = f"{'div' if kind_ == 'd' else 'num'}{i + 1}"
        label = "最下面的商" if (kind_ == "q" and i == len(divs)) else f"第 {i + 1} 列的{'除數' if kind_ == 'd' else '被除數'}"
        fields.append({"key": key, "label": label, "mode": "numeric"})
        answer[key] = str(divs[i] if kind_ == "d" else dividends[i])
    stem = "下表是用短除法把一個數分解的過程（左欄是質數除數，右欄是每一步的被除數，最下面是最後的商），有 5 格被遮住。填出這 5 格。"
    return _q("21_b07a", seed, stem, "multi_field", answer,
              {"divisors": hd, "dividends": hq},
              ["上一列被除數 ÷ 除數 = 下一列被除數。", f"完整：{n} = {fact_display(factorize(n))}。"],
              fields=fields, table_data={"header": ["除數", "被除數"], "rows": rows})


def k21_b07b(rng, seed):
    n, divs, dividends = _ladder(seed)
    lines = [f"{d} | {q}" for d, q in zip(divs, dividends)] + [f"    {dividends[-1]}"]
    fields = [{"key": "f", "label": f"{n} 的標準質因數分解", "mode": "factorization"}]
    stem = f"用短除法分解 {n} 的完整過程如下：\n" + "\n".join(lines) + f"\n寫出 {n} 的標準質因數分解（相同質數用指數表示）。"
    return _q("21_b07b", seed, stem, "multi_field", {"f": fact_text(factorize(n))},
              {"N": n, "divisors": divs, "dividends": dividends},
              [f"把左邊的除數和最下面的商相乘：{' × '.join(map(str, divs + [dividends[-1]]))}。",
               f"{n} = {fact_display(factorize(n))}。"],
              fields=fields, table_data={"header": ["除數", "被除數"],
                                          "rows": [[str(d), str(q)] for d, q in zip(divs, dividends)] + [["", str(dividends[-1])]]})


def k21_b08a(rng, seed):
    while True:
        n = _composite(rng, 24, 999)
        if len(factorize(n)) >= 2 or max(factorize(n).values()) >= 2:
            break
    f = factorize(n)
    fields = [{"key": "f", "label": f"{n} 的標準質因數分解", "mode": "factorization"},
              {"key": "primes", "label": f"{n} 的所有質因數", "mode": "set"}]
    return _q("21_b08a", seed, f"把 {n} 做標準質因數分解，並列出它所有的質因數。", "multi_field",
              {"f": fact_text(f), "primes": _sset(f)}, {"N": n},
              [f"{n} = {fact_display(f)}。", f"質因數：{'、'.join(map(str, sorted(f)))}。"], fields=fields)


def k21_b08b(rng, seed):
    a, b = _composite(rng, 6, 60), _composite(rng, 6, 60)
    f = factorize(a * b)
    fields = [{"key": "f", "label": f"{a} × {b} 的標準質因數分解", "mode": "factorization"},
              {"key": "primes", "label": f"{a} × {b} 的所有質因數", "mode": "set"}]
    return _q("21_b08b", seed, f"不必先算出乘積，把 {a} × {b} 做標準質因數分解，並列出它所有的質因數。", "multi_field",
              {"f": fact_text(f), "primes": _sset(f)}, {"a": a, "b": b},
              [f"{a} = {fact_display(factorize(a))}，{b} = {fact_display(factorize(b))}。",
               f"相同質數的指數相加：{a} × {b} = {fact_display(f)}。"], fields=fields)


def _m01_scene(seed):
    rng = Random(f"21_m01-scene-{seed}")
    while True:
        t = rng.randint(1, 9)
        sols = [n for n in range(t * 1000, t * 1000 + 1000)
                if n % 60 == 0 and len(set(str(n)[1:])) == 3]
        if sols:
            return t, sols


def _k21_m01(kind, rng, seed, want_min):
    t, sols = _m01_scene(seed)
    ans = min(sols) if want_min else max(sols)
    word = "最小" if want_min else "最大"
    stem = (f"四位數 {t}□□□ 的千位數字是 {t}，後三位數字互不相同，而且這個數同時是 3、4、5 的倍數。"
            f"符合條件的{word}四位數是多少？")
    return _q(kind, seed, stem, "multi_field", {"n": str(ans)}, {"thousands": t, "condition": "後三位互異且為 3、4、5 的倍數"},
              ["同時是 3、4、5 的倍數就是 60 的倍數。", "個位必為 0；後兩位是 4 的倍數；數字和是 3 的倍數；後三位互不相同。",
               f"{word}的是 {ans}。"], fields=[{"key": "n", "label": f"{word}的四位數", "mode": "numeric"}])


def k21_m01a(rng, seed):
    return _k21_m01("21_m01a", rng, seed, True)


def k21_m01b(rng, seed):
    return _k21_m01("21_m01b", rng, seed, False)


# ======================= 章末 =======================

def ch2_c01a(rng, seed):
    k = rng.randint(2, 99)
    pool = [(f"0 是 {k} 的倍數。", True), ("0 是任意正整數的倍數。", True), ("0 不是任何正整數的倍數。", False),
            (f"0 只是 1 的倍數，不是 {k} 的倍數。", False)]
    t, v = rng.choice(pool)
    return _tf_item("ch2_c01a", seed, t, v, [f"0 = {k} × 0，所以 0 是任意正整數的倍數。"])


def ch2_c02a(rng, seed):
    k = rng.randint(2, 999)
    pool = [(f"1 是 {k} 的因數。", True), ("1 是每一個正整數的因數。", True), ("有些正整數沒有因數 1。", False),
            (f"{k} 的因數中不包含 1。", False)]
    t, v = rng.choice(pool)
    return _tf_item("ch2_c02a", seed, t, v, [f"{k} = 1 × {k}，任何正整數都能被 1 整除。"])


def ch2_c02b(rng, seed):
    pool = [("1 既不是質數，也不是合數。", True), ("1 是最小的質數。", False), ("1 是最小的合數。", False),
            ("1 不屬於質數，也不屬於合數。", True)]
    t, v = rng.choice(pool)
    return _tf_item("ch2_c02b", seed, t, v, ["1 只有一個正因數。"])


def ch2_c04(rng, seed):
    p = rng.choice([x for x in PRIMES if 2 < x < 90])
    pool = [("所有質數都是奇數。", False), ("除了 2 以外，所有質數都是奇數。", True),
            (f"質數中只有 {p} 是偶數。", False), ("質數中只有 2 是偶數。", True), (f"{p} 是質數，所以所有質數都是奇數。", False)]
    t, v = rng.choice(pool)
    return _tf_item("ch2_c04", seed, t, v, ["2 是質數也是偶數，是「質數都是奇數」的唯一例外。"])


def ch2_c05(rng, seed):
    if rng.random() < 0.5:
        n = rng.randint(2, 31) ** 2
    else:
        while True:
            n = rng.randint(10, 999)
            if int(n ** 0.5) ** 2 != n:
                break
    claim = rng.choice(["奇數", "偶數"])
    cnt = len(divisors(n))
    truth = (cnt % 2 == 1) == (claim == "奇數")
    return _tf_item("ch2_c05", seed, f"{n} 的正因數個數是{claim}。", truth,
                    ["因數成對出現；只有完全平方數會有一對是同一個數，所以因數個數為奇數。", f"{n} 的正因數有 {cnt} 個。"],
                    {"n": n, "claim": claim})


def ch2_u01(rng, seed):
    while True:
        total = rng.randint(24, 180)
        ds = [d for d in divisors(total) if 1 < d < total]
        non = [d for d in range(2, min(total, 40)) if total % d]
        if len(ds) >= 3 and non:
            break
    good = rng.sample(ds, 3)
    bad = rng.choice(non)
    choices, ans = _single(rng, f"每組 {bad} 人", [f"每組 {g} 人" for g in good])
    stem = f"班上 {total} 人要平均分組，每人都要分到組裡、不能有人落單。下列哪一種分法不可能做到？"
    return _q("ch2_u01", seed, stem, "single_choice", ans, {"total": total, "options": [int(re.search(r"\d+", c["text"]).group()) for c in choices]},
              [f"{total} ÷ {bad} 不能整除，其餘都能整除。"], choices=choices)


def ch2_u03(rng, seed):
    while True:
        n = _composite(rng, 60, 600)
        f = factorize(n)
        flat = [p for p, e in sorted(f.items()) for _ in range(e)]
        if len(flat) >= 3 and len(f) >= 2:
            break
    # 正確選項：含一個合數因數的分解；其餘三個都是全質數因數（重新排列）
    i = rng.randrange(len(flat) - 1)
    merged = flat[:i] + [flat[i] * flat[i + 1]] + flat[i + 2:]
    correct = " × ".join(map(str, merged))
    pool = set()
    for _ in range(50):
        perm = flat[:]
        rng.shuffle(perm)
        pool.add(" × ".join(map(str, perm)))
    pool.discard(correct)
    pool = sorted(pool)
    if len(pool) < 3:
        # 排列不夠：用含 1 的寫法補（1 不是質數，不能用）——改用不同順序的指數寫法
        extra = [fact_display(f), " × ".join(map(str, flat)), " × ".join(map(str, flat[::-1]))]
        pool = sorted(set(pool) | set(extra) - {correct})
    distract = rng.sample(pool, 3)
    choices, ans = _single(rng, correct, distract)
    stem = f"下列都是 {n} 寫成乘積的方式。哪一個式子裡含有不是質數的因數？"
    return _q("ch2_u03", seed, stem, "single_choice", ans, {"N": n, "choice_texts": [c["text"] for c in choices]},
              [f"{flat[i] * flat[i + 1]} = {flat[i]} × {flat[i + 1]} 不是質數。", "其他式子的因數都是質數。"], choices=choices)


KINDS = {
    "21_b01": k21_b01, "21_b02": k21_b02, "21_b03": k21_b03, "21_b04a": k21_b04a, "21_b04b": k21_b04b,
    "21_b04c": k21_b04c, "21_b05a": k21_b05a, "21_b05b": k21_b05b, "21_b06a": k21_b06a, "21_b06b": k21_b06b,
    "21_b06c": k21_b06c, "21_b06d": k21_b06d, "21_b07a": k21_b07a, "21_b07b": k21_b07b, "21_b08a": k21_b08a,
    "21_b08b": k21_b08b, "21_m01a": k21_m01a, "21_m01b": k21_m01b,
    "ch2_c01a": ch2_c01a, "ch2_c02a": ch2_c02a, "ch2_c02b": ch2_c02b, "ch2_c04": ch2_c04, "ch2_c05": ch2_c05,
    "ch2_u01": ch2_u01, "ch2_u03": ch2_u03,
}


def generate(kind: str, seed: int) -> dict:
    if kind not in KINDS:
        raise KeyError(f"unknown kind: {kind}")
    return KINDS[kind](Random(f"{kind}-{seed}"), seed)


# ======================= 參考判分 =======================

_SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789")


def parse_factorization(s: str) -> dict[int, int]:
    """解析學生寫的質因數分解，只做語法解析，不檢查是否為質數。
    接受 × * · x X 作乘號，^ 或上標表示指數。
    """
    t = str(s).strip().replace(" ", "")
    t = re.sub(r"([0-9])([⁰¹²³⁴⁵⁶⁷⁸⁹]+)", lambda m: m.group(1) + "^" + m.group(2).translate(_SUP), t)
    parts = re.split(r"[×*·xX]", t)
    out = {}
    for part in parts:
        m = re.fullmatch(r"(\d+)(?:\^(\d+))?", part)
        if not m:
            raise ValueError(f"bad_term:{part}")
        base, exp = int(m.group(1)), int(m.group(2) or 1)
        if base in out:
            raise ValueError("repeated_base")
        out[base] = exp
    return out


def factorization_ok(s, n: int) -> bool:
    try:
        f = parse_factorization(s)
    except ValueError:
        return False
    if len(f) == 1 and list(f.values()) == [1] and not is_prime(n):
        return False  # 只填乘積
    prod = 1
    for p, e in f.items():
        if not is_prime(p) or e < 1:
            return False
        prod *= p ** e
    return prod == n


def _set_ok(got, want):
    items = got if isinstance(got, (list, tuple)) else re.split(r"[,，、\s]+", str(got).strip())
    items = [str(i).strip() for i in items if str(i).strip()]
    try:
        vals = [int(i) for i in items]
    except ValueError:
        return False
    return len(vals) == len(set(vals)) and set(vals) == {int(w) for w in want}


def _pair_key(s):
    m = re.fullmatch(r"\s*(\d+)\s*[×*xX]\s*(\d+)\s*", str(s))
    if not m:
        raise ValueError
    a, b = sorted((int(m.group(1)), int(m.group(2))))
    return a, b


def _pairs_ok(got, want):
    try:
        g = [_pair_key(x) for x in got]
    except (ValueError, TypeError):
        return False
    return len(g) == len(set(g)) and set(g) == {_pair_key(w) for w in want}


def _n_for_fact(q, key):
    g = q["givens"]
    if "N" in g:
        return g["N"]
    return g["a"] * g["b"]


def grade(q: dict, response) -> bool:
    mode = q["answer_mode"]
    if mode in ("true_false", "single_choice"):
        return str(response).strip() == q["answer"]
    if mode == "set":
        return _set_ok(response, q["answer"])
    if mode == "multi_field":
        if not isinstance(response, dict) or set(response) != set(q["answer"]):
            return False
        for f in q["fields"]:
            want, got = q["answer"][f["key"]], response[f["key"]]
            m = f["mode"]
            if m == "numeric":
                try:
                    if int(str(got).strip()) != int(want):
                        return False
                except ValueError:
                    return False
            elif m == "select":
                if str(got).strip() != want:
                    return False
            elif m == "set":
                if not _set_ok(got, want):
                    return False
            elif m == "pair_set":
                if not _pairs_ok(got, want):
                    return False
            elif m == "factorization":
                if not factorization_ok(got, _n_for_fact(q, f["key"])):
                    return False
            else:
                raise ValueError(m)
        return True
    raise ValueError(mode)


if __name__ == "__main__":
    import json
    import sys
    print(json.dumps(generate(sys.argv[1] if len(sys.argv) > 1 else "21_b07a",
                              int(sys.argv[2]) if len(sys.argv) > 2 else 1), ensure_ascii=False, indent=2))
