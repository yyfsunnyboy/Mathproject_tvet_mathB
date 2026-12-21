"""Approved source pin / compiled-domain rehearsal, local SQLite only."""
import json
import os
from pathlib import Path

from flask import Flask
import pytest

from core.domain.promoted.math3a_u08_plane_vectors import domain
from scripts.build_math3a_u08_release_bundle import compile_sources,write_wrappers


def test_frozen_package_against_existing_accepted_asset_paths(tmp_path):
    path=Path(__file__).resolve().parents[1]/"instance/u08_verified_source/verified-stage1.json"
    if not path.exists():
        pytest.skip("Local approved Stage1 snapshot is needed only for release rehearsal")
    from models import db,SkillInfo,TextbookExample
    rows=json.loads(path.read_bytes())["rows"]
    app=Flask("u08-release-candidate",root_path=str(tmp_path))
    app.config["SQLALCHEMY_DATABASE_URI"]="sqlite://"
    db.init_app(app)
    with app.app_context():
        db.create_all()
        for skill in {row["skill_id"] for row in rows}:
            db.session.add(SkillInfo(skill_id=skill,skill_en_name=skill,skill_ch_name=skill,
                                     category="qa",description="qa",gemini_prompt="qa"))
        for row in rows:
            anchor={k:row[k] for k in ("anchor_id","source_order")}
            assets=[]
            for image in row["images"]:
                rel=f"uploads/question_assets/general/{image['file']}"
                target=tmp_path/rel
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes((path.parent/image["file"]).read_bytes())
                assets.append({"path":rel,"display_path":rel,"sha256":image["sha256"],"visual_status":"accepted"})
            db.session.add(TextbookExample(**{k:row[k] for k in ("id","skill_id","problem_text","source_description","problem_type","detailed_solution")},
                     source_curriculum=domain.PINS["curriculum"],source_volume=domain.PINS["volume"],
                     source_chapter=domain.PINS["chapter"],source_section=domain.PINS["section"],
                     notes=json.dumps({"question_anchor":anchor,"image_assets":assets})))
        db.session.commit()
        from base64 import b64decode
        from hashlib import sha256
        from core.math3a_u08_manual_originals import entry_for_original, location_ids
        from core.math3a_u08_candidate_runtime import MANUAL_IDS
        assert set(location_ids())==MANUAL_IDS
        from unittest.mock import patch
        with patch("core.math3a_u08_candidate_runtime.manual_plot_pin",lambda sid: domain.PINS["sources"][str(sid)]):
            for sid in MANUAL_IDS:
                item=entry_for_original(db.session.get(TextbookExample,sid))
                assert item["mode"]=="ungraded" and item["u08_manual_original"] is True
                assert item["answer_input_type"]=="manual_drawing" and item["reference_solution"]
                if sid==2101605:
                    before=item["figure_media"][0]["url"]
                    assert sha256(b64decode(before.split(",",1)[1])).hexdigest()==domain.PINS["sources"][str(sid)]["figure_sha256"][0]
                    assert "reference_image" not in item
                elif sid==2101617:
                    assert item["figure_media"][0]["url"]!=item["reference_image"]
                else:
                    assert "figure_media" not in item and "reference_image" not in item
        bundle_path=os.environ.get("MATH3A_U08_APPROVED_LOCAL_BUNDLE")
        if bundle_path:
            # Explicitly activated only with the owner-reviewed hash bundle and scratch DB.
            from core.gencode.reviewed_capability_promotion import promote_reviewed_workspace
            from core.registry.promoted_capability_store import DEFAULT_PROMOTED_STORE
            from shutil import copyfile

            replay_store=tmp_path/"replayed_capability_store.json"
            copyfile(DEFAULT_PROMOTED_STORE,replay_store)
            outcome=promote_reviewed_workspace(bundle_path,teacher_approved=True,store_path=replay_store)
            assert len(outcome["operations_executed"])==51
            assert sum(outcome["operations_executed"].values())==102
            assert set(outcome["skill_bindings"])=={row["skill_id"] for row in rows}
            # Emit the actual registry result only to an explicitly chosen scratch artifact.
            export=os.environ.get("MATH3A_U08_LOCAL_PROMOTED_STORE_OUTPUT")
            if export:
                output=Path(export).resolve()
                assert output.is_relative_to(Path(os.environ["LOCALAPPDATA"]).resolve()/"Temp")
                assert not output.exists()
                output.write_bytes(replay_store.read_bytes())
        assert write_wrappers(tmp_path/"reviewed_facades")==51
        by_skill,ops,smokes,bindings=compile_sources()
        assert len(ops)==51 and set(by_skill)==set(bindings)
        assert sum(map(len,smokes.values()))==102
        for row in rows:
            sid=row["id"]
            if domain.PINS["sources"][str(sid)]["manual"]:
                with pytest.raises(ValueError):
                    domain.planned_type(sid)
                continue
            for seed in (0,7):
                op=domain.planned_type(sid)
                matrix=domain.build_source(seed=seed,domain_operation=op,constraints={"source_id":sid,"skill_id":row["skill_id"]})
                result=domain.adapt_source(matrix,domain_operation=op)
                actual=result["correct_answer"]
                assert domain.grade_verified(result,actual),(sid,seed)
                assert not domain.grade_verified(result,"not an answer")
        pictured = next(row for row in rows if row["images"] and not domain.PINS["sources"][str(row["id"])]["manual"])
        victim=tmp_path/f"uploads/question_assets/general/{pictured['images'][0]['file']}"
        victim.write_bytes(victim.read_bytes()+b"changed")
        sid=pictured["id"]
        with pytest.raises(ValueError):
            domain.build_source(seed=0,domain_operation=domain.planned_type(sid),constraints={"source_id":sid})
