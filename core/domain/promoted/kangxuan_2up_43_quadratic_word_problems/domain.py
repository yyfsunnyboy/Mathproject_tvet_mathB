"""Original Gencode V3 generators for 數學2上 4-3 應用問題 (stdlib only).

Every operation is built from an abstract template with freshly invented
scenarios.  All arithmetic is exact (int / Fraction).  Public API:
SCOPE, SKILLS, _sonnet_OPERATIONS, _sonnet_build, _sonnet_Generate, _sonnet_validate, _sonnet_adapt, grade,
_sonnet_anchor, _sonnet_skill_for, _sonnet_stage.
"""
import random
import re
import unicodedata
from fractions import Fraction
from math import gcd, isqrt

DOMAIN = "junior_high.kangxuan_2up_43_quadratic_word_problems"
SCOPE = ("junior_high", "數學2上", "4 一元二次方程式", "4-3 應用問題")
SKILLS = ("jh_數學2上_WordProblems",)
NO_SOLUTION = "無解"
_SKILL = SKILLS[0]


class _Reject(Exception):
    """Draw rejected; the builder redraws deterministically."""


def _fld(key, label, mode, unit=""):
    f = {"key": key, "label": label, "mode": mode, "unit": unit}
    if mode == "number":
        f["checker"] = "rational_checker"
        f["match"] = "numeric_equivalence"
    else:
        f["checker"] = "text_short_checker"
        f["match"] = "normalized_string"
    return f


def _red(a, b):
    g = gcd(a, b)
    return a // g, b // g


def _is_square(n):
    return n >= 0 and isqrt(n) ** 2 == n


# ---------------------------------------------------------------- SVG helpers
def _svg(body, w=340, h=240):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
            f'width="{w}" height="{h}" role="img" aria-label="長方形示意圖">'
            f'<rect x="0" y="0" width="{w}" height="{h}" fill="#ffffff"/>{body}</svg>')


def _txt(x, y, s, extra=""):
    return (f'<text x="{x}" y="{y}" font-size="14" font-family="sans-serif" '
            f'fill="#222222" {extra}>{s}</text>')


def _frame_svg(L, W, x, unit, lab_outer=True):
    s = min(240 / L, 150 / W)
    pw, ph = L * s, W * s
    x0, y0 = 60, 40
    ins = x * s
    body = (f'<rect x="{x0}" y="{y0}" width="{pw:.1f}" height="{ph:.1f}" fill="#f0c987" stroke="#222222" stroke-width="2"/>'
            f'<rect x="{x0 + ins:.1f}" y="{y0 + ins:.1f}" width="{pw - 2 * ins:.1f}" height="{ph - 2 * ins:.1f}" '
            f'fill="#bfe3b4" stroke="#222222" stroke-width="2"/>')
    body += _txt(x0, y0 - 12, f"長 {L} {unit}")
    body += _txt(14, y0 + ph / 2, f"寬 {W} {unit}", f'transform="rotate(-90 14 {y0 + ph / 2:.1f})" text-anchor="middle"')
    body += _txt(x0 + pw + 6, y0 + ins / 2 + 5, "邊框寬 x")
    body += (f'<line x1="{x0 + pw:.1f}" y1="{y0 + ins / 2:.1f}" x2="{x0 + pw - ins:.1f}" y2="{y0 + ins / 2:.1f}" '
             f'stroke="#aa0000" stroke-width="2"/>')
    return _svg(body)


def _walk_svg(L, W, x, unit):
    s = min(240 / L, 150 / W)
    pw, ph = L * s, W * s
    x0, y0 = 60, 40
    wx = x * s
    vx = x0 + pw * 0.35
    hy = y0 + ph * 0.45
    body = (f'<rect x="{x0}" y="{y0}" width="{pw:.1f}" height="{ph:.1f}" fill="#bfe3b4" stroke="#222222" stroke-width="2"/>'
            f'<rect x="{vx:.1f}" y="{y0}" width="{wx:.1f}" height="{ph:.1f}" fill="#d0d0d0" stroke="#222222"/>'
            f'<rect x="{x0}" y="{hy:.1f}" width="{pw:.1f}" height="{wx:.1f}" fill="#d0d0d0" stroke="#222222"/>')
    body += _txt(x0, y0 - 12, f"長 {L} {unit}")
    body += _txt(14, y0 + ph / 2, f"寬 {W} {unit}", f'transform="rotate(-90 14 {y0 + ph / 2:.1f})" text-anchor="middle"')
    body += _txt(vx + wx + 4, y0 + ph + 18, "走道寬 x")
    body += _txt(x0 + pw + 6, hy + wx / 2 + 5, "走道寬 x")
    return _svg(body, 360, 250)


