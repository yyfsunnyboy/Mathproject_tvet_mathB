"""U08 exact-source repairs preserve the prompt, figure and diagram-free questions."""
import json
from pathlib import Path
from types import SimpleNamespace
import pytest
import sympy as sp
from core.docx_data_tables import array_fingerprints
from core.textbook_stage1_auto_review import verified_visual_regions, apply_verified_text_review
from core.textbook_processor import find_general_high_source_skill_map
from core.textbook_stage1_gate import math_fidelity_issues, private_use_symbols

ROOT=Path(__file__).resolve().parents[1]
SCOPE=dict(curriculum="general",volume="數學4A",chapter="單元8 三元一次聯立方程式")
SOURCE=next(x for x in json.loads((ROOT/"configs/stage1_verified_visual_regions.json").read_text(encoding="utf8"))["sources"]
            if all(x.get(k)==v for k,v in SCOPE.items()))
BASELINE=Path(r"C:/Users/yehiv/AppData/Local/Temp/mathb-4a-u08-replay/baseline-2353/report.json")

def test_narrow_source_scope_and_map(tmp_path,monkeypatch):
    assert SOURCE["section"]=="8.三元一次聯立方程式" and SOURCE["publisher"]=="longteng"
    assert SOURCE["require_docx_sha256"] and SOURCE["require_exact_visual_stem"]
    p=tmp_path/"unknown.pdf"
    p.touch()
    assert verified_visual_regions(p,docx_sha256=SOURCE["docx_sha256"],**SCOPE) is None
    monkeypatch.setattr("core.textbook_stage1_auto_review._sha",lambda path:SOURCE["pdf_sha256"])
    assert verified_visual_regions(p,docx_sha256=SOURCE["docx_sha256"],**SCOPE)==SOURCE
    assert verified_visual_regions(p,docx_sha256="different",**SCOPE) is None
    mapping=find_general_high_source_skill_map(*SCOPE.values())
    assert len(mapping["titles"])==mapping["exact_source"]["count"]==31
    assert sum(k.startswith("8習題") for k in mapping["titles"])==10
    assert set(mapping["titles"].values())=={"gh_AdditionSubtractionEliminationMethod","gh_GaussianElimination"}
    assert mapping["standalone_practices"]==["隨堂練習6"]

def test_given_figure_and_restored_native_table():
    assert set(SOURCE["regions"])=={"例題5"}
    assert SOURCE["regions"]["例題5"][0]["page"]==6
    s=SOURCE["verified_stems"]["隨堂練習6"]
    assert array_fingerprints(s["problem_text_repair"])==[s["source_table_transcription"]["after"]]
    assert "3x − 2y + z = 2" in s["problem_text_repair"]
    assert "［1, −2, 5, 7；2, 1, 0, 4；0, 3, −1, −6］" in s["problem_text_repair"]
    assert "5x + 2y − z = 6" in s["problem_text_repair"]

def test_final_gaussian_back_substitution_recovers_original_solution():
    solved=sp.Matrix([[1,1,1],[0,1,sp.Rational(3,4)],[0,0,1]]).inv()*sp.Matrix([1,sp.Rational(3,4),sp.Rational(1,3)])
    assert tuple(solved)==(sp.Rational(1,6),sp.Rational(1,2),sp.Rational(1,3))
    s=SOURCE["verified_stems"]["例題6"]["detailed_solution_repair"]["text"]
    assert r"y+\frac{3}{4}z=\frac{3}{4}" in s
    assert not private_use_symbols(s) and not math_fidelity_issues(s)

@pytest.mark.parametrize("label", [*(f"例題{i}" for i in range(1,10)),"隨堂練習6","隨堂練習11"])
def test_repair_exact_capture_accepts_only_verified_stem(label):
    if not BASELINE.is_file():
        pytest.skip("isolated source capture is not available")
    record=next(q for q in json.loads(BASELINE.read_text(encoding="utf8"))["capture"]["before"] if q["label"]==label)
    n=record["notes"]
    row=SimpleNamespace(source_description=label,problem_text=record["problem_text"],skill_id=record["skill_id"],detailed_solution=record["detailed_solution"])
    args=dict(docx_hash=SOURCE["docx_sha256"],pdf_hash=SOURCE["pdf_sha256"],page_count=24)
    bad=SimpleNamespace(**{**vars(row),"problem_text":row.problem_text+"！"})
    assert apply_verified_text_review(bad,{},SOURCE,**args) is None
    assert apply_verified_text_review(row,n,SOURCE,**args)==SOURCE["verified_stems"][label]["page"]
    if label.startswith("例題"):
        assert not private_use_symbols(row.detailed_solution)
        assert not math_fidelity_issues(row.detailed_solution)
    if label=="隨堂練習11":
        assert n["pdf_visual_status"]=="NO_VISUAL_REQUIRED" and not n.get("image_assets")
