"""Read-only post-deployment gate for published junior-high curricula."""
from pathlib import Path
import sys
import os

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from dotenv import dotenv_values
from flask import Flask
from sqlalchemy import event
from models import db, TextbookExample
from core import junior_kangxuan_11_runtime as runtime


def main():
    # Must survive a fresh production process, not merely the caller's environment.
    settings = dotenv_values(ROOT / '.env')
    if settings.get('MATHPROJECT_JUNIOR_REVIEWED_READ') != '1':
        raise SystemExit('FAIL: persistent production junior read setting is missing')
    database = ROOT / 'instance' / 'kumon_math.db'
    if not database.is_file():
        raise SystemExit('FAIL: production database missing')
    expected_uri = 'sqlite:///' + database.as_posix()
    configured = settings.get('MATHPROJECT_DATABASE_URI') or os.environ.get('MATHPROJECT_DATABASE_URI')
    if configured and configured.replace('\\', '/') != expected_uri:
        raise SystemExit('FAIL: unexpected production database configuration')
    app = Flask(__name__, root_path=str(ROOT))
    app.config.update(SQLALCHEMY_DATABASE_URI=expected_uri,
                      JUNIOR_REVIEWED_PRODUCTION_READ_ENABLED=True,
                      MATHPROJECT_ENV='production')
    db.init_app(app)
    with app.test_request_context('/'):
        @event.listens_for(db.engine, 'connect')
        def query_only(connection, record):
            connection.execute('PRAGMA query_only=ON')
        scopes = db.session.query(TextbookExample.source_volume, TextbookExample.source_chapter,
                                  TextbookExample.source_section).filter_by(source_curriculum='junior_high').distinct().all()
        chapters = {(v, c) for v, c, _ in scopes}
        volumes = {v for v, _, _ in scopes}
        missing_sections = [(v, c, s) for v, c, s in scopes if not runtime.worksheet_scope(v, c, s)[1]]
        missing_chapters = [(v, c) for v, c in chapters if not runtime.worksheet_scope(v, c)[1]]
        print(f'volumes={len(volumes)} sections={len(scopes)} chapters={len(chapters)}')
        if len(volumes) != 6 or len(scopes) < 58 or len(chapters) < 24 or missing_sections or missing_chapters:
            raise SystemExit(f'FAIL: missing_sections={missing_sections!r}; missing_chapters={missing_chapters!r}')
        if len(runtime.workbook_chapter_slots()) != 29:
            raise SystemExit('FAIL: released first-chapter workbook must contain 29 ordered positions')
        if not {'basic','advanced','assessment'} <= {r['stage'] for r in runtime.card_catalog(runtime.SKILLS[0]).values() if r['graded']}:
            raise SystemExit('FAIL: first-chapter skill stages not resolved')
        print('PASS: all junior chapter and section entry points, first workbook and skill stages')
        print('Also verify public authenticated dashboard links and actual assessment page after restart.')


if __name__ == '__main__':
    main()
