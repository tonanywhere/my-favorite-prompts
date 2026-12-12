# dedupe: merge duplicate approved pages

**Inputs:** workspace and project. Pending proposals are out of scope here, even if they duplicate a page: leave them to `pending`.

## Steps

1. Inventory read-only: `ai-memory lint --dry-run --no-llm` and `ai-memory curator --dry-run` (curator findings on `sessions/` are out of scope), then candidates: `python3 scripts/find_duplicate_pairs.py --project P` (`--states FILE` writes `judge_batch` states). In a project of about 30 pages or fewer, read every page: the pair list is a shortlist, not a filter.
2. Read every page of each candidate cluster in full. Verdict: duplicate, subset, overlap, complementary, contradictory or unrelated.
   - Keep both for rule vs procedure, rule vs concept that adds a fact, concept vs decision, symptom vs cause, or different failure modes.
   - Contradictory: decide which claim the evidence supports (re-run the probe, read the code) and recommend keeping it and correcting or retiring the other. Never delete either side without a yes for that row.
   - Decisions superseded by a newer decision stay; the older one already says "superseded by" or gets that line.
3. For each duplicate or subset, choose the survivor (accurate facts beat a nicer title) and list the loser's unique facts, then run `python3 scripts/check_links.py --project P inbound LOSER` for every page you would delete.
4. End the decide turn with the round table (shared columns, plus survivor, facts to merge and inbound links).
5. Apply confirmed rows: fold facts into the survivor with `memory_patch_page` (`add_section` or `append`), repoint inbound links, then `memory_delete_page` the loser.
6. Verify: read each survivor, `memory_query` a merged fact, re-run lint and curator dry runs, `check_links.py dangling`.

**Output:** the table, then merged, deleted and kept pairs with reasons.

## Rationalizations

| Excuse | Reality |
|---|---|
| "They pre-approved, so act" | Pre-approval covers rows they saw. Show the table first. |
| "The rule already says it" | Check the loser line by line; an extra fact ("use 4 reviewers") is merged, not dropped. |
| "One side is contradicted, delete it" | Verify the evidence, recommend, wait for the row's yes. |
| "Clear the duplicate proposal while I'm here" | Pending is the `pending` command's round. |
