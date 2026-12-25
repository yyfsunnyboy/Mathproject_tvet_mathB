"""Kangxuan 1-down 2-2 PENDING candidate: oracle, variation, answer, drawing and contract tests.

Every oracle re-derives the expected answer from the *rendered* stem (sympy / Fraction) rather
than from generator internals.  Single-line canvases are checked against the real
``evaluate_line_graph`` rubric offline (simulated recognised features); the multi-part grader's
vision call is replaced by a marker so no network/vision service is touched.
"""
import importlib
import re
from collections import Counter
from fractions import Fraction as F
from types import SimpleNamespace
from unittest.mock import patch

import pytest
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application

from core import junior_kangxuan_1down_22_candidate as c
from core.checkers import multi_part_answer_checker as mp
from core.checkers.multi_part_answer_checker import check_multi_part_answer
from core.services.drawing_answer_analysis_service import evaluate_line_graph

X, Y, M = sp.symbols("x y m")
T = standard_transformations + (implicit_multiplication_application,)
SEEDS = range(20)
OTHER_VOLUME_MODULES = ("11", "12", "13", "14", "21", "22", "23", "24", "31", "32", "33",
                        "1down_11", "1down_12", "1down_13", "1down_21")
RIGHT, WRONG = "data:image/png;base64,RIGHT", "data:image/png;base64,WRONG"
UNGRADED_ORDERS = {1, 2, 16, 17, 18, 19, 29, 30}
DRAW_COUNT = {3: 1, 4: 1, 5: 1, 6: 1, 7: 1, 8: 2, 9: 2, 25: 4}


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


def line_of(s):
    lhs, rhs = s.split("=")
    e = parse_expr(lhs, transformations=T)
    return F(str(e.coeff(X))), F(str(e.coeff(Y))), val(rhs)


def point_of(s):
    a, b = re.fullmatch(r"\((.*),(.*)\)", s.strip()).groups()
    return val(a), val(b)


def solve2(l1, l2):
    s = sp.solve([l1[0] * X + l1[1] * Y - l1[2], l2[0] * X + l2[1] * Y - l2[2]], [X, Y], dict=True)
    return (F(str(s[0][X])), F(str(s[0][Y]))) if len(s) == 1 else None


def passed_quadrants(a, b, c0):
    seen = set()
    for k in range(-120, 121):
        x = F(k, 2)
        y = (c0 - a * x) / b
        if x and y:
            seen.add(c.QUADS[0 if x > 0 and y > 0 else 1 if x < 0 < y else 3 if x > 0 else 2])
    return seen


def pair_str(x, y):
    return f"({x.numerator}{'' if x.denominator == 1 else '/' + str(x.denominator)},{y.numerator}{'' if y.denominator == 1 else '/' + str(y.denominator)})"


def check_spec_on_line(spec, line):
    a, b, c0 = line
    pts = spec["expected_line"]["points"]
    assert len(pts) == 2 and pts[0] != pts[1]
    ar = spec["axis_range"]
    for x, y in pts:
        assert abs(a * x + b * y - c0) < 1e-9, (spec, line)
        assert ar["x_min"] - 1e-9 <= x <= ar["x_max"] + 1e-9 and ar["y_min"] - 1e-9 <= y <= ar["y_max"] + 1e-9
    assert ar["x_min"] < 0 < ar["x_max"] and ar["y_min"] < 0 < ar["y_max"]
    if b:
        assert abs(spec["slope"] - float(-a / b)) < 1e-9 and abs(spec["y_intercept"] - float(c0 / b)) < 1e-9
        assert bool(spec["expected_line"].get("horizontal")) == (a == 0)
    else:
        assert "slope" not in spec
    assert spec["drawing_type"] == "line_graph" and "function_line" in spec["required_elements"]


def features(points, detected=True, straight=True):
    return {"recognized_type": "line_graph", "required_elements": {"x_axis": True, "y_axis": True, "function_line": detected},
            "line": {"detected": detected, "is_straight": straight, "points_on_line": points},
            "missing_features": [], "incorrect_features": [], "confidence": 0.95}


def mirrored(spec):
    horizontal = spec["expected_line"].get("horizontal")
    return [[x, -y] if horizontal else [-x, y] for x, y in spec["expected_line"]["points"]]


def is_draw(part):
    return part.get("checker") == "free_response_drawing_checker"


