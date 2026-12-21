"""Local candidate checks for Math 3A Unit 7. Authored for independent execution; not run by the author."""
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import json

import pytest

from agent_domains_candidate.math3a_u07_logarithmic_functions import binding, checkers, domain
from agent_domains_candidate.math3a_u07_logarithmic_functions import source_contracts as src

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance" / "u07_verified_source" / "verified-stage1.json"
SEEDS = range(40)


@pytest.fixture(scope="module")
def bound():
    return binding.ReviewedBinding(SNAPSHOT)


def submitted_answer(question):
    answer = {}
    for part in question["answer_contract"]["parts"]:
        value = question["answer"][part["key"]]
        if part["checker"] == "log_function":
            value = "f(x)=" + value
        elif part["checker"] == "exponential_function":
            value = value if "^" in value else "f(x)=" + value + "^x"
        elif part["checker"] == "root_set" and isinstance(value, list):
            value = ", ".join(value)
        answer[part["key"]] = value
    return answer


def test_official_snapshot_hash_and_scope():
    assert sha256(SNAPSHOT.read_bytes()).hexdigest() == src.SOURCE_SHA256
    assert src.SOURCE_SHA256 == "a6752138f64bd086b29d7bd28b6f89969415d07c8192d1008a9c486b5d901a1c"
    data = json.loads(SNAPSHOT.read_text(encoding="utf8"))
    assert len(data["rows"]) == 33
    assert [row["source_order"] for row in data["rows"]] == list(range(1, 34))
    assert [src.SOURCE_IDS[key] for key in src.ORDER] == [row["id"] for row in data["rows"]]
    for key, row in zip(src.ORDER, data["rows"], strict=True):
        assert src.ORIGINAL[key] == row["problem_text"]
        assert src.LABELS[key] == row["source_label"]
    counts = {}
    for row in data["rows"]:
        counts[row["skill_id"]] = counts.get(row["skill_id"], 0) + 1
    assert counts == {
        "gh_LogarithmicFunctionsAndTheirGraphs": 18,
        "gh_LogarithmicEquationsAndInequalities": 15,
    }
    types = {}
    for row in data["rows"]:
        types[row["problem_type"]] = types.get(row["problem_type"], 0) + 1
    assert types["textbook_example"] == 8
    assert types["in_class_practice"] == 11
    assert types["chapter_exercise"] + types["basic_exercise"] + types["advanced_exercise"] == 14


def test_coverage_denominators_and_chapter_order(bound):
    assert len(src.WORKSHEET) == 14
    assert src.WORKSHEET == (
        "tf1", "tf2", "tf3", "tf4", "tf5",
        "b1", "b2", "b3", "b4", "b5", "b6", "a7", "a8", "a9",
    )
    chapter = bound.chapter([0] * 14)
    assert [q["candidate_source_key"] for q in chapter] == list(src.WORKSHEET)
    assert [q["chapter_position"] for q in chapter] == list(range(1, 15))
    assert all(q["chapter_total"] == 14 for q in chapter)
    assert all(not q["records_skill_mastery"] and not q["shows_total_score"] for q in chapter)
    assert binding.COVERAGE["chapter_behavior"]["true_false_independent"] is True
    assert binding.COVERAGE["chapter_behavior"]["dependent_subparts_grouped"] is True
    assert bound.denominator(src.SKILL_GRAPH) == {"basic": 2, "advanced": 3, "assessment": 9}
    assert bound.denominator(src.SKILL_EQ) == {"basic": 3, "advanced": 7, "assessment": 5}
    assert binding.COVERAGE["grading_counts"] == {"gradable": 29, "manual_drawing": 4}
    gradable = [key for key in src.ORDER if key not in src.DRAWINGS]
    assert len(gradable) == 29
    assert set(src.DRAWINGS) == {"ex1", "ex2", "pr1", "pr3"}
    assert {src.SOURCE_IDS[key] for key in src.DRAWINGS} == {2101561, 2101562, 2101564, 2101566}
    for families in binding.COVERAGE["skills"].values():
        for stage in families.values():
            for members in stage.values():
                assert not set(members) & src.DRAWINGS


def test_seed_zero_preserves_original_wording(bound):
    for key in src.ORDER:
        assert bound.build_local(key, 0)["question_text"] == src.ORIGINAL[key]


