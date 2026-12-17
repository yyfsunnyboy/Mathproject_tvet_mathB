
"""Three isolated instructional bridges, not approved or deployed."""
from random import Random

# Exact linked assessment, not a new official textbook row.
LINKS={
 "bridge_reverse_geometric_ratio_and_length":(12726,"gh_Series","2習題 基礎題5 [source_type=basic_exercise | dedupe=3154cc3f66f51242]","a25a45e5730eaf61cb6af64b417ef703a5dc38aa26f43aa755efe899848a1cea"),
 "bridge_invert_consecutive_cubes":(12742,"gh_CommonSeriesSummationFormulas","2習題 進階題10 [source_type=advanced_exercise | dedupe=e28069072b51d5d5]","cb36850e97cc932033875c41cfbf01c2c8b481f269715ef334aab98f30d8634c"),
}

def generate(operation,seed):
    rng=Random(seed)
    target,skill,label,digest=LINKS[operation]
    if target==12726:
        a,r,n=rng.randint(2,9),rng.randint(2,5),rng.randint(4,7)
        last=a*r**(n-1);total=sum(a*r**i for i in range(n))
        q=f"有一個等比數列，公比為大於 1 的正整數。已知首項 {a}、末項 {last}、各項總和 {total}。依序填寫 S−末項、公比、項數。"
        hint=["先算 S−末項。","把總和展開，觀察 r(S−末項)=S−首項，先求 r。","用 末項÷首項=r^(n−1) 求項數。"]
        labels=["S−末項","公比 r","項數 n"];a_vals=[total-last,r,n]
        givens=[a,last,total]
    elif target==12742:
        n=rng.randint(5,24); t=n*(n+1)//2; total=sum(i**3 for i in range(1,n+1))
        q=f"某隊每日完成的件數依序為 1³、2³、3³、…、n³，總計 {total} 件。依序填寫 1＋2＋…＋n，以及總日數 n。"
        hint=["利用 1³＋2³＋…＋n³=(1＋2＋…＋n)²，取正平方根。","再用 1＋2＋…＋n=n(n＋1)/2 找正整數 n。"]
        labels=["1＋2＋…＋n","總日數 n"];a_vals=[t,n];givens=[total]
    parts=[dict(key=f"part_{i}",label=n,prompt=n,answer_type="integer",checker="integer_checker",checker_key="integer_checker",expected_answer=str(z)) for i,(n,z) in enumerate(zip(labels,a_vals),1)]
    ans={x["key"]:x["expected_answer"] for x in parts}
    ac=dict(answer_type="multi_part",presentation_mode="multiple_inputs",checker="multi_part_answer_checker",checker_key="multi_part_answer_checker",answer_equivalence="multi_part_answer",parts=parts)
    return dict(skill_id=skill,problem_type_id=operation,question_text=q,question=q,answer=ans,correct_answer=ans,answer_contract=ac,answer_type="multi_part",presentation_mode="multiple_inputs",practice_scaffold=hint,givens=givens,source_pin=dict(linked_assessment=target,label=label,sha256=digest),display_answer="、".join(map(str,a_vals)))


def curriculum_projection(skill_id, component_id, seed=None):
    """Exact opt-in checked in facade before calling, never rotates without stage."""
    routes = {
        ("gh_Series","src_12718_reverse_ratio_length"):(
            "bridge_reverse_geometric_ratio_and_length","geometric_series_relation",12718
        ),
        ("gh_CommonSeriesSummationFormulas","src_12736_invert_cube_total"):(
            "bridge_invert_consecutive_cubes","power_sums",12736
        ),
    }
    op, operation, source = routes[(skill_id,component_id)]
    payload=generate(op,seed)
    payload.update(problem_type_id=operation,component_id=component_id,textbook_example_id=source,
                   fixed_domain_key="sequence.series_sums",domain_operation=operation,
                   source_kind="guided_bridge",reference_solution=payload["practice_scaffold"] +
                   ["依序答案：" + payload["display_answer"]])
    return payload
