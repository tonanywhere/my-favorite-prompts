# my-favorite-prompts

Agent skills for planning, committing and architecture work, plus the prompts and agents behind my own setup. Skills use the `SKILL.md` format; I run them with Codex, Claude Code, OMP and Pi.

## Skills worth taking

| Skill | Use it when |
| --- | --- |
| [`grounded-planning`](skills/engineering/grounded-planning/SKILL.md) | You want a plan before coding: scope, decisions, facts checked first, and phases that end at a gate with a smoke test. |
| [`task-breakdown`](skills/engineering/task-breakdown/SKILL.md) | A saved plan needs splitting into a task file, or an epic with one task file and branch per user story. |
| [`atomic-git-commits`](skills/engineering/atomic-git-commits/SKILL.md) | You want Conventional Commits and one purpose per commit, staging exactly the current group. |
| [`code-comments`](skills/engineering/code-comments/SKILL.md) | You are deciding whether a comment earns its place. `seek-and-destroy` sweeps a whole codebase. |
| [`designing-layered-architecture`](skills/engineering/designing-layered-architecture/SKILL.md) | You are shaping module structure, placing a dependency, or keeping layers acyclic. |
| [`diagramming-architecture`](skills/engineering/diagramming-architecture/SKILL.md) | You are drawing or reviewing a Mermaid or SVG dependency or data-flow diagram. |

To use one, copy or link its folder into `~/.agents/skills/`. Each skill is self-contained. `grounded-planning` and `task-breakdown` only run when you invoke them (`/grounded-planning`). [`docs/using-skills.md`](docs/using-skills.md) says which skill to run, and when.

## Layout

- `skills/` holds my skills, grouped by category:
  - `engineering/`: planning, commits, code and architecture.
  - `ai-memory/`: working with [ai-memory](https://github.com/akitaonrails/ai-memory).
  - `agent-ops/`: running and reviewing coding agents.
  - `personal/`: specific to my machine; read them as examples, not as drop-ins.
- `prompts/` and `agents/` hold the global prompts and agent definitions I link into my tools.
- `docs/using-skills.md` says [which skill to run, and when](docs/using-skills.md).
- [`LOCAL_NOTES.md`](LOCAL_NOTES.md) covers my setup: bootstrap, upstream checkouts and where files are linked from.

## License

Original skills are MIT licensed; see [LICENSE](LICENSE). `task-breakdown` is Apache-2.0 and carries its own license file. Skills copied from other projects (`herdr`, `herdr-agent-guide`, `browser-use`, `claude-concil` and the other `ai-memory-*` skills) belong to their authors and keep their upstream terms.
