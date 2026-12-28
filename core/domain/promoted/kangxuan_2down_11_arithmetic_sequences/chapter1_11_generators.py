import random
import math
from fractions import Fraction as F


def fs(x):
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def dec(x):
    x = F(x)
    k = 1
    while (10 ** k) % x.denominator:
        k += 1
    n = abs(x.numerator) * 10 ** k // x.denominator
    s = str(n).rjust(k + 1, "0")
    s = s[:-k] + "." + s[-k:]
    return ("-" if x < 0 else "") + s


def rad(a, b, n, disp=False):
    if b == 0:
        return str(a)
    r = ("√%d" % n) if disp else ("sqrt(%d)" % n)
    if abs(b) == 1:
        t = r
    else:
        t = (str(abs(b)) + r) if disp else (str(abs(b)) + "*" + r)
    if a == 0:
        return ("-" if b < 0 else "") + t
    return "%d%s%s" % (a, "-" if b < 0 else "+", t)


def lin(a, b):
    s = ""
    if a != 0:
        s = ("-" if a < 0 else "") + ("" if abs(a) == 1 else str(abs(a))) + "x"
    if b != 0:
        if s == "":
            s = str(b)
        else:
            s += ("+" if b > 0 else "-") + str(abs(b))
    return s or "0"


def out(stem, mode, answer, givens, steps, **kw):
    d = {"stem": stem, "answer_mode": mode, "answer": answer, "givens": givens,
         "reference_steps": steps, "fields": None, "choices": None,
         "diagram": None, "table_data": None}
    d.update(kw)
    return d


def fld(k, label, mode="number"):
    return {"key": k, "label": label, "mode": mode}


def cj(xs):
    return "、".join(str(x) for x in xs)


def mc(R, correct, pool):
    correct = F(correct)
    seen = {correct}
    ds = []
    for v in pool:
        v = F(v)
        if v not in seen:
            seen.add(v)
            ds.append(v)
    k = 1
    while len(ds) < 3:
        v = correct + k
        k += 1
        if v not in seen:
            seen.add(v)
            ds.append(v)
    opts = [correct] + R.sample(ds, 3)
    R.shuffle(opts)
    ch = [{"label": "ABCD"[i], "text": fs(v)} for i, v in enumerate(opts)]
    return ch, "ABCD"[opts.index(correct)]


def yn(stem, truth, givens, steps):
    ch = [{"label": "A", "text": "正確"}, {"label": "B", "text": "錯誤"}]
    return out(stem, "single_choice", "A" if truth else "B", givens, steps, choices=ch)


def svg(w, h, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">'
            '<rect x="0" y="0" width="%d" height="%d" fill="#ffffff"/>%s</svg>' % (w, h, w, h, w, h, body))


def txt(x, y, s):
    return ('<text x="%d" y="%d" font-size="20" font-family="Microsoft JhengHei, Noto Sans TC, sans-serif" '
            'fill="#000000">%s</text>' % (x, y, s))


def poly(pts, fill="#e8f0fe"):
    return ('<polygon points="%s" fill="%s" stroke="#000000" stroke-width="3" stroke-linejoin="round"/>'
            % (" ".join("%.1f,%.1f" % p for p in pts), fill))


# ---------- sequences with blanks ----------
def f_b01a(R):
    d0 = R.randint(2, 6)
    s = R.randint(1, 4)
    den = [d0 + s * k for k in range(6)]
    i, j = sorted(R.sample([1, 2, 3, 4], 2))
    terms = [None if k in (i, j) else "1/%d" % den[k] for k in range(6)]
    shown = ["(a)" if k == i else "(b)" if k == j else terms[k] for k in range(6)]
    stem = "觀察下列數列的規律，求 (a)、(b) 兩格的數：\n" + cj(shown)
    return out(stem, "multi_field", {"a": "1/%d" % den[i], "b": "1/%d" % den[j]},
               {"terms": terms, "length": 6, "missing": {"a": i + 1, "b": j + 1}},
               ["各項分子都是 1", "分母依序為 %s，是公差 %d 的等差數列" % (cj(den), s),
                "補上 (a)=1/%d、(b)=1/%d" % (den[i], den[j])],
               fields=[fld("a", "(a)"), fld("b", "(b)")])


