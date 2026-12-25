"""Kangxuan 1-down 2-1 PENDING candidate: oracle, variation, answer, drawing-scope and contract tests.

Every oracle re-derives the expected answer from the *rendered* stem and generated figure
(Fraction / sympy), never from generator internals.  Pure plotting parents (orders 6, 7 and the
number-line diagnostic 1) have no real grader in ``drawing_answer_analysis_service``; those tests
assert they are explicitly ungraded reference components rather than claimed-graded plots.
"""
import importlib
import json
import re
from collections import Counter
from fractions import Fraction as F
from types import SimpleNamespace
from unittest.mock import patch

import pytest
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application

from core import junior_kangxuan_1down_21_candidate as c
from core.checkers.multi_part_answer_checker import check_multi_part_answer

X, Y = sp.symbols("x y")
T = standard_transformations + (implicit_multiplication_application,)
SEEDS = range(20)
OTHER_VOLUME_MODULES = ("11", "12", "13", "14", "21", "22", "23", "24", "31", "32", "33",
                        "1down_11", "1down_12", "1down_13", "1down_22")
DRAWING_PAYLOADS = {1, 6, 7}
QUADS = ("第一象限", "第二象限", "第三象限", "第四象限")


# ------------------------------------------------------------------- parsing helpers
def segs(text):
    return re.findall(r"\\\((.*?)\\\)", text)


def val(s):
    s = s.strip()
    m = re.fullmatch(r"(-?)(\d*)\\frac\{(\d+)\}\{(\d+)\}", s)
    if m:
        v = F(int(m.group(2) or 0)) + F(int(m.group(3)), int(m.group(4)))
        return -v if m.group(1) else v
    return F(s)


def labelled_point(s):
    m = re.fullmatch(r"(\w)\((.+?),(.+?)\)", s.strip())
    return m.group(1), val(m.group(2)), val(m.group(3))


def point_of(s):
    m = re.fullmatch(r"\((.+?),(.+?)\)", s.strip())
    return val(m.group(1)), val(m.group(2))


def line_of(s):
    lhs, rhs = s.split("=")
    e = parse_expr(lhs, transformations=T)
    return F(str(e.coeff(X))), F(str(e.coeff(Y))), val(rhs)


def loc(x, y):
    if x and y:
        return QUADS[0 if x > 0 and y > 0 else 1 if x < 0 < y else 2 if x < 0 else 3]
    return "x軸" if x else "y軸"


def moves(text):
    return [(d, int(k)) for d, k in re.findall(r"向([上下左右])走 (\d+) 單位", text)]


def displacement(mv):
    dx = dy = 0
    for d, k in mv:
        dx += {"左": -k, "右": k}.get(d, 0)
        dy += {"上": k, "下": -k}.get(d, 0)
    return dx, dy


def eval_expr(text, names, values):
    t = re.sub(r"\\frac\{(.*?)\}\{(.*?)\}", r"((\1)/(\2))", text)
    t = re.sub(r"(?<=[a-z\d)])(?=[a-z(])", "*", t).replace("^", "**")
    t = re.sub(r"\|(.*?)\|", r"abs(\1)", t)
    return eval(t, {"abs": abs}, dict(zip(names, values)))


def sign_loc(text1, text2, names, su, sw):
    seen = set()
    for m1 in (1, 2, 5):
        for m2 in (1, 3, 7):
            vals = (F(su * m1), F(sw * m2))
            x, y = eval_expr(text1, names, vals), eval_expr(text2, names, vals)
            assert x and y, (text1, text2)
            seen.add(loc(x, y))
    assert len(seen) == 1, f"indeterminate quadrant for {text1}, {text2}"
    return seen.pop()


def grade(p, values):
    return check_multi_part_answer(values, p["correct_answer"], answer_contract=p["answer_contract"])["is_correct"]


