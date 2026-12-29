"""Ordinary practice navigation, synthetic student + real registered operations."""
from urllib.parse import quote
from core.adaptive_navigation import Navigator, sign_observation, REUSE
import pytest
from test_jh_adaptive_kg_pilot import student, SKILL

def test_sign_evidence_and_reuse():
    assert sign_observation({"a":"8"},{"a":"-8"},("a",)) is False
    assert sign_observation({"a":"-8.0"},{"a":"-8"},("a",)) is True
    assert sign_observation({"a":"3"},{"a":"-8"},("a",)) is None
    assert sign_observation({"a":"0"},{"a":"-8"},("a",)) is None
    n=Navigator("/practice/test")
    seen=set()
    for i in range(3):
        public=n.act({"action":"next"})
        q=n.current
        assert set(public).isdisjoint({"answer","correct_answer","reference_solution"})
        assert q["problem_type_id"] not in seen
        seen.add(q["problem_type_id"])
        a={k:str(-int(v)) for k,v in q["answer"].items()}
        payload=dict(action="submit",question_uid=q["question_uid"],answer=a,request_id=str(i))
        assert n.act(payload)["correct"] is False
        assert n.act(payload)["correct"] is False
        assert len(n.events)==i+1
    assert n.act({"action":"next"})["can_support"]
    assert n.act({"action":"offer","accept":True})["guidance"]
    p=n.act({"action":"next"}); q=n.current
    assert n.phase=="verification"
    n.act(dict(action="submit",question_uid=q["question_uid"],answer=q["answer"],request_id="v"))
    assert n.act({"action":"next"})["pilot_state"]=="nav_done"
    assert n.verification is True
    assert len(n.observed)==3
    for mode in ("correct","hint","magnitude","mixed"):
        n=Navigator("/practice/test")
        for i in range(3):
            p=n.act({"action":"next"});q=n.current
            a=dict(q["answer"])
            if mode=="hint":
                n.act(dict(action="hint",question_uid=q["question_uid"]))
                a={k:str(-int(v)) for k,v in a.items()}
            elif mode=="magnitude":a={k:str(abs(int(v))+100) for k,v in a.items()}
            elif mode=="mixed" and i<2:a={k:str(-int(v)) for k,v in a.items()}
            n.act(dict(action="submit",question_uid=q["question_uid"],answer=a,request_id=str(i)))
        assert not n.act({"action":"next"})["can_support"],mode
        assert n.act({"action":"offer","accept":False})["return_url"]=="/practice/test"
        if mode in ("hint","magnitude"): assert not n.observed

@pytest.fixture
def normal_student(student,monkeypatch):
    from core import junior_kangxuan_11_runtime as r
    from core.domain.promoted.junior_kangxuan_12_integer_add_subtract import domain as d
    app,client=student
    from models import SkillInfo,SkillCurriculum,db
    from core.adaptive_navigation import SKILL as PRE
    with app.app_context():
        if not db.session.get(SkillInfo,PRE):
            db.session.add(SkillInfo(skill_id=PRE,skill_en_name=PRE,skill_ch_name="正數與負數",description="fixture",gemini_prompt="fixture",is_active=True))
            db.session.flush()
            db.session.add(SkillCurriculum(skill_id=PRE,curriculum="junior_high",grade=7,volume="數學1上",chapter="1 整數的運算",section="1-1 負數與數線",display_order=1))
            db.session.commit()
    # Only the private source receipt catalog is synthetic. Actual dispatch,
    # promoted generator, checker, practice routes and UI are not mocked.
    component=d.anchor(7)
    slot=dict(source_anchor_id=component,skill_id=SKILL,operation="junior_kx_12_src07",mastery_type="junior_kx_12_src07",stage="basic",worksheet_order=None,graded=True,textbook_example_id=7654321)
    monkeypatch.setattr(r,"_fresh_catalog_12",lambda:{component:slot})
    return app,client,component

