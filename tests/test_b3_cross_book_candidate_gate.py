"""Coverage of the current B3 facades, not a substitute for curriculum or live approval."""
from __future__ import annotations

import importlib

import pytest

from scripts.audit_b3_type_candidates import inventory, summary

ROWS = inventory()


def test_curriculum_candidate_inventory():
    assert list(summary(ROWS)) == [
        (1, 9, 74, 36, 36),
        (2, 6, 68, 34, 34),
        (3, 8, 85, 34, 34),
        (4, 11, 146, 67, 67),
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


@pytest.mark.parametrize(
    ("source", "expected_stem_parts", "expected_value"),
    [
        (11961, (r"\(-2\)", r"\(-4\)", "第11項"), lambda: -2 + (11 - 1) * -4),
        (11952, (r"\(1200\)", r"\(3600\)", "第9個月"), lambda: sum(1200 * i for i in range(1, 10))),
        (11953, (r"\(1\)", r"\(-2\)", "第7項"), lambda: 1 * (-2) ** 6),
        (11966, (r"\(0\)", r"\(25\)", "第2個數"), lambda: 0 + 2 * (25 - 0) // 5),
    ],
)
def test_chapter_one_choice_value_independently_from_displayed_numbers(source, expected_stem_parts, expected_value):
    row = next(r for r in ROWS if r["source_id"] == source)
    skill = importlib.import_module(f"skills.{row['skill']}")
    question = skill.generate(seed=7, component_id=row["component"])
    assert all(feature in question["question_text"] for feature in expected_stem_parts)
    options = {opt["label"]: int(opt["value"]) for opt in question["choices"]}
    assert options[question["answer"]] == expected_value()
    assert list(options.values()).count(expected_value()) == 1


def _question_by_source(source, seed=7):
    row = next(r for r in ROWS if r["source_id"] == source)
    skill = importlib.import_module(f"skills.{row['skill']}")
    return skill, skill.generate(seed=seed, component_id=row["component"])


def test_geometric_ratio_even_power_states_positive_premise():
    skill, question = _question_by_source(11927)
    text = question["question_text"]
    assert "第5項" in text and r"\(16\)" in text and "公比為正" in text
    assert 2 ** 4 == (-2) ** 4 == 16
    assert _verdict(skill.check("2", question["answer"], question)) is True
    assert _verdict(skill.check("-2", question["answer"], question)) is False
    _, odd_power = _question_by_source(11927, seed=19)
    assert "第4項" in odd_power["question_text"]
    assert "公比為正" not in odd_power["question_text"]


def test_geometric_threshold_wording_matches_crossing_math():
    _, question = _question_by_source(11940)
    text = question["question_text"]
    assert r"\(4097\)" in text and "或以上" in text and "有可能" in text
    expected_rounds = next(i for i in range(20) if 4 ** i >= 4097)
    options = {opt["label"]: int(opt["value"]) for opt in question["choices"]}
    assert options[question["answer"]] == expected_rounds == 7


def test_geometric_mean_displays_sign_and_number_in_one_math_span():
    skill, question = _question_by_source(11945)
    text = question["question_text"]
    assert r"\(\pm 5\)" in text and r"\pm \(" not in text
    assert _verdict(skill.check("25/7", question["answer"], question)) is True
    assert _verdict(skill.check("-25/7", question["answer"], question)) is False
