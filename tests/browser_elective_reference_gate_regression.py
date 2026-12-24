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
 def view():
  return evaluate("({source:currentQuestion.textbook_example_id,uid:currentQuestion.question_uid,graded:currentQuestion.graded,reference:[...document.querySelectorAll('#b4-fixed-reference-solution,#chapter-assessment-reference')].filter(e=>e.getClientRects().length).length})")
 def attempt_counts(user):
  with sqlite3.connect(scratch) as con:
   return [con.execute('SELECT COUNT(*) FROM '+table+' WHERE '+('student_id' if table=='practice_attempts' else 'user_id')+'=?',(user,)).fetchone()[0] for table in ('practice_attempts','student_problem_type_mastery','progress')]
 def submit(answer,reference=False):
  return evaluate("(async()=>{let r=await fetch('/check_answer',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({...buildCheckAnswerPayload("+json.dumps(answer)+"),answers:"+json.dumps(answer)+",reference_only:"+str(reference).lower()+"})});return {status:r.status,body:await r.json()}})()")
 def verify(user,expected_graded):
  d=view(); before=attempt_counts(user)
  response=submit('',True);after=attempt_counts(user)
  assert before==after,(before,after)
  assert (d['graded'] is not False)==expected_graded,d
  if expected_graded:
   assert evaluate("!document.querySelector('#chapter-assessment-source') && !document.querySelector('#fixed-practice-scaffold') && !Array.from(document.querySelectorAll('#fixed-practice-tag > span')).some(e=>/\u6559\u6750\u539f\u984c\u6539\u7de8|\u8ab2\u672c\u539f\u984c|\u53ef\u81ea\u52d5\u5224\u5206/.test(e.textContent))"),d
   assert d['reference']==0 and response['status']==403 and response['body'].get('error_code')=='ELECTIVE_GRADED_REFERENCE_UNAVAILABLE', (d,response)
   assert not any(k in response['body'] for k in ('reference_solution','reference_image','correct_answer','answer')),response
  else:
   assert d['reference']>=1 and response['status']==200 and response['body'].get('reference_solution'),(d,response)
  result.append({'actor':user,'source':d['source'],'graded':d['graded'],'visible_reference':d['reference'],'status':response['status'],'attempts_before':before,'attempts_after':after})
  print('REFERENCE',result[-1],flush=True)
 cmd('Emulation.setDeviceMetricsOverride',{'width':1024,'height':768,'deviceScaleFactor':3,'mobile':False})
 for path in sorted((r/'configs').glob('general_high_elective_a*_u*_candidate_coverage.json')):
  cv=json.loads(path.read_text(encoding='utf8'))
  for key,pin in cv['sources'].items():
   if pin['stage']=='assessment':continue
   d=go(cv,key);time.sleep(.2)
   if d['graded'] is not False:verify(uid,True);break
  chapter(cv,1);time.sleep(.3);verify(uid,view()['graded'] is not False)
 # Exact derivative example and normal wrong/correct route.
 cv3=json.loads((r/'configs/general_high_elective_a1_u03_candidate_coverage.json').read_text(encoding='utf8'));go(cv3,'ex1');time.sleep(.3);verify(uid,True)
 q=stored(view()['uid']);answers={p['key']:p['answer'] for p in q['answer_contract']['parts'] if p.get('scored',True)}
 bad=submit({key:'999999999' for key in answers});assert bad['status']==200 and bad['body']['correct'] is False,bad
 good=submit(answers);assert good['status']==200 and good['body']['correct'] is True,good
 result.append({'normal_wrong':bad['status'],'normal_correct':good['status'],'source':2102222})
 cv2=json.loads((r/'configs/general_high_elective_a1_u02_candidate_coverage.json').read_text(encoding='utf8'));go(cv2,'pr2');time.sleep(.3);verify(uid,False)
 # Earlier book's chapter reference remains available.
 old=json.loads((r/'configs/general_high_math3a_u01_pilot_coverage.json').read_text(encoding='utf8'));chapter(old,1);time.sleep(.3);d=view();resp=submit('',True);assert d['reference']>=1 and resp['status']==200,(d,resp)
 result.append({'older_reference':d,'status':resp['status']})
 # Distinct isolated admin, using exactly the same student practice entry.
 with app.app_context():
  admin=User(username='elective-reference-admin-'+out.name[-8:],role='admin',curriculum_code='general',password_hash=generate_password_hash('scratch-only'));db.session.add(admin);db.session.commit();admin_uid=str(admin.id)
 with app.test_client() as cc:
  with cc.session_transaction() as st:st['_user_id']=admin_uid;st['_fresh']=True
  admin_cookie=cc.get_cookie(app.config.get('SESSION_COOKIE_NAME','session'))
 cmd('Network.setCookie',{'name':admin_cookie.key,'value':admin_cookie.value,'url':base,'path':'/'})
 go(cv3,'ex1');time.sleep(.3);verify(admin_uid,True)
 chapter(cv3,1);time.sleep(.3);verify(admin_uid,True)
 go(cv2,'pr2');time.sleep(.3);verify(admin_uid,False)
 (out/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
finally:
 proc.terminate();server.shutdown()
