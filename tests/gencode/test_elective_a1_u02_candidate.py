"""Candidate checks for elective mathematics A upper unit 2."""
import base64
import copy
import json
import re
import sqlite3
from collections import Counter
from hashlib import sha256
from pathlib import Path

import pytest
import sympy as sp

from core.domain.promoted.elective_a1_u02_function_limits import domain
from core.domain.promoted.elective_a1_u02_function_limits.candidates import checkers

PINS = domain.PINS
SOURCES = sorted(PINS["sources"].values(), key=lambda item: item["source_order"])
BY_KEY = {pin["builder_key"]: pin for pin in SOURCES}
ISOLATED_DB = Path(r"C:/Users/yehiv/AppData/Local/Temp/mathb-elective-a1-u02-stage1-20261222/instance/kumon_math.db")
PRODUCTION_DB = Path(r"C:/Projects/Mathproject_tvet_mathB/instance/kumon_math.db")
COVERAGE = json.loads(
    (Path(__file__).resolve().parents[2] / "configs/general_high_elective_a1_u02_candidate_coverage.json").read_text(encoding="utf-8")
)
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


def test_source_scope_counts_and_groups():
    assert PINS["volume"] == "選修數學甲(上)"
    assert PINS["chapter"] == "單元2 函數與函數的極限"
    assert PINS["human_review"] == "not_approved"
    assert len(SOURCES) == 55
    assert [pin["source_order"] for pin in SOURCES] == list(range(1, 56))
    assert Counter(pin["problem_type"] for pin in SOURCES) == {
        "textbook_example": 17,
        "in_class_practice": 18,
        "chapter_exercise": 4,
        "basic_exercise": 12,
        "advanced_exercise": 4,
    }
    assert Counter(pin["skill"] for pin in SOURCES) == {
        "gh_FunctionConcept": 9,
        "gh_FunctionOperations": 11,
        "gh_FunctionLimits": 8,
        "gh_PropertiesOfLimits": 20,
        "gh_ContinuousFunctions": 7,
    }
    assert len({pin["anchor_id"] for pin in SOURCES}) == 55
    groups = [
        spec
        for skill in COVERAGE["skills"].values()
        for stage in ("basic", "advanced")
        for spec in skill[stage].values()
    ]
    assert len(groups) == COVERAGE["learning_group_count"] == 18
    assert sum(len(spec["source_keys"]) for spec in groups) == 35
    assert len(COVERAGE["worksheet"]) == 20
    assert [slot["source_order"] for slot in COVERAGE["worksheet"]] == list(range(36, 56))
    assert sum(len(pin["figure_sha256"]) for pin in SOURCES) == 2
    assert "anchor_id" in PINS["identity_note"]


@pytest.mark.skipif(not ISOLATED_DB.is_file(), reason="isolated U2 database unavailable")
def test_snapshot_matches_isolated_import_by_anchor():
    snapshot = domain._snapshot()
    connection = sqlite3.connect(f"file:{ISOLATED_DB.as_posix()}?mode=ro", uri=True)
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
    assert len(imported) == 55
    mapping = json.loads(
        (Path(__file__).resolve().parents[2] / "reports/elective_a1_u01_u02_release/u02-formal-anchor-id-map.json")
        .read_text(encoding="utf-8")
    )
    formal_ids = {item["anchor_id"]: item["formal_id"] for item in mapping}
    isolated_ids = {item["anchor_id"]: item["isolated_id"] for item in mapping}
    for item in mapping:
        assert item["stem_sha256"] == item["isolated_stem_sha256"]
        assert item["solution_sha256"] == item["isolated_solution_sha256"]
    assert {anchor: row["id"] for anchor, row in imported.items()} == isolated_ids
    for row in snapshot["rows"]:
        saved = imported[row["anchor_id"]]
        assert row["id"] == formal_ids[row["anchor_id"]]
        assert saved["skill_id"] == row["skill_id"]
        assert saved["problem_type"] == row["problem_type"]
        assert saved["problem_text"] == row["problem_text"]
        assert (saved["detailed_solution"] or "") == (row["detailed_solution"] or "")
        assert saved["source_description"] == row["source_description"]


