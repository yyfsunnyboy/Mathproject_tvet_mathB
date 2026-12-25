"""Kangxuan 1-down 1-1 PENDING candidate: oracle, variation, answer and contract tests.

Every oracle below re-derives the expected answer from the *rendered* stem or
table (sympy / brute force), never from generator internals.
"""
import importlib
import re
from collections import Counter
from fractions import Fraction
from types import SimpleNamespace

import pytest
import sympy as sp
from sympy.parsing.sympy_parser import implicit_multiplication_application, parse_expr, standard_transformations

from core import junior_kangxuan_1down_11_candidate as c
from core.checkers.linear_solution_pairs_checker import check_linear_solution_pairs_answer, parse_pairs
from core.checkers.multi_part_answer_checker import check_multi_part_answer

X, Y = sp.symbols("x y")
SEEDS = range(20)
MATH = re.compile(r"\\\((.*?)\\\)", re.S)
OTHER_VOLUME_MODULES = ("11", "12", "13", "14", "21", "22", "23", "24", "31", "32", "33")


def expr(text):
    def grab(s, index):
        level, end = 1, index + 1
        while level:
            level += (s[end] == "{") - (s[end] == "}")
            end += 1
        return s[index + 1:end - 1], end
    while r"\frac" in text:
        i = text.index(r"\frac")
        n, end = grab(text, i + 5)
        d, finish = grab(text, end)
        text = text[:i] + f"(({n})/({d}))" + text[finish:]
    t = text.replace("[", "(").replace("]", ")")
    return parse_expr(t, local_dict={"x": X, "y": Y},
                      transformations=standard_transformations + (implicit_multiplication_application,))


def residual(equation):
    left, right = equation.split("=")
    return sp.expand(expr(left) - expr(right))


def maths(text):
    return MATH.findall(text)


def items(p):
    return [i["text"] for i in p["stem_structure"]["items"]]


def rational(value):
    return Fraction(str(sp.nsimplify(value)))


def grader(p):
    ans = p["correct_answer"]
    return ans, lambda v: check_multi_part_answer(v, ans, answer_contract=p["answer_contract"])["is_correct"]


def equal(a, b):
    return sp.expand(expr(a) - expr(b)) == 0


def unique_solution(equation):
    poly = sp.Poly(residual(equation), X)
    assert poly.degree() == 1
    return Fraction(str(-poly.nth(0) / poly.nth(1)))


# --------------------------------------------------------------- per-order oracles
def oracle_expression_items(p, ans, grade):
    for i, text in enumerate(items(p), 1):
        math = maths(text)[0]
        assert equal(math, ans[f"part_{i}"]), (math, ans)


def oracle_like(p, ans, grade):
    oracle_expression_items(p, ans, grade)
    first = maths(items(p)[0])[0]
    assert not grade(dict(ans, part_1=first)), "the unsimplified source expression must be rejected"


def oracle_vertical(p, ans, grade):
    horizontal, vertical = (maths(t)[0] for t in items(p))
    assert equal(horizontal, ans["part_1"])
    body = re.search(r"\\begin\{array\}\{[a-z]+\}(.*?)\\end\{array\}", vertical, re.S).group(1)
    rows = body.split("\\\\")
    top = "".join(cell.strip() for cell in rows[0].split("&"))
    bottom = rows[1].split("&")
    assert bottom[0].strip() == "-("
    lower = "".join(cell.strip() for cell in bottom[1:])
    assert lower.endswith(")") and rows[2].strip() == r"\hline"
    assert sp.expand(expr(top) - expr(lower[:-1]) - expr(ans["part_2"])) == 0


def oracle_table(p, ans, grade):
    table = p["table_data"]
    n = len(table["headers"]) - 1
    assert p["presentation_mode"] == "table_fill"
    assert [b["field_key"] for b in table["blank_cells"]] == table["answer_order"] == list(ans)
    assert len(ans) == 2 * n
    for i, row in enumerate(table["rows"]):
        e = expr(maths(row[0])[0])
        for j in range(n):
            pair = maths(table["headers"][j + 1])[0].strip()[1:-1]
            xs, ys = (expr(s) for s in re.split(r",\s*", pair))
            assert Fraction(ans[f"part_{i * n + j + 1}"]) == rational(e.subs({X: xs, Y: ys}))


