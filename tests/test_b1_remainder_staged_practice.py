"""Remainder theorem keeps all 16 types; students practice and revisit distinct stages."""
from importlib import import_module

import pytest

from core.practice_type_mastery import get_skill_type_progress, list_required_problem_types
from core.practice_type_rotation import get_practice_type_pool
from core.b1_practice_stages import REMAINDER_SKILL_ID as SKILL_ID, source_stage

CHAPTER = "3 多項式的運算"
SECTION = "3-2 餘式定理與因式定理"


@pytest.mark.parametrize(("title", "tag", "expected"), [
    ("3-2習題 基礎題 2", "test", "basic"),
    ("3-2習題 進階題 10", "test", "advanced"),
    ("習作綜合練習 第 3 題", "test", "assessment"),
    ("第 3 章自我評量 題10", "test", "assessment"),
    ("112統測B", "test", "exam"),
    ("112統測模擬題", "exam_practice", None),
    ("統測補給站", "exam_practice", None),
    ("習題 2", "test", None),
    ("例題 2", "example", None),
    ("無原標題", "advanced_exercise", "advanced"),
])
def test_source_stage_respects_labels_without_guessing_exam(title, tag, expected):
    assert source_stage(title, tag) == expected


@pytest.fixture
def practice_session(tmp_path, monkeypatch):
    from app import create_app
    from config import Config
    from models import SkillCurriculum, SkillInfo, TextbookExample, User, db

    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", f"sqlite:///{tmp_path / 'remainder-stages.db'}")
    app = create_app()
    app.config.update(TESTING=True)
    skill = import_module("skills." + SKILL_ID)
    with app.app_context():
        user = User(username="remainder_stages", password_hash="x", role="student", curriculum_code="vocational")
        db.session.add(user)
        db.session.add(SkillInfo(skill_id=SKILL_ID, skill_en_name=SKILL_ID, skill_ch_name="餘式定理",
                                 category=SECTION, description="fixture", gemini_prompt="fixture", is_active=True))
        db.session.flush()
        uid = user.id
        db.session.add(SkillCurriculum(skill_id=SKILL_ID, curriculum="vocational", grade=10, volume="數學B1",
                                       chapter=CHAPTER, section=SECTION, display_order=1))
        for eid, label, kind in [
            (4707, "第3章自我評量 題10", "self_assessment"),
            (4649, "3-2習題 進階題 10", "advanced_exercise"),
        ]:
            db.session.add(TextbookExample(id=eid, skill_id=SKILL_ID, source_curriculum="vocational",
                                           source_volume="數學B1", source_chapter=CHAPTER, source_section=SECTION,
                                           source_description=label, problem_type=kind, problem_text="fixture"))
        db.session.commit()
    client = app.test_client()
    with client.session_transaction() as sess:
        sess.update(_user_id=str(uid), _fresh=True)
    return app, client, skill, uid


def _next(client, **extras):
    return client.get("/get_next_question", query_string={
        "skill": SKILL_ID, "level": 1, "gen_seed": 7, "mode": "type_rotation", **extras,
    })


def _grade(client, skill, q):
    assert q.status_code == 200, q.get_json()
    q = q.get_json()
    answer = skill.generate(component_id=q["component_id"], seed=7)["correct_answer"]
    response = client.post("/check_answer", json={
        "skill_id": SKILL_ID, "question_uid": q["question_uid"],
        "problem_type_id": q["problem_type_id"], "answer": answer,
    })
    out = response.get_json()
    assert response.status_code == 200 and out["correct"] is True, out
    return q, out


def test_student_progress_and_revisiting_multiple_stages(practice_session):
    app, client, skill, uid = practice_session
    page = f"/practice/{SKILL_ID}"
    dash = dict(view="curriculum", curriculum="vocational", volume="數學B1", chapter=CHAPTER)
    for r in (client.get(page), client.get("/dashboard", query_string=dash)):
        body = r.get_data(as_text=True)
        assert "基礎 0/5" in body and "進階 0/6" in body and "評量 0/5" in body
    assert _next(client, review_stage="advanced").status_code == 400

    with app.app_context():
        start = get_skill_type_progress(uid, SKILL_ID)
        pool = get_practice_type_pool(SKILL_ID)
        assert start["total_types"] == len(list_required_problem_types(SKILL_ID)) == len(pool) == 16
        assert sum(map(len, pool.values())) == 28
        assert len([pt for stage in start["stages"] for pt in stage["types"]]) == 16
        assert {pt for stage in start["stages"] for pt in stage["types"]} == set(pool)

    # Reviewing an accessible segment is optional work: no mastery increment.
    _, result = _grade(client, skill, _next(client, review_stage="basic"))
    assert result["mastered_types"] == 0

    completed = set()
    for stage in start["stages"]:
        for i in range(stage["total"]):
            q, out = _grade(client, skill, _next(client))
            assert q["practice_stage"] == stage["id"]
            assert q["problem_type_id"] in set(stage["types"]) - completed
            completed.add(q["problem_type_id"])
            updated = next(s for s in out["practice_stages"] if s["id"] == stage["id"])
            assert updated["mastered"] == i + 1
            assert updated["complete"] is (i == stage["total"] - 1)
            assert out["skill_complete"] is (len(completed) == 16)
        if stage["id"] == "basic":
            # Simulate coming back later with no in-memory question or UI progress.
            client = app.test_client()
            with client.session_transaction() as sess:
                sess.update(_user_id=str(uid), _fresh=True)
            assert "基礎 5/5（已完成）" in client.get(page).get_data(as_text=True)
            before = out["mastered_types"]
            q, review_out = _grade(client, skill, _next(client, review_stage="basic"))
            assert q["practice_stage"] == "basic" and review_out["mastered_types"] == before
        if stage["id"] == "advanced":
            q, review_out = _grade(client, skill, _next(client, review_stage="advanced"))
            assert q["practice_stage"] == "advanced" and review_out["mastered_types"] == 11
    assert "評量 5/5" in client.get("/dashboard", query_string=dash).get_data(as_text=True)


def test_verified_exam_source_is_retained_without_creating_a_fourth_stage(practice_session):
    from models import TextbookExample, db

    app, _, _, uid = practice_session
    with app.app_context():
        row = db.session.get(TextbookExample, 4707)
        row.source_description = "112統測B"  # Synthetic label; no assertion about the real textbook IDs.
        row.problem_type = "exam_practice"
        shift = db.session.get(TextbookExample, 4649)
        shift.source_description = "3-2習題 基礎題 10"
        shift.problem_type = "basic_exercise"
        db.session.commit()
        stages = get_skill_type_progress(uid, SKILL_ID)["stages"]
        assert [stage["label"] for stage in stages] == ["基礎", "進階", "評量"]
        assert "remainder_theorem_high_deg_value_choice" in stages[-1]["types"]
        assert [stage["total"] for stage in stages] == [6, 5, 5]
        assert "remainder_theorem_shifted_eval_written" in stages[0]["types"]
        assert sum(s["total"] for s in stages) == 16
