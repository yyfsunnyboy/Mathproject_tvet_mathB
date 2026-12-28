# -*- coding: utf-8 -*-
"""Independent mathematical variants for workbook 1-1; candidate, not promoted."""
from __future__ import annotations
from fractions import Fraction
from itertools import combinations
from math import floor,lcm
from random import Random,SystemRandom
import json

DOMAIN_KEY="junior_high.kangxuan_wb_1up_11_candidate"
_BINDINGS={r["operation_id"]:r for r in json.loads(r'''[{"operation_id":"junior_kx_wb_1up_11_b01","source_anchor_id":"kx115-wb-1up-1-1-section_basic-001","component_id":"kx115-wb-1up-1-1-section_basic-001","skill_id":"jh_數學1上_PositiveAndNegativeNumbers"},{"operation_id":"junior_kx_wb_1up_11_b02","source_anchor_id":"kx115-wb-1up-1-1-section_basic-002","component_id":"kx115-wb-1up-1-1-section_basic-002","skill_id":"jh_數學1上_PositiveAndNegativeNumbers"},{"operation_id":"junior_kx_wb_1up_11_b03","source_anchor_id":"kx115-wb-1up-1-1-section_basic-003","component_id":"kx115-wb-1up-1-1-section_basic-003","skill_id":"jh_數學1上_NumberLine"},{"operation_id":"junior_kx_wb_1up_11_b04","source_anchor_id":"kx115-wb-1up-1-1-section_basic-004","component_id":"kx115-wb-1up-1-1-section_basic-004","skill_id":"jh_數學1上_NumberLine"},{"operation_id":"junior_kx_wb_1up_11_b05","source_anchor_id":"kx115-wb-1up-1-1-section_basic-005","component_id":"kx115-wb-1up-1-1-section_basic-005","skill_id":"jh_數學1上_ComparingNumbers"},{"operation_id":"junior_kx_wb_1up_11_b06","source_anchor_id":"kx115-wb-1up-1-1-section_basic-006","component_id":"kx115-wb-1up-1-1-section_basic-006","skill_id":"jh_數學1上_OppositesAndAbsoluteValue"},{"operation_id":"junior_kx_wb_1up_11_b07","source_anchor_id":"kx115-wb-1up-1-1-section_basic-007","component_id":"kx115-wb-1up-1-1-section_basic-007","skill_id":"jh_數學1上_OppositesAndAbsoluteValue"},{"operation_id":"junior_kx_wb_1up_11_b08","source_anchor_id":"kx115-wb-1up-1-1-section_basic-008","component_id":"kx115-wb-1up-1-1-section_basic-008","skill_id":"jh_數學1上_OppositesAndAbsoluteValue"},{"operation_id":"junior_kx_wb_1up_11_b09","source_anchor_id":"kx115-wb-1up-1-1-section_basic-009","component_id":"kx115-wb-1up-1-1-section_basic-009","skill_id":"jh_數學1上_OppositesAndAbsoluteValue"},{"operation_id":"junior_kx_wb_1up_11_b10a","source_anchor_id":"kx115-wb-1up-1-1-section_basic-010","component_id":"kx115-wb-1up-1-1-section_basic-010-a","skill_id":"jh_數學1上_PositiveAndNegativeNumbers"},{"operation_id":"junior_kx_wb_1up_11_b10b","source_anchor_id":"kx115-wb-1up-1-1-section_basic-010","component_id":"kx115-wb-1up-1-1-section_basic-010-b","skill_id":"jh_數學1上_OppositesAndAbsoluteValue"},{"operation_id":"junior_kx_wb_1up_11_b10c","source_anchor_id":"kx115-wb-1up-1-1-section_basic-010","component_id":"kx115-wb-1up-1-1-section_basic-010-c","skill_id":"jh_數學1上_OppositesAndAbsoluteValue"},{"operation_id":"junior_kx_wb_1up_11_b10d","source_anchor_id":"kx115-wb-1up-1-1-section_basic-010","component_id":"kx115-wb-1up-1-1-section_basic-010-d","skill_id":"jh_數學1上_OppositesAndAbsoluteValue"},{"operation_id":"junior_kx_wb_1up_11_m01","source_anchor_id":"kx115-wb-1up-1-1-section_mastery-001","component_id":"kx115-wb-1up-1-1-section_mastery-001","skill_id":"jh_數學1上_ComparingNumbers"},{"operation_id":"junior_kx_wb_1up_11_m02","source_anchor_id":"kx115-wb-1up-1-1-section_mastery-002","component_id":"kx115-wb-1up-1-1-section_mastery-002","skill_id":"jh_數學1上_OppositesAndAbsoluteValue"}]''')}
OPERATIONS={k:k.rsplit("_",1)[-1] for k in _BINDINGS}
SKILLS=tuple(sorted({r["skill_id"] for r in _BINDINGS.values()}))

