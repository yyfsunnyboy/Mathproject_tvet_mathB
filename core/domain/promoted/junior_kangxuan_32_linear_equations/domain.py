"""Authored Kangxuan 3-2 one-variable linear equation variants.

Original sources are referenced by their reviewed anchor, never by a scratch id.
"""
from fractions import Fraction
from random import Random, SystemRandom
import json
from core.junior_kangxuan_23_candidate import frac, ft, tex

DOMAIN_KEY="junior_high.kangxuan_32_linear_equations"
SCOPE=("junior_high","數學1上","3 一元一次方程式","3-2 一元一次方程式")
SKILLS=tuple("jh_數學1上_"+s for s in ("FormulatingOneVariableLinearEquations","SolvingOneVariableLinearEquations"))
FORM={1,2,20,21,26}
EXAMPLES=dict(zip((1,4,6,8,10,12,14,16,18),range(1,10)))
ASSESSMENT=set(range(26,30))
ADVANCED=set(range(12,20))
OPERATIONS={f"junior_kx_32_src{i:02}":i for i in range(1,30)}

def skill_for(order):
    return (SKILLS[0] if order in FORM else SKILLS[1]) if order in range(1,30) else None

def anchor(order):
    if skill_for(order) is None: raise ValueError("unrecognized_source_position")
    if order in ASSESSMENT: kind,num="exercise",order-25
    elif order in EXAMPLES: kind,num="example",EXAMPLES[order]
    else: kind,num="in_class_practice",order-sum(i<=order for i in EXAMPLES)
    return f"junior_high_math_jh_1_up_3-2_{kind}_{num:03}_{order:03}"

def stage(order):
    return "assessment" if order in ASSESSMENT else "advanced" if order in ADVANCED else "basic"

# Mastery pairs that express the exact same linear-isolation operation.
# Distinct negative/zero/multi-layout, fractional or nested reasoning is retained.
def mastery_for(order):
    return f"junior_kx_32_src{order:02}"

def lin(a,b=0,var="x"):
    if a==0:return str(b)
    lead=var if a==1 else "-"+var if a==-1 else ft(a)+var
    return lead+("+"+ft(b) if b>0 else ft(b) if b<0 else "")

def add(a,b):
    return str(a)+("+"+str(b) if b>=0 else str(b))

def sgn(v):
    return str(v) if v>=0 else f"({v})"

def frac_x(a,b,d):
    return frac(lin(a,b),str(d))

def _contract(value,i,kind="number",choices=None,label=None):
    checker,eq=dict(number=("rational_checker","numeric_exact"),choice=("text_short_checker","normalized_string"),
                    equation=("linear_equation_equivalent_checker","linear_equation_equivalent"),
                    expression=("expression_equivalence_checker","algebraic_equivalent"))[kind]
    part=dict(key=f"part_{i}",label=label or str(i),checker=checker,checker_key=checker,equivalence_type=eq)
    if kind=="equation":part["required_form"]="junior_word_equation"
    if choices:part.update(input_type="select",choices=list(choices))
    return part

