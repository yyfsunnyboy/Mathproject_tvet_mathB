"""Exact official Unit 10 source and independent math/native assertions."""
from fractions import Fraction
from hashlib import sha256
import re

import pytest

from core.math3a_u10_candidate_binding import COVERAGE, SNAPSHOT, ReviewedBinding, grade_local

# Values transcribed via independent textbook solution/visual review. Keep the
# source subquestion grouping; the native field layout may split pairs.
EXPECTED={
    "ex1":[(2,1)], "ex2":["無解","x=t,y=3-2t"],
    "ex3":[(2,-1)], "ex4":[7], "ex5":[16], "ex6":[5,40],
    "ex7":[-2], "ex8":[(-1,2),"4/(k+1)","1/(k+1)"], "ex9":[-30], "ex10":[-66],
    "pr1":[(3,-4)], "pr2":["無解","x=t,y=(5t-12)/2"],
    "pr3":[(3,1)], "pr4":[5,3], "pr5":[(-2,22)], "pr6":["13/2",78],
    "pr7":[3,-2], "pr8":[(-2,5),"2/(k+2)","2/(k+2)"], "pr9":[-92], "pr10":[30],
    "tf1":["×"], "tf2":["○"], "tf3":["×"], "tf4":["○"], "tf5":["×"],
    "q1":[(-2,3),"無解","x=4-2t,y=t"], "q2":[(3,-2),(-9,5)], "q3":[5,30],
    "q4":[(-3,0),"1/k","-2"], "q5":["-3/2",2], "q6":[-119,-2],
    "q7":[16], "q8":[("9/2",3)], "q9":[12], "q10":[220,260],
}


@pytest.fixture(scope="module")
def source_binding():
    if not SNAPSHOT.exists():
        pytest.skip("exact independent Unit10 Stage1 scratch proof required")
    return ReviewedBinding(SNAPSHOT, expected_sha256=COVERAGE["snapshot_sha256"])


def test_exact_import_and_policy_no_manual_items(source_binding):
    pins=COVERAGE["sources"]
    assert len(pins)==35 and not COVERAGE["manual"]
    assert len(COVERAGE["worksheet"])==15
    assert [slot["source_order"] for slot in COVERAGE["worksheet"]]==list(range(21,36))
    assert all(not slot["records_skill_mastery"] for slot in COVERAGE["worksheet"])
    assert sum(pin["asset_count"] for pin in pins.values())==1
    for sid,pin in pins.items():
        source=source_binding.row(int(sid))
        assert pin["source_label"]==source["source_label"] and pin["skill"]==source["skill_id"]
        assert pin["stem_sha256"]==sha256(source["problem_text"].encode("utf8")).hexdigest()
        for figure in pin["figure_sha256"]:
            assert int(sid)==2101710 and sha256(source_binding.figure(int(sid),figure)).hexdigest()==figure


_MATRIX = re.compile(r"\\begin\s*\{array\}\s*\{cc\}\s*(.*?)\\end\s*\{array\}",re.S)
_SYSTEM = re.compile(r"\\begin\s*\{array\}\s*\{l\}\s*(.*?)\\end\s*\{array\}",re.S)


def _matrix_terms(visible):
    result=[]
    for matrix in _MATRIX.findall(visible):
        cells=[cell.strip() for row in re.split(r"\\\\",matrix) for cell in row.split("&")]
        assert len(cells)==4
        result.append(tuple(cells))
    return result


def _displayed_systems(visible):
    return [tuple(_equation_parts(row) for row in re.split(r"\\\\",system))
            for system in _SYSTEM.findall(visible)]


def _equation_parts(eq):
    eq=re.sub(r"\s+","",eq)
    left,right=eq.split("=")
    value=[0,0,int(right)]
    tokens=re.findall(r"[+-]?(?:[0-9]+[xy]?|[xy])",left)
    assert "".join(tokens)==left and all(tokens)
    for term in tokens:
        if term[-1] in "xy":
            coefficient=term[:-1]
            value[int(term[-1]=="y")]+=(-1 if coefficient=="-" else 1 if coefficient in ("","+") else int(coefficient))
        else:
            value[2]-=int(term)
    return tuple(value)


def _det(matrix):
    a,b,c,d=matrix
    return a*d-b*c


def _linear_entry_at(expr, values):
    expr=re.sub(r"\s+","",expr)
    tokens=re.findall(r"[+-]?(?:[0-9]+[abcd]?|[abcd])",expr)
    assert tokens and "".join(tokens)==expr
    result=0
    for token in tokens:
        if token[-1] in values:
            coefficient=token[:-1]
            result+=(-1 if coefficient=="-" else 1 if coefficient in ("","+") else int(coefficient))*values[token[-1]]
        else:
            result+=int(token)
    return result


