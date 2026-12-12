#!/usr/bin/env python3
"""Approve and reject a project's pending proposals from two list files.

The approve file holds one proposal per line, as its target_path or its id (use
the id when two proposals target the same path); blank lines and # comments are
ignored. The reject file holds `entry<TAB>reason` per line: the reason is
required because it feeds the scheduler's rejection fingerprints, and the plan
is refused without it. Together the lists must cover every pending proposal
exactly once, otherwise nothing is touched. Dry run unless --apply. Rejecting
discards the proposal, so apply only what the user approved. Exit status is 2
for a bad plan and 1 when a call failed.
"""
import argparse
import json
import sys

from _common import run_cli


def read_list(path):
    if not path:
        return []
    with open(path, encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip() and not line.lstrip().startswith("#")]


def read_reject_list(path):
    """[(entry, reason)] from `entry<TAB>reason` lines; a line without a tab gets an empty reason (refused later)."""
    if not path:
        return []
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            entry, sep, reason = line.partition("\t")
            out.append((entry.strip(), reason.strip() if sep else ""))
    return out


def listing(project, workspace, status):
    r = run_cli("pending-writes", "list", "--workspace", workspace, "--project", project,
                "--status", status, "--json", "--limit", "5000")
    if r.returncode:
        sys.exit(f"pending-writes list failed: {r.stderr.strip()[-300:]}")
    return json.loads(r.stdout)


def resolve(entries, pending):
    by_id = {p["id"]: p for p in pending}
    by_path = {}
    for p in pending:
        by_path.setdefault(p["target_path"], []).append(p)
    ids, problems = [], []
    for entry in entries:
        if entry in by_id:
            ids.append(entry)
        elif len(by_path.get(entry, [])) == 1:
            ids.append(by_path[entry][0]["id"])
        elif entry in by_path:
            problems.append(f"{entry}: several pending proposals target this path, use an id")
        else:
            problems.append(f"{entry}: not pending")
    return ids, problems


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True)
    ap.add_argument("--workspace", default="default")
    ap.add_argument("--approve", metavar="FILE")
    ap.add_argument("--reject", metavar="FILE")
    ap.add_argument("--apply", action="store_true", help="make the calls (default: print the plan)")
    args = ap.parse_args()

    pending = listing(args.project, args.workspace, "pending")
    approve, bad1 = resolve(read_list(args.approve), pending)
    reject_entries = read_reject_list(args.reject)
    reject, bad2 = resolve([e for e, _ in reject_entries], pending)
    problems = bad1 + bad2
    problems += [f"reject line missing <TAB>reason: {e}" for e, r in reject_entries if not r]
    problems += [f"{i}: in both lists" for i in sorted(set(approve) & set(reject))]
    problems += [f"{p['target_path']} ({p['id']}): pending but in neither list"
                 for p in pending if p["id"] not in set(approve) | set(reject)]
    if problems:
        print("plan rejected, nothing changed:")
        print("\n".join(f"  {p}" for p in problems))
        sys.exit(2)

    reason_by_id = {rid: r for (e, r), rid in zip(reject_entries, reject)}

    paths = {p["id"]: p["target_path"] for p in pending}
    print(f"{len(approve)} approve, {len(reject)} reject")
    if not args.apply:
        for action, ids in (("approve", approve), ("reject", reject)):
            for i in ids:
                extra = f"  — {reason_by_id[i][:70]}" if action == "reject" else ""
                print(f"  {action:7s} {paths[i]}{extra}")
        print("dry run: add --apply to make these calls")
        return

    failed = 0
    for action, ids in (("approve", approve), ("reject", reject)):
        for i in ids:
            cmd = ["pending-writes", action, i, "--workspace", args.workspace, "--project", args.project]
            if action == "reject":
                cmd += ["--reason", reason_by_id[i]]
            r = run_cli(*cmd)
            if r.returncode or "✓" not in r.stdout + r.stderr:
                failed += 1
                print(f"FAILED {action} {paths[i]}: {(r.stderr or r.stdout).strip()[-200:]}")
    counts = {s: len(listing(args.project, args.workspace, s)) for s in ("pending", "approved", "rejected")}
    print(f"done, {failed} failed; now pending={counts['pending']} approved={counts['approved']} (list caps at 200) rejected={counts['rejected']}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
