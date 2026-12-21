"""Math4A unit 1 Stage 1 review stays bound to the exact Word/PDF pair and question labels."""
from collections import Counter
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from core import textbook_stage1_auto_review as review
from core.textbook_processor import find_general_high_source_skill_map
from core.textbook_stage1_gate import evaluate_row

ROOT = Path(__file__).resolve().parents[1]
SCOPE = {"curriculum": "general", "volume": "數學4A", "chapter": "單元1 空間概念"}
DOCX = "05da282e9526366adf9c8993e0b9b7740211033c16f1da85509522ed6b1b54c7"
PDF = "818c5138d58e2c13f8386490dc7b0edf59553d5982fa24b16a971bc05fc2d0cb"
SUMMARY = ROOT / "tests/fixtures/stage1_math4a_unit01_replay_summary.json"

FIGURE_PAGES = {
    "例題1": 4, "隨堂練習1": 4, "例題2": 6, "隨堂練習2": 6, "例題3": 8, "隨堂練習3": 8,
    "例題4": 11, "隨堂練習4": 11, "例題5": 13, "隨堂練習5": 13, "例題6": 14,
    "隨堂練習6": 15, "隨堂練習7": 17,
    "1習題 基礎題1": 18, "1習題 基礎題2": 18,
    "1習題 基礎題3": 19, "1習題 基礎題4": 19, "1習題 基礎題5": 19, "1習題 進階題6": 19,
    "1習題 進階題7": 20, "1習題 進階題8": 20, "1習題 進階題9": 20,
}


def _source():
    sources = json.loads((ROOT / "configs/stage1_verified_visual_regions.json").read_text(encoding="utf8"))["sources"]
    return next(source for source in sources if all(source.get(k) == v for k, v in SCOPE.items()))


def test_u01_review_is_pinned_to_both_source_hashes_and_scope(tmp_path, monkeypatch):
    source = _source()
    assert source["docx_sha256"] == DOCX and source["pdf_sha256"] == PDF
    pdf = tmp_path / "unit.pdf"
    pdf.write_bytes(b"different printing")
    assert review.verified_visual_regions(pdf, docx_sha256=DOCX, **SCOPE) is None
    monkeypatch.setattr(review, "_sha", lambda path: PDF)
    assert review.verified_visual_regions(pdf, docx_sha256=DOCX, **SCOPE) == source
    assert review.verified_visual_regions(pdf, docx_sha256="other-docx", **SCOPE) is None
    assert review.verified_visual_regions(pdf, docx_sha256=None, **SCOPE) is None
    assert review.verified_visual_regions(pdf, docx_sha256=DOCX, **{**SCOPE, "volume": "數學3A"}) is None
    summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
    for run in ("baseline", "candidate"):
        assert summary[run]["sources"] == {"docx_sha256": DOCX, "pdf_sha256": PDF}


def test_u01_all_22_figure_questions_have_reviewed_regions_on_printed_pages():
    source = _source()
    assert set(source["regions"]) == set(FIGURE_PAGES)
    assert {label: specs[0]["page"] for label, specs in source["regions"].items()} == FIGURE_PAGES
    assert len(source["verified_stems"]) == 27
    assert set(source["verified_stems"]) >= set(FIGURE_PAGES)
    assert source["require_exact_visual_stem"] is True
    # Adjusted bounds keep clipped labels and exclude neighboring stem text.
    assert source["regions"]["例題4"][0]["bbox"] == [344, 109, 523, 222]
    assert source["regions"]["隨堂練習7"][0]["bbox"] == [393, 464, 515, 614]
    assert source["regions"]["隨堂練習7"][1]["bbox"] == [144, 552, 367, 638]
    assert source["regions"]["1習題 進階題8"][0]["bbox"] == [408, 260, 542, 366]
    assert source["regions"]["1習題 進階題9"][0]["bbox"] == [196, 480, 406, 580]
    workspace, = source["answer_workspaces"]["隨堂練習7"]
    assert workspace["docx_picture_sha256"] == "3567ee6c7967654d571766659ef697b13062a819723d99e800d61efb8e90dec5"
    for specs in source["regions"].values():
        for spec in specs:
            x0, y0, x1, y1 = spec["bbox"]
            assert 0 <= x0 < x1 <= 610 and 0 <= y0 < y1 <= 794


