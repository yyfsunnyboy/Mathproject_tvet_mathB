"""Private candidate-only adapter; no textbook original text, no unrestricted code."""
from pathlib import Path
import json,sys
from random import SystemRandom
from fractions import Fraction
from . import chapter4_42_generators as _source
BINDINGS={'junior_kx_wb_2down_42_b01': {'operation_id': 'junior_kx_wb_2down_42_b01', 'source_anchor_id': 'kx115-wb-2down-4-2-section_basic-001', 'component_id': 'kx115-wb-2down-4-2-section_basic-001', 'skill_id': 'jh_數學2下_MeaningAndPropertiesOfParallelogram', 'owner_section': '42'}, 'junior_kx_wb_2down_42_b02': {'operation_id': 'junior_kx_wb_2down_42_b02', 'source_anchor_id': 'kx115-wb-2down-4-2-section_basic-002', 'component_id': 'kx115-wb-2down-4-2-section_basic-002', 'skill_id': 'jh_數學2下_MeaningAndPropertiesOfParallelogram', 'owner_section': '42'}, 'junior_kx_wb_2down_42_b03': {'operation_id': 'junior_kx_wb_2down_42_b03', 'source_anchor_id': 'kx115-wb-2down-4-2-section_basic-003', 'component_id': 'kx115-wb-2down-4-2-section_basic-003', 'skill_id': 'jh_數學2下_MeaningAndPropertiesOfParallelogram', 'owner_section': '42'}, 'junior_kx_wb_2down_42_b04': {'operation_id': 'junior_kx_wb_2down_42_b04', 'source_anchor_id': 'kx115-wb-2down-4-2-section_basic-004', 'component_id': 'kx115-wb-2down-4-2-section_basic-004', 'skill_id': 'jh_數學2下_MeaningAndPropertiesOfParallelogram', 'owner_section': '42'}, 'junior_kx_wb_2down_42_b05': {'operation_id': 'junior_kx_wb_2down_42_b05', 'source_anchor_id': 'kx115-wb-2down-4-2-section_basic-005', 'component_id': 'kx115-wb-2down-4-2-section_basic-005', 'skill_id': 'jh_數學2下_IdentificationAndConstructionOfParallelogram', 'owner_section': '42'}, 'junior_kx_wb_2down_42_b06': {'operation_id': 'junior_kx_wb_2down_42_b06', 'source_anchor_id': 'kx115-wb-2down-4-2-section_basic-006', 'component_id': 'kx115-wb-2down-4-2-section_basic-006', 'skill_id': 'jh_數學2下_IdentificationAndConstructionOfParallelogram', 'owner_section': '42'}, 'junior_kx_wb_2down_42_m01': {'operation_id': 'junior_kx_wb_2down_42_m01', 'source_anchor_id': 'kx115-wb-2down-4-2-section_mastery-001', 'component_id': 'kx115-wb-2down-4-2-section_mastery-001', 'skill_id': 'jh_數學2下_MeaningAndPropertiesOfParallelogram', 'owner_section': '42'}, 'junior_kx_wb_2down_42_m02': {'operation_id': 'junior_kx_wb_2down_42_m02', 'source_anchor_id': 'kx115-wb-2down-4-2-section_mastery-002', 'component_id': 'kx115-wb-2down-4-2-section_mastery-002', 'skill_id': 'jh_數學2下_MeaningAndPropertiesOfParallelogram', 'owner_section': '42'}, 'junior_kx_wb_2down_ch4_c04': {'operation_id': 'junior_kx_wb_2down_ch4_c04', 'source_anchor_id': 'kx115-wb-2down-4-C-concept_check-004', 'component_id': 'kx115-wb-2down-4-C-concept_check-004', 'skill_id': 'jh_數學2下_MeaningAndPropertiesOfParallelogram', 'owner_section': '42'}, 'junior_kx_wb_2down_ch4_c05': {'operation_id': 'junior_kx_wb_2down_ch4_c05', 'source_anchor_id': 'kx115-wb-2down-4-C-concept_check-005', 'component_id': 'kx115-wb-2down-4-C-concept_check-005', 'skill_id': 'jh_數學2下_MeaningAndPropertiesOfParallelogram', 'owner_section': '42'}, 'junior_kx_wb_2down_ch4_c06': {'operation_id': 'junior_kx_wb_2down_ch4_c06', 'source_anchor_id': 'kx115-wb-2down-4-C-concept_check-006', 'component_id': 'kx115-wb-2down-4-C-concept_check-006', 'skill_id': 'jh_數學2下_IdentificationAndConstructionOfParallelogram', 'owner_section': '42'}, 'junior_kx_wb_2down_ch4_u02': {'operation_id': 'junior_kx_wb_2down_ch4_u02', 'source_anchor_id': 'kx115-wb-2down-4-C-concept_understanding-002', 'component_id': 'kx115-wb-2down-4-C-concept_understanding-002', 'skill_id': 'jh_數學2下_MeaningAndPropertiesOfParallelogram', 'owner_section': '42'}, 'junior_kx_wb_2down_ch4_u03': {'operation_id': 'junior_kx_wb_2down_ch4_u03', 'source_anchor_id': 'kx115-wb-2down-4-C-concept_understanding-003', 'component_id': 'kx115-wb-2down-4-C-concept_understanding-003', 'skill_id': 'jh_數學2下_IdentificationAndConstructionOfParallelogram', 'owner_section': '42'}, 'junior_kx_wb_2down_ch4_u04': {'operation_id': 'junior_kx_wb_2down_ch4_u04', 'source_anchor_id': 'kx115-wb-2down-4-C-concept_understanding-004', 'component_id': 'kx115-wb-2down-4-C-concept_understanding-004', 'skill_id': 'jh_數學2下_MeaningAndPropertiesOfParallelogram', 'owner_section': '42'}, 'junior_kx_wb_2down_ch4_e01': {'operation_id': 'junior_kx_wb_2down_ch4_e01', 'source_anchor_id': 'kx115-wb-2down-4-C-exam_variant-001', 'component_id': 'kx115-wb-2down-4-C-exam_variant-001', 'skill_id': 'jh_數學2下_MeaningAndPropertiesOfParallelogram', 'owner_section': '42'}, 'junior_kx_wb_2down_ch4_l01': {'operation_id': 'junior_kx_wb_2down_ch4_l01', 'source_anchor_id': 'kx115-wb-2down-4-C-literacy-001', 'component_id': 'kx115-wb-2down-4-C-literacy-001', 'skill_id': 'jh_數學2下_MeaningAndPropertiesOfParallelogram', 'owner_section': '42'}, 'junior_kx_wb_2down_ch4_l02': {'operation_id': 'junior_kx_wb_2down_ch4_l02', 'source_anchor_id': 'kx115-wb-2down-4-C-literacy-002', 'component_id': 'kx115-wb-2down-4-C-literacy-002', 'skill_id': 'jh_數學2下_MeaningAndPropertiesOfParallelogram', 'owner_section': '42'}}
def source(owner):
    if owner!='42': raise KeyError(owner)
    return _source
