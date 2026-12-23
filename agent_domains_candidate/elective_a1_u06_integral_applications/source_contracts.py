"""Elective A upper U6 source-specific integral applications contracts.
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
ORDERED_KEYS=['ex1','pr1','ex2','pr2','ex3','pr3','ex4','pr4','ex5','pr5','pr6','ex6','pr7','ex7','pr8','ex8','pr9','ex9','pr10']+[f'tf{i}' for i in range(1,6)]+[f'basic{i}' for i in range(1,8)]+[f'adv{i}' for i in range(8,13)]
KEYS=dict(enumerate(ORDERED_KEYS,1))
LAST_LEARNING_ORDER=19
FIXED_FIGURE_KEYS={'ex4','pr4','ex5','pr5','pr6','ex7','pr8','pr10','basic4','basic7','adv9','adv10','adv11','adv12',*(f'tf{i}' for i in range(1,6))}
PROOF_KEYS={'ex7','pr8'}
FIXED_KEYS=FIXED_FIGURE_KEYS
DRAWING_KEYS=set()
CONCEPT_KEYS={f'tf{i}' for i in range(1,6)}
UNGRADED_KEYS=PROOF_KEYS
CONTRACT_VERSION='elective_a1_u06_source_contract_2026_12_23'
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

def pair(f,g):
    return math('f(x)='+poly(f))+ ' 與 '+math('g(x)='+poly(g))
def draw(key,seed):
    m=1 if seed==0 or key in FIXED_KEYS else mcoef(seed)
    if key in ('ex1','pr1','basic1','ex2','pr2','basic2','ex3','pr3','basic3'):
        f,g,l,h,explicit={
          'ex1':(X**2+3,X+2,-1,1,True),
          'pr1':(X**2-2*X+2,-X**2,0,2,True),
          'basic1':(2*X-2,X**2-8,-1,2,True),
          'ex2':(-X**2+2*X+4,X**2,-1,2,False),
          'pr2':(X**2,X+2,-1,2,False),
          'basic2':(2*X+5,X**2+2*X+1,-2,2,False),
          'ex3':(2*X**3+X**2-6*X,X**2+2*X,-2,2,False),
          'pr3':(X,X**3,-1,1,False),
          'basic3':(X**3-X**2-3*X,-X**2+X,-2,2,False)
        }[key]
        f,g=m*f,m*g
        ans=actual_area(f-g,l,h)
        text='求兩函數 '+pair(f,g)+' 的圖形'+(f'與 x={l}、x={h}' if explicit else '')+'所圍成的區域面積。'
        roots=sorted([z for z in sp.solve(f-g,X) if z.is_real and l<z<h],key=float)
        bounds=[l]+roots+[h]
        pieces=[formula((f-g) if (f-g).subs(X,(a+b)/sp.Integer(2))>=0 else (g-f),a,b) for a,b in zip(bounds,bounds[1:])]
        return result(text,P([ans]),['先找積分區間'+('；題目已給左右端點。' if explicit else '，令 f(x)=g(x) 求交點。'),'每段比較兩條曲線，面積用上方函數減下方函數。','若中間交換上下位置要分段，最後面積相加。'], '界點為 '+math(values(bounds))+'，逐段以上減下：'+math('+'.join(pieces)+'='+lx(ans))+'。')
    if key in ('ex6','pr7','ex8','pr9','basic5'):
        f,g,l,h={
          'ex6':(-X**2+2*X,sp.Integer(0),0,1),
          'pr7':(X**2,sp.Integer(0),1,2),
          'ex8':(X,X**2,0,1),
          'pr9':(-X**2+4*X,X**2,0,1),
          'basic5':(X**2+1,2*X**2,-1,1)
        }[key]; f,g=m*f,m*g
        area=integ(f-g,l,h); v=sp.pi*integ(f**2-g**2,l,h)
        if g==0:
            text='已知 R 為函數 '+ff(f)+f' 的圖形與 x 軸、x={l} 及 x={h} 所圍成的區域，求 R 繞 x 軸所得旋轉體體積。'
        else:
            text='已知 R 為兩函數 '+pair(f,g)+' 的圖形'+(f'與 x={l}、x={h}' if key!='basic5' else '')+'所圍成的區域。'
            text+= '\n(1) 求 R 的面積。\n(2) 求 R 繞 x 軸所得的旋轉體體積。' if key=='basic5' else '求 R 繞 x 軸所得的旋轉體體積。'
        p=([part('area','(1) 面積',area),part('volume','(2) 體積',v)] if key=='basic5' else [part('volume','體積',v)])
        sol=('面積 '+math(formula(f-g,l,h)+'='+lx(area))+'。\n' if key=='basic5' else '')+'截面面積為 π 乘外半徑平方減內半徑平方。體積 '+math(r'\pi'+formula(f**2-g**2,l,h)+'='+lx(v))+'。'
        return result(text,p,['先確認上下曲線、積分端點。','圓盤或環形截面：外半徑平方減內半徑平方，再乘 π。','積分截面面積得到體積；別把半徑差平方。'],sol)
    if key=='basic6':
        # Uniform geometric scaling: circle radius and all x/y coordinates scale by m.
        f2=2*m*m-X**2; g=X**2/sp.Integer(m)
        v=sp.pi*integ(f2-g**2,-m,m)
        text='已知 R 為圓 '+math(f'x^2+y^2={2*m*m}')+' 的上半圓弧與拋物線 '+math('y='+poly(g))+' 所圍成的區域，求 R 繞 x 軸所得的旋轉體體積。'
        return result(text,[part('volume','體積',v)],['把圓方程式改寫為上半圓的 y。','令上半圓等於拋物線，求左右交點。','用外半徑平方減內半徑平方積分。'],'交點 x='+math(values([-m,m]))+'，體積 '+math(r'\pi'+formula(f2-g**2,-m,m)+'='+lx(v))+'。')
    if key=='ex9':
        c,r=3*m,2*m; rad=r'\sqrt{'+str(r*r)+'-x^2}'
        r2=r'\sqrt{'+str(r*r)+'-(y-'+str(c)+r')^2}'
        opts=['y='+str(c)+'+'+rad,'y='+str(c)+'-'+rad,'x='+r2,'x=-'+r2]
        text='設 C 是以點 '+math(f'(0,{c})')+f' 為圓心、半徑為 {r} 的圓。回答下列問題。\n(1) 下列哪一個是圓 C 上半圓弧的方程式？（單選）\n'+'\n'.join('①②③④'[i]+math(s) for i,s in enumerate(opts))+'\n(2) 求圓 C 繞 x 軸所得的旋轉體體積。'
        v=2*sp.pi**2*c*r*r
        return result(text,[part('arc','(1) 上半圓弧','1','choice',choices=[{'value':str(i+1),'label':'①②③④'[i]+' '+math(o)} for i,o in enumerate(opts)]),part('volume','(2) 體積',v)],['將圓方程式解出 y；上半圓弧的 y 不小於圓心高度。','下半圓弧作為內半徑，上半圓弧作為外半徑。','平方相減後只剩根號項；根號積分是半圓面積。'],'(1) 選①。\n(2) 外平方減內平方為 '+math(str(4*c)+rad)+'，故體積 '+math(r'\pi\cdot'+str(4*c)+r'\cdot\frac12\pi\cdot'+str(r*r)+'='+lx(v))+'。')
    if key=='adv8':
        f=-X**2+2*m*X; area=integ(f,0,2*m); c=m*(2-sp.real_root(4,3))
        text='設 R 為函數 '+ff(f)+' 與 x 軸所圍成的區域。\n(1) 求 R 的面積。\n(2) 已知直線 y=cx 將 R 分成面積相等的兩塊區域，求實數 c 的值。'
        return result(text,[part('area','(1) 面積',area),part('c','(2) c',c)],['解 f(x)=0 確定區域。','令 f(x)=cx，找非零交點 2m-c（m 為題目中一次項係數的一半）。','曲線和直線之間的面積等於總面積的一半。'],'(1) '+math(formula(f,0,2*m)+'='+lx(area))+'。\n(2) 令 '+math(r'\frac{('+str(2*m)+r'-c)^3}{6}='+lx(area/2))+'，得 '+math('c='+lx(c))+'。')
    if key in PROOF_KEYS:
        return result(None,[],['先把立體放在坐標空間中。','以 x 表示垂直於 x 軸的圓盤半徑。','截面面積積分後化簡，即得所要證明的體積。'],'')
    if key in CONCEPT_KEYS:
        ans=['○','○','×','○','×'][int(key[2:])-1]
        return result(None,[part('answer','判斷',ans,'true_false',choices=[{'value':'○','label':'○'},{'value':'×','label':'×'}])],['先從圖確定指定區域的上、下緣。','面積用上減下；旋轉體用外半徑平方減內半徑平方。','檢查敘述中的積分是否與區域一致。'],'')
    if key in ('ex4','pr4'):
        v='5:3:4' if key=='ex4' else '1:2:1'
        return result(None,[part('ratio','依題意順序的面積比',v,'ratio')],['由圖確定三個區域的上下邊界。','用積分各自求面積，也可用矩形總面積扣除已知區域。','把三個面積化為同比例的整數比。'],'')
    if key in ('ex5','pr5','pr6','pr10','basic4','basic7','adv9','adv10','adv11','adv12'):
        a=sp.Symbol('a',real=True); t=sp.Symbol('t',real=True)
        parts={
          'ex5':[part('section','(1) A(x)',sp.Rational(2,9)*(3-X)**2,'expression'),part('volume','(2) 體積',2)],
          'pr5':[part('section','(1) A(x)',sp.sqrt(3)*X**2/4,'expression'),part('volume','(2) 體積',2*sp.sqrt(3)/3)],
          'pr6':[part('volume','體積',sp.sqrt(2)*a**3/3,'expression')],
          'pr10':[part('volume','體積',186*sp.pi+45*sp.pi**2)],
          'basic4':[part('answer','後三碼',108)],
          'basic7':[part('area','面積（平方公尺）',sp.Rational(4,3))],
          'adv9':[part('point','P 點坐標','(6,36)','point_list')],
          'adv10':[part('area','(1) 面積和',4*t**3/3-2*t**2+sp.Rational(8,3),'expression'),part('t','(2) t',1),part('minimum','(2) 最小值',2)],
          'adv11':[part('a','(1) a',sp.Rational(-1,4)),part('b','(1) b',6),part('volume','(2) 體積',786*sp.pi/5)],
          'adv12':[part('percent','(1) 百分比（%）','10.4','percentage'),part('k','(2) k',2),part('gini','(3) 吉尼係數',sp.Rational(14,45))]
        }[key]
        hints={
          'ex5':['由相似三角形找截面腰長。','等腰直角三角形面積是腰長平方的一半。','以 x 從 0 積分到 3。'],
          'pr5':['截面正三角形的邊長與離原點距離成正比。','正三角形面積是根號3除以4乘邊長平方。','把截面面積從 0 積分到 2。'],
          'pr6':['將八面體分成兩個正四角錐。','用直角三角形求正四角錐高度。','底面積乘高除以 3，再乘 2。'],
          'pr10':['先用圓方程式寫出上半圓弧 y。','每個截面為圓盤；平方展開後有多項式和根號。','根號積分是半圓面積。'],
          'basic4':['只考慮教材中的虛構數學情境。','聯立兩函數求積分端點。','上方常數函數減下方三次函數後積分。'],
          'basic7':['取拋物線頂點為原點。','矩形長寬可確定拋物線係數。','用矩形高度減拋物線，從左端積分到右端。'],
          'adv9':['設 P=(t,t²)，求切線斜率。','求切線和 x 軸交點，切線下方形成三角形。','拋物線下方面積扣去三角形，令面積=18。'],
          'adv10':['曲線和水平線的交點在 x=t。','左右兩塊分別上減下，積分後相加。','把面積和對 t 微分找最小值。'],
          'adv11':['開口向下且 x=4 離軸較遠，故半徑較小。','代入兩端半徑求 a,b。','截面為圓盤，將半徑平方乘 π 後積分。'],
          'adv12':['把 x=0.3 代入 f，換算百分比。','吉尼係數是圖中面積的兩倍。','從 0 到 1 積分 x-f(x)，再乘 2。']
        }[key]
        return result(None,parts,hints,'')
    raise KeyError(key)
def build(source,seed=0):
    order=int(source['source_order']);key=KEYS[order]; seed=int(seed or 0)
    text,parts,hints,sol=draw(key,seed)
    fixed=key in FIXED_KEYS
    original=seed==0 or fixed
    if original:
        text=source['problem_text']
        sol=source.get('detailed_solution') or sol
    if key=='basic4':
        # Exact conditions are printed in the immutable source figure. Repeat
        # them for readable/accessibility-first student display, not a new problem.
        text = ('數學科辦公室的 WIFI 密碼結合一道數學題目：\n'
                '密碼後三碼為右圖鋪色區域的面積。該區域由兩曲線 '
                + math(r'y=2') + ' 與 ' + math(r'y=x^3-6x^2+2') + ' 所圍成。\n'
                '試問該 WIFI 密碼的後三碼為何？')
    ungraded=key in PROOF_KEYS
    answer={p['key']:p['answer'] for p in parts} or {'reference':'自學'}
    contract=dict(answer_type='multi_part',checker_key=SOURCE_CHECKER,parts=parts,presentation_mode='multi_part')
    figures=list(source.get('figures') or []) if original else []
    q=dict(question_text=text,question=text,correct_answer=answer,answer=answer,answer_contract=contract,answer_type='multi_part',checker=SOURCE_CHECKER,checker_key=SOURCE_CHECKER,presentation_mode='multi_part',hints=hints,tutor_hints=hints,handwriting_hints=hints,part_hints=hints,handwriting_allowed=True,auto_graded=not ungraded,graded=not ungraded,records_skill_mastery=order<=LAST_LEARNING_ORDER and not ungraded,chapter_assessment=order>LAST_LEARNING_ORDER,assessment_total_score=False if order>LAST_LEARNING_ORDER else None,question_layout='general_high_multipart',variation_available=not fixed,generator_mode='original_fallback' if fixed else 'generated',original_retention_reason='題目依賴教材原圖，保留原題與原圖。' if fixed else None,explanation=sol,detailed_solution=sol,reference_solution=sol,source_id=source.get('id'),textbook_example_id=source.get('id'),source_order=order,builder_key=key,skill_id=source.get('skill_id'),seed=seed,variant=not original,fixed_source=fixed,fixed_original=fixed,drawing_question=False,source_contract_version=CONTRACT_VERSION,handwriting={'enabled':True,'fields':[p['key'] for p in parts if p.get('handwriting')]},figures=figures,image_assets=figures)
    if any(p['checker']=='number_list' for p in parts):q['answer_instruction']='若有多個值，請全部填寫，以逗號分隔。'
    if key in CONCEPT_KEYS:q['answer_instruction']='正確請選○，錯誤請選×。'
    if key=='adv13':q['answer_instruction']='選出所有正確選項。'
    if figures:
        q['image_url']=figures[0].get('url') or figures[0].get('path')
        q['visual_spec']=dict(kind='image',usage='practice_scratchpad_background',placement='stem_with_handwriting',handwriting_allowed=True,count=len(figures),option_figure=False,background_separate_from_ink=True)
    else:q['visual_spec']=dict(kind='handwriting',handwriting_allowed=True,placement='handwriting')
    return q
