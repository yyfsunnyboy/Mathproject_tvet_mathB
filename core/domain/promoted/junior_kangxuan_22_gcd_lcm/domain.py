"""Authored 2-2 GCD/LCM variants with exact objective contracts."""
from math import gcd,lcm
from random import Random,SystemRandom
import json
from core.junior_kangxuan_21_candidate import divisors, written_prime_factors

DOMAIN_KEY="junior_high.kangxuan_22_gcd_lcm"
SCOPE=("junior_high","數學1上","2 分數的運算","2-2 最大公因數與最小公倍數")
SKILLS=tuple("jh_數學1上_"+name for name in
             ("CommonDivisorAndGreatestCommonDivisor","CommonMultipleAndLeastCommonMultiple","ApplicationProblems"))
GROUPS=(set(range(1,11))|{17,26,27,30,31,33},set(range(11,17))|{28,29,32},
        set(range(18,26))|{34,35,36})
EXAMPLES=dict(zip((5,8,13,15,18,20,22,24),range(1,9)))
REFERENCE={3,10}
ADVANCED={17,19,21,22,23,24,25}
ASSESSMENT=set(range(30,37))
OPERATIONS={f"junior_kx_22_src{i:02}":i for i in range(1,37) if i not in REFERENCE}


def skill_for(order):
    return next((skill for skill,orders in zip(SKILLS,GROUPS) if order in orders),None)


def mastery_for(order):
    canonical=13 if order==14 else order
    return f"junior_kx_22_src{canonical:02}"


def anchor(order):
    if skill_for(order) is None:
        raise ValueError("unrecognized_source_position")
    if order in ASSESSMENT:
        kind,num="exercise",order-29
    elif order in EXAMPLES:
        kind,num="example",EXAMPLES[order]
    else:
        kind,num="in_class_practice",order-sum(i<=order for i in EXAMPLES)
    return f"junior_high_math_jh_1_up_2-2_{kind}_{num:03}_{order:03}"


def stage(order):
    return "reference" if order in REFERENCE else "assessment" if order in ASSESSMENT else "advanced" if order in ADVANCED else "basic"


def _science(n):
    return written_prime_factors(n).replace("*","×") or "1"


def _display(n):
    return r"\("+_science(n).replace("×",r"\times ")+r"\)"


def _tuple(values, brackets=("(",")")):
    return brackets[0]+"、".join(map(str,values))+brackets[1]


def _choices(numbers, base, field_kinds, rng):
    rng.shuffle(numbers)
    labeled=[(chr(65+i),n) for i,n in enumerate(numbers)]
    opts=[[dict(label=label,value=label) for label,_ in labeled] for _ in field_kinds]
    keys=[[label for label,n in labeled if (base%n==0 if kind=="factor" else n%base==0)]
          for kind in field_kinds]
    return keys,opts,[[label,_science(n)] for label,n in labeled]


