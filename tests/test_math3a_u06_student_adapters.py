"""Unit 06 student adapter regressions; never call a live provider or deployment."""
from base64 import b64encode
from io import BytesIO

from flask import Flask, session
from PIL import Image, ImageDraw

from core import math3a_u06_candidate_runtime as runtime
from core.handwriting_ai_check import HandwritingCheckContext, build_handwriting_check_response
from core.practice_keyboard_shortcuts import keyboard_shortcut_groups
from core.practice_question_store import persist_current_question
from core.practice_student_payload import student_question_payload


SKILL = 'gh_CommonLogarithmsAndApplications'
STEM = (r"Given the following data:" "\n"
        r"\(\begin{array}{|c|c|c||c|c|c|}\hline s & 1 & \cdots & x=\log s & 0 & \cdots \\ \hline "
        r"t & 10 & \cdots & y=\log t & 1 & \cdots \\ \hline \end{array}\)" "\n"
        r"Find the line equation, then choose the relation.")


def _payload(sid=2101553, skill=SKILL):
    return dict(textbook_example_id=sid, component_id=f'src_{sid}', skill_id=skill,
                problem_type_id=f'm3a_u06_src_{sid}', source_kind='gencode_promoted', graded=True,
                question_text=STEM, new_question_text=STEM, correct_answer={'p1':'y=x/2+1','p2':'4'},
                presentation_mode='multi_part', answer_contract={
                    'checker_key':'math3a_u06_verified_answer_checker', 'parts':[
                        {'key':'p1','label':'(1)','checker':'line'},
                        {'key':'p2','label':'(2)','checker':'single_choice',
                         'choices':[{'label':str(i),'text':rf'\(t={i}s\)'} for i in range(1,6)]},
                ]})


def test_e10_projects_exact_data_without_answers_or_duplicate_choice_controls(monkeypatch):
    monkeypatch.setattr(runtime, 'is_verified_question', lambda q: q.get('textbook_example_id') == 2101553)
    original = _payload()
    public = student_question_payload(original)
    table = public['table_data']
    assert table['interaction_mode'] == 'readonly'
    assert table['rows'] == [['s','1',r'\cdots',r'x=\log s','0',r'\cdots'],
                             ['t','10',r'\cdots',r'y=\log t','1',r'\cdots']]
    stem = public['question_text']
    assert r'\begin{array}' not in stem
    assert all(stem.count(mark) == 1 for mark in '\u2460\u2461\u2462\u2463\u2464')
    parts = public['answer_contract']['parts']
    assert [p['input_type'] for p in parts] == ['math_expression','select']
    assert [p['value'] for p in parts[1]['choices']] == list('12345')
    assert [p['text'] for p in parts[1]['choices']] == list('\u2460\u2461\u2462\u2463\u2464')
    assert 'correct_answer' not in public and 'choices' not in public
    assert original['question_text'] == STEM and original['answer_contract']['parts'][0].get('input_type') is None
    assert 'table_data' not in student_question_payload(_payload(sid=42))


def test_four_exact_u06_skills_have_log_first_row_without_using_expected_answer(monkeypatch):
    monkeypatch.setattr(runtime, 'is_verified_question', lambda q: q.get('skill_id') in runtime.SKILLS)
    for skill in runtime.SKILLS:
        line = _payload(sid=2101556, skill=skill)
        assert keyboard_shortcut_groups(line) == ['logarithm_line']
        assert keyboard_shortcut_groups(dict(line, correct_answer={'p1':'never expose'})) == ['logarithm_line']
        assert student_question_payload(line)['answer_contract']['parts'][0]['input_type'] == 'math_expression'
        scalar = dict(line, answer_contract={'parts':[{'key':'ans','checker':'scalar'}]})
        assert keyboard_shortcut_groups(scalar) == ['logarithm_unit']
    unrelated = _payload(sid=42, skill='gh_RationalNumbers')
    assert keyboard_shortcut_groups(unrelated) is None


def test_issued_u06_no_cookie_answer_and_scoped_tutor_blocks_equation_disclosure(monkeypatch):
    from core.routes.analysis import _math3a_u06_tutor_answers, _tutor_reply_compliance

    app = Flask('u06-tutor-scratch'); app.secret_key = 'scratch-only'
    q = _payload()
    monkeypatch.setattr(runtime, 'is_verified_question', lambda data: data.get('textbook_example_id') == 2101553)
    with app.test_request_context('/'):
        _, stored = persist_current_question(q['skill_id'], q)
        assert 'current_answer' not in session
        assert 'source_kind' not in stored  # use the trusted retained contract, as on the formal route
        hidden = _math3a_u06_tutor_answers(stored)
        assert hidden == ('y=x/2+1',)
        assert _tutor_reply_compliance('\u53ea\u7d66\u6211\u63d0\u793a','\u7b54\u6848\u662f y=x/2+1','', '', False,
                                       scoped_answers=hidden) == 'over_reveal'