def wrong_value(part, answer):
    if part.get("required_form") == "junior_option_label_set":
        return "Z"
    if part.get("choices"):
        return next(v for v in part["choices"] if v != answer)
    return "(99,99)" if part["checker"] == "coordinate_pair_checker" else "999999"


# ----------------------------------------------------------------- per-order oracles
def visual_points(p):
    visual = p["visual_spec"]
    points = visual["figures"][0]["points"] if visual.get("diagram_role") == "junior_coordinate_practice_pair" else visual["points"]
    return {q["label"]: (F(str(q["x"])), F(str(q["y"]))) for q in points}


def oracle_1(p, text):                       # number-line diagnostic (reference only)
    spec = p["expected_drawing_spec"]
    assert spec["drawing_type"] == "number_line"
    items = [labelled_point(f"{s[0]}({s[1:].strip('()')},0)") for s in segs(text)]
    for q, item in zip(spec["points"], segs(text)):
        n, v = item[0], val(item[2:-1])
        assert q["label"] == n and F(q["value"]) == v
        assert spec["axis_range"]["min"] < v < spec["axis_range"]["max"]
    assert items and p["visual_spec"]["kind"] == "number_line_canvas"


def oracle_2(p, ans, text):
    a, b, c0 = line_of(segs(text)[0])
    options = {k: (int(x), int(y)) for k, x, y in re.findall(r"([A-L]) x=(-?\d+)、y=(-?\d+)", text)}
    right = ",".join(k for k, (x, y) in sorted(options.items()) if a * x + b * y == c0)
    assert ans["part_1"] == right and 1 <= len(right.split(",")) <= len(options)
    contract = p["answer_contract"]["parts"][0]
    assert contract["required_form"] == "junior_option_label_set"
    assert {d["label"]: d["text"] for d in contract["choices"]} == {k: f"x={x}、y={y}" for k, (x, y) in options.items()}
    assert grade(p, {"part_1": ",".join(reversed(right.split(",")))})   # order of ticks is irrelevant


def oracle_3(p, ans, text):
    systems = re.findall(r"\\begin\{cases\}(.*?)\\\\(.*?)\\end\{cases\}", text)
    assert len(systems) == 2
    for i, (e1, e2) in enumerate(systems):
        l1, l2 = line_of(e1), line_of(e2)
        s = sp.solve([l1[0] * X + l1[1] * Y - l1[2], l2[0] * X + l2[1] * Y - l2[2]], [X, Y], dict=True)
        assert len(s) == 1
        assert F(ans[f"part_{2 * i + 1}"]) == F(str(s[0][X])) and F(ans[f"part_{2 * i + 2}"]) == F(str(s[0][Y]))


def oracle_4(p, ans, text):
    pts = visual_points(p)
    assert len(pts) == 3 and set(ans.values()) == {f"({int(x)},{int(y)})" for x, y in pts.values()}
    for part in p["answer_contract"]["parts"]:
        x, y = pts[part["label"]]
        assert ans[part["key"]] == f"({int(x)},{int(y)})" and 1 <= x and 1 <= y


def oracle_5(p, ans, text):
    _, x, y = labelled_point("P" + segs(text)[0])
    assert [F(ans[f"part_{i}"]) for i in (1, 2, 3, 4)] == [x, y, abs(y), abs(x)]


def oracle_plot(p, text, shapes):
    spec = p["expected_drawing_spec"]
    assert spec["drawing_type"] == "coordinate_point_plot" and p["graded"] is False
    assert p["grading_status"].startswith("reference_only:") and p["answer_contract"]["reference_only"]
    assert p["answer_type"] == "drawing" and p["visual_spec"]["kind"] == "cartesian_canvas"
    listed = [labelled_point(s) for s in segs(text)]
    assert [(q["label"], F(q["x"]), F(q["y"])) for q in spec["points"]] == listed
    ar = spec["axis_range"]
    assert all(ar["x_min"] <= x <= ar["x_max"] and ar["y_min"] <= y <= ar["y_max"] for _, x, y in listed)
    assert sum(1 for _, x, y in listed if y == 0) == 1 and sum(1 for _, x, y in listed if x == 0) == 1
    assert sum(1 for _, x, y in listed if x.denominator > 1 or y.denominator > 1) == 1


