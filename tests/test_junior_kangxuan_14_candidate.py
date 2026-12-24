from collections import Counter
from types import SimpleNamespace
import re

from core import junior_kangxuan_14_candidate as c
from core.checkers.exact_multi_choice import exact_choice_set_matches
from core.checkers.multi_part_answer_checker import check_multi_part_answer


def test_native_build_and_contracts(tmp_path):
    from scripts.prepare_junior_kangxuan_14_v3_candidate import prepare
    from core.checkers.integer_power_notation_checker import same_integer_power_notation

    proof=prepare(tmp_path/"pending")
    assert set(proof["blockers"])=={"human_review_not_approved","approved_revision_mismatch"}
    assert len(c.OPERATIONS)==27
    counts=[Counter({c.mastery_for(i):c.stage(i) for i in range(1,28) if c.skill_for(i)==owner}.values()) for owner in c.SKILLS]
    assert [tuple(row[k] for k in ("basic","advanced","assessment")) for row in counts]==[(6,2,3),(2,0,1),(4,3,2)]
    assert same_integer_power_notation(r"\left(-3\right)^{4}","(-3)^4")
    assert same_integer_power_notation("(-3)⁴","(-3)^4")
    assert not same_integer_power_notation("-3^4","(-3)^4")
    assert not same_integer_power_notation("9^2","(-3)^4")
    assert not same_integer_power_notation("81","(-3)^4")
    for op,order in c.OPERATIONS.items():
        assert len({repr(c.generate(order,seed)["correct_answer"])+c.generate(order,seed)["question_text"] for seed in range(20)})>1
        for seed in range(20):
            matrix=c.build(seed=seed,domain_operation=op)
            p=c.adapt(matrix,domain_operation=op)
            assert not any(ch in p["question_text"] for ch in ("\t","\x0c"))
            answer=p["correct_answer"]
            if order==22:
                assert answer in {"A","B","C","D"} and len(p["choices"])==4
                continue
            if order==24:
                assert exact_choice_set_matches(list(reversed(answer)),answer,p["choices"])
                assert not exact_choice_set_matches([answer[0]],answer,p["choices"])
                assert not exact_choice_set_matches(answer+[answer[0]],answer,p["choices"])
                continue
            grade=lambda x:check_multi_part_answer(x,answer,answer_contract=p["answer_contract"])["is_correct"]
            assert grade(answer),(order,seed,p)
            assert not grade(dict(answer,part_1="99999999"))
            assert not grade(dict(list(answer.items())[1:]))
            if order in {10,11,12,25}:
                val,exp=re.split(r"[*]10[\^]",answer["part_1"])
                wrong=f"{float(val)*10:g}*10^{int(exp)-1}"
                assert not grade(dict(answer,part_1=wrong))
            if order==9:
                assert len(answer)==5
                assert not grade(dict(answer,part_1=answer["part_2"]))
                assert not grade(dict(answer,part_2=answer["part_1"]))


def test_authenticated_chapter_exact_choices_and_forms(monkeypatch):
    from app import app
    from models import SkillInfo, User, StudentProblemTypeMastery, db
    from core import junior_kangxuan_11_runtime as runtime
    from core.gencode import registered_operation_dispatch as dispatch
    from core.session import get_current

    assert "pytest_isolated" in str(app.config["SQLALCHEMY_DATABASE_URI"])
    with app.app_context():
        user=User(username="kx14-stage-fixture",role="student",password_hash="session-only")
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
    catalog=c.resolve_catalog([SimpleNamespace(id=14000+i,order=i) for i in range(1,28)])
    monkeypatch.setattr(runtime,"_fresh_catalog_14",lambda:catalog)
    def native(domain,key):
        assert domain==c.DOMAIN_KEY and key in c.OPERATIONS
        return {"handler":c.build,"validator":c.validate,"payload_adapter":c.adapt}
    monkeypatch.setattr(dispatch,"resolve_operation_callables",native)
    monkeypatch.setitem(app.config,"WTF_CSRF_ENABLED",False)
    with app.test_client() as client:
        with client.session_transaction() as session:
            session["_user_id"]=uid
            session["_fresh"]=True
        query={"volume":c.SCOPE[1],"chapter":c.SCOPE[2],"section":c.SCOPE[3]}
        for pos in range(1,7):
            response=client.get("/chapter-self-practice",query_string=dict(query,item=pos))
            assert response.status_code==200
            q=get_current()
            assert q["chapter_assessment"] and q["problem_type_id"] in c.OPERATIONS
            answer=q["correct_answer"]
            def send(payload):
                return client.post("/check_answer",json={"question_uid":q["question_uid"],"skill_id":q["skill_id"],"answer":payload}).get_json()
            if pos==3:
                assert isinstance(answer,list) and len(answer)==2
                assert not send(answer[:1])["correct"]
                assert not send(answer+[answer[0]])["correct"]
                assert send(list(reversed(answer)))["correct"]
            elif pos==1:
                assert not send(next(k for k in "ABCD" if k!=answer))["correct"]
                assert send(answer)["correct"]
            else:
                assert not send(dict(answer,part_1="9999999"))["correct"]
                assert send(answer)["correct"]
        assert StudentProblemTypeMastery.query.filter_by(user_id=int(uid)).count()==0

def test_error_diagnosis_never_presents_an_accidentally_equal_wrong_step():
    from fractions import Fraction
    from test_junior_kangxuan_13_candidate import _arithmetic

    for seed in range(1000):
        q=c.generate(27,seed)
        pieces=q["question_text"].split(r"\(")[1:]
        expressions=[piece.split(r"\)",1)[0].replace(r"\times","×").replace("^","**") for piece in pieces]
        assert len(expressions)==3
        # Source operations contain small positive integer exponents only.
        def arithmetic_with_squares(stem):
            converted=re.sub(r"[(]-([0-9]+)[)]\*\*2",lambda m:str(int(m.group(1))**2),stem)
            converted=re.sub(r"([0-9]+)\*\*2",lambda m:str(int(m.group(1))**2),converted)
            return _arithmetic(converted)
        exact,wrong_a,wrong_b=map(arithmetic_with_squares,expressions)
        assert exact!=wrong_a and exact!=wrong_b
