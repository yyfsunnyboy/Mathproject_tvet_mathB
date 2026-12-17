"""Dragon Teng general-high Math 2 trig: exact acute-ratio pilot operations."""
import random
from decimal import Decimal, ROUND_HALF_UP
from typing import Any

import sympy as sp

DOMAIN_KEY = "general_high.math2_trigonometry"
SPECIAL_TABLE = "gh_math2_special_angle_table_and_decimal"
FROM_SIDES = "gh_math2_acute_ratios_from_triangle_sides"
FROM_COS = "gh_math2_acute_ratios_from_cosine"
FROM_SIN = "gh_math2_acute_ratios_from_sine"
VALUES = [(2,3), (3,4), (4,5), (5,8), (2,5), (5,13), (7,11), (8,17), (7,25),
          (3,5), (6,7), (7,10), (9,14), (12,13), (21,29), (24,25)]

def build_acute_ratio_matrix(*, domain_operation, seed=None, **_):
    if domain_operation in _APP_OPS:
        return _application_problem(domain_operation,seed)
    if domain_operation in _TRUE_OPS:
        return _build_truth(domain_operation,seed)
    if domain_operation in _OTHER_OPS:
        return _build_other(domain_operation,seed)
    if domain_operation in _IDENTITY_OPS:
        return _build_identity(domain_operation,seed)
    if domain_operation==SPECIAL_TABLE:
        angle=random.Random(f"special-table:{seed}").choice([a for a in range(13,79) if a not in (30,45,60)])
        d=Decimal(str(sp.cos(angle*sp.pi/180).evalf(24))).quantize(Decimal("0.1"),rounding=ROUND_HALF_UP)
        funcs={"sin":sp.sin,"cos":sp.cos,"tan":sp.tan}
        answer={f"{f}_{a}":sp.sstr(sp.radsimp(func(a*sp.pi/180))) for f,func in funcs.items() for a in (30,45,60)}
        answer["approx"]=str(d)
        return {"domain":DOMAIN_KEY,"domain_operation":domain_operation,"givens":{"table_angles":[30,45,60],"approx_angle":angle},"answer":answer,
                "validation_facts":{"domain_operation":domain_operation,"decimal_places":1}}
    if domain_operation not in (FROM_COS, FROM_SIN, FROM_SIDES):
        raise ValueError("unsupported_general_high_acute_ratio_operation")
    i,j=random.Random(f"{domain_operation}:{0 if seed is None else int(seed)}").choice(VALUES)
    if domain_operation==FROM_SIDES:
        a,b,c=random.Random(f"sides:{seed}").choice([(3,4,5),(5,12,13),(7,24,25),(8,15,17),(9,40,41),(12,35,37),(20,21,29),(11,60,61),(28,45,53),(13,84,85)])
        if random.Random(f"orientation:{seed}").randrange(2):
            a,b=b,a
        ans={k:sp.sstr(v) for k,v in {"sin":sp.Rational(a,c),"cos":sp.Rational(b,c),"tan":sp.Rational(a,b)}.items()}
        return {"domain":DOMAIN_KEY,"domain_operation":domain_operation,
                "givens":{"sides":{"a":a,"b":b,"c":c},"targets":["sin","cos","tan"]},
                "answer":ans,"validation_facts":{"domain_operation":domain_operation,"angle":"C=90"}}

    v=sp.Rational(i,j)
    rest=sp.sqrt(1-v*v)
    known="cos" if domain_operation==FROM_COS else "sin"
    s,c=(rest,v) if known=="cos" else (v,rest)
    targets=("sin","tan") if known=="cos" else ("cos","tan")
    math={"sin":s,"cos":c,"tan":sp.radsimp(s/c)}
    ans={k:sp.sstr(math[k]) for k in targets}
    return {"domain":DOMAIN_KEY,"domain_operation":domain_operation,
            "givens":{"known":known,"ratio":[i,j],"targets":list(targets)},
            "answer":ans,"validation_facts":{"domain_operation":domain_operation,"angle":"acute"}}

def validate_acute_ratio_matrix(matrix: Any) -> bool:
    try:
        g=matrix["givens"]; out=matrix["answer"]
        op=matrix["domain_operation"]
        if op in _APP_OPS:
            return _validate_application(matrix)
        if op in _TRUE_OPS:
            return _validate_truth(matrix)
        if op in _OTHER_OPS:
            return _validate_other(matrix)
        if op in _IDENTITY_OPS:
            return _validate_identity(matrix)
        if op==SPECIAL_TABLE:
            if g["table_angles"]!=[30,45,60] or not 0<g["approx_angle"]<90 or len(out)!=10:
                return False
            a=g["approx_angle"]
            want=Decimal(str(sp.cos(a*sp.pi/180).evalf(24))).quantize(Decimal("0.1"),rounding=ROUND_HALF_UP)
            if out["approx"]!=str(want): return False
            for deg in (30,45,60):
                sin,cos,tan=[sp.sympify(out[f"{f}_{deg}"]) for f in ("sin","cos","tan")]
                if not (sin.is_positive and cos.is_positive and sp.simplify(sin*sin+cos*cos-1)==0
                        and sp.simplify(tan*cos-sin)==0 and sp.simplify(sin*sin-sp.Rational({30:1,45:2,60:3}[deg],4))==0):
                    return False
            return True
        if op==FROM_SIDES:
            a,b,c=(g["sides"][k] for k in ("a","b","c"))
            return bool(a>0 and b>0 and c>0 and a*a+b*b==c*c and set(out)=={"sin","cos","tan"}
                        and c*sp.Rational(out["sin"])==a and c*sp.Rational(out["cos"])==b and b*sp.Rational(out["tan"])==a)
        target=("sin","tan") if op==FROM_COS else ("cos","tan") if op==FROM_SIN else ()
        if tuple(g["targets"])!=target or set(out)!=set(target) or not target:
            return False
        i,j=g["ratio"]
        if not 0<i<j: return False
        v=sp.Rational(i,j)
        # These values come from the deterministic domain, never from a learner.
        s,c=(sp.sympify(out["sin"]),v) if op==FROM_COS else (v,sp.sympify(out["cos"]))
        t=sp.sympify(out["tan"])
        return bool(s.is_positive and c.is_positive and t.is_positive and
                    sp.simplify(s*s+c*c-1)==0 and sp.simplify(c*t-s)==0)
    except (KeyError,TypeError,ValueError,sp.SympifyError):
        return False

