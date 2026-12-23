"""Exact-row and student-route validation using an explicitly provided B4 snapshot."""
from __future__ import annotations

import json
import os
import sqlite3
from collections import Counter
from pathlib import Path

import pytest

from _practice_served_question import stored_question
from core.b4_reference_grade_specs import load_reference_grade_specs
from test_b4_staged_practice import _session


def test_reference_grade_verified_scope():
    specs=load_reference_grade_specs()
    assert len(specs)==22
    assert sum(x.get("partial",False) for x in specs.values())==3
    assert len({(x["skill_id"],x["mastery_id"]) for x in specs.values()})>=8


@pytest.fixture(scope="module")
def actual_snapshot_app(tmp_path_factory):
    from app import create_app
    from config import Config
    from core.b4_textbook_catalog import stage_reviewed_catalog
    from models import SkillCurriculum, SkillInfo, User, db

    source=os.environ.get("B4_REVIEWED_TEST_SNAPSHOT")
    if not source:
        pytest.skip("For exact catalog QA, supply a read-only reviewed B4 snapshot.")
    p=Path(source).resolve(strict=True)
    with sqlite3.connect(p.as_uri()+"?mode=ro&immutable=1",uri=True) as ro:
        ro.row_factory=sqlite3.Row
        rows=[dict(r) for r in ro.execute("""
            SELECT t.skill_id,t.source_curriculum,t.source_volume,t.source_chapter,t.source_section,
                t.source_description,t.source_paragraph,t.problem_text,t.problem_type,t.difficulty_level,t.difficulty_h,t.notes
            FROM textbook_examples t
            JOIN b4_textbook_catalog_members m ON m.textbook_example_id=t.id
            JOIN b4_textbook_catalog_versions v ON v.version=m.version AND v.active=1
            WHERE t.source_volume='數學B4'
        """)]
    assert len(rows)==313
    skills={}
    for row in rows:
        skills.setdefault(row["skill_id"],row)
    path=tmp_path_factory.mktemp("b4-graded-reference")/"test.sqlite"
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("SEED_DB_ONLY","1")
        mp.setenv("SECRET_KEY","b4-review-test-key-isolated-from-formal")
        mp.setattr(Config,"SQLALCHEMY_DATABASE_URI",f"sqlite:///{path.as_posix()}")
        app=create_app(production=True)
        app.config.update(TESTING=True,SESSION_COOKIE_SECURE=False,CHAPTER_GENERATED_ASSESSMENT=False)
        with app.app_context():
            user=User(username="review_practice_student",password_hash="unused",role="student",curriculum_code="vocational")
            db.session.add(user)
            for order,(skill,row) in enumerate(skills.items()):
                db.session.add(SkillInfo(skill_id=skill,skill_en_name=skill,skill_ch_name=skill,
                    category="fixture",description="fixture",gemini_prompt="fixture",is_active=True))
                db.session.add(SkillCurriculum(skill_id=skill,curriculum="vocational",grade=2,volume="數學B4",
                    chapter=row["source_chapter"],section=row["source_section"],display_order=order))
            db.session.commit()
            uid=user.id
        with sqlite3.connect(path) as con:
            con.execute("BEGIN")
            ids=stage_reviewed_catalog(con,version="b4-grade-integration",rows=rows)
            con.execute("UPDATE b4_textbook_catalog_versions SET active=1 WHERE version='b4-grade-integration'")
        yield app,uid,ids


def _issue(client,spec,row_id,anchor):
    r=client.get("/get_next_question",query_string={
        "skill":spec["skill_id"],"textbook_example_id":row_id,"mode":"type_rotation",
    })
    q=r.get_json()
    assert r.status_code==200,(anchor,q)
    assert q["fixed_textbook_practice"]=="graded" and q["reviewed_practice_adaptation"] is True,(anchor,q)
    assert ("practice_reflection_reference" in q)==bool(spec.get("partial")),(anchor,q)
    assert "correct_answer" not in q and "answer" not in q,(anchor,q)
    return q


