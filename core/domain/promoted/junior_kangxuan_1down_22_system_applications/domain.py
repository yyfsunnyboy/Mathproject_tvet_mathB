"""Authored Kangxuan 1-down 2-2 graph-of-linear-equation variants.

PENDING candidate: nothing here is approved or published.  Source positions are
referenced by their reviewed anchor, never by a scratch id, and no textbook
stem, figure or answer is stored: every position is drawn from a seeded
generator, every figure/rubric is generated from the same exact coordinates that
decide the answer, and answers are exact rational arithmetic.

Drawing scope (honest, checker-driven):
* A single straight line on a blank generated canvas HAS a real grader
  (``line_graph`` in ``drawing_answer_analysis_service``), so those canvases are
  emitted as graded ``free_response_drawing_checker`` parts.  Flip
  ``LINE_DRAWING_GRADED`` to False to emit them as reference-only components
  instead (the reviewed source proposal may require that).
* ``coordinate_point_plot`` has no grader (``evaluate_not_implemented``); a canvas
  holding TWO lines (plus intersection) has no rubric; written reasons have no
  grader.  Those are ``ungraded_components`` beside the scored objective fields,
  never silently replaced by a numeric question and never claimed as graded.
"""
from fractions import Fraction as F
from math import gcd, floor, ceil
from random import Random, SystemRandom
import json
from core.junior_kangxuan_23_candidate import frac, tex

# Helpers are duplicated (not imported from the 2-1 candidate) so this module stays a
# self-contained promotion bundle.
def _n(v):
    v = F(v)
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def _t(v):
    v = F(v)
    if v.denominator == 1:
        return str(v.numerator)
    a = abs(v)
    whole, rest = divmod(a.numerator, a.denominator)
    return ("-" if v < 0 else "") + (str(whole) if whole else "") + frac(rest, a.denominator)


def _lin(a, b, vx="x", vy="y"):
    out = ""
    for c, v in ((a, vx), (b, vy)):
        if not c:
            continue
        body = v if abs(c) == 1 else f"{abs(c)}{v}"
        out += ("-" if c < 0 else ("+" if out else "")) + body
    return out or "0"


def _nz(r, lo, hi):
    return r.choice([v for v in range(lo, hi + 1) if v])


def _view(points, pad=1, lo=3):
    xs = [p[0] for p in points] + [0]
    ys = [p[1] for p in points] + [0]
    return (min(floor(min(xs)) - pad, -lo), max(ceil(max(xs)) + pad, lo),
            min(floor(min(ys)) - pad, -lo), max(ceil(max(ys)) + pad, lo))


def _plane(points, view, axes=True):
    x0, x1, y0, y1 = view
    return {"kind": "coordinate_plane", "render_required": True, "point_only_question": True, "scale_mode": "cartesian_equal_units",
            "x_range": [x0, x1], "y_range": [y0, y1],
            "axis_range": {"x_min": x0, "x_max": x1, "y_min": y0, "y_max": y1},
            "points": [{"x": float(x), "y": float(y), "label": label} for label, (x, y) in points],
            "lines": [], "show_grid": True, "show_cartesian_axes": axes}


def _canvas(view):
    x0, x1, y0, y1 = view
    return {"kind": "cartesian_canvas", "axis_range": {"x_min": x0, "x_max": x1, "y_min": y0, "y_max": y1},
            "show_grid": True, "editable": True}


DOMAIN_KEY = "junior_high.kangxuan_1down_22_linear_graph"
SCOPE = ("junior_high", "數學1下", "2 直角坐標與二元一次方程式的圖形", "2-2 二元一次方程式的圖形")
GL = "jh_數學1下_GraphOfTwoVariableLinearEquation"
DR = "jh_數學1下_DrawingGraphsOfTwoVariableLinearEquations"
GM = "jh_數學1下_GeometricMeaningOfSystemOfTwoVariableLinearEquations"
SKILLS = (GL, DR, GM)
FORMAL = tuple(range(1, 31))
ORDERS = FORMAL
ASSESSMENT = set(range(25, 31))
LINE_DRAWING_GRADED = True
DRAW_ORDERS = {3, 4, 5, 6, 7, 8, 9, 25}                 # single-line canvases
UNGRADED_COMPONENT_ORDERS = {1, 2, 16, 17, 18, 19, 29, 30}
OPERATIONS = {f"junior_kx_1down_22_src{i:02}": i for i in FORMAL}
ALL_OPERATIONS = dict(OPERATIONS)

_ANCHOR = {1: ("example", 1), 2: ("example", 2), 3: ("in_class_practice", 1), 4: ("example", 3),
           5: ("in_class_practice", 2), 6: ("example", 4), 7: ("in_class_practice", 3), 8: ("example", 5),
           9: ("in_class_practice", 4), 10: ("example", 6), 11: ("in_class_practice", 5), 12: ("example", 7),
           13: ("in_class_practice", 6), 14: ("example", 8), 15: ("in_class_practice", 7), 16: ("example", 9),
           17: ("in_class_practice", 8), 18: ("example", 10), 19: ("in_class_practice", 9),
           **{i: ("in_class_practice", i - 10) for i in range(20, 25)},
           **{i: ("exercise", i - 24) for i in range(25, 31)}}