@pytest.fixture(autouse=True)
def offline_drawing_grader(monkeypatch):
    monkeypatch.setattr(mp, "_check_drawing_part", lambda student, part, ctx: "RIGHT" in str(student))


def good_values(p):
    ans = p["correct_answer"]
    return {part["key"]: (RIGHT if is_draw(part) else ans[part["key"]]) for part in p["answer_contract"]["parts"]}


def grade(p, values):
    return check_multi_part_answer(values, p["correct_answer"], answer_contract=p["answer_contract"])["is_correct"]


def wrong_value(part, answer):
    if is_draw(part):
        return WRONG
    if part.get("choices"):
        return next(v for v in part["choices"] if v != answer)
    return {"coordinate_pair_checker": "(99,99)", "linear_solution_pairs_checker": "(1,1),(2,2)",
            "linear_equation_equivalent_checker": "x+y=12345"}.get(part["checker"], "999999")


# ----------------------------------------------------------------- per-order oracles
def draw_lines(order, text):
    s = segs(text)
    if order in (3, 4, 5, 6, 7):
        return [line_of(s[0])]
    if order in (8, 9):
        return [line_of(s[0]), line_of(s[1])]
    return [line_of(s[i]) for i in range(4)]


def oracle_pairs7(p, ans, text):
    a, b, c0 = line_of(segs(text)[0])
    from core.checkers.linear_solution_pairs_checker import parse_pairs
    pairs = parse_pairs(ans["part_1"])
    assert len(pairs) == 7 == len(set(pairs)) and all(a * x + b * y == c0 for x, y in pairs)
    assert p["answer_contract"]["parts"][0]["count"] == 7
    assert p["answer_contract"]["parts"][0]["equation"] == {"a": a, "b": b, "c": c0}
    assert not re.search(r"\d", p["answer_contract"]["parts"][0]["answer_format_example"])
    return c0


def oracle_1(p, ans, text):
    assert oracle_pairs7(p, ans, text) == 0


def oracle_2(p, ans, text):
    assert oracle_pairs7(p, ans, text) != 0


def oracle_3(p, ans, text):
    line = line_of(segs(text)[0])
    pts = p["visual_spec"]["points"]
    assert len(pts) == 5 and all(line[0] * F(q["x"]) + line[1] * F(q["y"]) == line[2] for q in pts)
    assert ans["part_1"] == "直線" and p["answer_contract"]["parts"][0]["choices"][0] != "" and "直線" in p["answer_contract"]["parts"][0]["choices"]
    assert len({(q["x"], q["y"]) for q in pts}) == 5


def oracle_4(p, ans, text):
    assert draw_lines(4, text)[0][2] is not None


def oracle_5(p, ans, text):
    assert draw_lines(5, text)[0][2] == 0


def intercepts(text):
    a, b, c0 = line_of(segs(text)[0])
    return (c0 / a, c0 / b), (a, b, c0)


def oracle_6(p, ans, text):
    (px, qy), _ = intercepts(text)
    assert ans["part_1"] == f"({px},0)" and ans["part_2"] == f"(0,{qy})"
    assert px.denominator == qy.denominator == 1


def oracle_7(p, ans, text):
    oracle_6(p, ans, text)
    _, (a, b, c0) = intercepts(text)
    missing = set(c.QUADS) - passed_quadrants(a, b, c0)
    assert len(missing) == 1 and ans["part_3"] in missing


def oracle_8(p, ans, text):
    (l1, l2) = draw_lines(8, text)
    assert l1[0] == 0 and l2[1] == 0 and l1[2] != 0 and l2[2] != 0


def oracle_9(p, ans, text):
    l1, l2 = draw_lines(9, text)
    assert l1[0] == 0 and l2[1] == 0 and l1[2].denominator > 1 and l2[2].denominator > 1


def oracle_10(p, ans, text):
    s = segs(text)
    b, c0 = re.fullmatch(r"mx([+-]\d*)y=(-?\d+)", s[0]).groups()
    b = {"+": 1, "-": -1}[b] if b in {"+", "-"} else int(b)
    px, qy = point_of(s[1])
    assert F(ans["part_1"]) * px + b * qy == int(c0)


def oracle_11(p, ans, text):
    a, b, c0 = line_of(segs(text)[0])
    assert F(ans["part_1"]) * a == c0 and F(ans["part_2"]) * b == c0