@pytest.mark.skipif(not PRODUCTION_DB.is_file(), reason="production database unavailable")
def test_production_unit_2_has_released_rows():
    connection = sqlite3.connect(f"file:{PRODUCTION_DB.as_posix()}?mode=ro", uri=True)
    try:
        rows = connection.execute(
            "select id, notes from textbook_examples where source_curriculum=? and source_volume=? and source_chapter=?",
            (PINS["curriculum"], PINS["volume"], PINS["chapter"]),
        ).fetchall()
        old = connection.execute("select count(*) from textbook_examples where id between 2877 and 2926").fetchone()[0]
    finally:
        connection.close()
    assert len(rows) == 55
    assert old == 0
    formal = {(json.loads(notes or "{}").get("question_anchor") or {}).get("anchor_id"): row_id for row_id, notes in rows}
    for row in domain._snapshot()["rows"]:
        assert formal[row["anchor_id"]] == row["id"]


@pytest.mark.parametrize("pin", SOURCES, ids=lambda pin: f"{pin['source_order']}-{pin['builder_key']}")
@pytest.mark.parametrize("seed", range(20))
def test_twenty_seeds_grading_and_original_retention(pin, seed):
    payload = generate(pin, seed)
    assert payload["publication_status"] == "review_candidate_not_released"
    assert payload["human_review"] == "not_approved"
    assert payload["source_anchor_id"] == pin["anchor_id"]
    assert payload["question_text"].strip()
    text = payload["question_text"] + "\n" + payload["detailed_solution"]
    assert not re.search(r"\\t(?![a-zA-Z])", text)
    assert "\t" not in payload["detailed_solution"]
    assert text.count(r"\(") == text.count(r"\)"), pin["builder_key"]
    assert "oo)" not in json.dumps(answers(payload), ensure_ascii=False)
    if pin["ungraded_self_study"]:
        assert payload["graded"] is False
        assert payload["check_mode"] == "ungraded_self_study"
        assert domain.grade_verified(payload, {}) is None
    else:
        expected = answers(payload)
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
    if pin["builder_key"] in {"ex1", "ex2", "ex6", "ex7", "ex8", "ex9", "ex15", "ex16"}:
        assert bool(payload.get("reference_image")) is (seed == 0)


ORIGINAL = {
    "ex1": {"domain": r"\{x\in\mathbb{R}\mid x\ne 0\}", "range": r"\{1,-1\}"},
    "pr1": {"domain": r"\mathbb{R}", "range": r"[0,\infty)"},
    "ex2": {"domain": r"\mathbb{R}", "range": r"\mathbb{Z}"},
    "ex3": {"p1": "90", "p2": "1250", "p3": "17650"},
    "pr3": {"p1": "50", "p2": "40"},
    "pr4": {"choice": "1,2,3"},
    "ex4": {
        "p1_expr": r"\sqrt{x}+\sqrt{1-x}", "p1_domain": "[0,1]",
        "p2_expr": r"\sqrt{x}-\sqrt{1-x}", "p2_domain": "[0,1]",
        "p3_expr": r"\sqrt{x}\sqrt{1-x}", "p3_domain": "[0,1]",
        "p4_expr": r"\frac{\sqrt{x}}{\sqrt{1-x}}", "p4_domain": "[0,1)",
    },
    "pr5": {"p1_expr": "x^2+x-6", "p1_domain": r"\mathbb{R}", "p2_expr": "x+2", "p2_domain": r"x\ne 2"},
    "ex5": {"p1": "x", "p2": "x"},
    "pr6": {"p1": "x^2+x-2", "p2": "x^2-5x+7"},
    "ex6": {"exists": "有", "inverse": "-2x+2"},
    "pr7": {"exists": "有", "inverse": "x/2"},
    "ex7": {"limit": "4"},
    "pr8": {"limit": "3"},
    "ex8": {"p1": "2", "p2": "不相等"},
    "pr9": {"p1": "2", "p2": "相等"},
    "ex9": {"right": "1", "left": "-1", "exists": "不存在"},
    "pr10": {"p1": "2", "p2": "1", "p3": "不存在"},
    "ex10": {"p1": "6", "p2": "5/3", "p3": "1"},
    "pr11": {"p1": "1", "p2": "3", "p3": "-3/2"},
    "ex11": {"p1": "1", "p2": "不存在"},
    "pr12": {"p1": "4", "p2": "不存在"},
    "ex12": {"limit": "2"},
    "pr13": {"limit": "2"},
    "ex13": {"p1": "-2", "p2": "3"},
    "pr14": {"p1": "4", "p2": "-2/3"},
    "ex14": {"a": "5", "b": "-6"},
    "pr15": {"a": "3", "b": "-1"},
    "ex15": {"limit": "0"},
    "pr16": {"limit": "0"},
    "ex16": {"a": "2"},
    "pr17": {"a": "3"},
    "tf1": {"choice": "×"},
    "tf2": {"choice": "○"},
    "tf3": {"choice": "×"},
    "tf4": {"choice": "○"},
    "basic1": {
        "p1_domain": r"\mathbb{R}", "p1_range": "[-1,1]",
        "p2_domain": r"\mathbb{R}", "p2_range": r"[3,\infty)",
        "p3_domain": "[-3,3]", "p3_range": "[0,3]",
    },
    "basic2": {"p1": "2", "p2": "9"},
    "basic3": {"p1_expr": r"x+2-\sqrt{3-x}", "p1_domain": r"x\le 3", "p2_expr": r"\frac{x+2}{\sqrt{3-x}}", "p2_domain": "x<3"},
    "basic4": {"p1": "(2x+3)^2+1", "p2": "2x^2+5"},
    "basic5": {"exists": "有", "inverse": "2x-2"},
    "basic6": {"choice": "1"},
    "basic7": {"p1": "-1", "p2": "-1", "p3": "0"},
    "basic8": {"p1": "-1/2", "p2": "不存在", "p3": "1/2", "p4": "-2/3"},
    "basic9": {"p1": "-2", "p2": "-3"},
    "basic10": {"limit": "0"},
    "basic11": {"a": "8"},
    "adv13": {"choice": "1,3,5"},
    "adv14": {"a": "-3", "b": "2"},
    "adv15": {"f": "(x-1)(x-2)(3x-4)"},
    "adv16": {"p1": "0", "p2": "3"},
}