def adapt_acute_ratio_matrix(matrix,*,domain_operation,**_):
    if domain_operation!=matrix["domain_operation"] or not validate_acute_ratio_matrix(matrix):
        raise ValueError("invalid_general_high_acute_ratio_matrix")
    if domain_operation in _APP_OPS:
        return _adapt_application(matrix)
    if domain_operation in _TRUE_OPS:
        return _adapt_truth(matrix)
    if domain_operation in _OTHER_OPS:
        return _adapt_other(matrix)
    if domain_operation in _IDENTITY_OPS:
        return _adapt_identity(matrix)
    g=matrix["givens"]
    if domain_operation==SPECIAL_TABLE:
        a=g["approx_angle"]
        ans=matrix["answer"]
        stem=("\u00281\u0029 \u5b8c\u6210\u4e0b\u8868\uff1a\n"
              r"\[\begin{array}{c|ccc}\theta&30^\circ&45^\circ&60^\circ\\\hline"
              r"\sin\theta&\square&\square&\square\\\cos\theta&\square&\square&\square\\"
              r"\tan\theta&\square&\square&\square\end{array}\]"
              "\n(2) \u6c42 "+rf"\(\cos {a}^\circ\)"+" \u7684\u503c\uff08\u56db\u6368\u4e94\u5165\u5230\u5c0f\u6578\u9ede\u5f8c\u7b2c 1 \u4f4d\uff09\u3002")
        parts=[]
        for k,v in ans.items():
            if k=="approx":
                label=rf"\(\cos {a}^\circ\)"
                checker,eq,kind="decimal_tolerance_checker","decimal_tolerance","decimal"
            else:
                func,deg=k.split("_")
                label=r"\(\\"[:-1]+func+" "+deg+r"^\circ\)"
                checker,eq,kind="expression_checker","algebraic_equivalent","expression"
            part={"key":k,"label":label,"checker":checker,"checker_key":checker,
                  "equivalence_type":eq,"answer_type":kind,"expected_answer":v}
            if k=="approx":part.update({"tolerance":0.00001,"decimal_places":1})
            parts.append(part)
        contract={"presentation_mode":"multiple_inputs","answer_type":"multi_part","checker":"multi_part_answer_checker",
                  "checker_key":"multi_part_answer_checker","equivalence_type":"multi_part_answer","answer_shape":"multi_part","parts":parts,"semantic_answer":ans}
        display="; ".join(f"{p['label']} = {p['expected_answer']}" for p in parts)
        return {"question_text":stem,"question":stem,"answer":ans,"correct_answer":ans,"display_answer":display,
                "answer_type":"multi_part","presentation_mode":"multiple_inputs","answer_contract":contract,"semantic_answer":ans,
                "problem_type_id":domain_operation,"domain_operation":domain_operation,"fixed_domain_key":DOMAIN_KEY,
                "explanation_steps":["\u524d\u4e5d\u683c\u53ef\u7528 30-60-90 \u8207 45-45-90 \u7684\u5c0d\u908a\u3001\u9130\u908a\u3001\u659c\u908a\u6bd4\u6c42\u503c\u3002",
                "\u8a08\u7b97\u6a5f\u7528\u89d2\u5ea6\u6a21\u5f0f\uff0c\u56db\u6368\u4e94\u5165\u81f3\u5c0f\u6578\u9ede\u5f8c\u7b2c 1 \u4f4d\u3002",display],
                "choices":[],"options":[],"visual_spec":{"kind":"none"},
                "math_core":{"givens":g,"target":ans,"validation_facts":matrix["validation_facts"]}}
    angle="A" if domain_operation==FROM_SIDES else r"\theta"
    f=lambda key: "\\"+key+" "+angle
    math=lambda x:r"\("+x+r"\)"
    diagram=None
    if domain_operation==FROM_SIDES:
        a,b,c=(g["sides"][k] for k in ("a","b","c"))
        stem="\u5728\u76f4\u89d2\u4e09\u89d2\u5f62 "+math("ABC")+" \u4e2d\uff0c"+math(r"\angle C=90^\circ")+"\uff0c"+math(f"BC={a}, AC={b}, AB={c}")+"\u3002\n\u6c42 "+math(r"\sin A,\cos A,\tan A")+"\u3002"
        diagram={"version":1,"type":"triangle","vertices":["A","B","C"],
                 "parameters":{"angles_deg":{"C":90},"sides":{"a":a,"b":b,"c":c}},
                 "side_vertices":{"a":["B","C"],"b":["C","A"],"c":["A","B"]},
                 "show":{"angles":["C"],"sides":["a","b","c"],"unknown_sides":[]}}
        step="\u4ee5 A \u70ba\u53c3\u8003\u89d2\uff0c\u5c0d\u908a\u662f BC\uff0c\u9130\u908a\u662f AC\uff0c\u659c\u908a\u662f AB\u3002"
    else:
        known=g["known"]; i,j=g["ratio"]; t1,t2=g["targets"]
        stem=("\u5df2\u77e5 "+math(r"\theta")+" \u70ba\u92b3\u89d2\uff0c\u4e14 "+math(f(known)+r"=\frac{"+str(i)+"}{"+str(j)+"}")+
              "\u3002\n\u6c42 "+math(f(t1))+" \u8207 "+math(f(t2))+" \u7684\u503c\u3002")
        step="\u7531 "+math(r"\sin^2\theta+\cos^2\theta=1")+" \u6c42\u53e6\u4e00\u500b\u4e09\u89d2\u6bd4\u3002\u92b3\u89d2\u53d6\u6b63\u6839\u3002"
    ans=matrix["answer"]
    display="，".join(math(f(k)+"="+sp.latex(sp.sympify(v))) for k,v in ans.items())
    parts=[{"key":k,"label":math(f(k)),"checker":"expression_checker","checker_key":"expression_checker",
            "answer_type":"expression","equivalence_type":"algebraic_equivalent","expected_answer":ans[k]} for k in g["targets"]]
    contract={"presentation_mode":"multiple_inputs","answer_type":"multi_part","checker":"multi_part_answer_checker",
              "checker_key":"multi_part_answer_checker","equivalence_type":"multi_part_answer",
              "answer_shape":"multi_part","parts":parts,"semantic_answer":ans}
    return {"question_text":stem,"question":stem,"answer":ans,"correct_answer":ans,"display_answer":display,
            "answer_type":"multi_part","presentation_mode":"multiple_inputs","answer_contract":contract,"semantic_answer":ans,
            "problem_type_id":domain_operation,"domain_operation":domain_operation,"fixed_domain_key":DOMAIN_KEY,
            "explanation_steps":[step,display+"\u3002"],"diagram_spec":diagram,
            "choices":[],"options":[],"visual_spec":{"kind":"none"},
            "math_core":{"givens":g,"target":ans,"validation_facts":matrix["validation_facts"]}}

