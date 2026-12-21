"""Math4A unit 2 Stage 1 review stays bound to the exact Word/PDF pair and question labels."""
from collections import Counter
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from core import textbook_stage1_auto_review as review
from core.textbook_processor import find_general_high_source_skill_map
from core.textbook_source_dependency import compose_practice_stem, resolve_source_dependency
from core.textbook_stage1_gate import evaluate_row, private_use_symbols

ROOT = Path(__file__).resolve().parents[1]
SCOPE = {"curriculum": "general", "volume": "數學4A", "chapter": "單元2 空間向量的坐標表示法"}
SECTION = "2.空間向量的坐標表示法"
DOCX = "48dd23c246aa2d506400dd65648da30d02b14a4e3805ac0521150b7d9018eeb9"
PDF = "b6fbea8302fe3a8e8469bff32f0d4ae79a8ef5d1a16269e37094c7a361bc5c67"
SUMMARY = ROOT / "tests/fixtures/stage1_math4a_unit02_replay_summary.json"

FIGURE_PAGES = {
    "例題1": 3,
    "隨堂練習1": 4,
    "例題2": 5,
    "隨堂練習5": 9,
    "隨堂練習10": 15,
    "例題10": 17,
    "隨堂練習11": 17,
    "2習題 基礎題1": 18,
    "2習題 進階題11": 20,
    "2習題 進階題13": 20,
}


def _source():
    sources = json.loads((ROOT / "configs/stage1_verified_visual_regions.json").read_text(encoding="utf8"))["sources"]
    return next(source for source in sources if all(source.get(k) == v for k, v in SCOPE.items()))


def _summary():
    return json.loads(SUMMARY.read_text(encoding="utf-8"))


def _row(label, stem, solution="", notes=None):
    return SimpleNamespace(
        source_description=label,
        problem_text=stem,
        detailed_solution=solution,
        problem_type="",
        skill_id="",
        notes=json.dumps(notes or {}),
    )


def test_u02_review_is_pinned_to_both_source_hashes_scope_and_section(tmp_path, monkeypatch):
    source = _source()
    assert source["docx_sha256"] == DOCX and source["pdf_sha256"] == PDF
    assert source["require_docx_sha256"] is True
    assert source["section"] == SECTION
    pdf = tmp_path / "unit.pdf"
    pdf.write_bytes(b"different printing")
    assert review.verified_visual_regions(pdf, docx_sha256=DOCX, **SCOPE) is None
    monkeypatch.setattr(review, "_sha", lambda path: PDF)
    assert review.verified_visual_regions(pdf, docx_sha256=DOCX, **SCOPE) == source
    assert review.verified_visual_regions(pdf, docx_sha256="other-docx", **SCOPE) is None
    assert review.verified_visual_regions(pdf, docx_sha256=None, **SCOPE) is None
    assert review.verified_visual_regions(pdf, docx_sha256=DOCX, **{**SCOPE, "volume": "數學3A"}) is None
    entry = find_general_high_source_skill_map(*SCOPE.values())
    assert entry["section"] == SECTION
    summary = _summary()
    assert summary["scope"]["section"] == SECTION
    for run in ("baseline", "candidate"):
        assert summary[run]["sources"] == {"docx_sha256": DOCX, "pdf_sha256": PDF}
        assert {row["source_section"] for row in summary[run]["rows"]} == {SECTION}


def test_u02_question_count_is_40_with_19_chapter_end_items():
    source = _source()
    labels = list(source["verified_stems"])
    assert len(labels) == 40
    assert len(source["verified_stems"]) == 40
    assert sum(label.startswith("例題") for label in labels) == 10
    assert sum(label.startswith("隨堂練習") for label in labels) == 11
    chapter = [label for label in labels if label.startswith("2習題")]
    assert len(chapter) == 19
    assert sum("觀念澄清" in label for label in chapter) == 5
    assert sum("基礎題" in label for label in chapter) == 9
    assert sum("進階題" in label for label in chapter) == 5
    assert len(_summary()["candidate"]["rows"]) == 40