def test_inherited_links_and_pedagogy_are_distinct(bound):
    assert bound.build_local("pr2", 0)["inherited_linked_example"] == "例題2"
    assert bound.build_local("pr2", 0)["pedagogical_linked_example"] == "例題1"
    assert bound.build_local("pr3", 0)["inherited_linked_example"] == "例題3"
    assert bound.build_local("pr3", 0)["pedagogical_linked_example"] == "例題2"
    assert bound.build_local("pr7", 0)["pedagogical_linked_example"] == "例題4"
    assert bound.build_local("pr10", 0)["pedagogical_linked_example"] == "例題7"


def test_drawings_are_manual_reference_only(bound):
    functions = {"ex1": "y=-log x", "ex2": "y=2log x", "pr1": "y=log x", "pr3": "y=-3log x"}
    for key, function in functions.items():
        for seed in (0, 3, 39):
            q = bound.build_local(key, seed)
            assert q["grading_mode"] == "manual_reference"
            assert q["answer"] == {"drawing": ""}
            assert q["auto_graded"] is False
            assert q["mastery_numerator"] is False and q["mastery_denominator"] is False
            assert q["textbook_original"] is True
            assert q["answer_contract"]["answer_type"] == "manual_drawing"
            assert q["requires_handwriting"] is True
            assert q["response_mode"] == "handwritten_drawing"
            assert q["drawing_canvas"]["show_curve"] is False
            assert q["drawing_canvas"]["show_solution_curve"] is False
            assert "choices" not in q
            assert q["reference_action"]["curve"]["function"] == function
            assert q["reference_action"]["requires_learner_request"] is True
            assert q["question_text"] == src.ORIGINAL[key]
            view = binding.student_view(q)
            assert "reference_action" not in view
            assert "answer" not in view and "reference_solution" not in view
            assert "solution_curve" not in view
            assert view["drawing_canvas"]["show_solution_curve"] is False
            assert src.reference_view(q)["solution_curve"]["function"] == function
            assert not checkers.grade(q, {"drawing": "anything"})
    pr3 = bound.build_local("pr3", 0)
    assert pr3["figure_sha256"] == src.FIGURE_HASHES["pr3"]
    assert pr3["drawing_canvas"]["given_curve"] == "y=-log x"
    assert pr3["figure_usage"] == "given_curve_workspace"
    assert bound.build_local("pr1", 0)["drawing_canvas"]["kind"] == "blank_axes"


def test_figures_follow_fixture_ids_and_hashes(bound):
    expected_files = {
        "pr3": "2101566-1.png",
        "ex3": "2101563-1.png",
        "pr5": "2101568-1.png",
        "ex8": "2101583-1.png",
        "b1": "2101574-1.png",
        "b2": "2101575-1.png",
        "a9": "2101578-1.png",
    }
    assert src.FIGURE_FILES == expected_files
    for key, filename in expected_files.items():
        q = bound.build_local(key, 7)
        assert q["figure_file"] == filename
        assert q["figure_sha256"] == src.FIGURE_HASHES[key]
        assert sha256((SNAPSHOT.parent / filename).read_bytes()).hexdigest() == src.FIGURE_HASHES[key]
        assert q["image_base64"].startswith("data:image/png;base64,")
        if key == "ex8":
            assert q["generator_mode"] == "variant" and q["fixed_original"] is False
        else:
            assert q["generator_mode"] == "original_fallback"
            assert q["fixed_original"] is True
            assert q["question_text"] == src.ORIGINAL[key]
    a8 = bound.build_local("a8", 4)
    assert a8["fixed_original"] is True and a8["question_text"] == src.ORIGINAL["a8"]
    assert "image_base64" not in a8
    assert a8["figure_supplied"] is False
    assert a8["absolute_value_branches"] is True
    assert bound.build_local("a8", 1)["question_text"] == src.ORIGINAL["a8"]
    assert "image_base64" in bound.build_local("ex8", 1)


