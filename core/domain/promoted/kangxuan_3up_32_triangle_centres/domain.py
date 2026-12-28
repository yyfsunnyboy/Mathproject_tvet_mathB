# -*- coding: utf-8 -*-
"""Isolated candidate generator for 3-2 triangle centres (junior_kangxuan_3up_32_triangle_centres).

Standard library only.  Exact arithmetic uses fractions.Fraction; every task is
seeded with random.Random("kx32|<operation>|<seed>").  Diagrams are original,
self-contained SVG images (base64 data URLs) drawn from true coordinates
(circumcenter, side-weighted incenter, vertex-mean centroid).
This is a candidate only; it is NOT release approval.

Public API
    build(*, seed, domain_operation, constraints=None) -> envelope
    validate(envelope, *, constraints=None) -> bool
    adapt(matrix, *, domain_operation, **_) -> generate(order, seed)
    generate(order, seed) -> full payload
"""
import base64
import math
import random
from fractions import Fraction as F

_RAW_DOMAIN_KEY = "junior_kangxuan_3up_32_triangle_centres"

_SKILL = {
    "CIRC": "jh_數學3上_CircumcenterOfTriangle",
    "INC": "jh_數學3上_IncenterOfTriangle",
    "CEN": "jh_數學3上_CentroidOfTriangle",
}
_MODE_NAME = {"n": "number", "e": "expression", "y": "yes_no", "c": "A_B_C"}

# order, skill, anchor tag, source_kind, stage, assessment_position, modes
_ROWS = [
    (1, "CIRC", "example_001", "textbook_example", "basic", None, "n"),
    (2, "CIRC", "in_class_practice_001", "in_class_practice", "advanced", None, "nnn"),
    (3, "CIRC", "example_002", "textbook_example", "basic", None, "n"),
    (4, "CIRC", "in_class_practice_002", "in_class_practice", "advanced", None, "nn"),
    (5, "CIRC", "example_003", "textbook_example", "basic", None, "n"),
    (6, "CIRC", "in_class_practice_003", "in_class_practice", "advanced", None, "e"),
    (7, "CIRC", "example_004", "textbook_example", "basic", None, "n"),
    (8, "CIRC", "in_class_practice_004", "in_class_practice", "advanced", None, "n"),
    (9, "INC", "example_005", "textbook_example", "basic", None, "n"),
    (10, "INC", "in_class_practice_005", "in_class_practice", "advanced", None, "nn"),
    (11, "INC", "example_006", "textbook_example", "basic", None, "cc"),
    (12, "INC", "in_class_practice_006", "in_class_practice", "advanced", None, "n"),
    (13, "INC", "example_007", "textbook_example", "basic", None, "cc"),
    (14, "INC", "in_class_practice_007", "in_class_practice", "advanced", None, "n"),
    (15, "INC", "example_008", "textbook_example", "basic", None, "ccc"),
    (16, "INC", "in_class_practice_008", "in_class_practice", "advanced", None, "n"),
    (17, "CEN", "in_class_practice_009", "in_class_practice", "advanced", None, "n"),
    (18, "CEN", "example_009", "textbook_example", "basic", None, "ccc"),
    (19, "CEN", "in_class_practice_010", "in_class_practice", "advanced", None, "cc"),
    (20, "CEN", "example_010", "textbook_example", "basic", None, "n"),
    (21, "CEN", "in_class_practice_011", "in_class_practice", "advanced", None, "n"),
    (22, "CEN", "example_011", "textbook_example", "basic", None, "nn"),
    (23, "CEN", "in_class_practice_012", "in_class_practice", "advanced", None, "n"),
    (24, "CEN", "example_012", "textbook_example", "basic", None, "n"),
    (25, "CEN", "in_class_practice_013", "in_class_practice", "advanced", None, "n"),
    (26, "CIRC", "in_class_practice_014", "concept_check", "basic", None, "y"),
    (27, "CIRC", "in_class_practice_015", "concept_check", "basic", None, "y"),
    (28, "INC", "in_class_practice_016", "concept_check", "basic", None, "y"),
    (29, "CEN", "in_class_practice_017", "concept_check", "basic", None, "y"),
    (30, "CEN", "in_class_practice_018", "concept_check", "basic", None, "y"),
    (31, "CIRC", "exercise_001", "section_assessment", "assessment", 1, "nn"),
    (32, "INC", "exercise_002", "section_assessment", "assessment", 2, "nn"),
    (33, "INC", "exercise_003", "section_assessment", "assessment", 3, "n"),
    (34, "CEN", "exercise_004", "section_assessment", "assessment", 4, "nn"),
    (35, "CEN", "exercise_005", "section_assessment", "assessment", 5, "nn"),
    (36, "CEN", "exercise_006", "section_assessment", "assessment", 6, "e"),
    (37, "INC", "exercise_007", "challenge", "assessment", 7, "ycyc"),
]


def _make_ops():
    out = []
    for order, sk, tag, kind, stage, pos, modes in _ROWS:
        out.append({
            "order": order,
            "operation": "junior_kx_3up_32_src%02d" % order,
            "skill_id": _SKILL[sk],
            "source_anchor_id": "junior_high_math_jh_3_up_3-2_%s_%03d" % (tag, order),
            "source_kind": kind,
            "stage": stage,
            "assessment_position": pos,
            "modes": [_MODE_NAME[ch] for ch in modes],
        })
    return out


OPS = _make_ops()
_RAW_OPERATIONS = [o["operation"] for o in OPS]
_BY_OP = dict((o["operation"], o) for o in OPS)
VISUAL_ORDERS = frozenset(list(range(1, 26)) + list(range(32, 38)))

# ---------------------------------------------------------------- text helpers
ANG = "\\angle "
TRI = "\\triangle "
DEG = "^\\circ"


def fnum(x):
    x = F(x)
    if x.denominator == 1:
        return str(x.numerator)
    return "%d/%d" % (x.numerator, x.denominator)


def tex(x):
    x = F(x)
    if x.denominator == 1:
        return str(x.numerator)
    return "\\frac{%d}{%d}" % (x.numerator, x.denominator)


def rad_expr(c, t):
    c = F(c)
    n, d = c.numerator, c.denominator
    head = "sqrt(%d)" % t if n == 1 else "%d*sqrt(%d)" % (n, t)
    return head if d == 1 else "%s/%d" % (head, d)


def rad_tex(c, t):
    c = F(c)
    n, d = c.numerator, c.denominator
    top = "\\sqrt{%d}" % t if n == 1 else "%d\\sqrt{%d}" % (n, t)
    return top if d == 1 else "\\frac{%s}{%d}" % (top, d)


def mj(s):
    return "\\(" + s + "\\)"


def ma(name):
    return mj(ANG + name)


def md(name, val):
    return mj(ANG + name + " = " + tex(val) + DEG)


def mt(name):
    return mj(TRI + name)


def ml(name, val):
    return mj(name + " = " + tex(val))


def _join(*lines):
    return "\n".join(lines)


def _lin(p, q):
    t = "x" if p == 1 else ("-x" if p == -1 else "%dx" % p)
    if q > 0:
        t += "+%d" % q
    elif q < 0:
        t += "-%d" % (-q)
    return t


# ---------------------------------------------------------------- geometry
def dist(p, q):
    return math.hypot(p[0] - q[0], p[1] - q[1])


def circumcenter(a, b, c):
    ax, ay = a
    bx, by = b
    cx, cy = c
    d = 2.0 * (ax * (by - cy) + bx * (cy - ay) + cx * (ay - by))
    a2, b2, c2 = ax * ax + ay * ay, bx * bx + by * by, cx * cx + cy * cy
    ux = (a2 * (by - cy) + b2 * (cy - ay) + c2 * (ay - by)) / d
    uy = (a2 * (cx - bx) + b2 * (ax - cx) + c2 * (bx - ax)) / d
    return (ux, uy)


def incenter(a, b, c):
    la, lb, lc = dist(b, c), dist(c, a), dist(a, b)
    s = la + lb + lc
    return ((la * a[0] + lb * b[0] + lc * c[0]) / s,
            (la * a[1] + lb * b[1] + lc * c[1]) / s)


def centroid(a, b, c):
    return ((a[0] + b[0] + c[0]) / 3.0, (a[1] + b[1] + c[1]) / 3.0)


def midpoint(p, q):
    return ((p[0] + q[0]) / 2.0, (p[1] + q[1]) / 2.0)


def area(*pts):
    s = 0.0
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]
        x2, y2 = pts[(i + 1) % n]
        s += x1 * y2 - x2 * y1
    return abs(s) / 2.0


def inradius(a, b, c):
    return 2.0 * area(a, b, c) / (dist(a, b) + dist(b, c) + dist(c, a))


def foot(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)
    return (a[0] + t * dx, a[1] + t * dy)


def line_inter(p1, p2, p3, p4):
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    x4, y4 = p4
    d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / d
    return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))


