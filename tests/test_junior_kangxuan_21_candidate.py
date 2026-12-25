from itertools import combinations
from math import prod
import re
from types import SimpleNamespace

from core import junior_kangxuan_21_candidate as c
from core.checkers.junior_factors_form_checker import check_junior_factors_form as form
from core.checkers.multi_part_answer_checker import check_multi_part_answer


def test_native_bundle_math_and_required_forms(tmp_path):
    from scripts.prepare_junior_kangxuan_21_v3_candidate import prepare
    assert set(prepare(tmp_path/"pending")["blockers"])=={"human_review_not_approved","approved_revision_mismatch"}
    assert len(c.OPERATIONS)==36
    assert len({c.mastery_for(i) for i in c.OPERATIONS.values()})==35
    assert len({c.anchor(i) for i in range(4,42)})==38
    assert form("7*3^4*2^{2}","2^2*3^4*7","canonical_prime_factorization")
    assert not form("4*3^4*7","2^2*3^4*7","canonical_prime_factorization")
    assert not form("2*2*3^4*7","2^2*3^4*7","canonical_prime_factorization")
    assert form("0234","0234","fixed_four_digits")
    assert not form("234","0234","fixed_four_digits")
    assert not form("0234.0","0234","fixed_four_digits")
    assert not form("０²³４","0234","fixed_four_digits")
    assert form("18×1,9×2,6×3","(1,18),(2,9),(3,6)","positive_factor_pairs")
    assert not form("1×18,18×1,2×9,3×6","(1,18),(2,9),(3,6)","positive_factor_pairs")
    assert not form("1,2,3,6,18,9","1,2,3,6,9,18","ascending_integer_list")
    assert 3 in {int(c.generate(22,s)["correct_answer"]["part_1"]) for s in range(20)}
    assert 5 in {int(c.generate(23,s)["correct_answer"]["part_1"]) for s in range(20)}
    assert any(len(c.generate(4,s)["correct_answer"]["part_2"].split(","))==8 for s in range(20))
    def dates_independent(number):
        lengths=(31,29,31,30,31,30,31,31,30,31,30,31)
        factors=[d for d in range(1,32) if number%d==0]
        dates=set()
        for group in combinations(factors,4):
            if prod(group)!=number:continue
            for first_pair in combinations(group,2):
                m=sum(first_pair)
                d=sum(group)-m
                if 1<=m<=12 and 1<=d<=lengths[m-1]:dates.add((m,d))
        return dates
    for operation,order in c.OPERATIONS.items():
        assert len({c.generate(order,seed)["question_text"] for seed in range(20)})>1
        for seed in range(20):
            p=c.adapt(c.build(seed=seed,domain_operation=operation),domain_operation=operation)
            expected=p["correct_answer"]
            grade=lambda values:check_multi_part_answer(values,expected,answer_contract=p["answer_contract"])["is_correct"]
            assert grade(expected),(order,seed,expected)
            assert not grade(dict(expected,part_1="99999999"))
            assert not grade(dict(list(expected.items())[1:]))
            if order==13:
                assert len(expected["part_2"].split(","))==1
            if order==14:
                assert expected["part_2"]=="0,9"
            if order==27:
                number=int(re.search(r"[0-9]+",p["question_text"])[0])
                assert dates_independent(number)=={tuple(map(int,expected.values()))}
            if order in {36,37}:
                mask=re.search(r"[0-9□]+",p["question_text"])[0]
                divs=(2,5,4) if order==36 else (9,3,11)
                oracle=lambda d:",".join(str(x) for x in range(10) if int(mask.replace("□",str(x)))%d==0)
                assert list(expected.values())==[oracle(d) for d in divs]
            if order==40:
                assert re.search(r"[0-9]{6}",p["question_text"])
                assert p["answer_contract"]["parts"][0]["input_type"]=="math_expression"
                assert len(expected["part_1"])==4
            if order==38: assert len(expected)==6


def test_authenticated_student_2_1_chapter_and_readiness(monkeypatch):
    from app import app
    from models import SkillInfo,User,StudentProblemTypeMastery,db
    from core import junior_kangxuan_11_runtime as runtime
    from core.gencode import registered_operation_dispatch as dispatch
    from core.session import get_current

    assert "pytest_isolated" in str(app.config["SQLALCHEMY_DATABASE_URI"])
    with app.app_context():
        user=User(username="kx21-stage-fixture",role="student",password_hash="session-only")
        db.session.add(user)
        for skill in c.SKILLS:
            if not db.session.get(SkillInfo,skill):
                db.session.add(SkillInfo(skill_id=skill,skill_en_name="fixture",skill_ch_name="fixture",description="fixture",gemini_prompt="fixture"))
        db.session.commit()
        uid=str(user.id)
    with app.test_request_context():
        assert not runtime.worksheet_scope(*c.SCOPE[1:])[1]
    monkeypatch.setattr(c,"reviewed_order",lambda row:row.order)
    catalog=c.resolve_catalog([SimpleNamespace(id=21000+i,order=i) for i in range(4,42)])
    assert len(catalog)==38 and not catalog[c.anchor(10)]["graded"]
    monkeypatch.setattr(runtime,"_fresh_catalog_21",lambda:catalog)
    def native(domain,key):
        assert domain==c.DOMAIN_KEY and key in c.OPERATIONS
        return {"handler":c.build,"validator":c.validate,"payload_adapter":c.adapt}
    monkeypatch.setattr(dispatch,"resolve_operation_callables",native)
    monkeypatch.setitem(app.config,"WTF_CSRF_ENABLED",False)
    with app.test_client() as client:
        with client.session_transaction() as session:
            session["_user_id"]=uid
            session["_fresh"]=True
        # Keep the source records and graded variants, but do not render the
        # extra original-textbook list on the junior student practice page.
        from core import junior_kangxuan_originals
        monkeypatch.setattr(junior_kangxuan_originals, "junior_original_links",
                            lambda skill, rows: [{"id": 21004, "label": "original-fixture"}])
        skill_id=next(iter(c.SKILLS))
        for params in ({}, {"classroom": "1"}, {"textbook_example_id": 21004}):
            page=client.get("/practice/"+skill_id,query_string=params)
            assert page.status_code==200
            assert b'<details id="math2-classroom-originals"' not in page.data
            assert b'data-textbook-original="21004"' not in page.data
        query={"volume":c.SCOPE[1],"chapter":c.SCOPE[2],"section":c.SCOPE[3]}
        for pos in range(1,8):
            response=client.get("/chapter-self-practice",query_string=dict(query,item=pos))
            assert response.status_code==200
            q=get_current()
            assert q["chapter_assessment"] and q["problem_type_id"] in c.OPERATIONS
            answer=q["correct_answer"]
            def submit(answer):
                return client.post("/check_answer",json={"question_uid":q["question_uid"],"skill_id":q["skill_id"],"answer":answer}).get_json()
            assert not submit(dict(answer,part_1="999999"))["correct"]
            assert submit(answer)["correct"]
        assert StudentProblemTypeMastery.query.filter_by(user_id=int(uid)).count()==0
