"""Chapter 1 persistent app adapter, isolated source receipts and students."""
from urllib.parse import quote
import json,pytest
from test_jh_adaptive_kg_pilot import student,SKILL,SCOPE
from research.adaptive_kg_pilot.chapter1_policy import Graph,P

@pytest.fixture
def chapter_student(student,monkeypatch):
    from core import junior_kangxuan_11_runtime as runtime
    from models import db,SkillInfo,SkillCurriculum
    app,c=student;g=Graph.load()
    app.config["ADAPTIVE_CHAPTER1_ENABLED"]=True
    sections={"1-1":"1-1 負數與數線","1-2":"1-2 整數的加減","1-3":"1-3 整數的乘除與四則運算","1-4":"1-4 指數與科學記號"}
    with app.app_context():
        for n,(skill,items) in enumerate(g.by_skill.items()):
            if not db.session.get(SkillInfo,skill):
                db.session.add(SkillInfo(skill_id=skill,skill_en_name=skill,skill_ch_name=skill.split("_")[-1],category=sections[items[0].section],description="fixture",gemini_prompt="fixture",is_active=True))
                db.session.flush()
            if not SkillCurriculum.query.filter_by(skill_id=skill,curriculum=SCOPE["curriculum"],volume=SCOPE["volume"],chapter=SCOPE["chapter"]).first():
                db.session.add(SkillCurriculum(skill_id=skill,curriculum=SCOPE["curriculum"],grade=7,volume=SCOPE["volume"],chapter=SCOPE["chapter"],section=sections[items[0].section],display_order=n+1))
        db.session.commit()
    slots={}
    for n,i in enumerate(g.items.values()):
        slots.setdefault(i.skill,{})[i.component]=dict(skill_id=i.skill,operation=i.operation,source_anchor_id=i.component,
            mastery_type=i.operation,stage="assessment" if i.operation.startswith("junior_kx_wb_") else "basic",
            graded=True,textbook_example_id=None if i.operation.startswith("junior_kx_wb_") else 980000+n,worksheet_order=None)
    # Only private source receipt catalog is replaced by synthetic slots.
    # Real registered dispatch + variant + checker are untouched.
    monkeypatch.setattr(runtime,"card_catalog",lambda skill:slots.get(skill,{}))
    return app,c,g,slots

def _answer(g,row):
    from research.adaptive_kg_pilot.chapter1_session import ChapterSession
    from core import adaptive_chapter_runtime as rt
    gg,slots,loader=rt._bound_catalog()
    state=ChapterSession.restore(gg,set(slots),row["state"],loader)
    return state.current.get("correct_answer",state.current["answer"])

def test_full_chapter_http_persists(chapter_student):
    from models import db,AdaptiveChapter1State
    app,c,g,slots=chapter_student
    dash=c.get("/dashboard",query_string=dict(view="curriculum",curriculum="junior_high",volume="數學1上"))
    assert dash.status_code==200 and "data-adaptive-chapter1-entry" in dash.get_data(as_text=True)
    r=c.get("/adaptive/chapter1",query_string=SCOPE,follow_redirects=True)
    assert r.status_code==200 and "自適應學習｜整數的運算" in r.get_data(as_text=True)
    with c.session_transaction() as sess:token=sess["chapter1_chapter_token"];uid=int(sess["_user_id"])
    def call(**body):return c.post("/adaptive/chapter1/event?mode=chapter",json=body,headers={"X-Adaptive-Pilot":token})
    bad=c.post("/adaptive/chapter1/event?mode=chapter",json={"action":"next"})
    assert bad.status_code==403
    seen=set()
    for n in range(14):
        r=call(action="next");assert r.status_code==200,r.get_data(as_text=True)[:300]
        q=r.json;assert "question_uid" in q and "answer" not in q and q["skill_id"] not in seen
        seen.add(q["skill_id"])
        with c:
            # Current server persisted state, not exposed to browser.
            with app.test_request_context():
                row=db.session.get(AdaptiveChapter1State,uid)
                e=json.loads(row.runs_json)["chapter"]
                a=_answer(g,e)
        ans=call(action="submit",question_uid=q["question_uid"],request_id=f"score-{n}",answer=a)
        assert ans.status_code==200 and ans.json["correct"],ans.get_data(as_text=True)[:300]
        assert call(action="submit",question_uid=q["question_uid"],request_id=f"score-{n}",answer=a).json==ans.json
    assert len(seen)==14
    with app.app_context():
        row=db.session.get(AdaptiveChapter1State,uid)
        assert len(json.loads(row.book_json)["events"])==14
        assert "student_answer" not in row.book_json and '"expected_answer"' not in row.book_json
        assert row.revision>14
    # A separate browser session cannot reuse previous token.
    c2=app.test_client()
    with c2.session_transaction() as sess:sess["_user_id"]=str(uid);sess["_fresh"]=True
    assert c2.post("/adaptive/chapter1/event?mode=chapter",headers={"X-Adaptive-Pilot":token},json={"action":"next"}).status_code==403
    # New login/browser can intentionally reopen the chapter and restore work; token rotated.
    assert c2.get("/adaptive/chapter1",query_string=SCOPE).status_code==302
    with c2.session_transaction() as sess:t2=sess["chapter1_chapter_token"]
    assert t2!=token
    assert call(action="next").status_code==403
    assert c2.post("/adaptive/chapter1/event?mode=chapter",headers={"X-Adaptive-Pilot":t2},json={"action":"next"}).status_code==200

