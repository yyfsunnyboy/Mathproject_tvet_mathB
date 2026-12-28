# -*- coding: utf-8 -*-
"""Gencode V3 candidate: 數學1下 6-1 垂直、線對稱與三視圖 (35 formal parent operations, orders 3-37).

Stdlib only, deterministic per (operation, seed). Original geometry; every SVG is inline, 580-wide viewBox.
Drawing parts are reference-only (never auto-graded); objective parts use exact Fraction / id-set checks.
"""
import copy
import itertools
import math
import random
import re
from fractions import Fraction
from xml.sax.saxutils import escape

DOMAIN_KEY = "junior_high_math_jh_1_down_6-1"
_PFX = "junior_high_math_jh_1_down_6-1_"
_SK = {"P": "jh_數學1下_PointsLinesAnglesAndNotation", "G": "jh_數學1下_Polygons",
       "S": "jh_數學1下_PerpendicularBisectorsAndLineSymmetricFigures", "V": "jh_數學1下_ThreeViewDrawings"}
# order, anchor suffix, skill, stage, position, source_kind, grading_proposal
_T = [
    (3, "in_class_practice_003_003", "P", "advanced", None, "in_class_practice", "reference_only"),
    (4, "in_class_practice_004_004", "P", "advanced", None, "in_class_practice", "objective"),
    (5, "in_class_practice_005_005", "G", "advanced", None, "thinking", "mixed_objective_reference"),
    (6, "in_class_practice_006_006", "G", "advanced", None, "in_class_practice", "objective"),
    (7, "in_class_practice_007_007", "G", "advanced", None, "in_class_practice", "reference_only"),
    (8, "in_class_practice_008_008", "S", "advanced", None, "in_class_practice", "objective"),
    (9, "in_class_practice_009_009", "S", "advanced", None, "in_class_practice", "objective"),
    (10, "in_class_practice_010_010", "S", "advanced", None, "in_class_practice", "objective"),
    (11, "in_class_practice_011_011", "S", "advanced", None, "in_class_practice", "objective"),
    (12, "in_class_practice_012_012", "S", "advanced", None, "in_class_practice", "mixed_objective_reference"),
    (13, "example_001_013", "S", "basic", None, "textbook_example", "mixed_objective_reference"),
    (14, "in_class_practice_013_014", "S", "advanced", None, "in_class_practice", "mixed_objective_reference"),
    (15, "in_class_practice_014_015", "S", "advanced", None, "thinking", "mixed_objective_reference"),
    (16, "example_002_016", "S", "basic", None, "textbook_example", "reference_only"),
    (17, "in_class_practice_015_017", "S", "advanced", None, "in_class_practice", "reference_only"),
    (18, "example_003_018", "S", "basic", None, "textbook_example", "reference_only"),
    (19, "in_class_practice_016_019", "S", "advanced", None, "in_class_practice", "reference_only"),
    (20, "example_004_020", "S", "basic", None, "textbook_example", "reference_only"),
    (21, "in_class_practice_017_021", "S", "advanced", None, "in_class_practice", "objective"),
    (22, "example_005_022", "V", "basic", None, "textbook_example", "reference_only"),
    (23, "in_class_practice_018_023", "V", "advanced", None, "in_class_practice", "reference_only"),
    (24, "example_006_024", "V", "basic", None, "textbook_example", "objective"),
    (25, "in_class_practice_019_025", "V", "advanced", None, "in_class_practice", "objective"),
    (26, "in_class_practice_020_026", "P", "basic", None, "concept_check", "objective"),
    (27, "in_class_practice_021_027", "S", "basic", None, "concept_check", "objective"),
    (28, "in_class_practice_022_028", "G", "basic", None, "concept_check", "objective"),
    (29, "in_class_practice_023_029", "S", "basic", None, "concept_check", "objective"),
    (30, "exercise_001_030", "P", "assessment", 1, "section_assessment", "objective"),
    (31, "exercise_002_031", "G", "assessment", 2, "section_assessment", "reference_only"),
    (32, "exercise_003_032", "S", "assessment", 3, "section_assessment", "objective"),
    (33, "exercise_004_033", "S", "assessment", 4, "section_assessment", "mixed_objective_reference"),
    (34, "exercise_005_034", "S", "assessment", 5, "section_assessment", "reference_only"),
    (35, "exercise_006_035", "S", "assessment", 6, "section_assessment", "objective"),
    (36, "exercise_007_036", "V", "assessment", 7, "section_assessment", "objective"),
    (37, "exercise_008_037", "S", "assessment", 8, "challenge", "mixed_objective_reference"),
]
FORMAL = [dict(order=o, operation_id="op_%02d" % o, source_anchor_id=_PFX + a, skill_id=_SK[s], stage=st,
               assessment_position=p, source_kind=k, grading_proposal=g) for o, a, s, st, p, k, g in _T]


_RAW_FORMAL=FORMAL

def resolve_catalog():
    return copy.deepcopy(_RAW_FORMAL)


def _resolve_op(x):
    if isinstance(x, dict):
        x = x.get("order", x.get("source_anchor_id"))
    if isinstance(x, str):
        for op in _RAW_FORMAL:
            if x in (op["source_anchor_id"], op["operation_id"]):
                return op
        if x.isdigit():
            x = int(x)
    if isinstance(x, int) and not isinstance(x, bool):
        for op in _RAW_FORMAL:
            if op["order"] == x:
                return op
    raise ValueError("unknown operation: %r" % (x,))


# ---------------------------------------------------------------- vectors / svg
LETTERS = list("ABCDEFGHJMNPQRSTUVWXYZ")
INK, BLUE, RED, GREEN, GRID, PAPER, FILL = "#1f2933", "#1565c0", "#c62828", "#2e7d32", "#cfd8dc", "#fff8e1", "#e3f2fd"


def vsub(a, b): return (a[0] - b[0], a[1] - b[1])
def vadd(a, b): return (a[0] + b[0], a[1] + b[1])
def vmul(a, k): return (a[0] * k, a[1] * k)
def vlen(a): return math.hypot(a[0], a[1])
def cross(a, b): return a[0] * b[1] - a[1] * b[0]


def vunit(a):
    l = vlen(a)
    return (a[0] / l, a[1] / l) if l > 1e-12 else (0.0, -1.0)


def centroid(pts):
    return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))


def _f(v):
    s = "%.1f" % v
    return s[:-2] if s.endswith(".0") else s


def fit_points(pts, box):
    x0, y0, x1, y1 = box
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    w = max(xs) - min(xs); h = max(ys) - min(ys)
    s = min((x1 - x0) / w if w > 1e-9 else 1e9, (y1 - y0) / h if h > 1e-9 else 1e9)
    cx = (max(xs) + min(xs)) / 2; cy = (max(ys) + min(ys)) / 2
    return [((p[0] - cx) * s + (x0 + x1) / 2, (p[1] - cy) * s + (y0 + y1) / 2) for p in pts]


class Canvas(object):
    def __init__(self, h, label):
        self.h, self.label = h, label
        self.text_boxes = []
        self.items = ['<rect x="0" y="0" width="580" height="%d" fill="#ffffff"/>' % h]

    def line(self, p, q, stroke=INK, sw=3, dash=None):
        da = ' stroke-dasharray="%s"' % dash if dash else ""
        self.items.append('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s" stroke-linecap="round"%s/>'
                          % (_f(p[0]), _f(p[1]), _f(q[0]), _f(q[1]), stroke, sw, da))

    def poly(self, pts, fill="none", stroke=INK, sw=3, dash=None, close=True, opacity=1):
        da = ' stroke-dasharray="%s"' % dash if dash else ""
        op = ' fill-opacity="%s"' % opacity if opacity != 1 else ""
        self.items.append('<%s points="%s" fill="%s"%s stroke="%s" stroke-width="%s" stroke-linejoin="round"%s/>' % (
            "polygon" if close else "polyline", " ".join("%s,%s" % (_f(x), _f(y)) for x, y in pts), fill, op, stroke, sw, da))

    def circle(self, c, r, fill=INK, stroke="none", sw=0):
        self.items.append('<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" stroke-width="%s"/>' % (_f(c[0]), _f(c[1]), _f(r), fill, stroke, sw))

    def text(self, x, y, s, size=24, anchor="middle", fill=INK, weight=None):
        size = max(22, size)
        w=sum(size if ord(c)>255 else size*.6 for c in str(s))
        left=0 if anchor=="start" else (w/2 if anchor=="middle" else w)
        def candidate(cx,cy):
            cx=min(max(cx,6+left),574-(w-left));cy=min(max(cy,6+size/2),self.h-6-size/2)
            b=(cx-left,cy-size/2,cx-left+w,cy+size/2)
            return cx,cy,b
        offsets=[(0,0)]+sorted(((dx,dy) for dx in range(-64,65,8) for dy in range(-64,65,8) if dx or dy),key=lambda p:p[0]*p[0]+p[1]*p[1])
        for dx,dy in offsets:
            cx,cy,b=candidate(x+dx,y+dy)
            if not any(b[0]+3<c[2] and c[0]+3<b[2] and b[1]+3<c[3] and c[1]+3<b[3] for c in self.text_boxes):
                break
        else:raise ValueError("diagram labels cannot be placed without overlap")
        x,y=cx,cy;self.text_boxes.append(b)
        wt = ' font-weight="%s"' % weight if weight else ""
        self.items.append('<text x="%s" y="%s" font-size="%d" font-family="sans-serif" text-anchor="%s" dominant-baseline="central" '
                          'fill="%s"%s stroke="#ffffff" stroke-width="5" stroke-linejoin="round" paint-order="stroke">%s</text>'
                          % (_f(x), _f(y), size, anchor, fill, wt, escape(s)))

    def head(self, tip, d, stroke=INK, size=16):
        n = (-d[1], d[0]); b = (tip[0] - d[0] * size, tip[1] - d[1] * size)
        self.poly([tip, (b[0] + n[0] * size * .45, b[1] + n[1] * size * .45), (b[0] - n[0] * size * .45, b[1] - n[1] * size * .45)],
                  fill=stroke, stroke=stroke, sw=1)

    def arrow(self, p, q, stroke=INK, sw=3, dash=None):
        self.line(p, q, stroke, sw, dash)
        self.head(q, vunit(vsub(q, p)), stroke)

    def render(self):
        lab = escape(self.label, {'"': "&quot;"})
        return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 580 %d" width="580" height="%d" style="max-width:100%%;height:auto" '
                'role="img" aria-label="%s"><title>%s</title>%s</svg>' % (self.h, self.h, lab, escape(self.label), "".join(self.items)))


def clip_param(p, d, box):
    x0, y0, x1, y1 = box
    lo, hi = -1e9, 1e9
    for pc, dc, a, b in ((p[0], d[0], x0, x1), (p[1], d[1], y0, y1)):
        if abs(dc) < 1e-12:
            if pc < a or pc > b:
                return None
        else:
            t1, t2 = (a - pc) / dc, (b - pc) / dc
            if t1 > t2: t1, t2 = t2, t1
            lo, hi = max(lo, t1), min(hi, t2)
    return (lo, hi) if lo <= hi else None


def right_angle(cv, v, u, w, size=18):
    cv.poly([vadd(v, vmul(u, size)), vadd(vadd(v, vmul(u, size)), vmul(w, size)), vadd(v, vmul(w, size))], close=False, sw=2.5)


def label_pts(cv, pts, names, center=None, dist=28, color=BLUE):
    c = center or centroid(pts)
    for p, s in zip(pts, names):
        d = vunit(vsub(p, c))
        cv.text(p[0] + d[0] * dist, p[1] + d[1] * dist, s, 26, fill=color, weight="bold")


def rand_convex(rng, n, cx, cy, r0, r1, jit=12):
    for _ in range(300):
        pts = []
        for i in range(n):
            a = math.radians(360.0 * i / n + rng.uniform(-jit, jit) - 90)
            r = rng.uniform(r0, r1)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        cs = [cross(vsub(pts[(i + 1) % n], pts[i]), vsub(pts[(i + 2) % n], pts[(i + 1) % n])) for i in range(n)]
        if all(c > 1 for c in cs) and min(vlen(vsub(pts[(i + 1) % n], pts[i])) for i in range(n)) > 60:
            return pts
    r = (r0 + r1) / 2
    return [(cx + r * math.cos(math.radians(360.0 * i / n - 90)), cy + r * math.sin(math.radians(360.0 * i / n - 90))) for i in range(n)]


def convex_hull(points):
    pts = sorted(set(points))
    if len(pts) <= 2: return pts
    cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def area2(poly):
    return abs(sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly))))


def reflect_pt(p, c, d):
    t = (p[0] - c[0]) * d[0] + (p[1] - c[1]) * d[1]
    q = (c[0] + t * d[0], c[1] + t * d[1])
    return (2 * q[0] - p[0], 2 * q[1] - p[1])


