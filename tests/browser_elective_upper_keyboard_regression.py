"""Opt-in real Chrome student regression. Set MATHB_QA_SOURCE_DB to a reviewed DB (opened read-only). All answer/UI interactions use a new temporary SQLite copy and test account."""
from pathlib import Path
import os,sys,json,tempfile,sqlite3,threading,time,subprocess,urllib.parse,base64
import requests,websocket
r=Path(__file__).resolve().parents[1]
out=Path(tempfile.mkdtemp(prefix='mathb-elective-ui-browser-')); print('OUTPUT',out,flush=True)
scratch=out/'scratch.sqlite'
scratch.parent.mkdir(exist_ok=True)
assert not scratch.exists()
with sqlite3.connect('file:'+Path(os.environ['MATHB_QA_SOURCE_DB']).resolve().as_posix()+'?mode=ro',uri=True) as src,sqlite3.connect(scratch) as dst:src.backup(dst)
os.environ['MATHPROJECT_DATABASE_URI']='sqlite:///'+scratch.as_posix();os.environ['MATHPROJECT_ENV']='development';os.chdir(r);sys.path.insert(0,str(r))
from app import create_app
from config import Config
from models import db,User
from werkzeug.security import generate_password_hash
from werkzeug.serving import make_server
Config.SQLALCHEMY_DATABASE_URI=os.environ['MATHPROJECT_DATABASE_URI'];app=create_app()
cov=json.loads((r/'configs/general_high_elective_a1_u02_candidate_coverage.json').read_text(encoding='utf8'))
app.config.update(TESTING=True,WTF_CSRF_ENABLED=False)
with app.app_context():
 assert Path(db.engine.url.database).resolve()==scratch.resolve()
 u=User(username='elective-upper-keyboard-qa',role='student',curriculum_code='general',password_hash=generate_password_hash('scratch-only'))
 db.session.add(u);db.session.commit();uid=str(u.id)
with app.test_client() as cc:
 with cc.session_transaction() as st:st['_user_id']=uid;st['_fresh']=True
 cookie=cc.get_cookie(app.config.get('SESSION_COOKIE_NAME','session'))
 assert cookie
