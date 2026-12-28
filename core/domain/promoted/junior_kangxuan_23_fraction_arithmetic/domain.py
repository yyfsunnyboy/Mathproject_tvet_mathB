"""Authored 2-3 exact fraction variants for all reviewed objective prompts."""
from fractions import Fraction as F
from itertools import permutations
from random import Random,SystemRandom
import json

DOMAIN_KEY="junior_high.kangxuan_23_fraction_arithmetic"
SCOPE=("junior_high","數學1上","2 分數的運算","2-3 分數的四則運算")
SKILLS=tuple("jh_數學1上_"+name for name in (
    "SimplestFraction","FractionAdditionAndSubtraction","FractionMultiplication",
    "FractionDivision","FourArithmeticOperationsOfNumbers"))
GROUPS=({1,2,3,4,5,6,26,27,31,32,34},set(range(7,15))|{29,33},
        {15,16,17,18,30},{19,20,21,28,35},{22,23,24,25,36,37,38})
EXAMPLES=dict(zip((3,5,7,9,11,13,15,17,20,22,24),range(1,12)))
REFERENCE={1}
ADVANCED={11,12,17,18,22,25}
ASSESSMENT=set(range(31,39))
OPERATIONS={f"junior_kx_23_src{i:02}":i for i in range(2,39)}


def skill_for(order):
    return next((skill for skill,orders in zip(SKILLS,GROUPS) if order in orders),None)


def anchor(order):
    if skill_for(order) is None:
        raise ValueError("unrecognized_source_position")
    if order in ASSESSMENT:
        kind,num="exercise",order-30
    elif order in EXAMPLES:
        kind,num="example",EXAMPLES[order]
    else:
        kind,num="in_class_practice",order-sum(i<=order for i in EXAMPLES)
    return f"junior_high_math_jh_1_up_2-3_{kind}_{num:03}_{order:03}"


def stage(order):
    return "reference" if order in REFERENCE else "assessment" if order in ASSESSMENT else "advanced" if order in ADVANCED else "basic"


def tex(s):
    return r"\("+str(s)+r"\)"


def frac(x,y):
    return rf"\frac{{{x}}}{{{y}}}"


def ft(value, parenthesize=False):
    x=F(value)
    sign="-" if x<0 else ""
    notation=fr"{sign}{frac(abs(x.numerator),x.denominator)}" if x.denominator!=1 else str(x.numerator)
    return f"({notation})" if x<0 and parenthesize else notation


def mix(whole,n,d):
    return ("-" if whole<0 else "")+str(abs(whole))+frac(n,d)


def rank_group(values,text,rng):
    pairs=list(zip(values,text)); rng.shuffle(pairs)
    names="ABC"[:len(pairs)]
    label=[tex(formatting) for _,formatting in pairs]
    prompt="、".join(f"{name}：{token}" for name,token in zip(names,label))
    correct="<".join(name for _,name in sorted(zip((x for x,_ in pairs),names)))
    opts=["<".join(p) for p in permutations(names)]
    return prompt,correct,opts