def find_axes(pts, tol=1e-6):
    """All mirror axes of a simple polygon given as a cyclic vertex list."""
    n = len(pts); c = centroid(pts); cands = []
    for p in pts:
        v = vsub(p, c)
        if vlen(v) > 1e-9: cands.append(vunit(v))
    for i in range(n):
        for j in range(i + 1, n):
            v = vsub(pts[j], pts[i])
            if vlen(v) > 1e-9: cands.append(vunit((-v[1], v[0])))
    axes = []
    for d in cands:
        if any(abs(cross(d, a)) < 1e-9 for a in axes): continue
        r = [reflect_pt(p, c, d) for p in pts]
        ok = False
        for s in range(n):
            for sg in (1, -1):
                if all(vlen(vsub(r[(sg * k + s) % n], pts[k])) < tol for k in range(n)):
                    ok = True
        if ok: axes.append(d)
    return [{"c": c, "d": d} for d in axes]


# ---------------------------------------------------------------- question builder
def _fs(v): return str(Fraction(v))
def _ns(v):
    v = Fraction(v)
    return str(v.numerator) if v.denominator == 1 else ("%.2f" % float(v)).rstrip("0")


class Q(object):
    def __init__(self, text):
        self.text, self.parts, self.cons, self.figures, self.tables, self.refs = text, [], [], [], [], []
        self.spec, self.expl = {}, ""

    def fig(self, fid, title, kind, cv): self.figures.append({"id": fid, "title": title, "kind": kind, "svg": cv.render()})
    def ref(self, rid, title, cv): self.refs.append({"id": rid, "title": title, "kind": "reference_drawing", "svg": cv.render()})

    def number(self, pid, label, v):
        self.parts.append({"id": pid, "label": label, "input_type": "number", "graded": True})
        self.cons.append({"id": pid, "checker": "exact_number", "expected": _fs(v),
                          "required_form": "整數、小數或分數(例如 7/2 或 3.5),只填數值不加單位;等值即可"})

    def choice(self, pid, label, choices, correct):
        self.parts.append({"id": pid, "label": label, "input_type": "single_choice", "graded": True,
                           "choices": [{"id": i, "label": l} for i, l in choices]})
        self.cons.append({"id": pid, "checker": "single_choice_id", "expected": correct, "required_form": "選擇一個選項"})

    def multi(self, pid, label, choices, correct):
        self.parts.append({"id": pid, "label": label, "input_type": "multiple_choice", "graded": True,
                           "choices": [{"id": i, "label": l} for i, l in choices]})
        self.cons.append({"id": pid, "checker": "choice_set_exact", "expected": sorted(correct), "required_form": "勾選所有正確選項(可能只有一項)"})

    def yesno(self, pid, label, truth, yes="是", no="否"):
        self.choice(pid, label, [("yes", yes), ("no", no)], "yes" if truth else "no")

    def drawing(self, pid, label, bg=None, blank=None):
        self.parts.append({"id": pid, "label": label, "input_type": "drawing", "graded": False,
                           "canvas": {"canvas_id": "canvas_" + pid, "kind": "blank_independent_drawing_canvas",
                                      "background_figure_id": bg, "svg": blank}})
        self.cons.append({"id": pid, "checker": "reference_only_not_graded", "expected": None,
                          "required_form": "作圖題:送出後顯示參考圖,系統不自動評分"})

    def payload(self, op, seed):
        g = [c for c in self.cons if c["checker"] != "reference_only_not_graded"]
        mode = "reference_only" if not g else ("objective" if len(g) == len(self.cons) else "mixed_objective_reference")
        return {"schema": "mathb_gencode_v3_question", "domain_key": DOMAIN_KEY, "operation": copy.deepcopy(op), "seed": seed,
                "grading_mode": mode, "question_text": self.text, "parts": self.parts, "figures": self.figures,
                "tables": self.tables,
                "answer_contract": {"checker": "multi_part_answer_checker", "parts": self.cons},
                "reference_drawings": self.refs, "reference_explanation": self.expl, "geometry_spec": self.spec}


def letters(rng, k): return rng.sample(LETTERS, k)
def _lbl(i): return "甲乙丙丁"[i]


# ---------------------------------------------------------------- 3 / 30 / 26 points lines rays
def g03(rng):
    cells = [(i, j) for i in range(5) for j in range(4)]
    pick = [(0, 0), (2, 0), (4, 1), (1, 2), (3, 3)]
    for _ in range(500):
        c = rng.sample(cells, 5)
        if all(cross(vsub(c[j], c[i]), vsub(c[k], c[i])) != 0 for i, j, k in itertools.combinations(range(5), 3)):
            pick = c; break
    nm = letters(rng, 5)
    pts = [(70 + 110 * i, 60 + 85 * j) for i, j in pick]

    def cv_of(kind=None, a=None, b=None, title="平面上的五個點"):
        cv = Canvas(380, title)
        if kind:
            p, q = pts[a], pts[b]; d = vunit(vsub(q, p))
            box = (12, 12, 568, 368)
            if kind == "segment":
                cv.line(p, q, RED, 5)
            else:
                lo, hi = clip_param(p, d, box)
                if kind == "ray":
                    e = vadd(p, vmul(d, hi)); cv.line(p, e, RED, 5); cv.head(e, d, RED, 18)
                else:
                    s0, e = vadd(p, vmul(d, lo)), vadd(p, vmul(d, hi))
                    cv.line(s0, e, RED, 5); cv.head(e, d, RED, 18); cv.head(s0, vmul(d, -1), RED, 18)
        for p, s in zip(pts, nm):
            cv.circle(p, 7); cv.text(p[0] + 22, p[1] - 22, s, 26, fill=BLUE, weight="bold")
        return cv
    tasks = [("segment", 0, 1, "線段 %s%s" % (nm[0], nm[1])), ("ray", 2, 3, "射線 %s%s(端點 %s,朝 %s 的方向延伸)" % (nm[2], nm[3], nm[2], nm[3])),
             ("ray", 3, 2, "射線 %s%s(端點 %s,朝 %s 的方向延伸)" % (nm[3], nm[2], nm[3], nm[2])), ("line", 4, 0, "直線 %s%s" % (nm[4], nm[0]))]
    q = Q("平面上有 %s 五個點(如圖)。請在各自獨立的作圖區畫出下列圖形,注意端點與延伸方向。" % "、".join(nm))
    q.fig("points", "五個點", "points_plane", cv_of())
    for i, (k, a, b, t) in enumerate(tasks):
        q.drawing("draw_%d" % (i + 1), "(%d) 畫出%s" % (i + 1, t), bg="points")
        q.ref("ref_%d" % (i + 1), "參考圖(%d)" % (i + 1), cv_of(k, a, b, "參考作圖"))
    q.spec = {"points": {n: list(p) for n, p in zip(nm, pts)}, "tasks": [[k, nm[a], nm[b]] for k, a, b, _ in tasks]}
    q.expl = "線段有兩個端點;射線只有一個端點並朝一個方向無限延伸;直線向兩端無限延伸。"
    return q


def g26(rng):
    nm = letters(rng, 3)
    th = math.radians(rng.choice([0, 180, 25, -25, 155, -155]))
    d = (math.cos(th), math.sin(th))
    E = (290 - 130 * d[0], 175 - 130 * d[1])
    pt = {nm[0]: E, nm[1]: vadd(E, vmul(d, 95)), nm[2]: vadd(E, vmul(d, 190))}
    cv = Canvas(340, "一條射線與三個點")
    tip = vadd(E, vmul(d, 270)); cv.line(E, tip, INK, 4); cv.head(tip, d, INK, 18)
    n = (-d[1], d[0])
    if n[1] > 0: n = (-n[0], -n[1])
    for i, s in enumerate(nm):
        cv.circle(pt[s], 9 if i == 0 else 6); cv.text(pt[s][0] + n[0] * 32, pt[s][1] + n[1] * 32, s, 26, fill=BLUE, weight="bold")
    truth = rng.random() < 0.5
    pairs = [(a, b) for a in nm for b in nm if a != b]
    good = [(nm[0], nm[1]), (nm[0], nm[2])]
    st = rng.choice(good if truth else [p for p in pairs if p not in good])
    q = Q("下圖中,實心大圓點是一條射線的端點,射線向有箭頭的一端延伸。請判斷:這條射線可以記作「射線 %s%s」嗎?" % st)
    q.fig("ray", "射線", "ray_figure", cv)
    q.yesno("part_1", "可以記作射線 %s%s 嗎?" % st, truth, "可以", "不可以")
    q.spec = {"endpoint": nm[0], "on_ray": [nm[1], nm[2]], "statement": list(st)}
    q.expl = "射線 XY 的第一個字母是端點、第二個字母是射線上另一點。端點是 %s,所以只有以 %s 開頭的記法正確。" % (nm[0], nm[0])
    return q


def g30(rng):
    dirs = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1), (2, 1), (2, -1), (-2, 1), (-2, -1), (1, 2), (1, -2), (-1, 2), (-1, -2)]
    gm = lambda p: (10 + 40 * p[0], 330 - 40 * p[1])
    for _ in range(5000):
        a, b = rng.choice(dirs), rng.choice(dirs)
        ang = math.degrees(math.atan2(abs(a[0] * b[1] - a[1] * b[0]), a[0] * b[0] + a[1] * b[1]))
        if not 40 <= ang <= 140: continue
        O = (rng.randint(4, 9), rng.randint(3, 5))
        ka = rng.choice([1, 2]); kq = ka + rng.choice([1, 2]); kb = rng.choice([1, 2])
        co = {"A": (ka, 0), "Q": (kq, 0), "W": (-1, 0), "B": (0, kb), "Z": (0, kb + 1), "I": (rng.choice([1, 2]), rng.choice([1, 2])), "X": (1, -1)}
        P = {k: (O[0] + p * a[0] + r * b[0], O[1] + p * a[1] + r * b[1]) for k, (p, r) in co.items()}
        P["O"] = O
        v = list(P.values())
        if not all(1 <= x <= 13 and 1 <= y <= 7 for x, y in v): continue
        if any(vlen(vsub(p, q)) < 1.4 for p, q in itertools.combinations(v, 2)): continue
        break
    else:
        raise RuntimeError("g30")
    pool = letters(rng, 7)
    nm = dict(zip(["A", "B", "Q", "Z", "I", "X", "W"], pool)); nm["O"] = "O"
    cv = Canvas(340, "平面上的角與點")
    for i in range(15): cv.line((10 + 40 * i, 10), (10 + 40 * i, 330), GRID, 1.5)
    for j in range(9): cv.line((10, 330 - 40 * j), (570, 330 - 40 * j), GRID, 1.5)
    for r in ("A", "B"):
        s = gm(P["O"]); dd = vunit(vsub(gm(P[r]), s)); lo, hi = clip_param(s, dd, (8, 8, 572, 332))
        e = vadd(s, vmul(dd, hi)); cv.line(s, e, INK, 4); cv.head(e, dd, INK, 16)
    for k, s in nm.items():
        p = gm(P[k]); cv.circle(p, 6); cv.text(p[0], p[1] - 24, s, 26, fill=BLUE, weight="bold")
    ex = ["Q", "W", "Z", "I", "X"]
    ch = [(nm[k], nm[k]) for k in ex]; rng.shuffle(ch)
    q = Q("平面上有一個角 ∠%sO%s(由射線 O%s 與射線 O%s 組成)和幾個點(如圖,格線僅供參考位置)。" % (nm["A"], nm["B"], nm["A"], nm["B"]))
    q.fig("plane", "角與標點圖", "points_plane", cv)
    q.choice("part_1", "(1) 哪一點在 ∠%sO%s 的內部?" % (nm["A"], nm["B"]), ch, nm["I"])
    q.choice("part_2", "(2) 哪一點在射線 O%s 上(除了 O、%s 以外)?" % (nm["A"], nm["A"]), ch, nm["Q"])
    q.spec = {"points": {nm[k]: list(P[k]) for k in P}, "O": list(O), "A": nm["A"], "B": nm["B"], "interior": nm["I"], "on_ray_OA": nm["Q"]}
    q.expl = "內部點在兩射線之間且不在射線上;射線 OA 上的點必須與 A 在 O 的同一側、且共線。"
    return q


# ---------------------------------------------------------------- 4 angles
def g04(rng):
    nm = letters(rng, 4)
    mode = rng.choice(["free", "ab90", "bc90", "free"])
    for _ in range(1000):
        a, b, c = [rng.randrange(15, 81, 5) for _ in range(3)]
        if mode == "ab90": b = 90 - a
        elif mode == "bc90": c = 90 - b
        if min(a, b, c) >= 15 and a + b + c <= 170: break
    else:
        a, b, c = 30, 40, 50
    tot = a + b + c; s0 = (180 - tot) / 2.0
    th = [s0, s0 + a, s0 + a + b, s0 + tot]
    if rng.random() < 0.5: th = [180 - t for t in th]
    O = (290, 330); cv = Canvas(380, "共端點的四條射線")
    for t, s in zip(th, nm):
        r = math.radians(t); d = (math.cos(r), -math.sin(r)); e = (O[0] + 240 * d[0], O[1] + 240 * d[1])
        cv.line(O, e, INK, 4); cv.head(e, d, INK, 16); cv.text(O[0] + 272 * d[0], O[1] + 272 * d[1], s, 26, fill=BLUE, weight="bold")
    cv.circle(O, 6); cv.text(290, 358, "O", 26, fill=BLUE, weight="bold")
    A, B, C, D = nm
    kind = lambda x: "銳角" if x < 90 else ("直角" if x == 90 else "鈍角")
    q = Q("圖中 O 是四條射線的共同端點。已知 ∠%sO%s = %d°、∠%sO%s = %d°、∠%sO%s = %d°。請求下列三個角的度數,並判斷是銳角、直角或鈍角。" % (A, B, a, B, C, b, C, D, c))
    q.fig("rays", "四條射線", "angle_figure", cv)
    ch = [("acute", "銳角"), ("right", "直角"), ("obtuse", "鈍角")]
    key = lambda x: "acute" if x < 90 else ("right" if x == 90 else "obtuse")
    vals = [("%s%s" % (A, C), a + b), ("%s%s" % (B, D), b + c), ("%s%s" % (A, D), a + b + c)]
    for i, (n, v) in enumerate(vals):
        n3 = "∠%sO%s" % (n[0], n[1])
        q.number("part_%d" % (2 * i + 1), "(%d) %s 的度數" % (2 * i + 1, n3), v)
        q.choice("part_%d" % (2 * i + 2), "(%d) %s 是哪一種角?" % (2 * i + 2, n3), ch, key(v))
    q.spec = {"names": nm, "ray_angles_deg": th, "given": [a, b, c]}
    q.expl = "相鄰的角相加:度數 < 90 為銳角,= 90 為直角,90 ~ 180 為鈍角。"
    return q


