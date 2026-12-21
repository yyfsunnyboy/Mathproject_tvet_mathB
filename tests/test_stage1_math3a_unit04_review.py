"""Hash-pinned decisions for the exact Longteng Math3A Unit 04 source pair."""

from collections import Counter
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from core import textbook_stage1_auto_review as review
from core.textbook_processor import find_general_high_source_skill_map

SCOPE = {"curriculum": "general", "volume": "\u6578\u5b783A", "chapter": "\u55ae\u51434 \u6b63\u9918\u5f26\u7684\u758a\u5408"}


def visual_entry():
    path = Path(__file__).resolve().parents[1] / "configs/stage1_verified_visual_regions.json"
    return next(entry for entry in json.loads(path.read_text(encoding="utf-8"))["sources"]
                if all(entry[k] == v for k, v in SCOPE.items()))


def test_u04_exact_partition_and_required_regions():
    entry = find_general_high_source_skill_map(**SCOPE)
    titles = entry["titles"]
    assert Counter(titles.values()) == {
        "gh_SineAndCosineFunctionSuperposition": 8,
        "gh_UsingSuperpositionToFindExtrema": 20,
    }
    assert sum(t.startswith("\u4f8b\u984c") for t in titles) == 7
    assert sum(t.startswith("\u96a8\u5802\u7df4\u7fd2") for t in titles) == 7
    assert sum(t.startswith("4\u7fd2\u984c") for t in titles) == 14
    assert entry["linked_examples"] == {f"\u96a8\u5802\u7df4\u7fd2{i}": f"\u4f8b\u984c{i}" for i in range(1, 8)}
    visual = visual_entry()
    assert {title: regions[0]["page"] for title, regions in visual["regions"].items()} == {
        "\u4f8b\u984c7": 11, "\u96a8\u5802\u7df4\u7fd27": 12,
        "4\u7fd2\u984c \u57fa\u790e\u984c6": 14, "4\u7fd2\u984c \u9032\u968e\u984c7": 14,
        "4\u7fd2\u984c \u9032\u968e\u984c10": 14,
    }
    assert set(visual["regions"]) | set(visual["verified_stems"]) <= set(titles)
    assert set(visual["regions"]).isdisjoint(visual["verified_stems"])
    assert visual["regions"]["4\u7fd2\u984c \u57fa\u790e\u984c6"][0]["bbox"] == [408, 158, 537, 296]
    assert visual["verified_stems"]["\u4f8b\u984c4"]["page"] == 7
    assert sum(bool(s.get("misattributed_pictures")) for s in visual["verified_stems"].values()) == 2


def test_u04_visual_review_requires_exact_pdf_and_scope(tmp_path, monkeypatch):
    pdf = tmp_path / "different.pdf"
    pdf.write_bytes(b"not this edition")
    assert review.verified_visual_regions(pdf, **SCOPE) is None
    entry = visual_entry()
    monkeypatch.setattr(review, "_sha", lambda _path: entry["pdf_sha256"])
    assert review.verified_visual_regions(pdf, **SCOPE) == entry
    assert review.verified_visual_regions(pdf, **{**SCOPE, "volume": "\u6578\u5b783B"}) is None


@pytest.mark.parametrize("label", ["4\u7fd2\u984c \u57fa\u790e\u984c5", "4\u7fd2\u984c \u9032\u968e\u984c9"])
def test_u04_neighbor_figure_exception_cannot_apply_to_a_different_question_stem(label):
    entry = visual_entry()
    picture = entry["verified_stems"][label]["misattributed_pictures"][0]
    row = SimpleNamespace(source_description=label, problem_text="\u5982\u53f3\u5716\uff0c\u6c42\u9762\u7a4d\u3002")
    notes = {"pdf_visual_status": "VISUAL_REQUIRED_MISSING",
             "source_evidence": {"pictures": [{"location": "stem", "sha256": picture, "expected": True}]}}
    assert review.apply_verified_text_review(row, notes, entry, docx_hash=entry["docx_sha256"],
                                            pdf_hash=entry["pdf_sha256"], page_count=14) is None
    assert notes["source_evidence"]["pictures"][0]["expected"] is True
