"""Source-bound Math4A unit 9 matrix-operation candidate checks."""
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

import pytest

from agent_domains_candidate.math4a_u09_matrix_operations import source_contracts as src
from agent_domains_candidate.math4a_u09_matrix_operations.algebra import (
    det2, equal, identity, inverse2, mul, parse_matrix_text, power, shape,
)
from agent_domains_candidate.math4a_u09_matrix_operations.binding import ReviewedBinding, student_view
from agent_domains_candidate.math4a_u09_matrix_operations.checkers import grade_details

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance/u09_verified_source/verified-stage1.json"
EXPECTED_SHA = "7003d55cae2b539883c63908263c6278cb611d4e3f1036ac7633a91664bffc91"
COVERAGE = json.loads((ROOT / "configs/general_high_math4a_u09_candidate_coverage.json").read_text(encoding="utf-8"))
SKILLS = {
    "gh_MatrixMeaningAndEquality": 7,
    "gh_MatrixAdditionSubtractionScalarMultiplication": 13,
    "gh_MatrixMultiplication": 19,
    "gh_InverseOfSecondOrderMatrix": 15,
}
ORDER = [
    2102033, 2102031, 2102034, 2102032, 2102035,
    2102038, 2102043, 2102039, 2102044, 2102040, 2102045, 2102041, 2102046, 2102042, 2102047,
    2102051, 2102058, 2102052, 2102059, 2102053, 2102060, 2102054, 2102061, 2102055, 2102062,
    2102056, 2102063, 2102057, 2102064,
    2102074, 2102071, 2102075, 2102072, 2102076, 2102073, 2102077,
    2102048, 2102065, 2102078,
    2102036, 2102037, 2102049, 2102050, 2102066, 2102067, 2102068, 2102079, 2102080,
    2102081, 2102082, 2102069, 2102070, 2102083, 2102084,
]


def cells(prefix, matrix):
    return {
        f"{prefix}_r{i + 1}_c{j + 1}": str(value)
        for i, row in enumerate(matrix)
        for j, value in enumerate(row)
    }