def oracle_6(p, text):
    oracle_plot(p, text, None)
    assert any(labelled_point(s)[1].denominator > 1 for s in segs(text))


def oracle_7(p, text):
    oracle_plot(p, text, None)
    assert any(labelled_point(s)[2].denominator > 1 for s in segs(text))


def oracle_8(p, ans, text):
    _, px, qy = labelled_point(segs(text)[0])
    mv = moves(text)
    assert len(mv) == 2 and {mv[0][0], mv[1][0]} & set("上下") and {mv[0][0], mv[1][0]} & set("左右")
    assert (ans["part_1"] == "是") == (displacement(mv) == (px, qy))


def read_points(p, ans, count):
    pts = visual_points(p)
    assert len(pts) == count
    assert {part["label"]: ans[part["key"]] for part in p["answer_contract"]["parts"]} == {
        n: f"({int(x)},{int(y)})" for n, (x, y) in pts.items()}
    assert any(y == 0 for _, y in pts.values()) and any(x == 0 for x, _ in pts.values())
    assert len(set(pts.values())) == count


def oracle_9(p, ans, text):
    read_points(p, ans, 6)


def oracle_10(p, ans, text):
    read_points(p, ans, 5)


def oracle_11(p, ans, text):
    x0, y0 = point_of(segs(text)[0][1:].strip())
    lines = [ln for ln in text.split("\n") if ln.startswith("(")]
    assert len(lines) == 3
    for i, ln in enumerate(lines, 1):
        dx, dy = displacement(moves(ln))
        assert ans[f"part_{i}"] == f"({int(x0 + dx)},{int(y0 + dy)})"


def oracle_12(p, ans, text):
    x0, y0 = point_of(segs(text)[0][1:])
    dx, dy = displacement(moves(text))
    assert ans["part_1"] == f"({int(x0 + dx)},{int(y0 + dy)})"
    assert len(moves(text)) == 2


def oracle_13(p, ans, text):
    ex, ey = point_of(segs(text)[0][1:])
    dx, dy = displacement(moves(text))
    assert ans["part_1"] == f"({int(ex - dx)},{int(ey - dy)})"


oracle_14 = oracle_13


def oracle_15(p, ans, text):
    vis = visual_points(p)
    n0, n1 = re.search(r"已知(.)、(.)二顆棋子", text).groups()
    g1, g2 = point_of(segs(text)[0]), point_of(segs(text)[1])
    o1 = (vis[n0][0] - g1[0], vis[n0][1] - g1[1])
    o2 = (vis[n1][0] - g2[0], vis[n1][1] - g2[1])
    assert o1 == o2
    coord = lambda n: (vis[n][0] - o1[0], vis[n][1] - o1[1])
    n2, n3 = re.search(r"\(1\) (.)的坐標為何？(.)的坐標為何？", text).groups()
    assert ans["part_1"] == f"({int(coord(n2)[0])},{int(coord(n2)[1])})" and ans["part_2"] == f"({int(coord(n3)[0])},{int(coord(n3)[1])})"
    on_x = [n for n in vis if coord(n)[1] == 0]
    assert len(on_x) == 1 and ans["part_3"] == on_x[0]
    assert ans["part_4"] == f"({int(coord(on_x[0])[0])},{int(coord(on_x[0])[1])})"
    v = p["visual_spec"]
    assert v["show_cartesian_axes"] is False and v["kind"] == "coordinate_plane" and len(vis) == 5
    assert all(len(label) == 1 for label in vis)                      # labels never carry coordinates
    assert sorted(p["answer_contract"]["parts"][2]["choices"]) == sorted(vis)


