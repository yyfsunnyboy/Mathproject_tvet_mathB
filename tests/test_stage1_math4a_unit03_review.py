"""Math4A unit 3 Stage 1 review stays bound to the exact Word/PDF pair, section and question labels."""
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
SCOPE = {"curriculum": "general", "volume": "數學4A", "chapter": "單元3 空間向量的運算"}
SECTION = "3.空間向量的運算"
DOCX = "5e1cb66b2bdaa3ee65408cb23c32a87f05c11875902db81e6dff55ffa5d97ad3"
PDF = "70e15ab5a7681d696eda2586cb34b1a556720e8d94640594b6b4763432720c3f"
SUMMARY = ROOT / "tests/fixtures/stage1_math4a_unit03_replay_summary.json"

FIGURES = {
    "例題2": (4, [405, 129, 518, 225]),
    "隨堂練習2": (4, [414, 510, 511, 620]),
    "例題3": (5, [402, 131, 514, 228]),
    "隨堂練習3": (5, [396, 498, 513, 608]),
    "隨堂練習5": (7, [417, 566, 520, 659]),
    "例題6": (8, [430, 147, 516, 235]),
    "例題9": (12, [404, 136, 518, 247]),
    "隨堂練習9": (13, [356, 304, 514, 371]),
    "隨堂練習13": (18, [397, 402, 513, 516]),
    "3習題 基礎題2": (20, [414, 548, 532, 660]),
    "3習題 進階題10": (22, [405, 169, 529, 277]),
    "3習題 進階題13": (22, [409, 480, 538, 613]),
    "3習題 進階題14": (22, [409, 625, 531, 729]),
}
MISATTRIBUTED = ["隨堂練習1", "3習題 基礎題1", "3習題 進階題12", "例題10"]


def _source():
    sources = json.loads((ROOT / "configs/stage1_verified_visual_regions.json").read_text(encoding="utf8"))["sources"]
    return next(source for source in sources if all(source.get(k) == v for k, v in SCOPE.items()))


def _summary():
    return json.loads(SUMMARY.read_text(encoding="utf-8"))


def _row(label, stem, notes=None):
    return SimpleNamespace(
        source_description=label,
        problem_text=stem,
        detailed_solution="",
        problem_type="",
        skill_id="",
        notes=json.dumps(notes or {}, ensure_ascii=False),
    )


def test_u03_review_is_pinned_to_both_source_hashes_scope_and_section(tmp_path, monkeypatch):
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
    assert review.verified_visual_regions(pdf, docx_sha256=DOCX, **{**SCOPE, "chapter": "單元2 空間向量的坐標表示法"}) is None
    entry = find_general_high_source_skill_map(*SCOPE.values())
    assert entry["section"] == SECTION
    summary = _summary()
    assert summary["scope"]["section"] == SECTION
    for run in ("baseline", "candidate"):
        assert summary[run]["sources"] == {"docx_sha256": DOCX, "pdf_sha256": PDF}
        assert {row["source_section"] for row in summary[run]["rows"]} == {SECTION}
        assert {row["source_chapter"] for row in summary[run]["rows"]} == {SCOPE["chapter"]}


def test_u03_question_count_is_45_with_19_chapter_end_items():
    labels = list(_source()["verified_stems"])
    assert len(labels) == 45
    assert sum(label.startswith("例題") for label in labels) == 13
    assert sum(label.startswith("隨堂練習") for label in labels) == 13
    chapter = [label for label in labels if label.startswith("3習題")]
    assert len(chapter) == 19
    assert sum("觀念澄清" in label for label in chapter) == 5
    assert sum("基礎題" in label for label in chapter) == 9
    assert sum("進階題" in label for label in chapter) == 5
    assert len(_summary()["candidate"]["rows"]) == 45


