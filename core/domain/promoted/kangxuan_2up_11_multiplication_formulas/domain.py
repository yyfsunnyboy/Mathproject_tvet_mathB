# -*- coding: utf-8 -*-
"""MathB Gencode V3 candidate: junior high 數學2上 1-1 乘法公式.

Candidate only (no promotion / deployment). Deterministic, standard library only,
exact Fraction / integer arithmetic. Floats are never used for answers.
"""
import base64
import json
import math
import random
import re
import zlib
from fractions import Fraction
from html import escape

SCOPE = ("junior_high", "數學2上", "1 乘法公式與多項式", "1-1 乘法公式")
DOMAIN_KEY = "junior_high.kangxuan_2up_11_multiplication_formulas"
_SEED_NAMESPACE = "junior_kangxuan_2up_11_multiplication_formulas"

_PFX = "junior_high_math_jh_2_up_1-1_"
_SK = {
    "DP": "jh_數學2上_DistributiveProperty",
    "SS": "jh_數學2上_SquareOfSumFormula",
    "SD": "jh_數學2上_SquareOfDifferenceFormula",
    "DS": "jh_數學2上_DifferenceOfSquaresFormula",
    "CA": "jh_數學2上_ComprehensiveApplications",
}
SKILLS = tuple(_SK[k] for k in ("DP", "SS", "SD", "DS", "CA"))

N_, E_, Y_, AB_ = "number", "expression", "yes_no", "A_B"
_IPC, _EX, _TB = "in_class_practice", "textbook_example", "thinking"
_CC, _SA = "concept_check", "section_assessment"
# order, skill, anchor suffix, source kind, stage, assessment position, modes, grading
_ROWS = [
    (1, "DP", "in_class_practice_001_001", _IPC, "advanced", None, (E_, N_, E_, E_, E_), "objective"),
    (2, "DP", "example_001_002", _EX, "basic", None, (N_,), "objective"),
    (3, "DP", "in_class_practice_002_003", _IPC, "advanced", None, (N_,), "objective"),
    (4, "SS", "example_002_004", _EX, "basic", None, (N_,), "objective"),
    (5, "SS", "in_class_practice_003_005", _TB, "advanced", None, (Y_, AB_), "mixed_objective_reference"),
    (6, "SS", "in_class_practice_004_006", _IPC, "advanced", None, (N_, E_, N_, N_, E_, N_), "objective"),
    (7, "SS", "in_class_practice_005_007", _IPC, "advanced", None, (N_, N_, Y_, Y_, Y_), "mixed_objective_reference"),
    (8, "SD", "example_003_008", _EX, "basic", None, (N_,), "objective"),
    (9, "SD", "in_class_practice_006_009", _TB, "advanced", None, (Y_, AB_), "mixed_objective_reference"),
    (10, "SD", "in_class_practice_007_010", _IPC, "advanced", None, (N_, E_, N_, N_, E_, N_), "objective"),
    (11, "SD", "in_class_practice_008_011", _IPC, "advanced", None, (N_, Y_, Y_, Y_), "mixed_objective_reference"),
    (12, "DS", "example_004_012", _EX, "basic", None, (N_,), "objective"),
    (13, "DS", "in_class_practice_009_013", _IPC, "advanced", None, (N_,) * 5, "objective"),
    (14, "DS", "in_class_practice_010_014", _IPC, "advanced", None, (N_,), "objective"),
    (15, "CA", "example_005_015", _EX, "basic", None, (N_,), "objective"),
    (16, "CA", "in_class_practice_011_016", _IPC, "advanced", None, (N_,), "objective"),
    (17, "DP", "in_class_practice_012_017", _CC, "basic", None, (Y_,), "objective"),
    (18, "SS", "in_class_practice_013_018", _CC, "basic", None, (Y_,), "objective"),
    (19, "SD", "in_class_practice_014_019", _CC, "basic", None, (Y_,), "objective"),
    (20, "DS", "in_class_practice_015_020", _CC, "basic", None, (Y_,), "objective"),
    (21, "CA", "exercise_001_021", _SA, "assessment", 1, (AB_, AB_, AB_), "objective"),
    (22, "DP", "exercise_002_022", _SA, "assessment", 2, (N_,), "objective"),
    (23, "CA", "exercise_003_023", _SA, "assessment", 3, (N_,) * 6, "objective"),
    (24, "DS", "exercise_004_024", _SA, "assessment", 4, (E_, N_), "objective"),
    (25, "CA", "exercise_005_025", _SA, "assessment", 5, (N_,), "objective"),
    (26, "CA", "exercise_006_026", "challenge", "assessment", 6, (Y_, Y_, N_), "mixed_objective_reference"),
]

_OP_ROWS = tuple(
    {
        "order": o,
        "operation": "junior_kx_2up_11_src%02d" % o,
        "skill_id": _SK[sk],
        "source_anchor_id": _PFX + suf,
        "source_kind": kind,
        "stage": stg,
        "assessment_position": pos,
        "modes": modes,
        "grading": grading,
    }
    for (o, sk, suf, kind, stg, pos, modes, grading) in _ROWS
)
_BY_ORDER = {op["order"]: op for op in _OP_ROWS}
_BY_NAME = {op["operation"]: op for op in _OP_ROWS}
FORMAL = _BY_NAME
OPERATIONS = {name: op["order"] for name, op in FORMAL.items()}

_CHECK = {
    N_: ("rational_checker", "numeric_equivalence"),
    E_: ("expression_checker", "algebraic_equivalence"),
    Y_: ("text_short_checker", "normalized_string"),
    AB_: ("text_short_checker", "normalized_string"),
}
_CIRC = "①②③④⑤⑥"


