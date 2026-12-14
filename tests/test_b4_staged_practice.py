"""End-to-end B4 staged practice using a scratch database and a test learner."""
from __future__ import annotations

import pytest

from _practice_served_question import stored_question
from core.b4_practice_policy import _skill_rows, b4_staged_types
from core.practice_type_mastery import get_skill_type_progress
from core import practice_question_store as store


_B4 = "vh_數學B4_"


@pytest.fixture(scope="module")
def staged_app(tmp_path_factory):
    from app import create_app
    from config import Config
    from models import SkillCurriculum, SkillInfo, User, db

    fixture = tmp_path_factory.mktemp("b4-staged") / "b4.db"
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(Config, "SQLALCHEMY_DATABASE_URI", f"sqlite:///{fixture.as_posix()}")
        mp.setenv("SEED_DB_ONLY", "1")
        mp.setenv("SECRET_KEY", "test-only-b4-staged-production-key-0123456789abcdef")
        app = create_app(production=True)
        app.config["CHAPTER_GENERATED_ASSESSMENT"] = False
        app.config.update(TESTING=True, SESSION_COOKIE_SECURE=False)
        with app.app_context():
            user = User(username="staged_b4", password_hash="unused", role="student", curriculum_code="vocational")
            db.session.add(user)
            for order, sid in enumerate(_skill_rows(), start=1):
                db.session.add(SkillInfo(
                    skill_id=sid, skill_en_name=sid, skill_ch_name=sid, category="fixture",
                    description="fixture", gemini_prompt="fixture", is_active=True,
                ))
                db.session.add(SkillCurriculum(
                    skill_id=sid, curriculum="vocational", grade=2, volume="數學B4",
                    chapter="1 排列組合", section="1-1", display_order=order,
                ))
            db.session.commit()
            uid = user.id
        yield app, uid


def _session(app, uid):
    client = app.test_client()
    with client.session_transaction() as sess:
        sess.update(_user_id=str(uid), _fresh=True)
    return client


def _correct_client_value(q):
    trusted = stored_question(q)
    expected = trusted["correct_answer"]
    if q.get("choices") and not isinstance(expected, (dict, list)):
        for opt in q["choices"]:
            if str(opt.get("value", opt.get("text"))) == str(expected):
                return opt["label"]
    return expected


def _grade(client, sid, q, value):
    r = client.post("/check_answer", json={
        "skill_id": sid, "question_uid": q["question_uid"],
        "problem_type_id": q["problem_type_id"], "answer": value,
    })
    return r.get_json()


def test_manual_and_unreviewed_skills_are_not_required():
    for suffix in ("TreeDiagramCounting", "PascalTriangle", "OpinionPollInterpretation", "UnknownFutureSkill"):
        assert b4_staged_types(_B4 + suffix) == {}


