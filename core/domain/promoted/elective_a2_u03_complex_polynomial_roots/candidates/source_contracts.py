from __future__ import annotations
import sympy as sp
from .checkers import SOURCE_CHECKER
X=sp.Symbol('x',real=True)
K=sp.Symbol('k',real=True)
I=sp.I
R=sp.Rational
ORDERED_KEYS=['pr1','ex1','pr2','ex2','pr3','ex3','pr4','ex4','pr5','ex5','pr6','ex6','pr7','ex7','pr8','ex8','pr9','ex9','pr10','pr11','ex10','pr12','ex11','pr13','ex12','pr14','ex13','pr15','ex14','pr16','ex15','pr17','ex16','pr18']+[f'tf{i}' for i in range(1,6)]+[f'basic{i}' for i in range(1,12)]+[f'adv{i}' for i in range(12,16)]
KEYS=dict(enumerate(ORDERED_KEYS,1))
LAST_LEARNING_ORDER=34
FIXED_FIGURE_KEYS=set()
FIXED_KEYS=set()
PROOF_KEYS=set()
DRAWING_KEYS=set()
CONCEPT_KEYS={f'tf{i}' for i in range(1,6)}
UNGRADED_KEYS=set()
CONTRACT_VERSION='elective_a2_u03_source_contract_2026_12_23'
def lx(v):return sp.latex(sp.simplify(v))
def math(v):return r'\('+str(v)+r'\)'
def poly(f):return sp.latex(sp.expand(f))
def part(key,label,answer,checker='number',**extra):
    if not isinstance(answer,str):answer=lx(answer)
    return dict(key=key,label=label,answer=answer,checker=checker,scored=True,handwriting=checker not in ('choice','multi_choice','true_false'),input_mode='choice' if checker in ('choice','multi_choice','true_false') else 'text',**extra)
def parts(vals,labels=None):
    return [part('p'+str(j),labels[j-1] if labels else (f'({j})' if len(vals)>1 else '答案'),v) for j,v in enumerate(vals,1)]
def pair(a,b,lab=''):
    return [part('a',lab+'a',a),part('b',lab+'b',b)]
def roots(vals,key='roots',label='所有根'):
    return part(key,label,','.join(lx(v) for v in vals),'complex_root_list')
def interval_answer(txt,key='range',label='範圍'):
    return part(key,label,txt,'interval')
def choice(answer,options=4,multi=True):
    return part('choice','正確選項',','.join(map(str,answer)) if multi else str(answer[0]),'multi_choice' if multi else 'choice',choices=[{'value':str(j),'label':f'({j})'} for j in range(1,options+1)])
def tf(ok):
    return part('choice','判斷','○' if ok else '×','true_false',choices=[{'value':'○','label':'○ 正確'},{'value':'×','label':'× 錯誤'}])
H_COMPLEX=['先把每個複數寫成實部加虛部乘 i。','運算時利用 i²=-1；分母有 i 時乘共軛複數。','分別整理實部、虛部，再檢查符號。']
H_ROOT=['把方程式整理為等於零。','用因式分解、配方、二次公式或共軛根性質找根。','把每個根代回原式，留意題目要所有根還是相異根。']
H_VIETA=['先由方程式係數寫出根和 s、根積 p。','將要求的式子用 s、p 表示。','化簡並核對分母與正負號。']
H_RANGE=['找出根的存在條件：判別式或極值符號。','列出對參數的嚴格或非嚴格不等式。','解不等式，檢查端點是否符合條件。']
H_IVT=['利用多項式連續的性質，找出函數值異號的區間。','各異號區間至少有一實根；再用次數、整數根或共軛性判斷。','核對是否恰好得到題目所求，別把至少一根誤當成恰一根。']
H_NEWTON=['先寫出 f(x) 與 f′(x)。','用牛頓遞迴公式更新近似值。','用相鄰兩個指定小數位數檢查異號，依題意取位。']
def result(text,p,h,sol):
    return text,p,h,sol
def finish(text,p,h,explain):
    return result(text,p,h,explain+'。')
