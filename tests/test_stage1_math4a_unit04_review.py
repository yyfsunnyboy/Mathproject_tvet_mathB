"""Math4A unit 4 Stage 1 review stays bound to the exact Word/PDF pair, section and question labels."""
from collections import Counter
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest
import sympy as sp

from core import textbook_stage1_auto_review as review
from core.textbook_processor import find_general_high_source_skill_map
from core.textbook_stage1_gate import evaluate_row

ROOT = Path(__file__).resolve().parents[1]
SCOPE = {"curriculum": "general", "volume": "數學4A", "chapter": "單元4 三階行列式"}
SECTION = "4.三階行列式"
DOCX = "e64002d3b998d1fe3a2b60cd48d277eeac8695334181e0bac3381e350855ea33"
PDF = "71620adbe9e8fd80eba23db6b5cbdde3eff7d3fb174a92b3f63a4245a3b7a915"
SUMMARY = ROOT / "tests/fixtures/stage1_math4a_unit04_replay_summary.json"
MADRID_PHOTO = "8c9a5b2ef290d55b3acb61fec91febec8fbff0d7e830214d5d4a2d9d5a3ad817"
Q11_CUBE = "4dcaeecd0c95ae841d01472c51193e64bec3bf572b985628b3a607fa83164a57"
E9_FIGURE = "c0d40ee90d4eab138bf3a7b2bc76567a6893c2cdffc1093aec648f5898e74db5"

FIGURES = {
    "隨堂練習7": (14, [393, 104, 514, 191], "1efea741c5f34395e4ad7fd761912235909579e31c1d972f0777a476bd49975f"),
    "例題9": (16, [366, 131, 525, 302], E9_FIGURE),
    "隨堂練習9": (16, [366, 131, 525, 302], E9_FIGURE),
    "4習題 進階題11": (22, [421, 310, 529, 423], "36d5ae9d84f04ec76c632cafa400d1fa65c5e729ba5ba51f93405a437b53dc4b"),
}

VOLUME = {
    "例題1", "隨堂練習1", "4習題 觀念澄清1", "4習題 觀念澄清5", "4習題 基礎題1", "4習題 基礎題5",
    "4習題 基礎題6", "4習題 基礎題7", "4習題 進階題8", "4習題 進階題11", "4習題 進階題12",
}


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


def test_u04_review_is_pinned_to_both_source_hashes_scope_and_section(tmp_path, monkeypatch):
    source = _source()
    assert source["docx_sha256"] == DOCX and source["pdf_sha256"] == PDF
    assert source["require_docx_sha256"] is True
    assert source["require_exact_visual_stem"] is True
    assert source["section"] == SECTION
    pdf = tmp_path / "unit.pdf"
    pdf.write_bytes(b"different printing")
    assert review.verified_visual_regions(pdf, docx_sha256=DOCX, **SCOPE) is None
    monkeypatch.setattr(review, "_sha", lambda path: PDF)
    assert review.verified_visual_regions(pdf, docx_sha256=DOCX, **SCOPE) == source
    assert review.verified_visual_regions(pdf, docx_sha256="other-docx", **SCOPE) is None
    assert review.verified_visual_regions(pdf, docx_sha256=None, **SCOPE) is None
    assert review.verified_visual_regions(pdf, docx_sha256=DOCX, **{**SCOPE, "volume": "數學3A"}) is None
    assert review.verified_visual_regions(pdf, docx_sha256=DOCX, **{**SCOPE, "chapter": "單元3 空間向量的運算"}) is None
    entry = find_general_high_source_skill_map(*SCOPE.values())
    assert entry["section"] == SECTION
    summary = _summary()
    assert summary["scope"]["section"] == SECTION
    for run in ("baseline", "candidate"):
        assert summary[run]["sources"] == {"docx_sha256": DOCX, "pdf_sha256": PDF}
        assert {row["source_section"] for row in summary[run]["rows"]} == {SECTION}
        assert {row["source_chapter"] for row in summary[run]["rows"]} == {SCOPE["chapter"]}