def _s(x):
    f=Fraction(x);return str(f.numerator) if f.denominator==1 else f"{f.numerator}/{f.denominator}"

def _tex(x):
    f=Fraction(x)
    if f.denominator==1:return str(f.numerator)
    return ("-" if f<0 else "")+rf"\(\frac{{{abs(f.numerator)}}}{{{f.denominator}}}\)"

def _p(x):
    return f"({_tex(x)})" if Fraction(x)<0 else _tex(x)

def _num(label,value):return (label,_s(value),"number",None)

def _sel(label,value,choices):return (label,str(value),"select",list(choices))

def _set(label,values):return (label,",".join(_s(v) for v in sorted(set(values))),"set",None)

def _compare(a,b):return "<" if a<b else ">" if a>b else "="

def _axis(points):
    # Integer intervals all have equal width; minor ticks only where required.
    vals=[Fraction(x) for _,x in points]; lo=min(-2,floor(min(vals))-1);hi=max(2,-floor(-max(vals))+1)
    lines=[{"through_points":[[lo,0],[hi,0]],"extend":False,"color":"#334155"}]
    labels=[{"x":j,"y":-.36,"label":str(j),"label_only":True} for j in range(lo,hi+1)]
    for j in range(lo,hi+1):
        lines.append({"through_points":[[j,-.17],[j,.17]],"extend":False,"color":"#334155"})
    divs={}
    for f in vals:
        if f.denominator!=1:
            j=floor(f);divs[j]=lcm(divs.get(j,1),f.denominator)
    for j,den in divs.items():
        for k in range(1,den):
            t=float(j+Fraction(k,den));lines.append({"through_points":[[t,-.085],[t,.085]],"extend":False,"color":"#64748b"})
    labels.extend({"x":float(v),"y":0,"label":name} for name,v in points)
    return dict(kind="number_line_canvas",axis_range={"min":lo,"max":hi},x_range=[lo,hi],y_range=[-1,1],
                lines=lines,points=labels,render_explicit_line_styles=True,editable=True,
                show_grid=False,show_cartesian_axes=False)

