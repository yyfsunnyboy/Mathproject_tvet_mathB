# -*- coding: utf-8 -*-
"""國二下 3-2 尺規作圖：8 個原創變題候選生成器（獨立 QA 用）。

只用 Python 標準函式庫。不含任何教材原文、版面或圖片；題目與圖都是原創。

介面：
    generate(kind, seed) -> dict，鍵為
        kind, seed, stem, answer_mode, answer, givens, reference_steps,
        fields(None), choices(None 或 [{label, text}]), diagram(None 或 {format, width, height, alt, svg})
    grade(item, response) -> bool   參考判分

answer_mode：
    number         answer 為精確分數字串（"9/2"、"7"）
    expression     answer 為最簡根式字串（"sqrt(13)"、"2*sqrt(5)"、"1+sqrt(13)"）
    single_choice  answer 為 "A"/"B"/"C"/"D"

選擇題的每個選項在 givens["options"] 都附上結構化參數，
測試可以用獨立的幾何模擬判斷每個作法是否有效，不必相信生成器。
"""
from fractions import Fraction
import math
import random
import re

KINDS = (
    "32_b01a", "32_b01b", "32_b02", "32_b03",
    "32_b04", "32_m01", "32_m02a", "32_m02b",
)

LABELS = ("A", "B", "C", "D")


# ---------------------------------------------------------------- 共用
def fstr(q):
    q = Fraction(q)
    if q.denominator == 1:
        return str(q.numerator)
    return f"{q.numerator}/{q.denominator}"


def _deg(x):
    """角度字串：整數不帶小數，22.5 照寫。"""
    x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    return str(float(x))


def _rng(kind, seed):
    return random.Random(f"wb_2down_32|{kind}|{seed}")


def _item(kind, seed, stem, mode, answer, givens, steps, choices=None, diagram=None):
    return {
        "kind": kind,
        "seed": seed,
        "stem": stem,
        "answer_mode": mode,
        "answer": answer,
        "givens": givens,
        "reference_steps": steps,
        "fields": None,
        "choices": choices,
        "diagram": diagram,
    }


def _choices_from(options_in_order):
    """options_in_order: [(text, params, is_correct)]，已洗牌。"""
    choices, opts, answer = [], {}, None
    for lab, (text, params, ok) in zip(LABELS, options_in_order):
        choices.append({"label": lab, "text": text})
        opts[lab] = params
        if ok:
            answer = lab
    return choices, opts, answer


# ---------------------------------------------------------------- SVG（只用 line/circle/path/polygon/text）
FONT = 36
SMALL = 30
INK = "#111111"
BLUE = "#1f5fbf"
GREY = "#777777"


def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _svg(w, h, parts, alt):
    w, h = int(w), int(h)
    if w > 1200 or h > 1000:
        raise ValueError("viewBox too large")
    body = "".join(parts)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
           f'width="{w}" height="{h}" font-family="sans-serif">{body}</svg>')
    return {"format": "svg", "width": w, "height": h, "alt": alt, "svg": svg}


def _text(x, y, s, size=FONT, anchor="middle", color=INK):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" '
            f'text-anchor="{anchor}" fill="{color}">{_esc(s)}</text>')


def _line(x1, y1, x2, y2, width=4, color=INK, dash=""):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{color}" stroke-width="{width}"{d}/>')


def _dot(x, y, r=7, color=INK):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}"/>'


def _arc(cx, cy, r, a0, a1, color=BLUE, width=3, dash=""):
    """以數學方向（y 向上、逆時針為正）的角度 a0→a1 畫圓弧。"""
    x0 = cx + r * math.cos(math.radians(a0))
    y0 = cy - r * math.sin(math.radians(a0))
    x1 = cx + r * math.cos(math.radians(a1))
    y1 = cy - r * math.sin(math.radians(a1))
    large = 1 if abs(a1 - a0) > 180 else 0
    sweep = 0 if a1 > a0 else 1
    d = f' stroke-dasharray="{dash}"' if dash else ""
    return (f'<path d="M {x0:.1f} {y0:.1f} A {r:.1f} {r:.1f} 0 {large} {sweep} {x1:.1f} {y1:.1f}" '
            f'fill="none" stroke="{color}" stroke-width="{width}"{d}/>')


def _polygon(pts):
    p = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
    return f'<polygon points="{p}" fill="none" stroke="{INK}" stroke-width="4"/>'


def _ray(x, y, ang, length, width=4, color=INK):
    return _line(x, y, x + length * math.cos(math.radians(ang)),
                 y - length * math.sin(math.radians(ang)), width, color)


