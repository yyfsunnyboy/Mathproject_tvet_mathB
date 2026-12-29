"""Actual Chrome UI: three student viewport sizes, every skill in Chapter 1."""
import threading,json
import pytest
from werkzeug.serving import make_server
from test_jh_adaptive_kg_pilot import student,SKILL,SCOPE
from test_jh_adaptive_chapter1_runtime import chapter_student
from test_jh_adaptive_kg_pilot_browser import Browser,wait
from urllib.parse import urlencode
from core.gencode.registered_operation_dispatch import dispatch_registered_operation
from core.junior_workbook_presentation import normalize_workbook_presentation

def test_chapter1_browser(chapter_student,tmp_path):
    from models import db,AdaptiveChapter1State
    app,c,g,slots=chapter_student
    server=make_server("127.0.0.1",0,app,threaded=True)
    url=f"http://127.0.0.1:{server.server_port}"
    threading.Thread(target=server.serve_forever,daemon=True).start()
    with c.session_transaction() as sess:uid=int(sess["_user_id"])
    def state():
        with app.app_context():
            r=db.session.get(AdaptiveChapter1State,uid)
            return json.loads(r.runs_json)["chapter"]["state"] if r else None
    def canonical(st):
        i=g.items[st["choice"]["operation"]]
        _,q=dispatch_registered_operation(i.domain,i.operation,seed=st["current_seed"])
        return normalize_workbook_presentation(q)
    try:
        for w,h,mobile in [(390,844,True),(1024,768,True),(1440,900,False)]:
            # Only the isolated synthetic student's separate test ledger.
            with app.app_context():
                row=db.session.get(AdaptiveChapter1State,uid)
                if row:db.session.delete(row);db.session.commit()
            b=Browser(tmp_path/f"chapter1-{w}")
            try:
                b.call("Emulation.setDeviceMetricsOverride",width=w,height=h,deviceScaleFactor=1,mobile=mobile)
                cookie=c.get_cookie(app.config["SESSION_COOKIE_NAME"])
                b.call("Network.setCookie",name=cookie.key,value=cookie.value,url=url)
                b.call("Page.navigate",url=url+"/dashboard?"+urlencode(dict(view="curriculum",curriculum="junior_high",volume="數學1上")))
                wait(lambda:b.js("!!document.querySelector('[data-adaptive-chapter1-entry]')"))
                b.click("[data-adaptive-chapter1-entry]")
                wait(lambda:b.js("typeof CHAPTER1_MODE!=='undefined' && CHAPTER1_MODE==='chapter' && typeof currentQuestion!=='undefined' && !!currentQuestion?.question_uid && !isLoadingQuestion"))
                seen=set();previous=None
                for n in range(14):
                    wait(lambda:b.js("!!currentQuestion?.question_uid && !isLoadingQuestion && !document.querySelector('#submit-button').disabled"))
                    st=state();q=canonical(st);i=g.items[st["choice"]["operation"]]
                    assert i.skill not in seen,(w,n,i.skill)
                    seen.add(i.skill)
                    visible=b.js("({uid:currentQuestion.question_uid,skill:currentQuestion.skill_id,op:currentQuestion.problem_type_id,stem:document.querySelector('#question-text').textContent,ink:document.querySelector('#handwriting-canvas').getBoundingClientRect().height,viewport:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth})")
                    assert visible["skill"]==i.skill and visible["op"]==i.operation and visible["ink"]>=100 and visible["scroll"]<=visible["viewport"]+2,visible
                    previous=visible["uid"]
                    expected=q.get("correct_answer",q["answer"])
                    typ=q["answer_contract"]["answer_type"]
                    if typ in ("single_choice","multi_choice"):
                        labels=[x["label"] for x in q["choices"]]
                        want=expected if isinstance(expected,list) else [expected]
                        for label in want:b.click(f"#question-choices button:nth-of-type({labels.index(label)+1})")
                        if typ=="multi_choice":b.click("#submit-button")
                    else:
                        if b.js("!!document.querySelector('#subquestions-container .ml-source-hidden')"):
                            b.click("#ml-toggle-plain-btn")
                        # Use actual rendered controls. For native yes/no button
                        # groups, click the button; for a native select use its
                        # actual options; for numeric fields type visibly.
                        for key,val in expected.items():
                            selector=f"#multi-part-input-{key}"
                            info=b.js(f"""(()=>{{let e=document.querySelector({json.dumps(selector)});if(!e)return null;return {{tag:e.tagName,shown:!!e.getClientRects().length && getComputedStyle(e).visibility!=='hidden',outer:e.parentElement.outerHTML.slice(0,800)}}}})()""")
                            assert info is not None,(i.operation,key)
                            if info["tag"]=="SELECT":
                                if info["shown"]:
                                    # Native select: select existing option and fire change;
                                    # not a direct grading API call.
                                    ok=b.js(f"""(()=>{{let e=document.querySelector({json.dumps(selector)});e.value={json.dumps(str(val))};e.dispatchEvent(new Event('change',{{bubbles:true}}));return e.value==={json.dumps(str(val))}}})()""");assert ok
                                else:
                                    sel=b.js(f"""(()=>{{let e=document.querySelector({json.dumps(selector)});let b=[...e.parentElement.querySelectorAll('button')].find(x=>x.textContent.trim()==={json.dumps(str(val))}||x.dataset.value==={json.dumps(str(val))});if(!b)return null;b.id='chapter1-fixture-option';return '#chapter1-fixture-option'}})()""")
                                    assert sel,info;b.click(sel)
                            else:
                                assert info["shown"],info
                                b.click(selector);b.call("Input.insertText",text=str(val))
                        actual=b.js("collectMultiPartAnswers()")
                        assert all(str(actual[k])==str(v) for k,v in expected.items()),(i.operation,actual,expected)
                        b.click("#submit-button")
                    wait(lambda:((state() or {}).get("last_result") or {}).get("question_uid")==previous and ((state() or {}).get("last_result") or {}).get("correct") is True)
                    if n<13:
                        wait(lambda:b.js("!!currentQuestion?.question_uid && currentQuestion.question_uid!=="+json.dumps(previous)+" && !isLoadingQuestion"))
                assert len(seen)==14
                print("CHAPTER1_BROWSER_PASS",w,h,len(seen))
            finally:b.close()
    finally:server.shutdown()

