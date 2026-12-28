"""Private candidate-only adapter; no textbook original text, no unrestricted code."""
from pathlib import Path
import json,sys
from random import SystemRandom
from fractions import Fraction
from . import chapter3_32_generators as _source
BINDINGS={'junior_kx_wb_2up_32_b01a': {'operation_id': 'junior_kx_wb_2up_32_b01a', 'source_anchor_id': 'kx115-wb-2up-3-2-section_basic-001', 'component_id': 'kx115-wb-2up-3-2-section_basic-001-p01', 'skill_id': 'jh_數學2上_FactoringQuadraticsWithLeadingCoefficientOne', 'owner_section': '32'}, 'junior_kx_wb_2up_32_b01b': {'operation_id': 'junior_kx_wb_2up_32_b01b', 'source_anchor_id': 'kx115-wb-2up-3-2-section_basic-001', 'component_id': 'kx115-wb-2up-3-2-section_basic-001-p02', 'skill_id': 'jh_數學2上_FactoringQuadraticsWithLeadingCoefficientNotOne', 'owner_section': '32'}, 'junior_kx_wb_2up_32_b02': {'operation_id': 'junior_kx_wb_2up_32_b02', 'source_anchor_id': 'kx115-wb-2up-3-2-section_basic-002', 'component_id': 'kx115-wb-2up-3-2-section_basic-002', 'skill_id': 'jh_數學2上_FactoringQuadraticsWithLeadingCoefficientNotOne', 'owner_section': '32'}, 'junior_kx_wb_2up_32_b03a': {'operation_id': 'junior_kx_wb_2up_32_b03a', 'source_anchor_id': 'kx115-wb-2up-3-2-section_basic-003', 'component_id': 'kx115-wb-2up-3-2-section_basic-003-p01', 'skill_id': 'jh_數學2上_FactoringQuadraticsWithLeadingCoefficientOne', 'owner_section': '32'}, 'junior_kx_wb_2up_32_b03b': {'operation_id': 'junior_kx_wb_2up_32_b03b', 'source_anchor_id': 'kx115-wb-2up-3-2-section_basic-003', 'component_id': 'kx115-wb-2up-3-2-section_basic-003-p02', 'skill_id': 'jh_數學2上_FactoringQuadraticsWithLeadingCoefficientNotOne', 'owner_section': '32'}, 'junior_kx_wb_2up_32_b03c': {'operation_id': 'junior_kx_wb_2up_32_b03c', 'source_anchor_id': 'kx115-wb-2up-3-2-section_basic-003', 'component_id': 'kx115-wb-2up-3-2-section_basic-003-p03', 'skill_id': 'jh_數學2上_FactoringQuadraticsWithLeadingCoefficientNotOne', 'owner_section': '32'}, 'junior_kx_wb_2up_32_b03d': {'operation_id': 'junior_kx_wb_2up_32_b03d', 'source_anchor_id': 'kx115-wb-2up-3-2-section_basic-003', 'component_id': 'kx115-wb-2up-3-2-section_basic-003-p04', 'skill_id': 'jh_數學2上_ComprehensiveApplications_v3', 'owner_section': '32'}, 'junior_kx_wb_2up_32_b04': {'operation_id': 'junior_kx_wb_2up_32_b04', 'source_anchor_id': 'kx115-wb-2up-3-2-section_basic-004', 'component_id': 'kx115-wb-2up-3-2-section_basic-004', 'skill_id': 'jh_數學2上_ComprehensiveApplications_v3', 'owner_section': '32'}, 'junior_kx_wb_2up_32_m01a': {'operation_id': 'junior_kx_wb_2up_32_m01a', 'source_anchor_id': 'kx115-wb-2up-3-2-section_mastery-001', 'component_id': 'kx115-wb-2up-3-2-section_mastery-001-p01', 'skill_id': 'jh_數學2上_FactoringQuadraticsWithLeadingCoefficientNotOne', 'owner_section': '32'}, 'junior_kx_wb_2up_32_m01b': {'operation_id': 'junior_kx_wb_2up_32_m01b', 'source_anchor_id': 'kx115-wb-2up-3-2-section_mastery-001', 'component_id': 'kx115-wb-2up-3-2-section_mastery-001-p02', 'skill_id': 'jh_數學2上_FactoringQuadraticsWithLeadingCoefficientNotOne', 'owner_section': '32'}, 'junior_kx_wb_2up_32_m02': {'operation_id': 'junior_kx_wb_2up_32_m02', 'source_anchor_id': 'kx115-wb-2up-3-2-section_mastery-002', 'component_id': 'kx115-wb-2up-3-2-section_mastery-002', 'skill_id': 'jh_數學2上_ComprehensiveApplications_v3', 'owner_section': '32'}, 'junior_kx_wb_2up_ch3_u02': {'operation_id': 'junior_kx_wb_2up_ch3_u02', 'source_anchor_id': 'kx115-wb-2up-3-C-concept_understanding-002', 'component_id': 'kx115-wb-2up-3-C-concept_understanding-002', 'skill_id': 'jh_數學2上_FactoringQuadraticsWithLeadingCoefficientNotOne', 'owner_section': '32'}, 'junior_kx_wb_2up_ch3_u04': {'operation_id': 'junior_kx_wb_2up_ch3_u04', 'source_anchor_id': 'kx115-wb-2up-3-C-concept_understanding-004', 'component_id': 'kx115-wb-2up-3-C-concept_understanding-004', 'skill_id': 'jh_數學2上_ComprehensiveApplications_v3', 'owner_section': '32'}, 'junior_kx_wb_2up_ch3_u05': {'operation_id': 'junior_kx_wb_2up_ch3_u05', 'source_anchor_id': 'kx115-wb-2up-3-C-concept_understanding-005', 'component_id': 'kx115-wb-2up-3-C-concept_understanding-005', 'skill_id': 'jh_數學2上_FactoringQuadraticsWithLeadingCoefficientNotOne', 'owner_section': '32'}, 'junior_kx_wb_2up_ch3_k02b': {'operation_id': 'junior_kx_wb_2up_ch3_k02b', 'source_anchor_id': 'kx115-wb-2up-3-C-computation-002', 'component_id': 'kx115-wb-2up-3-C-computation-002-p02', 'skill_id': 'jh_數學2上_FactoringQuadraticsWithLeadingCoefficientNotOne', 'owner_section': '32'}, 'junior_kx_wb_2up_ch3_k02c': {'operation_id': 'junior_kx_wb_2up_ch3_k02c', 'source_anchor_id': 'kx115-wb-2up-3-C-computation-002', 'component_id': 'kx115-wb-2up-3-C-computation-002-p03', 'skill_id': 'jh_數學2上_FactoringQuadraticsWithLeadingCoefficientNotOne', 'owner_section': '32'}, 'junior_kx_wb_2up_ch3_k02e': {'operation_id': 'junior_kx_wb_2up_ch3_k02e', 'source_anchor_id': 'kx115-wb-2up-3-C-computation-002', 'component_id': 'kx115-wb-2up-3-C-computation-002-p05', 'skill_id': 'jh_數學2上_ComprehensiveApplications_v3', 'owner_section': '32'}, 'junior_kx_wb_2up_ch3_e01': {'operation_id': 'junior_kx_wb_2up_ch3_e01', 'source_anchor_id': 'kx115-wb-2up-3-C-exam_variant-001', 'component_id': 'kx115-wb-2up-3-C-exam_variant-001', 'skill_id': 'jh_數學2上_FactoringQuadraticsWithLeadingCoefficientNotOne', 'owner_section': '32'}, 'junior_kx_wb_2up_ch3_l01': {'operation_id': 'junior_kx_wb_2up_ch3_l01', 'source_anchor_id': 'kx115-wb-2up-3-C-literacy-001', 'component_id': 'kx115-wb-2up-3-C-literacy-001', 'skill_id': 'jh_數學2上_ComprehensiveApplications_v3', 'owner_section': '32'}, 'junior_kx_wb_2up_ch3_l02': {'operation_id': 'junior_kx_wb_2up_ch3_l02', 'source_anchor_id': 'kx115-wb-2up-3-C-literacy-002', 'component_id': 'kx115-wb-2up-3-C-literacy-002', 'skill_id': 'jh_數學2上_ComprehensiveApplications_v3', 'owner_section': '32'}}
def source(owner):
    if owner!='32': raise KeyError(owner)
    return _source
