# -*- coding: utf-8 -*-
"""Candidate generator for junior_kangxuan_2down_11_arithmetic_sequences (1-1 等差數列).

Standalone, standard library only, no file/network access.
Public API: generate(order, seed), build(*, seed, domain_operation, constraints=None),
validate(envelope), adapt(matrix, *, domain_operation, **_).

All arithmetic is exact (fractions.Fraction). All randomness comes from a
random.Random seeded from sha256(domain|operation|seed), so every call is
deterministic. Question text is Traditional Chinese with inline LaTeX ($...$).
Answers are never placed in the question text, choices or figures.

Notes on conventions chosen where the contract is open:
  * correct_answer is a copy of the answer dict (part_1..part_n).
  * source_kind carries the stage value (basic / advanced / assessment); the
    textbook kind is not exported.
  * checker_key repeats the checker name.
  * Expression answers use plain "2*a-d" / "3*sqrt(2)" syntax.
  * Op 7 follows the task override: four independent A/B/C parts.
"""
from __future__ import annotations

import base64
import hashlib
import math
import random
from fractions import Fraction as F

DOMAIN_KEY = "junior_kangxuan_2down_11_arithmetic_sequences"
_ANCHOR_PREFIX = "junior_high_math_jh_2_down_1-1_"
NA_TEXT = "不是等差數列"

_META = [
    (5, "UnderstandingSequences", "example_001_005", "textbook_example", "basic"),
    (6, "UnderstandingSequences", "in_class_practice_005_006", "in_class_practice", "advanced"),
    (7, "ArithmeticSequences", "in_class_practice_006_007", "in_class_practice", "advanced"),
    (8, "ArithmeticSequences", "example_002_008", "textbook_example", "basic"),
    (9, "ArithmeticSequences", "in_class_practice_007_009", "in_class_practice", "advanced"),
    (10, "ArithmeticSequences", "example_003_010", "textbook_example", "basic"),
    (11, "ArithmeticSequences", "in_class_practice_008_011", "in_class_practice", "advanced"),
    (12, "NthTermOfArithmeticSequence", "example_004_012", "textbook_example", "basic"),
    (13, "NthTermOfArithmeticSequence", "in_class_practice_009_013", "in_class_practice", "advanced"),
    (14, "NthTermOfArithmeticSequence", "example_005_014", "textbook_example", "basic"),
    (15, "NthTermOfArithmeticSequence", "in_class_practice_010_015", "in_class_practice", "advanced"),
    (16, "NthTermOfArithmeticSequence", "example_006_016", "textbook_example", "basic"),
    (17, "NthTermOfArithmeticSequence", "in_class_practice_011_017", "in_class_practice", "advanced"),
    (18, "ArithmeticMean", "example_007_018", "textbook_example", "basic"),
    (19, "ArithmeticMean", "in_class_practice_012_019", "in_class_practice", "advanced"),
    (20, "UnderstandingSequences", "in_class_practice_013_020", "in_class_practice", "basic"),
    (21, "ArithmeticSequences", "in_class_practice_014_021", "in_class_practice", "basic"),
    (22, "NthTermOfArithmeticSequence", "in_class_practice_015_022", "in_class_practice", "basic"),
    (23, "ArithmeticMean", "in_class_practice_016_023", "in_class_practice", "basic"),
    (24, "ArithmeticSequences", "exercise_001_024", "textbook_exercise", "assessment"),
    (25, "NthTermOfArithmeticSequence", "exercise_002_025", "textbook_exercise", "assessment"),
    (26, "NthTermOfArithmeticSequence", "exercise_003_026", "textbook_exercise", "assessment"),
    (27, "NthTermOfArithmeticSequence", "exercise_004_027", "textbook_exercise", "assessment"),
    (28, "ArithmeticMean", "exercise_005_028", "textbook_exercise", "assessment"),
    (29, "ArithmeticSequences", "exercise_006_029", "textbook_exercise", "assessment"),
]

OPS = {}
for _o, _sk, _suf, _kind, _stage in _META:
    _op = "junior_kx_2down_11_src%02d" % _o
    OPS[_op] = {
        "order": _o,
        "operation": _op,
        "skill_id": "jh_數學2下_" + _sk,
        "source_anchor_id": _ANCHOR_PREFIX + _suf,
        "source_kind": _kind,
        "stage": _stage,
    }
ORDER_TO_OP = {v["order"]: k for k, v in OPS.items()}
OPERATIONS = sorted(OPS)

_N, _E, _Y, _ABC = "number", "expression", "yes_no", "A_B_C"
_MODES = {
    5: [_N] * 3, 6: [_N] * 3, 7: [_ABC] * 4, 8: [_N] * 5, 9: [_N] * 8,
    10: [_N] * 4 + [_E] * 2, 11: [_N] * 5 + [_E] * 2,
    12: [_N], 13: [_N], 14: [_N], 15: [_N],
    16: [_N, _N, _Y], 17: [_N, _N, _Y], 18: [_N], 19: [_N],
    20: [_Y], 21: [_Y], 22: [_Y], 23: [_Y],
    24: [_N] * 7 + [_E] * 2, 25: [_N] * 2, 26: [_N], 27: [_N] * 3, 28: [_N] * 3,
    29: [_Y, _ABC, _Y, _ABC],
}
_CHECKERS = {
    _N: ("rational_checker", "numeric_equivalence"),
    _E: ("expression_checker", "algebraic_equivalence"),
    _Y: ("text_short_checker", "normalized_string"),
    _ABC: ("text_short_checker", "normalized_string"),
}


# ----------------------------------------------------------------- helpers
def _rng(op, seed):
    h = hashlib.sha256(("%s|%s|%d" % (DOMAIN_KEY, op, seed)).encode("utf-8")).digest()
    return random.Random(int.from_bytes(h[:8], "big"))


def _check_seed(seed):
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise TypeError("seed must be an int")
    return seed


def _fs(x):
    x = F(x)
    return str(x.numerator) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator)


def _tx(x):
    x = F(x)
    if x.denominator == 1:
        return str(x.numerator)
    return ("-" if x < 0 else "") + "\\frac{%d}{%d}" % (abs(x.numerator), x.denominator)


def _M(x):
    return "$" + _tx(x) + "$"


def _S(items):
    return "$" + ",\\ ".join(items) + "$"


def _box(i):
    return "\\boxed{%d}" % i


def _dec(x):
    n = F(x) * 10
    if n.denominator != 1:
        raise ValueError("not a one-place decimal")
    n = int(n)
    sg = "-" if n < 0 else ""
    ip, fp = divmod(abs(n), 10)
    return sg + str(ip) + ("" if fp == 0 else "." + str(fp))


def _lin(ca=0, cd=0, c0=0):
    """Return (plain, tex) for ca*a + cd*d + c0."""
    items = []
    for coef, v in ((ca, "a"), (cd, "d")):
        if coef:
            m = abs(coef)
            items.append((coef < 0, v if m == 1 else "%d%s" % (m, v), v if m == 1 else "%d*%s" % (m, v)))
    if c0 or not items:
        items.append((c0 < 0, str(abs(c0)), str(abs(c0))))

    def join(w):
        out = ""
        for k, it in enumerate(items):
            out += ("-" if it[0] else ("+" if k else "")) + it[w]
        return out

    return join(2), join(1)


