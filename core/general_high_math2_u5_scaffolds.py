"""Structured U5 prerequisites, separate from the official worksheets."""
from math import comb,perm
from random import Random

COMB="gh_Combination"
BINO="gh_BinomialTheorem"
COMPONENTS={COMB:"src_12813_multiset_foundation",BINO:"src_12837_inverse_coefficient"}


def generate(skill,component,seed=None):
    if component!=COMPONENTS[skill]:
        raise ValueError("invalid_u5_scaffold")
    rng=Random(seed)
    if skill==COMB:
        u=rng.randrange(4,8)
        letters=rng.sample(list("ABCDEFGHJKLMNPQRSTUVWXYZ"),u)
        repeated=letters[0]
        word=letters+[repeated]
        rng.shuffle(word)
        stem=(f"先備練習：字母卡 {', '.join(word)} 中抽三張，由左到右排成一列。同字母的卡不區分。"
              f"分別求「三個字母都不同」、「用到兩張 {repeated}」的排法，最後求總數。")
        counts=(perm(u,3),3*(u-1))
        labels=["字母都不同","用到兩張同字母","總數"]
        vals=(*counts,sum(counts))
        steps=[f"相異類有 {counts[0]} 種。重複類先選第三個字母，再選其位置，共 {counts[1]} 種。"]
        op="select_with_members"
    else:
        n=rng.randrange(4,10); k=rng.randrange(2,n)
        a=rng.choice((-3,-2,-1,1,2,3))
        f,g=comb(n,k),comb(n,k-1)
        total=f+a*g
        stem=(f"先備練習： $(1+ax)(1+x)^{{{n}}}$ 的 $x^{{{k}}}$ 項係數為 ${total}$。"
              f"先求 $(1+x)^{{{n}}}$ 中 $x^{{{k}}}$ 與 $x^{{{k-1}}}$ 的係數，再反求 $a$。")
        labels=[f"x^{k} 係數",f"x^{k-1} 係數","a"]
        vals=(f,g,a)
        steps=[f"乘積的同次項來自 1×{f} 與 a×{g}；由 {f}+{g}a={total}，得 a={a}。"]
        op="general_term_coefficient"
    parts=[dict(key=f"part_{i}",label=label,answer_type="integer",checker_key="integer_checker",expected_answer=str(value))
           for i,(label,value) in enumerate(zip(labels,vals),1)]
    ans={p["key"]:p["expected_answer"] for p in parts}
    contract=dict(answer_type="multi_part",presentation_mode="multiple_inputs",checker="multi_part_answer_checker",
                  checker_key="multi_part_answer_checker",answer_equivalence="multi_part_answer",parts=parts)
    return dict(skill_id=skill,problem_type_id=op,component_id=component,question=stem,question_text=stem,
                answer=ans,correct_answer=ans,answer_contract=contract,answer_type="multi_part",
                presentation_mode="multiple_inputs",explanation_steps=steps,display_answer=" / ".join(ans.values()))
