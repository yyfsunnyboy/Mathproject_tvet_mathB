"""Private candidate-only adapter; no textbook original text, no unrestricted code."""
from pathlib import Path
import json,sys
from random import SystemRandom
from fractions import Fraction
from . import chapter1_13_generators as _source
BINDINGS={'junior_kx_wb_3up_13_b01': {'operation_id': 'junior_kx_wb_3up_13_b01', 'source_anchor_id': 'kx115-wb-3up-1-3-section_basic-001', 'component_id': 'kx115-wb-3up-1-3-section_basic-001', 'skill_id': 'jh_數學3上_ScalingFigures', 'owner_section': '13'}, 'junior_kx_wb_3up_13_b02': {'operation_id': 'junior_kx_wb_3up_13_b02', 'source_anchor_id': 'kx115-wb-3up-1-3-section_basic-002', 'component_id': 'kx115-wb-3up-1-3-section_basic-002', 'skill_id': 'jh_數學3上_SimilarPolygons', 'owner_section': '13'}, 'junior_kx_wb_3up_13_b03': {'operation_id': 'junior_kx_wb_3up_13_b03', 'source_anchor_id': 'kx115-wb-3up-1-3-section_basic-003', 'component_id': 'kx115-wb-3up-1-3-section_basic-003', 'skill_id': 'jh_數學3上_SimilarPolygons', 'owner_section': '13'}, 'junior_kx_wb_3up_13_b04': {'operation_id': 'junior_kx_wb_3up_13_b04', 'source_anchor_id': 'kx115-wb-3up-1-3-section_basic-004', 'component_id': 'kx115-wb-3up-1-3-section_basic-004', 'skill_id': 'jh_數學3上_SimilarPolygons', 'owner_section': '13'}, 'junior_kx_wb_3up_13_b05a': {'operation_id': 'junior_kx_wb_3up_13_b05a', 'source_anchor_id': 'kx115-wb-3up-1-3-section_basic-005', 'component_id': 'kx115-wb-3up-1-3-section_basic-005-p01', 'skill_id': 'jh_數學3上_TriangleSimilarityProperties', 'owner_section': '13'}, 'junior_kx_wb_3up_13_b05b': {'operation_id': 'junior_kx_wb_3up_13_b05b', 'source_anchor_id': 'kx115-wb-3up-1-3-section_basic-005', 'component_id': 'kx115-wb-3up-1-3-section_basic-005-p02', 'skill_id': 'jh_數學3上_TriangleSimilarityProperties', 'owner_section': '13'}, 'junior_kx_wb_3up_13_b06': {'operation_id': 'junior_kx_wb_3up_13_b06', 'source_anchor_id': 'kx115-wb-3up-1-3-section_basic-006', 'component_id': 'kx115-wb-3up-1-3-section_basic-006', 'skill_id': 'jh_數學3上_TriangleSimilarityProperties', 'owner_section': '13'}, 'junior_kx_wb_3up_13_b07': {'operation_id': 'junior_kx_wb_3up_13_b07', 'source_anchor_id': 'kx115-wb-3up-1-3-section_basic-007', 'component_id': 'kx115-wb-3up-1-3-section_basic-007', 'skill_id': 'jh_數學3上_TriangleSimilarityProperties', 'owner_section': '13'}, 'junior_kx_wb_3up_13_b08': {'operation_id': 'junior_kx_wb_3up_13_b08', 'source_anchor_id': 'kx115-wb-3up-1-3-section_basic-008', 'component_id': 'kx115-wb-3up-1-3-section_basic-008', 'skill_id': 'jh_數學3上_TriangleSimilarityProperties', 'owner_section': '13'}, 'junior_kx_wb_3up_13_m01': {'operation_id': 'junior_kx_wb_3up_13_m01', 'source_anchor_id': 'kx115-wb-3up-1-3-section_mastery-001', 'component_id': 'kx115-wb-3up-1-3-section_mastery-001', 'skill_id': 'jh_數學3上_ScalingFigures', 'owner_section': '13'}, 'junior_kx_wb_3up_13_m02': {'operation_id': 'junior_kx_wb_3up_13_m02', 'source_anchor_id': 'kx115-wb-3up-1-3-section_mastery-002', 'component_id': 'kx115-wb-3up-1-3-section_mastery-002', 'skill_id': 'jh_數學3上_TriangleSimilarityProperties', 'owner_section': '13'}, 'junior_kx_wb_3up_ch1_c04': {'operation_id': 'junior_kx_wb_3up_ch1_c04', 'source_anchor_id': 'kx115-wb-3up-1-C-concept_check-004', 'component_id': 'kx115-wb-3up-1-C-concept_check-004', 'skill_id': 'jh_數學3上_ScalingFigures', 'owner_section': '13'}, 'junior_kx_wb_3up_ch1_u02': {'operation_id': 'junior_kx_wb_3up_ch1_u02', 'source_anchor_id': 'kx115-wb-3up-1-C-concept_understanding-002', 'component_id': 'kx115-wb-3up-1-C-concept_understanding-002', 'skill_id': 'jh_數學3上_SimilarPolygons', 'owner_section': '13'}, 'junior_kx_wb_3up_ch1_u03': {'operation_id': 'junior_kx_wb_3up_ch1_u03', 'source_anchor_id': 'kx115-wb-3up-1-C-concept_understanding-003', 'component_id': 'kx115-wb-3up-1-C-concept_understanding-003', 'skill_id': 'jh_數學3上_TriangleSimilarityProperties', 'owner_section': '13'}, 'junior_kx_wb_3up_ch1_u04': {'operation_id': 'junior_kx_wb_3up_ch1_u04', 'source_anchor_id': 'kx115-wb-3up-1-C-concept_understanding-004', 'component_id': 'kx115-wb-3up-1-C-concept_understanding-004', 'skill_id': 'jh_數學3上_SimilarPolygons', 'owner_section': '13'}, 'junior_kx_wb_3up_ch1_u05': {'operation_id': 'junior_kx_wb_3up_ch1_u05', 'source_anchor_id': 'kx115-wb-3up-1-C-concept_understanding-005', 'component_id': 'kx115-wb-3up-1-C-concept_understanding-005', 'skill_id': 'jh_數學3上_TriangleSimilarityProperties', 'owner_section': '13'}, 'junior_kx_wb_3up_ch1_k01': {'operation_id': 'junior_kx_wb_3up_ch1_k01', 'source_anchor_id': 'kx115-wb-3up-1-C-computation-001', 'component_id': 'kx115-wb-3up-1-C-computation-001', 'skill_id': 'jh_數學3上_ScalingFigures', 'owner_section': '13'}, 'junior_kx_wb_3up_ch1_k04': {'operation_id': 'junior_kx_wb_3up_ch1_k04', 'source_anchor_id': 'kx115-wb-3up-1-C-computation-004', 'component_id': 'kx115-wb-3up-1-C-computation-004', 'skill_id': 'jh_數學3上_TriangleSimilarityProperties', 'owner_section': '13'}, 'junior_kx_wb_3up_ch1_l01': {'operation_id': 'junior_kx_wb_3up_ch1_l01', 'source_anchor_id': 'kx115-wb-3up-1-C-literacy-001', 'component_id': 'kx115-wb-3up-1-C-literacy-001', 'skill_id': 'jh_數學3上_ScalingFigures', 'owner_section': '13'}}
def source(owner):
    if owner!='13': raise KeyError(owner)
    return _source
