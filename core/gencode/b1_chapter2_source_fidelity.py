"""Math tasks from B1 chapter 2 that need more than a generic point-slope item."""

from fractions import Fraction
from math import gcd
import random

from core.gencode.answer_contract_policy import build_line_equation_answer_contract
from core.gencode.domain_matrix_adapter import _line_equation_handwriting_ui_contract
from core.gencode.task_families import LINE_EQUATION_FAMILY


def _point(pt):
    return f"({pt[0]},{pt[1]})"


def _line_through(p, q):
    a, b = q[1]-p[1], p[0]-q[0]
    c = -a*p[0]-b*p[1]
    d = gcd(gcd(abs(a),abs(b)),abs(c))
    a,b,c = a//d,b//d,c//d
    if a < 0 or (a==0 and b<0):
        a,b,c = -a,-b,-c
    return a,b,c

def _equation(p,q):
    a,b,c=_line_through(p,q)
    terms=[]
    for coeff, var in ((a,"x"),(b,"y"),(c,"")):
        if not coeff:continue
        mag=str(abs(coeff)) if not var or abs(coeff)!=1 else ""
        terms.append(("-" if coeff<0 else "+" if terms else "")+mag+var)
    return "".join(terms)+"=0"


def _pair(rng):
    p = rng.randint(-6,6),rng.randint(-6,6)
    # Non-vertical two-point examples deliberate; vertical/horizontal lines
    # are practiced in their own skill, and no pair may name the same point.
    q = p[0]+rng.choice([-5,-3,-2,2,3,5]),p[1]+rng.choice([-5,-3,-1,1,3,5])
    return p,q


