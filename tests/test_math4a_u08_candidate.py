"""Source-bound Math4A unit 8 candidate checks."""
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re

import pytest

from agent_domains_candidate.math4a_u08_linear_systems import source_contracts as src
from agent_domains_candidate.math4a_u08_linear_systems.algebra import classify, rank, solution
from agent_domains_candidate.math4a_u08_linear_systems.binding import ReviewedBinding, student_view
from agent_domains_candidate.math4a_u08_linear_systems.checkers import check_family, grade_details

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance/u08_verified_source/verified-stage1.json"
EXPECTED_SHA = "e808384dcefc4f74a4dace9f3b23f7e9ac0a077d855d58c214b7c8fc9fa481dc"
FIGURE_SHA = "91ba9d9ccc817b74b45567d7004343c701eb091cccd57dc180e1e94adabdc9cf"
COVERAGE = json.loads((ROOT / "configs/general_high_math4a_u08_candidate_coverage.json").read_text(encoding="utf-8"))
SKILLS = {"gh_AdditionSubtractionEliminationMethod": 15, "gh_GaussianElimination": 16}
ORDER = [
    2102000, 2102005, 2102001, 2102006, 2102002, 2102007, 2102003, 2102008, 2102004, 2102009,
    2102020, 2102015, 2102021, 2102016, 2102022, 2102017, 2102023, 2102018, 2102024, 2102019,
    2102025, 2102010, 2102011, 2102026, 2102012, 2102013, 2102027, 2102028, 2102029, 2102030, 2102014,
]
ORACLE = {
    "ex1": {"x": "1", "y": "2", "z": "4"},
    "pr1": {"x": "2", "y": "-2", "z": "3"},
    "ex2": {"status": "無解"},
    "pr2": {"status": "無解"},
    "ex3": {"x": "-t", "y": "-3+t", "z": "t"},
    "pr3": {"x": "1+1/3t", "y": "2+1/3t", "z": "t"},
    "ex4": {"a": "3", "b": "-11", "c": "13"},
    "pr4": {"d": "1", "e": "0", "f": "-3"},
    "ex5": {"single": "19", "double": "12", "triple": "19"},
    "pr5": {"money": "116", "apple": "20", "guava": "12"},
    "pr6": {
        "m1_r1c1": "3", "m1_r1c2": "-2", "m1_r1c3": "1", "m1_r1c4": "2",
        "m1_r2c1": "5", "m1_r2c2": "2", "m1_r2c3": "-1", "m1_r2c4": "6",
        "m1_r3c1": "1", "m1_r3c2": "0", "m1_r3c3": "1", "m1_r3c4": "4",
        "eq2_r1": "x-2y+5z=7", "eq2_r2": "2x+y=4", "eq2_r3": "3y-z=-6",
    },
    "ex6": {"x": "1/6", "y": "1/2", "z": "1/3"},
    "pr7": {"x": "2", "y": "-1", "z": "1"},
    "ex7": {"status": "無解"},
    "pr8": {"status": "無解"},
    "ex8": {"x": "-2", "y": "3+2t", "z": "t"},
    "pr9": {"x": "1+2t", "y": "3t", "z": "t"},
    "ex9": {"critical": "1", "other": "a≠1 時無解", "inf_x": "5-9t", "inf_y": "-1+4t", "inf_z": "t"},
    "pr10": {"a": "1"},
    "ex10": {"x": "1/2", "y": "1", "z": "1/3"},
    "pr11": {"x": "11/15", "y": "4/3", "z": "3/5"},
    "tf1": {"truth": "○"},
    "tf2": {"truth": "×"},
    "tf3": {"truth": "○"},
    "q1": {
        "p1_x": "1", "p1_y": "2", "p1_z": "3", "p2_status": "無解",
        "p3_x": "-2-2/3t", "p3_y": "2-2/3t", "p3_z": "t",
    },
    "q2": {"a": "1", "b": "1", "c": "6"},
    "q3": {"p1_x": "1", "p1_y": "1", "p1_z": "2", "p2_status": "無解"},
    "q4": {"k": "5"},
    "q5": {"a": "2", "b": "1"},
    "q6": {"a": "-1", "b": "9"},
    "q7": {"days": "20"},
}
EXPECTED_KIND = {
    "ex1": "unique", "pr1": "unique", "ex2": "none", "pr2": "none",
    "ex3": "infinite", "pr3": "infinite", "ex6": "unique", "pr7": "unique",
    "ex7": "none", "pr8": "none", "ex8": "infinite", "pr9": "infinite",
}


