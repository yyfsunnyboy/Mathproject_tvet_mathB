"""Elective A upper U5 source-specific integration contracts.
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
ORDERED_KEYS=[k for i in range(1,16) for k in (f'ex{i}',f'pr{i}')]+['ex16']+[f'tf{i}' for i in range(1,6)]+[f'basic{i}' for i in range(1,13)]+[f'adv{i}' for i in range(13,18)]
KEYS=dict(enumerate(ORDERED_KEYS,1))
LAST_LEARNING_ORDER=31
FIXED_FIGURE_KEYS={'ex10','pr10','ex12','pr12','basic7','basic9',*(f'tf{i}' for i in range(1,6))}
FIXED_KEYS=FIXED_FIGURE_KEYS
DRAWING_KEYS=set()
CONCEPT_KEYS={f'tf{i}' for i in range(1,6)}
UNGRADED_KEYS=set()
CONTRACT_VERSION='elective_a1_u05_source_contract_2026_12_23'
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
def draw(key,seed):
    orig=not seed or key in FIXED_KEYS
    m=1 if orig else mcoef(seed)
    rng=random.Random(f'elective-a1-u05:{key}:{seed}')
    # Equivalent transformations retain sign, topology, and demanded reasoning.
    if key in ('ex1','pr1'):
        A=(2 if key=='ex1' else 1)*m
        D=(1+rng.randrange(4) if not orig and key=='ex1' else int(key=='ex1'))
        end=1 if orig else 1+rng.randrange(3)
        f=A*X+D
        up=A*end**2*(N+1)/(2*N)+D*end
        low=A*end**2*(N-1)/(2*N)+D*end
        area=integ(f,0,end)
        text=f'設函數 {ff(f)} 與 x 軸、x=0 及 x={end} 所圍成的區域為 R。將 [0,{end}] 平分 n 等分。\\n(1)求上和 {math("U_n")} 與下和 {math("L_n")}。\\n(2)利用 (1) 求 R 的面積。\\n(3)利用{"梯形" if key=="ex1" else "三角形"}面積公式驗證 (2)。'.replace('\\n','\n')
        p=[part('upper','(1) 上和',up,'expression'),part('lower','(1) 下和',low,'expression'),part('area','(2) 面積',area),part('geometry','(3) 幾何面積',area)]
        return result(text,p,['每段寬度為區間長度除以 n。','遞增函數的右端點是上和，左端點是下和。','最後兩式取極限，再用幾何公式確認。'],'上和 '+math(lx(up))+'，下和 '+math(lx(low))+'，共同極限 '+math(lx(area))+'；幾何面積亦為 '+math(lx(area))+'。')
    if key in ('ex2','pr2'):
        power=3 if key=='ex2' else 2
        f=m*X**power
        rr=m*B**(power+1)*(N+1)**2/(4*N**2) if power==3 else m*B**3*(N+1)*(2*N+1)/(6*N**2)
        area=m*B**(power+1)/(power+1)
        text='已知 b>0，R 為 '+ff(f)+' 與 x 軸、x=0、x=b 所圍成的區域。將 [0,b] 平分 n 等分。令 '+math(r'\Delta x=b/n,\ t_i=ib/n')+'（右端點，i=1,…,n）。\n(1)求黎曼和 '+math(r'\sum_{i=1}^{n}f(t_i)\Delta x')+'。\n(2)求 R 的面積。'
        return result(text,[part('sum','(1) 黎曼和',rr,'expression'),part('area','(2) 面積',area,'expression')],['將右端點 t_i 代入函數。',f'提出常數後使用 i 的 {power} 次方和公式。','對黎曼和取 n 趨近無窮的極限。'],'代入右端點並求和後得 '+math(lx(rr))+'，極限為 '+math(lx(area))+'。')
    if key in ('ex3','pr3'):
        f=(-X**2+1 if key=='ex3' else X**2-X)*m
        l,h=(0,2) if key=='ex3' else (0,1)
        i=sp.Symbol('i',integer=True,positive=True)
        ss=sp.simplify(sp.summation(f.subs(X,i*h/N)*h/N,(i,1,N)))
        ans=sp.limit(ss,N,sp.oo)
        return result('求 '+vf(f,l,h)+' 的值。',P([ans]),['將積分區間平分 n 等分，取右端點。','使用一次方與平方和公式。','取黎曼和極限，注意定積分可能為負。'],'黎曼和 '+math(lx(ss))+'，取極限為 '+math(lx(ans))+'。')
    if key in ('ex4','pr4','basic1','basic11'):
        f={'ex4':X**2+5*X-4,'pr4':3*X**2-2*X+1,'basic1':-3*X**2+4*X,'basic11':2*X-4}[key]*m
        F=sp.integrate(f,X)
        if key=='ex4':
            ans=F+C; text='求 '+math(poly(f))+' 的所有反導函數。'; checker='antiderivative_family'
        elif key=='basic11':
            given=6*m; const=(given-integ(F,-1,2))/3; ans=F+const; text="已知 "+math("f'(x)="+poly(f))+" 且 "+math(r'\int_{-1}^{2}f(x)\,dx='+str(given))+"，求 f(x)。"; checker='function'
        else:
            z,v=(2,4*m) if key=='pr4' else (-1,2*m)
            ans=F+v-F.subs(X,z); text='已知 F(x) 為 '+ff(f)+' 的一個反導函數且 '+math(f'F({z})={v}')+'，求 F(x)。'; checker='function'
        return result(text,[part('function','反導函數' if key=='ex4' else '函數式',ans,checker)],['將多項式每一項反微分。','反導函數要加積分常數 C。','若有初值或積分條件，用它求出 C。'],'逐項反微分後套用題目條件，得 '+math(lx(ans))+'。')
    if key in ('ex5','pr5','basic2'):
        data={'ex5':[(4*X**3-2*X,-2,3),(3*X**2+2*X+1,2,4)],'pr5':[(-3*X**2+5,1,3),(X**3+6*X-1,-3,3)],'basic2':[(3*X**2-X+5,1,3),(2*X**3-3*X+4,-1,2)]}[key]
        data=[(f*m,l,h) for f,l,h in data]
        return result('求下列各式的值。\n'+'\n'.join(f'({i})'+vf(f,l,h) for i,(f,l,h) in enumerate(data,1)),P([integ(*d) for d in data]),['逐項求反導函數。','把上限代入反導函數。','減去下限代入值，注意負號。'],'\n'.join(f'({i})'+num_solution(*d) for i,d in enumerate(data,1)))
    if key in ('ex6','pr6','basic3'):
        A,b=sp.symbols('a b',real=True)
        if key=='ex6':
            av,bv=3*m,9*m; f1=A*X**2+2*X-1; f2=A*X**2+b; v=integ(f2.subs({A:av,b:bv}),1,3)
            text='已知 '+math(formula(f1,-1,2)+'=b')+' 且 '+math(formula(f2,1,3)+'='+lx(v))+'，求實數 a,b 的值。'
            eq1=integ(f1,-1,2)-b; eq2=integ(f2,1,3)-v
        elif key=='pr6':
            av,bv=3*m,2*m; f1=A*X+b; v1=integ(f1.subs({A:av,b:bv}),-3,1); v2=integ(f1.subs({A:av,b:bv}),2,6)
            text='已知 '+math(formula(f1,-3,1)+'='+lx(v1))+' 且 '+math(formula(f1,2,6)+'='+lx(v2))+'，求實數 a,b 的值。'
            eq1=integ(f1,-3,1)-v1; eq2=integ(f1,2,6)-v2
        else:
            av=-4*m; f1=3*X**2+A*X+1; val=integ(f1.subs(A,av),1,2)
            text='已知 '+math(formula(f1,1,2)+'='+lx(val))+'，求實數 a。'; eq1=integ(f1,1,2)-val; eq2=None
        p=[part('a','a',av)]+([] if eq2 is None else [part('b','b',bv)])
        return result(text,p,['把未知係數保留為符號。','用基本定理計算定積分。','整理所得方程式並解未知數。'],'積分條件得到 '+math(lx(eq1)+'=0')+('、'+math(lx(eq2)+'=0') if eq2 is not None else '')+'；解得 '+ '、'.join(math(d['label']+'='+d['answer']) for d in p)+'。')
    if key in ('ex7','pr7','basic4'):
        def I(l,h,f='f(x)'):return r'\int_{'+str(l)+'}^{'+str(h)+'}'+f+r'\,dx'
        if key=='ex7':
            giv=[(1,3,2*m),(3,5,6*m)]; req=[I(1,5),I(1,5,'4f(x)'),I(1,5,'(5f(x)-2x)')]; vals=[8*m,32*m,40*m-24]
        elif key=='pr7':
            giv=[(1,4,8*m),(3,4,5*m)]; req=[I(1,3),I(1,3,'2f(x)'),I(1,3,'(4f(x)+5)')]; vals=[3*m,6*m,12*m+10]
        else:
            giv=[(1,2,-3*m),(1,6,10*m)]; req=[I(2,2),I(2,6),I(1,6,'(2x-f(x))')]; vals=[0,13*m,35-10*m]
        return result('已知函數 f(x) 滿足 '+' 且 '.join(math(I(l,h)+'='+str(v)) for l,h,v in giv)+'，求下列各式的值。\n'+'\n'.join(f'({i})'+math(s) for i,s in enumerate(req,1)),P(vals),['用區間相加或相減。','常數係數可提出積分符號。','計算已知多項式項並合併。'],'依定積分的線性性及區間可加性，三式依序為 '+math(values(vals))+'。')
    if key in ('ex8','pr8'):
        roots=[-2*m,5*m] if key=='ex8' else [sp.Rational(-2*m,3)]
        g=(X-roots[0])*(X-roots[1]) if key=='ex8' else 3*X+2*m
        text='已知 a 為實數，且函數 f(x) 滿足 '+math(r'\int_a^x f(t)\,dt='+poly(g))+'。\n(1)求 f(x)。 (2)求 a 的值。'
        p=[part('f','(1) f(x)',sp.diff(g,X),'function'),part('a','(2) a',values(roots),'number_list')]
        return result(text,p,['對等式兩邊關於 x 微分。','再把 x=a 代入，積分等於 0。','列出符合條件的所有根。'],'微分得 '+math('f(x)='+poly(sp.diff(g,X)))+'。令右式為零，得 '+math('a='+values(roots))+'。')
    if key in ('ex9','pr9'):
        data=[(X**2-16,-2,3),(X**3-1,-2,3)] if key=='ex9' else [(-X**2,-2,1),(X**3,-2,1)]
        data=[(f*m,l,h) for f,l,h in data]
        text='求下列各函數與 x 軸、'+f'x={data[0][1]} 及 x={data[0][2]} 所圍成區域的面積。\n'+'\n'.join(f'({i})'+ff(f) for i,(f,l,h) in enumerate(data,1))
        return result(text,P([actual_area(*d) for d in data]),['先找到區間內零點。','以零點分段；負值區間的積分要變號。','各段面積相加。'],'按各零點分段求絕對面積，依序為 '+math(values([actual_area(*d) for d in data]))+'。')
    if key in ('ex11','pr11','basic5','basic6','basic8'):
        f,l,h={'ex11':(X**3+X**2-2*X,-2,1),'pr11':(-X**3+X,-1,1),'basic5':(-X**2-2*X+3,-3,2),'basic6':(X**3-9*X,-2,1),'basic8':(X**3-3*X**2+2*X,0,2)}[key]
        f=f*m
        text=('求 '+math(r'\int_{'+str(l)+'}^{'+str(h)+'}|'+poly(f)+r'|\,dx')+' 的值。') if key=='basic5' else ('求 '+ff(f)+' 的圖形與 x 軸'+(f'、x={l} 及 x={h}' if key=='basic6' else '')+'所圍成區域的面積。')
        ans=actual_area(f,l,h)
        return result(text,P([ans]),['解 f(x)=0 找出分點。','逐段判斷正負。','每段取正面積並相加。'],'按零點分割區間，將各段面積相加，得 '+math(lx(ans))+'。')
    if key in ('ex13','pr13'):
        if key=='ex13':
            a,b=1,m+2; h=b+2; f=sp.Abs(X-a)+sp.Abs(X-b); ans=sp.integrate(f,(X,0,h))
            text='已知 '+math('f(x)='+sp.latex(f))+'，求 '+math(r'\int_0^{'+str(h)+r'}f(x)\,dx')+' 的值。'
        else:
            l,h=-m,2; f=sp.Abs(X); ans=sp.integrate(f,(X,l,h)); text='求 '+math(r'\int_{'+str(l)+'}^{2}|x|\,dx')+' 的值。'
        return result(text,P([ans]),['找出絕對值內為零的點。','在分段區間去除絕對值。','各段積分相加。'],'依絕對值的零點分段，積分合計 '+math(lx(ans))+'。')
    if key in ('ex14','pr14','basic10'):
        r=(5 if key=='ex14' else (4 if key=='pr14' else 3))+(0 if orig else m-1)
        if key=='ex14':
            l,h=0,r; expr=r'\sqrt{'+str(r*r)+'-x^2}'; ans=sp.pi*r*r/4
        elif key=='pr14':
            l,h=sp.Rational(r,2),r; expr=r'\sqrt{'+str(r*r)+'-x^2}'; ans=sp.pi*r*r/6-r*r*sp.sqrt(3)/8
        else:
            l,h=-r,0; expr=r'(\sqrt{'+str(r*r)+'-x^2}+5)'; ans=sp.pi*r*r/4+5*r
        text='求 '+math(r'\int_{'+lx(l)+'}^{'+str(h)+'}'+expr+r'\,dx')+' 的值。'
        return result(text,P([ans]),['根號函數是圓的上半部。','確定區間對應的扇形與三角形。','利用面積關係求積分。'],'使用半徑 '+str(r)+' 的圓之幾何面積，得 '+math(lx(ans))+'。')
    if key in FIXED_KEYS:
        if key.startswith('tf'):
            v=['○','×','○','×','×'][int(key[2:])-1]
            p=[part('answer','判斷',v,'true_false',choices=[{'value':'○','label':'○'},{'value':'×','label':'×'}])]
        else:
            v={'ex10':13,'pr10':sp.Rational(19,3),'ex12':6,'pr12':2,'basic7':sp.Rational(8,3),'basic9':-3}[key]
            p=P([v])
        return result(None,p,['觀察圖中各區域在 x 軸的上方或下方。','把幾何面積與帶符號的積分分清楚。','依原題條件列式。'],'')
    if key in ('ex15','pr15'):
        # Translate horizontally so both solutions remain in the domain.
        shift=0 if orig else m-1
        f=((-X**2+8*X) if key=='ex15' else (X**2-6*X+10)).subs(X,X-shift)
        l,h=(2+shift,8+shift) if key=='ex15' else (1+shift,4+shift)
        mean=integ(f,l,h)/(h-l)
        roots=sorted([z for z in sp.solve(f-mean,X) if z.is_real and l<=z<=h],key=float)
        text='設函數 '+ff(f)+'。\n(1)求 f(x) 在區間 '+math(f'[{l},{h}]')+' 內函數值的平均 h。\n(2)已知 '+math(f'{l}\\le c\\le {h}')+' 且 f(c)=h，求 c 的值。'
        return result(text,[part('mean','(1) 平均 h',mean),part('c','(2) c',values(roots),'number_list')],['先算區間上的定積分。','除以區間長度求平均。','解 f(c)=h，僅保留區間內的根。'],'平均 '+math(lx(mean))+'，方程式的合格根為 '+math(values(roots))+'。')
    if key=='ex16':
        dur=9 if orig else 9+m-1; A=12; f=A-2*T/dur-3*T**2/dur**2
        dis=integ(f,0,dur,T); vel=dis/dur
        text='甲、乙兩車在筆直道路上行駛。兩車同時通過 A 點後，甲車以速度函數 '+math('v(t)='+poly(f))+'（公尺/秒）減速行駛，乙車以等速度行駛。經過 '+str(dur)+' 秒又同時通過 B 點。\n(1)求 A、B 兩點距離。 (2)求乙車速度。'
        return result(text,[part('distance','(1) 距離（公尺）',dis),part('speed','(2) 速度（公尺/秒）',vel)],['速度在全程均為正。','對速度函數積分得到位移。','乙車等速，因此距離除以時間。'],'距離 '+math(lx(dis))+' 公尺，乙車速度 '+math(lx(vel))+' 公尺/秒。')
    if key=='basic12':
        f=X*(X-m)*(X**3-8*m**3)
        text='已知 a 為實數，且函數 '+ff(f)+' 滿足 '+math(r"\int_0^a f'(x)\,dx=0")+'，求所有實數 a 的值。'
        return result(text,[part('a','a',values([0,m,2*m]),'number_list')],['用微積分基本定理。','原積分就是 f(a)-f(0)。','解因式分解所得方程式。'],'令 f(a)=0，所有實根為 '+math(values([0,m,2*m]))+'。')
    if key=='adv13':
        f=-X**2+99+m-1; a=integ(f,0,6); b=sum(f.subs(X,i) for i in range(6)); c=sum(f.subs(X,i) for i in range(1,7))
        opts=[r'a 表示 f(x) 的圖形與 x 軸、x=0 及 x=6 所圍成的面積','b<c',f'b>{a}',f'c<{a}']
        text='設函數 '+ff(f)+' 且 '+math(r'a=\int_0^6 f(x)\,dx,\ b=\sum_{n=0}^{5}f(n),\ c=\sum_{n=1}^{6}f(n)')+'。選出所有正確選項。\n'+'\n'.join(f'({i})'+s for i,s in enumerate(opts,1))
        p=[part('choices','正確選項','1,3,4','multi_choice',choices=[{'value':str(i),'label':f'({i}) '+s} for i,s in enumerate(opts,1)])]
        return result(text,p,['在 [0,6] 判斷 f(x) 正負。','比較左右端點黎曼和。','計算三個值後核對每個選項。'],'a='+lx(a)+'，b='+lx(b)+'，c='+lx(c)+'，因此選 (1)(3)(4)。')
    if key=='adv14':
        c=3*m*m; area=4*K/3+c/K; kval=sp.sqrt(sp.Rational(3*c,4)); amin=area.subs(K,kval)
        text='設 '+ff(-K*X**2+K)+'（k>0）與 x 軸交 A、B 兩點，A 的 x 坐標正、B 的 x 坐標負。C 為 '+math(r'(0,-\frac{'+str(c)+'}{k})')+'，R 為拋物線與 AC、BC 所圍成區域。\n(1)求 A,B 坐標。(2)求面積（以 k 表示）。(3)面積最小時 k 與最小值。'
        p=[part('A','(1) A','(1,0)','point_list'),part('B','(1) B','(-1,0)','point_list'),part('area','(2) 面積',area,'expression'),part('k','(3) k',kval),part('minimum','(3) 最小值',amin)]
        return result(text,p,['令二次函數等於零求 A、B。','面積為拋物線下方與三角形面積之和。','兩個正項用算幾不等式。'],'面積 '+math(lx(area))+'，等號於 '+math('k='+lx(kval))+'，最小值 '+math(lx(amin))+'。')
    if key=='adv15':
        f=X*(2-X)*(1+X**2)*m; ans=integ(f,0,2)
        text='設函數 '+math('f(x)='+str(m)+r'x(2-x)(1+x^2)')+'。試選取 [a,b] 使 '+math(r'\int_a^b f(x)\,dx')+' 達到最大值，並求最大值。'
        return result(text,[part('a','a',0),part('b','b',2),part('maximum','最大值',ans)],['找出 f(x) 的正值區域。','最大積分應包含全部正區域，不包含負區域。','計算這段積分。'],'正值區間為 (0,2)，故 a=0,b=2，最大值 '+math(lx(ans))+'。')
    if key=='adv16':
        root=3 if orig else 3+m-1; c=sp.Rational(5,2); g=c*((X-root)**2+1)**2-c
        text='設 a,b 為實數，f(x) 為首項係數 a 的三次多項式。已知 '+math(r'\int_b^x f(t)\,dt='+poly(g))+'，求 a,b。'
        return result(text,[part('a','a',10),part('b','b',root)],['兩邊對 x 微分得到 f(x)。','比較三次項係數。','代 x=b，右邊須為零。'],'微分之首項係數為 10；令右式為零得 '+math(f'b={root}')+'。')
    if key=='adv17':
        av,bv,cv=2*m,m,0; v1=(av+bv)/sp.Integer(3); h=2*(sp.Rational(1,2)-av/sp.Integer(12)-bv/sp.Integer(6))
        text='已知 '+math(r'f(x)=\frac a3x^3+\frac b3x+c')+' 滿足 '+math(f'f(0)=0,f(1)={lx(v1)},2'+r'\int_0^1 (x-f(x))\,dx='+lx(h))+'，求 a,b,c。'
        return result(text,[part('a','a',av),part('b','b',bv),part('c','c',cv)],['由 f(0) 求 c。','由 f(1) 得 a,b 的一條關係式。','用定積分條件得到另一條關係式，聯立。'],'聯立三個條件得 '+math(f'a={av},b={bv},c={cv}')+'。')
    raise KeyError(key)
def build(source,seed=0):
    order=int(source['source_order']);key=KEYS[order]; seed=int(seed or 0)
    text,parts,hints,sol=draw(key,seed)
    fixed=key in FIXED_KEYS
    original=seed==0 or fixed
    if original:
        text=source['problem_text']
        sol=source.get('detailed_solution') or sol
    answer={p['key']:p['answer'] for p in parts}
    contract=dict(answer_type='multi_part',checker_key=SOURCE_CHECKER,parts=parts,presentation_mode='multi_part')
    figures=list(source.get('figures') or []) if original else []
    q=dict(question_text=text,question=text,correct_answer=answer,answer=answer,answer_contract=contract,answer_type='multi_part',checker=SOURCE_CHECKER,checker_key=SOURCE_CHECKER,presentation_mode='multi_part',hints=hints,tutor_hints=hints,handwriting_hints=hints,part_hints=hints,handwriting_allowed=True,auto_graded=True,graded=True,records_skill_mastery=order<=LAST_LEARNING_ORDER,chapter_assessment=order>LAST_LEARNING_ORDER,assessment_total_score=False if order>LAST_LEARNING_ORDER else None,question_layout='general_high_multipart',variation_available=not fixed,generator_mode='original_fallback' if fixed else 'generated',original_retention_reason='題目依賴教材原圖，保留原題與原圖。' if fixed else None,explanation=sol,detailed_solution=sol,reference_solution=sol,source_id=source.get('id'),textbook_example_id=source.get('id'),source_order=order,builder_key=key,skill_id=source.get('skill_id'),seed=seed,variant=not original,fixed_source=fixed,fixed_original=fixed,drawing_question=False,source_contract_version=CONTRACT_VERSION,handwriting={'enabled':True,'fields':[p['key'] for p in parts if p.get('handwriting')]},figures=figures,image_assets=figures)
    if any(p['checker']=='number_list' for p in parts):q['answer_instruction']='若有多個值，請全部填寫，以逗號分隔。'
    if key in CONCEPT_KEYS:q['answer_instruction']='正確請選○，錯誤請選×。'
    if key=='adv13':q['answer_instruction']='選出所有正確選項。'
    if figures:
        q['image_url']=figures[0].get('url') or figures[0].get('path')
        q['visual_spec']=dict(kind='image',usage='practice_scratchpad_background',placement='stem_with_handwriting',handwriting_allowed=True,count=len(figures),option_figure=False,background_separate_from_ink=True)
    else:q['visual_spec']=dict(kind='handwriting',handwriting_allowed=True,placement='handwriting')
    return q
