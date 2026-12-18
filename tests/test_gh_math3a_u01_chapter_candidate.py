"""Exercise the existing chapter route with in-memory candidate bindings.

Nothing in this fixture activates the Math3A chapter in a deployed catalog.
"""

import json
import os
from pathlib import Path
import re
import sqlite3
import sys
from types import SimpleNamespace

import pytest


def test_math3a_candidate_chapter_uses_normal_practice(tmp_path, monkeypatch):
    from app import create_app
    from config import Config
    from core import general_high_practice_policy as policy
    from core.practice_question_store import _STORE
    from models import db, MistakeLog, PracticeAttempt, SkillCurriculum, SkillInfo, StudentProblemTypeMastery, TextbookExample, User
    from agent_domains_candidate import (
        gh_math3a_u01_motion_v3 as motion,
        gh_math3a_u01_sector_figure_v3 as figures,
        gh_math3a_u01_sector_text_v3 as sectors,
    )
    from agent_domains_candidate.math3a_u01_angles import source_contracts as angles

    snapshot = os.environ.get("MATHPROJECT_MATH3A_U01_SOURCE_DB")
    native = os.environ.get("MATHPROJECT_MATH3A_U01_NATIVE_REHEARSAL") == "1"
    if not snapshot and not native:
        pytest.skip("an explicit immutable source database is required")
    candidate_catalog = angles.PIN
    vol, chapter = candidate_catalog["volume"], candidate_catalog["chapter"]
    if snapshot:
        with sqlite3.connect(Path(snapshot).resolve().as_uri()+"?mode=ro",uri=True) as conn:
            conn.row_factory=sqlite3.Row
            originals={int(r["id"]):dict(r) for r in conn.execute(
                "select * from textbook_examples where source_curriculum=? and source_volume=? and source_chapter=?",
                ("general",vol,chapter))}
    else:
        from copy import deepcopy
        from core.domain.promoted.math3a_u01_radians.domain import _ROWS
        originals = {int(key): {"source_section": "1", **deepcopy(row), "notes": json.dumps(row.get("notes") or {})}
                     for key, row in _ROWS.items()}
    assert len(originals)==37

    def issue(source_id, seed):
        row=originals[source_id]
        if source_id in angles.SOURCES:
            q=angles.build(row,seed)
            q["problem_type_id"]=f"m3a_angle_{source_id}_review"
            q["component_id"]=f"src_{source_id}"
            q["explanation_steps"]=q["solution_steps"]
            q["answer_type"]=q["answer_contract"]["answer_type"]
        else:
            fn=(motion.generate_candidate if source_id in motion.OPS
                else figures.generate_candidate if source_id in figures.OPS
                else sectors.generate_candidate)
            q=fn(source_id,seed=seed)
        q.update(textbook_example_id=source_id, skill_id=row["skill_id"], correct_answer=q["answer"],graded=True)
        return q

    skills={r["skill_id"] for r in originals.values()}
    stage_map={sid:{} for sid in skills}
    unit={"status":"released","curriculum":"general","volume":vol,"unit":chapter,
          "skills":{sid:{} for sid in skills},"worksheet":[]}
    for slot in candidate_catalog["worksheet"]:
        source_id=slot["source_id"]
        sample=issue(source_id,42)
        skill=sample["skill_id"]
        mastery=slot["mastery_id"]
        unit["worksheet"].append({"example":source_id,"skill":skill,
                                  "type":sample["problem_type_id"],"mastery_type":mastery})
        stage_map[skill][mastery]=("assessment",[f"src_{source_id}"])

    def facade(skill):
        def generate(*,component_id,seed):
            q=issue(int(component_id.removeprefix("src_")),seed)
            assert q["skill_id"]==skill
            return q
        return SimpleNamespace(generate=generate)
    if not native:
        for s in skills:
            monkeypatch.setitem(sys.modules,"skills."+s,facade(s))
        normal_lookup=policy.general_high_chapter_preview
        normal_stages=policy.general_high_stage_routes
        monkeypatch.setattr(policy,"general_high_chapter_preview",
                            lambda volume,ch:unit if (volume,ch)==(vol,chapter) else normal_lookup(volume,ch))
        monkeypatch.setattr(policy,"general_high_stage_routes",
                            lambda skill:stage_map[skill] if skill in stage_map else normal_stages(skill))
    else:
        from agent_domains_candidate.gh_math3a_u01_review_dispatch import build_profile
        from scripts.repair_math3a_u01_reviewed_table import _catalog
        unit=build_profile()
        originals[2101351]["problem_text"]=_catalog()["verified_stems"]["隨堂練習4"]["problem_text_repair"]
    isolated=tmp_path/"math3a-chapter.sqlite"
    uri="sqlite:///"+isolated.as_posix()
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI",uri)
    monkeypatch.setattr(Config,"SQLALCHEMY_DATABASE_URI",uri)
    monkeypatch.setenv("SEED_DB_ONLY","1")
    monkeypatch.setenv("SECRET_KEY","isolated-math3a-chapter-test-never-use-in-production")
    app=create_app(production=True)
    app.config.update(TESTING=True,SESSION_COOKIE_SECURE=False,WTF_CSRF_ENABLED=False)
    with app.app_context():
        assert Path(db.engine.url.database).resolve()==isolated
        student=User(username="qa_m3a_chapter",password_hash="unused",role="student",curriculum_code="general")
        db.session.add(student)
        for skill in skills:
            db.session.add(SkillInfo(skill_id=skill,skill_en_name=skill,skill_ch_name=skill,
                                     category="qa",description="qa",gemini_prompt="qa",is_active=True))
            db.session.add(SkillCurriculum(skill_id=skill,curriculum="general",grade=11,
                                           volume=vol,chapter=chapter,section="1"))
        columns=set(TextbookExample.__table__.columns.keys())
        db.session.add_all([TextbookExample(**{k:v for k,v in row.items() if k in columns}) for row in originals.values()])
        db.session.commit()
        uid=student.id
    client=app.test_client()
    with client.session_transaction() as login:
        login.update(_user_id=str(uid),_fresh=True,current_curriculum="general")
        login["chapter_assessment_rounds"]={f"gh:{vol}:{chapter}":"m3a-u01-native-walkthrough"}

    def get(pos,renew=False):
        params={"volume":vol,"chapter":chapter,"item":pos}
        if renew:
            resp=client.post("/chapter-self-practice",query_string=params,data={"action":"regenerate"})
            assert resp.status_code==303,(pos,resp.status_code)
            resp=client.get(resp.location)
        else:
            resp=client.get("/chapter-self-practice",query_string=params)
        assert resp.status_code==200,(pos,resp.status_code)
        html=resp.get_data(as_text=True)
        q=json.loads(re.search(r"const CHAPTER_QUESTION = (.*?);\s*\n",html)[1])
        params=json.loads(re.search(r"const CHAPTER_ASSESSMENT = (.*?);\s*\n",html)[1])
        assert params["pos"]==pos and params["total"]==16
        assert bool(params["next_url"])==(pos<16)
        assert not {"answer","correct_answer","reference_solution","explanation_steps"}&q.keys()
        assert "value=\"regenerate\"" in html and "CHAPTER_ASSESSMENT" in html
        return q

    def grade(q,answer):
        resp=client.post("/check_answer",json=dict(skill_id=q["skill_id"],question_uid=q["question_uid"],
                         question_text_hash=q["question_text_hash"],problem_type_id=q["problem_type_id"],answer=answer))
        assert resp.status_code==200,resp.get_data(as_text=True)[:300]
        return resp.get_json()

    def identity(q):
        return (q["question_text"],q.get("choices"),q.get("image_base64"))

    for pos,slot in enumerate(unit["worksheet"],1):
        neighbor=pos+1 if pos<16 else 1
        was=identity(get(neighbor))
        first=get(pos)
        assert first["textbook_example_id"]==slot["example"]
        if native:
            assert first["keyboard_groups"] == ([] if first["answer_type"] == "single_choice" else ["angle"])
        if pos<=5:
            assert first["answer_type"]=="single_choice"
            assert len(first["choices"])==2 and not first["answer_contract"].get("parts")
        for renew in (False,True):
            q=get(pos,True) if renew else first
            real=next(v[q["question_uid"]] for v in _STORE.values() if q["question_uid"] in v)
            answer=real["correct_answer"]
            if isinstance(answer,dict):
                wrong={**answer,next(iter(answer)):"123456789"}
                assert not grade(q,{})["correct"]
            else:
                wrong="A" if answer!="A" else "B"
            assert grade(q,wrong)["correct"] is False,pos
            assert grade(q,answer)["correct"] is True,(pos,answer)
        assert identity(first)!=identity(q)
        assert identity(get(neighbor))==was
    with app.app_context():
        for model in (StudentProblemTypeMastery,PracticeAttempt,MistakeLog):
            assert db.session.query(model).count()==0
    if native:
        with app.test_request_context():
            plans={skill:policy.general_high_stage_routes(skill) for skill in skills}
            by_skill=[]
            for skill in unit["skills"]:
                by_skill.append([sum(s==stage for s,_ in plans[skill].values()) for stage in policy.STAGE_KEYS])
            assert by_skill==[[2,4,5],[2,6,10],[1,2,1]]
        seen=set()
        for skill, plan in plans.items():
            observed=set()
            for _ in plan:
                resp=client.get("/get_next_question",query_string={"skill":skill,"mode":"type_rotation","level":1})
                p=resp.get_json()
                assert resp.status_code==200 and p,(skill,p)
                assert "correct_answer" not in p and p["mastery_problem_type_id"] not in observed
                assert p["keyboard_groups"] == ([] if p["answer_type"] in {"single_choice", "multi_choice"} else ["angle"])
                key=p["mastery_problem_type_id"]
                observed.add(key)
                assert p["component_id"] in plan[key][1] and p["practice_stage"]==plan[key][0]
                real=next(v[p["question_uid"]] for v in _STORE.values() if p["question_uid"] in v)
                expected=real["correct_answer"]
                if key == "m3a_u01_radian_to_degree":
                    assert p["component_id"] == "src_2101344"
                    assert len(expected) == 2
                    # The pi-only answer does not complete this required two-kind item.
                    partial = grade(p, {next(iter(expected)): next(iter(expected.values()))})
                    assert not partial["correct"]
                    assert not partial.get("mastered_types") or partial["mastered_types"] == len(observed) - 1
                if isinstance(expected, dict):
                    wrong={**expected,next(iter(expected)):"999999999"}
                    assert not grade(p,{})["correct"]
                elif isinstance(expected,(list,tuple)):
                    wrong=[expected[0]] # this lesson requires at least two selections
                    expected=list(reversed(expected))
                else:
                    wrong="B" if expected=="A" else "A"
                assert not grade(p,wrong)["correct"],(skill,key)
                assert grade(p,expected)["correct"],(skill,key,expected,p["answer_contract"])
                if key == "m3a_u01_radian_to_degree":
                    from core.routes import practice as practice_routes

                    original_choice = practice_routes.random.choice
                    with monkeypatch.context() as review_choice:
                        review_choice.setattr(practice_routes.random, "choice", lambda options:
                                               key if key in options else original_choice(options))
                        review = client.get("/get_next_question", query_string={
                            "skill": skill, "mode": "type_rotation", "review_stage": "basic",
                        })
                    assert review.status_code == 200, review.get_json()
                    reviewed = review.get_json()
                    assert reviewed["mastery_problem_type_id"] == key
                    assert reviewed["component_id"] == "src_2101350"
            assert observed==set(plan)
            seen.update(observed)
        assert len(seen)==33