# ---------------------------------------------------------------- 32_b01a / 32_b01b
_B01_NAMES = (("D", "E", "F"), ("P", "Q", "R"), ("K", "L", "M"), ("X", "Y", "Z"))


def _b01_scene(seed):
    rng = random.Random(f"wb_2down_32|32_b01|{seed}")
    names = rng.choice(_B01_NAMES)
    X, Y, Z = names
    labels = (X + Y, Y + Z, Z + X)
    while True:
        den = rng.choice((1, 1, 2))
        s = [Fraction(rng.randint(3 * den, 12 * den), den) for _ in range(3)]
        # 留 1 單位以上的餘量，避免幾乎壓扁的三角形
        if not all(s[i] <= s[(i + 1) % 3] + s[(i + 2) % 3] - 1 for i in range(3)):
            continue
        k = rng.randrange(3)
        target = sum(s) - 2 * s[k]
        if target in s:
            continue
        break
    plus = [labels[i] for i in range(3) if i != k]
    rng.shuffle(plus)
    return {"names": names, "labels": labels, "sides": s, "k": k,
            "plus": plus, "minus": labels[k], "target": target, "rng": rng}


def _sides_text(sc):
    return "、".join(f"{lab} = {fstr(v)}" for lab, v in zip(sc["labels"], sc["sides"]))


def _triangle_svg(sc):
    X, Y, Z = sc["names"]
    XY, YZ, ZX = (float(v) for v in sc["sides"])
    ax = (XY ** 2 - ZX ** 2 + YZ ** 2) / (2 * YZ)
    ay = math.sqrt(max(XY ** 2 - ax ** 2, 0.0))
    raw = {X: (ax, ay), Y: (0.0, 0.0), Z: (YZ, 0.0)}
    minx = min(p[0] for p in raw.values())
    maxx = max(p[0] for p in raw.values())
    W, H, mg = 1000, 760, 130
    sc_ = min((W - 2 * mg) / (maxx - minx), (H - 2 * mg) / ay)
    ox = (W - (maxx - minx) * sc_) / 2

    def tr(p):
        return (ox + (p[0] - minx) * sc_, H - mg - p[1] * sc_)

    pts = {n: tr(p) for n, p in raw.items()}
    gx = sum(p[0] for p in pts.values()) / 3
    gy = sum(p[1] for p in pts.values()) / 3
    parts = [_polygon([pts[X], pts[Y], pts[Z]])]
    for n, (x, y) in pts.items():
        dx, dy = x - gx, y - gy
        d = math.hypot(dx, dy) or 1
        parts.append(_dot(x, y))
        parts.append(_text(x + dx / d * 50, y + dy / d * 50 + 12, n))
    for lab, v in zip(sc["labels"], sc["sides"]):
        (x1, y1), (x2, y2) = pts[lab[0]], pts[lab[1]]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        dx, dy = mx - gx, my - gy
        d = math.hypot(dx, dy) or 1
        parts.append(_text(mx + dx / d * 58, my + dy / d * 58 + 12, fstr(v), size=SMALL, color=BLUE))
    return _svg(W, H, parts, f"三角形 {X}{Y}{Z}，三邊長依比例畫出並標示長度")


def _gen_b01a(seed):
    sc = _b01_scene(seed)
    X, Y, Z = sc["names"]
    p1, p2 = sc["plus"]
    m = sc["minus"]
    val = dict(zip(sc["labels"], sc["sides"]))
    stem = (f"△{X}{Y}{Z} 中，{_sides_text(sc)}。用圓規和直尺作一線段 UV，"
            f"使 UV = {p1} + {p2} − {m}。UV 的長度是多少？")
    steps = [
        f"在一條射線上從 U 起，用圓規截取 {p1}，再接著截取 {p2}。",
        f"從終點往回截取 {m}，終點記為 V。",
        f"UV = {fstr(val[p1])} + {fstr(val[p2])} − {fstr(val[m])} = {fstr(sc['target'])}。",
        "三角形任兩邊和大於第三邊，所以 UV 一定是正的。",
    ]
    givens = {"vertices": list(sc["names"]),
              "sides": {lab: fstr(v) for lab, v in val.items()},
              "plus": [p1, p2], "minus": [m]}
    return _item("32_b01a", seed, stem, "number", fstr(sc["target"]), givens, steps,
                 diagram=_triangle_svg(sc))