def _op(order):
    if isinstance(order, bool) or not isinstance(order, int) or order not in _BY_ORDER:
        raise ValueError("order must be an integer 1..26")
    return _BY_ORDER[order]


def anchor(order):
    return _op(order)["source_anchor_id"]


def skill_for(order):
    return _op(order)["skill_id"]


def stage(order):
    return _op(order)["stage"]


# ---------------------------------------------------------------- helpers
def _fmt(x):
    """Exact text of a rational: integer, terminating decimal, or a/b."""
    x = Fraction(x)
    if x.denominator == 1:
        return str(x.numerator)
    d, k2, k5 = x.denominator, 0, 0
    while d % 2 == 0:
        d //= 2
        k2 += 1
    while d % 5 == 0:
        d //= 5
        k5 += 1
    if d != 1:
        return "%d/%d" % (x.numerator, x.denominator)
    k = max(k2, k5)
    n = abs(x.numerator) * 10 ** k // x.denominator
    s = str(n).rjust(k + 1, "0")
    return ("-" if x < 0 else "") + s[:-k] + "." + s[-k:]


def _bl(i):
    return r"\boxed{\text{%s}}" % _CIRC[i]


def _poly(var, terms):
    """terms: [(coef, power)] -> python-evaluable string."""
    out = ""
    for c, p in terms:
        if c == 0:
            continue
        mag = abs(c)
        if p == 0:
            body = str(mag)
        else:
            v = var if p == 1 else "%s**%d" % (var, p)
            body = v if mag == 1 else "%d*%s" % (mag, v)
        out += ("-" if c < 0 else ("+" if out else "")) + body
    return out


def _tex(py):
    s = re.sub(r"\*\*(\d+)", r"^{\1}", py)
    s = re.sub(r"(?<=\d)\*(?=\d)", r"\\times ", s)
    return s.replace("*", "")


def _eval(py, var, v):
    return eval(py, {"__builtins__": {}}, {var: Fraction(v)})


def _ident(var, lhs, rhs):
    return all(_eval(lhs, var, v) == _eval(rhs, var, v) for v in range(-3, 6))


def _claim(var, lhs, rhs, kind=""):
    return {"var": var, "lhs": lhs, "rhs": rhs, "kind": kind,
            "truth": _ident(var, lhs, rhs), "tex": _tex(lhs) + "=" + _tex(rhs)}


def _yn(b):
    return "是" if b else "否"


def _svg(w, h, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" '
            'role="img"><rect width="100%%" height="100%%" fill="#ffffff"/>%s</svg>' % (w, h, w, h, body))


def _txt(x, y, t, size=16, extra=""):
    return ('<text x="%s" y="%s" font-size="%d" text-anchor="middle" font-family="sans-serif" '
            'fill="#1a1a1a"%s>%s</text>' % (x, y, size, extra, escape(str(t))))


def _visual(svg, alt):
    uri = "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return {"kind": "image", "image_url": uri, "alt": alt}


def _res(stem, answers, ref, params, labels=None, visual=None):
    return {"stem": stem, "answers": [str(a) for a in answers], "ref": ref,
            "params": params, "labels": labels, "visual": visual}