def oracle_16(p, ans, text):
    vis = visual_points(p)
    legend = re.search(r"圖中的地點(.+?)。如果", text).group(1)
    name_of = dict(re.findall(r"([A-Z]) 是([^、]+)", legend))
    letter_of = {v: k for k, v in name_of.items()}
    n0, n1 = re.search(r"設(.+?)的坐標為 .*?、(.+?)的坐標為", text).groups()
    origin = vis[letter_of[n0]]
    g = point_of(segs(text)[1])
    assert (vis[letter_of[n1]][0] - origin[0], vis[letter_of[n1]][1] - origin[1]) == g
    asked = re.findall(r"\(\d\) (.+?)的坐標為何？", text)
    for i, name in enumerate(asked, 1):
        x, y = vis[letter_of[name]]
        assert ans[f"part_{i}"] == f"({int(x - origin[0])},{int(y - origin[1])})"
    on_axis = sorted(k for k, (x, y) in vis.items() if y == origin[1])
    assert ans["part_3"] == ",".join(on_axis) and letter_of[n0] in on_axis and len(on_axis) >= 2
    assert {d["label"]: d["text"] for d in p["answer_contract"]["parts"][2]["choices"]} == name_of
    v = p["visual_spec"]
    assert v["show_cartesian_axes"] is False and all(len(label) == 1 for label in vis)
    assert not any(name in p["visual_spec"].get("title", "") for name in name_of.values())


def oracle_located(p, ans, text, minimum):
    pts = [labelled_point(s) for s in segs(text)]
    locs = [loc(x, y) for _, x, y in pts]
    for (n, _, _), want in zip(pts, locs):
        key = next(part["key"] for part in p["answer_contract"]["parts"] if part["label"] == f"{n} 點")
        assert ans[key] == want
    assert len(set(locs)) >= minimum and ({"x軸", "y軸"} & set(locs)) or minimum == 6


def oracle_17(p, ans, text):
    assert [ans[f"part_{i}"] for i in range(1, 7)] and len(segs(text)) == 6
    assert set(ans.values()) == {"第一象限", "第二象限", "第三象限", "第四象限", "x軸", "y軸"}
    oracle_located(p, ans, text, 6)


def oracle_18(p, ans, text):
    assert len(segs(text)) == 6
    oracle_located(p, ans, text, 4)


def oracle_27(p, ans, text):
    assert len(segs(text)) == 8
    oracle_located(p, ans, text, 5)


def given_signs(text):
    quad = re.search(r"在(第.象限)內", text).group(1)
    return ((1, 1), (-1, 1), (-1, -1), (1, -1))[QUADS.index(quad)]


def oracle_19(p, ans, text):
    su, sw = given_signs(text)
    assert segs(text)[0] == "A(s,t)"
    assert ans["part_1"] == ("正數" if su > 0 else "負數") and ans["part_2"] == ("正數" if sw > 0 else "負數")
    for key, s in (("part_3", segs(text)[1]), ("part_4", segs(text)[2])):
        _, e1, e2 = re.fullmatch(r"(\w)\((.+?),(.+?)\)", s).groups()
        assert ans[key] == sign_loc(e1, e2, ("s", "t"), su, sw)


def oracle_derived(p, ans, text):
    su, sw = given_signs(text)
    for key, s in (("part_1", segs(text)[1]), ("part_2", segs(text)[2])):
        _, e1, e2 = re.fullmatch(r"(\w)\((.+?),(.+?)\)", s).groups()
        assert ans[key] == sign_loc(e1, e2, ("a", "b"), su, sw)


oracle_20 = oracle_28 = oracle_derived


def oracle_21(p, ans, text):
    nums = [int(v) for v in re.findall(r"-?\d+", text)]
    pp, qq, x, y = nums[:4]
    assert (ans["part_1"] == "是") == ((x, y) == (pp, qq))


def oracle_22(p, ans, text):
    end = displacement(moves(text))
    claim = point_of(segs(text)[0][1:])
    assert (ans["part_1"] == "是") == (claim == end)


