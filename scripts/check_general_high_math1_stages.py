"""Verify Math 1 staging and chapter worksheet with a separate SQLite snapshot."""
from contextlib import closing
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import logging
import os
import re
import sqlite3
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument("snapshot",type=Path)
parser.add_argument("--practice",action="store_true",help="Also exercise each independent mastery route")
args=parser.parse_args()
snapshot=args.snapshot.resolve()
if not snapshot.is_file() or snapshot==ROOT/"instance/kumon_math.db":
    parser.error("Pass a verified backup, not the live database")
logging.disable(logging.CRITICAL)
with TemporaryDirectory(prefix="mathb-gh-math1-",ignore_cleanup_errors=True) as tmp:
    dbfile=Path(tmp)/"candidate.db"
    with closing(sqlite3.connect(snapshot.as_uri()+"?mode=ro&immutable=1",uri=True)) as src, closing(sqlite3.connect(dbfile)) as dest:
        src.backup(dest)
    os.environ.update(MATHPROJECT_DATABASE_URI="sqlite:///"+dbfile.as_posix(),SECRET_KEY="isolated-general-high-test-key-do-not-use",SEED_DB_ONLY="1")
    from app import create_app
    from models import db, User, TextbookExample, StudentProblemTypeMastery, PracticeAttempt, MistakeLog, Progress
    from core.general_high_practice_policy import _profiles, checked_general_high_worksheet, general_high_stage_routes
    from core.practice_type_mastery import get_skill_type_progress
    from core.session import get_current
    app=create_app(production=True)
    app.config.update(TESTING=True,SESSION_COOKIE_SECURE=False)
    errors=[]
    with app.app_context():
        assert Path(db.engine.url.database).resolve()==dbfile.resolve()
        user=User(username="math1-staging-fixture",password_hash="unused",role="student",curriculum_code="general")
        db.session.add(user);db.session.commit();uid=user.id
    c=app.test_client()
    with c.session_transaction() as ses:ses.update(_user_id=str(uid),_fresh=True,current_curriculum="general")
    def stored():
        cookie=app.config["SESSION_COOKIE_NAME"]
        with app.test_request_context(headers={"Cookie":f"{cookie}={c.get_cookie(cookie).value}"}):
            return get_current()
    def payload(q,answer):
        return {**{k:q[k] for k in ("skill_id","question_uid","question_text_hash","problem_type_id") if k in q},"answer":answer}
    def student_answer(saved):
        v=saved["correct_answer"]
        if isinstance(v,list) and not saved.get("choices"):
            if (saved.get("answer_contract") or {}).get("answer_type") == "solution_set":
                return ", ".join(map(str,v))
            return "".join(f"({x})" for x in v)
        return v
    def visible(html):
        return json.loads(re.search(r"const CHAPTER_QUESTION = (.*?);\s*\n",html)[1])
    def count_records():
        with app.app_context():return tuple(m.query.count() for m in (StudentProblemTypeMastery,PracticeAttempt,MistakeLog,Progress))
    expected={
        1:(13,9,16,16),2:(3,7,12,12),3:(11,10,12,12),4:(7,4,11,11),
        5:(14,10,16,18),6:(6,11,13,13),7:(6,8,17,18),8:(9,8,19,19),
        9:(10,7,19,19),10:(6,4,12,12),11:(5,10,16,16),
    }
    for n,unit in enumerate(_profiles(),1):
        volume,chapter=unit["volume"],unit["unit"]
        with app.app_context():
            slots=checked_general_high_worksheet(unit)
            p=[get_skill_type_progress(uid,s) for s in unit["skills"]]
            denominators=tuple(sum(x["stages"][i]["total"] for x in p) for i in range(3))
            src_count=TextbookExample.query.filter_by(source_curriculum="general",source_volume=volume,source_chapter=chapter).count()
        assert (*denominators,len(slots))==expected[n],(chapter,denominators,len(slots))
        accounted={r["example"] for r in slots}|{r["example"] for r in unit.get("reference_only",[])}
        for s in unit["skills"].values():
            for stage in ("basic","advanced"):
                for group in s[stage].values():accounted.update(group["examples"])
        assert len(accounted)==src_count,(chapter,len(accounted),src_count)
        dashboard=c.get("/dashboard",query_string={"view":"curriculum","curriculum":"general","volume":volume,"chapter":chapter})
        assert dashboard.status_code==200 and all(s in dashboard.get_data(as_text=True) for s in unit["skills"]),chapter
        before=count_records()
        ok_slots=0
        for i,s in enumerate(slots,1):
            try:
                r=c.get("/chapter-self-practice",query_string={"volume":volume,"chapter":chapter,"item":i})
                assert r.status_code==200,r.status_code
                q=visible(r.get_data(as_text=True))
                assert q.get("textbook_example_id")==s["example"],q.get("textbook_example_id")
                assert not any(q.get(k) for k in ("answer","correct_answer","reference_solution","expected_drawing_spec"))
                saved=stored()
                bad=c.post("/check_answer",json=payload(q,"__wrong_answer__")).json
                if s.get("reference_only"):
                    assert q.get("graded") is False and bad.get("graded") is False,bad
                else:
                    assert bad.get("correct") is False,bad
                    answer=student_answer(saved)
                    good=c.post("/check_answer",json=payload(q,answer))
                    assert good.status_code==200 and good.json.get("correct") is True,(good.status_code,good.json)
                ok_slots+=1
            except Exception as e:
                errors.append((n,"worksheet",i,s["example"],str(e)[:200]))
        variants=[j for j,slot in enumerate(slots,1) if not slot.get("reference_only")]
        # Exercise the display-level signature (not answers or session identifiers).
        a,b=variants[0:2]
        def surface(index):
            page=c.get("/chapter-self-practice",query_string={"volume":volume,"chapter":chapter,"item":index})
            q=visible(page.get_data(as_text=True))
            return tuple(q.get(k) for k in ("question_text","choices","visual_spec","table_data"))
        original,neighbor=surface(a),surface(b)
        renewed=c.post("/chapter-self-practice",query_string={"volume":volume,"chapter":chapter,"item":a},
                       data={"action":"regenerate"})
        assert renewed.status_code==303 and surface(a)!=original and surface(b)==neighbor,chapter
        assert before==count_records(),(chapter,before,count_records())
        print(f"UNIT {n} | denominators={denominators} worksheet={ok_slots}/{len(slots)}",flush=True)
        if not args.practice:
            continue
        for skill in unit["skills"]:
            with app.app_context():
                routes=general_high_stage_routes(skill)
            seen=set()
            for j in range(len(routes)):
                try:
                    offered=c.get("/get_next_question",query_string={
                        "skill":skill,"mode":"type_rotation","gen_seed":10+j,
                    })
                    assert offered.status_code==200,(offered.status_code,offered.json)
                    q=offered.json
                    key=q.get("mastery_problem_type_id") or q["problem_type_id"]
                    assert key in routes and key not in seen,(key,seen)
                    assert (q.get("practice_stage"),q.get("component_id")) in {
                        (routes[key][0],cid) for cid in routes[key][1]
                    },(key,q.get("practice_stage"),q.get("component_id"))
                    saved=stored()
                    bad=c.post("/check_answer",json=payload(q,"__wrong_answer__"))
                    assert bad.json and bad.json.get("correct") is False,(bad.status_code,bad.json)
                    with app.app_context():
                        assert get_skill_type_progress(uid,skill)["mastered_count"]==len(seen),(skill,key,len(seen),good.json if "good" in locals() else None)
                    good=c.post("/check_answer",json=payload(q,student_answer(saved)))
                    assert good.json and good.json.get("correct") is True,(saved.get("component_id"),student_answer(saved),good.json.get("per_part_results") if good.json else good.status_code)
                    seen.add(key)
                    with app.app_context():
                        assert get_skill_type_progress(uid,skill)["mastered_count"]==len(seen),(skill,key,len(seen),good.json if "good" in locals() else None)
                except Exception as e:
                    errors.append((n,"practice",skill,j,str(e)[:200]))
                    break
            print(f"PRACTICE {skill} {len(seen)}/{len(routes)}",flush=True)
    with app.app_context():db.engine.dispose()
    for e in errors:print("FAIL",e,flush=True)
    if errors:raise SystemExit(1)
    print("All Math 1 worksheet and card-source checks passed.",flush=True)