def test_figure_and_choice_answers(bound):
    expected = {
        "ex3": ["1", "2", "4"],
        "pr5": ["2", "3"],
        "b2": ["1", "2", "4"],
        "a8": ["1", "3", "4"],
    }
    for key, answer in expected.items():
        q = bound.build_local(key, 0)
        assert q["answer"]["choice"] == answer
        assert checkers.grade(q, answer)
        assert checkers.grade(q, list(reversed(answer)))
        assert not checkers.grade(q, answer + [answer[0]])
        assert not checkers.grade(q, answer[:-1])
    assert not checkers.grade(bound.build_local("pr5", 0), ["1", "2", "3"])
    assert not checkers.grade(bound.build_local("b2", 0), ["1", "2", "3", "4"])
    assert not checkers.grade(bound.build_local("a8", 0), ["1", "2", "3", "4"])
    assert not checkers.grade(bound.build_local("a8", 0), ["1", "3", "4", "5"])
    assert checkers.grade(bound.build_local("ex3", 0), "(1)(2)(4)")
    b1 = bound.build_local("b1", 0)
    assert b1["answer"]["matching"] == ["g", "h", "f", "k"]
    assert b1["answer_contract"]["answer_type"] == "ordered_matching"
    assert checkers.grade(b1, "g, h, f, k")
    assert checkers.grade(b1, ["g(x)", "h(x)", "f(x)", "k(x)"])
    assert not checkers.grade(b1, ["h", "g", "f", "k"])
    assert not checkers.grade(b1, ["g", "h", "f"])
    assert not checkers.grade(b1, ["g", "h", "f", "f"])


def test_independent_original_answers(bound):
    answers = {
        "pr2": {"point": ["10", "-1"], "membership": "是"},
        "pr4": {"f": "3log x"},
        "pr6": {"f": "f(x)=2^x"},
        "ex4": {"p1": ["6"], "p2": ["1"]},
        "pr7": {"x": ["4"]},
        "ex5": {"x": ["3"]},
        "pr8": {"x": ["5"]},
        "ex6": {"order": "a<b<c"},
        "pr9": {"order": "b<c<a"},
        "ex7": {"p1": "1<x<11", "p2": "2<x<3"},
        "pr10": {"p1": "x<-1 or x>1", "p2": "5<x<6"},
        "ex8": {"p1": "5", "p2": "24"},
        "pr11": {"n": "20"},
        "b3": {"p1": ["4"], "p2": ["9/2"]},
        "b4": {"order": "a<b<c"},
        "b5": {"p1": "x<-3 or x>1", "p2": "3<x<=5"},
        "b6": {"ratio": "10"},
        "a7": {"x": ["2"]},
        "a9": {"a": "1/log_2 10", "ratio": "10"},
    }
    for key, expected in answers.items():
        q = bound.build_local(key, 0)
        assert q["answer"] == expected, key
        assert checkers.grade(q, submitted_answer(q)), key
    assert [bound.build_local(f"tf{i}", 0)["answer"]["choice"] for i in range(1, 6)] == ["○", "○", "×", "○", "○"]
    assert bound.build_local("pr7", 0)["rejected_roots"] == ["-1"]
    assert bound.build_local("ex5", 0)["rejected_roots"] == ["-2"]


def test_all_gradable_sources_over_40_seeds(bound):
    for key in src.ORDER:
        stems = set()
        for seed in SEEDS:
            q = bound.build_local(key, seed)
            stems.add(q["question_text"])
            assert q["runtime_enabled"] is False
            assert q["tutor_hints"][0].startswith("下一步：")
            if key in src.DRAWINGS:
                assert q["auto_graded"] is False
                continue
            assert checkers.grade(q, submitted_answer(q)), (key, seed, q["answer"], q["question_text"])
            if key in src.FIXED:
                assert q["question_text"] == src.ORIGINAL[key]
                assert q["generator_mode"] == "original_fallback"
                assert q["fixed_reason"]
        if key not in src.FIXED:
            assert len(stems) >= 2, key


def test_comparison_keeps_order_and_negative_base(bound):
    original_example = bound.build_local("ex6", 0)
    original_practice = bound.build_local("pr9", 0)
    assert checkers.grade(original_example, "c>b>a")
    assert checkers.grade(original_practice, "a>c>b")
    for key in ("ex6","pr9","b4"):
        orders=set()
        for seed in SEEDS:
            q=bound.build_local(key,seed)
            order=q["answer"]["order"]
            orders.add(order)
            assert checkers.grade(q, order)
            assert not checkers.grade(q, "<".join(reversed(order.split("<"))))
            assert not checkers.grade(q, order+"<c")
        assert len(orders)>=2, key
    assert original_example["operation"] != original_practice["operation"]
    assert original_practice["base_less_than_one"].startswith("1/")


