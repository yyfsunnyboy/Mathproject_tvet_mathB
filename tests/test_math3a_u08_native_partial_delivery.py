"""Use the exact student entry point to verify both reviewed partial originals."""
import base64
import json
from hashlib import sha256
from pathlib import Path

import pytest


def test_native_u08_mixed_delivery_exposes_only_objective_fields(tmp_path,monkeypatch):
    from core.math3a_u08_candidate_binding import COVERAGE,SNAPSHOT
    if not SNAPSHOT.exists():
        pytest.skip("Exact reviewed source shipment is local fixture data")
    from config import Config
    from app import create_app
    from core.domain.promoted.math3a_u08_plane_vectors import domain
    from models import db,SkillInfo,TextbookExample,User
    from werkzeug.security import generate_password_hash

    path=tmp_path/"u08-candidate-runtime.sqlite"
    uri="sqlite:///"+path.as_posix()
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI",uri)
    monkeypatch.setattr(Config,"SQLALCHEMY_DATABASE_URI",uri)
    app=create_app()
    app.root_path=str(tmp_path)
    app.config.update(TESTING=True,WTF_CSRF_ENABLED=False,MATH3A_U08_ISOLATED_CANDIDATE=True,
                      MATH3A_U08_ISOLATED_DB=str(path),MATH3A_U08_ISOLATED_SNAPSHOT=str(SNAPSHOT),
                      MATH3A_U08_ISOLATED_SNAPSHOT_SHA256=COVERAGE["snapshot_sha256"])
    obj=json.loads(SNAPSHOT.read_bytes())
    try:
        with app.app_context():
            assert Path(db.engine.url.database).resolve()==path.resolve()
            for skill in COVERAGE["skills"]:
                db.session.add(SkillInfo(skill_id=skill,skill_en_name=skill,skill_ch_name=skill,
                                         category="qa",description="qa",gemini_prompt="qa"))
            for row in obj["rows"]:
                anchor={k:row[k] for k in ("anchor_id","source_order")}
                figures=[]
                for image in row["images"]:
                    rel=f"uploads/question_assets/general/{image['file']}"
                    target=tmp_path/rel
                    target.parent.mkdir(parents=True,exist_ok=True)
                    target.write_bytes((SNAPSHOT.parent/image["file"]).read_bytes())
                    figures.append({"path":rel,"display_path":rel,"sha256":image["sha256"],"visual_status":"accepted"})
                fields={k:row[k] for k in ("id","skill_id","problem_text","source_description","problem_type","detailed_solution")}
                db.session.add(TextbookExample(**fields,source_curriculum=obj["curriculum"],source_volume=obj["volume"],
                    source_chapter=obj["chapter"],source_section=domain.PINS["section"],
                    notes=json.dumps({"question_anchor":anchor,"image_assets":figures})))
            user=User(username="u08-partial-qa-scratch",role="student",curriculum_code="general",
                      password_hash=generate_password_hash("scratch-only-test"))
            db.session.add(user)
            db.session.commit()
            uid=str(user.id)
        with app.test_client() as client:
            with client.session_transaction() as state:
                state["_user_id"],state["_fresh"]=uid,True
            for sid,answers in ((2101621,{"x":"1/3","y":"1/3"}),(2101629,{"area1":"12","area2":"24"})):
                pin=domain.PINS["sources"][str(sid)]
                response=client.get("/get_next_question",query_string={"skill":pin["skill"],
                    "component_id":f"src_{sid}","gen_seed":0})
                assert response.status_code==200,response.get_data(as_text=True)[:250]
                question=response.json
                assert question["u08_partial_original"] is True
                assert {p["key"] for p in question["answer_contract"]["parts"]}==set(answers)
                assert all(key not in question for key in ("answer","correct_answer","reference_image","reference_solution"))
                figures=question.get("figure_media",[])
                assert [sha256(base64.b64decode(f["url"].split(",",1)[1])).hexdigest() for f in figures]==pin["figure_sha256"]
                ids={k:question[k] for k in ("question_uid","question_text_hash","skill_id","problem_type_id")}
                not_all=client.post("/check_answer",json={**ids,"answers":dict(list(answers.items())[:1])})
                assert not_all.status_code==200 and not_all.json["correct"] is False
                assert "correct_answer" not in not_all.json
                solved=client.post("/check_answer",json={**ids,"answers":answers})
                assert solved.status_code==200 and solved.json["correct"] is True
    finally:
        with app.app_context():
            db.session.remove()
            db.engine.dispose()
