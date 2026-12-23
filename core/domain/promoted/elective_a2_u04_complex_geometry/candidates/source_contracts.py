from __future__ import annotations
import sympy as sp
from .checkers import SOURCE_CHECKER
I=sp.I;R=sp.Rational
ORDERED_KEYS=[k for j in range(1,8) for k in (f'ex{j}',f'pr{j}')]+['pr8','ex8','pr9','ex9','pr10','ex10','pr11','ex11','pr12','ex12','pr13','ex13','pr14','ex14','pr15']+[f'tf{i}' for i in range(1,6)]+[f'basic{i}' for i in range(1,11)]+[f'adv{i}' for i in range(11,15)]
KEYS=dict(enumerate(ORDERED_KEYS,1));LAST_LEARNING_ORDER=29
FIXED_FIGURE_KEYS={'pr1','pr8','ex8','pr9','ex9','ex10','pr11','basic1','basic6','adv12','adv13','adv14'}
FIXED_KEYS={'ex1','pr1','pr8','pr9','ex9','pr10','ex13','basic6','adv12'}
PROOF_KEYS={'ex1'};UNGRADED_KEYS=PROOF_KEYS;DRAWING_KEYS={'ex1','ex13','ex14'}
CONCEPT_KEYS={f'tf{i}' for i in range(1,6)}
CONTRACT_VERSION='elective_a2_u04_source_contract_2026_12_23'
def lx(v):return sp.latex(sp.simplify(v))
def M(v):return r'\('+str(v)+r'\)'
def C(r,t):return sp.simplify(r*(sp.cos(sp.pi*R(t,180))+I*sp.sin(sp.pi*R(t,180))))
def cis(t,r=1):return ('' if r==1 else lx(r))+r'(\cos '+str(t)+r'^\circ+i\sin '+str(t)+r'^\circ)'
def P(key,label,answer,checker='number',**extra):
    if not isinstance(answer,str):answer=lx(answer)
    return dict(key=key,label=label,answer=answer,checker=checker,scored=True,handwriting=checker not in ('choice','multi_choice','true_false'),input_mode='choice' if checker in ('choice','multi_choice','true_false') else 'text',**extra)
def parts(vals,labels=None):return [P('p'+str(j),labels[j-1] if labels else (f'({j})' if len(vals)>1 else '答案'),v) for j,v in enumerate(vals,1)]
def polar(vals):
    out=[]
    for j,(r,t) in enumerate(vals,1):
        lab=f'({j}) ' if len(vals)>1 else ''
        out+=[P(f'p{j}r',lab+'模長 r',r),P(f'p{j}theta',lab+'主輻角 θ',str(t%360),'polar_angle')]
    return out
def roots(r,angles,j=1):
    return [P(f'p{j}r',f'({j}) 共同模長',r),P(f'p{j}angles',f'({j}) 所有主輻角',','.join(str(R(t)%360) for t in angles),'polar_angle_list')]
def pt(k,l,z):return P(k,l,'('+lx(sp.re(z))+','+lx(sp.im(z))+')','point_list')
def rset(v):return P('roots','所有答案',','.join(lx(x) for x in v),'complex_root_list')
def choice(k,l,a,opts=('A','B','C','D','E'),multi=False):
    return P(k,l,','.join(map(str,a)) if multi else str(a),'multi_choice' if multi else 'choice',choices=[{'value':str(j),'label':f'({j})' if str(j).isdigit() else str(j)} for j in opts])