def generate(order,seed):
    if order in REFERENCE or skill_for(order) is None:
        raise ValueError("reviewed_reference_only")
    r=Random(seed)
    a,b,c=r.sample(range(2,8),3); n,t,k=r.sample(range(3,11),3)
    x,y,z=F(a,a+1),F(2,b+3),F(1,c+3)
    d,e=F(a,b+2),F(b,c+2)
    m1=-2-x; m2=1+y; m3=-1-z
    w1,w2,w3=mix(-2,a,a+1),mix(1,2,b+3),mix(-1,1,c+3)
    labels=[];kinds=[];options=[];ref=[];exprs=[]
    prev_a,prev_b=ft(x),ft(y)
    def compare_pair(left,right,lt,rt):
        return f"比較 {tex(lt)} 與 {tex(rt)}。",("<" if left<right else ">" if left>right else "=")
    if order==2:
        raw=[(2*a,2*(a+1)),(-3*b,3*(b+1)),(c,-(c+1)),(-2*(n+1),2*n)]
        stem="先判斷各式是否已是最簡分數，再各填一個最簡值。已最簡者照寫；負號可移至分數前。"
        stem+=" "+"、".join(f"({i}) {tex(frac(u,v))}" for i,(u,v) in enumerate(raw,1))+"。"
        values=[F(u,v) for u,v in raw];kinds=["reduced"]*4
        labels=[f"({i}) 最簡值" for i in range(1,5)]
    elif order in {3,5,6,32}:
        stem="比較下列各組數。"
        if order==3:
            groups=[([F(j,b+j) for j in (1,2,3)],[frac(j,b+j) for j in (1,2,3)]),
                    ([F(j,n*d+1) for j,d in ((2,3),(3,5),(5,9))],[frac(j,n*d+1) for j,d in ((2,3),(3,5),(5,9))])]
        elif order==5:
            groups=[([-F(2,a+2),-F(3,a+3)],[f"-{frac(2,a+2)}",f"-{frac(3,a+3)}"]),
                    ([-1-F(j,b+j) for j in (1,2,3)],[mix(-1,j,b+j) for j in (1,2,3)])]
        elif order==6:
            groups=[([-F(j,a+j) for j in (1,2,3)],[f"-{frac(j,a+j)}" for j in (1,2,3)]),
                    ([-2-F(2,b+4),-2-F(3,b+5)],[mix(-2,2,b+4),mix(-2,3,b+5)])]
        else:
            groups=[([-F(a,b+2),-F(a,b+4)],[f"-{frac(a,b+2)}",f"-{frac(a,b+4)}"]),
                    ([-1-x,-1-y,-2-z],[mix(-1,a,a+1),mix(-1,2,b+3),mix(-2,1,c+3)])]
        values=[]
        for index,(g,displays) in enumerate(groups,1):
            prompt,result,opts=rank_group(g,displays,r)
            stem+=f" ({index}) {prompt}。"
            labels.append(f"({index}) 由小到大")
            kinds.append("select");values.append(result);options.append(opts)
        ref=["同分母可比較分子；負數需要留意大小與絕對值的方向相反。"]
    elif order==4:
        w=F(a,a+2);v=F(a+1,a+3)
        wt,vt=frac(a,a+2),frac(a+1,a+3)
        if b%2:w,v,wt,vt=v,w,vt,wt
        stem,result=compare_pair(w,v,wt,vt)
        values=[result];kinds=["select"];options=[["<","=",">"]]
    elif order in {7,8}:
        denominator=2*n
        u,v=F(a,denominator),F(b,denominator)
        pu,pv=frac(a,denominator),frac(b,denominator)
        if order==7:
            exprs=[(f"(-{pu})+(-{pv})",-u-v),(f"(-{pu})-(-{pv})",-u+v)]
        else:
            exprs=[(f"(-{pu})+{pv}",-u+v),(f"{pu}-(-{pv})",u+v)]
    elif order in {9,10}:
        d1,d2,d3=2*n,2*n+2,2*n+4
        u,v,w=F(a,d1),F(b,d2),F(c,d3)
        pu,pv,pw=frac(a,d1),frac(b,d2),frac(c,d3)
        if order==9:
            exprs=[(f"(-{pu})-{pv}",-u-v),(f"{pu}-(-{pv})+(-{pw})",u+v-w)]
        else:
            exprs=[(f"(-{pu})+{pv}",-u+v),(f"{pu}-{pv}+(-{pw})",u-v-w)]
    elif order==11:
        exprs=[(f"{ft(x)}+({ft(-x)}-{ft(y)})",-y),
               (f"{ft(-d,True)}-({ft(-e)}+{ft(z)})",-d+e-z)]
    elif order==12:
        exprs=[(f"{ft(x)}+({ft(-y)}-{ft(z)})",x-y-z),
               (f"{ft(x)}-({ft(y)}-{ft(z)})",x-y+z)]
    elif order==13:
        exprs=[(f"({w1})+{w2}",m1+m2)]
    elif order==14:
        neg3=-3-z; neg5=-5-x
        exprs=[(f"{mix(-3,1,c+3)}-{mix(5,a,a+1)}",neg3+neg5),
               (f"({w1})+{w2}-({w3})",m1+m2-m3)]
    elif order==15:
        exprs=[(rf"{ft(-d,True)}\times {ft(e)}",-d*e),
               (rf"{ft(-x,True)}\times {ft(-y,True)}",x*y)]
    elif order==16:
        # Explicit cross-cancellation in both expressions.
        p,q,s,t0=r.sample((2,3,5,7,11,13),4)
        u,v=F(p*q,s*t0),F(s,p)
        left,right=-F(s*p,q),-F(q,t0*p)
        exprs=[(rf"{ft(u)}\times {ft(-v,True)}",-u*v),
               (rf"{ft(left,True)}\times {ft(right,True)}",left*right)]
    elif order in {17,18}:
        v=-r.choice((F(1,2),F(2,3),F(3,4)));count=4 if order==17 else 5
        middle=-y if order==17 else y
        first=rf"({w1})\times {ft(middle,True)}\times ({w3})"
        repeat=r"\times ".join([ft(v,True)]*count)
        exprs=[(first,m1*middle*m3),(repeat,v**count)]
    elif order==19:
        stem=f"依序寫出 {tex(w2)}、{tex(ft(-x))}、{tex(ft(-1-z))}、−1 的倒數。"
        values=[1/m2,-1/x,1/m3,-1]
        ref=["非零分數的倒數把分子與分母互換，負號不消失；先把帶分數化為假分數。"]
    elif order in {20,21}:
        u=x if order==20 else -x;v=m1 if order==20 else m2
        tail=z if order==20 else -z
        exprs=[(rf"{ft(u,True)}\div {ft(v,True)}",u/v),
               (rf"{ft(-x,True)}\div {ft(-y,True)}\div {ft(tail,True)}",(-x)/(-y)/tail)]
    elif order==22:
        dec=F(a,10)
        exprs=[(rf"{ft(x)}\div(-0.{a})\times {ft(-y,True)}-{ft(z)}",x/(-dec)*(-y)-z),
               (rf"{mix(3,a,a+1)}\times(-{t})-{mix(1,a,a+1)}\times(-{t})",-2*t)]
    elif order==23:
        decimal=F(10+a,10)
        common=9+F(1,b+3)
        multiplier=(b+3)*(n+4)
        exprs=[(rf"{ft(-x,True)}\times({ft(y)}+1.{a})\div {ft(-d,True)}",(-x)*(y+decimal)/(-d)),
               (rf"{mix(9,1,b+3)}\times {multiplier+t}+{mix(9,1,b+3)}\times(-{t})",common*multiplier)]
    elif order in {24,25}:
        vessel=10*n if order==24 else 50*n
        contents=10*a*b if order==24 else 100*a*b
        elapsed=a*2;duration=b*elapsed
        if order==24:
            lost=contents//b
            stem=f"貯水容器裝滿時共重 {vessel+contents} 公斤，等速排水需 {duration} 分鐘排完。排水 {elapsed} 分鐘後共重 {vessel+contents-lost} 公斤。空容器重多少？"
        else:
            consumed=F(a,a+1)
            contents=100*a*(a+1);lost=int(contents*consumed)
            stem=f"一瓶飲料連瓶重 {vessel+contents} 公克，喝掉飲料的 {tex(ft(consumed))} 後連瓶重 {vessel+contents-lost} 公克。空瓶重多少？"
        values=[vessel];labels=["空容器重量"]
        ref=[f"先用總重差 {lost} 求已排除的內容物，再依相同速度或喝掉的比例還原原內容物，最後從滿載總重扣掉。"]
    elif order==26:
        reduced=b%2==0
        u,v=(a,a+1) if reduced else (a*2,(a+1)*2)
        stem=f"{tex(frac(u,v))} 已經是最簡分數嗎？"
        values=["是" if reduced else "否"];kinds=["select"];options=[["是","否"]]
    elif order==27:
        first,second=(-F(a,b+2),-F(a,b+4))
        if b%2:first,second=second,first
        stem=f"{tex(f'{ft(first)}>{ft(second)}')} 這個式子成立嗎？"
        values=["是" if first>second else "否"];kinds=["select"];options=[["是","否"]]
    elif order==28:
        candidate=F(1)/m1 if a%2 else -2-F(a+1,a)
        stem=f"{tex(w1)} 的倒數為 {tex(ft(candidate))}，這個說法對嗎？"
        values=["是" if candidate==1/m1 else "否"];kinds=["select"];options=[["是","否"]]
    elif order==29:
        stem=f"同學說 {tex(frac(a,b)+'+'+frac(c,n)+'='+frac(str(a)+'+'+str(c),str(b)+'+'+str(n)))}。正確嗎？"
        values=["否"];kinds=["select"];options=[["是","否"]];ref=["異分母分數相加要先通分，不能分子、分母各相加。"]
    elif order==30:
        correct=a%2==0
        mixed=mix(1,a,a+1);numerator=2*a+1 if correct else a
        stem=f"{tex(mixed+'×'+frac(1,b)+'='+frac(str(numerator)+'×1',str(a+1)+'×'+str(b)))} 是否正確？"
        values=["是" if correct else "否"];kinds=["select"];options=[["是","否"]]
        ref=["把帶分數先化成假分數，再讓分子相乘、分母相乘。"]
    elif order==31:
        stem=f"將 {tex('-'+frac(2*a,2*(a+1)))} 與 {tex('-'+frac(3*(b+1),3*b))} 依序約成最簡分數。"
        values=[-x,-F(b+1,b)];kinds=["reduced","reduced"]
    elif order==33:
        u=3+x;v=1+y
        exprs=[(f"{ft(-x,True)}+{ft(y)}",-x+y),(f"{ft(-d,True)}-{ft(-e,True)}",-d+e),
               (f"({mix(3,a,a+1)}+{w2})-({mix(3,a,a+1)}-{w2})",2*v),
               (f"{mix(3,a,a+1)}-{w2}+{ft(-z,True)}",u-v-z)]
    elif order==34:
        factor=b+2;inc=(a+1)*(factor-1)
        stem=f"分數 {tex(frac(a,a+1))} 的分母增加 {inc}。若要維持原分數的值，分子要增加多少（不是問新分子）？"
        values=[a*(factor-1)];labels=["分子增加量"]
        ref=[f"分母變成原來的 {factor} 倍，分子也乘 {factor}；再扣回原分子。"]
    elif order==35:
        stem=f"依序寫出 {tex(ft(x))}、{tex(ft(-y))}、−{b}、{tex(w1)} 的倒數。"
        values=[1/x,-1/y,-F(1,b),1/m1]
    elif order==36:
        u=200+x; first=(a+1)*(n+25)+t; second=t
        exprs=[(rf"{ft(x)}\div({w1})\times {ft(y)}",x/m1*y),
               (rf"{ft(-x,True)}\div {ft(y)}\times({w3})",(-x)/y*m3),
               (rf"{t}-[(-{a*b})\div(-0.{a})-(-0.{a})\times {b}]",F(t)-10*b-F(a*b,10)),
               (rf"{mix(200,a,a+1)}\times {first}-{mix(200,a,a+1)}\times {second}",u*(first-second))]
    elif order==37:
        ratio=F(a,a+2); added=40*b*2
        final=F(added)/(1-ratio);previous=final*ratio
        stem=f"讀書角添購 {added} 本書後，添購前的本數相當於添購後的 {tex(ft(ratio))}。求添購前本數。"
        values=[previous];labels=["添購前本數"]
        ref=["增加的數量相當於添購後總量的 1−原先所占比例；先求添購後，再求之前。"]
    elif order==38:
        neg=-F(a+b,n);pos=F(a,n)
        stem_expr=rf"{ft(x)}-{ft(y)}\div[{ft(neg,True)}+{ft(pos)}]"
        step_a=rf"{ft(x)}-[{ft(y)}\div {ft(neg,True)}+{ft(y)}\div {ft(pos)}]"
        step_b=rf"{ft(x)}-{ft(y)}\div[{ft(neg-pos)}]"
        right=x-y/(neg+pos)
        stem_rows=[("原式",tex(stem_expr)),("甲",tex(step_a)),("乙",tex(step_b)),("作答","判斷這兩個步驟是否各與原式等值，並寫出原式的正確結果；計算步驟可在手寫區寫。")]
        stem="；".join(f"{label}：{body}" for label,body in stem_rows)
        values=["否","否",right];kinds=["select","select","numeric"];options=[["是","否"]]*2+[[]];labels=["甲","乙","正確結果"]
        ref=[f"甲：除數中的加法不能拆開。乙：正項應相加，不是相減；正確的括號值為 {tex(ft(neg+pos))}。"
             f"先算括號與除法，再減，正解是 {tex(ft(right))}。"]
    else:
        raise ValueError("unknown_source_position")
    if exprs:
        stem="依序求各式的值。"+"；".join(f"({i}) {tex(expression)}" for i,(expression,_) in enumerate(exprs,1))+"。"
        values=[value for _,value in exprs]
        ref=[f"({i}) {tex(expr+'='+ft(result))}" for i,(expr,result) in enumerate(exprs,1)]
    fields=[];answer={}
    for i,result in enumerate(values):
        key=f"part_{i+1}";kind=kinds[i] if kinds else "numeric"
        checker,eq={"numeric":("rational_checker","numeric_exact"),"reduced":("simplest_fraction_checker","simplest_fraction_exact"),
                    "select":("text_short_checker","normalized_string")}[kind]
        p=dict(key=key,label=labels[i] if labels else str(i+1),checker=checker,checker_key=checker,equivalence_type=eq)
        if kind=="select":p.update(input_type="select",choices=options[i])
        if order==2 and i==2:p["required_form"]="kx23_reduced_allow_signed_denominator"
        fields.append(p);answer[key]=str(result)
    result=dict(question=stem,question_text=stem,correct_answer=answer,answer=answer,
                answer_type="multi_part",presentation_mode="multiple_inputs",component_id=anchor(order),
                problem_type_id=f"junior_kx_23_src{order:02}",source_kind=stage(order),variation_available=True,
                handwriting_allowed=True,reference_solution=ref,
                answer_contract=dict(answer_type="multi_part",checker="multi_part_answer_checker",parts=fields))
    if order==38:
        result["stem_structure"]={"layout":"lines","items":[{"group_label":label+"：","text":body} for label,body in stem_rows]}
    return result


