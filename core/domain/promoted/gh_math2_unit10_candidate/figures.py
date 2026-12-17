"""Experimental dynamic U10 point-and-segment exercises, not approved."""
import sympy as sp
from .figure_geometry import make,verify

DOMAIN_KEY="general_high.math2_trig_dynamic_figures"
OPERATIONS = {
    2101217: "gh_math2_trig_shared_diagonal",
    2101219: "gh_math2_trig_read_three_triangles",
    2101221: "gh_math2_trig_altitude_cosine_tangent",
    2101242: "gh_math2_trig_altitude_two_sines",
    2101243: "gh_math2_trig_angle_bisector_construction",
}

def build_matrix(*,domain_operation,seed=None,**_):
    src=next(x for x,op in OPERATIONS.items() if op==domain_operation)
    d,a=make(src,int(seed or 0))
    return {"domain":DOMAIN_KEY,"domain_operation":domain_operation,"givens":{"source":src,"seed":int(seed or 0)},"answer":[str(x) for x in a]}

def validate_matrix(m):
    try:
        d,a=make(m["givens"]["source"],m["givens"]["seed"])
        verify(m["givens"]["source"],d,a)
        return m["domain"]==DOMAIN_KEY and OPERATIONS[m["givens"]["source"]]==m["domain_operation"] and m["answer"]==[str(x) for x in a]
    except (AssertionError,TypeError,ValueError,KeyError):
        return False

def adapt_matrix(m,*,domain_operation,**_):
    if not validate_matrix(m) or domain_operation!=m["domain_operation"]:
        raise ValueError("invalid_dynamic_figure")
    src=m["givens"]["source"]
    diagrams,a=make(src,m["givens"]["seed"])
    if src==2101217:
        v=diagrams[0]["labels"]
        fmt=lambda k:sp.latex(sp.sympify(str(v[k])))
        stem=rf"如圖，直角三角形 \(ABD\)、\(BCD\) 分別在 \(D\)、\(C\) 成直角。已知 \(AB={v['A','B']}\)、\(\sin\angle BAD={fmt('sin_A')}\)、\(\cos\angle DBC={fmt('cos_B')}\)。求 \(BD\)、\(BC\)、\(CD\)。"
        labels=["BD","BC","CD"]
        steps=[r"依序用 \(BD=AB\sin\angle BAD\)、\(BC=BD\cos\angle DBC\)、\(CD=\sqrt{BD^2-BC^2}\)。"]
    elif src==2101219:
        stem=r"依序讀取圖中的三個直角三角形，各求 \(\sin A\)、\(\cos A\)、\(\tan A\)。"
        labels=[f"({j}) {k} A" for j in range(1,4) for k in ("sin","cos","tan")]
        steps=[r"以 \(A\) 為參考角，\(BC\) 是對邊、\(AC\) 是鄰股，先用畢氏定理補出第三圖未標明的斜邊，再求三種比值。"]

    elif src in (2101221,2101242):
        v=diagrams[0]["labels"]
        fmt=lambda k:sp.latex(sp.sympify(str(v[k])))
        setting=rf"設 \(D\) 是 \(A\) 到線段 \(BC\) 的垂足，且位於 \(B,C\) 之間。已知 \(AB={v['A','B']}\)、"
        if src==2101221:
            stem=setting+rf"\(\cos B={fmt('cos_B')},\quad \tan C={fmt('tan_C')}\)。求 \(BC\)。"
            steps=[r"先用 \(BD=AB\cos B\) 和畢氏定理求 \(AD\)，再用 \(DC=AD/\tan C\)。相加 \(BD+DC\) 即可。"]
        else:
            stem=setting+rf"\(\sin B={fmt('sin_B')},\quad \sin C={fmt('sin_C')}\)。求 \(BC\)。"
            steps=[r"先用 \(AD=AB\sin B\) 和 \(AC=AD/\sin C\)，再分別用畢氏定理求 \(BD\)、\(DC\) 後加總。"]
        labels=["BC"]
    else:
        v=diagrams[0]["labels"]
        deg=lambda z:f"{float(z):g}"
        a0,d0=deg(v["BAD"]),deg(v["BDC"])
        stem=rf"如圖，\(A,D,C\) 依序共線，\(BC\perp AC\)。已知 \(\angle BAD={a0}^\circ\)、\(\angle BDC={d0}^\circ\)，利用圖形構造求 \(\tan {a0}^\circ\)。"
        labels=[f"tan {a0}"]
        steps=[r"\(\angle ADB=180^\circ-\angle BDC\)，而 \(\angle BDC=2\angle BAD\)，因此 \(\angle ABD=\angle BAD\)，得 \(AD=BD\)。",
               r"用特殊角直角三角形 \(BCD\) 比出 \(BD\)、\(DC\) 與 \(BC\)；所求為 \(BC/(AD+DC)=BC/(BD+DC)\)。"]
    panels=[]
    for d in diagrams:
        panels.append(dict(points={k:[float(x),float(y)] for k,(x,y) in d["points"].items()},
                           segments=d["segments"],right_angles=d["right_angles"],
                           angle_labels=([["B","A","D",a0],["B","D","C",d0]] if src==2101243 else []),
                           lengths=[[p,q,str(v)] for k,v in d["labels"].items() if isinstance(k,tuple) for p,q in [k]]))
    keys={2101217:("BD","BC","CD"),2101219:tuple(f"{j}_{k}" for j in range(1,4) for k in ("sin","cos","tan")),
          2101221:("BC",),2101242:("BC",),2101243:("tan",)}[src]
    ans=dict(zip(keys,map(str,a)))
    parts=[{"key":k,"label":label,"checker":"expression_checker","checker_key":"expression_checker",
            "answer_type":"expression","equivalence_type":"algebraic_equivalent","expected_answer":ans[k]}
           for k,label in zip(ans,labels)]
    contract=dict(presentation_mode="multiple_inputs",answer_type="multi_part",checker="multi_part_answer_checker",
                  checker_key="multi_part_answer_checker",equivalence_type="multi_part_answer",answer_shape="multi_part",
                  parts=parts,semantic_answer=ans)
    display="；".join(k+" = "+str(v) for k,v in zip(labels,a))
    return dict(question=stem,question_text=stem,answer=ans,correct_answer=ans,display_answer=display,
                explanation_steps=steps+[display],presentation_mode="multiple_inputs",answer_type="multi_part",
                answer_contract=contract,semantic_answer=ans,problem_type_id=domain_operation,
                domain_operation=domain_operation,fixed_domain_key=DOMAIN_KEY,
                diagram_spec={"version":1,"type":"gh_u10_point_segments","panels":panels},
                choices=[],options=[],visual_spec={"kind":"none"})
