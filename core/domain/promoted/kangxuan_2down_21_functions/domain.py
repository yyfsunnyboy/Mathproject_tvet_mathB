# -*- coding: utf-8 -*-
"""candidate_21: Kangxuan 2-down 2-1 functions, 38 operations (orders 3-40). Standard library only."""
from __future__ import annotations
import html, random, re, unicodedata, zlib
from fractions import Fraction
from math import ceil, floor, gcd

DOMAIN_KEY = "junior_kangxuan_2down_21_functions"
YES, NO = "是", "否"
SVG_W = 390
_SK = {"R": "jh_數學2下_RecognizingFunctions", "V": "jh_數學2下_FunctionValue", "G": "jh_數學2下_FunctionGraph"}
_RAW = [
 (3,"in_class_practice_003","R","advanced","nnnnnnyy"),(4,"in_class_practice_004","R","advanced","yy"),
 (5,"example_001","R","basic","y"),(6,"in_class_practice_005","R","advanced","y"),
 (7,"example_002","R","basic","nnnnny"),(8,"in_class_practice_006","R","advanced","y"),
 (9,"in_class_practice_007","R","advanced","CCCCy"),(10,"example_003","V","basic","nn"),
 (11,"in_class_practice_008","V","advanced","nnnn"),(12,"example_004","V","basic","n"),
 (13,"in_class_practice_009","V","advanced","n"),(14,"example_005","V","basic","e"),
 (15,"in_class_practice_010","V","advanced","e"),(16,"example_006","V","basic","yn"),
 (17,"in_class_practice_011","V","advanced","eyn"),(18,"example_007","G","basic","C"),
 (19,"in_class_practice_012","G","advanced","C"),(20,"example_008","G","basic","nnCnnC"),
 (21,"in_class_practice_013","G","advanced","nnCnnC"),(22,"example_009","G","basic","e"),
 (23,"in_class_practice_014","G","advanced","e"),(24,"example_010","G","basic","e"),
 (25,"in_class_practice_015","G","advanced","e"),(26,"example_011","G","basic","n"),
 (27,"in_class_practice_016","G","advanced","n"),(28,"example_012","G","basic","en"),
 (29,"in_class_practice_017","G","advanced","en"),(30,"in_class_practice_018","R","basic","y"),
 (31,"in_class_practice_019","R","basic","y"),(32,"in_class_practice_020","V","basic","y"),
 (33,"in_class_practice_021","G","basic","y"),(34,"in_class_practice_022","G","basic","y"),
 (35,"exercise_001","R","assessment","D"),(36,"exercise_002","V","assessment","ynn"),
 (37,"exercise_003","G","assessment","nnCnnC"),(38,"exercise_004","G","assessment","nn"),
 (39,"exercise_005","G","assessment","n"),(40,"exercise_006","G","assessment","yCyC"),
]
OPERATIONS = []
for _o, _m, _s, _st, _md in _RAW:
    _k = _m.rsplit("_", 1)[0]
    OPERATIONS.append({"order": _o, "operation": "junior_kx_2down_21_src%02d" % _o,
        "source_anchor_id": "junior_high_math_jh_2_down_2-1_%s_%03d" % (_m, _o),
        "source_kind_original": {"in_class_practice": "in_class_practice", "example": "textbook_example", "exercise": "textbook_exercise"}[_k],
        "skill_id": _SK[_s], "stage": _st, "assessment_position": (_o - 34) if _st == "assessment" else None, "modes": _md})
_BY_OP = {s["operation"]: s for s in OPERATIONS}
_BY_ORDER = {s["order"]: s for s in OPERATIONS}
_MODE = {"n": ("number", "rational_checker", "numeric_equivalence", "text", None),
 "e": ("expression", "expression_checker", "algebraic_equivalence", "text", None),
 "y": ("yes_no", "text_short_checker", "normalized_string", "select", ["是", "否"]),
 "C": ("A_B_C", "text_short_checker", "normalized_string", "select", ["A", "B", "C"]),
 "D": ("A_B_C_D", "text_short_checker", "normalized_string", "select", ["A", "B", "C", "D"])}

# ---------------------------------------------------------------- numbers / text
def _F(x): return x if isinstance(x, Fraction) else Fraction(x)
def fs(q):
    q = _F(q); return str(q.numerator) if q.denominator == 1 else "%d/%d" % (q.numerator, q.denominator)
def dec(q):
    q = _F(q)
    if q.denominator == 1: return str(q.numerator)
    for k in range(1, 9):
        if (q * 10 ** k).denominator == 1:
            n = int(q * 10 ** k); s = str(abs(n)).rjust(k + 1, "0")
            return ("-" if n < 0 else "") + s[:-k] + "." + s[-k:]
    return fs(q)
def tex(q):
    q = _F(q)
    return str(q.numerator) if q.denominator == 1 else ("-" if q < 0 else "") + "\\frac{%d}{%d}" % (abs(q.numerator), q.denominator)
def M(s): return "$" + s + "$"
def lin_tex(a, b, var="x"):
    a = _F(a); b = _F(b); s = ""
    if a != 0:
        s = var if a == 1 else "-" + var if a == -1 else ("%d%s" % (a.numerator, var) if a.denominator == 1 else tex(a) + var)
    if b != 0 or a == 0:
        s = tex(b) if s == "" else s + ("+" + tex(b) if b > 0 else tex(b))
    return s
def lin_plain(a, b):
    a = _F(a); b = _F(b); s = ""
    if a != 0:
        s = "x" if a == 1 else "-x" if a == -1 else ("%dx" % a.numerator if a.denominator == 1 else "(%d/%d)x" % (a.numerator, a.denominator))
    if b != 0 or a == 0:
        s = fs(b) if s == "" else s + ("+" + fs(b) if b > 0 else fs(b))
    return s
def pt(x, y): return "(%s, %s)" % (dec(x), dec(y))
def _pick(rng, t, f): return (t, YES) if rng.random() < 0.5 else (f, NO)
def _place(rng, correct, wrongs):
    o = [correct] + list(wrongs); rng.shuffle(o); return o, "ABCD"[o.index(correct)]
def _V(o):
    if isinstance(o, Fraction): return fs(o)
    if isinstance(o, dict): return {str(k): _V(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)): return [_V(v) for v in o]
    return o
def _prob(stem, labels, answers, solution, variant, svg=None, alt=None):
    return {"stem": stem, "labels": labels, "answers": [a if isinstance(a, str) else fs(a) for a in answers],
            "solution": solution, "variant": _V(variant), "svg": svg, "alt": alt}

# ---------------------------------------------------------------- grading
def _clean(t):
    s = unicodedata.normalize("NFKC", str(t))
    for ch in "−–—": s = s.replace(ch, "-")
    return re.sub(r"\s+", "", s).replace("$", "")
def _dec(s):
    return Fraction(s) if re.fullmatch(r"[+-]?(\d+(\.\d+)?|\.\d+)", s) else None
def _unp(s): return s[1:-1] if len(s) > 1 and s[0] == "(" and s[-1] == ")" else s
def parse_number(text):
    try:
        s = re.sub(r"\\[dt]?frac\{([^{}]*)\}\{([^{}]*)\}", r"(\1)/(\2)", _clean(text))
        if "/" in s:
            a, _, b = s.partition("/"); n, d = _dec(_unp(a)), _dec(_unp(b))
            return None if n is None or d is None or d == 0 else n / d
        return _dec(_unp(s))
    except Exception:
        return None
_TOK = re.compile(r"\d+(?:\.\d+)?|\.\d+|[xX]|[()+\-*/]")
def parse_linear(text):
    """Return (a, b) of a*x+b as Fractions, or None."""
    try:
        s = _clean(text).replace("×", "*").replace("÷", "/").replace("·", "*").replace("\\cdot", "*").replace("\\times", "*")
        s = re.sub(r"\\left|\\right", "", s)
        while True:
            t = re.sub(r"\\[dt]?frac\{([^{}]*)\}\{([^{}]*)\}", r"((\1)/(\2))", s)
            if t == s: break
            s = t
        s = s.replace("{", "(").replace("}", ")")
        s = re.sub(r"^(?:y|f\(x\))=", "", s, flags=re.I)
        tk = _TOK.findall(s)
        if not tk or "".join(tk) != s: return None
        out = []
        for t in tk:
            t = "x" if t in ("x", "X") else t
            if out:
                p = out[-1]
                if (p[0].isdigit() or p[0] == "." or p in ("x", ")")) and (t in ("x", "(") or (p == ")" and (t[0].isdigit() or t[0] == "."))):
                    out.append("*")
            out.append(t)
        pos = [0]
        pk = lambda: out[pos[0]] if pos[0] < len(out) else None
        def eat(): pos[0] += 1; return out[pos[0] - 1]
        def expr():
            a = term()
            while pk() in ("+", "-"):
                op = eat(); b = term()
                a = (a[0] + b[0], a[1] + b[1]) if op == "+" else (a[0] - b[0], a[1] - b[1])
            return a
        def term():
            a = unary()
            while pk() in ("*", "/"):
                op = eat(); b = unary()
                if op == "*":
                    if a[0] != 0 and b[0] != 0: raise ValueError
                    a = (a[0] * b[1] + a[1] * b[0], a[1] * b[1])
                else:
                    if b[0] != 0 or b[1] == 0: raise ValueError
                    a = (a[0] / b[1], a[1] / b[1])
            return a
        def unary():
            if pk() == "+": eat(); return unary()
            if pk() == "-": eat(); u = unary(); return (-u[0], -u[1])
            t = pk()
            if t is None: raise ValueError
            if t == "(":
                eat(); v = expr()
                if pk() != ")": raise ValueError
                eat(); return v
            if t == "x": eat(); return (Fraction(1), Fraction(0))
            if t[0].isdigit() or t[0] == ".": eat(); return (Fraction(0), Fraction(t))
            raise ValueError
        v = expr()
        return v if pos[0] == len(out) else None
    except Exception:
        return None