def test_ordinary_entry_and_return(chapter_student):
    from models import AdaptiveChapter1State,db
    from core.session import get_current
    app,c,g,slots=chapter_student
    # Ensure a known actual ordinary question through normal student route.
    page=c.get("/practice/"+quote(SKILL,safe=""))
    assert page.status_code==200 and 'id="nav-start"' in page.get_data(as_text=True)
    with c.session_transaction() as sess:nonce=sess["chapter1_csrf"];uid=int(sess["_user_id"])
    with c:
        q=c.get("/get_next_question",query_string={"skill":SKILL,"mode":"type_rotation"})
        assert q.status_code==200 and q.json["problem_type_id"] in g.items
        original=get_current()
    qid=original["question_uid"]
    assert c.post("/adaptive/chapter1/ordinary",json={"question_uid":qid}).status_code==403
    r=c.post("/adaptive/chapter1/ordinary",json={"question_uid":qid},headers={"X-Adaptive-Navigation":nonce})
    assert r.status_code==200,r.get_data(as_text=True)
    assert c.get(r.json["url"]).status_code==200
    with c.session_transaction() as sess:token=sess["chapter1_ordinary_token"]
    def call(**body):return c.post("/adaptive/chapter1/event?mode=ordinary",json=body,headers={"X-Adaptive-Pilot":token})
    d=call(action="next")
    assert d.status_code==200
    if d.json.get("question_uid"):
        ret=call(action="return")
        assert ret.status_code==200
        d=call(action="next")
    assert d.json["adaptive_state"]=="ordinary_return"
    back=d.json["return_url"];assert original["component_id"] in back
    assert c.get(back).status_code==200
    q2=c.get("/get_next_question",query_string={"skill":SKILL,"component_id":original["component_id"],"chapter1_return":"1"})
    assert q2.status_code==200,q2.get_data(as_text=True)
    assert q2.json["problem_type_id"]==original["problem_type_id"] and q2.json["question_uid"]!=qid
    with app.app_context():
        row=db.session.get(AdaptiveChapter1State,uid)
        assert "ordinary" in json.loads(row.runs_json)

def test_chapter_flag_disabled(chapter_student,monkeypatch):
    app,c,_,_=chapter_student
    monkeypatch.setitem(app.config,"ADAPTIVE_CHAPTER1_ENABLED",False)
    assert c.get("/adaptive/chapter1",query_string=SCOPE).status_code==404
    assert c.post("/adaptive/chapter1/event?mode=chapter",json={"action":"next"}).status_code==404

def test_ordinary_and_chapter_share_evidence_without_double_count(chapter_student):
    from models import AdaptiveChapter1State,db
    from core.session import get_current
    app,c,g,slots=chapter_student
    c.get("/adaptive/chapter1",query_string=SCOPE,follow_redirects=True)
    with c.session_transaction() as sess:uid=int(sess["_user_id"])
    with app.app_context():
        baseline=len(json.loads(db.session.get(AdaptiveChapter1State,uid).book_json).get("events",[]))
    with c:
        page=c.get("/practice/"+quote(SKILL,safe=""));assert page.status_code==200
        visible=c.get("/get_next_question",query_string={"skill":SKILL,"mode":"type_rotation"})
        assert visible.status_code==200
        q=get_current();a=q.get("correct_answer",q.get("answer"))
    response=c.post("/check_answer",json={"skill_id":SKILL,"question_uid":q["question_uid"],"answer":a})
    assert response.status_code==200 and response.json["correct"]
    with app.app_context():
        row=db.session.get(AdaptiveChapter1State,uid)
        ev=json.loads(row.book_json)["events"]
        assert len(ev)==baseline+1 and ev[-1]["event_id"]==q["question_uid"]
        assert ev[-1]["operation"]==q["problem_type_id"]
    c.post("/check_answer",json={"skill_id":SKILL,"question_uid":q["question_uid"],"answer":a})
    with app.app_context():
        row=db.session.get(AdaptiveChapter1State,uid)
        assert len(json.loads(row.book_json)["events"])==baseline+1

