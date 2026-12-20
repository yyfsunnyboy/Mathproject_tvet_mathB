"""Isolated candidate checks for Math 3A Unit 2. Does not publish or open a live DB."""
from math import cos, pi, sin, tan
import json
from pathlib import Path

import pytest
from sympy import Rational, pi as spi, simplify

from agent_domains_candidate.gh_math3a_u02_review_dispatch import PINS, build, planned_type
from agent_domains_candidate.math3a_u02_trig_graphs import checkers, domain, source_contracts as graphs
from core.practice_student_payload import student_question_payload

ROOT = Path(__file__).resolve().parents[1]
SNAP = json.loads((ROOT / "instance/u02_verified_source/verified-stage1.json").read_text(encoding="utf-8"))
ROWS = {row["id"]: row for row in SNAP["rows"]}
DRAWING = set(PINS["drawing_original_fallback"])
VARIANT_IDS = [sid for sid in ROWS if sid not in DRAWING]


def _independent_order(fn, xs):
    scored = sorted(((sin(x) if fn == "sin" else cos(x), name) for name, x in zip("abcd", xs)), reverse=True)
    return ">".join(name for _, name in scored)


def _independent_sine_line(den):
    hits = [0.0]
    step, prev, x = 0.0004, 0.0, 0.0004
    while x <= den + 1e-12:
        cur = sin(x) - x / den
        if prev * cur < 0 or cur == 0:
            if abs(x - hits[-1]) > 1e-3:
                hits.append(x)
        prev = cur
        x += step
    return len(hits)


def test_dispatch_rejects_changed_source_and_hides_answers():
    row = dict(ROWS[2101384])
    row["source_description"] = row["source_description"]
    q = build(row, 3)
    assert q["problem_type_id"] == planned_type(2101384)
    public = student_question_payload(q)
    assert not {"answer", "correct_answer", "reference_solution"} & public.keys()
    with pytest.raises(ValueError):
        build({**row, "problem_text": row["problem_text"] + "x"}, 3)
    with pytest.raises(ValueError):
        build({**row, "linked_example": "例題1"}, 3)


@pytest.mark.parametrize("sid", sorted(ROWS))
def test_every_source_builds_and_grades_own_answer(sid):
    q = graphs.build(ROWS[sid], 0)
    assert q["question_text"]
    assert q["explanation_steps"]
    assert q["linked_example"] == ROWS[sid]["linked_example"]
    assert checkers.grade(q, q["answer"])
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
    example = str(q["answer_contract"].get("answer_format_example") or "")
    if example:
        assert example != str(q["answer"])


@pytest.mark.parametrize("sid", VARIANT_IDS)
def test_variant_seeds_change_stem_or_parameters(sid):
    stems = {graphs.build(ROWS[sid], seed)["question_text"] for seed in range(8)}
    facts = {json.dumps(graphs.build(ROWS[sid], seed)["figure_facts"], sort_keys=True, default=str) for seed in range(8)}
    assert len(stems) >= 2 or len(facts) >= 2


@pytest.mark.parametrize("sid", sorted(DRAWING))
def test_drawing_items_keep_original_stem_and_do_not_claim_autograded_sketch(sid):
    q = graphs.build(ROWS[sid], 5)
    assert q["question_text"] == ROWS[sid]["problem_text"]
    assert q["generator_mode"] == "original_fallback"
    assert q["drawing_ungraded"] is True
    assert q.get("image_base64")
    assert checkers.grade(q, q["answer"])


def test_figure_facts_match_independent_math():
    q = graphs.build(ROWS[2101384], 0)
    assert q["answer"]["period"] == r"6\pi" or q["answer"]["period"] == "6\\pi" or "6" in str(q["answer"]["period"])
    facts = graphs.build(ROWS[2101384], 4)["figure_facts"]
    rebuilt = graphs.build(ROWS[2101384], 4)
    period = domain.period_of(Rational(facts["b"]))
    assert checkers.check_scalar(rebuilt["answer"]["period"], domain.tex_pi(period))
    assert rebuilt["answer"]["max"] == str(facts["a"])

    phase = graphs.build(ROWS[2101382], 2)
    h = simplify(phase["figure_facts"]["h"])
    start = simplify(phase["figure_facts"]["start"])
    assert simplify(start - h) == 0
    assert checkers.grade(phase, phase["answer"])

    model = graphs.build(ROWS[2101398], 3)
    blade, hub, seconds = model["figure_facts"]["blade"], model["figure_facts"]["hub"], model["figure_facts"]["seconds"]
    assert model["answer"]["a"] == str(blade) and model["answer"]["c"] == str(hub)
    assert checkers.check_scalar(model["answer"]["b"], domain.tex_pi(2 * spi / seconds))
    assert str(blade) in model["question_text"] and str(hub) in model["question_text"]

    original_sine = graphs.build(ROWS[2101401], 0)
    assert int(original_sine["answer"]) == 4
    sine = graphs.build(ROWS[2101401], 1)
    den = sine["figure_facts"]["den"]
    assert int(sine["answer"]) == _independent_sine_line(den)
    assert f"/{den}" in sine["question_text"] or f"{{{den}}}" in sine["question_text"] or str(den) in sine["question_text"]

    osc = graphs.build(ROWS[2101414], 0)
    assert set(osc["answer"]) == {"a", "b", "rps"}
    assert "(1)" in osc["question_text"] and "(2)" in osc["question_text"]
    params = domain.oscilloscope_ab(osc["figure_facts"]["a"], osc["figure_facts"]["grids"], Rational(osc["figure_facts"]["dt"]))
    assert checkers.check_scalar(osc["answer"]["b"], domain.tex_pi(params["b"]))
    variant = graphs.build(ROWS[2101414], 6)
    assert variant["image_base64"] and str(variant["figure_facts"]["a"]) in {"8", "10", "12"}


