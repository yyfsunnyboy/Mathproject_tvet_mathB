"""Exact source-bound Stage 1 checks for Math4A matrix operations."""
import json
from pathlib import Path
from types import SimpleNamespace
import pytest
import sympy as sp
from core.textbook_stage1_auto_review import verified_visual_regions, apply_verified_text_review
from core.textbook_processor import find_general_high_source_skill_map

ROOT=Path(__file__).resolve().parents[1]
SCOPE=dict(curriculum="general",volume="數學4A",chapter="單元9 矩陣的運算")
SOURCE=next(x for x in json.loads((ROOT/"configs/stage1_verified_visual_regions.json").read_text(encoding="utf8"))["sources"]
            if all(x.get(k)==v for k,v in SCOPE.items()))
BASE=Path(r"C:/Users/yehiv/AppData/Local/Temp/mathb-4a-u09-replay/baseline-0016/report.json")


def test_u09_exact_source_guard_and_scope(tmp_path,monkeypatch):
    p=tmp_path/"source.pdf"
    p.touch()
    assert verified_visual_regions(p,docx_sha256=SOURCE["docx_sha256"],**SCOPE) is None
    monkeypatch.setattr("core.textbook_stage1_auto_review._sha",lambda p:SOURCE["pdf_sha256"])
    assert verified_visual_regions(p,docx_sha256=SOURCE["docx_sha256"],**SCOPE)==SOURCE
    assert verified_visual_regions(p,docx_sha256="different",**SCOPE) is None
    assert verified_visual_regions(p,docx_sha256=SOURCE["docx_sha256"],**{**SCOPE,"chapter":"單元10 矩陣的應用"}) is None
    mapping=find_general_high_source_skill_map(*SCOPE.values())
    assert mapping["exact_source"]["count"]==len(mapping["titles"])==54
    assert sum(k.startswith("9習題") for k in mapping["titles"])==18
    assert mapping["standalone_practices"]==["隨堂練習1","隨堂練習16"]
    assert "gh_MatricesAndDataTables" not in mapping["titles"].values()
    assert not SOURCE["regions"]


def test_chapter_q14_recovers_both_parts_in_the_printed_matrix_order():
    stem=SOURCE["verified_stems"]["9習題 進階題14"]["problem_text_repair"]
    assert r"求 \(A\)" in stem
    assert r"\begin{array}{cc}a&c\\b&d\end{array}" in stem
    given=sp.Matrix([[2,1],[1,5]])
    result=given*sp.Matrix([[7,9],[3,4]]).inv()
    coefficients=given.inv()*result
    assert result==sp.Matrix([[5,-11],[-11,26]])
    assert coefficients==sp.Matrix([[4,-9],[-3,7]])


def test_standalone_companion_matrix_inputs_are_restated_correctly():
    s4=SOURCE["verified_stems"]["隨堂練習4"]["problem_text_repair"]
    s11=SOURCE["verified_stems"]["隨堂練習11"]["problem_text_repair"]
    assert r"2 & 5 & 0" in s4 and "B+A" in s4 and "7 & 3 & 3" not in s4
    assert r"5 & -2" in s11 and r"3 & 4" in s11 and "AC+BC" in s11 and "9 & 12" not in s11


@pytest.mark.parametrize("label",["隨堂練習1","隨堂練習3","隨堂練習4","隨堂練習11","隨堂練習16","9習題 進階題14"])
def test_verified_stem_repair_rejects_different_raw_source(label):
    if not BASE.is_file():
        pytest.skip("isolated source capture is not present")
    item=next(q for q in json.loads(BASE.read_text(encoding="utf8"))["capture"]["before"] if q["label"]==label)
    p=SimpleNamespace(source_description=label,problem_text=item["problem_text"],detailed_solution=item["detailed_solution"],skill_id=item["skill_id"])
    altered=SimpleNamespace(**{**vars(p),"problem_text":p.problem_text+"。"})
    opts=dict(docx_hash=SOURCE["docx_sha256"],pdf_hash=SOURCE["pdf_sha256"],page_count=34)
    assert apply_verified_text_review(altered,{},SOURCE,**opts) is None
    n=item["notes"]
    spec=SOURCE["verified_stems"][label]
    assert apply_verified_text_review(p,n,SOURCE,**opts)==spec["page"]
    assert n.get("manual_stem_review",{}).get("page")==spec["page"]
    if "problem_text_repair" in spec:
        assert p.problem_text==spec["problem_text_repair"]
