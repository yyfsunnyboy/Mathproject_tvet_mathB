"""Local candidate checks for Math 3A Unit 5. Authored for independent execution."""
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import json

import pytest

from agent_domains_candidate.math3a_u05_exponential_functions import binding, checkers, domain
from agent_domains_candidate.math3a_u05_exponential_functions import source_contracts as src

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "instance" / "u05_verified_source" / "verified-stage1.json"


@pytest.fixture(scope="module")
def bound():
    return binding.ReviewedBinding(SNAPSHOT)


def build(key, seed=0):
    binder = binding.ReviewedBinding(SNAPSHOT)
    return binder.build_local(key, seed)


def test_official_snapshot_hash_and_scope():
    assert sha256(SNAPSHOT.read_bytes()).hexdigest() == src.SOURCE_SHA256
    data = json.loads(SNAPSHOT.read_text(encoding="utf8"))
    assert len(data["rows"]) == 32
    assert [row["source_order"] for row in data["rows"]] == list(range(1, 33))
    assert len(src.ORDER) == 32
    assert [src.SOURCE_IDS[key] for key in src.ORDER] == [row["id"] for row in data["rows"]]
    for key, row in zip(src.ORDER, data["rows"], strict=True):
        assert src.ORIGINAL[key] == row["problem_text"]
        assert src.LABELS[key] == row["source_label"]


def test_coverage_and_chapter_order(bound):
    assert len(src.WORKSHEET) == 15
    assert src.WORKSHEET[:5] == ("tf1", "tf2", "tf3", "tf4", "tf5")
    chapter = bound.chapter([0] * 15)
    assert [q["candidate_source_key"] for q in chapter] == list(src.WORKSHEET)
    assert [q["chapter_position"] for q in chapter] == list(range(1, 16))
    assert all(q["runtime_enabled"] is False for q in chapter)
    assert all(not q["records_skill_mastery"] and not q["shows_total_score"] for q in chapter)
    assert binding.COVERAGE["chapter_behavior"]["true_false_independent"] is True
    assert bound.denominator(src.SKILL_GRAPH) == {"basic": 2, "advanced": 0, "assessment": 7}
    assert bound.denominator(src.SKILL_APP) == {"basic": 4, "advanced": 6, "assessment": 8}
    assert set(binding.COVERAGE["manual_reference"]["sources"]) == set(src.DRAWINGS)


def test_seed_zero_preserves_original_wording(bound):
    for key in src.ORDER:
        assert bound.build_local(key, 0)["question_text"] == src.ORIGINAL[key]


def test_inherited_links_and_pedagogy_are_distinct():
    assert src.INHERITED_LINKS["pr5"] == "例題5"
    assert src.PEDAGOGICAL_LINKS["pr5"] == "例題4"
    assert src.INHERITED_LINKS["pr6"] == "例題6"
    assert src.PEDAGOGICAL_LINKS["pr6"] == "例題5"
    assert src.INHERITED_LINKS["pr7"] == "例題7"
    assert src.PEDAGOGICAL_LINKS["pr7"] == "例題6"
    assert src.INHERITED_LINKS["pr8"] == "例題8"
    assert src.PEDAGOGICAL_LINKS["pr8"] == "例題7"


def test_drawings_are_manual_reference_only(bound):
    expected = {"ex1": "2", "pr1": "3", "ex2": "1/2", "pr2": "1/3"}
    for key, base in expected.items():
        q = bound.build_local(key, 3)
        assert q["grading_mode"] == "manual_reference"
        assert q["answer"] == {"drawing": ""}
        assert q["auto_graded"] is False
        assert q["mastery_numerator"] is False and q["mastery_denominator"] is False
        assert q["answer_contract"]["answer_type"] == "manual_drawing"
        assert q["drawing_canvas"]["show_curve"] is False
        assert q["reference_action"]["curve"]["base"] == base
        view = binding.student_view(q)
        assert "reference_action" not in view and "answer" not in view and "reference_solution" not in view
        assert view["drawing_canvas"]["show_curve"] is False
        assert "solution_curve" not in view
        assert src.reference_view(q)["solution_curve"]["base"] == base
        assert not checkers.grade(q, {"drawing": "anything"})
        assert q["question_text"] == src.ORIGINAL[key]


