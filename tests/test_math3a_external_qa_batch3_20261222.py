"""Regression checks for the third Math3A external QA batch, U8–U10."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from core.ai_analyzer import _handwriting_transcription_value
from core.domain.promoted.math3a_u10_linear_systems.candidates import source_contracts as u10
from core.math3a_external_qa_runtime_adapter import _candidate_checker, adapt_question

check_exclusion_set = _candidate_checker("u10", inspection=True).check_exclusion_set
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


def test_promoted_math3a_packages_keep_catalog_hashes_and_candidates_match_approved_bundles():
    import hashlib

    catalog = json.loads((ROOT / "configs/gencode_promoted_capabilities.json").read_text(encoding="utf-8"))
    checked = 0
    for entry in catalog["domains"].values():
        name = str(entry.get("package_name") or "")
        if not name.startswith("math3a_"):
            continue
        for relative, digest in (entry.get("package_files") or {}).items():
            path = ROOT / "core/domain/promoted" / name / relative
            assert hashlib.sha256(path.read_bytes()).hexdigest() == digest, (name, relative)
            checked += 1
    assert checked > 0

    from core.gencode.reviewed_capability_promotion import preflight_reviewed_bundle

    revision_root = ROOT / "reports/math3a_external_qa_candidate_revisions"
    for package in ("math3a_u05_exponential_functions", "math3a_u10_linear_systems"):
        folder = revision_root / package / "revision_0002"
        bundle = json.loads((folder / "promotion_bundle.json").read_text(encoding="utf-8"))
        assert bundle["review"]["status"] == "human_approved"
        assert bundle["review"]["approved_by"] == "admin"
        assert bundle["review"]["approved_revision"] == 2
        for relative, digest in bundle["files"].items():
            assert hashlib.sha256((folder / "package" / relative).read_bytes()).hexdigest() == digest
            assert hashlib.sha256((ROOT / "core/domain/promoted" / package / relative).read_bytes()).hexdigest() == digest
        result = preflight_reviewed_bundle(folder)
        assert result["passed"] is True
        assert result["blockers"] == []


def test_u03_student_display_requests_both_angles():
    from core.math3a_external_qa_runtime_adapter import adapt_question

    question = adapt_question({
        "skill_id": "gh_TangentSumAndDifferenceFormulas",
        "component_id": "src_2101441",
        "question_text": "求兩直線的夾角。",
        "answer_contract": {"parts": [{"key": "angles", "label": "(2) 兩直線的夾角"}]},
    })
    assert question["question_text"].endswith("（請寫出兩個夾角，並用逗號分隔）")
    assert question["answer_contract"]["parts"][0]["label"] == "(2) 兩直線的夾角（兩個夾角，用逗號分隔）"


def test_u10_subquestions_and_terminal_period_are_laid_out():
    for key in ("ex2", "pr2", "q1", "q2"):
        text = adapt_question({
            "problem_type_id": "m3a_u10_display",
            "question_text": u10.ORIGINAL[key],
        })["question_text"]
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


def _feedback_texts(display):
    node = shutil.which("node")
    if not node:
        candidates = sorted(
            (Path.home() / ".cache" / "codex-runtimes").glob("*/dependencies/node/bin/node.exe")
        )
        node = str(candidates[0]) if candidates else None
    if not node:
        pytest.skip("Node.js runtime is required to render correct-answer feedback")
    script = r"""
function El(tag){this.tagName=tag.toUpperCase();this.children=[];this.dataset={};this.textContent='';}
El.prototype.appendChild=function(c){this.children.push(c);return c;};
El.prototype.setAttribute=function(){};
global.document={createElement:(t)=>new El(t)};
global.window=global;
require(process.argv[1]);
const root=new El('div');
window.CorrectAnswerFeedback.appendDisplay(root, JSON.parse(process.argv[2]));
const texts=[];
const walk=(n)=>{if(n.textContent)texts.push(n.textContent);for(const c of n.children)walk(c);};
walk(root);
process.stdout.write(JSON.stringify(texts));
"""
    completed = subprocess.run(
        [node, "-e", script, str(ROOT / "static/js/correct_answer_feedback.js"),
         json.dumps(display, ensure_ascii=False)],
        check=True, capture_output=True, text=True, encoding="utf-8",
    )
    return json.loads(completed.stdout)


def test_u04_true_false_wrong_feedback_shows_the_correct_choice():
    from core.gencode.answer_grading import build_correct_answer_display

    question = {
        "skill_id": "gh_SineAndCosineFunctionSuperposition",
        "problem_type_id": "m3a_u04_tf2",
        "answer_type": "single_choice",
        "answer_contract": {
            "answer_type": "single_choice",
            "choices": [{"label": "A", "text": "○"}, {"label": "B", "text": "×"}],
            "parts": [{
                "key": "choice",
                "label": "判斷",
                "checker": "single_choice",
                "canonical_answer": "A",
                "choices": [{"label": "A", "text": "○"}, {"label": "B", "text": "×"}],
            }],
        },
    }
    display = build_correct_answer_display(question)
    texts = _feedback_texts(display)
    assert "正確答案：" in texts
    assert any(text.strip() in {"A", "(A) ○", "A ○"} for text in texts), texts
    assert "正確選項：" not in texts


def test_single_choice_feedback_without_items_keeps_option_text():
    texts = _feedback_texts({
        "answer_type": "single_choice",
        "label": "正確選項",
        "option_text": "(B) ×",
    })
    assert "正確選項：(B) ×" in texts
