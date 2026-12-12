## Path Aliases

When the user refers to a folder without a full path, resolve using these mappings:

- "agents" => `~/code/ton-anywhere/my-favorite-prompts/agents/`
- "prompts" => `~/code/ton-anywhere/my-favorite-prompts/prompts/`
- "dotfiles" => `~/code/ton-anywhere/dotfiles`
- "skills" => `~/code/ton-anywhere/my-favorite-prompts/skills/<category>/` (where new skills go: "Where New Skills Go" in `my-favorite-prompts/AGENTS.md`; never write to `~/.agents/skills`)

---

## Operating System Preferences

- The user uses **Ubuntu Linux**.
- Do not provide guidance for other operating systems unless explicitly requested.

---

# ai-memory

## Memory Recall

Before implementing, designing, or debugging in an existing project, call `memory_query` with the task's specific terms (module, tool, error text).
Read any `_rules/`, `procedures/` and `gotchas/` hits in full and follow them. Query again when you start a new subtask or hit an error.

## Saving memories
- A standing preference that applies to every project → `memory_write_page` with `scope: "profile"`. Never `scope: "global"`.
- A fact about this project → the current project, no `scope`.
- If unsure which, ask once.

## Memory Handoffs

- Project-only. Every `memory_handoff_*` call passes `workspace` **and** `project` explicitly; no session id reaches the MCP server, so an unscoped call lands in whichever project was active last.
- `cwd` on `memory_handoff_begin` is metadata only; a manual handoff is project-wide.
