"""Production policy boundary unit tests use only synthetic clone files."""
import json,hashlib
from datetime import datetime,timezone,timedelta
import pytest
from core.junior_kangxuan_target import production_guard,acquire_scope_lock

def test_production_target_policy_is_exact_disabled_by_default(tmp_path):
    root=tmp_path/"kangxuan-prod-clone-test";(root/"instance").mkdir(parents=True)
    db=root/"instance/kumon_math.db";db.write_bytes(b"synthetic")
    path=root/"instance/junior_review_policy.json"
    scope=["junior_high","synthetic","1","1-1"]
    data={"schema_version":1,"target_mode":"production_clone","project_root":str(root),"database_path":str(db),"admin_actor_id":"7",
          "approval_ref":"clone-test-only","scope":scope,"artifact_sha256":"a"*64,"expires_at_utc":(datetime.now(timezone.utc)+timedelta(minutes=1)).isoformat()}
    path.write_text(json.dumps(data),encoding="utf-8")
    with pytest.raises(ValueError,match="production_write_disabled"):production_guard(root,db,path,False,"production")
    with pytest.raises(ValueError,match="production_write_disabled"):production_guard(root,db,path,True,"development")
    with pytest.raises(ValueError,match="policy_actor_mismatch"):production_guard(root,db,path,True,"production",actor="8")
    with pytest.raises(ValueError,match="policy_scope_mismatch"):production_guard(root,db,path,True,"production",scope=scope[:-1]+["2-1"])
    with pytest.raises(ValueError,match="policy_artifact_mismatch"):production_guard(root,db,path,True,"production",artifact_sha256="b"*64)
    result=production_guard(root,db,path,True,"production",actor="7",scope=scope,artifact_sha256="a"*64)
    assert result[2]["target_mode"]=="production_clone"
    digest=result[2]["policy_sha256"]
    path.write_text(json.dumps(data)+" ",encoding="utf-8")
    with pytest.raises(ValueError,match="policy_changed"):production_guard(root,db,path,True,"production",expected_digest=digest)
    data["target_mode"]="production";path.write_text(json.dumps(data),encoding="utf-8")
    with pytest.raises(ValueError,match="real_target_required"):production_guard(root,db,path,True,"production")
    data["target_mode"]="production_clone";data["expires_at_utc"]=(datetime.now(timezone.utc)-timedelta(minutes=1)).isoformat();path.write_text(json.dumps(data),encoding="utf-8")
    with pytest.raises(ValueError,match="policy_expired"):production_guard(root,db,path,True,"production")
    lock=acquire_scope_lock(root,scope)
    with pytest.raises(ValueError,match="scope_locked"):acquire_scope_lock(root,scope)
    lock.unlink()


def test_batch_policy_rejects_cross_chapter_duplicate_and_override(tmp_path):
    root=tmp_path/'synthetic-batch';(root/'instance').mkdir(parents=True)
    db=root/'instance'/'kumon_math.db';db.write_bytes(b'synthetic')
    path=root/'instance'/'junior_review_policy.json'
    scopes=[["junior_high","synthetic","1","1-2"],["junior_high","synthetic","1","1-3"]]
    data={"schema_version":2,"target_mode":"production","project_root":str(root),"database_path":str(db),"admin_actor_id":"7","approval_ref":"fixture-only","sections":[{"scope":scopes[0],"artifact_sha256":"a"*64},{"scope":scopes[1],"artifact_sha256":"b"*64}],"expires_at_utc":(datetime.now(timezone.utc)+timedelta(minutes=1)).isoformat()}
    def write():path.write_text(json.dumps(data),encoding='utf8')
    write()
    assert production_guard(root,db,path,True,"production",actor="7",scope=scopes[1],artifact_sha256="b"*64)[2]["policy"]["scope"]==scopes[1]
    with pytest.raises(ValueError,match="policy_scope_mismatch"):production_guard(root,db,path,True,"production",scope=[*scopes[1][:3],"1-4"])
    with pytest.raises(ValueError,match="policy_artifact_mismatch"):production_guard(root,db,path,True,"production",scope=scopes[1],artifact_sha256="a"*64)
    data["sections"][1]["admin_actor_id"]="8";write()
    with pytest.raises(ValueError,match="batch_policy_invalid"):production_guard(root,db,path,True,"production")
    del data["sections"][1]["admin_actor_id"];data["sections"][1]["scope"]=scopes[0];write()
    with pytest.raises(ValueError,match="batch_policy_invalid"):production_guard(root,db,path,True,"production")
    data["sections"][1]["scope"]=["junior_high","synthetic","2","2-1"];write()
    with pytest.raises(ValueError,match="batch_policy_invalid"):production_guard(root,db,path,True,"production")