def _gen_b01b(seed):
    sc = _b01_scene(seed)
    rng = random.Random(f"wb_2down_32|32_b01b|{seed}")
    X, Y, Z = sc["names"]
    p1, p2 = sc["plus"]
    m = sc["minus"]
    s, k, T = sc["sides"], sc["k"], sc["target"]
    pool = [sum(s) - 2 * s[j] for j in range(3) if j != k] + [sum(s), T + 1]
    if T - 1 > 0:
        pool.append(T - 1)
    cand = []
    for v in pool:
        if v > 0 and v != T and v not in cand:
            cand.append(v)
    rng.shuffle(cand)
    vals = [T] + cand[:2]
    rng.shuffle(vals)
    opts_in = [(f"線段 {lab}（長 {fstr(v)}）", {"length": fstr(v)}, v == T)
               for lab, v in zip(LABELS, vals)]
    choices, opts, ans = _choices_from(opts_in)
    choices = choices[:3]
    stem = (f"△{X}{Y}{Z} 中，{_sides_text(sc)}。用尺規作線段 UV，使 UV = {p1} + {p2} − {m}。"
            f"下圖三條線段 A、B、C 中，哪一條和 UV 等長？")
    # 圖：三條線段依實際比例
    W, H = 1100, 520
    mx = max(vals)
    unit = 820 / float(mx)
    parts = []
    for i, (lab, v) in enumerate(zip(LABELS, vals)):
        y = 110 + i * 150
        x0 = 170
        x1 = x0 + float(v) * unit
        parts.append(_text(80, y + 12, lab))
        parts.append(_line(x0, y, x1, y, width=10))
        parts.append(_line(x0, y - 18, x0, y + 18, width=4))
        parts.append(_line(x1, y - 18, x1, y + 18, width=4))
        parts.append(_text((x0 + x1) / 2, y - 30, fstr(v), size=SMALL, color=BLUE))
    diagram = _svg(W, H, parts, "三條候選線段 A、B、C，依實際比例畫出並標示長度")
    steps = [f"UV = {fstr(dict(zip(sc['labels'], s))[p1])} + {fstr(dict(zip(sc['labels'], s))[p2])} − "
             f"{fstr(dict(zip(sc['labels'], s))[m])} = {fstr(T)}。",
             f"長 {fstr(T)} 的是線段 {ans}。"]
    givens = {"vertices": list(sc["names"]),
              "sides": {lab: fstr(v) for lab, v in zip(sc["labels"], s)},
              "plus": [p1, p2], "minus": [m], "options": opts}
    return _item("32_b01b", seed, stem, "single_choice", ans, givens, steps,
                 choices=choices, diagram=diagram)


# ---------------------------------------------------------------- 32_b02 複製兩角相加
def _b02_text(p):
    if p["tool"] == "protractor":
        return ("用量角器分別量出 ∠1、∠2 的度數再相加，"
                "然後用量角器以 OX 為一邊畫出這個度數的角 ∠XOZ。")
    side = "外側（射線 OX 的另一邊）" if p["side"] == "outside" else "內側（與射線 OX 同一邊）"
    if p["radius"] == "same":
        how = ("每次複製都先以原角頂點為圓心畫弧，再以 O 為圓心、用同一個半徑畫弧，"
               "接著用圓規量取原角弧上兩交點的距離，移到新弧上")
    else:
        how = ("每次複製都先以原角頂點為圓心、用較小的半徑畫弧，再以 O 為圓心、"
               "改用兩倍的半徑畫弧，接著用圓規量取原角弧上兩交點的距離，移到新弧上")
    return (f"先以 O 為頂點、OX 為一邊複製 ∠1，得射線 OY；再以 O 為頂點、OY 為一邊，"
            f"在 ∠XOY 的{side}複製 ∠2，得射線 OZ。{how}。則 ∠XOZ 就是所求。")


def _angle_glyph(cx, cy, ang, label, rlen=230):
    return [_ray(cx, cy, 0, rlen), _ray(cx, cy, ang, rlen), _dot(cx, cy),
            _arc(cx, cy, 60, 0, ang),
            _text(cx + 95 * math.cos(math.radians(ang / 2)) + 10,
                  cy - 95 * math.sin(math.radians(ang / 2)) + 12, label, size=SMALL, color=BLUE)]


