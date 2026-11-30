# Local workspace notes

## Bootstrap

```bash
./bootstrap.sh
```

1. Clones or updates the managed upstream checkouts.
2. Links local and selected third-party skills into `agents-skills/`, flat by
   name. Local skills live in `skills/<category>/<name>/`; the category does
   not appear in the link name.
3. Links `agents-skills/` into `~/.agents/skills`.

It installs all Superpowers skills, LambdaTest's `rspec-skill`, Impeccable's
agent skill, Ponytail's skills, `inference-optimisation`, and these Matt Pocock
skills: `codebase-design`, `domain-modeling`, `prototype`, `research`, `wizard`,
`handoff`, `teach`, `wait-what` and `writing-for-agents`. It clones Steipete's
checkout for future use but does not install its skills yet.

`agents-skills/` is tracked in Git on purpose: it records which skills are
linked at user level.

## Upstream checkouts

| Directory | Upstream | Updating |
| --- | --- | --- |
| `superpowers/` | [obra/superpowers](https://github.com/obra/superpowers) | local patches, below |
| `mattpocock-skills/` | [mattpocock/skills](https://github.com/mattpocock/skills) | local patches, below |
| `ponytail/` | [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) | local patches, below |
| `inference-optimisation-skill/` | [sybil-solutions/inference-optimisation-skill](https://github.com/sybil-solutions/inference-optimisation-skill) | unpatched, below |
| `lambdatest-agent-skills/` | [LambdaTest/agent-skills](https://github.com/LambdaTest/agent-skills) | unpatched |
| `impeccable/` | [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | unpatched |
| `steipete-agent-scripts/` | [steipete/agent-scripts](https://github.com/steipete/agent-scripts) | unpatched |

Update the unpatched LambdaTest, Impeccable and Steipete checkouts with:

```bash
git -C lambdatest-agent-skills pull --ff-only origin main
git -C impeccable pull --ff-only origin main
git -C steipete-agent-scripts pull --ff-only origin main
```

## Where files are linked from

| Link | Target in this repo |
| --- | --- |
| `~/.agents/skills`, `~/.claude/skills-symlink` | `agents-skills/` |
| `~/.agents/AGENTS.md`, `~/.claude/CLAUDE.md` | `prompts/AGENTS.md` |
| `~/.codex/AGENTS.md` | `prompts/CODEX_AGENTS.md` |
| `~/.pi/agent/APPEND_SYSTEM.md` | `prompts/PI_APPEND_SYSTEM.md` |
| `~/.pi/agent/skills/atomic-git-commits` | `skills/engineering/atomic-git-commits` |
| `~/.pi/agent/skills/my-ai-server-navigation` | `skills/personal/my-ai-server-navigation` |
| `~/.agents/ne-skills/autonomous-git-commits` | `skills/engineering/autonomous-git-commits`, excluded from `agents-skills/` by `bootstrap.sh` |

The Pi presets load `agents/driver-agent.md` and `agents/small-generic.md`, and
lazygit loads `prompts/commit-message-prompt.md`. Those references live in my
dotfiles repository.

When a skill moves between categories, repoint the two Pi links and the
`ne-skills` link by hand and update the absolute skill paths in the dotfiles
Codex config. `bootstrap.sh` only rebuilds `agents-skills/`.

## Superpowers custom commits

Keep `superpowers/main` aligned with upstream and maintain personal changes as a
small stack of commits on the local-only `local-custom` branch. A fork is not
needed.

Create the branch and apply the custom commits once:

```bash
git -C superpowers fetch --prune origin
git -C superpowers switch -c local-custom origin/main
git -C superpowers cherry-pick <commit-1> <commit-2>
```

Update it when upstream changes:

```bash
git -C superpowers fetch --prune origin
git -C superpowers switch local-custom
git -C superpowers rebase origin/main
```

Do not reset or reclone `superpowers/` during routine updates; that would lose
the local patch stack. The parent repository's `bootstrap.sh` fetches upstream
refs for Superpowers, Matt Pocock, and Ponytail without rebasing local patches.
Run the rebase commands above manually.

## Third-party checkouts with local patches

Use the same local-patch pattern for any upstream checkout that contains
personal changes.

- Keep `main` aligned with `origin/main`.
- Keep personal changes on the local-only `local-custom` branch.
- Create `local-custom` from `origin/main` before adding personal changes.
- Update the checkout with `fetch --prune origin`, then rebase `local-custom`
  onto `origin/main`.
- Resolve rebase conflicts manually. Do not replace the checkout or discard
  the personal patch stack.
- Keep path customizations in the upstream checkout's local commits. Do not
  duplicate those changes as copied skills in the parent repository.

The Matt Pocock checkout follows this pattern. Its path-customized `handoff`,
`prototype`, and `wizard` skills belong in `mattpocock-skills` on
`local-custom`. The parent `bootstrap.sh` should link those skills from that
checkout after the local patch stack is updated.

Update Matt Pocock's checkout with:

```bash
git -C mattpocock-skills fetch --prune origin
git -C mattpocock-skills switch local-custom
git -C mattpocock-skills rebase origin/main
```

## Ponytail checkout and plugin

`ponytail/` is both an upstream checkout and the omp plugin source. It is
installed with:

```bash
omp plugin link ~/code/ton-anywhere/my-favorite-prompts/ponytail
```

The plugin's skills, hooks, and slash commands therefore load from the patched
tree; `bootstrap.sh` links its skills into `agents-skills/` like the other
upstreams. Keep personal changes on `local-custom`. A rebase takes effect on
the next `omp` start.

Update Ponytail's checkout with:

```bash
git -C ponytail fetch --prune origin
git -C ponytail switch local-custom
git -C ponytail rebase origin/main
```

Never run `omp plugin upgrade @dietrichgebert/ponytail`: a linked plugin has
nothing to upgrade from, and reinstalling it from GitHub would replace the
patched tree with the published package.

## Inference optimisation checkout

`inference-optimisation-skill/` is an unpatched upstream checkout of
[sybil-solutions/inference-optimisation-skill](https://github.com/sybil-solutions/inference-optimisation-skill),
the `inference-optimisation` skill. `bootstrap.sh` clones or fast-forwards it
and links `skills/inference-optimisation` into `agents-skills/`.

No personal changes: stay on `main` and update with:

```bash
git -C inference-optimisation-skill pull --ff-only origin main
```

A local edit makes that pull fail; if one is ever needed, move the checkout to
the `local-custom` pattern above and switch the bootstrap block to
`fetch --prune origin`.

Runtime: the harness is standard-library Python plus bash. `scripts/mem.sh`
reads a container's real footprint through `docker top`, `docker inspect` and
`/proc/<pid>/fdinfo`, so the container memory watchdog needs Docker and
passwordless sudo for cross-user fdinfo; the existing-server path needs neither.
