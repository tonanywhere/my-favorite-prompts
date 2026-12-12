#!/usr/bin/env python3
"""List curated pages that may be stale against a repository checkout.

A page is listed when it names a repo path that no longer exists in --repo
(a token with a "/" whose first component is a top-level entry of the repo),
or when it carries dated wording ("as of", "not yet", "unresolved", "currently",
a version pin like v1.4). A hit is a lead, not a verdict: a path may sit in an
evidence or history line on purpose. Pages under decisions/ and pinned pages are
marked "history".
"""
import argparse
import os
import re

from _common import project_dir, read_pages

PATH_TOKEN = re.compile(r"(?<![\w./~-])((?:[\w.-]+/)+[\w.-]*)")
DATED = re.compile(r"\bas of\b|\bnot yet\b|\bunresolved\b|\bcurrently\b|\bv\d+\.\d+(?:\.\d+)?\b", re.I)
FRONTMATTER = re.compile(r"\A---\n.*?\n---\n", re.S)
PINNED = re.compile(r"^pinned:\s*true\s*$", re.M)


def missing_paths(body, repo, roots):
    found = []
    for match in PATH_TOKEN.findall(body):
        token = match.rstrip("/.")
        if "/" in token and token.split("/", 1)[0] in roots and not os.path.exists(os.path.join(repo, token)):
            found.append(token)
    return sorted(set(found))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True)
    ap.add_argument("--workspace", default="default")
    ap.add_argument("--repo", required=True, help="checkout the pages describe")
    ap.add_argument("--no-dated", action="store_true", help="report missing paths only")
    args = ap.parse_args()

    repo = os.path.abspath(os.path.expanduser(args.repo))
    roots = {name for name in os.listdir(repo) if name != ".git"}
    pages = read_pages(project_dir(args.project, args.workspace))
    listed = 0
    for rel in sorted(pages):
        text = pages[rel]
        frontmatter = FRONTMATTER.match(text)
        body = text[frontmatter.end():] if frontmatter else text
        paths = missing_paths(body, repo, roots)
        dated = [] if args.no_dated else sorted({m.group(0).lower() for m in DATED.finditer(body)})
        if not paths and not dated:
            continue
        listed += 1
        history = rel.startswith("decisions/") or bool(frontmatter and PINNED.search(frontmatter.group(0)))
        print(rel + ("   (history: decisions/ or pinned)" if history else ""))
        if paths:
            print("  missing: " + ", ".join(paths))
        if dated:
            print("  dated: " + ", ".join(dated))
    print(f"{listed} of {len(pages)} curated pages listed against {repo}")


if __name__ == "__main__":
    main()