def test_figure_answers_follow_original_graphs(bound):
    expected = {
        "ex3": ["1", "2", "4"],
        "pr4": ["1", "2", "3", "4"],
        "b1": ["k", "f", "h", "g"],
        "b2": ["1", "2", "3"],
    }
    for key, answer in expected.items():
        q = bound.build_local(key, 0)
        field = "matching" if key == "b1" else "choice"
        assert q["answer"][field] == answer
        assert q["figure_sha256"] == src.FIGURE_HASHES[key]
        assert q["image_base64"].startswith("data:image/png;base64,")
        assert q["generator_mode"] == "original_fallback"
        assert checkers.grade(q, q["answer"])
        assert bound.build_local(key, 5)["question_text"] == src.ORIGINAL[key]
    assert checkers.grade(bound.build_local("ex3", 0), ["A", "B", "D"])
    assert not checkers.grade(bound.build_local("ex3", 0), ["1", "2", "3", "4"])
    assert not checkers.grade(bound.build_local("ex3", 0), ["1", "2", "4", "4"])
    assert not checkers.grade(bound.build_local("pr4", 0), ["1", "2", "3"])
    assert not checkers.grade(bound.build_local("b2", 0), ["1", "2", "3", "4"])
    b1 = bound.build_local("b1", 0)
    assert b1["answer_contract"]["answer_type"] == "ordered_matching"
    assert checkers.grade(b1, "k, f, h, g")
    assert not checkers.grade(b1, "f, g, h, k")
    assert not checkers.grade(b1, ["g", "f", "h", "k"])
    assert not checkers.grade(b1, ["k", "f", "h"])


def test_independent_original_answers(bound):
    answers = {
        "ex4": {"p1": "3/2", "p2": "2", "p3": "1"},
        "pr5": {"p1": "300", "p2": ["-1/3", "2"], "p3": ["-2", "1"]},
        "ex5": {"order": "a>b>c"},
        "pr6": {"order": "a<b<c"},
        "ex6": {"p1": "0<x<2", "p2": "x>2"},
        "pr7": {"p1": "x>-1", "p2": "[-2,1]"},
        "ex7": {"choice": "4"},
        "pr8": {"time": "t>40"},
        "ex8": {"simple": "1300000", "compound": "1343916"},
        "pr9": {"difference": "9693"},
        "b3": {"p1": "1/4", "p2": "3"},
        "b4": {"order": "a>b>c"},
        "b5": {"p1": "x<-2", "p2": "(0,1)"},
        "b6": {"x": "32"},
        "b7": {"amount": "185749"},
        "a8": {"solution": "(-1,6)"},
        "a9": {"half_life": "24"},
        "a10": {"a": "sqrt(2)"},
        "pr3": {"f": "5"},
    }
    for key, expected in answers.items():
        q = bound.build_local(key, 0)
        assert q["answer"] == expected, key
        assert checkers.grade(q, {"f":"5^x"} if key=="pr3" else expected), key
    assert bound.build_local("ex7", 0)["threshold"] == "x>22800"
    assert [bound.build_local(f"tf{i}", 0)["answer"]["choice"] for i in range(1, 6)] == ["○", "×", "×", "○", "×"]


def test_domain_recomputes_anchors():
    assert domain.compound_rounded(1_000_000, Fraction(3, 100), 10) == 1_343_916
    assert domain.simple_rounded(1_000_000, Fraction(3, 100), 10) == 1_300_000
    assert domain.interest_difference(1_000_000, Fraction(25, 1000), 6) == 9_693
    assert domain.compound_rounded(100_000, Fraction(35, 1000), 18) == 185_749
    assert domain.strict_decay_threshold(3200, 100, 8) == 40
    assert domain.inverse_half_life_time(200, Fraction(25, 2), 8) == 32
    assert domain.other_half_life(30, 120, 2) == 24
    assert domain.reflection_base(Fraction(1, 5)) == 5