def _rad(c, rt):
    m = abs(c)
    sg = "-" if c < 0 else ""
    tex = sg + ("" if m == 1 else str(m)) + "\\sqrt{%d}" % rt
    pl = sg + ("" if m == 1 else "%d*" % m) + "sqrt(%d)" % rt
    return pl, tex


def _ap(r, n, lo=-12, hi=25, dmax=9, sign=0):
    d = r.randint(1, dmax) * (sign or r.choice([-1, 1]))
    a0 = r.randint(lo, hi)
    return [a0 + i * d for i in range(n)], d


def _P(mode, label, answer, choices=None, choice_labels=None):
    p = {"mode": mode, "label": label, "answer": answer}
    if choices is not None:
        p["choices"] = list(choices)
    if choice_labels is not None:
        p["choice_labels"] = dict(choice_labels)
    return p


def _NUM(label, v):
    return _P(_N, label, _fs(v))


def _EXP(label, plain):
    return _P(_E, label, plain)


def _YN(label, ok):
    return _P(_Y, label, "是" if ok else "否", ["是", "否"])


def _CH(label, ans, labels):
    return _P(_ABC, label, ans, ["A", "B", "C"], labels)


def _letters(r, correct, wrong):
    """Shuffle correct+wrong texts onto A/B/C. Return (answer_letter, labels)."""
    opts = [correct] + list(wrong)
    r.shuffle(opts)
    labels = dict(zip("ABC", opts))
    if len(set(opts)) != 3:
        raise RuntimeError("ambiguous options")
    return "ABC"[opts.index(correct)], labels


def _opt_lines(labels):
    return "\n".join("%s. %s" % (k, labels[k]) for k in "ABC")


# ------------------------------------------------------------------- SVG
def _svg_wrap(w, h, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="100%%" '
            'preserveAspectRatio="xMidYMid meet" role="img" '
            'font-family="Noto Sans TC, Microsoft JhengHei, PingFang TC, sans-serif">'
            '<rect width="%d" height="%d" fill="#ffffff"/>%s</svg>') % (w, h, w, h, body)


def _ln(x1, y1, x2, y2, cls="e", w=3, color="#1f4e79"):
    return ('<line class="%s" x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="%s" '
            'stroke-width="%s" stroke-linecap="round"/>') % (cls, x1, y1, x2, y2, color, w)


def _lbl(x, y, t, anchor="start", size=15):
    return '<text x="%.2f" y="%.2f" font-size="%d" text-anchor="%s" fill="#222222">%s</text>' % (x, y, size, anchor, t)


def _data_url(svg):
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")


def _svg_squares():
    s, x0, parts = 40, 60, []
    for k in range(1, 5):
        y = 25 + (k - 1) * 70
        g = ['<g id="f%d">' % k, _lbl(10, y + 25, "圖%d" % k)]
        for i in range(k):
            xa = x0 + i * s
            g.append(_ln(xa, y, xa + s, y))
            g.append(_ln(xa, y + s, xa + s, y + s))
        for i in range(k + 1):
            g.append(_ln(x0 + i * s, y, x0 + i * s, y + s))
        g.append("</g>")
        parts.append("".join(g))
    return _svg_wrap(260, 290, "".join(parts))


def _svg_hexes():
    rr = 20.0
    w = math.sqrt(3) * rr
    x0, parts = 60, []
    for k in range(1, 5):
        cy = 45 + (k - 1) * 60
        g = ['<g id="f%d">' % k, _lbl(10, cy + 5, "圖%d" % k)]
        seen = set()
        for i in range(k):
            cx = x0 + w / 2 + i * w
            vs = [(cx + rr * math.cos(math.radians(90 + 60 * j)),
                   cy - rr * math.sin(math.radians(90 + 60 * j))) for j in range(6)]
            for j in range(6):
                p, q = vs[j], vs[(j + 1) % 6]
                key = tuple(sorted(((round(p[0], 1), round(p[1], 1)), (round(q[0], 1), round(q[1], 1)))))
                if key in seen:
                    continue
                seen.add(key)
                g.append(_ln(p[0], p[1], q[0], q[1]))
        g.append("</g>")
        parts.append("".join(g))
    return _svg_wrap(240, 260, "".join(parts))


def _svg_fence():
    pw, ph, x0, parts = 50, 36, 60, []
    for k in range(1, 5):
        y = 25 + (k - 1) * 62
        g = ['<g id="f%d">' % k, _lbl(10, y + 23, "圖%d" % k)]
        for i in range(k):
            xa = x0 + i * pw
            g.append(_ln(xa, y, xa + pw, y))
            g.append(_ln(xa, y + ph, xa + pw, y + ph))
        for i in range(k + 1):
            g.append(_ln(x0 + i * pw, y, x0 + i * pw, y + ph))
        for i in range(k):
            xa = x0 + i * pw
            g.append(_ln(xa, y, xa + pw, y + ph, "dg", 1.5, "#7a7a7a"))
            g.append(_ln(xa, y + ph, xa + pw, y, "dg", 1.5, "#7a7a7a"))
        pts = []
        for i in range(k + 1):
            pts.append((x0 + i * pw, y))
            pts.append((x0 + i * pw, y + ph))
        for i in range(k):
            pts.append((x0 + (i + 0.5) * pw, y + ph / 2.0))
        for (px, py) in pts:
            g.append('<circle class="pt" cx="%.2f" cy="%.2f" r="3.5" fill="#c0392b"/>' % (px, py))
        g.append("</g>")
        parts.append("".join(g))
    return _svg_wrap(290, 267, "".join(parts))


def _svg_numberline(p, q):
    xs = [50 + i * 65 for i in range(5)]
    body = [_ln(20, 70, 335, 70, "axis", 2, "#333333"),
            '<polygon points="340,70 330,65 330,75" fill="#333333"/>']
    for i, name in enumerate("ABCDE"):
        body.append('<circle class="pt" cx="%d" cy="70" r="5" fill="#c0392b"/>' % xs[i])
        body.append(_lbl(xs[i], 48, name, "middle", 16))
    for idx, val in ((1, p), (3, q)):
        body.append(_lbl(xs[idx], 98, str(val).replace("-", "−"), "middle", 15))
    return _svg_wrap(360, 120, "".join(body))


def _visual(svg, alt):
    url = _data_url(svg)
    return {"kind": "svg", "mime": "image/svg+xml", "data_url": url, "alt": alt}


# ------------------------------------------------------------- generators
def _g05(r, seed):
    d = r.randint(2, 9)
    a = r.randint(-6, 12)
    g = r.randint(1, 4)
    q = r.randint(2, 4)
    m0 = r.randint(1, 6)
    st = r.randint(1, 4)
    sg = r.choice([1, -1])
    s1 = [a + i * d for i in range(4)]
    s2 = [g * q ** i for i in range(4)]
    s3 = [sg * (-1) ** i * (m0 + i * st) for i in range(4)]
    n1, n2, n3 = a + 4 * d, g * q ** 4, sg * (m0 + 4 * st)
    stem = "\n".join([
        "觀察下列各數列的規律,在空格中填入各數列的下一項。",
        "(1) " + _S([_tx(x) for x in s1] + [_box(1), "\\cdots"]),
        "(2) " + _S([_tx(x) for x in s2] + [_box(2), "\\cdots"]),
        "(3) " + _S([_tx(x) for x in s3] + [_box(3), "\\cdots"]),
    ])
    sol = ["(1) 相鄰兩項都相差 $%d$,所以空格為 $%d$。" % (d, n1),
           "(2) 每一項都是前一項的 $%d$ 倍,所以空格為 $%d$。" % (q, n2),
           "(3) 各項的絕對值每次增加 $%d$,且正負號交替,所以空格為 $%d$。" % (st, n3)]
    return {"stem": stem, "solution": sol,
            "parts": [_NUM("空格 1", n1), _NUM("空格 2", n2), _NUM("空格 3", n3)],
            "meta": {"seqs": [s1, s2, s3], "answers": [n1, n2, n3]}}