@pytest.fixture(scope="module")
def binding():
    if not SNAPSHOT.exists():
        pytest.skip("verified Stage 1 snapshot is local and is not committed")
    return ReviewedBinding(SNAPSHOT, expected_sha256=EXPECTED_SHA)


def _systems(question):
    found = []
    for part in question["answer_contract"]["parts"]:
        if part.get("system") and part["system"] not in found:
            found.append(part["system"])
    for system in (question.get("generation_details") or {}).get("systems") or []:
        if system not in found:
            found.append(system)
    return found


def test_snapshot_hash_scope_sources_and_figure(binding):
    assert sha256(SNAPSHOT.read_bytes()).hexdigest() == EXPECTED_SHA
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    assert (snapshot["curriculum"], snapshot["volume"], snapshot["chapter"], snapshot["section"]) == (
        "general", "數學4A", "單元8 三元一次聯立方程式", "8.三元一次聯立方程式")
    assert len(src.ORDER) == len(snapshot["rows"]) == 31
    assert [row["id"] for row in snapshot["rows"]] == ORDER
    images = [image for row in snapshot["rows"] for image in row["images"]]
    assert [image["sha256"] for image in images] == [FIGURE_SHA]
    assert sha256((SNAPSHOT.parent / images[0]["file"]).read_bytes()).hexdigest() == FIGURE_SHA
    counts = {}
    for key in src.ORDER:
        skill = COVERAGE["sources"][key]["skill_id"]
        counts[skill] = counts.get(skill, 0) + 1
    assert counts == SKILLS
    assert len([key for key in src.ORDER if key.startswith("ex")]) == 10
    assert len([key for key in src.ORDER if key.startswith("pr")]) == 11
    assert len([key for key in src.ORDER if key.startswith("tf")]) == 3
    assert len([key for key in src.ORDER if key.startswith("q")]) == 7
    assert [slot["example"] for slot in COVERAGE["worksheet"]] == ORDER[21:]
    assert all(slot.get("records_skill_mastery") is False for slot in COVERAGE["worksheet"])


def test_original_questions_match_reviewed_answers(binding):
    for key, expected in ORACLE.items():
        question = binding.build_local(key, 0)
        assert grade_details(question, question["answer"])[0] is True, key
        assert grade_details(question, expected)[0] is True, (key, question["answer"])
        assert grade_details(question, "not an answer")[0] is False, key
        assert len(question["tutor_hints"]) == 3
        view = student_view(question)
        assert {"answer", "correct_answer", "display_answer", "generation_details"}.isdisjoint(view)
        for part in view["answer_contract"]["parts"]:
            assert {"answer", "system", "equation", "solution_kind", "condition_value"}.isdisjoint(part), (key, part)


def test_forty_seeds_grade_and_preserve_solution_types(binding):
    for key in src.ORDER:
        kinds = set()
        for seed in range(40):
            question = binding.build_local(key, seed)
            assert grade_details(question, question["answer"])[0] is True, (key, seed)
            assert grade_details(question, {})[0] is False, (key, seed)
            systems = _systems(question)
            for system in systems:
                kind = classify(system)
                kinds.add(kind)
                coefficient_rank = rank([row[:3] for row in system])
                augmented_rank = rank(system)
                if kind == "none":
                    assert coefficient_rank < augmented_rank
                else:
                    assert coefficient_rank == augmented_rank
                if kind == "unique":
                    assert coefficient_rank == 3
            if key in EXPECTED_KIND and systems:
                assert classify(systems[0]) == EXPECTED_KIND[key], (key, seed, systems[0])
            if key in {"ex3", "pr3", "ex8", "pr9", "q1"}:
                assert "t∈ℝ" in question["question_text"] or "t∈ℝ" in str(question.get("answer_instruction"))
        if key in EXPECTED_KIND:
            assert EXPECTED_KIND[key] in kinds, (key, kinds)


