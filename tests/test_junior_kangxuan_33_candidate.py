from collections import Counter
from fractions import Fraction as F
from types import SimpleNamespace
import re
from core import junior_kangxuan_33_candidate as c
from core.checkers.multi_part_answer_checker import check_multi_part_answer

def reasonable(n):return "是" if n>=0 and n.denominator==1 else "否"

def oracle(order,p):
    d=list(map(F,re.findall(r"-?\d+(?:\.\d+)?",p["question_text"])))
    if order==1:
        m,a,b=d;return [(b-a)/(m-1)]
    if order==2:
        a,m,b=d;return [(b-a)/(m-1)]
    if order in (3,4):
        if order==3:g,h,l,total=d
        else:h,l,total,g=d
        low=(total-h*g)/(h+l)
        return [low+g,low] if order==3 else [low,low+g]
    if order==5:
        a,b,c,e=d;return [(b+e)/(c-a)]
    if order==6:
        a,b,c,e=d;return [(b+c)/(e-a)]
    if order in (7,8):
        a,b,c=d;return [(b*a/10+c)/(1-b/10)]
    if order==9:
        u,h,cd,de,area=d
        assert h==cd+de
        assert len(p["visual_spec"]["lines"])==9
        assert any(x["label"]=="BC=x" for x in p["visual_spec"]["points"])
        return [(2*area-u*cd)/h]
    if order==10:
        m,b,h,a=d;return [(2*a/h+b)/(1+m)]
    if order==11:
        total,t,m,e=d;return [total-2*(total+t-m*t-e)/(m+1)]
    if order==12:
        diff,t,m=d;return [diff/(m-1)+t]
    if order==13:
        fast,slow,g=d;return [fast*g/(fast-slow)]
    if order==14:
        u,v,t=d;return [t*u*v/(u+v)]
    if order==15:
        full,g,n,total=d;return [reasonable((total-n*full)/(full-g))]
    if order==16:
        prices=[F(x[1]) for x in p["table_data"]["rows"]]
        return [reasonable((d[0]-prices[0])/prices[1])]
    if order==17:
        a,b,one,r=d
        assert one==1 and p["visual_spec"]["arrows"][0]["start"][0]>p["visual_spec"]["arrows"][0]["end"][0]
        return [-(a+b)/(r-1)]
    if order==18:
        count,h,l,total,*_=d
        high=(total-count*l)/(h-l);return [high,count-high]
    if order==19:
        old,left,extra,new=d;return [(new*extra-left)/(old-new)]
    if order==20:
        disc,extra=d;return [10*extra/(disc-5)]
    if order==21:
        ago,m,extra,later,diff=d;return [ago+(diff-extra)/(m-1)]
    if order==22:
        ten,tens,five,one,others,total=d
        x=(total-ten*tens-others)/(five-one)
        return ["是" if 0<=x<=others and x.denominator==1 else "否"]
    raise AssertionError(order)

def test_pending_roundtrip_and_independent_oracle(tmp_path):
    from scripts.prepare_junior_kangxuan_33_v3_candidate import prepare
    assert set(prepare(tmp_path/"pending")["blockers"])=={"human_review_not_approved","approved_revision_mismatch"}
    assert len(c.OPERATIONS)==22
    for op,order in c.OPERATIONS.items():
        assert len({c.generate(order,s)["question_text"] for s in range(20)})>1
        for seed in range(20):
            p=c.adapt(c.build(seed=seed,domain_operation=op),domain_operation=op)
            ans=p["correct_answer"]; grade=lambda v:check_multi_part_answer(v,ans,answer_contract=p["answer_contract"])["is_correct"]
            correct=oracle(order,p)
            assert list(ans.values())==list(map(str,correct)),(order,seed,p)
            assert grade(ans),(order,seed,p)
            wrong="否" if ans["part_1"]=="是" else "是" if ans["part_1"]=="否" else "999999"
            assert not grade(dict(ans,part_1=wrong))
            assert not grade(dict(list(ans.items())[1:]))