def test_u06_ocr_never_accepts_incomplete_or_wrong_reasoning_then_recovers():
    from agent_domains_candidate.math3a_u06_logarithms.checkers import grade_details

    q = _payload(); expected = q['correct_answer']; grade_q = dict(q, answer=expected)
    ctx = HandwritingCheckContext(skill_id=q['skill_id'], question_text=q['question_text'],
                                  presentation_mode='multi_part', answer_contract=q['answer_contract'],
                                  correct_answer=expected,
                                  verified_math3a_u06_grader=lambda submitted: grade_details(grade_q, submitted)[0])
    image = Image.new('RGB', (120,80),'white'); ImageDraw.Draw(image).line((8,8,103,61),fill='black',width=4)
    buf = BytesIO(); image.save(buf,'PNG'); png = b64encode(buf.getvalue()).decode('ascii')

    def run(answer, step):
        return build_handwriting_check_response(image_base64=png,ctx=ctx,ai_result={
            'recognized_answer':answer,'recognized_steps':[step],'mode':'solution_with_steps',
            'confidence':0.99,'completion_state':'completed','process_correct':True,
        })

    equivalent = {'p1':'2y=x+2','p2':'4'}
    assert run({'p1':equivalent['p1']},'2+2=4')['completion_state'] == 'in_progress'
    wrong_work = run(equivalent,'2+2=5')
    assert wrong_work['completion_state'] == 'needs_process_revision' and not wrong_work['should_record_attempt']
    assert run(equivalent,'2+2=4')['is_correct'] is True



def test_u06_verified_true_false_uses_literal_checker_tokens_not_generic_ab(monkeypatch):
    q = dict(_payload(sid=2101529), answer_type='single_choice', presentation_mode='single_choice',
             choices=['\u25cb','\u00d7'], answer_contract={'parts':[{'key':'ans','checker':'true_false', 'choices':[
                 {'label':'\u25cb','text':'\u25cb'}, {'label':'\u00d7','text':'\u2573'}]}]})
    monkeypatch.setattr(runtime, 'is_verified_question', lambda data: data.get('textbook_example_id') == 2101529)
    public = student_question_payload(q)
    assert [choice['label'] for choice in public['choices']] == ['\u25cb','\u00d7']
    assert keyboard_shortcut_groups(q) == []
    assert student_question_payload(dict(q,textbook_example_id=42))['choices'] == ['\u25cb','\u00d7']



