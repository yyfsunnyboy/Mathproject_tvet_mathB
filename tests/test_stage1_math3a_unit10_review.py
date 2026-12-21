"""U10 visual and PDF fidelity review preserves exact printed questions."""
import json
from pathlib import Path
from types import SimpleNamespace

import pytest
from core import textbook_stage1_auto_review as review
from core.textbook_stage1_gate import evaluate_row

SCOPE = dict(curriculum="general", volume="數學3A", chapter="單元10 二元一次聯立方程式")
ADV9 = (
    r"已知由向量 \(\vec{u}=\left ( { a,\ b } \right )\) 與 "
    r"\(\vec{v}=\left ( { c,\ d } \right )\) 所決定的平行四邊形面積為3，求由向量 "
    r"\(3\vec{u}+\vec{v}\) 與 \(\vec{u}-\vec{v}\) 所決定的平行四邊形面積。"
)


def _source():
    path = Path(__file__).resolve().parents[1] / "configs/stage1_verified_visual_regions.json"
    return next(s for s in json.loads(path.read_text(encoding="utf8"))["sources"]
                if all(s.get(k) == v for k, v in SCOPE.items()))


def test_u10_exact_source_uses_one_complete_two_panel_region_only(tmp_path, monkeypatch):
    source = _source()
    assert set(source["regions"]) == {"隨堂練習4"}
    region, = source["regions"]["隨堂練習4"]
    assert region["page"] == 7 and region["bbox"] == [411, 103, 521, 266]
    # The last numbers here are exact audited bounds of the vector paths
    # and the (a)/(b) printed labels; the stem ends before x405.
    x0, y0, x1, y1 = region["bbox"]
    assert 405 < x0 < 418 < 516 < x1 and y0 < 108 < 263 < y1 < 300
    assert {k: v["page"] for k, v in source["verified_stems"].items()} == {
        "例題10":15, "隨堂練習10":15, "10習題 基礎題7":21, "隨堂練習8":12,
        "例題4":6, "隨堂練習3":6, "10習題 進階題9":22,
    }
    assert all("problem_text_repair" not in spec for spec in source["verified_stems"].values())
    pdf = tmp_path / "10.pdf"
    pdf.write_bytes(b"non-matching edition")
    assert review.verified_visual_regions(pdf, **SCOPE) is None
    monkeypatch.setattr(review, "_sha", lambda path: source["pdf_sha256"])
    assert review.verified_visual_regions(pdf, **SCOPE) == source
    assert review.verified_visual_regions(pdf, **{**SCOPE, "volume":"數學3B"}) is None


@pytest.mark.parametrize("tamper", [None, "different-docx", "different-stem", "different-picture", "real-figure"])
def test_u10_advanced9_drops_only_the_misattributed_next_question_picture(tamper):
    source = _source()
    label = "10習題 進階題9"
    expected_picture, = source["verified_stems"][label]["misattributed_pictures"]
    stem = ADV9 if tamper != "different-stem" else ADV9.replace("面積為3", "面積為5")
    row = SimpleNamespace(source_description=label, problem_text=stem, detailed_solution="",
                          problem_type="", notes="{}")
    picture = {"expected":True, "location":"stem",
               "sha256": expected_picture if tamper != "different-picture" else "other"}
    notes = {"pdf_visual_status":"VISUAL_REQUIRED_MISSING", "source_evidence":{"pictures":[picture]}}
    if tamper == "real-figure":
        notes["image_assets"] = [{"path":"keep.png", "sha256":"unreviewed"}]
    row.notes = json.dumps(notes)
    assert "required_figure_missing" in evaluate_row(row)["blockers"]
    page = review.apply_verified_text_review(
        row, notes, source,
        docx_hash=(source["docx_sha256"] if tamper != "different-docx" else "other"),
        pdf_hash=source["pdf_sha256"], page_count=22,
    )
    if tamper:
        assert page is None and picture["expected"] and row.problem_text == stem
    else:
        assert page == 22 and not picture["expected"] and row.problem_text == ADV9
        row.notes = json.dumps(notes)
        assert not evaluate_row(row)["blockers"]


def test_u10_scope_binds_all_35_titles_to_exact_instructional_skills():
    from collections import Counter
    from core.textbook_processor import find_general_high_source_skill_map

    entry = find_general_high_source_skill_map(*SCOPE.values())
    assert Counter(entry["titles"].values()) == {
        "gh_EliminationMethod": 6, "gh_CramersRule": 7,
        "gh_AreaAndDeterminants": 7, "gh_GeometricMeaningOfLinearEquations": 7,
        "gh_PropertiesOfSecondOrderDeterminants": 8,
    }
    assert entry["linked_examples"] == {f"隨堂練習{i}": f"例題{i}" for i in range(1, 11)}
    assert entry["titles"]["10習題 基礎題4"] == "gh_GeometricMeaningOfLinearEquations"
    assert entry["titles"]["10習題 進階題9"] == "gh_AreaAndDeterminants"
    assert entry["titles"]["10習題 進階題10"] == "gh_EliminationMethod"
    assert "gh_UnitExercises" not in entry["titles"].values()
