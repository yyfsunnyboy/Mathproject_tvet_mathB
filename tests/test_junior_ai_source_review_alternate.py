"""A version-bound authorized alternate reviewer must not weaken other scopes."""
import hashlib
import json
from datetime import datetime, timezone
import pytest
from core.junior_ai_source_review import verify_ai_source_evidence

SCOPE=["junior_high","\u6578\u5b783\u4e0b","3 \u751f\u6d3b\u4e2d\u7684\u7acb\u9ad4\u5716\u5f62","3-1 \u7a7a\u9593\u4e2d\u7684\u7dda\u3001\u5e73\u9762\u8207\u5f62\u9ad4"]
SHA="c9d779cfaa67095b0758c2f4c7ac1fc9a789ebd09b8c272b5a9c2d526f3729eb"
ANCHORS=["fixture-a","fixture-b"]
GPT_COVER=["stem","answer","figure","skill","stage"]
QA_COVER=["source_reconciliation","math_spotcheck","figure_and_layout","independent_qa"]

def verify(root,*,scope=None,digest=SHA,role="Claude Code Sonnet",auth="fixture approval",checked=None,run="independent-run",result="PASS",declared=True,prior=True,prior_run="prior-independent-run"):
    scope=list(SCOPE if scope is None else scope)
    checked=list(ANCHORS if checked is None else checked)
    evidence=root/"instance"/"junior_ai_source_evidence"
    reports=root/"instance"/"junior_ai_source_reports"
    evidence.mkdir(parents=True);reports.mkdir()
    def save(directory,body,extension):
        raw=body if isinstance(body,bytes) else json.dumps(body,ensure_ascii=False).encode()
        pin=hashlib.sha256(raw).hexdigest()
        (directory/(pin+extension)).write_bytes(raw)
        return pin
    now=datetime.now(timezone.utc).isoformat()
    common=dict(scope=scope,artifact_sha256=digest,preview_sha256="p"*64,docx_sha256="d"*64,pdf_sha256="f"*64)
    pins=[]
    for name,rid,anchors,coverage,disposition in [("GPT","gpt-run",ANCHORS,GPT_COVER,"PASS"),(role,run,checked,QA_COVER,result)]:
        raw=save(reports,("Synthetic unit test fixture "+name).encode(),".txt")
        report=dict(schema="junior_ai_source_report.v1",**common,reviewer=name,run_id=rid,original_report_sha256=raw,reviewed_at_utc=now,result=disposition,unresolved_blockers=[],source_anchors_reviewed=anchors,coverage=coverage)
        if name=="Claude Code Sonnet" and prior:
            report.update(prior_run_id=prior_run,prior_report_sha256=save(reports,b"Synthetic previous independent fixture",".txt"))
        pins.append(save(evidence,report,".json"))
    manifest=dict(schema="junior_ai_source_evidence.v1",**common,reports=pins,prepared_at_utc=now)
    if declared:manifest.update(independent_reviewer=role,alternate_reviewer_authorization_ref=auth)
    pin=save(evidence,manifest,".json")
    policy=dict(schema_version=3,scope=scope,artifact_sha256=digest,ai_evidence_sha256=pin)
    artifact=dict(authorization="ai_reviewed_production_candidate",scope=scope)
    preview=dict(parents=[{"notes":{"question_anchor":{"anchor_id":a}}} for a in ANCHORS])
    return verify_ai_source_evidence(root,artifact,digest,scope,preview,common["preview_sha256"],common["docx_sha256"],common["pdf_sha256"],policy)

def test_scoped_alternate_preserves_true_identity(tmp_path):
    assert verify(tmp_path)["reviewers"]==["Claude Code Sonnet","GPT"]

@pytest.mark.parametrize(("changes","error"),[
    ({"scope":["junior_high","different","3","3-1"]},"alternate_reviewer_not_authorized"),
    ({"digest":"a"*64},"alternate_reviewer_not_authorized"),
    ({"auth":""},"alternate_reviewer_not_authorized"),
    ({"checked":["fixture-a"]},"alternate_qa_coverage_incomplete"),
    ({"run":"gpt-run"},"independent_runs_required"),
    ({"result":"ISSUE"},"review_blocked"),
    ({"declared":False},"reviewer_mismatch"),
    ({"role":"Unverified model"},"alternate_reviewer_not_authorized"),
    ({"prior":False},"alternate_prior_run_required"),
    ({"prior_run":"gpt-run"},"alternate_prior_run_required"),
])
def test_alternate_fail_closed(tmp_path,changes,error):
    with pytest.raises(ValueError,match=error):
        verify(tmp_path,**changes)

def test_prior_antigravity_contract_unchanged(tmp_path):
    assert verify(tmp_path,role="Antigravity",declared=False,checked=["fixture-a"])["reviewers"]==["Antigravity","GPT"]
