"""Authored Kangxuan 1-down 2-1 rectangular-coordinate-plane variants.

PENDING candidate: nothing here is approved or published.  Source positions are
referenced by their reviewed anchor, never by a scratch id, and no textbook
stem, figure or answer is stored: every position below is drawn from a seeded
generator, the figure (when one is needed) is generated from the same exact
coordinates that decide the answer, and the answer is exact rational arithmetic.

Orders 1-3 are prerequisite diagnostics (no Skill, outside mastery, not bundled);
orders 4-29 are the twenty-six formal parents.

Drawing scope (honest, checker-driven):
* ``coordinate_point_plot`` and ``number_line`` have NO real grader in
  ``drawing_answer_analysis_service`` (the former is ``evaluate_not_implemented``,
  the latter has no evaluator).  Pure plotting orders (1, 6, 7) are therefore
  generated as ungraded reference components (``graded`` False, blank generated
  canvas, reference rubric) and the plotting half of the mixed order 25 is an
  ``ungraded_components`` entry; the objective fields stay scored.
* Written explanations (order 29) are likewise reference-only.
"""
from fractions import Fraction as F
from math import gcd, floor, ceil
from random import Random, SystemRandom
import json
from core.junior_kangxuan_23_candidate import frac, tex

DOMAIN_KEY = "junior_high.kangxuan_1down_21_coordinate_plane"
SCOPE = ("junior_high", "數學1下", "2 直角坐標與二元一次方程式的圖形", "2-1 直角坐標平面")
RC = "jh_數學1下_RectangularCoordinatePlaneAndCoordinateRepresentation"
QD = "jh_數學1下_QuadrantsOnTheCoordinatePlane"
SKILLS = (RC, QD)
DIAGNOSTICS = (1, 2, 3)
FORMAL = tuple(range(4, 30))
ORDERS = tuple(range(1, 30))
ASSESSMENT = set(range(25, 30))
UNGRADED_ORDERS = {6, 7}            # pure plotting: no coordinate_point_plot grader
UNGRADED_COMPONENT_ORDERS = {25, 29}  # plotting / written reasons beside scored fields
OPERATIONS = {f"junior_kx_1down_21_src{i:02}": i for i in FORMAL}
DIAGNOSTIC_OPERATIONS = {f"junior_kx_1down_21_diag{i:02}": i for i in DIAGNOSTICS}
ALL_OPERATIONS = {**DIAGNOSTIC_OPERATIONS, **OPERATIONS}

_ANCHOR = {1: ("in_class_practice", 1), 2: ("in_class_practice", 2), 3: ("in_class_practice", 3),
           4: ("in_class_practice", 4), 5: ("in_class_practice", 5), 6: ("example", 1), 7: ("in_class_practice", 6),
           8: ("in_class_practice", 7), 9: ("example", 2), 10: ("in_class_practice", 8), 11: ("example", 3),
           12: ("in_class_practice", 9), 13: ("example", 4), 14: ("in_class_practice", 10), 15: ("example", 5),
           16: ("in_class_practice", 11), 17: ("example", 6), 18: ("in_class_practice", 12), 19: ("example", 7),
           20: ("in_class_practice", 13), 21: ("in_class_practice", 14), 22: ("in_class_practice", 15),
           23: ("in_class_practice", 16), 24: ("in_class_practice", 17),
           **{i: ("exercise", i - 24) for i in range(25, 30)}}
_SKILL = {**{i: RC for i in range(4, 17)}, **{i: QD for i in (17, 18, 19, 20)},
          21: RC, 22: RC, 23: RC, 24: QD, 25: RC, 26: RC, 27: QD, 28: QD, 29: RC}
_STAGE = {**{i: "prerequisite" for i in DIAGNOSTICS},
          **{i: "basic" for i in (4, 5, 6, 8, 9, 11, 17, 21, 22, 23, 24)},
          **{i: "advanced" for i in (7, 10, 12, 13, 14, 15, 16, 18, 19, 20)},
          **{i: "assessment" for i in ASSESSMENT}}
QUADS = ("第一象限", "第二象限", "第三象限", "第四象限")
LOCATIONS = QUADS + ("x軸", "y軸")
YN = ("是", "否")
SIGNS = ("正數", "負數")
NAMES = ("小美", "小齊", "小翊", "小安", "小凱", "小芸", "阿哲", "阿勳", "小琪", "小宇")
PIECES = ("帥", "仕", "相", "傌", "車", "炮", "兵")
PLACES = ("遊客服務中心", "櫻花園", "觀魚臺", "入口花園", "文化遺址", "管理站", "停車場", "觀景台", "茶園", "紀念碑")
DIRS = {"上": (0, 1), "下": (0, -1), "左": (-1, 0), "右": (1, 0)}
LABELS = "ABCDEFGHIJKL"


def skill_for(order):
    return _SKILL.get(order)


def anchor(order):
    if order not in _ANCHOR:
        raise ValueError("unrecognized_source_position")
    kind, num = _ANCHOR[order]
    return f"junior_high_math_jh_1_down_2-1_{kind}_{num:03}_{order:03}"


def stage(order):
    return _STAGE[order]


def mastery_for(order):
    # Every reviewed source parent is its own problem type; none is merged.
    return f"junior_kx_1down_21_diag{order:02}" if order in DIAGNOSTICS else f"junior_kx_1down_21_src{order:02}"


# ------------------------------------------------------------------ exact text
def _n(v):
    v = F(v)
    return str(v.numerator) if v.denominator == 1 else f"{v.numerator}/{v.denominator}"


def _t(v):
    """LaTeX of an exact value: integer, or sign + whole + proper fraction (mixed number)."""
    v = F(v)
    if v.denominator == 1:
        return str(v.numerator)
    a = abs(v)
    whole, rest = divmod(a.numerator, a.denominator)
    return ("-" if v < 0 else "") + (str(whole) if whole else "") + frac(rest, a.denominator)


