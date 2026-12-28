"""Authored 3-1 linear-expression practice for reviewed Kangxuan sources."""
from fractions import Fraction as F
from random import Random,SystemRandom
import json
from core.junior_kangxuan_23_candidate import frac,ft,tex

DOMAIN_KEY="junior_high.kangxuan_31_linear_expressions"
SCOPE=("junior_high","數學1上","3 一元一次方程式","3-1 代數式的化簡")
SKILLS=tuple("jh_數學1上_"+name for name in (
    "RepresentingQuantitiesWithAlgebraicExpressions","EvaluatingAlgebraicExpressions",
    "OperationsOfLinearExpressionsInOneVariable"))
GROUPS=(set(range(3,13))|{34,35,39},{13,14,15,16,36,40},set(range(17,34))|{37,38,41,42,43})
EXAMPLES=dict(zip((6,9,11,13,15,17,19,21,23,25,27,29,32),range(1,14)))
REFERENCE={30}
ADVANCED={15,16,27,28,29,31,32,33}
ASSESSMENT=set(range(39,44))
OPERATIONS={f"junior_kx_31_src{i:02}":i for i in range(3,44) if i not in REFERENCE}


def skill_for(order):
    return next((skill for skill,orders in zip(SKILLS,GROUPS) if order in orders),None)


def anchor(order):
    if skill_for(order) is None:
        raise ValueError("unrecognized_source_position")
    if order in ASSESSMENT:
        kind,num="exercise",order-38
    elif order in EXAMPLES:
        kind,num="example",EXAMPLES[order]
    else:
        kind,num="in_class_practice",order-sum(i<=order for i in EXAMPLES)
    return f"junior_high_math_jh_1_up_3-1_{kind}_{num:03}_{order:03}"


def stage(order):
    return "reference" if order in REFERENCE else "assessment" if order in ASSESSMENT else "advanced" if order in ADVANCED else "basic"


def mastery_for(order):
    # Negating the same four sign combinations in example and class drill
    # is one mastery type; both native operations and original sources remain.
    return f"junior_kx_31_src{23 if order==24 else order:02}"


def linear(coef,const=0,var="x"):
    a,b=F(coef),F(const)
    if not a:return str(b)
    num=var if a.numerator==1 else f"-{var}" if a.numerator==-1 else f"{a.numerator}{var}"
    first=num if a.denominator==1 else f"{num}/{a.denominator}"
    return first+(f"{int(b):+d}" if b.denominator==1 else ("+" if b>0 else "-")+str(abs(b))) if b else first


def _lin(coef,const=0,var="x"):
    a,b=F(coef),F(const)
    if not a:return ft(b)
    first=var if a==1 else f"-{var}" if a==-1 else f"{ft(a)}{var}"
    return first+("+" if b>0 else "-")+ft(abs(b)) if b else first


def _select_match(displayed,answer_expressions,var,choices,rng):
    c=list(choices)
    rng.shuffle(c)
    table_rows=[[chr(65+i),tex(_lin(*params,var))] for i,params in enumerate(c)]
    ids=[chr(65+c.index(p)) for p in answer_expressions]
    return table_rows, ids