def generate(op,seed):
    row=BINDINGS[op];kind=op.removeprefix('junior_kx_wb_2up_');q=source(row['owner_section']).generate(kind,seed);stem=q['stem'];a=q['answer'];mode=q['answer_mode']
    result=dict(question=stem,question_text=stem,component_id=row['component_id'],source_anchor_id=row['component_id'],problem_type_id=op,skill_id=row['skill_id'],source_kind='assessment',variation_available=True,graded=True,handwriting_allowed=True,reference_solution=q.get('reference_steps',[]),metadata={'givens':q['givens']})
    diagrams=q.get('diagram') or []
    if isinstance(diagrams,str):diagrams=[diagrams]
    if diagrams:
        from core.junior_generated_visual import data_url
        result['image_base64']=data_url([{'svg':v} if isinstance(v,str) else v for v in diagrams]);result['visual_spec']={'kind':'image','placement':'stem','handwriting_allowed':True}
    if mode in ('single_choice','yes_no','true_false'):
        choices=q.get('choices') or [{'label':'A','text':'正確'},{'label':'B','text':'錯誤'}]
        choices=[{'label':c.get('label',c.get('key')),'text':c['text']} for c in choices]
        if isinstance(a,bool):a='A' if a else 'B'
        assert a in {c['label'] for c in choices} and len({c['text'] for c in choices})==len(choices)
        result.update(answer_type='single_choice',presentation_mode='single_choice',choices=choices,answer=a,correct_answer=a,checker='choice_label_checker',equivalence='choice_label',answer_contract={'answer_type':'single_choice','checker':'choice_label_checker'})
        return result
    parts=[];answers={}
    def add(field,value):
        key=field['key'];m=field['mode'];part={'key':key,'label':field.get('label',key)}
        if m in ('numeric','number','rational'):checker,eq='rational_checker','numeric_exact';part['input_type']='math_expression';value=str(Fraction(str(value)))
        elif m in ('expression','polynomial','ordered_ascending','ordered_descending','fully_factorized'):
            checker,eq='expression_equivalence_checker','algebraic_equivalent';part['input_type']='math_expression'
            if m in ('ordered_ascending','ordered_descending'):part['required_form']='junior_polynomial_'+m.removeprefix('ordered_')
            elif m=='fully_factorized':part['required_form']='fully_factorized'
            # Explicit order only for the corresponding assessed skill; equivalent simplified expressions accepted elsewhere.
            value=str(value)
        elif m in ('set','solution_set'):
            checker,eq='solution_set_checker','unordered_solution_set';part.update(solution_members='exact_rational',reject_duplicate_members=True,input_type='text');value=','.join(map(str,value)) if isinstance(value,(list,tuple)) else str(value)
        else:raise ValueError((kind,m))
        part.update(checker=checker,checker_key=checker,equivalence_type=eq);parts.append(part);answers[key]=str(value)
    if mode=='multi_field':
        for f in q['fields']:add(f,a[f['key']])
    elif mode in ('number','numeric','rational','expression','polynomial','ordered_ascending','ordered_descending','fully_factorized','set','solution_set'):
        add((q.get('fields') or [{'key':'part_1','label':'答案（所有可能值以逗號分隔）' if mode=='set' else '答案','mode':mode}])[0],a)
    else:raise ValueError((kind,mode))
    result.update(answer_type='multi_part',presentation_mode='multiple_inputs',answer=answers,correct_answer=answers,answer_contract={'answer_type':'multi_part','checker':'multi_part_answer_checker','parts':parts})
    return result
def build(*,seed,domain_operation,constraints=None):
    if constraints:raise ValueError('unsupported constraints')
    if seed is None:seed=SystemRandom().getrandbits(32)
    q=generate(domain_operation,seed)
    return dict(domain_operation=domain_operation,seed=seed,source_anchor_id=q['component_id'],answer=q['correct_answer'],givens=q['metadata']['givens'],validation_facts={'scope':'workbook/2up/chapter3'})
def validate(matrix):
    try:return matrix==build(seed=matrix['seed'],domain_operation=matrix['domain_operation'])
    except (KeyError,ValueError,TypeError):return False
def adapt(matrix,*,domain_operation,**kwargs):
    if matrix.get('domain_operation')!=domain_operation or not validate(matrix):raise ValueError('invalid workbook matrix')
    return generate(domain_operation,matrix['seed'])
