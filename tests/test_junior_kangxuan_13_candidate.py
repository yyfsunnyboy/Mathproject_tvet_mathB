from collections import Counter
from fractions import Fraction
import ast
import re

from core import junior_kangxuan_13_candidate as c
from core.checkers.multi_part_answer_checker import check_multi_part_answer


def _arithmetic(text):
    text=text.translate(str.maketrans("−×÷[]","-*/()"))
    text=re.sub(r"[|]([^|]+)[|]",r"abs(\1)",text)
    def visit(node):
        if isinstance(node,ast.Constant) and type(node.value) is int:
            return Fraction(node.value)
        if isinstance(node,ast.UnaryOp) and isinstance(node.op,ast.USub):
            return -visit(node.operand)
        if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id=="abs":
            return abs(visit(node.args[0]))
        left,right=visit(node.left),visit(node.right)
        if isinstance(node.op,ast.Add): return left+right
        if isinstance(node.op,ast.Sub): return left-right
        if isinstance(node.op,ast.Mult): return left*right
        if isinstance(node.op,ast.Div): return left/right
        raise AssertionError(ast.dump(node))
    return visit(ast.parse(text.strip(),mode="eval").body)


def test_1_3_native_operations_graded_and_arithmetic_oracle(tmp_path):
    from scripts.prepare_junior_kangxuan_13_v3_candidate import prepare
    assert set(prepare(tmp_path/"pending")["blockers"])=={"human_review_not_approved","approved_revision_mismatch"}
    assert len(c.OPERATIONS)==31
    assert len({c.mastery_for(i) for i in range(1,32)})==30
    counts=[Counter({c.mastery_for(i):c.stage(i) for i in range(1,32) if c.skill_for(i)==owner}.values()) for owner in c.SKILLS]
    assert [tuple(row[k] for k in ("basic","advanced","assessment")) for row in counts]==[(4,2,1),(5,2,0),(6,7,3)]
    for op,order in c.OPERATIONS.items():
        assert len({c.generate(order,seed)["question_text"] for seed in range(20)})>1
        for seed in range(20):
            m=c.build(seed=seed,domain_operation=op)
            p=c.adapt(m,domain_operation=op)
            answer=p["correct_answer"]
            def grade(values):
                return check_multi_part_answer(values,answer,answer_contract=p["answer_contract"])["is_correct"]
            assert grade(answer)
            assert not grade(dict(answer,part_1="99999999"))
            assert not grade(dict(list(answer.items())[1:]))
            if p["question_text"].startswith("計算下列各式。"):
                expressions=re.split(r"[(][0-9]+[)] ",p["question_text"].rstrip("。"))[1:]
                assert len(expressions)==len(answer)
                assert [_arithmetic(t.rstrip("；")) for t in expressions]==[Fraction(x) for x in answer.values()]
            if order==21:
                counts=tuple(map(int,re.findall(r"[0-9]+",p["question_text"])))
                total,won_a,won_b,ties=counts
                assert total==won_a+won_b+ties
                assert p["table_data"]["interaction_mode"]=="readonly"
                win,loss,tie=map(lambda r:int(r[1]),p["table_data"]["rows"])
                assert list(map(int,answer.values()))==[won_a*win+won_b*loss+ties*tie,won_b*win+won_a*loss+ties*tie]

def test_1_3_authenticated_chapter_and_table(monkeypatch):
    from types import SimpleNamespace
    from app import app
    from models import SkillInfo, User, StudentProblemTypeMastery, db
    from core import junior_kangxuan_11_runtime as runtime
    from core.gencode import registered_operation_dispatch as dispatch
    from core.session import get_current
    from core.practice_type_mastery import get_skill_type_progress
    assert "pytest_isolated" in str(app.config["SQLALCHEMY_DATABASE_URI"])
    with app.app_context():
        user=User(username="kx13-stage-fixture",role="student",password_hash="session-fixture")
        db.session.add(user)
        for skill in c.SKILLS:
            if not db.session.get(SkillInfo,skill):
                db.session.add(SkillInfo(skill_id=skill,skill_en_name="fixture",skill_ch_name="fixture",
                                         description="fixture",gemini_prompt="fixture"))
        db.session.commit()
        uid=str(user.id)
    with app.test_request_context():
        assert runtime.worksheet(c.SCOPE[3])==[]
    monkeypatch.setattr(c,"reviewed_order",lambda row:row.order)
    catalog=c.resolve_catalog([SimpleNamespace(id=13000+i,order=i) for i in range(1,32)])
    monkeypatch.setattr(runtime,"_fresh_catalog_13",lambda:catalog)
    def native(domain,key):
        assert domain==c.DOMAIN_KEY and key in c.OPERATIONS
        return {"handler":c.build,"validator":c.validate,"payload_adapter":c.adapt}
    monkeypatch.setattr(dispatch,"resolve_operation_callables",native)
    monkeypatch.setitem(app.config,"WTF_CSRF_ENABLED",False)
    with app.test_request_context():
        slot=catalog[c.anchor(21)]
        issued=runtime.variant(slot,10)
        assert issued["table_data"]["rows"][1][0]=="輸"
        assert len(get_skill_type_progress(int(uid),c.skill_for(21))["stages"][1]["types"])==7
    with app.test_client() as client:
        with client.session_transaction() as session:
            session["_user_id"]=uid
            session["_fresh"]=True
        query={"volume":c.SCOPE[1],"chapter":c.SCOPE[2],"section":c.SCOPE[3]}
        for pos in range(1,5):
            response=client.get("/chapter-self-practice",query_string=dict(query,item=pos))
            assert response.status_code==200
            q=get_current()
            assert q["chapter_assessment"] and q["problem_type_id"] in c.OPERATIONS
            answer=q["correct_answer"]
            if pos==1: assert len(answer)==6
            def post(payload):
                return client.post("/check_answer",json={"question_uid":q["question_uid"],"skill_id":q["skill_id"],**payload}).get_json()
            assert not post({"answer":{"part_1":"999999"}})["correct"]
            assert post({"answer":answer})["correct"]
            if pos==4: assert post({"reference_only":True})["error_code"]=="REFERENCE_NOT_AVAILABLE"
        assert StudentProblemTypeMastery.query.filter_by(user_id=int(uid)).count()==0
