from types import SimpleNamespace

from core.chapter_self_practice import build_chapter_plan


def row(id, label, *, chapter="1 排列組合", kind="self_assessment", volume="數學B4", stem=None):
    return SimpleNamespace(id=id, source_description=label, source_chapter=chapter,
                           source_curriculum="vocational", source_volume=volume,
                           source_section="1-2", problem_type=kind, notes=None,
                           problem_text=stem or f"stem{id}")


def test_source_order_before_real_exams_without_generator_or_database_id_order():
    rows = [row(22, "113統測B", kind="exam_practice"), row(17, "CH1自我評量 題2"),
            row(81, "CH1自我評量 題1"), row(4, "CH1自我評量 題1"),
            row(45, "CH2自我評量 題1", chapter="2 機率"),
            row(2, "統測題", kind="exam_practice"), row(1, "隨堂練習1", kind="in_class_practice")]
    plan = build_chapter_plan(rows, volume="數學B4", chapter="第1章 排列組合",
                              active_b4_ids=frozenset({22,17,81,45,2,1}))
    assert [q.row.id for q in plan.questions] == [81,17,22]
    assert plan.total == 3 and not plan.missing_textbook_numbers


def test_catalog_never_uses_stale_rows_or_invents_a_missing_source_question():
    rows = [row(6, "CH1自我評量 題2"), row(7, "CH1自我評量 題2"),
            row(8, "CH1自我評量 題4"), row(9, "112統測 B", kind="exam_practice")]
    kwargs = dict(volume="數學B4", chapter="1", active_b4_ids=frozenset({6,7,8,9}))
    plan = build_chapter_plan(rows, **kwargs)
    assert plan.missing_textbook_numbers == (1,3)
    assert plan.ambiguous_textbook_numbers == (2,)
    assert [q.row.id for q in plan.questions] == [8,9]
    assert not build_chapter_plan(rows, volume="數學B4", chapter="1").total


def test_actual_textbook_length_not_hardcoded():
    rows = [row(i, f"CH1自我評量 題{i}", volume="數學B3") for i in range(1, 26)]
    kwargs = dict(volume="數學B3", chapter="1")
    assert build_chapter_plan(rows[::-1], **kwargs).total == 25
    assert build_chapter_plan(rows, textbook_limit=20, **kwargs).total == 20


from test_b4_reference_grade_integration import actual_snapshot_app
from test_b4_staged_practice import _session


def test_actual_student_entry_follows_source_order_and_has_no_scoring_records(actual_snapshot_app):
    from models import PracticeAttempt, StudentProblemTypeMastery
    app, uid, ids = actual_snapshot_app
    client = _session(app, uid)
    query = {"volume": "數學B4", "chapter": "1 排列組合"}
    dashboard = client.get("/dashboard", query_string={
        "view": "curriculum", "curriculum": "vocational", "volume": "數學B4",
    })
    assert dashboard.status_code == 200
    assert "本章自我評量" in dashboard.get_data(as_text=True)
    first = client.get("/chapter-self-practice", query_string=query)
    assert first.status_code == 200
    first_page = first.get_data(as_text=True)
    assert "第 1 / 31 題・課本第 1 題" in first_page
    assert "參考答案：" not in first_page
    row_id = ids["vocational_math_B4_1-1_self_assessment_001_001"]
    with app.app_context():
        before = (PracticeAttempt.query.count(), StudentProblemTypeMastery.query.count())
    for selected, verdict in [("A","還不對"), ("C","答對了")]:
        verdict_page = client.post("/chapter-self-practice", query_string=query,
            data={"row": row_id, "action":"check", "answer":selected})
        assert verdict in verdict_page.get_data(as_text=True)
    last_textbook = client.get("/chapter-self-practice",query_string={**query,"item":25})
    assert "第 25 / 31 題・課本第 25 題" in last_textbook.get_data(as_text=True)
    first_exam = client.get("/chapter-self-practice",query_string={**query,"item":26})
    assert "第 26 / 31 題・" in first_exam.get_data(as_text=True)
    assert "統測" in first_exam.get_data(as_text=True)
    exam_pages = [client.get("/chapter-self-practice",query_string={**query,"item":i}).get_data(as_text=True)
                  for i in range(26,32)]
    assert any("109 統測 B" in page for page in exam_pages)
    with app.app_context():
        assert before == (PracticeAttempt.query.count(), StudentProblemTypeMastery.query.count())


def test_legacy_b1_display_prefix_is_not_the_chapter_authority():
    rows = [row(5, "CH1自我評量 題2", chapter="2 直線方程式", volume="數學B1"),
            row(9, "CH1自我評量 題1", chapter="1 坐標系", volume="數學B1")]
    plan = build_chapter_plan(rows, volume="數學B1", chapter="2")
    assert [q.row.id for q in plan.questions] == [5]
    assert plan.missing_textbook_numbers == (1,)


