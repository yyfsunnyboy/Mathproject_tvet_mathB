
import hashlib
import json
from collections import Counter
from pathlib import Path
from types import SimpleNamespace

import fitz
import pytest

from core import textbook_stage1_auto_review as review
from core.textbook_processor import find_general_high_source_skill_map


@pytest.mark.parametrize("matching_hash", [True, False])
def test_stage1_checks_the_verified_solution_not_the_old_parser_markers(tmp_path, monkeypatch, matching_hash):
    docx = tmp_path / "source.docx"
    docx.write_bytes(b"synthetic source bytes")
    pdf = tmp_path / "source.pdf"
    with fitz.open() as doc:
        doc.new_page()
        doc.save(pdf)
    dh, ph = review._sha(docx), review._sha(pdf)
    stem = "\u8acb\u5c0730\u5ea6\u63db\u7b97\u6210\u5f27\u5ea6\u3002"
    old = "[MATH_PARSE_FAILED:symbol:Symbol:F0BB]"
    new = r"\(30^\circ=\frac{\pi}{6}\)"
    row = SimpleNamespace(
        id=1, source_description="example", source_curriculum="general", source_volume="test",
        source_chapter="test", skill_id="rad", problem_text=stem, detailed_solution=old,
        notes=json.dumps({
            "pdf_visual_status": "NO_VISUAL_REQUIRED",
            "question_anchor": {"source_order": 1, "anchor_id": "source-1"},
            "source_provenance": {"primary": {"sha256": dh}, "optional_enrich_pdf": {"sha256": ph}},
        }),
    )
    entry = {
        "docx_sha256": dh, "verified_by": "test", "verified_on": "2026-12-18",
        "verified_stems": {"example": {
            "page": 1, "stem_sha256": hashlib.sha256(stem.encode()).hexdigest(), "why": "test match",
            "detailed_solution_repair": {
                "previous_sha256": hashlib.sha256((old if matching_hash else "different").encode()).hexdigest(),
                "text": new,
            },
        }},
    }
    monkeypatch.setattr(review, "verified_visual_regions", lambda *a, **kw: entry)
    monkeypatch.setattr(review, "_source_symbol_codes", lambda *_: {"F0BB"})
    monkeypatch.setattr(review, "_pdf_fidelity", lambda *a, **kw: (1, "test"))
    report = review.review_and_heal_rows(
        [row], docx_path=docx, pdf_path=pdf, expected_count=1, allowed_skills={"rad": "radian"},
        ai_review=lambda *_: pytest.fail("the source-backed repair must not use AI"),
    )
    if matching_hash:
        assert row.detailed_solution == new
        assert report["gate"]["status"] == "READY"
        assert not report["issues"]
    else:
        assert row.detailed_solution == old
        assert report["gate"]["status"] == "BLOCKED"
        assert any(issue["reason"] == "unverified_symbol_code" for issue in report["issues"])


def test_math3a_unit01_review_catalogue_is_complete_and_scoped():
    volume, chapter = "\u6578\u5b783A", "\u55ae\u51431 \u5f27\u5ea6\u91cf"
    source = find_general_high_source_skill_map("general", volume, chapter)
    count = Counter(source["titles"].values())
    assert count == {
        "gh_DefinitionOfRadianMeasure": 14,
        "gh_ArcLengthAndAreaOfASector": 18,
        "gh_TrigonometricRatiosInRadians": 5,
    }
    p = Path(__file__).resolve().parents[1] / "configs/stage1_verified_visual_regions.json"
    entry = next(x for x in json.loads(p.read_text(encoding="utf-8"))["sources"] if
                 (x["curriculum"], x["volume"], x["chapter"]) == ("general", volume, chapter))
    assert len(entry["regions"]) == 16
    assert len(entry["verified_stems"]) == 8
    assert not set(entry["regions"]) & set(entry["verified_stems"])
    assert set(entry["regions"]) | set(entry["verified_stems"]) <= set(source["titles"])
