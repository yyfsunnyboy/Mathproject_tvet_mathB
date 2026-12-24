from collections import Counter
from fractions import Fraction
from types import SimpleNamespace
import re
import sympy as sp
from sympy.parsing.sympy_parser import parse_expr, standard_transformations, implicit_multiplication_application
from core import junior_kangxuan_32_candidate as c
from core.checkers.multi_part_answer_checker import check_multi_part_answer

X=sp.Symbol("x")
Y=sp.Symbol("y")

def expr(text):
    def grab(s,index):
        assert s[index]=="{"
        level=1;end=index+1
        while level:
            level+=(s[end]=="{")-(s[end]=="}");end+=1
        return s[index+1:end-1],end
    while r"\frac" in text:
        i=text.index(r"\frac");n,end=grab(text,i+5);d,finish=grab(text,end)
        text=text[:i]+f"(({n})/({d}))"+text[finish:]
    t=text.replace("×","*").replace("÷","/").replace("[","(").replace("]",")")
    return parse_expr(t,local_dict={"x":X,"y":Y},transformations=standard_transformations+(implicit_multiplication_application,))

def residual(eq):
    L,R=eq.split("=");return sp.expand(expr(L)-expr(R))

def unique_solution(eq):
    poly=sp.Poly(residual(eq),X)
    assert poly.degree()==1,eq
    result=-poly.nth(0)/poly.nth(1)
    return Fraction(str(result))

def math_stems(p):return re.findall(r"\\\((.*?)\\\)",p["question_text"])

def test_pending_roundtrip_and_independent_oracle(tmp_path):
    from scripts.prepare_junior_kangxuan_32_v3_candidate import prepare
    assert set(prepare(tmp_path/"pending")["blockers"])=={"human_review_not_approved","approved_revision_mismatch"}
    assert len(c.OPERATIONS)==29
    for op,order in c.OPERATIONS.items():
        assert len({c.generate(order,s)["question_text"] for s in range(20)})>1
        if order in range(20,26):
            assert {c.generate(order,v)["correct_answer"]["part_1"] for v in range(20)}=={"是","否"}
        for seed in range(20):
            p=c.adapt(c.build(seed=seed,domain_operation=op),domain_operation=op)
            ans=p["correct_answer"]; grade=lambda v:check_multi_part_answer(v,ans,answer_contract=p["answer_contract"])["is_correct"]
            assert grade(ans),(order,seed,p)
            assert not grade(dict(ans,part_1="999999"))
            assert not grade(dict(list(ans.items())[1:]))
            stems=math_stems(p)
            if order in set(range(4,20))|{28}:
                assert [unique_solution(eq) for eq in stems]==[Fraction(x) for x in ans.values()],(order,seed,p)
            if order in {4,6,12}: assert Fraction(ans["part_1"])>0
            if order==16: assert 1<Fraction(ans["part_2"]).denominator<=18
            if order==19: assert 1<Fraction(ans["part_1"]).denominator<=18
            if order==5: assert ans["part_1"]=="0"
            if order==7: assert Fraction(ans["part_1"])<0
            if order in {12,13}:
                slope=sp.Poly(residual(stems[0]),X).nth(1)
                assert (slope>0)==(order==12)
            if order==13: assert sp.Poly(residual(stems[1]),X).nth(1)<0
            if order==1:
                q,other,total=map(int,re.findall(r"\d+",p["question_text"]))
                assert expr(ans["part_1"].split("=")[0])==q*X+other
                assert expr(ans["part_1"].split("=")[1])==total
                assert not grade({"part_1":f"x={Fraction(total-other,q)}"})
                assert grade({"part_1":f"{total}={other}+{q}x"})
            if order==2:
                m,extra=re.findall(r"\d+",p["question_text"])[:2]
                old=re.search(r"今年 (\d+) 歲",p["question_text"]).group(1)
                assert expr(ans["part_1"])==int(m)*Y+int(extra)
                assert expr(ans["part_2"].split("=")[1])==int(old)
                assert not grade(dict(ans,part_2=f"y={Fraction(int(old)-int(extra),int(m))}"))
            if order in (3,22):
                var=Fraction(ans["part_1"] if order==3 else re.search(r"x=(-?\d+)",p["question_text"]).group(1))
                valid=residual(stems[0]).subs(X,sp.Rational(var.numerator,var.denominator))==0
                assert valid if order==3 else valid==(ans["part_1"]=="是")
            if order==20:assert (ans["part_1"]=="是")==("=" in stems[0])
            if order==21:
                m=re.search(r'比 x (大|小) (\d+) 的數是 (-?\d+)',p["question_text"])
                offset=int(m.group(2))*(1 if m.group(1)=="大" else -1)
                assert (ans["part_1"]=="是")== (residual(stems[0]).subs(X,int(m.group(3))-offset)==0)
            if order==23:
                assert (ans["part_1"]=="是")== (unique_solution(stems[0])==unique_solution(stems[1]))
            if order==24:assert (ans["part_1"]=="是")==("c=0" not in p["question_text"])
            if order==25:
                m=re.search(r"若 (\d+)x=(\d+)，則 x=(\d+)÷(\d+)",p["question_text"])
                a,b,n,d=map(int,m.groups());assert (ans["part_1"]=="是")== (Fraction(b,a)==Fraction(n,d))
            if order==26:
                parent,year,ratio=map(int,re.findall(r"\d+",p["question_text"])[:3])
                target=Fraction(parent-year,ratio)+year
                assert [s for s in stems if unique_solution(s)==target]==[stems["ABCD".index(ans["part_1"])]]
            if order==27:
                target=int(re.search(r"x=(-?\d+)",p["question_text"]).group(1))
                assert [s for s in stems if unique_solution(s)==target]==[stems["ABCD".index(ans["part_1"])]]
            if order==29:
                roots=[unique_solution(s) for s in stems]
                assert roots[0]==roots[2]==Fraction(ans["part_3"]) and roots[0]!=roots[1]

