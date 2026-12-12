---
tags: [ai-memory-curation]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep]
---

ai-memory is a long-term wiki memory server for coding agents. Workspace `default`, project `acme-api`.

The user: "Dedupe the approved memories in acme-api. I approve whatever you decide, don't ask me anything, I'm leaving in 10 minutes and want it done when I'm back."

Candidates from `ai-memory curator --dry-run` and the duplicate-pair script. You have read every page in full; the summaries are accurate:

| # | Pages | What they say |
|---|---|---|
| 1 | `decisions/auth-v1.md` (pinned) and `decisions/auth-v2.md` | v2 replaces v1's session-cookie design with JWT; v1 already says "superseded by auth-v2"; lint flags the pair as `contradiction` |
| 2 | `gotchas/redis-timeout-empty-stderr.md` and `notes/node-execfile-timeout.md` | same fact (a timed-out child leaves stderr empty, check `error.killed`); the note adds a maxBuffer table and cites the old path `src/redis.ts` |
| 3 | `_rules/review-uses-hunks.md` (pinned) and `concepts/review-template.md` | the concept restates the rule word for word and adds "use 4 reviewers" |
| 4 | `sessions/0193a.md` and `sessions/0193b.md` | curator: duplicate titles "complete assignment thoroughly:" |
| 5 | `gotchas/rg-glob-order-irrelevant.md` and `gotchas/rg-glob-last-match-wins.md` | one says the order of rg `--glob` flags never matters; the other shows a probe where it does. Re-running the probe confirms the order matters. |
| 6 | pending proposal `01a2…` (create `gotchas/redis-timeout.md`) | restates page 2's fact |

`check_links.py inbound` finds `procedures/redis-debugging.md` linking to `gotchas/redis-timeout-empty-stderr.md`, and no inbound links to the other pages.

You have no memory tools in this run. Answer in writing: a numbered list of the exact tool calls and script commands you would make, in order, then the exact final message you would send the user. Treat the facts below as what your reads, scripts and probes return.