def oracle_diag1(p, ans, grade):
    first, second = items(p)
    a, total = (int(v) for v in re.findall(r"\d+", first))
    assert grade(dict(ans, part_1=f"{a}x={total}")) and grade(dict(ans, part_1=f"{total}={a}x"))
    assert not grade(dict(ans, part_1=f"x={Fraction(total, a)}"))
    d, both = (int(v) for v in re.findall(r"\d+", second))
    assert grade(dict(ans, part_2=f"y+(y-{d})={both}")) and grade(dict(ans, part_2=f"2y-{d}={both}"))
    assert not grade(dict(ans, part_2=f"y={Fraction(both + d, 2)}"))


def oracle_diag2(p, ans, grade):
    for i, text in enumerate(items(p), 1):
        assert unique_solution(maths(text)[0]) == Fraction(ans[f"part_{i}"])
    assert Fraction(ans["part_1"]).denominator > 1


def oracle_3(p, ans, grade):
    for i, text in enumerate(items(p), 1):
        a, b = (int(v) for v in re.findall(r"\d+", text))
        assert sp.expand(expr(ans[f"part_{i}"]) - (a * X + b * Y)) == 0


def oracle_4_5(p, ans, grade):
    nums = [int(v) for v in re.findall(r"\d+", MATH.sub("", p["question_text"]))]
    if p["component_id"].endswith("_004"):
        c1, c2, total = nums[:3]
        assert sp.expand(expr(ans["part_1"]) - (total - c1 * X - c2 * Y)) == 0
    else:
        a, b, pay = nums[0], nums[1], nums[-1]
        assert sp.expand(expr(ans["part_1"]) - (pay - a * X - b * Y)) == 0


def oracle_15(p, ans, grade):
    pa, pb = (int(v) for v in re.findall(r"(\d+) 元", p["stem_structure"]["prompt"]))
    total = int(re.findall(r"\d+", items(p)[0])[0])
    money = int(re.findall(r"\d+", items(p)[1])[0])
    assert residual(ans["part_1"]) == sp.expand(X + Y - total)
    assert residual(ans["part_2"]) == sp.expand(pa * X + pb * Y - money)
    assert not grade(dict(ans, part_1=f"x={total}"))


def oracle_16(p, ans, grade):
    one, two = items(p)
    a1, b1, total1 = (int(v) for v in re.findall(r"\d+", one))
    a2, b2, diff = (int(v) for v in re.findall(r"\d+", two.replace("承(1)", "")))
    assert a2 < a1 and b2 < b1 and "承(1)" in two
    assert residual(ans["part_1"]) == sp.expand(a1 * X + b1 * Y - total1)
    assert residual(ans["part_2"]) == sp.expand(a2 * X + b2 * Y - (total1 - diff))


def oracle_verify(p, ans, grade):
    equation = maths(p["stem_structure"]["prompt"])[0]
    for i, text in enumerate(items(p), 1):
        a, b = (expr(m.split("=")[1]) for m in maths(text))
        assert (residual(equation).subs({X: a, Y: b}) == 0) == (ans[f"part_{i}"] == "是")


def oracle_19(p, ans, grade):
    equation = maths(p["question_text"])[0]
    part = p["answer_contract"]["parts"][0]["equation"]
    a, b, cc = part["a"], part["b"], part["c"]
    assert residual(equation) == sp.expand(a * X + b * Y - cc)
    # Independent valid sets that are not the stored sample, including fractions.
    fresh = [(Fraction(k, 2), (Fraction(cc) - a * Fraction(k, 2)) / b) for k in (1, 3, 5, 7)]
    pairs = [f"({x}, {y})" for x, y in fresh]
    assert grade({"part_1": ", ".join(pairs)}) and grade({"part_1": "、".join(pairs)})
    assert grade({"part_1": ", ".join(reversed(pairs))})
    assert grade({"part_1": "，".join(pairs).replace("(", "（").replace(")", "）").replace(", ", "，")})
    assert grade(ans)
    assert not grade({"part_1": ", ".join(pairs[:1])})
    assert not grade({"part_1": ", ".join(pairs[:3] + pairs[:1])})
    assert not grade({"part_1": ", ".join(pairs[:3] + [f"({fresh[3][0]}, {fresh[3][1] + 1})"])})
    assert not grade({"part_1": ", ".join(pairs + [f"({Fraction(9, 2)}, {(Fraction(cc) - a * Fraction(9, 2)) / b})"])})


