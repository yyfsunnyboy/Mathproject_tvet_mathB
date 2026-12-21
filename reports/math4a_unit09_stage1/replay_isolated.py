"""Isolated V3 no-write preview replay for Math4A unit 9 through /textbook_importer_v3."""
import hashlib
import io
import json
import os
import shutil
import sqlite3
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
TAG = sys.argv[1] if len(sys.argv) > 1 else "baseline"
OUT = Path(tempfile.gettempdir()) / "mathb-4a-u09-replay" / TAG
if OUT.exists():
    raise FileExistsError(OUT)
OUT.mkdir(parents=True)
SRC = Path(os.environ["MATH4A_U09_SOURCE_DIR"])
DB = OUT / "isolated.db"

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

# Start from a new, empty isolated database. The formal database and its backups are not opened.
sqlite3.connect(DB).close()

ENV_FILE = Path(os.environ["MATH4A_U09_ENV_FILE"]) if os.environ.get("MATH4A_U09_ENV_FILE") else None
if ENV_FILE is not None and ENV_FILE.is_file():
    for line in ENV_FILE.read_text(encoding="utf-8").splitlines():
        if line.strip().startswith(("GEMINI_API_KEY=", "GOOGLE_API_KEY=")):
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))

os.environ["MATHPROJECT_DATABASE_URI"] = "sqlite:///" + DB.as_posix()
os.environ["SEED_DB_ONLY"] = "1"
tmp = OUT / "tmp"
tmp.mkdir()
os.environ["TMP"] = os.environ["TEMP"] = os.environ["TMPDIR"] = str(tmp)
tempfile.tempdir = str(tmp)

import config
config.Config.SQLALCHEMY_DATABASE_URI = "sqlite:///" + DB.as_posix()
config.Config.UPLOAD_FOLDER = str(OUT / "uploads")

from app import create_app
from models import SkillCurriculum, SkillInfo, TextbookExample, User, db
import core.textbook_stage1_auto_review as review
import core.textbook_processor as processor

app = create_app(production=False)
app.config["TESTING"] = True
app.config["UPLOAD_FOLDER"] = str(OUT / "uploads")
app.config["WTF_CSRF_ENABLED"] = False

capture = {"rows": [], "review": None, "skill_map": None, "visual": None}
original_review = review.review_and_heal_rows
stage_roots = []

def snapshot_rows(rows):
    result = []
    for row in rows:
        try:
            notes = json.loads(row.notes or "{}")
        except ValueError:
            notes = {}
        assets = []
        for asset in notes.get("image_assets") or []:
            assets.append(dict(asset))
            rel = Path(str(asset.get("path") or ""))
            for root in list(tmp.glob("stage1_auto_*")) + [OUT, ROOT]:
                candidate = root / rel
                if rel.parts and candidate.is_file():
                    dest = OUT / "assets" / f"{row.id}_{candidate.name}"
                    dest.parent.mkdir(exist_ok=True)
                    shutil.copy2(candidate, dest)
                    break
        result.append({
            "id": row.id,
            "label": str(row.source_description or "").split(" [", 1)[0],
            "source_description": row.source_description,
            "skill_id": row.skill_id,
            "problem_type": row.problem_type,
            "problem_text": row.problem_text,
            "correct_answer": row.correct_answer,
            "detailed_solution": row.detailed_solution,
            "source_chapter": row.source_chapter,
            "source_section": row.source_section,
            "notes": notes,
        })
    return result

def wrapped_review(rows, **kwargs):
    capture["before"] = snapshot_rows(rows)
    result = original_review(rows, **kwargs)
    capture["rows"] = snapshot_rows(rows)
    capture["review"] = result
    return result

review.review_and_heal_rows = wrapped_review
original_map = processor.apply_general_high_source_skill_map

def wrapped_map(*args, **kwargs):
    capture["skill_map"] = original_map(*args, **kwargs)
    capture["scan_titles"] = [i.get("canonical_title") for i in (kwargs.get("scan") or {}).get("items") or []]
    return capture["skill_map"]

processor.apply_general_high_source_skill_map = wrapped_map

def db_state():
    with sqlite3.connect(f"file:{DB.as_posix()}?mode=ro", uri=True) as con:
        rows = con.execute(
            "select id, skill_id, source_description, problem_text, correct_answer, detailed_solution, notes "
            "from textbook_examples where source_curriculum='general' and source_volume='數學4A' "
            "and source_chapter='單元9 矩陣的運算' order by id"
        ).fetchall()
        count = con.execute("select count(*) from textbook_examples").fetchone()[0]
    return {"scope": rows, "all_count": count}