def test_production_release_guard_fail_closed(chapter_student,monkeypatch,tmp_path):
    from core import adaptive_chapter_runtime as rt
    from models import User
    from flask_login import login_user
    app,c,_,_=chapter_student
    with monkeypatch.context() as m:
        fake=tmp_path/"research"/"adaptive_kg_pilot";fake.mkdir(parents=True)
        m.setattr(rt,"DIR",fake);assert not rt.release_ready() # missing release manifest
    with c.session_transaction() as sess:uid=int(sess["_user_id"])
    with app.test_request_context():
        user=db_user(uid)
        login_user(user)
        monkeypatch.setitem(app.config,"TESTING",False)
        monkeypatch.setitem(app.config,"MATHPROJECT_ENV","production")
        with monkeypatch.context() as m:
            m.setattr(rt,"release_ready",lambda:False);assert not rt.enabled()
        monkeypatch.setattr(rt,"release_ready",lambda:True)
        assert rt.enabled()
        assert rt.enabled("junior_high","數學1上","1 整數的運算")
        assert not rt.enabled("junior_high","數學1下","1")
        monkeypatch.setattr(user,"curriculum_code","general_high")
        assert not rt.enabled()

def test_production_admin_and_student_entry(chapter_student,monkeypatch):
    from core import adaptive_chapter_runtime as rt
    from core.session import get_current
    from models import db,User,AdaptiveChapter1State
    app,student_client,g,slots=chapter_student
    assert rt.release_ready()
    monkeypatch.setitem(app.config,"TESTING",False)
    monkeypatch.setitem(app.config,"MATHPROJECT_ENV","production")
    with app.app_context():
        users={}
        for role,course in (("admin",None),("teacher",None),("student","general_high")):
            u=User(username="adaptive_role_fixture_"+role,password_hash="fixture",role=role,curriculum_code=course)
            db.session.add(u);db.session.flush();users[role]=u.id
        # MathB also recognizes its historical admin login with role=teacher.
        u=User(username="admin",password_hash="fixture",role="teacher")
        db.session.add(u);db.session.flush();users["legacy_admin"]=u.id
        db.session.commit()
    volume={k:v for k,v in SCOPE.items() if k!="chapter"}
    def browser(uid):
        c=app.test_client()
        with c.session_transaction() as sess:sess["_user_id"]=str(uid);sess["_fresh"]=True
        return c
    admin=browser(users["admin"])
    # Reproduce experienced-account session pressure: earlier releases removed
    # the just-issued adaptive token while rendering a normal practice page.
    with admin.session_transaction() as sess:
        for n in range(24):
            sess[f"junior_workbook_seeds_{n:016x}"]={"a":list(range(30)),"b":list(range(10))}
        assert len(json.dumps(dict(sess),ensure_ascii=False).encode())>3500
    def dashboard(c):
        return c.get("/dashboard",query_string={"view":"curriculum",**volume})
    for c in (admin,browser(users['legacy_admin']),student_client):
        d=dashboard(c)
        assert d.status_code==200 and "data-adaptive-chapter1-entry" in d.get_data(as_text=True)
        r=c.get("/adaptive/chapter1",query_string=SCOPE,follow_redirects=True)
        assert r.status_code==200 and '自適應學習｜整數的運算' in r.get_data(as_text=True)
        header=r.get_data(as_text=True).split('data-adaptive-pilot-header style=',1)[1].split('</div>',1)[0]
        assert header.count("<a href=")+header.count('<a id="chapter1-return"')==1
        assert "\u9694\u96e2\u8a66\u9ede" not in header
        with c.session_transaction() as sess:t=sess["chapter1_chapter_token"]
        q=c.post("/adaptive/chapter1/event?mode=chapter",json={"action":"next"},headers={"X-Adaptive-Pilot":t})
        assert q.status_code==200 and q.json["question_uid"] and "answer" not in q.json
    with app.app_context():
        assert db.session.get(AdaptiveChapter1State,users["admin"]) is not None
    regular=admin.get("/practice/"+quote(SKILL,safe=""))
    assert regular.status_code==200 and 'id="nav-start"' in regular.get_data(as_text=True)
    with admin.session_transaction() as sess:nonce=sess["chapter1_csrf"]
    with admin:
        q=admin.get("/get_next_question",query_string={"skill":SKILL,"mode":"type_rotation"})
        assert q.status_code==200
        current=get_current()
    r=admin.post("/adaptive/chapter1/ordinary",json={"question_uid":current["question_uid"]},headers={"X-Adaptive-Navigation":nonce})
    assert r.status_code==200
    assert admin.get(r.json["url"]).status_code==200
    for c in (browser(users["teacher"]),browser(users["student"])):
        assert "data-adaptive-chapter1-entry" not in dashboard(c).get_data(as_text=True)
        assert c.get("/adaptive/chapter1",query_string=SCOPE).status_code==404
    assert admin.get("/adaptive/chapter1",query_string={**SCOPE,"chapter":"2"}).status_code==404
    guest=app.test_client()
    with guest.session_transaction() as sess:sess["guest_demo"]=True
    response=guest.get("/adaptive/chapter1",query_string=SCOPE,follow_redirects=True)
    assert response.status_code in (403,404)
    assert guest.post("/adaptive/chapter1/event?mode=chapter",json={"action":"next"}).status_code in (403,404)