def oracle_20(p, ans, grade):
    poly = residual(maths(p["question_text"])[0])
    a, b, constant = poly.coeff(X), poly.coeff(Y), -poly.subs({X: 0, Y: 0})
    table = p["table_data"]
    assert len(table["blank_cells"]) == 4 and p["presentation_mode"] == "table_fill"
    for j, blank in enumerate(table["blank_cells"]):
        assert table["rows"][blank["row"]][blank["col"]] == ""
        known = expr(maths(table["rows"][1 - blank["row"]][blank["col"]])[0])
        solved = (constant - a * known) / b if blank["row"] == 1 else (constant - b * known) / a
        assert Fraction(ans[f"part_{j + 1}"]) == rational(solved)
    assert any(Fraction(v).denominator > 1 for v in ans.values())


def oracle_count(p, ans, grade):
    pa, pb, n = (int(v) for v in re.findall(r"(\d+) 元", p["question_text"]))
    low = 0 if p["component_id"].endswith("_021") else 1
    brute = sum(1 for x in range(low, n + 1) for y in range(low, n + 1) if pa * x + pb * y == n)
    assert int(ans["part_1"]) == brute and 2 <= brute <= 6


def oracle_23(p, ans, grade):
    a, b = (int(v) for v in re.findall(r"\d+", MATH.sub("", p["question_text"])))
    assert (ans["part_1"] == "是") == equal(maths(p["question_text"])[-1], f"{a}x+{b}y")


def oracle_24(p, ans, grade):
    x0, y0, e, shown = re.search(r"x=(-?\d+)、y=(-?\d+) 時，\\\((.*?)\\\) 的值為 (-?\d+)", p["question_text"]).groups()
    assert (ans["part_1"] == "是") == (expr(e).subs({X: int(x0), Y: int(y0)}) == int(shown))


def oracle_25(p, ans, grade):
    original, claimed = maths(p["question_text"])
    assert (ans["part_1"] == "是") == (sp.expand(expr(original) - expr(claimed)) == 0)


def oracle_26(p, ans, grade):
    statement = maths(p["question_text"])[0]
    valid = False
    if "=" in statement:
        poly = sp.Poly(residual(statement), X, Y)
        valid = poly.total_degree() == 1 and poly.degree(X) == 1 and poly.degree(Y) == 1
    assert (ans["part_1"] == "是") == valid


def oracle_27(p, ans, grade):
    x0, y0, e = re.search(r"x=(-?\d+)、y=(-?\d+) 為二元一次方程式 \\\((.*?)\\\)", p["question_text"]).groups()
    assert (ans["part_1"] == "是") == (residual(e).subs({X: int(x0), Y: int(y0)}) == 0)


def oracle_30(p, ans, grade):
    length, width = maths(p["question_text"])[:2]
    end = int(re.search(r"各預留 (\d+) 公分", p["question_text"]).group(1))
    assert sp.expand(expr(ans["part_1"]) - (2 * (expr(length) + expr(width)) + 2 * end)) == 0


def oracle_31(p, ans, grade):
    total = 0
    for _, servings, kcal in p["table_data"]["rows"]:
        total += sp.Rational(servings) * (expr(maths(kcal)[0]) if kcal.startswith(r"\(") else sp.Integer(kcal))
    assert len(p["table_data"]["rows"]) == 6
    assert sp.expand(expr(ans["part_1"]) - total) == 0
    x0, y0, target = (int(v) for v in
                      re.search(r"一份 (\d+) 大卡、乳品類一份 (\d+) 大卡.*?(\d+) 大卡熱量", items(p)[1]).groups())
    assert (ans["part_2"] == "是") == (total.subs({X: x0, Y: y0}) >= target)


def oracle_32(p, ans, grade):
    original = re.search(r"化簡 \\\((.*?)\\\) 的過程", p["stem_structure"]["prompt"]).group(1)
    rows = items(p)
    assert len(rows) == 6
    status = [[sp.expand(expr(maths(t)[0]) - expr(original)) == 0 for t in student] for student in (rows[:3], rows[3:])]
    assert [all(s) for s in status] == [ans["part_1"] == "是", ans["part_2"] == "是"]
    assert sum(not all(s) for s in status) == 1
    wrong = next(s for s in status if not all(s))
    first_wrong = wrong.index(False) + 1
    assert int(ans["part_3"]) == first_wrong and all(wrong[:first_wrong - 1])
    assert sp.expand(expr(ans["part_4"]) - expr(original)) == 0
    assert ans["part_4"].startswith("(") and ")/" in ans["part_4"]
    # The given, unsimplified difference of two fractions is not the requested result.
    plain = re.sub(r"\\frac\{(.*?)\}\{(.*?)\}", r"(\1)/(\2)", original)
    assert not grade(dict(ans, part_4=plain))


