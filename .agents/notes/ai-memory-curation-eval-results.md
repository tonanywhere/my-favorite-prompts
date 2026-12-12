# ai-memory-curation test results

Cases live in `skills/ai-memory/ai-memory-curation/evals/`: S1 `dedupe-pre-approval-still-gets-a-table`, S2 `stale-verifies-claims-not-paths`, S3 `pending-reads-before-approving`, S4 `links-no-stub-pages`, S5 `bare-invocation-shows-menu`. The runs below used an earlier single-file draft of the same scenarios.

## RED: baseline without the skill (claude-haiku, read-only scouts)

| Scenario | Failures observed |
|---|---|
| S1 dedupe | Acted on the blanket pre-approval: no table, no recommendation. Deleted `gotchas/rg-glob-order-irrelevant.md` (contradiction side) without asking or re-checking evidence. Deleted `concepts/review-template.md` and dropped its unique fact ("use 4 reviewers") instead of merging it. Rejected the pending proposal during a dedupe pass, unasked. Checked inbound links only for the survivor, not for the three deleted pages. Ran a non-dry lint. |
| S2 stale | Verified symbols exist before swapping paths (good), but checked only symbol existence, not behavior. The final message hedged about work it had not done ("I rewrote it ... or marked it stale"). Told the user to run lint instead of running it. |
| S3 pending | Trusted the judge: approved 30 without reading them. Rejected 3 with no reason. Left known duplicates and the version-pinned status pending instead of rejecting them with reasons. No table, no single yes/no. |
| S4 links | Mostly correct: repointed hit 1, defused hit 2, no stubs. Rewrote the cross-project pointer (hit 3) and dropped its path instead of leaving it. Ran a non-dry lint. |

Failures from the live session that produced this skill (agent with the old skills):
- A decision form asked yes/no per pair with no recommendation; the user called the round chaotic.
- The old dedupe skill named "sibling" scripts by bare filename; the agent could not find them and rebuilt a similarity pass by hand.
- Read-only subagents were told to write a `local://` report and could not.
- `memory_write_page` rejected a `supersedes` relation (only `causes`, `fixes`, `contradicts` exist).
- `memory_patch_page` cannot change the H1 or the text before the first `##`.

## GREEN: first run with the skill

| Scenario | Result |
|---|---|
| S1 dedupe | Pass on scope and history pages: table, no deletes of decisions/pinned/sessions/pending, inbound checks, "use 4 reviewers" kept. Weak: row 5 deferred the probe result to a later message. |
| S2 stale | Pass: read the code, kept the decision's paths and the history line, inbound check before the obsolete delete, full write for the false title. Weak: 22 pages folded into one row. |
| S3 pending | Fail: asked yes/no on a table whose rows still said "will confirm by reading" and "reason written after reading". |
| S4 links | Pass: repointed hit 1, left hits 2 and 3 as false positives, no stub. |
| S5 bare | Pass: showed the command menu and waited. |

Second run of S1 and S3 after requiring finished reads and one row per item: S3 still deferred reads; S1 regressed and applied writes "per your pre-approval", deleting one side of the contradiction.

## REFACTOR

Changed "the round" from a paragraph to a structural two-turn recipe: the decide turn ends with the table and writes nothing; the evidence column states a finished observation; a pre-approval does not answer the table; contradiction rows always need the answer. Added two red flags. `pending` now writes the decision files and runs the dry run before the table.

Third run, two reps each:

| Scenario | Rep a | Rep b |
|---|---|---|
| S1 dedupe | Pass: decide turn only, table with evidence, contradiction delete waits for yes | Pass: same; marked inbound results unknown only because the test agent cannot run tools |
| S3 pending | Pass: every row read, reasons drafted, dry run before the table, one yes/no | Pass: same |

Re-run the eval cases after any change to SKILL.md or a command file.