# ------------------------------------------------------------------ generators
def _g1(r):
    box, thing, unit = r.choice([("籃子", "彈珠", "顆"), ("書架", "故事書", "本"), ("盒子", "彩色筆", "枝")])
    a = r.randint(3, 20)
    b = r.randint(a + 1, a + 15)
    S, P = a + b, a * b
    text = (f"小宇有兩個{box},每個{box}裡的{thing}數都是正整數,而且第一個{box}比第二個{box}裡的多。"
            f"兩個{box}合計有 {S} {unit}{thing},兩個{box}裡{thing}數的乘積是 {P}。"
            f"請問{thing}較多的那個{box}裡有幾{unit}{thing}?(請填數字,單位:{unit})")
    return dict(text=text, fields=[_fld("part_1", f"較多的{box}裡的{thing}數(單位:{unit})", "number", unit)],
                answer={"part_1": b}, params={"sum": S, "product": P})


def _g2(r):
    month, days = r.choice([("三月", 31), ("四月", 30), ("九月", 30), ("十二月", 31), ("二月", 28)])
    club = r.choice(["園藝社", "攝影社", "烘焙社"])
    g = r.randint(2, 9)
    d = r.randint(1, days - g)
    P = d * (d + g)
    text = (f"{club}在{month}(這個月共 {days} 天)辦了兩場活動,兩場都在{month}內。"
            f"第二場比第一場晚 {g} 天,兩場活動日期(幾號)的乘積是 {P}。"
            f"請問第二場活動是{month}幾號?(請填數字,單位:號)")
    return dict(text=text, fields=[_fld("part_1", "第二場活動的日期(單位:號)", "number", "號")],
                answer={"part_1": d + g}, params={"days": days, "gap": g, "product": P})


def _g3(r):
    item, unit = r.choice([("檸檬茶", "杯"), ("手工餅乾", "包"), ("彩繪帆布袋", "個")])
    b = r.randint(2, 6)
    p1 = r.randint(5, 20)
    p2 = p1 + r.randint(3, 15)
    cap = r.randint(p1, p2 - 1)
    a, R = b * (p1 + p2), b * p1 * p2
    text = (f"小攤販賣{item}。當每{unit}售價為 x 元(x 是整數)時,一天能賣出 ({a} − {b}x) {unit};"
            f"賣出的數量必須大於 0。一天的營業額(售價 × 賣出數量)是 {R} 元,"
            f"而且攤位規定每{unit}售價不得超過 {cap} 元。請問每{unit}售價是多少元?(單位:元)")
    return dict(text=text, fields=[_fld("part_1", f"每{unit}售價(單位:元)", "number", "元")],
                answer={"part_1": p1}, params={"a": a, "b": b, "revenue": R, "cap": cap})


def _g4(r):
    who, item, unit = r.choice([("小琪", "橡皮擦", "個"), ("阿哲", "貼紙組", "組"), ("小芸", "鉛筆", "枝")])
    k = r.randint(1, 6)
    p = r.randint(k + 2, 30)
    C = r.randint(1, 20)
    M = p * (p - k) + C
    text = (f"{who}買了好幾{unit}同一種{item}。購買的{unit}數(正整數)比每{unit}的單價(元數)少 {k}。"
            f"{who}付了 {M} 元,店員找回 {C} 元。請問每{unit}{item}的單價是多少元?(單位:元)")
    return dict(text=text, fields=[_fld("part_1", f"每{unit}單價(單位:元)", "number", "元")],
                answer={"part_1": p}, params={"k": k, "paid": M, "change": C})