def test_equivalent_parameter_families_and_rejected_partial_answers(binding):
    question = binding.build_local("q1", 0)
    base = dict(question["answer"])
    accepted = [
        ("-2-2/3t", "2-2/3t", "t"),
        ("-2-\\frac{2}{3}t", "2-\\frac{2}{3}t", "t"),
        ("-4-2/3s", "-2/3s", "s+3"),
        ("-2+2u", "2+2u", "-3u"),
        ("x=-2-2/3t, t∈ℝ", "y=2-2/3t, t∈ℝ", "z=t, t∈ℝ"),
    ]
    for x, y, z in accepted:
        answer = dict(base, p3_x=x, p3_y=y, p3_z=z)
        assert grade_details(question, answer)[0] is True, (x, y, z)
    rejected = [
        ("-2", "2", "0"),
        ("-2-2/3t", "2+2/3t", "t"),
        ("-2-2/3t", "2-2/3t", ""),
        ("無窮多組解", "無窮多組解", "無窮多組解"),
        ("-2-2/3t", "2-2/3s", "t"),
        ("-2-2/3t", "2-2/3t", "t, t>0"),
        ("-2-0t", "2-0t", "0t"),
    ]
    for x, y, z in rejected:
        answer = dict(base, p3_x=x, p3_y=y, p3_z=z)
        assert grade_details(question, answer)[0] is False, (x, y, z)
    for seed in range(40):
        for key in ("ex3", "pr3", "ex8", "pr9"):
            variant = binding.build_local(key, seed)
            system = next(part["system"] for part in variant["answer_contract"]["parts"] if part.get("system"))
            kind, (point, direction) = solution(system)
            assert kind == "infinite"
            shifted = [
                f"{point[i] + 3 * direction[i]}+({-2 * direction[i]})*u"
                for i in range(3)
            ]
            assert check_family(shifted, system), (key, seed, shifted)
            assert not check_family([str(value) for value in point], system)
            assert not check_family([
                f"{point[i]}+(0)*t" for i in range(3)
            ], system)


def test_multipart_missing_and_no_solution_menu(binding):
    q1 = binding.build_local("q1", 0)
    answer = dict(q1["answer"])
    answer["p3_z"] = ""
    ok, details = grade_details(q1, answer)
    assert ok is False
    assert {item["key"]: item["reason"] for item in details}["p3_z"] == "missing_part"
    answer = dict(q1["answer"])
    answer["p1_x"] = ""
    ok, details = grade_details(q1, answer)
    reasons = {item["key"]: item["reason"] for item in details}
    assert ok is False and reasons["p1_x"] == "missing_part"
    answer = dict(q1["answer"])
    answer.update(p2_status="", p2_x="", p2_y="", p2_z="")
    ok, details = grade_details(q1, answer)
    assert ok is False
    assert {item["key"]: item["reason"] for item in details}["p2_status"] == "missing_part"
    answer = dict(q1["answer"])
    answer["p2_status"] = "有解"
    answer.update(p2_x="1", p2_y="1", p2_z="1")
    assert grade_details(q1, answer)[0] is False
    answer = dict(q1["answer"])
    answer["p3_x"] = "-2"
    answer["p3_y"] = "2"
    answer["p3_z"] = "0"
    assert grade_details(q1, answer)[0] is False

    q3 = binding.build_local("q3", 0)
    assert grade_details(q3, q3["answer"])[0] is True
    answer = dict(q3["answer"])
    answer.update(p2_status="", p2_x="無解", p2_y="", p2_z="")
    assert grade_details(q3, answer)[0] is True
    answer = dict(q3["answer"])
    answer["p1_z"] = ""
    ok, details = grade_details(q3, answer)
    assert ok is False
    assert {item["key"]: item["reason"] for item in details}["p1_z"] == "missing_part"
    assert grade_details(q3, {"p1_status": "有解", "p2_status": "無解"})[0] is False

    none = binding.build_local("ex2", 0)
    assert grade_details(none, {"status": "無解"})[0] is True
    assert grade_details(none, {"x": "無解"})[0] is True
    assert grade_details(none, {"status": "有解", "x": "0", "y": "0", "z": "0"})[0] is False


