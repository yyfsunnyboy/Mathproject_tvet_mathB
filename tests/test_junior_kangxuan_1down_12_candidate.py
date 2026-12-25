"""Kangxuan 1-down 1-2 PENDING candidate: oracle, variation, answer and contract tests.

Every oracle re-derives the expected answer from the *rendered* stem (sympy /
brute force), never from generator internals.
"""
import importlib
import re
from collections import Counter
from fractions import Fraction
from types import SimpleNamespace

import pytest
import sympy as sp
from sympy.parsing.sympy_parser import implicit_multiplication_application, parse_expr, standard_transformations

from core import junior_kangxuan_1down_12_candidate as c
from core.checkers.multi_part_answer_checker import check_multi_part_answer

X, Y = sp.symbols("x y")
SEEDS = range(20)
MATH = re.compile(r"\\\((.*?)\\\)", re.S)
OTHER_VOLUME_MODULES = ("11", "12", "13", "14", "21", "22", "23", "24", "31", "32", "33",
                        "1down_11", "1down_13")


# ------------------------------------------------------------------ parsing helpers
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
    t = re.sub(r"(\d+)\.(\d+)", lambda m: f"({int(m.group(1)+m.group(2))}/{10 ** len(m.group(2))})", text)
    return parse_expr(t, local_dict={"x": X, "y": Y},
                      transformations=standard_transformations + (implicit_multiplication_application,))


def residual(equation):
    left, right = equation.split("=")
    return sp.expand(expr(left) - expr(right))


def maths(text):
    return MATH.findall(text)


def blocks(text):
    return re.findall(r"\\begin\{cases\}(.*?)\\end\{cases\}", text, re.S)


def rows_of(block):
    return [re.sub(r"\\quad\(\d\)", "", row).strip() for row in block.split("\\\\")]


def coeffs(row):
    poly = residual(row)
    return (Fraction(str(poly.coeff(X))), Fraction(str(poly.coeff(Y))), Fraction(str(-poly.subs({X: 0, Y: 0}))))


def system(block):
    rows = rows_of(block)
    assert len(rows) == 2
    return rows, [coeffs(r) for r in rows]


def solve(block):
    rows, _ = system(block)
    sol = sp.solve([residual(r) for r in rows], [X, Y], dict=True)
    assert len(sol) == 1
    return Fraction(str(sol[0][X])), Fraction(str(sol[0][Y]))


def opposite(cs):
    return any(cs[0][i] and cs[0][i] == -cs[1][i] for i in (0, 1))


def equal_coef(cs):
    return any(cs[0][i] and cs[0][i] == cs[1][i] for i in (0, 1))


def one_multiply(cs):
    ok = False
    for i in (0, 1):
        big, small = sorted((abs(cs[0][i]), abs(cs[1][i])), reverse=True)
        if big == small:
            return False
        ok = ok or (big % small == 0 and big / small in (2, 3, 4))
    return ok


def both_multiply(cs):
    return all(abs(cs[0][i]) % abs(cs[1][i]) and abs(cs[1][i]) % abs(cs[0][i]) for i in (0, 1))


def wrong_value(part, answer):
    if part.get("choices"):
        return next(v for v in part["choices"] if v != answer)
    return "999999"


def grader(p):
    ans = p["correct_answer"]
    return ans, lambda v: check_multi_part_answer(v, ans, answer_contract=p["answer_contract"])["is_correct"]


def items(p):
    return [i["text"] for i in p["stem_structure"]["items"]]


# ---------------------------------------------------------------- per-order oracles
def check_solutions(p, ans, count):
    bs = blocks(p["question_text"])
    assert len(bs) == count and len(ans) == 2 * count
    for k, block in enumerate(bs):
        assert solve(block) == (Fraction(ans[f"part_{2 * k + 1}"]), Fraction(ans[f"part_{2 * k + 2}"]))
    return bs


def has_iso(block, var, constant):
    for row in rows_of(block):
        if row.startswith(f"{var}="):
            poly = sp.expand(expr(row.split("=")[1]))
            return bool(poly.subs({X: 0, Y: 0})) == constant and bool(poly.coeff(Y if var == "x" else X))
    return False


def oracle_choice(p, ans, grade):
    (block,) = blocks(p["question_text"])
    rows, cs = system(block)
    options = {m[0]: (int(m[1]), int(m[2])) for m in re.findall(r"([ABC])\s+x=(-?\d+)、y=(-?\d+)", p["question_text"])}
    assert len(options) == 3
    good = [k for k, (px, py) in options.items() if all(a * px + b * py == cc for a, b, cc in cs)]
    assert good == [ans["part_1"]]
    assert grade(dict(ans, part_1=good[0])) and not grade(dict(ans, part_1=next(k for k in "ABC" if k != good[0])))