def test_admin_existing_session_browser(chapter_student,tmp_path,monkeypatch):
    from models import db,User
    from core import adaptive_chapter_runtime as rt
    app,_,g,slots=chapter_student
    assert rt.release_ready()
    monkeypatch.setitem(app.config,"TESTING",False)
    monkeypatch.setitem(app.config,"MATHPROJECT_ENV","production")
    with app.app_context():
        u=User(username="admin",password_hash="fixture",role="teacher")
        db.session.add(u);db.session.commit();uid=u.id
    server=make_server("127.0.0.1",0,app,threaded=True)
    url=f"http://127.0.0.1:{server.server_port}"
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        for w,h,mobile in [(390,844,True),(1440,900,False)]:
            c=app.test_client()
            with c.session_transaction() as sess:
                sess["_user_id"]=str(uid);sess["_fresh"]=True
                for n in range(24):
                    sess[f"junior_workbook_seeds_{n:016x}"]={"a":list(range(30)),"b":list(range(10))}
                assert len(json.dumps(dict(sess)).encode())>3500
            b=Browser(tmp_path/f"existing-admin-{w}")
            try:
                b.call("Emulation.setDeviceMetricsOverride",width=w,height=h,deviceScaleFactor=1,mobile=mobile)
                cookie=c.get_cookie(app.config["SESSION_COOKIE_NAME"])
                b.call("Network.setCookie",name=cookie.key,value=cookie.value,url=url)
                b.call("Page.navigate",url=url+"/dashboard?"+urlencode({"view":"curriculum","curriculum":SCOPE["curriculum"],"volume":SCOPE["volume"]}))
                wait(lambda:b.js("document.querySelectorAll('[data-adaptive-chapter1-entry]').length===1"))
                b.click("[data-adaptive-chapter1-entry]")
                wait(lambda:b.js("typeof currentQuestion!=='undefined'&&!!currentQuestion?.question_uid&&!isLoadingQuestion"))
                assert b.js("document.querySelectorAll('[data-adaptive-pilot-header] a').length===1")
                assert b.js("document.querySelector('#chapter1-return').getClientRects().length===1")
                assert b.js("document.documentElement.scrollWidth<=document.documentElement.clientWidth+2")
            finally:b.close()
    finally:server.shutdown()