def eq(f):return math(poly(f)+'=0')
def draw(key,seed):
    m=int(seed)%20;q=m+1
    if key=='pr1':
        a=[3*q*q,4*q*q,12*q*q]
        p=[roots([sp.sqrt(n)*I,-sp.sqrt(n)*I],f'p{j}',f'({j}) 所有根') for j,n in enumerate(a,1)]
        return finish('以 i 表示下列方程式的根：\n'+'\n'.join(f'({j}) '+eq(X**2+n) for j,n in enumerate(a,1)),p,H_ROOT,'移項得 x²=-正數，取正負平方根並乘 i')
    if key in ('ex1','pr2'):
        z=[q-2*I,4*q,3*q*I] if key=='ex1' else [q*sp.sqrt(2)+3*I,-q*sp.sqrt(5)*I,0]
        vals=[];labels=[]
        for j,v in enumerate(z,1):
            vals.extend([sp.re(v),sp.im(v)]);labels.extend([f'({j}) 實部',f'({j}) 虛部'])
        return finish('求下列各複數的實部與虛部：'+ '；'.join(math(lx(v)) for v in z),parts(vals,labels),H_COMPLEX,'若 z=a+bi，實部是 a、虛部是 b（不是 bi）')
    if key in ('ex2','pr3','basic1'):
        a=q+2;b=q+1
        if key=='ex2':
            text='已知實數 a、b 滿足 '+math(f'(a-2)+4i={a-2}+2bi')+'，求 a、b。';b=2
        elif key=='pr3':
            a=q+1;b=-a-4;text='已知實數 a、b 滿足 '+math(f'(a+b+4)+(a-{a})i=0')+'，求 a、b。'
        else:
            a=q+2;b=q+3;text='已知實數 a、b 滿足 '+math(f'(3+2i)a+(2-2i)b={lx(3*a+2*b+(2*a-2*b)*I)}')+'，求 a、b。'
        return finish(text,pair(a,b),H_COMPLEX,'比較兩端實部與虛部得二元聯立方程式，解出 a、b')
    if key in ('ex3','pr4'):
        z,w=(q+2+4*I,5-3*I) if key=='ex3' else (q+1+sp.sqrt(3)*I,q+1-sp.sqrt(3)*I)
        p=parts([sp.expand(z+w),sp.expand(z-w),sp.expand(z*w)],['(1) 和','(2) 差','(3) 積'])
        return finish('已知 '+math('z_1='+lx(z)+',z_2='+lx(w))+'。\n(1) '+math('z_1+z_2')+'；(2) '+math('z_1-z_2')+'；(3) '+math('z_1z_2')+'。',p,H_COMPLEX,'同類項相加減；乘法展開後使用 i²=-1')
    if key=='ex4':
        start=q;ns=list(range(start,start+8));vs=[I**j for j in ns]
        ps=parts(vs+[sum(vs)],[f'(1) i 的 {j} 次方' for j in ns]+['(2) 總和'])
        return finish(f'(1) 求 '+math(f'i^{{{start}}},i^{{{start+1}}},\\ldots,i^{{{start+7}}}')+'。\n(2) 求上述8項之和。',ps,H_COMPLEX,'i 的四次方等於1，每四項循環且和為0')
    if key=='pr5':
        p=parts([I**(50+m),sum(I**j for j in range(10+m,16+m))])
        return finish('(1) '+math(f'i^{{{50+m}}}')+'。\n(2) '+math(f'i^{{{10+m}}}+\\cdots+i^{{{15+m}}}')+'。',p,H_COMPLEX,'指數除以4取餘數；每完整四項和為0')
    if key in ('ex5','pr6','basic2'):
        if key=='ex5':
            a,b,c,d=1,3*q+4*I,2+q*I,1-I
            terms=[r'\frac{'+lx(a)+'}{'+lx(b)+'}',r'\frac{'+lx(c)+'}{'+lx(d)+'}'];vs=[a/b,c/d]
        elif key=='pr6':
            a,b,c,d=q+3*I,-1+3*I,2*q+I,I
            terms=[r'\frac{'+lx(a)+'}{'+lx(b)+'}',r'\frac{'+lx(c)+'}{'+lx(d)+'}'];vs=[a/b,c/d]
        else:
            a,b,c,d=2*q-3*I,-3+5*I,2*q-I,1+I
            terms=['('+lx(a)+')-('+lx(b)+')',r'\frac{'+lx(c)+'}{'+lx(d)+'}',f'(i^{{{3+4*m}}}+1)(i^6-i^3+1)']
            vs=[a-b,c/d,(I**(3+4*m)+1)*(I**6-I**3+1)]
        return finish('將各式化為 '+math('a+bi')+'：\n'+'\n'.join(f'({j}) '+math(v) for j,v in enumerate(terms,1)),parts([sp.simplify(sp.expand_complex(v)) for v in vs]),H_COMPLEX,'將分母乘其共軛，利用 i²=-1 再化簡')
    if key in ('ex6','pr7','basic3'):
        cases=[(X-q)**2+4] if key=='ex6' else ([X**2+q*X+q*q,2*X**2+2*q*X+q*q] if key=='pr7' else [X**2+7*q*q,(X-q)**2+3])
        # x real assumptions would suppress complex solutions; use unconstrained dummy
        Z=sp.Symbol('z')
        ps=[roots(sp.solve(f.subs(X,Z),Z),f'p{j}',f'({j}) 所有根' if len(cases)>1 else '所有根') for j,f in enumerate(cases,1)]
        return finish('解方程式：\n'+'\n'.join(f'({j}) '+eq(f) if len(cases)>1 else eq(f) for j,f in enumerate(cases,1)),ps,H_ROOT,'利用二次公式，若判別式為負，平方根以 i 表示')
    if key in ('ex7','pr8','basic4'):
        if key=='ex7': f=X**2+K*X+9*q*q;ans=f'(-\\infty,{-6*q}]∪[{6*q},\\infty)';cond='有兩實根';explain='判別式 k²−4常數項≥0'
        elif key=='pr8':f=X**2+3*q*X-K;ans='(-\\infty,'+lx(-R(9*q*q,4))+')';cond='有兩共軛虛根';explain=f'判別式 {3*q}²+4k<0'
        else:f=X**2-(K-q)*X+K**2;ans='['+lx(-q)+','+lx(R(q,3))+']';cond='有兩實根';explain=f'判別式 (k−{q})²−4k²≥0，解二次不等式'
        return finish('已知方程式 '+eq(f)+' '+cond+'，求實數 k 的範圍。',[interval_answer(ans)],H_RANGE,explain)
    if key in ('ex8','pr9','basic5'):
        if key=='ex8':
            f=2*X**2+4*q*X+5*q*q;s=-2*q;p=R(5*q*q,2);terms=[r'\alpha^2+\beta^2',r'\frac1\alpha+\frac1\beta',r'\alpha^3+\beta^3'];vs=[s*s-2*p,s/p,s**3-3*p*s]
        elif key=='pr9':
            f=X**2-4*q*X+7*q*q;s=4*q;p=7*q*q;terms=[r'\alpha^2+\beta^2',r'\frac\beta\alpha+\frac\alpha\beta',r'\alpha^3+\beta^3'];vs=[s*s-2*p,R(s*s-2*p,p),s**3-3*p*s]
        else:
            f=X**2+8*q*X+q*q;s=-8*q;p=q*q;terms=[r'\alpha^2+\beta^2',r'\frac{\beta^2}{\alpha}+\frac{\alpha^2}{\beta}'];vs=[s*s-2*p,R(s**3-3*p*s,p)]
        return finish('已知 '+math(r'\alpha,\beta')+' 為 '+eq(f)+' 的兩根，求：\n'+'\n'.join(f'({j}) '+math(v) for j,v in enumerate(terms,1)),parts(vs),H_VIETA,'使用根和 '+math('s='+lx(s))+'、根積 '+math('p='+lx(p))+'；平方和 s²−2p，立方和 s³−3ps')
    if key in ('ex9','pr10'):
        r=q if key=='ex9' else -q
        f=(X-r)*(X**2-(2*q*q if key=='ex9' else -3*q*q));v=sp.expand(f);a=v.subs(X,0);stem=poly(v-a)+'+a'
        # SymPy simplifies x polynomial coefficient signs without 0 term.
        other=[q*sp.sqrt(2),-q*sp.sqrt(2)] if key=='ex9' else [q*sp.sqrt(3)*I,-q*sp.sqrt(3)*I]
        return finish('已知 '+math(lx(r))+' 為實係數方程式 '+math(stem+'=0')+' 的一根。\n(1) 求 a。\n(2) 求所有根。',[part('a','(1) a',a),roots([r,*other],'roots','(2) 所有根')],H_ROOT,'代入已知根取得 a；以一次因式除原多項式，再解商的二次方程式')
    if key=='pr11':
        f=(X-q)*(X+q)**2*(X**2+q*X-3*q*q)
        other=[q*(-1+sp.sqrt(13))/2,q*(-1-sp.sqrt(13))/2]
        return finish('解方程式 '+math(sp.latex(f)+'=0')+'。',[roots([q,-q,*other])],H_ROOT,f'各因式分別等於零，重根 {-q} 只須填一次相異根')
    if key in ('ex10','pr12','basic7'):
        real=q if key in ('ex10','basic7') else 2*q
        imag=3*q if key in ('ex10','basic7') else q
        z=real+imag*I
        other=[3*q,-2*q] if key in ('ex10','basic7') else [q*(1+sp.sqrt(5))/2,q*(1-sp.sqrt(5))/2]
        f=sp.expand(((X-real)**2+imag**2)*(X-other[0])*(X-other[1]))
        f=sp.expand(sp.simplify(f))
        if key=='ex10':
            a=f.coeff(X,1);b=f.coeff(X,0);text='已知 '+math(lx(sp.conjugate(z)))+' 為實係數方程式 '+math(poly(f-a*X-b)+'+ax+b=0')+' 的一根。\n(1) 求 a、b。\n(2) 求所有根。';ps=pair(a,b,'(1) ')+[roots([z,sp.conjugate(z),*other],'roots','(2) 所有根')]
        else:
            text='已知 '+math(lx(z))+' 為方程式 '+eq(f)+' 的一根，求所有根。';ps=[roots([z,sp.conjugate(z),*other])]
        return finish(text,ps,H_ROOT,'由實係數知共軛也是根，先除以共軛根對應二次因式，再解剩下的二次式')
    if key in ('ex11','pr13','basic8'):
        r=(q if key!='pr13' else 2*q);im=q
        third=(-3*q if key=='ex11' else q if key=='pr13' else 6*q)
        f=sp.expand(((X-r)**2+im**2)*(X-third));a=r;b=im if key=='ex11' else -im;c=f.coeff(X,1);d=f.subs(X,0)
        if key=='ex11':
            text='已知 '+math(f'a-{q}i')+' 與 '+math(f'{r}+bi')+'（a、b 為實數且 b≠0）為實係數三次方程式 '+math(poly(f-c*X-d)+'+cx+d=0')+' 的兩根。\n(1) 求 a、b；(2) 求 c、d；(3) 求所有根。'
            ps=pair(a,b,'(1) ')+[part('c','(2) c',c),part('d','(2) d',d),roots([r+im*I,r-im*I,third],'roots','(3) 所有根')]
        elif key=='pr13':
            text='已知 '+math(f'a-{q}i')+' 與 '+math(f'{r}-bi')+'（a、b 為實數且 b≠0）為實係數三次方程式 '+math(poly(f-d)+'+k=0')+' 的兩根，求所有根。';ps=[roots([r+im*I,r-im*I,third])]
        else:
            text='已知 '+math(f'a+{q}i')+' 與 '+math(f'{r}+bi')+'（a、b 為實數且 b≠0）為實係數三次方程式 '+math(poly(f-c*X-d)+'+cx+d=0')+' 的兩根，求所有根。';ps=[roots([r+im*I,r-im*I,third])]
        return finish(text,ps,H_ROOT,'實係數三次式至多一對非實共軛根，因此題給兩虛根必互為共軛；根和由二次項係數決定第三根')
    if key in ('ex12','pr14','adv14'):
        z=q+q*I;w=2*q+2*q*I
        if key=='ex12':
            text='設 f(x)=0 為實係數三次方程式，選出所有正確敘述。\n(1) 一定有實根。(2) 一定有虛根。\n(3) '+math(f'xf(x)={3*q}')+' 一定有實根。(4) 若 '+math('f('+lx(z)+')=0')+'，則 '+math('f('+lx(w)+')\\ne 0')+'。';a=[1,4]
            explain='奇次必有實根，未必有虛根；取 f(x)=-x³ 可否定第(3)；兩組不同虛根對會迫使次數至少四'
        elif key=='pr14':
            text='設 f(x)=0 為實係數五次方程式，選出所有正確敘述。\n(1) 一定有實根。(2) 一定有虛根。(3) 一定沒有實根。(4) '+math(f'f(x)={4*q}')+' 一定有實根。';a=[1,4];explain='實係數奇次多項式必有實根，減常數後仍為奇次，卻可能所有根都實'
        else:
            z=q+q*I;w=3*q+2*q*I
            text='設 f(x) 為三次實係數多項式，'+math(lx(z))+' 為根，選出所有正確敘述。\n(1) '+math('f('+lx(sp.conjugate(z))+')=0')+'。(2) '+math('f('+lx(w)+')\\ne0')+'。\n(3) 圖形與 x 軸恰一交點。(4) 可被 '+math(poly((X-q)**2+q*q))+' 整除。';a=[1,2,3,4];explain='共軛根必成對，剩下恰一實根；相應二次因式除盡'
        return finish(text,[choice(a)],H_ROOT,explain)
    if key in ('ex13','pr15','basic9'):
        u=X-m
        if key=='ex13':f=u**3-8*u+1;iv=[(-3+m,-2+m),(m,1+m),(2+m,3+m)]
        elif key=='pr15':f=u**3+u**2-2*u-1;iv=[(-2+m,-1+m),(-1+m,m),(1+m,2+m)]
        else:f=-u**3+4*u+2;iv=[(-2+m,-1+m),(-1+m,m),(2+m,3+m)]
        return finish('試問方程式 '+eq(f)+' 在哪些連續整數間有實根？',[interval_answer('∪'.join(f'({a},{b})' for a,b in iv),'intervals','所有區間')],H_IVT,'代入連續整數，尋找函數值異號的區間；因已找到三個不同根，三次式沒有其餘根')
    if key in ('ex14','pr16'):
        if key=='ex14':
            fs=[1+m,2+m,3+m];f=sp.expand(sp.prod(X-r for r in fs));a=f.coeff(X,2);b=f.coeff(X,1);c=f.subs(X,0)
            points=[m,m+sp.sqrt(2),m+sp.sqrt(5),m+sp.sqrt(10)];signs=['<','>','<','>']
            text='已知實係數多項式 '+math('f(x)=x^3+ax^2+bx+c')+' 滿足 '+ '、'.join(math('f('+lx(i)+')'+sg+'0') for i,sg in zip(points,signs))+'，三根均為整數，求 a、b、c。';ps=[*pair(a,b),part('c','c',c)]
        else:
            fs=[-1-m,2-m,-3-m];f=sp.expand(sp.prod(X-r for r in fs));a=f.coeff(X,2);b=f.coeff(X,1);c=f.subs(X,0)
            # for m=2, known root 2-m=0 and product zero prevents determination; shift in opposite direction with m even >2 but zero still can occur. Avoid m=2.
            if m==2:
                h=21;fs=[-1-h,2-h,-3-h];f=sp.expand(sp.prod(X-r for r in fs));a=f.coeff(X,2);b=f.coeff(X,1);c=f.subs(X,0)
            else:h=m
            text='已知實係數多項式 '+math('f(x)=x^3+ax^2+bx'+('+' if c>0 else '')+str(c))+' 滿足 '+math('f('+str(fs[0])+')=0')+' 與 '+math('f('+lx(sp.sqrt(2)-h)+')f('+lx(sp.sqrt(5)-h)+')<0')+'，且三根均為整數，求 a、b。';ps=pair(a,b)
        return finish(text,ps,H_IVT,'先以勘根定理與整數限制找各根，再以根積關係及展開因式求係數')
    if key=='ex15':
        f=X**3-3*X**2-9*X+K+m;ans=f'({-5-m},{27-m})'
        return finish('已知 '+eq(f)+' 有三個相異實根，求實數 k 的範圍。',[interval_answer(ans)],H_RANGE,'導數為3(x−3)(x+1)，極大值必大於0、極小值必小於0')
    if key=='pr17':
        f=(X-q)**2*(X-4*q)
        return finish('求三次方程式 '+eq(f)+' 的相異實根個數。',parts([2]),H_ROOT,'因式分解後只有兩個不同的實根；其中一個是二重根')
    if key in ('ex16','pr18'):
        if key=='ex16':f=X**3+4*X-(8+m);digits=4
        else:f=X**3-(2+m);digits=3
        # Use integer bisection at specified decimal grid, independently verifiable sign bound.
        scale=10**digits;lo=0;hi=(25+m)*scale
        while hi-lo>1:
            mid=(lo+hi)//2
            if f.subs(X,R(mid,scale))<=0:lo=mid
            else:hi=mid
        val=f'{lo//scale}.{lo%scale:0{digits}d}'
        text='試用牛頓法求方程式 '+eq(f)+' 的正實根近似值，準確到小數點以下第'+('四' if digits==4 else '三')+'位（取至指定位數，不四捨五入）。'
        return finish(text,[part('root','近似值',val)],H_NEWTON,'牛頓法遞迴 x_new=x−f(x)/f′(x)，求近似值後以相鄰兩個指定小數值代入確認根的範圍')
    if key.startswith('tf'):
        n=int(key[2:])
        if n==1: text=math(f'i^{{{17+m}}}=i'); ok=(17+m)%4==1; explain='i 的冪每4項循環'
        elif n==2:text=math(r'\sqrt{'+str(-3*q)+'}\sqrt{'+str(-5*q)+'}='+('' if m%2==0 else '-')+r'\sqrt{'+str(15*q*q)+'}');ok=m%2==1;explain='兩負數平方根相乘會出現 i²=-1'
        elif n==3:
            f=X**2+2*q*X+2*q*q;text='若 '+math(r'\alpha,\beta')+' 為 '+eq(f)+' 的兩根，則 '+math(r'\alpha+\beta='+ (r'\alpha\beta' if m%2==0 else lx(-R(1,q))+r'\alpha\beta'))+'。';ok=m%2==1;explain='根和為 '+math(lx(-2*q))+'，根積為 '+math(lx(2*q*q))+'，代入比較'
        elif n==4:
            z=2*q+q*I;w=-2*q+q*I if m%2==0 else 2*q-q*I;text='若實係數多項式方程式有一根為 '+math(lx(z))+'，則必有另一根為 '+math(lx(w))+'。';ok=m%2==1;explain='非實根的共軛必是根；不能只變實部符號'
        else:text='若實係數多項式 '+math(f'f({q})f({q+1})<0')+'，則 '+math('f(x)=0')+' 在區間 '+math(f'({q},{q+1})')+' 內'+('恰有一' if m%2==0 else '至少有一')+'實根。';ok=m%2==1;explain='勘根定理保證至少一根，不保證唯一'
        return finish('下列敘述正確請選○，錯誤請選×。\n'+text,[tf(ok)],H_IVT if n==5 else H_ROOT if n in (3,4) else H_COMPLEX,explain)
    if key=='basic6':
        f=(X+3*q)*(X**2+q*q);opts=[q,-q,q*I,-q*I]
        return finish('下列哪些選項是 '+eq(f)+' 的根？\n'+'；'.join(f'({j}) '+math(lx(v)) for j,v in enumerate(opts,1)),[choice([3,4])],H_ROOT,'因式分解得一次因式及二次因式，逐一核對選項')
    if key=='basic10':
        cells=[2*q,-q,q,-3*q];table=r'\begin{array}{|c|c|c|c|c|}\hline x&'+ '&'.join(str(m+i) for i in range(4))+r'\\\hline f(x)&'+'&'.join(map(str,cells))+r'\\\hline\end{array}'
        text='設 f(x) 為四次實係數多項式，其部分值如下：\n'+math(table)+'\n有關 f(x)=0 四個根，選出正確敘述。\n(1) 四實根；(2) 三實根一虛根；(3) 兩實根兩虛根；(4) 一實根三虛根。'
        return finish(text,[choice([1],multi=False)],H_IVT,'表中有三個相鄰異號區間，至少三個相異實根；非實根必成對，第四根也一定是實根')
    if key=='basic11':
        f=-X**3-2*q*X+3*q;v=q+1;g=X**3-3*v*v*X+K
        return finish('(1) 求 '+eq(f)+' 的實根個數。\n(2) 已知 '+eq(g)+' 有虛根，求實數 k 的範圍。',[part('count','(1) 實根個數',1),interval_answer(f'(-\\infty,{-2*v**3})∪({2*v**3},\\infty)','range','(2) k 的範圍')],H_RANGE,'第一式嚴格遞減且為奇次，恰一實根；第二式以極大與極小值的符號判斷')
    if key=='adv12':
        a=12+3*q;b=6+3*q
        return finish('設 a、b 為實數，且 '+math(r'\frac{a-'+str(3*q)+r'i}{1+i}')+' 的共軛複數為 '+math('6+bi')+'，求 a、b。',pair(a,b),H_COMPLEX,'先乘分母共軛以化簡，再取共軛；比較實部與虛部')
    if key=='adv13':
        a=3*q;b=q;v=sp.expand((a+b*I)**2)
        return finish('已知實數 a、b 滿足 '+math('(a+bi)^2='+lx(v))+'，求 a 與 b。',[part('pairs','所有 (a,b) 數對',f'({a},{b}),({-a},{-b})','point_list')],H_COMPLEX,'比較實部及虛部，解 a²−b² 與 ab 的聯立式，兩數同號，填成對解')
    if key=='adv15':
        length=6*q;width=4*q;vol=8*q**3
        return finish(f'將長 {length} 公尺、寬 {width} 公尺的矩形紙板四角各截去同樣大小正方形，摺成無蓋長方體。若體積為 {vol} 立方公尺，求正方形邊長。',[roots([q,q*(2-sp.sqrt(2))],'length','所有可行邊長（公尺）')],H_ROOT,'令邊長為 x，列 x(長−2x)(寬−2x)=體積；解後只保留 0<x<寬/2')
    raise KeyError(key)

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
    if any(p['checker'] in ('number_list','complex_root_list','point_list') for p in parts):q['answer_instruction']='請填入所有相異答案，以逗號分隔；若有成對數對，請保留括號。'
    if any(p['checker']=='interval' for p in parts):q['answer_instruction']='可用區間或不等式表示；多個區間以聯集符號 ∪ 分開。'
    if key in CONCEPT_KEYS:q['answer_instruction']='正確請選○，錯誤請選×。'
    for p in parts:
        if p.get('choices'):p['input_type']='select'
    if figures:
        q['image_url']=figures[0].get('url') or figures[0].get('path')
        q['visual_spec']=dict(kind='image',usage='practice_scratchpad_background',placement='stem_with_handwriting',handwriting_allowed=True,count=len(figures),option_figure=False,background_separate_from_ink=True)
    else:q['visual_spec']=dict(kind='handwriting',handwriting_allowed=True,placement='handwriting')
    return q
