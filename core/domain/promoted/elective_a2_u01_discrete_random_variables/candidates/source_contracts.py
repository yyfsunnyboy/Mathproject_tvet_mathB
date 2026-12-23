"""Elective A lower U1 discrete random variables, with exact source-specific response contracts.
Each operation preserves the source's requested fields. Figure-dependent
sources remain exact originals; nonfigure recipes recompute the math.
"""
from __future__ import annotations
import random
import sympy as sp
from .checkers import SOURCE_CHECKER
X=sp.Symbol('x',real=True)
T=sp.Symbol('t',real=True)
N=sp.Symbol('n',integer=True,positive=True)
B=sp.Symbol('b',real=True,positive=True)
K=sp.Symbol('k',real=True,positive=True)
C=sp.Symbol('C',real=True)
ORDERED_KEYS=[k+str(i) for i in range(1,9) for k in ("ex","pr")]+[f"tf{i}" for i in range(1,4)]+[f"basic{i}" for i in range(1,9)]+[f"adv{i}" for i in range(9,12)]
KEYS=dict(enumerate(ORDERED_KEYS,1))
LAST_LEARNING_ORDER=16
FIXED_FIGURE_KEYS=set()
FIXED_KEYS=set()
PROOF_KEYS=set()
DRAWING_KEYS=set()
CONCEPT_KEYS={f"tf{i}" for i in range(1,4)}
UNGRADED_KEYS=set()
CONTRACT_VERSION="elective_a2_u01_source_contract_2026_12_23"
def lx(v):
    return sp.latex(sp.simplify(v))
def math(s):
    return r'\('+str(s)+r'\)'
def poly(f):
    return sp.latex(sp.expand(f))
def integ(f,l,h,var=X):
    return sp.integrate(f,(var,l,h))
def actual_area(f,l,h):
    roots=sorted([r for r in sp.solve(f,X) if r.is_real and l<r<h],key=float)
    bounds=[l]+roots+[h]
    return sp.simplify(sum(abs(integ(f,a,b)) for a,b in zip(bounds,bounds[1:])))
def formula(f,l,h,var=X):
    return r'\int_{'+str(l)+'}^{'+str(h)+'}('+poly(f)+r')\,d'+str(var)
def vf(f,l,h,var=X): return math(formula(f,l,h,var))
def ff(f): return math('f(x)='+poly(f))
def values(vals): return ','.join(lx(v) for v in vals)
def part(key,label,answer,checker='number',**extra):
    if not isinstance(answer,str): answer=lx(answer)
    d=dict(key=key,label=label,answer=answer,checker=checker,scored=True,handwriting=checker not in ('choice','multi_choice','true_false'),input_mode='choice' if checker in ('choice','multi_choice','true_false') else 'text')
    d.update(extra)
    return d
def P(vals): return [part('answer'+str(i),f'({i})' if len(vals)>1 else '答案',v) for i,v in enumerate(vals,1)]
def result(text,parts,hints,solution):
    return text,parts,hints,solution
def num_solution(f,l,h,var=X):
    F=sp.integrate(f,var)
    return '先求反導函數 '+math(poly(F))+'，代入上下限相減得 '+math(lx(integ(f,l,h,var)))+'。'
def mcoef(seed):
    # For 20 required distinct draws use integer multipliers 1–20.
    return 1+int(seed)%20


from itertools import combinations, product
from collections import Counter
from math import comb
R=sp.Rational
def dist(vals):
    c=Counter(vals); return {k:R(n,sum(c.values())) for k,n in sorted(c.items())}
def moments(d):
    assert sum(d.values())==1 and all(0<=x<=1 for x in d.values())
    e=sum(x*p for x,p in d.items()); v=sum((x-e)**2*p for x,p in d.items())
    return e,v,sp.sqrt(v)
def ds(d):
    return '機率分布為 '+ '、'.join(math(str(x)+":"+lx(p)) for x,p in d.items())+'。'
def ms(d,sd=True):
    e,v,s=moments(d)
    return ds(d)+'利用 '+math(r'E(X)=\sum xp,\quad Var(X)=E(X^2)-E(X)^2')+'，得到 '+math('E(X)='+lx(e)+r',\ Var(X)='+lx(v)+(r',\ \sigma(X)='+lx(s) if sd else ''))+'。'
