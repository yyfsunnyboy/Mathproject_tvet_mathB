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
cov=json.loads((r/'configs/general_high_elective_a1_u02_candidate_coverage.json').read_text(encoding='utf8'))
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

 from core import practice_question_store
 def stored(qid):
  with practice_question_store._STORE_LOCK:
   for questions in practice_question_store._STORE.values():
    item=questions.get(str(qid))
    if isinstance(item,dict) and item.get("answer_contract"):
     return item
  raise AssertionError("question store missing approved question")
 def chapter(cov,pos):
  url=base+'/chapter-self-practice?'+urllib.parse.urlencode({'volume':cov['volume'],'chapter':cov['chapter'],'item':pos})
  cmd('Page.navigate',{'url':url})
  for _ in range(80):
   time.sleep(.25)
   try:
    q=evaluate("typeof currentQuestion!=='undefined' && currentQuestion ? {source:currentQuestion.textbook_example_id,uid:currentQuestion.question_uid} : null")
    if q and q['source'] and q['uid']:return q
   except Exception:pass
  raise AssertionError("chapter not loaded")
 def clickopt(index):
  rec=evaluate("(()=>{let e=document.querySelectorAll('#question-choices .choice-option')["+str(index)+"];e.scrollIntoView({block:'center'});return e.getBoundingClientRect().toJSON()})()")
  clickbox(rec);time.sleep(.18)
 def clicksubmit():
  b=evaluate("(()=>{let e=document.getElementById('submit-button');e.scrollIntoView({block:'center'});return e.getBoundingClientRect().toJSON()})()")
  clickbox(b)
 def wait_grade(count):
  for i in range(40):
   a=evaluate("window.__qaReviewGrade||[]")
   if len(a)>=count:return a[-1]
   time.sleep(.15)
  raise AssertionError("no grade response")
 def check_choice(cov, key, chapter_pos=None):
  if chapter_pos:chapter(cov,chapter_pos)
  else:go(cov,key)
  time.sleep(.4)
  d=evaluate("(()=>{const q=currentQuestion,p=q.answer_contract.parts[0];return {uid:q.question_uid, source:q.textbook_example_id, part:p,choices:getChoiceItems(q), buttons:[...document.querySelectorAll('#question-choices .choice-option')].filter(x=>x.getClientRects().length).length,dropdowns:[...document.querySelectorAll('#subquestions-container select')].filter(x=>x.getClientRects().length).length}})()")
  assert d['buttons']==len(d['choices'])>1 and d['dropdowns']==0,d
  # Capture actual posted answer and server response only in isolated Chrome session.
  evaluate("(()=>{window.__qaReviewGrade=[];const actual=window.fetch;window.fetch=async (...a)=>{const response=await actual(...a);if(String(a[0]).includes('/check_answer')) {try {window.__qaReviewGrade.push({status:response.status,body:await response.clone().json(),sent:JSON.parse(a[1].body)})}catch(e){}} return response;};})()")
  data=stored(d["uid"]);p=data["answer_contract"]["parts"][0]
  expected=p["answer"]; values=[str(c.get("value") or c.get("label")) if isinstance(c,dict) else chr(65+i) for i,c in enumerate(d['choices'])]
  if isinstance(expected,list):wanted={str(x) for x in expected}
  else:wanted={x.strip() for x in str(expected).split(',')}
  print('CHOICE',d['source'],p['checker'],values,wanted,flush=True)
  hits=[i for i,v in enumerate(values) if v in wanted];miss=[i for i,v in enumerate(values) if v not in wanted]
  assert hits and miss,(d,p,wanted,values)
  if p['checker']=='multi_choice':
   # select incorrect/incomplete set; ensure selected options are posted together   
   wrong=hits[:-1] if len(hits)>1 else miss[:1]
   for i in wrong:clickopt(i)
   clicksubmit();bad=wait_grade(1);assert bad['status']==200 and bad['body'].get('correct') is False,bad
   for i in wrong:clickopt(i)
   for i in hits:clickopt(i)
   clicksubmit();good=wait_grade(2)
  else:
   clickopt(miss[0]);bad=wait_grade(1);assert bad['status']==200 and bad['body'].get('correct') is False,bad
   clickopt(hits[0]);good=wait_grade(2)
  assert good['status']==200 and good['body'].get('correct') is True,good
  print('GRADE',d['source'],bad['sent'].get('answer'),good['sent'].get('answer'),bad['status'],good['status'],flush=True)
  return {'source':d['source'],'checker':p['checker'],'buttons':d['buttons'],'dropdowns':d['dropdowns'],'wrong':bad['sent'].get('answer'),'right':good['sent'].get('answer')}
 for w,h in [(390,844),(1024,768)]:
  cmd('Emulation.setDeviceMetricsOverride',{'width':w,'height':h,'deviceScaleFactor':3,'mobile':w==390})
  cov4=json.loads((r/'configs/general_high_elective_a1_u04_candidate_coverage.json').read_text(encoding='utf8'))
  cov5=json.loads((r/'configs/general_high_elective_a1_u05_candidate_coverage.json').read_text(encoding='utf8'))
  cov6=json.loads((r/'configs/general_high_elective_a1_u06_candidate_coverage.json').read_text(encoding='utf8'))
  for c,k,pos in [(cov4,'ex1',None),(cov4,'ex2',None),(cov5,'adv13',None),(cov4,'tf1',1),(cov5,'tf1',1),(cov6,'tf1',1)]:
   rec=check_choice(c,k,pos);rec['viewport']=[w,h,3];result.append(rec)
  for c,pos,source in [(cov5,12,2102382),(cov5,14,2102384),(cov6,9,2102406)]:
   chapter(c,pos);time.sleep(.75)
   g=evaluate("(()=>{const layer=window.ScratchpadBackgroundLayer;const canvas=document.getElementById('drawing-background-canvas');return {source:currentQuestion.textbook_example_id, bounds:layer.getLastRenderBounds(), canvas:canvas.getBoundingClientRect().toJSON(),dpr:devicePixelRatio, images:layer.getState?.()?.questionImages?.length}})()")
   print('FIGURE',json.dumps(g,ensure_ascii=False),flush=True)
   assert g['source']==source and g['bounds']['width']>=180 and g['bounds']['height']>=65,g
   result.append({'viewport':[w,h,3], 'figure':g})
 (out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
finally:
 proc.terminate();server.shutdown()
