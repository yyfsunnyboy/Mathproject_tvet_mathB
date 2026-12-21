from pathlib import Path
from types import SimpleNamespace
from hashlib import sha256
import json

import pytest

from core import textbook_stage1_auto_review as review


ROOT = Path(__file__).resolve().parents[1]
SOURCE = json.loads((ROOT / "configs/stage1_math3a_u07_source_review.json").read_text(encoding="utf-8"))
SCOPE = {key: SOURCE[key] for key in ("curriculum", "volume", "chapter")}


def test_unit07_requires_both_exact_printing_files(tmp_path, monkeypatch):
    pdf = tmp_path / "unit.pdf"
    pdf.touch()
    monkeypatch.setattr(review, "_sha", lambda _: SOURCE["pdf_sha256"])
    assert review.verified_visual_regions(pdf, **SCOPE) is None
    assert review.verified_visual_regions(pdf, **SCOPE, docx_sha256="wrong") is None
    assert review.verified_visual_regions(pdf, **SCOPE, docx_sha256=SOURCE["docx_sha256"]) == SOURCE
    monkeypatch.setattr(review, "_sha", lambda _: "wrong")
    assert review.verified_visual_regions(pdf, **SCOPE, docx_sha256=SOURCE["docx_sha256"]) is None


def test_unit07_reviewed_figures_and_workspace_do_not_use_adjacent_solution():
    regions = SOURCE["regions"]
    assert set(regions) == {
        "例題3", "隨堂練習5", "7習題 基礎題1", "7習題 基礎題2",
        "7習題 進階題9", "例題8", "隨堂練習3"
    }
    assert regions["隨堂練習5"][0]["page"] == 9
    assert regions["例題8"][0]["bbox"][3] < 500
    assert SOURCE["answer_workspaces"]["隨堂練習1"][0]["page"] == 3
    assert SOURCE["verified_stems"]["7習題 進階題8"]["misattributed_pictures"]


def test_reviewed_exact_stem_and_link_never_accept_an_altered_row():
    label = "隨堂練習10"
    row = SimpleNamespace(source_description=label+" [linked_example=例題8]",problem_text="altered")
    notes = {}
    kwargs = dict(docx_hash=SOURCE["docx_sha256"], pdf_hash=SOURCE["pdf_sha256"],page_count=20)
    assert review.apply_verified_text_review(row,notes,SOURCE,**kwargs) is None
    assert "例題8" in row.source_description
    assert not notes


def test_q7_exact_exponential_substitution_stem_is_not_square_rhs():
    spec = SOURCE["verified_stems"]["7習題 進階題7"]
    assert r"10^{x}" in spec["problem_text_repair"]
    assert r"\frac{x}{2}" in spec["problem_text_repair"]
