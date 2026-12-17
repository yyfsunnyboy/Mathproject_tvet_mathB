"""Acceptance for all chapters on a disposable copy; never writes to the source."""
import os
import json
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
    from core.checkers.choice_label_checker import choice_value_to_label
    from models import User,PracticeAttempt,StudentProblemTypeMastery,Progress,MistakeNotebookEntry,MistakeLog,db

    legacy.bank_directory=lambda:bank
    app=create_app(production=True)
    app.config.update(TESTING=True,SESSION_COOKIE_SECURE=False)
    assert app.config["CHAPTER_GENERATED_ASSESSMENT"], "Chapter variants disabled in the production application"
    with app.app_context():
        row=User(username="chapter-release-generator-audit",password_hash="unused",role="student",curriculum_code="vocational")
        db.session.add(row);db.session.commit()
        uid=row.id
        counts=lambda:tuple(model.query.count() for model in (PracticeAttempt, StudentProblemTypeMastery, Progress, MistakeNotebookEntry, MistakeLog))
        before=counts()
    def client(rounds):
        c=app.test_client()
        with c.session_transaction() as sess:
            sess.update(_user_id=str(uid),_fresh=True,chapter_assessment_rounds=rounds)
        return c
    from core.session import get_current
    chapter_count = question_count = exam_count = input_count = renew_count = 0
    failures = []
    def load(c, params):
        response = c.get("/chapter-self-practice", query_string=params)
        assert response.status_code == 200, response.status_code
        text = response.get_data(as_text=True)
        html = Page(text).root
        assert html.one(id="handwriting-canvas") and html.one(id="chat-input")
        assert not html.one(id="b1-stage-panel") and not html.one(id="chapter-review-accuracy")
        raw = re.search(r"const CHAPTER_QUESTION = (.*?);\s*\n", text)
        assert raw, "Missing public question"
        data = json.loads(raw[1])
        assert not ({"correct_answer", "reference_solution", "solution_steps", "answer"} & data.keys())
        assert len(data["choices"]) == 4
        return html, data
    def snapshot(q):
        return [q.get(key) for key in ("question_text", "choices", "image_assets", "image_base64", "visual_spec", "diagram_spec")]
    def semantic_snapshot(q):
        stem, choices, *visual = snapshot(q)
        texts = sorted(c.get("text") or c.get("value") or "" for c in choices)
        return stem, texts, visual

    for book, chapters in EXPECTED.items():
        for chapter, (variants, total) in enumerate(chapters, 1):
            key = f"{book}-{chapter}"
            a = client({key:"111111111111aaaabbbbcccc"})
            b = client({key:"222222222222bbbbccccdddd"})
            for pos in range(1, total + 1):
                params = dict(volume=f"數學{book}", chapter=str(chapter), item=pos)
                try:
                    html, data = load(a, params)
                    assert html.one(id="chapter-assessment-position").get_text() == f"第 {pos} 題／共 {total} 題"
                    label = html.one(id="chapter-assessment-source").get_text()
                    assert (label.startswith("評量變題｜") and "統測" in label) if pos > variants else (label == "評量變題")
                    assert "chapter-self-practice-image" not in json.dumps(data)
                    sample = load(b, params)[1]
                    if snapshot(data) == snapshot(sample):
                        assert any(snapshot(data) != snapshot(load(client({key:str(i)*24}), params)[1])
                                   for i in range(3,8)), "All sampled rounds are identical"
                    cookie_key = app.config["SESSION_COOKIE_NAME"]
                    cookie = a.get_cookie(cookie_key).value
                    with app.test_request_context(headers={"Cookie": f"{cookie_key}={cookie}"}):
                        saved = get_current()
                    assert saved["chapter_assessment"] is True
                    assert data["question_uid"] == saved["question_uid"]
                    correct = str(saved["correct_answer"])
                    if data["answer_type"] != "multi_choice":
                        correct = choice_value_to_label(correct, data["choices"]) or correct
                    wrong = next(i for i in "ABCD" if i != correct)
                    body = {k:data[k] for k in ("skill_id", "question_uid", "question_text_hash", "problem_type_id")}
                    for answer, expected in [(wrong, False), (correct, True)]:
                        verdict = a.post("/check_answer", json={**body, "answer": answer})
                        assert verdict.status_code == 200 and verdict.get_json()["correct"] is expected,(correct,answer,verdict.get_json())
                        input_count += 1
                    if pos == 1 or (key == "B1-3" and 8 <= pos <= 14):
                        ref = a.post("/check_answer", json={**body,"reference_only":True})
                        assert ref.status_code == 200 and ref.get_json()["reference_solution"]
                        if key == "B1-3" and 8 <= pos <= 14:
                            steps = ref.get_json()["reference_solution"]
                            required_step = {8: "逐項代入", 9: "已知項的和", 10: "再加下一個係數",
                                             11: "兩式相減", 12: "乘積除以", 13: "代入並移項",
                                             14: "提出公因式"}[pos]
                            assert len(steps) >= 3 and any(required_step in line for line in steps[:-1]), steps
                        assert snapshot(load(a, params)[1]) == snapshot(data)
                    neighbour = {**params, "item": pos + 1} if pos < total else {**params, "item": pos - 1}
                    neighbour_before = snapshot(load(a, neighbour)[1])
                    regenerate = a.post("/chapter-self-practice", query_string=params, data={"action":"regenerate"})
                    assert regenerate.status_code == 303 and f"item={pos}" in regenerate.location
                    _, changed = load(a, params)
                    assert snapshot(data) != snapshot(changed), "Current question did not change"
                    if pos > variants:
                        assert semantic_snapshot(data) != semantic_snapshot(changed), "Exam-derived item only reordered choices"
                    assert snapshot(load(a, params)[1]) == snapshot(changed)
                    assert snapshot(load(a, neighbour)[1]) == neighbour_before, "Neighbour changed"
                    if key == "B4-3" and pos in (5, 6):
                        assert data["image_base64"] == changed["image_base64"], "Shared chart changed"
                    renew_count += 1
                    if pos <= variants:
                        question_count += 1
                    else:
                        exam_count += 1
                except Exception as err:
                    failures.append((key,pos,type(err).__name__,str(err)[:280]))
                    print("FAILED",*failures[-1],flush=True)
            chapter_count += 1
            print("CH",key,question_count,exam_count,input_count,"failures",len(failures),flush=True)
    with app.app_context():
        assert counts() == before
        db.session.remove()
        db.engine.dispose()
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
            import traceback
            traceback.print_exc()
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
    print(f"CHAPTERS={chapter_count} VERIFIED={question_count} HISTORICAL={exam_count} ANSWERS={input_count} RENEWED={renew_count} FAILURES={len(failures)}")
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
