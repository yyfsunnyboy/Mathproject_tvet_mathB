"""Real MathLive input events and the ordinary practice check_answer endpoint."""
import json, threading
from urllib.parse import quote
from werkzeug.serving import make_server
from test_jh_adaptive_kg_pilot import student
from test_jh_adaptive_chapter1_runtime import chapter_student
from test_jh_adaptive_kg_pilot_browser import Browser,wait
from core.domain.promoted.junior_kangxuan_11_numbers.domain import generate

def test_mathlive_number_line_reported_pair(chapter_student,tmp_path,monkeypatch):
    from core import junior_kangxuan_11_runtime as runtime
    app,c,g,slots=chapter_student
    op="junior_kx_11_src10"; item=g.items[op]
    seed=next(n for n in range(100) if generate(10,n)["correct_answer"]=={"part_1":"5/3","part_2":"-7/5"})
    monkeypatch.setattr(runtime,"card_catalog",lambda skill:{k:v for k,v in slots.get(skill,{}).items() if v["operation"]==op})
    original_variant=runtime.variant
    monkeypatch.setattr(runtime,"variant",lambda slot,s,**kw:original_variant(slot,seed,**kw) if slot.get("operation")==op else original_variant(slot,s,**kw))
    server=make_server("127.0.0.1",0,app,threaded=True);url=f"http://127.0.0.1:{server.server_port}"
    threading.Thread(target=server.serve_forever,daemon=True).start()
    try:
        for w,h,mobile in [(1440,900,False),(390,844,True)]:
            b=Browser(tmp_path/f"mixed-{w}")
            try:
                b.call("Emulation.setDeviceMetricsOverride",width=w,height=h,deviceScaleFactor=1,mobile=mobile)
                cookie=c.get_cookie(app.config["SESSION_COOKIE_NAME"]);b.call("Network.setCookie",name=cookie.key,value=cookie.value,url=url)
                b.call("Page.navigate",url=url+"/practice/"+quote(item.skill,safe=""))
                wait(lambda:b.js("!!currentQuestion?.question_uid && currentQuestion.problem_type_id==='junior_kx_11_src10' && !isLoadingQuestion && document.querySelectorAll('math-field.ml-variant-multipart').length===2"))
                values=[r"1\frac{2}{3}",r"-1\frac{2}{5}"]
                b.js("(()=>{const fields=[...document.querySelectorAll('math-field.ml-variant-multipart')];const values="+json.dumps(values)+";fields.forEach((mf,i)=>{mf.setValue(values[i],{silenceNotifications:true});mf.dispatchEvent(new Event('input',{bubbles:true,composed:true}));});return true;})()")
                assert b.js("collectMultiPartAnswers()")=={"part_1":"1 2/3","part_2":"-1 2/5"}
                b.click("#submit-button")
                wait(lambda:b.js("document.querySelector('#result-display').classList.contains('correct') || document.querySelector('#result-display').textContent.includes('答對')"))
            finally:b.close()
    finally:server.shutdown()
