#!/usr/bin/env python3
"""Check page references inside one project's wiki.

  inbound PATH...   pages that mention each PATH, as a [[wikilink]] or as path
                    text (concepts/x.md), to repoint before deleting it.
                    Session pages are a registry and are listed separately.
  dangling          references in curated pages that resolve to no page:
                    [[wikilinks]] and page paths written as text. Provenance
                    headings ("## Additional details (folded ...") are skipped:
                    they name pages that were folded away on purpose.

Page paths as text are recognised under _rules, _slots, concepts, decisions,
gotchas, notes and procedures. Links that name another project (project:path)
are skipped. Markdown links are not checked.
"""
import argparse
import re

from _common import project_dir, read_pages

LINK = re.compile(r"\[\[([^\]]+)\]\]")
PATH_SHAPED = re.compile(r"[\w.\-/]+")
FOLD_HEADING = re.compile(r"^## Additional details \(folded .*$", re.M)
PATH_TEXT = re.compile(
    r"(?<![\w/\-])((?:_rules|_slots|concepts|decisions|gotchas|notes|procedures)/[\w.\-/]*\w)\.md(?!\w)"
)


def target(raw):
    t = raw.split("|")[0].split("#")[0].strip()
    if ":" in t or not PATH_SHAPED.fullmatch(t):
        return None
    return t[:-3] if t.endswith(".md") else t


def links(text):
    return [t for t in (target(m) for m in LINK.findall(text)) if t]


def resolves(t, stems):
    return t in stems or any(s.endswith("/" + t) for s in stems)


def mentions(text, stem):
    names = {stem, stem.rsplit("/", 1)[-1]}
    return bool(names & set(links(text))) or stem in PATH_TEXT.findall(text)


def inbound(pages, paths):
    for path in paths:
        stem = path[:-3] if path.endswith(".md") else path
        hits = sorted(rel for rel, text in pages.items() if rel != path and mentions(text, stem))
        print(path)
        for rel in hits:
            print(f"  {rel}" + ("   (session registry: do not edit)" if rel.startswith("sessions/") else ""))
        if not hits:
            print("  (none)")


def dangling(pages, curated):
    stems = {rel[:-3] for rel in pages}
    bad = wikilinks = path_refs = 0
    for rel in sorted(curated):
        text = FOLD_HEADING.sub("", curated[rel])
        wiki, text_paths = links(text), PATH_TEXT.findall(text)
        wikilinks += len(wiki)
        path_refs += len(text_paths)
        for t in dict.fromkeys(wiki + text_paths):
            if not resolves(t, stems):
                bad += 1
                print(f"{rel} -> " + (f"[[{t}]]" if t in wiki else f"{t}.md (path text)"))
    print(f"{bad} dangling among {wikilinks} wikilinks and {path_refs} path references in {len(curated)} curated pages")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--project", required=True)
    ap.add_argument("--workspace", default="default")
    sub = ap.add_subparsers(dest="mode", required=True)
    sub.add_parser("dangling")
    inb = sub.add_parser("inbound")
    inb.add_argument("paths", nargs="+")
    args = ap.parse_args()

    pdir = project_dir(args.project, args.workspace)
    everything = read_pages(pdir, curated_only=False)
    if args.mode == "inbound":
        inbound(everything, args.paths)
    else:
        dangling(everything, read_pages(pdir))


if __name__ == "__main__":
    main()
