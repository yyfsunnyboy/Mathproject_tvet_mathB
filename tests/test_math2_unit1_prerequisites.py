import fractions
import re

import pytest

from core.gencode.answer_grading import grade_answer_for_current_question


@pytest.mark.parametrize("seed", (0, 1, 2, 7, 13, 41))
def test_prerequisites_have_independent_mathematical_answers(seed):
    from skills import gh_RecursiveRelation, gh_Sequence

    def take(mod, cid):
        q = mod.generate(component_id=cid, seed=seed)
        assert q["component_id"] == cid
        z = q["correct_answer"]
        assert grade_answer_for_current_question(z, q, q["skill_id"])["correct"]
        return q, z

    q, z = take(gh_Sequence, "src_12667_arithmetic_reconstruct")
    (i, a_i), (j, a_j) = [tuple(map(int, values)) for values in re.findall(r"a_\{(\d+)\}=(-?\d+)", q["question_text"])]
    d = fractions.Fraction(a_j-a_i, j-i)
    assert (fractions.Fraction(z["part_1"]), fractions.Fraction(z["part_2"])) == (a_i-d*(i-1), d)
    assert "第幾項" not in q["question_text"]

    q, z = take(gh_Sequence, "src_12667_first_negative")
    a, d = [int(x) for x in re.findall(r"\$(-?\d+)\$", q["question_text"])[:2]]
    n = int(z)
    assert a+(n-2)*d >= 0 > a+(n-1)*d

    q, z = take(gh_RecursiveRelation, "src_12687_growth_threshold")
    a, r, k = [int(x) for x in re.findall(r"\$(\d+)\$", q["question_text"])]
    n = int(z["part_2"])
    assert int(z["part_1"]) == r
    assert a*r**(n-2) <= k < a*r**(n-1)

    q, z = take(gh_Sequence, "src_12671_positive_ratio")
    import sympy as sp
    c = int(re.search(r"a_\{2\}\+(\d+)a_\{1\}", q["question_text"]).group(1))
    r = sp.sympify(z)
    assert r > 0 and sp.simplify(r*r-r-c) == 0
