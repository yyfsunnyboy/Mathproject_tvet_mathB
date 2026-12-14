"""B4 chapter review through real generators, reviewed originals and checker."""
import hashlib
import json
import re
import sqlite3

import pytest

from _practice_served_question import stored_question
from test_b4_staged_practice import _correct_client_value, _grade, _session


PREFIX = "vh_數學B4_"
ADD = PREFIX + "AdditionPrinciple"
TREE = PREFIX + "TreeDiagramCounting"
MULTIPLY = PREFIX + "MultiplicationPrinciple"
PROBABILITY = PREFIX + "ProbabilityDefinition"
SURVEY = PREFIX + "SamplingSurvey"
STATISTICS = "3 統計"
CHAPTER = "1 排列組合"
ANCHOR = "vocational_math_B4_2-1_exam_109b_013"
ORIGINAL_TYPE = "mult_principle_singles_doubles_choice"


@pytest.fixture()
def b4_chapter_app(tmp_path, monkeypatch):
    from app import create_app
    from config import Config
    from core.b4_textbook_catalog import stage_reviewed_catalog
    from models import SkillCurriculum, SkillInfo, TextbookExample, User, db

    dbfile = tmp_path / "chapter_review_b4.sqlite"
    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", f"sqlite:///{dbfile.as_posix()}")
    monkeypatch.setenv("SEED_DB_ONLY", "1")
    monkeypatch.setenv("SECRET_KEY", "isolated-b4-chapter-integration-key-0123456789")
    app = create_app(production=True)
    app.config.update(TESTING=True, SESSION_COOKIE_SECURE=False)
    with app.app_context():
        student = User(username="isolated_review_learner", password_hash="unused",
                       role="student", curriculum_code="vocational")
        db.session.add(student)
        for order, skill in enumerate((ADD, TREE, MULTIPLY, PROBABILITY, SURVEY), start=1):
            db.session.add(SkillInfo(
                skill_id=skill, skill_en_name=skill, skill_ch_name=skill,
                category="fixture", description="fixture", gemini_prompt="fixture", is_active=True,
            ))
            db.session.add(SkillCurriculum(
                skill_id=skill, curriculum="vocational", grade=2, volume="數學B4",
                chapter={PROBABILITY: "2 機率", SURVEY: STATISTICS}.get(skill, CHAPTER),
                section={PROBABILITY: "2-1", SURVEY: "3-1"}.get(skill, f"1-{order}"),
                display_order=order,
            ))
        # This legacy open-ended row reproduces the production fallback at Q1.
        db.session.add(TextbookExample(
            skill_id=SURVEY, source_curriculum="vocational", source_volume="數學B4",
            source_chapter=STATISTICS, source_section="3-1", source_description="抽樣調查自學",
            problem_text="請說明抽樣調查在日常生活的用途。", correct_answer="",
        ))
        db.session.commit()
        uid = student.id

    # Known, synthetic 2 x 3 problem using the same reviewed-choice catalog
    # binding and answer verifier as production. No live catalog or DB copied.
    stem = "單打由甲、乙挑一人，雙打由丙、丁、戊三對名單挑一對。問共有幾種組合？\n(A) 2\n(B) 5\n(C) 6\n(D) 8"
    sha = hashlib.sha256(stem.encode()).hexdigest()
    note = {
        "question_anchor": {"anchor_id": ANCHOR, "volume": "數學B4"},
        "b4_reviewed_choice": {
            "anchor_id": ANCHOR, "skill_id": MULTIPLY, "source_sha256": sha,
            "mode": "single_choice", "source_choice_count": 4, "correct_label": "C",
        },
    }
    with sqlite3.connect(dbfile) as conn:
        conn.execute("BEGIN")
        ids = stage_reviewed_catalog(conn, version="integration-fixture", rows=[{
            "skill_id": MULTIPLY, "source_curriculum": "vocational", "source_volume": "數學B4",
            "source_chapter": "2 機率", "source_section": "2-1", "source_description": "測試選擇題",
            "problem_text": stem, "problem_type": "exam_practice", "difficulty_level": 1, "difficulty_h": 0,
            "notes": json.dumps(note, ensure_ascii=False),
        }])
        conn.execute("UPDATE b4_textbook_catalog_versions SET active=1 WHERE version='integration-fixture'")
    return app, uid, ids[ANCHOR]


def _chapter_next(client, skill):
    response = client.get("/get_next_question", query_string={
        "skill": skill, "mode": "type_rotation", "chapter_review": 1, "level": 1,
    })
    assert response.status_code == 200, response.get_json()
    return response.get_json()


def _wrong_but_valid(question):
    correct = _correct_client_value(question)
    if question.get("choices"):
        return next(option["label"] for option in question["choices"] if option["label"] != correct)
    from fractions import Fraction
    fraction = Fraction(str(correct))
    if question["skill_id"] == PROBABILITY:
        return next(str(other) for other in (Fraction(1, 2), Fraction(1, 3), Fraction(0)) if other != fraction)
    return str(fraction + 1)


def _snapshot(verdict):
    return verdict["practice_type_rotation"]["chapter_review"]