ORACLE = {
    "pr1": {"selection": "2,5"},
    "ex1": cells("A", [[1, 0, -1], [3, 2, 1]]),
    "pr2": cells("B", [[2, 3], [3, 4], [4, 5]]),
    "ex2": {"a": "5", "b": "-2", "c": "-4", "d": "2"},
    "pr3": {"a": "1", "b": "2", "c": "3", "d": "2"},
    "ex3": cells("AB", [[7, 3, 3], [5, 4, 1]]),
    "pr4": cells("BA", [[7, 3, 3], [5, 4, 1]]),
    "ex4": {**cells("AB_diff", [[-2, -2], [1, 3]]), **cells("BA_diff", [[2, 2], [-1, -3]])},
    "pr5": {**cells("AB_diff", [[-1, 5, -2], [1, -1, 3]]), **cells("BA_diff", [[1, -5, 2], [-1, 1, -3]])},
    "ex5": cells("X", [[1, 2], [-1, -5]]),
    "pr6": cells("X", [[3, 6], [6, 2], [5, 5]]),
    "ex6": {**cells("p1", [[-4, 0], [-6, -2]]), **cells("p2", [[4, -6], [13, 5]])},
    "pr7": {**cells("p1", [[6, 13, 7], [9, 2, 3]]), **cells("p2", [[4, 0, -17], [-7, -3, 15]])},
    "ex7": cells("X", [[-1, -1], [-2, 1]]),
    "pr8": cells("X", [[3, -6], [1, 1], [-2, -3]]),
    "ex8": {**cells("AB", [[5, -5], [4, 8], [8, 6]]), "AB_status": "有意義", "BA_status": "沒有意義"},
    "pr9": {**cells("AB", [[7, 11, 15], [6, 6, 6]]), "AB_status": "有意義", "BA_status": "沒有意義"},
    # Ex9: (3×2)(2×3) and (2×3)(3×2) both have matching inner dimensions.
    "ex9": {
        **cells("AB", [[9, 2, -1], [8, 4, 3], [7, 6, 7]]),
        **cells("BA", [[14, 16], [-1, 6]]),
        "AB_status": "有意義", "BA_status": "有意義",
    },
    # Pr10: both factors are 2×2, so both products exist even though AB ≠ BA.
    "pr10": {
        **cells("AB", [[13, 7], [20, 10]]), **cells("BA", [[6, 16], [7, 17]]),
        "AB_status": "有意義", "BA_status": "有意義",
    },
    "pr11": {**cells("p_left", [[9, 12], [0, 0]]), **cells("p_right", [[9, 12], [0, 0]]), "p_equal": "相等"},
    "ex11": {"r": "13", "s": "6", **cells("AB", [[78, 0], [0, 78]])},
    "pr12": cells("AB", [[77, 0], [0, 77]]),
    "ex12": {**cells("AB", [[1, -1], [1, -1]]), **cells("AC", [[1, -1], [1, -1]])},
    "pr13": cells("AB", [[0, 0], [0, 0]]),
    "ex13": {"p1": "-4I", **cells("A8", [[16, 0], [0, 16]]), **cells("A10", [[0, -32], [32, 0]])},
    "pr14": {**cells("A3", [[1, 0], [0, 1]]), **cells("Ahigh", [[-1, -1], [1, 0]])},
    "ex14": {"selection": "3,5"},
    "pr15": {"k": "-3"},
    "pr16": {**cells("AB", [[1, 0], [0, 1]]), **cells("BA", [[1, 0], [0, 1]]), "inverse_judgment": "是"},
    "ex15": cells("Ainv", [[3, -1], [-2, 1]]),
    "pr17": cells("Ainv", [["-2", "3/2"], ["1", "-1/2"]]),
    "ex16": {**cells("Ainv", [["1/7", "-2/7"], ["2/7", "3/7"]]), "Ainv_status": "有反方陣", "Binv_status": "沒有反方陣"},
    "pr18": {**cells("Ainv", [["-1/5", "2/5"], ["4/5", "-3/5"]]), "Ainv_status": "有反方陣", "Binv_status": "沒有反方陣"},
    "ex17": {**cells("Ainv", [[-3, 2], [2, -1]]), **cells("X", [[-6], [5]])},
    "pr19": {**cells("Ainv", [["1", "-1/2"], ["-2", "3/2"]]), **cells("X", [[-1], [5]])},
    "tf1": {"truth": "×"},
    "tf2": {"truth": "○"},
    "tf3": {"truth": "○"},
    "q1": cells("A", [[2, 3], [5, 6]]),
    "q2": {"a": "3", "b": "2", "c": "2", "d": "4"},
    "q3": {**cells("p1", [[3, 3, 3], [2, 4, 3]]), **cells("p2", [[6, 1, -4], [14, 13, -9]])},
    "q4": cells("X", [[3, -6], [-2, -2], [4, 4]]),
    "q5": {**cells("AB", [[9, 1], [16, 11]]), **cells("CA", [[1, -2, -4], [4, 2, 0]]), **cells("C2", [[-1, -1], [2, -2]])},
    "q6": cells("R", [[0, 0], [9, 6]]),
    "q7": {**cells("A2", [[1, 2], [0, 1]]), **cells("A3", [[1, 3], [0, 1]]), **cells("S", [[10, 55], [0, 10]])},
    "q8": {"root1": "-4", "root2": "3"},
    "q9": cells("X", [[9, -7], [-5, 4]]),
    "q10": cells("A", [[-5, 2], [-23, 6]]),
    "q11": cells("X", [[2, -8], [1, -11]]),
    "q12": {**cells("p1", [[1, 0], [0, 1]]), "a": "1", "b": "-4"},
    "q13": {"r": "2", "a": "1", "b": "13"},
    "q14": {**cells("A", [[5, -11], [-11, 26]]), "a": "4", "b": "-3", "c": "-9", "d": "7"},
    "q15": {"a": "1", "b": "3", "c": "1", "d": "4"},
}