def _check(client,q,answer):
    r=client.post("/check_answer",json={
        "skill_id":q["skill_id"],"question_uid":q["question_uid"],
        "problem_type_id":q.get("problem_type_id",""),"answer":answer,
    })
    assert r.status_code==200,r.get_json()
    return r.get_json()


@pytest.mark.parametrize("anchor",sorted(load_reference_grade_specs()))
def test_exact_source_positive_wrong_and_incomplete(actual_snapshot_app,anchor):
    app,uid,ids=actual_snapshot_app
    client=_session(app,uid)
    spec=load_reference_grade_specs()[anchor]
    q=_issue(client,spec,ids[anchor],anchor)
    expected=stored_question(q)["correct_answer"]
    if spec.get("table"):
        assert len(q["table_data"]["blank_cells"])==len(spec["fields"]),anchor
        assert all("expected_answer" not in cell for cell in q["table_data"]["blank_cells"]),anchor
    if isinstance(expected,dict):
        missing=dict(expected)
        key=next(iter(missing))
        missing[key]=""
        verdict=_check(client,q,missing)
        assert not verdict.get("correct"),(anchor,verdict)
        q=_issue(client,spec,ids[anchor],anchor)
        wrong={**expected,key:"999"}
    else:
        wrong="999"
    verdict=_check(client,q,wrong)
    assert not verdict.get("correct"),(anchor,verdict)
    q=_issue(client,spec,ids[anchor],anchor)
    verdict=_check(client,q,expected)
    assert verdict.get("correct") is True,(anchor,verdict)


def test_staged_counts_and_table_skill_student_entry(actual_snapshot_app):
    from flask import g
    from types import SimpleNamespace
    from core.b4_practice_policy import _original_specs,_skill_rows,b4_staged_types

    app,uid,_=actual_snapshot_app
    with app.test_request_context("/"):
        g._login_user=SimpleNamespace(is_authenticated=True,is_anonymous=False)
        counts=Counter()
        for sk in set(_original_specs())|set(_skill_rows()):
            counts.update(b4_staged_types(sk).values())
        overlay=load_reference_grade_specs()
        added=Counter(next(s["stage"] for s in overlay.values() if (s["skill_id"],s["mastery_id"])==key)
                      for key in {(s["skill_id"],s["mastery_id"]) for s in overlay.values()})
        assert (counts["basic"],counts["advanced"],counts["assessment"])==(74+added["basic"],11+added["advanced"],31)

    client=_session(app,uid)
    skill="vh_數學B4_FrequencyDistributionTableConstruction"
    r=client.get("/get_next_question",query_string={"skill":skill,"mode":"type_rotation","gen_seed":19})
    q=r.get_json()
    assert r.status_code==200 and q["practice_stage"]=="basic",q
    assert q["mastery_problem_type_id"]=="frequency_group_counts_written"
    expected=stored_question(q)["correct_answer"]
    before=_check(client,q,{**expected,next(iter(expected)):""})
    assert not before.get("correct") and not before.get("mastered_types",0)
    r=client.get("/get_next_question",query_string={"skill":skill,"mode":"type_rotation","gen_seed":37})
    assert r.status_code==200,r.get_json()
    q=r.get_json()
    after=_check(client,q,stored_question(q)["correct_answer"])
    assert after["correct"] and after["mastered_types"]==1



