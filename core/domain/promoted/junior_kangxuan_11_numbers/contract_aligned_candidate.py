"""Contract-aligned candidate derived from vetted Duet math module; not promoted."""
from __future__ import annotations
from fractions import Fraction as F
from random import Random
from math import prod
from . import integer_chapter_generators as base

def result(k,s,stem,mode,answer,givens,steps,choices=None,fields=None):
    return dict(kind=k,seed=s,stem=stem,answer_mode=mode,answer=answer,choices=choices,fields=fields,givens=givens,reference_steps=steps)
def yes(k,s,stem,truth,g,steps):
    return result(k,s,"判斷："+stem,"true_false","是" if truth else "否",g,steps)
def num(k,s,stem,v,g,steps):
    return result(k,s,stem,"multi_field",{"f1":str(v)},g,steps,fields=[{"key":"f1","label":"答案","mode":"numeric"}])
def choice(k,s,r,stem,correct,wrong,g,steps):
    texts=[str(correct),*map(str,wrong)]
    assert len(set(texts))==4
    perm=list(range(4));r.shuffle(perm)
    choices=[{"label":abc,"text":texts[i]} for abc,i in zip("ABCD",perm)]
    return result(k,s,stem,"single_choice","ABCD"[perm.index(0)],{**g,"correct_text":texts[0]},steps,choices)
def nz(r,lo,hi):
    return r.choice([x for x in range(lo,hi+1) if x])
def stores(seed):
    r=Random(f"chapter-stores-{seed}")
    return [
      dict(name="甲店",rule="flat",threshold=r.randrange(500,1001,100),off=r.randrange(50,151,10),shipping=r.randrange(60,101,10),free=r.randrange(800,1501,100)),
      dict(name="乙店",rule="every",threshold=r.randrange(300,601,100),off=r.randrange(25,76,5),shipping=r.randrange(60,101,10),free=r.randrange(800,1501,100)),
      dict(name="丙店",rule="pct",pct=r.choice([80,85,90,95]),shipping=r.randrange(60,101,10),free=r.randrange(800,1501,100))]