def test_legacy_full_source_pack_is_ordered_and_feedback_writes_nothing(actual_snapshot_app, monkeypatch, tmp_path):
    import hashlib
    import json
    from core import chapter_self_practice_legacy as legacy
    from models import PracticeAttempt, StudentProblemTypeMastery

    app, uid, _ = actual_snapshot_app
    client = _session(app, uid)
    monkeypatch.setattr(legacy, "bank_directory", lambda: tmp_path)
    bank = tmp_path / "B2-1.json"
    asset = b"fake png bytes for Flask route test"
    questions = [{"number": i, "correct_label": "B", "teacher_page": 9,
                  "original_text": f"核對題 {i}", "image_sha256": hashlib.sha256(asset).hexdigest()}
                 for i in range(1,21)]
    questions[4]["context_number"] = 4
    data = {"schema": 1, "book": "B2-1", "reviewed": True, "questions": questions}
    bank.write_text(json.dumps(data), encoding="utf8")
    query = {"volume":"數學B2","chapter":"第1章 三角函數"}
    for i in range(1,20):
        (tmp_path/f"B2-1-{i:02}.png").write_bytes(asset)
    assert client.get("/chapter-self-practice",query_string=query).status_code == 302
    (tmp_path/"B2-1-20.png").write_bytes(asset)
    with app.app_context():
        before = (PracticeAttempt.query.count(), StudentProblemTypeMastery.query.count())
    page = client.get("/chapter-self-practice",query_string={**query,"item":5})
    assert page.status_code == 200
    html = page.get_data(as_text=True)
    assert "第 5 / 20 題・課本第 5 題" in html
    assert "接續題共用資料" in html and "參考答案：" not in html
    photo = client.get("/chapter-self-practice-image",query_string={**query,"item":5})
    assert photo.status_code == 200 and photo.data == asset
    assert client.get("/chapter-self-practice-image",query_string={**query,"item":999}).status_code == 404
    for answer,message in (("A","還不對"),("B","答對了！")):
        result = client.post("/chapter-self-practice",query_string={**query,"item":5},
                             data={"row":"-5","action":"check","answer":answer})
        assert message in result.get_data(as_text=True)
    with app.app_context():
        assert before == (PracticeAttempt.query.count(), StudentProblemTypeMastery.query.count())
    (tmp_path/"B2-1-20.png").write_bytes(b"changed")
    assert client.get("/chapter-self-practice",query_string=query).status_code == 302


