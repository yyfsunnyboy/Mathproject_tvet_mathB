"""Coverage of the current B3 facades, not a substitute for curriculum or live approval."""
from __future__ import annotations

import importlib

import pytest

from scripts.audit_b3_type_candidates import inventory, summary

ROWS = inventory()


def test_curriculum_candidate_inventory():
    assert list(summary(ROWS)) == [
        (1, 9, 74, 36, 36),
        (2, 6, 68, 26, 34),
        (3, 8, 85, 26, 34),
        (4, 11, 146, 51, 67),
    ]
    by_id = {row["source_id"]: row for row in ROWS}
    assert by_id[11899]["candidate_mode_split"] == by_id[11900]["candidate_mode_split"]
    assert by_id[11899]["candidate_mode_split"] != by_id[11961]["candidate_mode_split"]
    assert by_id[11961]["item_stage_hint_only"] == "評量"
    assert "自我評量" in by_id[11961]["archived_source_label_ch1_ch2"]
    assert by_id[11949]["response_mode"] == "single_choice"
    assert by_id[11949]["item_stage_hint_only"] == "進階"
    assert by_id[12042]["item_stage_hint_only"] == "待核對"


def _wrong(value):
    if isinstance(value, dict):
        return {key: _wrong(child) for key, child in value.items()}
    if isinstance(value, list):
        return [_wrong(child) for child in value]
    return "999999997"


def _verdict(value):
    if isinstance(value, dict):
        return value.get("correct", value.get("overall_correct", value.get("is_correct")))
    return value


@pytest.mark.parametrize("chapter", [1, 2, 3, 4])
def test_every_b3_component_generates_and_grades_both_directions(chapter):
    for row in (r for r in ROWS if r["chapter"] == chapter):
        skill = importlib.import_module(f"skills.{row['skill']}")
        for seed in (7, 19):
            case = (row["skill"], row["component"], seed)
            question = skill.generate(level=1, seed=seed, component_id=row["component"])
            assert question.get("component_id") == row["component"], case
            if chapter == 1:
                assert question.get("problem_type_id") == row["existing_type_id"], case
            assert str(question.get("question_text") or question.get("problem_text") or "").strip(), case
            answer = question.get("answer")
            if answer in (None, "", [], {}):
                answer = question.get("correct_answer")
            assert answer not in (None, "", [], {}), case
            if row["response_mode"] == "single_choice":
                choices = question["choices"]
                assert {option["label"] for option in choices} == {"A", "B", "C", "D"}, case
                assert len(choices) == len({str(option.get("value") or option["text"]) for option in choices}) == 4, case
                wrong = next(option["label"] for option in choices if option["label"] != answer)
            else:
                wrong = _wrong(answer)
            assert _verdict(skill.check(answer, answer, question)) is True, case
            assert _verdict(skill.check(wrong, answer, question)) is False, case