def oracle_12(p, ans, text):
    lhs, rhs = segs(text)[0].split("=")
    m = re.fullmatch(r"(-?)(\d*)m([+-]\d+)", rhs)
    cm = (-1 if m.group(1) else 1) * int(m.group(2) or 1)
    assert cm * F(ans["part_1"]) + int(m.group(3)) == 0  # through the origin: rhs(m) = 0
    assert line_of(lhs + "=0")[0] != 0


def oracle_13(p, ans, text):
    eqs = re.findall(r"\(\d\) \\\((.*?)\\\)", text)
    assert len(eqs) == 2
    for i, e in enumerate(eqs, 1):
        assert (ans[f"part_{i}"] == "是") == (line_of(e)[2] == 0)


def oracle_14(p, ans, text):
    s = segs(text)
    k = int(re.fullmatch(r"mx\+ny=(-?\d+)", s[0]).group(1))
    (p1, q1), (p2, q2) = point_of(s[1]), point_of(s[2])
    m, n = F(ans["part_1"]), F(ans["part_2"])
    assert m * p1 + n * q1 == k and m * p2 + n * q2 == k


def oracle_15(p, ans, text):
    s = segs(text)
    (p1, q1), (p2, q2) = point_of(s[0]), point_of(s[1])
    a, b, c0 = line_of(ans["part_1"])
    assert a * p1 + b * q1 == c0 and a * p2 + b * q2 == c0 and a.denominator == b.denominator == c0.denominator == 1
    t = F(re.fullmatch(r"\(m,(-?\d+)\)", s[2]).group(1))
    assert a * F(ans["part_2"]) + b * t == c0


def oracle_16(p, ans, text):
    s = segs(text)
    sol = solve2(line_of(s[0]), line_of(s[1]))
    assert (F(ans["part_1"]), F(ans["part_2"])) == sol and (sol[0].denominator > 1 or sol[1].denominator > 1)
    assert p["ungraded_components"][0]["kind"] == "two_line_graph"


def oracle_17(p, ans, text):
    s = segs(text)
    sol = solve2(line_of(s[0]), line_of(s[1]))
    assert ans["part_1"] == f"({sol[0]},{sol[1]})" and sol[0].denominator == sol[1].denominator == 1
    assert p["ungraded_components"][0]["kind"] == "two_line_graph"


def triangle_area(text, axis):
    s = segs(text)
    l1, l2 = line_of(s[0]), line_of(s[1])
    px, py = solve2(l1, l2)
    if axis == "x":
        u, v = l1[2] / l1[0], l2[2] / l2[0]
        return abs(u - v) * abs(py) / 2
    u, v = l1[2] / l1[1], l2[2] / l2[1]
    return abs(u - v) * abs(px) / 2


def oracle_18(p, ans, text):
    assert F(ans["part_1"]) == triangle_area(text, "x")
    assert p["ungraded_components"][0]["kind"] == "two_line_graph"


def oracle_19(p, ans, text):
    assert F(ans["part_1"]) == triangle_area(text, "y")
    assert p["ungraded_components"][0]["kind"] == "two_line_graph"


def oracle_20(p, ans, text):
    s = segs(text)
    for i in range(3):
        px, qy = point_of(s[2 * i])
        a, b, c0 = line_of(s[2 * i + 1])
        assert (ans[f"part_{i + 1}"] == "是") == (a * px + b * qy == c0)


def oracle_21(p, ans, text):
    items = re.findall(r"(\\\(.*?\\\)) 的圖形與 ([xy]) 軸交於 (\\\(.*?\\\))", text)
    assert len(items) == 3
    for i, (eq, axis, pt) in enumerate(items, 1):
        a, b, c0 = line_of(eq[2:-2])
        px, qy = point_of(pt[2:-2])
        truth = (px == c0 / a and qy == 0) if axis == "x" else (px == 0 and qy == c0 / b)
        assert (ans[f"part_{i}"] == "是") == truth


def oracle_22(p, ans, text):
    items = re.findall(r"\\\((.*?)\\\) 的圖形(平行 x 軸|平行 y 軸|垂直 y 軸|垂直 x 軸)", text)
    assert len(items) == 3
    for i, (eq, prop) in enumerate(items, 1):
        a, b, c0 = line_of(eq)
        horizontal = a == 0
        truth = {"平行 x 軸": horizontal, "垂直 y 軸": horizontal, "平行 y 軸": not horizontal, "垂直 x 軸": not horizontal}[prop]
        assert (ans[f"part_{i}"] == "是") == truth


