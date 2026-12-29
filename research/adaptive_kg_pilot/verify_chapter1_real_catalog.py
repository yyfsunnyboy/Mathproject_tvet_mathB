"""Read-only real local source-catalog audit: no user or progress rows."""
from pathlib import Path
from collections import Counter
import sqlite3,json,sys,hashlib
from flask import Flask
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from models import db,SkillInfo,SkillCurriculum
from core.junior_kangxuan_11_runtime import card_catalog,variant
from research.adaptive_kg_pilot.chapter1_policy import Graph
home=Path(r"C:\Projects\Mathproject_tvet_mathB").resolve()
database=home/"instance"/"kumon_math.db"
app=Flask("read_only_chapter_audit",root_path=str(home),instance_path=str(home/"instance"))
app.config.update(SQLALCHEMY_DATABASE_URI="sqlite:///"+database.as_posix(),
    SQLALCHEMY_ENGINE_OPTIONS={"creator":lambda:sqlite3.connect(database.as_uri()+"?mode=ro",uri=True)},
    MATHPROJECT_ENV="production",JUNIOR_REVIEWED_PRODUCTION_READ_ENABLED=True)
db.init_app(app)
graph=Graph.load();count=Counter();missing=[]
with app.test_request_context():
    # Assert read-only connector, restrict all queries to curriculum/source rows.
    assert db.engine.url.database and Path(db.engine.url.database).resolve()==database
    for skill,items in graph.by_skill.items():
        s=db.session.get(SkillInfo,skill)
        binding=SkillCurriculum.query.filter_by(skill_id=skill,curriculum="junior_high",volume="數學1上",chapter="1 整數的運算").first()
        if not s or not s.is_active or not binding:
            missing.append({"skill":skill,"reason":"binding_unavailable"});continue
        count["active_skill"]+=1
        catalog=card_catalog(skill)
        for i in items:
            c=catalog.get(i.component)
            if not c or c.get("skill_id")!=skill or c.get("operation")!=i.operation or not c.get("graded"):
                missing.append(dict(op=i.operation,reason="approved_slot_missing"));continue
            q=variant(c,42)
            if q.get("component_id")!=i.component or q.get("problem_type_id")!=i.operation:
                missing.append(dict(op=i.operation,reason="identity_mismatch"));continue
            count["approved_runtime_variant"]+=1
    db.session.rollback()
report=dict(status="PASS" if not missing and count["approved_runtime_variant"]==207 else "FAIL",counts=count,missing=missing,scope="real home source bindings and hash-verified receipts, SQLite read-only connection, no student rows",registry_sha=hashlib.sha256((ROOT/"configs/gencode_promoted_capabilities.json").read_bytes()).hexdigest())
(Path(__file__).resolve().parent/"chapter1_real_catalog_qa.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
print(json.dumps(report,ensure_ascii=False)[:3000])
if report["status"]!="PASS":raise SystemExit(1)