def test_catalog_and_mastery():
    from unittest.mock import patch
    with patch.object(c,"reviewed_order",side_effect=lambda r:r.order):
        rows=[SimpleNamespace(id=32000+i,order=i) for i in range(1,30)]
        cat=c.resolve_catalog(rows)
        assert len(cat)==29
        assert not c.resolve_catalog(rows[:-1]) and not c.resolve_catalog(rows+[rows[0]])
        counts=[Counter(row["stage"] for row in cat.values() if row["skill_id"]==s) for s in c.SKILLS]
        assert [tuple(x[s] for s in ("basic","advanced","assessment")) for x in counts]==[(4,0,1),(13,8,3)]

def test_stage_chapter_real_student_routes(monkeypatch):
    from app import app
    from models import SkillInfo,User,StudentProblemTypeMastery,db
    from core import junior_kangxuan_11_runtime as runtime
    from core.gencode import registered_operation_dispatch as dispatch
    from core.session import get_current
    assert "pytest_isolated" in str(app.config["SQLALCHEMY_DATABASE_URI"])
    with app.app_context():
        user=User(username="kx32-test-student",role="student",password_hash="session-only")
        db.session.add(user)
        for skill in c.SKILLS:
            if not db.session.get(SkillInfo,skill):
                db.session.add(SkillInfo(skill_id=skill,skill_en_name="fixture",skill_ch_name="fixture",description="fixture",gemini_prompt="fixture"))
        db.session.commit();uid=str(user.id)
    with app.test_request_context():
        assert not runtime.worksheet(c.SCOPE[3])
    monkeypatch.setattr(c,"reviewed_order",lambda row:row.order)
    catalog=c.resolve_catalog([SimpleNamespace(id=32000+i,order=i) for i in range(1,30)])
    monkeypatch.setattr(runtime,"_fresh_catalog_32",lambda:catalog)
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
            types=Counter(row["stage"] for row in rows)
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
        for pos in range(1,5):
            res=client.get("/chapter-self-practice",query_string=dict(scope,item=pos))
            assert res.status_code==200
            q=get_current();assert q["chapter_assessment"]
            assert not submit(q,dict(q["correct_answer"],part_1="999999"))["correct"]
            assert submit(q,q["correct_answer"])["correct"]
        assert StudentProblemTypeMastery.query.filter_by(user_id=int(uid),status="MASTERED").count()==29
        change=client.post("/chapter-self-practice",query_string=dict(scope,item=1),data={"action":"regenerate"})
        assert change.status_code==303 and "3-2" in change.location