def _g06(r, seed):
    d = r.randint(2, 9)
    a = r.randint(-6, 12)
    k0 = r.randint(1, 8)
    b = r.randint(15, 45)
    e = r.randint(2, 7)
    s1 = [a + i * d for i in range(4)]
    s2 = [(k0 + i) ** 2 for i in range(4)]
    s3 = [b - i * e for i in range(4)]
    n1, n2, n3 = a + 4 * d, (k0 + 4) ** 2, b - 4 * e
    stem = "\n".join([
        "觀察下列各數列的規律,在空格中填入各數列的下一項。",
        "(1) " + _S([_tx(x) for x in s1] + [_box(1), "\\cdots"]),
        "(2) " + _S([_tx(x) for x in s2] + [_box(2), "\\cdots"]),
        "(3) " + _S([_tx(x) for x in s3] + [_box(3), "\\cdots"]),
    ])
    sol = ["(1) 每次增加 $%d$,所以空格為 $%d$。" % (d, n1),
           "(2) 各項依序為 $%d^2,%d^2,%d^2,%d^2$,下一項為 $%d^2=%d$。" % (k0, k0 + 1, k0 + 2, k0 + 3, k0 + 4, n2),
           "(3) 每次減少 $%d$,所以空格為 $%d$。" % (e, n3)]
    return {"stem": stem, "solution": sol,
            "parts": [_NUM("空格 1", n1), _NUM("空格 2", n2), _NUM("空格 3", n3)],
            "meta": {"seqs": [s1, s2, s3], "answers": [n1, n2, n3], "k0": k0}}


def _g07(r, seed):
    seqs, parts, sol, lines = [], [], [], ["判斷下列各數列是否為等差數列。每題從 A、B、C 中選出一項:若是等差數列,選出它的公差;若不是,選「%s」。" % NA_TEXT]
    na = ("na", None)

    def text(o):
        return NA_TEXT if o[0] == "na" else "公差為 " + _M(o[1])

    def add(idx, terms, correct, others):
        opts = [correct] + others
        r.shuffle(opts)
        labels = {L: text(o) for L, o in zip("ABC", opts)}
        if len(set(labels.values())) != 3:
            raise RuntimeError("ambiguous options")
        ans = "ABC"[opts.index(correct)]
        seqs.append(terms)
        parts.append(_CH("第 %d 題" % idx, ans, labels))
        lines.append("(%d) " % idx + _S([_tx(x) for x in terms]))
        lines.append(_opt_lines(labels))
        diffs = [terms[i + 1] - terms[i] for i in range(len(terms) - 1)]
        if len(set(diffs)) == 1:
            sol.append("(%d) 相鄰兩項的差都是 %s,是等差數列,公差為 %s。" % (idx, _M(diffs[0]), _M(diffs[0])))
        else:
            sol.append("(%d) 相鄰兩項的差依序為 %s,並不相同,所以不是等差數列。" % (idx, "、".join(_M(x) for x in diffs)))

    ds = r.sample(range(1, 10), 4)
    t = [r.randint(-5, 10)]
    for x in ds:
        t.append(t[-1] + x)
    add(1, [F(x) for x in t], na, [("d", F(ds[0])), ("d", F(ds[1]))])

    d2 = -r.randint(2, 9)
    s0 = r.randint(10, 40)
    add(2, [F(s0 + i * d2) for i in range(5)], ("d", F(d2)), [na, ("d", F(-d2))])

    c = r.choice([x for x in range(-9, 10) if x != 0])
    add(3, [F(c)] * 5, ("d", F(0)), [na, ("d", F(c))])

    k = r.randint(1, 5)
    s = r.randint(1, 3)
    rec = [F(1, k + i * s) for i in range(5)]
    add(4, rec, na, [("d", rec[1] - rec[0]), ("d", rec[2] - rec[1])])
    return {"stem": "\n".join(lines), "parts": parts, "solution": sol, "meta": {"seqs": seqs}}


def _g08(r, seed):
    a, d = r.randint(1, 9), r.randint(2, 9)
    b, e, n = r.randint(-5, 12), -r.randint(2, 7), r.randint(8, 15)
    stem = "\n".join([
        "(1) 等差數列的首項為 $%d$,公差為 $%d$,依序寫出這個數列的前 4 項。" % (a, d),
        "(2) 等差數列的首項為 $%d$,公差為 $%d$,求第 $%d$ 項。" % (b, e, n),
    ])
    parts = [_NUM("第 %d 項" % (i + 1), a + i * d) for i in range(4)] + [_NUM("第 %d 項" % n, b + (n - 1) * e)]
    sol = ["(1) 每一項比前一項多 $%d$:$%s$。" % (d, ",".join(str(a + i * d) for i in range(4))),
           "(2) $a_{%d}=%d+(%d-1)\\times(%d)=%d$。" % (n, b, n, e, b + (n - 1) * e)]
    return {"stem": stem, "parts": parts, "solution": sol,
            "meta": {"a": a, "d": d, "b": b, "e": e, "n": n}}


def _g09(r, seed):
    d = r.randint(2, 6)
    a = -r.randint(d + 1, 5 * d)
    b, e, n = -r.randint(1, 9), -r.randint(2, 8), r.randint(12, 25)
    stem = "\n".join([
        "(1) 等差數列的首項為 $%d$,公差為 $%d$,依序寫出這個數列的前 7 項。" % (a, d),
        "(2) 等差數列的首項為 $%d$,公差為 $%d$,求第 $%d$ 項。" % (b, e, n),
    ])
    parts = [_NUM("第 %d 項" % (i + 1), a + i * d) for i in range(7)] + [_NUM("第 %d 項" % n, b + (n - 1) * e)]
    sol = ["(1) 從 $%d$ 開始,每次加 $%d$:$%s$。" % (a, d, ",".join(str(a + i * d) for i in range(7))),
           "(2) $a_{%d}=%d+(%d-1)\\times(%d)=%d$。" % (n, b, n, e, b + (n - 1) * e)]
    return {"stem": stem, "parts": parts, "solution": sol,
            "meta": {"a": a, "d": d, "b": b, "e": e, "n": n}}


