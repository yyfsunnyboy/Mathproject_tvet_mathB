import importlib.util,itertools,json,os,tempfile,subprocess,threading,time,urllib.request
from pathlib import Path
import websocket
from waitress import create_server
from verify_u9_exact_objective_http import app,authenticated,byid,VOLUME,CHAPTER,temp
from urllib.parse import urlencode
with app.test_client() as client:
 authenticated(client)
 cookie=client.get_cookie(app.config['SESSION_COOKIE_NAME']).value
with tempfile.TemporaryDirectory(prefix='math2-blocker-browser-',ignore_cleanup_errors=True) as tmp:
 root=Path(tmp)
 server=create_server(app,host='127.0.0.1',port=0)
 threading.Thread(target=server.run,daemon=True).start()
 base='http://127.0.0.1:'+str(server.effective_port)
 chrome=r'C:\Program Files\Google\Chrome\Application\chrome.exe';profile=root/'chrome'
 proc=subprocess.Popen([chrome,'--headless=new','--remote-debugging-port=0',f'--user-data-dir={profile}','about:blank'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 try:
  portfile=profile/'DevToolsActivePort'
  for _ in range(120):
   if portfile.exists():break
   time.sleep(.08)
  port=portfile.read_text().splitlines()[0];tabs=json.load(urllib.request.urlopen('http://127.0.0.1:'+port+'/json/list'))
  ws=websocket.create_connection(next(t['webSocketDebuggerUrl'] for t in tabs if t['type']=='page'),timeout=25,suppress_origin=True)
  cid=itertools.count(1)
  def cdp(method,**args):
   i=next(cid);ws.send(json.dumps(dict(id=i,method=method,params=args)))
   while True:
    received=json.loads(ws.recv())
    if received.get('id')==i:return received.get('result',{})
  def js(s):return cdp('Runtime.evaluate',expression=s,returnByValue=True).get('result',{}).get('value')
  cdp('Emulation.setDeviceMetricsOverride',width=390,height=844,deviceScaleFactor=3,mobile=True)

  cdp('Network.setCookie',name=app.config['SESSION_COOKIE_NAME'],value=cookie,url=base)
  for rid in (12954,12963,12960):
   if rid==12960:
    location='/chapter-self-practice?'+urlencode(dict(volume=VOLUME,chapter=CHAPTER,item=7))
   else:
    location='/practice/'+byid[rid]['skill_id']+'?textbook_example_id='+str(rid)
   cdp('Page.navigate',url=base+location)
   for _ in range(40):
    state=js("""(()=>{const c=document.querySelector('#drawing-background-canvas');const title=document.body?.innerText||'';if(!c)return null;
     const pix=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let dark=0;for(let i=0;i<pix.length;i+=4)if(pix[i+3]&&pix[i]<160&&pix[i+1]<160&&pix[i+2]<160)dark++;
     const figs=[...document.querySelectorAll('img')].filter(x=>x.complete&&x.naturalWidth>100&&x.getBoundingClientRect().width>100).map(x=>[x.naturalWidth,x.getBoundingClientRect().width]);
     return {dark,figs,title,window:[document.documentElement.scrollWidth,innerWidth]};})()""")
    needle={12954:"由大到小",12963:"前臂長度",12960:"資料 C"}[rid]
    if state and needle in state['title'] and (state['dark']>100 or state['figs']):break
    time.sleep(.25)
   assert state and needle in state['title'] and (state['dark']>100 or state['figs']),(rid,{**(state or {}),'title':(state or {}).get('title','')[:500]},js('location.href'))
   assert state['window'][0]<=state['window'][1]+1,(rid,state['window'])
   print("DIAGRAM_PROBE",rid,state["dark"],state["figs"],flush=True)
   assert state['dark']>100, (rid,state['dark'],state["figs"])
   if rid==12954:
    assert js("document.querySelectorAll('select.multi-part-input').length")==4
   elif rid==12963:
    assert js("document.querySelectorAll('select.multi-part-input').length")==1
    assert js("document.querySelectorAll('input.multi-part-input').length")==1
   else:
    assert js("document.querySelectorAll('#question-choices .choice-option').length")==5
    assert '重新出這一題' not in state['title']
   print('U9_OBJECTIVE_BROWSER_PASS',rid,state['dark'],state['figs'],state['window'],flush=True)
 finally:
  proc.terminate()
  try:proc.wait(timeout=8)
  finally:server.close()