@pytest.mark.parametrize("sid", list(_skill_rows()))
def test_each_published_b4_type_is_served_and_checkable(staged_app, sid):
    app, uid = staged_app
    client = _session(app, uid)
    stage_types = b4_staged_types(sid)
    assert stage_types
    page = client.get(f"/practice/{sid}")
    assert page.status_code == 200 and 'id="b1-stage-panel"' in page.text, (sid, page.status_code)
    seen = set()
    for _ in stage_types:
        response = client.get("/get_next_question", query_string={
            "skill": sid, "mode": "type_rotation", "level": 1, "gen_seed": 19,
        })
        q = response.get_json()
        assert response.status_code == 200 and "question_uid" in q, (sid, response.status_code, q)
        key = q["mastery_problem_type_id"]
        assert stored_question(q)["mastery_problem_type_id"] == key
        assert key not in seen and q["practice_stage"] == stage_types[key], (sid, key, seen)
        assert "answer" not in q and "correct_answer" not in q
        if sid == _B4 + "BinomialTheorem":
            assert q.get("keyboard_groups") == (["binomial"] if key == "binomial_full_expansion_written" else [])
        seen.add(key)
        if len(seen) == 1:
            if key == "binomial_full_expansion_written":
                assert q.get("presentation_mode") == "short_answer" and not q.get("choices")
                assert q["answer_contract"]["required_form"] == "expanded"
                stem = q.get("new_question_text") or q["question_text"]
                wrong_form = stem.split(chr(36))[1]
                wrong = _grade(client, sid, q, wrong_form)
            else:
                wrong = _grade(client, sid, q, "__wrong__")
            assert wrong and wrong.get("correct") is False, (sid, key, wrong)
            response = client.get("/get_next_question", query_string={
                "skill": sid, "mode": "type_rotation", "level": 1, "gen_seed": 41, "resume": 1,
            })
            q = response.get_json()
            assert q["mastery_problem_type_id"] == key, (sid, q)
        submitted = _correct_client_value(q)
        if key == "binomial_full_expansion_written":
            import re

            # A reordered expanded polynomial remains a valid real student answer.
            terms = re.findall(r"[+-]?[^+-]+", submitted)
            reordered = "".join(
                term if term.startswith(("+", "-")) else "+" + term
                for term in reversed(terms)
            ).removeprefix("+")
            assert reordered != submitted
            submitted = reordered
        graded = _grade(client, sid, q, submitted)
        assert graded and graded.get("correct") is True, (sid, key, graded)
        assert graded["mastered_types"] == len(seen), (sid, key, graded)
    assert seen == set(stage_types)
    with app.app_context():
        assert get_skill_type_progress(uid, sid)["complete"]
    final = client.get(f"/practice/{sid}")
    assert final.status_code == 200 and 'id="b1-stage-panel"' in final.text



def test_b4_tutor_assisted_answer_and_stage_review_do_not_advance_mastery(staged_app):
    from core.practice_type_mastery import mark_question_assisted

    from models import User, db

    app, _ = staged_app
    with app.app_context():
        user = User(username="staged_b4_assisted", password_hash="unused", role="student", curriculum_code="vocational")
        db.session.add(user)
        db.session.commit()
        uid = user.id
    client = _session(app, uid)
    sid = _B4 + "FactorialNotation"
    params = {"skill": sid, "mode": "type_rotation", "level": 1}
    q = client.get("/get_next_question", query_string={**params, "gen_seed": 7}).get_json()
    with client.session_transaction() as state:
        mark_question_assisted(state, q["question_uid"])
    assisted = _grade(client, sid, q, _correct_client_value(q))
    assert assisted["correct"] and assisted["mastered_types"] == 0
    fresh = client.get("/get_next_question", query_string={**params, "gen_seed": 83, "resume": 1}).get_json()
    assert fresh["question_uid"] != q["question_uid"]
    assert fresh["mastery_problem_type_id"] == q["mastery_problem_type_id"]
    independent = _grade(client, sid, fresh, _correct_client_value(fresh))
    assert independent["correct"] and independent["mastered_types"] == 1
    review = client.get("/get_next_question", query_string={**params, "review_stage": "basic"}).get_json()
    assert review["practice_stage"] == "basic"
    reviewed = _grade(client, sid, review, _correct_client_value(review))
    assert reviewed["correct"] and reviewed["mastered_types"] == 1



@pytest.mark.parametrize(("suffix", "expected_type"), [
    ("TreeDiagramCounting", "tree_diagram_listing"),
    ("PascalTriangle", "pascal_triangle_handwriting"),
])
def test_legacy_b4_handwriting_routes_still_issue_questions_without_staged_credit(staged_app, suffix, expected_type):
    app, uid = staged_app
    client = _session(app, uid)
    sid = _B4 + suffix
    response = client.get("/get_next_question", query_string={"skill": sid, "level": 1})
    question = response.get_json()
    assert response.status_code == 200, question
    assert question["problem_type_id"] == expected_type
    assert question["answer_type"] == "handwriting"
    assert question["check_mode"] in ("ai_judged_free_response", "handwriting_ai_checked", "review_mode")
    assert "mastery_problem_type_id" not in question
    assert "correct_answer" not in question