def _g10(r, seed):
    c1, s1 = _ap(r, 5, 15, 45, 9, -1)
    den = r.choice([2, 3, 4, 5])
    st = F(0)
    while st.denominator == 1:
        st = F(r.choice([-1, 1]) * r.randint(1, 3), den)
    base = F(r.randint(-9, 9), den)
    c2 = [base + i * st for i in range(6)]
    p0, s3 = r.randint(-3, 3), r.randint(1, 4)
    sym = [_lin(ca=1, c0=p0 + i * s3) for i in range(5)]
    stem = "\n".join([
        "在空格中填入適當的數或式子,使每一列都成為等差數列。空格編號由小到大對應由左到右。",
        "(1) " + _S([_box(1), _tx(c1[1]), _tx(c1[2]), _tx(c1[3]), _box(2)]),
        "(2) " + _S([_tx(x) for x in c2[:4]] + [_box(3), _box(4)]),
        "(3) " + _S([_box(5), sym[1][1], sym[2][1], sym[3][1], _box(6)]),
    ])
    parts = [_NUM("空格 1", c1[0]), _NUM("空格 2", c1[4]), _NUM("空格 3", c2[4]), _NUM("空格 4", c2[5]),
             _EXP("空格 5", sym[0][0]), _EXP("空格 6", sym[4][0])]
    sol = ["(1) 公差為 $%d$,往前、往後各推一項。" % s1,
           "(2) 公差為 %s,依序往後推兩項。" % _M(st),
           "(3) 公差為 $%d$,兩端分別為 $%s$ 與 $%s$。" % (s3, sym[0][1], sym[4][1])]
    return {"stem": stem, "parts": parts, "solution": sol,
            "meta": {"cases": [
                {"kind": "num", "terms": [F(x) for x in c1], "blanks": [(0, 1), (4, 2)]},
                {"kind": "num", "terms": c2, "blanks": [(4, 3), (5, 4)]},
                {"kind": "expr", "terms": [s[0] for s in sym], "blanks": [(0, 5), (4, 6)]}]}}


def _g11(r, seed):
    s = r.randint(2, 9) * r.choice([-1, 1])
    f0 = r.randint(-10, 30)
    c1 = [F(f0 + i * s) for i in range(6)]
    k0 = r.randint(-20, 20)
    ks = r.randint(1, 9) * r.choice([-1, 1])
    c2 = [F(k0 + i * ks, 10) for i in range(5)]
    rt = r.choice([2, 3, 5, 6, 7])
    while True:
        cb = r.randint(-6, 6)
        cs = r.randint(1, 3) * r.choice([-1, 1])
        cc = [cb + i * cs for i in range(5)]
        if all(cc):
            break
    rads = [_rad(c, rt) for c in cc]
    stem = "\n".join([
        "在空格中填入適當的數或式子,使每一列都成為等差數列。空格編號由小到大對應由左到右。",
        "(1) " + _S([_box(1), _box(2), _tx(c1[2]), _tx(c1[3]), _tx(c1[4]), _box(3)]),
        "(2) " + _S([_box(4), _dec(c2[1]), _dec(c2[2]), _dec(c2[3]), _box(5)]),
        "(3) " + _S([_box(6), rads[1][1], rads[2][1], rads[3][1], _box(7)]),
    ])
    parts = [_NUM("空格 1", c1[0]), _NUM("空格 2", c1[1]), _NUM("空格 3", c1[5]),
             _P(_N, "空格 4", _dec(c2[0])), _P(_N, "空格 5", _dec(c2[4])),
             _EXP("空格 6", rads[0][0]), _EXP("空格 7", rads[4][0])]
    sol = ["(1) 公差為 $%d$,往前推兩項、往後推一項。" % s,
           "(2) 公差為 $%s$,兩端分別往前、往後推一項。" % _dec(c2[1] - c2[0]),
           "(3) 各項都是 $\\sqrt{%d}$ 的倍數,係數的公差為 $%d$。" % (rt, cs)]
    return {"stem": stem, "parts": parts, "solution": sol,
            "meta": {"cases": [
                {"kind": "num", "terms": c1, "blanks": [(0, 1), (1, 2), (5, 3)]},
                {"kind": "num", "terms": c2, "blanks": [(0, 4), (4, 5)]},
                {"kind": "expr", "terms": [x[0] for x in rads], "blanks": [(0, 6), (4, 7)]}]}}


def _g12(r, seed):
    a, d, n = r.randint(-20, 20), -r.randint(2, 9), r.randint(6, 15)
    ans = a + (n - 1) * d
    stem = "等差數列的首項為 $%d$,公差為 $%d$,求第 $%d$ 項。" % (a, d, n)
    return {"stem": stem, "parts": [_NUM("第 %d 項" % n, ans)],
            "solution": ["$a_{%d}=%d+(%d-1)\\times(%d)=%d$。" % (n, a, n, d, ans)],
            "meta": {"a": a, "d": d, "n": n}}


def _g13(r, seed):
    a, d, n = r.randint(-15, 25), r.randint(2, 9), r.randint(11, 30)
    ans = a + (n - 1) * d
    stem = "等差數列的首項為 $%d$,公差為 $%d$,求第 $%d$ 項。" % (a, d, n)
    return {"stem": stem, "parts": [_NUM("第 %d 項" % n, ans)],
            "solution": ["$a_{%d}=%d+(%d-1)\\times%d=%d$。" % (n, a, n, d, ans)],
            "meta": {"a": a, "d": d, "n": n}}


def _g14(r, seed):
    a, d, n = r.randint(-10, 10), r.randint(2, 8), r.randint(12, 60)
    last = a + (n - 1) * d
    stem = "一個遞增的等差數列依序為 %s,其中 $%d$ 是最後一項。這個數列共有幾項?" % (
        _S([_tx(a), _tx(a + d), _tx(a + 2 * d), "\\cdots"]), last)
    return {"stem": stem, "parts": [_NUM("項數", n)],
            "solution": ["公差為 $%d$,由 $%d=%d+(n-1)\\times%d$ 得 $n=%d$。" % (d, last, a, d, n)],
            "meta": {"a": a, "d": d, "last": last}}


def _g15(r, seed):
    a, d = r.randint(10, 40), -r.randint(2, 7)
    n0 = a // (-d) + 3
    n = r.randint(n0, n0 + 10)
    last = a + (n - 1) * d
    stem = "一個遞減的等差數列依序為 %s,其中 $%d$ 是最後一項。這個數列共有幾項?" % (
        _S([_tx(a), _tx(a + d), _tx(a + 2 * d), "\\cdots"]), last)
    return {"stem": stem, "parts": [_NUM("項數", n)],
            "solution": ["公差為 $%d$,由 $%d=%d+(n-1)\\times(%d)$ 得 $n=%d$。" % (d, last, a, d, n)],
            "meta": {"a": a, "d": d, "last": last}}