def test_u01_skill_map_assigns_all_27_sources_without_comprehensive_catchall():
    entry = find_general_high_source_skill_map(*SCOPE.values())
    assert entry["exact_source"] == {
        "publisher": "longteng", "count": 27, "docx_sha256": DOCX, "pdf_sha256": PDF,
    }
    titles = entry["titles"]
    assert len(titles) == 27
    assert Counter(titles.values()) == {
        "gh_LineToLineRelationships": 5,
        "gh_LineToPlaneRelationships": 11,
        "gh_PlaneToPlaneRelationships": 3,
        "gh_ThreePerpendicularsTheorem": 7,
        "gh_PointLinePlaneBasicFacts": 1,
    }
    assert "gh_ComprehensiveExercises" not in titles.values()
    assert [titles[f"1習題 觀念澄清{i}"] for i in range(1, 6)] == [
        "gh_LineToLineRelationships", "gh_LineToLineRelationships",
        "gh_LineToPlaneRelationships", "gh_LineToPlaneRelationships",
        "gh_PointLinePlaneBasicFacts",
    ]
    assert titles["1習題 基礎題3"] == "gh_LineToPlaneRelationships"
    assert titles["1習題 進階題9"] == "gh_LineToPlaneRelationships"
    assert titles["隨堂練習7"] == "gh_ThreePerpendicularsTheorem"
    assert entry["standalone_practices"] == ["隨堂練習7"]
    assert entry["linked_examples"] == {f"隨堂練習{i}": f"例題{i}" for i in range(1, 7)}


def _row(label, stem, solution=""):
    return SimpleNamespace(source_description=label, problem_text=stem, detailed_solution=solution,
                           problem_type="", skill_id="", notes="{}")


def test_u01_example6_restores_printed_circled_choice_numbers_only_for_exact_source():
    source = _source()
    spec = source["verified_stems"]["例題6"]
    # Reverse only the reviewed circled-number substitution to recover the imported text.
    original = spec["problem_text_repair"]
    for number, mark in enumerate("①②③④", 1):
        original = original.replace(mark, rf"\(\o\ac(○,{number})\)")
    assert hashlib.sha256(original.encode()).hexdigest() == spec["stem_sha256"]
    solution = spec["detailed_solution_repair"]["text"].replace("故選③", r"故選\(\o\ac(○,3)\)")
    assert hashlib.sha256(solution.encode()).hexdigest() == spec["detailed_solution_repair"]["previous_sha256"]
    summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
    baseline_row = next(row for row in summary["baseline"]["rows"] if row["label"] == "例題6")
    candidate_row = next(row for row in summary["candidate"]["rows"] if row["label"] == "例題6")
    assert baseline_row["problem_text_sha256"] == spec["stem_sha256"]
    assert baseline_row["detailed_solution_sha256"] == spec["detailed_solution_repair"]["previous_sha256"]
    assert baseline_row["contains_eq_overlay"] is True
    assert candidate_row["problem_text_sha256"] == hashlib.sha256(spec["problem_text_repair"].encode()).hexdigest()
    assert candidate_row["detailed_solution_sha256"] == hashlib.sha256(
        spec["detailed_solution_repair"]["text"].encode()
    ).hexdigest()
    assert candidate_row["contains_eq_overlay"] is False
    for docx_hash, pdf_hash, stem, applies in [
        (DOCX, PDF, original, True),
        ("other", PDF, original, False),
        (DOCX, "other", original, False),
        (DOCX, PDF, original.replace("OP", "OQ"), False),
    ]:
        row = _row("例題6", stem, solution)
        notes = {"pdf_visual_status": "VISUAL_ATTACHED"}
        page = review.apply_verified_text_review(row, notes, source, docx_hash=docx_hash,
                                                 pdf_hash=pdf_hash, page_count=20)
        if applies:
            assert page == 14
            assert row.problem_text == spec["problem_text_repair"]
            assert all(mark in row.problem_text for mark in "①②③④")
            assert r"\o\ac" not in row.problem_text
            assert "故選③" in row.detailed_solution
            assert r"\o\ac" not in row.detailed_solution
        else:
            assert page is None and row.problem_text == stem
    assert spec["detailed_solution_repair"]["text"]
    assert r"\o\ac" not in spec["detailed_solution_repair"]["text"]
    assert "故選③" in spec["detailed_solution_repair"]["text"]
    assert solution


