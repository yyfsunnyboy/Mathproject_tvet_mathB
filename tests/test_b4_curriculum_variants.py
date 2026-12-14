"""B4 variable practice preserves each reviewed type, stage, answer format and original."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, permutations, product

import pytest

from core.b4_curriculum_variants import _GENERATORS, generate, is_variant
from core.b4_reference_grade_specs import load_reference_grade_specs
from core.b4_practice_policy import _original_specs
from _practice_served_question import stored_question
from test_b4_staged_practice import _grade, _session, staged_app


_upgrades = {row["mastery_id"] for row in load_reference_grade_specs().values()}
WRITTEN = [
    (skill,kind) for skill, stages in _original_specs().items()
    for stage in ("basic","advanced") for kind in stages.get(stage,{}) if kind not in _upgrades
]


def vals(q):
    a=q["answer"]
    return list(a.values()) if isinstance(a,dict) else [a]


def test_all_reviewed_original_basic_or_advanced_types_now_have_variants():
    assert {kind for _,kind in WRITTEN} == set(_GENERATORS) - _upgrades
    for skill,stages in _original_specs().items():
        for kind in stages.get("assessment",{}):
            assert not is_variant(skill,kind)


@pytest.mark.parametrize("skill,kind",WRITTEN)
def test_seed_sweep_and_formal_grade(staged_app,skill,kind):
    from models import SkillInfo, SkillCurriculum, db
    app,uid=staged_app
    # This one Skill was previously backed by active reviewed originals only.
    with app.app_context():
        if db.session.get(SkillInfo,skill) is None:
            db.session.add(SkillInfo(skill_id=skill,skill_en_name=skill,skill_ch_name=skill,
                category="fixture",description="fixture",gemini_prompt="fixture",is_active=True))
            db.session.add(SkillCurriculum(skill_id=skill,curriculum="vocational",grade=2,
                volume="數學B4",chapter="2 機率",section="2-3",display_order=99))
            db.session.commit()
    client=_session(app,uid)
    qs=[generate(skill,kind,seed) for seed in range(24)]
    assert len({(q["question_text"],str(q.get("table_data")),q.get("image_base64")) for q in qs})>=5
    assert len({str(q["answer"]) for q in qs})>=4
    assert all(q["choices"]==[] and q["problem_type_id"]==kind for q in qs)
    r=client.get("/get_next_question",query_string={"skill":skill,"problem_type":kind,"gen_seed":6})
    assert r.status_code==200,r.get_json()
    q=r.get_json()
    assert q["route_mode"]=="b4_curriculum_variant"
    assert "answer" not in q and "correct_answer" not in q
    expected=generate(skill,kind,6)["answer"]
    a=_grade(client,skill,q,expected)
    assert a.get("correct") is True,(kind,expected,a)
    r=client.get("/get_next_question",query_string={"skill":skill,"problem_type":kind,"gen_seed":13})
    q=r.get_json()
    assert r.status_code==200,q
    expected=generate(skill,kind,13)["answer"]
    if isinstance(expected,dict):
        wrong=dict(expected)
        # Keep a valid form but replace one (nonempty if set) value.
        for k,v in wrong.items():
            if v.startswith("{"):
                wrong[k]="{999}"
            elif v=="簡單隨機抽樣":
                wrong[k]="系統抽樣"
            elif "x" in v:
                continue
            else:
                wrong[k]="999"
            break
        assert wrong != expected
    else:
        wrong="999999"
    a=_grade(client,skill,q,wrong)
    assert a.get("correct") is False,(kind,wrong,a)


@pytest.mark.parametrize("seed", range(20))
def test_variants_against_finite_enumeration(seed):
    src=dict((t,s) for s,t in WRITTEN)

    def item(kind):
        q=generate(src[kind],kind,seed)
        return q["parameters"],vals(q)

    for t in ("repeated_assignment_at_least_one","repeated_assignment_capacity",
              "repeated_assignment_exactly_one","repeated_assignment_unrestricted_written"):
        (n,m),got=item(t)
        all_assignments=list(product(range(m),repeat=n))
        want={
            "repeated_assignment_at_least_one":[len(all_assignments),sum(0 in a for a in all_assignments)],
            "repeated_assignment_capacity":[sum(len(set(a))>1 for a in all_assignments)],
            "repeated_assignment_exactly_one":[sum(a.count(0)==1 for a in all_assignments)],
            "repeated_assignment_unrestricted_written":[len(all_assignments)],
        }[t]
        assert list(map(int,got))==want

    (digits,),got=item("permutation_leading_zero_written")
    assert int(got[0])==sum(x[0]!=0 for x in permutations(digits))

    (width,height,x,y,mode),got=item("non_distinct_grid_waypoint_written")
    paths=list(combinations(range(width+height),width))
    through=sum(sum(k<x+y for k in steps)==x for steps in paths)
    to_c=len(list(combinations(range(x+y),x)))
    assert list(map(int,got))==[[len(paths),through,len(paths)-through],[to_c,through],[len(paths),through]][mode]

    (r,w,b,x,y,z),got=item("classical_unordered_multidraw_written")
    balls="R"*r+"W"*w+"B"*b
    pairs=list(combinations(balls,2))
    picks=list(combinations(balls,x+y+z))
    assert list(map(F,got))==[F(sum(a==b for a,b in pairs),len(pairs)),
        F(sum((seq.count("R"),seq.count("W"),seq.count("B"))==(x,y,z) for seq in picks),len(picks))]

    (a,b,k),got=item("expectation_coins_without_replacement_written")
    totals=[sum(x) for x in combinations([10]*a+[5]*b,k)]
    assert F(got[0])==F(sum(totals),len(totals))

    (a,b,c,want),got=item("weighted_mean_reverse_target_written")
    reachable=[x for x in range(101) if F(3*a+3*b+2*c+2*x,10)>=want]
    assert int(got[0])==min(reachable)

    (values,),got=item("sample_variance_and_sd_written")
    from statistics import variance
    assert F(got[0])==variance(list(map(F,values)))

    from math import comb, perm
    (n,),got=item("permutation_solve_n_written")
    ratio=F(perm(n,4),perm(n,2))
    assert [i for i in range(4,20) if perm(i,4)==ratio*perm(i,2)] == [int(got[0])]

    (a,b,c,m,n),got=item("divisor_count_restricted_multiple_written")
    large,needed=2**a*3**b*5**c,3**m*5**n
    assert int(got[0])==sum(large%d==0 for d in range(needed,large+1,needed))

    (a,b,n),got=item("combination_both_groups_at_least_one")
    assert int(got[0])==sum(any(i<a for i in p) and any(i>=a for i in p)
                            for p in combinations(range(a+b),n))
    (couples,n),got=item("combination_no_couple")
    assert int(got[0])==sum(len({i//2 for i in p})==n for p in combinations(range(2*couples),n))

    (a,b,c,n,k),got=item("sampling_stratified_allocation_written")
    taken=list(map(int,got))
    assert sum(taken)==(a+b+c)*k and len({F(x,y*n) for x,y in zip(taken,(a,b,c))})==1
    (n,k),got=item("sampling_simple_random_probability_written")
    assert got[0]=="簡單隨機抽樣" and F(got[1])==F(comb(n-1,k-1),comb(n,k))

    (pay,fee,percent),got=item("expectation_insurance_net_written")
    assert F(got[0])==F(sum([fee-pay]*percent+[fee]*(100-percent)),100)
    (cost,spread,permille),got=item("expectation_supplier_net_written")
    assert F(got[0])==F(sum([-cost]*permille+[F(spread,2)]*(1000-permille)),1000)

    q=generate(src["mean_from_frequency_table_written"],"mean_from_frequency_table_written",seed)
    expanded=[]
    for interval,n in q["table_data"]["rows"]:
        left,_,_,_,right=interval.split()
        expanded += [F(int(left)+int(right),2)]*int(n)
    assert F(q["answer"])==sum(expanded)/len(expanded)

    (p,q,who),got=item("independent_union_intersection_exclusive_written")
    states={(i,j):(p if i else 1-p)*(q if j else 1-q) for i,j in product((False,True),repeat=2)}
    assert list(map(F,got))==[states[True,True],states[(True,False) if who=="甲" else (False,True)],
                               sum(v for k,v in states.items() if any(k))]
    (a,b,c,d),got=item("probability_inverse_union_written")
    dset=list(zip([1]*(a+c)+[0]*(b+d),[0]*a+[1]*(c+b)+[0]*d))
    assert list(map(F,got))==[F(sum(pred(i,j) for i,j in dset),len(dset))
                              for pred in (lambda i,j:i, lambda i,j:j, lambda i,j:not (i or j))]

    (n,cut),got=item("event_set_listing_written")
    u=range(1,n+1)
    groups=[u,[x for x in u if x%2==0],[x for x in u if x%2==1],
            range(cut+1,n+1),range(1,cut+1),[]]
    assert got==["{"+",".join(map(str,x))+"}" for x in groups]
    (u,a,b),got=item("sets_list_operation_results_written")
    groups=[[x for x in u if pred(x)] for pred in
            (lambda x:x in a and x in b,lambda x:not (x in a and x in b),
             lambda x:x not in a or x not in b,lambda x:x in b and x not in a)]
    assert got==["{"+",".join(map(str,x))+"}" for x in groups]
    (s,t,m,n,c,d),got=item("sets_inverse_intersection_parameters_written")
    assert [(a,b) for a,b in product(range(-6,15),repeat=2)
            if {1,s,m*a+c}&{2,t,n*b+d}=={s,t}] == [tuple(map(int,got))]

    (n,parity),got=item("binomial_parity_coefficient_sum_written")
    counts=Counter(sum(p) for p in product((0,1),repeat=n))
    assert list(map(int,got))==[sum(counts.values()),sum(v for k,v in counts.items() if k%2==parity)]
    (n,a,b,k),got=item("binomial_two_variable_full_expansion_written")
    import sympy as sp
    x,y=sp.symbols("x y")
    poly=sp.Poly((a*x+b*y)**n,x,y)
    assert sp.Poly(got[0].replace("^","**"),x,y)==poly
    assert int(got[1])==poly.coeff_monomial(x**(n-k)*y**k)



def test_seeded_textbook_assessment_variants_keep_original_exam_out_of_generator():
    from core.b4_curriculum_variants import _ASSESSMENT, is_assessment_variant

    seen=set()
    for skill,stages in _original_specs().items():
        for kind in stages.get("assessment",{}):
            if not is_assessment_variant(skill,kind):
                continue
            seen.add(kind)
            values=[]
            for seed in range(100):
                q=generate(skill,kind,seed)
                options=q["choices"]
                assert [x["label"] for x in options] == list("ABCD")
                assert len({F(x["value"]) for x in options})==4
                correct=next(F(x["value"]) for x in options if x["label"]==q["answer"])
                values.append(correct)
            assert len(set(values))>=4
    assert seen==_ASSESSMENT
    assert not is_assessment_variant("vh_數學B4_MultiplicationPrinciple","mult_principle_singles_doubles_choice")


def test_first_assessment_uses_variant_but_review_uses_exact_original(staged_app):
    import hashlib
    import json
    import sqlite3
    from core.b4_textbook_catalog import stage_reviewed_catalog
    from models import User, db

    app, _=staged_app
    skill="vh_數學B4_RepeatedPermutation"
    kind="repeated_unrestricted_assignment_choice"
    source="vocational_math_B4_1-3_self_assessment_014_014"
    original="甲、乙、丙、丁四人皆從三種套餐各選一份。\n(A) 7\n(B) 12\n(C) 64\n(D) 81"
    note={"question_anchor":{"anchor_id":source,"volume":"數學B4"},
          "b4_reviewed_choice":{"anchor_id":source,"skill_id":skill,
          "source_sha256":hashlib.sha256(original.encode()).hexdigest(),"mode":"single_choice",
          "source_choice_count":4,"correct_label":"D"}}
    with app.app_context():
        user=User(username="assess_variant_test",password_hash="unused",role="student",curriculum_code="vocational")
        db.session.add(user)
        db.session.commit()
        uid=user.id
        path=db.engine.url.database
    with sqlite3.connect(path) as conn:
        conn.execute("BEGIN")
        stage_reviewed_catalog(conn,version="curriculum-variant-test",rows=[{
            "skill_id":skill,"source_curriculum":"vocational","source_volume":"數學B4",
            "source_chapter":"1 排列組合","source_section":"1-3","source_description":"測試自我評量",
            "problem_text":original,"problem_type":"self_assessment","difficulty_level":1,"difficulty_h":0,
            "notes":json.dumps(note,ensure_ascii=False),
        }])
        conn.execute("UPDATE b4_textbook_catalog_versions SET active=1 WHERE version='curriculum-variant-test'")
    try:
        client=_session(app,uid)
        params={"skill":skill,"mode":"type_rotation","gen_seed":5}
        for item in ("repeated_permutation_digits","repeated_digit_parity_written"):
            initial=client.get("/get_next_question",query_string=params).get_json()
            assert initial["mastery_problem_type_id"]==item
            assert _grade(client,skill,initial,stored_question(initial)["correct_answer"])["correct"]
        res=client.get("/get_next_question",query_string=params)
        q=res.get_json()
        assert res.status_code==200,q
        assert q["mastery_problem_type_id"]==kind and q["route_mode"]=="b4_curriculum_variant"
        progress=_grade(client,skill,q,stored_question(q)["correct_answer"])
        assert progress["correct"] and progress["skill_complete"]
        assert progress["mastered_types"] == progress["total_types"] == 3
        review=client.get("/get_next_question",query_string={**params,"review_stage":"assessment"}).get_json()
        assert review["mastery_problem_type_id"]==kind and review["fixed_textbook_practice"]=="graded"
        assert "甲、乙、丙、丁" in review["question_text"]
    finally:
        with sqlite3.connect(path) as conn:
            conn.execute("UPDATE b4_textbook_catalog_versions SET active=0 WHERE version='curriculum-variant-test'")



@pytest.mark.parametrize("skill,kind",[
    ("vh_數學B4_AdditionPrinciple","add_principle_single_pick_assessment_choice"),
    ("vh_數學B4_PermutationOfNonDistinctObjects","non_distinct_digit_arrangement_assessment_choice"),
])
def test_old_fixed_generator_varies_only_in_first_assessment(staged_app,skill,kind):
    from models import User,db
    from core.b4_curriculum_variants import is_assessment_variant

    app, _=staged_app
    assert is_assessment_variant(skill,kind,include_existing=True)
    with app.app_context():
        user=User(username=f"variant_{kind}",password_hash="unused",role="student",curriculum_code="vocational")
        db.session.add(user)
        db.session.commit()
        uid=user.id
    client=_session(app,uid)
    path="/get_next_question"
    params={"skill":skill,"mode":"type_rotation","gen_seed":7}
    basic=client.get(path,query_string=params).get_json()
    assert basic["practice_stage"]=="basic"
    assert _grade(client,skill,basic,stored_question(basic)["correct_answer"])["correct"]
    q=client.get(path,query_string=params).get_json()
    assert q["mastery_problem_type_id"]==kind and q["route_mode"]=="b4_curriculum_variant"
    other=client.get(path,query_string={**params,"gen_seed":29}).get_json()
    assert other["question_text"] != q["question_text"]
    review=client.get(path,query_string={**params,"review_stage":"assessment"}).get_json()
    assert review["mastery_problem_type_id"]==kind and review["route_mode"]!="b4_curriculum_variant"
    assert review["question_text"] not in (q["question_text"],other["question_text"])


def test_b4_generated_event_listing_rejects_duplicates_in_formal_grading(staged_app):
    app, uid = staged_app
    client = _session(app, uid)
    skill = "vh_數學B4_SampleSpaceAndEvents"
    kind = "event_set_listing_written"
    result = client.get("/get_next_question", query_string={"skill": skill, "problem_type": kind, "gen_seed": 6})
    assert result.status_code == 200
    q = result.get_json()
    expected = generate(skill, kind, 6)["answer"]
    first = expected["part_2"].strip("{}").split(",")[0]
    wrong = {**expected, "part_2": expected["part_2"].replace(first, first + "," + first, 1)}
    assert _grade(client, skill, q, wrong)["correct"] is False
    assert _grade(client, skill, q, expected)["correct"] is True