def _five_statement_truth(key,visible):
    if key=="tf1":
        (a,b,h),(c,d,j)=_displayed_systems(visible)[0]
        numerator,denominator=_matrix_terms(visible)
        actual=Fraction(h*d-b*j,a*d-b*c)
        claim=Fraction(_det(tuple(map(int,numerator))),_det(tuple(map(int,denominator))))
        return actual==claim
    if key=="tf2":
        (a,b,h),(c,d,j)=_displayed_systems(visible)[0]
        assert a or b
        same_direction=a*d==b*c
        same_line=same_direction and a*j==h*c and b*j==h*d
        if "有無窮多組解" in visible:
            return same_line
        assert "無解" in visible
        return same_direction and not same_line
    if key=="tf3":
        lhs,rhs=_matrix_terms(visible)
        factor=int(re.search(r"=\s*(-?\d+)\s*(?:\\times|\\cdot)",visible)[1])
        return _det(tuple(map(int,lhs)))==factor*_det(tuple(map(int,rhs)))
    if key=="tf4":
        from itertools import product
        lhs,rhs=_matrix_terms(visible)
        # Entry expressions are affine linear in a..d, so determinants have
        # individual degree <=2. Three points per axis prove polynomial identity.
        for inputs in product((-1,0,1),repeat=4):
            env=dict(zip("abcd",inputs,strict=True))
            if _det([_linear_entry_at(cell,env) for cell in lhs])!=_det([_linear_entry_at(cell,env) for cell in rhs]):
                return False
        return True
    assert key=="tf5"
    matrix,=_matrix_terms(visible)
    computed=_det(tuple(map(int,matrix)))
    return computed>=0 or bool(re.search(r"\\left\|\s*\\left\|",visible))


@pytest.mark.parametrize("key",("tf1","tf2","tf3","tf4","tf5"))
def test_each_visible_true_false_variant_has_independent_oracle(source_binding,key):
    pin=next(p for p in COVERAGE["sources"].values() if p["builder_key"]==key)
    answers=set()
    for seed in range(40):
        q=source_binding.build_local(pin["local_key"],seed)
        truth=_five_statement_truth(key,q["question_text"])
        choice="○" if truth else "×"
        assert grade_local(q,choice)[0],(key,seed,q["question_text"])
        assert not grade_local(q,"×" if truth else "○")[0]
        answers.add(truth)
    assert answers=={True,False}


def _as_submission(q,values):
    items=iter(values)
    current=None
    remaining=[]
    typed={}
    for part in q["answer_contract"]["parts"]:
        checker=part["checker"]
        if not remaining:
            current=next(items)
            if checker=="family_x":
                remaining=current.split(",")
            elif isinstance(current,tuple) and checker in {"number","signed_number"}:
                remaining=list(current)
            else:
                remaining=[current]
        value=remaining.pop(0)
        if checker=="exclusion_set":
            value="，".join(f"k≠{entry}" for entry in value)
        elif isinstance(value,tuple):
            value="、".join(map(str,value))
        typed[part["key"]]=str(value)
    assert not remaining and next(items,None) is None
    return typed


@pytest.mark.parametrize("key",list(EXPECTED))
def test_original_answers_against_independent_textbook(source_binding,key):
    pin=next(p for p in COVERAGE["sources"].values() if p["builder_key"]==key)
    q=source_binding.build_local(pin["local_key"],0)
    typed=_as_submission(q,EXPECTED[key])
    assert grade_local(q,typed)[0],(key,typed,q["question_text"])
    assert q["reference_solution"][-1].startswith("參考答案：")
    assert not grade_local(q,{**typed,"unexpected":"not an answer"})[0]


@pytest.mark.parametrize(("sid","baseline","reverse","point"),[
    (2101697,{"p1":"無解","p2_x":"t","p2_y":"3-2t"},
     {"p1":"無解","p2_x":r"\frac{3-s}{2}","p2_y":"s"},
     {"p1":"無解","p2_x":"0","p2_y":"3"}),
    (2101699,{"p1":"無解","p2_x":"t","p2_y":r"\frac{5t-12}{2}"},
     {"p1":"無解","p2_x":r"\frac{12+2s}{5}","p2_y":"s"},
     {"p1":"無解","p2_x":"2","p2_y":"-1"}),
    (2101702,{"p1_x":"-2","p1_y":"3","p2":"無解","p3_x":"4-2t","p3_y":"t"},
     {"p1_x":"-2","p1_y":"3","p2":"無解","p3_x":"s","p3_y":r"\frac{4-s}{2}"},
     {"p1_x":"-2","p1_y":"3","p2":"無解","p3_x":"4","p3_y":"0"}),
])
def test_complete_line_not_one_point_or_restricted_start(source_binding,sid,baseline,reverse,point):
    q=source_binding.build_local(str(sid),0)
    assert grade_local(q,baseline)[0] and grade_local(q,reverse)[0]
    assert not grade_local(q,point)[0]
    found=next(k for k in reversed(baseline) if k.endswith("_y"))
    missing=dict(baseline)
    del missing[found]
    assert not grade_local(q,missing)[0]
    assert not grade_local(q,{**baseline,found:baseline[found]+",t>=0"})[0]


