
"""Owner-authorized, evidence-bound workbook publishing, separate from human review.

Only append-only Kangxuan junior-high workbook assessment bundles qualify.
Ordinary capability promotion continues to require the previous human-review gate.
This module does not issue approvals or manufacture test evidence.
"""
from __future__ import annotations
import hashlib,json,re
from importlib.util import find_spec
from pathlib import Path

PROJECT_ROOT=Path(__file__).resolve().parents[2]
WORKBOOK_POLICY=PROJECT_ROOT/"instance"/"workbook_auto_release_policy.json"
VOLUMES={"1up","1down","2up","2down","3up","3down"}
SKILL_VOLUME={"1up":"1\u4e0a","1down":"1\u4e0b","2up":"2\u4e0a","2down":"2\u4e0b","3up":"3\u4e0a","3down":"3\u4e0b"}
SCHEMAS={"source","independent_math","mathb_checker","legacy_regression","browser_student","registry_rehearsal","handwriting_pipeline"}
HEX=re.compile(r"^[0-9a-f]{64}$")

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def require(ok,code):
    if not ok:raise ValueError(code)
def read_hash(path,digest):
    require(path.is_file() and HEX.fullmatch(str(digest or "")) and sha(path)==digest,"hash_mismatch")
    return json.loads(path.read_text(encoding="utf8"))