def _show(v, style):
    v = F(v)
    sign = "-" if v < 0 else ""
    a = abs(v)
    if style == "dec":
        return sign + str(float(a))
    if style == "frac":
        return sign + frac(a.numerator, a.denominator)
    return _t(v) if style == "mixed" else str(v.numerator)


def _mag(r):
    kind = r.choice(("int", "int", "dec", "frac", "mixed"))
    if kind == "int":
        return F(r.randint(1, 30)), "int"
    if kind == "dec":
        return F(r.choice([n for n in range(1, 100) if n % 10]), 10), "dec"
    d = r.choice((2, 3, 4, 5, 7))
    n = r.randrange(1, d)
    if kind == "frac":
        return F(n, d), "frac"
    return F(r.randint(1, 5) * d + n, d), "mixed"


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


def _loc(x, y):
    x, y = F(x), F(y)
    if x and y:
        return QUADS[0 if x > 0 and y > 0 else 1 if x < 0 < y else 2 if x < 0 else 3]
    if y == 0 and x != 0:
        return "x軸"
    if x == 0 and y != 0:
        return "y軸"
    return "原點"


def _walk(start, moves):
    x, y = start
    for d, k in moves:
        dx, dy = DIRS[d]
        x, y = x + dx * k, y + dy * k
    return x, y


def _move_text(moves):
    return "，再".join(f"向{d}走 {k} 單位" for d, k in moves)


def _pair(x, y):
    assert F(x).denominator == 1 and F(y).denominator == 1
    return f"({int(x)},{int(y)})"


# --------------------------------------------------------------------- figures
def _view(points, pad=1, lo=3):
    xs = [p[0] for p in points] + [0]
    ys = [p[1] for p in points] + [0]
    return (min(floor(min(xs)) - pad, -lo), max(ceil(max(xs)) + pad, lo),
            min(floor(min(ys)) - pad, -lo), max(ceil(max(ys)) + pad, lo))


def _plane(points, view, axes=True):
    """Generated labelled-point grid (renders through the existing coordinate_plane path)."""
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


def _number_line_canvas(lo, hi):
    line = lambda pts: {"through_points": pts, "extend": False, "color": "#334155"}
    ticks = [line([[x, -.18], [x, .18]]) for x in range(lo + 1, hi)]
    labels = [{"x": x, "y": -.35, "label": str(x), "label_only": True} for x in range(lo + 1, hi)]
    return {"kind": "number_line_canvas", "axis_range": {"min": lo, "max": hi}, "x_range": [lo, hi],
            "y_range": [-1, 1], "points": labels, "lines": [line([[lo, 0], [hi, 0]]), *ticks],
            "render_explicit_line_styles": True, "editable": True, "show_grid": False,
            "show_cartesian_axes": False}


def _distinct_points(r, k, lo, hi, forced_axes=True):
    """k distinct integer points; with forced_axes one lies on each axis."""
    pts = []
    if forced_axes:
        pts += [(_nz(r, lo, hi), 0), (0, _nz(r, lo, hi))]
    while len(pts) < k:
        p = (_nz(r, lo, hi), _nz(r, lo, hi))
        if p not in pts:
            pts.append(p)
    r.shuffle(pts)
    return pts


# ------------------------------------------------------------------ part model
def _part(S, kind, label, value, choices=None, example=None, **extra):
    if kind == "num":
        value = _n(value)
    S["parts"].append(dict(kind=kind, label=label, value=value, choices=choices, example=example, extra=extra))


def _pair_part(S, label, x, y):
    _part(S, "pair", label, _pair(x, y), example="請以 (x,y) 的形式作答")


def _new():
    return dict(prompt="", parts=[], ref=[], visual=None, plot=None, ungraded=[])


# ----------------------------------------------------------------- diagnostics
def _d1(S, r):
    a = r.choice([v for v in range(-4, 6) if v])
    b = F(r.randint(1, 3) * 3 + r.randint(1, 2), 3)
    c = -F(r.randint(1, 2) * 5 + r.randint(1, 4), 5)
    d = -F(r.randint(1, 7), 2)
    while d.denominator == 1:
        d = -F(r.randint(1, 7), 2)
    vals = [("A", F(a), "int"), ("B", b, "mixed"), ("C", c, "mixed"), ("D", d, "dec")]
    r.shuffle(vals)
    vals = [(LABELS[i], v, st) for i, (_, v, st) in enumerate(vals)]
    items = "、".join(tex(f"{n}({_show(v, st)})") for n, v, st in vals)
    S["prompt"] = f"數線：在數線上分別標記 {items} 的位置。"
    lo, hi = floor(min(v for _, v, _ in vals)) - 1, ceil(max(v for _, v, _ in vals)) + 1
    S["plot"] = dict(kind="number_line", visual=_number_line_canvas(lo, hi), axis={"min": lo, "max": hi},
                     points=[(n, v, v * 0) for n, v, _ in vals], tex=[_t(v) for _, v, _ in vals])
    S["ref"] = [f"{n} 在原點{'右' if v > 0 else '左'}側 {_n(abs(v))} 單位處（先決定單位長，再依分母細分）。"
                for n, v, _ in vals]


def _d2(S, r):
    a, b = _nz(r, -4, 4), _nz(r, -4, 4)
    x0, y0 = r.randint(-4, 6), r.randint(-4, 6)
    c = a * x0 + b * y0
    g = gcd(abs(a), abs(b))
    sx, sy = b // g, -a // g
    good = [(x0, y0)]
    for t in r.sample([-3, -2, -1, 1, 2, 3], r.choice((1, 2))):
        good.append((x0 + sx * t, y0 + sy * t))
    bad = []
    while len(bad) < 4 - len(good):
        p = (r.randint(-6, 8), r.randint(-6, 8))
        if a * p[0] + b * p[1] != c and p not in bad:
            bad.append(p)
    opts = [(p, True) for p in good] + [(p, False) for p in bad]
    r.shuffle(opts)
    shown = [{"label": LABELS[i], "text": f"x={p[0]}、y={p[1]}"} for i, (p, _) in enumerate(opts)]
    S["prompt"] = (f"二元一次方程式的解：下列各組數中，哪些是二元一次方程式 {tex(f'{_lin(a, b)}={c}')} 的解？（可複選）\n"
                   + "\n".join(f"{o['label']} {o['text']}" for o in shown))
    right = ",".join(LABELS[i] for i, (_, ok) in enumerate(opts) if ok)
    _part(S, "labels", "哪些是解", right, choices=shown)
    S["ref"] = ["把每組 x、y 代入方程式，左右兩邊相等者才是解。"]


