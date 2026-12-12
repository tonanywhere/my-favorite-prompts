# pending: review pending auto-improve proposals

**Inputs:** workspace and project. The scheduler stages proposals per project, so the invoking project can hold 0 while siblings hold the queue: before declaring an empty round, group `auto_improve_proposals` by project for `status='pending'` in the DB. Work one project per round.

## Steps

1. Fix the rubric first (questions, labels, what you will read yourself), then load the items: `ai-memory pending-writes list --status pending --json --workspace W --project P`. A list returns at most 200 rows; when its count disagrees with the DB, trust the DB.
2. Find duplicates at body level: `python3 scripts/find_duplicate_proposals.py --project P --states FILE`. It flags pending-vs-curated and pending-vs-pending pairs at cosine >= 0.80. Run `--selftest` first after any embedding provider or model change.
3. Judge in bulk at about 20 or more items (`judge_batch`); read fewer directly. Build states keyed by full proposal id, grouped by project name from the DB, with capped bodies and the other pending titles included so pending-vs-pending copies show; keep concurrency near 4 for a local judge.
4. Read yourself: every flagged pair (below about 10 read all; above, the top decile plus any adjacent-looking topic, and name the pairs you did not read), every reject, and every merge or patch candidate. A judge "approve" is never evidence against a duplicate: local judges have passed duplicates, dated state and generic tool docs.
5. Reject with a reason: duplicates of an approved page or of another pending proposal, restated skill or tool docs, dated or version-pinned state, session narrative. Reasons feed the scheduler's fingerprint feedback, so every reject carries its own.
6. Re-count pending; re-dump and re-judge late arrivals. Write two files: approve lines are one target path or id each; reject lines are `id<TAB>reason`. Dry run `python3 scripts/apply_decisions.py --project P --approve FILE --reject FILE`; it refuses unless every pending proposal is in exactly one list.
7. End the decide turn with the round table (shared columns). A grouped row of approvals the judge passed and the duplicate scan did not flag may name the approve file instead of every id; its evidence says exactly that.
8. After the yes: re-count once more, then the same command with `--apply`.
9. Verify: `python3 scripts/verify_index.py --project P --path X` for approved targets.

**Output:** the round table, then the applied counts and the verify result.

## Rationalizations

| Excuse | Reality |
|---|---|
| "The user said they trust the judge" | The judge is a shortlist. Read the rejects and flagged pairs, show the table. |
| "No reason is recorded, so reject without one" | The reason is yours to write. A reject without one is refused and poisons feedback. |
| "Leave the duplicates pending for later" | A known duplicate is a reject with its reason now; pending only grows. |
