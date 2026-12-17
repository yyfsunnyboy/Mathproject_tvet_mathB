"""Structured support exercises, not claimed as textbook originals."""
from random import Random

LOGIC="gh_LogicAndSets"
COUNTING="gh_CountingPrinciples"
COMPONENTS={LOGIC:"src_12745_symbolic_negation",COUNTING:"src_12753_overlap_bounds"}


def generate(skill,component,seed=None):
    if component!=COMPONENTS[skill]:
        raise ValueError("invalid_u3_scaffold")
    rng=Random(seed)
    parts=[]
    if skill==LOGIC:
        op="proposition_truth"
        # The two De Morgan directions are both mandatory within each version.
        left,right=rng.choice([("P","Q"),("A","B"),("R","S"),("U","V")])
        expressions=[]
        for i, connect in enumerate((r"\land",r"\lor"),1):
            truth=r"\lor" if connect==r"\land" else r"\land"
            items=[(truth,True,True),(connect,True,True),(truth,True,False),(truth,False,False)]
            rng.shuffle(items)
            labels=[]
            for j,(operator,p,q) in enumerate(items):
                name=chr(65+j)
                form=(r"\neg " if p else "")+left+" "+operator+" "+(r"\neg " if q else "")+right
                labels.append(dict(key=name,label=name,text="$"+form+"$",value=name))
                if (operator,p,q)==(truth,True,True): answer=name
            expressions.append(rf"({i}) $\neg({left} {connect} {right})$")
            parts.append(dict(key=f"part_{i}",label=f"({i})",choices=labels,input_type="select",answer_type="single_choice",
                             checker_key="choice_label_checker",equivalence_type="choice_label",expected_answer=answer))
        stem="\u5148\u5099\u7df4\u7fd2\uff1a\u5404\u9078\u4e00\u500b\u8207\u4e0b\u5217\u5f0f\u5b50\u7b49\u50f9\u7684\u5426\u5b9a\u547d\u984c\u3002\n"+"\n".join(expressions)
        hint=[r"$\land$" + "\u8207" + r"$\lor$" + "\u4e92\u63db\uff0c\u4e14\u5169\u500b\u5b50\u547d\u984c\u5404\u81ea\u5426\u5b9a\u3002"]
    else:
        op="two_set_counting"
        n=rng.randint(19,57); a=rng.randint((n+2)//3,2*n//3)
        remainder=n-a; mode=(seed or 0)%3
        b=rng.randint(5,remainder-1) if mode==0 else remainder if mode==1 else rng.randint(remainder+1,n-2)
        stem=f"\u5148\u5099\u7df4\u7fd2\uff1a\u5168\u73ed {n} \u4eba\uff0c\u53c3\u52a0\u7532\u6d3b\u52d5\u6709 {a} \u4eba\uff0c\u53c3\u52a0\u4e59\u6d3b\u52d5\u6709 {b} \u4eba\u3002\u5169\u6d3b\u52d5\u90fd\u53c3\u52a0\u7684\u4eba\u6578\u53ef\u8b8a\u3002\u5148\u6c42\u300c\u672a\u53c3\u52a0\u7532\u300d\u6700\u591a\u80fd\u5bb9\u7d0d\u5e7e\u500b\u53c3\u52a0\u4e59\u7684\u4eba\uff0c\u518d\u6c42\u4ea4\u96c6\u6700\u5c11\u8207\u6700\u591a\u4eba\u6578\u3002"
        hint=["\u628a\u4e59\u7684\u4eba\u5148\u653e\u5728\u7532\u4ee5\u5916\uff1b\u653e\u4e0d\u4e0b\u7684\u90e8\u5206\u5c31\u5f97\u9032\u5165\u4ea4\u96c6\u3002",
              "\u6700\u591a\u4ea4\u96c6\u662f\u5c07\u4eba\u6578\u8f03\u5c11\u7684\u4e00\u7d44\u5168\u90e8\u653e\u9032\u8f03\u5927\u7d44\u3002"]
        labels=["\u4e59\u53ef\u5728\u7532\u4ee5\u5916\u7684\u6700\u591a\u4eba\u6578","\u4ea4\u96c6\u6700\u5c11","\u4ea4\u96c6\u6700\u591a"]
        for i,(label,value) in enumerate(zip(labels,(min(b,remainder),max(0,a+b-n),min(a,b))),1):
            parts.append(dict(key=f"part_{i}",label=label,answer_type="integer",checker_key="integer_checker",expected_answer=str(value)))
    ans={p["key"]:p["expected_answer"] for p in parts}
    contract=dict(answer_type="multi_part",presentation_mode="multiple_inputs",checker="multi_part_answer_checker",
                  checker_key="multi_part_answer_checker",answer_equivalence="multi_part_answer",parts=parts)
    return dict(skill_id=skill,problem_type_id=op,component_id=component,question=stem,question_text=stem,
                answer=ans,correct_answer=ans,answer_contract=contract,answer_type="multi_part",
                presentation_mode="multiple_inputs",explanation_steps=hint,display_answer=" / ".join(ans.values()))
