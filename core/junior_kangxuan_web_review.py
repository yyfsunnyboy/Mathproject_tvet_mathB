"""Server-owned V3 review page and signed, expiring scratch approval.

No client-uploaded review artifact is trusted. The server's private candidate
registry is filled by an independent review workflow, not exposed as a web
upload. This rehearsal remains disabled outside a disposable scratch service.
"""
from __future__ import annotations
import base64
import hashlib
import json
import sqlite3
import threading
from pathlib import Path
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired

from core.junior_kangxuan_reviewed_import import (
    _scratch_guard,_scope,_preflight,_digest,old_scope_fingerprint,preview_fingerprint,reviewed_replace_scratch,reviewed_replace_production,
)
from core.textbook_importer_v3_pipeline import get_v3_import_task

_LOCK=threading.RLock()


def actor_id(user):
    ident=getattr(user,"id",None)
    if ident is None and hasattr(user,"get_id"):ident=user.get_id()
    return str(ident) if ident is not None else ""


def candidate_path(root,docx_sha,pdf_sha):
    if not all(isinstance(x,str) and len(x)==64 and all(c in "0123456789abcdef" for c in x) for x in (docx_sha,pdf_sha)):
        raise ValueError("junior_review_invalid_source_hash")
    return Path(root)/"instance"/"junior_review_candidates"/f"{docx_sha}_{pdf_sha}.json"


def _source_context(root,actor,task_id):
    state=get_v3_import_task(task_id)
    if not state or state.get("junior_review_owner")!=actor:raise PermissionError("junior_review_task_owner_required")
    if state.get("junior_review_consumed"):raise ValueError("junior_review_already_consumed")
    result=state.get("result") or {}
    if state.get("status")!="success" or len(result.get("pairs",[]))!=1:
        raise ValueError("junior_review_preview_not_ready")
    pair=result["pairs"][0];preview=pair.get("junior_preview")
    if not preview or not preview.get("parents"):raise ValueError("junior_review_missing_preview")
    docx=Path(pair["docx_path"]).resolve();pdf=Path(pair["pdf_path"]).resolve()
    if not all(x.is_relative_to(root/"textbook_import") and x.is_file() for x in (docx,pdf)):
        raise ValueError("junior_review_untrusted_source_path")
    evidence=preview["parents"][0]["notes"]["source_evidence"]
    dsha=_digest(docx.read_bytes());psha=_digest(pdf.read_bytes())
    if dsha!=evidence["docx_sha256"] or psha!=evidence["pdf_sha256"]:
        raise ValueError("junior_review_source_changed")
    return state,preview,docx,pdf,dsha,psha


def _read_context(app,database_path,user,task_id):
    if not getattr(user,"is_admin",False):raise PermissionError("junior_review_admin_required")
    actor=actor_id(user)
    if not actor:raise PermissionError("junior_review_actor_required")
    scratch=app.config.get("JUNIOR_REVIEWED_REPLACE_SCRATCH_ROOT")
    from core.junior_kangxuan_target import production_guard,production_settings
    if scratch:
        if app.config.get("JUNIOR_REVIEWED_PRODUCTION_WRITE_ENABLED") is True:raise ValueError("junior_review_ambiguous_target")
        root,dbpath=_scratch_guard(app.root_path,database_path,scratch)
        target={"target_mode":"scratch","policy_sha256":None}
    else:root,dbpath,target=production_guard(app.root_path,database_path,**production_settings(app),actor=actor)
    state,preview,docx,pdf,dsha,psha=_source_context(root,actor,task_id)
    path=candidate_path(root,dsha,psha)
    if not path.is_file() or not path.resolve().is_relative_to(root/"instance"/"junior_review_candidates"):
        raise ValueError("junior_review_server_candidate_pending")
    raw=path.read_bytes();digest=_digest(raw);artifact=json.loads(raw)
    actual_receipt=None
    with sqlite3.connect(dbpath) as con:
        scope,skills=_scope(con,preview["volume"],preview["grade"],preview["section_code"])
        if artifact.get("scope")!=list(scope):raise ValueError("junior_review_scope_mismatch")
        if target["target_mode"]!="scratch":
            _,_,selected=production_guard(root,dbpath,**production_settings(app),actor=actor,scope=scope,artifact_sha256=digest,expected_digest=target["policy_sha256"])
        source_mode=target["target_mode"]
        if target["target_mode"]=="production":
            if selected["policy"].get("schema_version")==3:
                from core.junior_ai_source_review import verify_ai_source_evidence
                actual_receipt=verify_ai_source_evidence(root,artifact,digest,scope,preview,preview_fingerprint(preview),dsha,psha,selected["policy"])
                source_mode="production_ai_source"
            else:
                from core.junior_kangxuan_fresh_review import verify_formal_receipt
                actual_receipt=verify_formal_receipt(app,root,path,digest,actor,scope,dsha,psha,preview,max_age=86400)
            if (root/"instance"/"junior_review_receipts"/(digest+".json")).exists():
                raise ValueError("junior_review_already_replaced")
        formal,diagnostics=_preflight(preview,artifact,scope,skills,source_mode)
        old=old_scope_fingerprint(con,scope,skills)
        old_count=con.execute("SELECT COUNT(*) FROM textbook_examples WHERE source_curriculum=? AND source_volume=? AND source_chapter=? AND source_section=?",scope).fetchone()[0]
    claims={"task_id":task_id,"actor_id":actor,"scope":list(scope),"docx_sha256":dsha,"pdf_sha256":psha,"artifact_sha256":digest,"old_scope_sha256":old,"preview_sha256":preview_fingerprint(preview),"target_mode":target["target_mode"],"policy_sha256":target["policy_sha256"]}
    if actual_receipt is not None:claims["actual_source_review"]=actual_receipt
    return root,dbpath,state,preview,artifact,raw,claims,formal,diagnostics,skills,old_count,docx,pdf