def test_equivalent_keyboard_notation(bound):
    assert checkers.grade(bound.build_local("ex4", 0), {"p1": r"\frac{3}{2}", "p2": "x=2", "p3": "1"})
    assert checkers.grade(bound.build_local("pr5", 0), {"p1": "300", "p2": r"\{2,-\frac{1}{3}\}", "p3": "x=1, x=-2"})
    assert not checkers.grade(bound.build_local("pr5", 0), {"p1": "300", "p2": "2", "p3": "-2, 1"})
    assert not checkers.grade(bound.build_local("pr5", 0), {"p1": "300", "p2": "-1/3, 2, 2", "p3": "-2, 1"})
    assert not checkers.grade(bound.build_local("pr5", 0), {"p1": "300", "p2": "-1/3, 2, 0", "p3": "-2, 1"})
    assert checkers.grade(bound.build_local("a10", 0), r"\sqrt{2}")
    assert checkers.grade(bound.build_local("a10", 0), "2^{1/2}")
    assert checkers.grade(bound.build_local("a10", 0), r"2^{\frac{1}{2}}")
    assert not checkers.grade(bound.build_local("a10", 0), "2")
    assert checkers.grade(bound.build_local("ex5", 0), "c<b<a")
    assert not checkers.grade(bound.build_local("ex5", 0), "a<b<c")
    assert checkers.grade(bound.build_local("pr3", 0), r"f(x)=5^{x}")
    assert checkers.grade(bound.build_local("pr3", 0), r"\left(\frac{1}{5}\right)^{-x}")
    assert not checkers.grade(bound.build_local("pr3", 0), r"\left(\frac{1}{5}\right)^{x}")
    assert checkers.grade(bound.build_local("ex8", 0), {"simple": "1,300,000", "compound": "1,343,916元"})
    assert checkers.grade(bound.build_local("ex8", 0), {"simple": "130萬元", "compound": "1343916"})
    assert checkers.grade(bound.build_local("b7", 0), "185,749")
    assert checkers.grade(bound.build_local("tf1", 0), "○")
    assert not checkers.grade(bound.build_local("tf1", 0), "╳")


def test_solution_sets_preserve_strictness_and_endpoints(bound):
    pr8 = bound.build_local("pr8", 0)
    assert checkers.grade(pr8, "t > 40")
    assert checkers.grade(pr8, "40<t")
    assert checkers.grade(pr8, r"t>40")
    assert not checkers.grade(pr8, "t>=40")
    assert not checkers.grade(pr8, r"t\ge 40")
    assert not checkers.grade(pr8, "t>39")
    assert not checkers.grade(pr8, "[40,inf)")

    pr7 = bound.build_local("pr7", 0)
    assert checkers.grade(pr7, {"p1": "x>-1", "p2": r"-2\le x\le 1"})
    assert checkers.grade(pr7, {"p1": "-1<x", "p2": "[-2, 1]"})
    assert not checkers.grade(pr7, {"p1": "x>-1", "p2": "(-2,1)"})
    assert not checkers.grade(pr7, {"p1": "x>=-1", "p2": "[-2,1]"})

    b5 = bound.build_local("b5", 0)
    assert checkers.grade(b5, {"p1": "x<-2", "p2": "0<x<1"})
    assert checkers.grade(b5, {"p1": r"(-\infty,-2)", "p2": "(0,1)"})
    assert not checkers.grade(b5, {"p1": "x<=-2", "p2": "(0,1)"})
    assert not checkers.grade(b5, {"p1": "x<-2", "p2": "[0,1]"})
    assert not checkers.grade(b5, {"p1": "x<-2", "p2": "0<x<1 or 2<x<3"})

    a8 = bound.build_local("a8", 0)
    assert checkers.grade(a8, "-1<x<6")
    assert not checkers.grade(a8, "[-1,6]")
    ex6 = bound.build_local("ex6", 0)
    assert checkers.grade(ex6, {"p1": "(0,2)", "p2": "x>2"})
    assert not checkers.grade(ex6, {"p1": "[0,2]", "p2": "x>2"})


def test_rejects_unsafe_or_incomplete_submissions(bound):
    q = bound.build_local("b6", 0)
    for bad in ["__import__('os')", "eval(1)", "32+0*x", "", "32; 1"]:
        assert not checkers.grade(q, bad)
    ex4 = bound.build_local("ex4", 0)
    assert not checkers.grade(ex4, {"p1": "3/2", "p2": "2"})
    assert not checkers.grade(ex4, {"p1": "3/2", "p2": "2", "p3": "1", "extra": "0"})
    assert not checkers.grade(ex4, {})


