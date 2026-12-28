# -*- coding: utf-8 -*-
"""國中七年級 正比與反比 題型模板(純標準庫、決定性、精確 Fraction)。
generate(kind, seed) -> dict。本清單內的題型皆不需圖形,visual_spec 一律為 None。
givens 內的有理數一律以字串 'a/b' 或 'n' 表示。"""
import hashlib
import random
from fractions import Fraction as F

_REG = {}


def reg(kind):
    def deco(f):
        _REG[kind] = f
        return f
    return deco


def _rng(kind, seed):
    h = hashlib.sha256(("%s|%s" % (kind, seed)).encode("utf-8")).digest()
    return random.Random(int.from_bytes(h[:8], "big"))


def generate(kind, seed):
    if kind not in _REG:
        raise KeyError(kind)
    return _REG[kind](_rng(kind, seed), kind, seed)


# ---------- 共用工具 ----------
def fs(q):
    return str(F(q))


def disp(q):
    q = F(q)
    if q.denominator == 1:
        return str(q.numerator)
    if q.denominator == 2:
        return str(float(q))
    return fs(q)


def lin(c, v, d):
    s = ""
    if c != 0:
        s = ("-" if c < 0 else "") + ("" if abs(c) == 1 else str(abs(c))) + v
    if d != 0 or s == "":
        if s:
            s += ("+" if d > 0 else "-") + str(abs(d))
        else:
            s = ("-" if d < 0 else "") + str(abs(d))
    return s


def direct_eq(k):
    k = F(k)
    p, q = k.numerator, k.denominator
    if q == 1:
        coef = "" if p == 1 else "-" if p == -1 else str(p)
        return "y=%sx" % coef
    num = "x" if p == 1 else "-x" if p == -1 else "%dx" % p
    return "y=%s/%d" % (num, q)


def inverse_eq(k):
    k = F(k)
    if k.denominator == 1:
        return "y=%d/x" % k.numerator
    return "xy=%s" % fs(k)


def pack(kind, seed, stem, mode, answer, givens, steps,
         fields=None, choices=None, table_data=None):
    return dict(kind=kind, seed=seed, stem=stem, answer_mode=mode,
                answer=answer, givens=givens, reference_steps=steps,
                fields=fields, choices=choices, table_data=table_data,
                visual_spec=None)


def numeric(kind, seed, stem, ans, givens, steps, label="答案"):
    return pack(kind, seed, stem, "numeric", fs(ans), givens, steps,
                fields=[{"key": "answer", "label": label, "mode": "numeric"}])


def equation(kind, seed, stem, eq, givens, steps, label="關係式"):
    return pack(kind, seed, stem, "multi_field", {"part_1": eq}, givens, steps,
                fields=[{"key": "part_1", "label": label,
                         "mode": "proportion_equation"}])


YN = [{"label": "A", "text": "正確"}, {"label": "B", "text": "錯誤"}]
ABC = [{"label": "A", "text": "成正比"}, {"label": "B", "text": "成反比"},
       {"label": "C", "text": "不成正比也不成反比"}]


def yesno(kind, seed, stem, truth, givens, steps):
    givens = dict(givens, statement_true=bool(truth))
    return pack(kind, seed, stem, "yes_no", "A" if truth else "B", givens,
                steps, choices=[dict(c) for c in YN])


def abc(kind, seed, stem, ans, givens, steps):
    return pack(kind, seed, stem, "single_choice", ans, givens, steps,
                choices=[dict(c) for c in ABC])


def nz(r, lo, hi):
    return r.choice([v for v in range(lo, hi + 1) if v != 0])


def rand_k(r, signed=True):
    k = F(r.choice([1, 2, 3, 4, 5, 6, 7, 8, 9]), r.choice([1, 1, 2, 3, 4]))
    return -k if signed and r.random() < 0.5 else k


def pair_for(r, k):
    m = nz(r, -5, 5)
    x0 = k.denominator * m
    return F(x0), k * x0


# ---------- 三角形面積(底固定) ----------
@reg("32_b01a")
def _(r, kind, seed):
    b = r.choice([4, 6, 8, 10, 12, 14])
    hs = r.sample(range(1, 13), 4)
    i, j = r.sample(range(4), 2)
    k = F(b, 2)
    rows = []
    for n, h in enumerate(hs):
        rows.append(["乙" if n == j else str(h), "甲" if n == i else fs(k * h)])
    td = {"headers": ["高 h(公分)", "面積 A(平方公分)"], "rows": rows}
    stem = ("某三角形的底邊固定為 %d 公分,高為 h 公分時面積為 A 平方公分。"
            "下表是幾組對應值,請求出表中的甲、乙。" % b)
    g = {"base": b, "heights": hs, "areas": [fs(k * h) for h in hs],
         "missing_area_row": i, "missing_height_row": j}
    steps = ["A = b×h÷2 = %d×h÷2 = %s×h" % (b, fs(k)),
             "甲 = %s × %d = %s" % (fs(k), hs[i], fs(k * hs[i])),
             "乙 = A ÷ %s = %s ÷ %s = %d" % (fs(k), fs(k * hs[j]), fs(k), hs[j])]
    return pack(kind, seed, stem, "multi_field",
                {"part_1": fs(k * hs[i]), "part_2": str(hs[j])}, g, steps,
                fields=[{"key": "part_1", "label": "甲", "mode": "numeric"},
                        {"key": "part_2", "label": "乙", "mode": "numeric"}],
                table_data=td)


