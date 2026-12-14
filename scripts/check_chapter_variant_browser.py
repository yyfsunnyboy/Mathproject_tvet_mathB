"""Headless Chrome release check; only runs against the disposable local app."""
import json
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
                raise AssertionError(condition)
            def open_chapter(vol,ch,pos,w,h):
                cdp("Emulation.setDeviceMetricsOverride",width=w,height=h,deviceScaleFactor=1,mobile=w<450)
                path="/chapter-self-practice?"+urlencode(dict(volume=f"數學{vol}",chapter=ch,item=pos))
                cdp("Page.navigate",url=root+path)
                wait(f'location.search.includes("item={pos}") && document.querySelector("h2")?.textContent.includes("第 {pos} /")')
                wait("document.readyState === 'complete'")
                assert js("document.documentElement.scrollWidth <= window.innerWidth + 1")
                assert js("document.querySelectorAll('.option').length===4")
            cdp("Network.enable")
            cdp("Network.setBlockedURLs",urls=["https://*"])
            key=app.config["SESSION_COOKIE_NAME"]
            cdp("Network.setCookie",name=key,value=client.get_cookie(key).value,url=root)
            cdp("Page.enable")
            open_chapter("B1",1,4,390,844)
            item="""({stem:document.querySelector('.stem').innerText,opts:[...document.querySelectorAll('.option')].map(o=>o.innerText)})"""
            before=js(item)
            assert not js("document.querySelector('img[src*=\"chapter-self-practice-image\"]')")
            assert js("!document.querySelector('.reference')")
            js("document.querySelector('#chapter-answer input[type=radio]').click()")
            wait("document.querySelector('[role=status]')?.innerText?.match(/答對了|還不對/)")
            assert before==js(item)
            cdp("Page.reload")
            wait("document.readyState === 'complete' && !!document.querySelector('.stem')")
            assert before==js(item)
            js("document.querySelector('.again button').click()")
            wait('document.querySelector("h2")?.textContent.includes("第 1 /")')
            open_chapter("B1",1,4,390,844)
            assert before!=js(item), "new round did not regenerate B1 median question"

            open_chapter("B2",1,16,390,844)
            wait("document.querySelector('img[alt=\"本題的圖形\"]')?.naturalWidth > 0")
            assert js("document.querySelector('.stem').innerText.includes('函數')")
            open_chapter("B4",3,5,1024,768)
            wait("document.querySelector('img[alt=\"本題的圖形\"]')?.naturalWidth > 0")
            image=js("document.querySelector('img[alt=\"本題的圖形\"]').src")
            open_chapter("B4",3,6,1024,768)
            assert image==js("document.querySelector('img[alt=\"本題的圖形\"]').src")
            open_chapter("B4",3,16,1024,768)
            assert js("document.querySelectorAll('input[type=checkbox]').length===4")
            js("document.querySelector('input[type=checkbox]').click()")
            assert js("!document.querySelector('[role=status]')")
            js("document.querySelector('button[value=check]').click()")
            wait("document.querySelector('[role=status]')?.innerText?.match(/答對了|還不對/)")
            return True
        finally:
            if conn:conn.close()
            if browser:
                browser.terminate();browser.wait(timeout=10)
            server.shutdown();server.server_close()
