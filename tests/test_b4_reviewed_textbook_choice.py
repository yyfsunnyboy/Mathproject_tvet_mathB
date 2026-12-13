from hashlib import sha256
from types import SimpleNamespace

from core.b4_reviewed_textbook_choice import resolve_reviewed_b4_choice


SOURCE = "試求有幾種？ (A) 3 (B) 4 (C) 5 (D) 6。 （提示：可先分類。）"


def row(**overrides):
    fields = {
        "source_curriculum": "vocational",
        "source_volume": "數學B4",
        "problem_type": "self_assessment",
        "problem_text": SOURCE,
        "notes": {
            "b4_reviewed_choice": {
                "mode": "single_choice",
                "source_sha256": sha256(SOURCE.encode("utf-8")).hexdigest(),
                "correct_label": "B",
            }
        },
    }
    fields.update(overrides)
    return SimpleNamespace(**fields)


def test_reviewed_single_choice_preserves_labels_and_places_hint_in_stem():
    required, contract = resolve_reviewed_b4_choice(row(), SOURCE)
    assert required
    assert contract["correct_answer"] == "B"
    assert [x["label"] for x in contract["choices"]] == list("ABCD")
    assert [x["text"] for x in contract["choices"]] == ["3", "4", "5", "6"]
    assert "提示" in contract["stem"]


def test_changed_source_and_multiselect_fail_closed():
    assert resolve_reviewed_b4_choice(row(problem_text=SOURCE + "修訂"), SOURCE) == (True, None)
    recorded = row()
    recorded.notes["b4_reviewed_choice"]["mode"] = "multi_choice"
    assert resolve_reviewed_b4_choice(recorded, SOURCE) == (True, None)


def test_other_books_and_unreviewed_rows_do_not_opt_in():
    assert resolve_reviewed_b4_choice(row(source_volume="數學B3"), SOURCE) == (False, None)
    assert resolve_reviewed_b4_choice(row(notes={}), SOURCE) == (False, None)


def test_reviewed_multiselect_has_exact_choice_set_and_original_figure_stem():
    from core.b4_reviewed_textbook_choice import reviewed_choice_set_matches

    source = "如圖所示，下列何者正確？ (A) 甲 (B) 乙 (C) 丙 (D) 丁。（可複選）"
    candidate = row(problem_text=source, problem_type="advanced_exercise")
    candidate.notes["b4_reviewed_choice"] = {
        "mode": "multi_choice",
        "source_sha256": sha256(source.encode("utf-8")).hexdigest(),
        "correct_labels": ["D", "C"],
    }
    required, contract = resolve_reviewed_b4_choice(candidate, source)
    assert required and contract["answer_type"] == "multi_choice"
    assert contract["correct_answer"] == "C,D"
    assert contract["choices"][-1]["text"] == "丁"
    assert "可複選" in contract["stem"] and "如圖" in contract["stem"]
    assert reviewed_choice_set_matches("D、C", contract["correct_answer"])
    for wrong in ("C", "C,A,D", "C,C,D", "C,D,", "", "D Y C"):
        assert not reviewed_choice_set_matches(wrong, contract["correct_answer"])
