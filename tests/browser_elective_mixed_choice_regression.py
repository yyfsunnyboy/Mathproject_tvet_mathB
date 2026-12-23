"""Opt-in real Chrome student regression. Set MATHB_QA_SOURCE_DB to a reviewed DB (opened read-only). All answer/UI interactions use a new temporary SQLite copy and test account."""
from pathlib import Path
import os,sys,json,tempfile,sqlite3,threading,time,subprocess,urllib.parse,base64
import requests,websocket
r=Path(__file__).resolve().parents[1]
out=Path(tempfile.mkdtemp(prefix='mathb-elective-ui-browser-')); print('OUTPUT',out,flush=True)
scratch=out/'scratch.sqlite'
scratch.parent.mkdir(exist_ok=True)
assert not scratch.exists()
source_db=Path(os.environ['MATHB_QA_SOURCE_DB']).resolve()
assert source_db.name=='scratch.sqlite' and 'mathb-elective-ui-browser-' in str(source_db.parent), 'Use prior isolated scratch copy only'
with sqlite3.connect('file:'+source_db.as_posix()+'?mode=ro',uri=True) as src,sqlite3.connect(scratch) as dst:src.backup(dst)
os.environ['MATHPROJECT_DATABASE_URI']='sqlite:///'+scratch.as_posix();os.environ['MATHPROJECT_ENV']='development';os.chdir(r);sys.path.insert(0,str(r))
from app import create_app
from config import Config
from models import db,User
from werkzeug.security import generate_password_hash
from werkzeug.serving import make_server
Config.SQLALCHEMY_DATABASE_URI=os.environ['MATHPROJECT_DATABASE_URI'];app=create_app()
cov=json.loads((r/'configs/general_high_elective_a2_u07_candidate_coverage.json').read_text(encoding='utf8'))
app.config.update(TESTING=False,WTF_CSRF_ENABLED=False)
with app.app_context():
 assert Path(db.engine.url.database).resolve()==scratch.resolve()
 u=User(username='elective-upper-keyboard-qa-'+out.name[-8:],role='student',curriculum_code='general',password_hash=generate_password_hash('scratch-only'))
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
  cmd('Emulation.setDeviceMetricsOverride',{'width':w,'height':h,'deviceScaleFactor':3,'mobile':w==390})
  data=go(cov,'ex9');time.sleep(.5)
  controls=evaluate("(()=>({topChoices:[...document.querySelectorAll('#question-choices .choice-option')].filter(x=>x.getClientRects().length).length, nativeChoices:document.querySelectorAll('[data-u07-choice]').length, fields:[...document.querySelectorAll('#subquestions-container input[data-field-key],#subquestions-container select[data-field-key]')].map(e=>[e.dataset.fieldKey,e.type])}))()")
  print('MIXED',data,controls,flush=True)
  assert controls['topChoices']==0 and controls['nativeChoices']==5 and len(controls['fields'])==3,controls
  def button(selector):
   box=evaluate(f"(()=>{{const b=document.querySelector({json.dumps(selector)});if(!b) return null;b.scrollIntoView({{block:'center'}});return b.getBoundingClientRect().toJSON()}})()");assert box,selector
   clickbox(box);time.sleep(.1)
  # Real MathLive DOM input events for formula+distance; actual pointer for options / submit.
  evaluate(r'''(()=>{for(const [k,v] of [['eq','x^2/4-y^2/20=1'],['distance','15']]){const f=document.querySelector('math-field[data-field-key="'+k+'"]');if(f){f.value=v;f.dispatchEvent(new Event('input',{bubbles:true}));}const n=document.querySelector('input[data-field-key="'+k+'"]');n.value=v;n.dispatchEvent(new Event('input',{bubbles:true}));n.dispatchEvent(new Event('change',{bubbles:true}));}})()''')
  evaluate("(()=>{window.__qaReviewGrade=[];const actual=window.fetch;window.fetch=async (...a)=>{const response=await actual(...a);if(String(a[0]).includes('/check_answer')) {try {window.__qaReviewGrade.push({status:response.status,body:await response.clone().json(),sent:JSON.parse(a[1].body)})}catch(e){}} return response;};})()")
  def wait_grade(count):
   for i in range(40):
    a=evaluate("window.__qaReviewGrade||[]")
    if len(a)>=count:return a[-1]
    time.sleep(.15)
   raise AssertionError("no grade response")
  for n in (2,3,4):button(f'[data-u07-choice="{n}"]')
  button('#submit-button');bad=wait_grade(1);assert bad['status']==200 and bad['body'].get('correct') is False,bad
  vals=evaluate("[...document.querySelectorAll('#subquestions-container input[data-field-key]')].map(e=>[e.dataset.fieldKey,e.value])")
  assert [v for k,v in vals if k in ['eq','distance']]==['x^2/4-y^2/20=1','15'],vals
  button('[data-u07-choice="5"]')
  button('#submit-button');good=wait_grade(2)
  assert good['status']==200 and good['body'].get('correct') is True,good
  print('MIXED_GRADE',bad['sent']['answer'],good['sent']['answer'],flush=True)
  result.append({'viewport':[w,h,3],'controls':controls,'wrong':bad['sent']['answer'],'right':good['sent']['answer']})
 (out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
finally:
 proc.terminate();server.shutdown()