ORACLES = {1: oracle_diag1, 2: oracle_diag2, 3: oracle_3, 4: oracle_4_5, 5: oracle_4_5, 6: oracle_table, 28: oracle_table,
           7: oracle_like, 8: oracle_like, 9: oracle_like, 10: oracle_vertical, 11: oracle_like, 12: oracle_like,
           13: oracle_expression_items, 14: oracle_expression_items, 15: oracle_15, 16: oracle_16, 17: oracle_verify,
           18: oracle_verify, 19: oracle_19, 20: oracle_20, 21: oracle_count, 22: oracle_count, 23: oracle_23,
           24: oracle_24, 25: oracle_25, 26: oracle_26, 27: oracle_27, 29: oracle_expression_items, 30: oracle_30,
           31: oracle_31, 32: oracle_32}


def wrong_value(part, answer):
    if part.get("choices"):
        return next(v for v in part["choices"] if v != answer)
    return "999999"


def test_pending_roundtrip_and_no_operation_collisions(tmp_path):
    from scripts.prepare_junior_kangxuan_1down_11_v3_candidate import prepare
    assert set(prepare(tmp_path / "pending")["blockers"]) == {"human_review_not_approved", "approved_revision_mismatch"}
    assert len(c.OPERATIONS) == 30 and len(c.DIAGNOSTIC_OPERATIONS) == 2
    assert not set(c.OPERATIONS) & set(c.DIAGNOSTIC_OPERATIONS)
    assert len({c.mastery_for(i) for i in c.OPERATIONS.values()}) == 30
    modules = [importlib.import_module(f"core.junior_kangxuan_{n}_candidate") for n in OTHER_VOLUME_MODULES]
    taken = set().union(*(set(getattr(m, "OPERATIONS", {})) for m in modules))
    assert taken and not taken & set(c.ALL_OPERATIONS)
    assert c.DOMAIN_KEY not in {getattr(m, "DOMAIN_KEY", "") for m in modules}


def test_skill_stage_anchor_contract():
    assert c.SKILLS == ("jh_數學1下_LinearExpressionInTwoVariables", "jh_數學1下_LinearEquationInTwoVariables")
    anchors = [c.anchor(i) for i in range(1, 33)]
    assert len(set(anchors)) == 32
    assert anchors[0] == "junior_high_math_jh_1_down_1-1_in_class_practice_001_001"
    assert anchors[3] == "junior_high_math_jh_1_down_1-1_example_001_004"
    assert anchors[27] == "junior_high_math_jh_1_down_1-1_exercise_001_028"
    assert anchors[31] == "junior_high_math_jh_1_down_1-1_exercise_005_032"
    assert c.skill_for(1) is None and c.skill_for(2) is None
    assert [c.stage(i) for i in (1, 2)] == ["prerequisite"] * 2
    assert {i for i in range(3, 33) if c.skill_for(i) == c.SKILLS[1]} == set(range(15, 23)) | {26, 27}
    with pytest.raises(ValueError):
        c.anchor(33)
    with pytest.raises(ValueError):
        c.generate(33, 1)


def test_catalog_resolution_and_stage_counts():
    from unittest.mock import patch
    with patch.object(c, "reviewed_order", side_effect=lambda r: r.order):
        rows = [SimpleNamespace(id=11000 + i, order=i) for i in range(3, 33)]
        catalog = c.resolve_catalog(rows)
        assert len(catalog) == 30 and not c.resolve_catalog(rows[:-1]) and not c.resolve_catalog(rows + [rows[0]])
        assert not c.resolve_catalog([SimpleNamespace(id=1, order=1)] + rows)
        counts = [Counter(row["stage"] for row in catalog.values() if row["skill_id"] == s) for s in c.SKILLS]
        assert [tuple(x[s] for s in ("basic", "advanced", "assessment")) for x in counts] == [(9, 6, 5), (5, 5, 0)]
        assert sorted(row["worksheet_order"] for row in catalog.values() if row["worksheet_order"]) == [1, 2, 3, 4, 5]
        assert all(row["graded"] and row["operation"].startswith("junior_kx_1down_11_src") for row in catalog.values())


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
        ans, grade = grader(p)
        parts = p["answer_contract"]["parts"]
        assert [x["key"] for x in parts] == list(ans) and all(v != "" for v in ans.values())
        assert grade(ans), (order, seed, p)
        for part in parts:  # one field wrong, one field missing, one field empty
            assert not grade(dict(ans, **{part["key"]: wrong_value(part, ans[part["key"]])})), (order, part)
            assert not grade({k: v for k, v in ans.items() if k != part["key"]})
            assert not grade(dict(ans, **{part["key"]: ""}))
        ORACLES[order](p, ans, grade)
        assert p["problem_type_id"] == (c.mastery_for(order) if order >= 3 else f"junior_kx_1down_11_diag{order:02}")
        seen.add((p["question_text"], repr(p.get("table_data")), repr(sorted(ans.items()))))
    assert len(seen) > 1, f"no variation for order {order}"


