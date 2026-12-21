from collections import Counter
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from core import textbook_stage1_auto_review as review
from core.textbook_processor import _apply_confirmed_linked_example, find_general_high_source_skill_map

SCOPE = {"curriculum": "general", "volume": "數學3A", "chapter": "單元5 指數函數"}
ROOT = Path(__file__).resolve().parents[1]


def _visuals():
    catalog = json.loads((ROOT / "configs/stage1_verified_visual_regions.json").read_text(encoding="utf8"))
    return next(source for source in catalog["sources"] if all(source[k] == v for k, v in SCOPE.items()))


def test_exact_exponential_unit_inventory_and_dependencies():
    entry = find_general_high_source_skill_map(*SCOPE.values())
    assert Counter(entry["titles"].values()) == {
        "gh_ExponentialFunctionsAndTheirGraphs": 14,
        "gh_ApplicationsOfExponentialFunctions": 18,
    }
    assert sum(t.startswith("例題") for t in entry["titles"]) == 8
    assert sum(t.startswith("隨堂練習") for t in entry["titles"]) == 9
    assert [sum(t.startswith(f"5習題 {kind}") for t in entry["titles"]) for kind in
            ("觀念澄清", "基礎題", "進階題")] == [5, 7, 3]
    assert entry["standalone_practices"] == ["隨堂練習3"]
    assert entry["linked_examples"] == {
        f"隨堂練習{i}": f"例題{i if i <= 2 else i - 1}" for i in range(1, 10) if i != 3
    }


def test_visual_scope_and_separate_question_plots_and_workspaces(tmp_path, monkeypatch):
    visual = _visuals()
    assert {k: specs[0]["page"] for k, specs in visual["regions"].items()} == {
        "例題3": 9, "隨堂練習4": 9, "5習題 基礎題1": 19, "5習題 基礎題2": 20,
    }
    assert visual["regions"]["例題3"][0]["bbox"][3] < visual["regions"]["隨堂練習4"][0]["bbox"][1]
    assert {k: specs[0]["page"] for k, specs in visual["answer_workspaces"].items()} == {"隨堂練習1": 5, "隨堂練習2": 6}
    assert set(visual["regions"]).isdisjoint(visual["answer_workspaces"])
    path = tmp_path / "edition.pdf"
    path.write_bytes(b"different original")
    assert review.verified_visual_regions(path, **SCOPE) is None
    monkeypatch.setattr(review, "_sha", lambda ignored: visual["pdf_sha256"])
    assert review.verified_visual_regions(path, **SCOPE) == visual
    assert review.verified_visual_regions(path, **{**SCOPE, "volume": "數學3B"}) is None


@pytest.mark.parametrize("exact_word,exact_stem", [(True, True), (True, False), (False, True)])
def test_verified_drawing_stem_gate_never_clears_another_row(exact_word, exact_stem):
    source = _visuals()
    row = SimpleNamespace(source_description="隨堂練習1",
                          problem_text=r"描繪指數函數 \(y=3 ^ { x }\) 的圖形。" if exact_stem else "其他題目")
    notes = {"pdf_visual_status": "NO_VISUAL_REQUIRED", "needs_review": True, "review_required_by_confidence": True}
    page = review.apply_verified_text_review(
        row, notes, source, docx_hash=source["docx_sha256"] if exact_word else "different",
        pdf_hash=source["pdf_sha256"], page_count=22)
    if exact_word and exact_stem:
        assert page == 5
        assert "needs_review" not in notes and "review_required_by_confidence" not in notes
    else:
        assert page is None
        assert notes["needs_review"] and notes["review_required_by_confidence"]


def test_standalone_exponential_practice_clears_only_inferred_link_review():
    entry = find_general_high_source_skill_map(*SCOPE.values())
    row = SimpleNamespace(source_description="隨堂練習3 [linked_example=例題2 | needs_review=true]",
                          problem_text="已知函數圖形與另一個函數圖形對稱於y軸，求底數。")
    summary = {"linked": []}
    notes = {"linked_example_inference": {"added_review_only": True, "confidence_without_link_review": 0.9},
             "needs_review": True, "review_required_by_confidence": True, "import_confidence": 0.4}
    _apply_confirmed_linked_example(row, notes, "隨堂練習3", None, entry, summary)
    assert "linked_example=" not in row.source_description and "needs_review=true" not in row.source_description
    assert not notes["needs_review"] and not notes["review_required_by_confidence"]
    assert notes["import_confidence"] == 0.9
    other = {"linked_example_inference": {"added_review_only": False}, "needs_review": True}
    _apply_confirmed_linked_example(row, other, "隨堂練習3", None, entry, {"linked": []})
    assert other["needs_review"]
