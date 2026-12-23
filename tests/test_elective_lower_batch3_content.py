"""Independent student-path verification for lower elective Batch 3."""
import json
from pathlib import Path
import re
from fractions import Fraction
from math import comb
import sympy as sp
from tests.test_elective_promoted_grading_dispatch import formal_app
from tests.test_elective_upper_batch2_content import student, stored, submit

ROOT=Path(__file__).resolve().parents[1]

def unit(i):
    return json.loads((ROOT/f"configs/general_high_elective_a2_u0{i}_candidate_coverage.json").read_text("utf8"))

def direct(client,i,key,seed=0):
    cfg=unit(i); p=cfg["sources"][key]
    response=client.get("/get_next_question",query_string={"skill":p["skill_id"],"component_id":f"src_{p['id']}","nav_volume":cfg["volume"],"nav_chapter":cfg["chapter"],"gen_seed":seed})
    assert response.status_code==200
    return response.json

def chapter(client,i,item):
    cfg=unit(i)
    response=client.get("/chapter-self-practice",query_string={"volume":cfg["volume"],"chapter":cfg["chapter"],"item":item})
    assert response.status_code==200
    return json.loads(re.search(r"const CHAPTER_QUESTION = (.*?);\s*\n",response.get_data(as_text=True)).group(1))

def test_rank_description_exactness_and_mathlive_radicals(student):
    from agent_domains_candidate.elective_a2_u03_complex_polynomial_roots.checkers import check_complex_roots
    for text in (r"3\sqrt3i,-3\sqrt3i",r"3\sqrt{3}i,-3\sqrt{3}i","3sqrt(3)i,-3sqrt(3)i","±3√3i"):
        assert check_complex_roots(text,r"3\sqrt{3}i,-3\sqrt{3}i")
    for text in (r"3\sqrt4i,-3\sqrt3i", r"3\sqrt33i,-3\sqrt3i",r"3\sqrt3i",r"3\sqrt3i,-3\sqrt3i,0"):
        assert not check_complex_roots(text,r"3\sqrt{3}i,-3\sqrt{3}i")
    for seed,rank in ((0,"K"),(5,"Q"),(10,"J"),(15,"A")):
        for phrase in (f"只有1張點數為{rank}",f"恰有1張點數「{rank}」",f"恰好1張{rank}"):
            q=direct(student,1,"pr1",seed)
            a={"support":"0,1,2,3,4","event":phrase}
            wrong_rank="A" if rank!="A" else "K"
            for bad in (f"只有2張點數為{rank}",f"至少1張{rank}",f"至多1張{rank}",f"沒有1張{rank}",f"恰好1張{wrong_rank}"):
                assert not submit(student,q,{**a,"event":bad})["correct"]
            assert submit(student,q,a)["correct"],(seed,phrase,stored(q))

def test_prerequisites_and_bounded_exact_arithmetic(student):
    from agent_domains_candidate.elective_a2_u01_discrete_random_variables import source_contracts as u1
    from agent_domains_candidate.elective_a2_u02_binomial_geometric import source_contracts as u2
    from agent_domains_candidate.elective_a2_u03_complex_polynomial_roots import source_contracts as u3
    from agent_domains_candidate.elective_a2_u01_discrete_random_variables.checkers import parse_expression
    stems1=set(); stems2=set()
    for seed in range(20):
        text,parts,*_=u1.draw("basic7",seed);stems1.add(text)
        n=3+seed//5; p=(Fraction(2,3),Fraction(1,2),Fraction(1,3),Fraction(1,4),Fraction(3,4))[seed%5]
        probs=[(1-p)**j*p for j in range(n-1)]+[(1-p)**(n-1)]
        mean=sum((j+1)*v for j,v in enumerate(probs)); var=sum((j+1)**2*v for j,v in enumerate(probs))-mean**2
        expected=[sp.Rational(mean.numerator,mean.denominator),sp.Rational(var.numerator,var.denominator),sp.sqrt(sp.Rational(var.numerator,var.denominator))]
        assert all(sp.simplify(parse_expression(x["answer"])-v)==0 for x,v in zip(parts,expected))
        assert var.denominator<=4**10, (seed,var)
        text,parts,*_=u2.draw("basic6",seed);stems2.add(text)
        k=3+seed//7; target=(7,3,4,5,9,10,11)[seed%7]
        p=Fraction(sum(i+j==target for i in range(1,7) for j in range(1,7)),36)
        answer=(1-p)**(k-1)*p
        assert parse_expression(parts[0]["answer"])==sp.Rational(answer.numerator,answer.denominator)
        assert answer.denominator<=18**5
        for key in ("ex11","pr13","basic8"):
            assert "實係數三次方程式" in u3.draw(key,seed)[0]
        assert "−2q" not in u3.draw("tf3",seed)[3]
    assert len(stems1)==len(stems2)==20
    q=direct(student,3,"ex11",9)
    assert "實係數三次方程式" in q["question_text"]
    q=direct(student,3,"pr13",9)
    assert "實係數三次方程式" in q["question_text"]
    q=direct(student,1,"basic7",0)
    assert stored(q)["correct_answer"]=={"e":r"\frac{13}{9}","v":r"\frac{38}{81}","s":r"\frac{\sqrt{38}}{9}"}
    q=chapter(student,1,10)
    answer=stored(q)["correct_answer"]
    assert sp.denom(parse_expression(answer["v"]))<=4**10
    assert submit(student,q,{**answer,"e":"0"})["correct"] is False
    assert submit(student,q,answer)["correct"] is True
    q=direct(student,2,"basic6",0)
    assert submit(student,q,{"prob":"25/217"})["correct"] is False
    assert submit(student,q,{"prob":"25/216"})["correct"] is True
    q=chapter(student,2,9)
    text=q["question_text"].replace(r"\(","").replace(r"\)","")
    k=int(re.search(r"第\s*(\d+)\s*次",text).group(1))
    target=int(re.search(r"和為\s*(\d+)",text).group(1))
    p=Fraction(sum(i+j==target for i in range(1,7) for j in range(1,7)),36)
    answer=(1-p)**(k-1)*p
    assert submit(student,q,{"prob":str(answer+1)})["correct"] is False
    assert submit(student,q,{"prob":str(answer)})["correct"] is True
    q=direct(student,2,"adv9",5)
    assert "點數為1向右1單位" in q["question_text"]
