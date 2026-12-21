"""Student adapter regressions. Synthetic OCR only; no provider calls or production writes."""
from base64 import b64encode
from io import BytesIO

from flask import Flask, session
from PIL import Image, ImageDraw

from core import math3a_u07_candidate_runtime as runtime
from core.handwriting_ai_check import HandwritingCheckContext, build_handwriting_check_response
from core.practice_keyboard_shortcuts import keyboard_shortcut_groups
from core.practice_question_store import persist_current_question
from core.practice_student_payload import student_question_payload


GRAPH='gh_LogarithmicFunctionsAndTheirGraphs'
EQ='gh_LogarithmicEquationsAndInequalities'


def _issued(sid, parts, expected, *, skill=GRAPH):
    return dict(skill_id=skill, textbook_example_id=sid, component_id=f'src_{sid}',
                source_kind='gencode_promoted', problem_type_id=f'm3a_u07_src_{sid}', graded=True,
                question_text='Reviewed stem.\n(1) Duplicate options if applicable.', correct_answer=expected,
                answer_contract={'checker_key':'math3a_u07_verified_answer_checker','parts':parts})


def test_u07_log_relations_and_interval_shortcuts_use_shape_not_expected_values(monkeypatch):
    monkeypatch.setattr(runtime, 'is_verified_question', lambda q: q.get('skill_id') in runtime.SKILLS)
    q=_issued(2101592,[{'key':'p','checker':'solution_set'}],{'p':'(1,2)'},skill=EQ)
    assert keyboard_shortcut_groups(q)==['logarithm_interval','interval','set_braces']
    assert keyboard_shortcut_groups(dict(q,correct_answer={'p':'(-inf,0]'}))==keyboard_shortcut_groups(q)
    q=_issued(2101578,[{'key':'coefficient','checker':'scalar'}],{'coefficient':'1/log_2(10)'})
    assert keyboard_shortcut_groups(q)==['logarithm_unit']
    assert keyboard_shortcut_groups(dict(q, skill_id='gh_RationalNumbers')) is None
    q=_issued(2101574,[{'key':'matching','checker':'ordered_matching'}],{'matching':['g','h','f','k']})
    assert keyboard_shortcut_groups(q)==[]


def test_u07_public_choice_labels_and_mixed_controls_do_not_expose_answers(monkeypatch):
    monkeypatch.setattr(runtime, 'is_verified_question', lambda q: q.get('skill_id') in runtime.SKILLS)
    q=_issued(2101575,[{'key':'choice','checker':'multi_choice','choices':[
        {'label':'1','text':'a>0','is_correct':True},{'label':'2','text':'P=(1,0)','is_correct':True}]}],
        {'choice':['1','2']})
    safe=student_question_payload(q)
    assert safe['question_text']=='Reviewed stem.'
    graph = student_question_payload(dict(q,image_base64='data:image/png;base64,AA'))
    assert graph['visual_spec']['placement'] == 'stem' and not graph['visual_spec']['handwriting_allowed']
    writable = student_question_payload(dict(_issued(2101578,[{'key':'a','checker':'scalar'}],{'a':'2'}),
                                             image_base64='data:image/png;base64,AA'))
    assert writable['visual_spec']['placement'] == 'stem_with_handwriting' and writable['visual_spec']['handwriting_allowed']
    assert 'visual_spec' not in safe
    assert safe['choices']==[{'label':'1','text':'a>0'},{'label':'2','text':'P=(1,0)'}]
    assert 'correct_answer' not in safe and q['question_text'].endswith('if applicable.')
    mixed=_issued(2101565,[{'key':'point','checker':'coordinate_pair'},
                         {'key':'tf','checker':'true_false','choices':[{'label':'\u25cb','text':'\u25cb'},
                                                                    {'label':'\u00d7','text':'\u2573'}]}],
                  {'point':'(10,-1)','tf':'\u25cb'})
    mixed['choices']=['\u25cb','\u00d7']
    view=student_question_payload(mixed)
    assert 'choices' not in view and len(view['answer_contract']['parts'])==2
    assert view['answer_contract']['parts'][1]['input_type']=='select'
    actual_s2 = _issued(2101565,[{'key':'point','checker':'coordinate'},{'key':'yn','checker':'yes_no'}],
                        {'point':'(10,-1)','yn':'\u662f'})
    part = student_question_payload(actual_s2)['answer_contract']['parts'][1]
    assert part['input_type'] == 'select' and [entry['label'] for entry in part['choices']] == ['\u662f','\u5426']


def test_u07_verified_issued_state_and_ungraded_reference_hide_answers_from_cookie(monkeypatch):
    from core.routes.analysis import _math3a_u07_tutor_answers, _tutor_reply_compliance

    monkeypatch.setattr(runtime, 'is_verified_question', lambda q: q.get('component_id')=='src_2101578')
    app=Flask('u07-adapter-scratch'); app.secret_key='scratch-only'
    with app.test_request_context('/'):
        q=_issued(2101578,[{'key':'p1','checker':'scalar'}],{'p1':'10'})
        _,stored=persist_current_question(GRAPH,q)
        assert 'current_answer' not in session and 'source_kind' not in stored
        hidden=_math3a_u07_tutor_answers(stored)
        assert hidden==('10',)
        assert _tutor_reply_compliance('\u53ea\u7d66\u6211\u63d0\u793a','\u7b54\u6848\u662f 10','', '', False,
                                       scoped_answers=hidden)=='over_reveal'
        for sid in (2101561,2101562,2101564,2101566):
            manual=dict(_issued(sid,[],{'answer':'DO_NOT_SHOW'}),graded=False,source_kind='textbook_example',
                        problem_type_id='',check_mode='ungraded_self_study',reference_image='DO_NOT_SHOW')
            persist_current_question(GRAPH,manual)
            assert 'current_answer' not in session
            assert 'DO_NOT_SHOW' not in repr(student_question_payload(manual))


def test_u07_ocr_only_completes_after_complete_correct_work():
    expected={'a':'2','b':'3'}
    parts=[{'key':k,'checker':'scalar'} for k in expected]
    ctx=HandwritingCheckContext(skill_id=EQ, question_text='Two numeric answers.',
                                presentation_mode='multi_part',answer_contract={'parts':parts},correct_answer=expected,
                                verified_math3a_u07_grader=lambda answer: answer==expected)
    image=Image.new('RGB',(120,80),'white');ImageDraw.Draw(image).line((8,8,103,61),fill='black',width=4)
    buf=BytesIO();image.save(buf,'PNG');png=b64encode(buf.getvalue()).decode('ascii')

    def run(answer,step):
        return build_handwriting_check_response(image_base64=png,ctx=ctx,ai_result={
            'recognized_answer':answer,'recognized_steps':[step],'mode':'solution_with_steps',
            'confidence':0.99,'completion_state':'completed','process_correct':True,
        })
    assert run({'a':'2'},'2+2=4')['completion_state']=='in_progress'
    wrong=run(expected,'2+2=5')
    assert wrong['completion_state']=='needs_process_revision' and not wrong['should_record_attempt']
    assert run(expected,'2+2=4')['is_correct'] is True
