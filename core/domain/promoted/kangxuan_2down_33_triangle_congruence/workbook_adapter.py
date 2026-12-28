"""Private candidate-only adapter; no textbook original text, no unrestricted code."""
from pathlib import Path
import json,sys
from random import SystemRandom
from fractions import Fraction
from . import chapter3_33_generators as _source
from . import chapter3_35_generators as _cross
BINDINGS={'junior_kx_wb_2down_33_b01': {'operation_id': 'junior_kx_wb_2down_33_b01', 'source_anchor_id': 'kx115-wb-2down-3-3-section_basic-001', 'component_id': 'kx115-wb-2down-3-3-section_basic-001', 'skill_id': 'jh_數學2下_PropertiesOfCongruentTriangles', 'owner_section': '33'}, 'junior_kx_wb_2down_33_b02a': {'operation_id': 'junior_kx_wb_2down_33_b02a', 'source_anchor_id': 'kx115-wb-2down-3-3-section_basic-002', 'component_id': 'kx115-wb-2down-3-3-section_basic-002-p01', 'skill_id': 'jh_數學2下_SSSCongruencePostulate', 'owner_section': '33'}, 'junior_kx_wb_2down_33_b02b': {'operation_id': 'junior_kx_wb_2down_33_b02b', 'source_anchor_id': 'kx115-wb-2down-3-3-section_basic-002', 'component_id': 'kx115-wb-2down-3-3-section_basic-002-p02', 'skill_id': 'jh_數學2下_ASACongruencePostulate', 'owner_section': '33'}, 'junior_kx_wb_2down_33_b02c': {'operation_id': 'junior_kx_wb_2down_33_b02c', 'source_anchor_id': 'kx115-wb-2down-3-3-section_basic-002', 'component_id': 'kx115-wb-2down-3-3-section_basic-002-p03', 'skill_id': 'jh_數學2下_AASCongruenceTheorem', 'owner_section': '33'}, 'junior_kx_wb_2down_33_b02d': {'operation_id': 'junior_kx_wb_2down_33_b02d', 'source_anchor_id': 'kx115-wb-2down-3-3-section_basic-002', 'component_id': 'kx115-wb-2down-3-3-section_basic-002-p04', 'skill_id': 'jh_數學2下_SASCongruencePostulate', 'owner_section': '33'}, 'junior_kx_wb_2down_33_b02e': {'operation_id': 'junior_kx_wb_2down_33_b02e', 'source_anchor_id': 'kx115-wb-2down-3-3-section_basic-002', 'component_id': 'kx115-wb-2down-3-3-section_basic-002-p05', 'skill_id': 'jh_數學2下_SASCongruencePostulate', 'owner_section': '33'}, 'junior_kx_wb_2down_33_b02f': {'operation_id': 'junior_kx_wb_2down_33_b02f', 'source_anchor_id': 'kx115-wb-2down-3-3-section_basic-002', 'component_id': 'kx115-wb-2down-3-3-section_basic-002-p06', 'skill_id': 'jh_數學2下_RHSCongruencePostulate', 'owner_section': '33'}, 'junior_kx_wb_2down_33_b03': {'operation_id': 'junior_kx_wb_2down_33_b03', 'source_anchor_id': 'kx115-wb-2down-3-3-section_basic-003', 'component_id': 'kx115-wb-2down-3-3-section_basic-003', 'skill_id': 'jh_數學2下_SASCongruencePostulate', 'owner_section': '33'}, 'junior_kx_wb_2down_33_b04a': {'operation_id': 'junior_kx_wb_2down_33_b04a', 'source_anchor_id': 'kx115-wb-2down-3-3-section_basic-004', 'component_id': 'kx115-wb-2down-3-3-section_basic-004-p01', 'skill_id': 'jh_數學2下_RHSCongruencePostulate', 'owner_section': '33'}, 'junior_kx_wb_2down_33_b04b': {'operation_id': 'junior_kx_wb_2down_33_b04b', 'source_anchor_id': 'kx115-wb-2down-3-3-section_basic-004', 'component_id': 'kx115-wb-2down-3-3-section_basic-004-p02', 'skill_id': 'jh_數學2下_ApplicationsOfTriangleCongruence', 'owner_section': '33'}, 'junior_kx_wb_2down_33_b05a': {'operation_id': 'junior_kx_wb_2down_33_b05a', 'source_anchor_id': 'kx115-wb-2down-3-3-section_basic-005', 'component_id': 'kx115-wb-2down-3-3-section_basic-005-p01', 'skill_id': 'jh_數學2下_SSSCongruencePostulate', 'owner_section': '33'}, 'junior_kx_wb_2down_33_b05b': {'operation_id': 'junior_kx_wb_2down_33_b05b', 'source_anchor_id': 'kx115-wb-2down-3-3-section_basic-005', 'component_id': 'kx115-wb-2down-3-3-section_basic-005-p02', 'skill_id': 'jh_數學2下_ApplicationsOfTriangleCongruence', 'owner_section': '33'}, 'junior_kx_wb_2down_33_b06a': {'operation_id': 'junior_kx_wb_2down_33_b06a', 'source_anchor_id': 'kx115-wb-2down-3-3-section_basic-006', 'component_id': 'kx115-wb-2down-3-3-section_basic-006-p01', 'skill_id': 'jh_數學2下_ApplicationsOfTriangleCongruence', 'owner_section': '33'}, 'junior_kx_wb_2down_33_b06b': {'operation_id': 'junior_kx_wb_2down_33_b06b', 'source_anchor_id': 'kx115-wb-2down-3-3-section_basic-006', 'component_id': 'kx115-wb-2down-3-3-section_basic-006-p02', 'skill_id': 'jh_數學2下_AASCongruenceTheorem', 'owner_section': '33'}, 'junior_kx_wb_2down_33_m01a': {'operation_id': 'junior_kx_wb_2down_33_m01a', 'source_anchor_id': 'kx115-wb-2down-3-3-section_mastery-001', 'component_id': 'kx115-wb-2down-3-3-section_mastery-001-p01', 'skill_id': 'jh_數學2下_ApplicationsOfTriangleCongruence', 'owner_section': '33'}, 'junior_kx_wb_2down_33_m01b': {'operation_id': 'junior_kx_wb_2down_33_m01b', 'source_anchor_id': 'kx115-wb-2down-3-3-section_mastery-001', 'component_id': 'kx115-wb-2down-3-3-section_mastery-001-p02', 'skill_id': 'jh_數學2下_ASACongruencePostulate', 'owner_section': '33'}, 'junior_kx_wb_2down_33_m01c': {'operation_id': 'junior_kx_wb_2down_33_m01c', 'source_anchor_id': 'kx115-wb-2down-3-3-section_mastery-001', 'component_id': 'kx115-wb-2down-3-3-section_mastery-001-p03', 'skill_id': 'jh_數學2下_ApplicationsOfTriangleCongruence', 'owner_section': '33'}, 'junior_kx_wb_2down_33_m02a': {'operation_id': 'junior_kx_wb_2down_33_m02a', 'source_anchor_id': 'kx115-wb-2down-3-3-section_mastery-002', 'component_id': 'kx115-wb-2down-3-3-section_mastery-002-p01', 'skill_id': 'jh_數學2下_AASCongruenceTheorem', 'owner_section': '33'}, 'junior_kx_wb_2down_33_m02b': {'operation_id': 'junior_kx_wb_2down_33_m02b', 'source_anchor_id': 'kx115-wb-2down-3-3-section_mastery-002', 'component_id': 'kx115-wb-2down-3-3-section_mastery-002-p02', 'skill_id': 'jh_數學2下_ApplicationsOfTriangleCongruence', 'owner_section': '33'}, 'junior_kx_wb_2down_35_m01a': {'operation_id': 'junior_kx_wb_2down_35_m01a', 'source_anchor_id': 'kx115-wb-2down-3-5-section_mastery-001', 'component_id': 'kx115-wb-2down-3-5-section_mastery-001-p01', 'skill_id': 'jh_數學2下_SASCongruencePostulate', 'owner_section': '33', 'generation_owner': 35}, 'junior_kx_wb_2down_ch3_c02': {'operation_id': 'junior_kx_wb_2down_ch3_c02', 'source_anchor_id': 'kx115-wb-2down-3-C-concept_check-002', 'component_id': 'kx115-wb-2down-3-C-concept_check-002', 'skill_id': 'jh_數學2下_MeaningOfCongruentTriangles', 'owner_section': '33'}, 'junior_kx_wb_2down_ch3_c03': {'operation_id': 'junior_kx_wb_2down_ch3_c03', 'source_anchor_id': 'kx115-wb-2down-3-C-concept_check-003', 'component_id': 'kx115-wb-2down-3-C-concept_check-003', 'skill_id': 'jh_數學2下_MeaningOfCongruentTriangles', 'owner_section': '33'}, 'junior_kx_wb_2down_ch3_c04': {'operation_id': 'junior_kx_wb_2down_ch3_c04', 'source_anchor_id': 'kx115-wb-2down-3-C-concept_check-004', 'component_id': 'kx115-wb-2down-3-C-concept_check-004', 'skill_id': 'jh_數學2下_AASCongruenceTheorem', 'owner_section': '33'}, 'junior_kx_wb_2down_ch3_c05': {'operation_id': 'junior_kx_wb_2down_ch3_c05', 'source_anchor_id': 'kx115-wb-2down-3-C-concept_check-005', 'component_id': 'kx115-wb-2down-3-C-concept_check-005', 'skill_id': 'jh_數學2下_SASCongruencePostulate', 'owner_section': '33'}, 'junior_kx_wb_2down_ch3_u01': {'operation_id': 'junior_kx_wb_2down_ch3_u01', 'source_anchor_id': 'kx115-wb-2down-3-C-concept_understanding-001', 'component_id': 'kx115-wb-2down-3-C-concept_understanding-001', 'skill_id': 'jh_數學2下_RHSCongruencePostulate', 'owner_section': '33'}, 'junior_kx_wb_2down_ch3_k04': {'operation_id': 'junior_kx_wb_2down_ch3_k04', 'source_anchor_id': 'kx115-wb-2down-3-C-computation-004', 'component_id': 'kx115-wb-2down-3-C-computation-004', 'skill_id': 'jh_數學2下_ApplicationsOfTriangleCongruence', 'owner_section': '33'}, 'junior_kx_wb_2down_ch3_k06': {'operation_id': 'junior_kx_wb_2down_ch3_k06', 'source_anchor_id': 'kx115-wb-2down-3-C-computation-006', 'component_id': 'kx115-wb-2down-3-C-computation-006', 'skill_id': 'jh_數學2下_ApplicationsOfTriangleCongruence', 'owner_section': '33'}, 'junior_kx_wb_2down_ch3_l01': {'operation_id': 'junior_kx_wb_2down_ch3_l01', 'source_anchor_id': 'kx115-wb-2down-3-C-literacy-001', 'component_id': 'kx115-wb-2down-3-C-literacy-001', 'skill_id': 'jh_數學2下_SASCongruencePostulate', 'owner_section': '33'}}
def source(owner):
    if owner=='35': return _cross
    if owner!='33': raise KeyError(owner)
    return _source