_SKILL = {**{i: GL for i in (1, 2, 3)}, **{i: DR for i in (*range(4, 16), 20, 21, 22, 23, 25, 26, 27, 28)},
          **{i: GM for i in (16, 17, 18, 19, 24, 29, 30)}}
_STAGE = {**{i: "basic" for i in (1, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 21, 22, 23, 24)},
          **{i: "advanced" for i in (3, 5, 7, 9, 11, 13, 15, 17, 19)},
          **{i: "assessment" for i in ASSESSMENT}}
YN = ("是", "否")
QUADS = ("第一象限", "第二象限", "第三象限", "第四象限")


def skill_for(order):
    return _SKILL.get(order)


def anchor(order):
    if order not in _ANCHOR:
        raise ValueError("unrecognized_source_position")
    kind, num = _ANCHOR[order]
    return f"junior_high_math_jh_1_down_2-2_{kind}_{num:03}_{order:03}"


def stage(order):
    return _STAGE[order]


def mastery_for(order):
    return f"junior_kx_1down_22_src{order:02}"


# ------------------------------------------------------------------- geometry
def _norm(a, b, c):
    g = gcd(gcd(abs(int(a)), abs(int(b))), abs(int(c))) or 1
    a, b, c = int(a) // g, int(b) // g, int(c) // g
    if a < 0 or (a == 0 and b < 0):
        a, b, c = -a, -b, -c
    return a, b, c


def _through(P, d):
    a, b = d[1], -d[0]
    return _norm(a, b, a * P[0] + b * P[1])


def _gen_line(r, axis=False):
    """Integer line a*x+b*y=c with two integer points P, Q on it (axis-parallel only if axis)."""
    while True:
        P = (r.randint(-3, 3), r.randint(-3, 3))
        dx, dy = r.randint(-3, 3), r.randint(-3, 3)
        if (dx, dy) == (0, 0) or (not axis and (dx == 0 or dy == 0)):
            continue
        Q = (P[0] + dx, P[1] + dy)
        if max(abs(Q[0]), abs(Q[1])) > 6:
            continue
        a, b, c = _through(P, (dx, dy))
        return a, b, c, P, Q


def _eq(a, b, c):
    return f"{_lin(a, b)}={c}"


def _pt(x, y):
    return f"({_t(x)},{_t(y)})"


def _solve2(l1, l2):
    (a1, b1, c1), (a2, b2, c2) = l1, l2
    det = a1 * b2 - a2 * b1
    if det == 0:
        return None
    return F(c1 * b2 - c2 * b1, det), F(a1 * c2 - a2 * c1, det)


def _vw(pts, pad=1, lo=4):
    return _view(pts, pad=pad, lo=lo)


def _line_spec(a, b, c, view, P=None, Q=None):
    """Expected ``line_graph`` rubric, derived from the same exact coefficients."""
    x0, x1, y0, y1 = view
    # Full-width segment: the line clipped to the canvas box (P, Q only guarantee the view fits them).
    hits = set()
    for x in (x0, x1):
        if b != 0 and y0 <= F(c - a * x) / b <= y1:
            hits.add((F(x), F(c - a * x) / b))
    for y in (y0, y1):
        if a != 0 and x0 <= F(c - b * y) / a <= x1:
            hits.add((F(c - b * y) / a, F(y)))
    ends = sorted(hits)
    assert len(ends) >= 2, "line does not cross the canvas"
    pts = [[float(ends[0][0]), float(ends[0][1])], [float(ends[-1][0]), float(ends[-1][1])]]
    line = {"points": pts, "spans_graph_width": True}
    spec = {"drawing_type": "line_graph", "graph_kind": "linear",
            "expected_line": line, "required_elements": ["x_axis", "y_axis", "function_line"],
            "axis_range": {"x_min": x0, "x_max": x1, "y_min": y0, "y_max": y1}}
    if b != 0:
        spec.update(slope=float(F(-a, b)), y_intercept=float(F(c, b)),
                    tolerance={"slope": 0.12, "y_intercept": 0.45})
        if a == 0:
            line["horizontal"] = True
    else:
        spec["tolerance"] = {"slope": 0.12, "y_intercept": 0.45}
    return spec


# ------------------------------------------------------------------ part model
def _new():
    return dict(prompt="", parts=[], ref=[], visual=None, ungraded=[])


def _part(S, kind, label, value, choices=None, example=None, **extra):
    if kind == "num":
        value = _n(value)
    S["parts"].append(dict(kind=kind, label=label, value=value, choices=choices, example=example, extra=extra))


def _yn(S, label, truth):
    _part(S, "sel", label, YN[0] if truth else YN[1], choices=list(YN))


def _draw(S, label, a, b, c, P=None, Q=None):
    if P is not None:
        view = _vw([P, Q, (0, 0)])
    else:
        view = _vw([(0, F(c, b))] if b else [(F(c, a), 0)])
    spec = _line_spec(a, b, c, view, P, Q)
    _part(S, "draw", label, spec, view=view)
    return spec


def _two_lines_component(S, l1, l2, point=None):
    pts = [point] if point else [(0, 0)]
    view = _vw(pts, pad=2, lo=5)
    S["ungraded"].append(dict(part="drawing", kind="two_line_graph", graded=False,
                              reason="multi_line_drawing_has_no_rubric", visual_spec=_canvas(view),
                              expected_drawing_spec={"drawing_type": "two_line_graph",
                                                     "lines": [_line_spec(*l1, view), _line_spec(*l2, view)],
                                                     "intersection": ({"x": _n(point[0]), "y": _n(point[1])}
                                                                      if point else None)}))