def _line_dist(p, a, b):
    return abs((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) / dist(a, b)


def _tri_angles(A, B, C):
    """Vertices on the unit circle (centre at origin) whose angles are A, B, C degrees."""
    pb = -90.0 - A
    th = [pb - 2.0 * C, pb, pb + 2.0 * A]
    return [(math.cos(math.radians(t)), math.sin(math.radians(t))) for t in th]


def _tri_sides(a, b, c):
    """a=BC, b=CA, c=AB; B at origin, C on x axis. Returns A, B, C."""
    x = (a * a + c * c - b * b) / (2.0 * a)
    y = math.sqrt(c * c - x * x)
    return (x, y), (0.0, 0.0), (float(a), 0.0)


# ---------------------------------------------------------------- SVG renderer
_W, _H = 340, 270
_STYLE = {
    "side": 'stroke="#1f2937" stroke-width="2" fill="none"',
    "aux": 'stroke="#2563eb" stroke-width="1.4" fill="none"',
    "dash": 'stroke="#6b7280" stroke-width="1.2" stroke-dasharray="4 3" fill="none"',
    "med": 'stroke="#059669" stroke-width="1.4" fill="none"',
}


def _ref(pts, r):
    return pts[r] if isinstance(r, str) else r


def _render(panels, alt):
    total = _H * len(panels)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="100%%" '
           'style="max-width:380px;height:auto" role="img" aria-label="%s">' % (_W, total, alt),
           '<rect x="0" y="0" width="%d" height="%d" fill="#ffffff"/>' % (_W, total)]
    meta = []
    for i, pn in enumerate(panels):
        pts = pn["points"]
        title = pn.get("title")
        xs, ys = [], []
        for q in pts.values():
            xs.append(q[0])
            ys.append(q[1])
        for sg in pn.get("segs", []):
            for e in sg[:2]:
                q = _ref(pts, e)
                xs.append(q[0])
                ys.append(q[1])
        for cr in pn.get("circles", []):
            c = _ref(pts, cr[0])
            xs += [c[0] - cr[1], c[0] + cr[1]]
            ys += [c[1] - cr[1], c[1] + cr[1]]
        for sm in pn.get("semis", []):
            c = _ref(pts, sm[0])
            xs += [c[0] - sm[1], c[0] + sm[1]]
            ys += [c[1], c[1] + sm[1]]
        minx, maxx, miny, maxy = min(xs), max(xs), min(ys), max(ys)
        margin = 34.0
        top = 22.0 if title else 0.0
        availw = _W - 2 * margin
        availh = _H - 2 * margin - top
        s = min(availw / max(maxx - minx, 1e-9), availh / max(maxy - miny, 1e-9))
        ox = margin + (availw - s * (maxx - minx)) / 2.0 - s * minx
        oy = i * _H + top + margin + (availh - s * (maxy - miny)) / 2.0 + s * maxy

        def px(q, ox=ox, oy=oy, s=s):
            return (ox + s * q[0], oy - s * q[1])

        for cr in pn.get("circles", []):
            c = px(_ref(pts, cr[0]))
            out.append('<circle data-panel="%d" data-role="%s" cx="%.2f" cy="%.2f" r="%.2f" '
                       'fill="none" stroke="#9ca3af" stroke-width="1.2"/>' % (i, cr[2], c[0], c[1], s * cr[1]))
        for sm in pn.get("semis", []):
            cw = _ref(pts, sm[0])
            a = px((cw[0] - sm[1], cw[1]))
            b = px((cw[0] + sm[1], cw[1]))
            cc = px(cw)
            out.append('<path data-panel="%d" data-role="%s" data-cx="%.2f" data-cy="%.2f" data-r="%.2f" '
                       'd="M %.2f %.2f A %.2f %.2f 0 0 1 %.2f %.2f" fill="none" stroke="#9ca3af" '
                       'stroke-width="1.2"/>' % (i, sm[2], cc[0], cc[1], s * sm[1], a[0], a[1],
                                                 s * sm[1], s * sm[1], b[0], b[1]))
        for sg in pn.get("segs", []):
            p1, p2 = px(_ref(pts, sg[0])), px(_ref(pts, sg[1]))
            nm = "%s-%s" % (sg[0], sg[1]) if isinstance(sg[0], str) and isinstance(sg[1], str) else ""
            out.append('<line data-panel="%d" data-seg="%s" x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" %s/>'
                       % (i, nm, p1[0], p1[1], p2[0], p2[1], _STYLE[sg[2]]))
        for rt in pn.get("rights", []):
            v = px(pts[rt[0]])
            u1 = (px(pts[rt[1]])[0] - v[0], px(pts[rt[1]])[1] - v[1])
            u2 = (px(pts[rt[2]])[0] - v[0], px(pts[rt[2]])[1] - v[1])
            n1, n2 = math.hypot(*u1), math.hypot(*u2)
            e1 = (11.0 * u1[0] / n1, 11.0 * u1[1] / n1)
            e2 = (11.0 * u2[0] / n2, 11.0 * u2[1] / n2)
            out.append('<path data-panel="%d" data-role="right" d="M %.2f %.2f L %.2f %.2f L %.2f %.2f" '
                       'fill="none" stroke="#1f2937" stroke-width="1.2"/>'
                       % (i, v[0] + e1[0], v[1] + e1[1], v[0] + e1[0] + e2[0], v[1] + e1[1] + e2[1],
                          v[0] + e2[0], v[1] + e2[1]))
        verts = pn.get("verts") or list(pts.keys())
        vc = (sum(px(pts[n])[0] for n in verts) / len(verts), sum(px(pts[n])[1] for n in verts) / len(verts))
        label_centres = []
        label_lines = [(px(_ref(pts, sg[0])), px(_ref(pts, sg[1]))) for sg in pn.get("segs", [])]
        label_circles = [(px(_ref(pts, cr[0])), s * cr[1]) for cr in pn.get("circles", [])]
        plotted_points = {name: px(q) for name, q in pts.items()}
        def point_seg_dist(q, a, b):
            u = (b[0]-a[0], b[1]-a[1])
            l2 = u[0]*u[0]+u[1]*u[1]
            t = min(1., max(0., ((q[0]-a[0])*u[0]+(q[1]-a[1])*u[1])/max(l2, 1e-9)))
            return math.hypot(q[0]-a[0]-t*u[0], q[1]-a[1]-t*u[1])
        def choose_label(name, p, preferred):
            # Label positions use glyph centre; keep all text off edges, construction rays and other labels.
            candidates=[(preferred[0],preferred[1]-5.)]
            for radius in (14., 20., 26.):
                for angle_i in range(16):
                    t=angle_i*math.pi/8.
                    candidates.append((p[0]+radius*math.cos(t),p[1]+radius*math.sin(t)))
            def score(q):
                if not (10. <= q[0] <= _W-10. and i*_H+top+9. <= q[1] <= (i+1)*_H-11.): return -1e8
                line_clear=min([point_seg_dist(q,a,b) for a,b in label_lines]+[100.])
                circle_clear=min([abs(math.hypot(q[0]-o[0],q[1]-o[1])-r) for o,r in label_circles]+[100.])
                dots=min([math.hypot(q[0]-v[0],q[1]-v[1]) for k,v in plotted_points.items() if k!=name]+[100.])
                others=min([math.hypot(q[0]-v[0],q[1]-v[1]) for v in label_centres]+[100.])
                penalty=3*max(0,8-line_clear)+2*max(0,8-circle_clear)+3*max(0,12-dots)+4*max(0,15-others)
                return -penalty-0.06*math.hypot(q[0]-candidates[0][0],q[1]-candidates[0][1])-0.08*math.hypot(q[0]-p[0],q[1]-p[1])
            chosen=max(candidates,key=score);label_centres.append(chosen)
            return chosen[0],chosen[1]+5.
        for name, q in pts.items():
            p = px(q)
            out.append('<circle data-panel="%d" data-pt="%s" cx="%.2f" cy="%.2f" r="3" fill="#dc2626"/>'
                       % (i, name, p[0], p[1]))
            dx, dy = p[0] - vc[0], p[1] - vc[1]
            dd = math.hypot(dx, dy)
            if dd < 18.0:
                lx, ly = p[0] + 9.0, p[1] - 7.0
            else:
                lx, ly = p[0] + 14.0 * dx / dd, p[1] + 14.0 * dy / dd + 5.0
            lx, ly = choose_label(name, p, (lx, ly))
            out.append('<text data-panel="%d" data-label="%s" x="%.2f" y="%.2f" font-size="14" '
                       'text-anchor="middle" fill="#111827">%s</text>' % (i, name, lx, ly, name))
        if title:
            out.append('<text x="10" y="%d" font-size="13" fill="#374151">%s</text>' % (i * _H + 16, title))
        meta.append({
            "index": i,
            "points": dict((k, [round(v[0], 6), round(v[1], 6)]) for k, v in pts.items()),
            "transform": {"scale": s, "ox": ox, "oy": oy},
        })
    out.append("</svg>")
    svg = "".join(out)
    url = "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return {"type": "svg", "image_data_url": url, "alt": alt, "viewBox": [_W, total],
            "responsive": True, "panels": meta}


# ---------------------------------------------------------------- generic pickers
TRIPLES = [(3, 4, 5), (5, 12, 13), (8, 15, 17), (7, 24, 25), (20, 21, 29), (12, 35, 37), (9, 40, 41)]
LABELSETS = [("P", "Q", "R"), ("X", "Y", "Z"), ("D", "E", "F"), ("K", "L", "M")]


def pick_triple(rng, maxc=50):
    cands = [(a * k, b * k, c * k) for a, b, c in TRIPLES for k in range(1, 6) if c * k <= maxc]
    a, b, c = rng.choice(cands)
    if rng.random() < 0.5:
        a, b = b, a
    return a, b, c


def _pick_iso(rng, pred=None, maxl=50):
    """Return (m, h, L): half base, height, equal side."""
    cands = []
    for a, b, c in TRIPLES:
        for k in range(1, 6):
            if c * k <= maxl:
                cands.append((a * k, b * k, c * k))
                cands.append((b * k, a * k, c * k))
    if pred is not None:
        cands = [t for t in cands if pred(t)]
    return rng.choice(cands)


def _acute_angles(rng):
    while True:
        A, B = rng.randint(40, 80), rng.randint(40, 80)
        C = 180 - A - B
        if 35 <= C <= 85:
            return A, B, C


def _scalene(rng, lo=5, hi=13):
    while True:
        a, b, c = rng.randint(lo, hi), rng.randint(lo, hi), rng.randint(lo, hi)
        if len(set((a, b, c))) < 3:
            continue
        if a + b <= c or b + c <= a or a + c <= b:
            continue
        x = (a * a + c * c - b * b) / (2.0 * a)
        if c * c - x * x < 9.0:
            continue
        return a, b, c


def _choices(rng, k, correct, wrongs):
    items = [(correct, True)] + [(w, False) for w in wrongs]
    rng.shuffle(items)
    letters = "ABC"
    lines = ["(%d)(%s) %s" % (k, letters[i], t) for i, (t, _) in enumerate(items)]
    ans = letters[[ok for _, ok in items].index(True)]
    return lines, ans


def N(label, value):
    return {"mode": "number", "label": label, "answer": F(value)}


def E(label, expr):
    return {"mode": "expression", "label": label, "answer": expr}


def Y(label, truth):
    return {"mode": "yes_no", "label": label, "answer": "是" if truth else "否"}


def C(label, letter):
    return {"mode": "A_B_C", "label": label, "answer": letter}


def _sides(a="A", b="B", c="C"):
    return [(a, b, "side"), (b, c, "side"), (c, a, "side")]


# ---------------------------------------------------------------- operations 1-8 (circumcenter)
def b01(rng):
    A, B, C_ = _acute_angles(rng)
    pA, pB, pC = _tri_angles(A, B, C_)
    O = circumcenter(pA, pB, pC)
    panel = {"points": {"A": pA, "B": pB, "C": pC, "O": O}, "verts": ["A", "B", "C"],
             "segs": _sides() + [("O", "B", "aux"), ("O", "C", "aux")],
             "circles": [("O", 1.0, "circumcircle")]}
    stem = _join("在銳角三角形 " + mt("ABC") + " 中，O 為外心，" + md("A", A) + "。",
                 "求 " + ma("BOC") + " 的度數（取小於 180° 的角）。")
    sol = ["外心 O 是外接圓的圓心，" + ma("BOC") + " 是弧 BC 所對的圓心角，" + ma("A") + " 是同弧所對的圓周角。",
           "圓心角等於圓周角的 2 倍：" + mj(ANG + "BOC = 2\\times %d%s = %d%s" % (A, DEG, 2 * A, DEG)) + "。"]
    return {"stem": stem, "parts": [N("∠BOC（度）", 2 * A)], "solution": sol, "panels": [panel],
            "alt": "銳角三角形與外接圓，外心在三角形內部"}


def b02(rng):
    A, B, C_ = _acute_angles(rng)
    pA, pB, pC = _tri_angles(A, B, C_)
    O = circumcenter(pA, pB, pC)
    y = 90 - C_
    panel = {"points": {"A": pA, "B": pB, "C": pC, "O": O}, "verts": ["A", "B", "C"],
             "segs": _sides() + [("O", "A", "aux"), ("O", "B", "aux"), ("O", "C", "aux")],
             "circles": [("O", 1.0, "circumcircle")]}
    stem = _join("在銳角三角形 " + mt("ABC") + " 中，O 為外心，已知 " + md("AOC", 2 * B) + "，" + md("ABO", y) + "。",
                 "(1) 求 " + ma("ABC") + "。",
                 "(2) 求 " + ma("AOB") + "（取小於 180° 的角）。",
                 "(3) 求 " + ma("ACB") + "。")
    sol = ["(1) 圓周角 " + ma("ABC") + " 是圓心角 " + ma("AOC") + " 的一半，所以等於 %d°。" % B,
           "(2) OA = OB，" + mt("AOB") + " 是等腰三角形，" + mj(ANG + "AOB = 180^\\circ-2\\times %d^\\circ = %d^\\circ" % (y, 2 * C_)) + "。",
           "(3) 圓周角是圓心角的一半，" + ma("ACB") + " = %d°。" % C_]
    return {"stem": stem,
            "parts": [N("∠ABC（度）", B), N("∠AOB（度）", 2 * C_), N("∠ACB（度）", C_)],
            "solution": sol, "panels": [panel], "alt": "銳角三角形外接圓與半徑 OA、OB、OC"}


def b03(rng):
    A = rng.randint(100, 150)
    B = rng.randint(15, 165 - A)
    C_ = 180 - A - B
    pA, pB, pC = _tri_angles(A, B, C_)
    O = circumcenter(pA, pB, pC)
    panel = {"points": {"A": pA, "B": pB, "C": pC, "O": O}, "verts": ["A", "B", "C"],
             "segs": _sides() + [("O", "B", "aux"), ("O", "C", "aux")],
             "circles": [("O", 1.0, "circumcircle")]}
    stem = _join("在鈍角三角形 " + mt("ABC") + " 中，" + md("A", A) + " 為鈍角，O 為外心。",
                 "求 " + ma("BOC") + " 的度數（取小於 180° 的角）。")
    sol = ["鈍角 A 所對的弧 BC（不含 A）是優弧，所對圓心角為 2 × %d° = %d°，" % (A, 2 * A) + "超過 180°。",
           "所以小於 180° 的 " + ma("BOC") + " = 360° − %d° = %d°。" % (2 * A, 360 - 2 * A)]
    return {"stem": stem, "parts": [N("∠BOC（度）", 360 - 2 * A)], "solution": sol, "panels": [panel],
            "alt": "鈍角三角形與外接圓，外心在三角形外部"}