def _gen_b02(seed):
    rng = _rng("32_b02", seed)
    while True:
        a = 5 * rng.randint(4, 20)
        b = 5 * rng.randint(4, 20)
        if a != b and a + b < 180:
            break
    raw = [
        ({"tool": "compass", "side": "outside", "radius": "same"}, True),
        ({"tool": "compass", "side": "inside", "radius": "same"}, False),
        ({"tool": "compass", "side": "outside", "radius": "double"}, False),
        ({"tool": "protractor"}, False),
    ]
    rng.shuffle(raw)
    choices, opts, ans = _choices_from([(_b02_text(p), p, ok) for p, ok in raw])
    stem = (f"已知 ∠1 = {a}°、∠2 = {b}°，射線 OX 如下圖。只用圓規和直尺，"
            f"要作出 ∠XOZ = ∠1 + ∠2。下列哪一個作法正確？")
    W, H = 1200, 470
    parts = []
    parts += _angle_glyph(60, 360, a, "∠1")
    parts += _angle_glyph(430, 360, b, "∠2")
    parts += [_ray(820, 360, 0, 330), _dot(820, 360),
              _text(805, 410, "O"), _text(1140, 410, "X")]
    diagram = _svg(W, H, parts, "已知的 ∠1、∠2 和射線 OX")
    steps = ["複製角時，原角和新角上畫弧要用同一個半徑，弦長才會相等，角才相等。",
             "第二個角要畫在第一個角的外側，兩角才會相加；畫在內側會變成相減。",
             "只能用圓規和直尺，不能用量角器。",
             f"所以正確的是 {ans}，作出的 ∠XOZ = {a}° + {b}° = {a + b}°。"]
    givens = {"angle1": a, "angle2": b, "options": opts}
    return _item("32_b02", seed, stem, "single_choice", ans, givens, steps,
                 choices=choices, diagram=diagram)


# ---------------------------------------------------------------- 32_b03 中垂線取半段
def _gen_b03(seed):
    rng = _rng("32_b03", seed)
    den = rng.choice((1, 1, 2))
    L = Fraction(rng.randint(2 * den, 12 * den), den)
    n = rng.randint(1, 3)
    sign = rng.choice((1, -1)) if n >= 2 else 1
    mode = "forward"  # source assesses constructing length from given EF, not inverse
    total = n * L + sign * L / 2
    act = "再接著往前截取 EM 長" if sign > 0 else "再從 Q 往回截取 EM 長"
    recipe = (f"作 EF 的中垂線，交 EF 於 M。在射線 PX 上，從 P 起用圓規連續截取 {n} 次 EF 長到 Q，"
              f"{act}，得到 R。")
    if mode == "forward":
        stem = f"已知線段 EF 長 {fstr(L)}。{recipe}PR 的長度是多少？"
        answer = fstr(total)
    else:
        stem = f"有一線段 EF。{recipe}若 PR = {fstr(total)}，EF 的長度是多少？"
        answer = fstr(L)
    W, H = 1100, 520
    parts = [
        _line(250, 170, 850, 170, width=6),
        _dot(250, 170), _dot(850, 170), _dot(550, 170, r=6, color=BLUE),
        _line(550, 40, 550, 300, width=3, color=BLUE, dash="12 10"),
        _arc(250, 170, 380, -38, 38, color=GREY, width=2),
        _arc(850, 170, 380, 142, 218, color=GREY, width=2),
        _text(250, 230, "E"), _text(850, 230, "F"), _text(585, 222, "M", color=BLUE),
        _text(550, 130 - 0, ("EF = " + fstr(L)) if mode == "forward" else "EF = ?", size=SMALL),
        _line(120, 430, 1060, 430, width=4), _dot(120, 430),
        _text(120, 490, "P"), _text(1060, 490, "X"),
    ]
    diagram = _svg(W, H, parts, "線段 EF、它的中垂線與中點 M，以及射線 PX")
    k2 = 2 * n + sign  # PR = (k2/2)·EF
    steps = [f"中垂線把 EF 平分，EM = EF ÷ 2。",
             f"PR = {n}·EF {'+' if sign > 0 else '−'} EF/2 = ({k2}/2)·EF。"]
    steps.append(f"PR = ({k2}/2) × {fstr(L)} = {fstr(total)}。" if mode == "forward"
                 else f"EF = {fstr(total)} ÷ ({k2}/2) = {fstr(L)}。")
    givens = {"mode": mode, "n_full": n, "half_sign": sign,
              "EF": fstr(L) if mode == "forward" else None,
              "PR": fstr(total) if mode == "inverse" else None}
    return _item("32_b03", seed, stem, "number", answer, givens, steps, diagram=diagram)


# ---------------------------------------------------------------- 32_b04 角平分線兩次 → 四分之一
def _b04_text(p):
    if p.get("tool") == "protractor":
        return "用量角器量出 ∠XOY 的度數，除以 4 後，再用量角器以 OX 為一邊畫出這個角。"
    (u1, v1), (u2, v2) = p["bisect"]
    c1, c2 = p["claim"]
    return (f"① 作 ∠{u1}O{v1} 的角平分線 OM；② 作 ∠{u2}O{v2} 的角平分線 ON；"
            f"則 ∠{c1}O{c2} 就是 ∠XOY 的四分之一。")


