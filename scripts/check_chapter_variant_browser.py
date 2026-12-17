"""Headless Chrome release check; only runs against the disposable local app."""
import json
import os
import subprocess
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.parse import urlencode
from urllib.request import urlopen

from werkzeug.serving import make_server


def run_browser(app, client, chromium):
    import websocket
    from unittest.mock import patch
    from core.checkers.choice_label_checker import choice_value_to_label
    from core.session import get_current

    def tutor_fixture(prompt, *, user_question, question_context):
        assert "第一步" in user_question
        assert question_context.strip(), "Tutor did not receive the active question"
        return {"reply": "先找出題目給的已知條件。", "suggested_questions": []}
    blocked={1719,1720,1723,2049,3659,4045,5060,5061,6000,6566,*range(6665,6670),6697,10080}
    for _ in range(24):
        server=make_server("127.0.0.1",0,app,threaded=True)
        if server.server_port not in blocked:break
        server.server_close()
    else:raise RuntimeError("No compatible localhost port for browser.")
    root=f"http://127.0.0.1:{server.server_port}"
    Thread(target=server.serve_forever,daemon=True).start()
    browser=None
    conn=None
    tutor_patch = patch('core.routes.analysis.get_chat_response', side_effect=tutor_fixture)
    tutor_mock = tutor_patch.start()
    with TemporaryDirectory(prefix="mathb-variant-chrome-",ignore_cleanup_errors=True) as profile:
        try:
            browser=subprocess.Popen([chromium,"--headless=new","--disable-gpu","--disable-extensions",
                         "--no-first-run","--remote-debugging-port=0",f"--user-data-dir={profile}","about:blank"],
                         stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                         creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
            file=Path(profile)/"DevToolsActivePort"
            for _ in range(120):
                if file.exists():break
                time.sleep(.1)
            port=file.read_text().splitlines()[0]
            with urlopen(f"http://127.0.0.1:{port}/json/list",timeout=4) as response:
                tabs=json.load(response)
            conn=websocket.create_connection(tabs[0]["webSocketDebuggerUrl"],timeout=9,suppress_origin=True)
            request_id=0
            def cdp(method,**params):
                nonlocal request_id
                request_id+=1
                rid=request_id
                conn.send(json.dumps(dict(id=rid,method=method,params=params)))
                while True:
                    raw=json.loads(conn.recv())
                    if raw.get("id")==rid:
                        if "error" in raw:raise RuntimeError(raw["error"])
                        return raw.get("result",{})
            def js(expression):
                out=cdp("Runtime.evaluate",expression=expression,returnByValue=True)
                return out.get("result",{}).get("value")
            def wait(condition,timeout=12):
                end=time.monotonic()+timeout
                while time.monotonic()<end:
                    value=js(condition)
                    if value:return value
                    time.sleep(.12)
                raise AssertionError((condition, js("""({url:location.href,result:document.querySelector('#result-display')?.innerText,classes:document.querySelector('#result-display')?.className, choices:[...document.querySelectorAll('.choice-option')].map(x=>[x.innerText,x.className,x.disabled])})""")))
            def open_chapter(vol,ch,pos,w,h,dpr=1):
                cdp("Emulation.setDeviceMetricsOverride",width=w,height=h,deviceScaleFactor=dpr,mobile=w<450)
                path="/chapter-self-practice?"+urlencode(dict(volume=f"數學{vol}",chapter=ch,item=pos))
                cdp("Page.navigate",url=root+path)
                wait(f'document.querySelector("#chapter-assessment-position")?.textContent.includes("第 {pos} 題／") && document.querySelectorAll(".choice-option").length === 4')
                assert js("document.documentElement.scrollWidth <= window.innerWidth + 1")
                assert js("Boolean(document.querySelector('#handwriting-canvas') && document.querySelector('#chat-send-button'))")
                assert js("!document.querySelector('#b1-stage-panel,#chapter-review-accuracy')")

            def current_answer_labels():
                key=app.config["SESSION_COOKIE_NAME"]
                cookie=next(c["value"] for c in cdp("Network.getCookies",urls=[root])["cookies"] if c["name"]==key)
                with app.test_request_context(headers={"Cookie":f"{key}={cookie}"}):
                    saved=get_current()
                    answer=str(saved["correct_answer"])
                    if js("!!document.querySelector('.choice-option[aria-pressed]')"):
                        return [c for c in answer.upper() if c in "ABCD"]
                    return [choice_value_to_label(answer,saved["choices"]) or answer]

            def select(label):
                js(f"document.querySelectorAll('.choice-option')[{'ABCD'.index(label)}].click()")

            def check_position(pos):
                return f'document.querySelector("#chapter-assessment-position")?.textContent.includes("第 {pos} 題／")'

            cdp("Network.enable")
            cdp("Network.setBlockedURLs", urls=["https://*"])
            key=app.config["SESSION_COOKIE_NAME"]
            cdp("Network.setCookie",name=key,value=client.get_cookie(key).value,url=root)
            cdp("Page.enable")
            real_mathjax = os.environ.get("MATHB_VERIFY_MATHJAX") == "1"
            if real_mathjax:
                cdp("Network.setBlockedURLs", urls=[])
                for width, height, dpr in ((1280, 900, 1), (390, 844, 3)):
                    cdp("Emulation.setDeviceMetricsOverride", width=width, height=height,
                        deviceScaleFactor=dpr, mobile=width < 450)
                    for src, seed, phrase in ((4709, 0, "兩多項式"), (4654, 7, "兩多項式"), (4657, 7, "綜合除法")):
                        path = "/practice/vh_數學B1_RemainderTheorem?" + urlencode(
                            {"component_id": f"src_{src}", "gen_seed": seed}
                        )
                        cdp("Page.navigate", url=root+path)
                        wait("document.querySelector('#question-text')?.textContent.includes(" + json.dumps(phrase) + ")")
                        wait("document.querySelectorAll('#question-text mjx-container svg').length > 1", timeout=25)
                        wait("Boolean(document.querySelector('#question-text .stem-math-punctuation'))")
                        punctuation = js(r"""(() => {
                            const root = document.querySelector('#question-text');
                            const svgCommas = [...root.querySelectorAll('mjx-container svg text')]
                                .filter(node => node.textContent.includes('，')).length;
                            const paired = [...root.querySelectorAll('.stem-math-punctuation')];
                            let check = 0, outOfOrder = 0;
                            for (const glue of paired) {
                                const text = glue.lastChild;
                                if (text?.nodeType !== Node.TEXT_NODE || text.nodeValue !== '，') continue;
                                check++;
                                const math = glue.firstChild;
                                if (math?.nodeName !== 'MJX-CONTAINER') { outOfOrder++; continue; }
                                const range = document.createRange();
                                range.selectNodeContents(text);
                                const mark = range.getBoundingClientRect();
                                const equation = math.querySelector('svg').getBoundingClientRect();
                                if (mark.right < equation.right - 1 || mark.top > equation.bottom + 4
                                    || mark.bottom < equation.top) outOfOrder++;
                            }
                            const prose = root.cloneNode(true);
                            prose.querySelectorAll('mjx-container').forEach(el => el.replaceWith('【式】'));
                            return {check, svgCommas, outOfOrder, prose:prose.textContent};
                        })()""")
                        assert punctuation["check"] >= 1 and punctuation["svgCommas"] == 0, (src, width, punctuation)
                        assert punctuation["outOfOrder"] == 0, (src, width, punctuation)
                        assert not any(x in punctuation["prose"] for x in ("和，", "與，", "設，")), punctuation
                        print(f"B1_STEM_PUNCTUATION_NATIVE {src} WIDTH={width}", flush=True)
                cdp("Network.setBlockedURLs", urls=["https://*"])
            open_chapter("B1",1,4,390,844)
            item="""({stem:document.querySelector('#question-text').innerText,opts:[...document.querySelectorAll('.choice-option')].map(o=>o.innerText)})"""
            before=js(item)
            assert "中線" in before["stem"]
            assert not js("document.querySelector('img[src*=chapter-self-practice-image]')")
            answer,=current_answer_labels()
            select(next(c for c in "ABCD" if c!=answer))
            wait("document.querySelector('#result-display')?.classList.contains('incorrect')")
            time.sleep(1.4)
            assert js(check_position(4)) and before==js(item)
            js("document.querySelector('#chapter-assessment-reference').click()")
            wait("document.querySelector('#result-display')?.innerText.includes('參考答案')")
            cdp("Page.reload")
            wait("document.querySelectorAll('.choice-option').length === 4")
            assert before==js(item)
            open_chapter("B1",1,5,390,844)
            next_before = js(item)
            open_chapter("B1",1,4,390,844)
            assert js("document.querySelector('#chapter-assessment-header form button').innerText") == "重新出這一題"
            js("document.querySelector('#chapter-assessment-header form button').click()")
            wait('document.querySelector("#chapter-assessment-position")?.textContent.includes("第 4 題／") && document.querySelectorAll(".choice-option").length === 4')
            # The navigation stays at the same URL. Wait for the POST+redirect to display the changed question.
            wait("JSON.stringify(" + item + ") !== " + json.dumps(json.dumps(before, ensure_ascii=False, separators=(',',':'))) + " && document.querySelectorAll('.choice-option').length === 4")
            renewed = js(item)
            assert before != renewed, "current question did not regenerate"
            open_chapter("B1",1,4,390,844)
            assert renewed == js(item), "reload discarded the renewed question"
            select(current_answer_labels()[0])
            wait("document.querySelector('#result-display')?.classList.contains('correct')")
            wait(check_position(5))
            wait("document.querySelectorAll('.choice-option').length === 4")
            assert next_before == js(item), "reshuffling one question changed its neighbour"
            open_chapter("B1",1,21,390,844)
            assert js("Boolean(document.querySelector('#chapter-assessment-header form'))")
            assert not js("document.querySelector('img[src*=chapter-self-practice-image]')")
            # B1 3-2: check the actual student-facing reference panel, not
            # only the generated steps in the API payload.
            if real_mathjax:
                cdp("Network.setBlockedURLs", urls=[])
            reference_steps = "#result-display ol li"
            for pos in range(8, 15):
                open_chapter("B1", 3, pos, 390 if pos % 2 == 0 else 1024,
                             844 if pos % 2 == 0 else 768, dpr=3 if pos % 2 == 0 else 2)
                if real_mathjax:
                    wait("Boolean(document.querySelector('#question-text mjx-container svg'))", timeout=25)
                    assert not js("document.querySelector('#question-text mjx-merror,#question-text [data-mml-node=merror]')")
                answer, = current_answer_labels()
                select(next(label for label in "ABCD" if label != answer))
                wait("document.querySelector('#result-display')?.classList.contains('incorrect')")
                js("document.querySelector('#chapter-assessment-reference').click()")
                wait(f"document.querySelectorAll('{reference_steps}').length >= 2")
                steps = js(f"Array.from(document.querySelectorAll('{reference_steps}'), el => el.innerText)")
                assert js(check_position(pos)), (pos, steps)
                assert all(step.strip() for step in steps), (pos, steps)
                assert not js("document.querySelector('#result-display mjx-merror,#result-display [data-mml-node=merror]')")
                print(f"B1_CH3_REFERENCE_BROWSER Q{pos} STEPS={len(steps)}", flush=True)
            if real_mathjax:
                cdp("Network.setBlockedURLs", urls=["https://*"])
            open_chapter("B2",3,22,390,844)
            unit_before = js(item)
            assert "單位向量" in unit_before["stem"]
            assert all("eo" not in option and "選項" not in option for option in unit_before["opts"])
            js("document.querySelector('#chapter-assessment-header form button').click()")
            wait("JSON.stringify(" + item + ") !== " + json.dumps(json.dumps(unit_before, ensure_ascii=False,separators=(',',':'))) + " && document.querySelectorAll('.choice-option').length === 4")
            real_mathjax = os.environ.get("MATHB_VERIFY_MATHJAX") == "1"
            if real_mathjax:
                cdp("Network.setBlockedURLs", urls=[])
            open_chapter("B2",3,23,390,844,dpr=3)
            if real_mathjax:
                wait("document.querySelectorAll('#question-text mjx-container svg').length >= 9",timeout=25)
                assert js("!document.querySelector('#question-text mjx-merror,#question-text [data-mml-node=merror]')")
                cdp("Network.setBlockedURLs", urls=["https://*"])
            wait("Boolean(document.querySelector('#question-media-container canvas'))")
            stem_source = js("CHAPTER_QUESTION.question_text")
            assert stem_source and r"\angle" in stem_source and r"\overrightarrow{OD}" in stem_source, stem_source
            assert js(r"""(() => {
                const stem = document.querySelector('#question-text');
                return !!stem.querySelector('mjx-container svg') ||
                    /\\angle|\\overrightarrow/.test(stem.textContent);
            })()"""), js("document.querySelector('#question-text').textContent")
            assert js("""(() => {
                const canvas = document.querySelector('#question-media-container canvas');
                const {width, height} = canvas;
                const pixels = canvas.getContext('2d').getImageData(0, 0, width, height).data;
                for (let y = Math.ceil(height * 0.38); y < height; y++) {
                    for (let x = Math.ceil(width * 0.50); x < width; x++) {
                        const i = 4 * (y * width + x);
                        if (pixels[i+3] >= 128 && pixels[i+2] > pixels[i] + 55 && pixels[i+1] < 180) return true;
                    }
                }
                return false;
            })()"""), "HiDPI figure only painted its upper-left corner"
            assert js("""(() => {
                const title = document.querySelector('#chapter-assessment-header #skill-title');
                const progress = document.querySelector('#chapter-assessment-position');
                const actions = document.querySelector('.chapter-assessment-controls');
                const height = el => el.getBoundingClientRect().height;
                const line = el => parseFloat(getComputedStyle(el).lineHeight);
                return [title, progress].every(el => height(el) <= line(el)+2)
                    && actions.getBoundingClientRect().top >= progress.getBoundingClientRect().bottom-1;
            })()"""), "Chapter header splits the progress or shares the mobile controls row"
            assert not js("document.querySelector('img[src*=chapter-self-practice-image]')")
            select(current_answer_labels()[0])
            wait("document.querySelector('#result-display')?.classList.contains('correct')")
            open_chapter("B2",1,16,390,844)
            wait("document.querySelector('#question-media-container img')?.naturalWidth > 0 || Boolean(document.querySelector('#question-media-container canvas'))")
            open_chapter("B3",2,10,1024,768)
            js("document.querySelector('#handwriting-canvas').scrollIntoView({block:'center'})")
            xy=js("""(() => {const r=document.querySelector('#handwriting-canvas').getBoundingClientRect();return [Math.round(r.x+25),Math.round(r.y+32)]})()""")
            x,y=xy
            assert 0 < y < 730
            cdp("Input.dispatchMouseEvent", type="mousePressed", x=x, y=y, button="left", clickCount=1)
            cdp("Input.dispatchMouseEvent", type="mouseMoved", x=x+34, y=y+27, buttons=1)
            cdp("Input.dispatchMouseEvent", type="mouseReleased", x=x+34, y=y+27, button="left", clickCount=1)
            assert js("document.querySelector('#handwriting-canvas').getContext('2d').getImageData(0,0,document.querySelector('#handwriting-canvas').width,document.querySelector('#handwriting-canvas').height).data.some((v,i)=>i%4===3&&v>0)")
            js("""document.querySelector('#chat-input').value='第一步怎麼做？';document.querySelector('#chat-send-button').click();true""")
            wait("document.querySelector('#chat-history').innerText.includes('先找出題目給的已知條件')")
            assert tutor_mock.call_count == 1
            open_chapter("B4",3,5,1024,768)
            wait("document.querySelector('#question-media-container img')?.naturalWidth > 0 || Boolean(document.querySelector('#question-media-container canvas'))")
            image=js("document.querySelector('#question-media-container img')?.src || document.querySelector('#question-media-container canvas')?.toDataURL()")
            open_chapter("B4",3,6,1024,768)
            assert image==js("document.querySelector('#question-media-container img')?.src || document.querySelector('#question-media-container canvas')?.toDataURL()")
            open_chapter("B4",3,16,1024,768)
            good=current_answer_labels()
            assert len(good)>1
            for label in good:select(label)
            assert js("!document.querySelector('#result-display')?.innerText")
            js("document.querySelector('#submit-button').click()")
            wait("document.querySelector('#result-display')?.classList.contains('correct')")
            wait(check_position(17))
            open_chapter("B1",1,24,390,844)
            select(current_answer_labels()[0])
            wait("document.querySelector('#result-display')?.classList.contains('correct')")
            time.sleep(1.4)
            assert js(check_position(24))
            assert js("document.querySelector('#next-question-btn').innerText")=="完成練習"
            if real_mathjax:
                cdp("Network.setBlockedURLs", urls=[])
                for book, chapter, pos, selector, count in (
                    ("B1", 1, 15, "#question-choices", 4),
                    ("B1", 1, 16, "#question-choices", 4),
                    ("B2", 1, 6, "#result-display", 4),
                    ("B3", 3, 11, "#question-choices", 5),
                    ("B3", 3, 13, "#question-choices", 4),
                    ("B3", 3, 15, "#question-text", 1),
                    ("B4", 2, 12, "#question-text", 2),
                ):
                    open_chapter(book, chapter, pos, 390, 844, dpr=3)
                    if selector == "#result-display":
                        js("document.querySelector('#chapter-assessment-reference').click()")
                    wait(f"document.querySelectorAll('{selector} mjx-container svg').length >= {count}", timeout=25)
                    assert js(r"""(() => {
                        const el = document.querySelector(""" + json.dumps(selector) + r""");
                        if (el.querySelector('mjx-merror,[data-mml-node=merror]')) return false;
                        const clone = el.cloneNode(true);
                        clone.querySelectorAll('mjx-container').forEach(el => el.remove());
                        return !/\\\(|\\frac|\uFFFD/.test(clone.textContent);
                    })()"""), (book, chapter, pos, selector)
            return True
        finally:
            tutor_patch.stop()
            if conn:conn.close()
            if browser:
                browser.terminate();browser.wait(timeout=10)
            server.shutdown();server.server_close()
