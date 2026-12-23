
import hashlib
import json
import sqlite3
import time
from types import SimpleNamespace

import fitz
import pytest
from flask import Flask

from core import junior_kangxuan_fresh_review as review
from core import junior_kangxuan_web_review as web


@pytest.fixture
def scenario(tmp_path, monkeypatch):
    app = Flask(__name__, root_path=str(tmp_path))
    app.secret_key = "isolated-fixture-not-a-real-secret"
    app.config.update(MATHPROJECT_ENV="production", JUNIOR_FRESH_HUMAN_REVIEW_ENABLED=True)
    db = tmp_path / "instance" / "kumon_math.db"
    db.parent.mkdir()
    actor=SimpleNamespace(id=1001,is_admin=True)
    scope=["junior_high","synthetic","1","1-1 Synthetic"]
    with sqlite3.connect(db) as cn:
        cn.execute("create table textbook_examples(skill_id,source_curriculum,source_volume,source_chapter,source_section)")
        cn.execute("create table skill_curriculum(skill_id,curriculum,volume,grade,chapter,section,paragraph)")
        cn.execute("insert into skill_curriculum values (?,?,?,?,?,?,?)",("jh_synthetic",*scope[:2],7,*scope[2:],"Test Skill"))
    source_dir=tmp_path/"textbook_import"
    source_dir.mkdir()
    docx=source_dir/"1-1.docx"
    docx.write_bytes(b"synthetic document placeholder")
    pdf=source_dir/"1-1.pdf"
    with fitz.open() as f:
        page=f.new_page()
        page.draw_line((30,30),(90,90))
        f.save(pdf)
    with fitz.open(pdf) as f:
        figure=f[0].get_pixmap(matrix=fitz.Matrix(3,3),clip=fitz.Rect(20,20,100,100),alpha=False).tobytes("png")
    sha=lambda value:hashlib.sha256(value).hexdigest()
    dsha,psha=sha(docx.read_bytes()),sha(pdf.read_bytes())
    preview=dict(volume="synthetic",grade=7,section_code="1-1", parents=[],native_math_and_shape_inventory={"exact_scope_parents":37})
    proposal=dict(schema_version=1,authorization="unreviewed_production_evidence",scope=scope,source_review={})
    for i in range(1,38):
        kind="pretest" if i<4 else "section_assessment" if i>30 else "in_class_practice"
        pos=i-30 if i>30 else None
        anchor=f"test-anchor-{i}"
        figs=[] if i!=4 else [{"pdf_page":1,"crop_bbox":[20,20,100,100]}]
        preview["parents"].append(dict(ordinal=i,label=str(i),kind=kind,student_stem="Synthetic 4 + 5",pdf_pages=[1],
          notes=dict(question_anchor={"anchor_id":anchor},source_evidence={"docx_sha256":dsha,"pdf_sha256":psha}),
          private_word_scope_review={"body_range":[i,i+1]},chapter_assessment_order=pos,vector_figure_candidates=figs))
        proposal["source_review"][str(i)]=dict(source_anchor_id=anchor,source_pdf_sha256=psha,source_docx_sha256=dsha,
          source_kind=kind,pdf_pages=[1],word_body_scope=[i,i+1],manual_math_review="not_reviewed",review_status="unreviewed",
          chapter_position=pos,grading_proposal="objective",answer_fields=[dict(field_id="a",answer_type="number",expected=9)],
          expected_answers=[9],reviewed_figures=[] if not figs else [dict(pdf_page=1,bbox=[20,20,100,100],review_status="unreviewed",sha256=sha(figure))],
          actual_existing_skill_id=None if i<4 else "jh_synthetic",stage_proposal="prerequisite_diagnostic" if i<4 else "assessment" if pos else "basic")
    state={"junior_review_owner":"1001","status":"success","result":{"pairs":[{"junior_preview":preview,"docx_path":str(docx),"pdf_path":str(pdf)}]}}
    monkeypatch.setattr(web,"get_v3_import_task",lambda task_id:state if task_id=="fixture" else None)
    dest=web.candidate_path(tmp_path,dsha,psha)
    evidence=tmp_path/"instance"/"junior_review_evidence"/dest.name
    evidence.parent.mkdir()
    evidence.write_text(json.dumps(proposal),encoding="utf8")
    return SimpleNamespace(app=app,db=db,actor=actor,preview=preview,proposal=proposal,
      evidence=evidence,dest=dest,dsha=dsha,psha=psha,root=tmp_path,sha=sha,scope=scope)


