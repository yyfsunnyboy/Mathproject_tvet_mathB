"""Elective A lower U2 binomial / geometric distributions and exact discrete hypothesis tests.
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
ORDERED_KEYS=[k+str(i) for i in range(1,10) for k in ("ex","pr")]+[f"tf{i}" for i in range(1,4)]+[f"basic{i}" for i in range(1,8)]+[f"adv{i}" for i in range(8,13)]
KEYS=dict(enumerate(ORDERED_KEYS,1))
LAST_LEARNING_ORDER=18
FIXED_FIGURE_KEYS={'ex3','ex8','basic3','adv9'}
FIXED_KEYS=set()
PROOF_KEYS=set()
DRAWING_KEYS=set()
CONCEPT_KEYS={f"tf{i}" for i in range(1,4)}
UNGRADED_KEYS=set()
CONTRACT_VERSION="elective_a2_u02_source_contract_2026_12_23"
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

from itertools import combinations
def binom(n,p,k):
    return R(comb(n,k))*p**k*(1-p)**(n-k) if 0<=k<=n else sp.S.Zero
def binom_dist(n,p):return {k:binom(n,p,k) for k in range(n+1)}
def tail(n,p,k,upper=False):return sum(binom(n,p,i) for i in (range(k,n+1) if upper else range(k+1)))
def b_moment(n,p):return n*p,sp.sqrt(n*p*(1-p))
def g_moment(p):return 1/p,sp.sqrt(1-p)/p
def answer(prob):return [part('prob','機率',prob)]
def m_parts(e,s):return [part('e','期望值 E(X)',e),part('s','標準差 σ(X)',s)]
def p_parts(x,y):return [part('p1','(1) 機率',x),part('p2','(2) 機率',y)]
def rejparts(n,values,obs):
    okay=obs in values
    return [part('region','(1) 拒絕域',','.join(map(str,values)),'discrete_rejection_region',support_n=n),
            part('decision','(2) 檢定結果','拒絕' if okay else '不拒絕','choice',choices=[{'value':'拒絕','label':'拒絕假設'},{'value':'不拒絕','label':'不拒絕假設'}])]
def rej(n,p,alpha,direction):
    d=binom_dist(n,p);region=[];s=sp.S.Zero
    if direction=='two':
        for k in range((n+1)//2):
            values=[k,n-k];added=sum(d[x] for x in values)
            if s+added<alpha:region+=values;s+=added
            else:break
    else:
        for k in (range(n+1) if direction=='lower' else range(n,-1,-1)):
            if s+d[k]<alpha:region.append(k);s+=d[k]
            else:break
    assert region and len(region)<n+1
    return sorted(region),s
HB=['先確認試驗次數 n 與單次成功機率 p。','恰成功 k 次的機率為組合數乘 p 的 k 次方與 (1−p) 的 n−k 次方。','遇到至少、至多等事件，將符合的機率相加，或用補事件。']
HM=['先算一回合成功機率 p。','二項期望是 np，變異數是 np(1−p)。','標準差是變異數的正平方根。']
HG=['先算一回合成功機率 p。','第一次成功在第 k 次，表示前 k−1 次皆失敗。','用 (1−p) 的 k−1 次方乘 p；若求幾次內成功，考慮補事件。']
HN=['先算每回合成功機率 p，確認成功即停止。','幾何期望為 1/p，變異數為 (1−p)/p²。','標準差為變異數的正平方根。']
HH=['先確認檢定是左尾、右尾或雙尾，使用假設的邊界機率。','從最極端的可能值開始累加二項機率。','拒絕域的機率和小於顯著水準，加入下一個極端值便達到或超過水準。觀察值落在拒絕域才拒絕。']
def bdsol(n,p):
    return '單次成功機率 '+math('p='+lx(p))+f'，共 {n} 次獨立試驗，'+math(r'P(X=k)=\binom{'+str(n)+r'}{k}p^k(1-p)^{'+str(n)+'-k}')+'。'
def show(vals):
    return '答案依序為 '+math(','.join(lx(v) for v in vals))+'。'
def draw(key,seed):
 m=int(seed)%20;a=m%5;b=m//5
 if key=='ex1':
    n=5+a;opts=4+b;p=R(1,opts);k=2
    v=binom(n,p,k);w=p**n
    return result(f'有 {n} 題 {opts} 選 1 的單選題，每題隨機選一選項且答對與否獨立。\n(1) 恰答對 {k} 題的機率。\n(2) 全部答對的機率。',p_parts(v,w),HB,bdsol(n,p)+show([v,w]))
 if key=='pr1':
    n=6+a+b;p=R(1,2);k=3+b%2;v=binom(n,p,k);w=(1-p)**n
    # keep 20 unique pairs using n and k, preserving the same event type.
    n=6+a+5*b;k=3;v=binom(n,p,k);w=(1-p)**n
    return result(f'丟一枚均勻硬幣 {n} 次。\n(1) 恰出現 {k} 次正面的機率。\n(2) 都不出現正面的機率。',p_parts(v,w),HB,bdsol(n,p)+show([v,w]))
 if key=='ex2':
    n=4+b;r=2+a;w=1+b;p=R(r,r+w);d=binom_dist(n,p);t=tail(n,p,2)
    text=f'袋中有紅球 {r} 顆、白球 {w} 顆，每次等可能取一球，觀察顏色後放回，共取 {n} 次且各次獨立。\n(1) 寫出紅球數 X 的機率分布表。\n(2) 求至多2次取到紅球的機率。'
    return result(text,tableparts(d,[part('prob','(2) P(X≤2)',t)]),HB,bdsol(n,p)+ds(d)+'前三項相加得 '+math(lx(t))+'。')
 if key=='pr2':
    n=5+a;p=R([2,1,3,4][b],6);k=3
    v=binom(n,p,k);w=tail(n,p,4,True)
    return result(f'一粒公正骰子有 {int(p*6)} 個紅色點面，其餘黑色。擲 {n} 次。\n(1) 恰3次出現紅色面。\n(2) 至少4次出現紅色面。求機率。',p_parts(v,w),HB,bdsol(n,p)+show([v,w]))
 if key=='ex3':
    n=4
    ps=[R(1,2)]+[R(i,7) for i in range(1,7)]+[R(i,11) for i in range(1,11)]+[R(i,13) for i in range(1,5)]
    p=ps[m];k=1 if m==0 else m%5;d=binom_dist(n,p);modes=[x for x,z in d.items() if z==max(d.values())]
    text='右圖彈珠檯每顆彈珠撞擊4次，最後落在編號0到4的格子；每次向右的機率為 '+math(lx(p))+'，向左機率為其補數，四次獨立。\n(1) 求落在 '+str(k)+' 號格的機率。\n(2) 寫出各格機率。\n(3) 哪一格的機率最大？'
    parts=[part('prob',f'(1) P(X={k})',d[k])]+[part(f'p{i}',f'(2) 格號 {i}',v) for i,v in d.items()]+[part('mode','(3) 機率最大的格號',','.join(map(str,modes)),'number_list')]
    return result(text,parts,HB,bdsol(n,p)+ds(d)+'最大格號 '+','.join(map(str,modes))+'。')
 if key=='pr3':
    n=3+a+b*5;p=R(3,4);v=p**n;w=binom(n,p,2)
    text=f'假設雙眼皮顯性基因 A、單眼皮隱性基因 a；父母均為 Aa，各孩子由父母獨立、等可能各取得一個基因，AA、Aa為雙眼皮（aa單眼皮）。若生 {n} 個孩子，求\n(1) 全部雙眼皮機率。\n(2) 恰有2個雙眼皮機率。'
    return result(text,p_parts(v,w),HB,bdsol(n,p)+show([v,w]))
 if key in ('ex4','pr4','ex5','pr5'):
    if key=='ex4':
      n=36+4*m;p=R(1,2);text=f'重複丟一枚均勻硬幣 {n} 次，求正面出現次數的期望值與標準差。'
    elif key=='pr4':
      n=180+6*m;p=R(1,6);text=f'重複擲一粒公正骰子 {n} 次，求指定點數6出現次數的期望值與標準差。'
    elif key=='ex5':
      n=300+4*m;p=R(1,4);text=f'重複同時丟兩枚均勻硬幣 {n} 回合，求兩枚皆正面的回合數之期望與標準差。'
    else:
      n=30+6*m;p=R(1,6);text=f'重複同時擲兩粒公正骰子 {n} 回合，求兩粒骰子點數相同的回合數之期望值與標準差。'
    e,s=b_moment(n,p);return result(text,m_parts(e,s),HM,bdsol(n,p)+'由 '+math(r'E=np,\ \sigma=\sqrt{np(1-p)}')+' 得 '+show([e,s]))
 if key=='ex6':
    k=5+m;p=R(2,3);v=p;w=(1-p)**(k-1)*p
    return result(f'甲乙隨機獨立猜拳。\n(1) 第1次就分出勝負機率。\n(2) 直到第{k}次才分出勝負機率。',p_parts(v,w),HG,'九種出拳組合中六種分勝負，所以 p=2/3。'+show([v,w]))
 if key=='pr6':
    n=3+a;k=4+b;p=R(2,2**n);v=(1-p)**(k-1)*p
    return result(f'每回合同時丟 {n} 枚均勻硬幣，觀察正反面，求直到第 {k} 回合才全部同面的機率。',answer(v),HG,'同面只有兩種；p='+math(lx(p))+'，前幾輪失敗後成功得 '+math(lx(v))+'。')
 if key=='ex7':
    red=1+a;white=2+b;p=R(comb(white,2),comb(red+white,2));e,s=g_moment(p)
    return result(f'袋中紅球 {red} 顆、白球 {white} 顆，每回合等可能同時取2顆，觀察後放回，各回合獨立。直到兩球皆白才停止，求回合數的期望、標準差。',m_parts(e,s),HN,'p='+math(lx(p))+'；用幾何分布性質，'+show([e,s]))
 if key=='pr7':
    # vary event faces and die faces count using explicitly standard die each draw;
    # preserve single designated face, add a trial-batch count only when original unchanged not possible.
    # More than one successful face is still single-die first-success, and p varies by count.
    groups=[(6,)]+[combo for k in (1,2,3) for combo in combinations(range(1,7),k) if combo!=(6,)]
    chosen=groups[m];target=len(chosen);faces=','.join(map(str,chosen))
    p=R(target,6);e,s=g_moment(p)
    return result(f'重複擲公正骰子，直到出現指定點數（{faces}中任一個）才停止，求總次數的期望值與標準差。',m_parts(e,s),HN,'每回合成功率 '+math(lx(p))+'，'+show([e,s]))
 if key=='ex8':
    nday=30+3*a;days=90+10*b;p=R(1,729)
    opt=[r'\frac23',r'(\frac13)^6',r'(\frac23)^6',r'1-(\frac13)^6',r'1-(\frac23)^6']
    shift=m%5;opt=opt[shift:]+opt[:shift];c=opt.index(r'1-(\frac13)^6')+1
    marks='①②③④⑤'
    text='香蕉販賣機有A、B、N三個鍵，每回合獨立等機率按6次，只有按出 BANANA 才得到香蕉。\n(1) 隨機按一回合，沒有獲得香蕉的機率為何？（單選）\n'+'　'.join(marks[i]+math(o) for i,o in enumerate(opt))+f'\n(2) 每天 {nday} 回合，連續 {days} 天，求香蕉總數 X 的期望值。\n(3) 求第一次獲得香蕉所需回合數 Y 的期望值。'
    parts=[part('choice','(1) 選項',str(c),'choice',choices=[{'value':str(i+1),'label':marks[i]+' '+math(o)} for i,o in enumerate(opt)]),part('ex','(2) E(X)',nday*days*p),part('ey','(3) E(Y)',1/p)]
    return result(text,parts,['一回合6鍵都符合指定順序才成功，成功率是六個獨立機率相乘。','固定回合數所得香蕉是二項分布，期望為回合數乘成功率。','首次成功回合數是幾何分布，期望為成功率倒數。'],'單次成功 '+math(lx(p))+'，(1) '+marks[c-1]+'；(2)(3) '+show([nday*days*p,1/p]))
 if key=='pr8':
    if m==0:day,N,E=30,243,10
    else:day=27*(1+b);N=27*(2+a);E=(1+b)*(2+a)
    text=f'香蕉販賣機有 A、B、N 三個鍵，每回合等機率、獨立按6次，只有按出 BANANA 才得到一根香蕉。猴子每天按 {day} 回合，連續 N 天，香蕉個數 Z 的期望值為 {E} 根，求 N。'
    return result(text,[part('n','N',N)],['先求一回合按出 BANANA 的機率。','N 天共每天回合數乘 N 回合。','用 E(Z)=回合數×成功率反推 N。'],math(f'{day}N/729={E}')+'，故 '+math(f'N={N}')+'。')
 if key in ('ex9','pr9','adv12'):
    alpha=[R(1,20),R(1,10),R(1,25),R(1,40)][b]
    if key=='ex9':
       n=8+a;p=R(1,2);direction='lower'
       region,pr=rej(n,p,alpha,direction);obs=(2 if m==0 else region[-1] if m%2 else min(n,region[-1]+1))
       text=f'工廠宣稱罰球機器人命中率 p≥1/2，檢定統計量為重複罰球 {n} 次的進球次數 X，顯著水準 '+math(lx(alpha))+f'。\n(1) 求拒絕域。\n(2) 進球 {obs} 次是否拒絕假設？'
    elif key=='pr9':
       n=6+a;p=R(1,5);direction='upper'
       region,pr=rej(n,p,alpha,direction);obs=4 if m==0 else region[0] if m%2 else max(0,region[0]-1)
       text=f'鐵路管理局宣稱火車誤點率 p≤0.2，隨機抽查 {n} 班，令 X 為誤點班數，顯著水準 '+math(lx(alpha))+f'。\n(1) 求拒絕域。\n(2) 若 {obs} 班誤點是否拒絕假設？'
    else:
       n=7+a;p=R(1,2);direction='two'
       region,pr=rej(n,p,alpha,direction);obs=1 if m==0 else region[0] if m%2 else n//2
       text=f'某系宣稱男女入學比例相等。隨機抽取 {n} 名新生，X 為女性人數，顯著水準 '+math(lx(alpha))+f'。\n(1) 求雙尾拒絕域。\n(2) 若有 {obs} 名女生，是否拒絕假設？'
    return result(text,rejparts(n,region,obs),HH,bdsol(n,p)+'拒絕域 '+math(','.join(map(str,region)))+' 的總機率 '+math(lx(pr))+' 小於顯著水準；觀察值 '+str(obs)+(' 在域內，拒絕。' if obs in region else ' 不在域內，不拒絕。'))
 if key=='tf1':
    n=4+a+b*5;k=3;actual=binom(n,R(1,2),k);claim=(R(3,4) if m==0 else actual if m%2 else actual/2)
    return result(f'均勻硬幣 {n} 次恰出現 {k} 次正面的機率為 '+math(lx(claim))+'。判斷正誤。',[truth(claim==actual)],HB,'實際機率 '+math(lx(actual))+'，據此判斷。')
 if key=='tf2':
    n=10+a+b*5;k=3;j=n-k if m%2==0 else n-k-1
    return result(f'均勻硬幣 {n} 次，恰出現 {k} 次正面的機率與恰出現 {j} 次正面的機率相等。判斷正誤。',[truth(binom(n,R(1,2),k)==binom(n,R(1,2),j))],HB,'等機率的二項分布關於 n/2 對稱；比較實際組合數。')
 if key=='tf3':
    n=3+m;p=R(1,2);claim=p**n if m%2 else n*p**n
    return result(f'均勻硬幣直到第 {n} 次才出現第一次正面，機率為 '+math(lx(claim))+'。判斷正誤。',[truth(claim==p**n)],HG,'固定順序前 n−1 次反面、末次正面，機率為 '+math(lx(p**n))+'。')
 if key=='basic1':
    n=6+a+b*5;p=R(1,2);v=binom(n,p,2);w=tail(n,p,3,True)
    return result(f'有 {n} 題是非題，每題獨立隨機作答。\n(1) 恰答對2題的機率。\n(2) 至少答對3題的機率。',p_parts(v,w),HB,bdsol(n,p)+show([v,w]))
 if key=='basic2':
    r=3+a;w=2+b;n=3;p=R(r,r+w);v=binom(n,p,2);z=tail(n,p,2,True)
    return result(f'袋中紅球 {r} 顆、白球 {w} 顆，各次取1球後放回，共3次且互相獨立。\n(1) 恰取2次紅球機率。\n(2) 紅球次數大於白球次數機率。',p_parts(v,z),HB,bdsol(n,p)+show([v,z]))
 if key=='basic3':
    ps=[R(1,2)]+[R(i,7) for i in range(1,7)]+[R(i,11) for i in range(1,11)]+[R(i,13) for i in range(1,5)]
    p=ps[m];v=binom(3,p,2)
    return result('右圖分支管道，從 A 放入彈珠，每個分支獨立且向右機率為 '+math(lx(p))+'、向左為補數，求出現在 B 的機率。',answer(v),HB,'圖中B需三次分支恰兩次向右。'+bdsol(3,p)+show([v]))
 if key in ('basic4','basic5'):
    if key=='basic4':
       n=60+3*m;p=R(1,3);text=f'甲乙獨立隨機猜拳 {n} 次，甲勝是成功，其他為失敗，求成功次數的期望值與標準差。'
    else:
       r=3+a;w=1+b;n=8;p=R(comb(r,2),comb(r+w,2));text=f'袋中有紅球 {r} 顆、白球 {w} 顆，每回合等可能取2球後放回，共 {n} 次且獨立。求兩球皆紅次數的期望值與標準差。'
    e,s=b_moment(n,p);return result(text,m_parts(e,s),HM,bdsol(n,p)+show([e,s]))
 if key=='basic6':
    # Three stopping times and seven feasible dice sums retain the same
    # geometric reasoning without enormous powers of 6. Seed 0 is original.
    k=3+m//7; target=(7,3,4,5,9,10,11)[m%7]
    p=R(6-abs(7-target),36);v=(1-p)**(k-1)*p
    return result(f'重複同時擲兩粒公正骰子，求直到第 {k} 次才出現兩骰點數和為{target}的機率。',answer(v),HG,f'兩骰和{target}的機率為 '+math(lx(p))+'，故 '+math(lx(v))+'。')
 if key=='basic7':
    n=5+2*a+b;k=4+b;p=R(n//2,n);v=(1-p)**(k-1)*p;e=1/p
    return result(f'袋中有編號1至{n}的球各1顆。每次等可能取1球後放回，各次獨立。\n(1) 求直到第{k}次才取到偶數的機率。\n(2) 求首次取到偶數所需次數的期望值。',[part('prob','(1) 機率',v),part('e','(2) E(X)',e)],HN,'每次偶數機率 '+math(lx(p))+'；'+show([v,e]))
 if key=='adv8':
    prizes=3+a;pos=7+a+b;p=R(1,2);v=binom(pos-1,p,prizes-1)*p
    return result(f'抽獎依順序，每人丟均勻硬幣一次；正面獲一份獎品。共有 {prizes} 份，全部中獎即結束，求第 {pos} 位抽獎後活動剛好結束的機率。',answer(v),['最後一人必須中獎。','在最後一人之前，必須恰抽中總獎品數−1份。','用二項機率乘最後一次成功機率。'],math(r'\binom{'+str(pos-1)+'}{'+str(prizes-1)+'}(1/2)^{'+str(pos)+'}='+lx(v))+'。')
 if key=='adv9':
    n=5;p=R(2+a%4,6);k=(2 if m==0 else (m//4)%5)
    # diagram fixed −5 to 5, vary number of right-faces and target position
    p=R(1+(m%5),6) if m else R(1,3)
    k=(m//5)+1 if m else 2
    target=2*k-5;v=binom(n,p,k);right=int(6*p)
    return result(f'圖中 P 在原點。擲公正骰子，點數{"為1" if right==1 else f"1至{right}"}向右1單位，其餘向左1單位。擲5次後 P 在 {target} 處的機率為何？',answer(v),['設向右次數 k，向左次數為 5−k。','位置等於右次數減左次數，求所需 k。','用二項分布計算恰 k 次向右。'],f'需右{k}左{5-k}次，'+bdsol(n,p)+show([v]))
 if key=='adv10':
    r=4+a;den=5+b;x=r*(den-1);n=5*den;e=R(n,den);sd=sp.sqrt(e*(1-R(1,den)))
    # m0 preserve original E=5, s=2, p=1/5, x=16,n=25.
    text=f'袋中紅球 {r} 顆、白球 x 顆，每次等可能取1球後放回，共 n 次，獨立。紅球次數期望為 '+math(lx(e))+'、標準差為 '+math(lx(sd))+'，求 x 與 n。'
    return result(text,[part('x','x',x),part('n','n',n)],['期望 E=np，標準差平方 V=np(1−p)。','用 V/E 得 1−p，再求 p。','由紅球比例 p 求 x，再用 E/p 求 n。'],math('p='+lx(R(1,den)))+'；'+show([x,n]))
 if key=='adv11':
    n=3+a;k=3+b
    # exactly one distinct among n tosses: two possible unique faces times n,
    # for n>=3 the events are disjoint.
    p=R(2*n,2**n);q=1-(1-p)**k;e=1/p
    text=f'從 {n} 人選1人買飲料，每人每輪丟一枚均勻硬幣，若恰有一人的面與其餘所有人不同就獲選，否則重來。\n(1) 第一輪就決定人選的機率。\n(2) {k} 輪內含第{k}輪決定人選的機率。\n(3) 所需輪數的期望值。'
    return result(text,[part('p1','(1) 第一輪成功',p),part('p2',f'(2) {k}輪內成功',q),part('e','(3) E(X)',e)],['先數有且僅有一人不同面的結果，與全部等可能結果比較。','k輪內至少一輪成功，等於1減各輪都失敗。','首次成功的期望值為成功機率的倒數。'],'單輪成功率 '+math(lx(p))+'。'+show([p,q,e]))
 raise KeyError(key)
def editable_table(parts,key):
    if key=='ex3':
        rows=[];blanks=[]
        for i,p in enumerate(parts):
            label=p['label'] if i in (0,len(parts)-1) else str(i-1)
            rows.append([label,''])
            blanks.append(dict(row=i,col=1,field_key=p['key'],label=p['label'],input_type='text'))
        return dict(type='table_fill',headers=['格號／小題','機率／答案'],rows=rows,visible_table=rows,blank_cells=blanks,answer_order=[p['key'] for p in parts])
    rows=[];blanks=[];n=sum(p['key'].startswith('x') for p in parts)
    for i in range(n):
        rows.append(['',''])
        for j in range(2):
            p=parts[2*i+j];blanks.append(dict(row=i,col=j,field_key=p['key'],label=p['label'],input_type='text'))
    for p in parts[2*n:]:
        i=len(rows);rows.append([p['label'],'']);blanks.append(dict(row=i,col=1,field_key=p['key'],label=p['label'],input_type='text'))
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
    figures=list(source.get('figures') or []) if key in FIXED_FIGURE_KEYS else []
    q=dict(question_text=text,question=text,correct_answer=answer,answer=answer,answer_contract=contract,answer_type='multi_part',checker=SOURCE_CHECKER,checker_key=SOURCE_CHECKER,presentation_mode='multi_part',hints=hints,tutor_hints=hints,handwriting_hints=hints,part_hints=hints,handwriting_allowed=True,auto_graded=not ungraded,graded=not ungraded,records_skill_mastery=order<=LAST_LEARNING_ORDER and not ungraded,chapter_assessment=order>LAST_LEARNING_ORDER,assessment_total_score=False if order>LAST_LEARNING_ORDER else None,question_layout='general_high_multipart',variation_available=not fixed,generator_mode='original_fallback' if fixed else 'generated',original_retention_reason='題目依賴教材原圖，保留原題與原圖。' if fixed else None,explanation=sol,detailed_solution=sol,reference_solution=sol,source_id=source.get('id'),textbook_example_id=source.get('id'),source_order=order,builder_key=key,skill_id=source.get('skill_id'),seed=seed,variant=not original,fixed_source=fixed,fixed_original=fixed,drawing_question=False,source_contract_version=CONTRACT_VERSION,handwriting={'enabled':True,'fields':[p['key'] for p in parts if p.get('handwriting')]},figures=figures,image_assets=figures)
    if any(p['checker']=='number_list' for p in parts):q['answer_instruction']='若有多個值，請全部填寫，以逗號分隔。'
    if key in CONCEPT_KEYS:q['answer_instruction']='正確請選○，錯誤請選×。'
    if key in ('ex2','ex3'):
        q['table_data']=editable_table(parts,key)
        q['answer_instruction']='各格都要填寫。'+('分布表 x 由小到大排列。' if key=='ex2' else '')
        q['question_text']=q['question']=text+('\n（分布表的 x 請由小到大排列。）' if key=='ex2' else '')
    if key in ('ex9','pr9','adv12'):
        q['answer_instruction']='拒絕域請填所有合適整數，以逗號分隔，並選擇是否拒絕。'
    for p in parts:
        if p.get('choices'):p['input_type']='select'
    if figures:
        q['image_url']=figures[0].get('url') or figures[0].get('path')
        q['visual_spec']=dict(kind='image',usage='practice_scratchpad_background',placement='stem_with_handwriting',handwriting_allowed=True,count=len(figures),option_figure=False,background_separate_from_ink=True)
    else:q['visual_spec']=dict(kind='handwriting',handwriting_allowed=True,placement='handwriting')
    return q