# ---------------------------------------------------------------- polygons
def poly_cv(pts, names, title, hl=None, diags=(), ticks=False):
    cv = Canvas(430, title)
    cv.poly(pts, fill=FILL)
    for i, j in diags: cv.line(pts[i], pts[j], RED, 4, "10,7")
    for i, p in enumerate(pts): cv.circle(p, 9 if hl == i else 5, fill=RED if hl == i else INK)
    label_pts(cv, pts, names)
    return cv


def g05(rng):
    n = rng.choice([4, 6])
    if n == 4:
        g = rng.choice([40, 50, 60, 70, 110, 120, 130, 140]); gaps = [g, 180 - g] * 2
    else:
        combos = [(x, y, 180 - x - y) for x in range(30, 121, 10) for y in range(30, 121, 10) if 30 <= 180 - x - y <= 120 and not (x == y == 60)]
        gaps = list(rng.choice(combos)) * 2
    ang = [rng.choice(range(0, 360, 15))]
    for gp in gaps[:-1]: ang.append(ang[-1] + gp)
    p = [(0.0, 0.0)]
    for t in ang: p.append((p[-1][0] + math.cos(math.radians(t)), p[-1][1] + math.sin(math.radians(t))))
    pts = fit_points(p[:-1], (110, 90, 470, 340))
    nm = letters(rng, n)
    cv = poly_cv(pts, nm, "各邊等長的多邊形")
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]; m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); u = vunit(vsub(b, a)); w = (-u[1], u[0])
        cv.line(vadd(m, vmul(w, 9)), vadd(m, vmul(w, -9)), RED, 3)
    q = Q("下圖是一個%s,每一邊上的短線表示各邊長度相等。請判斷它是不是正多邊形，並在計算紙寫出理由。" % ("四邊形" if n == 4 else "六邊形"))
    q.fig("poly", "等邊多邊形", "polygon_figure", cv)
    q.yesno("part_1", "此多邊形是正多邊形嗎?", False)
    q.drawing("draw_1", "寫出判斷理由", blank=Canvas(240,"理由書寫區").render())
    ia = [180 - gp for gp in gaps[:n]]
    q.spec = {"names": nm, "points": [list(x) for x in pts]}
    q.expl = "正多邊形必須各邊相等且各內角相等。此圖各邊雖相等,但內角分別約為 %s 度,並不全相等,所以不是正多邊形。" % "、".join(str(x) for x in ia)
    return q


def _names_valid(names):
    n = len(names); v = set()
    for k in range(n):
        r = names[k:] + names[:k]; v.add("".join(r)); v.add("".join(reversed(r)))
    return v


def g06(rng):
    n = rng.choice([5, 6]); nm = letters(rng, n)
    pts = rand_convex(rng, n, 290, 215, 125, 150)
    valid = sorted(_names_valid(nm)); inv = None
    for _ in range(60):
        l = list(rng.choice(valid)); i = rng.randrange(n - 1); l[i], l[i + 1] = l[i + 1], l[i]
        if "".join(l) not in valid: inv = "".join(l); break
    if inv is None:
        l = list(nm)
        while "".join(l) in valid: rng.shuffle(l)
        inv = "".join(l)
    seqs = rng.sample(valid, 3) + [inv]; rng.shuffle(seqs)
    nn = "五" if n == 5 else "六"
    q = Q("%s邊形的頂點如圖。替多邊形命名時,頂點要沿著相鄰的邊依序繞一圈(順時針或逆時針都可以,起點任選)。下列哪一個名稱「不能」用來稱呼這個多邊形?" % nn)
    q.fig("poly", "多邊形", "polygon_figure", poly_cv(pts, nm, "多邊形與頂點"))
    q.choice("part_1", "不能用來稱呼此多邊形的名稱是", [("opt_%d" % (i + 1), "%s、%s邊形 %s" % (_lbl(i), nn, s)) for i, s in enumerate(seqs)], "opt_%d" % (seqs.index(inv) + 1))
    q.spec = {"vertex_order": nm, "choices": {"opt_%d" % (i + 1): s for i, s in enumerate(seqs)}, "invalid": "opt_%d" % (seqs.index(inv) + 1)}
    q.expl = "合法名稱必須相鄰字母對應相鄰頂點;%s 中有不相鄰的頂點被連在一起。" % inv
    return q


def g07(rng):
    nm = letters(rng, 6); pts = rand_convex(rng, 6, 290, 215, 125, 150)
    v = rng.randrange(6); tg = [(v + k) % 6 for k in (2, 3, 4)]
    q = Q("六邊形如圖。請在作圖區畫出從頂點 %s 出發、連到不相鄰頂點的全部對角線。" % nm[v])
    q.fig("poly", "六邊形", "polygon_figure", poly_cv(pts, nm, "六邊形", hl=v))
    q.drawing("draw_1", "畫出從頂點 %s 出發的全部對角線" % nm[v], bg="poly")
    q.ref("ref_1", "參考圖:%s 出發的 3 條對角線" % nm[v], poly_cv(pts, nm, "參考作圖", hl=v, diags=[(v, t) for t in tg]))
    q.spec = {"names": nm, "points": [list(p) for p in pts], "vertex": nm[v], "diagonals": [[nm[v], nm[t]] for t in tg]}
    q.expl = "六邊形從一個頂點可連出 3 條對角線,連到與它不相鄰的 3 個頂點。"
    return q


def g31(rng):
    nm = letters(rng, 5); pts = rand_convex(rng, 5, 290, 215, 125, 150)
    dg = [(i, (i + 2) % 5) for i in range(5)]
    q = Q("五邊形如圖。請在作圖區畫出這個五邊形的全部對角線。")
    q.fig("poly", "五邊形", "polygon_figure", poly_cv(pts, nm, "五邊形"))
    q.drawing("draw_1", "畫出全部對角線", bg="poly")
    q.ref("ref_1", "參考圖:5 條對角線", poly_cv(pts, nm, "參考作圖", diags=dg))
    q.spec = {"names": nm, "points": [list(p) for p in pts], "diagonals": [[nm[i], nm[j]] for i, j in dg]}
    q.expl = "五邊形共有 5 條對角線,每個頂點連出 2 條。"
    return q


def g28(rng):
    nm = letters(rng, 4); pts = rand_convex(rng, 4, 290, 215, 115, 145)
    valid = _names_valid(nm); truth = rng.random() < 0.5
    pool = sorted(valid) if truth else [s for s in ("".join(p) for p in itertools.permutations(nm)) if s not in valid]
    s = rng.choice(pool)
    q = Q("四邊形的頂點如圖。請判斷:把這個四邊形記作「四邊形 %s」是否正確?(命名時要沿著相鄰的邊依序繞一圈)" % s)
    q.fig("poly", "四邊形", "polygon_figure", poly_cv(pts, nm, "四邊形"))
    q.yesno("part_1", "「四邊形 %s」的記法正確嗎?" % s, truth, "正確", "不正確")
    q.spec = {"order": nm, "statement": s}
    q.expl = "相鄰字母必須是相鄰的頂點(順、逆時針皆可)。"
    return q


# ---------------------------------------------------------------- perpendicular distance / midpoints
def g08(rng):
    dirs = [(1, 0), (0, 1), (1, 1), (1, -1), (2, 1), (1, 2), (2, -1), (1, -2)]
    gm = lambda p: (10 + 40 * p[0], 330 - 40 * p[1])
    for _ in range(4000):
        d = rng.choice(dirs); n = (-d[1], d[0]); F = (rng.randint(3, 10), rng.randint(2, 6))
        s1, s2 = rng.choice([-2, -1, 1, 2]), rng.choice([-2, -1, 1, 2]); k = rng.choice([1, 2])
        tq = rng.choice([-3, -2, 2, 3]); tdp = rng.choice([-3, -2, -1, 1, 2, 3])
        if k == 2:
            tdq = rng.choice([t for t in range(-3, 4) if t != tq]); lt = [0, tdp, tq, tdq]
        else:
            o = [t for t in range(-3, 4) if t != tq]; t2, t3 = rng.sample(o, 2); lt = [0, tdp, t2, t3]
        if len(set(lt)) < 4: continue
        L = [(F[0] + t * d[0], F[1] + t * d[1]) for t in lt]
        Pp = (F[0] + s1 * n[0], F[1] + s1 * n[1]); Qp = (F[0] + tq * d[0] + s2 * n[0], F[1] + tq * d[1] + s2 * n[1])
        allp = L + [Pp, Qp]
        if not all(1 <= x <= 13 and 1 <= y <= 7 for x, y in allp): continue
        if vlen(vsub(Pp, Qp)) < 1.8: continue
        break
    else:
        raise RuntimeError("g08")
    nm = letters(rng, 6)
    lp = dict(zip(["a", "b", "c", "e"], nm[:4])); PN, QN = nm[4], nm[5]
    segs = [(PN, lp["a"], True, Pp, L[0], s1), (PN, lp["b"], False, Pp, L[1], s1)]
    segs += [(QN, lp["c"], k == 2, Qp, L[2], s2), (QN, lp["e"], False, Qp, L[3], s2)]
    cv = Canvas(340, "直線與兩個點")
    for i in range(15): cv.line((10 + 40 * i, 10), (10 + 40 * i, 330), GRID, 1.5)
    for j in range(9): cv.line((10, 330 - 40 * j), (570, 330 - 40 * j), GRID, 1.5)
    base = gm(F); dd = (d[0], -d[1]); lo, hi = clip_param(base, vunit(dd), (8, 8, 572, 332)); du = vunit(dd)
    cv.line(vadd(base, vmul(du, lo)), vadd(base, vmul(du, hi)), INK, 4)
    e = vadd(base, vmul(du, hi - 28)); ns = vunit((n[0], -n[1])); cv.text(e[0] + ns[0] * 24, e[1] + ns[1] * 24, "L", 26, weight="bold")
    for (a, b, _, p, l, s) in segs: cv.line(gm(p), gm(l), BLUE, 3)
    for (a, b, _, p, l, s) in segs:
        cv.circle(gm(p), 6); cv.circle(gm(l), 6)
    for p, name, s in ((Pp, PN, s1), (Qp, QN, s2)):
        g = gm(p); sg = 1 if s > 0 else -1; cv.text(g[0] + ns[0] * 26 * sg, g[1] + ns[1] * 26 * sg, name, 26, fill=RED, weight="bold")
    for (a, b, _, p, l, s) in segs:
        g = gm(l); sg = -1 if s > 0 else 1; cv.text(g[0] + ns[0] * 26 * sg, g[1] + ns[1] * 26 * sg, b, 26, fill=BLUE, weight="bold")
    order = list(range(4)); rng.shuffle(order)
    ch = [("seg_%d" % (i + 1), "線段 %s%s" % (segs[o][0], segs[o][1])) for i, o in enumerate(order)]
    corr = ["seg_%d" % (i + 1) for i, o in enumerate(order) if segs[o][2]]
    q = Q("圖中 %s、%s 是直線 L 外的兩個點,其餘字母是 L 上的點(格線僅供判斷位置)。哪些線段的長度,可以表示某一點到直線 L 的距離?(可複選)" % (PN, QN))
    q.fig("dist", "點與直線", "perpendicular_figure", cv)
    q.multi("part_1", "選出所有正確的線段", ch, corr)
    q.spec = {"line": {"point": list(F), "dir": list(d)}, "candidates": {"seg_%d" % (i + 1): [segs[o][0], segs[o][1]] for i, o in enumerate(order)},
              "points": {PN: list(Pp), QN: list(Qp), lp["a"]: list(L[0]), lp["b"]: list(L[1]), lp["c"]: list(L[2]), lp["e"]: list(L[3])}, "correct": sorted(corr)}
    q.expl = "點到直線的距離是從該點作垂線段的長度,所以只有與 L 垂直的線段才算。"
    return q