def f_b01b(R):
    c = R.choice([0, 1])
    K = 5 if c == 0 else 4
    seq = []
    for n in range(1, K + 1):
        seq += [n] * (n + c)
    n = R.randint(2, K - 2)
    pos = sum(m + c for m in range(1, n + 1)) - 1
    terms = [None if k in (pos, pos + 1) else seq[k] for k in range(len(seq))]
    shown = ["(a)" if k == pos else "(b)" if k == pos + 1 else str(seq[k]) for k in range(len(seq))]
    rule = ("每個正整數 n 都連續出現 n 次" if c == 0 else "每個正整數 n 都連續出現 n+1 次")
    stem = "下列數列由小到大依序列出正整數，%s。求 (a)、(b) 兩格的數：\n%s" % (rule, cj(shown))
    return out(stem, "multi_field", {"a": str(n), "b": str(n + 1)},
               {"rule": "positive integers increasing, integer n repeated n+offset times consecutively",
                "offset": c, "terms": terms, "length": len(seq), "missing": {"a": pos + 1, "b": pos + 2}},
               ["第 %d 組數字重複 %d 次後換下一個數" % (n, n + c), "(a)=%d，(b)=%d" % (n, n + 1)],
               fields=[fld("a", "(a)"), fld("b", "(b)")])


def f_b01c(R):
    a1 = R.randint(-6, 10)
    d1 = R.randint(-4, 6)
    e = R.randint(1, 3)
    seq = [a1]
    for k in range(6):
        seq.append(seq[-1] + d1 + k * e)
    i, j = sorted(R.sample(range(1, 6), 2))
    terms = [None if k in (i, j) else seq[k] for k in range(7)]
    shown = ["(a)" if k == i else "(b)" if k == j else str(seq[k]) for k in range(7)]
    stem = "有一列數共 7 項，相鄰兩項的差依序每次都增加同一個固定的數。求 (a)、(b) 兩格的數：\n" + cj(shown)
    return out(stem, "multi_field", {"a": str(seq[i]), "b": str(seq[j])},
               {"rule": "successive differences increase by a constant", "terms": terms,
                "length": 7, "missing": {"a": i + 1, "b": j + 1}},
               ["相鄰兩項差依序為 %s，每次增加 %d" % (cj([seq[k + 1] - seq[k] for k in range(6)]), e),
                "(a)=%d，(b)=%d" % (seq[i], seq[j])],
               fields=[fld("a", "(a)"), fld("b", "(b)")])


def f_b01d(R):
    dg = R.randint(1, 9)
    vals = [F(int(str(dg) * k), 10 ** (2 * k - 1)) for k in range(1, 6)]
    i, j = sorted(R.sample([1, 2, 3], 2))
    terms = [None if k in (i, j) else dec(vals[k]) for k in range(5)]
    shown = ["(a)" if k == i else "(b)" if k == j else terms[k] for k in range(5)]
    stem = ("下列數列共 5 項，第 k 項是小數點後先有 k−1 個 0，接著連續 k 個數字 %d。"
            "求 (a)、(b) 兩格的數（以小數作答）：\n%s" % (dg, cj(shown)))
    return out(stem, "multi_field", {"a": dec(vals[i]), "b": dec(vals[j])},
               {"digit": dg, "rule": "term k has k-1 zeros after the decimal point then k copies of the digit",
                "terms": terms, "length": 5, "missing": {"a": i + 1, "b": j + 1}},
               ["第 k 項有 k−1 個 0 與 k 個 %d" % dg, "(a)=%s，(b)=%s" % (dec(vals[i]), dec(vals[j]))],
               fields=[fld("a", "(a)"), fld("b", "(b)")])