def make_source_question(skill, source, pt, seed):
    rng = random.Random(f"{seed}|b1-chapter-2|{source}")
    mode="short_answer"
    constraints={}
    choices=[]
    target_task = None
    if source in {4543,4551,4560}:
        target_task = "write_line_equation_from_two_points"
        p,q=_pair(rng)
        stem=f"試求通過 $A{_point(p)}$ 與 $B{_point(q)}$ 的直線方程式。"
        answer=_equation(p,q)
        check="linear_equation_equivalent_checker"
        kind="equation"
        explain=f"先用兩點求斜率，再代入其中一點，得到 ${answer}$。"
        constraints={"p":p,"q":q}
    elif source in {4549,4556}:
        target_task = "write_line_equation_from_point_slope"
        kind,check="multi_part","multi_part_answer_checker"
        answer={}; parts=[]; bodies=[]
        for j in (1,2):
            p,q=_pair(rng)
            m=Fraction(q[1]-p[1],q[0]-p[0])
            key=f"part_{j}"
            answer[key]=_equation(p,q)
            parts.append({"key":key,"label":f"({j}) 直線方程式","checker":"linear_equation_equivalent_checker"})
            bodies.append(f"({j}) 通過點 ${_point(p)}$，斜率為 ${m}$。")
        constraints={"parts":parts,"answer_shape":"multi_part"}
        stem="求下列直線的方程式。"+"".join(bodies)
        explain=f"各用點斜式，得 (1) ${answer['part_1']}$；(2) ${answer['part_2']}$。"
    elif source == 4546:
        target_task = "write_line_equation_from_slope_and_intercept"
        x0=rng.choice([-6,-4,-3,2,4,5])
        m=rng.choice([-3,-2,2,3])
        stem=f"已知直線的斜率為 ${m}$，且 x 截距為 ${x0}$。試求直線方程式。"
        answer=_equation((x0,0),(x0+1,m))
        check="linear_equation_equivalent_checker";kind="equation"
        explain=f"x 截距給出點 $({x0},0)$；把此點與斜率代入點斜式。"
    elif source in {4552,4558,4561}:
        target_task = "write_triangle_median_line_from_vertices"
        u=(rng.randint(-6,-1),rng.randint(-6,-1))
        v=(rng.randint(1,6),rng.randint(-6,-1))
        mid=((u[0]+v[0])//2,(u[1]+v[1])//2)
        v=(2*mid[0]-u[0],2*mid[1]-u[1])
        p=(mid[0]+rng.randint(-5,5),rng.randint(2,7))
        if (v[0]-u[0])*(p[1]-u[1]) == (v[1]-u[1])*(p[0]-u[0]):
            p=(p[0],p[1]+1)
        # A median is defined here even if the resulting line is vertical.
        if source==4561:
            stem=f"三角形 $ABC$ 的頂點為 $A{_point(p)}$、$B{_point(u)}$、$C{_point(v)}$。求 $BC$ 邊上的中線方程式。"
        else:
            intro="一塊三角形農地" if source==4552 else "三角形"
            stem=f"{intro} $ABC$ 的三頂點為 $A{_point(u)}$、$B{_point(p)}$、$C{_point(v)}$。求通過 $B$ 並平分面積的直線方程式。"
        answer=_equation(p,mid);check="linear_equation_equivalent_checker";kind="equation"
        constraints={"base_A":u,"base_B":v,"vertex":p,"midpoint":mid}
        explain=f"等高的兩個三角形要等面積，底邊必須等長。取底邊中點 ${_point(mid)}$，連到對面頂點。"
    elif source in {4522,4590}:
        a0=rng.choice([-4,-2,1,3,5])
        x0=rng.choice([-5,-3,2,4])
        if x0==a0:x0+=2
        m=rng.choice([2,3,-2,-3])
        y0=a0+m*(a0-x0)
        stem=f"直線通過 $A({x0},a)$ 與 $B(a,{y0})$，斜率為 ${m}$。求 $a$。"
        explain=f"由 $({y0}-a)/(a-{x0})={m}$，得 $a={a0}$。此時兩點的 x 坐標不同。"
        answer=a0;kind="integer";check="integer_checker"
        if source==4590:choices=[str(a0),str(a0-2),str(a0+1),str(a0+3)]
    elif source == 4606:
        a,b=rng.choice([(2,-3),(3,-2),(-2,3),(-3,2)])
        # Nonzero fixed constant makes the normalization unique.
        c=6
        x0,y0=rng.choice([(0,-c//b),(-c//a,0)])
        s=Fraction(-a,b);n=a+b
        stem=f"已知直線 $ax+by+{c}=0$ 通過點 ${_point((x0,y0))}$，且斜率為 ${s}$。求 $a+b$。"
        answer=n;kind="integer";check="integer_checker";choices=[str(n+j) for j in (0,-2,1,3)]
        explain=f"由斜率得 $-a/b={s}$，代入過點條件可得 $a={a}$、$b={b}$，所以 $a+b={n}$。"
    else:
        raise ValueError(f"unsupported B1 chapter 2 source: {source}")
    if choices:
        rng.shuffle(choices)
        answer="ABCD"[choices.index(str(answer))]
        choices=[{"label":k,"text":v} for k,v in zip("ABCD",choices)]
        mode=kind="single_choice";check="choice_label_checker"
    ui = _line_equation_handwriting_ui_contract(mode)
    ac={"answer_type":kind,"checker":check,"checker_key":check,"presentation_mode":mode,"ui_contract":ui}
    if kind == "equation":
        ac = build_line_equation_answer_contract(existing_ac=ac)
    routing = {"target_task": target_task, "task_family": LINE_EQUATION_FAMILY} if target_task else {}
    if "parts" in constraints:
        ac.update(parts=constraints["parts"],answer_shape="multi_part")
    return {"skill_id":skill,"component_id":f"src_{source}","textbook_example_id":source,
            "problem_type_id":pt,"seed":seed,"question":stem,"question_text":stem,
            "answer":answer,"correct_answer":answer,"choices":choices,"answer_type":kind,
            "presentation_mode":mode,"checker":check,"checker_key":check,"checker_type":check,
            "answer_contract":ac,"ui_contract":ui,"explanation":explain,"metadata":{"source_constraints":constraints},
            "source":"b1_chapter2_source_fidelity",**routing}
