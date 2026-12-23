"""Kangxuan 1-1 isolated derived generators; no textbook prose, images or DB IDs."""
from fractions import Fraction
from random import Random, SystemRandom
from core.domain.promoted.number_system_rational_numbers.rational_numbers_domain import plot_rational_points_on_number_line
from core.domain.promoted.number_system_rational_numbers.rational_numbers_adapter import adapt_rational_numbers_matrix

SKILLS = tuple("jh_數學1上_"+s for s in ("PositiveAndNegativeNumbers","NumberLine","ComparingNumbers","OppositesAndAbsoluteValue"))
_ORDERS = ({4,5,6,24,27,31},{7,8,9,10,25,32,33},{11,12,13,26,28,35},{14,15,16,17,18,19,20,21,22,23,29,30,34,36,37})
EXAMPLES = {4:1,7:2,9:3,18:4,20:5,22:6}
ORIGINAL_ONLY = {15,33}
DRAWING = {7,9}
ADVANCED = {6,8,10,11,12,13,17,19,21,22,23}

def skill_for(order):
    return next((sk for sk, ids in zip(SKILLS,_ORDERS) if order in ids), None)

def anchor(order):
    if skill_for(order) is None:
        raise ValueError("invalid_source_position")
    if order>=31: kind,num="exercise",order-30
    elif order in EXAMPLES: kind,num="example",EXAMPLES[order]
    else: kind,num="in_class_practice",order-sum(n<=order for n in EXAMPLES)
    return f"junior_high_math_jh_1_up_1-1_{kind}_{num:03}_{order:03}"

def stage(order):
    if order in ORIGINAL_ONLY: return "reference"
    return "assessment" if order>=31 else "advanced" if order in ADVANCED else "basic"

def reviewed_order(row):
    import json
    from core.junior_kangxuan_originals import entry_for_junior_reviewed_row
    if tuple(getattr(row,k,None) for k in ("source_curriculum","source_volume","source_chapter","source_section")) != ("junior_high","數學1上","1 整數的運算","1-1 負數與數線"):
        return None
    try:
        source=json.loads(row.notes)["question_anchor"]
        order=source["source_order"]
        if source["publisher"]=="kangxuan" and source["anchor_id"]==anchor(order) and row.skill_id==skill_for(order) and entry_for_junior_reviewed_row(row):
            return order
    except (TypeError,ValueError,KeyError,AttributeError):
        return None
    return None

def _axis(values):
    points=[dict(x=float(Fraction(p["value"])),y=0,label=p["label"]) for p in plot_rational_points_on_number_line(values)["points"]] if values else []
    return {"kind":"number_line_canvas","axis_range":{"min":-10,"max":10},"x_range":[-10,10],"y_range":[-1,1],"points":points,"editable":True}