# ---------- arithmetic sequences ----------
def f_b02a(R):
    d = R.choice([x for x in range(-9, 10) if x])
    p = R.randint(-15, 20)
    a, q, b = p - d, p + d, p + 2 * d
    stem = "四個數 (a)、%d、%d、(b) 依序成等差數列。求公差 d 與 (a)、(b)。" % (p, q)
    return out(stem, "multi_field", {"d": str(d), "a": str(a), "b": str(b)},
               {"terms": [None, p, q, None], "length": 4, "known": {"2": p, "3": q}},
               ["公差 = %d − (%d) = %d" % (q, p, d), "(a)=%d，(b)=%d" % (a, b)],
               fields=[fld("d", "公差 d"), fld("a", "(a)"), fld("b", "(b)")])


def f_b02b(R):
    if R.choice([10, 100]) == 10:
        dd = F(R.choice([-5, -4, -3, -2, 2, 3, 4, 5]), 10)
        t4 = F(R.randint(-30, 30), 10)
    else:
        dd = F(R.choice([-35, -25, -15, 15, 25, 35]), 100)
        t4 = F(R.randint(-300, 300), 100)
    t5 = t4 + dd
    t = [t4 - 3 * dd, t4 - 2 * dd, t4 - dd]
    stem = ("五個數 (a)、(b)、(c)、%s、%s 依序成等差數列。求 (a)、(b)、(c)。"
            % (dec(t4), dec(t5)))
    return out(stem, "multi_field", {"a": fs(t[0]), "b": fs(t[1]), "c": fs(t[2])},
               {"length": 5, "known": {"4": dec(t4), "5": dec(t5)}, "missing_positions": {"a": 1, "b": 2, "c": 3}},
               ["公差 = %s − %s = %s" % (dec(t5), dec(t4), dec(dd)), "往前逐項減公差"],
               fields=[fld("a", "(a)"), fld("b", "(b)"), fld("c", "(c)")])


def f_b02c(R):
    n = R.choice([2, 3, 5, 6, 7, 10])
    a0, b0 = R.randint(-6, 6), R.randint(-4, 4)
    da = R.choice([x for x in range(-4, 5) if x])
    db = R.choice([x for x in range(-3, 4) if x])
    terms = [(a0 + k * da, b0 + k * db) for k in range(5)]
    known = sorted(R.sample(range(5), 2))
    keys = iter("abc")
    shown, ans, miss, kn = [], {}, {}, {}
    for k in range(5):
        if k in known:
            shown.append(rad(terms[k][0], terms[k][1], n, True))
            kn[str(k + 1)] = rad(terms[k][0], terms[k][1], n)
        else:
            key = next(keys)
            shown.append("(%s)" % key)
            ans[key] = rad(terms[k][0], terms[k][1], n)
            miss[key] = k + 1
    stem = ("五個數依序成等差數列，各項都是「整數 + 整數×√%d」的形式：\n%s\n"
            "求 (a)、(b)、(c)（以最簡根式 p+q*sqrt(%d) 作答）。" % (n, cj(shown), n))
    return out(stem, "multi_field", ans,
               {"radicand": n, "length": 5, "known": kn, "missing_positions": miss},
               ["由兩個已知項求公差：整數部分與根號部分的係數分別計算", "依序補出各項"],
               fields=[fld(k, "(%s)" % k, "expression") for k in ans])


def f_b03(R):
    n = R.randint(6, 15)
    a1 = R.randint(-15, 15)
    an = a1 + R.choice([x for x in range(-60, 61) if x])
    d = F(an - a1, n - 1)
    stem = "等差數列的首項為 %d，第 %d 項為 %d，求公差。" % (a1, n, an)
    return out(stem, "number", fs(d), {"first": a1, "n": n, "nth": an},
               ["a_n = a_1 + (n−1)d", "d = (%d − (%d)) / %d = %s" % (an, a1, n - 1, fs(d))])


def f_b04(R):
    a1 = F(R.randint(-12, 12), R.choice([1, 2, 3, 4]))
    d = F(R.choice([x for x in range(-7, 8) if x]), R.choice([2, 3, 4, 5]))
    n = R.randint(8, 30)
    last = a1 + (n - 1) * d
    stem = "等差數列的首項為 %s，末項為 %s，公差為 %s，這個數列共有幾項？" % (fs(a1), fs(last), fs(d))
    return out(stem, "number", str(n), {"first": fs(a1), "last": fs(last), "difference": fs(d)},
               ["(末項 − 首項) ÷ 公差 + 1", "(%s − %s) ÷ %s + 1 = %d" % (fs(last), fs(a1), fs(d), n)])


