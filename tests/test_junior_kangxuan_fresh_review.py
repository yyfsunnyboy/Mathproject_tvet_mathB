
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


def test_real_receipt_bound_final_replacement_only(scenario,monkeypatch):
    from datetime import datetime,timedelta,timezone
    s=scenario
    p=page(s); anchors=[r['anchor'] for r in p['rows']]
    result=submit(s,p['token'],anchors)
    signed=s.dest.with_suffix('.review'); original=signed.read_bytes()
    claims=review._signer(s.app,'receipt').loads(original.decode('ascii'))
    policy=s.root/'instance'/'junior_review_policy.json'
    policy.write_text(json.dumps(dict(schema_version=1,target_mode='production',project_root=str(s.root),database_path=str(s.db),admin_actor_id='1001',approval_ref='fixture-only-not-a-live-policy',scope=s.scope,expires_at_utc=(datetime.now(timezone.utc)+timedelta(hours=1)).isoformat(),artifact_sha256=result['artifact_sha256'])),encoding='utf8')
    s.app.config.update(JUNIOR_REVIEWED_PRODUCTION_WRITE_ENABLED=True,JUNIOR_FRESH_HUMAN_REVIEW_ENABLED=False,JUNIOR_REVIEWED_POLICY_PATH=str(policy))
    calls=[]; monkeypatch.setattr(web,'reviewed_replace_production',lambda **kw:calls.append(kw) or {'ok':True})
    def final():return web.review_page_data(s.app,s.db,s.actor,'fixture')
    signed.unlink()
    with pytest.raises(ValueError,match='receipt_required'):final()
    signed.write_bytes(original)
    for key,value,error in [('actor_id','999','receipt_mismatch'),('preview_sha256','0'*64,'receipt_mismatch'),('answers',claims['answers'][:-1],'receipt_incomplete')]:
        forged={**claims,key:value};signed.write_text(review._signer(s.app,'receipt').dumps(forged),encoding='ascii')
        with pytest.raises(ValueError,match=error):final()
    now=time.time(); real=time.time
    monkeypatch.setattr(time,'time',lambda:now-90000)
    signed.write_text(review._signer(s.app,'receipt').dumps(claims),encoding='ascii')
    monkeypatch.setattr(time,'time',real)
    with pytest.raises(ValueError,match='receipt_invalid'):final()
    signed.write_bytes(original)
    final_page=final()
    assert final_page['actual_source_review']['sha256']==s.sha(original)
    assert len(final_page['rows'])==37
    token=final_page['token']
    before=s.db.read_bytes()
    with pytest.raises(ValueError,match='actual_replacement_confirmation_required'):
        web.approve_review(s.app,s.db,s.actor,'fixture',token,[],False)
    with pytest.raises(ValueError,match='actual_replacement_confirmation_required'):
        web.approve_review(s.app,s.db,s.actor,'fixture',token,anchors,True)
    with pytest.raises(PermissionError):
        web.approve_review(s.app,s.db,SimpleNamespace(id=999,is_admin=True),'fixture',token,[],True)
    reworked={**claims,'evidence_sha256':'9'*64}
    signed.write_text(review._signer(s.app,'receipt').dumps(reworked),encoding='ascii')
    with pytest.raises(ValueError,match='context_changed'):
        web.approve_review(s.app,s.db,s.actor,'fixture',token,[],True)
    signed.write_bytes(original)
    assert not calls
    assert web.approve_review(s.app,s.db,s.actor,'fixture',token,[],True)['ok']
    assert len(calls)==1 and s.db.read_bytes()==before
    with pytest.raises(ValueError,match='already_consumed'):
        web.approve_review(s.app,s.db,s.actor,'fixture',token,[],True)