def test_u03_pages_follow_the_printed_source_order():
    pages = {label: spec["page"] for label, spec in _source()["verified_stems"].items()}
    assert pages["例題9"] == 12 and pages["隨堂練習9"] == 13
    assert pages["例題11"] == 16 and pages["隨堂練習11"] == 17
    assert all(pages[f"3習題 觀念澄清{i}"] == 20 for i in range(1, 6))
    assert {row["label"]: row["pdf_page"] for row in _summary()["candidate"]["rows"]} == pages


def test_u03_all_13_figure_questions_use_reviewed_question_regions():
    source = _source()
    assert set(source["regions"]) == set(FIGURES)
    assert source["require_exact_visual_stem"] is True
    for label, (page, bbox) in FIGURES.items():
        spec = source["regions"][label][0]
        assert spec["page"] == page and spec["bbox"] == bbox
        x0, y0, x1, y1 = bbox
        assert 0 <= x0 < x1 <= 610 and 0 <= y0 < y1 <= 794
    assert source["regions"]["隨堂練習5"][0]["erase_boxes"] == [[416.5, 619, 429.5, 632.8]]
    # The question figure of example 9 ends above its solution figure, which carries Q, R, S and T.
    assert source["regions"]["例題9"][0]["bbox"][3] < 416
    # Practice 13 uses its own cuboid beside the practice, below the example 13 solution figure.
    assert source["regions"]["隨堂練習13"][0]["bbox"][1] < 417
    for label in ("例題5", "例題10", "例題12", "例題13", "隨堂練習10", "3習題 進階題12"):
        assert label not in source["regions"]


def test_u03_candidate_assets_match_reviewed_regions():
    source = _source()
    rows = _summary()["candidate"]["rows"]
    figured = [row for row in rows if row["assets"]]
    assert {row["label"] for row in figured} == set(FIGURES)
    for row in figured:
        expected = [(spec["page"], [float(v) for v in spec["bbox"]]) for spec in source["regions"][row["label"]]]
        actual = [(asset["source_page"], [float(v) for v in asset["bbox"]]) for asset in row["assets"]]
        assert actual == expected, row["label"]
        assert all(len(asset["sha256"]) == 64 for asset in row["assets"])
    hashes = [asset["sha256"] for row in figured for asset in row["assets"]]
    assert len(hashes) == len(set(hashes)) == 13


@pytest.mark.parametrize("label", MISATTRIBUTED)
def test_u03_misattributed_figures_are_named_by_hash(label):
    spec = _source()["verified_stems"][label]
    assert spec["misattributed_pictures"]
    assert all(len(digest) == 64 for digest in spec["misattributed_pictures"])
    candidate = next(row for row in _summary()["candidate"]["rows"] if row["label"] == label)
    assert candidate["assets"] == []
    assert candidate["pdf_visual_status"] == "NO_VISUAL_REQUIRED"


def test_u03_example10_text_crop_is_removed_by_its_asset_hash():
    spec = _source()["verified_stems"]["例題10"]
    assert spec["misattributed_pdf_assets"] == [
        "8b6f6f97f8b7955de00a0813c626baf057c75e7125b2ae99bf43f6b395fa294a"
    ]
    baseline = next(row for row in _summary()["baseline"]["rows"] if row["label"] == "例題10")
    assert [asset["sha256"] for asset in baseline["assets"]] == spec["misattributed_pdf_assets"]


def test_u03_missing_figure_gate_still_blocks_an_unreviewed_missing_figure():
    row = _row(
        "隨堂練習2",
        "右圖是一個正立方體。已知其邊長為1，求 \\(cos\\angle ABC\\) 的值。",
        {"pdf_visual_status": "VISUAL_REQUIRED_MISSING", "visual_required_missing": True},
    )
    assert "required_figure_missing" in evaluate_row(row)["blockers"]
    picture = _row(
        "隨堂練習2",
        "右圖是一個正立方體。",
        {
            "pdf_visual_status": "NO_VISUAL_REQUIRED",
            "source_evidence": {"pictures": [{"location": "stem", "sha256": "a" * 64, "expected": True}]},
        },
    )
    assert "required_figure_missing" in evaluate_row(picture)["blockers"]


