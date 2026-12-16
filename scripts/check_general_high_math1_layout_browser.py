"""Chrome smoke for compact Math 1 question presentation on a disposable copy."""
import argparse
from contextlib import closing
import json
import logging
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory
from threading import Thread
import time
from urllib.parse import urlencode
from urllib.request import urlopen

from werkzeug.serving import make_server
import websocket

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("snapshot", type=Path)
parser.add_argument("--chrome", required=True)
args = parser.parse_args()
source = args.snapshot.resolve()
if not source.is_file() or source == ROOT / "instance/kumon_math.db":
    parser.error("Use a verified copy, never the live database.")
logging.disable(logging.CRITICAL)

with TemporaryDirectory(prefix="mathb-layout-", ignore_cleanup_errors=True) as tmp:
    folder = Path(tmp)
    dbpath = folder / "candidate.db"
    with closing(sqlite3.connect(source.as_uri() + "?mode=ro&immutable=1", uri=True)) as src, closing(sqlite3.connect(dbpath)) as dst:
        src.backup(dst)
    os.environ.update(MATHPROJECT_DATABASE_URI="sqlite:///" + dbpath.as_posix(),
                      SECRET_KEY="local-layout-verification-key-only", SEED_DB_ONLY="1")
    from app import create_app
    from models import User, db

    app = create_app(production=True)
    app.config.update(TESTING=True, SESSION_COOKIE_SECURE=False)
    with app.app_context():
        assert Path(db.engine.url.database).resolve() == dbpath
        user = User(username="compact-stem-test", password_hash="unused", role="student", curriculum_code="general")
        db.session.add(user)
        db.session.commit()
        uid = user.id
    fixture = app.test_client()
    with fixture.session_transaction() as session:
        session.update(_user_id=str(uid), _fresh=True, current_curriculum="general")
    server = make_server("127.0.0.1", 0, app, threaded=True)
    root = f"http://127.0.0.1:{server.server_port}"
    Thread(target=server.serve_forever, daemon=True).start()
    profile = folder / "chrome"
    conn = None
    browser = subprocess.Popen([args.chrome, "--headless=new", "--disable-gpu", "--disable-extensions", "--no-first-run",
                                "--remote-debugging-port=0", f"--user-data-dir={profile}", "about:blank"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                               creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    try:
        active = profile / "DevToolsActivePort"
        for _ in range(100):
            if active.exists():
                break
            time.sleep(.1)
        with urlopen(f"http://127.0.0.1:{active.read_text().splitlines()[0]}/json/list", timeout=5) as response:
            targets = json.load(response)
        target = next(item for item in targets if item["type"] == "page")
        conn = websocket.create_connection(target["webSocketDebuggerUrl"], timeout=12, suppress_origin=True)
        request_id = 0

        def cdp(method, **params):
            global request_id
            request_id += 1
            rid = request_id
            conn.send(json.dumps(dict(id=rid, method=method, params=params)))
            while True:
                event = json.loads(conn.recv())
                if event.get("id") == rid:
                    if "error" in event:
                        raise RuntimeError(event["error"])
                    return event.get("result", {})

        def js(expression):
            return cdp("Runtime.evaluate", expression=expression, returnByValue=True).get("result", {}).get("value")

        def wait(expression, timeout=12):
            cutoff = time.monotonic() + timeout
            while time.monotonic() < cutoff:
                if ret := js(expression):
                    return ret
                time.sleep(.12)
            raise AssertionError((expression, js("({text:document.querySelector('#question-text')?.innerText,layout:typeof CHAPTER_QUESTION!=='undefined'&&CHAPTER_QUESTION?.question_layout,module:typeof window.GeneralHighCompactStem,logs:window.__layoutLogs})")))

        def open_item(chapter, pos, width, height, dpr):
            cdp("Emulation.setDeviceMetricsOverride", width=width, height=height, deviceScaleFactor=dpr, mobile=width < 450)
            query = urlencode({"volume": "數學1", "chapter": chapter, "item": pos})
            cdp("Page.navigate", url=root + "/chapter-self-practice?" + query)
            wait("Boolean(document.querySelector('#question-text .gh-compact-stem'))")

        pixels = """(id) => {
          const c = document.getElementById(id);
          if (!c || !c.width || !c.height) return 0;
          const d = c.getContext('2d').getImageData(0,0,c.width,c.height).data;
          let n=0; for(let i=0;i<d.length;i+=4) if(d[i+3] && Math.min(d[i],d[i+1],d[i+2])<210) n++;
          return n;
        }"""
        bg = f"({pixels})('drawing-background-canvas')"
        ink = f"({pixels})('handwriting-canvas')"
        cdp("Network.enable")
        cdp("Network.setBlockedURLs", urls=["https://*"])
        key = app.config["SESSION_COOKIE_NAME"]
        cdp("Network.setCookie", name=key, value=fixture.get_cookie(key).value, url=root)
        cdp("Page.enable")
        cdp("Page.addScriptToEvaluateOnNewDocument",source="""window.__layoutLogs=[]; for(const k of ['warn','error']) {
             const original=console[k]; console[k]=(...args)=>{window.__layoutLogs.push(args.map(x=>x?.stack||String(x))); original(...args);};
        }""")

        cdp("Page.addScriptToEvaluateOnNewDocument", source="""
            window.__chapterErrors = [];
            addEventListener('error', e => window.__chapterErrors.push(e.message));
        """)
        # Follow the real basic-to-advanced button and solve from visible
        # givens. Do not use raw choice payloads to compensate for broken text.
        import re
        from fractions import Fraction
        cdp("Emulation.setDeviceMetricsOverride", width=1360, height=900, deviceScaleFactor=1, mobile=False)
        cdp("Page.navigate", url=root + "/practice/gh_PointDivisionFormulaOnNumberLine")
        wait("Boolean(currentQuestion?.question_text && document.querySelectorAll('.multi-part-input').length===2)")
        # The isolated browser blocks the MathJax CDN. Resolve the renderer's
        # offline startup queue so the real verdict flow is not stuck waiting.
        # Keeping the source TeX intact also lets us assert < survived HTML.
        js("""(() => {
          window.MathJax = {startup:{promise:Promise.resolve()}, typesetPromise:()=>Promise.resolve()};
          return true;
        })()""")
        basic = js("currentQuestion.question_text")
        a, b = map(Fraction, re.search(r"A\((-?\d+)\).*?B\((-?\d+)\)", basic, re.S).groups())
        lines = re.split(r"\n\s*\([12]\)\s*", basic.replace("$", ""))
        def ratio(line, point):
            parts = re.search(r"=(\d+):(\d+)", line)
            if parts:
                return tuple(map(Fraction, parts.groups()))
            multiple = re.search(r"=\s*(\d+)\\overline\{B" + point + r"\}", line)
            assert multiple, basic
            return Fraction(multiple[1]), Fraction(1)
        m, n = ratio(lines[1], "P")
        h, k = ratio(lines[2], "Q")
        answers = [str((n*a+m*b)/(m+n)), str((h*b-k*a)/(h-k))]
        js("""(() => {
          const a = %s;
          [...document.querySelectorAll('.multi-part-input')].forEach((e,i) => {
             e.value = a[i]; e.dispatchEvent(new Event('input', {bubbles:true}));
          });
          document.getElementById('submit-button').click();
        })()""" % json.dumps(answers))
        wait("document.querySelector('#b1-stage-stop')?.hidden === false", timeout=25)
        assert js("document.getElementById('b1-stage-continue').innerText") == "繼續練進階"
        js("document.getElementById('b1-stage-continue').click()")
        wait("Boolean(currentQuestion?.question_text && document.querySelectorAll('#question-choices .choice-option').length===6)")
        assert js("!location.search.includes('review_stage')")
        assert js("document.querySelector('[data-b1-stage-counter=advanced]').textContent.includes('0/1')")
        values = {name: Fraction(int(coeff), int(total)) for name, coeff, total in re.findall(
            r"([PQR])=\\frac\{\d+a\+(\d+)b\}\{(\d+)\}", js("currentQuestion.question_text")
        )}
        assert len(set(values.values())) == 3
        target_order = "<".join(sorted(values, key=values.get))
        visible = js("[...document.querySelectorAll('#question-choices .choice-option')].map(e=>e.textContent)")
        order_matches = [re.search(r"[PQR]\s*<\s*[PQR]\s*<\s*[PQR]", raw) for raw in visible]
        assert all(order_matches), visible
        orders = [re.sub(r"\s+", "", match[0]) for match in order_matches]
        assert len(set(orders)) == 6 and orders.count(target_order) == 1, orders
        idx = orders.index(target_order)
        js(f"document.querySelectorAll('#question-choices .choice-option')[{idx}].click()")
        wait("document.querySelector('[data-b1-stage-counter=advanced]').textContent.includes('1/1')")
        cdp("Page.reload")
        wait("document.querySelector('[data-b1-stage-counter=advanced]')?.textContent.includes('1/1')")
        print("Number-line order: six complete visible options; actual Continue button and correct answer award one persistent advanced mastery.", flush=True)

        open_item("單元2 絕對值", 1, 1360, 900, 1)
        from core.gencode.answer_grading import grade_answer_for_current_question
        from core.practice_question_store import _STORE, _STORE_LOCK
        question_uid = js("CHAPTER_QUESTION.question_uid")
        with _STORE_LOCK:
            stored = dict(next(rows[question_uid] for rows in _STORE.values() if question_uid in rows))
        correct = next(i for i, label in enumerate("AB")
                       if grade_answer_for_current_question(label, stored, stored["skill_id"])["correct"])
        js(f"document.querySelectorAll('.choice-option')[{1 - correct}].click()")
        wait("""location.search.endsWith('item=1') && resultDisplay.textContent.includes('再試一次')
                && [...document.querySelectorAll('.choice-option')].every(b => !b.disabled)""")
        assert not js("window.__chapterErrors"), js("window.__chapterErrors")
        js(f"document.querySelectorAll('.choice-option')[{correct}].click()")
        wait("new URL(location.href).searchParams.get('item') === '2'")
        print("Desktop: wrong true/false stays with retry; correction advances.", flush=True)

        # The exact failure class from UAT: a malformed recognized answer
        # gives 'invalid input', then an incorrectly linked tutor call gives 409.
        # Issue and grade questions through the real student HTTP endpoints.
        from unittest.mock import patch
        handwriting = app.test_client()
        with handwriting.session_transaction() as sess:
            sess.update(_user_id=str(uid), _fresh=True, current_curriculum="general")
        skill = "gh_RemainderTheorem"
        last_uid = ""
        for seed in (31, 88):
            q = handwriting.get("/get_next_question", query_string={
                "skill": skill, "mode": "type_rotation", "gen_seed": seed,
                "component_id": "src_12525", "level": 1,
            }).get_json()
            question_uid = q["question_uid"]
            assert question_uid != last_uid
            last_uid = question_uid
            base = {"skill_id": skill, "question_uid": question_uid,
                    "handwriting_submission_id": f"remainder-{seed}"}
            # A nonempty test image and mocked recognizer exercise the real
            # owner/session lookup without calling external vision.
            with patch("core.routes.adaptive_api._call_ai_handwriting_checker",
                       return_value={"recognized_answer": "1", "completion_state": "in_progress"}) as recognizer:
                response = handwriting.post("/api/practice/ai-check-handwriting",
                                            json=dict(base, image_base64="AAAA"))
                assert response.status_code == 200 and recognizer.call_count == 1
            grade = handwriting.post("/check_answer", json=dict(base, answer=None))
            assert grade.status_code == 200 and grade.json["invalid_input"], grade.json
            assert grade.json["handwriting_tutor_can_link_grade"] is False
            # Demonstrate the very same question and submission id produce 409
            # only if the client tries to link a nonexistent checker verdict.
            tutor = handwriting.post("/analyze_handwriting",
                                     json=dict(base, normalized_answer="1"))
            assert tutor.status_code == 409 and tutor.json["reason"] == "checker_result_not_for_current_submission"
            unlinked = handwriting.post("/analyze_handwriting",
                                         json={"question_uid": question_uid, "normalized_answer": "1"})
            assert unlinked.status_code != 409 and not unlinked.json.get("stale_handwriting_submission")
        print("Remainder theorem: two fresh questions resolve; invalid input cannot claim an official grade.", flush=True)

        open_item("單元5 直線方程式", 18, 1360, 900, 1)
        wait(f"{bg} > 100")
        assert js("document.querySelectorAll('.gh-stem-row').length === 2")
        assert js("document.querySelectorAll('.gh-stem-item').length === 3")
        assert js("!document.querySelector('#question-media-container canvas')")
        c = js("""(() => {const r = document.querySelector('#handwriting-canvas').getBoundingClientRect();
                  return {x:Math.max(10,r.left+80), y:Math.max(10,r.top+55)};})()""")
        x, y = c["x"], c["y"]
        cdp("Input.dispatchMouseEvent", type="mousePressed", x=x, y=y, button="left", buttons=1, clickCount=1)
        cdp("Input.dispatchMouseEvent", type="mouseMoved", x=x+40, y=y+18, button="left", buttons=1)
        cdp("Input.dispatchMouseEvent", type="mouseReleased", x=x+40, y=y+18, button="left", buttons=0, clickCount=1)
        wait(f"{ink} > 4")
        js("document.querySelector('button[onclick=\"clearCanvas()\"]').click()")
        wait("document.querySelector('#customConfirmModal')?.style.display === 'flex'")
        js("document.querySelector('#customConfirmOkButton').click()")
        wait(f"{ink} === 0 && {bg} > 100")
        print("Desktop: 3 parts in 2 rows; scratchpad ink and clear preserve the diagram.", flush=True)

        open_item("單元5 直線方程式", 18, 390, 844, 3)
        wait(f"{bg} > 100")
        assert js("""(() => {const e=document.querySelector('.gh-compact-stem'); return e.scrollWidth <= e.clientWidth+1})()""")
        open_item("單元3 指數", 6, 390, 844, 3)
        wait("document.querySelectorAll('#question-media-container table tbody tr').length === 3")
        assert js("!document.querySelector('#question-text').innerText.includes('| ---')")
        assert js("document.querySelectorAll('#question-media-container input').length === 0")
        print("Phone at DPR 3: compact stem, scratchpad graph and 3-row readonly table.", flush=True)

    finally:
        if conn is not None:
            conn.close()
        browser.terminate()
        browser.wait(timeout=10)
        server.shutdown()
        server.server_close()
        with app.app_context():
            db.engine.dispose()
