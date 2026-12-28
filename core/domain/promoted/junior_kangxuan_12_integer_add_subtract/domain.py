"""Derived Kangxuan 1-2 integer-operation practice, bound to reviewed source anchors."""
from __future__ import annotations

import json
from random import Random, SystemRandom

from core.junior_kangxuan_11_candidate import _axis

DOMAIN_KEY = "junior_high.kangxuan_12_integer_add_subtract"
SKILLS = tuple("jh_數學1上_" + name for name in (
    "IntegerAdditionOperation", "IntegerSubtractionOperation",
    "MixedIntegerAdditionAndSubtraction", "DistanceBetweenTwoPointsOnNumberLine",
))
SCOPE = ("junior_high", "數學1上", "1 整數的運算", "1-2 整數的加減")
EXAMPLES = dict(zip((1,3,5,7,11,13,16,18,21,23,25,27,29), range(1,14)))
ASSESSMENT = set(range(35,39))
ADVANCED = {5,6,9,11,12,15,16,17,18,19,20,21,22,23,24,27,28}
GROUPS = (set(range(1,13))|{31}, {13,14,15,33,36},
          set(range(16,25))|{32,35,38}, set(range(25,31))|{34,37})
OPERATIONS = {f"junior_kx_12_src{i:02}":i for i in range(1,39)}


def mastery_for(order):
    # Keep each verified source/operation available, but matched classroom
    # examples and drills count only once for these identical methods.
    canonical = {4:3,8:7}.get(order,order)
    return f"junior_kx_12_src{canonical:02}"


def skill_for(order):
    return next((skill for skill, orders in zip(SKILLS,GROUPS) if order in orders), None)


def anchor(order):
    if skill_for(order) is None:
        raise ValueError("bad_source_position")
    if order in ASSESSMENT:
        kind,number="exercise",order-34
    elif order in EXAMPLES:
        kind,number="example",EXAMPLES[order]
    else:
        kind,number="in_class_practice",order-sum(i<=order for i in EXAMPLES)
    return f"junior_high_math_jh_1_up_1-2_{kind}_{number:03}_{order:03}"


def stage(order):
    return "assessment" if order in ASSESSMENT else "advanced" if order in ADVANCED else "basic"


def _p(x):
    return f"({x})" if x < 0 else str(x)


