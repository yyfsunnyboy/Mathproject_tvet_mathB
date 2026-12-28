"""Authored 2-4 powers and exponent-law variants for Kangxuan reviewed sources."""
from fractions import Fraction
from random import Random,SystemRandom
import json
from core.junior_kangxuan_23_candidate import frac,ft,tex

DOMAIN_KEY="junior_high.kangxuan_24_exponent_laws"
SCOPE=("junior_high","數學1上","2 分數的運算","2-4 指數律")
SKILLS=tuple("jh_數學1上_"+n for n in ("PowerOfNumbers","LawsOfExponents"))
GROUPS=(set(range(1,10))|{21,22,23,26,27,30},set(range(10,21))|{24,25,28,29})
EXAMPLES=dict(zip((1,3,6,8,10,12,14,16,19),range(1,10)))
REFERENCE={18}
ADVANCED={5,8,9,19,20}
ASSESSMENT=set(range(26,31))
OPERATIONS={f"junior_kx_24_src{i:02}":i for i in range(1,31) if i not in REFERENCE}


def skill_for(order):
    return next((skill for skill,orders in zip(SKILLS,GROUPS) if order in orders),None)


def anchor(order):
    if skill_for(order) is None:
        raise ValueError("unrecognized_source_position")
    if order in ASSESSMENT:
        kind,num="exercise",order-25
    elif order in EXAMPLES:
        kind,num="example",EXAMPLES[order]
    else:
        kind,num="in_class_practice",order-sum(i<=order for i in EXAMPLES)
    return f"junior_high_math_jh_1_up_2-4_{kind}_{num:03}_{order:03}"


def stage(order):
    return "reference" if order in REFERENCE else "assessment" if order in ASSESSMENT else "advanced" if order in ADVANCED else "basic"


def _pw(base,e):
    return rf"{base}^{{{e}}}"


def _boxed(base):
    return _pw(base,r"\square")


def _fraction_power(n,d,e,prefix=""):
    return prefix+_pw(f"({frac(n,d)})",e)


def _claim(text,valid):
    return f"{tex(text)} 是否成立？", ["是" if valid else "否"], [["是","否"]]


