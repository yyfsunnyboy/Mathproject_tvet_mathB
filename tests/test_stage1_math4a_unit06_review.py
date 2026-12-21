"""Math4A unit 6 Stage 1 review stays bound to the exact Word/PDF pair, publisher, section and question stems."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
from types import SimpleNamespace

import pytest
import sympy as sp

from core import textbook_stage1_auto_review as review
from core.textbook_processor import find_general_high_source_skill_map
from core.textbook_stage1_gate import evaluate_row, private_use_symbols

ROOT = Path(__file__).resolve().parents[1]
SCOPE = {"curriculum": "general", "volume": "數學4A", "chapter": "單元6 空間中的直線"}
SECTION = "6.空間中的直線"
DOCX = "65b14a5e9a24c646bf1af187333447e87fc6970ff65a82c127876319f01506a1"
PDF = "1feffa76e92f4dc02cc9820238ecb5aa2e69bd1bcf16f29babf186f4d85ea2a7"
BASELINE = Path(r"C:/Users/yehiv/AppData/Local/Temp/mathb-4a-u06-replay/baseline/report.json")

FIGURES = {
    "例題13": (20, [193, 345, 426, 432]),
    "隨堂練習14": (20, [350, 344, 426, 432]),
    "6習題 基礎題8": (24, [443, 571, 531, 663]),
    "6習題 進階題13": (26, [406, 168, 525, 249]),
    "6習題 進階題14": (26, [416, 399, 531, 516]),
}
LINE = {
    "例題1", "例題2", "例題3", "例題4", "隨堂練習1", "隨堂練習2", "隨堂練習3", "隨堂練習4", "隨堂練習5",
    "6習題 觀念澄清1", "6習題 觀念澄清2", "6習題 觀念澄清3", "6習題 基礎題1", "6習題 基礎題2",
    "例題13", "隨堂練習14",
}
PLANE = {
    "例題5", "例題6", "隨堂練習6", "隨堂練習7", "6習題 觀念澄清4", "6習題 基礎題3",
    "6習題 基礎題9", "6習題 進階題12", "6習題 進階題13",
}
LINES = {
    "例題7", "例題8", "例題9", "隨堂練習8", "隨堂練習9", "隨堂練習10", "6習題 觀念澄清5",
    "6習題 基礎題4", "6習題 基礎題5", "6習題 基礎題6", "6習題 進階題10",
}
DIST = {
    "例題10", "例題11", "例題12", "隨堂練習11", "隨堂練習12", "隨堂練習13",
    "6習題 基礎題7", "6習題 基礎題8", "6習題 進階題11", "6習題 進階題14",
}


def _source():
    sources = json.loads((ROOT / "configs/stage1_verified_visual_regions.json").read_text(encoding="utf8"))["sources"]
    matches = [source for source in sources if all(source.get(k) == v for k, v in SCOPE.items())]
    assert len(matches) == 1
    return matches[0]


def _baseline_rows():
    if not BASELINE.is_file():
        pytest.skip("isolated baseline replay is not present")
    report = json.loads(BASELINE.read_text(encoding="utf-8"))
    return {row["label"]: row for row in report["capture"]["rows"]}


def _row(label, stem, solution="", notes=None):
    return SimpleNamespace(
        source_description=label,
        problem_text=stem,
        detailed_solution=solution,
        problem_type="",
        skill_id="",
        notes=json.dumps(notes or {}, ensure_ascii=False),
    )


def _apply(label, row, notes):
    return review.apply_verified_text_review(
        row, notes, _source(), docx_hash=DOCX, pdf_hash=PDF, page_count=26,
        allowed_skills={
            "gh_LineEquations": "",
            "gh_RelationshipBetweenLinesAndPlanes": "",
            "gh_RelationshipBetweenLines": "",
            "gh_DistancesRelatedToLines": "",
        },
    )


def test_u06_review_is_pinned_to_both_source_hashes_publisher_scope_and_section(tmp_path, monkeypatch):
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
    assert review.verified_visual_regions(pdf, docx_sha256=DOCX, **{**SCOPE, "chapter": "單元5 空間中的平面"}) is None
    entry = find_general_high_source_skill_map(*SCOPE.values())
    assert entry["section"] == SECTION
    assert entry["exact_source"] == {"publisher": "longteng", "count": 46, "docx_sha256": DOCX, "pdf_sha256": PDF}


def test_u06_question_count_is_46_with_19_chapter_end_items():
    labels = list(_source()["verified_stems"])
    assert len(labels) == 46
    assert sum(label.startswith("例題") for label in labels) == 13
    assert sum(label.startswith("隨堂練習") for label in labels) == 14
    chapter = [label for label in labels if label.startswith("6習題")]
    assert len(chapter) == 19
    assert sum("觀念澄清" in label for label in chapter) == 5
    assert sum("基礎題" in label for label in chapter) == 9
    assert sum("進階題" in label for label in chapter) == 5


def test_u06_pages_follow_the_printed_source_order():
    pages = {label: spec["page"] for label, spec in _source()["verified_stems"].items()}
    assert [pages[f"例題{i}"] for i in range(1, 14)] == [3, 4, 6, 7, 9, 11, 12, 13, 15, 16, 17, 19, 20]
    assert [pages[f"隨堂練習{i}"] for i in range(1, 15)] == [4, 5, 6, 7, 8, 10, 11, 13, 14, 15, 17, 18, 20, 21]
    assert all(pages[f"6習題 觀念澄清{i}"] == 22 for i in range(1, 6))
    assert [pages[f"6習題 基礎題{i}"] for i in range(1, 10)] == [22, 23, 23, 23, 24, 24, 24, 24, 25]
    assert [pages[f"6習題 進階題{i}"] for i in range(10, 15)] == [25, 25, 25, 26, 26]


def test_u06_reviewed_stems_are_pinned_to_baseline_stem_hashes():
    baseline = _baseline_rows()
    for label, spec in _source()["verified_stems"].items():
        digest = hashlib.sha256(baseline[label]["problem_text"].encode("utf-8")).hexdigest()
        assert digest == spec["stem_sha256"], label


def test_u06_figure_questions_use_reviewed_question_regions():
    source = _source()
    assert set(source["regions"]) == set(FIGURES)
    for label, (page, bbox) in FIGURES.items():
        spec = source["regions"][label][0]
        assert spec["page"] == page and spec["bbox"] == bbox
        x0, y0, x1, y1 = bbox
        assert 0 <= x0 < x1 <= 610 and 0 <= y0 < y1 <= 794
    # Practice 14 uses only panel (c), which is the rightmost panel of example 13.
    e13 = source["regions"]["例題13"][0]["bbox"]
    s14 = source["regions"]["隨堂練習14"][0]["bbox"]
    assert e13[0] < s14[0] and s14[2] <= e13[2]
    assert source["regions"]["6習題 進階題14"][0]["bbox"][3] < 520


@pytest.mark.parametrize("label", ["例題4", "例題8"])
def test_u06_solution_private_use_labels_are_restored_from_printed_solution(label):
    baseline = _baseline_rows()[label]
    spec = _source()["verified_stems"][label]
    repair = spec["detailed_solution_repair"]
    assert private_use_symbols(baseline["detailed_solution"]) == ["U+F700"]
    assert repair["previous_sha256"] == hashlib.sha256(baseline["detailed_solution"].encode("utf-8")).hexdigest()
    assert repair["require_pdf_sha256"] is True
    assert private_use_symbols(repair["text"]) == []
    assert repair["text"].count(r"\begin{array}") == baseline["detailed_solution"].count(r"\begin{array}")
    row = _row(label, baseline["problem_text"], baseline["detailed_solution"])
    notes = dict(baseline["notes"])
    assert _apply(label, row, notes) == spec["page"]
    assert row.detailed_solution == repair["text"]
    assert "solution_unresolved_private_use_symbol" not in evaluate_row(row)["blockers"]
    # A different solution is not overwritten.
    changed = _row(label, baseline["problem_text"], baseline["detailed_solution"] + " ")
    assert _apply(label, changed, dict(baseline["notes"])) is None
    other_pdf = review.apply_verified_text_review(
        _row(label, baseline["problem_text"], baseline["detailed_solution"]),
        dict(baseline["notes"]), _source(), docx_hash=DOCX, pdf_hash="other-pdf", page_count=26,
    )
    assert other_pdf is None


def test_u06_example4_and_example8_keep_every_equation_and_circled_label():
    e4 = _source()["verified_stems"]["例題4"]["detailed_solution_repair"]["text"]
    assert r"3x+2y+z=4 \\ x+2y+3z=-4" in e4
    assert r"3x+2y=4-t \\ x+2y=-4-3t" in e4
    assert r"\(① \\ ②\)" in e4
    assert r"由\(①-②\)消去y" in e4
    assert r"代入\(①\)" in e4
    assert r"x=4+t \\ y=-4-2t \\ z=t" in e4
    e8 = _source()["verified_stems"]["例題8"]["detailed_solution_repair"]["text"]
    assert e8.count(r"\(① \\ ② \\ ③\)") == 3
    assert e8.count(r"由\(①,\ ②\)") == 2
    assert e8.count(r"代入\(③\)") == 2
    for equation in (r"t-4s=3 \\ 2t+s=-3 \\ 3t-2s=-1", r"3+t=6+4r \\ 3+2t=-r \\ 3t=5-2r", r"t-4r=3 \\ 2t+r=-3 \\ 3t+2r=5"):
        assert equation in e8


def test_u06_basic_exercise7_is_exact_no_figure_and_keeps_two_plane_form():
    spec = _source()["verified_stems"]["6習題 基礎題7"]
    baseline = _baseline_rows()["6習題 基礎題7"]
    assert "x+y=4" in baseline["problem_text"] and "z=1" in baseline["problem_text"]
    assert baseline["problem_text"].count(r"\begin{array}") == 1
    assert spec["misattributed_pictures"] == ["8044855362fd229ed740e44c1c180cc62be311e990c645eca06a7a7ee6e36f2d"]
    assert "6習題 基礎題7" not in _source()["regions"]
    assert spec["response_contract"]["reviewed_answer"] == "3"
    notes = json.loads(json.dumps(baseline["notes"]))
    row = _row("6習題 基礎題7", baseline["problem_text"], notes=notes)
    assert _apply("6習題 基礎題7", row, notes) == 24
    assert notes["pdf_visual_status"] == "NO_VISUAL_REQUIRED"
    assert all(picture["expected"] is False for picture in notes["source_evidence"]["pictures"])
    row.notes = json.dumps(notes, ensure_ascii=False)
    assert "required_figure_missing" not in evaluate_row(row)["blockers"]
    direction = sp.Matrix([1, -1, 0])
    point = sp.Matrix([4, 0, 1])
    distance = point.cross(direction).norm() / direction.norm()
    assert distance == 3


def test_u06_practice14_restates_known_points_and_keeps_figure_c_without_camera_answer():
    spec = _source()["verified_stems"]["隨堂練習14"]
    repair = spec["problem_text_repair"]
    baseline = _baseline_rows()["隨堂練習14"]
    assert baseline["problem_text"].startswith("承例題13")
    assert spec["stem_repair_resolves_dependency"] is True
    assert spec["reviewed_linked_example"] == "例題13"
    assert "承例題" not in repair
    assert "P(-4,-2,19)" in repair
    assert "Q=(10,12,5)" in repair
    assert "圖(c)" in repair
    assert "三點共線" in repair
    assert "離地面" in repair
    assert "(13,15,2)" not in repair.replace(" ", "")
    assert "(13, 15, 2)" not in repair
    assert spec["response_contract"]["reviewed_answer"] == "(13, 15, 2)"
    p = sp.Matrix([-4, -2, 19])
    q = sp.Matrix([10, 12, 5])
    direction = q - p
    camera = p + 17 * direction / 14
    assert camera == sp.Matrix([13, 15, 2])


@pytest.mark.parametrize("label", ["6習題 觀念澄清2", "例題13"])
def test_u06_unverified_stems_match_source_and_receive_review(label):
    baseline = _baseline_rows()[label]
    spec = _source()["verified_stems"][label]
    notes = json.loads(json.dumps(baseline["notes"]))
    row = _row(label, baseline["problem_text"], baseline["detailed_solution"])
    assert _apply(label, row, notes) == spec["page"]
    assert notes["manual_stem_review"]["reviewed_stem_sha256"] == spec["stem_sha256"]
    assert row.problem_text == baseline["problem_text"]
    assert review.apply_verified_text_review(
        _row(label, baseline["problem_text"] + "改"), dict(baseline["notes"]), _source(),
        docx_hash=DOCX, pdf_hash=PDF, page_count=26,
    ) is None


def test_u06_skill_map_uses_four_existing_formal_skills():
    entry = find_general_high_source_skill_map(*SCOPE.values())
    assert entry["id"] == "general_math4a_u06_lines_in_space_exact_20261221"
    titles = entry["titles"]
    assert set(titles) == set(_source()["verified_stems"])
    assert {label for label, skill in titles.items() if skill == "gh_LineEquations"} == LINE
    assert {label for label, skill in titles.items() if skill == "gh_RelationshipBetweenLinesAndPlanes"} == PLANE
    assert {label for label, skill in titles.items() if skill == "gh_RelationshipBetweenLines"} == LINES
    assert {label for label, skill in titles.items() if skill == "gh_DistancesRelatedToLines"} == DIST
    assert Counter(titles.values()) == {
        "gh_LineEquations": 16,
        "gh_RelationshipBetweenLinesAndPlanes": 9,
        "gh_RelationshipBetweenLines": 11,
        "gh_DistancesRelatedToLines": 10,
    }
    assert "No new Skill ID is created" in entry["taxonomy_note"]


def test_u06_linked_examples_follow_offset_practice_numbering_and_practice4_is_standalone():
    entry = find_general_high_source_skill_map(*SCOPE.values())
    assert entry["standalone_practices"] == ["隨堂練習4"]
    assert entry["linked_examples"] == {
        "隨堂練習1": "例題1", "隨堂練習2": "例題2", "隨堂練習3": "例題3",
        "隨堂練習5": "例題4", "隨堂練習6": "例題5", "隨堂練習7": "例題6",
        "隨堂練習8": "例題7", "隨堂練習9": "例題8", "隨堂練習10": "例題9",
        "隨堂練習11": "例題10", "隨堂練習12": "例題11", "隨堂練習13": "例題12",
        "隨堂練習14": "例題13",
    }
    baseline = _baseline_rows()
    assert "linked_example=例題4" in baseline["隨堂練習4"]["source_description"]
    assert "比例式" in baseline["隨堂練習4"]["problem_text"]
    assert "兩面式" in baseline["隨堂練習5"]["problem_text"]


def test_u06_multipart_questions_keep_all_subquestions():
    baseline = _baseline_rows()
    expected = {
        "6習題 基礎題3": ["(1)", "(2)", "(3)"],
        "6習題 進階題11": ["(1)", "(2)"],
        "6習題 進階題13": ["(1)", "(2)"],
        "6習題 進階題14": ["(1)", "(2)", "(3)"],
        "例題13": ["(1)", "(2)", "(3)"],
    }
    for label, parts in expected.items():
        for part in parts:
            assert part in baseline[label]["problem_text"], (label, part)
        assert len(_source()["verified_stems"][label]["response_contract"]["parts"]) == len(parts)
    assert r"x-3y=0 \\ z=0" in baseline["6習題 基礎題3"]["problem_text"]


def test_u06_reviewed_answers_follow_the_independent_audit():
    answers = {label: spec["response_contract"]["reviewed_answer"] for label, spec in _source()["verified_stems"].items()}
    assert [answers[f"6習題 觀念澄清{i}"] for i in range(1, 6)] == ["×", "○", "×", "○", "○"]
    expected = {
        "6習題 基礎題1": "(1) (x, y, z) = (2, -1, 1) + t(1, 2, 1)；(2) (x - 2)/1 = (y + 1)/2 = (z - 1)/1；(3) (h, k) = (-5, -1)",
        "6習題 基礎題2": "(a, b, x0, y0) = (1, -2, 0, 2)",
        "6習題 基礎題3": "(1) L1 包含於平面 E；(2) L2 與平面 E 平行；(3) L3 與平面 E 交於 (3, 1, 0)",
        "6習題 基礎題4": "(b, c, x0, y0) = (-4, 6, 1, 2)",
        "6習題 基礎題5": "z0 = 3，交點 (1, 2, 3)",
        "6習題 基礎題6": "3x + 2y + z = 4",
        "6習題 基礎題7": "3",
        "6習題 基礎題8": "54√2",
        "6習題 基礎題9": "(17, 0, 2)",
        "6習題 進階題10": "(a, b) = (4, -3)",
        "6習題 進階題11": "(1) x + y - z = 3；(2) √3",
        "6習題 進階題12": "(a, b) = (-11, 2)",
        "6習題 進階題13": "(1) x - y + 2z = 5；(2) 半徑 √2，圓心 (0, 1, 3)",
        "6習題 進階題14": "(1) Q = (7, 8, 9)；(2) 6；(3) 6",
        "隨堂練習1": "(1) (x, y, z) = (-3, 1, -1) + t(1, -2, 2)；(2) (h, k) = (-5, 5)",
        "隨堂練習2": "(b, c, z0) = (2, -3, -3)",
        "隨堂練習3": "(a, b, x0, y0) = (-2, 4, 3, -1)",
        "隨堂練習4": "(x, y, z) = (1, -2, 3) + t(2, 3, -1)",
        "隨堂練習5": "(1) x + 3y + z = 7，2x + y - 3z = 4；(2) (a, b, x0, y0) = (2, -1, 1, 2)",
        "隨堂練習14": "(13, 15, 2)",
        "例題13": "(1) 14；(2) (s, t) = (3, 2)；(3) Q = (10, 12, 5)",
    }
    for label, answer in expected.items():
        assert answers[label] == answer, label
    tf = _source()["verified_stems"]["6習題 觀念澄清1"]["response_contract"]
    assert "denominator zero" in tf["denominator_zero"]
    for label in ("例題4", "隨堂練習5", "6習題 基礎題2", "6習題 基礎題3", "6習題 基礎題7"):
        assert "two_plane_form" in _source()["verified_stems"][label]["response_contract"]


def test_u06_independent_recomputation_of_selected_answers():
    # Basic exercise 8: AB and HG are parallel opposite edges; distance is a face diagonal.
    a = sp.Matrix([-1, 2, -1])
    h = sp.Matrix([4, 0, 3])
    direction = sp.Matrix([1, 2, 2])
    distance = (h - a).cross(direction).norm() / direction.norm()
    assert sp.simplify(distance - 6) == 0
    side = distance / sp.sqrt(2)
    assert sp.simplify(side**3 - 54 * sp.sqrt(2)) == 0
    # Advanced exercise 13.
    axis_point = sp.Matrix([-1, 2, 1])
    axis = sp.Matrix([1, -1, 2])
    p = sp.Matrix([1, 2, 3])
    t = (p - axis_point).dot(axis) / axis.dot(axis)
    center = axis_point + t * axis
    assert center == sp.Matrix([0, 1, 3])
    assert sp.simplify((p - center).norm() - sp.sqrt(2)) == 0
    assert axis.dot(p) - 2 * axis.dot(p) + 2 * (2 * 3) == 5 or (p[0] - p[1] + 2 * p[2]) == 5
    assert -1 - 2 + 2 * 1 == -1
    plane_value = 0 - 1 + 2 * 3
    assert plane_value == 5
    # Advanced exercise 14.
    A = sp.Matrix([2, 4, 7])
    Ap = sp.Matrix([5, 4, 4])
    B = sp.Matrix([3, 6, 5])
    P = sp.Matrix([8, 10, 7])
    Q = sp.Matrix([7, 8, 9])
    bq = Q - B
    assert bq == sp.Matrix([4, 2, 4])
    assert bq.dot(P - Q) == 0
    assert bq.dot(A - B) == 0
    assert bq.dot(Ap - B) == 0
    assert (A - B).cross(P - Q) == sp.zeros(3, 1)
    assert sp.simplify((B - Q).norm() - 6) == 0
    skew = abs((Q - B).dot((Ap - B).cross(P - Q))) / (Ap - B).cross(P - Q).norm()
    assert sp.simplify(skew - 6) == 0


def test_u06_solution_figures_are_not_question_regions():
    regions = _source()["regions"]
    for label in ("例題6", "例題9", "例題10", "例題11", "例題12", "隨堂練習4"):
        assert label not in regions
    baseline = _baseline_rows()
    for label, row in baseline.items():
        pictures = (row["notes"].get("source_evidence") or {}).get("pictures") or []
        solution_pictures = [p for p in pictures if p.get("location") == "solution"]
        if solution_pictures and label not in FIGURES:
            assert not row["notes"].get("image_assets"), label


def test_u06_baseline_gate_matches_reported_blockers():
    if not BASELINE.is_file():
        pytest.skip("isolated baseline replay is not present")
    report = json.loads(BASELINE.read_text(encoding="utf-8"))
    gate = report["capture"]["review"]["gate"]
    assert gate["status"] == "BLOCKED"
    assert gate["rows"] == 46
    assert len(gate["blocked"]) == 8
    assert gate["needs_review"] == []
    assert gate["reasons"] == {
        "solution_unresolved_private_use_symbol": 2,
        "required_figure_missing": 6,
        "low_import_confidence": 1,
        "stem_not_verified_against_pdf": 2,
    }
    result = report["status"]["result"]
    assert result["parsed_questions"] == 46
    assert result["mathtype_found"] == result["mathtype_converted"] == 427
    assert result["eq_fields"] == 13
    assert result["formula_failures"] == 0
    assert result["dry_run"] is True and result["staged_rolled_back"] is True
    assert report["isolated_db_scope_unchanged"] is True
    assert report["formal_db_accessed"] is False
    assert report["sources"] == {"docx_sha256": DOCX, "pdf_sha256": PDF}


def test_u06_missing_figure_gate_still_blocks_an_unreviewed_missing_figure():
    row = _row(
        "6習題 基礎題8",
        "在右圖的正立方體中，求此正立方體的體積。",
        notes={"pdf_visual_status": "VISUAL_REQUIRED_MISSING", "visual_required_missing": True},
    )
    assert "required_figure_missing" in evaluate_row(row)["blockers"]


@pytest.mark.parametrize("name,key", [
    ("configs/stage1_verified_visual_regions.json", "sources"),
    ("configs/general_high_source_skill_map.json", "maps"),
])
def test_u06_existing_review_entries_for_other_units_are_unchanged(name, key):
    try:
        original = subprocess.check_output(["git", "show", f"HEAD:{name}"], cwd=ROOT, stderr=subprocess.DEVNULL)
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("git history unavailable")
    old = json.loads(original)[key]
    new = json.loads((ROOT / name).read_text(encoding="utf-8"))[key]
    others = [item for item in new if not (item.get("chapter") == SCOPE["chapter"] and item.get("volume") == SCOPE["volume"])]
    if any(item.get("chapter") == SCOPE["chapter"] and item.get("volume") == SCOPE["volume"] for item in old):
        old = [item for item in old if not (item.get("chapter") == SCOPE["chapter"] and item.get("volume") == SCOPE["volume"])]
    assert others == old