def generate(order,seed):
    if skill_for(order) is None:
        raise ValueError("bad_source_position")
    r=Random(seed if order not in {4,8} else seed ^ (order << 13))
    a,b,c=r.sample(range(2,9),3)
    n,t,k=r.sample(range(13,95),3)
    low, large=-r.randint(100,900),r.randint(100,900)
    visual=None; kinds=[]; labels=[]; ref=[]; operands=[]
    stem="依序求各式的值。"
    if order in (1,2,5,6):
        x,y={1:(-a,-b),2:(-b,-c),5:(a,-b),6:(-b,a)}[order]
        stem=f"從 0 出發，在手寫數線上依序表示 {_p(x)}、{_p(y)} 兩段移動，再填 {_p(x)} + {_p(y)} 的結果。"
        values=[x+y]
        labels=["結果"]
        ref=[f"先移到 {x}，再往{'右' if y>0 else '左'}移 {abs(y)} 格，到 {x+y}。"]
        visual=_axis([],bounds=(min(-3,x,x+y)-2,max(3,x,x+y)+2))
    elif order in (3,4):
        operands=[(f"{_p(-a)} + {_p(-b)}",-a-b),(f"{_p(-n)} + {_p(-t)}",-n-t)]
    elif order in (7,8):
        operands=[(f"{n} + {_p(-a)}",n-a),(f"{_p(-t)} + {b}",-t+b)]
    elif order==9:
        stem=f"有同學說：『無論整數 x 是什麼，{n}+x 一定大於 {n}。』這一定成立嗎？請在手寫區舉出理由。"
        values=[False];kinds=["bool"];labels=["是否成立"]
        ref=[f"取 x=0，{n}+0={n}，已不是嚴格大於。"]
    elif order==10:
        operands=[(f"{_p(-n)}+0",-n),(f"0+{_p(-t)}",-t),
                  (f"{_p(-a)}+{a}",0),(f"{b}+{_p(-b)}",0)]
    elif order==11:
        gap=100-n
        operands=[(f"{_p(-n)}+{large}+{_p(-gap)}",large-100)]
    elif order==12:
        operands=[(f"{n}+{_p(-t)}+{_p(-n)}",-t),
                  (f"{_p(-a)}+{large}+{_p(-b)}",large-a-b)]
    elif order in (13,14):
        first,second=sorted((n,t))
        x,y=((-k,-b) if order==13 else (-a,-k))
        operands=[(f"{first}-{second}",first-second),(f"{n}-{_p(-a)}",n+a),
                  (f"{_p(-t)}-{b}",-t-b),(f"{_p(x)}-{_p(y)}",x-y)]
    elif order==15:
        stem=f"請判斷整數減法是否滿足 (1) 交換律、(2) 結合律。可在手寫區用 {n}、{a}、{b} 舉反例。"
        labels=["交換律","結合律"];values=[False,False];kinds=["bool","bool"]
        ref=[f"{n}−{a}={n-a}，{a}−{n}={a-n}；兩者不等。",
             f"({n}−{a})−{b}={n-a-b}，{n}−({a}−{b})={n-a+b}；兩者不等。"]
    elif order==16:
        operands=[(f"{_p(-n)}-{_p(-a)}+{n-a}",0),(f"{_p(low)}-{t}-{_p(low-b)}",b-t)]
    elif order==17:
        operands=[(f"{_p(low)}+{n}-{_p(low+a)}",n-a),
                  (f"{large}+{_p(-a)}-{b}+{a}",large-b)]
    elif order==18:
        operands=[(f"|-{a}|−|-{n}|−{t}",a-n-t),
                  (f"{n}+|{_p(-t)}+{a}|−{b}",n+t-a-b)]
    elif order==19:
        operands=[(f"{_p(-n)}−|-{a}|+{_p(-b)}",-n-a-b),
                  (f"|-{n}|−{_p(-t)}−|−{k}+{c}|",n+t-k+c)]
    elif order==20:
        stem=f"比較 {n}−|-{a}| 和 {n}−{_p(-a)} 的運算結果。兩式相同嗎？"
        values=[False];kinds=["bool"];labels=["是否相同"]
        ref=[f"第一式={n-a}，第二式={n+a}，兩者不相同。"]
    elif order in (21,22,23):
        stem="依序判斷同一小題的兩式是否等值。"
        if order==21:
            pairs=[(f"−({a}+{b})",f"−{a}−{b}",-a-b),
                   (f"−({a}−{b})",f"−{a}+{b}",-a+b)]
        elif order==22:
            pairs=[(f"−(−{a}+{b})",f"{a}−{b}",a-b),
                   (f"−(−{a}−{b})",f"{a}+{b}",a+b)]
        else:
            pairs=[(f"{c}+(−{a}+{b})",f"{c}−{a}+{b}",c-a+b),
                   (f"{_p(-c)}−(−{a}+{b})",f"{_p(-c)}+{a}−{b}",-c+a-b)]
        stem+=" "+"；".join(f"({i}) {left} 和 {right}" for i,(left,right,_) in enumerate(pairs,1))+"。"
        values=[True,True];kinds=["bool","bool"]
        ref=[f"({i}) 兩式的值都是 {value}。" for i,(_,_,value) in enumerate(pairs,1)]
    elif order==24:
        operands=[(f"{large}−({n}+{large})",-n),
                  (f"{_p(low)}−({t}−{-low+a})",a-t)]
    elif order in (25,26):
        x,y=(-a,b) if order==25 else (-n,-t)
        stem=f"數線上 A({x})、B({y}) 兩點相距多少？";values=[abs(x-y)]
        labels=["距離"];ref=[f"距離是 |{x}−{_p(y)}|={abs(x-y)}。"]
    elif order in (27,28):
        x= n if order==27 else a
        distance=b if order==27 else a+c
        stem=f"數線上 B({x}) 與 A(x) 相距 {distance}。列出 x 的所有可能值，以逗號分隔。"
        values=[(x-distance,x+distance)]; kinds=["set"]; labels=["所有坐標"]
        ref=[f"A 在 B 左、右各 {distance} 格，所以坐標是 {x-distance} 或 {x+distance}。"]
    elif order in (29,30,37):
        mid=(-a if order==29 else b) if order!=37 else r.choice((-a,a))
        span=abs(mid)+c
        x,y=mid-span,mid+span
        stem=f"數線上 A({x})、B({y})。"
        if order==37:
            stem+="求 A、B 的距離，以及兩點的中點坐標。"; values=[y-x,mid]; labels=["距離","中點"]
        else:
            stem+="求兩點的中點坐標。";values=[mid];labels=["中點"]
        ref=[f"等距分點的坐標是 ({x}+{_p(y)})÷2={mid}。"]
        if order==37: ref.insert(0,f"距離 |{y}−{_p(x)}|={y-x}。")
    elif order==31:
        stem=f"判斷：兩負數相加，{_p(-a)}+{_p(-b)} 等於 −({a}−{b}) 嗎？";values=[False];kinds=["bool"]
        ref=[f"實際應把兩個絕對值相加並保留負號，得 {-a-b}。"]
    elif order==32:
        name1,name2=r.choice((("m","n"),("s","t"),("p","q")))
        stem=f"對每一組整數 {name1}、{name2}，−({name1}−{name2}) 都等於 {name2}−{name1} 嗎？";values=[True];kinds=["bool"]
        ref=[f"括號前的負號同時改變兩項的符號，得到 −{name1}+{name2}。"]
    elif order==33:
        stem=f"有人宣稱整數減法同時有交換律與結合律。可用 {n}、{a}、{b} 檢查；這個全稱命題正確嗎？";values=[False];kinds=["bool"]
        ref=[f"例如 {n}−{a}={n-a}，反過來是 {a-n}，兩者不等，宣稱不成立。"]
    elif order==34:
        name=r.choice(("u","v","w"))
        stem=f"若數線上兩點的坐標是 {name} 與 −{name}，無論 {name} 取何值，中點都是 0 嗎？例如可取 {a} 檢查。"
        values=[True];kinds=["bool"];ref=[f"中點是 ({name}−{name})÷2，恆為 0。"]
    elif order==35:
        operands=[(f"{_p(-a)}+{n}",n-a),(f"{_p(-b)}−{t}",-b-t),
                  (f"{_p(-a)}+{k}+{_p(-b)}",k-a-b),
                  (f"{_p(low)}+{n}+{large}+{_p(-t)}",low+n+large-t),
                  (f"{_p(-a)}−[{_p(low)}+{_p(-b)}]",-a-low+b),
                  (f"{_p(-a)}+|-{n}|−[{t}+{_p(-b)}]",-a+n-t+b)]
    elif order==36:
        n=r.randint(30,42)
        b=r.randint(2,19)
        stem=f"某地白天 {n}°C，另一地低溫是 −{b}°C。白天較高溫比低溫高幾度？"
        values=[n+b];labels=["溫差"];ref=[f"{n}−{_p(-b)}={n+b}（°C）。"]
    elif order==38:
        base=100*large; shift=100*a
        stem=(f"計算 {base}−{shift+b}+{c}。兩位同學的第一步如下："
              f"甲：{base}−({shift+b}+{c})；乙：{base}−{shift}+{b}+{c}。"
              "分別判斷甲、乙的第一步是否等值；錯誤步驟的修正可寫在手寫區。")
        values=[False,False];kinds=["bool","bool"];labels=["甲","乙"]
        ref=[f"甲誤將要加的 {c} 改成減去；乙拆開減數後應減 {b}。"
             f"正確為 {base}−{shift}−{b}+{c}={base-shift-b+c}。"]
    else:
        raise ValueError("unimplemented_source_position")
    if operands:
        values=[y for _,y in operands]
        stem+=" "+"；".join(f"({i}) {expr}" for i,(expr,_) in enumerate(operands,1))+"。"
        ref=[f"({i}) {expr}={y}" for i,(expr,y) in enumerate(operands,1)]
    parts=[]; answers={}
    for i,value in enumerate(values):
        key=f"part_{i+1}"; kind=kinds[i] if kinds else "numeric"
        checker,eq={"numeric":("rational_checker","numeric_exact"),"bool":("text_short_checker","normalized_string"),
                    "set":("solution_set_checker","unordered_solution_set")}[kind]
        part=dict(key=key,label=labels[i] if labels else str(i+1),checker=checker,checker_key=checker,equivalence_type=eq)
        if kind=="bool":
            part.update(input_type="select",choices=["是","否"])
            value="是" if value else "否"
        if kind=="set":
            part.update(solution_members="exact_rational",reject_duplicate_members=True)
            value=",".join(map(str,value))
        answers[key]=str(value)
        parts.append(part)
    return dict(question_text=stem,question=stem,answer=answers,correct_answer=answers,
                problem_type_id=f"junior_kx_12_src{order:02}",component_id=anchor(order),
                answer_contract=dict(answer_type="multi_part",checker="multi_part_answer_checker",parts=parts),
                answer_type="multi_part",presentation_mode="multiple_inputs",reference_solution=ref,
                visual_spec=visual,handwriting_allowed=True,source_kind=stage(order),variation_available=True)


def build(*,seed,domain_operation,constraints=None):
    seed=SystemRandom().getrandbits(32) if seed is None else seed
    question=generate(OPERATIONS[domain_operation],seed)
    return {"domain_operation":domain_operation,"answer":question["correct_answer"],"givens":{"seed":seed}}


def validate(matrix):
    try:
        return build(seed=matrix["givens"]["seed"],domain_operation=matrix["domain_operation"])==matrix
    except (KeyError,TypeError,ValueError):
        return False


def adapt(matrix,*,domain_operation,**_):
    if matrix.get("domain_operation")!=domain_operation or not validate(matrix):
        raise ValueError("invalid_u12_matrix")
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
    if set(mapped)!=set(range(1,39)):
        return {}
    return {anchor(i):dict(textbook_example_id=mapped[i],source_anchor_id=anchor(i),skill_id=skill_for(i),
              operation=f"junior_kx_12_src{i:02}",mastery_type=mastery_for(i),stage=stage(i),worksheet_order=i-34 if i in ASSESSMENT else None,
              graded=True) for i in sorted(mapped)}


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
