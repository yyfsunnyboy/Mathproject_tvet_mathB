"""Acceptance for all chapters on a disposable copy; never writes to the source."""
import os
import re
from pathlib import Path
import argparse
import sqlite3
import sys
from tempfile import TemporaryDirectory
from html.parser import HTMLParser
from contextlib import closing

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
EXPECTED = {
    "B1": [(20,24),(20,23),(20,23)], "B2": [(20,23),(15,17),(20,23),(20,22)],
    "B3": [(20,22),(20,22),(20,23),(25,30)], "B4": [(25,31),(20,22),(20,23)],
}


class Node:
    def __init__(self, tag, attrs=()):
        self.tag=tag
        self.attrs=dict(attrs)
        self.children=[]
    def get(self,name,default=None):return self.attrs.get(name,default)
    def get_text(self,strip=False):
        raw="".join(i.get_text() if isinstance(i,Node) else i for i in self.children)
        return raw.strip() if strip else raw
    def walk(self):
        yield self
        for child in self.children:
            if isinstance(child,Node):yield from child.walk()
    def select(self, tag=None, **attrs):
        return [n for n in self.walk() if (tag is None or n.tag==tag) and
                all((v in n.get("class","").split() if k=="class_" else n.get(k)==v) for k,v in attrs.items())]
    def one(self,tag=None,**attrs):return next(iter(self.select(tag,**attrs)),None)

class Page(HTMLParser):
    void={"area","base","br","col","embed","hr","img","input","link","meta","param","source","track","wbr"}
    def __init__(self,source):
        super().__init__()
        self.root=Node("document")
        self.stack=[self.root]
        self.feed(source)
    def handle_starttag(self,tag,attrs):
        n=Node(tag,attrs)
        self.stack[-1].children.append(n)
        if tag not in self.void:self.stack.append(n)
    def handle_startendtag(self,tag,attrs):
        self.stack[-1].children.append(Node(tag,attrs))
    def handle_endtag(self,tag):
        for i in range(len(self.stack)-1,0,-1):
            if self.stack[i].tag==tag:
                del self.stack[i:]
                return
    def handle_data(self,data):self.stack[-1].children.append(data)


