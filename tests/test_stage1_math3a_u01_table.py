import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

from core.textbook_stage1_auto_review import apply_verified_text_review


def test_verified_math3a_table_repair_preserves_exact_blank_columns(monkeypatch):
    catalog = json.loads((Path(__file__).resolve().parents[1] /
                          "configs/stage1_verified_visual_regions.json").read_text(encoding="utf-8"))
    # Later units of the same volume were added ahead of Unit 1 in this catalog.
    # Select the conversion-table review by volume and chapter.
    review = next(x for x in catalog["sources"]
                  if x.get("volume") == "\u6578\u5b783A" and x.get("chapter") == "\u55ae\u51431 \u5f27\u5ea6\u91cf")
    assert "problem_text_repair" in review["verified_stems"]["\u96a8\u5802\u7df4\u7fd24"]
    label = "\u96a8\u5802\u7df4\u7fd24"
    declared = review["verified_stems"][label]
    text = "source fixture"
    # Isolate match gating from controlled table content, which is checked below.
    monkeypatch.setitem(declared, "stem_sha256", hashlib.sha256(text.encode()).hexdigest())
    row = SimpleNamespace(source_description=label, problem_text=text, detailed_solution="")
    kwargs = dict(docx_hash=review["docx_sha256"], pdf_hash=review["pdf_sha256"], page_count=20)
    wrong_pdf = {**kwargs, "pdf_hash": "x"}
    assert apply_verified_text_review(row, {}, review, **wrong_pdf) is None
    assert row.problem_text == text
    notes = {}
    assert apply_verified_text_review(row, notes, review, **kwargs) == 6
    top, bottom = row.problem_text.split(r"\\ \hline ")[:2]
    top = [x.strip() for x in top.split("&")[1:]]
    bottom = [x.strip() for x in bottom.split("&")[1:]]
    assert len(top) == len(bottom) == 11
    assert [i for i, x in enumerate(top, 1) if not x] == [3, 6, 9, 10]
    assert [i for i, x in enumerate(bottom, 1) if not x] == [2, 5, 7, 8, 11]
    assert {i: bottom[i-1] for i in (3,4,6,9,10)} == {
        3:r"\frac{\pi}{4}", 4:r"\frac{\pi}{3}", 6:r"\frac{2\pi}{3}",
        9:r"\pi", 10:r"\frac{3\pi}{2}"}
    assert notes["raw_problem_backup"] == text