def generate(order,seed):
    if order in REFERENCE or skill_for(order) is None:
        raise ValueError("reviewed_reference_only")
    rng=Random(seed)
    a,b,c=rng.sample(range(2,8),3);p,q=rng.sample(range(2,8),2)
    small=Fraction(a,a+2);large=Fraction(b+1,b)
    x,y=f"({ft(small)})",f"({ft(large)})"
    nx,ny=f"({ft(-small)})",f"({ft(-large)})"
    opts=[];labels=[];exprs=[];ref=[]
    stem=""
    if order in {1,2,26}:
        e1=2*a+1 if order==1 else 2*a; e2=2*b+1
        bottom=-b if order==2 else b+3
        n1=f"({a})" if a<0 else str(a)
        d1=f"({bottom})" if bottom<0 else str(bottom)
        left=_fraction_power(a,bottom,e1)
        right=frac(_boxed(n1),_boxed(d1))
        f2=_fraction_power(-c,c+3,e2)
        n2=f"(-{c})" if order!=26 else str(c)
        f2_right=("-" if order==26 else "")+frac(_boxed(n2),_boxed(str(c+3)))
        stem=f"依分數的乘方規則，將原分子、原分母各寫成對應的冪；底數不改。填出指數。(1) {tex(left+'='+right)}；(2) {tex(f2+'='+f2_right)}。"
        values=[e1,e1,e2,e2];labels=["(1) 分子指數","(1) 分母指數","(2) 分子指數","(2) 分母指數"]
        if order==26:
            stem+=f" (3) {tex(_boxed(ny)+'=1')}。";values.append(0);labels.append("(3) 指數")
        ref=["分數的分子及分母要各自乘方；括號內的負號屬於底數。"]
        if order==26:ref.append("非零數的零次方等於 1。")
    elif order in {3,4,5,27}:
        if order==3:
            specs=[(x,p,q,small),(f"1.{a}",p,q,Fraction(10+a,10))]
        elif order==4:
            specs=[(f"0.{a}",p,q,Fraction(a,10)),(y,p,q,large)]
        elif order==5:
            high=f"1.0{a}";low=f"0.9{b}"
            specs=[(high,10*p,10*q,Fraction(100+a,100)),(low,10*p,10*q,Fraction(90+b,100))]
        else:
            specs=[(x,10+p,11+p,small),(f"2.{a}",30+q,31+q,Fraction(20+a,10))]
        comps=[]
        for i,(base,u,v,numeric) in enumerate(specs):
            if (a+i)%2: u,v=v,u
            comps.append((_pw(base,u),_pw(base,v),numeric**u,numeric**v))
        if order==5:
            comps.append((_pw(high,10*a),_pw(low,10*b),Fraction(100+a,100)**(10*a),Fraction(90+b,100)**(10*b)))
        stem="比較同一小題的兩數，不必逐次將高次方乘開。"
        stem+="；".join(f"({i}) {tex(lhs)} 與 {tex(rhs)}" for i,(lhs,rhs,_,_) in enumerate(comps,1))+"。"
        values=["<" if lhs<rhs else ">" for _,_,lhs,rhs in comps];opts=[["<","=",">"]]*len(comps)
        ref=["底數大於 1 時，次方隨指數上升；底數介於 0 與 1 時相反。兩類的正次方也分別在 1 的兩側。"]
    elif order in {6,7}:
        d=2+a%2
        w=rng.choice([v for v in (3,4,5) if v!=d])
        u=rng.choice([v for v in (2,3,5) if v!=d])
        view=lambda v:f"({ft(v)})"
        if order==6:
            a1=-Fraction(1,d);b1=-Fraction(d,w)
            a2=-Fraction(u,d);b2=Fraction(u,d*d)
            e1,e2,e3=3,2,4
        else:
            a1=Fraction(1,d*d);b1=-Fraction(d,w)
            a2=Fraction(u,d);b2=-Fraction(u,d*d)
            e1,e2,e3=2,3,3
        exprs=[(rf"{_pw(view(a1),e1)}\times {_pw(view(b1),e2)}",a1**e1*b1**e2),
               (rf"{_pw(view(a2),e3)}\div {_pw(view(b2),2)}",a2**e3/b2**2)]
    elif order==8:
        d=2+a%2; base=Fraction(-1,d); extra=Fraction(1+b%3,d); value=f"({ft(base)})"
        exprs=[(rf"[{d*d}\times {_pw(value,2)}+{ft(extra)}]\div {_pw(value,3)}",(1+extra)/base**3)]
    elif order==9:
        d=2+a%2;s=3+b%3;t0=2+c%2
        left=f"({ft(-Fraction(1,d))})";middle=f"({ft(-Fraction(1,s))})";right=f"({ft(-Fraction(1,t0))})"
        exprs=[(rf"{_pw(left,3)}\times {d**3}+{_pw(middle,2)}\div {_pw(right,2)}",-1+Fraction(t0,s)**2)]
    elif order in {10,11,12,13,14,15}:
        left_int=f"(-{a})" if order in {11,12,13,15} else str(a)
        base=(nx if order in {11,13,15} else y if order==14 else x)
        e1=p+q;e2=q
        if order in {10,11}:
            first=rf"{_pw(left_int,p)}\times {_pw(left_int,q)}"; second=rf"{_pw(base,q)}\times {_pw(base,p+1)}"
            values=[p+q,p+q+1]
            ref=["底數相同相乘時，底數不變，指數相加。"]
        elif order in {12,13}:
            first=rf"{_pw(left_int,e1)}\div {_pw(left_int,e2)}";second=rf"{_pw(base,e1+1)}\div {_pw(base,e2)}"
            values=[p,p+1]
            ref=["同一個非零底數相除時，分子指數減去分母指數。"]
        else:
            first=_pw(f"({_pw(left_int,p)})",q);second=_pw(f"({_pw(base,p+1)})",q)
            values=[p*q,(p+1)*q]
            ref=["冪的冪，將內外指數相乘。"]
        stem=f"填出等號右側的指數。(1) {tex(first+'='+_boxed(left_int))}；(2) {tex(second+'='+_boxed(base))}。"
    elif order in {16,17}:
        u=f"(-{b})" if order==17 else str(b)
        v=nx if order==17 else x
        first=rf"{_pw(f'({a}×{u})',p)}={_boxed(str(a))}×{_boxed(u)}"
        second=rf"{_pw(f'({v}×{y})',q)}={_boxed(v)}×{_boxed(y)}"
        stem=f"依積的乘方規則，把原來各因數分別寫成冪。不另改換底數，依序填四格。(1) {tex(first)}；(2) {tex(second)}。"
        values=[p,p,q,q];labels=["(1) 左因數","(1) 右因數","(2) 左因數","(2) 右因數"]
        ref=["積的冪等於每一個因數各自取同一個指數。"]
    elif order==19:
        u=Fraction(-2*a,b);v=Fraction(b,a);s=p+q
        exprs=[(rf"({a}^2×5)^{{2}}\div(5^2)^{{1}}",a**4),
               (rf"{_pw(f'({ft(u)})',s)}\times {_pw(f'({ft(v)})',s)}\div {_pw('(-2)',q)}",(-2)**p)]
    elif order==20:
        target=Fraction(3+a%3,2+a%3)
        u=-Fraction(2*(3+a%3),2+a%3+1);v=target/u
        leftover=2+b%2; common=3+c%2; integer=rng.choice((2,3))
        left=f"({ft(u)})";right=f"({ft(v)})";target_tex=f"({ft(target)})"
        exprs=[(rf"{integer}^{{{leftover+common}}}×{integer}^{common}\div({integer}^{common})^2",integer**leftover),
               (rf"{_pw(left,leftover+common)}\times {_pw(right,leftover+common)}\div {_pw(target_tex,common)}",target**leftover)]
    elif order==21:
        correct=a%2==0
        t1=_fraction_power(a,b+4,p)
        t2=frac(_pw(str(a),p if correct else p+1),_pw(str(b+4),p))
        stem,values,opts=_claim(t1+"="+t2,correct)
    elif order==22:
        lhs,rhs=(_pw(y,p),_pw(y,q))
        stem,values,opts=_claim(lhs+"<"+rhs,p<q)
    elif order==23:
        correct=b%2==0
        stem,values,opts=_claim(_pw(x,p)+(("<1") if correct else (">1")),correct)
    elif order==24:
        u=p+1
        stem,values,opts=_claim(_pw(f"({_pw(str(a),u)})",q)+"="+_pw(str(a),f"{u}+{q}"),False)
        ref=["這是冪的冪，真正的指數是相乘。"]
    elif order==25:
        wrong=rf"{_pw(f'({a}×{b})',f'{p}+{q}')}={_pw(str(a),p)}×{_pw(str(b),q)}"
        stem,values,opts=_claim(wrong,False)
        ref=["括號的每個因數都要取相同指數，不是把外面的指數分給兩個因數。"]
    elif order==28:
        s1=rf"{_pw(nx,p)}×{_pw(nx,q)}={_boxed(nx)}"
        s2=rf"{_pw(ny,p+1)}\div {ny}={_boxed(ny)}"
        s3=rf"{_pw(f'({_pw(nx,p)})',q)}={_boxed(nx)}"
        s4=rf"{_pw(f'({x}×{y})',q)}={_boxed(x)}×{_boxed(y)}"
        stem="依各式對應的指數律填空，不更換底數；最後兩格是把原積改寫為兩因數各自的乘方。"+"；".join(f"({i}) {tex(expr)}" for i,expr in enumerate((s1,s2,s3,s4),1))+"。"
        values=[p+q,p,p*q,q,q];labels=["(1) 指數","(2) 指數","(3) 指數","(4) 左因數","(4) 右因數"]
    elif order==29:
        k=2*a
        u=Fraction(k*b,c);v=-Fraction(c,b)
        d=-k if a%2 else -k//2
        exprs=[(rf"{_pw(f'({ft(u)})',p)}\times {_pw(f'({ft(v)})',p)}\div {_pw(f'({d})',p)}",
                (u*v/d)**p)]
        ref=["先合併相同指數的積，再消去同底數商；相同且非零時為 1。"]
    elif order==30:
        a,b=rng.choice(((2,3),(2,4),(2,5),(3,4)))
        e=rng.choice((4,6))
        source=rf"{_pw(f'(-{a})',e)}×(-{_pw(str(b),e)})"
        a_step=_pw(f"[(-{a})×(-{b})]",e)
        b_step=rf"{_pw(str(a),e)}×{_pw(str(b),e)}"
        stem=f"原式：{tex(source)}。甲先把它改寫成 {tex(a_step)}；乙改寫成 {tex(b_step)}。判斷兩種改寫是否各與原式等值，並填出原式的結果；訂正步驟可在手寫區寫。"
        values=["否","否",-(a*b)**e];opts=[["是","否"],["是","否"],[]];labels=["甲","乙","正確結果"]
        ref=[f"第二個因數是先乘方再取負，並非負底數平方；乙漏掉同一個負號。正解 {-(a*b)**e}。"]
    else:
        raise ValueError("unimplemented_source_position")
    if exprs:
        values=[v for _,v in exprs]
        stem="依序求值。"+"；".join(f"({i}) {tex(expr)}" for i,(expr,_) in enumerate(exprs,1))+"。"
        if not ref:ref=[f"({i}) {tex(expr+'='+ft(v))}" for i,(expr,v) in enumerate(exprs,1)]
    parts=[];answers={}
    for i,value in enumerate(values):
        key=f"part_{i+1}"
        checker,eq=("text_short_checker","normalized_string") if opts and opts[i] else ("rational_checker","numeric_exact")
        part=dict(key=key,label=labels[i] if labels else str(i+1),checker=checker,checker_key=checker,equivalence_type=eq)
        if opts and opts[i]:part.update(input_type="select",choices=opts[i])
        parts.append(part);answers[key]=str(value)
    return dict(question_text=stem,question=stem,correct_answer=answers,answer=answers,answer_type="multi_part",
                presentation_mode="multiple_inputs",component_id=anchor(order),problem_type_id=f"junior_kx_24_src{order:02}",
                source_kind=stage(order),variation_available=True,handwriting_allowed=True,reference_solution=ref,
                answer_contract=dict(answer_type="multi_part",checker="multi_part_answer_checker",parts=parts))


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
    if set(matched)!=set(range(1,31)):
        return {}
    return {anchor(i):dict(textbook_example_id=matched[i],source_anchor_id=anchor(i),skill_id=skill_for(i),
           operation=f"junior_kx_24_src{i:02}" if i not in REFERENCE else None,
           stage=stage(i),worksheet_order=i-25 if i in ASSESSMENT else None,graded=i not in REFERENCE)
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