def _seg_line(cv, xs, y, names, tickpairs=()):
    cv.line((xs[0], y), (xs[-1], y), INK, 4)
    for x, s in zip(xs, names):
        cv.circle((x, y), 7); cv.text(x, y + 34, s, 26, fill=BLUE, weight="bold")


def g09(rng):
    nm = letters(rng, 4); var = rng.choice([0, 1]); L = rng.randint(6, 60); u = Fraction(L, 4)
    pos = [0, 2, 3, 4] if var == 0 else [0, 1, 2, 4]
    A, B = nm[0], nm[3]; M, N = (nm[1], nm[2]) if var == 0 else (nm[2], nm[1])
    p = dict(zip(nm, pos)); dist = lambda a, b: abs(p[a] - p[b]) * u
    cv = Canvas(250, "線段與兩次中點")
    _seg_line(cv, [70 + 110 * t for t in pos], 130, nm)
    q = Q("在線段 %s%s 上,點 %s 是線段 %s%s 的中點,點 %s 是線段 %s%s 的中點,且 %s%s = %d 公分。" % (A, B, M, A, B, N, M if var == 0 else A, B if var == 0 else M, A, B, L))
    q.fig("seg", "線段", "segment_figure", cv)
    q.number("part_1", "(1) 線段 %s%s 的長度(公分)" % (A, N), dist(A, N))
    q.number("part_2", "(2) 線段 %s%s 的長度(公分)" % (N, B), dist(N, B))
    q.spec = {"left_to_right": nm, "positions_quarter_units": pos, "length": L, "M": M, "N": N}
    q.expl = "中點把線段平分成相等的兩段;連續取兩次中點,小段是全長的 1/4。"
    return q


def _lin(p, c): return "%dx" % p + ("" if c == 0 else (" + %d" % c if c > 0 else " - %d" % -c))


def g32(rng):
    nm = letters(rng, 4); A, M, N, B = nm
    seglen = {"AM": 2, "MB": 2, "AN": 3, "NB": 1, "MN": 1, "AB": 4}
    pairs = [("AM", "NB"), ("AN", "MN"), ("AB", "NB"), ("MB", "MN"), ("AN", "NB"), ("AM", "MN")]
    for _ in range(2000):
        s1, s2 = rng.choice(pairs); k1, k2 = seglen[s1], seglen[s2]
        x0 = rng.randint(2, 10); m = rng.randint(2, 6); p, r = rng.randint(1, 5), rng.randint(1, 5)
        c1, c2 = k1 * m - p * x0, k2 * m - r * x0
        if k2 * p - k1 * r != 0 and abs(c1) <= 30 and abs(c2) <= 30: break
    else:
        raise RuntimeError("g32")
    cv = Canvas(340, "兩次垂直平分")
    xs = {A: 70, M: 290, N: 400, B: 510}; y = 190
    cv.line((70, y), (510, y), INK, 4)
    for nme, ln in ((M, "L"), (N, "K")):
        x = xs[nme]; cv.line((x, y - 120), (x, y + 120), BLUE, 3); cv.text(x, y - 142, ln, 26, fill=BLUE, weight="bold")
        right_angle(cv, (x, y), (1, 0), (0, -1))
        cv.text(x - 24, y + 28, nme, 26, fill=BLUE, weight="bold")
    for nme in (A, B):
        cv.circle((xs[nme], y), 7); cv.text(xs[nme], y + 34, nme, 26, fill=BLUE, weight="bold")
    for xm in (345, 455):
        for dx in (-6, 6): cv.line((xm + dx, y - 11), (xm + dx, y + 11), RED, 3)
    nameof = lambda s: "".join({"A": A, "M": M, "N": N, "B": B}[c] for c in s)
    q = Q("在線段 %s%s 上,直線 L 是線段 %s%s 的垂直平分線,交 %s%s 於 %s;直線 K 是線段 %s%s 的垂直平分線,交 %s%s 於 %s。已知 %s = (%s) 公分,%s = (%s) 公分。"
          % (A, B, A, B, A, B, M, M, B, M, B, N, nameof(s1), _lin(p, c1), nameof(s2), _lin(r, c2)))
    q.fig("bis", "兩次垂直平分", "perpendicular_figure", cv)
    q.number("part_1", "(1) x 的值", x0)
    q.number("part_2", "(2) 線段 %s%s 的長度(公分)" % (A, B), 4 * m)
    q.spec = {"names": nm, "seg1": [s1, k1, [p, c1]], "seg2": [s2, k2, [r, c2]], "x": x0, "AB": 4 * m}
    q.expl = "AM = MB,MN = NB,所以 AM : MN : NB = 2 : 1 : 1,依比例列一元一次方程式求 x,再求 AB = 4NB。"
    return q


def g27(rng):
    nm = letters(rng, 4); A, B, M, P = nm
    u = vunit(rng.choice([(1, 0), (2, 1), (3, -1), (1, 1), (2, -1), (1, -1), (3, 1)])); v = (-u[1], u[0])
    Mp = (290.0, 180.0); Ap = vsub(Mp, vmul(u, 150)); Bp = vadd(Mp, vmul(u, 150))
    t = rng.choice([-1, 1]) * rng.randint(60, 100); Pp = vadd(Mp, vmul(v, t))
    cv = Canvas(360, "線段的垂直平分線")
    cv.line(Ap, Bp, INK, 4)
    e1, e2 = vadd(Mp, vmul(v, 135)), vadd(Mp, vmul(v, -135))
    cv.line(e1, e2, BLUE, 3); cv.head(e1, v, BLUE, 14); cv.head(e2, vmul(v, -1), BLUE, 14)
    top = -1 if v[1] > 0 else 1
    cv.text(*vadd(Mp, vmul(v, 160 * top)), "L", 26, fill=BLUE, weight="bold")
    right_angle(cv, Mp, u, v)
    for mid in (vadd(Ap, vmul(vsub(Mp, Ap), .5)), vadd(Mp, vmul(vsub(Bp, Mp), .5))):
        cv.line(vadd(mid, vmul(v, 10)), vadd(mid, vmul(v, -10)), RED, 3)
    for pt, s in ((Ap, A), (Bp, B)): cv.circle(pt, 6)
    cv.text(*vsub(Ap, vmul(u, 28)), A, 26, fill=BLUE, weight="bold"); cv.text(*vadd(Bp, vmul(u, 28)), B, 26, fill=BLUE, weight="bold")
    cv.circle(Mp, 6); cv.text(*vsub(vsub(Mp, vmul(u, 26)), vmul(v, 26)), M, 26, fill=BLUE, weight="bold")
    cv.circle(Pp, 6); sg = 1 if t > 0 else -1; cv.text(*vadd(Pp, vmul(v, 28 * sg)), P, 26, fill=BLUE, weight="bold")
    sts = [("點 %s 是線段 %s%s 的中點。" % (M, A, B), True), ("點 %s 是直線 %s%s 的中點。" % (M, A, B), False),
           ("點 %s 是射線 %s%s 的中點。" % (M, A, B), False), ("直線 L 上任一點到 %s、%s 兩點的距離相等,例如 %s%s = %s%s。" % (A, B, P, A, P, B), True),
           ("線段 %s%s 與線段 %s%s 的長度不相等。" % (A, M, M, B), False), ("直線 L 垂直線段 %s%s,且通過線段 %s%s 的中點。" % (A, B, A, B), True)]
    s, truth = rng.choice(sts)
    q = Q("圖中直線 L 是線段 %s%s 的垂直平分線,與 %s%s 相交於 %s,直角記號與短線記號如圖。請判斷下列敘述是否正確:%s" % (A, B, A, B, M, s))
    q.fig("bis", "垂直平分線", "perpendicular_figure", cv)
    q.yesno("part_1", "上面的敘述正確嗎?", truth, "正確", "錯誤")
    q.spec = {"A": list(Ap), "B": list(Bp), "M": list(Mp), "P": list(Pp), "statement": s, "truth": truth}
    q.expl = "中點屬於「線段」;直線、射線沒有中點。垂直平分線上的點到線段兩端等距。"
    return q


# ---------------------------------------------------------------- symmetry stars / shapes
def sym_star(rng, cx, cy, R):
    a = rng.uniform(75, 105); b1 = a * rng.uniform(.4, .6); b2 = a + (180 - a) * rng.uniform(.4, .6)
    sp = [(0, R * rng.uniform(.88, 1)), (b1, R * rng.uniform(.38, .5)), (a, R * rng.uniform(.82, 1)), (b2, R * rng.uniform(.38, .5)), (180, R * rng.uniform(.82, 1))]
    right = [(cx + r * math.sin(math.radians(t)), cy - r * math.cos(math.radians(t))) for t, r in sp]
    return right + [(2 * cx - right[i][0], right[i][1]) for i in (3, 2, 1)]


def _star_cv(pts, nm, horiz, segs=(), title="對稱圖形"):
    cx = cy = None
    cv = Canvas(430, title); c = (290, 215)
    cv.poly(pts, fill="#fff3e0")
    for a, b in segs: cv.line(pts[a], pts[b], GREEN, 3, "8,6")
    if horiz: cv.line((c[0] - 168, c[1]), (c[0] + 168, c[1]), RED, 3, "12,8")
    else: cv.line((c[0], c[1] - 168), (c[0], c[1] + 168), RED, 3, "12,8")
    for p in pts: cv.circle(p, 5)
    label_pts(cv, pts, nm, center=c)
    cv.line((18, 24), (58, 24), RED, 3, "12,8"); cv.text(68, 24, "對稱軸", 22, anchor="start")
    return cv


def _star(rng, horiz):
    pts = sym_star(rng, 290.0, 215.0, 160.0)
    if horiz: pts = [(290 + (p[1] - 215), 215 + (p[0] - 290)) for p in pts]
    return pts


def g10(rng):
    pts = _star(rng, False); nm = letters(rng, 8); N = lambda i: nm[i % 8]
    mir = lambda i: (8 - i) % 8; side = [1, 2, 3, 5, 6, 7]
    i1 = rng.choice(side); i2 = rng.choice([i for i in side if i not in (i1, mir(i1))])
    m = rng.choice(side); j = rng.randrange(8)
    ang = lambda k: "∠" + N(k - 1) + N(k) + N(k + 1); seg = lambda e: N(e) + N(e + 1)
    th = rng.randint(30, 150); ell = Fraction(rng.randint(6, 30), 2)
    others = [k for k in range(8) if k not in (m, mir(m))]; ca = [mir(m), m] + rng.sample(others, 2); rng.shuffle(ca)
    me = (7 - j) % 8; oe = [e for e in range(8) if e not in (j, me)]; ce = [me, j] + rng.sample(oe, 2); rng.shuffle(ce)
    q = Q("下圖是以虛線為對稱軸的線對稱圖形(圖形僅為示意,角度與長度以題目數字為準)。已知 %s = %d°,線段 %s = %s 公分。" % (ang(m), th, seg(j), _ns(ell)))
    q.fig("star", "對稱星形", "symmetry_figure", _star_cv(pts, nm, False))
    pc = [("pt_%s" % s, s) for s in nm]
    q.choice("part_1", "(1) 點 %s 的對稱點是" % N(i1), pc, "pt_" + N(mir(i1)))
    q.choice("part_2", "(2) 點 %s 的對稱點是" % N(i2), pc, "pt_" + N(mir(i2)))
    q.choice("part_3", "(3) %s 的對稱角是" % ang(m), [("ang_%d" % k, ang(k)) for k in ca], "ang_%d" % mir(m))
    q.number("part_4", "(4) 該對稱角的度數", th)
    q.choice("part_5", "(5) 線段 %s 的對稱線段是" % seg(j), [("seg_%d" % e, "線段 " + seg(e)) for e in ce], "seg_%d" % me)
    q.number("part_6", "(6) 該對稱線段的長度(公分)", ell)
    q.spec = {"names": nm, "points": [list(p) for p in pts], "axis": {"x": 290.0}, "mirror_index": [mir(i) for i in range(8)]}
    q.expl = "對稱軸兩側的對應點、對應角、對應線段都全等,所以角度與長度相同。"
    return q


def g11(rng):
    horiz = rng.random() < 0.5; pts = _star(rng, horiz); nm = letters(rng, 8)
    pairs = [(1, 7), (2, 6), (3, 5)]
    dec = rng.choice([(1, 5), (1, 6), (2, 5), (2, 7), (3, 6), (3, 7)])
    segs = [(a, b) for a, b in pairs] + [dec]; rng.shuffle(segs)
    segs = [(a, b) if rng.random() < .5 else (b, a) for a, b in segs]
    q = Q("下圖是以虛線為對稱軸的線對稱圖形,圖中畫出四條線段。哪一條線段「不是」被對稱軸垂直平分?")
    q.fig("star", "對稱圖形與四條線段", "symmetry_figure", _star_cv(pts, nm, horiz, segs))
    q.choice("part_1", "不被對稱軸垂直平分的線段是", [("seg_%d" % (i + 1), "線段 %s%s" % (nm[a], nm[b])) for i, (a, b) in enumerate(segs)],
             "seg_%d" % (1 + [tuple(sorted(s)) for s in segs].index(dec)))
    q.spec = {"names": nm, "points": [list(p) for p in pts], "axis": {"horizontal": horiz, "value": 215.0 if horiz else 290.0},
              "segments": {"seg_%d" % (i + 1): [nm[a], nm[b]] for i, (a, b) in enumerate(segs)}}
    q.expl = "對應點的連線會被對稱軸垂直平分;%s%s 連的不是一組對應點。" % (nm[dec[0]], nm[dec[1]])
    return q