def test_u02_all_10_figure_questions_have_reviewed_regions_on_printed_pages():
    source = _source()
    assert set(source["regions"]) == set(FIGURE_PAGES)
    assert {label: specs[0]["page"] for label, specs in source["regions"].items()} == FIGURE_PAGES
    assert source["require_exact_visual_stem"] is True
    assert set(source["verified_stems"]) >= set(FIGURE_PAGES)
    assert source["regions"]["隨堂練習1"][0]["bbox"] == [348, 107, 518, 251]
    assert source["regions"]["隨堂練習1"][0]["erase_boxes"] == [[344, 116, 368, 135]]
    assert source["regions"]["隨堂練習11"][0]["bbox"] == [374, 510, 523, 627]
    assert source["regions"]["隨堂練習10"][0]["bbox"] == [436, 630, 518, 709]
    assert "例題9" not in source["regions"]
    for specs in source["regions"].values():
        for spec in specs:
            x0, y0, x1, y1 = spec["bbox"]
            assert 0 <= x0 < x1 <= 610 and 0 <= y0 < y1 <= 794


def test_u02_skill_map_assigns_all_40_sources_without_comprehensive_catchall():
    entry = find_general_high_source_skill_map(*SCOPE.values())
    assert entry["id"] == "general_math4a_u02_space_vector_coordinates_exact_20261221"
    assert entry["exact_source"] == {
        "publisher": "longteng", "count": 40, "docx_sha256": DOCX, "pdf_sha256": PDF,
    }
    titles = entry["titles"]
    assert len(titles) == 40
    assert Counter(titles.values()) == {
        "gh_SpatialCoordinateSystem": 13,
        "gh_CoordinateRepresentationOfSpaceVectors": 5,
        "gh_AdditionSubtractionAndScalarMultiplicationOfSpaceVectors": 8,
        "gh_LinearCombinationAndDivisionFormulaOfSpaceVectors": 14,
    }
    assert "gh_ComprehensiveExercises" not in titles.values()
    assert titles["2習題 觀念澄清3"] == "gh_CoordinateRepresentationOfSpaceVectors"
    assert titles["2習題 基礎題4"] == "gh_CoordinateRepresentationOfSpaceVectors"
    assert titles["2習題 觀念澄清4"] == "gh_AdditionSubtractionAndScalarMultiplicationOfSpaceVectors"
    assert titles["2習題 進階題10"] == "gh_AdditionSubtractionAndScalarMultiplicationOfSpaceVectors"
    assert titles["2習題 進階題11"] == "gh_LinearCombinationAndDivisionFormulaOfSpaceVectors"
    assert titles["2習題 進階題12"] == "gh_LinearCombinationAndDivisionFormulaOfSpaceVectors"
    assert titles["2習題 進階題14"] == "gh_LinearCombinationAndDivisionFormulaOfSpaceVectors"
    assert entry["standalone_practices"] == []
    assert entry["linked_examples"] == {
        "隨堂練習1": "例題1",
        "隨堂練習2": "例題2",
        "隨堂練習3": "例題3",
        "隨堂練習4": "例題4",
        "隨堂練習5": "例題5",
        "隨堂練習6": "例題5",
        "隨堂練習7": "例題6",
        "隨堂練習8": "例題7",
        "隨堂練習9": "例題8",
        "隨堂練習10": "例題9",
        "隨堂練習11": "例題10",
    }


