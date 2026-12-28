import random
from fractions import Fraction

_LET = "ABCD"


def _rng(kind, seed):
    return random.Random("%s|%s" % (kind, seed))


def _ans(x):
    """Exact string: integer, terminating decimal, or reduced fraction p/q."""
    fr = Fraction(x)
    if fr.denominator == 1:
        return str(fr.numerator)
    d = fr.denominator
    t = d
    while t % 2 == 0:
        t //= 2
    while t % 5 == 0:
        t //= 5
    if t == 1:
        n = abs(fr.numerator)
        scale, digits = 1, 0
        while (n * scale) % d != 0:
            scale *= 10
            digits += 1
        s = str(n * scale // d).rjust(digits + 1, "0")
        return ("-" if fr < 0 else "") + s[:-digits] + "." + s[-digits:]
    return "%d/%d" % (fr.numerator, fr.denominator)


def _fields(*pairs):
    return [{"key": k, "label": l, "mode": "numeric"} for k, l in pairs]


def _out(kind, seed, stem, mode, answer, givens, steps, fields=None, choices=None,
         table_data=None, chart_data=None, visual_spec=None):
    return dict(kind=kind, seed=seed, stem=stem, answer_mode=mode, answer=answer,
                givens=givens, reference_steps=steps, fields=fields, choices=choices,
                table_data=table_data, chart_data=chart_data, visual_spec=visual_spec)


def _ymax(m, step):
    return (m // step + 2) * step


def _freqs(r, n, lo, hi, k=5):
    f = [lo] * k
    for _ in range(n - lo * k):
        i = r.randrange(k)
        while f[i] >= hi:
            i = r.randrange(k)
        f[i] += 1
    return f


def _ivl(a, b):
    return "%d以上未滿%d" % (a, b)


THEMES = [
    ("同學最喜愛的水果投票", ["蘋果", "香蕉", "葡萄", "橘子"], "人"),
    ("社團博覽會各攤位的參觀人數", ["籃球", "合唱", "美術", "圍棋"], "人"),
    ("班級圖書角各類書籍的借閱量", ["故事", "科學", "漫畫", "歷史"], "本"),
]
CTX_G = [
    ("某班同學一分鐘跳繩次數", "次"),
    ("紙飛機試飛的飛行距離", "公尺"),
    ("同學每日閱讀時間", "分鐘"),
]
PROPS = [("喜歡數學", "不喜歡數學"), ("騎腳踏車上學", "不騎腳踏車上學"),
         ("有參加社團", "沒參加社團"), ("帶雨傘", "沒帶雨傘"), ("養寵物", "沒養寵物")]


# ---------------- b01 ----------------
def _bar_chart(theme, cats, unit, vals):
    return {"kind": "bar", "title": theme + "（模擬資料）", "xlabel": "類別",
            "ylabel": "數量（%s）" % unit, "labels": list(cats),
            "series": [{"name": "數量", "values": vals}], "ymax": 30, "step": 5}


def k_b01a(kind, seed, r):
    theme, cats, unit = r.choice(THEMES)
    h = r.randrange(4)
    vals = [r.randint(6, 20) for _ in range(4)]
    ref = r.choice([i for i in range(4) if i != h])
    d = r.randint(2, 6)
    vals[h] = vals[ref] + d
    total = sum(vals)
    shown = list(vals)
    shown[h] = None
    stem = ("下面長條圖是「%s」的統計（模擬資料），各長條上標示實際數量。其中「%s」的長條被遮住了，"
            "但已知「%s」比「%s」多 %d %s。請問：(1)被遮住的「%s」有多少%s？(2)四個類別合計共多少%s？"
            % (theme, cats[h], cats[h], cats[ref], d, unit, cats[h], unit, unit))
    return _out(kind, seed, stem, "multi_field",
                {"hidden": str(vals[h]), "total": str(total)},
                {"categories": cats, "shown_counts": {cats[i]: vals[i] for i in range(4) if i != h},
                 "hidden_category": cats[h], "reference_category": cats[ref], "difference": d, "unit": unit},
                ["被遮住數量 = %s的數量 + %d = %d" % (cats[ref], d, vals[h]),
                 "合計 = 三個已知數量 + 被遮住數量 = %d" % total],
                fields=_fields(("hidden", "被遮住的數量（%s）" % unit), ("total", "合計（%s）" % unit)),
                chart_data=_bar_chart(theme, cats, unit, shown),
                visual_spec={"legend": False, "data_labels": True})


def k_b01b(kind, seed, r):
    theme, cats, unit = r.choice(THEMES)
    while True:
        vals = [r.randint(6, 24) for _ in range(4)]
        h = r.randrange(4)
        x = r.choice([i for i in range(4) if i != h])
        if vals[h] != vals[x]:
            break
    total = sum(vals)
    shown = list(vals)
    shown[h] = None
    diff = abs(vals[h] - vals[x])
    stem = ("下面長條圖是「%s」的統計（模擬資料），各長條上標示實際數量，「%s」的長條被遮住了。"
            "已知四個類別合計共 %d %s。請問「%s」與「%s」相差多少%s？（取正值）"
            % (theme, cats[h], total, unit, cats[h], cats[x], unit))
    return _out(kind, seed, stem, "multi_field", {"diff": str(diff)},
                {"categories": cats, "shown_counts": {cats[i]: vals[i] for i in range(4) if i != h},
                 "hidden_category": cats[h], "total": total, "compare": [cats[h], cats[x]], "unit": unit},
                ["被遮住數量 = %d - 其餘三類之和 = %d" % (total, vals[h]),
                 "相差 = |%d - %d| = %d" % (vals[h], vals[x], diff)],
                fields=_fields(("diff", "相差（%s）" % unit)),
                chart_data=_bar_chart(theme, cats, unit, shown),
                visual_spec={"legend": False, "data_labels": True})


# ---------------- b02 ----------------
def _cross_params(r, need_cells=True):
    while True:
        N = r.randint(30, 48)
        a = r.randint(10, N - 8)
        b = r.randint(10, N - 8)
        c = r.randint(2, min(a, b) - 1)
        if N - a - b + c >= 2 and a - c >= 2 and b - c >= 2:
            return N, a, b, c


def k_b02a(kind, seed, r):
    pa, pb = r.sample(PROPS, 2)
    N, a, b, c = _cross_params(r)
    cells = [[c, a - c, a], [b - c, N - a - b + c, N - a], [b, N - b, N]]
    stem = ("某班共有 %d 位同學（模擬資料）。其中「%s」的有 %d 人，「%s」的有 %d 人，兩者都符合的有 %d 人。"
            "請完成下列 2×2 交叉表（含合計與總計），每格填人數。列為「%s」與否，欄為「%s」與否。"
            % (N, pa[0], a, pb[0], b, c, pa[0], pb[0]))
    rows = [[pa[0], None, None, None], [pa[1], None, None, None], ["合計", None, None, None]]
    blanks, ans, labels = [], {}, ["%s", "%s", "合計"]
    colnames = [pb[0], pb[1], "合計"]
    rown = [pa[0], pa[1], "合計"]
    pairs = []
    for i in range(3):
        for j in range(3):
            k = "r%dc%d" % (i, j + 1)
            blanks.append({"row": i, "col": j + 1, "field_key": k})
            ans[k] = str(cells[i][j])
            pairs.append((k, "%s／%s" % (rown[i], colnames[j])))
    return _out(kind, seed, stem, "multi_field", ans,
                {"N": N, "A_count": a, "B_count": b, "both": c, "A": pa[0], "B": pb[0]},
                ["A有B有 = %d；A有B無 = %d - %d = %d" % (c, a, c, a - c),
                 "A無B有 = %d - %d = %d；A無B無 = %d - %d - %d + %d = %d" % (b, c, b - c, N, a, b, c, N - a - b + c),
                 "列、欄合計分別相加，總計 = %d" % N],
                fields=_fields(*pairs),
                table_data={"headers": ["類別", pb[0], pb[1], "合計"], "rows": rows, "blank_cells": blanks})


def k_b02b(kind, seed, r):
    pa, pb = r.sample(PROPS, 2)
    while True:
        N, a, b, c = _cross_params(r)
        x = N - a - b + c
        y = a - c
        if x != y:
            break
    diff = abs(x - y)
    stem = ("某班共有 %d 位同學（模擬資料）。其中「%s」的有 %d 人，「%s」的有 %d 人，兩者都符合的有 %d 人。"
            "請問「%s且%s」的人數，與「%s且%s」的人數，相差多少人？（取正值）"
            % (N, pa[0], a, pb[0], b, c, pa[1], pb[1], pa[0], pb[1]))
    return _out(kind, seed, stem, "multi_field", {"diff": str(diff)},
                {"N": N, "A_count": a, "B_count": b, "both": c},
                ["A無B無 = %d - %d - %d + %d = %d" % (N, a, b, c, x),
                 "A有B無 = %d - %d = %d" % (a, c, y), "相差 = %d" % diff],
                fields=_fields(("diff", "相差（人）")))


# ---------------- b03 ----------------
def k_b03a(kind, seed, r):
    while True:
        d = [r.randint(20, 60) for _ in range(10)]
        s = sorted(d)
        if s[4] != s[5]:
            break
    med = Fraction(s[4] + s[5], 2)
    stem = "某小組 10 位同學的投籃進球數（模擬資料，未排序）為：%s。請問這組資料的中位數是多少？" % "、".join(map(str, d))
    return _out(kind, seed, stem, "multi_field", {"median": _ans(med)},
                {"raw": d, "sorted": s, "rank5": s[4], "rank6": s[5]},
                ["由小到大排序：%s" % "、".join(map(str, s)),
                 "第5、6筆為 %d、%d，中位數 = (%d+%d)/2 = %s" % (s[4], s[5], s[4], s[5], _ans(med))],
                fields=_fields(("median", "中位數")))


def k_b03b(kind, seed, r):
    v = r.sample(range(10, 41), 6)
    m, v1, v2, s1, s2, s3 = v
    d = [m] * 3 + [v1] * 2 + [v2] * 2 + [s1, s2, s3]
    r.shuffle(d)
    stem = "某社團 10 位成員一次測驗的得分（模擬資料）為：%s。請問這組資料的眾數是多少？" % "、".join(map(str, d))
    return _out(kind, seed, stem, "multi_field", {"mode": str(m)},
                {"raw": d, "mode": m, "mode_count": 3},
                ["統計各數出現次數，%d 出現 3 次，其餘至多 2 次" % m, "眾數 = %d" % m],
                fields=_fields(("mode", "眾數")))


# ---------------- b04 ----------------
def _grouped_raw(r, n=20):
    w = r.choice([4, 6, 10])
    s = r.choice([0, 10, 20, 30])
    f = _freqs(r, n, 1, 8)
    edges = [s + i * w for i in range(6)]
    vals = []
    for i, c in enumerate(f):
        for _ in range(c):
            vals.append(r.randint(edges[i], edges[i + 1] - 1))
    r.shuffle(vals)
    return w, edges, f, vals


def k_b04a(kind, seed, r):
    ctx = r.choice(CTX_G)
    w, edges, f, vals = _grouped_raw(r)
    ivs = [_ivl(edges[i], edges[i + 1]) for i in range(5)]
    stem = ("下面是 20 筆%s（單位：%s，模擬資料）：%s。依組距 %d 分成五組，各組為「左邊包含、右邊不包含」，"
            "組別為 %s。請完成次數分配表（含合計）。"
            % (ctx[0], ctx[1], "、".join(map(str, vals)), w, "、".join(ivs)))
    rows = [[ivs[i], None] for i in range(5)] + [["合計", None]]
    blanks = [{"row": i, "col": 1, "field_key": "r%dc1" % i} for i in range(6)]
    ans = {"r%dc1" % i: str(f[i]) for i in range(5)}
    ans["r5c1"] = "20"
    pairs = [("r%dc1" % i, ivs[i] + "的次數") for i in range(5)] + [("r5c1", "合計")]
    return _out(kind, seed, stem, "multi_field", ans,
                {"raw": vals, "edges": edges, "width": w, "inclusion": "left-closed right-open", "frequencies": f},
                ["逐筆歸入各組（左閉右開）並劃記", "次數依序為 %s，合計 20" % "、".join(map(str, f))],
                fields=_fields(*pairs),
                table_data={"headers": ["組別（%s）" % ctx[1], "次數"], "rows": rows, "blank_cells": blanks})


def k_b04b(kind, seed, r):
    ctx = r.choice(CTX_G)
    w, edges, f, vals = _grouped_raw(r)
    ivs = ["%d~%d" % (edges[i], edges[i + 1]) for i in range(5)]
    stem = ("下面是 20 筆%s（單位：%s，模擬資料）：%s。依組距 %d 分成五組，各組為「左邊包含、右邊不包含」，"
            "橫軸依序為 %s。請在圖上畫出這組資料的直方圖（長條高度為各組次數）。"
            % (ctx[0], ctx[1], "、".join(map(str, vals)), w, "、".join(ivs)))
    chart = {"kind": "histogram", "labels": ivs, "ymax": max(8, max(f) + 2), "step": 1,
             "xlabel": "組別（%s）" % ctx[1], "ylabel": "次數（人）"}
    return _out(kind, seed, stem, "multi_field", {"plot": list(f)},
                {"raw": vals, "edges": edges, "width": w, "inclusion": "left-closed right-open", "frequencies": f},
                ["依左閉右開歸組並計數", "五個長條高度依序為 %s" % "、".join(map(str, f))],
                fields=[{"key": "plot", "label": "直方圖五個長條高度", "mode": "chart_draw", "chart": chart}])


def k_b04c(kind, seed, r):
    ctx = r.choice(CTX_G)
    w, edges, f, vals = _grouped_raw(r)
    mids = [Fraction(edges[i] + edges[i + 1], 2) for i in range(5)]
    ml = [_ans(m) for m in mids]
    ivs = [_ivl(edges[i], edges[i + 1]) for i in range(5)]
    stem = ("下面是 20 筆%s（單位：%s，模擬資料）：%s。依組距 %d 分成五組，各組為「左邊包含、右邊不包含」：%s。"
            "請以各組組中點（橫軸標示 %s）為位置，在圖上畫出次數分配折線圖。只需標出這五個點並連線，"
            "不需另外加上兩端次數為 0 的點。"
            % (ctx[0], ctx[1], "、".join(map(str, vals)), w, "、".join(ivs), "、".join(ml)))
    chart = {"kind": "polygon", "labels": ml, "ymax": max(8, max(f) + 2), "step": 1,
             "xlabel": "組中點（%s）" % ctx[1], "ylabel": "次數（人）"}
    return _out(kind, seed, stem, "multi_field", {"plot": list(f)},
                {"raw": vals, "edges": edges, "midpoints": ml, "frequencies": f, "endpoints_added": False},
                ["求出各組次數", "各組組中點對應的次數依序為 %s，連成折線" % "、".join(map(str, f))],
                fields=[{"key": "plot", "label": "五個組中點的次數", "mode": "chart_draw", "chart": chart}])


# ---------------- b05 ----------------
def _two_scores(r):
    A, B = [], []
    for _ in range(5):
        a, b = r.sample(range(40, 100), 2)
        A.append(a)
        B.append(b)
    return A, B


def _score_table(A, B):
    return {"headers": ["選手", "第1回", "第2回", "第3回", "第4回", "第5回"],
            "rows": [["甲"] + A, ["乙"] + B]}


def k_b05a(kind, seed, r):
    A, B = _two_scores(r)
    wa = sum(1 for i in range(5) if A[i] > B[i])
    win, k = ("甲", wa) if wa >= 3 else ("乙", 5 - wa)
    allc = [(p, kk) for p in ("甲", "乙") for kk in (3, 4, 5)]
    others = [c for c in allc if c != (win, k)]
    opts = [(win, k)] + r.sample(others, 3)
    r.shuffle(opts)
    choices = [{"label": _LET[i], "text": "%s贏的回合較多，共贏 %d 回合" % opts[i]} for i in range(4)]
    ans = _LET[opts.index((win, k))]
    stem = "甲、乙兩人玩五回合的投擲遊戲（模擬資料），每回合得分較高者贏得該回合，下表為各回合得分。哪一個敘述正確？"
    return _out(kind, seed, stem, "single_choice", ans,
                {"A_scores": A, "B_scores": B, "A_wins": wa, "B_wins": 5 - wa},
                ["逐回合比較，甲贏 %d 回合、乙贏 %d 回合" % (wa, 5 - wa)],
                choices=choices, table_data=_score_table(A, B))


def k_b05b(kind, seed, r):
    while True:
        A, B = _two_scores(r)
        if max(A) != max(B):
            break
    d = abs(max(A) - max(B))
    stem = "甲、乙兩人玩五回合的投擲遊戲（模擬資料），下表為各回合得分。兩人各自的最高得分相差多少分？（取正值）"
    return _out(kind, seed, stem, "multi_field", {"diff": str(d)},
                {"A_scores": A, "B_scores": B, "A_max": max(A), "B_max": max(B)},
                ["甲最高 %d，乙最高 %d" % (max(A), max(B)), "相差 %d" % d],
                fields=_fields(("diff", "最高得分的差（分）")), table_data=_score_table(A, B))


def k_b05c(kind, seed, r):
    while True:
        A, B = _two_scores(r)
        if sum(A) != sum(B):
            break
    ma, mb = Fraction(sum(A), 5), Fraction(sum(B), 5)
    d = abs(ma - mb)
    stem = "甲、乙兩人玩五回合的投擲遊戲（模擬資料），下表為各回合得分。兩人五回合平均得分相差多少分？（取正值，可用小數或分數表示）"
    return _out(kind, seed, stem, "multi_field", {"diff": _ans(d)},
                {"A_scores": A, "B_scores": B, "A_mean": _ans(ma), "B_mean": _ans(mb)},
                ["甲平均 = %d/5 = %s；乙平均 = %d/5 = %s" % (sum(A), _ans(ma), sum(B), _ans(mb)),
                 "平均相差 %s" % _ans(d)],
                fields=_fields(("diff", "平均得分的差（分）")), table_data=_score_table(A, B))


# ---------------- b06 ----------------
def _poly_setup(r, nlo, nhi, hi=10):
    ctx = r.choice(CTX_G)
    w = r.choice([4, 6, 10])
    s = r.choice([0, 10, 20, 30])
    n = r.randint(nlo, nhi)
    f = _freqs(r, n, 1, hi)
    edges = [s + i * w for i in range(6)]
    return ctx, w, edges, f


def _poly_chart(ctx, w, edges, series, step=2):
    mids = [Fraction(edges[i] + edges[i + 1], 2) for i in range(5)]
    mx = max(max(v) for _, v in series)
    return {"kind": "line", "title": ctx[0] + "次數分配折線圖（模擬資料）",
            "xlabel": "組中點（%s；組距 %d）" % (ctx[1], w), "ylabel": "人數（人）",
            "labels": [_ans(m) for m in mids],
            "series": [{"name": n, "values": list(v)} for n, v in series],
            "ymax": _ymax(mx, step), "step": step}


def _poly_intro(ctx, w, edges):
    ivs = [_ivl(edges[i], edges[i + 1]) for i in range(5)]
    mids = [_ans(Fraction(edges[i] + edges[i + 1], 2)) for i in range(5)]
    return ("下圖是%s（單位：%s，模擬資料）的次數分配折線圖，橫軸為各組組中點，縱軸為人數，各點標示實際次數。"
            "五組依序為 %s（皆左邊包含、右邊不包含），組中點依序為 %s。"
            % (ctx[0], ctx[1], "、".join(ivs), "、".join(mids))), ivs, mids


def k_b06a(kind, seed, r):
    while True:
        ctx, w, edges, f = _poly_setup(r, 24, 36)
        if f.count(max(f)) == 1 and f.count(min(f)) == 1:
            break
    imax, imin = f.index(max(f)), f.index(min(f))
    mid = lambda i: Fraction(edges[i] + edges[i + 1], 2)
    intro, ivs, mids = _poly_intro(ctx, w, edges)
    stem = intro + "請回答：次數最多那一組的組中點、次數最少那一組的組中點，以及這兩組人數相差多少人？"
    return _out(kind, seed, stem, "multi_field",
                {"max_mid": _ans(mid(imax)), "min_mid": _ans(mid(imin)), "diff": str(max(f) - min(f))},
                {"edges": edges, "frequencies": f, "max_group_index": imax + 1, "min_group_index": imin + 1},
                ["最高點為第 %d 組（組中點 %s）次數 %d" % (imax + 1, _ans(mid(imax)), max(f)),
                 "最低點為第 %d 組（組中點 %s）次數 %d" % (imin + 1, _ans(mid(imin)), min(f)),
                 "相差 %d" % (max(f) - min(f))],
                fields=_fields(("max_mid", "次數最多組的組中點（%s）" % ctx[1]),
                               ("min_mid", "次數最少組的組中點（%s）" % ctx[1]),
                               ("diff", "兩組人數相差（人）")),
                chart_data=_poly_chart(ctx, w, edges, [("人數", f)]),
                visual_spec={"legend": False, "data_labels": True})


def k_b06b(kind, seed, r):
    ctx, w, edges, f = _poly_setup(r, 24, 36)
    cnt = r.choice([2, 3])
    i = r.randint(0, 5 - cnt)
    j = i + cnt
    tot = sum(f[i:j])
    intro, ivs, mids = _poly_intro(ctx, w, edges)
    stem = intro + "請問%s以上、未滿%s（含左端、不含右端）的人數共有多少人？" % (edges[i], edges[j])
    return _out(kind, seed, stem, "multi_field", {"total": str(tot)},
                {"edges": edges, "frequencies": f, "from_edge": edges[i], "to_edge": edges[j]},
                ["包含第 %d 到第 %d 組" % (i + 1, j), "人數 = %s = %d" % ("+".join(map(str, f[i:j])), tot)],
                fields=_fields(("total", "人數（人）")),
                chart_data=_poly_chart(ctx, w, edges, [("人數", f)]),
                visual_spec={"legend": False, "data_labels": True})


def k_b06c(kind, seed, r):
    ctx, w, edges, f = _poly_setup(r, 20, 36)
    mids = [Fraction(edges[i] + edges[i + 1], 2) for i in range(5)]
    n = sum(f)
    mean = sum(m * c for m, c in zip(mids, f)) / n
    intro, ivs, ml = _poly_intro(ctx, w, edges)
    stem = intro + "請用各組組中點代表該組資料，以組中點乘以次數的加權方式，求這組資料的近似平均數（%s）。可用整數、小數或最簡分數表示。" % ctx[1]
    return _out(kind, seed, stem, "multi_field", {"mean": _ans(mean)},
                {"edges": edges, "midpoints": ml, "frequencies": f, "total": n},
                ["總人數 = %d" % n,
                 "加權和 = %s = %s" % ("+".join("%s×%d" % (a, b) for a, b in zip(ml, f)), _ans(sum(m * c for m, c in zip(mids, f)))),
                 "平均 = %s" % _ans(mean)],
                fields=_fields(("mean", "近似平均數（%s）" % ctx[1])),
                chart_data=_poly_chart(ctx, w, edges, [("人數", f)]),
                visual_spec={"legend": False, "data_labels": True})


def k_b06d(kind, seed, r):
    while True:
        ctx, w, edges, f = _poly_setup(r, 20, 36, hi=12)
        n = sum(f)
        if n % 2:
            continue

        def grp(rank):
            c = 0
            for i in range(5):
                c += f[i]
                if rank <= c:
                    return i

        if grp(n // 2) == grp(n // 2 + 1):
            g = grp(n // 2)
            break
    others = r.sample([i for i in range(5) if i != g], 3)
    idx = [g] + others
    r.shuffle(idx)
    choices = [{"label": _LET[k], "text": _ivl(edges[idx[k]], edges[idx[k] + 1]) + ctx[1]} for k in range(4)]
    ans = _LET[idx.index(g)]
    intro, ivs, ml = _poly_intro(ctx, w, edges)
    stem = intro + "這組資料共有 %d 筆，中位數是第 %d、%d 筆的平均。請問中位數落在哪一組？" % (n, n // 2, n // 2 + 1)
    return _out(kind, seed, stem, "single_choice", ans,
                {"edges": edges, "frequencies": f, "total": n, "median_group_index": g + 1},
                ["累計次數：%s" % "、".join(str(sum(f[:i + 1])) for i in range(5)),
                 "第 %d、%d 筆都在第 %d 組" % (n // 2, n // 2 + 1, g + 1)],
                choices=choices, chart_data=_poly_chart(ctx, w, edges, [("人數", f)]),
                visual_spec={"legend": False, "data_labels": True})


# ---------------- m ----------------
def k_m01(kind, seed, r):
    n1, n2 = r.choice([(8, 12), (5, 15), (10, 15), (6, 14), (4, 16), (15, 10), (12, 8), (16, 4)])
    while True:
        m1, s1, m2, s2 = r.randint(3, 9), r.randint(0, 59), r.randint(3, 9), r.randint(0, 59)
        if 60 * m1 + s1 != 60 * m2 + s2:
            break
    t1, t2 = 60 * m1 + s1, 60 * m2 + s2
    mean = Fraction(n1 * t1 + n2 * t2, n1 + n2)
    stem = ("某活動中，甲組 %d 人完成任務的平均時間為 %d 分 %d 秒；乙組 %d 人的平均時間為 %d 分 %d 秒（模擬資料）。"
            "請問兩組合併後全體的平均時間是多少秒？可用整數、小數或最簡分數表示。" % (n1, m1, s1, n2, m2, s2))
    return _out(kind, seed, stem, "multi_field", {"mean": _ans(mean)},
                {"n1": n1, "mean1_sec": t1, "n2": n2, "mean2_sec": t2},
                ["甲組平均 %d 秒，乙組平均 %d 秒" % (t1, t2),
                 "總秒數 = %d×%d + %d×%d = %d" % (n1, t1, n2, t2, n1 * t1 + n2 * t2),
                 "平均 = %d/%d = %s 秒" % (n1 * t1 + n2 * t2, n1 + n2, _ans(mean))],
                fields=_fields(("mean", "合併平均時間（秒）")))


def _med(lst):
    s = sorted(lst)
    n = len(s)
    return Fraction(s[n // 2]) if n % 2 else Fraction(s[n // 2 - 1] + s[n // 2], 2)


def k_m02a(kind, seed, r):
    while True:
        n = r.choice([9, 10])
        right = r.sample(range(20, 80), n)
        i = r.randrange(n)
        w = r.randint(20, 79)
        if w == right[i] or w in right:
            continue
        wrong = list(right)
        wrong[i] = w
        old, new = _med(wrong), _med(right)
        if old != new:
            break
    chg = new - old
    stem = ("某班記錄了 %d 位同學的測驗分數（模擬資料）：%s。後來發現其中一筆 %d 抄錯了，正確應為 %d。"
            "請問更正後的中位數是多少？以及更正後的中位數比原本的中位數增加多少？（減少則填負數）"
            % (n, "、".join(map(str, wrong)), w, right[i]))
    return _out(kind, seed, stem, "multi_field", {"new_median": _ans(new), "change": _ans(chg)},
                {"recorded": wrong, "wrong_value": w, "correct_value": right[i],
                 "old_median": _ans(old), "new_median": _ans(new)},
                ["原資料中位數 = %s" % _ans(old),
                 "更正後排序：%s，中位數 = %s" % ("、".join(map(str, sorted(right))), _ans(new)),
                 "變化 = %s" % _ans(chg)],
                fields=_fields(("new_median", "更正後的中位數"), ("change", "中位數的變化量（更正後減原本）")))


def k_m02b(kind, seed, r):
    m, v, a, b = r.sample(range(10, 41), 4)
    wrong = [m] * 4 + [v] * 4 + [a, b]
    r.shuffle(wrong)
    stem = ("某小組 10 位成員的作業完成題數記錄（模擬資料）為：%s。後來發現其中一筆 %d 抄錯了，正確應為 %d。"
            "請問更正後這組資料的眾數是多少？" % ("、".join(map(str, wrong)), v, a))
    return _out(kind, seed, stem, "multi_field", {"mode": str(m)},
                {"recorded": wrong, "wrong_value": v, "correct_value": a,
                 "counts_after": {str(m): 4, str(v): 3, str(a): 2, str(b): 1}},
                ["更正前 %d 與 %d 各出現 4 次，沒有唯一眾數" % (m, v),
                 "更正後 %d 出現 4 次、%d 出現 3 次、%d 出現 2 次、%d 出現 1 次" % (m, v, a, b),
                 "眾數 = %d" % m],
                fields=_fields(("mode", "更正後的眾數")))


# ---------------- ch5 ----------------
def k_e01(kind, seed, r):
    ctx = r.choice(CTX_G)
    w = r.choice([4, 6, 10])
    s = r.choice([0, 10, 20])
    edges = [s + i * w for i in range(6)]
    while True:
        fa = _freqs(r, r.randint(24, 34), 1, 12)
        fb = _freqs(r, r.randint(24, 34), 1, 12)
        k = r.choice([1, 2, 3])
        ca, cb = sum(fa[k:]), sum(fb[k:])
        if ca != cb:
            break
    d = abs(ca - cb)
    ivs = [_ivl(edges[i], edges[i + 1]) for i in range(5)]
    mids = [_ans(Fraction(edges[i] + edges[i + 1], 2)) for i in range(5)]
    stem = ("下圖以兩條折線表示甲班與乙班的%s（單位：%s，模擬資料）次數分配，橫軸為組中點 %s，縱軸為人數，"
            "兩班使用相同的五組：%s（皆左邊包含、右邊不包含）。請問：%d %s以上（含 %d）的人數，甲班有幾人、乙班有幾人？兩班相差幾人？（取正值）"
            % (ctx[0], ctx[1], "、".join(mids), "、".join(ivs), edges[k], ctx[1], edges[k]))
    return _out(kind, seed, stem, "multi_field",
                {"a": str(ca), "b": str(cb), "diff": str(d)},
                {"edges": edges, "A_frequencies": fa, "B_frequencies": fb, "threshold": edges[k], "from_group_index": k + 1},
                ["%d 以上包含第 %d 組到第 5 組" % (edges[k], k + 1),
                 "甲班 = %s = %d；乙班 = %s = %d" % ("+".join(map(str, fa[k:])), ca, "+".join(map(str, fb[k:])), cb),
                 "相差 %d" % d],
                fields=_fields(("a", "甲班人數（人）"), ("b", "乙班人數（人）"), ("diff", "相差（人）")),
                chart_data=_poly_chart(ctx, w, edges, [("甲班", fa), ("乙班", fb)]),
                visual_spec={"legend": True, "data_labels": True})


def k_l01(kind, seed, r):
    names = ["甲社", "乙社", "丙社"]
    while True:
        firsts = [r.randint(10, 30) for _ in range(3)]
        deltas = r.sample(range(-8, 21), 3)
        lasts = [firsts[i] + deltas[i] for i in range(3)]
        if all(5 <= x <= 55 for x in lasts) and sorted(deltas)[-1] != sorted(deltas)[-2]:
            break
    series = []
    allv = []
    for i in range(3):
        mid = [r.randint(8, 50) for _ in range(3)]
        v = [firsts[i]] + mid + [lasts[i]]
        series.append({"name": names[i], "values": v})
        allv.append(v)
    best = deltas.index(max(deltas))
    choices = [{"label": "A", "text": "甲社"}, {"label": "B", "text": "乙社"},
               {"label": "C", "text": "丙社"}, {"label": "D", "text": "三個社團的增加量相同"}]
    labels = ["第1週", "第2週", "第3週", "第4週", "第5週"]
    stem = ("下面的長條圖是三個社團五週的活動參加人數（模擬資料），各長條上標示實際人數。"
            "若比較「第5週人數減去第1週人數」的增加量（可為負數），哪一個選項正確？")
    chart = {"kind": "bar", "title": "三個社團每週參加人數（模擬資料）", "xlabel": "週次",
             "ylabel": "人數（人）", "labels": labels, "series": series, "ymax": 60, "step": 10}
    return _out(kind, seed, stem, "single_choice", "ABC"[best],
                {"series": {names[i]: allv[i] for i in range(3)}, "increase": {names[i]: deltas[i] for i in range(3)}},
                ["第5週減第1週：" + "、".join("%s %d" % (names[i], deltas[i]) for i in range(3)),
                 "最大者為%s" % names[best]],
                choices=choices, chart_data=chart,
                visual_spec={"legend": True, "data_labels": True})


def k_l02(kind, seed, r):
    labels = ["第1期", "第2期", "第3期", "第4期", "第5期"]
    while True:
        A = [r.randint(20, 90) for _ in range(5)]
        B = [r.randint(20, 90) for _ in range(5)]
        if sum(A) > sum(B):
            break
    d = Fraction(sum(A) - sum(B), 5)
    stem = ("下面的折線圖是甲、乙兩組在五個時期的達成率（單位：%，模擬資料），各點標示實際百分比。"
            "請問甲組五期平均達成率比乙組五期平均達成率多幾個百分點？可用整數、小數或最簡分數表示。")
    chart = {"kind": "line", "title": "甲、乙兩組達成率（模擬資料）", "xlabel": "時期",
             "ylabel": "達成率（%）", "labels": labels,
             "series": [{"name": "甲組", "values": A}, {"name": "乙組", "values": B}],
             "ymax": 100, "step": 10}
    return _out(kind, seed, stem, "multi_field", {"diff": _ans(d)},
                {"A_percent": A, "B_percent": B, "A_sum": sum(A), "B_sum": sum(B)},
                ["甲平均 = %d/5，乙平均 = %d/5" % (sum(A), sum(B)),
                 "差 = (%d-%d)/5 = %s 個百分點" % (sum(A), sum(B), _ans(d))],
                fields=_fields(("diff", "平均達成率的差（百分點）")), chart_data=chart,
                visual_spec={"legend": True, "data_labels": True})


_DISPATCH = {
    "51_b01a": k_b01a, "51_b01b": k_b01b, "51_b02a": k_b02a, "51_b02b": k_b02b,
    "51_b03a": k_b03a, "51_b03b": k_b03b, "51_b04a": k_b04a, "51_b04b": k_b04b,
    "51_b04c": k_b04c, "51_b05a": k_b05a, "51_b05b": k_b05b, "51_b05c": k_b05c,
    "51_b06a": k_b06a, "51_b06b": k_b06b, "51_b06c": k_b06c, "51_b06d": k_b06d,
    "51_m01": k_m01, "51_m02a": k_m02a, "51_m02b": k_m02b,
    "ch5_e01": k_e01, "ch5_l01": k_l01, "ch5_l02": k_l02,
}


def generate(kind, seed):
    if kind not in _DISPATCH:
        raise ValueError("unknown kind: %s" % kind)
    return _DISPATCH[kind](kind, seed, _rng(kind, seed))

# Preserve the workbook's comparison and data-correction learning goals.
_original_generate = generate
def generate(kind, seed):
    from random import Random
    from fractions import Fraction
    from collections import Counter
    rng=Random(f"source-aligned|{kind}|{seed}")
    q=_original_generate(kind,seed)
    g=q["givens"]
    if kind in ("51_b02b","51_b05b","51_b05c"):
        if kind=="51_b02b":
            x=g["A_count"];y=g["N"]-x
            q["stem"]=q["stem"].split("。請問")[0]+"。請比較「符合第一項條件」與「不符合第一項條件」的人數，哪一組較多？"
            choices=["符合第一項","不符合第一項","一樣多"]
            q["reference_steps"]=[f"符合 {x} 人，不符合 {g['N']}-{x}={y} 人，比較兩個人數。"]
        else:
            x,y=(max(g["A_scores"]),max(g["B_scores"])) if kind.endswith("b") else (Fraction(sum(g["A_scores"]),5),Fraction(sum(g["B_scores"]),5))
            q["stem"]=q["stem"].split("。兩人")[0]+"。"+("若比較各自最高得分，" if kind.endswith("b") else "若比較五回合平均得分，")+"哪一位表現較好？"
            choices=["甲","乙","一樣好"];q["reference_steps"]=[f"甲 {x}，乙 {y}，比較兩個結果。"]
        q.update(answer_mode="single_choice",answer=("A" if x>y else "B" if y>x else "C"),choices=[dict(label=c,text=v) for c,v in zip("ABC",choices)],fields=None)
    if kind in ("51_m02a","51_m02b"):
        while True:
            center=rng.randint(42,76)
            raw=rng.sample(range(center-18,center+18),10) if kind.endswith("a") else [center]*4+rng.sample(range(center-18,center),3)+rng.sample(range(center+1,center+18),3)
            rng.shuffle(raw)
            wrong=rng.choice([v for v in raw if v!=center])
            new=rng.choice([v for v in range(center-18,center+18) if v!=wrong and v not in raw])
            updated=raw[:];updated[updated.index(wrong)]=new
            oldmode=Counter(raw).most_common(1)[0][0]
            newmode=Counter(updated).most_common(1)[0][0]
            med=lambda a:Fraction(sorted(a)[4]+sorted(a)[5],2)
            old,newv=(med(raw),med(updated)) if kind.endswith("a") else (oldmode,newmode)
            if kind.endswith("b") or old!=newv:break
        name="中位數" if kind.endswith("a") else "眾數"
        q.update(stem="十筆測驗分數："+", ".join(map(str,raw))+f"。其中 {wrong} 記錄錯誤，應改為 {new}。原來和更正後的{name}各為多少？計算答案之變化（減少用負數）。",
                 answer_mode="multi_field",answer={"old":str(old),"new":str(newv),"change":str(newv-old)},fields=[dict(key="old",label="原"+name,mode="numeric"),dict(key="new",label="更正後"+name,mode="numeric"),dict(key="change",label="變化",mode="numeric")],
                 givens={"recorded":raw,"wrong_value":wrong,"correct_value":new},reference_steps=[f"更正前 {name}={old}，更正後 {name}={newv}。變化={newv-old}。"])
    return q
