"""Regression tests for source topology and mathematical uniqueness in B1 §3-3."""
from __future__ import annotations

import re

import pytest
from sympy import Poly, expand, parse_expr, roots, symbols
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    standard_transformations,
)

from core.domain.polynomial_domain import build_polynomial_matrix

x = symbols("x")
XFORMS = standard_transformations + (convert_xor, implicit_multiplication_application)
SEEDS = range(20)


def _matrix(source: str, seed: int) -> dict:
    return build_polynomial_matrix(
        seed=seed,
        domain_operation="polynomial_factoring",
        constraints={"source_problem_text": source},
    )


def _math(text: str):
    plain = re.sub(r"\\frac\{(-?\d+)\}\{(\d+)\}", r"(\1/\2)", text)
    plain = plain.replace(r"\left", "").replace(r"\right", "").replace("{", "").replace("}", "")
    return parse_expr(plain, transformations=XFORMS)


def _fields(matrix: dict) -> list[str]:
    return re.findall(r"\$([^$]+)\$", matrix["question_text"])


@pytest.mark.parametrize("seed", SEEDS)
def test_cross_multiplication_has_one_integer_monic_factor(seed):
    matrix = _matrix("利用十字交乘法因式分解$2x^{2}+5x-3$，求$a+b+c$。", seed)
    poly = Poly(_math(_fields(matrix)[0]), x)
    integer_roots = [value for value in roots(poly) if value.is_integer is True]
    assert len(integer_roots) == 1
    c = -integer_roots[0]
    a, b = poly.exquo(Poly(x + c, x)).all_coeffs()
    assert int(matrix["answer"]["value"]) == a + b + c


@pytest.mark.parametrize("seed", SEEDS)
def test_geometry_enforces_positive_side_lengths(seed):
    rectangle = _matrix("已知一長方形的面積為$9x^2+6x+1-y^2$，求周長？", seed)
    fields = _fields(rectangle)
    area, permitted = _math(fields[0]), fields[-1]
    base = _math(permitted.split(">|y|")[0])
    y = symbols("y")
    assert expand(area - (base - y) * (base + y)) == 0
    assert expand(_math(rectangle["answer"]["value"]) - 4 * base) == 0

    cuboid = _matrix("長方體相鄰三面面積分別為$x^2$、$x^2$、$x^2$，求體積。", seed)
    first, second, third, domain = _fields(cuboid)
    assert domain.startswith("x>")
    lower = _math(domain.removeprefix("x>"))
    volume = _math(cuboid["answer"]["value"])
    for witness in (lower + 1, lower + 5):
        areas = [_math(face).subs(x, witness) for face in (first, second, third)]
        assert all(area > 0 for area in areas)
        actual = volume.subs(x, witness)
        assert actual > 0 and actual**2 == areas[0] * areas[1] * areas[2]


@pytest.mark.parametrize(
    "source, stem_patterns",
    [
        (r"因式分解下列各式：(1)$(x-1)^2-3(x-1)$ (2)$x^3-x^2+5x-5$",
         (r"\\left\(.+\\right\)\^2-\d+\\left", r"^x\^\{3\}")),
        (r"因式分解下列各式：(1)$5(x+1)-(x+1)^2$ (2)$x^3-3x^2+3x-9$",
         (r"^\d+\\left.+-\\left.+\^2$", r"^x\^\{3\}")),
        (r"利用乘法公式因式分解：(1)$x^2+4x+4$ (2)$25x^2-20x+4$",
         (r"^x\^\{2\} \+", r"^\d+x\^\{2\} - \d+x \+ \d+$")),
        (r"利用乘法公式因式分解：(1)$x^3-27$ (2)$x^4-256$ (3)$a^3+8b^3$",
         (r"^x\^3-", r"^x\^\{4\}", r"^a\^3\+\d*b\^3$")),
        (r"利用乘法公式因式分解：(1)$x^3+8$ (2)$125x^3-27$",
         (r"^x\^3\+", r"^\d+x\^3-")),
    ],
)
@pytest.mark.parametrize("seed", SEEDS)
def test_keeps_each_source_subproblem_and_its_answer(source, stem_patterns, seed):
    matrix = _matrix(source, seed)
    fields = _fields(matrix)
    parts = matrix["answer"]["parts"]
    assert len(fields) == len(stem_patterns) == len(parts)
    for number, (expression, pattern) in enumerate(zip(fields, stem_patterns), 1):
        assert re.search(pattern, expression), expression
        assert expand(_math(expression) - _math(parts[f"part_{number}"])) == 0