@reg("32_b01b")
def _(r, kind, seed):
    b = r.randint(3, 15)
    k = F(b, 2)
    stem = ("三角形的底邊固定為 %d 公分,高為 x 公分,面積為 y 平方公分。"
            "請寫出 y 與 x 的關係式。" % b)
    steps = ["面積 = 底×高÷2", "y = %d×x÷2 = %s x" % (b, fs(k))]
    return equation(kind, seed, stem, direct_eq(k),
                    {"base": b, "x": "高(公分)", "y": "面積(平方公分)"}, steps)


@reg("32_b01c")
def _(r, kind, seed):
    b = r.randint(3, 12)
    truth = r.random() < 0.5
    claim = "面積 y 與高 x 成正比" if truth else "面積 y 與高 x 成反比"
    stem = ("三角形的底邊固定為 %d 公分,高為 x 公分,面積為 y 平方公分。"
            "判斷:%s。" % (b, claim))
    steps = ["y = %d×x÷2 = %s x" % (b, fs(F(b, 2))),
             "y÷x = %s 為定值,所以 y 與 x 成正比" % fs(F(b, 2)),
             "因此「%s」%s" % (claim, "正確" if truth else "錯誤")]
    return yesno(kind, seed, stem, truth,
                 {"base": b, "claim": "direct" if truth else "inverse"}, steps)


# ---------- 正比 ----------
@reg("32_b02a")
def _(r, kind, seed):
    k = rand_k(r)
    x0, y0 = pair_for(r, k)
    stem = "已知 y 與 x 成正比,且 x = %s 時 y = %s。請寫出 y 與 x 的關係式。" % (fs(x0), fs(y0))
    steps = ["設 y = kx,x ≠ 0", "k = y÷x = %s÷%s = %s" % (fs(y0), fs(x0), fs(k)),
             "關係式為 %s" % direct_eq(k)]
    return equation(kind, seed, stem, direct_eq(k),
                    {"x0": fs(x0), "y0": fs(y0), "relation": "direct"}, steps)


@reg("32_b02b")
def _(r, kind, seed):
    k = rand_k(r)
    x0, y0 = pair_for(r, k)
    x1 = F(nz(r, -12, 12))
    while x1 == x0:
        x1 = F(nz(r, -12, 12))
    y1 = k * x1
    stem = ("已知 y 與 x 成正比,且 x = %s 時 y = %s。當 x = %s 時,y 是多少?"
            % (fs(x0), fs(y0), fs(x1)))
    steps = ["k = %s÷%s = %s" % (fs(y0), fs(x0), fs(k)),
             "y = %s×(%s) = %s" % (fs(k), fs(x1), fs(y1))]
    return numeric(kind, seed, stem, y1,
                   {"x0": fs(x0), "y0": fs(y0), "x1": fs(x1), "relation": "direct"},
                   steps, "y 的值")


CTX = [("某地圖", "圖上長度", "公分", "實際距離", "公里"),
       ("某建築模型", "模型高度", "公分", "實際建築高度", "公尺"),
       ("某彈簧的校正實驗", "所掛重量", "公克", "彈簧伸長量", "公釐"),
       ("某量杯的校正", "刻度讀數", "格", "水量", "毫升")]


@reg("32_b03a")
def _(r, kind, seed):
    desc, xn, xu, yn, yu = r.choice(CTX)
    k = F(r.choice([2, 3, 4, 5, 6, 8, 10]), r.choice([1, 1, 2]))
    x0, y0 = pair_for(r, k)
    x0, y0 = abs(x0), abs(y0)
    stem = ("%s:設%s為 x %s,%s為 y %s,且 x 與 y 成正比。"
            "已知 x = %s 時 y = %s,請寫出 y 與 x 的關係式。"
            % (desc, xn, xu, yn, yu, fs(x0), fs(y0)))
    steps = ["y = kx", "k = %s÷%s = %s" % (fs(y0), fs(x0), fs(k)),
             "關係式為 %s" % direct_eq(k)]
    return equation(kind, seed, stem, direct_eq(k),
                    {"x0": fs(x0), "y0": fs(y0), "x_unit": xu, "y_unit": yu}, steps)


@reg("32_b03b")
def _(r, kind, seed):
    desc, xn, xu, yn, yu = r.choice(CTX)
    k = F(r.choice([2, 3, 4, 5, 6, 8, 10]), r.choice([1, 1, 2]))
    x0, y0 = pair_for(r, k)
    x0, y0 = abs(x0), abs(y0)
    x1 = F(r.randint(2, 15))
    while x1 == x0:
        x1 = F(r.randint(2, 15))
    y1 = k * x1
    stem = ("%s:%s與%s成正比。已知%s %s %s 對應%s %s %s。"
            "現在量得%s為 %s %s,請問%s是多少%s?"
            % (desc, xn, yn, xn, fs(x0), xu, yn, fs(y0), yu, yn, fs(y1), yu, xn, xu))
    steps = ["x 與 y 成正比,y = kx,k = %s÷%s = %s" % (fs(y0), fs(x0), fs(k)),
             "x = y÷k = %s÷%s = %s" % (fs(y1), fs(k), fs(x1))]
    return numeric(kind, seed, stem, x1,
                   {"x0": fs(x0), "y0": fs(y0), "y1": fs(y1), "k": fs(k)},
                   steps, "%s(%s)" % (xn, xu))