def oracle_23(p, ans, text):
    items = re.findall(r"\\\((.*?)\\\) 通過(第.象限)", text)
    assert len(items) == 3
    for i, (eq, quad) in enumerate(items, 1):
        a, b, c0 = line_of(eq)
        assert (ans[f"part_{i}"] == "是") == (quad in passed_quadrants(a, b, c0))


def oracle_24(p, ans, text):
    items = re.findall(r"\\\((\(.*?\))\\\) 與 \\\((.*?)\\\)、\\\((.*?)\\\)", text)
    assert len(items) == 3
    for i, (pt, e1, e2) in enumerate(items, 1):
        assert (ans[f"part_{i}"] == "是") == (point_of(pt) == solve2(line_of(e1), line_of(e2)))


def oracle_25(p, ans, text):
    lines = draw_lines(25, text)
    assert lines[0][0] == 0 and lines[1][1] == 0 and lines[2][1] and lines[3][0]


def oracle_26(p, ans, text):
    s = segs(text)
    a, b, c0 = line_of(s[2])
    px = F(re.fullmatch(r"\((-?\d+),m\)", s[0]).group(1))
    qy = F(re.fullmatch(r"\(n,(-?\d+)\)", s[1]).group(1))
    assert a * px + b * F(ans["part_1"]) == c0 and a * F(ans["part_2"]) + b * qy == c0


def oracle_27(p, ans, text):
    px, qy = point_of(segs(text)[0])
    options = dict(re.findall(r"\(([ABC])\) \\\((.*?)\\\)", text))
    hits = [k for k, e in options.items() if (lambda l: l[0] * px + l[1] * qy == l[2])(line_of(e))]
    assert hits == [ans["part_1"]]


def oracle_28(p, ans, text):
    s = segs(text)
    (px, _), (_, qy), (_, k), (h, _) = point_of(s[0]), point_of(s[1]), point_of(s[2]), point_of(s[3])
    a, b, c0 = line_of(ans["part_1"])
    assert a * px == c0 and b * qy == c0 and c0 != 0
    assert line_of(ans["part_2"]) == (0, 1, k) and line_of(ans["part_3"]) == (1, 0, h)
    scaled = f"{2 * a}x{'+' if b > 0 else '-'}{abs(2 * b)}y={2 * c0}"
    wrong = f"{a}x{'+' if b > 0 else '-'}{abs(b)}y={c0 + 1}"
    contract = p["answer_contract"]["parts"][0]
    base = good_values(p)
    assert grade(p, dict(base, part_1=scaled))
    assert not grade(p, dict(base, part_1=wrong))
    assert contract["checker"] == "linear_equation_equivalent_checker"


def oracle_29(p, ans, text):
    s = segs(text)
    sol = solve2(line_of(s[0]), line_of(s[1]))
    assert ans["part_1"] == f"({sol[0]},{sol[1]})" and F(ans["part_2"]) == triangle_area(text, "x")
    assert p["ungraded_components"][0]["kind"] == "two_line_graph"


def oracle_30(p, ans, text):
    s = segs(text)
    l1, l2 = line_of(s[0]), line_of(s[1])
    det = l1[0] * l2[1] - l1[1] * l2[0]
    same = det == 0 and l1[2] * l2[0] == l2[2] * l1[0] and l1[2] * l2[1] == l2[2] * l1[1]
    assert (ans["part_1"] == "是") == (det != 0)
    assert (ans["part_2"] == "是") == (det != 0 or same)
    assert (ans["part_3"] == "是") == same
    assert [u["kind"] for u in p["ungraded_components"]] == ["written_explanation"]
    assert p["ungraded_components"][0]["graded"] is False


ORACLES = {i: globals()[f"oracle_{i}"] for i in range(1, 31) if f"oracle_{i}" in globals()}


