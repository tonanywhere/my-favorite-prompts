"""Helpers shared by the curation scripts: project lookup and page loading."""
import glob
import os
import re
import subprocess
import sys

SKIP_PREFIXES = ("sessions/", "_pending/", "_lint/", "profile/")
MONTHLY_LOG = re.compile(r"log-\d{4}-\d{2}\.md")


def data_dir():
    return os.path.expanduser(os.environ.get("AI_MEMORY_DATA_DIR", "~/.local/share/ai-memory"))


def run_cli(*args):
    return subprocess.run(["ai-memory", *args], capture_output=True, text=True)


def project_id(name, workspace="default"):
    for line in run_cli("list-projects").stdout.splitlines()[1:]:
        cols = line.split()
        if len(cols) >= 3 and cols[0] == workspace and cols[1] == name:
            return cols[2]
    sys.exit(f"unknown project {workspace}/{name}")


def project_dir(name, workspace="default"):
    found = glob.glob(os.path.join(data_dir(), "wiki", "*", project_id(name, workspace)))
    if not found:
        sys.exit(f"no wiki directory for {workspace}/{name}")
    return found[0]


def read_pages(pdir, curated_only=True):
    """Map relative path to text. Curated pages exclude sessions, proposals, lint, profile and monthly logs."""
    pages = {}
    for path in glob.glob(os.path.join(pdir, "**", "*.md"), recursive=True):
        rel = os.path.relpath(path, pdir)
        if rel.startswith("_pending/") or rel.endswith("_meta.md"):
            continue
        if curated_only and (rel.startswith(SKIP_PREFIXES) or MONTHLY_LOG.fullmatch(rel)):
            continue
        with open(path, encoding="utf-8", errors="replace") as f:
            pages[rel] = f.read()
    return pages
