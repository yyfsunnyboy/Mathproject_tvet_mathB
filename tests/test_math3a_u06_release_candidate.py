"""Approved source pin / compiled-domain rehearsal, local SQLite only."""
import json
import os
from pathlib import Path

from flask import Flask
import pytest

from core.domain.promoted.math3a_u06_logarithms import domain
from scripts.build_math3a_u06_release_bundle import compile_sources,write_wrappers


def test_frozen_package_against_exact_replayed_sources(tmp_path):
    path=Path(__file__).resolve().parents[1]/"instance/u06_verified_source/verified-stage1.json"
    if not path.exists():
        pytest.skip("Local approved Stage1 snapshot is needed only for release rehearsal")
    from models import db,SkillInfo,TextbookExample
    rows=json.loads(path.read_bytes())["rows"]
    app=Flask("u06-release-candidate",root_path=str(tmp_path))
    app.config["SQLALCHEMY_DATABASE_URI"]="sqlite://"
    db.init_app(app)
    with app.app_context():
        db.create_all()
        for skill in {row["skill_id"] for row in rows}:
            db.session.add(SkillInfo(skill_id=skill,skill_en_name=skill,skill_ch_name=skill,
                                     category="qa",description="qa",gemini_prompt="qa"))
        for row in rows:
            anchor={k:row[k] for k in ("anchor_id","source_order")}
            assert not row['images']
            db.session.add(TextbookExample(**{k:row[k] for k in ("id","skill_id","problem_text","source_description","problem_type","detailed_solution")},
                     source_curriculum=domain.PINS["curriculum"],source_volume=domain.PINS["volume"],
                     source_chapter=domain.PINS["chapter"],source_section=domain.PINS["section"],
                     notes=json.dumps({"question_anchor":anchor,"image_assets":[]})))
        db.session.commit()
        bundle_path=os.environ.get("MATH3A_U06_APPROVED_LOCAL_BUNDLE")
        if bundle_path:
            # Explicitly activated only with the owner-reviewed hash bundle and scratch DB.
            from core.gencode.reviewed_capability_promotion import promote_reviewed_workspace
            from core.registry.promoted_capability_store import DEFAULT_PROMOTED_STORE
            from shutil import copyfile

            replay_store=tmp_path/"replayed_capability_store.json"
            copyfile(DEFAULT_PROMOTED_STORE,replay_store)
            outcome=promote_reviewed_workspace(bundle_path,teacher_approved=True,store_path=replay_store)
            assert len(outcome["operations_executed"])==38
            assert sum(outcome["operations_executed"].values())==76
            assert set(outcome["skill_bindings"])=={row["skill_id"] for row in rows}
            # Emit the actual registry result only to an explicitly chosen scratch artifact.
            export=os.environ.get("MATH3A_U06_LOCAL_PROMOTED_STORE_OUTPUT")
            if export:
                output=Path(export).resolve()
                assert output.is_relative_to(Path(os.environ["LOCALAPPDATA"]).resolve()/"Temp")
                assert not output.exists()
                output.write_bytes(replay_store.read_bytes())
        assert write_wrappers(tmp_path/"reviewed_facades")==38
        by_skill,ops,smokes,bindings=compile_sources()
        assert len(ops)==38 and set(by_skill)==set(bindings)
        assert sum(map(len,smokes.values()))==76
        for row in rows:
            sid=row["id"]
            for seed in range(40):
                op=domain.planned_type(sid)
                matrix=domain.build_source(seed=seed,domain_operation=op,constraints={"source_id":sid,"skill_id":row["skill_id"]})
                result=domain.adapt_source(matrix,domain_operation=op)
                actual=result["correct_answer"]
                assert domain.grade_verified(result,actual),(sid,seed)
                assert not domain.grade_verified(result,"not an answer")
        sid = rows[0]["id"]
        pinned = db.session.get(TextbookExample, sid)
        pinned.problem_text += " modified"
        db.session.flush()
        with pytest.raises(ValueError):
            domain.build_source(seed=0,domain_operation=domain.planned_type(sid),constraints={"source_id":sid})
