"""Candidate checks for elective mathematics A upper unit 3.

The checks for example 3, in-class practice 3 and in-class practice 18 compare
the generated questions with the original textbook intent across seeds. They
are preventive checks for the candidate.
"""
import base64
import copy
import json
import re
import sqlite3
from collections import Counter
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

import pytest
import sympy as sp

from core.domain.promoted.elective_a1_u03_differentiation import domain
from core.domain.promoted.elective_a1_u03_differentiation.candidates import checkers

PINS = domain.PINS
SOURCES = sorted(PINS["sources"].values(), key=lambda item: item["source_order"])
BY_KEY = {pin["builder_key"]: pin for pin in SOURCES}
ROOT = Path(__file__).resolve().parents[2]
ISOLATED_DB = ROOT / "instance/kumon_math.db"
PRODUCTION_DB = Path(r"C:/Projects/Mathproject_tvet_mathB/instance/kumon_math.db")
COVERAGE = json.loads((ROOT / "configs/general_high_elective_a1_u03_candidate_coverage.json").read_text(encoding="utf-8"))
X = sp.Symbol("x", real=True)


def generate(key, seed):
    pin = BY_KEY[key] if isinstance(key, str) else key
    return domain.build_source(
        seed=seed,
        domain_operation=pin["operation"],
        constraints={"source_id": pin["id"], "skill_id": pin["skill"]},
    )["payload"]


def answers(payload):
    return {
        part["key"]: part["answer"]
        for part in payload["answer_contract"]["parts"]
        if part.get("scored", True)
    }


def parts_by_key(payload):
    return {part["key"]: part for part in payload["answer_contract"]["parts"]}


def compact(text):
    return re.sub(r"\s+", "", str(text)).replace(r"\left", "").replace(r"\right", "").replace("{", "").replace("}", "")


def test_source_scope_counts_and_groups():
    assert PINS["volume"] == "選修數學甲(上)"
    assert PINS["chapter"] == "單元3 微分"
    assert PINS["human_review"] == "not_approved"
    assert PINS["docx_sha256"] == "c932cad5d3c7edd2fc1f90cb9d492bf857cdd75a25f250ab3e218fa134d243e6"
    assert PINS["pdf_sha256"] == "d4bc729a182946c4e370c2177a9522524ef0d1bb0012740036bbf4ed88c93450"
    assert len(SOURCES) == 61
    assert [pin["source_order"] for pin in SOURCES] == list(range(1, 62))
    assert Counter(pin["problem_type"] for pin in SOURCES) == {
        "textbook_example": 20,
        "in_class_practice": 20,
        "chapter_exercise": 4,
        "basic_exercise": 11,
        "advanced_exercise": 6,
    }
    assert Counter(pin["skill"] for pin in SOURCES) == {
        "gh_DerivativeAndTangentLine": 11,
        "gh_DerivativeFunctionAndDifferentiationFormulas": 24,
        "gh_HigherOrderDerivatives": 6,
        "gh_ApplicationsOfDerivatives": 20,
    }
    assert len({pin["anchor_id"] for pin in SOURCES}) == 61
    groups = [
        (name, spec)
        for skill in COVERAGE["skills"].values()
        for stage in ("basic", "advanced")
        for name, spec in skill[stage].items()
    ]
    assert len(groups) == COVERAGE["learning_group_count"] == 23
    assert sum(len(spec["source_keys"]) for _name, spec in groups) == 40
    assert len(COVERAGE["worksheet"]) == 21
    assert [slot["source_order"] for slot in COVERAGE["worksheet"]] == list(range(41, 62))
    assert sum(len(pin["figure_sha256"]) for pin in SOURCES) == 2
    assert "anchor_id" in PINS["identity_note"]
    by_group = dict(groups)
    assert by_group["elective_a1_u03_absolute_value_nondifferentiable_corner"]["source_keys"] == ["ex3"]
    assert by_group["elective_a1_u03_absolute_value_differentiable_point"]["source_keys"] == ["pr3"]


