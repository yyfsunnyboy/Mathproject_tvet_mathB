"""B4 release maintenance: validated, additive stage; explicit activate/rollback.

Run from repo root: python -m scripts.b4_catalog_release --help
The default is a dry run on a private in-memory SQLite copy. Set --apply and
provide a new --backup path only in a maintenance window with writers stopped.
Copy the reviewed assets to the served app root separately; never overwrite
existing assets with different contents. No legacy questions are deleted.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
from contextlib import closing
from pathlib import Path, PurePosixPath

from core.b4_textbook_catalog import stage_reviewed_catalog

SCOPE = ("vocational", "數學B4")
REVIEWED_COUNT = 313
LINK_COUNT = 37
ASSET_PREFIXES = tuple(PurePosixPath("static/question_assets/vocational/longteng") / book for book in ("數學B4", "math_B4"))


def read_db(path: Path):
    return sqlite3.connect(path.resolve(strict=True).as_uri() + "?mode=ro", uri=True)


def verify_rows(rows, asset_root: Path):
    if len(rows) != REVIEWED_COUNT:
        raise ValueError("incomplete reviewed B4 catalog")
    root = asset_root.resolve(strict=True)
    assets = set()
    for row in rows:
        for item in json.loads(row["notes"]).get("image_assets", []):
            raw_path = item["path"]
            rel = PurePosixPath(raw_path)
            prefix = next((p for p in ASSET_PREFIXES if rel.is_relative_to(p)), None)
            if prefix is None or ".." in rel.parts or "\\\\" in raw_path:
                raise ValueError("asset is outside the B4 asset directory")
            image = (root / rel).resolve(strict=True)
            if not image.is_relative_to(root / prefix) or hashlib.sha256(image.read_bytes()).hexdigest() != item["sha256"]:
                raise ValueError("reviewed B4 asset is missing or changed")
            assets.add(rel)
    if len(assets) != 31:
        raise ValueError("incomplete reviewed B4 asset set")


def switch(conn, action, version, asset_root):
    active = conn.execute(
        "SELECT version FROM b4_textbook_catalog_versions WHERE curriculum=? AND volume=? AND active=1", SCOPE
    ).fetchall()
    if action == "rollback":
        if active != [(version,)]:
            raise ValueError("refusing to roll back a different catalog")
        conn.execute("UPDATE b4_textbook_catalog_versions SET active=0 WHERE version=?", (version,))
        return
    if active:
        raise ValueError("an active catalog already exists; roll it back explicitly")
    rows = conn.execute(
        "SELECT t.* FROM b4_textbook_catalog_members m JOIN textbook_examples t ON t.id=m.textbook_example_id "
        "WHERE m.version=? AND t.source_curriculum=? AND t.source_volume=?", (version, *SCOPE)
    ).fetchall()
    expected = conn.execute("SELECT expected_rows FROM b4_textbook_catalog_versions "
                            "WHERE version=? AND curriculum=? AND volume=?", (version, *SCOPE)).fetchone()
    link_count = conn.execute("SELECT count(*) FROM b4_textbook_catalog_generator_sources WHERE version=?", (version,)).fetchone()
    if not expected or expected[0] != REVIEWED_COUNT or link_count[0] != LINK_COUNT:
        raise ValueError("catalog or reviewed generator crosswalk is incomplete")
    verify_rows(rows, asset_root)
    conn.execute("UPDATE b4_textbook_catalog_versions SET active=1 WHERE version=?", (version,))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("stage", "activate", "rollback"))
    parser.add_argument("--db", required=True, type=Path)
    parser.add_argument("--version", required=True)
    parser.add_argument("--source", type=Path, help="reviewed catalog-only SQLite (stage only)")
    parser.add_argument("--source-sha256", help="independently verified catalog SHA-256 (stage only)")
    parser.add_argument("--crosswalk", type=Path, help="private reviewed source crosswalk (stage only)")
    parser.add_argument("--crosswalk-sha256", help="independently verified crosswalk SHA-256 (stage only)")
    parser.add_argument("--asset-root", type=Path, required=True, help="deployed app root containing reviewed B4 assets")
    parser.add_argument("--apply", action="store_true", help="perform write in a maintenance window")
    parser.add_argument("--backup", type=Path, help="new private SQLite backup path, required with --apply")
    args = parser.parse_args(argv)
    target = args.db.resolve(strict=True)
    rows = None
    links = None
    if args.action == "stage":
        if not (args.source and args.source_sha256 and args.crosswalk and args.crosswalk_sha256):
            parser.error("stage needs the private --source and --crosswalk, with both SHA-256 values")
        source = args.source.resolve(strict=True)
        if source.samefile(target) or hashlib.sha256(source.read_bytes()).hexdigest() != args.source_sha256.lower():
            parser.error("source must be a separate, hash-verified reviewed catalog")
        if source.with_name(source.name + "-wal").exists():
            parser.error("reviewed source must be a closed, checkpointed SQLite file")
        with closing(read_db(source)) as src:
            src.row_factory = sqlite3.Row
            rows = [dict(row) for row in src.execute(
                "SELECT * FROM textbook_examples WHERE source_curriculum=? AND source_volume=?", SCOPE
            )]
        verify_rows(rows, args.asset_root)
        crosswalk = args.crosswalk.resolve(strict=True).read_bytes()
        if hashlib.sha256(crosswalk).hexdigest() != args.crosswalk_sha256.lower():
            raise ValueError("private crosswalk SHA-256 does not match")
        links = json.loads(crosswalk)["components"]
        if len(links) != LINK_COUNT:
            raise ValueError("wrong generator crosswalk count")

    if args.apply and not args.backup:
        parser.error("--apply requires --backup")

    def perform(conn):
        conn.row_factory = sqlite3.Row if args.action == "activate" else None
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("BEGIN IMMEDIATE")
        try:
            if args.action == "stage":
                stage_reviewed_catalog(conn, version=args.version, rows=rows, component_links=links)
            else:
                switch(conn, args.action, args.version, args.asset_root)
            if args.apply:
                conn.commit()
            else:
                conn.rollback()
        except BaseException:
            conn.rollback()
            raise

    with closing(read_db(target)) as reader, closing(sqlite3.connect(":memory:")) as shadow:
        reader.backup(shadow)
        if not args.apply:
            perform(shadow)
        else:
            # Exclusive file creation avoids clobbering an unrelated backup.
            with args.backup.open("xb"):
                pass
            with closing(sqlite3.connect(args.backup)) as backup:
                shadow.backup(backup)
                if backup.execute("PRAGMA quick_check").fetchall() != [("ok",)]:
                    raise ValueError("backup did not pass SQLite quick_check")
            with closing(sqlite3.connect(target)) as conn:
                perform(conn)
    print(f"B4 {args.action}: {'applied' if args.apply else 'dry-run passed'} ({args.version})")


if __name__ == "__main__":
    main()