def oracle_23(p, ans, text):
    pts = dict((n, (x, y)) for n, x, y in map(labelled_point, segs(text)))
    claim = re.search(r"中，(.) 點與 x 軸的距離最近", text).group(1)
    nearest = min(pts, key=lambda n: abs(pts[n][1]))
    assert len({abs(y) for _, y in pts.values()}) == 3
    assert (ans["part_1"] == "是") == (claim == nearest)


def oracle_24(p, ans, text):
    _, x, y = labelled_point(segs(text)[0])
    claim = re.search(r"的(第.象限)」", text).group(1)
    assert (ans["part_1"] == "是") == (loc(x, y) == claim)


def oracle_25(p, ans, text):
    pts = visual_points(p)
    assert {part["label"]: ans[part["key"]] for part in p["answer_contract"]["parts"]} == {
        f"{n} 點": f"({int(x)},{int(y)})" for n, (x, y) in pts.items()}
    plot = [labelled_point(s) for s in segs(text)]
    assert len(plot) == 6
    comp = p["ungraded_components"]
    assert len(comp) == 1 and comp[0]["kind"] == "coordinate_point_plot" and comp[0]["graded"] is False
    assert [(q["label"], F(q["x"]), F(q["y"])) for q in comp[0]["expected_drawing_spec"]["points"]] == plot
    assert comp[0]["visual_spec"]["kind"] == "cartesian_canvas"
    assert any(y == 0 for _, _, y in plot) and any(x == 0 for _, x, _ in plot)


def oracle_26(p, ans, text):
    px, py = point_of(segs(text)[0][1:])
    first, second = text.split("(2)")
    q = tuple(a + b for a, b in zip((px, py), displacement(moves(first))))
    r = tuple(a - b for a, b in zip(q, displacement(moves(second))))
    assert ans["part_1"] == f"({int(q[0])},{int(q[1])})" and ans["part_2"] == f"({int(r[0])},{int(r[1])})"


def oracle_29(p, ans, text):
    pp, qq = point_of(segs(text)[0][1:])
    claims = re.findall(r"\n小.：(.+?)。", text)
    assert len(claims) == 3
    for i, claim in enumerate(claims, 1):
        if m := re.fullmatch(r"A 點的 x 坐標是 (-?\d+)、y 坐標是 (-?\d+)", claim):
            truth = (F(m.group(1)), F(m.group(2))) == (pp, qq)
        elif m := re.fullmatch(r"A 點到 x 軸的距離是 (\d+)", claim):
            truth = F(m.group(1)) == abs(qq)
        elif m := re.fullmatch(r"A 點在(第.象限)", claim):
            truth = m.group(1) == loc(pp, qq)
        else:
            m = re.fullmatch(r"從原點先向(.)走 (\d+) 單位，再向(.)走 (\d+) 單位會到 A 點", claim)
            truth = displacement([(m.group(1), int(m.group(2))), (m.group(3), int(m.group(4)))]) == (pp, qq)
        assert (ans[f"part_{i}"] == "是") == truth, claim
    comp = p["ungraded_components"]
    assert len(comp) == 1 and comp[0]["kind"] == "written_reason" and comp[0]["graded"] is False


ORACLES = {i: globals()[f"oracle_{i}"] for i in range(1, 30) if f"oracle_{i}" in globals()}