def test_domain_recomputes_anchors():
    assert domain.reflect_point_across_x_axis(10, 1) == (10, -1)
    assert domain.reflected_log_coefficient(-3) == 3
    assert domain.power_log_root(6) == 6
    assert domain.product_equation(3, 3, 12) == ((Fraction(4),), (Fraction(-1),))
    assert domain.product_equation(1, 1, 6) == ((Fraction(3),), (Fraction(-2),))
    assert domain.difference_equation(3, 1, 2) == (Fraction(5),)
    assert domain.first_index_strictly_above(2, Fraction(3, 2), 10) == 5
    assert domain.first_index_strictly_above(2, Fraction(3, 2), 20000) == 24
    assert domain.first_index_strictly_above(Fraction(3, 10), 2, 100000) == 20
    assert domain.magnitude_ratio(Fraction(-5, 2), Fraction(-5, 2)) == 10
    assert domain.exponential_substitution_solution(100, 2, 1) == 2
    assert domain.sensitivity_ratio(1, 2) == 10


def test_equivalent_keyboard_notation(bound):
    assert checkers.grade(bound.build_local("b3", 0), {"p1": "x=4", "p2": r"\frac{9}{2}"})
    assert checkers.grade(bound.build_local("b3", 0), {"p1": "{4}", "p2": r"\tfrac{9}{2}"})
    assert checkers.grade(bound.build_local("pr2", 0), {"point": r"\left(10,-1\right)", "membership": "是"})
    assert checkers.grade(bound.build_local("pr2", 0), {"point": "B=(10, -1)", "membership": "是的"})
    assert not checkers.grade(bound.build_local("pr2", 0), {"point": "(-1, 10)", "membership": "是"})
    assert not checkers.grade(bound.build_local("pr2", 0), {"point": "(10, -1)", "membership": "否"})
    assert checkers.grade(bound.build_local("pr4", 0), r"f(x)=3\log x")
    assert checkers.grade(bound.build_local("pr4", 0), r"3\log_{10}x")
    assert not checkers.grade(bound.build_local("pr4", 0), r"f(x)=-3\log x")
    assert checkers.grade(bound.build_local("pr6", 0), r"f(x)=2^{x}")
    assert checkers.grade(bound.build_local("pr6", 0), r"\left(\frac{1}{2}\right)^{-x}")
    assert not checkers.grade(bound.build_local("pr6", 0), r"-2^{x}")
    assert checkers.grade(bound.build_local("a9", 0), {"a": r"\frac{1}{\log_{2}10}", "ratio": "10倍"})
    assert checkers.grade(bound.build_local("a9", 0), {"a": r"\tfrac{1}{\log_{2} 10}", "ratio": "10"})
    assert checkers.grade(bound.build_local("a9", 0), {"a": r"\log_{10}2", "ratio": "10"})
    assert not checkers.grade(bound.build_local("a9", 0), {"a": "1/log_2 10"})
    assert not checkers.grade(bound.build_local("a9", 0), {"a": "log_2 10", "ratio": "10"})
    assert checkers.grade(bound.build_local("ex8", 0), {"p1": "第5張", "p2": "24"})
    assert checkers.grade(bound.build_local("b6", 0), "10倍")
    assert checkers.grade(bound.build_local("tf3", 0), "╳")
    assert not checkers.grade(bound.build_local("tf3", 0), "○")


def test_roots_reject_missing_extra_duplicate_and_outside_domain(bound):
    pr7 = bound.build_local("pr7", 0)
    assert checkers.grade(pr7, "x=4")
    assert not checkers.grade(pr7, "4, -1")
    assert not checkers.grade(pr7, "-1")
    assert not checkers.grade(pr7, "4, 4")
    assert not checkers.grade(pr7, "4, 5")
    ex5 = bound.build_local("ex5", 0)
    assert not checkers.grade(ex5, "3, -2")
    assert not checkers.grade(ex5, "-2")
    a7 = bound.build_local("a7", 0)
    assert checkers.grade(a7, "2")
    assert not checkers.grade(a7, "2, 2")
    assert not checkers.grade(a7, "4")
    assert r"\frac{x}{2}" in a7["question_text"]
    assert a7["rhs_term"] == "x/2"
    assert a7["substitution"] == "t=10^(x/2)"