# ----------------------------------------------------------------------- structure tests
def test_pending_roundtrip_and_no_operation_collisions(tmp_path):
    from scripts.prepare_junior_kangxuan_1down_22_v3_candidate import prepare
    assert set(prepare(tmp_path / "pending")["blockers"]) == {"human_review_not_approved", "approved_revision_mismatch"}
    assert len(c.OPERATIONS) == 30 and all(k.startswith("junior_kx_1down_22_src") for k in c.OPERATIONS)
    assert len({c.mastery_for(i) for i in c.OPERATIONS.values()}) == 30
    modules = [importlib.import_module(f"core.junior_kangxuan_{n}_candidate") for n in OTHER_VOLUME_MODULES]
    taken = set().union(*(set(getattr(m, "OPERATIONS", {})) | set(getattr(m, "DIAGNOSTIC_OPERATIONS", {})) for m in modules))
    assert taken and not taken & set(c.ALL_OPERATIONS)
    assert c.DOMAIN_KEY not in {getattr(m, "DOMAIN_KEY", "") for m in modules}


def test_skill_stage_anchor_contract():
    assert c.SKILLS == (c.GL, c.DR, c.GM)
    assert [c.skill_for(i) for i in (1, 2, 3)] == [c.GL] * 3
    assert {c.skill_for(i) for i in (*range(4, 16), 20, 21, 22, 23, 25, 26, 27, 28)} == {c.DR}
    assert {c.skill_for(i) for i in (16, 17, 18, 19, 24, 29, 30)} == {c.GM}
    assert c.skill_for(31) is None
    assert c.anchor(1) == "junior_high_math_jh_1_down_2-2_example_001_001"
    assert c.anchor(3) == "junior_high_math_jh_1_down_2-2_in_class_practice_001_003"
    assert c.anchor(4) == "junior_high_math_jh_1_down_2-2_example_003_004"
    assert c.anchor(19) == "junior_high_math_jh_1_down_2-2_in_class_practice_009_019"
    assert c.anchor(20) == "junior_high_math_jh_1_down_2-2_in_class_practice_010_020"
    assert c.anchor(24) == "junior_high_math_jh_1_down_2-2_in_class_practice_014_024"
    assert c.anchor(25) == "junior_high_math_jh_1_down_2-2_exercise_001_025"
    assert c.anchor(30) == "junior_high_math_jh_1_down_2-2_exercise_006_030"
    assert len({c.anchor(i) for i in range(1, 31)}) == 30
    counts = Counter(c.stage(i) for i in range(1, 31))
    assert (counts["basic"], counts["advanced"], counts["assessment"]) == (15, 9, 6)
    with pytest.raises(ValueError):
        c.anchor(31)
    with pytest.raises(ValueError):
        c.generate(31, 1)


def test_catalog_resolution_and_worksheet_positions():
    with patch.object(c, "reviewed_order", side_effect=lambda r: r.order):
        rows = [SimpleNamespace(id=22000 + i, order=i) for i in range(1, 31)]
        catalog = c.resolve_catalog(rows)
        assert len(catalog) == 30 and not c.resolve_catalog(rows[:-1]) and not c.resolve_catalog(rows + [rows[0]])
        assert sorted(r["worksheet_order"] for r in catalog.values() if r["worksheet_order"]) == [1, 2, 3, 4, 5, 6]
        assert all(r["graded"] and r["operation"].startswith("junior_kx_1down_22_src") for r in catalog.values())
        review = {int(r["source_anchor_id"][-3:]) for r in catalog.values() if r["needs_drawing_review"]}
        assert review == UNGRADED_ORDERS


@pytest.mark.parametrize("operation,order", list(c.ALL_OPERATIONS.items()))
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
        assert p["problem_type_id"] == c.mastery_for(order) == f"junior_kx_1down_22_src{order:02}"
        ans = p["correct_answer"]
        parts = p["answer_contract"]["parts"]
        assert [x["key"] for x in parts] == list(ans) and all(v != "" for v in ans.values())
        good = good_values(p)
        assert grade(p, good), (order, seed, p)
        for part in parts:  # one field wrong, one field missing, one field empty
            assert not grade(p, dict(good, **{part["key"]: wrong_value(part, ans[part["key"]])})), (order, part)
            assert not grade(p, {k: v for k, v in good.items() if k != part["key"]}), (order, part)
            assert not grade(p, dict(good, **{part["key"]: ""})), (order, part)
        text = p["question_text"]
        ORACLES[order](p, ans, text)
        if order in DRAW_COUNT:
            draws = [x for x in parts if is_draw(x)]
            assert len(draws) == DRAW_COUNT[order]
            for part, line in zip(draws, draw_lines(order, text)):
                check_spec_on_line(part["expected_drawing_spec"], line)
                assert part["input_type"] == "canvas" and part["drawing_required"] and part["ai_check_required"] is False
                assert part["text_answer_enabled"] is False and part["equivalence_type"] == "drawing_equivalence"
                assert part["canvas"]["axis_range"] == part["expected_drawing_spec"]["axis_range"] and part["canvas"]["show_grid"]
        else:
            assert not any(is_draw(x) for x in parts)
        assert bool(p.get("ungraded_components")) == (order in UNGRADED_ORDERS) == bool(p.get("needs_drawing_review"))
        assert p["reference_solution"] and all(ref not in text for ref in p["reference_solution"])
        assert "答案是" not in text and "解為" not in text
        seen.add((text, repr(sorted(ans.items(), key=lambda kv: kv[0]))))
    assert len(seen) > 1, f"no variation for order {order}"


