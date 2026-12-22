"""U6 source-fidelity and independent answers; no production DB."""
import pytest
from agent_domains_candidate.elective_a1_u06_integral_applications.binding import ReviewedBinding
from agent_domains_candidate.elective_a1_u06_integral_applications import source_contracts as src
from agent_domains_candidate.elective_a1_u06_integral_applications.checkers import grade_details

@pytest.fixture(scope="module")
def binding(): return ReviewedBinding()

@pytest.mark.parametrize("key",src.ORDERED_KEYS)
def test_20_seeds(binding,key):
    stems=set()
    for seed in range(20):
        q=binding.build_local(key,seed); stems.add(q["question_text"])
        assert q["reference_solution"] and len(q["tutor_hints"])==3
        if key in src.UNGRADED_KEYS:
            assert q["graded"] is False and not q["records_skill_mastery"]
            assert q["answer_contract"]["parts"]==[]
            assert grade_details(q,{})[0] is None
            continue
        a=q["correct_answer"]
        assert grade_details(q,a)[0] is True
        assert grade_details(q,{k:"@@INVALID@@" for k in a})[0] is False
        assert grade_details(q,{k:v for k,v in a.items() if k!=next(iter(a))})[0] is False
    assert len(stems)==(1 if key in src.FIXED_KEYS else 20)

@pytest.mark.parametrize("key,expected",[
 ("ex1",{"answer1":"8/3"}),("pr1",{"answer1":"16/3"}),("ex2",{"answer1":"9"}),("pr2",{"answer1":"9/2"}),("ex3",{"answer1":"16"}),("pr3",{"answer1":"1/2"}),
 ("ex4",{"ratio":"5:3:4"}),("pr4",{"ratio":"1:2:1"}),("ex5",{"section":"2*(3-x)^2/9","volume":"2"}),("pr5",{"section":"sqrt(3)*x^2/4","volume":"2*sqrt(3)/3"}),
 ("pr6",{"volume":"sqrt(2)*a^3/3"}),("ex6",{"volume":"8*pi/15"}),("pr7",{"volume":"31*pi/5"}),("ex8",{"volume":"2*pi/15"}),("pr9",{"volume":"10*pi/3"}),("ex9",{"arc":"1","volume":"24*pi^2"}),("pr10",{"volume":"186*pi+45*pi^2"}),
 ("tf1",{"answer":"○"}),("tf2",{"answer":"○"}),("tf3",{"answer":"×"}),("tf4",{"answer":"○"}),("tf5",{"answer":"×"}),
 ("basic1",{"answer1":"18"}),("basic2",{"answer1":"32/3"}),("basic3",{"answer1":"8"}),("basic4",{"answer":"108"}),("basic5",{"area":"4/3","volume":"32*pi/15"}),("basic6",{"volume":"44*pi/15"}),("basic7",{"area":"4/3"}),
 ("adv8",{"area":"4/3","c":"2-4^(1/3)"}),("adv9",{"point":"(6,36)"}),("adv10",{"area":"4*t^3/3-2*t^2+8/3","t":"1","minimum":"2"}),("adv11",{"a":"-1/4","b":"6","volume":"786*pi/5"}),("adv12",{"percent":"10.4%","k":"2","gini":"14/45"}),
])
def test_pdf_oracle(binding,key,expected):
    assert grade_details(binding.build_local(key,0),expected)[0] is True

def test_ratio_grade_and_percent(binding):
    q=binding.build_local("ex4",0)
    assert grade_details(q,{"ratio":"10:6:8"})[0] is True
    assert grade_details(q,{"ratio":"5:4:3"})[0] is False
    assert grade_details(q,{"ratio":"-5:-3:-4"})[0] is False
    assert grade_details(q,{"ratio":"5:3"})[0] is False
    q=binding.build_local("adv12",0)
    assert grade_details(q,{"percent":"10.4","k":"2","gini":"14/45"})[0] is True
    assert grade_details(q,{"percent":"0.104","k":"2","gini":"14/45"})[0] is False