def _chain(r, seed, kind):
    slope = 3 if kind == "sq" else 5
    n, m = r.randint(6, 20), r.randint(6, 30)
    count = slope * m + 1
    if seed % 2 == 0:
        target = slope * r.randint(5, 40) + 1
    else:
        target = slope * r.randint(5, 40) + 1 + r.randint(1, slope - 1)
    ok = (target - 1) % slope == 0
    if kind == "sq":
        intro = "用吸管排出由左而右相連的正方形,相鄰的正方形共用一根吸管。圖中依序為排 1 至 4 個正方形的情形。"
        unit, thing = "正方形", "正方形"
        svg = _svg_squares()
        alt = "依序排出 1 到 4 個相連正方形的圖"
    else:
        intro = "用吸管排出由左而右相連的正六邊形,相鄰的正六邊形共用一根吸管。圖中依序為排 1 至 4 個正六邊形的情形。"
        unit, thing = "正六邊形", "正六邊形"
        svg = _svg_hexes()
        alt = "依序排出 1 到 4 個相連正六邊形的圖"
    stem = "\n".join([
        intro,
        "(1) 排 $%d$ 個%s,需要幾根吸管?" % (n, unit),
        "(2) 用 $%d$ 根吸管,恰好可以排成幾個%s?" % (count, thing),
        "(3) 用 $%d$ 根吸管,能否剛好排成這樣相連的%s(每根吸管都要用到,不能多也不能少)?" % (target, thing),
    ])
    sol = ["每多排一個%s,多用 $%d$ 根吸管,第 $n$ 個需要 $%dn+1$ 根。" % (unit, slope, slope),
           "(1) $%d\\times%d+1=%d$ 根。" % (slope, n, slope * n + 1),
           "(2) $%dn+1=%d$,所以 $n=%d$。" % (slope, count, m),
           "(3) $%dn+1=%d$ 時 $n=%s$,%s。" % (slope, target, _fs(F(target - 1, slope)),
                                              "為正整數,所以可以" if ok else "不是整數,所以不可以")]
    return {"stem": stem, "solution": sol,
            "parts": [_NUM("吸管數", slope * n + 1), _NUM("%s個數" % unit, m), _YN("能否剛好排成", ok)],
            "visual": _visual(svg, alt),
            "meta": {"n": n, "m": m, "count": count, "target": target, "ok": ok, "slope": slope}}


def _g16(r, seed):
    return _chain(r, seed, "sq")


def _g17(r, seed):
    return _chain(r, seed, "hex")


def _g18(r, seed):
    a, b = -r.randint(1, 20), r.randint(1, 20)
    if r.random() < 0.5:
        a, b = b, a
    ans = F(a + b, 2)
    return {"stem": "求 $%d$ 與 $%d$ 的等差中項。" % (a, b),
            "parts": [_NUM("等差中項", ans)],
            "solution": ["等差中項為 $\\frac{%d+(%d)}{2}=%s$。" % (a, b, _tx(ans))],
            "meta": {"a": a, "b": b}}


def _g19(r, seed):
    sg = r.choice([1, -1])
    a = r.randint(3, 50)
    b = a + r.randint(2, 40)
    a, b = sg * a, sg * b
    if r.random() < 0.5:
        a, b = b, a
    ans = F(a + b, 2)
    return {"stem": "已知 %s 為等差數列,求中間項 $\\boxed{1}$。" % _S([_tx(a), _box(1), _tx(b)]),
            "parts": [_NUM("中間項", ans)],
            "solution": ["中間項為 $\\frac{%d+(%d)}{2}=%s$。" % (a, b, _tx(ans))],
            "meta": {"a": a, "b": b}}


def _g20(r, seed):
    n = 7
    terms = r.sample(range(-9, 31), n)
    i, j = sorted(r.sample(range(1, n + 1), 2))
    vi, vj = terms[i - 1], terms[j - 1]
    ok = seed % 2 == 0
    if not ok:
        mode = r.choice(["first", "second", "both"])

        def wrong(idx):
            return terms[idx] if idx < n else terms[idx - 2]

        if mode in ("first", "both"):
            vi = wrong(i)
        if mode in ("second", "both"):
            vj = wrong(j)
    stem = "一個數列的前 %d 項依序為 %s。小明說:第 $%d$ 項是 $%d$,第 $%d$ 項是 $%d$。小明說的兩項是否都正確?" % (
        n, _S([str(x) for x in terms]), i, vi, j, vj)
    return {"stem": stem, "parts": [_YN("是否都正確", ok)],
            "solution": ["第 $%d$ 項是 $%d$,第 $%d$ 項是 $%d$,所以小明的說法%s。" % (
                i, terms[i - 1], j, terms[j - 1], "完全正確" if ok else "有錯誤")],
            "meta": {"terms": terms, "claims": [(i, vi), (j, vj)]}}


def _g21(r, seed):
    ok = seed % 2 == 0
    if ok:
        d = r.randint(1, 8) * r.choice([-1, 1])
        p = r.randint(-8, 12)
        terms = [p + i * d for i in range(6)]
        claim = d
    else:
        p, q = r.sample(range(-8, 13), 2)
        terms = [p, q] * 3
        claim = r.choice([q - p, p - q])
    stem = "小華看到數列 %s,他說:「這是公差為 $%d$ 的等差數列。」小華的說法是否正確?" % (
        _S([str(x) for x in terms] + ["\\cdots"]), claim)
    if ok:
        sol = ["相鄰兩項的差都是 $%d$,所以小華的說法正確。" % claim]
    else:
        sol = ["相鄰兩項的差依序為 $%d$ 與 $%d$ 交替出現,並不固定,所以不是等差數列,小華的說法不正確。" % (terms[1] - terms[0], terms[2] - terms[1])]
    return {"stem": stem, "parts": [_YN("說法是否正確", ok)], "solution": sol,
            "meta": {"terms": terms, "claim": claim}}


def _g22(r, seed):
    a = r.randint(-12, 15)
    d = r.randint(1, 8) * r.choice([-1, 1])
    n = r.randint(8, 40)
    ok = seed % 2 == 0
    true_v = a + (n - 1) * d
    claim = true_v if ok else r.choice([a + n * d, a + (n - 2) * d])
    stem = "等差數列的前三項為 %s,小美說第 $%d$ 項是 $%d$。小美的說法是否正確?" % (
        _S([_tx(a), _tx(a + d), _tx(a + 2 * d), "\\cdots"]), n, claim)
    return {"stem": stem, "parts": [_YN("說法是否正確", ok)],
            "solution": ["公差為 $%d$,第 $%d$ 項為 $%d+(%d-1)\\times(%d)=%d$。" % (d, n, a, n, d, true_v)],
            "meta": {"a": a, "d": d, "n": n, "claim": claim}}


def _g23(r, seed):
    a = r.randint(-15, 30)
    c = a + r.choice([-1, 1]) * r.randint(2, 25)
    mid = F(a + c, 2)
    ok = seed % 2 == 0
    claim = mid if ok else mid + r.choice([F(-2), F(-1), F(-1, 2), F(1, 2), F(1), F(2)])
    stem = "%s 為等差數列,小明說中間項是 %s。小明的說法是否正確?" % (
        _S([_tx(a), "\\square", _tx(c)]), _M(claim))
    return {"stem": stem, "parts": [_YN("說法是否正確", ok)],
            "solution": ["中間項為 $\\frac{%d+(%d)}{2}=%s$。" % (a, c, _tx(mid))],
            "meta": {"a": a, "c": c, "claim": claim}}