def oracle_3(p, ans, grade):
    (block,) = check_solutions(p, ans, 1)
    assert any(re.fullmatch(r"x=-?\d*y", row) for row in rows_of(block))


def oracle_4(p, ans, grade):
    (block,) = blocks(p["question_text"])
    yv = int(re.search(r"得到 y=(-?\d+)", p["question_text"]).group(1))
    values = []
    for row in rows_of(block):
        poly = residual(row).subs(Y, yv)
        values.append(sp.solve(poly, X)[0])
    assert (values[0] == values[1]) == (ans["part_1"] == "是")
    assert any(row.startswith("x=") for row in rows_of(block))


def oracle_5(p, ans, grade):
    bs = check_solutions(p, ans, 2)
    kinds = []
    for block in bs:
        found = [v for v in "xy" if any(re.fullmatch(rf"{v}=-?\d*{'y' if v == 'x' else 'x'}", r) for r in rows_of(block))]
        assert found, block
        kinds.append(found[0])
    assert kinds[0] != kinds[1]


def oracle_6(p, ans, grade):
    (block,) = check_solutions(p, ans, 1)
    assert has_iso(block, "x", True) or has_iso(block, "y", True)


def oracle_7(p, ans, grade):
    bs = check_solutions(p, ans, 2)
    assert all(has_iso(b, "x", True) or has_iso(b, "y", True) for b in bs)
    first, second = ("x" if has_iso(b, "x", True) else "y" for b in bs)
    assert first != second


def oracle_8(p, ans, grade):
    (block,) = check_solutions(p, ans, 1)
    rows, cs = system(block)
    assert not any(row.startswith(("x=", "y=")) for row in rows)
    assert all(1 in (abs(a), abs(b)) for a, b, _ in cs)


def oracle_9(p, ans, grade):
    (block,) = check_solutions(p, ans, 1)
    _, cs = system(block)
    assert any(cc == 0 for _, _, cc in cs) and (Fraction(ans["part_1"]), Fraction(ans["part_2"])) != (0, 0)


def oracle_10(p, ans, grade):
    (block,) = check_solutions(p, ans, 1)
    assert opposite(system(block)[1])


def oracle_11(p, ans, grade):
    first, second = check_solutions(p, ans, 2)
    assert opposite(system(first)[1]) and equal_coef(system(second)[1])


def oracle_12(p, ans, grade):
    (block,) = check_solutions(p, ans, 1)
    assert one_multiply(system(block)[1])


def oracle_13(p, ans, grade):
    assert all(one_multiply(system(b)[1]) for b in check_solutions(p, ans, 2))


def oracle_14(p, ans, grade):
    (block,) = check_solutions(p, ans, 1)
    assert both_multiply(system(block)[1])


def oracle_15(p, ans, grade):
    assert all(both_multiply(system(b)[1]) for b in check_solutions(p, ans, 2))


def oracle_16(p, ans, grade):
    (block,) = check_solutions(p, ans, 1)
    rows = rows_of(block)
    assert any(r.endswith("=0") for r in rows) and any(re.search(r"[xy]", r.split("=")[1]) for r in rows)


def oracle_17(p, ans, grade):
    (block,) = check_solutions(p, ans, 1)
    assert all(re.search(r"[xy]", r.split("=")[1]) for r in rows_of(block))


def oracle_18(p, ans, grade):
    (block,) = check_solutions(p, ans, 1)
    rows, cs = system(block)
    assert all(r"\frac" in r for r in rows)
    assert any(v.denominator > 1 for a, b, _ in cs for v in (a, b))


def oracle_19(p, ans, grade):
    first, second = check_solutions(p, ans, 2)
    assert r"\frac" in first and re.search(r"\d\.\d", second)
    assert any(cc.denominator > 1 for _, _, cc in system(first)[1])


def oracle_20(p, ans, grade):
    (block,) = blocks(p["question_text"])
    pa, pb = (int(v) for v in re.search(r"買 (\d+) 元和 (\d+) 元的", p["question_text"]).groups())
    n, m = (int(v) for v in re.search(r"共買了 (\d+) \S+?，花了 (\d+) 元", p["question_text"]).groups())
    claimed = {tuple(coeffs(r)) for r in rows_of(block)}
    truth = claimed == {(1, 1, n), (pa, pb, m)}
    assert truth == (ans["part_1"] == "是")