def generate(order,seed):
    component=anchor(order)
    if order in ORIGINAL_ONLY:
        raise ValueError("use_reviewed_original")
    rng=Random(seed)
    a,b=rng.sample(range(2,9),2)
    n=rng.randint(20,80)
    h=Fraction(2*b+1,2)
    visual=None
    label=[]
    kinds=[]
    if order in {7,9}:
        vals=[a,-b] if order==7 else [Fraction(a,2),-Fraction(3*b+1,3)]
        op="plot_rational_points_on_number_line"
        matrix=dict(domain_operation=op,givens={"points":list(map(str,vals))},answer=plot_rational_points_on_number_line(vals),validation_facts={})
        data=adapt_rational_numbers_matrix(matrix,domain_operation=op)
        data.update(component_id=component,graded=False,handwriting_allowed=True)
        return data
    if order==4:
        q=f"向東記正。向西 {a} 公尺如何記錄？以 {n} 分為基準，低於基準 {b} 分又如何記錄？"; v=[-a,-b]
    elif order==5:
        q=f"獲利記正。直接損失 {a} 元如何記錄？成本 {n+b} 元、售價 {n} 元的交易如何記錄？"; v=[-a,-b]
    elif order==31:
        q=f"以 {n} 為基準，高於基準記正。原值 {n-a} 應記多少？記為 +{b} 的原值又是多少？";v=[-a,n+b]
        label=["記錄","原值"]
    elif order==6:
        values=[-a,h,0,-Fraction(3*a+1,3),b]
        q="從 "+ "、".join(map(str,values))+" 選出負數、整數、與 −1 同號的數，欄內用逗號分隔。"
        v=[[x for x in values if x<0],[x for x in values if Fraction(x).denominator==1],[x for x in values if x<0]]
        label=["負數","整數","同號數"]; kinds=["set"]*3
    elif order in {8,10,32}:
        size={8:3,10:2,32:5}[order]
        values=rng.sample(range(-8,9),size)
        v=values if order==8 else [Fraction(2*x+1,2) for x in values]
        label=[chr(65+i) for i in range(size)]
        visual=_axis(v)
        q="讀取數線各標示點的坐標。"
        if order!=32:
            q+=f"另在手寫區標記 X({a})、Y({-b})；描點自行核對，不併入座標判分。"
    elif order==11:
        q=f"先在手寫區標點（自行核對），再逐組比較：−{a} 與 0、{h} 與 −{b}、−{h} 與 −1/2。各欄選 < 或 >。"
        visual=_axis([]);v=["<",">","<"];kinds=["text"]*3
    elif order==12:
        x=-Fraction(a,b);q=f"某數既不小於 {x}，亦不大於它。求此數。";v=[x]
    elif order==13:
        x=-Fraction(a,b);q=f"若 u < {x} 且 {x} < w，哪個數較大？填 u 或 w。";v=["w"]; kinds=["text"]
    elif order in {14,34}:
        q=f"依序求 −{a}、{h}、"+("0、" if order==34 else "")+f"−(−{b}) 的相反數。"
        v=[a,-h]+([0] if order==34 else [])+[-b]
    elif order==16:
        q=f"依序求 {a}、−{b}、{h}、−{h} 的絕對值。";v=[a,b,h,h]
    elif order in {18,19}:
        q=f"依序求 −{a} 與 −{b} 的絕對值，並在比較欄填 < 或 >。"
        v=[a,b,"<" if a<b else ">"]; kinds=["numeric","numeric","text"]
        if order==19:
            q+="最後填原來兩數中較大者。";v.append(max(-a,-b)); kinds.append("numeric")
    elif order in {20,21}:
        k=a if order==20 else h;q=f"列出滿足絕對值等於 {k} 的所有數，用逗號分隔。";v=[[-k,k]];kinds=["set"]
    elif order in {22,23,36}:
        k=a if order!=36 else h; q=f"列出絕對值小於 {k} 的所有"+("負整數" if order==23 else "整數")+"，用逗號分隔。"
        v=[[j for j in range(-9,10) if abs(j)<k and (order!=23 or j<0)]];kinds=["set"]
    elif order==35:
        q=f"由小到大排列 −{a}、{h}、−(−1/2)、0、|−{b}|，依序填五格。"
        v=sorted([-a,h,Fraction(1,2),0,b])
    else:
        choices={
            17:(f"(1) 有數的絕對值是 −{a} 嗎？(2) 相反數的絕對值相等嗎？",["否","是"]),
            24:(f"−{a}、0、{b} 都屬於整數嗎？",["是"]),
            25:(f"若想判讀離原點 {a} 格的坐標，只標原點、不定單位長或正向就足夠嗎？",["否"]),
            26:(f"若 P 在 Q 左邊 {a} 格，P 的坐標比較小嗎？",["是"]),
            27:(f"1/{a} 是最小正數嗎？",["否"]),
            28:(f"若 u=v={a}，一定有 u>v 或 u<v 嗎？",["否"]),
            29:(f"−{a} 和 {a} 到原點的距離相等嗎？",["是"]),
            30:(f"0 與 {a} 的絕對值都為正數嗎？",["否"]),
            37:(f"若兩數的絕對值都等於 {a}，(1) 兩數必相等嗎？(2) 兩數必互為相反數嗎？理由請在手寫區自行核對。",["否","否"]),
        }
        q,v=choices[order];q+=" 請選「是」或「否」。";kinds=["text"]*len(v)
    parts=[]; answer={}
    for i,x in enumerate(v):
        key=f"part_{i+1}";kind=kinds[i] if kinds else "numeric"
        checker,eq={"numeric":("rational_checker","numeric_exact"),"text":("text_short_checker","normalized_string"),"set":("solution_set_checker","unordered_solution_set")}[kind]
        parts.append(dict(key=key,label=label[i] if label else str(i+1),checker=checker,checker_key=checker,equivalence_type=eq,reject_duplicate_members=True, **({"solution_members":"exact_rational"} if kind=="set" else {})))
        if x in ("是", "否"):
            parts[-1].update(input_type="select", choices=["是", "否"])
        elif x in ("<", "=", ">"):
            parts[-1].update(input_type="select", choices=["<", "=", ">"])
        elif order == 13:
            parts[-1].update(input_type="select", choices=["u", "w"])
        answer[key]=",".join(map(str,x)) if kind=="set" else str(x)
    return dict(question=q,question_text=q,answer=answer,correct_answer=answer,answer_type="multi_part",presentation_mode="multiple_inputs",
        component_id=component,problem_type_id=f"junior_kx_11_src{order:02}",visual_spec=visual,handwriting_allowed=True,
        source_kind="assessment" if order>=31 else "practice",variation_available=True,
        answer_contract=dict(answer_type="multi_part",checker="multi_part_answer_checker",parts=parts))


