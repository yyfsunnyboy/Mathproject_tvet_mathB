"""Kangxuan 1-4 authored variants for integer powers and normalized scientific form."""
from __future__ import annotations

from decimal import Decimal
from fractions import Fraction
import json
from random import Random, SystemRandom

DOMAIN_KEY="junior_high.kangxuan_14_power_and_scientific_notation"
SCOPE=("junior_high","數學1上","1 整數的運算","1-4 指數記法與科學記號")
SKILLS=tuple("jh_數學1上_"+name for name in ("IntegerExponentiation","PowersOfTen","ScientificNotation"))
GROUPS=({1,2,3,4,5,6,7,8,17,18,22,23,27},{9,19,24},
        set(range(10,17))|{20,21,25,26})
EXAMPLES=dict(zip((2,4,7,10,13,15),range(1,7)))
ADVANCED={7,8,13,14,15,16}
ASSESSMENT=set(range(22,28))
OPERATIONS={f"junior_kx_14_src{i:02}":i for i in range(1,28)}


def skill_for(order):
    return next((skill for skill,orders in zip(SKILLS,GROUPS) if order in orders),None)


def mastery_for(order):
    canonical={3:2,5:4,11:10,14:13}.get(order,order)
    return f"junior_kx_14_src{canonical:02}"


def anchor(order):
    if skill_for(order) is None:
        raise ValueError("unrecognized_source_position")
    if order in ASSESSMENT:
        kind,num="exercise",order-21
    elif order in EXAMPLES:
        kind,num="example",EXAMPLES[order]
    else:
        kind,num="in_class_practice",order-sum(i<=order for i in EXAMPLES)
    return f"junior_high_math_jh_1_up_1-4_{kind}_{num:03}_{order:03}"


def stage(order):
    return "assessment" if order in ASSESSMENT else "advanced" if order in ADVANCED else "basic"


def _tex(text):
    return r"\("+str(text)+r"\)"


def _plain_decimal(text):
    return format(Decimal(text),"f")


def _choice(stem,choices,rng,*,order,ref):
    rng.shuffle(choices)
    issued=[{"label":chr(65+i),"text":text} for i,(text,_) in enumerate(choices)]
    answer=[choice["label"] for choice,(_,valid) in zip(issued,choices) if valid]
    mode="multi_choice" if order==24 else "single_choice"
    if order!=24:
        answer=answer[0]
    return dict(question_text=stem,question=stem,answer=answer,correct_answer=answer,
                choices=issued,answer_type=mode,presentation_mode=mode,
                checker="choice_label_checker",equivalence="choice_label",
                answer_contract=dict(answer_type=mode,checker="choice_label_checker"),
                component_id=anchor(order),problem_type_id=f"junior_kx_14_src{order:02}",
                source_kind="assessment",variation_available=True,reference_solution=ref)