def build(*,seed,domain_operation,constraints=None):
    seed=SystemRandom().getrandbits(32) if seed is None else seed
    p=generate(OPERATIONS[domain_operation],seed)
    return {"domain_operation":domain_operation,"answer":p["correct_answer"],"givens":{"seed":seed}}


def validate(matrix):
    try:
        return build(seed=matrix["givens"]["seed"],domain_operation=matrix["domain_operation"])==matrix
    except (KeyError,TypeError,ValueError):
        return False


def adapt(matrix,*,domain_operation,**_):
    if matrix.get("domain_operation")!=domain_operation or not validate(matrix):
        raise ValueError("wrong_operation")
    return generate(OPERATIONS[domain_operation],matrix["givens"]["seed"])


def reviewed_order(row):
    from core.junior_kangxuan_originals import entry_for_junior_reviewed_row
    if (row.source_curriculum,row.source_volume,row.source_chapter,row.source_section)!=SCOPE:
        return None
    try:
        source=json.loads(row.notes or "{}")["question_anchor"]
        order=source["source_order"]
        if source["publisher"]=="kangxuan" and source["anchor_id"]==anchor(order) and row.skill_id==skill_for(order) and entry_for_junior_reviewed_row(row):
            return order
    except (KeyError,TypeError,ValueError):
        return None
    return None


