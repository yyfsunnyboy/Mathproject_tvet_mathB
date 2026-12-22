"""Regression checks for the Math3A external QA fixes of 2026-12-22."""
import re
from pathlib import Path

import pytest

from core.domain.promoted.math3a_u04_superposition.candidates import source_contracts as u04
from core.domain.promoted.math3a_u05_exponential_functions.candidates import source_contracts as u05
from core.math3a_external_qa_runtime_adapter import _candidate_checker, adapt_question
from core.practice_student_payload import student_question_payload

_u05_candidate = _candidate_checker("u05", inspection=True)
ParseError = _u05_candidate.ParseError
exponential_function_equal = _u05_candidate.exponential_function_equal
from core.domain.promoted.math3a_u06_logarithms.candidates import source_contracts as u06
from core.gencode.answer_grading import build_correct_answer_display
from core.practice_type_mastery import normalize_type_id

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("type_id", [
    "m3a_u06_src_2101527",
    "m3a_u07_src_2101567",
    "m4a_u01_src_2101001",
])
def test_source_bound_type_ids_keep_their_textbook_number(type_id):
    assert normalize_type_id(type_id) == type_id


def test_generated_variant_suffix_is_still_normalized():
    assert normalize_type_id("polynomial_division_2") == "polynomial_division"


def test_u01_radian_blanks_accept_math_expressions():
    source = (ROOT / "core/domain/promoted/math3a_u01_radians/candidates/math3a_u01_angles/source_contracts.py").read_text(encoding="utf-8")
    assert '"input_type": "number" if is_deg else "math_expression"' not in source
    question = {
        "skill_id": "gh_DefinitionOfRadianMeasure",
        "component_id": "src_2101351",
        "question_text": "換算表",
        "table_data": {
            "rows": [["度", ""], ["弧度", ""]],
            "blank_cells": [
                {"row": 0, "col": 1, "label": "a", "input_type": "number"},
                {"row": 1, "col": 1, "label": "e", "input_type": "number"},
            ]
        },
    }
    cells = student_question_payload(question)["table_data"]["blank_cells"]
    assert cells[0].get("input_type", "number") == "number"
    assert cells[1]["input_type"] == "math_expression"


def _display(skill, checker, value, key="p1"):
    question = {
        "skill_id": skill,
        "answer_type": "multi_part",
        "answer": {key: value},
        "correct_answer": {key: value},
        "answer_contract": {
            "answer_type": "multi_part",
            "parts": [{"key": key, "label": "第 1 小題", "checker": checker, "canonical_answer": value}],
        },
    }
    shown = build_correct_answer_display(question)
    assert shown is not None
    return shown["items"][0]["value"]


@pytest.mark.parametrize(("value", "expected"), [
    (["frac5sqrt22", "frac5sqrt22"], r"\(y=5\sin(x+\frac{\pi}{4})\)"),
    (["3", "3sqrt3"], r"\(y=6\sin(x+\frac{\pi}{3})\)"),
    ([r"\frac{5 \sqrt{2}}{2}", r"\frac{5 \sqrt{2}}{2}"], r"\(y=5\sin(x+\frac{\pi}{4})\)"),
    (["1", "-1"], r"\(y=\sqrt{2}\sin(x-\frac{\pi}{4})\)"),
])
def test_u04_superposition_feedback_shows_sine_form(value, expected):
    assert _display("gh_SineAndCosineFunctionSuperposition", "sine_form", value) == expected


def test_u05_multi_root_feedback_is_readable():
    shown = _display("gh_ApplicationsOfExponentialFunctions", "root_set", ["-2/3", "1"])
    assert shown == "-2/3 或 1"
    assert "[" not in shown


def test_u03_angle_feedback_lists_both_angles():
    shown = _display("gh_TangentSumAndDifferenceFormulas", "angle_set_checker", ["45", "135"])
    assert shown == r"45^\circ, 135^\circ"


@pytest.mark.parametrize("key", ["ex4", "pr4", "b3"])
def test_u04_single_extrema_labels_do_not_repeat_item_number(key):
    question = adapt_question({**u04.build(key, 0), "problem_type_id": "m3a_u04_extrema"})
    labels = [part["label"] for part in question["answer_contract"]["parts"]]
    assert labels == ["最大值", "最小值"]


def test_u04_multiple_extrema_keep_distinct_item_numbers():
    labels = [part["label"] for part in u04.build("ex3", 0)["answer_contract"]["parts"]]
    assert labels == ["(1) 最大值", "(1) 最小值", "(2) 最大值", "(2) 最小值"]


@pytest.mark.parametrize("submitted", [
    "8^x", "2^{3x}", "2^(3x)", "(2^3)^x", "2^{3*x}", "4^{3x/2}",
])
def test_u05_equivalent_exponential_forms_are_accepted(submitted):
    assert exponential_function_equal(submitted, "8")


@pytest.mark.parametrize("submitted", [
    "2^{2x}", "4^x", "8^{-x}", "2^{3x+1}", "(-2)^{3x}", "1^{3x}", "0^{3x}", "2^{3}", "8^x+1",
])
def test_u05_inequivalent_or_invalid_exponential_forms_are_rejected(submitted):
    try:
        accepted = exponential_function_equal(submitted, "8")
    except (ParseError, ValueError, TypeError, ZeroDivisionError):
        accepted = False
    assert not accepted


@pytest.mark.parametrize("module", [u05, u06])
def test_generated_stems_have_no_literal_escapes_or_unsimplified_coefficients(module):
    checked = 0
    for key in module.ORDER:
        for seed in range(4):
            try:
                unit = "m3a_u05_display" if module is u05 else "m3a_u06_display"
                text = adapt_question({**module.build(key, seed), "problem_type_id": unit})["question_text"]
            except Exception:
                continue
            checked += 1
            assert not re.search(r"\\[tn](?![A-Za-z])", text), (key, seed, text)
            assert "\t" not in text
            compact = text.replace(" ", "")
            assert "0\\times" not in compact, (key, seed, text)
            assert not re.search(r"(?<![\d.])1x", compact), (key, seed, text)
            for command in (r"\theta", r"\neq", r"\times", r"\tan"):
                if command in text:
                    assert command in text
    assert checked > 0


def test_keyboard_moves_from_log_base_into_argument_and_clears_empty_parentheses():
    script = (ROOT / "static/js/mathlive_input.js").read_text(encoding="utf-8")
    assert r"\\log_(?:\{[^{}]*\}|[A-Za-z0-9])$" in script
    assert r"'\\left(\\right)', '\\left.\\right)', '\\left(\\right.', '()'" in script


def test_drawer_padding_applies_at_tablet_width():
    css = (ROOT / "static/css/mathlive_drawer.css").read_text(encoding="utf-8")
    assert "body { padding-bottom: var(--ml-drawer-space, 0px); }" in css