# ---------- stick patterns ----------
def sticks(p, k):
    return 5 * k + 1 if p == "hex" else 2 * k + 1


def strip_svg(p):
    body = []
    for st in (1, 2, 3):
        if p == "hex":
            R_ = 24
            w = R_ * math.sqrt(3)
            cy = 50 + 80 * (st - 1)
            body.append(txt(10, cy + 7, "第%d個圖形" % st))
            for i in range(st):
                cx = 190 + i * w
                pts = [(cx + R_ * math.cos(math.radians(90 + 60 * t)),
                        cy - R_ * math.sin(math.radians(90 + 60 * t))) for t in range(6)]
                body.append(poly(pts))
        else:
            s = 60
            h = s * math.sqrt(3) / 2
            y0 = 20 + 90 * (st - 1)
            body.append(txt(10, int(y0 + h / 2 + 7), "第%d個圖形" % st))
            for i in range(st):
                x = 190 + i * s / 2
                if i % 2 == 0:
                    pts = [(x, y0 + h), (x + s, y0 + h), (x + s / 2, y0)]
                else:
                    pts = [(x, y0), (x + s, y0), (x + s / 2, y0 + h)]
                body.append(poly(pts))
    return svg(420, 280, "".join(body))


NAMES = {"hex": "正六邊形", "tri": "正三角形"}


def f_b05a(R):
    p = R.choice(["hex", "tri"])
    n = R.randint(8, 20)
    stem = ("用火柴棒排成一列相連的%s，相鄰的兩個圖形共用一根火柴棒，圖中是前三個圖形。"
            "依此規律，第 %d 個圖形需要幾根火柴棒？" % (NAMES[p], n))
    return out(stem, "number", str(sticks(p, n)),
               {"polygon": NAMES[p], "sides_per_polygon": 6 if p == "hex" else 3,
                "polygons_in_stage": "stage k has k polygons in a row", "shared_sticks_between_neighbors": 1,
                "shown_stages": [1, 2, 3], "query_stage": n},
               ["第1個圖形用 %d 根，之後每多一個多邊形增加 %d 根" % (sticks(p, 1), sticks(p, 2) - sticks(p, 1)),
                "第 %d 個圖形共 %d 根" % (n, sticks(p, n))],
               diagram=strip_svg(p))


def f_b05b(R):
    p = R.choice(["hex", "tri"])
    k = R.randint(8, 30)
    T = sticks(p, k)
    stem = ("用火柴棒排成一列相連的%s，相鄰的兩個圖形共用一根火柴棒，圖中是前三個圖形。"
            "若某個圖形共用了 %d 根火柴棒，它是第幾個圖形？" % (NAMES[p], T))
    return out(stem, "number", str(k),
               {"polygon": NAMES[p], "sides_per_polygon": 6 if p == "hex" else 3,
                "polygons_in_stage": "stage k has k polygons in a row", "shared_sticks_between_neighbors": 1,
                "shown_stages": [1, 2, 3], "total_sticks": T},
               ["每多一個多邊形增加 %d 根" % (sticks(p, 2) - sticks(p, 1)), "第 %d 個圖形" % k],
               diagram=strip_svg(p))


# ---------- indexed terms ----------
def seq_gen(R):
    a1 = R.randint(-10, 10)
    d = F(R.choice([x for x in range(-6, 7) if x]), R.choice([1, 2, 3]))
    return a1, d, (lambda n: a1 + (n - 1) * d)


def f_b06a(R):
    i = R.randint(8, 20)
    m = R.randint(2, 6)
    u = R.randint(-20, 30)
    w = u + R.choice([x for x in range(-30, 31) if x])
    ans = F(u + w, 2)
    stem = "已知等差數列的第 %d 項為 %d，第 %d 項為 %d，求第 %d 項。" % (i - m, u, i + m, w, i)
    return out(stem, "number", fs(ans), {"index1": i - m, "value1": u, "index2": i + m, "value2": w, "query_index": i},
               ["第 %d 項是第 %d 項與第 %d 項的等差中項" % (i, i - m, i + m), "(%d + %d) / 2 = %s" % (u, w, fs(ans))])


