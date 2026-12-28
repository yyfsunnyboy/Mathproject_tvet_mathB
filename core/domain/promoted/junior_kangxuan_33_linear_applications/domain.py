"""Authored Kangxuan 3-3 applied linear equation variants from exact reviewed anchors."""
from fractions import Fraction
from random import Random, SystemRandom
import json
from core.junior_kangxuan_11_candidate import _axis
from core.junior_kangxuan_23_candidate import ft, tex
from core.junior_kangxuan_32_candidate import _contract, lin

DOMAIN_KEY="junior_high.kangxuan_33_linear_applications"
SCOPE=("junior_high","數學1上","3 一元一次方程式","3-3 應用問題")
SKILLS=tuple("jh_數學1上_"+s for s in ("NumberProblems","CostProblems","DistributionProblems",
    "DiscountProblems","GeometryProblems","AgeProblems","RateProblems","SolutionReasonableness"))
GROUPS=({1,2,17},{3,4,18},{5,6,19},{7,8,20},{9,10},{11,12,21},{13,14},{15,16,22})
ASSESSMENT=set(range(17,23))
ADVANCED={6,9,12,14}
OPERATIONS={f"junior_kx_33_src{i:02}":i for i in range(1,23)}

def skill_for(order):
    return next((skill for skill,orders in zip(SKILLS,GROUPS) if order in orders),None)

def anchor(order):
    if skill_for(order) is None:raise ValueError("unrecognized_source_position")
    if order in ASSESSMENT:kind,num="exercise",order-16
    elif order%2:kind,num="example",(order+1)//2
    else:kind,num="in_class_practice",order//2
    return f"junior_high_math_jh_1_up_3-3_{kind}_{num:03}_{order:03}"

def stage(order):
    return "assessment" if order in ASSESSMENT else "advanced" if order in ADVANCED else "basic"

def mastery_for(order):
    # Same discount-budget mathematical operation, with both reviewed source
    # formats kept available; other cases have different known/unknown quantities.
    return f"junior_kx_33_src{7 if order==8 else order:02}"

def _geometry(u,h,k):
    # Clearly schematic: known dimensions are in the prompt; the unknown
    # horizontal segment is not drawn to scale and is not exposed as geometry.
    coords={"A":(0,6),"B":(4,6),"C":(8,6),"D":(8,3),"E":(8,0),"F":(0,0)}
    line=lambda v,w,color:dict(through_points=[coords[v],coords[w]],extend=False,color=color)
    lines=[line(v,w,"#475569") for v,w in (("A","B"),("B","C"),("C","D"),("D","E"),("E","F"),("F","A"))]
    lines += [line(v,w,"#2563eb") for v,w in (("B","D"),("D","F"),("F","B"))]
    pts=[dict(x=x,y=y,label=label) for label,(x,y) in coords.items()]
    pts += [dict(x=2,y=6.55,label=f"AB={u}",label_only=True),dict(x=6,y=6.55,label="BC=x",label_only=True),
            dict(x=-1.0,y=3,label=f"AF={h}",label_only=True),
            dict(x=9.0,y=4.6,label=f"CD={h-k}",label_only=True),
            dict(x=9.0,y=1.5,label=f"DE={k}",label_only=True)]
    return dict(kind="diagram",x_range=[-2,10.4],y_range=[-1,7.4],points=pts,lines=lines,
                render_explicit_line_styles=True,show_grid=False,show_cartesian_axes=False,editable=True)

def _frog_line(left,right):
    spec=_axis([left,right],["A","B"],bounds=(left-4,right+4))
    spec["arrows"]=[dict(start=[left,3.5],end=[left-2,3.5],color="#2563eb"),
                    dict(start=[right,3.5],end=[right+2,3.5],color="#15803d")]
    spec["points"]=[p for p in spec["points"] if not p.get("label_only") or p["x"] in {0,left,right} or (p["x"]%5==0 and abs(p["x"]-left)>2 and abs(p["x"]-right)>2)]
    for point in spec["points"]:
        if point.get("label_only"): point["y"]=-1.9
        else: point["label"]=""
    spec["points"] += [dict(x=left,y=1.45,label="A",label_only=True),dict(x=right,y=1.45,label="B",label_only=True)]
    spec["y_range"]=[-3.2,4.6]
    return spec

