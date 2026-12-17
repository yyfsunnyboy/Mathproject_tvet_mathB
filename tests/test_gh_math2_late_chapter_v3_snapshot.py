from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import sqlite3

import pytest


def test_real_v3_textbook_snapshot_restores_all_late_workbook_positions(tmp_path, monkeypatch):
    from app import create_app
    from config import Config
    from core import math2_late_chapter_v3 as late
    from core.general_high_practice_policy import _profiles, _catalog, _validated_routes
    from models import db, SkillInfo, StudentProblemTypeMastery, TextbookExample, User

    source_checkout = os.environ.get("MATH2_QA_SOURCE_ROOT")
    if not source_checkout:
        pytest.skip("run against a read-only V3 textbook snapshot with MATH2_QA_SOURCE_ROOT")
    source_root = Path(source_checkout).resolve()
    source = source_root / "instance/kumon_math.db"
    catalog = late._profiles()
    slots = [entry for group in catalog.values() for entry in group]
    originals = [part for slot in slots for part in (slot, *slot.get("aliases", []))]
    assert len(slots) == 48 and len(originals) == 55
    with sqlite3.connect(source.as_uri()+"?mode=ro", uri=True) as oracle:
        oracle.row_factory = sqlite3.Row
        rows = []
        for unit in catalog:
            criterion = ("general", "數學2", unit, "%習題%")
            rows.extend(dict(r) for r in oracle.execute(
                "select * from textbook_examples where source_curriculum=? and source_volume=? "
                "and source_chapter=? and source_description like ?", criterion))
    assert {row["id"] for row in rows} == {entry["example"] for entry in originals}
    for e in originals:
        for fig in e.get("figures", []):
            asset = source_root / fig["path"]
            assert sha256(asset.read_bytes()).hexdigest() == fig["sha256"]
            fixture = tmp_path / fig["path"]
            fixture.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(asset, fixture)
    monkeypatch.setattr(late, "_ROOT", tmp_path)
    path = tmp_path / "student-qa.sqlite"
    uri = f"sqlite:///{path.as_posix()}"
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI", uri)
    monkeypatch.setenv("MATHPROJECT_MATH2_PUBLIC_PREVIEW", "1")
    monkeypatch.setenv("MATHPROJECT_MATH2_LATE_CATALOG", "1")
    monkeypatch.delenv("MATHPROJECT_MATH2_ISOLATED_PREVIEW", raising=False)
    monkeypatch.setenv("SEED_DB_ONLY", "1")
    monkeypatch.setenv("SECRET_KEY", "late-u10-u12-chapter-qa-isolated-only")
    monkeypatch.setattr(Config, "SQLALCHEMY_DATABASE_URI", uri)
    for f in (_profiles, _catalog, _validated_routes):
        f.cache_clear()
    app = create_app(production=True)
    app.config.update(TESTING=True, SESSION_COOKIE_SECURE=False, WTF_CSRF_ENABLED=False)
    try:
        with app.app_context():
            assert Path(db.engine.url.database).resolve() == path
            student = User(username="late_chapter_snapshot_qa", password_hash="unused", role="student", curriculum_code="general")
            db.session.add(student)
            for skill in {r["skill_id"] for r in rows}:
                db.session.add(SkillInfo(skill_id=skill,skill_en_name=skill,skill_ch_name=skill,category="qa",description="qa",gemini_prompt="qa",is_active=True))
            cols = set(TextbookExample.__table__.columns.keys())
            db.session.add_all([TextbookExample(**{k:v for k,v in src.items() if k in cols}) for src in rows])
            db.session.commit()
            uid = student.id
        with app.test_client() as client:
            with client.session_transaction() as login:
                login.update(_user_id=str(uid), _fresh=True, current_curriculum="general")
            def request_slot(chapter,no):
                return client.get("/chapter-self-practice",query_string=dict(volume="數學2",chapter=chapter,item=no))
            def read_question(response):
                html = response.get_data(as_text=True)
                assert response.status_code==200,html[:250]
                return json.loads(re.search(r"const CHAPTER_QUESTION = (\{.*?\}|null);",html)[1]),html
            def reference(q):
                req=client.post("/check_answer",json=dict(skill_id=q["skill_id"],question_uid=q["question_uid"],reference_only=True))
                assert req.status_code==200
                assert req.get_json()["graded"] is False
                return req.get_json().get("reference_solution", [])
            assert list(map(len,catalog.values()))==[11,19,18]
            for chapter,chap_slots in catalog.items():
                for n,entry in enumerate(chap_slots,1):
                    response = request_slot(chapter,n)
                    assert response.status_code==200,(chapter,n,response.status_code)
                    q,html = read_question(response)
                    assert q["textbook_example_id"]==entry["example"]
                    assert not q["graded"] and "重新出這一題" not in html
                    if entry.get("figures"):
                        assert q["image_assets"][0]["url"].startswith("data:image/png;base64,")
                    if entry.get("aliases"):
                        count=len(entry["aliases"])+1
                        assert list(map(int,re.findall(r"^\((\d+)\) ",q["question_text"],re.M)))==list(range(1,count+1))
                        assert len(reference(q))==count
                    if not entry.get("aliases"):
                        assert entry["verified_steps"] and reference(q)==entry["verified_steps"]
            for field,value in (("problem_text","changed"),("source_description","習題 altered"),("skill_id","gh_GeneralizedAngle")):
                with app.app_context():
                    row=db.session.get(TextbookExample,2101275)
                    old=getattr(row,field)
                    setattr(row,field,value)
                    db.session.commit()
                assert request_slot(next(ch for ch in catalog if ch.startswith("單元11 ")),9).status_code==503
                with app.app_context():
                    row=db.session.get(TextbookExample,2101275)
                    setattr(row,field,old)
                    db.session.commit()
            for rid in (2101243, 2101342):
                slot=next(e for e in slots if e["example"]==rid)
                chapter=next(ch for ch,entries in catalog.items() if slot in entries)
                pos=catalog[chapter].index(slot)+1
                figure=tmp_path / slot["figures"][0]["path"]
                figure.write_bytes(b"not the verified figure")
                q,_=read_question(request_slot(chapter,pos))
                assert not q.get("image_assets") and "教材原圖尚未載入" in q["question_text"]
                # No diagram-dependent solution (e.g. 4 rather than 8 o'clock) while the source is absent.
                assert reference(q)==["這一題的參考解法尚未核對，請參閱課本或詢問老師。"]
                figure.unlink()
                q,_=read_question(request_slot(chapter,pos))
                assert not q.get("image_assets") and "教材原圖尚未載入" in q["question_text"]
                assert reference(q)==["這一題的參考解法尚未核對，請參閱課本或詢問老師。"]
        with app.app_context():
            assert db.session.query(StudentProblemTypeMastery).count()==0
    finally:
        for f in (_profiles,_catalog,_validated_routes):
            f.cache_clear()
