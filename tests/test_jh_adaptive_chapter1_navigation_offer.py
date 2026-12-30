from types import SimpleNamespace
from flask import Flask,session
from core import adaptive_chapter_runtime as rt

def test_ordinary_offer_three_distinct_wrong_and_not_before(monkeypatch):
    app=Flask(__name__);app.secret_key="test"
    item=SimpleNamespace(skill="s",kcs=("target",),operation="target-op",unique_goal_kc=lambda:"target")
    candidate=SimpleNamespace(operation="pre-op")
    graph=SimpleNamespace(candidates=lambda ks:{"pre"},direct={"pre":[candidate]},
        nodes={"target":{"name":"異號加法"},"pre":{"name":"正負數"}})
    monkeypatch.setattr(rt,"fingerprint",lambda q:q["signature"])
    monkeypatch.setattr(rt,"_bound_catalog",lambda:(graph,{"pre-op":{}},None))
    from research.adaptive_kg_pilot.chapter1_policy import EvidenceBook
    book=EvidenceBook()
    def grade(sig,correct=False,independent=True,complete=True,**extra):
        return rt.ordinary_navigation_offer(graph,item,{"question_uid":sig,"signature":sig},
            dict(correct=correct,**extra),independent=independent,complete=complete,book=book)
    with app.test_request_context():
        assert grade("1") is None
        assert grade("1") is None
        assert grade("2",independent=False) is None
        assert grade("2",complete=False) is None
        assert grade("2",system_error=True) is None
        assert grade("2",duplicate_submission=True) is None
        assert grade("2") is None
        assert grade("3") is None # no diagnostic invitation with unknown cause
        assert "chapter1_nav_offer" not in session
        for n in range(6):
            book.record(event_id=str(n),signature=str(n),operation="pre-"+str(n%2),focus="pre",
                fmt="numeric",stratum="integer",verdict=False,independent=True,complete=True,attribution="direct")
        assert book.status("pre","integer")=="candidate_weak"
        assert grade("4") is None
        assert grade("5",correct=True) is None
        assert grade("6") is None and grade("7") is None
        assert grade("8")==dict(kind="remediate",question_uid="8",focus="異號加法",candidate="正負數")
        assert session["chapter1_nav_offer"]["kc"]=="pre"
        monkeypatch.setattr(rt,"_bound_catalog",lambda:(graph,{},None))
        assert grade("9") is None and grade("10") is None and grade("11") is None
        assert "chapter1_nav_offer" not in session
        assert "chapter1_nav_recent" not in session