def generate(order,seed):
    if skill_for(order) is None:raise ValueError("unrecognized_source_position")
    r=Random(seed)
    a,b,c,d=r.sample(range(2,10),4)
    k=r.choice([i for i in range(-9,10) if i])
    h=r.choice([i for i in range(-7,8) if i])
    tasks=[];values=[];kinds=[];options=[];labels=[];ref=[]
    def eq(left,right,solution):
        tasks.append(left+"="+right);values.append(str(solution))
    def two_sides(sol,lcoef,rcoef,lconst,rconst=None):
        if rconst is None:rconst=(lcoef-rcoef)*sol+lconst
        return lin(lcoef,lconst),lin(rcoef,rconst)
    def yesno(statement,truth,reason):
        nonlocal stem
        stem=statement+"這個說法是否正確？"
        values.append("是" if truth else "否");kinds.append("choice");options.append(["是","否"]);ref.append(reason)
    stem=""
    if order==1:
        q=r.randint(3,9); price=r.randint(12,48); other=r.randint(25,100)
        total=q*price+other
        stem=f"文具店買了 {q} 本相同筆記本，每本 x 元，另買了 {other} 元的筆。共付 {total} 元。依題意列出一元一次方程式，不必求 x。"
        values=[f"{q}x+{other}={total}"];kinds=["equation"]
        ref=["相同筆記本的總價加上筆的總價等於付款金額。"]
    elif order==2:
        m=r.choice((2,3,4));young=r.randint(7,13);extra=r.randint(2,7);old=m*young+extra
        stem=f"姊姊的年齡是弟弟的 {m} 倍多 {extra} 歲。若弟弟今年 y 歲，(1) 姊姊年齡用 y 表示為何？(2) 若姊姊今年 {old} 歲，列出一元一次方程式，不必求 y。"
        values=[f"{m}y+{extra}",f"{m}y+{extra}={old}"];kinds=["expression","equation"];labels=["(1) 代數式","(2) 方程式"]
        ref=[f"姊姊是 {m}y+{extra} 歲，代入已知的年齡列式。"]
    elif order==3:
        coef=r.choice((-a,a));rhs=coef*k+b
        picks=[k,k+c,k-d];r.shuffle(picks)
        stem=f"檢驗選項中的各數，哪一個是方程式 {tex(lin(coef,b)+'='+str(rhs))} 的解？"
        values=[str(k)];kinds=["choice"];options=[[str(i) for i in picks]]
        ref=[f"x={k} 代入，兩側同為 {rhs}。"]
    elif order==4:
        eq(lin(1,-a),str(abs(k)-a),abs(k))
    elif order==5:
        z=0
        eq(lin(1,-a),str(z-a),z);eq(f"-{c}+x",str(h-c),h)
    elif order==6:
        eq(str(abs(k)+a),lin(1,a),abs(k))
    elif order==7:
        eq(str(-b+c),lin(1,c),-b);eq(lin(1,d),str(h+d),h)
    elif order==8:
        eq(frac("x",str(a)),str(k),a*k)
    elif order==9:
        eq(frac("x",str(-a)),str(-b),a*b);eq(frac("x",str(c)),str(-d),-c*d)
    elif order==10:
        eq(f"x×{a}",str(a*k),k)
    elif order==11:
        eq(lin(-a),str(-a*k),k);f=Fraction(b,c*a)
        eq(lin(-a),ft(-a*f),f)
    elif order==12:
        u,v=max(a,b),min(a,b);root=abs(k)
        eq(lin(u),lin(v,(u-v)*root),root)
    elif order==13:
        u,v=min(a,b),max(a,b)
        eq(lin(u),lin(v,(u-v)*k),k);eq(lin(-c),lin(d,(-c-d)*h),h)
    elif order==14:
        L,R=two_sides(k,a,b,c);eq(L,R,k)
    elif order==15:
        L,R=two_sides(k,a,b,-c);eq(L,R,k)
        eq(f"{d}- {a}x",lin(-b,d+(-a+b)*h),h)
    elif order==16:
        # a(x-b)=C-c(x-d), then nested bracket with genuine fractional result.
        rhs=a*(k-b)+c*(k-d)
        eq(f"{a}({lin(1,-b)})",f"{rhs}-{c}({lin(1,-d)})",k)
        n=r.choice((2,3));p=r.randint(2,6);u=r.choice((2,3,4,6))
        rhs=n*p+1
        sol=Fraction(1,n*u)
        eq(f"{n}[{p}({lin(-1,1)})+{p+u}x]",str(rhs),sol)
    elif order==17:
        z=0 if r.randrange(2) else h
        eq(lin(a,-b),f"{(a+1)*z-b+c}-({lin(1,c)})",z)
        eq(f"-{a}[{b}({lin(1,-c)})-{b-1}x]",str(-a*(k-b*c)),k)
    elif order==18:
        # Fraction coefficients on both sides, then a negative grouped quotient.
        den=a*b;rhs=Fraction(k,a)+Fraction(k,b)
        eq(frac("x",str(a)),ft(rhs)+"-"+frac("x",str(b)),k)
        # c/d coefficient and (x-b)/a; ensure slope not zero.
        coef=Fraction(c,d)-Fraction(1,a)
        if coef==0:c+=1
        sol=Fraction(k)
        rhs=Fraction(c,d)*sol-Fraction(sol-b,a)
        eq(frac(lin(c),str(d))+"-"+frac_x(1,-b,a),ft(rhs),sol)
    elif order==19:
        den=r.choice((6,8,9,12,18)); a=r.choice((2,3)); d=r.choice(tuple(x for x in (2,3,4,6) if den%x==0))
        sol=Fraction(a*r.choice(tuple(x for x in range(1,den) if (a*x)%den)),den)
        const=Fraction(1,d)
        rhs=sol/a-const+sol
        eq(frac("x",str(a))+"-"+ft(const),ft(rhs)+"-x",sol)
        if a==d:d=2*a
        rhs=Fraction(k-b,a)-Fraction(k+c,d)
        eq(frac_x(1,-b,a),frac_x(1,c,d)+("+"+ft(rhs) if rhs>=0 else ft(rhs)),k)
    elif order==20:
        valid=bool(r.randrange(2));s=lin(-1,a)
        word=s+("=0" if valid else "")
        yesno(f"「{tex(word)} 是一元一次方程式」。",valid,"一元一次方程式須有等號，且未知數最高次為一次。")
    elif order==21:
        valid=bool(r.randrange(2));sign=r.choice((-1,1));rhs=k+sign*a
        stmt=lin(1,sign*a if valid else -sign*a)+"="+str(rhs)
        yesno(f"「比 x {'大' if sign>0 else '小'} {a} 的數是 {rhs}，可列出 {tex(stmt)}」。",valid,"比較多或少的數量要依題意加或減。")
    elif order==22:
        valid=bool(r.randrange(2));test=k if valid else k+1
        yesno(f"「x={test} 是 {tex(lin(a,b)+'='+str(a*k+b))} 的解」。",valid,"將測試的 x 代入，只有兩側相等時才是解。")
    elif order==23:
        valid=bool(r.randrange(2));rhs=a*k+b
        yesno(f"「{tex(lin(a,b)+'='+str(rhs))} 用等量減法公理可化成 {tex(lin(a)+'='+str(rhs)+('-' if valid else '+')+str(b))}」。",valid,"兩邊同減同一個數，等式仍成立。")
    elif order==24:
        valid=bool(r.randrange(2));condition=f"c={a}" if valid else "c=0"
        yesno(f"「若 {condition} 且 ac=bc，則 a=b」。",valid,"只有 c 非零才能將兩邊同除 c；c=0 時兩側恆為零。")
    elif order==25:
        valid=bool(r.randrange(2))
        right=f"{b}÷{a}" if valid else f"{a}÷{b}"
        yesno(f"「若 {a}x={b}，則 x={right}」。",valid,"等式兩邊同除 x 的非零係數。")
    elif order==26:
        year=r.randint(2,5);ratio=r.choice((3,4,5));kid=r.randint(10,13)
        parent=ratio*(kid-year)+year
        while not 18<=parent-kid or parent>65:
            year=r.randint(2,5);ratio=r.choice((3,4,5));kid=r.randint(10,13)
            parent=ratio*(kid-year)+year
        correct=f"{parent}-{year}={ratio}(x-{year})"
        choices=[correct,f"{parent}={ratio}x",f"{parent}-{year}={ratio}x-{year}",f"{parent}+{year}={ratio}(x+{year})"]
        r.shuffle(choices)
        stem=f"姐姐的年齡為 x 歲，家長今年 {parent} 歲。{year} 年前家長的年齡是姐姐的 {ratio} 倍。下列何者正確列出方程式？"
        stem+="；".join(f"{L}. {tex(v)}" for L,v in zip("ABCD",choices))+"。"
        values=["ABCD"[choices.index(correct)]];kinds=["choice"];options=[list("ABCD")];ref=[tex(correct)]
    elif order==27:
        correct=f"{lin(a,b)}={lin(c,(a-c)*k+b)}"
        choices=[correct,f"{lin(a,b)}={lin(c,(a-c)*k+b+1)}",f"{lin(c,-d)}={c*k-d+2}",f"{lin(-b,c)}={-b*k+c-1}"]
        r.shuffle(choices)
        stem=f"x={k} 是下列哪一方程式的解？"+"；".join(f"{L}. {tex(v)}" for L,v in zip("ABCD",choices))+"。"
        values=["ABCD"[choices.index(correct)]];kinds=["choice"];options=[list("ABCD")];ref=["逐一代入，只有此式左右值相等。"]
    elif order==28:
        l,u=two_sides(k,a,-b,-c);eq(l,u,k)
        # distributed negative sign
        adj=a*(b-h)-c*(h+d)
        eq(f"{a}({lin(-1,b)})",f"{c}({lin(1,d)})"+(f"+{adj}" if adj>0 else str(adj) if adj<0 else ""),h)
        # nested brackets and opposite signs
        eq(f"{d}-[{lin(a)}-({lin(1,b)})]",str(d-((a-1)*k-b)),k)
        sol=Fraction(-b,a+c)
        # Deliberately rational answer from fractional linear coefficients.
        rhs=Fraction(a*sol+b,c)+Fraction(d*sol-a,b)
        eq(frac_x(a,b,c)+"+"+frac_x(d,-a,b),ft(rhs),sol)
        # include actual zero solution of an equation with mixed integer/fraction.
        eq(lin(1,-b),frac_x(a if a!=2 else 3,-2*b,2),0)
        rhs=Fraction(c*k-a,2)-Fraction(k+b,3)
        eq(frac_x(c,-a,2)+"-"+frac_x(1,b,3),ft(rhs),k)
    elif order==29:
        # Both displayed first transformations are independently checkable.
        a=r.randint(1,6);b=r.randint(-4,5);c=r.randint(1,4)
        root=2*b+6*c-3*a
        original=frac_x(1,a,2)+"="+frac_x(1,b,3)+"+"+str(c)
        left=f"3({lin(1,a)})"
        wrong=left+"="+f"2({lin(1,b)})+"+str(c)
        right=left+"="+f"2({lin(1,b)})+"+str(6*c)
        stem=f"解 {tex(original)}。甲第一步寫 {tex(wrong)}，乙第一步寫 {tex(right)}。判斷兩個步驟是否正確，並填入正確的 x。可在手寫區訂正。"
        values=["否","是",str(root)];kinds=["choice","choice","number"];options=[["是","否"],["是","否"],[]];labels=["甲","乙","x"]
        ref=[f"兩邊同乘 6，右邊常數也須同乘 6：{tex(right)}；移項後 x={root}。"]
    if tasks:
        stem="解下列一元一次方程式（每一式填入 x 的值）。"+"；".join(f"({i}) {tex(t)}" for i,t in enumerate(tasks,1))+"。"
        if order==28:
            stem="解下列一元一次方程式（每一式填入 x 的值）。"+"\n"+"\n".join(f"({i}) {tex(t)}" for i,t in enumerate(tasks,1))
        ref=[f"({i}) x={answer}，代回原式驗算同值。" for i,answer in enumerate(values,1)]
        if order in {4,6,12}:stem+=" 在手寫區驗算。"
    if not kinds:kinds=["number"]*len(values)
    if not options:options=[[]]*len(values)
    p=[_contract(val,i,kind,opt,labels[i-1] if labels else None) for i,(val,kind,opt) in enumerate(zip(values,kinds,options),1)]
    ans={part["key"]:str(v) for part,v in zip(p,values)}
    return dict(question_text=stem,question=stem,correct_answer=ans,answer=ans,answer_type="multi_part",
                presentation_mode="multiple_inputs",component_id=anchor(order),problem_type_id=f"junior_kx_32_src{order:02}",
                source_kind=stage(order),variation_available=True,handwriting_allowed=True,reference_solution=ref,
                answer_contract=dict(answer_type="multi_part",checker="multi_part_answer_checker",parts=p))

