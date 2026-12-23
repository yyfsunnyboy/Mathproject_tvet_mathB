from __future__ import annotations
import sympy as sp
from .checkers import SOURCE_CHECKER
X,Y,T=sp.symbols("x y t");R=sp.Rational
ORDERED_KEYS=[k for j in range(1,12) for k in (f'ex{j}',f'pr{j}')]+[f'tf{i}' for i in range(1,4)]+[f'basic{i}' for i in range(1,10)]+[f'adv{i}' for i in range(10,13)]
KEYS=dict(enumerate(ORDERED_KEYS,1));LAST_LEARNING_ORDER=22
FIXED_FIGURE_KEYS={'ex2','ex3','pr1','pr2','pr3','basic1','basic2','adv10'}
FIXED_KEYS={'ex2','pr1','pr2','basic1','basic2'}
PROOF_KEYS=set();UNGRADED_KEYS=PROOF_KEYS;DRAWING_KEYS=set()
CONCEPT_KEYS={'tf1','tf2','tf3'}
CONTRACT_VERSION='elective_a2_u06_source_contract_2026_12_23'
def lx(v):return sp.latex(sp.simplify(v))
def M(v):return r'\('+str(v)+r'\)'
def pt(x,y):return '('+lx(x)+','+lx(y)+')'
def P(k,l,v,checker='number',**extra):
    return dict(key=k,label=l,answer=v if isinstance(v,str) else lx(v),checker=checker,scored=True,handwriting=checker not in ('choice','multi_choice','true_false'),input_mode='choice' if checker in ('choice','multi_choice','true_false') else 'text',**extra)
def ch(k,l,v,opts,multi=False):
    return P(k,l,','.join(map(str,v)) if multi else str(v),'multi_choice' if multi else 'choice',choices=[{'value':str(j),'label':f'({j})' if str(j).isdigit() else str(j)} for j in opts])
def tf(v):return P('choice','判斷','○' if v else '×','true_false',choices=[{'value':'○','label':'○ 正確'},{'value':'×','label':'× 錯誤'}])
def eq(h,k,A,B):return lx((X-h)**2/A)+'+'+lx((Y-k)**2/B)+'=1'
def expr(h,k,A,B):return (X-h)**2/A+(Y-k)**2/B-1
def rel(k,l,v):return P(k,l,v,'relation')
def attrs(h,k,A,B,center=False):
    cs=sp.sqrt(abs(A-B));a=sp.sqrt(A);b=sp.sqrt(B)
    verts=[pt(h+a,k),pt(h-a,k),pt(h,k+b),pt(h,k-b)]
    foci=[pt(h+cs,k),pt(h-cs,k)] if A>B else [pt(h,k+cs),pt(h,k-cs)]
    return ([P('center','中心',pt(h,k),'point_list')] if center else [])+[P('vertices','四頂點',','.join(verts),'point_list'),P('foci','兩焦點',','.join(foci),'point_list')]
def param(h,k,A,B,j=1,multi=False):
    label=f'({j}) ' if multi else ''
    return [P(f'p{j}x',label+'x =',lx((h+sp.sqrt(A)*sp.cos(T)).subs(T,sp.Symbol('theta'))),'param_expression'),P(f'p{j}y',label+'y =',lx((k+sp.sqrt(B)*sp.sin(T)).subs(T,sp.Symbol('theta'))),'param_expression')]
