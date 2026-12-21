"""Isolated candidate checks for Math 3A Unit 3. Does not publish or open a live DB."""
from hashlib import sha256
import base64
import json
from pathlib import Path

import pytest
from sympy import Rational, simplify, sqrt

from agent_domains_candidate.gh_math3a_u03_review_dispatch import PINS, build, planned_type
from agent_domains_candidate.math3a_u03_angle_formulas import checkers, domain, source_contracts as formulas
from core.practice_student_payload import student_question_payload

ROOT = Path(__file__).resolve().parents[1]
SNAP_PATH = ROOT / "instance/u03_verified_source/verified-stage1.json"
SNAP = json.loads(SNAP_PATH.read_text(encoding="utf-8"))
ROWS = {row["id"]: row for row in SNAP["rows"]}
ORIGINAL = set(formulas.ORIGINAL_FIGURE)
VARIANT_IDS = [sid for sid in ROWS if sid not in ORIGINAL]


def test_fixture_hash_and_ten_figures():
    assert sha256(SNAP_PATH.read_bytes()).hexdigest() == formulas.SNAPSHOT_SHA256
    images = [image for row in ROWS.values() for image in row["images"]]
    assert len(images) == 10
    for image in images:
        assert sha256((SNAP_PATH.parent / image["file"]).read_bytes()).hexdigest() == image["sha256"]


def test_dispatch_rejects_changed_source_and_hides_answers():
    row = dict(ROWS[2101420])
    q = build(row, 3)
    assert q["problem_type_id"] == planned_type(2101420)
    assert q["runtime_enabled"] is False
    public = student_question_payload(q)
    assert not {"answer", "correct_answer", "reference_solution", "explanation_steps"} & public.keys()
    with pytest.raises(ValueError):
        build({**row, "problem_text": row["problem_text"] + "x"}, 3)
    with pytest.raises(ValueError):
        build({**row, "linked_example": "例題1"}, 3)


@pytest.mark.parametrize("sid", sorted(ROWS))
@pytest.mark.parametrize("seed", [0, 1, 4, 9])
def test_every_source_builds_and_grades_own_answer(sid, seed):
    q = formulas.build(ROWS[sid], seed)
    assert q["question_text"]
    assert q["explanation_steps"]
    assert q["linked_example"] == ROWS[sid]["linked_example"]
    assert q["skill_id"] == ROWS[sid]["skill_id"]
    assert checkers.grade(q, q["answer"]), (sid, seed, q["answer"])
    if q["answer_contract"]["answer_type"] == "multi_part":
        wrong = dict(q["answer"])
        key = next(iter(wrong))
        wrong[key] = "99991"
        assert not checkers.grade(q, wrong)
        missing = dict(q["answer"])
        missing.pop(key)
        assert not checkers.grade(q, missing)
    elif q["answer_contract"]["answer_type"] in {"single_choice", "multi_choice"}:
        assert not checkers.grade(q, "Z")
    else:
        assert not checkers.grade(q, "not-an-answer")
    for hint in q["tutor_hints"]:
        assert hint
    assert q["tutor_policy"] == "hint_only_no_answer"


@pytest.mark.parametrize("sid", VARIANT_IDS)
def test_variant_seeds_change_stem(sid):
    stems = {formulas.build(ROWS[sid], seed)["question_text"] for seed in range(8)}
    assert len(stems) >= 2, sid


@pytest.mark.parametrize("sid", sorted(ORIGINAL))
def test_complex_figures_keep_original_stem_image_and_grade(sid):
    row = ROWS[sid]
    for seed in (0, 3, 8):
        q = formulas.build(row, seed)
        stem = row["problem_text"]
        if sid == 2101428:
            stem = stem.split("\n(1)", 1)[0]
        if sid == 2101456:
            stem = "\n".join(line for line in stem.splitlines() if not line.startswith("①"))
        assert q["question_text"] == stem
        assert q["generator_mode"] == "original_fallback"
        raw = base64.b64decode(q["image_base64"].split(",", 1)[1])
        assert sha256(raw).hexdigest() == row["images"][0]["sha256"]
        assert checkers.grade(q, q["answer"])
    if sid == 2101456:
        q = formulas.build(row, 0)
        assert set(q["answer"]) == {"p1", "p2"}
        assert q["answer"]["p1"] == "B"
        assert q["figure_placement"] == "stem"


