"""Lower elective last four units independent QA content repairs."""
import re
from hashlib import sha256
from base64 import b64decode
import sympy as sp
from tests.test_elective_lower_batch3_content import formal_app, student, direct, chapter, stored, submit, unit

def test_original_figure_delimiters_and_reference_solutions(student):
    q=direct(student,4,"ex9",0)
    assert r",\\)\(D" not in q["question_text"]
    assert len(re.findall(r"(?<!\\)\\\(",q["question_text"]))==len(re.findall(r"(?<!\\)\\\)",q["question_text"]))
    assert submit(student,q,{"p1":"-1","p2":"1+i"})["correct"]
    q=direct(student,7,"ex2",0)
    row=stored(q)
    assert "白點為焦點" in q["question_text"]
    assert "兩頂點相隔2格" in row["reference_solution"]
    media=row.get("figure_media") or q.get("figure_media")
    assert sha256(b64decode(media[0]["url"].split(",",1)[1])).hexdigest() in unit(7)["sources"]["ex2"]["figure_sha256"]
    assert submit(student,q,{"minor":"2sqrt(5)"})["correct"] is False
    assert submit(student,q,{"minor":"2sqrt(3)"})["correct"] is True
    for i,pos in ((4,12),(5,1),(6,1),(7,1)):
        q=chapter(student,i,pos); row=stored(q)
        assert row["reference_solution"].strip()
        if i==4:assert "90" in row["reference_solution"]
    q=direct(student,6,"basic8",1)
    row=stored(q); assert r"\theta" in row["reference_solution"]
    assert submit(student,q,{"p1x":"4cos(t)","p1y":"4+2sqrt(3)sin(t)"})["correct"]

def test_twenty_complex_power_variants_and_single_question_labels():
    from agent_domains_candidate.elective_a2_u04_complex_geometry import source_contracts as u4
    from agent_domains_candidate.elective_a2_u04_complex_geometry.checkers import parse_expression
    from agent_domains_candidate.elective_a2_u06_ellipse import source_contracts as u6
    from agent_domains_candidate.elective_a2_u06_ellipse.checkers import check_param_expression
    stems=set()
    for m in range(20):
        t,ps,*_=u4.draw("basic8",m);stems.add(t)
        n=10-m%5;k=6+2*(m//5)
        expected=[sp.expand_complex((-1+sp.sqrt(3)*sp.I)**n),sp.Rational(1,2)+sp.sqrt(3)*sp.I/2,sp.simplify((1+sp.sqrt(3)*sp.I)**(-k)+(1-sp.sqrt(3)*sp.I)**(-k))]
        for p,e in zip(ps,expected):
            assert sp.simplify(parse_expression(p["answer"])-e)==0,(m,p,e)
        assert all(len(x)<10 for x in re.findall(r"\d+",str(ps)))
        assert all(not p["label"].startswith("(1)") for p in u4.draw("basic10",m)[1])
        for p in u6.draw("basic8",m)[1]:
            assert r"\theta" in p["answer"]
            assert check_param_expression(p["answer"].replace(r"\theta","t"),p["answer"],p["key"])
    assert len(stems)==20
