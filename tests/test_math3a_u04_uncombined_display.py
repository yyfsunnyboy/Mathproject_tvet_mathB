"""The generated prompt must not hand out its own phase rewrite."""
import re

import pytest
from sympy import cos, latex, pi, simplify, sin, sqrt

from agent_domains_candidate.math3a_u04_superposition import checkers, source_contracts
from core.domain.promoted.math3a_u04_superposition.candidates import source_contracts as released

PHASES = {
    "ex1": [[(4, pi/4)], [(3, pi/6)], [(5, pi/3)]],
    "pr1": [[(3, pi/6), (4, pi/3)], [(5, pi/4), (6, pi/3)], [(7, pi/3), (3, pi/4)]],
    "ex2": [[(3, -pi/6)], [(4, -pi/4)], [(5, -pi/3)]],
    "pr2": [[(4, -pi/3), (5, -pi/6)], [(6, -pi/4), (3, -pi/3)], [(7, -pi/6), (4, -pi/4)]],
    "b1": [[(4, 3*pi/4), (6, -5*pi/6)], [(6, 2*pi/3), (3, -2*pi/3)], [(3, 5*pi/6), (5, -3*pi/4)]],
}

# Separate glyph positions and explicit signs rather than parsing as a
# simplified SymPy trig expression, so a leaked A sin(x+phi) cannot pass.
_PAIR = re.compile(r"(.+?)?\\sin x\s*([+-])\s*(.*?)\\cos x")


def _scalar(tex):
    return checkers.exact.parse_expr(tex.strip() or "1")


def _visible_pair(expr):
    match = _PAIR.fullmatch(expr)
    assert match, expr
    a, sign, b = match.groups()
    return _scalar(a or "1"), _scalar(b) * (-1 if sign == "-" else 1)


def _equations(payload):
    return re.findall(r"\\\(y=(.*?)\\\)", payload["question_text"])


@pytest.mark.parametrize("seed", range(1, 10))
@pytest.mark.parametrize("key", list(PHASES))
def test_generated_phase_prompt_retains_both_coefficients_and_grades(key, seed):
    q = source_contracts.build(key, seed)
    assert q == released.build(key, seed)
    visible = _equations(q)
    phase_rows = PHASES[key][(seed-1)%3]
    assert len(visible) == len(phase_rows)
    correct, plain_sum = {}, {}
    for n, (expr, (r, phi)) in enumerate(zip(visible, phase_rows), 1):
        a, b = _visible_pair(expr)
        assert simplify(a-r*cos(phi)) == 0 and simplify(b-r*sin(phi)) == 0
        correct[f"p{n}"] = latex(r) + r"\sin(x+(" + latex(phi) + "))"
        plain_sum[f"p{n}"] = expr
    assert checkers.grade(q, correct)
    assert not checkers.grade(q, plain_sum)


@pytest.mark.parametrize("seed", range(1, 10))
@pytest.mark.parametrize("key", ["ex3", "pr3", "b2"])
def test_generated_extrema_pairs_stay_visible_and_grade(key, seed):
    q = source_contracts.build(key, seed)
    assert q == released.build(key, seed)
    visible = _equations(q)
    rows = [
        [(5, 12), (3, 4)],
        [(8, 15), (7, 24)],
        [(9, 40), (20, 21)],
    ][(seed-1)%3]
    signs = {"ex3": [(1, 1), (-1, 1)], "pr3": [(1, -1), (-1, -1)], "b2": [(1, -1), (1, 1)]}[key]
    assert len(visible) == 2
    answer = {}
    for n, (expr, (a, b), (sa, sb)) in enumerate(zip(visible, rows, signs), 1):
        assert _visible_pair(expr) == (sa*a, sb*b)
        amplitude = sqrt(a**2+b**2)
        answer.update({f"max{n}": str(amplitude), f"min{n}": str(-amplitude)})
    assert checkers.grade(q, answer)


@pytest.mark.parametrize("key", ["ex5", "pr5", "b4", "ex6", "pr6", "b5", "tf1", "tf2", "tf3", "tf4"])
def test_shared_sine_prompt_paths_do_not_display_shifted_form(key):
    for seed in (1, 2, 3):
        q = source_contracts.build(key, seed)
        assert q == released.build(key, seed)
        assert r"\sin x" in q["question_text"] and r"\cos x" in q["question_text"]
        assert checkers.grade(q, q["answer"])


@pytest.mark.parametrize("key", list(PHASES) + ["ex3", "pr3", "b2"])
def test_approved_textbook_seed_zero_takes_exact_source_text(key):
    reviewed_source = {"local_key": key, "skill_id": source_contracts.OWNERS[key], "problem_text": "exact source"}
    assert released.build(key, 0, reviewed_source=reviewed_source)["question_text"] == "exact source"
