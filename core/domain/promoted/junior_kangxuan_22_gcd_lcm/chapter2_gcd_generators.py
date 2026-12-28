
"""Original, abstract chapter 2 GCD/LCM candidates; no source prose."""
from random import Random
from fractions import Fraction
from math import gcd,lcm,prod
from datetime import date,timedelta
from itertools import combinations

KINDS=("22_b01","22_b02a","22_b02b",*(f"22_b03{x}" for x in "abcde"),"22_b04",*(f"22_b05{x}" for x in "abcd"),"22_b06a","22_b06b","22_b07a","22_b07b","22_b08","22_m01","22_m02","ch2_c06","ch2_c07","ch2_u02","ch2_k01a","ch2_k01b","ch2_k01c","ch2_k01d","ch2_k04")
PRIMES=(2,3,5,7,11,13)
def factor(n):
    assert n>=2
    ans={};x=n
    for p in range(2,n+1):
        if p*p>x:break
        while x%p==0:ans[p]=ans.get(p,0)+1;x//=p
    if x>1:ans[x]=ans.get(x,0)+1
    return ans
def fmt(n):
    if n==1:return "1"
    return " × ".join(str(p)+(f"^{a}" if a>1 else "") for p,a in factor(n).items())
def divisors(n):return [i for i in range(1,n+1) if n%i==0]
def q(k,s,stem,ans,mode,g,fields=None,choices=None,steps=None):
    return dict(kind=k,seed=s,stem=stem,answer_mode=mode,answer=ans,givens=g,fields=fields,choices=choices,reference_steps=steps or [])
def num(k,s,stem,v,g,steps=None):
    return q(k,s,stem,{"v":str(v)},"multi_field",g,[dict(key="v",label="答案",mode="numeric")],steps=steps)
def fact(k,s,stem,v,g):
    return q(k,s,stem,{"v":fmt(v)},"multi_field",g,[dict(key="v",label="標準分解式",mode="factorization")],steps=[f"最小公倍數為 {v}，其標準分解式為 {fmt(v)}。"])
def yes(k,s,stem,truth,g):return q(k,s,stem,"A" if truth else "B","single_choice",g,choices=[{"label":"A","text":"是"},{"label":"B","text":"否"}])
def pair(r,count,factored=False):
    p,q,z=r.sample(PRIMES,3)
    common=p**r.randint(1,2)
    nums=[common*q**r.randint(1,3),common*p**r.randint(1,2)*z**r.randint(1,2)]
    if count==3:nums.append(common*q*z**r.randint(1,2))
    return nums