@pytest.mark.skipif(not ISOLATED_DB.is_file(), reason="isolated U3 database unavailable")
def test_snapshot_matches_isolated_import_by_anchor():
    snapshot = domain._snapshot()
    connection = sqlite3.connect("file:%s?mode=ro" % ISOLATED_DB.as_posix(), uri=True)
    connection.row_factory = sqlite3.Row
    try:
        rows = connection.execute(
            "select id, skill_id, problem_type, problem_text, detailed_solution, source_description, notes "
            "from textbook_examples where source_curriculum=? and source_volume=? and source_chapter=?",
            (PINS["curriculum"], PINS["volume"], PINS["chapter"]),
        ).fetchall()
    finally:
        connection.close()
    imported = {}
    for row in rows:
        anchor = json.loads(row["notes"] or "{}").get("question_anchor") or {}
        imported[anchor.get("anchor_id")] = row
    assert len(imported) == 61
    mapping = json.loads(
        (ROOT / "reports/elective_a1_u03_release/u03-formal-anchor-id-map.json").read_text(encoding="utf-8")
    )
    formal_ids = {item["anchor_id"]: item["formal_id"] for item in mapping}
    for item in mapping:
        assert not item["differences"]
        assert sha256(imported[item["anchor_id"]]["problem_text"].encode("utf-8")).hexdigest() == item["stem_sha256"]
        assert sha256((imported[item["anchor_id"]]["detailed_solution"] or "").encode("utf-8")).hexdigest() == item["solution_sha256"]
    assert {anchor: row["id"] for anchor, row in imported.items()} == formal_ids
    for row in snapshot["rows"]:
        saved = imported[row["anchor_id"]]
        assert row["id"] == formal_ids[row["anchor_id"]]
        assert saved["id"] == row["id"]
        assert saved["skill_id"] == row["skill_id"]
        assert saved["problem_type"] == row["problem_type"]
        assert saved["problem_text"] == row["problem_text"]
        assert (saved["detailed_solution"] or "") == (row["detailed_solution"] or "")
        assert saved["source_description"] == row["source_description"]


@pytest.mark.skipif(not PRODUCTION_DB.is_file(), reason="production database unavailable")
def test_production_unit_3_has_released_rows():
    connection = sqlite3.connect("file:%s?mode=ro" % PRODUCTION_DB.as_posix(), uri=True)
    try:
        rows = connection.execute(
            "select id, notes from textbook_examples where source_curriculum=? and source_volume=? and source_chapter=?",
            (PINS["curriculum"], PINS["volume"], PINS["chapter"]),
        ).fetchall()
        old = connection.execute("select count(*) from textbook_examples where id between 2927 and 2971").fetchone()[0]
    finally:
        connection.close()
    assert len(rows) == 61
    assert old == 0
    formal = {(json.loads(notes or "{}").get("question_anchor") or {}).get("anchor_id"): row_id for row_id, notes in rows}
    for row in domain._snapshot()["rows"]:
        assert formal[row["anchor_id"]] == row["id"]


@pytest.mark.parametrize("pin", SOURCES, ids=lambda pin: "%d-%s" % (pin["source_order"], pin["builder_key"]))
@pytest.mark.parametrize("seed", range(20))
def test_twenty_seeds_grading_and_original_retention(pin, seed):
    payload = generate(pin, seed)
    assert payload["publication_status"] == "review_candidate_not_released"
    assert payload["human_review"] == "not_approved"
    assert payload["source_anchor_id"] == pin["anchor_id"]
    assert payload["question_text"].strip()
    text = payload["question_text"] + "\n" + payload["detailed_solution"]
    assert "\t" not in payload["detailed_solution"]
    assert text.count(r"\(") == text.count(r"\)"), pin["builder_key"]
    assert "**" not in json.dumps(answers(payload), ensure_ascii=False)
    assert "ʰ" not in text
    expected = answers(payload)
    assert expected
    assert domain.grade_verified(payload, expected) is True
    wrong = {key: "99999" for key in expected}
    assert domain.grade_verified(payload, wrong) is False
    assert domain.grade_verified(payload, {}) is False
    if len(expected) > 1:
        partial = dict(expected)
        partial[next(iter(partial))] = ""
        verdict, details = domain.grade_verified_details(payload, partial)
        assert verdict is False
        assert any(item["reason"] == "missing_part" for item in details)
    if seed == 0 or pin["fixed_original"]:
        row, _pin = domain._resolve_source(pin["id"])
        assert payload["question_text"] == row["problem_text"]
    assert [item["sha256"] for item in payload["figure_media"]] == pin["figure_sha256"]
    for item in payload["figure_media"]:
        assert sha256(base64.b64decode(item["url"].split(",", 1)[1])).hexdigest() == item["sha256"]
    if pin["builder_key"] in {"ex1", "ex2", "ex3", "ex11", "ex16", "ex17"}:
        assert bool(payload.get("reference_image")) is (seed == 0)
    solution = payload["detailed_solution"]
    assert not re.search(r"(?<![0-9A-Za-z])1\(", solution), (pin["builder_key"], seed, solution)