def test_u04_question_count_is_35_with_17_chapter_end_items():
    labels = list(_source()["verified_stems"])
    assert len(labels) == 35
    assert sum(label.startswith("例題") for label in labels) == 9
    assert sum(label.startswith("隨堂練習") for label in labels) == 9
    chapter = [label for label in labels if label.startswith("4習題")]
    assert len(chapter) == 17
    assert sum("觀念澄清" in label for label in chapter) == 5
    assert sum("基礎題" in label for label in chapter) == 7
    assert sum("進階題" in label for label in chapter) == 5
    assert len(_summary()["candidate"]["rows"]) == 35


def test_u04_pages_follow_the_printed_source_order():
    pages = {label: spec["page"] for label, spec in _source()["verified_stems"].items()}
    assert [pages[f"例題{i}"] for i in range(1, 10)] == [2, 4, 7, 9, 10, 12, 13, 15, 16]
    assert [pages[f"隨堂練習{i}"] for i in range(1, 10)] == [3, 4, 7, 10, 11, 12, 14, 15, 17]
    assert all(pages[f"4習題 觀念澄清{i}"] == 18 for i in range(1, 6))
    assert pages["4習題 進階題9"] == 21
    assert [pages[f"4習題 進階題{i}"] for i in (10, 11, 12)] == [22, 22, 22]
    assert {row["label"]: row["pdf_page"] for row in _summary()["candidate"]["rows"]} == pages


def test_u04_reviewed_stems_are_pinned_to_imported_stem_hashes():
    baseline = _rows("baseline")
    for label, spec in _source()["verified_stems"].items():
        assert baseline[label]["problem_text_sha256"] == spec["stem_sha256"], label


def test_u04_figure_questions_use_reviewed_question_regions():
    source = _source()
    assert set(source["regions"]) == set(FIGURES)
    for label, (page, bbox, _) in FIGURES.items():
        spec = source["regions"][label][0]
        assert spec["page"] == page and spec["bbox"] == bbox
        x0, y0, x1, y1 = bbox
        assert 0 <= x0 < x1 <= 610 and 0 <= y0 < y1 <= 794
    # The example 9 crop starts to the right of the stem and choices, and ends above the worked solution.
    assert source["regions"]["例題9"][0]["bbox"][0] >= 366
    assert source["regions"]["例題9"][0]["bbox"][3] < 343
    # Practice 7 keeps its parallelepiped above figure 7, which explains coplanar vectors.
    assert source["regions"]["隨堂練習7"][0]["bbox"][3] < 300


def test_u04_candidate_assets_match_reviewed_regions_and_hashes():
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


def test_u04_baseline_example9_crop_included_the_question_box():
    asset = _rows("baseline")["例題9"]["assets"][0]
    assert asset["bbox"][0] < 100
    assert asset["sha256"] != E9_FIGURE


def test_u04_practice9_uses_example9_figure_and_not_the_madrid_photograph():
    rows = _rows("candidate")
    practice = rows["隨堂練習9"]
    assert [asset["sha256"] for asset in practice["assets"]] == [E9_FIGURE]
    assert practice["assets"] == rows["例題9"]["assets"]
    assert MADRID_PHOTO not in {asset["sha256"] for row in rows.values() for asset in row["assets"]}
    assert [p["sha256"] for p in practice["stem_pictures"]] == [MADRID_PHOTO]
    assert "Madrid photograph" in _source()["verified_stems"]["隨堂練習9"]["why"]


def test_u04_practice9_restates_example9_and_can_be_answered_independently():
    spec = _source()["verified_stems"]["隨堂練習9"]
    repair = spec["problem_text_repair"]
    assert spec["stem_repair_resolves_dependency"] is True
    assert spec["reviewed_linked_example"] == "例題9"
    assert "承例題" not in repair
    for fragment in (
        r"O\left ( { 0,\ 0,\ 0 } \right )",
        r"A\left ( { -1,\ 2,\ 2 } \right )",
        r"B\left ( { 2,\ 2,\ 8 } \right )",
        r"C\left ( { 5,\ 0,\ 0 } \right )",
        r"\overrightarrow{OA}",
        r"底面由 \(\overrightarrow{OB}\) 與 \(\overrightarrow{OC}\) 決定",
        "(1)求此建築物的底面積。",
        "(2)求此建築物的高。",
    ):
        assert fragment in repair
    assert "60" not in repair and "64" not in repair
    assert "單選" not in repair and r"\o\ac" not in repair
    baseline = _rows("baseline")["隨堂練習9"]
    candidate = _rows("candidate")["隨堂練習9"]
    assert baseline["continues_example_text"] is True
    assert candidate["continues_example_text"] is False
    assert candidate["dependency_resolved_by_reviewed_stem_repair"] is True
    assert candidate["problem_text_sha256"] == hashlib.sha256(repair.encode("utf-8")).hexdigest()
    assert candidate["detailed_solution_status"] == "empty"


