"""Black-box route/UI-contract QA; trusted in-process answer oracle, not student/browser UAT.
Usage: python mathb_late_student_http_qa.py --repo PATH --db SOURCE_COPY [--unit 10]
Never opens the input DB read/write. All SQLite changes are made to an auto-removed
copy in an unrelated temp directory. No listening socket, no production requests.
"""
from __future__ import annotations

import argparse
from collections import Counter
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--db", type=Path, required=True)
    parser.add_argument("--unit", type=int, action="append", default=[])
    parser.add_argument("--expect-routes", type=int)
    parser.add_argument("--expect-stages", help="aggregate basic,advanced,assessment counts")
    args = parser.parse_args()
    repo, source = args.repo.resolve(strict=True), args.db.resolve(strict=True)
    assert (repo / "app.py").is_file() and source.is_file(), "candidate directory and SQLite input required"
    raw = json.loads((repo / "configs/general_high_math2_late_staged.json").read_text(encoding="utf-8-sig"))
    selected = [u for u in raw["units"] if not args.unit or int(u["unit"].split()[0][2:]) in args.unit]
    assert selected, "No matching staged unit profiles"
    if args.unit:
        assert {int(u["unit"].split()[0][2:]) for u in selected} == set(args.unit), "Missing requested unit profile"

    with TemporaryDirectory(prefix="mathb-late-student-qa-", ignore_cleanup_errors=True) as td:
        scratch = Path(td).resolve() / "qa.db"
        wal = source.with_name(source.name + "-wal")
        assert not (wal.exists() and wal.stat().st_size), "Use a checkpointed disposable DB snapshot (nonempty input WAL)"
        with closing(sqlite3.connect(source.as_uri() + "?mode=ro&immutable=1", uri=True)) as orig:
            with closing(sqlite3.connect(scratch)) as dest:
                orig.backup(dest)
        os.environ.update(
            MATHPROJECT_MATH2_ISOLATED_PREVIEW="1",
            MATHPROJECT_MATH2_LATE_STAGED="1",
            MATHPROJECT_DATABASE_URI=f"sqlite:///{scratch.as_posix()}",
            SEED_DB_ONLY="1",
            SECRET_KEY=uuid4().hex,
        )
        sys.dont_write_bytecode = True
        os.chdir(repo)
        sys.path.insert(0, str(repo))
        from app import create_app
        from config import Config
        from core.general_high_practice_policy import general_high_stage_routes
        from core.practice_question_store import _STORE, _STORE_LOCK
        from core.practice_student_payload import is_private_key
        from core.practice_type_mastery import get_skill_type_progress
        from models import User, db
        from werkzeug.security import generate_password_hash

        assert Path(Config.SQLALCHEMY_DATABASE_URI.removeprefix("sqlite:///")).resolve() == scratch
        app = create_app(production=True)
        app.config.update(TESTING=True, SESSION_COOKIE_SECURE=False)

        def private_paths(x, path=""):
            if isinstance(x, dict):
                for key, val in x.items():
                    full = f"{path}.{key}"
                    if is_private_key(key) or key in ("correct", "is_correct"):
                        yield full
                    yield from private_paths(val, full)
            elif isinstance(x, list):
                for val in x:
                    yield from private_paths(val, f"{path}[]")

        def trusted(q):
            uid = q["question_uid"]
            with _STORE_LOCK:
                found = [p[uid] for p in _STORE.values() if uid in p]
            assert len(found) == 1, uid
            return found[0]

        def correct_entry(q, raw_q):
            expected = raw_q["correct_answer"]
            assert expected not in (None, "", {}, []), raw_q.get("component_id")
            if q.get("choices") and not isinstance(expected, (dict, list)):
                for opt in q["choices"]:
                    if str(opt.get("value", opt.get("text"))) == str(expected):
                        return opt["label"]
            return expected

        def wrong_entry(q, val):
            if q.get("choices") and not isinstance(val, (dict, list)):
                for opt in q["choices"]:
                    if str(opt.get("label")) != str(val):
                        return opt["label"]
            if isinstance(val, dict):
                return {k: "__wrong__" for k in val}
            if str(val) in ("0", "1"):
                return str(1 - int(val))
            return "-98765" if str(val) != "-98765" else "13579"

        username, password = f"qa_late_{uuid4().hex[:16]}", uuid4().hex
        with app.app_context():
            assert Path(db.engine.url.database).resolve() == scratch
            u = User(username=username, password_hash=generate_password_hash(password), role="student", curriculum_code="general")
            db.session.add(u)
            db.session.commit()
            uid = u.id

        client = app.test_client()
        def login(c):
            r = c.post("/login", data={"username":username, "password":password})
            assert r.status_code in (302,303) and "/dashboard" in r.headers.get("Location",""), r.status_code

        assert client.get("/get_next_question").status_code in (302,401,403)
        login(client)

        def progress(sid):
            with app.test_request_context():
                return get_skill_type_progress(uid, sid)

        def get(uid_skill, **extras):
            return client.get("/get_next_question", query_string={
                "skill": uid_skill, "mode":"type_rotation", "level":1, "gen_seed":19, **extras})

        def grade(sid,q,value):
            body = {"skill_id":sid,"question_uid":q["question_uid"],"problem_type_id":q.get("problem_type_id"),"answer":value}
            if isinstance(value,dict):
                body["answers"] = value
            rs = client.post("/check_answer",json=body)
            assert rs.status_code == 200,(sid,q.get("component_id"),rs.status_code,rs.get_json())
            return rs.get_json()

        totals = Counter()
        visual_keys = ("visual_spec","image_assets","visual_aids","image","image_base64","images","image_url","diagram_spec","graph_spec","table_data","table_question")
        def visuals(p):
            return {key:p[key] for key in visual_keys if p.get(key) and (not isinstance(p[key],dict) or p[key].get("kind")!="none")}
        for unit in selected:
            print("UNIT:", unit["unit"], flush=True)
            stage_counts = Counter()
            for sid, profile in unit["skills"].items():
                expected = {
                    k:(s,{f"src_{i}" for i in g["examples"]})
                    for s in ("basic","advanced") for k,g in profile.get(s,{}).items()
                }
                expected.update({
                    w.get("mastery_type",w["type"]):("assessment",{f"src_{w['example']}"})
                    for w in unit["worksheet"] if w["skill"]==sid and not w.get("reference_only")
                })
                # One reviewed extra guide, bound to lesson 2101321 without reassigning it.
                if sid == "gh_TriangleAreaFormula" and int(unit["unit"].split()[0][2:]) == 12:
                    expected["u12_basic_heron_prerequisite"] = ("basic", {"src_2101294_guided_heron"})
                if not expected:
                    continue
                with app.test_request_context():
                    routes = {k:(s,set(cs)) for k,(s,cs) in general_high_stage_routes(sid).items()}
                assert routes == expected, (sid, "route mismatch", routes, expected)
                view = client.get(f"/practice/{sid}")
                assert view.status_code==200 and b'id="b1-stage-panel"' in view.data, (sid,view.status_code)
                initial = progress(sid)
                assert initial["mastered_count"]==0 and initial["total_types"]==len(expected), (sid, initial)
                stage_order = [s for s in ("basic","advanced","assessment") if any(v[0]==s for v in expected.values())]
                for stage in stage_order[1:]:
                    assert get(sid,review_stage=stage).status_code == 400, (sid,stage,"locked review accessible")
                seen=set()
                visual=0
                for _ in expected:
                    r = get(sid)
                    q = r.get_json()
                    assert r.status_code==200 and q.get("question_uid"), (sid,r.status_code,q)
                    private=list(private_paths(q))
                    assert not private, (sid,"private answer path(s)",private)
                    assert (q.get("question_text") or q.get("new_question_text")), sid
                    raw_q=trusted(q)
                    kind=q.get("mastery_problem_type_id")
                    stage,components=expected[kind]
                    assert kind not in seen and q["practice_stage"]==stage,(sid,kind,seen)
                    assert q.get("component_id") in components,(sid,kind,q.get("component_id"),components)
                    assert raw_q["mastery_problem_type_id"]==kind
                    assert all(expected[k][0] in stage_order[:stage_order.index(stage)+1] for k in seen)
                    assert all(k in seen for k,(s,_) in expected.items() if s in stage_order[:stage_order.index(stage)])
                    raw_v = visuals(raw_q)
                    new_v = visuals(q)
                    if raw_v or raw_q.get("reuse_textbook_image"):
                        assert new_v,(sid,kind,"attachment stripped",list(raw_v))
                    if new_v:
                        visual+=1
                    asset_paths = [q.get("image_url"),q.get("image_base64"),q.get("image")]
                    asset_paths.extend(a.get("url") for a in q.get("image_assets",[]) if isinstance(a,dict))
                    for asset in asset_paths:
                        if isinstance(asset,str) and asset.startswith("/uploads/question_assets/"):
                            rr=client.get(asset)
                            assert rr.status_code==200 and rr.content_type.startswith("image/"), (sid,asset,rr.status_code)
                    good=correct_entry(q,raw_q)
                    bad=grade(sid,q,wrong_entry(q,good))
                    assert bad.get("correct") is False and progress(sid)["mastered_count"]==len(seen),(sid,kind,bad)
                    done=grade(sid,q,good)
                    assert done.get("correct") is True,(sid,kind,done)
                    seen.add(kind)
                    assert progress(sid)["mastered_count"]==len(seen),(sid,kind,done)
                    stage_counts[stage]+=1
                    print(f"  PASS {sid} {stage} {kind} {q['component_id']} visual={bool(new_v)}",flush=True)
                assert seen==set(expected)
                assert progress(sid)["complete"]
                # A fresh Flask client logs in normally, revisits the practice page and sees the persisted mastery.
                fresh=app.test_client()
                login(fresh)
                reload = fresh.get(f"/practice/{sid}")
                assert reload.status_code==200 and b'id="b1-stage-panel"' in reload.data
                r = fresh.get("/get_next_question",query_string={"skill":sid,"mode":"type_rotation","level":1,"review_stage":stage_order[-1]})
                assert r.status_code==200 and r.get_json().get("practice_stage")==stage_order[-1], (sid,r.status_code,r.get_json())
                refreshed = r.get_json()
                assert refreshed.get("mastered_types")==len(seen) and refreshed.get("total_types")==len(seen),(sid,"refresh progress",refreshed)
                assert progress(sid)["complete"] and progress(sid)["mastered_count"]==len(seen)
                print(f"  SKILL {sid}: {len(seen)} routes, {visual} served visual/table payloads; persisted after fresh login",flush=True)
            assert stage_counts, (unit["unit"], "No active staged routes")
            totals.update(stage_counts)
            print("UNIT TOTAL", unit["unit"], dict(stage_counts),flush=True)
        observed=tuple(totals[x] for x in ("basic","advanced","assessment"))
        if args.expect_routes is not None:
            assert sum(observed)==args.expect_routes,(observed,args.expect_routes)
        if args.expect_stages:
            assert observed==tuple(map(int,args.expect_stages.split(","))), (observed,args.expect_stages)
        print("PASS: staged counts (basic/advanced/assessment):",observed,"total:",sum(observed))
        with app.app_context():
            db.session.remove()
            db.engine.dispose()


if __name__ == "__main__":
    main()
