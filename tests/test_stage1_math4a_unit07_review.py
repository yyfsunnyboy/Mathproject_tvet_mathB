"""The reviewed 4A unit 7 replacement applies only to its exact source pair."""
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest
from core.textbook_stage1_auto_review import verified_visual_regions, apply_verified_text_review
from core.textbook_processor import find_general_high_source_skill_map

ROOT = Path(__file__).resolve().parents[1]
SCOPE = dict(curriculum="general", volume="數學4A", chapter="單元7 條件機率與貝氏定理")
SOURCE = next(x for x in json.loads((ROOT / "configs/stage1_verified_visual_regions.json").read_text(encoding="utf8"))["sources"]
              if all(x.get(k) == v for k, v in SCOPE.items()))
BASELINE = Path(r"C:/Users/yehiv/AppData/Local/Temp/mathb-4a-u07-replay/baseline-2329/report.json")


def test_source_scope_and_exact_question_counts(tmp_path, monkeypatch):
    assert SOURCE["publisher"] == "longteng"
    assert SOURCE["section"] == "7.條件機率與貝氏定理"
    assert SOURCE["require_docx_sha256"] and SOURCE["require_exact_visual_stem"]
    p = tmp_path / "source.pdf"
    p.touch()
    assert verified_visual_regions(p, docx_sha256=SOURCE["docx_sha256"], **SCOPE) is None
    monkeypatch.setattr("core.textbook_stage1_auto_review._sha", lambda p: SOURCE["pdf_sha256"])
    assert verified_visual_regions(p, docx_sha256="other-docx", **SCOPE) is None
    assert verified_visual_regions(p, docx_sha256=SOURCE["docx_sha256"], **{**SCOPE, "volume": "數學3A"}) is None
    assert verified_visual_regions(p, docx_sha256=SOURCE["docx_sha256"], **SCOPE) == SOURCE
    mapping = find_general_high_source_skill_map(*SCOPE.values())
    assert len(mapping["titles"]) == mapping["exact_source"]["count"] == 45
    assert sum(k.startswith("7習題") for k in mapping["titles"]) == 18
    assert len(set(mapping["titles"].values())) == 4 and "gh_ComprehensiveExercises" not in mapping["titles"].values()
    assert mapping["standalone_practices"] == ["隨堂練習14"]


def test_only_true_prompt_assets_and_each_is_stem_pinned():
    assert {k: v[0]["page"] for k, v in SOURCE["regions"].items()} == {
        "隨堂練習4": 7, "例題8": 13, "7習題 進階題12": 28,
    }
    assert all(len(SOURCE["verified_stems"][k]["stem_sha256"]) == 64 for k in SOURCE["regions"])
    assert set(k for k,v in SOURCE["verified_stems"].items() if v.get("misattributed_pictures")) == {
        "例題4","隨堂練習7","7習題 進階題11",
    }


def test_dependencies_and_truncated_source_repairs_keep_actual_givens():
    def stem(k):
        return SOURCE["verified_stems"][k]["problem_text_repair"]
    assert r"\begin{array}" in stem("隨堂練習5") and "5/8" not in stem("隨堂練習5")
    assert all(pct in stem("隨堂練習13") for pct in ("5％", "99％", "0.2％"))
    assert all(pct in stem("7習題 進階題13") for pct in ("70％", "20％", "完全無效"))
    assert r"\frac{25}{43}" in stem("7習題 進階題14") and "20％" in stem("7習題 進階題14")
    assert r"\begin{array}" in stem("例題5") and r"\o\ac" not in stem("例題5")


@pytest.mark.parametrize("label", ["例題4","隨堂練習7","7習題 進階題11","7習題 進階題13","7習題 進階題14","隨堂練習5","隨堂練習13"])
def test_exact_pre_review_capture_matches_and_changed_stem_refuses_narrow_repair(label):
    if not BASELINE.is_file():
        pytest.skip("isolated source capture is not present")
    record = next(q for q in json.loads(BASELINE.read_text(encoding="utf8"))["capture"]["before"] if q["label"] == label)
    notes = record["notes"]
    row = SimpleNamespace(source_description=label, problem_text=record["problem_text"], skill_id=record["skill_id"], detailed_solution=record["detailed_solution"])
    opts = dict(docx_hash=SOURCE["docx_sha256"], pdf_hash=SOURCE["pdf_sha256"], page_count=28)
    bad = SimpleNamespace(**{**vars(row), "problem_text": row.problem_text+"。"})
    assert apply_verified_text_review(bad, {}, SOURCE, **opts) is None
    actual = apply_verified_text_review(row, notes, SOURCE, **opts)
    assert actual == SOURCE["verified_stems"][label]["page"]
    if SOURCE["verified_stems"][label].get("misattributed_pictures"):
        assert notes["pdf_visual_status"] == "NO_VISUAL_REQUIRED"
        assert not notes.get("image_assets")