def resolve_catalog(rows):
    matched={}
    for row in rows:
        order=reviewed_order(row)
        if order is None or order in matched:
            return {}
        matched[order]=row.id
    if set(matched)!=set(range(1,39)):
        return {}
    return {anchor(i):dict(textbook_example_id=matched[i],source_anchor_id=anchor(i),skill_id=skill_for(i),
           operation=f"junior_kx_23_src{i:02}" if i not in REFERENCE else None,
           stage=stage(i),worksheet_order=i-30 if i in ASSESSMENT else None,graded=i not in REFERENCE)
           for i in sorted(matched)}


from . import workbook_adapter as _workbook_adapter
WORKBOOK_OPERATIONS = dict(_workbook_adapter.BINDINGS)
_legacy_build, _legacy_validate, _legacy_adapt = build, validate, adapt
def build(*,seed,domain_operation,constraints=None):
    if domain_operation in WORKBOOK_OPERATIONS:return _workbook_adapter.build(seed=seed,domain_operation=domain_operation,constraints=constraints)
    return _legacy_build(seed=seed,domain_operation=domain_operation,constraints=constraints)
def validate(matrix):
    if matrix.get("domain_operation") in WORKBOOK_OPERATIONS:return _workbook_adapter.validate(matrix)
    return _legacy_validate(matrix)
def adapt(matrix,*,domain_operation,**kwargs):
    if domain_operation in WORKBOOK_OPERATIONS:return _workbook_adapter.adapt(matrix,domain_operation=domain_operation,**kwargs)
    return _legacy_adapt(matrix,domain_operation=domain_operation,**kwargs)
