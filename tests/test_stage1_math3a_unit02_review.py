from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from core.textbook_processor import _apply_confirmed_linked_example, find_general_high_source_skill_map
from core.textbook_stage1_auto_review import apply_verified_text_review
from core.textbook_stage1_gate import evaluate_row


def test_unit02_verified_sources_and_skill_partition():
    entry = find_general_high_source_skill_map("general", "數學3A", "單元2 三角函數的圖形")
    assert Counter(entry["titles"].values()) == {
        "gh_SineAndCosineFunctionGraphs": 37,
        "gh_TangentFunctionGraph": 3,
    }
    assert {label for label, skill in entry["titles"].items() if skill == "gh_TangentFunctionGraph"} == {
        "隨堂練習13", "2習題 觀念澄清5", "2習題 進階題11"
    }
    assert set(entry["standalone_practices"]) == {"隨堂練習1", "隨堂練習10", "隨堂練習13"}
    catalog = Path(__file__).resolve().parents[1] / "configs/stage1_verified_visual_regions.json"
    review = next(
        s for s in json.loads(catalog.read_text(encoding="utf-8"))["sources"]
        if (s["curriculum"], s["volume"], s["chapter"]) == ("general", "數學3A", "單元2 三角函數的圖形")
    )
    assert len(review["regions"]) == 15
    assert set(review["regions"]) | set(review["verified_stems"]) <= set(entry["titles"])
    assert review["regions"]["例題8"][0]["bbox"][2] > 475  # Both illustration panels.
    restored = review["verified_stems"]["2習題 基礎題8"]["problem_text_repair"]
    assert "v=a\\sin bt" in restored and "線圈轉的圈數" in restored
    assert all(part in restored for part in ("(1)", "(2)", "0.025秒"))


@pytest.mark.parametrize(("pdf_hash", "asset_hash", "picture_hash", "extra_asset", "figure_cue", "removed"), [
    ("pdf", "box", "picture", False, "", True),
    ("other", "box", "picture", False, "", False),
    ("pdf", "another_box", "picture", False, "", False),
    ("pdf", "box", "another_picture", False, "", False),
    ("pdf", "box", "picture", True, "", False),
    ("pdf", "box", "picture", False, "如圖，", False),
])
def test_reviewed_wrong_pdf_crop_must_be_exact_and_not_replace_a_real_figure(
    pdf_hash, asset_hash, picture_hash, extra_asset, figure_cue, removed
):
    row = SimpleNamespace(source_description="隨堂練習3", problem_text=figure_cue+"請選出所有正確的選項。")
    notes = {
        "pdf_visual_status": "VISUAL_ATTACHED",
        "image_assets": [{"sha256": asset_hash, "path": "crop.png"}],
        "source_evidence": {"pictures": [{"location": "stem", "expected": True, "sha256": picture_hash}]},
    }
    if extra_asset:
        notes["image_assets"].append({"sha256": "real", "path": "real.png"})
    review = {
        "docx_sha256": "docx", "pdf_sha256": "pdf",
        "verified_by": "unit-source-qa", "verified_on": "2026-12-20",
        "verified_stems": {"隨堂練習3": {
            "page": 1, "stem_sha256": sha256(row.problem_text.encode()).hexdigest(),
            "why": "Only the question box was cropped, not a mathematical figure.",
            "misattributed_pictures": ["picture"], "misattributed_pdf_assets": ["box"],
        }},
    }
    result = apply_verified_text_review(
        row, notes, review, docx_hash="docx", pdf_hash=pdf_hash, page_count=1,
    )
    assert result == (1 if removed else None)
    assert ("image_assets" not in notes) is removed
    assert notes["source_evidence"]["pictures"][0]["expected"] is not removed
    if removed:
        assert notes["pdf_visual_status"] == "NO_VISUAL_REQUIRED"
        assert not evaluate_row({"problem_text": row.problem_text, "notes": notes})["blockers"]


@pytest.mark.parametrize("cited", [False, True])
def test_explicit_standalone_clears_only_guessed_dependency(cited):
    row = SimpleNamespace(
        source_description="隨堂練習13 [source_type=in_class_practice | linked_example=例題10 | needs_review=true | dedupe=test]",
        problem_text="承例題10，求交點。" if cited else "求兩個函數的交點個數。",
    )
    notes = {"needs_review": True, "review_required_by_confidence": True,
             "linked_example_inference": {"added_review_only": True, "confidence_without_link_review": .9}}
    summary = {"linked": []}
    _apply_confirmed_linked_example(row, notes, "隨堂練習13", None, {"id": "test"}, summary)
    if cited:
        assert "linked_example=例題10" in row.source_description
        assert notes["needs_review"]
        assert summary["link_conflicts"] == ["隨堂練習13"]
    else:
        assert row.source_description == "隨堂練習13 [source_type=in_class_practice | dedupe=test]"
        assert not notes["needs_review"] and not notes["review_required_by_confidence"]
        assert "linked_example_inference" not in notes
        assert notes["linked_example_binding"]["standalone"]
