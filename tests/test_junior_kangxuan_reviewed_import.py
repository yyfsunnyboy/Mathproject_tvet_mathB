"""Synthetic replacement regression; no textbook source or private data."""
import json
import sqlite3
import hashlib
from pathlib import Path
import pytest
from core import junior_kangxuan_reviewed_import as mod

VOL="\u6578\u5b781\u4e0a"
SCOPE=("junior_high",VOL,"1 Synthetic","1-1 Synthetic")
SKILL="jh_synthetic"
OTHER="vh_synthetic"


def fixture(tmp_path,monkeypatch):
    root=tmp_path/"kangxuan-reviewed-scratch-test";(root/"instance").mkdir(parents=True)
    path=root/"instance/kumon_math.db";c=sqlite3.connect(path)
    c.executescript("""
    CREATE TABLE skills_info(skill_id TEXT PRIMARY KEY);
    CREATE TABLE skill_curriculum(skill_id TEXT,curriculum TEXT,volume TEXT,grade INTEGER,chapter TEXT,section TEXT,paragraph TEXT);
    CREATE TABLE textbook_examples(id INTEGER PRIMARY KEY AUTOINCREMENT,skill_id TEXT NOT NULL REFERENCES skills_info(skill_id),source_curriculum TEXT,source_volume TEXT,source_chapter TEXT,source_section TEXT,source_description TEXT,source_paragraph TEXT,problem_text TEXT,problem_type TEXT,correct_answer TEXT,detailed_solution TEXT,notes TEXT,difficulty_level INTEGER,difficulty_h REAL);
    CREATE TABLE progress(user_id INTEGER,skill_id TEXT);
    CREATE TABLE practice_attempts(id INTEGER PRIMARY KEY,student_id INTEGER,skill_id TEXT);
    CREATE TABLE student_problem_type_mastery(id INTEGER PRIMARY KEY,skill_id TEXT,last_attempt_id INTEGER,mastery_attempt_id INTEGER);
    """)
    c.executemany("INSERT INTO skills_info VALUES (?)",[(SKILL,),(OTHER,)])
    c.execute("INSERT INTO skill_curriculum VALUES (?,?,?,?,?,?,?)",(SKILL,SCOPE[0],SCOPE[1],7,SCOPE[2],SCOPE[3],"concept"))
    c.execute("INSERT INTO skill_curriculum VALUES (?,?,?,?,?,?,?)",(OTHER,"vocational","B1",10,"1","1-1","other"))
    c.execute("INSERT INTO textbook_examples(skill_id,source_curriculum,source_volume,source_chapter,source_section,problem_text) VALUES (?,?,?,?,?,?)",(SKILL,*SCOPE,"old"))
    c.execute("INSERT INTO textbook_examples(skill_id,source_curriculum,source_volume,source_chapter,source_section,problem_text) VALUES (?,?,?,?,?,?)",(OTHER,"vocational","B1","1","1-1","protected"))
    c.executemany("INSERT INTO progress VALUES (?,?)",[(1,SKILL),(1,OTHER)])
    c.executemany("INSERT INTO practice_attempts VALUES (?,?,?)",[(1,1,SKILL),(2,1,OTHER)])
    c.commit();c.close()
    import fitz
    pdf=root/"source.pdf";doc=fitz.open();doc.new_page();doc.save(pdf);doc.close()
    word=root/"source.docx";word.write_bytes(b"synthetic")
    source={"pdf_sha256":"a"*64,"docx_sha256":"b"*64}
    def p(i,kind,source_type):
        return {"ordinal":i,"kind":kind,"source_type":source_type,"label":str(i),"student_stem":"Synthetic question "+str(i),"pdf_pages":[1],
                "notes":{"question_anchor":{"anchor_id":f"anchor-{i}"},"source_evidence":source},"private_word_scope_review":{"body_range":[i,i+1]}}
    parents=[p(1,"pretest","in_class_practice"),p(2,"textbook_example","textbook_example")]
    preview={"parents":parents,"section_code":"1-1","native_math_and_shape_inventory":{"exact_scope_parents":2,"fraction_atom_mismatches":0}}
    monkeypatch.setattr(mod,"inspect_pair",lambda *a,**kw:preview)
    def entry(i,kind,stage,skill):
        return {"source_anchor_id":f"anchor-{i}","source_pdf_sha256":"a"*64,"source_docx_sha256":"b"*64,"source_kind":kind,"pdf_pages":[1],
                "word_body_scope":[i,i+1],"manual_math_review":"checked_against_original_word_pdf","review_status":"scratch_verified",
                "chapter_position":None,"grading_proposal":"objective","expected_answers":["3"],"answer_fields":[{"field_id":"p1","answer_type":"number","expected":"3"}],
                "reviewed_figures":[],"stage_proposal":stage,"actual_existing_skill_id":skill,"diagnostic_concept":"synthetic"}
    artifact={"schema_version":1,"authorization":"scratch_test_only","scope":list(SCOPE),"source_review":{"1":entry(1,"pretest","prerequisite_diagnostic",None),"2":entry(2,"textbook_example","basic",SKILL)}}
    def run(data=artifact, **options):
        raw=json.dumps(data,sort_keys=True).encode()
        return mod.reviewed_replace_scratch(project_root=root,database_path=path,configured_root=root,docx=word,pdf=pdf,volume=VOL,grade=7,artifact_bytes=raw,artifact_sha256=hashlib.sha256(raw).hexdigest(),**options)
    return root,path,artifact,run