@pytest.mark.parametrize("key", sorted(ORIGINAL))
def test_original_answers_match_independent_calculation(key):
    payload = generate(key, 0)
    assert domain.grade_verified(payload, ORIGINAL[key]) is True, (key, answers(payload))


def test_set_interval_and_symbol_keyboard_equivalence():
    cases = [
        (r"\{x\in\mathbb{R}\mid x\ne 0\}", [r"x\ne 0", "x != 0", r"\mathbb{R}\setminus\{0\}", r"(-\infty,0)\cup(0,\infty)", "R-{0}"]),
        (r"\mathbb{R}", ["R", "ℝ", r"(-\infty,\infty)", "所有實數"]),
        (r"\mathbb{Z}", ["Z", "ℤ", "所有整數"]),
        (r"[0,\infty)", [r"[0,\infty)", "[0,oo)", r"x\ge 0", "x>=0"]),
        ("[-1,1]", [r"-1\le x\le 1", "[-1, 1]"]),
        (r"[3,\infty)", [r"x\ge 3", "[3,∞)"]),
        (r"x\ne 2", ["x != 2", r"\mathbb{R}\setminus\{2\}"]),
        ("x < 3", [r"x<3", r"(-\infty,3)"]),
        (r"\{1,-1\}", ["{-1,1}", "1,-1", "1 或 -1"]),
    ]
    for expected, accepted in cases:
        for value in accepted:
            assert checkers.check_set(value, expected), (value, expected)
    rejected = [
        (r"\{x\in\mathbb{R}\mid x\ne 0\}", r"\mathbb{R}"),
        (r"[0,\infty)", r"(0,\infty)"),
        ("[-1,1]", "(-1,1)"),
        ("x < 3", r"x\le 3"),
        (r"\{1,-1\}", "{1}"),
        (r"\mathbb{Z}", r"\mathbb{R}"),
    ]
    for expected, value in rejected:
        assert not checkers.check_set(value, expected), (value, expected)


def test_absolute_value_expression_and_existence_words():
    payload = generate("adv16", 0)
    assert domain.grade_verified(payload, {"p1": "0", "p2": "3"}) is True
    assert checkers.equivalent(r"\left|x\right|+1", "1+Abs(x)")
    assert checkers.equivalent("|x|+1", "Abs(x)+1")
    ex9 = generate("ex9", 0)
    assert domain.grade_verified(ex9, {"right": "1", "left": "-1", "exists": "不存在"}) is True
    assert domain.grade_verified(ex9, {"right": "1", "left": "-1", "exists": "存在"}) is False
    assert domain.grade_verified(ex9, {"right": "-1", "left": "1", "exists": "不存在"}) is False
    ex6 = generate("ex6", 0)
    assert domain.grade_verified(ex6, {"exists": "有", "inverse": "g(x)=2-2x"}) is True
    assert domain.grade_verified(ex6, {"exists": "沒有", "inverse": "2-2x"}) is False


