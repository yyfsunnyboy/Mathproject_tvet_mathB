"""Source-label-only U04 candidate; not discoverable by production dispatch."""
from __future__ import annotations

from hashlib import sha256
from base64 import b64encode

from sympy import latex, pi, sin, cos, sqrt, simplify
from .domain import coefficients, equation_roots, extrema, TAU

SKILL_PHASE = "gh_SineAndCosineFunctionSuperposition"
SKILL_EXTREMA = "gh_UsingSuperpositionToFindExtrema"
WORKSHEET = tuple([f"tf{i}" for i in range(1,5)]+[f"b{i}" for i in range(1,7)]+[f"a{i}" for i in range(7,11)])
ORDER = tuple(k for i in range(1,8) for k in (f"ex{i}", f"pr{i}")) + WORKSHEET
FIGURED = frozenset({"ex7","pr7","b6","a7","a10"})
PHASE = frozenset({"ex1","pr1","ex2","pr2","tf1","tf2","b1","a10"})

META = {
    "ex1":("basic","positive_phase"), "pr1":("basic","positive_phase"),
    "ex2":("basic","negative_phase"), "pr2":("basic","negative_phase"),
    "ex3":("basic","global_extrema"), "pr3":("basic","global_extrema"),
    "ex4":("advanced","expand_before_extrema"), "pr4":("advanced","expand_before_extrema"),
    "ex5":("advanced","interval_extrema_and_positions"), "pr5":("advanced","interval_extrema_values_only"),
    "ex6":("advanced","equation_radian_roots"), "pr6":("advanced","equation_radian_roots"),
    "ex7":("advanced","model_then_optimize"), "pr7":("advanced","model_then_invert"),
}
META.update({key:("assessment",key) for key in WORKSHEET})
OWNERS = {key: SKILL_PHASE if key in PHASE else SKILL_EXTREMA for key in ORDER}


def _tex(v):
    return latex(simplify(v))


def _expr(a, b, c=0):
    """Keep source sine/cosine terms separate; students perform the phase rewrite."""
    terms = []
    for value, factor in ((a, r"\sin x"), (b, r"\cos x"), (c, "")):
        value = simplify(value)
        if value == 0:
            continue
        negative = value < 0
        magnitude = -value if negative else value
        coeff = "" if factor and magnitude == 1 else latex(magnitude)
        terms.append((negative, f"{coeff}{factor}"))
    return "".join(("-" if negative else "") + text if i == 0 else
                   (" - " if negative else " + ") + text
                   for i, (negative, text) in enumerate(terms)) or "0"


def _part(key,label,answer,checker="exact_scalar",choices=None):
    p = {"key":key,"label":label,"checker":checker}
    if choices is not None:
        p["choices"]=[{"label":"ABCDE"[i],"text":c} for i,c in enumerate(choices)]
    return p, answer


def _phase_parts(pairs):
    return [_part(f"p{i}",f"第 {i} 小題",[_tex(a),_tex(b)],"sine_form") for i,(a,b) in enumerate(pairs,1)]


def _simple_extrema(pairs):
    out=[]
    for i,(a,b) in enumerate(pairs,1):
        amp=sqrt(a*a+b*b)
        prefix = f"({i}) " if len(pairs) > 1 else ""
        out.extend((_part(f"max{i}",f"{prefix}最大值",_tex(amp)),_part(f"min{i}",f"{prefix}最小值",_tex(-amp))))
    return out


def _tag_eq(angles,tag):
    vals = [_tex(x) for x in angles]
    label = {"xmax": "最大值對應的 x", "xmin": "最小值對應的 x", "roots": "所有 x 解"}.get(tag.rstrip("12"), "x 值")
    if tag.endswith(("1","2")):
        label = f"({tag[-1]}) {label}"
    if len(vals)==1:
        return _part(tag,label,vals[0],"exact_radian")
    return _part(tag,label+"（用逗號分隔）",vals,"exact_radian_set")


