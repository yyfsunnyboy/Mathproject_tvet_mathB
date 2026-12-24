from fractions import Fraction
import ast,re

from core import junior_kangxuan_24_candidate as c
from core.checkers.multi_part_answer_checker import check_multi_part_answer


def independent_expression(text):
    text=text.replace(r"\times","*").replace(r"\div","/").replace("×","*")
    def grab(index):
        assert text[index]=="{"
        level=1
        end=index+1
        while level:
            level+=(text[end]=="{")-(text[end]=="}")
            end+=1
        return text[index+1:end-1],end
    needle=r"\frac"
    while needle in text:
        i=text.index(needle)
        numerator,end=grab(i+len(needle))
        denominator,finish=grab(end)
        text=text[:i]+f"(({numerator})/({denominator}))"+text[finish:]
    text=text.replace("^{","**(").replace("}",")").replace("^","**").replace("[","(").replace("]",")")
    def walk(node):
        if isinstance(node,ast.Constant) and type(node.value) in (int,float):
            return Fraction(str(node.value))
        if isinstance(node,ast.UnaryOp) and isinstance(node.op,ast.USub):
            return -walk(node.operand)
        a,b=walk(node.left),walk(node.right)
        if isinstance(node.op,ast.Add):return a+b
        if isinstance(node.op,ast.Sub):return a-b
        if isinstance(node.op,ast.Mult):return a*b
        if isinstance(node.op,ast.Div):return a/b
        if isinstance(node.op,ast.Pow):return a**int(b)
        raise ValueError(ast.dump(node))
    return walk(ast.parse(text.strip(),mode="eval").body)


def test_native_and_power_oracle(tmp_path):
    from scripts.prepare_junior_kangxuan_24_v3_candidate import prepare
    assert set(prepare(tmp_path/"pending")["blockers"])=={"human_review_not_approved","approved_revision_mismatch"}
    assert len(c.OPERATIONS)==29
    for op,order in c.OPERATIONS.items():
        assert len({c.generate(order,s)["question_text"] for s in range(20)})>1
        for seed in range(20):
            p=c.adapt(c.build(seed=seed,domain_operation=op),domain_operation=op)
            expected=p["correct_answer"]
            grade=lambda v:check_multi_part_answer(v,expected,answer_contract=p["answer_contract"])["is_correct"]
            assert grade(expected),(order,seed,expected)
            assert not grade(dict(expected,part_1="999999"))
            assert not grade(dict(list(expected.items())[1:]))
            maths=[q.split(r"\)",1)[0] for q in p["question_text"].split(r"\(")[1:]]
            if order in {6,7,8,9,19,20,29}:
                assert [independent_expression(x) for x in maths]==[Fraction(v) for v in expected.values()],(order,seed,p)
            if order in {1,2,10,11,12,13,14,15,16,17,26,28}:
                fingers=iter(expected.values())
                for equation in maths:
                    expr=re.sub(r"\\square",lambda _:next(fingers),equation)
                    left,right=expr.split("=")
                    assert independent_expression(left)==independent_expression(right)
                assert next(fingers,None) is None
            if order==30:
                a,b,c0=map(independent_expression,maths)
                assert a<0<b and a<0<c0
                assert Fraction(expected["part_3"])==a

def test_power_chapter_student_route_5_positions(monkeypatch):
    from types import SimpleNamespace
    from app import app
    from models import SkillInfo,User,StudentProblemTypeMastery,db
    from core import junior_kangxuan_11_runtime as runtime
    from core.gencode import registered_operation_dispatch as dispatch
    from core.session import get_current
    assert "pytest_isolated" in str(app.config["SQLALCHEMY_DATABASE_URI"])
    with app.app_context():
        user=User(username="kx24-stage-fixture",role="student",password_hash="session-only")
        db.session.add(user)
        for skill in c.SKILLS:
            if not db.session.get(SkillInfo,skill):
                db.session.add(SkillInfo(skill_id=skill,skill_en_name="fixture",skill_ch_name="fixture",description="fixture",gemini_prompt="fixture"))
        db.session.commit()
        uid=str(user.id)
    with app.test_request_context():
        assert not runtime.worksheet_scope(*c.SCOPE[1:])[1]
    monkeypatch.setattr(c,"reviewed_order",lambda row:row.order)
    catalog=c.resolve_catalog([SimpleNamespace(id=24000+i,order=i) for i in range(1,31)])
    monkeypatch.setattr(runtime,"_fresh_catalog_24",lambda:catalog)
    def native(domain,key):
        assert domain==c.DOMAIN_KEY and key in c.OPERATIONS
        return {"handler":c.build,"validator":c.validate,"payload_adapter":c.adapt}
    monkeypatch.setattr(dispatch,"resolve_operation_callables",native)
    monkeypatch.setitem(app.config,"WTF_CSRF_ENABLED",False)
    with app.test_client() as client:
        with client.session_transaction() as session:
            session["_user_id"]=uid
            session["_fresh"]=True
        scope={"volume":c.SCOPE[1],"chapter":c.SCOPE[2],"section":c.SCOPE[3]}
        for pos in range(1,6):
            response=client.get("/chapter-self-practice",query_string=dict(scope,item=pos))
            assert response.status_code==200
            q=get_current()
            assert q["chapter_assessment"] and q["problem_type_id"] in c.OPERATIONS
            answer=q["correct_answer"]
            def submit(payload):
                return client.post("/check_answer",json={"question_uid":q["question_uid"],"skill_id":q["skill_id"],"answer":payload}).get_json()
            if pos==1:
                assert answer["part_5"]=="0"
                assert not submit(dict(answer,part_5="1"))["correct"]
            if pos==3:
                assert len(answer)==5
            assert not submit(dict(answer,part_1="999999"))["correct"]
            assert submit(answer)["correct"]
        assert StudentProblemTypeMastery.query.filter_by(user_id=int(uid)).count()==0