ORIGINAL = {
    "ex1": {"p1": "4", "p2": "y=4x-4"},
    "pr1": {"p1": "3", "p2": "y=3x-1"},
    "ex2": {"p1": "y=3x-1"},
    "pr2": {"p1": "y=12x-16"},
    "ex3": {"left": "-1", "right": "1", "exists": "不存在"},
    "pr3": {"left": "-1", "right": "-1", "differentiable": "可微分", "value": "-1"},
    "ex4": {"p1": "3x^2+4x"},
    "pr4": {"p1": "6x+4"},
    "ex5": {"p1": r"\frac{1}{2\sqrt{x}}"},
    "pr5": {"p1": r"-\frac{1}{x^2}"},
    "ex6": {"p1": "6x^2-6x-5"},
    "pr6": {"p1": "8x^3+3x^2-6x+4"},
    "ex7": {"p1": "4x^3+3x^2-8x-1"},
    "pr7": {"p1": "49"},
    "ex8": {"p1": r"\frac{x^2+4x+1}{(x^2+x+1)^2}"},
    "pr8": {"p1": "0"},
    "ex9": {"p1": r"-\frac{8x}{(4x^2+3)^2}"},
    "pr9": {"p1": r"-\frac{2x}{(x^2+1)^2}"},
    "ex10": {"p1": r"7(2x+3)(x^2+3x+4)^6"},
    "pr10": {"p1": r"15(3x+2)^4"},
    "ex11": {"p1": r"3(2x+1)(x^2+x+1)^2"},
    "pr11": {"p1": r"16(2x-3)^7"},
    "ex12": {"p1": "-10"},
    "pr12": {"p1": "10", "p2": "-50"},
    "ex13": {"d1": "3x^2+2x-2", "d2": "6x+2", "d3": "6", "d4": "0"},
    "pr13": {"d1": "4x^3+5", "d2": "12x^2", "d3": "24x", "d4": "24"},
    "ex14": {"a0": "16", "a1": "7", "a2": "-7", "a3": "1", "form": "16+7(x-1)-7(x-1)^2+(x-1)^3"},
    "pr14": {"a0": "3", "a1": "7", "a2": "5", "a3": "1", "form": "3+7(x-2)+5(x-2)^2+(x-2)^3"},
    "ex15": {"p1": "y=5x-11"},
    "pr15": {"p1": "y=9x-20"},
    "ex16": {"p1": "(1,1)或(-2,19)"},
    "pr16": {"a": "3", "b": "1"},
    "ex17": {"p1": "y=6x-14或y=-2x+2"},
    "pr17": {"p1": "y=-4x+5或y=1"},
    "ex18": {"p1": "16+7(x-1)", "p2": "16.07", "p3_exact": "16.069301", "p3_difference": "0.000699"},
    "pr18": {"p1": "4+6(x-1)", "p2": "3.82", "p3_exact": "3.823573", "p3_difference": "0.003573"},
    "ex19": {"p1": "1+nx", "p2": "1.00004"},
    "pr19": {"p1": "1.072"},
    "ex20": {"p1": "3秒", "p2_speed": "29.4", "p2_acceleration": "9.8"},
    "pr20": {"speed": "30.4", "acceleration": "-9.8"},
    "tf1": {"p1": "○"},
    "tf2": {"p1": "○"},
    "tf3": {"p1": "○"},
    "tf4": {"p1": "×"},
    "basic1": {"d1": "3x^2-4x+5", "d2": "6x-4"},
    "basic2": {"p1": "12"},
    "basic3": {"p1": "1/3"},
    "basic4": {"p1": r"-\frac{2}{x^3}"},
    "basic5": {"p1": "-17"},
    "basic6": {"p1": "0"},
    "basic7": {"p1": "y=-2x+1"},
    "basic8": {"p1": "y=2x+1或y=2x+5"},
    "basic9": {"p1": "y=-3x+3", "p2": "(1,0)", "p3": "(-2,9)或(1,0)"},
    "basic10": {"p1": "4-6(x-1)-3(x-1)^2+2(x-1)^3", "p2": "3.94", "p3": "3.94"},
    "basic11": {"p1": "2"},
    "adv12": {"p1": "x^2+3x-2"},
    "adv13": {"p1": "26"},
    "adv14": {"p1": "1"},
    "adv15": {"pos_point": "(1,1)", "pos_b": "2", "neg_point": "(-1,-1)", "neg_b": "-2"},
    "adv16": {"a": "3", "b": "-2"},
    "adv17": {"p1": "4,3,2,1"},
}


