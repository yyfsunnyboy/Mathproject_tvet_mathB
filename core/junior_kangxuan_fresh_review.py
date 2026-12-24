
"""Human-only source confirmation before the separate signed replacement stage."""
from copy import deepcopy
from datetime import datetime, timezone
import json
import os
import sqlite3
from pathlib import Path

from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer

from core.junior_kangxuan_reviewed_import import _digest, _json, _preflight, _scope
from core.junior_kangxuan_web_review import (
    _LOCK, _source_context, actor_id, candidate_path, preview_fingerprint, render_review_data,
)

_MAX_AGE = 1800


def _signer(app, purpose):
    if not app.secret_key:
        raise ValueError("junior_fresh_review_secret_required")
    return URLSafeTimedSerializer(app.secret_key, salt="junior-kangxuan-real-review-v1:" + purpose)


def _target(app, database_path, user):
    if not getattr(user, "is_admin", False) or not actor_id(user):
        raise PermissionError("junior_fresh_review_admin_required")
    if (app.config.get("JUNIOR_FRESH_HUMAN_REVIEW_ENABLED") is not True or
        app.config.get("MATHPROJECT_ENV") != "production" or
        app.config.get("JUNIOR_REVIEWED_REPLACE_SCRATCH_ROOT") or
        app.config.get("JUNIOR_REVIEWED_PRODUCTION_WRITE_ENABLED") is True):
        raise ValueError("junior_fresh_review_preview_only_required")
    root = Path(app.root_path).resolve()
    db = Path(database_path).resolve()
    if (root.name.startswith(("kangxuan-prod-clone-", "kangxuan-reviewed-scratch-")) or
        db != root / "instance" / "kumon_math.db" or not db.is_file()):
        raise ValueError("junior_fresh_review_wrong_target")
    return root, db, actor_id(user)


def _context(app, database_path, user, task_id):
    root, db, actor = _target(app, database_path, user)
    _, preview, _, pdf, docx_sha, pdf_sha = _source_context(root, actor, task_id)
    dest = candidate_path(root, docx_sha, pdf_sha)
    incoming = root / "instance" / "junior_review_evidence" / dest.name
    if not incoming.is_file() or incoming.resolve() != incoming:
        raise ValueError("junior_fresh_review_evidence_pending")
    raw = incoming.read_bytes()
    proposal = json.loads(raw)
    if set(proposal) != {"schema_version", "authorization", "scope", "source_review"}:
        raise ValueError("junior_fresh_review_unknown_evidence_fields")
    with sqlite3.connect(db.as_uri() + "?mode=ro", uri=True) as con:
        scope, skills = _scope(con, preview["volume"], preview["grade"], preview["section_code"])
        if proposal["scope"] != list(scope):
            raise ValueError("junior_fresh_review_scope_mismatch")
        formal, diagnostic = _preflight(preview, proposal, scope, skills, "draft")
        old_count = con.execute(
            "SELECT COUNT(*) FROM textbook_examples WHERE source_curriculum=? AND source_volume=? AND source_chapter=? AND source_section=?",
            scope,
        ).fetchone()[0]
    claims = {
        "task_id":task_id, "target_mode":"formal_evidence_review", "actor_id":actor,
        "root":str(root), "scope":list(scope), "docx_sha256":docx_sha, "pdf_sha256":pdf_sha,
        "evidence_sha256":_digest(raw), "preview_sha256":preview_fingerprint(preview),
    }
    return root, preview, pdf, dest, proposal, claims, formal, diagnostic, skills, old_count


def draft_page(app, database_path, user, task_id):
    _, preview, pdf, dest, _, claims, formal, diagnostic, skills, old_count = _context(app,database_path,user,task_id)
    if dest.exists():
        raise ValueError("junior_fresh_review_already_completed")
    out = render_review_data(app,preview,claims,formal,diagnostic,skills,old_count,pdf,_signer(app,"draft"))
    out["expires_seconds"] = _MAX_AGE
    return out


