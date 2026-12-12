---
name: ai-memory-curation-pass
description: Review pending ai-memory auto-improve proposals and deduplicate approved wiki pages across projects, in rounds the user approves. Use for memory cleanup passes, not for saving one note or consolidating one session.
license: MIT
metadata:
  author: Airton Ponce @tonanywhere
---

# ai-memory curation pass

Bulk review of pending proposals and approved pages, with the user deciding each round. For one note use `ai-memory-durable-pages`; for lint, forget sweeps or session consolidation use `ai-memory-learning-maintenance`.

## Round

1. Fix the rubric first: the questions, the labels, and the rule for what you will read yourself. Only then load the items.
2. The judge sweep is the first investigation of what gets added and what does not: judge in bulk at about 20 or more candidate pairs or proposals (`judge_batch`, signature in `xd://eval/judge`); read fewer directly. Manual reading is bounded to what the judge cannot decide — flagged exceptions, conflicts, and merge/patch candidates; never bulk-read the approve side. In a project of about 30 pages or fewer, read every page: the pair score is a shortlist, not a filter. Read what the rubric flags, plus what it cannot see (below). When a jevify notice is present in the turn, its workflow governs the bulk-classification phase and supersedes this step's read-directly thresholds.
3. Present one unit per round (one project's pending list, or one duplicate cluster): a short table (item, what it is, verdict), your recommended default, one yes/no. If nothing needs changing, say so and ask nothing. Batch units only when the user asks.
4. Apply only what was approved, then recount and verify.

Every call passes `workspace` and `project` explicitly.

## Scripts

Run `python3 scripts/<name>.py --help` from this skill's directory. All take `--project P` and `--workspace W` (default `default`). Only `apply_decisions.py --apply` changes memory.

- `find_duplicate_pairs.py --project P [--states FILE]`: candidate duplicate pairs; `--states` writes the pair states for `judge_batch`.
- `check_links.py --project P inbound PATH...` or `dangling`: pages that mention PATH, as a wikilink or as path text; references that resolve to no page.
- `find_duplicate_proposals.py --project P [--states FILE] [--expect N]`: body-level dedupe — embeds pending proposal bodies and curated pages with the configured embedding provider, flags pairs at cosine >= 0.80 (pending-vs-curated and pending-vs-pending; same-path update proposals are skipped), and writes judge_batch states. Run `--selftest` first after any provider or model change: it verifies the similarity plumbing with synthetic texts and prints the model's unrelated-text floor, which is what the threshold must sit above.
- `apply_decisions.py --project P --approve FILE --reject FILE`: approve lines are one target path or id each; reject lines are `id<TAB>reason` and the plan is refused without the reason — rejection reasons feed the scheduler's fingerprint feedback, so never let the CLI default stand in for one. Refuses unless every pending proposal is in exactly one list; dry run until `--apply`. Re-run the dump before `--apply` if any time has passed: the pending set grows while you work.
- `verify_index.py --project P --path X --gone Y`: X is live with a vector newer than its write; Y is deleted.

## Pending proposals

The scheduler stages proposals per project: the project you were invoked in can hold 0 pending while sibling projects hold the queue. Before declaring an empty round, find where pending actually lives (group `auto_improve_proposals` by project for status='pending' in the DB; `pending-writes list` is per-project). Work on one project at a time: each group is its own round — judge, present, get the user's yes/no, apply — before the next group starts. One `judge_batch` call may span several groups' states (the judge sweep is the cheap part); merging rounds, decisions, or applies across projects happens only when the user asks.

`ai-memory pending-writes list|show|diff --workspace W --project P`; list with `--status pending --json`. A list returns at most 200 rows even with a status filter, so a large `approved` count reads as 200; a pending count under 200 is exact.

Re-count pending immediately before applying; the scheduler stages new proposals mid-pass, so re-dump and re-judge any late arrivals in the same run. `pending-writes list --json` can omit recently staged rows — when its count disagrees with `auto_improve_proposals` (status='pending'), trust the DB.

Reject duplicates of an approved page or of another pending proposal, restated skill or tool documentation, dated or version-pinned state, and session narrative. The judge sees only what you give it, so include the other pending titles to catch pending-vs-pending copies. Approving writes a page and rejecting discards the proposal: ask before either.

Build proposal judge states carefully: key by full proposal id (UUIDv7 prefixes collide within the same millisecond), group by project name from the DB (not workspace), cap body and each sibling title, and keep concurrency low (~4) for a local judge — high fan-out with large states times out.

Dedupe proposals at body level, not just titles: run `find_duplicate_proposals.py` (embeds proposal bodies and curated pages with the configured provider, flags cosine >= 0.80; verify the plumbing with `--selftest` after any model change). Read every flagged proposal and its nearest page in full before judging — below about 10 flagged pairs read all of them; above that, read the top decile plus any pair whose topic looks adjacent regardless of score, and say in the round table which pairs you did not read. Title similarity alone misses same-fact-different-title duplicates. Treat judge verdicts as a shortlist: a local judge skewed to "approve" has been observed passing duplicates, dated state, and generic tool docs, so every reject needs your own reading, and an "approve" verdict is never evidence against a duplicate.

## Duplicate and stale pages

Candidates come per project, since one path can exist in two projects. Judge each pair as duplicate, subset, overlap, complementary, contradictory or unrelated, plus the better keeper. Skip `sessions/`, `_pending/`, `_lint/`, `profile/` and monthly logs.

For each cluster read every page in full. Keep both when the pages answer different questions (symptom and cause, concept and gotcha). Otherwise fold the loser's unique facts into the keeper as an "Additional details (folded <date> from <path>)" section, repoint inbound links, then delete the loser; `memory_restore_page` brings it back. When two pages contradict, say which you believe and why, and ask before patching either; never fold both. When a newly approved page states the opposite of an existing one, the existing page is superseded: ask whether to delete it or annotate it with a superseded-by pointer, and never leave both live. Never delete `sessions/` pages.

A page is stale when it states something that stopped being true: `as of <date>`, version pins, "not yet" or "unresolved", dated state. Check the claim against the repo, unit files or upstream before patching or deleting. A `_slots/` page is mutable state, not truth.

Run `check_links.py inbound` before every delete, `_slots/` pages included, and `dangling` after the pass; a delete that skips the first leaves broken links.

## Dangling-link cleanup (closing step)

After all project rounds, run `check_links.py dangling` per touched project and clear the hits. For each hit, read the citing sentence first and classify it before touching anything:

- **Renames or wrong-directory target exists** (a live page states the same fact under a different path): repoint the reference to that page through `memory_write_page`, re-passing all metadata.
- **No page ever covered the target** and the sentence adds nothing without the link: remove the reference.
- **Not a reference at all** — literal code or config syntax (`[[keys.command]]` transcribed from backticked shell), or a deliberate cross-project pointer that names the target project: leave the text as-is and record it as a confirmed false positive in your report. Never create a page to make one resolve.

Worked examples of all three classes live in `references/dangling-examples.md`. After the pass, re-run `dangling`; any remaining hit must be explained as a confirmed false positive, not silently left.

## Writes that surprise

- `memory_patch_page` needs `expected_page_id` from `memory_read_page`. It appends or edits level 2-6 sections and cannot change the H1 or text outside a section.
- `memory_write_page` replaces the whole page and clears omitted metadata: pass `kind`, `tier`, `tags`, `pinned`, `entities` and `abstract` again. The server-stamped `generated:` field is lost.
- The sanitizer redacts credential-looking paths such as `~/.ssh/config` to `[REDACTED:credential_path]`, again on every rewrite. Reword; do not restore the literal path.
- Write through MCP or `ai-memory call`, not by editing wiki files, so the index and the embedding update together.
