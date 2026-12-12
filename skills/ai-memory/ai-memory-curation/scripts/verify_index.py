#!/usr/bin/env python3
"""Confirm edited pages are indexed with a vector at least as new as the page.

Each --path must have a latest page row that owns a vector created at or after
the row's updated_at (so the vector cannot predate the edit; the check does not
compare content). Each --gone path must have no latest row. Index timestamps
are microseconds. Not meaningful when embedding_provider is "none". Exit
status is 1 when any check fails.
"""
import argparse
import os
import sqlite3
import sys
import time

from _common import data_dir, project_id

LATEST = """
SELECT p.updated_at,
       (SELECT COUNT(*) FROM page_embeddings e WHERE e.page_id = p.id),
       (SELECT MAX(e.created_at) FROM page_embeddings e WHERE e.page_id = p.id)
FROM pages p
WHERE p.path = ? AND p.is_latest = 1 AND hex(p.project_id) = ?
ORDER BY p.updated_at DESC
"""
RECENT = "SELECT path FROM pages WHERE is_latest = 1 AND hex(project_id) = ? AND updated_at >= ? ORDER BY path"


def check(db, pid_hex, path):
    row = db.execute(LATEST, (path, pid_hex)).fetchone()
    if row is None:
        return "NO PAGE", None
    updated, vectors, newest = row
    if not vectors:
        return "NO VECTOR", None
    if newest < updated:
        return "STALE VECTOR", None
    return "OK", (newest - updated) / 1_000_000


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True)
    ap.add_argument("--workspace", default="default")
    ap.add_argument("--path", action="append", default=[], help="page that must be live with a fresh vector (repeatable)")
    ap.add_argument("--gone", action="append", default=[], help="page that must be deleted (repeatable)")
    ap.add_argument("--recent-minutes", type=float, help="also check every latest page updated in the last N minutes")
    ap.add_argument("--wait", type=float, default=10, help="seconds to keep retrying a missing or stale vector (default 10)")
    args = ap.parse_args()
    if not (args.path or args.gone or args.recent_minutes):
        ap.error("give --path, --gone or --recent-minutes")

    db = sqlite3.connect(f"file:{os.path.join(data_dir(), 'db', 'memory.sqlite')}?mode=ro", uri=True)
    pid_hex = project_id(args.project, args.workspace).replace("-", "").upper()
    paths = list(args.path)
    if args.recent_minutes:
        cut = int((time.time() - args.recent_minutes * 60) * 1_000_000)
        paths += [r[0] for r in db.execute(RECENT, (pid_hex, cut)) if r[0] not in paths]

    deadline = time.time() + args.wait
    failed = 0
    for path in paths:
        status, lag = check(db, pid_hex, path)
        while status in ("NO VECTOR", "STALE VECTOR") and time.time() < deadline:
            time.sleep(1)
            status, lag = check(db, pid_hex, path)
        failed += status != "OK"
        print(f"{status:13s} {path}" + (f"  (vector {lag:.1f}s after write)" if lag is not None else ""))
    for path in args.gone:
        live = db.execute("SELECT 1 FROM pages WHERE path = ? AND is_latest = 1 AND hex(project_id) = ?", (path, pid_hex)).fetchone()
        failed += bool(live)
        print(f"{'STILL LIVE' if live else 'GONE':13s} {path}")
    print(f"{len(paths) + len(args.gone)} checked, {failed} failed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
