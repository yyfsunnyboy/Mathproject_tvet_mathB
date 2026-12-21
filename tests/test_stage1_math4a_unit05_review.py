"""Math4A unit 5 Stage 1 review stays bound to the exact Word/PDF pair, publisher, section and question stems."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
from types import SimpleNamespace

import pytest
import sympy as sp

from core import textbook_stage1_auto_review as review
from core.docx_data_tables import array_fingerprints
from core.textbook_processor import find_general_high_source_skill_map
from core.textbook_stage1_gate import evaluate_row

ROOT = Path(__file__).resolve().parents[1]
SCOPE = {"curriculum": "general", "volume": "數學4A", "chapter": "單元5 空間中的平面"}
SECTION = "5.空間中的平面"
DOCX = "6978442f933450f2985bbb8ddebe0f461abf0b0fe3ddd760515fa38eae2af035"
PDF = "495caba42751a5fa9e3c4bdb5cd541bd3a41f7c604bb878ebecd6ef3ae6f275a"
SUMMARY = ROOT / "tests/fixtures/stage1_math4a_unit05_replay_summary.json"

FIGURES = {
    "例題6": (9, [398, 131, 513, 226], "07c747a6277dbdb94616529d021bbc0bcacf4d06ee5d4c5d762cfc8790e5216d"),
    "5習題 基礎題2": (13, [401, 540, 531, 650], "71d6090af1a5029ec0c2147d54b253a3cfc0c4c2bb8a7225793812a78c8d056f"),
    "5習題 進階題8": (15, [405, 525, 531, 618], "3a92066322ad08cd9b3f392523c2a374465048a28ff86a755117a8df9cbedb52"),
    "5習題 進階題10": (16, [411, 405, 530, 529], "e0b4259cbd30276d9a49b9afd43e919935d385fb6966ba07f9810b14c799065b"),
}
MISATTRIBUTED = {
    "5習題 基礎題1": "90b0baa56b648fc86ed93a21aa6c5801464cb6d2f65941d3f4bde4b88e837481",
    "5習題 進階題7": "7d27d5e6a26f502d6271ed4dcd3df810acb6f4df5dbc2478d0b88293eca20ea6",
    "5習題 進階題9": "9ddfb00936c21320ad7cd54ccc68da1f541cfcf54ae61a41cc311220b030e1d4",
}
PLANE = {
    "例題1", "例題2", "例題3", "例題4", "隨堂練習1", "隨堂練習2", "隨堂練習3", "隨堂練習4", "隨堂練習5",
    "5習題 觀念澄清1", "5習題 基礎題1", "5習題 基礎題2", "5習題 基礎題3", "5習題 進階題9",
}
ANGLE = {"例題5", "例題6", "隨堂練習6", "隨堂練習7", "5習題 觀念澄清2", "5習題 基礎題4", "5習題 進階題8"}
POINT = {"例題7", "隨堂練習8", "5習題 觀念澄清3", "5習題 基礎題5", "5習題 進階題7", "5習題 進階題10"}
PARALLEL = {"例題8", "隨堂練習9", "5習題 觀念澄清4", "5習題 基礎題6"}


def _source():
    sources = json.loads((ROOT / "configs/stage1_verified_visual_regions.json").read_text(encoding="utf8"))["sources"]
    matches = [source for source in sources if all(source.get(k) == v for k, v in SCOPE.items())]
    assert len(matches) == 1
    return matches[0]


def _summary():
    return json.loads(SUMMARY.read_text(encoding="utf-8"))


def _rows(run):
    return {row["label"]: row for row in _summary()[run]["rows"]}


def _contract(label):
    return _source()["verified_stems"][label]["response_contract"]


def _row(label, stem, notes=None):
    return SimpleNamespace(
        source_description=label,
        problem_text=stem,
        detailed_solution="",
        problem_type="",
        skill_id="",
        notes=json.dumps(notes or {}, ensure_ascii=False),
    )


def test_u05_review_is_pinned_to_both_source_hashes_publisher_scope_and_section(tmp_path, monkeypatch):
    source = _source()
    assert source["docx_sha256"] == DOCX and source["pdf_sha256"] == PDF
    assert source["require_docx_sha256"] is True
    assert source["require_exact_visual_stem"] is True
    assert source["section"] == SECTION
    assert source["publisher"] == "longteng"
    pdf = tmp_path / "unit.pdf"
    pdf.write_bytes(b"different printing")
    assert review.verified_visual_regions(pdf, docx_sha256=DOCX, **SCOPE) is None
    monkeypatch.setattr(review, "_sha", lambda path: PDF)
    assert review.verified_visual_regions(pdf, docx_sha256=DOCX, **SCOPE) == source
    assert review.verified_visual_regions(pdf, docx_sha256="other-docx", **SCOPE) is None
    assert review.verified_visual_regions(pdf, docx_sha256=None, **SCOPE) is None
    assert review.verified_visual_regions(pdf, docx_sha256=DOCX, **{**SCOPE, "volume": "數學3A"}) is None
    assert review.verified_visual_regions(pdf, docx_sha256=DOCX, **{**SCOPE, "chapter": "單元4 三階行列式"}) is None
    entry = find_general_high_source_skill_map(*SCOPE.values())
    assert entry["section"] == SECTION
    assert entry["exact_source"] == {"publisher": "longteng", "count": 31, "docx_sha256": DOCX, "pdf_sha256": PDF}
    summary = _summary()
    assert summary["scope"]["section"] == SECTION and summary["scope"]["publisher"] == "longteng"
    for run in ("baseline", "candidate"):
        assert summary[run]["sources"] == {"docx_sha256": DOCX, "pdf_sha256": PDF}
        assert {row["source_section"] for row in summary[run]["rows"]} == {SECTION}
        assert {row["source_chapter"] for row in summary[run]["rows"]} == {SCOPE["chapter"]}


def test_u05_question_count_is_31_with_14_chapter_end_items():
    labels = list(_source()["verified_stems"])
    assert len(labels) == 31
    assert sum(label.startswith("例題") for label in labels) == 8
    assert sum(label.startswith("隨堂練習") for label in labels) == 9
    chapter = [label for label in labels if label.startswith("5習題")]
    assert len(chapter) == 14
    assert sum("觀念澄清" in label for label in chapter) == 4
    assert sum("基礎題" in label for label in chapter) == 6
    assert sum("進階題" in label for label in chapter) == 4
    assert len(_summary()["candidate"]["rows"]) == 31


def test_u05_pages_follow_the_printed_source_order():
    pages = {label: spec["page"] for label, spec in _source()["verified_stems"].items()}
    assert [pages[f"例題{i}"] for i in range(1, 9)] == [2, 3, 4, 5, 8, 9, 11, 12]
    assert [pages[f"隨堂練習{i}"] for i in range(1, 10)] == [2, 4, 4, 6, 6, 8, 9, 11, 12]
    assert all(pages[f"5習題 觀念澄清{i}"] == 13 for i in range(1, 5))
    assert [pages[f"5習題 基礎題{i}"] for i in range(1, 7)] == [13, 13, 14, 14, 14, 15]
    assert [pages[f"5習題 進階題{i}"] for i in range(7, 11)] == [15, 15, 16, 16]
    assert {row["label"]: row["pdf_page"] for row in _summary()["candidate"]["rows"]} == pages


def test_u05_reviewed_stems_are_pinned_to_imported_stem_hashes():
    baseline = _rows("baseline")
    for label, spec in _source()["verified_stems"].items():
        assert baseline[label]["problem_text_sha256"] == spec["stem_sha256"], label


def test_u05_figure_questions_use_reviewed_question_regions():
    source = _source()
    assert set(source["regions"]) == set(FIGURES)
    for label, (page, bbox, _) in FIGURES.items():
        spec = source["regions"][label][0]
        assert spec["page"] == page and spec["bbox"] == bbox
        x0, y0, x1, y1 = bbox
        assert 0 <= x0 < x1 <= 610 and 0 <= y0 < y1 <= 794
    # Example 6 keeps the question figure to the right of the stem and above the worked solution diagram.
    assert source["regions"]["例題6"][0]["bbox"][0] >= 398
    assert source["regions"]["例題6"][0]["bbox"][3] <= 226


def test_u05_candidate_assets_match_reviewed_regions_and_hashes():
    rows = _rows("candidate")
    figured = {label: row for label, row in rows.items() if row["assets"]}
    assert set(figured) == set(FIGURES)
    for label, (page, bbox, digest) in FIGURES.items():
        assets = figured[label]["assets"]
        assert len(assets) == 1
        assert assets[0]["source_page"] == page
        assert [float(v) for v in assets[0]["bbox"]] == [float(v) for v in bbox]
        assert assets[0]["sha256"] == digest
        assert figured[label]["pdf_visual_status"] == "VISUAL_ATTACHED"


def test_u05_baseline_example6_crop_included_the_question_box():
    asset = _rows("baseline")["例題6"]["assets"][0]
    assert asset["bbox"][0] < 100
    assert asset["bbox"][3] > 226
    assert asset["sha256"] != FIGURES["例題6"][2]


def test_u05_baseline_exercise_crops_differ_from_the_audited_bounds():
    baseline = _rows("baseline")
    for label in ("5習題 基礎題2", "5習題 進階題10"):
        assert [float(v) for v in baseline[label]["assets"][0]["bbox"]] != [float(v) for v in FIGURES[label][1]]
    assert baseline["5習題 進階題8"]["assets"] == []


@pytest.mark.parametrize("label", sorted(MISATTRIBUTED))
def test_u05_neighbor_figures_are_not_required_for_questions_without_figures(label):
    spec = _source()["verified_stems"][label]
    assert spec["misattributed_pictures"] == [MISATTRIBUTED[label]]
    assert label not in _source()["regions"]
    baseline = _rows("baseline")[label]
    assert baseline["pdf_visual_status"] == "VISUAL_REQUIRED_MISSING"
    assert [p["sha256"] for p in baseline["stem_pictures"] if p["expected"]] == [MISATTRIBUTED[label]]
    candidate = _rows("candidate")[label]
    assert candidate["assets"] == []
    assert candidate["pdf_visual_status"] == "NO_VISUAL_REQUIRED"
    assert all(p["expected"] is False for p in candidate["stem_pictures"])


def test_u05_missing_figure_gate_still_blocks_an_unreviewed_missing_figure():
    row = _row(
        "5習題 進階題8",
        "右圖是一台螢幕被打開的筆記型電腦。",
        {"pdf_visual_status": "VISUAL_REQUIRED_MISSING", "visual_required_missing": True},
    )
    assert "required_figure_missing" in evaluate_row(row)["blockers"]
    picture = _row(
        "5習題 基礎題1",
        "已知兩點，求平面方程式。",
        {
            "pdf_visual_status": "NO_VISUAL_REQUIRED",
            "source_evidence": {"pictures": [{"location": "stem", "sha256": "a" * 64, "expected": True}]},
        },
    )
    assert "required_figure_missing" in evaluate_row(picture)["blockers"]


def test_u05_text_review_requires_exact_stem_and_source_pair():
    source = _source()
    notes = {
        "pdf_visual_status": "VISUAL_REQUIRED_MISSING",
        "source_evidence": {"pictures": [{"location": "stem", "sha256": MISATTRIBUTED["5習題 基礎題1"], "expected": True}]},
    }
    assert review.apply_verified_text_review(
        _row("5習題 基礎題1", "changed stem"), dict(notes), source, docx_hash=DOCX, pdf_hash=PDF, page_count=16
    ) is None
    assert review.apply_verified_text_review(
        _row("5習題 基礎題1", "changed stem"), dict(notes), source, docx_hash="other", pdf_hash=PDF, page_count=16
    ) is None
    assert review.apply_verified_text_review(
        _row("隨堂練習7", "承例題6。"), dict(notes), source, docx_hash=DOCX, pdf_hash="other", page_count=16
    ) is None


def test_u05_practice7_restates_example6_premises_and_uses_its_own_points():
    spec = _source()["verified_stems"]["隨堂練習7"]
    repair = spec["problem_text_repair"]
    assert spec["stem_repair_resolves_dependency"] is True
    assert spec["reviewed_linked_example"] == "例題6"
    assert "承例題" not in repair
    for fragment in (
        "板面盡量保持和太陽光垂直",
        "將地面視為xy平面",
        "並設太陽能板所在的平面為E",
        r"C\left ( { 2,\ -1,\ 3 } \right )",
        r"D\left ( { 1,\ -2,\ 2 } \right )",
        "（度數四捨五入到整數位）",
    ):
        assert fragment in repair
    assert "A\\left" not in repair and "B\\left" not in repair
    for answer in ("17", "45", "135", "55", "125", r"\sqrt"):
        assert answer not in repair
    assert "隨堂練習7" not in _source()["regions"]
    baseline = _rows("baseline")["隨堂練習7"]
    candidate = _rows("candidate")["隨堂練習7"]
    assert baseline["continues_example_text"] is True
    assert candidate["continues_example_text"] is False
    assert candidate["dependency_resolved_by_reviewed_stem_repair"] is True
    assert candidate["problem_text_sha256"] == hashlib.sha256(repair.encode("utf-8")).hexdigest()
    assert candidate["assets"] == []


def test_u05_practice5_keeps_native_table_header_completed_xy_column_and_blank_cells():
    spec = _source()["verified_stems"]["隨堂練習5"]
    repair = spec["problem_text_repair"]
    assert spec["source_table_transcription"] == {"before": "43f2d185546a592fb381", "after": "42b8714db38a90265e4b"}
    assert array_fingerprints(repair) == ["42b8714db38a90265e4b"]
    baseline = _rows("baseline")["隨堂練習5"]["native_tables"]
    candidate = _rows("candidate")["隨堂練習5"]["native_tables"]
    assert baseline["stem_fingerprints"] == ["43f2d185546a592fb381"]
    assert baseline["cells"][0][1] == [r"\text{法向量}", "", "", ""]
    assert candidate["stem_fingerprints"] == ["42b8714db38a90265e4b"]
    assert candidate["evidence"][0]["original_fingerprint"] == "43f2d185546a592fb381"
    cells = candidate["cells"][0]
    assert cells[0] == [r"\text{平面}", r"\text{xy平面}", r"\text{yz平面}", r"\text{xz平面}"]
    assert cells[1] == [r"\text{法向量}", r"\left ( { 0,\ 0,\ 1 } \right )", "", ""]
    assert cells[2] == [r"\text{平面方程式}", "z=0", "", ""]
    assert candidate["evidence"][0]["n_rows"] == 3 and candidate["evidence"][0]["n_cols"] == 4
    row = _rows("candidate")["隨堂練習5"]
    assert row["assets"] == [] and row["pdf_visual_status"] == "NO_VISUAL_REQUIRED"
    assert row["linked_example"] is None
    parts = _contract("隨堂練習5")["parts"]
    assert [part["field"] for part in parts] == ["yz_normal", "xz_normal", "yz_equation", "xz_equation"]


def test_u05_skill_map_uses_existing_formal_skills_and_reports_merged_distance_skill():
    entry = find_general_high_source_skill_map(*SCOPE.values())
    assert entry["id"] == "general_math4a_u05_planes_in_space_exact_20261221"
    titles = entry["titles"]
    assert set(titles) == set(_source()["verified_stems"])
    assert set(titles.values()) == {"gh_PlaneEquation", "gh_AngleBetweenTwoPlanes", "gh_PointToPlaneDistance"}
    assert {label for label, skill in titles.items() if skill == "gh_PlaneEquation"} == PLANE
    assert {label for label, skill in titles.items() if skill == "gh_AngleBetweenTwoPlanes"} == ANGLE
    assert {label for label, skill in titles.items() if skill == "gh_PointToPlaneDistance"} == POINT | PARALLEL
    assert Counter(titles.values()) == {"gh_PlaneEquation": 14, "gh_AngleBetweenTwoPlanes": 7, "gh_PointToPlaneDistance": 10}
    assert "gh_PointToPlaneDistance" in entry["taxonomy_note"]
    assert "No new Skill ID is created" in entry["taxonomy_note"]
    rows = _rows("candidate")
    assert {label: row["skill_id"] for label, row in rows.items()} == titles
    summary = _summary()["candidate"]
    assert summary["bound_skill_ids"] == ["gh_AngleBetweenTwoPlanes", "gh_PlaneEquation", "gh_PointToPlaneDistance"]
    assert summary["formal_skills_reused"] == 3
    assert summary["skill_map"]["applied"] is True
    assert summary["skill_map"]["unmapped"] == summary["skill_map"]["missing"] == []
    assert not summary["skill_map"].get("error")
    baseline = _rows("baseline")
    assert baseline["5習題 觀念澄清2"]["skill_id"] == "gh_PlaneEquation"
    assert baseline["5習題 進階題9"]["skill_id"] == "gh_AngleBetweenTwoPlanes"
    assert baseline["5習題 進階題8"]["skill_id"] == "gh_DistanceFormulas"


def test_u05_distance_concepts_stay_distinct_inside_the_merged_formal_skill():
    for label in POINT:
        assert _contract(label)["concept"] == "point_to_plane_distance", label
    for label in PARALLEL:
        assert _contract(label)["concept"] == "distance_between_parallel_planes", label
    candidate = _rows("candidate")
    for label in POINT | PARALLEL:
        assert candidate[label]["response_contract"]["concept"] == _contract(label)["concept"]


def test_u05_linked_examples_follow_the_offset_practice_numbering():
    entry = find_general_high_source_skill_map(*SCOPE.values())
    expected = {
        "隨堂練習1": "例題1", "隨堂練習2": "例題2", "隨堂練習3": "例題3", "隨堂練習4": "例題4",
        "隨堂練習6": "例題5", "隨堂練習7": "例題6", "隨堂練習8": "例題7", "隨堂練習9": "例題8",
    }
    assert entry["linked_examples"] == expected
    assert entry["standalone_practices"] == ["隨堂練習5"]
    rows = _rows("candidate")
    assert {label: row["linked_example"] for label, row in rows.items() if row["linked_example"]} == expected
    baseline = _rows("baseline")
    assert baseline["隨堂練習5"]["linked_example"] == "例題4"
    assert baseline["隨堂練習6"]["linked_example"] == "例題6"
    assert baseline["隨堂練習8"]["linked_example"] == "例題8"
    assert entry["secondary_skills"] == {
        "例題6": ["gh_PlaneEquation"],
        "5習題 基礎題5": ["gh_PlaneEquation"],
        "5習題 進階題8": ["gh_PlaneEquation"],
    }


def test_u05_reviewed_answers_follow_the_independent_audit():
    answers = {label: spec["response_contract"]["reviewed_answer"] for label, spec in _source()["verified_stems"].items()}
    expected = {
        "例題1": "3x - 2y + z = 2",
        "隨堂練習1": "x + 3y + 2z = -3",
        "例題2": "x + 2y - 3z = -7",
        "隨堂練習2": "3x + z = 7",
        "例題3": "3x - y - z = 2",
        "隨堂練習3": "2x - y + 2z = 0",
        "例題4": "15x + 10y + 6z = 30",
        "隨堂練習4": "k = 7",
        "例題5": "120° 與 60°",
        "例題6": "(1) 3x + 4y + 5z = 17；(2) 45° 與 135°",
        "隨堂練習6": "90°",
        "隨堂練習7": "sin θ = √6/3；θ 為 55° 與 125°",
        "例題7": "2",
        "隨堂練習8": "d = -1 或 d = 11",
        "例題8": "13/6",
        "隨堂練習9": "d = -9 或 d = 11",
        "5習題 基礎題1": "x + 2y - 2z = 3",
        "5習題 基礎題2": "(1) c = 1；(2) d = -4",
        "5習題 基礎題3": "2x + y + 2z = 7",
        "5習題 基礎題4": "1/√10",
        "5習題 基礎題5": "(1) x - 2y + 2z = 2；(2) OH = 2/3",
        "5習題 基礎題6": "(1) 11/6；(2) 2x - 3y + 6z = 3",
        "5習題 進階題7": "2√2，於 P = (-3/5, 4/5, 0) 達到",
        "5習題 進階題8": "(1) 3x - 4y - 5z = 2；(2) 45° 與 135°",
        "5習題 進階題9": "x - y + z = 0",
        "5習題 進階題10": "(1) HD = 6；(2) AD = 3√2",
    }
    for label, answer in expected.items():
        assert answers[label] == answer, label
    assert [answers[f"5習題 觀念澄清{i}"] for i in range(1, 5)] == ["○", "○", "○", "×"]
    for label in ("例題5", "隨堂練習8", "隨堂練習9"):
        assert _contract(label)["answer_cardinality"] == "unordered_solution_set"
        assert _contract(label)["order_matters"] is False
    for label in ("例題5",):
        assert _contract(label)["includes_supplementary_pair"] is True
    for label in ("例題6", "隨堂練習7", "5習題 進階題8"):
        assert _contract(label)["parts"][1]["includes_supplementary_pair"] is True
        assert _contract(label)["parts"][1]["order_matters"] is False
    assert _contract("隨堂練習6")["perpendicular_single_angle"] is True
    assert _contract("5習題 觀念澄清2")["perpendicular_single_angle"] is True
    for label in ("例題1", "5習題 基礎題1", "5習題 進階題9"):
        assert "nonzero scalar multiple" in _contract(label)["equivalent_forms"]
    candidate = _rows("candidate")
    for label, spec in _source()["verified_stems"].items():
        assert candidate[label]["response_contract"]["reviewed_answer"] == spec["response_contract"]["reviewed_answer"]


def test_u05_independent_recomputation_of_selected_answers():
    x, y, z = sp.symbols("x y z")
    # Practice 7: DC = (1, 1, 1) is normal to the panel.
    normal = sp.Matrix([2, -1, 3]) - sp.Matrix([1, -2, 2])
    assert normal == sp.Matrix([1, 1, 1])
    cos_theta = normal.dot(sp.Matrix([0, 0, 1])) / normal.norm()
    assert sp.simplify(sp.sqrt(1 - cos_theta**2) - sp.sqrt(6) / 3) == 0
    assert round(float(sp.deg(sp.acos(cos_theta)))) == 55
    assert round(float(180 - sp.deg(sp.acos(cos_theta)))) == 125
    # Advanced exercise 7.
    px, py = sp.Rational(-3, 5), sp.Rational(4, 5)
    assert px**2 + py**2 == 1
    assert abs(3 * px - 4 * py - 15) / sp.sqrt(50) == 2 * sp.sqrt(2)
    # Advanced exercise 8.
    ab = sp.Matrix([6, 4, 0]) - sp.Matrix([2, 1, 0])
    ap = sp.Matrix([7, 1, 3]) - sp.Matrix([2, 1, 0])
    assert ab.cross(ap) == sp.Matrix([9, -12, -15])
    assert 3 * 2 - 4 * 1 == 2
    # Advanced exercise 9.
    assert sp.Matrix([2, 1, -1]).cross(sp.Matrix([1, 2, 1])) == sp.Matrix([3, -3, 3])
    # Advanced exercise 10.
    hd = sp.Rational(abs(-1 - 2 * 3 - 2 * 3 - 5), 3)
    ah2 = (5 + 1) ** 2 + 3**2 + 3**2
    assert hd == 6 and ah2 == 54
    assert sp.sqrt(ah2 - hd**2) == 3 * sp.sqrt(2)
    # Basic exercise 6.
    assert sp.Rational(abs(-6 - 5), 6) == sp.Rational(11, 6)
    assert sp.Rational(-4 + 10, 2) == 3
    # True/false 4.
    assert sp.Rational(4) / sp.sqrt(3) != 4


def test_u05_true_false_items_keep_the_shared_instruction():
    rows = _rows("candidate")
    shared = sorted(label for label, row in rows.items() if row["shared_true_false_instruction"])
    assert shared == sorted(f"5習題 觀念澄清{i}" for i in range(1, 5))


def test_u05_only_practice5_and_practice7_text_changes_and_formulas_stay_complete():
    baseline = _rows("baseline")
    candidate = _rows("candidate")
    changed = sorted(
        label for label, row in candidate.items()
        if row["problem_text_sha256"] != baseline[label]["problem_text_sha256"]
    )
    assert changed == ["隨堂練習5", "隨堂練習7"]
    for label, row in candidate.items():
        assert row["detailed_solution_sha256"] == baseline[label]["detailed_solution_sha256"], label
        assert not row["solution_private_use_symbols"] and not row["stem_private_use_symbols"]
        assert row["arrays_balanced"], label
    summary = _summary()["candidate"]
    assert summary["eq_fields"] == 8
    assert summary["mathtype_found"] == summary["mathtype_converted"] == 249
    assert summary["formula_failures"] == 0


def test_u05_anonymous_summary_excludes_raw_response_content():
    text = SUMMARY.read_text(encoding="utf-8")
    for forbidden in (
        "replacement_token", 'problem_text"', 'detailed_solution"',
        "uploads/", "C:/Users", "C:\\Users", "C:/Projects",
    ):
        assert forbidden not in text
    summary = _summary()
    assert summary["entrypoint"] == "POST /textbook_importer_v3"
    assert summary["formal_import_performed"] is False
    assert summary["gencode_v3_started"] is False
    assert summary["student_grading_verified"] is False
    baseline = summary["baseline"]
    assert baseline["review_gate"]["status"] == "BLOCKED"
    assert baseline["review_gate"]["rows"] == 31
    assert baseline["review_gate"]["reasons"] == {"required_figure_missing": 4}
    assert {item["label"] for item in baseline["blocked_staged_ids"]} == {
        "5習題 基礎題1", "5習題 進階題7", "5習題 進階題8", "5習題 進階題9",
    }
    assert baseline["review_gate"]["needs_review"] == []


def test_u05_isolated_replay_summary_is_ready_and_does_not_touch_formal_database():
    for run in ("baseline", "candidate"):
        report = _summary()[run]
        assert report["http_statuses"] == [200]
        assert report["task_state"] == "completed"
        assert report["isolated_db_scope_unchanged"] is True
        assert report["isolated_scope_count_before"] == report["isolated_scope_count_after"] == 0
        assert report["formal_db_accessed"] is False
        assert report["isolated_database_origin"] == "new empty SQLite database"
        assert report["dry_run"] is True
        assert report["staged_rolled_back"] is True
        assert report["parsed_questions"] == 31
        assert report["mathtype_converted"] == report["mathtype_found"] == 249
        assert report["formula_failures"] == 0
        assert report["eq_fields"] == 8
    report = _summary()["candidate"]
    gate = report["review_gate"]
    assert gate["status"] == "READY" and gate["rows"] == 31
    assert gate["blocked"] == [] and gate["needs_review"] == []
    assert gate["reasons"] == {}
    assert report["review_issues"] == []
    assert report["result_gate"]["status"] == "READY"
    assert report["result_gate"]["blocked"] == 0
    assert report["result_gate"]["needs_review"] == 0
    assert report["final_pdf_visual_status_counts"] == {"NO_VISUAL_REQUIRED": 27, "VISUAL_ATTACHED": 4}
    assert report["figure_question_count"] == 4
    assert report["asset_count"] == 4
    rows = report["rows"]
    assert all(row["correct_answer_status"] == "empty" for row in rows)
    assert {row["label"] for row in rows if row["detailed_solution_status"] == "populated"} == {
        f"例題{i}" for i in range(1, 9)
    }
    assert all(not row["source_description_needs_review"] for row in rows)
    for row in rows:
        assert row["response_contract"]["recorded_in_notes_only"] is True
        assert row["response_contract"]["student_grading_verified"] is False


@pytest.mark.parametrize("name,key", [
    ("configs/stage1_verified_visual_regions.json", "sources"),
    ("configs/general_high_source_skill_map.json", "maps"),
])
def test_u05_existing_review_entries_for_other_units_are_unchanged(name, key):
    try:
        original = subprocess.check_output(["git", "show", f"HEAD:{name}"], cwd=ROOT, stderr=subprocess.DEVNULL)
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("git history unavailable")
    old = json.loads(original)[key]
    new = json.loads((ROOT / name).read_text(encoding="utf-8"))[key]
    others = [item for item in new if item.get("chapter") != SCOPE["chapter"]]
    if any(item.get("chapter") == SCOPE["chapter"] for item in old):
        old = [item for item in old if item.get("chapter") != SCOPE["chapter"]]
    assert others == old