def _d3(S, r):
    def system():
        for _ in range(500):
            a1, b1, a2, b2 = (_nz(r, -5, 5) for _ in range(4))
            if a1 * b2 - a2 * b1:
                x0, y0 = r.randint(-4, 4), r.randint(-4, 4)
                return (a1, b1, a1 * x0 + b1 * y0), (a2, b2, a2 * x0 + b2 * y0), (x0, y0)
        raise ValueError("system_unavailable")
    items = []
    for k in (1, 2):
        e1, e2, sol = system()
        row = r"\begin{cases}" + f"{_lin(e1[0], e1[1])}={e1[2]}" + r"\\" + f"{_lin(e2[0], e2[1])}={e2[2]}" + r"\end{cases}"
        items.append(f"({k}) {tex(row)}")
        _part(S, "num", f"({k}) x", sol[0])
        _part(S, "num", f"({k}) y", sol[1])
    S["prompt"] = "解二元一次聯立方程式。\n" + "\n".join(items)
    S["ref"] = ["用代入消去法或加減消去法，各解出 x、y。"]


# ------------------------------------------------------------- formal builders
def _o4(S, r):
    cols, rows = r.randint(4, 6), r.randint(4, 6)
    names = r.sample(NAMES, 3)
    cells = r.sample([(c, w) for c in range(1, cols + 1) for w in range(1, rows + 1)], 3)
    S["prompt"] = (f"下圖是某班教室的座位圖，每個格點代表一個座位。以數對 {tex('(a,b)')} 表示座位的位置，其中 a 是由左往右數的第 a 行，"
                   f"b 是由下往上數的第 b 排（左下角的座位是第 1 行、第 1 排）。試用數對表示圖中{names[0]}、{names[1]}和{names[2]}的位置。")
    S["visual"] = _plane([(n, c) for n, c in zip(names, cells)], (0, cols + 1, 0, rows + 1))
    for n, (c, w) in zip(names, cells):
        _pair_part(S, n, c, w)
    S["ref"] = ["先找出該座位在第幾行（由左往右數）、第幾排（由下往上數），再寫成 (行,排)。"]


def _o5(S, r):
    def val():
        return F(r.choice([v for v in range(-14, 15) if v]), r.choice((1, 1, 2)))
    x, y = val(), val()
    S["prompt"] = (f"如果數對 {tex(f'({_t(x)},{_t(y)})')} 表示 P 點的位置，那麼 P 點的 x 坐標是多少？y 坐標是多少？"
                   "P 點到 x 軸的距離是多少？到 y 軸的距離是多少？")
    for label, v in (("x 坐標", x), ("y 坐標", y), ("到 x 軸的距離", abs(y)), ("到 y 軸的距離", abs(x))):
        _part(S, "num", label, v)
    S["ref"] = ["到 x 軸的距離是 y 坐標的絕對值，到 y 軸的距離是 x 坐標的絕對值。"]


def _plot_items(r, shapes):
    out = []
    for shape in shapes:
        if shape == "x_axis":
            out.append((_nz(r, -6, 6), F(0)))
        elif shape == "y_axis":
            out.append((F(0), _nz(r, -5, 5)))
        elif shape == "q_int":
            out.append((F(_nz(r, -5, 5)), F(_nz(r, -5, 5))))
        elif shape == "mixed_x":
            d = r.choice((2, 3, 4))
            out.append((F(r.choice((-1, 1)) * (r.randint(1, 3) * d + r.randrange(1, d)), d), F(_nz(r, -4, 4))))
        elif shape == "mixed_y":
            d = r.choice((2, 3))
            out.append((F(_nz(r, -4, 4)), F(r.choice((-1, 1)) * (r.randint(1, 2) * d + r.randrange(1, d)), d)))
    return out


def _plot_stem(S, r, shapes, names):
    pts = _plot_items(r, shapes)
    S["prompt"] = "根據下列坐標，在坐標平面上標出對應的點。" + "、".join(
        tex(f"{n}({_t(x)},{_t(y)})") for n, (x, y) in zip(names, pts)) + "。"
    S["plot"] = dict(kind="coordinate_point_plot", points=[(n, x, y) for n, (x, y) in zip(names, pts)],
                     visual=_canvas(_view([(float(x), float(y)) for x, y in pts], pad=1, lo=5)))
    def explain(x,y):
        horizontal = f"向{'右' if x>0 else '左'} {_n(abs(x))} 格" if x else "水平方向不移動"
        vertical = f"向{'上' if y>0 else '下'} {_n(abs(y))} 格" if y else "垂直方向不移動"
        return f"由原點先{horizontal}，再{vertical}。"
    S["ref"] = [f"{n}：{'在 x 軸上' if y == 0 else '在 y 軸上' if x == 0 else '在' + _loc(x, y)}，{explain(x,y)}"
                for n, (x, y) in zip(names, pts)]


def _o6(S, r):
    shapes = ["x_axis", "y_axis", "q_int", "mixed_x"]
    r.shuffle(shapes)
    _plot_stem(S, r, shapes, "ABCD")


def _o7(S, r):
    shapes = ["x_axis", "y_axis", "q_int", "mixed_y"]
    r.shuffle(shapes)
    _plot_stem(S, r, shapes, "PQRS")