@pytest.fixture(scope="module")
def binding():
    if not SNAPSHOT.exists():
        pytest.skip("verified Stage 1 snapshot is local and is not committed")
    return ReviewedBinding(SNAPSHOT, expected_sha256=EXPECTED_SHA)


def _answer(question):
    return {part["key"]: part["answer"] for part in question["answer_contract"]["parts"]}


def test_snapshot_hash_scope_and_skill_counts(binding):
    assert sha256(SNAPSHOT.read_bytes()).hexdigest() == EXPECTED_SHA
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    assert (snapshot["curriculum"], snapshot["volume"], snapshot["chapter"], snapshot["section"]) == (
        "general", "數學4A", "單元9 矩陣的運算", "9.矩陣的運算")
    assert len(src.ORDER) == len(snapshot["rows"]) == 54
    assert [binding.row(key)["id"] for key in src.ORDER] == ORDER
    assert not any(row["images"] for row in snapshot["rows"])
    counts = {}
    for key in src.ORDER:
        skill = COVERAGE["sources"][key]["skill_id"]
        counts[skill] = counts.get(skill, 0) + 1
    assert counts == SKILLS
    assert len([key for key in src.ORDER if key.startswith("ex")]) == 17
    assert len([key for key in src.ORDER if key.startswith("pr")]) == 19
    assert len([key for key in src.ORDER if key.startswith("tf")]) == 3
    assert len([key for key in src.ORDER if key.startswith("q")]) == 15
    assert [slot["example"] for slot in COVERAGE["worksheet"]] == ORDER[36:]
    assert all(slot.get("records_skill_mastery") is False for slot in COVERAGE["worksheet"])
    for skill, stages in COVERAGE["skills"].items():
        assert set(stages) >= {"basic", "advanced"}


def test_original_questions_match_reviewed_answers(binding):
    for key in src.ORDER:
        question = binding.build_local(key, 0)
        assert question["question_text"].strip()
        assert grade_details(question, _answer(question))[0] is True, key
        assert grade_details(question, "not an answer")[0] is False, key
        assert len(question["tutor_hints"]) == 3
        if key in ORACLE:
            assert grade_details(question, ORACLE[key])[0] is True, (key, _answer(question))
        view = student_view(question)
        assert {"answer", "correct_answer", "display_answer", "generation_details", "reference_solution"}.isdisjoint(view)
        for part in view["answer_contract"]["parts"]:
            assert {"answer", "root_values", "identity_coefficient", "availability"}.isdisjoint(part), (key, part)


def test_linked_sources_and_required_matrix_calculations(binding):
    pr4 = binding.build_local("pr4", 0)
    assert r"3 & -2 & 1" in pr4["question_text"] and r"4 & 5 & 2" in pr4["question_text"]
    pr11 = binding.build_local("pr11", 0)
    for fragment in (r"5 & -2", r"-2 & 2", r"3 & 4"):
        assert fragment in pr11["question_text"]
    pr1 = binding.build_local("pr1", 0)
    pr16 = binding.build_local("pr16", 0)
    assert binding.row("pr1")["linked_example"] in (None, "")
    assert binding.row("pr16")["linked_example"] in (None, "")
    assert {part["key"] for part in pr16["answer_contract"]["parts"]} >= {"AB_r1_c1", "BA_r2_c2"}
    for key, groups in (("ex12", {"AB", "AC"}), ("pr13", {"AB"}), ("pr12", {"AB"})):
        question = binding.build_local(key, 0)
        parts = question["answer_contract"]["parts"]
        assert {part.get("matrix_group") for part in parts if part.get("role") == "matrix_cell"} == groups
        assert all(part["checker"] != "true_false" for part in parts)
    pr12 = binding.build_local("pr12", 0)
    assert {part["key"] for part in pr12["answer_contract"]["parts"]} == {
        f"AB_r{i}_c{j}" for i in (1, 2) for j in (1, 2)
    }