def generate(order,seed):
    if skill_for(order) is None:
        raise ValueError("unknown_source_position")
    rng=Random(seed if order not in {3,5,11,14} else seed ^ order*1237)
    a,b=rng.sample(range(2,9),2)
    e,n=rng.sample(range(3,10),2)
    kinds=[];labels=[];ref=[];opts=[];exprs=[]
    stem="計算下列各式。"
    if order==1:
        stem=f"將 {'×'.join([str(a)]*(3+a%3))} 和 {'×'.join([f'(−{b})']*(4+b%2))} 各寫成單一底數的冪次，不要算成整數。"
        values=[f"{a}^{3+a%3}",f"(-{b})^{4+b%2}"];kinds=["power","power"]
        labels=["第一式的冪次","第二式的冪次"]
        ref=["重複相乘的因數是底數；因數的個數是指數。整個負數作底數時要括起來。"]
    elif order in {2,3,4,5}:
        exp={2:2,3:4,4:3,5:5}[order]
        exprs=[(f"{a}^{exp}",a**exp),(f"(-{a})^{exp}",(-a)**exp),(f"-{a}^{exp}",-a**exp)]
    elif order==6:
        stem=f"分別求：若指數是偶數（例如 {2*a}），{_tex('(-1)^n')} 的值；若指數是奇數（例如 {2*b+1}），{_tex('(-1)^n')} 的值。"
        values=[1,-1];labels=["偶數指數","奇數指數"]
    elif order==7:
        exprs=[(rf"(-{a}^2)\div {a}-{b}^3",-a-b**3),
               (rf"{n}-{b}^2\times[{e}+(-{a}^2)]",n-b*b*(e-a*a))]
    elif order==8:
        divisor=a*a-b
        while divisor==0:
            b+=1;divisor=a*a-b
        exprs=[(rf"[-(-{a})^2+{b}]\div {divisor}",-1),
               (rf"(-{n}^2)-(-{e*a*a})\div(-{a})^2",-n*n+e)]
    elif order==9:
        d=e; f=n
        stem=(f"(1) 將 {_tex(f'10^{{-{d}}}')} 各寫成最簡分數與小數。"
              f"(2) 將 {_plain_decimal(Decimal(1).scaleb(-f))} 寫成倒數：先填分母，再填分母為 10 的冪時的指數，最後填直接寫成 10 的冪時的指數。")
        values=[str(Fraction(1,10**d)),_plain_decimal(Decimal(1).scaleb(-d)),10**f,f,-f]
        labels=["(1) 最簡分數","(1) 小數","(2) 分母","(2) 分母的指數","(2) 直接寫成冪的指數"]
        kinds=["fraction","decimal","numeric","numeric","numeric"]
        ref=[f"(1) 數值是 1/{10**d}，也就是 {_plain_decimal(Decimal(1).scaleb(-d))}。",
             f"(2) 分母為 {10**f}=10^{f}；直接寫為 10^-{f}。"]
    elif order in {10,11,12,25}:
        m1=Decimal(a)+Decimal(b).scaleb(-1)
        m2=Decimal(b)+Decimal(a*10+b).scaleb(-2)
        good_unit=Decimal(e).scaleb(-7)
        if order==12:
            number=_plain_decimal(good_unit)
            stem=f"某微粒直徑約 {number} 公尺。以科學記號表示這個長度（單位仍用公尺）。"
            values=[f"{e}*10^-7"];kinds=["science"]
        else:
            integer=_plain_decimal(m1.scaleb(e))
            decimal=_plain_decimal(m2.scaleb(-n))
            fraction=rf"\frac{{{b}}}{{{10**(e+1)}}}"
            stem=f"把 (1) {integer}、(2) {decimal}、(3) {_tex(fraction)} 依序寫成科學記號。"
            values=[f"{m1}*10^{e}",f"{m2}*10^-{n}",f"{b}*10^-{e+1}"];kinds=["science"]*3
        ref=["係數要至少為 1 且小於 10；再用整數指數補回移動的小數點位數。"]
    elif order in {13,14}:
        m=Decimal(a)+Decimal(b).scaleb(-1)
        stem=(f"(1) {_tex(f'{m}×10^{e}')} 展開後，整數部分有幾位？"
              f"(2) {_tex(f'{b}.3×10^{{-{n}}}')} 展開後，小數點右方第幾位才有第一個非零數字？")
        values=[e+1,n];labels=["整數部分位數","首個非零小數位"]
        ref=[f"科學記號的係數整數部分只有 1 位，所以前者有 {e+1} 位；後者第一個非零數字在第 {n} 個小數位。"]
    elif order in {15,16,26}:
        u,v=Decimal(f"{a}.2"),Decimal(f"{b}.3")
        if order==15:
            comparisons=[(u,e,v,e-1),(v,-n,u,-n-1)]
        elif order==16:
            comparisons=[(u,e,v,e),(u,-n,v,-n-1)]
        else:
            comparisons=[(u,e,v,e),(u,e+1,v,e),(v,-n,u,-n),(u,-n-1,v,-n)]
        def notation(m,p): return _tex(f"{m}×10^{{{p}}}")
        stem="每欄比較一組數。"+"；".join(f"({i}) {notation(m,p)} 和 {notation(q,r)}" for i,(m,p,q,r) in enumerate(comparisons,1))+"。"
        lhs=[m.scaleb(p) for m,p,_,_ in comparisons]
        rhs=[m.scaleb(p) for _,_,m,p in comparisons]
        values=["<" if x<y else ">" if x>y else "=" for x,y in zip(lhs,rhs)]
        opts=[["<","=",">"]]*len(values)
        ref=["先比 10 的指數；指數相同時再比較係數。"]
    elif order==17:
        expression="×".join([f"(-{a})"]*4)
        stem=f"等式 {_tex(expression+'=-'+str(a)+'^4')} 是否成立？";values=["否"];opts=[["是","否"]]
    elif order==18:
        p=2+(a%3)*2
        stem=f"{_tex(f'-{a}^{p}')} 和 {_tex(f'(-{a})^{p}')} 相等嗎？";values=["否"];opts=[["是","否"]]
    elif order==19:
        stem=f"{_tex(f'10^{{-{e}}}')} 是負數嗎？";values=["否"];opts=[["是","否"]]
        ref=["負指數表示倒數，不是改變正負。"]
    elif order==20:
        stem=f"對標準科學記號 {_tex(f'{a}.3×10^{e}') } 而言，整數部分是否有 {e+1} 位？一般正整數指數也同樣適用嗎？"
        values=["是"];opts=[["是","否"]];ref=["係數的整數部分只有一位，向右移動 n 位後共有 n+1 位。"]
    elif order==21:
        stem=f"將標準科學記號 {_tex(f'{a}.2×10^{{-{e}}}')} 展開時，小數點後第 {e} 位是否為第一個非零數字？"
        values=["是"];opts=[["是","否"]]
    elif order==22:
        product=lambda n: "×".join([f"(-{a})"]*n)
        expressions=[(_tex("+".join([f"(-{a})"]*5)+f"=(-{a})^5"),False),
                     (_tex(product(4)+f"=-{a}^4"),False),
                     (_tex(product(3)+f"=-{a}^3"),True),
                     (_tex(f"-({a}×{a})=(-{a})^2"),False)]
        return _choice("下列哪一個等式成立？",expressions,rng,order=order,
                       ref=["負因數的個數是奇數時，乘積為負；乘法次數才決定指數。"])
    elif order==23:
        div=b+1
        exprs=[(f"-{a}^2+(-{b})^3-(-1)^4",-a*a-b**3-1),
               (rf"(-{a*div})^2-{a*div}^2\div[{b}+(-1)^2]^2",(a*div)**2-a*a)]
    elif order==24:
        decimals=[_plain_decimal(Decimal(1).scaleb(-e)),_plain_decimal(Decimal(1).scaleb(-(e+1)))]
        choices=[(decimals[0],True),(decimals[1],False),(_tex(rf"\frac{{1}}{{{10**(e-1)}}}"),False),
                 (_tex(rf"\frac{{1}}{{{10**e}}}"),True)]
        return _choice(f"勾選所有等於 {_tex(f'10^{{-{e}}}')} 的數。",choices,rng,order=order,
                       ref=[f"10 的 −{e} 次方是 1/{10**e}，也等於 {decimals[0]}。"])
    elif order==27:
        # Select a bracket value excluding accidental numeric equality with
        # either deliberately invalid first step.
        possible=[d for d in range(2,7) if 2*a-2*a*(b*b+d-2*b)!=a*a*(1-d)]
        par=b*b+rng.choice(possible)
        exponent=rf"{a}^2-(-{a})^2\times({par}-{b}^2)"
        step_a=rf"{2*a}-{2*a}\times({par}-{2*b})"
        step_b=rf"{a}^2+{a}^2\times({par}-{b}^2)"
        stem=(f"原式：{_tex(exponent)}。兩位同學的第一步分別是甲：{_tex(step_a)}；乙：{_tex(step_b)}。"
              "請分別判斷兩個第一步是否正確，並在手寫區訂正。")
        values=["否","否"];opts=[["是","否"]]*2;labels=["甲","乙"]
        ref=[f"甲：平方是底數自己乘自己，不是乘以 2；乙：括號={par-b*b} 且乘積為正，原式是減去。",
             f"正確結果：{a*a}−{a*a}×{par-b*b}={a*a*(1-par+b*b)}。"]
    else:
        raise ValueError("unknown_source_position")
    if exprs:
        stem+=" "+"；".join(f"({i}) {_tex(expr)}" for i,(expr,_) in enumerate(exprs,1))+"。"
        values=[value for _,value in exprs]
        ref=[f"({i}) {_tex(expr+'='+str(value))}" for i,(expr,value) in enumerate(exprs,1)]
    parts=[];answers={}
    contracts={"numeric":("rational_checker","numeric_exact",None),
               "power":("expression_equivalence_checker","expression_equivalence","integer_power_notation"),
               "science":("expression_equivalence_checker","expression_equivalence","scientific_notation"),
               "fraction":("simplest_fraction_checker","simplest_fraction_exact",None),
               "decimal":("repeating_decimal_checker","decimal_expansion_exact",None),
               "select":("text_short_checker","normalized_string",None)}
    for i,value in enumerate(values):
        key=f"part_{i+1}";kind="select" if opts else kinds[i] if kinds else "numeric"
        checker,equivalence,required=contracts[kind]
        part=dict(key=key,label=labels[i] if labels else str(i+1),checker=checker,checker_key=checker,equivalence_type=equivalence)
        if required: part["required_form"]=required
        if opts: part.update(input_type="select",choices=opts[i])
        parts.append(part);answers[key]=str(value)
    return dict(question_text=stem,question=stem,correct_answer=answers,answer=answers,
                answer_type="multi_part",presentation_mode="multiple_inputs",component_id=anchor(order),
                problem_type_id=f"junior_kx_14_src{order:02}",source_kind=stage(order),variation_available=True,
                reference_solution=ref,handwriting_allowed=True,
                answer_contract=dict(answer_type="multi_part",checker="multi_part_answer_checker",parts=parts))


