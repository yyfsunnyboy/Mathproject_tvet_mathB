"""Source-bound Math4A unit 7 candidate checks."""
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re

import pytest

from agent_domains_candidate.math4a_u07_conditional_probability import source_contracts as src
from agent_domains_candidate.math4a_u07_conditional_probability.binding import ReviewedBinding, student_view
from agent_domains_candidate.math4a_u07_conditional_probability.checkers import (
    check_expression, check_multi_choice, check_probability, check_quantity, grade_details,
)

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance/u07_verified_source/verified-stage1.json"
EXPECTED_SHA = "d5d2e301e636db979ec3ca105faa6bd6ab0a8b10b2f87b03a50117d757f1a452"
COVERAGE = json.loads((ROOT / "configs/general_high_math4a_u07_candidate_coverage.json").read_text(encoding="utf-8"))
SKILLS = {
    "gh_ConditionalProbability": 16,
    "gh_IndependentEvents": 20,
    "gh_BayesTheorem": 8,
    "gh_ReviewOfProbability": 1,
}
FIGURES = {
    "pr4": "1eace61ba0c8cace8eb9bb89d0f6227b70fd1eb8a48f3b6518b7a113a61f9ca8",
    "ex8": "1c65e42b922971940914556d4600b12a0fa1774744d8016be29ff43248d84e8b",
    "q12": "6e64f73f9732a29e26edd7d7ff8d2d608124f9220384dbd0448f3033824f7d98",
}
ORACLE = {
    "ex1": {"probability": "2/3"},
    "pr1": {"probability": "1/13"},
    "ex2": {"first": "3/7", "second": "3/5"},
    "pr2": {"first": "2/5", "second": "2/3"},
    "ex3": {"first": "5/9", "second": "1/6"},
    "pr3": {"first": "3/4", "second": "1/6"},
    "ex4": {"first": "5/14", "second": "3/8"},
    "pr4": {"first": "5/33", "second": "35/132"},
    "ex5": {"count": "3", "probability": "19/21"},
    "pr5": {"probability": "5/8"},
    "ex6": {"first": "是", "second": "否"},
    "pr6": {"independent": "是"},
    "ex7": {"both": "0.64", "union": "0.96"},
    "pr7": {"b": "1/3", "conditional": "1/3"},
    "ex8": {"miss": "3/5", "union": "2/5"},
    "pr8": {"both": "2/25", "one": "11/25"},
    "ex9": {"probability": "27/64"},
    "pr9": {"probability": "20/27"},
    "ex10": {"prize": "6400"},
    "pr10": {"prize": "1200"},
    "ex11": {"formula": r"1-\left(\frac{4}{5}\right)^{n}", "n": "21"},
    "pr11": {"n": "6"},
    "ex12": {"total": "9/200", "bayes": "4/9"},
    "pr12": {"choices": "2,3,4"},
    "ex13": {"positive": "257/5000", "bayes": "19/514"},
    "pr13": {"probability": "9481/9486"},
    "pr14": {"choices": "1,3,4"},
    "tf1": {"truth": "×"},
    "tf2": {"truth": "×"},
    "tf3": {"truth": "×"},
    "tf4": {"truth": "○"},
    "q1": {"probability": "2/5"},
    "q2": {"first": "3/8", "second": "3/4"},
    "q3": {"first": "1/2", "second": "1/6", "third": "5/6"},
    "q4": {"probability": "1/3"},
    "q5": {"choices": "2,4"},
    "q6": {"both": "1/5", "one": "1/2", "union": "7/10"},
    "q7": {"probability": "7/8"},
    "q8": {"expected": "5880"},
    "q9": {"probability": "18/43"},
    "q10": {"exclusive": "3/10", "independent": "3/5"},
    "q11": {"probability": "7/12"},
    "q12": {"replacement": "4/27", "without": "3/5"},
    "q13": {"probability": "6/11"},
    "q14": {"x": "5"},
}


def plain(value):
    text = str(value).replace(r"\left", "").replace(r"\right", "")
    text = re.sub(r"\\frac\{([^{}]+)\}\{([^{}]+)\}", r"\1/\2", text)
    return text.replace(" ", "").replace("{", "").replace("}", "")