def pick_ij(R, lo, hi):
    while True:
        i, j = sorted(R.sample(range(lo, hi + 1), 2))
        if j - i >= 2:
            return i, j


def f_b06b(R):
    a1, d, t = seq_gen(R)
    i, j = pick_ij(R, 2, 14)
    stem = "已知等差數列的第 %d 項為 %s，第 %d 項為 %s，求首項。" % (i, fs(t(i)), j, fs(t(j)))
    return out(stem, "number", fs(a1), {"index1": i, "value1": fs(t(i)), "index2": j, "value2": fs(t(j))},
               ["公差 = (%s − %s) / %d = %s" % (fs(t(j)), fs(t(i)), j - i, fs(d)),
                "首項 = 第 %d 項 − %d×公差 = %s" % (i, i - 1, fs(a1))])


def f_b06c(R):
    a1, d, t = seq_gen(R)
    i, j = pick_ij(R, 2, 14)
    n = R.randint(20, 40)
    stem = "已知等差數列的第 %d 項為 %s，第 %d 項為 %s，求第 %d 項。" % (i, fs(t(i)), j, fs(t(j)), n)
    return out(stem, "number", fs(t(n)),
               {"index1": i, "value1": fs(t(i)), "index2": j, "value2": fs(t(j)), "query_index": n},
               ["公差 = (%s − %s) / %d = %s" % (fs(t(j)), fs(t(i)), j - i, fs(d)),
                "第 %d 項 = 第 %d 項 + %d×公差 = %s" % (n, j, n - j, fs(t(n)))])


def f_b07(R):
    if R.random() < 0.5:
        x = R.randint(-8, 8)
        d = R.choice([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5])
        y, p, q = x + d, x - d, x + 2 * d
        A, B = [p, "x", "y"], ["x", "y", q]
    else:
        y = R.randint(-10, 10)
        d = R.choice([-6, -4, -2, 2, 4, 6])
        x, p, q = y + d, y + d // 2, y - d
        A, B = ["x", p, "y"], [q, "y", "x"]
    stem = ("甲：%s 依序成等差數列；乙：%s 依序成等差數列。其中 x、y 為未知數，求 x、y。"
            % (cj(A), cj(B)))
    return out(stem, "multi_field", {"x": str(x), "y": str(y)},
               {"sequence_A": A, "sequence_B": B, "both_arithmetic": True},
               ["每個數列的中間項等於前後兩項的平均", "列出兩條一次式聯立求解", "x=%d，y=%d" % (x, y)],
               fields=[fld("x", "x"), fld("y", "y")])


def f_m01a(R):
    while True:
        i, j = R.randint(3, 20), R.randint(3, 20)
        if i != j:
            break
    d = F(R.choice([x for x in range(-9, 10) if x]), R.choice([1, 2, 3]))
    stem = "公差為 %s 的等差數列中，第 %d 項減第 %d 項（a_%d − a_%d）等於公差的幾倍？" % (fs(d), j, i, j, i)
    return out(stem, "number", str(j - i), {"difference": fs(d), "index_j": j, "index_i": i},
               ["a_j − a_i = (j − i)×d", "%d − %d = %d" % (j, i, j - i)])


def f_m01b(R):
    while True:
        i = R.randint(2, 12)
        j = i + R.choice([-5, -4, -3, -2, 2, 3, 4, 5, 6])
        p = R.randint(2, 20)
        q = R.randint(2, 20)
        if j >= 1 and p != q and (q - p) != (j - i) and (p, q) != (i, j):
            break
    D = R.choice([x for x in range(-18, 19) if x])
    ans = F(D) * F(q - p, j - i)
    stem = ("等差數列中，第 %d 項減第 %d 項等於 %d。求第 %d 項減第 %d 項。"
            % (j, i, D, q, p))
    return out(stem, "number", fs(ans), {"pair1": {"j": j, "i": i, "a_j_minus_a_i": D}, "pair2": {"q": q, "p": p}},
               ["差 = 項數差 × 公差", "公差 = %d/%d" % (D, j - i), "所求 = %d×公差 = %s" % (q - p, fs(ans))])