def _o8(S, r):
    p, q = _nz(r, -6, 6), _nz(r, -6, 6)
    v = r.choice("上下")
    h = r.choice("左右")
    k1, k2 = abs(q) if r.random() < .6 else _nz(r, 1, 6), abs(p) if r.random() < .6 else _nz(r, 1, 6)
    end = _walk((0, 0), [(v, k1), (h, k2)])
    if r.random() < .5:
        p, q = end
    S["prompt"] = (f"已知坐標平面上 C 點的坐標為 {tex(f'C({p},{q})')}。如果從原點出發，先向{v}走 {k1} 單位，再向{h}走 {k2} 單位，"
                   "所找到的點是否也是 C 點？")
    _part(S, "sel", "是否也是 C 點", YN[0] if end == (p, q) else YN[1], choices=list(YN))
    S["ref"] = ["沿兩個方向各走一次，最後的位置與先走哪一個方向無關；比較終點與 C 點的坐標。"]


def _read_points(S, r, k, names, extent):
    # Distinct points alone are insufficient: neighboring labels can hide
    # two mathematically distinct points on a student's phone.
    while True:
        pts = _distinct_points(r, k, -extent, extent)
        if all(max(abs(x-u),abs(y-v))>=3 for i,(x,y) in enumerate(pts) for u,v in pts[:i]):
            break
    S["visual"] = _plane(list(zip(names, pts)), (-extent - 1, extent + 1, -extent - 1, extent + 1))
    for n, (x, y) in zip(names, pts):
        _pair_part(S, n, x, y)
    S["ref"] = ["由該點先找 x 軸上的位置，再找 y 軸上的位置，寫成 (x,y)。"]


def _o9(S, r):
    S["prompt"] = "坐標平面上有 P、Q、R、S、T、U 六點，寫出它們的坐標。"
    _read_points(S, r, 6, "PQRSTU", 6)


def _o10(S, r):
    S["prompt"] = "坐標平面上有 A、B、C、D、E 五點，則依序寫出各點的坐標。"
    _read_points(S, r, 5, "ABCDE", 6)


def _forward(S, r, labels):
    x0, y0 = _nz(r, -4, 5), _nz(r, -4, 5)
    steps = [[(r.choice("左右"), r.randint(1, 5))], [(r.choice("上下"), r.randint(1, 5))],
             [(r.choice("左右"), r.randint(1, 5)), (r.choice("上下"), r.randint(1, 5))]]
    S["prompt"] = f"坐標平面上有一點 {tex(f'A({x0},{y0})')}，\n" + "\n".join(
        f"({i}) 若從 A 點出發，{_move_text(mv)}，" + (f"到達 {lb} 點，則 {lb} 點的坐標為何？" if len(mv) == 1
                                                      else f"最後到達 {lb} 點，則 {lb} 點的坐標為何？")
        for i, (mv, lb) in enumerate(zip(steps, labels), 1))
    for mv, lb in zip(steps, labels):
        _pair_part(S, lb, *_walk((x0, y0), mv))
    S["ref"] = ["向右、向上為加，向左、向下為減；逐步改變 x 或 y 坐標。"]


def _o11(S, r):
    _forward(S, r, "BCD")


def _two_step(r, first):
    a, b = r.randint(1, 7), r.randint(1, 7)
    h, v = (r.choice("左右"), a), (r.choice("上下"), b)
    return [h, v] if first == "h" else [v, h]


def _o12(S, r):
    p = (_nz(r, -6, 6), _nz(r, -6, 6))
    mv = _two_step(r, r.choice("hv"))
    S["prompt"] = f"坐標平面上有一點 {tex(f'P({p[0]},{p[1]})')}，若從 P 點出發，先{_move_text(mv)}，最後到達 Q 點，則 Q 點的坐標為何？"
    _pair_part(S, "Q 點", *_walk(p, mv))
    S["ref"] = ["依序改變坐標：左右移動改變 x，上下移動改變 y。"]


def _inverse(S, r, first, names):
    end = (_nz(r, -6, 6), _nz(r, -6, 6))
    mv = _two_step(r, first)
    start = (end[0] - (_walk((0, 0), mv)[0]), end[1] - (_walk((0, 0), mv)[1]))
    S["prompt"] = (f"坐標平面上有一點 {names[0]}，若從 {names[0]} 點出發，先{_move_text(mv)}，最後到達一點 "
                   f"{tex(f'{names[1]}({end[0]},{end[1]})')}，則 {names[0]} 點的坐標為何？")
    _pair_part(S, f"{names[0]} 點", *start)
    S["ref"] = ["把移動反過來做：從終點往相反方向走回去。"]


def _o13(S, r):
    _inverse(S, r, "h", "EF")


def _o14(S, r):
    _inverse(S, r, "v", "RS")


def _o15(S, r):
    names = r.sample(PIECES, 5)          # given, given, asked, asked, the one on the x-axis
    for _ in range(5000):
        ox, oy = r.randint(3, 6), r.randint(2, 4)
        xs = lambda: r.randint(1 - ox, 9 - ox)
        ys = lambda: _nz(r, 1 - oy, 6 - oy)
        pts = [(xs(), ys()) for _ in range(4)] + [(xs(), 0)]
        g1, g2 = pts[0], pts[1]
        if len(set(pts)) == 5 and g1[0] != g2[0] and g1[1] != g2[1]:
            break
    else:
        raise ValueError("board_unavailable")
    shown = [(n, (x + ox, y + oy)) for n, (x, y) in zip(names, pts)]
    r.shuffle(shown)
    S["visual"] = _plane(shown, (0, 10, 0, 7), axes=False)
    S["prompt"] = (f"右圖是象棋的部分棋盤圖，每個格點可放一顆棋子。如果將它看成是一個坐標平面（圖中不畫出原點與坐標軸，"
                   f"請由已知的棋子位置推得），已知{names[0]}、{names[1]}二顆棋子的坐標分別為 "
                   f"{tex(f'({g1[0]},{g1[1]})')}、{tex(f'({g2[0]},{g2[1]})')}，回答下列問題：\n"
                   f"(1) {names[2]}的坐標為何？{names[3]}的坐標為何？\n(2) 哪一顆棋子在 x 軸上？其坐標為何？")
    _pair_part(S, f"{names[2]}的坐標", *pts[2])
    _pair_part(S, f"{names[3]}的坐標", *pts[3])
    _part(S, "sel", "在 x 軸上的棋子", names[4], choices=sorted(names))
    _pair_part(S, "該棋子的坐標", *pts[4])
    S["ref"] = ["先用兩顆已知棋子的位置找出原點的位置，再由格點數出各棋子的坐標；y 坐標為 0 的棋子在 x 軸上。"]