def build(*,seed,domain_operation,constraints=None):
    seed=SystemRandom().getrandbits(32) if seed is None else seed
    q=generate(OPERATIONS[domain_operation],seed)
    return {"domain_operation":domain_operation,"answer":q["correct_answer"],"givens":{"seed":seed}}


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
        src=json.loads(row.notes or "{}")["question_anchor"]
        order=src["source_order"]
        if src["publisher"]=="kangxuan" and src["anchor_id"]==anchor(order) and row.skill_id==skill_for(order) and entry_for_junior_reviewed_row(row):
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
    if set(matched)!=set(range(1,28)):
        return {}
    return {anchor(i):dict(textbook_example_id=matched[i],source_anchor_id=anchor(i),skill_id=skill_for(i),
           operation=f"junior_kx_14_src{i:02}",mastery_type=mastery_for(i),stage=stage(i),
           worksheet_order=i-21 if i in ASSESSMENT else None,graded=True) for i in sorted(matched)}


# Reviewed workbook extension. Legacy API remains unchanged for textbook operations.
from . import chapter1_gencode_adapter, section_gencode_adapter
_WB_MODULES = (chapter1_gencode_adapter, section_gencode_adapter,)
WORKBOOK_OPERATIONS = {op: module for module in _WB_MODULES for op in module.OPERATIONS}
_legacy_build, _legacy_validate, _legacy_adapt = build, validate, adapt

def build(*,seed,domain_operation,constraints=None):
    module=WORKBOOK_OPERATIONS.get(domain_operation)
    if module is not None:return module.build(seed=seed,domain_operation=domain_operation,constraints=constraints)
    return _legacy_build(seed=seed,domain_operation=domain_operation,constraints=constraints)
def validate(matrix):
    module=WORKBOOK_OPERATIONS.get(matrix.get("domain_operation"))
    return module.validate(matrix) if module is not None else _legacy_validate(matrix)
def adapt(matrix,*,domain_operation,**kwargs):
    module=WORKBOOK_OPERATIONS.get(domain_operation)
    if module is not None:return module.adapt(matrix,domain_operation=domain_operation,**kwargs)
    return _legacy_adapt(matrix,domain_operation=domain_operation,**kwargs)