def test_batch_requires_all_real_receipts_exact_scope_and_one_explicit_confirmation(scenario,monkeypatch):
    from copy import deepcopy
    from datetime import datetime,timedelta,timezone
    s=scenario
    # Real writer on an isolated synthetic SQLite DB: a protected other-volume
    # row and student progress prove the per-section protections still apply.
    from core import junior_kangxuan_reviewed_import as writer
    volume="\u6578\u5b781\u4e0a"
    s.scope[1]=volume;s.preview["volume"]=volume;s.proposal["scope"]=s.scope
    for parent in s.preview["parents"]:parent["source_type"]="in_class_practice"
    s.evidence.write_text(json.dumps(s.proposal),encoding="utf8")
    with sqlite3.connect(s.db) as cn:
        cn.execute("UPDATE skill_curriculum SET volume=?",(volume,))
        cn.execute("DROP TABLE textbook_examples")
        cn.execute("CREATE TABLE textbook_examples(id INTEGER PRIMARY KEY AUTOINCREMENT,skill_id TEXT,source_curriculum TEXT,source_volume TEXT,source_chapter TEXT,source_section TEXT,source_description TEXT,source_paragraph TEXT,problem_text TEXT,problem_type TEXT,correct_answer TEXT,detailed_solution TEXT,notes TEXT,difficulty_level INTEGER,difficulty_h REAL)")
        cn.execute("CREATE TABLE progress(user_id INTEGER,skill_id TEXT)")
        cn.execute("INSERT INTO textbook_examples(skill_id,source_curriculum,source_volume,source_chapter,source_section,problem_text) VALUES ('vh_protected','vocational','B1','1','1-1','untouched')")
        cn.execute("INSERT INTO progress VALUES (99,'vh_protected')")
    first=page(s); first_result=submit(s,first["token"],[r["anchor"] for r in first["rows"]])
    one=web.get_v3_import_task("fixture")
    two=deepcopy(one)
    pair=two["result"]["pairs"][0]
    pdf=__import__("pathlib").Path(pair["pdf_path"])
    docx=__import__("pathlib").Path(pair["docx_path"]).with_name("1-2.docx")
    docx.write_bytes(b"second synthetic docx")
    dsha=s.sha(docx.read_bytes());pair["docx_path"]=str(docx)
    preview=pair["junior_preview"];preview["section_code"]="1-2"
    proposal=deepcopy(s.proposal);scope2=[*s.scope[:3],"1-2 Synthetic"]
    proposal["scope"]=scope2
    for parent in preview["parents"]:
        parent["notes"]["source_evidence"]["docx_sha256"]=dsha
        item=proposal["source_review"][str(parent["ordinal"])]
        item["source_docx_sha256"]=dsha
        if item["actual_existing_skill_id"]:item["actual_existing_skill_id"]="jh_synthetic_2"
    with sqlite3.connect(s.db) as cn:
        cn.execute("insert into skill_curriculum values (?,?,?,?,?,?,?)",("jh_synthetic_2",*scope2[:2],7,*scope2[2:],"Test Skill 2"))
    dest2=web.candidate_path(s.root,dsha,s.psha)
    evidence2=s.evidence.with_name(dest2.name);evidence2.write_text(json.dumps(proposal),encoding="utf8")
    monkeypatch.setattr(web,"get_v3_import_task",lambda tid:{"fixture":one,"fixture2":two}.get(tid))
    second=review.draft_page(s.app,s.db,s.actor,"fixture2")
    second_result=review.record_human_review(s.app,s.db,s.actor,"fixture2",second["token"],[x["anchor"] for x in second["rows"]],True)
    policy=s.root/'instance'/'junior_review_policy.json'
    policy.write_text(json.dumps(dict(schema_version=2,target_mode='production',project_root=str(s.root),database_path=str(s.db),admin_actor_id='1001',approval_ref='fixture-only',sections=[dict(scope=s.scope,artifact_sha256=first_result['artifact_sha256']),dict(scope=scope2,artifact_sha256=second_result['artifact_sha256'])],expires_at_utc=(datetime.now(timezone.utc)+timedelta(hours=1)).isoformat())),encoding='utf8')
    s.app.config.update(JUNIOR_REVIEWED_PRODUCTION_WRITE_ENABLED=True,JUNIOR_FRESH_HUMAN_REVIEW_ENABLED=False,JUNIOR_REVIEWED_POLICY_PATH=str(policy))
    calls=[]
    monkeypatch.setattr(writer,"inspect_pair",lambda docx,*a,**kw:preview if docx.name=="1-2.docx" else s.preview)
    def invoke_writer(**kw):
        calls.append(kw);return writer.reviewed_replace_production(**kw)
    monkeypatch.setattr(web,'reviewed_replace_production',invoke_writer)
    task_ids=["fixture","fixture2"]
    def batch():return web.batch_review_page(s.app,s.db,s.actor,task_ids)
    assert len(batch()["sections"])==2
    with pytest.raises(ValueError,match="tasks_mismatch"):web.batch_review_page(s.app,s.db,s.actor,["fixture"])
    with pytest.raises(ValueError,match="policy_actor_mismatch"):web.batch_review_page(s.app,s.db,SimpleNamespace(id=1002,is_admin=True),task_ids)
    token=batch()["token"]
    before=s.db.read_bytes()
    with pytest.raises(ValueError,match="confirmation_required"):web.approve_batch_review(s.app,s.db,s.actor,task_ids,token,False)
    with pytest.raises(ValueError,match="context_changed"):web.approve_batch_review(s.app,s.db,s.actor,list(reversed(task_ids)),token,True)
    second_receipt=dest2.with_suffix('.review');original=second_receipt.read_bytes();second_receipt.unlink()
    with pytest.raises(ValueError,match="receipt_required"):web.approve_batch_review(s.app,s.db,s.actor,task_ids,token,True)
    assert not calls and s.db.read_bytes()==before
    second_receipt.write_bytes(original)
    result=web.approve_batch_review(s.app,s.db,s.actor,task_ids,token,True)
    assert result['status']=='complete' and len(calls)==2
    assert [x['artifact_sha256'] for x in calls]==[first_result['artifact_sha256'],second_result['artifact_sha256']]
    assert all(r["result"]["source_rows"]==34 and r["result"]["fk_check"]==0 for r in result["completed"])
    with sqlite3.connect(s.db) as cn:
        assert cn.execute("SELECT COUNT(*) FROM textbook_examples WHERE source_curriculum='junior_high'").fetchone()[0]==68
        assert cn.execute("SELECT problem_text FROM textbook_examples WHERE skill_id='vh_protected'").fetchone()==('untouched',)
        assert cn.execute("SELECT * FROM progress").fetchall()==[(99,'vh_protected')]
    assert len(list((s.root/'instance'/'junior_review_receipts').glob('*.json')))==2
    with pytest.raises(ValueError,match="already_consumed"):
        batch()