def snapshot(path):
    with sqlite3.connect(path) as c:
        return {t:mod._hash_rows(c,t) for (t,) in c.execute("SELECT name FROM sqlite_master WHERE type='table'")}


def test_reviewed_replacement_rolls_back_and_reimports_without_duplicates(tmp_path,monkeypatch):
    root,path,art,run=fixture(tmp_path,monkeypatch)
    before=snapshot(path)
    with pytest.raises(ValueError,match="injected_after_delete"):run(force_failure=True)
    assert snapshot(path)==before
    assert not list(root.rglob("*.png"))
    result=run()
    assert result["source_rows"]==1 and result["diagnostic_parents"]==1
    assert result["deleted"]["textbook_examples"]==1 and result["deleted"]["progress"]==1 and result["deleted"]["practice_attempts"]==1
    with sqlite3.connect(path) as c:
        assert c.execute("SELECT problem_text FROM textbook_examples WHERE skill_id=?",(OTHER,)).fetchone()==("protected",)
        assert c.execute("SELECT count(*) FROM progress WHERE skill_id=?",(OTHER,)).fetchone()==(1,)
        assert c.execute("SELECT count(*) FROM practice_attempts WHERE skill_id=?",(OTHER,)).fetchone()==(1,)
        assert not c.execute("PRAGMA foreign_key_check").fetchall()
        assert c.execute("SELECT count(*) FROM skills_info").fetchone()==(2,)
    after=snapshot(path)
    assert run()["status"]=="idempotent_reuse" and snapshot(path)==after


def test_reject_mismatched_pins_and_cross_scope_skill_without_deleting(tmp_path,monkeypatch):
    root,path,art,run=fixture(tmp_path,monkeypatch)
    before=snapshot(path)
    art["source_review"]["2"]["source_pdf_sha256"]="c"*64
    with pytest.raises(ValueError,match="source_pin_mismatch"):run()
    assert snapshot(path)==before
    art["source_review"]["2"]["source_pdf_sha256"]="a"*64
    with sqlite3.connect(path) as c:
        c.execute("INSERT INTO skill_curriculum VALUES (?,?,?,?,?,?,?)",(SKILL,"vocational","B1",10,"1","1-1","other"))
    after=snapshot(path)
    with pytest.raises(ValueError,match="cross_scope_skill_id"):run()
    assert snapshot(path)==after
    with pytest.raises(ValueError,match="scratch_root_required"):
        mod._scratch_guard(root,path,None)


def test_answer_contract_invalid_projection_rejected():
    item={"grading_proposal":"objective","expected_answers":["3"],"answer_fields":[{"field_id":"p1","answer_type":"number","expected":"4"}]}
    with pytest.raises(ValueError,match="objective_projection_mismatch"):mod._validate_fields(item)


def test_failed_unpublished_tracker_retirement_is_scoped_and_rollback_safe(tmp_path,monkeypatch):
    root,path,art,run=fixture(tmp_path,monkeypatch)
    with sqlite3.connect(path) as c:
        c.execute("CREATE TABLE gencode_component_tracker(textbook_example_id INTEGER, skill_id TEXT, component_id TEXT, gencode_status TEXT)")
        c.executemany("INSERT INTO gencode_component_tracker VALUES (?,?,?,?)",[(1,SKILL,"src_1","failed"),(2,OTHER,"src_2","usable")])
        c.execute("CREATE TABLE b4_textbook_catalog_generator_sources(component_id TEXT,generator_skill TEXT)")
    before=snapshot(path)
    with pytest.raises(ValueError,match="injected_after_delete"):run(force_failure=True)
    assert snapshot(path)==before
    with sqlite3.connect(path) as c:c.execute("UPDATE gencode_component_tracker SET gencode_status='usable' WHERE textbook_example_id=1")
    active=snapshot(path)
    with pytest.raises(ValueError,match="existing_generator_or_catalog_links"):run()
    assert snapshot(path)==active
    with sqlite3.connect(path) as c:
        c.execute("UPDATE gencode_component_tracker SET gencode_status='failed' WHERE textbook_example_id=1")
        c.execute("INSERT INTO b4_textbook_catalog_generator_sources VALUES (?,?)",("src_1",SKILL))
    published=snapshot(path)
    with pytest.raises(ValueError,match="published_generator_catalog_reference"):run()
    assert snapshot(path)==published
    with sqlite3.connect(path) as c:c.execute("DELETE FROM b4_textbook_catalog_generator_sources")
    assert run()["deleted"]["gencode_component_tracker"]==1
    with sqlite3.connect(path) as c:assert c.execute("SELECT * FROM gencode_component_tracker").fetchall()==[(2,OTHER,"src_2","usable")]