def test_u04_practice9_answers_use_the_base_spanned_by_ob_and_oc():
    ob = sp.Matrix([2, 2, 8])
    oc = sp.Matrix([5, 0, 0])
    oa = sp.Matrix([-1, 2, 2])
    base = ob.cross(oc).norm()
    volume = abs(oa.dot(ob.cross(oc)))
    assert sp.simplify(base - 10 * sp.sqrt(17)) == 0
    assert volume == 60
    assert sp.simplify(volume / base - 6 / sp.sqrt(17)) == 0
    contract = _contract("隨堂練習9")
    assert contract["reviewed_answer"] == "(1) 10√17；(2) 6/√17"
    assert "60" not in json.dumps(contract, ensure_ascii=False)
    assert "64" not in json.dumps(contract, ensure_ascii=False)


def test_u04_advanced_exercise10_drops_the_cube_of_exercise11():
    spec = _source()["verified_stems"]["4習題 進階題10"]
    assert spec["misattributed_pictures"] == [Q11_CUBE]
    assert "4習題 進階題10" not in _source()["regions"]
    baseline = _rows("baseline")["4習題 進階題10"]
    assert [p["sha256"] for p in baseline["stem_pictures"] if p["expected"]] == [Q11_CUBE]
    candidate = _rows("candidate")["4習題 進階題10"]
    assert candidate["assets"] == []
    assert candidate["pdf_visual_status"] == "NO_VISUAL_REQUIRED"
    assert all(p["expected"] is False for p in candidate["stem_pictures"])
    assert candidate["stem_array_count"] == 1


def test_u04_missing_figure_gate_still_blocks_an_unreviewed_missing_figure():
    row = _row(
        "隨堂練習7",
        "右圖是一個體積為 24 的平行六面體。",
        {"pdf_visual_status": "VISUAL_REQUIRED_MISSING", "visual_required_missing": True},
    )
    assert "required_figure_missing" in evaluate_row(row)["blockers"]
    picture = _row(
        "4習題 進階題10",
        "若三角形的三邊長滿足行列式為零。",
        {
            "pdf_visual_status": "NO_VISUAL_REQUIRED",
            "source_evidence": {"pictures": [{"location": "stem", "sha256": "a" * 64, "expected": True}]},
        },
    )
    assert "required_figure_missing" in evaluate_row(picture)["blockers"]


def test_u04_text_review_requires_exact_stem_and_source_pair():
    source = _source()
    label = "4習題 進階題10"
    notes = {
        "pdf_visual_status": "VISUAL_REQUIRED_MISSING",
        "source_evidence": {"pictures": [{"location": "stem", "sha256": Q11_CUBE, "expected": True}]},
    }
    assert review.apply_verified_text_review(
        _row(label, "changed stem"), dict(notes), source, docx_hash=DOCX, pdf_hash=PDF, page_count=22
    ) is None
    assert review.apply_verified_text_review(
        _row(label, "changed stem"), dict(notes), source, docx_hash="other", pdf_hash=PDF, page_count=22
    ) is None
    assert review.apply_verified_text_review(
        _row("隨堂練習9", "承例題9。"), dict(notes), source, docx_hash=DOCX, pdf_hash="other", page_count=22
    ) is None