# Separate operations even where the formulas share elementary identities.
IDENTITY_PAIR = "gh_math2_acute_cofunction_and_reciprocal_identities"
SUM_GIVEN = "gh_math2_acute_sum_to_product_and_cube_sum"
DIFF_GIVEN = "gh_math2_acute_difference_to_product_sum_and_cube_difference"
RECIP_FROM_SUM = "gh_math2_acute_sum_to_reciprocal_ratios"
_IDENTITY_OPS = {IDENTITY_PAIR,SUM_GIVEN,DIFF_GIVEN,RECIP_FROM_SUM}

def _build_identity(operation,seed):
    rng=random.Random(f"{operation}:{seed}")
    if operation==IDENTITY_PAIR:
        a,b=rng.sample([18,24,32,34,41,49,52,58,64,65,71,76],2)
        p,q=rng.randint(1,7),rng.randint(1,7)
        g={"angles":[a,b],"multipliers":[p,q]}
        ans={"complement_square_sum":sp.Integer(p),"tangent_secant_difference":sp.Integer(-q)}
    else:
        n,d=rng.choice([(7,6),(6,5),(5,4),(4,3),(7,5),(9,7),(11,8),(13,10),(15,11)] if operation!=DIFF_GIVEN else
                       [(1,2),(1,3),(1,4),(2,3),(2,5),(3,5),(3,7),(4,7),(5,8),(5,9),(6,7),(7,9)])
        v=sp.Rational(n,d);g={"value":[n,d],"relation":"difference" if operation==DIFF_GIVEN else "sum"}
        if operation==DIFF_GIVEN:
            p=(1-v*v)/2
            ans={"product":p,"sum":sp.sqrt(1+2*p),"cube_difference":v*(1+p)}
        else:
            p=(v*v-1)/2
            ans={"product":p,"cube_sum":v*(1-p)} if operation==SUM_GIVEN else {"reciprocal_ratio_sum":1/p}
    return {"domain":DOMAIN_KEY,"domain_operation":operation,"givens":g,
            "answer":{k:sp.sstr(v) for k,v in ans.items()},"validation_facts":{"domain_operation":operation,"angle":"acute"}}

def _validate_identity(matrix):
    g=matrix["givens"]; ans={k:sp.sympify(v) for k,v in matrix["answer"].items()}
    if matrix["domain_operation"]==IDENTITY_PAIR:
        a,b=g["angles"];p,q=g["multipliers"]
        x=sp.pi*sp.Rational(a,180);y=sp.pi*sp.Rational(b,180)
        oracle={"complement_square_sum":p*(sp.cos(x)**2+sp.cos(sp.pi/2-x)**2),
                "tangent_secant_difference":q*(sp.tan(y)**2-1/sp.cos(y)**2)}
        return set(ans)==set(oracle) and all(abs(sp.N(ans[k]-v,25))<sp.Rational(1,10**18) for k,v in oracle.items())
    n,d=g["value"];v=sp.Rational(n,d)
    other=sp.sqrt(2-v*v)
    sig,cos=(v+other,other-v) if g["relation"]=="difference" else (v+other,v-other)
    sig,cos=sig/2,cos/2
    if not (sig.is_positive and cos.is_positive and sp.simplify(sig**2+cos**2-1)==0):return False
    op=matrix["domain_operation"]
    if op==SUM_GIVEN:
        oracle={"product":sig*cos,"cube_sum":sig**3+cos**3}
    elif op==DIFF_GIVEN:
        oracle={"product":sig*cos,"sum":sig+cos,"cube_difference":sig**3-cos**3}
    else:
        oracle={"reciprocal_ratio_sum":sig/cos+cos/sig}
    return set(ans)==set(oracle) and all(sp.simplify(ans[k]-v)==0 for k,v in oracle.items())

