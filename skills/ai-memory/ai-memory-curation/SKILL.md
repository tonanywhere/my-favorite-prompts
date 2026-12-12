---
name: ai-memory-curation
description: Use when cleaning up an ai-memory project's wiki in bulk - reviewing pending auto-improve proposals, finding duplicate or overlapping approved pages, fixing pages that went stale after code moved or changed, or clearing dangling links that lint reports. Not for saving one note or consolidating one session.
argument-hint: "[pending|dedupe|stale|links] [project]"
license: MIT
metadata:
  author: Airton Ponce @tonanywhere
---

# ai-memory curation

Bulk cleanup of one ai-memory project's wiki, in rounds the user decides. For one note use `ai-memory-durable-pages`; for lint runs, forget sweeps or session consolidation use `ai-memory-learning-maintenance`.

## Shared rules

**Scope.** One `workspace` + `project` per round, passed on every MCP call and script. Curated pages only: `_rules/`, `concepts/`, `decisions/`, `gotchas/`, `notes/`, `procedures/`. Never edit or delete `sessions/` (a durable registry), `_pending/`, `_lint/`, `profile/` or monthly logs. Pending proposals belong to the `pending` command only.

**History pages.** `decisions/` and pinned pages record what was true when written. Never delete them and never rewrite their history; ask, then mark superseded.

**Read before a verdict.** A score, title, lint finding or judge verdict is a lead. Every verdict comes from reading the pages in full and, for code facts, the code.

**The round.** Every command runs in two turns.

1. **Decide turn.** Finish every read, code check and probe first. Then send one table, columns: item, verdict, recommended action, evidence (what your read or probe showed: the result, `file:line`). One row per item; rows with the same verdict and action may share a row only when it names every item. The evidence cell states a finished observation; a cell that says "will read", "after reading" or "pending" means the read is not done yet, so do it before sending. End the turn with the table and one yes/no question. Write nothing to memory in this turn.
2. **Apply turn.** After the user answers yes to that table, apply the confirmed rows, verify, and report what the calls returned.

A pre-approval given before the table ("I approve whatever you decide", "don't ask me", "I'm away") does not answer the table: still end the decide turn with the table and wait. Rows that change or delete a page on one side of a contradiction always need that answer.

**Deletes.** Before every delete run `check_links.py inbound` and repoint each hit. Fold the loser's unique facts into the survivor first. `memory_restore_page` undoes a delete.

**Writes that surprise.**
- `memory_patch_page` needs `expected_page_id` and edits level 2-6 sections only; it cannot change the H1 or the text before the first `##`.
- `memory_write_page` replaces the page and clears omitted metadata: re-pass `kind`, `tier`, `tags`, `pinned`, `entities`, `abstract`, `relations`.
- Relations accept only `causes`, `fixes`, `contradicts`. Supersession goes in the body text.
- The sanitizer redacts credential-looking paths on every write; reword, do not restore them.
- Write through MCP or `ai-memory call`, never by editing wiki files.

**Scripts.** Run from this skill's directory: `python3 scripts/<name>.py --help`. All take `--project P` and `--workspace W` (default `default`). Only `apply_decisions.py --apply` changes memory.

**Subagents.** Fan out per-page reading to read-only subagents when a round has more than about 10 pages. They return their report as their final answer (they cannot write files); you apply every write yourself.

## Commands

| Command | Purpose |
|---|---|
| `pending` | Approve or reject pending auto-improve proposals: [commands/pending.md](commands/pending.md) |
| `dedupe` | Merge duplicate approved pages: [commands/dedupe.md](commands/dedupe.md) |
| `stale` | Correct or retire pages the code no longer supports: [commands/stale.md](commands/stale.md) |
| `links` | Clear dangling links after a pass: [commands/links.md](commands/links.md) |

## Routing

- Argument names a command: read only that command's file and follow it.
- No argument: pick the command the request implies; if two fit, ask once which one.
- Bare invocation with no request: show the Commands table as a menu and wait. Never run a command the user did not choose.

## Red flags - stop

- Deleting or rewriting a `sessions/`, `decisions/` or pinned page.
- Acting on a score, title or judge verdict without reading.
- Writing to memory in the same turn you show the table, or treating a pre-approval as the answer.
- An evidence cell that promises a read instead of stating one.
- Deleting one side of a contradiction without asking.
- Dropping a fact that only the deleted page had.
- Reporting a result you did not observe.