def test_b4_chapter_entry_resolves_canonical_titles_and_original_alias():
    from core.routes.practice import _resolve_b4_chapter_adaptive_entry

    for chapter in ("1", "2"):
        resolved, hit = _resolve_b4_chapter_adaptive_entry(
            mode="chapter", curriculum="vocational", volume="數學B4", chapter_id=chapter, skill_ids="",
        )
        assert hit and resolved["volume"] == "數學B4" and resolved["chapter_id"] == chapter
    resolved, hit = _resolve_b4_chapter_adaptive_entry(
        mode="single", curriculum="", volume="", chapter_id="", skill_ids="1 排列組合",
    )
    assert hit and resolved["compat_path_used"]


@pytest.mark.parametrize("selector", [
    {"component_id": "src_3829"}, {"component": "src_3829"},
    {"textbook_example_id": "3829"}, {"problem_type": "histogram_distribution_update"},
])
def test_withheld_b4_histogram_is_not_issued(staged_app, selector):
    app, uid = staged_app
    client = _session(app, uid)
    sid = _B4 + "HistogramsAndFrequencyPolygons"
    r = client.get("/get_next_question", query_string={"skill": sid, **selector})
    assert r.status_code == 422 and r.get_json()["error_code"] == "B4_ITEM_UNAVAILABLE"


def test_other_histograms_still_issue_and_withheld_type_is_not_a_denominator(staged_app):
    app, uid = staged_app
    client = _session(app, uid)
    sid = _B4 + "HistogramsAndFrequencyPolygons"
    for component in ("src_3826", "src_3827", "src_3828"):
        r = client.get("/get_next_question", query_string={"skill": sid, "component_id": component, "gen_seed": 19})
        assert r.status_code == 200 and r.get_json()["component_id"] == component
    assert "histogram_distribution_update" not in b4_staged_types(sid)



def test_previously_loaded_b4_histogram_does_not_reach_ai(staged_app, monkeypatch):
    from core.routes import practice

    app, uid = staged_app
    client = _session(app, uid)
    sid = _B4 + "HistogramsAndFrequencyPolygons"
    assert not practice._textbook_choice_allowed(sid, 3829)
    assert practice._textbook_choice_allowed(sid, 3828)
    monkeypatch.setattr(practice, "resolve_check_context", lambda _: ({
        "skill_id": sid, "component_id": "src_3829", "question_uid": "old-drawing",
    }, None))
    r = client.post("/check_answer", json={"skill_id": sid, "question_uid": "old-drawing", "answer": "[drawing]"})
    assert r.status_code == 422 and r.get_json()["error_code"] == "B4_ITEM_UNAVAILABLE"


def test_reviewed_b4_static_media_requires_a_real_login(staged_app, tmp_path, monkeypatch):
    app, uid = staged_app
    rel = "question_assets/vocational/longteng/數學B4/reviewed_v3/probe.png"
    asset = tmp_path / rel
    asset.parent.mkdir(parents=True)
    asset.write_bytes(b"isolated test asset")
    monkeypatch.setattr(app, "static_folder", str(tmp_path))
    assert app.test_client().get("/static/" + rel).status_code == 404
    guest = app.test_client()
    with guest.session_transaction() as state:
        state["guest_demo"] = True
    assert guest.get("/static/" + rel).status_code == 404
    good = _session(app, uid).get("/static/" + rel)
    assert good.status_code == 200 and good.data == b"isolated test asset"
    assert good.headers["Cache-Control"] == "private, no-store"