def _adapt_identity(matrix):
    g=matrix["givens"];ans=matrix["answer"]; op=matrix["domain_operation"]
    M=lambda text:r"\("+text+r"\)"
    labels={"product":r"\sin\theta\cos\theta","sum":r"\sin\theta+\cos\theta",
            "cube_sum":r"\sin^3\theta+\cos^3\theta","cube_difference":r"\sin^3\theta-\cos^3\theta"}
    if op==IDENTITY_PAIR:
        a,b=g["angles"];p,q=g["multipliers"]
        items=[rf"{p}\left(\cos^2 {a}^\circ+\cos^2 {90-a}^\circ\right)",
               rf"{q}\left(\tan^2 {b}^\circ-\frac{{1}}{{\cos^2 {b}^\circ}}\right)"]
        stem="\u6c42\u4e0b\u5217\u5404\u5f0f\u7684\u503c\u3002\n"+"\n".join(f"({i}) "+M(x) for i,x in enumerate(items,1))
        label_list=["(1)","(2)"]
        explanation=[M(r"\cos(90^\circ-x)=\sin x")+"\uff0c\u5e73\u65b9\u548c\u70ba 1\u3002",
                     "\u7528 "+M(r"\tan^2 x=\dfrac{\sin^2 x}{\cos^2 x}")+" \u901a\u5206\u5f8c\uff0c\u62ec\u865f\u5167\u70ba -1\u3002"]
    else:
        n,d=g["value"];sign="-" if g["relation"]=="difference" else "+"
        stem="\u5df2\u77e5 "+M(r"\theta")+" \u70ba\u92b3\u89d2\uff0c\u4e14 "+M(r"\sin\theta"+sign+r"\cos\theta=\dfrac{"+str(n)+"}{"+str(d)+"}")+"\u3002"
        if op==RECIP_FROM_SUM:
            stem+="\n\u6c42 "+M(r"\dfrac{\sin\theta}{\cos\theta}+\dfrac{\cos\theta}{\sin\theta}")+" \u7684\u503c\u3002"
            label_list=["\u7b54\u6848"]
            explanation=["\u5c07\u5df2\u77e5\u7684\u548c\u5e73\u65b9\uff0c\u5148\u6c42 "+M(labels["product"])+" \u3002",
                         "\u5c07\u5169\u500b\u6bd4\u901a\u5206\uff0c\u5206\u5b50\u70ba "+M(r"\sin^2\theta+\cos^2\theta=1")+" \u3002"]
        else:
            stem+="\n\u6c42\u4e0b\u5217\u5404\u5f0f\u7684\u503c\u3002\n"+"\n".join(f"({i}) "+M(labels[k]) for i,k in enumerate(ans,1))
            label_list=[M(labels[k]) for k in ans]
            explanation=["\u5148\u5c07\u5df2\u77e5\u5f0f\u5e73\u65b9\uff0c\u7528 "+M(r"\sin^2\theta+\cos^2\theta=1")+" \u627e\u51fa\u4e58\u7a4d\u3002",
                         "\u518d\u4f9d\u6240\u6c42\u5f0f\u4f7f\u7528\u7acb\u65b9\u548c\u6216\u7acb\u65b9\u5dee\u7684\u56e0\u5f0f\u5206\u89e3\u3002"]
    display="\uff0c".join(f"{lab}: "+M(sp.latex(sp.sympify(v))) for lab,v in zip(label_list,ans.values()))
    if op==RECIP_FROM_SUM:
        value=next(iter(ans.values())); checker="rational_checker"
        return {"question":stem,"question_text":stem,"answer":value,"correct_answer":value,"display_answer":display,
               "answer_type":"rational","presentation_mode":"short_answer",
               "answer_contract":{"answer_type":"rational","presentation_mode":"short_answer","checker":checker,"checker_key":checker,"equivalence_type":"rational_equivalent"},
               "explanation_steps":explanation+[display],"choices":[],"options":[],"visual_spec":{"kind":"none"},
               "fixed_domain_key":DOMAIN_KEY,"domain_operation":op,"problem_type_id":op,"semantic_answer":ans,
               "math_core":{"givens":g,"target":ans,"validation_facts":matrix["validation_facts"]}}
    parts=[{"key":k,"label":lab,"checker":"expression_checker","checker_key":"expression_checker",
            "answer_type":"expression","equivalence_type":"algebraic_equivalent","expected_answer":ans[k]} for k,lab in zip(ans,label_list)]
    return {"question":stem,"question_text":stem,"answer":ans,"correct_answer":ans,"display_answer":display,
            "answer_type":"multi_part","presentation_mode":"multiple_inputs",
            "answer_contract":{"answer_type":"multi_part","presentation_mode":"multiple_inputs","checker":"multi_part_answer_checker",
            "checker_key":"multi_part_answer_checker","equivalence_type":"multi_part_answer","answer_shape":"multi_part","parts":parts},
            "explanation_steps":explanation+[display],"choices":[],"options":[],"visual_spec":{"kind":"none"},
            "fixed_domain_key":DOMAIN_KEY,"domain_operation":op,"problem_type_id":op,"semantic_answer":ans,
            "math_core":{"givens":g,"target":ans,"validation_facts":matrix["validation_facts"]}}

SYMBOLIC_RATIO = "gh_math2_symbolic_acute_sine_to_cosine_tangent"
SPECIAL_MIXED = "gh_math2_special_angles_product_and_square_sum"
_OTHER_OPS={SYMBOLIC_RATIO,SPECIAL_MIXED}

def _build_other(op,seed):
    rng=random.Random(f"{op}:{seed}")
    if op==SYMBOLIC_RATIO:
        d=rng.randint(2,19);k=sp.Symbol("k")
        ans={"cos":sp.sqrt(d*d-k*k)/d,"tan":k/sp.sqrt(d*d-k*k)}
        g={"divisor":d,"symbol":"k"}
    else:
        a,b=[rng.sample([30,45,60],3) for _ in range(2)]
        F=(sp.sin,sp.cos,sp.tan);G=(sp.tan,sp.sin,sp.cos)
        ans={"exact_product":sp.prod(f(sp.pi*x/180) for f,x in zip(F,a)),
             "exact_square_sum":sum((f(sp.pi*x/180)**2 for f,x in zip(G,b)),sp.S.Zero)}
        g={"product_angles":a,"sum_angles":b}
    return {"domain":DOMAIN_KEY,"domain_operation":op,"givens":g,"answer":{k:sp.sstr(sp.radsimp(v)) for k,v in ans.items()},
            "validation_facts":{"domain_operation":op,"angles_in_degrees":True}}