def _payload(op,stem,fields,givens,solution,visual=None,table=None):
    parts=[];answers={}
    for n,(label,value,kind,choices) in enumerate(fields,1):
        key=f"part_{n}"
        ck,eq={"number":("rational_checker","numeric_exact"),"select":("text_short_checker","normalized_string"),"set":("solution_set_checker","unordered_solution_set")}[kind]
        p=dict(key=key,label=label,checker=ck,checker_key=ck,equivalence_type=eq)
        if choices:p.update(input_type="select",choices=choices)
        if kind=="set":p.update(solution_members="exact_rational",reject_duplicate_members=True)
        parts.append(p);answers[key]=value
    r=_BINDINGS[op]
    out=dict(question=stem,question_text=stem,correct_answer=answers,answer=answers,skill_id=r["skill_id"],
             answer_type="multi_part",presentation_mode="multiple_inputs",component_id=r["component_id"],
             problem_type_id=op,source_anchor_id=r["source_anchor_id"],source_kind="assessment",
             handwriting_allowed=True,variation_available=True,graded=True,reference_solution=solution,
             visual_spec=visual,answer_contract=dict(answer_type="multi_part",checker="multi_part_answer_checker",parts=parts),
             metadata={"givens":givens})
    if table is not None:out["table_data"]=table
    kind=OPERATIONS[op]
    if kind in ("b10a","b10b","b10c","b10d","m02"):
        value=answers["part_1"]
        if kind=="m02":
            choices=[{"label":lab,"text":"、".join(names)} for lab,names in givens["options"].items()]
            stem=stem.split("\n",1)[0]
            answer=value
        else:
            choices=[{"label":"A","text":"是"},{"label":"B","text":"否"}]
            answer={"是":"A","否":"B"}[value]
        out.update(question=stem,question_text=stem,answer_type="single_choice",presentation_mode="single_choice",
                   choices=choices,answer=answer,correct_answer=answer,checker="choice_label_checker",equivalence="choice_label",
                   answer_contract={"answer_type":"single_choice","checker":"choice_label_checker"})
    return out