@pytest.mark.parametrize(("suffix", "basic_count", "starter_type", "minimum_unique", "source_components"), [
    ("AdditionPrinciple", 1, "add_principle_single_pick_assessment_choice", 3, set()),
    ("PermutationOfNonDistinctObjects", 1, "non_distinct_digit_arrangement_assessment_choice", 3, set()),
    ("DispersionMeasures", 2, "conceptual_dispersion_judgment", 3, {"src_3845", "src_3846", "src_3847"}),
])
def test_completed_b4_next_rotates_but_keeps_original_assessment(
    staged_app, suffix, basic_count, starter_type, minimum_unique, source_components,
):
    import re

    from models import User, db

    app, _ = staged_app
    with app.app_context():
        user = User(username=f"staged_b4_review_{suffix}", password_hash="unused", role="student", curriculum_code="vocational")
        db.session.add(user)
        db.session.commit()
        uid = user.id
    client = _session(app, uid)
    sid = _B4 + suffix
    params = {"skill": sid, "mode": "type_rotation", "level": 1}
    def issue(seed=None, **extra):
        query = {**params, **extra}
        if seed is not None:
            query["gen_seed"] = seed
        r = client.get("/get_next_question", query_string=query)
        assert r.status_code == 200, r.get_json()
        q = r.get_json()
        assert "correct_answer" not in q
        return q

    for i in range(basic_count):
        basic = issue(7)
        assert basic["practice_stage"] == "basic"
        assert _grade(client, sid, basic, _correct_client_value(basic))["mastered_types"] == i + 1
    assessment = issue(7)
    assert assessment["practice_stage"] == "assessment"
    assert assessment["mastery_problem_type_id"] == starter_type
    original = assessment["question_text"]
    assert _grade(client, sid, assessment, _correct_client_value(assessment))["mastered_types"] == basic_count + 1
    if suffix in ("AdditionPrinciple", "PermutationOfNonDistinctObjects"):
        assert assessment["route_mode"] == "b4_curriculum_variant"
        original = issue(7, problem_type=starter_type)["question_text"]
        assert assessment["question_text"] != original
        if suffix == "AdditionPrinciple":
            assert "男生 5 人" in original and "女生 8 人" in original

    page = client.get(f"/practice/{sid}")
    assert page.status_code == 200 and 'data-review="basic"' in page.text
    variants = [issue(seed) for seed in (31,32,33,34,35,36,37,38,39,40,41,42)]
    assert all(q["practice_stage"] == "basic" for q in variants)
    assert all(stored_question(q)["practice_stage_review"] for q in variants)
    assert all(a["question_text"] != b["question_text"] for a,b in zip(variants, variants[1:]))
    assert len({q["question_text"] for q in variants}) >= minimum_unique
    if source_components:
        assert {q.get("component_id") for q in variants} == source_components
        assert len({q["question_text"] for q in variants}) >= 8  # Same components, newly validated numeric data.
    else:
        numbers = [tuple(re.findall(r"\d+", q["question_text"])) for q in variants]
        assert all(a != b for a,b in zip(numbers,numbers[1:]))
        assert len(set(numbers)) >= 3
        test_repeat = [issue(19) for _ in range(4)]
        assert all(a["question_text"] != b["question_text"] for a,b in zip(test_repeat,test_repeat[1:]))
    current = issue()
    assert _grade(client, sid, current, _correct_client_value(current))["mastered_types"] == basic_count + 1

    for seed in (19,83):
        reviewed_assessment = issue(seed, review_stage="assessment")
        assert reviewed_assessment["question_text"] == original
        assert reviewed_assessment["practice_stage"] == "assessment"
        assert _grade(client, sid, reviewed_assessment, _correct_client_value(reviewed_assessment))["mastered_types"] == basic_count + 1

@pytest.mark.parametrize("seed", range(48))
def test_conditional_probability_new_types_against_elementary_outcomes(seed):
    from fractions import Fraction
    from itertools import permutations, product

    from core.vocational_math_b4.services.question_router import generate_for_chap2_skill

    sid = _B4 + "ConditionalProbability"
    dice = generate_for_chap2_skill(skill_id=sid, seed=seed,
                                   problem_type_id="conditional_probability_restricted_space")
    p = dice["parameters"]
    conditioned = [(a, b) for a, b in product(range(1, 7), repeat=2) if a + b == p["total"]]
    selected = [(a, b) for a, b in conditioned if
                (p["face"] in (a, b) if p["face"] else a == b)]
    assert Fraction(dice["answer"]) == Fraction(len(selected), len(conditioned))

    joint = generate_for_chap2_skill(skill_id=sid, seed=seed,
                                    problem_type_id="without_replacement_joint_sequence")
    p = joint["parameters"]
    balls = [(color, i) for color, count in enumerate(p["counts"]) for i in range(count)]
    trials = list(permutations(balls, len(p["order"])))
    successes = sum(tuple(col for col, _ in trial) == p["order"] for trial in trials)
    assert Fraction(joint["answer"]) == Fraction(successes, len(trials))


