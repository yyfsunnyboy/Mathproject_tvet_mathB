from fractions import Fraction
import re

import sympy as sp
from skills import gh_Sequence


def test_sequence_truth_claim_defined_for_every_positive_integer():
    n = sp.Symbol("n")
    observed = set()
    for seed in range(40):
        q = gh_Sequence.generate(seed=seed, component_id="src_12677")
        num, den = re.search(r"\\frac\{(.*)\}\{([^{}]*)\}\\right", q["question"]).groups()
        def polynomial(tex):
            return sp.sympify(re.sub(r"(?<=\d)n", "*n", tex.replace("^{2}", "**2")), locals={"n": n})
        numerator, denominator = polynomial(num), polynomial(den)
        assert all(not (root.is_Integer and root > 0) for root in sp.solve(denominator, n))
        k = int(re.findall(r"\$(\d+)\$", q["question"])[0])
        claim_tex = q["question"].split("$")[-2].replace(" ", "")
        claim = Fraction(re.sub(r"\\frac\{(-?\d+)\}\{(\d+)\}", r"\1/\2", claim_tex))
        actual = Fraction(str((numerator / denominator).subs(n, k)))
        truth = actual == claim
        observed.add(truth)
        values = {c["label"]: c["value"] for c in q["choices"]}
        assert values[q["correct_answer"]] == chr(9675 if truth else 215)
    assert observed == {True, False}


def test_negative_geometric_ratio_and_all_four_required_outputs():
    for seed in range(40):
        q = gh_Sequence.generate(seed=seed, component_id="src_12674")
        raw_terms = q["question"].split("$")[1].split(",")
        first, second, third, _, target = [Fraction(p.replace("\\", "").strip()) if p.strip() != r"\ldots" else None for p in raw_terms]
        ratio = second / first
        assert ratio < 0 and second * ratio == third
        parts = q["answer_contract"]["parts"]
        assert len(parts) == 4
        index = int(re.search(r"\$(\d+)\$", q["question"])[1])
        expected = [first, ratio, first * ratio ** (index - 1), next(i for i in range(1, 90) if first * ratio ** (i-1) == target)]
        assert [Fraction(q["correct_answer"][p["key"]]) for p in parts] == expected