def build(*,seed,domain_operation,constraints=None):
    seed=SystemRandom().getrandbits(32) if seed is None else seed
    p=generate(OPERATIONS[domain_operation],seed)
    return {"domain_operation":domain_operation,"answer":p["correct_answer"],"givens":{"seed":seed}}

def validate(matrix):
    try:return build(seed=matrix["givens"]["seed"],domain_operation=matrix["domain_operation"])==matrix
    except (KeyError,TypeError,ValueError):return False

def adapt(matrix,*,domain_operation,**_):
    if matrix.get("domain_operation")!=domain_operation or not validate(matrix):raise ValueError("wrong_operation")
    return generate(OPERATIONS[domain_operation],matrix["givens"]["seed"])

def reviewed_order(row):
    from core.junior_kangxuan_originals import entry_for_junior_reviewed_row
    if (row.source_curriculum,row.source_volume,row.source_chapter,row.source_section)!=SCOPE:return None
    try:
        source=json.loads(row.notes or "{}")["question_anchor"];order=source["source_order"]
        if source["publisher"]=="kangxuan" and source["anchor_id"]==anchor(order) and row.skill_id==skill_for(order) and entry_for_junior_reviewed_row(row):return order
    except (KeyError,TypeError,ValueError):return None
    return None

def resolve_catalog(rows):
    matched={}
    for row in rows:
        order=reviewed_order(row)
        if order is None or order in matched:return {}
        matched[order]=row.id
    if set(matched)!=set(range(1,30)):return {}
    return {anchor(i):dict(textbook_example_id=matched[i],source_anchor_id=anchor(i),skill_id=skill_for(i),
           operation=f"junior_kx_32_src{i:02}",mastery_type=mastery_for(i),stage=stage(i),
           worksheet_order=i-25 if i in ASSESSMENT else None,graded=True)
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
