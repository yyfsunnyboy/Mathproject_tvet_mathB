import pytest
from core.handwriting_ai_check import HandwritingCheckContext, normalize_multi_part_handwriting_answer
from core.elective_a1_u01_candidate_runtime import _normalize_series_area_answers
from core.domain.promoted.elective_a1_u01_sequence_limits import domain

PIN=next(p for p in domain.PINS["sources"].values() if p["builder_key"]=="ex11")
def q_for(seed):
    return domain.build_source(seed=seed,domain_operation=PIN["operation"],constraints={"source_id":PIN["id"],"skill_id":PIN["skill"]})["payload"]
def ctx_for(q):
    return HandwritingCheckContext(skill_id=q["skill_id"],problem_type_id=q["problem_type_id"],question_text=q["question_text"],answer_type="multi_part",correct_answer=q["correct_answer"],answer_contract=q["answer_contract"],
        checker=q["answer_contract"]["checker_key"],equivalence="")
def grade(q, v):
    return domain.grade_verified(q,_normalize_series_area_answers(q,v))
def recognized(q,v):
    return normalize_multi_part_handwriting_answer(v,ctx_for(q))

@pytest.mark.parametrize("seed",range(1,26))
def test_nested_fraction_and_sum_chain(seed):
    q=q_for(seed); a=q["correct_answer"]
    from core.domain.promoted.elective_a1_u01_sequence_limits.candidates.checkers import parse_expression
    area=int(parse_expression(a["sum"])/2)
    formula=rf"\frac{{{area}}}{{2^{{n-1}}}}"
    text=rf"a_2={a['a2']}\na_3={a['a3']}\na_n={formula}\nS={area}/(1-1/2)={2*area}"
    v=recognized(q,text)
    assert v["sum"]==str(2*area) and grade(q,v)
    assert grade(q,dict(a,an=formula))
    assert grade(q,dict(a,a2=str(area/2),a3=str(area/4),an=formula))
    assert not grade(q,dict(a,an=rf"\frac{{{area}}}{{2^n}}"))
    assert not grade(q,dict(a,sum=str(2*area+1)))
    assert not grade(q,dict(v,an=""))
    assert not grade(q,dict(v,sum=""))

def test_no_guessed_sum_or_conflicting_assignment():
    q=q_for(1); a=q["correct_answer"]
    v=recognized(q,rf"a₂={a['a2']}\na₃={a['a3']}\naₙ={a['an']}\nS_n=50")
    assert v["sum"]=="" and not grade(q,v)
    v=recognized(q,{"a_2":a["a2"],"a₃":a["a3"],"a_n":a["an"],"S":a["sum"]})
    assert grade(q,v)
    v=recognized(q,rf"a₂={a['a2']}\na₂=999\na₃={a['a3']}\naₙ={a['an']}\nS={a['sum']}")
    assert v["a2"]=="" and not grade(q,v)
    v=recognized(q,{"a2":a["a2"],"a3":a["a3"],"an":a["an"],"S":0})
    assert v["sum"]=="0" and not grade(q,v)
