from copy import deepcopy
from hashlib import sha256
from types import SimpleNamespace

from core.textbook_stage1_auto_review import apply_verified_text_review
from core.textbook_stage1_gate import evaluate_row


def test_reviewed_text_only_override_is_bound_to_original_stem_and_picture():
    row = SimpleNamespace(source_description="Basic 1 [source]", problem_text="Compute x?")
    picture = {"location": "stem", "expected": True, "sha256": "neighbor-image"}
    notes = {"source_evidence": {"pictures": [picture]},
             "pdf_visual_status": "VISUAL_REQUIRED_MISSING", "needs_review": True}
    review = {"docx_sha256": "docx", "verified_by": "reviewer", "verified_on": "2026-12-17",
              "verified_stems": {"Basic 1": {"page": 15, "why": "next question figure",
                                           "stem_sha256": sha256(b"Compute x?").hexdigest(),
                                           "misattributed_pictures": ["neighbor-image"]}}}
    original = deepcopy(notes)
    assert apply_verified_text_review(row, notes, review, docx_hash="changed", pdf_hash="pdf", page_count=18) is None
    assert notes == original
    row.problem_text = "Compute y?"
    assert apply_verified_text_review(row, notes, review, docx_hash="docx", pdf_hash="pdf", page_count=18) is None
    assert notes == original
    row.problem_text = "Compute x?"
    picture["sha256"] = "different-image"
    assert apply_verified_text_review(row, notes, review, docx_hash="docx", pdf_hash="pdf", page_count=18) is None
    assert picture["expected"]
    picture["sha256"] = "neighbor-image"
    assert apply_verified_text_review(row, notes, review, docx_hash="docx", pdf_hash="pdf", page_count=18) == 15
    assert picture["expected"] is False
    assert notes["manual_stem_review"]["source_pdf_sha256"] == "pdf"
    assert evaluate_row(dict(problem_text=row.problem_text, notes=notes)) == {"blockers": [], "reviews": []}