def _persist(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.parent.resolve() != path.parent:
        raise ValueError("junior_fresh_review_unsafe_registry")
    with path.open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def record_human_review(app,database_path,user,task_id,token,checked,confirmed):
    _target(app,database_path,user)
    with _LOCK:
        try:
            submitted = _signer(app,"draft").loads(token,max_age=_MAX_AGE)
        except SignatureExpired as exc:
            raise ValueError("junior_fresh_review_expired") from exc
        except BadSignature as exc:
            raise ValueError("junior_fresh_review_invalid_token") from exc
        root, preview,pdf,dest,proposal,claims,formal,diagnostic,skills,old_count = _context(app,database_path,user,task_id)
        if submitted != claims:
            raise ValueError("junior_fresh_review_context_changed")
        rows=render_review_data(app,preview,claims,formal,diagnostic,skills,old_count,pdf,_signer(app,"draft"))["rows"]
        anchors={r["anchor"] for r in rows}
        if not confirmed or len(checked)!=len(anchors) or set(checked)!=anchors:
            raise ValueError("junior_fresh_review_each_parent_required")
        candidate=deepcopy(proposal)
        candidate["authorization"]="production_review_candidate"
        for item in candidate["source_review"].values():
            item["manual_math_review"]="checked_against_original_word_pdf"
            item["review_status"]="reviewed_candidate"
            for figure in item["reviewed_figures"]:
                figure["review_status"]="reviewed_candidate"
        _preflight(preview,candidate,tuple(claims["scope"]),skills,"production")
        data=_json(candidate).encode("utf-8")
        instant=datetime.now(timezone.utc).isoformat()
        receipt={
            **claims,"artifact_sha256":_digest(data),"reviewed_at_utc":instant,
            "answers":[{"anchor":a,"actor_id":claims["actor_id"],"confirmed_at_utc":instant} for a in sorted(checked)],
        }
        if dest.exists():
            raise ValueError("junior_fresh_review_already_completed")
        _persist(dest.with_suffix(".review"),_signer(app,"receipt").dumps(receipt).encode("ascii"))
        _persist(dest,data)
        return {"status":"fresh_human_review_saved","parent_count":len(anchors),"artifact_sha256":receipt["artifact_sha256"]}


def verify_formal_receipt(app,root,path,digest,actor,scope,docx_sha,pdf_sha,preview,*,max_age=None):
    try:
        receipt_path=path.with_suffix(".review")
        if not receipt_path.is_file() or receipt_path.resolve()!=receipt_path:
            raise ValueError("junior_fresh_review_receipt_required")
        raw=receipt_path.read_bytes()
        claims=_signer(app,"receipt").loads(raw.decode("ascii"),max_age=max_age)
    except (OSError,BadSignature,UnicodeError) as exc:
        raise ValueError("junior_fresh_review_receipt_invalid") from exc
    expected={
        "root":str(root),"target_mode":"formal_evidence_review","actor_id":actor,"scope":list(scope),
        "artifact_sha256":digest,"docx_sha256":docx_sha,"pdf_sha256":pdf_sha,
        "preview_sha256":preview_fingerprint(preview),
    }
    if not isinstance(claims,dict) or any(claims.get(k)!=v for k,v in expected.items()):
        raise ValueError("junior_fresh_review_receipt_mismatch")
    rows=claims.get("answers")
    anchors={p["notes"]["question_anchor"]["anchor_id"] for p in preview["parents"]}
    if not isinstance(rows,list) or len(rows)!=len(anchors) or any(
        not isinstance(r,dict) or r.get("actor_id")!=actor or r.get("confirmed_at_utc")!=claims.get("reviewed_at_utc")
        for r in rows
    ) or {r.get("anchor") for r in rows}!=anchors:
        raise ValueError("junior_fresh_review_receipt_incomplete")
    return {"sha256":_digest(raw),"reviewed_at_utc":claims["reviewed_at_utc"]}