def test_actual_legacy_bank_chapters_and_card_denominators(actual_snapshot_app, monkeypatch):
    import os
    from pathlib import Path
    import pytest
    from core import chapter_self_practice_legacy as legacy
    from core.practice_type_mastery import get_skill_type_progress
    from models import SkillCurriculum, SkillInfo, db

    directory = os.getenv("LEGACY_CHAPTER_TEST_BANK")
    if not directory:
        pytest.skip("provide the privately staged textbook package")
    app,uid,_ = actual_snapshot_app
    client = _session(app, uid)
    monkeypatch.setattr(legacy, "bank_directory", lambda: Path(directory))
    counts = {"數學B1":[20,20,20],"數學B2":[20,15,20,20],"數學B3":[20,20,20,25]}
    sent = 0
    exam_sent = 0
    for volume, chapters in counts.items():
        for ch,count in enumerate(chapters,1):
            params={"volume":volume,"chapter":str(ch)}
            rows=legacy.read_chapter(volume,str(ch))
            assert len(rows)==count
            exams=legacy.read_chapter_exams(volume,str(ch))
            assert exams
            total=count+len(exams)
            for idx,row in enumerate(rows,1):
                query={**params,"item":idx}
                page=client.get("/chapter-self-practice",query_string=query)
                assert page.status_code==200 and f"第 {idx} / {total} 題・課本第 {idx} 題" in page.get_data(as_text=True)
                assert "參考答案：" not in page.get_data(as_text=True)
                verdict=client.post("/chapter-self-practice",query_string=query,data={"row":row.id,"action":"check","answer":row.correct_answer})
                assert "答對了！" in verdict.get_data(as_text=True),(volume,ch,idx)
                sent+=1
            for idx in range(count+1,total+1):
                query={**params,"item":idx}
                text=client.get("/chapter-self-practice",query_string=query).get_data(as_text=True)
                assert f"第 {idx} / {total} 題・" in text and "統測" in text
                valid=[row for row in exams if f'value="{row.id}"' in text]
                assert len(valid)==1
                row=valid[0]
                result=client.post("/chapter-self-practice",query_string=query,
                                   data={"row":row.id,"action":"check","answer":row.correct_answer})
                assert "答對了！" in result.get_data(as_text=True),(volume,ch,idx)
                assert client.get("/chapter-self-practice-image",query_string={**params,"item":-row.id}).status_code==200
                exam_sent+=1
    assert sent==220 and exam_sent==32
    skill="vh_數學B2_ArcLengthAndAreaOfSector"
    with app.app_context():
        db.session.add(SkillInfo(skill_id=skill,skill_en_name=skill,skill_ch_name="扇形的弧長與面積",category="fixture",
                                 description="fixture",gemini_prompt="fixture",is_active=True))
        db.session.add(SkillCurriculum(skill_id=skill,curriculum="vocational",grade=2,volume="數學B2",
                                       chapter="第1章 三角函數",section="1-1",display_order=1))
        db.session.commit()
        with monkeypatch.context() as stock:
            stock.setattr(legacy,"bank_directory",lambda: Path(directory)/"absent")
            baseline={s['id']:s['total'] for s in get_skill_type_progress(uid,skill)["stages"]}
    with app.app_context():
        progress={s['id']:s for s in get_skill_type_progress(uid,skill)["stages"]}
        assert progress["basic"]["total"]==baseline["basic"]
        assert progress["advanced"]["total"]==baseline["advanced"]
        assert progress["assessment"]["total"]==baseline["assessment"]+2,progress
        candidates=legacy.assessment_candidates(skill)
        key="compute_sector_area_from_given_angle_choice"
        assert len(candidates[key])==2
        expected={f"chapter_original_B2_1_{-r.id}":r.correct_answer for r in candidates[key]}
    r=client.get("/get_next_question",query_string={"skill":skill,"problem_type":key})
    assert r.status_code==200,r.get_json()
    q=r.get_json()
    assert q["route_mode"]=="legacy_reviewed_chapter_original" and q["problem_type_id"]==key
    assert "answer" not in q and "correct_answer" not in q
    asset=q["image_assets"][0]["url"]
    assert client.get(asset).status_code==200
    for letter,expected_correct in [("A",False),(expected[q["component_id"]],True)]:
        result=client.post("/check_answer",json={"skill_id":skill,"question_uid":q["question_uid"],
                                                "problem_type_id":q["problem_type_id"],"answer":letter})
        assert result.get_json()["correct"] is expected_correct,result.get_json()
    with app.app_context():
        final={s['id']:s for s in get_skill_type_progress(uid,skill)["stages"]}
        assert final["assessment"]["mastered"]==1,final
        from core.practice_type_mastery import record_type_attempt
        # Use an isolated learner with prerequisites satisfied to exercise what
        # the actual Skill card requests, not just a forced problem_type.
        for stage_name in ("basic","advanced"):
            for type_id in final[stage_name]["types"]:
                record_type_attempt(user_id=uid,skill_id=skill,problem_type_id=type_id,
                                    is_correct=True,commit=True)
    selected=client.get("/get_next_question",query_string={"skill":skill,"mode":"type_rotation"}).get_json()
    assert selected["route_mode"]=="legacy_reviewed_chapter_original"
    assert selected["problem_type_id"]=="solve_radius_from_sector_area_choice"
    # Review can score feedback, but must never change independent mastery.
    reviewed=client.get("/get_next_question",query_string={"skill":skill,"mode":"type_rotation",
                                                           "review_stage":"assessment"}).get_json()
    with app.app_context():
        by_type=legacy.assessment_candidates(skill)
        answers={f"chapter_original_B2_1_{-r.id}":r.correct_answer for r in by_type[reviewed["problem_type_id"]]}
    feedback=client.post("/check_answer",json={"skill_id":skill,"question_uid":reviewed["question_uid"],
                                               "problem_type_id":reviewed["problem_type_id"],
                                               "answer":answers[reviewed["component_id"]]})
    assert feedback.get_json()["correct"] is True
    with app.app_context():
        stages={s['id']:s for s in get_skill_type_progress(uid,skill)["stages"]}
        assert stages["assessment"]["mastered"]==1



