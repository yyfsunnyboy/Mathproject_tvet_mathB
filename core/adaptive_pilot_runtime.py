"""Private, off-by-default HTTP adapter for the synthetic KG pilot."""
from threading import RLock
from time import monotonic
from secrets import token_urlsafe,randbelow,compare_digest
from flask import current_app,session,request,abort,jsonify
from flask_login import current_user
from research.adaptive_kg_pilot.session_policy import Session
from research.adaptive_kg_pilot.bkt_reference import Parameters
from research.adaptive_kg_pilot.diagnostic_items import check

SCOPE=("junior_high","數學1上","1 整數的運算")
SKILL="jh_數學1上_IntegerAdditionOperation"
TTL=1800
LOCK=RLock()
def enabled(*scope):
    cfg=current_app.config
    uri=cfg.get("SQLALCHEMY_DATABASE_URI","")
    return bool(current_app.testing and cfg.get("MATHPROJECT_ENV")!="production"
        and cfg.get("ADAPTIVE_PILOT_ENABLED") is True and uri.startswith("sqlite:///")
        and uri==cfg.get("ADAPTIVE_PILOT_DB_URI")
        and current_user.is_authenticated and getattr(current_user,"role","")=="student"
        and current_user.username=="adaptive_ui_fixture" and not session.get("guest_demo")
        and (not scope or tuple(scope)==SCOPE))
def _states():
    return current_app.extensions.setdefault("isolated_adaptive_pilot",{})
def _lookup():
    token=session.get("adaptive_pilot_token","")
    entry=_states().get(token)
    if not entry or entry["owner"]!=str(current_user.get_id()) or monotonic()-entry["at"]>TTL:
        return None
    entry["at"]=monotonic()
    return entry
def start():
    if not enabled():abort(404)
    with LOCK:
        for k,v in list(_states().items()):
            if monotonic()-v["at"]>TTL:_states().pop(k,None)
        e=_lookup()
        if e and not e.get("navigation"):return session["adaptive_pilot_token"]
        if e:_states().pop(session["adaptive_pilot_token"],None)
        token=token_urlsafe(32)
        p={"numeric":Parameters(.5,.2,.1,.15),"choice_2":Parameters(.5,.55,.1,.15),"choice_3":Parameters(.5,.4,.1,.15)}
        _states()[token]={"owner":str(current_user.get_id()),"at":monotonic(),"state":Session(p,randbelow(1000000)),"receipts":{},"attempt":0}
        session["adaptive_pilot_token"]=token
        return token
def token():
    if not enabled():abort(404)
    with LOCK:
        if not _lookup():abort(404)
        return session["adaptive_pilot_token"]
def _response(**data):
    response=jsonify(data);response.headers["Cache-Control"]="no-store";return response
def _payload(q):
    # Construct allowlist; never emit answer, givens, seed, KC, posterior, strategy.
    payload={k:q[k] for k in ("question_text","choices","visual_spec") if k in q}
    payload.update(skill_id=SKILL,question_uid=q["instance_id"],graded=True,
        answer_type=q["answer_contract"]["answer_type"],
        answer_contract={"answer_type":q["answer_contract"]["answer_type"]},
        pilot_phase=q["phase"],current_level=1)
    return payload
def _state(s):
    if s.paused:return {"pilot_state":"paused","message":"已暫停，準備好再繼續。"}
    if s.phase=="offer":
        return {"pilot_state":"offer","can_support":bool(s.diag_wrong),"message":"先看看一個解題提示，或直接回到整數加法。"}
    if s.phase=="done":
        return {"pilot_state":"done","message":"本次練習完成。" if s.reason=="three_sign_strata_observed_not_mastery" else "目前還需要更多練習證據，可以稍後再練。"}
    return {"pilot_state":"ready"}
def api():
    if not enabled():abort(404)
    supplied=request.headers.get("X-Adaptive-Pilot","")
    expected=session.get("adaptive_pilot_token","")
    if not expected or not compare_digest(supplied,expected):abort(403)
    data=request.get_json(silent=True)
    if not isinstance(data,dict):abort(400)
    act=data.get("action")
    with LOCK:
        e=_lookup()
        if not e:return _response(pilot_state="expired",message="試點已逾時，請回章節重新進入。")
        if e.get("navigation"):
            return _response(**e["navigation"].act(data))
        s=e["state"]
        if act=="next":
            q=s.next()
            if q and e.get("timed_uid")!=q["instance_id"]:
                e.update(timed_uid=q["instance_id"],issued_at=monotonic(),paused_at=None,pause_seconds=0.0)
            return _response(**(_payload(q) if q else _state(s)))
        if act=="restart":
            if s.phase!="done":abort(409)
            seed=(s.seed+1+randbelow(999999))%1000000
            e.update(state=Session(s.params,seed),receipts={},attempt=0)
            return _response(pilot_state="ready")
        if act in ("pause","resume"):
            if act=="pause":
                if not s.paused:e["paused_at"]=monotonic()
                s.pause()
            else:
                if s.paused and e.get("paused_at") is not None:e["pause_seconds"]=e.get("pause_seconds",0.0)+monotonic()-e["paused_at"]
                e["paused_at"]=None
                s.resume()
            return _response(**_state(s))
        if act=="offer":
            if s.phase!="offer" or s.paused or type(data.get("accept")) is not bool:abort(409)
            guidance=s.resolve_offer(data["accept"])
            return _response(pilot_state="ready",guidance=guidance)
        if act=="hint":
            if not s.current or s.paused or data.get("question_uid")!=s.current["instance_id"]:abort(409)
            s.hint()
            return _response(message="先想想正負號的意義，再一步一步算。這次有提示，不列入獨立作答證據。")
        if act!="submit":abort(400)
        rid=data.get("request_id");uid=data.get("question_uid");answer=data.get("answer")
        if not isinstance(rid,str) or not 1<=len(rid)<=100 or not isinstance(uid,str) or not isinstance(answer,str) or len(answer)>80:abort(400)
        receipt=e["receipts"].get(rid)
        if receipt:
            if receipt[:2]!=(uid,answer):abort(409)
            return _response(**receipt[2])
        if not s.current or s.paused or s.current["instance_id"]!=uid:return _response(pilot_state="stale",message="這題已更新，請取得目前題目。")
        q=s.current
        grade=check(q,answer)
        if grade is None:return _response(pilot_state="incomplete",message="請先輸入完整答案。")
        e["attempt"]+=1
        s.submit(uid,rid,e["attempt"],answer)
        wall=max(0.0,monotonic()-e.get("issued_at",monotonic()))
        # Upper bound only; tab visibility, true solving/hint time not established.
        # Never used in BKT. Keep it in synthetic session memory, not official DB.
        s.log.append({"kind":"timing","instance":uid,"wall_elapsed_ms":round(wall*1000),
            "paused_ms":round(e.get("pause_seconds",0.0)*1000),"valid_solving_ms":None,
            "hint_ms":None,"interruption_state":"unknown"})
        shown=q["answer"]
        if "choices" in q:shown+="（"+next(c["text"] for c in q["choices"] if c["label"]==q["answer"])+"）"
        out={"pilot_state":"graded","correct":grade,"message":"答對了！" if grade else "這次還不對，正確答案是 "+shown+"。","question_uid":uid}
        e["receipts"][rid]=(uid,answer,out)
        return _response(**out)