def b04(rng):
    c = rng.randrange(60, 141, 2)
    B = (math.cos(math.radians(-90 - c / 2.0)), math.sin(math.radians(-90 - c / 2.0)))
    Cc = (math.cos(math.radians(-90 + c / 2.0)), math.sin(math.radians(-90 + c / 2.0)))
    a1 = math.radians(90 + rng.randint(-25, 25))
    a2 = math.radians(-90 + rng.choice([-1, 1]) * c / 4.0)
    A1 = (math.cos(a1), math.sin(a1))
    A2 = (math.cos(a2), math.sin(a2))
    O = (0.0, 0.0)
    panels = []
    for A, t in ((A1, "圖一：A 在優弧 BC 上"), (A2, "圖二：A 在劣弧 BC 上")):
        panels.append({"title": t, "points": {"A": A, "B": B, "C": Cc, "O": O}, "verts": ["A", "B", "C"],
                       "segs": _sides() + [("O", "B", "aux"), ("O", "C", "aux")],
                       "circles": [("O", 1.0, "circle")]})
    stem = _join("圓 O 上有三點 A、B、C，已知 " + md("BOC", c) + "（取小於 180° 的角）。點 A 的位置有兩種可能（見圖一、圖二）。",
                 "(1) 圖一中 A 在優弧 BC 上，求 " + ma("BAC") + "（銳角）。",
                 "(2) 圖二中 A 在劣弧 BC 上，求 " + ma("BAC") + "（鈍角）。")
    sol = ["A 在優弧上時，圓周角是圓心角的一半：" + mj(ANG + "BAC = %d^\\circ" % (c // 2)) + "。",
           "A 在劣弧上時，圓周角所對的弧是優弧，" + mj(ANG + "BAC = 180^\\circ-%d^\\circ = %d^\\circ" % (c // 2, 180 - c // 2)) + "。"]
    return {"stem": stem,
            "parts": [N("A 在優弧上時 ∠BAC（銳角，度）", c // 2), N("A 在劣弧上時 ∠BAC（鈍角，度）", 180 - c // 2)],
            "solution": sol, "panels": panels, "alt": "同一個圓上 A 在優弧與劣弧兩種位置的圖"}


def b05(rng):
    a, b, c = pick_triple(rng, 50)
    P_, Q_, R_ = rng.choice(LABELSETS)
    pts = {P_: (float(a), 0.0), Q_: (0.0, float(b)), R_: (0.0, 0.0)}
    pts["O"] = circumcenter(pts[P_], pts[Q_], pts[R_])
    panel = {"points": pts, "verts": [P_, Q_, R_], "segs": _sides(P_, Q_, R_),
             "circles": [("O", c / 2.0, "circumcircle")], "rights": [(R_, P_, Q_)]}
    stem = _join("在 " + mt(P_ + Q_ + R_) + " 中，" + mj(ANG + R_ + " = 90^\\circ") + "，"
                 + ml(R_ + P_, a) + "，" + ml(R_ + Q_, b) + "。",
                 "O 為此三角形的外心，求外接圓的半徑。")
    sol = ["直角三角形的外心是斜邊中點，外接圓半徑為斜邊的一半。",
           "斜邊 " + mj(P_ + Q_ + " = \\sqrt{%d^2+%d^2} = %d" % (a, b, c)) + "，半徑 " + mj(tex(F(c, 2))) + "。"]
    return {"stem": stem, "parts": [N("外接圓半徑", F(c, 2))], "solution": sol, "panels": [panel],
            "alt": "直角三角形與外接圓"}


def b06(rng):
    s = rng.randint(2, 12)
    A, B, C_ = (0.0, s * math.sqrt(3.0)), (0.0, 0.0), (float(s), 0.0)
    O = circumcenter(A, B, C_)
    panel = {"points": {"A": A, "B": B, "C": C_, "O": O}, "verts": ["A", "B", "C"],
             "segs": _sides() + [("O", "B", "aux")], "circles": [("O", float(s), "circumcircle")],
             "rights": [("B", "A", "C")]}
    stem = _join("在 " + mt("ABC") + " 中，" + mj(ANG + "B = 90^\\circ") + "，O 為外心，且 " + mj("OB = BC = %d" % s) + "。",
                 "求 " + mt("ABC") + " 的面積（以最簡根式作答，例如 6\\sqrt{2} 可輸入 6*sqrt(2)）。")
    coef = F(s * s, 2)
    sol = ["直角三角形的外心 O 是斜邊 AC 的中點，所以 OB = OA = OC，AC = 2 × %d = %d。" % (s, 2 * s),
           "BC = %d = AC 的一半，所以 " % s + ma("A") + " = 30°，AB = " + mj("%d\\sqrt{3}" % s) + "。",
           "面積 = " + mj("\\frac{1}{2}\\times %d\\times %d\\sqrt{3} = %s" % (s, s, rad_tex(coef, 3))) + "。"]
    return {"stem": stem, "parts": [E("△ABC 的面積（最簡根式）", rad_expr(coef, 3))], "solution": sol,
            "panels": [panel], "alt": "30-60-90 直角三角形與外接圓"}


def b07(rng):
    m, h, L = _pick_iso(rng, lambda t: t[0] > t[1], 30)
    A, B, C_ = (0.0, float(h)), (-float(m), 0.0), (float(m), 0.0)
    O = circumcenter(A, B, C_)
    R = F(L * L, 2 * h)
    panel = {"points": {"A": A, "B": B, "C": C_, "O": O}, "verts": ["A", "B", "C"],
             "segs": _sides() + [("O", "A", "aux")], "circles": [("O", float(R), "circumcircle")]}
    stem = _join("在 " + mt("ABC") + " 中，" + mj("AB = AC = %d" % L) + "，" + mj("BC = %d" % (2 * m)) + "，"
                 + ma("A") + " 為鈍角，O 為外心。", "求外接圓的半徑。")
    sol = ["作 A 到 BC 的高，垂足為 BC 中點 D，BD = %d，AD = " % m + mj("\\sqrt{%d^2-%d^2} = %d" % (L, m, h)) + "。",
           "外心 O 在 AD 的延長線上（三角形外部），由 " + mj("R=\\frac{AB^2}{2\\cdot AD}") + " 得 R = "
           + mj("\\frac{%d^2}{2\\times %d} = %s" % (L, h, tex(R))) + "。"]
    return {"stem": stem, "parts": [N("外接圓半徑", R)], "solution": sol, "panels": [panel],
            "alt": "鈍角等腰三角形與外接圓，外心在三角形外部"}


def b08(rng):
    m, h, L = _pick_iso(rng, lambda t: t[1] > t[0], 30)
    A, B, C_ = (0.0, float(h)), (-float(m), 0.0), (float(m), 0.0)
    O = circumcenter(A, B, C_)
    R = F(L * L, 2 * h)
    panel = {"points": {"A": A, "B": B, "C": C_, "O": O}, "verts": ["A", "B", "C"],
             "segs": _sides() + [("O", "A", "aux")], "circles": [("O", float(R), "circumcircle")]}
    stem = _join("在銳角三角形 " + mt("ABC") + " 中，" + mj("AB = AC = %d" % L) + "，" + mj("BC = %d" % (2 * m)) + "，O 為外心。",
                 "求外接圓的半徑。")
    sol = ["作 A 到 BC 的高 AD，BD = %d，AD = " % m + mj("\\sqrt{%d^2-%d^2} = %d" % (L, m, h)) + "。",
           "外心 O 在 AD 上（三角形內部），R = " + mj("\\frac{AB^2}{2\\cdot AD} = \\frac{%d^2}{2\\times %d} = %s" % (L, h, tex(R))) + "。"]
    return {"stem": stem, "parts": [N("外接圓半徑", R)], "solution": sol, "panels": [panel],
            "alt": "銳角等腰三角形與外接圓，外心在三角形內部"}


# ---------------------------------------------------------------- operations 9-16 (incenter)
def _inc_panel(A, B, C_, title=None):
    pA, pB, pC = _tri_angles(A, B, C_)
    I = incenter(pA, pB, pC)
    p = {"points": {"A": pA, "B": pB, "C": pC, "I": I}, "verts": ["A", "B", "C"],
         "segs": _sides() + [("I", "A", "dash"), ("I", "B", "aux"), ("I", "C", "aux")],
         "circles": [("I", inradius(pA, pB, pC), "incircle")]}
    if title:
        p["title"] = title
    return p


def b09(rng):
    while True:
        A = rng.randrange(40, 101, 2)
        B = rng.randint(40, 80)
        C_ = 180 - A - B
        if C_ >= 30:
            break
    ans = 90 + A // 2
    stem = _join("I 為 " + mt("ABC") + " 的內心，" + md("A", A) + "。", "求 " + ma("BIC") + " 的度數。")
    sol = ["BI、CI 為 ∠B、∠C 的角平分線，所以 ∠IBC + ∠ICB = (∠B + ∠C) ÷ 2 = (180° − %d°) ÷ 2 = %d°。" % (A, 90 - A // 2),
           "∠BIC = 180° − %d° = %d°。" % (90 - A // 2, ans)]
    return {"stem": stem, "parts": [N("∠BIC（度）", ans)], "solution": sol, "panels": [_inc_panel(A, B, C_)],
            "alt": "三角形與內切圓，內心 I 在三角形內部"}


def b10(rng):
    while True:
        A1 = rng.randrange(40, 101, 2)
        B1 = rng.randint(40, 80)
        C1 = 180 - A1 - B1
        if C1 >= 30:
            break
    theta = rng.randint(108, 138)
    A2 = 2 * theta - 180
    while True:
        B2 = rng.randint(30, 100)
        C2 = 180 - A2 - B2
        if C2 >= 30:
            break
    stem = _join("I 為三角形 ABC 的內心（圖一、圖二是兩個不同的三角形）。",
                 "(1) 圖一中 " + md("A", A1) + "，求 " + ma("BIC") + "。",
                 "(2) 圖二中 " + md("BIC", theta) + "，求 " + ma("A") + "。")
    sol = ["內心公式：" + mj(ANG + "BIC = 90^\\circ+\\frac{1}{2}" + ANG + "A") + "。",
           "(1) 90° + %d° ÷ 2 = %d°。" % (A1, 90 + A1 // 2),
           "(2) ∠A = 2 × (%d° − 90°) = %d°。" % (theta, A2)]
    return {"stem": stem,
            "parts": [N("圖一 ∠BIC（度）", 90 + A1 // 2), N("圖二 ∠A（度）", A2)],
            "solution": sol,
            "panels": [_inc_panel(A1, B1, C1, "圖一"), _inc_panel(A2, B2, C2, "圖二")],
            "alt": "兩個三角形與各自的內切圓及內心"}


def _inc_feet_panel(a, b, c, with_feet=True, extra_segs=None):
    A, B, C_ = _tri_sides(a, b, c)
    I = incenter(A, B, C_)
    pts = {"A": A, "B": B, "C": C_, "I": I}
    segs = _sides() + [("I", "A", "aux"), ("I", "B", "aux"), ("I", "C", "aux")]
    if with_feet:
        pts["D"] = foot(I, B, C_)
        pts["E"] = foot(I, C_, A)
        pts["F"] = foot(I, A, B)
        segs += [("I", "D", "dash"), ("I", "E", "dash"), ("I", "F", "dash")]
    return {"points": pts, "verts": ["A", "B", "C"], "segs": segs,
            "circles": [("I", inradius(A, B, C_), "incircle")]}


def _gcd3(x, y, z):
    return math.gcd(math.gcd(x, y), z)


def _ratio(x, y, z):
    g = _gcd3(x, y, z)
    return "%d:%d:%d" % (x // g, y // g, z // g)


def b11(rng):
    a, b, c = _scalene(rng, 5, 13)
    panel = _inc_feet_panel(a, b, c)
    l1, ans1 = _choices(rng, 1,
                        "I 在 ∠A、∠B、∠C 的角平分線上，角平分線上的點到角的兩邊等距，所以 ID = IE = IF",
                        ["I 是三邊垂直平分線的交點，所以 I 到三個頂點等距，因此 ID = IE = IF",
                         "I 是三條中線的交點，所以 D、E、F 都是各邊的中點，因此 ID = IE = IF"])
    l2, ans2 = _choices(rng, 2, _ratio(c, a, b), [_ratio(b, a, c), "1:1:1"])
    stem = _join("I 為 " + mt("ABC") + " 的內心，" + ml("AB", c) + "，" + ml("BC", a) + "，" + ml("CA", b)
                 + "。I 到三邊的垂足為 D（在 BC 上）、E（在 CA 上）、F（在 AB 上）。要說明三個以 I 為頂點的小三角形面積比等於三邊長比。",
                 "(1) 為什麼 ID = IE = IF？請選出理由。", *l1,
                 "(2) 依 △IAB : △IBC : △ICA 的順序，面積比化成最簡整數比應為哪一個？", *l2)
    ratio = _ratio(c, a, b)
    sol = ["(1) 內心在三條角平分線上，到三邊等距，設這個距離為 r，所以 ID = IE = IF = r。",
           "(2) △IAB = ½ × AB × r，△IBC = ½ × BC × r，△ICA = ½ × CA × r，約去公因數 ½r 後，"
           "面積比 = AB : BC : CA = %d : %d : %d，最簡整數比為 %s。" % (c, a, b, ratio)]
    return {"stem": stem, "parts": [C("(1) 理由（A/B/C）", ans1), C("(2) 面積比（A/B/C）", ans2)],
            "solution": sol, "panels": [panel], "alt": "三角形、內心 I 與到三邊的垂線"}


def b12(rng):
    a, b, c = pick_triple(rng, 50)
    A, B, C_ = (0.0, float(b)), (float(a), 0.0), (0.0, 0.0)
    I = incenter(A, B, C_)
    panel = {"points": {"A": A, "B": B, "C": C_, "I": I}, "verts": ["A", "B", "C"],
             "segs": _sides() + [("I", "A", "aux"), ("I", "B", "aux"), ("I", "C", "dash")],
             "circles": [("I", inradius(A, B, C_), "incircle")], "rights": [("C", "A", "B")]}
    r = F(a + b - c, 2)
    ans = F(c) * r / 2
    stem = _join("在 " + mt("ABC") + " 中，" + mj(ANG + "C = 90^\\circ") + "，" + ml("AB", c) + "，" + ml("BC", a)
                 + "，I 為內心。", "求 " + mt("ABI") + " 的面積。")
    sol = ["AC = " + mj("\\sqrt{%d^2-%d^2} = %d" % (c, a, b)) + "。",
           "內切圓半徑 r = (BC + AC − AB) ÷ 2 = (%d + %d − %d) ÷ 2 = %s。" % (a, b, c, fnum(r)),
           "I 到 AB 的距離為 r，所以 " + mt("ABI") + " 的面積 = ½ × %d × %s = %s。" % (c, fnum(r), fnum(ans))]
    return {"stem": stem, "parts": [N("△ABI 的面積", ans)], "solution": sol, "panels": [panel],
            "alt": "直角三角形、內心 I 與內切圓"}


def b13(rng):
    a, b, c = _scalene(rng, 5, 13)
    A, B, C_ = _tri_sides(a, b, c)
    I = incenter(A, B, C_)
    r = inradius(A, B, C_)
    panel = {"points": {"A": A, "B": B, "C": C_, "I": I, "D": foot(I, B, C_)}, "verts": ["A", "B", "C"],
             "segs": _sides() + [("I", "A", "aux"), ("I", "B", "aux"), ("I", "C", "aux"), ("I", "D", "dash")],
             "circles": [("I", r, "incircle")]}
    l1, ans1 = _choices(rng, 1,
                        "連 IA、IB、IC，把 △ABC 分成 △IAB、△IBC、△ICA 三個三角形，再把三個面積相加",
                        ["以 I 為圓心作三個扇形，把扇形面積加起來就是 △ABC 的面積",
                         "作一條中線把 △ABC 分成兩個全等的三角形，再把面積乘以 2"])
    l2, ans2 = _choices(rng, 2,
                        "a + b + c（三邊之和，也就是全周長 s）",
                        ["(a + b + c) ÷ 2（半周長）", "a × b × c（三邊長的乘積）"])
    stem = _join("I 為 " + mt("ABC") + " 的內心，內切圓半徑為 r，" + ml("AB", c) + "，" + ml("BC", a) + "，" + ml("CA", b)
                 + "。令 s = AB + BC + CA（這裡的 s 是全周長，不是半周長），要證明 " + mt("ABC") + " 的面積 = ½ r s。",
                 "(1) 要怎樣分割 " + mt("ABC") + " 來算面積？", *l1,
                 "(2) 三個小三角形的高都是 r，面積和 = ½r·c + ½r·a + ½r·b。提出公因數 ½r 後，括號內是什麼？", *l2)
    sol = ["I 到三邊的距離都是 r，所以三個小三角形的高都是 r。",
           "△ABC = △IAB + △IBC + △ICA = ½·r·AB + ½·r·BC + ½·r·CA = ½·r·(AB + BC + CA) = ½·r·s。"]
    return {"stem": stem, "parts": [C("(1) 面積分割方式（A/B/C）", ans1), C("(2) 括號內的式子（A/B/C）", ans2)],
            "solution": sol, "panels": [panel], "alt": "三角形、內心、內切圓與 I 到 BC 的垂線"}


def b14(rng):
    m, h, L = _pick_iso(rng, None, 50)
    A, B, C_ = (0.0, float(h)), (-float(m), 0.0), (float(m), 0.0)
    I = incenter(A, B, C_)
    panel = {"points": {"A": A, "B": B, "C": C_, "I": I}, "verts": ["A", "B", "C"], "segs": _sides(),
             "circles": [("I", inradius(A, B, C_), "incircle")]}
    r = F(m * h, L + m)
    stem = _join("在 " + mt("ABC") + " 中，" + mj("AB = AC = %d" % L) + "，" + mj("BC = %d" % (2 * m)) + "，I 為內心。",
                 "求內切圓的半徑。")
    sol = ["高 = " + mj("\\sqrt{%d^2-%d^2} = %d" % (L, m, h)) + "，面積 = ½ × %d × %d = %d。" % (2 * m, h, m * h),
           "全周長 = %d + %d + %d = %d。" % (L, L, 2 * m, 2 * L + 2 * m),
           "面積 = ½ × r × 全周長，所以 r = " + mj("\\frac{2\\times %d}{%d} = %s" % (m * h, 2 * L + 2 * m, tex(r))) + "。"]
    return {"stem": stem, "parts": [N("內切圓半徑", r)], "solution": sol, "panels": [panel],
            "alt": "等腰三角形與內切圓"}


def b15(rng):
    a, b, c = pick_triple(rng, 50)
    A, B, C_ = (0.0, float(b)), (float(a), 0.0), (0.0, 0.0)
    I = incenter(A, B, C_)
    r = inradius(A, B, C_)
    panel = {"points": {"A": A, "B": B, "C": C_, "I": I, "D": foot(I, B, C_), "E": foot(I, C_, A), "F": foot(I, A, B)},
             "verts": ["A", "B", "C"],
             "segs": _sides() + [("I", "D", "dash"), ("I", "E", "dash"), ("I", "F", "dash")],
             "circles": [("I", r, "incircle")], "rights": [("C", "A", "B")]}
    l1, a1 = _choices(rng, 1,
                      "∠C、∠CDI、∠CEI 都是直角（切線垂直於過切點的半徑），且 ID = IE = r，所以 CDIE 是正方形，CD = CE = r",
                      ["因為 CD = CE 且 ID = IE，所以 CDIE 只是風箏形，CD 不一定等於 r",
                       "因為 I 到三個頂點等距，所以 CDIE 是菱形，CD = CE = r"])
    l2, a2 = _choices(rng, 2,
                      "從圓外一點作圓的兩條切線，切線段等長：AE = AF，同理 BD = BF",
                      ["因為 I 到三邊等距，所以 AE = BD、AF = BF",
                       "因為 I 是 AB 的中點，所以 AE = AF = BF = BD"])
    l3, a3 = _choices(rng, 3,
                      "BC + CA = (BD + CD) + (CE + AE) = (BF + r) + (r + AF) = (BF + AF) + 2r = AB + 2r",
                      ["BC + CA = BD + AE = BF + AF = AB",
                       "BC + CA = (BD + r) + (AE + r) = BF + AF − 2r = AB − 2r"])
    stem = _join("在 " + mt("ABC") + " 中，" + mj(ANG + "C = 90^\\circ") + "，" + ml("AB", c) + "，" + ml("BC", a) + "，" + ml("CA", b)
                 + "。內切圓圓心為 I、半徑為 r，分別切 BC、CA、AB 於 D、E、F。要證明 BC + CA = AB + 2r。",
                 "(1) 為什麼 CD = CE = r？", *l1,
                 "(2) 哪一個性質能用來比較 AE、AF、BD、BF？", *l2,
                 "(3) 哪一個算式能完成證明？", *l3)
    sol = ["(1) ID ⊥ BC、IE ⊥ CA、∠C = 90°，四邊形 CDIE 三個角是直角且 ID = IE = r，是邊長為 r 的正方形。",
           "(2) 切線段性質：AE = AF，BD = BF。",
           "(3) BC + CA = (BD + r) + (AE + r) = BF + AF + 2r = AB + 2r。"]
    return {"stem": stem,
            "parts": [C("(1) 正方形的理由（A/B/C）", a1), C("(2) 切線段性質（A/B/C）", a2), C("(3) 完成證明的算式（A/B/C）", a3)],
            "solution": sol, "panels": [panel], "alt": "直角三角形、內切圓與三個切點 D、E、F"}


def b16(rng):
    a, b, c = pick_triple(rng, 50)
    A, B, C_ = (0.0, float(b)), (float(a), 0.0), (0.0, 0.0)
    I = incenter(A, B, C_)
    panel = {"points": {"A": A, "B": B, "C": C_, "I": I}, "verts": ["A", "B", "C"], "segs": _sides(),
             "circles": [("I", inradius(A, B, C_), "incircle")], "rights": [("C", "A", "B")]}
    r = F(a + b - c, 2)
    stem = _join("在 " + mt("ABC") + " 中，" + mj(ANG + "C = 90^\\circ") + "，" + ml("BC", a) + "，" + ml("AB", c) + "。",
                 "求內切圓的半徑。")
    sol = ["AC = " + mj("\\sqrt{%d^2-%d^2} = %d" % (c, a, b)) + "。",
           "直角三角形內切圓半徑 r = (兩股和 − 斜邊) ÷ 2 = (%d + %d − %d) ÷ 2 = %s。" % (a, b, c, fnum(r))]
    return {"stem": stem, "parts": [N("內切圓半徑", r)], "solution": sol, "panels": [panel],
            "alt": "直角三角形與內切圓"}


# ---------------------------------------------------------------- operations 17-25 (centroid)
def b17(rng):
    while True:
        k1, k2, k3 = rng.randint(2, 8), rng.randint(2, 8), rng.randint(2, 8)
        if k1 + k2 <= k3 or k2 + k3 <= k1 or k1 + k3 <= k2:
            continue
        p, q, r = 2.0 * k1, 2.0 * k2, 2.0 * k3
        cs = (r * r - p * p - q * q) / (2.0 * p * q)
        if abs(cs) < 0.85:
            break
    u = (p, 0.0)
    v = (q * cs, q * math.sqrt(1.0 - cs * cs))
    A, B, C_ = u, v, (-u[0] - v[0], -u[1] - v[1])
    G = (0.0, 0.0)
    pts = {"A": A, "B": B, "C": C_, "D": midpoint(B, C_), "E": midpoint(C_, A), "F": midpoint(A, B), "G": G}
    panel = {"points": pts, "verts": ["A", "B", "C"],
             "segs": _sides() + [("A", "D", "med"), ("B", "E", "med"), ("C", "F", "med")]}
    stem = _join("三角形 ABC 的三條中線 AD、BE、CF 交於重心 G，" + ml("AD", 3 * k1) + "，" + ml("BE", 3 * k2) + "，" + ml("CF", 3 * k3) + "。",
                 "求 AG + BG + CG。")
    sol = ["重心把每條中線分成 2 : 1，頂點到重心的距離是中線的 2/3。",
           "AG + BG + CG = ⅔ × (%d + %d + %d) = %d。" % (3 * k1, 3 * k2, 3 * k3, 2 * (k1 + k2 + k3))]
    return {"stem": stem, "parts": [N("AG + BG + CG", 2 * (k1 + k2 + k3))], "solution": sol, "panels": [panel],
            "alt": "三角形的三條中線交於重心"}


def _rand_tri(rng):
    w = float(rng.randint(7, 10))
    return (float(rng.randint(2, 6)), float(rng.randint(4, 6))), (0.0, 0.0), (w, 0.0)


def b18(rng):
    A, B, C_ = _rand_tri(rng)
    pts = {"A": A, "B": B, "C": C_, "D": midpoint(B, C_), "E": midpoint(C_, A), "F": midpoint(A, B),
           "G": centroid(A, B, C_)}
    panel = {"points": pts, "verts": ["A", "B", "C"],
             "segs": _sides() + [("A", "D", "med"), ("B", "E", "med"), ("C", "F", "med")]}
    l1, a1 = _choices(rng, 1, "BD = DC（D 為中點），且 △GBD、△GCD 以 G 到 BC 的距離為共同的高，所以面積相等",
                      ["因為 GB = GC，所以 △GBD 與 △GCD 面積相等",
                       "因為 ∠GBD = ∠GCD，所以 △GBD 與 △GCD 面積相等"])
    l2, a2 = _choices(rng, 2, "△ABD = △ACD（等底同高），兩邊各減去相等的 △GBD = △GCD，得 △ABG = △ACG",
                      ["△ABD = △ACD，兩邊各加上相等的 △GBD = △GCD，得 △ABG = △ACG",
                       "因為 AG = BG，所以 △ABG 與 △ACG 面積相等"])
    l3, a3 = _choices(rng, 3, "同理用另外兩邊的中點，可得 △ABG = △BCG，所以三塊面積相等，各為 △ABC 的 1/3",
                      ["由 △ABG = △ACG 直接得到 △BCG = ½ △ABC",
                       "三個三角形的面積比等於 GA : GB : GC"])
    stem = _join("G 為 " + mt("ABC") + " 的重心，D 為 BC 的中點。要證明 △GAB、△GBC、△GCA 的面積相等。",
                 "(1) 為什麼 △GBD 與 △GCD 面積相等？", *l1,
                 "(2) 怎樣得到 △ABG = △ACG？", *l2,
                 "(3) 怎樣完成證明？", *l3)
    sol = ["(1) BD = DC，且高相同，所以 △GBD = △GCD。",
           "(2) △ABG = △ABD − △GBD = △ACD − △GCD = △ACG。",
           "(3) 同理 △ABG = △BCG，所以 △ABG = △BCG = △CAG = ⅓ △ABC。"]
    return {"stem": stem, "parts": [C("(1) 理由（A/B/C）", a1), C("(2) 理由（A/B/C）", a2), C("(3) 結論（A/B/C）", a3)],
            "solution": sol, "panels": [panel], "alt": "三角形的重心 G 與三條中線"}


def b19(rng):
    k = rng.randint(4, 20)
    S = 6 * k
    A, B, C_ = _rand_tri(rng)
    pts = {"A": A, "B": B, "C": C_, "D": midpoint(B, C_), "E": midpoint(C_, A), "F": midpoint(A, B),
           "G": centroid(A, B, C_)}
    panel = {"points": pts, "verts": ["A", "B", "C"],
             "segs": _sides() + [("A", "D", "med"), ("B", "E", "med"), ("C", "F", "med")]}
    l1, a1 = _choices(rng, 1, "重心與三頂點連線把 △ABC 分成三塊等面積，所以 △GBC = %d ÷ 3 = %d" % (S, 2 * k),
                      ["G 在 BC 邊的中線上，所以 △GBC = %d ÷ 2 = %d" % (S, 3 * k),
                       "六個小三角形面積相等，所以 △GBC = %d ÷ 6 = %d" % (S, k)])
    l2, a2 = _choices(rng, 2, "D 為 BC 中點，△GBD 與 △GBC 等高、底 BD = ½BC，所以 △GBD = ½ × %d = %d" % (2 * k, k),
                      ["△GBD 與 △GBC 等高等底，所以 △GBD = △GBC = %d" % (2 * k),
                       "D 為 BC 中點，所以 △GBD = ½ × △ABC = ½ × %d = %d" % (S, 3 * k)])
    stem = _join("G 為 " + mt("ABC") + " 的重心，三條中線 AD、BE、CF 交於 G，D 為 BC 的中點，" + mt("ABC") + " 的面積為 %d 平方單位。" % S,
                 "要說明 △GBD 的面積是 △ABC 的 1/6。",
                 "(1) △GBC 的面積怎麼得到？", *l1,
                 "(2) 接著如何得到 △GBD 的面積？", *l2)
    sol = ["(1) 重心把 △ABC 分成三塊等面積，△GBC = %d ÷ 3 = %d。" % (S, 2 * k),
           "(2) D 為 BC 中點，△GBD 與 △GCD 等高等底，各占 △GBC 的一半，△GBD = %d ÷ 2 = %d = %d ÷ 6。" % (2 * k, k, S)]
    return {"stem": stem, "parts": [C("(1) △GBC 的求法（A/B/C）", a1), C("(2) △GBD 的求法（A/B/C）", a2)],
            "solution": sol, "panels": [panel], "alt": "三條中線把三角形分成六個小三角形"}


def b20(rng):
    ab, bc, ac = pick_triple(rng, 50)
    A, B, C_ = (0.0, float(ab)), (0.0, 0.0), (float(bc), 0.0)
    pts = {"A": A, "B": B, "C": C_, "D": midpoint(B, C_), "E": midpoint(A, C_), "G": centroid(A, B, C_)}
    panel = {"points": pts, "verts": ["A", "B", "C"],
             "segs": _sides() + [("A", "D", "med"), ("B", "E", "med")], "rights": [("B", "A", "C")]}
    total = F(ab * bc, 2)
    ans = total / 3
    stem = _join("在 " + mt("ABC") + " 中，" + mj(ANG + "B = 90^\\circ") + "，" + ml("AB", ab) + "，" + ml("AC", ac)
                 + "。中線 AD、BE 交於重心 G（D 為 BC 中點，E 為 AC 中點）。", "求 " + mt("ABG") + " 的面積。")
    sol = ["BC = " + mj("\\sqrt{%d^2-%d^2} = %d" % (ac, ab, bc)) + "，△ABC 面積 = ½ × %d × %d = %s。" % (ab, bc, fnum(total)),
           "重心與兩頂點圍成的三角形面積是全部的 1/3：" + mj(tex(total) + "\\div 3 = " + tex(ans)) + "。"]
    return {"stem": stem, "parts": [N("△ABG 的面積", ans)], "solution": sol, "panels": [panel],
            "alt": "直角三角形的兩條中線與重心"}


def b21(rng):
    m, h, L = _pick_iso(rng, None, 50)
    A, B, C_ = (0.0, float(h)), (-float(m), 0.0), (float(m), 0.0)
    pts = {"A": A, "B": B, "C": C_, "D": midpoint(B, C_), "E": midpoint(A, C_), "G": centroid(A, B, C_)}
    panel = {"points": pts, "verts": ["A", "B", "C"], "segs": _sides() + [("A", "D", "med"), ("B", "E", "med")]}
    total = F(m * h)
    ans = total / 6
    stem = _join("在 " + mt("ABC") + " 中，" + mj("AB = AC = %d" % L) + "，" + mj("BC = %d" % (2 * m))
                 + "。中線 AD、BE 交於重心 G（D 為 BC 中點，E 為 AC 中點）。", "求 " + mt("AGE") + " 的面積。")
    sol = ["高 AD = " + mj("\\sqrt{%d^2-%d^2} = %d" % (L, m, h)) + "，△ABC 面積 = ½ × %d × %d = %d。" % (2 * m, h, m * h),
           "三條中線把三角形分成六塊等面積的小三角形，△AGE 是其中一塊：" + mj("%d\\div 6 = %s" % (m * h, tex(ans))) + "。"]
    return {"stem": stem, "parts": [N("△AGE 的面積", ans)], "solution": sol, "panels": [panel],
            "alt": "等腰三角形的兩條中線與重心"}


def b22(rng):
    g = rng.randint(2, 9)
    t = rng.uniform(-0.8, 1.4) * g
    w = (t, 2.2 * g)
    A, B, C_, D = w, (-3.0 * g, 0.0), (-w[0], -w[1]), (3.0 * g, 0.0)
    O = (0.0, 0.0)
    E = midpoint(B, C_)
    G = line_inter(A, E, B, D)
    pts = {"A": A, "B": B, "C": C_, "D": D, "O": O, "E": E, "G": G}
    panel = {"points": pts, "verts": ["A", "B", "C", "D"],
             "segs": [("A", "B", "side"), ("B", "C", "side"), ("C", "D", "side"), ("D", "A", "side"),
                      ("A", "C", "aux"), ("B", "D", "aux"), ("A", "E", "med")]}
    stem = _join("平行四邊形 ABCD 的對角線 AC、BD 交於 O，E 為 BC 的中點，AE 交 BD 於 G，" + ml("OG", g) + "。",
                 "(1) 求 BD 的長度。",
                 "(2) " + mt("AGO") + " 的面積是平行四邊形 ABCD 面積的多少倍？（可用最簡分數或小數作答）")
    sol = ["在 " + mt("ABC") + " 中，BO 與 AE 都是中線，G 是重心，OG = ⅓ BO，所以 BO = %d，BD = %d。" % (3 * g, 6 * g),
           "△ABC = ½ 平行四邊形，△AGO = ⅙ △ABC = 1/12 平行四邊形。"]
    return {"stem": stem, "parts": [N("BD 的長度", 6 * g), N("△AGO 面積 ÷ 平行四邊形面積", F(1, 12))],
            "solution": sol, "panels": [panel], "alt": "平行四邊形、對角線與中點連線的交點"}


def b23(rng):
    S = rng.randint(2, 15)
    w = float(rng.randint(6, 9))
    x, y = float(rng.randint(1, 3)), float(rng.randint(4, 6))
    A, B = (0.0, 0.0), (w, 0.0)
    D = (x, y)
    C_ = (w + x, y)
    E = midpoint(C_, D)
    G = line_inter(A, E, B, D)
    pts = {"A": A, "B": B, "C": C_, "D": D, "E": E, "G": G}
    panel = {"points": pts, "verts": ["A", "B", "C", "D"],
             "segs": [("A", "B", "side"), ("B", "C", "side"), ("C", "D", "side"), ("D", "A", "side"),
                      ("B", "D", "aux"), ("A", "E", "aux")]}
    stem = _join("平行四邊形 ABCD 中，E 為 CD 的中點，AE 與 BD 交於 G。已知 " + mt("GDE") + " 的面積為 %d 平方單位。" % S,
                 "求平行四邊形 ABCD 的面積。")
    sol = ["AB ∥ DE，△GDE ∼ △GBA，DE : AB = 1 : 2，所以 DG : GB = 1 : 2，AG : GE = 2 : 1。",
           "△ADE = ¼ 平行四邊形，△GDE = ⅓ △ADE = 1/12 平行四邊形，所以平行四邊形面積 = 12 × %d = %d。" % (S, 12 * S)]
    return {"stem": stem, "parts": [N("平行四邊形 ABCD 的面積", 12 * S)], "solution": sol, "panels": [panel],
            "alt": "平行四邊形、CD 中點 E 與交點 G"}


def _right_median_panel(c, th):
    A, Cc = (-c / 2.0, 0.0), (c / 2.0, 0.0)
    B = (c / 2.0 * math.cos(math.radians(th)), c / 2.0 * math.sin(math.radians(th)))
    E = (0.0, 0.0)
    G = centroid(A, B, Cc)
    return {"points": {"A": A, "B": B, "C": Cc, "E": E, "G": G}, "verts": ["A", "B", "C"],
            "segs": _sides() + [("B", "E", "med")], "rights": [("B", "A", "C")]}


def b24(rng):
    c = rng.randrange(6, 37, 3)
    panel = _right_median_panel(float(c), rng.choice([50, 60, 70, 110, 120, 130]))
    ans = F(c, 6)
    stem = _join("在 " + mt("ABC") + " 中，" + mj(ANG + "B = 90^\\circ") + "，" + ml("AC", c)
                 + "，E 為斜邊 AC 的中點，G 為 " + mt("ABC") + " 的重心（G 在 BE 上）。", "求 EG 的長度。")
    sol = ["直角三角形斜邊中點 E 到三頂點等距，BE = AC ÷ 2 = %s。" % fnum(F(c, 2)),
           "G 在中線 BE 上，EG = ⅓ BE = " + mj("\\frac{1}{3}\\times %s = %s" % (tex(F(c, 2)), tex(ans))) + "。"]
    return {"stem": stem, "parts": [N("EG 的長度", ans)], "solution": sol, "panels": [panel],
            "alt": "直角三角形斜邊中點 E 與重心 G"}


def b25(rng):
    k = rng.randint(1, 9)
    panel = _right_median_panel(float(6 * k), rng.choice([50, 60, 70, 110, 120, 130]))
    stem = _join("在 " + mt("ABC") + " 中，" + mj(ANG + "B = 90^\\circ") + "，E 為斜邊 AC 的中點，G 為重心（G 在 BE 上），"
                 + ml("EG", k) + "。", "求斜邊 AC 的長度。")
    sol = ["EG = ⅓ BE，所以 BE = %d。" % (3 * k), "直角三角形斜邊上的中線等於斜邊的一半，所以 AC = 2 × BE = %d。" % (6 * k)]
    return {"stem": stem, "parts": [N("AC 的長度", 6 * k)], "solution": sol, "panels": [panel],
            "alt": "直角三角形斜邊中點 E 與重心 G"}


# ---------------------------------------------------------------- concept checks 26-30
def b26(rng):
    kind = rng.choice(["acute", "right", "obtuse"])
    if kind == "acute":
        while True:
            a, b = rng.randint(45, 80), rng.randint(45, 80)
            c = 180 - a - b
            if 30 <= c <= 85:
                break
        angs = [a, b, c]
    elif kind == "right":
        a = rng.randint(25, 65)
        angs = [90, a, 90 - a]
    else:
        a = rng.randint(100, 140)
        b = rng.randint(15, 165 - a)
        angs = [a, b, 180 - a - b]
    rng.shuffle(angs)
    loc = {"acute": "內部", "right": "最長邊上", "obtuse": "外部"}[kind]
    truth = rng.random() < 0.5
    claim = loc if truth else rng.choice([x for x in ("內部", "外部", "最長邊上") if x != loc])
    stem = _join(mt("ABC") + " 的三個內角分別是 " + "、".join(mj("%d%s" % (v, DEG)) for v in angs) + "。",
                 "判斷：「" + mt("ABC") + " 的外心在三角形的" + claim + "。」是否正確？")
    sol = ["三個內角為 %s，三角形是%s三角形。" % ("、".join("%d°" % v for v in angs), {"acute": "銳角", "right": "直角", "obtuse": "鈍角"}[kind]),
           "銳角三角形外心在內部、直角三角形外心在斜邊（最長邊）中點、鈍角三角形外心在外部，所以外心在三角形的%s。" % loc,
           "因此該敘述%s。" % ("正確" if truth else "不正確")]
    return {"stem": stem, "parts": [Y("敘述是否正確", truth)], "solution": sol, "panels": None, "alt": ""}


def b27(rng):
    a, b, c = pick_triple(rng, 60)
    truth = rng.random() < 0.5
    if truth:
        sides, X = [a, b, c], F(c, 2)
    elif rng.random() < 0.5:
        sides, X = [a, b, c], rng.choice([F(c), F(c, 2) + 1, F(a + b, 2)])
    else:
        sides, X = [a, b, c + 1], F(c + 1, 2)
    right = sorted(sides)[0] ** 2 + sorted(sides)[1] ** 2 == sorted(sides)[2] ** 2
    res = right and X == F(sorted(sides)[2], 2)
    rng.shuffle(sides)
    stem = _join("一個三角形的三邊長分別為 %d、%d、%d。" % tuple(sides),
                 "小明說：「這個三角形的外接圓半徑等於 " + mj(tex(X)) + "。」這個說法是否正確？")
    sol = ["先檢查最長邊的平方是否等於另兩邊平方和，判斷是否為直角三角形。",
           "只有直角三角形的外接圓半徑才等於斜邊的一半；本題" + ("是直角三角形且半徑 = 斜邊 ÷ 2，所以正確。" if res else "不符合，所以說法不正確。")]
    return {"stem": stem, "parts": [Y("說法是否正確", res)], "solution": sol, "panels": None, "alt": ""}


def b28(rng):
    a, b, c = _scalene(rng, 5, 13)
    stmt, truth = rng.choice([("內心到三角形三邊的距離都相等", True),
                              ("內心到三角形三個頂點的距離都相等", False),
                              ("外心到三角形三個頂點的距離都相等", True),
                              ("外心到三角形三邊的距離都相等", False)])
    stem = _join("三角形 ABC 的三邊長分別為 %d、%d、%d（三邊長互不相等）。" % (a, b, c),
                 "判斷：「" + stmt + "。」是否正確？")
    sol = ["內心是角平分線的交點，到三邊等距；外心是垂直平分線的交點，到三個頂點等距。",
           "三邊不等時，內心到頂點、外心到三邊一般不等距。所以該敘述%s。" % ("正確" if truth else "不正確")]
    return {"stem": stem, "parts": [Y("敘述是否正確", truth)], "solution": sol, "panels": None, "alt": ""}


def b29(rng):
    names = "".join(rng.choice(LABELSETS))
    stmt, truth = rng.choice([("任意三角形的內心一定在三角形的內部", True),
                              ("任意三角形的重心一定在三角形的內部", True),
                              ("任意三角形的外心一定在三角形的內部", False),
                              ("在任意三角形中，只要有一個內角超過 90°，內心就會在三角形的外部", False),
                              ("直角三角形的重心與內心都在三角形的內部", True)])
    stem = _join("對於任意 " + mt(names) + "（三個頂點不在同一直線上），判斷：「" + stmt + "。」是否正確？")
    sol = ["內心（角平分線交點）與重心（中線交點）永遠在三角形內部；外心的位置隨三角形是銳角、直角或鈍角而改變。",
           "所以該敘述%s。" % ("正確" if truth else "不正確")]
    return {"stem": stem, "parts": [Y("敘述是否正確", truth)], "solution": sol, "panels": None, "alt": ""}


def b30(rng):
    k = rng.randint(2, 9)
    kind = rng.choice(["equal", "ag_true", "ag_false", "area", "ratio2", "ratio3"])
    if kind == "equal":
        stmt, truth = "任意三角形的重心到三個頂點的距離都相等", False
    elif kind == "ag_true":
        stmt, truth = "在 △ABC 中，中線 AD = %d，G 為重心，則 AG = %d" % (3 * k, 2 * k), True
    elif kind == "ag_false":
        stmt, truth = "在 △ABC 中，中線 AD = %d，G 為重心，則 AG = %d" % (3 * k, rng.choice([k, 2 * k + 1])), False
    elif kind == "area":
        stmt, truth = "重心與三個頂點的連線，把三角形分成三個面積相等的小三角形", True
    elif kind == "ratio2":
        stmt, truth = "重心到頂點的距離是它到對邊中點距離的 2 倍", True
    else:
        stmt, truth = "重心到頂點的距離是它到對邊中點距離的 3 倍", False
    stem = _join("判斷：「" + stmt + "。」是否正確？（三角形為任意三角形）")
    sol = ["重心把每條中線分成 2 : 1（頂點到重心 : 重心到中點），並把三角形分成三塊等面積。",
           "但重心到三個頂點的距離一般不相等（只有正三角形才會）。所以該敘述%s。" % ("正確" if truth else "不正確")]
    return {"stem": stem, "parts": [Y("敘述是否正確", truth)], "solution": sol, "panels": None, "alt": ""}


# ---------------------------------------------------------------- assessment 31-37
def b31(rng):
    while True:
        p = rng.randint(1, 6)
        r = rng.choice([v for v in range(-5, 7) if v != 0 and v != p])
        q, s = rng.randint(-3, 12), rng.randint(-3, 12)
        x = F(s - q, p - r)
        R = p * x + q
        if x > 0 and R > 0:
            break
    stem = _join("O 為 " + mt("ABC") + " 的外心，且 " + mj("OA = " + _lin(p, q)) + "，" + mj("OB = " + _lin(r, s)) + "（x 為未知數）。",
                 "(1) 求 x。", "(2) 求 OC。")
    sol = ["外心到三頂點等距，OA = OB：" + mj(_lin(p, q) + " = " + _lin(r, s)) + "，解得 x = " + mj(tex(x)) + "。",
           "OC = OA = " + mj(_lin(p, q) + " = " + tex(R)) + "。"]
    return {"stem": stem, "parts": [N("x 的值", x), N("OC 的長度", R)], "solution": sol, "panels": None, "alt": ""}


def b32(rng):
    a, b, c = pick_triple(rng, 50)
    A, B, C_ = (0.0, float(b)), (float(a), 0.0), (0.0, 0.0)
    O = circumcenter(A, B, C_)
    I = incenter(A, B, C_)
    panel = {"points": {"A": A, "B": B, "C": C_, "O": O, "I": I}, "verts": ["A", "B", "C"], "segs": _sides(),
             "circles": [("O", c / 2.0, "circumcircle"), ("I", inradius(A, B, C_), "incircle")],
             "rights": [("C", "A", "B")]}
    R, r = F(c, 2), F(a + b - c, 2)
    stem = _join("在 " + mt("ABC") + " 中，" + mj(ANG + "C = 90^\\circ") + "，" + ml("BC", a) + "，" + ml("CA", b)
                 + "。O 為外心，I 為內心。", "(1) 求外接圓半徑。", "(2) 求內切圓半徑。")
    sol = ["AB = " + mj("\\sqrt{%d^2+%d^2} = %d" % (a, b, c)) + "。",
           "(1) 外接圓半徑 = 斜邊 ÷ 2 = %s。" % fnum(R),
           "(2) 內切圓半徑 = (%d + %d − %d) ÷ 2 = %s。" % (a, b, c, fnum(r))]
    return {"stem": stem, "parts": [N("外接圓半徑", R), N("內切圓半徑", r)], "solution": sol, "panels": [panel],
            "alt": "直角三角形、外接圓與內切圓"}


def b33(rng):
    a, b, c = _scalene(rng, 6, 14)
    A, B, C_ = _tri_sides(a, b, c)
    I = incenter(A, B, C_)
    t = I[1] / A[1]
    D = (B[0] + (A[0] - B[0]) * t, B[1] + (A[1] - B[1]) * t)
    Ep = (C_[0] + (A[0] - C_[0]) * t, C_[1] + (A[1] - C_[1]) * t)
    panel = {"points": {"A": A, "B": B, "C": C_, "I": I, "D": D, "E": Ep}, "verts": ["A", "B", "C"],
             "segs": _sides() + [("I", "B", "aux"), ("I", "C", "aux"), ("D", "E", "dash")]}
    stem = _join("在 " + mt("ABC") + " 中，" + ml("BC", a) + "，" + ml("CA", b) + "，" + ml("AB", c)
                 + "，I 為內心。過 I 作 BC 的平行線，分別交 AB、AC 於 D、E。", "求 " + mt("ADE") + " 的周長。")
    sol = ["BI 平分 ∠B，DE ∥ BC，所以 ∠DIB = ∠IBC = ∠DBI，DB = DI；同理 EC = EI。",
           "周長 = AD + DE + AE = AD + (DI + IE) + AE = (AD + DB) + (EC + AE) = AB + AC = %d + %d = %d。" % (c, b, b + c)]
    return {"stem": stem, "parts": [N("△ADE 的周長", b + c)], "solution": sol, "panels": [panel],
            "alt": "三角形、內心 I 與過 I 平行於 BC 的線段 DE"}


def b34(rng):
    m, h, L = _pick_iso(rng, lambda t: t[1] % 3 == 0, 50)
    A, B, C_ = (0.0, float(h)), (-float(m), 0.0), (float(m), 0.0)
    pts = {"A": A, "B": B, "C": C_, "D": midpoint(B, C_), "G": centroid(A, B, C_)}
    panel = {"points": pts, "verts": ["A", "B", "C"], "segs": _sides() + [("A", "D", "med")]}
    d = 2 * h // 3
    tot = m * h
    stem = _join("在 " + mt("ABC") + " 中，" + mj("AB = AC = %d" % L) + "，G 為重心，" + ml("AG", d) + "。",
                 "(1) 求 " + mt("ABC") + " 的面積。", "(2) 求 " + mt("GBC") + " 的面積。")
    sol = ["作中線 AD（也是高），重心在 AD 上，AG = ⅔ AD，所以 AD = %d。" % h,
           "BD = " + mj("\\sqrt{%d^2-%d^2} = %d" % (L, h, m)) + "，BC = %d，△ABC 面積 = ½ × %d × %d = %d。" % (2 * m, 2 * m, h, tot),
           "△GBC = ⅓ △ABC = %s。" % fnum(F(tot, 3))]
    return {"stem": stem, "parts": [N("△ABC 的面積", tot), N("△GBC 的面積", F(tot, 3))], "solution": sol,
            "panels": [panel], "alt": "等腰三角形、重心 G 與中線 AD"}


def b35(rng):
    p, q, c = pick_triple(rng, 50)
    A, B, C_ = (0.0, 0.0), (float(p), 0.0), (0.0, float(q))
    D1, E1 = midpoint(A, B), midpoint(A, C_)
    P1 = centroid(A, B, C_)
    P2 = incenter(A, B, C_)
    E2 = (0.0, q * p / float(p + c))
    D2 = (p * q / float(q + c), 0.0)
    segs = _sides() + [("B", "E", "aux"), ("C", "D", "aux")]
    pan1 = {"title": "圖一：P 為重心", "points": {"A": A, "B": B, "C": C_, "D": D1, "E": E1, "P": P1},
            "verts": ["A", "B", "C"], "segs": segs, "rights": [("A", "B", "C")]}
    pan2 = {"title": "圖二：P 為內心", "points": {"A": A, "B": B, "C": C_, "D": D2, "E": E2, "P": P2},
            "verts": ["A", "B", "C"], "segs": segs, "rights": [("A", "B", "C")]}
    stem = _join("直角三角形 ABC 中，" + mj(ANG + "A = 90^\\circ") + "，" + ml("AB", p) + "，" + ml("AC", q) + "，" + ml("BC", c) + "。",
                 "圖一：D、E 分別為 AB、AC 的中點，BE 與 CD 交於重心 P。",
                 "圖二：BE、CD 分別為 ∠B、∠C 的角平分線（E 在 AC 上、D 在 AB 上），交於內心 P。",
                 "(1) 求圖一中四邊形 AEPD 的面積。",
                 "(2) 圖二中，" + mt("BEA") + " 的面積 ÷ " + mt("BEC") + " 的面積 = ？（可用最簡分數或小數作答）")
    q1 = F(p * q, 6)
    q2 = F(p, c)
    sol = ["(1) △ABC 面積 = ½ × %d × %d = %s，四邊形 AEPD = △PAD + △PAE = ⅙ + ⅙ = ⅓ △ABC = %s。" % (p, q, fnum(F(p * q, 2)), fnum(q1)),
           "(2) △BEA 與 △BEC 同高，面積比 = AE : EC。BE 平分 ∠B，所以 AE : EC = AB : BC = %d : %d，比值 = %s。" % (p, c, fnum(q2))]
    return {"stem": stem, "parts": [N("圖一 四邊形 AEPD 的面積", q1), N("圖二 △BEA ÷ △BEC 的面積比值", q2)],
            "solution": sol, "panels": [pan1, pan2], "alt": "同一直角三角形的兩張圖：P 為重心與 P 為內心"}


def b36(rng):
    t = rng.choice([2, 3, 5, 6, 7])
    s = rng.randint(1, 6)
    k = s * s * t
    R = math.sqrt(k)
    phi = math.radians(rng.choice([rng.randint(35, 60), rng.randint(120, 145)]))
    A, B, O = (-R, 0.0), (R, 0.0), (0.0, 0.0)
    C_ = (R * math.cos(phi), R * math.sin(phi))
    Ep = midpoint(B, C_)
    G = centroid(A, B, C_)
    panel = {"points": {"A": A, "B": B, "C": C_, "O": O, "E": Ep, "G": G}, "verts": ["A", "B", "C"],
             "segs": _sides() + [("C", "O", "med"), ("A", "E", "med")], "semis": [("O", R, "semicircle")]}
    coef = F(s, 3)
    stem = _join("半圓的直徑為 AB，C 為圓周上異於 A、B 的點，O 為 AB 的中點，E 為 BC 的中點，AE 與 CO 交於 G。",
                 "已知這個圓（整圓）的面積為 " + mj("%d\\pi" % k) + "，求 OG 的長度（以最簡根式作答，例如 2*sqrt(3)/3）。")
    sol = ["圓面積 " + mj("\\pi R^2 = %d\\pi" % k) + "，R = " + mj(rad_tex(F(s), t)) + "。",
           "∠ACB = 90°，AE、CO 都是 " + mt("ABC") + " 的中線，G 為重心，OG = ⅓ CO = ⅓ R = " + mj(rad_tex(coef, t)) + "。"]
    return {"stem": stem, "parts": [E("OG 的長度（最簡根式）", rad_expr(coef, t))], "solution": sol, "panels": [panel],
            "alt": "以 AB 為直徑的半圓、直角三角形 ABC 與重心 G"}


def _chord_ends(P, Q):
    dx, dy = Q[0] - P[0], Q[1] - P[1]
    n = math.hypot(dx, dy)
    dx, dy = dx / n, dy / n
    pd = P[0] * dx + P[1] * dy
    disc = math.sqrt(pd * pd - (P[0] ** 2 + P[1] ** 2) + 1.0)
    return ((P[0] + (-pd - disc) * dx, P[1] + (-pd - disc) * dy),
            (P[0] + (-pd + disc) * dx, P[1] + (-pd + disc) * dy))


def _b37_triangle(rng):
    for _ in range(2000):
        pts = [(rng.uniform(-0.5, 0.5), rng.uniform(-0.5, 0.5)) for _ in range(3)]
        if any(math.hypot(p[0], p[1]) > 0.55 for p in pts):
            continue
        X, Y_, Z = pts
        sd = [dist(Y_, Z), dist(Z, X), dist(X, Y_)]
        if min(abs(sd[0] - sd[1]), abs(sd[1] - sd[2]), abs(sd[0] - sd[2])) < 0.1 or area(X, Y_, Z) < 0.12:
            continue
        ds = [_line_dist((0.0, 0.0), X, Y_), _line_dist((0.0, 0.0), Y_, Z), _line_dist((0.0, 0.0), Z, X)]
        if min(abs(ds[0] - ds[1]), abs(ds[1] - ds[2]), abs(ds[0] - ds[2])) < 0.05:
            continue
        if math.hypot(*incenter(X, Y_, Z)) < 0.08:
            continue
        return X, Y_, Z
    return (-0.35, -0.25), (0.4, -0.2), (0.1, 0.42)


def b37(rng):
    X, Y_, Z = _b37_triangle(rng)
    I = incenter(X, Y_, Z)
    O = (0.0, 0.0)
    first_circle = rng.random() < 0.5
    first, second = ("circle", "incenter") if first_circle else ("incenter", "circle")
    pt = {"X": X, "Y": Y_, "Z": Z}
    pt["P"] = O if first_circle else I
    pt["Q"] = I if first_circle else O
    chords = [_chord_ends(X, Y_), _chord_ends(Y_, Z), _chord_ends(Z, X)]
    segs = [(c0, c1, "aux") for c0, c1 in chords] + _sides("X", "Y", "Z")
    panel = {"points": pt, "verts": ["X", "Y", "Z"], "segs": segs, "circles": [(O, 1.0, "stage_circle")]}
    desc = {"circle": "圓形舞台的圓心", "incenter": "三角形 XYZ 的內心"}
    right_txt = {
        "circle": ("三條弦的長度不相等，圓心到弦的距離隨弦長改變，所以到三條界線的距離不全相等",
                   ["圓心到圓周上每一點等距，所以到三條界線所在直線也等距",
                    "圓心一定在三角形 XYZ 的內部，所以到三邊等距"]),
        "incenter": ("內心是三條內角平分線的交點，角平分線上的點到角的兩邊等距，所以到三邊等距",
                     ["內心是三邊垂直平分線的交點，所以到三邊的中點等距",
                      "內心是三條中線的交點，中線把三邊平分，所以到三邊等距"]),
    }
    l2, a2 = _choices(rng, 2, right_txt[first][0], right_txt[first][1])
    l4, a4 = _choices(rng, 4, right_txt[second][0], right_txt[second][1])
    stem = _join("圓形舞台上畫了三條直線界線，每一條都是圓的弦且長度互不相等，三條線圍出中央的三角形區域 XYZ。兩個提案如下：",
                 "提案一：把表演中心設在點 P，P 是" + desc[first] + "。",
                 "提案二：把表演中心設在點 Q，Q 是" + desc[second] + "。",
                 "(1) 點 P 到三條界線（弦所在直線）的距離是否都相等？",
                 "(2) 選出最合理的理由：", *l2,
                 "(3) 點 Q 到三條界線（弦所在直線）的距離是否都相等？",
                 "(4) 選出最合理的理由：", *l4)
    sol = ["圓心到弦的距離由弦長決定（弦越長離圓心越近），三條弦不等長，所以圓心到三條界線的距離不全相等。",
           "內心是三角形三條角平分線的交點，到三邊（三條界線所在直線）的距離相等，等於內切圓半徑。"]
    return {"stem": stem,
            "parts": [Y("(1) P 到三界線等距？", first == "incenter"), C("(2) 理由（A/B/C）", a2),
                      Y("(3) Q 到三界線等距？", second == "incenter"), C("(4) 理由（A/B/C）", a4)],
            "solution": sol, "panels": [panel], "alt": "圓形舞台、三條弦圍成的三角形區域與兩個候選中心點 P、Q"}


_BUILDERS = {1: b01, 2: b02, 3: b03, 4: b04, 5: b05, 6: b06, 7: b07, 8: b08, 9: b09, 10: b10, 11: b11, 12: b12,
             13: b13, 14: b14, 15: b15, 16: b16, 17: b17, 18: b18, 19: b19, 20: b20, 21: b21, 22: b22, 23: b23,
             24: b24, 25: b25, 26: b26, 27: b27, 28: b28, 29: b29, 30: b30, 31: b31, 32: b32, 33: b33, 34: b34,
             35: b35, 36: b36, 37: b37}


# ---------------------------------------------------------------- assembly / public API
def _part_meta(key, label, mode):
    d = {"key": key, "label": label, "mode": mode}
    if mode == "number":
        d.update(checker="rational_checker", checker_key="rational_checker",
                 equivalence_type="numeric_equivalence", input_type="text")
    elif mode == "expression":
        d.update(checker="expression_checker", checker_key="expression_checker",
                 equivalence_type="algebraic_equivalence", input_type="text")
    elif mode == "yes_no":
        d.update(checker="text_short_checker", checker_key="text_short_checker",
                 equivalence_type="normalized_string", input_type="select", choices=["是", "否"])
    else:
        d.update(checker="text_short_checker", checker_key="text_short_checker",
                 equivalence_type="normalized_string", input_type="select", choices=["A", "B", "C"])
    return d


def _check_seed(seed):
    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an int")
    return seed


def _assemble(order, seed):
    meta = OPS[order - 1]
    rng = random.Random("kx32|%s|%d" % (meta["operation"], seed))
    spec = _BUILDERS[order](rng)
    parts = spec["parts"]
    if len(parts) != len(meta["modes"]):
        raise AssertionError("part count mismatch for order %d" % order)
    answer, pmeta = {}, []
    for i, (p, mode) in enumerate(zip(parts, meta["modes"]), 1):
        if p["mode"] != mode:
            raise AssertionError("mode mismatch for order %d" % order)
        key = "part_%d" % i
        answer[key] = fnum(p["answer"]) if mode == "number" else p["answer"]
        pmeta.append(_part_meta(key, p["label"], mode))
    return meta, spec, answer, pmeta


def build(*, seed, domain_operation, constraints=None):
    seed = _check_seed(seed)
    if domain_operation not in _BY_OP:
        raise ValueError("unknown domain_operation: %r" % (domain_operation,))
    if constraints is not None and not isinstance(constraints, dict):
        raise ValueError("constraints must be a dict or None")
    meta = _BY_OP[domain_operation]
    _, _, answer, _ = _assemble(meta["order"], seed)
    return {"domain_operation": domain_operation, "answer": answer,
            "givens": {"seed": seed, "source_anchor_id": meta["source_anchor_id"]}}


def validate(envelope, *, constraints=None):
    try:
        op = envelope["domain_operation"]
        seed = envelope["givens"]["seed"]
        return envelope == build(seed=seed, domain_operation=op, constraints=constraints)
    except Exception:
        return False


def generate(order, seed):
    seed = _check_seed(seed)
    if not isinstance(order, int) or order < 1 or order > len(OPS):
        raise ValueError("order must be 1..37")
    meta, spec, answer, pmeta = _assemble(order, seed)
    stem = spec["stem"]
    payload = {
        "domain_key": _RAW_DOMAIN_KEY,
        "domain_operation": meta["operation"],
        "problem_type_id": meta["operation"],
        "component_id": meta["source_anchor_id"],
        "skill_id": meta["skill_id"],
        "source_kind": meta["source_kind"],
        "stage": meta["stage"],
        "assessment_position": meta["assessment_position"],
        "question_text": stem,
        "question": stem,
        "correct_answer": "; ".join("%s = %s" % (p["label"], answer["part_%d" % i])
                                    for i, p in enumerate(spec["parts"], 1)),
        "answer": answer,
        "answer_type": "multi_part",
        "presentation_mode": "multiple_inputs",
        "variation_available": True,
        "handwriting_allowed": True,
        "answer_contract": {"answer_type": "multi_part", "checker": "multi_part_answer_checker", "parts": pmeta},
        "reference_solution": list(spec["solution"]),
        "givens": {"seed": seed, "source_anchor_id": meta["source_anchor_id"]},
    }
    if order in VISUAL_ORDERS:
        if not spec["panels"]:
            raise AssertionError("missing panels for order %d" % order)
        vis = _render(spec["panels"], spec["alt"])
        payload["visual"] = vis
        payload["image"] = vis["image_data_url"]
    elif spec["panels"]:
        raise AssertionError("unexpected panels for order %d" % order)
    return payload


def adapt(matrix, *, domain_operation, **_):
    if domain_operation not in _BY_OP:
        raise ValueError("unknown domain_operation: %r" % (domain_operation,))
    bound = _BY_OP[domain_operation]["order"]

    def _generate(order, seed):
        payload = generate(bound, seed)
        payload["display_order"] = order
        return payload

    return _generate

SCOPE=('junior_high', '數學3上', '3 幾何與證明', '3-2 三角形的外心、內心與重心')
DOMAIN_KEY='junior_high.kangxuan_3up_32_triangle_centres'
FORMAL={v['operation']:v for v in ({'order': 1, 'operation': 'junior_kx_3up_32_src01', 'skill_id': 'jh_數學3上_CircumcenterOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_example_001_001', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number']}, {'order': 2, 'operation': 'junior_kx_3up_32_src02', 'skill_id': 'jh_數學3上_CircumcenterOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_in_class_practice_001_002', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number', 'number']}, {'order': 3, 'operation': 'junior_kx_3up_32_src03', 'skill_id': 'jh_數學3上_CircumcenterOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_example_002_003', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number']}, {'order': 4, 'operation': 'junior_kx_3up_32_src04', 'skill_id': 'jh_數學3上_CircumcenterOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_in_class_practice_002_004', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number']}, {'order': 5, 'operation': 'junior_kx_3up_32_src05', 'skill_id': 'jh_數學3上_CircumcenterOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_example_003_005', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number']}, {'order': 6, 'operation': 'junior_kx_3up_32_src06', 'skill_id': 'jh_數學3上_CircumcenterOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_in_class_practice_003_006', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['expression']}, {'order': 7, 'operation': 'junior_kx_3up_32_src07', 'skill_id': 'jh_數學3上_CircumcenterOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_example_004_007', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number']}, {'order': 8, 'operation': 'junior_kx_3up_32_src08', 'skill_id': 'jh_數學3上_CircumcenterOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_in_class_practice_004_008', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number']}, {'order': 9, 'operation': 'junior_kx_3up_32_src09', 'skill_id': 'jh_數學3上_IncenterOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_example_005_009', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number']}, {'order': 10, 'operation': 'junior_kx_3up_32_src10', 'skill_id': 'jh_數學3上_IncenterOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_in_class_practice_005_010', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number']}, {'order': 11, 'operation': 'junior_kx_3up_32_src11', 'skill_id': 'jh_數學3上_IncenterOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_example_006_011', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['A_B_C', 'A_B_C']}, {'order': 12, 'operation': 'junior_kx_3up_32_src12', 'skill_id': 'jh_數學3上_IncenterOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_in_class_practice_006_012', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number']}, {'order': 13, 'operation': 'junior_kx_3up_32_src13', 'skill_id': 'jh_數學3上_IncenterOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_example_007_013', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['A_B_C', 'A_B_C']}, {'order': 14, 'operation': 'junior_kx_3up_32_src14', 'skill_id': 'jh_數學3上_IncenterOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_in_class_practice_007_014', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number']}, {'order': 15, 'operation': 'junior_kx_3up_32_src15', 'skill_id': 'jh_數學3上_IncenterOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_example_008_015', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['A_B_C', 'A_B_C', 'A_B_C']}, {'order': 16, 'operation': 'junior_kx_3up_32_src16', 'skill_id': 'jh_數學3上_IncenterOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_in_class_practice_008_016', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number']}, {'order': 17, 'operation': 'junior_kx_3up_32_src17', 'skill_id': 'jh_數學3上_CentroidOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_in_class_practice_009_017', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number']}, {'order': 18, 'operation': 'junior_kx_3up_32_src18', 'skill_id': 'jh_數學3上_CentroidOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_example_009_018', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['A_B_C', 'A_B_C', 'A_B_C']}, {'order': 19, 'operation': 'junior_kx_3up_32_src19', 'skill_id': 'jh_數學3上_CentroidOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_in_class_practice_010_019', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['A_B_C', 'A_B_C']}, {'order': 20, 'operation': 'junior_kx_3up_32_src20', 'skill_id': 'jh_數學3上_CentroidOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_example_010_020', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number']}, {'order': 21, 'operation': 'junior_kx_3up_32_src21', 'skill_id': 'jh_數學3上_CentroidOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_in_class_practice_011_021', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number']}, {'order': 22, 'operation': 'junior_kx_3up_32_src22', 'skill_id': 'jh_數學3上_CentroidOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_example_011_022', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number', 'number']}, {'order': 23, 'operation': 'junior_kx_3up_32_src23', 'skill_id': 'jh_數學3上_CentroidOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_in_class_practice_012_023', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number']}, {'order': 24, 'operation': 'junior_kx_3up_32_src24', 'skill_id': 'jh_數學3上_CentroidOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_example_012_024', 'source_kind': 'textbook_example', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['number']}, {'order': 25, 'operation': 'junior_kx_3up_32_src25', 'skill_id': 'jh_數學3上_CentroidOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_in_class_practice_013_025', 'source_kind': 'in_class_practice', 'stage': 'advanced', 'assessment_position': None, 'grading': 'objective', 'modes': ['number']}, {'order': 26, 'operation': 'junior_kx_3up_32_src26', 'skill_id': 'jh_數學3上_CircumcenterOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_in_class_practice_014_026', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, {'order': 27, 'operation': 'junior_kx_3up_32_src27', 'skill_id': 'jh_數學3上_CircumcenterOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_in_class_practice_015_027', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, {'order': 28, 'operation': 'junior_kx_3up_32_src28', 'skill_id': 'jh_數學3上_IncenterOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_in_class_practice_016_028', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, {'order': 29, 'operation': 'junior_kx_3up_32_src29', 'skill_id': 'jh_數學3上_CentroidOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_in_class_practice_017_029', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, {'order': 30, 'operation': 'junior_kx_3up_32_src30', 'skill_id': 'jh_數學3上_CentroidOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_in_class_practice_018_030', 'source_kind': 'concept_check', 'stage': 'basic', 'assessment_position': None, 'grading': 'objective', 'modes': ['yes_no']}, {'order': 31, 'operation': 'junior_kx_3up_32_src31', 'skill_id': 'jh_數學3上_CircumcenterOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_exercise_001_031', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 1, 'grading': 'objective', 'modes': ['number', 'number']}, {'order': 32, 'operation': 'junior_kx_3up_32_src32', 'skill_id': 'jh_數學3上_IncenterOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_exercise_002_032', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 2, 'grading': 'objective', 'modes': ['number', 'number']}, {'order': 33, 'operation': 'junior_kx_3up_32_src33', 'skill_id': 'jh_數學3上_IncenterOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_exercise_003_033', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 3, 'grading': 'objective', 'modes': ['number']}, {'order': 34, 'operation': 'junior_kx_3up_32_src34', 'skill_id': 'jh_數學3上_CentroidOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_exercise_004_034', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 4, 'grading': 'objective', 'modes': ['number', 'number']}, {'order': 35, 'operation': 'junior_kx_3up_32_src35', 'skill_id': 'jh_數學3上_CentroidOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_exercise_005_035', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 5, 'grading': 'objective', 'modes': ['number', 'number']}, {'order': 36, 'operation': 'junior_kx_3up_32_src36', 'skill_id': 'jh_數學3上_CentroidOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_exercise_006_036', 'source_kind': 'section_assessment', 'stage': 'assessment', 'assessment_position': 6, 'grading': 'objective', 'modes': ['expression']}, {'order': 37, 'operation': 'junior_kx_3up_32_src37', 'skill_id': 'jh_數學3上_IncenterOfTriangle', 'source_anchor_id': 'junior_high_math_jh_3_up_3-2_exercise_007_037', 'source_kind': 'challenge', 'stage': 'assessment', 'assessment_position': 7, 'grading': 'objective', 'modes': ['yes_no', 'A_B_C', 'yes_no', 'A_B_C']})}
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
    if order in (4, 10, 35) and payload.get("visual_spec"):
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
