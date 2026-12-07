#!/usr/bin/env python3
"""Body-level dedupe for pending proposals: embed proposal bodies and curated
pages with the configured embedding provider, scan cosine similarity, and emit
judge_batch-ready states for every flagged pair.

The lexical pass in find_duplicate_pairs.py is a shortlist; this is the body-level
one the skill requires. A pair at or above --min-cos (default 0.80) is a candidate,
not a verdict: read both sides in full before judging. Threshold guidance: the
configured model's floor for unrelated technical text runs ~0.68-0.72 (verify with
--selftest), so 0.75 over-flags; 0.80 matches the duplicates real curation passes
caught (0.80-0.96 observed).

Provider config is read from the server config.toml ([embedding_*] keys). The
sidecar/OpenAI-compatible endpoint is called directly; no server round trip.

Output modes:
  (default)   print flagged pairs: cosine, pending target, nearest curated page
  --states F  also write {key: {pending_path, pending, curated_path, curated}}
             for judge_batch, capped at --max-pairs
"""
import argparse
import json
import os
import sys
import tomllib
import urllib.request

from _common import project_dir, read_pages, run_cli

CAP = 6000


def embedding_config():
    cfg_path = os.path.join(
        os.path.expanduser(os.environ.get("AI_MEMORY_DATA_DIR", "~/.local/share/ai-memory")),
        "config.toml",
    )
    with open(cfg_path, "rb") as f:
        cfg = tomllib.load(f)
    base = cfg.get("embedding_base_url")
    model = cfg.get("embedding_model")
    if not base or not model:
        sys.exit("config.toml has no embedding_base_url/embedding_model; "
                 "this script needs the openai-compat sidecar configured")
    return base.rstrip("/"), model


def embed(base, model, texts):
    req = urllib.request.Request(
        f"{base}/v1/embeddings",
        data=json.dumps({"model": model, "input": texts}).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=180) as r:
        out = json.loads(r.read())
    vecs = out["data"]
    if len(vecs) != len(texts):
        sys.exit("embedding endpoint returned a different count than sent")
    return [d["embedding"] for d in vecs]