def generate(operation_id,seed):
    op=operation_id;kind=OPERATIONS[op];r=Random(seed)
    a,b,c=r.sample(range(2,10),3);yes=["是","否"];cmp=["<","=",">"]
    visual=None;table=None;givens={};fields=[];ref=[]
    if kind=="b01":
        s1=r.choice([-1,1]);s2=r.choice([-1,1]);base=r.randint(20,40);s3=r.choice([-1,1]);delta=s3*c
        stem=f"用正負數記錄下列各量。\n(1) 以向右為正，向{'右' if s1>0 else '左'}移 {a} 格。\n(2) 以水面為零，{'高於' if s2>0 else '低於'}水面 {b} 公尺。\n(3) 以 {base}°C 為參考，現在是 {base+delta}°C。"
        fields=[_num("移動",s1*a),_num("高度",s2*b),_num("溫差",delta)]
        givens=dict(move=[s1,a],height=[s2,b],temperature=[base,base+delta])
        ref=[f"(1) 方向決定符號，得 {s1*a}。",f"(2) 相對水面為 {s2*b}。",f"(3) {base+delta}-{base}={delta}。"]
    elif kind=="b02":
        base=r.randint(25,75);values=[-a,b,0,c,-b];r.shuffle(values)
        chosen=r.sample(range(5),2)
        cols=["甲","乙","丙","丁","戊"]
        stem=f"表中五個測站記錄相對於 {base} 公分的水位差。請讀表，求指定兩站的實際水位。"
        table={"type":"table","interaction_mode":"readonly","rows":[["測站",*cols],["水位差（公分）",*[f"{v:+d}" for v in values]]]}
        fields=[_num(cols[i]+"站",base+values[i]) for i in chosen]
        givens=dict(base=base,offsets=values,indices=chosen)
        ref=[f"{cols[i]}站：{base}+({values[i]})={base+values[i]}。" for i in chosen]
    elif kind=="b03":
        # Different unit intervals deliberately exercise fractional ticks (1/2, 1/3, 1/5).
        values=[-r.randint(2,4)+Fraction(1,2),-1+Fraction(r.choice([1,2]),3),r.randint(0,2)+Fraction(r.randint(1,4),5)]
        r.shuffle(values);pts=list(zip("ABC",values));visual=_axis(pts)
        stem="看數線上標記的位置，依序寫出 A、B、C 三點的坐標。"
        fields=[_num(name,v) for name,v in pts];givens={"points":[[name,_s(v)] for name,v in pts]}
        ref=[f"{name} 點坐標為 {_s(v)}。" for name,v in pts]
    elif kind=="b04":
        targets=[Fraction(-r.choice([4,5])),Fraction(-2)-Fraction(r.choice([1,2]),3),Fraction(-7,2),Fraction(r.choice([1,3]),4)]
        labels=list("ABCD");r.shuffle(labels);pts=list(zip(labels,targets));visual=_axis(pts)
        textvals=[str(targets[0]),_tex(targets[1]),"-3.5",_tex(targets[3])]
        stem="數線上四個點已標記。請將各數與正確的位置配對。"
        fields=[_sel(v,name,["A","B","C","D"]) for v,name in zip(textvals,labels)]
        givens=dict(targets=[_s(v) for v in targets],points=[[name,_s(v)] for name,v in pts])
        ref=[f"{v} 對應 {name} 點。" for v,name in zip(textvals,labels)]
    elif kind=="b05":
        pairs=[(-a,b),(0,-b),(a,b),(a,-a),(a,c),(-b,b),(c,c),(-a,-b)]
        la=[f"-{a}","0",f"-(-{a})",f"|-{a}|",f"|-{a}|",f"{b} 的相反數",f"|-{c}|",f"-{a}"]
        lb=[str(b),f"-{b}",str(b),f"-{a}",f"|-{c}|",str(b),str(c),f"-{b}"]
        stem="比較以下八組數，各選 >、< 或 =。"
        fields=[_sel(f"{x} 與 {y}",_compare(u,v),cmp) for x,y,(u,v) in zip(la,lb,pairs)]
        givens=dict(pairs=pairs);ref=[f"{x} {_compare(u,v)} {y}。" for x,y,(u,v) in zip(la,lb,pairs)]
    elif kind=="b06":
        vals=[Fraction(a),-Fraction(b)-Fraction(c%3+1,4),Fraction(c)]
        labels=[str(a),_tex(vals[1]),f"|-{c}|"]
        stem="求下列每個量的相反數及絕對值。"
        for label,x in zip(labels,vals):
            fields.extend([_num(f"{label} 的相反數",-x),_num(f"{label} 的絕對值",abs(x))]);ref.append(f"{label} 的相反數是 {_s(-x)}，絕對值是 {_s(abs(x))}。")
        givens=dict(values=[_s(x) for x in vals])
    elif kind=="b07":
        actual=[a,-a,b,-c];opts=actual[:];r.shuffle(opts);labels=list("ABCD")
        mapping=dict(zip(labels,opts))
        stem="將四個量與正確的選項配對：\n"+"　".join(f"{k}. {v}" for k,v in mapping.items())
        for label,x in [(f"-{a} 的相反數",a),(f"{a} 的相反數",-a),(f"|-{b}|",b),(f"|-{c}| 的相反數",-c)]:
            chosen=next(k for k,v in mapping.items() if v==x)
            fields.append(_sel(label,chosen,labels));ref.append(f"{label} = {x}，選 {chosen}。")
        givens=dict(values=actual,options=mapping)
    elif kind=="b08":
        k=r.randint(3,25);stem=f"若某數 x 的絕對值的相反數等於 -{k}，請列出 x 的所有可能值（逗號分隔）。"
        fields=[_set("所有可能值",[-k,k])];givens=dict(k=k);ref=[f"|x|={k}，所以 x 為 -{k} 或 {k}。"]
    elif kind=="b09":
        k=r.randint(2,8);digits=r.randint(1,9);bound=Fraction(10*k+digits,10)
        stem=f"列出所有符合 |n| < {k}.{digits} 的整數 n（用逗號分隔）。"
        fields=[_set("所有整數",range(-k,k+1))];givens=dict(bound=_s(bound));ref=[f"嚴格小於 {k}.{digits} 的絕對值，整數範圍為 -{k} 到 {k}。"]
    elif kind=="b10a":
        k=r.choice([1,a]);stem=f"最大的負整數是 -{k}。這句話正確嗎？";truth=k==1
        fields=[_sel("判斷","是" if truth else "否",yes)];givens=dict(claim=-k);ref=["-1 是最接近 0 的負整數，因此是最大的負整數。"]
    elif kind=="b10b":
        equal=r.choice([True,False])
        stem="若兩個數分別位在原點兩側"+("，且到原點的距離相同" if equal else "")+"，它們一定互為相反數嗎？"
        fields=[_sel("判斷","是" if equal else "否",yes)];givens=dict(equal_distance=equal);ref=["必須符號相反且距離相等；光知道在兩側並不足夠。"]
    elif kind=="b10c":
        sign=r.choice([-1,1]);claim=r.choice([-1,1]);truth=claim==-sign
        stem=f"已知 x 是{'正' if sign>0 else '負'}數。-x 一定是{'正' if claim>0 else '負'}數嗎？"
        fields=[_sel("判斷","是" if truth else "否",yes)];givens=dict(sign=sign,claimed_neg_sign=claim);ref=["取相反數後，非零數的符號改變。"]
    elif kind=="b10d":
        sign=r.choice([-1,1]);rhs=r.choice([-1,1]);truth=sign==rhs
        stem=f"若 x 是{'正' if sign>0 else '負'}數，則 |x|={'x' if rhs>0 else '-x'}。這句話正確嗎？"
        fields=[_sel("判斷","是" if truth else "否",yes)];givens=dict(sign=sign,rhs_coefficient=rhs);ref=["正數的絕對值等於自己，負數的絕對值等於其相反數。"]
    elif kind=="m01":
        vals=sorted([-a,b,c+10]);r.shuffle(vals);order=list("uvw");r.shuffle(order);assignment=dict(zip(order,sorted(vals)))
        stem=f"u、v、w 分別為 {vals[0]}、{vals[1]}、{vals[2]} 這三個互異的數，且 {' < '.join(order)}。求 u、v、w 的值。"
        fields=[_num(k,assignment[k]) for k in "uvw"];givens=dict(values=vals,order=order);ref=[f"將三個數由小到大排列，再依不等式配對：{', '.join(k+'='+str(assignment[k]) for k in 'uvw')}。"]
    elif kind=="m02":
        k=r.randint(3,6);vals=[-k-1,-k+1,k-1,k];r.shuffle(vals)
        names=list("PQRS");pts=list(zip(names,vals));visual=_axis(pts)
        good=tuple(name for name,v in pts if abs(v)<k)
        distract=[x for x in combinations(names,2) if x!=good];r.shuffle(distract);choices=[good,*distract[:3]];r.shuffle(choices)
        alphabet=list("ABCD");idx=choices.index(good);opts=dict(zip(alphabet,[list(t) for t in choices]))
        stem=f"數線上的 P、Q、R、S 四點中，哪些點的坐標 x 滿足 |x| < {k}？選出正確的一組。\n"+"　".join(f"{a}. {'、'.join(opts[a])}" for a in alphabet)
        fields=[_sel("選項",alphabet[idx],alphabet)];givens=dict(bound=k,points=[[n,v] for n,v in pts],options=opts)
        ref=[f"只有介於 -{k} 與 {k} 之間且不含端點的點符合，故選 {alphabet[idx]}。"]
    else:raise KeyError(op)
    return _payload(op,stem,fields,givens,ref,visual,table)

def build(*,seed,domain_operation,constraints=None):
    if constraints:raise ValueError("workbook source constraints unsupported")
    if seed is None:seed=SystemRandom().getrandbits(32)
    q=generate(domain_operation,seed)
    return {"domain_operation":domain_operation,"source_anchor_id":q["source_anchor_id"],"seed":seed,
            "givens":q["metadata"]["givens"],"answer":q["correct_answer"],"validation_facts":{"scope":"junior_high/kangxuan/workbook/1up/1-1"}}
def validate(matrix):
    try:return matrix==build(seed=matrix["seed"],domain_operation=matrix["domain_operation"])
    except (KeyError,TypeError,ValueError):return False
def adapt(matrix,*,domain_operation,**kwargs):
    if domain_operation!=matrix.get("domain_operation") or not validate(matrix):raise ValueError("bad workbook matrix")
    return generate(domain_operation,matrix["seed"])

