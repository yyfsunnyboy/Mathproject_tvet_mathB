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
 def go(cov,key,seed=0):
  pin=cov['sources'][key]
  url=base+'/practice/'+pin['skill_id']+'?'+urllib.parse.urlencode({'nav_volume':cov['volume'],'nav_chapter':cov['chapter'],'component_id':f"src_{pin['id']}",'problem_type':pin['operation'],'gen_seed':seed})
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
  cov1=json.loads((r/'configs/general_high_elective_a2_u01_candidate_coverage.json').read_text(encoding='utf8'))
  cov2=json.loads((r/'configs/general_high_elective_a2_u02_candidate_coverage.json').read_text(encoding='utf8'))
  cov3=json.loads((r/'configs/general_high_elective_a2_u03_candidate_coverage.json').read_text(encoding='utf8'))
  # Find a deterministic 9-cell variant of the exact stop-without-replacement component.
  for seed in [5]:
   d=go(cov1,'ex3',seed);time.sleep(.3)
   n=evaluate("document.querySelectorAll('.table-fill-input').length")
   if n==9:break
  assert n==9,(seed,n)
  qid=evaluate('currentQuestion.question_uid'); parts=stored(qid)['answer_contract']['parts']
  wanted={p['key']: evaluate('window.mathliveLatexToPlain('+json.dumps(str(p['answer']))+')') for p in parts}
  assert wanted=={'x1':'1','p1':'1/2','x2':'2','p2':'3/10','x3':'3','p3':'3/20','x4':'4','p4':'1/20','prob':'4/5'},wanted
  # Seed 5: 3 red, 3 white. P(X=1)=3/6; P(X=2)=(3/6)(3/5);
  # P(X=3)=(3/6)(2/5)(3/4); P(X=4)=(3/6)(2/5)(1/4). P(X<=2)=4/5.
  bad_values=dict(wanted);bad_values['prob']='1/2' if wanted['prob']!='1/2' else '1/3'
  # Native values correspond to the real graded controls; exercise correction through pointer/keyboard below.
  def load_values(values):
   evaluate("(()=>{let values="+json.dumps(values)+";for(const [k,v] of Object.entries(values)){let e=document.querySelector('input[data-field-key=\"'+k+'\"]');if(e){e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}))}}})()")
   time.sleep(.4)
  def hook():
   evaluate("(()=>{window.__qaReviewGrade=[];const actual=window.fetch;window.fetch=async (...a)=>{const response=await actual(...a);if(String(a[0]).includes('/check_answer')) {try {window.__qaReviewGrade.push({status:response.status,body:await response.clone().json(),sent:JSON.parse(a[1].body)})}catch(e){}} return response;};})()")
  def field(key):
   b=evaluate("(()=>{let f=document.querySelector('math-field[data-field-key=\"'+"+json.dumps(key)+"+'\"]');f.scrollIntoView({block:'center'});return f.getBoundingClientRect().toJSON()})()")
   clickbox(b);time.sleep(.6)
  def key(label):
   b=evaluate("(()=>{let d=document.getElementById('ml-math-drawer');let k=[...d.querySelectorAll('button')].find(b=>b.innerText.trim()==="+json.dumps(label)+" && b.getClientRects().length);return k?.getBoundingClientRect().toJSON()})()")
   assert b,(label,evaluate("[...document.querySelectorAll('#ml-math-drawer button')].filter(b=>b.getClientRects().length).map(b=>b.innerText)"));clickbox(b);time.sleep(.12)
  hook();load_values(bad_values);clicksubmit();bad=wait_grade(1);time.sleep(.4)
  assert bad['status']==200 and not bad['body']['correct'],bad
  cells=evaluate("[...document.querySelectorAll('.table-fill-input')].map(e=>({key:e.dataset.fieldKey,value:e.value,disabled:e.disabled}))")
  assert sum(not x['disabled'] for x in cells)==1 and next(x for x in cells if x['key']=='prob')['disabled']==False,cells
  assert {x['key']:x['value'] for x in cells}==bad_values,cells
  field('prob');cmd('Input.dispatchKeyEvent',{'type':'keyDown','key':'a','code':'KeyA','modifiers':2});cmd('Input.dispatchKeyEvent',{'type':'keyUp','key':'a','code':'KeyA','modifiers':2})
  key('⌫')
  for ch in wanted['prob']:key('÷' if ch=='/' else ch)
  time.sleep(.5)
  labels=evaluate("[...document.querySelectorAll('.ml-smart-chip')].map(x=>x.innerText)")
  assert all(x.strip() for x in labels) and ',' not in labels,labels
  current=evaluate("document.querySelector('.table-fill-input[data-field-key=prob]').value")
  assert current==wanted['prob'],(current,wanted['prob'])
  clickbox(evaluate("document.querySelector('#ml-math-drawer .ml-action-submit').getBoundingClientRect().toJSON()"));good=wait_grade(2);assert good['status']==200 and good['body']['correct'],good
  result.append({'viewport':[w,h,3],'table_source':d['source'],'seed':seed,'wrong':bad_values,'correct':wanted,'cells_after_wrong':cells,'labels':labels})
  # Source seed 0: roots x²=-3, x²=-4, x²=-12. Enter p3 root via keyboard, including a one-digit radical.
  d=go(cov3,'pr1');time.sleep(.4);hook();load_values({'p1':'sqrt(3)i,-sqrt(3)i','p2':'2i,-2i'})
  field('p3')
  for label in ['2','√','3','→','i',',','−','2','√','3','→','i']:key(label)
  root=evaluate("({latex:document.querySelector('math-field[data-field-key=p3]').value, plain:document.querySelector('input[data-field-key=p3]').value})")
  assert root['plain']=='2sqrt(3)i,-2sqrt(3)i',root
  clickbox(evaluate("document.querySelector('#ml-math-drawer .ml-action-submit').getBoundingClientRect().toJSON()"));good=wait_grade(1);assert good['status']==200 and good['body']['correct'],good
  result.append({'viewport':[w,h,3],'root_source':d['source'],'root':root,'status':good['status']})
  for c,pos in [(cov1,1),(cov2,1)]:
   rec=check_choice(c,'tf1',pos);rec['viewport']=[w,h,3];result.append(rec)
 (out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
finally:
 proc.terminate();server.shutdown()