def page(s):
    return review.draft_page(s.app,s.db,s.actor,"fixture")


def submit(s, token, anchors, confirmed=True):
    return review.record_human_review(s.app,s.db,s.actor,"fixture",token,anchors,confirmed)


def test_review_checks_every_parent_and_never_changes_topic_db(scenario):
    s=scenario
    before=s.db.read_bytes()
    p=page(s)
    assert (len(p["rows"]),p["formal_count"],p["diagnostic_count"]) == (37,34,3)
    assert p["rows"][3]["figures"][0].startswith("data:image/png;base64,")
    anchors=[r["anchor"] for r in p["rows"]]
    with pytest.raises(ValueError,match="each_parent_required"):
        submit(s,p["token"],anchors[:-1])
    with pytest.raises(ValueError,match="each_parent_required"):
        submit(s,p["token"],anchors[1:]+anchors[1:2])
    with pytest.raises(ValueError,match="each_parent_required"):
        submit(s,p["token"],anchors,False)
    assert not s.dest.exists()
    result=submit(s,p["token"],anchors)
    assert s.db.read_bytes()==before
    assert result["artifact_sha256"]==s.sha(s.dest.read_bytes())
    review.verify_formal_receipt(s.app,s.root,s.dest,result["artifact_sha256"],"1001",s.scope,s.dsha,s.psha,s.preview)
    with pytest.raises(ValueError,match="receipt_mismatch"):
        review.verify_formal_receipt(s.app,s.root/"kangxuan-prod-clone-x",s.dest,result["artifact_sha256"],"1001",s.scope,s.dsha,s.psha,s.preview)
    with pytest.raises(ValueError,match="already_completed"):
        submit(s,p["token"],anchors)


def test_nonadmin_token_expiry_tampering_and_unapproved_digest(scenario,monkeypatch):
    s=scenario
    with pytest.raises(PermissionError,match="admin_required"):
        review.draft_page(s.app,s.db,SimpleNamespace(id=1001,is_admin=False),"fixture")
    p=page(s)
    anchors=[r["anchor"] for r in p["rows"]]
    with pytest.raises(ValueError,match="invalid_token"):
        submit(s,"garbage",anchors)
    now=time.time
    baseline=now()
    monkeypatch.setattr(time,"time",lambda:baseline-7200)
    expired=page(s)["token"]
    monkeypatch.setattr(time,"time",now)
    with pytest.raises(ValueError,match="expired"):
        submit(s,expired,anchors)
    s.evidence.write_text(json.dumps(s.proposal,indent=2),encoding="utf8")
    with pytest.raises(ValueError,match="context_changed"):
        submit(s,p["token"],anchors)
    assert not s.dest.exists()
    with pytest.raises(ValueError,match="receipt_required"):
        review.verify_formal_receipt(s.app,s.root,s.dest,"a"*64,"1001",s.scope,s.dsha,s.psha,s.preview)


@pytest.mark.parametrize("issue,expected",[
    ("scope","scope_mismatch"),("source_sha","source_pin_mismatch"),("crop_sha","crop_changed"),
    ("approval","parent_review_missing"),("receipt","unknown_evidence_fields"),("scratch","explicit_scratch_review_required")
])
def test_rejects_mixed_or_stale_evidence(scenario,issue,expected):
    s=scenario
    p=s.proposal
    if issue=="scope":p["scope"][-1]="wrong"
    if issue=="source_sha":p["source_review"]["4"]["source_pdf_sha256"]="0"*64
    if issue=="crop_sha":p["source_review"]["4"]["reviewed_figures"][0]["sha256"]="0"*64
    if issue=="approval":p["source_review"]["4"]["review_status"]="scratch_verified"
    if issue=="receipt":p["receipt"]={"target":"production_clone"}
    if issue=="scratch":p["authorization"]="scratch_test_only"
    s.evidence.write_text(json.dumps(p),encoding="utf8")
    with pytest.raises(ValueError,match=expected):
        page(s)
    assert not s.dest.exists()