def f_m02(R):
    c = R.randint(-10, 15)
    dr = R.choice([x for x in range(-7, 8) if x])
    dc = R.choice([x for x in range(-7, 8) if x])
    row = [c + (k - 2) * dr for k in range(5)]
    col = [c + (k - 2) * dc for k in range(5)]
    pa = R.choice([0, 1, 3, 4])
    pb = R.choice([0, 1, 3, 4])
    grid = [["" for _ in range(5)] for _ in range(5)]
    for k in range(5):
        grid[2][k] = str(row[k])
        grid[k][2] = str(col[k])
    grid[2][pa] = "a"
    grid[pb][2] = "b"
    stem = ("下表中，第 3 列的 5 個數依序成等差數列，第 3 欄的 5 個數也依序成等差數列（空白格不必考慮）。"
            "求 a、b。")
    return out(stem, "multi_field", {"a": str(row[pa]), "b": str(col[pb])},
               {"grid": grid, "row_arithmetic": 3, "column_arithmetic": 3, "unknowns": {"a": [3, pa + 1], "b": [pb + 1, 3]}},
               ["第 3 列公差 %d，第 3 欄公差 %d" % (dr, dc), "a=%d，b=%d" % (row[pa], col[pb])],
               fields=[fld("a", "a"), fld("b", "b")],
               table_data={"headers": ["第1欄", "第2欄", "第3欄", "第4欄", "第5欄"], "rows": grid})


# ---------- chapter yes/no ----------
def f_c01(R):
    while True:
        L = R.sample(range(-9, 20), 5)
        if len({L[i + 1] - L[i] for i in range(4)}) > 1:
            break
    v = R.randint(0, 3)
    Ls = cj(L)
    g = {"list": L, "variant": v}
    if v == 0:
        s, t = "把 %s 這五個數依序排成一列，這一列數是一個有限數列。" % Ls, True
    elif v == 1:
        s, t = "數列 %s 與數列 %s 是同一個數列。" % (Ls, cj(L[::-1])), False
        g["compared_list"] = L[::-1]
    elif v == 2:
        s, t = "因為數列 %s 的相鄰兩項差不是定值，所以它不是數列。" % Ls, False
    else:
        k = R.randint(1, 5)
        val = L[k - 1] if R.random() < 0.5 else L[k % 5]
        s, t = "數列 %s 的第 %d 項是 %d。" % (Ls, k, val), val == L[k - 1]
        g["claimed_index"] = k
        g["claimed_value"] = val
    return yn("判斷下列敘述是否正確：\n" + s, t, g,
              ["只要是依序排成的一列數就是數列，不一定要有規律", "數列的順序不同就是不同的數列"])


def f_c02(R):
    a1 = F(R.randint(-8, 8), R.choice([1, 2]))
    d = F(R.choice([x for x in range(-6, 7) if x]), R.choice([1, 2, 3]))
    seq = [a1 + k * d for k in range(5)]
    if R.random() < 0.5:
        claim = d
    else:
        claim = R.choice([-d, d + 1, d - 1, 2 * d, d / 2])
    stem = "判斷下列敘述是否正確：\n數列 %s 是等差數列，公差為 %s。" % (cj(fs(x) for x in seq), fs(claim))
    return yn(stem, claim == d, {"sequence": [fs(x) for x in seq], "claimed_difference": fs(claim)},
              ["公差 = 後項 − 前項 = %s" % fs(d)])


def f_c03(R):
    a = R.randint(-15, 20)
    b = R.randint(-15, 20)
    mean = F(a + b, 2)
    if R.random() < 0.5:
        m = mean
    else:
        m = R.choice([x for x in (mean + 1, mean - 1, F(a + b), F(b - a), F(a * b)) if x != mean])
    stem = "判斷下列敘述是否正確：\n%s 是 %d 與 %d 的等差中項。" % (fs(m), a, b)
    return yn(stem, m == mean, {"first": a, "second": b, "claimed_middle": fs(m)},
              ["等差中項 = (%d + %d)/2 = %s" % (a, b, fs(mean))])


