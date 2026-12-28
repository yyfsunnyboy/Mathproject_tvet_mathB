"""Locally corrected original variants after source-form review. No source prose."""
from . import section_integer_generators as G
from random import Random
from fractions import Fraction
from itertools import combinations
from math import prod

N=G.N
def expr(kind,seed,items,stem="計算下列各題："):
    return G._expr_fields(kind,seed,stem,[(f"f{i}",v) for i,v in enumerate(items,1)])
def b01(r,s):
    a,b=r.sample(range(2,10),2); a*=r.choice([-1,1]); delta=b*r.choice([-1,1])
    ts=[N(x)+["+"]+N(y) for x,y in [(a,delta),(-a,delta),(a,-delta),(-a,-delta)]]
    # magnitudes differ; all four sums distinct.
    texts=[G.render(t) for t in ts]; choices,ans=G._single(r,texts[0],texts[1:])
    return G._q("12_b01",s,f"一點位於數線的 {G.disp(a)}，向{'右' if delta>0 else '左'}移動 {b} 個單位。哪個算式表示移動後的坐標？","single_choice",ans,
        {"start":a,"moves":[delta],"choice_tokens":{c["label"]:ts[texts.index(c["text"])] for c in choices}},
        [f"原坐標加上帶號位移，得到 {texts[0]}。"],choices=choices,
        visual_spec=G._numline([{"label":"P","x":a}],min(0,a,a+delta)-2,max(0,a,a+delta)+2))
def b03b(r,s):
    a,b,c,d=[r.randint(2,70) for _ in range(4)]
    return expr("12_b03b",s,[N(-a)+["-"]+N(b)+["-"]+N(c),N(a+100)+["-"]+N(b+110)+["-"]+N(a)+["-"]+N(d)])
def b04(r,s):
    a,b,c,d=[r.randint(2,40) for _ in range(4)]
    x=r.randint(500,3000)
    return expr("12_b04",s,[N(a)+["-"]+N(-b)+["+"]+N(c),
        N(a)+["-"]+N(b)+["-","("]+N(-c)+["+"]+N(-d)+[")"],
        N(a)+["-","abs","("]+N(-b)+["-"]+N(-c)+[")","+"]+N(-d),
        N(-x)+["-","("]+N(a)+["+"]+N(-x-r.randint(1,9))+[")"]])
def div(r,s):
    a,b,c,d=[G.nz(r,-9,9) for _ in range(4)]
    return expr("13_b01b",s,[N(a*b)+["/"]+N(a)+["*"]+N(c),N(a*b*c)+["/"]+N(a)+["/"]+N(b),
        N(a*b*d)+["/","("]+N(a*b)+["/"]+N(a)+[")"]],"計算下列各題（皆可整除）：")
def quiz(r,s):
    a,b,c,d,e,f,g,h=[G.nz(r,-12,12) for _ in range(8)]
    ts=[N(a)+["*"]+N(b)+["*"]+N(c),N(d)+["*","abs","("]+N(e)+["-"]+N(f)+[")"],
        N(g)+["-"]+N(h)+["*","("]+N(a)+["+"]+N(d)+[")"],
        N(a)+["*"]+N(e)+["-"]+N(b)+["*"]+N(f),
        ["("]+N(a)+["*"]+N(b)+[")","+","("]+N(c)+["*"]+N(d)+["-"]+N(e)+[")"]]
    vals=[G.evaluate(t) for t in ts]; n=r.randint(1,4); oks=set(r.sample(range(5),n))
    claims=[v if i in oks else v+r.choice([-3,-2,-1,1,2,3]) for i,v in enumerate(vals)]
    points=r.choice([5,10,20]); fields=[{"key":f"v{i+1}","label":f"第 {i+1} 題正確答案","mode":"numeric"} for i in range(5)]+[{"key":"score","label":"總得分","mode":"numeric"}]
    answers={f"v{i+1}":G.canon(v) for i,v in enumerate(vals)}; answers["score"]=str(points*n)
    rows=[[str(i+1),G.render(t),G.disp(v)] for i,(t,v) in enumerate(zip(ts,claims))]
    return G._q("13_b03",s,f"下表為一份小測的作答結果。每答對一題得 {points} 分，答錯不得分。寫出各題正確答案及原作答的總得分。","multi_field",answers,
        {"tokens":{f"v{i+1}":t for i,t in enumerate(ts)},"claims":[G.canon(v) for v in claims],"right":points,"wrong":0},
        [f"答對 {n} 題，得到 {points*n} 分。"],fields=fields,table_data={"header":["題號","算式","原作答"],"rows":rows})