DOMAIN_KEY = "junior_high.kangxuan_11_numbers"
OPERATIONS = {f"junior_kx_11_src{i:02}":i for i in range(4,38) if i not in ORIGINAL_ONLY | DRAWING}

def build(*,seed,domain_operation,constraints=None):
    order=OPERATIONS[domain_operation]
    if seed is None:
        seed=SystemRandom().getrandbits(32)
    if set(constraints or ()):
        raise ValueError("junior_kx_11_variant_has_no_source_content_overrides")
    payload=generate(order,seed)
    # Registry builds an auditable domain matrix; presentation is issued only by adapt.
    return dict(domain_operation=domain_operation,source_anchor_id=anchor(order),seed=seed,
        givens={"question":payload["question_text"],"visual_spec":payload["visual_spec"]},
        answer=payload["correct_answer"],validation_facts={"scope":"junior_high/kangxuan/1-1"})

def validate(matrix):
    try:
        return matrix == build(seed=matrix["seed"],domain_operation=matrix["domain_operation"])
    except (KeyError,TypeError,ValueError):
        return False

def adapt(matrix,*,domain_operation,**kwargs):
    if domain_operation!=matrix.get("domain_operation") or not validate(matrix):
        raise ValueError("junior_kx_11_invalid_domain_matrix")
    return generate(OPERATIONS[domain_operation],matrix["seed"])

def resolve_catalog(rows):
    """Resolve staging and chapter catalog to verified, deployment-local IDs only.

    Missing, duplicate or stale source causes the complete candidate to fail closed.
    Proof / drawing are never implied to be graded by the readiness of their source.
    """
    mapped={}
    for row in rows:
        i=reviewed_order(row)
        if i is None or i in mapped:
            return {}
        mapped[i]=int(row.id)
    if set(mapped)!=set(range(4,38)):
        return {}
    return {anchor(i):dict(textbook_example_id=mapped[i],source_anchor_id=anchor(i),skill_id=skill_for(i),
         stage=stage(i),worksheet_order=i-30 if i>=31 else None,
         operation=f"junior_kx_11_src{i:02}" if i not in ORIGINAL_ONLY | DRAWING else None,
         graded=i not in ORIGINAL_ONLY | DRAWING,needs_drawing_review=i in DRAWING|{8,10,11,33})
         for i in sorted(mapped)}