def test_multi_choice_order_and_extra_options():
    for key, correct in (("pr4", "1,2,3"), ("adv13", "1,3,5")):
        payload = generate(key, 0)
        field = next(iter(answers(payload)))
        reversed_choice = ",".join(reversed(correct.split(",")))
        assert domain.grade_verified(payload, {field: reversed_choice}) is True
        assert domain.grade_verified(payload, {field: correct + ",4"}) is False
        assert domain.grade_verified(payload, {field: correct.split(",")[0]}) is False


def piecewise_rows(text):
    compact = re.sub(r"\s+", "", text).replace(r"\,", "").replace("，", "")
    body = compact.split(r"\begin{array}{l}", 1)[1].split(r"\end{array}", 1)[0]
    rows = []
    pending = ""
    pattern = r"(.+?)當\\?x(\{?\\ge\}?|\{?\\le\}?|>=|<=|>|=|<)(-?\d+)"
    for row in re.split(r"\\\\", body):
        row = row.strip("\\")
        if not row:
            continue
        if "當" not in row:
            pending = row
            continue
        if not row.startswith(tuple("0123456789-x+(")) and False:
            pass
        match = re.match(pattern, row)
        if match is None:
            match = re.match(pattern, pending + row)
        expr, relation, point = match.groups()
        relation = relation.replace("{", "").replace("}", "")
        relation = {r"\ge": ">=", r"\le": "<="}.get(relation, relation)
        expr = expr.strip("\\")
        rows.append((expr, relation, int(point)))
        pending = ""
    return rows


def _latex_to_expr(text):
    text = str(text).replace(" ", "")
    text = text.replace(r"\ ", "")
    text = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"((\1)/(\2))", text)
    text = text.replace(r"\left", "").replace(r"\right", "").replace(r"\cdot", "*")
    text = re.sub(r"\\sqrt\{([^{}]+)\}", r"sqrt(\1)", text)
    text = text.replace("^", "**")
    text = text.replace("{", "(").replace("}", ")")
    text = re.sub(r"(\d)\s*([a-z(])", r"\1*\2", text)
    text = re.sub(r"\)\s*\(", ")*(", text)
    text = re.sub(r"\)\s*([a-z(])", r")*\1", text)
    from sympy.parsing.sympy_parser import parse_expr

    return parse_expr(
        text,
        local_dict={"x": X, "sqrt": sp.sqrt},
        transformations=checkers.TRANSFORMS,
    )


@pytest.mark.parametrize("seed", range(20))
def test_independent_checks_for_piecewise_limits_continuity_composition_and_inverse(seed):
    # Piecewise limits and comparison with the function value.
    for key in ("ex8", "pr9"):
        payload = generate(key, seed)
        text = payload["question_text"]
        pieces = piecewise_rows(text)
        assert len(pieces) == 3, (key, seed, text)
        point = pieces[0][2]
        expressions = {relation: _latex_to_expr(expr) for expr, relation, _ in pieces}
        right = sp.limit(expressions[">"], X, point, dir="+")
        left = sp.limit(expressions["<"], X, point, dir="-")
        assert right == left
        got = answers(payload)
        assert sp.sympify(got["p1"]) == right
        assert got["p2"] == ("相等" if expressions["="] == right else "不相等")

    # One-sided limits of a piecewise function.
    payload = generate("pr10", seed)
    rows = {relation: (expr, point) for expr, relation, point in piecewise_rows(payload["question_text"])}
    point = rows[">"][1]
    right = sp.limit(_latex_to_expr(rows[">"][0]), X, point, dir="+")
    left = sp.limit(_latex_to_expr(rows["<"][0]), X, point, dir="-")
    got = answers(payload)
    assert checkers.parse_expression(got["p1"]) == right and checkers.parse_expression(got["p2"]) == left
    assert got["p3"] == ("存在" if right == left else "不存在")

    # Continuity determines the parameter.
    for key in ("ex16", "pr17", "basic11"):
        payload = generate(key, seed)
        rows = {relation: (expr, point) for expr, relation, point in piecewise_rows(payload["question_text"])}
        point = rows[">="][1]
        first = _latex_to_expr(rows[">="][0])
        a = sp.Symbol("a")
        second = rows["<"][0].replace("ax", "a*x")
        second_expr = sp.sympify(
            _latex_to_expr(second) if "a" not in second else re.sub(r"(\d)([ax])", r"\1*\2", second.replace("^", "**").replace("{", "(").replace("}", ")").replace("ax", "a*x")),
            locals={"x": X, "a": a},
        )
        solution = sp.solve(sp.Eq(second_expr.subs(X, point), first.subs(X, point)), a)
        assert checkers.parse_expression(answers(payload)["a"]) == solution[0], (key, seed, payload["question_text"])

    for key in ("ex5", "pr6", "basic4"):
        payload = generate(key, seed)
        text = re.sub(r"\s+", "", payload["question_text"])
        definitions = re.findall(r"([fg])\\left\(\{?x\}?\\right\)=(.+?)\\\)", text)
        functions = {name: checkers.parse_expression(expr) for name, expr in definitions}
        assert set(functions) == {"f", "g"}, (key, seed, text)
        got = answers(payload)
        assert sp.simplify(checkers.parse_expression(got["p1"]) - functions["g"].subs(X, functions["f"])) == 0, (key, seed)
        assert sp.simplify(checkers.parse_expression(got["p2"]) - functions["f"].subs(X, functions["g"])) == 0, (key, seed)

    for key in ("ex6", "pr7", "basic5"):
        payload = generate(key, seed)
        text = re.sub(r"\s+", "", payload["question_text"])
        match = re.search(r"f\\left\(\{?x\}?\\right\)=(.+?)\\\)", text)
        function = checkers.parse_expression(match.group(1))
        inverse = checkers.parse_expression(answers(payload)["inverse"])
        assert sp.simplify(function.subs(X, inverse) - X) == 0, (key, seed, text)
        assert sp.simplify(inverse.subs(X, function) - X) == 0, (key, seed, text)

    # Composition.
    for key in ("ex5", "pr6", "basic4"):
        payload = generate(key, seed)
        got = answers(payload)
        assert len(got) == 2

    # Inverse functions.
    for key in ("ex6", "pr7", "basic5"):
        payload = generate(key, seed)
        got = answers(payload)
        inverse = checkers.parse_expression(got["inverse"])
        assert got["exists"] == "有"
        assert inverse.has(X)