def _gen_b04(seed):
    rng = _rng("32_b04", seed)
    theta = 4 * rng.randint(10, 40)
    if rng.random() < 0.5:
        correct = {"bisect": [["X", "Y"], ["X", "M"]], "claim": ["X", "N"]}
        pool = [
            {"bisect": [["X", "Y"], ["X", "M"]], "claim": ["N", "Y"]},
            {"bisect": [["X", "Y"], ["X", "Y"]], "claim": ["X", "N"]},
            {"bisect": [["X", "Y"], ["M", "Y"]], "claim": ["X", "N"]},
            {"tool": "protractor"},
        ]
    else:
        correct = {"bisect": [["X", "Y"], ["M", "Y"]], "claim": ["N", "Y"]}
        pool = [
            {"bisect": [["X", "Y"], ["M", "Y"]], "claim": ["X", "N"]},
            {"bisect": [["X", "Y"], ["X", "Y"]], "claim": ["N", "Y"]},
            {"bisect": [["X", "Y"], ["X", "M"]], "claim": ["N", "Y"]},
            {"tool": "protractor"},
        ]
    rng.shuffle(pool)
    raw = [(correct, True)] + [(p, False) for p in pool[:3]]
    rng.shuffle(raw)
    choices, opts, ans = _choices_from([(_b04_text(p), p, ok) for p, ok in raw])
    stem = (f"已知 ∠XOY = {theta}°。只用圓規和直尺，利用角平分線作出一個角，"
            f"使它等於 ∠XOY 的四分之一。下列哪一個作法正確？")
    W, H = 1000, 640
    cx, cy = 500, 560
    parts = [_ray(cx, cy, 0, 400), _ray(cx, cy, theta, 400), _dot(cx, cy),
             _arc(cx, cy, 80, 0, theta),
             _text(cx, cy + 60, "O"),
             _text(cx + 440, cy + 12, "X"),
             _text(cx + 440 * math.cos(math.radians(theta)),
                   cy - 440 * math.sin(math.radians(theta)) + 12, "Y"),
             _text(cx + 130 * math.cos(math.radians(theta / 2)),
                   cy - 130 * math.sin(math.radians(theta / 2)) + 12, f"{theta}°", size=SMALL, color=BLUE)]
    diagram = _svg(W, H, parts, f"∠XOY，度數 {theta}°")
    steps = ["第一次平分得到一半的角；第二次要平分「靠著要保留那一邊」的那一半，才會得到四分之一。",
             "所求的角要選對兩條射線，另一邊的角是四分之三。",
             f"所以 {ans} 正確，所求角 = {theta}° ÷ 4 = {_deg(Fraction(theta, 4))}°。"]
    givens = {"theta": theta, "options": opts}
    return _item("32_b04", seed, stem, "single_choice", ans, givens, steps,
                 choices=choices, diagram=diagram)


# ---------------------------------------------------------------- 32_m01 由垂線、正三角形與角平分線作特殊角
_M01_OPS_TEXT = {
    "perp": "以 O 為圓心畫弧交直線 PQ 於兩點，再分別以這兩點為圓心、相同且較大的半徑畫弧交於 R，連 OR",
    "equi": "以 O 為圓心、適當長為半徑畫弧交 OP 於 E，再以 E 為圓心、同一半徑畫弧，與前弧交於 S，連 OS",
}

_M01_RECIPES = {
    "45a": ([("perp",), ("bisect", "P", "R", "T")], ("P", "T")),
    "45b": ([("perp",), ("bisect", "R", "Q", "T")], ("T", "Q")),
    "135a": ([("perp",), ("bisect", "P", "R", "T")], ("T", "Q")),
    "135b": ([("perp",), ("bisect", "R", "Q", "T")], ("P", "T")),
    "30": ([("equi",), ("bisect", "P", "S", "T")], ("P", "T")),
    "150": ([("equi",), ("bisect", "P", "S", "T")], ("T", "Q")),
    "120": ([("equi",)], ("S", "Q")),
    "60": ([("equi",)], ("P", "S")),
    "90": ([("perp",)], ("P", "R")),
    "22.5": ([("perp",), ("bisect", "P", "R", "T"), ("bisect", "P", "T", "U")], ("P", "U")),
    "15": ([("equi",), ("bisect", "P", "S", "T"), ("bisect", "P", "T", "U")], ("P", "U")),
    "75": ([("perp",), ("equi",), ("bisect", "S", "R", "T")], ("P", "T")),
}
_M01_VALUE = {"45a": 45, "45b": 45, "135a": 135, "135b": 135, "30": 30, "150": 150,
              "120": 120, "60": 60, "90": 90, "22.5": Fraction(45, 2), "15": 15, "75": 75}