def test_b4_chapter_entry_skips_self_study_and_resumes_weak_types(b4_chapter_app):
    from core.practice_type_mastery import get_skill_type_progress
    from models import PracticeAttempt

    app, uid, _ = b4_chapter_app
    client = _session(app, uid)
    entry = client.get("/adaptive_practice", query_string={
        "mode": "single", "skill_ids": CHAPTER, "curriculum": "vocational",
        "volume": "數學B4", "practice_kind": "chapter_review",
    })
    assert entry.status_code == 302 and "AdditionPrinciple?chapter_review=start" in entry.location
    assert client.get(entry.location).status_code == 200

    first = _chapter_next(client, ADD)
    assert first["skill_id"] == ADD
    first_type = first["practice_type_rotation"]["type_key"]
    wrong = _grade(client, ADD, first, _wrong_but_valid(first))
    assert wrong["correct"] is False and not wrong.get("invalid_input"), wrong
    assert (_snapshot(wrong)["answered"], _snapshot(wrong)["correct"], _snapshot(wrong)["streak"]) == (1, 0, 0)
    run_id = _snapshot(wrong)["run_id"]
    # The pupil can correct the original answer, but the first verdict remains
    # the chapter statistic and a fresh question must pass to clear weak type.
    corrected = _grade(client, ADD, first, _correct_client_value(first))
    assert corrected["correct"] is True, corrected
    assert (_snapshot(corrected)["answered"], _snapshot(corrected)["correct"]) == (1, 0)

    fresh = _session(app, uid)
    started = fresh.get(f"/practice/{ADD}?chapter_review=start")
    match = re.search(r"const CHAPTER_REVIEW = (.*?);\n", started.get_data(as_text=True))
    assert match
    context = json.loads(match.group(1))
    assert context["resume"]["run_id"] == run_id
    assert fresh.get(context["resume_url"]).status_code == 302
    unseen = _chapter_next(fresh, ADD)
    assert unseen["practice_type_rotation"]["type_key"] != first_type
    assert _snapshot(_grade(fresh, ADD, unseen, _correct_client_value(unseen)))["correct"] == 1
    retry = _chapter_next(fresh, ADD)
    assert retry["practice_type_rotation"]["type_key"] == first_type
    assert retry["question_uid"] != first["question_uid"]
    passed = _grade(fresh, ADD, retry, _correct_client_value(retry))
    assert (_snapshot(passed)["answered"], _snapshot(passed)["correct"]) == (3, 2)
    assert passed["practice_type_rotation"]["next_section_skill_id"] == MULTIPLY
    assert _chapter_next(fresh, ADD)["chapter_review_next_section"] == MULTIPLY
    with app.app_context():
        progress = get_skill_type_progress(uid, ADD)
        assert progress["mastered_count"] == 0
        attempts = PracticeAttempt.query.filter_by(student_id=uid).order_by(PracticeAttempt.id).all()
        assert len(attempts) == 4
        assert {(a.source, a.session_id) for a in attempts} == {("chapter_review", run_id)}


def test_b4_chapter_review_uses_published_original_and_exact_grading(b4_chapter_app):
    from models import PracticeAttempt

    app, uid, row_id = b4_chapter_app
    client = _session(app, uid)
    assert client.get(f"/practice/{MULTIPLY}?chapter_review=start").status_code == 200
    found = set()
    for _ in range(3):
        q = _chapter_next(client, MULTIPLY)
        trusted = stored_question(q)
        key = trusted["chapter_review_type_key"]
        assert key not in found, q
        found.add(key)
        if key == ORIGINAL_TYPE:
            assert q["textbook_example_id"] == row_id
            assert trusted["correct_answer"] == "C"
            assert not q.get("correct_answer") and not q.get("answer")
        out = _grade(client, MULTIPLY, q, _correct_client_value(q))
        assert out["correct"] is True, out
        assert out["practice_type_rotation"]["type_key"] == key
    assert ORIGINAL_TYPE in found
    with app.app_context():
        attempt = PracticeAttempt.query.filter_by(student_id=uid, problem_type_id=ORIGINAL_TYPE).one()
        assert attempt.source == "chapter_review"
        assert attempt.session_id and attempt.session_id.startswith("cr_")
        assert attempt.is_correct



def test_b4_chapter_probability_uses_real_fraction_verdict(b4_chapter_app):
    from core.b4_practice_policy import b4_staged_types
    from core.practice_type_mastery import get_skill_type_progress
    from models import PracticeAttempt

    app, uid, _ = b4_chapter_app
    client = _session(app, uid)
    assert client.get(f"/practice/{PROBABILITY}?chapter_review=start").status_code == 200
    q = _chapter_next(client, PROBABILITY)
    key = q["practice_type_rotation"]["type_key"]
    assert key in b4_staged_types(PROBABILITY)
    wrong = _grade(client, PROBABILITY, q, _wrong_but_valid(q))
    assert wrong["correct"] is False
    run = _snapshot(wrong)
    assert run["answered"] == 1 and run["correct"] == 0
    with app.app_context():
        attempt = PracticeAttempt.query.filter_by(student_id=uid).one()
        assert (attempt.source, attempt.session_id, attempt.problem_type_id) == (
            "chapter_review", run["run_id"], key,
        )
        assert get_skill_type_progress(uid, PROBABILITY)["mastered_count"] == 0


def test_statistics_chapter_starts_with_graded_survey_even_when_self_study_exists(b4_chapter_app):
    app, uid, _ = b4_chapter_app
    client = _session(app, uid)
    q = _chapter_next(client, SURVEY)
    assert q["problem_type_id"] == "sampling_survey_foundation_identification"
    assert q["route_mode"] != "textbook_example" and q["choices"]
    assert q.get("graded") is not False
    tracked = stored_question(q)
    assert tracked["chapter_review_type_key"] == q["problem_type_id"]
    correct = _correct_client_value(q)
    assert _grade(client, SURVEY, q, correct)["correct"] is True
    result = _chapter_next(client, SURVEY)
    assert result["chapter_completed"] is True
