"""Exercise the general-high three-stage release on a disposable snapshot."""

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
 skills=[k for k in _catalog() if k in {"gh_RationalNumbers","gh_IrrationalAndRealNumbers","gh_MultiplicationFormulas","gh_OperationsOfRadicalsAndFractions"}]
 with app.app_context():
  assert Path(db.engine.url.database).resolve()==dbfile.resolve()
  assert all(is_b1_type_mastery_skill(k) for k in skills)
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
  # Source-based groups expected independently from runtime selection.
  audit={
   "gh_RationalNumbers": ((12273,12275),(12274,12276),(12278,)),
   "gh_IrrationalAndRealNumbers": ((12283,12284),(12285,)),
   "gh_MultiplicationFormulas": (
    (12286,12292),(12287,12293),(12288,12294),(12289,12295),(12290,),(12291,),(12296,),
   ),
   "gh_OperationsOfRadicalsAndFractions": (
    (12302,12309),(12303,),(12304,),(12305,12312),(12306,12313),(12307,),
    (12308,),(12310,),(12311,),(12314,),
   ),
  }
  assert {tuple(int(cid.split("_")[1]) for cid in ids) for stage,ids in routes.values()
          if stage!="assessment"}==set(audit[k])
  assert all(len(ids)==1 for stage,ids in routes.values() if stage=="assessment")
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
   with app.app_context():
    assert get_skill_type_progress(uid,k)["mastered_count"]==n
   r=c.post("/check_answer",json={**payload,"answer":good})
   assert r.status_code==200 and r.json.get("correct") is True,(r.status_code,key,r.json,good)
   seen.add(key)
   with app.app_context():
    assert get_skill_type_progress(uid,k)["mastered_count"]==len(seen)
  with app.app_context():
   assert get_skill_type_progress(uid,k)["mastered_count"]==len(seen)
  stage=next(v[0] for v in routes.values())
  repeated=question(k,100,review_stage=stage)
  assert repeated["practice_stage"]==stage
  with app.app_context():assert get_skill_type_progress(uid,k)["mastered_count"]==len(seen)
  print("HTTP PASS",k,len(seen),flush=True)
 import re
 from core.general_high_practice_policy import general_high_chapter_preview, checked_general_high_worksheet
 from models import PracticeAttempt, MistakeLog, Progress
 base = {"volume":"數學1","chapter":"單元1 實數"}
 models=(StudentProblemTypeMastery,PracticeAttempt,MistakeLog,Progress)
 with app.app_context():
  slots=checked_general_high_worksheet(general_high_chapter_preview(**base))
  assert [row["example"] for row in slots]==[
      12279,12280,12281,12282,12297,12298,12299,12300,12315,12316,12317,12301,12318,12319,12320,12321
  ]
  before=tuple(model.query.count() for model in models)
 def worksheet(pos):
  page=c.get("/chapter-self-practice",query_string={**base,"item":pos})
  assert page.status_code==200,(pos,page.status_code)
  html=page.get_data(as_text=True)
  assert f"第 {pos} 題／共 16 題" in html and 'id="b1-stage-panel"' not in html
  data=json.loads(re.search(r"const CHAPTER_QUESTION = (.*?);\s*\n",html)[1])
  assert all(not data.get(k) for k in ("correct_answer","answer","reference_solution","solution_steps"))
  return html,data
 forms=set()
 for pos,slot in enumerate(slots,1):
  html,q=worksheet(pos)
  assert q["skill_id"]==slot["skill"] and q["component_id"]==f"src_{slot['example']}"
  assert "handwriting-canvas" in html and "chat-input" in html
  forms.add(q["answer_type"])
  cookie=app.config["SESSION_COOKIE_NAME"]
  with app.test_request_context(headers={"Cookie":f"{cookie}={c.get_cookie(cookie).value}"}):
   good=get_current()["correct_answer"]
  assert not q.get("choices")
  if isinstance(good,list):good="".join(f"({v})" for v in good)
  payload={x:q[x] for x in ("skill_id","question_uid","question_text_hash","problem_type_id")}
  wrong={k:"not_an_answer" for k in good} if isinstance(good,dict) else "not_an_answer"
  if isinstance(good,dict):
   missing=dict(good);missing.pop(next(iter(missing)))
   assert not c.post("/check_answer",json={**payload,"answer":missing}).json.get("correct")
  assert not c.post("/check_answer",json={**payload,"answer":wrong}).json.get("correct")
  res=c.post("/check_answer",json={**payload,"answer":good})
  assert res.status_code==200 and res.json.get("correct") is True,(pos,res.json)
  reference=c.post("/check_answer",json={**payload,"reference_only":True}).json.get("reference_solution")
  assert len(reference or [])>1,(pos,reference)
  assert not q.get("explanation_steps")
  if pos==len(slots):assert "完成練習" in html
  neighbor=pos+1 if pos<len(slots) else pos-1
  other=worksheet(neighbor)[1]
  changed=c.post("/chapter-self-practice",query_string={**base,"item":pos},data={"action":"regenerate"})
  assert changed.status_code==303,(pos,changed.status_code)
  assert worksheet(pos)[1]["question_text"]!=q["question_text"],pos
  assert worksheet(neighbor)[1]["question_text"]==other["question_text"]
 assert "multi_part" in forms and len(forms)>1,forms
 with app.app_context():
  assert tuple(model.query.count() for model in models)==before
 print("WORKSHEET PASS", len(slots), sorted(forms),flush=True)
 app.config["TESTING"]=False
 with app.app_context():
  outsider=User(username="general-high-unit1-other-student",password_hash="unused",role="student",curriculum_code="general")
  db.session.add(outsider);db.session.commit();other_uid=outsider.id
 other=app.test_client()
 with other.session_transaction() as session:
  session.update(_user_id=str(other_uid),_fresh=True,current_curriculum="general")
 assert other.get("/chapter-self-practice",query_string=base).status_code==200
 assert other.get("/chapter-self-practice",query_string={**base,"chapter":"unreleased"}).status_code==404
 assert 'id="b1-stage-panel"' in other.get("/practice/"+skills[0]).get_data(as_text=True)
 dashboard=other.get("/dashboard",query_string={**base,"view":"curriculum","curriculum":"general"}).get_data(as_text=True)
 cards=other.get("/api/dashboard/skill-card-mastery",query_string=[("skill_id",k) for k in skills]).json["mastery"]
 expected=((3,0,4),(1,1,0),(5,2,5),(4,6,7))
 with app.app_context():
  assert not general_high_stage_routes("vh_unused")
  assert not general_high_stage_routes("gh_unreleased")
  for k, totals in zip(skills,expected):
   assert k in dashboard and cards[k]["progress_mode"]=="problem_type_mastery"
   assert cards[k].get("practice_stage_label")
   assert cards[k]["pass_target"]==sum(totals)
   assert tuple(x["total"] for x in get_skill_type_progress(other_uid,k)["stages"])==totals
 chapter_list=other.get("/dashboard",query_string={"view":"curriculum","curriculum":"general","volume":base["volume"]})
 assert "/chapter-self-practice?" in chapter_list.get_data(as_text=True)
 assert app.test_client().get("/chapter-self-practice",query_string=base).status_code in (302,401)
 print("RELEASE PASS: second ordinary account, dashboard/card denominators, chapter link, anonymous and unreleased scope",flush=True)
