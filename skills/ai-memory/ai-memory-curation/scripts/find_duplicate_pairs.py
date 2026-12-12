#!/usr/bin/env python3
"""List candidate duplicate pairs among one project's curated pages.

Pages are compared by IDF-weighted word overlap (cosine) on body text. A pair
is a candidate, not a verdict: judge it, then read every cluster in full.
--states FILE writes {"a || b": {"A_path", "A", "B_path", "B"}} for judge_batch.
"""
import argparse
import itertools
import json
import math
import re
from collections import Counter, defaultdict

from _common import project_dir, read_pages

STOP = set(
    "that this with from have been were when then than which will would should could their there these those "
    "into also only such over under after before about because while where being between through using used use "
    "not are the and for you your has had can may might must".split()
)
TOKEN = re.compile(r"[a-z][a-z0-9_]{3,}")


def tokens(text, cap):
    text = re.sub(r"^---.*?---\n", "", text, flags=re.S)
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    return [w for w in TOKEN.findall(text[:cap].lower()) if w not in STOP]


def candidate_pairs(pages, cap, min_cos, max_posting=60):
    docs = {rel: Counter(tokens(text, cap)) for rel, text in pages.items()}
    df = Counter(w for counts in docs.values() for w in counts)
    n = len(docs)
    idf = {w: math.log(n / (1 + k)) for w, k in df.items()}
    vec = {rel: {w: (1 + math.log(c)) * idf[w] for w, c in counts.items() if idf[w] > 0.5} for rel, counts in docs.items()}
    norm = {rel: math.sqrt(sum(v * v for v in vv.values())) or 1.0 for rel, vv in vec.items()}
    postings = defaultdict(list)
    for rel, vv in vec.items():
        for w in vv:
            postings[w].append(rel)
    dots = defaultdict(float)
    for w, rels in postings.items():
        if len(rels) > max_posting:
            continue
        for a, b in itertools.combinations(sorted(rels), 2):
            dots[(a, b)] += vec[a][w] * vec[b][w]
    pairs = [(v / (norm[a] * norm[b]), a, b) for (a, b), v in dots.items()]
    return sorted((p for p in pairs if p[0] >= min_cos), reverse=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True)
    ap.add_argument("--workspace", default="default")
    ap.add_argument("--min-cos", type=float, default=0.28, help="candidate threshold (default 0.28)")
    ap.add_argument("--top", type=int, default=150, help="most similar pairs to keep (default 150)")
    ap.add_argument("--cap", type=int, default=3500, help="characters of each page compared and exported (default 3500)")
    ap.add_argument("--json", action="store_true", help="print [[cosine, a, b], ...] instead of a table")
    ap.add_argument("--states", metavar="FILE", help="write judge_batch states for the kept pairs")
    args = ap.parse_args()

    pages = read_pages(project_dir(args.project, args.workspace))
    pairs = candidate_pairs(pages, args.cap, args.min_cos)
    kept = pairs[: args.top]
    if args.states:
        states = {
            f"{a} || {b}": {"A_path": a, "A": pages[a][: args.cap], "B_path": b, "B": pages[b][: args.cap]}
            for _, a, b in kept
        }
        with open(args.states, "w", encoding="utf-8") as f:
            json.dump(states, f)
    if args.json:
        print(json.dumps([[round(c, 3), a, b] for c, a, b in kept]))
        return
    print(f"{len(pages)} curated pages, {len(pairs)} candidate pairs >= {args.min_cos}"
          f" ({sum(c >= 0.5 for c, _, _ in pairs)} >= 0.5, {sum(c >= 0.4 for c, _, _ in pairs)} >= 0.4),"
          f" showing {len(kept)}")
    for c, a, b in kept:
        print(f"{c:.2f}  {a}  |  {b}")


if __name__ == "__main__":
    main()