def _g24(r, seed):
    x, dx = _ap(r, 4, -10, 20, 9)
    y, dy = _ap(r, 4, -15, 25, 9)
    z, dz = _ap(r, 5, -10, 30, 9)
    e1, t1 = _lin(ca=2, cd=-1)
    e2, t2 = _lin(ca=-1, cd=2)
    stem = "\n".join([
        "在空格中填入適當的數或式子,使每一列都成為等差數列。空格編號由小到大對應由左到右。",
        "(1) " + _S([str(x[0]), str(x[1]), _box(1), _box(2)]),
        "(2) " + _S([_box(3), str(y[1]), str(y[2]), _box(4)]),
        "(3) " + _S([_box(5), _box(6), _box(7), str(z[3]), str(z[4])]),
        "(4) " + _S([_box(8), "a", "d", _box(9)]) + "(其中 $a$、$d$ 是兩個互相獨立的文字)",
    ])
    parts = [_NUM("空格 1", x[2]), _NUM("空格 2", x[3]), _NUM("空格 3", y[0]), _NUM("空格 4", y[3]),
             _NUM("空格 5", z[0]), _NUM("空格 6", z[1]), _NUM("空格 7", z[2]),
             _EXP("空格 8", e1), _EXP("空格 9", e2)]
    sol = ["(1) 公差為 $%d$。" % dx, "(2) 公差為 $%d$。" % dy, "(3) 公差為 $%d$。" % dz,
           "(4) 公差為 $d-a$,所以第 1 項為 $%s$,第 4 項為 $%s$。" % (t1, t2)]
    return {"stem": stem, "parts": parts, "solution": sol,
            "meta": {"cases": [
                {"kind": "num", "terms": [F(v) for v in x], "blanks": [(2, 1), (3, 2)]},
                {"kind": "num", "terms": [F(v) for v in y], "blanks": [(0, 3), (3, 4)]},
                {"kind": "num", "terms": [F(v) for v in z], "blanks": [(0, 5), (1, 6), (2, 7)]},
                {"kind": "expr", "terms": [e1, "a", "d", e2], "blanks": [(0, 8), (3, 9)]}]}}


def _g25(r, seed):
    a1 = r.randint(20, 60)
    d = -r.randint(2, 9)
    n1 = r.randint(10, 30)
    m = r.choice([k for k in range(15, 51) if k != n1])
    target = a1 + (m - 1) * d
    stem = "一個遞減等差數列的首項為 $%d$,第 2 項為 $%d$。\n(1) 求第 $%d$ 項。\n(2) $%d$ 是此數列的第幾項?" % (
        a1, a1 + d, n1, target)
    return {"stem": stem,
            "parts": [_NUM("第 %d 項" % n1, a1 + (n1 - 1) * d), _NUM("項數", m)],
            "solution": ["公差為 $%d$。" % d,
                         "(1) $a_{%d}=%d+(%d-1)\\times(%d)=%d$。" % (n1, a1, n1, d, a1 + (n1 - 1) * d),
                         "(2) $%d=%d+(n-1)\\times(%d)$,得 $n=%d$。" % (target, a1, d, m)],
            "meta": {"a1": a1, "d": d, "n1": n1, "target": target, "m": m}}


