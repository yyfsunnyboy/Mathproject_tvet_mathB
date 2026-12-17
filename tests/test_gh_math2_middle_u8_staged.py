"""Student-route acceptance; source stems loaded only from an immutable backup."""
import os
from pathlib import Path
import sqlite3
from fractions import Fraction
import re

import pytest

from core import general_high_practice_policy as policy
from core.domain.promoted.univariate_statistics.gh_u8_stage_scaffolds import PROJECTIONS, generate_projection
from core.general_high_math2_u8_scaffolds import PROJECTIONS as EXTRA_PROJECTIONS
from core.general_high_math2_u8_scaffolds import generate_projection as generate_extra

def test_u8_scaffolds_independently_recompute_from_printed_numbers():
    for cid in PROJECTIONS:
        for seed in range(16):
            q=generate_projection(cid,seed)
            text=q["question_text"]
            if cid.endswith("_reverse_weighted"):
                x,z,target=map(Fraction,re.findall(r"([0-9]+(?:\.[0-9]+)?) 分",text))
                known=(2*x+5*z)/10
                computed=(known,(target-known)/Fraction(3,10))
            elif cid.endswith("_scale_from_max"):
                old_mean,sd,old_max,new_mean,new_max=map(Fraction,re.findall(r"[0-9]+",text.replace("a>0","")))
                ratio=(new_max-new_mean)/(old_max-old_mean)
                computed=(ratio,ratio*sd)
            elif cid.endswith("_inverse_affine"):
                a,b,mean,sd=map(Fraction,re.findall(r"-?[0-9]+",text))
                computed=((mean-b)/a,sd/abs(a))
            else:
                mean,sd,a,b=map(Fraction,re.findall(r"-?[0-9]+",text))
                computed=(a*mean+b,abs(a)*sd)
            assert q["correct_answer"] == {f"part_{i}":str(value) for i,value in enumerate(computed,1)}


def test_remaining_u8_scaffolds_recompute_from_visible_data():
    for cid in EXTRA_PROJECTIONS:
        for seed in range(32):
            q=generate_extra(cid,seed)
            nums=list(map(int,re.findall(r"[0-9]+",q["question_text"])))
            answers=q["correct_answer"]
            if cid.endswith("_affine_percentile"):
                data,k,b=nums[:10],nums[10],nums[11]
                p40=Fraction(data[3]+data[4],2)
                assert answers=={"part_1":str(p40),"part_2":str(k*p40+b)}
            else:
                a,b,c,d,sd=nums
                x=Fraction(answers["part_2"])
                values=(a,b,c,x,d)
                mean=sum(values)/5
                assert c < x < d and sum((v-mean)**2 for v in values)/5 == sd**2
                assert int(answers["part_1"])==a+b+c+d