server=make_server('127.0.0.1',0,app,threaded=True);threading.Thread(target=server.serve_forever,daemon=True).start()
port=server.server_port;base=f'http://127.0.0.1:{port}'
profile=out/'chrome-profile'
proc=subprocess.Popen([r'C:\Program Files\Google\Chrome\Application\chrome.exe','--headless=new','--no-first-run','--disable-gpu','--disable-background-networking','--remote-debugging-port=0','--remote-allow-origins=*',f'--user-data-dir={profile}','about:blank'],creationflags=subprocess.CREATE_NO_WINDOW,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
result=[]
try:
 f=profile/'DevToolsActivePort'
 for i in range(80):
  if f.exists():break
  time.sleep(.25)
 assert f.exists(),'Chrome DevTools port unavailable'
 debugport=int(f.read_text().splitlines()[0])
 tabs=requests.get(f'http://127.0.0.1:{debugport}/json/list').json()
 ws=websocket.create_connection(next(t['webSocketDebuggerUrl'] for t in tabs if t['type']=='page'),timeout=30)
 counter=0
 def cmd(method,params={}):
  global counter
  counter+=1;n=counter;ws.send(json.dumps({'id':n,'method':method,'params':params}))
  while True:
   msg=json.loads(ws.recv())
   if msg.get('id')==n:
    if 'error' in msg:raise RuntimeError(msg['error'])
    return msg['result']
 def evaluate(expr):
  z=cmd('Runtime.evaluate',{'expression':expr,'returnByValue':True,'awaitPromise':True})
  if z.get('exceptionDetails'):raise RuntimeError(z['exceptionDetails'])
  return z.get('result',{}).get('value')
 cmd('Page.enable');cmd('Runtime.enable');cmd('Network.enable')
 cmd('Network.setCookie',{'name':cookie.key,'value':cookie.value,'url':base,'path':'/'})

 def clickbox(box):
  x=box['x']+box['width']/2;y=box['y']+box['height']/2
  cmd('Input.dispatchMouseEvent',{'type':'mousePressed','x':x,'y':y,'button':'left','clickCount':1})
  cmd('Input.dispatchMouseEvent',{'type':'mouseReleased','x':x,'y':y,'button':'left','clickCount':1})
 def go(cov,key):
  pin=cov['sources'][key]
  url=base+'/practice/'+pin['skill_id']+'?'+urllib.parse.urlencode({'nav_volume':cov['volume'],'nav_chapter':cov['chapter'],'component_id':f"src_{pin['id']}",'problem_type':pin['operation'],'gen_seed':0})
  cmd('Page.navigate',{'url':url})
  for _ in range(80):
   time.sleep(.25)
   try:
    data=evaluate("typeof currentQuestion !== 'undefined' && currentQuestion ? {source:currentQuestion.textbook_example_id, stem:document.getElementById('question-text').innerText, graded:currentQuestion.graded, kind:currentQuestion.source_kind, anchor:currentQuestion.source_anchor_id, groups:currentQuestion.keyboard_groups, fields:[...document.querySelectorAll('math-field')].filter(e=>e.getClientRects().length).map(e=>e.dataset.fieldKey)} : null")
    if data and data['source']==pin['id']:return data
   except Exception:pass
  raise AssertionError((key,url,data))
 for w,h in [(390,844),(1024,768)]:
  for dpr in [1,3]:
   cmd('Emulation.setDeviceMetricsOverride',{'width':w,'height':h,'deviceScaleFactor':dpr,'mobile':w==390})
   before=go(cov,'ex2')
   time.sleep(.5)
   fields=evaluate("[...document.querySelectorAll('math-field')].filter(e=>e.getClientRects().length).map(e=>e.dataset.fieldKey)")
   assert len(fields)>=2,(before,fields)
   b=evaluate("(()=>{let f=[...document.querySelectorAll('math-field')].filter(e=>e.getClientRects().length)[1];f.scrollIntoView({block:'center'});return f.getBoundingClientRect().toJSON()})()")
   clickbox(b);time.sleep(.8)
   rec={'viewport':[w,h,dpr],'before':before}
   if not evaluate("document.getElementById('ml-math-drawer')?.classList.contains('ml-drawer-open')"):
    box=evaluate("document.getElementById('ml-toggle-drawer-btn').getBoundingClientRect().toJSON()")
    clickbox(box);time.sleep(.8)
   print('BEFORE',rec, evaluate("[...document.querySelectorAll('.ml-smart-chip')].map(e=>e.innerText)"),flush=True)
   def key(label):
    b=evaluate("(()=>{const d=document.getElementById('ml-math-drawer');const k=[...d.querySelectorAll('button')].find(b=>b.innerText.trim()==="+json.dumps(label)+" && b.getClientRects().length);return k?.getBoundingClientRect().toJSON()})()")
    assert b,(label,rec)
    clickbox(b);time.sleep(.3)
   key('ℤ')
   rec['z']=evaluate("(()=>{let f=document.querySelector('math-field.ml-active-field');return {latex:f?.value, native:[...document.querySelectorAll('input[data-field-key]')].map(e=>[e.dataset.fieldKey,e.value]), active:f?.dataset.fieldKey}})()")
   key('下一格 ⇥')
   rec['next']=evaluate("document.querySelector('math-field.ml-active-field')?.dataset.fieldKey")
   key('{');key('1');key('}')
   rec['geometry']=evaluate("(()=>{let f=document.querySelector('math-field.ml-active-field');let d=document.getElementById('ml-math-drawer');return {latex:f?.value, native:[...document.querySelectorAll('input[data-field-key]')].map(e=>[e.dataset.fieldKey,e.value]), drawer:d.getBoundingClientRect().toJSON(), field:f.getBoundingClientRect().toJSON(), submit:document.getElementById('submit-button').getBoundingClientRect().toJSON(), drawerSubmit:d.querySelector('.ml-action-submit').getBoundingClientRect().toJSON(),dpr:devicePixelRatio,labels:[...d.querySelectorAll('.ml-smart-chip')].map(e=>e.innerText)}})()")
   assert rec['z']['native'][1]==['range','ℤ'],rec
   assert rec['next']=='domain' and rec['geometry']['native'][0]==['domain','{1}'],rec
   geom=rec['geometry'];assert geom['dpr']==dpr and geom['field']['bottom']<=geom['drawer']['top'] and geom['submit']['bottom']<=geom['drawer']['top'] and geom['drawer']['bottom']<=h+1,rec
   assert geom['labels'].count(',')==0 and 'lim' in geom['labels'],rec
   result.append(rec); print(json.dumps(rec,ensure_ascii=False),flush=True)
   rec['reference']=go(cov,'pr2')
   rec['referenceControls']=evaluate("({fields:[...document.querySelectorAll('math-field,input.multi-part-input')].filter(e=>e.getClientRects().length).length,submit:document.getElementById('submit-button').getClientRects().length,ref:!!document.getElementById('b4-fixed-reference-solution')})")
   print('reference',rec['reference'],rec['referenceControls'],flush=True)
   assert rec['referenceControls']=={'fields':0,'submit':0,'ref':True},rec
   cov3=json.loads((r/'configs/general_high_elective_a1_u03_candidate_coverage.json').read_text(encoding='utf8'))
   rec['u3']=go(cov3,'basic9');time.sleep(.5)
   b=evaluate("(()=>{let f=[...document.querySelectorAll('math-field')].filter(e=>e.getClientRects().length).at(-1);f.scrollIntoView({block:'center'});return f.getBoundingClientRect().toJSON()})()");clickbox(b);time.sleep(.7)
   if not evaluate("document.getElementById('ml-math-drawer')?.classList.contains('ml-drawer-open')"):
    clickbox(evaluate("document.getElementById('ml-toggle-drawer-btn').getBoundingClientRect().toJSON()"));time.sleep(.6)
   key('1')
   rec['u3Geometry']=evaluate("(()=>{let f=document.querySelector('math-field.ml-active-field');let d=document.getElementById('ml-math-drawer');return {latex:f?.value,drawer:d.getBoundingClientRect().toJSON(),field:f.getBoundingClientRect().toJSON(),submit:document.getElementById('submit-button').getBoundingClientRect().toJSON(),labels:[...d.querySelectorAll('.ml-smart-chip')].map(e=>e.innerText)}})()")
   print('U3',json.dumps(rec['u3Geometry'],ensure_ascii=False),flush=True)
   g=rec['u3Geometry'];assert g['field']['bottom']<=g['drawer']['top'] and g['submit']['bottom']<=g['drawer']['top'],g
   assert 'lim' in g['labels'] and 'd/dx' in g['labels'],g
 # Confirm the normal promoted question API (not candidate-only app) for all 13 units.
 coverage=[]
 with app.test_client() as cc:
  with cc.session_transaction() as st:st['_user_id']=uid;st['_fresh']=True
  for path in sorted((r/'configs').glob('general_high_elective_a*_u*_candidate_coverage.json')):
   unit=json.loads(path.read_text(encoding='utf8'))
   pin=next(p for p in unit['sources'].values() if p['stage']!='assessment')
   q=cc.get('/get_next_question',query_string={'skill':pin['skill_id'],'component_id':f"src_{pin['id']}",'nav_volume':unit['volume'],'nav_chapter':unit['chapter'],'gen_seed':0}).get_json()
   row={'unit':path.name,'source':q.get('textbook_example_id'),'kind':q.get('source_kind'),'groups':q.get('keyboard_groups'),'anchor':q.get('source_anchor_id'),'graded':q.get('graded')}
   coverage.append(row); print('COVERAGE',row,flush=True)
   assert row['kind']=='gencode_promoted' and row['source']==pin['id'],row
 (out/'coverage.json').write_text(json.dumps(coverage,ensure_ascii=False,indent=2),encoding='utf8')
 (out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
finally:
 proc.terminate();server.shutdown()
