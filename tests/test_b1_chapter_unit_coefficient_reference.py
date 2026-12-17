"""B1 chapter 3 references must simplify unit coefficients without changing the math."""
import re
from importlib import import_module

import sympy as sp

from core.b1_worked_solution import expression


unit_coeff = re.compile(r"\(\s*[-−+]?1\s*\)\s*[abck]\b|(?<!\d)[-−+]?1[abck]\b")
x, a, b, k = sp.symbols("x a b k")


def _generate(suffix, cid, seed):
    module = import_module("skills.vh_數學B1_" + suffix)
    return module.generate(component_id=f"src_{cid}", seed=seed)


def test_true_q11_substitution_and_elimination_for_both_unit_signs():
    signs = set()
    for seed in range(80):
        q = _generate("RemainderTheorem", 4708, seed)
        g = q["math_core"]["givens"]
        steps = q["solution_steps"]
        assert not any(unit_coeff.search(s) for s in steps)
        expr, divisor1, r1, divisor2, r2, requested = re.findall(r"\$([^$]+)\$", q["question_text"])
        f = expression(expr[5:])
        p, q2 = [sp.solve(expression(divisor), x)[0] for divisor in (divisor1, divisor2)]
        known1, known2 = expression(r1), expression(r2)
        independent = sp.solve([f.subs(x, p)-known1, f.subs(x, q2)-known2], [a,b])
        assert independent == {a:g["a"],b:g["b"]}
        delta = p-q2
        if abs(delta) == 1:
            signs.add(int(delta))
            expected = "a" if delta == 1 else "-a"
            assert f"得 {expected}={delta*independent[a]}" in steps[1]
        selected = next(o for o in q["choices"] if o["label"] == q["correct_answer"])
        assert expression(selected["text"].strip("$")) == expression(requested).subs(independent)
    assert signs == {-1, 1}


def test_chapter_q8_through_q14_references_have_no_unreduced_unit_coefficients():
    root_one = 0
    for suffix, ids in (("RemainderTheorem", (4721,4722,4707,4708,4709)), ("FactorTheorem", (4710,4711))):
        for cid in ids:
            for seed in range(80):
                q = _generate(suffix,cid,seed)
                steps = q["solution_steps"]
                assert steps and not any(unit_coeff.search(step) for step in steps), (cid, seed, steps)
                if cid == 4710:
                    divisor, formula, _ = re.findall(r"\$([^$]+)\$", q["question_text"])
                    r = sp.solve(expression(divisor),x)[0]
                    correct = sp.solve(expression(formula[5:]).subs(x,r),k)[0]
                    answer = next(o for o in q["choices"] if o["label"] == q["correct_answer"])
                    assert expression(answer["text"].strip("$")) == correct
                    if abs(r)==1:
                        root_one+=1
                        assert "：k=" in steps[1] and "除以 1 " not in steps[-1]
    assert root_one > 10