def _poly_shape(kind, rng):
    if kind == "square": s = 100; return [(-s, -s), (s, -s), (s, s), (-s, s)]
    if kind == "parallelogram":
        w, h, sh = rng.randint(170, 210), rng.randint(90, 120), rng.choice([-1, 1]) * rng.randint(45, 75)
        return [(-w / 2 - sh / 2, h / 2), (w / 2 - sh / 2, h / 2), (w / 2 + sh / 2, -h / 2), (-w / 2 + sh / 2, -h / 2)]
    if kind == "rhombus": p, q = rng.randint(90, 130), rng.randint(50, 75); return [(-p, 0), (0, -q), (p, 0), (0, q)]
    if kind == "kite": w, t, b = rng.randint(60, 90), rng.randint(100, 125), rng.randint(45, 70); return [(0, -t), (w, 0), (0, b), (-w, 0)]
    if kind == "rectangle": w, h = rng.randint(100, 130), rng.randint(50, 80); return [(-w, -h), (w, -h), (w, h), (-w, h)]
    if kind == "trapezoid": B, T, h = rng.randint(100, 130), rng.randint(45, 75), rng.randint(70, 95); return [(-T, -h), (T, -h), (B, h), (-B, h)]
    if kind == "pentagon": return [(120 * math.cos(math.radians(-90 + 72 * k)), 120 * math.sin(math.radians(-90 + 72 * k))) for k in range(5)]
    if kind == "right_triangle": w, h = rng.randint(130, 170), rng.randint(70, 100); return [(0, 0), (w, 0), (0, -h)]
    if kind == "arrow":
        hw, sw = rng.randint(50, 70), rng.randint(16, 26); hy = -100 + rng.randint(60, 80)
        return [(0, -100), (hw, hy), (sw, hy), (sw, 100), (-sw, 100), (-sw, hy), (-hw, hy)]
    if kind in ("house_sym", "house_skew"):
        w, ye = rng.randint(60, 80), -100 + rng.randint(45, 65); ox = 0 if kind == "house_sym" else rng.choice([-1, 1]) * rng.randint(25, 45)
        return [(ox, -100), (w, ye), (w, 90), (-w, 90), (-w, ye)]
    if kind in ("cross_sym", "flag"):
        arm, bw = rng.randint(55, 70), rng.randint(16, 24); y1 = -60; y2 = y1 + rng.randint(30, 44)
        if kind == "flag": return [(-bw, -100), (bw, -100), (bw, y1), (arm + 10, y1), (arm + 10, y2), (bw, y2), (bw, 100), (-bw, 100)]
        return [(-bw, -100), (bw, -100), (bw, y1), (arm, y1), (arm, y2), (bw, y2), (bw, 100), (-bw, 100), (-bw, y2), (-arm, y2), (-arm, y1), (-bw, y1)]
    if kind == "pinwheel":
        m = rng.choice([3, 4, 5]); d = rng.choice([-1, 1]) * rng.randint(15, 22); r = rng.randint(40, 60); out = []
        for k in range(m):
            for rad, t in ((110, 360.0 * k / m), (r, 360.0 * k / m + 180.0 / m + d)):
                out.append((rad * math.sin(math.radians(t)), -rad * math.cos(math.radians(t))))
        return out
    if kind == "ell": w, h, t = rng.randint(130, 170), rng.randint(70, 100), rng.randint(30, 45); return [(0, 0), (w, 0), (w, t), (t, t), (t, h), (0, h)]
    if kind == "scalene_quad":
        return [(-90 + rng.randint(-10, 10), -60), (70, -80 + rng.randint(0, 20)), (100, 50 + rng.randint(0, 20)), (-40, 80 + rng.randint(0, 10))]
    if kind == "star8": return [(p[0] - 290, p[1] - 215) for p in sym_star(rng, 290.0, 215.0, 100.0)]
    raise ValueError(kind)


_SYM = {"square": True, "parallelogram": False, "rhombus": True, "kite": True, "rectangle": True, "trapezoid": True, "pentagon": True,
        "right_triangle": False, "arrow": True, "house_sym": True, "house_skew": False, "cross_sym": True, "flag": False, "pinwheel": False,
        "ell": False, "scalene_quad": False, "star8": True}
_ROT = {"square": [0, 45, 20], "rectangle": [0, 90], "trapezoid": [0, 90, 180], "pentagon": [0, 36, 180], "right_triangle": [0, 90, 180, 270]}


def build_shape(kind, rng):
    for _ in range(40):
        pts = _poly_shape(kind, rng); r = math.radians(rng.choice(_ROT.get(kind, [0])))
        pts = [(x * math.cos(r) - y * math.sin(r), x * math.sin(r) + y * math.cos(r)) for x, y in pts]
        pts = fit_points(pts, (60, 60, 520, 260))
        if bool(find_axes(pts)) == _SYM[kind]: return pts
    raise RuntimeError("shape " + kind)


def shape_cv(pts, k, axes=None, note=None):
    cv = Canvas(300, "圖形(%d)" % k)
    cv.poly(pts, fill=FILL); cv.text(40, 28, "(%d)" % k, 26, weight="bold")
    for ax in axes or []:
        c, d = ax["c"], ax["d"]; lo, hi = clip_param(c, d, (8, 8, 572, 292))
        cv.line(vadd(c, vmul(d, lo)), vadd(c, vmul(d, hi)), RED, 3, "12,8")
    if note: cv.text(290, 285, note, 24, fill=RED)
    return cv


def judge_q(rng, kinds, text):
    q = Q(text); sp = []
    shapes = [build_shape(k, rng) for k in kinds]
    for i, (k, pts) in enumerate(zip(kinds, shapes)):
        ax = find_axes(pts); n = i + 1
        q.fig("shape_%d" % n, "圖形(%d)" % n, "symmetry_figure", shape_cv(pts, n))
        q.yesno("part_%d" % n, "(%d) 圖形(%d) 是線對稱圖形嗎?" % (n, n), bool(ax))
        sp.append({"kind": k, "points": [list(p) for p in pts], "axis_count": len(ax)})
    for i, pts in enumerate(shapes):
        n = i + 1; ax = find_axes(pts)
        q.drawing("draw_%d" % n, "(%d) 在圖形(%d) 上畫出所有對稱軸(沒有對稱軸就不畫)" % (n + 4, n), bg="shape_%d" % n)
        q.ref("ref_%d" % n, "圖形(%d) 的對稱軸" % n, shape_cv(pts, n, ax, None if ax else "沒有對稱軸"))
    q.spec = {"shapes": sp}
    q.expl = "沿一條直線對摺,兩側能完全重合就是線對稱;此直線為對稱軸。各圖對稱軸數:%s。" % "、".join(str(s["axis_count"]) for s in sp)
    return q


def g13(rng): return judge_q(rng, ["square", "parallelogram", "rhombus", "kite"], "判斷下列四個圖形(1)~(4) 是不是線對稱圖形,並在作圖區畫出所有對稱軸。")
def g14(rng): return judge_q(rng, ["rectangle", "trapezoid", "pentagon", "right_triangle"], "判斷下列四個圖形(1)~(4) 是不是線對稱圖形,並在作圖區畫出所有對稱軸。(長方形不是正方形;直角三角形兩股不等長)")


def g33(rng):
    sy = ["arrow", "house_sym", "cross_sym", "star8", "kite"]; asy = ["house_skew", "flag", "pinwheel", "ell", "scalene_quad"]
    nt = rng.randint(1, 3); rng.shuffle(sy); rng.shuffle(asy)
    ks = sy[:nt] + asy[:4 - nt]; rng.shuffle(ks)
    return judge_q(rng, ks, "下面是四個原創小圖形(1)~(4)。請判斷各圖是不是線對稱圖形,並在作圖區畫出對稱軸(沒有就不畫)。")


def g12(rng):
    nm = letters(rng, 3); rot = rng.choice(range(0, 120, 10)); R = 140
    pts = [(290 + R * math.cos(math.radians(-90 + rot + 120 * k)), 190 + R * math.sin(math.radians(-90 + rot + 120 * k))) for k in range(3)]
    def cv_of(ax=None):
        cv = Canvas(370, "正三角形"); cv.poly(pts, fill=FILL)
        for a in ax or []:
            c, d = a["c"], a["d"]; lo, hi = clip_param(c, d, (8, 8, 572, 362)); cv.line(vadd(c, vmul(d, lo)), vadd(c, vmul(d, hi)), RED, 3, "12,8")
        label_pts(cv, pts, nm); return cv
    ax = find_axes(pts)
    q = Q("下圖是一個正三角形。請判斷它是不是線對稱圖形,並在作圖區畫出它所有的對稱軸。")
    q.fig("tri", "正三角形", "symmetry_figure", cv_of())
    q.yesno("part_1", "正三角形是線對稱圖形嗎?", True)
    q.drawing("draw_1", "畫出所有對稱軸", bg="tri")
    q.ref("ref_1", "3 條對稱軸", cv_of(ax))
    q.spec = {"points": [list(p) for p in pts], "axis_count": len(ax)}
    q.expl = "正三角形有 3 條對稱軸,每條通過一個頂點與對邊中點。"
    return q


def _circle_cv(rng, ndiam, nm, axes_on=False, title="圓"):
    cv = Canvas(380, title); c = (290, 190); r = rng.randint(100, 130)
    cv.circle(c, r, FILL, INK, 4)
    angs = rng.sample(range(0, 180, 15), ndiam)
    for a in angs:
        d = (math.cos(math.radians(a)), math.sin(math.radians(a)))
        cv.line(vsub(c, vmul(d, r)), vadd(c, vmul(d, r)), RED if axes_on else INK, 3, "12,8" if axes_on else None)
    cv.circle(c, 6); cv.text(c[0] + 22, c[1] + 24, nm, 26, fill=BLUE, weight="bold")
    return cv


def g15(rng):
    nm = letters(rng, 1)[0]
    T = ["通過圓心的任何一條直線,都是這個圓的對稱軸。", "沿著這個圓的任何一條直徑對摺,兩邊的圖形都會完全疊合。"]
    F = ["這個圓只有一條對稱軸。", "這個圓只有 2 條對稱軸。", "這個圓不是線對稱圖形。"]
    truth = rng.random() < 0.5; s = rng.choice(T if truth else F)
    q = Q("下圖是以 %s 為圓心的圓。請判斷下列敘述是否正確:%s 並在作圖區畫出這個圓的兩條不同的對稱軸。" % (nm, s))
    cv = _circle_cv(rng, 0, nm); q.fig("circle", "圓", "symmetry_figure", cv)
    q.yesno("part_1", "上面的敘述正確嗎?", truth, "正確", "錯誤")
    q.drawing("draw_1", "畫出兩條不同的對稱軸", bg="circle")
    q.ref("ref_1", "參考:通過圓心的任何直線(此處示範 3 條)", _circle_cv(rng, 3, nm, True))
    q.spec = {"statement": s, "truth": truth}
    q.expl = "圓沿任何一條通過圓心的直線對摺都會完全重合,所以有無限多條對稱軸。"
    return q


def g29(rng):
    nm = letters(rng, 1)[0]
    S = [("圓是線對稱圖形。", True), ("圓不是線對稱圖形。", False), ("圓形有對稱軸。", True), ("圓形沒有任何一條對稱軸。", False)]
    s, truth = rng.choice(S)
    q = Q("下圖是以 %s 為圓心的圓。請判斷:%s" % (nm, s))
    q.fig("circle", "圓", "symmetry_figure", _circle_cv(rng, 0, nm))
    q.yesno("part_1", "上面的敘述正確嗎?", truth, "正確", "錯誤")
    q.spec = {"statement": s, "truth": truth}
    q.expl = "圓是線對稱圖形,任何通過圓心的直線都是對稱軸。"
    return q


# ---------------------------------------------------------------- grid reflections
GC, GR, CELL, OX, OY = 13, 8, 40, 30, 40
def gmap(p): return (OX + p[0] * CELL, OY + (GR - p[1]) * CELL)


