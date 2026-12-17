"""Read only the two Skills' textbook rows; exercise all active mastery positions on scratch."""
import os
import sqlite3
from pathlib import Path

import pytest

SKILLS = {
    "vh_數學B1_RemainderTheorem": (7, 3, 6),
    "vh_數學B1_FactorTheorem": (4, 0, 3),
}

@pytest.fixture
def student(tmp_path, monkeypatch):
    from app import create_app
    from config import Config
    from models import User, TextbookExample, SkillInfo, SkillCurriculum, db

    source_env = os.getenv("MATHPROJECT_B1_32_QA_SOURCE")
    if not source_env:
        pytest.skip("provide the read-only B1 textbook catalog with MATHPROJECT_B1_32_QA_SOURCE")
    source = Path(source_env).resolve(strict=True)
    with sqlite3.connect(source.as_uri()+"?mode=ro", uri=True) as catalog:
        catalog.row_factory = sqlite3.Row
        curriculum = [dict(x) for x in catalog.execute(
            "SELECT * FROM skill_curriculum WHERE skill_id IN (?,?)", tuple(SKILLS))]
        skills = [dict(x) for x in catalog.execute(
            "SELECT * FROM skills_info WHERE skill_id IN (?,?)", tuple(SKILLS))]
        sources = [dict(x) for x in catalog.execute(
            "SELECT * FROM textbook_examples WHERE skill_id IN (?,?)", tuple(SKILLS))]
    assert len(sources) >= 43
    db_file = tmp_path / "b1-real-source.sqlite"
    uri = "sqlite:///" + db_file.as_posix()
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI", uri)
    monkeypatch.setenv("SECRET_KEY", "b1-32-release-regression-secret-not-production")
    monkeypatch.setenv("SEED_DB_ONLY", "1")
    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", uri)
    app = create_app(production=True)
    app.config.update(TESTING=True, SESSION_COOKIE_SECURE=False, WTF_CSRF_ENABLED=False)
    with app.app_context():
        assert Path(db.engine.url.database).resolve() == db_file
        u = User(username="b1_retest_isolated",password_hash="unused",role="student",curriculum_code="vocational")
        db.session.add(u)
        for model, records in ((SkillInfo, skills), (SkillCurriculum, curriculum), (TextbookExample, sources)):
            allow = {col.name for col in model.__table__.columns}
            for row in records:
                db.session.add(model(**{k: v for k,v in row.items() if k in allow}))
            db.session.flush()
        db.session.commit()
        uid = u.id
    client = app.test_client()
    with client.session_transaction() as session:
        session.update(_user_id=str(uid), _fresh=True, current_curriculum="vocational")
    return app,client,uid

@pytest.mark.parametrize("skill_id", SKILLS)
def test_real_catalog_advances_without_changing_mastery_denominators(student,skill_id):
    from _practice_served_question import stored_question
    from core.practice_type_mastery import get_skill_type_progress

    app,client,uid = student
    with app.app_context():
        start = get_skill_type_progress(uid,skill_id)
        assert tuple(s["total"] for s in start["stages"]) == SKILLS[skill_id]
    visited = set()
    for i in range(sum(SKILLS[skill_id])):
        resp = client.get("/get_next_question", query_string={
            "skill":skill_id,"mode":"type_rotation","level":1,"gen_seed":19+i,
        })
        q=resp.get_json()
        assert resp.status_code==200, q
        assert not any(k in q for k in ("correct_answer","worked_solution","reference_solution")), q.keys()
        actual=stored_question(q)
        kind=actual["problem_type_id"]
        assert kind not in visited
        expected=actual["correct_answer"]
        choices=q.get("choices") or []
        if choices and not isinstance(expected,(dict,list)):
            for choice in choices:
                if str(choice.get("value",choice.get("text"))) == str(expected):
                    expected=choice.get("key",choice.get("label",expected))
                    break
        packet={"skill_id":skill_id,"problem_type_id":q["problem_type_id"],"question_uid":q["question_uid"]}
        b=client.post("/check_answer",json={**packet,"answer":"999888777"}).get_json()
        assert b.get("correct") is False, (q.get("component_id"),b)
        assert b.get("mastered_types")==i
        g=client.post("/check_answer",json={**packet,"answer":expected}).get_json()
        assert g.get("correct") is True, (q.get("component_id"),expected,g)
        assert g.get("mastered_types")==i+1
        visited.add(kind)
    with app.app_context():
        assert get_skill_type_progress(uid,skill_id)["mastered_count"]==len(visited)