def test_every_recovered_card_type_is_runnable_and_credited(actual_snapshot_app, monkeypatch):
    import os
    from pathlib import Path
    import pytest
    from core import chapter_self_practice_legacy as legacy
    from core.practice_type_mastery import get_skill_type_progress
    from models import SkillCurriculum, SkillInfo, User, db

    directory = os.getenv("LEGACY_CHAPTER_TEST_BANK")
    if not directory:
        pytest.skip("provide the privately staged textbook package")
    app,uid,_ = actual_snapshot_app
    monkeypatch.setattr(legacy, "bank_directory", lambda: Path(directory))
    affected = {}
    for volume, ch in (("數學B1",2),("數學B1",3),("數學B2",1)):
        for row in legacy.read_chapter(volume,str(ch)):
            if row.assessment:
                affected[row.assessment["skill_id"]] = (volume,ch)
    assert len(affected)==11
    with app.app_context():
        for order,(skill,(volume,ch)) in enumerate(affected.items()):
            if db.session.get(SkillInfo, skill) is None:
                db.session.add(SkillInfo(skill_id=skill,skill_en_name=skill,skill_ch_name=skill,category="fixture",
                                         description="fixture",gemini_prompt="fixture",is_active=True))
                db.session.add(SkillCurriculum(skill_id=skill,curriculum="vocational",grade=2,volume=volume,
                                               chapter=str(ch),section=f"{ch}-1",display_order=order))
        learner = User(username="legacy_assessment_student",password_hash="unused",role="student",curriculum_code="vocational")
        db.session.add(learner)
        db.session.commit()
        uid = learner.id
    client = _session(app, uid)
    n=0
    for skill in affected:
        with app.app_context():
            with monkeypatch.context() as stock:
                stock.setattr(legacy,"bank_directory",lambda: Path(directory)/"absent")
                baseline={s["id"]:s["total"] for s in get_skill_type_progress(uid,skill)["stages"]}
            added=legacy.assessment_candidates(skill)
            live={s["id"]:s for s in get_skill_type_progress(uid,skill)["stages"]}
            assert live["basic"]["total"]==baseline["basic"],skill
            assert live["advanced"]["total"]==baseline["advanced"],skill
            assert live["assessment"]["total"]==baseline["assessment"]+len(added),(skill,live,baseline)
        for key, rows in added.items():
            r=client.get("/get_next_question",query_string={"skill":skill,"problem_type":key})
            q=r.get_json()
            assert r.status_code==200 and q["route_mode"]=="legacy_reviewed_chapter_original",(skill,key,q)
            assert "answer" not in q and "correct_answer" not in q
            actual={f"chapter_original_{row.source_volume[-2:]}_{row.chapter_number}_{-row.id}":row.correct_answer for row in rows}
            answer=actual[q["component_id"]]
            posted=client.post("/check_answer",json={"skill_id":skill,"question_uid":q["question_uid"],
                                                    "problem_type_id":key,"answer":answer})
            assert posted.get_json()["correct"] is True,(skill,key,posted.get_json())
            n+=1
        with app.app_context():
            after={s["id"]:s for s in get_skill_type_progress(uid,skill)["stages"]}
            assert after["assessment"]["mastered"]==len(added),(skill,after)
            assert after["assessment"]["total"]==live["assessment"]["total"], (skill,live["assessment"]["types"],after["assessment"]["types"])
    assert n==20


from test_b4_retest_browser import browser
from test_b4_reference_grade_integration import staged_app


def test_legacy_chapter_student_browser_renders_original_and_exam(browser, monkeypatch):
    import os
    from pathlib import Path
    from urllib.parse import urlencode
    import pytest
    from core import chapter_self_practice_legacy as legacy

    directory = os.getenv("LEGACY_CHAPTER_TEST_BANK")
    if not directory:
        pytest.skip("provide the privately staged textbook package")
    monkeypatch.setattr(legacy, "bank_directory", lambda: Path(directory))
    base, tab = browser
    tab.call("Emulation.setDeviceMetricsOverride",width=390,height=844,deviceScaleFactor=1,mobile=False)
    def open_item(volume, chapter, item):
        query=urlencode({"volume":volume,"chapter":chapter,"item":item})
        tab.call("Page.navigate",url=base+"/chapter-self-practice?"+query)
        tab.wait("document.querySelector('figure img')?.naturalWidth > 0")
        assert tab.js("document.documentElement.scrollWidth <= innerWidth")
    open_item("數學B2","第1章 三角函數", 16)
    tab.wait("document.querySelector('h2').textContent.includes('第 16 / 23 題')")
    tab.js("document.querySelector('input[name=answer][value=B]').click(); document.querySelector('button[value=check]').click(); true")
    tab.wait("document.querySelector('[role=status]')?.textContent.includes('答對了')")
    open_item("數學B2","第1章 三角函數",21)
    tab.wait("document.querySelector('h2').textContent.includes('統測')")
    open_item("數學B3","第3章 二元一次不等式及其應用",20)
    tab.wait("document.querySelector('figcaption')?.textContent.includes('上一題')")
    tab.wait("[...document.querySelectorAll('figure img')].every(i=>i.naturalWidth>0)")