def test_u04_skill_map_uses_the_two_formal_teacher_skills():
    entry = find_general_high_source_skill_map(*SCOPE.values())
    assert entry["id"] == "general_math4a_u04_third_order_determinant_exact_20261221"
    assert entry["exact_source"] == {
        "publisher": "longteng", "count": 35, "docx_sha256": DOCX, "pdf_sha256": PDF,
    }
    titles = entry["titles"]
    assert set(titles) == set(_source()["verified_stems"])
    assert Counter(titles.values()) == {"gh_VolumeOfParallelepiped": 11, "gh_ThirdOrderDeterminant": 24}
    assert {label for label, skill in titles.items() if skill == "gh_VolumeOfParallelepiped"} == VOLUME
    assert titles["例題1"] == titles["隨堂練習1"] == "gh_VolumeOfParallelepiped"
    for i in range(2, 10):
        assert titles[f"例題{i}"] == titles[f"隨堂練習{i}"] == "gh_ThirdOrderDeterminant"
    assert entry["secondary_skills"] == {"4習題 基礎題7": ["gh_ThirdOrderDeterminant"]}
    assert entry["linked_examples"] == {f"隨堂練習{i}": f"例題{i}" for i in range(1, 10)}
    rows = _rows("candidate")
    assert {label: row["skill_id"] for label, row in rows.items()} == titles
    assert rows["4習題 基礎題7"]["secondary_skill_ids"] == ["gh_ThirdOrderDeterminant"]
    links = {label: row["linked_example"] for label, row in rows.items() if row["linked_example"]}
    assert links == entry["linked_examples"]
    skill_map = _summary()["candidate"]["skill_map"]
    assert skill_map["applied"] is True
    assert skill_map["changed"] == skill_map["unmapped"] == skill_map["missing"] == []


def test_u04_contracts_separate_signed_triple_product_volume_and_coplanarity():
    stems = _source()["verified_stems"]
    concepts = set()
    for spec in stems.values():
        contract = spec["response_contract"]
        if contract.get("concept"):
            concepts.add(contract["concept"])
        for part in contract.get("parts") or []:
            if part.get("concept"):
                concepts.add(part["concept"])
    assert {"signed_scalar_triple_product", "nonnegative_volume", "coplanar_zero_determinant",
            "determinant_evaluation"} <= concepts
    q1 = _contract("4習題 基礎題1")["parts"]
    assert [part["concept"] for part in q1] == [
        "signed_scalar_triple_product", "signed_scalar_triple_product", "nonnegative_volume",
    ]
    assert [part["reviewed_answer"] for part in q1] == ["(-4, -9, 10)", "-14", "14"]
    assert _contract("4習題 進階題11")["concept"] == "signed_scalar_triple_product"
    assert _contract("4習題 進階題11")["reviewed_answer"] == "+8"
    assert _contract("例題8")["concept"] == _contract("隨堂練習8")["concept"] == "coplanar_zero_determinant"
    q7 = _contract("4習題 基礎題7")["parts"]
    assert q7[0]["concept"] == "nonnegative_volume" and q7[0]["answer_cardinality"] == "unordered_solution_set"
    assert q7[1]["concept"] == "coplanar_zero_determinant" and q7[1]["reviewed_answer"] == "a = -2"
    for label, signed in (("例題1", "-3"), ("例題6", "-14"), ("4習題 進階題8", "-4")):
        assert _contract(label)["concept"] == "nonnegative_volume"
        assert _contract(label)["signed_value"] == signed


def test_u04_advanced_exercise11_signed_value_is_positive_eight():
    # Right-handed axes: x toward the viewer, y to the right, z upward.
    # In the figure A is the back lower-left vertex, B the front lower-left vertex,
    # D the back lower-right vertex, C the front lower-right vertex and E is above A.
    a = sp.Matrix([0, 0, 0])
    b = sp.Matrix([2, 0, 0])
    d = sp.Matrix([0, 2, 0])
    c = sp.Matrix([2, 2, 0])
    e = sp.Matrix([0, 0, 2])
    ab, ad, ce = b - a, d - a, e - c
    assert ab.cross(ad) == sp.Matrix([0, 0, 4])
    assert ab.cross(ad).dot(ce) == 8


