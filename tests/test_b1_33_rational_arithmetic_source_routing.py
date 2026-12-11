"""B1 3-3 rational arithmetic source topology and student feedback regression."""
from __future__ import annotations

import re

import pytest

from core.domain.polynomial_domain import build_polynomial_matrix


def _matrix(source: str, *, seed: int = 0) -> dict:
    return build_polynomial_matrix(
        seed=seed,
        domain_operation="rational_expression_arithmetic",
        constraints={
            "source_problem_text": source,
            "source_question_text": source,
            "presentation_mode": "short_answer",
        },
    )


def _items(matrix: dict) -> list[str]:
    return re.findall(r"\$([^$]+)\$", matrix["question"])


@pytest.mark.parametrize(
    ("source", "expected_operators"),
    [
        (
            r"化簡下列各式：(1)$\frac{{{x}^{2}}-1}{{{x}^{2}}+x-12}\times \frac{{{x}^{2}}-16}{{{x}^{2}}-3x-4}$"
            r" (2)$\frac{{{x}^{2}}+x}{{{x}^{2}}-25}\div \frac{x+1}{x-5}$",
            (r"\times", r"\div"),
        ),
        (
            r"化簡下列各式：(1)$\frac{x+3}{x-1}-\frac{5}{x-1}$ (2)$\frac{x+1}{x+2}-\frac{x}{x-4}$",
            (" - ", " - "),
        ),
        (
            r"化簡下列各式：（1）$\frac{x+2}{x-2}+\frac{3}{x-2}$ （2）$\frac{x-1}{x+1}-\frac{x+2}{x-3}$",
            (" + ", " - "),
        ),
        (
            r"化簡下列各式：(1)$\frac{2x+3}{x-1}-\frac{x+5}{x-1}$ (2)$\frac{x+1}{x-2}+\frac{2}{x+3}$",
            (" - ", " + "),
        ),
    ],
)
def test_each_source_subpart_keeps_its_operation(source, expected_operators):
    matrix = _matrix(source)
    items = _items(matrix)
    assert len(items) == 2
    assert all(operation in item for operation, item in zip(expected_operators, items))
    assert set(matrix["answer"]["value"]) == {"part_1", "part_2"}
    assert set(matrix["givens"]["excluded_by_part"]) == {"part_1", "part_2"}


def test_multipart_original_domain_is_retained_for_each_subpart():
    matrix = _matrix(
        r"化簡：(1)$\frac{x+3}{x-1}-\frac{5}{x-1}$ (2)$\frac{x+1}{x+2}-\frac{x}{x-4}$"
    )
    first, second = _items(matrix)
    first_den = re.findall(r"\\dfrac\{[^{}]+\}\{([^{}]+)\}", first)
    second_den = re.findall(r"\\dfrac\{[^{}]+\}\{([^{}]+)\}", second)
    assert first_den[0] == first_den[1]
    assert second_den[0] != second_den[1]
    assert len(matrix["givens"]["excluded_by_part"]["part_1"]) == 1
    assert len(matrix["givens"]["excluded_by_part"]["part_2"]) == 2
    assert "分母相同" in matrix["explanation_steps"][0]
    assert "通分" in matrix["explanation_steps"][1]
    assert r"\left(\dfrac{-" in first


def test_cancelled_same_denominator_returns_one_and_preserves_restriction():
    source = r"化簡：(1)$\frac{x+3}{x-1}-\frac{5}{x-1}$ (2)$\frac{x+1}{x+2}-\frac{x}{x-4}$"
    matrix = _matrix(source, seed=25)
    assert matrix["answer"]["value"]["part_1"] == "1"
    assert matrix["givens"]["excluded_by_part"]["part_1"] == [1]


def test_single_fraction_arithmetic_has_its_own_explanation():
    mul = _matrix(r"化簡$\frac{x^2-4}{x^2-3x+2}\times\frac{x-1}{x+2}$。")
    div = _matrix(r"化簡$\frac{x^2-4}{x^2-3x+2}\div\frac{x-1}{x+2}$。")
    assert "約" in mul["explanation_steps"][0]
    assert "倒數" in div["explanation_steps"][0]
    assert not any("餘式定理" in result["explanation_steps"][0] for result in (mul, div))


def test_coefficient_identity_routes_to_integer_pair_without_reduced_form():
    matrix = _matrix(
        r"已知$\frac{3}{3x-4}-\frac{1}{2x+1}=\frac{ax+b}{6{{x}^{2}}-5x-4}$，試求a、b之值。"
    )
    assert matrix["answer"]["value"] == {
        "part_1": str(matrix["givens"]["a"]),
        "part_2": str(matrix["givens"]["b"]),
    }
    assert "比較分子係數" in matrix["explanation_steps"][0]
    assert "require_reduced_rational" not in matrix["givens"]