def _o16(S, r):
    for _ in range(5000):
        ox, oy = r.randint(3, 5), r.randint(3, 4)
        extra = r.choice((1, 2))
        coords = [(0, 0), (r.randint(1 - ox, 9 - ox), _nz(r, 1 - oy, 7 - oy)),
                  (r.randint(1 - ox, 9 - ox), _nz(r, 1 - oy, 7 - oy)), (r.randint(1 - ox, 9 - ox), _nz(r, 1 - oy, 7 - oy))]
        coords += [(r.randint(1 - ox, 9 - ox), 0) for _ in range(extra)]
        if len(set(coords)) == len(coords):
            break
    else:
        raise ValueError("map_unavailable")
    order = list(range(len(coords)))
    r.shuffle(order)
    names = r.sample(PLACES, len(coords))
    letter = {i: LABELS[k] for k, i in enumerate(order)}
    S["visual"] = _plane([(letter[i], (x + ox, y + oy)) for i, (x, y) in enumerate(coords)], (0, 10, 0, 8), axes=False)
    legend = "、".join(f"{letter[i]} 是{names[i]}" for i in sorted(range(len(coords)), key=lambda i: letter[i]))
    g = coords[1]
    S["prompt"] = (f"下圖是某風景區的部分平面圖，圖中的地點{legend}。如果將它看成是一個坐標平面，設{names[0]}的坐標為 "
                   f"{tex('(0,0)')}、{names[1]}的坐標為 {tex(f'({g[0]},{g[1]})')}，回答下列問題：\n"
                   f"(1) {names[2]}的坐標為何？\n(2) {names[3]}的坐標為何？\n(3) 哪些地點在 x 軸上？（可複選）")
    _pair_part(S, f"{names[2]}的坐標", *coords[2])
    _pair_part(S, f"{names[3]}的坐標", *coords[3])
    choices = [{"label": letter[i], "text": names[i]} for i in sorted(range(len(coords)), key=lambda i: letter[i])]
    on_axis = sorted(letter[i] for i, (_, y) in enumerate(coords) if y == 0)
    _part(S, "labels", "在 x 軸上的地點", ",".join(on_axis), choices=choices)
    S["ref"] = ["先由兩個已知地點求出原點與單位長，再數各地點的坐標；y 坐標為 0 的地點都在 x 軸上（包含原點）。"]


def _classified(r, cats, labels):
    pts = []
    for cat in cats:
        mx, sx = _mag(r)
        my, sy = _mag(r)
        if cat == "x軸":
            pts.append(((mx * r.choice((-1, 1)), sx), (F(0), "int")))
        elif cat == "y軸":
            pts.append(((F(0), "int"), (my * r.choice((-1, 1)), sy)))
        else:
            q = QUADS.index(cat)
            sgn = ((1, 1), (-1, 1), (-1, -1), (1, -1))[q]
            pts.append(((mx * sgn[0], sx), (my * sgn[1], sy)))
    text = "、".join(tex(f"{n}({_show(x, sx)},{_show(y, sy)})") for n, ((x, sx), (y, sy)) in zip(labels, pts))
    return pts, text


def _locate(S, r, cats, labels, stem):
    pts, text = _classified(r, cats, labels)
    S["prompt"] = stem + text + "。"
    for n, ((x, _), (y, _)) in zip(labels, pts):
        _part(S, "quad", f"{n} 點", _loc(x, y), choices=list(LOCATIONS))
    S["ref"] = ["兩坐標皆不為 0 時，由正負號判斷象限；有一坐標為 0 時，點在坐標軸上。"]


def _o17(S, r):
    cats = list(LOCATIONS)
    r.shuffle(cats)
    _locate(S, r, cats, "ABCDEF", "判別下列各點分別在哪一象限內或哪一坐標軸上？")


def _spread(r, k, minimum):
    while True:
        cats = [r.choice(LOCATIONS) for _ in range(k)]
        if len(set(cats)) >= minimum and ("x軸" in cats or "y軸" in cats):
            return cats


def _o18(S, r):
    _locate(S, r, _spread(r, 6, 4), "GHIJKL", "判別下列各點分別在哪一象限內或哪一坐標軸上？")


def _o27(S, r):
    _locate(S, r, _spread(r, 8, 5), "ABCDEFGH", "判別下列各點分別在哪一象限內或哪一坐標軸上？")


# signed-expression machinery: a coordinate expression is usable only when its sign
# is the same for every magnitude consistent with the given signs of the variables.
_EXPR = [
    ("{u}", lambda u, w: u), ("{w}", lambda u, w: w), ("-{u}", lambda u, w: -u), ("-{w}", lambda u, w: -w),
    ("|{u}|", lambda u, w: abs(u)), ("|{w}|", lambda u, w: abs(w)),
    ("{u}{w}", lambda u, w: u * w), ("-{u}{w}", lambda u, w: -u * w),
    ("{u}^2{w}", lambda u, w: u * u * w), ("{u}{w}^2", lambda u, w: u * w * w),
    ("-{w}^2", lambda u, w: -w * w), ("-{u}^2", lambda u, w: -u * u),
    ("\\frac{{{u}}}{{{w}}}", lambda u, w: F(u) / w), ("\\frac{{{w}}}{{{u}}}", lambda u, w: F(w) / u),
    ("{u}-{w}", lambda u, w: u - w), ("{w}-{u}", lambda u, w: w - u),
]
_SIMPLE = [0, 1, 2, 3, 4, 5, 6, 7, 10, 11]      # no ratios / differences
_ADVANCED = [6, 7, 8, 9, 12, 13, 14, 15]         # products, ratios, differences