def test_parallel_coincident_and_signed_second_root(source_binding):
    q5=source_binding.build_local("2101703",0)
    assert grade_local(q5,{"parallel":r"-\frac{3}{2}","coincident":"2"})[0]
    assert not grade_local(q5,{"parallel":"2","coincident":"-3/2"})[0]
    s5=source_binding.build_local("2101711",0)
    assert grade_local(s5,{"k":"22、-2"})[0]
    assert not grade_local(s5,{"k":"22"})[0]
    assert not grade_local(s5,{"k":"22,-2,22"})[0]


def test_symbolic_domain_keeps_canceled_roots_and_rejects_extra_holes(source_binding):
    q4=source_binding.build_local("2101730",0)
    original={"range":r"k\notin\{-3,0\}","x":"1/k","y":"-2"}
    assert grade_local(q4,original)[0]
    assert grade_local(q4,{**original,"x":r"\frac{k+3}{k(k+3)}"})[0]
    assert grade_local(q4,{**original,"x":r"\frac{k^2+1}{k(k^2+1)}"})[0]
    assert not grade_local(q4,{**original,"x":r"\frac{k-1}{k(k-1)}"})[0]
    # Nested division may hide k=1 after simplifying: still undefined there.
    assert not grade_local(q4,{**original,"y":"-2+0/(1/(k-1))"})[0]
    assert not grade_local(q4,{**original,"range":r"k\notin\{-3,0\},k>0"})[0]
    assert not grade_local(q4,{**original,"range":"0"})[0]
    no_y,fields=grade_local(q4,{"range":"-3,0","x":"1/k"})
    assert not no_y and [row["reason"] for row in fields]==["correct","correct","missing_part"]
    assert all(set(row)=={"key","label","correct","reason"} for row in fields)


def test_approved_distinct_paths_are_not_compressed(source_binding):
    p={pin["builder_key"]:pin for pin in COVERAGE["sources"].values()}
    for a,b in (("ex1","pr1"),("ex3","pr3"),("ex9","pr9")):
        assert p[a]["operation"]!=p[b]["operation"]
    for a,b in (("ex2","pr2"),("ex6","pr6"),("ex8","pr8"),("ex10","pr10")):
        assert p[a]["operation"]==p[b]["operation"]
        group=COVERAGE["skills"][p[a]["skill"]][p[a]["stage"]][p[a]["operation"]]
        assert group["examples"]==[p[a]["id"],p[b]["id"]]
    assert len({row["operation"] for row in p.values()})==31


def test_real_stored_chapter_round_trip_keeps_private_rubric(source_binding,monkeypatch):
    from core import math3a_u10_candidate_runtime as runtime
    from core.practice_question_store import slim_payload_for_store
    from core.practice_student_payload import student_question_payload
    q=source_binding.build_local("2101702",0)
    q.update(chapter_assessment=True,source_kind="gencode_isolated_candidate")
    monkeypatch.setattr(runtime,"is_verified_question",lambda row:row.get("textbook_example_id")==2101702 and row.get("problem_type_id")==q["problem_type_id"])
    stored=slim_payload_for_store(q,skill_id=q["skill_id"],question_uid="unit10-exact-stored")
    # Actual normalized server state (not the generator payload used above).
    assert stored["auto_graded"] is True and stored["parameters"]["families"]["p3"]["equations"]
    valid={"p1_x":"-2","p1_y":"3","p2":"無解","p3_x":"t","p3_y":r"\frac{4-t}{2}"}
    assert grade_local(stored,valid)[0]
    assert not grade_local(stored,{**valid,"p3_y":"1"})[0]
    incomplete=dict(valid)
    incomplete.pop("p3_y")
    is_correct,status=grade_local(stored,incomplete)
    assert not is_correct
    assert [item for item in status if item["key"]=="p3_y"][0]["reason"]=="missing_part"
    public=student_question_payload(q,keyboard_source=q)
    assert all(key not in public for key in ("parameters","answer","correct_answer","display_answer","reference_solution"))
    assert "parameters" not in public.get("answer_contract",{})


def test_geometry_with_no_basic_goes_directly_to_advanced(monkeypatch):
    from core import math3a_u10_candidate_runtime as runtime
    from core.b1_practice_stages import pick_stage,practice_stages
    from core.practice_type_mastery import STATUS_MASTERED
    monkeypatch.setattr(runtime,"_verified_runtime",lambda:(None,COVERAGE,{}))
    skill="gh_GeometricMeaningOfLinearEquations"
    routes,_=runtime.staged(skill)
    states=[{"problem_type_id":op,"status":"unseen"} for op in routes]
    from flask import Flask
    app=Flask("u10-geometry-stage-test")
    with app.app_context():
        stages=practice_stages(skill,states)
    assert [stage["total"] for stage in stages]==[0,3,3]
    assert pick_stage(stages)["id"]=="advanced"
    assert pick_stage(stages,"assessment") is None
    for row in states:
        if routes[row["problem_type_id"]][0]=="advanced":
            row["status"]=STATUS_MASTERED
    with app.app_context():
        assert pick_stage(practice_stages(skill,states))["id"]=="assessment"