# ----------------------------------------------------------------------- structure tests
def test_pending_roundtrip_and_no_operation_collisions(tmp_path):
    from scripts.prepare_junior_kangxuan_1down_21_v3_candidate import prepare
    out = tmp_path / "pending"
    assert set(prepare(out)["blockers"]) == {"human_review_not_approved", "approved_revision_mismatch"}
    bundle = json.loads((out / "promotion_bundle.json").read_text(encoding="utf8"))
    assert set(bundle["operations"]) == set(c.OPERATIONS) and len(bundle["operations"]) == 26
    assert not set(bundle["operations"]) & set(c.DIAGNOSTIC_OPERATIONS)            # diagnostics never bundled
    assert bundle["review"]["status"] == "pending"
    assert len(c.ALL_OPERATIONS) == 29 and all(k.startswith("junior_kx_1down_21_") for k in c.ALL_OPERATIONS)
    assert len({c.mastery_for(i) for i in c.ALL_OPERATIONS.values()}) == 29
    modules = [importlib.import_module(f"core.junior_kangxuan_{n}_candidate") for n in OTHER_VOLUME_MODULES]
    taken = set().union(*(set(getattr(m, "OPERATIONS", {})) | set(getattr(m, "DIAGNOSTIC_OPERATIONS", {})) for m in modules))
    assert taken and not taken & set(c.ALL_OPERATIONS)
    assert c.DOMAIN_KEY not in {getattr(m, "DOMAIN_KEY", "") for m in modules}


def test_skill_stage_anchor_contract():
    rc, qd = c.RC, c.QD
    assert c.SKILLS == (rc, qd)
    assert [c.skill_for(i) for i in (1, 2, 3)] == [None] * 3
    assert {i for i in c.FORMAL if c.skill_for(i) == qd} == {17, 18, 19, 20, 24, 27, 28}
    assert {i for i in c.FORMAL if c.skill_for(i) == rc} == set(c.FORMAL) - {17, 18, 19, 20, 24, 27, 28}
    assert c.anchor(1) == "junior_high_math_jh_1_down_2-1_in_class_practice_001_001"
    assert c.anchor(6) == "junior_high_math_jh_1_down_2-1_example_001_006"
    assert c.anchor(24) == "junior_high_math_jh_1_down_2-1_in_class_practice_017_024"
    assert c.anchor(25) == "junior_high_math_jh_1_down_2-1_exercise_001_025"
    assert c.anchor(29) == "junior_high_math_jh_1_down_2-1_exercise_005_029"
    assert len({c.anchor(i) for i in c.ORDERS}) == 29
    assert [c.stage(i) for i in c.DIAGNOSTICS] == ["prerequisite"] * 3
    counts = Counter(c.stage(i) for i in c.FORMAL)
    assert (counts["basic"], counts["advanced"], counts["assessment"]) == (11, 10, 5) and len(c.FORMAL) == 26
    with pytest.raises(ValueError):
        c.anchor(30)
    with pytest.raises(ValueError):
        c.generate(30, 1)


def test_catalog_resolution_excludes_diagnostics():
    with patch.object(c, "reviewed_order", side_effect=lambda r: r.order):
        rows = [SimpleNamespace(id=21000 + i, order=i) for i in range(1, 30)]
        catalog = c.resolve_catalog(rows)
        assert len(catalog) == 26 and not any(c.anchor(i) in catalog for i in c.DIAGNOSTICS)
        assert len(c.resolve_catalog(rows[3:])) == 26                       # diagnostics optional in scope
        assert not c.resolve_catalog(rows[:-1]) and not c.resolve_catalog(rows + [rows[5]])
        assert not c.resolve_catalog([r for r in rows if r.order != 12])
        assert sorted(r["worksheet_order"] for r in catalog.values() if r["worksheet_order"]) == [1, 2, 3, 4, 5]
        assert all(r["operation"].startswith("junior_kx_1down_21_src") for r in catalog.values())
        assert {int(r["source_anchor_id"][-3:]) for r in catalog.values() if not r["graded"]} == {6, 7}
        assert {int(r["source_anchor_id"][-3:]) for r in catalog.values() if r["needs_drawing_review"]} == {6, 7, 25, 29}