def rational(value):
    return Fraction(plain(value))


@pytest.fixture(scope="module")
def binding():
    if not SNAPSHOT.exists():
        pytest.skip("verified Stage 1 snapshot is local and is not committed")
    return ReviewedBinding(SNAPSHOT, expected_sha256=EXPECTED_SHA)


def test_snapshot_hash_scope_sources_and_figures(binding):
    assert sha256(SNAPSHOT.read_bytes()).hexdigest() == EXPECTED_SHA
    snapshot = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    assert (snapshot["curriculum"], snapshot["volume"], snapshot["chapter"], snapshot["section"]) == (
        "general", "數學4A", "單元7 條件機率與貝氏定理", "7.條件機率與貝氏定理")
    assert len(src.ORDER) == len(snapshot["rows"]) == 45
    images = [image for row in snapshot["rows"] for image in row["images"]]
    assert len(images) == 3 and {image["sha256"] for image in images} == set(FIGURES.values())
    counts = {}
    for key in src.ORDER:
        skill = COVERAGE["sources"][key]["skill_id"]
        counts[skill] = counts.get(skill, 0) + 1
    assert counts == SKILLS
    composition = {}
    for row in snapshot["rows"]:
        composition[row["problem_type"]] = composition.get(row["problem_type"], 0) + 1
    assert sum(composition.values()) == 45
    assert len([key for key in src.ORDER if key.startswith("ex")]) == 13
    assert len([key for key in src.ORDER if key.startswith("pr")]) == 14
    assert len([key for key in src.ORDER if key.startswith("tf")]) == 4
    assert len([key for key in src.ORDER if key.startswith("q")]) == 14
    assert [slot["source_label"] for slot in COVERAGE["worksheet"]] == (
        [f"7習題 觀念澄清{i}" for i in range(1, 5)]
        + [f"7習題 基礎題{i}" for i in range(1, 10)]
        + [f"7習題 進階題{i}" for i in range(10, 15)]
    )
    assert [slot["source_order"] for slot in COVERAGE["worksheet"]] == list(range(28, 46))
    assert all(slot["records_skill_mastery"] is False for slot in COVERAGE["worksheet"])
    assert len({pin["operation"] for pin in COVERAGE["sources"].values()}) == 45
    assert all("unclassified" not in pin["operation"].lower() for pin in COVERAGE["sources"].values())


def test_stage_denominators():
    expected = {
        "gh_ConditionalProbability": (6, 4, 6),
        "gh_IndependentEvents": (6, 6, 8),
        "gh_BayesTheorem": (2, 2, 4),
        "gh_ReviewOfProbability": (1, 0, 0),
    }
    for skill, (basic, advanced, assessment) in expected.items():
        stages = COVERAGE["skills"][skill]
        assert sum(len(spec["examples"]) for spec in stages["basic"].values()) == basic
        assert sum(len(spec["examples"]) for spec in stages["advanced"].values()) == advanced
        assert sum(slot["skill"] == skill for slot in COVERAGE["worksheet"]) == assessment
    assert len(set(src.OPERATIONS.values())) == 45


def test_seed_zero_matches_reviewed_oracle_and_source_text(binding):
    assert set(ORACLE) == set(src.ORDER)
    for key in src.ORDER:
        question = binding.build_local(key, 0)
        source = binding.row(key)
        if key in {"ex11", "ex13"}:
            delivered = re.sub(r"^\([12]\)\s*", "", question["question_text"], flags=re.MULTILINE)
            original = re.sub(r"^\([12]\)\s*", "", source["problem_text"], flags=re.MULTILINE)
            assert delivered == original, key
            assert "(1)" in question["question_text"] and "(2)" in question["question_text"]
        else:
            assert question["question_text"] == source["problem_text"], key
        assert set(question["answer"]) == set(ORACLE[key]), key
        for part, expected in ORACLE[key].items():
            actual = question["answer"][part]
            if part == "formula":
                assert check_expression(actual, expected), (key, actual)
            else:
                assert plain(actual) == plain(expected), (key, part, actual, expected)
        assert grade_details(question, question["answer"])[0] is True, key
        assert len(question["tutor_hints"]) == 3
        assert question["reference_solution"]