def _angle_name(a, b):
    return f"∠{a}O{b}"


def _m01_text(p):
    if p.get("tool") == "protractor":
        return f"用量角器在 O 點量出 {p['target']}°，畫出射線 OT，則 ∠POT 就是所求。"
    seg = []
    for op in p["ops"]:
        if op[0] in _M01_OPS_TEXT:
            seg.append(_M01_OPS_TEXT[op[0]])
        else:
            seg.append(f"作 {_angle_name(op[1], op[2])} 的角平分線 O{op[3]}")
    a, b = p["claim"]
    return "；".join(seg) + f"；則 {_angle_name(a, b)} 就是所求。"


def _gen_m01(seed):
    rng = _rng("32_m01", seed)
    target = rng.choice((45, 135, 30, 150))
    good = [k for k, v in _M01_VALUE.items() if v == target]
    bad = [k for k, v in _M01_VALUE.items() if v != target]
    ck = rng.choice(good)
    rng.shuffle(bad)
    use_prot = rng.random() < 0.5
    dk = bad[:2] if use_prot else bad[:3]

    def params(key):
        ops, claim = _M01_RECIPES[key]
        return {"tool": "compass", "ops": [list(o) for o in ops], "claim": list(claim)}

    raw = [(params(ck), True)] + [(params(k), False) for k in dk]
    if use_prot:
        raw.append(({"tool": "protractor", "target": target}, False))
    rng.shuffle(raw)
    choices, opts, ans = _choices_from([(_m01_text(p), p, ok) for p, ok in raw])
    stem = (f"O 是直線 PQ 上的一點（P 在右、Q 在左）。只用圓規和直尺，不可使用量角器，"
            f"要以 O 為頂點作出 {target}° 的角。下列哪一個作法正確？")
    W, H = 1200, 420
    parts = [_line(80, 300, 1120, 300, width=4), _dot(600, 300),
             _text(600, 360, "O"), _text(1110, 360, "P"), _text(90, 360, "Q")]
    diagram = _svg(W, H, parts, "直線 PQ 與其上的點 O")
    steps = ["作垂線 OR 得 ∠POR = 90°；以 OP 為邊作正三角形得 ∠POS = 60°。",
             "角平分線把角分成兩半；與直線 PQ 的另一側相鄰的角，要用 180° 減。",
             "量角器不能用。",
             f"所以 {ans} 正確。"]
    givens = {"target": target, "rays": {"P": 0, "Q": 180}, "options": opts}
    return _item("32_m01", seed, stem, "single_choice", ans, givens, steps,
                 choices=choices, diagram=diagram)


# ---------------------------------------------------------------- 32_m02a 在數線上作 √n 的工具步驟
_M02_PAIRS = [(a, b) for a in range(1, 5) for b in range(1, 5)
              if math.isqrt(a * a + b * b) ** 2 != a * a + b * b]


def _m02a_text(p):
    a, v = p["horiz"], p["vert"]
    if p["unit"] == "compass":
        s1 = f"用圓規量取數線上 0 到 1 的距離當單位長，從 O 向右連續截取 {a} 次得 D"
    else:
        s1 = f"用直尺上的 1 公分當單位長，從 O 向右量 {a} 公分得 D"
    at = p["perp_at"]
    if p["perp_tool"] == "bisector":
        s2 = (f"在 {at} 作數線的垂線（以 {at} 為圓心畫弧交數線於兩點，"
              f"再分別以這兩點為圓心、相同半徑畫弧交於一點，連線）")
    elif p["perp_tool"] == "eyeball":
        s2 = f"在 {at} 用直尺目測畫一條和數線垂直的線"
    else:
        s2 = f"在 {at} 用量角器量出 90° 畫垂線"
    s3 = f"在垂線上從 {at} 用圓規截取 {v} 個單位長得 E"
    c = p["connect"]
    s4 = f"連 {c}，以 O 為圓心、{c} 長為半徑畫弧，交數線正側於 P"
    return "；".join((s1, s2, s3, s4)) + "。"