def test_normal_route_navigation(normal_student):
    from core.session import get_current
    app,c,component=normal_student
    page=c.get("/practice/"+quote(SKILL,safe=""))
    assert page.status_code==200 and 'id="nav-start"' in page.get_data(as_text=True)
    with c.session_transaction() as s:token=s["pilot_navigation_csrf"]
    with c:
        q=c.get("/get_next_question",query_string={"skill":SKILL,"mode":"type_rotation"})
        assert q.status_code==200,q.get_data(as_text=True)[:500]
        p=q.get_json()
        assert p["problem_type_id"]=="junior_kx_12_src07",p
        private=get_current()
    wrong={k:str(int(v)+1) for k,v in private["correct_answer"].items()}
    res=c.post("/check_answer",json=dict(skill_id=SKILL,question_uid=p["question_uid"],answer=wrong))
    assert res.status_code==200 and res.json["correct"] is False,res.get_data(as_text=True)[:500]
    assert c.post("/adaptive/kg-navigation/start",json=dict(question_uid=p["question_uid"])).status_code==403
    headers={"X-Adaptive-Navigation":token}
    assert c.post("/adaptive/kg-navigation/start",json=dict(question_uid="wrong"),headers=headers).status_code==409
    entry=c.post("/adaptive/kg-navigation/start",json=dict(question_uid=p["question_uid"]),headers=headers)
    assert entry.status_code==200,entry.get_data(as_text=True)
    nav_page=c.get(entry.json["url"])
    assert nav_page.status_code==200 and "補強導航" in nav_page.get_data(as_text=True)
    with c.session_transaction() as s:tok=s["adaptive_pilot_token"]
    nav=app.extensions["isolated_adaptive_pilot"][tok]["navigation"]
    assert component in nav.return_url
    def call(**body):return c.post("/adaptive/kg-pilot/event",headers={"X-Adaptive-Pilot":tok},json=body)
    for i in range(3):
        r=call(action="next");assert r.status_code==200
        q=nav.current
        a={k:str(-int(v)) for k,v in q["answer"].items()}
        assert call(action="submit",question_uid=q["question_uid"],answer=a,request_id="bad-"+str(i)).json["correct"] is False
    assert call(action="next").json["can_support"]
    assert call(action="offer",accept=True).json["guidance"]
    assert call(action="next").status_code==200
    assert call(action="submit",question_uid=nav.current["question_uid"],answer=nav.current["answer"],request_id="correct").json["correct"]
    back=call(action="next").json["return_url"]
    assert component in back
    assert c.get(back).status_code==200
    new=c.get("/get_next_question",query_string={"skill":SKILL,"mode":"type_rotation","component_id":component,"navigation_return":"1"})
    assert new.status_code==200 and new.json["question_uid"]!=p["question_uid"] and new.json["problem_type_id"]==p["problem_type_id"]
    assert c.post("/adaptive/kg-navigation/start",json=dict(question_uid=p["question_uid"]),headers=headers).status_code==409

def test_reused_diagnostic_seed_oracles():
    import re
    from core.adaptive_navigation import DOMAIN,REUSE
    from core.gencode.registered_operation_dispatch import dispatch_registered_operation
    from core.checkers.multi_part_answer_checker import check_multi_part_answer
    for op,component,fields,_ in REUSE:
        for seed in range(80):
            _,q=dispatch_registered_operation(DOMAIN,op,seed=seed)
            stem=q["question_text"];a=q["answer"]
            if op.endswith("04"):
                values=[-int(m) for m in re.findall(r"(?:向西 |低於基準 )(\d+)",stem)]
            elif op.endswith("05"):
                loss=int(re.search(r"直接損失 (\d+)",stem).group(1))
                cost,price=map(int,re.search(r"成本 (\d+) 元、售價 (\d+) 元",stem).groups())
                values=[-loss,price-cost]
            else:
                direction,m=re.search(r"向(左|右)移 (\d+) 格",stem).groups()
                level,n=re.search(r"(高|低)於水面 (\d+) 公尺",stem).groups()
                base,temp=map(int,re.search(r"以 (\d+)°C 為參考，現在是 (\d+)°C",stem).groups())
                values=[int(m)*(1 if direction=="右" else -1),int(n)*(1 if level=="高" else -1),temp-base]
            assert list(map(int,a.values()))==values and q["component_id"]==component
            grade=lambda v:check_multi_part_answer(v,a,answer_contract=q["answer_contract"],payload=q)["overall_correct"]
            assert grade(a)
            assert grade({k:v+".0" for k,v in a.items()})
            assert grade({k:str(int(v)*2)+"/2" for k,v in a.items()})
            wrong=dict(a);wrong[fields[0]]=str(-int(a[fields[0]]))
            assert not grade(wrong) and sign_observation(wrong,a,fields) is False
            incomplete=dict(a);incomplete.pop(fields[0]);assert not grade(incomplete)

def test_navigation_default_off(normal_student,monkeypatch):
    app,c,_=normal_student
    monkeypatch.setitem(app.config,"ADAPTIVE_PILOT_ENABLED",False)
    page=c.get("/practice/"+quote(SKILL,safe=""))
    assert page.status_code==200 and 'id="nav-start"' not in page.get_data(as_text=True)
    assert c.post("/adaptive/kg-navigation/start",json={"question_uid":"foo"}).status_code==404
    assert c.get("/get_next_question",query_string={"skill":SKILL,"navigation_return":"1"}).status_code==404