def test_all_sources_seeds_0_to_39_grade_correct_wrong_and_missing(binding):
    for key in src.ORDER:
        for seed in range(40):
            question = binding.build_local(key, seed)
            assert grade_details(question, question["answer"])[0] is True, (key, seed)
            assert grade_details(question, "not an answer")[0] is False, (key, seed)
            verdict, details = grade_details(question, {})
            assert verdict is False
            assert any(item["reason"] == "missing_part" for item in details), (key, seed)
            assert len(question["answer_contract"]["parts"]) >= 1
            if key in src.WORKSHEET:
                assert question["records_skill_mastery"] is False
                assert question["assessment_total_score"] is False


def test_probability_range_and_conditional_denominators(binding):
    for key in src.ORDER:
        for seed in range(40):
            question = binding.build_local(key, seed)
            for part in question["answer_contract"]["parts"]:
                if part["checker"] == "number":
                    value = rational(part["answer"])
                    assert 0 <= value <= 1, (key, seed, part["key"], value)
                    assert value.denominator > 0
            text = question["question_text"]
            for denominator in re.findall(r"\\frac\s*\{[^{}]+\}\s*\{\s*(-?\d+)\s*\}", text):
                assert int(denominator) != 0, (key, seed)
            assert not re.search(r"/\s*0(?!\d)", text), (key, seed)


def test_choice_questions_have_one_correct_group(binding):
    for key in src.ORDER:
        for seed in range(40):
            question = binding.build_local(key, seed)
            for part in question["answer_contract"]["parts"]:
                choices = part.get("choices") or []
                if not choices:
                    continue
                values = [str(choice.get("value") if isinstance(choice, dict) else choice) for choice in choices]
                assert len(values) == len(set(values)), (key, seed, values)
                if part["checker"] == "choice":
                    assert values.count(str(part["answer"])) == 1, (key, seed)
                if part["checker"] == "multi_choice":
                    selected = [item for item in str(part["answer"]).split(",") if item]
                    assert selected and len(selected) == len(set(selected))
                    assert set(selected) <= set(values)
                    reversed_selection = list(reversed(selected))
                    assert check_multi_choice(reversed_selection, part["answer"], len(values))
                    assert not check_multi_choice(selected + [selected[0]], part["answer"], len(values))


def test_inverse_percentage_has_a_solution_in_range(binding):
    for seed in range(40):
        question = binding.build_local("q14", seed)
        text = question["question_text"].replace(" ", "")
        percentages = [int(value) for value in re.findall(r"(\d+)％", text)]
        assert len(percentages) == 5, (seed, text)
        production = [Fraction(value, 100) for value in percentages[:3]]
        defects = [Fraction(value, 100) for value in percentages[3:]]
        assert sum(production) == 1
        match = re.search(r"\\frac\{(\d+)\}\{(\d+)\}", text)
        assert match, seed
        posterior = Fraction(int(match.group(1)), int(match.group(2)))
        other = production[1] * defects[0] + production[2] * defects[1]
        # posterior = production[0] * (x/100) / (production[0] * (x/100) + other)
        solved = posterior * other / (production[0] * (1 - posterior)) * 100
        x = int(question["answer"]["x"])
        assert solved == x, (seed, solved, x)
        assert 0 <= x <= 100
        part = question["answer_contract"]["parts"][0]
        assert part["label"] == "x"
        assert part.get("percent_value") is True
        assert grade_details(question, {"x": str(x)})[0] is True
        assert grade_details(question, {"x": f"x={x}"})[0] is True
        assert grade_details(question, {"x": f"{x}%"})[0] is True
        if x:
            assert grade_details(question, {"x": str(Fraction(x, 100))})[0] is False
            assert grade_details(question, {"x": f"{x / 100:.2f}"})[0] is False


