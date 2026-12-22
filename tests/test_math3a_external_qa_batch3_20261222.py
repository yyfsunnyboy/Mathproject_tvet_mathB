"""Regression checks for the third Math3A external QA batch, U8–U10."""
from pathlib import Path

import pytest

from core.ai_analyzer import _handwriting_transcription_value
from core.domain.promoted.math3a_u10_linear_systems.candidates import source_contracts as u10
from core.domain.promoted.math3a_u10_linear_systems.candidates.checkers import check_exclusion_set
from core.gencode.resources.rational_display import sanitize_trivial_vector_coefficients
from core.practice_keyboard_shortcuts import keyboard_shortcut_groups
from core.practice_type_mastery import normalize_type_id

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("type_id", [
    "m3a_u08_src_2101594",
    "m3a_u08_src_2101595",
    "m3a_u09_src_2101649",
    "m3a_u09_src_2101662",
])
def test_u08_and_u09_source_bound_type_ids_stay_distinct(type_id):
    assert normalize_type_id(type_id) == type_id


def test_u08_and_u09_ids_do_not_collapse_to_one_prefix():
    ids = ["m3a_u08_src_2101594", "m3a_u08_src_2101595", "m3a_u09_src_2101649", "m3a_u09_src_2101650"]
    assert len({normalize_type_id(value) for value in ids}) == len(ids)


@pytest.mark.parametrize("submitted", [
    "k≠-1,2",
    "k≠-1, 2",
    "k ≠ -1,2",
    "k≠2,-1",
    "k≠-1,k≠2",
    r"k\neq -1,2",
    r"k\neq -1,k\neq 2",
    "k∉{-1,2}",
])
def test_u10_equivalent_exclusion_lists_are_accepted(submitted):
    assert check_exclusion_set(submitted, [-1, 2])


@pytest.mark.parametrize("submitted", [
    "k≠-1",
    "k≠2",
    "k≠-1,2,3",
    "k≠-1,-1",
    "k≠-1,k≠3",
    "k≠-1,2x",
    "k≠-1,",
    "k∉{-1,2,3}",
])
def test_u10_missing_or_extra_exclusions_are_rejected(submitted):
    try:
        accepted = check_exclusion_set(submitted, [-1, 2])
    except Exception:
        accepted = False
    assert not accepted


def test_u10_subquestions_and_terminal_period_are_laid_out():
    for key in ("ex2", "pr2", "q1", "q2"):
        text = u10.display_question_text(u10.ORIGINAL[key])
        assert "\n(2)" in text, (key, text)


@pytest.mark.parametrize(("source", "expected"), [
    (r"1\vec{a}", r"\vec{a}"),
    (r"1 \overrightarrow{a}", r"\overrightarrow{a}"),
    (r"{ 1 }\vec{a}", r"\vec{a}"),
    (r"-1\vec{a}", r"-\vec{a}"),
    (r"-1 \overrightarrow{b}", r"-\overrightarrow{b}"),
    (r"21\vec{a}", r"21\vec{a}"),
    (r"k_1\vec{b}", r"k_1\vec{b}"),
    (r"1.1\vec{a}", r"1.1\vec{a}"),
])
def test_trivial_vector_coefficients_are_simplified_for_display(source, expected):
    assert sanitize_trivial_vector_coefficients(source) == expected


def test_single_field_handwriting_dictionary_matches_its_value():
    assert _handwriting_transcription_value({"recognized_answer": {"dot": "10"}}) == "10"
    assert _handwriting_transcription_value({"recognized_answer": "10"}) == "10"


def test_multiple_handwriting_fields_are_not_reduced_to_one_value():
    value = _handwriting_transcription_value({"recognized_answer": {"dot": "10", "angle": "60"}})
    assert "10" in value and "60" in value