def test_u06_e10_skill_retry_never_sends_answer_and_explicit_chapter_reference_works(tmp_path, monkeypatch):
    import json
    import re
    from pathlib import Path

    import pytest
    from werkzeug.security import generate_password_hash

    snapshot = Path(__file__).resolve().parents[1] / 'instance/u06_verified_source/verified-stage1.json'
    if not snapshot.exists():
        pytest.skip('The reviewed 38-row Stage 1 fixture is local rehearsal data')
    data = json.loads(snapshot.read_bytes())
    path = tmp_path / 'u06-candidate-runtime.sqlite'
    uri = 'sqlite:///' + path.as_posix()
    monkeypatch.setenv('MATHPROJECT_DATABASE_URI', uri)
    from config import Config
    monkeypatch.setattr(Config, 'SQLALCHEMY_DATABASE_URI', uri)
    from app import create_app
    from core.domain.promoted.math3a_u06_logarithms import domain
    from models import db, SkillInfo, TextbookExample, User

    app = create_app()
    app.config.update(TESTING=True, WTF_CSRF_ENABLED=False, MATH3A_U06_ISOLATED_CANDIDATE=True,
                      MATH3A_U06_ISOLATED_DB=str(path), MATH3A_U06_ISOLATED_SNAPSHOT=str(snapshot),
                      MATH3A_U06_ISOLATED_SNAPSHOT_SHA256='e818a94c54362773b08f00d3cf7557b174bc49a9bf54e78d4f0222d7a6df2b83')
    with app.app_context():
        assert Path(db.engine.url.database).resolve() == path.resolve()
        for skill in runtime.SKILLS:
            db.session.add(SkillInfo(skill_id=skill,skill_en_name=skill,skill_ch_name=skill,category='qa',
                                     description='qa',gemini_prompt='qa'))
        for row in data['rows']:
            fields = {key: row[key] for key in ('id','skill_id','problem_text','source_description','problem_type','detailed_solution')}
            anchor = {key: row[key] for key in ('anchor_id','source_order')}
            db.session.add(TextbookExample(**fields, source_curriculum=data['curriculum'], source_volume=data['volume'],
                                           source_chapter=data['chapter'], source_section=domain.PINS['section'],
                                           notes=json.dumps({'question_anchor': anchor})))
        user = User(username='u06-non-disclosure-scratch',role='student',curriculum_code='general',
                    password_hash=generate_password_hash('scratch-only-test'))
        db.session.add(user)
        db.session.commit()
        uid = str(user.id)
        assert len(runtime.catalog()['worksheet']) == 16

    def identifiers(q):
        return {key:q[key] for key in ('question_uid','question_text_hash','skill_id','problem_type_id')}

    def keys(obj):
        if isinstance(obj, dict):
            for key, value in obj.items():
                yield key
                yield from keys(value)
        elif isinstance(obj, list):
            for value in obj:
                yield from keys(value)

    forbidden = {'answer','correct_answer','expected_answer','correct_answer_display','reference_solution','worked_solution'}
    try:
        with app.test_client() as client:
            with client.session_transaction() as state:
                state['_user_id'], state['_fresh'] = uid, True
            issued = client.get('/get_next_question', query_string={
                'skill': SKILL, 'component_id': 'src_2101553', 'gen_seed': 0,
            })
            assert issued.status_code == 200
            q = issued.json
            assert q['component_id'] == 'src_2101553' and forbidden.isdisjoint(keys(q))
            for answers, reason in (({'line':'y=x/2+1'}, 'missing_part'),
                                    ({'line':'y=x/2+1','choice':'4'}, 'incorrect')):
                result = client.post('/check_answer',json=dict(identifiers(q), answers=answers))
                assert result.status_code == 200 and result.json['correct'] is False
                assert forbidden.isdisjoint(keys(result.json))
                assert {item['key']:item['reason'] for item in result.json['per_part_results']} == {
                    'line':'correct', 'choice':reason,
                }
            revised = client.post('/check_answer',json=dict(identifiers(q), answers={'line':'y=x/2+1','choice':'5'}))
            assert revised.status_code == 200 and revised.json['correct'] is True
            chapter = client.get('/chapter-self-practice',query_string={'volume':data['volume'],'chapter':data['chapter'],'item':13})
            q = json.loads(re.search(r'const CHAPTER_QUESTION = (.*?);\s*\n',chapter.get_data(as_text=True))[1])
            assert chapter.status_code == 200 and forbidden.isdisjoint(keys(q))
            reference = client.post('/check_answer',json=dict(identifiers(q), answer='', reference_only=True))
            assert reference.status_code == 200 and reference.json['graded'] is False and reference.json['reference_solution']
    finally:
        with app.app_context():
            db.session.remove()
            db.engine.dispose()


def test_u06_e10_first_hint_names_the_formula_without_answer(monkeypatch):
    from core.routes.analysis import _math3a_u06_line_starter
    from core import math3a_u06_candidate_runtime as runtime

    question = {
        "skill_id": "gh_CommonLogarithmsAndApplications",
        "textbook_example_id": 2101553,
        "component_id": "src_2101553",
        "problem_type_id": "m3a_u06_src_2101553",
        "answer_contract": {
            "checker_key": "math3a_u06_verified_answer_checker",
            "parts": [{"key": "line", "checker": "line"}, {"key": "choice", "checker": "single_choice"}],
        },
    }
    monkeypatch.setattr(runtime, "is_verified_question", lambda current: current is question)
    intent = "\u7b2c\u4e00\u6b65\u600e\u9ebc\u958b\u59cb\uff1f"
    out = _math3a_u06_line_starter(question, intent, teaching_round=1, student_work="")
    assert "y=mx+b" in out["reply"]
    assert not any(token in out["reply"] for token in ("1/2", "0.5", "\u2464", "10"))
    assert len(out["follow_up_prompts"]) == 3
    assert _math3a_u06_line_starter(question, intent, teaching_round=2, student_work="") is None
    assert _math3a_u06_line_starter(question, intent, teaching_round=1, student_work="y=x") is None
    assert _math3a_u06_line_starter(question, "(2) " + intent, teaching_round=1, student_work="") is None
    assert _math3a_u06_line_starter(question, "\u7d66\u6211\u5b8c\u6574\u89e3\u6cd5",
                                   teaching_round=1, student_work="") is None
    assert _math3a_u06_line_starter(dict(question), intent, teaching_round=1, student_work="") is None