def test_seeded_grouping_and_payoff_keep_prompt_answer_together():
    from fractions import Fraction
    from core.b4_curriculum_variants import generate

    fq="vh_數學B4_FrequencyDistributionTableConstruction"
    ev="vh_數學B4_ApplicationsOfExpectation"
    grouped=set()
    decisions=set()
    sets=set()
    for seed in range(40):
        q=generate(fq,"frequency_group_counts_written",seed)
        samples,start,step,groups,closed=q["parameters"]
        independently=[0]*groups
        for score in samples:
            group=min((score-start)//step,groups-1) if closed else (score-start)//step
            assert 0<=group<groups
            independently[group]+=1
        assert list(map(int,q["answer"].values()))==independently+[len(samples)]
        grouped.add(groups)
        sets.add(tuple(independently))
        q=generate(ev,"expectation_prize_cost_decision_written",seed)
        total,a,b,top,second,price=q["parameters"]
        prizes=[top]*a+[second]*b+[0]*(total-a-b)
        gain=Fraction(sum(prizes),len(prizes))
        choices=["不利","公平","有利"]
        expect=choices[(gain>price)-(gain<price)+1]
        assert [str(gain),expect]==list(q["answer"].values())
        decisions.add(expect)
    assert grouped=={4,5,7} and len(sets)>20
    assert decisions=={"不利","公平","有利"}


# Reuse the real Chrome harness with the isolated snapshot, not the formal site.
from test_b4_retest_browser import _open, browser


@pytest.fixture
def staged_app(actual_snapshot_app):
    app,uid,_=actual_snapshot_app
    return app,uid


def test_browser_actual_frequency_table_shows_missing_wrong_and_correct(browser,actual_snapshot_app):
    base,tab=browser
    ids=actual_snapshot_app[2]
    anchors=(
        ("vocational_math_B4_3-2_example_001_001",8),
        ("vocational_math_B4_3-2_in_class_practice_001_002",6),
        ("vocational_math_B4_3-2_exercise_002_013",5),
    )
    inputs="document.querySelectorAll('#question-media-container input.table-fill-input')"
    for anchor,n in anchors:
        _open(tab,base,"FrequencyDistributionTableConstruction",textbook_example_id=ids[anchor])
        tab.wait(f"{inputs}.length === {n}")
        assert tab.wait("!Array.from(document.querySelectorAll('#fixed-practice-tag > span')).some(e=>['可自動判分','教材原題改編'] .some(t=>e.textContent.includes(t)))")
    q=_open(tab,base,"FrequencyDistributionTableConstruction",textbook_example_id=ids[anchors[0][0]])
    tab.wait(f"{inputs}.length === 8")
    assert tab.wait("currentQuestion?.question_uid")
    expected=stored_question(tab.js("currentQuestion"))["correct_answer"]
    tab.js("window.gradeSignals=[]; window.gradeOriginalFetch=window.fetch; "
           "window.fetch=async (...args)=>{const y=await window.gradeOriginalFetch(...args); "
           "if (String(args[0]).includes('/check_answer')) window.gradeSignals.push(await y.clone().json()); return y;}; true")
    def fill(v):
        tab.js("(()=>{const given="+json.dumps(v)+"; for (const el of "+inputs+") {"
               "el.value=String(given[el.dataset.fieldKey]??'');"
               "el.dispatchEvent(new Event('input',{bubbles:true})); } return true;})()")
    first=next(iter(expected))
    fill({**expected,first:""})
    tab.js("document.getElementById('submit-button').click(); true")
    tab.wait("Boolean(document.querySelector('.table-fill-missing'))")
    assert tab.js("window.gradeSignals.length") == 0
    fill({**expected,first:"999"})
    tab.js("document.getElementById('submit-button').click(); true")
    tab.wait("window.gradeSignals.some(x=>x.correct===false)")
    tab.wait("document.body.innerText.includes(\'請修正標示為錯的空格\')")
    per_part = tab.js("window.gradeSignals.at(-1).per_part_results")
    wrong_ui = tab.js("""[...document.querySelectorAll('#question-media-container input')].map(
        el=>[el.dataset.fieldKey, el.value, el.className, el.disabled])""")
    assert sum('table-fill-incorrect' in item[2] and not item[3] for item in wrong_ui)==1,(per_part,wrong_ui)
    assert tab.js("!document.body.innerText.includes('正確答案：')")
    fill(expected)
    tab.js("document.getElementById('submit-button').click(); true")
    tab.wait("window.gradeSignals.some(x=>x.correct===true)")


def test_landscape_frequency_table_focus_follows_active_cell(browser, actual_snapshot_app):
    base, tab = browser
    tab.call("Emulation.setDeviceMetricsOverride", width=1024, height=768, deviceScaleFactor=1, mobile=False)
    anchor = "vocational_math_B4_3-2_example_001_001"
    _open(tab, base, "FrequencyDistributionTableConstruction", textbook_example_id=actual_snapshot_app[2][anchor])
    fields = "Array.from(document.querySelectorAll('#question-media-container input.table-fill-input')).map(x=>x.nextElementSibling)"
    tab.wait(f"{fields}.length === 8 && {fields}.every(x=>x?.tagName==='MATH-FIELD')")
    tab.js(f"{fields}[0].scrollIntoView({{block:'center'}}); true")
    x,y=tab.js(f"""(() => {{const r={fields}[0].getBoundingClientRect();
        return [r.left + r.width / 2, r.top + r.height / 2];}})()""")
    for event in ("mousePressed", "mouseReleased"):
        tab.call("Input.dispatchMouseEvent", type=event, x=x, y=y, button="left", clickCount=1)
    tab.wait("Boolean(document.querySelector('.ml-drawer-open'))")
    next_key = "[...document.querySelectorAll('.ml-drawer-open button')].find(b=>b.textContent.includes('下一格'))"
    for i in range(8):
        if i:
            tab.js(f"{next_key}.dispatchEvent(new PointerEvent('pointerdown',{{bubbles:true}})); true")
        tab.wait(f"""(() => {{
            const cell = {fields}[{i}];
            const r = cell.getBoundingClientRect();
            const drawer = document.querySelector('.ml-drawer-open').getBoundingClientRect();
            return cell.classList.contains('ml-active-field') && r.top >= 0 && r.bottom <= drawer.top;
        }})()""")
    assert tab.wait("Boolean([...document.querySelectorAll('.ml-drawer-open button')].find(b=>b.textContent.includes('提交'))?.getBoundingClientRect().height)")
    tab.js("""(() => {
        const b=document.getElementById('submit-button');
        const pane=b.closest('.practice-area');
        const drawer=document.querySelector('.ml-drawer-open');
        pane.scrollTop += Math.max(0,b.getBoundingClientRect().bottom-drawer.getBoundingClientRect().top+12);
        return true;
    })()""")
    tab.wait("""document.querySelector('#submit-button').getBoundingClientRect().bottom
                <= document.querySelector('.ml-drawer-open').getBoundingClientRect().top""")
    set_anchor = "vocational_math_B4_2-1_example_006_011"
    _open(tab, base, "SampleSpaceAndEvents", textbook_example_id=actual_snapshot_app[2][set_anchor])
    fields = "[...document.querySelectorAll('#subquestions-container input.multi-part-input')].map(x=>x.nextElementSibling)"
    tab.wait(f"{fields}[0]?.tagName==='MATH-FIELD'")
    tab.js(f"{fields}[0].scrollIntoView({{block:'center'}}); true")
    x,y=tab.js(f"""(() => {{const r={fields}[0].getBoundingClientRect();
        return [r.left + r.width / 2, r.top + r.height / 2];}})()""")
    for event in ("mousePressed", "mouseReleased"):
        tab.call("Input.dispatchMouseEvent", type=event, x=x, y=y, button="left", clickCount=1)
    tab.wait("Boolean(document.querySelector('.ml-drawer-open'))")
    tab.js("""(() => {
        const fire = b => b.dispatchEvent(new PointerEvent('pointerdown',{bubbles:true}));
        fire(document.querySelector('.ml-drawer-tab[data-tab=fn]'));
        const keys = [...document.querySelectorAll('.ml-drawer-panel.active .ml-key')];
        fire(keys.find(b=>b.textContent==='{'));
        fire(keys.find(b=>b.textContent==='}'));
        return true;
    })()""")
    actual = tab.js(f"{fields}.filter(x=>x?.tagName==='MATH-FIELD').map(x=>[x.value,x.previousElementSibling.value,x.classList.contains('ml-active-field')])")
    assert any(item[1]=="{}" for item in actual), [x for x in actual if x[0] or x[1] or x[2]]
    assert tab.js("""(() => {
        const m=window.mathliveLatexToPlain, l=window.plainToMathliveLatex;
        return m(l('{}'))==='{}' && m(l('{2,4}'))==='{2,4}' && m(l('{{},{1}}'))==='{{},{1}}';
    })()""")
