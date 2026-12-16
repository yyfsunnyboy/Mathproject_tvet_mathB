
"""Prepare a scratch-only Math 2 source catalog using the reviewed backfill manifests."""
from contextlib import closing
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory, gettempdir
import argparse
import json
import re
import sqlite3

from rehearse_late_units import CHAPTERS, MANIFEST, append_practices, insert_only_missing, validate_answers

ROOT = Path(__file__).resolve().parents[2]
PROFILE = ROOT / 'configs/general_high_math2_late_isolated_preview.json'
REF = 'late_unit_textbook_review_only'
EXPECTED = {10: 11, 11: 19, 12: 18}

def worksheet_key(label):
    match = re.fullmatch(r'(?:\d+\s*)?習題\s*(?:(觀念澄清|基礎題|進階題)\s*)?(\d+|\(\d+\))?(?:\(\d+\))?', label)
    if not match:
        return None
    kind, number = match.groups()
    return (0 if kind == '觀念澄清' else 1, int((number or '0').strip('()')))

def record(r):
    return dict(example=r['id'], skill=r['skill_id'], source_label=r['source_description'],
                source_sha256=sha256(r['problem_text'].encode()).hexdigest())

def seed(source, destination):
    if not destination.name.startswith('math2-late-preview-') or destination.exists():
        raise ValueError('Destination must be a fresh math2-late-preview-* scratch database')
    with closing(sqlite3.connect(source.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as src, closing(sqlite3.connect(destination)) as db:
        db.execute(src.execute("SELECT sql FROM sqlite_master WHERE name='textbook_examples'").fetchone()[0])
        rows=src.execute("SELECT * FROM textbook_examples WHERE source_volume=? AND source_curriculum=? AND source_chapter IN (?,?,?)",
                         ('數學2','general',*CHAPTERS.values())).fetchall()
        assert len(rows)==89
        db.executemany('INSERT INTO textbook_examples VALUES ('+','.join('?' for _ in rows[0])+')', rows)
        worksheet=json.loads(MANIFEST.read_text(encoding='utf-8'))
        validate_answers(worksheet['worksheet'])
        for unit in CHAPTERS:
            for number,row_id in append_practices(db,unit).items():
                db.execute('UPDATE textbook_examples SET id=? WHERE id=?',(2100000+100*unit+number,row_id))
        for number,row_id in insert_only_missing(db,worksheet):
            db.execute('UPDATE textbook_examples SET id=? WHERE id=?',(2101150+number,row_id))
        assert db.execute('SELECT count(*) FROM textbook_examples').fetchone()[0]==127
        db.commit()
        db.row_factory=sqlite3.Row
        units=[]
        for unit,ch in CHAPTERS.items():
            result=db.execute('SELECT * FROM textbook_examples WHERE source_chapter=? ORDER BY id',(ch,)).fetchall()
            groups={}
            for row in result:
                if (key:=worksheet_key(row['source_description'])) is not None:
                    if unit == 12 and key[0] == 0:
                        key = (0, 0)  # textbook's five statements make one question
                    groups.setdefault(key,[]).append(row)
            assert len(groups)==EXPECTED[unit],(unit,groups.keys())
            slots=[]
            for group_key, group in sorted(groups.items()):
                row,*others=group
                slot=record(row)
                slot['reference_only']=REF
                if others:
                    slot['aliases']=[record(other) for other in others]
                if unit == 12 and group_key == (0, 0):
                    assert [g['id'] for g in group] == [1593, 1600, 1601, 1614, 1615]
                    slot['group_prompt'] = '判斷下列敘述是否正確。'
                if any(re.search(r'如右圖|利用右圖|右圖|下圖|如圖|[圖图][（(][a-d]|\\[圖片\\]',g['problem_text']) for g in group):
                    slot['requires_source_image']=True
                slots.append(slot)
            units.append(dict(curriculum='general',volume='數學2',unit=ch,publisher='longteng',status='released',
                chapter_only=True,skills={r['skill_id']:{'reference_only_skill':True} for r in result},
                worksheet=slots,reference_only=[dict(example=s['example'],skill=s['skill'],reason=REF) for s in slots]))
        for u in units:
            in_class=[]
            for r in db.execute("SELECT * FROM textbook_examples WHERE source_chapter=? AND id>=2101000 AND source_description LIKE '隨堂練習%' ORDER BY id",(u["unit"],)):
                item=record(r)
                note=json.loads(r["notes"])["source"]
                item["requires_source_image"]=bool(re.search(r'右圖|左圖|下圖|上圖|如圖|附圖|\[圖片\]|圖示',r["problem_text"]))
                if item["example"]==2101209:
                    item["requires_source_image"]=True
                    item["figure_sha256"]=note["figure"]["content_sha256"]
                item["solution_sha256"]=sha256(str(r["detailed_solution"] or "").encode()).hexdigest()
                in_class.append(item)
            u["in_class"]=in_class
        return dict(schema=1,units=units)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--emit-profile', action='store_true')
    parser.add_argument('--keep-temp-catalog', type=Path, help='Fresh math2-late-preview-*.db inside the OS temp directory only')
    args=parser.parse_args()
    if args.keep_temp_catalog:
        scratch = args.keep_temp_catalog.resolve()
        if not scratch.is_relative_to(Path(gettempdir()).resolve()) or scratch.suffix != ".db":
            parser.error("scratch catalog must be a fresh math2-late-preview-*.db inside the OS temp directory")
        profile = seed(args.source, scratch)
    else:
        with TemporaryDirectory(prefix='math2-late-profile-') as tmp:
            profile=seed(args.source,Path(tmp)/'math2-late-preview-catalog.db')
    if args.emit_profile:
        PROFILE.write_text(json.dumps(profile,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    else:
        assert profile==json.loads(PROFILE.read_text(encoding='utf8'))
    print({u['unit']:len(u['worksheet']) for u in profile['units']})