def momentparts(d,want):
    e,v,s=moments(d)
    vals={'e':('期望值 E(X)',e),'v':('變異數 Var(X)',v),'s':('標準差 σ(X)',s)}
    return [part(k,*vals[k]) for k in want]
def support(xs):return part('support','(1) X 所有可能取值',','.join(map(str,sorted(xs))),'number_list')
def truth(ok):return part('answer','判斷','○' if ok else '×','true_false',choices=[{'value':'○','label':'○'},{'value':'×','label':'×'}])
def event(key,label,expected,aliases):return part(key,label,expected,'event_text',aliases=aliases,handwriting=True,input_type='text')
def tableparts(d,extra):
    p=[]
    for i,(x,prob) in enumerate(d.items(),1):
        p += [part(f'x{i}',f'(1) 第{i}列 x',x),part(f'p{i}',f'(1) 第{i}列機率',prob)]
    return p+extra
H_SUPPORT=['先看隨機變數 X 是在數什麼。','找最少與最多可能的值，並確認中間的值是否可能。','依 X 的定義，用一句話描述指定 X 值表示的事件。']
H_PROB=['先列出 X 的可能值或基本結果。','依題意計算各結果的機率，注意是否放回、是否等可能。','把符合指定事件的機率相加；檢查總機率是否為 1。']
H_MOM=['列出 X 的所有可能取值及其機率。','期望值是每個值乘其機率後全部相加。','若要求變異數與標準差，再算 E(X²)-E(X)²，最後開平方。']
H_INV=['先寫出每一個結果的機率。','把各取值乘機率後相加，令它等於給定的期望值。','解出未知量並代回確認機率與個數合理。']
H_AFF=['先辨認 X 和 Y 的線性關係。','用 E(aX+b)=aE(X)+b。','用 Var(aX+b)=a²Var(X)，標準差乘 |a|。']
def draw(key,seed):
    m=int(seed)%20
    a=m%5; b=m//5
    if key=='ex1':
        r,w=2+a,4+b
        text=f'袋中有大小相同的紅球 {r} 顆、白球 {w} 顆，任取 2 顆球。令 X 表示取到紅球的顆數。\n(1) 寫出 X 所有可能取值。\n(2) 描述 X=0 所表示的事件。'
        aliases=['沒有紅球','未取到紅球','沒有取到紅球','取到0顆紅球','抽到0顆紅球','兩顆白球','取到兩顆白球','抽到兩顆白球','兩球都是白球','兩球皆白球','全部白球','2顆白球','取到2顆白球','沒有抽到紅球','取出兩顆白球','抽出兩顆白球','取得兩顆白球','取出的兩顆球都是白球','兩顆都是白球','皆為白球','全是白球']
        return result(text,[support(range(3)),event('event','(2) 事件描述','取到兩顆白球',aliases)],H_SUPPORT,'紅球數最少0、最多2，中間1也可能；X=0就是兩顆均為白球。')
    if key=='pr1':
        n=5+a+b; ranks=['K','Q','J','A'];rank=ranks[b]
        text=f'從 52 張撲克牌中隨機抽出 {n} 張牌。令 X 表示抽到點數「{rank}」的張數。\n(1) 寫出 X 所有可能取值。\n(2) 描述 X=1 所表示的事件。'
        aliases=[p+rank for p in ['恰好一張','恰好1張','只有一張','只抽到一張','抽到一張','抽到1張','取到一張','取到1張','一張','1張','恰有一張','恰有1張','只有1張','抽出一張']]+[f'恰好一張是{rank}',f'僅一張是{rank}',f'抽到的牌中只有一張{rank}',f'恰好一張{rank}其餘都不是{rank}',f'恰好一張是{rank}其餘{n-1}張都不是{rank}']
        # Exact, rank-specific descriptions only; never accept a different rank or count.
        aliases += [prefix+count+'張'+middle+rank for prefix in ('恰好','只有','僅','正好','恰有','剛好','只','只抽到','抽到','取到','抽出','取出','恰好抽到','只有抽到') for count in ('1','一') for middle in ('','是','點數為','點數是','點數','牌是','牌為')]
        return result(text,[support(range(5)),event('event','(2) 事件描述',f'恰好一張{rank}',aliases)],H_SUPPORT,f'同點數只有四張；X 可為0,1,2,3,4，X=1 表示恰好一張是 {rank}。')
    if key in ('ex2','pr2'):
        n=(3 if key=='ex2' else 4)+a
        initial=(1,n) if key=='ex2' else (2,n-1)
        pairs=[initial]+[pair for pair in combinations(range(n+1),2) if pair!=initial]
        i,j=pairs[b]
        d={k:R(comb(n,k),2**n) for k in range(n+1)}
        text=f'丟一枚均勻硬幣 {n} 次，令 X 表示正面出現的次數。\n(1) 寫出 X 所有可能取值。\n(2) 求 P(X={i}) 與 P(X={j})。'
        return result(text,[support(d),part('p1',f'(2) P(X={i})',d[i]),part('p2',f'(2) P(X={j})',d[j])],H_PROB,ds(d)+f'故 P(X={i})、P(X={j}) 分別為 '+math(lx(d[i])+','+lx(d[j]))+'。')
    if key=='ex3':
        w=2+b;r=3+a
        d={};surv=sp.S.One
        for t in range(w+1):
            d[t+1]=surv*R(r,r+w-t);surv*=R(w-t,r+w-t)
        cut=2
        text=f'袋中有白球 {w} 顆、紅球 {r} 顆，每次任取一球，不放回，直到取到紅球才停止。各球機會相同。令 X 表示取出的總球數。\n(1) 寫出 X 的機率分布表。\n(2) 求 P(X≤{cut})。'
        val=sum(p for x,p in d.items() if x<=cut)
        return result(text,tableparts(d,[part('prob',f'(2) P(X≤{cut})',val)]),H_PROB,ds(d)+'將前兩項機率相加，得 '+math(lx(val))+'。')
    if key=='pr3':
        n=3+b;start=1+a
        d=dist(abs(x-y) for x,y in product(range(start,start+n),repeat=2));cut=1
        text=f'甲、乙各從 {start} 至 {start+n-1} 共 {n} 個整數任選一個，可重複選取，各數機會均等。令 X 表示兩數之差的絕對值。\n(1) 寫出 X 的機率分布表。\n(2) 求 P(X≥{cut})。'
        val=1-d[0]
        return result(text,tableparts(d,[part('prob','(2) P(X≥1)',val)]),H_PROB,ds(d)+'至少1的機率為 1-P(X=0)='+math(lx(val))+'。')
    if key=='ex4':
        c=100+10*m; vals=[c,2*c,2*c,3*c];d=dist(sum(t) for t in combinations(vals,2));e=moments(d)[0]
        text=f'4 個紅包袋分別裝有 {vals[0]}、{vals[1]}、{vals[2]}、{vals[3]} 元，等可能任取 2 個。令 X 表示總金額，求期望值。'
        return result(text,[part('e','E(X)',e)],H_MOM,ds(d)+'故 E(X)='+math(lx(e))+' 元。')
    if key=='pr4':
        n=8+a;r=3+b; d=dist(sum(t) for t in combinations([1]*r+[0]*(n-r),2));e=moments(d)[0]
        text=f'盒中有 {n} 顆巧克力，{r} 顆為杏仁內餡，等可能任取 2 顆。令 X 為杏仁巧克力顆數，求 E(X)。'
        return result(text,[part('e','E(X)',e)],H_MOM,ds(d)+'故 E(X)='+math(lx(e))+'。')
    if key=='ex5':
        u=100+10*a;v=50+10*a;w=20+5*b; n=12+m; E=R(3*u+6*v+n*w,9+n)
        text=f'袋中有 {u} 元代幣 3 枚、{v} 元代幣 6 枚、{w} 元代幣 n 枚，各代幣等可能。抽出一枚所得金額 X 的期望值為 '+math(lx(E))+' 元，求 n。'
        return result(text,[part('n','n',n)],H_INV,'令 '+math(r'\frac{'+f'{3*u+6*v}+{w}n'+r'}{9+n}='+lx(E))+'，解得 '+math(f'n={n}')+'。')
    if key=='pr5':
        u=200+10*a;v=500+20*b;k=800+30*m;E=R(3*u+2*v+k,6)
        text=f'擲公正骰子一次，1、2、3點得 {u} 元，4、5點得 {v} 元，6點得 k 元。所得金額 X 的期望值為 '+math(lx(E))+' 元，求 k。'
        return result(text,[part('k','k',k)],H_INV,'列式 '+math(r'\frac{'+f'{3*u+2*v}+k'+r'}6='+lx(E))+'，得 '+math(f'k={k}')+'。')
    if key in ('ex6','pr6','ex7','pr7'):
        if key=='ex6':
            vals=[2+a+(2+b)*i for i in range(4)];d=dist(vals)
            text='袋中有編號 '+','.join(map(str,vals))+' 的球各一顆，等可能取一球，令 X 為編號，求期望值、變異數與標準差。'
        elif key=='pr6':
            vals=[5+a+i for i in range(4)]; weights=[1,2,3,4+b]
            d={x:R(w,sum(weights)) for x,w in zip(vals,weights)}
            text='摸彩箱內標示 '+','.join(map(str,vals))+' 折的球分別有 '+','.join(map(str,weights))+' 顆，等可能任取一球。令 X 為折扣數，求期望值、變異數與標準差。'
        elif key=='ex7':
            # Retain directly proportional weighting, vary face labels.
            labels=list(range(1+m,7+m))
            d={k:R(k,sum(labels)) for k in labels}
            text=f'投擲一粒不公正特製骰子，其六面點數依序為 {labels[0]} 至 {labels[-1]}，各點數出現的機率與該點數成正比。令 X 為點數，求期望值與變異數。'
        else:
            n=4+b;start=1+a;vals=list(range(start,start+n));d=dist(max(t) for t in combinations(vals,2))
            text=f'袋中裝有編號 {start} 至 {start+n-1} 的球各一顆，等可能任取兩顆，令 X 為最大編號，求期望值、變異數與標準差。'
        want='ev' if key=='ex7' else 'evs'
        return result(text,momentparts(d,want),H_MOM,ms(d,'s' in want))
    if key=='ex8':
        hi=200+20*a;lo=100+10*b;A=hi-lo;B=2*lo
        d={0:R(1,4),1:R(1,2),2:R(1,4)};e,v,s=moments(d)
        text=f'顧客同時丟兩枚均勻硬幣一次，每枚正面得 {hi} 元，每枚反面得 {lo} 元。X 表示正面枚數，Y 表示所得金額。\n(1) 求 E(X) 與 σ(X)。\n(2) Y=aX+b，求 a,b。\n(3) 求 E(Y) 與 σ(Y)。'
        parts=[part('ex','(1) E(X)',e),part('sx','(1) σ(X)',s),part('a','(2) a',A),part('b','(2) b',B),part('ey','(3) E(Y)',A*e+B),part('sy','(3) σ(Y)',abs(A)*s)]
        return result(text,parts,H_AFF,ms(d)+math(f'Y={A}X+{B}')+'，故 '+math('E(Y)='+lx(A*e+B)+r',\ \sigma(Y)='+lx(abs(A)*s))+'。')
    if key=='pr8':
        A=-(2+a);B=3+b;e=-22+m;s=7+b
        text='已知隨機變數 X 滿足 '+math(f'E({A}X+{B})={A*e+B}')+'、'+math(f'Var({A}X+{B})={A*A*s*s}')+'，求 E(X)、Var(X) 與 σ(X)。'
        return result(text,[part('e','E(X)',e),part('v','Var(X)',s*s),part('s','σ(X)',s)],H_AFF,'由線性關係逆推，'+math(f'E(X)={e},Var(X)={s*s},'+r'\sigma(X)='+str(s))+'。')
    if key=='tf1':
        n=3+m//2;val=R(1,2**n) if m%2 else R(0)
        return result(f'丟均勻硬幣 {n} 次，令 X 為正面次數，則 '+math('P(X=0)='+lx(val))+'。判斷正誤。',[truth(val==R(1,2**n))],H_PROB,'全部反面的機率為 '+math(lx(R(1,2**n)))+'，據此判斷。')
    if key=='tf2':
        x=1+a;y=x+1+b;val=R(1) if m%2==0 else R(1,2)
        return result(f'若 X 所有可能取值為 {x}、{y}，則 '+math(f'P(X={x})+P(X={y})='+lx(val))+'。判斷正誤。',[truth(val==1)],H_PROB,'所有可能取值對應的事件互斥且完備，機率總和必為 1。')
    if key=='tf3':
        e=2+a;A=-2-b;B=3;v=A*e+B if m%2 else A*e+B-3
        return result('若 '+math(f'E(X)={e},Y={A}X+{B}')+'，則 '+math(f'E(Y)={v}')+'。判斷正誤。',[truth(v==A*e+B)],H_AFF,'正確期望值為 '+math(f'{A}'+r'\cdot '+f'{e}+{B}={A*e+B}')+'。')
    if key=='basic1':
        n=5+2*a+2*b;start=1+2*b;end=start+n-1
        text=f'從 {start} 至 {end} 中任取兩個相異整數，令 X 表示取到偶數的個數。\n(1) 寫出 X 所有可能取值。\n(2) 描述 X=0 的事件。'
        aliases=['兩個奇數','兩個都是奇數','取到兩個奇數','取到2個奇數','都是奇數','沒有偶數','沒有取到偶數','取到0個偶數','沒有抽到偶數','皆為奇數','兩數皆為奇數','兩個相異奇數','取到兩個相異的奇數','兩個相異數字都是奇數','取到的兩個數字均為奇數','取出兩個奇數','兩數均為奇數','兩數皆是奇數','兩個數皆為奇數']
        if m==0:aliases+=['{1,3},{1,5},{3,5}','(1,3),(1,5),(3,5)']
        return result(text,[support(range(3)),event('event','(2) 事件描述','兩個都是奇數',aliases)],H_SUPPORT,'X 最少0、最多2；X=0 表示兩個都不是偶數，即兩個都是奇數。')
    if key=='basic2':
        r=4+a;w=2+b;n=r+w
        p=R(comb(r,2),comb(n,2));q=1-R(comb(w,2),comb(n,2))
        text=f'袋中有紅球 {r} 顆、白球 {w} 顆，等可能任取2顆，令 X 為紅球數。\n(1) 寫出 X 所有可能取值。\n(2) 求 P(X=2)。\n(3) 求 P(X≥1)。'
        return result(text,[support(range(3)),part('p2','(2) P(X=2)',p),part('p1','(3) P(X≥1)',q)],H_PROB,'組合數計算得 '+math('P(X=2)='+lx(p)+r',\ P(X\ge1)='+lx(q))+'。')
    if key=='basic3':
        a0=1+a;b0=2+a+b;d=dist(x*x+y*y for x,y in product([a0,b0],repeat=2));cut=a0*a0+b0*b0+1
        if m==0:cut=7
        p=sum(p for x,p in d.items() if x<=cut)
        text=f'甲、乙各從 {a0} 與 {b0} 任選一數，各數等可能。令 X 為兩數平方和，求 P(X≤{cut})。'
        return result(text,[part('prob',f'P(X≤{cut})',p)],H_PROB,ds(d)+'符合事件的機率合計 '+math(lx(p))+'。')
    if key=='basic4':
        n=2+a+b;face=6-b;v=R(n,6)
        return result(f'擲公正骰子 {n} 次，令 X 為點數 {face} 出現次數，求 E(X)。',[part('e','E(X)',v)],H_MOM,'每次出現指定點數的機率為 1/6；期望值 '+math(lx(v))+'。')
    if key=='basic5':
        a0=500+50*a;b0=200+20*b;n=13+m;E=R(2*a0+5*b0,7+n)
        text=f'箱中有黃球2顆、紅球5顆、白球n顆。等可能取一球，黃、紅、白分別得 {a0} 元、{b0} 元、0 元。已知所得金額 X 的期望值為 '+math(lx(E))+' 元，求 n。'
        return result(text,[part('n','n',n)],H_INV,'由期望值列式 '+math(r'\frac{'+str(2*a0+5*b0)+r'}{7+n}='+lx(E))+'，得 '+math(f'n={n}')+'。')
    if key=='basic6':
        low=1+a;hi=5+a+b; d=dist(sum(t) for t in combinations([low]*2+[hi]*2,2))
        return result(f'袋中有 {low} 元、{hi} 元代幣各2枚，等可能任取2枚。令 X 為總金額，求期望值與標準差。',momentparts(d,'es'),H_MOM,ms(d))
    if key=='basic7':
        # Same finite stopping model; non-original variants use ordinary trial context.
        # Keep the same truncated geometric model and 20 distinct cases,
        # but avoid unwieldy probabilities and 9+ digit squared denominators.
        n=3+b;p=(R(2,3),R(1,2),R(1,3),R(1,4),R(3,4))[a]
        d={k:(1-p)**(k-1)*p for k in range(1,n)}; d[n]=(1-p)**(n-1)
        text=f'某遊戲最多進行 {n} 次獨立試驗，每次成功機率為 '+math(lx(p))+'。第一次成功即停止，否則做到次數用盡。令 X 為實際試驗次數，求期望值、變異數、標準差。'
        return result(text,momentparts(d,'evs'),H_MOM,ms(d))
    if key=='basic8':
        A=3+a;B=5+b*2;d={0:R(1,6),1:R(4,6),2:R(1,6)};e,v,_=moments(d)
        text=f'公正特製骰子的六面為 0,1,1,1,1,2 點。投擲一次，金額為點數的 {A} 倍再加 {B} 元。X 為點數，Y 為金額。\n(1) 求 E(X) 與 Var(X)。\n(2) 寫出 X 與 Y 的關係。\n(3) 求 E(Y) 與 Var(Y)。'
        parts=[part('ex','(1) E(X)',e),part('vx','(1) Var(X)',v),part('rel','(2) X、Y 關係',f'y={A}x+{B}','relation'),part('ey','(3) E(Y)',A*e+B),part('vy','(3) Var(Y)',A*A*v)]
        return result(text,parts,H_AFF,ms(d)+math(f'Y={A}X+{B}')+'，故 '+math('E(Y)='+lx(A*e+B)+',Var(Y)='+lx(A*A*v))+'。')
    if key=='adv9':
        # Known p0,p3; solve two equations for p1,p2 using E.
        p0=R(3+a,12+a+b);p3=R(2+b,12+a+b);p1=R(4,12+a+b);p2=R(3,12+a+b)
        d={0:p0,1:p1,2:p2,3:p3};e,v,_=moments(d)
        text='設隨機變數 X 的機率分布表如下。設 '+math('E(X)='+lx(e))+'。\n(1) 求 a、b。\n(2) 求 Var(X)。'
        parts=[part('a','(1) a',p1),part('b','(1) b',p2),part('v','(2) Var(X)',v)]
        return result(text,parts,H_INV,'先以機率總和及期望值列聯立方程；解得 '+math('a='+lx(p1)+',b='+lx(p2))+'。再以 '+math('Var(X)=E(X^2)-E(X)^2='+lx(v))+'。')
    if key=='adv10':
        vals=[100+10*a,200+10*b,500+10*m];d=dist(sum(t) for t in combinations(vals,2));e=moments(d)[0]
        return result(f'有 {vals[0]}、{vals[1]}、{vals[2]} 元紅包袋各一個。甲、乙依序各抽一袋，不放回且各袋等可能。令 X 為金額總和，求 E(X)。',[part('e','E(X)',e)],H_MOM,ds(d)+'故 E(X)='+math(lx(e))+' 元。')
    if key=='adv11':
        pa=R(1+a,4+a+b);pb=R(2+b,3+a+b);d=Counter()
        for x in (0,1):
            for y in (0,1):
                p=(pa if x else 1-pa)*(pb if y else 1-pb)
                if x and y:d[5]+=p
                else:
                    for z in (0,1):d[3*x+2*y+2*z]+=p*(pb if z else 1-pb)
        d=dict(sorted(d.items()));val=sum(p for x,p in d.items() if x>3);e=moments(d)[0]
        text='籃球甄選先 A 處投第一球，再 B 處投第二球；前兩球皆進即停止，否則在 B 處投第三球。A、B 每進一球分別得3、2分，命中率分別為 '+math(lx(pa))+ '、'+math(lx(pb))+'（各投球獨立）。令 X 為得分。\n(1) 寫出 X 機率分布表。\n(2) 求 P(X>3)。\n(3) 求 E(X)。'
        return result(text,tableparts(d,[part('prob','(2) P(X>3)',val),part('e','(3) E(X)',e)]),H_PROB,ds(d)+'故 '+math('P(X>3)='+lx(val)+',E(X)='+lx(e))+'。')
    raise KeyError(key)