# ---------- chapter MCQ ----------
def f_u01(R):
    a1 = R.randint(-8, 8)
    d = R.choice([x for x in range(-5, 6) if x])
    c = R.choice([x for x in range(-6, 7) if x])
    seq = [a1 + k * d for k in range(5)]
    ch, ans = mc(R, d, [d + c, d - c, c, d * c, -d, d + 2 * c])
    stem = "等差數列 %s，將每一項都加上 %d 後得到新數列，新數列的公差是多少？" % (cj(seq), c)
    return out(stem, "single_choice", ans, {"sequence": seq, "added_constant": c, "choices_values": [x["text"] for x in ch]},
               ["每項同加一數，相鄰兩項的差不變"], choices=ch)


def f_u02(R):
    a1 = R.randint(-8, 8)
    d = R.choice([x for x in range(-5, 6) if x])
    k = R.choice([F(-3), F(-2), F(2), F(3), F(4), F(1, 2)])
    seq = [a1 + i * d for i in range(5)]
    ch, ans = mc(R, k * d, [d, d + k, k, d / k, -k * d, k * d + k, k * d + 1])
    stem = "等差數列 %s，將每一項都乘以 %s 後得到新數列，新數列的公差是多少？" % (cj(seq), fs(k))
    return out(stem, "single_choice", ans, {"sequence": seq, "multiplier": fs(k), "choices_values": [x["text"] for x in ch]},
               ["新公差 = 原公差 × %s" % fs(k)], choices=ch)


def f_u03(R):
    a1, b1 = R.randint(-8, 8), R.randint(-8, 8)
    d1 = R.choice([x for x in range(-5, 6) if x])
    d2 = R.choice([x for x in range(-5, 6) if x])
    A = [a1 + i * d1 for i in range(3)]
    B = [b1 + i * d2 for i in range(3)]
    ch, ans = mc(R, d1 + d2, [d1, d2, d1 - d2, d1 * d2, d1 + d2 + 1, d1 + d2 - 1, d2 - d1])
    stem = ("三個數 %s 成等差數列，另三個數 %s 也成等差數列。將對應的數相加，得到新的三個數 "
            "(%d+%d)、(%d+%d)、(%d+%d)，它們成等差數列，公差是多少？"
            % (cj(A), cj(B), A[0], B[0], A[1], B[1], A[2], B[2]))
    return out(stem, "single_choice", ans, {"sequence_A": A, "sequence_B": B, "choices_values": [x["text"] for x in ch]},
               ["新公差 = 兩個公差相加"], choices=ch)


def f_k01(R):
    while True:
        x = R.choice([v for v in range(-6, 9) if v])
        a = [R.choice([v for v in range(-4, 6) if v]) for _ in range(3)]
        coef = 2 * a[1] - a[0] - a[2]
        b1, b2 = R.randint(-9, 9), R.randint(-9, 9)
        b3 = coef * x - b1 + 2 * b2
        if coef != 0 and abs(b3) <= 40:
            break
    b = [b1, b2, b3]
    ev = [a[i] * x + b[i] for i in range(3)]
    d = ev[1] - ev[0]
    ex = [lin(a[i], b[i]) for i in range(3)]
    stem = "若 %s、%s、%s 三式依序成等差數列，求此數列的公差。" % (ex[0], ex[1], ex[2])
    return out(stem, "number", str(d),
               {"expressions": [{"x_coefficient": a[i], "constant": b[i]} for i in range(3)], "display": ex},
               ["中間項的 2 倍等於前後兩項的和，解得 x=%d" % x, "公差 = %d" % d])