def generate(order,seed):
    if order in REFERENCE or skill_for(order) is None:
        raise ValueError("reviewed_reference_only")
    r=Random(seed if order not in {9,16} else seed ^ (order<<11))
    a,b,c=r.sample(range(2,8),3)
    m,n,k=r.sample(range(3,15),3)
    tools=["是","否"]
    labels=[];kinds=[];choices=[];ref=[];table=None
    if order==1:
        x,y,z=4*m,6*m,9*m;g=gcd(x,y,z)
        stem=f"分別列出 {x}、{y}、{z} 的所有正因數，再列出三數的公因數並求最大公因數。"
        values=[divisors(x),divisors(y),divisors(z),divisors(g),g]
        kinds=["set"]*4+["numeric"];labels=[f"{x} 的正因數",f"{y} 的正因數",f"{z} 的正因數","公因數","最大公因數"]
        ref=["公因數都是最大公因數的因數，且最大公因數本身也出現在公因數清單中。"]
    elif order==2:
        pair=[(1,m),(2*a+1,2),(3*a,3*b),(2*c,2*c+1)]
        stem="判斷各組數是否互質："+ "；".join(f"({i}) {_tuple(x)}" for i,x in enumerate(pair,1))+"。"
        values=["是" if gcd(*x)==1 else "否" for x in pair];kinds=["select"]*4;choices=[tools]*4
    elif order in {4,12}:
        x,y,z=6*a,10*b,15*c
        fn=gcd if order==4 else lcm
        word="最大公因數" if order==4 else "最小公倍數"
        stem=f"求 (1) {_tuple((x,y))} 以及 (2) {_tuple((x,y,z))} 各組的{word}。"
        values=[fn(x,y),fn(x,y,z)]
    elif order in {5,6,7,13,14,31}:
        base=2**a*3**b if order in {5,7} else 2**a*5**b if order in {6,13} else 3**a*5**b
        if order==31:
            base=2**a*5*7**2
            nums=[1,3,2**(a-1),5**2,2*5**2,2**a*7,2*5*7,2*base*7,2**a*5**2*7,11*base]
            field_kinds=["factor","multiple"];labels=["因數（可複選）","倍數（可複選）"]
        elif order in {5,7}:
            nums=[base//2,base*3,base*2] if order==7 else [base//2,base//3,base*2,base*5]
            field_kinds=["factor"];labels=["所有因數（可複選）"]
        elif order==6:
            nums=[2**a,5**b,base*2,base*5,base*7]
            field_kinds=["factor"];labels=["所有因數（可複選）"]
        else:
            nums=[base*3,base*5,base//3,base//5] if order==14 else [base*5,base*7,base//2,base//5]
            field_kinds=["multiple"];labels=["所有倍數（可複選）"]
        values,choices,rows=_choices(nums,base,field_kinds,r)
        if order==31:
            stem=f"已知 N={_display(base)}。從表中分別勾選 N 的所有因數，以及 N 的所有倍數。"
        else:
            noun="因數" if field_kinds[0]=="factor" else "倍數"
            stem=f"從表中勾選 {_display(base)} 的所有{noun}。"
            if order==7:stem+="可在手寫區說明指數比較的方法。"
        table=dict(interaction_mode="readonly",headers=["選項","數值（標準分解式）"],rows=rows)
        kinds=["label_set"]*len(values)
        ref=["逐個比對各質因數指數：因數不可多出質因數或指數，倍數則至少要包含題給的質因數指數。"]
    elif order in {8,9,15,16}:
        if order==8:
            first=(2**a*3**b,2**c*3*5)
            second=first+(2**b*3**c*5,)
        elif order==9:
            first=(2**a*3**b*5,3**c*5)
            second=(2*5**a*11,3*5**b*11**c,3**a*5**c*11**b)
        elif order==15:
            first=(2**a*3**b*5,3**c*5**2*7)
            second=first+(2**b*3**a*7**2,)
        else:
            first=(2**a,3**b)
            second=(3*5,3**a*5**c,2**b*3*5)
        fn=gcd if order in {8,9} else lcm
        label="最大公因數" if fn==gcd else "最小公倍數"
        stem=f"求各組的{label}，都用標準分解式作答。 (1) {_tuple(map(_display,first))}；(2) {_tuple(map(_display,second))}。"
        values=[written_prime_factors(fn(*first)),written_prime_factors(fn(*second))]
        kinds=["prime"]*2
        if fn==gcd:
            # Include a common factor in all three, even when the 5 or 7
            # present only in some rows drops out.
            ref=["最大公因數取每個共同質因數的最小指數。"]
        else:
            ref=["最小公倍數保留所有出現過的質因數，各取最大指數。"]
    elif order==11:
        g=r.choice((1,2,3));x,y,z=9*g,12*g,18*g;limit=g*(92+a)
        def multiples(v):return list(range(v,limit+1,v))
        cv=lcm(x,y,z)
        stem=f"在 1 到 {limit} 的整數中，依序列出 {x}、{y}、{z} 各自的倍數，再列出公倍數並寫出最小公倍數。"
        values=[multiples(x),multiples(y),multiples(z),multiples(cv),cv];kinds=["set"]*4+["numeric"]
        labels=[f"{x} 的倍數",f"{y} 的倍數",f"{z} 的倍數","共同出現的倍數","最小公倍數"]
        ref=["公倍數都是最小公倍數的倍數。"]
    elif order==17:
        x,y=a*m,a*n
        stem=f"已知兩正整數相乘為 {x*y}，最小公倍數為 {lcm(x,y)}。求最大公因數。"
        values=[gcd(x,y)];ref=["兩數乘積＝最大公因數×最小公倍數，所以把乘積除以已知的最小公倍數。"]
    elif order==18:
        x,y=m*6,m*10
        stem=f"有 {x} 顆橘子與 {y} 顆桃子，分開裝盒，每盒放一樣多且都裝完。每盒最多幾顆？"
        values=[gcd(x,y)];ref=["最大盒內數要能同時整除兩種原有數量。"]
    elif order==19:
        x,y=4*m,7*m
        stem=f"甲校有 {x} 人，乙校有 {y} 人。所有人分組，每組甲校人數相同、每組乙校人數也相同。最多分幾組？此時每組共幾人？"
        values=[gcd(x,y),(x+y)//gcd(x,y)];labels=["最多組數","每組總人數"]
    elif order in {20,21}:
        unit="天" if order==20 else "小時"
        if order==20:
            p,q,rp=r.sample((3,4,5,7,9),3)
            x,y,z=2*p,2*q,2*rp
            stem=f"三位同學每 {x}、{y}、{z} 天去同一處運動。今天三人都到了，最少再過多少天會同一天碰面？"
        else:
            p=r.choice((5,7,11))
            x,y,z=(3**2)*p,2*3*p,2*3**2
            stem=f"三種作物分別每 {x}、{y}、{z} 小時可收成一次。剛剛同時收成，至少再過多少小時會再次同時收成？"
        values=[lcm(x,y,z)]
    elif order in {22,23}:
        x,y=6*m,4*n;side=lcm(x,y)
        if order==22:
            stem=f"長 {x} 公分、寬 {y} 公分的同樣長方形磁磚，不旋轉且緊密無切割鋪成最小正方形。求邊長與面積。"
            values=[side,side*side];labels=["邊長（公分）","面積（平方公分）"]
        else:
            stem=f"邊長 {x} 公分、{y} 公分的兩種正方形紙，各自可單獨鋪滿同一正方形區域且不用裁切。求最小面積（平方公分）。"
            values=[side*side]
        ref=["先求兩邊長的最小公倍數作正方形邊長，面積再平方。"]
    elif order==24:
        x,y=6*m,4*n;distance=gcd(x,y)
        stem=f"長 {x}、寬 {y} 公尺的長方形周圍等距植樹，四角必須有樹。求最大間距，再求該間距下的總樹數。"
        values=[distance,2*(x+y)//distance];labels=["最大間距","總樹數"]
        ref=["四角必須有樹，間距整除長和寬；閉合一圈，樹數等於間隔數。"]
    elif order==25:
        x,y=4*a,5*b;spacing=lcm(x,y);distance=spacing*(m+3)
        stem=f"長 {distance} 公尺的道路兩側原每隔 {x} 公尺設燈，改成每隔 {y} 公尺。起訖點皆不設燈。兩側都以同一起點計算。求保留燈的同一側相鄰間距及兩側合計的燈數。"
        values=[spacing,2*(distance//spacing-1)];labels=["間距（公尺）","保留總盞數"]
        ref=["保留位置需同時是兩個間距的倍數；每側不含兩端，最後乘 2。"]
    elif order==26:
        x=4; y=r.choice((9,15,21,25,27,33))
        stem=f"「若兩個數互質，兩數必是質數」正確嗎？例如可用 {x} 與 {y} 檢查。"
        values=["否"];kinds=["select"];choices=[tools]
        ref=["互質的條件是最大公因數等於 1，不代表其中的數本身是質數。"]
    elif order==27:
        g=r.choice((2,3,5,7)); divisor=r.choice((3,5,7)); basic=2*divisor
        x,y=basic*g*c,basic*g*(c+1)
        table=dict(interaction_mode="readonly",headers=["已除的公因數","左邊","右邊"],
                   rows=[["起始",str(x),str(y)],[str(2),str(x//2),str(y//2)],
                         [str(divisor),str(g*c),str(g*(c+1))]])
        stem=f"同學只做到表中的短除法，就說這組數的最大公因數是 2×{divisor}。這個判斷正確嗎？"
        values=["否"];kinds=["select"];choices=[tools]
        ref=[f"最後兩欄仍有共同因數 {g}，還需繼續短除；最大公因數應為 {gcd(x,y)}。"]
    elif order==28:
        x,y=2**a*3,2*3**b*7
        stem=f"有人判斷 {_tuple(map(_display,(x,y)),('[',']'))} 的最小公倍數是 {_display(lcm(x,y)//7)}。正確嗎？"
        values=["否"];kinds=["select"];choices=[tools];ref=["右數有質因數 7，不可從最小公倍數省去。"]
    elif order==29:
        stem=f"兩數互質（例如 {2*a} 和 {2*a+1}）時，兩數的乘積必等於最小公倍數嗎？"
        values=["是"];kinds=["select"];choices=[tools]
    elif order==30:
        pairs=[(1,n),(a,a+1),(2*b,2*c)]
        r.shuffle(pairs)
        stem="以下各組中，哪些組別的兩個數互質？可複選。"
        rows=[[chr(65+i),f"{x}、{y}"] for i,(x,y) in enumerate(pairs)]
        table=dict(interaction_mode="readonly",headers=["組別","兩數"],rows=rows)
        values=[[row[0] for row,pair in zip(rows,pairs) if gcd(*pair)==1]]
        choices=[[dict(value=key,label=key) for key,_ in rows]]
        kinds=["label_set"];labels=["所有互質的組別"]
    elif order==32:
        x,y=6*a,10*b;lower=1; upper=lcm(x,y)*(2+c%3)+b
        stem=f"列出 {lower} 到 {upper} 之間所有同時是 {x} 與 {y} 倍數的整數；用逗號分隔。"
        values=[list(range(lcm(x,y),upper+1,lcm(x,y)))];kinds=["set"];labels=["所有公倍數"]
    elif order==33:
        x,y=5*a*11**2,3*b*5*11*7
        stem=f"若 x={x}、y={y}，分別求最大公因數和最小公倍數；都用標準分解式表示。"
        values=[written_prime_factors(gcd(x,y)),written_prime_factors(lcm(x,y))]
        kinds=["prime","prime"];labels=["最大公因數","最小公倍數"]
    elif order==34:
        x,y=12*a,18*b; side=gcd(x,y)
        stem=f"長 {x}、寬 {y} 公分的布，裁成同樣大小且沒有剩餘的正方形。每個正方形最大面積是多少平方公分？"
        values=[side*side];ref=[f"最大邊長為兩邊長的最大公因數 {side}；題目要求面積，所以平方。"]
    elif order==35:
        x=r.choice((8,9,10,12)); y=r.choice([v for v in (6,9,10,12,14) if v!=x])
        table=dict(interaction_mode="readonly",headers=["循環","依序使用的代號"],
                   rows=[["甲", "、".join(chr(65+i) for i in range(x))],
                         ["乙", "、".join(str(i+1) for i in range(y))]])
        stem="一套自訂年月代號由表中甲、乙兩列配對，每過一年兩列都向下一個代號移動，走到底各自回到開頭。從 A 和 1 起算，最少幾年後第一次回到同一配對？"
        values=[lcm(x,y)];ref=["回到甲的起點需完整若干個甲週期，乙亦同；取兩週期的最小公倍數。"]
    elif order==36:
        per=r.choice((10,14,15,18));x,y=7*per,5*per
        stem=f"男生 {x} 人、女生 {y} 人，各自分開但每組人數一致，全員都參加，總組數需少於 20。求總組數，並分別判斷表中兩種方法是否正確。"
        table=dict(interaction_mode="readonly",headers=["同學","主張的算法","主張的總組數"],
                   rows=[["甲",f"最大公因數是 {per}，所以組數就是最大公因數。",str(per)],
                         ["乙",f"每組 {per} 人，男生 {x}÷{per}=7 組，女生 {y}÷{per}=5 組。","12"]])
        values=[12,"否","是"];kinds=["numeric","select","select"];choices=[[],tools,tools];labels=["總組數","甲","乙"]
        ref=[f"最大公因數 {per} 是每組可有的人數，不是組數。男生分 7 組、女生分 5 組，合計 12 組；更小的每組人數會讓組數至少為 24。"]
    else:
        raise ValueError("unknown_source_position")
    parts=[];answers={}
    formats={"numeric":("rational_checker","numeric_exact",None),
             "select":("text_short_checker","normalized_string",None),
             "set":("solution_set_checker","unordered_solution_set",None),
             "prime":("text_short_checker","normalized_string","canonical_prime_factorization"),
             "label_set":("text_short_checker","normalized_string","junior_option_label_set")}
    for i,value in enumerate(values):
        key=f"part_{i+1}";kind=kinds[i] if kinds else "numeric"
        checker,eq,required=formats[kind]
        p=dict(key=key,label=labels[i] if labels else str(i+1),checker=checker,checker_key=checker,equivalence_type=eq)
        if required:p["required_form"]=required
        if kind=="prime":p["input_type"]="math_expression"
        if kind in {"select","label_set"}:p.update(input_type="select",choices=choices[i])
        if kind=="set":p.update(solution_members="exact_rational",reject_duplicate_members=True)
        parts.append(p)
        answers[key]=",".join(map(str,value)) if kind in {"set","label_set"} else str(value)
    result=dict(question=stem,question_text=stem,correct_answer=answers,answer=answers,
                answer_type="multi_part",presentation_mode="multiple_inputs",component_id=anchor(order),
                problem_type_id=f"junior_kx_22_src{order:02}",source_kind=stage(order),variation_available=True,
                handwriting_allowed=True,reference_solution=ref,
                answer_contract=dict(answer_type="multi_part",checker="multi_part_answer_checker",parts=parts))
    if table:result["table_data"]=table
    return result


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
    if set(matched)!=set(range(1,37)):
        return {}
    return {anchor(i):dict(textbook_example_id=matched[i],source_anchor_id=anchor(i),skill_id=skill_for(i),
           operation=f"junior_kx_22_src{i:02}" if i not in REFERENCE else None,mastery_type=mastery_for(i),
           stage=stage(i),worksheet_order=i-29 if i in ASSESSMENT else None,graded=i not in REFERENCE)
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