def _plot_component(S, pts, view):
    S["ungraded"].append(dict(part="plot", kind="coordinate_point_plot", graded=False,
                              reason="coordinate_point_plot_evaluator_not_implemented", visual_spec=_canvas(view),
                              expected_drawing_spec={"drawing_type": "coordinate_point_plot",
                                                     "points": [{"x": _n(x), "y": _n(y)} for x, y in pts],
                                                     "axis_range": {"x_min": view[0], "x_max": view[1],
                                                                    "y_min": view[2], "y_max": view[3]},
                                                     "required_elements": ["x_axis", "y_axis", "labelled_points"]}))


# ------------------------------------------------------------------- builders
def _solutions(S, r, zero_constant):
    a, b = _nz(r, -4, 4), _nz(r, -4, 4)
    c = 0 if zero_constant else _nz(r, -9, 9)
    sample = [(F(x), F(c - a * x, b)) for x in range(-3, 4)]
    S["prompt"] = (f"二元一次方程式 {tex(_eq(a, b, c))}。任意寫出它的七組解 (x,y)，"
                   f"並在坐標平面上描出這些點，觀察它們的排列。")
    _part(S, "pairs7", "七組解", ",".join(f"({_n(x)},{_n(y)})" for x, y in sample),
          example="請寫成 (x,y)，各組之間用逗號分隔", equation=dict(a=a, b=b, c=c), count=7)
    _plot_component(S, sample, _vw(sample, pad=1, lo=4))
    S["ref"] = ["先固定 x 求出 y，得到七組不同的解；描點後它們排在同一條直線上。"]


def _o1(S, r):
    _solutions(S, r, True)


def _o2(S, r):
    _solutions(S, r, False)


