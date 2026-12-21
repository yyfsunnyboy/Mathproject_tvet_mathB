from collections import Counter
import json
from pathlib import Path
from types import SimpleNamespace

from core import textbook_stage1_auto_review as review
from core.textbook_processor import find_general_high_source_skill_map

SCOPE = {"curriculum": "general", "volume": "數學3A", "chapter": "單元9 平面向量的運算"}
ROOT = Path(__file__).resolve().parents[1]


def _source():
    sources = json.loads((ROOT / "configs/stage1_verified_visual_regions.json").read_text(encoding="utf8"))["sources"]
    return next(source for source in sources if all(source[k] == v for k, v in SCOPE.items()))


def test_u09_exact_skill_scope_and_dependencies():
    m = find_general_high_source_skill_map(*SCOPE.values())
    assert Counter(m["titles"].values()) == {
        "gh_VectorDotProduct": 23,
        "gh_OrthogonalProjection": 11,
        "gh_CauchySchwarzInequality": 9,
        "gh_AngleBetweenTwoLines": 4,
    }
    assert sum(t.startswith("例題") for t in m["titles"]) == 13
    assert sum(t.startswith("隨堂練習") for t in m["titles"]) == 16
    assert [sum(t.startswith(f"9習題 {k}") for t in m["titles"]) for k in
            ("觀念澄清", "基礎題", "進階題")] == [4, 9, 5]
    assert m["standalone_practices"] == ["隨堂練習1", "隨堂練習7", "隨堂練習15"]
    assert m["linked_examples"]["隨堂練習8"] == "例題6"
    assert m["linked_examples"]["隨堂練習14"] == "例題12"


def test_u09_twelve_precise_graphs_exclude_four_neighbor_pictures():
    source = _source()
    assert {k: v[0]["page"] for k, v in source["regions"].items()} == {
        "隨堂練習1": 2, "隨堂練習2": 3, "隨堂練習3": 4, "隨堂練習7": 10, "例題6": 10,
        "隨堂練習9": 12, "例題9": 14, "隨堂練習11": 15, "例題12": 19, "隨堂練習14": 20,
        "9習題 基礎題1": 25, "9習題 基礎題7": 26,
    }
    assert source["regions"]["隨堂練習7"][0]["bbox"][3] < source["regions"]["例題6"][0]["bbox"][1]
    assert not source.get("answer_workspaces")
    assert {label for label, spec in source["verified_stems"].items() if spec.get("misattributed_pictures")} == {
        "例題1", "隨堂練習6", "例題7", "9習題 基礎題6",
    }
    assert source["verified_stems"]["隨堂練習8"]["problem_text_repair"].endswith("【畢氏定理】。")


def test_u09_annotated_proof_repair_is_pinned_to_both_source_files():
    source = _source()
    label = "隨堂練習8"
    original = source["verified_stems"][label]["problem_text_repair"].removesuffix("。")
    assert "證明" in original and original.endswith("【畢氏定理】")
    for dh, ph, stem, expected in [
        (source["docx_sha256"], source["pdf_sha256"], original, 10),
        ("other", source["pdf_sha256"], original, None),
        (source["docx_sha256"], "other", original, None),
        (source["docx_sha256"], source["pdf_sha256"], original + "但不相同", None),
    ]:
        row = SimpleNamespace(source_description=label, problem_text=stem)
        notes = {"pdf_visual_status": "NO_VISUAL_REQUIRED"}
        actual = review.apply_verified_text_review(row, notes, source, docx_hash=dh, pdf_hash=ph, page_count=28)
        assert actual == expected
        assert row.problem_text == (original + "。" if expected else stem)


def test_numerical_projection_can_never_hide_an_unreviewed_provided_figure():
    source = _source()
    label = "例題7"
    row = SimpleNamespace(source_description=label, problem_text="如右圖，請辨認向量。")
    picture = source["verified_stems"][label]["misattributed_pictures"][0]
    notes = {"pdf_visual_status": "VISUAL_REQUIRED_MISSING",
             "source_evidence": {"pictures": [{"sha256": picture, "location": "stem", "expected": True}]}}
    assert review.apply_verified_text_review(row, notes, source, docx_hash=source["docx_sha256"],
                                             pdf_hash=source["pdf_sha256"], page_count=28) is None
    assert notes["source_evidence"]["pictures"][0]["expected"]
    assert notes["pdf_visual_status"] == "VISUAL_REQUIRED_MISSING"
