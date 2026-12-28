"""Operator-pinned AI source evidence for chapter-level replacement, not a human receipt."""
from datetime import datetime,timezone
from pathlib import Path
import json,hashlib

def _sha(raw):return hashlib.sha256(raw).hexdigest()
def _require(value,reason):
    if not value:raise ValueError("junior_ai_source_"+reason)
def _read_pin(root,subdir,digest,suffix):
    _require(isinstance(digest,str) and len(digest)==64 and all(c in "0123456789abcdef" for c in digest),"invalid_pin")
    base=Path(root).resolve()/"instance"/subdir;_require(base.resolve()==base,"unsafe_evidence_directory");path=base/(digest+suffix)
    _require(path.is_file() and path.resolve()==path and path.is_relative_to(base),"evidence_missing")
    raw=path.read_bytes();_require(_sha(raw)==digest,"evidence_changed");return raw

def verify_ai_source_evidence(root,artifact,artifact_sha256,scope,preview,preview_sha,docx_sha,pdf_sha,policy):
    """Revalidate private operator-pinned reports. No role-signature claim.

    The actual authenticated admin approves the chapter replacement separately.
    Reports retain original output bytes plus structured coverage metadata;
    neither this function nor the web route can invent/issue reviewer reports.
    """
    _require(policy.get("schema_version")==3 and policy.get("scope")==list(scope) and policy.get("artifact_sha256")==artifact_sha256,"policy_mismatch")
    pin=policy.get("ai_evidence_sha256"); raw=_read_pin(root,"junior_ai_source_evidence",pin,".json"); manifest=json.loads(raw)
    _require(isinstance(manifest,dict),"manifest_invalid")
    expected=dict(schema="junior_ai_source_evidence.v1",scope=list(scope),artifact_sha256=artifact_sha256,preview_sha256=preview_sha,docx_sha256=docx_sha,pdf_sha256=pdf_sha)
    _require(all(manifest.get(k)==v for k,v in expected.items()),"manifest_mismatch")
    anchors={p["notes"]["question_anchor"]["anchor_id"] for p in preview["parents"]}
    _require(artifact.get("authorization")=="ai_reviewed_production_candidate" and artifact.get("scope")==list(scope),"artifact_mode_mismatch")
    reports=manifest.get("reports");_require(isinstance(reports,list) and len(reports)==2,"two_reports_required")
    # One scoped alternative for the owner-authorized Grade 9 lower 3-1 review.
    # It never allows a blanket replacement of the independent QA role.
    independent_reviewer=manifest.get("independent_reviewer","Antigravity")
    if independent_reviewer!="Antigravity":
        _require(independent_reviewer=="Claude Code Sonnet" and
                 tuple(scope)==("junior_high","\u6578\u5b783\u4e0b","3 \u751f\u6d3b\u4e2d\u7684\u7acb\u9ad4\u5716\u5f62","3-1 \u7a7a\u9593\u4e2d\u7684\u7dda\u3001\u5e73\u9762\u8207\u5f62\u9ad4") and
                 artifact_sha256=="c9d779cfaa67095b0758c2f4c7ac1fc9a789ebd09b8c272b5a9c2d526f3729eb" and
                 isinstance(manifest.get("alternate_reviewer_authorization_ref"),str) and
                 bool(manifest["alternate_reviewer_authorization_ref"].strip()),"alternate_reviewer_not_authorized")
    expected_roles={"GPT",independent_reviewer}
    roles=set();runs=set();report_pins=set()
    for report_pin in reports:
        report=json.loads(_read_pin(root,"junior_ai_source_evidence",report_pin,".json"));_require(isinstance(report,dict),"report_invalid");role=report.get("reviewer")
        _require(role in expected_roles and role not in roles,"reviewer_mismatch")
        roles.add(role);run=report.get("run_id");_require(isinstance(run,str) and run and run not in runs,"independent_runs_required");runs.add(run)
        _require(report.get("schema")=="junior_ai_source_report.v1" and all(report.get(k)==v for k,v in expected.items() if k!="schema"),"report_scope_mismatch")
        _require(report.get("result")=="PASS" and report.get("unresolved_blockers")==[],"review_blocked")
        checked=report.get("source_anchors_reviewed");_require(isinstance(checked,list) and all(isinstance(x,str) for x in checked) and len(checked)==len(set(checked)) and set(checked)<=anchors and bool(checked),"coverage_invalid")
        coverage=report.get("coverage")
        if role=="GPT":_require(set(checked)==anchors and isinstance(coverage,list) and {"stem","answer","figure","skill","stage"}<=set(coverage),"gpt_coverage_incomplete")
        else:_require(isinstance(coverage,list) and {"source_reconciliation","math_spotcheck","figure_and_layout","independent_qa"}<=set(coverage),"qa_coverage_incomplete")
        if role=="Claude Code Sonnet":_require(set(checked)==anchors,"alternate_qa_coverage_incomplete")
        original=report.get("original_report_sha256");_require(original not in report_pins,"duplicate_original_report");report_pins.add(original)
        _read_pin(root,"junior_ai_source_reports",original,".txt")
        if role=="Claude Code Sonnet":
            # A narrow repair recheck inherits untouched anchor observations only
            # from its actual earlier independent report, also pinned verbatim.
            prior_run=report.get("prior_run_id")
            _require(isinstance(prior_run,str) and prior_run and prior_run not in runs,"alternate_prior_run_required")
            prior=report.get("prior_report_sha256")
            _require(prior not in report_pins,"duplicate_original_report")
            _read_pin(root,"junior_ai_source_reports",prior,".txt")
            runs.add(prior_run);report_pins.add(prior)
        reviewed=datetime.fromisoformat(str(report.get("reviewed_at_utc","")).replace("Z","+00:00"));_require(reviewed.tzinfo is not None and 0<=(datetime.now(timezone.utc)-reviewed).total_seconds()<=86400*7,"report_expired")
    _require(roles==expected_roles,"two_distinct_reviewers_required")
    return {"mode":"ai_source_evidence","sha256":pin,"reviewers":sorted(roles),"reviewed_at_utc":manifest.get("prepared_at_utc","")}