def f_k02(R):
    base = R.randint(-10, 10)
    r = R.choice([v for v in range(-6, 7) if v])
    c = R.choice([v for v in range(-6, 7) if v])
    val = lambda i, j: base + i * c + j * r
    allc = [(i, j) for i in range(4) for j in range(4)]
    fixed = [(0, 0), (0, 1), (1, 0)]
    rest = [p for p in allc if p not in fixed]
    ua, ub = R.sample(rest, 2)
    rest2 = [p for p in rest if p not in (ua, ub)]
    reveal = set(fixed) | set(R.sample(rest2, 3))
    grid = []
    for i in range(4):
        row = []
        for j in range(4):
            if (i, j) == ua:
                row.append("a")
            elif (i, j) == ub:
                row.append("b")
            elif (i, j) in reveal:
                row.append(str(val(i, j)))
            else:
                row.append("")
        grid.append(row)
    stem = ("下表中，每一列的 4 個數都依序成等差數列且公差相同，每一欄的 4 個數也都依序成等差數列且公差相同"
            "（空白格不必考慮）。求 a、b。")
    return out(stem, "multi_field", {"a": str(val(*ua)), "b": str(val(*ub))},
               {"grid": grid, "rows_equal_difference": True, "columns_equal_difference": True,
                "unknowns": {"a": [ua[0] + 1, ua[1] + 1], "b": [ub[0] + 1, ub[1] + 1]}},
               ["由已知格求列公差 %d、欄公差 %d" % (r, c), "a=%d，b=%d" % (val(*ua), val(*ub))],
               fields=[fld("a", "a"), fld("b", "b")],
               table_data={"headers": ["第1欄", "第2欄", "第3欄", "第4欄"], "rows": grid})


def f_l02(R):
    n = R.randint(8, 30)
    s = 70
    h = s * math.sqrt(3) / 2
    cx = 340
    body = []
    for r in (1, 2, 3):
        yt = 20 + (r - 1) * h
        yb = yt + h
        bl = cx - r * s / 2
        for k in range(r):
            body.append(poly([(bl + k * s, yb), (bl + (k + 1) * s, yb), (bl + k * s + s / 2, yt)]))
        for k in range(r - 1):
            body.append(poly([(bl + s / 2 + k * s, yt), (bl + s / 2 + (k + 1) * s, yt), (bl + (k + 1) * s, yb)],
                             "#fff3e0"))
        body.append(txt(15, int(yt + h / 2 + 7), "第%d列" % r))
    stem = ("用大小相同的正三角形磁磚由上往下一列一列鋪成大三角形，圖中是最上面的 3 列。"
            "依此規律鋪到第 %d 列（最下面一列），這一列有幾塊磁磚？" % n)
    return out(stem, "number", str(2 * n - 1),
               {"shown_rows": [1, 2, 3], "tiles_in_shown_rows": [1, 3, 5], "pattern": "row i has 2i-1 tiles", "bottom_row": n},
               ["第 i 列有 2i−1 塊", "2×%d−1 = %d" % (n, 2 * n - 1)],
               diagram=svg(520, 240, "".join(body)))


KINDS = {
    "11_b01a": f_b01a, "11_b01b": f_b01b, "11_b01c": f_b01c, "11_b01d": f_b01d,
    "11_b02a": f_b02a, "11_b02b": f_b02b, "11_b02c": f_b02c,
    "11_b03": f_b03, "11_b04": f_b04, "11_b05a": f_b05a, "11_b05b": f_b05b,
    "11_b06a": f_b06a, "11_b06b": f_b06b, "11_b06c": f_b06c, "11_b07": f_b07,
    "11_m01a": f_m01a, "11_m01b": f_m01b, "11_m02": f_m02,
    "ch1_c01": f_c01, "ch1_c02": f_c02, "ch1_c03": f_c03,
    "ch1_u01": f_u01, "ch1_u02": f_u02, "ch1_u03": f_u03,
    "ch1_k01": f_k01, "ch1_k02": f_k02, "ch1_l02": f_l02,
}


def generate(kind, seed):
    if kind not in KINDS:
        raise ValueError("unknown kind: %s" % kind)
    R = random.Random(kind + str(seed))
    res = {"kind": kind, "seed": seed}
    res.update(KINDS[kind](R))
    return res