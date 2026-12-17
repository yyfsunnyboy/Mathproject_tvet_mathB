import importlib.util,itertools,json,os,tempfile,subprocess,threading,time,urllib.request
from pathlib import Path
import websocket
from waitress import create_server
from verify_middle_blockers_http import app,session,skids,temp
with app.test_client() as client:
 session(client)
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
  for rid in (12950,12948,12930):
   q='component_id=src_12950' if rid==12950 else 'textbook_example_id='+str(rid)
   cdp('Page.navigate',url=base+'/practice/'+skids[rid]+'?'+q)
   for _ in range(40):
    state=js("""(()=>{const c=document.querySelector('#drawing-background-canvas');const title=document.body?.innerText||'';if(!c)return null;
     const pix=c.getContext('2d').getImageData(0,0,c.width,c.height).data;let dark=0;for(let i=0;i<pix.length;i+=4)if(pix[i+3]&&pix[i]<160&&pix[i+1]<160&&pix[i+2]<160)dark++;
     const figs=[...document.querySelectorAll('img')].filter(x=>x.complete&&x.naturalWidth>100&&x.getBoundingClientRect().width>100).map(x=>[x.naturalWidth,x.getBoundingClientRect().width]);
     return {dark,figs,title,window:[document.documentElement.scrollWidth,innerWidth]};})()""")
    needle={12950:'作圖供自我檢查',12948:'散布圖',12930:'百分位數'}[rid]
    if state and needle in state['title'] and (state['dark']>100 or state['figs']):break
    time.sleep(.25)
   assert state and needle in state['title'] and (state['dark']>100 or state['figs']),(rid,{**(state or {}),'title':(state or {}).get('title','')[:500]},js('location.href'))
   assert state['window'][0]<=state['window'][1]+1,(rid,state['window'])
   if rid==12950:
    assert state['dark']>100 and '散布圖' in state['title']
    before=js("document.querySelector('#drawing-background-canvas').toDataURL()")
    x,y,empty=js("""(()=>{let c=document.querySelector('#handwriting-canvas');c.scrollIntoView({block:'center'});let r=c.getBoundingClientRect();return [r.x+90,r.y+90,c.toDataURL().length]})()""")
    cdp('Input.dispatchMouseEvent',type='mousePressed',x=x,y=y,button='left',buttons=1,clickCount=1)
    cdp('Input.dispatchMouseEvent',type='mouseMoved',x=x+28,y=y+20,button='none',buttons=1)
    cdp('Input.dispatchMouseEvent',type='mouseReleased',x=x+28,y=y+20,button='left',buttons=0,clickCount=1)
    assert js("document.querySelector('#handwriting-canvas').toDataURL().length")!=empty
    js("clearCanvas();document.querySelector('#customConfirmOkButton').click()");time.sleep(.22)
    assert js("document.querySelector('#drawing-background-canvas').toDataURL()")==before
    assert js("document.querySelector('#handwriting-canvas').toDataURL().length")==empty
   print('MIDDLE_BROWSER_PASS',rid,state['dark'],state['figs'],state['window'],flush=True)
 finally:
  proc.terminate()
  try:proc.wait(timeout=8)
  finally:server.close()