def test_chapter_requirements(binding):
    q5 = binding.build_local("q5", 0)
    assert {part["matrix_group"] for part in q5["answer_contract"]["parts"]} == {"AB", "CA", "C2"}
    assert "Excel" in q5["question_text"] and "不另外計分" in q5["question_text"]
    assert "MMULT" in q5["reference_solution"]
    q7 = binding.build_local("q7", 0)
    assert r"A+A ^ { 2 } +\cdots +A ^ { 10 }" in q7["question_text"]
    assert "+I" not in q7["question_text"].replace(" ", "")
    q8 = binding.build_local("q8", 0)
    assert grade_details(q8, {"root1": "3", "root2": "-4"})[0] is True
    assert grade_details(q8, {"root1": "-4", "root2": "-4"})[0] is False
    assert grade_details(q8, {"root1": "-4", "root2": ""})[0] is False
    assert grade_details(q8, {"root1": "-4", "root2": "2"})[0] is False
    q10 = binding.build_local("q10", 0)
    AB, AC, BC = [[0, 2], [-5, 3]], [[1, 3], [0, 4]], [[1, 1], [3, 5]]
    from agent_domains_candidate.math4a_u09_matrix_operations.algebra import add
    assert equal(mul(add(AB, AC), inverse2(BC)), [[-5, 2], [-23, 6]])
    assert grade_details(q10, cells("A", [[-5, 2], [-23, 6]]))[0] is True
    q11 = binding.build_local("q11", 0)
    A, B, X = [[3, -1], [-1, 2]], [[4, -2], [-3, 5]], [[2, -8], [1, -11]]
    from agent_domains_candidate.math4a_u09_matrix_operations.algebra import scale, sub
    assert equal(mul(sub(scale(2, A), scale(3, identity(2))), X), B)
    assert grade_details(q11, cells("X", X))[0] is True
    q12 = binding.build_local("q12", 0)
    assert "A ^ { 2 } -4A" in q12["question_text"]
    assert grade_details(q12, ORACLE["q12"])[0] is True
    q13 = binding.build_local("q13", 0)
    assert {k: _answer(q13)[k] for k in ("r", "a", "b")} == {"r": "2", "a": "1", "b": "13"}
    q14 = binding.build_local("q14", 0)
    assert r"\left[\begin{array}{cc}a&c\\b&d\end{array}\right]" in q14["question_text"]
    assert "(1)" in q14["question_text"] and "(2)" in q14["question_text"]
    assert "-11" not in q14["question_text"] and "26" not in q14["question_text"]
    assert grade_details(q14, ORACLE["q14"])[0] is True
    assert grade_details(q14, {**ORACLE["q14"], "b": "-9", "c": "-3"})[0] is False
    q15 = binding.build_local("q15", 0)
    assert r"\right]A=B" in q15["question_text"]
    X = [[1, 3], [1, 4]]
    assert equal(mul(X, [[-1, -3], [1, 2]]), [[2, 3], [3, 5]])
    assert equal(mul([[2, 3], [3, 5]], inverse2([[-1, -3], [1, 2]])), X)
    assert grade_details(q15, ORACLE["q15"])[0] is True
    assert grade_details(q15, {"a": "1", "b": "1", "c": "3", "d": "4"})[0] is False
    for key in src.WORKSHEET:
        question = binding.build_local(key, 0)
        assert question["records_skill_mastery"] is False
        assert question["assessment_total_score"] is False
        assert question["chapter_assessment"] is True


