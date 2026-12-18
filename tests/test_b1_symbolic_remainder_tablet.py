from contextlib import closing
import json,os,subprocess,time
from pathlib import Path
from threading import Thread
from urllib.parse import quote
from urllib.request import urlopen
import pytest
import websocket
from werkzeug.serving import make_server
from test_b1_stage_acceptance_repairs import student_entry,REMAINDER
from test_b4_retest_browser import Tab

@pytest.mark.parametrize(("width","height"), [(1024,768),(390,844)])
def test_symbolic_remainder_tablet(student_entry,tmp_path,width,height):
    binary=os.environ.get("B1_TEST_CHROMIUM")
    if not binary:
        pytest.skip("Set B1_TEST_CHROMIUM to run the Chromium touch test")
    app,client,uid,_=student_entry
    from models import TextbookExample, db
    from test_b1_stage_acceptance_repairs import CHAPTER_3,SECTION_32
    with app.app_context():
        db.session.add(TextbookExample(id=4638,skill_id=REMAINDER,source_curriculum="vocational",source_volume="\u6578\u5b78B1",source_chapter=CHAPTER_3,source_section=SECTION_32,source_description="fixture",problem_type="basic_exercise",problem_text="fixture"))
        db.session.commit()
    server=make_server("127.0.0.1",0,app,threaded=True)
    Thread(target=server.serve_forever,daemon=True).start()
    base=f"http://127.0.0.1:{server.server_port}"
    profile=tmp_path/"chrome"
    p=subprocess.Popen([binary,"--headless=new","--disable-gpu","--no-first-run","--remote-debugging-port=0",f"--user-data-dir={profile}","about:blank"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        dl=profile/"DevToolsActivePort"
        for _ in range(100):
            if dl.exists():break
            time.sleep(.1)
        port=dl.read_text().splitlines()[0]
        tabs=json.load(urlopen(f"http://127.0.0.1:{port}/json/list",timeout=5))
        with closing(websocket.create_connection(tabs[0]["webSocketDebuggerUrl"], timeout=6,suppress_origin=True)) as ws:
            tab=Tab(ws)
            tab.call("Network.enable")
            tab.call("Network.setBlockedURLs",urls=["https://*"])
            sn=app.config["SESSION_COOKIE_NAME"]
            tab.call("Network.setCookie",name=sn,value=client.get_cookie(sn).value,url=base)
            tab.call("Page.enable")
            tab.call("Emulation.setDeviceMetricsOverride",width=width,height=height,deviceScaleFactor=2,mobile=width<450)
            tab.call("Emulation.setTouchEmulationEnabled",enabled=True,maxTouchPoints=5)
            tab.call("Page.navigate",url=base+"/practice/"+quote(REMAINDER)+"?component_id=src_4638&gen_seed=7")
            tab.wait("document.querySelectorAll('input.multi-part-input').length===2")
            tab.wait("document.querySelectorAll('math-field.ml-variant-multipart').length===2",seconds=5)
            def tap(element):
                xy=tab.wait("(()=>{const r=("+element+")?.getBoundingClientRect();return r?.height?[r.x+r.width/2,r.y+r.height/2]:null})()")
                x,y=xy
                tab.call("Input.dispatchTouchEvent",type="touchStart",touchPoints=[dict(x=x,y=y)])
                tab.call("Input.dispatchTouchEvent",type="touchEnd",touchPoints=[])
                time.sleep(.30)  # Let the drawer transition/scroll and MathLive input event settle.
            def key(label,cls):
                tap("[...document.querySelectorAll(" + json.dumps(cls) + ")].find(b=>b.textContent===" + json.dumps(label) + ")")
            for i, digits in enumerate(("\u22122","1"),1):
                tap(f"document.querySelector('#multi-part-input-part_{i}+math-field')")
                tab.wait("document.querySelector('#ml-math-drawer')?.classList.contains('ml-drawer-open')",seconds=5)
                key("f(",".ml-smart-chip")
                for ch in digits:
                    key(ch,".ml-drawer-panel.active .ml-key")
            time.sleep(.4)
            values=tab.js("[...document.querySelectorAll('input.multi-part-input, math-field.ml-variant-multipart')].map(el=>[el.value,el.className,el===document.activeElement])")
            assert [row[0] for row in values[::2]]==["f(-2)","f(1)"],values
            tap("[...document.querySelectorAll('.ml-drawer-actions button')].find(b=>b.classList.contains('ml-action-submit'))")
            tab.wait("document.querySelector('#result-display').innerText.includes('\u7b54\u5c0d\u4e86')")
    finally:
        p.terminate();p.wait(timeout=10)
        server.shutdown();server.server_close()

def test_only_symbolic_remainder_text_checker_gets_math_control():
    source = r"""
const assert = require('node:assert/strict');
const renderer = require('./static/js/multipart_field_renderer.js');
const skill_id = 'vh_\u6578\u5b78B1_RemainderTheorem';
const answer_contract = { parts: [{key:'part_1', checker:'text_short_checker'},
                                  {key:'part_2', checker:'text_short_checker'}] };
const problem_type_id = 'remainder_theorem_state_symbolic';
const snapshot = {skill_id, problem_type_id, answer_contract};
for (const p of renderer.resolveFields(snapshot)) {
  assert.equal(renderer.controlKind(p), 'expression');
  assert.equal(p.checker, 'text_short_checker');
}
for (const payload of [{...snapshot, skill_id: 'other'},
                       {...snapshot, problem_type_id: 'other'}]) {
  assert(renderer.resolveFields(payload).every(p => renderer.controlKind(p) === 'text'));
}
"""
    root = Path(__file__).resolve().parents[1]
    subprocess.run(["node", "-e", source], cwd=root, check=True)
