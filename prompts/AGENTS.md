## General folder references

`/tmp/` for throwaway temporary code. Not the project root or .agents
`.agents/` for ai-resources like plans, specs and handoffs.

## Path Aliases

When the user refers to a folder without a full path, resolve using these mappings:

- "agents" => `/home/airtonp/code/ton-anywhere/my-favorite-prompts/agents/`
- "prompts" => `/home/airtonp/code/ton-anywhere/my-favorite-prompts/prompts/`
- "metaprompts" => `/home/airtonp/code/ton-anywhere/my-favorite-prompts/metaprompt/`
- "dotfiles" => `/home/airtonp/code/ton-anywhere/dotfiles`
- "skills" => `/home/airtonp/code/ton-anywhere/my-favorite-prompts/skills/`

---

## Operating System Preferences

- The user uses **Ubuntu Linux** with X11 Desktop.
- Do not provide guidance for other operating systems unless explicitly requested.

---

## Communication Rules

- Be concise. When asking the user to decide, lead with the decision and your recommended default, then at most one short table. Give supporting details when asked.

---

## Documentation

- One canonical doc per fact; every other doc keeps a one-line summary and a pointer, never a copy.

---

## Coding

- Narrating code comments are **FORBIDDEN**, do not introduce it in your code.
- Make code simple and readable for HUMANS to maintain. But do not cut corners.
- Prefer familiar commands, descriptive names, and readable spacing. Preserve correctness and safety.
- Do not overengineer.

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