def payable(shop,p):
    if shop["rule"]=="flat": net=F(p-shop["off"] if p>=shop["threshold"] else p)
    elif shop["rule"]=="every":net=F(p-p//shop["threshold"]*shop["off"])
    else:net=F(p*shop["pct"],100)
    return net+(0 if net>=shop["free"] else shop["shipping"])
def shop_text(s):
    if s["rule"]=="flat":rule=f"滿 {s['threshold']} 元折 {s['off']} 元（只折一次）"
    elif s["rule"]=="every":rule=f"每滿 {s['threshold']} 元折 {s['off']} 元"
    else:rule=f"原價的 {s['pct']}%"
    return f"{s['name']}：{rule}；折後滿 {s['free']} 元免運，未滿加運費 {s['shipping']} 元。"
def generate(kind,seed):
    k=kind.upper()
    r=Random(f"aligned-{k}-{seed}")
    if k in {"C01","C02","C06","U01","U03"}:return base.generate(k,seed)
    if k=="C03":
        a=nz(r,-35,35); b=-a if r.randrange(2) else -a+nz(r,-4,4); claim=r.choice([True,False]); truth=(a+b==0)==claim
        return yes(k,seed,f"{a} 與 {b} {'互為' if claim else '不互為'}相反數。",truth,dict(a=a,b=b,claim=claim),[f"兩數和為 {a+b}，和為 0 才互為相反數。"])
    if k=="C04A":
        a=r.choice([0,1,2,5]); return yes(k,seed,f"|0| = {a}。",a==0,dict(claim=a),["0 到原點的距離是 0。"])
    if k=="C04B":
        a=r.choice([0,1,-1,3]); return yes(k,seed,f"0 的相反數是 {a}。",a==0,dict(claim=a),["0 的相反數是 0 本身。"])
    if k=="C04C":
        a=nz(r,-40,40); mode=r.randrange(3)
        expr,true=[(f"{a} + 0",a),(f"{a} - 0",a),(f"0 - ({a})",-a)][mode]
        v=true if r.randrange(2) else true+nz(r,-7,7)
        return yes(k,seed,f"{expr} = {v}。",v==true,dict(a=a,mode=mode,claim=v),[f"左式等於 {true}。"])
    if k=="C04D":
        n=r.randint(1,9);v=r.choice([0,1,n]); return yes(k,seed,f"0^{n} = {v}。",v==0,dict(n=n,claim=v),[f"{n} 個 0 相乘，結果為 0。"])
    if k=="C05A":
        a,b,c=(nz(r,-15,15) for _ in range(3)); plus=bool(r.randrange(2))
        return yes(k,seed,f"({a} - ({b})) - ({c}) = {a} - (({b}) {'+' if plus else '-'} ({c}))。",plus,dict(a=a,b=b,c=c,plus=plus),[f"左式是 {a-b-c}，右式是 {a-(b+c if plus else b-c)}。"])
    if k in {"C05B","C05C"}:
        a=r.choice([x for x in range(-9,10) if x not in (0,1)]); b,c=(nz(r,-12,12) for _ in range(2)); minus=k=="C05C"; op="-" if minus else "+"; complete=bool(r.randrange(2))
        left=a*(b-c if minus else b+c); right=a*b+(-1 if minus else 1)*(a*c if complete else c)
        return yes(k,seed,f"({a}) × (({b}) {op} ({c})) = ({a}) × ({b}) {op} "+(f"({a}) × ({c})。" if complete else f"({c})。"),left==right,dict(a=a,b=b,c=c,minus=minus,complete=complete),[f"左式 {left}，右式 {right}；分配律必須乘上每一項。"])
    if k=="U02":
        a=r.randint(2,9);f=F(r.randint(1,5),r.randint(2,7))
        statements=[(f"{a} 的相反數是 {-a}。",True),("0 的相反數不是 0。",False),(f"{f} 的相反數是 {-f}。",True),(f"-(-{a}) 的相反數是 {a}。",False),(f"{-f} 的相反數是 {-f}。",False),("互為相反數的兩數相加等於 0。",True)]
        p=r.sample(statements,4)
        labels=list("甲乙丙丁")
        good="、".join(l for l,(_,ok) in zip(labels,p) if ok) or "全錯"
        alternatives=["、".join(l for i,l in enumerate(labels) if mask&(1<<i)) or "全錯" for mask in range(16)]
        wrong=r.sample([x for x in alternatives if x!=good],3)
        return choice(k,seed,r,"下列哪些敘述正確？\n"+"\n".join(f"{l}：{t}" for l,(t,_) in zip(labels,p)),good,wrong,dict(statements=p),["正確的是 "+good+"。"])
    if k=="U04":
        d=r.randint(2,9)*r.choice([-1,1]);a=100+d;b=-r.randint(2,12)
        correct=f"({b})×100 + ({b})×({d})"
        wrong=[f"({b})×100 + ({d})",f"({b})×100 - ({b})×({d})",f"{100+d}+({b})"]
        return choice(k,seed,r,f"下列哪一式與 {a}×({b}) 相等？",correct,wrong,dict(a=a,b=b,d=d,option_values=[a*b,b*100+d,b*100-b*d,a+b]),[f"將 {a} 拆成 100 + ({d})，分配乘上 ({b})，得 {a*b}。"])
    if k=="U05":
        while True:
            a,b,c,d,e,f,g,h,i,j=(nz(r,-9,9) for _ in range(10))
            opts=[(f"({a}) + ({b})",a+b),(f"({c}) × ({d})",c*d),(f"-(({e}) + ({f}))",-(e+f)),(f"({g*h}) ÷ ({h}) + ({i})",g+i)]
            if all(v for _,v in opts) and sum(v>0 for _,v in opts)==1:break
        good=next(t for t,v in opts if v>0)
        return choice(k,seed,r,"下列哪一個算式的結果是正數？",good,[t for t,v in opts if v<0],dict(options=opts),[f"{t} = {v}" for t,v in opts])
    if k=="U06":
        n=r.randint(1,7)
        correct=f"10^({-n})"; wrong=[f"10^{n}",f"-10^{n}",f"10^({-n-1})"]
        return choice(k,seed,r,f"分數 1/{10**n} 可以寫成以下哪個式子？",correct,wrong,dict(n=n),[f"1/{10**n} = 1/(10^{n}) = 10^({-n})。"])
    if k=="K01":
        a,b,c,d=r.sample(range(2,12),4); f=F(r.randint(1,3),4); g=F(r.randint(1,4),5)
        vals=[(f"{a} 又 {f}",F(a)+f),(f"-{b} 又 {g}",-F(b)-g),
              (f"-{c}.{r.randint(1,9)}",None),(str(-d),F(-d)),("0",F(0)),(str(a),F(a)),(f"|{-a}|",F(a))]
        vals=[(t,F(t) if v is None else v) for t,v in vals]
        r.shuffle(vals)
        return result(k,seed,"由大到小排列下列七個數值，數值相等也要分別填入："+"、".join(t for t,_ in vals),"order",[str(v) for _,v in sorted(vals,key=lambda x:x[1],reverse=True)],dict(items=[(t,str(v)) for t,v in vals]),["先換算成實際數值，再由大到小排列；相等的兩數都要保留。"])
    if k=="K02":
        d=r.randint(2,17);x=nz(r,-12,12);answers=sorted([-d-x,d-x])
        return result(k,seed,f"點 P 到原點的距離是 {d}，若將 P 的坐標減去 ({x})，列出所有可能的新坐標。","set",[str(y) for y in answers],dict(distance=d,subtract=x),[f"P 的座標可為 {-d} 或 {d}，分別減去 ({x})。"])
    if k=="K03":
        e,n,o=r.sample(range(-8,0),3)
        m1,m2=r.sample(range(10,100),2)
        pairs=[(m1,e),(m2,e),(r.randint(10,99),n),(r.randint(10,99),o)]
        r.shuffle(pairs);tag=list(zip("ABCD",pairs))
        vals={l:F(m,10)*F(10)**p for l,(m,p) in tag}
        return result(k,seed,"由大到小排列下列科學記號，依序填代號："+"、".join(f"{l}：{m/10:.1f}×10^({p})" for l,(m,p) in tag),"order",sorted(vals,key=vals.get,reverse=True),dict(items=[dict(label=l,mantissa=str(F(m,10)),exponent=p) for l,(m,p) in tag]),["先比指數，指數相同再比較係數。"])
    if k=="K04A":
        a=-r.randint(2,12);b,c,d=(nz(r,-15,15) for _ in range(3));v=a*(b+c-d)
        return num(k,seed,f"計算 ({a})×({b}) + ({a})×({c}) - ({a})×({d})。",v,dict(a=a,b=b,c=c,d=d),[f"提出共因數 ({a})，得 ({a})×({b+c-d}) = {v}。"])
    if k=="K04B":
        a,b,c,d=(nz(r,-15,15) for _ in range(4));v=abs(a+b)-abs(c+d)
        return num(k,seed,f"計算 |({a})+({b})| - |({c})+({d})|。",v,dict(a=a,b=b,c=c,d=d),[f"先計算兩個絕對值：{abs(a+b)} - {abs(c+d)} = {v}。"])
    if k=="K04C":
        a,c=nz(r,-20,20),nz(r,-20,20);b,d=-r.randint(1,20),-r.randint(1,20);v=a-b-(c-d)
        return num(k,seed,f"計算 ({a}) - ({b}) - (({c}) - ({d}))。",v,dict(a=a,b=b,c=c,d=d),[f"減負等於加正，括號先算：{a-b} - ({c-d}) = {v}。"])
    if k=="K04D":
        a=nz(r,-25,25);dv=-r.randint(2,8);q=r.randint(2,9);b=dv*q;c=-r.randint(2,8);d=r.randint(2,8);v=a+b//dv+c*d
        return num(k,seed,f"計算 ({a}) + ({b})÷({dv}) + ({c})×{d}。",v,dict(a=a,b=b,dv=dv,c=c,d=d),[f"先算除法 {q}、乘法 {c*d}，再加得 {v}。"])
    if k=="K04E":
        a,b,c=r.randint(4,25),r.randint(2,6),r.randint(2,6)
        d,e=r.randint(1,12),r.randint(1,9);m=r.choice([2,3]);n=2
        v=a-b**m*(d-(-c)**n)+e
        return num(k,seed,f"計算 {a} - {b}^{m} × [{d} - (-{c})^{n}] + {e}。",v,dict(a=a,b=b,c=c,d=d,e=e,m=m,n=n),[f"先算乘方與括號：{b**m} × ({d-(-c)**n})，再進行加減，得 {v}。"])
    if k=="K05":
        m=r.randint(2,10);given=prod(range(m,m+5));target=-prod(range(m+1,m+6))
        return num(k,seed,f"已知 {m}×{m+1}×{m+2}×{m+3}×{m+4}={given}，求 "+"×".join(f"(-{x})" for x in range(m+1,m+6))+"。",target,dict(m=m,given=given),[f"保留相同四因數，原乘積除以 {m} 再乘 {m+5}，五個負因數使乘積為負。"])
    if k=="E01":
        early=r.randint(8,18);total=r.randint(early+6,early+24)
        n=r.randint(2,early-1);early_unit=r.randint(20,70)*10;discount=r.randint(3,15)*10
        known=early_unit*n;regular=early_unit+discount
        v=early*early_unit+(total-early)*regular
        return num(k,seed,f"展覽預售共 {total} 張入場券。前 {early} 張每張比原價便宜 {discount} 元，有人以優惠價買到 {n} 張，共付 {known} 元。若所有票售完，總收入是多少元？",v,dict(early=early,total=total,n=n,known=known,discount=discount),[f"優惠單價：{known} ÷ {n} = {early_unit} 元，原價 {regular} 元。",f"分兩段計算收入：{early} × {early_unit} + {total-early} × {regular} = {v} 元。"])
    if k=="L01":
        shops=stores(seed)
        while True:
            prices=r.sample(range(600,1601,20),3)
            costs=[payable(s,p) for s,p in zip(shops,prices)]
            if min(costs)<max(costs):break
        budget=(min(costs)+max(costs))//2
        ok=[s["name"] for s,c in zip(shops,costs) if c<=budget]
        return result(k,seed,"\n".join(shop_text(s) for s in shops)+"\n同一項商品三家標價依序為 "+"、".join(str(p) for p in prices)+f" 元；含運費預算 {budget} 元。哪些店在預算內？","set",ok,dict(shops=shops,prices=prices,budget=str(budget)),[f"{s['name']}應付 {c} 元" for s,c in zip(shops,costs)])
    if k=="L02":
        shops=stores(seed)
        def winner(p):
            costs=[payable(s,p) for s in shops];m=min(costs);w=[i for i,v in enumerate(costs) if v==m]
            return w[0] if len(w)==1 else None
        candidates=[(p,p+r.randint(10,60)) for p in r.sample(range(850,1700,10),30)]
        picked=None
        for lo,hi in candidates:
            winners={winner(p) for p in range(lo,hi+1)}
            if len(winners)==1 and None not in winners:picked=(lo,hi,winners.pop());break
        if picked is None:
            for p in range(601,2001):
                w=winner(p)
                if w is not None:picked=(p,p,w);break
        lo,hi,w=picked
        labels=[s["name"] for s in shops]+["三店付款金額完全相同"]
        desc=f"同一商品在三家店的標價完全相同，且是介於 {lo} 至 {hi} 元的整數（含端點）。" if lo!=hi else f"三家商品標價均為 {lo} 元。"
        return choice(k,seed,r,"\n".join(shop_text(s) for s in shops)+"\n"+desc+"無論共同標價是多少，哪家含運後一定最便宜？",labels[w],[v for i,v in enumerate(labels) if i!=w],dict(shops=shops,lo=lo,hi=hi,winner=w),[f"逐一代入相同標價比較折價和運費，區間內每個價格都是{labels[w]}最低。"])
    raise KeyError(kind)