# ---------------------------------------------------------------- generators
def _g1(r):
    k = r.randint(2, 30)
    stem = ("下圖由一個邊長為 $t$ 的正方形與一個長 $t$、寬 $%d$ 的長方形拼成大長方形（$t>0$），"
            "大長方形的長為 $t+%d$、寬為 $t$。請依序填入①～⑤：\n"
            r"$(t+%d)\times t=%s\times t+%s\times %s=%s+%s$"
            % (k, k, k, _bl(0), _bl(1), _bl(2), _bl(3), _bl(4)))
    tp, kw = 170, 40 + 4 * k
    body = ('<rect x="40" y="40" width="%d" height="%d" fill="#cfe8ff" stroke="#333" stroke-width="2"/>' % (tp, tp)
            + '<rect x="%d" y="40" width="%d" height="%d" fill="#ffe8b3" stroke="#333" stroke-width="2"/>' % (40 + tp, kw, tp)
            + _txt(40 + tp // 2, 30, "t") + _txt(40 + tp + kw // 2, 30, k) + _txt(24, 130, "t")
            + '<line x1="40" y1="%d" x2="%d" y2="%d" stroke="#333" stroke-width="1.5"/>' % (tp + 60, 40 + tp + kw, tp + 60)
            + _txt(40 + (tp + kw) // 2, tp + 82, "t+%d" % k))
    vis = _visual(_svg(tp + kw + 80, tp + 100, body), "長方形被切成邊長 t 的正方形與寬 %d 的長方形" % k)
    ans = ["t", str(k), "t", "t^2", "%dt" % k]
    ref = ["$(t+%d)\\times t=t\\times t+%d\\times t=t^{2}+%dt$" % (k, k, k)]
    return _res(stem, ans, ref, {"k": k}, visual=vis)


def _g2(r):
    R1, R2 = r.choice(range(20, 100, 10)), r.choice(range(100, 600, 100))
    sg, d1, d2 = r.choice((1, -1)), r.randint(1, 4), r.randint(1, 4)
    a, b = R1 + sg * d1, R2 + sg * d2
    stem = "利用分配律計算 $%d\\times %d$ 的值。（提示：可把 $%d$ 看成 $%d%+d$。）" % (a, b, a, R1, sg * d1)
    ref = ["$%d\\times %d=(%d%+d)\\times %d=%d%+d=%d$" % (a, b, R1, sg * d1, b, R1 * b, sg * d1 * b, a * b)]
    return _res(stem, [a * b], ref, {"a": a, "b": b, "R1": R1, "R2": R2})


def _g3(r):
    R1 = r.choice(range(30, 100, 10))
    R2 = r.choice([x for x in list(range(20, 100, 10)) + [100, 200, 300] if x != R1])
    d1, d2 = r.randint(1, 4), r.randint(1, 4)
    a, b = R1 - d1, R2 + d2
    stem = "利用分配律計算 $%d\\times %d$ 的值。（一個因數略小於 $%d$，另一個略大於 $%d$。）" % (a, b, R1, R2)
    ref = ["$%d\\times %d=(%d-%d)\\times(%d+%d)=%d+%d-%d-%d=%d$"
           % (a, b, R1, d1, R2, d2, R1 * R2, R1 * d2, d1 * R2, d1 * d2, a * b)]
    return _res(stem, [a * b], ref, {"a": a, "b": b, "R1": R1, "R2": R2})


def _g4(r):
    B, d = r.choice(range(20, 201, 10)), r.randint(1, 9)
    stem = "利用和的平方公式計算 $(%d+%d)^2$ 的值。" % (B, d)
    n = B + d
    ref = ["$(%d+%d)^2=%d^2+2\\times %d\\times %d+%d^2=%d$" % (B, d, B, B, d, d, n * n)]
    return _res(stem, [n * n], ref, {"B": B, "d": d})


def _g8(r):
    B, d = r.choice(range(20, 201, 10)), r.randint(1, 9)
    stem = "利用差的平方公式計算 $(%d-%d)^2$ 的值。" % (B, d)
    n = B - d
    ref = ["$(%d-%d)^2=%d^2-2\\times %d\\times %d+%d^2=%d$" % (B, d, B, B, d, d, n * n)]
    return _res(stem, [n * n], ref, {"B": B, "d": d})


def _pair_think(r, sign):
    """sign=+1 sum decomposition, -1 difference decomposition."""
    R = r.choice(range(50, 201, 10))
    d = r.randint(1, 9)
    N = R + sign * d
    while True:
        e = r.randint(3, 9)
        c = N - sign * e
        if c % 10 != 0 and c > 0:
            break
    round_first = r.choice([True, False])
    s_r = "(%d%s%d)^2" % (R, "+" if sign > 0 else "-", d)
    s_o = "(%d%s%d)^2" % (c, "+" if sign > 0 else "-", e)
    first, second = (s_r, s_o) if round_first else (s_o, s_r)
    name = "和" if sign > 0 else "差"
    stem = ("正整數 $%d$ 可以拆成「%s」，也可以拆成「%s」。\n"
            "①（兩種拆法求出的平方值是否相同）$%d^2$ 以 $%s$ 與 $%s$ 計算，結果是否相同？\n"
            "②（哪一種拆法用%s的平方公式比較容易算）A：$%s$；B：$%s$。請選出較容易計算的拆法。\n"
            "（可另外簡述理由，不計分。）"
            % (N, "%d%s%d" % (R, "＋" if sign > 0 else "－", d), "%d%s%d" % (c, "＋" if sign > 0 else "－", e),
               N, first, second, name, first, second))
    letter = "A" if round_first else "B"
    ref = ["兩種拆法表示的是同一個數 $%d$，所以平方值相同，都是 $%d$。" % (N, N * N),
           "選 %s：底數 $%d$ 是整十（整百）數，$%d^2$ 與 $2\\times %d\\times %d$ 都好算。" % (letter, R, R, R, d)]
    params = {"N": N, "R": R, "d": d, "c": c, "e": e, "sign": sign, "round_letter": letter}
    return _res(stem, ["是", letter], ref, params,
                labels=["① 兩種拆法的平方值是否相同", "② 較容易的拆法（A 或 B）"])


def _g5(r):
    return _pair_think(r, 1)


def _g9(r):
    return _pair_think(r, -1)


def _blank_sq(r, sign):
    B = r.choice(range(20, 201, 10))
    d = r.randint(1, 9)
    N = B + sign * d
    op = "+" if sign > 0 else "-"
    stem = ("已知 $%d=%d%s$（一個正整數），利用乘法公式求 $%d^2$。請依序填入①～⑥：\n"
            "$%d^2=(%d%s%s)^2=%s%s2\\times %s\\times %s+%s=%s$"
            % (N, B, op, N, N, B, op, _bl(0), _bl(1), op, _bl(2), _bl(3), _bl(4), _bl(5)))
    stem = stem.replace("%d=%d%s$" % (N, B, op), "%d=%d%s\\square$" % (N, B, op))
    ans = [d, "%d^2" % B, B, d, "%d^2" % d, N * N]
    ref = ["$%d^2=(%d%s%d)^2=%d^2%s2\\times %d\\times %d+%d^2=%d$" % (N, B, op, d, B, op, B, d, d, N * N)]
    return _res(stem, ans, ref, {"B": B, "d": d, "N": N, "sign": sign})


def _g6(r):
    return _blank_sq(r, 1)


def _g10(r):
    return _blank_sq(r, -1)


def _g7(r):
    B, d = r.choice(range(20, 101, 10)), r.randint(1, 9)
    vs, ms = r.sample("xyab", 3), r.sample(range(2, 10), 3)
    kinds = ["correct", "missing", "coef"]
    r.shuffle(kinds)
    claims = []
    for v, m, k in zip(vs, ms, kinds):
        if k == "correct":
            rhs = _poly(v, [(1, 2), (2 * m, 1), (m * m, 0)])
        elif k == "missing":
            rhs = _poly(v, [(1, 2), (m * m, 0)])
        else:
            rhs = _poly(v, [(1, 2), (r.choice([m, 2, 3 * m]), 1), (m * m, 0)])
        c = _claim(v, "(%s+%d)**2" % (v, m), rhs, k)
        c["m"] = m
        assert c["truth"] == (k == "correct")
        claims.append(c)
    stem = ("(一) 逆用和的平方公式：$%d^2+2\\times %d\\times %d+%d^2=(%d+%s)^2=%s$，請填入①、②。\n"
            "(二) 判斷下列等式是否成立（成立選「是」，否則選「否」；可另寫更正，不計分）：\n"
            % (B, B, d, d, B, _bl(0), _bl(1)))
    for i, c in enumerate(claims):
        stem += "%s $%s$\n" % (_CIRC[2 + i], c["tex"])
    ans = [d, (B + d) ** 2] + [_yn(c["truth"]) for c in claims]
    ref = ["$%d^2+2\\times %d\\times %d+%d^2=(%d+%d)^2=%d$" % (B, B, d, d, B, d, (B + d) ** 2)]
    for i, c in enumerate(claims):
        v, m = c["var"], c["m"]
        ref.append("%s %s；正確：$(%s+%d)^2=%s$" % (_CIRC[2 + i], "成立" if c["truth"] else "不成立", v, m,
                                                _tex(_poly(v, [(1, 2), (2 * m, 1), (m * m, 0)]))))
    labels = ["① 括號內的數", "② 計算結果"] + ["%s 等式是否成立" % _CIRC[2 + i] for i in range(3)]
    return _res(stem.rstrip("\n"), ans, ref, {"B": B, "d": d, "claims": claims}, labels=labels)


def _g11(r):
    B, d = r.choice(range(20, 101, 10)), r.randint(1, 9)
    vs, ms = r.sample("xyab", 3), r.sample(range(2, 10), 3)
    kinds = ["correct", "confuse", "wrongsign"]
    r.shuffle(kinds)
    claims = []
    for v, m, k in zip(vs, ms, kinds):
        if k == "correct":
            rhs = _poly(v, [(1, 2), (-2 * m, 1), (m * m, 0)])
        elif k == "confuse":
            rhs = _poly(v, [(1, 2), (-m * m, 0)])
        else:
            rhs = _poly(v, [(1, 2), (-2 * m, 1), (-m * m, 0)])
        c = _claim(v, "(%s-%d)**2" % (v, m), rhs, k)
        c["m"] = m
        assert c["truth"] == (k == "correct")
        claims.append(c)
    stem = ("(一) 逆用差的平方公式：$%d^2-2\\times %d\\times %d+%d^2=(%d-%d)^2=%s$，請填入①。\n"
            "(二) 判斷下列等式是否成立（成立選「是」，否則選「否」；可另寫更正，不計分）：\n"
            % (B, B, d, d, B, d, _bl(0)))
    for i, c in enumerate(claims):
        stem += "%s $%s$\n" % (_CIRC[1 + i], c["tex"])
    ans = [(B - d) ** 2] + [_yn(c["truth"]) for c in claims]
    ref = ["$%d^2-2\\times %d\\times %d+%d^2=(%d-%d)^2=%d$" % (B, B, d, d, B, d, (B - d) ** 2)]
    for i, c in enumerate(claims):
        v, m = c["var"], c["m"]
        ref.append("%s %s；正確：$(%s-%d)^2=%s$" % (_CIRC[1 + i], "成立" if c["truth"] else "不成立", v, m,
                                                _tex(_poly(v, [(1, 2), (-2 * m, 1), (m * m, 0)]))))
    labels = ["① 計算結果"] + ["%s 等式是否成立" % _CIRC[1 + i] for i in range(3)]
    return _res(stem.rstrip("\n"), ans, ref, {"B": B, "d": d, "claims": claims}, labels=labels)


def _g12(r):
    R, d = r.choice(range(20, 501, 10)), r.randint(1, 9)
    a, b = R - d, R + d
    stem = "利用平方差公式計算 $%d\\times %d$ 的值。" % (a, b)
    ref = ["$%d\\times %d=(%d-%d)(%d+%d)=%d^2-%d^2=%d$" % (a, b, R, d, R, d, R, d, a * b)]
    return _res(stem, [a * b], ref, {"R": R, "d": d, "a": a, "b": b})


def _g13(r):
    R, d = r.choice(range(20, 201, 10)), r.randint(1, 9)
    a, b = R - d, R + d
    stem = ("$%d$ 與 $%d$ 是以 $%d$ 為中心的兩個數。請依序填入①～⑤：\n"
            "$%d\\times %d=(%d-%s)\\times(%d+%s)=%s^2-%s^2=%s$"
            % (a, b, R, a, b, R, _bl(0), R, _bl(1), _bl(2), _bl(3), _bl(4)))
    ref = ["$%d\\times %d=(%d-%d)(%d+%d)=%d^2-%d^2=%d$" % (a, b, R, d, R, d, R, d, a * b)]
    return _res(stem, [d, d, R, d, a * b], ref, {"R": R, "d": d, "a": a, "b": b})


def _g14(r):
    S = 100 * r.randint(4, 12)
    D = 2 * r.randint(1, 20)
    A, B = (S + D) // 2, (S - D) // 2
    stem = "利用乘法公式計算 $%d^2-%d^2$ 的值。" % (A, B)
    ref = ["$%d^2-%d^2=(%d+%d)(%d-%d)=%d\\times %d=%d$" % (A, B, A, B, A, B, S, D, S * D)]
    return _res(stem, [A * A - B * B], ref, {"A": A, "B": B})


def _g15(r):
    s = r.randint(5, 20)
    w = Fraction(r.choice([k for k in range(1, 100) if k % 10]), 10)
    stem = ("如圖，邊長 $%d$ 公分的正方形（淺色），在右側與下側各加上一條寬 $%s$ 公分的長條，"
            "新增的 L 形（深色）與原正方形合成一個較大的正方形。求較大正方形的面積是多少平方公分？"
            % (s, _fmt(w)))
    wp = max(14, min(60, int(Fraction(160) * w / s)))
    body = ('<rect x="40" y="40" width="160" height="160" fill="#e8f3ff" stroke="#333" stroke-width="2"/>'
            '<path d="M200 40 H%d V%d H40 V200 H200 Z" fill="#7fb3e6" stroke="#333" stroke-width="2"/>'
            % (200 + wp, 200 + wp)
            + _txt(120, 30, "%d 公分" % s) + _txt(200 + wp // 2, 30, "%s" % _fmt(w), 13)
            + _txt(120, 125, "原正方形", 15))
    vis = _visual(_svg(300, 300, body), "正方形外側加上 L 形長條")
    area = (s + w) ** 2
    ref = ["大正方形邊長為 $%d+%s=%s$ 公分。" % (s, _fmt(w), _fmt(s + w)),
           "面積 $(%d+%s)^2=%s$ 平方公分。" % (s, _fmt(w), _fmt(area))]
    return _res(stem, [_fmt(area)], ref, {"s": s, "w": w}, visual=vis)


def _g16(r):
    S = r.randint(10, 40)
    W = r.choice([x for x in range(50, 501, 5) if x % 100])
    w = Fraction(W, 100)
    stem = ("如圖，邊長 $%d$ 公尺的正方形廣場，上側與左側各鋪設一條寬 $%d$ 公分的步道（L 形，灰色），"
            "其餘為草地。求草地面積是多少平方公尺？（$1$ 公尺 $=100$ 公分）" % (S, W))
    wp = max(10, min(60, int(Fraction(200) * w / S)))
    body = ('<rect x="40" y="40" width="200" height="200" fill="#d8f0d0" stroke="#333" stroke-width="2"/>'
            '<path d="M40 40 H240 V%d H%d V240 H40 Z" fill="#bbbbbb" stroke="#333" stroke-width="2"/>'
            % (40 + wp, 40 + wp)
            + _txt(140, 30, "%d 公尺" % S) + _txt(140, 150, "草地", 18)
            + _txt(140, 275, "步道寬 %d 公分" % W))
    vis = _visual(_svg(280, 300, body), "正方形廣場上側與左側有 L 形步道")
    area = (S - w) ** 2
    ref = ["$%d$ 公分 $=%s$ 公尺。" % (W, _fmt(w)),
           "草地為邊長 $%d-%s=%s$ 公尺的正方形，面積 $%s$ 平方公尺。" % (S, _fmt(w), _fmt(S - w), _fmt(area))]
    return _res(stem, [_fmt(area)], ref, {"S": S, "W": W}, visual=vis)


def _g17(r):
    v = r.choice("xyab")
    a, b, c, d = [r.randint(1, 6) for _ in range(4)]
    lhs = "(%s)*(%s)" % (_poly(v, [(a, 1), (b, 0)]), _poly(v, [(c, 1), (d, 0)]))
    good = _poly(v, [(a * c, 2), (a * d + b * c, 1), (b * d, 0)])
    bad = [_poly(v, [(a * c, 2), (b * d, 0)]), _poly(v, [(a * c, 2), (a * d, 1), (b * d, 0)]),
           _poly(v, [(a * c, 2), (a * c + b * d, 1), (b * d, 0)])]
    bad = [x for x in bad if not _ident(v, lhs, x)]
    rhs = good if r.choice([True, False]) else r.choice(bad)
    cl = _claim(v, lhs, rhs)
    stem = "判斷下列等式是否恆成立（成立選「是」，不成立選「否」）：\n$%s$" % cl["tex"]
    ref = ["正確展開：$%s=%s$，所以此等式%s。" % (_tex(lhs), _tex(good), "成立" if cl["truth"] else "不成立")]
    return _res(stem, [_yn(cl["truth"])], ref, {"claim": cl})


def _claim_pick(r, lhs, v, trues, falses):
    pool = [t for t in trues if _ident(v, lhs, t)] if r.choice([True, False]) else \
        [f for f in falses if not _ident(v, lhs, f)]
    return r.choice(pool)


def _single_claim(r, kind):
    v, m = r.choice("xyab"), r.randint(2, 9)
    if kind == 18:
        lhs = "(%s+%d)**2" % (v, m)
        trues = ["(%d+%s)**2" % (m, v), _poly(v, [(m * m, 0), (2 * m, 1), (1, 2)]), _poly(v, [(1, 2), (2 * m, 1), (m * m, 0)])]
        falses = ["(%d-%s)**2" % (m, v), _poly(v, [(m * m, 0), (1, 2)]), _poly(v, [(m * m, 0), (m, 1), (1, 2)])]
        good = _poly(v, [(1, 2), (2 * m, 1), (m * m, 0)])
    elif kind == 19:
        lhs = "(%s-%d)**2" % (v, m)
        trues = ["(%d-%s)**2" % (m, v), _poly(v, [(1, 2), (-2 * m, 1), (m * m, 0)])]
        falses = [_poly(v, [(1, 2), (-m * m, 0)]), "(%s+%d)*(%s-%d)" % (v, m, v, m),
                  _poly(v, [(1, 2), (2 * m, 1), (m * m, 0)]), _poly(v, [(1, 2), (-2 * m, 1), (-m * m, 0)])]
        good = _poly(v, [(1, 2), (-2 * m, 1), (m * m, 0)])
    else:
        lhs = "(%s+%d)*(%s-%d)" % (v, m, v, m)
        trues = [_poly(v, [(1, 2), (-m * m, 0)]), "(%s-%d)*(%s+%d)" % (v, m, v, m)]
        falses = [_poly(v, [(1, 2), (m * m, 0)]), _poly(v, [(1, 2), (-2 * m, 1), (m * m, 0)]), "(%s+%d)**2" % (v, m)]
        good = _poly(v, [(1, 2), (-m * m, 0)])
    cl = _claim(v, lhs, _claim_pick(r, lhs, v, trues, falses))
    stem = "判斷下列等式是否恆成立（成立選「是」，不成立選「否」）：\n$%s$" % cl["tex"]
    ref = ["正確結果：$%s=%s$，所以此等式%s。" % (_tex(lhs), _tex(good), "成立" if cl["truth"] else "不成立")]
    return _res(stem, [_yn(cl["truth"])], ref, {"claim": cl})


def _g18(r):
    return _single_claim(r, 18)


def _g19(r):
    return _single_claim(r, 19)


def _g20(r):
    return _single_claim(r, 20)


def _g21(r):
    vs, ms = r.sample("xyab", 3), r.sample(range(2, 10), 3)
    kinds = ["sum", "diff", "conj"]
    names = {"sum": "和的平方", "diff": "差的平方", "conj": "兩數和與差的乘積"}
    subs, ans, ref = [], [], []
    stem = "下列各小題中，A、B 兩式只有一個與題目的式子恆等，請分別選出（各小題獨立作答）：\n"
    for i, (k, v, m) in enumerate(zip(kinds, vs, ms)):
        if k == "sum":
            lhs, good = "(%s+%d)**2" % (v, m), [(1, 2), (2 * m, 1), (m * m, 0)]
            bads = [[(1, 2), (m * m, 0)], [(1, 2), (m, 1), (m * m, 0)], [(1, 2), (2 * m, 1), (-m * m, 0)]]
        elif k == "diff":
            lhs, good = "(%s-%d)**2" % (v, m), [(1, 2), (-2 * m, 1), (m * m, 0)]
            bads = [[(1, 2), (-m * m, 0)], [(1, 2), (2 * m, 1), (m * m, 0)], [(1, 2), (-2 * m, 1), (-m * m, 0)]]
        else:
            lhs, good = "(%s+%d)*(%s-%d)" % (v, m, v, m), [(1, 2), (-m * m, 0)]
            bads = [[(1, 2), (m * m, 0)], [(1, 2), (-2 * m, 1), (m * m, 0)], [(1, 2), (2 * m, 1), (m * m, 0)]]
        g = _poly(v, good)
        b = r.choice([_poly(v, t) for t in bads if not _ident(v, lhs, _poly(v, t))])
        letter = r.choice("AB")
        opts = {letter: g, ("B" if letter == "A" else "A"): b}
        stem += "(%d) %s：$%s$ 等於哪一個？\n　A．$%s$\n　B．$%s$\n" % (i + 1, names[k], _tex(lhs), _tex(opts["A"]), _tex(opts["B"]))
        subs.append({"kind": k, "var": v, "lhs": lhs, "options": opts, "correct": letter})
        ans.append(letter)
        ref.append("(%d) 選 %s：$%s=%s$" % (i + 1, letter, _tex(lhs), _tex(g)))
    return _res(stem.rstrip("\n"), ans, ref, {"subs": subs}, labels=["第(1)小題", "第(2)小題", "第(3)小題"])


def _g22(r):
    a, c = r.randint(2, 9), r.randint(2, 9)
    f, g = Fraction(1, r.choice([2, 3, 4, 5])), Fraction(1, r.choice([2, 3, 4, 5]))

    def mx(w, q):
        return "%d\\frac{%d}{%d}" % (w, q.numerator, q.denominator)
    stem = "計算 $%s\\times %s$ 的值（以最簡分數或小數表示）。" % (mx(a, f), mx(c, g))
    val = (a + f) * (c + g)
    ref = ["$(%d+%s)(%d+%s)=%d+%s+%s+%s=%s$"
           % (a, _fmt(f), c, _fmt(g), a * c, _fmt(a * g), _fmt(c * f), _fmt(f * g), _fmt(val))]
    return _res(stem, [_fmt(val)], ref, {"a": a, "f": f, "c": c, "g": g})


def _g23(r):
    p1 = (r.choice(range(20, 101, 10)), r.randint(1, 9))
    p2 = (r.choice(range(20, 101, 10)), r.randint(1, 9))
    p3 = (r.choice(range(20, 101, 10)), r.randint(1, 9))
    p4 = (r.choice(range(20, 101, 10)), r.randint(1, 9))
    p5 = (r.choice(range(20, 301, 10)), r.randint(1, 9))
    A = r.randint(60, 99)
    p6 = (A, r.randint(20, A - 5))
    (b1, d1), (b2, d2), (b3, d3), (b4, d4), (R, d5), (A, B) = p1, p2, p3, p4, p5, p6
    items = [
        "$(%d+%d)^2$" % (b1, d1),
        "$%d^2+2\\times %d\\times %d+%d^2$" % (b2, b2, d2, d2),
        "$(%d-%d)^2$" % (b3, d3),
        "$%d^2-2\\times %d\\times %d+%d^2$" % (b4, b4, d4, d4),
        "$%d\\times %d$" % (R - d5, R + d5),
        "$%d^2-%d^2$" % (A, B),
    ]
    vals = [(b1 + d1) ** 2, (b2 + d2) ** 2, (b3 - d3) ** 2, (b4 - d4) ** 2, (R - d5) * (R + d5), A * A - B * B]
    stem = "請利用乘法公式計算下列六題，並依序填入各欄：\n" + "\n".join("(%d) %s" % (i + 1, t) for i, t in enumerate(items))
    ref = ["(%d) %s $=%d$" % (i + 1, t, v) for i, (t, v) in enumerate(zip(items, vals))]
    return _res(stem, vals, ref, {"p1": p1, "p2": p2, "p3": p3, "p4": p4, "p5": p5, "p6": p6},
                labels=["第(%d)小題" % (i + 1) for i in range(6)])


def _g24(r):
    k = r.randint(2, 12)
    C = r.randint(31, 99)
    stem = ("(1) 化簡 $(a+%d)(a-%d)-a^2$，結果是一個常數，請填入①。\n"
            "(2) 利用 (1) 的想法，計算 $(%d+%d)(%d-%d)-%d^2$ 的值，請填入②。" % (k, k, C, k, C, k, C))
    ref = ["(1) $(a+%d)(a-%d)-a^2=a^2-%d-a^2=-%d$" % (k, k, k * k, k * k),
           "(2) $(%d+%d)(%d-%d)-%d^2=%d^2-%d^2-%d^2=-%d$" % (C, k, C, k, C, C, k, C, k * k)]
    return _res(stem, ["-%d" % (k * k), -k * k], ref, {"k": k, "C": C}, labels=["① 化簡結果", "② 計算結果"])


def _g25(r):
    L = r.randint(8, 30)
    s = r.randint(2, math.isqrt(L * L // 2))
    assert 2 * s * s <= L * L and s < L
    stem = ("如圖，大正方形的邊長為 $%d$ 公分，內部有一個邊長為 $%d$ 公分的小正方形（轉了一個角度，"
            "四個頂點都在大正方形內），灰藍色部分為兩正方形之間的區域。求灰藍色部分的面積是多少平方公分？" % (L, s))
    hd = math.isqrt((120 * s) ** 2 * 10 ** 6 // (2 * L * L)) // 1000
    cx = cy = 160
    pts = [(cx, cy - hd), (cx + hd, cy), (cx, cy + hd), (cx - hd, cy)]
    poly = " ".join("%d,%d" % p for p in pts)
    mx, my = cx + hd // 2 + 11, cy - hd // 2 - 11
    body = ('<path d="M40 40 H280 V280 H40 Z M%d,%d L%d,%d L%d,%d L%d,%d Z" fill="#9ecae1" fill-rule="evenodd" '
            'stroke="#333" stroke-width="2"/>' % (pts[0] + pts[1] + pts[2] + pts[3])
            + '<polygon points="%s" fill="none" stroke="#333" stroke-width="2"/>' % poly
            + _txt(160, 30, "%d 公分" % L) + _txt(mx, my, "%d" % s, 21, ' transform="rotate(45 %d %d)"' % (mx, my)))
    vis = _visual(_svg(320, 310, body), "大正方形內有一個轉動的小正方形")
    ans = L * L - s * s
    ref = ["灰藍色面積 $=%d^2-%d^2=(%d+%d)(%d-%d)=%d$ 平方公分。" % (L, s, L, s, L, s, ans)]
    return _res(stem, [ans], ref, {"L": L, "s": s}, visual=vis)


def _g26(r):
    B, d = r.choice(range(20, 101, 10)), r.randint(1, 9)
    N = B - d
    sols = {
        "confuse": ("%d^2-%d^2" % (B, d), B * B - d * d, "把差的平方誤當成平方差"),
        "omit": ("%d^2-%d\\times %d+%d^2" % (B, B, d, d), B * B - B * d + d * d, "漏掉乘積項的係數 2"),
    }
    order = ["confuse", "omit"]
    r.shuffle(order)
    stem = "下面是 $%d^2$ 的兩位同學的算法（$%d=%d-%d$）：\n" % (N, N, B, d)
    ref = []
    for nm, key in zip(("甲", "乙"), order):
        mid, val, why = sols[key]
        stem += "%s：(1) $%d^2=(%d-%d)^2$　(2) $=%s$　(3) $=%d$\n" % (nm, N, B, d, mid, val)
        ref.append("%s：第 (2) 式最先出錯（%s）。" % (nm, why))
    stem += "請判斷甲、乙兩位同學的算法是否正確（正確選「是」，不正確選「否」），並填入 $%d^2$ 的正確值。" % N
    ref.append("正確：$(%d-%d)^2=%d^2-2\\times %d\\times %d+%d^2=%d$" % (B, d, B, B, d, d, N * N))
    return _res(stem, ["否", "否", N * N], ref, {"B": B, "d": d, "order": order},
                labels=["甲的算法是否正確", "乙的算法是否正確", "正確的值"])


_GEN = {1: _g1, 2: _g2, 3: _g3, 4: _g4, 5: _g5, 6: _g6, 7: _g7, 8: _g8, 9: _g9, 10: _g10,
        11: _g11, 12: _g12, 13: _g13, 14: _g14, 15: _g15, 16: _g16, 17: _g17, 18: _g18,
        19: _g19, 20: _g20, 21: _g21, 22: _g22, 23: _g23, 24: _g24, 25: _g25, 26: _g26}


# ---------------------------------------------------------------- public API
def _seed(seed):
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an integer")
    return seed


def _spec(order, seed):
    op = _op(order)
    seed = _seed(seed)
    r = random.Random("%s|%d|%d" % (_SEED_NAMESPACE, order, seed))
    res = _GEN[order](r)
    assert len(res["answers"]) == len(op["modes"])
    return res


def generate(order, seed):
    op = _op(order)
    sp = _spec(order, seed)
    modes = op["modes"]
    labels = sp["labels"] or ["空格" + _CIRC[i] for i in range(len(modes))]
    parts, answer = [], {}
    for i, (mode, lab, a) in enumerate(zip(modes, labels, sp["answers"])):
        key = "part_%d" % (i + 1)
        chk, eq = _CHECK[mode]
        p = {"key": key, "label": lab, "mode": mode, "checker": chk, "checker_key": chk, "equivalence_type": eq}
        if mode == Y_:
            p.update(input_type="select", choices=["是", "否"])
        elif mode == AB_:
            p.update(input_type="select", choices=["A", "B"])
        else:
            p.update(input_type="number" if mode == N_ else "text")
        parts.append(p)
        answer[key] = a
    payload = {
        "question_text": sp["stem"],
        "question": sp["stem"],
        "correct_answer": dict(answer),
        "answer": answer,
        "answer_type": "multi_part",
        "presentation_mode": "multiple_inputs",
        "component_id": op["source_anchor_id"],
        "problem_type_id": op["operation"],
        "source_kind": op["stage"],
        "variation_available": True,
        "handwriting_allowed": True,
        "answer_contract": {"answer_type": "multi_part", "checker": "multi_part_answer_checker",
                            "parts": parts, "grading": op["grading"], "presentation_mode": "multiple_inputs"},
        "reference_solution": sp["ref"],
        "reference_visibility": "after_grade",
        "input_mapping": {p["key"]: p["label"] for p in parts},
        "domain_key": DOMAIN_KEY,
        "skill_id": op["skill_id"],
        "stage": op["stage"],
        "assessment_position": op["assessment_position"],
        "source_order": order,
        "grading": op["grading"],
        "visual_spec": sp["visual"],
    }
    if order==1:
        labels=["① 左側寬","② 右側寬","③ 高","④ 左側面積","⑤ 右側面積"]
        for part,label in zip(parts,labels):part["label"]=label
        payload["input_mapping"]={p["key"]:p["label"] for p in parts}
    if sp["visual"]:
        from core.junior_generated_visual import data_url
        uri=sp["visual"]["image_url"]
        if not isinstance(uri,str) or not uri.startswith("data:image/svg+xml;base64,"): raise ValueError("unexpected_generated_visual")
        svg=base64.b64decode(uri.split(",",1)[1],validate=True).decode("utf8")
        payload["image_base64"]=data_url([{"svg":svg}])
        payload["visual_spec"]={"kind":"image","placement":"stem","handwriting_allowed":True,"alt":sp["visual"].get("alt","")}

    return payload


def build(*, seed, domain_operation, constraints=None):
    if domain_operation not in _BY_NAME:
        raise ValueError("unknown domain_operation")
    op = _BY_NAME[domain_operation]
    seed = random.SystemRandom().getrandbits(32) if seed is None else seed
    payload = generate(op["order"], seed)
    return {"domain_operation": domain_operation, "answer": payload["answer"],
            "givens": {"seed": seed, "source_anchor_id": op["source_anchor_id"]}}


def validate(envelope):
    try:
        op = _BY_NAME[envelope["domain_operation"]]
        givens = envelope["givens"]
        if givens["source_anchor_id"] != op["source_anchor_id"]:
            return False
        return build(seed=givens["seed"], domain_operation=envelope["domain_operation"]) == envelope
    except (KeyError, TypeError, ValueError, AttributeError):
        return False


def adapt(matrix, *, domain_operation, **_):
    if not isinstance(matrix,dict) or matrix.get("domain_operation")!=domain_operation or not validate(matrix):
        raise ValueError("wrong_operation_or_candidate_envelope")
    return generate(OPERATIONS[domain_operation], matrix["givens"]["seed"])


def mastery_for(order):
    return _op(order)["operation"]


def reviewed_order(row):
    from core.junior_kangxuan_originals import entry_for_junior_reviewed_row
    if (row.source_curriculum,row.source_volume,row.source_chapter,row.source_section)!=SCOPE:return None
    try:
        source=json.loads(row.notes or "{}")["question_anchor"];order=source["source_order"]
        if source["publisher"]=="kangxuan" and source["anchor_id"]==anchor(order) and row.skill_id==skill_for(order) and entry_for_junior_reviewed_row(row):return order
    except (KeyError,ValueError,TypeError):return None
    return None


def resolve_catalog(rows):
    mapped={}
    for row in rows:
        n=reviewed_order(row)
        if n is None or n in mapped:return {}
        mapped[n]=row.id
    if set(mapped)!=set(OPERATIONS.values()):return {}
    return {anchor(n):dict(textbook_example_id=mapped[n],source_anchor_id=anchor(n),skill_id=skill_for(n),operation=mastery_for(n),mastery_type=mastery_for(n),stage=stage(n),worksheet_order=_op(n)["assessment_position"],graded=True) for n in sorted(mapped)}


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
