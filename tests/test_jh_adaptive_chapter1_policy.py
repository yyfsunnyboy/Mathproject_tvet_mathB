"""Chapter-wide isolated logic + reuse tests."""
import json
from pathlib import Path
from research.adaptive_kg_pilot.chapter1_policy import Graph,ChapterPlanner,EvidenceBook,P
from research.adaptive_kg_pilot.chapter1_session import ChapterSession,actual_format,fingerprint,dispatch
from research.adaptive_kg_pilot.chapter1_grade import grade_existing

def test_graph_scope_and_structural():
    g=Graph.load()
    assert len(g.items)==207 and len(g.by_skill)==14
    seen=set()
    for i in g.items.values():
        assert i.component and i.operation and i.kcs
        assert i.component not in seen
        seen.add(i.component)
        assert all(k in g.nodes for k in i.kcs)
        if i.mode=="joint_evidence_only":assert not i.direct_kcs()
        if i.mode=="direct_objective_candidate":assert len(i.direct_kcs())==1
    assert all(not e["routing_enabled"] for e in g.edges)
    assert g.candidates([P+"unlike-add"]) >= {P+"sign",P+"signed-context"}
    assert P+"magnitude" not in g.candidates([P+"unlike-add"])
    assert P+"opposite" not in g.candidates([P+"unlike-add"])
    assert P+"opposite" in g.candidates([P+"unlike-add"],"zero-pair")

def test_evidence_independent_and_restore():
    b=EvidenceBook();k=P+"sign"
    def add(n,operation,verdict=False,independent=True,complete=True,attribution="direct",sig=None,stratum="integer"):
        return b.record(event_id=str(n),signature=sig or "s"+str(n),operation=operation,focus=k,fmt="numeric",stratum=stratum,verdict=verdict,independent=independent,complete=complete,attribution=attribution)
    assert add(0,"p",complete=False)=="technical_or_incomplete"
    assert add(1,"p",independent=False)=="not_independent"
    assert add(2,"p",attribution="joint")=="joint_or_unknown"
    assert b.status(k,"integer")=="unknown"
    assert add(3,"p")=="direct"
    assert add(3,"p")=="duplicate_event"
    assert add(4,"p",sig="s3")=="repeated_item"
    assert add(5,"q")=="direct"
    assert add(6,"r")=="direct"
    assert b.status(k,"integer")=="candidate_weak"
    assert b.status(k,"mixed_rational")=="unknown"
    assert add(7,"p",True,stratum="mixed_rational")=="direct"
    assert not b.verified_learning("h",k,"integer",verified=False)
    assert b.verified_learning("learn",k,"integer",verified=True)
    b2=EvidenceBook.restore(json.loads(json.dumps(b.export())))
    assert b2.bounds(k,"integer")==b.bounds(k,"integer")
    assert b2.bounds(k,"mixed_rational")==b.bounds(k,"mixed_rational")
    assert b2.seen_ids==b.seen_ids
    assert b2.used_signatures==b.used_signatures

def test_chapter_fourteen_skill_cover_and_state():
    g=Graph.load()
    s=ChapterSession(g,set(g.items),seed=12)
    seen=set()
    for n in range(14):
        p=s.next();assert p and "question_uid" in p
        assert not (set(p)&{"answer","correct_answer","reference_solution"})
        assert s.current["skill_id"] not in seen
        seen.add(s.current["skill_id"])
        q=s.current
        if n==2:
            s2=ChapterSession.restore(g,set(g.items),json.loads(json.dumps(s.dump())))
            assert s2.next()==p;s=s2;q=s.current
        a=q.get("correct_answer",q["answer"])
        out=s.submit(q["question_uid"],"r"+str(n),a)
        assert out["correct"],(q["problem_type_id"],out)
        assert s.submit(q["question_uid"],"r"+str(n),a)==out
    assert len(seen)==14
    assert s.planner.visited_skills==seen
    assert s._status()["mastery_claim"] is False
    assert len(s.book.events)==14