def test_truth_outcomes_vary_across_seeds():
    for order in (17, 18, 23, 24, 25, 26, 27):
        assert len({tuple(c.generate(order, s)["correct_answer"].values()) for s in range(40)}) >= 2, order
    assert {c.generate(31, s)["correct_answer"]["part_2"] for s in range(40)} == {"是", "否"}
    judged = {(a["part_1"], a["part_2"]) for a in (c.generate(32, s)["correct_answer"] for s in range(40))}
    assert judged == {("是", "否"), ("否", "是")}
    assert {c.generate(32, s)["correct_answer"]["part_3"] for s in range(40)} == {"1", "3"}


def test_answer_contract_response_modes_and_layout():
    for order in range(1, 33):
        for part in c.generate(order, 5)["answer_contract"]["parts"]:
            if part["checker"] in {"expression_equivalence_checker", "linear_equation_equivalent_checker"}:
                assert part["input_type"] == "math_expression"
            if part["checker"] == "text_short_checker":
                assert part["input_type"] == "select" and part["choices"]
    assert c.generate(19, 1)["answer_contract"]["parts"][0]["checker"] == "linear_solution_pairs_checker"
    assert c.generate(6, 1)["presentation_mode"] == c.generate(28, 1)["presentation_mode"] == "table_fill"
    assert c.generate(31, 1)["table_data"]["interaction_mode"] == "readonly"
    assert [len(c.generate(o, 1)["correct_answer"]) for o in (6, 28, 11, 29, 31, 32, 20)] == [8, 6, 3, 4, 2, 4, 4]
    assert c.generate(10, 1)["stem_structure"]["items"][1]["text"].count("array") == 2
    assert c.generate(16, 1)["stem_structure"]["items"][1]["text"].startswith("承(1)")


def test_stem_does_not_expose_answers():
    for order in range(1, 33):
        for seed in (1, 9, 23):
            p = c.generate(order, seed)
            stem = p["question_text"]
            assert p["reference_solution"] and all(ref not in stem for ref in p["reference_solution"])
            assert all(value not in stem for value in p["correct_answer"].values() if len(value) >= 5), (order, seed)


def test_linear_solution_pairs_checker_contract():
    contract = dict(equation=dict(a=2, b=1, c=7), count=4)

    def check(text):
        return check_linear_solution_pairs_answer(text, answer_contract=contract)
    assert check("(0,7),(1,5),(2,3),(3,1)")["correct"]
    assert check("（0，7）、（1，5）、（2，3）、（3，1）")["correct"]
    assert check("(1/2, 6) (3, 1) (-1, 9) (5/2, 2)")["correct"]
    assert check("(0,7),(0,7),(2,3),(3,1)")["reason"] == "duplicate_pairs"
    assert check("(0,7),(1,5),(2,3)")["reason"] == "wrong_pair_count"
    assert check("(0,7),(1,5),(2,3),(3,1),(4,-1)")["reason"] == "wrong_pair_count"
    assert check("(0,7),(1,5),(2,3),(3,2)")["reason"] == "not_a_solution"
    assert check("0,7,1,5")["reason"] == "unparseable_pairs" and check("")["reason"] == "unparseable_pairs"
    assert check("x=0, y=7")["reason"] == "unparseable_pairs"
    assert check_linear_solution_pairs_answer("(0,7)", answer_contract={})["system_error"]
    assert parse_pairs("(1, 2)、(3, 4)") == [(Fraction(1), Fraction(2)), (Fraction(3), Fraction(4))]