def test_u03_text_review_requires_exact_stem_and_source_pair():
    source = _source()
    label = "隨堂練習1"
    spec = source["verified_stems"][label]
    baseline = json.loads((ROOT / "tests/fixtures/stage1_math4a_unit03_replay_summary.json").read_text(encoding="utf-8"))
    assert next(r for r in baseline["baseline"]["rows"] if r["label"] == label)["problem_text_sha256"] == spec["stem_sha256"]
    notes = {
        "pdf_visual_status": "VISUAL_REQUIRED_MISSING",
        "source_evidence": {"pictures": [
            {"location": "stem", "sha256": spec["misattributed_pictures"][0], "expected": True}
        ]},
    }
    row = _row(label, "changed stem")
    assert review.apply_verified_text_review(row, dict(notes), source, docx_hash=DOCX, pdf_hash=PDF, page_count=22) is None
    row = _row(label, "changed stem")
    assert review.apply_verified_text_review(row, dict(notes), source, docx_hash="other", pdf_hash=PDF, page_count=22) is None


def test_u03_skill_map_assigns_all_45_sources_to_the_four_teacher_skills():
    entry = find_general_high_source_skill_map(*SCOPE.values())
    assert entry["id"] == "general_math4a_u03_space_vector_operations_exact_20261221"
    assert entry["exact_source"] == {
        "publisher": "longteng", "count": 45, "docx_sha256": DOCX, "pdf_sha256": PDF,
    }
    titles = entry["titles"]
    assert len(titles) == 45
    assert Counter(titles.values()) == {
        "gh_InnerProductOfSpaceVectors": 13,
        "gh_OrthogonalProjection": 6,
        "gh_CauchySchwarzInequality": 10,
        "gh_CrossProductOfSpaceVectors": 16,
    }
    assert "gh_ComprehensiveExercises" not in titles.values()
    assert titles["3習題 觀念澄清3"] == "gh_CrossProductOfSpaceVectors"
    assert titles["3習題 進階題11"] == "gh_CrossProductOfSpaceVectors"
    assert titles["3習題 進階題12"] == "gh_CrossProductOfSpaceVectors"
    assert titles["3習題 進階題10"] == "gh_InnerProductOfSpaceVectors"
    assert titles["3習題 進階題14"] == "gh_CauchySchwarzInequality"
    assert entry["linked_examples"] == {f"隨堂練習{i}": f"例題{i}" for i in range(1, 14)}
    rows = _summary()["candidate"]["rows"]
    assert {row["label"]: row["skill_id"] for row in rows} == titles
    links = {row["label"]: row["linked_example"] for row in rows if row["linked_example"]}
    assert links == entry["linked_examples"]


def test_u03_reviewed_answers_follow_the_independent_audit():
    stems = _source()["verified_stems"]
    answers = {label: spec["response_contract"].get("reviewed_answer") for label, spec in stems.items()
               if "response_contract" in spec}
    assert answers["隨堂練習2"].startswith("cos∠ABC = 2/√6")
    assert "35°" in answers["隨堂練習2"]
    assert answers["3習題 進階題10"] == "(1) AB = (0, 6, 1)，AD = (-6, 0, 1)；(2) cos∠DAB = 1/37"
    assert answers["3習題 進階題12"] == "15√17"
    assert answers["3習題 進階題13"] == "C = (-2, -1, 2)"
    assert [answers[f"3習題 觀念澄清{i}"] for i in range(1, 6)] == ["○", "×", "×", "○", "○"]
    assert answers["例題9"].startswith("(1) 6，選④")
    assert "1200" in answers["例題9"]
    assert answers["隨堂練習13"] == "E = (-√2, -√2, √2)"
    assert answers["隨堂練習4"] == "C = (2, 0, 0) 或 (5, 0, 0)"
    assert answers["3習題 基礎題9"] == "n = (-2, 3, 6) 或 n = (2, -3, -6)"
    proof = stems["隨堂練習10"]["response_contract"]
    assert proof["mode"] == "proof_reference"
    assert proof["auto_grade"] is False
    assert proof["answer_input_type"] == "handwriting"


