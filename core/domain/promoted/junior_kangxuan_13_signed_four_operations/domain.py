"""Kangxuan 1-3 signed arithmetic variants; no textbook assets or text copied."""
from __future__ import annotations

import json
from random import Random, SystemRandom

DOMAIN_KEY="junior_high.kangxuan_13_signed_four_operations"
SCOPE=("junior_high","數學1上","1 整數的運算","1-3 整數的乘除與四則運算")
SKILLS=tuple("jh_數學1上_"+key for key in
             ("IntegerMultiplication","IntegerDivision","FourArithmeticOperationsOfIntegers"))
GROUPS=({1,2,3,4,5,22,23,29},{6,7,8,24,25,26,27},
        set(range(9,22))|{28,30,31})
EXAMPLES=dict(zip((1,3,6,9,11,13,15,17,20),range(1,10)))
ADVANCED={3,4,8,15,16,17,18,19,20,21,27}
ASSESSMENT={28,29,30,31}
OPERATIONS={f"junior_kx_13_src{i:02}":i for i in range(1,32)}


def skill_for(order):
    return next((skill for skill,orders in zip(SKILLS,GROUPS) if order in orders),None)


def mastery_for(order):
    return f"junior_kx_13_src{1 if order==2 else order:02}"


def anchor(order):
    if skill_for(order) is None:
        raise ValueError("bad_source_position")
    if order in ASSESSMENT:
        kind,num="exercise",order-27
    elif order in EXAMPLES:
        kind,num="example",EXAMPLES[order]
    else:
        kind,num="in_class_practice",order-sum(i<=order for i in EXAMPLES)
    return f"junior_high_math_jh_1_up_1-3_{kind}_{num:03}_{order:03}"


def stage(order):
    return "assessment" if order in ASSESSMENT else "advanced" if order in ADVANCED else "basic"


def _n(n):
    return f"(−{-n})" if n<0 else str(n)


