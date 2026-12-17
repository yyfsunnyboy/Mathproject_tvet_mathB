"""Student-route acceptance; source stems loaded only from an immutable backup."""
import os
from pathlib import Path
import sqlite3
from fractions import Fraction
import re

import pytest

from core import general_high_practice_policy as policy
from core.domain.promoted.mathematical_expectation.gh_reverse_premium_scaffold import generate_reverse_premium

SID = "gh_MathematicalExpectation"


def test_reverse_premium_can_be_independently_solved_from_stem():
    for seed in range(32):
        q=generate_reverse_premium(seed)
        payout, survival, profit=re.findall(r"[0-9]+(?:\.[0-9]+)?",q["question_text"])
        paid=Fraction(payout)*(1-Fraction(survival))
        assert q["correct_answer"] == {"part_1":str(paid),"part_2":str(paid+Fraction(profit))}


def test_u7_stages_through_student_http_without_altering_chapter(tmp_path, monkeypatch):
    from _practice_served_question import stored_answer
    from app import create_app
    from config import Config
    from models import SkillCurriculum, SkillInfo, TextbookExample, User, db

    default=Path(r"C:/Projects/Mathproject_tvet_mathB/instance/backups/gh-math2-u1-u9-20261216-170448/production-backup.db")
    source=Path(os.getenv("MATH2_U7_SOURCE_SNAPSHOT",str(default))).resolve()
    if not source.is_file():
        pytest.skip("Exact Math2 U7 source snapshot not available")
    with sqlite3.connect(source.as_uri()+"?mode=ro&immutable=1",uri=True) as conn:
        conn.row_factory=sqlite3.Row
        originals=[dict(row) for row in conn.execute("select * from textbook_examples where id between 12891 and 12911")]
    assert len(originals)==21
    chapter=originals[0]["source_chapter"]
    dbfile=tmp_path/"u7-staged.db"
    uri=f"sqlite:///{dbfile.as_posix()}"
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI",uri)
    monkeypatch.setattr(Config,"SQLALCHEMY_DATABASE_URI",uri)
    monkeypatch.setenv("SEED_DB_ONLY","1")
    monkeypatch.setenv("SECRET_KEY","u7-isolated-math2-acceptance-key")
    monkeypatch.setenv("MATHPROJECT_MATH2_ISOLATED_PREVIEW","1")
    monkeypatch.delenv("MATHPROJECT_MATH2_MIDDLE_STAGED",raising=False)
    caches=(policy._profiles,policy._catalog,policy._validated_routes,policy._math2_middle_unit)
    for cache in caches:
        cache.cache_clear()
    app=create_app(production=True)
    app.config.update(TESTING=True,SESSION_COOKIE_SECURE=False)
    with app.app_context():
        assert Path(db.engine.url.database)==dbfile
        user=User(username="u7_student_isolated",password_hash="unused",role="student",curriculum_code="general")
        db.session.add(user)
        db.session.add(SkillInfo(skill_id=SID,skill_en_name=SID,skill_ch_name=SID,category="test",
            description="test",gemini_prompt="test",is_active=True))
        db.session.add(SkillCurriculum(skill_id=SID,curriculum="general",grade=10,volume="數學2",
            chapter=chapter,section="7.數學期望值",display_order=1))
        cols={c.name for c in TextbookExample.__table__.columns}
        db.session.add_all(TextbookExample(**{k:v for k,v in row.items() if k in cols}) for row in originals)
        db.session.commit()
        user_id=user.id
        assert not policy.general_high_stage_routes(SID)
        old_chapter=policy.general_high_chapter_preview("數學2",chapter)
        assert old_chapter["chapter_only"]
        assert len(policy.checked_general_high_worksheet(old_chapter)) == 11
    monkeypatch.setenv("MATHPROJECT_MATH2_MIDDLE_STAGED","1")
    policy._catalog.cache_clear()
    with app.app_context():
        routes=policy.general_high_stage_routes(SID)
        assert policy.general_high_chapter_preview("數學2",chapter) is old_chapter
        assert [sum(stage==s for stage,_ in routes.values()) for s in policy.STAGE_KEYS]==[4,6,11]
    client=app.test_client()
    with client.session_transaction() as session:
        session.update(_user_id=str(user_id),_fresh=True,current_curriculum="general")
    visited=set()
    for n in range(21):
        q=client.get("/get_next_question",query_string={"skill":SID,"mode":"type_rotation","level":1})
        payload=q.get_json()
        assert q.status_code==200 and "correct_answer" not in payload, payload
        kind=payload["mastery_problem_type_id"]
        assert kind not in visited, (n,kind)
        visited.add(kind)
        answer=stored_answer(payload)
        body={"skill_id":SID,"question_uid":payload["question_uid"]}
        if payload["component_id"]=="src_12895_reverse_premium":
            wrong={**answer,"part_1":"-1"}
            trial=client.post("/check_answer",json={**body,"answers":wrong})
            assert trial.status_code==200 and not trial.get_json()["correct"]
        body["answers" if isinstance(answer,(dict,list)) else "answer"]=answer
        graded=client.post("/check_answer",json=body)
        assert graded.status_code==200 and graded.get_json()["correct"], (kind,answer,graded.get_json())
    assert visited==set(routes)
    with app.app_context():
        db.session.get(TextbookExample,12895).problem_text="Unreviewed change"
        db.session.commit()
        assert not policy.general_high_stage_routes(SID)
    for cache in caches:
        cache.cache_clear()