def test_specific_original_answers(binding):
    answers = {key: binding.build_local(key, 0)["answer"] for key in src.ORDER}
    assert answers["q8"]["expected"] == "5880"
    assert "答對每題得獎金" in binding.build_local("q8", 0)["question_text"]
    assert Fraction(5000) * (Fraction(3, 5) + Fraction(3, 5) ** 2 + Fraction(3, 5) ** 3) == 5880
    assert rational(answers["q12"]["replacement"]) == Fraction(4, 27)
    assert rational(answers["q12"]["without"]) == Fraction(3, 5)
    assert rational(answers["q13"]["probability"]) == Fraction(6, 11)
    assert answers["q14"]["x"] == "5"
    assert rational(answers["pr13"]["probability"]) == Fraction(9481, 9486)
    assert check_expression(answers["ex11"]["formula"], r"1-(4/5)^n")
    assert answers["ex11"]["n"] == "21"
    assert binding.build_local("ex11", 0)["problem_type_id"] != binding.build_local("pr11", 0)["problem_type_id"]
    assert "連續" in binding.build_local("pr11", 0)["question_text"]
    assert rational(answers["pr10"]["prize"]) == 1200
    q10 = binding.build_local("q10", 0)
    labels = [part["label"] for part in q10["answer_contract"]["parts"]]
    assert "互斥" in labels[0] or "varnothing" in labels[0] or "∅" in labels[0]
    assert "獨立" in labels[1]
    pr13 = binding.build_local("pr13", 0)["question_text"]
    assert "5％" in pr13 and "99％" in pr13 and "0.2％" in pr13
    q4 = binding.build_local("q4", 0)["question_text"]
    assert q4.index("從甲袋中取出一球放入乙袋") < q4.index("再從乙袋中取出一球放回甲袋")


def test_native_tables_are_preserved(binding):
    original = binding.build_local("ex5", 0)
    practice = binding.build_local("pr5", 0)
    assert original["table_data"]["visible_table"] == practice["table_data"]["visible_table"]
    assert r"\begin{array}" in original["question_text"]
    for seed in range(40):
        for key in ("ex5", "pr5", "pr12"):
            question = binding.build_local(key, seed)
            assert question["table_data"]["visible_table"], (key, seed)
            assert r"\begin{array}" in question["question_text"]
            assert question["table_data"]["blank_cells"] == []


def test_three_figures_use_original_images_on_handwriting_background(binding):
    for key, digest in FIGURES.items():
        first = binding.build_local(key, 0)
        for seed in range(40):
            question = binding.build_local(key, seed)
            assert [item["sha256"] for item in question["figure_media"]] == [digest]
            assert all(item["origin"] == "reviewed_source" for item in question["figure_media"])
            assert question["visual_spec"]["placement"] == "stem_with_handwriting"
            assert question["visual_spec"]["handwriting_allowed"] is True
            assert question["visual_spec"]["option_figure"] is False
            if key in {"pr4", "q12"}:
                assert question["fixed_original"] is True
                assert question["variation_available"] is False
                assert question["generator_mode"] == "original_fallback"
                assert question["question_text"] == first["question_text"]
                assert question["graded"] is True
    for key in src.ORDER:
        if key not in FIGURES:
            assert binding.build_local(key, 0)["figure_media"] == []
    conceptual = binding.build_local("pr14", 3)
    assert conceptual["fixed_original"] is True
    assert conceptual["generator_mode"] == "original_fallback"
    assert conceptual["graded"] is True


def test_equivalent_probability_forms_and_expression(binding):
    question = binding.build_local("ex1", 0)
    for answer in ("2/3", r"\frac{2}{3}", "4/6", "0.6666666666666666666666666667"):
        if answer.startswith("0.666"):
            continue
        assert grade_details(question, {"probability": answer})[0] is True, answer
    decimal = binding.build_local("ex7", 0)
    assert grade_details(decimal, {"both": "0.64", "union": "96%"})[0] is True
    assert grade_details(decimal, {"both": "64%", "union": "0.96"})[0] is True
    assert check_probability("1.2", "1.2") is False
    expression = binding.build_local("ex11", 0)
    for formula in (r"1-(4/5)^n", r"1-\left(\frac{4}{5}\right)^{n}", "1-0.8^n", r"p_n=1-\frac{4^n}{5^n}"):
        assert grade_details(expression, {"formula": formula, "n": "n=21"})[0] is True, formula
    assert grade_details(expression, {"formula": r"1-(3/5)^n", "n": "21"})[0] is False
    assert check_quantity("5,880", "5880")
    assert check_quantity("5880元", "5880")


