"""Server review security regressions with synthetic task and actor."""
import time
from types import SimpleNamespace
from flask import Flask
import pytest
from core import junior_kangxuan_web_review as web


def test_signed_review_checks_actor_task_scope_expiry_and_duplicate(monkeypatch,tmp_path):
    app=Flask(__name__);app.secret_key="synthetic-test-secret"
    app.config["JUNIOR_REVIEW_TOKEN_MAX_AGE"]=60
    actor=SimpleNamespace(id=10,is_admin=True)
    teacher=SimpleNamespace(id=11,is_admin=False)
    claims={"task_id":"task","actor_id":"10","scope":["junior_high","synthetic","1","1-1"],"docx_sha256":"a"*64,"pdf_sha256":"b"*64,"artifact_sha256":"c"*64,"old_scope_sha256":"d"*64,"preview_sha256":"e"*64}
    state={};calls=[]
    parent={"notes":{"question_anchor":{"anchor_id":"a1"}}}
    def ctx(app,db,user,task):
        if not user.is_admin:raise PermissionError("junior_review_admin_required")
        if state.get("junior_review_consumed"):raise ValueError("junior_review_already_consumed")
        return tmp_path,tmp_path/"db",state,{"volume":"synthetic","grade":7},{},b"{}",dict(claims),[(parent,{})],[],{},1,tmp_path/"doc",tmp_path/"pdf"
    monkeypatch.setattr(web,"_read_context",ctx)
    monkeypatch.setattr(web,"reviewed_replace_scratch",lambda **kwargs:calls.append(kwargs) or {"ok":True})
    token=web._serializer(app).dumps(claims)
    with pytest.raises(PermissionError):web.approve_review(app,None,teacher,"task",token,["a1"],True)
    with pytest.raises(PermissionError):web.approve_review(app,None,actor,"wrong",token,["a1"],True)
    with pytest.raises(ValueError,match="all_parents"):web.approve_review(app,None,actor,"task",token,[],True)
    with pytest.raises(ValueError,match="token_invalid"):web.approve_review(app,None,actor,"task",token+"x",["a1"],True)
    changed={**claims,"scope":["junior_high","other","1","1-1"]}
    with pytest.raises(ValueError,match="context_changed"):web.approve_review(app,None,actor,"task",web._serializer(app).dumps(changed),["a1"],True)
    real_time=time.time
    now=real_time()
    monkeypatch.setattr(time,"time",lambda:now-500)
    expired=web._serializer(app).dumps(claims)
    monkeypatch.setattr(time,"time",real_time)
    with pytest.raises(ValueError,match="token_expired"):web.approve_review(app,None,actor,"task",expired,["a1"],True)
    assert not calls
    result=web.approve_review(app,None,actor,"task",token,["a1"],True)
    assert result["ok"] and len(calls)==1 and calls[0]["approval_context"]["old_scope_sha256"]=="d"*64
    with pytest.raises(ValueError,match="already_consumed"):web.approve_review(app,None,actor,"task",token,["a1"],True)
    assert len(calls)==1


def test_candidate_path_rejects_path_traversal(tmp_path):
    with pytest.raises(ValueError,match="invalid_source_hash"):web.candidate_path(tmp_path,"../private","b"*64)
    path=web.candidate_path(tmp_path,"a"*64,"b"*64)
    assert path.parent==tmp_path/"instance"/"junior_review_candidates"
