import copy
import json
import sqlite3
from hashlib import sha256
from pathlib import Path

import pytest
import sympy as sp

from core.domain.promoted.elective_a1_u01_sequence_limits import domain

PINS = domain.PINS
SOURCES = sorted(PINS["sources"].values(), key=lambda item: item["source_order"])
PRODUCTION_DB = Path(r"C:/Projects/Mathproject_tvet_mathB/instance/kumon_math.db")


def generate(pin, seed):
    return domain.build_source(
        seed=seed,
        domain_operation=pin["operation"],
        constraints={"source_id": pin["id"], "skill_id": pin["skill"]},
    )["payload"]


def test_source_scope_and_counts():
    assert PINS["volume"] == "選修數學甲(上)"
    assert PINS["chapter"] == "單元1 數列的極限與無窮等比級數"
    assert PINS["publisher_key"] == "longteng"
    assert PINS["human_review"] == "not_approved"
    assert len(SOURCES) == 45
    assert [pin["source_order"] for pin in SOURCES] == list(range(1, 46))
    counts = {}
    for pin in SOURCES:
        counts[pin["problem_type"]] = counts.get(pin["problem_type"], 0) + 1
    assert counts == {
        "textbook_example": 13,
        "in_class_practice": 17,
        "chapter_exercise": 3,
        "basic_exercise": 8,
        "advanced_exercise": 4,
    }
    skills = {}
    for pin in SOURCES:
        skills[pin["skill"]] = skills.get(pin["skill"], 0) + 1
    assert skills == {
        "gh_LimitOfInfiniteSequences": 8,
        "gh_OperationalPropertiesOfSequenceLimits": 12,
        "gh_InfiniteGeometricSeriesAndRepeatingDecimals": 19,
        "gh_SqueezeTheorem": 6,
    }
    assert sum(len(pin["figure_sha256"]) for pin in SOURCES) == 5


