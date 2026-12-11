from __future__ import annotations

import importlib
import re

import pytest
from sympy import FiniteSet, Symbol, expand, solve
from sympy.parsing.sympy_parser import (
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

from core.domain.polynomial_domain import build_polynomial_matrix


_X = Symbol("x")
_FRACTION = re.compile(r"\\dfrac\{([^{}]+)\}\{([^{}]+)\}")
_BASE = "agent_skills_v3.vh_數學B1_RationalEquation.components"
_SOURCE_FAMILIES = {
    4678: ("mixed",),
    4679: ("many_linear",),
    4680: ("exam",),
    4687: ("two_roots",),
    4688: ("same_numerator",),
    4689: ("extraneous",),
    4693: ("one_linear",),
    4698: ("two_roots",),
    4699: ("same_numerator",),
    4700: ("extraneous",),
    4705: ("one_linear",),
    4723: ("two_roots_choice",),
    4724: ("extraneous",),
}


def _parse(text):
    return parse_expr(
        text.replace("^", "**"),
        local_dict={"x": _X},
        transformations=standard_transformations + (implicit_multiplication_application,),
    )


def _oracle(stem):
    """Solve the exact prompt and independently keep each original denominator restriction."""
    fractions = _FRACTION.findall(stem)
    forbidden = FiniteSet(
        *(value for _, denominator in fractions for value in solve(_parse(denominator), _X))
    )
    left, right = _FRACTION.sub(lambda match: f"(({match[1]})/({match[2]}))", stem).split("=")
    lhs, rhs = _parse(left), _parse(right)
    candidate_roots = set(solve(lhs - rhs, _X))
    return fractions, forbidden, candidate_roots - set(forbidden)


def _generated(source, seed):
    component = importlib.import_module(f"{_BASE}.src_{source}.generate")
    return build_polynomial_matrix(
        seed=seed,
        domain_operation="rational_equation_solve",
        constraints={
            "source_problem_text": component.SOURCE_PROBLEM_TEXT,
            "presentation_mode": component.PRESENTATION_MODE,
        },
    )


@pytest.mark.parametrize("source", _SOURCE_FAMILIES)
def test_b1_33_rational_equations_preserve_source_and_exact_answers(source):
    for seed in range(20):
        question = _generated(source, seed)
        givens, answer = question["givens"], question["answer"]["value"]
        stem = givens["question_text"]
        kind = _SOURCE_FAMILIES[source][0]
        assert "x--" not in stem
        if kind == "mixed":
            stems = stem.split("$")
            _, first_excluded, first_roots = _oracle(stems[1])
            fractions, second_excluded, second_roots = _oracle(stems[3])
            assert len(fractions) == 2 and len(second_excluded) == 2
            assert first_roots == {int(answer["part_1"])}
            assert set(first_excluded) == set(givens["excluded_1"])
            assert not second_roots and answer["part_2"] == "無解"
            assert givens["solution_sets"] == {"part_2": []}
            continue
        if kind == "exam":
            a, b, c, p = (givens[key] for key in ("a", "b", "c", "p"))
            eq = stem.split("$")[9]
            assert "Q" in eq
            den_q = f"({a}x+({b}))"
            eq = re.sub(r"Q\\left\(\s*x\s*\\right\)", den_q, eq)
            eq = eq.replace(r"\left(", "(").replace(r"\right)", ")")
            _, excluded, roots = _oracle(eq)
            assert roots == {c}
            assert set(excluded) == {p, -b}
            assert int(answer) == a*a+b*b+c*c
            continue
        fractions, excluded, roots = _oracle(stem.split("$")[1])
        if kind in {"one_linear", "many_linear", "same_numerator", "extraneous"}:
            assert len(roots) == 1
            assert roots == {int(str(answer).removeprefix("x="))}
            assert set(excluded) == {_parse(str(v)) for v in givens["excluded"]}
        if kind == "one_linear":
            assert len(fractions) == 1
        elif kind == "many_linear":
            assert len(fractions) == 3 and all(
                not _parse(numerator).has(_X) for numerator, _ in fractions[:2]
            )
        elif kind == "same_numerator":
            assert len(fractions) == 2 and fractions[0][0] == fractions[1][0]
            assert len(excluded) == 2
        elif kind == "extraneous":
            assert len(fractions) == 3 and len(excluded) == 2
            assert givens["extraneous"] in excluded
            assert givens["extraneous"] not in roots
        elif kind == "two_roots":
            assert len(roots) == 2 and len(excluded) == 1
            assert set(givens["solution_sets"]["part_1"]) == roots
            assert [f"x={root}" for root in sorted(roots)] == answer.split(" 或 ")
        elif kind == "two_roots_choice":
            assert len(roots) == 2
            p = givens["p"]
            assert set(excluded) == {0, p}
            assert all(root**2 + root - p == 0 or expand(root**2 + root - p) == 0 for root in roots)


@pytest.mark.parametrize("source", [4678, 4687, 4698])
def test_exact_solution_grading_in_student_facade(source):
    facade = importlib.import_module("skills.vh_數學B1_RationalEquation")
    g = facade.generate(seed=9, component_id=f"src_{source}")
    assert g["component_id"] == f"src_{source}"
    expected = g["answer"]
    if source == 4678:
        parts = g["answer_contract"]["parts"]
        assert all(part["checker_key"] == "solution_set_checker" for part in parts)
        assert expected["part_2"] == "無解"
        assert facade.check(expected, expected, g)
        assert facade.check({"part_1": "x=" + expected["part_1"], "part_2": "∅"}, expected, g)
        assert not facade.check({**expected, "part_2": ""}, expected, g)
        assert not facade.check({**expected, "part_2": "0"}, expected, g)
    else:
        assert g["answer_contract"]["checker_key"] == "solution_set_checker"
        assert g["answer_contract"]["answer_type"] == "solution_set"
        first, last = [x.split("=")[-1] for x in expected.split(" 或 ")]
        assert facade.check(f"x={last}、x={first}", expected, g)
        assert facade.check(f"{last},{first}", expected, g)
        assert not facade.check(first, expected, g)
        assert not facade.check(f"{first},{last},875", expected, g)
        assert not facade.check(f"y={first}、y={last}", expected, g)