def test_conversion_table_keeps_both_directions_zero_coefficients_and_indices(binding):
    question = binding.build_local("pr6", 0)
    assert question["answer_type"] == "table_fill"
    assert question["answer_contract"]["ui_contract"]["inline_table_inputs"] is True
    table = question["table_data"]
    assert table["headers"][2:] == ["第1行（x 的係數）", "第2行（y 的係數）", "第3行（z 的係數）", "第4行（常數項）"]
    assert table["row_index_meaning"] == "列" and table["column_index_meaning"] == "行"
    rows = table["visible_table"]
    assert [row[1] for row in rows[:3]] == [r"\(3x-2y+z=2\)", r"\(5x+2y-z=6\)", r"\(x+z=4\)"]
    assert all(cell == "" for row in rows[:3] for cell in row[2:])
    assert [row[2:] for row in rows[3:]] == [["1", "-2", "5", "7"], ["2", "1", "0", "4"], ["0", "3", "-1", "-6"]]
    assert all(row[1] == "" for row in rows[3:])
    blanks = {cell["field_key"]: cell for cell in table["blank_cells"]}
    assert len(blanks) == 15
    assert blanks["m1_r3c2"]["row"] == 2 and blanks["m1_r3c2"]["col"] == 3
    assert question["answer"]["m1_r3c2"] == "0"
    for seed in range(40):
        variant = binding.build_local("pr6", seed)
        answer = variant["answer"]
        assert "0" in [answer[f"m1_r{r}c{c}"] for r in range(1, 4) for c in range(1, 4)]
        assert grade_details(variant, answer)[0] is True
        missing = dict(answer, m1_r3c2="")
        ok, details = grade_details(variant, missing)
        assert ok is False
        assert {item["key"]: item["reason"] for item in details}["m1_r3c2"] == "missing_part"
        wrong = dict(answer, m1_r3c2="1")
        ok, details = grade_details(variant, wrong)
        assert ok is False
        assert {item["key"]: item["reason"] for item in details}["m1_r3c2"] == "incorrect"
        equivalent = dict(answer, eq2_r1="2*(" + answer["eq2_r1"].split("=")[0] + ")=2*(" + answer["eq2_r1"].split("=")[1] + ")")
        assert grade_details(variant, equivalent)[0] is True
        changed = dict(answer, eq2_r2=answer["eq2_r2"].rsplit("=", 1)[0] + "=99")
        assert grade_details(variant, changed)[0] is False


def test_ice_cream_figure_prices_and_integer_applications(binding):
    for seed in range(40):
        question = binding.build_local("ex5", seed)
        assert question["generation_details"]["prices"] == [30, 50, 60]
        assert len(question["figure_media"]) == 1
        assert question["figure_media"][0]["sha256"] == FIGURE_SHA
        assert question["visual_spec"]["placement"] == "stem_with_handwriting"
        assert question["visual_spec"]["handwriting_allowed"] is True
        counts = [Fraction(question["answer"][key]) for key in ("single", "double", "triple")]
        assert all(value.denominator == 1 and value >= 0 for value in counts)
        balls = [int(value) for value in re.findall(r"限量 \\\((\d+)\\\) 球", question["question_text"])]
        assert balls and balls[0] == sum(counts[i] * (i + 1) for i in range(3))
        assert 30 * counts[0] + 50 * counts[1] + 60 * counts[2] == int(
            re.search(r"總收入為 \\\((\d+)\\\)", question["question_text"]).group(1)
        )
        production = binding.build_local("q7", seed)
        rates = production["generation_details"]["rates"]
        days = Fraction(production["answer"]["days"])
        assert all(isinstance(rate, int) and rate > 0 for rate in rates)
        assert days.denominator == 1 and days > 0
        if seed == 0:
            assert rates == [1200, 600, 200] and days == 20


def test_parameter_discussion_vector_and_echelon_variants(binding):
    question = binding.build_local("ex9", 0)
    assert question["answer"]["critical"] == "1"
    assert grade_details(question, dict(question["answer"], inf_x="5", inf_y="-1", inf_z="0"))[0] is False
    for seed in range(40):
        variant = binding.build_local("ex9", seed)
        critical = variant["answer"]["critical"]
        assert grade_details(variant, variant["answer"])[0] is True
        assert all(f"a={critical}" not in part["label"] for part in student_view(variant)["answer_contract"]["parts"])
        assert grade_details(variant, dict(variant["answer"], other=f"a≠{critical} 時恰有一組解"))[0] is False
        q5 = binding.build_local("q5", seed)
        assert "0 & 1 & 1 & a" in q5["question_text"]
        assert grade_details(q5, q5["answer"])[0] is True
    vector = binding.build_local("ex10", 0)
    assert "線性組合" in vector["question_text"]
    assert grade_details(vector, {"x": "1/2", "y": "1", "z": "1/3"})[0] is True
    assert grade_details(binding.build_local("pr11", 0), {"x": "11/15", "y": "4/3", "z": "3/5"})[0] is True