def _g5(r):
    place, inner, border = r.choice([("休閒農場的長方形空地", "菜圃", "未種植的邊框"),
                                     ("學校的長方形中庭", "花壇", "留白的地磚邊框")])
    W = r.randint(8, 24)
    L = r.randint(W + 2, W + 16)
    x = r.randint(1, W // 2 - 1)
    A = (L - 2 * x) * (W - 2 * x)
    m, n = _red(L * W - A, A)
    if max(m, n) > 60:
        raise _Reject
    text = (f"{place}長 {L} 公尺、寬 {W} 公尺。在正中央規劃一塊長方形{inner},{inner}四周留下寬度完全相同的{border}。"
            f"{border}的面積與{inner}的面積之比是 {m} : {n},且{inner}的長與寬都必須大於 0 公尺。"
            f"請問:(1) {border}的寬度是幾公尺?(2) {inner}的面積是幾平方公尺?")
    return dict(text=text,
                fields=[_fld("part_1", f"(1) {border}寬度(單位:公尺)", "number", "公尺"),
                        _fld("part_2", f"(2) {inner}面積(單位:平方公尺)", "number", "平方公尺")],
                answer={"part_1": x, "part_2": A}, params={"L": L, "W": W, "m": m, "n": n},
                svg=_frame_svg(L, W, x, "公尺"))


def _g6(r):
    outer, inner, border = r.choice([("相框", "照片", "外框"), ("布告板", "海報", "木邊")])
    W = r.randint(20, 50)
    L = r.randint(W + 4, W + 30)
    x = r.randint(2, W // 2 - 2)
    A = (L - 2 * x) * (W - 2 * x)
    m, n = _red(A, L * W - A)
    if max(m, n) > 60:
        raise _Reject
    text = (f"一個長方形{outer}外圍長 {L} 公分、寬 {W} 公分,中間貼著長方形{inner},四周的{border}寬度都相同。"
            f"{inner}的面積與{border}的面積之比是 {m} : {n};{border}寬度與{inner}的長、寬都必須大於 0 公分。"
            f"請問:(1) {border}寬度是幾公分?(2) {inner}的周長是幾公分?")
    return dict(text=text,
                fields=[_fld("part_1", f"(1) {border}寬度(單位:公分)", "number", "公分"),
                        _fld("part_2", f"(2) {inner}周長(單位:公分)", "number", "公分")],
                answer={"part_1": x, "part_2": 2 * (L - 2 * x + W - 2 * x)},
                params={"L": L, "W": W, "m": m, "n": n}, svg=_frame_svg(L, W, x, "公分"))


def _g7(r):
    n = r.randint(8, 20)
    d = r.randint(2, 6)
    x0 = r.randint(1, 8)
    p = d * (n + 2 * x0)
    R = d * (n + x0) ** 2
    text = (f"旅行社的一日遊基本人數為 {n} 人,基本人數時每人收費 {p} 元。若報名人數超過 {n} 人,"
            f"每多 1 人,全部參加者(包含原本的 {n} 人)的每人收費都再減少 {d} 元,且每人收費必須大於 0 元。"
            f"最後旅行社總共收到 {R} 元。請問比基本人數多報名了幾人?(單位:人)")
    return dict(text=text, fields=[_fld("part_1", "多報名的人數(單位:人)", "number", "人")],
                answer={"part_1": x0}, params={"base": n, "fee": p, "d": d, "total": R})


def _g8(r):
    m0 = r.randint(8, 20)
    d = r.randint(2, 5)
    t0 = m0 + r.randint(2, 8)
    M0 = t0 + r.randint(1, t0 - 1)
    p = d * (2 * t0 - m0)
    R = d * t0 * t0
    text = (f"音樂會每筆訂單至少買 {m0} 張、最多買 {M0} 張票。買 {m0} 張時每張 {p} 元;"
            f"每多買 1 張,所有票的每張單價都再減少 {d} 元。小組一次買票共付 {R} 元。"
            f"請問他們買了幾張票?(單位:張)")
    return dict(text=text, fields=[_fld("part_1", "購買張數(單位:張)", "number", "張")],
                answer={"part_1": t0}, params={"min": m0, "max": M0, "price": p, "d": d, "total": R})


def _g9(r):
    item, unit = r.choice([("筆記本", "本"), ("帆布袋", "個"), ("便當盒", "個")])
    k = r.randint(2, 6)
    e = r.randint(1, 4)
    rr = r.randint(1, 8)
    T = r.randint(200, 2000)
    disc = (k * e - rr) ** 2 + 4 * k * (e * rr + T)
    if _is_square(disc):
        raise _Reject
    text = (f"社團原本打算買 n {unit}{item}(n 是正整數)。原本每{unit}的單價(元數)是原計畫{unit}數 n 的 {k} 倍。"
            f"後來多買 {e} {unit},每{unit}單價比原本便宜 {rr} 元(單價仍大於 0),新的總價剛好是 {T} 元。"
            f"請問原本打算買幾{unit}?如果沒有符合條件的正整數,請填「無解」。")
    return dict(text=text, fields=[_fld("part_1", "原計畫數量(若沒有正整數答案請填「無解」)", "no_solution")],
                answer={"part_1": NO_SOLUTION}, params={"k": k, "extra": e, "cut": rr, "total": T})


def _g10(r):
    item = r.choice(["餅乾", "電池", "橡皮筋"])
    d = r.randint(1, 6)
    rr = r.randint(1, 5)
    T = r.randint(60, 900)
    disc = (d - rr) ** 2 + 4 * (rr * d + T)
    if _is_square(disc):
        raise _Reject
    text = (f"倉庫裡有 n 包{item}(n 是正整數),每包裡的{item}數量都一樣,且每包的個數比包數 n 多 {d}。"
            f"賣掉 {rr} 整包之後,剩下的{item}共 {T} 個。請問原本有幾包?"
            f"如果沒有符合條件的正整數包數,請填「無解」。")
    return dict(text=text, fields=[_fld("part_1", "原本的包數(若沒有正整數答案請填「無解」)", "no_solution")],
                answer={"part_1": NO_SOLUTION}, params={"more": d, "sold": rr, "left": T})


def _g11(r):
    who = r.choice(["小潔", "阿凱", "小宇"])
    parent = r.choice(["爸爸", "媽媽"])
    a = r.randint(5, 16)
    k = r.randint(2, 8)
    m = r.randint(2, 5)
    if (a * (a + k)) % m:
        raise _Reject
    P = a * (a + k) // m - k
    if P - a < 20 or P > 58:
        raise _Reject
    text = (f"{who}現在的年齡(歲)乘以{who} {k} 年後的年齡,等於{who}的{parent} {k} 年後年齡的 {m} 倍。"
            f"{parent}現在 {P} 歲,{who}的年齡是正整數。請問{who}現在幾歲?(單位:歲)")
    return dict(text=text, fields=[_fld("part_1", f"{who}現在的年齡(單位:歲)", "number", "歲")],
                answer={"part_1": a}, params={"years": k, "multiple": m, "parent_age": P})


def _g12(r):
    pairs = [(m_, n_) for m_ in range(2, 9) for n_ in range(1, m_) if gcd(m_, n_) == 1 and (m_ - n_) % 2]
    m_, n_ = r.choice(pairs)
    s = r.randint(1, 3)
    legs = sorted([s * (m_ * m_ - n_ * n_), s * 2 * m_ * n_])
    c = s * (m_ * m_ + n_ * n_)
    x, q, p = legs[1], legs[1] - legs[0], c - legs[1]
    if q < 1 or p < 1:
        raise _Reject
    other = 2 * (p + q) - x
    if other - q > 0:
        raise _Reject
    text = (f"一個三邊長都相等的三角形鐵框,每邊長 x 公分。把其中一邊加長 {p} 公分、另一邊縮短 {q} 公分,"
            f"第三邊維持原長,新的三邊圍成直角三角形,且加長後的邊是斜邊;縮短後的邊長必須大於 0 公分。"
            f"請問原本每邊長幾公分?(單位:公分)")
    return dict(text=text, fields=[_fld("part_1", "原本每邊長(單位:公分)", "number", "公分")],
                answer={"part_1": x}, params={"longer": p, "shorter": q})


def _g13(r):
    item = r.choice(["馬克杯", "筆記本", "果醬罐"])
    n = r.randint(5, 15)
    rr = r.randint(1, n - 2)
    c = r.randint(1, n - 1)
    rest = n * n - rr * n - c
    if rest < 1:
        raise _Reject
    text = (f"倉庫的{item}裝成若干箱,箱數與每箱的個數相同(都是 n,n 是正整數)。"
            f"賣掉 {rr} 整箱後,又零售了 {c} 個,剩下 {rest} 個。請問原本一共有幾個{item}?(單位:個)")
    return dict(text=text, fields=[_fld("part_1", f"原本{item}的總數(單位:個)", "number", "個")],
                answer={"part_1": n * n}, params={"boxes_sold": rr, "loose_sold": c, "left": rest})


def _g14(r):
    W = r.randint(12, 30)
    L = r.randint(W + 2, W + 20)
    x = r.randint(1, W // 3)
    A = (L - x) * (W - x)
    text = (f"長方形廣場長 {L} 公尺、寬 {W} 公尺。廣場上有一條橫向走道與一條縱向走道,兩條走道寬度相同(都是 x 公尺),"
            f"各自貫穿整個廣場(相交處只算一次)。剩下四塊草地的面積合計 {A} 平方公尺。"
            f"走道寬度必須大於 0 且小於廣場的短邊。請問走道寬度是幾公尺?(單位:公尺)")
    return dict(text=text, fields=[_fld("part_1", "走道寬度(單位:公尺)", "number", "公尺")],
                answer={"part_1": x}, params={"L": L, "W": W, "grass": A}, svg=_walk_svg(L, W, x, "公尺"))


def _g15(r):
    item, unit = r.choice([("運動毛巾", "條"), ("陶瓷杯", "個"), ("紀念徽章", "枚")])
    d = r.randint(2, 6)
    m0 = r.randint(10, 30)
    t1 = m0 + r.randint(2, 8)
    t2 = t1 + r.randint(3, 12)
    M0 = r.randint(t1, t2 - 1)
    p = d * (t1 + t2 - m0)
    R = d * t1 * t2
    text = (f"批發商規定{item}每次最少訂 {m0} {unit}、最多訂 {M0} {unit}。訂 {m0} {unit}時每{unit} {p} 元;"
            f"每多訂 1 {unit},所有{item}的每{unit}單價都再減少 {d} 元。店家這次訂購共付 {R} 元。"
            f"請問訂了幾{unit}?(單位:{unit})")
    return dict(text=text, fields=[_fld("part_1", f"訂購數量(單位:{unit})", "number", unit)],
                answer={"part_1": t1}, params={"min": m0, "max": M0, "price": p, "d": d, "total": R})


def _poly(a, b, c):
    ax = "x²" if a == 1 else f"{a}x²"
    bx = "x" if b == 1 else f"{b}x"
    return f"{ax} + {bx} + {c}"


def _g16(r):
    a = r.randint(1, 3)
    u = r.randint(-6, 6)
    s = r.randint(2, 12)
    b = s + u
    if b < 1:
        raise _Reject
    w = -(-u * u // (4 * a)) + r.randint(1, 10)
    if 4 * a * w <= u * u:
        raise _Reject
    t = r.randint(5, 30)
    c = t + w
    place = r.choice(["電競館", "攀岩場", "桌遊店"])
    text = (f"{place}有兩種計費方案,x 是使用的小時數(x 是正實數)。方案甲的費用是 ({_poly(a, b, c)}) 元,"
            f"方案乙的費用是 ({s}x + {t}) 元。請問有沒有使用時數 x 讓兩種方案費用相同?"
            f"如果沒有任何實數 x 符合,請填「無解」。")
    return dict(text=text, fields=[_fld("part_1", "兩方案費用相同的時數(若不存在請填「無解」)", "no_solution")],
                answer={"part_1": NO_SOLUTION}, params={"a": a, "b": b, "c": c, "s": s, "t": t})


_GENS = [_g1, _g2, _g3, _g4, _g5, _g6, _g7, _g8, _g9, _g10, _g11, _g12, _g13, _g14, _g15, _g16]
_KINDS = ["textbook_example", "in_class_practice"] * 5 + ["section_assessment"] * 6
_ANCHORS = [
    "junior_high_math_jh_2_up_4-3_example_001_001", "junior_high_math_jh_2_up_4-3_in_class_practice_001_002",
    "junior_high_math_jh_2_up_4-3_example_002_003", "junior_high_math_jh_2_up_4-3_in_class_practice_002_004",
    "junior_high_math_jh_2_up_4-3_example_003_005", "junior_high_math_jh_2_up_4-3_in_class_practice_003_006",
    "junior_high_math_jh_2_up_4-3_example_004_007", "junior_high_math_jh_2_up_4-3_in_class_practice_004_008",
    "junior_high_math_jh_2_up_4-3_example_005_009", "junior_high_math_jh_2_up_4-3_in_class_practice_005_010",
    "junior_high_math_jh_2_up_4-3_exercise_001_011", "junior_high_math_jh_2_up_4-3_exercise_002_012",
    "junior_high_math_jh_2_up_4-3_exercise_003_013", "junior_high_math_jh_2_up_4-3_exercise_004_014",
    "junior_high_math_jh_2_up_4-3_exercise_005_015", "junior_high_math_jh_2_up_4-3_exercise_006_016",
]
_sonnet_OPERATIONS = {}
for _i, _gen in enumerate(_GENS, 1):
    _sonnet_OPERATIONS[f"junior_kx_2up_43_src{_i:02d}"] = {
        "order": _i, "skill_id": _SKILL, "source_anchor_id": _ANCHORS[_i - 1],
        "source_kind": _KINDS[_i - 1],
        "stage": "basic" if _i in (1, 3, 5, 7, 9) else ("advanced" if _i <= 10 else "assessment"),
        "assessment_position": (_i - 10) if _i > 10 else None, "gen": _gen,
    }
_BY_ORDER = {v["order"]: k for k, v in _sonnet_OPERATIONS.items()}


# ------------------------------------------------------------------- public API
def _resolve(domain_operation):
    if isinstance(domain_operation, int) and not isinstance(domain_operation, bool):
        if domain_operation in _BY_ORDER:
            return _BY_ORDER[domain_operation]
        raise ValueError(f"unknown order {domain_operation}")
    if not isinstance(domain_operation, str):
        raise ValueError("operation must be a string")
    op = re.split(r"[:/|]", domain_operation)[-1].strip()
    if op not in _sonnet_OPERATIONS:
        raise ValueError(f"unknown operation {domain_operation!r}")
    return op


def _sonnet_anchor(op):
    return _sonnet_OPERATIONS[_resolve(op)]["source_anchor_id"]


def _sonnet_skill_for(op):
    return _sonnet_OPERATIONS[_resolve(op)]["skill_id"]


def _sonnet_stage(op):
    return _sonnet_OPERATIONS[_resolve(op)]["stage"]


def _tokens(s):
    return set(re.findall(r"\d+(?:\.\d+)?", s))


def _sonnet_build(seed, domain_operation):
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an int")
    op = _resolve(domain_operation)
    spec = _sonnet_OPERATIONS[op]
    rng = random.Random(f"{DOMAIN}|{op}|{seed}")
    for _ in range(2000):
        try:
            g = spec["gen"](rng)
        except _Reject:
            continue
        visible = _tokens(g["text"] + (g.get("svg") or ""))
        if any(str(v) in visible for v in g["answer"].values() if isinstance(v, int)):
            continue  # answer value must not already be printed in the stem/figure
        answer = {k: (str(v) if isinstance(v, int) else v) for k, v in g["answer"].items()}
        return {
            "domain": DOMAIN, "operation": op, "domain_operation": op, "order": spec["order"],
            "seed": seed, "skill_id": spec["skill_id"], "source_anchor_id": spec["source_anchor_id"],
            "source_kind": spec["source_kind"], "stage": spec["stage"],
            "assessment_position": spec["assessment_position"], "grading": "objective",
            "question_text": g["text"], "question": g["text"], "figure_svg": g.get("svg"),
            "fields": g["fields"], "answer": answer, "correct_answer": dict(answer),
            "params": g["params"],
        }
    raise RuntimeError(f"could not _sonnet_build {op} for seed {seed}")


def _sonnet_Generate(order, seed):
    return _sonnet_build(seed, _resolve(order))


def _sonnet_validate(envelope):
    """Exact rebuild check; returns True or raises ValueError."""
    try:
        rebuilt = _sonnet_build(envelope["seed"], envelope["operation"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError(f"cannot rebuild envelope: {exc}")
    if rebuilt != envelope:
        raise ValueError("envelope does not match exact rebuild")
    return True


def _sonnet_adapt(envelope, seed, domain_operation=None):
    """Re-seed within the SAME operation only."""
    _sonnet_validate(envelope)
    op = envelope["operation"]
    if domain_operation is not None and _resolve(domain_operation) != op:
        raise ValueError("_sonnet_adapt is restricted to the same operation")
    return _sonnet_build(seed, op)


def _parse_number(s):
    s = unicodedata.normalize("NFKC", str(s)).strip().replace(" ", "")
    if not re.fullmatch(r"-?\d+(\.\d+)?(/-?\d+(\.\d+)?)?", s):
        return None
    try:
        if "/" in s:
            a, b = s.split("/")
            return Fraction(a) / Fraction(b)
        return Fraction(s)
    except ZeroDivisionError:
        return None


def grade(envelope, responses):
    """Return {part_key: bool}; numbers by exact value, 無解 by normalized string."""
    out = {}
    for f in envelope["fields"]:
        key, expected = f["key"], envelope["correct_answer"][f["key"]]
        got = responses.get(key)
        if got is None:
            out[key] = False
        elif f["mode"] == "number":
            v = _parse_number(got)
            out[key] = v is not None and v == Fraction(expected)
        else:
            out[key] = unicodedata.normalize("NFKC", str(got)).strip().replace(" ", "") == expected
    return out


# Scope-correct replacements: source asks for outer length and width,
# not the reverse problem of finding uniform border when dimensions supplied.
def _frame_dimensions(r,inner_ratio=False):
    W=r.randint(10,35);gap=r.randint(2,12);L=W+gap;x=r.randint(1,min(5,(W-1)//2))
    A=(L-2*x)*(W-2*x)
    m,n=_red(A,L*W-A) if inner_ratio else _red(L*W-A,A)
    if max(m,n)>90:raise _Reject
    area_label="內部種植區與周圍步道" if inner_ratio else "周圍步道與中央種植區"
    text=f"一塊長方形場地的寬比長少 {gap} 公尺。四周內側留出等寬 {x} 公尺的步道，中央為長方形種植區。{area_label}的面積比為 {m}:{n}。場地的長、寬各是多少公尺？"
    # Schematic, not a scale drawing that labels the unknown answer.
    svg=_svg('<rect x="60" y="35" width="225" height="155" fill="#f0c987" stroke="#222" stroke-width="2"/><rect x="84" y="59" width="177" height="107" fill="#bfe3b4" stroke="#222" stroke-width="2"/>'+_txt(160,25,"長 x 公尺")+_txt(75,207,f"寬比長少 {gap} 公尺")+_txt(75,225,f"步道寬 {x} 公尺"))
    return dict(text=text,fields=[_fld("part_1","長（公尺）","number","公尺"),_fld("part_2","寬（公尺）","number","公尺")],answer={"part_1":L,"part_2":W},params={"W":W,"L":L,"gap":gap,"border":x,"m":m,"n":n,"inner_ratio":inner_ratio},svg=svg)
def _correct_g5(r):return _frame_dimensions(r,False)
def _correct_g6(r):return _frame_dimensions(r,True)
def _correct_g7(r):
    q=_g7(r);q["text"]=q["text"].replace("比基本人數多報名了幾人","總共有幾人報名")
    q["fields"]=[_fld("part_1","總報名人數（人）","number","人")]
    q["answer"]["part_1"]+=q["params"]["base"]
    return q
_sonnet_OPERATIONS["junior_kx_2up_43_src05"]["gen"]=_correct_g5
_sonnet_OPERATIONS["junior_kx_2up_43_src06"]["gen"]=_correct_g6
_sonnet_OPERATIONS["junior_kx_2up_43_src07"]["gen"]=_correct_g7


import json
DOMAIN_KEY=DOMAIN
_RAW_GENERATE=_sonnet_Generate
_RAW_OP_LIST=list(_sonnet_OPERATIONS)
def _HOST_REFERENCE(q):
    p=q["params"];n=q["order"];a=q["answer"]
    if n==1:line=f"設較多的數為 x，另一數為 {p['sum']}-x，所以 x({p['sum']}-x)={p['product']}。"
    elif n==2:line=f"設較晚的日期為 x，較早的是 x-{p['gap']}，列式 x(x-{p['gap']})={p['product']}，日期須在1至{p['days']}日內。"
    elif n==3:line=f"設售價為 x，數量為 {p['a']}-{p['b']}x，列式 x({p['a']}-{p['b']}x)={p['revenue']}，並檢查上限與數量為正。"
    elif n==4:line=f"實付金額為 {p['paid']}-{p['change']}，設單價為 x，列式 x(x-{p['k']})={p['paid']-p['change']}。"
    elif n in (5,6):
        g,b,m,k=p['gap'],p['border'],p['m'],p['n']
        line=f"設長為 x，寬為 x-{g}；原面積 x(x-{g})，內部面積 (x-{2*b})(x-{g+2*b})，外部面積為兩者之差。依題示面積比 {m}:{k} 建立方程式，捨去使內部長寬非正的根。"
    elif n==7:line=f"設增加 x 人，列式 ({p['base']}+x)({p['fee']}-{p['d']}x)={p['total']}，取可行根後加回基本人數。"
    elif n in (8,15):line=f"設購買 x 件，每件價格 {p['price']}-{p['d']}(x-{p['min']})，列式 x[{p['price']}-{p['d']}(x-{p['min']})]={p['total']}；只取 {p['min']} 至 {p['max']} 的整數根。"
    elif n==9:line=f"設原本計畫 n 本，列式 (n+{p['extra']})({p['k']}n-{p['cut']})={p['total']}，必須為正整數且單價為正。"
    elif n==10:line=f"設原本 n 包，剩餘 (n-{p['sold']}) 包，每包 n+{p['more']} 個，列式 (n-{p['sold']})(n+{p['more']})={p['left']}，檢查 n 為有效正整數。"
    elif n==11:line=f"設現在年齡為 x，列式 x(x+{p['years']})={p['multiple']}({p['parent_age']}+{p['years']})。"
    elif n==12:line=f"斜邊是 x+{p['longer']}，兩股 x 與 x-{p['shorter']}，畢氏定理列式 (x+{p['longer']})²=x²+(x-{p['shorter']})²，捨去使邊長非正的根。"
    elif n==13:line=f"設原本箱數與每箱數量都是 n，列式 n²-{p['boxes_sold']}n-{p['loose_sold']}={p['left']}，最後求 n²。"
    elif n==14:line=f"走道寬為 x，剩餘四塊合計面積 ({p['L']}-x)({p['W']}-x)={p['grass']}，只取 0<x<{min(p['L'],p['W'])}。"
    else:line=f"令兩方案費用相等：{p['a']}x²+{p['b']}x+{p['c']}={p['s']}x+{p['t']}，移項求判別式並檢查正實數解。"
    return [line,"解方程式後依題意檢查可行條件。"]+[f"{f['label']}：{a[f['key']]}" for f in q["fields"]]


# MathB host adapter: original candidate math, existing shared grading contract.
SCOPE=tuple(SCOPE);SKILLS=tuple(SKILLS)
OPERATIONS={op:n for n,op in enumerate(_RAW_OP_LIST,1)}
def mastery_for(order):
    if isinstance(order,int):return next(op for op,n in OPERATIONS.items() if n==order)
    if order in OPERATIONS:return order
    raise ValueError("unknown operation")

def anchor(order):return _RAW_GENERATE(OPERATIONS[mastery_for(order)],0)["source_anchor_id"]
def skill_for(order):return _RAW_GENERATE(OPERATIONS[mastery_for(order)],0)["skill_id"]
def stage(order):return _RAW_GENERATE(OPERATIONS[mastery_for(order)],0)["stage"]
FORMAL={}
for op,n in OPERATIONS.items():
    q=_RAW_GENERATE(n,0)
    FORMAL[op]=dict(order=n,operation=op,source_anchor_id=q["source_anchor_id"],skill_id=q["skill_id"],source_kind=q["source_kind"],stage=q["stage"],assessment_position=q["assessment_position"],grading=q["grading"])

def generate(order,seed):
    op=mastery_for(order);n=OPERATIONS[op];q=_RAW_GENERATE(n,seed);m=FORMAL[op]
    answer={k:str(v) for k,v in q["answer"].items()};parts=[]
    for i,origin in enumerate(q["fields"],1):
        mode=origin["mode"];p=dict(key=origin["key"],label=origin.get("label") or f"({i})",mode=mode)
        if mode=="number":p.update(checker="rational_checker",input_type="number",equivalence_type="numeric_equivalence")
        elif mode=="yes_no":p.update(checker="text_short_checker",input_type="select",equivalence_type="normalized_string",choices=["是","否"])
        elif mode=="root_set":p.update(checker="expression_checker",input_type="math_expression",equivalence_type="algebraic_equivalence",required_form="junior_quadratic_root_set")
        elif mode=="discriminant_class":
            # Single and mixed choice fields display explicit options, not a text box.
            p.update(checker="text_short_checker",input_type="select",equivalence_type="normalized_string",choices=["兩個相異的根","兩根相等","無解"])
        else:p.update(checker="text_short_checker",input_type="text",equivalence_type="normalized_string",required_form="junior_no_solution" if mode=="no_solution" else "")
        p["checker_key"]=p["checker"];parts.append(p)
    text=q["question_text"];ref=_HOST_REFERENCE(q)
    result=dict(question_text=text,question=text,answer=answer,correct_answer=dict(answer),answer_type="multi_part",presentation_mode="multiple_inputs",component_id=m["source_anchor_id"],problem_type_id=op,source_kind=m["stage"],stage=m["stage"],skill_id=m["skill_id"],domain_key=DOMAIN_KEY,source_order=n,assessment_position=m["assessment_position"],grading=m["grading"],variation_available=True,handwriting_allowed=True,reference_visibility="after_grade",reference_solution=ref.splitlines() if isinstance(ref,str) else list(ref),answer_contract=dict(answer_type="multi_part",checker="multi_part_answer_checker",parts=parts,grading=m["grading"],presentation_mode="multiple_inputs"),input_mapping={p["key"]:p["label"] for p in parts})
    if q.get("figure_svg"):
        from core.junior_generated_visual import data_url
        result["image_base64"]=data_url([{"svg":q["figure_svg"]}])
        result["visual_spec"]={"kind":"image","placement":"stem","handwriting_allowed":True}
    return result

def build(*,seed,domain_operation,constraints=None):
    if constraints:raise ValueError("unsupported constraints")
    if domain_operation not in OPERATIONS:raise ValueError("unknown operation")
    seed=random.SystemRandom().getrandbits(32) if seed is None else seed
    q=generate(domain_operation,seed)
    return dict(domain_operation=domain_operation,answer=q["answer"],givens=dict(seed=seed,source_anchor_id=anchor(domain_operation)))

def validate(envelope,**_):
    try:return isinstance(envelope,dict) and build(seed=envelope["givens"]["seed"],domain_operation=envelope["domain_operation"])==envelope
    except (KeyError,ValueError,TypeError,AttributeError):return False

def adapt(matrix,*,domain_operation,**_):
    if not isinstance(matrix,dict) or matrix.get("domain_operation")!=domain_operation or not validate(matrix):raise ValueError("wrong envelope")
    return generate(domain_operation,matrix["givens"]["seed"])

def reviewed_order(row):
    from core.junior_kangxuan_originals import entry_for_junior_reviewed_row
    if (row.source_curriculum,row.source_volume,row.source_chapter,row.source_section)!=SCOPE:return None
    try:
        source=json.loads(row.notes or "{}")["question_anchor"];order=source["source_order"]
        if source["publisher"]=="kangxuan" and source["anchor_id"]==anchor(order) and row.skill_id==skill_for(order) and entry_for_junior_reviewed_row(row):return order
    except (KeyError,ValueError,TypeError,StopIteration):return None
    return None

def resolve_catalog(rows):
    mapped={}
    for row in rows:
        n=reviewed_order(row)
        if n is None or n in mapped:return {}
        mapped[n]=row.id
    if set(mapped)!=set(OPERATIONS.values()):return {}
    return {anchor(n):dict(textbook_example_id=mapped[n],source_anchor_id=anchor(n),skill_id=skill_for(n),operation=mastery_for(n),mastery_type=mastery_for(n),stage=stage(n),worksheet_order=FORMAL[mastery_for(n)]["assessment_position"],graded=True) for n in sorted(mapped)}


from . import workbook_adapter as _workbook_adapter
WORKBOOK_OPERATIONS = dict(_workbook_adapter.BINDINGS)
_legacy_build, _legacy_validate, _legacy_adapt = build, validate, adapt
def build(seed,domain_operation,constraints=None):
    if domain_operation in WORKBOOK_OPERATIONS:return _workbook_adapter.build(seed=seed,domain_operation=domain_operation,constraints=constraints)
    return _legacy_build(seed=seed,domain_operation=domain_operation,constraints=constraints)
def validate(matrix):
    if matrix.get("domain_operation") in WORKBOOK_OPERATIONS:return _workbook_adapter.validate(matrix)
    return _legacy_validate(matrix)
def adapt(matrix,*,domain_operation,**kwargs):
    if domain_operation in WORKBOOK_OPERATIONS:return _workbook_adapter.adapt(matrix,domain_operation=domain_operation,**kwargs)
    return _legacy_adapt(matrix,domain_operation=domain_operation,**kwargs)
