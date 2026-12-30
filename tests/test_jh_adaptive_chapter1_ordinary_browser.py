"""Actual ordinary wrong answers with prior specific weak evidence → optional remediation → return."""
import json,threading
from urllib.parse import quote
from werkzeug.serving import make_server
from test_jh_adaptive_kg_pilot import student,SKILL
from test_jh_adaptive_chapter1_runtime import chapter_student
from test_jh_adaptive_kg_pilot_browser import Browser,wait
from core.gencode.registered_operation_dispatch import dispatch_registered_operation

def test_ordinary_chapter1_navigation_browser(chapter_student,tmp_path,monkeypatch):
    from models import db,AdaptiveChapter1State
    from core import junior_kangxuan_11_runtime as runtime
    from core.adaptive_chapter_runtime import _version
    from research.adaptive_kg_pilot.chapter1_policy import EvidenceBook,P
    app,c,g,slots=chapter_student
    allowed={"junior_kx_12_src07","junior_kx_11_src04","junior_kx_11_src05","junior_kx_wb_1up_11_b01"}
    monkeypatch.setattr(runtime,"card_catalog",lambda skill:{k:v for k,v in slots.get(skill,{}).items() if v["operation"] in allowed})
    with c.session_transaction() as ses:uid=int(ses["_user_id"])
    server=make_server("127.0.0.1",0,app,threaded=True);url=f"http://127.0.0.1:{server.server_port}"
    threading.Thread(target=server.serve_forever,daemon=True).start()
    def state():
        with app.app_context():
            row=db.session.get(AdaptiveChapter1State,uid)
            return json.loads(row.runs_json)["ordinary"]["state"] if row and "ordinary" in json.loads(row.runs_json) else None
    def canonical(st):
        i=g.items[st["choice"]["operation"]];_,q=dispatch_registered_operation(i.domain,i.operation,seed=st["current_seed"]);return q["answer"]
    def fill(b,values):
        if b.js("!!document.querySelector('#subquestions-container .ml-source-hidden')"):b.click("#ml-toggle-plain-btn")
        for k,v in values.items():b.click(f"#multi-part-input-{k}");b.call("Input.insertText",text=str(v))
        assert b.js("collectMultiPartAnswers()")==values
        b.click("#submit-button")
    try:
        for w,h,mobile in [(390,844,True),(1024,768,True),(1440,900,False)]:
            with app.app_context():
                row=db.session.get(AdaptiveChapter1State,uid)
                if row:db.session.delete(row);db.session.commit()
                # Previous independent wrong observations on two genuine prerequisite
                # operations, not errors on the target skill.
                book=EvidenceBook()
                for n in range(6):
                    op=("junior_kx_11_src04","junior_kx_11_src05")[n%2]
                    book.record(event_id=f"prior-{n}",signature=f"prior-{n}",operation=op,
                        focus=P+"signed-context",fmt="numeric",stratum="integer",verdict=False,
                        independent=True,complete=True,attribution="direct")
                assert book.status(P+"signed-context","integer")=="candidate_weak"
                db.session.add(AdaptiveChapter1State(user_id=uid,graph_version=_version(),
                    book_json=json.dumps(book.export()),runs_json="{}"))
                db.session.commit()
            b=Browser(tmp_path/f"ordinary-ch1-{w}")
            try:
                b.call("Emulation.setDeviceMetricsOverride",width=w,height=h,deviceScaleFactor=1,mobile=mobile)
                cookie=c.get_cookie(app.config["SESSION_COOKIE_NAME"]);b.call("Network.setCookie",name=cookie.key,value=cookie.value,url=url)
                b.call("Page.navigate",url=url+"/practice/"+quote(SKILL,safe=""))
                wait(lambda:b.js("!!currentQuestion?.question_uid && currentQuestion.problem_type_id==='junior_kx_12_src07' && !isLoadingQuestion"))
                original=b.js("currentQuestion.question_uid")
                assert not b.js("document.querySelector('#nav-help').getClientRects().length || document.querySelector('#chapter1NavOffer').getClientRects().length")
                for attempt in range(3):
                    vals=b.js("Object.keys(collectMultiPartAnswers())")
                    fill(b,{k:"999" for k in vals})
                    try:
                        wait(lambda:b.js("window.__navGradeReceivedUid===currentQuestion?.question_uid && document.querySelector('#nav-caption').textContent.includes('卡住')"))
                    except AssertionError:
                        print("NAV_TRIGGER_DEBUG",b.js("({uid:currentQuestion?.question_uid,receipt:window.__navGradeReceivedUid,processing:isProcessing,caption:document.querySelector('#nav-caption')?.textContent,result:document.querySelector('#result-display')?.textContent,modal:document.querySelector('#chapter1NavOffer')?.style.display})"))
                        raise
                    if attempt<2:
                        assert not b.js("document.querySelector('#chapter1NavOffer').getClientRects().length")
                        prev=b.js("currentQuestion.question_uid")
                        b.click("#next-question-btn")
                        wait(lambda:b.js("!!currentQuestion?.question_uid && !isLoadingQuestion") and b.js("currentQuestion.question_uid")!=prev)
                wait(lambda:b.js("document.querySelector('#chapter1NavOffer').getClientRects().length"))
                b.click("#chapter1NavAccept")
                try:
                    wait(lambda:b.js("typeof CHAPTER1_MODE!=='undefined' && CHAPTER1_MODE==='ordinary' && !!currentQuestion?.question_uid && !isLoadingQuestion"))
                except AssertionError:
                    print("ORD_NAV_STATE",b.js("({href:location.href,processing:typeof isProcessing!=='undefined'?isProcessing:null,caption:document.querySelector('#nav-caption')?.textContent,stem:document.querySelector('#question-text')?.textContent,mode:typeof CHAPTER1_MODE!=='undefined'?CHAPTER1_MODE:null})"))
                    raise
                assert b.js("document.querySelectorAll('[data-adaptive-pilot-header] a').length===1")
                assert state()["phase"]=="remediation"
                assert state()["weak"]==P+"signed-context"
                assert state()["diag_attempts"]==[]
                assert b.js("document.querySelector('#chapter1-progress').textContent.includes('0/2')")
                assert b.js("!document.querySelector('#pilot-hint')")
                assert b.js("document.querySelector('.chat-area').getClientRects().length>0 && !document.querySelector('#chat-input').disabled")
                fill(b,canonical(state()))
                wait(lambda:state().get("remediation_streak")==1)
                wait(lambda:state().get("current_uid") is not None and b.js("!!currentQuestion?.question_uid&&!isLoadingQuestion"))
                assert b.js("document.querySelector('#chapter1-progress').textContent.includes('1/2')")
                fill(b,canonical(state()))
                wait(lambda:b.js("!!document.querySelector('#chapter1-back')"))
                assert b.js("document.querySelector('#chapter1-return').hidden")
                b.click("#chapter1-back")
                wait(lambda:b.js("!location.search.includes('adaptive_chapter1') && typeof currentQuestion!=='undefined' && currentQuestion?.problem_type_id==='junior_kx_12_src07'&&!isLoadingQuestion"))
                assert b.js("currentQuestion.question_uid")!=original
                assert b.js("document.documentElement.scrollWidth<=document.documentElement.clientWidth+2")
                print("CH1_ORDINARY_NAV_PASS",w,h)
            finally:b.close()
    finally:server.shutdown()