H_DEF=['先找兩個焦點及已知點。','橢圓上點到兩焦點距離和等於2a。','由距離和及a²=b²+c²核對各長度。']
H_EQ=['先找中心與長軸方向。','半長軸a、半短軸b、半焦距c滿足a²=b²+c²。','將中心及兩軸平方代入橢圓標準式。']
H_INV=['配方整理成橢圓標準式，右側化為1。','分母較大的是長軸平方。','用分母平方根求四個頂點，用a²−b²求焦點。']
H_PAR=['將橢圓式移項至標準式右側為1。','x與y方向半軸各取分母平方根。','採用同一θ，x=h+A cosθ、y=k+B sinθ。']
H_EXT=['先以橢圓參數式表示P座標。','將距離或面積化成θ的式子。','利用三角函數值域或配方法求極值。']
H_SCALE=['設伸縮前點P=(s,t)，伸縮後(x,y)。','寫出逆向關係 s=x/p、t=y/q。','將逆向座標代入原橢圓式。']
H_ROT=['先辨認旋轉角與原本長軸。','用反向旋轉矩陣將新座標表示成舊座標。','代入原方程式並展開，留意xy項的正負。']
def out(t,p,h,s):return t,p,h,s+'。'
def draw(key,seed):
    m=int(seed)%20;q=m+1
    if key=='ex1':
        return out('已知焦點 '+M(pt(4*q,0)+','+pt(-4*q,0))+'，橢圓通過 '+M(pt(5*q,0))+'。A'+M(pt(-3*q,3*q))+'、B'+M(pt(2*q,2*q))+'、C'+M(pt(0,3*q))+' 哪點在橢圓上？',[ch('choice','答案','C','ABC')],H_DEF,'比較到兩焦點的距離和')
    if key=='pr1':return out('依圖選出在橢圓上的點。',[ch('choice','答案','B','ABC')],H_DEF,'P與B兩焦距之和相同')
    if key in ('ex2','pr2'):return out('依方格圖求兩焦點距離。',[P('distance','焦點距離',8 if key=='ex2' else 4*sp.sqrt(3))],H_DEF,'先讀長、短軸長，再以a²=b²+c²計算')
    if key in ('ex3','pr3'):
        near,far=(35*q,45*q) if key=='ex3' else (30*q,50*q);S=near+far;D=far-near;dist=R(S*S-D*D,2*S-D)
        t=f'如圖，太陽為橢圓焦點，小行星近日距{near}、遠日距{far}天文單位。\n(1) 求長軸長與焦點間距。'
        if key=='ex3':t+='\n(2) 若到太陽距離為x，以x表示另一焦點距離。\n(3)';ps=[P('major','(1) 長軸長',S),P('focus','(1) 焦點距離',D),P('other','(2) 另一焦點距離',str(S)+'-x','expression'),P('distance','(3) 距離',dist)]
        else:t+='\n(2)';ps=[P('major','(1) 長軸長',S),P('focus','(1) 焦點距離',D),P('distance','(2) 距離',dist)]
        return out(t+'如圖小行星、太陽及遠日點夾角60°，求至太陽距離。',ps,H_DEF,'近＋遠=2a，遠−近=2c，再使用餘弦定理')
    if key in ('ex4','pr4','ex6','pr6','basic3','basic5','adv10','adv11'):
        if key=='ex4':
            t='(1) 焦點 '+M(pt(4*q,0)+','+pt(-4*q,0))+f'，長軸長{10*q}。\n(2) 焦點 '+M(pt(0,3*q)+','+pt(0,-3*q))+f'，短軸長{8*q}。';vals=[(0,0,25*q*q,9*q*q),(0,0,16*q*q,25*q*q)]
        elif key=='pr4':
            t='(1) 中心原點，頂點 '+M(pt(0,4*q))+'，焦點 '+M(pt(3*q,0))+'。\n(2) 四頂點 '+M(','.join([pt(2*q,0),pt(-2*q,0),pt(0,3*q),pt(0,-3*q)]))+'。';vals=[(0,0,25*q*q,16*q*q),(0,0,4*q*q,9*q*q)]
        elif key=='ex6':
            t='焦點 '+M(pt(3*q,q)+','+pt(-q,q))+'，長軸長 '+M(lx(2*q*sp.sqrt(5)))+'。';vals=[(q,q,5*q*q,q*q)]
        elif key=='pr6':
            t='兩頂點 '+M(pt(2*q,3*q)+','+pt(2*q,-7*q))+'，一焦點 '+M(pt(2*q,-6*q))+'。';vals=[(2*q,-2*q,9*q*q,25*q*q)]
        elif key=='basic3':
            t='中心原點，焦點在y軸，兩頂點 '+M(pt(3*q,0)+','+pt(0,-5*q))+'。';vals=[(0,0,9*q*q,25*q*q)]
        elif key=='basic5':
            t='一焦點 '+M(pt(6*q,6*q))+'，短軸在 '+M('y='+str(3*q))+f'，短軸長{8*q}。';vals=[(6*q,3*q,16*q*q,25*q*q)]
        elif key=='adv10':
            t='如圖，兩焦點 '+M(pt(0,0)+','+pt(4*q,0))+'，P在橢圓上且△POF為正三角形。';vals=[(2*q,0,16*q*q,12*q*q)]
        else:
            t='與橢圓 '+M(eq(0,0,24*q*q,8*q*q))+f' 有相同焦點、短軸長{6*q}。';vals=[(0,0,25*q*q,9*q*q)]
        return out('求符合下列條件的橢圓方程式。\n'+t,[rel(f'p{i}',f'({i}) 方程式' if len(vals)>1 else '方程式',eq(*v)) for i,v in enumerate(vals,1)],H_EQ,'由中心、軸長和焦距關係求標準式')
    if key in ('ex5','pr5','ex7','pr7','basic4','basic6'):
        h,k,A,B={'ex5':(0,0,25*q*q,16*q*q),'pr5':(0,0,9*q*q,25*q*q),'ex7':(-2*q,-q,q*q,4*q*q),'pr7':(2*q,q,9*q*q,4*q*q),'basic4':(0,0,9*q*q,4*q*q),'basic6':(2*q,-5*q,4*q*q,16*q*q)}[key]
        curve=eq(h,k,A,B) if key in ('ex5','pr5') else lx(sp.expand(expr(h,k,A,B)*sp.ilcm(A,B)))+'=0'
        return out('求橢圓 '+M(curve)+' 的'+('中心、' if key=='basic6' else '')+'四頂點與兩焦點坐標。',attrs(h,k,A,B,key=='basic6'),H_INV,'標準式分母平方根決定兩軸，焦距由平方差求得')
    if key in ('ex8','pr8','basic8'):
        vals={'ex8':[(0,0,4*q*q,4*q*q),(0,0,16*q*q,9*q*q),(q,-3*q,2*q*q,4*q*q)],'pr8':[(-q,2*q,5*q*q,9*q*q)],'basic8':[(0,2*q,4*q*q,3*q*q)]}[key]
        ts=[];ps=[]
        for j,(h,k,A,B) in enumerate(vals,1):
            ts.append((f'({j}) ' if len(vals)>1 else '')+M(eq(h,k,A,B))+'。');ps+=param(h,k,A,B,j,len(vals)>1)
        return out('求下列圓或橢圓的參數式（採cos/sin型，0≤θ<2π）。\n'+'\n'.join(ts),ps,H_PAR,'分母開根號為半軸，以同一θ表示坐標：'+'；'.join(M(p['label'].split('=')[0].strip()+'='+p['answer']) for p in ps))
    if key=='ex9':return out('P在橢圓 '+M(eq(0,0,3*q*q,q*q))+' 上，求P到直線 '+M('x+y='+str(4*q))+' 的距離最大、最小值。',[P('max','最大值',3*q*sp.sqrt(2)),P('min','最小值',q*sp.sqrt(2))],H_EXT,'用參數式及正弦疊合求距離範圍')
    if key=='pr9':return out('P在橢圓 '+M(eq(0,0,q*q,4*q*q))+' 上，A'+M(pt(q,5*q))+'、B'+M(pt(3*q,q))+'，求△PAB面積最大及最小值。',[P('max','最大值',q*q*(7+2*sp.sqrt(2))),P('min','最小值',q*q*(7-2*sp.sqrt(2)))],H_EXT,'以AB為底，點到直線距離為高')
    if key in ('ex10','pr10'):
        A,B,p,r=(2*q*q,q*q,4,3) if key=='ex10' else (3*q*q,4*q*q,2,3)
        t='將 '+M(eq(0,0,A,B))+f' 以原點為中心，沿x軸伸縮{p}倍，沿y軸伸縮{r}倍。'
        ps=[rel('eq','(2) 方程式' if key=='ex10' else '方程式',eq(0,0,A*p*p,B*r*r))]
        if key=='ex10':
            t+='\n(1) 以(x,y)表示伸縮前P的兩坐標分量；(2) 求新橢圓方程。'
            ps=[P('sx','(1) 原P的x坐標',lx(X/p),'expression'),P('sy','(1) 原P的y坐標',lx(Y/r),'expression')]+ps
        else:t+='求新方程式。'
        return out(t,ps,H_SCALE,'以逆向伸縮代回原式，平方分母乘伸縮倍率平方')
    if key in ('ex11','pr11'):
        A,B,co,si=(3*q*q,2*q*q,R(4,5),R(3,5)) if key=='ex11' else (3*q*q,4*q*q,R(1,2),sp.sqrt(3)/2)
        curve=lx(sp.expand((co*X+si*Y)**2/A+(-si*X+co*Y)**2/B))+'=1'
        if key=='ex11':
            t='將 '+M(eq(0,0,A,B))+' 逆時針轉一銳角，新長軸 '+M(r'y=\frac34 x')+'。\n(1) 求轉角正切；(2) 求新方程。';ps=[P('tan','(1) tanθ',R(3,4)),rel('eq','(2) 新方程',curve)]
        else:t='將 '+M(eq(0,0,A,B))+' 以原點為中心逆時針旋轉60°，求新橢圓方程。';ps=[rel('eq','方程式',curve)]
        return out(t,ps,H_ROT,'用反向旋轉矩陣回代原橢圓式')
    if key=='tf1':
        v=m%2==1
        return out('橢圓 '+M(eq(0,0,25*q*q,9*q*q))+f' 上任一點到兩焦點距離和為 {10*q if v else 5*q}。判斷正誤。',[tf(v)],H_DEF,f'長半軸 a={5*q}，所以到兩焦點的距離和為 2a={10*q}，據此判斷')
    if key=='tf2':
        v=m%2==0
        return out('橢圓 '+M(eq(q,-q,4*q*q,9*q*q))+' 的長軸平行'+('y' if v else 'x')+'軸。判斷正誤。',[tf(v)],H_INV,'長軸方向由較大分母決定')
    if key=='tf3':
        v=m%2==1
        a,b=(q*sp.sqrt(2),q*sp.sqrt(3)) if v else (2*q,3*q)
        return out('橢圓 '+M(eq(0,0,2*q*q,3*q*q))+' 的參數式為 '+M('x='+lx(a)+r'\cos\theta, y='+lx(b)+r'\sin\theta')+'。判斷正誤。',[tf(v)],H_PAR,'半軸長為分母平方根')
    if key=='basic1':return out('依圖選出也在橢圓上的各點。',[ch('choice','所有正確選項',[1,4],range(1,5),True)],H_DEF,'A、D與P的兩焦點距離和均為5')
    if key=='basic2':return out('依圖求短軸長。',[P('minor','短軸長',4*sp.sqrt(3))],H_DEF,'直角三角形求另一焦距5，a=4,c=2')
    if key=='basic7':return out(f'彗星軌道為以太陽為焦點的橢圓，近日距{M(lx(R(3*q,5)))}天文單位，c/a=0.8，求遠日距。',[P('distance','遠日距',R(27*q,5))],H_DEF,'由a−c與c/a求a+c')
    if key=='basic9':return out('圓C '+M('x^2+(y-'+str(2*q)+')^2='+str(q*q))+'，P在橢圓 '+M(eq(0,0,16*q*q,4*q*q))+' 上，求P到圓心距離最大值。',[P('max','最大距離',8*q*sp.sqrt(3)/3)],H_EXT,'由參數式化成sinθ的二次式後配方')
    if key=='adv12':return out('正方形四邊平行坐標軸且內接於橢圓 '+M(eq(0,0,4*q*q,9*q*q))+'，求面積。',[P('area','面積',R(144*q*q,13))],H_EQ,'四角為(±t,±t)，代入原方程求4t²')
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
    q=dict(question_text=text,question=text,correct_answer=answer,answer=answer,answer_contract=contract,answer_type='multi_part',checker=SOURCE_CHECKER,checker_key=SOURCE_CHECKER,presentation_mode='multi_part',hints=hints,tutor_hints=hints,handwriting_hints=hints,part_hints=hints,handwriting_allowed=True,auto_graded=not ungraded,graded=not ungraded,records_skill_mastery=order<=LAST_LEARNING_ORDER and not ungraded,chapter_assessment=order>LAST_LEARNING_ORDER,assessment_total_score=False if order>LAST_LEARNING_ORDER else None,question_layout='general_high_multipart',variation_available=not fixed,generator_mode='original_fallback' if fixed else 'generated',original_retention_reason='教材原圖含定值或固定觀念題，保留原題。' if fixed else None,explanation=sol,detailed_solution=sol,reference_solution=sol,source_id=source.get('id'),textbook_example_id=source.get('id'),source_order=order,builder_key=key,skill_id=source.get('skill_id'),seed=seed,variant=not original,fixed_source=fixed,fixed_original=fixed,drawing_question=False,source_contract_version=CONTRACT_VERSION,handwriting={'enabled':True,'fields':[p['key'] for p in parts if p.get('handwriting')]},figures=figures,image_assets=figures)
    if any(p['checker'] in ('number_list','complex_root_list','point_list') for p in parts):q['answer_instruction']='請填入所有相異答案，以逗號分隔；若有成對數對，請保留括號。'
    if any(p['checker']=='param_expression' for p in parts):q['answer_instruction']='請採 x=h+A cosθ、y=k+B sinθ 的參數式，0≤θ<2π；θ 或 t 皆可。對應欄寫等號右側或完整 x=、y=。'
    if any(p['checker']=='relation' for p in parts):q['answer_instruction']='方程式請填完整等號，標準式與等價展開式皆可。頂點、焦點用 (x,y)。'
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
