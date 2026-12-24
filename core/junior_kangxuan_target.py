"""Server-owned, target-specific production review authorization.

No write is enabled by default. A deployment operator must explicitly enable
the service and provision a private single-section policy file. A production
clone exercises the same path but cannot ever target a non-clone directory.
"""
from datetime import datetime,timezone
import hashlib,json,os
from pathlib import Path

def _error(msg):raise ValueError("junior_target_"+msg)

def production_guard(project_root,database_path,policy_path,enabled,service_environment,*,actor=None,scope=None,artifact_sha256=None,expected_digest=None):
    root=Path(project_root).resolve();db=Path(database_path).resolve()
    if enabled is not True or service_environment!="production" or not policy_path:_error("production_write_disabled")
    if db!=root/"instance"/"kumon_math.db" or not db.is_file():_error("database_target_mismatch")
    policy_file=Path(policy_path).resolve()
    if policy_file!=root/"instance"/"junior_review_policy.json" or not policy_file.is_file():_error("private_policy_required")
    raw=policy_file.read_bytes();digest=hashlib.sha256(raw).hexdigest()
    if expected_digest is not None and expected_digest!=digest:_error("policy_changed")
    policy=json.loads(raw)
    mode=policy.get("target_mode")
    if mode not in ("production","production_clone"):_error("unknown_target_mode")
    if mode=="production_clone" and not root.name.startswith("kangxuan-prod-clone-"):_error("clone_target_required")
    if mode=="production" and (root.name.startswith("kangxuan-prod-clone-") or root.name.startswith("kangxuan-reviewed-scratch-")):_error("real_target_required")
    if policy.get("schema_version") not in (1,2,3) or Path(policy.get("project_root","")).resolve()!=root or Path(policy.get("database_path","")).resolve()!=db:_error("policy_target_mismatch")
    if not isinstance(policy.get("admin_actor_id"),str) or not policy["admin_actor_id"] or not policy.get("approval_ref"):_error("policy_approval_missing")
    if mode=="production" and str(policy["approval_ref"]).startswith(("clone","scratch","test")):_error("real_approval_required")
    expiry=datetime.fromisoformat(str(policy["expires_at_utc"]).replace("Z","+00:00"))
    if expiry.tzinfo is None or expiry<=datetime.now(timezone.utc):_error("policy_expired")
    if actor is not None and str(actor)!=policy["admin_actor_id"]:_error("policy_actor_mismatch")
    def validate_entry(entry):
        if not isinstance(entry,dict):_error("policy_scope_invalid")
        sc=entry.get("scope")
        if not isinstance(sc,list) or len(sc)!=4 or sc[0]!="junior_high" or not all(isinstance(v,str) and v for v in sc):_error("policy_scope_invalid")
        sha=entry.get("artifact_sha256")
        if not isinstance(sha,str) or len(sha)!=64 or any(c not in "0123456789abcdef" for c in sha):_error("artifact_sha_invalid")
        return tuple(sc)
    if policy["schema_version"] in (2,3):
        # A batch is not an unrestricted chapter authorization: each section and
        # candidate digest is pinned, all from one chapter, with a finite expiry.
        if mode!="production" or "scope" in policy or "artifact_sha256" in policy:_error("batch_policy_invalid")
        entries=policy.get("sections")
        entry_fields={"scope","artifact_sha256"} if policy["schema_version"]==2 else {"scope","artifact_sha256","ai_evidence_sha256"}
        minimum=2 if policy["schema_version"]==2 else 1
        if not isinstance(entries,list) or not minimum<=len(entries)<=8 or any(not isinstance(e,dict) or set(e)!=entry_fields for e in entries):_error("batch_policy_invalid")
        if policy["schema_version"]==3 and any(not isinstance(e["ai_evidence_sha256"],str) or len(e["ai_evidence_sha256"])!=64 or any(c not in "0123456789abcdef" for c in e["ai_evidence_sha256"]) for e in entries):_error("ai_evidence_pin_invalid")
        scopes=[validate_entry(e) for e in entries]
        if len(set(scopes))!=len(scopes) or len({x[:3] for x in scopes})!=1 or len({e["artifact_sha256"] for e in entries})!=len(entries):_error("batch_policy_invalid")
        if scope is None:
            if artifact_sha256 is not None:_error("policy_scope_mismatch")
            return root,db,{"target_mode":mode,"policy_sha256":digest,"policy":policy}
        hits=[e for e in entries if e["scope"]==list(scope)]
        if len(hits)!=1:_error("policy_scope_mismatch")
        entry=hits[0]
        if artifact_sha256 is not None and artifact_sha256!=entry["artifact_sha256"]:_error("policy_artifact_mismatch")
        return root,db,{"target_mode":mode,"policy_sha256":digest,"policy":{**policy,**entry}}
    validate_entry(policy)
    if scope is not None and list(scope)!=policy["scope"]:_error("policy_scope_mismatch")
    if artifact_sha256 is not None and artifact_sha256!=policy["artifact_sha256"]:_error("policy_artifact_mismatch")
    return root,db,{"target_mode":mode,"policy_sha256":digest,"policy":policy}


def production_settings(app):
    return {"policy_path":app.config.get("JUNIOR_REVIEWED_POLICY_PATH"),"enabled":app.config.get("JUNIOR_REVIEWED_PRODUCTION_WRITE_ENABLED") is True,
            "service_environment":app.config.get("MATHPROJECT_ENV")}


def read_target_guard(app,database_path):
    """Read-only original delivery has its own explicit feature flag.

    Expiry of the *write* policy does not revoke already approved source rows.
    Actual reads additionally require an approved immutable receipt.
    """
    from core.junior_kangxuan_reviewed_import import _scratch_guard
    scratch=app.config.get("JUNIOR_REVIEWED_REPLACE_SCRATCH_ROOT")
    if scratch:return _scratch_guard(app.root_path,database_path,scratch)[0],"scratch"
    root=Path(app.root_path).resolve();db=Path(database_path).resolve()
    if app.config.get("JUNIOR_REVIEWED_PRODUCTION_READ_ENABLED") is not True or app.config.get("MATHPROJECT_ENV")!="production":
        _error("production_read_disabled")
    if db!=root/"instance"/"kumon_math.db" or not db.is_file():_error("read_database_mismatch")
    return root,("production_clone" if root.name.startswith("kangxuan-prod-clone-") else "production")


def acquire_scope_lock(root,scope):
    key=hashlib.sha256(json.dumps(list(scope),ensure_ascii=False).encode()).hexdigest()
    path=root/"instance"/"junior_review_locks"/(key+".lock")
    path.parent.mkdir(parents=True,exist_ok=True)
    try:fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    except FileExistsError:_error("scope_locked")
    try:os.write(fd,str(os.getpid()).encode())
    finally:os.close(fd)
    return path