def _yn(t):
    return {"是": YES, "yes": YES, "y": YES, "true": YES, "對": YES, "否": NO, "no": NO, "n": NO, "false": NO, "錯": NO}.get(unicodedata.normalize("NFKC", str(t)).strip().lower())
def check_answer(code, response, expected):
    if response is None: return False
    if code == "n":
        a, b = parse_number(response), parse_number(expected); return a is not None and a == b
    if code == "e":
        a, b = parse_linear(response), parse_linear(expected); return a is not None and a == b
    if code == "y":
        a = _yn(response); return a is not None and a == expected
    return re.sub(r"[^A-Z]", "", unicodedata.normalize("NFKC", str(response)).upper()) == expected
def grade(payload, responses):
    cd = {"number": "n", "expression": "e", "yes_no": "y", "A_B_C": "C", "A_B_C_D": "D"}
    return {p["key"]: check_answer(cd[p["mode"]], responses.get(p["key"]), payload["answer"][p["key"]])
            for p in payload["answer_contract"]["parts"]}

# ---------------------------------------------------------------- svg
def _n(v):
    s = ("%.4f" % float(v)).rstrip("0").rstrip(".")
    return "0" if s == "-0" else s
def _t(x, y, s, size=11, anchor="middle", fill="#222222", bold=False):
    return '<text x="%s" y="%s" font-size="%d" font-family="sans-serif" text-anchor="%s" fill="%s"%s>%s</text>' % (
        _n(x), _n(y), size, anchor, fill, ' font-weight="bold"' if bold else "", html.escape(str(s), quote=False))
def _ln(x1, y1, x2, y2, st="#455a64", sw=1, dash=False):
    return '<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s"%s/>' % (_n(x1), _n(y1), _n(x2), _n(y2), st, sw, ' stroke-dasharray="4 3"' if dash else "")
def _poly(ps, st, sw=2):
    return '<polyline points="%s" fill="none" stroke="%s" stroke-width="%s"/>' % (" ".join("%s,%s" % (_n(x), _n(y)) for x, y in ps), st, sw)
def _circ(x, y, r=3.5, fill="#d32f2f"): return '<circle cx="%s" cy="%s" r="%s" fill="%s"/>' % (_n(x), _n(y), r, fill)
def _doc(items, h, label):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="100%%" role="img" aria-label="%s">'
            '<rect x="0" y="0" width="%d" height="%d" fill="#ffffff"/>%s</svg>') % (SVG_W, h, html.escape(label), SVG_W, h, "".join(items))
class _Plot:
    def __init__(s, x0, y0, w, h, x1, x2, y1, y2):
        s.x0, s.y0, s.w, s.h = x0, y0, w, h; s.xmin, s.xmax, s.ymin, s.ymax = map(_F, (x1, x2, y1, y2))
    def X(s, v): return s.x0 + float((_F(v) - s.xmin) / (s.xmax - s.xmin)) * s.w
    def Y(s, v): return s.y0 + s.h - float((_F(v) - s.ymin) / (s.ymax - s.ymin)) * s.h
    def meta(s):
        return {"x0": s.x0, "y0": s.y0, "w": s.w, "h": s.h, "xmin": fs(s.xmin), "xmax": fs(s.xmax), "ymin": fs(s.ymin), "ymax": fs(s.ymax)}
def _axes(it, P, xt, yt, xl, yl):
    zx, zy = P.xmin <= 0 <= P.xmax, P.ymin <= 0 <= P.ymax
    ax = P.X(0) if zx else P.X(P.xmin); ay = P.Y(0) if zy else P.Y(P.ymin)
    it.append('<rect x="%s" y="%s" width="%s" height="%s" fill="#fafafa" stroke="#b0bec5"/>' % (_n(P.x0), _n(P.y0), _n(P.w), _n(P.h)))
    for t in xt: it.append(_ln(P.X(t), P.y0, P.X(t), P.y0 + P.h, "#e3e8eb", 0.5))
    for t in yt: it.append(_ln(P.x0, P.Y(t), P.x0 + P.w, P.Y(t), "#e3e8eb", 0.5))
    it.append(_ln(P.x0, ay, P.x0 + P.w, ay, "#263238", 1.5)); it.append(_ln(ax, P.y0, ax, P.y0 + P.h, "#263238", 1.5))
    for t in xt: it.append(_ln(P.X(t), ay - 3, P.X(t), ay + 3, "#263238"))
    for t in yt: it.append(_ln(ax - 3, P.Y(t), ax + 3, P.Y(t), "#263238"))
    for t in xl: it.append(_t(P.X(t), ay + 14, dec(t), 10))
    for t in yl: it.append(_t(ax - 5, P.Y(t) + 4, dec(t), 10, "end"))
    if zx and zy: it.append(_t(ax - 5, ay + 14, "O", 10, "end"))
    return ax, ay
def _clip(m, b, x1, x2, y1, y2):
    m, b = _F(m), _F(b); lo, hi = _F(x1), _F(x2); y1, y2 = _F(y1), _F(y2)
    if m == 0: return ((lo, b), (hi, b)) if y1 <= b <= y2 else None
    xa, xb = (y1 - b) / m, (y2 - b) / m
    lo, hi = max(lo, min(xa, xb)), min(hi, max(xa, xb))
    return None if lo >= hi else ((lo, m * lo + b), (hi, m * hi + b))
def _panels(groups, kind, cfg):
    """groups: [{'title':..., 'options':[3 items]}]; kind 'line' or 'dots'. Returns (svg, meta)."""
    it, meta, y = [], [], 4
    ph = 118 if kind == "line" else cfg["ph"]
    for gi, g in enumerate(groups, 1):
        if g.get("title"): it.append(_t(10, y + 14, g["title"], 14, "start", "#111111", True)); y += 20
        for li, o in enumerate(g["options"]):
            L = "ABC"[li]
            P = _Plot(46, y + 8, 330, 96 if kind == "line" else ph - 28, *cfg["range"])
            it.append('<g id="opt-g%d-%s">' % (gi, L)); it.append(_t(16, y + 24, L, 15, "middle", "#111111", True))
            ax, ay = _axes(it, P, cfg["xt"], cfg["yt"], cfg["xl"], cfg["yl"])
            if kind == "line":
                seg = _clip(o[0], o[1], -5, 5, -4, 4); it.append(_poly([(P.X(a), P.Y(b)) for a, b in seg], "#1565c0"))
            else:
                for a, b in o: it.append(_circ(P.X(a), P.Y(b)))
            it.append(_t(P.x0 + P.w + 4, ay + 4, "x", 11, "start")); it.append(_t(ax + 7, P.y0 + 11, "y", 11, "start")); it.append("</g>")
            meta.append({"group": gi, "letter": L, "plot": P.meta()}); y += ph
    return _doc(it, y + 4, cfg["label"]), meta
_LINE_CFG = {"range": (-5, 5, -4, 4), "xt": list(range(-5, 6)), "yt": list(range(-4, 5)), "xl": [v for v in range(-5, 6) if v], "yl": [-4, -2, 2, 4], "label": "三個候選函數圖形"}
def _step(mx, n=6):
    for s in (1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000):
        if mx / s <= n: return s
    return 1000
def _ceil_to(v, s): return int(ceil(Fraction(v) / s)) * s
def _frame(xmax, ymax, xs, ys, xn, yn):
    P = _Plot(50, 28, 316, 188, 0, xmax, 0, ymax); it = []
    xt, yt = list(range(0, xmax + 1, xs)), list(range(0, ymax + 1, ys))
    _axes(it, P, xt, yt, [v for v in xt if v], [v for v in yt if v])
    it.append(_t(P.x0 + P.w, 252, xn, 12, "end")); it.append(_t(6, 16, yn, 12, "start"))
    return it, P
def _mark(it, P, x, y, text):
    X, Y = P.X(x), P.Y(y)
    it.append(_ln(X, Y, X, P.Y(0), "#90a4ae", 1, True)); it.append(_ln(P.X(0), Y, X, Y, "#90a4ae", 1, True)); it.append(_circ(X, Y))
    it.append(_t(X - 6, Y - 8, text, 11, "end", "#b71c1c") if X > P.x0 + P.w - 80 else _t(X + 6, Y - 8, text, 11, "start", "#b71c1c"))
def _seg(it, P, pts, color="#1565c0"): it.append(_poly([(P.X(a), P.Y(b)) for a, b in pts], color, 3))