def test_u02_example8_restores_printed_circled_equation_labels_and_keeps_private_use_gate():
    source = _source()
    spec = source["verified_stems"]["例題8"]
    repair = spec["detailed_solution_repair"]
    assert repair["require_pdf_sha256"] is True
    original = repair["text"]
    for mark in "①②③":
        original = original.replace(mark, "\uf700")
    assert hashlib.sha256(original.encode()).hexdigest() == repair["previous_sha256"]
    assert private_use_symbols(original) == ["U+F700"]
    assert private_use_symbols(repair["text"]) == []
    assert all(mark in repair["text"] for mark in "①②③")
    assert "由\\(①②\\)解得" in repair["text"]
    assert "代入\\(③\\)" in repair["text"]

    unresolved = _row("例題8", "已知空間中的一點", original)
    assert "solution_unresolved_private_use_symbol" in evaluate_row(unresolved)["blockers"]

    summary = _summary()
    baseline_row = next(row for row in summary["baseline"]["rows"] if row["label"] == "例題8")
    candidate_row = next(row for row in summary["candidate"]["rows"] if row["label"] == "例題8")
    assert baseline_row["detailed_solution_sha256"] == repair["previous_sha256"]
    assert baseline_row["solution_private_use_symbols"] == ["U+F700"]
    assert candidate_row["detailed_solution_sha256"] == hashlib.sha256(repair["text"].encode()).hexdigest()
    assert candidate_row["solution_private_use_symbols"] == []
    assert candidate_row["solution_circled_labels"] == ["①", "②", "③"]
    assert {"label": "例題8", "reasons": ["solution_unresolved_private_use_symbol"]} in summary["baseline"]["review_gate"]["blocked"]

    stem = (
        "已知空間中的一點 \\(P\\left ( { 1,\\ 5,\\ k } \\right )\\) 落在 "
        "\\(O\\left ( { 0,\\ 0,\\ 0 } \\right ),\\ A\\left ( { -2,\\ 2,\\ 0 } \\right ),\\ "
        "B\\left ( { 3,\\ 6,\\ -3 } \\right )\\) 三點決定的平面上，且 "
        "\\(\\overrightarrow{OP}=x\\overrightarrow{OA}\\ +y\\overrightarrow{OB}\\)，"
        "求 \\(x,\\ y,\\ k\\) 的值。"
    )
    assert hashlib.sha256(stem.encode()).hexdigest() == spec["stem_sha256"]
    for docx_hash, pdf_hash, solution, applies in [
        (DOCX, PDF, original, True),
        ("other", PDF, original, False),
        (DOCX, "other", original, False),
        (DOCX, PDF, original + " ", False),
    ]:
        row = _row("例題8", stem, solution)
        notes = {"pdf_visual_status": "NO_VISUAL_REQUIRED"}
        page = review.apply_verified_text_review(
            row, notes, source, docx_hash=docx_hash, pdf_hash=pdf_hash, page_count=20,
        )
        if applies:
            assert page == 14
            assert row.detailed_solution == repair["text"]
            assert private_use_symbols(row.detailed_solution) == []
            row.notes = json.dumps(notes)
            assert "solution_unresolved_private_use_symbol" not in evaluate_row(row)["blockers"]
        else:
            assert page is None
            assert row.detailed_solution == solution
            if solution == original:
                assert "solution_unresolved_private_use_symbol" in evaluate_row(row)["blockers"]


