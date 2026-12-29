"""Real headless student interaction via the normal practice page."""
import threading
from urllib.parse import quote
from werkzeug.serving import make_server
from test_jh_adaptive_kg_pilot import student,SKILL
from test_jh_adaptive_navigation import normal_student
from test_jh_adaptive_kg_pilot_browser import Browser,wait

def test_navigation_browser(normal_student,tmp_path):
    app,c,component=normal_student
    server=make_server("127.0.0.1",0,app,threaded=True)
    url=f"http://127.0.0.1:{server.server_port}"
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        for w,h,mobile in [(390,844,True),(1024,768,True),(1440,900,False)]:
            b=Browser(tmp_path/f"nav-chrome-{w}")
            try:
                b.call("Emulation.setDeviceMetricsOverride",width=w,height=h,deviceScaleFactor=1,mobile=mobile)
                cookie=c.get_cookie(app.config["SESSION_COOKIE_NAME"])
                b.call("Network.setCookie",name=cookie.key,value=cookie.value,url=url)
                b.call("Page.navigate",url=url+"/practice/"+quote(SKILL,safe=""))
                wait(lambda:b.js("typeof currentQuestion!=='undefined' && currentQuestion?.problem_type_id==='junior_kx_12_src07' && !isLoadingQuestion && document.querySelector('#nav-start').getClientRects().length"))
                # Normal preview uses actual generated multipart problem. Click
                # the voluntary navigation button (before or after a wrong answer).
                assert b.js("document.querySelector('#handwriting-canvas').getBoundingClientRect().height")>100
                assert b.js("document.querySelector('#nav-start').getBoundingClientRect().height")>=44
                b.click("#nav-start")
                try:
                    wait(lambda:b.js("location.search.includes('navigation=1') && typeof currentQuestion!=='undefined' && !!currentQuestion?.question_uid && document.querySelector('#pilot-stage')?.textContent.includes('小觀念') && !isLoadingQuestion"))
                except AssertionError:
                    print("NAV_CLIENT",b.js("({href:location.href,q:typeof currentQuestion!=='undefined'?currentQuestion:null,loading:typeof isLoadingQuestion!=='undefined'?isLoadingQuestion:null,stem:document.querySelector('#question-text')?.textContent,stage:document.querySelector('#pilot-stage')?.textContent})"))
                    raise
                nav=next(e["navigation"] for e in app.extensions["isolated_adaptive_pilot"].values() if e.get("navigation") and e["navigation"].current)
                if b.js("!!document.querySelector('#subquestions-container .ml-source-hidden')"):
                    b.click("#ml-toggle-plain-btn")
                wait(lambda:b.js("!!document.querySelector('#subquestions-container .multi-part-input')?.getClientRects().length"))
                for i in range(3):
                    q=nav.current
                    wait(lambda:b.js("!isLoadingQuestion && !!document.querySelector('.multi-part-input')"))
                    # Actual DOM typed fields, not a direct call to grading API.
                    values=[str(-int(v)) for v in q["answer"].values()]
                    for key,val in zip(q["answer"],values):
                        b.click(f"#multi-part-input-{key}")
                        b.call("Input.insertText",text=val)
                    assert list(b.js("collectMultiPartAnswers()").values())==values
                    b.click("#submit-button")
                    wait(lambda:nav.current is None)
                    wait(lambda:b.js("!document.querySelector('#next-question-btn').disabled"))
                    b.click("#next-question-btn")
                    if i<2:wait(lambda:nav.current is not None and b.js("!isLoadingQuestion"))
                wait(lambda:b.js("document.querySelector('#question-text').textContent.includes('正負數觀念可能需要補強')"))
                b.click("#nav-support")
                wait(lambda:b.js("document.querySelector('#question-text').textContent.includes('以向東為正')"))
                b.click("#next-question-btn")
                wait(lambda:nav.current is not None and b.js("!isLoadingQuestion"))
                q=nav.current
                for key,val in q["answer"].items():
                    b.click(f"#multi-part-input-{key}");b.call("Input.insertText",text=val)
                b.click("#submit-button")
                wait(lambda:nav.phase=="done")
                wait(lambda:b.js("document.querySelector('#question-text').textContent.includes('回到原本的整數加法')"))
                assert nav.verification is True
                b.click("#nav-back")
                wait(lambda:b.js("!location.search.includes('adaptive_kg_pilot=1') && typeof currentQuestion!=='undefined' && currentQuestion?.problem_type_id==='junior_kx_12_src07' && !isLoadingQuestion"))
                assert b.js("document.documentElement.scrollWidth<=document.documentElement.clientWidth+2")
                print("NAV_BROW_PASS",w,h,nav.verification)
            finally:b.close()
    finally:server.shutdown()
