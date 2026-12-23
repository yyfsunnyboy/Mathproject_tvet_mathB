from __future__ import annotations
import sympy as sp
from .checkers import SOURCE_CHECKER
X,Y=sp.symbols("x y");R=sp.Rational
ORDERED_KEYS=[k for j in range(1,9) for k in (f'ex{j}',f'pr{j}')]+[f'tf{i}' for i in range(1,4)]+[f'basic{i}' for i in range(1,8)]+[f'adv{i}' for i in range(8,12)]
KEYS=dict(enumerate(ORDERED_KEYS,1));LAST_LEARNING_ORDER=16
FIXED_FIGURE_KEYS={'ex1','pr1','ex2','pr2','ex8','pr8','basic1','basic7','adv9'}
FIXED_KEYS={'ex1','pr1','pr8','basic1','basic7','tf2'}
PROOF_KEYS=set();UNGRADED_KEYS=PROOF_KEYS;DRAWING_KEYS={'pr1'}
CONCEPT_KEYS={'tf1','tf2','tf3'}
CONTRACT_VERSION='elective_a2_u05_source_contract_2026_12_23'
def lx(v):return sp.latex(sp.simplify(v))
def M(v):return r'\('+str(v)+r'\)'
def ptv(x,y):return '('+lx(x)+','+lx(y)+')'
def P(k,l,v,checker='number',**extra):
    return dict(key=k,label=l,answer=v if isinstance(v,str) else lx(v),checker=checker,scored=True,handwriting=checker not in ('choice','multi_choice','true_false'),input_mode='choice' if checker in ('choice','multi_choice','true_false') else 'text',**extra)
def ch(k,l,ans,opts,multi=False):
    return P(k,l,','.join(map(str,ans)) if multi else str(ans),'multi_choice' if multi else 'choice',choices=[{'value':str(j),'label':f'({j})' if str(j).isdigit() else str(j)} for j in opts])
def tf(v):return P('choice','判斷','○' if v else '×','true_false',choices=[{'value':'○','label':'○ 正確'},{'value':'×','label':'× 錯誤'}])
def eq(h,k,c,axis):
    var,off,w,other=(X,h,Y,k) if axis=='y' else (Y,k,X,h)
    return lx((var-off)**2)+'='+lx(4*c*(w-other))
def attrs(h,k,c,axis):
    return (ptv(h,k),ptv(h,k+c) if axis=='y' else ptv(h+c,k),('y='+lx(k-c)) if axis=='y' else ('x='+lx(h-c)))
def relation(key,label,v):return P(key,label,v,'relation')
def elements(vals):
    a=[]
    for j,t in enumerate(vals,1):
        v,f,l=attrs(*t); prefix=f'({j}) ' if len(vals)>1 else ''
        a.extend([P(f'p{j}v',prefix+'頂點',v,'point_list'),P(f'p{j}f',prefix+'焦點',f,'point_list'),relation(f'p{j}l',prefix+'準線方程式',l)])
    return a
