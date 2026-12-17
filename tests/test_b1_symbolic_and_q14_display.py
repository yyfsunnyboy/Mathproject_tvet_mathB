"""Regressions for B1-N1 (actual divisors) and B1-N4 (omit unit coefficient)."""
import re
from importlib import import_module

import sympy as sp

from core.b1_worked_solution import b1_worked_solution, expression
from test_b1_remainder_factor_worked_solutions import student  # noqa: F401

REM = "vh_數學B1_RemainderTheorem"
FAC = "vh_數學B1_FactorTheorem"


def test_symbolic_solution_matches_each_ordered_stem_divisor_across_80_variants():
    mod = import_module(f"skills.{REM}")
    count = 0
    for eid in (4638, 4640, 4664, 4666):
        for seed in range(20):
            q = mod.generate(component_id=f"src_{eid}", seed=seed)
            divisors = re.findall(r"\([12]\) \$([^$]+)\$", q["question_text"])
            solution = b1_worked_solution(q)["steps"][1:]
            assert len(divisors) == len(solution) == 2
            for index, (divisor, step) in enumerate(zip(divisors, solution), 1):
                root = sp.solve(expression(divisor), sp.Symbol("x"))[0]
                shown = re.search(r"令 \$([^$]+)=0\$", step).group(1)
                assert expression(shown) == expression(divisor), (eid, seed, index, step)
                assert f"解得 $x={root}$" in step
                assert f"餘式為 $f({root})$" in step
                assert q["correct_answer"][f"part_{index}"] == f"f({root})"
            count += 1
    assert count == 80


def test_symbolic_divisors_and_roots_in_live_checked_feedback(student):
    for eid in (4638, 4640, 4664, 4666):
        for seed in (0, 7, 83):
            q = student.get("/get_next_question", query_string={
                "skill": REM, "component_id": f"src_{eid}", "gen_seed": seed, "level": 1,
            }).get_json()
            assert q["component_id"] == f"src_{eid}" and "worked_solution" not in q
            stem_divisors = re.findall(r"\([12]\) \$([^$]+)\$", q["question_text"])
            assert len(stem_divisors) == 2
            actual_roots = [sp.solve(expression(divisor), sp.Symbol("x"))[0] for divisor in stem_divisors]
            kwargs={"skill_id": REM, "question_uid": q["question_uid"], "problem_type_id": q["problem_type_id"]}
            reply = student.post("/check_answer", json={**kwargs, "answer": {"part_1": "f(99)", "part_2": "f(99)"}}).get_json()
            assert reply["correct"] is False
            steps = reply["worked_solution"]["steps"]
            shown = [re.search(r"令 \$([^$]+)=0\$", step).group(1) for step in steps[1:]]
            assert [expression(term) for term in shown] == [expression(term) for term in stem_divisors]
            correct = {f"part_{i}": f"f({r})" for i, r in enumerate(actual_roots, 1)}
            regrade = student.post("/check_answer", json={**kwargs, "answer": correct}).get_json()
            assert regrade["correct"] is True and regrade["worked_solution"]["steps"] == steps


def test_q14_generator_omits_unit_coeff_in_both_worked_equations():
    mod = import_module(f"skills.{FAC}")
    x, a = sp.symbols("x a")
    unit = 0
    for seed in range(120):
        q = mod.generate(component_id="src_4711", seed=seed)
        stem = q["question_text"]
        g = q["math_core"]["givens"]
        expr = re.search(r"\$f\(x\)=([^$]+)\$", stem).group(1)
        polynomial = expression(expr)
        common = x - g["r"]
        _, remainder = sp.div(polynomial, common, x)
        assert remainder == 0
        step = q["solution_steps"][-1]
        if abs(g["c"]) == 1:
            unit += 1
            assert "1a" not in step and "：a+" in step and "所以 a=" in step
        else:
            assert f"{g['c']**2}a+" in step and f"所以 {g['c']**2}a=" in step
        assert polynomial.subs({x: g["c"], a: sp.Rational(g["a"])}) == 0
        assert b1_worked_solution(q)
    assert unit >= 10  # Actually exercised c = ±1, not only nonunit roots.
