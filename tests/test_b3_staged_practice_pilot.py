"""B3 staged practice exercises production-mode student routes with a test-only DB."""
from collections import defaultdict

import pytest

from _practice_served_question import stored_answer
from core.b1_practice_stages import is_staged_skill, pick_stage
from core.b3_practice_policy import b3_pilot_sources
from core.practice_type_mastery import get_skill_type_progress, mark_question_assisted
from scripts.audit_b3_type_candidates import inventory
from scripts.audit_b3_stage_denominators import classify

SKILLS = b3_pilot_sources()["skills"]
ALL_ROWS = inventory()


@pytest.fixture
def student_app(tmp_path, monkeypatch):
    from app import create_app
    from config import Config
    from models import SkillCurriculum, SkillInfo, User, db

    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", f"sqlite:///{tmp_path / 'b3-pilot.db'}")
    monkeypatch.setenv("SECRET_KEY", "test-only-b3-staged-production-key-0123456789abcdef")
    monkeypatch.delenv("MATHPROJECT_B3_STAGED_PILOT", raising=False)
    monkeypatch.delenv("MATHPROJECT_B3_STAGED_RELEASE", raising=False)
    app = create_app(production=True)
    app.config.update(TESTING=True, SESSION_COOKIE_SECURE=False)
    with app.app_context():
        user = User(username="staged_b3", password_hash="unused", role="student", curriculum_code="vocational")
        db.session.add(user)
        for order, sid in enumerate(SKILLS, start=1):
            _, ch, sec, _ = sid.rsplit("_", 3)
            db.session.add(SkillInfo(skill_id=sid, skill_en_name=sid, skill_ch_name=sid,
                                     category="fixture", description="fixture", gemini_prompt="fixture", is_active=True))
            db.session.add(SkillCurriculum(skill_id=sid, curriculum="vocational", grade=2, volume="數學B3",
                                           chapter=f"第{ch}章", section=f"{ch}-{sec}", display_order=order))
        db.session.commit()
        uid = user.id
    client = app.test_client()
    with client.session_transaction() as sess:
        sess.update(_user_id=str(uid), _fresh=True)
    return app, client, uid


def _get(client, skill, **extras):
    return client.get("/get_next_question", query_string={
        "skill": skill, "mode": "type_rotation", "gen_seed": 7, "level": 1, **extras,
    })


def _answer(client, skill, question, answer=None):
    return client.post("/check_answer", json={
        "skill_id": skill, "question_uid": question["question_uid"],
        "problem_type_id": question["problem_type_id"],
        "answer": stored_answer(question) if answer is None else answer,
    }).get_json()


def test_production_stages_are_enabled_without_a_switch_and_no_blank_skill_is_activated(student_app):
    app, client, _ = student_app
    assert app.config["MATHPROJECT_ENV"] == "production"
    with app.app_context():
        assert is_staged_skill(SKILLS[0])
        assert not is_staged_skill("vh_數學B3_SubSection_4_5_2")
        assert is_staged_skill("vh_數學B2_SubSection_4_1_1")
    body = client.get(f"/practice/{SKILLS[0]}").get_data(as_text=True)
    assert 'id="b1-stage-panel"' in body


def test_student_pages_and_first_draw_for_every_skill_match_audit(student_app):
    app, client, uid = student_app
    assert len(SKILLS) == 34
    audit = defaultdict(dict)
    for row in classify(ALL_ROWS):
        audit[row["skill"]][row["type"]] = row["stage"]
    for sid in SKILLS:
        with app.app_context():
            progress = get_skill_type_progress(uid, sid)
            stages = progress["stages"]
            from_runtime = {pt: stage["label"] for stage in stages for pt in stage["types"]}
            assert from_runtime == audit[sid], (sid, from_runtime, audit[sid])
            expected = pick_stage(stages)
        page = client.get(f"/practice/{sid}")
        assert page.status_code == 200 and 'id="b1-stage-panel"' in page.text, sid
        for stage in stages:
            assert f"{stage['label']} 0/{stage['total']}" in page.text, sid
        response = _get(client, sid)
        q = response.get_json()
        assert response.status_code == 200, (sid, q)
        assert q["practice_stage"] == expected["id"]
        assert q["problem_type_id"] in expected["types"]
        assert "correct_answer" not in q and "answer" not in q


def test_student_advances_basic_advanced_assessment_and_review_keeps_mastery(student_app):
    app, client, uid = student_app
    sid = "vh_數學B3_SubSection_1_1_5"  # 3 / 1 / 4 from archived source labels
    first = _get(client, sid).get_json()
    bad = _answer(client, sid, first, "999999997")
    assert not bad["correct"] and bad["mastered_types"] == 0
    first = _get(client, sid).get_json()
    with client.session_transaction() as session:
        mark_question_assisted(session, first["question_uid"])
    assisted = _answer(client, sid, first)
    assert assisted["correct"] and assisted["mastered_types"] == 0
    stages_asked = []
    for found in range(1, 9):
        response = _get(client, sid)
        q = response.get_json()
        assert response.status_code == 200, q
        stages_asked.append(q["practice_stage"])
        result = _answer(client, sid, q)
        assert result["correct"] and result["mastered_types"] == found, (q, result)
        assert bool(result["skill_just_completed"]) is (found == 8)
    assert stages_asked == ["basic"] * 3 + ["advanced"] + ["assessment"] * 4
    assert result["next_skill_id"] == "vh_數學B3_SubSection_1_2_1"
    with app.app_context():
        assert get_skill_type_progress(uid, sid)["complete"]
    review = _get(client, sid, review_stage="advanced").get_json()
    assert review["practice_stage"] == "advanced"
    res = _answer(client, sid, review)
    assert res["correct"] and res["mastered_types"] == 8 and not res["skill_just_completed"]
    assert '基礎 3/3' in client.get(f"/practice/{sid}").text


def test_source_labels_from_b3_backup_can_correct_a_tentative_stage(student_app):
    from models import TextbookExample, db
    app, _, uid = student_app
    sid = "vh_數學B3_SubSection_4_2_2"
    pt = "exp_equation_factor_common"
    with app.app_context():
        assert pt in get_skill_type_progress(uid, sid)["stages"][0]["types"]
        db.session.add(TextbookExample(id=12167, skill_id=sid, source_curriculum="vocational",
            source_volume="數學B3", source_chapter="第4章", source_section="4-2",
            source_description="4-2 習題 進階題 8", problem_type="exercise", problem_text="fixture"))
        db.session.commit()
        assert pt in get_skill_type_progress(uid, sid)["stages"][1]["types"]


def test_dashboard_displays_stages_and_skips_empty_levels(student_app):
    _, client, _ = student_app
    page = client.get("/dashboard", query_string={
        "view": "curriculum", "curriculum": "vocational", "volume": "數學B3", "chapter": "第2章",
    })
    assert page.status_code == 200
    assert "基礎 0/6｜進階 0/2｜評量 0/3" in page.text
    assert "基礎 0/0｜進階 0/0｜評量 0/1" in page.text
    sid = "vh_數學B3_SubSection_2_2_1"
    for empty in ("basic", "advanced"):
        assert _get(client, sid, review_stage=empty).status_code == 400
    q = _get(client, sid).get_json()
    assert q["practice_stage"] == "assessment"
    out = _answer(client, sid, q)
    assert out["correct"] and out["skill_just_completed"] and out["mastered_types"] == 1
