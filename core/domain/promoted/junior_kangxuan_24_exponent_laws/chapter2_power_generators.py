
"""Original abstract rational powers and exponent-law questions.""" 
from random import Random
from fractions import Fraction as F
from math import prod
KINDS=("24_b01","24_b02a","24_b02b","24_b03","24_b04a","24_b04b","24_b04c","24_b04d","24_b05a","24_b05b","24_m01","24_m02","ch2_u06","ch2_k02b","ch2_k02c")
def show(f):return str(F(f))
def p(f):return f"({show(f)})"
def q(k,s,stem,ans,g,fields=None,choices=None,mode="multi_field",steps=None):
    return dict(kind=k,seed=s,stem=stem,answer_mode=mode,answer=ans,givens=g,fields=fields,choices=choices,reference_steps=steps or [])
def nums(k,s,stem,values,g):
    return q(k,s,stem,{f"f{i}":show(v) for i,v in enumerate(values,1)},g,[dict(key=f"f{i}",label=f"第 {i} 格" if len(values)>1 else "答案",mode="numeric") for i in range(1,len(values)+1)])
def order(k,s,base,es,r):
    es=list(es);r.shuffle(es);labels=list("ABCD")[:len(es)]
    vals={l:base**e for l,e in zip(labels,es)}
    want=sorted(labels,key=vals.get,reverse=True)
    return q(k,s,"將下列各式由大到小排列，依序填入代號："+"、".join(f"{l}：{p(base)}^{e}" for l,e in zip(labels,es)),{f"f{i}":v for i,v in enumerate(want,1)},dict(base=show(base),exponents=dict(zip(labels,es))),fields=[dict(key=f"f{i}",label=f"第 {i} 個",mode="select",choices=labels) for i in range(1,len(es)+1)],steps=["注意底數正負、指數奇偶以及量值。"])
def generate(k,s):
    if k not in KINDS:raise KeyError(k)
    r=Random(f"wb24-{k}-{s}")
    a,b,c,d=r.sample(range(2,10),4)
    if k=="24_b01":
        x=F(a,10);y=-F(b,c);z=F(1)+F(c,d);m=r.randint(2,5);n=r.choice([2,4]);h=r.randint(2,5)
        tests=[(f"{float(x):.1f}^{m}",x,m,1),(f"{p(y)}^{n}",y,n,1),(f"-{p(z)}^{h}",z,h,-1),(f"{a*b}^0",F(a*b),0,1)]
        return nums(k,s,"計算下列乘方：\n"+"\n".join(f"({i}) {t[0]}" for i,t in enumerate(tests,1)),[sign*v**e for _,v,e,sign in tests],dict(items=[(show(v),e,sign,t) for t,v,e,sign in tests]))
    if k=="24_b02a":return order(k,s,F(a+b,b),r.sample(range(2,7),3),r)
    if k=="24_b02b":return order(k,s,F(a,10),r.sample(range(2,7),3),r)
    if k=="24_b03":
        x=-F(a,b);m=r.randrange(3,7,2);n=m-1
        value=x**m/x**n*(-c)**2+d**3
        stem=f"計算 {p(x)}^{m} ÷ {p(x)}^{n} × (-{c})^2 + {d}^3。"
        return nums(k,s,stem,[value],dict(x=show(x),m=m,n=n,c=c,d=d))
    if k.startswith("24_b04"):
        x=k[-1];m=r.randint(2,7);n=r.randint(1,m);base=-F(a,b)
        if x=="a":text=f"{a}^{m} × {a}^{n} = {a}^□";want=[m+n]
        elif x=="b":text=f"(-{a})^{m} ÷ (-{a})^{n} = (-{a})^□";want=[m-n]
        elif x=="c":text=f"[{p(base)}^{m}]^{n} = {p(base)}^□";want=[m*n]
        else:
            left,right=F(a,b),-F(c,d)
            if abs(left*right)==1: right*=2
            text=f"[{p(left)} × {p(right)}]^{m} = {p(left)}^□ × {p(right)}^□"
            return nums(k,s,"依乘積的乘方指數律展開，兩格填相同的指數： "+text,[m,m],dict(m=m,n=n,rule=x))
        return nums(k,s,"填入正確指數： "+text,want,dict(m=m,n=n,rule=x))
    if k=="24_b05a":
        p0=r.choice([2,3,5]);n=r.randint(2,4);m=r.randint(2,4);q0=r.randint(2,6)
        value=(p0**n*q0)**m/ F((-(p0**(n*m//2)))**2) if n*m%2==0 else None
        # Ensure even total exponent for a clean power-law cancellation.
        if n*m%2:n+=1
        k0=n*m//2;value=F((p0**n*q0)**m,(-(p0**k0))**2)
        return nums(k,s,f"計算 ({p0}^{n} × {q0})^{m} ÷ (-{p0}^{k0})^2。",[value],dict(p=p0,n=n,m=m,q=q0,k=k0))
    if k=="24_b05b":
        x=F(a,b);y=-F(b*c,a);m=r.randint(2,5);n=r.randint(1,m)
        return nums(k,s,f"計算 {p(x)}^{m} × {p(y)}^{m} ÷ (-{c})^{n}。",[(x*y)**m/(-c)**n],dict(x=show(x),y=show(y),m=m,n=n,c=c))
    if k=="24_m01":return order(k,s,-F(a+b,b),[2,3,4,5],r)
    if k=="24_m02":
        m=r.randint(2,8);n=r.randint(m*2,m*2+8)
        v=4**m*5**n
        return nums(k,s,f"正整數 A=4^{m} × 5^{n}，請問 A 展開成整數後有幾位數？",[len(str(v))],dict(m=m,n=n))
    if k=="ch2_u06":
        m,n=r.sample(range(2,8),2);base=r.choice([2,3,5])
        entries=[f"(-{base})^{m} + (-{base})^{n} = (-{base})^{m+n}",f"{base}^{m+n} ÷ {base}^{m} = {base}^{n}",f"({a}×{b})^{m} = {a}^{m}×{b}^{m}",f"({base}^{m})^{n} = {base}^{m*n}"]
        # Avoid rare numerical coincidence in the false equality.
        if (-base)**m+(-base)**n==(-base)**(m+n):entries[0]=f"{base}^{m} + {base}^{n} = {base}^{m+n}";assert base**m+base**n!=base**(m+n)
        order0=list(range(4));r.shuffle(order0)
        return q(k,s,"下列哪一個等式錯誤？","ABCD"[order0.index(0)],dict(options=entries,order=order0),choices=[dict(label=l,text=entries[i]) for l,i in zip("ABCD",order0)],mode="single_choice")
    if k=="ch2_k02b":
        x=-F(a,b);y=F(c,d)
        return nums(k,s,f"計算 {a} - {p(x)} × {p(y)}^2。",[a-x*y*y],dict(a=a,x=show(x),y=show(y)))
    if k=="ch2_k02c":
        x=-F(a,b);y=F(c,d);z=-r.randint(2,9)
        return nums(k,s,f"計算 {p(x)}^3 × (-{d}) + {p(y)} ÷ {p(z)}。",[x**3*(-d)+y/z],dict(x=show(x),y=show(y),d=d,z=z))
    raise AssertionError(k)