@pytest.mark.skipif(not PRODUCTION_DB.is_file(), reason="production database unavailable")
def test_snapshot_matches_imported_production_rows():
    snapshot = domain._snapshot()
    connection = sqlite3.connect(f"file:{PRODUCTION_DB.as_posix()}?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    try:
        rows = connection.execute(
            "select id, skill_id, problem_type, problem_text, detailed_solution, source_description "
            "from textbook_examples where source_curriculum=? and source_volume=? and source_chapter=?",
            (PINS["curriculum"], PINS["volume"], PINS["chapter"]),
        ).fetchall()
    finally:
        connection.close()
    current = {row["id"]: row for row in rows}
    assert set(current) == {row["id"] for row in snapshot["rows"]}
    for row in snapshot["rows"]:
        saved = current[row["id"]]
        assert saved["skill_id"] == row["skill_id"]
        assert saved["problem_type"] == row["problem_type"]
        assert saved["problem_text"] == row["problem_text"]
        assert (saved["detailed_solution"] or "") == row["detailed_solution"]
        assert saved["source_description"] == row["source_description"]


@pytest.mark.parametrize("pin", SOURCES, ids=lambda pin: f"{pin['source_order']}-{pin['builder_key']}")
@pytest.mark.parametrize("seed", range(20))
def test_twenty_seeds_accept_answer_and_reject_wrong_answer(pin, seed):
    payload = generate(pin, seed)
    assert payload["publication_status"] == "review_candidate_not_released"
    assert payload["human_review"] == "not_approved"
    assert payload["textbook_example_id"] == pin["id"]
    assert payload["skill_id"] == pin["skill"]
    assert payload["question_text"].strip()
    assert domain.grade_verified(payload, payload["correct_answer"]) is True
    wrong = {key: "99999" for key in payload["correct_answer"]}
    assert domain.grade_verified(payload, wrong) is False
    assert domain.grade_verified(payload, {}) is False
    if seed == 0:
        row, _pin = domain._resolve_source(pin["id"])
        assert payload["question_text"] == row["problem_text"]
    if pin["fixed_original"]:
        original = generate(pin, 0)
        assert payload["question_text"] == original["question_text"]
        assert payload["correct_answer"] == original["correct_answer"]
    assert [item["sha256"] for item in payload["figure_media"]] == pin["figure_sha256"]
    for item in payload["figure_media"]:
        encoded = item["url"].split(",", 1)[1]
        import base64
        assert sha256(base64.b64decode(encoded)).hexdigest() == item["sha256"]


@pytest.mark.parametrize("pin", SOURCES, ids=lambda pin: f"{pin['source_order']}-{pin['builder_key']}")
def test_equivalent_numeric_forms_and_missing_parts(pin):
    payload = generate(pin, 0)
    parts = {part["key"]: part for part in payload["answer_contract"]["parts"]}
    equivalent = {}
    for key, value in payload["correct_answer"].items():
        checker = parts[key]["checker"]
        if checker in {"number", "expression", "fraction", "quantity"} and not parts[key].get("solution_set"):
            expression = domain_expression(value)
            equivalent[key] = sp.latex(sp.simplify(expression)) if expression is not None else value
            if checker == "fraction" and "/" not in str(value) and "frac" not in str(value):
                equivalent[key] = value
        else:
            equivalent[key] = value
    assert domain.grade_verified(payload, equivalent) is True
    if len(payload["correct_answer"]) > 1:
        partial = dict(payload["correct_answer"])
        partial.pop(next(iter(partial)))
        assert domain.grade_verified(payload, partial) is False
    changed = copy.deepcopy(payload)
    changed["skill_id"] = "gh_unrelated"
    with pytest.raises(ValueError):
        domain.grade_verified(changed, payload["correct_answer"])


def domain_expression(value):
    from core.domain.promoted.elective_a1_u01_sequence_limits.candidates.checkers import ParseError, parse_expression
    try:
        return parse_expression(value)
    except (ParseError, ValueError, TypeError):
        return None


def test_two_solutions_accept_either_order_and_reject_duplicates():
    pin = next(item for item in SOURCES if item["builder_key"] == "basic6")
    payload = generate(pin, 0)
    assert domain.grade_verified(payload, {"solution_1": "6", "solution_2": "3"}) is True
    assert domain.grade_verified(payload, {"solution_1": "3", "solution_2": "6"}) is True
    assert domain.grade_verified(payload, {"solution_1": "3", "solution_2": "3"}) is False
    assert domain.grade_verified(payload, {"solution_1": "3", "solution_2": "4"}) is False


def test_true_false_chapter_items_are_independent():
    items = [pin for pin in SOURCES if pin["builder_key"] in {"tf1", "tf2", "tf3"}]
    assert len(items) == 3
    expected = {"tf1": "×", "tf2": "○", "tf3": "×"}
    for pin in items:
        payload = generate(pin, 0)
        assert payload["stage"] == "chapter_exercise"
        assert payload["correct_answer"]["answer"] == expected[pin["builder_key"]]
        opposite = "○" if expected[pin["builder_key"]] == "×" else "×"
        assert domain.grade_verified(payload, {"answer": opposite}) is False
        if expected[pin["builder_key"]] == "○":
            assert domain.grade_verified(payload, {"answer": "O"}) is True
        else:
            assert domain.grade_verified(payload, {"answer": "X"}) is True


def test_choice_fraction_and_divergence_rules():
    by_key = {pin["builder_key"]: pin for pin in SOURCES}
    multiple = generate(by_key["pr2"], 0)
    assert domain.grade_verified(multiple, {"choices": "3、1、2"}) is True
    assert domain.grade_verified(multiple, {"choices": "1,2,3,4"}) is False
    single = generate(by_key["pr10"], 0)
    assert domain.grade_verified(single, {"choice": "(4)"}) is True
    assert domain.grade_verified(single, {"choice": "3"}) is False
    fraction = generate(by_key["ex9"], 0)
    assert domain.grade_verified(fraction, {"p1": "4/9", "p2": "239/990"}) is True
    assert domain.grade_verified(fraction, {"p1": "0.444", "p2": "239/990"}) is False
    divergent = generate(by_key["ex2"], 0)
    assert domain.grade_verified(divergent, {
        "p1_status": "收斂", "p1_limit": "0", "p2_status": "發散", "p2_limit": "",
    }) is True
    assert domain.grade_verified(divergent, {
        "p1_status": "收斂", "p1_limit": "0", "p2_status": "發散", "p2_limit": "0",
    }) is False
    expansion = generate(by_key["pr8"], 0)
    answer = dict(expansion["correct_answer"])
    answer["p1_expansion"] = "24"
    assert domain.grade_verified(expansion, answer) is False


def test_chapter_exercise_positions_remain_fifteen():
    chapter = [pin for pin in SOURCES if pin["stage"] == "chapter_exercise"]
    assert len(chapter) == 15
    assert [pin["source_order"] for pin in chapter] == list(range(31, 46))


def test_unknown_source_is_rejected():
    with pytest.raises(ValueError):
        domain.build_source(seed=0, domain_operation="elective_a1_u01_ex1", constraints={"source_id": 2845})


def test_pins_record_candidate_status():
    assert json.loads((domain.PACKAGE / "verified_source_pins.json").read_text(encoding="utf-8"))["publication_status"] == "review_candidate_not_released"
