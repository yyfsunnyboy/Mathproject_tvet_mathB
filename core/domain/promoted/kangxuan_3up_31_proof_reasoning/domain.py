# -*- coding: utf-8 -*-
"""Isolated candidate generator: junior high 3-up, 3-1 proof and reasoning.

Implements the 27 formal operations (source numbers 3-29) from the contract.
Standard library only.  Every task is objective multi-part (A/B/C, yes/no,
number, expression).  Geometry operations carry an original SVG diagram whose
coordinates are derived from the actual construction.
"""
import base64
import math
import random
from fractions import Fraction
from itertools import product

MODULE_VERSION = "candidate_31_v1"
SECTION_KEY = "junior_kangxuan_3up_31_proof_reasoning"

# ---------------------------------------------------------------------------
# registry
# ---------------------------------------------------------------------------
# order, tag, idx, source_kind, stage, assessment_position, skill, modes
# modes: A = A_B_C, Y = yes_no, N = number, E = expression
_TABLE = [
    (3, "example", 1, "textbook_example", "basic", None, "GeometricProof", "AAA"),
    (4, "in_class_practice", 3, "in_class_practice", "advanced", None, "GeometricProof", "AAAAA"),
    (5, "example", 2, "textbook_example", "basic", None, "GeometricProof", "AAA"),
    (6, "in_class_practice", 4, "in_class_practice", "advanced", None, "GeometricProof", "NNAAA"),
    (7, "example", 3, "textbook_example", "basic", None, "GeometricProof", "AAA"),
    (8, "in_class_practice", 5, "in_class_practice", "advanced", None, "GeometricProof", "AAA"),
    (9, "example", 4, "textbook_example", "basic", None, "GeometricProof", "AAA"),
    (10, "in_class_practice", 6, "in_class_practice", "advanced", None, "GeometricProof", "AAA"),
    (11, "example", 5, "textbook_example", "basic", None, "GeometricProof", "AAAA"),
    (12, "in_class_practice", 7, "in_class_practice", "advanced", None, "GeometricProof", "AAA"),
    (13, "in_class_practice", 8, "in_class_practice", "advanced", None, "AlgebraicProof", "AAAAA"),
    (14, "in_class_practice", 9, "thinking", "advanced", None, "AlgebraicProof", "YA"),
    (15, "example", 6, "textbook_example", "basic", None, "AlgebraicProof", "AEA"),
    (16, "in_class_practice", 10, "in_class_practice", "advanced", None, "AlgebraicProof", "AEA"),
    (17, "example", 7, "textbook_example", "basic", None, "AlgebraicProof", "AEA"),
    (18, "in_class_practice", 11, "in_class_practice", "advanced", None, "AlgebraicProof", "EA"),
    (19, "example", 8, "textbook_example", "basic", None, "AlgebraicProof", "EAA"),
    (20, "in_class_practice", 12, "in_class_practice", "advanced", None, "AlgebraicProof", "EAA"),
    (21, "in_class_practice", 13, "concept_check", "basic", None, "GeometricProof", "Y"),
    (22, "in_class_practice", 14, "concept_check", "basic", None, "AlgebraicProof", "Y"),
    (23, "in_class_practice", 15, "concept_check", "basic", None, "AlgebraicProof", "Y"),
    (24, "exercise", 1, "section_assessment", "assessment", 1, "GeometricProof", "AAA"),
    (25, "exercise", 2, "section_assessment", "assessment", 2, "GeometricProof", "AAAN"),
    (26, "exercise", 3, "section_assessment", "assessment", 3, "GeometricProof", "AAAA"),
    (27, "exercise", 4, "section_assessment", "assessment", 4, "AlgebraicProof", "AEA"),
    (28, "exercise", 5, "section_assessment", "assessment", 5, "AlgebraicProof", "EA"),
    (29, "exercise", 6, "challenge", "assessment", 6, "GeometricProof", "YAYA"),
]
_MODE_NAME = {"A": "A_B_C", "Y": "yes_no", "N": "number", "E": "expression"}
GEOMETRY_ORDERS = frozenset(list(range(3, 13)) + [21, 24, 25, 26, 29])

OPS = {}
for _o, _tag, _idx, _kind, _stage, _pos, _skill, _modes in _TABLE:
    OPS[_o] = {
        "order": _o,
        "operation": "junior_kx_3up_31_src%02d" % _o,
        "skill_id": "jh_數學3上_" + _skill,
        "source_anchor_id": "junior_high_math_jh_3_up_3-1_%s_%03d_%03d" % (_tag, _idx, _o),
        "source_kind": _kind,
        "stage": _stage,
        "assessment_position": _pos,
        "modes": [_MODE_NAME[c] for c in _modes],
    }
OP_TO_ORDER = {v["operation"]: k for k, v in OPS.items()}

# ---------------------------------------------------------------------------
# text helpers
# ---------------------------------------------------------------------------
TRI = "\\triangle "
ANG = "\\angle "
CONG = " \\cong "
SIM = " \\sim "
PERP = " \\perp "
PAR = " \\parallel "
DEG = "^\\circ"


def M(s):
    return "\\(" + s + "\\)"


def tri(s):
    return TRI + s


def ang(s):
    return ANG + s


def _term(c, v):
    """Signed term such as +m, -m, +3m, -3m."""
    if c == 1:
        return "+" + v
    if c == -1:
        return "-" + v
    return "%+d%s" % (c, v)


def T_cong(a, b):
    return M(tri(a) + CONG + tri(b))


def T_sim(a, b):
    return M(tri(a) + SIM + tri(b))


def _abc(rng, label, correct, wrongs, prompt=""):
    opts = [correct] + list(wrongs)[:2]
    if len(opts) != 3 or len(set(opts)) != 3:
        raise ValueError("need three distinct options: %r" % (opts,))
    order = [0, 1, 2]
    rng.shuffle(order)
    return {
        "mode": "A_B_C", "label": label, "prompt": prompt,
        "options": [opts[i] for i in order],
        "answer": "ABC"[order.index(0)],
    }


def _abc_shared(label, letter, prompt=""):
    return {"mode": "A_B_C", "label": label, "prompt": prompt,
            "options": None, "answer": letter}


def _yn(label, truth, prompt=""):
    return {"mode": "yes_no", "label": label, "prompt": prompt,
            "answer": "是" if truth else "否"}


def _num(label, value, prompt=""):
    return {"mode": "number", "label": label, "prompt": prompt,
            "answer": str(value)}


def _expr(label, answer, prompt=""):
    return {"mode": "expression", "label": label, "prompt": prompt,
            "answer": answer}


def _stem(spec):
    lines = [spec["intro"]]
    if spec.get("given"):
        lines.append("【已知】" + "；".join(spec["given"]))
    if spec.get("prove"):
        lines.append("【求證】" + spec["prove"])
    if spec.get("judge"):
        lines.append("【判斷】" + spec["judge"])
    if spec.get("note"):
        lines.append(spec["note"])
    if spec.get("legend"):
        lines.append(spec["legend"])
    lines.append("【推理】請依序完成下列各步驟：")
    for i, p in enumerate(spec["parts"], 1):
        head = "(%d) %s" % (i, p["label"])
        if p.get("prompt"):
            head += "：" + p["prompt"]
        lines.append(head)
        mode = p["mode"]
        if mode == "A_B_C":
            if p.get("options"):
                for letter, opt in zip("ABC", p["options"]):
                    lines.append("　(%s) %s" % (letter, opt))
            else:
                lines.append("　（請選 A、B 或 C）")
        elif mode == "yes_no":
            lines.append("　（請選「是」或「否」）")
        elif mode == "number":
            lines.append("　（請填入整數度數，不必寫單位）")
        else:
            lines.append("　（請填入數學式，乘號用 * 表示、次方用 ^ 表示）")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# geometry helpers
# ---------------------------------------------------------------------------
def _mid(p, q):
    return ((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0)


def _foot(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / float(dx * dx + dy * dy)
    return (a[0] + t * dx, a[1] + t * dy)


def _inter(p1, p2, p3, p4):
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    x4, y4 = p4
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    a = x1 * y2 - y1 * x2
    b = x3 * y4 - y3 * x4
    return ((a * (x3 - x4) - (x1 - x2) * b) / den,
            (a * (y3 - y4) - (y1 - y2) * b) / den)


def _pol(c, r, deg):
    t = math.radians(deg)
    return (c[0] + r * math.cos(t), c[1] + r * math.sin(t))


def _dist(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1])


def _similar(t1, t2):
    a = sorted([_dist(t1[0], t1[1]), _dist(t1[1], t1[2]), _dist(t1[2], t1[0])])
    b = sorted([_dist(t2[0], t2[1]), _dist(t2[1], t2[2]), _dist(t2[2], t2[0])])
    k = a[0] / b[0]
    return all(abs(a[i] / b[i] - k) < 1e-6 for i in range(3))


# ---------------------------------------------------------------------------
# SVG
# ---------------------------------------------------------------------------
def _panel(points, segments, title="", right=(), eq=(), angs=(), fills=()):
    return {
        "title": title,
        "points": {k: [round(float(v[0]), 6), round(float(v[1]), 6)] for k, v in points.items()},
        "segments": [list(s) for s in segments],
        "right_angles": [list(r) for r in right],
        "equal_marks": [{"segments": [list(x) for x in segs], "ticks": n} for segs, n in eq],
        "angle_marks": [{"angles": [list(x) for x in a], "arcs": n, "label": lab} for a, n, lab in angs],
        "fills": [list(f) for f in fills],
    }


def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _unit(dx, dy):
    n = math.hypot(dx, dy) or 1.0
    return dx / n, dy / n


def _panel_svg(pn, y0, W, H):
    pts = pn["points"]
    xs = [p[0] for p in pts.values()]
    ys = [p[1] for p in pts.values()]
    minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
    dx = max(maxx - minx, 1e-9)
    dy = max(maxy - miny, 1e-9)
    m, th = 36.0, 24.0
    aw, ah = W - 2 * m, H - th - 2 * m
    sc = min(aw / dx, ah / dy)
    ox = m + (aw - sc * dx) / 2.0
    oy = y0 + th + m + (ah - sc * dy) / 2.0

    def T(n):
        p = pts[n]
        return (ox + (p[0] - minx) * sc, oy + (maxy - p[1]) * sc)

    out = []
    if pn["title"]:
        out.append('<text x="%.1f" y="%.1f" font-size="13" text-anchor="middle" fill="#333">%s</text>'
                   % (W / 2.0, y0 + 16, _esc(pn["title"])))
    for f in pn["fills"]:
        out.append('<polygon points="%s" fill="#e8f0fe" stroke="none"/>'
                   % " ".join("%.1f,%.1f" % T(n) for n in f))
    for s in pn["segments"]:
        a, b = T(s[0]), T(s[1])
        dash = ' stroke-dasharray="5,4"' if len(s) > 2 else ""
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#1a1a1a" stroke-width="1.6"%s/>'
                   % (a[0], a[1], b[0], b[1], dash))
    for v, p, q in pn["right_angles"]:
        vv = T(v)
        u1 = _unit(T(p)[0] - vv[0], T(p)[1] - vv[1])
        u2 = _unit(T(q)[0] - vv[0], T(q)[1] - vv[1])
        s = 9.0
        pts3 = [(vv[0] + u1[0] * s, vv[1] + u1[1] * s),
                (vv[0] + (u1[0] + u2[0]) * s, vv[1] + (u1[1] + u2[1]) * s),
                (vv[0] + u2[0] * s, vv[1] + u2[1] * s)]
        out.append('<polyline points="%s" fill="none" stroke="#c0392b" stroke-width="1.3"/>'
                   % " ".join("%.1f,%.1f" % q3 for q3 in pts3))
    for grp in pn["equal_marks"]:
        k = grp["ticks"]
        for a, b in grp["segments"]:
            pa, pb = T(a), T(b)
            mx, my = (pa[0] + pb[0]) / 2.0, (pa[1] + pb[1]) / 2.0
            ux, uy = _unit(pb[0] - pa[0], pb[1] - pa[1])
            nx, ny = -uy, ux
            for i in range(k):
                off = (i - (k - 1) / 2.0) * 4.0
                cx, cy = mx + ux * off, my + uy * off
                out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#c0392b" stroke-width="1.5"/>'
                           % (cx + nx * 5, cy + ny * 5, cx - nx * 5, cy - ny * 5))
    for grp in pn["angle_marks"]:
        for v, p, q in grp["angles"]:
            vv = T(v)
            u1 = _unit(T(p)[0] - vv[0], T(p)[1] - vv[1])
            u2 = _unit(T(q)[0] - vv[0], T(q)[1] - vv[1])
            cr = u1[0] * u2[1] - u1[1] * u2[0]
            sweep = 1 if cr > 0 else 0
            for j in range(grp["arcs"]):
                r = 16.0 + 5.0 * j
                out.append('<path d="M %.1f %.1f A %.1f %.1f 0 0 %d %.1f %.1f" fill="none" stroke="#2c7a3f" stroke-width="1.3"/>'
                           % (vv[0] + u1[0] * r, vv[1] + u1[1] * r, r, r, sweep,
                              vv[0] + u2[0] * r, vv[1] + u2[1] * r))
            if grp["label"]:
                bx, by = _unit(u1[0] + u2[0], u1[1] + u2[1])
                rr = 16.0 + 5.0 * grp["arcs"] + 8
                out.append('<text x="%.1f" y="%.1f" font-size="11" text-anchor="middle" fill="#2c7a3f">%s</text>'
                           % (vv[0] + bx * rr, vv[1] + by * rr + 4, _esc(grp["label"])))
    scr = {n: T(n) for n in pts}
    cx = sum(p[0] for p in scr.values()) / len(scr)
    cy = sum(p[1] for p in scr.values()) / len(scr)
    for n, (x, y) in scr.items():
        ux, uy = _unit(x - cx, y - cy)
        out.append('<circle cx="%.1f" cy="%.1f" r="2.2" fill="#1a1a1a"/>' % (x, y))
        out.append('<text x="%.1f" y="%.1f" font-size="15" font-weight="bold" text-anchor="middle" fill="#0b3d91">%s</text>'
                   % (x + ux * 13, y + uy * 13 + 5, n))
    return "\n".join(out)