def test_u04_advanced_exercise12_keeps_the_radical_and_maximum_24():
    row = _rows("candidate")["4習題 進階題12"]
    assert row["stem_contains_sqrt"] is True
    a = sp.Matrix([1, 2, 3])
    b = sp.Matrix([3, 2, 1])
    cross = a.cross(b)
    assert cross == sp.Matrix([-4, 8, -4])
    assert sp.simplify(cross.norm() * sp.sqrt(6) - 24) == 0
    c = sp.Matrix([-1, 2, -1])
    assert c.norm() == sp.sqrt(6)
    assert sp.Matrix([[1, 2, 3], [3, 2, 1], [-1, 2, -1]]).det() == 24
    assert _contract("4習題 進階題12")["reviewed_answer"] == "24，於 c = (-1, 2, -1) 達到"
    assert "|c| = √6" in _source()["verified_stems"]["4習題 進階題12"]["why"]


def test_u04_reviewed_answers_follow_the_independent_audit():
    answers = {label: spec["response_contract"]["reviewed_answer"] for label, spec in _source()["verified_stems"].items()}
    expected = {
        "例題1": "3",
        "隨堂練習1": "k = -4 或 k = 0",
        "例題2": "(1) -48；(2) 24",
        "隨堂練習2": "(1) -3；(2) 46",
        "例題3": "(1) 0；(2) 1",
        "隨堂練習3": "(1) 2100；(2) 0",
        "例題4": "(1) 69；(2) -190",
        "隨堂練習4": "(1) k = -4；(2) 4",
        "例題5": "x = -5, 2, 3",
        "隨堂練習5": "x = -3 或 x = 5",
        "例題6": "14",
        "隨堂練習6": "k = 0 或 k = 2",
        "例題7": "8",
        "隨堂練習7": "6",
        "例題8": "a = -2",
        "隨堂練習8": "a = -1",
        "例題9": "(1) 選③，體積 60；(2) 36+20√2，四捨五入到整數位為 64",
        "4習題 基礎題2": "(1) 9；(2) 0；(3) -180；(4) 60",
        "4習題 基礎題4": "x = -1 或 x = 1",
        "4習題 基礎題5": "2",
        "4習題 基礎題7": "(1) a = -5 或 a = 1；(2) a = -2",
        "4習題 進階題8": "4",
        "4習題 進階題9": "45",
        "4習題 進階題10": "至少有兩邊相等的三角形（含正三角形）",
    }
    for label, answer in expected.items():
        assert answers[label] == answer, label
    assert [answers[f"4習題 觀念澄清{i}"] for i in range(1, 6)] == ["○", "×", "○", "×", "○"]
    for label in ("隨堂練習1", "例題5", "隨堂練習5", "隨堂練習6", "4習題 基礎題4"):
        contract = _contract(label)
        assert contract["answer_cardinality"] == "unordered_solution_set"
        assert contract["order_matters"] is False
    for label, answer, count in (
        ("4習題 基礎題3", "(1)、(2)、(4)、(5)", 5),
        ("4習題 基礎題6", "(1)、(3)、(4)", 4),
    ):
        contract = _contract(label)
        assert contract["mode"] == "multiple_choice" and contract["selection"] == "multiple"
        assert contract["reviewed_answer"] == answer
        assert len(contract["choices"]) == count
    choice = _contract("例題9")["parts"][0]
    assert choice["mode"] == "single_choice"
    assert choice["choices"] == {"①": "20", "②": "40", "③": "60", "④": "80"}
    assert _contract("4習題 進階題10")["mode"] == "classification"
    candidate = _rows("candidate")
    for label, spec in _source()["verified_stems"].items():
        assert candidate[label]["response_contract"]["reviewed_answer"] == spec["response_contract"]["reviewed_answer"]


def test_u04_true_false_items_keep_the_shared_instruction():
    rows = _rows("candidate")
    shared = sorted(label for label, row in rows.items() if row["shared_true_false_instruction"])
    assert shared == sorted(f"4習題 觀念澄清{i}" for i in range(1, 6))
    assert all(not row["continues_example_text"] for row in rows.values())