def generate(op,seed):
    row=BINDINGS[op];kind=op.removeprefix('junior_kx_wb_2down_');q=source(str(row.get('generation_owner',row['owner_section']))).generate(kind,seed);stem=q['stem'];a=q['answer'];mode=q['answer_mode']
    if kind in ('32_m02b','34_b03','ch3_k04'):mode='simplest_radical'
    if kind=='34_m01b':mode='simplest_fraction'
    if kind in ('33_b02a','33_b02b','33_b02c','33_b02d','33_b02e','33_b02f','33_b03','33_b04a','33_b05a','33_b06b','33_m01b','33_m02a','ch3_l01'):
        stem=stem.replace('應使用哪一個全等性質？','依已知條件，最直接使用哪一個全等性質（不另外求其他邊長或角度）？')
    result=dict(question=stem,question_text=stem,component_id=row['component_id'],source_anchor_id=row['component_id'],problem_type_id=op,skill_id=row['skill_id'],source_kind='assessment',variation_available=True,graded=True,handwriting_allowed=True,reference_solution=q.get('reference_steps',[]),metadata={'givens':q['givens']})
    diagrams=q.get('diagram') or []
    if isinstance(diagrams,(str,dict)):diagrams=[diagrams]
    if diagrams:
        from core.junior_generated_visual import data_url
        result['image_base64']=data_url([{'svg':v} if isinstance(v,str) else v for v in diagrams]);result['visual_spec']={'kind':'image','placement':'stem','handwriting_allowed':True}
    if q.get('table_data'):
        t=q['table_data'];result['table_data']={'interaction_mode':'readonly','headers':t.get('headers',t.get('header',[])),'rows':[[str(v) if v is not None else '？' for v in rr] for rr in t['rows']]}
    if mode in ('single_choice','yes_no','true_false'):
        choices=q.get('choices') or [{'label':'A','text':'正確'},{'label':'B','text':'錯誤'}]
        choices=[{'label':c.get('key',c.get('label')),'text':c.get('text',c.get('label'))} for c in choices]
        if isinstance(a,bool):a='A' if a else 'B'
        assert a in {c['label'] for c in choices} and len({c['text'] for c in choices})==len(choices)
        result.update(answer_type='single_choice',presentation_mode='single_choice',choices=choices,answer=a,correct_answer=a,checker='choice_label_checker',equivalence='choice_label',answer_contract={'answer_type':'single_choice','checker':'choice_label_checker'})
        return result
    parts=[];answers={}
    def add(field,value):
        key=field['key'];m=field['mode'];part={'key':key,'label':field.get('label',key)}
        if m in ('numeric','number','rational'):checker,eq='rational_checker','numeric_exact';part['input_type']='math_expression';value=str(Fraction(str(value)))
        elif m=='simplest_fraction':
            checker,eq='simplest_fraction_checker','simplest_fraction_exact';part['input_type']='math_expression';value=str(Fraction(str(value)))
        elif m=='line_draw':
            checker,eq='linear_solution_pairs_checker','distinct_linear_solution_pairs'
            aa,bb,cc=(Fraction(value[k]) for k in ('a','b','c'));assert aa or bb
            view=value['axis_range'];lo,hi,bot,top=(view[k] for k in ('x_min','x_max','y_min','y_max'))
            ys=Fraction(value.get('y_step','1'));assert ys in (Fraction(1),Fraction(1,2))
            assert all(type(v)==int for v in (lo,hi,bot,top)) and lo<hi and bot<top and hi-lo<=24 and top-bot<=24
            if ys==Fraction(1,2):assert kind=='21_b06b' and aa==0 and top-bot<=16
            steps=int((top-bot)/ys);points=[(x,Fraction(bot)+j*ys) for x in range(lo,hi+1) for j in range(steps+1) if aa*x+bb*(Fraction(bot)+j*ys)==cc]
            assert len(points)>=2
            first,last=points[0],points[-1];assert max(abs(first[0]-last[0]),abs(first[1]-last[1]))>=2
            part.update(input_type='canvas',canvas={'axis_range':view,'junior_exact_line':True,**({'junior_half_y':True} if ys==Fraction(1,2) else {})},equation={'a':str(aa),'b':str(bb),'c':str(cc)},count=2)
            value=','.join(f'({x},{float(y) if y.denominator==2 else y})' for x,y in (first,last))
        elif m in ('expression','polynomial','ordered_ascending','ordered_descending','fully_factorized','quadratic_roots','simplest_radical'):
            checker,eq='expression_equivalence_checker','algebraic_equivalent';part['input_type']='math_expression'
            if m in ('ordered_ascending','ordered_descending'):part['required_form']='junior_polynomial_'+m.removeprefix('ordered_')
            elif m=='fully_factorized':part['required_form']='fully_factorized'
            elif m=='simplest_radical':part['required_form']='simplest_radical'
            elif m=='quadratic_roots':part.update(required_form='junior_quadratic_root_set',input_type='math_expression')
            # Explicit order only for the corresponding assessed skill; equivalent simplified expressions accepted elsewhere.
            value=str(value)
        elif m in ('set','solution_set'):
            checker,eq='solution_set_checker','unordered_solution_set';part.update(solution_members='exact_rational',reject_duplicate_members=True,input_type='text');value=','.join(map(str,value)) if isinstance(value,(list,tuple)) else str(value)
        else:raise ValueError((kind,m))
        part.update(checker=checker,checker_key=checker,equivalence_type=eq);parts.append(part);answers[key]=str(value)
    if mode=='multi_field':
        for f in q['fields']:add(f,a[f['key']])
    elif mode in ('number','numeric','rational','expression','polynomial','ordered_ascending','ordered_descending','fully_factorized','quadratic_roots','simplest_radical','simplest_fraction','set','solution_set'):
        add((q.get('fields') or [{'key':'part_1','label':'答案（所有可能值以逗號分隔）' if mode=='set' else '答案','mode':mode}])[0],a)
    else:raise ValueError((kind,mode))
    result.update(answer_type='multi_part',presentation_mode='multiple_inputs',answer=answers,correct_answer=answers,answer_contract={'answer_type':'multi_part','checker':'multi_part_answer_checker','parts':parts})
    return result
def build(*,seed,domain_operation,constraints=None):
    if constraints:raise ValueError('unsupported constraints')
    if seed is None:seed=SystemRandom().getrandbits(32)
    q=generate(domain_operation,seed)
    return dict(domain_operation=domain_operation,seed=seed,source_anchor_id=q['component_id'],answer=q['correct_answer'],givens=q['metadata']['givens'],validation_facts={'scope':'workbook/2down/chapter3'})
def validate(matrix):
    try:return matrix==build(seed=matrix['seed'],domain_operation=matrix['domain_operation'])
    except (KeyError,ValueError,TypeError):return False
def adapt(matrix,*,domain_operation,**kwargs):
    if matrix.get('domain_operation')!=domain_operation or not validate(matrix):raise ValueError('invalid workbook matrix')
    return generate(domain_operation,matrix['seed'])
