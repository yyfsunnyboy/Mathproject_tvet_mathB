"""Exercise approved elective rubric dispatch in formal mode, on a scratch DB."""
import copy
from importlib import import_module
import json
from pathlib import Path
import sqlite3

import pytest

ROOT=Path(__file__).resolve().parents[1]
COVERAGES=sorted((ROOT/"configs").glob("general_high_elective_a*_u*_candidate_coverage.json"))
SOURCE_DB=ROOT/"instance/kumon_math.db"

@pytest.fixture
def formal_app(tmp_path,monkeypatch):
    if not SOURCE_DB.exists():
        pytest.skip("read-only source DB snapshot required")
    from app import create_app
    from config import Config
    from models import db
    scratch=tmp_path/"formal-grade-scratch.sqlite"
    with sqlite3.connect(f"file:{SOURCE_DB.as_posix()}?mode=ro",uri=True) as source, sqlite3.connect(scratch) as destination:
        source.backup(destination)
    uri=f"sqlite:///{scratch.as_posix()}"
    monkeypatch.setenv("MATHPROJECT_DATABASE_URI",uri)
    monkeypatch.setattr(Config,"SQLALCHEMY_DATABASE_URI",uri)
    app=create_app()
    app.config.update(TESTING=False,WTF_CSRF_ENABLED=False)
    with app.app_context():
        assert Path(db.engine.url.database).resolve()==scratch.resolve()
        yield app
        db.session.remove()
        db.engine.dispose()

@pytest.mark.parametrize("coverage",COVERAGES,ids=lambda p:p.stem)
def test_formal_promoted_rubric_rejects_forged_and_wrong_accepts_right(formal_app,coverage,monkeypatch):
    cfg=json.loads(coverage.read_text(encoding="utf8"))
    module=coverage.stem.removeprefix("general_high_").removesuffix("_candidate_coverage")
    runtime=import_module("core."+module+"_candidate_runtime")
    domain=import_module("core.domain.promoted."+runtime.PACKAGE_DIR.name+".domain")
    assert runtime.released()
    candidates=[p for p in domain.PINS["sources"].values() if p["stage"]!="assessment"]
    pin=next(p for p in candidates if not cfg["sources"][p["builder_key"]].get("ungraded_self_study"))
    matrix=domain.build_source(seed=0,domain_operation=pin["operation"],constraints={"source_id":pin["id"],"skill_id":pin["skill"]})
    question=domain.adapt_source(matrix,domain_operation=pin["operation"])
    question["source_kind"]="gencode_promoted" # serializer's reviewed provenance marker
    assert runtime.is_verified_question(question)
    parts=question["answer_contract"]["parts"]
    answers={part["key"]:part["answer"] for part in parts if part.get("scored",True)}
    assert runtime.grade(question,{key:"999999999" for key in answers})["correct"] is False
    assert runtime.grade(question,answers)["correct"] is True
    for field in ("source_anchor_id","skill_id","problem_type_id","component_id"):
        corrupted=copy.deepcopy(question);corrupted[field]="forged"
        assert runtime.grade(corrupted,answers) is None
    corrupted=copy.deepcopy(question);corrupted["answer_contract"]["source_checker"]="forged"
    assert runtime.grade(corrupted,answers) is None
    # An unapproved/unavailable formal registry must fail closed.
    monkeypatch.setattr(runtime,"released",lambda:False)
    assert runtime.grade(question,answers) is None
