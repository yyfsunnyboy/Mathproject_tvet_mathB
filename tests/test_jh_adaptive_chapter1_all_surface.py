"""Actual student renderer for every registered Chapter 1 operation.
Synthetic server ledger selects exact operation before real next-question API.
This is coverage QA, not an adaptive policy override exposed to students.
"""
import threading,json,time
from werkzeug.serving import make_server
from urllib.parse import urlencode
from test_jh_adaptive_kg_pilot import student,SKILL,SCOPE
from test_jh_adaptive_chapter1_runtime import chapter_student
from test_jh_adaptive_kg_pilot_browser import Browser,wait

def test_every_chapter1_operation_student_surface(chapter_student,tmp_path):
    from models import db,AdaptiveChapter1State
    app,c,g,slots=chapter_student
    server=make_server("127.0.0.1",0,app,threaded=True)
    url=f"http://127.0.0.1:{server.server_port}"
    threading.Thread(target=server.serve_forever,daemon=True).start()
    with c.session_transaction() as ses:uid=int(ses["_user_id"])
    b=Browser(tmp_path/"all-chapter1")
    issues=[];records=[]
    try:
        b.call("Emulation.setDeviceMetricsOverride",width=390,height=844,deviceScaleFactor=1,mobile=True)
        cookie=c.get_cookie(app.config["SESSION_COOKIE_NAME"])
        b.call("Network.setCookie",name=cookie.key,value=cookie.value,url=url)
        b.call("Page.navigate",url=url+"/dashboard?"+urlencode(dict(view="curriculum",curriculum="junior_high",volume="數學1上")))
        wait(lambda:b.js("!!document.querySelector('[data-adaptive-chapter1-entry]')"))
        b.click("[data-adaptive-chapter1-entry]")
        wait(lambda:b.js("typeof CHAPTER1_MODE!=='undefined' && CHAPTER1_MODE==='chapter' && !!currentQuestion?.question_uid && !isLoadingQuestion"))
        for n,(op,item) in enumerate(g.items.items()):
            with app.app_context():
                row=db.session.get(AdaptiveChapter1State,uid)
                runs=json.loads(row.runs_json);st=runs["chapter"]["state"]
                st.update(phase="return",target=op,current_uid=None,current_signature=None,choice=None,serial=0,seen=[],reason=None,paused=False,seed=100000+n*502)
                row.runs_json=json.dumps(runs,ensure_ascii=False);row.book_json="{}";db.session.commit()
            before=b.js("currentQuestion?.question_uid")
            b.js("loadQuestion()")
            try:
                wait(lambda:b.js("!!currentQuestion?.question_uid && currentQuestion.question_uid!=="+json.dumps(before)+" && currentQuestion.problem_type_id==="+json.dumps(op)+" && !isLoadingQuestion"),8)
                info=b.js("""(()=>{const q=currentQuestion; const rect=document.querySelector('#handwriting-canvas').getBoundingClientRect(); const part=q.answer_contract?.parts||[];const values=typeof collectMultiPartAnswers==='function'&&q.answer_type==='multi_part'?collectMultiPartAnswers():null;return {uid:q.question_uid,skill:q.skill_id,stem:document.querySelector('#question-text').textContent.trim().length,parts:part.length,inputs:values?Object.keys(values).length:0,choices:document.querySelectorAll('#question-choices .choice-option').length,expectedChoices:q.choices?.length||0,multi:q.answer_type==='multi_choice',pressed:document.querySelectorAll('#question-choices button[aria-pressed]').length,ink:rect.height,viewport:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth,mathErrors:document.querySelectorAll('mjx-merror,[data-mjx-error]').length,submit:document.querySelector('#submit-button').getBoundingClientRect().height}})()""")
                if info["skill"]!=item.skill or info["stem"]<=0 or info["ink"]<100 or info["submit"]<44 or info["mathErrors"] or info["scroll"]>info["viewport"]+2:
                    issues.append(dict(operation=op,reason="layout",info=info))
                if item.answer_type=="multi_part" and info["inputs"]!=info["parts"]:issues.append(dict(operation=op,reason="answer fields",info=info))
                if item.answer_type in ("single_choice","multi_choice") and info["choices"]!=info["expectedChoices"]:issues.append(dict(operation=op,reason="choice controls",info=info))
                if item.answer_type=="multi_choice" and info["pressed"]!=info["choices"]:issues.append(dict(operation=op,reason="multiselect",info=info))
                records.append(dict(op=op,answer_type=item.answer_type,view=[390,844]))
            except (AssertionError,RuntimeError) as e:
                issues.append(dict(operation=op,reason=str(e),visible=b.js("document.querySelector('#question-text')?.textContent.slice(0,100)")))
                # Abort a broken route instead of silently repeating unrelated tests.
                if len(issues)>20:break
        report=dict(expected=207,rendered=len(records),issues=issues,status="PASS" if len(records)==207 and not issues else "FAIL")
        (tmp_path/"chapter1_all_surface_qa.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf8")
        print(json.dumps(report,ensure_ascii=False)[:10000])
        assert report["status"]=="PASS",report
    finally:b.close();server.shutdown()