@pytest.mark.parametrize("label,modes", [
    ("例題3", ["explanation_reference", "explanation_reference", "calculation"]),
    ("例題4", ["explanation_reference", "calculation"]),
])
def test_u01_explanation_parts_are_separated_from_calculation(label, modes):
    contract = _source()["verified_stems"][label]["response_contract"]
    assert [part["mode"] for part in contract["parts"]] == modes
    assert [part["auto_grade"] for part in contract["parts"]] == [mode == "calculation" for mode in modes]


def test_u01_three_view_drawing_is_recorded_as_ungraded_reference():
    source = _source()
    contract = source["verified_stems"]["隨堂練習7"]["response_contract"]
    assert contract["mode"] == "drawing_reference"
    assert contract["auto_grade"] is False
    assert contract["answer_input_type"] == "handwriting"
    stem = "右圖是展場中的一個裝置藝術品。請繪製它的三視圖。"
    assert hashlib.sha256(stem.encode()).hexdigest() == source["verified_stems"]["隨堂練習7"]["stem_sha256"]
    row = _row("隨堂練習7", stem)
    notes = {
        "pdf_visual_status": "VISUAL_REQUIRED_MISSING",
        "review_required_by_confidence": True,
        "source_evidence": {"pictures": [
            {"sha256": "3567ee6c7967654d571766659ef697b13062a819723d99e800d61efb8e90dec5",
             "location": "stem", "expected": True},
            {"sha256": "4357a7360b87446a5dde9199dc6af7928d55550fc27ec72d4a62242d8b5bc143",
             "location": "stem", "expected": True},
        ]},
    }
    # Missing figure remains a blocker until the reviewed PDF crop is attached.
    row.notes = json.dumps(notes)
    assert "required_figure_missing" in evaluate_row(row)["blockers"]
    assert review.apply_verified_answer_workspaces(
        notes, source["answer_workspaces"]["隨堂練習7"], pdf_sha256=PDF,
        verified_by=source["verified_by"], verified_on=source["verified_on"],
    ) == []
    pictures = notes["source_evidence"]["pictures"]
    assert pictures[0]["role"] == "answer_workspace" and pictures[0]["expected"] is False
    assert pictures[1]["expected"] is True
    assert review.apply_verified_text_review(row, notes, source, docx_hash=DOCX, pdf_hash=PDF, page_count=20) == 17
    assert notes["source_response_contract"]["auto_grade"] is False
    row.notes = json.dumps(notes)
    assert "required_figure_missing" in evaluate_row(row)["blockers"]


def _summary():
    return json.loads(SUMMARY.read_text(encoding="utf-8"))


def test_u01_anonymous_summary_excludes_raw_response_content():
    text = SUMMARY.read_text(encoding="utf-8")
    for forbidden in ("replacement_token", "problem_text\"", "detailed_solution\"", "uploads/", "C:/Users", "C:\\Users", "C:/Projects"):
        assert forbidden not in text
    summary = _summary()
    assert summary["entrypoint"] == "POST /textbook_importer_v3"
    assert summary["formal_import_performed"] is False
    assert summary["gencode_v3_started"] is False
    assert summary["student_grading_verified"] is False
    baseline = summary["baseline"]
    assert baseline["review_gate"]["status"] == "BLOCKED"
    assert baseline["review_gate"]["reasons"] == {"required_figure_missing": 12, "low_import_confidence": 1}
    assert baseline["pdf_visual_status_counts"] == {
        "NO_VISUAL_REQUIRED": 5, "VISUAL_ATTACHED": 10, "VISUAL_REQUIRED_MISSING": 12,
    }