def _o3(S, r):
    while True:
        a, b, c, P, Q = _gen_line(r)
        base = (r.randint(-2, 2), r.randint(-2, 2))
        d = (Q[0] - P[0], Q[1] - P[1])
        g = gcd(abs(d[0]), abs(d[1]))
        d = (d[0] // g, d[1] // g)
        pts = [(base[0] + t * d[0], base[1] + t * d[1]) for t in range(-2, 3)]
        if max(max(abs(x), abs(y)) for x, y in pts) <= 7:
            break
    a, b, c = _through(base, d)
    view = _vw(pts)
    S["visual"] = _plane([("ABCDE"[i], p) for i, p in enumerate(pts)], view)
    S["prompt"] = (f"圖中 A、B、C、D、E 五點都是二元一次方程式 {tex(_eq(a, b, c))} 的解。"
                   f"(1) 這五點排成什麼形狀？ (2) 畫出此方程式的圖形。")
    _part(S, "sel", "(1) 五點的排列", "直線", choices=["直線", "折線", "曲線"])
    spec = _line_spec(a, b, c, view, pts[0], pts[-1])
    _part(S, "draw", "(2) 方程式的圖形", spec, view=view)
    S["ref"] = ["五點在同一直線上，過其中兩點作直線即為圖形。"]


def _o4(S, r):
    a, b, c, P, Q = _gen_line(r)
    S["prompt"] = f"在坐標平面上畫出二元一次方程式 {tex(_eq(a, b, c))} 的圖形。"
    _draw(S, "圖形", a, b, c, P, Q)
    S["ref"] = [f"取兩組解 {_pt(*P)}、{_pt(*Q)}，描點後連成直線。"]


def _o5(S, r):
    a, b, c, P, Q = _gen_line(r)
    c = 0
    P, Q = (0, 0), (b, -a)
    S["prompt"] = f"在坐標平面上畫出二元一次方程式 {tex(_eq(a, b, 0))} 的圖形。"
    _draw(S, "圖形", a, b, 0, P, Q)
    S["ref"] = ["圖形通過原點，再取另一組解即可畫出直線。"]


def _intercept_line(r):
    while True:
        p, q = _nz(r, -6, 6), _nz(r, -6, 6)
        if abs(p) != abs(q) or r.random() < .3:
            break
    a, b, c = _norm(q, p, p * q)
    missing = {(1, 1): "第三象限", (1, -1): "第二象限", (-1, 1): "第四象限", (-1, -1): "第一象限"}[
        (1 if p > 0 else -1, 1 if q > 0 else -1)]
    return a, b, c, p, q, missing


def _o6(S, r):
    a, b, c, p, q, _ = _intercept_line(r)
    S["prompt"] = f"直線 {tex(_eq(a, b, c))}：(1) 求它與 x 軸、y 軸的交點 (2) 畫出此直線。"
    _part(S, "pair", "(1) 與 x 軸的交點", f"({p},0)", example="請以 (x,y) 的形式作答")
    _part(S, "pair", "(1) 與 y 軸的交點", f"(0,{q})", example="請以 (x,y) 的形式作答")
    _draw(S, "(2) 直線的圖形", a, b, c, (p, 0), (0, q))
    S["ref"] = ["令 y=0 得 x 軸交點，令 x=0 得 y 軸交點，連成直線。"]


def _o7(S, r):
    a, b, c, p, q, missing = _intercept_line(r)
    S["prompt"] = (f"直線 {tex(_eq(a, b, c))}：(1) 求它與兩軸的交點 (2) 它不通過哪一個象限？ (3) 畫出此直線。")
    _part(S, "pair", "(1) 與 x 軸的交點", f"({p},0)", example="請以 (x,y) 的形式作答")
    _part(S, "pair", "(1) 與 y 軸的交點", f"(0,{q})", example="請以 (x,y) 的形式作答")
    _part(S, "quad", "(2) 不通過的象限", missing, choices=list(QUADS))
    _draw(S, "(3) 直線的圖形", a, b, c, (p, 0), (0, q))
    S["ref"] = ["連接兩軸交點的線段所在象限的對頂象限不會被通過。"]


def _o8(S, r):
    k, h = _nz(r, -5, 5), _nz(r, -5, 5)
    S["prompt"] = f"分別畫出 (1) {tex(f'y={k}')} (2) {tex(f'x={h}')} 的圖形。"
    _draw(S, "(1) 的圖形", 0, 1, k)
    _draw(S, "(2) 的圖形", 1, 0, h)
    S["ref"] = ["y=k 是通過 (0,k) 的水平線；x=h 是通過 (h,0) 的鉛直線。"]


def _o9(S, r):
    def val():
        d = r.choice((2, 3, 4))
        while True:
            n = r.randint(-12, 12)
            if n % d:
                return F(n, d)
    k, h = val(), val()
    S["prompt"] = f"分別畫出 (1) {tex(f'y={_t(k)}')} (2) {tex(f'x={_t(h)}')} 的圖形。"
    for label, (a, b, c) in (("(1) 的圖形", (0, F(1), k)), ("(2) 的圖形", (F(1), 0, h))):
        view = _vw([(0, k)] if b else [(h, 0)])
        _part(S, "draw", label, _line_spec(a, b, c, view), view=view)
    S["ref"] = ["先在兩格之間標出分數位置，再畫水平線／鉛直線。"]


def _o10(S, r):
    while True:
        b, c = _nz(r, -5, 5), r.randint(-9, 9)
        p, q = _nz(r, -5, 5), r.randint(-5, 5)
        m = F(c - b * q, p)
        if m:
            break
    ycoef = ("+" if b > 0 else "-") + ("" if abs(b) == 1 else str(abs(b)))
    S["prompt"] = f"直線 {tex(f'mx{ycoef}y={c}')} 通過點 {tex(_pt(p, q))}，求 m。"
    _part(S, "num", "m", m, example="請輸入整數、分數或小數")
    S["ref"] = ["把點的坐標代入方程式，解一元一次方程式。"]


def _o11(S, r):
    a, b, c = _nz(r, -5, 5), _nz(r, -5, 5), _nz(r, -9, 9)
    S["prompt"] = f"直線 {tex(_eq(a, b, c))} 與 x 軸交於 {tex('(m,0)')}，與 y 軸交於 {tex('(0,n)')}，求 m、n。"
    _part(S, "num", "m", F(c, a), example="請輸入整數、分數或小數")
    _part(S, "num", "n", F(c, b), example="請輸入整數、分數或小數")
    S["ref"] = ["令 y=0 求 x 軸交點，令 x=0 求 y 軸交點。"]


def _o12(S, r):
    a, b = _nz(r, -4, 4), _nz(r, -4, 4)
    cm, d = _nz(r, -4, 4), _nz(r, -9, 9)
    coef = "" if cm == 1 else "-" if cm == -1 else str(cm)
    S["prompt"] = f"直線 {tex(f'{_lin(a, b)}={coef}m{d:+d}')} 通過原點，求 m。"
    _part(S, "num", "m", F(-d, cm), example="請輸入整數、分數或小數")
    S["ref"] = ["通過原點時，把 x=0、y=0 代入。"]


def _o13(S, r):
    for i in (1, 2):
        a, b = _nz(r, -4, 4), _nz(r, -4, 4)
        c = 0 if r.random() < .5 else _nz(r, -8, 8)
        S["prompt"] += f"({i}) {tex(_eq(a, b, c))}　"
        _yn(S, f"({i}) 圖形通過原點", c == 0)
    S["prompt"] = "判斷下列各直線是否通過原點：" + S["prompt"]
    S["ref"] = ["常數項為 0 時，直線通過原點。"]


def _o14(S, r):
    while True:
        p1, q1, p2, q2 = (_nz(r, -5, 5) for _ in range(4))
        c = _nz(r, -6, 6)
        det = p1 * q2 - p2 * q1
        if det and c * (q2 - q1) and c * (p1 - p2):
            break
    m, n = F(c * (q2 - q1), det), F(c * (p1 - p2), det)
    S["prompt"] = f"直線 {tex(f'mx+ny={c}')} 通過 A{tex(_pt(p1, q1))}、B{tex(_pt(p2, q2))} 兩點，求 m、n。"
    _part(S, "num", "m", m, example="請輸入整數、分數或小數")
    _part(S, "num", "n", n, example="請輸入整數、分數或小數")
    S["ref"] = ["兩點坐標代入，得 m、n 的二元一次聯立方程式。"]


def _o15(S, r):
    a, b, c, P, Q = _gen_line(r)
    t = r.randint(-5, 5)
    S["prompt"] = (f"直線 L 通過 A{tex(_pt(*P))}、B{tex(_pt(*Q))}。(1) 以 ax+by=c（a、b、c 為整數）"
                   f"寫出 L 的方程式 (2) 若 {tex(f'(m,{t})')} 在 L 上，求 m。")
    _part(S, "eq", "(1) L 的方程式", _eq(a, b, c), example="請寫成含 x、y 的等式")
    _part(S, "num", "(2) m", F(c - b * t, a), example="請輸入整數、分數或小數")
    S["ref"] = ["先求方向，再寫出整數係數的方程式，最後代入 y。"]


def _two_lines(r, integer_point):
    while True:
        if integer_point:
            P = (r.randint(-4, 4), r.randint(-4, 4))
            d1, d2 = [(r.randint(-3, 3), r.randint(-3, 3)) for _ in range(2)]
            if (0, 0) in (d1, d2) or d1[0] * d2[1] - d1[1] * d2[0] == 0:
                continue
            return _through(P, d1), _through(P, d2), (F(P[0]), F(P[1]))
        l1 = (_nz(r, -4, 4), _nz(r, -4, 4), r.randint(-9, 9))
        l2 = (_nz(r, -4, 4), _nz(r, -4, 4), r.randint(-9, 9))
        s = _solve2(l1, l2)
        if s and s[0].denominator * s[1].denominator > 1 and max(abs(s[0]), abs(s[1])) <= 8:
            return l1, l2, s


def _o16(S, r):
    l1, l2, s = _two_lines(r, False)
    S["prompt"] = f"求直線 {tex(_eq(*l1))} 與直線 {tex(_eq(*l2))} 的交點，並在同一個坐標平面畫出兩直線。"
    _part(S, "num", "交點的 x 坐標", s[0], example="請輸入整數、分數或小數")
    _part(S, "num", "交點的 y 坐標", s[1], example="請輸入整數、分數或小數")
    _two_lines_component(S, l1, l2, s)
    S["ref"] = ["解兩直線方程式的聯立方程式，所得 (x,y) 即交點。"]


def _o17(S, r):
    l1, l2, s = _two_lines(r, True)
    S["prompt"] = f"畫出直線 {tex(_eq(*l1))} 與 {tex(_eq(*l2))}，並求交點坐標。"
    _part(S, "pair", "交點", f"({int(s[0])},{int(s[1])})", example="請以 (x,y) 的形式作答")
    _two_lines_component(S, l1, l2, s)
    S["ref"] = ["兩直線圖形的交點就是聯立方程式的解。"]


def _triangle(r, on_x):
    while True:
        u, v = _nz(r, -5, 5), _nz(r, -5, 5)
        P = (r.randint(-4, 4), r.randint(-4, 4))
        if u == v or (P[1] if on_x else P[0]) == 0:
            continue
        if on_x:
            l1, l2 = _through((u, 0), (P[0] - u, P[1])), _through((v, 0), (P[0] - v, P[1]))
            area = F(abs(u - v) * abs(P[1]), 2)
        else:
            l1, l2 = _through((0, u), (P[0], P[1] - u)), _through((0, v), (P[0], P[1] - v))
            area = F(abs(u - v) * abs(P[0]), 2)
        if _solve2(l1, l2) == (F(P[0]), F(P[1])):
            return l1, l2, P, area


def _o18(S, r):
    l1, l2, P, area = _triangle(r, True)
    S["prompt"] = f"直線 {tex(_eq(*l1))} 與 {tex(_eq(*l2))} 和 x 軸圍成一個三角形，畫出圖形並求此三角形的面積。"
    _part(S, "num", "三角形面積", area, example="請輸入整數、分數或小數")
    _two_lines_component(S, l1, l2, (F(P[0]), F(P[1])))
    S["ref"] = ["以兩直線在 x 軸上的交點距離為底、交點的 |y| 為高。"]


def _o19(S, r):
    l1, l2, P, area = _triangle(r, False)
    S["prompt"] = f"直線 {tex(_eq(*l1))} 與 {tex(_eq(*l2))} 和 y 軸圍成一個三角形，畫出圖形並求此三角形的面積。"
    _part(S, "num", "三角形面積", area, example="請輸入整數、分數或小數")
    _two_lines_component(S, l1, l2, (F(P[0]), F(P[1])))
    S["ref"] = ["以兩直線在 y 軸上的交點距離為底、交點的 |x| 為高。"]


def _o20(S, r):
    S["prompt"] = "判斷下列各點是否在所給直線的圖形上："
    for i in (1, 2, 3):
        a, b, c, P, Q = _gen_line(r)
        p, q = (r.choice((P, Q)) if r.random() < .5 else (P[0] + r.choice((-1, 1)), P[1]))
        S["prompt"] += f"({i}) 點 {tex(_pt(p, q))} 與 {tex(_eq(a, b, c))}　"
        _yn(S, f"({i}) 點在圖形上", a * p + b * q == c)
    S["ref"] = ["把點的坐標代入方程式，等號成立才在圖形上。"]


def _o21(S, r):
    S["prompt"] = "判斷下列敘述是否正確："
    for i in (1, 2, 3):
        a, b, c = _nz(r, -5, 5), _nz(r, -5, 5), _nz(r, -9, 9)
        on_x = r.random() < .5
        true_v = F(c, a if on_x else b)
        v = true_v if r.random() < .5 else true_v + r.choice((F(1), F(-1), F(1, 2)))
        if v == true_v:
            ok = True
        else:
            ok = False
        text = f"{tex(_eq(a, b, c))} 的圖形與 {'x' if on_x else 'y'} 軸交於 {tex(_pt(v, 0) if on_x else _pt(0, v))}"
        S["prompt"] += f"({i}) {text}　"
        _yn(S, f"({i}) 敘述正確", ok)
    S["ref"] = ["令另一個變數為 0，求出交點再比較。"]


def _o22(S, r):
    S["prompt"] = "判斷下列敘述是否正確："
    props = {"h": {"平行 x 軸": True, "平行 y 軸": False, "垂直 y 軸": True, "垂直 x 軸": False},
             "v": {"平行 x 軸": False, "平行 y 軸": True, "垂直 y 軸": False, "垂直 x 軸": True}}
    for i in (1, 2, 3):
        kind = r.choice("hv")
        k = _nz(r, -6, 6)
        name = r.choice(list(props[kind]))
        eq = f"{'y' if kind == 'h' else 'x'}={k}"
        S["prompt"] += f"({i}) {tex(eq)} 的圖形{name}　"
        _yn(S, f"({i}) 敘述正確", props[kind][name])
    S["ref"] = ["y=k 為水平線，x=h 為鉛直線。"]


def _o23(S, r):
    S["prompt"] = "直線的圖形是否通過所述象限："
    for i in (1, 2, 3):
        a, b, c, p, q, missing = _intercept_line(r)
        quad = r.choice(QUADS)
        S["prompt"] += f"({i}) {tex(_eq(a, b, c))} 通過{quad}　"
        _yn(S, f"({i}) 通過{quad}", quad != missing)
    S["ref"] = ["由兩軸交點的位置判斷直線經過哪些象限。"]


def _o24(S, r):
    S["prompt"] = "判斷下列各點是否為所給兩直線的交點："
    for i in (1, 2, 3):
        l1, l2, s = _two_lines(r, True)
        cand = (int(s[0]), int(s[1])) if r.random() < .5 else (int(s[0]) + r.choice((-1, 1)), int(s[1]))
        S["prompt"] += f"({i}) {tex(_pt(*cand))} 與 {tex(_eq(*l1))}、{tex(_eq(*l2))}　"
        _yn(S, f"({i}) 為交點", cand == (int(s[0]), int(s[1])))
    S["ref"] = ["交點必須同時在兩直線上。"]


def _o25(S, r):
    k, h = _nz(r, -5, 5), _nz(r, -5, 5)
    a, b, c, P, Q = _gen_line(r)
    a2, b2, c2, P2, Q2 = _gen_line(r)
    S["prompt"] = (f"分別畫出 (1) {tex(f'y={k}')} (2) {tex(f'x={h}')} (3) {tex(_eq(a, b, c))} "
                   f"(4) {tex(_eq(a2, b2, c2))} 的圖形。")
    _draw(S, "(1) 的圖形", 0, 1, k)
    _draw(S, "(2) 的圖形", 1, 0, h)
    _draw(S, "(3) 的圖形", a, b, c, P, Q)
    _draw(S, "(4) 的圖形", a2, b2, c2, P2, Q2)
    S["ref"] = ["水平線、鉛直線以及一般直線各取兩點作圖。"]


def _o26(S, r):
    a, b = _nz(r, -5, 5), _nz(r, -5, 5)
    c = _nz(r, -9, 9)
    p, q = _nz(r, -5, 5), _nz(r, -5, 5)
    S["prompt"] = f"點 {tex(f'({p},m)')} 與點 {tex(f'(n,{q})')} 都在直線 {tex(_eq(a, b, c))} 上，求 m、n。"
    _part(S, "num", "m", F(c - a * p, b), example="請輸入整數、分數或小數")
    _part(S, "num", "n", F(c - b * q, a), example="請輸入整數、分數或小數")
    S["ref"] = ["把已知坐標分別代入方程式。"]


def _o27(S, r):
    P = (r.randint(-4, 4), r.randint(-4, 4))
    lines = []
    while len(lines) < 3:
        d = (_nz(r, -3, 3), _nz(r, -3, 3))
        shift = (0, 0) if not lines else (r.randint(-2, 2), r.randint(-2, 2))
        line = _through((P[0] + shift[0], P[1] + shift[1]), d)
        if (lines and line[0] * P[0] + line[1] * P[1] == line[2]) or line in lines:
            continue
        lines.append(line)
    order = list(range(3))
    r.shuffle(order)
    shown = [lines[i] for i in order]
    ans = "ABC"[order.index(0)]
    S["prompt"] = "下列哪一條直線通過點 " + tex(_pt(*P)) + "？　" + "　".join(
        f"({'ABC'[i]}) {tex(_eq(*ln))}" for i, ln in enumerate(shown))
    _part(S, "sel", "答案選項", ans, choices=["A", "B", "C"])
    S["ref"] = ["逐一代入點的坐標檢查。"]


def _o28(S, r):
    p, q = _nz(r, -5, 5), _nz(r, -5, 5)
    k, h = _nz(r, -5, 5), _nz(r, -5, 5)
    a, b, c = _norm(q, p, p * q)
    S["prompt"] = (f"求下列直線的方程式：(1) 與兩軸分別交於 {tex(f'({p},0)')}、{tex(f'(0,{q})')} "
                   f"(2) 通過 {tex(f'(0,{k})')} 且平行 x 軸 (3) 通過 {tex(f'({h},0)')} 且平行 y 軸。")
    _part(S, "eq", "(1) 方程式", _eq(a, b, c), example="請寫成含 x、y 的等式")
    _part(S, "eq", "(2) 方程式", f"y={k}", example="請寫成含 x、y 的等式")
    _part(S, "eq", "(3) 方程式", f"x={h}", example="請寫成含 x、y 的等式")
    S["ref"] = ["用截距求方程式；水平線 y=k，鉛直線 x=h。"]


def _o29(S, r):
    l1, l2, P, area = _triangle(r, True)
    S["prompt"] = (f"直線 {tex(_eq(*l1))} 與 {tex(_eq(*l2))} 相交於 A。(1) 求 A 的坐標 "
                   f"(2) 兩直線與 x 軸圍成的三角形面積 (3) 在坐標平面畫出兩直線。")
    _part(S, "pair", "(1) A 的坐標", f"({P[0]},{P[1]})", example="請以 (x,y) 的形式作答")
    _part(S, "num", "(2) 三角形面積", area, example="請輸入整數、分數或小數")
    _two_lines_component(S, l1, l2, (F(P[0]), F(P[1])))
    S["ref"] = ["解聯立方程式得 A；底為 x 軸上兩交點的距離，高為 A 的 |y|。"]


def _o30(S, r):
    a, b, c = _nz(r, -4, 4), _nz(r, -4, 4), _nz(r, -8, 8)
    k = r.choice((2, -2, 3, -3))
    kind = r.choice(("one", "parallel", "same"))
    if kind == "same":
        l2 = (k * a, k * b, k * c)
    elif kind == "parallel":
        l2 = (k * a, k * b, k * c + r.choice((-3, -2, -1, 1, 2, 3)))
    else:
        while True:
            l2 = (_nz(r, -4, 4), _nz(r, -4, 4), r.randint(-8, 8))
            if a * l2[1] - b * l2[0]:
                break
    one = a * l2[1] - b * l2[0] != 0
    same = not one and l2[2] * a == c * l2[0] and l2[2] * b == c * l2[1]
    S["prompt"] = (f"聯立方程式 {tex(_eq(a, b, c))}、{tex(_eq(*l2))}。(1) 方程組恰有一組解嗎？ "
                   f"(2) 兩直線的圖形有交點嗎？ (3) 兩直線的圖形完全重合嗎？ (4) 說明你的判斷理由。")
    _yn(S, "(1) 恰有一組解", one)
    _yn(S, "(2) 兩圖形有交點", one or same)
    _yn(S, "(3) 兩圖形完全重合", same)
    S["ungraded"].append(dict(part="written_reason", kind="written_explanation", graded=False,
                              reason="no_written_explanation_grader"))
    S["ref"] = ["比較兩方程式的係數比例，判斷交於一點、平行或重合。"]


_BUILDERS = {i: globals()[f"_o{i}"] for i in FORMAL}

# --------------------------------------------------------- part/answer contract
_KIND = {
    "num": ("rational_checker", "numeric_exact"),
    "pair": ("coordinate_pair_checker", "coordinate_pair_equivalence"),
    "sel": ("text_short_checker", "normalized_string"),
    "quad": ("quadrant_checker", "quadrant_equivalence"),
    "pairs7": ("linear_solution_pairs_checker", "distinct_linear_solution_pairs"),
    "eq": ("linear_equation_equivalent_checker", "linear_equation_equivalent"),
    "draw": ("free_response_drawing_checker", "drawing_equivalence"),
}


def _contract_part(index, p):
    checker, equivalence = _KIND[p["kind"]]
    part = dict(key=f"part_{index}", label=p["label"], checker=checker, checker_key=checker, equivalence_type=equivalence)
    if p["kind"] in {"sel", "quad"}:
        part.update(input_type="select", choices=list(p["choices"]))
    if p["kind"] == "pairs7":
        part.update(equation=p["extra"]["equation"], count=p["extra"]["count"])
    if p["kind"] == "draw":
        view = p["extra"]["view"]
        part.update(answer_type="drawing", input_type="canvas",
                    canvas={"axis_range": {"x_min": view[0], "x_max": view[1], "y_min": view[2], "y_max": view[3]},
                            "show_grid": True, "junior_coordinate_grid": True},
                    expected_drawing_spec=p["value"], drawing_required=True, ai_check_required=False,
                    text_answer_enabled=False)
    if p["example"]:
        part["answer_format_example"] = p["example"]
    return part


def generate(order, seed):
    if order not in ORDERS:
        raise ValueError("unrecognized_source_position")
    S = _new()
    _BUILDERS[order](S, Random(f"kx1down22:{order}:{seed}"))
    return _finish(order, S)


def _finish(order, S):
    scored, demoted = [], []
    for p in S["parts"]:
        if p["kind"] == "draw" and not LINE_DRAWING_GRADED:
            view = p["extra"]["view"]
            demoted.append(dict(part=p["label"], kind="line_graph", graded=False,
                                reason="line_graph_grading_disabled_by_candidate_flag",
                                visual_spec=_canvas(view), expected_drawing_spec=p["value"]))
        else:
            scored.append(p)
    ungraded = demoted + list(S["ungraded"])
    stem = S["prompt"]
    common = dict(question_text=stem, question=stem, component_id=anchor(order), problem_type_id=mastery_for(order),
                  source_kind=stage(order), variation_available=True, handwriting_allowed=True,
                  reference_solution=S["ref"])
    if not scored:   # only reference drawings: a drawing-typed, explicitly ungraded payload
        spec = demoted[0]["expected_drawing_spec"]
        payload = dict(common, correct_answer=spec, answer=spec, answer_type="drawing", presentation_mode="canvas",
                       graded=False, grading_status="reference_only:line_graph_grading_disabled_by_candidate_flag",
                       expected_drawing_spec=spec, visual_spec=demoted[0]["visual_spec"],
                       answer_contract=dict(answer_type="drawing", presentation_mode="canvas",
                                            checker="free_response_drawing_checker",
                                            checker_key="free_response_drawing_checker",
                                            equivalence_type="drawing_equivalence", expected_drawing_spec=spec,
                                            graded=False, reference_only=True))
        payload["ungraded_components"] = ungraded[1:]
        payload["needs_drawing_review"] = True
        return payload
    parts = [_contract_part(i, p) for i, p in enumerate(scored, 1)]
    answers = {c["key"]: p["value"] for c, p in zip(parts, scored)}
    payload = dict(common, correct_answer=answers, answer=answers, answer_type="multi_part",
                   presentation_mode="multiple_inputs",
                   answer_contract=dict(answer_type="multi_part", checker="multi_part_answer_checker", parts=parts,
                                        presentation_mode="multiple_inputs"))
    if S["visual"]:
        payload["visual_spec"] = S["visual"]
    if ungraded:
        payload["ungraded_components"] = ungraded
        payload["needs_drawing_review"] = True
        blank = next((u.get("visual_spec") for u in ungraded
                      if (u.get("visual_spec") or {}).get("kind") == "cartesian_canvas"), None)
        if blank and not S["visual"]:
            payload["visual_spec"] = blank
            payload["answer_instruction"] = "作圖請在下方坐標格完成；自動評分只檢查填答欄。"
    return payload


def build(*, seed, domain_operation, constraints=None):
    seed = SystemRandom().getrandbits(32) if seed is None else seed
    p = generate(ALL_OPERATIONS[domain_operation], seed)
    return {"domain_operation": domain_operation, "answer": p["correct_answer"], "givens": {"seed": seed, "source_anchor_id": anchor(ALL_OPERATIONS[domain_operation])}}


def validate(matrix):
    try:
        return build(seed=matrix["givens"]["seed"], domain_operation=matrix["domain_operation"]) == matrix
    except (KeyError, TypeError, ValueError):
        return False


def adapt(matrix, *, domain_operation, **_):
    if matrix.get("domain_operation") != domain_operation or not validate(matrix):
        raise ValueError("wrong_operation")
    return generate(ALL_OPERATIONS[domain_operation], matrix["givens"]["seed"])


def reviewed_order(row):
    from core.junior_kangxuan_originals import entry_for_junior_reviewed_row
    if (row.source_curriculum, row.source_volume, row.source_chapter, row.source_section) != SCOPE:
        return None
    try:
        source = json.loads(row.notes or "{}")["question_anchor"]
        order = source["source_order"]
        if (source["publisher"] == "kangxuan" and source["anchor_id"] == anchor(order)
                and row.skill_id == skill_for(order) and entry_for_junior_reviewed_row(row)):
            return order
    except (KeyError, TypeError, ValueError):
        return None
    return None


def resolve_catalog(rows):
    matched = {}
    for row in rows:
        order = reviewed_order(row)
        if order is None or order in matched:
            return {}
        matched[order] = row.id
    if set(matched) != set(FORMAL):
        return {}
    review = UNGRADED_COMPONENT_ORDERS | (set() if LINE_DRAWING_GRADED else DRAW_ORDERS)
    return {anchor(i): dict(textbook_example_id=matched[i], source_anchor_id=anchor(i), skill_id=skill_for(i),
                            operation=f"junior_kx_1down_22_src{i:02}", mastery_type=mastery_for(i), stage=stage(i),
                            worksheet_order=i - 24 if i in ASSESSMENT else None,
                            graded=LINE_DRAWING_GRADED or i not in {4, 5, 8, 9}, needs_drawing_review=i in review)
            for i in FORMAL}


from . import workbook_adapter as _workbook_adapter
WORKBOOK_OPERATIONS = dict(_workbook_adapter.BINDINGS)
_legacy_build, _legacy_validate, _legacy_adapt = build, validate, adapt
def build(*,seed,domain_operation,constraints=None):
    if domain_operation in WORKBOOK_OPERATIONS:return _workbook_adapter.build(seed=seed,domain_operation=domain_operation,constraints=constraints)
    return _legacy_build(seed=seed,domain_operation=domain_operation,constraints=constraints)
def validate(matrix):
    if matrix.get("domain_operation") in WORKBOOK_OPERATIONS:return _workbook_adapter.validate(matrix)
    return _legacy_validate(matrix)
def adapt(matrix,*,domain_operation,**kwargs):
    if domain_operation in WORKBOOK_OPERATIONS:return _workbook_adapter.adapt(matrix,domain_operation=domain_operation,**kwargs)
    return _legacy_adapt(matrix,domain_operation=domain_operation,**kwargs)