@pytest.mark.parametrize("key", [key for key in src.ORDER if key not in src.FIGURED])
def test_canonical_answers_grade(bound, key):
    for seed in range(6):
        q = bound.build_local(key, seed)
        if key in src.DRAWINGS:
            assert q["answer"] == {"drawing": ""}
            continue
        entered={"f":q["answer"]["f"]+"^x"} if key=="pr3" else q["answer"]
        assert checkers.grade(q, entered), (key, seed, q["answer"], q["question_text"])


@pytest.mark.parametrize("key", [key for key in src.ORDER if key not in src.FIXED])
def test_variants_change_stem_and_answer(bound, key):
    questions = [bound.build_local(key, seed) for seed in range(1, 7)]
    assert len({q["question_text"] for q in questions}) >= 2, key
    assert len({json.dumps(q["answer"], ensure_ascii=False, sort_keys=True) for q in questions}) >= 2, key
    for q in questions:
        assert q["question_text"] != src.ORIGINAL[key]


def test_hints_and_format_examples_do_not_disclose_answers(bound):
    for key in src.ORDER:
        for seed in (0, 1, 2):
            q = bound.build_local(key, seed)
            hints = " ".join(q["tutor_hints"])
            assert hints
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


def test_subtask_methods_remain_distinct(bound):
    assert bound.build_local("pr3", 0)["operation"] == "m3a_u05_axis_reflection"
    assert bound.build_local("ex3", 0)["operation"] == "m3a_u05_graph_interpretation"
    assert bound.build_local("ex1", 0)["operation"] != bound.build_local("ex3", 0)["operation"]
    assert "quadratic_exponent" in bound.build_local("pr5", 0)["subtask_methods"]
    assert "positive_substitution" in bound.build_local("ex4", 0)["subtask_methods"]
    assert bound.build_local("ex5", 0)["operation"] != bound.build_local("pr6", 0)["operation"]
    assert bound.build_local("pr7", 0)["operation"] != bound.build_local("b5", 0)["operation"]
    assert len({bound.build_local(key, 0)["operation"] for key in ("ex7", "pr8", "b6", "a9")}) == 4
    assert len({bound.build_local(key, 0)["operation"] for key in ("ex8", "pr9", "b7", "a10")}) == 4


def test_chapter_regeneration_changes_only_current_item(bound):
    previous = bound.chapter([0] * 15)
    changed = bound.regenerate_chapter_item(previous, 7, 2)
    assert changed[7]["question_text"] != previous[7]["question_text"]
    assert all(changed[i] is previous[i] for i in range(15) if i != 7)
    assert [q["chapter_position"] for q in changed] == list(range(1, 16))


def test_binding_rejects_changed_snapshot(tmp_path):
    copy = tmp_path / "verified-stage1.json"
    copy.write_bytes(SNAPSHOT.read_bytes() + b" ")
    with pytest.raises(ValueError):
        binding.ReviewedBinding(copy)

def test_reviewed_boundaries_units_choice_and_budget(bound):
    q=bound.build_local("pr8",0)
    for value in ("40", "40天", "t>40"):
        assert checkers.grade(q,value)
    for value in ("40年", "t>=40", "41", "t=39"):
        assert not checkers.grade(q,value)
    assert checkers.grade(bound.build_local("b6",0),"32天")
    assert not checkers.grade(bound.build_local("b6",0),"32年")
    assert checkers.grade(bound.build_local("a9",0),"24小時")
    assert not checkers.grade(bound.build_local("a9",0),"24天")
    assert checkers.grade(bound.build_local("b7",0),"185,749元")
    assert not checkers.grade(bound.build_local("b7",0),"185749克")
    assert not checkers.multi_choice_equal("(1)(2)(3)9",[1,2,3])
    assert not checkers.multi_choice_equal("(1)(2) (2)(3)",[1,2,3])
    assert checkers.multi_choice_equal("(1)(2)(3)",[1,2,3])
    assert checkers.grade(bound.build_local("pr3",0),r"f(x)=\left(\frac{1}{5}\right)^{-x}")
    assert not checkers.grade(bound.build_local("pr3",0),"5")
    assert len(domain.interval_from_quadratic([Fraction(0),Fraction(2)],opens_upward=True,strict=True,want_positive_region=False))==1
    # On this ordinary input, rounding each total before subtraction yields a different integer.
    assert domain.interest_difference(11,Fraction(1,10),3)==0
    assert not checkers.grade(bound.build_local("a10",0),"2^25")
    assert not checkers.grade(bound.build_local("a10",0),"sqrt(1000001)")
