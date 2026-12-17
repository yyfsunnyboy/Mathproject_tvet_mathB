from pathlib import Path
import json
import os
import re
import sqlite3

import pytest

from core.general_high_practice_policy import (
    _catalog, _profiles, _validated_routes, general_high_chapter_preview,
    general_high_stage_routes, general_high_preview_enabled,
)

PROFILE = json.loads((Path(__file__).resolve().parents[1] /
    "configs/general_high_math2_middle_isolated_preview.json").read_text(encoding="utf8"))
@pytest.fixture(params=PROFILE["units"], ids=lambda unit: unit["unit"])
def student(tmp_path, monkeypatch, request):
    unit = request.param
    CHAPTER = unit["unit"]
    SKILLS = tuple(unit["skills"])
    from app import create_app
    from config import Config
    from models import SkillCurriculum, SkillInfo, TextbookExample, User, db

    src = Path(os.environ.get("MATHPROJECT_MATH2_READONLY_SOURCE_FIXTURE")
               or (Path(__file__).resolve().parents[1] / "instance/kumon_math.db")).resolve()
    if not src.is_file():
        pytest.skip("Math 2 textbook snapshot not available")
    with sqlite3.connect(src.as_uri()+"?mode=ro&immutable=1",uri=True) as conn:
        conn.row_factory = sqlite3.Row
        rows=[dict(row) for row in conn.execute("""select * from textbook_examples
            where source_curriculum='general' and source_volume='數學2' and source_chapter=?""",(CHAPTER,))]
    rows = [row for row in rows if row["skill_id"] in SKILLS]
    if not rows:
        pytest.skip("Math 2 source rows unavailable")
    figure_source = os.environ.get("MATH2_QA_SOURCE_ROOT")
    if figure_source and any(slot["example"] == 12960 for slot in unit["worksheet"]):
        from core import math2_verified_scatter_originals as scatter

        uploads = Path(figure_source).resolve() / "uploads"
        verify_media = scatter.load_verified_scatter_media
        # Load the genuine source attachment read-only; the real hash still
        # gates grading in a detached checkout with no uploaded assets.
        monkeypatch.setattr(scatter, "load_verified_scatter_media",
                            lambda _, spec: verify_media(uploads, spec))
    monkeypatch.setenv("MATHPROJECT_MATH2_ISOLATED_PREVIEW","1")
    _profiles.cache_clear()
    _catalog.cache_clear()
    _validated_routes.cache_clear()
    d=tmp_path/"test-math2.db"
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI", f"sqlite:///{d.as_posix()}")
    monkeypatch.setattr(Config,"SQLALCHEMY_DATABASE_URI",f"sqlite:///{d.as_posix()}")
    monkeypatch.setenv("SEED_DB_ONLY","1")
    monkeypatch.setenv("SECRET_KEY","isolated-math2-unit1-preview-test-key")
    app=create_app(production=True)
    app.config.update(TESTING=True,SESSION_COOKIE_SECURE=False)
    with app.app_context():
        assert Path(db.engine.url.database).resolve()==d
        u=User(username="math2_preview_isolated",password_hash="unused",role="student",curriculum_code="general")
        db.session.add(u)
        for i,sid in enumerate(SKILLS,1):
            db.session.add(SkillInfo(skill_id=sid,skill_en_name=sid,skill_ch_name=sid,
                                     category="math2-test",description="test",gemini_prompt="test",is_active=True))
            db.session.add(SkillCurriculum(skill_id=sid,curriculum="general",grade=1,volume="數學2",
                                            chapter=CHAPTER,section=CHAPTER,display_order=i))
        cols={c.name for c in TextbookExample.__table__.columns}
        for row in rows:
            db.session.add(TextbookExample(**{k:v for k,v in row.items() if k in cols}))
        db.session.commit()
        uid=int(u.id)
    client=app.test_client()
    with client.session_transaction() as sess:
        sess.update(_user_id=str(uid),_fresh=True,current_curriculum="general")
    try:
        yield client, unit
    finally:
        _profiles.cache_clear()
        _catalog.cache_clear()
        _validated_routes.cache_clear()



def test_every_middle_chapter_position_renders_in_source_order(student):
    from _practice_served_question import stored_question
    from models import StudentProblemTypeMastery

    client, unit = student
    with client.application.app_context():
        assert all(not general_high_stage_routes(skill) for skill in unit["skills"])
    for n, slot in enumerate(unit["worksheet"], 1):
        r = client.get("/chapter-self-practice", query_string=dict(volume="數學2",chapter=unit["unit"],item=n))
        assert r.status_code == 200, (unit["unit"], n, slot["example"])
        data = json.loads(re.search(r"const CHAPTER_QUESTION = (\{.*?\}|null);",r.get_data(as_text=True))[1])
        assert data["question_text"] and data["textbook_example_id"] == slot["example"]
        if slot["example"] == 12960:
            # Verified original at the same position, not a generated variant.
            assert n == 7 and len(unit["worksheet"]) == 12
            assert data.get("graded") is True
            posted = dict(skill_id=data["skill_id"], question_uid=data["question_uid"])
            wrong = client.post("/check_answer", json=dict(posted, answer="B")).get_json()
            right = client.post("/check_answer", json=dict(posted, answer="C")).get_json()
            assert wrong.get("graded") and wrong.get("correct") is False
            assert right.get("graded") and right.get("correct") is True
            continue
        assert (data.get("graded") is False) == bool(slot.get("reference_only"))
        if not slot.get("reference_only"):
            assert data["component_id"] == f"src_{slot['example']}"
            if slot["example"] == 12800:
                assert data["skill_id"] == "gh_LinearPermutation"
            answer = stored_question(data)["correct_answer"]
            if isinstance(answer, list):
                answer = ",".join(map(str, answer))
            posted = dict(skill_id=data["skill_id"], question_uid=data["question_uid"])
            if slot["example"] == 12800:
                assert isinstance(answer, dict)
                wrong = dict(answer)
                key = next(iter(wrong))
                wrong[key] = str(int(wrong[key]) + 1)
                rejected = client.post("/check_answer", json=dict(posted, answer=wrong)).get_json()
                assert rejected.get("graded") is True and rejected.get("correct") is False
            checked = client.post("/check_answer", json=dict(posted, answer=answer)).get_json()
            assert checked.get("graded") is True and checked.get("correct") is True, (slot, checked)
        else:
            posted = dict(skill_id=data["skill_id"], question_uid=data["question_uid"], reference_only=True)
            checked = client.post("/check_answer", json=posted).get_json()
            assert checked.get("graded") is False, (slot, checked)
    with client.application.app_context():
        assert StudentProblemTypeMastery.query.count() == 0


def test_middle_chapter_mode_not_loaded_without_flag(monkeypatch):
    from flask import Flask
    monkeypatch.delenv("MATHPROJECT_MATH2_ISOLATED_PREVIEW", raising=False)
    _profiles.cache_clear()
    _catalog.cache_clear()
    try:
        with Flask(__name__).app_context():
            assert all(general_high_chapter_preview("數學2", u["unit"]) is None for u in PROFILE["units"])
    finally:
        _profiles.cache_clear()
        _catalog.cache_clear()