def test_u02_practice10_is_self_contained_and_keeps_link_to_example9():
    source = _source()
    spec = source["verified_stems"]["隨堂練習10"]
    original = (
        "承例題9，若指定範圍為 \\(\\frac { 1 } { 2 }\\le x\\le 1,\\ -1\\le y\\le \\frac { 1 } { 2 }\\)，"
        "則所有P點所形成區域的面積是 \\(\\overrightarrow{OA}\\) 與 \\(\\overrightarrow{OB}\\) 決定的平行四邊形面積之多少倍？"
    )
    assert hashlib.sha256(original.encode()).hexdigest() == spec["stem_sha256"]
    repaired = spec["problem_text_repair"]
    assert "承例題" not in repaired
    assert "兩個不平行的非零向量" in repaired
    assert "\\overrightarrow{OP}=x\\overrightarrow{OA}" in repaired
    assert "\\frac { 1 } { 2 }\\le x\\le 1,\\ -1\\le y\\le \\frac { 1 } { 2 }" in repaired
    assert spec["reviewed_linked_example"] == "例題9"
    assert spec["stem_repair_resolves_dependency"] is True
    assert spec["response_contract"]["reviewed_answer"] == "3/4"
    assert (1 - 1 / 2) * (1 / 2 - (-1)) == pytest.approx(3 / 4)

    candidate = next(row for row in _summary()["candidate"]["rows"] if row["label"] == "隨堂練習10")
    assert candidate["problem_text_sha256"] == hashlib.sha256(repaired.encode()).hexdigest()
    assert candidate["continues_example_text"] is False
    assert candidate["linked_example"] == "例題9"
    assert candidate["dependency_resolved_by_reviewed_stem_repair"] is True
    assert candidate["source_dependency_requires_example_data"] is None

    notes = {
        "source_dependency_resolution": {
            "resolved_by_reviewed_stem_repair": True,
            "requires_example_data": False,
        }
    }
    row = {
        "id": 1,
        "source_description": "隨堂練習10 [source_type=in_class_practice | linked_example=例題9]",
        "problem_text": repaired,
        "notes": json.dumps(notes, ensure_ascii=False),
    }
    example = {
        "id": 2,
        "source_description": "例題9 [source_type=textbook_example]",
        "problem_text": "設 \\(\\overrightarrow{OA}\\) 與 \\(\\overrightarrow{OB}\\) 為空間中兩個不平行的非零向量。",
        "notes": "{}",
    }
    resolution = resolve_source_dependency(row, [row, example])
    assert resolution["status"] == "related_only"
    assert resolution["linked_example"] == "例題9"
    assert compose_practice_stem(resolution, repaired) == repaired


@pytest.mark.parametrize("label", ["例題9", "隨堂練習4", "2習題 進階題10", "2習題 進階題12"])
def test_u02_misattributed_figures_are_named_by_hash(label):
    spec = _source()["verified_stems"][label]
    assert spec["misattributed_pictures"]
    assert all(len(digest) == 64 for digest in spec["misattributed_pictures"])
    candidate = next(row for row in _summary()["candidate"]["rows"] if row["label"] == label)
    assert candidate["assets"] == []
    assert candidate["pdf_visual_status"] == "NO_VISUAL_REQUIRED"


def test_u02_response_contracts_separate_explanation_and_drawing():
    stems = _source()["verified_stems"]
    parts = stems["隨堂練習2"]["response_contract"]["parts"]
    assert [part["mode"] for part in parts] == ["calculation", "explanation_reference"]
    assert [part["auto_grade"] for part in parts] == [True, False]
    drawing = stems["例題9"]["response_contract"]
    assert drawing["mode"] == "drawing_reference"
    assert drawing["auto_grade"] is False
    assert drawing["answer_input_type"] == "handwriting"


def test_u02_anonymous_summary_excludes_raw_response_content():
    text = SUMMARY.read_text(encoding="utf-8")
    for forbidden in (
        "replacement_token", 'problem_text"', 'detailed_solution"',
        "uploads/", "C:/Users", "C:\\Users", "C:/Projects",
    ):
        assert forbidden not in text
    summary = _summary()
    assert summary["entrypoint"] == "POST /textbook_importer_v3"
    assert summary["formal_import_performed"] is False
    assert summary["gencode_v3_started"] is False
    assert summary["student_grading_verified"] is False
    baseline = summary["baseline"]
    assert baseline["review_gate"]["status"] == "BLOCKED"
    assert baseline["review_gate"]["rows"] == 40
    assert baseline["review_gate"]["reasons"] == {
        "required_figure_missing": 4,
        "solution_unresolved_private_use_symbol": 1,
        "needs_review_flag": 1,
        "low_import_confidence": 1,
    }
    assert {item["label"] for item in baseline["review_gate"]["blocked"]} == {
        "2習題 基礎題1", "2習題 進階題10", "2習題 進階題11", "2習題 進階題12", "例題8",
    }
    assert baseline["review_gate"]["needs_review"] == [
        {"label": "隨堂練習11", "reasons": ["needs_review_flag", "low_import_confidence"]},
    ]
    assert {item["label"]: item["reasons"] for item in baseline["review_gate"]["blocked"]}["2習題 基礎題1"] == [
        "required_figure_missing"
    ]


