"""Exact source-bound Stage 1 import rules for Math4A unit 10."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from types import SimpleNamespace
import json
import pytest
from core.textbook_stage1_auto_review import apply_verified_text_review, verified_visual_regions
from core.textbook_processor import find_general_high_source_skill_map

ROOT = Path(__file__).resolve().parents[1]
SCOPE = dict(curriculum="general", volume="數學4A", chapter="單元10 矩陣的應用")
SOURCE = next(x for x in json.loads((ROOT / "configs/stage1_verified_visual_regions.json").read_text(encoding="utf8"))["sources"]
              if all(x.get(k) == v for k, v in SCOPE.items()))
BASE = Path("C:/Users/yehiv/AppData/Local/Temp/mathb-4a-u10-replay/baseline-0056/report.json")


def test_u10_scope_binding_and_exact_chapter_distribution(tmp_path, monkeypatch):
    p = tmp_path / "source.pdf"
    p.touch()
    monkeypatch.setattr("core.textbook_stage1_auto_review._sha", lambda _: SOURCE["pdf_sha256"])
    opts = dict(docx_sha256=SOURCE["docx_sha256"], **SCOPE)
    assert verified_visual_regions(p, **opts) == SOURCE
    assert verified_visual_regions(p, **{**opts, "docx_sha256": "different"}) is None
    assert verified_visual_regions(p, **{**opts, "volume": "數學3A"}) is None
    m = find_general_high_source_skill_map(*SCOPE.values())
    assert m["exact_source"]["count"] == len(m["titles"]) == 37
    assert sum(k.startswith("10習題 ") for k in m["titles"]) == 15
    assert Counter(m["titles"].values()) == {
        "gh_LinearTransformationsOnAPlane": 8,
        "gh_ImportantLinearTransformations": 16,
        "gh_AreaRatioOfLinearTransformations": 4,
        "gh_TransitionMatrices": 9,
    }
    assert m["linked_examples"]["隨堂練習9"] == "例題11"
    assert m["linked_examples"]["隨堂練習10"] == "例題12"


def test_source_figures_and_drawing_boundary():
    assert {label: specs[0]["page"] for label, specs in SOURCE["regions"].items()} == {
        "隨堂練習4": 9, "隨堂練習5": 11, "隨堂練習6": 13, "10習題 進階題10": 30,
    }
    assert SOURCE["require_exact_visual_stem"] is True
    parts = SOURCE["verified_stems"]["隨堂練習4"]["response_contract"]["parts"]
    assert parts == [
        {"part": 1, "mode": "drawing", "auto_grade": False},
        {"part": 2, "mode": "calculation", "auto_grade": True, "reviewed_answer": "3:1"},
    ]
    original = SOURCE["verified_stems"]["例題10"]["problem_text_repair"]
    assert "0.9&0.2" in original and "0.1&0.8" in original
    assert "68.3" not in original and "69％" not in original


@pytest.mark.parametrize("label", list(SOURCE["verified_stems"]))
def test_exact_stem_and_misattributed_assets(label):
    if not BASE.is_file():
        pytest.skip("isolated source capture unavailable")
    raw = next(x for x in json.loads(BASE.read_text(encoding="utf8"))["capture"]["before"] if x["label"] == label)
    row = SimpleNamespace(source_description=label, problem_text=raw["problem_text"],
                          detailed_solution=raw["detailed_solution"], skill_id=raw["skill_id"])
    alt = SimpleNamespace(**{**vars(row), "problem_text": row.problem_text + "。"})
    spec = SOURCE["verified_stems"][label]
    assert sha256(row.problem_text.encode()).hexdigest() == spec["stem_sha256"]
    opts = dict(docx_hash=SOURCE["docx_sha256"], pdf_hash=SOURCE["pdf_sha256"], page_count=30)
    assert apply_verified_text_review(alt, {}, SOURCE, **opts) is None
    notes = raw["notes"]
    assert apply_verified_text_review(row, notes, SOURCE, **opts) == spec["page"]
    if "misattributed_pictures" in spec:
        assert notes["pdf_visual_status"] == "NO_VISUAL_REQUIRED"
        assert not notes.get("image_assets")
    if "problem_text_repair" in spec:
        assert row.problem_text == spec["problem_text_repair"]