def test_original_answers_match_independent_calculation():
    assert formulas.build(2101420, 0)["answer"] == {"p1": r"\frac{\sqrt{6} + \sqrt{2}}{4}", "p2": r"\frac{1}{2}"} or checkers.grade(
        formulas.build(2101420, 0), {"p1": r"(\sqrt{6}+\sqrt{2})/4", "p2": "1/2"})
    assert checkers.grade(formulas.build(2101429, 0), {"p1": "16/65", "p2": "-63/65"})
    assert checkers.grade(formulas.build(2101433, 0), {"p1": r"(-6-4\sqrt{5})/15", "p2": r"(-8+3\sqrt{5})/15"})
    assert checkers.grade(formulas.build(2101434, 0), {"p1": "1", "p2": "45"})
    line = formulas.build(2101431, 0)
    assert checkers.grade(line, {"tan_alpha": "3", "tan_beta": "1/2", "angles": "135, 45"})
    assert checkers.grade(formulas.build(2101432, 0), {"sin": "-24/25", "cos": "7/25", "tan": "-24/7"})
    assert checkers.grade(formulas.build(2101436, 0), {"sin": r"-3\sqrt{7}/8", "cos": "1/8", "tan": r"-3\sqrt{7}"})
    assert checkers.grade(formulas.build(2101444, 0), "-24/25")
    assert checkers.grade(formulas.build(2101446, 0), "8/9")
    assert checkers.grade(formulas.build(2101445, 0), "10/3")
    assert checkers.grade(formulas.build(2101447, 0), "5/3")
    assert checkers.grade(formulas.build(2101448, 0), "23/27")
    assert checkers.grade(formulas.build(2101454, 0), {
        "sin": r"\sqrt{2-\sqrt{2}}/2", "cos": r"\sqrt{2+\sqrt{2}}/2", "tan": r"\sqrt{2}-1"})
    assert checkers.grade(formulas.build(2101457, 0), {"sin": r"(\sqrt{6}-\sqrt{2})/4", "cos": r"(\sqrt{6}+\sqrt{2})/4"})
    assert checkers.grade(formulas.build(2101455, 0), {"sin": r"2\sqrt{5}/5", "cos": r"-\sqrt{5}/5", "tan": "-2"})
    assert checkers.grade(formulas.build(2101458, 0), {"sin": r"3\sqrt{10}/10", "cos": r"\sqrt{10}/10", "tan": "3"})
    assert checkers.grade(formulas.build(2101456, 0), {"p1": "B", "p2": "3/2"})
    assert checkers.grade(formulas.build(2101459, 0), "3/7")
    assert [formulas.build(sid, 0)["answer"] for sid in (2101437, 2101426, 2101460, 2101449, 2101438)] == ["B", "B", "B", "A", "A"]
    assert checkers.grade(formulas.build(2101439, 0), {"p1": r"\sqrt{3}/2", "p2": "-1/2", "p3": r"\sqrt{3}"})
    assert checkers.grade(formulas.build(2101427, 0), r"(-3-4\sqrt{3})/10")
    assert checkers.grade(formulas.build(2101440, 0), "-1/3")
    assert checkers.grade(formulas.build(2101441, 0), "45°, 135°")
    assert checkers.grade(formulas.build(2101450, 0), {"p1": "24/25", "p2": "7/25", "p3": "24/7"})
    assert checkers.grade(formulas.build(2101442, 0), r"\sqrt{3}/3")
    assert checkers.grade(formulas.build(2101461, 0), r"\sqrt{2+\sqrt{2}}/2")
    assert checkers.grade(formulas.build(2101462, 0), {"p1": r"\sqrt{3}/3", "p2": r"-\sqrt{6}/3", "p3": r"-\sqrt{2}/2"})
    assert checkers.grade(formulas.build(2101451, 0), "100")
    assert formulas.build(2101428, 0)["answer"] == ["A", "B", "C", "E"]
    assert not checkers.grade(formulas.build(2101428, 0), ["A", "B", "C", "D", "E"])
    assert checkers.grade(formulas.build(2101443, 0), {"p1": "1", "p2": "45"})
    assert checkers.grade(formulas.build(2101452, 0), "24/25")
    adv = formulas.build(2101453, 0)
    assert checkers.grade(adv, {"p1": r"\tan 2\theta", "p2": "30°"})
    assert not checkers.grade(adv, {"p1": r"\tan 2\theta", "p2": "60°, 30°"})
    assert checkers.grade(adv, {"p1": r"2\tan\theta/(1-\tan^2\theta)", "p2": "{30}"})
    assert not checkers.grade(adv, {"p1": r"\tan 2\theta", "p2": "45"})