def test_u02_isolated_replay_summary_is_ready_and_read_only():
    report = _summary()["candidate"]
    gate = report["review_gate"]
    assert gate["status"] == "READY" and gate["rows"] == 40
    assert gate["blocked"] == [] and gate["needs_review"] == []
    assert gate["reasons"] == {}
    assert report["result_gate"]["status"] == "READY"
    assert report["result_gate"]["blocked"] == 0
    assert report["result_gate"]["needs_review"] == 0
    assert report["http_statuses"] == [409, 200]
    assert report["http_errors"] == ["general_replacement_confirmation_required"]
    assert report["task_state"] == "completed"
    assert report["isolated_db_scope_unchanged"] is True
    assert report["isolated_scope_count_before"] == report["isolated_scope_count_after"] == 14
    assert report["formal_db_unchanged"] is True
    assert report["dry_run"] is True
    assert report["staged_rolled_back"] is True
    assert report["parsed_questions"] == 40
    assert report["mathtype_converted"] == report["mathtype_found"] == 385
    assert report["formula_failures"] == 0
    assert report["final_pdf_visual_status_counts"] == {"NO_VISUAL_REQUIRED": 30, "VISUAL_ATTACHED": 10}
    rows = report["rows"]
    assert len(rows) == 40
    figured = [row for row in rows if row["assets"]]
    assert {row["label"] for row in figured} == set(FIGURE_PAGES)
    assert report["figure_question_count"] == 10
    assert report["asset_count"] == 10
    source = _source()
    pages = {label: spec["page"] for label, spec in source["verified_stems"].items()}
    assert {row["label"]: row["pdf_page"] for row in rows} == pages
    for row in figured:
        expected = [(spec["page"], [float(v) for v in spec["bbox"]]) for spec in source["regions"][row["label"]]]
        actual = [(asset["source_page"], [float(v) for v in asset["bbox"]]) for asset in row["assets"]]
        assert actual == expected, row["label"]
        assert all(len(asset["sha256"]) == 64 for asset in row["assets"])
    assert all(not row["solution_private_use_symbols"] and not row["stem_private_use_symbols"] for row in rows)


def test_u02_replay_result_skills_and_links_match_exact_source_map():
    entry = find_general_high_source_skill_map(*SCOPE.values())
    rows = _summary()["candidate"]["rows"]
    assert {row["label"]: row["skill_id"] for row in rows} == entry["titles"]
    links = {row["label"]: row["linked_example"] for row in rows if row["linked_example"]}
    assert links == entry["linked_examples"]


def test_u02_replay_answer_status_is_explicit_and_grading_is_unverified():
    summary = _summary()
    rows = summary["candidate"]["rows"]
    assert all(row["correct_answer_status"] == "empty" for row in rows)
    assert {row["label"] for row in rows if row["detailed_solution_status"] == "populated"} == {
        f"例題{i}" for i in range(1, 11)
    }
    contracts = {row["label"]: row["response_contract"] for row in rows if row["response_contract"]}
    assert set(contracts) == {"隨堂練習2", "例題9", "隨堂練習10"}
    for contract in contracts.values():
        assert contract["recorded_in_notes_only"] is True
        assert contract["student_grading_verified"] is False
    assert contracts["例題9"]["auto_grade"] is False
    assert summary["student_grading_verified"] is False
