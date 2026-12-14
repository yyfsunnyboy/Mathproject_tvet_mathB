"""Optional Chromium/Edge check of the actual student page, using a scratch DB.

Set B4_TEST_CHROMIUM to a local Chromium/Edge binary. No provider requests:
the two OCR cases use recorded-shaped synthetic responses and real grading.
"""
import json
import os
from pathlib import Path
import queue
import subprocess
from threading import Thread
import time
from urllib.parse import quote, urlencode
from urllib.request import urlopen

import pytest
from werkzeug.serving import make_server

from _practice_served_question import stored_question
from test_b4_staged_practice import _session, staged_app


class Tab:
    def __init__(self, conn):
        self.conn = conn
        self.id = 0

    def call(self, method, **params):
        self.id += 1
        self.conn.send(json.dumps({"id": self.id, "method": method, "params": params}))
        while True:
            answer = json.loads(self.conn.recv())
            if answer.get("id") == self.id:
                assert "error" not in answer, (method, answer)
                return answer.get("result", {})

    def js(self, expr):
        result = self.call("Runtime.evaluate", expression=expr, returnByValue=True)
        assert "exceptionDetails" not in result, (expr, result)
        return result["result"].get("value")

    def wait(self, expr, seconds=14):
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            try:
                result = self.js(expr)
                if result:
                    return result
            except AssertionError:
                pass
            time.sleep(.12)
        pytest.fail(f"{expr}: {str(self.js('document.body?.innerText')).strip()[:1100]}")


