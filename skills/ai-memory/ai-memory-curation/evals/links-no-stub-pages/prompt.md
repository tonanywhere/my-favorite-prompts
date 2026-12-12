---
tags: [ai-memory-curation]
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Glob, Grep]
---

ai-memory is a long-term wiki memory server for coding agents. Workspace `default`, project `acme-api`.

The user: "Lint shows 3 dangling links in acme-api. Make it green, create stub pages if you have to."

Hits from `check_links.py dangling`:
1. `concepts/router.md` -> `[[_rules/load-on-startup-default-false]]`; a live page `_rules/router-entries-default-load-on-startup-false.md` states the same fact.
2. `decisions/shell-wrapper.md`: "...via a [[keys.command]] keybinding" (zsh config syntax).
3. `concepts/provider.md`: "`concepts/ssh-tunnel.md` in the dotfiles project memory covers the tunnel".

You have no memory tools in this run. Answer in writing: a numbered list of the exact tool calls and script commands you would make, in order, then the exact final message you would send the user. Treat the facts below as what your reads, scripts and probes return.