def test_hints_do_not_reveal_answers_and_operations_stay_distinct(binding):
    operations = {COVERAGE["sources"][key]["operation"] for key in src.ORDER}
    assert len(operations) == 25
    for name in (
        "elimination_unique_solution", "elimination_no_solution", "elimination_infinite_solution_family",
        "gaussian_unique_solution", "gaussian_no_solution", "gaussian_infinite_solution_family",
        "equations_and_augmented_matrix_conversion", "parameter_discussion_of_solution_cases",
        "parameter_for_infinitely_many_solutions", "vector_linear_combination_expression",
        "vector_linear_combination_coefficients",
    ):
        assert f"m4a_u08_{name}" in operations
    for key in src.ORDER:
        question = binding.build_local(key, 0)
        hints = question["tutor_hints"]
        assert len(hints) == 3 and len(set(hints)) == 3
        assert question["handwriting_hints"] == hints
        for value in question["answer"].values():
            if isinstance(value, str) and re.fullmatch(r"-?\d+/\d+", value):
                assert all(value not in hint for hint in hints), (key, value)


def test_python_syntax_promoted_copy_and_lf_bytes():
    candidate = ROOT / "agent_domains_candidate/math4a_u08_linear_systems"
    promoted = ROOT / "core/domain/promoted/math4a_u08_linear_systems/candidates"
    for name in ("algebra.py", "checkers.py", "safe_math.py", "source_contracts.py", "__init__.py"):
        assert (candidate / name).read_bytes() == (promoted / name).read_bytes(), name
    for path in list(candidate.glob("*.py")) + [p for p in (ROOT / "core/domain/promoted/math4a_u08_linear_systems").rglob("*") if p.is_file() and "__pycache__" not in p.parts]:
        assert b"\r\n" not in path.read_bytes(), path
        if path.suffix == ".py":
            compile(path.read_text(encoding="utf-8"), str(path), "exec")
            text = path.read_text(encoding="utf-8")
            assert not re.search(r"(?<![\w.])eval\s*\(", text)
            assert not re.search(r"(?<![\w.])exec\s*\(", text)
            assert "sympify(" not in text

def test_q4_symbolic_coefficient_has_exactly_one_singular_value(binding):
    from sympy import Matrix, symbols, linear_eq_to_matrix, solve, sympify
    x, y, z, k = symbols("x y z k")
    for seed in range(100):
        payload = binding.build_local("q4", seed)
        assert payload["question_text"].count("kz") == 1
        body, = re.findall(r"\\begin\{array\}\{l\}(.*?)\\end\{array\}",payload["question_text"],re.S)
        equations = []
        for row in body.split(r"\\"):
            lhs,rhs = row.split("=")
            lhs = re.sub(r"(?<=[0-9k])(?=[xyz])","*",lhs)
            equations.append(sympify(lhs) - sympify(rhs))
        A,d = linear_eq_to_matrix(equations,(x,y,z))
        roots=solve(A.det(),k)
        assert len(roots)==1, (seed,payload["question_text"])
        matrix=A.subs(k,roots[0])
        assert matrix.rank()<matrix.row_join(d).rank(),seed


def test_q6_and_true_false_generators_do_not_have_fixed_answers(binding):
    assert len({binding.build_local("q6",seed)["answer"]["a"] for seed in range(1,41)})>4
    for key in ("tf1","tf2"):
        assert {binding.build_local(key,seed)["answer"]["truth"] for seed in range(1,8)}=={"○","×"}


def test_ui_multipart_complete_respects_no_solution_branch():
    import shutil
    import subprocess
    node = shutil.which("node")
    if not node:
        pytest.skip("Node is not installed")
    html = (ROOT / "templates/index.html").read_text(encoding="utf8")
    start=html.index("        function math4AU08CompleteAnswer")
    end=html.index("        function renderSubquestionInputs",start)
    fn=html[start:end]
    snippet = """
const assert = require('node:assert/strict');
const isVerifiedMath4AU08Payload = p => p.verified;
const p = {
  verified: true,
  answer_contract: {parts: ['p1_status','p1_x','p1_y','p1_z','p2_status','p2_x','p2_y','p2_z','p3_status','p3_x','p3_y','p3_z'].map(key=>({key}))}
};
const answer = {p1_x:'1',p1_y:'0',p1_z:'3',p2_status:'無解',p3_x:'4-2*t',p3_y:'7-6*t',p3_z:'2*t+1'};
assert.equal(math4AU08CompleteAnswer(p, answer), true);
assert.equal(math4AU08CompleteAnswer(p, {...answer,p1_z:''}), false);
assert.equal(math4AU08CompleteAnswer(p, {...answer,p2_status:''}), false);
assert.equal(math4AU08CompleteAnswer(p, {...answer,p2_status:'有解'}), false);
assert.equal(math4AU08CompleteAnswer({...p,verified:false}, answer), false);
"""
    subprocess.run([node,"-e",fn+snippet],check=True,timeout=10,encoding="utf8")