def test_u01_isolated_replay_summary_is_ready_and_read_only():
    report = _summary()["candidate"]
    gate = report["review_gate"]
    assert gate["status"] == "READY" and gate["rows"] == 27
    assert gate["blocked"] == [] and gate["needs_review"] == []
    assert report["result_gate"]["status"] == "READY"
    assert report["http_statuses"] == [409, 200]
    assert report["http_errors"] == ["general_replacement_confirmation_required"]
    assert report["task_state"] == "completed"
    assert report["isolated_db_scope_unchanged"] is True
    assert report["isolated_scope_count_before"] == report["isolated_scope_count_after"] == 10
    assert report["formal_db_unchanged"] is True
    assert report["dry_run"] is True
    assert report["staged_rolled_back"] is True
    assert report["parsed_questions"] == 27
    assert report["mathtype_converted"] == report["mathtype_found"] == 159
    assert report["formula_failures"] == 0
    assert report["pdf_visual_status_counts"] == {"NO_VISUAL_REQUIRED": 5, "VISUAL_ATTACHED": 22}
    rows = report["rows"]
    assert len(rows) == 27
    figured = [row for row in rows if row["assets"]]
    assert {row["label"] for row in figured} == set(FIGURE_PAGES)
    assert report["figure_question_count"] == 22
    assert report["asset_count"] == sum(len(row["assets"]) for row in figured) == 23
    source = _source()
    pages = {label: spec["page"] for label, spec in source["verified_stems"].items()}
    assert {row["label"]: row["pdf_page"] for row in rows} == pages
    for row in figured:
        expected = [(spec["page"], [float(v) for v in spec["bbox"]]) for spec in source["regions"][row["label"]]]
        actual = [(asset["source_page"], [float(v) for v in asset["bbox"]]) for asset in row["assets"]]
        assert actual == expected, row["label"]
        assert all(len(asset["sha256"]) == 64 for asset in row["assets"])
    assert {row["label"] for row in rows if row["pdf_visual_status"] == "NO_VISUAL_REQUIRED"} == {
        f"1習題 觀念澄清{i}" for i in range(1, 6)
    }
    assert all(row["contains_eq_overlay"] is False for row in rows)


def test_u01_replay_result_skills_match_exact_source_map():
    titles = find_general_high_source_skill_map(*SCOPE.values())["titles"]
    rows = _summary()["candidate"]["rows"]
    result = {row["label"]: row["skill_id"] for row in rows}
    assert len(result) == 27
    assert result == titles
    assert "gh_ComprehensiveExercises" not in result.values()


def test_u01_replay_answer_status_is_explicit_and_grading_is_unverified():
    summary = _summary()
    rows = summary["candidate"]["rows"]
    assert {row["label"]: row["correct_answer_status"] for row in rows} == {
        row["label"]: "empty" for row in rows
    }
    assert len(rows) == 27
    assert {row["label"] for row in rows if row["detailed_solution_status"] == "populated"} == {
        f"例題{i}" for i in range(1, 7)
    }
    assert all(row["detailed_solution_status"] in {"populated", "empty"} for row in rows)
    contracts = {row["label"]: row["response_contract"] for row in rows if row["response_contract"]}
    assert set(contracts) == {"例題3", "例題4", "隨堂練習7"}
    for contract in contracts.values():
        assert contract["recorded_in_notes_only"] is True
        assert contract["student_grading_verified"] is False
    assert contracts["隨堂練習7"]["auto_grade"] is False
    assert summary["student_grading_verified"] is False