def _expr_sign(fn, su, sw):
    seen = set()
    for m1 in (1, 2, 5):
        for m2 in (1, 3, 7):
            v = fn(F(su * m1), F(sw * m2))
            seen.add(1 if v > 0 else -1 if v < 0 else 0)
    return seen.pop() if len(seen) == 1 and seen != {0} else None


def _derived(r, su, sw, pool, names):
    u, w = names
    for _ in range(500):
        picks = [_EXPR[i] for i in r.sample(pool, 2)]
        signs = [_expr_sign(fn, su, sw) for _, fn in picks]
        if None not in signs:
            texts = [t.format(u=u, w=w) for t, _ in picks]
            return texts, signs
    raise ValueError("expression_unavailable")


def _sign_loc(s1, s2):
    return _loc(s1, s2)


def _o19(S, r):
    q = r.randrange(4)
    su, sw = ((1, 1), (-1, 1), (-1, -1), (1, -1))[q]
    pts = [_derived(r, su, sw, list(range(len(_EXPR))), "st") for _ in range(2)]
    (b_t, b_s), (c_t, c_s) = pts
    S["prompt"] = (f"已知 {tex('A(s,t)')} 在{QUADS[q]}內，則：\n(1) s 是正數或負數？t 是正數或負數？\n"
                   f"(2) {tex(f'B({b_t[0]},{b_t[1]})')}、{tex(f'C({c_t[0]},{c_t[1]})')} 分別在哪一象限內？")
    _part(S, "sel", "s", SIGNS[0] if su > 0 else SIGNS[1], choices=list(SIGNS))
    _part(S, "sel", "t", SIGNS[0] if sw > 0 else SIGNS[1], choices=list(SIGNS))
    _part(S, "quad", "B 點", _sign_loc(*b_s), choices=list(QUADS))
    _part(S, "quad", "C 點", _sign_loc(*c_s), choices=list(QUADS))
    S["ref"] = ["先由 A 所在象限判斷 s、t 的正負，再逐一判斷每個坐標的正負。"]


def _derived_stem(S, r, names, pool, count, prefix, outs):
    q = r.randrange(4)
    su, sw = ((1, 1), (-1, 1), (-1, -1), (1, -1))[q]
    u, w = names
    pts = [_derived(r, su, sw, pool, names) for _ in range(count)]
    shown = "、".join(tex(f"{n}({t[0]},{t[1]})") for n, (t, _) in zip(outs, pts))
    S["prompt"] = f"已知 {tex(f'{prefix}({u},{w})')} 在{QUADS[q]}內，則 {shown} 分別在哪一象限內？"
    for n, (_, sg) in zip(outs, pts):
        _part(S, "quad", f"{n} 點", _sign_loc(*sg), choices=list(QUADS))
    S["ref"] = ["先由所在象限判斷兩個字母的正負，再判斷各坐標的正負。"]


def _o20(S, r):
    _derived_stem(S, r, "ab", _SIMPLE, 2, "P", "QR")


def _o28(S, r):
    _derived_stem(S, r, "ab", _ADVANCED, 2, "P", "QR")


def _o21(S, r):
    p, q = r.sample([v for v in range(-7, 8) if v], 2)
    x, y = (p, q) if r.random() < .5 else (q, p)
    S["prompt"] = f"「A 點的位置在 {tex(f'({p},{q})')}，則 A 點的 x 坐標為 {x}、y 坐標為 {y}」這個說法是否正確？"
    _part(S, "sel", "說法是否正確", YN[0] if (x, y) == (p, q) else YN[1], choices=list(YN))
    S["ref"] = ["數對 (a,b) 中，第一個數是 x 坐標，第二個數是 y 坐標。"]


def _o22(S, r):
    mv = [(r.choice("左右"), r.randint(1, 6)), (r.choice("上下"), r.randint(1, 6))]
    end = _walk((0, 0), mv)
    claim = end
    roll = r.random()
    if roll < .35:
        claim = (end[1], end[0])
    elif roll < .6:
        claim = (-end[0], end[1])
    elif roll < .8:
        claim = (end[0], -end[1])
    S["prompt"] = f"「從原點先{_move_text(mv)}，會到達點 {tex(f'P({claim[0]},{claim[1]})')}」這個說法是否正確？"
    _part(S, "sel", "說法是否正確", YN[0] if claim == end else YN[1], choices=list(YN))
    S["ref"] = ["依序模擬移動：向左為 x 減，向右為 x 加，向上為 y 加，向下為 y 減。"]


def _o23(S, r):
    while True:
        ys = [F(r.randint(-12, 12), r.choice((1, 2))) for _ in range(3)]
        if len({abs(y) for y in ys}) == 3:
            break
    pts = [(F(r.randint(-12, 12), r.choice((1, 2))), y) for y in ys]
    nearest = min(range(3), key=lambda i: abs(pts[i][1]))
    claim = nearest if r.random() < .5 else r.choice([i for i in range(3) if i != nearest])
    shown = "、".join(tex(f"{n}({_t(x)},{_t(y)})") for n, (x, y) in zip("ABC", pts))
    S["prompt"] = f"「坐標平面上 {shown} 三點中，{'ABC'[claim]} 點與 x 軸的距離最近」這個說法是否正確？"
    _part(S, "sel", "說法是否正確", YN[0] if claim == nearest else YN[1], choices=list(YN))
    S["ref"] = ["點到 x 軸的距離是 y 坐標的絕對值，比較三點的 |y|。"]