def test_u03_true_false_items_keep_the_shared_instruction():
    rows = _summary()["candidate"]["rows"]
    shared = [row["label"] for row in rows if row["shared_true_false_instruction"]]
    assert sorted(shared) == [f"3習題 觀念澄清{i}" for i in range(1, 6)]
    assert all(not row["continues_example_text"] for row in rows)


def test_u03_text_and_equation_symbols_are_unchanged_by_review():
    summary = _summary()
    baseline = {row["label"]: row for row in summary["baseline"]["rows"]}
    for row in summary["candidate"]["rows"]:
        old = baseline[row["label"]]
        assert row["problem_text_sha256"] == old["problem_text_sha256"], row["label"]
        assert row["detailed_solution_sha256"] == old["detailed_solution_sha256"], row["label"]
        assert not row["solution_private_use_symbols"] and not row["stem_private_use_symbols"]
    example9 = next(row for row in summary["candidate"]["rows"] if row["label"] == "例題9")
    assert example9["eq_overlay_count"] == 5
    assert summary["candidate"]["eq_fields"] == 18
    for label, spec in _source()["verified_stems"].items():
        assert baseline[label]["problem_text_sha256"] == spec["stem_sha256"]
        assert len(hashlib.sha256(label.encode()).hexdigest()) == 64


def test_u03_anonymous_summary_excludes_raw_response_content():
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
    assert baseline["review_gate"]["rows"] == 45
    assert baseline["review_gate"]["reasons"] == {"required_figure_missing": 11}
    assert {item["label"] for item in baseline["review_gate"]["blocked"]} == {
        "隨堂練習1", "隨堂練習2", "隨堂練習3", "3習題 基礎題1", "3習題 基礎題2", "3習題 進階題10",
        "隨堂練習5", "例題9", "隨堂練習9", "3習題 進階題14", "3習題 進階題12",
    }
    assert baseline["review_gate"]["needs_review"] == []


def test_u03_isolated_replay_summary_is_ready_and_read_only():
    for run in ("baseline", "candidate"):
        report = _summary()[run]
        assert report["http_statuses"] == [409, 200]
        assert report["http_errors"] == ["general_replacement_confirmation_required"]
        assert report["task_state"] == "completed"
        assert report["isolated_db_scope_unchanged"] is True
        assert report["isolated_scope_count_before"] == report["isolated_scope_count_after"] == 17
        assert report["formal_db_unchanged"] is True
        assert report["dry_run"] is True
        assert report["staged_rolled_back"] is True
        assert report["parsed_questions"] == 45
        assert report["mathtype_converted"] == report["mathtype_found"] == 422
        assert report["formula_failures"] == 0
        assert report["eq_fields"] == 18
    report = _summary()["candidate"]
    gate = report["review_gate"]
    assert gate["status"] == "READY" and gate["rows"] == 45
    assert gate["blocked"] == [] and gate["needs_review"] == []
    assert gate["reasons"] == {}
    assert report["result_gate"]["status"] == "READY"
    assert report["result_gate"]["blocked"] == 0
    assert report["result_gate"]["needs_review"] == 0
    assert report["final_pdf_visual_status_counts"] == {"NO_VISUAL_REQUIRED": 32, "VISUAL_ATTACHED": 13}
    assert report["figure_question_count"] == 13
    assert report["asset_count"] == 13
    rows = report["rows"]
    assert all(row["correct_answer_status"] == "empty" for row in rows)
    assert {row["label"] for row in rows if row["detailed_solution_status"] == "populated"} == {
        f"例題{i}" for i in range(1, 14)
    }
    for row in rows:
        if row["response_contract"]:
            assert row["response_contract"]["recorded_in_notes_only"] is True
            assert row["response_contract"]["student_grading_verified"] is False
