
"""Math 2 late-unit chapter source preview, using an isolated catalog only."""
import json
from pathlib import Path
import re
import sqlite3
import sys

import pytest

ROOT=Path(__file__).resolve().parents[1]
FOLDER=ROOT/'reports/gh_math2_unit11_backfill'
sys.path.insert(0,str(FOLDER))
from build_isolated_student_catalog import seed, PROFILE
sys.path.pop(0)

def test_late_units_chapter_slots(tmp_path, monkeypatch):
    from app import create_app
    from config import Config
    from models import db, SkillInfo, SkillCurriculum, TextbookExample, User, StudentProblemTypeMastery
    from core.general_high_practice_policy import _profiles, _catalog, _validated_routes

    src=ROOT/'instance/kumon_math.db'
    if not src.is_file():
        pytest.skip('Math 2 textbook source snapshot unavailable')
    scratch=tmp_path/'math2-late-preview-catalog.db'
    profile=seed(src,scratch)
    assert profile==json.loads(PROFILE.read_text(encoding='utf8'))
    with sqlite3.connect(scratch) as conn:
        conn.row_factory=sqlite3.Row
        rows=[dict(r) for r in conn.execute('select * from textbook_examples')]
    assert len(rows)==127
    assert sum(1 for r in rows if r['id']>=2101000 and r['source_description'].startswith('隨堂練習'))==28
    uri=f'sqlite:///{(tmp_path/"student.db").as_posix()}'
    monkeypatch.setenv('MATHPROJECT_DATABASE_URI',uri)
    monkeypatch.delenv('MATHPROJECT_MATH2_ISOLATED_PREVIEW', raising=False)
    monkeypatch.setenv('MATHPROJECT_MATH2_PUBLIC_PREVIEW','1')
    monkeypatch.setenv('MATHPROJECT_MATH2_LATE_CATALOG','1')
    monkeypatch.setenv('SEED_DB_ONLY','1')
    monkeypatch.setenv('SECRET_KEY','late-math2-isolated-no-production')
    monkeypatch.setattr(Config,'SQLALCHEMY_DATABASE_URI',uri)
    for func in (_profiles,_catalog,_validated_routes):
        func.cache_clear()
    app=create_app(production=True)
    app.config.update(TESTING=True,SESSION_COOKIE_SECURE=False)
    try:
        with app.app_context():
            assert Path(db.engine.url.database).resolve()==tmp_path/'student.db'
            user=User(username='math2_late_qa',password_hash='unused',role='student',curriculum_code='general')
            db.session.add(user)
            skills=set()
            for u in profile['units']:
                for i,sid in enumerate(u['skills'],1):
                    if sid not in skills:
                        db.session.add(SkillInfo(skill_id=sid,skill_en_name=sid,skill_ch_name=sid,category='qa',
                            description='qa',gemini_prompt='qa',is_active=True))
                        skills.add(sid)
                    db.session.add(SkillCurriculum(skill_id=sid,curriculum='general',grade=1,volume='數學2',
                        chapter=u['unit'],section=u['unit'],display_order=i))
            cols={c.name for c in TextbookExample.__table__.columns}
            db.session.add_all(TextbookExample(**{k:v for k,v in r.items() if k in cols}) for r in rows)
            db.session.commit()
            uid=user.id
        client=app.test_client()
        with client.session_transaction() as s:
            s.update(_user_id=str(uid),_fresh=True,current_curriculum='general')
        seen=[]
        assert [len(u["worksheet"]) for u in profile["units"]] == [11, 19, 18]
        for u in profile['units']:
            for no,slot in enumerate(u['worksheet'],1):
                resp=client.get('/chapter-self-practice',query_string=dict(volume='數學2',chapter=u['unit'],item=no))
                assert resp.status_code==200,(u['unit'],no,resp.status_code)
                html=resp.get_data(as_text=True)
                q=json.loads(re.search(r'const CHAPTER_QUESTION = (\{.*?\}|null);',html)[1])
                assert q['textbook_example_id']==slot['example'] and q['graded'] is False
                from core.math2_late_chapter_figures import _source_manifest
                picture = _source_manifest().get(str(slot['example']))
                if picture:
                    assert q['image_assets'][0]['url'].startswith('data:image/png;base64,')
                    if picture.get('aligned_prompt'):
                        assert q['question_text'] == picture['aligned_prompt']
                if slot.get('aliases'):
                    assert '(1)' in q['question_text'] and '(2)' in q['question_text']
                if slot.get("group_prompt"):
                    assert no == 1 and len(slot["aliases"]) == 4
                    assert q["question_text"].splitlines()[0] == slot["group_prompt"]
                    assert re.findall(r"^\((\d)\) ", q["question_text"], re.M) == list("12345")
                    assert '"grouped_statements": true' in html and '第 1 題／共 18 題' in html
                if slot.get('requires_source_image'):
                    assert q.get('image_assets') or '圖檔尚未接入' in q['question_text']
                answer=client.post('/check_answer',json=dict(skill_id=q['skill_id'],question_uid=q['question_uid'],
                    reference_only=True)).get_json()
                assert answer['graded'] is False
                explanation = answer.get("reference_solution") or []
                assert explanation and not any(
                    line in {"略", "解略", "詳解略"} or "尚無已核對的參考解法" in line for line in explanation
                ), (slot["example"], explanation)
                if slot.get("aliases"):
                    assert any(line.startswith("(2)") for line in explanation)
                if slot.get("group_prompt"):
                    assert all(any(line.startswith(f"({i})") for line in explanation) for i in range(1, 6))
                seen.extend(x["example"] for x in (slot, *slot.get("aliases", [])))
        practice_count=0
        visited_skill_pages={}
        for u in profile['units']:
            dashboard = client.get("/dashboard", query_string=dict(
                view="curriculum", curriculum="general", volume="數學2", chapter=u["unit"],
            )).get_data(as_text=True)
            if "極坐標" in u["unit"]:
                assert 'data-skill-id="gh_ComprehensiveExercises" data-unit-review-card' in dashboard
                assert "綜合練習廣義角的三角比" in dashboard
                assert 'href="/practice/gh_ComprehensiveExercises"' not in dashboard
            for sid in {item["skill"] for item in u["in_class"]}:
                assert f'/practice/{sid}?classroom=1#math2-classroom-originals' in dashboard
            for item in u['in_class']:
                sid=item["skill"]
                if sid not in visited_skill_pages:
                    skill_page=client.get("/practice/"+sid, query_string={"classroom": "1"})
                    assert skill_page.status_code == 200, (sid, skill_page.status_code)
                    visited_skill_pages[sid]=skill_page.get_data(as_text=True)
                    assert re.search(r'<details id="math2-classroom-originals"[^>]* open>', visited_skill_pages[sid])
                page=visited_skill_pages[sid]
                assert f'data-textbook-original="{item["example"]}"' in page
                assert f'textbook_example_id={item["example"]}' in page
        logo_page=client.get("/practice/gh_CosineRule?textbook_example_id=2101209")
        assert b'aria-current="page"' in logo_page.data
        for u in profile['units']:
            for item in u['in_class']:
                resp=client.get('/get_next_question',query_string=dict(skill=item['skill'],
                    textbook_example_id=item['example'],level=1,mode='type_rotation'))
                q=resp.get_json()
                assert resp.status_code==200, (item,resp.status_code,q)
                assert q['textbook_example_id']==item['example'] and q['check_mode']=='ungraded_self_study'
                if item['example']==2101209:
                    assert q['image_assets'][0]['url'].startswith('data:image/png;base64,')
                elif item.get('requires_source_image'):
                    assert '圖檔尚未接入' in q['question_text']
                answer=client.post('/check_answer',json=dict(skill_id=q['skill_id'],question_uid=q['question_uid'],
                    reference_only=True)).get_json()
                assert answer['graded'] is False
                practice_count+=1
        assert practice_count==28
        assert len(seen)==54 and len([i for i in seen if i>=2101000])==10
        with app.app_context():
            assert db.session.query(StudentProblemTypeMastery).count()==0
    finally:
        for func in (_profiles,_catalog,_validated_routes):
            func.cache_clear()