def generate(order,seed):
    if skill_for(order) is None:raise ValueError("unrecognized_source_position")
    r=Random(seed)
    a,b,c=r.sample(range(2,9),3)
    n=r.randint(10,30)
    labels=[];opts=[];kinds=[];ref=[];visual=None;table=None
    if order==1:
        root=r.randint(2,12);m=r.randint(3,8);p=r.randint(1,12);q=(m-1)*root+p
        stem=f"某數的 {m} 倍加 {p} 等於該數加 {q}，求該數。"
        values=[root];ref=[f"設該數為 x，列式 {tex(f'{m}x+{p}=x+{q}')}，解得 x={root}。"]
    elif order==2:
        root=-r.randint(2,12);m=r.randint(3,7);p=(m-1)*(-root)+b
        stem=f"某數減 {p} 等於該數的 {m} 倍少 {b}，求該數。"
        values=[root];ref=[f"設該數 x，{tex(f'x-{p}={m}x-{b}')}，解得 x={root}。"]
    elif order in {3,4}:
        if order==3:
            low=10*r.randint(3,9);gap=10*r.randint(2,8);high=low+gap;nh=1;nl=r.randint(3,6)
            total=nh*high+nl*low
            stem=f"一盒水果比一盒點心貴 {gap} 元。買 {nh} 盒水果與 {nl} 盒點心共付 {total} 元，求水果、點心各一盒的價錢。"
            values=[high,low];labels=["水果（元）","點心（元）"]
        else:
            low=50*r.randint(5,13);gap=50*r.randint(2,5);high=low+gap;nh=r.randint(2,4);nl=r.randint(2,5)
            total=nh*high+nl*low
            stem=f"遊樂場購買 {nh} 張成人票與 {nl} 張學生票共 {total} 元；每張成人票比學生票貴 {gap} 元。求學生票、成人票各多少元。"
            values=[low,high];labels=["學生票（元）","成人票（元）"]
        ref=[f"設較低價格 x 元，{tex(f'{nh}(x+{gap})+{nl}x={total}')}，得較低 {low} 元，較高 {high} 元。"]
    elif order==5:
        groups=r.randint(8,20);small=r.randint(20,27);step=r.choice((2,3,4));large=small+step
        extra=r.randint(3,min(15,groups*step-1));short=groups*step-extra
        stem=f"一批學生分成固定班級數，每班 {small} 人會剩 {extra} 人；若每班 {large} 人會少 {short} 人。固定班級數為何？"
        values=[groups];ref=[f"設班級數 x，兩種總學生數相同：{tex(f'{small}x+{extra}={large}x-{short}')}。解得 {groups} 班。"]
    elif order==6:
        people=r.randint(15,32);small=r.randint(4,8);step=r.choice((2,3));large=small+step
        left=r.randint(1,small-1);add=step*people-left
        stem=f"一包糖果分給全班學生，每人 {small} 顆還剩 {left} 顆。再加入 {add} 顆糖果後，每人可分 {large} 顆且分完。全班有幾人？"
        values=[people];ref=[f"設全班 x 人：{tex(f'{small}x+{left}+{add}={large}x')}，得 x={people}。"]
    elif order in {7,8}:
        # Different source modes (plain text/dialogue), shared mastery.
        disc=r.choice((6,7,8,9));price=100*r.randint(45,100)
        markdown=(10-disc)*price//10
        extra=100*r.randint(2,max(2,markdown//100-1));saved=markdown-extra;budget=price-extra
        if order==7:
            stem=f"原售價比購物預算多 {extra} 元，打 {disc} 折後，比預算少 {saved} 元。求這筆購物預算。"
        else:
            stem=f"閱讀對話：小安說「原價超出我的預算 {extra} 元。」店員說「目前打 {disc} 折。」小安算完說「打折後比預算少 {saved} 元。」請問小安預算多少元？"
        values=[budget];labels=["預算（元）"]
        ref=[f"設預算 x 元；原價 x+{extra}，折後價是 x-{saved}。列式 {tex(f'{disc}/10(x+{extra})=x-{saved}')}，得 {budget} 元。"]
    elif order==9:
        u=r.randint(4,10);v=r.randint(2,7);k=2*r.randint(2,6);h=k+2*r.randint(2,6)
        area=(u*(h-k)+h*v)//2
        stem=f"長方形 ACEF 中，B 在 AC 邊上，D 在 CE 邊上。已知 AB={u}、AF={h}、CD={h-k}、DE={k}，三角形 BDF 面積為 {area}。求 BC 長度（示意圖不按比例）。"
        values=[v];visual=_geometry(u,h,k)
        ref=[f"設 BC=x；長方形減去三個外側三角形後，BDF 面積為 {tex(f'({u}×{h-k}+{h}x)/2')}。令其等於 {area}，求得 x={v}。"]
    elif order==10:
        top=r.randint(5,12);mult=r.choice((2,3,4));less=r.randint(2,5)*2;height=2*r.randint(3,7)
        bottom=mult*top-less
        if bottom<=0:less=2;bottom=mult*top-less
        area=(top+bottom)*height//2
        stem=f"梯形的下底比上底的 {mult} 倍少 {less} 公分，高為 {height} 公分，面積 {area} 平方公分。上底長多少公分？"
        values=[top];ref=[f"上底 x，下底 {mult}x-{less}，套用梯形面積公式 {tex(f'(x+{mult}x-{less})×{height}/2={area}')}。"]
    elif order==11:
        young=r.randint(9,17);after=r.randint(3,8);mult=r.choice((2,3));extra=r.randint(2,10)
        old=mult*(young+after)+extra-after;sumage=young+old
        stem=f"今年母子年齡和 {sumage} 歲，{after} 年後母親年齡是兒子的 {mult} 倍多 {extra} 歲。兩人相差多少歲？"
        values=[old-young];ref=[f"設兒子 x 歲，{tex(f'({sumage}-x)+{after}={mult}(x+{after})+{extra}')}。求得兩人年齡 {young}、{old}，相差 {old-young} 歲。"]
    elif order==12:
        ago=r.randint(3,6);past=r.randint(4,8);mult=r.randint(4,7);diff=(mult-1)*past
        stem=f"父女年齡相差 {diff} 歲。{ago} 年前，父親年齡是女兒年齡的 {mult} 倍。女兒現在幾歲？"
        values=[past+ago];ref=[f"設現在女兒 x 歲，{tex(f'x+{diff}-{ago}={mult}(x-{ago})')}。"]
    elif order==13:
        fast=r.randint(8,13);slow=fast-r.choice((2,3));tenth=r.randint(19,45)
        total=Fraction(fast*tenth,10);gap=Fraction((fast-slow)*tenth,10)
        # finite decimals only, avoid binary precision or rounding
        dec=lambda f:str(f.numerator) if f.denominator==1 else f"{f.numerator/f.denominator:.1f}"
        stem=f"兩人同時同向沿環道出發，速度分別為每小時 {fast} 與 {slow} 公里。快者回到出發點時，慢者距終點 {dec(gap)} 公里。環道全長多少公里？"
        values=[total];ref=[f"設全長 x，兩人同時跑了 x/{fast} 小時。慢者走了 x-{dec(gap)}，可列 {tex(f'{slow}×x/{fast}=x-{dec(gap)}')}。"]
    elif order==14:
        up=r.randint(2,5);down=r.randint(up+1,8);hours=r.randint(2,4)
        dist=Fraction(hours*up*down,up+down)
        stem=f"沿同一路線往返，上坡每小時 {up} 公里、下坡每小時 {down} 公里，往返共 {hours} 小時。單程路長多少公里？"
        values=[dist];ref=[f"設單程長 x 公里，列式 {tex(f'x/{up}+x/{down}={hours}')}。"]
    elif order==15:
        full=r.randint(10,20)*10;gap=r.randint(2,6)*10;reduced=full-gap
        nf=r.randint(2,5);nr=r.randint(2,8)
        valid=bool(r.randrange(2));total=nf*full+nr*reduced+(0 if valid else reduced//2)
        stem=f"全票每張 {full} 元，比優待票貴 {gap} 元。買了 {nf} 張全票和若干張優待票，總金額可能是 {total} 元嗎？判斷是否合理。"
        values=["是" if valid else "否"];kinds=["choice"];opts=[["是","否"]]
        ref=[f"優待票 {reduced} 元，張數 (總額-{nf}×{full})÷{reduced}，必須是非負整數。"]
    elif order==16:
        tank=r.randint(15,35)*10;fish=r.randint(2,6)*10;count=r.randint(3,11)
        valid=bool(r.randrange(2));total=tank+fish*count+(0 if valid else fish//2)
        table=dict(interaction_mode="readonly",headers=["品項","單價（元）"],rows=[["魚缸",str(tank)],["小魚",str(fish)]])
        stem=f"依價目表，買一個魚缸及若干隻小魚，老闆收 {total} 元。這個金額是否合理？"
        values=["是" if valid else "否"];kinds=["choice"];opts=[["是","否"]]
        ref=[f"以（總額-{tank}）÷{fish} 求魚的數量，必須為非負整數。"]
    elif order==17:
        rate=r.choice((2,3,4));steps=r.randint(3,8);right=r.randint(2,7);left=-(right+(rate-1)*steps)
        stem=f"數線上 A 從 {left} 向左跳，B 從 {right} 向右跳。A 每跳 1 單位，B 跳 {rate} 單位。A 跳了多少單位後，兩者所在位置互為相反數？"
        values=[steps];visual=_frog_line(left,right)
        ref=[f"設 A 跳 x，兩位置為 {left}-x、{right}+{rate}x，相反數的和為 0。"]
    elif order==18:
        high=r.choice((50,100,200));low=high//2;hi=r.randint(7,16);lo=r.randint(9,18)
        total=hi*high+lo*low
        stem=f"全班 {hi+lo} 人捐款，有些每人捐 {high} 元，其餘每人捐 {low} 元，總共 {total} 元。分別有幾人捐 {high} 元及 {low} 元？"
        values=[hi,lo];labels=[f"{high} 元人數",f"{low} 元人數"]
        ref=[f"設較高捐款者 x 人，{tex(f'{high}x+{low}({hi+lo}-x)={total}')}。"]
    elif order==19:
        old=r.randint(5,8);new=old-1;extra=r.randint(2,4);left=r.randint(1,new-1);groups=new*extra-left
        stem=f"原有若干組，每組 {old} 人，仍有 {left} 人未分組。再增加 {extra} 組並改每組 {new} 人後正好分完。原有幾組？"
        values=[groups];ref=[f"設原有 x 組，{tex(f'{old}x+{left}={new}(x+{extra})')}。"]
    elif order==20:
        disc=r.choice((7,8,9));price=10*r.randint(12,45);extra=(disc-5)*price//10
        stem=f"一件商品打 {disc} 折後，價格比原價的一半多 {extra} 元。原價是多少元？"
        values=[price];ref=[f"設原價 x，{tex(f'{disc}/10 x=x/2+{extra}')}。"]
    elif order==21:
        ago=r.randint(2,6);past=r.randint(5,10);mult=r.randint(3,6);extra=r.randint(2,6);later=r.randint(4,12)
        diff=(mult-1)*past+extra
        stem=f"{ago} 年前父親年齡是兒子的 {mult} 倍多 {extra} 歲，{later} 年後兩人相差 {diff} 歲。兒子今年幾歲？"
        values=[past+ago];ref=[f"年齡差不受時間影響。設兒子現在 x，{tex(f'(x-{ago})+{diff}={mult}(x-{ago})+{extra}')}。"]
    elif order==22:
        tens=r.randint(3,9);others=r.randint(13,25);fives=r.randint(3,others-2)
        valid=bool(r.randrange(2));total=10*tens+others+4*fives+(0 if valid else r.randint(1,3))
        stem=f"10 元硬幣有 {tens} 枚，5 元及 1 元硬幣共 {others} 枚。算出的總金額是 {total} 元，是否合理？"
        values=["是" if valid else "否"];kinds=["choice"];opts=[["是","否"]]
        ref=[f"設 5 元硬幣 x 枚，列 {tex(f'10×{tens}+5x+({others}-x)={total}')}。x 必須為 0 至 {others} 的整數。"]
    if not kinds:kinds=["number"]*len(values)
    if not opts:opts=[[]]*len(values)
    parts=[_contract(value,i,kind,opt,labels[i-1] if labels else None) for i,(value,kind,opt) in enumerate(zip(values,kinds,opts),1)]
    answers={part["key"]:str(v) for part,v in zip(parts,values)}
    result=dict(question=stem,question_text=stem,correct_answer=answers,answer=answers,answer_type="multi_part",
        presentation_mode="multiple_inputs",component_id=anchor(order),problem_type_id=f"junior_kx_33_src{order:02}",
        source_kind=stage(order),variation_available=True,handwriting_allowed=True,reference_solution=ref,
        answer_contract=dict(answer_type="multi_part",checker="multi_part_answer_checker",parts=parts))
    if visual:result["visual_spec"]=visual
    if table:result["table_data"]=table
    return result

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
    if set(matched)!=set(range(1,23)):return {}
    return {anchor(i):dict(textbook_example_id=matched[i],source_anchor_id=anchor(i),skill_id=skill_for(i),
           operation=f"junior_kx_33_src{i:02}",mastery_type=mastery_for(i),stage=stage(i),
           worksheet_order=i-16 if i in ASSESSMENT else None,graded=True)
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