@pytest.mark.parametrize("key", sorted(ORIGINAL))
def test_original_answers_match_independent_calculation(key):
    payload = generate(key, 0)
    assert domain.grade_verified(payload, ORIGINAL[key]) is True, (key, answers(payload))


def test_all_original_sources_have_independent_answers():
    assert set(ORIGINAL) == set(BY_KEY)


def absolute_value_parameters(text):
    """Read c, the corner a and the vertical shift from c|x-a|+b."""
    body = compact(text)
    match = re.search(r"f\(x\)=(\d*)\|x([+-]\d+)?\|([+-]\d+)?", body)
    assert match, text
    coefficient = int(match.group(1)) if match.group(1) else 1
    corner = -int(match.group(2)) if match.group(2) else 0
    return coefficient, corner


def asked_point(text):
    match = re.search(r"在\\?\(?x=(-?\d+)", compact(text).replace("\\", ""))
    assert match, text
    return int(match.group(1))


@pytest.mark.parametrize("seed", range(20))
def test_example_3_variants_stay_at_the_corner_and_remain_nondifferentiable(seed):
    payload = generate("ex3", seed)
    text = payload["question_text"]
    coefficient, corner = absolute_value_parameters(text)
    point = asked_point(text)
    assert point == corner, (seed, text)
    h = sp.Symbol("h", positive=True)
    f = lambda value: coefficient * sp.Abs(value - corner)
    left = sp.limit((f(point - h) - f(point)) / (-h), h, 0)
    right = sp.limit((f(point + h) - f(point)) / h, h, 0)
    assert left == -coefficient and right == coefficient and left != right
    got = answers(payload)
    assert sp.sympify(got["left"]) == left
    assert sp.sympify(got["right"]) == right
    assert got["exists"] == "不存在"
    assert domain.grade_verified(payload, got) is True
    assert domain.grade_verified(payload, dict(got, exists="存在")) is False
    if seed == 0:
        assert "|x|" in compact(text) and point == 0
        assert got == {"left": "-1", "right": "1", "exists": "不存在"}
        assert "連續" in payload["detailed_solution"] and "不可微分" in payload["detailed_solution"]


@pytest.mark.parametrize("seed", range(20))
def test_in_class_practice_3_variants_stay_away_from_the_corner_and_are_differentiable(seed):
    payload = generate("pr3", seed)
    text = payload["question_text"]
    coefficient, corner = absolute_value_parameters(text)
    point = asked_point(text)
    assert point != corner, (seed, text)
    side = -1 if point < corner else 1
    expected = coefficient * side
    got = answers(payload)
    assert sp.sympify(got["left"]) == expected
    assert sp.sympify(got["right"]) == expected
    assert sp.sympify(got["value"]) == expected
    assert got["differentiable"] == "可微分"
    assert domain.grade_verified(payload, dict(got, differentiable="不可微分")) is False
    if seed == 0:
        assert point == -2 and corner == 0
        assert got == {"left": "-1", "right": "-1", "differentiable": "可微分", "value": "-1"}