def test_ai_source_evidence_no_human_parent_signature_real_synthetic_writer(scenario,monkeypatch):
    from copy import deepcopy
    from datetime import datetime,timezone,timedelta
    from core import junior_kangxuan_reviewed_import as writer
    s=scenario;volume="\u6578\u5b781\u4e0a"
    s.scope[1]=volume;s.preview["volume"]=volume;s.proposal["scope"]=s.scope
    for parent in s.preview["parents"]:parent["source_type"]="in_class_practice"
    with sqlite3.connect(s.db) as cn:
        cn.execute("UPDATE skill_curriculum SET volume=?",(volume,))
        cn.execute("DROP TABLE textbook_examples")
        cn.execute("CREATE TABLE textbook_examples(id INTEGER PRIMARY KEY AUTOINCREMENT,skill_id TEXT,source_curriculum TEXT,source_volume TEXT,source_chapter TEXT,source_section TEXT,source_description TEXT,source_paragraph TEXT,problem_text TEXT,problem_type TEXT,correct_answer TEXT,detailed_solution TEXT,notes TEXT,difficulty_level INTEGER,difficulty_h REAL)")
        cn.execute("CREATE TABLE progress(user_id INTEGER,skill_id TEXT)")
        cn.execute("INSERT INTO textbook_examples(skill_id,source_curriculum,source_volume,source_chapter,source_section,problem_text) VALUES ('vh_protected','vocational','B1','1','1-1','untouched')")
        cn.execute("INSERT INTO progress VALUES (99,'vh_protected')")
    artifact=deepcopy(s.proposal);artifact["authorization"]="ai_reviewed_production_candidate"
    for item in artifact["source_review"].values():
        item["review_status"]="ai_reviewed_candidate"
        assert item["manual_math_review"]=="not_reviewed"
        for f in item["reviewed_figures"]:f["review_status"]="ai_reviewed_candidate"
    raw=json.dumps(artifact,ensure_ascii=False).encode();candidate_sha=s.sha(raw);s.dest.parent.mkdir();s.dest.write_bytes(raw)
    assert not s.dest.with_suffix('.review').exists()
    now=datetime.now(timezone.utc).isoformat()
    manifest_body=dict(scope=s.scope,artifact_sha256=candidate_sha,preview_sha256=writer.preview_fingerprint(s.preview),docx_sha256=s.dsha,pdf_sha256=s.psha)
    anchors=[p["notes"]["question_anchor"]["anchor_id"] for p in s.preview["parents"]]
    evidence=s.root/'instance'/'junior_ai_source_evidence';evidence.mkdir();original=s.root/'instance'/'junior_ai_source_reports';original.mkdir()
    def save(directory,body,suffix):
        raw=body if isinstance(body,bytes) else json.dumps(body,ensure_ascii=False).encode();pin=s.sha(raw);(directory/(pin+suffix)).write_bytes(raw);return pin
    gpt_raw=save(original,b"synthetic GPT fixture report only",'.txt');qa_raw=save(original,b"synthetic Antigravity fixture report only",'.txt')
    def report(role,run,raw,checked,coverage):return dict(schema="junior_ai_source_report.v1",**manifest_body,reviewer=role,run_id=run,original_report_sha256=raw,reviewed_at_utc=now,result="PASS",unresolved_blockers=[],source_anchors_reviewed=checked,coverage=coverage)
    gpt=save(evidence,report("GPT","fixture-gpt",gpt_raw,anchors,["stem","answer","figure","skill","stage"]),'.json')
    qa=save(evidence,report("Antigravity","fixture-qa",qa_raw,anchors[:3],["source_reconciliation","math_spotcheck","figure_and_layout","independent_qa"]),'.json')
    proof=save(evidence,dict(schema="junior_ai_source_evidence.v1",**manifest_body,reports=[gpt,qa],prepared_at_utc=now),'.json')
    policy=s.root/'instance'/'junior_review_policy.json'
    data=dict(schema_version=3,target_mode='production',project_root=str(s.root),database_path=str(s.db),admin_actor_id='1001',approval_ref='fixture-only',sections=[dict(scope=s.scope,artifact_sha256=candidate_sha,ai_evidence_sha256=proof)],expires_at_utc=(datetime.now(timezone.utc)+timedelta(hours=1)).isoformat())
    policy.write_text(json.dumps(data),encoding='utf8');s.app.config.update(JUNIOR_REVIEWED_PRODUCTION_WRITE_ENABLED=True,JUNIOR_FRESH_HUMAN_REVIEW_ENABLED=False,JUNIOR_REVIEWED_POLICY_PATH=str(policy))
    monkeypatch.setattr(writer,"inspect_pair",lambda *a,**kw:s.preview)
    tasks=["fixture"];before=s.db.read_bytes()
    def batch():return web.batch_review_page(s.app,s.db,s.actor,tasks)
    ready=batch();assert ready["sections"][0]["source_mode"]=="ai_source_evidence";assert ready["sections"][0]["source_reviewers"]==["Antigravity","GPT"]
    assert not s.dest.with_suffix('.review').exists()
    with pytest.raises(ValueError,match="actual_confirmation_required"):web.approve_batch_review(s.app,s.db,s.actor,tasks,ready["token"],False)
    report_path=original/(qa_raw+'.txt');good=report_path.read_bytes();report_path.write_bytes(b"changed")
    with pytest.raises(ValueError,match="evidence_changed"):web.approve_batch_review(s.app,s.db,s.actor,tasks,ready["token"],True)
    assert s.db.read_bytes()==before and not list((s.root/'instance'/'junior_review_receipts').glob('*.json'))
    report_path.write_bytes(good)
    result=web.approve_batch_review(s.app,s.db,s.actor,tasks,ready["token"],True)
    assert result["status"]=="complete",result
    assert result["completed"][0]["result"]["source_rows"]==34
    rec=json.loads((s.root/'instance'/'junior_review_receipts'/(candidate_sha+'.json')).read_text(encoding='utf8'))
    assert rec["approval"]["source_review_provenance"]["mode"]=="ai_source_evidence"
    assert rec["approval"]["reviewer_id"]=="1001" and not s.dest.with_suffix('.review').exists()
    with sqlite3.connect(s.db) as cn:
        assert cn.execute("SELECT problem_text FROM textbook_examples WHERE skill_id='vh_protected'").fetchone()==('untouched',)
        assert cn.execute("SELECT * FROM progress").fetchall()==[(99,'vh_protected')]
        notes=[json.loads(x[0]) for x in cn.execute("SELECT notes FROM textbook_examples WHERE source_curriculum='junior_high'")]
        assert len(notes)==34 and all(n['source_review_provenance']['mode']=='ai_source_evidence' for n in notes)