def shared(s,tag):return Random(f"{tag}-{s}")
def generate(k,s):
    if k not in KINDS:raise KeyError(k)
    r=Random(f"wb2-gcd-{k}-{s}")
    if k=="22_b01":
        p,q0,z,u=r.sample(PRIMES,4);n=p*p*q0
        vals=[p*z,z*u,q0**2,u**2,z*q0];r.shuffle(vals)
        texts=[fmt(v) if i%2 else str(v) for i,v in enumerate(vals)]
        labels=list("ABCDE");good=[l for l,v in zip(labels,vals) if gcd(n,v)==1]
        return q(k,s,f"下列哪些數與 {fmt(n)} 互質？","".join(good),"label_set",dict(n=n,values=dict(zip(labels,vals))),choices=[dict(label=l,text=t) for l,t in zip(labels,texts)],steps=["兩數最大公因數為 1 才互質。"])
    if k in ("22_b02a","22_b02b"):
        r=shared(s,"divisor-list");n=r.choice([18,24,30,36,40,42,60,72,84,90,96,108]);b=r.randint(18,160);ds=divisors(n)
        text="一個正整數 N 的全部正因數由小到大為 "+"、".join(map(str,ds))+"。"
        return num(k,s,text+("求 N。" if k.endswith("a") else f"求 N 與 {b} 的最大公因數。"),n if k.endswith("a") else gcd(n,b),dict(N=n,b=b,divisors=ds))
    if k.startswith("22_b03"):
        x=k[-1];count=3 if x in "be" else 2;nums=pair(r,count)
        desc="、".join(fmt(v) if x in "ce" else str(v) for v in nums)
        if x=="d":
            pairs=[(r.randint(2,20),r.randint(2,20)) for _ in range(2)]
            nums=[a*b for a,b in pairs];desc="、".join(f"({a}×{b})" for a,b in pairs)
        return num(k,s,f"求 {desc} 的最大公因數。",gcd(*nums),dict(values=nums,op="gcd"),["共同的質因數取最小指數。"])
    if k=="22_b04":
        a,b=r.sample(range(3,17),2);M=lcm(a,b);lo=r.randint(1,M);hi=M*r.randint(3,6)+r.randint(0,M-1)
        vals=[i for i in range(lo,hi+1) if i%a==0 and i%b==0]
        return q(k,s,f"從 {lo} 到 {hi} 的整數中，列出所有能同時被 {a} 和 {b} 整除的數。",[str(v) for v in vals],"set",dict(a=a,b=b,lo=lo,hi=hi),steps=[f"先求最小公倍數 {M}，再列出範圍內的所有倍數。"])
    if k.startswith("22_b05"):
        x=k[-1];count=3 if x in "bd" else 2;nums=pair(r,count)
        desc="、".join(fmt(v) if x in "cd" else str(v) for v in nums)
        return fact(k,s,f"求 {desc} 的最小公倍數，以標準質因數分解式表示。",lcm(*nums),dict(values=nums,op="lcm"))
    if k in ("22_b06a","22_b06b"):
        r=shared(s,"nearest");nums=pair(r,2);M=lcm(*nums);target=M*r.randint(3,8)+r.randint(1,M-1)
        if target%M*2==M:target+=1
        nearest=min((M*(target//M),M*(target//M+1)),key=lambda v:abs(v-target))
        desc=f"設 a={fmt(nums[0])}，b={nums[1]}。"
        return num(k,s,desc+("求兩數的最小公倍數。" if k.endswith("a") else f"求最接近 {target} 的正公倍數。"),M if k.endswith("a") else nearest,dict(values=nums,target=target,op="lcm" if k.endswith("a") else "nearest"))
    if k in ("22_b07a","22_b07b","ch2_k04"):
        r=shared(s,"calendar" if "22" in k else "return");periods=r.sample(range(3,13),3);M=lcm(*periods)
        if k=="ch2_k04":
            return num(k,s,f"三個裝置從同一位置同時啟動，分別每 {periods[0]}、{periods[1]}、{periods[2]} 分鐘完整循環一次並返回起點。第三個每次循環為往返全程。最早幾分鐘後三者再次同時回到起點？",M,dict(periods=periods,op="lcm"))
        if k.endswith("b"):
            return num(k,s,f"三個服務站每 {periods[0]}、{periods[1]}、{periods[2]} 天同時啟動一次的各自週期。今天星期二且三站都啟動，最早幾天後再次在星期二共同啟動？",lcm(*periods,7),dict(periods=periods,weekday=7))
        # Keep output within same calendar year, use positive interval and explicit year.
        start=date(2028,1,r.randint(1,20));end=start+timedelta(days=M)
        return q(k,s,f"三個裝置分別每 {periods[0]}、{periods[1]}、{periods[2]} 天校準一次。在 {start.year} 年 {start.month} 月 {start.day} 日同時校準，下次同時校準是何年何月何日？","", "multi_field",dict(periods=periods,start=start.isoformat()),fields=[dict(key="year",label="年",mode="numeric"),dict(key="month",label="月",mode="numeric"),dict(key="day",label="日",mode="numeric")]) | {"answer":{"year":str(end.year),"month":str(end.month),"day":str(end.day)}}
    if k=="22_b08":
        d=r.randint(3,17);a,b,c=r.sample(range(4,18),3);lengths=[d*a,d*b,d*c];g=gcd(*lengths)
        return q(k,s,f"有三條長度為 {lengths[0]}、{lengths[1]}、{lengths[2]} 公分的木條，要分割成等長的整數公分小段且沒有餘料，最少需要分成幾段？每段長多少公分？",{"count":str(sum(lengths)//g),"length":str(g)},"multi_field",dict(values=lengths),fields=[dict(key="count",label="最少段數",mode="numeric"),dict(key="length",label="每段長度（公分）",mode="numeric")])
    if k=="22_m01":
        p,q0,z=r.sample(PRIMES,3);e=r.randint(1,4);h=r.randint(1,3);j=r.randint(1,3)
        divisor1=p**e*q0**h;divisor2=p**(e+1)*z**j
        return num(k,s,f"正整數 N={p}^x × {q0}^{h} × {z}^{j}，x 是非負整數。已知 N 是 {divisor1} 的倍數，但不是 {divisor2} 的倍數，求 x。",e,dict(p=p,q=q0,z=z,e=e,h=h,j=j,divisor1=divisor1,divisor2=divisor2))
    if k=="22_m02":
        g=r.randint(4,18);a,b=r.sample(range(3,13),2)
        while gcd(a,b)!=1:a,b=r.sample(range(3,13),2)
        rr,ss=r.randint(0,g-1),r.randint(0,g-1);n1=g*a+rr;n2=g*b+ss
        return num(k,s,f"有 {n1} 枚標記片和 {n2} 個零件，平均分給若干人，每人兩種物品各自得到相同數量，分完分別剩 {rr} 枚與 {ss} 個。最多可分給多少人？",g,dict(n1=n1,n2=n2,r1=rr,r2=ss))
    if k=="ch2_c06":
        a=r.randint(2,9);b=a+1
        if r.randrange(2):return yes(k,s,f"{a*a} 與 {b*b} 雖然都是合數，仍可能互質。",True,dict(a=a*a,b=b*b,claim="coprime"))
        return yes(k,s,f"互質的兩個正整數一定都是質數。",False,dict(a=a*a,b=b*b,claim="both_prime"))
    if k=="ch2_c07":
        a,b=r.sample(PRIMES,2);truth=bool(r.randrange(2))
        return yes(k,s,f"兩個相異質數 {a}、{b} 的最大公因數是 "+("1。" if truth else f"{a}。"),truth,dict(a=a,b=b,claimed=1 if truth else a))
    if k=="ch2_u02":
        a=r.randint(2,8);p=r.choice([3,5,7,11]);m=r.randint(2,5);v=[2*a*p,4*a*p]
        options=[
           f"{a} 是 {v[0]} 與 {v[1]} 的公因數，因此就是最大公因數。",
           "互質的兩個正整數一定都是質數。",
           f"{p} 的倍數一定是 {p*p} 的倍數。",
           f"2 一定是 {2*m} 與 {2*(m+1)} 的公因數。"]
        ix=list(range(4));r.shuffle(ix);choices=[dict(label=l,text=options[i]) for l,i in zip("ABCD",ix)]
        return q(k,s,"下列哪一項敘述必然正確？","ABCD"[ix.index(3)],"single_choice",dict(common=a,values=v,p=p,even=[2*m,2*(m+1)],indices=ix),choices=choices)
    if k.startswith("ch2_k01"):
        x=k[-1];r=shared(s,"ch2-k01-ordinary" if x in "ab" else "ch2-k01-factored")
        nums=pair(r,3 if x in "ab" else 2)
        want_gcd=x in "ac";v=(gcd if want_gcd else lcm)(*nums)
        desc="、".join(str(v) if x in "ab" else fmt(v) for v in nums)
        return num(k,s,f"求 {desc} 的{'最大公因數' if want_gcd else '最小公倍數'}。",v,dict(values=nums,op="gcd" if want_gcd else "lcm"))
    raise AssertionError(k)