def linear_estimate_data(payload):
    text = compact(payload["question_text"]).replace("\\", "")
    function = re.search(r"f\(x\)=(.+?)\)。", text)
    assert function, text
    f = checkers.parse_expression(function.group(1))
    center = int(re.search(r"在\(?x=(-?\d+)\)?附近", text).group(1))
    label = parts_by_key(payload)["p2"]["label"]
    point = Decimal(re.search(r"f\((-?\d+\.\d+)\)", label).group(1))
    return f, center, point


@pytest.mark.parametrize("key", ["ex18", "pr18"])
@pytest.mark.parametrize("seed", range(20))
def test_linear_estimate_four_answers_and_difference_field(key, seed):
    payload = generate(key, seed)
    parts = parts_by_key(payload)
    assert list(parts) == ["p1", "p2", "p3_exact", "p3_difference"]
    assert parts["p3_exact"]["label"].startswith("(3)") and "精確值" in parts["p3_exact"]["label"]
    assert parts["p3_difference"]["label"] == "(3) 精確值與(2)近似值的差"
    assert "兩欄" in payload["answer_instruction"]
    f, center, point = linear_estimate_data(payload)
    estimate = f.subs(X, center) + sp.diff(f, X).subs(X, center) * (X - center)
    point_form = parts["p1"]["accepted_forms"][1]
    assert sp.expand(checkers.parse_expression(point_form) - estimate) == 0, (key, seed, point_form)
    approx_q = sp.Rational(estimate.subs(X, sp.Rational(str(point))))
    exact_q = sp.Rational(f.subs(X, sp.Rational(str(point))))
    approx = Decimal(int(approx_q.p)) / Decimal(int(approx_q.q))
    exact = Decimal(int(exact_q.p)) / Decimal(int(exact_q.q))
    difference = abs(exact - approx)
    got = answers(payload)
    assert sp.expand(checkers.parse_expression(got["p1"]) - estimate) == 0
    assert Decimal(got["p2"]) == approx
    assert Decimal(got["p3_exact"]) == exact
    assert Decimal(got["p3_difference"]) == difference
    assert domain.grade_verified(payload, dict(got, p1=point_form)) is True

    for rejected in (got["p3_exact"], "-" + got["p3_difference"], "", "   ", got["p2"]):
        verdict, details = domain.grade_verified_details(payload, dict(got, p3_difference=rejected))
        assert verdict is False, (key, seed, rejected)
        reason = {item["key"]: item["reason"] for item in details}["p3_difference"]
        assert reason == ("missing_part" if not rejected.strip() else "incorrect")
    places = parts["p3_difference"]["places"]
    off = difference + Decimal(1).scaleb(-places)
    assert domain.grade_verified(payload, dict(got, p3_difference=format(off, "f"))) is False
    missing = dict(got)
    missing.pop("p3_difference")
    verdict, details = domain.grade_verified_details(payload, missing)
    assert verdict is False
    assert {item["key"]: item["reason"] for item in details}["p3_difference"] == "missing_part"


def test_in_class_practice_18_original_matches_textbook_values():
    pin = BY_KEY["pr18"]
    assert pin["source_order"] == 36
    assert pin["id"] == 2102274
    assert pin["anchor_id"] == "general_elective_math_a_upper_section_in_class_practice_018_036"
    payload = generate("pr18", 0)
    assert "x^{3}+x^{2}+x+1" in compact(payload["question_text"]).replace("^", "^{", 0) or "x^3+x^2+x+1" in compact(payload["question_text"])
    assert answers(payload) == {
        "p1": "6 x - 2",
        "p2": "3.82",
        "p3_exact": "3.823573",
        "p3_difference": "0.003573",
    }
    assert domain.grade_verified(payload, {"p1": "4+6(x-1)", "p2": "3.82", "p3_exact": "3.823573", "p3_difference": "0.003573"}) is True
    assert domain.grade_verified(payload, {"p1": "6x-2", "p2": "3.82", "p3_exact": "3.823573", "p3_difference": "0.003573"}) is True
    f = X ** 3 + X ** 2 + X + 1
    assert f.subs(X, sp.Rational("0.97")) == sp.Rational("3.823573")
    assert (f.subs(X, 1) + sp.diff(f, X).subs(X, 1) * (sp.Rational("0.97") - 1)) == sp.Rational("3.82")
    base = {"p1": "6x-2", "p2": "3.82", "p3_exact": "3.823573"}
    for rejected in ("3.823573", "-0.003573", "", "0.0036", "0.004", "0.0035"):
        assert domain.grade_verified(payload, dict(base, p3_difference=rejected)) is False, rejected
    assert domain.grade_verified(payload, dict(base, p3_difference="0.003573")) is True