def _gen_m02a(seed):
    rng = _rng("32_m02a", seed)
    a, b = rng.choice(_M02_PAIRS)
    n = a * a + b * b
    base = {"unit": "compass", "horiz": a, "perp_at": "D", "perp_tool": "bisector",
            "vert": b, "connect": "OE"}

    def mod(**kw):
        d = dict(base)
        d.update(kw)
        return d

    pool = [
        mod(perp_tool=rng.choice(("eyeball", "protractor"))),
        mod(vert=b + 1) if (b == 1 or rng.random() < 0.5) else mod(vert=b - 1),
        mod(connect="DE"),
        mod(perp_at="O"),
        mod(unit="cm"),
    ]
    rng.shuffle(pool)
    raw = [(base, True)] + [(p, False) for p in pool[:3]]
    rng.shuffle(raw)
    choices, opts, ans = _choices_from([(_m02a_text(p), p, ok) for p, ok in raw])
    stem = (f"數線上 O 表示 0。只用圓規和直尺，要利用直角三角形在數線正側作出表示 √{n} 的點 P。"
            f"下列哪一個作法正確？")
    W, H = 1200, 320
    u = 150
    x0 = 120
    parts = [_line(60, 200, 1150, 200, width=4)]
    for i in range(0, 7):
        x = x0 + i * u
        parts.append(_line(x, 185, x, 215, width=3))
        parts.append(_text(x, 265, str(i), size=SMALL))
    parts += [_dot(x0, 200), _text(x0, 160, "O")]
    diagram = _svg(W, H, parts, "數線，O 表示 0，單位長固定")
    steps = ["單位長要用圓規從數線上 0 到 1 量取，不能改用公分。",
             "垂線要用尺規作（以垂足為圓心畫弧，再作中垂線），不能目測或用量角器。",
             f"兩股長 {a}、{b}，斜邊² = {a}² + {b}² = {n}，斜邊才會是 √{n}；要連 O 到 E。",
             f"所以 {ans} 正確。"]
    givens = {"n": n, "options": opts}
    return _item("32_m02a", seed, stem, "single_choice", ans, givens, steps,
                 choices=choices, diagram=diagram)


# ---------------------------------------------------------------- 32_m02b 斜邊轉到數線求根式
def _simplify_sqrt(n):
    k = 1
    m = n
    p = 2
    while p * p <= m:
        while m % (p * p) == 0:
            m //= p * p
            k *= p
        p += 1
    return k, m


def _radical_str(c, k, m):
    r = "sqrt(%d)" % m if k == 1 else "%d*sqrt(%d)" % (k, m)
    return r if c == 0 else f"{c}+{r}"


def _gen_m02b(seed):
    rng = _rng("32_m02b", seed)
    while True:
        a = rng.randint(1, 6)
        b = rng.randint(1, 6)
        n = a * a + b * b
        if math.isqrt(n) ** 2 != n:
            break
    c = 0  # same given-to-sought construction: transfer from the origin
    k, m = _simplify_sqrt(n)
    ans = _radical_str(c, k, m)
    kname = "O" if c == 0 else "K"
    where = "原點 O" if c == 0 else f"表示 {c} 的點 K"
    stem = (f"數線上，以{where} 為直角三角形的一個頂點：從 {kname} 向右在數線上取 {kname}D = {a}，"
            f"在 D 作數線的垂線並截取 DE = {b}，連 {kname}E。以 {kname} 為圓心、{kname}E 為半徑畫弧，"
            f"交數線於 {kname} 右側的點 P。P 表示的數是多少？請以最簡根式作答。")
    lo = c - 1
    hi = c + math.ceil(math.sqrt(n)) + 1
    W = 1150
    u = min(1040 / (hi - lo), 720 / (b + 0.6))
    H = int(min(1000, b * u + 260))
    yl = H - 130
    def X(t):
        return 55 + (t - lo) * u
    parts = [_line(30, yl, W - 20, yl, width=4)]
    for t in range(lo, hi + 1):
        parts.append(_line(X(t), yl - 14, X(t), yl + 14, width=3))
        parts.append(_text(X(t), yl + 58, str(t), size=SMALL))
    K = (X(c), yl)
    D = (X(c + a), yl)
    E = (X(c + a), yl - b * u)
    r = math.hypot(E[0] - K[0], E[1] - K[1])
    ang = math.degrees(math.atan2(K[1] - E[1], E[0] - K[0]))
    parts += [_polygon([K, D, E]),
              _line(D[0] - 22, yl, D[0] - 22, yl - 22, width=2),
              _line(D[0] - 22, yl - 22, D[0], yl - 22, width=2),
              _arc(K[0], K[1], r, ang, 0, color=BLUE, width=3, dash="12 10"),
              _dot(*K), _dot(*D), _dot(*E), _dot(K[0] + r, yl, color=BLUE),
              _text(K[0] - 26, yl - 22, kname), _text(D[0] + 30, yl - 18, "D"),
              _text(E[0] + 30, E[1] + 10, "E"), _text(K[0] + r + 8, yl - 26, "P", color=BLUE)]
    diagram = _svg(W, H, parts, "數線上的直角三角形與把斜邊轉到數線的圓弧，依比例畫出")
    steps = [f"{kname}E² = {a}² + {b}² = {n}，{kname}E = √{n}。"]
    if k > 1:
        steps.append(f"√{n} = √({k * k}×{m}) = {k}√{m}。")
    steps.append(f"P = {c} + {kname}E = {ans}。" if c else f"P = {ans}。")
    givens = {"start": c, "leg_on_line": a, "leg_perp": b,
              "coordinate": {"c": c, "k": k, "m": m}}
    return _item("32_m02b", seed, stem, "expression", ans, givens, steps, diagram=diagram)