def _o24(S, r):
    if r.random() < .4:
        x, y = (0, _nz(r, -9, 9)) if r.random() < .5 else (_nz(r, -9, 9), 0)
    else:
        x, y = _nz(r, -9, 9), _nz(r, -9, 9)
    true_loc = _loc(x, y)
    claim = true_loc if (true_loc in QUADS and r.random() < .5) else r.choice([q for q in QUADS if q != true_loc])
    S["prompt"] = f"「{tex(f'R({x},{y})')} 在坐標平面的{claim}」這個說法是否正確？"
    _part(S, "sel", "說法是否正確", YN[0] if claim == true_loc else YN[1], choices=list(YN))
    S["ref"] = ["兩個坐標都不是 0 才在象限內；有一個坐標是 0 則在坐標軸上，不屬於任何象限。"]


def _o25(S, r):
    read = _distinct_points(r, 4, -6, 6, forced_axes=False)
    plot = _distinct_points(r, 6, -8, 8)
    S["visual"] = _plane(list(zip("PQRS", read)), (-7, 7, -7, 7))
    S["prompt"] = ("回答下列問題：\n(1) 坐標平面上有 P、Q、R、S 四點，寫出它們的坐標。\n(2) 在坐標平面上，標出 "
                   + "、".join(tex(f"{n}({x},{y})") for n, (x, y) in zip("ABCDEF", plot)) + " 這六點。")
    for n, (x, y) in zip("PQRS", read):
        _pair_part(S, f"{n} 點", x, y)
    S["plot"] = dict(kind="coordinate_point_plot", points=[(n, F(x), F(y)) for n, (x, y) in zip("ABCDEF", plot)],
                     visual=_canvas((-9, 9, -9, 9)), part="(2)")
    S["ref"] = ["(1) 由格點先讀 x 坐標、再讀 y 坐標；(2) 從原點出發，依 x、y 坐標找到各點並標上字母。"]


def _o26(S, r):
    p = (_nz(r, -6, 6), _nz(r, -6, 6))
    m1 = [(r.choice("上下"), r.randint(1, 6)), (r.choice("左右"), r.randint(1, 8))]
    q = _walk(p, m1)
    m2 = [(r.choice("上下"), r.randint(1, 6)), (r.choice("左右"), r.randint(1, 8))]
    rr = (q[0] - _walk((0, 0), m2)[0], q[1] - _walk((0, 0), m2)[1])
    S["prompt"] = (f"回答下列問題：\n(1) 坐標平面上有一點 {tex(f'P({p[0]},{p[1]})')}。若從 P 點出發，先{_move_text(m1)}，最後到達 Q 點，"
                   f"則 Q 點的坐標為何？\n(2) 承(1)，若從 R 點出發，先{_move_text(m2)}，最後也到達 Q 點，則 R 點的坐標為何？")
    _pair_part(S, "Q 點", *q)
    _pair_part(S, "R 點", *rr)
    S["ref"] = ["(1) 依序改變坐標；(2) 從 Q 點把 R 的移動反過來走回去。"]


def _o29(S, r):
    p, q = r.sample([v for v in range(-8, 9) if v], 2)
    names = ("小妍", "小翊", "小美")
    truths = []

    def t_coord():
        x, y = (p, q) if r.random() < .5 else (q, p)
        return f"A 點的 x 坐標是 {x}、y 坐標是 {y}", (x, y) == (p, q), "數對的第一個數是 x 坐標、第二個數是 y 坐標。"

    def t_dist():
        d = abs(q) if r.random() < .5 else abs(p)
        return f"A 點到 x 軸的距離是 {d}", d == abs(q), "到 x 軸的距離是 y 坐標的絕對值。"

    def t_quad():
        k = _loc(p, q) if r.random() < .5 else r.choice(QUADS)
        return f"A 點在{k}", k == _loc(p, q), "由 x、y 坐標的正負判斷象限。"

    def t_walk():
        h, v = r.choice("左右"), r.choice("上下")
        end = _walk((0, 0), [(h, abs(p)), (v, abs(q))])
        return (f"從原點先向{h}走 {abs(p)} 單位，再向{v}走 {abs(q)} 單位會到 A 點", end == (p, q),
                "向右、向上為正方向，向左、向下為負方向。")

    chosen = r.sample([t_coord, t_dist, t_quad, t_walk], 3)
    claims = [fn() for fn in chosen]
    S["prompt"] = (f"{names[0]}、{names[1]}和{names[2]}對於「坐標平面上一點 {tex(f'A({p},{q})')}」的說法如下。" +
                   "".join(f"\n{n}：{c[0]}。" for n, c in zip(names, claims)) + "\n判斷他們的說法是否正確，並說明你的理由。")
    for n, (_, ok, _) in zip(names, claims):
        _part(S, "sel", f"{n}的說法是否正確", YN[0] if ok else YN[1], choices=list(YN))
        truths.append(ok)
    S["ungraded"] = [dict(part="說明理由", kind="written_reason", graded=False,
                          reason="no_written_explanation_grader")]
    S["ref"] = [f"{n}：{'正確' if ok else '錯誤'}。{why}" for n, (_, ok, why) in zip(names, claims)]


_BUILDERS = {1: _d1, 2: _d2, 3: _d3, 4: _o4, 5: _o5, 6: _o6, 7: _o7, 8: _o8, 9: _o9, 10: _o10, 11: _o11, 12: _o12,
             13: _o13, 14: _o14, 15: _o15, 16: _o16, 17: _o17, 18: _o18, 19: _o19, 20: _o20, 21: _o21, 22: _o22,
             23: _o23, 24: _o24, 25: _o25, 26: _o26, 27: _o27, 28: _o28, 29: _o29}

# --------------------------------------------------------- part/answer contract
_KIND = {
    "num": ("rational_checker", "numeric_exact"),
    "pair": ("coordinate_pair_checker", "coordinate_pair_equivalence"),
    "sel": ("text_short_checker", "normalized_string"),
    "quad": ("quadrant_checker", "quadrant_equivalence"),
    "labels": ("text_short_checker", "normalized_string"),
}