def test_forty_seeds_shape_inverse_equivalence_and_grading(binding):
    negative = fraction = zero = 0
    for key in src.ORDER:
        selections = set()
        for seed in range(40):
            question = binding.build_local(key, seed)
            parts = question["answer_contract"]["parts"]
            answer = _answer(question)
            assert grade_details(question, answer)[0] is True, (key, seed)
            assert grade_details(question, {})[0] is False, (key, seed)
            assert question["figure_media"] == []
            assert "=：" not in question["display_answer"]
            assert "\\left" not in question["display_answer"]
            groups = {}
            for part in parts:
                if part.get("checker") == "multi_choice":
                    selections.add(part["answer"])
                if part.get("role") != "matrix_cell":
                    continue
                assert part["key"] == f"{part['matrix_group']}_r{part['matrix_row']}_c{part['matrix_col']}"
                assert 1 <= part["matrix_row"] <= part["matrix_rows"]
                assert 1 <= part["matrix_col"] <= part["matrix_cols"]
                groups.setdefault(part["matrix_group"], []).append(part)
                if part["answer"] == "":
                    assert part.get("availability_group")
                    assert answer[part["availability_group"] + "_status"].startswith("\u6c92")
                    continue
                value = Fraction(part["answer"])
                negative += value < 0
                fraction += value.denominator != 1
                zero += value == 0
                equivalent = dict(answer)
                if value.denominator == 1:
                    equivalent[part["key"]] = f"{value.numerator * 2}/2"
                else:
                    equivalent[part["key"]] = f"{value.numerator * 3}/{value.denominator * 3}"
                assert grade_details(question, equivalent)[0] is True, (key, seed, part["key"])
            for group, members in groups.items():
                rows, cols = members[0]["matrix_rows"], members[0]["matrix_cols"]
                assert len(members) == rows * cols
                assert {(m["matrix_row"], m["matrix_col"]) for m in members} == {
                    (i, j) for i in range(1, rows + 1) for j in range(1, cols + 1)
                }
                if all(m["answer"] == "" for m in members):
                    assert members[0].get("availability_group")
                    continue
                values = [Fraction(m["answer"]) for m in members]
                if len(set(values)) > 1:
                    moved = dict(answer)
                    ordered = sorted(members, key=lambda m: (m["matrix_row"], m["matrix_col"]))
                    rotated = ordered[1:] + ordered[:1]
                    for target, source in zip(ordered, rotated):
                        moved[target["key"]] = source["answer"]
                    assert grade_details(question, moved)[0] is False, (key, seed, group)
                if rows != cols:
                    assert grade_details(question, {group: [[0] * rows for _ in range(cols)]})[0] is False
                if group == "Ainv" and rows == cols == 2:
                    inverse = [[Fraction(0) for _ in range(2)] for _ in range(2)]
                    for m in members:
                        inverse[m["matrix_row"] - 1][m["matrix_col"] - 1] = Fraction(m["answer"])
                    assert det2(inverse) != 0
            details = question.get("generation_details") or {}
            if key in {"ex15", "pr17"} and "A" in details:
                inverse = [[Fraction(answer[f"Ainv_r{i}_c{j}"]) for j in (1, 2)] for i in (1, 2)]
                assert equal(mul(details["A"], inverse), identity(2))
        if key == "ex14":
            assert len(selections) >= 5


def test_unavailable_products_and_singular_matrices_accept_choice_only(binding):
    for key in ("ex8", "pr9"):
        question = binding.build_local(key, 0)
        answer = _answer(question)
        answer["BA_status"] = "沒有意義"
        assert grade_details(question, answer)[0] is True
        assert grade_details(question, dict(answer, BA_status="有意義"))[0] is False
    for key in ("ex16", "pr18"):
        question = binding.build_local(key, 0)
        answer = _answer(question)
        assert grade_details(question, answer)[0] is True
        singular = [part for part in question["answer_contract"]["parts"] if part.get("availability_group") == "Binv"]
        assert [part["key"] for part in singular] == ["Binv_status", "Binv_r1_c1", "Binv_r1_c2",
                                                     "Binv_r2_c1", "Binv_r2_c2"]
        assert all(part["answer"] == "" for part in singular[1:])