def _validate_other(matrix):
    ans={k:sp.sympify(v) for k,v in matrix["answer"].items()};g=matrix["givens"]
    if matrix["domain_operation"]==SYMBOLIC_RATIO:
        d=sp.Integer(g["divisor"]);k=sp.Symbol("k"); c,t=ans["cos"],ans["tan"]
        return bool(0<d and set(ans)=={"cos","tan"} and sp.simplify(c*c+(k/d)**2-1)==0
                    and sp.simplify(c*t-k/d)==0 and all(c.subs(k,x).is_positive and t.subs(k,x).is_positive for x in (d/3,2*d/3)))
    s2={30:sp.Rational(1,4),45:sp.Rational(1,2),60:sp.Rational(3,4)}
    def lookup(x,f):
        v=s2[x]
        return sp.sqrt(v) if f=="sin" else sp.sqrt(1-v) if f=="cos" else sp.sqrt(v/(1-v))
    a,b=g["product_angles"],g["sum_angles"]
    expect={"exact_product":sp.prod(lookup(x,f) for x,f in zip(a,["sin","cos","tan"])),
            "exact_square_sum":sum(lookup(x,f)**2 for x,f in zip(b,["tan","sin","cos"]))}
    return set(ans)==set(expect) and all(sp.simplify(ans[k]-v)==0 for k,v in expect.items())

def _adapt_other(matrix):
    ans=matrix["answer"];g=matrix["givens"];op=matrix["domain_operation"]
    M=lambda s:r"\("+s+r"\)"
    if op==SYMBOLIC_RATIO:
        d=g["divisor"]
        stem="\u8a2d "+M(r"\theta")+" \u70ba\u92b3\u89d2\uff0c\u4e14 "+M(r"\sin\theta=\frac{k}{"+str(d)+"}")+"\u3002\n\u7528 "+M("k")+" \u8868\u793a "+M(r"\cos\theta")+" \u8207 "+M(r"\tan\theta")+"\u3002"
        labels=[M(r"\cos\theta"),M(r"\tan\theta")]
        explain="\u5148\u7531 "+M(r"0<k<"+str(d))+" \u8207\u92b3\u89d2\u689d\u4ef6\u53d6\u6b63\u6839\uff0c\u518d\u7528\u6b63\u5f26\u9664\u4ee5\u9918\u5f26\u3002"
    else:
        p="".join(rf"\{f}{x}^\circ" for f,x in zip(["sin","cos","tan"],g["product_angles"]))
        q="+".join(rf"\{f}^2 {x}^\circ" for f,x in zip(["tan","sin","cos"],g["sum_angles"]))
        stem="\u6c42\u4e0b\u5217\u5404\u5f0f\u7684\u503c\u3002\n(1) "+M(p)+"\n(2) "+M(q)
        labels=["(1)","(2)"]
        explain="\u5e36\u5165\u5404\u7279\u6b8a\u89d2\u7684\u7cbe\u78ba\u4e09\u89d2\u6bd4\uff0c\u7b2c (2) \u984c\u5148\u5e73\u65b9\u518d\u76f8\u52a0\u3002"
    parts=[{"key":k,"label":lab,"checker":"expression_checker","checker_key":"expression_checker",
            "answer_type":"expression","equivalence_type":"algebraic_equivalent","expected_answer":ans[k]} for k,lab in zip(ans,labels)]
    disp="; ".join(lab+" = "+M(sp.latex(sp.sympify(value))) for lab,value in zip(labels,ans.values()))
    return {"question":stem,"question_text":stem,"answer":ans,"correct_answer":ans,"display_answer":disp,
            "answer_type":"multi_part","presentation_mode":"multiple_inputs",
            "answer_contract":{"answer_type":"multi_part","presentation_mode":"multiple_inputs","checker":"multi_part_answer_checker",
            "checker_key":"multi_part_answer_checker","equivalence_type":"multi_part_answer","answer_shape":"multi_part","parts":parts},
            "explanation_steps":[explain,disp],"choices":[],"options":[],"visual_spec":{"kind":"none"},
            "fixed_domain_key":DOMAIN_KEY,"domain_operation":op,"problem_type_id":op,"semantic_answer":ans,
            "math_core":{"givens":g,"target":ans,"validation_facts":matrix["validation_facts"]}}

TRUE_RANGE="gh_math2_acute_sine_range_statement"
TRUE_RECIPROCAL="gh_math2_acute_complement_tangent_statement"
TRUE_SQUARE_MIX="gh_math2_acute_sin_cos_square_statement"
TRUE_SQUARE_SINE="gh_math2_acute_complementary_sine_square_statement"
_TRUE_OPS={TRUE_RANGE,TRUE_RECIPROCAL,TRUE_SQUARE_MIX,TRUE_SQUARE_SINE}

def _build_truth(op,seed):
    rng=random.Random(f"{op}:{seed}")
    variant=bool(rng.getrandbits(1)); a=rng.choice([12,16,19,21,27,32,36,41,49,54,62,66,71,76]); b=90-a
    if op==TRUE_RANGE:
        fn=rng.choice(["sin","cos"]); lo,hi=rng.choice([(0,1),(-1,1),(0,2),(-1,2)] if variant else [(1,2),(-1,0),(0,0.5),(0.9,1)]); g={"ratio":fn,"lower":lo,"upper":hi}
    elif op==TRUE_RECIPROCAL:
        g={"angle":a,"complement":b,"numerator":"cos" if variant else "sin","denominator":"sin" if variant else "cos"}
    elif op==TRUE_SQUARE_MIX:
        mixed=rng.choice([b for b in range(15,76,3) if b!=a]); g={"angles":[a,a if variant else mixed]}
    else:
        other=rng.choice([x for x in range(15,77,3) if x+a!=90]); g={"angles":[a,b if variant else other]}
    return {"domain":DOMAIN_KEY,"domain_operation":op,"givens":g,"answer":"A" if variant else "B",
            "validation_facts":{"domain_operation":op,"angle":"acute"}}