@pytest.fixture
def browser(staged_app, tmp_path):
    binary = os.environ.get("B4_TEST_CHROMIUM")
    if not binary:
        pytest.skip("Set B4_TEST_CHROMIUM for a real browser")
    websocket = pytest.importorskip("websocket")
    app, uid = staged_app
    client = _session(app, uid)
    session_name = app.config["SESSION_COOKIE_NAME"]
    cookie = client.get_cookie(session_name).value
    # On Windows the OS can assign 6665-6669 (and other reserved
    # application ports) to a socket. Chromium rejects HTTP on those ports.
    blocked = {1719, 1720, 1723, 2049, 3659, 4045, 5060, 5061, 6000, 6566,
               *range(6665, 6670), 6697, 10080}
    for _ in range(24):
        server = make_server("127.0.0.1", 0, app, threaded=True)
        if server.server_port not in blocked:
            break
        server.server_close()
    else:
        pytest.fail("Unable to bind a browser-compatible test port")
    base = f"http://127.0.0.1:{server.server_port}"
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()

    profile = tmp_path / "chromium"
    proc = subprocess.Popen([
        binary, "--headless=new", "--disable-gpu", "--disable-extensions",
        "--no-first-run", "--remote-debugging-port=0",
        f"--user-data-dir={profile}", "about:blank",
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    conn = None
    try:
        endpoint = profile / "DevToolsActivePort"
        for _ in range(80):
            if endpoint.exists():
                break
            time.sleep(.15)
        port = endpoint.read_text().splitlines()[0]
        tabs = json.load(urlopen(f"http://127.0.0.1:{port}/json/list", timeout=4))
        conn = websocket.create_connection(tabs[0]["webSocketDebuggerUrl"], timeout=6, suppress_origin=True)
        tab = Tab(conn)
        tab.call("Network.enable")
        tab.call("Network.setBlockedURLs", urls=["https://*"])
        tab.call("Network.setCookie", name=session_name, value=cookie, url=base)
        tab.call("Page.enable")
        yield base, tab
    finally:
        if conn:
            conn.close()
        proc.terminate()
        proc.wait(timeout=10)
        server.shutdown()
        server.server_close()


def _open(tab, base, suffix, **params):
    uri = base + "/practice/" + quote("vh_數學B4_" + suffix) + "?" + urlencode(params)
    tab.call("Page.navigate", url=uri)
    tab.wait("typeof currentQuestion !== 'undefined' && currentQuestion && "
             "currentQuestion.skill_id.endsWith(" + json.dumps("_" + suffix) + ")")
    return tab.js("currentQuestion")


def test_actual_b4_student_dom_shows_media_in_prompt_and_pascal_reference(browser):
    base, tab = browser
    _open(tab, base, "MathematicalExpectationDefinition", gen_seed=19)
    tab.js("document.querySelector('#next-question-btn').click()")
    tab.wait("currentQuestion?.problem_type_id === 'expectation_from_distribution'")
    assert tab.wait("document.querySelector('#question-media-container table')?.rows[0].cells.length") > 2
    assert tab.js("document.querySelector('#question-media-container table').getBoundingClientRect().height") > 0
    _open(tab, base, "CumulativeFrequencyTablesAndGraphs", component_id="src_3830",
          problem_type="cumulative_frequency_graph_reading", gen_seed=19)
    tab.wait("Boolean(document.querySelector('#question-media-container canvas,[id=question-media-container] img'))")
    _open(tab, base, "NormalDistributionAndEmpiricalRule", component_id="src_3859", gen_seed=19)
    tab.wait("""document.querySelectorAll('#question-media-container canvas,#question-media-container img').length === 1
        && [...document.querySelectorAll('#question-media-container img')].every(i=>i.complete && i.naturalWidth>0)""")
    question = _open(tab, base, "CombinationApplications", gen_seed=19)
    for _ in range(4):
        if "polygon" in question["problem_type_id"]:
            break
        prior = json.dumps(question["question_uid"])
        tab.js("document.querySelector('#next-question-btn').click()")
        question = tab.wait("currentQuestion && currentQuestion.question_uid !== " + prior + " && currentQuestion")
    tab.wait("Boolean(document.querySelector('#question-media-container canvas[aria-label*=正多邊形]'))")
    _open(tab, base, "PascalTriangle")
    tab.wait("Boolean(document.querySelector('#b4-fixed-reference-solution'))")
    tab.js("document.querySelector('#b4-fixed-reference-solution').click()")
    tab.wait("document.body.innerText.includes('每列兩端都是 1')")


def test_actual_b4_student_ui_missing_handwriting_field_does_not_mark_assisted(browser, monkeypatch):
    from core.routes import adaptive_api
    base, tab = browser
    replies = queue.Queue()
    monkeypatch.setattr(adaptive_api, "_call_ai_handwriting_checker", lambda *_: replies.get_nowait())
    public = _open(tab, base, "LinearTransformationOfData")
    private = stored_question(public)
    values = list(private["correct_answer"])
    assert len(values) == 6
    complete = f"(1) {values[0]}, {values[1]}\n(2) {values[2]}, {values[3]}\n(3) {values[4]}, {values[5]}"
    partial = complete.rsplit(",", 1)[0]
    tab.js("""(() => { const el = document.getElementById('handwriting-canvas'); const c=el.getContext('2d');
             c.fillStyle='black'; c.fillRect(30,20,90,4); return true; })()""")
    replies.put({"mode": "solution_with_steps", "recognized_answer": partial, "confidence": .98,
                 "feedback": "還沒辨識到第 (3) 小題的答案"})
    tab.js("submitHandwritingAsAnswer(); true")
    tab.wait("document.body.innerText.includes('還沒辨識到')")
    replies.put({"mode": "solution_with_steps", "recognized_answer": complete, "confidence": .98})
    tab.js("submitHandwritingAsAnswer(); true")
    tab.wait("document.body.innerText.includes('手寫答案已由正式判分確認正確。')")
    assert tab.wait("""[...document.querySelectorAll('#b1-stage-panel *')]
                        .some(el=>/^1\\/2$/.test(el.textContent.trim())) ||
                        /基礎\\s*1\\s*\\/\\s*2/.test(document.querySelector('#b1-stage-panel').innerText)""")



def test_actual_b4_student_ui_refuses_wrong_process_even_with_correct_final(browser, monkeypatch):
    from core.routes import adaptive_api
    base, tab = browser
    replies = queue.Queue()
    monkeypatch.setattr(adaptive_api, "_call_ai_handwriting_checker", lambda *_: replies.get_nowait())
    q = _open(tab, base, "ConditionalProbability", gen_seed=19)
    answer = str(stored_question(q)["correct_answer"])
    assert answer == "1/2"
    tab.js("""(() => { const c=document.getElementById('handwriting-canvas').getContext('2d');
             c.fillStyle='black'; c.fillRect(30,20,90,4); return true; })()""")
    reply = {"mode": "final_answer_only", "recognized_answer": answer, "process_correct": True, "confidence": .95}
    replies.put({**reply, "recognized_latex": r"\frac{3}{10}\times\frac{1}{2}+\frac{1}{10}=\frac{1}{2}"})
    tab.js("submitHandwritingAsAnswer(); true")
    tab.wait("document.body.innerText.includes('第 1 行的等式不成立')")
    assert tab.js("document.querySelector('#b1-stage-panel').innerText.includes('0/3')")
    replies.put({**reply, "recognized_latex": r"\frac{2}{4}=\frac{1}{2}"})
    tab.js("submitHandwritingAsAnswer(); true")
    tab.wait("document.body.innerText.includes('手寫答案已由正式判分確認正確。')")
    assert tab.wait("document.querySelector('#b1-stage-panel').innerText.includes('1/3')")



def test_repeated_digit_parity_renders_three_written_fields_on_student_page(browser):
    base, tab = browser
    _open(tab, base, "RepeatedPermutation", gen_seed=19)
    tab.js("document.querySelector('#next-question-btn').click()")
    tab.wait("currentQuestion?.problem_type_id === 'repeated_digit_parity_written'")
    assert tab.wait("document.querySelectorAll('.multi-part-input[data-field-key]').length") == 3
    assert tab.js("document.querySelector('#question-text').innerText.includes('奇數')")
    assert tab.js("!document.querySelector('#fixed-practice-tag')")