def test_ordinary_navigation_from_actual_target_with_reused_diagnostics():
    g=Graph.load()
    target="junior_kx_12_src07"
    ops={target,"junior_kx_11_src04","junior_kx_11_src05","junior_kx_wb_1up_11_b01"}
    s=ChapterSession(g,ops,mode="ordinary",ordinary_target=target,seed=1)
    for n in range(3):
        p=s.next();assert s.choice.mode=="diagnosis"
        q=s.current;a={k:str(-int(v)) for k,v in q["answer"].items()}
        out=s.submit(q["question_uid"],"d"+str(n),a);assert out["correct"] is False
        assert out["evidence"]=="direct"
    assert s.phase=="offer_support",s._status()
    assert s.weak==P+"signed-context"
    offered=s.choose(True);assert "guidance" not in offered and s.phase=="remediation"
    p=s.next();assert s.choice.mode=="remediation"
    q=s.current;out=s.submit(q["question_uid"],"v1",q["answer"])
    assert out["adaptive_progress"]["remediation_streak"]==1
    assert s.next()["adaptive_phase"]=="remediation"
    q=s.current;s.hint(q["question_uid"]);out=s.submit(q["question_uid"],"assisted",q["answer"])
    assert out["adaptive_progress"]["remediation_streak"]==0
    for n in range(2):
        q=s.next();assert q["adaptive_phase"]=="remediation"
        item=s.current;out=s.submit(item["question_uid"],f"v{n+2}",item["answer"])
        assert out["adaptive_progress"]["remediation_streak"]==n+1
    assert s.next()["adaptive_state"]=="ordinary_return"
    assert s.target==target
    # Magnitude errors or assisted answers must not produce direct sign weakness.
    for assisted in (True,False):
        s=ChapterSession(g,ops,mode="ordinary",ordinary_target=target,seed=2)
        for n in range(3):
            p=s.next();q=s.current
            if assisted:s.hint(q["question_uid"])
            a={k:str(abs(int(v))+100) for k,v in q["answer"].items()}
            out=s.submit(q["question_uid"],"x"+str(n),a)
            assert out["evidence"]!="direct"
        assert s.next()["adaptive_state"]=="ordinary_return"
        assert not s.weak

def test_no_diagnostic_candidates_and_shared_exact_multiselect():
    g=Graph.load();target="junior_kx_14_src24"
    s=ChapterSession(g,{target},mode="ordinary",ordinary_target=target)
    assert s.next()["adaptive_state"]=="ordinary_return"
    s=ChapterSession(g,{target},seed=42)
    q=s.next();a=s.current["answer"];uid=q["question_uid"]
    assert s.submit(uid,"blank",[])["adaptive_state"]=="incomplete"
    s.pause();assert s.submit(uid,"paused",a)["adaptive_state"]=="stale";s.resume()
    result=s.submit(uid,"ok",a)
    assert result["correct"] is True and result["evidence"]!="direct"

def test_classification_options_are_all_givens_and_checker_unchanged():
    from fractions import Fraction
    from core.practice_student_payload import student_question_payload
    g=Graph.load();i=g.items["junior_kx_11_src06"]
    for seed in range(80):
        q=dispatch(i,seed)
        q["skill_id"]=i.skill
        options=student_question_payload(q)["ui_contract"]["classification_options"]
        assert len(options)==7 and len({o["value"] for o in options})==7
        assert all(o["label"] in q["question_text"] for o in options)
        given=[Fraction(o["value"]) for o in options]
        expect={"part_1":{x for x in given if x<0},"part_2":{x for x in given if x.denominator==1},"part_3":{x for x in given if x<0}}
        ans={k:",".join(o["value"] for o in options if Fraction(o["value"]) in vals) for k,vals in expect.items()}
        assert grade_existing(ans,q,i.skill)["correct"]
        wrong=dict(ans,part_1=options[0]["value"])
        assert not grade_existing(wrong,q,i.skill)["correct"]
        assert actual_format(q)=="unknown"