def test_pi_fraction_interval_and_equivalent_answers():
    ineq = graphs.build(ROWS[2101413], 0)
    canonical = ineq["answer"]
    assert checkers.grade(ineq, canonical)
    assert checkers.grade(ineq, r"[\pi/3,5\pi/3]\cup[7\pi/3,11\pi/3]")
    assert checkers.grade(ineq, r"[\frac{\pi}{3},\frac{5\pi}{3}] \cup [\frac{7\pi}{3},\frac{11\pi}{3}]")
    assert not checkers.grade(ineq, r"[0,\pi]")
    roots = graphs.build(ROWS[2101416], 0)
    assert checkers.grade(roots, roots["answer"])
    assert checkers.grade(roots, r"\frac{\pi}{3},\frac{5\pi}{3}")
    assert checkers.grade(roots, r"5\pi/3, \pi/3")
    assert not checkers.grade(roots, r"\pi/3")
    freq = graphs.build(ROWS[2101395], 0)
    assert checkers.grade(freq, r"\frac{2}{3}")
    assert checkers.grade(freq, "2/3")
    half = graphs.build(ROWS[2101394], 0)
    assert checkers.grade(half, {**half["answer"], "p1_max": "1/2", "p1_min": "-1/2"})
    compare = graphs.build(ROWS[2101388], 0)
    order = _independent_order("sin", [1, 2, 3, 4])
    assert compare["answer"] == order
    reversed_order = "<".join(reversed(order.split(">")))
    assert checkers.grade(compare, reversed_order)
    assert not checkers.grade(compare, "a>b>c>d")


def test_chapter_resample_does_not_change_neighbors():
    seeds = [10 + i for i in range(17)]
    first = graphs.chapter_bundle(seeds)
    changed = list(seeds)
    changed[7] = 99
    second = graphs.chapter_bundle(changed)
    assert [q["textbook_example_id"] for q in first] == [w["source_id"] for w in PINS["worksheet"]]
    assert len(first) == 17
    rebuilt = graphs.build(ROWS[PINS["worksheet"][7]["source_id"]], 99)
    assert second[7]["question_text"] == rebuilt["question_text"]
    assert second[7]["answer"] == rebuilt["answer"]
    for i, (a, b) in enumerate(zip(first, second)):
        if i == 7:
            continue
        assert a["question_text"] == b["question_text"]
        assert a["answer"] == b["answer"]
        assert a["figure_facts"] == b["figure_facts"]
    tf = first[0]
    assert tf["answer_contract"]["answer_type"] == "single_choice"
    assert "○" in tf["question_text"] or "打" in tf["question_text"]



def test_peak_trough_exact_intersections_include_textbook_and_generated_figures():
    from sympy import sin

    samples = [graphs.build(ROWS[2101417], seed) for seed in range(17)]
    assert samples[0]["answer"]["AB"] == "8"
    assert samples[0]["answer"]["BC"] == "4"
    assert len({q["question_text"] for q in samples[1:]}) > 1
    for q in samples:
        facts = q["figure_facts"]
        b = simplify(facts["b"])
        a = facts["py"]
        assert simplify(a * sin(b * facts["px"])) == a
        assert simplify(a * sin(b * facts["qx"])) == -a
        A, B, C = (facts[key] for key in "ABC")
        assert A < 0 < facts["px"] < B < facts["qx"] < C
        for x in (A, B, C):
            assert simplify(a * sin(b * x)) == facts["level"]
        manual = {"a": str(a), "b": str(b), "AB": str(B - A), "BC": str(C - B)}
        assert checkers.grade(q, manual)
        assert not checkers.grade(q, {**manual, "AB": str(C - A)})
        assert q["image_base64"].startswith("data:image/png;base64,")