def test_catalog_and_mastery():
    from unittest.mock import patch
    with patch.object(c,"reviewed_order",side_effect=lambda r:r.order):
        rows=[SimpleNamespace(id=33000+i,order=i) for i in range(1,23)]
        cat=c.resolve_catalog(rows)
        assert len(cat)==22
        assert not c.resolve_catalog(rows[:-1]) and not c.resolve_catalog(rows+[rows[0]])
        counts=[Counter({row["mastery_type"]:row["stage"] for row in cat.values() if row["skill_id"]==s}.values()) for s in c.SKILLS]
        assert [tuple(x[s] for s in ("basic","advanced","assessment")) for x in counts]==[(2,0,1),(2,0,1),(1,1,1),(1,0,1),(1,1,0),(1,1,1),(1,1,0),(2,0,1)]

def test_stage_chapter_real_student_routes(monkeypatch):
    from app import app
    from models import SkillInfo,User,StudentProblemTypeMastery,db
    from core import junior_kangxuan_11_runtime as runtime
    from core.gencode import registered_operation_dispatch as dispatch
    from core.session import get_current
    assert "pytest_isolated" in str(app.config["SQLALCHEMY_DATABASE_URI"])
    with app.app_context():
        user=User(username="kx33-test-student",role="student",password_hash="session-only")
        db.session.add(user)
        for skill in c.SKILLS:
            if not db.session.get(SkillInfo,skill):
                db.session.add(SkillInfo(skill_id=skill,skill_en_name="fixture",skill_ch_name="fixture",description="fixture",gemini_prompt="fixture"))
        db.session.commit();uid=str(user.id)
    with app.test_request_context():
        assert not runtime.worksheet(c.SCOPE[3])
    monkeypatch.setattr(c,"reviewed_order",lambda row:row.order)
    catalog=c.resolve_catalog([SimpleNamespace(id=33000+i,order=i) for i in range(1,23)])
    monkeypatch.setattr(runtime,"_fresh_catalog_33",lambda:catalog)
    def native(domain,key):
        assert domain==c.DOMAIN_KEY and key in c.OPERATIONS
        return {"handler":c.build,"validator":c.validate,"payload_adapter":c.adapt}
    monkeypatch.setattr(dispatch,"resolve_operation_callables",native)
    monkeypatch.setitem(app.config,"WTF_CSRF_ENABLED",False)
    with app.test_client() as client:
        with client.session_transaction() as session:
            session["_user_id"]=uid;session["_fresh"]=True
        def submit(q,answer):
            return client.post("/check_answer",json={"question_uid":q["question_uid"],"skill_id":q["skill_id"],"answer":answer}).get_json()
        for skill in c.SKILLS:
            rows=[row for row in catalog.values() if row["skill_id"]==skill]
            types=Counter({row["mastery_type"]:row["stage"] for row in rows}.values())
            n=0
            for stage in ("basic","advanced","assessment"):
                for _ in range(types[stage]):
                    res=client.get("/get_next_question",query_string={"skill":skill,"mode":"type_rotation"})
                    assert res.status_code==200
                    payload=res.get_json()
                    assert payload["practice_stage"]==stage
                    q=get_current()
                    assert not submit(q,dict(q["correct_answer"],part_1="999999"))["correct"]
                    n+=1
                    assert submit(q,q["correct_answer"])["mastered_types"]==n
        scope={"volume":c.SCOPE[1],"chapter":c.SCOPE[2],"section":c.SCOPE[3]}
        for pos in range(1,7):
            res=client.get("/chapter-self-practice",query_string=dict(scope,item=pos))
            assert res.status_code==200
            q=get_current();assert q["chapter_assessment"]
            assert not submit(q,dict(q["correct_answer"],part_1="999999"))["correct"]
            assert submit(q,q["correct_answer"])["correct"]
        assert StudentProblemTypeMastery.query.filter_by(user_id=int(uid),status="MASTERED").count()==21
        change=client.post("/chapter-self-practice",query_string=dict(scope,item=1),data={"action":"regenerate"})
        assert change.status_code==303 and "3-3" in change.location