def _validate_truth(matrix):
    import math
    op=matrix["domain_operation"];g=matrix["givens"]
    ss=lambda x:math.sin(math.radians(x))
    cc=lambda x:math.cos(math.radians(x))
    if op==TRUE_RANGE: verdict=g["lower"]<(ss(37) if g["ratio"]=="sin" else cc(37))<g["upper"]
    elif op==TRUE_RECIPROCAL:
        a,b=g["angle"],g["complement"]
        num=cc(b) if g["numerator"]=="cos" else ss(b)
        den=cc(b) if g["denominator"]=="cos" else ss(b)
        verdict=math.isclose(ss(a)/cc(a),num/den,rel_tol=1e-10)
    else:
        a,b=g["angles"]
        verdict=math.isclose(ss(a)**2+(cc(b) if op==TRUE_SQUARE_MIX else ss(b))**2,1.0,abs_tol=1e-10)
    return matrix["answer"]==("A" if verdict else "B")

def _adapt_truth(matrix):
    op=matrix["domain_operation"];g=matrix["givens"];a=matrix["answer"];M=lambda s:r"\("+s+r"\)"
    intro="\u5224\u65b7\u4e0b\u5217\u6558\u8ff0\u662f\u5426\u6b63\u78ba\u3002\n"
    if op==TRUE_RANGE:
        expr=f"{g['lower']}<\\"+g["ratio"]+rf"\theta<{g['upper']}"
        text="\u92b3\u89d2\u7684\u5c0d\u908a\u548c\u9130\u908a\u90fd\u70ba\u6b63\uff0c\u4e14\u90fd\u5c0f\u65bc\u659c\u908a\u3002"
        stem=intro+"\u7576 "+M(r"\theta")+" \u70ba\u92b3\u89d2\u6642\uff0c"+M(expr)+"\u3002"
    elif op==TRUE_RECIPROCAL:
        x,y=g["angle"],g["complement"]; f,h=g["numerator"],g["denominator"]
        expr=rf"\tan{x}^\circ=\frac{{\{f}{y}^\circ}}{{\{h}{y}^\circ}}"
        text="\u9918\u89d2\u7684\u6b63\u5f26\u548c\u9918\u5f26\u4e92\u63db\uff0c\u4e14\u6b63\u5207\u7b49\u65bc\u6b63\u5f26\u9664\u4ee5\u9918\u5f26\u3002"
        stem=intro+M(expr)+"\u3002"
    else:
        x,y=g["angles"]; f="cos" if op==TRUE_SQUARE_MIX else "sin"
        expr=rf"\sin^2 {x}^\circ+\{f}^2 {y}^\circ=1"
        text="\u5728\u92b3\u89d2\u7bc4\u570d\u5148\u7528\u9918\u89d2\u95dc\u4fc2\uff0c\u518d\u6bd4\u8f03\u984c\u76ee\u7684\u89d2\u5ea6\u662f\u5426\u7b26\u5408\u5e73\u65b9\u548c\u6046\u7b49\u5f0f\u3002"
        stem=intro+M(expr)+"\u3002"
    choices=[{"label":"A","value":"\u25cb"},{"label":"B","value":"\u00d7"}]
    checker="choice_label_checker"
    return {"question":stem,"question_text":stem,"answer":a,"correct_answer":a,"display_answer":choices[a=="B"]["value"],
            "answer_type":"single_choice","presentation_mode":"single_choice","choices":choices,"options":choices,
            "answer_contract":{"answer_type":"single_choice","presentation_mode":"single_choice","checker":checker,"checker_key":checker,"equivalence_type":"choice_label","choices":choices},
            "explanation_steps":[text],"visual_spec":{"kind":"none"},"fixed_domain_key":DOMAIN_KEY,"domain_operation":op,"problem_type_id":op,
            "semantic_answer":a,"math_core":{"givens":g,"target":a,"validation_facts":matrix["validation_facts"]}}