def generate(order,seed):
    if skill_for(order) is None:
        raise ValueError("bad_source_position")
    rng=Random(seed if order!=2 else seed ^ 0x1320)
    a,b,c=rng.sample(range(2,10),3)
    n,t,k=rng.sample(range(11,41),3)
    opts=[];labels=[];ref=[];exprs=[]
    stem="計算下列各式。"
    if order in {1,2}:
        exprs=[(f"{a}×{b}",a*b),(f"{a}×{_n(-c)}",-a*c),
               (f"{_n(-b)}×{c}",-b*c),(f"{_n(-c)}×{_n(-a)}",a*c)]
    elif order==3:
        exprs=[(f"{_n(-5)}×{_n(-n)}×{_n(-2)}",-10*n),(f"{_n(-t)}×{_n(-125)}×8",1000*t)]
    elif order==4:
        exprs=[(f"{_n(-25)}×{_n(-n)}×4",100*n)]
    elif order in {5,29}:
        count=rng.randint(5,9) if order==5 else (20+a)
        stem=(f"判斷 { '×'.join(_n(-n-i) for i in range(count)) } 的乘積正負。" if order==5 else
              f"判斷 {_n(-b)}×{_n(-2*b)}×{_n(-3*b)}×⋯×{_n(-count*b)} 的乘積正負。")
        if order==5: stem+="可在手寫區寫判斷理由。"
        values=["正數" if count%2==0 else "負數"];opts=[["正數","負數"]]
        ref=[f"負因數有 {count} 個；個數為{'偶' if count%2==0 else '奇'}數，乘積是{values[0]}。"]
    elif order in {6,7}:
        m=(a if order==6 else n)*b
        exprs=[(f"{_n(-m)}÷{b}",-m//b)]
        p=t*c
        exprs.append((f"{_n(-p if order==6 else p)}÷{_n(-c)}",t if order==6 else -t))
    elif order==8:
        z=a*b*c
        stem=f"整數除法滿足 (1) 交換律、(2) 結合律嗎？可用 {z}、{b*c}、{c} 以及其他適當數字舉反例。"
        labels=["交換律","結合律"];values=["否","否"];opts=[["是","否"]]*2
        ref=[f"{z}÷{b*c}={a}，{b*c}÷{z}=1/{a}，兩者不同。",
             f"({z}÷{b*c})÷{c}={a}/{c}，{z}÷({b*c}÷{c})={a*c}，兩者不同。"]
    elif order==9:
        exprs=[(f"{_n(-a)}×{b*c}÷{_n(-c)}",a*b),
               (f"{n*b}÷{_n(-b)}×{c}",-n*c),(f"{t}+{a}×{_n(-b)}",t-a*b),
               (f"{a}×{n}−{t*c}÷{_n(-c)}",a*n+t)]
    elif order==10:
        exprs=[(f"{_n(-a)}×{_n(-b*c)}÷{c}",a*b),
               (f"{n*b}÷{_n(-b)}×{_n(-c)}",n*c),(f"{_n(-t)}−{_n(-a)}×{b}",-t+a*b),
               (f"{_n(-a)}×{n}+{_n(-t*c)}÷{c}",-a*n-t)]
    elif order==11:
        denominator=-a*b-c
        exprs=[(f"{_n(denominator*k)}÷[{_n(-a)}×{b}−{c}]",k)]
    elif order==12:
        exprs=[(f"[{_n(-a*c)}+{_n(-b*c)}]÷{_n(-c)}×{n}",(a+b)*n)]
    elif order==13:
        exprs=[(f"{_n(-a)}×{b}+|{_n(-c)}×{t}−{k}|",-a*b+c*t+k)]
    elif order==14:
        exprs=[(f"|{a}×{_n(-b*c)}−{n*c}|÷{c}×{_n(-t)}",-(a*b+n)*t)]
    elif order==15:
        exprs=[(f"{1000-n}×{_n(-a)}+{n}×{_n(-a)}",-1000*a),
               (f"{b}×{_n(-100-t)}−{b}×{_n(-t)}",-100*b)]
    elif order==16:
        exprs=[(f"{_n(-n)}×{100-t}+{_n(-n)}×{t}",-100*n),
               (f"{1000+k}×{_n(-t)}−{k}×{_n(-t)}",-1000*t)]
    elif order in (17,18):
        m=1000 if order==17 else 200
        l=1000 if order==17 else 400
        s=1 if order==17 else -1
        exprs=[(f"{m+s*a}×{_n(-n)}",-(m+s*a)*n),
               (f"{_n(-t)}×{l-s*b}",-t*(l-s*b))]
    elif order==19:
        num=b*c*(b+c)
        stem=(f"(1) ({a*c}+{b*c})÷{c} 等於 {a*c}÷{c}+{b*c}÷{c} 嗎？"
              "(2) 對整數 x、y、非零 z，(x+y)÷z=x÷z+y÷z 一定成立嗎？"
              f"(3) {num}÷({b}+{c}) 等於 {num}÷{b}+{num}÷{c} 嗎？"
              "(4) 若 y、z、y+z 皆非零，x÷(y+z)=x÷y+x÷z 一定成立嗎？")
        values=["是","是","否","否"];opts=[["是","否"]]*4
        ref=["(1) 和 (2) 除數相同，對分子各項可分開除。","(3) 先算括號，除數不同不能拆；(4) 不能把分母的和拆成兩項。"]
    elif order==20:
        even=a;odd=b
        stem=f"棋子從原點出發，骰出偶數向右 {c} 格，奇數向左 {n} 格。共擲 {even+odd} 次，其中 {even} 次為偶數。終點坐標是多少？"
        values=[even*c-odd*n];labels=["坐標"]
        ref=[f"奇數有 {odd} 次，向右合計 {even*c}，向左合計 {odd*n}，所以終點是 {values[0]}。"]
    elif order==21:
        win,loss,tie=a,-b,1
        aw,bw,tw=c,a,1+rng.randrange(3)
        stem=(f"兩人比賽猜拳，共 {aw+bw+tw} 局；甲贏 {aw} 局、乙贏 {bw} 局、平手 {tw} 局。"
              "依手寫區的計分表求兩人總分。")
        values=[aw*win+bw*loss+tw*tie,bw*win+aw*loss+tw*tie];labels=["甲的總分","乙的總分"]
        # All three rules are necessary given data; present them as an accessible,
        # generated table in the stem, never as a static source/answer image.
        table={"interaction_mode":"readonly","headers":["結果","分數"],"rows":[["贏",str(win)],["輸",str(loss)],["平手",str(tie)]]}
        stem=stem.replace("依手寫區的計分表","依計分表")
        ref=[f"甲按贏 {aw}、輸 {bw}、平 {tw} 次加總為 {values[0]}；乙交換贏、輸次數，得 {values[1]}。"]
    elif order==22:
        stem=f"同號的兩個非零整數相乘一定為正數嗎？例如可用 −{a} 與 −{b} 檢查。"
        values=["是"];opts=[["是","否"]]
    elif order==23:
        stem=f"異號的兩整數相乘一定為負數嗎？例如可用 {a} 與 −{b} 檢查。"
        values=["是"];opts=[["是","否"]]
    elif order==24:
        stem=f"0 除以任何非零整數，例如 {_n(-a)}，都等於 0 嗎？"
        values=["是"];opts=[["是","否"]]
    elif order==25:
        stem=f"「同號相除為負、異號相除為正」正確嗎？可用 {a*b} 除以 {b} 檢查。"
        values=["否"];opts=[["是","否"]]
    elif order==26:
        stem=f"「除法可交換」正確嗎？可先比較 {a*b}÷{b} 與 {b}÷{a*b}。"
        values=["否"];opts=[["是","否"]]
    elif order==27:
        numerator=a*b*(a+b)
        stem=f"等式 {numerator}÷({a}+{b})={numerator}÷{a}+{numerator}÷{b} 成立嗎？"
        values=["否"];opts=[["是","否"]]
        ref=[f"左式是 {a*b}，右式是 {(a+b)**2}；除數中的加法不能拆開。"]
    elif order==28:
        exprs=[(f"{_n(-125)}×{n}×{_n(-8)}",1000*n),
               (f"{n*b*c}÷{_n(-b)}÷{c}",-n),
               (f"{_n(-a*b)}÷{b}−{_n(-c*n)}÷{n}",c-a),
               (f"{_n(-k)}×{_n(-100-a)}+{_n(-k)}×{a}",100*k),
               (f"|{b}×(1−{n+1})|÷{_n(-b)}×2",-2*n),
               (f"{t}×{_n(-2000-a)}",-t*(2000+a))]
    elif order==30:
        total=20+a; unanswered=1+a%3; wrong=b
        attempted=total-unanswered
        correct=attempted-wrong
        stem=(f"測驗共 {total} 題，答對每題 {c} 分，答錯每題扣 {a} 分，空白不加不扣。"
              f"小安作答 {attempted} 題，其中 {correct} 題答對。求總分。")
        values=[correct*c-wrong*a];labels=["總分"]
        ref=[f"答錯 {attempted}−{correct}={wrong} 題，得分 {correct}×{c}−{wrong}×{a}={values[0]}。"]
    elif order==31:
        stem=(f"原式：{_n(-n)}−{a}×[{_n(-b)}−|−{c}|]。"
              f"甲第一步：{_n(-n-a)}×[{_n(-b)}−{c}]；"
              f"乙第一步：{_n(-n)}−{a}×[{_n(-b)}+{c}]。判斷兩人的第一步是否各與原式等值；再自行訂正。")
        values=["否","否"];opts=[["是","否"]]*2;labels=["甲","乙"]
        ref=[f"甲先減再乘，違反運算順序；乙把減正數寫成加正數。",
             f"應先把絕對值化成 {c}，括號為 {-b-c}，全式 {(-n)+a*(b+c)}。"]
    else:
        raise ValueError("bad_source_position")
    if exprs:
        stem+=" "+"；".join(f"({i}) {expr}" for i,(expr,_) in enumerate(exprs,1))+"。"
        values=[value for _,value in exprs]
        ref=[f"({i}) {expr} = {value}" for i,(expr,value) in enumerate(exprs,1)]
    parts=[];answers={}
    for i,value in enumerate(values):
        key=f"part_{i+1}"
        checker="text_short_checker" if opts else "rational_checker"
        part=dict(key=key,label=labels[i] if labels else str(i+1),checker=checker,checker_key=checker,
                  equivalence_type="normalized_string" if opts else "numeric_exact")
        if opts:
            part.update(input_type="select",choices=opts[i])
        parts.append(part);answers[key]=str(value)
    result=dict(question=stem,question_text=stem,correct_answer=answers,answer=answers,
                answer_type="multi_part",presentation_mode="multiple_inputs",component_id=anchor(order),
                problem_type_id=f"junior_kx_13_src{order:02}",handwriting_allowed=True,variation_available=True,
                answer_contract=dict(answer_type="multi_part",checker="multi_part_answer_checker",parts=parts),
                source_kind=stage(order),reference_solution=ref)
    if order==21:
        result["table_data"]=table
    return result


def build(*,seed,domain_operation,constraints=None):
    seed=SystemRandom().getrandbits(32) if seed is None else seed
    q=generate(OPERATIONS[domain_operation],seed)
    return {"domain_operation":domain_operation,"answer":q["correct_answer"],"givens":{"seed":seed}}


def validate(matrix):
    try:
        return build(seed=matrix["givens"]["seed"],domain_operation=matrix["domain_operation"])==matrix
    except (ValueError,KeyError,TypeError):
        return False


def adapt(matrix,*,domain_operation,**_):
    if matrix.get("domain_operation")!=domain_operation or not validate(matrix):
        raise ValueError("incorrect_matrix")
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
    except (ValueError,KeyError,TypeError):
        return None
    return None


def resolve_catalog(rows):
    mapped={}
    for row in rows:
        order=reviewed_order(row)
        if order is None or order in mapped:
            return {}
        mapped[order]=row.id
    if set(mapped)!=set(range(1,32)):
        return {}
    return {anchor(i):dict(textbook_example_id=mapped[i],source_anchor_id=anchor(i),skill_id=skill_for(i),
          operation=f"junior_kx_13_src{i:02}",mastery_type=mastery_for(i),stage=stage(i),
          worksheet_order=i-27 if i in ASSESSMENT else None,graded=True) for i in sorted(mapped)}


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