def generate(op,seed):
    row=BINDINGS[op];kind=op.removeprefix('junior_kx_wb_3up_');q=source(str(row.get('generation_owner',row['owner_section']))).generate(kind,seed);stem=q['stem'];a=q['answer'];mode=q['answer_mode']
    if kind=='13_b03':stem=stem.replace('答案以字母連寫,如 ACE','請勾選全部正確選項')
    if kind in ('13_b01','13_b04','13_b05b','13_b06','13_b07','13_m02','14_b01','14_b02','14_b03','ch1_k01','ch1_k03','ch1_k06','ch1_e01','ch1_l02'):
        stem=stem.replace('整數或最簡分數(如 7/2)','整數、分數或等值小數').replace('整數或最簡分數','整數、分數或等值小數')
    if kind in ('12_m01','14_b08','14_m02'):mode='simplest_radical'
    if kind=='14_b08':stem=stem.replace('（最簡根式，如 12+4*sqrt(2)+4*sqrt(3)）','（最簡根式）')
    if kind=='14_m02':stem=stem.replace('（最簡根式，如 -9/4+9*sqrt(3)/4）','（最簡根式）')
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
        if m in ('number','numeric','rational'):
            part['label']=part['label'].replace('整數或最簡分數','整數、分數或等值小數')
            checker,eq='rational_checker','numeric_exact';part['input_type']='math_expression';value=str(Fraction(str(value)))
        elif m=='simplest_fraction':
            checker,eq='simplest_fraction_checker','simplest_fraction_exact';part['input_type']='math_expression';value=str(Fraction(str(value)))
        elif m in ('ratio','simplest_ratio','ratio_value'):
            checker,eq='text_short_checker','normalized_string';part.update(required_form='junior_simplest_integer_ratio',input_type='math_expression')
            if isinstance(value,(list,tuple)):value=':'.join(map(str,value))
            value=str(value).replace('：',':')
            assert len(value.split(':')) in (2,3)
        elif m in ('expression','simplest_radical'):
            checker,eq='expression_equivalence_checker','algebraic_equivalent';part.update(input_type='math_expression')
            if m=='simplest_radical' or kind=='14_b07':
                part['required_form']='simplest_radical'
                part['label']={'area':'面積（最簡根式）','perimeter':'周長（最簡根式）'}.get(key,part['label'])
            value=str(value)
        elif m in ('yes_no','single_choice'):
            checker,eq='text_short_checker','normalized_string';part.update(input_type='select',choices=field.get('choices') or [dict(label='A',value='A',text='正確'),dict(label='B',value='B',text='錯誤')])
        elif m=='multi_choice':
            checker,eq='text_short_checker','normalized_string'
            choices=q['choices'];labels=[c['label'] for c in choices]
            assert len(labels)==len(set(labels)) and set(a)<=set(labels) and len(set(a))==len(a)
            part.update(required_form='junior_option_label_set',input_type='multi_select',choices=[dict(label=c['label'],value=c['label'],text=c['text']) for c in choices])
            value=','.join(a)
        else:raise ValueError((kind,m))
        part.update(checker=checker,checker_key=checker,equivalence_type=eq);parts.append(part);answers[key]=str(value)
    if mode=='multi_field':
        for f in q['fields']:add(f,a[f['key']])
    elif mode=='multi_choice':add({'key':'part_1','label':'請勾選所有正確選項','mode':mode},a)
    elif mode in ('number','numeric','rational','simplest_fraction','ratio','simplest_ratio','expression','simplest_radical'):
        add({'key':'part_1','label':'答案','mode':mode},a)
    else:raise ValueError((kind,mode))
    result.update(answer_type='multi_part',presentation_mode='multiple_inputs',answer=answers,correct_answer=answers,answer_contract={'answer_type':'multi_part','checker':'multi_part_answer_checker','parts':parts})
    return result
def build(*,seed,domain_operation,constraints=None):
    if constraints:raise ValueError('unsupported constraints')
    if seed is None:seed=SystemRandom().getrandbits(32)
    q=generate(domain_operation,seed)
    return dict(domain_operation=domain_operation,seed=seed,source_anchor_id=q['component_id'],answer=q['correct_answer'],givens=q['metadata']['givens'],validation_facts={'scope':'workbook/3up/chapter1'})
def validate(matrix):
    try:return matrix==build(seed=matrix['seed'],domain_operation=matrix['domain_operation'])
    except (KeyError,ValueError,TypeError):return False
def adapt(matrix,*,domain_operation,**kwargs):
    if matrix.get('domain_operation')!=domain_operation or not validate(matrix):raise ValueError('invalid workbook matrix')
    return generate(domain_operation,matrix['seed'])