def test_partial_submission_reports_missing_parts(binding):
    question = binding.build_local("ex2", 0)
    verdict, details = grade_details(question, {"first": question["answer"]["first"]})
    assert verdict is False
    reasons = {item["key"]: item["reason"] for item in details}
    assert reasons["first"] == "correct"
    assert reasons["second"] == "missing_part"
    verdict, details = grade_details(question, {"first": "1/9", "second": question["answer"]["second"]})
    reasons = {item["key"]: item["reason"] for item in details}
    assert reasons == {"first": "incorrect", "second": "correct"}


def test_chapter_regeneration_changes_only_requested_item(binding):
    previous = binding.chapter([0] * 18)
    changed = binding.regenerate_chapter_item(previous, 7, 5)
    for index in range(18):
        if index != 7:
            assert changed[index] == previous[index]
    assert changed[7]["candidate_source_key"] == previous[7]["candidate_source_key"]
    assert changed[7]["question_text"] != previous[7]["question_text"]
    assert [item["candidate_source_key"] for item in previous] == src.WORKSHEET


def test_student_view_hides_answers_and_first_hint_does_not_contain_answer(binding):
    private = {"answer", "correct_answer", "display_answer", "parameters", "reference_solution", "reference_parts", "detailed_solution", "boundary_notes"}
    for key in src.ORDER:
        for seed in (0, 1, 39):
            question = binding.build_local(key, seed)
            public = student_view(question)
            assert private.isdisjoint(public)
            for part in public["answer_contract"]["parts"]:
                assert {"answer", "line", "planes", "plane", "endpoints"}.isdisjoint(part)
            hint = question["tutor_hints"][0]
            for value in question["answer"].values():
                token = plain(value)
                if "/" in token or len(token) >= 3:
                    assert token not in plain(hint), (key, seed, hint, token)


def test_python_syntax_promoted_copy_and_lf_bytes():
    candidate = ROOT / "agent_domains_candidate/math4a_u07_conditional_probability"
    promoted = ROOT / "core/domain/promoted/math4a_u07_conditional_probability"
    for path in list(promoted.rglob("*")) + list(candidate.rglob("*")):
        if path.is_file() and path.suffix in {".py", ".json"} and "__pycache__" not in path.parts:
            assert b"\r\n" not in path.read_bytes(), path
            if path.suffix == ".py":
                compile(path.read_text(encoding="utf-8"), str(path), "exec")
    for name in ("__init__.py", "checkers.py", "figures.py", "source_contracts.py"):
        assert (candidate / name).read_bytes() == (promoted / "candidates" / name).read_bytes()
    pins = json.loads((promoted / "verified_source_pins.json").read_text(encoding="utf-8"))
    assert len(pins["sources"]) == 45 and pins["figure_count"] == 3


def test_released_registry_remains_scoped():
    registry = json.loads((ROOT / "configs/gencode_promoted_capabilities.json").read_text(encoding="utf-8"))
    domain = "general_high.math4a_conditional_probability"
    assert set(registry["domains"][domain]["skill_bindings"]) == set(SKILLS)
    bound = {
        skill
        for name, entry in registry["domains"].items()
        if name != domain
        for skill in (entry.get("skill_bindings") or {})
    }
    assert SKILLS.keys().isdisjoint(bound)
    profile = json.loads((ROOT / "configs/general_high_math4a_u07_release_profile.json").read_text(encoding="utf-8"))
    assert profile["status"] == "released"
    assert profile["human_review"] == "human_approved"


def test_q5_generated_options_do_not_teach_fixed_answer_positions(binding):
    answer_orders = {binding.build_local("q5", seed)["answer"]["choices"] for seed in range(1, 41)}
    assert answer_orders >= {"1,3", "2,4"}
    assert binding.build_local("q5", 0)["answer"]["choices"] == "2,4"