def editable_table(parts):
    rows=[]; blanks=[]
    n=sum(p['key'].startswith('x') for p in parts)
    for i in range(n):
        row=['','']; rows.append(row)
        for j in range(2):
            p=parts[2*i+j]
            blanks.append(dict(row=i,col=j,field_key=p['key'],label=p['label'],input_type='text'))
    for p in parts[2*n:]:
        i=len(rows);rows.append([p['label'],''])
        blanks.append(dict(row=i,col=1,field_key=p['key'],label=p['label'],input_type='text'))
    return dict(type='table_fill',headers=['x／題目','機率／答案'],rows=rows,visible_table=rows,blank_cells=blanks,answer_order=[p['key'] for p in parts])
def build(source,seed=0):
    order=int(source['source_order']);key=KEYS[order]; seed=int(seed or 0)
    text,parts,hints,sol=draw(key,seed)
    fixed=key in FIXED_KEYS
    original=seed==0 or fixed
    if original:
        text=source['problem_text']
        sol=source.get('detailed_solution') or sol
    ungraded=key in PROOF_KEYS
    answer={p['key']:p['answer'] for p in parts} or {'reference':'自學'}
    contract=dict(answer_type='multi_part',checker_key=SOURCE_CHECKER,parts=parts,presentation_mode='multi_part')
    figures=list(source.get('figures') or []) if original else []
    q=dict(question_text=text,question=text,correct_answer=answer,answer=answer,answer_contract=contract,answer_type='multi_part',checker=SOURCE_CHECKER,checker_key=SOURCE_CHECKER,presentation_mode='multi_part',hints=hints,tutor_hints=hints,handwriting_hints=hints,part_hints=hints,handwriting_allowed=True,auto_graded=not ungraded,graded=not ungraded,records_skill_mastery=order<=LAST_LEARNING_ORDER and not ungraded,chapter_assessment=order>LAST_LEARNING_ORDER,assessment_total_score=False if order>LAST_LEARNING_ORDER else None,question_layout='general_high_multipart',variation_available=not fixed,generator_mode='original_fallback' if fixed else 'generated',original_retention_reason='題目依賴教材原圖，保留原題與原圖。' if fixed else None,explanation=sol,detailed_solution=sol,reference_solution=sol,source_id=source.get('id'),textbook_example_id=source.get('id'),source_order=order,builder_key=key,skill_id=source.get('skill_id'),seed=seed,variant=not original,fixed_source=fixed,fixed_original=fixed,drawing_question=False,source_contract_version=CONTRACT_VERSION,handwriting={'enabled':True,'fields':[p['key'] for p in parts if p.get('handwriting')]},figures=figures,image_assets=figures)
    if any(p['checker']=='number_list' for p in parts):q['answer_instruction']='若有多個值，請全部填寫，以逗號分隔。'
    if key in CONCEPT_KEYS:q['answer_instruction']='正確請選○，錯誤請選×。'
    if key in ('ex3','pr3','adv11'):
        q['table_data']=editable_table(parts)
        q['answer_instruction']='機率分布表的 x 請由小到大排列；各格都要填寫。'
        q['question_text']=q['question']=text+'\n（分布表的 x 請由小到大排列。）'
    if key=='adv9' and not original:
        m=seed%20;a=m%5;b=m//5
        p0=R(3+a,12+a+b);p3=R(2+b,12+a+b)
        table=math(r'\begin{array}{c|cccc}x&0&1&2&3\\\hline P(X=x)&'+lx(p0)+'&a&b&'+lx(p3)+r'\end{array}')
        text=text.replace('如下。','如下。\n'+table+'\n')
        q['question_text']=q['question']=text
    if key in ('ex1','pr1','basic1'):
        q['answer_instruction']='多個取值用逗號分隔；事件描述用中文文字輸入。'
    for p in parts:
        if p['checker']=='event_text':p['input_type']='text'
    
    if figures:
        q['image_url']=figures[0].get('url') or figures[0].get('path')
        q['visual_spec']=dict(kind='image',usage='practice_scratchpad_background',placement='stem_with_handwriting',handwriting_allowed=True,count=len(figures),option_figure=False,background_separate_from_ink=True)
    else:q['visual_spec']=dict(kind='handwriting',handwriting_allowed=True,placement='handwriting')
    return q
