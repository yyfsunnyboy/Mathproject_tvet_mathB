"""Regression checks for the Math4A external QA fixes of 2026-12-22."""
import base64
import copy
import json
import re
from pathlib import Path

import pytest

from core.handwriting_ai_check import (
    HandwritingCheckContext,
    build_handwriting_check_response,
    normalize_multi_part_handwriting_answer,
)
from core.practice_keyboard_shortcuts import keyboard_shortcut_groups
from core.practice_student_payload import _m4a_matrix_display

ROOT = Path(__file__).resolve().parents[1]


def _source(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def _matrix_parts(rows: int, cols: int) -> list[dict]:
    return [
        {
            "key": f"A_r{r}_c{c}",
            "role": "matrix_cell",
            "matrix_group": "A",
            "matrix_rows": rows,
            "matrix_cols": cols,
            "matrix_row": r,
            "matrix_col": c,
            "label": f"A 第{r}列第{c}行",
        }
        for r in range(1, rows + 1)
        for c in range(1, cols + 1)
    ]


def _matrix_context(problem_type_id: str = "m4a_u09_matrix_from_entry_formula") -> HandwritingCheckContext:
    parts = _matrix_parts(2, 2)
    answer = {"A_r1_c1": "5", "A_r1_c2": "8", "A_r2_c1": "6", "A_r2_c2": "9"}
    return HandwritingCheckContext(
        skill_id="gh_MatrixMeaningAndEquality",
        problem_type_id=problem_type_id,
        answer_type="multi_part",
        correct_answer=answer,
        answer_contract={"answer_type": "multi_part", "parts": parts},
    )


@pytest.mark.parametrize("unit", ["u06", "u07", "u08", "u09", "u10"])
def test_skill_assessment_stage_counts_mastery_for_math4a_units(unit):
    source = _source("core/routes/practice.py")
    block = source[source.index("skill_assessment_stage = ("):]
    block = block[:block.index("if current.get(\"chapter_assessment\") is True")]
    assert block.count(f'"m4a_{unit}_assessment_"') == 2
    assert 'not current.get("practice_stage_review")' in block
    assert 'not current.get("chapter_review_run_id")' in block


def test_chapter_assessment_still_uses_chapter_grading_unless_skill_stage():
    source = _source("core/routes/practice.py")
    assert 'if current.get("chapter_assessment") is True and not skill_assessment_stage:' in source


@pytest.mark.parametrize("relative", ["static/js/multipart_field_renderer.js", "templates/index.html"])
def test_ungrouped_area_field_keeps_its_input(relative):
    source = _source(relative)
    start = source.index("Fields without a group label")
    snippet = source[start:start + 300]
    assert "Array.from(byPart.entries()).map" in snippet
    assert "return named.map" not in snippet


def test_scaling_square_contract_has_eight_coordinates_and_area():
    source = _source("agent_domains_candidate/math4a_u10_matrix_applications/source_contracts.py")
    assert 'number_part("area", "(2) 四邊形 P′Q′R′S′ 的面積"' in source


@pytest.mark.parametrize("transcription", [
    "A = [[5, 8], [6, 9]]",
    r"A = \begin{bmatrix} 5 & 8 \\ 6 & 9 \end{bmatrix}",
])
def test_single_matrix_handwriting_maps_to_cells_without_subquestion_labels(transcription):
    mapped = normalize_multi_part_handwriting_answer(transcription, _matrix_context())
    assert mapped == {"A_r1_c1": "5", "A_r1_c2": "8", "A_r2_c1": "6", "A_r2_c2": "9"}


def test_single_matrix_mapping_keeps_wrong_entries():
    mapped = normalize_multi_part_handwriting_answer("[[5, 9], [6, 9]]", _matrix_context())
    assert mapped["A_r1_c2"] == "9"


def test_matrix_with_wrong_shape_does_not_fill_cells():
    mapped = normalize_multi_part_handwriting_answer("[[5, 8, 1], [6, 9, 1]]", _matrix_context())
    assert mapped == {"A_r1_c1": "", "A_r1_c2": "", "A_r2_c1": "", "A_r2_c2": ""}


def test_unreadable_single_matrix_is_uncertain_and_not_recorded():
    image_path = ROOT / "temp/math4a-qa-isolated/u09-handwriting-correct.png"
    if not image_path.exists():
        pytest.skip("synthetic handwriting image is local")
    image = base64.b64encode(image_path.read_bytes()).decode()
    response = build_handwriting_check_response(
        image_base64=image,
        ctx=_matrix_context(),
        ai_result={
            "recognized_answer": "矩陣內容看不清楚",
            "recognized_steps": [],
            "confidence": 0.9,
        },
        checker=lambda *args, **kwargs: False,
    )
    assert response["completion_state"] == "recognition_uncertain"
    assert response["should_record_attempt"] is False
    assert "(1)、(2)" not in str(response.get("feedback"))
    assert "尚未判分" in str(response.get("feedback"))


def test_nested_math_delimiters_and_coefficient_one_are_normalized():
    out = {
        "question_text": r"已知 \(X-\(\left[ 1 \right]\)=\(1A-2B\)\)",
        "answer_contract": {"parts": []},
    }
    _m4a_matrix_display(out)
    assert out["question_text"].count(r"\(") == 1
    assert "1A" not in out["question_text"]
    assert "A-2B" in out["question_text"]


@pytest.mark.parametrize(("group", "label", "expected"), [
    ("(1) AB", "AB 是否有意義", "是否有意義"),
    ("u", "u 的 x 坐標", "x 坐標"),
    ("(2)", "(2) a₂ =", "a₂ ="),
    ("(1) P′", "(1) P′ 的 x 坐標", "x 坐標"),
    ("(1) A⁴", "(1) A⁴ =", "="),
])
def test_duplicate_answer_labels_are_removed(group, label, expected):
    out = {"question_text": "", "answer_contract": {"parts": [{"group_label": group, "label": label}]}}
    _m4a_matrix_display(out)
    assert out["answer_contract"]["parts"][0]["label"] == expected


def test_matrix_group_label_keeps_only_subquestion_number():
    source = _source("static/js/multipart_field_renderer.js")
    assert "The matrix caption already names the matrix" in source
    assert "groupLabel.textContent = marker;" in source


def test_transition_choice_numbers_and_fractions_stay_readable():
    out = {
        "question_text": "",
        "answer_contract": {"parts": [{
            "key": "initial",
            "choices": [
                {"label": "④", "value": "4", "text": r"\(\left ( { \frac{1}{5},\ \frac{4}{5} } \right )\)"},
                {"label": "②", "value": "2", "text": r"\(\left ( { 1,0 } \right )\)"},
            ],
        }]},
    }
    _m4a_matrix_display(out)
    choices = out["answer_contract"]["parts"][0]["choices"]
    assert choices[0]["text"] == "④ ( 1∕5, 4∕5 )"
    assert choices[0]["value"] == "4"
    assert choices[1]["text"] == "② ( 1,0 )"


def test_u10_first_keyboard_page_has_degree_and_coordinates():
    source = _source("static/js/mathlive_input.js")
    group = source[source.index("m4a_u10_transform: ["):]
    group = group[:group.index("],")]
    assert r"'\u00b0'" in group
    assert "'x'" in group and "'y'" in group


def test_u09_matrix_cell_keyboard_has_coordinates_without_template():
    source = _source("static/js/mathlive_input.js")
    group = source[source.index("m4a_u09_matrix: literalKeys("):]
    group = group[:group.index("\n")]
    assert "'x'" in group and "'y'" in group
    question = {
        "problem_type_id": "m4a_u09_assessment_matrix_from_entry_formula",
        "answer_contract": {"parts": _matrix_parts(2, 3)},
    }
    assert "m4a_matrix_template" not in (keyboard_shortcut_groups(question) or [])


def test_chapter_correct_answer_advances_to_next_item():
    source = _source("templates/index.html")
    start = source.index("function handleCorrectAnswer(checkPayload)")
    snippet = source[start:start + 1200]
    assert "CHAPTER_ASSESSMENT.next_url" in snippet
    assert "window.location.assign(nextUrl)" in snippet


def test_handwriting_fill_back_waits_for_checker_and_process():
    source = _source("templates/index.html")
    start = source.index("Fill only after the existing checker and the process check have run.")
    before = source[start - 450:start]
    assert "recognition.process_correct !== false" in before
    assert "recognition.completion_state !== 'needs_process_revision'" in before


@pytest.mark.parametrize("unit", ["u06_lines_in_space", "u07_conditional_probability", "u08_linear_systems"])
def test_candidate_sources_use_lf_bytes(unit):
    for path in (ROOT / "agent_domains_candidate" / f"math4a_{unit}").glob("*.py"):
        assert b"\r\n" not in path.read_bytes(), path.name


def test_promoted_math4a_packages_are_unchanged_from_base():
    import subprocess

    changed = subprocess.check_output(
        ["git", "diff", "--name-only", "734ca233", "--", "core/domain/promoted"],
        cwd=ROOT,
        text=True,
    ).strip().splitlines()
    approved_math3a_revision_2 = {
        "core/domain/promoted/math3a_u05_exponential_functions/candidates/checkers.py",
        "core/domain/promoted/math3a_u05_exponential_functions/candidates/source_contracts.py",
        "core/domain/promoted/math3a_u10_linear_systems/candidates/checkers.py",
        "core/domain/promoted/math3a_u10_linear_systems/candidates/source_contracts.py",
    }
    # Elective A packages were legitimately introduced after this historical
    # 3A/4A baseline. Preserve the original assertion for all non-elective
    # packages, and independently pin the complete pre-elective-QA release.
    elective_prefix = "core/domain/promoted/elective_a"
    assert {name for name in changed if not name.startswith(elective_prefix)} <= approved_math3a_revision_2
    since_elective_release = subprocess.check_output(
        ["git", "diff", "--name-only", "763eec47", "--", "core/domain/promoted"],
        cwd=ROOT, text=True,
    ).strip().splitlines()
    assert all(name.startswith(elective_prefix) for name in since_elective_release)
    assert not any(name.startswith("core/domain/promoted/math4a_") for name in changed)