def test_figures_follow_sources_and_multipart_fields_remain():
    for sid, row in ROWS.items():
        q = formulas.build(row, 0)
        if row["images"]:
            raw = base64.b64decode(q["image_base64"].split(",", 1)[1])
            assert sha256(raw).hexdigest() == row["images"][0]["sha256"]
            assert q["requires_handwriting"] is True
        else:
            assert "image_base64" not in q
        for marker in ("(1)", "(2)", "(3)"):
            if sid != 2101428 and marker in row["problem_text"]:
                assert marker in q["question_text"]
    for sid in (2101439, 2101450, 2101462):
        assert len(formulas.build(sid, 0)["answer"]) == 3
    for sid in (2101443, 2101453):
        assert len(formulas.build(sid, 0)["answer"]) == 2
    multi = formulas.build(2101428, 2)
    assert multi["answer_contract"]["answer_type"] == "multi_choice"
    assert multi["figure_placement"] == "stem"
    assert multi.get("image_base64")


def test_domain_boundaries():
    with pytest.raises(ValueError):
        domain.exact_tan_deg(90)
    with pytest.raises(ValueError):
        domain.tan_sum(1, 1)
    with pytest.raises(ValueError):
        domain.tan_diff(1, -1)
    assert domain.line_included_angles(1, -1) == (90, 90)
    assert simplify(domain.missing_ratio(Rational(3, 5), "sin", 2) + Rational(4, 5)) == 0
    assert simplify(domain.half_angle(Rational(-3, 5), 2)["cos"] + sqrt(5) / 5) == 0
    assert domain.triple_sine(Rational(1, 3)) == Rational(23, 27)


def test_chapter_order_and_single_item_resample():
    seeds = [10 + i for i in range(18)]
    first = formulas.chapter_bundle(seeds)
    second = formulas.regenerate_chapter_item(seeds, 8, 99)
    assert [q["textbook_example_id"] for q in first] == [w["source_id"] for w in PINS["worksheet"]]
    assert [q["chapter_header"] for q in first] == [f"第 {i} 題／共 18 題" for i in range(1, 19)]
    assert all(q["records_skill_mastery"] is False and q["shows_total_score"] is False for q in first)
    rebuilt = formulas.build(ROWS[PINS["worksheet"][7]["source_id"]], 99)
    assert second[7]["question_text"] == rebuilt["question_text"]
    for i, (a, b) in enumerate(zip(first, second)):
        if i == 7:
            continue
        assert a["question_text"] == b["question_text"]
        assert a["answer"] == b["answer"]
        assert a.get("image_base64") == b.get("image_base64")
    for q in first[:5]:
        assert q["answer_contract"]["answer_type"] == "single_choice"
        assert [c["text"] for c in q["choices"]] == ["○", "╳"]
    for q in first:
        if q["answer_contract"]["answer_type"] not in {"single_choice", "multi_choice"}:
            assert "nth_root" in q["keyboard_groups"]
            assert "angle" in q["keyboard_groups"]

def test_unit03_repaired_worksheet_grading_and_choices():
    ex3_pairs = set()
    q15_false_letters = set()
    q18_solutions = set()
    for seed in range(24):
        ex3 = formulas.build(2101425, seed)
        ex3_pairs.add(tuple(ex3["answer"].values()))
        q15 = formulas.build(2101428, seed)
        assert "\n(1)" not in q15["question_text"]
        false = next(c for c in q15["choices"] if r"\overline{CE}" in c["text"])
        q15_false_letters.add(false["label"])
        assert set(q15["answer"]) == set("ABCDE") - {false["label"]}
        q16 = formulas.build(2101443, seed)
        assert q16["answer"]["p2"] in {"30", "45"}
        assert checkers.grade(q16, {"p1": "sqrt(3)/3" if q16["answer"]["p2"] == "30" else "1",
                                    "p2": q16["answer"]["p2"]})
        q18 = formulas.build(2101453, seed)
        sol, = q18["answer"]["p2"]
        q18_solutions.add(sol)
        assert "trig" in q18["keyboard_groups"]
        assert checkers.grade(q18, {"p1": r"\tan 2\theta", "p2": sol})
        assert not checkers.grade(q18, {"p1": r"\tan 2\theta", "p2": str(90 - float(sol))})
        assert not checkers.grade(q18, {"p1": r"\tan 2\theta", "p2": "45"})
    assert len(ex3_pairs) == 3
    assert len(q15_false_letters) >= 4
    assert q18_solutions == {"15", "22.5", "30", "60", "67.5"}