def inverse(r,s):
    p,q=r.randint(2,5),r.randint(1,3); x,y,z=r.randint(1,10),r.randint(1,12),r.randint(0,5); total=x+y+z; score=p*x-q*y
    return G._q("13_m01",s,f"闖關遊戲共進行 {total} 次。成功加 {p} 分，失敗扣 {q} 分，未完成為 0 分。已知成功 {x} 次，總分 {G.disp(score)}，失敗幾次？","multi_field",{"missed":str(y)},
        {"p":p,"q":q,"total":total,"made":x,"score":score},
        [f"成功所得 {p*x} 分，扣分共 {p*x-score} 分，因此失敗 {y} 次。"],fields=[{"key":"missed","label":"失敗次數","mode":"numeric"}])
def extreme(kind,s,k,maximize):
    r=Random(f"shared-extreme-{s}")
    while True:
        ns=G._distinct_nine(r)
        a,sa=G._best(ns,3,True); b,sb=G._best(ns,4,False)
        if len(sa)==len(sb)==1: break
    best,pick=(a,sa[0]) if maximize else (b,sb[0]); word="最大" if maximize else "最小"
    return G._q(kind,s,f"從 {'、'.join(G.disp(v) for v in ns)} 中任選 {k} 個相乘。要使乘積{word}，選出哪 {k} 個數？","set",
        [str(v) for v in sorted(pick)],{"numbers":ns,"k":k,"best":best},[f"乘積{word}為 {best}。"])
def power(r,s):
    a,b,c,d=r.sample(range(2,10),4); n=r.randint(10,25); m=r.randint(3,8); p=r.randint(3,7)
    items=[(f"{a} 的平方",a,2,"無"),(f"{b} × {b} × ⋯ × {b}（共 {n} 個 {b}）",b,n,"無"),
        ("−("+" × ".join([str(c)]*m)+")",c,m,"−"),(" × ".join([f"(−{d})"]*p),-d,p,"無")]
    fields=[]; ans={}
    for i,(_,base,exp,sign) in enumerate(items,1):
        for name,value,lab in [("sign",sign,"外部負號"),("base",base,"底數"),("exp",exp,"指數")]:
            key=f"q{i}_{name}"; f={"key":key,"label":f"({i}) {lab}","mode":"select" if name=="sign" else "numeric"}
            if name=="sign": f["choices"]=["無","−"]
            fields.append(f); ans[key]=str(value)
    return G._q("14_b01",s,"將各式寫成乘方，填入外部負號、底數與指數。\n"+"\n".join(f"({i}) {t[0]}" for i,t in enumerate(items,1)),"multi_field",ans,
        {"items":[{"text":t,"base":b,"exp":e,"sign":sg} for t,b,e,sg in items]},["相同因數連乘可寫為乘方，外部負號不屬於底數。"],fields=fields)
def signcases(r,s):
    a=r.randint(2,9); odd=r.randrange(3,16,2); even=r.randrange(2,16,2)
    forms=[]
    for n in [odd,even]:
        forms += [["(","u-",str(a),")","^",str(n)],["u-",str(a),"^",str(n)],["u-","(","u-",str(a),")","^",str(n)]]
    r.shuffle(forms); keys=[f"p{i}" for i in range(1,7)]
    return G._q("14_b03",s,"判斷下列各數是否為正數：","multi_field",{k:G._tf(G.evaluate(t)>0) for k,t in zip(keys,forms)},
        {"tokens":dict(zip(keys,forms))},["依底數、指數奇偶和括號外負號判斷。"],fields=[{"key":k,"label":G.render(t),"mode":"select","choices":["是","否"]} for k,t in zip(keys,forms)])
def order(r,s):
    a=[(G._mantissa(r,2),e) for e in r.sample(range(1,9),3)]
    n=-r.randint(2,8); m=-r.choice([i for i in range(1,10) if -i!=n])
    x,y=r.sample(range(12,99),2); b=[(Fraction(x,10),n),(Fraction(y,10),n),(G._mantissa(r,2),m)]; r.shuffle(a); r.shuffle(b)
    groups=[(list("ABC"),a),(list("DEF"),b)]; ans={}; fields=[]; desc=[]; givens={}
    for i,(labels,g) in enumerate(groups,1):
        vals={l:v[0]*Fraction(10)**v[1] for l,v in zip(labels,g)}; ranking=sorted(labels,key=vals.get,reverse=True)
        givens[f"group{i}"]=[{"label":l,"m":G.dec(v[0]),"e":v[1]} for l,v in zip(labels,g)]
        desc.append(f"第 {i} 組："+ "、".join(f"{l}：{G.sci(v[0],v[1])}" for l,v in zip(labels,g)))
        for j,l in enumerate(ranking,1):
            key=f"g{i}_{j}"; ans[key]=l; fields.append({"key":key,"label":f"第 {i} 組由大到小第 {j} 個","mode":"select","choices":labels})
    return G._q("14_b10",s,"將下列兩組科學記號分別由大到小排列。\n"+"\n".join(desc),"multi_field",ans,givens,["先比較指數，再比較係數。"],fields=fields)