def refl_int(p, ax):
    A, B, C = ax; s = A * p[0] + B * p[1] - C; den = A * A + B * B
    return (p[0] - (2 * A * s) // den, p[1] - (2 * B * s) // den)


def make_axis(rng, kind):
    return {"v": lambda: (1, 0, rng.randint(5, 8)), "h": lambda: (0, 1, rng.randint(3, 5)),
            "d1": lambda: (-1, 1, rng.randint(-2, 2)), "d2": lambda: (1, 1, rng.randint(7, 9))}[kind]()


def grid_task(rng, kind):
    for _ in range(600):
        ax = make_axis(rng, kind); A, B, C = ax; side = rng.choice([1, -1])
        cands = []
        for x in range(1, 13):
            for y in range(1, 8):
                if side * (A * x + B * y - C) >= 0:
                    m = refl_int((x, y), ax)
                    if 1 <= m[0] <= 12 and 1 <= m[1] <= 7: cands.append((x, y))
        if len(cands) < 12: continue
        ctr = rng.choice(cands); near = [p for p in cands if max(abs(p[0] - ctr[0]), abs(p[1] - ctr[1])) <= 3]
        if len(near) < 7: continue
        hull = convex_hull(rng.sample(near, 7))
        if not 4 <= len(hull) <= 6 or area2(hull) < 12: continue
        on = [A * p[0] + B * p[1] - C == 0 for p in hull]
        if sum(on) > 1: continue
        return {"kind": kind, "axis": list(ax), "poly": [list(p) for p in hull], "mirror": [list(refl_int(p, ax)) for p in hull]}
    raise RuntimeError("grid_task")


def grid_cv(t, names, ref=False, title="方格紙與對稱軸"):
    cv = Canvas(380, title)
    for i in range(GC + 1): cv.line(gmap((i, 0)), gmap((i, GR)), GRID, 1.5)
    for j in range(GR + 1): cv.line(gmap((0, j)), gmap((GC, j)), GRID, 1.5)
    A, B, C = t["axis"]; d = (-B, A); p0 = (C / float(A), 0.0) if A else (0.0, C / float(B))
    s0 = gmap(p0); ds = vunit((d[0], -d[1])); lo, hi = clip_param(s0, ds, (OX, OY, OX + GC * CELL, OY + GR * CELL))
    cv.line(vadd(s0, vmul(ds, lo)), vadd(s0, vmul(ds, hi)), RED, 4, "12,8")
    cv.line((30, 18), (70, 18), RED, 4, "12,8"); cv.text(80, 18, "對稱軸", 22, anchor="start")
    sp = [gmap(p) for p in t["poly"]]
    if ref:
        sm = [gmap(p) for p in t["mirror"]]
        cv.poly(sm, "#ffcdd2", RED, 3)
        for a, b in zip(sp, sm): cv.line(a, b, GREEN, 2, "5,5")
        c=centroid(sm)
        for a,b,n in zip(sp,sm,names):
            if vlen(vsub(a,b))>1e-8:
                d=vunit(vsub(b,c));cv.text(b[0]+d[0]*26,b[1]+d[1]*26,n+"′",26,fill=RED,weight="bold")
    cv.poly(sp, "#bbdefb", BLUE, 3); label_pts(cv, sp, names, dist=26)
    return cv


def grid_q(rng, kinds, text, label_fmt):
    q = Q(text); tasks = []
    for i, k in enumerate(kinds):
        t = grid_task(rng, k); nm = letters(rng, len(t["poly"])); n = i + 1; t["names"] = nm; tasks.append(t)
        q.fig("grid_%d" % n, "方格圖(%d)" % n, "reflection_grid", grid_cv(t, nm))
        q.drawing("draw_%d" % n, label_fmt % n, bg="grid_%d" % n)
        q.ref("ref_%d" % n, "參考圖(%d):鏡射圖形" % n, grid_cv(t, nm, True, "參考作圖"))
    q.spec = {"tasks": tasks}
    q.expl = "每個頂點到對稱軸的垂直距離與其對應點相同,且連線垂直於對稱軸,依序連接對應點即得對稱圖形。"
    return q


def g16(rng): return grid_q(rng, ["v"], "方格紙上有一條鉛直的對稱軸(紅色虛線)與一個多邊形。請在作圖區畫出此多邊形對稱軸另一側的對稱圖形。", "畫出多邊形的鏡射圖形(圖 %d)")
def g17(rng): return grid_q(rng, ["v", "h"], "兩張方格紙各有一條對稱軸(一條鉛直、一條水平)與一個多邊形。請在各自獨立的作圖區畫出鏡射圖形。", "畫出多邊形的鏡射圖形(圖 %d)")
def g18(rng): return grid_q(rng, [rng.choice(["d1", "d2"])], "方格紙上有一條斜向的對稱軸(沿格點對角線,紅色虛線)與一個多邊形。請在作圖區畫出對稱圖形。", "畫出多邊形的鏡射圖形(圖 %d)")
def g19(rng):
    k = ["d1", "d2"]; rng.shuffle(k)
    return grid_q(rng, k, "兩張方格紙各有一條斜向的對稱軸與一個多邊形(兩條斜線方向不同)。請在各自獨立的作圖區畫出鏡射圖形。", "畫出多邊形的鏡射圖形(圖 %d)")
def g34(rng): return grid_q(rng, [rng.choice(["v", "h"]), rng.choice(["d1", "d2"])], "下面兩張方格紙各有一條對稱軸(第一張為鉛直或水平,第二張為斜向)與半個圖形。請各自補畫,使整個圖形成為以該軸對稱的圖形。", "補畫成對稱圖形(圖 %d)")


# ---------------------------------------------------------------- folding
def mid_group(n): return [lambda p: p, lambda p: (n - p[0], p[1]), lambda p: (p[0], n - p[1]), lambda p: (n - p[0], n - p[1])]


def paper_cv(n, first_vertical, title="方形紙與摺線", diag=False, holes=None, circles=None, folds=True):
    S = 320.0; c = S / n; ox = (580 - S) / 2; oy = 62.0; cv = Canvas(420, title)
    cv.poly([(ox, oy), (ox + S, oy), (ox + S, oy + S), (ox, oy + S)], PAPER, INK, 4)
    for i in range(1, n):
        cv.line((ox + i * c, oy), (ox + i * c, oy + S), GRID, 1); cv.line((ox, oy + i * c), (ox + S, oy + i * c), GRID, 1)
    mp = lambda p: (ox + p[0] * c, oy + (n - p[1]) * c)
    for h in holes or []: cv.poly([mp(p) for p in h], "#ffffff", RED, 3)
    for p in circles or []: cv.circle(mp(p), 0.32 * c, "#ffffff", RED, 3)
    if folds:
        if diag:
            cv.line((ox, oy + S), (ox + S, oy), RED, 3, "10,7"); cv.line((ox, oy), (ox + S, oy + S), RED, 3, "10,7")
            cv.text(ox + S + 12, oy - 22, "摺線1", 24, fill=RED); cv.text(ox - 40, oy - 22, "摺線2", 24, fill=RED)
        else:
            cv.line((ox + S / 2, oy - 6), (ox + S / 2, oy + S + 6), RED, 3, "10,7"); cv.line((ox - 6, oy + S / 2), (ox + S + 6, oy + S / 2), RED, 3, "10,7")
            cv.text(ox + S / 2, oy - 26, "摺線1" if first_vertical else "摺線2", 24, fill=RED)
            cv.text(ox + S + 36, oy + S / 2, "摺線2" if first_vertical else "摺線1", 24, fill=RED)
    return cv


def folded_cv(h, tri=None, hole=None, title="摺好後的紙"):
    F = 280.0; c = F / h; ox, oy = 150.0, 70.0; cv = Canvas(380, title)
    cv.poly([(ox, oy), (ox + F, oy), (ox + F, oy + F), (ox, oy + F)], PAPER, INK, 2)
    for i in range(1, h):
        cv.line((ox + i * c, oy), (ox + i * c, oy + F), GRID, 1); cv.line((ox, oy + i * c), (ox + F, oy + i * c), GRID, 1)
    cv.line((ox, oy), (ox + F, oy), BLUE, 8); cv.line((ox + F, oy), (ox + F, oy + F), BLUE, 8)
    cv.text(ox + F / 2, 36, "摺邊", 24, fill=BLUE); cv.text(ox + F + 14, oy + F / 2, "摺邊", 24, anchor="start", fill=BLUE)
    mp = lambda p: (ox + p[0] * c, oy + (h - p[1]) * c)
    if tri: cv.poly([mp(p) for p in tri], "#ef9a9a", RED, 3, "7,5", opacity=0.8)
    if hole: cv.circle(mp(hole), 0.32 * c, "#ffffff", RED, 3)
    return cv


def _fold_text(first_vertical):
    a, b = ("沿摺線1(鉛直虛線)把右半邊摺向左半邊", "再沿摺線2(水平虛線)把上半邊摺向下半邊") if first_vertical else ("沿摺線1(水平虛線)把上半邊摺向下半邊", "再沿摺線2(鉛直虛線)把右半邊摺向左半邊")
    return a + "," + b + "。摺好後是一個小正方形,右邊與上邊是摺邊"


def g20(rng):
    n = rng.choice([6, 8, 10]); h = n // 2; fv = rng.random() < .5
    for _ in range(800):
        T = [(rng.randint(0, h), rng.randint(0, h)) for _ in range(3)]
        a2 = abs(cross(vsub(T[1], T[0]), vsub(T[2], T[0])))
        if len(set(T)) == 3 and 4 <= a2 <= h * h - 2: break
    else:
        T = [(0, 0), (2, 0), (0, 2)]
    imgs = [[g(p) for p in T] for g in mid_group(n)]
    q = Q("一張 %d×%d 的方形紙(每格 1 公分)%s。接著沿著摺好後的紙上標出的三角形(紅色區域)剪下並取走。請在作圖區畫出攤開後,紙上被剪掉的所有區域。" % (n, n, _fold_text(fv)))
    q.fig("paper", "方形紙與兩條摺線", "fold_figure", paper_cv(n, fv))
    q.fig("folded", "摺好後與剪下的三角形", "fold_figure", folded_cv(h, tri=T))
    q.drawing("draw_1", "畫出攤開後被剪掉的所有區域", bg="paper")
    q.ref("ref_1", "參考圖:攤開後共剪掉 4 個全等三角形", paper_cv(n, fv, "攤開後", holes=imgs))
    q.spec = {"n": n, "first_vertical": fv, "triangle": [list(p) for p in T], "images": [[list(p) for p in im] for im in imgs]}
    q.expl = "每次攤開都是對摺線作鏡射,所以剪掉的三角形被鏡射成 4 個。"
    return q


_CORN = [("origin", (0, 0), (1, 1)), ("edge_x", (1, 0), (-1, 1)), ("edge_y", (0, 1), (1, -1)), ("center", (1, 1), (-1, -1))]


def _fold_options(rng, hole):
    n = rng.choice([8, 10]); h = n // 2; fv = rng.random() < .5; G = mid_group(n)
    for _ in range(300):
        a, b = rng.randint(1, h - 1), rng.randint(1, h - 1)
        if a == b: continue
        opts = []
        for nmz, cc, sg in _CORN:
            cx, cy = cc[0] * h, cc[1] * h
            base = (cx + sg[0] * a, cy + sg[1] * b) if hole else [(cx, cy), (cx + sg[0] * a, cy), (cx, cy + sg[1] * b)]
            sh = [tuple(g(base)) for g in G] if hole else [tuple(sorted(g(p) for p in base)) for g in G]
            opts.append((nmz, base, sh))
        keys = [frozenset(o[2]) for o in opts]
        if len(set(keys)) == 4: return n, h, fv, a, b, opts
    raise RuntimeError("fold options")


def _options_cv(items, n, hole):
    cv = Canvas(600, "四個選項"); S = 220.0; c = S / n
    for i, sh in enumerate(items):
        ox, oy = (i % 2) * 290 + 35, (i // 2) * 300 + 56
        cv.poly([(ox, oy), (ox + S, oy), (ox + S, oy + S), (ox, oy + S)], PAPER, INK, 3)
        mp = lambda p: (ox + p[0] * c, oy + (n - p[1]) * c)
        for s in sh:
            if hole: cv.circle(mp(s), 0.32 * c * 1.4, "#ffffff", RED, 3)
            else: cv.poly([mp(p) for p in s], "#ffffff", RED, 3)
        cv.text(ox + S / 2, oy - 26, "(%s)" % _lbl(i), 28, weight="bold")
    return cv


def g21(rng): return _fold_choice(rng, False)
def g35(rng): return _fold_choice(rng, True)


def _fold_choice(rng, hole):
    n, h, fv, a, b, opts = _fold_options(rng, hole)
    ci = rng.randrange(4); order = list(range(4)); rng.shuffle(order)
    cn, cc, sg = _CORN[ci]; base = opts[ci][1]
    q = Q("一張正方形紙(%d×%d 公分)%s。%s請選出攤開後的圖形。" % (n, n, _fold_text(fv), "在標示的圓點處打一個洞。" if hole else "沿紅色三角形剪下並取走。"))
    q.fig("paper", "方形紙與兩條摺線", "fold_figure", paper_cv(n, fv))
    q.fig("folded", "摺好後", "fold_figure", folded_cv(h, tri=None if hole else base, hole=base if hole else None))
    q.fig("options", "四個攤開後的選項", "option_diagram", _options_cv([opts[o][2] for o in order], n, hole))
    q.choice("part_1", "攤開後的圖形是", [("opt_%d" % (i + 1), "(%s)" % _lbl(i)) for i in range(4)], "opt_%d" % (order.index(ci) + 1))
    q.spec = {"n": n, "h": h, "a": a, "b": b, "hole": hole, "base": [list(p) if not hole else base for p in (base if not hole else [base])] if not hole else [list(base)],
              "correct_corner": cn, "options": {"opt_%d" % (i + 1): {"corner": _CORN[o][0], "shapes": [list(map(list, s)) if not hole else list(s) for s in opts[o][2]]} for i, o in enumerate(order)}}
    q.expl = "把%s依兩條摺線鏡射成 4 份即得攤開圖;其他選項對應的是別的角落。" % ("洞" if hole else "剪掉的三角形")
    return q


def classify_quad(pts):
    u = []
    for p in pts:
        if not any(vlen(vsub(p, x)) < 1e-6 for x in u): u.append(p)
    if len(u) != 4: return "other"
    c = centroid(u); u.sort(key=lambda p: math.atan2(p[1] - c[1], p[0] - c[0]))
    s = [vlen(vsub(u[(i + 1) % 4], u[i])) for i in range(4)]; d = [vlen(vsub(u[0], u[2])), vlen(vsub(u[1], u[3]))]
    eq = lambda x, y: abs(x - y) < 1e-6
    if all(eq(s[0], x) for x in s): return "square" if eq(d[0], d[1]) else "rhombus"
    if eq(s[0], s[2]) and eq(s[1], s[3]) and eq(d[0], d[1]): return "rectangle"
    return "other"


def g37(rng):
    n = rng.choice([8, 10]); h = n // 2; r2 = math.sqrt(2); target = rng.choice(["square", "rhombus"])
    names = {"square": "正方形", "rhombus": "不是正方形的菱形"}
    q = Q("同樣的 %d×%d 公分方形紙,用兩種不同的摺法:方法一是沿兩條中線各摺一次(右摺向左、上摺向下);方法二是沿兩條對角線各摺一次。摺好後都在摺邊交會的紙中心點 C 處剪下一個三角形(頂點在 C,兩邊沿著兩條摺邊)。目標:攤開後紙中央的孔是%s。" % (n, n, names[target]))
    res = []; info = []
    for m in (1, 2):
        sq = rng.choice(["square", "rhombus"]); hi = h - 1 if m == 1 else int(h * 1.4) - 1; lo = 2
        a = rng.randint(lo, hi)
        b = a if sq == "square" else rng.choice([x for x in range(lo, hi + 1) if x != a])
        C = (h, h)
        if m == 1:
            T = [C, (h - a, h), (h, h - b)]; G = mid_group(n)
        else:
            T = [C, (h - a / r2, h - a / r2), (h - b / r2, h + b / r2)]
            G = [lambda p: p, lambda p: (p[1], p[0]), lambda p: (n - p[1], n - p[0]), lambda p: (n - p[0], n - p[1])]
        imgs = [[g(p) for p in T] for g in G]
        shape = classify_quad([p for im in imgs for p in im if vlen(vsub(p, C)) > 1e-6])
        res.append(shape == target); info.append({"method": m, "a": a, "b": b, "shape": shape, "triangle": [list(p) for p in T], "images": [[list(p) for p in im] for im in imgs]})
        pc = paper_cv(n, True, "方法%s:摺線" % ("一" if m == 1 else "二"), diag=(m == 2))
        q.fig("paper_%d" % m, "方法%s的摺線" % ("一" if m == 1 else "二"), "fold_figure", pc)
        q.fig("cut_%d" % m, "方法%s:剪下的位置" % ("一" if m == 1 else "二"), "fold_figure", _cut_cv(m, n, h, T))
        q.ref("ref_%d" % m, "方法%s攤開後的孔" % ("一" if m == 1 else "二"), paper_cv(n, True, "攤開後", diag=(m == 2), holes=imgs))
    q.text += "方法一:沿上邊量 %d 公分、沿右邊量 %d 公分剪線;方法二:沿兩條摺邊(下方那條量 %d 公分、上方那條量 %d 公分)剪線。" % (info[0]["a"], info[0]["b"], info[1]["a"], info[1]["b"])
    for m in (1, 2):
        q.yesno("part_%d" % m, "(%d) 方法%s攤開後,中央的孔是%s嗎?" % (m, "一" if m == 1 else "二", names[target]), res[m - 1])
    for m in (1, 2):
        q.drawing("draw_%d" % m, "(%d) 畫出方法%s攤開後中央孔的形狀" % (m + 2, "一" if m == 1 else "二"), bg="paper_%d" % m)
    q.spec = {"n": n, "target": target, "methods": info}
    q.expl = "孔是剪下的三角形經兩次鏡射形成的菱形,兩條對角線長分別是兩邊量取長度的 2 倍;兩邊量取長度相等時才是正方形。"
    return q


def _cut_cv(m, n, h, T):
    cv = Canvas(380, "摺好後與剪線")
    if m == 1: return folded_cv(h, tri=T)
    k = 300.0 / n; ox = (580 - h * k) / 2; mp = lambda p: (ox + p[0] * k, 40 + (n - p[1]) * k)
    tri = [mp((0, 0)), mp((0, n)), mp((h, h))]
    cv.poly(tri, PAPER, INK, 2); cv.line(tri[0], tri[2], BLUE, 8); cv.line(tri[1], tri[2], BLUE, 8)
    cv.poly([mp(p) for p in T], "#ef9a9a", RED, 3, "7,5", opacity=0.8)
    cv.text(ox + h * k + 44, 190, "摺邊", 24, anchor="start", fill=BLUE)
    return cv


# ---------------------------------------------------------------- 3D views
def views(hm):
    F = [max(hm[y][x] for y in range(3)) for x in range(3)]; R = [max(hm[y][x] for x in range(3)) for y in range(3)]
    side = lambda cols: tuple(tuple(1 if cols[c] >= 3 - r else 0 for c in range(3)) for r in range(3))
    return {"front": side(F), "back": side(F[::-1]), "right": side(R), "left": side(R[::-1]),
            "top": tuple(tuple(1 if hm[2 - r][c] > 0 else 0 for c in range(3)) for r in range(3))}


def rand_hm(rng, lo, hi, extra=None):
    for _ in range(6000):
        hm = [[rng.choice([0, 1, 1, 2, 2, 3]) for _ in range(3)] for _ in range(3)]
        t = sum(map(sum, hm))
        if lo <= t <= hi and max(map(max, hm)) == 3 and min(map(min, hm)) == 0 and (extra is None or extra(hm)): return hm
    raise RuntimeError("hm")


def iso_cv(hm, title="積木立體圖"):
    s = 38.0; P = lambda x, y, z: ((x + y) * 0.8660254 * s, (x - y) * 0.5 * s - z * s)
    items = []; cubes = [(x, y, z) for y in range(3) for x in range(3) for z in range(hm[y][x])]
    cubes.sort(key=lambda c: c[0] - c[1] + c[2])
    fl = [P(0, 0, 0), P(3, 0, 0), P(3, 3, 0), P(0, 3, 0)]
    tail, head = P(1.5, -2.2, 0), P(1.5, -0.45, 0)
    allp = list(fl) + [tail, head, (tail[0] - 80, tail[1])] + [P(x, y, z + 1) for x, y, z in cubes] + [P(x + 1, y + 1, z) for x, y, z in cubes]
    ox = 290 - (max(p[0] for p in allp) + min(p[0] for p in allp)) / 2; oy = 190 - (max(p[1] for p in allp) + min(p[1] for p in allp)) / 2
    T = lambda p: (p[0] + ox, p[1] + oy)
    cv = Canvas(380, title)
    cv.poly([T(p) for p in fl], "#eeeeee", "#9e9e9e", 2)
    for i in (1, 2):
        cv.line(T(P(i, 0, 0)), T(P(i, 3, 0)), "#bdbdbd", 1.5); cv.line(T(P(0, i, 0)), T(P(3, i, 0)), "#bdbdbd", 1.5)
    for x, y, z in cubes:
        faces = [([(x, y, z + 1), (x + 1, y, z + 1), (x + 1, y + 1, z + 1), (x, y + 1, z + 1)], "#fff3b0"),
                 ([(x, y, z), (x + 1, y, z), (x + 1, y, z + 1), (x, y, z + 1)], "#b3e5fc"),
                 ([(x + 1, y, z), (x + 1, y + 1, z), (x + 1, y + 1, z + 1), (x + 1, y, z + 1)], "#81d4fa")]
        for f, col in faces: cv.poly([T(P(*v)) for v in f], col, INK, 2)
    cv.arrow(T(tail), T(head), RED, 5); cv.text(T(tail)[0] - 44, T(tail)[1] + 4, "正面", 26, fill=RED, weight="bold")
    return cv


def hm_table(hm):
    return {"id": "height_table", "title": "積木高度表(數字是該位置堆疊的方塊數)", "header": ["", "左", "中", "右"],
            "rows": [["後排"] + hm[2], ["中排"] + hm[1], ["前排"] + hm[0]], "note": "左、右以由正面(紅色箭頭尾端)看向積木時為準。"}


def draw_img(cv, ox, oy, c, img, fill="#90caf9"):
    for r in range(3):
        for k in range(3):
            cv.poly([(ox + k * c, oy + r * c), (ox + (k + 1) * c, oy + r * c), (ox + (k + 1) * c, oy + (r + 1) * c), (ox + k * c, oy + (r + 1) * c)],
                    fill if (img and img[r][k]) else "#ffffff", INK, 2)


def view_cv(title, img, orient=False):
    cv = Canvas(340, title); cv.text(290, 26, title, 26, weight="bold"); draw_img(cv, 185, 76, 70, img)
    if orient: cv.text(290, 60, "後", 24, fill=RED); cv.text(290, 316, "前", 24, fill=RED)
    return cv


def _solid_q(rng, text, lo, hi, extra=None):
    hm = rand_hm(rng, lo, hi, extra); q = Q(text)
    q.fig("solid", "積木立體圖", "isometric_solid", iso_cv(hm)); q.tables.append(hm_table(hm)); return hm, q


_TNAME = [("front", "前視圖", False), ("right", "右視圖", False), ("top", "上視圖", True)]


def g22(rng): return _draw3(rng, 8, 12)
def g23(rng): return _draw3(rng, 11, 16, lambda hm: len(set(views(hm)[k] for k in ("front", "right", "left"))) == 3)


def _draw3(rng, lo, hi, extra=None):
    hm, q = _solid_q(rng, "下面是用相同大小的正方體積木堆成的立體(紅色箭頭尾端是正面)。請在三個獨立的 3×3 方格作圖區分別畫出前視圖(由正面看)、右視圖(站在正面的右手邊看)、上視圖(由正上方往下看,圖的下方是正面)。", lo, hi,
                     lambda m: views(m)["front"] != views(m)["right"] and (extra is None or extra(m)))
    V = views(hm)
    for i, (k, nm, o) in enumerate(_TNAME):
        q.drawing("draw_%d" % (i + 1), "(%d) 畫出%s" % (i + 1, nm), blank=view_cv(nm, None, o).render())
        q.ref("ref_%d" % (i + 1), "參考:" + nm, view_cv(nm, V[k], o))
    q.spec = {"heights_front_to_back": hm, "views": {k: [list(r) for r in V[k]] for k in V}}
    q.expl = "前視圖看每一欄的最高層;右視圖看每一排(由前到後)的最高層;上視圖看哪些位置有積木。"
    return q


_DIRS = {"front": "前方(正面)", "back": "後方", "left": "左側", "right": "右側", "top": "正上方"}
_DTEXT = "方向規定:紅色箭頭尾端是前方;左、右以由正面看向積木時的左手邊、右手邊為準;上視圖的下方朝向正面。"


def _dir_q(rng, lo, hi, allowed):
    def ok(hm):
        V = views(hm); u = [d for d in allowed if sum(1 for e in V if V[e] == V[d]) == 1]; return len(u) >= 2
    hm, q = _solid_q(rng, "下圖是用相同大小的正方體積木堆成的立體,以及從兩個不同方向看到的視圖(一)、(二)。" + _DTEXT, lo, hi, ok)
    V = views(hm); u = [d for d in allowed if sum(1 for e in V if V[e] == V[d]) == 1]; pick = rng.sample(u, 2)
    for i, d in enumerate(pick):
        q.fig("view_%d" % (i + 1), "視圖(%s)" % "一二"[i], "projection_view", view_cv("視圖(%s)" % "一二"[i], V[d]))
        q.choice("part_%d" % (i + 1), "(%d) 視圖(%s)是從哪個方向看到的?" % (i + 1, "一二"[i]), [(k, _DIRS[k]) for k in _DIRS], d)
    q.spec = {"heights_front_to_back": hm, "views": {k: [list(r) for r in V[k]] for k in V}, "shown": pick}
    q.expl = "逐一算出前、後、左、右、上五個方向的視圖,只有一個方向與所給視圖相同。"
    return q


def g24(rng): return _dir_q(rng, 7, 11, ["front", "right", "top", "left"])
def g25(rng): return _dir_q(rng, 10, 15, list(_DIRS))


def _flip(im): return [tuple(reversed(r)) for r in im]


def _cands(rng, correct, pool):
    un = []
    for im in pool:
        im = tuple(map(tuple, im))
        if im != correct and im not in un: un.append(im)
    if len(un) < 3: return None
    o = [correct] + rng.sample(un, 3); rng.shuffle(o); return o


def _opt_panels(opts, title):
    cv = Canvas(580, title)
    for i, im in enumerate(opts):
        ox, oy = (i % 2) * 290 + 61, (i // 2) * 290 + 60
        draw_img(cv, ox, oy, 56, im); cv.text(ox + 84, oy - 28, "(%s)" % _lbl(i), 28, weight="bold")
    return cv


def g36(rng):
    for _ in range(300):
        hm = rand_hm(rng, 8, 15); V = views(hm)
        ro = lambda im: tuple(reversed(im))
        tp = _cands(rng, V["top"], [V["front"], V["back"], V["left"], V["right"], tuple(_flip(V["top"])), ro(V["top"]), ro(tuple(_flip(V["top"])))])
        lf = _cands(rng, V["left"], [V["front"], V["back"], V["right"], V["top"], ro(V["left"]), ro(tuple(_flip(V["left"])))])
        if tp and lf: break
    else:
        raise RuntimeError("g36")
    q = Q("下圖是用相同大小的正方體積木堆成的立體。" + _DTEXT + "請選出它的上視圖與左視圖。")
    q.fig("solid", "積木立體圖", "isometric_solid", iso_cv(hm)); q.tables.append(hm_table(hm))
    q.fig("top_opts", "上視圖的四個選項", "option_diagram", _opt_panels(tp, "上視圖選項"))
    q.fig("left_opts", "左視圖的四個選項", "option_diagram", _opt_panels(lf, "左視圖選項"))
    mk = lambda opts: [("opt_%d" % (i + 1), "(%s)" % _lbl(i)) for i in range(4)]
    q.choice("part_1", "(1) 上視圖是", mk(tp), "opt_%d" % (tp.index(V["top"]) + 1))
    q.choice("part_2", "(2) 左視圖是", mk(lf), "opt_%d" % (lf.index(V["left"]) + 1))
    q.spec = {"heights_front_to_back": hm, "views": {k: [list(r) for r in V[k]] for k in V},
              "candidates": {"part_1": {"opt_%d" % (i + 1): [list(r) for r in im] for i, im in enumerate(tp)}, "part_2": {"opt_%d" % (i + 1): [list(r) for r in im] for i, im in enumerate(lf)}}}
    q.expl = "上視圖看有積木的位置;左視圖是站在左手邊,看到每一排由後到前的最高層。"
    return q


_GEN = {3: g03, 4: g04, 5: g05, 6: g06, 7: g07, 8: g08, 9: g09, 10: g10, 11: g11, 12: g12, 13: g13, 14: g14, 15: g15, 16: g16, 17: g17,
        18: g18, 19: g19, 20: g20, 21: g21, 22: g22, 23: g23, 24: g24, 25: g25, 26: g26, 27: g27, 28: g28, 29: g29, 30: g30, 31: g31,
        32: g32, 33: g33, 34: g34, 35: g35, 36: g36, 37: g37}


def generate(order_or_operation, seed):
    op = _resolve_op(order_or_operation); seed = int(seed)
    rng = random.Random(op["order"] * 1000003 + seed * 9176 + 12345)
    return _GEN[op["order"]](rng).payload(op, seed)


# ---------------------------------------------------------------- grading / student view
_NUM = re.compile(r"^[+-]?(\d+(\.\d+)?|\.\d+)$"); _FR = re.compile(r"^([+-]?\d+)/(\d+)$")


def parse_number(v):
    if isinstance(v, bool): return None
    if isinstance(v, int): return Fraction(v)
    if isinstance(v, float): return Fraction(repr(v)) if math.isfinite(v) else None
    if isinstance(v, Fraction): return v
    if isinstance(v, str):
        s = v.strip().replace("−", "-").replace(" ", "")
        m = _FR.match(s)
        if m: return Fraction(int(m.group(1)), int(m.group(2))) if int(m.group(2)) else None
        if _NUM.match(s): return Fraction(s)
    return None


def _chk(c, ans):
    k, e = c["checker"], c["expected"]
    if k == "exact_number":
        v = parse_number(ans); return v is not None and v == Fraction(e)
    if k == "single_choice_id": return isinstance(ans, str) and ans == e
    if k == "choice_set_exact":
        return isinstance(ans, (list, tuple, set)) and all(isinstance(a, str) for a in ans) and len(set(ans)) == len(list(ans)) and sorted(ans) == sorted(e)
    return False


def reference_grade(payload, answers):
    answers = answers if isinstance(answers, dict) else {}
    res = {}; got = tot = 0
    for c in payload["answer_contract"]["parts"]:
        if c["checker"] == "reference_only_not_graded":
            res[c["id"]] = {"graded": False, "correct": None, "status": "reference_only_not_graded"}; continue
        tot += 1; ok = _chk(c, answers.get(c["id"])); got += ok
        res[c["id"]] = {"graded": True, "correct": ok, "expected": c["expected"]}
    return {"graded": tot > 0, "earned": got, "total": tot, "score": (float(got) / tot) if tot else None,
            "all_correct": (got == tot) if tot else None, "partial": 0 < got < tot, "parts": res,
            "reference_drawings": copy.deepcopy(payload.get("reference_drawings", [])), "reference_explanation": payload.get("reference_explanation", "")}


def student_view(payload):
    v = copy.deepcopy(payload)
    for k in ("reference_drawings", "reference_explanation", "geometry_spec"): v.pop(k, None)
    v["answer_contract"] = {"checker": "multi_part_answer_checker",
                            "parts": [{"id": c["id"], "required_form": c["required_form"]} for c in payload["answer_contract"]["parts"]]}
    return v


# MathB host adapter: only original, deterministic generator outputs enter student payloads.
from random import SystemRandom
from xml.etree import ElementTree as ET
from core.junior_generated_visual import data_url as _svg_data
from core.junior_kangxuan_1down_ch4_host import resolve_catalog as _resolve_host_catalog
_raw_generate=generate
SCOPE=("junior_high","數學1下","6 生活中的幾何","6-1 垂直、線對稱與三視圖")
DOMAIN_KEY="junior_high.kangxuan_1down_61_geometry"
def operation_id(n):return f"junior_kx_1down_61_src{int(n):02d}"
FORMAL={operation_id(m["order"]):dict(m,operation=operation_id(m["order"]),domain_operation=operation_id(m["order"])) for m in _RAW_FORMAL}
OPERATIONS={k:m["order"] for k,m in FORMAL.items()}
SKILLS=tuple(sorted(set(m["skill_id"] for m in FORMAL.values())))
PURE=frozenset(n for n in OPERATIONS.values() if FORMAL[operation_id(n)]["grading_proposal"]=="reference_only")
MIXED=frozenset(n for n in OPERATIONS.values() if FORMAL[operation_id(n)]["grading_proposal"]=="mixed_objective_reference")
def anchor(n):return FORMAL[operation_id(n)]["source_anchor_id"]
def skill_for(n):return FORMAL[operation_id(n)]["skill_id"]
_NS="{http://www.w3.org/2000/svg}"
def _panel(fig,caption):
    r=ET.fromstring(fig["svg"]);_,_,w,h=map(float,r.get("viewBox").split())
    # Short actual figure title, aligned above panel. Longer instructions remain in the stem.
    out=ET.Element(_NS+"svg",{"viewBox":f"0 0 {w:g} {h+42:g}","width":f"{w:g}","height":f"{h+42:g}"})
    ET.SubElement(out,_NS+"rect",{"width":f"{w:g}","height":f"{h+42:g}","fill":"#fff"})
    title=ET.SubElement(out,_NS+"text",{"x":str(w/2),"y":"28","font-size":"24","text-anchor":"middle","font-weight":"bold","fill":"#253247"});title.text=caption[:32]
    r.set("x","0");r.set("y","42");out.append(r)
    return dict(svg=ET.tostring(out,encoding="unicode")),h+42

def generate(order_or_operation,seed):
    n=OPERATIONS[order_or_operation] if order_or_operation in OPERATIONS else int(order_or_operation);m=FORMAL[operation_id(n)]
    raw=_raw_generate(n,seed);raw_parts=raw["parts"];c=raw["answer_contract"]
    pmap={x["id"]:x for x in raw_parts};answers={};parts=[];drawing=[p for p in raw_parts if not p["graded"]]
    for g in c["parts"]:
        x=pmap[g["id"]];k=x["id"]
        if not x["graded"]:continue
        p=dict(key=k,label=x["label"],answer_order=len(parts),answer_type="short_answer",input_type="text")
        if g["checker"]=="exact_number":p.update(checker="rational_checker",equivalence_type="rational_equivalent");answers[k]=g["expected"]
        elif g["checker"] in ("single_choice_id","choice_set_exact"):
            labels={v["id"]:chr(65+i) for i,v in enumerate(x["choices"])}
            p.update(checker="choice_label_checker",equivalence_type="choice_label",required_form="junior_option_label",input_type="select",
                     choices=[dict(label=labels[v["id"]],value=labels[v["id"]],text=v["label"]) for v in x["choices"]])
            if g["checker"]=="choice_set_exact":
                p.update(input_type="multi_select",required_form="junior_option_label_set");answers[k]=",".join(sorted(labels[v] for v in g["expected"]))
            else:answers[k]=labels[g["expected"]]
        else:raise ValueError("unmapped geometry contract")
        parts.append(p)
    q=dict(question_text=raw["question_text"],component_id=m["source_anchor_id"],source_anchor_id=m["source_anchor_id"],problem_type_id=m["operation"],source_kind=m["stage"],variation_available=True,handwriting_allowed=True)
    # Keep the actual student instructions for each independent drawing. Combined scratchpad panels
    # repeat a shared given background as needed; no hidden reference answer reaches the stem.
    figures=raw["figures"];lookup={f["id"]:f for f in figures};used={p["canvas"].get("background_figure_id") for p in drawing}
    panel_specs=[(f,f["title"]) for f in figures if f["id"] not in used]
    for i,p in enumerate(drawing,1):
        cc=p["canvas"];bg=lookup[cc["background_figure_id"]] if cc.get("background_figure_id") else {"svg":cc["svg"]}
        panel_specs.append((bg,f"作圖區 {i}"))
    if drawing:
        draw_instruction=[re.sub(r"^\(\d+\)\s*","",p["label"]) for p in drawing]
        q["question_text"]+="\n"+"\n".join(f"作圖區{i}：{label}" for i,label in enumerate(draw_instruction,1))
        if parts:q["question_text"]+="\n作圖或文字理由請在下方計算紙完成；自動評分只檢查填答欄。"
    panels=[];total_h=0
    for f,caption in panel_specs:
        panel,h=_panel(f,caption);panels.append(panel);total_h+=h
    if panels:
        q["image_base64"]=_svg_data(panels);q["visual_spec"]={"kind":"image","placement":"stem_with_handwriting" if drawing else "stem","handwriting_allowed":True,"junior_geometry_ratio":total_h/580}
    if raw["tables"]:
        width=max(len(t["header"]) for t in raw["tables"]);rows=[]
        for t in raw["tables"]:
            rows.append([t["title"]]+[""]*(width-1));rows.extend([list(r)+[""]*(width-len(r)) for r in [t["header"]]+t["rows"]])
            if t.get("note"):q["question_text"]+="\n"+t["note"]
        q["table_data"]=dict(type="table",interaction_mode="readonly",rows=rows)
    q["reference_solution"]=[raw["reference_explanation"]]
    if raw["reference_drawings"]:
        q["reference_image"]=_svg_data([_panel(f,f"參考圖 {i+1}")[0] for i,f in enumerate(raw["reference_drawings"])])
    q["question"]=q["question_text"]
    if not parts:
        spec={"drawing_type":"geometry_reference","reference":q["reference_solution"]}
        q.update(answer_type="drawing",presentation_mode="canvas",graded=False,correct_answer=spec,answer=spec,expected_drawing_spec=spec,grading_status="reference_only",needs_drawing_review=True,answer_contract=dict(answer_type="drawing",presentation_mode="canvas",checker="free_response_drawing_checker",checker_key="free_response_drawing_checker",equivalence_type="drawing_equivalence",expected_drawing_spec=spec,graded=False,reference_only=True))
    else:
        q.update(answer_type="multi_part",presentation_mode="multiple_inputs",graded=True,answer=answers,correct_answer=answers,answer_contract=dict(answer_type="multi_part",checker="multi_part_answer_checker",presentation_mode="multiple_inputs",parts=parts))
        if drawing:q["ungraded_components"]=[dict(kind="written_reason" if n==5 else "drawing",graded=False,reason="reference_only") for _ in drawing]
    return q

def build(seed,domain_operation,constraints=None):
    if constraints:raise ValueError("unsupported constraints")
    seed=SystemRandom().getrandbits(32) if seed is None else seed;q=generate(domain_operation,seed)
    return dict(domain_operation=domain_operation,answer=q["correct_answer"],givens=dict(seed=seed,source_anchor_id=q["source_anchor_id"]))
def validate(matrix):
    try:return build(matrix["givens"]["seed"],matrix["domain_operation"])==matrix
    except (KeyError,TypeError,ValueError):return False
def adapt(matrix,*,domain_operation,**_):
    if matrix.get("domain_operation")!=domain_operation or not validate(matrix):raise ValueError("matrix identity")
    return generate(domain_operation,matrix["givens"]["seed"])
def resolve_catalog(rows):
    result=_resolve_host_catalog(rows,FORMAL,SCOPE)
    for row in result.values():
        if OPERATIONS[row["operation"]] in PURE:row.update(graded=False,needs_drawing_review=True)
    return result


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