def test_whole_matrix_latex_and_shape_rejection(binding):
    question = binding.build_local("q4", 0)
    assert grade_details(question, {"X": r"\begin{bmatrix}3 & -6 \\ -2 & -2 \\ 4 & 4\end{bmatrix}"})[0] is True
    assert grade_details(question, {"X": "[[3,-6,-2],[-2,4,4]]"})[0] is False
    assert shape(parse_matrix_text("[[3,-6],[-2,-2],[4,4]]")) == (3, 2)
    power_question = binding.build_local("ex13", 0)
    answer = _answer(power_question)
    assert grade_details(power_question, dict(answer, p1="[[-4,0],[0,-4]]"))[0] is True
    assert grade_details(power_question, dict(answer, p1="4I"))[0] is False
    assert equal(power([[1, -1], [1, 1]], 4), [[-4, 0], [0, -4]])


def test_chapter_regeneration_keeps_other_positions(binding):
    chapter = binding.chapter([0] * 18)
    changed = binding.regenerate_chapter_item(chapter, 5, 7)
    assert [item["textbook_example_id"] for item in changed] == ORDER[36:]
    for index in range(18):
        if index != 5:
            assert changed[index] == chapter[index]
    assert changed[5]["question_text"] != chapter[5]["question_text"]


def test_u09_known_scalar_q12_seeds_and_pr8_integer_construction(binding):
    import re
    from agent_domains_candidate.math4a_u09_matrix_operations.algebra import scale, sub
    from core.domain.promoted.math4a_u09_matrix_operations.candidates import source_contracts as promoted

    for key, seeds in (("q12", (91, 214, 1080, 2027, 3198, 4398, 5680, 6144)), ("pr8", range(1, 31))):
        for seed in seeds:
            candidate = binding.build_local(key, seed)
            peer = promoted.build(key, seed, reviewed_source=binding.row(key))
            assert candidate["question_text"] == peer["question_text"]
            assert candidate["answer"] == peer["answer"]
            written = re.findall(r"\\begin\{(?:bmatrix|array)\}.*?\\end\{(?:bmatrix|array)\}",
                                 candidate["question_text"], flags=re.S)
            a = parse_matrix_text(written[0])
            if key == "q12":
                assert a[0][1] or a[1][0] or a[0][0] != a[1][1], seed
            else:
                b = parse_matrix_text(written[1])
                x = [[Fraction(candidate["answer"][f"X_r{i}_c{j}"]) for j in (1, 2)] for i in (1, 2, 3)]
                assert all(-5 <= v <= 5 for row in a for v in row)
                assert all(Fraction(v).denominator == 1 for mx in (a, b, x) for row in mx for v in row)
                assert equal(sub(scale(2, a), scale(3, x)), scale(5, b))


def test_u09_status_first_js_is_syntax_checked_and_state_is_answer_neutral():
    import subprocess
    for js in ("static/js/multipart_field_renderer.js", "static/js/mathlive_input.js"):
        subprocess.run(["node", "--check", js], cwd=ROOT, check=True, timeout=10)
    js = r"""
const assert = require("node:assert/strict");
const r = require("./static/js/multipart_field_renderer.js");
let update;
const select = {dataset:{availabilityGroup:"AB"}, value:"", addEventListener:(_, cb)=>{update=cb;}};
const cell = {};
const grid = {dataset:{matrixGroup:"AB"}, querySelectorAll:()=>[cell]};
const root = {querySelectorAll:(selector)=>selector.startsWith("select") ? [select] : [grid]};
r.configureMatrixAvailability(root);
assert(grid.hidden && cell.disabled);
select.value="\u6709\u610f\u7fa9"; update();
assert(!grid.hidden && !cell.disabled);
select.value="\u6c92\u6709\u610f\u7fa9"; update();
assert(grid.hidden && cell.disabled);
const p={answer_contract:{parts:[{key:"AB_status",role:"status",availability_group:"AB"},
    {key:"AB_r1_c1",role:"matrix_cell",availability_group:"AB"},{key:"other",role:"matrix_cell"}]}};
assert(!r.matrixAnswerComplete(p,{other:"1"}));
assert(!r.matrixAnswerComplete(p,{AB_status:"x"}));
assert(r.matrixAnswerComplete(p,{AB_status:"x",other:"1"}));
"""
    subprocess.run(["node", "-e", js], cwd=ROOT, check=True, timeout=10)