# ---------- 三角形面積固定(反比) ----------
@reg("32_b04a")
def _(r, kind, seed):
    P = r.choice([24, 36, 48, 60, 72])
    divs = [d for d in range(1, 25) if P % d == 0]
    ds = r.sample(divs, 4)
    pairs = [(d, P // d) for d in ds]
    i, j = r.sample(range(4), 2)
    rows = [["甲" if n == i else str(b), "乙" if n == j else str(h)]
            for n, (b, h) in enumerate(pairs)]
    td = {"headers": ["底 x(公分)", "高 y(公分)"], "rows": rows}
    stem = ("某三角形的面積固定為 %d 平方公分,底為 x 公分,高為 y 公分。"
            "下表是幾組對應值,請求出表中的甲、乙。" % (P // 2))
    steps = ["底×高÷2 = %d,所以 底×高 = %d" % (P // 2, P),
             "甲 = %d÷%d = %d" % (P, pairs[i][1], pairs[i][0]),
             "乙 = %d÷%d = %d" % (P, pairs[j][0], pairs[j][1])]
    g = {"area": P // 2, "product": P, "pairs": [[b, h] for b, h in pairs],
         "missing_base_row": i, "missing_height_row": j}
    return pack(kind, seed, stem, "multi_field",
                {"part_1": str(pairs[i][0]), "part_2": str(pairs[j][1])}, g, steps,
                fields=[{"key": "part_1", "label": "甲", "mode": "numeric"},
                        {"key": "part_2", "label": "乙", "mode": "numeric"}],
                table_data=td)


@reg("32_b04b")
def _(r, kind, seed):
    A = r.choice([6, 9, 10, 12, 15, 18, 20, 24, 30])
    stem = ("三角形的面積固定為 %d 平方公分,底為 x 公分,高為 y 公分(x、y 皆為正數)。"
            "請寫出 y 與 x 的關係式。" % A)
    steps = ["x×y÷2 = %d" % A, "xy = %d,即 %s(x ≠ 0)" % (2 * A, inverse_eq(2 * A))]
    return equation(kind, seed, stem, inverse_eq(2 * A),
                    {"area": A, "product": 2 * A}, steps)


@reg("32_b04c")
def _(r, kind, seed):
    A = r.choice([6, 8, 10, 12, 15, 18, 24])
    truth = r.random() < 0.5
    claim = "底與高成反比" if truth else "底與高成正比"
    stem = "三角形的面積固定為 %d 平方公分。判斷:%s。" % (A, claim)
    steps = ["底×高 = %d 為定值" % (2 * A), "乘積固定,所以底與高成反比",
             "因此「%s」%s" % (claim, "正確" if truth else "錯誤")]
    return yesno(kind, seed, stem, truth, {"area": A, "product": 2 * A}, steps)


# ---------- 反比 ----------
@reg("32_b05a")
def _(r, kind, seed):
    while True:
        x0 = F(nz(r, -8, 8))
        y0 = F(nz(r, -9, 9), r.choice([1, 2, 3, 4]))
        if x0 < 0 or y0 < 0:
            break
    k = x0 * y0
    stem = "已知 y 與 x 成反比,且 x = %s 時 y = %s。請寫出 y 與 x 的關係式。" % (fs(x0), fs(y0))
    steps = ["xy = k", "k = (%s)×(%s) = %s" % (fs(x0), fs(y0), fs(k)),
             "關係式為 %s" % inverse_eq(k)]
    return equation(kind, seed, stem, inverse_eq(k),
                    {"x0": fs(x0), "y0": fs(y0), "k": fs(k)}, steps)


@reg("32_b05b")
def _(r, kind, seed):
    while True:
        x0 = F(nz(r, -8, 8))
        y0 = F(nz(r, -9, 9), r.choice([1, 2, 3]))
        if x0 < 0 or y0 < 0:
            break
    k = x0 * y0
    y1 = F(nz(r, -9, 9), r.choice([1, 2, 3]))
    while y1 == y0:
        y1 = F(nz(r, -9, 9), r.choice([1, 2, 3]))
    x1 = k / y1
    stem = ("已知 y 與 x 成反比,且 x = %s 時 y = %s。當 y = %s 時,x 是多少?"
            % (fs(x0), fs(y0), fs(y1)))
    steps = ["k = xy = %s" % fs(k), "x = k÷y = %s÷(%s) = %s" % (fs(k), fs(y1), fs(x1))]
    return numeric(kind, seed, stem, x1,
                   {"x0": fs(x0), "y0": fs(y0), "y1": fs(y1), "k": fs(k)},
                   steps, "x 的值")


# ---------- 單利 ----------
def _interest(r):
    P0 = r.choice([20000, 30000, 40000, 50000, 60000])
    r0 = r.choice([2, 3, 4, 5, 6])
    return P0, r0, F(P0 * r0, 100)


@reg("32_b06a")
def _(r, kind, seed):
    P0, r0, I = _interest(r)
    stem = ("單利計息一年,利息固定為 %s 元(本金 %d 元、年利率 %d%% 時的利息)。"
            "設年利率為 x%%(x 表示百分數的數值,例如 4%% 則 x = 4),本金為 y 元,"
            "請寫出 y 與 x 的關係式。" % (fs(I), P0, r0))
    K = 100 * I
    steps = ["一年利息 = 本金×年利率 = y×x÷100 = %s" % fs(I),
             "xy = %s,即 %s" % (fs(K), inverse_eq(K))]
    return equation(kind, seed, stem, inverse_eq(K),
                    {"interest": fs(I), "rate_unit": "percent_number", "product": fs(K)},
                    steps)


@reg("32_b06b")
def _(r, kind, seed):
    P0, r0, I = _interest(r)
    cands = [v for v in range(1, 11) if v != r0 and (P0 * r0) % v == 0]
    r1 = r.choice(cands)
    P1 = F(P0 * r0, r1)
    stem = ("單利計息一年,利息固定為 %s 元(本金 %d 元、年利率 %d%% 時的利息)。"
            "若年利率改為 %d%%,本金需為多少元?" % (fs(I), P0, r0, r1))
    steps = ["本金×年利率(百分數的數值)÷100 = %s" % fs(I),
             "本金 × %d ÷ 100 = %s" % (r1, fs(I)),
             "本金 = %s×100÷%d = %s" % (fs(I), r1, fs(P1))]
    return numeric(kind, seed, stem, P1,
                   {"interest": fs(I), "rate_percent": r1}, steps, "本金(元)")


# ---------- 三選一分類 ----------
@reg("32_b07a")
def _(r,kind,seed):
    p=r.randint(20,90)
    stem="某店每件商品固定售價 %d 元，買 x 件共花費 y 元（不另加其他費用）。x 與 y 的關係為何？"%p
    return abc(kind,seed,stem,"A",{"unit_price":p,"relation":"y=%dx"%p},["總價＝單價×件數","y/x 為固定值，成正比"])


@reg("32_b07b")
def _(r,kind,seed):
    D=r.choice([60,90,120,150,180,240])
    stem="甲、乙兩地距離固定為 %d 公里，以時速 v 公里行駛需 t 小時。v 與 t 的關係為何？"%D
    return abc(kind,seed,stem,"B",{"distance":D,"relation":"vt=%d"%D},["距離＝速率×時間","v×t 為定值，成反比"])


@reg("32_b07c")
def _(r, kind, seed):
    h = r.choice([4, 5, 6, 8, 10])
    A = h * r.randint(5, 12)
    s = F(2 * A, h)
    stem = ("某梯形的面積固定為 %d 平方公分,高固定為 %d 公分,上底為 x 公分,下底為 y 公分。"
            "x 與 y 的關係為何?" % (A, h))
    steps = ["(x+y)×%d÷2 = %d" % (h, A), "x + y = %s 為定值(和固定)" % fs(s),
             "y = %s - x,y÷x、xy 都不是定值,所以兩者皆非" % fs(s)]
    return abc(kind, seed, stem, "C",
               {"area": A, "height": h, "sum_of_bases": fs(s)}, steps)


@reg("32_b07d")
def _(r, kind, seed):
    a, b = nz(r, -9, 9), nz(r, -9, 9)
    if r.random() < 0.5:
        form = "x:(%d) = (%d):y" % (a, b)
    else:
        form = "(%d):x = y:(%d)" % (a, b)
    stem = "已知 %s,其中 x、y 皆不為 0。x 與 y 的關係為何?" % form
    steps = ["比相等時,內項積等於外項積", "xy = (%d)×(%d) = %d,為不為 0 的定值" % (a, b, a * b),
             "乘積固定,成反比"]
    return abc(kind, seed, stem, "B", {"a": a, "b": b, "form": form, "product": a * b}, steps)


# ---------- 多組資料表 ----------
def _isd(xs, ys):
    return len({y / x for x, y in zip(xs, ys)}) == 1


def _isi(xs, ys):
    return len({x * y for x, y in zip(xs, ys)}) == 1


def _grp(r, typ):
    if typ in ("dpos", "dneg"):
        s = 1 if typ == "dpos" else -1
        k = s * r.choice([F(1), F(2), F(3), F(4), F(5), F(3, 2), F(1, 2), F(5, 2)])
        xs = [F(v) for v in r.sample([-8, -6, -4, -2, 2, 4, 6, 8], 4)]
        return xs, [k * x for x in xs]
    if typ in ("ipos", "ineg"):
        s = 1 if typ == "ipos" else -1
        m = r.choice([12, 24, 36, 48])
        k = s * m
        divs = [d for d in (1, 2, 3, 4, 6, 8, 12) if m % d == 0]
        pool = divs + [-d for d in divs]
        xs = [F(v) for v in r.sample(pool, 4)]
        return xs, [F(k) / x for x in xs]
    while True:
        kk = r.choice([-4, -3, -2, -1, 1, 2, 3, 4])
        c = r.choice([-6, -4, -3, -2, 2, 3, 4, 6])
        xs = [F(v) for v in r.sample([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5], 4)]
        ys = [kk * x + c for x in xs]
        if all(y != 0 for y in ys) and not _isd(xs, ys) and not _isi(xs, ys):
            return xs, ys


def _groups(r, types):
    types = list(types)
    r.shuffle(types)
    gs = []
    for n, t in zip("ABCD", types):
        xs, ys = _grp(r, t)
        gs.append({"name": n, "type": t, "xs": xs, "ys": ys})
    return gs


def _gtable(gs):
    rows = []
    for g in gs:
        rows.append([g["name"], "x"] + [fs(v) for v in g["xs"]])
        rows.append([g["name"], "y"] + [fs(v) for v in g["ys"]])
    return {"headers": ["組別", "量", "第1筆", "第2筆", "第3筆", "第4筆"], "rows": rows}


def _ggivens(gs):
    return {"groups": {g["name"]: {"x": [fs(v) for v in g["xs"]],
                                   "y": [fs(v) for v in g["ys"]]} for g in gs}}


def _gsteps(gs, mode):
    out = []
    for g in gs:
        if mode == "d":
            vals = [fs(y / x) for x, y in zip(g["xs"], g["ys"])]
            out.append("%s 組 y÷x:%s" % (g["name"], "、".join(vals)))
        else:
            vals = [fs(x * y) for x, y in zip(g["xs"], g["ys"])]
            out.append("%s 組 xy:%s" % (g["name"], "、".join(vals)))
    return out


def _gchoices(gs):
    return [{"label": g["name"], "text": "%s 組" % g["name"]} for g in gs]


@reg("32_b08a")
def _(r, kind, seed):
    gs = _groups(r, ["dpos", "dneg", "ipos" if r.random() < .5 else "ineg", "n"])
    ans = [g["name"] for g in gs if _isd(g["xs"], g["ys"])]
    stem = ("下表是 A、B、C、D 四組 x、y 的對應值(各組 x 皆不為 0)。"
            "請選出所有「y 與 x 成正比」的組別。")
    steps = _gsteps(gs, "d") + ["y÷x 為同一個非零定值者成正比:" + "、".join(ans)]
    return pack(kind, seed, stem, "multi_choice", sorted(ans), _ggivens(gs), steps,
                choices=_gchoices(gs), table_data=_gtable(gs))


@reg("32_b08b")
def _(r, kind, seed):
    gs = _groups(r, ["ipos", "ineg", "dpos" if r.random() < .5 else "dneg", "n"])
    ans = [g["name"] for g in gs if _isi(g["xs"], g["ys"])]
    stem = ("下表是 A、B、C、D 四組 x、y 的對應值(各組 x、y 皆不為 0)。"
            "請選出所有「y 與 x 成反比」的組別。")
    steps = _gsteps(gs, "i") + ["xy 為同一個非零定值者成反比:" + "、".join(ans)]
    return pack(kind, seed, stem, "multi_choice", sorted(ans), _ggivens(gs), steps,
                choices=_gchoices(gs), table_data=_gtable(gs))


def _sel_num(r, kind, seed, types, test, kval, qtxt, klabel, mode):
    gs = _groups(r, types)
    hit = [g for g in gs if test(g["xs"], g["ys"])]
    g0 = hit[0]
    k = kval(g0["xs"][0], g0["ys"][0])
    stem = ("下表是 A、B、C、D 四組 x、y 的對應值(各組 x、y 皆不為 0)。"
            "其中恰有一組%s。請選出該組,並求出常數 k。" % qtxt)
    fields = [{"key": "part_1", "label": "符合的組別", "mode": "select",
               "choices": [{"label": "%s 組" % g["name"], "value": g["name"]} for g in gs]},
              {"key": "part_2", "label": klabel, "mode": "numeric"}]
    steps = _gsteps(gs, mode) + ["符合的是 %s 組,k = %s" % (g0["name"], fs(k))]
    return pack(kind, seed, stem, "multi_field",
                {"part_1": g0["name"], "part_2": fs(k)}, _ggivens(gs), steps,
                fields=fields, table_data=_gtable(gs))


@reg("32_b08c")
def _(r, kind, seed):
    d = r.choice(["dpos", "dneg"])
    return _sel_num(r, kind, seed, [d, r.choice(["ipos", "ineg"]), "n", "n"],
                    _isd, lambda x, y: y / x, "滿足 y = kx(k 為不為 0 的常數)",
                    "k 的值", "d")


@reg("32_b08d")
def _(r, kind, seed):
    i = r.choice(["ipos", "ineg"])
    return _sel_num(r, kind, seed, [i, r.choice(["dpos", "dneg"]), "n", "n"],
                    _isi, lambda x, y: x * y, "滿足 xy = k(k 為不為 0 的常數)",
                    "k 的值", "i")


# ---------- 進階 ----------
@reg("32_m01")
def _(r, kind, seed):
    while True:
        a = r.choice([1, 2, 3, -1, -2])
        b = nz(r, -6, 6)
        c = r.choice([1, 2, 3])
        K = r.choice([-3, -2, -1, 1, 2, 3])
        x0, y0 = nz(r, -5, 5), nz(r, -6, 6)
        V0 = a * x0 + b
        if V0 == 0:
            continue
        d = K * V0 - c * y0
        if d == 0:
            continue
        break
    U0 = K * V0
    left, V = lin(c, "y", d), lin(a, "x", b)
    eq = "%s=%s" % (left, lin(K * a, "x", K * b))
    stem = ("已知 (%s) 與 (%s) 成正比,且 x = %d 時 y = %d。"
            "請把 x、y 的關係式寫成「%s=(含 x 的式子)」,右邊需展開化簡。"
            % (left, V, x0, y0, left))
    steps = ["代入:%s = %d,%s = %d(皆不為 0)" % (V, V0, left, U0),
             "比例常數 = %d÷%d = %d" % (U0, V0, K),
             "%s = %d×(%s),展開得 %s" % (left, K, V, eq)]
    g = {"left_expr": left, "right_base_expr": V, "x0": x0, "y0": y0,
         "constant": K, "V0": V0, "U0": U0}
    return equation(kind, seed, stem, eq, g, steps, "x、y 的關係式")


@reg("32_m02")
def _(r, kind, seed):
    n1, t1 = r.randint(2, 8), r.randint(3, 12)
    n2 = r.randint(2, 12)
    while n2 == n1:
        n2 = r.randint(2, 12)
    t2 = F(n1 * t1, n2)
    stem = ("某項工作的總量固定,每位工人每天完成的工作量都相同。"
            "若 %d 位工人需 %d 天完成,則 %d 位工人需幾天完成?(可用分數或小數作答)"
            % (n1, t1, n2))
    steps = ["總工作量 = %d×%d = %d(人天)" % (n1, t1, n1 * t1),
             "天數 = %d÷%d = %s" % (n1 * t1, n2, fs(t2))]
    return numeric(kind, seed, stem, t2, {"n1": n1, "t1": t1, "n2": n2, "unit": "天"},
                   steps, "天數")


# ---------- 判斷題 ----------
@reg("ch3_c04")
def _(r, kind, seed):
    m, c = r.choice([1, 2, 3]), r.choice([1, 2, 3, 4])
    pts = [(x, m * x + c) for x in (1, 2, 3)]
    ptxt = "、".join("(%d, %d)" % p for p in pts)
    truth = r.random() < 0.5
    if truth:
        claim = "x 增加時 y 也增加,這樣並不足以判斷 y 與 x 成正比"
    else:
        claim = "因為 x 增加時 y 也增加,所以 y 與 x 一定成正比"
    stem = "x、y 的對應值為 %s,x 增加時 y 也增加。判斷:%s。" % (ptxt, claim)
    steps = ["y÷x:" + "、".join(fs(F(y, x)) for x, y in pts) + ",並不相等",
             "同時增加不代表 y÷x 為定值,不足以判斷成正比",
             "因此敘述%s" % ("正確" if truth else "錯誤")]
    return yesno(kind, seed, stem, truth, {"points": [list(p) for p in pts]}, steps)


@reg("ch3_c05")
def _(r, kind, seed):
    a, b, n = r.randint(2, 6), r.randint(2, 12), r.randint(2, 4)
    opts = [
        ("若 y 與 x 成反比,且 x = %d 時 y = %d,則 x = %d 時 y = %s。" % (a, b, a * n, fs(F(b, n))), True),
        ("若 y 與 x 成反比,且 x = %d 時 y = %d,則 x = %d 時 y = %d。" % (a, b, a * n, b * n), False),
        ("反比關係中,固定不變的是 x 與 y 的乘積(x、y 皆不為 0)。", True),
        ("反比關係中,固定不變的是 y 為 x 的幾倍(即 y÷x 為定值)。", False),
    ]
    s, truth = r.choice(opts)
    stem = "判斷:%s" % s
    steps = ["反比:xy = k 為定值", "x 變為 %d 倍時,y 變為 1/%d 倍" % (n, n),
             "因此敘述%s" % ("正確" if truth else "錯誤")]
    return yesno(kind, seed, stem, truth, {"statement": s, "a": a, "b": b, "n": n}, steps)


# ---------- 單選 ----------
@reg("ch3_u04")
def _(r, kind, seed):
    kn = -r.choice([2, 3, 4, 5])
    m = r.choice([12, 18, 24, 36])
    q = r.choice([F(1, 2), F(3, 2), F(2, 3), F(3, 4), F(5, 3)])
    a, b = r.choice([2, 3, 4, 5]), nz(r, -4, 4)
    T = [("若 %s,則 y 與 x 成正比,比例常數為 %d。" % (direct_eq(F(kn)), kn)),
         ("若 %s,則 y 與 x 成正比,比例常數 %s 不是整數也可以。" % (direct_eq(q), fs(q))),
         ("若 xy = %d(x、y 皆不為 0),則 y 與 x 成反比,不是成正比。" % m),
         "若 y 與 x 成正比,且 x、y 皆不為 0,則 y÷x 的值固定不變。"]
    Fz = ["只要 x 變大時 y 也變大,y 與 x 就一定成正比。",
          "若 %s,則 x 變大時 y 也變大。" % direct_eq(F(kn)),
          "若 xy = %d,則 y 與 x 成正比。" % m,
          "因為 %s 的比例常數 %s 不是整數,所以 y 與 x 不成正比。" % (direct_eq(q), fs(q)),
          "y = %s 是成正比的關係。" % lin(a, "x", b),
          "成正比的比例常數一定是正數。"]
    t = r.choice(T)
    opts = [t] + r.sample(Fz, 3)
    r.shuffle(opts)
    lab = "ABCD"
    ans = lab[opts.index(t)]
    choices = [{"label": lab[i], "text": o} for i, o in enumerate(opts)]
    steps = ["逐項檢查:成正比是 y÷x 為定值(比例常數可為負數或分數),成反比是 xy 為定值",
             "只有「%s」正確" % t]
    return pack(kind, seed, "下列敘述何者正確?", "single_choice", ans,
                {"true_statement": t}, steps, choices=choices)


def _pm(v):
    return ("+%d" % v) if v > 0 else str(v)


@reg("ch3_u05")
def _(r, kind, seed):
    a1, b1 = nz(r, -6, 6), nz(r, -6, 6)
    a2, b2 = nz(r, -6, 6), nz(r, -6, 6)
    a, b = nz(r, -6, 6), nz(r, -6, 6)
    mm = nz(r, -3, 3)
    p = a * mm
    cancel = r.random() < 0.5
    q = b * mm if cancel else b * mm + r.choice([-3, -2, -1, 1, 2, 3])
    cancels = (b * p == a * q)  # 實際檢驗:(y+q)=(b/a)(x+p) 的常數項是否消去
    c3 = 0 if cancels else 2
    s1 = "x:(%d) = y:(%d)" % (a1, b1)
    s2 = "x:(%d) = (%d):y" % (a2, b2)
    s3 = "(x%s):(%d) = (y%s):(%d)" % (_pm(p), a, _pm(q), b)
    N = ["成正比", "成反比", "不成正比也不成反比"]
    correct = (0, 1, c3)
    other3 = 2 if c3 == 0 else 0
    pool = [(0, 1, other3), (1, 0, c3), (0, 2, c3), (2, 1, c3), (1, 1, c3), (0, 0, other3)]
    pool = [t for t in pool if t != correct]
    ds = r.sample(pool, 3)
    opts = [correct] + ds
    r.shuffle(opts)
    lab = "ABCD"
    ans = lab[opts.index(correct)]
    choices = [{"label": lab[i], "text": "①%s;②%s;③%s" % (N[t[0]], N[t[1]], N[t[2]])}
               for i, t in enumerate(opts)]
    stem = ("設 x、y 為變數,各式中出現的 %d、%d、%d、%d、%d、%d 皆為非零常數所構成的比。"
            "判斷下列三個比例式中 y 與 x 的關係:\n① %s\n② %s\n③ %s\n請選出正確的分類組合。"
            % (a1, b1, a2, b2, a, b, s1, s2, s3))
    steps = ["① y = (%s)x,y÷x 為定值,成正比" % fs(F(b1, a1)),
             "② xy = %d 為定值,成反比" % (a2 * b2),
             "③ y = (%s)x + (%s):常數項%s" % (fs(F(b, a)), fs(F(b * p, a) - q),
                                              "消去為 0,成正比" if cancels else "不為 0,不成正比也不成反比")]
    g = {"s1": s1, "s2": s2, "s3": s3, "a": a, "b": b, "p": p, "q": q,
         "intercept": fs(F(b * p, a) - q), "cancels": cancels, "classes": list(correct)}
    return pack(kind, seed, stem, "single_choice", ans, g, steps, choices=choices)


# ---------- 帶號數的關係式 ----------
@reg("ch3_k03a")
def _(r, kind, seed):
    x0 = F(nz(r, -9, 9))
    y0 = F(nz(r, -12, 12), r.choice([1, 2, 3]))
    k = y0 / x0
    stem = "已知 y 與 x 成正比,且 x = %s 時 y = %s。請寫出 y 與 x 的關係式。" % (fs(x0), fs(y0))
    steps = ["k = y÷x = (%s)÷(%s) = %s" % (fs(y0), fs(x0), fs(k)), "關係式為 %s" % direct_eq(k)]
    return equation(kind, seed, stem, direct_eq(k),
                    {"x0": fs(x0), "y0": fs(y0), "k": fs(k)}, steps)


@reg("ch3_k03b")
def _(r, kind, seed):
    x0 = F(nz(r, -9, 9), r.choice([1, 2, 3]))
    y0 = F(nz(r, -9, 9), r.choice([1, 2, 3, 4]))
    k = x0 * y0
    stem = "已知 y 與 x 成反比,且 x = %s 時 y = %s。請寫出 y 與 x 的關係式。" % (fs(x0), fs(y0))
    steps = ["k = xy = (%s)×(%s) = %s" % (fs(x0), fs(y0), fs(k)), "關係式為 %s" % inverse_eq(k)]
    return equation(kind, seed, stem, inverse_eq(k),
                    {"x0": fs(x0), "y0": fs(y0), "k": fs(k)}, steps)


# ---------- 速率與時間 ----------
@reg("ch3_k07")
def _(r, kind, seed):
    v = r.choice([30, 40, 45, 50, 60, 72, 80])
    if r.random() < 0.5:
        t = r.choice([2, 3, 4, 5])
        candidates=[m for m in range(30,361,15) if 20<=F(v*t*60,m)<=120 and m!=60*t]
        m=r.choice(candidates)
        D = F(v * t)
        ans = D * 60 / m
        stem = ("某段路程固定。以時速 %d 公里行駛需 %d 小時;若要在 %d 分鐘內到達,"
                "時速需為多少公里?" % (v, t, m))
        steps = ["路程 = %d×%d = %d 公里" % (v, t, v * t),
                 "%d 分鐘 = %s 小時" % (m, fs(F(m, 60))),
                 "時速 = %d÷%s = %s 公里/小時" % (v * t, fs(F(m, 60)), fs(ans))]
        g = {"speed": v, "time_hours": t, "new_time_minutes": m, "distance": fs(D)}
    else:
        tm = r.choice([30, 45, 90, 120, 150])
        candidates=[F(k,4) for k in range(1,17) if F(20)<=F(v*tm,60)/F(k,4)<=120 and F(k,4)!=F(tm,60)]
        h=r.choice(candidates)
        D = F(v * tm, 60)
        ans = D / h
        stem = ("某段路程固定。以時速 %d 公里行駛需 %d 分鐘;若改成 %s 小時到達,"
                "時速需為多少公里?" % (v, tm, disp(h)))
        steps = ["%d 分鐘 = %s 小時" % (tm, fs(F(tm, 60))),
                 "路程 = %d×%s = %s 公里" % (v, fs(F(tm, 60)), fs(D)),
                 "時速 = %s÷%s = %s 公里/小時" % (fs(D), fs(h), fs(ans))]
        g = {"speed": v, "time_minutes": tm, "new_time_hours": fs(h), "distance": fs(D)}
    return numeric(kind, seed, stem, ans, g, steps, "時速(公里/小時)")


@reg("ch3_l01")
def _(r, kind, seed):
    v = r.randint(0, 2)
    S = r.choice([30, 40, 45, 60, 90, 120])
    if v == 0:
        H = r.choice([1, 2, 3, 4, 6])
        real = F(H * 3600)
        txt = "真實經過 %d 小時" % H
        clip, ctxt = F(S), "%d 秒" % S
    elif v == 1:
        M = r.choice([20, 30, 45, 90, 150])
        real = F(M * 60)
        txt = "真實經過 %d 分鐘" % M
        clip, ctxt = F(S), "%d 秒" % S
    else:
        H = r.choice([1, 2, 3])
        cm = r.choice([1, 2, 3, 4, 5])
        real = F(H * 3600)
        txt = "真實經過 %d 小時" % H
        clip, ctxt = F(cm * 60), "%d 分鐘" % cm
    ans = real / clip
    stem = ("縮時攝影把%s的變化濃縮成 %s 的影片播放。影片每播放 1 秒,"
            "相當於真實經過幾秒?" % (txt, ctxt))
    steps = ["真實時間 = %s 秒" % fs(real), "影片長度 = %s 秒" % fs(clip),
             "%s÷%s = %s(真實秒/影片秒)" % (fs(real), fs(clip), fs(ans))]
    return numeric(kind, seed, stem, ans,
                   {"real_seconds": fs(real), "clip_seconds": fs(clip)}, steps,
                   "每播放 1 秒對應的真實秒數")


@reg("ch3_l02")
def _(r, kind, seed):
    T = r.choice([1, 2, 3, 4, 5])
    C = r.choice([30, 40, 45, 60, 72, 90, 120, 180])
    K = F(3600 * T, C)
    stem = ("某次縮時攝影,真實拍攝共經過 %d 小時,剪成長度 %d 秒的影片。"
            "設每隔 x 秒拍攝一張照片,影片每秒播放 y 張照片(照片總數不變)。\n"
            "(1) 請寫出 x 與 y 的關係式。\n(2) x 與 y 成正比還是成反比?" % (T, C))
    steps = ["照片總數 = %d×3600÷x" % T, "照片總數也等於 %d×y" % C,
             "%d×3600÷x = %d×y,所以 xy = %s,即 %s" % (T, C, fs(K), inverse_eq(K)),
             "xy 為定值,成反比"]
    fields = [{"key": "part_1", "label": "(1) x、y 的關係式", "mode": "proportion_equation"},
              {"key": "part_2", "label": "(2) 關係類型", "mode": "select",
               "choices": [{"label": "成正比", "value": "direct"},
                           {"label": "成反比", "value": "inverse"}]}]
    return pack(kind, seed, stem, "multi_field",
                {"part_1": inverse_eq(K), "part_2": "inverse"},
                {"real_hours": T, "clip_seconds": C, "product": fs(K)}, steps, fields=fields)
