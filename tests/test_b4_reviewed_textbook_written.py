from hashlib import sha256
from types import SimpleNamespace

from core.b4_reviewed_textbook_written import resolve_b4_written_entry


def source(fields, table=None):
    stem = "請依照課本資料回答。"
    skill = "vh_數學B4_CumulativeFrequencyTablesAndGraphs"
    return SimpleNamespace(
        problem_text=stem, skill_id=skill, source_curriculum="vocational", source_volume="數學B4",
        notes={
            "question_anchor": {"anchor_id": "reviewed_b4_anchor"},
            "b4_reviewed_written": {
                "anchor_id": "reviewed_b4_anchor", "skill_id": skill,
                "source_sha256": sha256(stem.encode()).hexdigest(),
                "fields": fields, **({"table": table} if table is not None else {}),
            },
        },
    )


def test_b4_written_original_response_preserves_independent_contract():
    row = source([{"label": "答案", "kind": "rational", "answer": "3/4"}])
    entry = resolve_b4_written_entry(row)
    assert entry["mode"] == "graded"
    assert entry["answer"] == "3/4"
    assert entry["answer_contract"]["checker_key"] == "rational_checker"
    row.problem_text += "不再是已核對內容。"
    assert resolve_b4_written_entry(row) == {"mode": "ungraded"}
    row.source_volume = "數學B3"
    assert resolve_b4_written_entry(row) is None


def test_b4_original_table_requires_valid_distinct_blanks():
    row = source(
        [{"label": "以下", "kind": "rational", "answer": "2"}],
        {"headers": ["次數", "累積次數"], "rows": [["2", ""]], "blank_cells": [[0, 1]]},
    )
    entry = resolve_b4_written_entry(row)
    assert entry["presentation_mode"] == "table_fill"
    assert entry["answer"] == {"part_1": "2"}
    assert entry["table_data"]["blank_cells"][0]["field_key"] == "part_1"
    row.notes["b4_reviewed_written"]["table"]["blank_cells"] = [[0, 0]]
    assert resolve_b4_written_entry(row) == {"mode": "ungraded"}


def test_b4_reviewed_written_accepts_only_builtin_answer_kinds():
    row = source([{"label": "答案", "kind": "external_checker", "answer": "9"}])
    assert resolve_b4_written_entry(row) == {"mode": "ungraded"}


def test_b4_multipart_expansion_uses_power_keys_but_coefficient_and_multichoice_do_not():
    from core.practice_keyboard_shortcuts import keyboard_shortcut_groups

    skill = "vh_數學B4_BinomialTheorem"
    multipart = {"skill_id": skill, "answer_contract": {"parts": [
        {"required_form": "expanded_polynomial", "expected_answer": "x^2+2x+1"},
        {"expected_answer": "2"},
    ]}}
    assert "binomial" in keyboard_shortcut_groups(multipart)
    assert "binomial" not in keyboard_shortcut_groups({"skill_id": skill, "correct_answer": "2"})
    assert keyboard_shortcut_groups({"skill_id": skill, "answer_type": "multi_choice", "correct_answer": "A,C"}) == []