def test_phase_and_moon_plots_use_exact_labels_and_unique_choices():
    assert domain.pi_label(spi / 3) == "π/3"
    assert domain.pi_label(-7 * spi / 3) == "−7π/3"
    assert domain.pi_label(3 * spi) == "3π"
    h = graphs.build(ROWS[2101415], 0)
    assert simplify(h["figure_facts"]["start"]) == -3 * spi / 5
    assert checkers.grade(h, r"7\pi/5")
    assert not checkers.grade(h, r"-3\pi/5")
    moon_id = 2101387
    correct_labels = set()
    for seed in range(17):
        q = graphs.build(ROWS[moon_id], seed)
        period_choice = next(part for part in q["answer_contract"]["parts"] if part["key"] == "period_choice")
        choices = period_choice.get("choices") or q["choices"]
        assert len({choice["text"] for choice in choices}) == 5
        label = q["answer"]["period_choice"]
        selected = next(text["text"] for text in choices if text["label"] == label)
        assert float(selected.removesuffix("天")) * 2 == q["figure_facts"]["span"]
        if seed:
            correct_labels.add(label)
        assert checkers.grade(q, q["answer"])
    assert len(correct_labels) >= 3


@pytest.mark.parametrize("sid", (2101389, 2101402, 2101407, 2101412, 2101416, 2101418))
def test_rebuilds_change_positive_seed_problem_not_just_seed_zero(sid):
    qs = [graphs.build(ROWS[sid], seed) for seed in range(1, 17)]
    assert len({(q["question_text"], str(q.get("choices")), str(q.get("image_base64"))) for q in qs}) >= 2
    assert len({str(q["answer"]) for q in qs}) >= 2


def test_generated_cosine_equations_have_exact_complete_solution_sets():
    from sympy import cos, sin

    for seed in range(17):
        q = graphs.build(ROWS[2101416], seed)
        facts = q["figure_facts"]
        roots = [simplify(x) for x in facts["roots"]]
        assert len(roots) == (1 if abs(Rational(facts["cos_value"])) == 1 else 2)
        for x in roots:
            assert 0 <= x < 2 * spi
            assert simplify(2 * sin(x)**2 + facts["b"] * cos(x) + facts["c"]) == 0
        assert checkers.grade(q, ",".join("x=" + str(x) for x in roots))
        assert not checkers.grade(q, ",".join(str(x) for x in roots + [2*spi]))


def test_valid_native_typing_alternatives():
    cmp = graphs.build(ROWS[2101411], 1)
    assert checkers.grade(cmp, cmp["answer"].replace(">", "＞"))
    q = graphs.build(ROWS[2101389], 0)
    assert checkers.grade(q, {"is_root": "不是解", "count": "2"})
    assert not checkers.grade(q, {"is_root": "是解", "count": "2"})
    assert checkers.check_scalar("(2π)/6", r"\frac{\pi}{3}")



def test_verified_db_adapter_works_without_snapshot_and_rejects_wrong_source(monkeypatch):
    import base64
    from hashlib import sha256

    row = ROWS[2101417]
    fixture_original = graphs.build(row, 0)
    fixture_variant = graphs.build(row, 5)
    pin = {"source_label": row["source_description"], "skill": row["skill_id"],
           "linked_example": row["linked_example"],
           "stem_sha256": sha256(row["problem_text"].encode("utf-8")).hexdigest(),
           "figure_sha256": [image["sha256"] for image in row["images"]]}
    source = {k: row[k] for k in ("id", "skill_id", "source_description", "problem_text")}
    asset = base64.b64decode(fixture_original["image_base64"].split(",", 1)[1])
    loads = []

    def no_fixture():
        raise AssertionError("release adapter attempted to load private fixture")

    def provided(sid, index, digest):
        loads.append((sid, index, digest))
        return asset

    monkeypatch.setattr(graphs, "_fixture_rows", no_fixture)
    assert graphs.build_verified_row(source, 5, pin=pin) == fixture_variant
    assert not loads
    assert graphs.build_verified_row(source, 0, pin=pin, load_figure=provided) == fixture_original
    assert loads == [(source["id"], 0, pin["figure_sha256"][0])]
    with pytest.raises(ValueError, match="integrity"):
        graphs.build_verified_row(source, 0, pin=pin, load_figure=lambda *_: asset+b"\0")
    with pytest.raises(ValueError, match="unavailable"):
        graphs.build_verified_row(source, 0, pin=pin)
    with pytest.raises(ValueError, match="identity"):
        graphs.build_verified_row({**source, "problem_text": source["problem_text"]+"\n"}, 5, pin=pin)
    with pytest.raises(ValueError, match="identity"):
        graphs.build_verified_row({**source, "skill_id": "wrong_skill"}, 5, pin=pin)