def unsigned_bundle_sha(bundle):
    return hashlib.sha256(json.dumps({k:v for k,v in bundle.items() if k!="review"},sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
def workbook_qa_blockers(workspace,bundle,store):
    """Read private policy plus content-addressed actual QA reports; never trust status alone."""
    try:
        review=bundle["review"];domain=bundle["domain_key"];rev=bundle["proposal_revision"]
        require(review.get("status")=="owner_authorized_workbook_qa" and review.get("approved_by")=="owner_standing_release_after_independent_qa","workbook_review_mode")
        require(review.get("approved_revision")==rev,"workbook_revision")
        policy=read_hash(WORKBOOK_POLICY,review.get("policy_sha256"))
        require(policy.get("schema")=="workbook_owner_release_policy.v1" and policy.get("enabled") is True and policy.get("curriculum")=="junior_high" and policy.get("publisher")=="kangxuan" and isinstance(policy.get("authorization_ref"),str) and bool(policy["authorization_ref"].strip()),"workbook_owner_policy")
        require(set(policy.get("volume_codes",[]))<=VOLUMES,"workbook_policy_scope")
        workspace=Path(workspace).resolve()
        evidence=read_hash(workspace/"workbook_qa_evidence.json",review.get("evidence_sha256"))
        scope=evidence["scope"];vol=scope["volume_code"];ch=scope["chapter"]
        require(evidence.get("schema")=="workbook_qa_evidence.v1" and scope.get("curriculum")=="junior_high" and scope.get("publisher")=="kangxuan" and vol in policy["volume_codes"] and isinstance(ch,int) and 1<=ch<=6,"workbook_evidence_scope")
        require(domain.startswith("junior_high.") and domain in store["domains"],"workbook_existing_domain_required")
        allowed_domains=policy["chapter_domains"][f"{vol}:{ch}"]
        require(isinstance(allowed_domains,list) and domain in allowed_domains and len(set(allowed_domains))==len(allowed_domains),"workbook_chapter_domain_scope")
        old=store["domains"][domain];ops=bundle["operations"];prior=old["operations"]
        added=set(ops)-set(prior);require(bool(added) and set(prior)<=set(ops),"workbook_append_only")
        require(all(op.startswith(f"junior_kx_wb_{vol}_") for op in added),"workbook_operation_namespace")
        # Old runtime contracts and fixed skill ownership must not change.
        for op in prior:
            before=prior[op];after=ops[op]
            for key in ("handler","validator","checker_keys","supported_answer_types","supported_presentation_modes","runtime_contract","provided_capabilities"):
                require(before.get(key)==after.get(key),f"workbook_legacy_operation_changed:{op}:{key}")
            require(str(before.get("payload_adapter")).endswith("."+str(after.get("payload_adapter"))),"workbook_legacy_adapter_changed")
        bindings=bundle["skill_bindings"];require(set(bindings)==set(old["skill_bindings"]),"workbook_skill_scope")
        for skill,value in bindings.items():
            before=old["skill_bindings"][skill]
            require(before["default_curriculum_profile"]==value["default_curriculum_profile"] and set(before["allowed_operations"])<=set(value["allowed_operations"]),"workbook_legacy_binding_changed")
        pkg=(workspace/bundle["package_dir"]).resolve()
        require(pkg.is_relative_to(workspace) and pkg!=workspace,"workbook_package_scope")
        # Existing package bytes are preserved; domain wrapper may only append to original file.
        spec=find_spec(old["domain_module"]);require(spec is not None and spec.origin,"workbook_old_runtime_missing")
        oldroot=Path(spec.origin).resolve().parent
        for name,digest in old["package_files"].items():
            prior_path=oldroot/name;candidate=pkg/name
            require(prior_path.is_file() and sha(prior_path)==digest and candidate.is_file(),"workbook_old_package_mismatch")
            require(candidate.read_bytes().startswith(prior_path.read_bytes()) if name=="domain.py" else sha(candidate)==digest,"workbook_legacy_file_changed")
        cat=json.loads((pkg/"workbook_catalog.json").read_text(encoding="utf8"))
        rows=cat["rows"]
        require(cat.get("schema")=="junior_workbook_catalog.v1" and len(rows)==len(added) and {x["operation_id"] for x in rows}==added,"workbook_catalog_coverage")
        prefix=f"kx115-wb-{vol}-{ch}-"
        for row in rows:
            require(row["source_anchor_id"].startswith(prefix) and row["component_id"].startswith(row["source_anchor_id"]) and row["operation_id"] in bindings[row["skill_id"]]["allowed_operations"] and row["mastery_type"]==row["operation_id"],"workbook_catalog_binding")
            require(row["skill_id"].startswith("jh_\u6578\u5b78"+SKILL_VOLUME[vol]+"_"),"workbook_skill_volume_scope")
            require(sum(row["operation_id"] in b["allowed_operations"] for b in bindings.values())==1,"workbook_unique_skill_binding")
        # All bundles for one chapter are pinned together by the evidence.
        claims=evidence["bundles"];require(set(claims)==set(allowed_domains),"workbook_evidence_domain")
        claim=claims[domain]
        require(claim["revision"]==rev and claim["unsigned_bundle_sha256"]==unsigned_bundle_sha(bundle) and claim["files"]==bundle["files"] and set(claim["operations"])==added,"workbook_evidence_revision_or_operations")
        all_ops={x for claim in claims.values() for x in claim["operations"]}
        require(len(all_ops)==sum(len(c["operations"]) for c in claims.values()),"workbook_duplicate_operations")
        require(evidence["chapter_positions"]>0 and evidence["source_mothers"]>0 and evidence.get("unresolved_blockers")==[],"workbook_incomplete")
        if "chapter" in cat:
            positions=cat["chapter"]["operations"]
            require(len(positions)==evidence["chapter_positions"] and all(o["operation_id"] in all_ops for o in positions),"workbook_chapter_coverage")
        # Reports are actual output artifacts, sealed to the proposal set.
        refs=evidence["reports"]
        require(set(refs)==SCHEMAS,"workbook_required_qa_reports")
        revisions={k:v["revision"] for k,v in claims.items()}
        for role,ref in refs.items():
            name=ref["file"]
            require(re.fullmatch(r"[a-z_]+\.json",name),"workbook_report_name")
            path=workspace/"qa"/name
            proof=read_hash(path,ref["sha256"])
            require(proof.get("schema")=="workbook_qa_check.v1" and proof.get("check")==role and proof.get("scope")==scope and proof.get("revisions")==revisions and proof.get("result")=="PASS" and proof.get("blockers")==[],"workbook_report_scope_or_status")
            require(isinstance(proof["cases"],int) and proof["cases"]>0,"workbook_empty_qa_report")
            require(isinstance(proof.get("artifacts"),list) and proof["artifacts"],"workbook_actual_artifact_required")
            for artifact in proof["artifacts"]:
                af=artifact["file"]
                require(re.fullmatch(r"[A-Za-z0-9_.-]+",af) and af not in (".",".."),"workbook_evidence_file_name")
                ap=workspace/"qa"/af
                require(ap.is_file() and HEX.fullmatch(artifact["sha256"]) and sha(ap)==artifact["sha256"],"workbook_evidence_artifact_changed")
            if role=="source":require(proof["cases"]>=evidence["source_mothers"],"workbook_source_coverage")
            if role in ("independent_math","mathb_checker"):require(proof["cases"]>=len(all_ops)*20 and set(proof["operations"])==all_ops,"workbook_math_coverage")
            if role=="legacy_regression":require(proof["cases"]>=len(prior)*20,"workbook_old_coverage")
            if role=="browser_student":require(proof["cases"]>=evidence["chapter_positions"]*2,"workbook_browser_coverage")
            if role=="registry_rehearsal":require(proof["cases"]>=len(all_ops),"workbook_registry_coverage")
        return []
    except (ValueError,KeyError,TypeError,OSError,ImportError,AttributeError,LookupError) as exc:
        return ["workbook_qa_release_blocked:"+str(exc)[:200]]
