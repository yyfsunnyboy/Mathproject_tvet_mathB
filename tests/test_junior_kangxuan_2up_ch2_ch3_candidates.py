import importlib
from fractions import Fraction
import pytest
from core.checkers.multi_part_answer_checker import _check_part,check_multi_part_answer

@pytest.mark.parametrize("code,count",[("21",29),("22",37),("23",28),("31",32),("32",19)])
def test_all_actual_shared_checkers(code,count):
    domain=importlib.import_module("core.junior_kangxuan_2up_"+code+"_candidate")
    assert len(domain.OPERATIONS)==count
    for op in domain.OPERATIONS:
        for seed in range(20):
            q=domain.generate(op,seed)
            env=domain.build(seed=seed,domain_operation=op)
            assert domain.validate(env)
            assert domain.adapt(env,domain_operation=op)["answer"]==q["answer"]
            for p in q["answer_contract"]["parts"]:
                ans=q["answer"][p["key"]]
                kw=dict(expected_answer=ans,checker=p["checker"],equivalence_type=p["equivalence_type"],part=p)
                assert _check_part(student_answer=ans,**kw),(code,op,seed,p)
                assert not _check_part(student_answer="INVALID",**kw)
                try:v=Fraction(ans)
                except (TypeError,ValueError,ZeroDivisionError):continue
                if v.denominator in (1,2,4,5,8,10,20,25,40,50,100) and not p.get("required_form"):
                    assert _check_part(student_answer=str(float(v)),**kw)
    if code=="31":
        for seed in range(20):
            q=domain.generate(15,seed)
            answers=dict(q["answer"]);answers["part_3"],answers["part_4"]=answers["part_4"],answers["part_3"]
            assert check_multi_part_answer(answers,q["answer"],answer_contract=q["answer_contract"],payload=q)["overall_correct"]
            answers["part_4"]=answers["part_3"]
            assert not check_multi_part_answer(answers,q["answer"],answer_contract=q["answer_contract"],payload=q)["overall_correct"]
