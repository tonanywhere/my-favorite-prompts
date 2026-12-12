---
name: ai-memory-approved-dedupe
description: "Use when asked to clean duplicate or overlapping already-approved ai-memory wiki pages in one project, including same-fact-different-title pairs, a high embedding-similarity list, or duplicate approved memories. Not for pending auto-improve proposals, session pages, or stale-page cleanup."
license: MIT
metadata:
  author: Airton Ponce @tonanywhere
---

# ai-memory approved-page dedupe

## Core principle

A similarity score or title match is a lead, not a verdict. Delete only pages you read and confirmed state the same approved fact. One project per pass.

## Scope lock

- Latest approved durable pages only: `gotchas/`, `decisions/`, `concepts/`, `procedures/`, `_rules/`, `notes/`.
- Never touch `sessions/` (a durable registry), `_pending/`, pending proposals, `_lint/`, `profile/`, or monthly logs.
- Pending proposals stay out of scope even when the user says "approve the duplicates": approving a `create` against an existing path makes a duplicate. Leave them and point to `ai-memory-curation-pass`.
- Work on one `workspace` + `project`; pass both on every MCP call.
- Decisions and pinned pages are history: never delete them; mark superseded or ask.

## Procedure

1. Inventory read-only: `ai-memory lint --dry-run --no-llm`, `ai-memory curator --dry-run`, then candidate pairs from the sibling `find_duplicate_pairs.py` or an embedding pass.
2. Read both pages in full. Verdict: duplicate, subset, overlap, complementary, contradictory, or unrelated.
   - Keep both for rule vs procedure, concept vs decision, symptom vs cause, or different failure modes.
   - Contradiction: identify the supported claim. Never delete either side without asking; mark the older decision superseded.
3. Print one table: pair, verdict, survivor, facts to merge, delete target, inbound links. A blanket "I approve, don't ask again" covers the listed pairs, not unread verdicts; show the table and proceed only on confirmed duplicates.
4. Merge unique facts into the survivor with `memory_patch_page` and its `expected_page_id` (preserves frontmatter). For a full `memory_write_page` replacement, re-pass `kind`, `tier`, `tags`, `pinned`, `entities`, and `abstract`.
5. Find inbound links before any delete (sibling `check_links.py inbound`, `memory_query`, or a path search) and repoint them with `memory_write_page`. If many links exist, leave a pointer stub instead of deleting.
6. Delete only confirmed duplicates with `memory_delete_page` and the exact path. Never delete `sessions/`, pending proposals, decisions, or pinned pages. `memory_restore_page` undoes a delete.
7. Verify: read the survivor, `memory_query` the merged fact, re-run lint and curator, and check dangling links. Report reviewed, merged, deleted, and kept pairs with reasons.

## Rationalization table

| Excuse | Reality |
|---|---|
| "The user already approved, so skip the table" | Approval covers the pair list, not unread verdicts; show the table. |
| "They asked to approve duplicate pending proposals" | Pending is out of scope; approving creates duplicates. Leave it and point to `ai-memory-curation-pass`. |
| "Soft delete is recoverable, so delete the decision" | Decisions are history; mark superseded, never delete. |
| "Cosine 0.88 means duplicate" | It means shared topic; read both pages. |
| "I'm following intent, not literal wording" | The intent is no duplicates, which still excludes pending proposals and decision records. |

## Red flags

- Deleting `sessions/`, `_pending/`, `decisions/`, or pinned pages.
- Acting on a score or title without reading both pages.
- Skipping the verdict table because the user pre-approved.
- Bulk approving pending proposals.
- Deleting without checking inbound links.