# --------------------------------------------------------------- exact-value / drawing tests
def test_exact_equivalent_forms_and_counter_examples():
    expected = {"part_1": "-9/5"}
    contract = {"answer_type": "multi_part", "checker": "multi_part_answer_checker", "presentation_mode": "multiple_inputs",
                "parts": [{"key": "part_1", "label": "x", "checker": "rational_checker", "checker_key": "rational_checker",
                           "equivalence_type": "numeric_exact"}]}
    ok = lambda v, e="-9/5": check_multi_part_answer({"part_1": v}, {"part_1": e}, answer_contract=contract)["is_correct"]
    for form in ("-9/5", "-18/10", "-1 4/5", "-1又4/5", r"-1\frac{4}{5}", r"-\frac{9}{5}", "-1.8", "-1.80"):
        assert ok(form), form
    for form in ("9/5", "-14/5", "-1.7", "-1.67", "-1.8001", "-1 5/4", "1 4/5"):
        assert not ok(form), form
    assert ok("0.5", "1/2") and ok("1/3", "1/3") and not ok("0.3333", "1/3") and not ok("0.33", "1/3")
    assert expected["part_1"] == "-9/5"


def fmt(v, style):
    if v.denominator == 1:
        return str(v.numerator)
    if style == "mixed" and abs(v) > 1:
        whole, rest = divmod(abs(v.numerator), v.denominator)
        return f"{'-' if v < 0 else ''}{whole} {rest}/{v.denominator}"
    if style == "dec" and v.denominator in (2, 4, 5, 10):
        return str(float(v))
    return f"{v.numerator}/{v.denominator}"


@pytest.mark.parametrize("seed", range(6))
def test_seven_solutions_accept_any_valid_distinct_set(seed):
    for order in (1, 2):
        p = c.generate(order, seed)
        a, b, c0 = line_of(segs(p["question_text"])[0])
        contract = p["answer_contract"]
        ask = lambda text: check_multi_part_answer({"part_1": text}, p["correct_answer"], answer_contract=contract)["is_correct"]
        for style in ("frac", "mixed", "dec"):
            xs = [F(k, 3) for k in (-7, -4, -1, 2, 5, 8, 11)] if style != "dec" else [F(k, 4) for k in (-9, -5, -1, 3, 7, 11, 15)]
            pairs = [(x, (c0 - a * x) / b) for x in xs]
            assert ask(",".join(f"({fmt(x, style)},{fmt(y, style)})" for x, y in pairs)), (style, pairs)
        pairs = [(F(k), (c0 - a * k) / b) for k in range(-3, 4)]
        text = lambda ps: ",".join(f"({fmt(x, 'frac')},{fmt(y, 'frac')})" for x, y in ps)
        assert ask(text(pairs)) and ask(text(list(reversed(pairs))))
        assert not ask(text(pairs[:6])) and not ask(text(pairs + [(F(9), (c0 - 9 * a) / b)]))
        assert not ask(text(pairs[:6] + [pairs[0]]))                       # duplicate pair
        assert not ask(text(pairs[:6] + [(F(9), (c0 - 9 * a) / b + 1)]))     # one non-solution
        assert not ask(text(pairs[:6] + [(F(9), (c0 - 9 * a) / b + F(1, 3))]))
        assert not ask("") and not ask("七組解") and not ask("1,2,3")
        # the stored sample is never the only accepted answer
        assert contract["parts"][0]["count"] == 7 and contract["parts"][0]["equation"] == {"a": a, "b": b, "c": c0}