before_state = db_state()

with app.app_context():
    for sid, paragraph, idx in (
        ("gh_MatrixMeaningAndEquality", "甲.矩陣的意義與相等", 1),
        ("gh_MatrixMultiplication", "丙.矩陣的乘法", 2),
        ("gh_InverseOfSecondOrderMatrix", "丁.二階反方陣", 3),
        ("gh_MatrixAdditionSubtractionScalarMultiplication", "乙.矩陣的加法、減法與係數積", 4),
        ("gh_MatricesAndDataTables", "戊.矩陣與資料表格", 5),
    ):
        db.session.add(SkillInfo(skill_id=sid, skill_en_name=sid, skill_ch_name=paragraph.split(".",1)[-1], category="general", description="Isolated exact U09 taxonomy replay", gemini_prompt=""))
        db.session.flush()
        db.session.add(SkillCurriculum(skill_id=sid, curriculum="general", grade=11, volume="數學4A", chapter="單元9 矩陣的運算", section="9.矩陣的運算", paragraph=paragraph, display_order=idx, difficulty_level=1))
    admin = User(username="isolated_stage1_admin", password_hash="unused", role="admin")
    db.session.add(admin)
    db.session.commit()
    admin_id = str(admin.id)

client = app.test_client()
if admin_id:
    with client.session_transaction() as sess:
        sess["_user_id"] = admin_id
        sess["_fresh"] = True

def post(token=None):
    data = {
        "curriculum": "general",
        "publisher": "longteng",
        "grade": "11",
        "volume": "數學4A",
        "dry_run": "true",
        "textbook_docx[]": (io.BytesIO((SRC / "單元09_矩陣的運算.docx").read_bytes()), "單元09_矩陣的運算.docx"),
        "textbook_pdf[]": (io.BytesIO((SRC / "單元09_矩陣的運算.pdf").read_bytes()), "單元09_矩陣的運算.pdf"),
    }
    if token:
        data["general_replacement_token"] = token
    return client.post("/textbook_importer_v3", data=data, content_type="multipart/form-data")

response = post()
payload = response.get_json(silent=True) or {}
responses = [{"status": response.status_code, "json": payload}]
if response.status_code == 409 and payload.get("replacement_token"):
    response = post(payload["replacement_token"])
    payload = response.get_json(silent=True) or {}
    responses.append({"status": response.status_code, "json": payload})

status = None
task_id = payload.get("task_id")
if task_id:
    deadline = time.time() + 900
    while time.time() < deadline:
        status_response = client.get(f"/textbook_importer_v3/general_task/{task_id}")
        status = status_response.get_json(silent=True)
        state = (status or {}).get("state") or (status or {}).get("status")
        if state in {"completed", "failed", "error", "done"} or (status or {}).get("done"):
            break
        time.sleep(2)

after_state = db_state()
report = {
    "tag": TAG,
    "responses": responses,
    "status": status,
    "capture": capture,
    "isolated_db_scope_unchanged": before_state == after_state,
    "isolated_scope_count_before": len(before_state["scope"]),
    "isolated_scope_count_after": len(after_state["scope"]),
    "formal_db_accessed": False,
    "isolated_database_origin": "new empty SQLite database",
    "sources": {
        "docx_sha256": sha(SRC / "單元09_矩陣的運算.docx"),
        "pdf_sha256": sha(SRC / "單元09_矩陣的運算.pdf"),
    },
}
(OUT / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
gate = ((capture.get("review") or {}).get("gate") or {})
print(json.dumps({
    "out": str(OUT),
    "http": [r["status"] for r in responses],
    "response_errors": [r["json"].get("error") for r in responses],
    "task_state": (status or {}).get("state") or (status or {}).get("status"),
    "rows": len(capture["rows"]),
    "gate": gate.get("status"),
    "blocked": [(b.get("label"), b.get("reasons")) for b in gate.get("blocked") or []],
    "needs_review": [(b.get("label"), b.get("reasons")) for b in gate.get("needs_review") or []],
    "reasons": gate.get("reasons"),
    "issues": (capture.get("review") or {}).get("issues"),
    "isolated_db_scope_unchanged": report["isolated_db_scope_unchanged"],
    "formal_db_accessed": report["formal_db_accessed"],
}, ensure_ascii=False, indent=1))