@pytest.mark.parametrize("seed", range(20))
def test_parameter_variants_have_unique_answers(seed):
    payload = generate("pr15", seed)
    got = answers(payload)
    text = payload["question_text"]
    point = int(re.search(r"x\\to\s*(-?\d+)", text).group(1))
    numerator = X**2 - 2 + sp.sympify(got["b"]) * X
    other = sp.sympify(got["a"])
    assert numerator.subs(X, point) == 0
    assert other != point
    limit = sp.limit(numerator / ((X - point) * (X - other)), X, point)
    stated_text = text.replace(" ", "").split(r"\right)}=", 1)[1].split(r"\)", 1)[0] if seed else "-3"
    stated = checkers.parse_expression(stated_text)
    assert stated != 0
    assert limit == stated, (seed, text, got, limit, stated, stated_text)
    assert limit != 0

    payload = generate("adv13", seed)
    assert answers(payload)["choice"] == "1,3,5"


def test_drawing_and_proof_questions_keep_originals_without_automatic_grading():
    for key in ("pr2", "ex17", "pr18", "basic12"):
        for seed in (0, 5, 19):
            payload = generate(key, seed)
            row, _pin = domain._resolve_source(BY_KEY[key]["id"])
            assert payload["question_text"] == row["problem_text"]
            assert payload["graded"] is False
            assert payload["records_skill_mastery"] is False or payload["stage"] == "chapter_exercise"
            assert payload["detailed_solution"].strip()
    for key in ("ex1", "pr1", "ex2", "ex6", "pr7"):
        payload = generate(key, 7)
        row, _pin = domain._resolve_source(BY_KEY[key]["id"])
        assert payload["question_text"] == row["problem_text"]
        assert payload["drawing_question"] is True
        assert payload["drawing_graded"] is False
        assert payload["graded"] is True
        assert "作圖不自動評分" in payload["answer_instruction"]
    for key in ("basic2", "basic6"):
        payload = generate(key, 4)
        assert len(payload["figure_media"]) == 1


def test_unknown_source_and_changed_identity_are_rejected():
    with pytest.raises(ValueError):
        domain.build_source(seed=0, domain_operation="elective_a1_u02_ex1", constraints={"source_id": 2877})
    payload = generate("ex7", 0)
    changed = copy.deepcopy(payload)
    changed["source_anchor_id"] = "general_elective_math_a_upper_section_example_001_001"
    with pytest.raises(ValueError):
        domain.grade_verified(changed, answers(payload))


def test_candidate_files_use_lf_and_remain_unapproved():
    package = domain.PACKAGE
    for path in package.rglob("*"):
        if path.is_file() and path.suffix in {".py", ".json"} and "__pycache__" not in path.parts:
            assert b"\r\n" not in path.read_bytes(), path
    assert PINS["publication_status"] == "review_candidate_not_released"
    assert COVERAGE["runtime_enabled"] is False