def _g26(r, seed):
    k = r.randint(3, 13)
    while True:
        lo = r.randint(1, 60)
        hi = lo + r.randint(3 * k, 10 * k)
        if not (lo % k == 0 and hi % k == 0):
            break
    ans = hi // k - (-((-lo) // k)) + 1
    return {"stem": "在 $%d$ 到 $%d$ 的整數中(包含 $%d$ 與 $%d$),$%d$ 的倍數共有幾個?" % (lo, hi, lo, hi, k),
            "parts": [_NUM("個數", ans)],
            "solution": ["最小的倍數是 $%d$,最大的倍數是 $%d$,它們組成公差為 $%d$ 的等差數列,共 $%d$ 個。" % (
                -((-lo) // k) * k, (hi // k) * k, k, ans)],
            "meta": {"k": k, "lo": lo, "hi": hi}}


def _g27(r, seed):
    n, m = r.randint(6, 25), r.randint(6, 30)
    count = 3 * m + 2
    stem = "\n".join([
        "圖為由相同的長方形欄板連接成的圍籬,每個欄板都畫出兩條對角線,相鄰欄板共用中間的一邊。圖中依序為 1 至 4 個欄板,紅點表示所有不同的交點(欄板的頂點與對角線的交點)。",
        "(1) 每多接一個欄板,交點增加幾個?",
        "(2) 接 $%d$ 個欄板時,共有幾個交點?" % n,
        "(3) 若共有 $%d$ 個交點,共接了幾個欄板?" % count,
    ])
    return {"stem": stem,
            "parts": [_NUM("增加的交點數", 3), _NUM("交點數", 3 * n + 2), _NUM("欄板數", m)],
            "solution": ["每個新欄板多出 2 個頂點與 1 個中心交點,共增加 $3$ 個,第 $n$ 個欄板有 $3n+2$ 個交點。",
                         "(2) $3\\times%d+2=%d$。" % (n, 3 * n + 2), "(3) $3n+2=%d$,得 $n=%d$。" % (count, m)],
            "visual": _visual(_svg_fence(), "依序接上 1 到 4 個欄板的圍籬圖"),
            "meta": {"n": n, "m": m, "count": count}}


def _g28(r, seed):
    p = r.randint(-10, 10)
    q = p + r.randint(2, 14)
    d = F(q - p, 2)
    a1, a3, a5 = p - d, F(p + q, 2), q + d
    stem = "\n".join([
        "數線上 A、B、C、D、E 五個點由左而右等距排列,B 點表示 $%d$,D 點表示 $%d$。" % (p, q),
        "(1) A 點表示的數是多少?",
        "(2) C 點表示的數是多少?",
        "(3) E 點表示的數是多少?",
    ])
    return {"stem": stem,
            "parts": [_NUM("A 點", a1), _NUM("C 點", a3), _NUM("E 點", a5)],
            "solution": ["等距表示五個數成等差數列,公差為 $\\frac{%d-(%d)}{2}=%s$。" % (q, p, _tx(d))],
            "visual": _visual(_svg_numberline(p, q), "數線上等距排列的五個點 A 到 E"),
            "meta": {"p": p, "q": q}}


def _g29(r, seed):
    ok1 = seed % 2 == 0
    ok2 = (seed // 2) % 2 == 0
    k = r.choice([4, 5])
    a = r.randint(-5, 12)
    d = r.choice([-1, 1]) * r.randint(1, 6)
    pre = [a + i * d for i in range(k)]
    blk = r.sample(range(-5, 10), r.choice([3, 4]))
    s1 = "只憑這些項,還不能確定這個數列是等差數列。" if ok1 else "所以這個數列一定是等差數列。"
    s2 = "但它不是等差數列。" if ok2 else "所以它是等差數列。"
    r1 = "只列出有限的幾項,後面的項沒有給出,不能保證相鄰兩項的差都相同。"
    w1 = "前幾項的差相同,後面相鄰兩項的差就一定也相同。"
    w2 = "只要數列的每一項都是整數,就是等差數列。"
    r2 = "等差數列要求任意相鄰兩項的差都相同,有規律地重複並不保證差固定。"
    w3 = "只要數列一直重複同一組數,就是等差數列。"
    w4 = "只要相鄰的兩項不相等,就是等差數列。"
    a1, l1 = _letters(r, r1, [w1, w2])
    a2, l2 = _letters(r, r2, [w3, w4])
    stem = "\n".join([
        "判斷下列兩個敘述是否正確,並選出最適合的理由。",
        "敘述一:數列只知道前 %d 項為 %s,其後的項沒有給出。%s" % (k, _S([_tx(x) for x in pre]), s1),
        "(1) 敘述一是否正確?",
        "(2) 敘述一的理由是:",
        _opt_lines(l1),
        "敘述二:數列 %s 一直重複同一組各不相同的數,很有規律。%s" % (_S([str(x) for x in blk + blk] + ["\\cdots"]), s2),
        "(3) 敘述二是否正確?",
        "(4) 敘述二的理由是:",
        _opt_lines(l2),
    ])
    return {"stem": stem,
            "parts": [_YN("敘述一是否正確", ok1), _CH("敘述一的理由", a1, l1),
                      _YN("敘述二是否正確", ok2), _CH("敘述二的理由", a2, l2)],
            "solution": ["敘述一:" + r1, "敘述二:" + r2],
            "meta": {"ok": [ok1, ok2], "reasons": [r1, r2]}}


_GEN = {5: _g05, 6: _g06, 7: _g07, 8: _g08, 9: _g09, 10: _g10, 11: _g11, 12: _g12, 13: _g13,
        14: _g14, 15: _g15, 16: _g16, 17: _g17, 18: _g18, 19: _g19, 20: _g20, 21: _g21,
        22: _g22, 23: _g23, 24: _g24, 25: _g25, 26: _g26, 27: _g27, 28: _g28, 29: _g29}


# ------------------------------------------------------------- public API
def _spec(order, seed):
    if order not in _GEN:
        raise ValueError("unknown order: %r" % (order,))
    seed = _check_seed(seed)
    spec = _GEN[order](_rng(ORDER_TO_OP[order], seed), seed)
    if [p["mode"] for p in spec["parts"]] != _MODES[order]:
        raise RuntimeError("part modes do not match contract for order %d" % order)
    return spec


def generate(order, seed):
    seed = _check_seed(seed)
    op = ORDER_TO_OP.get(order)
    if op is None:
        raise ValueError("unknown order: %r" % (order,))
    info = OPS[op]
    spec = _spec(order, seed)
    parts, answer = [], {}
    for i, p in enumerate(spec["parts"], 1):
        key = "part_%d" % i
        answer[key] = p["answer"]
        chk, eq = _CHECKERS[p["mode"]]
        d = {"key": key, "label": p["label"], "checker": chk, "checker_key": chk, "equivalence_type": eq}
        if "choices" in p:
            d["input_type"] = "select"
            d["choices"] = list(p["choices"])
            if "choice_labels" in p:
                d["choice_labels"] = dict(p["choice_labels"])
        parts.append(d)
    payload = {
        "domain_key": DOMAIN_KEY,
        "domain_operation": op,
        "question_text": spec["stem"],
        "question": spec["stem"],
        "correct_answer": dict(answer),
        "answer": answer,
        "answer_type": "multi_part",
        "presentation_mode": "multiple_inputs",
        "component_id": info["source_anchor_id"],
        "problem_type_id": op,
        "source_kind": info["stage"],
        "stage": info["stage"],
        "skill_id": info["skill_id"],
        "variation_available": True,
        "handwriting_allowed": True,
        "givens": {"seed": seed, "source_anchor_id": info["source_anchor_id"]},
        "answer_contract": {"answer_type": "multi_part", "checker": "multi_part_answer_checker", "parts": parts},
        "reference_solution": list(spec["solution"]),
    }
    if "visual" in spec:
        payload["visual"] = spec["visual"]
        payload["image"] = spec["visual"]["data_url"]
    return payload


def build(*, seed, domain_operation, constraints=None):
    if domain_operation not in OPS:
        raise ValueError("unknown domain_operation: %r" % (domain_operation,))
    if constraints is not None and not isinstance(constraints, dict):
        raise TypeError("constraints must be a dict or None")
    seed = _check_seed(seed)
    info = OPS[domain_operation]
    spec = _spec(info["order"], seed)
    answer = {"part_%d" % i: p["answer"] for i, p in enumerate(spec["parts"], 1)}
    return {"domain_operation": domain_operation, "answer": answer,
            "givens": {"seed": seed, "source_anchor_id": info["source_anchor_id"]}}


def validate(envelope, *, constraints=None):
    """Rebuild the deterministic envelope; any mismatch (operation, anchor, seed, answer) fails."""
    try:
        if not isinstance(envelope, dict) or set(envelope) != {"domain_operation", "answer", "givens"}:
            return False
        givens = envelope["givens"]
        if not isinstance(givens, dict) or set(givens) != {"seed", "source_anchor_id"}:
            return False
        expected = build(seed=givens["seed"], domain_operation=envelope["domain_operation"],
                         constraints=constraints)
        return envelope == expected
    except Exception:
        return False


def adapt(matrix, *, domain_operation, **_):
    if domain_operation not in OPS:
        raise ValueError("unknown domain_operation: %r" % (domain_operation,))
    seed = 0
    if isinstance(matrix, dict):
        seed = matrix.get("seed", (matrix.get("givens") or {}).get("seed", 0))
    elif isinstance(matrix, int) and not isinstance(matrix, bool):
        seed = matrix
    return generate(OPS[domain_operation]["order"], seed)


# MathB host binding: preserve audited source identity and three-tier contracts.
import json as _host_json
import re as _host_re
_raw_generate=generate
SCOPE=('junior_high', '數學2下', '1 數列與級數', '1-1 等差數列')
DOMAIN_KEY="junior_high.kangxuan_2down_11_arithmetic_sequences"
FORMAL={r["operation"]:r for r in ({'order': 5, 'operation': 'junior_kx_2down_11_src05', 'skill_id': 'jh_數學2下_UnderstandingSequences', 'source_anchor_id': 'junior_high_math_jh_2_down_1-1_example_001_005', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number')}, {'order': 6, 'operation': 'junior_kx_2down_11_src06', 'skill_id': 'jh_數學2下_UnderstandingSequences', 'source_anchor_id': 'junior_high_math_jh_2_down_1-1_in_class_practice_005_006', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number')}, {'order': 7, 'operation': 'junior_kx_2down_11_src07', 'skill_id': 'jh_數學2下_ArithmeticSequences', 'source_anchor_id': 'junior_high_math_jh_2_down_1-1_in_class_practice_006_007', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('A_B_C', 'A_B_C', 'A_B_C', 'A_B_C')}, {'order': 8, 'operation': 'junior_kx_2down_11_src08', 'skill_id': 'jh_數學2下_ArithmeticSequences', 'source_anchor_id': 'junior_high_math_jh_2_down_1-1_example_002_008', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'number', 'number')}, {'order': 9, 'operation': 'junior_kx_2down_11_src09', 'skill_id': 'jh_數學2下_ArithmeticSequences', 'source_anchor_id': 'junior_high_math_jh_2_down_1-1_in_class_practice_007_009', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'number', 'number', 'number', 'number', 'number')}, {'order': 10, 'operation': 'junior_kx_2down_11_src10', 'skill_id': 'jh_數學2下_ArithmeticSequences', 'source_anchor_id': 'junior_high_math_jh_2_down_1-1_example_003_010', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'number', 'expression', 'expression')}, {'order': 11, 'operation': 'junior_kx_2down_11_src11', 'skill_id': 'jh_數學2下_ArithmeticSequences', 'source_anchor_id': 'junior_high_math_jh_2_down_1-1_in_class_practice_008_011', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'number', 'number', 'expression', 'expression')}, {'order': 12, 'operation': 'junior_kx_2down_11_src12', 'skill_id': 'jh_數學2下_NthTermOfArithmeticSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-1_example_004_012', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 13, 'operation': 'junior_kx_2down_11_src13', 'skill_id': 'jh_數學2下_NthTermOfArithmeticSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-1_in_class_practice_009_013', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 14, 'operation': 'junior_kx_2down_11_src14', 'skill_id': 'jh_數學2下_NthTermOfArithmeticSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-1_example_005_014', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 15, 'operation': 'junior_kx_2down_11_src15', 'skill_id': 'jh_數學2下_NthTermOfArithmeticSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-1_in_class_practice_010_015', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 16, 'operation': 'junior_kx_2down_11_src16', 'skill_id': 'jh_數學2下_NthTermOfArithmeticSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-1_example_006_016', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'yes_no')}, {'order': 17, 'operation': 'junior_kx_2down_11_src17', 'skill_id': 'jh_數學2下_NthTermOfArithmeticSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-1_in_class_practice_011_017', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number', 'number', 'yes_no')}, {'order': 18, 'operation': 'junior_kx_2down_11_src18', 'skill_id': 'jh_數學2下_ArithmeticMean', 'source_anchor_id': 'junior_high_math_jh_2_down_1-1_example_007_018', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 19, 'operation': 'junior_kx_2down_11_src19', 'skill_id': 'jh_數學2下_ArithmeticMean', 'source_anchor_id': 'junior_high_math_jh_2_down_1-1_in_class_practice_012_019', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ('number',)}, {'order': 20, 'operation': 'junior_kx_2down_11_src20', 'skill_id': 'jh_數學2下_UnderstandingSequences', 'source_anchor_id': 'junior_high_math_jh_2_down_1-1_in_class_practice_013_020', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 21, 'operation': 'junior_kx_2down_11_src21', 'skill_id': 'jh_數學2下_ArithmeticSequences', 'source_anchor_id': 'junior_high_math_jh_2_down_1-1_in_class_practice_014_021', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 22, 'operation': 'junior_kx_2down_11_src22', 'skill_id': 'jh_數學2下_NthTermOfArithmeticSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-1_in_class_practice_015_022', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 23, 'operation': 'junior_kx_2down_11_src23', 'skill_id': 'jh_數學2下_ArithmeticMean', 'source_anchor_id': 'junior_high_math_jh_2_down_1-1_in_class_practice_016_023', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ('yes_no',)}, {'order': 24, 'operation': 'junior_kx_2down_11_src24', 'skill_id': 'jh_數學2下_ArithmeticSequences', 'source_anchor_id': 'junior_high_math_jh_2_down_1-1_exercise_001_024', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 1, 'grading': 'objective', 'modes': ('number', 'number', 'number', 'number', 'number', 'number', 'number', 'expression', 'expression')}, {'order': 25, 'operation': 'junior_kx_2down_11_src25', 'skill_id': 'jh_數學2下_NthTermOfArithmeticSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-1_exercise_002_025', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 2, 'grading': 'objective', 'modes': ('number', 'number')}, {'order': 26, 'operation': 'junior_kx_2down_11_src26', 'skill_id': 'jh_數學2下_NthTermOfArithmeticSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-1_exercise_003_026', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 3, 'grading': 'objective', 'modes': ('number',)}, {'order': 27, 'operation': 'junior_kx_2down_11_src27', 'skill_id': 'jh_數學2下_NthTermOfArithmeticSequence', 'source_anchor_id': 'junior_high_math_jh_2_down_1-1_exercise_004_027', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 4, 'grading': 'objective', 'modes': ('number', 'number', 'number')}, {'order': 28, 'operation': 'junior_kx_2down_11_src28', 'skill_id': 'jh_數學2下_ArithmeticMean', 'source_anchor_id': 'junior_high_math_jh_2_down_1-1_exercise_005_028', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 5, 'grading': 'objective', 'modes': ('number', 'number', 'number')}, {'order': 29, 'operation': 'junior_kx_2down_11_src29', 'skill_id': 'jh_數學2下_ArithmeticSequences', 'source_anchor_id': 'junior_high_math_jh_2_down_1-1_exercise_006_029', 'source_kind': 'challenge', 'stage': 'assessment', 'assessment_position': 6, 'grading': 'objective', 'modes': ('yes_no', 'A_B_C', 'yes_no', 'A_B_C')})}
OPERATIONS={k:v["order"] for k,v in FORMAL.items()}
_BY_ORDER={v["order"]:v for v in FORMAL.values()}
SKILLS=tuple(dict.fromkeys(v["skill_id"] for v in FORMAL.values()))
def anchor(order):return _BY_ORDER[order]["source_anchor_id"]
def skill_for(order):return _BY_ORDER[order]["skill_id"]
def stage(order):return _BY_ORDER[order]["stage"]
def mastery_for(order):return _BY_ORDER[order]["operation"]

def _host_tex(s):
    return _host_re.sub(r"\$([^$]+)\$", lambda m:r"\("+m.group(1)+r"\)", s)

def generate(order,seed):
    row=_BY_ORDER[order]; payload=_raw_generate(order,seed)
    if payload["component_id"]!=anchor(order) or payload["skill_id"]!=skill_for(order):raise ValueError("source_binding_mismatch")
    parts=payload["answer_contract"]["parts"]
    if len(parts)!=len(row["modes"]):raise ValueError("part_count_mismatch")
    for part,mode in zip(parts,row["modes"]):
        part["mode"]=mode;part["label"]=_host_tex(part["label"])
        if "choices" not in part:part["input_type"]="number" if mode=="number" else "text"
    stem=_host_tex(payload["question_text"]); payload.update(question=stem,question_text=stem,domain_key=DOMAIN_KEY,source_kind=row["stage"],stage=row["stage"],assessment_position=row["assessment_position"],source_order=order,grading=row["grading"],reference_visibility="after_grade",input_mapping={p["key"]:p["label"] for p in parts},visual_spec=None)
    payload["reference_solution"]=[_host_tex(t) if isinstance(t,str) else t for t in payload["reference_solution"]]
    payload["answer_contract"].update(grading=row["grading"],presentation_mode="multiple_inputs")
    visual=payload.pop("visual",None);payload.pop("image",None);payload.pop("svg",None);payload.pop("givens",None)
    if visual:
        from core.junior_generated_visual import data_url
        uri=visual["data_url"]
        if not uri.startswith("data:image/svg+xml;base64,"):raise ValueError("unexpected_generated_visual")
        svg=base64.b64decode(uri.split(",",1)[1],validate=True).decode("utf8")
        payload["image_base64"]=data_url([{"svg":svg}]);payload["visual_spec"]={"kind":"image","placement":"stem","handwriting_allowed":True,"alt":visual.get("alt","")}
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
    return {anchor(n):dict(textbook_example_id=mapped[n],source_anchor_id=anchor(n),skill_id=skill_for(n),operation=mastery_for(n),mastery_type=mastery_for(n),stage=stage(n),worksheet_order=_BY_ORDER[n]["assessment_position"],graded=True) for n in sorted(mapped)}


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