def boxes(r,s):
    b=r.randint(2,8); levels=r.randint(3,5); names=["貨櫃","大箱","中箱","收納盒","小盒"][:levels]
    items=b**(levels+1); count=sum(b**i for i in range(1,levels+1))
    desc="；".join(f"每個{names[i]}內有 {b} 個{names[i+1]}" for i in range(levels-1))
    return G._q("14_m01",s,f"一間倉庫有 {b} 個{names[0]}；{desc}；每個{names[-1]}裡有 {b} 個零件。請求零件總數，以及全部各層容器總數（不含倉庫）。","multi_field",
        {"items":str(items),"boxes":str(count)},{"branch":b,"levels":levels},[f"零件：{b}^{levels+1}。容器數為 "+" + ".join(f"{b}^{i}" for i in range(1,levels+1))+"。"],
        fields=[{"key":"items","label":"零件總數","mode":"numeric"},{"key":"boxes","label":"容器總數","mode":"numeric"}])
def mixed_integer(r,s):
    a,b,c,d,e,f,g,h=[r.randint(2,12) for _ in range(8)]
    # Bracket contains two products; choose even multipliers so divisor 2 is exact.
    ts=[["("]+N(-a)+["*"]+N(2*b)+["+"]+N(-c)+["*"]+N(2*d)+[")","/"]+N(2),
        N(e)+["-"]+N(f)+["*"]+N(-g)+["-"]+N(-h*g)+["/"]+N(-g),
        N(-a)+["*","abs","("]+N(b)+["-"]+N(c+d)+[")","-"]+N(e),
        N(-f)+["+"]+N(g)+["*","abs","("]+N(h*a)+["/"]+N(-a)+["*"]+N(b)+[")"]]
    return expr("13_b04",s,ts,"計算下列各題（除法皆整除）：")
def distributive(r,s):
    a,b,c,d=r.sample(range(3,20),4)
    x=r.randint(11,89);y=100-x
    ts=[N(-a)+["*"]+N(x)+["+"]+N(-a)+["*"]+N(y),
        N(-(200+b))+["*"]+N(c)+["+"]+N(b)+["*"]+N(c),
        N(d*10+a)+["*"]+N(-101),
        N(-b)+["*"]+N(999)]
    return expr("13_b05",s,ts,"利用分配律計算下列各題：")
def mixed_powers(r,s):
    a,b,c,d,e,f=[r.randint(2,8) for _ in range(6)]
    n=r.choice([3,4,5]);m=r.choice([3,5])
    alt=[]
    for i in range(2,n+3):
        if alt:alt+=["+"]
        alt+=["(","u-","1",")","^",str(i)]
    # External unary minus is distinct from a negative base; final quotient is exact.
    q=2**m;mult=2*q
    ts=[alt,
        N(a)+["*","(","u-",str(b),")","^",str(m),"-"]+N(-c)+["*"]+N(d),
        [str(e),"^","2","-","(","(","u-",str(a),")","^","2","*",str(b),"^","3","-",str(f),"^","2",")"],
        ["(","u-","2","^","2",")","*"]+N(-mult)+["/","(","u-","2",")","^",str(m),"-",str(c),"^","2"]]
    return expr("14_b04",s,ts,"計算下列各題：")
OVERRIDES={"12_b01":b01,"12_b03b":b03b,"12_b04":b04,"13_b01b":div,"13_b03":quiz,"13_m01":inverse,"13_b04":mixed_integer,"13_b05":distributive,
 "14_b01":power,"14_b04":mixed_powers,"14_b03":signcases,"14_b10":order,"14_m01":boxes}
def generate(kind,seed):
    if kind in ("13_m02a","13_m02b"): return extreme(kind,seed,3 if kind.endswith("a") else 4,kind.endswith("a"))
    if kind in OVERRIDES: return OVERRIDES[kind](Random(f"aligned-{kind}-{seed}"),seed)
    q=G.generate(kind,seed)
    if kind in ("14_b06","14_b07a","14_b07b","14_b08"):
        # Only explicit decimal form requests are format-restricted; equivalent coefficient accepted.
        for field in q["fields"]: field.pop("form",None)
    return q
KINDS=G.KINDS