def norm(v):
    s = sum(x * x for x in v) ** 0.5 or 1.0
    return [x / s for x in v]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def pending_texts(project, workspace):
    """Map target_path -> body text for every pending proposal, via the CLI.

    Uses `pending-writes list --status pending --json`; when that count disagrees
    with the DB (it can omit recently staged rows), prefer the DB count via
    --expect and exit non-zero rather than deduping a stale set.
    """
    import subprocess
    r = subprocess.run(
        ["ai-memory", "pending-writes", "list", "--workspace", workspace,
         "--project", project, "--status", "pending", "--json"],
        capture_output=True, text=True,
    )
    if r.returncode != 0:
        sys.exit(f"pending-writes list failed: {r.stderr.strip()[:300]}")
    rows = json.loads(r.stdout)
    return {row["target_path"]: row["id"] for row in rows}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", help="project name (required unless --selftest)")
    ap.add_argument("--workspace", default="default")
    ap.add_argument("--min-cos", type=float, default=0.80, help="flag threshold (default 0.80)")
    ap.add_argument("--batch", type=int, default=10, help="embeddings per request (default 10)")
    ap.add_argument("--selftest", action="store_true", help="verify embedding plumbing with synthetic texts; no writes")
    ap.add_argument("--max-pairs", type=int, default=60, help="cap on flagged pairs written to --states")
    ap.add_argument("--expect", type=int, help="fail if the CLI pending count differs from this")
    ap.add_argument("--states", metavar="FILE")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    if args.selftest:
        selftest()
        return
    if not args.project:
        ap.error("--project is required unless --selftest")
    base, model = embedding_config()
    pdir = project_dir(args.project, args.workspace)
    curated = read_pages(pdir)

    pend = pending_texts(args.project, args.workspace)
    if args.expect is not None and len(pend) != args.expect:
        sys.exit(f"CLI pending count {len(pend)} != --expect {args.expect}; "
                 "re-dump from the DB (the scheduler may have staged rows mid-pass)")
    if not pend:
        print("no pending proposals")
        return

    bodies = {}
    for target, pid in pend.items():
        r = run_cli("pending-writes", "show", pid, "--workspace", args.workspace, "--project", args.project)
        text = r.stdout.split("--- body ---", 1)[-1].strip()
        if not text:
            print(f"warning: empty body for {target} (proposal id {pid})", file=sys.stderr)
            continue
        bodies[target] = text[:CAP]

    ckeys = sorted(curated)
    cvecs = [norm(v) for v in embed(base, model, [curated[k][:CAP] for k in ckeys])]
    pvecs = []
    pkeys = sorted(bodies)
    for i in range(0, len(pkeys), args.batch):
        pvecs.extend(norm(v) for v in embed(base, model, [bodies[k] for k in pkeys[i:i + args.batch]]))

    # Pending-vs-curated. A pending proposal whose target path already exists as
    # a curated page is an update proposal, not a duplicate: skip the same-path
    # pair (it would score ~0.99 and drown the real hits).
    flagged = []
    for pk, pv in zip(pkeys, pvecs):
        sims = [(dot(pv, cv), ck) for cv, ck in zip(cvecs, ckeys) if ck != pk]
        sims.sort(reverse=True)
        for s, ck in sims[:2]:
            if s >= args.min_cos:
                flagged.append((round(s, 3), pk, ck))
    flagged.sort(reverse=True)

    # Pending-vs-pending: two proposals covering the same fact.
    pv_pairs = []
    for i in range(len(pkeys)):
        for j in range(i + 1, len(pkeys)):
            s = dot(pvecs[i], pvecs[j])
            if s >= args.min_cos:
                pv_pairs.append((round(s, 3), pkeys[i], pkeys[j]))
    pv_pairs.sort(reverse=True)

    if args.json:
        print(json.dumps({"pending_vs_curated": flagged, "pending_vs_pending": pv_pairs}))
    else:
        print(f"{len(pkeys)} pending proposals vs {len(ckeys)} curated pages; "
              f"{len(flagged)} flagged pairs >= {args.min_cos}")
        for s, pk, ck in flagged:
            print(f"{s:.3f}  {pk}  |  {ck}")
        if pv_pairs:
            print(f"{len(pv_pairs)} pending-vs-pending pairs >= {args.min_cos}")
            for s, a, b in pv_pairs:
                print(f"{s:.3f}  {a}  |  {b}")

    if args.states:
        states = {}
        for s, pk, ck in flagged[: args.max_pairs]:
            key = f"{pk} || {ck}"
            states[key] = {
                "cosine": s,
                "pending_path": pk,
                "pending": bodies[pk],
                "curated_path": ck,
                "curated": curated[ck][:CAP],
            }
        for s, a, b in pv_pairs[: args.max_pairs]:
            key = f"{a} || {b}"
            states[key] = {
                "cosine": s,
                "pending_path": a,
                "pending": bodies[a],
                "curated_path": b,
                "curated": bodies[b],
            }
        with open(args.states, "w", encoding="utf-8") as f:
            json.dump(states, f)
        print(f"wrote {len(states)} judge states to {args.states}", file=sys.stderr)


def selftest():
    """Verify the embedding and similarity plumbing with synthetic texts.
    No server writes; safe to run any time."""
    base, model = embedding_config()
    a = embed(base, model, ["ripgrep exits 2 on unreadable files while JSON events stay valid"])[0]
    b = embed(base, model, ["ripgrep --json exits 2 on unreadable files while stdout events stay valid"])[0]
    c = embed(base, model, ["the macOS launchctl bootstrap of a disabled service fails with input/output error until the boot flag is cleared"])[0]
    near, far = dot(norm(a), norm(b)), dot(norm(a), norm(c))
    # This model's floor for any two technical sentences is ~0.7; the duplicate
    # margin is what matters, so the bands are set around the observed floor.
    print(f"near-duplicate cosine: {near:.3f} (expect > 0.85)")
    print(f"unrelated cosine:      {far:.3f} (expect < 0.75)")
    if near <= 0.85 or far >= 0.75 or near - far < 0.15:
        sys.exit("selftest FAILED: similarity plumbing is broken")
    print("selftest OK")


if __name__ == "__main__":
    main()