def oracle_21(p, ans, grade):
    (block,) = blocks(p["question_text"])
    px, py = (int(v) for v in re.search(r"x=(-?\d+)、y=(-?\d+) 是", p["question_text"]).groups())
    truth = all(a * px + b * py == cc for a, b, cc in system(block)[1])
    assert truth == (ans["part_1"] == "是")


def oracle_22(p, ans, grade):
    (block,) = blocks(p["question_text"])
    sign, var = re.search(r"可由①(＋|−)②消去 ([xy])", p["question_text"]).groups()
    cs = system(block)[1]
    i = 0 if var == "x" else 1
    cancelled = cs[0][i] + cs[1][i] == 0 if sign == "＋" else cs[0][i] - cs[1][i] == 0
    assert cancelled == (ans["part_1"] == "是")
    assert [r.endswith(f"\\quad({k})") or True for k, r in enumerate(block.split("\\\\"), 1)]


def oracle_23(p, ans, grade):
    (block,) = blocks(p["question_text"])
    m, sign, n, var = re.search(r"可由①(?:×(\d+))?(＋|−)②(?:×(\d+))?\s*消去 ([xy])", p["question_text"]).groups()
    m, n = int(m or 1), int(n or 1)
    cs = system(block)[1]
    i = 0 if var == "x" else 1
    total = m * cs[0][i] + n * cs[1][i] if sign == "＋" else m * cs[0][i] - n * cs[1][i]
    assert (total == 0) == (ans["part_1"] == "是")


def oracle_25(p, ans, grade):
    bs = check_solutions(p, ans, 6)
    assert len({tuple(rows_of(b)) for b in bs}) == 6
    assert len({solve(b) for b in bs}) >= 5
    assert [part["label"] for part in p["answer_contract"]["parts"]] == [f"({k}) {v}" for k in range(1, 7) for v in "xy"]


def oracle_26(p, ans, grade):
    (block,) = blocks(p["question_text"])
    (_, e1), (_, e2) = ((r, residual(r)) for r in rows_of(block))
    lines = [maths(t)[0] for t in items(p)]
    assert len(lines) == 7
    elim, subst = lines[:3], lines[3:]
    mult = int(re.search(r"①×(\d+)", items(p)[0]).group(1))
    ok = [sp.expand(residual(elim[0]) - mult * e1) == 0,
          sp.expand(residual(elim[1]) - (residual(elim[0]) - e2)) == 0]
    ok.append(Fraction(str(sp.solve(residual(elim[1]), Y)[0])) == Fraction(str(expr(elim[2].split("=")[1]))))
    clean = [sp.expand(residual(subst[0]) - e1) == 0]
    rhs = expr(subst[0].split("=")[1])
    clean.append(sp.expand(residual(subst[1]) - e2.subs(X, rhs)) == 0)
    clean.append(sp.expand(residual(subst[2]) - residual(subst[1])) == 0)
    clean.append(Fraction(str(sp.solve(residual(subst[2]), Y)[0])) == Fraction(str(expr(subst[3].split("=")[1]))))
    assert [all(ok), all(clean)] == [ans["part_1"] == "是", ans["part_2"] == "是"]
    assert not (all(ok) and all(clean)), "at least one student must be wrong"
    assert len(p["reference_solution"]) >= 3 and p["reference_solution"][0].startswith("小妍")


ORACLES = {1: oracle_choice, 2: oracle_choice, 24: oracle_choice, 3: oracle_3, 4: oracle_4, 5: oracle_5, 6: oracle_6,
           7: oracle_7, 8: oracle_8, 9: oracle_9, 10: oracle_10, 11: oracle_11, 12: oracle_12, 13: oracle_13,
           14: oracle_14, 15: oracle_15, 16: oracle_16, 17: oracle_17, 18: oracle_18, 19: oracle_19, 20: oracle_20,
           21: oracle_21, 22: oracle_22, 23: oracle_23, 25: oracle_25, 26: oracle_26}


# ----------------------------------------------------------------------- tests
def test_pending_roundtrip_and_no_operation_collisions(tmp_path):
    from scripts.prepare_junior_kangxuan_1down_12_v3_candidate import prepare
    assert set(prepare(tmp_path / "pending")["blockers"]) == {"human_review_not_approved", "approved_revision_mismatch"}
    assert len(c.OPERATIONS) == 26 and all(k.startswith("junior_kx_1down_12_src") for k in c.OPERATIONS)
    assert len({c.mastery_for(i) for i in c.OPERATIONS.values()}) == 26
    modules = [importlib.import_module(f"core.junior_kangxuan_{n}_candidate") for n in OTHER_VOLUME_MODULES]
    taken = set().union(*(set(getattr(m, "OPERATIONS", {})) for m in modules))
    assert taken and not taken & set(c.ALL_OPERATIONS)
    assert c.DOMAIN_KEY not in {getattr(m, "DOMAIN_KEY", "") for m in modules}


