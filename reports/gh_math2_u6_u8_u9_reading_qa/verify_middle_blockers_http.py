import hashlib,json,os,shutil,sqlite3,tempfile
from itertools import product
from pathlib import Path
from fractions import Fraction
BASE=Path(os.environ.get('MATH2_QA_SOURCE_ROOT',r'C:\Projects\Mathproject_tvet_mathB')).resolve()
ROOT=Path.cwd().resolve()
assert ROOT!=BASE, "QA writes copied assets only in an isolated checkout"
temp=tempfile.TemporaryDirectory(prefix='math2-u6-u8-u9-blockers-',ignore_cleanup_errors=True)
dbpath=Path(temp.name)/'isolated.sqlite';uri=f'sqlite:///{dbpath.as_posix()}'
os.environ.update(MATHPROJECT_DATABASE_URI=uri,SEED_DB_ONLY='1',SECRET_KEY='math2-blockers-isolated-not-production-20261217')
from config import Config
Config.SQLALCHEMY_DATABASE_URI=uri
from app import create_app
from models import TextbookExample,SkillInfo,SkillCurriculum,User,db
from core.practice_question_store import load_current_question
app=create_app(production=True)
app.config.update(TESTING=True,SESSION_COOKIE_SECURE=False,WTF_CSRF_ENABLED=False)
ids=(12854,12930,12948,12947,12950)
with sqlite3.connect((BASE/'instance/kumon_math.db').as_uri()+'?mode=ro',uri=True) as conn, app.app_context():
 assert Path(db.engine.url.database).resolve()==dbpath.resolve()
 conn.row_factory=sqlite3.Row
 rows=conn.execute('select * from textbook_examples where id in (12854,12930,12947,12948,12950)').fetchall()
 assert len(rows)==len(ids)
 user=User(username='isolated_u6_u8_u9_qa',password_hash='unused',role='student',curriculum_code='general')
 db.session.add(user)
 for sk in {r['skill_id'] for r in rows}:
  row=next(r for r in rows if r['skill_id']==sk)
  db.session.add(SkillInfo(skill_id=sk,skill_en_name=sk,skill_ch_name=sk,category='test',description='test',gemini_prompt='test',is_active=True))
  db.session.add(SkillCurriculum(skill_id=sk,curriculum='general',grade=1,volume=row['source_volume'],chapter=row['source_chapter'],section=row['source_section'],display_order=1))
 valid_col=set(TextbookExample.__table__.columns.keys())
 for row in rows:db.session.add(TextbookExample(**{k:row[k] for k in row.keys() if k in valid_col}))
 db.session.commit();uid=user.id
 scatter=json.loads(next(r['notes'] for r in rows if r['id']==12948))['image_assets'][0]
 p=Path(scatter['path'])
 real=(BASE/p).read_bytes()
 assert hashlib.sha256(real).hexdigest()==scatter['sha256']
 q=ROOT/p;q.parent.mkdir(exist_ok=True,parents=True);q.write_bytes(real)
skids={row['id']:row['skill_id'] for row in rows}
def session(client):
 with client.session_transaction() as sess:sess.update(_user_id=str(uid),_fresh=True,current_curriculum='general')
def get(client,i,**kw):
 sk=skids[i]
 response=client.get('/get_next_question',query_string={'skill':sk,'mode':'type_rotation','level':1,**kw})
 public=response.get_json()
 assert response.status_code==200,(i,response.status_code,public)
 ctx=load_current_question()
 assert ctx['question_uid']==public['question_uid']
 assert 'correct_answer' not in public
 return public,ctx
def grade(client,p,a,expected):
 res=client.post('/check_answer',json={'skill_id':p['skill_id'],'question_uid':p['question_uid'],'answer':a})
 assert res.status_code==200 and res.get_json().get('correct') is expected,(res.status_code,res.get_json(),a)
with app.test_client() as client:
 session(client)
 p,ctx=get(client,12854,component_id='src_12854',gen_seed=0)
 assert p['component_id']=='src_12854' and '開頭的 0' in p['question_text']
 expect=ctx['correct_answer']
 w=ctx['answer_contract']['parts'][0]['binary_width']
 assert all(all(len(v)==w and set(v)<=set('01') for v in xs) for xs in expect.values()),expect
 aliases={k:'{'+','.join(str(int(i,2)) for i in xs)+'}' for k,xs in expect.items()}
 actual={k:'{'+','.join(reversed(xs))+'}' for k,xs in expect.items()}
 assert aliases!=actual
 grade(client,p,aliases,False)
 grade(client,p,actual,True)
 print('PASSED 12854 bit width and decimal rejection')
 p,ctx=get(client,12930,textbook_example_id=12930,gen_seed=0)
 assert p['component_id']=='src_12930' and p['visual_aids'] and len(p['choices'])>=2
 assert p['visual_aids'][0]['type']=='image/png'
 expected=ctx['correct_answer'];labels=[c['label'] for c in p['choices']]
 grade(client,p,next(k for k in labels if k!=expected),False)
 grade(client,p,expected,True)
 print('PASSED 12930 standalone visual and correct/wrong')
 p,ctx=get(client,12948,textbook_example_id=12948)
 assert p['image_assets'][0]['url'].startswith('data:image/png;base64,') and p['presentation_mode']=='single_choice'
 assert ctx['correct_answer']=='A' and not any('expected_answer' in x for x in p['choices'])
 grade(client,p,'B',False);grade(client,p,'A',True)
 print('PASSED 12948 original image, exact correct/wrong')
 from PIL import Image
 from io import BytesIO
 import base64
 image=Image.open(BytesIO(base64.b64decode(p['image_assets'][0]['url'].split(',')[1])))
 assert image.size==(388,351)
 before=q.read_bytes()
 try:
  q.write_bytes(b'not the reviewed asset')
  p,ctx=get(client,12948,textbook_example_id=12948)
  assert p.get('check_mode')=='ungraded_self_study' and not p.get('image_assets') and '暫不判分' in p['question_text']
  print('PASSED 12948 invalid image fails closed')
 finally:q.write_bytes(before)
 p,ctx=get(client,12947,textbook_example_id=12947)
 assert p.get('check_mode')=='ungraded_self_study' and '繪出' in p['question_text']
 print('PASSED 12947 remains drawing-only')
 p,ctx=get(client,12950,component_id='src_12950',gen_seed=0)
 assert p['component_id']=='src_12950' and '(1)' in p['question_text'] and '(2)' in p['question_text']
 assert p['diagram_spec']['type']=='gh_scatter_blank_grid' and set(p['diagram_spec'])=={'type','version','x_max','y_max'}
 assert '不自動評分' in p['question_text']
 grade(client,p,'99999',False); grade(client,p,ctx['correct_answer'],True)
 print('PASSED 12950 graph prompt and numeric grading')
print('ALL_MATH2_BLOCKER_HTTP_OK')