@pytest.mark.parametrize("order", sorted(DRAW_COUNT))
def test_line_drawings_use_real_line_graph_rubric(order):
    for seed in SEEDS:
        p = c.generate(order, seed)
        draws = [x for x in p["answer_contract"]["parts"] if is_draw(x)]
        for part in draws:
            spec = part["expected_drawing_spec"]
            assert evaluate_line_graph(features(spec["expected_line"]["points"]), spec)["is_correct"] is True, (order, seed)
            # The established recognizer can report low confidence for a
            # reflected line close to the expected line (e.g. x=±1/4).
            # It must never award credit to that distinct line.
            assert evaluate_line_graph(features(mirrored(spec)), spec)["is_correct"] is not True, (order, seed)
            missing = evaluate_line_graph(features(None, detected=False), spec)
            assert missing["is_correct"] is False and missing["missing_features"] == ["function_line"]
            assert evaluate_line_graph(features(spec["expected_line"]["points"], straight=False), spec)["is_correct"] is False


def test_unsupported_components_are_ungraded_not_claimed():
    for order in UNGRADED_ORDERS:
        p = c.generate(order, 4)
        assert p["needs_drawing_review"]
        for comp in p["ungraded_components"]:
            assert comp["graded"] is False and comp["reason"]
            assert comp["kind"] in {"coordinate_point_plot", "two_line_graph", "written_explanation"}
            assert all(comp["part"] != part["key"] for part in p["answer_contract"]["parts"])
        # the scored objective fields are still present and still graded
        assert p["answer_contract"]["parts"] and p["answer_type"] == "multi_part"
    p = c.generate(1, 4)
    spec = p["ungraded_components"][0]["expected_drawing_spec"]
    assert spec["drawing_type"] == "coordinate_point_plot" and len(spec["points"]) == 7


def test_flag_off_emits_reference_only_line_canvases():
    with patch.object(c, "LINE_DRAWING_GRADED", False):
        for order in (4, 5, 8, 9, 25):
            p = c.generate(order, 2)
            assert p["answer_type"] == "drawing" and p["graded"] is False and p["needs_drawing_review"]
            assert p["grading_status"].startswith("reference_only:") and p["answer_contract"]["reference_only"]
            assert len(p.get("ungraded_components", [])) == DRAW_COUNT[order] - 1
            assert c.validate(c.build(seed=2, domain_operation=f"junior_kx_1down_22_src{order:02}"))
        for order in (3, 6, 7):
            p = c.generate(order, 2)
            assert p["answer_type"] == "multi_part" and not any(is_draw(x) for x in p["answer_contract"]["parts"])
            assert any(u["kind"] == "line_graph" and u["graded"] is False for u in p["ungraded_components"])
        rows = [SimpleNamespace(id=1 + i, order=i) for i in range(1, 31)]
        with patch.object(c, "reviewed_order", side_effect=lambda r: r.order):
            cat = c.resolve_catalog(rows)
        assert {i for i in range(1, 31) if not cat[c.anchor(i)]["graded"]} == {4, 5, 8, 9}
        assert {i for i in range(1, 31) if cat[c.anchor(i)]["needs_drawing_review"]} == UNGRADED_ORDERS | set(DRAW_COUNT)


def test_answer_contract_response_modes():
    kinds = {"num": "rational_checker", "sel": "text_short_checker"}
    for order in range(1, 31):
        p = c.generate(order, 5)
        assert p["presentation_mode"] == "multiple_inputs"
        for part in p["answer_contract"]["parts"]:
            if part["checker"] == "text_short_checker":
                assert part["input_type"] == "select" and part["choices"]
            if part["checker"] == "quadrant_checker":
                assert part["choices"] == list(c.QUADS)
            if part["checker"] == "rational_checker":
                assert "choices" not in part
    assert [len(c.generate(o, 1)["correct_answer"]) for o in (1, 2, 8, 12, 13, 14, 16, 25, 28, 29, 30)] == [1, 1, 2, 1, 2, 2, 2, 4, 3, 2, 3]
    assert kinds


def test_mixed_student_drawing_grid_contains_no_solution():
    for order in (1,2,16,17,18,19,29):
        p=c.generate(order, 2)
        v=p["visual_spec"]
        assert v["kind"]=="cartesian_canvas" and v["editable"] is True
        assert not any(k in v for k in ("points", "lines", "expected_drawing_spec", "correct_answer"))
        assert p["answer_instruction"]
