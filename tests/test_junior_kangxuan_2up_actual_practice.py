import pytest
from core.practice_student_payload import student_question_payload

@pytest.mark.parametrize("code,targets",[("31",(15,30,35)),("32",(19,)),("42",(13,30)),("43",(5,6,9,16)),("51",tuple(range(1,22)))])
def test_actual_generated_practice_wrong_correct_and_private_refs(code,targets,monkeypatch):
    import importlib
    from app import app
    from models import User,SkillInfo,db
    from core import junior_kangxuan_2up_runtime as up
    from core.gencode import registered_operation_dispatch as dispatch
    from core.session import get_current
    d=importlib.import_module("core.junior_kangxuan_2up_"+code+"_candidate")
    assert "pytest_isolated" in str(app.config["SQLALCHEMY_DATABASE_URI"])
    with app.app_context():
        u=User(username="kx_2up_actual_"+code,email="kx_2up_actual_"+code+"@example.invalid",password_hash="synthetic",role="student");db.session.add(u)
        for sk in d.SKILLS:
            if not db.session.get(SkillInfo,sk):db.session.add(SkillInfo(skill_id=sk,skill_en_name="fixture",skill_ch_name="fixture",description="fixture",gemini_prompt="fixture"))
        db.session.commit();uid=str(u.id)
    catalog={m["source_anchor_id"]:dict(textbook_example_id=800000+int(code)*100+m["order"],source_anchor_id=m["source_anchor_id"],skill_id=m["skill_id"],operation=op,mastery_type=op,stage=m["stage"],worksheet_order=m["assessment_position"],graded=True) for op,m in d.FORMAL.items()}
    target=[None]
    monkeypatch.setattr(up,"_fresh_catalog",lambda domain:({d.anchor(target[0]):catalog[d.anchor(target[0])]} if target[0] else catalog) if domain.DOMAIN_KEY==d.DOMAIN_KEY else {})
    orig=dispatch.resolve_operation_callables
    monkeypatch.setattr(dispatch,"resolve_operation_callables",lambda domain,op:dict(handler=d.build,validator=d.validate,payload_adapter=d.adapt) if domain==d.DOMAIN_KEY else orig(domain,op))
    with app.test_client() as client:
        with client.session_transaction() as ses:ses["_user_id"]=uid;ses["_fresh"]=True
        for n in targets:
            target[0]=n;skill=d.skill_for(n);op=d.mastery_for(n)
            # Clear issued-question state before changing exact synthetic target.
            from core.practice_question_store import PRACTICE_DISPLAY_SESSION_KEYS
            with client.session_transaction() as ses:
                for key in PRACTICE_DISPLAY_SESSION_KEYS:ses.pop(key,None)
                ses.pop("recent_question_uids",None)
            page=client.get("/practice/"+skill);assert page.status_code==200
            res=client.get("/get_next_question",query_string={"skill":skill,"mode":"type_rotation"})
            assert res.status_code==200,(op,res.get_data(as_text=True)[:400])
            public=res.get_json();q=get_current();assert q["problem_type_id"]==op,(op,q.get("problem_type_id"))
            assert not set(public)&{"correct_answer","answer","reference_image","reference_solution","junior_reference_solution"}
            right=dict(q["correct_answer"]);wrong=dict(right);wrong[next(iter(wrong))]="INVALID"
            table=public.get("table_data",{});is_table=table.get("type")=="table_fill"
            for answers,expect in ((wrong,False),(right,True)):
                body={"skill_id":skill,"question_uid":q["question_uid"],"answer":answers}
                if is_table:
                    order=table["answer_order"];assert set(order)==set(right)
                    ordered=[answers[k] for k in order];body.update(answer=ordered,answers=ordered,table_answers=answers)
                z=client.post("/check_answer",json=body);assert z.status_code==200,(op,z.get_data(as_text=True)[:400])
                result=z.get_json();assert result["correct"] is expect,(op,result)
                if not expect:
                    assert not result.get("correct_answer_display") and not result.get("reference_image") and not result.get("junior_reference_solution"),(op,result)
                    assert "expected_answer" not in result and all("expected_answer" not in part for part in result.get("per_part_results", [])),(op,result)
                if code=="51" and n in (3,7,9,10):assert ("reference_image" in result)==expect,(op,result)
                if (code,n) in (("31",35),("32",19),("42",30),("51",21)):assert bool(result.get("junior_reference_solution"))==expect,(op,result)


def test_reviewed_catalog_reads_anchor_json_in_every_section(monkeypatch):
    import importlib, json
    from types import SimpleNamespace
    from core import junior_kangxuan_originals
    # Only the expensive receipt file check is mocked; every domain's real
    # reviewed_order / resolve_catalog must parse actual anchor JSON.
    monkeypatch.setattr(junior_kangxuan_originals, "entry_for_junior_reviewed_row", lambda row: {"junior_reviewed_original": True})
    count = assessment = 0
    for code in ("11", "12", "13", "21", "22", "23", "31", "32", "41", "42", "43", "51"):
        d = importlib.import_module("core.junior_kangxuan_2up_" + code + "_candidate")
        rows = []
        for n in d.OPERATIONS.values():
            curriculum, volume, chapter, section = d.SCOPE
            rows.append(SimpleNamespace(id=n, source_curriculum=curriculum, source_volume=volume, source_chapter=chapter, source_section=section, skill_id=d.skill_for(n), notes=json.dumps({"question_anchor": {"publisher":"kangxuan", "source_order":n, "anchor_id":d.anchor(n)}})))
        catalog = d.resolve_catalog(rows)
        assert len(catalog) == len(rows), code
        count += len(catalog)
        assessment += sum(r["worksheet_order"] is not None for r in catalog.values())
    assert (count, assessment) == (329, 67)