# ---------------------------------------------------------------- 入口
_GEN = {
    "32_b01a": _gen_b01a, "32_b01b": _gen_b01b, "32_b02": _gen_b02, "32_b03": _gen_b03,
    "32_b04": _gen_b04, "32_m01": _gen_m01, "32_m02a": _gen_m02a, "32_m02b": _gen_m02b,
}


def generate(kind, seed):
    if kind not in _GEN:
        raise KeyError(kind)
    return _GEN[kind](int(seed))


# ---------------------------------------------------------------- 參考判分
_FW = str.maketrans("０１２３４５６７８９／．＋（）＊", "0123456789/.+()*")


def _norm(s):
    s = s.translate(_FW).replace("\u3000", " ")
    for ch in ("−", "–", "—", "﹣", "－"):
        s = s.replace(ch, "-")
    return s.strip()


def parse_number(s):
    """接受整數、小數、分數、帶分數（2 1/3）；拒絕 .5、5.、分母 0、負分母。"""
    if isinstance(s, bool):
        return None
    if isinstance(s, (int, Fraction)):
        return Fraction(s)
    if not isinstance(s, str):
        return None
    t = _norm(s)
    m = re.fullmatch(r"(-?)(\d+)\s+(\d+)/(\d+)", t)
    if m:
        w, nu, de = int(m.group(2)), int(m.group(3)), int(m.group(4))
        if de == 0 or not (0 < nu < de):
            return None
        v = w + Fraction(nu, de)
        return -v if m.group(1) else v
    m = re.fullmatch(r"(-?\d+)/(\d+)", t)
    if m:
        if int(m.group(2)) == 0:
            return None
        return Fraction(int(m.group(1)), int(m.group(2)))
    if re.fullmatch(r"-?\d+(\.\d+)?", t):
        return Fraction(t)
    return None


def _squarefree(m):
    p = 2
    while p * p <= m:
        if m % (p * p) == 0:
            return False
        p += 1
    return True


_TERM = r"(\d*)\*?sqrt(?:\((\d+)\)|(\d+))"


def parse_radical(s):
    """回傳 (c, k, m)，代表 c + k√m；只接受最簡根式（m 無平方因數、m>1）。"""
    if not isinstance(s, str):
        return None
    t = _norm(s).replace(" ", "").replace("√", "sqrt").replace("×", "*")
    m1 = re.fullmatch(r"(?:(\d+)\+)?" + _TERM, t)
    m2 = re.fullmatch(_TERM + r"\+(\d+)", t)
    if m1:
        c = int(m1.group(1)) if m1.group(1) else 0
        kk, ma, mb = m1.group(2), m1.group(3), m1.group(4)
    elif m2:
        kk, ma, mb = m2.group(1), m2.group(2), m2.group(3)
        c = int(m2.group(4))
    else:
        return None
    k = int(kk) if kk else 1
    mm = int(ma or mb)
    if k < 1 or mm <= 1 or not _squarefree(mm):
        return None
    return (c, k, mm)


def grade(item, response):
    mode = item["answer_mode"]
    if mode == "number":
        v = parse_number(response)
        return v is not None and v == Fraction(item["answer"])
    if mode == "expression":
        p = parse_radical(response)
        g = item["givens"]["coordinate"]
        return p == (g["c"], g["k"], g["m"])
    if mode == "single_choice":
        return isinstance(response, str) and _norm(response).upper() == item["answer"]
    return False


if __name__ == "__main__":
    for kd in KINDS:
        it = generate(kd, 1)
        print(kd, "|", it["stem"][:70], "| answer:", it["answer"])