def _visual(panels, given, to_prove, alt, panel_h=None):
    W = 390
    if panel_h is None:
        panel_h = 280 if len(panels) == 1 else 250
    H = panel_h * len(panels)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img">'
             % (W, H, W, H),
             "<title>%s</title>" % _esc(alt),
             '<rect width="100%" height="100%" fill="#ffffff"/>']
    for i, pn in enumerate(panels):
        parts.append(_panel_svg(pn, i * panel_h, W, panel_h))
    parts.append("</svg>")
    svg = "\n".join(parts)
    url = "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return {
        "kind": "svg", "width": W, "height": H, "image": url,
        "panels": panels, "points": panels[0]["points"],
        "given": list(given), "to_prove": list(to_prove), "alt": alt,
    }


_NOTE_FIG = "【圖形】圖中只標示已知條件；求證的結論沒有在圖上標記。"

# ---------------------------------------------------------------------------
# geometry operations
# ---------------------------------------------------------------------------


def _op3(rng):
    b = rng.choice([3, 4, 5, 6])
    h = rng.choice([x for x in range(4, 11) if x > b])
    A, B, C = (0, h), (-b, 0), (b, 0)
    D, E = _foot(B, A, C), _foot(C, A, B)
    pn = _panel({"A": A, "B": B, "C": C, "D": D, "E": E},
                [("A", "B"), ("B", "C"), ("C", "A"), ("B", "D"), ("C", "E")],
                title="等腰三角形與兩條高",
                right=[("D", "B", "C"), ("E", "C", "A")],
                eq=[([("A", "B"), ("A", "C")], 1)])
    v = rng.randint(0, 1)
    if v == 0:
        pair = T_cong("ABD", "ACE")
        wr = [T_cong("ABD", "CBE"), T_cong("ABD", "ECB")]
    else:
        pair = T_cong("BCE", "CBD")
        wr = [T_cong("BCE", "BCD"), T_cong("ABD", "CBD")]
    given = [M(tri("ABC")) + " 中 " + M("AB=AC"), M("BD" + PERP + "AC") + "，D 在 AC 上",
             M("CE" + PERP + "AB") + "，E 在 AB 上"]
    prove = M("BD=CE")
    parts = [
        _abc(rng, "整理已知條件", M("AB=AC") + "、" + M("BD" + PERP + "AC") + "、" + M("CE" + PERP + "AB"),
             [M("AB=AC") + "、" + M("BD=CE") + "、" + M("BD" + PERP + "AC"),
              M("BD=CE") + "、" + M("CE" + PERP + "AB") + "、D、E 分別為 AC、AB 的中點"],
             "下列哪一組是題目已經提供、可以直接使用的條件？"),
        _abc(rng, "選出全等的三角形", pair, wr,
             "要得到 BD=CE，應選哪一組三角形（頂點依序對應）證明全等？"),
        _abc(rng, "全等性質", "AAS", rng.sample(["SAS", "SSS", "ASA"], 2),
             "這組三角形用到兩個角及其中一角的對邊相等，所用的全等性質是："),
    ]
    sol = ["由 AB=AC 得 ∠ABC=∠ACB。",
           "BD⊥AC、CE⊥AB 給出一組直角相等。",
           "取含 BD、CE 為對應邊的兩個三角形，用 AAS 證全等，得 BD=CE。"]
    vis = _visual([pn], given, [prove], "等腰三角形 ABC，BD、CE 為兩腰上的高")
    return {"intro": "如圖，等腰三角形的兩腰上各作一條高。", "given": given, "prove": prove,
            "note": _NOTE_FIG, "parts": parts, "visual": vis, "solution": sol}


def _op4(rng):
    b = rng.choice([3, 4, 5, 6])
    h = rng.choice([x for x in range(4, 11) if x > b])
    A, B, C = (0, h), (-b, 0), (b, 0)
    D, E = _mid(A, B), _mid(A, C)
    pn = _panel({"A": A, "B": B, "C": C, "D": D, "E": E},
                [("A", "B"), ("B", "C"), ("C", "A"), ("B", "E"), ("C", "D")],
                title="等腰三角形與兩條連線",
                eq=[([("A", "B"), ("A", "C")], 1), ([("A", "D"), ("D", "B")], 2),
                    ([("A", "E"), ("E", "C")], 3)])
    given = [M(tri("ABC")) + " 中 " + M("AB=AC"), "D、E 分別為 AB、AC 的中點"]
    prove = M("BE=CD")
    half = "\\dfrac{1}{2}AB"
    parts = [
        _abc(rng, "中點的轉換", M(half), [M("\\dfrac{1}{3}AB"), M("2AB")],
             "D 為 AB 中點，所以 AD=（　）"),
        _abc(rng, "等量的一半相等", M("AE"), [M("BE"), M("BC")],
             "由 AB=AC 且 D、E 為中點，可得 AD 與下列哪一線段相等？"),
        _abc(rng, "SAS 條件一（已知相等）", M("AB=AC"), [M("BE=CD"), M("BC=BC")],
             "證 " + M(tri("ABE") + CONG + tri("ACD")) + " 時，下列哪一項可直接作為一組對應邊相等？"),
        _abc(rng, "SAS 條件二（夾角）",
             M(ang("BAE") + "=" + ang("CAD")) + "（共用 " + M(ang("A")) + "）",
             [M(ang("ABE") + "=" + ang("ACD")), M(ang("AEB") + "=" + ang("ADC"))],
             "兩組對應邊所夾、且在證全等前就能確定的角相等是："),
        _abc(rng, "全等結論", T_cong("ABE", "ACD") + "（SAS）",
             [T_cong("ABE", "ADC") + "（SAS）", T_cong("ABE", "ACD") + "（SSA）"],
             "完成 SAS 後，正確的全等敘述是："),
    ]
    sol = ["AD=½AB，AE=½AC，且 AB=AC，所以 AD=AE。",
           "△ABE 與 △ACD：AB=AC、∠A 共用、AE=AD，SAS 全等。", "對應邊 BE=CD。"]
    vis = _visual([pn], given, [prove], "等腰三角形 ABC，D、E 為兩腰中點，連 BE、CD")
    return {"intro": "如圖，等腰三角形兩腰的中點各連到對側的頂點。", "given": given, "prove": prove,
            "note": _NOTE_FIG, "parts": parts, "visual": vis, "solution": sol}


def _op5(rng):
    s = rng.randint(5, 9)
    t = rng.randint(2, s - 2)
    A, B, C, D = (0, 0), (s, 0), (s, s), (0, s)
    E, F, G = (s + t, 0), (s + t, t), (s, t)
    pn = _panel({"A": A, "B": B, "C": C, "D": D, "E": E, "F": F, "G": G},
                [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"), ("B", "E"), ("E", "F"), ("F", "G"),
                 ("G", "B"), ("A", "G"), ("C", "E")],
                title="兩個正方形共用頂點 B",
                right=[("A", "B", "D"), ("D", "A", "C"), ("C", "B", "D"), ("E", "B", "F"),
                       ("F", "E", "G"), ("G", "B", "F")])
    given = ["四邊形 ABCD、BEFG 都是正方形", "G 在 BC 上，E 在 AB 的延長線上"]
    prove = M("AG=CE")
    parts = [
        _abc(rng, "各正方形的邊", M("AB=CB") + " 與 " + M("BG=BE"),
             [M("AB=BE") + " 與 " + M("BC=BG"), M("AG=CE") + " 與 " + M("AB=BG")],
             "在 " + M(tri("ABG")) + " 與 " + M(tri("CBE")) + " 中，由正方形性質可得："),
        _abc(rng, "夾角", M(ang("ABG") + "=" + ang("CBE") + "=90" + DEG),
             [M(ang("BAG") + "=" + ang("BCE")), M(ang("AGB") + "=" + ang("CEB"))],
             "兩組對應邊所夾的角相等，應為："),
        _abc(rng, "全等結論", T_cong("ABG", "CBE") + "（SAS）",
             [T_cong("ABG", "CEB") + "（SAS）", T_cong("ABG", "CBE") + "（SSA）"],
             "由以上條件得到的正確敘述是："),
    ]
    sol = ["AB=CB、BG=BE（同一正方形的邊）。", "∠ABG=∠CBE=90°。", "△ABG≅△CBE（SAS），所以 AG=CE。"]
    vis = _visual([pn], given, [prove], "兩個正方形 ABCD 與 BEFG，連 AG、CE")
    return {"intro": "如圖，兩個正方形共用頂點 B，小正方形的一邊落在大正方形的一邊上。",
            "given": given, "prove": prove, "note": _NOTE_FIG, "parts": parts,
            "visual": vis, "solution": sol}


def _op6(rng):
    L = rng.randint(4, 9)
    al = rng.randint(0, 359)
    A = (0.0, 0.0)
    B = _pol(A, L, al)
    C = _pol(A, L, al + 60)
    D = _pol(A, L, al - 60)
    E = _pol(A, L, al + 120)
    segs = [("A", "B"), ("B", "C"), ("C", "A"), ("A", "D"), ("D", "B"), ("A", "E"), ("E", "C"),
            ("D", "C"), ("B", "E")]
    allsix = [("A", "B"), ("B", "C"), ("C", "A"), ("A", "D"), ("D", "B"), ("A", "E"), ("E", "C")]
    pn = _panel({"A": A, "B": B, "C": C, "D": D, "E": E}, segs,
                title="正三角形與兩個向外的正三角形", eq=[(allsix, 1)])
    given = [M(tri("ABC")) + "、" + M(tri("ABD")) + "、" + M(tri("ACE")) + " 都是正三角形（邊長相同）",
             M(tri("ABD")) + " 在 AB 外側，" + M(tri("ACE")) + " 在 AC 外側"]
    prove = M("DC=BE")
    parts = [
        _num("正三角形的內角", 60, M(ang("DAB")) + " 是正三角形的一個內角，其度數為"),
        _num("合併的角", 120, M(ang("DAC") + "=" + ang("DAB") + "+" + ang("BAC")) + "，其度數為"),
        _abc(rng, "SAS 條件一（邊）", M("AD=AB"), [M("DC=BE"), M(ang("ADC") + "=" + ang("ABE"))],
             "證 " + M(tri("ADC") + CONG + tri("ABE")) + " 時，下列哪一項可以作為一組對應邊相等？"),
        _abc(rng, "SAS 條件二（邊）", M("AC=AE"), [M("DC=BE"), M(ang("ACD") + "=" + ang("AEB"))],
             "另一組可作為對應邊相等的條件是："),
        _abc(rng, "SAS 條件三（夾角）", M(ang("DAC") + "=" + ang("BAE")),
             [M(ang("DAB") + "=" + ang("BAC")), M(ang("ADC") + "=" + ang("ABE"))],
             "夾在上述兩組對應邊之間、且相等的角是："),
    ]
    sol = ["∠DAB=∠BAC=∠CAE=60°。", "∠DAC=∠DAB+∠BAC=120°，∠BAE=∠BAC+∠CAE=120°。",
           "AD=AB、AC=AE、∠DAC=∠BAE，△ADC≅△ABE（SAS），故 DC=BE。"]
    vis = _visual([pn], given, [prove], "正三角形 ABC 與向外的正三角形 ABD、ACE")
    return {"intro": "如圖，在正三角形 ABC 的兩邊 AB、AC 外側，各作一個與它相同大小的正三角形。",
            "given": given, "prove": prove, "note": _NOTE_FIG, "parts": parts,
            "visual": vis, "solution": sol}