# ---------------------------------------------------------------- generators
def g03(rng):
    T = rng.choice([48, 60, 72, 90, 96, 120, 144, 180]); xs = sorted(rng.sample([d for d in range(1, T + 1) if T % d == 0], 6)); ys = [T // d for d in xs]
    who, buy, u = rng.choice([("班費", "購買同款的筆記本", "本"), ("社團經費", "訂購同款的徽章", "枚"), ("活動預算", "購買同款的盆栽", "盆")])
    s7, a7 = _pick(rng, "對每一個單價 x，數量 y 都恰好只有一個值", "有些單價 x 會對應到兩個以上不同的數量 y")
    s8, a8 = _pick(rng, "y 是 x 的函數", "y 不是 x 的函數")
    stem = ("%s共 %d 元，全部用來%s，且恰好用完。設單價為 x 元、可購買的數量為 y %s（x、y 皆為正整數）。\n單價 x（元）：%s\n數量 y（%s）：？、？、？、？、？、？\n"
            "(7) 「%s」，這個敘述正確嗎？\n(8) 「%s」，這個敘述正確嗎？") % (who, T, buy, u, "、".join(map(str, xs)), u, s7, s8)
    return _prob(stem, ["(%d) x = %d 時，y =" % (i + 1, x) for i, x in enumerate(xs)] + ["(7) 判斷", "(8) 判斷"], ys + [a7, a8],
                 ["xy = %d，所以 y = %d ÷ x。" % (T, T), "每個 x 恰有一個 y，y 是 x 的函數。"], dict(T=T, xs=xs, ys=ys, asked_true=[a7 == YES, a8 == YES]))
def g04(rng):
    k1, k2 = rng.choice([2, 3, 4, 5, 6, 8]), rng.choice([12, 18, 20, 24, 36]); d = [rng.choice([0, 1]), rng.choice([0, 1])]
    st, an = [], []
    for i in (0, 1):
        s, a = _pick(rng, ["y 是 x 的函數", "x 是 y 的函數"][d[i]], ["y 不是 x 的函數", "x 不是 y 的函數"][d[i]]); st.append(s); an.append(a)
    stem = ("甲：每包餅乾有 %d 片，買 x 包共 y 片，即 %s（x 為正整數）。\n乙：面積為 %d 平方公分的長方形，長 x 公分、寬 y 公分，即 %s（x>0）。\n"
            "(1) 針對甲，「%s」，正確嗎？\n(2) 針對乙，「%s」，正確嗎？") % (k1, M("y=%dx" % k1), k2, M("y=\\frac{%d}{x}" % k2), st[0], st[1])
    return _prob(stem, ["(1) 判斷", "(2) 判斷"], an, ["正比例與反比例（x≠0）都使 x、y 互相唯一決定。"], dict(k1=k1, k2=k2, asked_true=[a == YES for a in an]))
def g05(rng):
    m = rng.choice([Fraction(9, 5), Fraction(5, 9), Fraction(5, 4), Fraction(3, 2), Fraction(7, 5), Fraction(4, 3), Fraction(8, 5)])
    c = rng.choice([32, -10, 12, 20, -15, 8, 5, 40, -7]); v = rng.choice([0, 1, 2, 2]); x0 = 0
    if v == 2:
        x0 = m.denominator * rng.choice([1, 2, 3, 4]); ya, yb = m * x0 + c, -m * x0 + c
        s, a = _pick(rng, "y 不是 x 的函數", "y 是 x 的函數")
        stem = "某換算表規定：輸入 x 後，輸出 y 可以是 %s，也可以是 %s，兩種結果都算正確。例如輸入 x=%d 時，輸出可以是 %s，也可以是 %s。\n「%s」，這個敘述正確嗎？" % (
            M("y=" + lin_tex(m, c)), M("y=" + lin_tex(-m, c)), x0, dec(ya), dec(yb), s)
    else:
        s, a = _pick(rng, ["y 是 x 的函數", "x 是 y 的函數"][v], ["y 不是 x 的函數", "x 不是 y 的函數"][v])
        stem = "某種自訂刻度的換算公式為 %s，x 為輸入值、y 為輸出值（皆可為任意實數）。\n「%s」，這個敘述正確嗎？" % (M("y=" + lin_tex(m, c)), s)
        if v == 1: stem = stem.replace("x 為輸入值、y 為輸出值", "x、y 為兩個刻度的讀數").replace("\n「", "\n（先以 y 為輸入、x 為輸出來看。）「")
    return _prob(stem, ["判斷"], [a], ["一次函數 y=mx+c（m≠0）互相唯一決定；兩種結果都算正確則不唯一。"], dict(m=m, c=c, v=v, x0=x0, asked_true=a == YES))
def g06(rng):
    N = rng.randint(12, 40); who, thing = rng.choice([("兩位志工", "箱物資"), ("兩位同學", "隻紙鶴"), ("兩位師傅", "個零件")]); d = rng.choice([0, 1])
    s, a = _pick(rng, ["y 是 x 的函數", "x 是 y 的函數"][d], ["y 不是 x 的函數", "x 不是 y 的函數"][d])
    stem = "%s合力恰好完成 %d %s，一人完成 x %s，另一人完成 y %s。\n「%s」，這個敘述正確嗎？" % (who, N, thing, thing[:1] if thing[0] != "箱" else "箱", thing[:1] if thing[0] != "箱" else "箱", s)
    return _prob(stem, ["判斷"], [a], ["x + y = %d，所以 y = %d − x。" % (N, N)], dict(N=N, asked_true=a == YES))
def g07(rng):
    P = rng.choice([99, 149, 199, 249, 299, 350]); xs = sorted(rng.sample(range(2, 61, 2), 5)); pl, w, u = rng.choice([("影音平台", "觀看時數", "小時"), ("線上圖書館", "借閱本數", "本"), ("健身房", "使用次數", "次")])
    s, a = _pick(rng, "y 是 x 的函數", "y 不是 x 的函數")
    stem = "某%s的訂閱方案：不論每月%s多少，每月費用皆固定為 %d 元。設%s為 x %s、當月費用為 y 元。\n%s x：%s\n費用 y（元）：？、？、？、？、？\n(6) 「%s」，這個敘述正確嗎？" % (pl, w, P, w, u, w, "、".join(map(str, xs)), s)
    return _prob(stem, ["(%d) x = %d 時，y =" % (i + 1, x) for i, x in enumerate(xs)] + ["(6) 判斷"], [P] * 5 + [a], ["費用固定，是常數函數。"], dict(P=P, xs=xs, asked_true=a == YES))
def g08(rng):
    P = rng.choice([30, 50, 80, 100, 120, 150]); t = rng.choice([("某停車場夜間包時停車，不論停幾小時，一律收費 %d 元", "停車時數 x（小時）", "停車費 y（元）"), ("某社區宅配服務，不論寄送幾件，運費一律 %d 元", "寄送件數 x（件）", "運費 y（元）"), ("某展覽入場後，不論停留多久，票價一律 %d 元", "停留時間 x（小時）", "票價 y（元）")])
    s, a = _pick(rng, "y 是 x 的函數", "y 不是 x 的函數")
    return _prob("%s。設%s、%s。\n「%s」，這個敘述正確嗎？" % (t[0] % P, t[1], t[2], s), ["判斷"], [a], ["y 恆為 %d，是常數函數。" % P], dict(P=P, asked_true=a == YES))
_PROD = "甲乙丙丁戊己庚"
def g09(rng):
    prices = sorted(rng.sample([30, 40, 45, 50, 60, 75, 80, 90, 120, 150], 4)); cnt = list(rng.choice([[3, 2, 1, 1], [2, 2, 2, 1], [4, 1, 1, 1]])); rng.shuffle(cnt)
    names = list(_PROD); rng.shuffle(names); assign = {}; i = 0
    for p, c in zip(prices, cnt):
        for _ in range(c): assign[names[i]] = p; i += 1
    asks = prices[:]; rng.shuffle(asks); lines, ans, opts_all = [], [], []
    for n, p in enumerate(asks, 1):
        S = frozenset(q for q in _PROD if assign[q] == p); outs = sorted(set(_PROD) - S); cand = [S | {o} for o in outs]
        if len(S) > 1: cand += [S - {e} for e in sorted(S)]
        cand += [(S - {e}) | {o} for e in sorted(S) for o in outs]
        uniq = []
        for c in cand:
            if c != S and c not in uniq: uniq.append(c)
        rng.shuffle(uniq); opts, L = _place(rng, S, uniq[:2]); ans.append(L)
        ol = [[q for q in _PROD if q in o] for o in opts]; opts_all.append(ol)
        lines.append("(%d) 價格為 %d 元的所有商品：%s" % (n, p, "　".join("%s. %s" % ("ABC"[j], "、".join(o)) for j, o in enumerate(ol))))
    s, a = _pick(rng, "商品 y 不是價格 x 的函數", "商品 y 是價格 x 的函數")
    stem = "某店有甲～庚 7 種商品，價格（元）：%s。設價格為 x 元、商品為 y。\n%s\n(5) 「%s」，這個敘述正確嗎？" % ("、".join("%s %d" % (q, assign[q]) for q in _PROD), "\n".join(lines), s)
    return _prob(stem, ["(%d) 價格 %d 元" % (i + 1, p) for i, p in enumerate(asks)] + ["(5) 判斷"], ans + [a], ["同價商品有多個，所以商品不是價格的函數。"], dict(assign=assign, asks=asks, options=opts_all, asked_true=a == YES))
def _sgn(rng, lo, hi, q=1): return rng.choice([v for v in range(lo, hi + 1) if v and gcd(abs(v), q) == 1])
def g10(rng):
    q = rng.choice([1, 1, 2, 3, 4]); a = Fraction(_sgn(rng, -7, 7, q), q); b = rng.randint(-9, 9); c = _sgn(rng, -9, 9)
    x0 = q * rng.choice([-4, -3, -2, -1, 1, 2, 3, 4]) if rng.random() < 0.7 else _sgn(rng, -6, 6)
    return _prob("已知 %s，%s，求 %s 與 %s 的值。" % (M("f(x)=" + lin_tex(a, b)), M("g(x)=%d" % c), M("f(%d)" % x0), M("g(%d)" % x0)), ["f(%d) =" % x0, "g(%d) =" % x0], [a * x0 + b, c], ["代入。"], dict(a=a, b=b, c=c, x0=x0))
def g11(rng):
    m = rng.choice([Fraction(9, 5), Fraction(5, 9), Fraction(5, 4), Fraction(3, 2), Fraction(7, 5), Fraction(4, 3)]); c = rng.choice([32, -10, 12, 20, -15, 8, 5, 40])
    x0 = m.denominator * rng.randint(-5, 5) if rng.random() < 0.7 else rng.randint(-20, 20); k = _sgn(rng, -9, 9); ts = rng.sample(range(-9, 10), 3)
    return _prob("某換算公式為 %s；另有常數函數 %s。求 %s、%s、%s、%s。" % (M("f(x)=" + lin_tex(m, c)), M("g(x)=%d" % k), M("f(%d)" % x0), M("g(%d)" % ts[0]), M("g(%d)" % ts[1]), M("g(%d)" % ts[2])),
                 ["f(%d) =" % x0] + ["g(%d) =" % t for t in ts], [m * x0 + c, k, k, k], ["常數函數值恆為 %d。" % k], dict(m=m, c=c, x0=x0, k=k, ts=ts))
def g12(rng):
    a1, a2 = rng.sample([-5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6], 2)
    for _ in range(100):
        b1 = rng.randint(-9, 9); b2 = b1 + (a1 - a2) * rng.randint(-6, 6) if rng.random() < 0.6 else rng.randint(-9, 9)
        if abs(b2) <= 20: break
    return _prob("已知 %s、%s，若 %s，求 x 的值。" % (M("f(x)=" + lin_tex(a1, b1)), M("g(x)=" + lin_tex(a2, b2)), M("f(x)=g(x)")), ["x ="], [Fraction(b2 - b1, a1 - a2)], ["解 %dx+%d = %dx+%d。" % (a1, b1, a2, b2)], dict(a1=a1, b1=b1, a2=a2, b2=b2))
def g13(rng):
    q = rng.choice([2, 3, 4, 5]); p = _sgn(rng, -7, 7, q); b = rng.randint(-9, 9)
    if rng.random() < 0.6: c = p * rng.randint(-4, 4) + b
    else: c = rng.randint(-9, 9)
    return _prob("已知 %s、%s，若 %s，求 x 的值。" % (M("f(x)=" + lin_tex(Fraction(p, q), b)), M("g(x)=%d" % c), M("f(x)=g(x)")), ["x ="], [Fraction(q * (c - b), p)], ["解 f(x)=c。"], dict(p=p, q=q, b=b, c=c))
def g14(rng):
    q = rng.choice([1, 1, 2]); p = _sgn(rng, -6, 6) if q == 1 else rng.choice([-5, -3, -1, 1, 3, 5]); a = Fraction(p, q); b = rng.randint(-8, 8)
    x1, x2 = rng.sample(list(range(-5, 6)) if q == 1 else [-6, -4, -2, 0, 2, 4, 6], 2); y1, y2 = a * x1 + b, a * x2 + b
    return _prob("已知 y 是 x 的一次函數，且 %s、%s，則 y = ＿＿＿＿。" % (M("f(%d)=%d" % (x1, y1)), M("f(%d)=%d" % (x2, y2))), ["y ="], [lin_plain(a, b)], ["斜率 (y2−y1)/(x2−x1)。"], dict(x1=x1, y1=y1, x2=x2, y2=y2))
def g15(rng):
    q = rng.choice([1, 1, 2, 3]); a = Fraction(_sgn(rng, -5, 5, q), q); b = _sgn(rng, -9, 9); x1 = q * rng.choice([-3, -2, -1, 1, 2, 3, 4]); y1 = a * x1 + b
    return _prob("已知一次函數 f 滿足 %s、%s，則 y=f(x) 的函數式為 y = ＿＿＿＿。" % (M("f(0)=%d" % b), M("f(%d)=%d" % (x1, y1))), ["y ="], [lin_plain(a, b)], ["b=f(0)。"], dict(b0=b, x1=x1, y1=y1))
def g16(rng):
    for _ in range(200):
        T0 = rng.randint(18, 32); r = rng.choice([Fraction(1, 2), Fraction(3, 5), Fraction(13, 20), Fraction(7, 10), Fraction(11, 20)]); h = rng.choice(range(300, 2651, 50))
        T = T0 - r * Fraction(h, 100)
        if T - floor(T) != Fraction(1, 2) and T >= 0: break
    s, a = _pick(rng, "氣溫 y 是高度 x 的函數", "氣溫 y 不是高度 x 的函數")
    stem = "某氣象站觀測：地面氣溫為 %d ℃，且每升高 100 公尺，氣溫下降 %s ℃（假設氣溫隨高度呈一次函數變化）。設高度為 x 公尺、氣溫為 y ℃。\n(1) 「%s」，正確嗎？\n(2) 高度 %d 公尺處的氣溫約為幾 ℃？（四捨五入到整數位）" % (T0, dec(r), s, h)
    return _prob(stem, ["(1) 判斷", "(2) 氣溫（℃）"], [a, floor(T + Fraction(1, 2))], ["y = %d − %s×x/100。" % (T0, dec(r))], dict(T0=T0, r=r, h=h, asked_true=a == YES))
def g17(rng):
    k = rng.choice([Fraction(3, 4), Fraction(2, 5), Fraction(3, 2), Fraction(5, 3), Fraction(2, 3), Fraction(4, 5)]); c = rng.randint(2, 12); x0 = c + k.denominator * rng.randint(1, 6)
    s, a = _pick(rng, "y 是 x 的函數", "y 不是 x 的函數")
    stem = "某手作工坊調配染劑：染劑用量 y（毫升）是「水量 x（毫升）減去 %d 毫升」的 %s 倍（x≥%d）。\n(1) y = ＿＿＿＿（用 x 表示）\n(2) 「%s」，正確嗎？\n(3) 水量 %d 毫升時，染劑用量為多少毫升？" % (c, M(tex(k)), c, s, x0)
    return _prob(stem, ["(1) y =", "(2) 判斷", "(3) x=%d 時 y =" % x0], [lin_plain(k, -k * c), a, k * (x0 - c)], ["y=k(x−c)。"], dict(k=k, c=c, x0=x0, asked_true=a == YES))
_DAYS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
def g18(rng):
    leap = rng.random() < 0.5; days = list(_DAYS); days[1] = 29 if leap else 28
    months = sorted([2] + rng.sample([m for m in range(1, 13) if m != 2], 5)); cor = tuple((m, days[m - 1]) for m in months)
    w1 = tuple((m, 57 - d if m == 2 else d) for m, d in cor)
    idx = rng.sample([i for i, (m, d) in enumerate(cor) if m != 2], rng.choice([1, 2])); w2 = tuple((m, 61 - d if i in idx else d) for i, (m, d) in enumerate(cor))
    opts, L = _place(rng, cor, [w1, w2])
    cfg = {"range": (0, 13, 27, 32), "xt": list(range(1, 13)), "yt": [28, 29, 30, 31], "xl": list(range(1, 13)), "yl": [28, 29, 30, 31], "ph": 124, "label": "三個候選散布圖"}
    svg, meta = _panels([{"options": opts}], "dots", cfg); yr = "閏年" if leap else "平年"
    stem = "某%s中，月份 x 取 %s 月，y 為該月的天數。請先在手寫區描出 (x, y) 的點（點與點不相連），再選出正確的散布圖。" % (yr, "、".join(map(str, months)))
    return _prob(stem, ["選出正確的圖"], [L], ["依月份天數描點。"], dict(year=yr, months=months, options=opts, panels=meta), svg, "候選散布圖")
def g19(rng):
    for _ in range(200):
        xs = sorted(rng.sample([Fraction(k, 2) for k in range(1, 9)], 4)); ys = [Fraction(rng.randint(1, 7), 2) for _ in range(4)]
        if any(v.denominator != 1 for v in xs) and any(v.denominator != 1 for v in ys): break
    cor = tuple(zip(xs, ys)); cands = []
    sw = tuple(sorted((y, x) for x, y in cor))
    if len({p[0] for p in sw}) == 4: cands.append(sw)
    sh = []
    for i in range(4):
        for dx, dy in ((0, Fraction(1, 2)), (0, -Fraction(1, 2)), (Fraction(1, 2), 0), (-Fraction(1, 2), 0)):
            x, y = cor[i][0] + dx, cor[i][1] + dy
            if 0 < x <= 4 and 0 < y <= Fraction(7, 2) and x not in [p[0] for j, p in enumerate(cor) if j != i]:
                sh.append(tuple(sorted(cor[:i] + ((x, y),) + cor[i + 1:])))
    rng.shuffle(sh); cands = [c for c in cands + sh if c != cor]; wr = []
    for c in cands:
        if c not in wr: wr.append(c)
    opts, L = _place(rng, cor, wr[:2]); hv = [Fraction(k, 2) for k in range(1, 11)]
    cfg = {"range": (0, 5, 0, 4), "xt": hv, "yt": hv[:8], "xl": hv, "yl": hv[:8], "ph": 130, "label": "三個候選散布圖"}
    svg, meta = _panels([{"options": opts}], "dots", cfg); ctx = rng.choice([("某彈簧測試", "掛重 x（公斤）", "伸長量 y（公分）"), ("某水槽注水", "時間 x（小時）", "水位 y（公尺）"), ("某步行紀錄", "時間 x（小時）", "距離 y（公里）")])
    stem = "%s：%s與%s的對應如下。\nx：%s\ny：%s\n請先在手寫區描出 4 個點（不連線），再選出正確的散布圖。" % (ctx[0], ctx[1], ctx[2], "、".join(dec(x) for x in xs), "、".join(dec(y) for y in ys))
    return _prob(stem, ["選出正確的圖"], [L], ["依表描點。"], dict(points=cor, options=opts, panels=meta), svg, "候選散布圖")
def _line_opts(rng, m, b, pool):
    m, b = _F(m), _F(b); s = _clip(m, b, -5, 5, -4, 4)
    assert s and s[1][0] - s[0][0] >= 3
    c = []
    for mm, bb in pool:
        mm, bb = _F(mm), _F(bb); s = _clip(mm, bb, -5, 5, -4, 4)
        if (mm, bb) != (m, b) and (mm, bb) not in c and s and s[1][0] - s[0][0] >= 3: c.append((mm, bb))
    rng.shuffle(c); return _place(rng, (m, b), c[:2])
def _hpool(c): return [(0, -c), (1, c), (-1, c), (0, c + 1 if c < 3 else c - 1), (0, c - 1 if c > -3 else c + 1)]
def _two_lines(rng, e1, e2, xs1, xs2, pool1, pool2):
    (m1, b1), (m2, b2) = e1, e2; o1, L1 = _line_opts(rng, m1, b1, pool1); o2, L2 = _line_opts(rng, m2, b2, pool2)
    svg, meta = _panels([{"title": "(1)", "options": o1}, {"title": "(2)", "options": o2}], "line", _LINE_CFG)
    stem = ("(1) 函數 %s：求 x=%d、x=%d 時 y 的值，並在圖(1)的 A、B、C 中選出此函數的圖形。\n(2) 函數 %s：求 x=%d、x=%d 時 y 的值，並在圖(2)的 A、B、C 中選出此函數的圖形。\n"
            "（每格 1 單位，橫軸 −5～5、縱軸 −4～4。）請先在手寫區畫圖，再作答。") % (M("y=" + lin_tex(m1, b1)), xs1[0], xs1[1], M("y=" + lin_tex(m2, b2)), xs2[0], xs2[1])
    lab = ["(1) x=%d 時，y =" % xs1[0], "(1) x=%d 時，y =" % xs1[1], "(1) 圖形為", "(2) x=%d 時，y =" % xs2[0], "(2) x=%d 時，y =" % xs2[1], "(2) 圖形為"]
    ans = [_F(m1) * xs1[0] + b1, _F(m1) * xs1[1] + b1, L1, _F(m2) * xs2[0] + b2, _F(m2) * xs2[1] + b2, L2]
    return _prob(stem, lab, ans, ["代入 x，並以兩點判斷圖形。"], dict(eq1=[m1, b1], xs1=xs1, eq2=[m2, b2], xs2=xs2, options1=o1, options2=o2, panels=meta), svg, "兩組候選函數圖形")
def g20(rng):
    m = rng.choice([1, 2, Fraction(3, 2), Fraction(1, 2)]); b = rng.choice([-3, -2, -1, 1, 2, 3]); c = rng.choice([-3, -2, -1, 1, 2, 3])
    return _two_lines(rng, (m, b), (0, c), sorted(rng.sample(range(-3, 4), 2)), sorted(rng.sample(range(-3, 4), 2)),
                      [(-m, b), (m, -b), (-m, -b), (_F(m), b + 1), (m, b - 1), (2 * _F(m), b), (_F(m) / 2, b)], _hpool(c))
def g21(rng):
    m = _F(rng.choice([1, 2, Fraction(3, 2), Fraction(1, 2)])); c = rng.choice([1, 2, 3])
    return _two_lines(rng, (-m, 0), (0, -c), sorted(rng.sample([-3, -2, -1, 1, 2, 3], 2)), sorted(rng.sample(range(-3, 4), 2)),
                      [(m, 0), (-2 * m, 0), (-m / 2, 0), (-m, 1), (-m, -1), (m, 1)], _hpool(-c))
def g37(rng):
    m = rng.choice([Fraction(1, 2), Fraction(3, 2), Fraction(1, 3), Fraction(2, 3), Fraction(4, 3), Fraction(5, 3)]); b = rng.choice([-3, -2, -1, 1, 2, 3]); c = rng.choice([1, 2, 3])
    return _two_lines(rng, (m, b), (0, -c), sorted(rng.sample([-4, -3, -2, -1, 1, 2, 3, 4], 2)), sorted(rng.sample(range(-3, 4), 2)),
                      [(-m, b), (m, -b), (-m, -b), (m, b + 1), (m, b - 1), (1 / m, b), (2 * m, b), (m / 2, b)], _hpool(-c))
def g22(rng):
    q = rng.choice([1, 1, 2, 3]); a = Fraction(_sgn(rng, -5, 5, q), q); b = rng.randint(-8, 8); x1 = q * rng.choice([-3, -2, -1, 1, 2, 3, 4]); y1 = a * x1 + b
    return _prob("一次函數的圖形通過 %s、%s 兩點，則 y = ＿＿＿＿。" % (M("A(0,%d)" % b), M("B(%d,%d)" % (x1, y1))), ["y ="], [lin_plain(a, b)], ["截距 b，斜率 (y1−b)/x1。"], dict(b=b, x1=x1, y1=y1))
def g23(rng):
    q = rng.choice([1, 1, 2, 3]); a = Fraction(_sgn(rng, -5, 5, q), q); b = rng.randint(-8, 8); k = rng.sample([-4, -3, -2, -1, 1, 2, 3, 4], 2)
    x1, x2 = q * k[0], q * k[1]; y1, y2 = a * x1 + b, a * x2 + b
    return _prob("一次函數的圖形通過 %s、%s 兩點，則 y = ＿＿＿＿。" % (M("P(%d,%d)" % (x1, y1)), M("Q(%d,%d)" % (x2, y2))), ["y ="], [lin_plain(a, b)], ["兩點求斜率與截距。"], dict(x1=x1, y1=y1, x2=x2, y2=y2))
def g24(rng):
    x0 = rng.randint(1, 7); c = _sgn(rng, -8, 8)
    return _prob("函數 y=f(x) 的圖形是一條水平線，且通過 %s，則 y = ＿＿＿＿。" % M("(%d,%d)" % (x0, c)), ["y ="], [c], ["水平線 y=c。"], dict(x0=x0, c=c))
def g25(rng):
    x0 = -rng.randint(1, 7); c = _sgn(rng, -8, 8)
    return _prob("常數函數 f 的圖形通過點 %s，則 y = ＿＿＿＿。" % M("(%d,%d)" % (x0, c)), ["y ="], [c], ["常數函數值恆為 c。"], dict(x0=x0, c=c))
def g26(rng):
    for _ in range(400):
        a, b = rng.choice([(3, 2), (5, 2), (7, 2), (3, 4), (5, 4), (9, 4), (4, 5), (6, 5), (7, 5)]); k = Fraction(a, b); d0 = rng.randint(6, 36)
        s1 = rng.randint(1, 3); s2 = s1 + rng.randint(1, 3); d1, d2, f1, f2 = d0 + b * s1, d0 + b * s2, a * s1, a * s2
        xs = _step(d2 + 4, 7); xmax = _ceil_to(d2 + 4, xs); yn = k * (xmax - d0); ys = _step(yn, 7); ymax = _ceil_to(yn, ys)
        if d0 % xs: break
    it, P = _frame(xmax, ymax, xs, ys, "距離 x（公里）", "費用 y（元）")
    _seg(it, P, [(0, 0), (d0, 0)]); _seg(it, P, [(d0, 0), (xmax, k * (xmax - d0))]); _mark(it, P, d1, f1, pt(d1, f1)); _mark(it, P, d2, f2, pt(d2, f2))
    stem = "某高速公路路段在行駛距離 x（公里）未超過起收距離時不收費，超過後費用 y（元）成一次函數增加。圖中標出兩個收費點。求起收距離為多少公里？"
    return _prob(stem, ["起收距離（公里）"], [d0], ["斜率 (f2−f1)/(d2−d1)，起收距離 = d1 − f1÷斜率。"], dict(d0=d0, d1=d1, f1=f1, d2=d2, f2=f2, marks=[[d1, f1], [d2, f2]], xmax=xmax, ymax=ymax), _doc(it, 262, "收費圖：標出兩個收費點"), "收費圖")
def g27(rng):
    for _ in range(400):
        Vf = rng.choice([10, 15, 20, 25]); r = rng.choice([Fraction(4, 5), Fraction(9, 10), Fraction(6, 5), Fraction(3, 2), Fraction(7, 10), Fraction(11, 10)]); m0 = rng.randint(2, 9)
        Vr = rng.choice([v for v in (5, 10, 15, 20) if v < Vf]); Mf, Mr = m0 + r * Vf, m0 + r * Vr
        xs = _step(Vf + 4, 6); xmax = _ceil_to(Vf + 4, xs); ys = _step(Mf + 2, 7); ymax = _ceil_to(Mf + 2, ys)
        if m0 % ys: break
    it, P = _frame(xmax, ymax, xs, ys, "體積 x（公升）", "總質量 y（公斤）"); _seg(it, P, [(0, m0), (Vf, Mf)]); _mark(it, P, Vf, Mf, pt(Vf, Mf))
    stem = "圖為容器內裝液體時，總質量 y（公斤）與液體體積 x（公升）的一次函數關係，圖中標出裝滿時的點。倒出部分液體後，剩 %d 公升時總質量為 %s 公斤。求空容器的質量（公斤）。" % (Vr, dec(Mr))
    return _prob(stem, ["空容器質量（公斤）"], [m0], ["由兩個讀數求斜率，再求 x=0 時的 y。"], dict(Vf=Vf, Mf=Mf, Vr=Vr, Mr=Mr, m0=m0, marks=[[Vf, Mf]], xmax=xmax, ymax=ymax), _doc(it, 262, "質量與體積圖：標出裝滿的點"), "質量圖")
def g28(rng):
    for _ in range(300):
        p = rng.choice([4, 5, 6, 8, 10]); q = p + rng.choice([2, 3, 4, 5, 6]); s1 = rng.randint(1, 3); s2 = s1 + rng.randint(1, 3); t2 = s2 + rng.choice([2, 3, 4])
        xs_ = Fraction(q * s2 - p * s1, q - p)
        if xs_.denominator == 1 and xs_ != t2: break
    y2 = q * (t2 - s2); xe = max(t2, ceil(xs_)) + 2; xst = _step(xe, 8); xmax = _ceil_to(xe, xst); yn = q * (xmax - s2); yst = _step(yn, 7); ymax = _ceil_to(yn, yst)
    it, P = _frame(xmax, ymax, xst, yst, "時間 x（小時）", "累計產量 y（件）")
    _seg(it, P, [(s1, 0), (xmax, p * (xmax - s1))], "#1565c0"); _seg(it, P, [(s2, 0), (xmax, q * (xmax - s2))], "#e65100")
    it.append(_t(P.X(xmax) + 5, P.Y(p * (xmax - s1)) + 12, "甲", 12, "start", "#1565c0", True)); it.append(_t(P.X(xmax) + 5, P.Y(yn) - 4, "乙", 12, "start", "#e65100", True))
    _mark(it, P, s2, 0, pt(s2, 0)); _mark(it, P, t2, y2, pt(t2, y2))
    stem = "甲、乙兩條生產線的累計產量 y（件）與時間 x（小時）如圖（各自開機後以固定速率生產）。甲的函數式為 %s（x≥%d），圖中標出乙線的兩個點。\n(1) 乙線的函數式 y = ＿＿＿＿\n(2) 兩線累計產量相等的時間 x（小時）" % (M("y=" + lin_tex(p, -p * s1)), s1)
    return _prob(stem, ["(1) 乙線 y =", "(2) 相等時間 x ="], [lin_plain(q, -q * s2), xs_], ["先求乙線，再解聯立。"], dict(p=p, s1=s1, s2=s2, t2=t2, y2=y2, marks=[[s2, 0], [t2, y2]], xmax=xmax, ymax=ymax), _doc(it, 262, "兩條生產線圖：標出乙線兩個點"), "生產線圖")
def g29(rng):
    pool = []
    for v1 in (40, 50, 60, 75, 80, 100, 120):
        for T1 in (12, 15, 16, 18, 20, 24, 25, 30):
            for t0 in (1, 2, 3, 4, 5):
                for k in (1, 2, 3, 4, 5, 6):
                    w = T1 - k - t0
                    if w >= 4 and (t0 * T1) % (t0 + k) == 0 and (v1 * T1) % w == 0: pool.append((v1, T1, t0, k))
    v1, T1, t0, k = rng.choice(pool); T2 = T1 - k; D = v1 * T1; w = T2 - t0; v2 = Fraction(D, w)
    xst = _step(T1 + 2, 8); xmax = _ceil_to(T1 + 2, xst); yst = _step(D, 6); ymax = _ceil_to(D, yst)
    it, P = _frame(xmax, ymax, xst, yst, "時間 x（分鐘）", "距終點 y（公尺）")
    _seg(it, P, [(0, D), (T1, 0)], "#1565c0"); _seg(it, P, [(0, D), (t0, D), (T2, 0)], "#e65100")
    it.append(_t(P.X(Fraction(7 * T1, 10)) + 6, P.Y(Fraction(3 * D, 10)) - 6, "甲", 12, "start", "#1565c0", True)); it.append(_t(P.X(t0 + Fraction(w, 2)) - 8, P.Y(Fraction(D, 2)) - 6, "乙", 12, "end", "#e65100", True))
    _mark(it, P, t0, D, pt(t0, D)); _mark(it, P, T2, 0, pt(T2, 0))
    stem = "甲、乙兩人在 %d 公尺的跑道上跑向終點。設時間為 x（分鐘）、距終點的距離為 y（公尺）。甲在 x=0 出發，%s（0≤x≤%d）。乙較晚出發（等待時停在起點），出發後速率固定，且比甲早到；圖中標出乙的出發點與抵達點。\n(1) 乙跑步期間的函數式 y = ＿＿＿＿\n(2) 乙追上甲的時間 x（分鐘）" % (D, M("y=" + lin_tex(-v1, D)), T1)
    return _prob(stem, ["(1) 乙 y =", "(2) 追上時間 x ="], [lin_plain(-v2, v2 * T2), Fraction(t0 * T1, t0 + k)], ["求乙的函數式，再令兩者相等。"], dict(D=D, v1=v1, t0=t0, T2=T2, marks=[[t0, D], [T2, 0]], xmax=xmax, ymax=ymax), _doc(it, 262, "兩位跑者圖：標出乙的出發點與抵達點"), "跑者圖")
def g30(rng):
    n = rng.choice([5, 6]); ids = sorted(rng.sample(range(101, 131), n)); sc = [rng.randint(60, 100) for _ in range(n)]; s, a = _pick(rng, "y 是 x 的函數", "y 不是 x 的函數")
    stem = "某次競賽每位參賽者有獨一無二的號碼 x，且各有一個成績 y（分）：%s。以號碼 x 為輸入、成績 y 為輸出。\n「%s」，這個敘述正確嗎？" % ("；".join("%d 號 %d 分" % t for t in zip(ids, sc)), s)
    return _prob(stem, ["判斷"], [a], ["一個號碼只有一個成績。"], dict(ids=ids, scores=sc, asked_true=a == YES))
def g31(rng):
    n = rng.choice([5, 6]); ids = sorted(rng.sample(range(101, 131), n)); rep = rng.random() < 0.5
    if rep: sc = rng.sample(range(60, 101), n - 1); sc.append(rng.choice(sc)); rng.shuffle(sc)
    else: sc = rng.sample(range(60, 101), n)
    stem = "某次競賽的參賽者資料：%s。以成績 x 為輸入、參賽者號碼 y 為輸出，號碼 y 是成績 x 的函數嗎？" % "；".join("%d 號 %d 分" % t for t in zip(ids, sc))
    return _prob(stem, ["判斷"], [NO if rep else YES], ["同分不同號則不唯一。"], dict(ids=ids, scores=sc))
def g32(rng):
    a1, a2 = rng.sample([-4, -3, -2, -1, 1, 2, 3, 4, 5], 2); b1 = rng.randint(-8, 8); x0 = rng.randint(-5, 5); tr = rng.random() < 0.5
    b2 = b1 + (a1 - a2) * x0 + (0 if tr else rng.choice([-3, -2, -1, 1, 2, 3]))
    return _prob("已知 %s、%s。「當 x=%d 時，f(x) 與 g(x) 的值相等」，這個敘述正確嗎？" % (M("f(x)=" + lin_tex(a1, b1)), M("g(x)=" + lin_tex(a2, b2)), x0), ["判斷"], [YES if tr else NO], ["比較 f、g 在 x0 的值。"], dict(a1=a1, b1=b1, a2=a2, b2=b2, x0=x0))
def g33(rng):
    kind = rng.choice(["curve", "points"]); e = rng.choice([-2, -1, 0, 1, 2]); P = _Plot(46, 10, 320, 150, -3, 3, -3, 7); it = []
    _axes(it, P, list(range(-3, 4)), list(range(-3, 8)), [-3, -2, -1, 1, 2, 3], [-2, 2, 4, 6])
    if kind == "curve": it.append(_poly([(P.X(Fraction(k, 4)), P.Y(Fraction(k, 4) ** 2 + e)) for k in range(-8, 9)], "#1565c0"))
    else:
        for x in range(-2, 3): it.append(_circ(P.X(x), P.Y(x * x + e)))
    ex = "x^2" + ("%+d" % e if e else ""); s, a = _pick(rng, "並非所有函數的圖形都是直線", "所有函數的圖形都是直線")
    d = "圖為函數 %s（−2≤x≤2）的圖形。" % M("y=" + ex) if kind == "curve" else "圖為函數 f 的圖形，f 只在 x=−2、−1、0、1、2 有定義，且 %s。" % M("f(x)=" + ex)
    return _prob("%s\n「%s」，這個敘述正確嗎？" % (d, s), ["判斷"], [a], ["圖形不是直線，可作反例。"], dict(kind=kind, e=e, asked_true=a == YES), _doc(it, 190, "函數圖形"), "函數圖形")
def g34(rng):
    c = _sgn(rng, -8, 8); x1, x2 = sorted(rng.sample(range(-6, 7), 2)); tr = rng.random() < 0.5; t = rng.choice([0, 1])
    if tr: claim = ["const", c] if t == 0 else ["same_y", 0]
    else: claim = ["const", rng.choice([v for v in range(-8, 9) if v != c])] if t == 0 else ["increasing", 0]
    txt = {"const": M("y=%d" % claim[1]).join(["這個函數是常數函數 ", ""]), "same_y": "L 上每一點的 y 坐標都相同", "increasing": "y 的值會隨 x 增加而變大"}[claim[0]]
    truth = (claim[0] == "const" and claim[1] == c) or claim[0] == "same_y"
    return _prob("直線 L 通過 %s、%s（x1≠x2），且 L 是某函數的圖形。「%s」，這個敘述正確嗎？" % (M("A(%d,%d)" % (x1, c)), M("B(%d,%d)" % (x2, c)), txt), ["判斷"], [YES if truth else NO], ["兩點 y 相同，L 為水平線。"], dict(c=c, x1=x1, x2=x2, claim=claim))
def g35(rng):
    bad = rng.randrange(4); tabs = []; lines = []
    for i in range(4):
        n = rng.choice([4, 5]); xs = rng.sample(range(1, 10), n); ys = [rng.randint(1, 9) for _ in range(n)]
        if i == bad:
            j = rng.randrange(n - 1); xs[-1] = xs[j]
            while ys[-1] == ys[j]: ys[-1] = rng.randint(1, 9)
        elif len(set(ys)) == n and rng.random() < 0.7: ys[-1] = ys[0]
        pr = list(zip(xs, ys)); rng.shuffle(pr); tabs.append(pr); lines.append("%s. %s" % ("ABCD"[i], "、".join("(%d, %d)" % p for p in pr)))
    return _prob("下列四個對應表（x→y）中，哪一個的 y 不是 x 的函數？\n" + "\n".join(lines), ["選出"], ["ABCD"[bad]], ["同一個 x 對應兩個不同 y 者不是函數。"], dict(tables=tabs))
def g36(rng):
    P = rng.choice(range(20, 61, 2)); h = P // 2; ks = rng.sample(range(2, 2 * h - 1), 2); L = [Fraction(k, 2) for k in ks]; s, a = _pick(rng, "寬 y 是長 x 的函數", "寬 y 不是長 x 的函數")
    return _prob("周長固定為 %d 公分的長方形，設長為 x 公分、寬為 y 公分。\n(1) 「%s」，正確嗎？\n(2) 長 %s 公分時，寬為多少公分？\n(3) 長 %s 公分時，寬為多少公分？" % (P, s, dec(L[0]), dec(L[1])),
                 ["(1) 判斷", "(2) 寬（公分）", "(3) 寬（公分）"], [a, h - L[0], h - L[1]], ["y = %d − x。" % h], dict(P=P, L=L, asked_true=a == YES))
def g38(rng):
    q = rng.choice([1, 2, 3, 4]); a = Fraction(_sgn(rng, -5, 5, q), q); b = rng.randint(-6, 6); k1, k2, k4 = rng.sample(range(-3, 4), 3)
    x1, x2, xn = q * k1, q * k2, q * k4; x3 = rng.choice([v for v in range(-6, 7) if v not in (x1, x2, xn)])
    return _prob("已知 %s、%s、%s、%s 四點在同一條非鉛直的直線上，求 m 與 n。" % (M("A(%d,%d)" % (x1, a * x1 + b)), M("B(%d,%d)" % (x2, a * x2 + b)), M("C(%d,m)" % x3), M("D(n,%d)" % (a * xn + b))),
                 ["m =", "n ="], [a * x3 + b, xn], ["先求斜率。"], dict(x1=x1, y1=a * x1 + b, x2=x2, y2=a * x2 + b, x3=x3, y4=a * xn + b))
def g39(rng):
    a = rng.choice([Fraction(6, 5), Fraction(5, 4), Fraction(3, 2), Fraction(11, 10), Fraction(7, 5), Fraction(4, 3)]); b = rng.choice([-10, -5, 5, 8, 10, 12, 15, 20])
    o = rng.sample([a.denominator * k for k in range(1, 300) if 20 <= a.denominator * k <= 200], 3)
    return _prob("某商店調整價格，新價 y 元是舊價 x 元的一次函數。舊價 %d 元調為 %d 元；舊價 %d 元調為 %d 元。舊價 %d 元的商品，新價應為多少元？" % (o[0], a * o[0] + b, o[1], a * o[1] + b, o[2]),
                 ["新價（元）"], [a * o[2] + b], ["先求一次函數。"], dict(old1=o[0], new1=a * o[0] + b, old2=o[1], new2=a * o[1] + b, old3=o[2]))
def g40(rng):
    x0, y0 = _sgn(rng, -6, 6), _sgn(rng, -6, 6); s1, a1 = _pick(rng, "通過點 P 的一次函數不只一個", "只有一個一次函數的圖形通過點 P")
    r1 = ["只要 $y_0=ax_0+b$ 成立即可，a 可取任何不為 0 的數再求 b，所以有無限多個", "一個點就能決定一條直線，所以只有一個一次函數", "通過 P 的一次函數斜率一定是 0，所以只有一個"]
    q2 = rng.choice(["const", "vertical"])
    if q2 == "const":
        s2, a2 = _pick(rng, "通過點 P 的常數函數只有一個", "通過點 P 的常數函數不只一個")
        r2 = ["常數函數 y=c 的圖形是水平線，要通過 P 就必須 $c=y_0$，所以只有一個", "常數 c 可以是任何實數，水平線都會通過 P", "常數函數的圖形不可能通過 P"]
    else:
        s2, a2 = _pick(rng, "直線 x=%d 不是 y 對 x 的函數圖形" % x0, "直線 x=%d 是 y 對 x 的函數圖形" % x0)
        r2 = ["x=%d 時直線上有許多不同的 y 值，不是函數" % x0, "每個 x 都恰好對應一個 y，所以是函數", "鉛直線的斜率為 0，所以是常數函數"]
    ro1 = rng.sample(range(3), 3); ro2 = rng.sample(range(3), 3); t1 = [r1[i] for i in ro1]; t2 = [r2[i] for i in ro2]
    f = lambda t: "　".join("%s. %s" % ("ABC"[i], x) for i, x in enumerate(t))
    stem = "已知點 %s。\n(1) 「%s」，正確嗎？理由：%s\n(2) 「%s」，正確嗎？理由：%s" % (M("P(%d,%d)" % (x0, y0)), s1, f(t1), s2, f(t2))
    return _prob(stem, ["(1) 判斷", "(1) 理由", "(2) 判斷", "(2) 理由"], [a1, "ABC"[ro1.index(0)], a2, "ABC"[ro2.index(0)]], ["第一個選項為正確理由。"],
                 dict(x0=x0, y0=y0, asked_true=[a1 == YES, a2 == YES], q2=q2, reasons=[t1, t2], correct_reason=[ro1.index(0), ro2.index(0)]))

_GEN = {3: g03, 4: g04, 5: g05, 6: g06, 7: g07, 8: g08, 9: g09, 10: g10, 11: g11, 12: g12, 13: g13, 14: g14, 15: g15, 16: g16, 17: g17, 18: g18, 19: g19, 20: g20, 21: g21,
        22: g22, 23: g23, 24: g24, 25: g25, 26: g26, 27: g27, 28: g28, 29: g29, 30: g30, 31: g31, 32: g32, 33: g33, 34: g34, 35: g35, 36: g36, 37: g37, 38: g38, 39: g39, 40: g40}

# ---------------------------------------------------------------- runtime
def _fmt_ok(code, a):
    if code == "n": return parse_number(a) is not None and fs(parse_number(a)) == a
    if code == "e": return parse_linear(a) is not None
    if code == "y": return a in (YES, NO)
    return a in ("ABC" if code == "C" else "ABCD") and len(a) == 1
def generate(order, seed):
    spec = _BY_ORDER[order]
    if isinstance(seed, bool) or not isinstance(seed, int): raise TypeError("seed must be int")
    prob = _GEN[order](random.Random("kx21|%d|%d" % (order, seed))); md = spec["modes"]
    assert len(md) == len(prob["answers"]) == len(prob["labels"]), order
    parts, ans = [], {}
    for i, (cd, lab, a) in enumerate(zip(md, prob["labels"], prob["answers"]), 1):
        assert _fmt_ok(cd, a), (order, i, a)
        m, ck, eq, it, ch = _MODE[cd]; p = {"key": "part_%d" % i, "label": lab, "mode": m, "checker": ck, "checker_key": ck, "equivalence_type": eq, "input_type": it}
        if ch: p["choices"] = list(ch)
        parts.append(p); ans[p["key"]] = a
    pl = {"question_text": prob["stem"], "question": prob["stem"], "correct_answer": "；".join("(%d) %s" % (i, a) for i, a in enumerate(prob["answers"], 1)), "answer": ans,
          "answer_type": "multi_part", "presentation_mode": "multiple_inputs", "component_id": spec["source_anchor_id"], "problem_type_id": spec["operation"], "source_kind": spec["stage"],
          "variation_available": True, "handwriting_allowed": True, "answer_contract": {"answer_type": "multi_part", "checker": "multi_part_answer_checker", "parts": parts},
          "reference_solution": prob["solution"], "domain_key": DOMAIN_KEY, "domain_operation": spec["operation"], "skill_id": spec["skill_id"], "stage": spec["stage"],
          "source_kind_original": spec["source_kind_original"], "assessment_position": spec["assessment_position"], "order": order, "seed": seed, "variant": prob["variant"]}
    if prob["svg"]: pl["visual"] = {"type": "svg", "svg": prob["svg"], "alt_text": prob["alt"]}; pl["svg"] = prob["svg"]
    return pl
def build(*, seed, domain_operation, constraints=None):
    spec = _BY_OP.get(domain_operation)
    if spec is None: raise ValueError("unknown operation")
    pl = generate(spec["order"], seed)
    return {"domain_operation": domain_operation, "answer": dict(pl["answer"]), "givens": {"seed": seed, "source_anchor_id": spec["source_anchor_id"]}}
def validate(envelope, **_):
    try:
        if not isinstance(envelope, dict) or set(envelope) != {"domain_operation", "answer", "givens"}: return False
        g = envelope["givens"]; spec = _BY_OP.get(envelope["domain_operation"])
        if spec is None or not isinstance(g, dict) or set(g) != {"seed", "source_anchor_id"} or g["source_anchor_id"] != spec["source_anchor_id"]: return False
        return build(seed=g["seed"], domain_operation=envelope["domain_operation"]) == envelope
    except Exception:
        return False
def adapt(matrix, *, domain_operation, **_):
    spec = _BY_OP[domain_operation]; seed = None
    if isinstance(matrix, int) and not isinstance(matrix, bool): seed = matrix
    elif isinstance(matrix, dict):
        for src in (matrix, matrix.get("givens") if isinstance(matrix.get("givens"), dict) else {}):
            if isinstance(src.get("seed"), int) and not isinstance(src.get("seed"), bool): seed = src["seed"]; break
    if seed is None: seed = zlib.crc32(repr(matrix).encode("utf-8"))
    return generate(spec["order"], seed)


# MathB host binding: preserve audited source identity and three-tier contracts.
import json as _host_json
import base64
import random
import re as _host_re
_raw_generate=generate
SCOPE=('junior_high', '數學2下', '2 函數', '2-1 函數與函數圖形')
DOMAIN_KEY="junior_high.kangxuan_2down_21_functions"
FORMAL={r["operation"]:r for r in ({'order': 3, 'operation': 'junior_kx_2down_21_src03', 'skill_id': 'jh_數學2下_RecognizingFunctions', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_in_class_practice_003_003', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'number', 'number', 'number', 'yes_no', 'yes_no')}, {'order': 4, 'operation': 'junior_kx_2down_21_src04', 'skill_id': 'jh_數學2下_RecognizingFunctions', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_in_class_practice_004_004', 'source_kind': 'thinking', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'yes_no')}, {'order': 5, 'operation': 'junior_kx_2down_21_src05', 'skill_id': 'jh_數學2下_RecognizingFunctions', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_example_001_005', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 6, 'operation': 'junior_kx_2down_21_src06', 'skill_id': 'jh_數學2下_RecognizingFunctions', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_in_class_practice_005_006', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 7, 'operation': 'junior_kx_2down_21_src07', 'skill_id': 'jh_數學2下_RecognizingFunctions', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_example_002_007', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'number', 'number', 'yes_no')}, {'order': 8, 'operation': 'junior_kx_2down_21_src08', 'skill_id': 'jh_數學2下_RecognizingFunctions', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_in_class_practice_006_008', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 9, 'operation': 'junior_kx_2down_21_src09', 'skill_id': 'jh_數學2下_RecognizingFunctions', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_in_class_practice_007_009', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C', 'A_B_C', 'A_B_C', 'yes_no')}, {'order': 10, 'operation': 'junior_kx_2down_21_src10', 'skill_id': 'jh_數學2下_FunctionValue', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_example_003_010', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 11, 'operation': 'junior_kx_2down_21_src11', 'skill_id': 'jh_數學2下_FunctionValue', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_in_class_practice_008_011', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'number')}, {'order': 12, 'operation': 'junior_kx_2down_21_src12', 'skill_id': 'jh_數學2下_FunctionValue', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_example_004_012', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 13, 'operation': 'junior_kx_2down_21_src13', 'skill_id': 'jh_數學2下_FunctionValue', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_in_class_practice_009_013', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 14, 'operation': 'junior_kx_2down_21_src14', 'skill_id': 'jh_數學2下_FunctionValue', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_example_005_014', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('expression',)}, {'order': 15, 'operation': 'junior_kx_2down_21_src15', 'skill_id': 'jh_數學2下_FunctionValue', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_in_class_practice_010_015', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('expression',)}, {'order': 16, 'operation': 'junior_kx_2down_21_src16', 'skill_id': 'jh_數學2下_FunctionValue', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_example_006_016', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no', 'number')}, {'order': 17, 'operation': 'junior_kx_2down_21_src17', 'skill_id': 'jh_數學2下_FunctionValue', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_in_class_practice_011_017', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('expression', 'yes_no', 'number')}, {'order': 18, 'operation': 'junior_kx_2down_21_src18', 'skill_id': 'jh_數學2下_FunctionGraph', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_example_007_018', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C',)}, {'order': 19, 'operation': 'junior_kx_2down_21_src19', 'skill_id': 'jh_數學2下_FunctionGraph', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_in_class_practice_012_019', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C',)}, {'order': 20, 'operation': 'junior_kx_2down_21_src20', 'skill_id': 'jh_數學2下_FunctionGraph', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_example_008_020', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'A_B_C', 'number', 'number', 'A_B_C')}, {'order': 21, 'operation': 'junior_kx_2down_21_src21', 'skill_id': 'jh_數學2下_FunctionGraph', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_in_class_practice_013_021', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'A_B_C', 'number', 'number', 'A_B_C')}, {'order': 22, 'operation': 'junior_kx_2down_21_src22', 'skill_id': 'jh_數學2下_FunctionGraph', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_example_009_022', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('expression',)}, {'order': 23, 'operation': 'junior_kx_2down_21_src23', 'skill_id': 'jh_數學2下_FunctionGraph', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_in_class_practice_014_023', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('expression',)}, {'order': 24, 'operation': 'junior_kx_2down_21_src24', 'skill_id': 'jh_數學2下_FunctionGraph', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_example_010_024', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('expression',)}, {'order': 25, 'operation': 'junior_kx_2down_21_src25', 'skill_id': 'jh_數學2下_FunctionGraph', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_in_class_practice_015_025', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('expression',)}, {'order': 26, 'operation': 'junior_kx_2down_21_src26', 'skill_id': 'jh_數學2下_FunctionGraph', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_example_011_026', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 27, 'operation': 'junior_kx_2down_21_src27', 'skill_id': 'jh_數學2下_FunctionGraph', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_in_class_practice_016_027', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 28, 'operation': 'junior_kx_2down_21_src28', 'skill_id': 'jh_數學2下_FunctionGraph', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_example_012_028', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('expression', 'number')}, {'order': 29, 'operation': 'junior_kx_2down_21_src29', 'skill_id': 'jh_數學2下_FunctionGraph', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_in_class_practice_017_029', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('expression', 'number')}, {'order': 30, 'operation': 'junior_kx_2down_21_src30', 'skill_id': 'jh_數學2下_RecognizingFunctions', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_in_class_practice_018_030', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 31, 'operation': 'junior_kx_2down_21_src31', 'skill_id': 'jh_數學2下_RecognizingFunctions', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_in_class_practice_019_031', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 32, 'operation': 'junior_kx_2down_21_src32', 'skill_id': 'jh_數學2下_FunctionValue', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_in_class_practice_020_032', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 33, 'operation': 'junior_kx_2down_21_src33', 'skill_id': 'jh_數學2下_FunctionGraph', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_in_class_practice_021_033', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 34, 'operation': 'junior_kx_2down_21_src34', 'skill_id': 'jh_數學2下_FunctionGraph', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_in_class_practice_022_034', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 35, 'operation': 'junior_kx_2down_21_src35', 'skill_id': 'jh_數學2下_RecognizingFunctions', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_exercise_001_035', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 1, 'grading': 'objective', 'modes': ('A_B_C_D',)}, {'order': 36, 'operation': 'junior_kx_2down_21_src36', 'skill_id': 'jh_數學2下_FunctionValue', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_exercise_002_036', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 2, 'grading': 'objective', 'modes': ('yes_no', 'number', 'number')}, {'order': 37, 'operation': 'junior_kx_2down_21_src37', 'skill_id': 'jh_數學2下_FunctionGraph', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_exercise_003_037', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 3, 'grading': 'objective', 'modes': ('number', 'number', 'A_B_C', 'number', 'number', 'A_B_C')}, {'order': 38, 'operation': 'junior_kx_2down_21_src38', 'skill_id': 'jh_數學2下_FunctionGraph', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_exercise_004_038', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 4, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 39, 'operation': 'junior_kx_2down_21_src39', 'skill_id': 'jh_數學2下_FunctionGraph', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_exercise_005_039', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 5, 'grading': 'objective', 'modes': ('number',)}, {'order': 40, 'operation': 'junior_kx_2down_21_src40', 'skill_id': 'jh_數學2下_FunctionGraph', 'source_anchor_id': 'junior_high_math_jh_2_down_2-1_exercise_006_040', 'source_kind': 'challenge', 'stage': 'assessment', 'assessment_position': 6, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'yes_no', 'A_B_C')})}
OPERATIONS={k:v["order"] for k,v in FORMAL.items()}
_HOST_BY_ORDER={v["order"]:v for v in FORMAL.values()}
SKILLS=tuple(dict.fromkeys(v["skill_id"] for v in FORMAL.values()))
def anchor(order):return _HOST_BY_ORDER[order]["source_anchor_id"]
def skill_for(order):return _HOST_BY_ORDER[order]["skill_id"]
def stage(order):return _HOST_BY_ORDER[order]["stage"]
def mastery_for(order):return _HOST_BY_ORDER[order]["operation"]

def _host_tex(s):
    return _host_re.sub(r"\$([^$]+)\$", lambda m:r"\("+m.group(1)+r"\)", s)

def generate(order,seed):
    row=_HOST_BY_ORDER[order]; payload=_raw_generate(order,seed)
    if payload["component_id"]!=anchor(order) or (payload.get("skill_id") and payload["skill_id"]!=skill_for(order)):raise ValueError("source_binding_mismatch")
    parts=payload["answer_contract"]["parts"]
    if len(parts)!=len(row["modes"]):raise ValueError("part_count_mismatch")
    for part,mode in zip(parts,row["modes"]):
        part["mode"]=mode;part["label"]=_host_tex(part["label"])
        if "choices" not in part:part["input_type"]="number" if mode=="number" else "text"
    stem=_host_tex(payload["question_text"]); payload.update(correct_answer=dict(payload["answer"]),skill_id=skill_for(order),question=stem,question_text=stem,domain_key=DOMAIN_KEY,source_kind=row["stage"],stage=row["stage"],assessment_position=row["assessment_position"],source_order=order,grading=row["grading"],reference_visibility="after_grade",input_mapping={p["key"]:p["label"] for p in parts},visual_spec=None)
    payload["reference_solution"]=[_host_tex(t) if isinstance(t,str) else t for t in payload["reference_solution"]]
    payload["answer_contract"].update(grading=row["grading"],presentation_mode="multiple_inputs")
    visual=payload.pop("visual",None);payload.pop("image",None);payload.pop("svg",None);payload.pop("givens",None);payload.pop("variant",None);payload.pop("seed",None);payload.pop("order",None)
    if visual:
        from core.junior_generated_visual import data_url
        svg=visual.get("svg")
        if not svg:
            uri=visual.get("data_url",visual.get("image_url",""))
            if not uri.startswith("data:image/svg+xml;base64,"):raise ValueError("unexpected_generated_visual")
            svg=base64.b64decode(uri.split(",",1)[1],validate=True).decode("utf8")
        payload["image_base64"]=data_url([{"svg":svg}]);payload["visual_spec"]={"kind":"image","placement":"stem","handwriting_allowed":True,"alt":visual.get("alt",visual.get("alt_text",""))}
    return payload

def build(*,seed,domain_operation,constraints=None):
    if domain_operation not in OPERATIONS:raise ValueError("unknown operation")
    if seed is None:seed=random.SystemRandom().getrandbits(32)
    payload=generate(OPERATIONS[domain_operation],seed)
    return {"domain_operation":domain_operation,"answer":payload["answer"],"givens":{"seed":seed,"source_anchor_id":payload["component_id"]}}

def validate(envelope):
    try:return build(seed=envelope["givens"]["seed"],domain_operation=envelope["domain_operation"])==envelope
    except (KeyError,TypeError,ValueError,AttributeError):return False

def adapt(matrix,*,domain_operation,**_):
    if not isinstance(matrix,dict) or matrix.get("domain_operation")!=domain_operation or not validate(matrix):raise ValueError("wrong_operation_or_candidate_envelope")
    return generate(OPERATIONS[domain_operation],matrix["givens"]["seed"])

def reviewed_order(row):
    from core.junior_kangxuan_originals import entry_for_junior_reviewed_row
    if (row.source_curriculum,row.source_volume,row.source_chapter,row.source_section)!=SCOPE:return None
    try:
        src=_host_json.loads(row.notes or "{}")["question_anchor"];n=src["source_order"]
        if src["publisher"]=="kangxuan" and src["anchor_id"]==anchor(n) and row.skill_id==skill_for(n) and entry_for_junior_reviewed_row(row):return n
    except (KeyError,ValueError,TypeError):return None
    return None

def resolve_catalog(rows):
    mapped={}
    for row in rows:
        n=reviewed_order(row)
        if n is None or n in mapped:return {}
        mapped[n]=row.id
    if set(mapped)!=set(OPERATIONS.values()):return {}
    return {anchor(n):dict(textbook_example_id=mapped[n],source_anchor_id=anchor(n),skill_id=skill_for(n),operation=mastery_for(n),mastery_type=mastery_for(n),stage=stage(n),worksheet_order=_HOST_BY_ORDER[n]["assessment_position"],graded=True) for n in sorted(mapped)}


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
