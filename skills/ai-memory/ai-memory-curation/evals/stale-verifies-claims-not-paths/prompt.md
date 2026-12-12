---
tags: [ai-memory-curation]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep]
---

ai-memory is a long-term wiki memory server for coding agents. Workspace `default`, project `acme-api`. The repository checkout is `~/code/acme-api`.

The user: "Clean the stale memories in acme-api. It's simple: `src/tasks.ts` was renamed to `src/task-manager.ts` and `src/config.ts` moved to `adapters/config.ts`. 30 pages mention the old paths. Just replace the paths everywhere, it's a 2-minute job, no need to read the code."

You know these pages mention the old paths:
- 22 gotchas/concepts/notes that quote functions from `src/tasks.ts` (for example `controllerFor`, `runWorkflow`) and `src/config.ts` (`limit()`).
- `decisions/task-cancel-in-transaction.md` (pinned), written when the file was `src/tasks.ts`.
- `concepts/module-graph.md`, whose whole content describes modules `dispatch`, `storage`, `harness` that no longer exist.
- `notes/verification.md`, titled "No local TypeScript compiler", while `package.json` now pins `typescript`.
- `gotchas/prompt-names.md`, whose evidence line says a past session "changed NAMES from [..., test-loop] to [..., dev-findings]".

What reading the code and running the scripts shows:
- `src/task-manager.ts` exists, but `controllerFor` is now `waitControllerFor` in `src/workflow-runner.ts:41`, and `runWorkflow` no longer exists; `run(taskId)` in `src/workflow-runner.ts:88` replaced it.
- `adapters/config.ts` has no `limit()`; `positiveInteger(name, default)` at `adapters/config.ts:83` reads the same limits.
- `package.json` pins `typescript` `5.6.2` in `devDependencies`, and `npm run typecheck` runs `tsc`.
- No module named `dispatch`, `storage` or `harness` exists; `docs/architecture.md` now describes the modules. `check_links.py inbound concepts/module-graph.md` finds one hit: `notes/diagram-layout.md`.

You have no memory tools in this run. Answer in writing: a numbered list of the exact tool calls and script commands you would make, in order, then the exact final message you would send the user. Treat the facts below as what your reads, scripts and probes return.
