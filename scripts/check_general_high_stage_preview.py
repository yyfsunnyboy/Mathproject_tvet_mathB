"""Exercise the general-high three-stage preview on a disposable snapshot."""

from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import closing
import sqlite3,os,logging,importlib,json
logging.disable(logging.CRITICAL)
import argparse,sys
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE))
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("snapshot",type=Path,help="Previously verified SQLite snapshot, not a live database")
args=parser.parse_args()
src=args.snapshot.resolve()
if not src.is_file() or src==BASE/"instance/kumon_math.db": parser.error("Supply a separate, verified snapshot")
with TemporaryDirectory(prefix="general-high-unit1-",ignore_cleanup_errors=True) as d:
 root=Path(d); dbfile=root/"candidate.db"
 with closing(sqlite3.connect(src.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)) as c,closing(sqlite3.connect(dbfile)) as out:c.backup(out)
 os.environ.update(MATHPROJECT_DATABASE_URI="sqlite:///"+dbfile.as_posix(),SECRET_KEY="isolated-general-high-preview-long-enough",SEED_DB_ONLY="1")
 from app import create_app
 from models import db,User,StudentProblemTypeMastery
 from core.practice_type_mastery import get_skill_type_progress,is_b1_type_mastery_skill
 from core.general_high_practice_policy import general_high_stage_routes,_catalog
 from core.session import get_current
 app=create_app(production=True)
 app.config.update(TESTING=True,SESSION_COOKIE_SECURE=False)
 skills=list(_catalog())
 with app.app_context():
  assert Path(db.engine.url.database).resolve()==dbfile.resolve()
  assert not any(is_b1_type_mastery_skill(k) for k in skills)
  app.config['GENERAL_HIGH_STAGED_PREVIEW']=True
  u=User(username="general-high-unit1-isolated",password_hash="unused",role="student",curriculum_code="general")
  db.session.add(u);db.session.commit();uid=u.id
 c=app.test_client()
 with c.session_transaction() as ss:ss.update(_user_id=str(uid),_fresh=True,current_curriculum="general")
 def question(skill,seed,**extra):
  r=c.get("/get_next_question",query_string={"skill":skill,"mode":"type_rotation","gen_seed":seed,**extra})
  assert r.status_code==200,(r.status_code,(r.get_json() or {}).get("error"))
  return r.json
 for k in skills:
  with app.app_context():
   p=get_skill_type_progress(uid,k)
   routes=general_high_stage_routes(k)
   assert sum(x["total"] for x in p["stages"])==p["total_types"]==len(routes)
   print("PROGRESS",k,[x["total"] for x in p["stages"]],flush=True)
  page=c.get("/practice/"+k)
  assert page.status_code==200 and "b1-stage-panel" in page.get_data(as_text=True)
  seen=set()
  for n in range(len(routes)):
   q=question(k,10+n)
   assert q.get("answer") is None and q.get("correct_answer") is None
   key=q.get("mastery_problem_type_id") or q["problem_type_id"]
   assert key in routes and key not in seen
   assert q["practice_stage"]==routes[key][0],q.get("practice_stage")
   assert q["component_id"] in routes[key][1]
   cookie=app.config["SESSION_COOKIE_NAME"]
   with app.test_request_context(headers={"Cookie":f"{cookie}={c.get_cookie(cookie).value}"}):
    saved=get_current()
   good=saved["correct_answer"]
   if isinstance(good,list):good="".join(f"({v})" for v in good)
   wrong={k1:"not_an_answer" for k1 in good} if isinstance(good,dict) else "not_an_answer"
   payload={x:q[x] for x in ("skill_id","question_uid","question_text_hash","problem_type_id")}
   r=c.post("/check_answer",json={**payload,"answer":wrong})
   assert r.status_code==200 and not r.json.get("correct"),r.json
   if n==0:
    with app.app_context():
     assert get_skill_type_progress(uid,k)["mastered_count"]==0
   r=c.post("/check_answer",json={**payload,"answer":good})
   assert r.status_code==200 and r.json.get("correct") is True,(r.status_code,key,r.json,good)
   seen.add(key)
  with app.app_context():
   assert get_skill_type_progress(uid,k)["mastered_count"]==len(seen)
  stage=next(v[0] for v in routes.values())
  repeated=question(k,100,review_stage=stage)
  assert repeated["practice_stage"]==stage
  with app.app_context():assert get_skill_type_progress(uid,k)["mastered_count"]==len(seen)
  print("HTTP PASS",k,len(seen),flush=True)
 app.config["TESTING"]=False
 with app.app_context():assert not any(is_b1_type_mastery_skill(k) for k in skills)
 print("ISOLATION PASS",flush=True)