def _contract_part(index, p):
    checker, equivalence = _KIND[p["kind"]]
    part = dict(key=f"part_{index}", label=p["label"], checker=checker, checker_key=checker, equivalence_type=equivalence)
    if p["kind"] in {"sel", "quad"}:
        part.update(input_type="select", choices=list(p["choices"]))
    if p["kind"] == "labels":
        part.update(input_type="multi_select", choices=list(p["choices"]), required_form="junior_option_label_set")
    if p["example"]:
        part["answer_format_example"] = p["example"]
    return part


def generate(order, seed):
    if order not in ORDERS:
        raise ValueError("unrecognized_source_position")
    S = _new()
    _BUILDERS[order](S, Random(f"kx1down21:{order}:{seed}"))
    return _finish_drawing(order, S) if order in UNGRADED_ORDERS or order == 1 else _finish(order, S)


def _plot_spec(S):
    plot = S["plot"]
    if plot["kind"] == "number_line":
        return {"drawing_type": "number_line", "axis_range": plot["axis"],
                "points": [{"label": n, "value": _n(v), "latex": t} for (n, v, _), t in zip(plot["points"], plot["tex"])],
                "required_elements": ["number_line", "origin", "labelled_points"]}
    x0, x1, y0, y1 = (plot["visual"]["axis_range"][k] for k in ("x_min", "x_max", "y_min", "y_max"))
    return {"drawing_type": "coordinate_point_plot",
            "points": [{"label": n, "x": _n(x), "y": _n(y)} for n, x, y in plot["points"]],
            "axis_range": {"x_min": x0, "x_max": x1, "y_min": y0, "y_max": y1},
            "required_elements": ["x_axis", "y_axis", "labelled_points"]}


def _finish_drawing(order, S):
    """Pure plotting parent: no grader exists, so the payload is an ungraded reference component."""
    spec = _plot_spec(S)
    stem = S["prompt"]
    unsupported = f"{spec['drawing_type']}_evaluator_not_implemented"
    return dict(question_text=stem, question=stem, correct_answer=spec, answer=spec, answer_type="drawing",
                presentation_mode="canvas", component_id=anchor(order), problem_type_id=mastery_for(order),
                source_kind=stage(order), variation_available=True, handwriting_allowed=True, graded=False,
                grading_status=f"reference_only:{unsupported}", expected_drawing_spec=spec,
                visual_spec=S["plot"]["visual"], reference_solution=S["ref"],
                answer_contract=dict(answer_type="drawing", presentation_mode="canvas",
                                     checker="free_response_drawing_checker", checker_key="free_response_drawing_checker",
                                     equivalence_type="drawing_equivalence", expected_drawing_spec=spec, graded=False,
                                     reference_only=True, unsupported_reason=unsupported))


def _finish(order, S):
    parts = [_contract_part(i, p) for i, p in enumerate(S["parts"], 1)]
    answers = {c["key"]: p["value"] for c, p in zip(parts, S["parts"])}
    stem = S["prompt"]
    payload = dict(question_text=stem, question=stem, correct_answer=answers, answer=answers, answer_type="multi_part",
                   presentation_mode="multiple_inputs", component_id=anchor(order), problem_type_id=mastery_for(order),
                   source_kind=stage(order), variation_available=True, handwriting_allowed=True,
                   reference_solution=S["ref"],
                   answer_contract=dict(answer_type="multi_part", checker="multi_part_answer_checker", parts=parts,
                                        presentation_mode="multiple_inputs"))
    if S["visual"]:
        payload["visual_spec"] = S["visual"]
    ungraded = list(S["ungraded"])
    if S["plot"]:
        spec = _plot_spec(S)
        ungraded.append(dict(part=S["plot"]["part"], kind="coordinate_point_plot", graded=False,
                             reason="coordinate_point_plot_evaluator_not_implemented",
                             visual_spec=S["plot"]["visual"], expected_drawing_spec=spec))
    if S["plot"] and S["visual"] and S["visual"].get("kind") == "coordinate_plane":
        given = S["visual"]
        blank = S["plot"]["visual"]["axis_range"]
        payload["visual_spec"] = dict(kind="coordinate_plane_multi_figure", render_required=True,
            diagram_role="junior_coordinate_practice_pair", scale_mode="cartesian_equal_units", figures=[
                dict(id="given", label="(1)", fixed_range=True, x_range=given["x_range"], y_range=given["y_range"],
                     point_only_question=True, points=given["points"], lines=[]),
                dict(id="draw", label="(2)", fixed_range=True, x_range=[blank["x_min"], blank["x_max"]],
                     y_range=[blank["y_min"], blank["y_max"]], blank_drawing_plane=True, points=[], lines=[]),
            ])
        payload["answer_instruction"] = "作圖請在下方第 (2) 圖完成；自動評分只檢查填答欄。"
    if ungraded:
        payload["ungraded_components"] = ungraded
        payload["needs_drawing_review"] = True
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
    """Formal parents only; diagnostics may be present in the scope but never enter the catalog."""
    matched = {}
    for row in rows:
        order = reviewed_order(row)
        if order is None or order in matched:
            return {}
        matched[order] = row.id
    if set(matched) - set(DIAGNOSTICS) != set(FORMAL):
        return {}
    return {anchor(i): dict(textbook_example_id=matched[i], source_anchor_id=anchor(i), skill_id=skill_for(i),
                            operation=f"junior_kx_1down_21_src{i:02}", mastery_type=mastery_for(i), stage=stage(i),
                            worksheet_order=i - 24 if i in ASSESSMENT else None, graded=i not in UNGRADED_ORDERS,
                            needs_drawing_review=i in UNGRADED_ORDERS | UNGRADED_COMPONENT_ORDERS)
            for i in sorted(FORMAL)}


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
