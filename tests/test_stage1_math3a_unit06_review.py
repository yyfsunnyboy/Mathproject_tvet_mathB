"""Exact, reviewed U06 source exceptions stay bound to the workbook and raw stem."""
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from core import textbook_stage1_auto_review as review

SCOPE = dict(curriculum="general", volume="數學3A", chapter="單元6 對數與對數律")
RAW_PRACTICE10 = (
    r"聲音的強度是用每平方公尺多少瓦特（W/\(m ^ { 2 }\)）來衡量，測得聲音的強度w瓦特"
    r"與其音量d分貝之間的關係式為 \(d=10log\frac { w } { 10 ^ { - } ^ { 12 } }\)。"
    r"令 \(w=10 ^ { x }\)、\(d=y\)，求出y對x的關係式（表示成 \(y=ax+b\)）。"
)
RAW_BASIC6 = r"求 \(log_{ 2 } \frac { 4\sqrt[] { 3 } } { 3 }+\frac { 1 } { 2 }log_{ 2 } 6\) 的值。"


def _source():
    path = Path(__file__).resolve().parents[1] / "configs/stage1_verified_visual_regions.json"
    return next(s for s in json.loads(path.read_text(encoding="utf8"))["sources"]
                if all(s.get(k) == v for k, v in SCOPE.items()))


def test_u06_exact_review_only_names_the_five_audited_stems_and_no_figures():
    source = _source()
    assert source["regions"] == {}
    assert {label: spec["page"] for label, spec in source["verified_stems"].items()} == {
        "隨堂練習4": 7, "例題10": 11, "隨堂練習10": 12,
        "6習題 基礎題4": 16, "6習題 基礎題6": 17,
    }
    table = source["verified_stems"]["例題10"]["problem_text_repair"]
    assert r"s & 1 & \cdots & x=\log s & 0" in table
    assert r"t & 10 & \cdots & y=\log t & 1" in table
    assert "(1)" in table and "(2)" in table and all(s in table for s in "①②③④⑤")


@pytest.mark.parametrize("bad", ["docx", "pdf", "changed-stem", "other-label", None])
def test_u06_negative_twelfth_power_repair_fails_closed(bad):
    source = _source()
    row = SimpleNamespace(source_description="隨堂練習10 [source_type=in_class_practice]",
                          problem_text=RAW_PRACTICE10)
    if bad == "changed-stem":
        row.problem_text = RAW_PRACTICE10.replace("{ 12 }", "{ 13 }")
    if bad == "other-label":
        row.source_description = "隨堂練習9"
    orig = row.problem_text
    notes = {"pdf_visual_status": "NO_VISUAL_REQUIRED"}
    page = review.apply_verified_text_review(row, notes, source, page_count=18,
              docx_hash=source["docx_sha256"] if bad != "docx" else "other",
              pdf_hash=source["pdf_sha256"] if bad != "pdf" else "other")
    if bad:
        assert page is None and row.problem_text == orig
        assert "manual_stem_review" not in notes
    else:
        assert page == 12 and r"10^{-12}" in row.problem_text
        assert notes["raw_problem_backup"] == orig


def test_u06_short_formula_stem_passes_without_changing_the_workbook_item():
    source = _source()
    row = SimpleNamespace(source_description="6習題 基礎題6", problem_text=RAW_BASIC6)
    assert review.apply_verified_text_review(
        row, {}, source, docx_hash=source["docx_sha256"],
        pdf_hash=source["pdf_sha256"], page_count=18,
    ) == 17
    assert row.problem_text == RAW_BASIC6

@pytest.mark.parametrize("tamper", [False, True])
def test_u06_corrected_student_table_retains_auditable_pdf_and_word_evidence(tamper):
    from core.docx_data_tables import stem_retains_table

    source = _source()
    spec = source["verified_stems"]["例題10"]
    lines = spec["problem_text_repair"].splitlines()
    lines[1] = (r"\(\begin{array}{|c|c|c|c|c|c|c|}\hline s & 1 & \text{……} & & & 0 & \text{……} "
                r"\\ \hline t & 10 & \text{……} & & & 1 & \text{……} \\ \hline \end{array}\)")
    raw = "\n".join(lines)
    row = SimpleNamespace(source_description="例題10", problem_text=raw)
    before = spec["source_table_transcription"]["before"]
    table = {"fingerprint": ("wrong" if tamper else before), "expected": True,
             "location": "stem", "representable": True}
    notes = {"source_evidence": {"tables": [table]}}
    page = review.apply_verified_text_review(
        row, notes, source, docx_hash=source["docx_sha256"],
        pdf_hash=source["pdf_sha256"], page_count=18,
    )
    if tamper:
        assert page is None and row.problem_text == raw and "original_fingerprint" not in table
    else:
        assert page == 11 and notes["raw_problem_backup"] == raw
        assert table["original_fingerprint"] == before
        assert stem_retains_table(row.problem_text, table)
        assert stem_retains_table(raw, {"fingerprint": before})
        assert not stem_retains_table(raw, table)