def generate(order,seed):
    if order in REFERENCE or skill_for(order) is None:
        raise ValueError("reviewed_reference_only")
    r=Random(seed)
    a,b,c=r.sample(range(2,9),3);p,q,t=r.sample(range(3,14),3)
    n=r.randrange(21,80)
    labels=[];kinds=[];opts=[];ref=[];exprs=[];table=None
    stem=""
    if order==3:
        stem=(f"(1) 原味飲料 a 元，加料貴 {p} 元，求加料價。(2) 一份果汁 b 元，比茶貴 {q} 元，求茶價。"
              f"(3) 每天讀 {a} 頁，讀 x 天共幾頁？(4) 每枝筆 {t} 元，花 y 元可買幾枝？")
        values=[linear(1,p,"a"),linear(1,-q,"b"),linear(a,0,"x"),linear(F(1,t),0,"y")]
        kinds=["expression"]*4
    elif order==4:
        m,d=F(10+a,b),F(10+b,10)
        forms=[rf"{a}\times x",r"(-1)\times y",rf"1.{b}\times a",rf"(-1.{b})\times b",
               rf"y\times(-{p})",rf"a\times{ft(m)}"]
        stem="依序簡記下列式子。"+"；".join(f"({i}) {tex(s)}" for i,s in enumerate(forms,1))+"。"
        values=[linear(a),linear(-1,0,"y"),linear(d,0,"a"),linear(-d,0,"b"),linear(-p,0,"y"),linear(m,0,"a")]
        kinds=["expanded"]*6
    elif order==5:
        targets=[(F(1,a),0),(-F(1,a),0),(1,0),(-1,0),(-F(a,a+1),0)]
        alternatives=[(F(-a),0),(-F(a+1,a),0)]
        table_rows,values=_select_match([],targets,"x",targets+alternatives,r)
        forms=[rf"x\div {a}",rf"x\div(-{a})",r"x\div1",r"x\div(-1)",rf"x\div({ft(-F(a+1,a))})"]
        stem="為每一小題選出同樣意思的簡記式。"+"；".join(f"({i}) {tex(expr)}" for i,expr in enumerate(forms,1))+"。"
        table=dict(interaction_mode="readonly",headers=["選項","簡記式"],rows=table_rows)
        labels=[f"({i}) 選項" for i in range(1,6)];opts=[[k for k,_ in table_rows]]*5;kinds=["select"]*5
    elif order in {6,7,39}:
        if order==6:
            exprs=[(rf"x\times(-{a})-{p}",-a,-p,"x"),
                   (rf"y\div({ft(-F(a,b))})+{q}",-F(b,a),q,"y")]
        elif order==7:
            exprs=[(rf"y\times{p}+{b}.9",p,F(10*b+9,10),"y"),
                   (rf"{n}+x\div{frac(1,a)}",a,n,"x")]
        else:
            exprs=[(rf"x\times(-{a})",-a,0,"x"),
                   (rf"(-{a}.5)\times b+{b}.2",-F(2*a+1,2),F(10*b+2,10),"b"),
                   (rf"x\times{c}+(-{q})",c,-q,"x"),
                   (rf"z\div{frac(a,b)}-{frac(c,a)}",F(b,a),-F(c,a),"z")]
    elif order==8:
        targets=[(1,a),(b,c)];choices=[(1,-a),(b,-c),*targets]
        table_rows,values=_select_match([],targets,"x",choices,r)
        stem=f"選出與各敘述意思相同的式子。 (1) 比 x 大 {a} 的數。 (2) 比 x 的 {b} 倍大 {c} 的數。"
        table=dict(interaction_mode="readonly",headers=["選項","代數式"],rows=table_rows)
        opts=[[key for key,_ in table_rows]]*2;kinds=["select"]*2
    elif order==9:
        stem=f"(1) 甲箱重 x 公斤，乙箱比甲箱重量的 {a} 倍多 {p} 公斤，求乙箱重量。 (2) 鉛筆 y 元，另一款每枝比它貴 {q} 元，買 {b} 枝需多少元？"
        values=[linear(a,p),linear(b,b*q,"y")];kinds=["expression"]*2
    elif order==10:
        stem=f"(1) 短繩長 y 公分，長繩長是短繩的 {a} 倍少 {p} 公分，求長繩長度。 (2) 一杯飲品 c 元，自備杯每杯折 {q} 元，{b} 人各買一杯需多少元？"
        values=[linear(a,-p,"y"),linear(b,-b*q,"c")];kinds=["expression"]*2
    elif order==11:
        stem=f"(1) 正方形周長 x，求邊長。 (2) 一場遊戲有 y 個代幣，另加 {a} 個後，剛好平均分給 {b} 人。每人分幾個？"
        values=[linear(F(1,4)),linear(F(1,b),F(a,b),"y")];kinds=["expression"]*2
    elif order==12:
        stem=f"(1) 長方形面積 b，寬 {a}，求長。 (2) {b} 枝同價筆共 x 元，買一枝後剩 {q} 元，求原有多少錢？"
        values=[linear(F(1,a),0,"b"),linear(F(1,b),q)];kinds=["expression"]*2
    elif order==13:
        u=-F(b,10);v=F(1,c);w=-a
        e0=_lin(-a);e1=_lin(-F(b,c),p)
        stem=f"(1) x={a} 時求 {tex(e0)}；(2) x=−0.{b} 時求 {tex(e0)}；(3) x={tex(ft(v))} 時求 {tex(e1)}；(4) x={w} 時求 {tex(e1)}。"
        values=[-a*a,-a*u,p-F(b,c)*v,p-F(b,c)*w]
    elif order in {14,40}:
        if order==14:
            x=[F(a),F(-b),F(10+c,10)]
            x_text=[str(a),str(-b),f"1.{c}"]
            funcs=[(2,-p),(-F(a,b),q)]
        else:
            x=[F(a),F(-b),-F(1,c)];x_text=[str(a),str(-b),tex(ft(x[-1]))]
            funcs=[(-F(1,p),0),(a,-q)]
        values=[aa*v+bb for aa,bb in funcs for v in x]
        rows=[[tex(_lin(aa,bb)),"","",""] for aa,bb in funcs]
        blanks=[dict(row=i,col=j+1,field_key=f"part_{i*3+j+1}",input_type="fraction",label=f"第{i+1}列、第{j+1}欄")
                for i in range(2) for j in range(3)]
        table=dict(type="table_fill",headers=["代數式 ｜ x"]+x_text,rows=rows,blank_cells=blanks,
                   answer_order=[x["field_key"] for x in blanks])
        labels=[x["label"] for x in blanks]
        stem="把每欄的 x 值代入每列的代數式，填出六格結果。"
        ref=["直接把每欄的 x 代入各列；遇到負數時先用括號包起來。"]
    elif order==15:
        coefficient=F(a,a+2);base=10*(a+2)*(p+10)
        stem=f"商品原價 x 元，優惠價為 {tex(_lin(coefficient,-b))} 元。當原價為 {base} 元，應付多少元？"
        values=[coefficient*base-b]
    elif order==16:
        u=150+10*(a%3);v=u+10*(1+b%2);n=70+10*(n%3)
        stem=f"某身高換算練習的公式為 {tex(f'0.7(x-{n})')}，其中 x 是身高（公分）。身高依序是 {u}、{v} 公分時，公式的值各是多少？"
        values=[F(7,10)*(u-n),F(7,10)*(v-n)]
    elif order==17:
        exprs=[(rf"(-{a})\times({b}x)",-a*b,0,"x"),
               (rf"(-{c}x)\div{frac(a,b)}",-F(c*b,a),0,"x")]
    elif order==18:
        exprs=[(rf"({ft(-F(b,c))}x)\times(-{a})",F(a*b,c),0,"x"),
               (rf"{b}x\div(-{frac(a,c)})",-F(b*c,a),0,"x"),
               (rf"({ft(-F(a,b))}x)\div({ft(-F(b,c))})",F(a*c,b*b),0,"x")]
    elif order in {19,20}:
        u,v=F(a,b),F(c,a)
        if order==19:
            exprs=[(f"-{a}x+{b}x",b-a,0,"x"),(f"{c}x-(-{b}x)",c+b,0,"x"),
                   (f"{p}x-x",p-1,0,"x"),(f"{ft(u)}x-{ft(v)}x",u-v,0,"x")]
        else:
            exprs=[(f"-{a}x+{b}x",b-a,0,"x"),(f"(-x)+(-{b}x)",-1-b,0,"x"),
                   (f"(-{c}x)-(-{b}x)",b-c,0,"x"),(f"{ft(u)}x+(-{ft(v)}x)",u-v,0,"x")]
    elif order==21:
        exprs=[(f"{a}x+{p}+{b}x+{q}",a+b,p+q,"x"),(f"{a}y-{p}-{b}y-{q}",a-b,-p-q,"y")]
    elif order==22:
        exprs=[(f"{a}x-{p}-{b}x+{q}",a-b,q-p,"x"),(f"-{a}a+{p}-{b}a-{q}",-a-b,p-q,"a"),
               (f"x-{p}+{b}x-{q}",b+1,-p-q,"x"),(f"-{a}a+{p}+{b}a+{q}",b-a,p+q,"a")]
    elif order in {23,24}:
        params=[(1 if order==23 else c,p),(a,-q),(-b,p),(-c,-q)]
        exprs=[(f"-({_lin(x,y)})",-x,-y,"x") for x,y in params]
    elif order in {25,26}:
        params=[(1,p),(-b,-q)] if order==25 else [(-a,-p),(1,-q)]
        exprs=[(rf"({_lin(x,y)})\times(-{k})",-k*x,-k*y,"x")
               for (x,y),k in zip(params,(a,b))]
    elif order==27:
        exprs=[(f"-{a}({b}x-{p})+{c}(-x-{q})",-a*b-c,a*p-c*q,"x"),
               (f"{n}x-{a}[{b}x-({c}x-{p})]",n-a*b+a*c,-a*p,"x")]
    elif order==28:
        exprs=[(f"-{a}(x-{p})-{b}(x+{q})",-a-b,a*p-b*q,"x"),
               (f"{n}x-{a}[{b}x-(-{c}x+{p})]",n-a*(b+c),a*p,"x")]
    elif order in {29,31}:
        d,e=((6,10),(4,6),(6,8),(8,12))[t%4]
        if order==29:
            stem=f"化簡 {tex(frac('x-'+str(a),d)+'-'+frac('x-'+str(b),e))}。"
            values=[linear(F(1,d)-F(1,e),-F(a,d)+F(b,e))]
        else:
            stem=f"化簡 {tex(frac(str(a)+'x-'+str(p),d)+'+'+frac(str(b)+'x+'+str(q),e))}。"
            values=[linear(F(a,d)+F(b,e),-F(p,d)+F(q,e))]
        kinds=["expression"]
        ref=["通分時分子每一項都要乘同一個倍數；最後合併 x 項與常數。可用單一分式或等價的分開寫法。"]
    elif order==32:
        advanced_cost=10*p
        total=a+b
        stem=f"甲款點心每份 x 元，乙款每份比它貴 {advanced_cost} 元。買甲款 {a} 份及乙款 {b} 份。求總價；若由 {total} 人平攤，再求每人價錢。都用 x 表示。兩式都須化簡。"
        values=[linear(a+b,b*advanced_cost),linear(1,F(b*advanced_cost,total))]
        kinds=["expanded","expanded"];labels=["總價","每人分攤"]
    elif order==33:
        small_coin, big_coin=r.choice(((5,10),(10,20),(1,5)))
        big_count=t
        stem=f"盒內的 {small_coin} 元和 {big_coin} 元硬幣合計 x 枚，其中 {big_coin} 元硬幣有 {big_count} 枚。求 {small_coin} 元硬幣數、總值、以及用所有錢買 {b} 個同價商品的單價。第 (2)、(3) 小題須化簡。"
        values=[linear(1,-big_count),linear(small_coin,(big_coin-small_coin)*big_count),
                linear(F(small_coin,b),F((big_coin-small_coin)*big_count,b))]
        kinds=["expression","expanded","expanded"];labels=["小面額硬幣數","總金額","單價"]
    elif order==34:
        stem=tex(rf"{a}\times x={a}x")+" 這個簡記是否正確？"
        values=["是"];kinds=["select"];opts=[["是","否"]]
    elif order==35:
        stem=tex(rf"x\div(-{a})=x(-{a})")+" 這個簡記是否正確？"
        values=["否"];kinds=["select"];opts=[["是","否"]]
    elif order==36:
        stem=f"當 x={a} 時，{tex(f'-{b}x')} 的值是 −{b}{a}。此說法正確嗎？"
        values=["否"];kinds=["select"];opts=[["是","否"]]
    elif order==37:
        stem=f"{tex(f'{a}x-{p}+{b}x-{q}={a+b}x-{p+q}')} 是否成立？"
        values=["是"];kinds=["select"];opts=[["是","否"]]
    elif order==38:
        stem=tex(rf"(x+{p})\times(-{a})=x-{a*p}")+" 是否成立？"
        values=["否"];kinds=["select"];opts=[["是","否"]]
    elif order==41:
        d,e=3+p%4,7+q%3
        z1=frac(f"y-{a}",d);z2=frac(f"{b}y+{c}",e)
        exprs=[(rf"{a}x\times(-{b})",-a*b,0,"x"),
               (rf"({ft(-F(a,b))}x)\div({ft(-F(c,p))})",F(a*p,b*c),0,"x"),
               (f"-{ft(F(a,b))}a+{ft(F(c,p))}a",-F(a,b)+F(c,p),0,"a"),
               (f"{p}a-{q}+(-{a}a)+{t}",p-a,t-q,"a"),
               (f"y+{p}-({a}y-{q})",1-a,p+q,"y"),
               (f"{a}(-x+{b})-{b}(-{c}x-{p})",-a+b*c,a*b+b*p,"x"),
               (f"{a}y+{b}[{q}-{ft(F(1,c))}({c}y-{p})]",a-b,b*(q+F(p,c)),"y"),
               (f"{z1}-{z2}+1",F(1,d)-F(b,e),1-F(a,d)-F(c,e),"y")]
    elif order==42:
        people=r.choice((5,10,20,25));bills=r.randint(3,8)
        stem=f"{people} 位同學平均分攤費用，共付 x 張千元鈔與 {bills} 張百元鈔。每人付多少元？用 x 表示。答案須化簡。"
        values=[linear(F(1000,people),F(100*bills,people))];kinds=["expanded"];labels=["每人平均"]
    elif order==43:
        m,n0=2+a%2,4+b%2
        f0=frac(f"x+{p}",m)+"-"+frac(f"x-{q}",n0)
        f1=frac(f"{n0-m}x+{n0*p}-{m*q}",m*n0)
        f2=frac(f"{n0-m}x+{p}+{q}",m*n0)
        stem_rows=[("原式",tex(f0)),("甲",tex(f1)),("乙",tex(f2)),("作答","判斷兩式是否與原式等值，並填正確化簡式。")]
        stem="；".join(f"{label}：{body}" for label,body in stem_rows)
        v=linear(F(n0-m,m*n0),F(n0*p+m*q,m*n0))
        values=["否","否",v];kinds=["select","select","expression"]
        opts=[["是","否"]]*2+[[]];labels=["甲","乙","正確化簡式"]
        ref=["甲的減號沒有作用到第二個分子裡的負常數，乙通分時漏乘常數。等值的單一分式或拆成一次項與常數都可。"]
    else:
        raise ValueError("unknown_source_position")
    if exprs:
        stem=("依序簡記。" if order in {6,7,39} else "依序化簡。")+"；".join(f"({i}) {tex(expr)}" for i,(expr,_,_,_) in enumerate(exprs,1))+"。"
        values=[linear(aa,bb,var) for _,aa,bb,var in exprs]
        kinds=["expanded"]*len(values)
        if order==41:kinds[-1]="expression"
        ref=["先把括號和分式按題意處理，再合併同類項；變數項與常數項各自整理。"]
    parts=[];answers={}
    for i,result in enumerate(values):
        key=f"part_{i+1}";mode=kinds[i] if kinds else "numeric"
        checker,eq={
            "numeric":("rational_checker","numeric_exact"),
            "select":("text_short_checker","normalized_string"),
            "expression":("expression_equivalence_checker","expression_equivalence"),
            "expanded":("expression_equivalence_checker","expression_equivalence"),
        }[mode]
        fp=dict(key=key,label=labels[i] if labels else str(i+1),checker=checker,checker_key=checker,equivalence_type=eq)
        if mode=="expanded":fp["required_form"]="kx31_shorthand" if order in {4,6,7,39} else "expanded"
        if mode=="select":fp.update(input_type="select",choices=opts[i])
        if order in {29,31,32,42} or (order==33 and i in {1,2}) or (order==41 and i==7) or (order==43 and i==2):
            fp["required_form"]="kx31_simplified_linear_fraction"
        parts.append(fp);answers[key]=str(result)
    presentation="table_fill" if order in {14,40} else "multiple_inputs"
    result=dict(question_text=stem,question=stem,correct_answer=answers,answer=answers,answer_type="multi_part",
                presentation_mode=presentation,component_id=anchor(order),problem_type_id=f"junior_kx_31_src{order:02}",
                source_kind=stage(order),variation_available=True,handwriting_allowed=True,reference_solution=ref,
                answer_contract=dict(answer_type="multi_part",checker="multi_part_answer_checker",
                                     parts=parts,presentation_mode=presentation))
    if table:result["table_data"]=table
    if order==43:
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
    if set(matched)!=set(range(3,44)):
        return {}
    return {anchor(i):dict(textbook_example_id=matched[i],source_anchor_id=anchor(i),skill_id=skill_for(i),
           operation=f"junior_kx_31_src{i:02}" if i not in REFERENCE else None,mastery_type=mastery_for(i),
           stage=stage(i),worksheet_order=i-38 if i in ASSESSMENT else None,graded=i not in REFERENCE)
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
