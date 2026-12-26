"""Verified 2-down chapter 3 legacy alias must not widen scope."""
import sqlite3
from core.junior_kangxuan_reviewed_import import _scope,_target_source_scope,old_scope_fingerprint

def test_exact_alias_scope_and_fingerprint():
    c=sqlite3.connect(":memory:")
    c.execute("CREATE TABLE skill_curriculum(skill_id TEXT,curriculum TEXT,volume TEXT,grade INT,chapter TEXT,section TEXT,paragraph TEXT)")
    c.execute("CREATE TABLE textbook_examples(id INT,skill_id TEXT,source_curriculum TEXT,source_volume TEXT,source_chapter TEXT,source_section TEXT,notes TEXT)")
    sid="jh_數學2下_AngleClassificationAndRelationships"; scope=("junior_high","數學2下","3 三角形的基本性質","3-1 三角形與多邊形的內角與外角")
    c.execute("INSERT INTO skill_curriculum VALUES(?,?,?,?,?,?,?)",(sid,scope[0],scope[1],8,scope[2],scope[3],"角的分類"))
    data=[(1,sid,*scope,"canonical"),(2,sid,scope[0],scope[1],"單元3 三角形的基本性質",scope[3],"alias"),(3,"other",scope[0],"數學3下","單元3 三角形的基本性質",scope[3],"other volume"),(4,"other",scope[0],scope[1],"單元3 三角形的基本性質","3-2 尺規作圖","other section"),(5,"other","general",scope[1],"單元3 三角形的基本性質",scope[3],"other curriculum")]
    c.executemany("INSERT INTO textbook_examples VALUES(?,?,?,?,?,?,?)",data)
    exact,skills=_scope(c,"數學2下",8,"3-1");assert exact==scope
    q,args=_target_source_scope(exact);assert [x[0] for x in c.execute(f"SELECT id FROM textbook_examples WHERE {q} ORDER BY id",args)]==[1,2]
    old=old_scope_fingerprint(c,scope,skills);c.execute("UPDATE textbook_examples SET notes='changed unrelated' WHERE id=3");assert old_scope_fingerprint(c,scope,skills)==old
    c.execute("UPDATE textbook_examples SET notes='changed alias' WHERE id=2");assert old_scope_fingerprint(c,scope,skills)!=old
    c.execute(f"DELETE FROM textbook_examples WHERE {q}",args);assert [x[0] for x in c.execute("SELECT id FROM textbook_examples ORDER BY id")]==[3,4,5]