def test_conditional_probability_old_credit_does_not_skip_new_types(staged_app):
    from models import User, db

    app, _ = staged_app
    sid = _B4 + "ConditionalProbability"
    with app.app_context():
        student = User(username="b4_conditional_coverage", password_hash="unused",
                       role="student", curriculum_code="vocational")
        db.session.add(student)
        db.session.commit()
        uid = student.id
    client = _session(app, uid)
    params = {"skill": sid, "mode": "type_rotation", "level": 1, "gen_seed": 19}
    q = client.get("/get_next_question", query_string=params).get_json()
    assert q["mastery_problem_type_id"] == "conditional_probability_basic"
    assert _grade(client, sid, q, _correct_client_value(q))["mastered_types"] == 1
    with app.app_context():
        progress = get_skill_type_progress(uid, sid)
        assert not progress["complete"]
        assert set(progress["stages"][0]["pending"]) == {
            "conditional_probability_restricted_space", "without_replacement_joint_sequence",
        }

def test_reviewed_original_requires_independent_attempt_and_never_publishes_ungraded(staged_app, monkeypatch):
    import hashlib
    import json

    from sqlalchemy import text

    from core.b4_textbook_catalog import stage_reviewed_catalog
    from models import User, db

    app, _ = staged_app
    sid = _B4 + "SamplingMethods"
    anchors = ("fixture-reviewed", "fixture-reference")
    specs = {sid: {"basic": {
        "verified_fixture_written": [anchors[0]], "held_fixture_written": [anchors[1]],
    }}}
    monkeypatch.setattr("core.b4_practice_policy._original_specs", lambda: specs)
    with app.app_context():
        user = User(username="b4_verified_original", password_hash="unused", role="student",
                    curriculum_code="vocational")
        db.session.add(user)
        db.session.commit()
        uid = user.id
        rows = []
        for i, anchor in enumerate(anchors):
            stem = f"A group of 20 people is sampled. What is 10% of the group? ({i + 1})"
            reviewed = {"anchor_id": anchor, "skill_id": sid,
                        "source_sha256": hashlib.sha256(stem.encode()).hexdigest()}
            if i:
                reviewed.update(mode="reference", reference_solution=["Find the requested fraction of the population."])
            else:
                reviewed["fields"] = [{"kind": "rational", "label": "Answer", "answer": "2"}]
            rows.append(dict(skill_id=sid, source_curriculum="vocational", source_volume="數學B4",
                             source_chapter="3 統計", source_section="3-1", source_description="習題",
                             problem_type="textbook_exercise", difficulty_level=1, difficulty_h=1, problem_text=stem,
                             notes=json.dumps({"question_anchor": {"volume": "數學B4", "anchor_id": anchor},
                                               "b4_reviewed_written": reviewed})))
        connection = db.engine.raw_connection()
        try:
            connection.execute("BEGIN")
            inserted = stage_reviewed_catalog(connection, version="fixture-required-types", rows=rows)
            connection.execute("UPDATE b4_textbook_catalog_versions SET active = 1")
            connection.commit()
        finally:
            connection.close()
    client = _session(app, uid)
    params = {"skill": sid, "mode": "type_rotation", "level": 1, "gen_seed": 19}
    q = client.get("/get_next_question", query_string=params).get_json()
    assert q["mastery_problem_type_id"] == "sampling_methods_classification_choice"
    assert _grade(client, sid, q, _correct_client_value(q))["mastered_types"] == 1
    q = client.get("/get_next_question", query_string=params).get_json()
    assert q["mastery_problem_type_id"] == "verified_fixture_written", q
    assert q["practice_stage"] == "basic"
    assert q["textbook_example_id"] == inserted[anchors[0]]
    assert q.get("answer", "") == "" and q.get("correct_answer", "") == ""
    wrong = _grade(client, sid, q, "3")
    assert wrong["correct"] is False and wrong["mastered_types"] == 1, wrong
    q = client.get("/get_next_question", query_string={**params, "resume": 1}).get_json()
    assert q["mastery_problem_type_id"] == "verified_fixture_written", q
    graded = _grade(client, sid, q, "4/2")
    assert graded["correct"] is True and graded["skill_complete"] is True, graded
    with app.app_context():
        db.session.execute(text("UPDATE b4_textbook_catalog_versions SET active = 0"))
        db.session.commit()