def _seed_index(seed, n):
    return (seed-1)%n if seed else 0


def _content(key,seed):
    if key in {"ex1","pr1","ex2","pr2","b1"}:
        initial = {
            "ex1":[(2,pi/6)], "pr1":[(2,pi/3),(2,pi/4)],
            "ex2":[(2,-pi/3)], "pr2":[(2*sqrt(3),-pi/6),(sqrt(2),-pi/4)],
            "b1":[(4,5*pi/6),(sqrt(2),-3*pi/4)],
        }[key]
        if seed:
            pools={
                "ex1":[[(4,pi/4)],[(3,pi/6)],[(5,pi/3)]],
                "pr1":[[(3,pi/6),(4,pi/3)],[(5,pi/4),(6,pi/3)],[(7,pi/3),(3,pi/4)]],
                "ex2":[[(3,-pi/6)],[(4,-pi/4)],[(5,-pi/3)]],
                "pr2":[[(4,-pi/3),(5,-pi/6)],[(6,-pi/4),(3,-pi/3)],[(7,-pi/6),(4,-pi/4)]],
                "b1":[[(4,3*pi/4),(6,-5*pi/6)],[(6,2*pi/3),(3,-2*pi/3)],[(3,5*pi/6),(5,-3*pi/4)]],
            }
            initial=pools[key][_seed_index(seed,3)]
        pairs=[coefficients(r,phi) for r,phi in initial]
        stem="將各函數表成正弦函數的形式。\n"+"\n".join(
            rf"({i}) \(y={_expr(a,b)}\)。" for i,(a,b) in enumerate(pairs,1))
        hints=["先找振幅：將正弦與餘弦的係數各自平方後相加，再開根號。","比較係數求相位；先用正負號決定角在哪一象限。"]
        steps=hints+[
            rf"({i}) 比較係數後，可寫成 \(y={_tex(r)}\sin\left(x{'+' if phi>0 else '-'}{_tex(abs(phi))}\right)\)。"
            for i,(r,phi) in enumerate(initial,1)
        ]
        return stem,_phase_parts(pairs),steps
    if key in {"ex3","pr3","b2"}:
        pairs={"ex3":[(1,2),(-sqrt(3),1)],"pr3":[(3,-4),(-sqrt(6),-sqrt(2))],"b2":[(12,-5),(7,24)]}[key]
        if seed:
            p,q=([(5,12),(8,15),(9,40)],[(3,4),(7,24),(20,21)])
            a,b=p[_seed_index(seed,3)]; c,d=q[_seed_index(seed,3)]
            signs={"ex3":((1,1),(-1,1)),"pr3":((1,-1),(-1,-1)),"b2":((1,-1),(1,1))}[key]
            pairs=[(a*signs[0][0],b*signs[0][1]),(c*signs[1][0],d*signs[1][1])]
        stem="求各函數的最大值與最小值。\n"+"\n".join(
            rf"({i}) \(y={_expr(a,b)}\)。" for i,(a,b) in enumerate(pairs,1))
        return stem,_simple_extrema(pairs),["先求疊合振幅。正弦函數介於 −1 和 1 之間。"]
    if key in {"ex4","pr4","b3"}:
        scale, shift, adjust= (2,pi/6,2) if key!="pr4" else (1,pi/6,1)
        if seed:
            scale,shift,adjust=[(4,pi/6,1),(2,pi/3,3),(6,pi/6,2)][_seed_index(seed,3)]
        if key=="ex4":
            stem=rf"求 \(y={scale}\sin({_tex(shift)}-x)-{adjust}\cos x\) 的最大值與最小值。"
            a,b=-scale*cos(shift),scale*sin(shift)-adjust
        elif key=="pr4":
            stem=rf"求 \(y={scale}\cos({_tex(shift)}-x)-{adjust}\sin x\) 的最大值與最小值。"
            a,b=scale*sin(shift)-adjust,scale*cos(shift)
        else:
            stem=rf"求 \(y={scale}\sin(x+{_tex(shift)})-{adjust}\cos x\) 的最大值與最小值。"
            a,b=scale*cos(shift),scale*sin(shift)-adjust
        return stem,_simple_extrema([(a,b)]),["先用和角或差角公式展開，合併同類正弦、餘弦項，再求振幅。"]
    if key in {"ex5","pr5","b4"}:
        r,phi,offset,end={"ex5":(2,-pi/3,5,pi),"pr5":(sqrt(2),-pi/4,1,pi/2),"b4":(2*sqrt(3),pi/6,2,pi)}[key]
        if seed:
            r,phi,offset,end={
                "ex5":[(4,-pi/6,3,pi),(3,-pi/4,1,pi),(5,-pi/3,2,pi)],
                "pr5":[(4,-pi/6,2,pi/2),(3,-pi/3,3,pi/2),(5,-pi/4,4,pi/2)],
                "b4":[(4,pi/4,3,pi),(3,pi/6,1,pi),(5,pi/3,2,pi)],
            }[key][_seed_index(seed,3)]
        a,b=coefficients(r,phi)
        suffix="，並求其對應的 x 值" if key!="pr5" else ""
        stem=rf"求 \(y={_expr(a,b,offset)}\) 的最大值與最小值{suffix}。"+"\n"+rf"(1) \(0\le x<2\pi\)。 (2) \(0\le x\le {_tex(end)}\)。"
        out=[]
        for i,(right,closed) in enumerate(((TAU,False),(end,True)),1):
            ma,his,mi,los=extrema(r,phi,offset,0,right,right_closed=closed)
            out.append(_part(f"max{i}",f"({i}) 最大值",_tex(ma)))
            if key!="pr5": out.append(_tag_eq(his,f"xmax{i}"))
            out.append(_part(f"min{i}",f"({i}) 最小值",_tex(mi)))
            if key!="pr5": out.append(_tag_eq(los,f"xmin{i}"))
        return stem,out,["先找疊合後在區間內的最高點和最低點，也要比較兩端點；不包含的端點不能當作取得極值的位置。"]
    if key in {"ex6","pr6","b5"}:
        r,phi,ref={"ex6":(2,-pi/3,pi/6),"pr6":(sqrt(2),-pi/4,pi/4),"b5":(2,pi/6,-pi/2)}[key]
        if seed:
            r,phi,ref={
                "ex6":[(4,-pi/6,pi/4),(3,-pi/4,pi/6),(6,-pi/3,pi/3)],
                "pr6":[(3,-pi/6,pi/3),(5,-pi/4,pi/6),(4,-pi/3,pi/4)],
                "b5":[(4,pi/3,-pi/2),(3,pi/4,-pi/2),(6,pi/6,-pi/2)],
            }[key][_seed_index(seed,3)]
        a,b=coefficients(r,phi)
        left=r"0<x" if key=="b5" else r"0\le x"
        stem=rf"在 \({left}<2\pi\) 內，求方程式 \({_expr(a,b)}={_tex(r*sin(ref))}\) 的所有解。"
        roots=equation_roots(phi,ref,0,TAU,left_closed=key!="b5")
        return stem,[_tag_eq(roots,"roots")],["先把左式改寫成單一正弦，再找一個週期內符合條件的角；最後檢查是否在原範圍內。"]
    if key.startswith("tf"):
        k=int(key[-1])
        select=(seed-1)%3 if seed else 0
        claim = [
            [("可改寫成正弦函數的形式。",True),("不能改寫成單一正弦函數。",False),("振幅為 1。",False)],
            [(r"最小正週期為 \(\pi\)。",False),(r"最小正週期為 \(2\pi\)。",True),(r"最小正週期為 \(4\pi\)。",False)],
            [(r"最大值為 \(\sqrt2\)。",True),(r"最大值為 \(2\)。",False),(r"最大值為 \(1\)。",False)],
            [(r"圖形與直線 \(y=-2\) 不相交。",True),(r"圖形與直線 \(y=0\) 不相交。",False),(r"圖形與直線 \(y=2\) 不相交。",True)],
        ][k-1][select]
        amplitude=[1,1,2][select] if k in (1,2) else 1
        stem=rf"關於 \(y={_expr(amplitude,-amplitude)}\)，請判斷以下敘述。"+"\n"+claim[0]
        return stem,[_part("choice","判斷","A" if claim[1] else "B","single_choice",["○","×"])],["先比較正弦疊合的振幅、週期與值域，再判斷這一句。"]
    if key=="a8":
        n,deg=(8,1) if not seed else [(10,2),(12,3),(6,4)][_seed_index(seed,3)]
        stem=rf"求 \({_tex(n*sqrt(2)/2)}\sin {45-deg}^\circ+{_tex(n*sqrt(2)/2)}\cos {45-deg}^\circ\) 最接近的整數。"
        return stem,[_part("nearest","最接近的整數",str(n))],[rf"疊合成 \({n}\cos {deg}^\circ\)，再比較最接近的相鄰整數。"]
    if key=="a9":
        n=1 if not seed else [2,3,4][_seed_index(seed,3)]
        # Keep the textbook identity angle 20°; outside 20°, cos(a+30°)≠sin(2a),
        # so only rescale the numerator coefficients while retaining original reasoning.
        deg=20
        stem=rf"求 \(\frac{{{_tex(n*sqrt(3))}}}{{\sin {deg}^\circ}}-\frac{{{n}}}{{\cos {deg}^\circ}}\) 的值。"
        return stem,[_part("value","函數式的值",str(4*n))],["先通分。分子可用和角公式，分母使用正弦倍角公式。"]
    if key=="ex7":
        d=100
        choices=[r"\(200\sin x\)",r"\(200\cos x\)",r"\(100(\sin x+\cos x)\)",r"\(200(\sin x+\cos x)\)"]
        return None,[_part("choice","(1) 周長","D","single_choice",choices),_tag_eq([pi/4],"xmax"),_part("max","(2) 最大周長",_tex(2*d*sqrt(2)))],["由直角三角形找矩形兩個邊長，周長等於兩邊和的兩倍。"]
    if key=="pr7":
        choices=[r"\(2(\sin x+\cos x)\)",r"\(2\sqrt3(\sin x+\cos x)\)",r"\(2\sin x+2\sqrt3\cos x\)",r"\(2\sqrt3\sin x+2\cos x\)"]
        return None,[_part("choice","(1) 點 C 的高度","D","single_choice",choices),_tag_eq([pi/6],"x")],["高度是兩段邊的鉛直分量之和；解出角後別忘記題給的是開區間。"]
    if key=="b6":
        return None,[_part("expression","(1) 木橋總長",r"50+50\cos x+100\sin x","trig_linear"),_part("max","(2) 最長值",_tex(50+50*sqrt(5)))],["木橋長度等於 OD、OC 與 AB 的總和，再疊合含 x 的兩項。"]
    if key=="a7":
        choices=[r"\(AF=\sqrt{a^2+b^2}\)",r"\(BE=a\sin x\)",r"\(\angle CEF=\theta\)",r"\(CE=b\sin\theta\)",r"\(AD=\sqrt{a^2+b^2}\sin(x+\theta)\)"]
        return None,[_part("choice","選出所有正確選項",["A","B","E"],"multi_choice",choices)],["分開觀察直角三角形 AEF、ABE 與 CEF；每個式子都要用圖中的實際斜角檢查。"]
    if key=="a10":
        return None,[_part("period","(1) 週期",_tex(2*pi),"exact_radian"),_part("a","(2) a",_tex(sqrt(3))),_part("b","(2) b","-1")],["從最大、最小點相距半個週期開始，再把圖上的點代進函數求兩個係數。"]
    raise KeyError(key)