def test_solution_sets_preserve_strictness_endpoints_and_union(bound):
    ex7 = bound.build_local("ex7", 0)
    assert checkers.grade(ex7, {"p1": "(1,11)", "p2": "(2,3)"})
    assert not checkers.grade(ex7, {"p1": "[1,11]", "p2": "(2,3)"})
    assert not checkers.grade(ex7, {"p1": "(1,11]", "p2": "(2,3)"})
    assert not checkers.grade(ex7, {"p1": "1<=x<11", "p2": "2<x<3"})
    pr10 = bound.build_local("pr10", 0)
    assert checkers.grade(pr10, {"p1": r"(-\infty,-1)\cup(1,\infty)", "p2": "(5,6)"})
    assert checkers.grade(pr10, {"p1": "x < -1 或 x > 1", "p2": "5<x<6"})
    assert not checkers.grade(pr10, {"p1": "x>1", "p2": "(5,6)"})
    assert not checkers.grade(pr10, {"p1": "x<-1 or x>1", "p2": "[5,6]"})
    assert not checkers.grade(pr10, {"p1": "x<=-1 or x>=1", "p2": "(5,6)"})
    b5 = bound.build_local("b5", 0)
    assert checkers.grade(b5, {"p1": r"(-\infty,-3)\cup(1,\infty)", "p2": "(3,5]"})
    assert checkers.grade(b5, {"p1": "x<-3 or x>1", "p2": r"3<x\le 5"})
    assert not checkers.grade(b5, {"p1": "x<-3 or x>1", "p2": "(3,5)"})
    assert not checkers.grade(b5, {"p1": "x<-3 or x>1", "p2": "[3,5]"})
    assert not checkers.grade(b5, {"p1": "x<=-3 or x>1", "p2": "(3,5]"})
    assert not checkers.grade(b5, {"p1": "x>1", "p2": "(3,5]"})


def test_rejects_unsafe_incomplete_and_ambiguous_submissions(bound):
    q = bound.build_local("b6", 0)
    for bad in ["z(10)", "10+0*x", "", "10; 1"]:
        assert not checkers.grade(q, bad)
    a9 = bound.build_local("a9", 0)
    assert not checkers.grade(a9, {"a": "1/log_2 10/1", "ratio": "10"})
    assert not checkers.scalar_equal("log 1/2", "log(1/2)")
    ex4 = bound.build_local("ex4", 0)
    assert not checkers.grade(ex4, {"p1": "6"})
    assert not checkers.grade(ex4, {"p1": "6", "p2": "1", "extra": "0"})
    assert not checkers.grade(ex4, {})
    b1 = bound.build_local("b1", 0)
    assert all("g" != part.get("answer_format_example") for part in b1["answer_contract"]["parts"])


def test_hints_and_student_view_do_not_disclose_answers(bound):
    for key in src.ORDER:
        for seed in (0, 1, 2):
            q = bound.build_local(key, seed)
            assert q["tutor_hints"][0].startswith("下一步：")
            for part in q["answer_contract"]["parts"]:
                example = part.get("answer_format_example", "")
                expected = q["answer"].get(part["key"])
                values = expected if isinstance(expected, list) else [expected]
                for value in values:
                    if isinstance(value, str) and len(value) >= 2 and value not in {"○", "×"}:
                        assert value not in example
            view = binding.student_view(q)
            assert "answer" not in view
            assert "reference_solution" not in view
            assert "tutor_hints" not in view
            assert "rejected_roots" not in view


def test_distinct_learning_operations(bound):
    keys = ["pr2", "pr4", "ex3", "pr5", "pr6", "ex4", "pr7", "ex5", "pr8",
            "ex6", "pr9", "ex7", "pr10", "ex8", "pr11"]
    operations = [bound.build_local(key, 0)["operation"] for key in keys]
    assert len(set(operations)) == len(keys)
    assert len(bound.build_local("ex8", 0)["answer_contract"]["parts"]) == 2
    assert len(bound.build_local("a9", 0)["answer_contract"]["parts"]) == 2
    assert {part["key"] for part in bound.build_local("a9", 0)["answer_contract"]["parts"]} == {"a", "ratio"}
    assert len(bound.build_local("pr2", 0)["answer_contract"]["parts"]) == 2


def test_chapter_regeneration_changes_only_current_item(bound):
    previous = bound.chapter([0] * 14)
    changed = bound.regenerate_chapter_item(previous, 7, 2)
    assert changed[7]["candidate_source_key"] == "b3"
    assert changed[7]["question_text"] != previous[7]["question_text"]
    assert all(changed[i] is previous[i] for i in range(14) if i != 7)
    fixed = bound.regenerate_chapter_item(previous, 5, 3)
    assert fixed[5]["question_text"] == src.ORIGINAL["b1"]
    assert fixed[5]["generator_mode"] == "original_fallback"


def test_binding_rejects_changed_snapshot(tmp_path):
    copy = tmp_path / "verified-stage1.json"
    copy.write_bytes(SNAPSHOT.read_bytes() + b" ")
    with pytest.raises(ValueError):
        binding.ReviewedBinding(copy)
    with pytest.raises(ValueError):
        binding.ReviewedBinding(SNAPSHOT, expected_sha256="0" * 64)
