"""Original, isolated single-objective integer diagnostic item candidates.

Only mathematical content and an answer-contract shape, never a claim of
empirically pure single-KC attribution. No DB, web or student data.
"""
from random import Random
from fractions import Fraction
from typing import Any

PREFIX="mathb.kc.integer."
TYPES={
    "sign": ("sign", "辨認正負零", "choice"),
    "opposite": ("opposite","相反數","number"),
    "magnitude": ("magnitude","求非負量值","number"),
    "magnitude-distance": ("magnitude","由到零的距離求量值","number"),
    "magnitude-compare": ("magnitude-compare","比較已給非負量值","choice"),
    "natural-sub": ("natural-sub","非負整數相減","number"),
    "line-locate": ("line-locate","數線座標報讀","number"),
    "line-place": ("line-place","由整數選數線位置","choice"),
    "result-sign": ("result-sign","已知量值關係選結果符號","choice"),
    "line-direction": ("line-direction","辨認正負移動方向","choice"),
    "line-move": ("line-move","已給方向的數線移動","number"),
    "cancel-pair": ("cancel-pair","辨認零配對","choice"),
    "cancel-count": ("cancel-count","配對後剩餘個數","number"),
    "cancel-sign": ("cancel-sign","剩餘籌碼的結果符號","choice"),
    "unlike-add-positive": ("unlike-add","異號加法正結果","number"),
    "unlike-add-negative": ("unlike-add","異號加法負結果","number"),
    "unlike-add-zero": ("unlike-add","異號加法零結果","number"),
}
def fmt(n):return f"({n})" if n<0 else str(n)
def build(item_type:str,seed:int)->dict[str,Any]:
    kc,name,mode=TYPES[item_type]
    r=Random(seed)
    a,b=r.randint(2,15),r.randint(1,15)
    x=r.randint(-15,15)
    visual=None; options=None
    if item_type=="sign":
        prompt=f"{x} 是哪一類的數？"; options=["正數","負數","零"]; ans="A" if x>0 else "B" if x<0 else "C"; givens=dict(x=x)
    elif item_type=="opposite":
        prompt=f"{x} 的相反數是多少？";ans=-x;givens=dict(x=x)
    elif item_type in ("magnitude","magnitude-distance"):
        prompt=f"|{x}| 的值是多少？" if item_type=="magnitude" else f"數線上 {x} 到原點的距離是多少個單位？";ans=abs(x);givens=dict(x=x)
    elif item_type=="magnitude-compare":
        # No signed conversion required; ask only relation of explicit magnitudes.
        if seed%3==0:b=a
        prompt=f"{a} 和 {b}，哪一個比較大？";options=["前面的數","後面的數","兩數相等"];ans="A" if a>b else "B" if b>a else "C";givens=dict(a=a,b=b)
    elif item_type=="natural-sub":
        a,b=max(a,b),min(a,b)
        prompt=f"計算 {a} − {b}。";ans=a-b;givens=dict(a=a,b=b)
    elif item_type in ("line-locate","line-place"):
        x=r.choice([n for n in range(-8,9) if n])
        lines=[dict(through_points=[[-10,0],[10,0]],extend=False,color="#334155")]
        for n in range(-9,10):
            lines.append(dict(through_points=[[n,-.12],[n,.12]],extend=False,color="#334155"))
        points=[dict(x=n,y=-.38,label=str(n),label_only=True) for n in (-9,0,9)]
        if item_type=="line-locate":
            prompt="觀察數線，每格代表 1 個單位。P 的坐標是多少？"
            points.append(dict(x=x,y=0,label="P"))
            ans=x;givens=dict(x=x)
        else:
            positions=sorted([x]+r.sample([v for v in range(-8,9) if v not in (x,0)],2))
            letters=["P","Q","R"]
            points.extend(dict(x=v,y=0,label=l) for v,l in zip(positions,letters))
            options=[l+" 點" for l in letters]
            ans="ABC"[positions.index(x)]
            prompt=f"觀察數線，每格代表 1 個單位。哪個點的坐標是 {x}？"
            givens=dict(x=x)
        visual=dict(kind="number_line_canvas",x_range=[-10,10],y_range=[-1,1],axis_range=dict(min=-10,max=10),lines=lines,points=points,editable=True,show_grid=False,show_cartesian_axes=False,render_explicit_line_styles=True)
    elif item_type=="result-sign":
        # Explicit relation supplied: no additional magnitude calculation.
        relation=seed%3
        a,b=(9,-3) if relation==0 else (3,-9) if relation==1 else (5,-5)
        if seed%2:a,b=b,a
        description=("正數的絕對值較大","負數的絕對值較大","兩數的絕對值相等")[relation]
        options=["正數","負數","零"];ans="ABC"[relation]
        prompt=f"一正一負的兩數相加，已知{description}。和是正數、負數或零？"
        givens=dict(relation=relation,a=a,b=b)
    elif item_type=="line-direction":
        x=r.choice([n for n in range(-15,16) if n])
        prompt=f"在數線上，加 {fmt(x)} 時，移動的方向是什麼？"
        options=["向右","向左"];ans="A" if x>0 else "B";givens=dict(x=x)
    elif item_type=="line-move":
        start=r.randint(2,8)*(1 if seed%2==0 else -1)
        relation=seed%3
        if relation==0:direction="左" if start>0 else "右";steps=abs(start)+r.randint(1,3)
        elif relation==1:direction="左" if start>0 else "右";steps=abs(start)
        else:direction="左" if start>0 else "右";steps=r.randint(1,abs(start)-1)
        prompt=f"從數線上 {start} 的位置向{direction}移動 {steps} 格（每格 1 單位）。最後的坐標是多少？"
        ans=start+steps if direction=="右" else start-steps;givens=dict(start=start,direction=direction,steps=steps)
    elif item_type=="cancel-pair":
        # Conceptual zero pair, no symbolic magnitude comparison needed.
        choices=[["一枚 +1、一枚 −1","兩枚 +1","兩枚 −1"],["兩枚 +1","一枚 +1、一枚 −1","兩枚 −1"],["兩枚 −1","兩枚 +1","一枚 +1、一枚 −1"]]
        idx=seed%3; options=choices[idx]; ans="ABC"[idx]
        prompt="哪一組正負籌碼可以配成總值 0 的一對？";givens=dict(correct_index=idx)
    elif item_type=="cancel-count":
        p,n=r.randint(1,15),r.randint(1,15)
        paired=min(p,n)
        prompt=f"有 {p} 枚 +1 籌碼和 {n} 枚 −1 籌碼。已經配成 {paired} 組一正一負的零對，移走這些零對後，共剩幾枚籌碼？"
        ans=abs(p-n);givens=dict(positive=p,negative=n,paired=paired)
    elif item_type=="cancel-sign":
        relation=seed%3
        remaining=r.randint(1,12) if relation!=2 else 0
        desc=f"只剩 {remaining} 枚 +1 籌碼" if relation==0 else f"只剩 {remaining} 枚 −1 籌碼" if relation==1 else "沒有籌碼剩下"
        prompt=f"正負籌碼配對抵銷後，{desc}。總值是正數、負數或零？"
        options=["正數","負數","零"];ans="ABC"[relation];givens=dict(relation=relation,remaining=remaining)
    else:
        small=r.randint(1,12);large=small+r.randint(1,12)
        if item_type=="unlike-add-positive":a,b=large,-small
        elif item_type=="unlike-add-negative":a,b=small,-large
        else:a,b=small,-small
        if seed%2:a,b=b,a
        prompt=f"計算 {fmt(a)} + {fmt(b)}。";ans=a+b;givens=dict(a=a,b=b)
    out=dict(item_id="pilot.diag."+item_type,item_type=item_type,kc_id=PREFIX+kc,seed=seed,question_text=prompt,answer=str(ans),givens=givens,attribution_status="candidate_single_objective",routing_enabled=False,source="mathb-original-math")
    if visual is not None:out["visual_spec"]=visual
    if options:
        correct_text=options["ABC".index(ans)]
        r.shuffle(options)
        out["answer"]="ABC"[options.index(correct_text)]
        out["choices"]=[dict(label="ABC"[i],text=t) for i,t in enumerate(options)]
        out["answer_contract"]=dict(answer_type="single_choice",checker="choice_label_checker")
    else:out["answer_contract"]=dict(answer_type="number",checker="numeric_checker",equivalence_type="numeric_exact")
    return out

def check(item:dict,submission:Any):
    """Only prototype input QA; production checker is separately exercised."""
    if not isinstance(submission,str) or not submission.strip():return None
    s=submission.strip().replace("−","-")
    if item["answer_contract"]["answer_type"]=="single_choice":
        valid={c["label"] for c in item["choices"]}
        return s==item["answer"] if s in valid else None
    if len(s)>80:return None
    try:return Fraction(s)==Fraction(item["answer"])
    except (ValueError,ZeroDivisionError):return None