# Reviewed U10 applications, each retaining the original solution approach.
APPLICATIONS={
 2101218:"gh_math2_special_sines_and_inverse_angle",
 2101229:"gh_math2_parallel_sun_rays_shadow_height",
 2101230:"gh_math2_sign_top_bottom_elevations",
 2101234:"gh_math2_slope_rise_floor_choice",
 2101235:"gh_math2_two_observation_positions_height",
 2101241:"gh_math2_reverse_bridge_horizontal_extension",
 2101245:"gh_math2_from_two_depressions_tree_height",
 2101232:"gh_math2_paired_complement_and_reciprocal_squares",
 2101239:"gh_math2_binomial_cancellation_and_cofunction_product",
}
_APP_OPS=set(APPLICATIONS.values())
def _application_problem(op,seed):
    rng=random.Random(f"{op}:{seed}")
    id=next(k for k,v in APPLICATIONS.items() if v==op)
    M=lambda s:r"\("+str(s)+r"\)"
    def exact(x): return sp.sstr(sp.radsimp(x))
    def one(x): return str(Decimal(str(x.evalf(24))).quantize(Decimal("0.1"),rounding=ROUND_HALF_UP))
    tan=lambda a:sp.tan(sp.pi*a/180)
    deg=lambda a:M(str(a)+r"^\circ")
    if id==2101218:
        a,b=rng.choice(VALUES); scale=rng.choice([1,2,3,5,7]);a,b=a*scale,b*scale
        givens={"BC":a,"AB":b}
        s=sp.Rational(a,b); angle=180*sp.asin(s)/sp.pi
        question="(1) 求 "+ "、".join(M(r"\sin "+str(d)+r"^\circ") for d in (30,45,60))+" 的精確值。\n"+f"(2) 直角三角形 ABC 中，∠C＝90°，AB＝{b}、BC＝{a}。求 sin A 的精確值和 ∠A 的度數（度數四捨五入到小數第 1 位）。"
        answer={"sin30":"1/2","sin45":"sqrt(2)/2","sin60":"sqrt(3)/2","sin_A":exact(s),"angle_A":one(angle)}
        labels=["(1) sin 30°","(1) sin 45°","(1) sin 60°","(2) sin A","(2) ∠A"]
        explain="先寫出三個特殊角的正弦值；sin A＝BC÷AB。再用反正弦求出銳角 A。"
    elif id==2101229:
        height=rng.randrange(125,186,5); shadow=rng.randrange(180,315,5); pole=rng.randrange(380,930,5)
        givens={"student_height":height,"student_shadow":shadow,"flagpole_shadow":pole}
        s=sp.Rational(height,shadow)
        question=f"平地上的陽光沿同一方向照射，光線與地面的夾角為 θ。一位學生身高 {height} 公分，影長 {shadow} 公分。\n(1) 求 tan θ。\n(2) 若旗桿的影長是 {pole} 公分，求旗桿高度（公分，以精確值作答）。"
        answer={"tangent":exact(s),"height":exact(pole*s)}; labels=["(1) tan θ","(2) 旗桿高度（公分）"]
        explain="學生和旗桿與各自的影子形成相似的直角三角形；高度÷影長就是 tan θ。"
    elif id==2101230:
        lo,hi=rng.choice([(30,45),(30,60),(45,60)]); gap=hi-lo; sign=rng.randrange(3,14)
        givens={"lower":lo,"upper":hi,"sign_height":sign}
        h=sp.simplify(sign*tan(hi)/(tan(hi)-tan(lo)))
        question=f"一座高 {sign} 公尺的招牌掛在大樓外牆，招牌上端 A 與樓頂齊平，下端 B 在 A 正下方。從同一平地位置 O 觀測，B 的仰角為 {lo}°，∠AOB＝{gap}°。\n(1) 樓頂 A 的仰角為幾度？\n(2) 大樓高多少公尺（以精確值作答）？"
        answer={"angle":str(hi),"height":exact(h)}; labels=["(1) 樓頂的仰角（度）","(2) 大樓高度（公尺）"]
        explain="兩個仰角相差 ∠AOB。設測站到樓底的水平距離為 x，兩高度差就是 x 乘以兩個正切值之差。"
    elif id==2101234:
        p=rng.choice([41,53,61,67,72,79,86,92]); floors=rng.randint(1,4)
        run=(3000*floors+p//2)//p
        givens={"percent_tenths":p,"run":run,"floor_height":3}
        question=f"某橋的坡度為 {Decimal(p)/10}%，車輛上橋的水平位移為 {run} 公尺。已知坡度＝（上升高度÷水平位移）×100%，每層樓約高 3 公尺。車輛上升的高度最接近幾層樓？"
        answer="ABCD"[floors-1]; labels=[]; explain="水平位移乘上坡度可得上升高度，再除以 3，取最接近的整數。"
    elif id==2101235:
        lo,hi=rng.choice([(30,45),(30,60),(30,75),(45,60),(45,75),(60,75)]); walk=rng.randrange(150,431,10)
        givens={"lower":lo,"upper":hi,"distance":walk}
        h=walk/(1/tan(lo)-1/tan(hi)); value=int(Decimal(str(h.evalf(24))).quantize(Decimal("1"),rounding=ROUND_HALF_UP))
        question=f"在平地 A 點測得大樓樓頂仰角為 {lo}°。沿直線朝大樓走 {walk} 公尺到 B 點，仰角變成 {hi}°。A、B 與樓底在同一水平直線上。\n求大樓高度（公尺，四捨五入到整數位）。"
        answer={"height":str(value)}; labels=["大樓高度（公尺）"]
        explain="設樓高為 h。遠、近兩站到樓底的水平距離分別為 h 除以對應仰角的正切值，兩距離相減就是走過的距離。"
    elif id==2101232:
        a,b=rng.sample(range(12,79),2); u,v=rng.randint(1,9),rng.randint(1,9)
        givens={"angles":[a,b],"scale":[u,v]}
        first=rf'{u}(\sin^2 {a}^\circ+\sin^2 {90-a}^\circ)'
        second=rf'{v}(\frac{{1}}{{\sin^2 {b}^\circ}}-\tan^2 {90-b}^\circ)'
        question="求下列各式的值。\n(1) "+M(first)+"\n(2) "+M(second)
        answer={"complement_sum":str(u),"difference":str(v)}; labels=["(1)","(2)"]
        explain="(1) 用餘角關係換成正弦平方加餘弦平方。(2) 異名角的正切平方先換成同角的餘切平方，再通分。"
    elif id==2101239:
        a=rng.choice([x for x in range(12,79) if x not in (30,45,60)]); u,v=rng.randint(1,9),rng.randint(1,9)
        givens={"angle":a,"scale":[u,v]}
        first=rf'{u}[(\sin {a}^\circ+\cos {a}^\circ)^2+(\sin {a}^\circ-\cos {a}^\circ)^2]'
        second=rf'{v}[\cos^2\theta\tan^2\theta+\sin^2(90^\circ-\theta)]'
        question="設 θ 為銳角，求下列各式的值。\n(1) "+M(first)+"\n(2) "+M(second)
        answer={"cancelled":str(2*u),"cofunction":str(v)}; labels=["(1)","(2)"]
        explain="(1) 展開後交叉項互相消去。(2) 正切寫成正弦除以餘弦，再用餘角關係。兩題最後都用平方和等於 1。"
    elif id==2101241:
        limit=rng.choice([8,9,10,12]); mult=rng.choice([2,3,4]); current=rng.choice([p for p in range(limit+2,22) if p%limit]); run=mult*limit*rng.choice([5,10,15,20])
        givens={"current":current,"limit":limit,"run":run}
        extra=run*sp.Rational(current-limit,limit)
        question=f"一座橋的引道坡度原為 {current}%，水平長度 {run} 公尺。已知坡度＝（上升高度÷水平長度）×100%。在保留原上升高度的情況下，要把坡度降至不超過 {limit}%。\n求水平長度至少要增加幾公尺。"
        answer={"extension":exact(extra)};labels=["至少增加（公尺）"]
        explain="先用原坡度求固定的上升高度，再除以允許的最大坡度，得到最短水平長度；最後扣掉原長。"
    else:
        top,base=rng.choice([(30,45),(30,60),(45,60)]); building=rng.randrange(18,91,3)
        givens={"top":top,"base":base,"building":building}
        h=sp.simplify(building*(1-tan(top)/tan(base)))
        question=f"從高 {building} 公尺的樓頂觀測同一棵直立的大樹，樹底俯角是 {base}°，樹頂俯角是 {top}°。大樓與樹立在同一水平地面上。\n求樹高（公尺，以精確值作答）。"
        answer={"height":exact(h)};labels=["樹高（公尺）"]
        explain="先由樹底俯角求樓底到樹底的水平距離，再用樹頂俯角求樓頂與樹頂的高度差，從樓高扣除該差。"
    return {"domain":DOMAIN_KEY,"domain_operation":op,"givens":givens,"answer":answer,
          "text":question,"explain":explain,"labels":labels,
          "validation_facts":{"domain_operation":op,"angle_units":"degree"}}

def _validate_application(m):
    import math
    op=m["domain_operation"];g=m["givens"];a=m["answer"]
    id=next(k for k,v in APPLICATIONS.items() if v==op)
    t=lambda angle:math.sin(math.radians(angle))/math.cos(math.radians(angle))
    if id==2101234:
        rise=g["run"]*g["percent_tenths"]/1000
        return a=="ABCD"[min(range(4),key=lambda i:abs((i+1)*g["floor_height"]-rise))]
    expect={
        2101218:lambda:{"sin30":.5,"sin45":2**-.5,"sin60":3**.5/2,"sin_A":g["BC"]/g["AB"],
                    "angle_A":round(math.degrees(math.atan2(g["BC"],(g["AB"]**2-g["BC"]**2)**.5)),1)},
        2101229:lambda:{"tangent":g["student_height"]/g["student_shadow"],"height":g["student_height"]*g["flagpole_shadow"]/g["student_shadow"]},
        2101230:lambda:{"angle":g["upper"],"height":g["sign_height"]/(1-t(g["lower"])/t(g["upper"]))},
        2101235:lambda:{"height":math.floor(.5+g["distance"]*t(g["lower"])*t(g["upper"])/(t(g["upper"])-t(g["lower"])))},
        2101232:lambda:(lambda x,y,u,v:{"complement_sum":u*(math.sin(x)**2+math.sin(math.pi/2-x)**2),
          "difference":v*(1/math.sin(y)**2-math.tan(math.pi/2-y)**2)})(*map(math.radians,g["angles"]),*g["scale"]),
        2101239:lambda:(lambda x,y,u,v:{"cancelled":u*((math.sin(x)+math.cos(x))**2+(math.sin(x)-math.cos(x))**2),
          "cofunction":v*(math.cos(y)**2*math.tan(y)**2+math.sin(math.pi/2-y)**2)})(math.radians(g["angle"]),.37,*g["scale"]),
        2101241:lambda:{"extension":g["run"]*((g["current"]/g["limit"])-1)},
        2101245:lambda:{"height":g["building"]-g["building"]/t(g["base"])*t(g["top"])},
    }[id]()
    return set(a)==set(expect) and all(math.isclose(float(sp.sympify(a[k])),v,abs_tol=1e-8) for k,v in expect.items())

def _adapt_application(m):
    op=m["domain_operation"]; a=m["answer"]
    ch=[{"label":L,"value":f"{i} 層樓"} for i,L in enumerate("ABCD",1)] if isinstance(a,str) else []
    if ch:
        checker="choice_label_checker"; typ="single_choice"; mode=typ; eq="choice_label"
        contract={"choices":ch}; disp=ch["ABCD".index(a)]["value"]
    else:
        checker="multi_part_answer_checker"; typ="multi_part";mode="multiple_inputs";eq="multi_part_answer"
        contract={"answer_shape":"multi_part","parts":[{"key":k,"label":lab,"checker":"expression_checker",
          "checker_key":"expression_checker","answer_type":"expression","equivalence_type":"algebraic_equivalent",
          "expected_answer":a[k]} for k,lab in zip(a,m["labels"])]}
        disp="；".join(f'{lab}：\\({sp.latex(sp.sympify(v))}\\)' for lab,v in zip(m["labels"],a.values()))
    return {"question":m["text"],"question_text":m["text"],"answer":a,"correct_answer":a,
      "display_answer":disp,"answer_type":typ,"presentation_mode":mode,"choices":ch,"options":ch,
      "answer_contract":dict(contract,answer_type=typ,presentation_mode=mode,checker=checker,checker_key=checker,equivalence_type=eq),
      "explanation_steps":[m["explain"],disp],"visual_spec":{"kind":"none"},"fixed_domain_key":DOMAIN_KEY,"domain_operation":op,
      "problem_type_id":op,"semantic_answer":a,"math_core":{"givens":m["givens"],"target":a,"validation_facts":m["validation_facts"]}}
