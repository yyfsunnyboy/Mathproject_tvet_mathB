"""Exact Math 2 U10 select-all tasks."""
import random

DOMAIN_KEY = "general_high.math2_trig_multi_select"
PROJECTIONS = "gh_math2_trig_altitude_projection_select"
IDENTITIES = "gh_math2_trig_complement_identity_select"
OPERATIONS = {2101225: PROJECTIONS, 2101231: IDENTITIES}


def _items(op, g):
    mask = g["truth"]
    if op == PROJECTIONS:
        true = [r"AD=b\sin C", r"AD=c\sin B", r"CD=b\cos C", r"BC=c\cos B+b\cos C"]
        false = [r"2AD=b\sin C", r"2AD=c\sin B", r"2CD=b\cos C", r"BC=c\cos B-b\cos C"]
    else:
        k, a, b, x = g["angles"]
        c = 90-a
        deg = r"^\circ"
        s = lambda n: rf"\sin {n}{deg}"
        co = lambda n: rf"\cos {n}{deg}"
        ta = lambda n: rf"\tan {n}{deg}"
        ss = lambda n: rf"\sin^2 {n}{deg}"
        cs = lambda n: rf"\cos^2 {n}{deg}"
        true = [ta(k)+co(k)+"="+s(k), ta(a)+r"=\frac{"+co(c)+"}{"+s(c)+"}",
                s(45)+"="+co(45), ss(b)+"=1-"+cs(b), ss(x)+"=1-"+ss(90-x)]
        false = [ta(k)+s(k)+"="+co(k), ta(a)+r"=\frac{"+s(c)+"}{"+co(c)+"}",
                 s(30)+"="+co(30), ss(b)+"=1+"+cs(b), ss(x)+"=1+"+ss(90-x)]
    return [r"\("+ (t if m else f)+r"\)" for m,t,f in zip(mask,true,false)]


def build_matrix(*, domain_operation, seed=None, **_):
    orig = seed in (None,0)
    rng = random.Random(f"multiselect:{domain_operation}:{seed}")
    n = 4 if domain_operation == PROJECTIONS else 5
    if orig:
        bits = [True]*n if n==4 else [True,False,True,True,True]
    else:
        selected = rng.sample(range(n),rng.randrange(1,n))
        bits = [j in selected for j in range(n)]
    g = {"truth":bits, "angles":[10,20,20,50] if orig else [rng.choice([i for i in range(10,81) if i!=45]) for _ in range(4)]}
    ans = [chr(65+j) for j, truth in enumerate(bits) if truth]
    return {"domain":DOMAIN_KEY,"domain_operation":domain_operation,"givens":g,"answer":ans,"validation_facts":{"required_all":True}}


def validate_matrix(matrix):
    try:
        op,g=matrix["domain_operation"],matrix["givens"]
        return matrix["domain"]==DOMAIN_KEY and op in OPERATIONS.values() and len(g["truth"])==(4 if op==PROJECTIONS else 5) and matrix["answer"]==[chr(65+j) for j,t in enumerate(g["truth"]) if t]
    except (KeyError,TypeError):
        return False


def adapt_matrix(matrix,*,domain_operation,**_):
    if not validate_matrix(matrix) or domain_operation!=matrix["domain_operation"]:
        raise ValueError("invalid_trig_multi_select")
    g=matrix["givens"]
    alt=domain_operation==PROJECTIONS
    question=(r"如圖，在銳角三角形 \(ABC\) 中，\(AD\perp BC\)，\(D\) 在線段 \(BC\) 內，\(AC=b\)、\(AB=c\)。" if alt else "")+"選出所有正確的選項。"
    choices=[{"key":chr(65+j),"label":chr(65+j),"value":chr(65+j),"text":text} for j,text in enumerate(_items(domain_operation,g))]
    answer=list(matrix["answer"])
    steps=([r"兩個直角三角形給出 \(AD=b\sin C=c\sin B\)、\(BD=c\cos B\)、\(CD=b\cos C\)，且 \(BC=BD+CD\)。"]
           if alt else [r"利用 \(\tan\alpha=\sin\alpha/\cos\alpha\)、銳角互餘關係及 \(\sin^2\alpha+\cos^2\alpha=1\) 逐項驗證。"])
    contract={"presentation_mode":"multi_choice","answer_type":"multi_choice","checker":"choice_label_checker",
              "checker_key":"choice_label_checker","equivalence_type":"choice_label","answer_shape":"multi_choice",
              "choices":choices,"semantic_answer":answer}
    return {"question":question,"question_text":question,"answer":answer,"correct_answer":answer,
            "display_answer":"、".join(answer),"explanation_steps":steps+["正確選項："+ "、".join(answer)],
            "choices":choices,"options":choices,"reuse_textbook_image":alt,
            "presentation_mode":"multi_choice","answer_type":"multi_choice","answer_contract":contract,
            "problem_type_id":domain_operation,"domain_operation":domain_operation,"fixed_domain_key":DOMAIN_KEY,
            "semantic_answer":answer,"visual_spec":{"kind":"none"},
            "math_core":{"givens":g,"target":answer,"validation_facts":matrix["validation_facts"]}}


def exact_choice_set_matches(submission, expected, choices):
    """Order-independent exact key comparison for reviewed select-all only."""
    import re
    valid = {o["key"] for o in choices}
    if isinstance(submission,str):
        cleaned = submission.strip().upper()
        if not re.fullmatch(r"[A-Z](?:[,\uFF0C\u3001\s]+[A-Z])*", cleaned):
            return False
        submitted = re.split(r"[,\uFF0C\u3001\s]+", cleaned)
    elif isinstance(submission,(list,tuple)):
        submitted = [str(key).strip().upper() for key in submission]
    else:
        return False
    return bool(submitted) and len(set(submitted))==len(submitted) and set(submitted)<=valid and set(submitted)==set(expected)
