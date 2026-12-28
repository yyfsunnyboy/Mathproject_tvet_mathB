"""Local source-mode alignment and explicit fraction typography."""
import re
from fractions import Fraction as F
from random import Random
from . import chapter2_fraction_generators as G
KINDS=G.KINDS

def fraction_tex(text):
    if not isinstance(text,str):return text
    # Only transform printed mathematical fractions; preserve Chinese prose and labels.
    pat=r"(?<![\w\\])([−-]?\d+)\s+(\d+)/(\d+)(?![\d/])"
    text=re.sub(pat,lambda m:r"\("+m[1].replace("−","-")+r"\frac{"+m[2]+"}{"+m[3]+r"}\)",text)
    pat=r"(?<![\w\\])([−-]?)(\d+|□[₁₂₃]|[a-zA-Z])/(?:\(([−-]?\d+)\)|(\d+|□[₁₂₃]))(?![\d/])"
    def t(m):
        def tex(v):
            if v.startswith("□"):return r"\square_{"+str("₁₂₃".index(v[-1])+1)+"}"
            return v.replace("−","-")
        return r"\("+m[1].replace("−","-")+r"\frac{"+tex(m[2])+"}{"+tex(m[3] or m[4])+r"}\)"
    return re.sub(pat,t,text)

def generate(kind,seed):
    q=G.generate(kind,seed)
    r=Random(f"aligned-fractions-{kind}-{seed}")
    if kind=="23_b01b":
        w=r.randint(2,6);f=F(r.randint(1,8),r.randint(9,13));n=w*f.denominator+f.numerator
        p,d=f.numerator,f.denominator;t,u,v=r.sample(range(2,8),3)
        q.update(stem=f"在空格填入整數，使等式成立：−{w} {p}/{d} = −{w} {p*t}/□₁ = {-n*u}/□₂ = □₃/{d*v}",
          answer={"x":str(d*t),"y":str(d*u),"z":str(-n*v)},
          fields=[{"key":k,"label":lab,"mode":"numeric","form":"integer"} for k,lab in (("x","□₁"),("y","□₂"),("z","□₃"))],
          givens={"whole":w,"p":p,"d":d,"t":t,"u":u,"v":v},
          reference_steps=["根據等值分數規則，同乘分子與分母；負帶分數先轉為負假分數。"])
    if kind=="23_b09a":
        a=F(r.randint(2,7),r.randint(8,13));b=-F(r.randint(1,6),r.randint(7,11));c=F(r.randint(1,5),r.randint(6,10));v=a-b*c
        q.update(stem=f"計算 {a} − ({b}) × {c}。",answer={"v":str(v)},givens={"a":str(a),"b":str(b),"c":str(c)},reference_steps=[f"先乘法，{b}×{c}={b*c}，再相減，結果 {v}。"])
    if kind=="ch2_e01":
        left,right,gap,unit=(F(r.randint(11,39),10),F(r.randint(13,46),10),F(r.randint(4,18),10),F(r.randint(31,97),100));n=r.randint(3,9);v=left+right+gap+n*unit
        q.update(stem=f"一條展示牆由左端長 {float(left):.1f} 公尺、{n} 個各長 {float(unit):.2f} 公尺的展板、分隔區長 {float(gap):.1f} 公尺、右端長 {float(right):.1f} 公尺組成，所有區段不重疊。整面牆長幾公尺？",
            answer={"v":str(v)},givens={"left":str(left),"right":str(right),"gap":str(gap),"unit":str(unit),"n":n},reference_steps=[f"相同展板總長 {n}×{unit}；加上三個固定區段，得 {v} 公尺。"])
    if kind=="ch2_l03":
        plan=q["answer"]["plan"]
        q.update(stem=q["stem"].replace("應付多少元？",""),answer_mode="single_choice",answer={"甲":"A","乙":"B"}[plan],
          choices=[{"label":"A","text":"甲方案"},{"label":"B","text":"乙方案"}],fields=None)
    q["stem"]=fraction_tex(q["stem"])
    for opt in q.get("choices") or []:
        if isinstance(opt,dict):opt["text"]=fraction_tex(opt["text"])
    for field in q.get("fields") or []:
        field["label"]=fraction_tex(field.get("label","答案"))
        if field.get("form")=="simplest":field["mode"]="simplest_fraction"
        if field.get("form")=="integer":field["mode"]="numeric"  # exact rational equality to integer, accepted as equivalent
    return q