def generate(op,seed):
    row=BINDINGS[op];kind=op.removeprefix('junior_kx_wb_2down_');q=source(str(row.get('generation_owner',row['owner_section']))).generate(kind,seed);stem=q['stem'];a=q['answer'];mode=q['answer_mode']
    if kind=='43_b06':mode='simplest_fraction'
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
            checker,eq='rational_checker','numeric_exact';part['input_type']='math_expression';value=str(Fraction(str(value)))
        elif m=='simplest_fraction':
            checker,eq='simplest_fraction_checker','simplest_fraction_exact';part['input_type']='math_expression';value=str(Fraction(str(value)))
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
    elif mode in ('number','numeric','rational','simplest_fraction'):
        add({'key':'part_1','label':'答案','mode':mode},a)
    else:raise ValueError((kind,mode))
    result.update(answer_type='multi_part',presentation_mode='multiple_inputs',answer=answers,correct_answer=answers,answer_contract={'answer_type':'multi_part','checker':'multi_part_answer_checker','parts':parts})
    return result
def build(*,seed,domain_operation,constraints=None):
    if constraints:raise ValueError('unsupported constraints')
    if seed is None:seed=SystemRandom().getrandbits(32)
    q=generate(domain_operation,seed)
    return dict(domain_operation=domain_operation,seed=seed,source_anchor_id=q['component_id'],answer=q['correct_answer'],givens=q['metadata']['givens'],validation_facts={'scope':'workbook/2down/chapter4'})
def validate(matrix):
    try:return matrix==build(seed=matrix['seed'],domain_operation=matrix['domain_operation'])
    except (KeyError,ValueError,TypeError):return False
def adapt(matrix,*,domain_operation,**kwargs):
    if matrix.get('domain_operation')!=domain_operation or not validate(matrix):raise ValueError('invalid workbook matrix')
    return generate(domain_operation,matrix['seed'])
