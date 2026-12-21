from collections import Counter
from pathlib import Path
from types import SimpleNamespace
import json

import pytest

from core import textbook_stage1_auto_review as review
from core.textbook_processor import find_general_high_source_skill_map

CHAPTER = "單元3 三角的和差角公式"
SCOPE = {"curriculum": "general", "volume": "數學3A", "chapter": CHAPTER}


def _source():
    path = Path(__file__).resolve().parents[1] / "configs/stage1_verified_visual_regions.json"
    return next(s for s in json.loads(path.read_text(encoding="utf8"))["sources"]
                if all(s.get(k) == v for k, v in SCOPE.items()))


def test_unit03_reviewed_scope_and_complete_source_partition():
    source = _source()
    entry = find_general_high_source_skill_map(*SCOPE.values())
    assert Counter(entry["titles"].values()) == {
        "gh_SineAndCosineSumAndDifferenceFormulas": 13,
        "gh_TangentSumAndDifferenceFormulas": 8,
        "gh_DoubleAngleFormulas": 12,
        "gh_HalfAngleFormulas": 10,
    }
    assert sum(t.startswith("例題") for t in entry["titles"]) == 12
    assert sum(t.startswith("隨堂練習") for t in entry["titles"]) == 13
    assert sum(t.startswith("3習題") for t in entry["titles"]) == 18
    assert set(entry["standalone_practices"]) == {"隨堂練習10", "隨堂練習13"}
    assert "gh_Exercises" not in entry["titles"].values()
    assert len(source["regions"]) == 10
    assert set(source["regions"]) | set(source["verified_stems"]) <= set(entry["titles"])
    region = source["regions"]["例題12"][0]
    assert region["page"] == 16
    x0, y0, x1, y1 = region["bbox"]
    assert x0 <= 160 and y0 <= 228 and x1 >= 459 and y1 >= 345
    flagged = {"3習題 基礎題5", "3習題 基礎題8", "3習題 進階題11"}
    assert {label for label, spec in source["verified_stems"].items()
            if spec.get("misattributed_pictures")} == flagged
    assert not flagged & set(source["regions"])


def test_verified_visual_scope_rejects_wrong_edition_or_volume(tmp_path, monkeypatch):
    source = _source()
    pdf = tmp_path / "unit-03.pdf"
    pdf.write_bytes(b"synthetic wrong edition")
    assert review.verified_visual_regions(pdf, **SCOPE) is None
    monkeypatch.setattr(review, "_sha", lambda path: source["pdf_sha256"])
    assert review.verified_visual_regions(pdf, **SCOPE) == source
    assert review.verified_visual_regions(pdf, **{**SCOPE, "volume": "數學3B"}) is None
    assert review.verified_visual_regions(pdf, **{**SCOPE, "chapter": "單元2 三角函數的圖形"}) is None


@pytest.mark.parametrize("source_ok", [False, True])
def test_unit03_false_positive_figure_exception_never_applies_to_other_stem(source_ok):
    src = _source()
    title = "3習題 基礎題5"
    picture = src["verified_stems"][title]["misattributed_pictures"][0]
    row = SimpleNamespace(source_description=title, problem_text="這是不同的題幹。")
    notes = {"pdf_visual_status": "VISUAL_REQUIRED_MISSING",
             "source_evidence": {"pictures": [{"sha256": picture, "location": "stem", "expected": True}]}}
    docx_hash = src["docx_sha256"] if source_ok else "different"
    assert review.apply_verified_text_review(row, notes, src, docx_hash=docx_hash,
                                             pdf_hash=src["pdf_sha256"], page_count=22) is None
    assert notes["source_evidence"]["pictures"][0]["expected"]
    assert notes["pdf_visual_status"] == "VISUAL_REQUIRED_MISSING"