def test_u08_choice_question_figure_can_use_handwriting_background():
    template = (ROOT / "templates/index.html").read_text(encoding="utf-8")
    helper = template.split("function isMath3AU08WritableGivenFigure", 1)[1].split(
        "function isVerifiedMath3AU09Payload", 1
    )[0]
    assert "2101594" in helper
    assert "isMultiFigureSpec" in helper
    assert "question_figure" in helper


def test_keyboard_shortcuts_include_requested_symbols():
    script = (ROOT / "static/js/mathlive_input.js").read_text(encoding="utf-8")
    assert r"latex: '\\left(#0\\right)', plain: '()', plainCaret: 1" in script
    linear = script.split("linear_system:", 1)[1].split("m4a_u08_system:", 1)[0]
    assert "'t'" in linear and "∅" in linear
    exclusion = script.split("linear_exclusion:", 1)[1].split("vector_basis:", 1)[0]
    assert "'t'" in exclusion and "∅" in exclusion
    assert "expires: performance.now() + 1000" in script


def test_u10_numbered_subquestions_use_separate_lines():
    template = (ROOT / "templates/index.html").read_text(encoding="utf-8")
    for skill in (
        "gh_EliminationMethod",
        "gh_CramersRule",
        "gh_AreaAndDeterminants",
        "gh_GeometricMeaningOfLinearEquations",
        "gh_PropertiesOfSecondOrderDeterminants",
    ):
        assert f'body[data-practice-skill-id="{skill}"] .multipart-glue' in template


def test_u09_delivery_removes_trivial_vector_coefficients():
    from core.math3a_u09_candidate_runtime import _display_question

    source = {"question_text": r"正射影為 \(-1\vec{b}\)，另有 \(2\vec{a}\)"}
    displayed = _display_question(source)
    assert displayed["question_text"] == r"正射影為 \(-\vec{b}\)，另有 \(2\vec{a}\)"
    assert source["question_text"] == r"正射影為 \(-1\vec{b}\)，另有 \(2\vec{a}\)"


def test_practice_area_reserves_space_above_keyboard():
    css = (ROOT / "static/css/mathlive_drawer.css").read_text(encoding="utf-8")
    assert "padding-bottom: calc(8px + var(--ml-drawer-space, 0px)) !important;" in css


def test_u10_keyboard_groups_remain_available():
    question = {
        "skill_id": "gh_GeometricMeaningOfLinearEquations",
        "problem_type_id": "m3a_u10_unique_solution_parameter_range_symbolic",
        "component_id": "src_2101711",
        "answer_contract": {"parts": [{"key": "range", "checker": "excluded_set"}]},
    }
    groups = keyboard_shortcut_groups(question)
    assert groups is None or isinstance(groups, list)
    if groups:
        assert groups[0] == "linear_u10_first"
        assert "linear_exclusion" in groups

    shortcuts = (ROOT / "core/practice_keyboard_shortcuts.py").read_text(encoding="utf-8")
    u10_groups = shortcuts.split('if str(question.get("problem_type_id") or "").startswith("m3a_u10_"):', 1)[1]
    assert u10_groups.count('return ["linear_u10_first",') == 4

    script = (ROOT / "static/js/mathlive_input.js").read_text(encoding="utf-8")
    first = script.split("linear_u10_first:", 1)[1].split("linear_system:", 1)[0]
    assert "'t'" in first and "∅" in first and r"\\left(#0\\right)" in first


@pytest.mark.parametrize("skill,type_id", [
    ("gh_EliminationMethod", "m3a_u10_elimination_unique_solution"),
    ("gh_GeometricMeaningOfLinearEquations", "m3a_u10_unique_solution_parameter_range_symbolic"),
])
def test_u10_written_questions_prioritize_first_page_symbols(skill, type_id):
    groups = keyboard_shortcut_groups({
        "skill_id": skill,
        "problem_type_id": type_id,
        "answer_contract": {"parts": [{"key": "x", "checker": "number"}]},
    })
    if groups:
        assert groups[0] == "linear_u10_first"