@pytest.mark.parametrize("SID,stage_counts", [
    ("gh_Mean",(2,4,3)), ("gh_DataScalingAndShifting",(3,4,3)),
    ("gh_MedianAndPercentiles",(3,3,3)), ("gh_VarianceAndStandardDeviation",(3,3,3)),
])
def test_u8_stages_through_student_http_without_altering_chapter(tmp_path, monkeypatch, SID, stage_counts):
    from _practice_served_question import stored_answer
    from app import create_app
    from config import Config
    from models import SkillCurriculum, SkillInfo, TextbookExample, User, db

    default=Path(r"C:/Projects/Mathproject_tvet_mathB/instance/backups/gh-math2-u1-u9-20261216-170448/production-backup.db")
    source=Path(os.getenv("MATH2_U7_SOURCE_SNAPSHOT",str(default))).resolve()
    if not source.is_file():
        pytest.skip("Exact Math2 U7 source snapshot not available")
    with sqlite3.connect(source.as_uri()+"?mode=ro&immutable=1",uri=True) as conn:
        conn.row_factory=sqlite3.Row
        originals=[dict(row) for row in conn.execute("select * from textbook_examples where id between 12912 and 12946")]
    assert len(originals)==35
    chapter=originals[0]["source_chapter"]
    dbfile=tmp_path/"u8-staged.db"
    uri=f"sqlite:///{dbfile.as_posix()}"
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI",uri)
    monkeypatch.setattr(Config,"SQLALCHEMY_DATABASE_URI",uri)
    monkeypatch.setenv("SEED_DB_ONLY","1")
    monkeypatch.setenv("SECRET_KEY","u7-isolated-math2-acceptance-key")
    monkeypatch.setenv("MATHPROJECT_MATH2_ISOLATED_PREVIEW","1")
    monkeypatch.delenv("MATHPROJECT_MATH2_MIDDLE_STAGED",raising=False)
    caches=(policy._profiles,policy._catalog,policy._validated_routes,policy._math2_middle_unit)
    for cache in caches:
        cache.cache_clear()
    app=create_app(production=True)
    app.config.update(TESTING=True,SESSION_COOKIE_SECURE=False)
    with app.app_context():
        assert Path(db.engine.url.database)==dbfile
        user=User(username="u8_student_isolated",password_hash="unused",role="student",curriculum_code="general")
        db.session.add(user)
        db.session.add(SkillInfo(skill_id=SID,skill_en_name=SID,skill_ch_name=SID,category="test",
            description="test",gemini_prompt="test",is_active=True))
        db.session.add(SkillCurriculum(skill_id=SID,curriculum="general",grade=10,volume="數學2",
            chapter=chapter,section="8.一維數據分析",display_order=1))
        for other in {row["skill_id"] for row in originals} - {SID}:
            db.session.add(SkillInfo(skill_id=other,skill_en_name=other,skill_ch_name=other,category="test",description="test",gemini_prompt="test",is_active=True))
        cols={c.name for c in TextbookExample.__table__.columns}
        db.session.add_all(TextbookExample(**{k:v for k,v in row.items() if k in cols}) for row in originals)
        db.session.commit()
        user_id=user.id
        assert not policy.general_high_stage_routes(SID)
        old_chapter=policy.general_high_chapter_preview("數學2",chapter)
        assert old_chapter["chapter_only"]
        assert len(policy.checked_general_high_worksheet(old_chapter)) == 12
    monkeypatch.setenv("MATHPROJECT_MATH2_MIDDLE_STAGED","1")
    policy._catalog.cache_clear()
    with app.app_context():
        routes=policy.general_high_stage_routes(SID)
        assert policy.general_high_chapter_preview("數學2",chapter) is old_chapter
        assert [sum(stage==s for stage,_ in routes.values()) for s in policy.STAGE_KEYS]==list(stage_counts)
    client=app.test_client()
    with client.session_transaction() as session:
        session.update(_user_id=str(user_id),_fresh=True,current_curriculum="general")
    visited=set()
    for n in range(sum(stage_counts)):
        q=client.get("/get_next_question",query_string={"skill":SID,"mode":"type_rotation","level":1})
        payload=q.get_json()
        assert q.status_code==200 and "correct_answer" not in payload, payload
        kind=payload["mastery_problem_type_id"]
        assert kind not in visited, (n,kind)
        visited.add(kind)
        answer=stored_answer(payload)
        if payload["component_id"] in {"src_12926","src_12930"}:
            assert payload["visual_aids"], payload
        body={"skill_id":SID,"question_uid":payload["question_uid"]}
        if payload["component_id"] in PROJECTIONS or payload["component_id"] in EXTRA_PROJECTIONS:
            wrong={**answer,"part_1":"-1"}
            trial=client.post("/check_answer",json={**body,"answers":wrong})
            assert trial.status_code==200 and not trial.get_json()["correct"]
        if kind == "worksheet_src_12941_slot":
            assert "逗號" in payload["question_text"]
            body["answer"]=",".join(answer)
        elif payload["component_id"] in {"src_12923","src_12946"}:
            body["answer"]=",".join(answer)
        else:
            body["answers" if isinstance(answer,(dict,list)) else "answer"]=answer
        graded=client.post("/check_answer",json=body)
        assert graded.status_code==200 and graded.get_json()["correct"], (kind,answer,graded.get_json())
    assert visited==set(routes)
    with app.app_context():
        db.session.get(TextbookExample,{"gh_Mean":12913,"gh_DataScalingAndShifting":12942,"gh_MedianAndPercentiles":12920,"gh_VarianceAndStandardDeviation":12925}[SID]).problem_text="Unreviewed change"
        db.session.commit()
        assert not policy.general_high_stage_routes(SID)
    for cache in caches:
        cache.cache_clear()
