from __future__ import annotations
import sympy as sp
from .checkers import SOURCE_CHECKER
X,Y,T=sp.symbols("x y t");R=sp.Rational
ORDERED_KEYS=[k for j in range(1,10) for k in (f'ex{j}',f'pr{j}')]+[f'tf{i}' for i in range(1,4)]+[f'basic{i}' for i in range(1,8)]+[f'adv{i}' for i in range(8,11)]
KEYS=dict(enumerate(ORDERED_KEYS,1));LAST_LEARNING_ORDER=18
FIXED_FIGURE_KEYS={'ex1','ex2','pr2','ex9','basic1','basic2','adv8','adv9','adv10'}
FIXED_KEYS={'ex1','ex2','pr2','basic2','adv10'}
PROOF_KEYS=set();UNGRADED_KEYS=PROOF_KEYS;DRAWING_KEYS=set()
CONCEPT_KEYS={'tf1','tf2','tf3'}
CONTRACT_VERSION='elective_a2_u07_source_contract_2026_12_23'
def lx(v):return sp.latex(sp.simplify(v))
def M(v):return r'\('+str(v)+r'\)'
def pt(x,y):return '('+lx(x)+','+lx(y)+')'
def P(k,l,v,checker='number',**extra):
    return dict(key=k,label=l,answer=v if isinstance(v,str) else lx(v),checker=checker,scored=True,handwriting=checker not in ('choice','multi_choice','true_false'),input_mode='choice' if checker in ('choice','multi_choice','true_false') else 'text',**extra)
def ch(k,l,v,opts,multi=False):
    return P(k,l,','.join(map(str,v)) if multi else str(v),'multi_choice' if multi else 'choice',choices=[{'value':str(j),'label':f'({j})' if str(j).isdigit() else str(j)} for j in opts])
def tf(v):return P('choice','判斷','○' if v else '×','true_false',choices=[{'value':'○','label':'○ 正確'},{'value':'×','label':'× 錯誤'}])

def eq(h,k,a,b,vert=False):
    return ('-'+lx((X-h)**2/b)+'+'+lx((Y-k)**2/a) if vert else lx((X-h)**2/a)+'-'+lx((Y-k)**2/b))+'=1'
def expr(h,k,a,b,vert=False):
    return ((Y-k)**2/a-(X-h)**2/b if vert else (X-h)**2/a-(Y-k)**2/b)-1
def rel(k,l,v):return P(k,l,v,'relation')
def attrs(h,k,a,b,v=False,asy=False):
    A=sp.sqrt(a);C=sp.sqrt(a+b)
    vs=[pt(h,k+A),pt(h,k-A)] if v else [pt(h+A,k),pt(h-A,k)]
    fs=[pt(h,k+C),pt(h,k-C)] if v else [pt(h+C,k),pt(h-C,k)]
    ps=[P('vertices','兩頂點',','.join(vs),'point_list'),P('foci','兩焦點',','.join(fs),'point_list')]
    return ps+asym(h,k,a,b,v) if asy else ps
def asym(h,k,a,b,v=False):
    m=sp.sqrt(a/b if v else b/a)
    return [rel('positive','正斜率漸近線',lx(Y-k)+'='+lx(m*(X-h))),rel('negative','負斜率漸近線',lx(Y-k)+'='+lx(-m*(X-h)))]