@pytest.mark.parametrize("operation,order", [(k, v) for k, v in c.ALL_OPERATIONS.items() if v not in DRAWING_PAYLOADS])
def test_operation_twenty_seeds(operation, order):
    other = next(o for o in c.ALL_OPERATIONS if o != operation)
    seen = set()
    for seed in SEEDS:
        matrix = c.build(seed=seed, domain_operation=operation)
        assert c.validate(matrix)
        assert not c.validate(dict(matrix, domain_operation=other)) and not c.validate(dict(matrix, answer={"part_1": "999999"}))
        p = c.adapt(matrix, domain_operation=operation)
        assert p == c.generate(order, seed) and p["component_id"] == c.anchor(order)
        assert p["source_kind"] == c.stage(order) and p["variation_available"] and p["answer_type"] == "multi_part"
        assert p["problem_type_id"] == c.mastery_for(order)
        ans = p["correct_answer"]
        parts = p["answer_contract"]["parts"]
        assert [x["key"] for x in parts] == list(ans) and all(v != "" for v in ans.values())
        assert grade(p, ans), (order, seed, p)
        for part in parts:  # one field wrong, one field missing, one field empty
            assert not grade(p, dict(ans, **{part["key"]: wrong_value(part, ans[part["key"]])})), (order, part)
            assert not grade(p, {k: v for k, v in ans.items() if k != part["key"]}), (order, part)
            assert not grade(p, dict(ans, **{part["key"]: ""})), (order, part)
        text = p["question_text"]
        ORACLES[order](p, ans, text)
        for part in parts:                                       # pair fields hold integers only (tolerance-free)
            if part["checker"] == "coordinate_pair_checker":
                assert re.fullmatch(r"\(-?\d+,-?\d+\)", ans[part["key"]])
        assert p["reference_solution"] and all(ref not in text for ref in p["reference_solution"])
        assert "答案是" not in text and "解為" not in text
        assert bool(p.get("ungraded_components")) == (order in (25, 29)) == bool(p.get("needs_drawing_review"))
        seen.add((text, repr(sorted(ans.items()))))
    assert len(seen) > 1, f"no variation for order {order}"


@pytest.mark.parametrize("order", sorted(DRAWING_PAYLOADS))
def test_pure_plotting_parents_are_ungraded_reference_components(order):
    operation = next(k for k, v in c.ALL_OPERATIONS.items() if v == order)
    seen = set()
    for seed in SEEDS:
        matrix = c.build(seed=seed, domain_operation=operation)
        assert c.validate(matrix)
        p = c.adapt(matrix, domain_operation=operation)
        assert p == c.generate(order, seed) and p["component_id"] == c.anchor(order)
        assert p["answer_type"] == "drawing" and p["presentation_mode"] == "canvas" and p["graded"] is False
        assert p["answer_contract"]["checker"] == "free_response_drawing_checker" and p["answer_contract"]["graded"] is False
        assert p["reference_solution"] and "unsupported_reason" in p["answer_contract"]
        text = p["question_text"]
        (oracle_1 if order == 1 else oracle_6 if order == 6 else oracle_7)(p, text)
        seen.add(text)
    assert len(seen) > 1


def test_plot_orders_never_become_numeric_questions():
    for order in (1, 6, 7):
        p = c.generate(order, 3)
        assert "parts" not in p["answer_contract"] and p["answer_type"] == "drawing"
        assert not re.search(r"是否|寫出.*坐標|求", p["question_text"])


# --------------------------------------------------------------- exact-value tests
def valid_forms(v):
    v = F(v)
    forms = {f"{v.numerator}/{v.denominator}" if v.denominator != 1 else str(v.numerator)}
    forms.add(f"{2 * v.numerator}/{2 * v.denominator}")                       # unreduced
    if v.denominator != 1:
        whole, rest = divmod(abs(v.numerator), v.denominator)
        sign = "-" if v < 0 else ""
        if whole:
            forms |= {f"{sign}{whole} {rest}/{v.denominator}", rf"{sign}{whole}\frac{{{rest}}}{{{v.denominator}}}"}
        forms.add(rf"{sign}\frac{{{abs(v.numerator)}}}{{{v.denominator}}}")
        if v.denominator in (2, 4, 5, 10):
            forms.add(str(float(v)))
    return forms