def build(key,seed,*,reviewed_source=None,figure_loader=None):
    if key not in META or type(seed) is not int or seed<0:
        raise ValueError("invalid U04 local source label or seed")
    stem, spec, hints = _content(key,0 if key in FIGURED else seed)
    if reviewed_source is not None:
        if reviewed_source.get("local_key")!=key or reviewed_source.get("skill_id")!=OWNERS[key]:
            raise ValueError("reviewed U04 source does not match the candidate label")
        if not seed or key in FIGURED:
            stem=reviewed_source["problem_text"]
        if key in {"ex7","pr7","a7"}:
            stem=_without_native_choices(key,stem)
    if not stem:
        raise ValueError("no verified figure/stem for this fixed local candidate")
    parts=[p for p,_ in spec]
    answer={p["key"]:value for p,value in spec}
    payload={
        "candidate_source_key":key,"skill_id":OWNERS[key],"question_text":stem,"answer":answer,
        "answer_contract":{"answer_type":"multi_part","parts":parts},
        "show_handwriting":True,
        "runtime_enabled":False,"publication_status":"pending_exact_source_binding",
        "keyboard_groups":["angle","trig","nth_root","set_braces"],
        "reference_solution":hints + [
            p["label"]+"："+(
                ", ".join(value) if p["checker"]=="multi_choice" else str(value) if p["checker"]=="single_choice"
                else r"\("+(", ".join(value) if isinstance(value,list) else str(value))+r"\)")
            for p,value in spec if p["checker"]!="sine_form"
        ],"tutor_hints":hints[:1],
    }
    if key in FIGURED:
        digest=reviewed_source.get("figure_sha256","")
        if not callable(figure_loader):
            raise ValueError("reviewed U04 figure loader required")
        raw=figure_loader(key,digest)
        if not isinstance(raw, bytes) or not raw.startswith(b"\x89PNG\r\n\x1a\n") or sha256(raw).hexdigest()!=digest:
            raise ValueError("reviewed U04 figure bytes changed")
        payload.update(image_base64="data:image/png;base64,"+b64encode(raw).decode("ascii"),
                       generator_mode="original_fallback",
                       figure_placement="stem" if key in {"ex7","pr7","a7"} else "stem_with_handwriting")
    if key in WORKSHEET:
        payload.update(chapter_position=WORKSHEET.index(key)+1,chapter_total=len(WORKSHEET),
                       records_skill_mastery=False,shows_total_score=False)
    return payload