@pytest.mark.parametrize("kind,value,accepted",[("scientific_notation","3.2*10^-4",True),("scientific_notation","32*10^-5",False),("power_notation","(-3)^4",True),("power_notation","-3^4",False),("unordered_choice_set",["A","D"],True),("unordered_choice_set",["A","A"],False),("fraction_notation","1/100",True),("fraction_notation","0.01",False),("decimal_notation","0.01",True),("decimal_notation","1/100",False)])
def test_exact_notation_review_contract(kind,value,accepted):
    item={"grading_proposal":"objective","expected_answers":[value],"answer_fields":[{"field_id":"p1","answer_type":kind,"expected":value}]}
    if accepted:mod._validate_fields(item)
    else:
        with pytest.raises(ValueError,match="invalid_field_expected"):mod._validate_fields(item)


def test_missing_optional_diagnostic_label_uses_exact_skill_paragraph(tmp_path,monkeypatch):
    root,path,art,run=fixture(tmp_path,monkeypatch)
    del art["source_review"]["2"]["diagnostic_concept"]
    assert run()["source_rows"]==1
    with sqlite3.connect(path) as c:
        raw=c.execute("SELECT notes FROM textbook_examples WHERE skill_id=?",(SKILL,)).fetchone()[0]
    note=json.loads(raw)
    assert note["skill_binding"]["diagnostic_concept"]=="concept"
    assert note["skill_binding"]["skill_id"]==SKILL


def test_factor_pair_prime_factorization_notation():
    for kind,value in [("factor_pair_list",[[1,12],[2,6],[3,4]]),("prime_factorization","2*11^2"),("prime_factorization","2*3*7*13"),("fixed_digit_string","0234")]:
        mod._validate_fields({"grading_proposal":"objective","expected_answers":[value],"answer_fields":[{"field_id":"x","answer_type":kind,"expected":value}]})
    for kind,value in [("factor_pair_list",[[1,12],[2,7]]),("prime_factorization","4*5"),("prime_factorization","3*2"),("fixed_digit_string",234)]:
        with pytest.raises(ValueError,match="invalid_field_expected"):
            mod._validate_fields({"grading_proposal":"objective","expected_answers":[value],"answer_fields":[{"field_id":"x","answer_type":kind,"expected":value}]})


@pytest.mark.parametrize("kind,value,ok",[("reduced_fraction","-3/8",True),("reduced_fraction","-36/96",False),("comparison_chain","-2 5/19<-1 2/3<-1 5/12",True),("comparison_chain","-2 5/19>-1 2/3",False),("comparison_chain","1/2<3/4<5/6",True)])
def test_fraction_representation_and_comparison_chain(kind,value,ok):
    item={"grading_proposal":"objective","expected_answers":[value],"answer_fields":[{"field_id":"x","answer_type":kind,"expected":value}]}
    if ok:mod._validate_fields(item)
    else:
        with pytest.raises(ValueError,match="invalid_field_expected"):mod._validate_fields(item)


@pytest.mark.parametrize("kind,value,ok",[("algebraic_shorthand","-3.2a+7",True),("algebraic_simplified","(2a+7)/9",True),("equation_expression","3x+1=8",True),("matching_expression_set",["3x","x/7"],True),("matching_expression_set",["3x","3x"],False),("algebraic_expression","(3x+2",False),("algebraic_expression","__import__('os')",False),("equation_expression","x==2",False)])
def test_algebraic_source_review_contract(kind,value,ok):
    item={"grading_proposal":"objective","expected_answers":[value],"answer_fields":[{"field_id":"x","answer_type":kind,"expected":value}]}
    if ok:mod._validate_fields(item)
    else:
        with pytest.raises(ValueError,match="invalid_field_expected"):mod._validate_fields(item)
