from fractions import Fraction
import ast
import re

from core import junior_kangxuan_23_candidate as c
from core.checkers.multi_part_answer_checker import check_multi_part_answer


def _arithmetic(text):
    text=text.replace(r"\times","*").replace(r"\div","/")
    text=re.sub(r"([0-9]+)\\frac[{]([0-9]+)[}][{]([0-9]+)[}]",r"(\1+(\2/\3))",text)
    text=re.sub(r"\\frac[{]([0-9]+)[}][{]([0-9]+)[}]",r"(\1/\2)",text)
    text=text.translate(str.maketrans("−[]","-()"))
    def eval_ast(node):
        if isinstance(node,ast.Constant) and type(node.value) in (int,float):
            return Fraction(str(node.value))
        if isinstance(node,ast.UnaryOp) and isinstance(node.op,ast.USub):
            return -eval_ast(node.operand)
        a,b=eval_ast(node.left),eval_ast(node.right)
        if isinstance(node.op,ast.Add):return a+b
        if isinstance(node.op,ast.Sub):return a-b
        if isinstance(node.op,ast.Mult):return a*b
        if isinstance(node.op,ast.Div):return a/b
        raise AssertionError("not an arithmetic expression")
    return eval_ast(ast.parse(text.strip(),mode="eval").body)


def test_native_fraction_oracle_and_exact_forms(tmp_path):
    from scripts.prepare_junior_kangxuan_23_v3_candidate import prepare
    assert set(prepare(tmp_path/"pending")["blockers"])=={"human_review_not_approved","approved_revision_mismatch"}
    assert len(c.OPERATIONS)==37
    assert len({c.anchor(i) for i in range(1,39)})==38
    for op,order in c.OPERATIONS.items():
        assert len({c.generate(order,s)["question_text"] for s in range(20)})>1
        for seed in range(20):
            p=c.adapt(c.build(seed=seed,domain_operation=op),domain_operation=op)
            expected=p["correct_answer"]
            grade=lambda x:check_multi_part_answer(x,expected,answer_contract=p["answer_contract"])["is_correct"]
            assert grade(expected),(order,seed,expected)
            assert not grade(dict(expected,part_1="999999"))
            assert not grade(dict(list(expected.items())[1:]))
            if order==2:
                value=Fraction(expected["part_3"])
                assert grade(dict(expected,part_3=f"{-value.numerator}/-{value.denominator}"))
                assert grade(dict(expected,part_3=rf"\frac{{{-value.numerator}}}{{-{value.denominator}}}"))
                assert not grade(dict(expected,part_3=f"{-2*value.numerator}/-{2*value.denominator}"))
            if order==23:
                assert Fraction(expected["part_2"]).denominator==1
            if order==36:
                assert Fraction(expected["part_4"]).denominator==1
            if order==31:
                item=Fraction(expected["part_1"])
                assert not grade(dict(expected,part_1=f"{item.numerator*2}/{item.denominator*2}"))
            if order in {7,8,9,10,11,12,13,14,15,16,17,18,20,21,22,23,33,36,38}:
                chunks=[v.split(r"\)",1)[0] for v in p["question_text"].split(r"\(")[1:]]
                math=[_arithmetic(chunk) for chunk in chunks]
                if order==38:
                    assert len(math)==3 and math[0]!=math[1] and math[0]!=math[2]
                    assert Fraction(expected["part_3"])==math[0]
                else:
                    assert [Fraction(v) for v in expected.values()]==math,(order,seed,math,expected)

def test_fraction_chapter_student_route_8_positions(monkeypatch):
    from types import SimpleNamespace
    from app import app
    from models import SkillInfo,User,StudentProblemTypeMastery,db
    from core import junior_kangxuan_11_runtime as runtime
    from core.gencode import registered_operation_dispatch as dispatch
    from core.session import get_current
    assert "pytest_isolated" in str(app.config["SQLALCHEMY_DATABASE_URI"])
    with app.app_context():
        user=User(username="kx23-stage-fixture",role="student",password_hash="session-only")
        db.session.add(user)
        for skill in c.SKILLS:
            if not db.session.get(SkillInfo,skill):
                db.session.add(SkillInfo(skill_id=skill,skill_en_name="fixture",skill_ch_name="fixture",description="fixture",gemini_prompt="fixture"))
        db.session.commit()
        uid=str(user.id)
    with app.test_request_context():
        assert not runtime.worksheet_scope(*c.SCOPE[1:])[1]
    monkeypatch.setattr(c,"reviewed_order",lambda row:row.order)
    catalog=c.resolve_catalog([SimpleNamespace(id=23000+i,order=i) for i in range(1,39)])
    monkeypatch.setattr(runtime,"_fresh_catalog_23",lambda:catalog)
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
        for pos in range(1,9):
            response=client.get("/chapter-self-practice",query_string=dict(scope,item=pos))
            assert response.status_code==200
            q=get_current()
            assert q["chapter_assessment"] and q["problem_type_id"] in c.OPERATIONS
            answer=q["correct_answer"]
            def submit(payload):
                return client.post("/check_answer",json={"question_uid":q["question_uid"],"skill_id":q["skill_id"],"answer":payload}).get_json()
            if pos==1:
                f=Fraction(answer["part_1"])
                assert not submit(dict(answer,part_1=f"{f.numerator*2}/{f.denominator*2}"))["correct"]
            else:
                assert not submit(dict(answer,part_1="999999"))["correct"]
            assert submit(answer)["correct"]
        assert StudentProblemTypeMastery.query.filter_by(user_id=int(uid)).count()==0
