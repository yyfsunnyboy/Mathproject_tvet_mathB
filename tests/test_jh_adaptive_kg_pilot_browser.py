"""Headless local Chromium student interaction on isolated Flask fixture."""
from pathlib import Path
import json, subprocess,time,threading,base64
from urllib.parse import urlencode
import pytest,requests,websocket
from werkzeug.serving import make_server
from test_jh_adaptive_kg_pilot import student,SCOPE,SKILL,ENTRY

def wait(fn,seconds=20):
    end=time.monotonic()+seconds
    while time.monotonic()<end:
        try:
            result=fn()
            if result:return result
        except (requests.RequestException,RuntimeError,ValueError):pass
        time.sleep(.15)
    raise AssertionError("browser wait expired")

class Browser:
    def __init__(self,root):
        binary=Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
        assert binary.exists()
        self.root=root
        self.proc=subprocess.Popen([str(binary),"--headless=new","--disable-gpu","--no-first-run","--no-default-browser-check","--remote-debugging-port=0","--remote-allow-origins=*","--user-data-dir="+str(root),"about:blank"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
        self.ws=None
        port=int(wait(lambda:(root/"DevToolsActivePort").read_text().splitlines()[0] if (root/"DevToolsActivePort").exists() else None))
        tab=wait(lambda:next((v for v in requests.get(f"http://127.0.0.1:{port}/json/list",timeout=2).json() if v["type"]=="page"),None))
        self.ws=websocket.create_connection(tab["webSocketDebuggerUrl"],timeout=30)
        self.i=0
        self.events=[]
        self.call("Page.enable");self.call("Runtime.enable");self.call("Network.enable")
        self.call("Network.setBlockedURLs",urls=["https://*","http://*google*","http://*cdn*"])
    def call(self,method,**params):
        self.i+=1;self.ws.send(json.dumps(dict(id=self.i,method=method,params=params)))
        while True:
            e=json.loads(self.ws.recv())
            if e.get("id")==self.i:
                if "error" in e:raise RuntimeError(e)
                return e.get("result",{})
            if e.get("method") in ("Runtime.exceptionThrown","Network.requestWillBeSent"):self.events.append(e)
    def js(self,expr):
        r=self.call("Runtime.evaluate",expression=expr,returnByValue=True,awaitPromise=True)
        if "exceptionDetails" in r:raise RuntimeError(r["exceptionDetails"])
        return r.get("result",{}).get("value")
    def click(self,selector):
        xy=wait(lambda:self.js(f"""(()=>{{const e=document.querySelector({json.dumps(selector)});if(!e||e.disabled)return null;e.scrollIntoView({{block:'center',behavior:'instant'}});const r=e.getBoundingClientRect();const x=r.x+r.width/2,y=r.y+r.height/2;return e.contains(document.elementFromPoint(x,y))?[x,y]:null}})()"""),5)
        assert xy,selector
        for typ in ("mousePressed","mouseReleased"):self.call("Input.dispatchMouseEvent",type=typ,x=xy[0],y=xy[1],button="left",clickCount=1)
    def close(self):
        if self.ws:
            try:self.call("Browser.close")
            except Exception:pass
            self.ws.close()
        try:self.proc.wait(timeout=6)
        except subprocess.TimeoutExpired:self.proc.terminate();self.proc.wait(timeout=6)

def test_browser_pilot(student,tmp_path):
    app,client=student
    # Explicit loopback-only ephemeral listener, not formal service.
    server=make_server("127.0.0.1",0,app,threaded=True)
    url=f"http://127.0.0.1:{server.server_port}"
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    records=[]
    try:
        for w,h,touch in [(390,844,True),(1024,768,True),(1440,900,False)]:
            c=app.test_client()
            with client.session_transaction() as sess:uid=sess["_user_id"]
            with c.session_transaction() as sess:sess["_user_id"]=uid;sess["_fresh"]=True
            r=c.get(ENTRY,query_string=SCOPE,follow_redirects=True)
            assert r.status_code==200
            with c.session_transaction() as sess:token=sess["adaptive_pilot_token"]
            cookie=c.get_cookie(app.config["SESSION_COOKIE_NAME"])
            b=Browser(tmp_path/f"chrome-{w}")
            try:
                b.call("Emulation.setDeviceMetricsOverride",width=w,height=h,deviceScaleFactor=1,mobile=touch)
                b.call("Emulation.setTouchEmulationEnabled",enabled=touch)
                b.call("Network.setCookie",name=cookie.key,value=cookie.value,url=url)
                b.call("Page.navigate",url=url+"/dashboard?"+urlencode({"view":"curriculum","curriculum":SCOPE["curriculum"],"volume":SCOPE["volume"]}))
                wait(lambda:b.js("!!document.querySelector('[data-adaptive-pilot-entry]')"))
                b.click("[data-adaptive-pilot-entry]")
                wait(lambda:b.js("typeof currentQuestion!=='undefined' && !!currentQuestion?.question_uid && !isLoadingQuestion"))
                state=app.extensions["isolated_adaptive_pilot"][token]["state"]
                q=state.current
                before=b.js("""(()=>{const ink=document.querySelector('#handwriting-canvas').getBoundingClientRect();const sub=document.querySelector('#submit-button').getBoundingClientRect();return {width:document.documentElement.clientWidth,scrollWidth:document.documentElement.scrollWidth,ink:[ink.width,ink.height],submit:[sub.width,sub.height],title:document.querySelector('#skill-title').textContent.trim(),question:document.querySelector('#question-text').textContent.trim(),analyze:document.querySelector('#analyze-handwriting-button').disabled}})()""")
                print(w,before)
                assert before["ink"][0]>100 and before["ink"][1]>100 and before["submit"][0]>35 and before["submit"][1]>=44
                assert before["scrollWidth"]<=before["width"]+2
                assert before["analyze"] and "異號整數加法" in before["title"]
                assert b.js("document.querySelector('#next-question-btn').disabled")
                assert b.js("getComputedStyle(document.getElementById('streak-counter')).display")=="none"
                (tmp_path/f"adaptive-{w}-question.png").write_bytes(base64.b64decode(b.call("Page.captureScreenshot",format="png")["data"]))
                ink=b.js("""(()=>{const e=document.querySelector('#handwriting-canvas');e.scrollIntoView({block:'center',behavior:'instant'});const r=e.getBoundingClientRect();return [r.x+30,r.y+30]})()""")
                b.call("Input.dispatchMouseEvent",type="mousePressed",x=ink[0],y=ink[1],button="left",clickCount=1)
                for i in range(1,5):b.call("Input.dispatchMouseEvent",type="mouseMoved",x=ink[0]+i*6,y=ink[1]+i*4,button="left",buttons=1)
                b.call("Input.dispatchMouseEvent",type="mouseReleased",x=ink[0]+24,y=ink[1]+16,button="left",clickCount=1)
                wait(lambda:b.js("(()=>{const c=document.querySelector('#handwriting-canvas');let d=c.getContext('2d').getImageData(0,0,c.width,c.height).data;for(let i=0;i<d.length;i+=4)if(d[i+3]>0&&d[i]<220&&d[i+1]<220&&d[i+2]<220)return true;return false})()"))
                b.click("button[title='清除全部']")
                b.click("#customConfirmOkButton")
                # First missing, then wrong, then diagnostic native choice.
                b.click("#submit-button")
                wait(lambda:"請先輸入答案" in (b.js("document.querySelector('#result-display').textContent") or ""))
                assert not state.tracker.probabilities
                b.click("#ml-toggle-plain-btn")
                wait(lambda:b.js("!!document.querySelector('#answer-input').getClientRects().length && getComputedStyle(document.querySelector('#answer-input')).visibility==='visible'"))
                b.click("#answer-input");b.call("Input.insertText",text=str(int(q["answer"])+1))
                assert b.js("document.querySelector('#answer-input').value")==str(int(q["answer"])+1)
                b.click("#submit-button")
                wait(lambda:state.phase=="diagnosis")
                wait(lambda:b.js("!document.querySelector('#next-question-btn').disabled"))
                b.click("#next-question-btn")
                wait(lambda:b.js("currentQuestion?.pilot_phase==='diagnosis' || document.querySelector('#pilot-stage').textContent.includes('小觀念')"))
                wait(lambda:b.js("!isLoadingQuestion && !!document.querySelector('#question-choices button')"))
                d=state.current
                labels=b.js("Array.from(document.querySelectorAll('#question-choices button')).map(x=>({text:x.textContent,html:x.outerHTML.slice(0,250)}))")
                print("choices",labels)
                assert len(labels)==3
                (tmp_path/f"adaptive-{w}-diagnosis.png").write_bytes(base64.b64decode(b.call("Page.captureScreenshot",format="png")["data"]))
                # Click a wrong option (native choice auto-submit may be enabled).
                wrong=next(i for i,c in enumerate(d["choices"]) if c["label"]!=d["answer"])
                b.click(f"#question-choices button:nth-of-type({wrong+1})")
                wait(lambda:state.current is None or b.js("!document.querySelector('#submit-button').disabled"),5)
                if state.current is not None and not b.js("pilotBusy"):b.click("#submit-button")
                wait(lambda:state.current is None)
                wait(lambda:b.js("!document.querySelector('#next-question-btn').disabled"))
                b.click("#next-question-btn")
                wait(lambda:b.js("document.querySelector('#question-text').textContent.includes('回到整數加法')"))
                b.click("#question-text button:first-of-type")
                wait(lambda:b.js("document.querySelector('#question-text').textContent.includes('正數')"))
                b.click("#next-question-btn")
                wait(lambda:b.js("document.querySelector('#pilot-stage').textContent.includes('回到目標') && !isLoadingQuestion"))
                assert state.current["phase"]=="verification"
                # Pause/resume then a hinted answer, no independent update.
                b.click("#pilot-pause");wait(lambda:state.paused)
                b.click("#pilot-pause");wait(lambda:not state.paused and b.js("!isLoadingQuestion"))
                b.click("#pilot-hint");wait(lambda:state.current["instance_id"] in state.hints)
                before_evidence=dict(state.tracker.observations)
                current=state.current
                b.click("#answer-input");b.call("Input.insertText",text=current["answer"])
                assert b.js("document.querySelector('#answer-input').value")==current["answer"]
                b.click("#submit-button")
                wait(lambda:state.current is None or state.current["instance_id"]!=current["instance_id"])
                assert state.tracker.observations==before_evidence
                for i in range(3):
                    wait(lambda:state.current is not None and b.js("!isLoadingQuestion && !!currentQuestion && !document.querySelector('#submit-button').disabled"))
                    verified=state.current
                    b.click("#answer-input");b.call("Input.insertText",text=verified["answer"])
                    assert b.js("document.querySelector('#answer-input').value")==verified["answer"]
                    b.click("#submit-button")
                    wait(lambda:state.current is None or state.current["instance_id"]!=verified["instance_id"])
                wait(lambda:state.phase=="done" and b.js("document.querySelector('#question-text').textContent.includes('本次練習完成')"))
                assert len(state.verified_strata)==3
                assert all(e["valid_solving_ms"] is None for e in state.log if e["kind"]=="timing")
                paths=[e["params"]["request"]["url"] for e in b.events if e["method"]=="Network.requestWillBeSent"]
                assert not any(p.startswith(url+"/check_answer") or p.startswith(url+"/get_next_question") or p.startswith(url+"/chat_ai") or p.startswith(url+"/analyze_handwriting") for p in paths)
                cap=b.call("Page.captureScreenshot",format="png",captureBeyondViewport=False)
                (tmp_path/f"adaptive-{w}.png").write_bytes(base64.b64decode(cap["data"]))
                b.click("#question-text button");wait(lambda:app.extensions["isolated_adaptive_pilot"][token]["state"] is not state)
                wait(lambda:b.js("!!currentQuestion && !isLoadingQuestion"))
                assert app.extensions["isolated_adaptive_pilot"][token]["state"].serial==1
                records.append(dict(restart=True,viewport=[w,h],layout=before,submitted=True,diagnostic=True,offer=True,pause_resume=True,hint_exclusion=True,final_verification=True,scratchpad=True,regular_api_calls=0))
            finally:b.close()
    finally:server.shutdown();thread.join(timeout=5)
    (tmp_path/"pilot_browser_qa.json").write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding="utf8")
    print("PILOT_BROWSER_RESULTS",json.dumps(records,ensure_ascii=False),"screenshots",str(tmp_path))