def db_user(uid):
    from models import db,User
    return db.session.get(User,uid)

def test_release_registry_line_endings_and_tamper(tmp_path,monkeypatch):
    from core import adaptive_chapter_runtime as rt
    import hashlib,json
    d=tmp_path/"research"/"adaptive_kg_pilot";d.mkdir(parents=True)
    cfg=tmp_path/"configs";cfg.mkdir()
    for n in ("chapter1_item_map_candidates.jsonl","chapter1_kc_candidates.jsonl","chapter1_edge_candidates.jsonl"):
        (d/n).write_bytes(b"{}\r\n")
    reg=cfg/"gencode_promoted_capabilities.json"
    reg.write_bytes(b"{}\r\n")
    pin=tmp_path/"verified.txt";pin.write_bytes(b"ok\r\n")
    monkeypatch.setattr(rt,"DIR",d)
    manifest={"status":"approved_opt_in","graph_sha256":rt._version(),"registry_sha256":hashlib.sha256(b"{}\n").hexdigest(),"verified_operations":207,"verified_skills":14,"verified_files":{"verified.txt":hashlib.sha256(b"ok\n").hexdigest()}}
    (cfg/"adaptive_chapter1_release.json").write_text(json.dumps(manifest),encoding="utf8")
    assert rt.release_ready()
    reg.write_bytes(b"{}\n")
    assert rt.release_ready()
    reg.write_bytes(b'{"modified":1}\n')
    assert not rt.release_ready()

def test_adaptive_tutor_uses_own_question_and_marks_help(chapter_student,monkeypatch):
    from core.routes import analysis
    from models import db,AdaptiveChapter1State
    app,c,g,slots=chapter_student
    calls=[]
    def fake(prompt,**kw):
        calls.append((prompt,kw))
        return {"reply":"\u5148\u5c07\u6578\u5b57\u7684\u6b63\u8ca0\u7b26\u865f\u78ba\u8a8d\u4e00\u6b21\u3002","follow_up_prompts":[]}
    monkeypatch.setattr(analysis,"get_chat_response",fake)
    assert c.get("/adaptive/chapter1",query_string=SCOPE,follow_redirects=True).status_code==200
    with c.session_transaction() as sess:token=sess["chapter1_chapter_token"];uid=int(sess["_user_id"])
    h={"X-Adaptive-Pilot":token,"X-Adaptive-Mode":"chapter"}
    q=c.post("/adaptive/chapter1/event?mode=chapter",json={"action":"next"},headers=h).json
    body={"question_uid":q["question_uid"],"question":"\u6211\u8a72\u600e\u9ebc\u958b\u59cb\uff1f","question_text":"FORGED_UNTRUSTED"}
    assert c.post("/chat_ai",json=body).status_code in (403,404)
    assert c.post("/chat_ai",json={**body,"question_uid":"ch1-forged"},headers=h).status_code==409
    r=c.post("/chat_ai",json=body,headers=h)
    assert r.status_code==200 and r.json.get("reply"),r.get_data(as_text=True)[:400]
    assert calls and "FORGED_UNTRUSTED" not in str(calls)
    assert any(q["question_text"] in prompt or q["question_text"] in str(kw.get("question_context","")) for prompt,kw in calls)
    with app.app_context():
        row=db.session.get(AdaptiveChapter1State,uid)
        run=json.loads(row.runs_json)["chapter"]
        assert run["state"]["assisted"] is True
        a=_answer(g,run)
    r=c.post("/adaptive/chapter1/event?mode=chapter",json={"action":"submit","question_uid":q["question_uid"],"request_id":"tutor-help-test","answer":a},headers=h)
    assert r.status_code==200 and r.json["correct"] and r.json["evidence"]=="not_independent"