def _op7(rng):
    w, e, e2 = 6, 3, 4
    for _ in range(500):
        w1, e1, e21 = rng.randint(4, 9), rng.randint(2, 8), rng.randint(2, 8)
        if (e1 * e21) % w1 == 0 and e1 * e21 < w1 * w1 and e1 != e21 and e1 != w1:
            w, e, e2 = w1, e1, e21
            break
    h = e + e2
    f = Fraction(w) - Fraction(e * e2, w)
    A, B, C, D = (0, 0), (w, 0), (w, h), (0, h)
    E, F = (w, e), (f, h)
    pn = _panel({"A": A, "B": B, "C": C, "D": D, "E": E, "F": F},
                [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"), ("A", "E"), ("E", "F")],
                title="矩形內的直角折線 A-E-F", right=[("E", "A", "F")])
    given = ["四邊形 ABCD 是矩形", "E 在 BC 上，F 在 CD 上", M("AE" + PERP + "EF")]
    prove = T_sim("ABE", "ECF")
    parts = [
        _abc(rng, "矩形的直角", M(ang("ABE") + "=" + ang("ECF") + "=90" + DEG),
             [M(ang("AEB") + "=" + ang("EFC") + "=90" + DEG), M(ang("BAE") + "=" + ang("CEF") + "=90" + DEG)],
             "由矩形性質，兩個三角形各有一個直角："),
        _abc(rng, "互餘的角", M(ang("BAE") + "=" + ang("CEF")) + "（皆與 " + M(ang("AEB")) + " 互餘）",
             [M(ang("BAE") + "=" + ang("EFC")) + "（皆為銳角）", M(ang("AEB") + "=" + ang("CEF")) + "（對頂角）"],
             "利用 " + M(ang("AEF") + "=90" + DEG) + "，可得另一組相等的角："),
        _abc(rng, "相似結論", T_sim("ABE", "ECF") + "（AA）",
             [T_sim("ABE", "FCE") + "（AA）", T_cong("ABE", "ECF") + "（AAS）"],
             "由兩組角相等，正確的相似敘述是："),
    ]
    sol = ["∠B=∠C=90°。", "∠BAE+∠AEB=90°，∠AEB+∠CEF=90°，故 ∠BAE=∠CEF。", "AA 相似：△ABE∼△ECF。"]
    vis = _visual([pn], given, [prove], "矩形 ABCD，折線 A-E-F 在 E 處成直角")
    return {"intro": "如圖，矩形內的折線從 A 出發，經 BC 上的 E，到 CD 上的 F。",
            "given": given, "prove": prove, "note": _NOTE_FIG, "parts": parts,
            "visual": vis, "solution": sol}


def _op8(rng):
    L = rng.choice([6, 8, 10, 12])
    d = rng.randint(2, L - 2)
    B, C = (0, 0), (L, 0)
    A = (L / 2.0, L * math.sqrt(3) / 2.0)
    D = (d, 0)
    k = d * (L - d) / float(L) / float(L)
    E = (C[0] + (A[0] - C[0]) * k, C[1] + (A[1] - C[1]) * k)
    pn = _panel({"A": A, "B": B, "C": C, "D": D, "E": E},
                [("A", "B"), ("B", "C"), ("C", "A"), ("A", "D"), ("D", "E")],
                title="正三角形內的 60° 角",
                eq=[([("A", "B"), ("B", "C"), ("C", "A")], 1)],
                angs=[([("D", "A", "E")], 1, "60°"), ([("A", "B", "D")], 1, "1"), ([("D", "C", "E")], 1, "2")])
    given = [M(tri("ABC")) + " 為正三角形", "D 在 BC 上，E 在 CA 上", M(ang("ADE") + "=60" + DEG),
             M("\\angle 1=" + ang("BAD")) + "，" + M("\\angle 2=" + ang("CDE"))]
    prove = M("\\angle 1=\\angle 2") + "，且 " + T_sim("ABD", "DCE")
    parts = [
        _abc(rng, "證 ∠1=∠2",
             M(ang("BAD") + "+" + ang("ADB") + "=120" + DEG) + " 且 " + M(ang("ADB") + "+" + ang("CDE") + "=120" + DEG)
             + "，所以 " + M("\\angle 1=\\angle 2"),
             [M(ang("BAD") + "=" + ang("ADE") + "=60" + DEG) + "，所以 " + M("\\angle 1=\\angle 2"),
              M("AD") + " 平分 " + M(ang("BAC")) + "，所以 " + M("\\angle 1=\\angle 2")],
             "利用平角與三角形內角和，下列哪一個推理能得到 ∠1=∠2？"),
        _abc(rng, "AA 的兩組角", M(ang("B") + "=" + ang("C") + "=60" + DEG) + " 與 " + M("\\angle 1=\\angle 2"),
             [M(ang("ADE") + "=" + ang("B") + "=60" + DEG) + " 與 " + M(ang("BAD") + "=" + ang("DAE")),
              M(ang("BAD") + "=" + ang("CAD")) + " 與 " + M(ang("B") + "=" + ang("C"))],
             "要證 " + M(tri("ABD")) + " 與 " + M(tri("DCE")) + " 相似，所用的兩組角相等是："),
        _abc(rng, "相似結論", T_sim("ABD", "DCE") + "（AA）",
             [T_sim("ABD", "ECD") + "（AA）", T_sim("ABD", "DEC") + "（AA）"],
             "正確的相似敘述（頂點依序對應）是："),
    ]
    sol = ["∠BAD+∠B+∠ADB=180°，所以 ∠BAD+∠ADB=120°。", "∠ADB+∠ADE+∠CDE=180°，所以 ∠ADB+∠CDE=120°，故 ∠1=∠2。",
           "再加 ∠B=∠C=60°，AA 相似。"]
    vis = _visual([pn], given, [prove], "正三角形 ABC，D 在 BC 上，E 在 CA 上，∠ADE=60°")
    return {"intro": "如圖，正三角形 ABC 的 BC 邊上取一點 D，CA 邊上取一點 E，使 ∠ADE 為 60°。",
            "given": given, "prove": prove, "note": _NOTE_FIG, "parts": parts,
            "visual": vis, "solution": sol}


def _op9(rng):
    for _ in range(100):
        w, p, h = rng.randint(5, 8), rng.randint(1, 4), rng.randint(3, 5)
        if w * w != p * p + h * h:
            break
    A, B, C, D = (0, 0), (w, 0), (w + p, h), (p, h)
    pn = _panel({"A": A, "B": B, "C": C, "D": D},
                [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"), ("A", "C")],
                title="四邊形被對角線分成兩個三角形",
                angs=[([("A", "B", "C"), ("C", "D", "A")], 2, "")])
    given = [M(ang("BAC") + "=" + ang("DCA")), M(tri("ABC")) + " 的面積等於 " + M(tri("ACD")) + " 的面積"]
    prove = "四邊形 ABCD 是平行四邊形"
    parts = [
        _abc(rng, "平行的理由", M(ang("BAC") + "=" + ang("DCA")) + " 是內錯角相等，所以 " + M("AB" + PAR + "CD"),
             [M(ang("BAC") + "=" + ang("DCA")) + " 是同位角相等，所以 " + M("AD" + PAR + "BC"),
              "兩個三角形面積相等，所以 " + M("AB" + PAR + "CD")],
             "由已知的角，可以得到哪一組對邊平行？"),
        _abc(rng, "由等高得等底", "平行線間距離處處相等，兩個三角形以 AB、CD 為底的高相等；面積相等，所以 " + M("AB=CD"),
             ["兩個三角形都以 AC 為底，所以 " + M("AB=CD"), M(ang("BAC") + "=" + ang("DCA")) + "，所以對邊 " + M("AB=CD")],
             "要由面積相等推得一組對邊相等，正確的理由是："),
        _abc(rng, "平行四邊形判定", "一組對邊平行且相等：" + M("AB" + PAR + "CD") + "，" + M("AB=CD"),
             ["一組對邊平行且另一組對邊相等：" + M("AB" + PAR + "CD") + "，" + M("AD=BC"),
              "有一條對角線 AC，所以是平行四邊形"],
             "最後可用的判定性質是："),
    ]
    sol = ["內錯角相等得 AB∥CD。", "平行線間的距離相等，等高且面積相等，所以底 AB=CD。", "一組對邊平行且相等，故為平行四邊形。"]
    vis = _visual([pn], given, [prove], "四邊形 ABCD 與對角線 AC")
    return {"intro": "如圖，四邊形 ABCD 的對角線 AC 把它分成兩個三角形。", "given": given, "prove": prove,
            "note": _NOTE_FIG, "parts": parts, "visual": vis, "solution": sol}


def _op10(rng):
    for _ in range(200):
        ux, uy = rng.randint(3, 5), rng.randint(-1, 2)
        vx, vy = rng.randint(-2, 2), rng.randint(3, 4)
        if ux * vy - uy * vx > 0 and ux * vx + uy * vy != 0 and ux * ux + uy * uy != vx * vx + vy * vy:
            break
    A, B, C, D, O = (ux, uy), (vx, vy), (-ux, -uy), (-vx, -vy), (0, 0)
    pn = _panel({"A": A, "B": B, "C": C, "D": D, "O": O},
                [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"), ("A", "C"), ("B", "D")],
                title="對角線交於 O")
    given = ["對角線 AC、BD 交於 O",
             M(tri("AOB")) + "、" + M(tri("BOC")) + "、" + M(tri("COD")) + "、" + M(tri("DOA")) + " 的面積都相等"]
    prove = "四邊形 ABCD 是平行四邊形"
    parts = [
        _abc(rng, "得 AO=OC",
             M(tri("AOB")) + " 與 " + M(tri("BOC")) + " 面積相等，且以 AO、OC 為底時自 B 所作的高相同，所以 " + M("AO=OC"),
             [M(tri("AOB")) + " 與 " + M(tri("BOC")) + " 面積相等，所以 " + M("AO=BO"),
              M(tri("AOB")) + " 與 " + M(tri("BOC")) + " 有公共頂點 O，所以 " + M("AO=OC")],
             "由兩個三角形的面積關係，正確的推理是："),
        _abc(rng, "得 BO=OD",
             M(tri("AOB")) + " 與 " + M(tri("AOD")) + " 面積相等，且以 BO、OD 為底時自 A 所作的高相同，所以 " + M("BO=OD"),
             [M(tri("AOB")) + " 與 " + M(tri("AOD")) + " 面積相等，所以 " + M("AO=OD"),
              M(tri("AOB")) + " 與 " + M(tri("AOD")) + " 有公共邊 AO，所以 " + M("BO=OD")],
             "同理，正確的推理是："),
        _abc(rng, "判定平行四邊形", "兩條對角線互相平分（O 為 AC、BD 的中點），所以 ABCD 是平行四邊形",
             ["兩條對角線相等，所以 ABCD 是平行四邊形", "兩條對角線互相垂直，所以 ABCD 是平行四邊形"],
             "最後的結論與理由是："),
    ]
    sol = ["等面積且等高，底相等：AO=OC。", "同理 BO=OD。", "對角線互相平分的四邊形是平行四邊形。"]
    vis = _visual([pn], given, [prove], "四邊形 ABCD，對角線交於 O")
    return {"intro": "如圖，四邊形的兩條對角線交於 O。", "given": given, "prove": prove,
            "note": _NOTE_FIG, "parts": parts, "visual": vis, "solution": sol}



def _fold_square(s):
    A,B,C,D=(0,s),(0,0),(s,0),(s,s)
    Q,P=(s/2.0,0),(s/2.0,s)
    E=(s/2.0,s*math.sqrt(3)/2.0)
    return A,B,C,D,Q,P,E

def _op11(rng):
    s=rng.choice([4,6,8,10,12])
    A,B,C,D,Q,P,E=_fold_square(s);R=(s,s/math.sqrt(3))
    sq=[("A","B"),("B","C"),("C","D"),("D","A")]
    p1=_panel(dict(A=A,B=B,C=C,D=D,Q=Q,P=P),sq+[("Q","P","dash")],title="① 對摺使 P、Q 為中點",right=[("Q","B","P")])
    p2=_panel(dict(A=A,B=B,C=C,D=D,Q=Q,P=P,E=E,R=R),sq+[("Q","P","dash"),("B","R","dash"),("B","E"),("E","R")],title="② 沿 BR 摺，使 C 落到 E",right=[("Q","B","P")])
    p3=_panel(dict(A=A,B=B,C=C,D=D,E=E,Q=Q),sq+[("B","E"),("C","E"),("Q","E","dash")],title="③ 連接 BE、CE，觀察 △BCE",right=[("Q","B","E")],fills=[("B","C","E")])
    given=["正方形 ABCD 邊長 %d" % s,"P、Q 分別為 AD、BC 的中點，折線 PQ 垂直於 BC","沿過 B 的摺線 BR 將 C 摺到 PQ 上的 E（R 在 CD 上）"]
    prove=M(tri("BCE"))+" 為正三角形"
    parts=[
        _abc(rng,"BE 與 BC","沿 BR 摺疊後 C 與 E 重合，BC 與 BE 對稱，所以 "+M("BE=BC"),["E 在中線 QP 上，所以 "+M("BE=BQ"),M("QP"+PAR+"AD")+"，所以 "+M("BE=BC")],"摺疊之後，BE 與 BC 的關係與理由是："),
        _abc(rng,"BQ 與 BE","Q 為 BC 中點，"+M("BQ=\\dfrac{1}{2}BC")+"，再由 "+M("BE=BC")+" 得 "+M("BQ=\\dfrac{1}{2}BE"),["Q 為 BE 中點，所以 "+M("BQ=\\dfrac{1}{2}BE"),M("BQ=QP")+"，所以 "+M("BE=BQ")],"BQ 與 BE 的關係與理由是："),
        _abc(rng,"30°-60°-90°",M(tri("BQE"))+" 中 "+M(ang("BQE")+"=90"+DEG)+"，斜邊 BE 是 BQ 的 2 倍，所以 "+M(ang("BEQ")+"=30"+DEG)+"、"+M(ang("QBE")+"=60"+DEG),[M(tri("BQE"))+" 中 "+M(ang("BQE")+"=60"+DEG)+"，所以 "+M(ang("QBE")+"=30"+DEG),M(tri("BQE"))+" 是等腰直角三角形，所以 "+M(ang("QBE")+"=45"+DEG)],"在 "+M(tri("BQE"))+" 中，正確的角度推理是："),
        _abc(rng,"結論",M("BC=BE")+" 且 "+M(ang("CBE")+"="+ang("QBE")+"=60"+DEG)+"，頂角 60° 的等腰三角形是正三角形",[M("BC=BE")+"，所以必為直角三角形",M(ang("CBE")+"=60"+DEG)+"，所以必為等腰直角三角形"],"最後得到結論的理由是：")
    ]
    sol=["摺疊 BE=BC。","BQ 為 BC 的一半，故 ∠BEQ=30°、∠QBE=60°。","BC=BE 且頂角為 60°，△BCE 為正三角形。"]
    return {"intro":"依圖將正方形紙片摺疊（示意圖由上而下）。","given":given,"prove":prove,"note":_NOTE_FIG,"parts":parts,"visual":_visual([p1,p2,p3],given,[prove],"正方形摺疊三步驟示意圖"),"solution":sol}

def _op12(rng):
    s=rng.choice([4,6,8,10,12]);A,B,C,D,Q,P,E=_fold_square(s);R=(s,s/math.sqrt(3))
    sq=[("A","B"),("B","C"),("C","D"),("D","A")]
    p1=_panel(dict(A=A,B=B,C=C,D=D,E=E,Q=Q,P=P,R=R),sq+[("Q","P","dash"),("B","E"),("C","E")],title="① C 摺到中線上的 E")
    p2=_panel(dict(A=A,B=B,C=C,D=D,E=E,R=R),sq+[("B","E"),("B","R","dash"),("E","R")],title="② 觀察摺線 BR")
    given=["正方形 ABCD，依例將 C 摺到 PQ 上的 E",M(tri("BCE"))+" 為正三角形，BR 是摺痕（R 在 CD 上）"]
    prove=M("BR=2ER")
    parts=[
        _abc(rng,"摺疊保持角度",M(ang("BER")+"="+ang("BCR")+"=90"+DEG)+"（摺疊後 C 與 E 重合）",[M(ang("BER")+"="+ang("EBC")+"=60"+DEG),M(ang("BER")+"="+ang("EBR"))],"在 "+M(tri("BER"))+" 中，由摺疊可得："),
        _abc(rng,"角平分",M(ang("EBR")+"=\\dfrac{1}{2}"+ang("EBC")+"=30"+DEG)+"（BR 是摺痕，平分 "+M(ang("EBC"))+"）",[M(ang("EBR")+"=60"+DEG),M(ang("EBR")+"=45"+DEG)],"∠EBR 的度數與理由是："),
        _abc(rng,"30°-60°-90° 的邊長",M(tri("BER"))+" 是 30°-60°-90° 的直角三角形，30° 所對邊 ER 是斜邊 BR 的一半，所以 "+M("BR=2ER"),[M(tri("BER"))+" 是等腰直角三角形，所以 "+M("BR=2ER"),M("BR=BE")+"，所以 "+M("BR=2ER")],"完成 BR=2ER 的理由是：")
    ]
    sol=["摺疊後 ∠BER=∠BCR=90°。","∠EBR=½∠EBC=30°。","30° 對邊為斜邊一半，BR=2ER。"]
    return {"intro":"同一摺紙構造，已知 BCE 為正三角形。","given":given,"prove":prove,"note":_NOTE_FIG,"parts":parts,"visual":_visual([p1,p2],given,[prove],"正方形內的正三角形 BCE 與摺痕 BR"),"solution":sol}

def _op21(rng):
    for _ in range(100):
        ux, uy = rng.randint(3, 5), rng.randint(-1, 2)
        vx, vy = rng.randint(-2, 2), rng.randint(3, 4)
        if ux * vy - uy * vx > 0:
            break
    A, B, C, D, O = (ux, uy), (vx, vy), (-ux, -uy), (-vx, -vy), (0, 0)
    pn = _panel({"A": A, "B": B, "C": C, "D": D, "O": O},
                [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"), ("A", "C"), ("B", "D")],
                title="AC、BD 相交於 O",
                eq=[([("A", "O"), ("O", "C")], 1), ([("B", "O"), ("O", "D")], 2)])
    targets = ["AB=CD", "AD=BC", "AB" + PAR + "CD"]
    t = rng.choice(targets)
    other = rng.choice([x for x in targets if x != t])
    g1, g2 = "AO=OC", "BO=OD"
    truth = rng.random() < 0.5
    if truth:
        gl, tg = [g1, g2], t
    else:
        kind = rng.choice(["swap", "extra", "missing"])
        if kind == "swap":
            gl, tg = [t], g1
        elif kind == "extra":
            gl, tg = [g1, g2, t], other
        else:
            gl, tg = [g1], t
    org = "已知 " + "、".join(M(x) for x in gl) + "；求證 " + M(tg)
    given = ["線段 AC 與 BD 相交於 O，且 " + M(g1) + "、" + M(g2)]
    prove = M(t)
    parts = [_yn(rng.choice(["已知與求證的整理是否正確", "這位同學對已知、求證的整理是否正確"]), truth,
                 "題目中已知兩條線段互相平分，要證 " + M(t) + "。某同學整理為：" + org + "。")]
    sol = ["題目已知 O 同時是 AC、BD 的中點；要證的是 " + t + "。", "整理必須把已知與求證分開，且不能把求證的結論當成已知。"]
    vis = _visual([pn], [g1, g2], [t], "線段 AC、BD 互相平分於 O")
    return {"intro": "如圖，兩條線段在 O 點相交，每條線段都被 O 點分成相等的兩段。", "given": given,
            "prove": prove, "note": _NOTE_FIG, "parts": parts, "visual": vis, "solution": sol}


def _op24(rng):
    th = rng.choice([30, 35, 40, 45])
    ph = rng.choice([60, 65, 70, 75])
    w = rng.choice([6, 8, 10])
    A, B = (0.0, 0.0), (float(w), 0.0)
    ac = w * math.sin(math.radians(ph)) / math.sin(math.radians(th + ph))
    C = (ac * math.cos(math.radians(th)), ac * math.sin(math.radians(th)))
    D = (w - C[0], C[1])
    pn = _panel({"A": A, "B": B, "C": C, "D": D},
                [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"), ("A", "C"), ("B", "D")],
                title="四邊形 ABCD 與兩條對角線",
                angs=[([("A", "C", "B"), ("B", "D", "A")], 1, ""), ([("B", "A", "C"), ("A", "B", "D")], 2, "")])
    given = [M(ang("CAB") + "=" + ang("DBA")), M(ang("ABC") + "=" + ang("BAD"))]
    prove = M("AC=BD")
    parts = [
        _abc(rng, "整理已知條件", M(ang("CAB") + "=" + ang("DBA")) + "、" + M(ang("ABC") + "=" + ang("BAD")) + "，且 AB 是兩個三角形的公共邊",
             [M(ang("CAB") + "=" + ang("DBA")) + "、" + M("AC=BD") + "，且 AB 是公共邊",
              M(ang("ACB") + "=" + ang("BDA")) + "、" + M(ang("ABC") + "=" + ang("BAD"))],
             "證 " + M(tri("ABC")) + " 與 " + M(tri("BAD")) + " 全等時，題目已提供的條件是："),
        _abc(rng, "全等性質", "ASA（AB 是兩個相等角的夾邊）", ["SAS（AB 是兩邊的夾邊）", "AAS（AB 不是兩角的夾邊）"],
             "兩組角相等，且它們的夾邊是 AB，所用的全等性質是："),
        _abc(rng, "結論", T_cong("ABC", "BAD") + "，所以對應邊 " + M("AC=BD"),
             [T_cong("ABC", "ABD") + "，所以對應邊 " + M("AC=BD"), T_cong("ABC", "BAD") + "，所以對應邊 " + M("AB=CD")],
             "由全等得到所求結論的敘述是："),
    ]
    sol = ["∠CAB=∠DBA，AB=BA，∠ABC=∠BAD。", "△ABC≅△BAD（ASA）。", "對應邊 AC=BD。"]
    vis = _visual([pn], given, [prove], "四邊形 ABCD，AB 為公共邊")
    return {"intro": "如圖，四邊形 ABCD 的底邊 AB 與兩條對角線 AC、BD。", "given": given, "prove": prove,
            "note": _NOTE_FIG, "parts": parts, "visual": vis, "solution": sol}


def _op25(rng):
    p, q = rng.choice([(3, 5), (3, 4), (4, 6), (2, 5), (4, 7)])
    ph, ga = rng.choice([20, 25, 30, 35, 40]), rng.choice([80, 90, 100, 110, 120])
    B = (0.0, 0.0)
    pts = None
    for _ in range(100):
        A = (float(p), 0.0)
        D = _pol(B, p, ph)
        C = _pol(B, q, ga)
        E = _pol(B, q, ga + ph)
        F = _inter(A, C, D, E)
        ta = ((F[0] - A[0]) * (C[0] - A[0]) + (F[1] - A[1]) * (C[1] - A[1])) / (_dist(A, C) ** 2)
        td = ((F[0] - D[0]) * (E[0] - D[0]) + (F[1] - D[1]) * (E[1] - D[1])) / (_dist(D, E) ** 2)
        if 0.05 < ta < 0.95 and 0.05 < td < 0.95:
            pts = (A, C, D, E, F)
            break
        p, q, ph, ga = 3, 5, 30, 90
    A, C, D, E, F = pts
    pn = _panel({"A": A, "B": B, "C": C, "D": D, "E": E, "F": F},
                [("B", "A"), ("B", "D"), ("B", "C"), ("B", "E"), ("A", "C"), ("D", "E")],
                title="兩個三角形繞 B 旋轉",
                eq=[([("B", "A"), ("B", "D")], 1), ([("B", "C"), ("B", "E")], 2)],
                angs=[([("B", "A", "D"), ("B", "C", "E")], 1, "")])
    given = [M("BA=BD") + "、" + M("BC=BE"), M(ang("ABD") + "=" + ang("CBE") + "=%d" % ph + DEG),
             "AC 與 DE 相交於 F"]
    prove = T_cong("ABC", "DBE") + "，並求 " + M(ang("AFE")) + " 的度數"
    parts = [
        _abc(rng, "邊的條件", M("BA=BD") + " 與 " + M("BC=BE"),
             [M("BA=BC") + " 與 " + M("BD=BE"), M("AC=DE") + " 與 " + M("BA=BD")],
             "證 " + M(tri("ABC")) + " 與 " + M(tri("DBE")) + " 全等時，題目已知的兩組對應邊是："),
        _abc(rng, "夾角相等", M(ang("ABC") + "=" + ang("DBE")) + "（" + M(ang("ABD") + "=" + ang("CBE")) + " 各加上 " + M(ang("DBC")) + "）",
             [M(ang("ABD") + "=" + ang("DBE")), M(ang("BAC") + "=" + ang("BDE"))],
             "兩組對應邊所夾的角相等，應為："),
        _abc(rng, "全等結論", T_cong("ABC", "DBE") + "（SAS）",
             [T_cong("ABC", "DBE") + "（SSA）", T_cong("ABC", "EBD") + "（SAS）"],
             "正確的全等敘述是："),
        _num("交角", 180 - ph, "AC、DE 相交於 F，" + M(tri("DBE")) + " 可視為 " + M(tri("ABC")) + " 繞 B 旋轉 " + M(ang("ABD")) + " 的結果，求 " + M(ang("AFE")) + " 的度數"),
    ]
    sol = ["BA=BD、BC=BE。", "∠ABC=∠DBE，SAS 全等。", "兩三角形差一個旋轉，AC 與 DE 的夾角為旋轉角 %d°，∠AFE=180°-%d°=%d°。" % (ph, ph, 180 - ph)]
    vis = _visual([pn], given, [prove], "△ABC 與 △DBE 共用頂點 B，AC 與 DE 交於 F")
    return {"intro": "如圖，兩個三角形有共同頂點 B，其中一個可以看成另一個繞 B 旋轉得到。", "given": given,
            "prove": prove, "note": _NOTE_FIG, "parts": parts, "visual": vis, "solution": sol}


def _op26(rng):
    w, p, h = rng.randint(5, 8), rng.randint(1, 3), rng.randint(3, 5)
    A, B, C, D = (0.0, 0.0), (float(w), 0.0), (float(w + p), float(h)), (float(p), float(h))
    v = rng.randint(0, 1)
    if v == 0:
        E = _mid(A, D)
        F = _inter(B, E, A, C)
        line = ("B", "E")
        tri1, tri2 = "AEF", "CBF"
        par = "AD" + PAR + "BC"
        wpar = "AB" + PAR + "CD"
        mid_name, side_eq = "AD", [("A", "E"), ("E", "D")]
        ratio = "AE:CB"
        half = "AE=\\dfrac{1}{2}AD=\\dfrac{1}{2}BC"
        wrong_tri = T_sim("AEF", "CFB")
        line_txt = "BE"
    else:
        E = _mid(A, B)
        F = _inter(D, E, A, C)
        line = ("D", "E")
        tri1, tri2 = "AEF", "CDF"
        par = "AB" + PAR + "CD"
        wpar = "AD" + PAR + "BC"
        mid_name, side_eq = "AB", [("A", "E"), ("E", "B")]
        ratio = "AE:CD"
        half = "AE=\\dfrac{1}{2}AB=\\dfrac{1}{2}CD"
        wrong_tri = T_sim("AEF", "CFD")
        line_txt = "DE"
    pn = _panel({"A": A, "B": B, "C": C, "D": D, "E": E, "F": F},
                [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"), ("A", "C"), line],
                title="平行四邊形、中點 E 與交點 F", eq=[(side_eq, 1)])
    given = ["四邊形 ABCD 是平行四邊形", "E 為 " + mid_name + " 的中點，" + line_txt + " 與對角線 AC 交於 F"]
    prove = M("CF=2AF")
    c2 = tri2[0] + tri2[1] + tri2[2]
    alt_ang = "BCF" if v == 0 else "DCF"
    vert_ang = "CFB" if v == 0 else "CFD"
    side_ang = "FCB" if v == 0 else "FCD"
    other_ang = "CBF" if v == 0 else "CDF"
    parts = [
        _abc(rng, "角相等（平行）", M(par) + "，所以 " + M(ang("EAF") + "=" + ang(alt_ang)) + "（內錯角）",
             [M(wpar) + "，所以 " + M(ang("EAF") + "=" + ang(alt_ang)),
              M(par) + "，所以 " + M(ang("EAF") + "=" + ang(vert_ang))],
             "利用平行四邊形的對邊平行，可得一組相等的角："),
        _abc(rng, "對頂角", M(ang("AFE") + "=" + ang(vert_ang)) + "（對頂角）",
             [M(ang("AFE") + "=" + ang(side_ang)), M(ang("AEF") + "=" + ang(other_ang))],
             "再找到另一組相等的角："),
        _abc(rng, "相似結論", T_sim(tri1, tri2) + "（AA）",
             [wrong_tri + "（AA）", T_cong(tri1, tri2) + "（AA）"],
             "由兩組角相等，正確的相似敘述是："),
        _abc(rng, "對應邊成比例", "對應邊成比例 " + M("AF:CF=" + ratio) + "，而 " + M(half) + "，所以 " + M("AF:CF=1:2") + "，即 " + M("CF=2AF"),
             ["對應邊成比例 " + M("AF:CF=" + ratio) + "，而 " + M(ratio.replace(":", "=")) + "，所以 " + M("CF=AF"),
              "兩三角形全等，所以 " + M("CF=AF")],
             "由相似得到 CF=2AF 的推理是："),
    ]
    sol = ["平行得內錯角相等。", "對頂角相等，AA 相似。", "AF:CF=AE:對應邊=1:2，所以 CF=2AF。"]
    vis = _visual([pn], given, [prove], "平行四邊形 ABCD，E 為中點，連線與 AC 交於 F")
    return {"intro": "如圖，平行四邊形 ABCD 中，E 是一邊的中點。", "given": given, "prove": prove,
            "note": _NOTE_FIG, "parts": parts, "visual": vis, "solution": sol}


def _op29(rng):
    O = (0.0, 0.0)
    r = s = k = l = th = 1
    pts = None
    for _ in range(300):
        r, s = rng.choice([(1, 2), (2, 3), (1, 3), (2, 5), (3, 4), (3, 5), (1, 4), (3, 2), (5, 3)])
        k, l = rng.randint(1, 4), rng.randint(1, 4)
        th = rng.choice([50, 55, 60, 65, 70, 75, 110, 115, 120])
        if k == l:
            continue
        OA, OC, OB, OD = r * k, s * k, r * l, s * l
        A, C = (-float(OA), 0.0), (float(OC), 0.0)
        B = _pol(O, OB, th)
        D = _pol(O, OD, th + 180)
        if _similar((A, O, D), (B, O, C)) or _similar((A, O, D), (C, O, B)):
            continue
        pts = (A, B, C, D, OA, OB, OC, OD)
        break
    if pts is None:
        r, s, k, l, th = 2, 3, 2, 3, 60
        OA, OC, OB, OD = 4, 6, 6, 9
        A, C = (-4.0, 0.0), (6.0, 0.0)
        B = _pol(O, 6, 60)
        D = _pol(O, 9, 240)
    else:
        A, B, C, D, OA, OB, OC, OD = pts
    pn = _panel({"A": A, "B": B, "C": C, "D": D, "O": O},
                [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A"), ("A", "C"), ("B", "D")],
                title="對角線 AC、BD 交於 O")
    g = math.gcd(k, l)
    c1 = ("△AOB ∼ △COD", T_sim("AOB", "COD"), True)
    c2 = ("△AOD ∼ △BOC", T_sim("AOD", "BOC"), False)
    claims = [c1, c2]
    if rng.random() < 0.5:
        claims.reverse()
    true_reason = ["兩邊比相等 " + M("OA:OC=OB:OD") + "，且夾角 " + M(ang("AOB") + "=" + ang("COD")) + "（對頂角），SAS 相似",
                   "因為 " + M("OA=OC") + " 且 " + M("OB=OD") + "，兩三角形全等，所以相似",
                   "只要有一組對頂角相等，兩個三角形就一定相似"]
    kk, ll = k // g, l // g
    false_reason = ["夾角 " + M(ang("AOD") + "=" + ang("BOC")) + " 雖相等，但 " + M("OA:OB=%d:%d" % (kk, ll)) + "、" + M("OD:OC=%d:%d" % (ll, kk))
                    + "，夾邊不成比例，在這個圖中兩三角形並不相似",
                    "因為 " + M(ang("AOD") + "=" + ang("BOC")) + "（對頂角），再加上已知比例，所以一定相似",
                    "因為 " + M(tri("AOB") + SIM + tri("COD")) + "，所以其餘兩個三角形也相似"]
    parts = []
    for i, (name, tex, truth) in enumerate(claims):
        parts.append(_yn("判斷：" + tex + " 是否成立", truth,
                         "只使用題目已知的比例與圖形上的角來判斷"))
        rs = true_reason if truth else false_reason
        parts.append(_abc(rng, "上一題的理由", rs[0], rs[1:], "選出與你的判斷相符的理由"))
    given = ["對角線 AC、BD 交於 O",
             M("OA=%d" % OA) + "、" + M("OC=%d" % OC) + "、" + M("OB=%d" % OB) + "、" + M("OD=%d" % OD),
             M("OA:OC=OB:OD=%d:%d" % (r, s)) + "（最簡整數比，" + M("%d\\neq %d" % (r, s)) + "）"]
    prove = "判斷兩個相似敘述是否成立"
    sol = ["OA:OC=OB:OD 且對頂角相等，△AOB∼△COD（SAS）。",
           "△AOD 與 △BOC 的夾邊比為 %d:%d 對 %d:%d，不相等；另一種對應為 %d:%d 對 %d:%d，也不相等。" % (kk, ll, ll, kk, r, s, s, r),
           "所以 △AOD 與 △BOC 在此圖中不相似。"]
    vis = _visual([pn], given, [prove], "四邊形 ABCD 的對角線 AC、BD 交於 O")
    return {"intro": "如圖，四邊形 ABCD 的兩條對角線交於 O，把四邊形分成四個三角形。", "given": given,
            "judge": "下面兩個相似敘述是否各自成立？並說明理由。", "note": _NOTE_FIG, "parts": parts,
            "visual": vis, "solution": sol, "prove": "上述兩個相似敘述是否成立"}


# ---------------------------------------------------------------------------
# algebra operations
# ---------------------------------------------------------------------------


def _parity_class(fn):
    s = set(fn(x) % 2 for x in range(-5, 6))
    if s == {1}:
        return "A"
    if s == {0}:
        return "B"
    return "C"


def _op13(rng):
    v = rng.choice("anm")
    seen = set()
    pool = []
    for _ in range(14):
        c, o = rng.randint(1, 9), rng.choice([1, 3, 5, 7, 9])
        ev, e = rng.choice([2, 4, 6, 8]), rng.choice([2, 4, 6, 8, 10])
        c1, c2 = rng.randint(1, 6), rng.randint(1, 6)
        cands = [
            (v + "+%d" % c, lambda x, c=c: x + c),
            (v + "-%d" % c, lambda x, c=c: x - c),
            ("%d%s+%d" % (e, v, o), lambda x, e=e, o=o: e * x + o),
            ("%d%s+%d" % (e, v, ev), lambda x, e=e, ev=ev: e * x + ev),
            ("%s(%s+1)" % (v, v), lambda x: x * (x + 1)),
            ("(%s+%d)(%s+%d)" % (v, c1, v, c2), lambda x, c1=c1, c2=c2: (x + c1) * (x + c2)),
            ("%s^2+%d" % (v, c), lambda x, c=c: x * x + c),
            ("2%s^2+%d" % (v, o), lambda x, o=o: 2 * x * x + o),
            ("%d(%s+%d)" % (e, v, c), lambda x, e=e, c=c: e * (x + c)),
            ("2(%s+%d)+1" % (v, c), lambda x, c=c: 2 * (x + c) + 1),
            ("%s+(%s+1)" % (v, v), lambda x: 2 * x + 1),
            ("3%s+%d" % (v, c), lambda x, c=c: 3 * x + c),
            ("%s^2+%s+%d" % (v, v, o), lambda x, o=o: x * x + x + o),
        ]
        for txt, fn in cands:
            if txt not in seen:
                seen.add(txt)
                pool.append((txt, fn, _parity_class(fn)))
    rng.shuffle(pool)
    chosen = []
    for cls in "ABC":
        for item in pool:
            if item[2] == cls and item not in chosen:
                chosen.append(item)
                break
    for item in pool:
        if len(chosen) >= 5:
            break
        if item not in chosen:
            chosen.append(item)
    rng.shuffle(chosen)
    parts = [_abc_shared("判斷 " + M(t), cls) for t, fn, cls in chosen]
    legend = "選項：(A) 一定是奇數　(B) 一定是偶數　(C) 可能是奇數，也可能是偶數"
    sol = ["%s 的奇偶性：%s" % (t, {"A": "一定是奇數", "B": "一定是偶數", "C": "不一定"}[cls]) for t, fn, cls in chosen]
    return {"intro": "下面各式中的字母代表整數。", "given": [M(v) + " 為任意整數"],
            "judge": "判斷下列各式一定是奇數、一定是偶數，或兩者都有可能。", "legend": legend,
            "parts": parts, "solution": sol}


def _op14(rng):
    kind = rng.choice(["EO_same", "EO_shift", "EO_indep", "OO_same", "OO_indep"])
    if kind in ("EO_same", "EO_shift", "EO_indep"):
        who = "a 為任意偶數，b 為任意奇數"
        fa = "2m"
        if kind == "EO_same":
            d = 1
            fb, same = "2m+1", True
        elif kind == "EO_shift":
            d = rng.choice([3, 5, -1, -3])
            fb, same = ("2m+%d" % d if d > 0 else "2m%d" % d), True
        else:
            d = 0
            fb, same = rng.choice(["2n+1", "2n-1", "2n+3"]), False
        cex = "a=0、b=%d" % (d + 2) if same else ""
        bad = d
    else:
        who = "a、b 皆為任意奇數"
        fa = "2m+1"
        if kind == "OO_same":
            cc = rng.choice([3, 5, -1])
            fb, same = ("2m+%d" % cc if cc > 0 else "2m%d" % cc), True
            bad = cc - 1
            cex = "a=1、b=%d" % (bad + 3)
        else:
            fb, same = rng.choice(["2n+1", "2n-1", "2n+3"]), False
            bad, cex = 0, ""
    given = [who]
    prove = "判斷：要證明的性質對任意的 a、b 都成立時，下面的設法是否足夠"
    design = "令 " + M("a=" + fa) + "、" + M("b=" + fb) + "（字母 m、n 皆代表整數）"
    if same:
        correct = "同用一個 m 使 b-a 固定為 %d，但任意的 a、b 之差不一定是 %d（例如 %s），所以不能代表任意的 a、b" % (bad, bad, cex)
        wrongs = ["m 是整數，所以 a、b 一定能代表任意的偶數與奇數", "只要 a、b 的類型不同，它們的參數就必須相同"]
    else:
        correct = "m、n 各自可為任意整數，a 與 b 互相不受限制，所以能代表任意的 a 與任意的 b"
        wrongs = ["m 與 n 必須相等，否則 a、b 不能同時是整數", "代入一組 m、n 檢查一次，就足以代表所有情形"]
    parts = [_yn("這樣的設法是否足以代表任意的 a、b？", not same, design),
             _abc(rng, "選出理由", correct, wrongs, "下列哪一個理由與你的判斷相符？")]
    sol = ["同一個參數 m 會讓 a、b 互相牽制。" if same else "使用兩個獨立的整數參數 m、n。"]
    return {"intro": "要用代數方法證明「對任意偶數 a 與任意奇數 b（或任意奇數 a、b）都成立」，需要以文字表示它們。",
            "given": given, "prove": prove, "parts": parts, "solution": sol}


def _op15(rng):
    c = rng.choice([1, -1, 3])
    k = rng.choice("kmt")
    if c > 0:
        rep = "2%s+%d" % (k, c)
    else:
        rep = "2%s%d" % (k, c)
    ans = "4*%s^2%+d*%s%+d" % (k, 4 * c, k, c * c)
    q = (c * c - 1) // 2
    inner = "2%s^2" % k + _term(2 * c, k) + ("%+d" % q if q else "")
    expanded = "4%s^2" % k + _term(4 * c, k) + "%+d" % (c * c)
    good = "上一步展開後，含變數的各項都是偶數，常數項是奇數，因此 n² 是奇數"
    wrongs_rep = ["2%s" % k, "4%s+1" % k, "%s^2+1" % k, "%s+1" % k]
    rng.shuffle(wrongs_rep)
    parts = [
        _abc(rng, "表示任意奇數", M("n=" + rep) + "（" + k + " 為任意整數）",
             [M("n=" + wrongs_rep[0]) + "（" + k + " 為任意整數）", M("n=" + wrongs_rep[1]) + "（" + k + " 為任意整數）"],
             "要代表「任意奇數 n」，下列哪一種設法正確？"),
        _expr("展開平方", ans, "把 " + M("(" + rep + ")^2") + " 展開，用 " + k + " 表示"),
        _abc(rng, "結論", good,
             ["含變數的各項是 4 的倍數，就不必考慮常數項，因此 n² 是偶數",
              "取 n=3 時 n²=9 是奇數，所以對所有奇數 n，n² 都是奇數"],
             "最後一步的結論與理由是："),
    ]
    sol = ["任意奇數可寫成 n=%s。" % rep, "n^2=%s。" % ans, "寫成 2×整數+1，所以是奇數。"]
    return {"intro": "要證明：奇數的平方一定是奇數。", "given": ["n 為任意奇數"], "prove": "n² 是奇數",
            "parts": parts, "solution": sol}


def _op16(rng):
    k = rng.choice("kmt")
    cc = rng.choice([0, 2, 4, 6])
    if cc == 0:
        target = "(2%s)^2" % k
        ans = "2*%s^2" % k
        txt = "將 " + M("(2%s)^2" % k) + " 寫成 " + M("2\\times(\\ \\ )") + "，括號內填入的式子是"
        full = "n^2"
    else:
        target = "(2%s)^2+%d\\cdot(2%s)" % (k, cc, k)
        ans = "2*%s^2+%d*%s" % (k, cc, k)
        txt = "將 " + M("(2%s)^2+%d\\cdot(2%s)" % (k, cc, k)) + " 寫成 " + M("2\\times(\\ \\ )") + "，括號內填入的式子是"
        full = "n^2+%dn" % cc
    parts = [
        _abc(rng, "表示任意偶數", M("n=2" + k) + "（" + k + " 為任意整數）",
             [M("n=2%s+1" % k) + "（" + k + " 為任意整數）", M("n=4" + k) + "（" + k + " 為任意整數）"],
             "要代表「任意偶數 n」，下列哪一種設法正確？"),
        _expr("提出公因數 2", ans, txt),
        _abc(rng, "結論", "括號內的式子是整數，所以 " + M(full) + " 是 2 乘以整數，為偶數",
             ["取 n=4 時 " + M(full) + " 是偶數，所以對所有偶數 n 都成立", "括號內有 " + k + "，不一定是整數，所以無法判斷奇偶"],
             "最後一步的結論與理由是："),
    ]
    sol = ["n=2%s。" % k, "代入得 %s。" % ans, "2×整數，為偶數。"]
    return {"intro": "要用代數式證明一個偶數的性質。",
            "given": ["n 為任意偶數"], "prove": M(full) + " 是偶數", "parts": parts, "solution": sol}


def _op17(rng):
    a, b, c = rng.choice([("a", "b", "c"), ("p", "q", "r"), ("x", "y", "z")])
    plus = rng.random() < 0.5
    den = "%s+%s" % (b, c) if plus else "%s-%s" % (c, b)
    ans = "%s-%s" % (c, b) if plus else "%s+%s" % (c, b)
    target = "%s^2 是 %s 的倍數" % (a, den)
    parts = [
        _abc(rng, "利用畢氏定理", M("%s^2=%s^2-%s^2" % (a, c, b)),
             [M("%s^2=%s^2+%s^2" % (a, c, b)), M("%s^2=%s^2-2%s^2" % (a, c, b))],
             "已知 " + M("%s^2+%s^2=%s^2" % (a, b, c)) + "，下列哪一個等式正確？"),
        _expr("求商", ans, "求 " + M("\\dfrac{%s^2}{%s}" % (a, den)) + " 化簡後的式子（以 %s、%s 表示）" % (b, c)),
        _abc(rng, "商是整數的理由", "%s、%s 都是整數，兩者和與差都是整數，故上一步所得的商為整數" % (b, c),
             ["只要 %s、%s、%s 都是正整數，%s^2 就一定是 %s 的倍數，不需要計算" % (a, b, c, a, M(den)),
              "取 (3,4,5) 驗證成立，所以所有正整數勾股數都成立"],
             "商是整數的理由是："),
    ]
    sol = ["%s^2=%s^2-%s^2=(%s+%s)(%s-%s)。" % (a, c, b, c, b, c, b), "商為 %s。" % ans, "整數運算結果仍為整數。"]
    return {"intro": "已知正整數 %s、%s、%s 是直角三角形的三邊長，其中 %s 為斜邊。" % (a, b, c, c),
            "given": [M("%s、%s、%s" % (a, b, c)) + " 為正整數，" + c + " 為斜邊"],
            "prove": M("%s^2" % a) + " 是 " + M(den) + " 的倍數", "parts": parts, "solution": sol}


def _op18(rng):
    e = rng.choice([2, 4, 6, 8, 10])
    ans = "k+%d" % (e // 2)
    parts = [
        _expr("求商", ans, "求 " + M("\\dfrac{(k+%d)^2-k^2}{%d}" % (e, 2 * e)) + " 化簡後的式子"),
        _abc(rng, "商是整數的理由", "k 為整數、常數項也是整數，所以上一步的商為整數，因此差是 %d 的整數倍（對所有正整數 k 都成立）" % (2 * e),
             ["取 k=1、2、3 代入都能整除，所以對所有正整數 k 都成立",
              "因為 k 是正整數，所以商一定為正數，因此是 %d 的倍數" % (2 * e)],
             "為什麼這個差一定是 %d 的倍數？" % (2 * e)),
    ]
    sol = ["(k+%d)^2-k^2=%d(%s)。" % (e, 2 * e, ans), "括號內為整數。"]
    return {"intro": "要用代數式說明一個倍數關係。",
            "given": [M("k") + " 為任意正整數"], "prove": M("(k+%d)^2-k^2" % e) + " 是 " + M("%d" % (2 * e)) + " 的倍數",
            "parts": parts, "solution": sol}


def _lett(rng):
    return rng.choice([("a", "b"), ("x", "y"), ("m", "n")])


def _op19(rng):
    a, b = _lett(rng)
    cond = rng.choice([">0", ">=0"])
    cond_tex = "%s>%s>0" % (a, b) if cond == ">0" else "%s>%s\\geq 0" % (a, b)
    parts = [
        _expr("因式分解", "(%s+%s)*(%s-%s)" % (a, b, a, b), "將 " + M("%s^2-%s^2" % (a, b)) + " 因式分解"),
        _abc(rng, "兩個因式的正負", M("%s+%s>0" % (a, b)) + " 且 " + M("%s-%s>0" % (a, b)),
             [M("%s+%s>0" % (a, b)) + "，但 " + M("%s-%s" % (a, b)) + " 的正負不確定",
              M("%s-%s>0" % (a, b)) + "，但 " + M("%s+%s" % (a, b)) + " 的正負不確定"],
             "由已知 " + M(cond_tex) + "，兩個因式的正負是："),
        _abc(rng, "結論", "兩個正數的乘積為正，所以 " + M("%s^2-%s^2>0" % (a, b)) + "，即 " + M("%s^2>%s^2" % (a, b)),
             ["兩個因式的和為正，所以 " + M("%s^2>%s^2" % (a, b)),
              "代入 " + M("%s=3,%s=2" % (a, b)) + " 得 " + M("9>4") + "，所以 " + M("%s^2>%s^2" % (a, b)) + " 恆成立"],
             "最後一步的推理是："),
    ]
    sol = ["a²-b²=(a+b)(a-b)。", "a+b>0 且 a-b>0。", "乘積為正。"]
    return {"intro": "要證明平方的大小順序。", "given": [M(cond_tex)], "prove": M("%s^2>%s^2" % (a, b)),
            "parts": parts, "solution": sol}


def _op20(rng):
    a, b = _lett(rng)
    parts = [
        _expr("化簡商", "%s-%s" % (a, b), "求 " + M("\\dfrac{%s^2-%s^2}{%s+%s}" % (a, b, a, b)) + " 化簡後的式子"),
        _abc(rng, "和的正負", M("%s+%s>0" % (a, b)) + "（因為 %s、%s 都是正數）" % (a, b),
             [M("%s+%s<0" % (a, b)), M("%s+%s" % (a, b)) + " 的正負無法確定"],
             "已知 " + M("%s>0,\\ %s>0" % (a, b)) + "，" + M("%s+%s" % (a, b)) + " 的正負是："),
        _abc(rng, "結論", "已知分子、分母均大於 0，所以上一步所得的商大於 0，故 "+M("%s>%s" % (a,b)),
             ["已知分子大於0，所以商必小於0。","只要兩個平方不相等，原來的兩個數就一定同號，故不需要已知的正數條件。"],
             "最後一步的推理是："),
    ]
    sol = ["a+b>0。", "(a+b)(a-b)>0，故 a-b>0。"]
    return {"intro": "這一題是上一題的逆命題。", "given": [M("%s>0,\\ %s>0" % (a, b)) + "，且 " + M("%s^2>%s^2" % (a, b))],
            "prove": M("%s>%s" % (a, b)), "parts": parts, "solution": sol}


def _op22(rng):
    want = rng.random() < 0.5
    st = None
    for _ in range(300):
        d = rng.randint(2, 6)
        kind = rng.randint(0, 6)
        c, e = rng.randint(2, 12), rng.randint(1, 9)
        c2 = rng.randint(2, 9)
        if kind == 0:
            vs, txt, fn = "n", "%dn" % c, lambda n, c=c: c * n
        elif kind == 1:
            vs, txt, fn = "n", "%dn+%d" % (c, e), lambda n, c=c, e=e: c * n + e
        elif kind == 2:
            vs, txt, fn = "n", "n(n+1)", lambda n: n * (n + 1)
        elif kind == 3:
            vs, txt, fn = "n", "n(n+1)(n+2)", lambda n: n * (n + 1) * (n + 2)
        elif kind == 4:
            vs, txt, fn = "n", "%d(n+%d)" % (c, e), lambda n, c=c, e=e: c * (n + e)
        elif kind == 5:
            vs, txt, fn = "n", "n^2-n", lambda n: n * n - n
        else:
            vs, txt, fn = "m,n", "%dm+%dn" % (c, c2), lambda m, n, c=c, c2=c2: c * m + c2 * n
        nv = 2 if "," in vs else 1
        truth = all(fn(*xs) % d == 0 for xs in product(range(-7, 8), repeat=nv))
        st = (vs, txt, d, truth)
        if truth == want:
            break
    vs, txt, d, truth = st
    prompt = "命題：對所有整數 " + M(vs) + "，" + M(txt) + " 一定是 " + M("%d" % d) + " 的倍數。"
    parts = [_yn("這個命題是否正確？", truth, prompt)]
    sol = ["對所有整數檢查（以 %d 為模）後，命題%s。" % (d, "成立" if truth else "不成立")]
    return {"intro": "判斷下面關於整數倍數的命題。", "given": ["字母皆代表任意整數"],
            "judge": "命題是否對『所有』整數都成立？", "parts": parts, "solution": sol}


def _op23(rng):
    a, b = _lett(rng)
    forms = [("{p}>{q}", lambda x, y: x > y, "{p}^2>{q}^2", lambda x, y: x * x > y * y),
             ("{p}^2>{q}^2", lambda x, y: x * x > y * y, "{p}>{q}", lambda x, y: x > y),
             ("{p}>{q}", lambda x, y: x > y, "{p}^2<{q}^2", lambda x, y: x * x < y * y),
             ("{p}^2>{q}^2", lambda x, y: x * x > y * y, "{p}<{q}", lambda x, y: x < y)]
    doms = [("全體實數", lambda x: True), ("正實數", lambda x: x > 0), ("非負實數", lambda x: x >= 0),
            ("負實數", lambda x: x < 0)]
    want = rng.random() < 0.5
    pick = None
    for _ in range(100):
        f, dm = rng.choice(forms), rng.choice(doms)
        vals = [Fraction(i, 2) for i in range(-10, 11) if dm[1](Fraction(i, 2))]
        truth = all((not f[1](x, y)) or f[3](x, y) for x in vals for y in vals)
        pick = (f, dm, truth)
        if truth == want:
            break
    f, dm, truth = pick
    hyp, concl = f[0].format(p=a, q=b), f[2].format(p=a, q=b)
    prompt = "設 " + M("%s,%s" % (a, b)) + " 為" + dm[0] + "。命題：若 " + M(hyp) + "，則 " + M(concl) + " 恆成立。"
    parts = [_yn("這個命題是否正確？", truth, prompt)]
    sol = ["在 %s 的範圍內檢查，命題%s。" % (dm[0], "成立" if truth else "不成立，可舉反例")]
    return {"intro": "判斷下面關於平方大小的命題。", "given": ["a、b 所屬範圍如命題所述"],
            "judge": "命題是否對該範圍內的所有數都成立？", "parts": parts, "solution": sol}


def _op27(rng):
    c, d = rng.choice([1, -1, 3]), rng.choice([1, -1, 3])

    def sg(x):
        return "+%d" % x if x > 0 else "%d" % x
    ans = "4*m*n%+d*m%+d*n%+d" % (2 * d, 2 * c, c * d)
    q = (c * d - 1) // 2
    inner = "2mn" + _term(d, "m") + _term(c, "n") + ("%+d" % q if q else "")
    parts = [
        _abc(rng, "表示兩個奇數", M("a=2m" + sg(c)) + "、" + M("b=2n" + sg(d)) + "（m、n 為各自獨立的整數）",
             [M("a=2m" + sg(c)) + "、" + M("b=2m" + sg(d)) + "（同一個整數 m）", M("a=2m") + "、" + M("b=2n+1")],
             "要代表任意兩個奇數 a、b，下列哪一種設法正確？"),
        _expr("展開乘積", ans, "展開 " + M("(2m%s)(2n%s)" % (sg(c), sg(d))) + "，用 m、n 表示"),
        _abc(rng, "結論", "乘積寫成 " + M("2(%s)+1" % inner) + "，括號內是整數，所以 ab 是奇數",
             ["乘積的前幾項都是 2 的倍數，所以 ab 是偶數", "取 a=3、b=5 時 ab=15 是奇數，所以對所有奇數都成立"],
             "最後一步的結論與理由是："),
    ]
    sol = ["a=2m%s、b=2n%s。" % (sg(c), sg(d)), "ab=%s。" % ans, "2×整數+1，為奇數。"]
    return {"intro": "要證明：兩個奇數的乘積一定是奇數。", "given": ["a、b 為任意奇數"], "prove": M("ab") + " 是奇數",
            "parts": parts, "solution": sol}


def _op28(rng):
    m = rng.randint(3, 9)
    r = rng.randint(1, m - 1)
    t = rng.randint(1, 6)
    K = r * r + m * t
    ans = "%d*p^2+%d*p-%d" % (m, 2 * r, t)
    parts = [
        _expr("求商", ans, "求 " + M("\\dfrac{(%dp+%d)^2-%d}{%d}" % (m, r, K, m)) + " 化簡後的式子（以 p 表示）"),
        _abc(rng, "整除的理由", "p 為整數，各係數也是整數，所以商是整數，因此差是 %d 的整數倍（商可以是負數，仍然整除）" % m,
             ["商必須為正整數，差才會是 %d 的倍數" % m, "取 p=1、2 驗證成立，所以對所有正整數 p 都成立"],
             "為什麼這個差一定是 %d 的倍數？" % m),
    ]
    sol = ["(%dp+%d)^2-%d=%d(%s)。" % (m, r, K, m, ans), "括號內為整數。"]
    return {"intro": "已知 m、r、K 為整數常數，且 K 與 r² 除以 m 的餘數相同。",
            "given": [M("m=%d" % m) + "、" + M("r=%d" % r) + "、" + M("K=%d" % K) + "，p 為任意正整數"],
            "prove": M("(%dp+%d)^2-%d" % (m, r, K)) + " 是 " + M("%d" % m) + " 的倍數", "parts": parts, "solution": sol}


_BUILDERS = {3: _op3, 4: _op4, 5: _op5, 6: _op6, 7: _op7, 8: _op8, 9: _op9, 10: _op10, 11: _op11,
             12: _op12, 13: _op13, 14: _op14, 15: _op15, 16: _op16, 17: _op17, 18: _op18, 19: _op19,
             20: _op20, 21: _op21, 22: _op22, 23: _op23, 24: _op24, 25: _op25, 26: _op26, 27: _op27,
             28: _op28, 29: _op29}

# ---------------------------------------------------------------------------
# public API
# ---------------------------------------------------------------------------
_CHECK = {
    "A_B_C": ("text_short_checker", "normalized_string"),
    "yes_no": ("text_short_checker", "normalized_string"),
    "number": ("rational_checker", "numeric_equivalence"),
    "expression": ("expression_checker", "algebraic_equivalence"),
}


def _resolve(order):
    if isinstance(order, str):
        if order in OP_TO_ORDER:
            return OP_TO_ORDER[order]
        raise ValueError("unknown operation: %r" % (order,))
    if isinstance(order, bool) or not isinstance(order, int) or order not in OPS:
        raise ValueError("unknown order: %r" % (order,))
    return order


def _check_seed(seed):
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an integer")


def _spec(order, seed):
    meta = OPS[order]
    rng = random.Random("%s|%s|%d" % (MODULE_VERSION, meta["operation"], seed))
    spec = _BUILDERS[order](rng)
    modes = [p["mode"] for p in spec["parts"]]
    if modes != meta["modes"]:
        raise RuntimeError("field modes differ from the contract for order %d" % order)
    return spec


def _answers(spec):
    return {"part_%d" % i: p["answer"] for i, p in enumerate(spec["parts"], 1)}


def build(*, seed, domain_operation, constraints=None):
    order = _resolve(domain_operation)
    _check_seed(seed)
    meta = OPS[order]
    spec = _spec(order, seed)
    return {"domain_operation": meta["operation"], "answer": _answers(spec),
            "givens": {"seed": seed, "source_anchor_id": meta["source_anchor_id"]}}


def validate(envelope, *, constraints=None):
    """Return True when the envelope equals the deterministic rebuild; raise ValueError otherwise."""
    if not isinstance(envelope, dict):
        raise ValueError("envelope must be a dict")
    op = envelope.get("domain_operation")
    givens = envelope.get("givens")
    if op not in OP_TO_ORDER or not isinstance(givens, dict):
        raise ValueError("unknown operation or missing givens")
    seed = givens.get("seed")
    _check_seed(seed)
    if envelope != build(seed=seed, domain_operation=op, constraints=constraints):
        raise ValueError("envelope does not match the deterministic rebuild")
    return True


def generate(order, seed):
    order = _resolve(order)
    _check_seed(seed)
    meta = OPS[order]
    spec = _spec(order, seed)
    text = _stem(spec)
    answers = _answers(spec)
    contract_parts = []
    for i, p in enumerate(spec["parts"], 1):
        ch, eq = _CHECK[p["mode"]]
        cp = {"key": "part_%d" % i, "label": p["label"], "checker": ch, "checker_key": ch,
              "equivalence_type": eq}
        if p["mode"] == "A_B_C":
            cp.update({"input_type": "select", "choices": ["A", "B", "C"]})
        elif p["mode"] == "yes_no":
            cp.update({"input_type": "select", "choices": ["是", "否"]})
        contract_parts.append(cp)
    payload = {
        "question_text": text,
        "question": text,
        "correct_answer": dict(answers),
        "answer": answers,
        "answer_type": "multi_part",
        "presentation_mode": "multiple_inputs",
        "component_id": meta["source_anchor_id"],
        "problem_type_id": meta["operation"],
        "source_kind": meta["source_kind"],
        "stage": meta["stage"],
        "assessment_position": meta["assessment_position"],
        "skill_id": meta["skill_id"],
        "variation_available": True,
        "handwriting_allowed": True,
        "answer_contract": {"answer_type": "multi_part", "checker": "multi_part_answer_checker",
                            "parts": contract_parts},
        "reference_solution": list(spec["solution"]),
        "domain_operation": meta["operation"],
        "givens": {"seed": seed, "source_anchor_id": meta["source_anchor_id"]},
    }
    if spec.get("visual"):
        payload["image"] = spec["visual"]["image"]
        payload["visual"] = spec["visual"]
    return payload


def adapt(matrix, *, domain_operation, **_):
    default = _resolve(domain_operation)

    def _generate(order=None, seed=0):
        return generate(default if order is None else order, seed)

    return _generate

SCOPE=('junior_high', '數學3上', '3 幾何與證明', '3-1 證明與推理')
DOMAIN_KEY='junior_high.kangxuan_3up_31_proof_reasoning'
FORMAL={v['operation']:v for v in ({'order': 3, 'operation': 'junior_kx_3up_31_src03', 'skill_id': 'jh_數學3上_GeometricProof', 'source_anchor_id': 'junior_high_math_jh_3_up_3-1_example_001_003', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['A_B_C', 'A_B_C', 'A_B_C']}, {'order': 4, 'operation': 'junior_kx_3up_31_src04', 'skill_id': 'jh_數學3上_GeometricProof', 'source_anchor_id': 'junior_high_math_jh_3_up_3-1_in_class_practice_003_004', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['A_B_C', 'A_B_C', 'A_B_C', 'A_B_C', 'A_B_C']}, {'order': 5, 'operation': 'junior_kx_3up_31_src05', 'skill_id': 'jh_數學3上_GeometricProof', 'source_anchor_id': 'junior_high_math_jh_3_up_3-1_example_002_005', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['A_B_C', 'A_B_C', 'A_B_C']}, {'order': 6, 'operation': 'junior_kx_3up_31_src06', 'skill_id': 'jh_數學3上_GeometricProof', 'source_anchor_id': 'junior_high_math_jh_3_up_3-1_in_class_practice_004_006', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'A_B_C', 'A_B_C', 'A_B_C']}, {'order': 7, 'operation': 'junior_kx_3up_31_src07', 'skill_id': 'jh_數學3上_GeometricProof', 'source_anchor_id': 'junior_high_math_jh_3_up_3-1_example_003_007', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['A_B_C', 'A_B_C', 'A_B_C']}, {'order': 8, 'operation': 'junior_kx_3up_31_src08', 'skill_id': 'jh_數學3上_GeometricProof', 'source_anchor_id': 'junior_high_math_jh_3_up_3-1_in_class_practice_005_008', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['A_B_C', 'A_B_C', 'A_B_C']}, {'order': 9, 'operation': 'junior_kx_3up_31_src09', 'skill_id': 'jh_數學3上_GeometricProof', 'source_anchor_id': 'junior_high_math_jh_3_up_3-1_example_004_009', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['A_B_C', 'A_B_C', 'A_B_C']}, {'order': 10, 'operation': 'junior_kx_3up_31_src10', 'skill_id': 'jh_數學3上_GeometricProof', 'source_anchor_id': 'junior_high_math_jh_3_up_3-1_in_class_practice_006_010', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['A_B_C', 'A_B_C', 'A_B_C']}, {'order': 11, 'operation': 'junior_kx_3up_31_src11', 'skill_id': 'jh_數學3上_GeometricProof', 'source_anchor_id': 'junior_high_math_jh_3_up_3-1_example_005_011', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['A_B_C', 'A_B_C', 'A_B_C', 'A_B_C']}, {'order': 12, 'operation': 'junior_kx_3up_31_src12', 'skill_id': 'jh_數學3上_GeometricProof', 'source_anchor_id': 'junior_high_math_jh_3_up_3-1_in_class_practice_007_012', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['A_B_C', 'A_B_C', 'A_B_C']}, {'order': 13, 'operation': 'junior_kx_3up_31_src13', 'skill_id': 'jh_數學3上_AlgebraicProof', 'source_anchor_id': 'junior_high_math_jh_3_up_3-1_in_class_practice_008_013', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['A_B_C', 'A_B_C', 'A_B_C', 'A_B_C', 'A_B_C']}, {'order': 14, 'operation': 'junior_kx_3up_31_src14', 'skill_id': 'jh_數學3上_AlgebraicProof', 'source_anchor_id': 'junior_high_math_jh_3_up_3-1_in_class_practice_009_014', 'source_kind': 'thinking', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no', 'A_B_C']}, {'order': 15, 'operation': 'junior_kx_3up_31_src15', 'skill_id': 'jh_數學3上_AlgebraicProof', 'source_anchor_id': 'junior_high_math_jh_3_up_3-1_example_006_015', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['A_B_C', 'expression', 'A_B_C']}, {'order': 16, 'operation': 'junior_kx_3up_31_src16', 'skill_id': 'jh_數學3上_AlgebraicProof', 'source_anchor_id': 'junior_high_math_jh_3_up_3-1_in_class_practice_010_016', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['A_B_C', 'expression', 'A_B_C']}, {'order': 17, 'operation': 'junior_kx_3up_31_src17', 'skill_id': 'jh_數學3上_AlgebraicProof', 'source_anchor_id': 'junior_high_math_jh_3_up_3-1_example_007_017', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['A_B_C', 'expression', 'A_B_C']}, {'order': 18, 'operation': 'junior_kx_3up_31_src18', 'skill_id': 'jh_數學3上_AlgebraicProof', 'source_anchor_id': 'junior_high_math_jh_3_up_3-1_in_class_practice_011_018', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['expression', 'A_B_C']}, {'order': 19, 'operation': 'junior_kx_3up_31_src19', 'skill_id': 'jh_數學3上_AlgebraicProof', 'source_anchor_id': 'junior_high_math_jh_3_up_3-1_example_008_019', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['expression', 'A_B_C', 'A_B_C']}, {'order': 20, 'operation': 'junior_kx_3up_31_src20', 'skill_id': 'jh_數學3上_AlgebraicProof', 'source_anchor_id': 'junior_high_math_jh_3_up_3-1_in_class_practice_012_020', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['expression', 'A_B_C', 'A_B_C']}, {'order': 21, 'operation': 'junior_kx_3up_31_src21', 'skill_id': 'jh_數學3上_GeometricProof', 'source_anchor_id': 'junior_high_math_jh_3_up_3-1_in_class_practice_013_021', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, {'order': 22, 'operation': 'junior_kx_3up_31_src22', 'skill_id': 'jh_數學3上_AlgebraicProof', 'source_anchor_id': 'junior_high_math_jh_3_up_3-1_in_class_practice_014_022', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, {'order': 23, 'operation': 'junior_kx_3up_31_src23', 'skill_id': 'jh_數學3上_AlgebraicProof', 'source_anchor_id': 'junior_high_math_jh_3_up_3-1_in_class_practice_015_023', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, {'order': 24, 'operation': 'junior_kx_3up_31_src24', 'skill_id': 'jh_數學3上_GeometricProof', 'source_anchor_id': 'junior_high_math_jh_3_up_3-1_exercise_001_024', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 1, 'grading': 'objective', 'modes': ['A_B_C', 'A_B_C', 'A_B_C']}, {'order': 25, 'operation': 'junior_kx_3up_31_src25', 'skill_id': 'jh_數學3上_GeometricProof', 'source_anchor_id': 'junior_high_math_jh_3_up_3-1_exercise_002_025', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 2, 'grading': 'objective', 'modes': ['A_B_C', 'A_B_C', 'A_B_C', 'number']}, {'order': 26, 'operation': 'junior_kx_3up_31_src26', 'skill_id': 'jh_數學3上_GeometricProof', 'source_anchor_id': 'junior_high_math_jh_3_up_3-1_exercise_003_026', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 3, 'grading': 'objective', 'modes': ['A_B_C', 'A_B_C', 'A_B_C', 'A_B_C']}, {'order': 27, 'operation': 'junior_kx_3up_31_src27', 'skill_id': 'jh_數學3上_AlgebraicProof', 'source_anchor_id': 'junior_high_math_jh_3_up_3-1_exercise_004_027', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 4, 'grading': 'objective', 'modes': ['A_B_C', 'expression', 'A_B_C']}, {'order': 28, 'operation': 'junior_kx_3up_31_src28', 'skill_id': 'jh_數學3上_AlgebraicProof', 'source_anchor_id': 'junior_high_math_jh_3_up_3-1_exercise_005_028', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 5, 'grading': 'objective', 'modes': ['expression', 'A_B_C']}, {'order': 29, 'operation': 'junior_kx_3up_31_src29', 'skill_id': 'jh_數學3上_GeometricProof', 'source_anchor_id': 'junior_high_math_jh_3_up_3-1_exercise_006_029', 'source_kind': 'challenge', 'stage': 'assessment', 'assessment_position': 6, 'grading': 'objective', 'modes': ['yes_no', 'A_B_C', 'yes_no', 'A_B_C']})}
# Host integration: metadata derived from exact abstract contract, no raw source.
import json as _host_json
import re as _host_re
import base64 as _host_b64
import hashlib as _host_sha
import random as _host_random
_raw_generate=globals().get("generate") or globals().get("generate_by_order")
_raw_build=build

OPERATIONS={k:v["order"] for k,v in FORMAL.items()}
_HOST_BY_ORDER={v["order"]:v for v in FORMAL.values()}
SKILLS=tuple(dict.fromkeys(v["skill_id"] for v in FORMAL.values()))
def anchor(order):return _HOST_BY_ORDER[order]["source_anchor_id"]
def skill_for(order):return _HOST_BY_ORDER[order]["skill_id"]
def stage(order):return _HOST_BY_ORDER[order]["stage"]
def mastery_for(order):return _HOST_BY_ORDER[order]["operation"]
def _host_tex(s):
    return _host_re.sub(r"\$([^$]+)\$",lambda m:r"\("+m.group(1)+r"\)",s)
def generate(order,seed):
    row=_HOST_BY_ORDER[order]
    payload=_raw_generate(order,seed) if _raw_generate is not None else _raw_build(seed=seed,domain_operation=row["operation"])
    if payload["component_id"]!=anchor(order) or payload["skill_id"]!=skill_for(order) or payload["problem_type_id"]!=row["operation"]:raise ValueError("source_binding_mismatch")
    parts=payload["answer_contract"]["parts"]
    if len(parts)!=len(row["modes"]):raise ValueError("part_count_mismatch")
    for part,mode in zip(parts,row["modes"]):
        part["mode"]=mode;part["label"]=_host_tex(part["label"])
        if "choices" not in part:part["input_type"]="number" if mode=="number" else "text"
    stem=_host_tex(payload["question_text"])
    payload.update(question=stem,question_text=stem,domain_key=DOMAIN_KEY,source_kind=row["stage"],stage=row["stage"],assessment_position=row["assessment_position"],source_order=order,grading=row["grading"],reference_visibility="after_grade",input_mapping={p["key"]:p["label"] for p in parts},visual_spec=None)
    payload["correct_answer"]=dict(payload["answer"])
    payload["reference_solution"]=[_host_tex(t) if isinstance(t,str) else t for t in payload["reference_solution"]]
    payload["answer_contract"].update(grading=row["grading"],presentation_mode="multiple_inputs")
    visual=payload.pop("visual",None) or {}
    uri=payload.pop("image",None) or visual.get("data_url") or visual.get("image") or visual.get("image_data_url")
    for key in ("svg","givens","params","problem_data","generation_fingerprint","contract_source_kind","order","debug"):
        payload.pop(key,None)
    if uri:
        from core.junior_generated_visual import data_url
        if not uri.startswith("data:image/svg+xml;base64,"):raise ValueError("unexpected_generated_visual")
        svg=_host_b64.b64decode(uri.split(",",1)[1],validate=True).decode("utf8")
        payload["image_base64"]=data_url([{"svg":svg}])
        payload["visual_spec"]={"kind":"image","placement":"stem","handwriting_allowed":True,"alt":visual.get("alt","本題原創示意圖")}
    if order in (11, 12) and payload.get("visual_spec"):
        payload["visual_spec"]["choice_panels"]=True
    return payload
def build(*,seed,domain_operation,constraints=None):
    if domain_operation not in OPERATIONS:raise ValueError("unknown operation")
    if seed is None:seed=_host_random.SystemRandom().getrandbits(32)
    if not isinstance(seed,int) or isinstance(seed,bool):raise ValueError("seed must be int")
    payload=generate(OPERATIONS[domain_operation],seed)
    return {"domain_operation":domain_operation,"answer":payload["answer"],"givens":{"seed":seed,"source_anchor_id":payload["component_id"]},"generation_fingerprint":_host_sha.sha256((str(domain_operation)+"|"+str(seed)).encode()).hexdigest()}
def validate(envelope,*,constraints=None):
    try:return build(seed=envelope["givens"]["seed"],domain_operation=envelope["domain_operation"],constraints=constraints)==envelope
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