H_DEF=['先找兩焦點及已知點。','雙曲線上各點到兩焦點距離差的絕對值為2a。','由c²=a²+b²求未知量。']
H_EQ=['判斷中心及貫軸方向。','由c²=a²+b²求缺少的半軸。','代入雙曲線標準式。']
H_INV=['整理成標準式，右側為1。','正項決定貫軸方向。','找出頂點、焦點及漸近線。']
H_APP=['先根據圖形建立坐標與方程式。','代入已知點或距離條件。','求出未知量並確認符合題意。']
def out(t,p,h,s):return t,p,h,s+'。'
def draw(key,seed):
    m=int(seed)%20;q=sp.Integer(m+1)
    if key=='ex1':return out('依圖選出在雙曲線上的點。',[ch('choice','選擇','B','ABC')],H_DEF,'B點到兩焦點距離差與P相等')
    if key=='pr1':
        return out('已知焦點 '+M(pt(4*q,0)+','+pt(-4*q,0))+'，通過 '+M(pt(2*q,0))+'。A'+M(pt(-4*q,6*q))+'、B'+M(pt(3*q,-3*q))+'、C'+M(pt(-q,0))+' 哪個點也在此雙曲線上？',[ch('choice','選擇','A','ABC')],H_DEF,'A到兩焦點距離差為'+str(4*q))
    if key in ('ex2','pr2'):return out('依方格圖求共軛軸長。',[P('minor','共軛軸長',2*sp.sqrt(3) if key=='ex2' else 2*sp.sqrt(5))],H_DEF,'由圖讀出a、c，利用b²=c²−a²')
    if key in ('ex3','pr3'):
        if key=='ex3':
            t='(1) 焦點 '+M(pt(5*q,0)+','+pt(-5*q,0))+f'，貫軸長{6*q}。\n(2) 焦點 '+M(pt(0,4*q)+','+pt(0,-4*q))+f'，共軛軸長{6*q}。';v=[(0,0,9*q*q,16*q*q,False),(0,0,7*q*q,9*q*q,True)]
        else:
            t='(1) 頂點 '+M(pt(0,4*q)+','+pt(0,-4*q))+f'，共軛軸長{8*q}。\n(2) 頂點 '+M(pt(2*q,0)+','+pt(-2*q,0))+'，焦點 '+M(pt(3*q,0)+','+pt(-3*q,0))+'。';v=[(0,0,16*q*q,16*q*q,True),(0,0,4*q*q,5*q*q,False)]
        return out('求滿足下列各條件的雙曲線方程式。\n'+t,[rel(f'p{i}',f'({i}) 方程式',eq(*a)) for i,a in enumerate(v,1)],H_EQ,'依貫軸方向及半軸長寫出兩方程式')
    if key in ('ex4','pr4','ex5','pr5','basic4','ex8','pr8','basic7'):
        h,k,a,b,v={'ex4':(0,0,16,9,False),'pr4':(0,0,4,5,True),'ex5':(0,0,9,16,False),'pr5':(0,0,9,4,True),'basic4':(0,0,9,40,True),'ex8':(1,2,4,9,True),'pr8':(1,-1,1,4,False),'basic7':(2,-5,4,16,False)}[key]
        h,k,a,b=h*q,k*q,a*q*q,b*q*q
        curve=eq(h,k,a,b,v) if key not in ('ex8','pr8','basic7') else lx(sp.expand(expr(h,k,a,b,v)*sp.ilcm(a,b)))+'=0'
        ps=asym(h,k,a,b,v) if key in ('ex5','pr5') else attrs(h,k,a,b,v,key in ('basic4','ex8','pr8','basic7'))
        ask='兩條漸近線方程式' if key in ('ex5','pr5') else '頂點、焦點坐標'+('與漸近線方程式' if key in ('basic4','ex8','pr8','basic7') else '')
        return out('求雙曲線 '+M(curve)+' 的'+ask+'。',ps,H_INV,'由標準式求a、b、c及漸近線斜率')
    if key in ('ex6','pr6'):
        if key=='ex6':t='漸近線 '+M('4x-3y=0,4x+3y=0')+'，其中一焦點為 '+M(pt(0,5*q));v=(0,0,16*q*q,9*q*q,True)
        else:t='漸近線 '+M('3x-4y=0,3x+4y=0')+'，且通過點 '+M(pt(8*q,3*q));v=(0,0,48*q*q,27*q*q,False)
        return out('求'+t+' 的雙曲線方程式。',[rel('eq','方程式',eq(*v))],H_EQ,'利用漸近線斜率與焦點或已知點確定半軸')
    if key in ('ex7','pr7','basic3','basic6'):
        if key=='ex7':t='兩焦點 '+M(pt(5*q,q)+','+pt(-q,q))+'，貫軸長 '+M(lx(2*q*sp.sqrt(5)));v=(2*q,q,5*q*q,4*q*q,False)
        elif key=='pr7':t='兩頂點 '+M(pt(-2*q,-q)+','+pt(-2*q,5*q))+'，其中一焦點 '+M(pt(-2*q,7*q));v=(-2*q,2*q,9*q*q,16*q*q,True)
        elif key=='basic3':t='中心在原點，一焦點 '+M(pt(4*q,0))+'，一頂點 '+M(pt(-3*q,0));v=(0,0,9*q*q,7*q*q,False)
        else:t='其中一焦點 '+M(pt(3*q,8*q))+'，共軛軸在 '+M('y='+str(3*q))+f' 上且共軛軸長{8*q}';v=(3*q,3*q,9*q*q,16*q*q,True)
        return out('求'+t+' 的雙曲線方程式。',[rel('eq','方程式',eq(*v))],H_EQ,'先求中心與半軸長，再寫標準式')
    if key=='ex9':
        t=f'如圖冷卻塔側面為雙曲線，AB={4*q}、ST={6*q}、PQ={14*q}，AB與ST距離{5*q}。中心為原點，貫軸在x軸。\n(1) 選出正確選項（多選）：①貫軸長{2*q}；②貫軸長{4*q}；③共軛軸在y軸；④B='+M(pt(2*q,0))+'；⑤T='+M(pt(3*q,5*q))+'。\n(2) 求方程式。\n(3) 求AB與PQ距離。'
        return out(t,[ch('choices','(1) 正確選項',[2,3,4,5],range(1,6),True),rel('eq','(2) 方程式',eq(0,0,4*q*q,20*q*q)),P('distance','(3) 距離',15*q)],H_APP,'將T代入求b²，再將Q的x坐標代入求距離')
    if key=='pr9':return out('船位於雙曲線 '+M('x^2-y^2='+str(q*q))+ ' 與 '+M(r'y^2-\frac{x^2}{2}='+str(q*q))+' 的交點，且在第一象限，求坐標。',[P('point','坐標',pt(2*q,sp.sqrt(3)*q),'point_list')],H_APP,'兩式相加，取第一象限正根')
    if key=='tf1':
        v=m%2==1;return out('雙曲線 '+M(eq(0,0,25*q*q,9*q*q))+f' 上任一點到兩焦點距離差的絕對值為{10*q if v else 5*q}。判斷正誤。',[tf(v)],H_DEF,f'貫半軸 a={5*q}，所以兩焦點距離差的絕對值為 2a={10*q}，據此判斷')
    if key=='tf2':
        v=m%2==1;return out('雙曲線 '+M(eq(q,-q,3*q*q,4*q*q))+' 的貫軸平行'+('x' if v else 'y')+'軸。判斷正誤。',[tf(v)],H_INV,'正項是x項，貫軸水平')
    if key=='tf3':
        v=m%2==0;return out('雙曲線 '+M(eq(2*q,0,4*q*q,9*q*q))+' 的兩漸近線交於 '+M(pt(2*q,0) if v else pt(0,2*q))+'。判斷正誤。',[tf(v)],H_INV,'漸近線交點等於中心')
    if key=='basic1':return out(f'如圖，AF1={2*q}、AF2={6*q}，PF1+PF2={10*q}，求PF1與PF2。',[P('pf1','PF₁',3*q),P('pf2','PF₂',7*q)],H_DEF,'依右支方向列距離差及距離和聯立')
    if key=='basic2':return out('依圖求共軛軸長。',[P('minor','共軛軸長',4*sp.sqrt(3))],H_DEF,'畢氏定理求PF2=10，a=2,c=4')
    if key=='basic5':return out(f'漸近線 '+M('y=2x,y=-2x')+f'，貫軸長{8*q}，求兩個雙曲線方程式。',[rel('horizontal','水平貫軸方程式',eq(0,0,16*q*q,64*q*q)),rel('vertical','鉛直貫軸方程式',eq(0,0,16*q*q,4*q*q,True))],H_EQ,'水平與鉛直兩種方向分別列式')
    if key=='adv8':return out(f'如圖花瓶瓶口半徑{14*q}、瓶底半徑{6*q}、瓶高{40*q}、頸部高度{10*q}，求瓶頸半徑。',[P('radius','瓶頸半徑',4*q)],H_APP,'代入瓶口與瓶底坐標聯立求a²')
    if key=='adv9':return out(f'如圖橢圓與雙曲線共焦點，AF1+AF2={10*q}，F1F2={6*q}，PF1={3*q}。\n(1) 求橢圓長、短軸長。\n(2) 求雙曲線貫、共軛軸長。',[P('major','(1) 長軸',10*q),P('minor','(1) 短軸',8*q),P('transverse','(2) 貫軸',4*q),P('conjugate','(2) 共軛軸',2*q*sp.sqrt(5))],H_APP,'橢圓距離和、雙曲線距離差，再由c²關係求各半軸')
    if key=='adv10':return out('依長方形圖求AP。',[P('distance','AP',8)],H_APP,'由CP−DP=8列根式方程，驗算排除增根20')
    raise KeyError(key)
def build(source,seed=0):
    order=int(source['source_order']);key=KEYS[order]; seed=int(seed or 0)
    text,parts,hints,sol=draw(key,seed)
    fixed=key in FIXED_KEYS
    original=seed==0 or fixed
    if original:
        text=source['problem_text']
        sol=source.get('detailed_solution') or sol
        if key=='ex2':
            text+='（圖中兩個白點為焦點；兩支最接近中心的點為頂點。）'
            sol='沿白點所在的水平格線讀圖：兩頂點相隔2格，故 a=1；兩白點相隔4格，故 c=2。'+M(r'b=\sqrt{c^2-a^2}=\sqrt{4-1}=\sqrt{3}')+'，因此共軛軸長為 '+M(r'2\sqrt{3}')+'。'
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