def test_u04_only_practice9_text_changes_and_formulas_stay_complete():
    baseline = _rows("baseline")
    candidate = _rows("candidate")
    changed = [
        label for label, row in candidate.items()
        if row["problem_text_sha256"] != baseline[label]["problem_text_sha256"]
    ]
    assert changed == ["隨堂練習9"]
    for label, row in candidate.items():
        assert row["detailed_solution_sha256"] == baseline[label]["detailed_solution_sha256"], label
        assert not row["solution_private_use_symbols"] and not row["stem_private_use_symbols"]
        assert row["arrays_balanced"], label
    # Four choice labels in the stem and the chosen label ③ in the worked solution.
    assert candidate["例題9"]["eq_overlay_count"] == 5
    summary = _summary()["candidate"]
    assert summary["eq_fields"] == 14
    assert summary["mathtype_found"] == summary["mathtype_converted"] == 197
    assert summary["formula_failures"] == 0
    assert sum(row["stem_array_count"] for row in candidate.values()) == 38
    assert sum(row["solution_array_count"] for row in candidate.values()) == 37
    assert candidate["4習題 基礎題3"]["stem_array_count"] == 6
    assert candidate["4習題 進階題9"]["stem_array_count"] == 2
    assert candidate["隨堂練習3"]["stem_array_count"] == 3


def test_u04_anonymous_summary_excludes_raw_response_content():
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
    assert baseline["review_gate"]["rows"] == 35
    assert baseline["review_gate"]["reasons"] == {"required_figure_missing": 4, "stem_not_verified_against_pdf": 1}
    assert {(item["id"], item["label"]) for item in baseline["blocked_staged_ids"]} == {
        (2101852, "4習題 進階題11"),
        (2101867, "隨堂練習7"),
        (2101869, "隨堂練習9"),
        (2101877, "4習題 進階題10"),
    }
    assert baseline["review_issues"] == [{"id": 2101876, "reason": "stem_not_verified_against_pdf"}]
    assert baseline["review_gate"]["needs_review"] == []


def test_u04_isolated_replay_summary_is_ready_and_read_only():
    for run in ("baseline", "candidate"):
        report = _summary()[run]
        assert report["http_statuses"] == [409, 200]
        assert report["http_errors"] == ["general_replacement_confirmation_required"]
        assert report["task_state"] == "completed"
        assert report["isolated_db_scope_unchanged"] is True
        assert report["isolated_scope_count_before"] == report["isolated_scope_count_after"] == 28
        assert report["formal_db_unchanged"] is True
        assert report["dry_run"] is True
        assert report["staged_rolled_back"] is True
        assert report["parsed_questions"] == 35
        assert report["mathtype_converted"] == report["mathtype_found"] == 197
        assert report["formula_failures"] == 0
        assert report["eq_fields"] == 14
    report = _summary()["candidate"]
    gate = report["review_gate"]
    assert gate["status"] == "READY" and gate["rows"] == 35
    assert gate["blocked"] == [] and gate["needs_review"] == []
    assert gate["reasons"] == {}
    assert report["review_issues"] == []
    assert report["result_gate"]["status"] == "READY"
    assert report["result_gate"]["blocked"] == 0
    assert report["result_gate"]["needs_review"] == 0
    assert report["final_pdf_visual_status_counts"] == {"NO_VISUAL_REQUIRED": 31, "VISUAL_ATTACHED": 4}
    assert report["figure_question_count"] == 4
    assert report["asset_count"] == 4
    rows = report["rows"]
    assert all(row["correct_answer_status"] == "empty" for row in rows)
    assert {row["label"] for row in rows if row["detailed_solution_status"] == "populated"} == {
        f"例題{i}" for i in range(1, 10)
    }
    for row in rows:
        assert row["response_contract"]["recorded_in_notes_only"] is True
        assert row["response_contract"]["student_grading_verified"] is False


@pytest.mark.parametrize("label", ["隨堂練習7", "隨堂練習9", "4習題 進階題10", "4習題 進階題11"])
def test_u04_baseline_figure_blockers_are_resolved(label):
    assert _rows("baseline")[label]["pdf_visual_status"] == "VISUAL_REQUIRED_MISSING"
    assert _rows("candidate")[label]["pdf_visual_status"] != "VISUAL_REQUIRED_MISSING"