def _without_native_choices(key,stem):
    # Source fidelity first: remove only recognized option blocks, not dependent subquestions.
    if key=="a7":
        return stem.split("\n(1)",1)[0]
    lines=stem.splitlines()
    return "\n".join(line for line in lines if not line.lstrip().startswith(("①","②","③","④")))


def apply_student_fields(q,key):
    contract=q["answer_contract"]
    parts=contract["parts"]
    first=parts[0]
    if len(parts)==1 and first["checker"] in {"single_choice","multi_choice"}:
        contract.update(answer_type=first["checker"],choices=first["choices"])
        q["choices"]=first["choices"]
    elif key in {"ex7","pr7"}:
        # A native SELECT cannot typeset LaTeX inside option rows. Use equivalent plain math.
        first["input_type"]="select"
        labels={
            "ex7":("200 sin x","200 cos x","100(sin x + cos x)","200(sin x + cos x)"),
            "pr7":("2(sin x + cos x)","2√3(sin x + cos x)","2 sin x + 2√3 cos x","2√3 sin x + 2 cos x"),
        }
        first["choices"]=[dict(c,text=f"({c['label']}) {txt}") for c,txt in zip(first["choices"],labels[key],strict=True)]
    if "image_base64" in q:
        q["requires_handwriting"]=True
        q["visual_spec"]={"kind":"image","placement":q["figure_placement"],
                          "usage":"practice_scratchpad_background","handwriting_allowed":True}
    return q