def _serializer(app):
    if not app.secret_key:raise ValueError("junior_review_secret_required")
    return URLSafeTimedSerializer(app.secret_key,salt="junior-kangxuan-v3-review-v1")


def review_page_data(app,database_path,user,task_id):
    ctx=_read_context(app,database_path,user,task_id)
    _,_,_,preview,_,_,claims,formal,diagnostics,skills,old_count,_,pdf=ctx
    return render_review_data(app,preview,claims,formal,diagnostics,skills,old_count,pdf,_serializer(app))


def render_review_data(app,preview,claims,formal,diagnostics,skills,old_count,pdf,signer):
    import fitz
    from core.junior_kangxuan_reviewed_import import _reviewed_crop_scale
    scale = _reviewed_crop_scale(claims["scope"])
    rows=[]
    with fitz.open(pdf) as doc:
        for p,i in sorted(formal+diagnostics,key=lambda pair:pair[0]["ordinal"]):
            images=[]
            for f in i["reviewed_figures"]:
                pix=doc[int(f["pdf_page"])-1].get_pixmap(matrix=fitz.Matrix(scale,scale),clip=fitz.Rect(f["bbox"]),alpha=False)
                data=pix.tobytes("png")
                if _digest(data)!=f["sha256"]:raise ValueError("junior_review_crop_changed")
                images.append("data:image/png;base64,"+base64.b64encode(data).decode("ascii"))
            rows.append({"ordinal":p["ordinal"],"label":p["label"],"kind":p["kind"],"stem":p["student_stem"],
                         "anchor":p["notes"]["question_anchor"]["anchor_id"],"skill":skills.get(i.get("actual_existing_skill_id"),"Prerequisite diagnostic"),
                         "skill_id":i.get("actual_existing_skill_id"),"stage":i["stage_proposal"],"fields":i["answer_fields"],"reference":i.get("reference_answer"),
                         "figures":images,"grading":i["grading_proposal"],"pages":p["pdf_pages"],
                         "evidence":i.get("verification_evidence"),"chapter_position":p.get("chapter_assessment_order")})
    return {"rows":rows,"scope":claims["scope"],"skills":skills,"old_count":old_count,"formal_count":len(formal),"diagnostic_count":len(diagnostics),
            "target_mode":claims.get("target_mode","scratch"),"actual_source_review":claims.get("actual_source_review"),"token":signer.dumps(claims),"expires_seconds":int(app.config.get("JUNIOR_REVIEW_TOKEN_MAX_AGE",600))}


def approve_review(app,database_path,user,task_id,token,checked,replace_confirmed):
    # Lock covers token consumption and scope fingerprint. Writer verifies
    # fingerprint a second time under BEGIN IMMEDIATE to close TOCTOU.
    with _LOCK:
        try:claims=_serializer(app).loads(token,max_age=int(app.config.get("JUNIOR_REVIEW_TOKEN_MAX_AGE",600)))
        except SignatureExpired:raise ValueError("junior_review_token_expired")
        except BadSignature:raise ValueError("junior_review_token_invalid")
        if not isinstance(claims,dict) or claims.get("task_id")!=task_id or claims.get("actor_id")!=actor_id(user):
            raise PermissionError("junior_review_token_actor_or_task_mismatch")
        ctx=_read_context(app,database_path,user,task_id)
        root,dbpath,state,preview,artifact,raw,recomputed,formal,diagnostics,_,_,docx,pdf=ctx
        if claims!=recomputed:raise ValueError("junior_review_context_changed")
        wanted=[p["notes"]["question_anchor"]["anchor_id"] for p,_ in formal+diagnostics]
        target=claims.get("target_mode","scratch")
        if target=="production":
            # _read_context independently reverified the genuine, complete per-parent
            # human review and bound its bytes to this fresh replacement token.
            # The separate user decision is only the actual replacement, never an
            # agent-supplied list of synthetic selected parents.
            if not claims.get("actual_source_review") or not replace_confirmed or checked:
                raise ValueError("junior_review_actual_replacement_confirmation_required")
        elif not replace_confirmed or len(checked)!=len(wanted) or set(checked)!=set(wanted):
            raise ValueError("junior_review_all_parents_confirmation_required")
        approval={"mode":"signed_scratch_review" if target=="scratch" else "signed_production_review","reviewer_id":claims["actor_id"],"task_id":task_id,
                  "signed_token_sha256":_digest(token.encode()),"old_scope_sha256":claims["old_scope_sha256"],"preview_sha256":claims["preview_sha256"],"policy_sha256":claims.get("policy_sha256")}
        args=dict(project_root=root,database_path=dbpath,docx=docx,pdf=pdf,volume=preview["volume"],grade=preview["grade"],artifact_bytes=raw,
                  artifact_sha256=claims["artifact_sha256"],approval_context=approval)
        if target=="scratch":result=reviewed_replace_scratch(configured_root=root,**args)
        else:
            from core.junior_kangxuan_target import production_settings
            result=reviewed_replace_production(settings=production_settings(app),signed_token=token,secret_key=app.secret_key,
                token_max_age=int(app.config.get("JUNIOR_REVIEW_TOKEN_MAX_AGE",600)),**args)
        state["junior_review_consumed"]=True
        state["junior_review_result"]=result
        return result


