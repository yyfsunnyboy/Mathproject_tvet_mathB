import base64
import hashlib
from types import SimpleNamespace

from core.fixed_textbook_practice import entry_for_row, math2_classroom_links
from core.general_high_practice_policy import _profiles


_STEM = r"仿照上述的作圖法，在數線上分別標出 \(\frac { 3 } { 5 }\) 及 \(-\frac { 3 } { 5 }\) 所代表的點。"


def _row(**overrides):
    return SimpleNamespace(**{
        "id": 12277, "skill_id": "gh_RationalNumbers", "source_curriculum": "general",
        "source_volume": "數學1", "source_chapter": "單元1 實數",
        "source_description": "隨堂練習3 [source_type=in_class_practice | linked_example=例題2 | needs_review=true | dedupe=37a4a638c44c88ee]",
        "problem_text": _STEM, **overrides,
    })


def test_math1_rational_points_exact_source_optional_reference_only():
    row = _row()
    item = entry_for_row(row)
    assert item["mode"] == "ungraded" and "answer" not in item and "answer_contract" not in item
    assert len(item["reference_solution"]) == 3
    assert math2_classroom_links(row.skill_id, [row]) == [{"id": 12277, "label": item["label"]}]
    png = base64.b64decode(item["figure_media"][0]["url"].split(",", 1)[1])
    assert hashlib.sha256(png).hexdigest() == "3c72a2c76fd21832438de5dbdd2bf5b6daf45684c378241d2efd155d72cc0c32"
    unit = next(u for u in _profiles() if u["volume"] == row.source_volume and u["unit"] == row.source_chapter)
    assert any(r["example"] == 12277 for r in unit["reference_only"])
    assert all(r["example"] != 12277 for r in unit["worksheet"])


def test_number_line_reference_fails_closed_on_modified_or_wrong_book_row():
    assert entry_for_row(_row(problem_text=_STEM.replace("3", "2", 1))) is None
    assert entry_for_row(_row(source_volume="數學2")) is None