def invalid_forms(v):
    v = F(v)
    out = {str(float(v) + 1), f"{v.numerator + 1}/{v.denominator}", "999999"}
    if v:
        out.add(str(-v.numerator) + ("" if v.denominator == 1 else f"/{v.denominator}"))
    if v.denominator != 1 and abs(v) > 1:
        out.add(f"{abs(v.numerator) // v.denominator + 1}")                      # unrequested rounding
    if v.denominator not in (1, 2, 4, 5, 10):
        out.add(str(round(float(v), 2)))
    return out


def test_exact_equivalent_forms_and_counter_examples():
    checked = 0
    for seed in SEEDS:
        p = c.generate(5, seed)
        for key in ("part_1", "part_2", "part_3", "part_4"):
            v = F(p["correct_answer"][key])
            for form in valid_forms(v):
                assert grade(p, dict(p["correct_answer"], **{key: form})), (seed, key, form)
                checked += 1
            for form in invalid_forms(v):
                assert not grade(p, dict(p["correct_answer"], **{key: form})), (seed, key, form, v)
    assert checked > 100
    p = c.generate(5, 0)
    ok = lambda v, e: check_multi_part_answer({"part_1": v}, {"part_1": e}, answer_contract=dict(
        p["answer_contract"], parts=[dict(p["answer_contract"]["parts"][0], key="part_1")]))["is_correct"]
    for form in ("-9/5", "-18/10", "-1 4/5", "-1又4/5", r"-1\frac{4}{5}", "-1.8"):
        assert ok(form, "-9/5"), form
    for form in ("12/3" , "-14/5", "9/5", "-1.67", "-1.7", "1 4/5"):
        assert not ok(form, "-9/5"), form
    assert ok("4", "12/3") and not ok("0.3333", "1/3")


def test_hidden_axis_figures_are_generated_not_reused():
    for order in (15, 16):
        pts_seen = set()
        for seed in SEEDS:
            p = c.generate(order, seed)
            v = p["visual_spec"]
            assert v["kind"] == "coordinate_plane" and v["render_required"] and v["show_cartesian_axes"] is False
            assert all(set(q) == {"x", "y", "label"} for q in v["points"])
            assert not any(str(int(q["x"])) in q["label"] or str(int(q["y"])) in q["label"] for q in v["points"])
            pts_seen.add(tuple(sorted((q["label"], q["x"], q["y"]) for q in v["points"])))
        assert len(pts_seen) > 5                                   # figure changes with the seed
    for order in (4, 9, 10):
        v = c.generate(order, 2)["visual_spec"]
        assert v["kind"] == "coordinate_plane" and v["show_cartesian_axes"] is True


def test_coordinate_read_and_plot_have_separate_answer_free_planes():
    import json, subprocess, shutil
    node=shutil.which("node")
    assert node
    for seed in (1, 7, 20):
        p=c.generate(25, seed)
        v=p["visual_spec"]
        assert v["diagram_role"] == "junior_coordinate_practice_pair"
        given, blank=v["figures"]
        assert {x["label"] for x in given["points"]} == set("PQRS")
        assert blank["points"] == blank["lines"] == [] and blank["blank_drawing_plane"] is True
        r=subprocess.run([node,"-e","const r=require('./static/js/visual_spec.js');const v=JSON.parse(process.argv[1]);let p=r.buildMultiFigurePanels(v);console.log(JSON.stringify([r.requiresVisualRendering(v),p.map(x=>[x.spec.points.length,x.spec.lines.length])]))", json.dumps(v)],capture_output=True,text=True,check=True)
        assert json.loads(r.stdout)==[True, [[4,0],[0,0]]]


def test_location_multi_select_contains_all_correct_labels():
    p = c.generate(16, 12)
    last = p["answer_contract"]["parts"][-1]
    assert last["input_type"] == "multi_select" and last["required_form"] == "junior_option_label_set"
    assert len(p["correct_answer"][last["key"]].split(",")) >= 2