def tf(ok):return P('choice','判斷','○' if ok else '×','true_false',choices=[{'value':'○','label':'○ 正確'},{'value':'×','label':'× 錯誤'}])
H_MOD=['先找複數實部與虛部所對應的坐標。','模長為到原點距離，兩點距離為差的模長。','核對距離或軌跡的意義。']
H_POL=['先計算模長，必須是正數。','依實部虛部的符號判斷象限。','寫成極式，將輻角化為主輻角。']
H_OP=['先把每個複數表為標準極式。','相乘時模長相乘、輻角相加；相除時模長相除、輻角相減。','最後化簡角度及實部虛部。']
H_GEO=['把點對應到複數，辨認伸縮與旋轉。','乘以 r(cosθ+i sinθ) 表示伸縮 r 倍後旋轉 θ。','依圖中方向及位置核對複數或坐標。']
H_POWER=['先把非零複數表為極式。','棣美弗定理：模長取 n 次方，輻角乘 n。','將角化為同界角，求實部、虛部。']
H_ROOT=['設 z=r(cosθ+i sinθ)。','r^n=|a|，nθ=arg(a)+360°k。','取 k=0 到 n−1，列齊相異主輻角。']
def out(t,p,h,s):return t,p,h,s+'。'
def draw(key,seed):
    m=int(seed)%20;q=m+1
    if key=='ex1':return out('在複數平面標出各點。',[],H_MOD,'依實部作橫坐標，虛部作縱坐標，自行比對')
    if key=='pr1':return out('依圖求各點的複數。',parts([-5+2*I,-2-5*I,I,-2],['A','B','C','D']),H_MOD,'依圖讀橫、縱坐標')
    if key=='ex2':
        a=(3-2*I)*q;b=-3*I*q;d=abs(a-b)
        return out('設 '+M('z_1='+lx(a)+',z_2='+lx(b))+'。\n(1) 求 |z₁|、|z₂|、|z₁−z₂|。\n(2) 求兩點距離。',parts([abs(a),abs(b),d,d],['(1) |z₁|','(1) |z₂|','(1) |z₁−z₂|','(2) 距離']),H_MOD,'由模長公式及差的模長計算')
    if key=='pr2':
        a=(3+4*I)*q
        return out('設 '+M('z='+lx(a))+'，求 \\(|z|\\)、共軛複數 \\(\\bar z\\) 的模長、\\(|z-\\bar z|\\)。',parts([abs(a),abs(sp.conjugate(a)),abs(a-sp.conjugate(a))]),H_MOD,'共軛反轉虛部，模長不變')
    if key in ('ex3','pr3'):
        t=M(f'|z-{q}i|=|z+{q}|') if key=='ex3' else M(f'|z-{q}-{q}i|={2*q}')
        return out('所有滿足 '+t+' 的複數形成什麼圖形？',[choice('choice','圖形','直線' if key=='ex3' else '圓',('點','直線','圓','拋物線'))],H_MOD,'兩點等距為中垂線；到固定點距離固定為圓')
    if key in ('ex4','pr4','basic3'):
        vals={'ex4':[(2*q,120),(sp.sqrt(2)*q,225),(q,90)],'pr4':[(2*q,210),(2*q*sp.sqrt(2),315),(4*q,0)],'basic3':[(5*q*sp.sqrt(2),45),(6*q,240)]}[key]
        return out('將下列各複數表為極式（取主輻角）：\n'+'；'.join(M(lx(C(r,t))) for r,t in vals),polar(vals),H_POL,'依象限與模長確定極式')
    if key in ('ex5','pr5','basic4'):
        if key=='ex5':a=80+m;b=50+m;vals=[(2,90-a),(3,-b)];st=[f'2(\\sin {a}^\\circ+i\\cos {a}^\\circ)',f'3(\\cos {b}^\\circ-i\\sin {b}^\\circ)']
        elif key=='pr5':a=110+m;b=200+m;vals=[(2,90-a),(3,-b)];st=[f'2(\\sin {a}^\\circ+i\\cos {a}^\\circ)',f'3(\\cos {b}^\\circ-i\\sin {b}^\\circ)']
        else:a=20+m;vals=[(1,90+a),(3,270-a)];st=[f'\\sin {180+a}^\\circ-i\\cos {180-a}^\\circ',f'-3(\\sin {a}^\\circ+i\\cos {a}^\\circ)']
        return out('將各複數表為極式（主輻角）：\n'+'；'.join(M(t) for t in st),polar(vals),H_POL,'用互餘角、共軛與負倍數旋轉180°')
    if key in ('ex6','pr6','ex7','pr7','basic5'):
        if key=='ex6':t=M(r'\frac{'+cis(80,4*q)+r'\times'+cis(50,3)+'}{'+cis(35,6)+cis(5)+'}');v=[2*q*I]
        elif key=='pr6':t=M(r'\frac{'+cis(55,3*q)+r'\times'+cis(25,6)+'}{'+cis(20,9)+'}');v=[C(2*q,60)]
        elif key=='ex7':t=M('z_1='+cis(10,6*q)+r',z_2=2(\sin70^\circ+i\cos70^\circ)')+'，求 z₁z₂';v=[C(12*q,30)]
        elif key=='pr7':t=M(r'\frac{'+str(15*q)+r'(\sin50^\circ+i\cos50^\circ)}{5(\cos50^\circ-i\sin50^\circ)}');v=[3*q*I]
        else:t='(1) '+M(r'\frac{'+cis(10)+r'\times'+cis(55,6*q)+'}{'+cis(15,3)+cis(5)+'}')+'。\n(2) '+M(r'\frac{'+cis(57,q)+cis(23)+r'}{\sin70^\circ+i\cos70^\circ}');v=[C(2*q,45),C(q,60)]
        return out('求 '+t+' 的值。',parts(v),H_OP,'模長依乘除，輻角依加減')
    if key=='pr8':return out('如圖求各複數對應點。',[choice('p1','(1)','B'),choice('p2','(2)','D')],H_GEO,'先伸縮2倍，再分別轉正負40°')
    if key=='ex8':
        a=(2-3*I)*q;c=a*3*I;b=a+c
        return out('矩形OABC如圖，O=(0,0)，A='+M('('+lx(sp.re(a))+','+lx(sp.im(a))+')')+'，OA:OC=1:3，B、C均在第一象限。\n(1) 求C；(2) 求B。',[pt('c','(1) C坐標',c),pt('b','(2) B坐標',b)],H_GEO,'OA旋轉90°乘3得OC，OB=OA+OC')
    if key=='pr9':return out('如圖，求B。',[pt('b','B坐標',sp.sqrt(3)+7*I)],H_GEO,'OA逆時針旋轉60°後取一半')
    if key=='ex9':return out('求兩個正方形複數向量商。',parts([-1,1+I]),H_GEO,'AB、CD反向；AC較AB長√2且逆時針45°')
    if key=='pr10':return out('求交錯和及對角線商。',parts([0,-I]),H_GEO,'對角線中點相同，BD是AC旋轉90°')
    if key=='ex10':
        e=(2+8*sp.sqrt(3)*I)*q;l1=e*R(6,7);l4=sp.expand(e*C(1,60));l5=sp.expand(e*C(1,-60));opts=[7*q,7*q*sp.sqrt(3),14*q,14*q*sp.sqrt(2),14*q*sp.sqrt(3)]
        t='如圖，S在原點，E坐標 '+M('('+lx(sp.re(e))+','+lx(sp.im(e))+')')+'。\n(1) 選出行星軌道半徑：'+'；'.join(f'({j}) '+M(lx(v)) for j,v in enumerate(opts,1))+'。\n(2) L1在SE上且L1E='+str(2*q)+'，求L1。\n(3) ESL4、ESL5為正三角形，求L4與L5。'
        return out(t,[choice('choice','(1) 半徑','3',(1,2,3,4,5)),pt('l1','(2) L1',l1),pt('l4','(3) L4',l4),pt('l5','(3) L5',l5)],H_GEO,'模長為半徑；L1按比例縮放，L4與L5旋轉±60°')
    if key=='pr11':
        a=(4*sp.sqrt(3)+10*I)*q
        return out('正六邊形如圖，中心原點，一頂點 '+M('z='+lx(a))+'，求相鄰兩點的複數。',[rset([sp.expand(a*C(1,60)),sp.expand(a*C(1,-60))])],H_GEO,'相鄰兩點分別旋轉正負60°')
    if key in ('ex11','pr12','ex12','pr13','basic8'):
        if key=='ex11':
            v=(1-sp.sqrt(3)*I)*(1+m//5);n=5+m%5;t=M('('+lx(v)+')^{'+str(n)+'}');ans=[sp.expand(v**n)]
        elif key=='pr12':
            n=10+10*m;v=2-2*I;k=8 if m%4==0 else 2*(m%4);t='(1) '+M(cis(18)+'^{'+str(n)+'}')+'。\n(2) '+M('('+lx(v)+')^{'+str(k)+'}');ans=[C(1,18*n),sp.expand(v**k)]
        elif key=='ex12':
            v=(-1+I)*(1+m//5);n=-(4+m%5);t=M('('+lx(v)+')^{'+str(n)+'}');ans=[sp.simplify(sp.expand_complex(v**n))]
        elif key=='pr13':
            v=(sp.sqrt(3)+I)*(1+m//5);n=-(9+m%5);t=M('('+lx(v)+')^{'+str(n)+'}');ans=[sp.simplify(sp.expand_complex(v**n))]
        else:
            # Preserve three distinct integer-power tasks and the original
            # seed 0; vary exponents instead of multiplying the radius by 20.
            n=10-m%5;k=6+2*(m//5);v=-1+sp.sqrt(3)*I
            t='(1) '+M('('+lx(v)+')^{'+str(n)+'}')+'。\n(2) '+M(r'\frac{'+cis(4)+'^{10}'+cis(5)+'^8}{'+cis(2)+'^{10}}')+'。\n(3) '+M('('+lx(1+sp.sqrt(3)*I)+')^{-'+str(k)+'}+('+lx(1-sp.sqrt(3)*I)+')^{-'+str(k)+'}')
            ans=[C(2**n,120*n),C(1,60),sp.simplify(2*R(1,2**k)*sp.cos(k*sp.pi/3))]
        return out('求各式的值：\n'+t,parts(ans),H_POWER,'使用模長與輻角的整數次方公式')
    if key=='ex13':return out('求1的五次方根並作圖。',roots(1,[0,72,144,216,288]),H_ROOT,'五根位於單位圓等間隔72°')
    if key=='pr14':
        n=6 if m==0 else 3+(m-1)%7;k=6 if m==0 else 3+(m-1)//7
        terms='+'.join(['z^{'+str(j)+'}' if j>1 else ('z' if j==1 else '1') for j in range(k-1,-1,-1)])
        return out('解方程式：(1) '+M(f'z^{n}=1')+'。\n(2) '+M(terms+'=0')+'。',roots(1,[R(360*j,n) for j in range(n)],1)+roots(1,[R(360*j,k) for j in range(1,k)],2),H_ROOT,'第二式乘(z−1)得單位根方程，再排除1')
    if key in ('ex14','pr15','basic10'):
        if key=='ex14':n=4;r=2+m//5;angle=120+30*(m%5);a=C(r**n,angle);t='求 '+M(lx(a))+' 四次方根並作圖。'
        elif key=='pr15':n=3;r=2+m//5;angle=120+30*(m%5);a=C(r**n,angle);t='求 '+M(lx(a))+' 三次方根及三角形面積。'
        else:n=3;r=1+m//5;angle=90+30*(m%5);a=C(r**n,angle);t='求 '+M(lx(a))+' 三次方根及三角形面積。'
        pp=roots(r,[R(angle+360*j,n) for j in range(n)])
        for p in pp:p['label']=p['label'].removeprefix('(1) ')
        if key!='ex14':pp.append(P('area','面積',3*sp.sqrt(3)*r*r/4))
        return out(t,pp,H_ROOT,'根的半徑為模長的n次方根，輻角除以n並依360°/n等分；面積用等邊三角形公式')
    if key.startswith('tf'):
        j=int(key[2:]);ok=m%2==0
        if j==1:t=M('|'+lx((3+4*I)*q)+'|=|'+lx(-I*(5*q+(0 if ok else 1)))+'|')
        elif j==2:t='若 '+M(f'z_1={3*q}i,|z_2|=5')+'，則 '+M('|z_1z_2|='+str(15*q+(0 if ok else 1)))+'。'
        elif j==3:t='若 z₁、z₂ 主輻角為 '+M(f'{70+m}^\\circ,{110-m+(0 if ok else 10)}^\\circ')+'，則乘積為實數。'
        elif j==4:
            a=4+m;n=5 if ok else 4;t=M(f'(\\sin {a}^\\circ+i\\cos {a}^\\circ)^{n}=\\sin {a*n}^\\circ+i\\cos {a*n}^\\circ')
        else:t=f'1的{9+m}次方根恰是正{9+m+(0 if ok else 1)}邊形頂點。'
        return out('判斷正誤：'+t,[tf(ok)],H_POWER if j==4 else H_ROOT if j==5 else H_OP if j in (2,3) else H_MOD,'依模長及角度性質、棣美弗或單位根公式核對')
    if key=='basic1':return out('如圖，矩形中心原點，A對應 '+M(lx((12+5*I)*q))+'。\n(1) 求B、C的複數；(2) 求OA長。',parts([(-12+5*I)*q,(-12-5*I)*q,13*q],['(1) B','(1) C','(2) OA']),H_MOD,'利用對稱性及模長')
    if key=='basic2':
        a=2*q;return out('已知 '+M(r'\frac{z-'+str(a)+'}{z+'+str(a)+'}=i')+'，求|z|。',parts([a]),H_MOD,'交叉相乘解z，再求模長')
    if key=='basic6':return out('如圖正方形OABC，求B、C。',[pt('b','B坐標',1+3*I),pt('c','C坐標',-1+2*I)],H_GEO,'OA逆時針90°得OC，兩向量相加得OB')
    if key=='basic7':
        t=f'設 O(0),M(z), A(z−{2*q}), B(z+{2*q})，M不在實軸上；|z|={2*q}，圓C圓心M、半徑{2*q}。\n(1) 圓C是否通過A、B？\n(2) 求∠AOB。'
        return out(t,[choice('yes','(1) 是否通過','是',('是','否')),P('theta','(2) 角度','90','polar_angle')],H_GEO,'MA、MB 都等於圓半徑，所以 A、B 均在圓上且 AB 是直徑；|z| 等於半徑，所以 O 在圓上。直徑所對圓周角為 90°')
    if key=='basic9':
        n=20+m;correct=[1,2]+([4] if n%4==0 else [])
        t='A₀至A₇為1的八次方根，兔子依序循環跳。\n(1) 起點1；(2) 均在單位圓；(3) 永不落y軸；(4) 跳'+str(n)+'次在x軸。選出所有正確敘述。'
        return out(t,[choice('choice','正確選項',correct,(1,2,3,4),True)],H_ROOT,'跳躍次數除8取餘數；索引0、4在x軸')
    if key=='adv11':
        a=4*q;b=q;r=3 if m%2==0 else 2
        t='所有滿足 '+M('|z-'+str(a)+'|:|z+'+str(b)+'|='+str(r)+':2')+' 的複數形成？(1)點 (2)直線 (3)圓 (4)拋物線。'
        return out(t,[choice('choice','圖形','3' if r!=2 else '2',(1,2,3,4))],H_MOD,'平方距離比例；比值不為1是圓，比值1是中垂線')
    if key=='adv12':return out('如圖配對四個複數（z已配A）。',[choice('conj','(1) 共軛z','D'),choice('recip','(2) 1/z','E'),choice('square','(3) z²','B'),choice('rotate','(4) iz','C')],H_GEO,'依對稱、模長變化及旋轉找點')
    if key=='adv13':
        t='如圖OAPB為平行四邊形，OA='+str(q)+'、OB='+str(2*q)+'、∠AOB=60°。\n(1) P=z₁+z₂。(2) '+M('|z_1-z_2|='+lx(q*sp.sqrt(3)))+'。(3) '+M('|z_1z_2|='+str(2*q*q))+'。(4) z₁/z₂主輻角為60°。選出所有正確敘述。'
        return out(t,[choice('choice','正確選項',[1,2,3],(1,2,3,4),True)],H_GEO,'平行四邊形、餘弦定理、模長乘積及實際角度方向')
    if key=='adv14':
        z=(7-I)*q;a=sp.expand(-I*z-2*I)
        t='如圖捕夢網正十二邊形，紅珠 '+M(lx(z))+'，羽毛長2。\n(1) 求紅羽末端A複數；(2) 求紅珠到A的距離。'
        return out(t,parts([a,abs(z-a)],['(1) A複數','(2) 距離']),H_GEO,'由紅珠順時針三格90°至羽起點，再垂直下移2')
    raise KeyError(key)

def build(source,seed=0):
    order=int(source['source_order']);key=KEYS[order]; seed=int(seed or 0)
    text,parts,hints,sol=draw(key,seed)
    fixed=key in FIXED_KEYS
    original=seed==0 or fixed
    if original:
        text=source['problem_text']
        if key=='ex9':text=text.replace(r',\\)\(D',r',D')
        if key=='pr2':text=text.replace('共軛z','共軛複數 z')
        sol=source.get('detailed_solution') or sol
    ungraded=key in PROOF_KEYS
    answer={p['key']:p['answer'] for p in parts} or {'reference':'自學'}
    contract=dict(answer_type='multi_part',checker_key=SOURCE_CHECKER,parts=parts,presentation_mode='multi_part')
    figures=list(source.get('figures') or []) if key in FIXED_FIGURE_KEYS else []
    q=dict(question_text=text,question=text,correct_answer=answer,answer=answer,answer_contract=contract,answer_type='multi_part',checker=SOURCE_CHECKER,checker_key=SOURCE_CHECKER,presentation_mode='multi_part',hints=hints,tutor_hints=hints,handwriting_hints=hints,part_hints=hints,handwriting_allowed=True,auto_graded=not ungraded,graded=not ungraded,records_skill_mastery=order<=LAST_LEARNING_ORDER and not ungraded,chapter_assessment=order>LAST_LEARNING_ORDER,assessment_total_score=False if order>LAST_LEARNING_ORDER else None,question_layout='general_high_multipart',variation_available=not fixed,generator_mode='original_fallback' if fixed else 'generated',original_retention_reason='教材原圖、作圖或固定幾何關係依賴，保留原題。' if fixed else None,explanation=sol,detailed_solution=sol,reference_solution=sol,source_id=source.get('id'),textbook_example_id=source.get('id'),source_order=order,builder_key=key,skill_id=source.get('skill_id'),seed=seed,variant=not original,fixed_source=fixed,fixed_original=fixed,drawing_question=False,source_contract_version=CONTRACT_VERSION,handwriting={'enabled':True,'fields':[p['key'] for p in parts if p.get('handwriting')]},figures=figures,image_assets=figures)
    if any(p['checker'] in ('number_list','complex_root_list','point_list') for p in parts):q['answer_instruction']='請填入所有相異答案，以逗號分隔；若有成對數對，請保留括號。'
    if any(p['checker']=='interval' for p in parts):q['answer_instruction']='可用區間或不等式表示；多個區間以聯集符號 ∪ 分開。'
    if any(p['checker'] in ('polar_angle','polar_angle_list') for p in parts):q['answer_instruction']='極式分開填模長 r 與主輻角 θ；可用角度數字（例120）或含π的弧度（例2π/3）。多個角度以逗號分隔。'
    if key in CONCEPT_KEYS:q['answer_instruction']='正確請選○，錯誤請選×。'
    for p in parts:
        if p.get('choices'):p['input_type']='select'
    if key in DRAWING_KEYS:
        q['drawing_question']=True;q['drawing_graded']=False
        q['answer_instruction']=(q.get('answer_instruction','')+' 作圖不自動評分，請自行比對參考解。').strip()
    if figures:
        q['image_url']=figures[0].get('url') or figures[0].get('path')
        q['visual_spec']=dict(kind='image',usage='practice_scratchpad_background',placement='stem_with_handwriting',handwriting_allowed=True,count=len(figures),option_figure=False,background_separate_from_ink=True)
    else:q['visual_spec']=dict(kind='handwriting',handwriting_allowed=True,placement='handwriting')
    return q