def test_line_point_and_derivative_notation_equivalence():
    payload = generate("ex1", 0)
    assert domain.grade_verified(payload, {"p1": "f'(2)=4", "p2": "y-4=4(x-2)"}) is True
    assert domain.grade_verified(payload, {"p1": "4", "p2": "4x-y-4=0"}) is True
    assert domain.grade_verified(payload, {"p1": "4", "p2": "y=4x+4"}) is False
    ex13 = generate("ex13", 0)
    assert domain.grade_verified(ex13, {
        "d1": "f'(x)=3x^2+2x-2", "d2": "f''(x)=6x+2", "d3": "f'''(x)=6", "d4": "f^{(4)}(x)=0",
    }) is True
    basic8 = generate("basic8", 0)
    assert domain.grade_verified(basic8, {"p1": "y=2x+5"}) is False
    ex16 = generate("ex16", 0)
    assert domain.grade_verified(ex16, {"p1": "(-2,19)"}) is False


def test_multi_choice_and_true_false():
    payload = generate("adv17", 0)
    assert domain.grade_verified(payload, {"p1": ["1", "2", "3", "4"]}) is True
    assert domain.grade_verified(payload, {"p1": "1,2,3"}) is False
    tf4 = generate("tf4", 0)
    assert domain.grade_verified(tf4, {"p1": "X"}) is True
    assert domain.grade_verified(tf4, {"p1": "O"}) is False


def test_unknown_source_and_changed_identity_are_rejected():
    with pytest.raises(ValueError):
        domain.build_source(seed=0, domain_operation="elective_a1_u03_ex1", constraints={"source_id": 2102273 + 100})
    payload = generate("pr18", 0)
    changed = copy.deepcopy(payload)
    changed["source_anchor_id"] = "general_elective_math_a_upper_section_in_class_practice_019_038"
    with pytest.raises(ValueError):
        domain.grade_verified(changed, answers(payload))


@pytest.mark.parametrize("pin", SOURCES, ids=lambda pin: "%d-%s" % (pin["source_order"], pin["builder_key"]))
@pytest.mark.parametrize("seed", [0, 7])
def test_repeated_generation_returns_the_same_payload_and_requested_seed(pin, seed):
    first = generate(pin, seed)
    repeat = generate(pin, seed)
    assert json.dumps(first, sort_keys=True, default=str) == json.dumps(repeat, sort_keys=True, default=str)
    assert first["seed"] == seed and repeat["seed"] == seed


def test_candidate_files_use_lf_and_remain_unapproved():
    package = domain.PACKAGE
    for path in package.rglob("*"):
        if path.is_file() and path.suffix in {".py", ".json"} and "__pycache__" not in path.parts:
            assert b"\r\n" not in path.read_bytes(), path
    assert sha256((package / "verified-stage1.json").read_bytes()).hexdigest() == PINS["stage1_snapshot_sha256"]
    assert PINS["publication_status"] == "review_candidate_not_released"
    assert COVERAGE["runtime_enabled"] is False
    assert COVERAGE["status"] == "candidate_unpublished"


def test_candidate_python_sources_compile_on_python_311():
    import ast
    import sys

    assert sys.version_info[:2] == (3, 11)
    paths = [
        *ROOT.glob("agent_domains_candidate/elective_a1_u03_differentiation/*.py"),
        *domain.PACKAGE.rglob("*.py"),
        ROOT / "core/elective_a1_u03_candidate_runtime.py",
    ]
    for path in paths:
        source = path.read_text(encoding="utf-8")
        ast.parse(source, filename=str(path), feature_version=(3, 11))
        compile(source, str(path), "exec")