H_DEF=['記住拋物線上一點到準線與焦點等距。','先標出垂足、頂點及焦點。','將圖中的距離關係轉為方程或直角三角形。']
H_EQ=['先看對稱軸方向及頂點。','焦點與準線在頂點兩側且等距。','代入 (x−h)²=4c(y−k) 或 (y−k)²=4c(x−h)。']
H_INV=['先配方整理成拋物線標準式。','辨認頂點與帶正負號的 c。','求相應焦點座標與準線方程式。']
H_THREE=['依對稱軸方向選 y=ax²+bx+c 或 x=ay²+by+c。','代入三個已知點。','解 a,b,c 後寫出完整方程式。']
H_AP=['設好原點和對稱軸。','將圖中的距離及長度轉成坐標或焦點距離。','代入拋物線方程並核對單位。']
def out(t,p,h,s):return t,p,h,s+'。'
def draw(key,seed):
    m=int(seed)%20;q=m+1
    if key=='ex1':
        return out('依圖排序 A、B、C 到焦點距離。',[ch('p1','最大','A','ABC'),ch('p2','其次','B','ABC'),ch('p3','最小','C','ABC')],H_DEF,'比較到準線的距離')
    if key=='pr1':return out('依圖畫準線並求 AF。',[P('distance','(2) AF',3)],H_DEF,'準線在頂點下方1格，A到準線3格')
    if key in ('ex2','pr2'):
        a,b=9*q,4*q
        t=f'如圖，L為準線，F為焦點，P、Q在拋物線上且F在線段PQ上，PM={a}、QN={b}，M、N是垂足。'
        if key=='ex2':return out(t+'求MN。',[P('distance','MN',12*q)],H_DEF,f'PQ={a+b}，水平距差{a-b}，由畢氏定理求MN')
        return out(t+'V是頂點，求VF。',[P('distance','VF',R(a*b,a+b))],H_DEF,'由焦弦水平投影及頂點對稱關係求VF')
    if key in ('ex3','pr3','basic2','ex5','pr5','basic4'):
        vals={'ex3':[(0,0,q,'y','vf'),(0,0,-3*q,'x','fl')],'pr3':[(0,0,-3*q,'y','vl'),(0,0,2*q,'x','fl')],'basic2':[(0,0,-2*q,'y','vl'),(0,0,3*q,'x','fl')],'ex5':[(-1+m,1,-3*q,'y','vl'),(2,3+m,4*q,'x','fl')],'pr5':[(3+m,1,q,'y','vf'),(3,1+m,-2*q,'x','fl')],'basic4':[(2+m,-3,2*q,'y','vl'),(-1,1+m,-2*q,'x','fl')]}[key]
        text=[]; ps=[]
        for i,(h,k,c,axis,typ) in enumerate(vals,1):
            v,f,l=attrs(h,k,c,axis)
            a={'vf':'頂點 '+M(v)+'，焦點 '+M(f),'vl':'頂點 '+M(v)+'，準線 '+M(l),'fl':'焦點 '+M(f)+'，準線 '+M(l)}[typ]
            text.append(f'({i}) '+a+'。');ps.append(relation('p'+str(i),f'({i}) 方程式',eq(h,k,c,axis)))
        return out('求滿足下列條件的拋物線方程式。\n'+'\n'.join(text),ps,H_EQ,'由焦點、準線與頂點的中點關係求c')
    if key in ('ex4','pr4','basic3','ex6','pr6','basic5'):
        vals={'ex4':[(0,0,-3*q,'x')],'pr4':[(0,0,-2*q,'y')],'basic3':[(0,0,R(q,4),'y'),(0,0,-4*q,'x')],'ex6':[(-1+m,2,2*q,'x'),(-1,2+m,-q,'y')],'pr6':[(-1+m,2,-3*q,'y'),(1,-2+m,2*q,'x')],'basic5':[(0,-1+m,-2*q,'y'),(4+m,2,-R(q,2),'x')]}[key]
        texts=[]
        for i,(h,k,c,axis) in enumerate(vals):
            t=eq(h,k,c,axis)
            if i==1 and key in ('ex6','pr6','basic5'):
                d=(X-h)**2-4*c*(Y-k) if axis=='y' else (Y-k)**2-4*c*(X-h)
                t=lx(sp.expand(d))+'=0'
            texts.append((f'({i+1}) ' if len(vals)>1 else '')+M(t)+'。')
        return out('求下列拋物線的頂點、焦點及準線方程式。\n'+'\n'.join(texts),elements(vals),H_INV,'先配方，依對稱軸與c求各元素')
    if key in ('ex7','pr7','basic6'):
        axis='y' if key=='ex7' else 'x';a=(4 if key=='basic6' else 2)*q;b=-3;c=(2 if key=='basic6' else 1)+m
        ts=(1,0,-1) if key=='ex7' else (1,0,2) if key=='pr7' else (0,1,-1)
        pts=[ptv(t,a*t*t+b*t+c) if axis=='y' else ptv(a*t*t+b*t+c,t) for t in ts]
        v=X if axis=='y' else Y
        return out('求對稱軸與'+axis+'軸平行，且經過 '+M(','.join(pts))+' 三點的拋物線方程式。',[relation('eq','方程式',axis+'='+lx(a*v*v+b*v+c))],H_THREE,'代入三個不同自變數的坐標解唯一二次式')
    if key=='ex8':
        d=20*q;f=8*q;opts=[R(2,5)*q,R(4,5)*q,f,d,50*q]
        t=f'如圖，某無線電望遠鏡焦距與直徑比為0.4，直徑{d}公尺。\n(1) 求焦距（單選）：'+'；'.join(f'({i}) {M(lx(v))}公尺' for i,v in enumerate(opts,1))+'。\n(2) 頂點為原點、軸為y軸且開口向上，求方程式。\n(3) 求深度。'
        return out(t,[ch('choice','(1) 焦距',3,range(1,6)),relation('eq','(2) 方程式',eq(0,0,f,'y')),P('depth','(3) 深度',R(d*d,16*f))],H_AP,'焦距為0.4d；以半直徑代入拋物線方程')
    if key=='pr8':return out('如圖，車燈直徑20、深度8，求焦距。',[P('distance','焦距',R(25,8))],H_AP,'半徑10與深度8代入y²=4cx')
    if key=='tf1':
        same=m%2==0
        return out(f'若拋物線上P到準線的距離為{3*q}，則P到焦點的距離為{3*q+(not same)}。判斷正誤。',[tf(same)],H_DEF,f'拋物線上的點到焦點與準線距離相等，因此 P 到焦點的距離為 {3*q}，據此判斷')
    if key=='tf2':return out('拋物線上離焦點最近的點為頂點。',[tf(True)],H_DEF,'頂點離準線最近，亦離焦點最近')
    if key=='tf3':
        c=3+m;axis='x' if m%2==0 else 'y';v=Y if axis=='x' else X
        return out('拋物線 '+M(axis+'='+lx(v*v+4*v+c))+' 的開口向上。判斷正誤。',[tf(axis=='y')],H_EQ,'平方變數決定對稱軸方向')
    if key=='basic1':return out('依圖選出拋物線上的點。',[ch('choice','答案',3,range(1,5))],H_DEF,'C到準線與焦點均為3單位')
    if key=='basic7':return out('如圖求鋼柱高度。',[P('height','高度',R(35,4))],H_AP,'中心高度20、端點±40，代入離中心30')
    if key=='adv8':
        c=q;f=ptv(0,-c);bad=ptv(0,c)
        t='關於拋物線方程式 '+M(r'\sqrt{x^2+(y+'+str(c)+r')^2}=|y-'+str(c)+'|')+'，選出所有正確選項。\n(1) 焦點 '+M(f)+'。 (2) 準線 '+M('y='+str(c))+'。\n(3) 開口向下。 (4) 頂點 '+M(bad)+'。'
        return out(t,[ch('choice','所有正確選項',[1,2,3],range(1,5),True)],H_DEF,'讀距離式得焦點和準線，頂點取中點')
    if key=='adv9':
        return out(f'如圖，某彗星軌道為拋物線，太陽在焦點。彗星距太陽{400*q}萬公里，連線與對稱軸夾60°，求最近距離。',[P('distance','最近距離（萬公里）',100*q)],H_AP,'距離沿對稱軸投影為一半，再依等距關係求焦距')
    if key=='adv10':
        return out('拋物線 '+M(f'y^2={8*q}x')+' 上，光自 '+M(ptv(7*q,3*q))+' 平行對稱軸射向拋物線並反射至焦點。\n(1) 求準線；(2) 求光程。',[relation('l','(1) 準線','x='+lx(-2*q)),P('distance','(2) 光程',9*q)],H_AP,'先求反射點，光程為入射距離加到準線距離')
    if key=='adv11':
        return out('兩拋物線的頂點、焦點分別為 '+M(ptv(-2*q,0)+','+ptv(-2*q,2*q))+' 及 '+M(ptv(2*q,2*q)+','+ptv(2*q,0))+'。求交點。',[P('points','所有交點',ptv(-2*q,0)+','+ptv(2*q,2*q),'point_list')],H_EQ,'列兩標準式聯立，求所有相異交點')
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