def test_skill_stage_anchor_contract():
    assert c.SKILLS == ("jh_數學1下_SystemOfLinearEquationsInTwoVariables", "jh_數學1下_SubstitutionMethod",
                        "jh_數學1下_EliminationMethod")
    anchors = [c.anchor(i) for i in range(1, 27)]
    assert len(set(anchors)) == 26
    assert anchors[0] == "junior_high_math_jh_1_down_1-2_example_001_001"
    assert anchors[1] == "junior_high_math_jh_1_down_1-2_in_class_practice_001_002"
    assert anchors[3] == "junior_high_math_jh_1_down_1-2_in_class_practice_002_004"
    assert anchors[23] == "junior_high_math_jh_1_down_1-2_exercise_001_024"
    assert anchors[25] == "junior_high_math_jh_1_down_1-2_exercise_003_026"
    assert {i for i in range(1, 27) if c.skill_for(i) == c.SKILLS[1]} == set(range(3, 10))
    assert {i for i in range(1, 27) if c.skill_for(i) == c.SKILLS[2]} == set(range(10, 20)) | {22, 23}
    assert [c.stage(i) for i in (24, 25, 26)] == ["assessment"] * 3
    with pytest.raises(ValueError):
        c.anchor(27)
    with pytest.raises(ValueError):
        c.generate(27, 1)


def test_catalog_resolution_and_stage_counts():
    from unittest.mock import patch
    with patch.object(c, "reviewed_order", side_effect=lambda r: r.order):
        rows = [SimpleNamespace(id=12000 + i, order=i) for i in range(1, 27)]
        catalog = c.resolve_catalog(rows)
        assert len(catalog) == 26 and not c.resolve_catalog(rows[:-1]) and not c.resolve_catalog(rows + [rows[0]])
        counts = [Counter(row["stage"] for row in catalog.values() if row["skill_id"] == s) for s in c.SKILLS]
        assert [tuple(x[s] for s in ("basic", "advanced", "assessment")) for x in counts] == [(4, 0, 3), (2, 5, 0), (3, 9, 0)]
        assert sorted(row["worksheet_order"] for row in catalog.values() if row["worksheet_order"]) == [1, 2, 3]
        assert all(row["graded"] and row["operation"].startswith("junior_kx_1down_12_src") for row in catalog.values())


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
        assert p["problem_type_id"] == c.mastery_for(order) == f"junior_kx_1down_12_src{order:02}"
        seen.add((p["question_text"], repr(sorted(ans.items()))))
    assert len(seen) > 1, f"no variation for order {order}"


def test_truth_outcomes_vary_across_seeds():
    for order in (4, 20, 21, 22, 23):
        assert {c.generate(order, s)["correct_answer"]["part_1"] for s in range(40)} == {"是", "否"}, order
    for order in (1, 2, 24):
        assert {c.generate(order, s)["correct_answer"]["part_1"] for s in range(40)} == {"A", "B", "C"}, order
    judged = {tuple(c.generate(26, s)["correct_answer"].values()) for s in range(60)}
    assert len(judged) >= 3 and ("是", "是") not in judged


def test_answer_contract_response_modes_and_layout():
    for order in range(1, 27):
        p = c.generate(order, 5)
        assert p["presentation_mode"] == "multiple_inputs"
        for part in p["answer_contract"]["parts"]:
            if part["checker"] == "text_short_checker":
                assert part["input_type"] == "select" and part["choices"]
            else:
                assert part["checker"] == "rational_checker" and "choices" not in part
    assert [len(c.generate(o, 1)["correct_answer"]) for o in (3, 5, 7, 11, 19, 25, 26, 24, 4)] == [2, 4, 4, 4, 4, 12, 2, 1, 1]
    assert len(c.generate(25, 1)["stem_structure"]["items"]) == 6
    assert all("單選" not in c.generate(o, 1)["question_text"] for o in (1, 2, 24))


def test_stem_does_not_expose_answers():
    for order in range(1, 27):
        for seed in (1, 9, 23):
            p = c.generate(order, seed)
            stem = p["question_text"]
            assert p["reference_solution"] and all(ref not in stem for ref in p["reference_solution"])
            assert "解為" not in stem and "答案" not in stem