def run(db_path,bank):
    os.environ.update(MATHPROJECT_DATABASE_URI="sqlite:///"+db_path.as_posix(),
                      SEED_DB_ONLY="1",SECRET_KEY="isolated-generated-chapter-release-audit-only")
    import core.chapter_self_practice_legacy as legacy
    from app import create_app
    from core.routes.practice import _canonicalize_route_payload, _prepare_runtime_session_payload
    from core.checkers.choice_label_checker import choice_value_to_label
    from models import User,PracticeAttempt,StudentProblemTypeMastery,db

    legacy.bank_directory=lambda:bank
    app=create_app(production=True)
    app.config.update(TESTING=True,SESSION_COOKIE_SECURE=False)
    assert app.config["CHAPTER_GENERATED_ASSESSMENT"], "Chapter variants disabled in the production application"
    with app.app_context():
        row=User(username="chapter-release-generator-audit",password_hash="unused",role="student",curriculum_code="vocational")
        db.session.add(row);db.session.commit()
        uid=row.id
        counts=lambda:(PracticeAttempt.query.count(),StudentProblemTypeMastery.query.count())
        before=counts()
    def client(rounds):
        c=app.test_client()
        with c.session_transaction() as sess:
            sess.update(_user_id=str(uid),_fresh=True,chapter_assessment_rounds=rounds)
        return c
    chapter_count=0
    question_count=0
    input_count=0
    failures=[]
    def parse(response):
        assert response.status_code==200,response.status_code
        return Page(response.get_data(as_text=True)).root

    # Capture the server-side question from grade context, but exercise actual
    # GET/POST endpoints. Never read expected answers from the student DOM.
    import core.chapter_assessment_generators as runtime
    actual=runtime.generate_slot
    captured={}
    def capture(slot,seed,**kwargs):
        result=actual(slot,seed,**kwargs)
        captured.clear();captured.update(_prepare_runtime_session_payload(_canonicalize_route_payload(result),slot.skill_id,[]))
        return result
    runtime.generate_slot=capture
    try:
        for book,chapters in EXPECTED.items():
            for chapter,(variants,total) in enumerate(chapters,1):
                key=f"{book}-{chapter}"
                a=client({key:"111111111111aaaabbbbcccc"})
                b=client({key:"222222222222bbbbccccdddd"})
                c=client({key:"333333333333ccccddddeeee"})
                for pos in range(1,total+1):
                    q=dict(volume=f"數學{book}",chapter=str(chapter),item=pos)
                    try:
                        html=parse(a.get("/chapter-self-practice",query_string=q))
                        assert f"第 {pos} / {total} 題" in html.one("h2").get_text()
                        if pos>variants:
                            assert "統測" in html.one("h2").get_text()
                            continue
                        assert "評量變題" in html.one("h2").get_text()
                        assert html.one(class_="stem") and html.one(class_="stem").get_text(strip=True)
                        row=html.one('input',name='row')
                        assert row is not None,"missing form"
                        assert "參考答案：" not in html.get_text()
                        assert not any('chapter-self-practice-image' in v.get('src','') for v in html.select('img'))
                        correct=str(captured["correct_answer"])
                        if captured.get('answer_type')!='multi_choice':
                            correct=choice_value_to_label(correct,captured.get('choices') or []) or correct
                        def snapshot(h):
                            return (h.one(class_="stem").get_text(),
                                    sorted(i.get_text(strip=True)[3:].strip() for i in h.select(class_="option")),
                                    [i.get("src") for i in h.select("img")],
                                    ''.join(n.get_text() for n in h.select('script') if 'const spec =' in n.get_text()))
                        first=snapshot(html)
                        other=parse(b.get("/chapter-self-practice",query_string=q))
                        third=parse(c.get("/chapter-self-practice",query_string=q))
                        if first==snapshot(other)==snapshot(third):
                            # Finite generators can collide by chance; verify a wider seed sample.
                            for i in range(4,8):
                                extra=client({key:(str(i)*24)})
                                next_round=parse(extra.get("/chapter-self-practice",query_string=q))
                                if first!=snapshot(next_round):break
                            else:raise AssertionError("all sampled rounds identical")
                        captured.clear()
                        answers=[opt.get("value") for opt in html.select('input',name='answer')]
                        assert set(answers)==set("ABCD"),answers
                        right=correct.split(",")
                        wrong=next(([i] for i in "ABCD" if [i]!=right))
                        for ans,expect in [(wrong,"還不對"),(right,"答對了！")]:
                            h=parse(a.post("/chapter-self-practice",query_string=q,
                                          data=dict(row=row.get("value"),action="check",answer=ans)))
                            status=h.one(role='status')
                            assert status and expect in status.get_text(),(status,correct,ans)
                            assert row.get("value")==h.one('input',name='row').get("value")
                            input_count+=1
                        assert parse(a.get("/chapter-self-practice",query_string=q)).one('input',name='row').get("value")==row.get("value")
                        question_count+=1
                    except Exception as err:
                        failures.append((key,pos,type(err).__name__,str(err)[:150]))
                        print("FAILED",*failures[-1],flush=True)
                chapter_count+=1
                print("CH",key,"checks",question_count,input_count,"failures",len(failures),flush=True)
        with app.app_context():
            assert counts()==before
            db.session.remove();db.engine.dispose()
    finally:
        runtime.generate_slot=actual
    # Verify regular Skill stage selection and mastery independently: a fresh
    # isolated student is already proficient in prerequisites for these types.
    from core.practice_type_mastery import get_skill_type_progress
    from core.routes.practice import get_current
    from core.practice_type_mastery import STATUS_MASTERED
    rep = [
        ("vh_數學B1_SlopeOfALine","slope_from_two_points_choice"),
        ("vh_數學B2_SubSection_2_1_2","assess_cosine_law_side_from_sas_choice"),
        ("vh_數學B3_SubSection_4_2_1","assess_reciprocal_base_exp_relation_choice"),
        ("vh_數學B4_StatisticalChartReading","cumulative_above_fail_count"),
    ]
    chromium=os.environ.get("MATHB_CHAPTER_TEST_CHROMIUM")
    if chromium:
        from check_chapter_variant_browser import run_browser
        try:
            run_browser(app,client({}),chromium)
            print("BROWSER real Chrome 390x844 / 1024x768 PASS",flush=True)
        except Exception as exc:
            failures.append(("Chrome",type(exc).__name__,str(exc)))
            print("FAILED BROWSER",*failures[-1],flush=True)
    stage_pass=0
    normal=client({})
    for skill,typ in rep:
        try:
            with app.test_request_context():
                from flask_login import login_user
                login_user(db.session.get(User,uid))
                progress=get_skill_type_progress(uid,skill)
                assess=next(s for s in progress["stages"] if s["id"]=="assessment")
                assert typ in assess["types"],"missing assessment denominator"
                for info in progress["types"]:
                    k=info["problem_type_id"]
                    if k!=typ:
                        db.session.add(StudentProblemTypeMastery(user_id=uid,skill_id=skill,problem_type_id=k,
                                                                status=STATUS_MASTERED))
                db.session.commit()
                exact=PracticeAttempt.query.count()
            q=normal.get("/get_next_question",query_string=dict(skill=skill,mode="type_rotation",gen_seed=8111))
            data=q.get_json()
            assert q.status_code==200 and data.get("mastery_problem_type_id")==typ,data.get("error_code")
            assert data["practice_stage"]=="assessment"
            assert data.get("answer") is None and data.get("correct_answer") is None
            with normal.session_transaction() as sess:
                cookie=normal.get_cookie(app.config["SESSION_COOKIE_NAME"]).value
            with app.test_request_context(headers={"Cookie":app.config["SESSION_COOKIE_NAME"]+"="+cookie}):
                current=get_current() or {}
                assert current.get("question_uid")==data["question_uid"]
                ans=current["correct_answer"]
            body=dict(skill_id=skill,question_uid=data["question_uid"],question_text_hash=data["question_text_hash"],
                      problem_type_id=data["problem_type_id"],answer=ans)
            assert normal.post("/check_answer",json=body).get_json().get("correct") is True
            with app.app_context():
                grade=StudentProblemTypeMastery.query.filter_by(user_id=uid,skill_id=skill,problem_type_id=typ).one()
                assert grade.status==STATUS_MASTERED
                assert PracticeAttempt.query.count()==exact+1
            stage_pass+=1
        except Exception as exc:
            failures.append((skill,typ,type(exc).__name__,str(exc)[:180]))
            print("FAILED SKILL",*failures[-1],flush=True)
    print("SKILL_ASSESSMENT",stage_pass,"/",len(rep),flush=True)
    print(f"CHAPTERS={chapter_count} VERIFIED={question_count} ANSWERS={input_count} FAILURES={len(failures)}")
    return int(bool(failures))

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot",type=Path)
    parser.add_argument("bank",type=Path)
    args=parser.parse_args()
    if not args.snapshot.is_file() or not args.bank.is_dir():
        raise SystemExit("Supply a reviewed snapshot and a chapter bank directory.")
    with TemporaryDirectory(prefix="mathb-chapter-release-", ignore_cleanup_errors=True) as tmp:
        db_path=Path(tmp)/"audit.db"
        with closing(sqlite3.connect(args.snapshot.resolve().as_uri()+"?mode=ro",uri=True)) as source, closing(sqlite3.connect(db_path)) as copy:
            source.backup(copy)
        raise SystemExit(run(db_path,args.bank.resolve()))