def _batch_context(app,database_path,user,task_ids):
    from core.junior_kangxuan_target import production_guard,production_settings
    if not getattr(user,"is_admin",False):raise PermissionError("junior_review_admin_required")
    _,_,target=production_guard(app.root_path,database_path,**production_settings(app),actor=actor_id(user))
    policy=target["policy"]
    if policy.get("schema_version") not in (2,3):raise ValueError("junior_batch_policy_required")
    if not isinstance(task_ids,list) or len(task_ids)!=len(policy["sections"]) or len(set(task_ids))!=len(task_ids):raise ValueError("junior_batch_tasks_mismatch")
    contexts=[_read_context(app,database_path,user,tid) for tid in task_ids]
    claims=[c[6] for c in contexts]
    scopes=[tuple(c["scope"]) for c in claims]
    if len(set(scopes))!=len(scopes) or set(scopes)!={tuple(e["scope"]) for e in policy["sections"]}:raise ValueError("junior_batch_scopes_mismatch")
    if any(c.get("target_mode")!="production" or not c.get("actual_source_review") or c.get("policy_sha256")!=target["policy_sha256"] for c in claims):raise ValueError("junior_batch_review_missing")
    return contexts,claims


def batch_review_page(app,database_path,user,task_ids):
    contexts,claims=_batch_context(app,database_path,user,task_ids)
    signer=_serializer(app)
    for c in contexts:
        render_review_data(app,c[3],c[6],c[7],c[8],c[9],c[10],c[12],signer)
    sections=[dict(scope=c[6]["scope"],new_count=len(c[7]),diagnostics=len(c[8]),old_count=c[10],reviewed_at=c[6]["actual_source_review"]["reviewed_at_utc"],source_mode=c[6]["actual_source_review"].get("mode","human_source_review"),source_reviewers=c[6]["actual_source_review"].get("reviewers",[])) for c in contexts]
    token=signer.dumps({"purpose":"junior_batch_replacement","actor_id":actor_id(user),"tasks":task_ids,"claims":claims,"section_tokens":[signer.dumps(c) for c in claims]})
    return dict(sections=sections,token=token,expires_seconds=int(app.config.get("JUNIOR_REVIEW_TOKEN_MAX_AGE",600)))


def approve_batch_review(app,database_path,user,task_ids,token,replace_confirmed):
    if not replace_confirmed:raise ValueError("junior_batch_actual_confirmation_required")
    with _LOCK:
        try:submitted=_serializer(app).loads(token,max_age=int(app.config.get("JUNIOR_REVIEW_TOKEN_MAX_AGE",600)))
        except BadSignature:raise ValueError("junior_batch_token_invalid")
        _,claims=_batch_context(app,database_path,user,task_ids)
        if submitted.get("purpose")!="junior_batch_replacement" or submitted.get("actor_id")!=actor_id(user) or submitted.get("tasks")!=task_ids or submitted.get("claims")!=claims:raise ValueError("junior_batch_context_changed")
        tokens=submitted.get("section_tokens")
        if not isinstance(tokens,list) or len(tokens)!=len(task_ids):raise ValueError("junior_batch_token_invalid")
        # Validate every exact child token before the first transaction. Existing
        # per-section writer still checks the same policy, source receipt, old
        # fingerprint, scope lock, backup and transaction for each member.
        if any(_serializer(app).loads(t,max_age=int(app.config.get("JUNIOR_REVIEW_TOKEN_MAX_AGE",600)))!=c for t,c in zip(tokens,claims)):raise ValueError("junior_batch_token_invalid")
        results=[]
        for tid,t,c in zip(task_ids,tokens,claims):
            try:result=approve_review(app,database_path,user,tid,t,[],True)
            except (ValueError,PermissionError,OSError,sqlite3.Error) as exc:return dict(status="partial",completed=results,failed_scope=c["scope"],error=str(exc))
            results.append(dict(scope=c["scope"],result=result))
        return dict(status="complete",completed=results)
